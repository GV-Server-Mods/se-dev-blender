# Export and in-game testing

How a finished, checked block gets exported and tested in game. Tags as in SKILL.md.

## Export

**Export** (`scene.export`) needs a saved .blend, a mod path and an `...\Models\...` export folder, and a
3D viewport context override, through the MCP or from a background `blender -b` run that borrows the
file's saved window (which leaves the user's open Blender alone). Run end to end on SEUT 1.2.1 (model, LODs,
collision, SBC) and on SEUT 1.2.2-alpha.3 (model, LODs, collision); the exact recipe and its traps are in
`references/bpy-recipes/export.md` ("Export through the MCP"). Export with `scripts/export_scenes.py` in a fresh
background Blender: it builds the export mesh in memory, stops on any check, exports, puts back files whose
only change is MwmBuilder's new 16-byte block, and reads the export back. The .blend keeps its faces as
modelled, the way an artist keeps an editable source and builds the export mesh at export time. The export
itself takes seconds; a slow round lost its time elsewhere. When files change that the user would not expect,
say in one line which tool changed them. Only the user can load the result in game: give them in-game test
steps.

**About a third of a `.mwm` is empty** [HARD, 150 vanilla and 150 mod models measured: 34 % and 32 %]. The file ends in a
run of zero bytes after its last section. The game finds sections by the offset table at the start of the file
(`MyModelImporter.LoadTagData`) and never reads those bytes, so a mod that must get smaller can cut them. In a current
SEUT export the last section is `HKTHash`: its name, then 16 bytes. Cut again after each export: `export_scenes.py` can
no longer tell an unchanged file from a changed one. Variants that look alike from far away can also share LOD files: a
model names each LOD by a path from the folder that holds `Models` (`MyLODDescriptor.GetModelAbsoluteFilePath`).
[SOFT] Trimmed models with shared LODs loaded in an engine run without a picture; nobody has looked at them in game yet.

**Deploy at once, with the game open** [owner]. A running game does not lock a mod's files, so copy each new build into
the Mods folder as soon as it is ready and tell the user to reload. If a copy fails, name the file that failed.
**Exception:** another active branch or project may be deploying to the same mod folder for in-game testing right now,
and your copy would replace the build under test. Look for one before you copy (the repo's other branches and worktrees,
other agent sessions); if you find one, or signs of one, ask the user first.

**Fast in-game loop: name the smallest step that shows the change** [HARD, game code 1.211.019; owner, 2026-12-29, told
to restart after a mesh and texture change: "stop telling me to do this when it isn't needed"]. Go through what this
export changed, take the lowest row that applies, and tell the user only that step:

| Changed | Step |
|---|---|
| Mesh, UVs, materials or LODs, in the main model or a subpart's own file | "Reload models" in the admin Debug Draw menu (offline singleplayer, Alt+F11 on the owner's keys). It has missed subpart changes [owner]; reload the world for those |
| A texture under the same file name | "Reload textures" in the same menu; a world reload can keep the old one |
| Block definitions, mod scripts, sounds, particles, or a model under a new file name | Reload the world |
| Collision, dummies (highlights, conveyor points, muzzles), or a subpart added, moved or removed (its empty is a dummy), when the user is about to test that | Restart the game, or export under a new file name and reload the world |

A mesh or texture change in the same export needs only the reload: tell the user to reload and check the look, and that
the new highlight, muzzle or collision stays old until a restart, so they can save the restart for when they test it.

Why the last row needs more: a world reload empties the renderer's models, but on PC the game keeps each model's dummies
and collision until it closes. So old dummies, or a highlight that stays dark, after a reload are stale data, not a
model fault [owner, 2026-11-17: a corrected port highlight lit up only after a restart].

## When something looks wrong in game

The .blend can look right while its export is wrong, so read the export first [HARD, 2026-12-02: a dozen renders
of a correct .blend came before one readback found a face the exporter had half dropped]:
1. Read the user's screenshot: which part, which side, which way the camera looks.
2. Run `scripts/mwm_vs_blend.py` on the export folder. It lists every face a `.mwm` lacks, per scene and LOD.
3. With a clean readback, render that view with backface culling on
   (`scene.display.shading.show_backface_culling`): the game never draws a face from behind.
4. Relief that looks inside out: look for reversed faces, not mirrored UVs. The game keeps each vertex's handedness, so a
   mirrored UV island lights correctly [HARD, `MyMwmData.CreateAlteredTangents`, `PixelUtils.hlsli`]. It does reverse the
   picture: text, signs and arrows read backwards (`references/bpy-recipes/decals.md`, "Mirrored faces").
5. Undo an editor's work (cull, z-fight fix) only once the readback clears the export.

Give the user the cause in one line as soon as it is found.

## Save the source

An export is finished once its source is in the repo with it.

**Move a .blend with Blender's Save As, not by copying the file** [HARD, tested in Blender 5.3]. It links the material
library by a path relative to itself, so a copy at another folder depth opens with every linked material missing;
Save As rewrites the path. To mend a copied file, set the library's `filepath` to the absolute path and save with
`bpy.ops.wm.save_mainfile(relative_remap=False)`.

1. Run `scripts/mwm_vs_blend.py` on the export folder: `GRAND 0` means the .blend matches the models.
2. Commit the .blend, the scripts that build it and any .blend those scripts read (a `_before_freeze` checkpoint
   too) together with the `.mwm` files.
3. Check `git status --ignored` on the source folder, since an ignore rule can hide one of them.
4. In a public repo, look for packed images first: reference pictures and concept art may not be yours to publish.
