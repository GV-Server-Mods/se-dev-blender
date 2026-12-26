"""mesh_faults.find(): a part wound inside out, a slot between two parts, and two faces that partly share a plane.

    blender -b --factory-startup --python tests/blender_mesh_faults.py

Exits 1 on a failure. Not collected by unittest discovery: it needs mathutils.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import mesh_faults  # noqa: E402

Point = tuple[float, float, float]
QUADS = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))     # outward, Blender's winding
TOP = 1


class Model:
    """Boxes in Blender axes, held as mwm_mesh.read() returns a model."""

    def __init__(self) -> None:
        self.positions: list[Point] = []
        self.parts: list[mesh_faults.Part] = []

    def box(self, low: Point, high: Point, *, inside_out: bool = False, open_top: bool = False) -> "Model":
        (x0, y0, z0), (x1, y1, z1), base = low, high, len(self.positions)
        corners = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        self.positions += [(x, z, -y) for x, y, z in corners]
        quads = [q for i, q in enumerate(QUADS) if not (open_top and i == TOP)]
        triangles = [t for a, b, c, d in quads for t in ((a, b, c), (a, c, d))]
        order = (0, 1, 2) if inside_out else (0, 2, 1)      # the game's winding is the other way round
        self.parts.append(("PaintedMetal", "MESH", [tuple(base + t[i] for i in order) for t in triangles]))
        return self

    def counts(self) -> tuple[int, bool, int]:
        found = mesh_faults.find(self.positions, self.parts)
        return len(found.inside_out), bool(found.gaps), len(found.overlaps)


def body() -> Model:
    return Model().box((-1, -1, -1), (1, 1, 0))


CASES = {
    "a closed box": (body(), (0, False, 0)),
    "a loose part wound inside out": (body().box((-.2, -.2, .5), (.2, .2, .8), inside_out=True), (12, False, 0)),
    "a lid 9 mm above an open box": (
        Model().box((-1, -1, -1), (1, 1, 0), open_top=True).box((-1, -1, .009), (1, 1, .1)), (0, True, 0)),
    "a lid resting on an open box": (
        Model().box((-1, -1, -1), (1, 1, 0), open_top=True).box((-1, -1, -.001), (1, 1, .1)), (0, False, None)),
    "a small block flush with the big one's top": (body().box((.5, -.2, -.5), (1.5, .2, 0)), (0, False, None)),
    "the same block 5 mm lower": (body().box((.5, -.2, -.5), (1.5, .2, -.005)), (0, False, 0)),
}


def main() -> int:
    failures = 0
    for name, (model, (backs, gap, shared)) in CASES.items():
        found = model.counts()
        good = found[:2] == (backs, gap) and (found[2] == shared if shared is not None else True)
        if "flush" in name:
            good = good and found[2] > 0
        print("%s %s: %s" % ("ok  " if good else "FAIL", name, found))
        failures += not good
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
