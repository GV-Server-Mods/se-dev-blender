# bpy recipes for SEUT

Run on SEUT 1.2.1 with Blender 4.5.10 unless a section's tag names SEUT 1.2.2-alpha.3 with Blender 5.3 (or another
version). Tags as in SKILL.md.

Run these through `execute_blender_code`. Work in small steps and return what changed. Blender Lab's MCP returns
`{status, result, stdout}`: assign the data to `result` as a dict (a list is refused), and printed output comes back
as `stdout` [HARD, run 2026-12-01]. A community MCP returns what the code prints.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/bpy-recipes/scene-materials-collision.md` | Scene and collections; Mesh into Main, bevel, UV, material; Link a vanilla material; Collision object; Multi-piece blocks, diagonal members, UVs; Preview renders; Operators seen in the addon source (signatures tested only where noted) |
| `references/bpy-recipes/export.md` | Export through the MCP (From a background Blender, Base section names on the LODs, `export_sbc_type`) |
| `references/bpy-recipes/icons.md` | Icons (Icons without a window, SEUT's icon renderer, Icon style and SE Icon Studio) |
| `references/bpy-recipes/moving-parts.md` | Moving parts between .blend files, LODs from script (`import_complete` and `export_all_scenes`) |
| `references/bpy-recipes/shaped-parts.md` | Shaped parts and booleans (Booleans, Moving vertices of a textured part, Triangle budget, Buried faces) |
| `references/bpy-recipes/unseen-faces.md` | Faces inside open parts (a room, a bay) that no player can see; Joining level faces afterwards |
| `references/bpy-recipes/bevels-shading.md` | Bevels and shading (Flat faces next to smoothed bevels, Shading check, Matching vanilla shading, Edge-only wear) |
| `references/bpy-recipes/decals.md` | Decals from script (Bolt decals, Decal offset, Stripe bands round a cylinder, Rivets, blocks and holes round a faceted part, Mirrored faces, Decals on curved surfaces) |
| `references/bpy-recipes/subparts.md` | Subparts, dummies, mirroring and mountpoints from script (Quick tools) |
