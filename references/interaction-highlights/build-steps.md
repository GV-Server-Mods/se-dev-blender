# Interaction highlights (terminal, inventory, keypad, ports): Build steps

Part of `references/interaction-highlights.md`, which lists the other parts.

## Build steps

1. Model the interactive part as its own object inside `Main`, parented under the block's single root object.
   Give it the real look (for example the vanilla `Terminal` material for a terminal panel).
2. Select that object, `bpy.ops.object.add_highlight_empty(detector_type=<key>, index=N)`
   (UI: Add > Empty > Add Highlight Empty). It creates the empty at the object, parents it to the same
   parent, links it, and renames the object to `<original>_section_<N>`.
3. Resize the empty so it covers the **whole** highlighted mesh, with a small margin (see
   `references/interaction-highlights.md`, "Detector size"). The highlight only shows while the reticle is inside the empty, so any part of the mesh outside it
   looks dead to the player.
4. Export, restart the game fully and aim at the area: dummy and `highlight` changes need a full restart
   (`references/export-and-test.md`). A yellow square means the empty and mesh are not associated.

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

- `detector_type` is the key from the table in `references/interaction-highlights.md` ("Detector types"), including the trailing underscore. The enum is dynamic, so
  introspecting `get_rna_type()` lists no items; pass the string.
- Result: object renamed `<name>_section_1`, empty `detector_terminal_1` in `Main`, same parent as the object,
  at the object's location, `empty_display_type` CUBE, display size 0.5. Its `highlight` property is already
  set to the object name, and `empty.seut.highlight_objects[0].obj` is the mesh. The info line is `I011`.
- Size the aim area with the empty's `scale`: the game's half-extent is `scale / 2`, whatever the display size, so
  keep that at 0.5, where Blender draws the same box; `dimensions` reads 0
  for empties. The new empty is only a starting size, so resize it to the mesh (`references/interaction-highlights.md`, "Detector size").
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
  Use the cargo-container `TypeId` route (`references/kitbash/import.md`, "Gotchas from the rebuilt antenna crate") when the block should also have terminal and conveyor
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
  empty to be selectable. Outline colour and the text-panel style: `references/interaction-highlights.md`, "How it works". When to reload and when to
  restart the game: `references/export-and-test.md`.
- Select the next target explicitly before each call; the operator works on the single selected object.
