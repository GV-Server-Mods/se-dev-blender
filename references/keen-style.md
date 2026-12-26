# Keen's block style: measured sizes

The numbers that make a block look like Keen made it: edges and shading, how surfaces are layered and laid out,
the standard parts, panel lines, bolts, signs and materials. Use it to size a design (`design-detailing.md` is the
workflow; this file and its parts are the values) and to check a finished block against vanilla ("Checking a model").

[HARD, measured]: headless Blender scripts measured 60 vanilla ModSDK models (28 newer large grid, 12 newer small
grid, 20 classic), and a second, independent script re-measured every value. A value is the median across models,
each model weighted evenly, with the middle range in brackets; counts are per block. Cell edge: 2.5 m large,
0.5 m small. "Atlas3 #14" means piece 14 in `atlas-regions.md`. For people, the same rules with labelled pictures:
[Keen Block Style](https://claude.ai/artifact/Q3bq4kdc1ut2SMKCLEjHpt); share it when a user wants to see an example.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/keen-style.md` (this index) | Which rules win; Grid scale; Checking a model |
| `references/keen-style/edges-layers.md` | Edges, rounds and shading (Chamfers and rounds, Cylinders, Shading, Examples); Layers and silhouette (Layers and depth, Tilts, ramps and corner cuts, Mount faces, Joining parts, Examples) |
| `references/keen-style/surface-layout.md` | Surface layout (Areas, depths and bays, Decal detail on a face, Matching the sides, Examples (newer large grid)) |
| `references/keen-style/standard-parts.md` | Standard parts (Modules on dummies, Surface detail, Modelled extras, Examples) |
| `references/keen-style/panel-lines-bolts.md` | Panel lines (Examples); Bolts and rivets (Bolt heads, Rivets and bands, Examples) |
| `references/keen-style/signs.md` | Signs and markings (Warning signs, Own-hazard signs, Codes and lettering, Stripes and pointer marks, Examples) |
| `references/keen-style/materials.md` | Materials and decal sheets (Material shares and mapping, Material roles, Decals, Examples, Tires and wheel prints) |

## Which rules win

- **Era.** Keen has two styles. The newer one (DLC-era reskins and recent blocks, models `N_*`) layers the geometry
  and dresses it with Atlas1-4 and ButtonsAtlas decals; the classic one (`L_*`, `S_*`) keeps big faces plain and uses
  the Decals, Paneling and TextAtlas sheets. Everything in this file and its parts is the newer style unless marked; build in it unless
  the user wants classic (each table's Classic column lists what changes).
- **Keen's numbers set the look**: sizes, spacing, line widths and part scale, so a new block matches the vanilla
  blocks beside it.
- **The skill's craft rules win where they differ from Keen**: decals sit 1.5 mm off the surface (Keen's sit almost
  flush), every seam end is pointed (Keen ends free lines square), round bolt heads get random angles (Keen leaves
  them square), parts smooth by angle at 30 degrees (Keen's newer blocks about 60; `references/keen-style/edges-layers.md`, "Edges, rounds and shading"),
  and every decal passes the offset and snap checks in `references/bpy-recipes/decals.md` ("Decal offset").

## Grid scale

- **Small grid is not large grid divided by 5.** Surface details shrink to about a third: chamfers 8-10 to 3-5 mm,
  layers about 40 to 13 mm, plate thickness 44 to 15 mm, plate seams 11 to 3 mm, frames 80-100 to about 25 mm.
- **Decals shrink to about half** (0.4-0.65x) on small grid.
- **Fixed-size items keep their real size on both grids**: conveyor ports (1.36 m large port, 340 mm small port),
  the terminal face, screens, single ButtonsAtlas buttons, text warning plates (WARNING HIGH PRESSURE #18 is the
  exception, about half size). Codes shrink a little (30 to 20 mm).

## Checking a model

`scripts/keen_check.py` measures a SEUT model and prints PASS, WARN or INFO for each table row in the parts that a script
can measure, against the vanilla ranges in `keen-rules.json` [HARD, run]. The same script surveyed the 60 vanilla
models, so the model and the ranges are measured the same way; a range can differ a little from the tables in the parts,
which other scripts measured. Run it headless on a copy of the .blend, never the file open in Blender:

```bash
blender -b <copy.blend> --python <skill>/scripts/keen_check.py -- --era newer --out <folder>
```

- **It measures what SEUT exports**: the `Main (...)` collection of the active scene (`--scene` picks another), with
  modifiers applied. Run it once per subpart scene. The grid comes from the SEUT scene; `--grid` overrides it.
- **Shares count the visible surface**: a sample point counts when any of 162 ray directions in front of it escapes
  the model, so faces inside housings or buried in other parts drop out. Hidden faces are 38% (28-47) of a vanilla
  model's area and were 70% on one large modded turret [HARD, measured], so shares over all faces mislead. The
  Material roles rows count every face, as that table (`references/keen-style/materials.md`) does.
- **PASS** is inside the middle 80% of vanilla models of the same era and grid; **WARN** is outside it on the side
  that matters (too few bevelled edges, not too many); **INFO** is reported only. A WARN asks whether the difference
  is meant, and the user answers it (`references/pipeline.md`, stage 5); it is not an error.
- **The craft-rule rows** (decal gap, decals inside their face, the game's vertex packing) use the skill's limits,
  not Keen's ("Which rules win"). The report ends with the rows it cannot measure; check those by eye.
- **Without Blender**: `--out` saves `<name>.survey.json`, and `python keen_check.py --compare <name>.survey.json
  --era classic` re-prints the report. `--model <file.glb or .fbx>` surveys an exported or vanilla model, and
  `--build-rules` rebuilds `keen-rules.json` from such surveys.
- **Rebuilding the ranges after a game update**: `scripts/keen_vanilla_rules.py` surveys all 60 models in a
  background Blender (about ten minutes) and builds a new `keen-rules.json` to compare with this one. Rebuild only when
  Keen ships a new SDK FBX for a surveyed model: the surveys read the SDK FBX files, not the game's `.mwm` files.
  Warfare III (1.211) rebuilt the game models of several turrets with their FBX unchanged, which left those surveys
  unchanged, and re-exported the FBX of the large battery and the large conveyor junction, which moved the classic
  large ranges (rebuilt 2026-12-01).
