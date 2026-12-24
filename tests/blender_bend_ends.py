"""bend_ends.check() reports a line that stops where a rounded corner begins, which line_ends.check() passes as "edge",
and passes lines that reach a rim, a wall or the far side of the corner.

    blender -b --factory-startup --python tests/blender_bend_ends.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import bend_ends  # noqa: E402
import line_ends  # noqa: E402

V0, V1 = line_ends.BANDS["PanelingColorable"]
HALF, LIFT = 0.008, 0.0015          # half a 16 mm line; its height over the plate
RADIUS, LONG, DROP = 0.040, 0.40, 0.30

Point = tuple[float, float]         # x along the plate, z up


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


def line(side: list[Point]) -> bpy.types.Object:
    ob = sheet("Line", side, HALF, "PanelingColorable")
    layer = ob.data.uv_layers.new(name="UVMap")
    for loop in ob.data.loops:
        v = V0 if ob.data.vertices[loop.vertex_index].co.y < 0 else V1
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


def run(plate: list[Point], path: list[Point], wall_at: float | None = None) -> tuple[bend_ends.Report, line_ends.Report]:
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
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
    sys.exit(1 if failures else 0)


main()
