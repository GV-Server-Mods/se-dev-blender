"""Find panel lines that stop where the surface carries on: at a bend, or in open plate.

    blender -b <file>.blend --python <skill>/scripts/bend_ends.py [-- --short 0.005] [--bands NAME=LOW,HIGH]

line_ends.py passes an end at any fold as "edge", so a line that stops where a bevel or a rounded corner begins counts
as good there. This walks on from each free end, over the part's own surface and round its bends, until it meets
something that can end a line: a wall standing up from the surface, a groove or gap, another material, a sharp rim (80
degrees within 2 cm), another line, or another decal (a hinge, a hatch). A line that stops more than --short metres
before that is a fault, printed with how far it still had to go, what would have ended it, and how far the surface
turned on the way. A line that ends at a rim and starts again past it passes here: line_ends.py reports that as CORNER.
"NOT READ" rows are line_ends.py's. Reads each exported collection with modifiers applied (every scene when there is
none) and changes nothing. Exits 1 on a fault or when it read no line at all.

Live or from a builder: bend_ends.check(scene, objects) returns a Report.
"""
import math
import os
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import line_ends  # noqa: E402
import shading_check  # noqa: E402
import triangulate  # noqa: E402

STEP, HOVER = 0.001, 0.003          # metres
WALL = math.radians(35)             # the surface rising more than this in front of a line ends it
RIM, RIM_RUN = 80.0, 0.020          # degrees turned within this many metres is a rim
GAP = 0.070                         # metres: a surface this close overhead means a groove, a gap or a part on top
REACH = 0.60                        # metres walked before giving up
SHORT = 0.005                       # metres a line may stop early
CLEAR = 0.012                       # metres walked before another line counts, so the line's own neighbours don't


@dataclass
class Skin:
    tree: BVHTree
    material: list[str]
    pieces: BVHTree                 # every decal that isn't a line


@dataclass
class End:
    why: str
    left: float                     # metres of surface the line still had before it
    turned: float                   # degrees the surface had turned by then


@dataclass
class Report:
    kinds: Counter[str] = field(default_factory=Counter)
    faults: list[str] = field(default_factory=list)
    not_read: list[str] = field(default_factory=list)

    def text(self) -> str:
        if not self.kinds:
            return "\n".join(["NOTHING CHECKED: no free line end found (--bands names other strips)"] + self.not_read)
        return "\n".join([", ".join(f"{kind} {n}" for kind, n in sorted(self.kinds.items()))] + sorted(self.faults) + self.not_read)


@dataclass
class Walker:
    """A place on the surface, its normal, the way on, and the bends met so far."""
    place: Vector
    normal: Vector
    ahead: Vector
    bends: list[tuple[float, float]]    # (metres walked, degrees)
    walked: float = -STEP
    turned: float = 0.0

    def rim_start(self) -> float | None:
        """Where the last RIM_RUN metres began to turn, when they turned enough to be a rim."""
        near = [(at, angle) for at, angle in self.bends if at > self.walked - RIM_RUN]
        if sum(angle for _, angle in near) < RIM - 0.5:
            return None
        return max(0.0, near[0][0])

    def end(self, why: str) -> End:
        return End(why, self.walked, self.turned)


def middle_of(corners: list[Vector]) -> Vector:
    return sum(corners, Vector()) / len(corners)


def skin(scene: bpy.types.Scene, objects: list[bpy.types.Object], lines: list[line_ends.LineFace]) -> Skin:
    graph = shading_check.scene_depsgraph(scene)
    on_line = {tuple(round(c, 5) for c in middle_of(f.corners)) for f in lines}
    verts, faces, material, pieces = [], [], [], []
    for ob in objects:
        shape = ob.evaluated_get(graph)
        mesh = shape.to_mesh()
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in mesh.vertices]
        for p in mesh.polygons:
            slot = mesh.materials[p.material_index] if p.material_index < len(mesh.materials) else None
            corners = [base + i for i in p.vertices]
            if not line_ends.is_decal(slot):
                faces.append(corners)
                material.append(slot.name if slot else "")
            elif tuple(round(c, 5) for c in middle_of([verts[i] for i in corners])) not in on_line:
                pieces.append(corners)
        shape.to_mesh_clear()
    return Skin(BVHTree.FromPolygons(verts, faces), material, BVHTree.FromPolygons(verts, pieces))


def next_place(s: Skin, w: Walker) -> tuple[Vector, Vector, int] | None:
    """The surface one step on: ahead, or down over an edge."""
    place, normal, index, _ = s.tree.ray_cast(w.place + w.ahead * STEP + w.normal * HOVER, -w.normal, HOVER * 2.2)
    if place is not None:
        return place, normal, index
    for deep in (0.0005, 0.0015, 0.004):
        place, normal, index, _ = s.tree.ray_cast(w.place + w.ahead * STEP * 6 - w.normal * deep, -w.ahead, STEP * 12)
        if place is not None and normal.dot(w.ahead) > 0:
            return place, normal, index
    return None


def overhead(s: Skin, w: Walker) -> float:
    """Which way a surface close overhead faces: above 0 away (a part on top), below 0 back at this one (a gap), 0 none."""
    place, normal, _, _ = s.tree.ray_cast(w.place + w.normal * 0.0005, w.normal, GAP)
    return normal.dot(w.normal) if place is not None else 0.0


def advance(s: Skin, w: Walker) -> tuple[End | None, int]:
    """Walk one step, round a bend where there is one. Returns what stopped it, and the face it stands on."""
    place, normal, _, _ = s.tree.ray_cast(w.place + w.normal * 0.0015, w.ahead, STEP * 1.5)
    if place is not None and normal.dot(w.ahead) < -math.sin(WALL):
        return w.end("wall"), -1
    on = next_place(s, w)
    if on is None:
        return w.end("rim"), -1
    place, normal, index = on
    angle = w.normal.angle(normal, 0.0)
    if angle > WALL and normal.dot(w.ahead) < 0:
        return w.end("wall"), -1
    if angle > 1e-4:
        w.ahead = Matrix.Rotation(angle, 3, w.normal.cross(normal).normalized()) @ w.ahead
        w.bends.append((w.walked, math.degrees(angle)))
        w.turned += math.degrees(angle)
    w.ahead = (w.ahead - normal * w.ahead.dot(normal)).normalized()
    w.place, w.normal = place, normal
    w.walked += STEP
    return None, index


def walk(s: Skin, lines: line_ends.Lines, own: int, middle: Vector, ahead: Vector) -> End:
    """From a line's end, over the surface, to the first thing that can end a line."""
    up = lines.faces[own].normal
    place, normal, index, _ = s.tree.ray_cast(middle + up * 0.002 - ahead * STEP, -up, CLEAR)
    if place is None:
        return End("off the part", 0.0, 0.0)
    _, behind, before, _ = s.tree.find_nearest(place - ahead * CLEAR + up * 0.004)
    start = s.material[before]
    flat = (ahead - normal * ahead.dot(normal)).normalized()
    w = Walker(place, normal, flat, [(0.0, math.degrees(behind.angle(normal, 0.0)))])
    if s.material[index] != start:
        return End("material", 0.0, 0.0)
    if overhead(s, w) > 0:
        return End("under a part", 0.0, 0.0)
    while w.walked < REACH:
        stopped, index = advance(s, w)
        if stopped:
            return stopped
        rim = w.rim_start()
        if rim is not None:
            return End("rim", rim, w.turned)
        if s.material[index] != start:
            return w.end("material")
        if overhead(s, w) < 0:
            return w.end("gap")
        if s.pieces.ray_cast(w.place + w.normal * 0.004, -w.normal, 0.005)[0] is not None:
            return w.end("decal")
        if w.walked > CLEAR and any(lines.owner[i][0] != own for i in lines.edges.near(w.place + w.normal * 0.0015, 0.004)):
            return w.end("line")
    return w.end("nothing")


def check(scene: bpy.types.Scene, objects: Iterable[bpy.types.Object], bands: dict[str, line_ends.Band] = line_ends.BANDS,
          short: float = SHORT) -> Report:
    """Every free line end among these objects. Leave LODs and build stages out, as for line_ends.check()."""
    scene.view_layers[0].update()
    meshes = [o for o in objects if o.type == "MESH" and not o.hide_render]
    report = Report(not_read=line_ends.not_read(meshes, bands))
    faces = [f for o in meshes for f in line_ends.line_faces(o, bands)]
    if not faces:
        return report
    lines, s = line_ends.Lines(faces), skin(scene, meshes, faces)
    for n, k in lines.ends():
        if lines.meeting(n, k)[0] < line_ends.TOUCH:
            continue
        face = faces[n]
        a, b = face.corners[k], face.corners[(k + 1) % len(face.corners)]
        middle = (a + b) / 2
        ahead = (b - a).cross(face.normal).normalized()
        if ahead.dot(middle - middle_of(face.corners)) < 0:
            ahead = -ahead
        end = walk(s, lines, n, middle, ahead)
        good = end.left <= short
        report.kinds["ends at " + end.why if good else "SHORT"] += 1
        if not good:
            report.faults.append(f"  SHORT {face.obj}: {end.left * 1000:.0f} mm before {end.why}, the surface turning {end.turned:.0f} "
                                 f"degrees on the way, at ({middle.x:.3f}, {middle.y:.3f}, {middle.z:.3f})")
    return report


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    short = float(argv[argv.index("--short") + 1]) if "--short" in argv else SHORT
    bands = line_ends.parse_bands(argv[argv.index("--bands") + 1]) if "--bands" in argv else line_ends.BANDS
    groups = [(c.name, c.seut.scene, c.all_objects) for c in triangulate.exported_collections()]
    ends = faults = 0
    for name, scene, objects in groups or [(s.name, s, s.objects) for s in bpy.data.scenes]:
        report = check(scene, objects, bands, short)
        print(f"[{name}]\n{report.text()}")
        ends += sum(report.kinds.values())
        faults += len(report.faults)
    if faults or not ends:
        sys.exit(1)


if __name__ == "__main__":
    main()
