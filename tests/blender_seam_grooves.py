"""seam_grooves.lay() finds and fixes a mirrored face, a reversed run and a face on the strip's scratches.

    blender -b --factory-startup --python tests/blender_seam_grooves.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import seam_grooves  # noqa: E402

V0, V1 = seam_grooves.CLASSIC_BOX
# One line of four 10 cm faces along +X, normal +Z. Each face: (U at its -X end, U at its +X end, V at -Y, V at +Y).
# Right-handed is U along +X with V along +Y.
FACES = [
    (0.20, 0.30, V0, V1),      # right
    (0.40, 0.30, V0, V1),      # mirrored: U runs back, V doesn't
    (0.50, 0.40, V1, V0),      # half a turn: right-handed, but runs the other way
    (0.90, 1.00, V0, V1),      # right, over the scratch column at u 0.96
]


def build_line() -> bpy.types.Object:
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    for n, (ua, ub, va, vb) in enumerate(FACES):
        x0, x1 = n * 0.1, (n + 1) * 0.1
        corners = [((x0, -0.0185, 0), (ua, va)), ((x1, -0.0185, 0), (ub, va)),
                   ((x1, 0.0185, 0), (ub, vb)), ((x0, 0.0185, 0), (ua, vb))]
        face = bm.faces.new([bm.verts.new(p) for p, _ in corners])
        for loop, (_, st) in zip(face.loops, corners):
            loop[uv].uv = st
    me = bpy.data.meshes.new("Seams")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials.new("PanelingColorable"))
    ob = bpy.data.objects.new("Seams", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main() -> int:
    ob = build_line()
    found = seam_grooves.lay([ob])
    laid = seam_grooves.lay([ob], fix=True)
    after = seam_grooves.lay([ob])
    print(found.line(), laid.line(), after.line(), sep="\n")
    failures = []
    if (found.faces, found.mirrored, len(found.reversed_at), found.scratched) != (4, 1, 2, 1):
        failures.append("report before: %s" % found)
    if found != laid:
        failures.append("fix=True must report what it found: %s" % laid)
    if (after.mirrored, len(after.reversed_at), after.scratched) != (0, 0, 0):
        failures.append("report after: %s" % after)
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
