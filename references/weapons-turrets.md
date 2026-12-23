# Turrets, weapons and tools (ConveyorSorter, WeaponCore, ToolCore)

Modeling the parts a weapon or tool framework needs. The frameworks read the model by names, so the
subpart and dummy names must match the config exactly.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/weapons-turrets.md` (this index) | Barrels on any weapon; Clearance for moving subparts; Recoiling barrels and twin barrels; Block type; Subpart tree; Dummies and empties; What the configs expect (WeaponCore, Vanilla turret types under WeaponCore, Spinning barrels, Several guns on one turret, ToolCore); Build checklist; Unverified |
| `references/weapons-turrets/vanilla-and-splitting.md` | Vanilla missile and flare launchers; Vanilla Gatling turret as a template; Splitting a turret into subpart scenes |

## Barrels on any weapon [owner]

Applies to every SE weapon model: turrets, fixed guns and handheld weapons. Do not model a barrel's full
internal length; a short recess with a dark floor reads as a bore from any normal viewing angle. Skip rifling
and deep bores except on huge cannons (battleship scale) that players can actually look down; on small and
medium calibres they only waste triangles.

## Clearance for moving subparts [HARD, measured on a gatling turret model; owner design feedback]

- Anything on the elevation subpart that sits outside the azimuth supports (legs, yokes) hits them as soon as
  the gun tilts [owner]. Keep elevation equipment between the supports, and within the distance from the
  pivot axis to the nearest fixed surface below (coin or deck), so it can never reach it. A part on the
  pivot axis (an ammo drum, a trunnion hub) never clips at any angle.
- Check numerically before export: rotate every elevation vertex about the pivot axis through the real range
  and record the lowest point. Mind the sign, which depends on the frame. In the one-scene model (block front
  and muzzle toward -Y), a positive rotation about +X lowers the muzzle, so -20 down / +85 up is
  `range(-85, 21)` degrees. In a subpart scene after the split (muzzle toward +Y, `references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart scenes") a
  positive rotation raises it, so the same range is `range(-20, 86)`.
- A live boolean cutter turns only with its own parent. Parent it to the subpart it cuts, or the cut stays put when the
  turret turns [HARD, run; owner: "The cone didn't turn with the gun"]. Check clearance by turning the subpart's empty and
  re-evaluating every mesh at each heading; turning copies round a still turret misses this.
- Equipment that would otherwise hang in a swept corner can go on top of the elevation plate instead, as one
  asymmetric detail.

## Recoiling barrels and twin barrels [HARD: WeaponCore `SessionAnimationMgr.cs`, SEUT source, a shipped twin-barrel turret's models and animation]

- A WeaponCore movement adds its `Transformation(x, y, z)` (metres) to the subpart's local position, so it
  moves along the parent part's axes. With unrotated empties under the turned subpart scenes (`references/weapons-turrets/vanilla-and-splitting.md`,
  "Splitting a turret into subpart scenes"), +Z is backward: a 2 m recoil is `Transformation(0, 0, 2)` out and `(0, 0, -2)` back.
- Each recoiling barrel is its own subpart scene linked from the elevation part. The muzzle dummies stay on the
  part named as `MuzzlePartId` (the elevation part), so they do not travel with the recoil.
- The barrel mesh runs back into the mantlet or gun shield by more than the recoil travel, so no gap opens at
  full recoil (2.36 m of hidden barrel for a 2 m recoil on the shipped turret). Check that hidden end at the
  minimum and maximum elevation: it stays inside the elevation part and clear of the azimuth part.
- One subpart scene may be linked by several empties (twin barrels): SEUT has no check against it and writes
  the same `file` on each empty, and the game loads that one model for each dummy. Link each empty with the
  crash-safe recipe (`references/bpy-recipes/subparts.md`, "Subparts, dummies, mirroring and mountpoints from script"). For the icon,
  `scripts/icon_render_bg.py --subparts` instances every empty; with SEUT's renderer give each empty its own
  collection instance (`references/bpy-recipes/icons.md`, "Icons", step 4).

## Block type [HARD, WeaponCore and ToolCore wikis]

WeaponCore weapons and ToolCore tools are defined as `ConveyorSorter` blocks (`MyObjectBuilder_ConveyorSorterDefinition`)
so Keen's weapon and tool code does not run in the background. The sorter can be fixed, a turret, or both.
Vanilla-class turret types (`LargeGatlingTurret`, `LargeMissileTurret`, `InteriorTurret`) driven by
WeaponCore need `<AiEnabled>false</AiEnabled>` in the SBC. Sorter turrets need no required subparts for fixed use; a turret
needs a subpart tree you define.

## Subpart tree [HARD, SEUT source and vanilla FBX; WeaponCore wiki]

Each moving part is its own scene of type `Subpart` linked by a subpart empty named `subpart_<Name>`.
Vanilla Gatling turret: the base model holds `subpart_GatlingTurretBase1`; that subpart holds
`subpart_GatlingTurretBase2`; that holds `subpart_GatlingBarrel`. Chain depth is arbitrary.

| Vanilla type | Subparts | Role |
|---|---|---|
| Interior turret | `InteriorTurretBase1` (azimuth), `InteriorTurretBase2` (elevation, muzzle) | |
| Gatling turret | `GatlingTurretBase1` (azimuth), `GatlingTurretBase2` (elevation), `GatlingBarrel` (muzzle; spin hard-coded) | vanilla node required if you want vanilla spin |
| Missile turret | `MissileTurretBase1` (azimuth), `MissileTurretBarrels` (elevation, muzzle) | |
| Gatling gun | `Barrel` (spin hard-coded, muzzle) | |

SEUT ships these as one-click presets: `scene.add_preset_subpart` includes `subpart_InteriorTurretBase1/2`,
`subpart_MissileTurretBase1`, `subpart_MissileTurretBarrels`, `subpart_GatlingTurretBase1/2`,
`subpart_GatlingBarrel`, `subpart_Barrel` and others (23 presets, from the SEUT Assets' `Config\preset_subparts.cfg`;
the operator is the same in SEUT 1.2.1 and 1.2.2-alpha.3). For custom turrets use `scene.add_custom_subpart` with
your own names.

Pivot rule [SOFT]: place each subpart's origin on its rotation axis so rotation looks right in game; set
the empty's location where the part attaches.

## Dummies and empties [HARD, SEUT Assets `Config\dummies.cfg`, used by SEUT 1.2.1 and 1.2.2-alpha.3; MwmBuilder `MyModelProcessor.CalculateMetadata`]

Add with `scene.add_dummy` (UI: Add > Empty > Dummy). MwmBuilder strips `dummy_` (all lower or all upper case)
from every empty's name, so SEUT's `dummy_camera` ships as `camera` and `dummy_detector_conveyorline_1` as
`detector_conveyorline_1`, the names vanilla `.mwm` files hold; either spelling works in Blender. Avoid mixed
case such as `Dummy_`: it is not stripped, and the conveyor code then rejects the name. Relevant presets:

| Name prefix | Use |
|---|---|
| `muzzle_projectile_` | where projectiles start; fire direction is always the empty's +Y axis |
| `muzzle_missile_` | where missiles start; keep some distance from the mesh or they collide |
| `barrel_` | vanilla missile launchers only: used as missile muzzles when the model has no `muzzle_` dummies (`references/weapons-turrets/vanilla-and-splitting.md`, "Vanilla missile and flare launchers") |
| `dummy_camera` (ships as `camera`) | camera position and orientation for cockpit-type blocks and turret-type blocks (turrets: step 6 of `references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart scenes") |
| `dummy_head` | overrides head camera position in cockpit-type blocks |
| `dummy_detector_shiptool_` | origin of ship tool effects (not visual) |
| `dummy_particles1` / `dummy_particles2` | welder / grinder particle origins |
| `light_` | light source origin |
| `thruster_flame_` | thruster flame point; empty size is flame width |
| `Center`, `MirroringCenter` | block centre and mirroring pivot |
| `dummy_detector_conveyorline_*` (ships as `detector_conveyorline_*`), `detector_conveyor_*` | conveyor connection points; `detector_conveyor_*` also opens the inventory and terminal (`interaction-highlights.md`, "Conveyor connection points") |

Rotate each muzzle so its +Y axis points the way the weapon fires. Muzzle empties live in the subpart that
moves with the barrel (the part named as the muzzle part in the config), or in the main model for fixed weapons.

WeaponCore aims from a pivot: the elevation part's origin, moved along the barrel's up to the height of the muzzle
part's model box centre [HARD, `WeaponController.UpdatePivotPos`]. A muzzle above or below that centre (a bottom
barrel that fires, a pod drive whose part also holds the frame) lands that much high or low at every range. Set
`HardWare.Offset = Vector(x, y, z)` (metres, the elevation part's frame, y = up) to the muzzle's height minus the box
centre's [HARD: WC adds it to the pivot; a 7.65 cm offset was read from the exported models].

Slaved weapons on one block (`TurretAttached` true, `TrackTargets` false) hold the tracking weapon's own `Target`
object, and when any of them fails to track, WeaponCore resets that target for all of them (`SessionUpdate.AimAi`)
[HARD, WC source]. A slaved weapon fails when its aim reaches a limit, so give each one limits it never reaches in
play. An elevation-only weapon (`MinAzimuth` = `MaxAzimuth`) still gets an azimuth window of ±`AimingTolerance`
and steps an unused azimuth toward the target at `RotateRate`, so a slaved elevation-only drive drops the shared
target two ticks into any swing: give it `RotateRate = 0` and `DisableLosCheck = true` (at rate 0 it reads as
locked mid-swing and would cast LOS rays toward targets beside and behind the turret) [HARD, WC source; a slaved pod
drive hopped targets on every swing].

Subpart direction: on vanilla turret types each subpart scene's content is turned 180 degrees (muzzle toward +Y);
the rule and the sorter-turret case are in `modeling-rules.md`, "Which way a subpart faces". Check the muzzle
direction after any rotation.

## What the configs expect

### WeaponCore [wiki: Weapon - Minimal Configuration, Weapon Block Types]

`ModelAssignments > MountPoints` entries carry `SubtypeId`, `MuzzlePartId`, `AzimuthPartId`,
`ElevationPartId` and a `Muzzles` array of dummy names. Example turret: `AzimuthPartId` `MissileTurretBase1`,
`ElevationPartId` and `MuzzlePartId` `MissileTurretBarrels`, `Muzzles` `muzzle_missile_001`. A fixed
weapon uses `"None"` for all three part ids and takes its muzzle from the main model. Part ids are the
subpart names without the `subpart_` prefix. SBC fields for a sorter turret include aiming limits
(`MinElevationDegrees`, `MaxElevationDegrees`, `MinAzimuthDegrees`, `MaxAzimuthDegrees`), `RotationSpeed`,
`ElevationSpeed`, `MaxRangeMeters`, `BuildProgressModels` and `UseModelIntersection`.

### Vanilla turret types under WeaponCore [HARD, WeaponCore `WeaponController.cs` and `MyLargeTurretBase`]

WeaponCore drives the block through `SetManualAzimuthAndElevation` at its own `RotateRate`/`ElevateRate`, and
the game clamps the angle to the SBC `MinElevationDegrees`/`MaxElevationDegrees`. Keep those SBC limits equal
to WeaponCore's `HardWare` `MinElevation`/`MaxElevation`, or WeaponCore chases an angle the block cannot reach.
With `AiEnabled=false` the vanilla idle rotation never runs. Out-of-arc targets and return-to-home both show as
slow turning; that is WeaponCore behaviour, not a model fault.

### Spinning barrels [HARD, WeaponCore source `Coreparts/Definitions/Gatlings.cs`, `WeaponState.cs`]

The mount point entry also has `SpinPartId` (the subpart that spins, `"None"` otherwise). The vanilla gatling example
uses `SpinPartId` and `MuzzlePartId` `GatlingBarrel`, `AzimuthPartId` `GatlingTurretBase1`, `ElevationPartId`
`GatlingTurretBase2`. `HardPoint.Other.RotateBarrelAxis` picks the spin axis in the spin part's own frame
(1 = X, 2 = Y, 3 = Z; the gatling uses 3), and `Loading.SpinFree = true` spins it while not firing. So any
subpart names work for a WeaponCore turret, including a spinning barrel under a missile-style chain; keep the
barrels along the spin axis and the muzzles on the spin part (`MuzzlePartId` = the barrel), so they turn with
the barrels. A gatling turret built this way tracks and fires in game [owner].

### Several guns on one turret [HARD, WeaponCore `PlatformInit.cs`, `WeaponController.cs`, `SessionUpdate.cs`]

Part ids are found by name anywhere in the subpart tree, so one gun's azimuth part can sit under another gun's
elevation part. WeaponCore reads each parent's world matrix every tick and turns a part about its own origin,
round the subpart empty's Up (azimuth) or Left (elevation). A yaw-only part, such as a convergence mount on a
pitching cradle, names the same subpart as azimuth and elevation part, with `MinElevation == MaxElevation`;
`"None"` as the elevation part measures the aim from the block instead. Give each gun its own `MuzzlePartId`:
it keys the gun within the block subtype. A gun with `TrackTargets = false` and `TurretAttached = true` shares
the primary's target, and when it reaches one of its own limits it resets that target for the primary too.
Keep its limits out of reach in normal play: wide limits, or a rotate rate too slow to get there during the
primary's slews.

### ToolCore [wiki: Definition Fields, Turret Fields, Example Turret Definition, Required Files]

Tools are also sorters. A turret lists one or two `Subpart` entries with `Name` (no `subpart_` prefix),
`RotationAxis` (`Up`, `Forward` or `Right`), `RotationSpeed`, `MinRotation`, `MaxRotation`, plus `TargetRadius`.
Work shape fields use an `Emitter` dummy (for example `muzzle_projectile_001`) as the origin. For a dummy
inside a subpart the wiki says the name must include `subpart_`; the exact form is unclear, test it.
Definitions list in `Data\ToolCoreFiles.txt`, one file name per line, all directly in `Data`. Add the tool to the
`ShipTools` category (`ConveyorSorter/<Subtype>`) to bind left and right click.

## Build checklist

1. Plan the part chain and write the names down before modeling (names are the contract with the config).
2. One scene per moving part; link with `subpart_<Name>` empties; grid size identical across scenes (W001/W020).
3. Muzzle and camera dummies placed and rotated; check each along its +Y axis with the MCP's own `look`, else
   `scripts/views.py`.
4. No collision on subparts unless vanilla allows it (wiki); put collision on the base.
5. LODs and build stages per `block-scenes.md`.
6. Config names exactly match subpart names (minus the prefix) and dummy names.
7. SBC of a vanilla turret type under WeaponCore: `<AiEnabled>false</AiEnabled>` ("Block type"), elevation and
   azimuth limits equal to WeaponCore's `HardWare` ("What the configs expect"), and `<EmissiveColorPreset>` when
   the model has state lamps (`references/materials-catalog/emissive.md`, "Emissive presets and colors").

## Unverified

- Dummy-in-subpart naming for ToolCore.
- Weapon-side dummies beyond the page list; the WeaponCore wiki's `Animation-Basics` page (the movement code
  above was read instead).
- A turret run by the game's own turret code, without WeaponCore: its aiming and its barrel and muzzle dummies in
  game (the manual-control `camera` is read from code, step 6 of `references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart scenes"). The vanilla-type notes come from a
  SEUT-built `LargeMissileTurret` driven by WeaponCore, which works in game.
- Subpart facing on WeaponCore sorter turrets, and recoil clearance seen in game. The ToolCore notes have not
  been run through SEUT export or tested in game.
