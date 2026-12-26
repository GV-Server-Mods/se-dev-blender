# bpy recipes for SEUT: Scene, mesh, materials, collision, multi-piece blocks

Part of `references/bpy-recipes.md`, which lists the other parts.

## Scene and collections [HARD, run]

```python
import bpy
sc = bpy.data.scenes.new("tmp")
bpy.context.window.scene = sc
s = sc.seut
s.sceneType = 'mainScene'      # also 'subpart', 'item' (ammo, components), 'character', 'character_animation', 'planet_editor' (read the enum)
s.subtypeId = "MyBlock"        # ASCII only; renames the window's scene (context.scene), so set window.scene first
s.gridScale = 'large'          # or 'small'
s.bBox_X, s.bBox_Y, s.bBox_Z = 1, 1, 1   # in grid cells, not metres
bpy.ops.scene.recreate_collections()
sc = bpy.data.scenes["MyBlock"]          # the scene was renamed
```

**Set `subtypeId` once per scene, with that scene in the window.** SEUT's update works on `context.scene`, whichever
scene you set. If another scene then holds the window scene's id, SEUT renames the window's scene to `<id> (<scene name>)`;
when that passes 45 characters it puts the old name back and starts again, until Blender dies with a stack overflow
and no Python error [HARD, SEUT `seut_scene.py` `update_subtypeId`; seen in Blender 5.3]. For a silent crash, run
`faulthandler.enable(open("fault.txt", "w"))` first: plain `enable()` fails, since Blender's stderr has no `fileno`.

Collections created for a main scene (SubtypeId in brackets): `Main`, `Collision - Main`, `LOD1..LOD3`
(`LOD distance` 25 / 50 / 100 by default, each doubling), `BS1..BS3`, `BS1_LOD1`, plus the view layer
named `SEUT`. Find them by type, never by display name:

```python
def seut_col(sc, col_type, index=0, ref=None):
    for c in bpy.data.collections:
        if c.seut.scene is sc and c.seut.col_type == col_type and c.seut.type_index == index and (ref is None or c.seut.ref_col == ref):
            return c
main = seut_col(sc, 'main')
hkt  = seut_col(sc, 'hkt', 1, main)      # collision for Main has type_index 1
lod1 = seut_col(sc, 'lod', 1, main)      # pass ref=main for LODs (below)
```

`LOD1` (ref Main) and `BS1_LOD1` (ref BS1) are both `lod` with `type_index` 1. Without `ref=main` the lookup
can return `BS1_LOD1`, and the LOD mesh lands in the build-stage collection while `LOD1` stays empty; SEUT
raises no warning [HARD, hit in a test run]. After filling LODs, list each collection's object count to check.
Empty `LOD3` and `BS1..3` collections export without complaint.

`col_type` values: `seut main hkt lod bs mountpoints mirroring render`. Data lives in `col.seut`
(`lod_distance`, `ref_col`, `type_index`).

## Mesh into Main, bevel, UV, material [HARD, run]

```python
import bmesh
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.5)      # large cell
me = bpy.data.meshes.new("Armor"); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("Armor", me); main.objects.link(ob)
bpy.context.view_layer.objects.active = ob
# modifier_apply needs the object selected and active
```

Apply modifiers (Bevel, Mirror) before export or collision: unapplied modifiers on collision objects are
E034. Use `uv.smart_project` only as a starting point; real blocks need islands placed on atlas regions.

## Link a vanilla material [HARD, run]

```python
path = r"<SEUT Assets>\Materials\Materials.blend"   # read the real folder from preferences (asset_path, below)
with bpy.data.libraries.load(path, link=True) as (src, dst):
    dst.materials = [n for n in src.materials if n == "PaintedMetal_Colorable"]
ob.data.materials.append(bpy.data.materials["PaintedMetal_Colorable"])
```

Linked materials are read-only. Textures resolve relative to the library
(`//..\Textures\Models\Cubes\<name>.TIF`), so keep the library in `<SEUT Assets>\Materials`.
Preferences: `bpy.context.preferences.addons['space-engineers-utilities'].preferences` has `asset_path`,
`game_path`, `havok_path`, `mwmb_path`, `quick_tools`.

## Collision object [HARD, run]

```python
col = bpy.data.objects.new("Collision1", bpy.data.meshes.new("c1"))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.5); bm.to_mesh(col.data); bm.free()    # the model's full extent
col.data.uv_layers.new(name="UVMap")   # bmesh meshes have no UVs; without one MwmBuilder fails (E044)
hkt.objects.link(col)
bpy.context.view_layer.objects.active = col
bpy.ops.object.select_all(action='DESELECT'); col.select_set(True)
bpy.ops.rigidbody.object_add()
col.rigid_body.collision_shape = 'BOX'      # BOX, SPHERE, CAPSULE, CYLINDER, CONVEX_HULL only
```

Apply scale and rotation first, because the rigid body does not follow them afterwards. Keep the object at
the origin too: build the mesh where the shape belongs (or bake with `o.data.transform(o.matrix_world);
o.matrix_world = Matrix()`), because the exported shape ignores the object's location [HARD, seen in game].

## Multi-piece blocks, diagonal members, UVs [HARD, built and exported in two test runs]

Main needs one unparented top-level object (E031). For several solids (rails plus a brace), build each as a
box in one bmesh and join them into a single mesh, or parent the parts under one root object or empty. Joined
bmesh boxes need no boolean; overlapping ends are fine for a game model.

```python
import bmesh, math
from mathutils import Matrix, Vector

def add_box(bm, size, center=(0, 0, 0), rot_y_deg=0.0):
    """Box of size (x, y, z) in metres, centred at `center`, rotated about Y by rot_y_deg."""
    m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(rot_y_deg), 4, 'Y') @ Matrix.Diagonal((*size, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)

def box_project_uv(bm, uv_per_metre, origin=0.37):
    """Per-face box projection at a fixed texel density; overlapping islands are fine on tiling materials.
    `origin` is an offset: 0.5 puts every 2.5 m cell edge exactly on UV 0.0 at 0.4 UV/m and triggers W002."""
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for l in f.loops:
            l[uv].uv = (l.vert.co[a] * uv_per_metre + origin, l.vert.co[b] * uv_per_metre + origin)
```

Start armor-style blocks at about 0.05 UV per metre [SOFT: extrapolated] (`materials.md`); functional blocks take the
measured value in `references/keen-style/materials.md`, "Material shares and mapping". Check the result per triangle: `sqrt(uv_area / world_area)` is the UV per metre.

Collision for angled members: make one collision mesh per piece (a box is fine for an axis-aligned rail),
and for a diagonal member build the same rotated box, apply rotation and scale, then set the rigid body
shape to `CONVEX_HULL` (a rotated Box or Cylinder would ignore the rotation). A rail pair plus a brace is three
objects, well under the limit of 10. Collision meshes need UVs too (add the same box projection; any real,
non-degenerate coordinates work).

Size each collision mesh to the model's real extent: a block that fills its cell gets a full 2.5 m cube.

## Preview renders

Workbench in Texture mode shows only one image of a SEUT material (often the mask) and exaggerates wear; EEVEE
(`BLENDER_EEVEE_NEXT` in 4.5, `BLENDER_EEVEE` in 5.x) with a sun lamp and a grey world reads closer to the game, but
the in-game shader still differs. To check a model, use the MCP's own `look` or `scripts/views.py` (`references/tools.md`, "Use
these tools first"); the traps below are for renders you set up yourself.

- **Hide LOD and collision objects in preview renders** [HARD, seen]: once `LOD1`/`LOD2` and collision are filled
  they render on top of Main in the same place, and the z-fighting shows as hatched streaks that look like a
  shading fault. A collision cylinder drew over a cut-in bay, filled its gaps and put false lines and notches on
  every part, and two critic rounds reported them as modelling faults. A render (`bpy.ops.render.render`) ignores
  the viewport hide (`layer_collection.hide_viewport`), so set `hide_render` on everything outside Main for the
  render and restore it afterwards, looping over a copied list (`references/bpy-recipes/moving-parts.md`, "Moving parts between .blend files, LODs from
  script", crash rule). `views.py` renders only the `collection` or `objects` you pass. `scene.ray_cast` hits
  the LOD copies too [HARD, 2026-12-02]: skip hits on `_LODn` objects, or build a `BVHTree` from one collection.
- **Judge holes with backface culling on** [HARD, 2026-12-02]: Workbench draws back faces unless
  `scene.display.shading.show_backface_culling` is True, so a render can show a face's inside through a hole the
  game shows as sky. The game never draws a face from behind.
- **A render that saves nothing** [HARD, run on Blender 5.3 with SEUT 1.2.2-alpha.3, 2026-11-29]: a SEUT scene
  has a compositor node group set (`scene.compositing_node_group`), and while `render.use_compositing` is on,
  `bpy.ops.render.render(write_still=True)` returns FINISHED and writes no file. Turn `use_compositing` off for
  the render (the sequencer made no difference), set `image_settings.file_format = 'PNG'`, and pass
  `scene=scn.name`, or the operator renders the window's scene.
- **Turn decal shadows off in EEVEE renders** [HARD, game code; seen in a render]: EEVEE lets a decal quad cast
  a shadow, so a vent quad 6 mm off its face drew a dark box round the vent. The game draws no decal into its
  shadow maps (`MyDepthRenderPass.GetDepthPartType`: DECAL, DECAL_NOPREMULT and DECAL_CUTOUT are NOT_DRAWN). Set
  `visible_shadow = False` on every object whose materials are all decals before rendering.

## Operators seen in the addon source (signatures tested only where noted)

`scene.recreate_collections`, `scene.create_collection`, `scene.add_mountpoint_area`, `scene.add_dummy`,
`scene.add_preset_subpart`, `scene.add_custom_subpart`, `object.add_highlight_empty` (tested, see
`references/interaction-highlights/build-steps.md`, "Build steps"), `object.create_material`, `object.remapmaterials`, `wm.import_materials`,
`wm.convert_textures`, `scene.export` (tested, `references/bpy-recipes/export.md`), `scene.export_all_scenes`, `scene.export_materials`,
`scene.import_complete`,
`quicktools.add_bevels`, `quicktools.remove_bevels`, `quicktools.apply_transforms`,
`quicktools.mirror_apply`, `quicktools.origin_to_selected`, `quicktools.cut_and_solidify`,
`quicktools.apply_construction_material`, `scene.update_subpart_instances`.

Mirroring and mountpoint modes are toggles on `scene.seut` (`mirroringToggle`, `mountpointToggle`); the
wiki says turning the mode off saves the values. Both work from script (`references/bpy-recipes/subparts.md`); the values
(`mountpointAreas`, `mirroring_X/Y/Z`) are exported to the SBC (see `references/bpy-recipes/export.md`, "Export through the MCP").
