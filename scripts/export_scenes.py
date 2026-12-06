"""Export SEUT scenes from a background Blender: build the export mesh in memory, check it, export, read it back.

    blender -b <file>.blend --python export_scenes.py -- [scene ...] [--sbc none|update|new]

Run it in a fresh Blender for every export, never in bg_worker.py, and only once pipeline.md stages 10 and 11 are
done and logged (no script can see that). It never saves the .blend, which keeps its faces as modelled. Steps:
1. SEUT's error popup becomes a print (SEUT_POPUP lines): a popup crashes a background Blender (ui::popup_menu_end).
2. export_prep.prepare(), then export_prep.check(): any finding stops it before anything is written.
3. Each scene named, or every SEUT scene with a Main collection, subparts first: collision unhidden for the export
   ("Cannot edit hidden object"), export_deleteLooseFiles on, export_sbc_type from --sbc, else the scene's own.
4. A file whose bytes changed only in one 16-byte block is put back as it was: MwmBuilder writes a new block into
   every file on every export [HARD, byte compare, 2026-12-02], so an unchanged LOD would otherwise show as changed.
5. mwm_vs_blend.compare() on each export folder: no face missing.
The file must have been saved with a 3D viewport in its window (references/bpy-recipes/export.md, "From a background Blender").
"""
import glob
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for _n in ("export_prep", "shading_check", "mwm_vs_blend", "mwm_mesh"):
    sys.modules.pop(_n, None)
import export_prep  # noqa: E402
import mwm_vs_blend  # noqa: E402

for _m in [m for k, m in sys.modules.items() if k.endswith("seut_errors")]:
    _m.show_popup_report = lambda context, title, text: print("SEUT_POPUP", title, text)


def walk(lc):
    yield lc
    for c in lc.children:
        yield from walk(c)


def main_scenes(names):
    have = [sc for sc in bpy.data.scenes if any(hasattr(c, "seut") and c.seut.scene is sc and c.seut.col_type == "main"
                                                for c in sc.collection.children_recursive)]
    missing = set(names) - {sc.name for sc in have}
    if missing:
        raise RuntimeError("no SEUT scene with a Main collection named %s" % sorted(missing))
    return sorted((sc for sc in have if not names or sc.name in names), key=lambda sc: sc.seut.sceneType == "mainScene")


def export(sc, sbc, win, area, region):
    win.scene = sc
    vl = sc.view_layers[0]
    saved = []
    try:
        for lc in list(walk(vl.layer_collection)):
            if hasattr(lc.collection, "seut") and lc.collection.seut.col_type == "hkt":
                saved += [(lc, "exclude", lc.exclude), (lc, "hide_viewport", lc.hide_viewport)]
                lc.exclude = lc.hide_viewport = False
                for o in list(lc.collection.objects):
                    saved.append((o, "hide_viewport", o.hide_viewport))
                    o.hide_viewport = False
                    if o.hide_get(view_layer=vl):
                        o.hide_set(False, view_layer=vl)
        s = sc.seut
        if sbc:
            s.export_sbc_type = sbc
        s.export_deleteLooseFiles = True
        print("EXPORTING", sc.name, "sbc", s.export_sbc_type, "to", s.export_exportPath)
        with bpy.context.temp_override(window=win, area=area, region=region, scene=sc, view_layer=vl):
            print("EXPORTED", sc.name, bpy.ops.scene.export())
    finally:
        for owner, attr, val in reversed(saved):
            setattr(owner, attr, val)


def keep_unchanged(before):
    kept = []
    for f, old in before.items():
        if not os.path.exists(f):
            continue
        new = open(f, "rb").read()
        if new == old or len(new) != len(old):
            continue
        d = np.nonzero(np.frombuffer(new, np.uint8) != np.frombuffer(old, np.uint8))[0]
        if d[-1] - d[0] < 16:
            open(f, "wb").write(old)
            kept.append(os.path.basename(f))
    return kept


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sbc = None
    if "--sbc" in args:
        i = args.index("--sbc")
        sbc = args[i + 1]
        del args[i:i + 2]
    todo = main_scenes(args)
    export_prep.prepare()
    problems = {k: v for k, v in export_prep.check().items() if v}
    if problems:
        raise RuntimeError("EXPORT STOPPED, nothing written: %s" % {k: dict(list(v.items())[:8]) for k, v in problems.items()})
    folders = sorted({bpy.path.abspath(sc.seut.export_exportPath) for sc in todo})
    before = {f: open(f, "rb").read() for d in folders for f in glob.glob(os.path.join(d, "*.mwm"))}
    win = bpy.context.window or bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    for sc in todo:
        export(sc, sbc, win, area, region)
    print("KEPT (only MwmBuilder's 16-byte block changed)", keep_unchanged(before))
    for d in folders:
        mwm_vs_blend.compare(d, scenes=[sc for sc in todo if bpy.path.abspath(sc.seut.export_exportPath) == d])
