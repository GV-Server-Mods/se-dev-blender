"""shading_check passes smooth low-poly round shapes shaded as Keen shades them, and still fails a flat panel pulled over
by a bevel, a lone soft fold and a round end cut into hard facets. A user's `faceted` mark and a vanilla baseline turn
a fault into a warning, and only a fault the baseline has as badly.

    blender -b --factory-startup --python tests/blender_shading_round.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
from dataclasses import dataclass
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts")]
import fake_seut  # noqa: E402

fake_seut.register()
import shading_check  # noqa: E402
from vanilla_baseline import Fault, VanillaModel  # noqa: E402

TILT, FACETS = "flat-face tilt", "hard facets"


@dataclass
class Row:
    """One line of points across a swept shape, with the normal its corners take; None: the mean of the faces there."""
    points: list[Vector]
    normal: Vector | None = None


def sweep(name: str, rows: list[Row], hard: bool = False, closed: bool = False) -> bpy.types.Mesh:
    """Triangulated strips between rows of points, smooth across every edge, or hard along the rows."""
    width = len(rows[0].points)
    vertices = [p for row in rows for p in row.points]
    faces = []
    for r in range(len(rows) if closed else len(rows) - 1):
        a, b = r * width, (r + 1) % len(rows) * width
        for i in range(width - 1):
            faces += [(a + i, b + i, b + i + 1), (a + i, b + i + 1, a + i + 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vertices, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    if hard:
        for e in me.edges:
            e.use_edge_sharp = abs(e.vertices[0] - e.vertices[1]) < width and abs(e.vertices[0] - e.vertices[1]) == 1
    me.update()
    normals = [Vector(c.vector) for c in me.corner_normals]
    if not hard:
        for loop in me.loops:
            chosen = rows[loop.vertex_index // width].normal
            normals[loop.index] = chosen or normals[loop.index]
    me.normals_split_custom_set([tuple(n) for n in normals])
    return me


def slot_end(hard: bool = False) -> bpy.types.Mesh:
    """A 2 m flat side running into a half round of 15 degree folds; the flat side keeps its own normal, as Keen's do."""
    def across(x: float, y: float) -> list[Vector]:
        return [Vector((x, y, 0.0)), Vector((x, y, 0.4))]
    rows = [Row(across(-2.0, 1.0), Vector((0, 1, 0)))]
    for i in range(13):
        turn = math.radians(90 - 15 * i)
        ahead = Vector((0, 1, 0)) if i == 0 else Vector((0, -1, 0)) if i == 12 else None
        rows.append(Row(across(math.cos(turn), math.sin(turn)), ahead))
    rows.append(Row(across(-2.0, -1.0), Vector((0, -1, 0))))
    rows.reverse()
    return sweep("SlotEnd", rows, hard)


def tire_body() -> bpy.types.Mesh:
    """A tire's side and tread: uneven bands, 5 to 60 cm wide, round a 24-sided wheel."""
    profile = [(1.0, 0.45), (1.15, 0.5), (1.45, 0.48), (1.62, 0.38), (1.68, 0.3), (1.68, -0.3), (1.62, -0.38), (1.45, -0.48),
               (1.15, -0.5), (1.0, -0.45)]
    rows = [Row([Matrix.Rotation(math.tau * i / 24, 3, "Z") @ Vector((r, 0, z)) for r, z in profile]) for i in range(24)]
    return sweep("Tire", rows, closed=True)


def true_round(radius: float, tube: float, at: Vector) -> Vector:
    """The normal of a perfect ring tube at a point near its skin."""
    round_it = Vector((at.x, at.y, 0)).normalized()
    return (at - round_it * radius).normalized() if tube else round_it


def uneven_tire() -> bpy.types.Mesh:
    """The skin of a tire between two open edges, in uneven triangles, lit as the perfect round: a wheel at Keen's count."""
    rng, radius, tube = random.Random(4), 1.2, 0.5
    around, across = 36, 9
    me = bpy.data.meshes.new("UnevenTire")
    bm = bmesh.new()
    grid = []
    for i in range(around):
        line = []
        for k in range(across):
            turn = math.tau * (i + rng.uniform(-0.3, 0.3)) / around
            lean = math.radians(-60 + 120 * (k + (rng.uniform(-0.3, 0.3) if 0 < k < across - 1 else 0)) / (across - 1))
            out = radius + tube * math.cos(lean)
            line.append(bm.verts.new((out * math.cos(turn), out * math.sin(turn), tube * math.sin(lean))))
        grid.append(line)
    for i in range(around):
        a, b = grid[i], grid[(i + 1) % around]
        for k in range(across - 1):
            corners = (a[k], b[k], b[k + 1], a[k + 1])
            turn_it = rng.random() < 0.5
            for tri in ((0, 1, 2), (0, 2, 3)) if turn_it else ((0, 1, 3), (1, 2, 3)):
                bm.faces.new([corners[t] for t in tri]).smooth = True
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set([tuple(true_round(radius, tube, me.vertices[loop.vertex_index].co)) for loop in me.loops])
    return me


def cone() -> bpy.types.Mesh:
    rows = [Row([Matrix.Rotation(math.tau * i / 12, 3, "Z") @ Vector((r, 0, z)) for r, z in ((1.0, 0.0), (0.4, 1.0))])
            for i in range(12)]
    return sweep("Cone", rows, closed=True)


def bevelled_panel(turns: int, normal: Vector | None) -> bpy.types.Mesh:
    """Two 1 m panels at a right angle, joined by 2 cm strips; the edge row of the first panel takes `normal`."""
    def across(x: float, z: float) -> list[Vector]:
        return [Vector((x, 0.0, z)), Vector((x, 1.0, z))]
    x, z = 0.0, 0.0
    rows = [Row(across(-1.0, 0.0), Vector((0, 0, 1))), Row(across(0.0, 0.0), normal)]
    for i in range(turns):
        down = math.radians(90 * (i + 1) / (turns + 1))
        x, z = x + 0.02 * math.cos(down), z - 0.02 * math.sin(down)
        rows.append(Row(across(x, z)))
    rows.append(Row(across(x, z - 1.0), Vector((1, 0, 0))))
    return sweep("Panel", rows)


def narrow_smear() -> bpy.types.Mesh:
    """Three 20 cm strips of a round, 2 m long, the last one pulled over along its free side only."""
    rows, x, z = [], 0.0, 0.0
    for i in range(4):
        down = math.radians(15 * i)
        rows.append(Row([Vector((x, 0, z)), Vector((x, 2, z))], Vector((math.sin(down), 0, math.cos(down)))))
        x, z = x + 0.2 * math.cos(down), z - 0.2 * math.sin(down)
    last = math.radians(30)
    rows[2].normal, rows[3].normal = Vector((math.sin(last), 0, math.cos(last))), Vector((math.sin(last * 2), 0, math.cos(last * 2)))
    return sweep("Narrow", rows)


def soft_fold() -> bpy.types.Mesh:
    """Two 1 m panels meeting at 24 degrees, shaded as one curve."""
    turn = math.radians(24)
    end = Vector((math.cos(turn), 0, -math.sin(turn)))
    rows = [Row([at, at + Vector((0, 1, 0))]) for at in (Vector((-1, 0, 0)), Vector((0, 0, 0)), end)]
    return sweep("Fold", rows)


def faults(me: bpy.types.Mesh, scale: float = 1.0) -> list[str]:
    return shading_check.inspect_mesh(me, is_main=True, matrix=Matrix.Scale(scale, 4))


def survey(me: bpy.types.Mesh, vanilla: list[VanillaModel], faceted: str = "") -> shading_check.Report:
    main = fake_seut.new_main()
    ob = bpy.data.objects.new("End.001", me)
    main.objects.link(ob)
    if faceted:
        ob[shading_check.FACETED] = faceted
    return shading_check.survey(vanilla=vanilla)


def check_shapes() -> list[str]:
    failures = []
    for me in (slot_end(), tire_body(), uneven_tire(), cone()):
        if found := faults(me):
            failures.append(f"a smooth {me.name} was flagged: {found}")
    tiny = slot_end()
    tiny.transform(Matrix.Scale(100, 4))
    if found := faults(tiny, scale=0.01):
        failures.append(f"a part stored in centimetres was measured in the wrong unit: {found}")
    slope = Vector((math.sin(math.radians(22.5)), 0, math.cos(math.radians(22.5))))
    bad = {"a panel beside a plain-smoothed chamfer": (bevelled_panel(1, None), TILT),
           "a panel leaning onto its bevel's first strip": (bevelled_panel(3, slope), TILT),
           "a lone soft fold": (soft_fold(), TILT),
           "a narrow strip pulled over along one side": (narrow_smear(), TILT),
           "a round end cut into hard facets": (slot_end(hard=True), FACETS)}
    for name, (me, kind) in bad.items():
        if not any(text.startswith(kind) for text in faults(me)):
            failures.append(f"{name} was not flagged as {kind}: {faults(me)}")
    return failures


def check_excuses() -> list[str]:
    failures = []
    marked = survey(slot_end(hard=True), [], faceted="octagonal tower, user's words")
    if marked.faults or len(marked.warnings) != 1:
        failures.append(f"a part marked faceted should warn only: {marked}")
    if not survey(bevelled_panel(1, None), [], faceted="yes").faults:
        failures.append("the faceted mark hid a tilted panel")
    ours = shading_check.inspect_faults(bevelled_panel(1, None), is_main=True)[0]
    as_bad = VanillaModel("Keen", {"End": [ours]})
    shared = survey(bevelled_panel(1, None), [as_bad])
    if shared.faults or "no worse than Keen" not in " ".join(shared.warnings.values()):
        failures.append(f"a fault Keen's part shares should warn only: {shared}")
    cut = bevelled_panel(1, None)
    bm = bmesh.new()
    bm.from_mesh(cut)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.5, 0), plane_no=(0, 1, 0))
    bm.to_mesh(cut)
    bm.free()
    if (found := survey(cut, [as_bad])).faults:
        failures.append(f"Keen's part with its faces cut in two should still match it: {found}")
    milder = {"fewer places": Fault(ours.kind, ours.count - 1, ours.worst, ""),
              "a smaller lean": Fault(ours.kind, ours.count, ours.worst - 5, ""),
              "another kind": Fault("z-fight", ours.count, ours.worst, "")}
    for name, theirs in milder.items():
        if not survey(bevelled_panel(1, None), [VanillaModel("Keen", {"End": [theirs]})]).faults:
            failures.append(f"a fault worse than Keen's ({name}) passed")
    if not survey(bevelled_panel(1, None), [VanillaModel("Keen", {"Other": [ours]})]).faults:
        failures.append("a part with no namesake in the vanilla model passed")
    return failures


def main() -> int:
    failures = check_shapes() + check_excuses()
    for failure in failures:
        print(f"FAIL: {failure}")
    if failures:
        return 1
    print("PASS: round shapes pass smooth and fail faceted; bevelled panels fail; excuses only cover what they name")
    return 0


sys.exit(main())
