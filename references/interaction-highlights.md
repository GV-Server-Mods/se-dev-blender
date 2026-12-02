# Interaction highlights (terminal, inventory, keypad, ports)

Default style: every interaction point should highlight a real part of the model (the screen panel,
keypad, port or hatch), never just show a floating rectangle. A detector empty with no linked mesh draws
the plain yellow-square box; a detector empty linked to a mesh outlines that mesh when the player aims at it.
A port that only connects conveyors is not an interaction point and draws nothing ("Conveyor connection points").

## Contents
- How it works
- Build steps
- Conveyor connection points
- Detector types
- Detector size
- In-game result
- Vanilla example: LargeBlockSmallContainer
- Rules and gotchas

## How it works [HARD, SEUT source and wiki]

- A detector empty (name starts with `detector_`) defines the area the crosshair must hit. Its size is the
  aim area.
- Its custom property `highlight` names the mesh object(s) to outline, `;` separated, and goes through the FBX
  into the `.mwm`. At export SEUT rebuilds it from the empty's `seut.highlight_objects` list, but only on an
  empty that already has the key ("From script" below).
- The outline colour is global (Environment definition `ContourHighlightColor`); it cannot be set per block.
  Text panel blocks default to outer-edge-only outline (wiki, UseObjects page not read).

## Build steps

1. Model the interactive part as its own object inside `Main`, parented under the block's single root object.
   Give it the real look (for example the vanilla `Terminal` material for a terminal panel).
2. Select that object, `bpy.ops.object.add_highlight_empty(detector_type=<key>, index=N)`
   (UI: Add > Empty > Add Highlight Empty). It creates the empty at the object, parents it to the same
   parent, links it, and renames the object to `<original>_section_<N>`.
3. Resize the empty so it covers the **whole** highlighted mesh, with a small margin (see "Detector size"
   below). The highlight only shows while the reticle is inside the empty, so any part of the mesh outside it
   looks dead to the player.
4. Export, restart the game fully and aim at the area: dummy and `highlight` changes need a full restart
   (`SKILL.md`, Workflow step 8). A yellow square means the empty and mesh are not associated.

**From script, the exported link is the empty's custom property `highlight`** [HARD, SEUT source
`seut_export_utils.py` `export_collection`; owner saw no outlines on a turret's keypad and port, and the `.mwm`
held no `highlight` key]. At export SEUT rebuilds that property from `seut.highlight_objects`, but only when the
empty already has a `highlight` key, so filling `highlight_objects[i].obj` by script on an empty with no key
exports nothing. The list's update callback does not fill the gap: it writes to the active object, not the
list's owner, and renames the target with a bare `_section` [HARD, `seut_empties.py` `update_obj`; that a
script assignment fires it is standard Blender behaviour, SOFT]. Use the operator, which sets the key and the
list entry, or set `empty['highlight'] = 'Mesh_section_1;Other_section_2'` yourself and fill the list to match.
Where the key exists and the list has entries, export overwrites the key with the list's names (a key with an
empty list is exported as set), so a list whose `obj` pointers are all empty exports an empty string. Name each target `<name>_section_<N>` as the operator does, then byte-search the
exported `.mwm` for `highlight` after each detector name.
**Every `highlight` name must be a mesh section of the main model** [HARD, `MyHudSelectedObject` and `MyHighlight`;
owner saw a working conveyor port with no outline]. The game looks each name up with `MyModel.TryGetMeshSection`.
At the first name it cannot find, it drops the whole list, so one bad name takes the outline off every part the
detector names. The conveyor point comes from the empty, not the mesh, so the port still connects. Only objects
with `_section` in the name become mesh sections [SOFT: SEUT adds `_section` to any linked object that lacks it,
in `seut_empties.py` and the add-highlight operator]. A kitbashed `ConveyorPort_Back` set by hand in `highlight`
never lights up. Name each target `<name>_section` or `<name>_section_<N>`. The outline is drawn from the main
model (LOD 0) only, so LOD copies need no highlight empties of their own.

Also give a scripted empty its size inside one matrix (`empty.matrix_world = Translation(c) @ Diagonal(scale)`):
setting `matrix_world` and then `scale` and reading `matrix_world` back before an update returns the old
matrix, which left a conveyor detector at 1 m instead of its intended size.

SEUT's operator needs `Main` to contain the object (E025), one selected object at a time (E009), and an
empty index unique per type. Source: `empties/seut_ot_add_highlight_empty.py`.

Run through the MCP [HARD, run on SEUT 1.2.1 / Blender 4.5; the operator's source is the same in SEUT
1.2.2-alpha.3]:

```python
ob.select_set(True); bpy.context.view_layer.objects.active = ob     # ob is in Main, parented to the root
bpy.ops.object.add_highlight_empty(detector_type="detector_terminal_", index=1)
```

- `detector_type` is the key from the table below, including the trailing underscore. The enum is dynamic, so
  introspecting `get_rna_type()` lists no items; pass the string.
- Result: object renamed `<name>_section_1`, empty `detector_terminal_1` in `Main`, same parent as the object,
  at the object's location, `empty_display_type` CUBE, display size 0.5. Its `highlight` property is already
  set to the object name, and `empty.seut.highlight_objects[0].obj` is the mesh. The info line is `I011`.
- Size the aim area with the empty's `scale` (half-extent = `empty_display_size * scale`); `dimensions` reads 0
  for empties. The new empty is only a starting size, so resize it to the mesh (next section).
- A duplicate `index` is not rejected: Blender appends `.001` to the name. Keep indices unique per type yourself.
  Object names are global to the .blend, not per scene: `detector_terminal_1` in another scene of the same file
  also forces `.001` here [HARD, hit in a test run]. Use an unused index, or rename the empty afterwards (the
  empty's `highlight` property names the mesh, not the empty, so a rename does not break the link). Exported
  dummies are named from the object, so make sure no `.001` suffix remains.
- Detectors exported on a plain `CubeBlock` (SEUT's generated SBC) show the outline in game [HARD, owner test],
  but opening a terminal or connecting a conveyor needs a block type that has that function (a TerminalBlock,
  cargo container, ConveyorSorter, and so on) [HARD, game code; owner saw conveyor and terminal use work on a
  kitbashed crate]. Change `TypeId` in the SBC when the block must actually work.
- Inventory on a decorative `CubeBlock` [SOFT, video by Chipstix213 plus game data; not run by this skill]: the
  video's example crate is a plain `CubeBlock` with one `detector_inventory_1` linked to the crate mesh, and it
  opens a working inventory in game. The inventory comes from two extra SBC files, not from the block type:
  - `Data\EntityComponents.sbc`: `<EntityComponent xsi:type="MyObjectBuilder_InventoryComponentDefinition">`
    with `<Id><TypeId>Inventory</TypeId><SubtypeId>MyCrate</SubtypeId></Id>` and `<Size x="1" y="1" z="1"/>`
    (metres, so x*y*z cubic metres = 1000 L; vanilla blocks use the same element, e.g. `LargeBlockLockerRoom`).
  - `Data\EntityContainers.sbc`: `<Container><Id><TypeId>CubeBlock</TypeId><SubtypeId>MyCrate</SubtypeId></Id>`
    `<DefaultComponents><Component BuilderType="MyObjectBuilder_Inventory"/></DefaultComponents></Container>`,
    in the vanilla form seen for `LargeBlockLockerRoomCorner` (there with `TypeId` `CargoContainer`). The
    component and container are tied by sharing the block's SubtypeId.
  - Optional `<InputConstraint Whitelist="true" ...>` inside the component limits what can be stored, with
    `<Entry Type="AmmoMagazine"/>` or `<Entry><TypeId>..</TypeId><SubtypeId>..</SubtypeId></Entry>` lines
    (vanilla locker rooms accept hand tools, gas bottles, ammo, consumables, datapads and credits).
  - Changing the size later only affects newly placed blocks.
  Use the cargo-container `TypeId` route (`kitbash.md`) when the block should also have terminal and conveyor
  behaviour.
- The debug overlay "Model dummies" (F11 menu, Debug draw settings) draws nothing for a plain `CubeBlock`
  [HARD, game code plus owner test]: `MyDebugRenderComponentCubeBlock.DebugDraw` never calls the base method
  that draws dummies, while terminal-type blocks (`MyDebugRenderComponentTerminal`) do. A vanilla cargo
  container shows all its dummies, our `CubeBlock` test showed none, though the `.mwm` held them (byte search)
  and the terminal outline worked. Do not read "no dummies drawn" as "dummies missing". To inspect dummies
  in game, give the test block a terminal-derived `TypeId` such as `CargoContainer`.
- From the wiki Interaction Highlights tutorial [HARD, wiki]: a highlight that shows as a plain yellow square
  means the empty did not link to its target. Check that both share the same parent, both follow the naming
  scheme, and every index within a detector type is unique. The target must have the same parent as the
  empty to be selectable. Outline colour and the text-panel style: "How it works". When to reload and when to
  restart the game: `SKILL.md`, Workflow step 8.
- Select the next target explicitly before each call; the operator works on the single selected object.

## Conveyor connection points [HARD, game code `MyConveyorLine.GetBlockLinePositions`, `MyMultilineConveyorEndpoint`, `MyUseObjectInventory`; vanilla `.mwm` dummies]

A `detector_conveyor_N` (or `detector_conveyor_small_N`) empty does two jobs:

1. Use object: the name part `conveyor` (like `inventory`) creates an inventory/terminal use object, so aiming
   at it shows the outline and opens the inventory or terminal.
2. Connection point: for a block whose class has a conveyor endpoint, every dummy whose first name part is
   `detector` and whose second starts with `conveyor` becomes a conveyor line end. `_small` in the name gives a
   small line, `_in` / `_out` (third or fourth name part) makes it one-way.

`detector_conveyorline_N` does only job 2 ("Conveyor-only blocks" below).

Put the empty inside the block cell whose face carries the port, offset from that cell's centre toward the
neighbour. The game takes the cell that contains the empty (clamped into the block's bounds), takes the
direction from the dominant axis of the offset from that cell's centre, and links to whatever endpoint sits in
the next cell over, facing back.

- Vanilla empties sit 0.25 m inside the face (conveyor junction, at about ±1.0 m) or right on it (tubes, ±1.24
  to 1.25 m). About 0.2 m inside is fine; the test crate used 0.17 m.
- The empty need not reach the neighbour. SEUT's empty descriptions (`highlight_empties.cfg`, `dummies.cfg`) and
  the video say it must overlap the neighbour's origin; the game does not need that.
- An empty past the outer face is clamped back into the edge cell and still works. One that strays into another
  cell of a multi-cell block belongs to that cell, and one exactly on an internal cell boundary rounds into the
  higher-index cell.
- A port frame mesh without such an empty is only a picture.
- A plain `CubeBlock` has no conveyor endpoint, so there the empty only highlights. The port connects once the
  SBC `TypeId` is a block type with conveyors [owner saw a kitbashed crate's ports connect].
- In Blender, `dummy_detector_conveyorline_N` (SEUT's Conveyorline dummy) and `detector_conveyorline_N` export
  as the same dummy: MwmBuilder strips `dummy_` in lowercase or all caps. Mixed case such as `Dummy_` is not
  stripped, and the conveyor code then rejects the name.

### Conveyor-only blocks

A block with conveyor ports but no inventory or terminal, like the vanilla conveyor junction and tubes (curved,
T and 3x included) [HARD, vanilla `.mwm` dummies, `MyUseObjectsComponent.LoadDetectorsFromModel`]:

- Give each port an unlinked empty named `detector_conveyorline_N`, with `_small`, `_in` or `_out` as needed.
  That is all the vanilla conveyor blocks carry: no `highlight` data and no terminal or inventory detectors.
  The use-object code looks up the second name part, `conveyorline`, which no use-object type registers, so
  aiming at the port draws nothing (no outline, no yellow square, no hint), while the conveyor code still makes
  it a line end.
- Use `detector_conveyor_N`, linked to the port mesh as the default style above says, only where the block
  should open its inventory or terminal. An outlined port tells the player the block has an inventory.
- The port itself [SOFT, owner]: no yellow cargo crossbars, `Metal_Dull` latch strips or keypad hardware, and
  the shutter uses `Conveyor_Yellow` (painted yellow) instead of grey `Conveyor` (`keen-style.md`).

## Detector types (SEUT's `empties['highlight_empties']`, read from `<SEUT Assets>\Config\highlight_empties.cfg`)

| Key (empty name prefix) | Use | Indexed |
|---|---|---|
| `detector_terminal_` | terminal access; on doors it toggles open/closed | yes |
| `detector_inventory_` | inventory access without conveyor function | yes |
| `detector_conveyor_` / `detector_conveyor_small_` | large / small conveyor port with inventory access; placement in "Conveyor connection points" | yes |
| `detector_textpanel_` | LCD text panel; crashes on a non-LCD block | yes |
| `dummy_detector_panel_button_` | single button panel | yes |
| `detector_cockpit_` | enterable block | yes |
| `detector_door_` / `detector_advanceddoor_` | sliding door / advanced door only | yes |
| `detector_block_` | medical station regen area | yes |
| `detector_cryopod_` | cryopod | yes |
| `detector_wardrobe` | wardrobe; moves player into the empty, add collision 0.95 m below | no (extras `_1`, `_2`) |
| `detector_forageable` | forageable item; link the object that disappears when foraged | no |

## Detector size [HARD, owner test]

The outline appears only while the aim ray is inside the detector empty, not while it is over the mesh. In a test
the empty was sized by eye and covered about 60% of the width and height of the panel mesh; aiming at the rest
of the panel did nothing, and players would expect the whole mesh to react.

- A CUBE empty spans `empty_display_size * scale` from its centre on each axis (half-extent). With the SEUT
  default display size 0.5 and scale 1, the empty is 1 m across.
- Size it from the mesh, not by eye: cover the mesh's full bounding box in the empty's own axes, plus a margin of
  about 1 cm on the face directions, and make it a little deeper than the mesh (a few cm each side) so the aim
  ray reliably enters it. Centre it on the mesh.
- For a mesh at an angle, or a curved port frame, cover the box that contains the whole mesh. A bigger empty
  only costs extra aim area.
- Keep the empty inside the block bounding box where the mesh allows it.
- **Copying a vanilla detector into Blender** [HARD, round trip checked on SEUT 1.2.2, 2026-11-26]: `scripts/mwm_dummies.py`
  prints `pos` and `size` in the model's axes. An unrotated SEUT empty at Blender location (x, y, z) lands at
  model (x, z, -y), and `size` is the empty's full extent (`empty_display_size * scale * 2`, so with the default
  display size 0.5 the scale itself). The order of `size` follows the dummy's own rotation: Keen's dummies read
  `fwd (0, 1, 0)  up (0, 0, 1)`, and their `size` is in Blender's X, Y, Z order, so copy it straight into
  `scale`; SEUT's export of an unrotated empty reads `fwd (0, 0, -1)  up (0, 1, 0)`, with `size` in X, Z, Y
  order. Example: Keen's small Inset Flare Launcher `detector_inventory`, `pos (0, 0, -0.218)`, `size (0.277,
  0.072, 0.398)`, is a Blender empty at (0, 0.218, 0) with scale (0.277, 0.072, 0.398). Here Keen sizes the
  detector to only the part the player should aim at (the tube mouths), smaller than the highlighted mesh, so
  the rest of the block can be painted without the outline getting in the way. Covering the whole mesh stays
  the default; shrink the detector to one aim spot like this only when the user wants the rest of the part free.

```python
def size_detector_to_mesh(empty, mesh, pad=0.01, depth_half=0.04, depth_axis=1):
    """Cover `mesh` (axis aligned with the empty) fully; depth_axis is the face normal (0 X, 1 Y, 2 Z)."""
    half = [d / 2 + pad for d in mesh.dimensions]
    half[depth_axis] = max(half[depth_axis], depth_half)
    empty.location = mesh.location
    empty.scale = [h / empty.empty_display_size for h in half]
```

Check it numerically before export: each of the mesh's dimensions must be at most twice the empty's
half-extent on that axis.

## In-game result [HARD, owner test]

A box mesh with the `Terminal` material plus `detector_terminal_1` loaded in game and the aimed panel outlined
correctly, so the empty-to-mesh link works. The `Terminal` texture, however, is a whole UI sheet, not a
tileable surface:

- `terminal_panel_cm` (512 px) holds a portrait keypad UI in its **left half**: u about 0.03 to 0.525 over the
  full height (top bar, circular display, 4x3 keypad, bottom bar); the right half is black.
- Mapping the whole quad to a middle slice (u 0.35-0.65) showed a stretched fragment with two keys. Map the
  panel to `u 0.03..0.525, v 0..1` and size the mesh to that portrait ratio (about 1 : 2, for example 0.2 x 0.4 m).
- A narrow lit strip does not fit that portrait mapping (it would stretch the keypad over a 1 : 7 strip). A test
  run mapped a strip to a small flat key area of the sheet (u 0.035-0.06, v 0.45-0.54) to get a plain lit
  patch [SOFT: not seen in game]. `Terminal` is a UI sheet; its emissive follows block state but is blue, not
  a colour you choose.
- General rule: a material that is a UI sheet or atlas needs a deliberate UV region; check its texture before
  mapping (`references/atlas-regions.md` lists the atlases; `Terminal` is not in it).

## Vanilla example: LargeBlockSmallContainer [HARD, run: SEUT import]

Model `Models\Cubes\Large\CargoContainerSmall.mwm`, SDK FBX at
`<ModSDK>\OriginalContent\Models\Cubes\large\CargoContainerSmall.FBX` (+ `.xml` listing materials and LODs).

- One root object `CargoContainerSmall`; 55 meshes and 12 empties are all parented to it.
- 6 `detector_terminal_*` empties and 6 `detector_conveyor_*` empties, one pair per face.
- Each empty's `highlight` property names its own mesh: `detector_terminal_section_001..006` and
  `detector_conveyor_section_001..006`. The terminal section is a small separate mesh (about
  0.15 x 0.03 x 0.25 m, 20 vertices); the conveyor sections are the port frames.
- Terminal empties are box-shaped (about 0.2 x 0.1 x 0.3 in FBX units, scaled), conveyor empties are
  larger squares covering the port.
- Materials listed in its XML: PaintedMetal_Colorable, PaintedMetalScratched_Colorable, Terminal,
  PaintedMetal_Yellow, Metal_Dull, Conveyor, Chrome, TextAtlas, Doodads, PaintedMetal_Darker, Decals.
  So decals (`TextAtlas`, `Decals`) and shared materials carry the detail, as the decal-first rule wants.
- Vanilla names differ from SEUT's `_section_<N>` scheme; SEUT's importer keeps the vanilla names.

## Rules and gotchas

- **Detectors only work in the block's main model, not in a subpart** [HARD, game code]. `MyUseObjectsComponent`
  builds its detectors from `Container.Entity.GetModel().Dummies` (the block's own model), and `MyEntitySubpart`
  has no use-object component; the character's detector only walks from the hit entity up through its parents.
  So a terminal, inventory or conveyor detector on a turret's rotating part is ignored. Put interaction points on
  the fixed base (a console on the base slab worked well for a turret). Use-object names from the
  `[MyUseObject("...")]` attributes: `terminal`, `inventory`, `conveyor`, `textpanel`, `door`, `advanceddoor`,
  `cockpit`, `cryopod`, `ladder`, `panel`, `block`, `wardrobe`, `store`, `services`, `contract`, `ATM`,
  `billboard`, `farmplot`, `forageable`, `jukebox*`, `vendingMachine*`.
- Parent the empty and its target to the same object (W007), and keep all parts under one root.
- Never raw-import vanilla FBX with `bpy.ops.import_scene.fbx` for study: it creates thousands of junk
  material slots. Use SEUT's importer (`scene.import_complete` / Import FBX) or import into a throwaway
  file and purge afterwards.
- **Outlining a subpart** [HARD, game code `MyHudSelectedObject.ComputeHighlightIndices` and SEUT
  `seut_empties.py`; not yet seen in game]: the detector stays in the main model (rule above), and its highlight
  list names the subpart empty instead of a mesh. SEUT accepts any object with the same parent as the detector
  and writes a subpart empty's name unchanged (`subpart_<Name>`); the game then outlines that whole subpart. It
  resolves only direct subparts of the block, a single mesh inside a subpart cannot be outlined, and one name
  that does not resolve blanks the whole outline. The video's door works this way: one `detector_terminal`-style
  empty in the main scene opens the door and outlines both door subparts (`doors-subparts.md`).
