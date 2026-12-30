"""Check a finished panel-line network: joints whose corners don't meet (a broken mitre), turns sharper than 45 degrees
in one joint (a corner with no chamfer or steps), a model mixing corner styles, and decal faces facing into their
surface (inside out). seam_grooves.py checks groove direction and decal_overlaps.py overlaps; neither sees these
(references/atlas-regions/seams.md, "Check the finished lines").

    blender -b <file>.blend --python seam_joints.py [-- --bands NAME,NAME=v0,v1;NAME=v0,v1]

--bands: which materials hold line strips and each strip's V box; names match a material name's start. Default:
Decals, PanelingColorable, PanelingDarker on strip 58 (0.0073-0.0239) and Atlas4 on piece 3 (0.4834-0.5166), with the
clear margin Keen's faces take in on either side of it. A "NOT READ" row names faces just outside a strip's box: they are
probably lines, and nothing here looked at them.
Live: ns = {"__name__": "seam_joints"}; exec(open(r"<skill>/scripts/seam_joints.py").read(), ns), then
report = ns["check"](scene), a Report; report.text() prints it.

A line face is a quad inside a strip's V box whose two ends run across the strip, square or mitred (pointed tips are
triangles and are left out; scripts/line_ends.py checks where every end goes). "NOTHING CHECKED" means no such face was
read: not a pass. Two faces meet where the middles of their ends lie within 3 mm; three or more ends there are a T
or a crossing and are left out. A joint's turn is read against the end's cut edge, so a line draped over a fold
doesn't turn there. A corner is the joints linked through faces shorter than 4 cm, each turning 5 degrees or more:
one joint is SHARP, two CHAMFER, three or more STEPPED. Keen turns a 90 degree corner in steps of at most 45 degrees
(references/keen-style/panel-lines-bolts.md, "Corner sequences").
"""
import math
import os
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import shading_check  # noqa: E402

Band = tuple[float, float]
PIECE_3: Band = (0.4834, 0.5166)
BANDS: dict[str, Band] = {"Decals": (0.0073, 0.0239), "PanelingColorable": (0.0073, 0.0239),
                          "PanelingDarker": (0.0073, 0.0239), "Atlas4": PIECE_3}
V_SLACK = 0.002
PIECE_3_MARGIN = 0.04   # Atlas4 is clear for 0.047 or more either side of piece 3, and Keen's faces run up to 0.038 into it
MEET = 0.003            # end middles this close meet
MISS = 0.0015           # a corner farther than this from every corner of the other end breaks the mitre
SAME = 0.0001           # corners this close are one corner
STEP_MIN = 5.0          # degrees: smaller turns are a line following a gentle curve
SHORT = 0.04            # a face shorter than this between two turning joints is a chamfer or a step
CORNER_MIN = 30.0       # degrees: a corner turns at least this in all
MAX_STEP = 46.0         # degrees: one joint turning more than this is a corner with no chamfer (45 reads 44.4 on a slope)
FULL_CORNER = 80.0      # degrees: corners turning this much are compared for one style
FACING = 0.006          # how far to look for the surface behind and in front of a decal face
SHOWN = 20


@dataclass
class End:
    """One end of a line face: its middle, the direction out of the face through it, its two corners."""
    face: int
    middle: Vector
    out: Vector
    corners: tuple[Vector, Vector]

    def cut(self) -> Vector:
        return (self.corners[0] - self.corners[1]).normalized()


@dataclass
class StripFace:
    corners: list[Vector]
    v: list[float]      # across the strip, 0 to 1


@dataclass
class LineFace:
    obj: str
    length: float


@dataclass
class Joint:
    a: End
    b: End
    turn: float
    gap: float


@dataclass
class Corner:
    obj: str
    joints: list[Joint]

    def total(self) -> float:
        return sum(j.turn for j in self.joints)

    def kind(self) -> str:
        return "SHARP" if len(self.joints) == 1 else "CHAMFER" if len(self.joints) == 2 else "STEPPED"


@dataclass
class Report:
    joints: list[Joint] = field(default_factory=list)
    corners: list[Corner] = field(default_factory=list)
    inside_out: dict[str, list[Vector]] = field(default_factory=dict)
    faces: list[LineFace] = field(default_factory=list)
    not_read: list[str] = field(default_factory=list)

    def broken(self) -> list[Joint]:
        return [j for j in self.joints if j.gap > MISS]

    def sharp(self) -> list[Joint]:
        return [j for j in self.joints if j.turn > MAX_STEP]

    def styles(self) -> dict[str, int]:
        count: dict[str, int] = defaultdict(int)
        for c in self.corners:
            if c.total() >= FULL_CORNER:
                count[c.kind()] += 1
        return dict(count)

    def text(self) -> str:
        if not self.faces:
            return "\n".join(["SEAM_JOINTS NOTHING CHECKED: no line face in the bands"] + self.not_read + self.inside_out_rows())
        styles = self.styles()
        rows = ["SEAM_JOINTS joints %d, broken %d, sharp %d, corner styles %s%s, inside out %d" % (
            len(self.joints), len(self.broken()), len(self.sharp()), styles or "{}",
            " (mixed)" if len(styles) > 1 else "", sum(len(v) for v in self.inside_out.values()))]
        rows += ["  broken %s / %s gap %.1f mm turn %.1f at %s" % (
            self.faces[j.a.face].obj, self.faces[j.b.face].obj, j.gap * 1000, j.turn, at(j.a.middle))
            for j in self.broken()[:SHOWN]]
        rows += ["  sharp %s turn %.1f at %s" % (self.faces[j.a.face].obj, j.turn, at(j.a.middle))
                 for j in self.sharp()[:SHOWN]]
        if len(styles) > 1:
            rows += ["  %s %s total %.1f [%s] at %s" % (c.kind(), c.obj, c.total(),
                                                       " ".join("%.1f" % j.turn for j in c.joints), at(c.joints[0].a.middle))
                     for c in self.corners if c.total() >= FULL_CORNER][:SHOWN]
        return "\n".join(rows + self.not_read + self.inside_out_rows())

    def inside_out_rows(self) -> list[str]:
        return ["  inside out %s: %d, first at %s" % (name, len(points), at(points[0]))
                for name, points in self.inside_out.items()]


def at(p: Vector) -> str:
    return "(%.3f, %.3f, %.3f)" % tuple(p)


def band_of(material: bpy.types.Material | None, bands: dict[str, Band]) -> Band | None:
    if material is None:
        return None
    return next((b for name, b in bands.items() if material.name.startswith(name)), None)


def in_strip(v: list[float], band: Band) -> bool:
    room = PIECE_3_MARGIN if band == PIECE_3 else V_SLACK
    return all(band[0] - room < one < band[1] + room for one in v)


def banded_faces(mesh: bpy.types.Mesh, bands: dict[str, Band]) -> Iterator[tuple[bpy.types.MeshPolygon, Band, list[float]]]:
    """Every face whose material holds a strip, with that strip's V box and the V of the face's corners."""
    slots = [band_of(m, bands) for m in mesh.materials]
    uv = mesh.uv_layers.active
    if uv is None or not any(slots):
        return
    for p in mesh.polygons:
        band = slots[p.material_index] if p.material_index < len(slots) else None
        if band is not None:
            yield p, band, [uv.data[i].uv.y for i in p.loop_indices]


def not_read(objects: Iterable[bpy.types.Object], bands: dict[str, Band]) -> list[str]:
    """A row per material with faces that share a quarter of their strip's V box or more, are at most twice its height,
    and don't fit it: probably lines, with their V laid wider or beside it."""
    found: dict[str, list[float]] = defaultdict(list)
    count: dict[str, int] = defaultdict(int)
    for obj in objects:
        for p, (low, high), v in banded_faces(obj.data, bands):
            shared = min(max(v), high) - max(min(v), low)
            if in_strip(v, (low, high)) or shared < (high - low) / 4 or max(v) - min(v) > 2 * (high - low):
                continue
            name = obj.data.materials[p.material_index].name
            found[name] += v
            count[name] += 1
    return ["  NOT READ %s: %d faces at v %.4f-%.4f, just outside its strip; pass that box with --bands" % (
        name, count[name], min(v), max(v)) for name, v in sorted(found.items())]


def strip_faces(obj: bpy.types.Object, bands: dict[str, Band], sides: int) -> list[StripFace]:
    """Every face of obj with this many sides that lies inside a strip's V box."""
    me, world = obj.data, obj.matrix_world
    out = []
    for p, band, v in banded_faces(me, bands):
        if p.loop_total == sides and in_strip(v, band):
            spots = [world @ me.vertices[me.loops[i].vertex_index].co for i in p.loop_indices]
            out.append(StripFace(spots, [(one - band[0]) / (band[1] - band[0]) for one in v]))
    return out


def line_ends(obj: bpy.types.Object, bands: dict[str, Band], faces: list[LineFace]) -> list[End]:
    """Both ends of every line face of obj, in world space; adds each face to faces."""
    ends = []
    for strip in strip_faces(obj, bands, 4):
        spots, v = strip.corners, strip.v
        across = [k for k in range(4) if abs(v[k] - v[(k + 1) % 4]) > 0.5]
        if across not in ([0, 2], [1, 3]):
            continue
        a, b = ([spots[k], spots[(k + 1) % 4]] for k in across)
        ma, mb = (a[0] + a[1]) / 2, (b[0] + b[1]) / 2
        if (mb - ma).length < 1e-5:
            continue
        n = len(faces)
        faces.append(LineFace(obj.name, (mb - ma).length))
        ends += [End(n, ma, (ma - mb).normalized(), (a[0], a[1])), End(n, mb, (mb - ma).normalized(), (b[0], b[1]))]
    return ends


def turn_between(a: End, b: End) -> float:
    """Degrees the line turns from a's face into b's, read against a's cut edge (0 across a fold)."""
    cut = a.cut()
    return abs(math.degrees(a.out.angle(cut, 0.0)) - math.degrees((-b.out).angle(cut, 0.0)))


def meetings(ends: list[End]) -> list[list[int]]:
    """Groups of ends whose middles lie within MEET of each other, chained."""
    tree = KDTree(len(ends))
    for i, e in enumerate(ends):
        tree.insert(e.middle, i)
    tree.balance()
    group = list(range(len(ends)))

    def root(i: int) -> int:
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i

    for i, e in enumerate(ends):
        for _, j, _ in tree.find_range(e.middle, MEET):
            group[root(i)] = root(j)
    out: dict[int, list[int]] = defaultdict(list)
    for i in range(len(ends)):
        out[root(i)].append(i)
    return list(out.values())


def filled(a: End, b: End, wedges: list[StripFace]) -> bool:
    """Whether a triangle spans the two ends: a line cut where two folds meet has one between its pieces."""
    corners = a.corners + b.corners
    return any(all(min((p - q).length for q in corners) < SAME for p in w.corners) for w in wedges)


def joints_of(ends: list[End], wedges: list[StripFace]) -> list[Joint]:
    joints = []
    for members in meetings(ends):
        if len(members) != 2:
            continue
        a, b = ends[members[0]], ends[members[1]]
        if a.face == b.face:
            continue                    # both ends of one piece shorter than MEET
        gap = max(min((p - q).length for q in b.corners) for p in a.corners)
        if gap > MISS and filled(a, b, wedges):
            gap = 0.0
        joints.append(Joint(a, b, turn_between(a, b), gap))
    return joints


def corners_of(joints: list[Joint], faces: list[LineFace]) -> list[Corner]:
    """Turning joints linked through short faces, summed into corners of CORNER_MIN or more."""
    turning = [j for j in joints if j.turn >= STEP_MIN]
    group = list(range(len(turning)))

    def root(i: int) -> int:
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i

    by_face: dict[int, list[int]] = defaultdict(list)
    for n, j in enumerate(turning):
        by_face[j.a.face].append(n)
        by_face[j.b.face].append(n)
    for face, members in by_face.items():
        if faces[face].length < SHORT and len(members) == 2:
            group[root(members[0])] = root(members[1])
    out: dict[int, list[Joint]] = defaultdict(list)
    for n, j in enumerate(turning):
        out[root(n)].append(j)
    corners = [Corner(faces[js[0].a.face].obj, js) for js in out.values()]
    return [c for c in corners if c.total() >= CORNER_MIN]


def surface_tree(scene: bpy.types.Scene, solids: list[bpy.types.Object]) -> BVHTree | None:
    """The solids as evaluated (modifiers applied), in world space."""
    depsgraph = shading_check.scene_depsgraph(scene)
    verts: list[Vector] = []
    polys: list[list[int]] = []
    for obj in solids:
        evaluated = obj.evaluated_get(depsgraph)
        me = evaluated.to_mesh()
        base = len(verts)
        verts += [obj.matrix_world @ v.co for v in me.vertices]
        polys += [[base + i for i in p.vertices] for p in me.polygons]
        evaluated.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys) if polys else None


def inside_out(decals: list[bpy.types.Object], tree: BVHTree) -> dict[str, list[Vector]]:
    """Decal faces with no surface behind them and a surface in front."""
    found: dict[str, list[Vector]] = {}
    for obj in decals:
        world, turn = obj.matrix_world, obj.matrix_world.to_3x3().inverted().transposed()
        for p in obj.data.polygons:
            n = turn @ p.normal
            if n.length < 1e-9:
                continue
            n.normalize()
            c = world @ p.center
            behind = tree.ray_cast(c + n * 1e-4, -n, FACING)[0]
            ahead = tree.ray_cast(c + n * 1e-4, n, FACING)[0]
            if behind is None and ahead is not None:
                found.setdefault(obj.name, []).append(c)
    return found


def check(scene: bpy.types.Scene, bands: dict[str, Band] = BANDS) -> Report:
    """Joints, corners and inside-out decal faces of the scene's rendered meshes."""
    meshes = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
    decals = [o for o in meshes if shading_check.is_decal_mesh(o)]
    report = Report(not_read=not_read(decals, bands))
    ends: list[End] = []
    for obj in decals:
        ends += line_ends(obj, bands, report.faces)
    report.joints = joints_of(ends, [w for obj in decals for w in strip_faces(obj, bands, 3)])
    report.corners = corners_of(report.joints, report.faces)
    tree = surface_tree(scene, [o for o in meshes if o not in decals])
    if tree is not None:
        report.inside_out = inside_out(decals, tree)
    return report


def parse_bands(text: str) -> dict[str, Band]:
    bands: dict[str, Band] = {}
    for part in text.split(";"):
        names, box = part.split("=")
        v0, v1 = (float(x) for x in box.split(","))
        for name in names.split(","):
            bands[name] = (v0, v1)
    return bands


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bands = parse_bands(argv[argv.index("--bands") + 1]) if "--bands" in argv else BANDS
    for scene in bpy.data.scenes:
        report = check(scene, bands)
        print("[%s]" % scene.name)
        print(report.text())


if __name__ == "__main__":
    main()
