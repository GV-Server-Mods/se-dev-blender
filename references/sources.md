# Sources and verification status

Tags as in SKILL.md. "The owner" is the user the skill was built with, who loaded its test blocks in game.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/sources.md` (this index) | Test setups; Read in source or checked live; Confirmed in game; Not yet verified |
| `references/sources/wikis-materials-export.md` | Wikis, tutorials and community advice; Added later, by topic ("Materials, textures and atlases", "Highlights, dummies and conveyors", "Export, import, SBC and LODs") |
| `references/sources/subparts-shading-style.md` | Added later, by topic, continued ("Subparts, turrets and doors", "Icons", "Crashes and the MCP", "Modelling method, shading and pipeline", "Warfare III and Keen's style", "Test cases") |

## Test setups

- SEUT 1.2.1, Blender 4.5.10, SEUT assets 1.7.3: most recipes, the `evals/` test cases and the blocks the owner
  loaded in game.
- SEUT 1.2.1, Blender 5.2.1: `scripts/icon_render_bg.py` only, a one-off run outside the two main setups.
- SEUT 1.2.2-alpha.3, Blender 5.3: opening, editing and exporting a kitbashed block (model, LODs, collision) and
  base section names on the LODs (2026-11-26), export from a background Blender and the render that saves nothing
  (2026-11-29), `scripts/views.py` (2026-11-30), Import Complete with plural `Constructions`, the
  `keen_vanilla_rules.py` re-survey and the boolean cutter-UV rerun (2026-12-01), the export and check scripts
  (2026-12-02 and 03; `references/sources/wikis-materials-export.md`, "Export, import, SBC and LODs"), and
  `export_scenes.py` writing a build stage's `muzzle_a.001` dummy as `muzzle_a` (background export of a scratch
  scene, 2026-12-06).
- MCPs: a community `mcp-for-blender` (Blender 4.5 and 5.3) and Blender Lab's MCP 1.0.3 (Blender 5.3).
- Game and ModSDK: the first surveys read the SDK files of 2026-10-18; the Warfare III notes and the rebuilt
  `keen-rules.json` read 1.211 (game and ModSDK of 2026-11-16).

## Read in source or checked live (SEUT 1.2.1, Blender 4.5.10, SEUT assets 1.7.3)

- Collection schema, LOD defaults (25 / 50 / 100), `recreate_collections` behaviour: `seut_collections.py`.
- Grid factors 2.5 m / 0.5 m, bounding box drawing: `seut_bbox.py`.
- Error and warning catalog: `seut_errors.py`.
- Scene rename on SubtypeId, linking vanilla materials, `is_vanilla` tags, 165 materials: tested in Blender.
- A 2.5 m bevelled test block with collision box built and rendered through the MCP.

## Confirmed in game

Other owner sightings are tagged [owner] where they are used.

- Probe cube: the exported mod loads with no mod errors, the highlight outlines the linked mesh, a 2.5 m
  collision box matches the model, paint and vanilla materials work, the keypad panel maps correctly, and
  `IsAirTight` in the SBC clears the BuildInfo hint.
- Highlight detector coverage: aiming outside the empty gives no outline.
- Case 3 (`reference-blueprint-kitbash`): the terminal highlight is correct, and the X-panel relief matches the
  in-game screenshot.
- Port frame material: the vanilla yellow frame showed clean and the kitbashed one had scratched edges.
- Crate 2 (SEUT importer, LODs by script, SEUT-rendered icon): clean vanilla materials, highlights, conveyor and
  terminal use, collision, the 11 dummies after a full restart, LOD switching, the icon. LOD levels: a hand-built
  LOD must keep every material of Main, including the vanilla `detector_*` meshes. The first LODs lost the yellow
  conveyor-port frames at 50 m. A first guess blamed `Decals` faces lost to a global decimate, but a rebuild with
  decals protected still lost them: every `detector_*` mesh, which carries the port frames and keypads, had been
  left out of both LODs. With them included the LODs looked right. The light-blue silhouette seen beyond LOD2 was
  only the time of day and lighting changing, not a model stage.
- Reload against restart (2026-11-17): a conveyor port's corrected `highlight` name stayed dark after a model
  reload and lit up after a full restart.
- Gatling turret (a vanilla `LargeMissileTurret` type driven by WeaponCore; azimuth, elevation and spinning barrel
  subparts, two LODs per scene): it places and mounts, builds through its three stages, and tracks and fires with
  the subpart facing and dummies set up as in `weapons-turrets.md`.

## Not yet verified

- In-game checks still open: a turret run by the game's own turret code without WeaponCore (its aiming, barrel
  and muzzle dummies, manual-control camera), subpart facing on a WeaponCore `ConveyorSorter` turret, and
  mirroring. Each matters only when a block of that kind is built. Turret details: `weapons-turrets.md`,
  "Unverified".
- Advanced doors and custom characters: the notes come from the videos and code reads; none was built or loaded
  in game.
- The large twin-barrel turret: its planning, roof-part and shading notes come from Blender work, and the turret
  has not been loaded in game.
- Paint over scratched metal: the source says scratches with metalness 0.7 or more stay bare under paint
  (`references/materials-catalog/paint-decal-dlc.md`, "Paintable (colorable) families"); the owner's no-wear sighting may come from the clean material SEUT's importer swaps in.
  Re-test with a part freshly linked to SEUT's `PaintedMetalScratched_Colorable`.
- The structural platform conveyor's model was not found, so its dummies are unchecked.
- Atlas region names: every atlas was re-catalogued at full resolution and its boxes and groupings checked against
  owner markup, but the piece names were read by eye; the X-panel triangle depths come from edge steepness in the
  normal map.
- Dummy and subpart presets other than the vanilla-type turret names the gatling used; ToolCore subparts.
- On SEUT 1.2.2-alpha / Blender 5.x, the recipes not in "Test setups" above: subparts, dummies, mirroring and
  mountpoints from script, the quick tools, SEUT's own icon renderer, `export_all_scenes` and the raw FBX import
  recipe (`references/kitbash/import.md`, "Raw import recipe, fallback").
- `views.py` on Blender 4.x; `scripts/ortho_measure.py` through the live Blender (only background runs so far); a
  community MCP on Blender 5.x beyond the port timeouts in `errors.md`.
- Warfare III items (issue #2): SE Icon Studio was run by the owner, not yet by an agent (agents run it first from
  2026-12-05, owner; its user-data path,
  render folder, mod output and capture size are unconfirmed, and no headless mode was found); the Atlas2 changes
  come from a pixel diff, not the game; VoidMaterial's purpose is read from its texture and the copied-material
  route for it is not run. The maintenance panel frames and the look of a material with no textures are code
  reads, not seen in game.
