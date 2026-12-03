# se-dev-seut: Space Engineers block modeling skill (Blender + SEUT)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Space Engineers](https://img.shields.io/badge/Space%20Engineers-v1-blue.svg)](https://www.spaceengineersgame.com/)

An agent skill that helps AI coding assistants model Space Engineers (version 1) blocks in Blender with the
[Space Engineers Utilities (SEUT)](https://github.com/enenra/space-engineers-utilities) add-on, including
driving a live Blender 4.x or 5.x through a Blender MCP.

It is not affiliated with Keen Software House or the SEUT authors. Facts come from SEUT's source, the
decompiled game code and its content files, the Space Engineers wiki, the ModSDK content, and checks run in Blender 4.5.10 with SEUT 1.2.1 and in Blender 5.3
with SEUT 1.2.2-alpha.3. Every claim in the references is tagged:

- **[HARD]** read in SEUT source, game code, docs or game files, or run, measured or seen and recorded.
- **[SOFT]** inferred, or seen once without a check: verify before relying on it.
- **[owner]** what the user the model was built for (the owner) saw in game or asked for.

`references/sources.md` says where each fact came from and what is still open. Export was run end to end on
Blender 4.5 (model, LODs, build stages, subparts, collision, SBC, icon) and on Blender 5.3 (model, LODs,
collision). Blocks built with the skill have been loaded in game, among them a test cube, two kitbashed cargo
crates, a WeaponCore gatling turret with subparts and kitbashed flare launchers.

## What it covers

- SEUT scene, collection, grid, bounding box, mountpoint and mirroring setup, scripted through `bpy`.
- Collision rules, LOD and build-stage layout, subparts and dummies, turret and weapon models for
  ConveyorSorter blocks (WeaponCore, ToolCore).
- Reusing the 165 vanilla SEUT materials instead of baking textures, with a catalog of which materials are
  paintable, decal-style, or emissive and how emissive states drive glow.
- Interaction highlights (terminal, inventory, conveyor port) tied to real model parts.
- The SEUT error and warning catalog with a pre-export checklist.
- Working in a live Blender: look-and-fix loop, hard-surface building order, matching reference images.
- Designing and detailing a block from a design doc, measured blockouts from straight-on views, and decals snapped
  to the game's vertex grid so they layer cleanly far from the block centre.
- Keen's block style measured on 60 vanilla models (edges, layers, standard parts, panel lines, bolts, signs,
  materials), so a new block looks like it belongs beside vanilla, and a headless checker that measures a model's
  visible surface against the vanilla ranges. A picture guide with labelled examples is at
  [Keen Block Style](https://claude.ai/artifact/Q3bq4kdc1ut2SMKCLEjHpt).

## Files

| File | Scope |
| :--- | :--- |
| [`SKILL.md`](./SKILL.md) | Workflow, rules that fail silently, Blender MCP guidance, index of references |
| `references/pipeline.md` | Stage order of a whole build, builder scripts vs the .blend, the freeze |
| `references/bpy-recipes.md` | Tested `bpy` snippets for SEUT scenes, materials, collision, export, icons, shaped parts, bevels, decals and preview renders |
| `references/modeling-rules.md` | Geometry, collision, LODs, empties, mountpoints, mirroring |
| `references/block-scenes.md` | Ideal scene layout, vanilla LOD distances, build stages |
| `references/doors-subparts.md` | Doors and animated subparts, advanced door definition fields |
| `references/characters-and-animation.md` | Outline for characters, creatures and handheld weapon animation controllers |
| `references/weapons-turrets.md` | Sorter turrets, subpart chains, muzzle and camera dummies |
| `references/interaction-highlights.md` | Highlight empties and the vanilla small cargo container example |
| `references/materials.md`, `materials-catalog.md`, `vanilla-materials.md` | Texture types, behaviour catalog, all 165 materials |
| `references/setup.md` | Installing Blender, SEUT, Havok and the ModSDK from scratch, first model, testing in game |
| `references/kitbash.md` | Import recipe for reusing vanilla model parts, tested |
| `references/atlas-regions.md` | UV boxes and tags for each piece of the vanilla decal atlases, and the rules for laying seams, joins and welds (JSON copy: `atlas-regions.json`; search with `scripts/find_decal.py`) |
| `references/keen-style.md` | Keen's measured block style: sizes, spacing and placement on newer and classic vanilla blocks |
| `references/design-detailing.md`, `turret-design.md` | Designing and detailing a block (design doc, blockout, decals, review checks); turret specifics |
| `references/measured-modelling.md` | Blockouts measured from straight-on views: reference sheet, silhouette and landmark checks, critic |
| `scripts/` | Atlas region map generators; `rebuild_check.py` (whole-model drift check), `decal_snap.py` (snaps decals to the game's vertex grid), `ortho_measure.py` (silhouette and landmark check), `mwm_dummies.py` (reads an exported model's dummies), `mwm_normals_vs_vanilla.py` (compares an exported model's normals with the vanilla model it was built from), `restore_cut_normals.py` (rebuilds a vanilla mesh an Exact boolean welded, from its pre-cut copy), `icon_render_bg.py` (SEUT-style icon from a background Blender, no window; Blender 4.x and 5.x, optional subparts and auto-framing), `views.py` (the model from several angles in one small tiled image, live through any MCP or in a background Blender; fills in for `look` on MCPs without one), `keen_check.py` (checks a model against `keen-style.md` on its visible surface, using the vanilla ranges in `references/keen-rules.json`), `keen_vanilla_rules.py` (rebuilds those ranges from the 60 vanilla models after a game update), `export_scenes.py` (exports from a background Blender: builds the export mesh in memory with `export_prep.py`, `triangulate.py`, `drop_degenerate.py` and `decal_snap.py`, checks it, exports, reads it back; never saves the .blend), `mwm_vs_blend.py` with `mwm_mesh.py` (lists faces an export lost), `lod_switch.py` (scores each LOD switch at the size the game draws it), `bg_worker.py` with `bw.py` (one background Blender kept open for checks) |
| `references/errors.md` | SEUT error codes and fixes |
| `references/hard-surface.md`, `reference-images.md` | Modeling technique and working from pictures |
| `references/sources.md` | Provenance, what the owner confirmed in game, and what is still open |

## Versioning

Semantic Versioning; see [VERSIONING.md](./VERSIONING.md) for what counts as a patch, minor or major change and
the release checklist.

## Installation

Clone into your agent's skills folder, for example for Claude Code:

```bash
git clone https://github.com/GV-Server-Mods/se-dev-seut.git ~/.claude/skills/se-dev-seut
```

The Blender sections assume a Blender MCP add-on and a SEUT install. On Blender 5.1 and later that can be
[Blender Lab's MCP](https://www.blender.org/lab/mcp-server/); on 4.x, a community one such as
[mcp-for-blender](https://mcp-for-blender.com/). The skill works with either. The vanilla material paths assume SEUT's default asset folder, read from the add-on preferences.

## Credits

- Space Engineers Utilities (SEUT) belongs to its authors; the add-on's behaviour here was read from its
  source and the Space Engineers wiki.
- The install steps, first-model workflow, icon render and entity-component notes in `references/setup.md`
  draw on the YouTube tutorial series by **Chipstix213** (SEUT setup for Blender, The First Model, The Next
  Steps, Advanced Door parts 1 and 2, Custom Character, weapon animation controller), as do
  `references/doors-subparts.md` and `references/characters-and-animation.md`. Thank you for the walkthroughs.
- The tip about exporting a grid from the game with Ctrl+Alt+E (`references/kitbash.md`) came to the owner from
  the player **Brd**, with a video by Chipstix213.

## License

MIT, see [LICENSE](./LICENSE).
