"""scene_checks.stage_faults() flags a build stage with more triangles than the finished model or outside the block.

    blender -b --factory-startup --python tests/blender_build_stages.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import sys
import types

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import scene_checks  # noqa: E402


def cube(scene, name: str, size: float, x: float = 0.0, solidify: float = 0.0) -> bpy.types.Object:
    """A cube of 12 triangles, optionally with a Solidify modifier that the check must count."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location.x = x
    scene.collection.objects.link(ob)
    if solidify:
        ob.modifiers.new("Solidify", "SOLIDIFY").thickness = solidify
    return ob


def stage(name: str, *objs) -> types.SimpleNamespace:
    return types.SimpleNamespace(name=name, all_objects=list(objs))


def main() -> int:
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    finished = scene_checks.StageLimits(triangles=20, low=Vector((-1.25,) * 3), high=Vector((1.25,) * 3))
    fine = stage("BS1 (Test)", cube(scene, "fine", 1.0))
    solidified = stage("BS2 (Test)", cube(scene, "solidified", 1.0, solidify=0.05))
    outside = stage("BS3 (Test)", cube(scene, "outside", 1.0, x=0.9))
    bpy.context.view_layer.update()
    faults = scene_checks.stage_faults([fine, solidified, outside], finished, depsgraph)
    failures = []
    if "BS1 (Test)" in faults:
        failures.append(f"a stage under the limits was flagged: {faults['BS1 (Test)']}")
    if "more triangles" not in faults.get("BS2 (Test)", ""):
        failures.append("a stage whose Solidify modifier doubles it past the finished model was not flagged")
    if "past the block" not in faults.get("BS3 (Test)", ""):
        failures.append("a stage reaching 150 mm past the block box was not flagged")
    for f in failures:
        print(f"FAIL: {f}")
    if failures:
        return 1
    print("PASS: build stages are held to the finished model's triangles and the block box")
    return 0


sys.exit(main())
