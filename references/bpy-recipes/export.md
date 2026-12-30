# bpy recipes for SEUT: Export through the MCP

Part of `references/bpy-recipes.md`, which lists the other parts.

## Export through the MCP [HARD, tested on SEUT 1.2.1, Blender 4.5, and SEUT 1.2.2-alpha.3, Blender 5.3]

`scene.export` polls for a 3D viewport in Object mode, which the MCP does not give by default, so override the
context. The .blend must be saved and the Mod folder must exist: without it SEUT's popup crashes a background Blender.
SEUT makes a missing Export Folder, whose path must contain `Models\`. Write both relative to the .blend
(`//..\Mod`), so the file exports from any checkout [HARD, run on Blender 5.3].

```python
s = scn.seut
s.mod_path = r"<mod folder>"; s.export_exportPath = r"<mod folder>\Models\Cubes\large"
s.export_sbc_type = 'update'          # SEUT's default; 'none' and 'new' below
s.export_deleteLooseFiles = False     # keep *.mwm.log and *.hkt.*.log while debugging; True for the final run
win = bpy.context.window
area = next(a for a in win.screen.areas if a.type == 'VIEW_3D')
region = next(r for r in area.regions if r.type == 'WINDOW')
with bpy.context.temp_override(window=win, area=area, region=region, scene=scn):
    result = bpy.ops.scene.export()
```

### From a background Blender [HARD, run on SEUT 1.2.2-alpha.3, Blender 5.3, 2026-11-29]

`blender -b <file>.blend --python export.py` exports without touching the user's open Blender. There
`bpy.context.window` is None, but the file's saved windows load with their screens, so the override above works
with `win = bpy.context.window or bpy.context.window_manager.windows[0]`, `win.scene = scn`, and
`view_layer=scn.view_layers[0]` added to `temp_override`. The file must have been saved with a 3D viewport in
that window. Unhide the collision collection and its objects first ("Cannot edit hidden object",
`errors.md`) and restore them in a `finally`. Leave out `--factory-startup`: it turns SEUT off, the SEUT
materials load as missing, and no technique can be read. A copy of the file in another folder kept its
materials.

`scripts/export_scenes.py` is this recipe as a tool [HARD, SEUT 1.2.2-alpha.3, Blender 5.3, 2026-12-02: all 31
models of a turret came out the same as the ones built the old way]:
`blender -b <file>.blend --python <skill>/scripts/export_scenes.py -- [scene ...] [--sbc none|update|new] [--flush]`. Run
each export in its own fresh background Blender, never in a kept-open check worker (`scripts/bg_worker.py`): an
SEUT error popup crashes a background Blender (`ui::popup_menu_end`), so the tool swaps SEUT's popup for a print
(`SEUT_POPUP` lines), and its in-memory export mesh must never be saved. The worker can stay open meanwhile.

**Exporting from a second checkout (a git worktree):** a .blend keeps the absolute export folder it was last saved with, so
the copy in a worktree still names the first checkout. To export into this checkout, pass `--mod <this checkout's mod
folder>`, which moves every scene's export folder for that run and leaves the .blend alone. Without it
`export_scenes.py` prints an `EXPORT WARNING` line and overwrites the models in the first checkout; search the log for
that line. Run exports into one folder one after another: parallel runs broke on each other's temporary files and left
an old `.mwm` behind [SOFT, seen once], so a second run into a folder stops at once. The script also stops when a linked
material is missing.

### Base section names on the LODs [HARD, run on SEUT 1.2.2-alpha.3, Blender 5.3, 2026-11-26]

`scripts/export_scenes.py` runs this pass automatically for any LOD holding `_section*.001` meshes and verifies
that zero `.001` suffixes remain in the exported `.mwm` files. For manual exports, object names are
unique across the file, so a LOD's copy of `Tubes_section_01` is `Tubes_section_01.001`, and SEUT writes that
into the LOD `.mwm`. Export once into a scratch mod folder per LOD, with that LOD's section objects (and their
meshes) renamed to the base name and the Main or other-LOD objects holding the name moved aside, restore the
names in a `finally`, and keep only that LOD's `.mwm` from each pass (Main and LOD3 come from a normal pass):

```python
import re
def export_lod_with_base_names(lod_collection, export_fn):
    renames = []                                     # (object or None, old object name / mesh, old mesh name)
    try:
        for o in [o for o in lod_collection.objects if o.type == 'MESH' and re.search(r"_section(_?\d+)?\.\d+$", o.name)]:
            base = re.sub(r"\.\d+$", "", o.name)
            clash = bpy.data.objects.get(base)
            if clash and clash != o:
                renames.append((clash, clash.name, clash.data.name)); clash.name = clash.data.name = base + "__tmp"
            mclash = bpy.data.meshes.get(base)
            if mclash and mclash != o.data:
                renames.append((None, mclash, mclash.name)); mclash.name = base + "__tmpm"
            renames.append((o, o.name, o.data.name)); o.name = base; o.data.name = base
        return export_fn()                           # set mod_path / export_exportPath to a scratch folder first
    finally:
        for obj, old, mname in reversed(renames):
            if obj is None: old.name = mname
            else: obj.name = old; obj.data.name = mname
```

### Export passes and settings

- **Small-grid blocks** [HARD, run; passes read in `seut_ot_export.py`]: `gridScale` only says what size the
  scene is built at (0.5 m cells for small, 2.5 m for large: viewport grid, bounding box, mountpoint scale).
  `export_largeGrid` (default True) and `export_smallGrid` (default False) are two independent passes, each a full
  export. So a scene with `gridScale = 'small'` exports as a *Large* block by default: that pass scales the model
  up 5x and writes `<CubeSize>Large</CubeSize>` with the model under `Models\Cubes\large\`. For a small block set
  `export_smallGrid = True` and `export_largeGrid = False`: no scaling, `<CubeSize>Small</CubeSize>` and
  `Models\Cubes\small\`. Scaling down (0.2x) happens only on a large scene with `export_smallGrid` on.
  `export_medium_grid` (the video's "large to medium") shows only while `export_smallGrid` is on; it changes the
  factors to 3.0 and 0.6 and scales the SBC `Size` by the same. Nothing scales a model twice: each pass applies its
  factor once to the FBX, the MWM XML's `RescaleFactor` stays 1.0, and the next pass starts fresh. Each pass swaps
  `\large` and `\small` in `export_exportPath` and builds the SBC Model path from the swapped path, so the two stay
  in step whenever the path contains a `large` or `small` folder. The SBC `Size` swaps Y and Z: a bounding box of
  1 x 2 x 1 cells gave `Size x=1 y=1 z=2`.
- **`export_sbc_type`** [HARD, `seut_scene.py` and `seut_ot_export.py` read; `'new'` and `'update'` run]:
  - `'none'` skips the SBC step: no CubeBlocks SBC and no TransparentMaterials SBC. The FBX, XML and `.mwm` are
    still built.
  - `'new'` writes `Data\CubeBlocks\<SubtypeId>.sbc` (`I004`). If that file exists it writes `<SubtypeId>_1.sbc`,
    then `_2` and so on, and never touches the old file. A new file holds TypeId `CubeBlock`, Size from the
    bounding box, the Model path, one `SteelPlate` x10 component, a placeholder icon (`AstronautBackpack.dds`), and
    `{LOC:DisplayName_<SubtypeId>}` / `{LOC:Description_<SubtypeId>}` names that show as raw text in game unless a
    localization file supplies them. Mount points, build stages and mirroring are written when the scene has them
    ("What `'new'` and `'update'` write beyond the basics", below).
  - `'update'` (SEUT's default) looks for the mod's CubeBlocks entry with that SubtypeId and rewrites only the
    fields SEUT owns: Icon, CubeSize, Size, Center, Model, MountPoints, BuildProgressModels, MirroringX/Y/Z,
    MirroringBlock and MirroringCenter. Everything else keeps your edits: TypeId, names, Components,
    CriticalComponent, BlockPairName, ModelOffset, PCU, IsAirTight and so on. With no entry it writes a new file the
    way `'new'` does. It rewrites `Icon` too, back to `AstronautBackpack.dds` unless the icon file exists under a
    `Textures` path (`references/bpy-recipes/icons.md`, "Icons").
  - So: `'new'` or `'update'` for the first export, edit the SBC by hand, then `'update'` on later exports, so
    geometry changes (size, mountpoints, build stages, model path) reach the SBC. Use `'none'` only when the SBC is
    kept entirely by hand, or when the TransparentMaterials SBCs should not be rewritten. Run `'new'` once only,
    and delete stray `_1.sbc` files.
  - Read the value just before exporting [HARD, seen]: it read back as `'new'` after a save and reload though it
    was set to `'none'` before the save, and the export then wrote an extra `<SubtypeId>_1.sbc`.
- **What `'new'` and `'update'` write beyond the basics** [HARD, read in `seut_ot_export.py` and checked on a
  scratch block `S4Test`]:
  - `<MountPoints>` from `scene.seut.mountpointAreas`: each area has `side` (front/back/left/right/top/bottom),
    `x`, `y` (centre offset from the face centre, metres) and `xDim`, `yDim` (size, metres). A full face is a
    2.5 m area on a large block, written as `StartX=0.00 EndX=1.00`. The `Default="true"` flag lands on the
    first area.
  - `<BuildProgressModels>`: one entry per non-empty `BS<n>` collection, upper bounds split evenly (two stages
    give 0.50 and 1.00), files `<SubtypeId>_BS<n>.mwm` beside the main model.
  - `<MirroringX>`, `<MirroringY>`, `<MirroringZ>` from `scene.seut.mirroring_X/Y/Z`. Blender Z maps to SE Y, so
    `mirroring_Z` writes `MirroringY` and `mirroring_Y` writes `MirroringZ`. Values are axis letters (`Y`, `Z`...).
- In game [HARD, owner test]: a local mod folder containing only this SBC and the `.mwm` loads and the block can
  be placed. Gaps seen: the placeholder icon is ugly (render a real one: `references/bpy-recipes/icons.md`, "Icons");
  BuildInfo hints `IsAirTight` is null, so add `<IsAirTight>true</IsAirTight>` (or `false`) for blocks that are
  airtight on all faces; plain-text `DisplayName` is easier than the `{LOC:...}` placeholders for a test mod.
- Reading a vanilla FBX with `bpy.ops.import_scene.fbx` prints a huge "could not find any file path" dump to
  stdout; wrap the call in `contextlib.redirect_stdout` / `redirect_stderr` to an `io.StringIO`.
- A clean run ends with `I007` and leaves only `<SubtypeId>.mwm` (plus `<SubtypeId>_LODn.mwm` files and the
  SBC) when `export_deleteLooseFiles` is True. With False the run ends at `I004` and leaves the FBX, XML,
  `.hkt` and log files. Always make the last run with True.
- Export reads the scene in memory, not the file on disk. `bpy.data.filepath` only has to point at a saved
  .blend (E008). To leave the user's open file alone, write a copy with
  `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)`. [SOFT: only tested with a file that already had a path.]
- Making an SBC usable: replace the `{LOC:...}` names with plain text, add `<IsAirTight>`, and replace the
  placeholder icon before shipping.
- Set `scene.seut.mod_path` before `export_exportPath`: a path outside `mod_path` is blanked with E045
  [HARD, `seut_scene.py`], and that popup crashes a background Blender.
- `{'FINISHED'}` is returned even when `E044` was reported. Read the Notifications output, and keep the logs
  to find the cause. `scripts/export_scenes.py` stops with `EXPORT FAILED` and exit code 1 instead.
- Tools used: `FBXImporter.exe` ships inside the add-on (`tools\`), `MwmBuilder.exe` and Havok come from
  Addon Preferences. Havok warning `Calculated 'extra radius' for box shape is 0` is harmless.
- Check the result by searching the `.mwm` bytes: `Dummies` with your `detector_*` names and a `highlight`
  user property, `HavokCollisionGeometry`, and the material names.
