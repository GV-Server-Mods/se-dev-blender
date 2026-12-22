"""Score every LOD switch at the size the game draws it: the share of a model's pixels that change.

    blender -b <file>.blend --python lod_switch.py -- [scene ...] [--tile 256]

For each SEUT scene with a Main collection (or the scenes named) and each filled LODn collection, it renders LOD(n-1)
and LODn (Main for LOD1), and the same along each build stage's chain (BSk, then BSk_LOD1..3), from 8 azimuths x
2 elevations (12 and 40 degrees) at LODn's switch distance (the collection's LOD distance) and prints one SWITCH line:
mean and worst share of changed pixels, and the model's pixels per view. Scale: 1080p and the game's 70-degree
vertical field of view, 771 / d px per metre (block-scenes.md, LODs). Pixels count as changed past 0.12 in any
channel, model pixels past 0.02 from the background. It never saves the .blend.

Workbench's object outline and cavity are off while it renders [HARD, 2026-12-02]: both follow object boundaries, so
a Main of many objects against a LOD of one mesh scored a turret base's switch at 9.6% with no visible change (0.0%
with both off); the game draws neither. The tiles' 2 px separator lines are left out of the count.
"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = {"__name__": "views"}
exec(open(os.path.join(HERE, "views.py"), encoding="utf-8").read(), VIEWS)
DIRS = [(math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)),
         math.sin(math.radians(e))) for e in (12, 40) for a in range(0, 360, 45)]


def col(sc, key):
    return next((c for c in sc.collection.children_recursive if c.name.startswith(key + " (")), None)


def load(path):
    im = bpy.data.images.load(path, check_existing=False)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[:, :, :3]
    bpy.data.images.remove(im)
    return a


def score(a, b, tile, edge=3):
    bg, shares, model = a[0, 0], [], 0
    for r in range(4):
        for q in range(4):
            ta = a[r * tile + edge:(r + 1) * tile - edge, q * tile + edge:(q + 1) * tile - edge]
            tb = b[r * tile + edge:(r + 1) * tile - edge, q * tile + edge:(q + 1) * tile - edge]
            m = (np.abs(ta - bg).max(2) > 0.02) | (np.abs(tb - bg).max(2) > 0.02)
            shares.append(((np.abs(ta - tb).max(2) > 0.12) & m).sum() / max(1, m.sum()))
            model += int(m.sum())
    return sum(shares) / len(shares), max(shares), model // len(shares)


def run(scenes=None, tile=256, log=print):
    win = bpy.context.window or next(iter(bpy.context.window_manager.windows), None)
    tmp = tempfile.mkdtemp(prefix="lod_switch_")
    out = []
    for sc in [bpy.data.scenes[n] for n in scenes] if scenes else bpy.data.scenes:
        main = col(sc, "Main")
        if main is None:
            continue
        if win:
            win.scene = sc
        sc.view_layers[0].update()
        pts = [o.matrix_world @ Vector(c) for o in main.all_objects if o.type == "MESH" for c in o.bound_box]
        if not pts:
            continue
        mid = tuple((Vector([min(p[i] for p in pts) for i in range(3)]) +
                     Vector([max(p[i] for p in pts) for i in range(3)])) / 2)
        sh = sc.display.shading
        keep = (sh.show_object_outline, sh.show_cavity)
        sh.show_object_outline = sh.show_cavity = False
        chains = [("Main", "LOD")] + [("BS%d" % k, "BS%d_LOD" % k) for k in (1, 2, 3) if col(sc, "BS%d" % k)]
        try:
            for base, lod in chains:
                prev = base
                for n in (1, 2, 3):
                    key = "%s%d" % (lod, n)
                    c = col(sc, key)
                    if c is None or not any(o.type == "MESH" for o in c.all_objects):
                        break
                    d = c.seut.lod_distance
                    imgs = []
                    for k in (prev, key):
                        p = os.path.join(tmp, "%s.png" % k)
                        VIEWS["shoot"](p, scene=sc.name, collection=k, views=DIRS, shading="material", size=tile * 4,
                                       distance=tile * d / 555.0, center=mid)
                        imgs.append(load(p))
                    mean, worst, px = score(imgs[0], imgs[1], tile)
                    log("SWITCH %-32s %s->%s at %4d m: mean %4.1f%% worst %4.1f%% (%d model px per view)" % (
                        sc.name, prev, key, d, 100 * mean, 100 * worst, px))
                    out.append((sc.name, key, d, mean, worst, px))
                    prev = key
        finally:
            sh.show_object_outline, sh.show_cavity = keep
    return out


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    tile = 256
    if "--tile" in argv:
        i = argv.index("--tile")
        tile = int(argv[i + 1])
        del argv[i:i + 2]
    run(argv or None, tile)
