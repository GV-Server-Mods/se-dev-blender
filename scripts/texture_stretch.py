"""List faces of exported models whose texture is smeared or stretched. Plain Python:

    python texture_stretch.py <model.mwm> [...]

For each triangle it compares the texture's largest and smallest scale on the surface: 1 is even, 3 means the picture is
three times longer one way than the other. Decals, glass, lamps and screens are left out. Two lists:
- SMEARED TEXTURE: single triangles over 100 cm2 with more than 10 to 1. Usual causes: a triangle across the line where
  the texture is mirrored, and round a wheel or pipe a face that runs from the end of the texture back to its start.
- STRETCHED TEXTURE: a material whose typical stretch, the median by area, is above 1.6 over at least 0.3 m2. Usual
  cause: one repeat of the texture fitted between two edges, whatever their distance in metres. Less than half of the
  material's area can be stretched without raising the median, so still look at each large part.
Both are lists to look at, not faults by themselves: of 500 vanilla block models 98 are on the first list and 28 on the
second. Look at each place listed, and at any count above the last export's. export_scenes.py prints the lists after
every export.
"""
from __future__ import annotations

import math
import os
import struct
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwm_mesh  # noqa: E402
from mwm_normals_vs_vanilla import tags  # noqa: E402

SMEAR, MIN_TRIANGLE = 10.0, 0.01                # ratio, square metres
STRETCH, MIN_SURFACE = 1.6, 0.3
MIN_SCALE = 0.02                                # texture repeats a metre; below it a face shows one plain spot
WITHOUT_PICTURE = ("emissive", "display", "screen", "voidmaterial")     # found anywhere in the material's name

Point = tuple[float, float, float]
Place = tuple[float, float]
Triangle = tuple[int, int, int]


@dataclass
class Smear:
    material: str
    ratio: float        # inf where the texture shrinks to a line
    area: float         # square metres
    centre: Point       # Blender axes, the exported scene's own origin


@dataclass
class Stretch:
    material: str
    ratio: float        # median by area
    area: float


@dataclass
class Findings:
    smears: list[Smear]
    stretches: list[Stretch]


def scales(corners: list[Point], places: list[Place]) -> tuple[float, float, float] | None:
    """Area, largest and smallest texture scale (repeats a metre) of one triangle; None if it has no area."""
    a, b, c = corners
    first = [q - p for p, q in zip(a, b)]
    second = [q - p for p, q in zip(a, c)]
    length = math.hypot(*first)
    if length < 1e-9:
        return None
    along = sum(p * q for p, q in zip(first, second)) / length
    height = math.sqrt(max(0.0, sum(q * q for q in second) - along * along))
    if height < 1e-9:
        return None
    (u0, v0), (u1, v1), (u2, v2) = places
    ux, vx = (u1 - u0) / length, (v1 - v0) / length
    uy, vy = (u2 - u0 - ux * along) / height, (v2 - v0 - vx * along) / height
    total, turn = ux * ux + uy * uy + vx * vx + vy * vy, abs(ux * vy - uy * vx)
    plus, minus = math.sqrt(total + 2 * turn), math.sqrt(max(0.0, total - 2 * turn))
    return length * height / 2, (plus + minus) / 2, (plus - minus) / 2


def median(values: list[tuple[float, float]]) -> float:
    """The ratio with half of the area below it, from (ratio, area) pairs."""
    half = sum(area for _, area in values) / 2
    for ratio, area in sorted(values):
        half -= area
        if half <= 0:
            return ratio
    return 0.0


def find(points: list[Point], places: list[Place], parts: list[tuple[str, str, list[Triangle]]]) -> Findings:
    smears: list[Smear] = []
    surfaces: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for material, technique, triangles in parts:
        if technique != "MESH" or any(word in material.lower() for word in WITHOUT_PICTURE):
            continue
        for triangle in triangles:
            corners = [points[i] for i in triangle]
            measured = scales(corners, [places[i] for i in triangle])
            if measured is None or measured[1] < MIN_SCALE:
                continue
            area, largest, smallest = measured
            ratio = largest / smallest if smallest > 1e-9 else math.inf
            surfaces[material].append((ratio, area))
            if ratio > SMEAR and area > MIN_TRIANGLE:
                x, y, z = (sum(axis) / 3 for axis in zip(*corners))
                smears.append(Smear(material, ratio, area, (x, -z, y)))
    typical = [Stretch(name, median(values), sum(area for _, area in values)) for name, values in surfaces.items()]
    stretches = [s for s in typical if s.ratio > STRETCH and s.area >= MIN_SURFACE]
    return Findings(sorted(smears, key=lambda s: -s.area), sorted(stretches, key=lambda s: -s.ratio))


def scan(mwm: str) -> Findings | None:
    """find() for one file; None for a stub that keeps its geometry in <name>_LOD0.mwm."""
    data, table = tags(mwm)
    if "Vertices" not in table or "TexCoords0" not in table:
        return None
    points, parts = mwm_mesh.read(mwm)
    at = table["TexCoords0"]
    count = struct.unpack_from("<i", data, at)[0]
    if count != len(points):
        return None
    flat = struct.unpack_from("<%de" % (2 * count), data, at + 4)
    return find(points, list(zip(flat[::2], flat[1::2])), parts)


def scan_bytes(data: bytes) -> Findings | None:
    """scan() for a model held in memory, such as the last export's."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "last.mwm")
        with open(path, "wb") as f:
            f.write(data)
        return scan(path)


def report(mwms: list[str], last: dict[str, bytes] | None = None) -> list[str]:
    """Lines to print: each list that has entries, its count in the last export, and up to 5 places."""
    lines: list[str] = []
    for mwm in mwms:
        now = scan(mwm)
        if now is None or not (now.smears or now.stretches):
            continue
        old = scan_bytes(last[mwm]) if last and mwm in last else None
        name = os.path.basename(mwm)
        if now.smears:
            lines.append("SMEARED TEXTURE: LOOK %s: %d%s" % (name, len(now.smears), _was(old and old.smears)))
            lines += ["  %-22s %.0f cm2 at (%.3f, %.3f, %.3f)" % (s.material, s.area * 1e4, *s.centre) for s in now.smears[:5]]
        if now.stretches:
            lines.append("STRETCHED TEXTURE: LOOK %s: %d%s" % (name, len(now.stretches), _was(old and old.stretches)))
            lines += ["  %-22s %.1f to 1 over %.1f m2" % (s.material, s.ratio, s.area) for s in now.stretches[:5]]
    return lines or ["SMEARED TEXTURE, STRETCHED TEXTURE: none in %d models" % len(mwms)]


def _was(old: list[Smear] | list[Stretch] | None) -> str:
    return "" if old is None else ", %d in the last export" % len(old)


if __name__ == "__main__":
    print("\n".join(report(sys.argv[1:])))
