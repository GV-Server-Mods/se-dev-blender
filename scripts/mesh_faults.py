"""List faults of exported models that you can see in game but the other checks pass: backs, gaps and overlaps.

    blender -b --factory-startup --python mesh_faults.py -- <model.mwm> [...]

The game does not draw the back of a face, so a face seen from behind is a hole. Three lists, decals and glass left out:
- INSIDE-OUT FACES: triangles seen from behind and never from the front, looking from outside the model. Usually a loose
  part wound the wrong way round.
- SEE-THROUGH GAPS: sight lines past an edge whose first hit is the back of a face, so the sky shows through a slot
  between two parts that are each fine alone. A line counts only when most lines on a 1.5 mm circle round it do too,
  which drops hairline cracks.
- OVERLAPPING FACES: triangles that face the same way in one plane (within 1.5 mm) and share more than 10 mm2, which
  flicker in game. shading_check.py finds only duplicates, with the same centre and size.
The model is read as the game stores it. A few lines are normal on an open part, such as a turret base seen without its
turret, so look at each place listed, and at any count above the last export's. Each .mwm is read alone: culling faces
that a moving part always covers raises the count with nothing wrong in game. To tell, join the parts in their rest pose
and cast rays from outside at several turret angles, once per LOD, old model against new, counting first hits on a back. export_scenes.py prints the lists after
every export.
"""
from __future__ import annotations

import itertools
import math
import os
import random
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwm_mesh  # noqa: E402
from decal_buried import DECAL_TECHNIQUES, SEE_THROUGH, Part, Triangle  # noqa: E402

FACE_VIEWS = 12
MAX_EDGE_LINES = 200_000
MIN_EDGE = 0.02                         # metres; shorter edges are bevel ends and round-offs
JITTER = 0.008
CIRCLE, CIRCLE_POINTS, CIRCLE_MIN = 0.0015, 12, 4
PLANE_TOLERANCE, MIN_OVERLAP = 0.0015, 1e-5     # metres, square metres
SAME_DIRECTION = 0.9995

Point = tuple[float, float]


@dataclass
class Fault:
    material: str
    size: float         # triangle or shared area in square metres; 0 for a gap
    centre: Vector      # Blender axes, the exported scene's own origin


@dataclass
class Faults:
    inside_out: list[Fault]
    gaps: list[Fault]
    overlaps: list[Fault]


class Solid:
    """The model without decals and glass, in Blender axes and winding."""

    def __init__(self, positions: list[tuple[float, float, float]], parts: list[Part]) -> None:
        self.points = [Vector((x, -z, y)) for x, y, z in positions]
        self.triangles: list[Triangle] = []
        self.materials: list[str] = []
        self.normals: list[Vector] = []
        self.areas: list[float] = []
        for material, technique, triangles in parts:
            if technique not in DECAL_TECHNIQUES | SEE_THROUGH:
                self._add(material, triangles)
        self.bvh = BVHTree.FromPolygons(self.points, self.triangles) if self.triangles else None
        used = [self.points[i] for t in self.triangles for i in t]
        self.reach = 2 * max((p.length for p in used), default=0) + 1

    def _add(self, material: str, triangles: list[Triangle]) -> None:
        for a, b, c in triangles:
            cross = (self.points[c] - self.points[a]).cross(self.points[b] - self.points[a])
            if cross.length < 1e-10:
                continue
            self.triangles.append((a, c, b))
            self.materials.append(material)
            self.normals.append(cross.normalized())
            self.areas.append(cross.length / 2)

    def corners(self, index: int) -> list[Vector]:
        return [self.points[i] for i in self.triangles[index]]

    def centre(self, index: int) -> Vector:
        return sum(self.corners(index), Vector()) / 3

    def first_hit(self, point: Vector, outward: Vector) -> int | None:
        """The first triangle on the line that comes from outside, along -outward, through point."""
        return self.bvh.ray_cast(point + outward * self.reach, -outward)[2]

    def sees_back(self, point: Vector, outward: Vector) -> int | None:
        """first_hit() when that triangle is seen from behind, else None."""
        hit = self.first_hit(point, outward)
        return hit if hit is not None and self.normals[hit].dot(outward) < -1e-3 else None


def directions(count: int, seed: int) -> list[Vector]:
    vectors = np.random.default_rng(seed).normal(size=(count, 3))
    return [Vector(v).normalized() for v in vectors]


def seen_sides(solid: Solid) -> tuple[set[int], set[int]]:
    """Triangles whose middle is seen from outside: from the front, and only from behind."""
    backs, fronts = set(), set()
    views = directions(FACE_VIEWS, seed=2)
    for index, normal in enumerate(solid.normals):
        centre = solid.centre(index)
        for view in views:
            facing = view.dot(normal)
            if abs(facing) > 0.15 and solid.first_hit(centre, view) == index:
                (fronts if facing > 0 else backs).add(index)
    return fronts, backs - fronts


def edge_lines(solid: Solid) -> list[tuple[Vector, Vector]]:
    """Points beside the edges of the model, each with a direction to look from."""
    edges = {tuple(sorted(e)) for a, b, c in solid.triangles for e in ((a, b), (b, c), (c, a))}
    long_edges = sorted(e for e in edges if (solid.points[e[0]] - solid.points[e[1]]).length >= MIN_EDGE)
    views = directions(96, seed=4)
    rng = random.Random(4)
    per_edge = max(1, min(12, MAX_EDGE_LINES // max(1, len(long_edges))))
    lines = []
    for (a, b), _ in itertools.product(long_edges, range(per_edge)):
        jitter = Vector([rng.uniform(-JITTER, JITTER) for _ in range(3)])
        lines.append((solid.points[a].lerp(solid.points[b], rng.uniform(.05, .95)) + jitter, rng.choice(views)))
    return lines


def is_wide(solid: Solid, point: Vector, view: Vector) -> bool:
    side = view.orthogonal().normalized()
    up = view.cross(side)
    turns = [2 * math.pi * i / CIRCLE_POINTS for i in range(CIRCLE_POINTS)]
    around = [point + (side * math.cos(t) + up * math.sin(t)) * CIRCLE for t in turns]
    return sum(solid.sees_back(p, view) is not None for p in around) >= CIRCLE_MIN


def gaps(solid: Solid, fronts: set[int]) -> list[Fault]:
    """Sight lines through the model that end behind a triangle whose front shows too, so not on an inside-out part."""
    found = []
    for point, view in edge_lines(solid):
        hit = solid.sees_back(point, view)
        if hit in fronts and is_wide(solid, point, view):
            found.append(Fault(solid.materials[hit], 0.0, point))
    return found


def shared_area(first: list[Point], second: list[Point]) -> tuple[float, Point]:
    """Area and middle of what two triangles share, both counter-clockwise."""
    shape = first
    for a, b in zip(second, second[1:] + second[:1]):
        shape = _cut(shape, a, b)
        if len(shape) < 3:
            return 0.0, (0.0, 0.0)
    area = _area(shape)
    return area, (sum(p[0] for p in shape) / len(shape), sum(p[1] for p in shape) / len(shape))


def _area(shape: list[Point]) -> float:
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(shape, shape[1:] + shape[:1])) / 2


def _cut(shape: list[Point], a: Point, b: Point) -> list[Point]:
    """The part of shape left of the line a-b."""
    out = []
    side = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for p in shape]
    for i, p in enumerate(shape):
        j = (i + 1) % len(shape)
        if side[i] >= 0:
            out.append(p)
        if side[i] * side[j] < 0:
            s = side[i] / (side[i] - side[j])
            out.append((p[0] + s * (shape[j][0] - p[0]), p[1] + s * (shape[j][1] - p[1])))
    return out


def plane_groups(solid: Solid) -> list[list[int]]:
    """Triangles that may share a plane: one group per rounded direction and distance from the origin."""
    groups: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for index, normal in enumerate(solid.normals):
        distance = normal.dot(solid.points[solid.triangles[index][0]])
        turns = [{round((x - 0.02) * 10), round((x + 0.02) * 10)} for x in normal]
        steps = {math.floor((distance + d) / 0.01) for d in (-PLANE_TOLERANCE, PLANE_TOLERANCE)}
        for key in itertools.product(*turns, steps):
            groups[key].append(index)
    return [g for g in groups.values() if len(g) > 1]


def overlaps(solid: Solid) -> list[Fault]:
    """Pairs of triangles that lie on each other, largest shared area first."""
    boxes = [(min(p.x for p in c), max(p.x for p in c)) for c in map(solid.corners, range(len(solid.triangles)))]
    seen: set[tuple[int, int]] = set()
    found = []
    for group in plane_groups(solid):
        group.sort(key=lambda i: boxes[i][0])
        for place, i in enumerate(group):
            for j in itertools.takewhile(lambda k: boxes[k][0] < boxes[i][1] + 1e-5, group[place + 1:]):
                pair = (min(i, j), max(i, j))
                if pair in seen:
                    continue
                seen.add(pair)
                fault = _overlap(solid, i, j)
                if fault:
                    found.append(fault)
    return sorted(found, key=lambda f: -f.size)


def _overlap(solid: Solid, i: int, j: int) -> Fault | None:
    normal, first, second = solid.normals[i], solid.corners(i), solid.corners(j)
    if normal.dot(solid.normals[j]) < SAME_DIRECTION:
        return None
    if any(abs(normal.dot(p - first[0])) > PLANE_TOLERANCE for p in second):
        return None
    side = normal.orthogonal().normalized()
    up = normal.cross(side)
    flat = [[((p - first[0]).dot(side), (p - first[0]).dot(up)) for p in shape] for shape in (first, second)]
    area, (x, y) = shared_area(*flat)
    if area < MIN_OVERLAP:
        return None
    names = " on ".join(sorted({solid.materials[i], solid.materials[j]}))
    return Fault(names, area, first[0] + side * x + up * y)


def find(positions: list[tuple[float, float, float]], parts: list[Part]) -> Faults:
    solid = Solid(positions, parts)
    if solid.bvh is None:
        return Faults([], [], [])
    fronts, wrong_way = seen_sides(solid)
    backs = [Fault(solid.materials[i], solid.areas[i], solid.centre(i)) for i in wrong_way]
    return Faults(sorted(backs, key=lambda f: -f.size), gaps(solid, fronts), overlaps(solid))


def scan(mwm: str) -> Faults | None:
    """find() for one file; None for a stub that keeps its geometry in <name>_LOD0.mwm."""
    try:
        positions, parts = mwm_mesh.read(mwm)
    except KeyError:
        return None
    return find(positions, parts)


def scan_bytes(data: bytes) -> Faults | None:
    """scan() for a model held in memory, such as the last export's."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "last.mwm")
        with open(path, "wb") as f:
            f.write(data)
        return scan(path)


def report(mwms: list[str], last: dict[str, bytes] | None = None) -> list[str]:
    """Lines to print: each list that has entries, its count in the last export, and up to 5 places."""
    lines = []
    for mwm in mwms:
        now = scan(mwm)
        if now is None or not (now.inside_out or now.gaps or now.overlaps):
            continue
        old = scan_bytes(last[mwm]) if last and mwm in last else None
        name = os.path.basename(mwm)
        lines += _lines("INSIDE-OUT FACES", name, now.inside_out, old and old.inside_out)
        lines += _lines("SEE-THROUGH GAPS", name, now.gaps, old and old.gaps)
        lines += _lines("OVERLAPPING FACES", name, now.overlaps, old and old.overlaps)
    return lines or ["INSIDE-OUT FACES, SEE-THROUGH GAPS, OVERLAPPING FACES: none in %d models" % len(mwms)]


def _lines(title: str, name: str, found: list[Fault], old: list[Fault] | None) -> list[str]:
    if not found:
        return []
    was = "" if old is None else ", %d in the last export" % len(old)
    return ["%s: LOOK %s: %d%s" % (title, name, len(found), was)] + [
        "  %-22s %s at (%.3f, %.3f, %.3f)" % (f.material, "%.0f mm2" % (f.size * 1e6) if f.size else "", *f.centre)
        for f in found[:5]]


if __name__ == "__main__":
    print("\n".join(report(sys.argv[sys.argv.index("--") + 1:])))
