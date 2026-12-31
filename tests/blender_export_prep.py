"""export_prep: thin decals leave no degenerate face after the snap, large ones and folded seams come out clean, seams
round a block's side 6 m out stand a storage step off, or lie on the metal with flush=True, a decal object with a modifier, a file with nothing to export and a material with all its UVs at one point are reported.
A decal sunk no deeper than its vanilla part's only warns.

    blender -b --factory-startup --python tests/blender_export_prep.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import random
import sys
from typing import Callable

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts")]
import fake_seut  # noqa: E402

fake_seut.register()
import export_prep  # noqa: E402
from vanilla_baseline import VanillaModel  # noqa: E402

GAP = 0.0015            # m, a decal's height over its surface
CHAMFER = 0.025         # m
THIN_SEEDS = range(20)
LARGE_SEEDS = range(60)
FOLD_SEED = 38          # its first snap leaves a triangle; a second call then counted 7 design faults
DEGENERATE = "degenerate faces or normals"
SNAP_FAULTS = "Main decal snap faults (left / design)"
UNSNAPPED = "decals not snapped: apply the object's modifiers"


class Spot:
    """A turned flat spot far from the origin, where the game's vertex grid is coarse."""

    def __init__(self, rng: random.Random, reach: float) -> None:
        self.turn = Matrix.Rotation(rng.uniform(-1.2, 1.2), 3, "X") @ Matrix.Rotation(rng.uniform(-1.2, 1.2), 3, "Y")
        at = Vector([rng.choice((-1, 1)) * rng.uniform(0.5, 1) for _ in range(3)])
        self.at = at * (reach / max(abs(x) for x in at))

    def place(self, x: float, y: float, z: float) -> Vector:
        return self.at + self.turn @ Vector((x, y, z))


def quiet(_line: str) -> None:
    pass


def grid_faces(columns: int, rows: int) -> list[tuple[int, int, int, int]]:
    row = columns + 1
    return [(j * row + i, j * row + i + 1, (j + 1) * row + i + 1, (j + 1) * row + i) for j in range(rows) for i in range(columns)]


def add_body(main: bpy.types.Collection, vertices: list[Vector], faces: list[tuple[int, int, int, int]]) -> None:
    fake_seut.add_mesh(main, "Body", vertices, faces, [fake_seut.material("Paint")])


def add_plate(main: bpy.types.Collection, spot: Spot, rng: random.Random, cells: int, jitter: float) -> None:
    step = 0.6 / cells

    def along(i: int) -> float:
        inner = 0 < i < cells
        return i * step - 0.3 + (rng.uniform(-jitter, jitter) * step if inner else 0.0)
    vertices = [spot.place(along(i), along(j), 0) for j in range(cells + 1) for i in range(cells + 1)]
    add_body(main, vertices, grid_faces(cells, cells))


def add_decals(main: bpy.types.Collection, vertices: list[Vector], faces: list[tuple[int, ...]]) -> bpy.types.Object:
    return fake_seut.add_mesh(main, "Decals", vertices, faces, [fake_seut.material("Atlas4_Colorable", "DECAL_CUTOUT")])


def triangles(count: int) -> list[tuple[int, ...]]:
    return [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(count)]


def thin_decals(seed: int) -> None:
    rng = random.Random(seed)
    main, spot = fake_seut.new_main(), Spot(rng, 6.3)
    add_plate(main, spot, rng, 24, 0.0)
    vertices: list[Vector] = []
    for _ in range(60):
        x, y = rng.uniform(-0.25, 0.2), rng.uniform(-0.25, 0.2)
        length, height = rng.uniform(0.01, 0.04), rng.uniform(0.0003, 0.0015)
        turn = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z")
        for corner in ((0, 0, GAP), (length, 0, GAP), (length * rng.random(), height, GAP)):
            vertices.append(spot.place(*(turn @ Vector(corner) + Vector((x, y, 0)))))
    add_decals(main, vertices, triangles(60))


def large_decals(seed: int) -> bpy.types.Object:
    rng = random.Random(seed)
    main, spot = fake_seut.new_main(), Spot(rng, 6.5)
    add_plate(main, spot, rng, rng.choice((3, 6, 12, 40)), 0.3)
    vertices: list[Vector] = []
    for _ in range(8):
        x, y, width = rng.uniform(-0.28, 0.05), rng.uniform(-0.28, 0.05), rng.uniform(0.05, 0.24)
        vertices += [spot.place(x, y, GAP), spot.place(x + width, y, GAP),
                     spot.place(x, y + width * rng.uniform(0.2, 1), GAP)]
    return add_decals(main, vertices, triangles(8))


def seams_over_a_chamfer(seed: int) -> None:
    rng = random.Random(seed)
    main, spot, c = fake_seut.new_main(), Spot(rng, 5.0), CHAMFER
    profile = [(-0.3, 0.0), (0.0, 0.0), (c * 0.5, -c * 0.13), (c * 0.87, -c * 0.5), (c, -c), (c, -0.3)]
    vertices = [spot.place(x, i * 0.05 - 0.3, z) for i in range(13) for x, z in profile]
    add_body(main, vertices, grid_faces(len(profile) - 1, 12))
    line = [(-0.1, 0.0), *profile[1:5], (c, -0.1)]
    normals = [(0, 1), (0.13, 0.99), (0.38, 0.92), (0.7, 0.7), (0.97, 0.2), (1, 0)]
    laid: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    for i in range(8):
        first = len(laid)
        for y in (-0.27 + i * 0.06, -0.24 + i * 0.06):
            laid += [spot.place(x + nx * GAP, y, z + nz * GAP) for (x, z), (nx, nz) in zip(line, normals)]
        faces += [(first + k, first + k + 1, first + k + 7, first + k + 6) for k in range(5)]
    add_decals(main, laid, faces)


def seams_round_a_block(bend: str) -> bpy.types.Object:
    """Seams from a side 6.25 m out over a 14 mm bevel, round the block's corner or over its rim onto the top."""
    end = 6.25 if bend == "corner" else 1.25
    place: Callable[[float, float, float], Vector] = (
        (lambda x, other, along: Vector((x, other, along))) if bend == "corner" else
        (lambda x, other, along: Vector((x, along, other))))
    main, bevel, tilt = fake_seut.new_main(), 0.014, 0.4142
    body = [(6.25, end - 1), (6.25, end - bevel), (6.25 - bevel, end), (5.25, end)]
    add_body(main, [place(x, z, y) for y in (-1, 1) for x, z in body], grid_faces(3, 1))
    line = [(6.25 + GAP, end - 0.5), (6.25 + GAP, end - bevel + GAP * tilt), (6.25 - bevel + GAP * tilt, end + GAP), (5.75, end + GAP)]
    along = [y for i in range(6) for y in (-0.9 + 0.3 * i, -0.87 + 0.3 * i)]
    faces = [tuple(8 * i + k for k in quad) for i in range(6) for quad in grid_faces(3, 1)]
    seams = add_decals(main, [place(x, z, y) for y in along for x, z in line], faces)
    for ob in main.objects:
        if ob.data.polygons[0].normal.x < 0:
            ob.data.flip_normals()
    return seams


def side_gaps(bend: str, flush: bool) -> tuple[list[float], dict]:
    """Each stored seam corner's height over the block's side in mm once prepared, and the snap faults."""
    seams = seams_round_a_block(bend)
    side = export_prep._snap_ns()["pack"](np.array([[6.25, 0, 0]]))[0][0]
    bpy.context.view_layer.update()
    export_prep.prepare(quiet, flush=flush)
    stored = export_prep._snap_ns()["pack"](np.array([v.co for v in seams.data.vertices]))
    on_side = {i for p in seams.data.polygons if p.normal.x > 0.95 for i in p.vertices}
    return [float(stored[i][0] - side) * 1000 for i in sorted(on_side)], export_prep.check()[SNAP_FAULTS]


def collapsed_uvs(whole_material: bool) -> None:
    """A plate whose first face has all its UVs at one point, alone in its material or beside the other faces."""
    main = fake_seut.new_main()
    vertices = [Vector((x, y, 0)) for y in range(2) for x in range(4)]
    body = fake_seut.add_mesh(main, "Lamp", vertices, grid_faces(3, 1), [fake_seut.material("Paint"), fake_seut.material("Glass")])
    first = body.data.polygons[0]
    first.material_index = int(whole_material)
    for i in first.loop_indices:
        body.data.uv_layers.active.data[i].uv = (0.5, 0.5)


def sunk_decal(depth: float) -> None:
    """One decal triangle under a plate, less than the 2.5 mm the snap looks up."""
    rng = random.Random(0)
    main, spot = fake_seut.new_main(), Spot(rng, 1.0)
    add_plate(main, spot, rng, 6, 0.0)
    add_decals(main, [spot.place(x, y, -depth) for x, y in ((-0.1, -0.1), (0.1, -0.1), (-0.1, 0.1))], triangles(1))


def prepared(vanilla: list[VanillaModel] | None = None) -> dict[str, dict]:
    """What check() reports once prepare() has run on the open scene."""
    bpy.context.view_layer.update()
    export_prep.prepare(quiet, vanilla=vanilla)
    return export_prep.check()


def baseline_failures() -> list[str]:
    """A decal as deep as Keen's is let through as a warning; one 1 mm deeper, or with no baseline, is refused."""
    failures: list[str] = []
    sunk_decal(0.001)
    if not prepared()[SNAP_FAULTS] or export_prep.warnings():
        failures.append("a sunk decal without a baseline must be refused")
    keen = [VanillaModel("Keen", export_prep.main_faults())]
    sunk_decal(0.001)
    if (found := prepared(keen)[SNAP_FAULTS]) or not any("no worse than Keen" in w for w in export_prep.warnings().values()):
        failures.append("a decal as deep as Keen's must only warn: %s, warnings %s" % (found, export_prep.warnings()))
    sunk_decal(0.002)
    if not prepared(keen)[SNAP_FAULTS]:
        failures.append("a decal deeper than Keen's must be refused")
    return failures


def main() -> int:
    failures: list[str] = []
    fake_seut.new_main()
    if not export_prep.check()["nothing to export"]:
        failures.append("a file with no exported mesh must be reported")
    for seed in THIN_SEEDS:
        thin_decals(seed)
        if found := prepared()[DEGENERATE]:
            failures.append("thin decals %d: %s" % (seed, found))
    for seed in LARGE_SEEDS:
        large_decals(seed)
        if found := prepared()[SNAP_FAULTS]:
            failures.append("large decals %d: %s" % (seed, found))
    seams_over_a_chamfer(FOLD_SEED)
    if found := prepared()[SNAP_FAULTS]:
        failures.append("seams over a chamfer: %s" % found)
    # The plain snap fails on the corner's narrow bevel, so only the rim shows its storage step.
    for bend, flush, wanted in (("rim", False, 5.86), ("rim", True, 0.0), ("corner", True, 0.0)):
        found_gaps, faults = side_gaps(bend, flush)
        if faults or not found_gaps or any(abs(gap - wanted) > 0.01 for gap in found_gaps):
            failures.append("side seams, %s, flush %s: %s, gaps %s mm" % (bend, flush, faults, sorted(set(found_gaps))))
    large_decals(0).modifiers.new("Bevel", "BEVEL")
    if list(prepared()[UNSNAPPED].values()) != [["Bevel"]]:
        failures.append("a decal object with a modifier must be reported")
    for whole_material, wanted in ((True, {"Lamp": "all UVs at one point: Glass"}), (False, {})):
        collapsed_uvs(whole_material)
        if (found := export_prep.check()[export_prep.BAD_UV]) != wanted:
            failures.append("collapsed UVs, whole material %s: %s" % (whole_material, found))
    failures += baseline_failures()
    for f in failures:
        print("FAIL", f)
    print("%d failure(s)" % len(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
