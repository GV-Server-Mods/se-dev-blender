# Ideal block scene layout: Main, LODs, build stages

What a complete SEUT block scene holds, and what vanilla does for each part. SEUT creates the collections;
this says what to put in them.

## Contents
- Scene layout
- LODs
- Build stages
- Collision
- Vanilla reference numbers
- Per-block-type checklist
- Item models: ammo, components, tools on the ground

## Scene layout [HARD, run on SEUT 1.2.1 and 1.2.2-alpha.3]

| Collection | Holds | Notes |
|---|---|---|
| `Main (<id>)` | the finished block, one root object, detail parented under it | all empties and linked meshes live here |
| `Collision - Main (<id>)` | up to 10 convex objects with rigid bodies | build stages fall back to this one |
| `LOD1..LOD3 (<id>)` | simplified copies of Main | default distances 25 / 50 / 100 m, each higher than the last |
| `BS1..BS3 (<id>)` | build progress stages | scaffold looks; `BS1_LOD1` also exists |
| `Mountpoints`, `Mirroring`, `Render` | SEUT tool collections | managed by the mode toggles, not by hand |

Subpart scenes (moving parts) use the same layout without mountpoints, and usually without BS: an advanced
door can give its subparts their own stages (`doors-subparts.md`). Turret subparts: `weapons-turrets.md`.

## LODs

- Distances are per model, set in the scene's collection settings, strictly increasing (E011).
- LOD1 keeps the silhouette and the main shapes, drops bevels and sub-texel detail (SEUT `Remove Bevels`
  exists for this). Later LODs reduce further. Keep UVs and material names identical so materials do not pop.
- Empties (detectors, dummies, subpart links) live in Main only [SOFT, vanilla puts them there].
- Match the weight of the block: a tiny armor block needs fewer LODs than a turret [SOFT].
- Scale distances by what each LOD removes [SOFT]: a part drops below a pixel at the same distance on any
  block, so keep LOD1 (bevels, bolts, small parts) near vanilla's and push the later LODs (larger parts, then
  the silhouette) out roughly with the block's size. A 5-cell-wide turret was planned at 40 / 120 / 300 m
  against the one-cell gatling's 20 / 60 / 150 m (table below).
- Worked example, a bevelled armor cube [HARD, exported by a test run]: Main 56 verts (bevelled), LOD1 24 verts
  (one bevel segment) at 60 m, LOD2 a plain 8-vert cube at 120 m. A LOD3 identical to LOD2 exports and works
  (it was set to 240 m) but adds nothing: vanilla armor stops at two LODs (table below), so skip LOD3 for a
  cube and keep it for blocks with real detail to shed.
- Every LOD mesh needs the same material and real UVs, like Main. Each exports as its own
  `<SubtypeId>_LODn.mwm`, and Main's `.mwm` lists them.
- **Check each switch at the size the game draws it.** The game's field of view (70 degrees by default) is the
  vertical angle [HARD, `MyCamera` passes it to `MatrixD.CreatePerspectiveFieldOfView`, "field of view in the y
  direction"], so at 1080p a model at distance d covers 540 / tan(35 deg) / d = 771 / d px per metre: 19 at 40 m,
  6.4 at 120 m, 2.6 at 300 m. In Blender (36 mm sensor width) that is `lens = 771 * 36 / resolution_x`. Render LOD(n-1)
  and LODn from the same views at LODn's distance, at that size, and score the share of model pixels that change; a
  pop the player would see stands out at once. Rendering larger than the game is a stricter check, smaller hides
  faults. `scripts/lod_switch.py` scores every switch of a file in one run. A low score can still hide a lost
  part: two greys side by side differ by less than it counts, and a set of dark braces vanished at a score of 0.9%
  [HARD, run]. So also render every LOD from one camera, side by side, and look. Recipe and the faults it found:
  `references/bpy-recipes/moving-parts.md`, "Decimated LODs on a detailed model".

## Build stages

- 1 to 3 stages, each progressively more complete than the last. `Apply Construction` assigns the Construction
  material; `Cut and Solidify` builds the scaffold look [HARD].
- The SBC lists them as `<BuildProgressModels><Model BuildPercentUpperBound="0.33" File="...Construction_1.mwm"/>`.
  Vanilla uses 0.50 / 1.00 for two stages (the basic small-grid armor blocks and slopes, oxygen tanks) and
  0.33 / 0.66 / 1.00 for three (large-grid armor, most small-grid armor, and ToolCore's example); armor panels
  have one stage at 1.00 [HARD, `CubeBlocks_Armor*.sbc`,
  `CubeBlocks_ArmorPanels.sbc`].
- Each stage's collision follows Main's; do not give BS its own collision model [HARD, wiki] ("Collision" below).
- **The game shows a stage only while the block is welded up or ground down**, never because it is damaged [HARD,
  decompiled `MySlimBlock.CalculateCurrentModel` reads the build ratio; `MyComponentStack.ApplyDamage` works the
  ratio out after the damage, so it never falls]. A damaged block keeps its finished model, so stages and their LODs
  are seen at a weld site or a projector print, not in a fight.
- Every vanilla armor block has stages (above). Modded wall-style armor shapes are often stage-less; decide per
  block with the user [SOFT].

### Designing the stages [owner brief]

- **Build from the ground up** [owner]: BS1 the base and the frames of what stands on it, BS2 more braces and
  more finished panels, BS3 the last parts a builder fits (a radome, sensor pods, trim); BS3 need not look
  complete. Every stage keeps the whole outline by default, since all stages use Main's collision and a stage
  that grows would push into the player or a neighbouring grid. Leaving a whole part out of an early stage (a
  turret's elevation part in BS1) is the user's call: ask.
- **Each stage adds braces and finished panels** [owner]: more internal braces each stage, with fully built
  panels "here and there", as Keen does. Show internals while the block is open: a conveyor path from the port
  up to the gun, an ammo container, batteries or circuit boxes; a part fitted in a later stage (a capacitor)
  shows as its empty can until then.
- **Frame with square or flat bars, straight between joints** [owner: strip frames round hull proxies were
  "lazy and braindead awful"; round pipe cages "look very organic and ugly"]. What the user accepted on a
  large turret: cut each real shell into cells with a few planes (meridians and rings on round shells, stations
  on boxes), keep some cells per stage as the real panels, and frame the open cells with square bars on the cut
  lines and the part's own straight edges. Size bars by rank (outline 6.4 cm, ribs 5.6 cm, braces 4.8 cm on a
  large block) so joints never z-fight; add diagonal or X braces to more open cells each stage [SOFT].
  - Bars follow straight runs: split an outline at sharp corners beside short segments, drop runs with many
    kinks (a five-bend bracket), skip closed or curling runs under 0.5 m across; braces are two-point bars.
  - Class cells by position as well as normal: a recess lip, a slot's ceiling or a vent groove faces the same
    way as a deck but is not one (classed by normal, a lip got a floating bar and every vent groove a bar).
  - Put cut planes between features, never through a pocket or clamp (it came out half plated, half framed).
- **Close what a stage opens** [SOFT, ray scans on one turret]: a stage shows views the finished model hides.
  Give cut panels a back face 1.5 cm behind and rims on open edges, add the parts that close a shell's
  openings (slot liners, inserts, pockets) with their shell, and cap an open end a neighbour hides with one
  face. Judge stages in EEVEE with backface culling on: Workbench shows back faces, so an underside reads as a
  floor in every opening.
- **Nothing may float, nothing crosses a wall** [owner: a turntable frame and a shell-mounting plate hung in mid
  air in BS1; a feed duct "breaks right through the walls"]. Every stage needs the load path: whatever carries
  a part in the finished model (a bearing ring, webs or brackets down to a pivot, hubs at the pivot) goes into
  BS1 as a frame or simple solid, and a gap fine in the finished model (1.5 cm under a turntable) is filled.
  Supports that meet the middle of a framed plate touch nothing: add solid beams under it until every support
  meets metal. Route internals along real paths (a duct climbs the turning axis, with a flange through a
  floor), and drop the faces of a part that only a later part holds or hides until that stage.
- **Every stage has fewer triangles than the finished model** [owner: "two build stages are more faces than the
  finished block? no that is not ok"; HARD, every vanilla turret]. Keen's stages, BS1 / BS2 / BS3 against the
  finished turret with its subparts: `HeavyCalibreTurretConstruction` 11,295 / 14,845 / 22,805 of 36,357,
  `RailGunConstruction` 14,738 / 22,930 / 64,841 of 91,947 (`<name>_LOD0.mwm`). Panels with back faces double
  their shells: halve every part of 1,000 triangles or more (Decimate COLLAPSE) before a stage takes it, and
  keep small parts whole.
- **Decals go on the last stage, if any** [HARD, 3,069 vanilla stage models read with `mwm_mesh.read`]: 309 of 707
  third stages carry `DECAL_CUTOUT` parts (`RailGunConstruction_3`: 3,811 of 64,841 triangles), against 89 of
  1,326 first stages. A late stage's decals are vanilla practice; a bare BS1 is the norm.
- **Stay inside the block**: a bar half proud of a boundary face reached 3 cm into the next cell [HARD, measured].
  `scene_checks.py` (run by `export_scenes.py`) flags a stage with more triangles than the finished model or a
  vertex past both the block box and the finished model.
- One mesh per stage, `Construction` material for the frames, box UVs offset from the origin (a vertex on the
  axis at UV (0,0) repeated across a pole made SEUT warn about UVs at (0,0) on the smallest stage). Frames stay
  flat-shaded; panels and parts taken from the finished model keep its shading: its sharp marks (on a panel's
  back copy too), smooth under the angle limit, and the LODs' Weighted Normal [SOFT, `shading_check.py` on one
  turret's stages] (`bpy-recipes/bevels-shading.md`, "LOD shading").
- **A base kitbashed from a vanilla block can take that block's own construction stages**, which can be heavy:
  `kitbash.md`, "LODs and build stages from vanilla's own files".
- A stage mesh sits in its `BS<n>` collection; SEUT exports `<SubtypeId>_BS<n>.mwm` beside the main model.
  Subparts are not shown while the block
  is under construction (the stage model has no subpart empties) [SOFT], so a turret's stages must include the
  moving parts in their rest pose.

## Collision

Main's collision serves every stage; the rules for building it are in `modeling-rules.md`, "Collision". Neither
copy Keen's stage `.hkt` files nor build stage collision [HARD, SEUT 1.2.2-alpha.3 `seut_ot_export.py` and
`seut_ot_import_complete.py`; game code `MyCubeBlock.Init`, `MyCubeBlockCollector.CollectBlock`]:

- Keen gives each stage Main's collision (2,305 of the SDK's 2,506 stage `.hkt` files are byte copies of the main
  one), and SEUT does the same automatically: at export it copies Main's `.hkt` to every BS that has no collision
  of its own. A BS collision collection left empty stops that copy, and the stage then falls back to a box from
  the bounding box.
- After `import_complete`, Main's `hkt_file` points at Keen's main `.hkt`; the importer skips Keen's stage files.
- To keep Keen's stages unchanged, empty the BS collections so nothing exports and point `BuildProgressModels` at
  the vanilla stage `.mwm` paths (`references/kitbash/import.md`, "Import Complete on a vanilla model"). A block's collision is
  that of its current stage model, so the game then uses the collision inside the vanilla `.mwm`. That matters
  only when your finished block's shape differs from the vanilla one.

## Vanilla reference numbers [HARD, SDK `OriginalContent` model XMLs]

| Model | LOD1 | LOD2 | LOD3 |
|---|---|---|---|
| Armor piece `ArmorCenter` (not the armor cube, which is built from `SquarePlate`) | 60 m | 120 m | none |
| Armor build stages (`ArmorCenterConstruction_N`) | 5 m | none | none |
| Small cargo container | 5 m | 60 m | none |
| Gatling turret and its subparts | 20 m | 60 m | 150 m |
| Turret build stages | 20 m | none | none |

Warfare III and the blocks Keen re-exported with it (1.211) follow a common vanilla norm [HARD, SDK model XMLs,
2026-11-16]:

| Model | LOD distances |
|---|---|
| Large grid, the usual set (529 of about 1,070 large main models) | 8 / 25 / 45 m |
| Small grid | 5 / 15 / 35 m or 8 / 25 / 45 m |
| Big weapons, four LODs: `ArtilleryTurret`, `AssaultTurretReskin` | 8 / 45 / 65 / 130 m |
| `TorpedoLauncher`, four LODs | 10 / 35 / 60 / 120 m |
| Build stages of newer models | their own LOD1-3, mostly at the main model's distances |

- **Every build stage gets LODs** on the newer models: in 66 of the 81 models dated 2026-11-16 that have stages, each
  stage has the same LOD distances as the main model. Older blocks Keen re-exported keep one stage LOD at 5 m
  (`BatteryLarge`, `ConveyorSorter`), and the torpedo launcher's first two stages use the artillery's four distances.
- SEUT's default set has one build-stage LOD (`BS1_LOD1`). A SEUT LOD collection points at the Main or BS collection
  it belongs to, and `import_complete` builds such LODs for every stage of a Keen model [HARD, SEUT source
  `seut_ot_import_complete.py`], so a new block can carry LODs on each stage the same way (Create Collection).
- **A stage LOD by script** [HARD, exported]: a new collection linked under `SEUT (<id>)` with `seut.scene`,
  `seut.col_type = 'lod'`, `seut.type_index = n`, `seut.ref_col` = the stage's `BS<k>` collection and
  `seut.lod_distance`. The export finds it by `ref_col` (SEUT 5.3 `export/seut_ot_export.py` 349-360) and writes
  `<id>_BS<k>_LOD<n>.mwm`, which the stage's `.mwm` lists. `lod_switch.py` scores the stage chains with Main's.
- **Stage LOD recipe** [SOFT, two turrets; worst switch 4.4%, in-game look not yet seen]: split the stage mesh into
  pieces by shared vertex positions; drop small pieces and collapse detailed ones; from LOD2 collapse pieces over 150
  triangles; at LOD3 collapse pieces over 24 triangles and drop pieces under 8 cm across (frame bars); box-map the
  UVs again. Stage LOD3 lands near the finished model's LOD3 count.

SEUT's own defaults (25 / 50 / 100 m) are a starting point; set distances to the block's size and weight.
Vanilla stage models carry their own `.hkt` files, almost all copies of Main's ("Collision" above).

## Per-block-type checklist

1. Block size and bounding box set; origin at block centre.
2. Main: single root, all detail parented; materials chosen with `materials-catalog.md`.
3. Interaction points as highlight empties (`interaction-highlights.md`); dummies from `weapons-turrets.md`.
4. Collision: few convex pieces inside the box.
5. LOD1..LOD3 with increasing distances; BS1..BS3 if the block uses build stages.
6. Mountpoints and mirroring set; run `errors.md` checklist; export.

## Item models: ammo, components, tools on the ground

- **Scene**: `sceneType = 'item'`, `gridScale = 'large'` (SEUT exports an item in its large pass, so a small one comes out
  5x too big [HARD, `seut_ot_export.py`]), real size, centred on the origin, a round's nose toward Blender -Y (Keen's
  point along the game's -Z [HARD, two vanilla shells measured]). `scripts/export_scenes.py` exports it [HARD, run].
- **Leave out** mount points, build stages and the cell box. The ammo magazine's SBC `<Model>` names the `.mwm`, its `<Icon>`
  the inventory icon.
- **Collision is optional**: without it the game uses a box of the model's bounds, each half size less 5 cm and at
  least 2.5 cm [HARD, `MyDebris.CreateShape`].
- **LODs**: Keen's shells switch at 8, 25 and 45 m.
- **Colour**: `<DefaultColor><R/><G/><B/><A/></DefaultColor>` in the item's SBC paints every paintable material on the dropped
  model, so an item needs no texture of its own for a colour; without it the item shows plain grey [HARD,
  `MyPhysicalItemDefinition`, `MyFloatingObject`; vanilla's four torpedo magazines use it]. The colour seen is not the one
  written: for a target saturation S and value V, write a colour of the same hue with saturation (S + 0.2) / 2 and value
  (V - map V + 1.1) / 2, map V being the colour map's mean value (0.55 for `PaintedMetalColorable_cm`) [HARD, from
  `ColorToHSVDX11` and the paint shader, `references/materials-catalog/paint-decal-dlc.md`].
- **Size a round's model from the gun's bore and Keen's nearest round**, before drawing any look. The round keeps
  whatever name the owner gives it: a calibre in that name is a label, so take no measurement from it [owner]:
  1. Measure the gun's bore on its barrel `.mwm` (`scripts/mwm_mesh.py`). The projectile fits it; the case may be wider.
  2. Compare the nearest vanilla round: `LargeCalibreShell` 0.216 x 1.076 m, `MediumCalibreShell` 0.150 x 0.752 m [HARD,
     measured].
  3. Follow that round's colours and layout, a bit larger and with one feature of its own [owner], and render the two
     side by side at true scale before detailing.
