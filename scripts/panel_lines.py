"""Lay a whole network of panel lines on a part in one call: corners chamfered, ends mitred into the lines they meet,
nothing overlapping, the pieces draped over folds and bevels 1.5 mm off the surface.

    ns = {"__name__": "panel_lines"}; exec(open(r"<skill>/scripts/panel_lines.py").read(), ns)
    top = ns["Board"](middle=(0, 0, 1.25), right=(1, 0, 0), up=(0, 1, 0))
    hatch = ns["Outline"]([(-0.4, -0.3), (0.4, -0.3), (0.4, 0.3), (-0.4, 0.3)], closed=True)
    ns["lay"](bpy.data.objects["Hull"], top, [hatch, ns["Outline"]([(0.4, 0.0), (3.0, 0.0)])], ns["Style"]("Atlas4_Colorable"))

A board is a flat drawing sheet over the part, in the part's own space; lines are drawn on it in metres and dropped on
to the faces that look back at it. Draw one board's lines in ONE call: only lines laid together are joined.

- An end within Style.reach of another line runs into it: the end becomes a point on that line's middle and the line
  loses the same wedge. Draw stems roughly to the line; the exact place is worked out.
- An end meant to leave the part is drawn past the rim. The part's own edge cuts it, over a bevel too.
- A piece hidden all along under something standing on the part is left out; one that is hidden in part is laid whole.
- Two open lines ending on each other are one Outline. Two lines that cross are not cut: draw one of them as two stems.
- A corner turning more than Style.sharpest gets one chamfer. For Keen's stepped corners, draw the steps.
- Style holds Atlas4 #3, whose groove is the same both ways round. A lopsided strip (Decals_Atlas_A_01 #51, #58) also
  needs scripts/seam_grooves.py afterwards.

The part is read with its modifiers applied, so lines sit on the bevelled shape: lay them after the hull is final, and
again when it changes. Check with scripts/line_ends.py and scripts/decal_overlaps.py.
"""
import math
from collections.abc import Sequence
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

Point2 = tuple[float, float]
Point3 = tuple[float, float, float]
Polygon = list[Vector]
UVLayer = bmesh.types.BMLayerItem

LIFT = 0.0015                       # metres off the surface
CROSS_MIN = math.radians(25)        # a flatter meeting would leave a sliver
FACING = 0.35                       # a face looks back at the board when its normal is this much along the board's
TINY = 1e-8                         # square metres
SLIVER = 0.0015                     # metres: a strip this narrow, where a piece just crosses a crease, is dropped at the piece's outline
HAIR = 0.0001                       # metres: narrower than this it goes from inside a piece too


@dataclass
class Style:
    material: str
    width: float = 0.016            # Keen's line on newer large blocks
    v_box: Point2 = (0.4834, 0.5166)
    u_per_m: float = 0.5
    chamfer: float = 0.030
    reach: float = 0.030
    sharpest: float = math.radians(46)
    grid: float = 0.0005            # metres: closer corners are welded; use the game's rounding step (up to 0.002) on parts far from the origin


@dataclass
class Outline:
    points: Sequence[Point2]
    closed: bool = False


class Board:
    """A flat drawing sheet over a part, facing right x up."""

    def __init__(self, middle: Point3, right: Point3, up: Point3) -> None:
        self.middle, self.right, self.up = Vector(middle), Vector(right).normalized(), Vector(up).normalized()
        if abs(self.right.dot(self.up)) > 1e-4:
            raise ValueError("the board's right and up are not square to each other")
        self.normal = self.right.cross(self.up)

    def at(self, point: Vector) -> Vector:
        return self.middle + self.right * point.x + self.up * point.y

    def flat(self, place: Vector) -> Vector:
        return Vector(((place - self.middle).dot(self.right), (place - self.middle).dot(self.up)))


# --- the network, flat on the board ---------------------------------------------------------------------------------

@dataclass
class Line:
    points: Polygon
    closed: bool

    def runs(self) -> list[tuple[Vector, Vector]]:
        ahead = self.points[1:] + (self.points[:1] if self.closed else [])
        return list(zip(self.points, ahead))


@dataclass
class Strip:
    """One straight run: where its texture starts, and the convex pieces left of it."""
    start: Vector
    ahead: Vector
    travelled: float
    style: Style
    pieces: list[Polygon] = field(default_factory=list)

    @property
    def left(self) -> Vector:
        return Vector((-self.ahead.y, self.ahead.x))

    def uv(self, place: Vector) -> Point2:
        off, (low, high) = place - self.start, self.style.v_box
        return ((self.travelled + off.dot(self.ahead)) * self.style.u_per_m,
                (low + high) / 2 + off.dot(self.left) / self.style.width * (high - low))


@dataclass
class Meeting:
    """Where the end of one line runs into another: the tip on the other's middle, and which run it is."""
    tip: Vector
    line: int
    run: int


def weave(outlines: Sequence[Outline], style: Style) -> list[Strip]:
    """Every line's straight runs, cut so that all their pieces lie side by side."""
    lines = [Line(_chamfered([Vector(p) for p in o.points], o.closed, style), o.closed) for o in outlines]
    meetings: dict[tuple[int, int], Meeting] = {}
    for i, line in enumerate(lines):
        for end in () if line.closed else (0, -1):
            meeting = _meeting(lines, i, end, style.reach)
            if meeting:
                meetings[i, end] = meeting
    for (i, end), meeting in meetings.items():
        lines[i].points[end] = meeting.tip
    strips = [_strips(line, style) for line in lines]
    for (i, end), meeting in meetings.items():
        _mitre_in(strips[i][end], end, strips[meeting.line][meeting.run], meeting.tip)
    return [strip for row in strips for strip in row]


def _chamfered(points: Polygon, closed: bool, style: Style) -> Polygon:
    out: Polygon = []
    for i, corner in enumerate(points):
        if not closed and i in (0, len(points) - 1):
            out.append(corner)
            continue
        back, ahead = points[i - 1] - corner, points[(i + 1) % len(points)] - corner
        if math.pi - back.angle(ahead) <= style.sharpest:
            out.append(corner)
            continue
        out += [corner + way.normalized() * min(style.chamfer, 0.4 * way.length) for way in (back, ahead)]
    return out


def _meeting(lines: Sequence[Line], index: int, end: int, reach: float) -> Meeting | None:
    """The nearest run of any line that this end stops at, just short of, or just past."""
    place, inner = lines[index].points[end], lines[index].points[1 if end == 0 else -2]
    ahead = (place - inner).normalized()
    best: tuple[float, Meeting] | None = None
    for j, line in enumerate(lines):
        for k, (a, b) in enumerate(line.runs()):
            if j == index and place in (a, b):
                continue
            along = (b - a).normalized()
            across = ahead.cross(along)
            if abs(across) < math.sin(CROSS_MIN):
                continue
            tip = place + ahead * ((a - place).cross(along) / across)
            inside = -1e-3 <= (tip - a).dot(along) <= (b - a).length + 1e-3
            away = (tip - place).length
            if inside and away <= reach and (best is None or away < best[0]):
                best = (away, Meeting(tip, j, k))
    return best[1] if best else None


def _strips(line: Line, style: Style) -> list[Strip]:
    """Straight runs, mitred where one runs on into the next."""
    runs = line.runs()
    ways = [(b - a).normalized() for a, b in runs]
    half = style.width / 2
    strips, travelled = [], 0.0
    for i, (a, b) in enumerate(runs):
        strip = Strip(a, ways[i], travelled, style)
        before = ways[i - 1] if line.closed or i else ways[i]
        after = ways[(i + 1) % len(runs)] if line.closed or i < len(runs) - 1 else ways[i]
        side = strip.left * half
        start, stop = (ways[i] * _slide(p, q) * half for p, q in ((before, ways[i]), (ways[i], after)))
        strip.pieces.append([a - side - start, b - side + stop, b + side - stop, a + side + start])
        strips.append(strip)
        travelled += (b - a).length
    return strips


def _slide(before: Vector, after: Vector) -> float:
    """How far a run's side slides along it to meet the next run's, per half width."""
    return before.cross(after) / (1.0 + before.dot(after))


def _mitre_in(stem: Strip, end: int, cross: Strip, tip: Vector) -> None:
    """Point the stem's end at the tip, and take the same wedge out of the line it runs into."""
    half = stem.style.width / 2
    out = stem.ahead if end else -stem.ahead                              # off the stem's end
    near = cross.left if out.dot(cross.left) < 0 else -cross.left         # towards the stem
    corners = []
    for side in (-1, 1):
        edge = tip + stem.left * side * half
        corners.append(edge + out * ((half - (edge - tip).dot(near)) / out.dot(near)))
    middle = (corners[0] + corners[1]) / 2
    walls = [_facing(corner, tip, middle) for corner in corners]          # each wedge side, facing into the wedge
    for corner, inward in zip(corners, walls):
        stem.pieces = [q for q in (_clip(p, corner, inward) for p in stem.pieces) if q]
    split = []
    for piece in cross.pieces:
        if not _clip(_clip(_clip(piece, tip, walls[0]), tip, walls[1]), tip, near):
            split.append(piece)
            continue
        split += [_clip(_clip(piece, tip, stem.left * side), tip, -wall) for side, wall in zip((-1, 1), walls)]
    cross.pieces = [p for p in split if p]


def _facing(a: Vector, b: Vector, towards: Vector) -> Vector:
    """The normal of the line through a and b that points towards a place."""
    along = (b - a).normalized()
    normal = Vector((-along.y, along.x))
    return normal if normal.dot(towards - a) > 0 else -normal


def _clip(polygon: Polygon, place: Vector, inward: Vector) -> Polygon:
    """The part of a convex polygon on the inward side of a line; empty when only a sliver is left."""
    out: Polygon = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        high, low = (a - place).dot(inward), (b - place).dot(inward)
        if high >= -1e-7:
            out.append(a)
        if (high > 1e-7) != (low > 1e-7) and abs(high) > 1e-7 and abs(low) > 1e-7:
            out.append(a.lerp(b, high / (high - low)))
    return out if len(out) > 2 and _area(out) > TINY else []


def _area(polygon: Polygon) -> float:
    return abs(sum(a.cross(b) for a, b in zip(polygon, polygon[1:] + polygon[:1]))) / 2


# --- on to the part -------------------------------------------------------------------------------------------------

class Drape:
    """Cuts each piece out of a copy of the part's skin and lifts it off, so it bends where the part does."""

    def __init__(self, target: bpy.types.Object, board: Board) -> None:
        self.board = board
        self.skin = bmesh.new()
        self.skin.from_object(target, bpy.context.evaluated_depsgraph_get())
        self.tree = BVHTree.FromBMesh(self.skin)
        turned_away = [f for f in self.skin.faces if f.normal.dot(board.normal) < FACING]
        bmesh.ops.delete(self.skin, geom=turned_away, context='FACES')

    def _open(self, face: bmesh.types.BMFace) -> bool:
        """Whether the board sees any of the face: its middle, or a spot just inside one of its corners."""
        middle = face.calc_center_median()
        spots = [middle] + [v.co.lerp(middle, 0.1) for v in face.verts]
        return any(self.tree.ray_cast(s + self.board.normal * LIFT, self.board.normal)[0] is None for s in spots)

    def add(self, out: bmesh.types.BMesh, layer: UVLayer, piece: Polygon, strip: Strip) -> int:
        """Lay one convex piece; returns how many faces it took."""
        bm = self._cut(piece)
        bm.normal_update()
        faces = _without_slivers({f for f in bm.faces if self._open(f)})
        copies = {}
        for vert in {v for f in faces for v in f.verts}:
            copies[vert] = out.verts.new(vert.co + vert.normal * vert.calc_shell_factor() * LIFT)
        for face in (f for f in bm.faces if f in faces):
            made = out.faces.new([copies[v] for v in face.verts])
            for loop, vert in zip(made.loops, face.verts):
                loop[layer].uv = strip.uv(self.board.flat(vert.co))
        bm.free()
        return len(faces)

    def _cut(self, piece: Polygon) -> bmesh.types.BMesh:
        bm = self.skin.copy()
        if _signed(piece) < 0:
            piece = piece[::-1]
        for a, b in zip(piece, piece[1:] + piece[:1]):
            place, outward = self.board.at(a), (self.board.at(b) - self.board.at(a)).cross(self.board.normal)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=place,
                                   plane_no=outward, clear_outer=True)
        return bm

    def free(self) -> None:
        self.skin.free()


def _signed(polygon: Polygon) -> float:
    return sum(a.cross(b) for a, b in zip(polygon, polygon[1:] + polygon[:1]))


def _without_slivers(faces: set[bmesh.types.BMFace]) -> set[bmesh.types.BMFace]:
    """The faces without slivers along the piece's own outline; one between two others stays, or the piece would split."""
    while True:
        loose = {f for f in faces if _narrow(f) < HAIR or _narrow(f) < SLIVER and _on_outline(f, faces)}
        if not loose:
            return faces
        faces = faces - loose


def _narrow(face: bmesh.types.BMFace) -> float:
    return face.calc_area() / max(e.calc_length() for e in face.edges)


def _on_outline(face: bmesh.types.BMFace, faces: set[bmesh.types.BMFace]) -> bool:
    """Whether one of the face's long sides has no other face of the piece beyond it."""
    longest = max(e.calc_length() for e in face.edges)
    return any(e.calc_length() > longest / 2 and not any(f in faces for f in e.link_faces if f is not face) for e in face.edges)


def lay(target: bpy.types.Object, board: Board, outlines: Sequence[Outline], style: Style,
        name: str | None = None) -> bpy.types.Object:
    """The lines as one new decal object, a child of the target in the target's collections."""
    material = next((m for m in bpy.data.materials if m.name == style.material), None)
    if material is None:
        raise ValueError(f"link the vanilla material {style.material} first")
    out = bmesh.new()
    layer = out.loops.layers.uv.new("UVMap")
    drape = Drape(target, board)
    missed = 0
    for strip in weave(outlines, style):
        missed += sum(not drape.add(out, layer, piece, strip) for piece in strip.pieces)
    drape.free()
    bmesh.ops.remove_doubles(out, verts=out.verts[:], dist=style.grid)
    bmesh.ops.dissolve_degenerate(out, dist=HAIR, edges=out.edges[:])
    mesh = bpy.data.meshes.new(name or f"{target.name}_Lines")
    out.to_mesh(mesh)
    out.free()
    mesh.materials.append(material)
    ob = bpy.data.objects.new(mesh.name, mesh)
    for collection in target.users_collection:
        collection.objects.link(ob)
    ob.parent = target
    print(f"PANEL_LINES {ob.name}: {len(outlines)} lines, {len(mesh.polygons)} faces, {missed} pieces off the part")
    return ob
