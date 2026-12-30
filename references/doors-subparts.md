# Doors and animated subparts

Read this for any door, hatch, gate or other block whose parts move (the moving parts are subparts). For
turret subpart chains (rotor-style movement driven by the game) see `weapons-turrets.md`.

Sources: Chipstix213's two-part Advanced Door tutorial (auto-generated transcripts, so wording is uncertain),
checked against the decompiled game code (`MyObjectBuilder_AdvancedDoorDefinition`, `MyAdvancedDoorDefinition`,
`MyAdvancedDoor`). Nothing here has been built or loaded by this skill. Tags as in `SKILL.md`; most [SOFT]
items here are video claims.

## Contents
- The three door kinds
- Model side (Blender)
- Orientation quirk
- SBC side: advanced door definition
- Maintenance panels and launcher hatches
- A folding part's hinge without its own subpart
- Gotchas

## The three door kinds

- **Standard door** (`Door`): one or two parts slide left or right, chosen by the preset subpart name (`door left`,
  `door right`). Movement is hardcoded; the SBC only sets opening distance and speed [SOFT, video].
- **Sliding door** (`AirtightSlideDoor`): two parts slide and rotate into the edges, again by preset subpart
  names and hardcoded [SOFT, video].
- **Advanced door** (`AdvancedDoor`): any number of subparts, each with its own slide or rotate action, delays and
  sounds, all described in the SBC. There is no advanced door in the vanilla game data (a search of
  `Content\Data\CubeBlocks` finds none), so a modded one is the only working example [HARD].
- Nothing animated in Blender carries over to the game; animations in the video are only previews [SOFT].
  Space Engineers also has animated entity components (simple scripted slide and rotate, documented by Digi on the
  official modding wiki) that can be attached to any model [SOFT, not read].

## Model side (Blender) [SOFT, video; SEUT operators HARD, read in source]

1. The main scene holds the door frame mesh and the dummies; everything else moves as subparts.
2. Each moving piece is its own scene of type **Subpart**, holding a mesh in its Main collection **and a
   collision object**. The video says the door does not work if any subpart lacks collision, even a tiny bolt
   that needs none. The game does create subpart physics from the subpart model's collision shapes
   [HARD, `MyAdvancedDoor`], so give every subpart at least one shape.
3. Link a subpart into the main scene with an empty: `Add Preset Subpart` (door left/right for standard doors) or
   `Add Custom Subpart` with your own name for an advanced door. Parent the empty to the main object, then pick
   the subpart scene in its properties.
4. Highlight and use: `detector_advanceddoor_<n>` only works on advanced doors; a `detector_terminal_<n>` empty
   opens any door type. A highlight empty can target a **subpart empty** instead of a mesh, which is how a
   door highlights its moving panels.
5. Subparts of an advanced door are all referenced to the main model's origin, so each subpart is modelled at
   its final position relative to the main origin and its empty sits at (0, 0, 0). To place a part off-centre,
   model it off-centre: first where it sits in the block, then turn the subpart scene's content 180 degrees
   about Z through the origin ("Orientation quirk"), so a part at block (x, y, z) ends up at (-x, -y, z) in its
   subpart scene. Identical-looking parts (two mirrored locks) therefore need two separate meshes and scenes;
   they cannot be duplicates of one instance.
6. An advanced door can give subparts their own build stages (BS collections in the subpart scenes), where vanilla
   doors only use whole-door stages [SOFT, video].

## Orientation quirk [HARD, SEUT source and game code; door result not seen in game]

Door code rebuilds each subpart's matrix from the block origin (`MyDoor`, `MyAdvancedDoor`), so the empty's
rotation never reaches the game: turn the content of each door subpart scene 180 degrees about Z (its front
toward +Y) instead, as in `modeling-rules.md`, "Which way a subpart faces". The video's fix (rotate the empty)
changes only the Blender preview. In-game test steps for the user: open and close the door, and check that
every part starts and moves where it was modelled.

## SBC side: advanced door definition [HARD fields, SOFT XML element names]

SEUT writes a normal `CubeBlock` definition (mount points included). Change it to
`xsi:type="MyObjectBuilder_AdvancedDoorDefinition"` with `TypeId` `AdvancedDoor`, then add by hand:

- `ResourceSinkGroup`, `PowerConsumptionIdle`, `PowerConsumptionMoving`.
- `Subparts`: a list of subpart definitions. Each has `Name` (the subpart model file name without extension;
  the game loads `<directory of the main model>\<Name>.mwm`) and an optional `PivotPosition` (read from the
  model when absent). The video lists the empty names without the `subpart_` prefix. The first one defined is
  part ID 0, then 1, 2 and so on.
- `OpeningSequence`: a list of openings, each with:

| Field | Meaning |
|---|---|
| `ID` or `IDs` | Part index; `IDs` takes a list such as `0,2,4-6` (comma list and `a-b` ranges) |
| `Move` | `Slide` or `Rotate` (the only two) |
| `SequenceType` | `Linear` (the only value) |
| `Speed` | Movement speed; rotation speed is not in clear units, tune by eye |
| `SlideDirection` | Vector for slides. The video's cheat sheet: X sideways, Z forward/back, Y up/down in game space, which is Blender Y and Z swapped |
| `MaxOpen` | Metres for slides, degrees for rotations |
| `RotationAxis`, `PivotPosition`, `InvertRotation` | Rotation axis `X`, `Y` or `Z`, hinge point (needed unless the part rotates about the model centre), direction flip |
| `OpenDelay`, `CloseDelay` | Seconds. The sequence runs in reverse to close, so a part opened last is closed first unless its `CloseDelay` says otherwise |
| `OpenSound`, `CloseSound` | Sound names; separate sounds per stage are possible |

The same part ID can appear in several openings to combine a slide and a rotation (for example a lock turning
while a bolt slides). Scaling or hiding a part is not possible; parts only move [SOFT, video].

Element names inside the lists come from the object builder types (no `XmlArrayItem` renames were found, so the
items are probably `SubpartDefinition` and `Opening` elements); confirm against a working modded advanced door
before relying on them.

## Maintenance panels and launcher hatches [HARD, game code and `EntityComponents.sbc`, 1.211; not built by this skill]

A panel or hatch that slides or swings on any block type, with no door code: a subpart driven by a
`MaintenancePanelComponent`. Keen uses it for the access panels (`LargeBlockAccessPanel1` to `4`) and, since Warfare
III, for the large torpedo launcher's hatch.

- **Model**: the panel is its own subpart scene linked by a `subpart_<Name>` empty. The component takes the subpart
  whose empty name contains its `SubpartName` (`subpart_Hatch` for `Hatch`); a block with only one such component and
  no `SubpartName` takes any subpart. Players open and close it by hand through a `detector_maintenance` empty (use
  object "maintenance"; the small warhead reskin names it `detector_maintenance_small`). With several panels, `DetectorName` names the
  detector each one answers to (access panel 4: `detector_maintenance_8229`). Warhead reskins carry
  `subpart_*_Hatch` and `detector_maintenance` empties, the jump seat a `detector_maintenance`.
- **Definition fields** (`MyObjectBuilder_MaintenancePanelComponentDefinition`): `IsRotation` (swing, or slide when
  false), `OpenDirection` (slide: `Base6Directions` index, 0 Forward, 1 Backward, 2 Left, 3 Right, 4 Up, 5 Down;
  swing: rotation axis, 0 X, 1 Y, 2 Z, 3 the custom axis in `HingePosition`), `MinPosition` and `MaxPosition`
  (metres for a slide, degrees for a swing), `HingePosition`, `UseobjectHingePosition` and `UseobjectOpenDirection`
  (the hinge and axis the detector swings about, so it follows a swinging panel), `OpenSpeed`, `CloseSpeed`,
  `DefaultOpened` (new in 1.211), `DefaultOpeningDirectionRevert`. The block's entity container in
  `EntityContainers.sbc` adds the component by subtype.
- **Which frame the fields use** [HARD, `MyTranslationAnimator`, `MyRotationAnimator` and
  `MyMaintenancePanelComponent`; checked against Keen's torpedo launcher model, not seen in game]:
  - `OpenDirection`, the swing axis and `HingePosition` are read in the subpart's own frame, the
    `subpart_` dummy's axes as the exported model stores them. In the directions `scripts/mwm_dummies.py` prints,
    Forward is the dummy's `fwd`, Up its `up`, and Right is `fwd` x `up`; Backward, Down and Left are their
    opposites.
  - For a swing about X, Y or Z, `HingePosition` is the pivot point in that frame. For the custom axis (3), it is
    both the axis direction and the pivot, which cancel, so that axis always runs through the subpart's origin.
  - `UseobjectHingePosition` and `UseobjectOpenDirection` are in the block's frame, because the detector belongs to
    the main model. A sliding panel needs neither: the detector slides along `OpenDirection`, turned into the
    block's frame.
  - Keen's torpedo launcher shows this. Its `subpart_Hatch` dummy has `fwd (0, -1, 0)` and `up (0, 0, -1)`, so
    `OpenDirection` 1 (Backward) is the block's +Y, and the hatch on the front face slides 1.4 m up.
  - An unrotated SEUT subpart empty in a main scene exports turned half round (`modeling-rules.md`, "Which way a
    subpart faces"), so Forward and Backward swap against the block, as do Left and Right; Up and Down stay.
    Read the exported dummy with `mwm_dummies.py` before picking a direction.
- **Torpedo launcher hatch**: `IsRotation` false, `OpenDirection` 1, `MaxPosition` 1.4 (a 1.4 m slide), speeds 2.3,
  `DefaultOpened` true, `SubpartName` `Hatch`. Its container adds `MissileLauncherHatchComponent` too, which opens the
  panel when the launcher is switched on and closes it when off (`references/weapons-turrets/vanilla-and-splitting.md`, "Vanilla missile and flare launchers").

## A folding part's hinge without its own subpart [HARD geometry; swing look SOFT]

Before animating a separate hinge subpart on a folding part (door, ramp, hatch, landing leg, wing), offer the user a
single-pivot hinge, its look built into the two main pieces: fewer subparts, simpler animation, fewer triangles.
One pivot matches the open and closed poses of two turns about parallel axes (unless their angles cancel), but the
pieces may part or clip midway: fine for a fast animation; for a slow door the player watches, show that pose first.

## Gotchas

- **Do not name a subpart scene (and so its `.mwm`) the same as its empty.** The advanced door system loads
  subparts by file name as well as by dummy, so identical names produce a duplicated, stationary ghost part
  with no collision [SOFT, video]. Use generic scene names (`subpart_1` to `subpart_8` in the video) and
  descriptive empty names.
- Every subpart needs collision (above), and adding or moving one needs a game restart; a change to its own mesh needs only a
  reload (`references/export-and-test.md`, "Fast in-game loop").
- Keep a subpart scene on the same grid scale and export settings as the main scene (W001, W020).
