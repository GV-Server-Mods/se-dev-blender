"""Find bevels between two materials that take one side's material on some edges and the other side's elsewhere.

    blender -b <file>.blend --python <skill>/scripts/bevel_borders.py [-- --narrow 0.016]

A Bevel modifier left on Material Index -1 picks each strip's and corner facet's material by itself, so round one
painted plate some edges come out painted, others dark, with odd triangles at the corners. For every pair of materials
that meet at a bevel this adds up how many metres of strip took each one. A pair that went both ways is MIXED, with the
places of the shorter share; a corner facet that took the other material than such a strip beside it is a CORNER fault.
Strips are faces narrower than --narrow metres (area over longest edge). Rings and trim between two faces of one
material, or of a third material, are left alone, and so are decals. Reads each exported collection with modifiers
applied (every scene when there is none) and changes nothing. Exits 1 on a fault or when it read no mesh.

Live or from a builder: bevel_borders.check(scene, objects) returns a list of lines, empty when all is well.
"""
import math
import os
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import line_ends  # noqa: E402
import shading_check  # noqa: E402
import triangulate  # noqa: E402

NARROW = 0.016                      # metres: wider than the bevels, narrower than any plate
SAME = 5                            # decimals: corners this close are one point
BENT = math.cos(math.radians(20))   # two sides closer to level than this are not a bevelled edge
SEGMENTS = 8                        # strips side by side across one bevel, at most

Edge = frozenset[tuple[float, ...]]
Pair = tuple[int, int]              # two material slots, lower first


@dataclass
class Facet:
    index: int
    slot: int
    normal: Vector
    centre: Vector
    edges: list[Edge]
    narrow: bool


@dataclass
class Border:
    """The bevel strips between two materials: (metres, place) of each, by the material it took."""
    strips: dict[int, list[tuple[float, Vector]]] = field(default_factory=lambda: defaultdict(list))

    def metres(self, slot: int) -> float:
        return sum(length for length, _ in self.strips[slot])

    def winner(self) -> int:
        return max(self.strips, key=self.metres)


def length(edge: Edge) -> float:
    ends = [Vector(p) for p in edge]
    return (ends[0] - ends[-1]).length


class Shape:
    """A mesh's faces without its decals, joined where their edges lie in the same place."""

    def __init__(self, mesh: bpy.types.Mesh, narrow: float) -> None:
        decal = [line_ends.is_decal(m) for m in mesh.materials]
        spot = [tuple(round(c, SAME) for c in v.co) for v in mesh.vertices]
        self.facets: dict[int, Facet] = {}
        self.beside: dict[Edge, list[int]] = defaultdict(list)
        for p in mesh.polygons:
            if p.material_index < len(decal) and decal[p.material_index]:
                continue
            corners = [spot[i] for i in p.vertices]
            edges = [frozenset(pair) for pair in zip(corners, corners[1:] + corners[:1])]
            longest = max(length(e) for e in edges)
            thin = longest == 0 or p.area / longest < narrow
            self.facets[p.index] = Facet(p.index, p.material_index, p.normal.copy(), p.center.copy(), edges, thin)
            for edge in edges:
                self.beside[edge].append(p.index)

    def across(self, facet: Facet, edge: Edge) -> Facet | None:
        others = [i for i in self.beside[edge] if i != facet.index]
        return self.facets[others[0]] if len(others) == 1 else None

    def plate(self, facet: Facet, edge: Edge) -> Facet | None:
        """The first wide face past this edge, over the bevel's other segments."""
        for _ in range(SEGMENTS):
            on = self.across(facet, edge)
            if on is None or not on.narrow:
                return on
            if len(on.edges) != 4:
                return None
            facet, edge = on, on.edges[(on.edges.index(edge) + 2) % 4]
        return None

    def sides(self, facet: Facet) -> tuple[Facet, Facet, float] | None:
        """The two plates a bevel strip lies between, and the strip's length."""
        if not facet.narrow or len(facet.edges) != 4:
            return None
        for k in sorted((0, 1), key=lambda k: -length(facet.edges[k])):
            a, b = (self.plate(facet, facet.edges[i]) for i in (k, k + 2))
            if a and b and a is not b and a.normal.dot(b.normal) < BENT:
                return a, b, length(facet.edges[k])
        return None


def faults(shape: Shape, names: list[str], place: Callable[[Vector], str]) -> list[str]:
    borders: dict[Pair, Border] = defaultdict(Border)
    strips: dict[int, Pair | None] = {}     # each strip, and the border it lies on
    out = []
    for facet in shape.facets.values():
        found = shape.sides(facet)
        if found is None:
            continue
        a, b, metres = found
        pair = (min(a.slot, b.slot), max(a.slot, b.slot))
        on_border = a.slot != b.slot and facet.slot in pair
        strips[facet.index] = pair if on_border else None
        if on_border:
            borders[pair].strips[facet.slot].append((metres, facet.centre))
    for border in borders.values():
        if len(border.strips) < 2:
            continue
        most = border.winner()
        least = next(slot for slot in border.strips if slot != most)
        spots = ", ".join(place(spot) for _, spot in sorted(border.strips[least], key=lambda s: -s[0])[:3])
        out.append(f"MIXED {names[most]} on {border.metres(most):.2f} m of bevel, {names[least]} on {border.metres(least):.2f} m, at {spots}")
    for facet in shape.facets.values():
        if not facet.narrow or facet.index in strips:
            continue
        joined = {strips[i] for edge in facet.edges for i in shape.beside[edge] if strips.get(i)}
        for pair in joined:
            most = borders[pair].winner()
            if facet.slot in pair and facet.slot != most:
                out.append(f"CORNER {names[facet.slot]} beside strips of {names[most]} at {place(facet.centre)}")
    return out


def check(scene: bpy.types.Scene, objects: Iterable[bpy.types.Object], narrow: float = NARROW) -> list[str]:
    graph = shading_check.scene_depsgraph(scene)
    out = []
    for ob in objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        shape = ob.evaluated_get(graph)
        mesh = shape.to_mesh()
        names = [m.name if m else "no material" for m in mesh.materials]

        def place(spot: Vector, world=ob.matrix_world) -> str:
            return "(%.3f, %.3f, %.3f)" % tuple(world @ spot)

        if len(names) > 1:
            out += [f"  {ob.name}: {fault}" for fault in faults(Shape(mesh, narrow), names, place)]
        shape.to_mesh_clear()
    return out


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    narrow = float(argv[argv.index("--narrow") + 1]) if "--narrow" in argv else NARROW
    groups = [(c.name, c.seut.scene, c.all_objects) for c in triangulate.exported_collections()]
    read = found = 0
    for name, scene, objects in groups or [(s.name, s, s.objects) for s in bpy.data.scenes]:
        read += sum(ob.type == "MESH" for ob in objects)
        lines = check(scene, objects, narrow)
        found += len(lines)
        print("\n".join([f"[{name}] {len(lines)} faults"] + lines))
    if not read:
        print("NOTHING CHECKED: no mesh found")
    if found or not read:
        sys.exit(1)


if __name__ == "__main__":
    main()
