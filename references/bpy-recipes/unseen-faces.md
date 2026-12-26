# bpy recipes for SEUT: Faces nobody can see

Part of `references/bpy-recipes.md`, which lists the other parts.

## Faces inside open parts

[HARD, run on a base with Blender 4.5.10 and on a drone bay with Blender 5.3] For faces that no closed solid
buries: a room, a bay, a frame of panels. Faces inside a solid: `references/bpy-recipes/shaped-parts.md`, "Buried
faces". Do both steps; the first alone cuts faces in plain view.

1. **List candidates: faces no reachable place can see.** Fill the air with a grid (8 cm steps, 7 cm clear of any
   face), flood it from outside the model, and send rays from each face to the cells the flood reached. A face no ray
   links to one is a candidate.
   - Aim at reachable places, not at the open sky. In a model with a room, "no ray escapes" also lists every face that
     looks back into the room: 1,041 of 1,946 such candidates showed in a render, against 95 of 817 this way.
   - It stays a candidate list. Rays stop on the back of faces, which the game does not draw, so a player sees
     through a single-sided panel from behind. On the base, a cut that trusted the rays opened strips along the frames.
2. **Cut only what never shows in face-ID renders.** Draw every face into one temp mesh in a flat colour that encodes
   its index, render 1,000+ views round the part plus close views a player could have, and keep every face whose ID
   appears.
   - **One pass is not enough.** Aim the views at the candidates and repeat with new camera places until a pass finds
     almost nothing. On one flat plate, five passes of 600 to 2,100 views each still found visible faces. On a
     symmetric model, keep a face when any of its mirrored or turned copies was seen: the next 1,450 views then found
     one [HARD, run].
   - Take the camera places from the same flood fill. A camera placed at random lands in the hollow between skin and
     liner, or 3 mm off a wall where the near clip opens it, and reports hidden faces as seen.
   - Scene: Workbench, `light = "FLAT"`, `color_type = "VERTEX"`, back faces culled, Standard view transform,
     `render.dither_intensity = 0`, and a FLOAT_COLOR attribute holding the linear value of each sRGB byte.
   - **`render.render` does this in a background Blender, with no window**: `scene.display.render_aa = 'OFF'`, file
     format `TARGA_RAW` in RGB, read with `numpy.fromfile` (skip `18 + data[0]` bytes; the order is blue, green, red).
     About 0.06 s a view at 1400 x 1400, so 3,000 views split over six Blenders take under two minutes.
   - With `render.opengl` in an open Blender, anti-aliasing comes from `preferences.system.viewport_aa`, not the scene,
     and blended edge pixels decode as other faces' IDs: set it `"OFF"` for the run and restore it. Load one image and
     `reload()` it per render (loading and removing one per render crashed Blender 4.5.10 after about 1,400).

A never-seen face may be a duplicate lying level with another face, which the game shows as flicker: cutting it is a
fix, and it shows in the before/after diff as thin triangles. For that comparison, render a warm-up set first:
material-preview renders made right after opening a file differ while shaders compile.

**Tell the user a saving only after step 2.** Counting the "no ray escapes" list promised about 5,700 triangles on the
bay; the cut saved about 1,900.

## Joining level faces afterwards

[HARD, run on Blender 5.3] Join two level faces only where that frees a corner vertex, then dissolve the corner: a join
that frees none saves no triangle. Joining everything level saved no more, made new coplanar pairs that
`scripts/shading_check.py` failed, and moved up to 42 pixels a view instead of 6.
