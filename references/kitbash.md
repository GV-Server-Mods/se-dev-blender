# Kitbash from vanilla models first

When a block should look like a vanilla one (a cargo-style crate, a conveyor frame, a terminal panel, a
door, an armor edge), start from the vanilla model's own parts instead of modelling similar shapes from
scratch. Three reasons [owner]: the parts already carry Keen's bevels, UV density, material choices and
shading; it takes far fewer agent steps than rebuilding them; and the result matches the game's look without
effort. Model from scratch only for shapes that no vanilla part covers. Tags as in SKILL.md.

Take what the block needs. For a new block, copy the pieces you need (frame corners, port frame, terminal
panel, handle) and leave the rest; for a variant of a vanilla block, Import Complete
(`references/kitbash/import.md`, "Import Complete on a vanilla model") brings in the whole model with its LODs and stages to cut down. Vanilla models are Keen's assets, so for a mod
that is shared or published, ask the user first whether reusing them is fine.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/kitbash.md` (this index) | Where the parts are; Kitbash rules (Decals on a stretched part, Cutting into a vanilla mesh, Kitbashed shells are open where the vanilla walls hid them, LODs and build stages from vanilla's own files, Armor skins on kitbashed parts) |
| `references/kitbash/import.md` | Preferred import: SEUT's own importer; Import Complete on a vanilla model; Raw import recipe, fallback; Gotchas from the rebuilt antenna crate |

## Where the parts are

`<ModSDK>\OriginalContent\Models\Cubes\large\*.FBX` and `...\small\*.FBX`, each with an `.xml` that lists
the materials and LODs (`C:\Program Files (x86)\Steam\steamapps\common\SpaceEngineersModSDK` on a Steam
install). Find the model a block uses by looking up its SubtypeId in `Content\Data\CubeBlocks\*.sbc` and
reading `<Model>`. Do not guess from the block's name (`ArmorCenter` is not the armor cube).
`CargoContainerSmall` has 55 meshes and 12 empties under one root, about 2.49 m across: six
`LargeConveyorFrame_00n` corner/frame meshes, six `detector_conveyor_section_00n` port frames, six
`detector_terminal_section_00n` panels, and the rest. Read `interaction-highlights.md` for its detectors.
`CargoContainerLarge` (the large-grid large container, 3x3x3 cells) has the same kit at a bigger size [HARD,
names read from the FBX]: the root, six `LargeConveyorFrame` meshes, six `detector_conveyor_section` port frames,
six `DoorTerminalFrame` keypad frames, six `detector_terminal_section` panels, eight `airtight_edge` pieces,
three `Line` meshes, `Protection_Bars` and `metal_pipe`. Its `_LOD1..3.fbx` and
`CargoContainerLargeConstruction_1..3.FBX` beside it are ready starting points for the LODs and build stages
of a block kitbashed from it ("LODs and build stages from vanilla's own files").

**Conveyor port donors** [HARD, names read from the SDK FBX files]: in every cargo container each port is its own mesh
with its `detector_conveyor*` empty beside it: `detector_conveyor_section_NNN` for a large port,
`detector_conveyor_small_section_NNN` for a small one (the small-grid medium and large containers have both). The
LOD1 files keep the port meshes too, so a kitbashed port can take its LOD1 from the same container. The large-grid large container keeps them in LOD2 as well; every other LOD drops them.

Another source: you can export a grid from the game itself, including modded blocks [owner tip; credits in
README, "Credits"]. Face the grid in game and press Ctrl+Alt+E. The warning says modded blocks cannot
be exported, but they can. The files land in a `SpaceEngineers_ExportedModels` folder on the desktop, and the
export is an OBJ with an MTL and PNG textures that have the paint baked in, UVs but no normals and no LODs
[HARD, `MyCubeGrid.cs:14254-14560`]. Import it with Blender's OBJ importer, then give it vanilla materials.

`scripts/mwm_mesh.py` misreads mod `.mwm` files older than version 1157001: they hold 28 more bytes per material, and
before 1068001 no user data block [HARD, both read in two modded planes].

## Kitbash rules

- Take the shell parts first (frames, corners, bevelled edge pieces, port frames, panels, handles), then
  add only what the design needs on top. Keep the vanilla part's materials and UVs as they are.
- Scale a vanilla part only when it must fit a different size, and keep the scale uniform so bevels and
  UV density stay consistent. To make a part longer or wider (a frame beam spanning more cells), cut it
  across its straight middle and move the vertices on one side of the cut; the ends, bevels and texture scale
  stay as Keen made them. The stretched faces stretch their texture with them: refit their UVs
  (`references/bpy-recipes/shaped-parts.md`, "Moving vertices of a textured part"), and stretch its decals as in "Decals on a stretched
  part" below.
- Taking parts from another .blend (your own earlier model included): append them as in
  `references/bpy-recipes/moving-parts.md`, "Appending parts", or they land in the wrong place with no error.
- The vanilla parts bring their own bevels and smooth shading. Anything you add yourself must be bevelled
  and smooth shaded the same way (`modeling-rules.md`, "Geometry and shading"; normals that match theirs:
  `references/bpy-recipes/bevels-shading.md`, "Matching vanilla shading"), or it will look like a different game next to them.
- Vanilla detector empties and their linked meshes come along with the container parts. Keep the pairs
  together, rename them to unused indices, and check each empty covers its mesh
  (`interaction-highlights.md`, "Detector size").
- State in the report which vanilla parts were reused and which shapes had to be built new.

### Decals on a stretched part

[HARD, owner marked the faults on a render] Keen's frame lines are often joined into one piece (a side, a
chamfer and a corner), so moving each connected decal piece whole breaks the frame where the plate stretches.
Stretch line decals vertex by vertex, with the same cut as the plate, and put the cut where only straight lines
along the stretch cross it, never through a chamfer line (check that every outline edge crossing the cut runs
along the stretch). Move vents, bolts and plates whole. Those by the part's root, where it meets the beam it
hangs from, keep vanilla's place. Those by the free edge move with that edge.

### Cutting into a vanilla mesh

[HARD, measured on 16 exported flare launcher models and their LODs; the owner saw the shading in game] The
Exact boolean solver merges every vertex that shares a position across the whole object, not just near the cut.
A port cut into Keen's large flare launcher changed 4 faces, but its mesh went from 4,723 vertices to 1,532 and
lost its `sharp_edge` attribute. Custom normals are stored once per smooth fan (`references/bpy-recipes/bevels-shading.md`, "Custom normals are stored once per smooth fan"), so after the
weld Blender read Keen's normals against the new fans: a median 14 degrees off, up to 61, over the whole model.
In game the bevels looked smoothed over, with odd trapezoids of light at the corners. `remove_doubles` over the
whole mesh welds it the same way, so run it only on geometry you built (`hard-surface.md`). So:

- Save a checkpoint before the cut and compare the object's vertex count after it. A drop means it welded.
- Then rebuild the mesh with `scripts/restore_cut_normals.py`: it takes the pre-cut copy (Keen's faces, split
  vertices and normals), swaps in only the faces the cut changed, and sets every corner normal. Kept faces get
  their pre-cut normal. A new face gets the pre-cut normal where it lies, interpolated on the pre-cut triangle
  under it. This brought all 16 models back to Keen's shading, with the dummies unchanged [owner: looked right
  in game after a Debug Draw "Reload models"].
- Check the export against the vanilla model with `scripts/mwm_normals_vs_vanilla.py`. An untouched vanilla
  mesh reads 0 vertices over 5 degrees, with a maximum of about 1.4 from the normal packing. The welded
  launcher read 3,585.
- A cutter with no UVs leaves zero-area UVs on the cut walls: unwrap it first, or delete the walls the fitted part
  hides (`references/bpy-recipes/shaped-parts.md`, "Booleans").
- **Rendering a vanilla `.mwm` for reference: push its decals out first.** Keen's decals lie level with the hull once
  the positions are rounded (95 to 100% of them within 0.3 mm on the railgun and the refinery [HARD, measured]). The game
  draws them over it, but Blender loses them, so a panel full of lines looks plain [owner: "disappearing seams in your images that I can
  see just fine in-game"]. Move the faces of DECAL-technique parts 4 mm out along their normals to look at them; when kitbashing them, lay them
  back 1.5 mm off the metal before scaling or export.
- Possibly simpler, not yet run [SOFT]: boolean only a separated copy of the faces the cutter touches and put
  the result back as its own island. Keen's meshes are split along every hard edge, so an island is fine. The
  copy's normals still need setting as above, since the boolean welds them too.

### Kitbashed shells are open where the vanilla walls hid them

[HARD, owner saw daylight in game] Frames, edge beams and corner pieces used without their container's walls
leave gaps behind them, and the game draws no back faces, so daylight shows through up close or looking up along
a side. Put a dark backing (a liner) behind them, facing out: a wall just inside the shells, rings out to the beams
at each band, fins behind corner rods, closed from below as well. Test each view with two Workbench renders against
a magenta world, back-face culling on and off: magenta only in the culled render is a hole. Render the liner in its
own colour too, to check it shows only through the gaps.

A liner behind the shells does not close the shells themselves [HARD, owner saw it in game after a liner had
passed 29 renders]. Where a profile (frame rim, corner post, edge beam) sat against the vanilla wall, it is open
under its lip: at a grazing angle the eye goes in behind the rim and the inside reads as a hollow. A dark flipped
copy of the shell in place (`bmesh.ops.reverse_faces`) does not fix it [HARD, owner saw no change in game]: the
hollow is painted dark but is still a hollow. Close it instead [HARD, owner in game: "way better"]: take the shell's
open edges along each lip (`edge.is_boundary` at the lip's offset) and sweep each straight back to the panel behind,
facing out of the hollow, in the shell's paint. Built on the lip's own vertices, the new faces round exactly like
the shell in game (`references/silent-failures.md`, "The game rounds vertex positions"), so no crack opens. Grazing views are what renders miss: check with
rays from eyes 1.5-4 m out along each side, counting rays whose first face points away with no face pointing back
in the same place, on vertices rounded as the game stores them. On a 12 m kitbashed frame that count went from
about 44,000 to under 40, each landing on the liner 1-2 cm behind.

### LODs and build stages from vanilla's own files

[HARD, run on a 3 x 3 mount kitbashed from `Structural_5_platform`, exported; not yet seen in game] A base kitbashed
from a vanilla block can take that block's own LODs and construction stages. The SDK has `<Model>_LOD1..3.fbx` and
`<Model>Construction_1..3.fbx` beside the model; Import Complete brings them all in (`references/kitbash/import.md`, "Import Complete on a vanilla model").

- LOD1 and LOD2 keep LOD0's part names and layout with fewer bevels and decals. A builder that cuts and moves
  vanilla parts by role runs on them unchanged, and the LODs then switch like the vanilla block beside them
  (the platform's: 10 / 45 / 90 m).
- LOD3 can rename or merge parts (the platform's posts and struts swapped names). Check the builder's
  folded-face count and a render.
- `Construction_3` is LOD0 with every opaque material set to `Construction`, its Atlas4 lines in
  `Atlas4_Chrome` and most other decals dropped. Make BS3 from the finished model the same way.
- Stages 1 and 2 are scaffolds that repeat per cell. To shrink a multi-cell block, bisect at cell boundaries,
  drop whole cells and move the outer cells in. Apply the same edits you made to the finished base (moved or
  widened parts) to each stage, and leave out vanilla pieces your model covers (a port under a turret).
- Pick the variant whose features match the block: the conveyor platform's stages show port frames on the
  sides.
- Vanilla stages can be heavy [HARD, triangles counted in the ModSDK FBX files]. SEUT's importer triangulates:
  `Structural_5_platformConstruction_1` is 9,153 polygons in the raw FBX and 19,424 triangles after
  `scene.import`. `Structural_5_platform`'s three stages (`Structural_5_platformConstruction_1..3`) are 19,424 /
  15,816 / 9,546 triangles, and the 5x5 conveyor platform's (`Structural_5_platformConveyorConstruction_1..3`) are
  20,960 / 18,604 / 11,406, against the gatling turret's 2,000 to 3,600 faces per stage.

### Continuing the platform's corner octagon

[HARD, vertices of `Content/Models/Cubes/large/Structural_5_platform.mwm`; the owner saw the mismatch in game] Each corner
of the Structural Platform holds a quarter of an octagon, so four blocks meeting at a corner complete one. A base that
stands among platforms needs the same quarter on its top and underside. In metres from the block's corner:

- The seam strip (`Atlas4_Colorable`) runs parallel to each edge from 0.976 to 1.005, straight for about 0.36, then
  bends in small steps and takes the 45 degree cut through (0.69, 0.69). The other half mirrors it.
- Five bolts (`Atlas3_Colorable`) sit inside the quarter: (0.04, 0.04), (0.05, 0.94), (0.37, 0.93) and the mirrors of
  the last two.

Check it with a render from above and below, with real platforms on the other three quarters.

### Armor skins on kitbashed parts

[HARD, `Data\AssetModifiers\ArmorModifiers.sbc`; owner saw it in game under Battered] A kitbashed vanilla part
whose paint sits on a material other than `PaintedMetal_Colorable` keeps flat paint beside the skinned
`PaintedMetal_Colorable` round it, since each skin covers only the materials its definition lists (which skin covers
which material: `references/materials-catalog/paint-decal-dlc.md`, "Paintable (colorable) families"). Put every large painted area on `PaintedMetal_Colorable`. To keep a vanilla
part's own texture where it is unpainted, cut its faces along the colour-mask outline (the `_add` alpha) in UV
space, using lines through the outline's straight edges; let each piece vote on the mask, and move the painted
pieces to `PaintedMetal_Colorable`, box mapped. Carry the custom normals across the cuts, and weld the cut points
within 10 µm: rounding to 1 µm left cracks.
