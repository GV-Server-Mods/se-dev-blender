"""seam_grooves.lay() finds and fixes a mirrored face, a reversed run and a face on the strip's scratches, moves the
pieces of a face cut at a slant as one, and finds a cut whose pieces already carry different U.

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


def build_cut_face(name: str, shift_b: float) -> bpy.types.Object:
    """One 20 cm face, U 0.60 to 0.80 along +X, cut at a slant into two pieces that share the cut's corners (as a
    cut under another line's tip leaves it); shift_b moves the second piece's U, as a per-piece shift did."""
    def u(x: float) -> float:
        return 0.60 + x
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    lo, hi = -0.0185, 0.0185
    p = {key: bm.verts.new(co) for key, co in {
        "a": (0.0, lo, 0), "b": (0.08, lo, 0), "c": (0.12, hi, 0), "d": (0.0, hi, 0),
        "e": (0.2, lo, 0), "f": (0.2, hi, 0)}.items()}
    for keys, shift in (("abcd", 0.0), ("befc", shift_b)):
        face = bm.faces.new([p[k] for k in keys])
        for loop in face.loops:
            co = loop.vert.co
            loop[uv].uv = (u(co.x) + shift, V0 if co.y < 0 else V1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials.get("PanelingColorable") or bpy.data.materials.new("PanelingColorable"))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def check_line(failures: list[str]) -> None:
    ob = build_line()
    found = seam_grooves.lay([ob])
    laid = seam_grooves.lay([ob], fix=True)
    after = seam_grooves.lay([ob])
    print(found.line(), laid.line(), after.line(), sep="\n")
    if (found.faces, found.mirrored, len(found.reversed_at), found.scratched, len(found.split_at)) != (4, 1, 2, 1, 0):
        failures.append("report before: %s" % found)
    if found != laid:
        failures.append("fix=True must report what it found: %s" % laid)
    if (after.mirrored, len(after.reversed_at), after.scratched) != (0, 0, 0):
        failures.append("report after: %s" % after)


def check_cut_face(failures: list[str]) -> None:
    whole = build_cut_face("CutWhole", 0.0)
    found = seam_grooves.lay([whole], fix=True)
    after = seam_grooves.lay([whole])
    print(found.line(), after.line(), sep="\n")
    if (found.faces, found.scratched, len(found.split_at)) != (1, 1, 0):
        failures.append("cut face before: %s" % found)
    if (after.scratched, len(after.split_at)) != (0, 0):
        failures.append("cut face must move off the scratches as one: %s" % after)
    split = build_cut_face("CutSplit", 0.3)
    found = seam_grooves.lay([split])
    print(found.line())
    if (found.faces, len(found.split_at)) != (2, 1):
        failures.append("split face: %s" % found)


def main() -> int:
    failures: list[str] = []
    check_line(failures)
    check_cut_face(failures)
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
