# Designing a turret or weapon model

What a turret or weapon block needs beyond any other block. Read `design-detailing.md` first: the workflow,
structure, surface detail and review loop there apply to turrets too. The look of the gun itself (barrels,
muzzle devices, shells) comes from the concept art and the owner, not from this file. Tags as in SKILL.md.
The technical side (names, configs, dummies, the sweep and scope checks, collision) is in `weapons-turrets.md`;
this file keeps the design rules and points there.

## Contents
- Workflow additions
- Structure and moving parts
- Dummies
- Interaction and ammunition
- Checking

## Workflow additions

1. **The design doc also names the subpart chain**: which subpart each part moves with, the subpart and dummy
   names, and the elevation limits. If the model replaces an existing weapon, read its definition first and
   match its names, or plan the config change with it (`references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart
   scenes"), and fill in the replacement contract (`design-detailing.md`, "Replacing a block's model").
2. **Ask what drives the subparts.** Vanilla turret types hard-code names and spin; WeaponCore reads part names
   from its config, so any names work (`weapons-turrets.md`, "Spinning barrels").
3. **Keep pivot, muzzle and scope markers** as plain empties while detailing in one scene; they become the
   subpart empties and dummies at the split.

## Structure and moving parts

- **Clearance first.** The muzzle must clear the blocks in front at the lowest elevation. Reach that height with
  the base and support proportions or with a plinth under the turret; which one is a style choice, so ask.
- **Pivot below anything it carries**, so the bearings never cut into the part above them.
- **Elevation equipment stays inside the supports** [owner]; the rule and the sweep check are in
  `weapons-turrets.md`, "Clearance for moving subparts".
- **The elevating part needs visible support** from the azimuth part (`design-detailing.md`, "Carried parts
  need visible support").
- **Nothing hangs past the turntable**: parts on the azimuth part stay inside its edge.
- **Sweep radius**: everything on the azimuth part stays within half the block's width of the azimuth axis,
  since it sweeps a full circle. Only the barrels reach past the block (a shipped 5-wide turret's muzzles sit
  12.7 m from its azimuth axis [HARD, read from its `.mwm`]). To keep long barrels from reaching further past
  the block, move the azimuth axis forward on the gunhouse so more of the gunhouse sits behind it [owner].
  Build stages show the barrels at rest like the rest of the outline; stages use Main's collision, which covers
  only the base, so the overhang cannot catch a neighbour.
- **Openings in the gunhouse (embrasures)**: whatever of the elevation part passes through an opening in the
  azimuth part (mantlet, cheeks, gun shields) clears the opening's edges across the whole elevation range. A
  drum or mantlet centred on the trunnion axis keeps one even gap at every angle, so make the part that fills
  the opening round about that axis, cut the opening's top edge back for maximum elevation, and check both
  limits numerically.
- **Every subpart looks connected** [owner: "weapon subparts should not look like they are just floating in the air
  from outside"]: from outside, no open
  air or daylight shows between a moving subpart (azimuth, gun, barrels) and the part or block that carries it, at any
  yaw or pitch. Only a design meant to float (magnetic, levitating, magical) is exempt: say so up front. Check by
  casting rays from outside views through each such gap over the whole turning range (none may pass, except where the
  design shows open space on purpose), and look at renders from a few angles.
  Example, a gun on trunnions over an azimuth base [HARD, ray scans]: a straight top under the gun shows light even at
  an even gap. Make the gun's belly round about the trunnion axis (radius `r_in`), the azimuth top an arc about that
  axis (`r_out`) at least `2 * acos(r_in / r_out)` long (20 degrees for 0.65 and 0.66 m), and close the belly's ends
  with ring-sector lips. The arc took one turret from 267 rays through to 0.
- **Collision for a housing that is not round** (a box gunhouse): all collision sits on the base and covers the
  turret at rest (`references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart scenes", "Collision on the base"). Choose between a cylinder about the azimuth axis
  out to the housing's farthest corner, which covers it at every azimuth but is bigger than the housing at
  rest, and a hull of the housing at rest, which fits at rest but leaves turned corners uncovered and covers
  empty space [owner chose the cylinder for a box gunhouse].
- **Superfiring over a twin** [HARD, WeaponCore `WeaponTracking.RayCheckTest` and `WeaponTypes.cs`]: the
  line-of-sight ray from the scope stops on the lower turret's collision shapes, and a hit on the same construct
  pauses firing (`RayCheckSelfHit`). So collision, not cells or mesh, sets how low a twin mounted above and
  behind can fire. Keep the collision top at the roof, give roof equipment (periscopes, sensor domes) no
  collision, and keep that equipment out of the barrels' lanes.
- **Shallow bores, no rifling** [owner], as on every SE weapon (`weapons-turrets.md`, "Barrels on any weapon").
- **Radial symmetry on spinning parts** [owner]: build every repeated element from one pattern rotated by its
  position angle, so a spinning cluster looks the same at every angle.

## Dummies

- **Muzzle dummies** sit where rounds leave the barrel, pointing out along it (+Y in a subpart scene). When
  WeaponCore spins the barrel part, the muzzles go on the spin part (`MuzzlePartId` = the barrel), so they turn
  with the barrels (`weapons-turrets.md`, "Spinning barrels").
- **Scope dummy** (WeaponCore `Scope`) outside every collision shape at every elevation (`references/weapons-turrets/vanilla-and-splitting.md`,
  "Splitting a turret into subpart scenes", "Scope clear of the collision"). The manual-control `camera` is a
  separate dummy ("Camera for manual control" there).
- Verify each dummy's world position in a fresh update after moving it (`references/bpy-recipes/moving-parts.md`, "`matrix_world` in a
  scene that is not on screen is stale").

## Interaction and ammunition

- **Terminal, inventory and conveyor access on the fixed base** [HARD, game code: detectors in subparts are
  ignored], outside the turntable's sweep (`interaction-highlights.md`).
- **Show how ammunition reaches the gun** [owner]: a visible path from the fixed base, through the rotating
  joint, to the part that feeds the gun. A hatch with nothing behind it reads as a joke. If a feed part on the
  elevating part lines up with one on the base, check their clearance across the full elevation range.

## Checking

- **Left and right are the weapon's own**, facing its muzzle (`design-detailing.md`, "Checking and reviewing").
- Before export, sweep the elevation part through both limits, the recoiling barrels at minimum, zero and
  maximum elevation, and, for superfiring, a copy of the turret at the twin's offset: cast the upper scope's
  ray over the lower turret's collision at the lowest angle the twin should fire.
- Give the user in-game test steps that cover subpart facing, spin axis, muzzle direction, scope clearance
  (the turret tracks without stalling), elevation limits matching the config, recoil gaps, and LOD switches.
