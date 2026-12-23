"""Check that every end of every panel line goes somewhere: into another line, off an edge, or under a part.

    blender -b <file>.blend --python line_ends.py [-- --bands NAME,NAME=v0,v1;NAME=v0,v1]

An end is a face edge that runs across the strip (its V changes, whatever its U does), so angled and pointed ends count
too. Each end is one of:

    meets     both corners lie on an edge of another line face, and the groove carries on there at the same place across the strip
    OFF       it meets, but the groove jumps sideways
    GAP       it stops up to 4 mm short of another line, or meets it at an angle that leaves a wedge
    edge      it stops at a fold, a rim or a border of the part
    part      it runs into another part, which has no edge of its own there
    covered   another face stands over it
    LOOSE     it stops in open plate

OFF, GAP and LOOSE are faults; look before fixing: two lines that end on either side of one rim read as a GAP. A line
that stops up to 12 mm short of a rim or a part reads as "edge" or "part", so look at those ends close up. "NOTHING
READ" means there are no line faces in the bands: not a pass.
Checks each exported collection (Main, each LOD, each build stage) on its own, or the whole scene in a file with no SEUT
collections. Default bands: seam_joints.py's. Blender 4.1 or later. Live: ns = {"__name__": "line_ends"};
exec(open(r"<skill>/scripts/line_ends.py").read(), ns), then ns["check"](scene, objects).text().
"""
import math
import os
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import shading_check  # noqa: E402
import triangulate  # noqa: E402
from seam_joints import BANDS, V_SLACK, Band, band_of, parse_bands  # noqa: E402

ACROSS = 0.35           # of the strip's V: an edge crossing this much is an end (a pointed end's halves cross half each)
TOUCH = 0.0004          # metres: both corners this close to another line's edge meet it
SHORT = 0.004           # metres: closer than this but not touching is a gap
GROOVE = 0.12           # of the strip's V: the groove may be this far off where two lines meet
NEAR_EDGE = 0.012       # metres from the part's edge that still reads as running off it (a wide bevel's last facet)
FOLD = math.radians(3)
COVER = 0.05            # metres: a face this close above an end hides it
INSIDE = 0.5            # metres: how far to look for the wall of a part the end lies inside
FAULTS = ("OFF", "GAP", "LOOSE")
SHOWN = 20


@dataclass
class LineFace:
    corners: list[Vector]
    v: list[float]              # across the strip, 0 to 1
    normal: Vector
    obj: str


@dataclass
class Fault:
    kind: str
    obj: str
    place: Vector
    amount: float               # GAP and LOOSE: mm to the nearest line or edge; OFF: share of the strip


@dataclass
class Report:
    kinds: Counter[str] = field(default_factory=Counter)
    faults: list[Fault] = field(default_factory=list)

    def text(self) -> str:
        if not self.kinds:
            return "LINE_ENDS NOTHING READ: no line faces in the bands"
        rows = ["LINE_ENDS " + ", ".join(f"{k} {n}" for k, n in sorted(self.kinds.items())) + f"; faults {len(self.faults)}"]
        rows += [f"  {f.kind} {f.obj} {f.amount:.2f} at ({f.place.x:.3f}, {f.place.y:.3f}, {f.place.z:.3f})" for f in self.faults[:SHOWN]]
        return "\n".join(rows)


class Edges:
    """Segments, found by nearness."""

    def __init__(self, segments: list[tuple[Vector, Vector]]) -> None:
        self.segments = segments
        points = [p for segment in segments for p in segment]
        self.tree = BVHTree.FromPolygons(points, [(2 * i, 2 * i + 1, 2 * i + 1) for i in range(len(segments))]) if segments else None

    def near(self, place: Vector, reach: float) -> list[int]:
        return sorted({i for _, _, i, _ in self.tree.find_nearest_range(place, reach)}) if self.tree else []

    def distance(self, i: int, place: Vector) -> tuple[float, float]:
        """How far a place is from a segment, and where along it (0 to 1)."""
        a, b = self.segments[i]
        way = b - a
        t = max(0.0, min(1.0, (place - a).dot(way) / max(way.length_squared, 1e-12)))
        return (a + way * t - place).length, t


def is_decal(material: bpy.types.Material | None) -> bool:
    return material is not None and material.name.startswith(("Atlas", "Decals", "Paneling", "TextAtlas", "ButtonsAtlas"))


def line_faces(ob: bpy.types.Object, bands: dict[str, Band]) -> list[LineFace]:
    mesh, world = ob.data, ob.matrix_world
    layer = mesh.uv_layers.active
    slots = [band_of(m, bands) for m in mesh.materials]
    if layer is None or not any(slots):
        return []
    turn = world.to_3x3().inverted().transposed()
    faces = []
    for p in mesh.polygons:
        band = slots[p.material_index] if p.material_index < len(slots) else None
        if band is None:
            continue
        low, high = band
        v = [layer.data[i].uv.y for i in p.loop_indices]
        if not all(low - V_SLACK < one < high + V_SLACK for one in v):
            continue
        faces.append(LineFace([world @ mesh.vertices[i].co for i in p.vertices], [(one - low) / (high - low) for one in v],
                              (turn @ p.normal).normalized(), ob.name))
    return faces


def solid(scene: bpy.types.Scene, objects: list[bpy.types.Object]) -> tuple[Edges, BVHTree | None]:
    """The folds, rims and borders of everything that isn't a decal, with modifiers applied, and its faces."""
    graph = shading_check.scene_depsgraph(scene)
    segments, verts, polys = [], [], []
    for ob in objects:
        shape = ob.evaluated_get(graph)
        mesh = shape.to_mesh()
        world, base = ob.matrix_world, len(verts)
        verts += [world @ v.co for v in mesh.vertices]
        beside: dict[tuple[int, int], list[Vector]] = defaultdict(list)
        for p in mesh.polygons:
            if p.material_index < len(mesh.materials) and is_decal(mesh.materials[p.material_index]):
                continue
            polys.append([base + i for i in p.vertices])
            for key in p.edge_keys:
                beside[key].append(p.normal.copy())
        segments += [(verts[base + a], verts[base + b]) for (a, b), n in beside.items() if len(n) != 2 or n[0].angle(n[1], 0.0) > FOLD]
        shape.to_mesh_clear()
    return Edges(segments), BVHTree.FromPolygons(verts, polys) if polys else None


class Lines:
    """Every line face's edges, to look an end up in."""

    def __init__(self, faces: list[LineFace]) -> None:
        self.faces = faces
        self.owner = [(n, k) for n, face in enumerate(faces) for k in range(len(face.corners))]
        self.edges = Edges([(faces[n].corners[k], faces[n].corners[(k + 1) % len(faces[n].corners)]) for n, k in self.owner])

    def ends(self) -> list[tuple[int, int]]:
        """(face, corner) of every edge that runs across its strip."""
        return [(n, k) for n, k in self.owner
                if abs(self.faces[n].v[k] - self.faces[n].v[(k + 1) % len(self.faces[n].v)]) >= ACROSS]

    def meeting(self, n: int, k: int) -> tuple[float, float]:
        """Metres to the nearest edge of another line face, taken at the worse corner, and how far the groove is off there."""
        face = self.faces[n]
        after = (k + 1) % len(face.corners)
        best = (math.inf, 0.0)
        for i in self.edges.near((face.corners[k] + face.corners[after]) / 2, SHORT):
            other, j = self.owner[i]
            if other == n:
                continue
            (da, ta), (db, tb) = (self.edges.distance(i, face.corners[c]) for c in (k, after))
            if max(da, db) < best[0]:
                v = self.faces[other].v
                here = [v[j] + (v[(j + 1) % len(v)] - v[j]) * t for t in (ta, tb)]
                best = (max(da, db), groove_jump((face.v[k], face.v[after]), here))
        return best


def groove_jump(mine: Sequence[float], other: Sequence[float]) -> float:
    """How far apart two meeting ends' V lie, with the other strip laid either way round, the same way at both corners."""
    same = max(abs(m - o) for m, o in zip(mine, other))
    turned = max(abs(1 - m - o) for m, o in zip(mine, other))
    return min(same, turned)


def runs_into(tree: BVHTree, face: LineFace, middle: Vector) -> bool:
    """Whether a part stands in the line's way just past its end, or the end already lies inside one."""
    onward = (middle - sum(face.corners, Vector()) / len(face.corners)).normalized()
    if tree.ray_cast(middle - onward * 0.002, onward, NEAR_EDGE)[0] is not None:
        return True
    place, normal, _, _ = tree.ray_cast(middle + face.normal * 1e-4, face.normal, INSIDE)
    return place is not None and normal.dot(face.normal) > 0


def check(scene: bpy.types.Scene, objects: Iterable[bpy.types.Object], bands: dict[str, Band] = BANDS) -> Report:
    """Every line end among these objects. Leave copies in the same place (LODs, build stages) out, or each hides the other's loose ends."""
    report = Report()
    scene.view_layers[0].update()
    meshes = [o for o in objects if o.type == "MESH" and not o.hide_render]
    faces = [f for o in meshes for f in line_faces(o, bands)]
    if not faces:
        return report
    lines = Lines(faces)
    folds, tree = solid(scene, meshes)
    for n, k in lines.ends():
        face = faces[n]
        middle = (face.corners[k] + face.corners[(k + 1) % len(face.corners)]) / 2
        gap, off = lines.meeting(n, k)
        if gap < TOUCH:
            kind, amount = ("OFF", off) if off > GROOVE else ("meets", 0.0)
        elif gap < SHORT:
            kind, amount = "GAP", gap * 1000
        elif any(folds.distance(i, middle)[0] <= NEAR_EDGE for i in folds.near(middle, NEAR_EDGE)):
            kind, amount = "edge", 0.0
        elif tree and runs_into(tree, face, middle):
            kind, amount = "part", 0.0
        elif tree and tree.ray_cast(middle + face.normal * 1e-4, face.normal, COVER)[0] is not None:
            kind, amount = "covered", 0.0
        else:
            reach = folds.near(middle, 0.5)
            kind, amount = "LOOSE", min((folds.distance(i, middle)[0] for i in reach), default=math.inf) * 1000
        report.kinds[kind] += 1
        if kind in FAULTS:
            report.faults.append(Fault(kind, face.obj, middle, amount))
    return report


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bands = parse_bands(argv[argv.index("--bands") + 1]) if "--bands" in argv else BANDS
    groups = [(c.name, c.seut.scene, c.all_objects) for c in triangulate.exported_collections()]
    for name, scene, objects in groups or [(s.name, s, s.objects) for s in bpy.data.scenes]:
        print(f"[{name}]")
        print(check(scene, objects, bands).text())


if __name__ == "__main__":
    main()
