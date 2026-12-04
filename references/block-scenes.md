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
  faults. `scripts/lod_switch.py` scores every switch of a file in one run. Recipe and the faults it found:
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
- Every vanilla armor block has stages (above). Modded wall-style armor shapes are often stage-less; decide per
  block with the user [SOFT].

### Designing the stages [owner brief; HARD, built this way on a turret and working in game]

- **Every stage shows the whole outline** [owner]. A stage that starts small and grows collides with the player
  or a neighbouring grid when it grows. Since every stage uses Main's collision anyway, make every stage fill
  the same outline, and let detail grow, not size.
- **Grow detail, and show internals with basic shapes** [owner]: not just more and more frame. What worked on a
  large turret:
  - BS1: a strip frame over every major part (base slab, turntable, supports, plate, shell, barrel), plus a few
    solid core pieces (central column or mast, pivot shaft).
  - BS2: the lowest parts turn solid; mechanisms appear as plain solids (drum, drive and electrical boxes,
    feed parts, individual barrels, equipment inside the shell).
  - BS3: most of the outline is solid; leave a few panels and the top as open frame so the internals still
    show, and add the big recognisable parts (mantlet, muzzle, gearboxes).
- **Vanilla look** (the SDK's `GatlingTurretConstruction_1..3`: 2,040 / 2,952 / 3,643 faces, one `Construction`
  material, flat strips that trace the silhouette). Build a low-poly proxy per part from the finished model
  (octagon or 12-16-sided prisms from the part's bounds, a 2D convex hull of a support's side profile
  extruded through its thickness, a cylinder plus hemisphere for a dome), then per face `inset_individual`
  (about 7 cm on a large block), delete the original faces and `solidify` (about 2 cm). Solid pieces are the
  same proxies without the cut.
- One mesh per stage, `Construction` material only, flat shading, box UVs offset from the origin (a vertex on
  the axis at UV (0,0) repeated across a pole made SEUT warn about UVs at (0,0) on the smallest stage).
- **Nothing may float** [owner: a turntable frame and a shell-mounting plate looked like they hung in mid air
  in BS1]. Every stage needs the load path, even as frames: whatever carries a part in the finished model
  (bearing ring under a turntable, webs or brackets from a plate down to its pivot, hubs and bearings at the
  pivot) goes into BS1 as a frame or simple solid. Gaps that are fine in the finished model (a 1.5 cm
  clearance under a turntable) read as floating when the parts are bare frames, so fill them in the stages.
  A strip frame only has material at its outline: supports that meet the middle of a framed plate touch nothing
  and still look like they float [owner]. Add solid beams under a framed plate (along the supports, plus cross
  beams reaching the frame's edge strips and any central post) until every support visibly meets metal.
- **Merge outline points closer than the strip width** before insetting: a support's hull with 2 cm corner
  edges and a 7 cm inset exploded to 270 km. For a convex hull of a detailed part, merge hull corners within about
  10 cm to their centroid, hull again (twice), then `dissolve_limit` (1 degree) to join coplanar triangles.
- **Split big faces into panels before framing** [seen in renders of a 5x5x3 turret]: strips round an 8 m face
  read as a flimsy rim beside a vanilla stage's dense frame. `bisect_plane` the faces to frame at about 1.5 m
  (x, y) and 1.2 m (z), then inset each panel. A panel with a corner under about 35 degrees spikes when inset and
  reads as a stray solid shard when kept as a plate: delete it, and its neighbours' strips frame the opening.
- **A hull only suits a part that is convex**: the hull of a hose loop filled the loop into a solid half-moon plate.
  Leave such parts out of the stages, or build them from tubes.
- **A base kitbashed from a vanilla block can take that block's own construction stages**, which can be heavy:
  `kitbash.md`, "LODs and build stages from vanilla's own files".
- A stage mesh sits in its `BS<n>` collection; SEUT exports `<SubtypeId>_BS<n>.mwm` beside the main model.
  The finished turret came to 3,400 / 3,100 / 2,000 triangles per stage. Subparts are not shown while the block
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

SEUT's own defaults (25 / 50 / 100 m) are a starting point; set distances to the block's size and weight.
Vanilla stage models carry their own `.hkt` files, almost all copies of Main's ("Collision" above).

## Per-block-type checklist

1. Block size and bounding box set; origin at block centre.
2. Main: single root, all detail parented; materials chosen with `materials-catalog.md`.
3. Interaction points as highlight empties (`interaction-highlights.md`); dummies from `weapons-turrets.md`.
4. Collision: few convex pieces inside the box.
5. LOD1..LOD3 with increasing distances; BS1..BS3 if the block uses build stages.
6. Mountpoints and mirroring set; run `errors.md` checklist; export.
