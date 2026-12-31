# Keen's block style: measured sizes: Materials and decal sheets

Part of `references/keen-style.md`, which lists the other parts.

## Materials and decal sheets

### Material shares and mapping

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Make about half the visible surface PaintedMetal_Colorable (the plates) | 56% (50-74) | 47% (37-58) | 55% (49-76) |
| Make a quarter to a third PaintedMetal_Darker (frames, end caps, pipes, inner bays) | 26% (11-37) | 38% (21-47) | only 7% (4-17) |
| Change material at a step or a turn, almost never in the middle of a flat face (share of paint/Darker borders) | 97% (87-100) | 90% (75-100) | 100% |
| Where paint and Darker lie parallel, stand one proud of the other (either one on top) | about 60 mm (35-100) | about 23 mm (17-34) | the Darker part is the proud one in about 94% of steps |
| Keep Yellow a small accent on the port frames | 1.1% of the surface (0.1-3.5); 95-100% of it on port frames in blocks with ports | 4.9% (0.4-6.2); only about two thirds (21-85%) on port frames, and 3 of 8 port blocks use it mostly as trim | in 7 of 15 large models, all on ports |
| Keep bare metal, rubber, glass and emissive small accents | metal 1.3% of the surface (0.2-2.2); rubber, glass and emissive 0.1% or less each | metal 1.3% (0.9-3.9) | metal 4.7% |
| Map the painted metals (Colorable, Darker, VeryDark) and Rubber at 0.40 UV per metre: one repeat per 2.5 m, so a large-grid cell face spans 1.0 UV | 0.40 (Darker 0.39-0.40) | 0.40 (0.40-0.41), the same as large grid | paint 0.40; Darker 0.44 (0.40-0.57); Metal_Dull 0.62 |
| Map Yellow port frames and Conveyor denser | Yellow 0.71 (0.41-0.72); Conveyor 0.85 | Yellow 0.51; Conveyor 0.85 | |
| Lay Conveyor with U level (its ribs run along U) | every Conveyor wall in every model; on floors, U along a world axis | every model | same |

- **The painted metals, Chrome and Rubber have no grain**, so their UV rotation is free; Conveyor's ribs fix its
  direction.
- **Armor is coarser**: these are functional-block values. Armor-style blocks start at about 0.05 UV/m [SOFT: extrapolated]
  (`references/materials.md`, "Reuse workflow", step 4).

### Material roles

Shares in this table count every face, hidden ones included.

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Use VeryDark mostly as a shadow fill: recessed steps, inner frames, the far side of gaps | 2.2% of the area (0.5-7.6), in 21 of 28 models; parts about 300 x 140 mm | 12% (5-19), in 4 of 12 models, mostly as a body colour; it shows at about two thirds of its area share (0.67) | 5.4% (4.2-7.9), in 6 of 15 large models |
| Use Chrome for bare structural or moving metal (rods, pipes, hubs, rings, rails, handles), most pieces small | 2.1% (1.0-3.3), in 17 of 28; pieces about 180 x 105 mm, 60-110 mm thick (a typical piece about 64 mm; weighted by area, about 107) | 2.4% (1.5-3.3), in 8 of 12; about 35 mm thick (23-46) | 1.0% (0.5-4.7), in 12 of 15 large |
| Use Metal_Dull for small mechanism hardware: pads, clamps and the reused port latch kit | 0.34% (0.16-1.8), in 22 of 28; parts 43-50 mm thick | 1.9%, in 7 of 12; 30-35 mm thick | 1.6% (0.5-5.0), in 10 of 15 large; 50-70 mm thick |
| Use Rubber for hoses, cables, seals and small pads at clamps and gauges | 0.6% (0.4-1.2); parts about 51 mm thick (32-83) | 1.0%; about 15 mm thick | same |
| Put plain Emissive on small, nearly flat panels (strips, lamps and Emissive0-3 gauges: `references/keen-style/standard-parts.md`, "Standard parts") | 0.15% (0.04-0.25), in 14 of 28; panels about 314 x 105 mm (long side 166-538, short side 45-186) | in 1 model only | 0.72%, in 4 of 15 large |

- **VeryDark reads as shade.** It shows at about half its area share (0.52, range 0.26-0.89; paint about 1.2 times
  its share, Darker 0.76), and 62% of its faces look at other geometry within 0.25 m (paint a third, Darker 45%); it
  sits more hemmed in than Darker in 15 of 21 models. Open faces and undersides are allowed: the heavy calibre turret
  (N_L_HeavyCalibreTurret) has 16%, all on the underside, and the hydrogen engine (N_L_HydrogenEngineReskin) 17%,
  more open than its Darker.
- **On small grid VeryDark is a body colour**, not a shadow fill: the rocket launcher (N_S_RocketLauncherReskin)
  22%, the survival kit (N_S_SurvivalKitReskinSmall) 18%. Its faces are no more hemmed in than Darker (a quarter of
  them look at geometry within 50 mm, a third for Darker).
- **Chrome runs can be long**: a few joined pieces reach 3 m (the bulky hydrogen tank).
- **The port latch kit** (Metal_Dull rails 480 x 50 x 20 mm, pins 56 x 28 x 28, latches 60 x 56 x 44, plates
  76 x 40 x 12) appears in 16-18 newer large models and 7 classic ones, but is over half the Metal_Dull area in only
  9 of 22 (about a fifth on a typical block). The rest is pads, clamps and other mechanism parts, such as the
  landing gear pads. Small grid mostly lacks the kit; about half its Metal_Dull (15-94%) sits within 0.25 m of a
  Conveyor face. Three classic models also carry long round Metal_Dull rods, 3.2 m x 80 mm.

### Decals

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Cover about 6% (large) to 9% (small) of the visible surface with decals | 6.1% (4.1-8.4); a single-cell block carries about 400-1000 decal pieces | 8.9% (5.8-14.5) | about 1%, on every host |
| Use the decal variant that matches the face under it | 87% of decals (82-94) | 84% (79-91) | |
| Give Darker at least as many decals as paint (decal area per host area) | Darker 5.8%, paint 4.5%: Darker about 1.1 times paint block by block, at least equal in 17 of 28 models; on the visible surface 10.1% against 6.0% (1.55 times, at least equal in 19 of 26) | paint 7.2%, Darker 5.1%, about equal block by block (1.03; Darker at least equal in 6 of 10) | about 1% on every host |
| Give VeryDark about as many as paint, bare metal fewer, Yellow none | VeryDark 4.5%, Chrome 2.8%, all bare metal 0.7%; Yellow 0% (17 of 24 models with Yellow have no decal on it) | VeryDark 3.7%, bare metal 0%, Yellow 0% (7 of 10 have none) | Yellow none |
| Use these sheets (newer large: models out of 28 that use each) | Atlas3 28, Atlas1 27, Atlas4 23, ButtonsAtlas 22, Atlas2 21, Decals (bolts, signs) 20, Paneling 15 | Atlas3 12 of 12, Atlas4 11 of 12 | only Decals (bolt heads, seams #58 and #61), Paneling (7 of 15 large) and TextAtlas; no Atlas1-4 or ButtonsAtlas |
| Use Atlas1 relief plates as slot or louvre inserts on Darker or paint | #5 comb: Darker 40%, paint 38%, Chrome 15%; #3: half on Darker, half on paint (both sized in `references/keen-style/standard-parts.md`, "Standard parts"); #6 272 x 201 (253-322 x 180-268): two thirds on Darker | rare: #5 once, 829 x 78 | not used |
| Bend Atlas4 bands round curved and bevelled parts and carry them on over sharp edges | #4 striped band about 42 mm wide (34-64), #6 raised blocks about 50, #5 perforated about 58 (31-70); on paint, Darker and Chrome | only #4, in 4 of 12 models, as wide panel fill (0.05-1.6 m), not as bands | not used |

- **Decal variant follows the host**: _Colorable on paint (Atlas1Colorable for Atlas1, used for 75% of the Atlas1 on
  paint), _Darker on Darker, _Chrome on bare metal. Where a sheet has no variant for the host, use the closest one:
  - On VeryDark: _Darker for Atlas3 (87%; on small grid two thirds, the rest _Chrome) and for ButtonsAtlas (two
    thirds; on small grid, both models that put it on VeryDark), plain Atlas1 (68%). Atlas4 has a _VeryDark variant,
    but VeryDark hosts take _Darker (50%) about as often as _VeryDark (47%); small grid leans to _VeryDark (65%).
  - On Darker: plain Atlas1 (84%; two thirds on small grid), since Atlas1 comes only plain and Colorable.
  - On Chrome: ButtonsAtlas and Atlas1 have no Chrome variant; use ButtonsAtlas_Darker (every case) and plain
    Atlas1 (75%).
- **Atlas1 #3 and #6 carry their louvres in the normal map** (#6 also an A-frame); #5 is a comb of six tall slots.
- **Atlas4 bands stay bent or continuous.** Nearly every piece (94-100%) either bends more than 5 mm out of flat
  (#4 86%, #6 71%, #5 all) or carries on as the next piece of a chain round a turn of more than 20 degrees (#4 about
  two thirds, though 3 of 12 models never do it; #6 and #5 rarely). Closed rings round cylinders count.

### Examples

- **Industrial assembler (N_L_AssemblerIndustrial)**: Colorable plates about 47% and the Darker frame about 42% of
  the visible surface, far more Darker than most. Yellow is almost all port frames, apart from a few small latches.
  The big side port's Conveyor sits about 110 mm behind the frame front, the two small ports on top about 35 mm.
- **Heat vent (N_L_HeatVent)**, top corner: the #3 slot with knob sits right in the corner, its knob end a second
  #3 quad; the #10 ring disc sits just inside the corner, about 80 mm clear of the edge bevel. All are
  Atlas3_Colorable, because the face is paint.
- **Bulky hydrogen tank (N_L_BulkyHydrogenTank)**, side port: a bare yellow frame, the sunk Conveyor back face with
  its ribs level, an Emissive0-3 gauge of four tiles about 113 x 100 mm, Metal_Dull latch rails 481 x 50 mm, a
  Chrome pipe, a VeryDark step deep in the recess beside the port, and an Atlas3_Darker #36 trapezoid bar
  1062 x 67 mm on the Darker frame.
- **Landing gear (N_L_LandingGearReskin)**: black Rubber hoses 30-55 mm thick, a Chrome hub carrying the matching
  Atlas3_Chrome decal, a short Chrome bar at the edge, a Metal_Dull lock pad (not the port latch kit), and a plain
  Atlas1 #5 strip 387 x 60 mm on the edge of the Darker panel.

### Tires and wheel prints

- **Keen's large tires** [HARD, the large-grid `WheelSuspension*.mwm` measured]: lug tops and sidewall
  `RubberWheels`, groove walls `RubberDry`, and a 45-degree bevel in `RubberWheelsScratched` on every lug edge, the foot
  where the lug meets the groove included (about as wide as the top one). Median width 23 mm on the 1x1, 34 on the 2x2,
  52 on the 3x3 (mostly 38 to 57) and 50 on the 5x5. A smooth bevel that wide fails the shading check
  (`references/bpy-recipes/bevels-shading.md`, "Shading check"); about 39 mm passes.
- **Offroad wheels use one rubber** [HARD, `WheelSuspension*_Racing.mwm` measured]: `RubberWheels` on the whole tire,
  bevels included; plain `Rubber` only inside the rim.
- **Triangles, suspension with its wheel, main model then LOD1 to LOD3** [HARD, measured]: 3x3 13,500 / 5,700 / 1,500 /
  360, 5x5 19,900 / 8,000 / 2,300 / 370, offroad 3x3 44,600 / 21,700 / 11,500 / 4,300, offroad 5x5 86,200 / 44,200 /
  25,700 / 7,400. The 3x3's LODs start at 5, 60 and 120 m.
- **A modded wheel needs no motion model** [HARD, `MyFakes.WHEEL_ALTERNATIVE_MODELS_ENABLED` is false and
  `MyWheel.SwapModelLogic` returns on it, 1.211]: `Data/WheelModels.sbc` names a blurred `*_Motion1.mwm` per wheel for
  high spin, but the game never swaps to it.
- **Rubber textures show a line where they repeat** [HARD, measured on the 4096 px files]: across the wrap,
  `RubberWheels`, `RubberDry` and `RubberWheelsScratched` jump about three times as much in brightness as between two
  rows inside. Keep whole-number UV lines off a tire's centre line and other places players look at, and give each part
  that fits inside one tile its own offset. Keen's own 3x3 has the line down its tread.
- **Hide the change from `RubberDry` to `RubberWheels` on a row where they match** [HARD, `_cm` files compared]: at V 0.03
  to 0.06 the two differ by 0.3 of 255 on average, at 0.31 to 0.36 by 0.6, and in most other rows by 1 to 7. V counts from
  the top of the picture here; Blender counts from the bottom. `RubberWheels` is lightest at V 0.375 to 0.56, 24% above
  `RubberDry`'s average, so lug tops mapped there stand out from the grooves.
- **Wheel print decals: keep `MinSize` x `Spacing` between 1 and about 1.3** [HARD, `MyWheel.cs` `CheckTrail`,
  `ProcessTrails`, `AddTrails`]. The game reads that product as the distance between prints squared. After a skip
  (a jump, a bump) it steps on by the product instead of its root: above 1.3 prints land where nobody drove, and
  below 1 none are laid until the gap is 16 prints long. Each print is a straight square, so an unbroken side line
  kinks at every joint in a turn: use separate marks that stop short of the print's ends.
- **A ground print with only a normal map is mostly shadow** [HARD, `Decals/Decals.hlsl`, run offscreen; owner saw it
  in game]: the game darkens every slope, lit ones too, and stacked prints seen from far add up to a black track. To
  stop it, the decal definition needs all four textures:
  - `NormalmapTexture` with alpha 0: the alpha is gloss, added to the ground over the whole square.
  - `ColorMetalTexture` all zeros, alpha (metalness) included.
  - `AlphamaskTexture` all zeros. Keen's `Textures/Decals/Trails/Wheel3x3_alphamask.dds` is, and a mod can name it. A
    missing mask counts as fully opaque, so the zero colour map paints the whole square black.
  - `ExtensionsTexture` with red 1: no darkening up to 14 m.
- **The shading map needs a colour map and a normal map beside it** [HARD, `MyScreenDecals.cs` `DrawBatches`]: with
  either missing, the renderer throws "Unknown decal type".
- **Past 14 m a print darkens by (14 m / distance) squared**, distance measured along the view [HARD, run offscreen].
  A half-float red of R in the shading map holds that off to 14 m x the square root of R: the game keeps the value
  above 1 and cuts only the result.
- **Bend the slopes, or a dip shows only as two thin lines** [HARD, run offscreen; owner liked the result in game]: a
  print shows by 4 x (1 - its normal's z), so the ground tilts by about twice the slope (in radians) cubed. One print
  shows nothing below about 6 degrees and shows in full above 41. Give each slope the length steepest slope x cube root
  of (slope / steepest slope), direction kept, and a rounded dip shades as one again.
- **Put slopes in several directions, and judge a preview at a low sun (20 degrees) and a high one** [HARD, run
  offscreen]: sunlight shows a slope only where it crosses it. Straight bars all but vanish with the sun along them,
  where chevrons or dimples look the same from every side. At 70 degrees everything shows about 7 times fainter than at
  20.
