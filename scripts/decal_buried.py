"""List decal triangles of exported models that lie more than 2.5 mm under another surface, up to 20 mm deep, and
those that stand off their surface by a whole storage step.

    blender -b --factory-startup --python decal_buried.py -- <model.mwm> [...]

decal_snap.py looks for a decal's surface from 2.5 mm above the decal. When a face has been raised further than that
over the decal, the search starts below that face, finds the old surface and reports a healthy gap. This check looks
down from 20 mm above instead, at 7 points of each decal triangle, and lists a triangle when 4 or more of them have
a face pointing the same way in between. Faces pointing the other way are skipped: the game does not draw them.
Keen's own models tuck some decals under thin parts, so the list is for looking at, not a fault by itself: more
triangles than the last export had, or any on a surface you edited, means an edit has covered its decals.
The second list holds decals whose lowest sample is 2.5 mm or more above the metal and at least about one step of the
game's vertex grid (decal_snap.py): 5.9 mm on a side 6 m out. Such lines look like they float; one that touches the
metal anywhere is not listed. decal_snap.py's plain snap leaves them on purpose, so none sinks; export_scenes.py
--flush lays those on sideways faces. The rest were modelled that far off, or lie on slanted or curved metal, which
rounds unevenly. Keen's large platform floats its gusset outlines and vents one step and lays its long lines flush.
export_scenes.py prints both lists after every export, next to the last export's count.
"""
from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwm_mesh  # noqa: E402

DECAL_TECHNIQUES = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT"}
SEE_THROUGH = {"GLASS", "HOLO", "SHIELD", "ALPHA_MASKED"}
REACH, SNAP_REACH = 0.020, 0.0025       # metres above the decal; below SNAP_REACH decal_snap.py judges the gap
MIN_COVERED = 4
STEP_SHARE = 0.9                        # rounded metal under a decal a step up can read a little nearer than a step
SIDEWAYS = 0.1                          # a face whose normal's z is under this looks sideways, as in decal_snap.py
SAMPLES = ((.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))

Triangle = tuple[int, int, int]
Part = tuple[str, str, list[Triangle]]  # material, technique, triangles, as mwm_mesh.read() returns them


@dataclass
class BuriedDecal:
    material: str
    depth: float
    centre: Vector      # Blender axes, the exported scene's own origin


@dataclass
class FloatingDecal:
    material: str
    gap: float
    centre: Vector      # as in BuriedDecal
    sideways: bool


@dataclass
class DecalFaults:
    buried: list[BuriedDecal]
    floating: list[FloatingDecal]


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


def storage_step(corners: list[Vector], normal: Vector) -> float:
    """Metres between two heights the game can store here along normal (VRage.Import.PositionPacker)."""
    scale = max(float(np.floor(max(abs(x) for corner in corners for x in corner))), 1.0)
    return max(abs(n) * float(np.spacing(np.float16(abs(x) / scale))) * scale for n, x in zip(normal, corners[0]))


def faults(positions: list[tuple[float, float, float]], parts: list[Part]) -> DecalFaults:
    """The covered and the floating decal triangles of one model, worst first."""
    points = [Vector((x, -z, y)) for x, y, z in positions]
    covers = [(a, c, b) for _, technique, triangles in parts if technique not in DECAL_TECHNIQUES | SEE_THROUGH
              for a, b, c in triangles]
    if not covers:
        return DecalFaults([], [])
    bvh = BVHTree.FromPolygons(points, covers)
    found = [hit for material, technique, triangles in parts if technique in DECAL_TECHNIQUES
             for t in triangles if (hit := _check(bvh, material, [points[i] for i in t]))]
    return DecalFaults(sorted((hit for hit in found if isinstance(hit, BuriedDecal)), key=lambda hit: -hit.depth),
                       sorted((hit for hit in found if isinstance(hit, FloatingDecal)), key=lambda hit: -hit.gap))


def _check(bvh: BVHTree, material: str, corners: list[Vector]) -> BuriedDecal | FloatingDecal | None:
    a, c, b = corners                   # the game's winding: swapped, the normal points outward
    normal = (b - a).cross(c - a)
    if normal.length < 1e-12:
        return None
    normal.normalize()
    samples = [a * i + b * j + c * k for i, j, k in SAMPLES]
    heights = [cover_height(bvh, sample, normal) for sample in samples]
    if sum(height > 0 for height in heights) >= MIN_COVERED:
        return BuriedDecal(material, max(heights), (a + b + c) / 3)
    gaps = [gap for sample in samples if (gap := surface_gap(bvh, sample, normal)) is not None]
    if not gaps or min(gaps) < max(SNAP_REACH, STEP_SHARE * storage_step(corners, normal)):
        return None
    return FloatingDecal(material, min(gaps), (a + b + c) / 3, abs(normal.z) < SIDEWAYS)


def surface_gap(bvh: BVHTree, point: Vector, normal: Vector) -> float | None:
    """Distance from point down to the first face along normal, negative when just under it; None with no face in reach."""
    _, face_normal, _, distance = bvh.ray_cast(point + normal * SNAP_REACH, -normal, SNAP_REACH + REACH)
    return None if face_normal is None or face_normal.dot(normal) < 0.7 else distance - SNAP_REACH


def scan(mwm: str) -> DecalFaults | None:
    """faults() for one file; None for a stub that keeps its geometry in <name>_LOD0.mwm."""
    try:
        positions, parts = mwm_mesh.read(mwm)
    except KeyError:
        return None
    return faults(positions, parts)


def scan_bytes(data: bytes) -> DecalFaults | None:
    """scan() for a model held in memory, such as the last export's."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "last.mwm")
        with open(path, "wb") as f:
            f.write(data)
        return scan(path)


def report(mwms: list[str], last: dict[str, bytes] | None = None) -> list[str]:
    """Lines to print: each model with covered or floating decals, its count in the last export, and its worst."""
    lines, floating = [], []
    for mwm in mwms:
        found = scan(mwm)
        if not found or not (found.buried or found.floating):
            continue
        old = scan_bytes(last[mwm]) if last and mwm in last else None
        if found.buried:
            was = "" if old is None else ", %d in the last export" % len(old.buried)
            lines.append("DECALS UNDER A SURFACE: LOOK %s: %d triangles%s" % (os.path.basename(mwm), len(found.buried), was))
            lines += ["  %-22s %4.1f mm under, at (%.3f, %.3f, %.3f)" % (hit.material, hit.depth * 1000, *hit.centre)
                      for hit in found.buried[:5]]
        if found.floating:
            was = "" if old is None else ", %d in the last export" % len(old.floating)
            floating.append("DECALS OFF THE SURFACE: LOOK %s: %d triangles, %d on sideways faces%s" % (
                os.path.basename(mwm), len(found.floating), sum(hit.sideways for hit in found.floating), was))
            floating += ["  %-22s %4.1f mm off, at (%.3f, %.3f, %.3f)" % (hit.material, hit.gap * 1000, *hit.centre)
                         for hit in found.floating[:3]]
    return (lines or ["DECALS UNDER A SURFACE: none in %d models" % len(mwms)]) + (
        floating or ["DECALS OFF THE SURFACE: none in %d models" % len(mwms)])


if __name__ == "__main__":
    print("\n".join(report(sys.argv[sys.argv.index("--") + 1:])))
