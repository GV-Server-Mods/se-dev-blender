# Sources and verification status

Tags as in SKILL.md. "The owner" is the user the skill was built with, who loaded its test blocks in game.

## Contents
- Test setups
- Read in source or checked live
- Wikis, tutorials and community advice
- Added later, by topic
- Confirmed in game
- Not yet verified

## Test setups

- SEUT 1.2.1, Blender 4.5.10, SEUT assets 1.7.3: most recipes, the `evals/` test cases and the blocks the owner
  loaded in game.
- SEUT 1.2.1, Blender 5.2.1: `scripts/icon_render_bg.py` only, a one-off run outside the two main setups.
- SEUT 1.2.2-alpha.3, Blender 5.3: opening, editing and exporting a kitbashed block (model, LODs, collision) and
  base section names on the LODs (2026-11-26), export from a background Blender and the render that saves nothing
  (2026-11-29), `scripts/views.py` (2026-11-30), Import Complete with plural `Constructions`, the
  `keen_vanilla_rules.py` re-survey and the boolean cutter-UV rerun (2026-12-01), the export and check scripts
  (2026-12-02 and 03; "Export, import, SBC and LODs").
- MCPs: a community `mcp-for-blender` (Blender 4.5 and 5.3) and Blender Lab's MCP 1.0.3 (Blender 5.3).
- Game and ModSDK: the first surveys read the SDK files of 2026-10-18; the Warfare III notes and the rebuilt
  `keen-rules.json` read 1.211 (game and ModSDK of 2026-11-16).

## Read in source or checked live (SEUT 1.2.1, Blender 4.5.10, SEUT assets 1.7.3)

- Collection schema, LOD defaults (25 / 50 / 100), `recreate_collections` behaviour: `seut_collections.py`.
- Grid factors 2.5 m / 0.5 m, bounding box drawing: `seut_bbox.py`.
- Error and warning catalog: `seut_errors.py`.
- Scene rename on SubtypeId, linking vanilla materials, `is_vanilla` tags, 165 materials: tested in Blender.
- A 2.5 m bevelled test block with collision box built and rendered through the MCP.

## Wikis, tutorials and community advice

- Space Engineers wiki (spaceengineers.wiki.gg), fetched when the skill was first written (2026-10-31): SEUT
  overview, Main Panel reference, Material tutorial, Material Library tutorial, Shader Editor reference, Empty
  Properties reference, Collisions, Mountpoints and Mirroring tutorials, Materials reference.
- SEUT wiki hub (`Modding/Tools/Space_Engineers_Utilities`, Tutorials and Reference): all pages read except the
  three YouTube videos and the Planet Editor (planet modding, out of scope). Installation Guide, Addon Preferences,
  Notifications (overview and panel), and Add and Context Menu were read late and folded into `errors.md`,
  `setup.md` and `bpy-recipes.md`.
- Wiki Models reference (`spaceengineers.wiki.gg/wiki/Modding/Reference/Models`) and SEUT Interaction Highlights
  tutorial, fetched later: LOD, dummy, collision and highlight rules in `modeling-rules.md` and
  `interaction-highlights.md`. The wiki's "Advanced 3D Models" guide is only a pointer to the SEUT page; the
  official SE2 art guide was not used (different game).
- WeaponCore and ToolCore wiki pages (Ash-LikeSnow): Weapon Block Types, Minimal Configuration, Required Files,
  Definition Fields, Turret Fields, Example Turret Definition.
- Chipstix213's YouTube tutorial series (SEUT setup for Blender 3.0, The First Model, The Next Steps), supplied by
  the owner as auto-generated transcripts (speech-to-text errors likely, so only claims that make sense against
  the add-on or game data were kept): install order, first-model workflow, export size options, local test mod
  folder, world settings for fast testing, icon render mode, inventory through entity components. Credited in
  `README.md` and `references/setup.md`. SEUT's icon renderer then read in `seut_icon_render.py` and run on
  `S4Test`; this corrected the earlier claim that SEUT makes no icon. Entity component and container XML checked
  against the game's `EntityComponents.sbc` and `EntityContainers.sbc` (LockerRoom blocks).
- Chipstix213's Advanced Door (parts 1 and 2), Custom Character and weapon animation controller videos
  (auto-generated transcripts): `doors-subparts.md` and `characters-and-animation.md`. Advanced door fields
  checked in the decompiled `MyObjectBuilder_AdvancedDoorDefinition` / `MyAdvancedDoor` (opening fields, `IDs`
  syntax, subpart model loaded by name beside the main model, subpart physics from collision shapes; no vanilla
  advanced door exists in `CubeBlocks`); `E051` weight-painting groups and `rotate_character` found in the SEUT
  source. Ctrl+Alt+E in-game export tip: from the owner (credit in `README.md`, "Credits").
- Design style (now `design-detailing.md`): owner-supplied community ship-building advice, adapted, tagged SOFT,
  plus owner feedback from the gatling turret build. Turret-only points stay in `turret-design.md`. One user's
  personal style calls were later taken out again; where a choice is a matter of taste, the files now say to ask
  the user.
- Diagnostic 4-view render set (low-angle grounding + wireframe), critic minimum-flaw/9-of-10 gate on detail
  passes, walkaround video references, and `progress.html` milestone gallery (`SKILL.md`, `measured-modelling.md`,
  `design-detailing.md`, `reference-images.md`): adapted from Google AI Studio's *Building 3D Games and Procedural
  Worlds with Gemini 4 Argon* guide (2026-10-13), tagged `[SOFT]`.

## Added later, by topic

### Materials, textures and atlases

- Emissive mechanism and presets: `MyCubeBlock.cs`, block classes, `Content\Data\EmissiveColors.sbc`.
- Per-material paint and emissive coverage: measured from `<SEUT Assets>\Textures\Models` TIFs at 128 x 128.
- Armor UV density: measured (triangle UV area / world area) on ModSDK `OriginalContent` FBX files: `SquarePlate`
  0.141 UV/m, `ArmorCenter` 0.40 UV/m. `ArmorCenter` turned out not to be the armor cube's model (see
  `CubeBlocks_Armor.sbc`), so the 0.40 value was wrong to use for armor. The owner judged a probe at about 0.07
  UV/m (about 2x coarser than 0.145) "a tad" fine; the start value of about 0.05 UV/m is extrapolated from that
  [SOFT] (`materials.md`).
- Terminal texture layout: read from `terminal_panel_cm.TIF` in the SEUT assets.
- DLC material list: `asset_data.seut.is_dlc` read from `Materials.blend` with a background Blender (17 of 165).
- Decal technique counts: read from `Materials.blend`. X-panel relief: read from the Atlas3 normal map.
- Atlas region maps: `_alphamask` textures from the SEUT assets (`Textures\Models\Cubes`), segmented by
  `scripts/extract_atlas_regions.py`, labelled from `scripts/annotate_atlas.py` previews.
- Atlas sizes (2026-12-01): DDS headers in `Content\Textures\Models\Cubes`.
- Kitbash material bug: the first recipe lost per-face materials (owner screenshot of the all-yellow port); fixed
  and re-checked by counting faces per material on the re-imported port frame.
- Port frame material: after the owner's sighting (Confirmed in game), swapped to `PaintedMetal_Yellow` and
  re-exported (`kitbash.md`). Cause found on 2026-12-01 (Warfare III, below).
- Grating and cockpit materials (2026-12-01): ModSDK `Materials.xml` for techniques and textures; the ADD maps
  read with Pillow (AO in the red channel, paint in alpha; channel meaning from `PixelUtilsMaterials.hlsli`).
- Paint on scratched metal (2026-12-01): `PixelUtilsMaterials.hlsli` (`RemoveMetalnessFromColoring`,
  `ColorizeGray`), `MyCubeBlock.UpdateVisual` (`MetalnessColorable` from armor skins), and SEUT's scratched and
  clean `PaintedMetal*Colorable` textures read with Pillow.
- Keen's style numbers (`keen-style.md`; panel line pieces and widths in `atlas-regions.md`, "Panel lines"; sign
  sizes in SKILL.md): measured with headless Blender scripts on 60 vanilla models from the ModSDK (40 newer,
  DLC-era and recent, 20 classic), as the median across models with the middle range. A second agent re-measured
  every number with its own scripts.
- Boolean cutter UVs, rerun on Blender 5.3 (2026-12-01): a 2 m cube cut by a cylinder (Exact, Difference). With
  the cutter's UV map removed, all 33 wall and floor faces of the hole had every UV at (0, 0); with it kept, none
  did. The cutter-distance check in `bpy-recipes.md` (0.1 mm) picked out exactly those 33 faces. A UV map removed
  from Python needs `mesh.update()` before the cut, or the boolean still reads the cutter's old UVs.
- Materials with no textures (2026-12-01, issue #2 follow-up): `MyTextureStreamingManager.GetOrMakeTexture` and
  `MyFileTextureManager.GetTexture` / `ReturnDefaultTexture` read for empty names, and `MyGeneratedTextureManager`
  for the default colours. A stray in Keen's XML (`ZenUV_Generic_Material.002`) has only `Technique` MESH.

### Highlights, dummies and conveyors

- Highlights and Gatling turret structure: imported SDK FBX files into a throwaway scene.
- SEUT dummy and subpart presets: `empties` list in the add-on preferences module.
- Conveyor use: checked in code (`MyConveyorLine`, `MyUseObjectInventory`).
- Rebuilt antenna crate (`TestAntennaCrate`): kitbashed from `CargoContainerSmall.FBX`, exported with 11
  detectors, 5 collision shapes, LODs; warnings read from `TestAntennaCrate.mwm.log`. Debug-draw behaviour read in
  `MyDebugRenderComponentCubeBlock` / `MyDebugRenderComponentTerminal`.
- Highlight names (2026-12-01, issue #2): `MyHudSelectedObject` checks each `highlight` name against the main
  model's mesh sections and clears the list at the first miss; `MyHighlight.DrawRenderableComponent` draws from
  LOD 0 only. That SEUT appends `_section` when linking is read in `seut_empties.py`.
- The `highlight` key at export (2026-12-01): `seut_export_utils.py` `export_collection`,
  `seut_custom_fbx_exporter.py`, `seut_empties.py` `update_obj` and `seut_ot_add_highlight_empty.py`. That
  assigning `.obj` from Python fires `update_obj` is standard Blender behaviour, inferred, not run.
- Reload scope (SKILL.md, Workflow step 8): the Debug Draw "Reload models" button
  (`MyGuiScreenDebugOfficial.ReloadModels`) calls `MyRenderProxy.ReloadModels`, which rebuilds the render models
  only. `MySession` clears the game-side `MyModels` cache (dummies and their custom data) on unload only on
  memory-limited platforms or with `LimitNPCsOnLowMemory`, so on PC it lasts until the game closes.
- Conveyor endpoints (2026-12-01): `MyConveyorLine.GetBlockLinePositions`,
  `MyMultilineConveyorEndpoint.GetLinePositions` and `ConveyorLinePosition.GetConnectingPosition` (cell and
  direction of a port); vanilla dummy positions from the Dummies tag of `Conveyor.mwm`, `ConveyorTube.mwm`,
  `ConveyorTubeT.mwm` and `ConveyorTube3x.mwm`. The "overlap the neighbour's origin" wording comes from SEUT's
  `dummies.cfg` and `highlight_empties.cfg`, not from the game.
- Conveyor-only blocks (2026-12-01): the Dummies tags of the vanilla conveyor junction and tube models (only
  `detector_conveyorline_NNN`, no `highlight` data), `MyUseObjectsComponent.LoadDetectorsFromModel`,
  `MyUseObjectFactory.CreateUseObject` and the registered `[MyUseObject]` names, and MwmBuilder's
  `MyModelProcessor.CalculateMetadata` (strips `dummy_`).
- Turret camera dummy (2026-12-01): `MyLargeTurretBase.GetCameraDummy` and `GetViewMatrix`, the `CameraDummyName`
  default, the `muzzle_projectile` overrides in `CubeBlocks_Weapons.sbc` and `CubeBlocks_Warfare3.sbc`, vanilla
  `.mwm` Dummies tags and SEUT's `dummies.cfg`.

### Export, import, SBC and LODs

- LOD distances: SDK `OriginalContent` model XMLs. Vanilla `CargoContainerSmall` LODs read from the SDK (5 m
  near-full, 60 m 12-face box with a baked material).
- Export recipe and E044 cause: ran `scene.export` on a scratch mod folder with SEUT 1.2.1, Blender 4.5, read
  `*.mwm.log`, `seut_ot_export.py` and `seut_mwmbuilder.py`.
- Step 4 tests on scratch block `S4Test` (SEUT 1.2.1): MountPoints, BuildProgressModels, MirroringX/Y, `update`
  mode and the icon path read from the generated SBC; icon rendered and converted to DXT5 DDS.
- SEUT importer (`scene.import`, `seut_ot_import.py`) run on `CargoContainerSmall.FBX` into a throwaway scene and
  compared with the raw FBX import: object, slot and material counts, root scale, highlight links, per-face
  materials of the port frame, keypad frame, text banner and grey frame, and an unmodified export (W007 from
  cross-scene name clashes). This explains the owner's clean-vanilla observation.
- Small-grid scene exported twice on a scratch scene (default flags, then small flags) and the SBC read back;
  `mirror_apply` and `origin_to_selected` run on a scratch mesh.
- Second antenna crate `TestAntennaCrate2` rebuilt from SEUT's importer in a fresh .blend: custom parts, collision
  shapes and the tower terminal detector appended from the first crate, LOD1/LOD2 built by script, exported and
  installed beside the first crate (`bpy-recipes.md`, "Moving parts between .blend files, LODs from script"). Two
  Blender crashes traced to iterating a live collection while mutating data (`Crate2.crash.txt`). Export log: 4
  identical-UV warnings, source not found.
- `scene.import_complete` and `scene.export_all_scenes` run on the crate 2 files (`bpy-recipes.md`): import and
  size-identical round trip worked, `export_all_scenes` worked with one scene and crashed Blender twice with two
  (`Crate2.crash.txt`, depsgraph trace).
- `export_sbc_type` modes (2026-12-01): `seut_scene.py` (the enum, default `'update'`), `seut_ot_export.py`
  (`export_all`, and `export_sbc`: the fields `'update'` rewrites and the `_1` / `_2` suffix loop) and
  `seut_export_transparent_mat.py`.
- Grid passes and rescale factors (2026-12-01): `seut_scene.py` (`gridScale`, `export_largeGrid`,
  `export_smallGrid`, `export_medium_grid`), `seut_pt_toolbar.py`, `seut_ot_export.py` (per-pass factors and the
  path swap) and `seut_export_utils.py` (the factor applied once to the FBX matrix; XML `RescaleFactor` 1.0).
- Armor build stages (2026-12-01): `CubeBlocks_Armor.sbc`, `CubeBlocks_Armor_2.sbc`, `CubeBlocks_Armor_3.sbc` and
  `CubeBlocks_ArmorPanels.sbc`.
- Build stage collision (2026-12-01): SEUT 1.2.2-alpha.3 `seut_ot_export.py` (Main's `.hkt` copied to stages that
  have none) and `seut_ot_import_complete.py`; `MyCubeBlock.Init`, `MyEntity.ModelCollision` and
  `MyCubeBlockCollector.CollectBlock`; MD5 hashes of the SDK stage `.hkt` files against their main `.hkt` (2,305
  identical, 201 different, 42 with no main).
- Platform triangle counts (2026-12-01): counted in the SDK FBX polygon arrays and in the GLB index accessors SEUT
  left beside them; the two counts agree.
- Camera FOV (2026-12-01): `MyCamera` (the FOV passed as the y angle of the projection), `MyRender11` (stored in a
  field named `FovH`), `MyCommon.MoveToNextFrame` (LOD coefficient) and `MyConstants.FIELD_OF_VIEW_CONFIG_DEFAULT`.
- Export and check scripts (SEUT 1.2.2-alpha.3, Blender 5.3): `export_scenes.py` with `export_prep.py`,
  `triangulate.py`, `drop_degenerate.py` and `decal_snap.py` exported a 7-scene turret (31 models, 2026-12-02) and a
  4-scene one (19 models, 2026-12-03) from fresh background Blenders; the 16-byte put-back was found by byte compare.
  `mwm_vs_blend.py` with `mwm_mesh.py` read both back, and its axes per scene type match `mwm_dummies.py`'s (a
  keypad and its terminal detector on the same side). `bg_worker.py` with `bw.py` ran checks and renders on both
  files. `lod_switch.py` (2026-12-03) scored the 4-scene turret's 12 switches; with Workbench's outline and cavity
  on, a base scored 9.6% where the renders matched (0.0% with both off). Zero normals and the Assimp
  `FindInvalidData` path: MwmBuilder's import code, and a plinth frame that drew near black in SE Icon Studio.

### Subparts, turrets and doors

- Subpart, dummy, mirroring and mountpoint operators run from script on scratch scenes `SPTurret` and `SPBarrel`
  (`bpy-recipes.md`): operator parenting bug found in source and seen in the run; `linkedScene` update callback
  read in `seut_object.py`; Blender 4.5.10 crashed once when `linkedScene` was set while another object was active
  (owner supplied `ProbeExport.crash.txt`); the safe recipe then exported both scenes and the `subpart_Barrel`
  dummy with `file = SPBarrel` was found in the main `.mwm`; mirroring and mountpoint modes toggled and the SBC
  read back.
- Quick tools, build stage, mountpoint area edits and `update_subpart_instances` probed on `SPTurret`
  (`bpy-recipes.md`, "Quick tools"; the `update_subpart_instances` crash note is in "Subparts, dummies, mirroring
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
  reopening after the restart (`bpy-recipes.md`, "Icons"; `errors.md`). Blender crashed on the fourth render of a
  session in which every script rendered and then closed the preview window (access violation at address 0, no
  Blender frames in `%TEMP%\GatlingTurret.crash.txt`; cause unknown), so the owner chose to leave the windows open
  (2026-11-01).
- SE Icon Studio and the W3 icon style: from issue #2 (Warfare III, below). Owner, 2026-12-01: how Icon Studio
  renders turret and other animated subparts (`bpy-recipes.md`, "Icons").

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
  (`bpy-recipes.md`), fixed, and measured again, and the views were matched with a Workbench render from the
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
  checks, newer-large and newer-small within 0.0003, and classic-large moved in 16 checks.
- Plural `Constructions` (2026-12-01): Import Complete run on a scratch copy of the SDK `ArtilleryCannon` files in
  a background Blender 5.3 with SEUT 1.2.2-alpha.3, once as shipped and once with the stages renamed.

### Test cases

- Test cases `armor-cube-bevel-lods`, `beam-with-diagonal-brace` and `reference-blueprint-kitbash` (`evals/`): run
  by fresh agents reading only the skill, in the live Blender, with files and scene values checked afterwards
  (scene facts read back in Blender, `.mwm` contents searched byte-wise, the blueprint measured in pixels). All
  three passed every assertion; the gaps they reported became the multi-piece, collision, LOD, export, SBC,
  DLC-material, decal, detector and reference-measuring notes. Not run with a no-skill baseline. Case 3 was later
  loaded in game (Confirmed in game); the kitbash import recipe was run on `CargoContainerSmall.FBX`
  (`references/kitbash.md`) and the smooth-shading recipe in Blender 4.5.

## Confirmed in game

Other owner sightings are tagged [owner] where they are used.

- Probe cube: the exported mod loads with no mod errors, the highlight outlines the linked mesh, a 2.5 m
  collision box matches the model, paint and vanilla materials work, the keypad panel maps correctly, and
  `IsAirTight` in the SBC clears the BuildInfo hint.
- Highlight detector coverage: aiming outside the empty gives no outline.
- Case 3 (`reference-blueprint-kitbash`): the terminal highlight is correct, and the X-panel relief matches the
  in-game screenshot.
- Port frame material: the vanilla yellow frame showed clean and the kitbashed one had scratched edges.
- Crate 2 (SEUT importer, LODs by script, SEUT-rendered icon): clean vanilla materials, highlights, conveyor and
  terminal use, collision, the 11 dummies after a full restart, LOD switching, the icon. LOD levels: a hand-built
  LOD must keep every material of Main, including the vanilla `detector_*` meshes. The first LODs lost the yellow
  conveyor-port frames at 50 m. A first guess blamed `Decals` faces lost to a global decimate, but a rebuild with
  decals protected still lost them: every `detector_*` mesh, which carries the port frames and keypads, had been
  left out of both LODs. With them included the LODs looked right. The light-blue silhouette seen beyond LOD2 was
  only the time of day and lighting changing, not a model stage.
- Reload against restart (2026-11-17): a conveyor port's corrected `highlight` name stayed dark after a model
  reload and lit up after a full restart.
- Gatling turret (a vanilla `LargeMissileTurret` type driven by WeaponCore; azimuth, elevation and spinning barrel
  subparts, two LODs per scene): it places and mounts, builds through its three stages, and tracks and fires with
  the subpart facing and dummies set up as in `weapons-turrets.md`.

## Not yet verified

- In-game checks still open: a turret run by the game's own turret code without WeaponCore (its aiming, barrel
  and muzzle dummies, manual-control camera), subpart facing on a WeaponCore `ConveyorSorter` turret, and
  mirroring. Each matters only when a block of that kind is built. Turret details: `weapons-turrets.md`,
  "Unverified".
- Advanced doors and custom characters: the notes come from the videos and code reads; none was built or loaded
  in game.
- The large twin-barrel turret: its planning, roof-part and shading notes come from Blender work, and the turret
  has not been loaded in game.
- Paint over scratched metal: the source says scratches with metalness 0.7 or more stay bare under paint
  (`materials-catalog.md`); the owner's no-wear sighting may come from the clean material SEUT's importer swaps in.
  Re-test with a part freshly linked to SEUT's `PaintedMetalScratched_Colorable`.
- The structural platform conveyor's model was not found, so its dummies are unchecked.
- Atlas region names: every atlas was re-catalogued at full resolution and its boxes and groupings checked against
  owner markup, but the piece names were read by eye; the X-panel triangle depths come from edge steepness in the
  normal map.
- Dummy and subpart presets other than the vanilla-type turret names the gatling used; ToolCore subparts.
- On SEUT 1.2.2-alpha / Blender 5.x, the recipes not in "Test setups" above: subparts, dummies, mirroring and
  mountpoints from script, the quick tools, SEUT's own icon renderer, `export_all_scenes` and the raw FBX import
  recipe (`kitbash.md`).
- `views.py` on Blender 4.x; `scripts/ortho_measure.py` through the live Blender (only background runs so far); a
  community MCP on Blender 5.x beyond the port timeouts in `errors.md`.
- Warfare III items (issue #2): SE Icon Studio was not run by an agent, only by the owner (its user-data path,
  render folder, mod output and capture size are unconfirmed, and no headless mode was found); the Atlas2 changes
  come from a pixel diff, not the game; VoidMaterial's purpose is read from its texture and the copied-material
  route for it is not run. The maintenance panel frames and the look of a material with no textures are code
  reads, not seen in game.
