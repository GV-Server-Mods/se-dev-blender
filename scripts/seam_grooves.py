"""Check, and with --fix lay, a one-sided seam strip so every line reads as one cut: each face right-handed (U, V
and the face normal), each run of touching faces running one way, and U inside the strip's clean run. The defaults
are Keen's classic seam, `Decals_Atlas_A_01` strip 58 (references/atlas-regions/seams.md, "Panel lines" and
"Groove direction").

    blender -b <copy>.blend --python seam_grooves.py                     report only
    blender -b <copy>.blend --python seam_grooves.py -- --fix --save     lay the faces and save the copy

Options: --box v0,v1 (the strip's V box), --clean u0,u1 (its clean U run; 0,1 for a strip with no marks),
--materials A,B (the materials holding the strip, names before any ".001").
Live: ns = {"__name__": "seam_grooves"}; exec(open(r"<skill>/scripts/seam_grooves.py").read(), ns), then
result = ns["lay"]([obj, ...], fix=False), a Report of the faces that break each rule.

Run it on finished decal meshes, after every cut and drape. A run is the faces with two corners within 2.5 mm of
each other's, so separate faces meeting at a fold or a cut count as one line. The run-one-way rule assumes a line
turns under 90 degrees at any one joint, as it does once its sharp corners are chamfered ("Joins and ends").
A face cut in pieces (under another line's tip) is laid as one: pieces sharing corners with one UV and one dP/du
flip, turn and move together, else each piece's own U shift shows the cut as a joint at the cut's slant. "split"
counts edges where two such pieces, coplanar with one dP/du, already carry different U along a slanted cut: lay
that face's U again in one piece.
"""
import argparse
import math
import sys
from collections import defaultdict
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

CLASSIC_BOX = (0.0073, 0.0239)                 # strip 58's V box
CLASSIC_CLEAN = (0.15, 0.74)                   # clear of its scratch columns at u 0.13, 0.14 and 0.96
STRIP_MATERIALS = ("Decals", "PanelingColorable", "PanelingDarker")
TOUCH = 0.0025          # corners this close meet
CLEAN_SLACK = 1e-4     # UVs are stored as 32-bit floats
SQUARE = 0.2            # U directions closer to square than this are left alone: no way to tell the run's way
FOLDED_BACK = -0.2      # faces folded back sharper than this are not one run
SAME_UV = 1e-5          # pieces' shared corners carrying UVs this close are one corner of one laid face
SAME_MAP = 0.01         # and pieces whose dP/du differ by less than this share one map of U
COPLANAR = 0.999        # normals this close lie in one plane
SLANT = 0.05            # a cut whose direction has more than this along U is not square across the strip

Point = tuple[float, float, float]


def uv_axes(loops: list[bmesh.types.BMLoop], uv: bmesh.types.BMLayerItem, world: Matrix) -> tuple[Vector, Vector] | None:
    """dP/du and dP/dv in world space, from the triple of consecutive corners of one face whose UVs span the most."""
    best = None
    for a in loops:
        b, c = a.link_loop_next, a.link_loop_next.link_loop_next
        s0, s1, s2 = a[uv].uv, b[uv].uv, c[uv].uv
        det = (s1.x - s0.x) * (s2.y - s0.y) - (s2.x - s0.x) * (s1.y - s0.y)
        if best is None or abs(det) > abs(best[0]):
            best = (det, a, b, c)
    if best is None or abs(best[0]) < 1e-10:
        return None
    det, a, b, c = best
    s0, s1, s2 = a[uv].uv, b[uv].uv, c[uv].uv
    e1, e2 = world @ b.vert.co - world @ a.vert.co, world @ c.vert.co - world @ a.vert.co
    du1, dv1, du2, dv2 = s1.x - s0.x, s1.y - s0.y, s2.x - s0.x, s2.y - s0.y
    return (e1 * dv2 - e2 * dv1) / det, (e2 * du1 - e1 * du2) / det


@dataclass
class Strip:
    """One face of the strip as it was laid, in its pieces (a cut under another line's tip splits a face, and the
    pieces share the cut's corners); its uv layer and V box, and its object's world matrix."""
    faces: list[bmesh.types.BMFace]
    uv: bmesh.types.BMLayerItem
    box: tuple[float, float]
    world: Matrix

    def loops(self) -> list[bmesh.types.BMLoop]:
        return [loop for f in self.faces for loop in f.loops]

    def corners(self) -> list[Vector]:
        verts = list(dict.fromkeys(v for f in self.faces for v in f.verts))
        return [self.world @ v.co for v in verts]

    def normal(self) -> Vector:
        return (self.world.to_3x3() @ self.faces[0].normal).normalized()

    def us(self) -> list[float]:
        return [loop[self.uv].uv.x for loop in self.loops()]

    def axes(self) -> tuple[Vector, Vector] | None:
        return uv_axes(self.loops(), self.uv, self.world)

    def flip_u(self) -> None:
        lo, hi = min(self.us()), max(self.us())
        for loop in self.loops():
            loop[self.uv].uv.x = lo + hi - loop[self.uv].uv.x

    def turn(self) -> None:
        """Half a turn in the strip: the same piece, run the other way."""
        self.flip_u()
        for loop in self.loops():
            loop[self.uv].uv.y = self.box[0] + self.box[1] - loop[self.uv].uv.y


@dataclass
class Report:
    """Faces of the strip, and how many break each rule (fixed, when laid with fix=True; splits are only found)."""
    faces: int
    mirrored: int
    reversed_at: list[Point]     # world points between two touching faces that run apart
    scratched: int
    split_at: list[Point]        # world points on cuts inside one laid face whose pieces carry different U

    def line(self) -> str:
        where = "".join("\n  reversed at (%.3f, %.3f, %.3f)" % p for p in self.reversed_at[:20])
        where += "".join("\n  split at (%.3f, %.3f, %.3f)" % p for p in self.split_at[:20])
        return "SEAM_GROOVES faces %d, mirrored %d, reversed joints %d, on scratches %d, split %d%s" % (
            self.faces, self.mirrored, len(self.reversed_at), self.scratched, len(self.split_at), where)


@dataclass
class Touching:
    """Which faces meet another along an edge: two corners or more within TOUCH, not folded back on it."""
    strips: list[Strip]
    corners: list[list[Vector]]
    tree: KDTree
    owner: list[int]

    @classmethod
    def from_strips(cls, strips: list[Strip]) -> "Touching":
        corners = [s.corners() for s in strips]
        owner = [i for i, pts in enumerate(corners) for _ in pts]
        tree = KDTree(len(owner))
        for n, p in enumerate(p for pts in corners for p in pts):
            tree.insert(p, n)
        tree.balance()
        return cls(strips, corners, tree, owner)

    def neighbours(self, i: int) -> list[int]:
        near: dict[int, set[int]] = defaultdict(set)
        for k, p in enumerate(self.corners[i]):
            for _, n, _ in self.tree.find_range(p, TOUCH):
                if self.owner[n] != i:
                    near[self.owner[n]].add(k)
        normal = self.strips[i].normal()
        return [j for j, mine in near.items() if len(mine) >= 2 and normal.dot(self.strips[j].normal()) > FOLDED_BACK]


def is_mirrored(strip: Strip) -> bool:
    axes = strip.axes()
    return axes is not None and axes[0].cross(axes[1]).dot(strip.normal()) < 0


def agrees(a: Strip, b: Strip) -> bool:
    """Both right-handed: does b's U point a's way along the line?"""
    axes_a, axes_b = a.axes(), b.axes()
    if axes_a is None or axes_b is None:
        return True
    return axes_a[0].normalized().dot(axes_b[0].normalized()) > -SQUARE


def is_square(a: Strip, b: Strip) -> bool:
    """U meets U square (a mitre with no chamfer): either way agrees, so the joint can't tell which way b runs."""
    axes_a, axes_b = a.axes(), b.axes()
    return axes_a is None or axes_b is None or abs(axes_a[0].normalized().dot(axes_b[0].normalized())) <= SQUARE


def reversed_joints(touching: Touching) -> list[tuple[float, float, float]]:
    """Where two touching faces run opposite ways. Left after a fix only where three or more lines meet at one point."""
    strips = touching.strips
    pairs = [(i, j) for i in range(len(strips)) for j in touching.neighbours(i) if i < j]
    return [tuple(middle(strips[i]).lerp(middle(strips[j]), 0.5)) for i, j in pairs if not agrees(strips[i], strips[j])]


def middle(strip: Strip) -> Vector:
    corners = strip.corners()
    return sum(corners, Vector()) / len(corners)


def run_one_way(touching: Touching) -> None:
    """Turn each run of touching faces to run its first face's way."""
    seen: set[int] = set()
    for seed in range(len(touching.strips)):
        if seed not in seen:
            spread(touching, seed, seen)


def spread(touching: Touching, seed: int, seen: set[int]) -> None:
    """Turn every face in seed's run that runs against the face it was reached from."""
    strips = touching.strips
    seen.add(seed)
    queue = [seed]
    while queue:
        i = queue.pop()
        fresh = [j for j in touching.neighbours(i) if j not in seen and not is_square(strips[i], strips[j])]
        for j in (j for j in fresh if not agrees(strips[i], strips[j])):
            strips[j].turn()
        seen.update(fresh)
        queue += fresh


def is_scratched(strip: Strip, clean: tuple[float, float]) -> bool:
    """U wraps within the strip, so a face is clean if it fits the clean run in some whole repeat."""
    u0, u1 = min(strip.us()), max(strip.us())
    shift = -math.floor(u0)
    return not (clean[0] - CLEAN_SLACK <= u0 + shift and u1 + shift <= clean[1] + CLEAN_SLACK)


def move_off_scratches(strip: Strip, clean: tuple[float, float]) -> None:
    """Start the face's U at the clean run's start, squeezed if it is longer: the groove is even along U there."""
    u0, u1 = min(strip.us()), max(strip.us())
    scale = min(1.0, (clean[1] - clean[0]) / max(u1 - u0, 1e-9))
    for loop in strip.loops():
        loop[strip.uv].uv.x = clean[0] + (loop[strip.uv].uv.x - u0) * scale


@dataclass
class Pieces:
    """The strip's faces of one mesh, each with the dP/du it maps U along, and which laid face each belongs to."""
    faces: list[bmesh.types.BMFace]
    u_dirs: list[Vector | None]
    parent: list[int]

    @classmethod
    def from_faces(cls, faces: list[bmesh.types.BMFace], uv: bmesh.types.BMLayerItem, world: Matrix) -> "Pieces":
        u_dirs = []
        for f in faces:
            axes = uv_axes(list(f.loops), uv, world)
            u_dirs.append(axes[0] if axes is not None else None)
        return cls(faces, u_dirs, list(range(len(faces))))

    def one_map(self, i: int, j: int) -> bool:
        a, b = self.u_dirs[i], self.u_dirs[j]
        return a is not None and b is not None and (a - b).length < SAME_MAP * a.length

    def root(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def join(self, i: int, j: int) -> None:
        self.parent[self.root(i)] = self.root(j)


def laid_faces(faces: list[bmesh.types.BMFace], uv: bmesh.types.BMLayerItem, world: Matrix) -> list[list[bmesh.types.BMFace]]:
    """The faces gathered into the faces they were laid as: pieces sharing corners with one UV and one dP/du. UV alone
    would also join runs meeting at a mitre, which then turn together and come out mirrored."""
    pieces = Pieces.from_faces(faces, uv, world)
    index = {f: i for i, f in enumerate(faces)}
    for v in {v for f in faces for v in f.verts}:
        mine = [loop for loop in v.link_loops if loop.face in index]
        for k, a in enumerate(mine):
            for b in mine[k + 1:]:
                i, j = index[a.face], index[b.face]
                if (a[uv].uv - b[uv].uv).length < SAME_UV and pieces.one_map(i, j):
                    pieces.join(i, j)
    laid: dict[int, list[bmesh.types.BMFace]] = defaultdict(list)
    for f, i in index.items():
        laid[pieces.root(i)].append(f)
    return list(laid.values())


def split_cuts(strips: list[Strip]) -> list[Point]:
    """Edges shared by two laid faces in one plane with one dP/du whose U differs there, along a slanted cut."""
    owner = {f: n for n, s in enumerate(strips) for f in s.faces}
    found = []
    for edge in {e for s in strips for f in s.faces for e in f.edges}:
        sides = [f for f in edge.link_faces if f in owner]
        if len(sides) != 2 or owner[sides[0]] == owner[sides[1]]:
            continue
        a, b = strips[owner[sides[0]]], strips[owner[sides[1]]]
        if is_split(a, b, edge):
            found.append(tuple(a.world @ ((edge.verts[0].co + edge.verts[1].co) / 2)))
    return found


def is_split(a: Strip, b: Strip, edge: bmesh.types.BMEdge) -> bool:
    axes_a, axes_b = a.axes(), b.axes()
    if axes_a is None or axes_b is None or a.normal().dot(b.normal()) < COPLANAR:
        return False
    if (axes_a[0] - axes_b[0]).length >= SAME_MAP * axes_a[0].length:
        return False
    cut = (a.world.to_3x3() @ (edge.verts[1].co - edge.verts[0].co)).normalized()
    if abs(cut.dot(axes_a[0].normalized())) <= SLANT:
        return False
    return any(abs(la[a.uv].uv.x - lb[b.uv].uv.x) > SAME_UV
               for v in edge.verts for la in v.link_loops for lb in v.link_loops
               if la.face in a.faces and lb.face in b.faces)


def strips_of(bm: bmesh.types.BMesh, world: Matrix, materials: list[str], box: tuple[float, float]) -> list[Strip]:
    uv = bm.loops.layers.uv.active
    picked = [f for f in bm.faces if f.material_index < len(materials) and materials[f.material_index]]
    faces = [f for f in picked if all(box[0] - 0.002 < loop[uv].uv.y < box[1] + 0.002 for loop in f.loops)]
    return [Strip(pieces, uv, box, world) for pieces in laid_faces(faces, uv, world)]


def strip_materials(ob: bpy.types.Object, names: tuple[str, ...]) -> list[str]:
    """The object's material slots, blank where the slot holds no strip material."""
    slots = [m.name.split(".")[0] if m else "" for m in ob.data.materials]
    return [name if name in names else "" for name in slots]


def lay(objects: list[bpy.types.Object], fix: bool = False, box: tuple[float, float] = CLASSIC_BOX,
        clean: tuple[float, float] = CLASSIC_CLEAN, materials: tuple[str, ...] = STRIP_MATERIALS) -> Report:
    """Count the strip's faces that break each rule on objects; with fix, lay them right and write the meshes back."""
    meshes, strips, done = [], [], set()
    for ob in objects:
        slots = strip_materials(ob, materials) if ob.type == "MESH" else []
        if not any(slots) or ob.data in done:
            continue
        done.add(ob.data)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        meshes.append((ob, bm))
        strips += strips_of(bm, ob.matrix_world.copy(), slots, box)
    mirrored = [s for s in strips if is_mirrored(s)]
    for s in mirrored:
        s.flip_u()
    touching = Touching.from_strips(strips)
    report = Report(len(strips), len(mirrored), reversed_joints(touching), sum(is_scratched(s, clean) for s in strips),
                    split_cuts(strips))
    if fix:
        run_one_way(touching)
        for s in (s for s in strips if is_scratched(s, clean)):
            move_off_scratches(s, clean)
    for ob, bm in meshes:
        if fix:
            bm.to_mesh(ob.data)
        bm.free()
    return report


def pair(text: str) -> tuple[float, float]:
    a, b = (float(x) for x in text.split(","))
    return a, b


def main() -> None:
    parser = argparse.ArgumentParser(prog="seam_grooves.py")
    parser.add_argument("--fix", action="store_true")
    parser.add_argument("--save", action="store_true", help="save the .blend after --fix (work on a copy)")
    parser.add_argument("--box", type=pair, default=CLASSIC_BOX)
    parser.add_argument("--clean", type=pair, default=CLASSIC_CLEAN)
    parser.add_argument("--materials", type=lambda t: tuple(t.split(",")), default=STRIP_MATERIALS)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    report = lay(list(bpy.data.objects), args.fix, args.box, args.clean, args.materials)
    print(report.line() + (" (laid)" if args.fix else ""))
    if args.fix and args.save:
        bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
