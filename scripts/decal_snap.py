"""Snap a model's decals onto the grid the game stores vertex positions on, so none round into their surface.

SE stores each vertex as half floats times floor(max |x|, |y|, |z|) (`VRage.Import.PositionPacker`; the mwm
"Vertices" tag is HalfVector4), so a vertex lands on a grid of about 1 mm per whole metre of its largest coordinate,
along that axis: 3.9 mm at 4 m, 5.9 mm at 6 m. Model decals write no depth and draw only where they test in front of
the surface, with a small pull toward the camera (references/decals.md, "Flush or a storage step off"), so a decal
1.5 mm up can round behind it and vanish, or break into wedges.

snap(collection) moves every decal vertex to the nearest stored grid point at least GMIN in front of every rounded
surface under it, so the game's rounding leaves it where it was checked, then restores the shading normals the
decal was built with. A vertex where decal faces fold (a weld bead or a seam over an edge) that still leaves a
triangle broken also looks for a surface along each of its faces' normals, not just their average: on a convex
edge those rays find different faces. Run it as the last step of a scripted build, in the pose that is exported,
on the exported coordinates (a subpart's own origin, not the block's, when the part is a subpart scene). It returns,
per object: triangles broken by rounding before, after, triangles already under KEEP in the design itself, and how
far under KEEP the deepest of those lies, in metres (reported, not chased unless `lift=True`; a lifted fault counts in before and after too). It moves every decal in
the collection, sound ones too, so to seat one decal by hand put the other objects' vertices back afterwards.

GMIN in front means a whole grid step in front: 5.9 mm on a side 6 m out, where lines look like they float.
snap(collection, flush=True) then lays the decals of faces looking sideways on the stored metal itself, as Keen's
large platforms have most of theirs; a spot that would sink there keeps its snapped place.

Load it as a text block (`bpy.data.texts[...].as_module()`) or with `exec`. It stops with an error when SEUT is
not loaded or a material's library is missing: every technique would read empty, and the snap would find no decals and
report nothing.
"""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DEC = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT"}
GMIN, RAISE, UP, KEEP = 0.0006, 0.0005, 0.0025, 0.0003
SIDEWAYS = 0.1      # flush: a face whose normal's z is under this looks sideways
SINK = 0.0003       # flush: how far a laid face may dip; the game's decal depth bias hides that from 0.15 m on
NOISE = 0.00003     # flush: float noise of a point on its stored plane, in metres
LOW = 1.5           # flush: a point's height off the metal counts this much more than its distance from the built place
BARY = ((.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))


def pack(v):
    """Where the game puts these points (PositionPacker.PackPosition, then unpack)."""
    v = np.asarray(v, np.float32)
    s = np.maximum(np.minimum(np.floor(np.abs(v).max(-1, keepdims=True)), 2048), 1).astype(np.float32)
    return (v * (np.float32(1) / s)).astype(np.float16).astype(np.float32) * s


def grid(w, k):
    """Points the game stores exactly, within k half-float steps of w on each axis."""
    s = np.float32(max(min(np.floor(np.abs(w).max()), 2048), 1))
    axes = []
    for x in (np.asarray(w, np.float32) * (np.float32(1) / s)).astype(np.float16):
        lo = hi = x; vals = [x]
        for _ in range(k):
            lo = np.nextafter(lo, np.float16(-np.inf)); hi = np.nextafter(hi, np.float16(np.inf)); vals += [lo, hi]
        axes.append(np.array(vals, np.float32) * s)
    c = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3); m = np.abs(c).max(1)
    # A point right on a whole metre can round to the next scale on export (6.0 came out 5.9999999): skip those.
    return c[(pack(c) == c).all(1) & (m - np.floor(m) > 1e-4)]


def tech(m):
    if not m:
        return ""
    if not hasattr(m, "seut"):
        raise RuntimeError("SEUT is not loaded (was Blender started with --factory-startup?): no technique to read")
    if getattr(m, "is_missing", False):
        raise RuntimeError("material %r is missing from its library: its technique reads empty" % m.name)
    return m.seut.technique


def surfaces(col):
    """Every opaque face as exported (modifiers applied), as BVHs before and after the game's rounding; and the
    decal objects (objects with modifiers are skipped: their exported vertices are not the mesh's)."""
    pts, tris, dec, b = [], [], [], 0; dg = bpy.context.evaluated_depsgraph_get()
    for o in sorted((o for o in col.all_objects if o.type == "MESH"), key=lambda o: o.name):
        ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); k = [tech(m) for m in me.materials]
        kind = lambda i, k=k: k[i] if i < len(k) else ""
        W = np.array([o.matrix_world @ v.co for v in me.vertices], np.float32).reshape(-1, 3)
        op = [tuple(t.vertices) for t in me.loop_triangles if kind(t.material_index) not in DEC | {"GLASS"}]
        if op:
            pts.append(W); tris += [tuple(b + i for i in t) for t in op]; b += len(W)
        if any(kind(p.material_index) in DEC for p in me.polygons) and not o.modifiers:
            dec.append((o, kind))
        ev.to_mesh_clear()
    P = np.concatenate(pts)
    return (BVHTree.FromPolygons([Vector(p) for p in pack(P)], tris),
            BVHTree.FromPolygons([Vector(p) for p in P], tris), dec)


def base(bvh, w, n):
    """The surface under w: hit point and normal, or None (nothing within reach, or not facing n)."""
    h = bvh.ray_cast(Vector(w) + n * UP, -n, UP + 0.01)
    if h[0] is None or h[3] < 1e-5:
        return None
    nh = h[1] if h[1].dot(n) > 0 else -h[1]
    return (np.array(h[0], np.float32), np.array(nh, np.float32)) if nh.dot(n) > 0.7 else None


def gaps(bvh, o, kind, rounded=True):
    """Lowest gap over each decal triangle (7 samples), by triangle index."""
    me = o.data; me.calc_loop_triangles(); M = o.matrix_world; N = M.inverted_safe().transposed().to_3x3()
    W = np.array([M @ v.co for v in me.vertices], np.float32).reshape(-1, 3); W = pack(W) if rounded else W
    out = {}
    for t in me.loop_triangles:
        if kind(t.material_index) not in DEC:
            continue
        n = (N @ t.normal).normalized(); lo = None
        for b in BARY:
            p = b[0] * W[t.vertices[0]] + b[1] * W[t.vertices[1]] + b[2] * W[t.vertices[2]]
            h = bvh.ray_cast(Vector(p) + n * UP, -n, UP + 0.01)
            if h[0] is not None and abs(h[1].dot(n)) > 0.7:
                lo = h[3] - UP if lo is None else min(lo, h[3] - UP)
        out[t.index] = (tuple(t.vertices), lo)
    return out


def lay_flush(rb, o, kind, W0, groups):
    """Move snap()'s sideways decal vertices onto the stored metal; returns the vertices laid."""
    me = o.data; Mi = o.matrix_world.inverted_safe(); snapped = {}
    for key, (_, idx, _, _, _, looks) in groups.items():
        under = [h for h in (base(rb, p, n) for n, p in looks) if h is not None]
        if not under or all(abs(n.z) >= SIDEWAYS for n, _ in looks):
            continue
        w = W0[min(idx)]; C = grid(w, 3); up = np.array([(C - H) @ nh for H, nh in under]); ok = (up >= -NOISE).all(0)
        if ok.any():
            c = Mi @ Vector(C[ok][np.argmin(np.linalg.norm(C[ok] - w, axis=1) + LOW * up[:, ok].mean(0))])
            snapped[key] = [(i, me.vertices[i].co.copy()) for i in idx]
            for i in idx:
                me.vertices[i].co = c
    while True:
        me.update()
        sunk = {i for v, g in gaps(rb, o, kind).values() if g is not None and g < -SINK for i in v}
        back = [key for key, old in snapped.items() if any(i in sunk for i, _ in old)]
        if not back:
            return {i for old in snapped.values() for i, _ in old}
        for i, co in (pair for key in back for pair in snapped.pop(key)):
            me.vertices[i].co = co


def snap(col, passes=4, lift=False, flush=False):
    """Snap every decal in col; returns {object: (broken by rounding before, after, design faults, deepest)}. With lift=True
    the design faults are chased too: they stand off further until rounding leaves them clear. With flush=True the
    decals of sideways faces end on the metal."""
    rb, tb, dec = surfaces(col); report = {}
    for o, kind in dec:
        me = o.data; M = o.matrix_world; Mi = M.inverted_safe(); N = Mi.transposed().to_3x3()
        W0 = np.array([M @ v.co for v in me.vertices], np.float32).reshape(-1, 3)
        cn = [tuple(c.vector) for c in me.corner_normals]   # shading as built, restored after the move
        design = {i: KEEP - g for i, (v, g) in gaps(tb, o, kind, False).items() if g is not None and g < KEEP}
        skip = set() if lift else design
        was = sum(1 for i, (v, g) in gaps(rb, o, kind).items() if g is not None and g < KEEP and i not in skip)
        groups = {}
        for p in me.polygons:
            if kind(p.material_index) in DEC:
                n = (N @ p.normal).normalized(); mid = W0[list(p.vertices)].mean(0)
                for i in p.vertices:
                    g = groups.setdefault(tuple(np.round(W0[i] * 1e5).astype(np.int64)), [Vector(), set(), GMIN, [], False, []])
                    g[0] += n; g[1].add(i); g[5].append((n, W0[i] + (mid - W0[i]) * 0.02))   # just inside: a corner's ray can miss
                    if all(n.dot(m) < 0.98 for m in g[3]):
                        g[3].append(n)
        todo, left, moved = list(groups), [], False
        for _ in range(passes):
            for key in todo:
                n, idx, need, fn, fold, _ = groups[key]; w = W0[min(idx)]; c = pack(w[None])[0]
                hits = [h for h in (base(rb, w, m) for m in [n.normalized()] + (fn if fold else [])) if h is not None]
                if hits:
                    # Clear every surface found; where no nearby grid point can, clear the one under the average.
                    for want in (hits, hits[:1]):
                        for k in (1, 2, 3):
                            C = grid(w, k); ok = np.logical_and.reduce([(C - H) @ nh >= need for H, nh in want])
                            if ok.any():
                                c = C[ok][np.argmin(np.linalg.norm(C[ok] - w, axis=1))]
                                break
                        if ok.any():
                            break
                for i in idx:
                    v = Mi @ Vector(c); moved |= (v - me.vertices[i].co).length > 0; me.vertices[i].co = v
            me.update()
            left = [v for i, (v, g) in gaps(rb, o, kind).items() if g is not None and g < KEEP and i not in skip]
            if not left:
                break
            bad = {i for v in left for i in v}
            todo = [key for key, g in groups.items() if g[1] & bad]
            for key in todo:
                # A fold still broken tries its faces' own normals first; anything else stands further off.
                g = groups[key]
                if len(g[3]) > 1 and not g[4]:
                    g[4] = True
                else:
                    g[2] += RAISE
        if flush and (laid := lay_flush(rb, o, kind, W0, groups)):
            moved = True
            left = [v for i, (v, g) in gaps(rb, o, kind).items()
                    if g is not None and i not in skip and g < (-SINK if laid.intersection(v) else KEEP)]
        # The move tilts small faces by up to ~10 degrees; keep every corner's built normal so nothing shades in facets.
        # Only after a real move: re-setting unchanged custom normals drifts them a little on every rebuild.
        if moved:
            for p in me.polygons:
                p.use_smooth = True
            me.normals_split_custom_set(cn)
        report[o.name] = (was, len(left), len(design), max(design.values(), default=0.0))
    return report
