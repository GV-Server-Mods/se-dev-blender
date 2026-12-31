<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png"><img src=".github/assets/banner-light.png" width="100%" alt="se-dev-blender: Model and deploy blocks, props, icons, and characters for Space Engineers."></picture></p>

# se-dev-blender: Space Engineers modeling skill (Blender 4.x / 5.x)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Space Engineers](https://img.shields.io/badge/Space%20Engineers-v1-blue.svg)](https://www.spaceengineersgame.com/)

An agent skill that helps AI coding assistants model and deploy blocks, props, icons, and characters for Space
Engineers (version 1) in Blender 4.x or 5.x — covering hard-surface modeling, driving a live Blender through a
Blender MCP, matching reference images, measured blockouts, Keen's block style, vanilla materials and decals,
icons, character and handheld animation outlines, and `.mwm` export workflows using the third-party
[Space Engineers Utilities (SEUT)](https://github.com/enenra/space-engineers-utilities) add-on.

Independent, unofficial skill; not affiliated with or endorsed by Keen Software House, SEUT, or SEUT's author.
Facts come from the decompiled game code and its content files, the Space Engineers wiki, the ModSDK content,
the SEUT add-on's source, and checks run in Blender 4.5.10 with SEUT 1.2.1 and in Blender 5.3 with SEUT
1.2.2-alpha.3. Every claim in the references is tagged:

- **[HARD]** read in SEUT source, game code, docs or game files, or run, measured or seen and recorded.
- **[SOFT]** inferred, or seen once without a check: verify before relying on it.
- **[owner]** what the user the model was built for (the owner) saw in game or asked for.

`references/sources.md` says where each fact came from and what is still open. Export was run end to end on
Blender 4.5 (model, LODs, build stages, subparts, collision, SBC, icon) and on Blender 5.3 (model, LODs,
collision). Blocks built with the skill have been loaded in game, among them a test cube, two kitbashed cargo
crates, a WeaponCore gatling turret with subparts and kitbashed flare launchers.

## What it covers

- Working in a live Blender through a Blender MCP: look-and-fix loop, hard-surface building order with `bmesh`
  and modifiers, matching reference images, and visual checks.
- Designing and detailing a block from a design doc, measured blockouts from straight-on views, and decals
  snapped to the game's vertex grid so they layer cleanly far from the block centre.
- Keen's block style measured on 60 vanilla models (edges, layers, standard parts, panel lines, bolts, signs,
  materials), so a new block looks like it belongs beside vanilla, and a headless checker that measures a model's
  visible surface against the vanilla ranges. A picture guide with labelled examples is at
  [Keen Block Style](https://claude.ai/artifact/Q3bq4kdc1ut2SMKCLEjHpt).
- Reusing the 165 vanilla materials instead of baking textures, with a catalog of which materials are
  paintable, decal-style, or emissive and how emissive states drive glow.
- Collision rules, LOD and build-stage layout, subparts and dummies, turret and weapon models for
  ConveyorSorter blocks (WeaponCore, ToolCore), and interaction highlights (terminal, inventory, conveyor port)
  tied to real model parts.
- Exporting to `.mwm` with the third-party SEUT add-on: scene, collection, grid, bounding box, mountpoint, and
  mirroring setup scripted through `bpy`, plus the SEUT error and warning catalog with a pre-export checklist.

## Files

The skill is built to load in any agent that reads Agent Skills. `SKILL.md` is a short map, about 6,800
characters with its description (`python tools/check_skill.py --sizes` prints the figure): the workflow, the defaults, and which reference to read when. That keeps it
whole in Cline, which cuts the middle out of any skill over 8,000 characters. Each reference holds one topic
and stays under about 5,000 tokens. A big topic is an index at its usual path plus parts in a folder of the same
name (`references/bpy-recipes.md` and `references/bpy-recipes/`), so links to the old paths still land.

| Path | What it holds |
| :--- | :--- |
| [`SKILL.md`](./SKILL.md) | Workflow, defaults, which reference to read when |
| `references/` | 27 topics, from setup and the build pipeline to Keen's measured style and the decal atlas maps; `SKILL.md` lists each with when to read it |
| `references/*/` | Parts of the big topics: `bpy-recipes`, `atlas-regions`, `keen-style`, `kitbash`, `materials-catalog`, `weapons-turrets`, `interaction-highlights`, `sources` |
| `references/*.json` | Data the scripts read: decal atlas boxes (`atlas-regions.json`) and Keen's style ranges (`keen-rules.json`) |
| `scripts/how.py` | Prints the sections of the skill whose headings have the given words (`python <skill>/scripts/how.py decal offset`), for agents that read files whole |
| `scripts/` | The modelling tools: export with readback, views, icons, decal snapping and search, `.mwm` readers, LOD scoring, Keen style check, measured blockouts, drift check. `references/tools.md` says which to use for what; each docstring gives its call |
| `tools/check_skill.py` | Maintainer check: size budgets, frontmatter limits, every path and every quoted section reference |
| `tests/` | Unit tests for the plain-Python tools: `python -m unittest discover tests`; `blender_*.py` run in Blender (`blender -b --factory-startup --python tests/<file>`) |
| `evals/` | Test prompts with graders for whole builds |

## Versioning

Semantic Versioning; see [VERSIONING.md](./VERSIONING.md) for what counts as a patch, minor or major change and
the release checklist.

## Installation

Clone the repository into a folder named `se-dev-blender` (the name must match the skill's `name`; Cline skips a
skill whose folder name differs) inside a folder your agent scans for skills:

```bash
git clone https://github.com/GV-Server-Mods/se-dev-blender.git ~/.agents/skills/se-dev-blender
```

`~/.agents/skills` is the shared location: every agent in the table below reads it except Claude Code and the
Antigravity IDE. Where each agent looks:

| Agent | User-wide | Per project |
| :--- | :--- | :--- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Cline | `~/.cline/skills/` or `~/.agents/skills/` | `.cline/skills/`, `.clinerules/skills/`, `.agents/skills/`, `.claude/skills/` |
| Codex | `~/.agents/skills/` (`~/.codex/skills/` still works) | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` (trusted folders only) |
| Antigravity | IDE: `~/.gemini/config/skills/`; CLI 2.36 and later: `~/.agents/skills/` | `.agents/skills/` |
| GitHub Copilot (VS Code) | `~/.copilot/skills/`, `~/.agents/skills/` or `~/.claude/skills/` | `.github/skills/`, `.agents/skills/`, `.claude/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` or `~/.agents/skills/` | `.opencode/skills/` |
| Kilo Code | `~/.kilo/skills/` or `~/.agents/skills/` | `.kilo/skills/` |
| Devin Desktop (Windsurf) | `~/.agents/skills/` | |

To use one copy in several agents, link the other folder to it instead of cloning twice:

```bash
ln -s ~/.agents/skills/se-dev-blender ~/.claude/skills/se-dev-blender
```

On Windows a junction needs no admin rights or Developer Mode:

```powershell
cmd /c mklink /J "%USERPROFILE%\.claude\skills\se-dev-blender" "%USERPROFILE%\.agents\skills\se-dev-blender"
```

Folders and limits were read
from each agent's docs and source on 2026-12-03; they change often, so check your agent's docs if a skill does
not show up.

What the skill needs from the agent:
- **Python 3.8 or later** for `scripts/how.py`, `scripts/find_decal.py` and the `.mwm` readers; Blender for the
  rest.
- **A file-read tool.** Most agents read 2,000 lines or about 48 KB per call, Antigravity 800 lines or 46,080
  bytes; every reference fits in one read (`tools/check_skill.py` holds them to it).
  `references/atlas-regions.json` (120 KB) is data for the scripts, not for reading.
- **The skill's folder.** Some agents (Cline among them) give the model the SKILL.md text but not its folder, so
  SKILL.md names the usual places to look.

The Blender sections assume a Blender MCP add-on and a SEUT install. On Blender 5.1 and later that can be
[Blender Lab's MCP](https://www.blender.org/lab/mcp-server/); on 4.x, a community one such as
[mcp-for-blender](https://mcp-for-blender.com/). The skill works with either. The vanilla material paths assume
SEUT's default asset folder, read from the add-on preferences.

## Maintaining

Run these before a commit:

```bash
python tools/check_skill.py          # size budgets, frontmatter, every path and quoted section reference
python -m unittest discover tests    # the plain-Python tools
blender -b --factory-startup --python tests/blender_scene_depsgraph.py   # after a change to a bpy check
blender -b --factory-startup --python tests/blender_bevel_borders.py     # after a change to bevel_borders.py
blender -b --factory-startup --python tests/blender_export_prep.py       # after a change to export_prep.py or decal_snap.py
blender -b --factory-startup --python tests/blender_keen_decals.py       # after a change to keen_check.py
blender -b --factory-startup --python tests/blender_mwm_vs_blend.py      # after a change to mwm_vs_blend.py
blender -b --factory-startup --python tests/blender_seam_grooves.py      # after a change to seam_grooves.py
blender -b --factory-startup --python tests/blender_decal_overlaps.py    # after a change to decal_overlaps.py
blender -b --factory-startup --python tests/blender_seam_joints.py       # after a change to seam_joints.py
blender -b --factory-startup --python tests/blender_icon_render.py       # after a change to icon_render_bg.py
blender -b --factory-startup --python tests/blender_panel_lines.py       # after a change to panel_lines.py or line_ends.py
blender -b --factory-startup --python tests/blender_bend_ends.py         # after a change to bend_ends.py or line_ends.py
blender -b --factory-startup --python tests/blender_build_stages.py     # after a change to scene_checks.py
blender -b --factory-startup --python tests/blender_shading_triangulated.py  # after a change to shading_check.py
blender -b --factory-startup --python tests/blender_shading_round.py     # after a change to curved_runs.py, shading_check.py or vanilla_baseline.py
blender -b --factory-startup --python tests/blender_decal_buried.py      # after a change to decal_buried.py
blender -b --factory-startup --python tests/blender_mesh_faults.py       # after a change to mesh_faults.py
```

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
