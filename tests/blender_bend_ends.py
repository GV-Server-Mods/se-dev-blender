"""bend_ends.check() reports a line that stops where a rounded corner begins, which line_ends.check() passes as "edge",
and passes lines that reach a rim, a wall or the far side of the corner. line_ends.check() reports a line that stops on
both sides of a bevelled corner as CORNER, reads lines as wide as Keen's, and names the strips it didn't read.

    blender -b --factory-startup --python tests/blender_bend_ends.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys
from collections.abc import Callable

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import bend_ends  # noqa: E402
import line_ends  # noqa: E402

V0, V1 = line_ends.BANDS["PanelingColorable"]
HALF, LIFT = 0.008, 0.0015          # half a 16 mm line; its height over the plate
RADIUS, LONG, DROP = 0.040, 0.40, 0.30
BEVEL = 0.012

Point = tuple[float, float]         # x along the plate, z up
Expect = Callable[[str, bool, object], None]


def corner(radius: float) -> list[Point]:
    """The plate's side view: flat along +X, a quarter round, then down."""
    return [(radius * math.sin(math.radians(a)), radius * math.cos(math.radians(a)) - radius) for a in range(0, 91, 15)]


def mesh_object(name: str, verts: list[Vector], faces: list[tuple[int, ...]], material: str) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(bpy.data.materials.get(material) or bpy.data.materials.new(material))
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sheet(name: str, side: list[Point], half: float, material: str) -> bpy.types.Object:
    """A strip of quads along a side view, facing up and out."""
    verts = [Vector((x, y, z)) for x, z in side for y in (-half, half)]
    return mesh_object(name, verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(side) - 1)], material)


def line(side: list[Point], material: str = "PanelingColorable", strip: line_ends.Band = (V0, V1)) -> bpy.types.Object:
    ob = sheet("Line", side, HALF, material)
    layer = ob.data.uv_layers.new(name="UVMap")
    for loop in ob.data.loops:
        v = strip[0] if ob.data.vertices[loop.vertex_index].co.y < 0 else strip[1]
        layer.data[loop.index].uv = (0.3, v)
    return ob


def lifted(side: list[Point]) -> list[Point]:
    """The same side view LIFT off the surface."""
    out = []
    for i, (x, z) in enumerate(side):
        (ax, az), (bx, bz) = side[max(i - 1, 0)], side[min(i + 1, len(side) - 1)]
        size = math.hypot(bx - ax, bz - az)
        out.append((x - (bz - az) / size * LIFT, z + (bx - ax) / size * LIFT))
    return out


def clear() -> None:
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)


def bevelled(pieces: list[tuple[int, int]], material: str = "PanelingColorable", strip: line_ends.Band = (V0, V1),
             post: bool = False, step: float = 0.0) -> line_ends.Report:
    """A line over a 12 mm bevel, laid as these runs of its four points (0 and 1 on the top, 2 and 3 down the side). step lifts
    the run over the bevel off the others."""
    clear()
    side = [(-LONG, 0.0), (0.0, 0.0), (BEVEL, -BEVEL), (BEVEL, -DROP)]
    sheet("Plate", side, 0.2, "PaintedMetal_Colorable")
    points = lifted(side)
    for first, last in pieces:
        rise = step if (first, last) == (1, 2) else 0.0
        line([(points[i][0] + rise, points[i][1] + rise) for i in (first, last)], material, strip)
    if post:
        sheet("Post", [(-0.02, 0.0), (-0.02, 0.05), (0.06, 0.05), (0.06, -0.04), (BEVEL, -0.04)], 0.05, "PaintedMetal_Colorable")
    scene = bpy.context.scene
    return line_ends.check(scene, scene.objects)


def check_corners(expect: Expect) -> None:
    stops, whole = [(0, 1), (2, 3)], [(0, 1), (1, 2), (2, 3)]
    report = bevelled(stops)
    expect("a line that stops on both sides of a bevel is a CORNER at each end",
           [f.kind for f in report.faults] == ["CORNER"] * 2 and all(16 < f.amount < 20 for f in report.faults), report.text())
    report = bevelled(stops + [(1, 1), (2, 2)])
    expect("a collapsed piece at the corner doesn't join it", report.kinds["CORNER"] == 2, report.text())
    report = bevelled(whole)
    expect("a line carried over the bevel passes", not report.faults and not report.not_read, report.text())
    report = bevelled(whole, step=0.006)
    expect("a piece over the bevel that stands 6 mm off the others still carries the line", not report.kinds["CORNER"], report.text())
    report = bevelled(stops, post=True)
    expect("a corner inside a post passes", not report.faults, report.text())
    report = bevelled([(0, 1)])
    expect("a line on one side only passes", not report.faults, report.text())
    report = bevelled(stops, "Atlas4_Darker", (0.4756, 0.5230))
    expect("a line with Keen's wider V is read", report.kinds["CORNER"] == 2 and not report.not_read, report.text())
    report = bevelled(stops, strip=(V0 - 0.004, V1 + 0.004))
    expect("a strip just outside the known one is named", "NOTHING READ" in report.text() and "NOT READ PanelingColorable: 2 faces" in report.text(),
           report.text())
    report = bevelled(stops, strip=(0.1, 0.2))
    expect("another piece of the atlas isn't", not report.not_read, report.text())


def run(plate: list[Point], path: list[Point], wall_at: float | None = None) -> tuple[bend_ends.Report, line_ends.Report]:
    clear()
    sheet("Plate", plate, 0.2, "PaintedMetal_Colorable")
    line(lifted(path))
    if wall_at is not None:
        wall = [Vector((wall_at, y, z)) for y, z in ((-0.1, 0.0), (0.1, 0.0), (0.1, 0.1), (-0.1, 0.1))]
        mesh_object("Wall", wall, [(0, 3, 2, 1)], "PaintedMetal_Colorable")
    scene = bpy.context.scene
    return bend_ends.check(scene, scene.objects), line_ends.check(scene, scene.objects)


def main() -> None:
    curve = corner(RADIUS)
    rounded = [(-LONG, 0.0), *curve, (RADIUS, -DROP)]
    sharp = [(-LONG, 0.0), (0.0, 0.0), (0.0, -DROP)]
    failures = []

    def expect(what: str, ok: bool, seen: object) -> None:
        print(("ok    " if ok else "FAIL  ") + what)
        if not ok:
            failures.append(what)
            print("      ", seen)

    bend, old = run(rounded, [(-LONG, 0.0), (0.0, 0.0)])
    expect("a line that stops where the corner begins is a fault", len(bend.faults) == 1 and "turning 90" in bend.faults[0], bend.text())
    expect("line_ends.py passes that same line", not old.faults, old.text())
    bend, _ = run(rounded, rounded)
    expect("a line round the corner to the far rim passes", not bend.faults and sum(bend.kinds.values()) == 2, bend.text())
    bend, _ = run(sharp, [(-LONG, 0.0), (0.0, 0.0)])
    expect("a line that stops at a sharp rim passes", not bend.faults and sum(bend.kinds.values()) == 2, bend.text())
    bend, _ = run(sharp, [(-LONG, 0.0), (-0.2, 0.0)], wall_at=-0.2)
    expect("a line that stops at a wall passes", not bend.faults, bend.text())
    bend, _ = run(sharp, [(-LONG, 0.0), (-0.2, 0.0)], wall_at=-0.1)
    expect("a line 100 mm short of a wall is a fault", len(bend.faults) == 1 and "before wall" in bend.faults[0], bend.text())
    for ob in [o for o in bpy.data.objects if o.name.startswith("Line")]:
        bpy.data.objects.remove(ob)
    empty = bend_ends.check(bpy.context.scene, bpy.context.scene.objects)
    expect("no line at all says so", "NOTHING CHECKED" in empty.text(), empty.text())
    check_corners(expect)
    sys.exit(1 if failures else 0)


main()
