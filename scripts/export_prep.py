"""Build the export mesh in memory: every face split into triangles, degenerate faces dropped, decals snapped onto the
game's vertex grid, then checked. The .blend on disk keeps its faces as modelled, so it stays easy to edit, and the
snap is never out of date. Blender 4.1 or later, with SEUT loaded.

    sys.path.insert(0, r"<skill>/scripts"); import export_prep
    export_prep.prepare()            # changes the meshes in memory; flush=True lays sideways decals on the metal
    problems = export_prep.check()   # {check: findings}; all empty means ready to export

Never save after prepare(): quit without saving, or revert (bpy.ops.wm.revert_mainfile()). export_scenes.py and
mwm_vs_blend.py call it. Why each step [HARD, a turret's .mwm read back, 2026-12-02]:
- triangles (triangulate.py): the exporter splits some faces itself and loses part of them;
- degenerate faces (drop_degenerate.py): one zero normal makes MwmBuilder rebuild a whole material's normals;
- decal snap (decal_snap.py) after both, on Main, every LOD and every build stage: they change decal geometry too, and
  a snap of Main alone left a LOD's weld beads to round into their surface;
- degenerate faces again: the snap can put two corners of a thin decal triangle on one grid point.
prepare(vanilla=vanilla_baseline.load([...])) lets through the Main shading and decal faults Keen's own parts have as
badly; warnings() lists them for the user.
check() also stops the export on a file with no exported mesh, and on a decal object with a modifier left, which the
snap leaves out.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for _n in ("triangulate", "drop_degenerate", "curved_runs", "vanilla_baseline", "shading_check", "scene_checks"):     # a worker may cache a stale copy or a project's own tool
    sys.modules.pop(_n, None)
import triangulate  # noqa: E402
import drop_degenerate  # noqa: E402
import shading_check  # noqa: E402
import scene_checks  # noqa: E402
from vanilla_baseline import Fault, VanillaModel, source_of  # noqa: E402

BAD_UV = "UVs missing or all at one point (E032, E042, E044)"
SNAP_PASSES = 8     # stands a decal up to about 4 mm off before a triangle counts as left

_SNAP = {}
_LAST_SHADING: shading_check.Report | None = None
_LAST_MAIN_DECALS: shading_check.Report | None = None


def _snap_ns():
    if not _SNAP:
        ns = {"__name__": "decal_snap"}
        exec(open(os.path.join(HERE, "decal_snap.py"), encoding="utf-8").read(), ns)
        _SNAP.update(ns)
    return _SNAP


def _drop():
    found = drop_degenerate.scan()
    for name, (_, tiny, short, _) in found.items():
        drop_degenerate.fix(bpy.data.meshes[name], tiny, short)
    return len(found)


def decals_with_modifiers(ns):
    """-> {object: modifier names}: decal objects decal_snap.surfaces() leaves out."""
    return {o.name: [m.name for m in o.modifiers] for c in triangulate.exported_collections() for o in c.all_objects
            if o.type == "MESH" and o.modifiers and any(ns["tech"](m) in ns["DEC"] for m in o.data.materials)}


def decal_faults(left: int, design: int, deepest: float) -> list[Fault]:
    """What the snap left on one decal object."""
    faults = []
    if left:
        faults.append(Fault("decal left", left, 0.0, f"left={left}"))
    if design:
        faults.append(Fault("decal design", design, deepest * 1000, f"design_faults={design}, deepest {deepest * 1000:.1f} mm"))
    return faults


def prepare(log=print, flush=False, vanilla: list[VanillaModel] | None = None):
    """Shading/geometry scan (before triangulation writes custom normals), then triangles, degenerates, decal snap. -> {step: summary}."""
    global _LAST_SHADING, _LAST_MAIN_DECALS
    out = {}
    _LAST_SHADING = shading_check.survey(vanilla=vanilla)
    _LAST_MAIN_DECALS = shading_check.Report()
    out["shading"] = "%d fault(s)" % len(_LAST_SHADING.faults) if _LAST_SHADING.faults else "0 faults"
    todo = [me for me in triangulate.exported_meshes() if any(p.loop_total > 3 for p in me.polygons)]
    n0 = n1 = 0
    for me in todo:
        a, b, *_ = triangulate.split(me)
        n0, n1 = n0 + a, n1 + b
    out["triangles"] = "%d meshes, faces %d -> %d" % (len(todo), n0, n1)
    out["degenerate"] = "%d meshes fixed" % _drop()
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
            # One call: a second one starts again from no lift and counts design faults on rounded vertices.
            rep = ns["snap"](c, passes=SNAP_PASSES, flush=flush)
        fixed, left = sum(v[0] for v in rep.values()), sum(v[1] for v in rep.values())
        design = sum(v[2] for v in rep.values())
        if fixed or left or design:
            snapped[c.name] = (fixed, left, design)
        for part, (_, part_left, part_design, deepest) in rep.items() if c.seut.col_type == "main" else ():
            if faults := decal_faults(part_left, part_design, deepest):
                sources = [source_of(part, fault, vanilla or []) for fault in faults]
                _LAST_MAIN_DECALS.add(c.name, part, faults, [s and f"no worse than {s}" for s in sources])
                _LAST_MAIN_DECALS.main_parts.setdefault(part, []).extend(faults)
    out["decals (fixed, left, design faults)"] = snapped
    out["degenerate after the snap"] = "%d meshes fixed" % _drop()     # a thin triangle's corners can share a grid point
    for k, v in out.items():
        log("PREP %s: %s" % (k, v))
    return out


def one_point_uvs(me: bpy.types.Mesh) -> list[str]:
    """-> names of the materials whose faces in this mesh all sit on one UV point. MwmBuilder takes a mesh apart by
    material and fails on such a part ("has no UV map/channel", E044) [HARD, run]; one such face beside others only warns."""
    uv = me.uv_layers.active.data
    points: dict[int, set[tuple[float, float]]] = {}
    for p in me.polygons:
        points.setdefault(p.material_index, set()).update((round(uv[i].uv.x, 6), round(uv[i].uv.y, 6)) for i in p.loop_indices)
    return [me.materials[i].name if i < len(me.materials) and me.materials[i] else "slot %d" % i
            for i, at in sorted(points.items()) if len(at) == 1]


def main_faults() -> dict[str, list[Fault]]:
    """-> {part: faults} of Main at the last prepare(), shading and decals together."""
    parts: dict[str, list[Fault]] = {}
    for report in (_LAST_SHADING, _LAST_MAIN_DECALS):
        for part, faults in report.main_parts.items() if report else ():
            parts.setdefault(part, []).extend(faults)
    return parts


def warnings() -> dict[str, str]:
    """-> {collection/part: text}: faults the last prepare() let through, for the user to read."""
    shading, decals = (report.warnings if report else {} for report in (_LAST_SHADING, _LAST_MAIN_DECALS))
    return {key: "; ".join(d[key] for d in (shading, decals) if key in d) for key in sorted({*shading, *decals})}


def check():
    """-> {check: findings} on the meshes as they are; run after prepare(). Empty findings everywhere: ready."""
    found = {"faces over 3 corners": {me.name: n for me in triangulate.exported_meshes()
                                      if (n := sum(1 for p in me.polygons if p.loop_total > 3))},
             "degenerate faces or normals": {n: (len(t), s, z) for n, (_, t, s, z) in drop_degenerate.scan().items()}}
    bad_uv = {}
    for c in triangulate.exported_collections(triangulate.EXPORTED | {"hkt"}):
        for o in c.all_objects:
            if o.type == "MESH":
                if o.data.uv_layers.active is None:
                    bad_uv[o.name] = "no UVs"
                elif flat := one_point_uvs(o.data):
                    bad_uv[o.name] = "all UVs at one point: %s" % ", ".join(flat)
    found["nothing to export"] = {"file": triangulate.nothing_to_check()} if triangulate.nothing_to_check() else {}
    found[BAD_UV] = bad_uv
    found["shading / normals / decals / z-fight (scripts/shading_check.py)"] = (
        dict(_LAST_SHADING.faults) if _LAST_SHADING is not None else shading_check.scan()
    )
    found["Main decal snap faults (left / design)"] = dict(_LAST_MAIN_DECALS.faults) if _LAST_MAIN_DECALS else {}
    found["decals not snapped: apply the object's modifiers"] = decals_with_modifiers(_snap_ns())
    found.update(scene_checks.check_all())
    return found
