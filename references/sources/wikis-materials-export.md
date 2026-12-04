# Sources and verification status: Wikis and community advice; added later: materials, highlights, export

Part of `references/sources.md`, which lists the other parts.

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
  passes, walkaround video references, and `progress.html` milestone gallery (`references/live-blender.md`, `measured-modelling.md`,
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
- Port frame material: after the owner's sighting (`references/sources.md`, "Confirmed in game"), swapped to `PaintedMetal_Yellow` and
  re-exported (`references/kitbash/import.md`, "Raw import recipe, fallback"). Cause found on 2026-12-01 (`references/sources/subparts-shading-style.md`, "Warfare III and Keen's style").
- Grating and cockpit materials (2026-12-01): ModSDK `Materials.xml` for techniques and textures; the ADD maps
  read with Pillow (AO in the red channel, paint in alpha; channel meaning from `PixelUtilsMaterials.hlsli`).
- Paint on scratched metal (2026-12-01): `PixelUtilsMaterials.hlsli` (`RemoveMetalnessFromColoring`,
  `ColorizeGray`), `MyCubeBlock.UpdateVisual` (`MetalnessColorable` from armor skins), and SEUT's scratched and
  clean `PaintedMetal*Colorable` textures read with Pillow.
- Keen's style numbers (`keen-style.md`; panel line pieces and widths in `references/atlas-regions/seams.md`, "Panel lines"; sign
  sizes in `references/decals.md`): measured with headless Blender scripts on 60 vanilla models from the ModSDK (40 newer,
  DLC-era and recent, 20 classic), as the median across models with the middle range. A second agent re-measured
  every number with its own scripts.
- Boolean cutter UVs, rerun on Blender 5.3 (2026-12-01): a 2 m cube cut by a cylinder (Exact, Difference). With
  the cutter's UV map removed, all 33 wall and floor faces of the hole had every UV at (0, 0); with it kept, none
  did. The cutter-distance check in `references/bpy-recipes/shaped-parts.md`, "Booleans" (0.1 mm) picked out exactly those 33 faces. A UV map removed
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
- Reload scope (`references/export-and-test.md`): the Debug Draw "Reload models" button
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
  installed beside the first crate (`references/bpy-recipes/moving-parts.md`, "Moving parts between .blend files, LODs from script"). Two
  Blender crashes traced to iterating a live collection while mutating data (`Crate2.crash.txt`). Export log: 4
  identical-UV warnings, source not found.
- `scene.import_complete` and `scene.export_all_scenes` run on the crate 2 files (`references/bpy-recipes/moving-parts.md`, "`import_complete` and `export_all_scenes`"): import and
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
