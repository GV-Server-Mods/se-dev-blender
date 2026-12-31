# bpy recipes for SEUT: Moving parts between .blend files, LODs, import_complete

Part of `references/bpy-recipes.md`, which lists the other parts.

## Moving parts between .blend files, LODs from script [HARD, run on SEUT 1.2.1 / Blender 4.5.10]

- **Crash rule:** snapshot before mutating. Copy a live collection first, `objs = list(col.all_objects)` (or
  `list(bpy.data.objects)`), then build meshes, remove temp meshes, link objects or change visibility [HARD, three
  Blender 4.5.10 crashes, access violation in `pyrna_prop_collection_iter_next`, crash log in `%TEMP%`]: loops over
  `col.all_objects` that created and removed meshes crashed it, and so did one that set `hide_render` over
  `all_objects` right after toggling `layer_collection.hide_viewport`. Save the .blend before each step; the crash
  loses unsaved work.
- **Removing a mesh deletes the objects that still use it** [HARD, Blender 4.5.10, reproduced in a background
  Blender]: `bpy.data.meshes.remove(m)` gives no warning. A script swapped a temp mesh into the main visual
  object to render a variant (`o.data = tmp`), ran a render helper with `exec(code)` in its own globals, then
  `o.data = orig; bpy.data.meshes.remove(tmp)`. The helper's last loop, `for o in hidden:`, had rebound `o` to
  a collision object, so the restore went onto that object and the remove deleted the real one, which was then
  saved into a checkpoint. So: run helpers in their own namespace, `exec(code, {"bpy": bpy, "OUT_DIR": d})`, as
  `scripts/ortho_measure.py` shows; check `tmp.users == 0` before removing a temp mesh; render variants from a
  duplicate object rather than swapping the real one's mesh; and check the key objects exist
  (`name in bpy.data.objects`) before saving a checkpoint.
- **Appending parts:** `bpy.data.libraries.load(path, link=False)` with `dst.objects = [names]` pulls the old
  parent in as `<Name>.001` as well. Assign a copy, `dst.objects = list(names)` [HARD, Blender 5.3, 2026-12-02]:
  the load fills the list you assigned with the objects it made, so a later lookup by name in it fails. Compute the world matrix *before* removing that parent, from the parent's
  `matrix_basis`: `parent.matrix_basis @ o.matrix_parent_inverse @ o.matrix_basis` (for a one-level hierarchy).
  Do not trust `matrix_world` of an appended object until it is linked and `bpy.context.view_layer.update()` has run
  [HARD, run on Blender 5.3]: linking alone leaves it identity, with a parent or without (a floor plate stored at
  z = -0.43 was given that identity back and stood 0.43 m too high in game). `matrix_basis` is right at once for an
  object without a parent. Seen the same way: a parent stored at z = -2.5 with a 180 degree turn reported an identity `matrix_world`, which put every child in the
  wrong place. (An earlier append looked fine only because that parent sat at the origin.) Then
  `o.parent = None; o.matrix_world = mw`, link to the target collection, `o.parent = new_root;
  o.matrix_parent_inverse = new_root.matrix_world.inverted()`. Remove the `.001` leftovers and
  `bpy.data.orphans_purge()`, or highlight links and W007 resolve to the wrong objects.
- **`matrix_world` in a scene that is not on screen is stale** [HARD, seen on SEUT subpart scenes; owner saw a
  turret's camera dummy 3.75 m behind the gun]: after the .blend was reopened, empties in subpart scenes that had not
  been shown read an identity `matrix_world` while their `location` was right, and `view_layers[0].update()` did
  not refresh them. A script that set an empty from that matrix moved it to the origin, and setting
  `obj.matrix_world` on a child there used the parent's out-of-date matrix and put the dummy at the mirrored, raised
  spot, while reading it back showed the requested value. In a scene other than the window's, work in parent space:
  read `matrix_basis` (with its parent's), or copy a correctly placed sibling's `matrix_parent_inverse` and set
  `location`; or make that scene the window's first and work in a later call. Verify the world position in a later
  call. In a headless Blender 5.3 `view_layers[0].update()` does refresh such a scene [HARD, run]: call it before you
  set a child's `matrix_world`. A child placed under an out-of-date parent stays off by the parent's offset (5 m in
  the test), and an update before the save does not put it right.
- **Baking a move into a mesh** (`me.transform(M)`, then the object at identity) keeps custom normals for rigid
  moves, except at corners where two vertices share one spot (a decal snap leaves such pairs): 46 of 26,312 corners
  on a decal mesh came out wrong. Save `corner_normals`, turn them by `M`'s rotation and set them again with
  `normals_split_custom_set` [HARD, run]; corners on zero-area faces stay degenerate either way.
- **Mirroring a mesh in code breaks its custom normals** [HARD, run on Blender 5.3]: after `me.transform(mirror)` and
  `me.flip_normals()`, 205 of a bevelled box's 216 corner normals were wrong, by up to 19 degrees (44 on a model's
  wing), so flat plates shade as if bent, and nothing reports it. A bmesh mirror and an applied negative scale do the
  same. A Mirror modifier keeps them exactly. In code: read `corner_normals` first, mirror and flip, turn the saved
  normals by the same matrix, match them by (face index, vertex index), and set them with `normals_split_custom_set`.
- **Rigid bodies survive an append** (`o.rigid_body` is kept) even with no rigid body world in the new scene.
- **Highlight links** (`empty.seut.highlight_objects[i].obj`) keep working when both the empty and the mesh
  are re-parented. If the mesh was renamed, update both the list entry and the empty's `highlight` custom property
  (a script assignment to `.obj` fires SEUT's update callback, which acts on the active object and appends
  `_section`): `references/interaction-highlights/build-steps.md`, "Build steps".
- **LOD from script** without join/decimate operators: for each source mesh build a `bmesh`, apply
  `bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)`, remap `material_index` onto one shared
  material list, merge into one mesh, add a `DECIMATE` modifier (ratio about 0.35 for LOD1, 0.12 for LOD2),
  then `bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))` and swap `ob.data`. Link the temporary
  object to the scene shown in the window (`bpy.context.scene`), not to the subpart scene you are building for:
  the evaluated depsgraph is the window's, so an object in another scene comes back undecimated [HARD, seen:
  every subpart LOD kept full detail on the first run]. Drop text and small
  pipes from LOD2. **Do not leave out `detector_*` meshes** [HARD, owner saw the yellow conveyor ports vanish
  at 50 m in game]: in a vanilla model the `detector_conveyor_section_*` meshes are the visible yellow port
  frames (272 `PaintedMetal_Yellow` faces each) and `detector_terminal_section_*` are the keypad panels, not
  hidden highlight helpers. A first LOD build skipped them, so both LODs had no ports or keypads; the fix was
  to include them. Compare the face count per material of every LOD against Main before exporting: a material
  that is in Main and missing from a LOD is a bug. **Protect flat decal faces from the decimation** [HARD, seen]:
  a global Decimate also collapsed all 60 `Decals` faces (flat quads just above a surface) to zero. Split the
  merged mesh by material, decimate only the shell, then add the untouched faces of `Decals`, `Terminal`,
  `TextAtlas` (LOD1), `ButtonsAtlas_*`, `Atlas3_*`, `Conveyor` and other tiny accent materials back. Link the
  object to the `LODn (...)` collection and the export wrote the LOD `.mwm` files and the
  `<Model><LOD Distance=...>` XML (25 / 50) with no other setup. Final crate: LOD1 7595 and LOD2 3415 faces
  (ratios 0.5 and 0.25 on the shell), export well under a second.
- **Decimated LODs on a detailed model** [HARD, seen in switch renders of an 83,000-triangle turret, three LODs]:
  - Work per piece (faces joined by position), not per object: drop pieces below a size per level, keep decals by
    material and size per level, and decimate (collapse) only what is left. Keep emissive faces at every level,
    however small: they show the block's state at range, and a size cut removed every lamp at LOD3.
  - Lock every vertex of a shell face that a kept decal lies on (decal points within about 1 cm): put the free
    vertices in a vertex group, set the modifier's `vertex_group` and `vertex_group_factor` 1000. Otherwise the
    shell moves under its decals and they float or sink.
  - Lock the faces round a dip or notch in a long edge the same way [SOFT, one turret deck]: collapsing pulled the edge
    away from a 24 mm dip and opened a dark crack along the whole side from LOD2 on. Locking every vertex of the edge's
    faces within about 9 cm of the dip cured it for 34 to 49 more triangles a level.
  - Thin frames break first: a port frame lost its crossbars at a ratio of 0.2 and folded into a V at 0.06. Give
    such parts their own, higher ratio.
  - A mesh split at every UV seam (Keen's kitbashed shells: 12,119 vertices for 8,674 triangles) bends its braces
    and shows pale patches below a ratio of about 0.5. Welding it by position first gave dark bands, and welding
    plus locking the seams gave holes. Keep such a mesh at 0.5 or more and cut it by dropping small pieces instead.
  - A part that is already coarse (triangles averaging 0.09 m2 or more, flat panels) folds into long slivers that
    read as diagonal wedges of the wrong shade. Keep it whole.
  - New long edges blend two big panels' shading. Read each new corner's normal from the full mesh a few cm inside
    the corner (ray cast along the normal, then nearest point, then the barycentric blend of that triangle's corner
    normals), and fall back to a computed normal where nothing lies under it. It cures shading, not folded geometry:
    check which of the two a wedge is before fixing it. On a face narrower than those few cm, such as the strips beside
    a notch, the reading lands on the next face: a face the decimation kept whole keeps its own normals [SOFT, same
    deck].
  - Score each switch from 8 azimuths x 2 elevations at the game's draw size (`block-scenes.md`, LODs) with
    `scripts/lod_switch.py`, in a background Blender. A worst view of 12.8% changed pixels at 300 m came down to 1.4%
    once the frames and the split mesh kept their own ratios. Score with Workbench's object outline and cavity off
    (the script does): both follow object boundaries, and a turret base scored 9.6% with no visible change.
- **Simplifying a whole detailed model, such as a ship or plane made from blocks** [SOFT, two planes: the owner saw
  wheels float on one after a 16 cm size cut; sky holes were measured in Blender on the other, cut from 150,000 to
  15,000 triangles]:
  - Set the smallest piece and the ratio per part. One size cut for the whole model took the wheel legs, hub caps and
    struts; gear, propeller and tail keep every piece.
  - Cut hidden faces as `references/bpy-recipes/unseen-faces.md` says: rays alone open holes, through glass, engine
    openings and bays.
  - Export the full model and the simplified one and compare their `scripts/mesh_faults.py` SEE-THROUGH GAPS counts.
    Report both to the user: a count in the hundreds is a finding to look into.
  - Where the inside shows sky, close it with plain dark one-sided sheets inside the hull (floor, side walls, the wall
    behind the engine: 6 sheets, 20 triangles there), as the liner does in `references/kitbash.md`
    ("Kitbashed shells are open where the vanilla walls hid them").
  - A band that sits flush on a round body sinks into it when both are simplified. Keep its own triangles, lifted 5 mm.
  - Before the user sees it, compare close views side by side with the source model, from below too: `mesh_faults.py`
    cannot see a missing part.
- A SEUT scene exported this way produced `Models\<Subtype>.mwm`, `_LOD1`, `_LOD2` (plus a `.hkt.mwm` that the earlier install of the same block did
  not need) directly under `Models`; copy the three `.mwm` files into the mod's `Models` folder (LOD paths are
  relative to the mod root).

### `import_complete` and `export_all_scenes` [HARD, run on SEUT 1.2.1 / Blender 4.5.10; `import_complete` also on SEUT 1.2.2-alpha.3 / Blender 5.3]

- **`scene.import_complete(filepath=<main .fbx>)`** imports the main FBX plus every `<name>_LODn.fbx`,
  `<name>_BSn.fbx` / `_Construction` file and a `<name>.hkt` found in the same folder, into the active scene
  (set its `sceneType` and run `recreate_collections` first). It sets the scene's SubtypeId to the file's base
  name, fills `Main`, `LOD1`, `LOD2`, and attaches the `.hkt` as the collection's external `hkt_file` (no
  collision objects). It returned `4 of 4 files successfully imported (I021)`. LOD and BS collections are left
  hidden in the view layer. Call it as `getattr(bpy.ops.scene, 'import_complete')(filepath=...)` under the
  usual `temp_override`. On Keen's models it sets SEUT's LOD distances instead of Keen's, can leave a small scene on
  large grid, and fails on plural `_ConstructionsN` stage files: `references/kitbash/import.md`, "Import Complete on a vanilla model".
- **Round trip:** a block exported, imported with `import_complete` into a fresh scene and exported again gave
  `.mwm` files of identical size, and the imported Main collection had the same 71 objects. `.mwm` sizes are
  not good evidence on their own: they came out as a power of two plus 428 bytes (1,049,004 = 1 MiB + 428;
  524,716; 131,500; 262,572), so a model with 50 percent more faces can have the same size. Compare object and
  face counts, or hash the files, instead.
- **`scene.export_all_scenes()`** (needs a VIEW_3D override and Object mode) loops every main, subpart,
  character and item scene and runs the normal export on each. With one scene in the file it worked
  (`I008`, `1 of 1 scenes`). **With a second scene in the file (here the one filled by `import_complete`)
  it crashed Blender 4.5.10 twice** (access violation in `BKE_base_eval_flags` on a depsgraph worker thread,
  right after the operator started). Exporting that second scene alone with `scene.export` worked. So from
  script, export scene by scene (set `window.scene` and `window.view_layer` yourself, `view_layer.update()`,
  save, then `scene.export` under the override) instead of calling `export_all_scenes` on a multi-scene file.
  Cause not established; it may only happen when the operator switches `window.scene` under a script override.
- `export_sbc_type` can change across a save and reload: `references/bpy-recipes/export.md`, "Export through the MCP".
