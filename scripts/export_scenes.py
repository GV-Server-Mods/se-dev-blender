"""Export SEUT scenes from a background Blender: build the export mesh in memory, check it, export, read it back.

    blender -b <file>.blend --python export_scenes.py -- [scene ...] [--sbc none|update|new] [--mod <mod folder>] [--flush]
            [--vanilla <baseline>.json ...]

Run it in a fresh Blender for every export, never in bg_worker.py, and only once pipeline.md stages 10 and 11 are
done and logged (no script can see that). It never saves the .blend, which keeps its faces as modelled.
--flush lays the decals on sideways faces flat on the metal (decal_snap.py), for flat sides about 3 m or more from the
origin; look at the DECALS OFF THE SURFACE lines first. It applies to every scene of the run.
--vanilla names Keen's model that Main was built from (vanilla_baseline.py): faults its parts have as badly print as EXPORT
WARN lines and no longer stop the run. Only the user can accept them: pass it on their word, and give them the lines.
--mod exports into another mod folder, for this run only. An export folder in another checkout (git worktree) of the
.blend's own repository prints an EXPORT WARNING line and is still written to. The run stops while another export writes
to the same folder, and on linked materials that are missing. Steps:
1. SEUT's error popup becomes a print (SEUT_POPUP lines): a popup crashes a background Blender (ui::popup_menu_end).
   Any such error ends the run with EXPORT FAILED and exit code 1, before the readback: after a failed conversion SEUT
   still returns FINISHED and leaves the old .mwm in place, which passes every readback [HARD, run].
2. export_prep.prepare(), then export_prep.check(): shading, clamped bevels, decal UVs, coplanar z-fighting,
   Main decal snap faults, collision, highlights, hierarchy/LOD/ASCII, triangles, degenerates, UVs. Any finding
   stops it before anything is written. Never filter findings by name to get past it: a finding the model had
   before your task is a fault like a new one (references/pipeline.md, stage 5).
3. Each scene named, or every SEUT scene with a Main collection, subparts first: collision unhidden for the export
   ("Cannot edit hidden object"), export_deleteLooseFiles on, export_sbc_type from --sbc, else the scene's own.
   Any LOD collection containing `_section*.001` highlight meshes is automatically re-exported into a scratch
   folder with exact base `_section` names so LOD outlines stay intact in game.
4. A file whose bytes changed only in one 16-byte block is put back as it was: MwmBuilder writes a new block into
   every file on every export [HARD, byte compare, 2026-12-02], so an unchanged LOD would otherwise show as changed.
5. mwm_vs_blend.compare() on each export folder (no face missing), base-section `.001` check on every `.mwm`,
   mwm_dummies readback for every exported main `.mwm`, and sbc_emissive: a block whose model has `Emissive` or
   `Display` parts and whose SBC names no EmissiveColorPreset prints an EMISSIVE PRESET: FAULT line.
6. decal_buried.report() on the exported files: DECALS UNDER A SURFACE: LOOK lines name decals more than 2.5 mm
   under another surface, which the snap cannot see, and DECALS OFF THE SURFACE: LOOK lines name decals standing a
   whole storage step off the metal, with the last export's count beside them.
7. mesh_faults.report() on the exported files: LOOK lines name faces seen from behind, slots you can see through and
   faces that partly share a plane, with the last export's counts beside them.
8. texture_stretch.report() on the exported files: LOOK lines name faces with a smeared texture and materials stretched
   more than 1.6 to 1, with the last export's counts beside them.
The file must have been saved with a 3D viewport in its window (references/bpy-recipes/export.md, "From a background Blender").
"""
import glob
import os
import re
import shutil
import sys
import tempfile

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for _n in ("export_prep", "shading_check", "scene_checks", "vanilla_baseline", "mwm_vs_blend", "mwm_mesh", "mwm_dummies"):
    sys.modules.pop(_n, None)
import decal_buried  # noqa: E402
import export_prep  # noqa: E402
import export_target  # noqa: E402
import mesh_faults  # noqa: E402
import mwm_dummies  # noqa: E402
import mwm_vs_blend  # noqa: E402
import sbc_emissive  # noqa: E402
import texture_stretch  # noqa: E402
import vanilla_baseline  # noqa: E402

SEC_SUFFIX_RE = re.compile(r"_section(_?\d+)?\.\d+$")
DUMMY_SUFFIX_RE = re.compile(r"^muzzle_[A-Za-z0-9_]+\.\d+$")
MWM_SEC_BAD_RE = re.compile(rb"[A-Za-z0-9_]+_section(?:_?[0-9]+)?\.[0-9]+")
MWM_MUZ_BAD_RE = re.compile(rb"muzzle_[A-Za-z0-9_]+\.[0-9]+")

ERRORS: list[tuple[str, str]] = []     # (scene, error text): SEUT shows its popup for errors only


def note_error(context: bpy.types.Context, title: str, text: str) -> None:
    print("SEUT_POPUP", title, text)
    ERRORS.append((context.scene.name, text))


for _m in [m for k, m in sys.modules.items() if k.endswith("seut_errors")]:
    _m.show_popup_report = note_error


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
            errors = len(ERRORS)
            result = bpy.ops.scene.export()
            print("EXPORTED" if len(ERRORS) == errors else "FAILED", sc.name, result)
    finally:
        for owner, attr, val in reversed(saved):
            setattr(owner, attr, val)


def export_lods_base_names(sc, win, area, region):
    """Re-export any LOD containing `_section*.001` meshes into a scratch folder with exact base section names."""
    lods = [
        c for c in sc.collection.children_recursive
        if hasattr(c, "seut") and c.seut.scene is sc and c.seut.col_type == "lod"
        and any(o.type == "MESH" and SEC_SUFFIX_RE.search(o.name) for o in c.objects)
    ]
    if not lods:
        return
    dst_dir = bpy.path.abspath(sc.seut.export_exportPath)
    subtype = sc.seut.subtypeId
    for lod_col in sorted(lods, key=lambda c: int(c.seut.type_index)):
        lod_idx = int(lod_col.seut.type_index)
        tmp_mod = tempfile.mkdtemp(prefix=f"seut_lod{lod_idx}_")
        tmp_models = os.path.join(tmp_mod, "Models", subtype)
        os.makedirs(tmp_models, exist_ok=True)
        old_mod = sc.seut.mod_path
        old_exp = sc.seut.export_exportPath
        old_sbc = sc.seut.export_sbc_type
        renames = []
        try:
            for o in [o for o in lod_col.objects if o.type == "MESH" and SEC_SUFFIX_RE.search(o.name)]:
                base = re.sub(r"\.\d+$", "", o.name)
                clash = bpy.data.objects.get(base)
                if clash and clash != o:
                    renames.append((clash, clash.name, clash.data.name))
                    clash.name = clash.data.name = base + "__tmp"
                mclash = bpy.data.meshes.get(base)
                if mclash and mclash != o.data:
                    renames.append((None, mclash, mclash.name))
                    mclash.name = base + "__tmpm"
                renames.append((o, o.name, o.data.name))
                o.name = base
                o.data.name = base
            sc.seut.mod_path = tmp_mod
            sc.seut.export_exportPath = tmp_models
            export(sc, "none", win, area, region)
            src_mwm = os.path.join(tmp_models, f"{subtype}_LOD{lod_idx}.mwm")
            dst_mwm = os.path.join(dst_dir, f"{subtype}_LOD{lod_idx}.mwm")
            if os.path.isfile(src_mwm):
                shutil.copy2(src_mwm, dst_mwm)
                print(f"LOD BASE NAMES: {os.path.basename(dst_mwm)} ({os.path.getsize(dst_mwm):,} B)")
        finally:
            for obj, old, mname in reversed(renames):
                if obj is None:
                    old.name = mname
                else:
                    obj.name = old
                    obj.data.name = mname
            sc.seut.mod_path = old_mod
            sc.seut.export_exportPath = old_exp
            sc.seut.export_sbc_type = old_sbc
            shutil.rmtree(tmp_mod, ignore_errors=True)


def export_bs_base_dummies(sc, win, area, region):
    """Re-export any BS collection containing suffixed `muzzle_*.001` empties with exact base dummy names."""
    bss = [
        c for c in sc.collection.children_recursive
        if hasattr(c, "seut") and c.seut.scene is sc and c.seut.col_type == "bs"
        and any(o.type == "EMPTY" and DUMMY_SUFFIX_RE.search(o.name) for o in c.objects)
    ]
    if not bss:
        return
    dst_dir = bpy.path.abspath(sc.seut.export_exportPath)
    subtype = sc.seut.subtypeId
    for bs_col in sorted(bss, key=lambda c: int(c.seut.type_index)):
        bs_idx = int(bs_col.seut.type_index)
        tmp_mod = tempfile.mkdtemp(prefix=f"seut_bs{bs_idx}_")
        tmp_models = os.path.join(tmp_mod, "Models", subtype)
        os.makedirs(tmp_models, exist_ok=True)
        old_mod = sc.seut.mod_path
        old_exp = sc.seut.export_exportPath
        old_sbc = sc.seut.export_sbc_type
        renames = []
        try:
            for o in [o for o in bs_col.objects if o.type == "EMPTY" and DUMMY_SUFFIX_RE.search(o.name)]:
                base = re.sub(r"\.\d+$", "", o.name)
                clash = bpy.data.objects.get(base)
                if clash and clash != o:
                    renames.append((clash, clash.name))
                    clash.name = base + "__tmp"
                renames.append((o, o.name))
                o.name = base
            sc.seut.mod_path = tmp_mod
            sc.seut.export_exportPath = tmp_models
            export(sc, "none", win, area, region)
            src_mwm = os.path.join(tmp_models, f"{subtype}_BS{bs_idx}.mwm")
            dst_mwm = os.path.join(dst_dir, f"{subtype}_BS{bs_idx}.mwm")
            if os.path.isfile(src_mwm):
                shutil.copy2(src_mwm, dst_mwm)
                print(f"BS BASE DUMMIES: {os.path.basename(dst_mwm)} ({os.path.getsize(dst_mwm):,} B)")
        finally:
            for obj, old in reversed(renames):
                obj.name = old
            sc.seut.mod_path = old_mod
            sc.seut.export_exportPath = old_exp
            sc.seut.export_sbc_type = old_sbc
            shutil.rmtree(tmp_mod, ignore_errors=True)


def verify_exported_mwms(scenes, folders):
    """Check for stray `.001` section/muzzle names in exported MWMs and print dummy readback for each exported scene."""
    bad_secs = {}
    bad_muzs = {}
    for d in folders:
        for f in sorted(glob.glob(os.path.join(d, "*.mwm"))):
            raw = open(f, "rb").read()
            hits = sorted(set(m.decode("ascii", "replace") for m in MWM_SEC_BAD_RE.findall(raw)))
            if hits:
                bad_secs[os.path.basename(f)] = hits
            mhits = sorted(set(m.decode("ascii", "replace") for m in MWM_MUZ_BAD_RE.findall(raw)))
            if mhits:
                bad_muzs[os.path.basename(f)] = mhits
    if bad_secs:
        raise RuntimeError("EXPORTED MWM HAS SUFFIXED SECTION NAMES: %s" % bad_secs)
    if bad_muzs:
        raise RuntimeError("EXPORTED MWM HAS SUFFIXED MUZZLE NAMES: %s" % bad_muzs)
    print("SECTION & MUZZLE NAMES: OK (0 suffixed _section or muzzle_ names in exported MWMs)")
    for sc in scenes:
        mwm = os.path.join(bpy.path.abspath(sc.seut.export_exportPath), sc.seut.subtypeId + ".mwm")
        if os.path.isfile(mwm):
            mwm_dummies.print_model(mwm)
    exported = [(sc.seut.sceneType, os.path.join(bpy.path.abspath(sc.seut.export_exportPath), sc.seut.subtypeId + ".mwm"))
                for sc in scenes]
    mains = [m for kind, m in exported if kind == "mainScene" and os.path.isfile(m)]
    for line in sbc_emissive.report(mains, [m for _, m in exported]):
        print(line)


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


def redirect(scenes: list[bpy.types.Scene], mod: str) -> None:
    """Point the scenes at another mod folder, in memory; SEUT moves the export folder along with mod_path."""
    mod = os.path.abspath(mod)
    if not os.path.isdir(mod):
        raise RuntimeError("--mod folder does not exist: %s" % mod)
    for sc in scenes:
        tail = sc.seut.export_exportPath.replace("/", "\\").rpartition("\\Models")[2]
        with bpy.context.temp_override(scene=sc):
            sc.seut.mod_path = mod
            sc.seut.export_exportPath = os.path.join(mod, "Models" + tail)


def check_materials() -> None:
    """Stop when linked materials are missing."""
    missing = sorted({m.library.filepath if m.library else m.name for m in bpy.data.materials if m.is_missing})
    if missing:
        raise RuntimeError("EXPORT STOPPED, nothing written: linked materials are missing from %s "
                           "(references/export-and-test.md, \"Save the source\")" % missing)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sbc = None
    if "--sbc" in args:
        i = args.index("--sbc")
        sbc = args[i + 1]
        del args[i:i + 2]
    mod = None
    if "--mod" in args:
        i = args.index("--mod")
        mod = args[i + 1]
        del args[i:i + 2]
    vanilla = vanilla_baseline.take_options(args)
    flush = "--flush" in args
    todo = main_scenes([a for a in args if a != "--flush"])
    if mod:
        redirect(todo, mod)
    folders = sorted({bpy.path.abspath(sc.seut.export_exportPath) for sc in todo})
    export_target.warn_other_checkouts(bpy.data.filepath, folders)
    check_materials()
    locks = [export_target.lock(d) for d in folders]       # held until Blender exits
    export_prep.prepare(flush=flush, vanilla=vanilla)
    for part, text in export_prep.warnings().items():
        print("EXPORT WARN %s: %s" % (part, text))
    problems = {k: v for k, v in export_prep.check().items() if v}
    if problems:
        raise RuntimeError("EXPORT STOPPED, nothing written: %s" % {k: dict(list(v.items())[:8]) for k, v in problems.items()})
    before = {f: open(f, "rb").read() for d in folders for f in glob.glob(os.path.join(d, "*.mwm"))}
    win = bpy.context.window or bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    for sc in todo:
        export(sc, sbc, win, area, region)
        export_lods_base_names(sc, win, area, region)
        export_bs_base_dummies(sc, win, area, region)
    print("KEPT (only MwmBuilder's 16-byte block changed)", keep_unchanged(before))
    if ERRORS:
        sys.exit("EXPORT FAILED, an old .mwm may still be in place: %s" % ERRORS)
    for d in folders:
        mwm_vs_blend.compare(d, scenes=[sc for sc in todo if bpy.path.abspath(sc.seut.export_exportPath) == d])
    verify_exported_mwms(todo, folders)
    exported = [f for d in folders for f in sorted(glob.glob(os.path.join(d, "*.mwm")))]
    print("\n".join(decal_buried.report(exported, before)))
    print("\n".join(mesh_faults.report(exported, before)))
    print("\n".join(texture_stretch.report(exported, before)))
