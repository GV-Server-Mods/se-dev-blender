"""Build the export mesh in memory: every face split into triangles, degenerate faces dropped, decals snapped onto the
game's vertex grid, then checked. The .blend on disk keeps its faces as modelled, so it stays easy to edit, and the
snap is never out of date. Blender 4.1 or later, with SEUT loaded.

    sys.path.insert(0, r"<skill>/scripts"); import export_prep
    export_prep.prepare()            # changes the meshes in memory
    problems = export_prep.check()   # {check: findings}; all empty means ready to export

Never save after prepare(): quit without saving, or revert (bpy.ops.wm.revert_mainfile()). export_scenes.py and
mwm_vs_blend.py call it. Why each step [HARD, a turret's .mwm read back, 2026-12-02]:
- triangles (triangulate.py): the exporter splits some faces itself and loses part of them;
- degenerate faces (drop_degenerate.py): one zero normal makes MwmBuilder rebuild a whole material's normals;
- decal snap (decal_snap.py) last, on Main, every LOD and every build stage: the two steps before it change decal
  geometry too, and a snap of Main alone left a LOD's weld beads to round into their surface.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for _n in ("triangulate", "drop_degenerate", "shading_check", "scene_checks"):     # a worker may cache a stale copy or a project's own tool
    sys.modules.pop(_n, None)
import triangulate  # noqa: E402
import drop_degenerate  # noqa: E402
import shading_check  # noqa: E402
import scene_checks  # noqa: E402

_SNAP = {}
_LAST_SHADING = None
_LAST_MAIN_DECAL_FAULTS = None


def _snap_ns():
    if not _SNAP:
        ns = {"__name__": "decal_snap"}
        exec(open(os.path.join(HERE, "decal_snap.py"), encoding="utf-8").read(), ns)
        _SNAP.update(ns)
    return _SNAP


def prepare(log=print):
    """Shading/geometry scan (before triangulation writes custom normals), then triangles, degenerates, decal snap. -> {step: summary}."""
    global _LAST_SHADING, _LAST_MAIN_DECAL_FAULTS
    out = {}
    _LAST_SHADING = shading_check.scan()
    _LAST_MAIN_DECAL_FAULTS = {}
    out["shading"] = "%d fault(s)" % len(_LAST_SHADING) if _LAST_SHADING else "0 faults"
    todo = [me for me in triangulate.exported_meshes() if any(p.loop_total > 3 for p in me.polygons)]
    n0 = n1 = 0
    for me in todo:
        a, b, *_ = triangulate.split(me)
        n0, n1 = n0 + a, n1 + b
    out["triangles"] = "%d meshes, faces %d -> %d" % (len(todo), n0, n1)
    found = drop_degenerate.scan()
    for name, (_, tiny, short, _) in found.items():
        drop_degenerate.fix(bpy.data.meshes[name], tiny, short)
    out["degenerate"] = "%d meshes fixed" % len(found)
    ns = _snap_ns()
    win = bpy.context.window_manager.windows[0]
    snapped = {}
    for c in list(triangulate.exported_collections()):
        if not any(o.type == "MESH" and any(ns["tech"](m) in ns["DEC"] for m in o.data.materials)
                   for o in c.all_objects):
            continue
        sc = c.seut.scene
        win.scene = sc
        sc.view_layers[0].update()
        with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0]):
            rep = ns["snap"](c)
            for _ in range(2):              # some seams over edges clear only on a second pass
                if not any(v[1] for v in rep.values()):
                    break
                again = ns["snap"](c)
                rep = {k: (rep[k][0], again[k][1], again[k][2]) for k in rep}
        fixed, left = sum(v[0] for v in rep.values()), sum(v[1] for v in rep.values())
        design = sum(v[2] for v in rep.values())
        if fixed or left or design:
            snapped[c.name] = (fixed, left, design)
        if c.seut.col_type == "main" and (left or design):
            _LAST_MAIN_DECAL_FAULTS[c.name] = f"left={left}, design_faults={design}"
    out["decals (fixed, left, design faults)"] = snapped
    for k, v in out.items():
        log("PREP %s: %s" % (k, v))
    return out


def check():
    """-> {check: findings} on the meshes as they are; run after prepare(). Empty findings everywhere: ready."""
    found = {"faces over 3 corners": {me.name: n for me in triangulate.exported_meshes()
                                      if (n := sum(1 for p in me.polygons if p.loop_total > 3))},
             "degenerate faces or normals": {n: (len(t), s, z) for n, (_, t, s, z) in drop_degenerate.scan().items()}}
    bad_uv = {}
    for c in triangulate.exported_collections(triangulate.EXPORTED | {"hkt"}):
        for o in c.all_objects:
            if o.type == "MESH":
                uv = o.data.uv_layers.active
                if uv is None or not any(d.uv.x or d.uv.y for d in uv.data):
                    bad_uv[o.name] = "no UVs" if uv is None else "all UVs at (0, 0)"
    found["UVs missing or all at (0, 0) (E032, E042, E044)"] = bad_uv
    found["shading / normals / decals / z-fight (scripts/shading_check.py)"] = (
        dict(_LAST_SHADING) if _LAST_SHADING is not None else shading_check.scan()
    )
    found["Main decal snap faults (left / design)"] = dict(_LAST_MAIN_DECAL_FAULTS or {})
    found.update(scene_checks.check_all())
    return found
