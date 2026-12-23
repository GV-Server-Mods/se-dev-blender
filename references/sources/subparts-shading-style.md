# Sources and verification status: Added later: subparts, icons, crashes, modelling method, Warfare III style, test cases

Part of `references/sources.md`, which lists the other parts.

## Added later, by topic (continued)

### Subparts, turrets and doors

- Subpart, dummy, mirroring and mountpoint operators run from script on scratch scenes `SPTurret` and `SPBarrel`
  (`references/bpy-recipes/subparts.md`, "Subparts, dummies, mirroring and mountpoints from script"): operator parenting bug found in source and seen in the run; `linkedScene` update callback
  read in `seut_object.py`; Blender 4.5.10 crashed once when `linkedScene` was set while another object was active
  (owner supplied `ProbeExport.crash.txt`); the safe recipe then exported both scenes and the `subpart_Barrel`
  dummy with `file = SPBarrel` was found in the main `.mwm`; mirroring and mountpoint modes toggled and the SBC
  read back.
- Quick tools, build stage, mountpoint area edits and `update_subpart_instances` probed on `SPTurret`
  (`references/bpy-recipes/subparts.md`, "Quick tools"; the `update_subpart_instances` crash note is in "Subparts, dummies, mirroring
  and mountpoints from script"): `add_bevels` hard-coded width and `apply_transforms` rigid-body removal read in
  `seut_quicktools_operators.py` and confirmed by running; `cut_and_solidify` and `apply_construction_material`
  run and the BS1 export read back (SBC and files); `mirror_apply` and `origin_to_selected` read only.
- Planning a replacement model for a large twin-barrel WeaponCore turret (design doc written before any
  modelling): gaps found by a fresh agent reading only the skill, then checked before editing. Subpart
  orientation: SEUT export axes (`seut_export_utils.py`), an earlier SEUT-built gatling turret's `.blend` read with
  a background Blender against its exported `.mwm` dummies, and game code (`MyLargeTurretBase.RotateModels`,
  `MyDoor`, `MyAdvancedDoor`; WeaponCore `WeaponController.AimBarrel`). `.mwm` layout for `scripts/mwm_dummies.py`:
  `MyModelImporter` (`LoadTagData`, `ReadIndexDictionary`, `ReadDummies`); detector box size from
  `MyUseObjectsComponent.RecreatePhysics` and `MyOrientedBoundingBoxD`. Recoil: WeaponCore
  `SessionAnimationMgr.cs` and a shipped turret's `.mwm` files. Subpart highlights:
  `MyHudSelectedObject.ComputeHighlightIndices`, SEUT `seut_empties.py`. Emissive presets:
  `MyEmissiveColorPresets.LoadPresetState`, `MyCubeBlock.UsesEmissivePreset`, `EmissiveColors.sbc`. Superfiring:
  WeaponCore `WeaponTracking.RayCheckTest`, `WeaponTypes.cs`. Weld bead: crops of the A_01 and A_02 colour, normal
  and alpha textures read with PowerShell `System.Drawing`. `CargoContainerLarge` part names: its SDK FBX.
- Roof parts of the same turret (a turned sensor dome, a periscope pod, side sensor boxes; Blender 4.5.10): the
  material index clamp and the exact boolean's one-shell need were hit in runs; the faceted-cylinder outline seam
  was measured by ray cast; the enlarged-crop reading came after the user rejected a pass read at full size.
- Maintenance panel frames (2026-12-01, issue #2 follow-up): read in `MyTranslationAnimator` (the axis turned by
  the subpart's base relative transform), `MyRotationAnimator` (the rotation applied before the subpart's own
  transform) and `MyMaintenancePanelComponent` (the detector's swing applied in block space). The vanilla
  `TorpedoLauncher.mwm` `subpart_Hatch` dummy was read with `mwm_dummies.py` to check it.
- Hatch and visual-ammo components (2026-12-01): both classes are absent from the 1.210.014 game build in the
  decompiled game-code repo and present in 1.211.017, where `DefaultOpened` also first appears.

### Icons

- Crate 2's icon rendered with SEUT's renderer (full colour, DX10 BC7 128 x 128, 22,020 bytes) and read back with
  Pillow; the default zoom of 70 framed it well.
- Icon render of a three-scene WeaponCore turret (Blender 4.5.10): subparts missing until instanced by hand,
  `update_subpart_instances` crash on nested subparts, the crash dialog hanging the MCP, and a Temp autosave
  reopening after the restart (`references/bpy-recipes/icons.md`, "Icons"; `errors.md`). Blender crashed on the fourth render of a
  session in which every script rendered and then closed the preview window (access violation at address 0, no
  Blender frames in `%TEMP%\GatlingTurret.crash.txt`; cause unknown), so the owner chose to leave the windows open
  (2026-11-01).
- SE Icon Studio and the W3 icon style: from issue #2 (Warfare III, below). Owner, 2026-12-01: how Icon Studio
  renders turret and other animated subparts (`references/bpy-recipes/icons.md`, "Icons").

### Crashes and the MCP

- Crash steps in `errors.md`: Blender force-killed (`Stop-Process -Force`) and relaunched five times on Windows,
  Blender 4.5.10, `blender-launcher.exe` on the last two. The checklist was also used on crate 2's real crashes,
  three times (kill, relaunch from `bpy.app.binary_path`, the MCP reconnected on its own).
- `scripts/views.py` (2026-11-30, Blender 5.3): every shading, the `camera` view and close-ups rendered in a
  background Blender on a 3x3x1 kitbashed block; run live once through Blender Lab's MCP 1.0.3 in a turret file,
  where render engine, camera, world, resolution, object counts and render visibility all came back unchanged.
- Blender Lab's `execute_blender_code` return value (`status`, `result`, `stdout`): run 2026-12-01.

### Modelling method, shading and pipeline

- Shading round on the same turret (Blender 4.5.10): the owner saw a smeared ridge side, soft folds on the
  gunhouse and bustle, and streaked port braces in solid view. Each was measured with the shading check
  (`references/bpy-recipes/bevels-shading.md`, "Shading check"), fixed, and measured again, and the views were matched with a Workbench render from the
  owner's viewport. Zero-area faces traced to `bisect_plane` on a convex hull. The fold bevel was rejected
  because decals lie on the folds (2-4 mm drop measured).
- `pipeline.md`: the stage order and the builder/editor rule came from the same build, where in-place fixes had
  been mirrored into builders that were no longer rerun (owner: "this two sources of truth thing hurts my head").
  The decal-carrying parts were found by counting decal vertices near each heavy part with
  `BVHTree.find_nearest`; the drift check was run on a rebuilt part, matched it, and flagged a 1 cm shift.
  `scripts/rebuild_check.py` was run on a copy of the same turret in a background Blender (4.5.10): 177 of 183
  objects matched at first; after the fixes it found, the saved file matched its rebuild in all 183 under several
  `PYTHONHASHSEED` values. The face order that varied between sessions was traced by hashing one part's face list
  after each build stage: the input to `bmesh.ops.bevel` was the same every time, its output order was not. That a
  set of BMesh elements is ordered by memory address is inferred, not traced.
- Measured modelling (`measured-modelling.md`): the method follows modding community advice. Measure renders with
  code, because model vision is too coarse. Review with a separate critic, because the builder grades its own work
  kindly. Make an orthographic turnaround up front. `scripts/ortho_measure.py` runs, all in a background Blender
  4.5.10:
  - Synthetic block with planted errors: the check found a barrel 30 cm short, a roof 10 cm low and an extra
    antenna, each with its part named; the sheet step found both planted art mistakes (a tower 10 cm wider in the
    back view, a tower top 25 cm off between front and side). Four 1 px = 1 cm views took about 6 s. A second run
    covered all six view sides, a top view drawn turned 90 degrees (`rotate`), `fit`, and loose annotation marks
    (dropped by `keep`).
  - The owner's generated turret art (front, side and top, with drop shadows and annotations) against a finished
    model, at 2 cm/px with the base excluded, in about 7 s: the source of the shadow, `shadow`, `exclude` and
    shared-parts notes. The side view was 23% off because of a departure the user had chosen (longer barrels).
    A fourth run added a rear view the generator drew a few degrees off-axis (96% match; the lean notes).
  - Landmarks on the synthetic block (moved hatch, long panel, decal quad inside a joined mesh, missing part) and
    on four details of the real rear view (a shared median offset of 12 cm sideways and 18 cm up; a panel object
    that included its frame came out 94 cm too tall).

### Warfare III and Keen's style

- Warfare III (1.211, game and ModSDK of 2026-11-16; issue #2, 2026-12-01): an AI-written survey of the game
  `Content`, the SDK `OriginalContent`, the decompiled 1.211 client against the 1.210.014 dedicated server, and the
  SEUT assets, plus a W3 flare launcher kitbash on SEUT 1.2.1 / Blender 4.5.10 (2026-11-17). Rechecked for this
  skill: VoidMaterial and the scratched, RustyMetal and WarningSignsEaster entries in the SDK `Materials.xml`; the
  clean textures stored under `PaintedMetalScratched_*` in the vanilla `CargoContainerSmall_LOD0.mwm`; LOD
  distance sets counted over the SDK model XMLs (the build-stage claim narrowed to 66 of 81 newer models); the
  `barrel` fallback in `MySmallMissileLauncher.LoadDummies`; `MyVisualAmmoComponent`,
  `MyMissileLauncherHatchComponent`, `MyMaintenancePanelComponent` and their entries in `EntityComponents.sbc` and
  `EntityContainers.sbc`; the inset flare launcher's dummies and the cargo port meshes by name in the SDK FBX
  files; SEUT 1.2.1 and 1.2.2 source for `determine_fbx_type`, Keep GLB Files and the import remap. The remap read
  showed that SEUT's Fix Scratched Materials setting and `.001` stripping explain the clean look of SEUT imports,
  and that the issue's "strip `.00N` before linking" is already done by SEUT's importer for library names. Taken
  from the issue as measured there: the VoidMaterial texture layout, the Atlas2 pixel diff, the icon counts and
  format, SE Icon Studio's options (read from its files, not run), and the Import Complete traps seen in the
  kitbash run.
- `keen-rules.json` rebuilt for 1.211 (2026-12-01): the file hashes in the decompiled game-code repo's
  `game_files.json` (one commit per game version) show 50 changed main models between 1.210.014 and 1.211.019. On
  the turrets only the base model, its LOD0 and its build stages changed; every subpart file is byte-identical and
  the base dummy names match the old SDK FBX. The ModSDK re-exported the FBX of 21 existing models (dated
  2026-11-16); of the 60 surveyed models only the large battery and the large conveyor junction are among them,
  and the turret FBX files are still the 2026-10-18 ones the surveys read. `scripts/keen_vanilla_rules.py`
  re-surveyed all 60 on Blender 5.3 (the first build ran on 4.5): classic-small came out identical in all 46
  checks, newer-large and newer-small within 0.0003, and classic-large moved in 16 checks. Rebuilt 2026-12-23 after two
  `keen_check.py` fixes (a decal's metal is the one right under it, not the whole face area's main one; the stretch rule
  goes by atlas piece, not by a 6:1 shape): only `line_variant`, `decal_variant` and `decal_stretch_ok` moved, Keen's
  own lines on newer large blocks from a median of 0.94 matching to 1.00.
- Plural `Constructions` (2026-12-01): Import Complete run on a scratch copy of the SDK `ArtilleryCannon` files in
  a background Blender 5.3 with SEUT 1.2.2-alpha.3, once as shipped and once with the stages renamed.

### Test cases

- Test cases `armor-cube-bevel-lods`, `beam-with-diagonal-brace` and `reference-blueprint-kitbash` (`evals/`): run
  by fresh agents reading only the skill, in the live Blender, with files and scene values checked afterwards
  (scene facts read back in Blender, `.mwm` contents searched byte-wise, the blueprint measured in pixels). All
  three passed every assertion; the gaps they reported became the multi-piece, collision, LOD, export, SBC,
  DLC-material, decal, detector and reference-measuring notes. Not run with a no-skill baseline. Case 3 was later
  loaded in game (`references/sources.md`, "Confirmed in game"); the kitbash import recipe was run on `CargoContainerSmall.FBX`
  (`references/kitbash/import.md`, "Raw import recipe, fallback") and the smooth-shading recipe in Blender 4.5.
