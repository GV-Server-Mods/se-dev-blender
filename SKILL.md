---
name: se-dev-seut
description: >-
  Use this skill whenever you model, set up, check, or export a Space Engineers (version 1) block, subpart, or
  prop in Blender with the Space Engineers Utilities (SEUT) addon: SEUT scene and collection setup, grid scale and
  bounding box, armor and functional block geometry, UV layout, reusing vanilla SE materials and texture atlases
  instead of baking new textures, collision (HKT) objects, LODs and build stages, mountpoints, mirroring,
  subpart and dummy empties, turret and weapon models (ConveyorSorter, WeaponCore, ToolCore), interaction
  highlights, emissive and paintable materials, and SEUT error codes (E0xx / W0xx). Also covers driving a live
  Blender 4.x or 5.x through a Blender MCP (Blender Lab's or a community one: execute_blender_code, look or
  scripts/views.py, get_scene_info): hard-surface modeling with
  bmesh and modifiers, working from reference images, and visual checking. Use it even when the user only says
  "make a block", "armor piece", "turret model", "SE model", "model this from the picture", "export to MWM",
  or "why does SEUT say E032", and not SEUT by name.
license: MIT
allowed-tools: Read
---

# SEUT block modeling (Space Engineers 1, Blender 4.x and 5.x)

SEUT turns a Blender scene into an `.mwm` model plus an SBC block definition. The game ignores Blender's
look: shape, UVs, material *name*, collision, bounding box and empties are what ship. Model for those.

Tags: **[HARD]** read in SEUT source, game code, docs or game files, or run, measured or seen and recorded.
**[SOFT]** inferred, or seen once without a check: verify before relying on it. **[owner]** what the user the
model was built for (the owner) saw in game or asked for.
Two setups were used: SEUT 1.2.1 on Blender 4.5.10 for most of the skill, and SEUT 1.2.2-alpha.3 on Blender 5.3
for a kitbashed block's edit and export (model, LODs, collision), `scripts/views.py`, Blender Lab's MCP, the Keen
style survey, boolean cutter UVs and Import Complete on a vanilla model. `references/sources.md` says what ran where.

Contents: Use these tools first; When something looks wrong in game; Workflow; Driving the live Blender (MCP);
Rules that fail silently or late;
Reusing SE textures; Decals before geometry (default); Interaction points highlight real geometry (default style);
Reference files.

## Use these tools first

The skill's scripts do its routine checks in one call and leave the scene as they found it. Reach for them before
an MCP's ready-made tools. Each script's docstring gives its exact call.

| Job | Tool | Instead of |
|---|---|---|
| See how a model looks after each change: any angle, close-up, low grazing view, wireframe | The MCP's own `look` where it has one, otherwise `scripts/views.py`: live through the MCP's code tool (sees unsaved edits) or in a background Blender (the saved file) | Blender Lab's `get_screenshot_of_*`, `render_viewport_to_path`, `render_thumbnail_to_path` |
| Render a block icon | `scripts/icon_render_bg.py`, background (`--subparts` for turrets, `--fit` to frame) | SEUT's `icon_render_preview`, which adds a window per render |
| Snap decals onto the game's vertex grid on a model past 2 m from its origin | `export_scenes.py` runs `scripts/decal_snap.py` in memory at every export; run it live only to look at the result | offsets set by hand |
| Find a decal piece by kind, shape or relief | `scripts/find_decal.py vent round`, plain Python | |
| Read an exported `.mwm`'s dummies: muzzles, detectors, subpart empties | `scripts/mwm_dummies.py`, plain Python | |
| Score each LOD switch at the size the game draws it | `scripts/lod_switch.py`, background | renders compared by eye |
| Export: build the export mesh in memory (triangles, no degenerate faces, decals snapped), check it, export, keep unchanged files, read it back; the .blend is never saved | `scripts/export_scenes.py`, a fresh background Blender per export (prep steps in `export_prep.py`) | `scene.export` on the .blend as modelled, or prep steps saved into it |
| Find faces an export lost, every scene and LOD; run it first when something looks wrong in game | `scripts/mwm_vs_blend.py`, background (reads `.mwm` with `mwm_mesh.py`) | rendering the .blend, which can look right while the export is not |
| Run many checks on one .blend without restarting Blender each time | `scripts/bg_worker.py` once as a background task, then `scripts/bw.py` per job | a fresh `blender -b` per check (about 45 s of startup each) |
| Rebuild a vanilla mesh an Exact boolean welded | `scripts/restore_cut_normals.py`, live | |
| Compare an export's normals with the vanilla model it came from | `scripts/mwm_normals_vs_vanilla.py`, plain Python | |
| Measure each blockout pass against straight-on reference views | `scripts/ortho_measure.py`, live or background | |
| Check a model against Keen's measured style | `scripts/keen_check.py`, background, on a copy of the .blend | |
| Rebuild Keen's style ranges after a game update | `scripts/keen_vanilla_rules.py`, plain Python | |
| Prove a scripted build repeats (drift check) | `scripts/rebuild_check.py`, background, on a copy of the .blend | |
| Map the pieces of a new or changed decal atlas | `scripts/extract_atlas_regions.py`, live; then `annotate_atlas.py`, plain Python with Pillow | |

A screenshot (`get_screenshot_of_area_as_image`, `get_screenshot_of_window_as_image`) shows the user's screen as it
is. Take one only to see what the user sees, never to check a model.

Live: `ns = {"__name__": "views"}; exec(open(r"<skill>/scripts/views.py").read(), ns)`, then
`result = ns["shoot"](r"<scratch>/v.png", collection="Main", views=["three_quarter", "graze"], size=512)`.
Background: `blender -b <file>.blend --python <skill>/scripts/<script>.py -- <args>`.

## When something looks wrong in game

The .blend can look right while its export is wrong, so read the export first [HARD, 2026-12-02: a dozen renders
of a correct .blend came before one readback found a face the exporter had half dropped]:
1. Read the user's screenshot: which part, which side, which way the camera looks.
2. Run `scripts/mwm_vs_blend.py` on the export folder. It lists every face a `.mwm` lacks, per scene and LOD.
3. With a clean readback, render that view with backface culling on
   (`scene.display.shading.show_backface_culling`): the game never draws a face from behind.
4. Undo an editor's work (cull, z-fight fix) only once the readback clears the export.

Give the user the cause in one line as soon as it is found.

## Workflow

0. **Is it installed?** If the user has no Blender, SEUT, Havok, ModSDK or converted textures yet, or an
   export fails on a path or tool, read `references/setup.md` first and walk them through only what is missing.
1. **Scene.** Create a Blender scene, set `scene.seut.sceneType = 'mainScene'`, `subtypeId`, `gridScale`
   (`'large'` or `'small'`), then `bpy.ops.scene.recreate_collections()`. Setting `subtypeId` renames the
   scene to match, so look the scene up again by its new name. Recipes: `references/bpy-recipes.md`.
2. **Size the block first.** Cell edge is 2.5 m (large) or 0.5 m (small) [HARD, `seut_bbox.py`].
   `bBox_X/Y/Z` are in cells. Origin is the block centre, so a 1x1x1 large block spans +-1.25 m.
   Keep the model in metres at export scale 1.0 unless the user says otherwise.
3. **Model into `Main (<SubtypeId>)`.** One top-level (unparented) object per exported collection
   [HARD, E031]; parent detail objects under it. Details: `references/modeling-rules.md`; for anything
   beyond a plain box, follow the stage order in `references/pipeline.md` and the design workflow in
   `references/design-detailing.md`, sized to Keen's measured style in `references/keen-style.md` so the block
   matches vanilla. **Kitbash first**:
   when a vanilla model has the part you need (crate frame, port, panel, handle), import it and reuse its
   meshes instead of rebuilding them; build from scratch only what no vanilla part covers, then bevel and
   smooth shade it. Import with SEUT's `scene.import` (`getattr(bpy.ops.scene, 'import')`), not the raw FBX
   importer; recipe and traps: `references/kitbash.md`.
3b. **Decal pass on every surface** (default, see "Decals before geometry"): before adding any flat 3D
   detail, propose decals from a contact sheet and use them; revisit plain faces at the end and offer more.
4. **UVs, then material.** Link a vanilla material from the SEUT material library and lay UVs onto its
   atlas. Do not bake. Details: `references/materials.md`.
5. **Collision** in `Collision - Main (...)`: at most 10 convex objects, inside the bounding box, rigid
   body shape Box / Sphere / Capsule / Cylinder / Convex Hull. `references/modeling-rules.md`.
6. **LODs and build stages** (`LOD1..3`, `BS1..3`), then mountpoints and mirroring if the block needs them,
   and a check of every interaction point (`references/pipeline.md`, stage 11).
7. **Check before export: a hard gate.** Export, or offer to, only once `references/pipeline.md` stages 10 and
   11 are done and logged and the checklist in `references/errors.md` passes [owner: an export offered before
   stage 10 shipped z-fighting its scan would have caught]. Most checklist failures are UVs, non-ASCII names,
   unapplied collision modifiers, or geometry outside the bounding box.
8. **Export** (`scene.export`) needs a saved .blend, a mod path and an `...\Models\...` export folder, and a
   3D viewport context override, through the MCP or from a background `blender -b` run that borrows the
   file's saved window (which leaves the user's open Blender alone). Run end to end on SEUT 1.2.1 (model, LODs,
   collision, SBC) and on SEUT 1.2.2-alpha.3 (model, LODs, collision); the exact recipe and its traps are in
   `references/bpy-recipes.md` ("Export through the MCP"). Export with `scripts/export_scenes.py` in a fresh
   background Blender: it builds the export mesh in memory, stops on any check, exports, puts back files whose
   only change is MwmBuilder's new 16-byte block, and reads the export back. The .blend keeps its faces as
   modelled, the way an artist keeps an editable source and builds the export mesh at export time. The export
   itself takes seconds; a slow round lost its time elsewhere. When files change that the user would not expect,
   say in one line which tool changed them. Only the user can load the result in game: give them in-game test
   steps.
   **Fast in-game loop** [HARD, owner]: for simple model and texture updates, no game restart is needed. In
   offline singleplayer open the admin Debug Draw menu (Alt+F11 on the owner's keys) and press "Reload
   models" or "Reload textures". Do a full game restart after changing subparts [owner: reload has failed
   to pick up subpart changes] or collision (rule below), and after any dummy change to a model file the game
   has already loaded, even when the meshes changed too [HARD, game code]: "Reload models" reloads only the
   render side (meshes, materials, section names), while the game keeps each model's dummies, with their
   `highlight` names and conveyor points, until it closes; on PC a world reload keeps them too. A model under a
   new file name loads fresh. A reload that shows old dummies, or a highlight that stays dark, is stale data,
   not a model fault [owner, 2026-11-17: a corrected port highlight stayed dark after a reload and lit up after
   a full restart].

## Driving the live Blender (MCP)

The user's real Blender session is the workspace, and every call changes their file. Work in small,
checkable steps and leave the scene tidy.

1. **Which MCP.** Two kinds connect to a live Blender, and everything here works with either [HARD, both used]:
   - **Blender Lab's MCP** (tools `mcp__Blender__*`; Blender 5.1 and later, blender.org/lab/mcp-server): run code
     with `execute_blender_code`, which returns `{status, result, stdout}`: assign return data to `result` as a dict
     (a list is refused); printed output comes back as `stdout` [HARD, run 2026-12-01].
     `execute_blender_code_for_cli` runs code on a saved .blend in a background Blender. It has no `look`.
   - **A community MCP** such as `mcp-for-blender` (Blender 3.0 and later, so the one for 4.x): `get_addon_status`,
     `get_scene_info`, `look`, and an `execute_blender_code` that returns what the code prints.
   Start with one short call that returns the Blender version, `bpy.data.filepath` and whether SEUT is loaded
   (`hasattr(bpy.types.Scene, "seut")`). Ask for facts with a short script that returns only the fields you need:
   it costs far fewer tokens than a whole-scene or hierarchy dump. Recipes here print, which works with both; with
   Blender Lab's MCP, `result = {...}` gives structured data. Calls that time out on an idle Blender:
   `references/errors.md`, "Calls time out though Blender is idle".
2. Plan from dimensions and the reference before writing geometry. With a picture, read
   `references/reference-images.md` first: extract proportions into a dimension table, then build to it.
   With straight-on views, measure every blockout pass and have a separate critic review it:
   `references/measured-modelling.md`. Before building a layout you read off a reference (seams, plate breaks,
   decal positions), draw it over an ortho render and get a yes first [owner]: `references/design-detailing.md`,
   step 2.
3. One change per script; print only what you need (names, counts, dimensions).
4. **Check after each meaningful change** with the first tool in "Use these tools first". The MCP's own `look`:
   `mode=angles` with `views` for shape, `shading=wireframe` for topology, `max_size` 400-512 for quick checks.
   `scripts/views.py` [HARD on Blender 5.3, live and background; SOFT on 4.x, written for it] tiles the
   views into one small PNG: `graze` (the low-angle view below), `camera` or any direction; solid, material,
   wireframe, xray or rendered shading; `center` with `distance` for close-ups.
   Compare with the reference, fix the largest difference first.
   For milestone and critic reviews, include a **low-angle / mount-face grazing view** (catches floating, sunken
   or overhanging parts) and a **wireframe shot** (catches intersecting geometry) alongside the 3/4 and close-up
   views (`design-detailing.md`, `measured-modelling.md`).
   `look`, `mode=angles` included, opens no new window in the Windows taskbar [owner: none seen over a session
   of angle checks]. The windows the owner minded were SEUT's icon previews (rule below) and the console window
   of `blender.exe` (launch with `blender-launcher.exe` instead: `references/errors.md`).
   LOD copies and collision sit on top of the Main model, so a bare `look` or render shows them stacked: check
   one collection at a time. For `look`, hide the others (`layer_collection.hide_viewport`) or offset the objects
   for a moment; `views.py` renders only the `collection` or `objects` you pass; for a render, hide the rest as in
   `references/bpy-recipes.md`, "Preview renders" [HARD].
5. Build new work in its own scene; do not delete or reshuffle the user's objects unless asked.
6. **Checkpoint before every risky edit** (reducing segments, deleting faces, moving or re-splitting parts,
   anything that rewrites existing meshes): commit the .blend if the folder is under git, otherwise
   `bpy.ops.wm.save_as_mainfile(filepath="<name>_before_<step>.blend", copy=True)` beside it. Then make the
   change, render and inspect it, and keep it or restore it. Restore one object by copying it back from the
   checkpoint with `bpy.data.libraries.load` (world matrix rules in `references/bpy-recipes.md`, "Moving parts
   between .blend files"), or the whole file by reopening the checkpoint. Blender's `.blend1` holds only the
   previous save, so it is no undo once you save again [HARD: a segment cut that looked wrong had to be
   rebuilt by hand because it was saved over].

Script hygiene:
- Look shader nodes up by `type`, never by name (names are localized). Read enum values from `bl_rna`
  instead of hardcoding them.
- Prefer `bmesh` and the data API; operators like `modifier_apply` need the object active and selected.
- After `bmesh.to_mesh`, call `bm.free()`; return to Object Mode before reading mesh data.
- Setting a name-synced property (SEUT SubtypeId) renames the datablock; look it up again by its new name.
- Apply scale before rigid bodies, mirror modifiers or normal edits. Switch scenes with
  `bpy.context.window.scene = sc`; `look` shows the active scene (`views.py` takes `scene=`).
- Never print a mesh's material list or every custom property of an imported FBX: tens of thousands of
  characters. Print counts, then a short slice.
- Send a long report to a file and search the file; a report cut to its first lines loses the totals at its end.
- Study vanilla imports in a throwaway scene, then delete the scene, objects, meshes, images and unused
  materials (materials only drop after their meshes are removed). Raw `bpy.ops.import_scene.fbx` makes
  thousands of junk material slots; SEUT's importer is cleaner.

Hard-surface build order and bmesh and modifier snippets: `references/hard-surface.md`.

Asset libraries (`search_assets`, `import_asset`) and generators (`generate_3d`: Tripo, Hunyuan3D, Hyper3D,
Meshy) are off until the user enables them, and generation can cost credit. Generated meshes are triangulated
with unique baked textures at arbitrary scale, so they do not fit SE's grid or shared atlases; use them as
shape reference at most, and ask before spending credit.

## Rules that fail silently or late

- **UV-less or all-at-(0,0) UVs crash the game** [HARD, E032/E042]. Every mesh needs a real UV map, and that
  includes collision meshes (a UV-less collision mesh gives E044 and no collision in the MWM).
- **A highlight detector must cover its whole mesh** [HARD, owner test]: the outline shows only while the
  reticle is inside the `detector_*` empty, so any part of the mesh outside it is dead. Size the empty from
  the mesh bounds (`references/interaction-highlights.md`, "Detector size").
- **Every name in a detector's `highlight` must be a `_section` mesh of the main model** [HARD, game code]: one
  missing name drops the outline for the whole list, while the conveyor or terminal still works. Name targets
  `<name>_section_<N>` and grep the exported `.mwm` for each name. `references/interaction-highlights.md`.
- **Decal materials (`DECAL_CUTOUT`: `Atlas*`, `ButtonsAtlas_*`, `Decals`, `Paneling*`, `TextAtlas*`) are for
  flat quads only** [HARD, seen in game]. On a 3D dome they render with broken transparency; keep each decal
  fully inside its flat face. `references/materials-catalog.md`.
- **The game rounds vertex positions, about 1 mm per whole metre from the model origin** [HARD,
  `VRage.Import.PositionPacker`; an exported `.mwm` matched it exactly]. Each vertex is stored as half floats times
  floor(max |x|, |y|, |z|), so 4 m out it lands on a 3.9 mm grid along its largest axis, 6 m out on 5.9 mm. A decal
  1.5 mm off a surface there rounds onto or behind it and vanishes or breaks into wedges [owner, in game]. On a model
  that reaches past 2 m, `scripts/export_scenes.py` runs `scripts/decal_snap.py` last, in memory, on Main, every
  LOD and every build stage. `references/bpy-recipes.md`, "Decal offset".
- **Shade curved parts smooth and bevel hard edges** [HARD, owner saw faceted cylinders]:
  `bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))` on every part. `references/modeling-rules.md`.
  Beside kitbashed vanilla parts, rebuild the normals by Keen's measured rule: `references/bpy-recipes.md`,
  "Matching vanilla shading".
- **The export splits n-gons into triangles and can lose part of a face** [HARD, `.mwm` read back, 2026-12-02]: a
  bevel strip with 12 corners, 8 of them in a line along one edge, reached the game as one real triangle and a fan
  of zero-area ones, so half of it was a hole; decimated LODs lost concave n-gons the same way. Split every exported,
  non-collision face into triangles in Blender before export, keeping each corner's normal
  (`scripts/triangulate.py`), then drop zero-area faces: `scripts/export_scenes.py` does both in memory, and reads
  the export back with `scripts/mwm_vs_blend.py`.
- **An Exact boolean welds the whole object it cuts** [HARD, measured on 16 exported models; owner saw the
  shading in game]: cutting a port into a kitbashed vanilla mesh merged every split vertex in it, and Keen's
  normals then read back up to 60 degrees off far from the cut (smeared bevels, odd wedges at the corners). After
  any cut, rebuild the mesh from the pre-cut checkpoint (`scripts/restore_cut_normals.py`) and check the export
  against vanilla (`scripts/mwm_normals_vs_vanilla.py`): `references/kitbash.md`, "Cutting into a vanilla mesh".
- **One zero normal darkens a whole material** [HARD, MwmBuilder's Assimp import read in its code; a turret's
  plinth frame drew near black in SE Icon Studio, 2026-12-02]: MwmBuilder loads the FBX with Assimp's
  `FindInvalidData`, which drops a material's whole normal array when one corner normal is zero and rebuilds it
  from the faces; about half came out pointing inward. A near-zero-area face or a zero-length edge (two vertices on
  one point, often left by face deletes or merges) gives that zero normal while the .blend looks right. Before
  export, `scripts/drop_degenerate.py` (run in memory by `export_scenes.py`) deletes faces under 1e-8 m² and
  merges the ends of edges under 1 µm, keeping the other corners' normals.
- **LOD meshes export with Blender's `.001` suffix in their section names** [HARD, SEUT 1.2.1 and 1.2.2]: a
  LOD copy of `Body_section01` is named `Body_section01.001`, and SEUT writes that name into the LOD's `.mwm`, so
  the section no longer matches the main model's. Export each LOD once with its section objects renamed to the
  base name and the clashing ones moved aside, then put the names back: `references/bpy-recipes.md` ("Export
  through the MCP"). Check the result with `grep -aoE '[A-Za-z0-9_]+_section(_?[0-9]+)?(\.[0-9]+)?' <lod>.mwm`.
- **A `detector_conveyor*` empty is also the conveyor connection point** [HARD, game code]: put it inside the
  cell whose face carries the port, offset from that cell's centre toward the neighbour; it need not reach the
  neighbour. `references/interaction-highlights.md`, "Conveyor connection points".
- **A port with no inventory behind it gets a bare connection point** [HARD, game code and vanilla models; look
  SOFT, owner]: an unlinked `detector_conveyorline_N` empty, as on vanilla conveyor junctions and tubes, links the
  line and draws nothing when aimed at; `detector_conveyor_N` opens the inventory and terminal. Give its shutter
  the `Conveyor_Yellow` material. `references/interaction-highlights.md`, "Conveyor connection points".
- **Linking a subpart scene from script can crash Blender** [SOFT, seen once on 4.5.10]: save first, set
  `linkSubpartInstances = False` on the main scene, make the subpart empty the active object, then set
  `empty.seut.linkedScene`. The add-dummy and add-subpart operators also leave the new empty unparented.
  `references/bpy-recipes.md` ("Subparts, dummies, mirroring and mountpoints from script").
- **Vanilla-type turret and door subparts face backward in game unless their scene content is turned 180
  degrees about Z** [HARD, SEUT export axes and game code that drops the subpart empty's rotation]. Turning the
  empty does not help. `references/modeling-rules.md` ("Which way a subpart faces").
- **Check every muzzle dummy against the system that fires the weapon** [HARD]: find out whether the block is a
  vanilla weapon or a WeaponCore one and point its `muzzle_*` empties for that system. Vanilla (`MyGunBase`, from
  `muzzleWorldMatrix.Forward`) and WeaponCore (`Dummies.cs`, `dummyMatrix.Forward`) both fire along the dummy's
  Forward, which is the empty's local +Y. Importing a vanilla model can turn its empties: Keen's flare launchers
  came into Blender with every muzzle a quarter turn about X, and the re-exported blocks fired up or down out of
  the block [owner, in game]. After export, compare each muzzle with the vanilla `.mwm` using `scripts/mwm_dummies.py`,
  turn wrong ones in their local frame, then restart the game.
- **Copy a live collection before looping over it** [HARD, three Blender 4.5.10 crashes]: `objs =
  list(col.all_objects)` before creating or removing data or changing visibility in the loop.
  `references/bpy-recipes.md`, "Moving parts between .blend files, LODs from script". At session start record
  `bpy.app.binary_path` and `bpy.data.filepath`; after a crash see `references/errors.md` ("When Blender
  crashes or the MCP connection drops").
- **Removing a mesh also deletes every object still using it** [HARD]: check `m.users == 0` first.
  `references/bpy-recipes.md`, "Moving parts between .blend files, LODs from script".
- **Render icons with `scripts/icon_render_bg.py` in a background Blender** [owner]: SEUT's `icon_render_preview`
  adds a window to the user's Blender per render. Subparts, Warfare III's full-colour icons and Keen's SE Icon
  Studio: `references/bpy-recipes.md`, "Icons".
- **On a file with several scenes, export each scene with `scene.export`, not `scene.export_all_scenes`, from
  script** [HARD, crashed Blender 4.5.10 twice with two scenes; worked with one].
  `references/bpy-recipes.md`, "import_complete and export_all_scenes".
- **A decal face whose corners all share one U (or one V) renders its normal map flipped** [HARD, seen on
  mitred seam tips]: the face has no tangent direction. Give every decal face real UV area in both directions.
  `references/atlas-regions.md` ("Joins and ends").
- **Panel seam grooves are lopsided, so a seam laid the other way round shows a jog** [HARD, read from the
  normal map; owner saw it where seams wrapped over an edge]: lay every seam strip by one direction rule for the
  whole model, and carry seams over edges onto the bevel instead of stopping them short. `references/atlas-regions.md`
  ("Groove direction", "Seams over edges and bevels").
- **Tiling texture scale depends on the kind of block**: armor-style blocks start at about 0.05 UV per metre
  [SOFT, extrapolated: `references/materials.md`], functional blocks at Keen's measured 0.40 [HARD:
  `references/keen-style.md`].
- **Re-exporting with `export_sbc_type = 'new'` writes `<SubtypeId>_1.sbc`** [HARD, SEUT source] instead of
  overwriting. Use `'new'` or `'update'` for the first export, then `'update'`.
  `references/bpy-recipes.md`, "Export through the MCP".
- **A component `Count` above 65,535 skips the whole mod at load** [HARD, `ushort` in game code; seen in game]:
  the error names some other file. Split big counts into several entries of the same subtype.
  `references/errors.md` ("Game load errors from the block SBC").
- **ASCII only** in SubtypeId, material and object names [HARD, E033] or no MWM is written.
- **Collision outside the bounding box** makes the game fall back to cube collision [HARD, wiki].
- **Concave collision** gets filled in by Havok; split it into convex pieces [HARD, wiki].
- **Collision shapes ignore rotation.** Apply transforms, then add the rigid body; redo it after any edit
  [HARD, wiki]. Collision loads at game start, so restart the game to see collision changes [SOFT, wiki;
  Workflow step 8].
- **Custom shader node trees are ignored** and flagged (E053). Appearance comes from texture files plus
  the SEUT technique and parameters only [HARD].
- **One collision model per block.** Separate Main and BS collision models misbehave [HARD, wiki].
- **Mountpoint areas** are axis aligned, unrotated, trimmed to the bounding box, and never diagonal [HARD].
- **Mirroring is rotation based**, 90-degree steps from Keen's fixed list; an asymmetric block needs a
  separate mirror-model scene [HARD, wiki].

## Reusing SE textures

Default to reusing existing SE textures rather than baking new ones. SEUT already ships 165 linkable
vanilla materials in `<SEUT Assets>\Materials\Materials.blend` (marked Vanilla, no new DDS files needed).
Pick a material from `references/vanilla-materials.md`, link it (`link=True`), and move UV islands over the
atlas region you want. A model that uses only vanilla textures ships no textures of its own.

## Decals before geometry (default)

**Every flat surface detail is a decal unless you can say why it cannot be.** Panel lines, weld lines, access
panels, hatches, vents and grilles, window plates, hinge panels, rivet and bolt rows, buttons, keypads, hazard
stripes, warning signs: reach for a vanilla `DECAL_CUTOUT` decal first, every time, and actively look for more
places a decal improves a plain surface; offer them unasked [owner: had to ask for decals again and again].
Large features can be decals too (big bay panels, X panels and corner vent plates on a flat face instead of
modelled recesses); how far to take that is the user's call, so ask.

1. **Propose before you model.** When a surface needs detail, crop the candidate atlas regions into a
   labelled contact sheet (normal-map relief preview, `references/atlas-regions.md` for the boxes), show it,
   and let the user pick with a multiple-choice prompt. Offer several options per surface, not one.
2. **Paint-colour panels first on painted surfaces.** `Atlas3_Colorable` (access panels, hinge panels, window
   plates, slatted vents, grilles, dimple plates), `Atlas4_Colorable` (thin panel lines and trim bands),
   `Atlas1Colorable` (plates, circuit schematic pieces) and `PanelingColorable` (panel seams) take the block's paint and get their relief from the normal map, so they read
   as real panels. Prefer them over the light-grey `Decals` sheet, which nearly vanishes on
   light paint.
3. **Signs and hazards at Keen's sizes** [HARD, measured on 40 newer vanilla models]. `Atlas2` warning signs and
   hazard marks, placed asymmetrically: text warning plates about 100-145 mm wide and pictogram triangles
   55-80 mm, the same real size on small grid (not scaled down), about 150 mm (up to 225) on blocks of 2x2 cells and
   up; stencil codes 20-35 mm tall. Count, placement and which sign fits which block: `references/keen-style.md`
   ("Signs and markings").
4. **Geometry only for silhouette, grazing light or collision.** Say which decal you rejected and why when you
   model a surface detail in 3D instead.

Decals cost almost nothing in triangles and keep blocks consistent with vanilla. Wrap them to curved surfaces
in narrow columns, mitre every seam join (T-joins end in a pointed tip, never square), and audit the seams you
inherit (another author's pass, kitbashed vanilla lines) the same way before adding your own [owner: had to ask for
it on an inherited deck; `references/atlas-regions.md`, "Inherited seams"], place bolts from one
written fastener plan, check text direction and obstruction with a render and a ray cast
(`references/bpy-recipes.md`, `references/design-detailing.md`).
Decal quads sit just off the surface (not coplanar) to avoid z-fighting: about 1.5 mm [owner: bolt decals at
3-4 mm looked like they floated in game]. Measure every decal's gap with a ray cast before export
(`references/bpy-recipes.md`, "Decal offset"); past 2 m from the origin the game's vertex rounding sets the real gap
(rule above). See `references/materials-catalog.md` for normals and DLC pitfalls.
**Lay layered decals side by side, not stacked.** Model decals are drawn with a depth test but no depth write,
and the depth pass skips them [HARD, `MyGBufferRenderPass.InitPartForDecal`, `MyDepthRenderPass`]. So where two
opaque decals overlap, the higher one does not win: draw order decides. Cut the lower piece round the upper one
instead: a plate with a round hole round a ring, a ring with a hole round a centre button, all at the same height.
(A ring 0.8 mm above a plate broke into wedges in game [owner]; the vertex rounding above caused that, and it still
did once the two lay side by side, until the decals were snapped.)

## Interaction points highlight real geometry (default style)

Terminals, inventories, keypads and conveyor ports get a detector empty linked to a separate mesh
(the screen panel, keypad or port frame), so aiming at them outlines that part instead of a bare box.
Model the part as its own object, then use `add_highlight_empty`. A conveyor port with no inventory behind it is
the exception: a bare connection point (rule above). Details and the vanilla small cargo container breakdown:
`references/interaction-highlights.md`.

## Reference files

| File | Read it when |
|---|---|
| `references/hard-surface.md` | building geometry: blockout, cuts, bevels, topology checks, bmesh snippets |
| `references/reference-images.md` | the user supplies a picture, blueprint or photo to match |
| `references/measured-modelling.md` | a blockout from straight-on views: signed-off reference sheet, silhouette and landmark (detail placement) check per pass (`scripts/ortho_measure.py`), separate critic |
| `references/bpy-recipes.md` | scripting scenes, collections, materials, collision, export, icons, shaped parts, bevels, decals and preview renders through the Blender MCP |
| `references/modeling-rules.md` | geometry, bevels and normals, collision, LOD, build stages, empties, mountpoints, mirroring |
| `references/materials.md` | picking or creating materials, texture types, techniques, atlas UV workflow |
| `references/setup.md` | the user has not installed Blender, SEUT, Havok or the ModSDK yet; first model; testing in game (credits Chipstix213's tutorial series) |
| `references/kitbash.md` | Reusing parts of vanilla models (crates, frames, ports, panels) instead of modelling them from scratch: import recipe |
| `references/atlas-regions.md` | UV-mapping a decal quad onto a specific piece of Atlas1-4, ButtonsAtlas, Decals or TextAtlas (UV boxes per piece); laying seams, joins and welds; finding a decal by kind, shape or relief (tags; `scripts/find_decal.py vent round`) |
| `references/materials-catalog.md` | choosing a material by behaviour: paintable, decal, or emissive and state-driven glow; emissive presets and colours |
| `references/vanilla-materials.md` | choosing one of the 165 vanilla materials by name |
| `references/block-scenes.md` | laying out Main, LODs, build stages and collision for a complete block; vanilla LOD distances |
| `references/doors-subparts.md` | doors, hatches or any block with animated subparts: scene setup, orientation quirk, advanced door SBC fields |
| `references/characters-and-animation.md` | a playable/NPC character, creature, or handheld weapon animation controller (outline only) |
| `references/weapons-turrets.md` | turrets, weapons or tools (ConveyorSorter, WeaponCore, ToolCore): block type, subpart tree, clearance, muzzle and camera dummies, config names, splitting into subpart scenes |
| `references/pipeline.md` | any build past a plain box: stage order and gates, builder scripts vs the .blend as source of truth, the freeze, telling the user where the job stands |
| `references/design-detailing.md` | designing and detailing any block: design doc, blockout, shaped parts, openings, equipment, bolts, wear, seams, decals, labels, review checks |
| `references/keen-style.md` | making a block look vanilla: Keen's measured sizes for chamfers, layers, surface layout, standard parts (ports, terminals, vents, hatches), panel lines, bolts, signs and materials, large and small grid, newer and classic style |
| `references/turret-design.md` | designing a turret or weapon's look on top of `design-detailing.md`: what the design doc adds, structure and moving parts, gun and muzzle, ammo path (the technical setup is in `weapons-turrets.md`) |
| `references/interaction-highlights.md` | any terminal, inventory, keypad, conveyor port or door interaction point |
| `references/errors.md` | any SEUT error or warning, and the pre-export checklist |
| `references/sources.md` | where each fact came from, what the owner confirmed in game, and what is still open |
