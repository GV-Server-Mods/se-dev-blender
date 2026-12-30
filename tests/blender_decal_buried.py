"""decal_buried.faults() finds a decal under a raised face and one a storage step off its surface, and passes one on its
surface, in a recess, or under glass.

    blender -b --factory-startup --python tests/blender_decal_buried.py

Exits 1 on a failure. Not collected by unittest discovery: it needs mathutils.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import decal_buried  # noqa: E402

Point = tuple[float, float, float]


class Model:
    """Flat squares facing the game's +Y (up), in the layout mwm_mesh.read() returns."""

    def __init__(self) -> None:
        self.positions: list[Point] = []
        self.parts: list[decal_buried.Part] = []

    def square(self, technique: str, height: float, half: float, x: float = 0.0, facing_up: bool = True) -> "Model":
        n = len(self.positions)
        self.positions += [(x - half, height, -half), (x + half, height, -half), (x + half, height, half), (x - half, height, half)]
        triangles = [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        if not facing_up:
            triangles = [(a, c, b) for a, b, c in triangles]
        self.parts.append(("Mat", technique, triangles))
        return self


def plate_with_decal() -> Model:
    return Model().square("MESH", 0.0, 1.0).square("DECAL_CUTOUT", 0.0015, 0.1)


CASES: dict[str, tuple[Model, int]] = {
    "on its surface": (plate_with_decal(), 0),
    "under a face raised 8.6 mm": (plate_with_decal().square("MESH", 0.0101, 0.5), 2),
    "under a 10 mm part with a bottom face": (
        plate_with_decal().square("MESH", 0.005, 0.5, facing_up=False).square("MESH", 0.015, 0.5), 2),
    "under glass": (plate_with_decal().square("GLASS", 0.0101, 0.5), 0),
    "under a face turned away": (plate_with_decal().square("MESH", 0.0101, 0.5, facing_up=False), 0),
    "beside a raised face": (plate_with_decal().square("MESH", 0.0101, 0.5, x=0.7), 0),
    "30 mm below another part": (plate_with_decal().square("MESH", 0.0315, 0.5), 0),
}

# Decal height over a plate at 6.25 m, where the game's heights are 5.9 mm apart, or at 1.25 m, where they are 1.2 mm apart.
STAND_OFF: dict[str, tuple[float, float, int]] = {
    "flush 6 m out": (6.25195, 0.0, 0),
    "a storage step off 6 m out": (6.25195, 0.00586, 2),
    "two storage steps off 1 m out": (1.25, 0.0024, 0),
    "modelled 4 mm off 1 m out": (1.25, 0.004, 2),
}

failed = False
for name, (model, expected) in CASES.items():
    found = decal_buried.faults(model.positions, model.parts).buried
    ok = len(found) == expected and all(abs(hit.depth - 0.0086) < 1e-4 for hit in found if "8.6" in name)
    failed |= not ok
    print("%-4s %s: %d found, %d expected" % ("ok" if ok else "FAIL", name, len(found), expected))
for name, (plate, height, expected) in STAND_OFF.items():
    model = Model().square("MESH", plate, 1.0).square("DECAL_CUTOUT", plate + height, 0.1)
    found_floating = decal_buried.faults(model.positions, model.parts).floating
    ok = len(found_floating) == expected and not any(hit.sideways for hit in found_floating)
    failed |= not ok
    print("%-4s %s: %d found, %d expected" % ("ok" if ok else "FAIL", name, len(found_floating), expected))
sys.exit(1 if failed else 0)
