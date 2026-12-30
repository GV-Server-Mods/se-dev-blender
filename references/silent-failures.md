# Rules that fail silently or late

Each rule here breaks a block without an error at export, or shows only in game. Read the list at a glance
at the start of every modelling, checking or export task (most rules bite while modelling) and the rules below, with their evidence and
fix, before the first export. Tags as in SKILL.md.

## At a glance

- **UVs**: every mesh, collision included, needs a real UV map; none or all at (0,0) crashes the game (E032/E042).
- **ASCII only** in SubtypeId, material and object names (E033), or no MWM is written.
- **Highlights**: a `detector_*` empty must cover its whole mesh, and every name in its `highlight` must be a
  `_section` mesh of the main model, or the outline drops.
- **Conveyor ports**: a `detector_conveyor*` empty is also the connection point; a port with no inventory behind
  it gets a bare `detector_conveyorline_N`.
- **Decal materials** (`DECAL_CUTOUT`) go on flat quads only, each fully inside its face.
- **Vertex rounding**: the game stores positions on a grid of about 1 mm per metre from the origin; past 2 m,
  decals need snapping (`scripts/export_scenes.py` does it), and solid faces a full grid step between them.
- **Shading**: shade curved parts smooth and bevel hard edges; beside kitbashed parts, rebuild normals by Keen's rule.
- **N-gons and degenerate faces**: triangulate before export and drop zero-area faces and zero-length edges;
  one zero normal darkens a whole material (`scripts/export_scenes.py` does both).
- **Exact booleans** weld the whole object they cut: rebuild a cut vanilla mesh from its pre-cut checkpoint.
- **LOD section names** export with Blender's `.001` suffix: rename them for each LOD export.
- **Subparts**: vanilla-type turret and door subpart content turns 180 degrees about Z, and so does a vanilla-type
  turret's azimuth empty in the main scene, or the placement ghost faces backward; linking a subpart scene
  from script can crash Blender (save first).
- **Muzzles** fire along the dummy's local +Y in vanilla and WeaponCore; imports can turn them. Compare with
  vanilla after export.
- **Blender crashes**: copy a live collection to a list before looping over it; removing a mesh deletes every
  object using it; export several scenes one by one, not with `export_all_scenes`.
- **Decal UVs**: a decal face needs UV area in both directions; lay every seam strip by one direction rule.
- **SBC**: re-exporting with `export_sbc_type = 'new'` writes `<SubtypeId>_1.sbc`; a component `Count` above
  65,535 skips the whole mod.
- **Collision**: stays inside the bounding box, convex pieces only, transforms applied before the rigid body,
  one collision model per block; restart the game to see a change.
- **Materials**: custom shader node trees are ignored (E053); tiling scale starts near 0.05 UV per metre on
  armor-style blocks and 0.40 on functional ones.
- **Mountpoints** are axis aligned and trimmed to the bounding box; **mirroring** takes 90-degree steps, and an
  asymmetric block needs a mirror-model scene.
- **Icons in Blender** (after SE Icon Studio fails): render them with `scripts/icon_render_bg.py` (full colour by default; `--blue` for legacy blue-grey), not SEUT's preview, which opens a window per render.

## The rules

- **UV-less or all-at-(0,0) UVs crash the game** [HARD, E032/E042]. Every mesh needs a real UV map, and that
  includes collision meshes (a UV-less collision mesh gives E044 and no collision in the MWM).
- **A highlight detector must cover its whole mesh** [HARD, owner test]: the outline shows only while the
  reticle is inside the `detector_*` empty, so any part of the mesh outside it is dead. Size the empty from
  the mesh bounds (`references/interaction-highlights.md`, "Detector size").
- **Every name in a detector's `highlight` must be a `_section` mesh of the main model** [HARD, game code]: one
  missing name drops the outline for the whole list, while the conveyor or terminal still works. Name targets
  `<name>_section_<N>` and grep the exported `.mwm` for each name. `references/interaction-highlights/build-steps.md`, "Build steps".
- **Decal materials (`DECAL_CUTOUT`: `Atlas*`, `ButtonsAtlas_*`, `Decals`, `Paneling*`, `TextAtlas*`) are for
  flat quads only** [HARD, seen in game]. On a 3D dome they render with broken transparency; keep each decal
  fully inside its flat face. `references/materials-catalog/paint-decal-dlc.md`, "Decal families".
- **The game rounds vertex positions, about 1 mm per whole metre from the model origin** [HARD,
  `VRage.Import.PositionPacker`; an exported `.mwm` matched it exactly]. Each vertex is stored as half floats times
  floor(max |x|, |y|, |z|), so 4 m out it lands on a 3.9 mm grid along its largest axis, 6 m out on 5.9 mm. A decal
  1.5 mm off a surface there can round behind it and vanish up close or break into wedges [owner, in game]. On a model
  that reaches past 2 m, `scripts/export_scenes.py` runs `scripts/decal_snap.py` last, in memory, on Main, every
  LOD and every build stage. `references/bpy-recipes/decals.md`, "Decal offset". That puts decals up to a whole step
  off, which reads as floating on flat sides: `references/decals.md`, "Flush or a storage step off". A turret split into subpart
  scenes gets its own grid per subpart origin: put the origin near the decals,
  `references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart scenes", step 9.
  **Solid faces need a full grid step between them too** [HARD, same code; measured on a 17.5 m block]: two
  parallel faces of different solids flicker unless they sit at least floor(largest coordinate in metres) / 1024
  apart, so 6 mm at 6 m and 8 mm at 8 m; 2.5 mm can round away past 3 m. That step is the least that keeps them
  apart, not the gap you get: rounding can take one whole step off the gap you model, so model the gap you want plus one
  step. Pairs 2.2 mm apart came out 1.0 to 1.5 mm apart at 1.5 m, 148 of 194 on one model [HARD, measured in the `.mwm`]. A decal that crosses the edge of a raised
  face goes one step above the decals lying wholly on it. Separating every pair by one step cut that block's
  overlapping faces from 272 to 31, and its platform's from 498 to 0.
  **A narrow bevel far out dents where a trim or boolean put a point part of the way across it** [HARD, computed with
  the game's packing: up to 4.1 mm on a 14 mm bevel at 6.25 m, 2.1 mm at 3.2 m], and the dent renders as dark streaks
  [SOFT, one model]. Move such points onto the bevel's edges and drop the triangle that collapses. Two more causes of
  streaks there: tilted corner normals, which `scripts/shading_check.py` skips on faces of 0.01 m² or less [HARD], so
  give the bevel its own flat normals; and UVs far from 0, which are half floats too [HARD]: at U 2.87 they step by
  0.002, about 3 steps across 14 mm at 0.40 UV per metre, so shift the island near 0. When a script moves vertices, copy
  `corner_normals` first: custom normals follow the moved faces [HARD, run].
- **Shade curved parts smooth and bevel hard edges** [HARD, owner saw faceted cylinders]:
  `bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))` on every part. `references/modeling-rules.md`.
  Beside kitbashed vanilla parts, rebuild the normals by Keen's measured rule: `references/bpy-recipes/bevels-shading.md`,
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
  base name and the clashing ones moved aside, then put the names back: `references/bpy-recipes/export.md` ("Export
  through the MCP", "Base section names on the LODs"). Check the result with `grep -aoE '[A-Za-z0-9_]+_section(_?[0-9]+)?(\.[0-9]+)?' <lod>.mwm`.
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
  `references/bpy-recipes/subparts.md` ("Subparts, dummies, mirroring and mountpoints from script").
- **Vanilla-type turret and door subparts face backward in game unless their scene content is turned 180
  degrees about Z** [HARD, SEUT export axes and game code that drops the subpart empty's rotation]. Turning the
  empty does not help the placed block. The placement ghost keeps it, though: turn a vanilla-type turret's
  azimuth empty in the main scene 180 degrees about Z too, or the ghost faces backward.
  `references/modeling-rules.md` ("Which way a subpart faces").
- **Check every muzzle dummy against the system that fires the weapon** [HARD]: find out whether the block is a
  vanilla weapon or a WeaponCore one and point its `muzzle_*` empties for that system. Vanilla (`MyGunBase`, from
  `muzzleWorldMatrix.Forward`) and WeaponCore (`Dummies.cs`, `dummyMatrix.Forward`) both fire along the dummy's
  Forward, which is the empty's local +Y. Importing a vanilla model can turn its empties: Keen's flare launchers
  came into Blender with every muzzle a quarter turn about X, and the re-exported blocks fired up or down out of
  the block [owner, in game]. After export, compare each muzzle with the vanilla `.mwm` using `scripts/mwm_dummies.py`,
  turn wrong ones in their local frame, then restart the game.
- **Copy a live collection before looping over it** [HARD, three Blender 4.5.10 crashes]: `objs =
  list(col.all_objects)` before creating or removing data or changing visibility in the loop.
  `references/bpy-recipes/moving-parts.md`, "Moving parts between .blend files, LODs from script". At session start record
  `bpy.app.binary_path` and `bpy.data.filepath`; after a crash see `references/errors.md` ("When Blender
  crashes or the MCP connection drops").
- **Removing a mesh also deletes every object still using it** [HARD]: check `m.users == 0` first.
  `references/bpy-recipes/moving-parts.md`, "Moving parts between .blend files, LODs from script".
- **Render icons in Blender with `scripts/icon_render_bg.py` in a background Blender** [owner]: SEUT's
  `icon_render_preview` adds a window to the user's Blender per render. Keen's SE Icon Studio comes first;
  `icon_render_bg.py` defaults to Warfare III full colour (`--blue` for legacy blue-grey, or follow the user's
  preferred style). Subparts and icon styles: `references/bpy-recipes/icons.md`, "Icons".
- **On a file with several scenes, export each scene with `scene.export`, not `scene.export_all_scenes`, from
  script** [HARD, crashed Blender 4.5.10 twice with two scenes; worked with one].
  `references/bpy-recipes/moving-parts.md`, "import_complete and export_all_scenes".
- **A decal face whose corners all share one U (or one V) renders its normal map flipped** [HARD, seen on
  mitred seam tips]: the face has no tangent direction. Give every decal face real UV area in both directions.
  `references/atlas-regions/seams.md` ("Joins and ends").
- **Panel seam grooves are lopsided, so a seam laid the other way round shows a jog** [HARD, read from the
  normal map; owner saw it where seams wrapped over an edge]: lay every seam strip by one direction rule for the
  whole model (`references/atlas-regions/seams.md`, "Groove direction"), and carry seams over edges onto the bevel instead
  of stopping them short (`references/atlas-regions/seams-over-bends.md`).
- **Tiling texture scale depends on the kind of block**: armor-style blocks start at about 0.05 UV per metre
  [SOFT, extrapolated: `references/materials.md`], functional blocks at Keen's measured 0.40 [HARD:
  `references/keen-style/materials.md`, "Material shares and mapping"].
- **Re-exporting with `export_sbc_type = 'new'` writes `<SubtypeId>_1.sbc`** [HARD, SEUT source] instead of
  overwriting. Use `'new'` or `'update'` for the first export, then `'update'`.
  `references/bpy-recipes/export.md`, "Export through the MCP".
- **A component `Count` above 65,535 skips the whole mod at load** [HARD, `ushort` in game code; seen in game]:
  the error names some other file. Split big counts into several entries of the same subtype.
  `references/errors.md` ("Game load errors from the block SBC").
- **ASCII only** in SubtypeId, material and object names [HARD, E033] or no MWM is written.
- **Collision outside the bounding box** makes the game fall back to cube collision [HARD, wiki].
- **Concave collision** gets filled in by Havok; split it into convex pieces [HARD, wiki].
- **Collision shapes ignore rotation.** Apply transforms, then add the rigid body; redo it after any edit
  [HARD, wiki]. Collision loads at game start, so restart the game to see collision changes [SOFT, wiki;
  `references/export-and-test.md`].
- **Custom shader node trees are ignored** and flagged (E053). Appearance comes from texture files plus
  the SEUT technique and parameters only [HARD].
- **One collision model per block.** Separate Main and BS collision models misbehave [HARD, wiki].
- **Mountpoint areas** are axis aligned, unrotated, trimmed to the bounding box, and never diagonal [HARD].
- **Mirroring is rotation based**, 90-degree steps from Keen's fixed list; an asymmetric block needs a
  separate mirror-model scene [HARD, wiki].
