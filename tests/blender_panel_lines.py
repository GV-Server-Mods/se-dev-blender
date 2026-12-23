"""panel_lines.lay() joins a network with no overlap and no loose end, and line_ends.check() finds each kind of bad end.

    blender -b --factory-startup --python tests/blender_panel_lines.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys
from collections import Counter

import bmesh
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import decal_overlaps  # noqa: E402
import line_ends  # noqa: E402
from panel_lines import Board, Outline, Style, lay  # noqa: E402

TOP = 0.2               # m, the plate's upper face
BOX = Outline([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], closed=True)
STYLE = Style("Atlas4_Colorable")


def fresh_file() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name in ("Atlas4_Colorable", "Paint"):
        bpy.data.materials.new(name)


def add_part(mesh: bpy.types.Mesh, bevel_angle: float) -> bpy.types.Object:
    mesh.materials.append(bpy.data.materials["Paint"])
    part = bpy.data.objects.new("Part", mesh)
    bpy.context.scene.collection.objects.link(part)
    bevel = part.modifiers.new("Bevel", "BEVEL")
    bevel.width, bevel.segments, bevel.limit_method, bevel.angle_limit = 0.02, 3, "ANGLE", bevel_angle
    return part


def plate(boss: bool = False) -> bpy.types.Object:
    """A bevelled plate 2 x 2 x 0.4 m, with a 10 cm cube standing on its middle if asked."""
    fresh_file()
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((2, 2, 2 * TOP, 1)))
    if boss:
        bmesh.ops.create_cube(bm, size=0.1, matrix=Matrix.Translation((0, 0, TOP + 0.06)))
    mesh = bpy.data.meshes.new("Part")
    bm.to_mesh(mesh)
    bm.free()
    return add_part(mesh, math.radians(40))


def ridged_plate() -> bpy.types.Object:
    """A bevelled plate 2.4 x 1.6 m that steps up 0.12 m along its middle over two folds."""
    fresh_file()
    rows = [(-1.2, 0.0), (-0.2, 0.0), (0.2, 0.12), (1.2, 0.12)]
    vertices = [(x, y, z) for y in (-0.8, 0.8) for x, z in rows] + [(x, y, -0.25) for y in (-0.8, 0.8) for x, _ in rows]
    faces = [(i, i + 1, i + 5, i + 4) for i in range(3)] + [(i + 12, i + 13, i + 9, i + 8) for i in range(3)]
    faces += [(i + 8, i + 9, i + 1, i) for i in range(3)] + [(i + 4, i + 5, i + 13, i + 12) for i in range(3)]
    mesh = bpy.data.meshes.new("Part")
    mesh.from_pydata(vertices, [], faces + [(8, 0, 4, 12), (3, 11, 15, 7)])
    return add_part(mesh, math.radians(40))


def lay_on(part: bpy.types.Object, *outlines: Outline, height: float = TOP) -> bpy.types.Object:
    return lay(part, Board((0, 0, height), (1, 0, 0), (0, 1, 0)), outlines, STYLE)


def ends(*left_out: bpy.types.Object) -> Counter[str]:
    scene = bpy.context.scene
    return line_ends.check(scene, [o for o in scene.objects if o not in left_out]).kinds


def overlap_count() -> int:
    bpy.context.view_layer.update()
    return sum(len(decal_overlaps.overlaps(decal_overlaps.decal_faces(objects), 1e-6)) for objects in decal_overlaps.groups().values())


def faults(kinds: Counter[str]) -> dict[str, int]:
    return {k: kinds[k] for k in line_ends.FAULTS if kinds[k]}


def check_networks(failures: list[str]) -> None:
    lay_on(ridged_plate(),
           Outline([(-0.95, -0.55), (0.45, -0.55), (0.45, 0.15), (0.25, 0.35), (-0.95, 0.35)], closed=True),
           Outline([(-0.55, -0.55), (-0.55, 0.35)]),                    # a stem between two sides of the outline
           Outline([(-0.55, -0.10), (0.44, -0.10)]),                    # over the folds, drawn 1 cm short of the outline
           Outline([(0.45, -0.30), (0.80, -0.30), (0.90, -0.20), (1.40, -0.20)]),   # a jog, then off the part's edge
           Outline([(0.35, 0.25), (0.75, 0.65), (0.75, 1.0)]), height=0.0)          # off a slope, then off the edge
    kinds = ends()
    print("network over folds:", dict(kinds))
    if faults(kinds) or kinds["edge"] != 2 or overlap_count():
        failures.append("network over folds: %s, overlaps %d" % (dict(kinds), overlap_count()))
    crossing = [Outline([(0, -1.2), (0, 1.2)]), Outline([(-1.2, 0), (0, 0)]), Outline([(1.2, 0), (0, 0)])]
    lay_on(plate(), *crossing)
    if faults(ends()) or overlap_count():
        failures.append("a crossing drawn as two stems: %s, overlaps %d" % (dict(ends()), overlap_count()))
    laid = lay_on(plate(boss=True), Outline([(-1.2, -0.6), (1.2, -0.6)]))
    if not laid.data.polygons or faults(ends()):
        failures.append("a line clear of a boss on the same face: %d faces, %s" % (len(laid.data.polygons), dict(ends())))


def check_bad_ends(failures: list[str]) -> None:
    lay_on(plate(), BOX, Outline([(-0.5, 0), (0.44, 0)]))
    if faults(ends()) != {"LOOSE": 1}:
        failures.append("a stem 60 mm short: %s" % dict(ends()))
    part = plate()
    lay_on(part, Outline([(-1.2, 0), (0, 0)]))
    lay_on(part, Outline([(0.002, 0), (1.2, 0)]))
    if faults(ends()) != {"GAP": 2}:
        failures.append("a 2 mm gap: %s" % dict(ends()))
    part = plate()
    lay_on(part, Outline([(0, -1.2), (0, 1.2)]))
    lay_on(part, Outline([(-1.2, 0), (-STYLE.width / 2, 0)]))
    if faults(ends()) != {"OFF": 1}:
        failures.append("a square end butted on a line's side: %s" % dict(ends()))
    lone = lay_on(plate(), Outline([(-0.5, 0), (0.5, 0)]))
    copy = lone.copy()
    bpy.context.scene.collection.objects.link(copy)
    if faults(ends(copy)) != {"LOOSE": 2}:
        failures.append("a lone line, its LOD copy left out: %s" % dict(ends(copy)))
    plate()
    if "NOTHING READ" not in line_ends.check(bpy.context.scene, bpy.context.scene.objects).text():
        failures.append("a part with no lines must say NOTHING READ")


def main() -> int:
    failures: list[str] = []
    check_networks(failures)
    check_bad_ends(failures)
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
