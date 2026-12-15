"""shading_check.scan() evaluates a part in a scene that is not active with that scene's modifiers.

    blender -b --factory-startup --python tests/blender_scene_depsgraph.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys
import types

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import shading_check  # noqa: E402


def build_drum(scene) -> bpy.types.Object:
    """A smooth 24-sided drum with sharp rims and a Weighted Normal modifier: clean once evaluated."""
    me = bpy.data.meshes.new("Drum")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.5, radius2=0.5, depth=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(30))
    ob = bpy.data.objects.new("Drum", me)
    scene.collection.objects.link(ob)
    ob.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


def main() -> int:
    subpart_scene = bpy.data.scenes.new("Subpart")
    drum = build_drum(subpart_scene)
    col = types.SimpleNamespace(name="Main (Subpart)", all_objects=[drum], seut=types.SimpleNamespace(scene=subpart_scene))
    shading_check.shading_collections = lambda: iter([(col, True)])
    findings = shading_check.scan()
    if findings:
        print(f"FAIL: a part outside the active scene was checked without its modifiers: {findings}")
        return 1
    print("PASS: a part outside the active scene is checked with its modifiers")
    return 0


sys.exit(main())
