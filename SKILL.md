---
name: se-dev-blender
description: >-
  Model and deploy blocks, props, icons, and characters for Space Engineers 1 in Blender 4.x or 5.x: driving a
  live Blender through a Blender MCP (execute_blender_code, look, get_scene_info), hard-surface modeling with
  bmesh and modifiers, matching reference images and blueprints, measured blockouts, Keen block style, UVs on
  vanilla materials and decal atlases, emissive and paintable materials, collision (HKT), LODs and build stages,
  mountpoints, mirroring, subparts and dummies, turret and weapon models (ConveyorSorter, WeaponCore, ToolCore),
  interaction highlights, character/handheld animation outlines, icons, and exporting to MWM with the third-party
  SEUT addon (including SEUT E0xx / W0xx errors). Use it whenever the user mentions making a block, armor piece,
  turret model, character model, SE model, modeling from a picture, Blender MCP, icons, or exporting to MWM.
license: MIT
compatibility: Python 3.8 or later; Blender 4.x or 5.x (with the third-party SEUT addon for export); a Blender MCP for live work.
---

# Space Engineers block modeling in Blender (4.x and 5.x)

Independent, unofficial skill; not affiliated with or endorsed by SEUT or its author.

Space Engineers ignores Blender's look: shape, UVs, material *name*, collision, bounding box, and empties
ship in the exported `.mwm` and SBC block definition. Model for those.

**Files.** `<skill>` means this skill's folder, the one holding this SKILL.md (if unsure,
search for `se-dev-blender/scripts/how.py`). Read only what the task needs:
`python <skill>/scripts/how.py <heading words>` prints the sections whose headings have all the words
(`--list --file <name>` shows one file's headings). Tags: [HARD] read in source or measured, [SOFT] inferred (verify it), [owner] what the user
the skill was built with saw in game or asked for (`references/sources.md`).

**Through a Blender MCP** (nearly every task), read `references/live-blender.md` first, before any call: every
call changes the user's file, so checkpoint before risky edits and never delete their objects unasked. **Then, for a modelling, checking or export task**
(a quick question needs only how.py), read `references/tools.md` (scripts that do routine checks in one
call) and the "At a glance" list in `references/silent-failures.md` (rules that break a block with no error;
most bite while modelling). Read that file's full rules before the first export.

## Workflow

**Name the stage [owner].** The numbers below are steps; a build's stages are the 14 in `references/pipeline.md`.
Every couple of turns, check the work against that list and end the reply with the stage, what is left in it, and the
next one. When a request, or your own next idea, belongs to another stage, say so at once with what it costs, then let
the user choose.

0. **Not installed** (Blender, SEUT, Havok, ModSDK, textures) or an export path fails: `references/setup.md`.
1. **Scene.** New scene, `scene.seut.sceneType = 'mainScene'`, `subtypeId`, `gridScale` (`'large'`/`'small'`),
   then `bpy.ops.scene.recreate_collections()`. Setting `subtypeId` renames the scene: look it up again.
   `gridScale` sets only the build size; the exported grid is `export_largeGrid` / `export_smallGrid`.
   Recipes: `references/bpy-recipes.md`.
2. **Size first.** A cell is 2.5 m (large) or 0.5 m (small) [HARD, `seut_bbox.py`]; `bBox_X/Y/Z` count cells; the
   origin is the block centre, so a 1x1x1 large block spans +-1.25 m. Metres, export scale 1.0 unless the user
   says otherwise.
3. **Model into `Main (<SubtypeId>)`**: one unparented object per exported collection (E031), details parented
   under it. **Kitbash first**: import vanilla parts with SEUT's `scene.import`, not the raw FBX importer
   (`references/kitbash.md`); build only what no vanilla part covers, then bevel and smooth shade it. Past a
   plain box, follow `references/pipeline.md` and `references/design-detailing.md`, sized to
   `references/keen-style.md`. Rules: `references/modeling-rules.md`.
3b. **Decals**: read `references/decals.md` before detailing any surface. Every flat detail is a vanilla decal
   first, offered unasked, 1.5 mm off the surface, never stacked; the user picks from a contact sheet.
   Find a piece by name or kind: `python <skill>/scripts/find_decal.py <words>`.
4. **UVs, then a linked vanilla material**; never bake (`references/materials.md`).
5. **Collision** in `Collision - Main (...)`: at most 10 convex pieces inside the bounding box, rigid body Sphere,
   Capsule, Cylinder, Box or Convex Hull, cheapest first (`references/modeling-rules.md`).
6. **LODs, build stages**, mountpoints, mirroring, interaction points (`references/pipeline.md`, stage 11); icons
   in full colour (or the user's preferred style): SE Icon Studio first, `scripts/icon_render_bg.py` when it fails
   (`references/bpy-recipes/icons.md`).
7. **Hard gate**: export, or offer to, only after `references/pipeline.md` stages 10 and 11 are done and logged
   and the checklist in `references/errors.md` passes [owner: an export offered before stage 10 shipped
   z-fighting its scan would have caught].
8. **Export** with `scripts/export_scenes.py` (runs the export checks and fixes LOD base `_section` names), then give the user in-game test steps: only they can load it. Debug Draw
   "Reload models" covers mesh and texture changes only; after a dummy (highlight, conveyor, muzzle), subpart or
   collision change, tell them to restart the game. More: `references/export-and-test.md`.
9. **Save the source with the models.** Run `scripts/mwm_vs_blend.py` on the export folder: `GRAND 0` means the
   .blend matches it. Commit the .blend, the scripts that build it and any .blend those scripts read (a
   `_before_freeze` checkpoint too) together with the `.mwm` files. Check `git status --ignored` on the source
   folder, since an ignore rule can hide one of them; in a public repo, look for packed images first.

**Wrong in game?** Run `scripts/mwm_vs_blend.py` on the export before looking at the .blend, then render the
user's view with backface culling on (`references/export-and-test.md`). Decals that shatter far from the origin:
`references/silent-failures.md`, "The game rounds vertex positions".

## Defaults

- Reuse the 165 vanilla materials in `<SEUT Assets>\Materials\Materials.blend`: link one (`link=True`) and move
  UV islands over its atlas; a model on vanilla textures ships none of its own (`references/vanilla-materials.md`).
- Interaction points outline a real mesh part (`references/interaction-highlights.md`).

## Reference files

`references/<name>.md`; a big topic is an index plus parts in `references/<name>/`.

| Name | Read it for |
|---|---|
| `tools`, `silent-failures` | the scripts to use; rules that fail silently |
| `setup`, `live-blender`, `pipeline` | installing, first model; working through an MCP; stage order and gates |
| `bpy-recipes`, `hard-surface` | scripting scenes, materials, export, icons, bevels, decals; bmesh building |
| `modeling-rules`, `block-scenes` | geometry, collision shapes, LODs, empties, subpart facing; scene layout, vanilla LOD distances; item models (ammo, components, hand tools) |
| `export-and-test`, `errors` | exporting and testing in game; SEUT errors and the pre-export checklist |
| `reference-images`, `measured-modelling` | a picture, blueprint or photo; blockouts from straight-on views |
| `design-detailing`, `keen-style`, `decals` | designing a block; Keen's sizes for ports, vents, signs; decal-first detailing |
| `atlas-regions`, `kitbash` | decal atlas UV boxes, seams; reusing vanilla model parts |
| `materials`, `materials-catalog`, `vanilla-materials` | texture types; paintable, decal, emissive presets; all 165 by name |
| `interaction-highlights`, `doors-subparts` | terminals, keypads, ports; doors, hatches, animated subparts, door SBC |
| `weapons-turrets`, `turret-design` | turret, weapon and tool setup; turret looks |
| `characters-and-animation`, `sources` | characters, handheld weapon animation (outline); where each fact came from |
