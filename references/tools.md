# Use these tools first

Read this at the start of every modelling, checking or export task. Tags as in SKILL.md. `<skill>` is the skill's folder (SKILL.md, "Files");
run every script by its full path, `python <skill>/scripts/<script>.py`, from any working folder.

The scripts do routine checks in one call and leave the scene as they found it. Reach for them before an MCP's
ready-made tools; each script's docstring gives its exact call.

| Job | Tool |
|---|---|
| See a model after each change: any angle, close-up, grazing view, wireframe | The MCP's own `look`, otherwise `scripts/views.py`, live (sees unsaved edits) or background (the saved file). Not Blender Lab's screenshot or render tools |
| Render a block icon | SE Icon Studio first; when it fails, `scripts/icon_render_bg.py`, background (full colour by default; `--subparts`, `--fit`, `--blue`, `--scene-style`); not SEUT's `icon_render_preview`, which opens a window per render |
| Export: build the export mesh in memory, check it, export, fix LOD base section names and BS `muzzle_*.001` dummy names, read back faces & dummies; the .blend is never saved | `scripts/export_scenes.py`, a fresh background Blender per export (runs `export_prep.py`, `shading_check.py`, `scene_checks.py`, `triangulate.py`, `drop_degenerate.py`, `decal_snap.py`, `mwm_vs_blend.py`, `mwm_dummies.py`, `sbc_emissive.py`, `decal_buried.py`); never call `scene.export` on the .blend as modelled, or save prep steps into it |
| Check shading, custom normals, clamped bevels, decal UVs and coplanar z-fighting across Main and LODs | `scripts/shading_check.py`, background (`--strict`), with `curved_runs.py` telling round shapes from flat panels; also enforced by `export_scenes.py` and reported by `keen_check.py` |
| Let a model built from Keen's parts keep the shading and decal faults Keen's own model has, on the user's word | `scripts/vanilla_baseline.py` on the ModSDK FBX, then `--vanilla <json>` on `shading_check.py` and `export_scenes.py` |
| Find bevels between two materials that take one side's colour on some edges and the other's elsewhere | `scripts/bevel_borders.py`, background or live; on a part joined from several solids a mix can be meant, so look |
| Check collision, highlight detectors, hierarchy, ASCII names, LOD order, and build stages (fewer triangles than the finished model, inside the block) | `scripts/scene_checks.py`, background (`--strict`); also enforced automatically by `export_scenes.py` |
| Find faces an export lost, every scene and LOD; first step when something looks wrong in game | `scripts/mwm_vs_blend.py`, background |
| Find a decal piece by kind, shape or relief | `scripts/find_decal.py vent round`, plain Python |
| Rename a shipped model (file names, LOD paths, subpart links) without exporting it again, for a .blend that no longer gives the shipped mesh | `scripts/mwm_rename.py <src> <dst> <old> <new>`, plain Python; then fix the SBC paths. Check: renaming back gives the same bytes |
| Read an exported `.mwm`'s dummies (muzzles, detectors, subpart empties) | `scripts/mwm_dummies.py`, plain Python |
| Check that every block showing a model with status lamps (`Emissive` or `Display` parts, subparts included) names an `<EmissiveColorPreset>` in the mod's SBC | `scripts/sbc_emissive.py <main.mwm> <subpart.mwm>...`, plain Python; also run by `export_scenes.py` |
| Score each LOD switch at the size the game draws it, build stage LODs included | `scripts/lod_switch.py`, background |
| Run many checks on one .blend without a Blender start each time (about 45 s) | `scripts/bg_worker.py` once in the background, then `scripts/bw.py` per job |
| Measure blockout passes against straight-on reference views | `scripts/ortho_measure.py`, live or background |
| Check a model against Keen's measured style | `scripts/keen_check.py`, background, on a copy |
| Find decal faces lying over other decal faces (a line's tip over its cross seam, crossing lines, a decal over a seam) | `scripts/decal_overlaps.py`, background |
| Find decals an edit has covered: 2.5 to 20 mm under another surface, which the snap cannot see | `scripts/decal_buried.py`, background, on exported `.mwm` files; also run by `export_scenes.py` |
| Find decals that float a whole storage step off the metal, as the snap leaves them far from the origin | the same `scripts/decal_buried.py` run, `DECALS OFF THE SURFACE` lines; `export_scenes.py --flush` lays those on flat sides |
| Find faces the game shows as holes or flicker: parts wound inside out, slots you can see through, faces that partly share a plane | `scripts/mesh_faults.py`, background, on exported `.mwm` files, about 5 s each; also run by `export_scenes.py` |
| Find a texture smeared across a face or stretched along a surface | `scripts/texture_stretch.py`, plain Python, on exported `.mwm` files, under 1 s each; also run by `export_scenes.py` |
| Check or lay a one-sided seam strip's groove direction and keep strip 58's U off its scratches | `scripts/seam_grooves.py`, background (`-- --fix --save` on a copy) or live |
| Lay a face's panel lines in one call: corners, pointed stems, the cut under them, draped over bevels | `scripts/panel_lines.py`, live or in a builder (`references/atlas-regions/line-network.md`) |
| Find line ends that stop in open plate, short of a line, beside it, or on both sides of an outer corner | `scripts/line_ends.py`, background or live |
| Find lines that stop where a bevel or rounded corner begins, which `line_ends.py` passes | `scripts/bend_ends.py`, background or live |
| Check a finished line network: broken mitres, sharp turns, mixed corner styles, decal faces facing into their surface | `scripts/seam_joints.py`, background or live |
| Prove a scripted build repeats (drift check) | `scripts/rebuild_check.py`, background, on a copy |
| Rebuild a vanilla mesh an Exact boolean welded; compare its normals with vanilla | `scripts/restore_cut_normals.py`, live; `scripts/mwm_normals_vs_vanilla.py`, plain Python |
| Snap decals to the game's vertex grid | `export_scenes.py` does it at every export; run `scripts/decal_snap.py` live only to look |
| Rebuild Keen's style ranges after a game update; map a new decal atlas | `scripts/keen_vanilla_rules.py`; `scripts/extract_atlas_regions.py` then `annotate_atlas.py` |

Take a screenshot of the user's screen only to see what the user sees; check models with `look` or `views.py`.
Live: `ns = {"__name__": "views"}; exec(open(r"<skill>/scripts/views.py").read(), ns)`, then
`result = ns["shoot"](r"<scratch>/v.png", collection="Main", views=["three_quarter", "graze"], size=512)`.
Background: `blender -b <file>.blend --python <skill>/scripts/<script>.py -- <args>`.
