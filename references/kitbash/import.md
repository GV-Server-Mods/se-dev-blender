# Kitbash from vanilla models first: Importing vanilla models and the antenna crate gotchas

Part of `references/kitbash.md`, which lists the other parts.

## Preferred import: SEUT's own importer [HARD, run on SEUT 1.2.1 / Blender 4.5; through Import Complete also on SEUT 1.2.2-alpha.3 / Blender 5.3]

Use `scene.import` (SEUT's "Import FBX") first; the raw recipe below is the fallback. It converts the FBX with
the bundled FBX2glTF tool, imports it into the active collection, and remaps the materials to SEUT's library.
Run on `CargoContainerSmall.FBX` it took about 24 s and gave a far cleaner result than the raw import:

- 67 objects (55 meshes, 12 empties) under one root `CargoContainerSmall`, root scale 1.0 (the raw import has
  0.01 and a rotation), world Z up, true metres; 97 material slots in total (at most 4 per mesh, not ~100);
  materials are the linked library ones, with one stray local `Material` to delete; a single `UVMap` layer;
  custom normals kept, so no smoothing pass is needed.
- Highlight empties already have their `seut.highlight_objects` link, `CUBE` display, size 0.5.
- **It also gives the clean vanilla look**: the port frame comes out as `PaintedMetal_Yellow` 272, `Metal_Dull`
  476, `Conveyor` 2, the keypad frame and text banner as `PaintedMetal_Darker` only, and the grey outer frame as
  `PaintedMetal_Colorable` only. The raw FBX import instead gives `PaintedMetalScratched_*` on a share of the
  faces, which is what the owner saw as scratched edges that vanilla does not have (see "Match the vanilla look").
  So the importer's mapping is the one that matches the game. Why [HARD, SEUT source `seut_ot_remap_materials.py`,
  `seut_text.py`]: the remap after import swaps every `...Scratched_...` material for the same name without
  `Scratched` when the library has it, under the file setting **Fix Scratched Materials** (on by default, in the SEUT
  panel). It also strips a `.001`-style suffix when the library has the base name, so W3 strays such as
  `Atlas3_Colorable.001` to `.006` and `GratingMetallic.001` land on the library materials.

```python
imp = getattr(bpy.ops.scene, 'import')          # `import` is a Python keyword
vl = scene.view_layers[0]                       # make the scene's Main layer collection active first
with bpy.context.temp_override(scene=scene, view_layer=vl, window=win, area=area, region=region):
    imp(filepath=FBX)                           # wrap in contextlib.redirect_stdout if it is chatty
```

Gotchas:
- **Object names are global to the .blend.** If an object of the same name already exists in another scene,
  Blender names the import's copy `Name.001`, and the highlight links of the imported empties then resolve to
  the *old* same-named objects: W007 "different parent objects" on export, for 8 of 12 empties in the test.
  Import into a scene of a clean file, or delete earlier imports of the same model first, and check
  `empty.seut.highlight_objects[0].obj.parent` equals `empty.parent`.
- The imported root is a mesh with the whole container as children, so keep the parts you want, reparent them
  under your own single root (E031), and delete the rest, as in step 3 onward below. Delete the imported scene,
  unused materials and the stray `Material` afterwards.
- A direct export of the imported model with no changes works (MWM written), so it is a safe base to cut down.
- **Materials with no library match stay local** [HARD, SEUT source; W3 names from Keen's XMLs]: the remap above
  only finds names the library has. W3 models also carry `VoidMaterial` and `VoidMaterial.001` (not in SEUT's library
  yet: `vanilla-materials.md`) and strays with no textures at all in Keen's XML (`ZenUV_Generic_Material.002` in
  `WarheadReskinSmall`, `SE_Blocks_PBR Slot #1`). After an import, list the mesh materials with no `library` and
  deal with each before export: VoidMaterial as described there, a stray by moving its faces to the material it
  should have been. Left as it is, a stray draws a dull black that takes no paint [HARD, VRage.Render11 code read; not
  seen in game]: a texture with an empty name gets the renderer's defaults, which are black with no metalness
  (`ZeroTex`), a flat normal with zero gloss, ambient occlusion 1 with no glow and no paint, and fully opaque.
- **SEUT leaves a `.glb` beside every FBX it imports** [HARD, SEUT source `seut_ot_import.py`; seen in the ModSDK
  folder]: it converts through glTF, and the add-on preference **Keep GLB Files** (on by default) keeps the
  file to make the next import faster. So the SDK's `OriginalContent\Models` collects `.glb` files that are not Keen's.
  Turn the preference off, or delete them when done.

## Import Complete on a vanilla model [HARD, run on SEUT 1.2.1 / Blender 4.5.10 on W3 flare launchers, 2026-11-17, and on SEUT 1.2.2-alpha.3 / Blender 5.3 on `ArtilleryCannon`, 2026-12-01]

`scene.import_complete` (recipe: `references/bpy-recipes/moving-parts.md`, "`import_complete` and `export_all_scenes`") brings in the main
model, its LOD1-3, every build stage and each stage's LODs, and sets the collision collection's `hkt_file` to Keen's
main `.hkt`, so the block needs no collision objects: the exported `.mwm` carries the Havok data. It skips Keen's
stage `.hkt` files, and neither they nor stage collision objects are needed [HARD, SEUT source
`seut_ot_import_complete.py`, `seut_ot_export.py`; MD5 of the SDK files]: at export SEUT copies Main's `.hkt` to every
build stage that has no collision of its own, and Keen's stage files are almost always byte copies of the main one
anyway (2,305 of 2,506 in the ModSDK). A BS collision collection left empty stops that copy, and that stage then
falls back to box collision. Traps:

- It needs a SEUT main scene first (`sceneType`, then `recreate_collections`). Outside one, `scene.import` raised
  `KeyError 'SEUT'` in `remap_materials`.
- It sets SEUT's default LOD distances (25 / 50 / 100 m), not Keen's. Copy the distances from Keen's XML
  (`block-scenes.md`, "Vanilla reference numbers").
- In a small-grid scene it can leave `gridScale` on `'large'` (seen twice). Set `gridScale = 'small'` again after it.
- Setting `subtypeId` on a scene that is not the window's scene did not rename it. Make the scene active
  (`window.scene = sc`) first.
- **Plural `Constructions` file names make it fail** [HARD, SEUT 1.2.1 and 1.2.2 source; run on SEUT 1.2.2-alpha.3 /
  Blender 5.3 on `ArtilleryCannon`, 2026-12-01]: most W3 stages are `<Name>Construction_N[_LODm]`, which it reads,
  but `ArtilleryCannon` and `ArtilleryTurret` use `<Name>_ConstructionsN`. Its `determine_fbx_type` looks for digits
  right after `_Construction`, finds the `s`, and raises `TypeError: 'NoneType' object is not subscriptable`. The
  import stops at the first stage file, so only Main is filled: no LODs, no stages. Run it on a scratch copy of the
  files with the stages renamed `<Name>Construction_N` (`ArtilleryCannon_Constructions1_LOD2.fbx` becomes
  `ArtilleryCannonConstruction_1_LOD2.fbx`): that run imported 17 of 17 files and filled LOD1-3, BS1-3 and every BS
  LOD. A second Import Complete in the same Blender after the failed one crashed it once (access violation, cause
  not established), so rerun it in a fresh Blender, and save first in a live one.
- **To keep Keen's build stages unchanged**, delete the BS and BS LOD contents after the import [HARD, run]:
  `recreate_collections` brings back empty BS collections, the export skips them, and the SBC keeps Keen's
  `BuildProgressModels` entries, which point at the vanilla stage `.mwm` files. Each stage then uses the collision
  stored in that vanilla `.mwm`, since a block's collision model is its current stage model [HARD, game code
  `MyCubeBlock.Init`, `MyCubeBlockCollector`]. That matters only where the finished block's shape differs from the
  vanilla one.

## Raw import recipe, fallback [HARD, run on SEUT 1.2.1 / Blender 4.5; not rerun on 5.3]

Import into a throwaway scene, keep what you want, and clean up. A raw import is messy: it gives every
mesh a slot for every material in the file (about 100), creates the materials as plain local copies, and
leaves thousands of unused materials behind.

```python
import bpy, io, contextlib
FBX = r"<ModSDK>\OriginalContent\Models\Cubes\large\CargoContainerSmall.FBX"
MAT = r"<SEUT Assets>\Materials\Materials.blend"
before = set(bpy.data.objects.keys())
tmp = bpy.data.scenes.new("kb_tmp"); bpy.context.window.scene = tmp
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    bpy.ops.import_scene.fbx(filepath=FBX)                # prints thousands of lines otherwise
new = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in before]
meshes = [o for o in new if o.type == 'MESH']

# 1. drop the unused material slots on every mesh. Clearing the slots resets every face's material index to 0,
#    so save the new indices first and write them back after the slots are rebuilt.
def trim_slots(me):
    idx = [p.material_index for p in me.polygons]
    used = sorted(set(idx))
    mats = [me.materials[i] for i in used]
    remap = {old: new_i for new_i, old in enumerate(used)}
    new_idx = [remap[i] for i in idx]
    me.materials.clear()
    for m in mats: me.materials.append(m)
    for p, i in zip(me.polygons, new_idx): p.material_index = i
for o in meshes: trim_slots(o.data)

# 2. swap the local copies for the linked vanilla materials (names match)
names = sorted({m.name for o in meshes for m in o.data.materials if m and not m.library})
with bpy.data.libraries.load(MAT, link=True) as (src, dst):
    dst.materials = [n for n in names if n in src.materials]
linked = {m.name: m for m in bpy.data.materials if m.library}
for o in meshes:
    for i, m in enumerate(o.data.materials):
        if m and not m.library and m.name in linked: o.data.materials[i] = linked[m.name]
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
```

Result in the test: 13 materials used, all 97 slots remapped to linked library materials, none missing,
3131 data blocks purged. Then, after the code's steps 1 and 2:

3. Move the parts you keep into the block. The imported root has scale 0.01 (the meshes are in cm), so
   unparent each kept object keeping its world transform, then apply scale:
   `mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw`, then select it and
   `bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`. Link it into `Main (...)`
   with `main.objects.link(o)` and unlink it from the throwaway scene. World size is true metres
   afterwards (a `LargeConveyorFrame` piece measures 2.0 x 0.28 x 2.0 m).
4. Reparent the kept parts under your block's single root object (E031), delete the throwaway scene
   (`bpy.data.scenes.remove`) and purge orphans again.
5. Rename or delete vanilla empties you copy. Their names carry over (`detector_conveyor_5`, and `.001`
   suffixes when the name already exists), and object names are global to the file.

**Check the faces keep their materials.** The first version of this recipe cleared the slots before writing
the indices, so every vanilla part ended up with a single material: in game the port frame came out all
yellow, with no door panel texture and no metal handle edges, while the vanilla container beside it looked
right [HARD, owner screenshot]. After trimming, count faces per material on a multi-material part, for
example `detector_conveyor_section_004` imports with four (`PaintedMetal_Yellow` 160,
`PaintedMetalScratched_Yellow` 112, `Metal_Dull` 476, `Conveyor` 2). The same trap applies to LOD meshes
trimmed after a join: fix it the same way, or the LODs and the main model look different.

**Match the vanilla look, not the SDK FBX materials.** The owner compared the kitbashed port with a vanilla
container in game [HARD, owner screenshot]: the vanilla yellow frame is clean, ours had scratch and chip wear
along its edges. The raw FBX import gives 112 faces of the frame `PaintedMetalScratched_Yellow`, and the shipped
`CargoContainerSmall.mwm` also names that material, but SEUT's own importer (previous section) assigns the clean
materials, which matches what the owner sees in the game. If you use the raw route, fix it by hand: swap the scratched slot for `PaintedMetal_Yellow` on that
part and merge the duplicate slot (port frame result: `PaintedMetal_Yellow` 272, `Metal_Dull` 476,
`Conveyor` 2). The owner found the same on the keypad frame (`DoorTerminalFrame`) and the dark text banner
(`TextSign`): vanilla is clean, ours had `PaintedMetalScratched_Darker` on 208 and 196 faces, swapped to
`PaintedMetal_Darker`. The grey outer port frame (`LargeConveyorFrame`, `PaintedMetalScratched_Colorable`) was
left as imported and not compared. Why vanilla looks clean under the scratched names: `vanilla-materials.md`,
"Where Keen's SDK library differs from SEUT's". So on a kitbashed part, use the clean material wherever the FBX names a
scratched one, and do not take the FBX material names for what the game renders.

## Gotchas from the rebuilt antenna crate [HARD, run on SEUT 1.2.1 / Blender 4.5 and exported]

- After `scene.recreate_collections` the scene's only view layer is named `SEUT`. Once you switch the window
  to the throwaway scene, `bpy.context.view_layer` is that scene's `ViewLayer`, and select/active calls on
  objects of the block fail ("ViewLayer 'ViewLayer' does not contain object"). Switch back and use
  `scene.view_layers[0]`.
- Imported vanilla meshes are flat shaded (`use_smooth` false) but carry custom normals, so they already
  look right. Do not run `shade_smooth_by_angle` on them; smooth only the parts you built.
- Vanilla meshes name their UV layer `UVChannel_1`; yours is `UVMap`. Joining them (for a LOD) keeps both
  layers and leaves zeros in the one a part did not have, which gives zero-size UVs. Rename every part's
  single UV layer to `UVMap` before `bpy.ops.object.join()`.
- Raw-imported detector empties have no SEUT highlight link, only a `highlight` custom property holding the
  mesh name. Set `empty.seut.highlight_objects.add().obj = bpy.data.objects[empty['highlight']]` for each,
  and set the empties to `CUBE` display, size 0.5. Their object scale already holds the detector size. This works
  because the empty already has the `highlight` key, which SEUT rebuilds from the list at export [HARD, SEUT source
  `seut_export_utils.py`]; on an empty without the key, use `add_highlight_empty` (`references/interaction-highlights/build-steps.md`, "Build steps").
- The vanilla container has a port frame, panel and terminal on every face. Remove the ones on a face that
  another part covers (the test crate's top, under the tower: `LargeConveyorFrame_005`,
  `detector_conveyor_section_005`, `detector_terminal_section_005`, their text/sign meshes and empties).
- Parts stick out about 0.04 m past the 2.5 m cell (port frames, text signs); the box collision stayed 2.5 m.
  On a mounting face, set the face about 5 cm inside the cell so they end flush (`design-detailing.md`, "Think
  about the neighbours").
- Size: the whole container was 13,929 polygons with the tower parts and the main `.mwm` came to 2.1 MB.
  A joined copy decimated with `ratio 0.25` gave 3,466 polygons for LOD1 and `ratio 0.06` of the big parts
  gave 349 for LOD2. A LOD must be one unparented object per LOD collection, with the materials trimmed to
  the used slots.
- To make a kitbashed block behave like the container (conveyor ports, inventory, terminal, and the debug draw
  of model dummies), give it the container's `TypeId`: `<Definition xsi:type="MyObjectBuilder_CargoContainerDefinition">`
  with `<TypeId>CargoContainer</TypeId>`. A plain `CubeBlock` draws no dummies in the debug overlay
  (`references/interaction-highlights/build-steps.md`, "Build steps").
- **Conveyor-only vs inventory blocks** [owner]: a block with inventory (cargo, refinery, assembler) keeps the full
  cargo hatch from the container; a block conveyored only for routing gets a clean port frame and shutter instead.
  Its detector and shutter: `interaction-highlights.md`, "Conveyor-only blocks" (under "Conveyor connection
  points").
