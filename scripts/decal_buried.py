"""List decal triangles of exported models that lie more than 2.5 mm under another surface, up to 20 mm deep.

    blender -b --factory-startup --python decal_buried.py -- <model.mwm> [...]

decal_snap.py looks for a decal's surface from 2.5 mm above the decal. When a face has been raised further than that
over the decal, the search starts below that face, finds the old surface and reports a healthy gap. This check looks
down from 20 mm above instead, at 7 points of each decal triangle, and lists a triangle when 4 or more of them have
a face pointing the same way in between. Faces pointing the other way are skipped: the game does not draw them.
Keen's own models tuck some decals under thin parts, so the list is for looking at, not a fault by itself: more
triangles than the last export had, or any on a surface you edited, means an edit has covered its decals.
export_scenes.py prints the list after every export, next to the last export's count.
"""
from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass

from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwm_mesh  # noqa: E402

DECAL_TECHNIQUES = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT"}
SEE_THROUGH = {"GLASS", "HOLO", "SHIELD", "ALPHA_MASKED"}
REACH, SNAP_REACH = 0.020, 0.0025       # metres above the decal; below SNAP_REACH decal_snap.py judges the gap
MIN_COVERED = 4
SAMPLES = ((.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))

Triangle = tuple[int, int, int]
Part = tuple[str, str, list[Triangle]]  # material, technique, triangles, as mwm_mesh.read() returns them


@dataclass
class BuriedDecal:
    material: str
    depth: float
    centre: Vector      # Blender axes, the exported scene's own origin


def cover_height(bvh: BVHTree, point: Vector, normal: Vector) -> float:
    """Height above point of the first face that points along normal, or 0.0 when nothing covers it."""
    start = REACH
    while start > SNAP_REACH:
        _, face_normal, _, distance = bvh.ray_cast(point + normal * start, -normal, start - SNAP_REACH)
        if face_normal is None:
            return 0.0
        if face_normal.dot(normal) > 0.5:
            return start - distance
        start -= distance + 1e-5
    return 0.0


def buried(positions: list[tuple[float, float, float]], parts: list[Part]) -> list[BuriedDecal]:
    """The covered decal triangles of one model, deepest first."""
    points = [Vector((x, -z, y)) for x, y, z in positions]
    covers = [(a, c, b) for _, technique, triangles in parts if technique not in DECAL_TECHNIQUES | SEE_THROUGH
              for a, b, c in triangles]
    if not covers:
        return []
    bvh = BVHTree.FromPolygons(points, covers)
    found = []
    for material, technique, triangles in parts:
        if technique in DECAL_TECHNIQUES:
            found += [hit for t in triangles if (hit := _check(bvh, material, [points[i] for i in t]))]
    return sorted(found, key=lambda hit: -hit.depth)


def _check(bvh: BVHTree, material: str, corners: list[Vector]) -> BuriedDecal | None:
    a, c, b = corners                   # the game's winding: swapped, the normal points outward
    normal = (b - a).cross(c - a)
    if normal.length < 1e-12:
        return None
    normal.normalize()
    heights = [cover_height(bvh, a * i + b * j + c * k, normal) for i, j, k in SAMPLES]
    if sum(height > 0 for height in heights) < MIN_COVERED:
        return None
    return BuriedDecal(material, max(heights), (a + b + c) / 3)


def scan(mwm: str) -> list[BuriedDecal] | None:
    """buried() for one file; None for a stub that keeps its geometry in <name>_LOD0.mwm."""
    try:
        positions, parts = mwm_mesh.read(mwm)
    except KeyError:
        return None
    return buried(positions, parts)


def scan_bytes(data: bytes) -> list[BuriedDecal] | None:
    """scan() for a model held in memory, such as the last export's."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "last.mwm")
        with open(path, "wb") as f:
            f.write(data)
        return scan(path)


def report(mwms: list[str], last: dict[str, bytes] | None = None) -> list[str]:
    """Lines to print: each model with covered decals, its count in the last export, and its 5 deepest."""
    lines = []
    for mwm in mwms:
        found = scan(mwm)
        if not found:
            continue
        old = scan_bytes(last[mwm]) if last and mwm in last else None
        was = "" if old is None else ", %d in the last export" % len(old)
        lines.append("DECALS UNDER A SURFACE: LOOK %s: %d triangles%s" % (os.path.basename(mwm), len(found), was))
        lines += ["  %-22s %4.1f mm under, at (%.3f, %.3f, %.3f)" % (hit.material, hit.depth * 1000, *hit.centre)
                  for hit in found[:5]]
    return lines or ["DECALS UNDER A SURFACE: none in %d models" % len(mwms)]


if __name__ == "__main__":
    print("\n".join(report(sys.argv[sys.argv.index("--") + 1:])))
