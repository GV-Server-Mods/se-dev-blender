# Driving the live Blender (MCP)

How to work in the user's open Blender through a Blender MCP. Tags as in SKILL.md.

The user's real Blender session is the workspace, and every call changes their file. Work in small,
checkable steps and leave the scene tidy.

1. **Which MCP.** Two kinds connect to a live Blender, and everything here works with either [HARD, both used]:
   - **Blender Lab's MCP** (server `Blender`, tools `execute_blender_code`, `execute_blender_code_for_cli`,
     `get_objects_summary` and others; Claude Code lists them as `mcp__Blender__*`; Blender 5.1 and later,
     blender.org/lab/mcp-server): run code
     with `execute_blender_code`, which returns `{status, result, stdout}`: assign return data to `result` as a dict
     (a list is refused); printed output comes back as `stdout` [HARD, run 2026-12-01].
     `execute_blender_code_for_cli` runs code on a saved .blend in a background Blender. It has no `look`.
   - **A community MCP** such as `mcp-for-blender` (Blender 3.0 and later, so the one for 4.x): `get_addon_status`,
     `get_scene_info`, `look`, and an `execute_blender_code` that returns what the code prints.
   Start with one short call that returns the Blender version, `bpy.data.filepath` and whether SEUT is loaded
   (`hasattr(bpy.types.Scene, "seut")`). Ask for facts with a short script that returns only the fields you need:
   it costs far fewer tokens than a whole-scene or hierarchy dump. Recipes here print, which works with both; with
   Blender Lab's MCP, `result = {...}` gives structured data. Calls that time out on an idle Blender:
   `references/errors.md`, "Calls time out though Blender is idle".
2. Plan from dimensions and the reference before writing geometry. With a picture, read
   `references/reference-images.md` first: extract proportions into a dimension table, then build to it.
   With straight-on views, measure every blockout pass and have a separate critic review it:
   `references/measured-modelling.md`. Before building a layout you read off a reference (seams, plate breaks,
   decal positions), draw it over an ortho render and get a yes first [owner]: `references/design-detailing.md`,
   step 2.
3. One change per script; print only what you need (names, counts, dimensions).
4. **Check after each meaningful change** with the first tool in `references/tools.md`, "Use these tools first". The MCP's own `look`:
   `mode=angles` with `views` for shape, `shading=wireframe` for topology, `max_size` 400-512 for quick checks.
   `scripts/views.py` [HARD on Blender 5.3, live and background; SOFT on 4.x, written for it] tiles the
   views into one small PNG: `graze` (the low-angle view below), `camera` or any direction; solid, material,
   wireframe, xray or rendered shading; `center` with `distance` for close-ups.
   Compare with the reference, fix the largest difference first. A render the user judges a shape from uses daylight like
   the game's: `references/reference-images.md`, "6. Show a shape choice in the game's light".
   For milestone and critic reviews, include a **low-angle / mount-face grazing view** (catches floating, sunken
   or overhanging parts) and a **wireframe shot** (catches intersecting geometry) alongside the 3/4 and close-up
   views (`design-detailing.md`, `measured-modelling.md`).
   `look`, `mode=angles` included, opens no new window in the Windows taskbar [owner: none seen over a session
   of angle checks]. The windows the owner minded were SEUT's icon previews (`references/silent-failures.md`, "Render icons") and the console window
   of `blender.exe` (launch with `blender-launcher.exe` instead: `references/errors.md`).
   LOD copies and collision sit on top of the Main model, so a bare `look` or render shows them stacked: check
   one collection at a time. For `look`, hide the others (`layer_collection.hide_viewport`) or offset the objects
   for a moment; `views.py` renders only the `collection` or `objects` you pass; for a render, hide the rest as in
   `references/bpy-recipes/scene-materials-collision.md`, "Preview renders" [HARD].
5. Build new work in its own scene; do not delete or reshuffle the user's objects unless asked.
6. **Checkpoint (save a copy, backup) before every risky edit** (reducing segments, deleting faces, moving or re-splitting parts,
   anything that rewrites existing meshes): commit the .blend if the folder is under git, otherwise
   `bpy.ops.wm.save_as_mainfile(filepath="<name>_before_<step>.blend", copy=True)` beside it. Then make the
   change, render and inspect it, and keep it or restore it. Restore one object by copying it back from the
   checkpoint with `bpy.data.libraries.load` (world matrix rules in `references/bpy-recipes/moving-parts.md`, "Moving parts
   between .blend files"), or the whole file by reopening the checkpoint. Blender's `.blend1` holds only the
   previous save, so it is no undo once you save again [HARD: a segment cut that looked wrong had to be
   rebuilt by hand because it was saved over]. Before the first change in a file the user has open, check
   `bpy.data.is_dirty`: with unsaved edits, save the checkpoint with `copy=True` and never save over their file
   unasked.

Script hygiene:
- Look shader nodes up by `type`, never by name (names are localized). Read enum values from `bl_rna`
  instead of hardcoding them.
- Prefer `bmesh` and the data API; operators like `modifier_apply` need the object active and selected.
- After `bmesh.to_mesh`, call `bm.free()`; return to Object Mode before reading mesh data.
- Setting a name-synced property (SEUT SubtypeId) renames the datablock; look it up again by its new name.
- Apply scale before rigid bodies, mirror modifiers or normal edits. Switch scenes with
  `bpy.context.window.scene = sc`; `look` shows the active scene (`views.py` takes `scene=`).
- Never print a mesh's material list or every custom property of an imported FBX: tens of thousands of
  characters. Print counts, then a short slice.
- Send a long report to a file and search the file; a report cut to its first lines loses the totals at its end.
- Study vanilla imports in a throwaway scene, then delete the scene, objects, meshes, images and unused
  materials (materials only drop after their meshes are removed). Raw `bpy.ops.import_scene.fbx` makes
  thousands of junk material slots; SEUT's importer is cleaner.

Hard-surface build order and bmesh and modifier snippets: `references/hard-surface.md`.

Asset libraries (`search_assets`, `import_asset`) and generators (`generate_3d`: Tripo, Hunyuan3D, Hyper3D,
Meshy) are off until the user enables them, and generation can cost credit. Generated meshes are triangulated
with unique baked textures at arbitrary scale, so they do not fit SE's grid or shared atlases; use them as
shape reference at most, and ask before spending credit.
