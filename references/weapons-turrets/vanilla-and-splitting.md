# Turrets, weapons and tools (ConveyorSorter, WeaponCore, ToolCore): Vanilla launchers, the Gatling turret as a template, splitting a turret into subpart scenes

Part of `references/weapons-turrets.md`, which lists the other parts.

## Vanilla missile and flare launchers [HARD, game code and SDK models of 1.211]

- **Muzzles, then `barrel` as a fallback.** `MySmallMissileLauncher.LoadDummies` (rocket, torpedo and flare
  launchers) first takes the `muzzle_missile` and `muzzle_projectile` dummies through `MyGunBase.LoadDummies`.
  Only when it finds none does it turn every dummy whose name contains `barrel` (any case) into a missile muzzle.
  Names match by `contains`, so `muzzle_missile_left` counts too. Keen ships both sets in matching positions, so a
  model with only `barrel_NNN` dummies still fires; give a new model `muzzle_missile_NNN` dummies and do not rely on
  the fallback.
- **Inset flare launcher** (W3; SDK `Inset_FlareLauncher`): the large one has 12 `barrel_NNN` and 12
  `muzzle_missile_NNN` empties at the same places, the muzzles 0.1-0.15 m in front of the face, and one
  `detector_inventory` with `highlight=Barrels_section01`; the small one has 6 and 6, highlighting `Body_section01`.
  The old flare launcher uses the same scheme with 32 and 32. It has **no conveyor dummies**, so players load it by
  hand; a modded copy that should take ammo through conveyors needs its own ports (`interaction-highlights.md`).
- **Loaded missiles shown on the model** (`MyVisualAmmoComponent`, used by the torpedo launchers): it draws the loaded
  ammo's `MissileModelName` model at each dummy its definition lists (`DummyNames`, `muzzle_missile_001` for the torpedo
  launchers), one per loaded round up to the number of dummies, turned at random about its Y axis and tinted by the
  magazine's `ColorMaskHsv`. It looks for each dummy in the main model first, then in every subpart. A block gets it
  through its entity container (`EntityContainers.sbc`, `VisualAmmoComponent`), so a mod can reuse Keen's
  definition. Put the listed muzzle where the loaded missile should sit, pointing the way it fires.
- **A launcher hatch** (`MyMissileLauncherHatchComponent`, used by the large torpedo launcher): opens the block's
  maintenance-panel subpart while the launcher is switched on and closes it when off. The large torpedo launcher's
  `subpart_Hatch` slides 1.4 m up the block's front face. The subpart and its fields: `doors-subparts.md`, "Maintenance
  panels and launcher hatches".
- Both components are new in 1.211 [HARD, decompiled game builds 1.210.014 and 1.211.017]: neither class is in
  1.210.014, and both are in 1.211.017. A mod that uses them needs 1.211 or later.
- Other W3 dummy names: `muzzle_missile_left` / `_right` and `barrel_left` / `_right` (assault turret reskin's
  `Part2`), `explosion` (Prototech micro emitter), `detector_conveyorline_small`.

## Vanilla Gatling turret as a template [HARD, run: SDK FBX imported; dummy names grepped from the FBX]

SDK files `<ModSDK>\OriginalContent\Models\Cubes\large\GatlingTurret*.FBX` (+ `.xml`, `.hkt`):
- `GatlingTurret` (base): one root plus parts for terminal and conveyor detectors, and `subpart_GatlingTurretBase1`.
- `GatlingTurretBase1`: 3 meshes (body, chrome, colorable) and `subpart_GatlingTurretBase2`.
- `GatlingTurretBase2`: 6 meshes (including `_lenses`, `_stuff`, `_darker`) and `subpart_GatlingBarrel`; no
  `camera` dummy, so the manual-control view uses the SBC offsets (step 6 of "Splitting a turret into subpart scenes").
- `GatlingBarrel`: the spin part, carrying the muzzle `muzzle_projectile_001`. Other vanilla turrets put the muzzles
  on the elevation part: `MissileTurretBarrels` has `muzzle_missile_001` to `_006`, `InteriorTurretBase2` has
  `muzzle_projectile`.
- Each part has its own LOD1..LOD3 (20 / 60 / 150 m) and the base has Construction_1..3 stages.
- Separate meshes per material (`_chrome`, `_colorable`, `_darker`) keep each mesh on one material.
- Base materials: `PaintedMetal_Colorable`, `PaintedMetalScratched_*`, `PaintedMetal_Darker`, `Chrome`,
  `Decals`, `Terminal`, `Conveyor`, `Metal_Dull` (from its model XML).

## Splitting a turret into subpart scenes [HARD, exported and working in game on a WeaponCore-driven vanilla turret type]

Done on a large gatling turret built in one scene with a `part` tag on every object:

1. Create one `subpart` scene per moving part (`recreate_collections` each), then move each object into its
   scene's Main and set `matrix_world = R @ Translation(-pivot) @ old_matrix_world`, with `R` = 180 degrees about
   Z. The pivot goes to the scene origin, and the turn is the one in `modeling-rules.md`, "Which way a subpart
   faces": the muzzle points +Y and every empty inside a subpart scene and every dummy keeps an identity rotation.
   The azimuth empty in the main scene turns 180 degrees about Z, or the placement ghost faces backward. For a WeaponCore
   sorter turret, have the user check the facing in game before detailing further.
2. Child empties sit at `R @ (child pivot - parent pivot)`. Muzzle and camera dummies get identity rotation,
   so their +Y lies along the barrels.
3. Parent every object in each Main under one root (E031 fires on subpart scenes too), including empties and
   highlight targets, then link each `linkedScene` with the crash-safe recipe in `references/bpy-recipes/subparts.md`, "Subparts, dummies, mirroring and mountpoints from script", one per call.
4. **Collision on the base.** Vanilla turret code (`MyLargeTurretBase`) creates no physics for its subparts, so
   subpart collision is never used. All collision goes in the base model, as simple shapes covering the turret at
   rest [owner]. What worked on a domed turret was four shapes: a box for the slab, a hull prism for the
   turntable, one hull prism at the dome's radius from the turntable up to the dome's base (covering supports and
   shell together), and a sphere for the dome. Place the vertices in block space and leave each object at the
   origin (`modeling-rules.md`, "Collision": a moved object's shape lands at the block centre). Build the slab
   hull from the slab's outline (an octagon prism for a cut-corner slab).
5. **Scope clear of the collision.** The scope dummy (WeaponCore `Scope`) stays outside that static shell at every
   elevation: WeaponCore casts its line-of-sight ray from the scope, and a hit on its own grid resets the target
   (`RayCheckSelfHit`). Just ahead of the muzzle on the barrel axis is a safe place; with no `Scope` set,
   WeaponCore falls back to the middle muzzle (`GetScope`). Symptom of a scope inside the shell: the turret turns
   a few degrees every few seconds instead of tracking (a scope behind a radome window sat inside the shell from
   2 to 90 degrees) [owner; cause read from code; after the fix the turret works in game]. Check the scope's path
   through the elevation range against the collision shapes before export. Only the forward ray needs to be clear
   [HARD, `AiTargeting.cs`, `WeaponTracking.cs`]: WeaponCore takes a grid target from the pivot without the scope
   ray and casts it only once aimed, and it checks a missile from wherever the scope is now, so a shadow behind the
   head is normal on every turret. Keep the scope on its weapon's elevation part, never moved off it to clear rays
   to the back [owner]. The scope never enters aim or lead, which run from the pivot (`MyPivotPos`). A sight tucked
   inside a turning head's round collision needs a longer arm: pitching swings a short one back into the shell.
6. **Camera for manual control** [HARD, `MyLargeTurretBase.GetCameraDummy` and `GetViewMatrix`; vanilla SBC and
   `.mwm` files]. Vanilla turret types take the manual-control view from the dummy named in the SBC
   `<CameraDummyName>` (default `camera`, matched exactly) in the elevation subpart's model (the game's Base2).
   Without it the view falls back to Base2 plus the SBC's `ForwardCameraOffset` and `UpCameraOffset`. Vanilla
   sets `muzzle_projectile` on the two autocannon turrets; the artillery, heavy-calibre and assault turret reskin
   hold a plain `camera`. Keep `camera` (or SEUT's `dummy_camera`) where the player should look from, such as a camera
   recess, and point WeaponCore's `Scope` at a muzzle dummy instead.
7. Before choosing names, read the weapon definition the model replaces. A replacement model must match its
   subpart names (`AzimuthPartId`, `ElevationPartId`, `SpinPartId`), its `Muzzles` list and `Scope` (often
   `camera`), or the config has to change with it. The rest of the replacement contract (size, mount points,
   ports, shared files, the old dummies): `design-detailing.md`, "Replacing a block's model".
8. Check the split by rebuilding the turret in the main scene from temporary objects that share the LOD or Main
   meshes, placed with the inverse transforms, and render it before export.
9. **Snap the decals again in each subpart scene** [HARD, run on a 5-cell turret]. Each subpart model stores its
   vertices relative to its own origin, so the game's position grid (`references/silent-failures.md`, "The game rounds vertex positions") lies elsewhere than
   in the one-scene model, and a snap done before the split no longer holds. `scripts/export_scenes.py` snaps each
   subpart scene itself at export, with that scene active. To look before export, run `scripts/decal_snap.py`
   with the subpart scene as `window.scene`: it reads the active scene's depsgraph, and an object of another
   scene comes back without its modifiers, so decals get moved against unbevelled surfaces. Pick the azimuth
   origin's height with the grid in mind: on vanilla turret types the game keeps only the empty's position and turns
   about the vertical axis through it, so any point on that axis turns the part the same [SOFT: inferred from
   `MyLargeTurretBase.RotateModels`]. With the origin on the slew disc, a sensor dome 4 m above
   it stored its heights on a 3.9 mm grid and 24 seam triangles could not be snapped clear; with the origin at the
   trunnion's height the grid there was 1 mm and every one snapped.
