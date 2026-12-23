"""seam_joints.check() finds a broken mitre, a sharp corner, a mix of corner styles and an inside-out decal face, and
passes a chamfered corner. It reads mitred ends whose U follows the line, and says so when it read no line face.

    blender -b --factory-startup --python tests/blender_seam_joints.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import seam_joints  # noqa: E402

V0, V1 = seam_joints.BANDS["PanelingColorable"]
HALF = 0.0185           # half a 37 mm line
LIFT = 0.0015

Section = tuple[Vector, Vector]     # a line's two side corners across one point of its path, right then left


def sections(path: list[tuple[float, float]]) -> list[Section]:
    """Mitred cross-sections at each point of a flat path, sides from the averaged tangent."""
    pts = [Vector((x, y, LIFT)) for x, y in path]
    out = []
    for i, p in enumerate(pts):
        before = (p - pts[i - 1]).normalized() if i > 0 else None
        after = (pts[i + 1] - p).normalized() if i + 1 < len(pts) else None
        tangent = ((before or after) + (after or before)).normalized()
        side = Vector((-tangent.y, tangent.x, 0.0))
        stretch = 1.0 / max(side.dot(Vector((-(after or before).y, (after or before).x, 0.0))), 1e-6)
        out.append((p - side * HALF * stretch, p + side * HALF * stretch))
    return out


def add_faces(verts: list[Vector], faces: list[tuple[int, ...]], uvs: list[tuple[float, float]],
              start: Section, end: Section) -> None:
    """One line face from start to end, wound to face +Z, U measured along the line (0.5 per metre) from its start."""
    n = len(verts)
    corners = [start[0], end[0], end[1], start[1]]
    verts += corners
    origin = (start[0] + start[1]) / 2
    along = ((end[0] + end[1]) / 2 - origin).normalized()
    uvs += [(0.2 + 0.5 * (p - origin).dot(along), v) for p, v in zip(corners, (V0, V0, V1, V1))]
    faces.append((n, n + 1, n + 2, n + 3))


def line_mesh(name: str, runs: list[list[Section]], flip_last: bool = False) -> bpy.types.Object:
    verts: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    uvs: list[tuple[float, float]] = []
    for run in runs:
        for start, end in zip(run, run[1:]):
            add_faces(verts, faces, uvs, start, end)
    if flip_last:
        faces[-1] = tuple(reversed(faces[-1]))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            layer.data[li].uv = uvs[vi]
    me.materials.append(bpy.data.materials.new("PanelingColorable"))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def folded_line(name: str, with_wedge: bool) -> bpy.types.Object:
    """Two pieces of a straight line whose cuts slant apart by 4 mm at one side, with or without the triangle between."""
    right, left = Vector((0.0, -HALF, LIFT)), Vector((0.0, HALF, LIFT))
    first = [(right - Vector((0.3, 0, 0)), left - Vector((0.3, 0, 0))), (right, left)]
    second = [(right, left + Vector((0.004, 0, 0))), (right + Vector((0.3, 0, 0)), left + Vector((0.3, 0, 0)))]
    ob = line_mesh(name, [first, second])
    if with_wedge:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        uv = bm.loops.layers.uv.active
        face = bm.faces.new([bm.verts.new(p) for p in (right, left + Vector((0.004, 0, 0)), left)])
        for loop, v in zip(face.loops, (V0, V1, V1)):
            loop[uv].uv = (0.35, v)
        bm.to_mesh(ob.data)
        bm.free()
    return ob


def check_fold_triangles(failures: list[str]) -> None:
    for with_wedge, expected in ((True, 0), (False, 1)):
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        folded_line("Folded", with_wedge)
        report = seam_joints.check(bpy.context.scene)
        if len(report.joints) != 1 or len(report.broken()) != expected:
            failures.append("fold triangle %s: %s" % (with_wedge, report.text()))


def surface() -> None:
    me = bpy.data.meshes.new("Deck")
    me.from_pydata([(-1, -1, 0), (5, -1, 0), (5, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(bpy.data.materials.new("Paint"))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Deck", me))


def build() -> None:
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    surface()
    chamfered = sections([(0, 0), (0.3, 0), (0.32, 0.02), (0.32, 0.3)])
    sharp = sections([(1, 0), (1.3, 0), (1.3, 0.3)])
    square = sections([(2, 0), (2.3, 0)])
    slanted_start = (Vector((2.31, -HALF, LIFT)), Vector((2.29, HALF, LIFT)))
    slanted_end = (Vector((2.6, -HALF, LIFT)), Vector((2.6, HALF, LIFT)))
    lone = sections([(3, 0), (3.3, 0)])
    line_mesh("Lines", [chamfered, sharp, square, [slanted_start, slanted_end], lone], flip_last=True)


def main() -> int:
    failures = []
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    surface()
    if "NOTHING CHECKED" not in seam_joints.check(bpy.context.scene).text():
        failures.append("a file with no line faces must say NOTHING CHECKED")
    check_fold_triangles(failures)
    build()
    report = seam_joints.check(bpy.context.scene)
    print(report.text())
    if len(report.joints) != 4:
        failures.append("joints: %d" % len(report.joints))
    if len(report.broken()) != 1 or not math.isclose(report.broken()[0].gap, 0.01, abs_tol=1e-4):
        failures.append("broken: %s" % [(j.gap, j.turn) for j in report.broken()])
    if len(report.sharp()) != 1 or not math.isclose(report.sharp()[0].turn, 90.0, abs_tol=0.5):
        failures.append("sharp: %s" % [j.turn for j in report.sharp()])
    if report.styles() != {"CHAMFER": 1, "SHARP": 1}:
        failures.append("styles: %s" % report.styles())
    if sum(len(v) for v in report.inside_out.values()) != 1:
        failures.append("inside out: %s" % report.inside_out)
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
