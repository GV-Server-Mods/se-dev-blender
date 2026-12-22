"""shading_check.inspect_mesh() reads a triangulated smooth drum as curved, and still flags a smooth box's tilted faces.

    blender -b --factory-startup --python tests/blender_shading_triangulated.py

Build stages are triangulated; a quad's two halves meet at 0 degrees, which once split every curve into pairs.
Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import shading_check  # noqa: E402


def build(scene, name: str, drum: bool) -> bpy.types.Object:
    """A triangulated smooth mesh with a Weighted Normal modifier: a 24-sided drum with sharp rims, or a 1 m box."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if drum:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.5, radius2=0.5, depth=1.0)
    else:
        bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if drum:
        me.set_sharp_from_angle(angle=math.radians(30))
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


def tilt_faults(ob) -> list:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(depsgraph)
    me = ev.to_mesh()
    try:
        return [f for f in shading_check.inspect_mesh(me, is_main=True) if f.startswith("flat-face tilt")]
    finally:
        ev.to_mesh_clear()


def main() -> int:
    scene = bpy.context.scene
    failures = []
    drum = tilt_faults(build(scene, "Drum", drum=True))
    if drum:
        failures.append(f"a triangulated smooth drum was flagged: {drum}")
    box = tilt_faults(build(scene, "Box", drum=False))
    if not box:
        failures.append("a smooth box with no sharp edges (tilted face normals) was not flagged")
    for f in failures:
        print(f"FAIL: {f}")
    if failures:
        return 1
    print("PASS: triangulated curves read as curved; tilted flat faces are still flagged")
    return 0


sys.exit(main())
