"""decal_overlaps.overlaps() finds a decal face lying over another object's, and not faces that only touch or the
surface under them.

    blender -b --factory-startup --python tests/blender_decal_overlaps.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import decal_overlaps  # noqa: E402


def quads(name: str, material: str, spans: list[tuple[float, float]], z: float) -> bpy.types.Object:
    """Quads 4 cm deep along X, one per (x0, x1) span, at height z."""
    verts, faces = [], []
    for x0, x1 in spans:
        n = len(verts)
        verts += [(x0, 0.0, z), (x1, 0.0, z), (x1, 0.04, z), (x0, 0.04, z)]
        faces.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(bpy.data.materials.get(material) or bpy.data.materials.new(material))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tilted_pair_areas() -> list[float]:
    """A small face on the near end of a 1.87 m one tilted 0.2 degrees, measured with either face first."""
    def face(name: str, x1: float, y1: float, rise: float) -> decal_overlaps.DecalFace:
        corners = [Vector((0, 0, 0)), Vector((x1, 0, x1 * rise)), Vector((x1, y1, x1 * rise)), Vector((0, y1, 0))]
        return decal_overlaps.DecalFace(name, 0, corners, Vector((-rise, 0, 1)).normalized())
    small, long = face("Tip", 0.01, 0.02, 0.0), face("Long", 1.87, 0.02, math.tan(math.radians(0.2)))
    return [decal_overlaps.overlap_area(small, long), decal_overlaps.overlap_area(long, small)]


def mixed_mesh_overlaps() -> list[tuple[str, str]]:
    """A decal mesh with one lit solid face still has its decal faces compared, and not the solid one."""
    mixed = quads("Mixed", "Decals", [(1.0, 1.1), (1.3, 1.4)], 0.0015)
    mixed.data.materials.append(bpy.data.materials.new("LightPanel_Light"))
    mixed.data.polygons[1].material_index = 1
    over = quads("Over", "PanelingColorable", [(1.0, 1.1), (1.3, 1.4)], 0.0020)
    named = [o for o in decal_overlaps.groups()["(file)"] if o in (mixed, over)]
    return [(o.a.obj, o.b.obj) for o in decal_overlaps.overlaps(decal_overlaps.decal_faces(named), 1e-6)]


def main() -> int:
    quads("Surface", "Paint", [(-0.1, 0.3)], 0.0)
    line = quads("Line", "PanelingColorable", [(0.0, 0.1), (0.1, 0.2)], 0.0015)      # two faces that only touch
    tip = quads("Tip", "Decals", [(0.05, 0.15)], 0.0020)                             # over both, 0.5 mm higher
    groups = decal_overlaps.groups()
    objs = groups.get("(file)", [])
    found = decal_overlaps.overlaps(decal_overlaps.decal_faces(objs), 1e-6)
    print("decal meshes", sorted(o.name for o in objs))
    for o in found:
        print("overlap %.1f mm2 %s#%d %s#%d" % (o.area * 1e6, o.a.obj, o.a.index, o.b.obj, o.b.index))
    failures = []
    if sorted(o.name for o in objs) != sorted([line.name, tip.name]):
        failures.append("decal meshes: %s" % [o.name for o in objs])
    areas = sorted(round(o.area * 1e6) for o in found)
    if areas != [2000, 2000] or any({o.a.obj, o.b.obj} != {"Line", "Tip"} for o in found):
        failures.append("overlaps: %s" % [(o.a.obj, o.b.obj, o.area * 1e6) for o in found])
    if any(abs(area - 0.0002) > 2e-6 for area in tilted_pair_areas()):
        failures.append("a small face on a long tilted one: %s" % tilted_pair_areas())
    if mixed_mesh_overlaps() != [("Mixed", "Over")]:
        failures.append("a decal mesh with a solid face: %s" % mixed_mesh_overlaps())
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
