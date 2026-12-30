"""Faces the exported .mwm files lack: each SEUT scene's Main and LOD1..3 against <scene name>[_LODn].mwm.

    blender -b <file>.blend --python mwm_vs_blend.py -- <export folder> [Main tolerance m, 0.004] [LOD tolerance m, 0.004] [--flush]

A face is flagged when a triangle centre of it lies farther than the tolerance from every .mwm triangle. Run on its
own, it first builds the export mesh in memory (export_prep.prepare(): triangles, degenerate faces, decal snap), so
it compares what export_scenes.py exported (give --flush if that run had it), then reverts the file. export_scenes.py calls compare() after every
export. Run it first whenever something looks wrong in game: the .blend can look right while the export lost faces.
Main scenes and subparts are read in their own axes (compare()). Read in subpart axes, a turret base's LODs had
shown 195 faces about 1 cm off and another base's keypad 199 faces 3 cm off, all present; in the right axes both
turrets read complete at 4 mm, every LOD included [HARD, 2026-12-03]. A face past the tolerance is measured again in
double precision: BVHTree.find_nearest works in single, and read a 5.85 m x 1.3 cm sliver up to 20 mm away though the
.mwm holds it [HARD, run].
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mwm_mesh import read  # noqa: E402


def exact_distance(p, tris):
    """Metres from point p to the nearest of tris (n, 3, 3), in double precision: find_nearest() works in single and
    reads centimetres off on a triangle metres long and millimetres wide, by which corner comes first."""
    a, n = tris[:, 0], np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nn = np.maximum((n * n).sum(1), 1e-300)
    foot = p - n * (((p - a) * n).sum(1) / nn)[:, None]
    inside, best = np.ones(len(tris), bool), np.full(len(tris), np.inf)
    for i in range(3):
        x, d = tris[:, i], tris[:, (i + 1) % 3] - tris[:, i]
        inside &= (np.cross(d, foot - x) * n).sum(1) >= 0
        t = np.clip(((p - x) * d).sum(1) / np.maximum((d * d).sum(1), 1e-300), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - x - d * t[:, None], axis=1))
    flat = inside & (nn > 1e-300)
    best[flat] = np.minimum(best, np.linalg.norm(p - foot, axis=1))[flat]
    return best.min()


def compare(folder, tol=0.004, tol_lod=0.004, scenes=None, log=print):
    """-> faces missing in all; prints the 12 largest per file and a count per file."""
    grand = 0
    for sc in scenes or bpy.data.scenes:
        cols = {c.name.split(" (")[0]: c for c in sc.collection.children_recursive}
        if "Main" not in cols:
            continue
        sc.view_layers[0].update()
        for key, suf in (("Main", ""), ("LOD1", "_LOD1"), ("LOD2", "_LOD2"), ("LOD3", "_LOD3")):
            f = os.path.join(folder, sc.name + suf + ".mwm")
            if key not in cols or not os.path.exists(f):
                continue
            try:
                pos, parts = read(f)
            except KeyError:
                log("NOVERTS " + f)
                continue
            # SEUT exports main and item scenes with axis_forward 'Z', subparts with '-Z' (mwm_dummies.py, TO_BLENDER): with
            # one conversion for both, a main scene's asymmetric parts read as missing [HARD, 2026-12-02: a turret
            # base's keypad, 199 faces, 2.3 to 3 cm from the mirrored slab face]
            conv = (lambda x, y, z: (-x, z, y)) if sc.seut.sceneType in ("mainScene", "item") else (lambda x, y, z: (x, -z, y))
            points, corners = [conv(x, y, z) for x, y, z in pos], [t for _, _, ts in parts for t in ts]
            bvh = BVHTree.FromPolygons([Vector(q) for q in points], corners)
            tris = np.array(points, np.float64)[np.array(corners, np.int64)]
            n, t_ = 0, tol if key == "Main" else tol_lod
            for o in sorted((o for o in cols[key].all_objects if o.type == "MESH"), key=lambda o: o.name):
                me, M = o.data, o.matrix_world
                me.calc_loop_triangles()
                miss = {}
                for t in me.loop_triangles:
                    centre = M @ Vector(t.center)
                    hit = bvh.find_nearest(centre)
                    if (hit[0] is None or hit[3] > t_) and exact_distance(np.array(centre, np.float64), tris) > t_:
                        miss[t.polygon_index] = miss.get(t.polygon_index, 0.0) + t.area
                for i, a in sorted(miss.items(), key=lambda kv: -kv[1]):
                    p = me.polygons[i]
                    n += 1
                    if n <= 12:
                        log("MISS %s%s %-30s n%-3d lost %6.1f cm2 centre %s" % (
                            sc.name, suf, o.name, p.loop_total, a * 1e4, tuple(round(x, 3) for x in M @ p.center)))
            log("SCENE %s%s missing faces %d" % (sc.name, suf, n))
            grand += n
    log("GRAND %d" % grand)
    return grand


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    sys.modules.pop("export_prep", None)
    import export_prep  # noqa: E402
    export_prep.prepare(log=lambda s: None, flush="--flush" in argv)
    argv = [a for a in argv if a != "--flush"]
    try:
        compare(argv[0], *(float(a) for a in argv[1:3]))
    finally:
        bpy.ops.wm.revert_mainfile()        # prepare() changed the meshes in memory
