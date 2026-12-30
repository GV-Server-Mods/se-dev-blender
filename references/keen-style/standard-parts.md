# Keen's block style: measured sizes: Standard parts

Part of `references/keen-style.md`, which lists the other parts.

## Standard parts

Keen's newer blocks reuse a small kit of parts. The fixed modules are modelled and sit on their dummies: the conveyor
port, the Terminal panel and the screens (the same on both grids: `references/keen-style.md`, "Grid scale"). Everything else is surface detail,
mostly Atlas3 decals with Atlas4 bands, Decals seams and bolts and some Atlas1, on flush, raised or recessed host
plates: vents, grilles and hatch panels in sets of about four; small dishes, dimples, rings, slots and bolt tabs by
the dozen. On small grid most modelled detail disappears. Classic blocks share the port, its bars and the 244 x 140
terminal to the mm, but use no Atlas3 or ButtonsAtlas decals: their vents and plates are geometry or the Doodads
texture. Model counts in brackets are out of 28 newer large or 12 newer small models.

### Modules on dummies

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Use the stock conveyor port unchanged, centred on the conveyor dummy: a PaintedMetal_Yellow frame with 45-degree corner chamfers | 1.36 m square (0.54 cell), 287 mm deep; face about 92 mm wide (80 flat plus small edge bevels) | 340 mm (0.68 cell), 72 mm deep; face about 24 mm (15 flat); the small reactor has a 314 mm variant, 66 mm deep | same to the mm (1358-1360 mm, 287 mm deep) |
| Recess a Conveyor shutter (slats with small hinge knuckles) in the frame | 1172 mm square, about 100-110 mm below the lip (104-115 over 17 blocks; a small 340 mm port on a large block: about 35 mm) | 288-290 mm, about 45-55 mm below the lip | same, about 100-115 mm below the lip |
| Keep the lip flush with the hull | within 15 mm in 14 of 19 models; the bulk cargo container, assembler, safe zone and survival kit ports stand 30-95 mm proud | flush or up to 37 mm proud, never below | flush |
| Ring the frame with a 45-degree chamfered moat | 119 mm deep on the stock version (advanced refinery, railgun, turrets), 10-240 mm elsewhere | 47 mm on the stock version | same 119 mm |
| On about half the blocks, set the port in a dark surround (the rest leave it in the Colorable hull) | Darker or VeryDark, 1.6-2.1 m across | | |
| Fit about two ports per block | 2 (2-3) | | more: 4-6 (median 4), on 7 of 15 large models |
| Give every port two yellow bars, 110 mm apart centre to centre | 45 mm wide x 57 mm tall, 1.0 m long plus 60 mm Metal_Dull end blocks (1.12 m overall), 13 mm proud of the lip | small port: 30 x 32 mm, 200 mm long, 11 mm proud; large ports keep the large bars | same to the mm |
| Seat the bars on Metal_Dull posts and foot plates, and line the frame's inner edge with Metal_Dull strips | posts 30 x 30 x 55 mm, foot plates 77 x 39 x 14, strips 482 x 52 (thinner on some newer variants) | | same to the mm |
| On blocks that take upgrade modules (assemblers, refineries), mark each mount with a half-size port frame, no bars, centred on detector_upgrade and standing proud of the face | 680 mm outer (0.27 cell), about 144 mm deep, a 584 mm Conveyor face 36 mm below the lip; about 85 mm proud on the advanced refinery; 8 each on the industrial assembler and advanced refinery | none (no upgrade dummies) | same, 8 each on the assembler and refinery (about 86 mm proud on the refinery); the ion thrusters' detector_upgrade has no frame |
| Put a Terminal panel (the block's keypad) on detector_terminal in one of two stock sizes, not scaled with the grid | 244 x 140 mm on a 24 mm box (the classic part, reused on the advanced refinery, drill, safe zone and welder) or 254 x 150 on a 28 mm box (battery, hydrogen engine, reactor, small cargo container); other blocks scale it to 158-283 mm long | the 254 x 150 face, only on the small cargo container | 244 x 140 on a 24 mm box |
| Back it with a dark plate | PaintedMetal_Darker on 22 of 37 panels (Colorable on the reactor, jump drive and gatling), about 350 x 220 (250-470 x 160-280) | VeryDark | a 320 x 216 PaintedMetal_Darker bezel |
| Place the keypad right beside a port, level with the port centre, just outside the yellow frame | edge 15-180 mm from the frame (about 70; industrial assembler 36), 0.8-0.95 m to one side of the port centre; face within 3-70 mm of the dummy; on a one-cell side 1.25 m up and 0.3-0.5 m from the edge; on a side with no port about 1.55-1.6 m up | about 130 mm from the port frame, 0.23 m above the port centre, in a 103 mm deep alcove (small cargo container) | at cell mid-height (1.25 m), 0.82-0.90 m beside the port |
| Sink it into the face, flat to it | 5-40 mm in, or a raised housing up to about 35 mm proud; most flat, a few tilted 10-14 degrees, 45 degrees on chamfers | | about 2 mm in (the refinery's stand 27 mm proud), turned 15 degrees off the face on 20 of 32 panels (assembler, both cargo containers, reactor) |
| Use about two per block, on one to three sides (usually two) | 2 (1-4); on half the blocks one also sits on the top or bottom | 2 | 4 (2-6), on 4-6 sides, top and bottom included |
| On a block with LCD areas, use CockpitScreen_01-04 faces (blank without them: "A screen that only looks like one" below) in a PaintedMetal_Darker or VeryDark bezel, sized to the block | survival kit 670 x 417, flat (the unit sits 78 mm back in a recess); medical room 400 x 213, tilted 10 degrees; turret control a 979 x 604 main and a 222 x 345 side screen, both tilted 18 degrees, plus two 174 x 290 on 45-degree chamfers; 1-4 per block | the same size (the small survival kit keeps 670 x 417) | no built-in screens |

- **A screen that only looks like one: use Keen's painted ring display, not `CockpitScreen_*`.** `CockpitScreen_*`,
  `ATM_Screen`, `ContractsScreen_*`, `StoreScreen_*` and `VendingScreen_01` share one 4 x 4 texture, colour 0-4 of 255
  [HARD, measured]. They show a picture only where the block's SBC has `ScreenAreas`: the game then draws the area's
  script, "OFFLINE" without power, and with power but no script "ONLINE" on an LCD panel and nothing on a cockpit or
  other block [HARD, `MyTextPanelComponent.SetDefaultTexture`, `MyMultiTextPanelComponent`]. Keen's static screen, on
  some 70 vanilla blocks, is a blue ring display painted into its cockpit textures. Its materials are in
  `Materials.blend`; UV boxes as (left, top, right, bottom) from the top left [HARD, read from the textures]:
  - `CockpitFighter_Interior`: single ring, portrait (.705, .784, .844, .994); double ring, portrait (.848, .781, .994,
    .998); trapezoid (.602, .551, 1.0, .777); keyboard (.004, .396, .275, .990).
  - `CockpitLarge`: wide ring (.013, .772, .390, .990); strip of three rings (.010, .635, .516, .762).
  - `CockpitSmall`: ring (.486, .332, .566, .395); three rings (.598, .332, .678, .395); square ring (.639, .715, .750,
    .820). The first two boxes hold a thin grey frame: crop about 2% inside.
- **Flush debossed `Terminal` screen alternative** [HARD, inspected on `terminal_panel_cm.TIF`; owner]: when a
  clean flush keypad is preferred over the bulky 3D vanilla keypad frame, carve a simple ~18 mm 45°-beveled
  deboss into the hull plate and seat a single portrait `Terminal` screen quad (~146 × 250 mm, left-half UV crop
  `u 0.015–0.530, v 0.052–0.990`) inside it (`references/bpy-recipes/decals.md`, "Flush vanilla `Terminal` keypad
  screen").
- **A keypad in a deck or a turret base sits in a low spot, never behind a bare raised collar** [HARD, ray cast through
  the game's models]:
  - Drill (`DrillReskin`, on top beside the port): the painted rim panel dips 32 mm across its full width, on 45 mm long
    ramps of about 45 degrees. The dark housing stands on that floor, back up level with the panel, with about 35 mm of
    floor showing at each end.
  - Gatling and rocket turret bases: a pocket with painted, near vertical sides, its dark floor about 34 mm below the
    panel and 45 mm below the raised lip. The keypad leans back 10 degrees, its middle level with that floor.
- **A large port on a small block** keeps the 1.36 m frame (1.34 m on the small survival kit), the shutter and the
  large bars, but can be much shallower (small cargo container below). The classic small medium cargo container
  (S_CargoContainerMedium) mixes 2 large and 2 small ports.
- **Conveyor-only ports** [SOFT, owner]: on a block with no inventory or terminal (like the vanilla conveyor
  tubes), face the shutter with `Conveyor_Yellow` instead of the grey `Conveyor`. The rest of the port and its
  detector: `interaction-highlights.md`, "Conveyor connection points".

### Surface detail

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Dress control areas with a few ButtonsAtlas panels | on 17 of 28 models, about 4 panels per block (1-11), each type 1-2 per block: #1 toggles 190 x 95, #2 seven keys 237 x 98, #3 six keys 149 x 98, #21 keypad 216 x 98, #34 knobs 177 x 175 | about 0.6x: #1 117 x 58, #2 140 x 70 | none (no ButtonsAtlas) |
| Add single buttons and LEDs at their real size | LEDs #17/#18 28-33 mm, big buttons #19/#20 40 mm, rockers #32/#33 50 x 30, jacks #46-48 34 mm, knob #50 40 x 34, slot #56 37 x 23, E-stop #58 69-82 mm, socket #65 69 mm | about the large size (E-stop 69 mm, rockers 52 x 30, LED #18 40 x 19); jacks and sockets 14-36 mm | none |
| Host the controls on Darker, Colorable or VeryDark, mostly on the flat host face | Darker about half, Colorable 40%, VeryDark 15%; a few in a recess or on a raised box | | none |
| Light with flat Emissive strips, flush or 2-5 mm proud of a Darker or VeryDark backing | about 0.5 m (175-650) x 60-70 mm (22-107); the industrial assembler flanks its port with two 982 x 113-133 strips; also light panels about 368 x 152 and round lamps | no strips | strips only on the merge block (8 strips, 652 x 104); other emissives are modelled lamps |
| Group status lamps (Emissive0-3) in rows of four | 126 x 99 each at 210 mm pitch (battery, jump drive); the jump drive also has rows of 95 x 74 at 157 mm, the bulky hydrogen tank 113 x 100 at 150, the industrial hydrogen tank 88 x 41 at 148; the medical room uses Emissive2 bars instead | one row of 112 x 96 at 260 mm pitch (battery bank) | the large battery has the same 126 x 99 rows at 210 mm; the small battery 78 x 61 at 130 mm |
| Show vents with Atlas3 #24 slatted vents, usually the whole piece, in sets of about four on a flat host, about 17 mm in from its edge | 278 x 125 mm (164-386 x 80-181), 4 per block (3-20); a quarter crop it to about half; Atlas3_Darker 54%, Atlas3_Colorable 40% | 171 x 80, 2 per block (3 models), usually cropped to about a fifth (one slat group) | no Atlas3: vents are geometry or the Doodads texture; the Decals #30 vent grille on 2 models (and 3 newer ones) |
| Vary vents with the other vent pieces | Atlas3 #39 vent pill 194 x 87 (8 models), Atlas1 #5 six-slot comb 283 x 81 (13 models) | Atlas1 #5 on 1 model | none |
| Fill a face or recess edge to edge (0-2 mm gap) with the Atlas3 #22 mesh grille | 328 x 263 mm (228-574 x 128-363), 4-5 per block, usually whole (a quarter a small crop); the host about as often flush or raised as recessed (recesses about 20-60 mm) | 138 x 50 (3 models) | none |
| Show perforation as rows of single Atlas3 #37 holes | one hole (one cell of the 5 x 5 grid), about 28-30 mm, about 60 per block | 14 mm, about 46 per block (7 models) | none |
| Use the other hole pieces where they fit | Atlas1 #9 hole field 130 x 63 (16 models, 10 per block); Atlas3 #2 speaker grille 78 mm across (13 models, 2 per block); Atlas4 #5 perforated band (6 models) | Atlas1 #9 77 x 30 (4 models) | none |
| Suggest access hatches with Atlas3 panel decals, about four per block, each on its own raised, recessed or flush plate | #31 hinge-notch panel 245 x 155 (17 models, 4 per block), #32 centre slot 233 x 124 (15), #33 two inset blocks 217 x 161 (14), #34 bands and screws 180 x 118, often cropped to about 70% (13), #30 square plate 304 x 272 (10), #25 tall inset 170 x 47 (14 models, 8 per block), #41 small window 162 x 82 (16); Atlas1 #3 louvre plate 423 x 200 (6) | about half size, 1-4 per block: #31 115 x 80, #32 157 x 101, #30 187 x 83, #41 85 x 38, #25 82 x 21 | no Atlas3: hatch plates are geometry or the Doodads texture |
| Imply fins and cooling with fluting decals | Atlas3 #23 fluted bar 334 x 65 (17 models, 13 per block); Atlas4 #6 raised-block band, tileable, 35-55 mm wide, as long as the face (80-760 mm), 9 models | #23 only as tiny 13-70 mm flutes | no Atlas3: fins and brackets are plain geometry or the Doodads texture |
| Imply clamps and brackets with Atlas3 clamp pieces | #7 clamp block 157 x 79 (9 models), #18 clamp bar 118 x 88 (13), #16 tab with hex bolt (21 models, 12 per block; size and placement in `references/keen-style/panel-lines-bolts.md`, "Bolts and rivets") | #16 (5 models, 8 per block), #18 74 x 38 (3), #7 102 x 47 (1) | none |
| Break up big plates with small round Atlas3 pieces, by the dozen (size, then per block / models) | #28 dish 60 mm (38 / 25), #14 dimple 42 mm (44 / 21), #10 ring on a raised boss 77 (41-159) mm (10 / 24), #17 cross cap 25 mm (23 / 14) | about half size (`references/keen-style.md`, "Grid scale"): #28 38 mm, #14 18, #10 45; each 3-36 per block, on 4-9 of 12 models | none: Decals #3 and #6 bolt heads (`references/keen-style/panel-lines-bolts.md`, "Bolts and rivets") and #22 small square plates instead, with #58 and #61 bevelled seams |
| Break up big plates with small Atlas3 slots and pills too | #26 pill 87 x 38 (28 / 21), #3 slot with knob 128 x 54 (21 / 20), #20 dark slot 140 x 28 (12 / 21), #15 slot pill 78 x 37 (31 / 15), #19 slot with edge 62 x 53 (20 / 20), #36 trapezoid bar 329 (199-498) x 41 (10 / 20) | #26 54 x 22, #3 78 x 27, #15 37 x 18, #36 166 x 21; #20 167 x 20, larger than on large grid | none |
| Keep each kit piece clear of its face edge | 10-20 mm | about 5 mm | |
| Fill a narrow face or slot edge to edge (1-2 mm gap) with the Atlas1 #2 lattice truss; the slot depth varies | 471 x 100 (19 models, 8 per block) | 565 x 73 (3 models) | none |

- **Place controls where the layout needs them**: they sit 0.3-3.9 m from the terminal dummy, and the survival kit
  and medical room have no terminal at all.
- **Where the Atlas3 reliefs go** on large grid: the #10 ring disc, #14 dimple, #16 hex-bolt tab and #3 slot with
  knob in corners; the #20 tall slot, #36 trapezoid bar and the Atlas1 #2 truss (mostly on Darker) along edges; the
  #24 slatted vent and #22 grille on Darker or paint about equally.
- **Hinges** show only as the Atlas3 #31 notch and the port shutter's knuckles. The one modelled clevis lug (hydrogen
  engine) is about 41 mm thick and 190 mm long.

### Modelled extras

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Where pipes are used, run straight round pipes about 0.1-0.15 m across, 3-5 per block | 110-135 mm (about 70-200), about 4 per block (11 models); Colorable about 100 mm (industrial hydrogen tank), Rubber hoses 190-200 (bulky hydrogen tank), Chrome 25-112; decal stand-in: Decals #23 pipe elbow 192 x 93 (6 models) | almost none (the round parts on the autocannon, flare launcher and railgun are barrels and launch tubes) | few and low-poly (8-10 sides): the refinery has about 18 pipes of about 100 mm, the ion thruster six 109 mm Chrome rods |
| Size tanks and drums at about 0.2 cell across and repeat them in identical pairs or rows | about 0.5 m (0.4-0.9 m), 420-540 mm common (10 models); identical pairs at 0.42-0.54 m (welder 417, railgun 454, reactor 458, hydrogen thruster 500 and 539); whole-block tank bodies about 2-3.1 m (bulky hydrogen tank 3.1 m) | 128-140 mm (about 0.27 cell); barrels and tubes in sets of 3-4 (rocket launcher 4 x 133 mm) | few: the refinery has three identical columns about 1.0 m across, the large reactor a round core about 3.8 m |
| Model fins only where heat is the point, at a pitch 1.2-3 times the fin thickness (thickness / pitch) | industrial assembler 9 fins 44 / 130 mm, 222 deep and 333 long; centred door 10 / 30; industrial hydrogen tank 22 / 26; rocket turret 22 / 48 | none | plain geometry |
| On blocks a crew member walks up to (survival kit, safe zone, turrets), add a bent round-tube grab handle in Chrome or Metal_Dull (span x standoff) | 20-26 mm tube (49 with a grip sleeve), span about 275 mm (205-323), standoff 73-132 mm: survival kit 205 x 107 in 20 mm Chrome, gatling and rocket turrets 275 x 73 in 26 mm Metal_Dull, safe zone 323 x 132 with the 49 mm sleeve; similar Chrome bends on the jump drive (331 x 93) and advanced refinery (368 x 65) | the same size: small survival kit 212 x 111 in 21 mm tube; a similar Chrome bend (218 x 115) on the small railgun | none |

- **Pipe fittings are rare**: collars about 1.34 times the pipe diameter and 0.6 diameters long on only 2 models; the
  industrial hydrogen tank holds its pipe with a T-bracket and ring clamp.
- **Count the 1.5 m ring behind each classic port as part of the port**: it is the conveyor tube behind it, one per
  port on the classic cargo, assembler, junction, gatling and reactor blocks, not a drum.

### Examples

- **Survival kit (N_L_SurvivalKitReskin)**: the stock port sits in a VeryDark surround about 1.73 m across, flush
  with its lip. The console holds a 670 x 417 screen in a dark bezel, set 78 mm back in a recess; below it
  ButtonsAtlas #2 keys (140 x 70) and #1 toggles (117 x 58) on light Colorable inserts in a dark console, jacks and
  sockets on the Darker parts, and a bent 20 mm Chrome handle (205 x 107) beside it. It has no terminal.
- **Industrial assembler (N_L_AssemblerIndustrial)**: a port with bars, flanked by two 982 x 113-133 Emissive
  strips; the terminal 36 mm from the port frame; 8 half-size 0.68 m upgrade frames without bars; and a bank of 9
  modelled fins, 44 mm thick, 222 deep and 333 long, at 130 mm pitch.
- **Small cargo container (N_S_CargoContainerReskinSmall)**: four large ports keep the 1.36 m frame and bars but are
  only about 107 mm deep, held with Metal_Dull clips; the small port is 340 mm (72 mm deep) with 200 mm bars; two
  full-size 254 x 150 terminals sit about 130 mm from the port frame on a VeryDark plate.
