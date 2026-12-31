# Hard-surface build order with bmesh and modifiers

Tags as in SKILL.md.

## Contents
- Order of work
- Snippets
- Common failures

## Order of work

1. **Blockout.** Primitives at exact dimensions from the target table. Correct proportions here beat any
   later detail.
2. **Primary cuts.** Boolean-style cuts done as geometry (bmesh bisect, inset, extrude) or Boolean modifier
   then applied. Keep cuts aligned to the grid.
3. **Bevels.** One bevel width per scale of feature (large, medium, small), sized as in `modeling-rules.md`,
   "Geometry and shading" (about 7 mm on large-grid hard edges), `harden_normals` on. When to apply them:
   `pipeline.md` (they stay live modifiers until stage 10). Edges that must stay sharp get no bevel.
4. **Panel detail.** Decals first (`references/decals.md`). Model an inset or shallow extrude only
   for silhouette, grazing light or collision, and avoid detail smaller than a texel can show.
5. **Topology check.** Count non-manifold edges, loose verts and ngons with bmesh (snippet below; a community
   MCP's `get_scene_info` with `fields=["topology"]` reports the same). Fix non-manifold edges and loose verts
   on geometry you built before export; decal quads and kitbashed vanilla meshes are open by design.
6. **UVs.** Unwrap after the shape is final, at the block's UV density on its tiling vanilla material
   (`PaintedMetal_Colorable` for painted bodies; `materials.md` for armor and the method, `references/keen-style/materials.md`,
   "Material shares and mapping", for functional blocks). Decal atlases go only on flat decal quads (`references/decals.md`).

## Snippets

```python
import bpy, bmesh
# primitive at an exact size, centred
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(2.5, 2.5, 1.2), verts=bm.verts)
me = bpy.data.meshes.new("part"); bm.to_mesh(me); bm.free()

# bevel modifier with hardened normals: about 7 mm on a large-grid hard edge (modeling-rules.md);
# measure the result from the vertices rather than trusting the modifier value
m = ob.modifiers.new("Bevel", 'BEVEL'); m.width = 0.007; m.segments = 2; m.limit_method = 'ANGLE'
m.harden_normals = True
m.loop_slide = False             # on, chamfers beside a boolean cut come out uneven

# inset every selected face, in bmesh (only where a decal will not do)
bmesh.ops.inset_region(bm, faces=[f for f in bm.faces if f.select], thickness=0.05, depth=-0.02)

# mirror about X, merge on the seam
mm = ob.modifiers.new("Mirror", 'MIRROR'); mm.use_axis[0] = True; mm.use_clip = True

# topology check on one mesh, in Object Mode
bm = bmesh.new(); bm.from_mesh(ob.data)
result = {"non_manifold_edges": sum(not e.is_manifold for e in bm.edges),
          "loose_verts": sum(not v.link_edges for v in bm.verts),
          "ngons": sum(len(f.verts) > 4 for f in bm.faces)}
bm.free()
```

## Common failures

- Flipped normals after mirroring: recalculate outside (`bmesh.ops.recalc_face_normals`). After `bm.transform(M)` call
  `bm.normal_update()` first [HARD, run on Blender 5.3]: the transform leaves every `face.normal` as it was, and the
  recalculation then turned 23 of 48 rotated boxes inside out, none after the update. A closed island is inside out when
  its `bm.calc_volume(signed=True)` is negative. Custom normals need more after a mirror:
  `references/bpy-recipes/moving-parts.md`, "Mirroring a mesh in code breaks its custom normals".
- Bevel looks wrong after non-uniform scale: apply scale first.
- Modifier left unapplied when a downstream tool needs real geometry (collision, export): apply it.
- Tiny faces and coincident verts after booleans on geometry you built: `bmesh.ops.remove_doubles(bm,
  verts=built_verts, dist=1e-4)`, with `built_verts` only the vertices of your own faces. Never run it on a
  kitbashed vanilla mesh: it welds Keen's split vertices and ruins the normals (`kitbash.md`, "Cutting into a
  vanilla mesh").
- Verts you saved for later vanish: `bmesh.ops.delete(..., context='FACES')` also removes every edge and vertex
  left without a face, so a corner vertex shared by two face sets you delete in turn is gone after the second
  [HARD, seen: a later lookup raised KeyError]. Use `'FACES_ONLY'` and clean up loose geometry yourself, or
  re-create the verts you still need.
- Filling a cut groove or recess: move its floor verts back onto the surface, then rebuild each facet's strip as
  one face through every vertex on its two edges (no T-junctions), and carry the neighbouring face's UVs on at
  their own rate across it, so a tiling texture shows no band where the groove was [HARD, rendered].
- Face filling the ring between an outer loop and a hole (a frame round a slot), zipped by angle round the hole's
  centre: on a tall narrow hole the two loops' corners come out at different angles, and a triangle spans the hole's
  corner and covers it [HARD, owner saw it as a "texture error" on a glow slot]. Zip by each loop's angle on its
  own half-width and half-height, `atan2((z - zc) / hz, x / hx)`, and check that no ring face covers a point inside
  the hole.
- Triangulating an outline with holes: `mathutils.geometry.delaunay_2d_cdt` fills the holes with output type 0 or 1, and
  types 4 and 5 give the wrong area, when the outlines go in as faces [HARD, run on Blender 5.3; one model's two holes
  came out filled with type 3 as well]. The shading check passes a filled hole. Pass every outline as edges with output
  type 0, then keep the triangles whose centre is inside by an odd-even count over all the edges.
- Cutting faces along a UV line (where a texture repeats or folds): a line that passes 1 to 2 mm from a corner leaves a
  hair-thin piece, which the game's vertex rounding (`silent-failures.md`, "The game rounds vertex positions") collapses,
  and its long neighbours no longer share an edge: four see-through cracks, 3.8 m in all, about 8.7 m from
  the model origin [HARD, measured in the `.mwm`]. Count a corner within about 2 mm of the line as on it and cut nothing there.
  `scripts/export_scenes.py` lists the cracks as `SEE-THROUGH GAPS` but still writes the model.
- Decals draped across several faces (projected along one direction onto each face, cut where faces meet, offset
  along the mitred normal at the creases): a piece under about 1 mm² where a cut meets a mitre folds, because its
  crease point moves off both faces, and its tangent frame flips [HARD, measured]. Delete such slivers after building;
  the hole they leave is too small to see. Larger ones fold too where three folds meet (4.5 mm² [SOFT, built]), so also
  drop any piece whose own normal points against its face's.
