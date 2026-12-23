# bpy recipes for SEUT: Subparts, dummies, mirroring, mountpoints, quick tools

Part of `references/bpy-recipes.md`, which lists the other parts.

## Subparts, dummies, mirroring and mountpoints from script [HARD, run on SEUT 1.2.1 / Blender 4.5]

Test pair: a main scene `SPTurret` and a subpart scene `SPBarrel` (`sceneType = 'subpart'`, same
`recreate_collections` recipe as in `references/bpy-recipes/scene-materials-collision.md`, "Scene and collections"), with every operator called under `bpy.context.temp_override(scene=...,
view_layer=scene.view_layers[0], window, area, region)` using the 3D viewport as for export.
**That override can crash Blender 5.3 while the window shows another scene** [HARD, `bpy.ops.rigidbody.object_add()`, 7 of
7 headless runs, access violation in `BKE_base_eval_flags`]: set `window.scene = scene` first. Standard output is
lost in the crash, so log a script's steps to a file.

- `scene.add_dummy(detector_type='muzzle_projectile_', index=1)` makes `muzzle_projectile_1`;
  `scene.add_custom_subpart(name="subpart_Barrel")` and `scene.add_preset_subpart(detector_type=..., index=..)`
  make an ARROWS empty with a `file` custom property. **None of them parent the new empty to the selected
  object**: the operators test `if 0 in context.selected_objects`, which is never true [HARD, source read and
  seen in the run]. The empty lands unparented in the active collection, so parent it yourself
  (`empty.parent = root; empty.matrix_parent_inverse = root.matrix_world.inverted()`) or you get W005 or W006,
  and rename it if the default is not what you want. Preset subpart names are fixed keys such as
  `subpart_DoorLeft`, `subpart_Barrel`, `subpart_GatlingTurretBase1`, `subpart_PistonSubpart1`,
  `subpart_HangarDoor_door` (23 presets in `empties['preset_subparts']`, none uses an index).
- **Linking a subpart scene to its empty** is the property `empty.seut.linkedScene = subpart_scene`, and its
  update callback is fragile [HARD]: it acts on `context.view_layer.objects.active` (not on the empty being set),
  writes `empty['file'] = <subpart scene name>`, and, when `scene.seut.linkSubpartInstances` is true, duplicates
  the subpart's objects into the main scene while switching `window.scene`. A scripted set with another
  object active crashed Blender 4.5.10 (access violation in the depsgraph, `rna_ViewLayer_update_tagged`; crash
  log supplied by the owner). Safe recipe, which ran clean: save the file first, set
  `main.seut.linkSubpartInstances = False`, make the empty the only selected and active object in the main
  scene's view layer, then set `linkedScene`. The export does not need the instance objects (see the
  `update_subpart_instances` note below).
- Exporting the subpart scene and then the main scene (same export folder) wrote `SPBarrel.mwm` and `SPTurret.mwm`;
  the main model's dummy list contains `subpart_Barrel` with the property `file = SPBarrel`, which is how the
  game finds the subpart model. The subpart scene exports FBX with `axis_forward = '-Z'` where main scenes use
  `'Z'` (`seut_export_utils.py`, with the comment that the other value breaks subpart orientation); what that
  means for each block type is in `modeling-rules.md`, "Which way a subpart faces". An FBX re-import cannot show
  the difference (the importer reads the axes back); read the exported `.mwm` with `scripts/mwm_dummies.py`.
- Mirroring mode: `scene.seut.mirroringToggle = 'on'` creates three empties and three plane meshes (`Mirror
  LeftRight`, `Mirror FrontBack`, `Mirror TopBottom`) in a `Mirroring (<SubtypeId>)` collection. Rotate an
  empty in 90 degree steps and set the toggle to `'off'`: SEUT prints `I016` per empty and stores the result
  and removes the collection. Observed: LeftRight rotated 180 degrees about Z gave `mirroring_X = 'Y'`; TopBottom
  rotated 90 degrees about X gave `mirroring_Z = 'HalfX'`; FrontBack unrotated stayed `None`. In the SBC they
  came out as `<MirroringX>Y</MirroringX>` and `<MirroringY>HalfX</MirroringY>` (TopBottom is Blender Z, SBC Y).
- Mountpoint mode: `scene.seut.mountpointToggle = 'on'` creates six full-face plane meshes
  (`Mountpoint Area Front` and so on, 2.5 x 2.5 on a large cell). Move or scale them in Object Mode and turn the
  toggle off: SEUT prints `I017` per face and fills `mountpointAreas` (`side`, `x`, `y`, `xDim`, `yDim`, metres
  from the face centre). An area placed by eye exports where it sits. The stored `x` and `y` run opposite to the
  SBC's u and v on all six sides [HARD, `seut_ot_export.py`: Start = (side / 2 - (centre + size / 2)) / cell]: a
  front area moved by +0.25 m on its X and halved in width (1.25 m) exported as `StartX=0.15 EndX=0.65`, a centre at
  -0.25 m. Check a scripted area's numbers against the table in `modeling-rules.md`, "Mountpoints".
- All six faces were written when only one was changed. Deleting an area object (`bpy.data.objects.remove`) while
  the mode is on removes that face from `mountpointAreas` when you turn it off, so a block with one mount face
  keeps just that one. `scene.add_mountpoint_area()` with an area object active makes a second full-face area
  on the same side (`Mountpoint Area Front.001`, saved as another `front` entry). Turning the mode on again
  reloads the stored areas.
- `scene.update_subpart_instances` only sets `linkSubpartInstances` False then True (`seut_utils.py`), which
  runs `link_subpart_scene` for every linked empty. Run from script it created no instance objects in the main
  scene and left the window on the subpart scene (restore it with `bpy.context.window.scene = main`); it did
  not crash with the empty active. The export does not need the instances, so for scripted work leave
  `linkSubpartInstances = False` and judge placement from the subpart scene itself. Seeing a subpart in place
  in Blender is a UI-only convenience for now [SOFT].
  **Do not call it from script on nested subparts** [HARD, crashed Blender 4.5.10 once]: run in a loop over a
  turret's three scenes (Barrel linked in Elevation, Elevation in Azimuth, Azimuth in the base), it crashed
  Blender with an access violation during depsgraph evaluation. To see subparts in place (or in an icon), set
  the collection instance by hand (`references/bpy-recipes/icons.md`, "Icons", "SEUT's icon renderer", step 4) and undo it before saving.

### Quick tools [HARD, source read and run]

All are `quicktools.*`, need `'SEUT' in scene.view_layers`, and behave like this:

- `add_bevels`: for each selected object runs `shade_smooth_by_angle()` (30 degrees) and adds a Bevel modifier
  with `harden_normals = True`, but the width is hard coded to **0.0025 m** and the `bevel_amount` property is
  ignored [source and run: asked for 0.05, got 0.0025]. That is a hairline bevel. Set `modifier.width` yourself
  to a visible chamfer (about 7 mm on large-grid hard edges, `modeling-rules.md`) and apply the modifier. `remove_bevels` only deletes Bevel modifiers,
  not bevels already applied.
- `apply_transforms`: removes the rigid body from each selected object, then applies location, rotation and
  scale. **The rigid body is not put back**, so a collision object loses its shape: re-add
  `bpy.ops.rigidbody.object_add()` and the collision shape afterwards [run: `rb after False`].
- `apply_construction_material`: the file must already contain a material named `Construction` (link it from the
  SEUT material library). Each selected object's slots become `<name>_Chrome` when that material is loaded in
  the file, otherwise `Construction`. Run: `PaintedMetal_Colorable` became `Construction`.
- `cut_and_solidify(inset_thickness=0.025, solidify_thickness=0.015)`: edit mode only, with faces selected; it
  insets each selected face individually, deletes the inner faces and applies a Solidify modifier, which gives
  the open scaffold shell. Run on a 2 x 2 x 1 m box with its four side faces selected: 6 faces became 52. The new
  faces get **zero-area UVs** (16 of 52), so re-run `uv.smart_project` on the mesh before export or the
  model risks the shaderless warning (E032 family).
- `mirror_apply(axis='x')`: object mode, mirrors the selected objects with `transform.mirror`, applies all
  transforms and flips normals. Run on a cube at x = 2: it ended at x = -2 (mirrored about the world origin,
  vertex x 1.8 became -1.8). **On Blender 5.3 it leaves the mesh inside out** [HARD, run with SEUT 1.2.2-alpha.3: a
  cube's signed volume went from +1 to -1]: `transform_apply` already turns the faces of a mirrored mesh, and SEUT then
  flips them again. Run `bpy.ops.mesh.flip_normals()` once more on it, or use a Mirror modifier. `origin_to_selected`: edit mode with exactly one vertex, edge or face selected; run
  with the top face of a unit cube selected, the object's origin moved to that face's centre (location
  (-2, 0, 0.5)). Both ran without error from a script.
- Build stage export [HARD, run]: a mesh in `BS1` with the Construction material exported
  `<SubtypeId>_BS1.mwm` and an SBC `<BuildProgressModels>` with one `Model BuildPercentUpperBound="1.00"` entry
  (the path includes the export subfolder, here `Models\Cubes\large\turret\`). `BS1` needs no collision of its
  own.

From the wiki Add & Context Menu page [HARD, wiki]: `Add Highlight Empty` needs the target object selected and
an index unique per highlight type; `Add Dummy` takes a dummy type and an index unique per dummy type (not all
types take an index); `Add Preset Subpart` takes the block's `TypeId`-based subpart type and an index; `Add
Custom Subpart` takes only a name (for subparts animated by script). The page lists no types: read them from
SEUT's `empties` module.
