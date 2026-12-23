"""keen_check: a decal's variant is judged against the metal under it, and the stretch rule by atlas piece, not by shape.

    blender -b --factory-startup --python tests/blender_keen_decals.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts")]
import fake_seut  # noqa: E402

fake_seut.register()
import keen_check  # noqa: E402

Box = tuple[float, float, float, float]     # x0, y0, x1, y1, or u0, v0, u1, v1
HEIGHT = 0.0015
SEAM_V = (0.4834, 0.5166)       # Atlas4 piece 3
BAND_V = (0.0166, 0.1006)       # Atlas4 piece 6
BAND_WIDTH = 0.05


def corners(box: Box) -> list[tuple[float, float]]:
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def add_plate(main: bpy.types.Collection) -> None:
    """One flat face area, a quarter painted and three quarters very dark."""
    vertices = [(x, y, 0.0) for y in (-0.5, 0.5) for x in (-1.0, -0.5, 1.0)]
    metals = [fake_seut.material("PaintedMetal_Colorable"), fake_seut.material("PaintedMetal_VeryDark")]
    plate = fake_seut.add_mesh(main, "Body", vertices, [(0, 1, 4, 3), (1, 2, 5, 4)], metals)
    plate.data.polygons[1].material_index = 1


def add_decals(main: bpy.types.Collection, mat: str, laid: list[tuple[Box, Box]]) -> None:
    vertices = [(x, y, HEIGHT) for place, _ in laid for x, y in corners(place)]
    faces = [tuple(range(4 * i, 4 * i + 4)) for i in range(len(laid))]
    ob = fake_seut.add_mesh(main, mat, vertices, faces, [fake_seut.material(mat, "DECAL_CUTOUT")])
    for loop, uv in zip(ob.data.uv_layers[0].data, [c for _, box in laid for c in corners(box)]):
        loop.uv = uv


def band_length(stretch: float) -> float:
    return BAND_WIDTH / (BAND_V[1] - BAND_V[0]) * stretch


def main() -> int:
    main_col = fake_seut.new_main()
    add_plate(main_col)
    chopped = [((-0.95, -0.4 + 0.1 * i, -0.89, -0.37 + 0.1 * i), (0.20, SEAM_V[0], 0.23, SEAM_V[1])) for i in range(6)]
    add_decals(main_col, "Atlas4_Colorable", chopped)
    share, length = 0.7, band_length(3.0) * 0.7
    bands = [((-0.4, -0.45 + 0.12 * i, -0.4 + length, -0.45 + 0.12 * i + BAND_WIDTH), (0.0, BAND_V[0], share, BAND_V[1]))
             for i in range(6)]
    add_decals(main_col, "Atlas4_VeryDark", bands)
    bpy.context.view_layer.update()
    survey = keen_check.survey(["--grid", "large", "--scene", bpy.context.scene.name])
    measures = keen_check.measures(survey)
    metal_under = {d["mat"]: d["hmat"] for d in survey["decals"]}
    print(metal_under, measures["decal_variant"], measures["decal_stretch_ok"])
    failures: list[str] = []
    if metal_under != {"Atlas4_Colorable": "PaintedMetal_Colorable", "Atlas4_VeryDark": "PaintedMetal_VeryDark"}:
        failures.append("the metal under each decal: %s" % metal_under)
    if measures["decal_variant"] != 1:
        failures.append("decal_variant: %s" % measures["decal_variant"])
    if measures["decal_stretch_ok"] != 0:
        failures.append("only the six stretched bands count, all of them bad: %s" % measures["decal_stretch_ok"])
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
