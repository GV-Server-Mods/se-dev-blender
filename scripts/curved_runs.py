"""Tell a round shape from a flat panel on a low-poly mesh; shading_check.py uses it for its two round-shape tests.

    surface = curved_runs.Surface(evaluated_mesh, matrix_world)
    surface.is_curved_corner(loop_index)     # the corner's lean is the shading of a round shape
    surface.hard_rows()                      # rows of facets on a round shape with hard folds between them

Everything is measured in metres on the exported positions, with corners at one position welded: an import splits
a mesh along its UV and shading borders, and a fold at such a split is still a fold.

A facet is a flat patch: neighbouring faces within FLAT_DEG of one normal, so the two halves of a quad count as one.
A curved run is three facets in a row whose normals turn the same way by shallow folds, none of them a strip much
narrower than the facet being judged: a bevel beside a wide panel turns the same way too, but it is narrow.
"""
from collections import defaultdict, deque
from dataclasses import dataclass, field
import math
from typing import Dict, List, Set

import numpy as np

FLAT_DEG = 2.0          # faces this close to one normal make one flat facet
SHALLOW_DEG = 40.0      # a 9-sided round turns 40 degrees a side; a 45 degree chamfer is no curve
NARROW = 1 / 4          # a neighbour under this share of a facet's width is a bevel or cut beside it, not its curve,
FINE_DEG = 16.0         # unless its fold is this fine: Keen runs flat sides of metres into the curve of a slot end
WIDE_M = 0.04           # and it is no bevel strip
TWIST_DEG = 8.0         # the two halves of a twisted quad turn up to this much, and need no third facet
SAME_WAY = 0.7          # cosine between two turns that still go the same way
BETWEEN_DEG = 3.0       # how far a corner normal may lie outside the normals of its curve, or off the lean at an edge's other end


@dataclass
class Fold:
    """The border between two facets, along its longest edge."""
    length: float
    point: np.ndarray
    along: np.ndarray
    smooth: bool


@dataclass
class Facet:
    normal: np.ndarray
    area: float
    points: np.ndarray
    folds: Dict[int, Fold] = field(default_factory=dict)

    def width(self, fold: Fold) -> float:
        """How far the facet reaches from a fold."""
        reach = self.points - fold.point
        reach = reach - np.outer(reach @ fold.along, fold.along)
        return float(np.sqrt((reach ** 2).sum(1).max()))


def degrees_between(a: np.ndarray, b: np.ndarray) -> float:
    return math.degrees(math.atan2(float(np.linalg.norm(np.cross(a, b))), float(a @ b)))


def unit(v: np.ndarray) -> np.ndarray:
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(length > 0, length, 1)


def degrees_outside(normal: np.ndarray, others: List[np.ndarray]) -> float:
    """How far a normal lies outside the span of the others: 0 when it is a blend of them."""
    side = unit(np.cross(normal, np.eye(3)[int(np.argmin(np.abs(normal)))]))
    frame = np.stack([side, np.cross(normal, side)])
    spots = []
    for other in others:
        flat = frame @ other
        spots.append(flat / max(float(np.linalg.norm(flat)), 1e-12) * degrees_between(normal, other))
    bearings = sorted(math.atan2(s[1], s[0]) for s in spots)
    gaps = [b - a for a, b in zip(bearings, bearings[1:])] + [bearings[0] + 2 * math.pi - bearings[-1]]
    if len(spots) > 2 and max(gaps) < math.pi:
        return 0.0
    nearest = min(float(np.linalg.norm(s)) for s in spots)
    for i, a in enumerate(spots):
        for b in spots[:i]:
            step = b - a
            if (size := float(step @ step)) > 0:
                nearest = min(nearest, float(np.linalg.norm(a + step * min(max(float(-a @ step) / size, 0.0), 1.0))))
    return nearest


class Surface:
    def __init__(self, me, matrix=None) -> None:
        self._read(me, matrix)
        self._pair_edges()
        self._grow_facets()
        self._join_facets()

    def _read(self, me, matrix) -> None:
        n_loop, n_face = len(me.loops), len(me.polygons)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        vert = np.empty(n_loop, np.int32)
        me.loops.foreach_get("vertex_index", vert)
        self.start = np.empty(n_face, np.int32)
        me.polygons.foreach_get("loop_start", self.start)
        self.count = np.empty(n_face, np.int32)
        me.polygons.foreach_get("loop_total", self.count)
        normal = np.empty(n_face * 3, np.float32)
        me.polygons.foreach_get("normal", normal)
        corner = np.empty(n_loop * 3, np.float32)
        me.corner_normals.foreach_get("vector", corner)
        turn = np.eye(3) if matrix is None else np.array(matrix.to_3x3())
        world = co.reshape(-1, 3).astype(float) @ turn.T
        to_world = np.linalg.pinv(turn)         # the inverse transpose, for row vectors
        self.face_normal = unit(normal.reshape(-1, 3) @ to_world)
        self.corner_normal = unit(corner.reshape(-1, 3) @ to_world)
        _, weld = np.unique(np.round(world * 1e5).astype(np.int64), axis=0, return_inverse=True)
        self.point = weld.reshape(-1)[vert]
        self.loop_co = world[vert]
        self.loop_face = np.repeat(np.arange(n_face), self.count)
        self.next_loop = np.arange(n_loop) + 1
        self.next_loop[self.start + self.count - 1] = self.start
        origin = self.loop_co[self.start][self.loop_face]
        cross = np.cross(self.loop_co - origin, self.loop_co[self.next_loop] - origin)
        total = np.zeros((n_face, 3))
        np.add.at(total, self.loop_face, cross)
        self.face_area = np.linalg.norm(total, axis=1) / 2
        longest = np.zeros(n_face)
        np.maximum.at(longest, self.loop_face, np.linalg.norm(self.loop_co - self.loop_co[self.next_loop], axis=1))
        self.face_longest = longest
        self.face_width = self.face_area / np.where(longest > 0, longest, 1)
        lean = (self.corner_normal * self.face_normal[self.loop_face]).sum(1).clip(-1, 1)
        self.loop_tilt = np.degrees(np.arccos(lean))

    def _pair_edges(self) -> None:
        """Edges with exactly two faces: their faces, and whether the shading runs on across them."""
        a, b = self.point.astype(np.int64), self.point[self.next_loop].astype(np.int64)
        key = np.where(a == b, -1, np.minimum(a, b) * (int(a.max()) + 1) + np.maximum(a, b))
        order = np.argsort(key, kind="stable")
        _, first, many = np.unique(key[order], return_index=True, return_counts=True)
        pair = first[(many == 2) & (key[order][first] >= 0)]
        one, two = order[pair], order[pair + 1]
        self.edge_loop = one
        self.edge_faces = np.stack([self.loop_face[one], self.loop_face[two]], 1)
        opposite = self.point[one] != self.point[two]       # two faces run along their shared edge in opposite directions
        two_start = np.where(opposite, self.next_loop[two], two)
        two_end = np.where(opposite, two, self.next_loop[two])
        agree = np.minimum((self.corner_normal[one] * self.corner_normal[two_start]).sum(1),
                           (self.corner_normal[self.next_loop[one]] * self.corner_normal[two_end]).sum(1))
        self.edge_smooth = agree > math.cos(math.radians(FLAT_DEG))

    def _grow_facets(self) -> None:
        near: Dict[int, List[int]] = defaultdict(list)
        agree = (self.face_normal[self.edge_faces[:, 0]] * self.face_normal[self.edge_faces[:, 1]]).sum(1)
        for one, two in self.edge_faces[agree > math.cos(math.radians(2 * FLAT_DEG))].tolist():
            near[one].append(two)
            near[two].append(one)
        self.facet_of = np.full(len(self.start), -1)
        self.facets: List[Facet] = []
        for seed in np.argsort(-self.face_area, kind="stable").tolist():
            if self.facet_of[seed] < 0:
                self._grow(seed, near)

    def _grow(self, seed: int, near: Dict[int, List[int]]) -> None:
        index, limit = len(self.facets), math.cos(math.radians(FLAT_DEG))
        self.facet_of[seed] = index
        faces, queue = [seed], deque([seed])
        while queue:
            for other in near.get(queue.popleft(), ()):
                if self.facet_of[other] < 0 and self.face_normal[other] @ self.face_normal[seed] > limit:
                    self.facet_of[other] = index
                    faces.append(other)
                    queue.append(other)
        points = np.concatenate([self.loop_co[self.start[f]:self.start[f] + self.count[f]] for f in faces])
        normal = unit((self.face_normal[faces] * self.face_area[faces, None]).sum(0))
        self.facets.append(Facet(normal, float(self.face_area[faces].sum()), points))

    def _join_facets(self) -> None:
        pairs = self.facet_of[self.edge_faces]
        for i in np.nonzero(pairs[:, 0] != pairs[:, 1])[0].tolist():
            one, two = pairs[i].tolist()
            loop = self.edge_loop[i]
            along = self.loop_co[self.next_loop[loop]] - self.loop_co[loop]
            length = float(np.linalg.norm(along))
            known = self.facets[one].folds.get(two)
            if length == 0 or (known and known.length >= length):
                continue
            fold = Fold(length, self.loop_co[loop], along / length, bool(self.edge_smooth[i]))
            self.facets[one].folds[two] = self.facets[two].folds[one] = fold
        self.facets_at: Dict[int, Set[int]] = defaultdict(set)
        for point, facet in zip(self.point.tolist(), self.facet_of[self.loop_face].tolist()):
            self.facets_at[point].add(facet)

    def fold_deg(self, one: int, two: int) -> float:
        return degrees_between(self.facets[one].normal, self.facets[two].normal)

    def _turns_on(self, a: int, b: int, c: int) -> bool:
        """From facet b to c the normal keeps turning the way it turned from a to b, by a shallow fold."""
        if not FLAT_DEG < self.fold_deg(b, c) <= SHALLOW_DEG:
            return False
        first = unit(self.facets[b].normal - self.facets[a].normal)
        return float(first @ unit(self.facets[c].normal - self.facets[b].normal)) > SAME_WAY

    def _is_full(self, facet: int, fold: Fold, degrees: float, beside: float) -> bool:
        """The facet across a fold is wide enough, for a facet of width beside, to be curve and not a bevel or cut."""
        width = self.facets[facet].width(fold)
        return width >= beside * NARROW or (width >= WIDE_M and degrees <= FINE_DEG)

    def _is_beside(self, a: int, b: int) -> bool:
        """Facet b joins a over a shallow fold and is no bevel."""
        degrees, fold = self.fold_deg(a, b), self.facets[a].folds[b]
        return degrees <= SHALLOW_DEG and self._is_full(b, fold, degrees, self.facets[a].width(fold))

    def is_curve_step(self, a: int, b: int) -> bool:
        """The fold from facet a to b belongs to a curved run: past b, or back past a, the next facet turns on."""
        if self.fold_deg(a, b) <= FLAT_DEG or not self._is_beside(a, b):
            return False
        if self.fold_deg(a, b) <= TWIST_DEG:
            return True
        beside = self.facets[a].width(self.facets[a].folds[b])
        beyond = any(c != a and self._turns_on(a, b, c) and self._is_full(c, far, self.fold_deg(b, c), beside)
                     for c, far in self.facets[b].folds.items())
        return beyond or any(c != b and self._turns_on(b, a, c) and self._is_full(c, far, self.fold_deg(a, c), beside)
                             for c, far in self.facets[a].folds.items())

    def _of_like_width(self, a: int, b: int) -> bool:
        fold = self.facets[a].folds[b]
        narrow, wide = sorted((self.facets[a].width(fold), self.facets[b].width(fold)))
        return narrow >= wide * NARROW

    def _is_one_spot(self, loop: int, other: int) -> bool:
        """Two corners close together, for their face, and lit alike. A triangle has one such edge at most."""
        near = float(np.linalg.norm(self.loop_co[loop] - self.loop_co[other]))
        return (near < self.face_longest[self.loop_face[loop]] / 2
                and degrees_between(self.corner_normal[loop], self.corner_normal[other]) <= BETWEEN_DEG)

    def _edge_lean(self, loop: int, other: int) -> float:
        """How far a corner's normal leans out along the edge from another corner of its face, in degrees."""
        edge = unit(self.loop_co[loop] - self.loop_co[other])
        return math.degrees(math.asin(float(np.clip(self.corner_normal[loop] @ edge, -1, 1))))

    def _is_on_arc(self, loop: int) -> bool:
        """Along its edges the normal leans out as far as at the other end, as on a true round, and the face has a
        neighbour of like width on its curve. A smeared panel leans at one end only, or has nothing but bevels beside it."""
        home, face = int(self.facet_of[self.loop_face[loop]]), self.loop_face[loop]
        if not any(fold.smooth and self._of_like_width(home, other) and self.is_curve_step(home, other)
                   for other, fold in self.facets[home].folds.items()):
            return False
        before = self.start[face] + (loop - self.start[face] - 1) % self.count[face]
        ends = [end for end in (before, self.next_loop[loop]) if not self._is_one_spot(loop, end)]
        return bool(ends) and all(abs(self._edge_lean(loop, end) - self._edge_lean(end, loop)) <= BETWEEN_DEG for end in ends)

    def is_curved_corner(self, loop: int) -> bool:
        """The corner's normal is a blend of the facets that meet there, one of them the next of a curved run. Where the
        round ends, facets lie on one side only, so there the normal is held against the face's other corners."""
        home = int(self.facet_of[self.loop_face[loop]])
        around = self.facets_at[int(self.point[loop])]
        reached, queue, on_curve = {home}, deque([home]), False
        while queue:
            here = queue.popleft()
            for other, fold in self.facets[here].folds.items():
                if other in reached or other not in around or not fold.smooth:
                    continue
                if self.fold_deg(here, other) <= FINE_DEG or self._is_beside(here, other):
                    on_curve = on_curve or self.is_curve_step(here, other)
                    reached.add(other)
                    queue.append(other)
        blend = [self.facets[f].normal for f in reached]
        return (on_curve and degrees_outside(self.corner_normal[loop], blend) <= BETWEEN_DEG) or self._is_on_arc(loop)

    def _next_hard(self, a: int, b: int) -> int:
        """The facet past b, over a hard fold that keeps turning the way a to b turned; -1 when the row ends."""
        ahead = [c for c, fold in self.facets[b].folds.items()
                 if c != a and not fold.smooth and self._turns_on(a, b, c) and self._is_hard_step(b, c)]
        first = unit(self.facets[b].normal - self.facets[a].normal)
        return max(ahead, default=-1,
                   key=lambda c: float(first @ unit(self.facets[c].normal - self.facets[b].normal)))

    def _is_hard_step(self, a: int, b: int) -> bool:
        """A hard fold between two facets of like width; a long side beside its corner's strips is a polygon, not a round."""
        fold = self.facets[a].folds[b]
        narrow = min(self.facets[a].width(fold), self.facets[b].width(fold))
        return (min(fold.length, narrow) >= WIDE_M and self._of_like_width(a, b)
                and self.is_curve_step(a, b) and self.is_curve_step(b, a))

    def hard_rows(self) -> List[List[int]]:
        """Rows of facets, each joined to the next by a hard shallow fold of one curved run, longest first."""
        rows, used = [], set()
        for one, facet in enumerate(self.facets):
            for two, fold in facet.folds.items():
                if two < one or fold.smooth or (one, two) in used or not self._is_hard_step(one, two):
                    continue
                row = [one, two]
                for _ in range(2):
                    while (c := self._next_hard(row[-2], row[-1])) >= 0 and c not in row:
                        row.append(c)
                    row.reverse()
                used.update((min(pair), max(pair)) for pair in zip(row, row[1:]))
                rows.append(row)
        return sorted(rows, key=len, reverse=True)
