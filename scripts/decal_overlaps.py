"""Find decal faces lying over other decal faces. The game draws model decals with no depth write, so where two
overlap, draw order decides which shows, not height (references/decals.md, "Lay layered decals side by side, not
stacked"); Blender's renders show them z-fighting. The usual cases: a line's end tip over the line it ends on
(references/atlas-regions/seams.md, "Overlap order"), two lines crossing, and a detail decal laid over a seam.

    blender -b <file>.blend --python decal_overlaps.py [-- --min-area 1]      (mm², default 1)

Compares the decal faces of each exported collection (Main, each LOD, each build stage) among themselves, or of the
whole file when it has no SEUT collections. In a mesh that mixes decal and other materials, it reads the decal faces. Two faces lie together when they are within 8 degrees of parallel
and 3 mm of either one's plane; their overlap is measured in the plane of the first. shading_check.py decides what a decal
material is. Prints DECAL_OVERLAPS and each pair of objects with its largest overlaps and where they are.
"""
import os
import sys
from collections import defaultdict
from dataclasses import dataclass

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import shading_check  # noqa: E402
import triangulate  # noqa: E402

FLAT = 0.99             # normals this close lie together
ON_TOP = 0.003
CELL = 0.05
SHOWN = 10              # overlaps listed per pair of objects

Point2 = tuple[float, float]


@dataclass
class DecalFace:
    """One decal face in world space."""
    obj: str
    index: int
    corners: list[Vector]
    normal: Vector

    def flat(self, points: list[Vector]) -> list[Point2]:
        """points in this face's plane, from its first corner."""
        x = (self.corners[1] - self.corners[0]).normalized()
        y = self.normal.cross(x)
        return [((p - self.corners[0]).dot(x), (p - self.corners[0]).dot(y)) for p in points]

    def middle(self) -> Vector:
        return sum(self.corners, Vector()) / len(self.corners)


@dataclass
class Overlap:
    area: float
    a: DecalFace
    b: DecalFace


def signed_area(poly: list[Point2]) -> float:
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2


def clip(poly: list[Point2], a: Point2, b: Point2, turn: float) -> list[Point2]:
    """The part of poly on the inner side of edge a->b of a convex polygon wound turn (+1 anticlockwise)."""
    def side(p: Point2) -> float:
        return turn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))

    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def height_over(plane: DecalFace, face: DecalFace) -> float:
    """How far face's corners stand off plane's plane, at most."""
    return max(abs(plane.normal.dot(p - plane.corners[0])) for p in face.corners)


def overlap_area(a: DecalFace, b: DecalFace) -> float:
    """The area of b lying on a (a convex), 0 unless the two lie together. The far end of a long face stands well off a
    small one's plane, so the smaller of the two heights counts."""
    if a.normal.dot(b.normal) < FLAT or min(height_over(a, b), height_over(b, a)) > ON_TOP:
        return 0.0
    mine = a.flat(a.corners)
    turn = 1.0 if signed_area(mine) > 0 else -1.0
    poly = a.flat(b.corners)
    for p, q in zip(mine, mine[1:] + mine[:1]):
        poly = clip(poly, p, q, turn) if len(poly) >= 3 else []
    return abs(signed_area(poly)) if len(poly) >= 3 else 0.0


def decal_slots(obj) -> set[int]:
    """The material slots whose faces are decals: all of them on a decal mesh."""
    slots = range(max(1, len(obj.data.materials)))
    if shading_check.is_decal_mesh(obj):
        return set(slots)
    return {i for i in slots if i < len(obj.data.materials) and obj.data.materials[i] is not None
            and shading_check.is_decal_material(obj.data.materials[i])}


def decal_faces(objects) -> list[DecalFace]:
    """Every decal face of the objects' meshes as modelled (decal meshes carry no modifiers)."""
    out = []
    for obj in objects:
        me, slots = obj.data, decal_slots(obj)
        world, turn = obj.matrix_world, obj.matrix_world.to_3x3().inverted().transposed()
        out += [DecalFace(obj.name, p.index, [world @ me.vertices[v].co for v in p.vertices],
                          (turn @ p.normal).normalized()) for p in me.polygons if p.material_index in slots]
    return out


def cells(face: DecalFace) -> list[tuple[int, int, int]]:
    lo = [int(min(p[i] for p in face.corners) // CELL) for i in range(3)]
    hi = [int(max(p[i] for p in face.corners) // CELL) + 1 for i in range(3)]
    return [(x, y, z) for x in range(lo[0], hi[0]) for y in range(lo[1], hi[1]) for z in range(lo[2], hi[2])]


def overlaps(faces: list[DecalFace], min_area: float) -> list[Overlap]:
    grid: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for i, face in enumerate(faces):
        for c in cells(face):
            grid[c].append(i)
    pairs = {(i, j) for members in grid.values() for i in members for j in members if i < j}
    found = [Overlap(overlap_area(faces[i], faces[j]), faces[i], faces[j]) for i, j in sorted(pairs)]
    return [o for o in found if o.area >= min_area]


def groups() -> dict[str, list]:
    """Each exported collection's meshes with decal faces, or the whole file's."""
    out = {c.name: [o for o in c.all_objects if o.type == "MESH" and decal_slots(o)]
           for c in triangulate.exported_collections()}
    out = {name: objs for name, objs in out.items() if objs}
    if out:
        return out
    return {"(file)": [o for o in bpy.data.objects if o.type == "MESH" and decal_slots(o)]}


def report(name: str, found: list[Overlap]) -> None:
    by_pair: dict[tuple[str, str], list[Overlap]] = defaultdict(list)
    for o in found:
        by_pair[tuple(sorted((o.a.obj, o.b.obj)))].append(o)
    print("  %s: %d" % (name, len(found)))
    for (a, b), items in sorted(by_pair.items(), key=lambda kv: -len(kv[1])):
        print("    %s / %s: %d" % (a, b, len(items)))
        for o in sorted(items, key=lambda o: -o.area)[:SHOWN]:
            print("      %.1f mm2  %s#%d over %s#%d at (%.3f, %.3f, %.3f)" % (
                o.area * 1e6, o.a.obj, o.a.index, o.b.obj, o.b.index, *o.a.middle()))


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    min_area = float(argv[argv.index("--min-area") + 1]) * 1e-6 if "--min-area" in argv else 1e-6
    results = {name: overlaps(decal_faces(objs), min_area) for name, objs in groups().items()}
    print("DECAL_OVERLAPS %d pairs of faces of %.1f mm2 or more" % (
        sum(len(found) for found in results.values()), min_area * 1e6))
    for name, found in results.items():
        if found:
            report(name, found)


if __name__ == "__main__":
    main()
