# Keen's block style: measured sizes: Signs and markings

Part of `references/keen-style.md`, which lists the other parts.

## Signs and markings

Newer blocks carry a few small signs at real size; classic blocks have almost none. Sizes are the full piece,
width x height. Every sign and mark here is a vanilla decal piece: a bare `#n` is on `Atlas2`, `Decals #n` on
`Decals_Atlas_A_01` (material `Decals`), `Atlas1 #n` on `Atlas1`. Find a piece's UV box with
`python <skill>/scripts/find_decal.py <words>` (`references/atlas-regions.md`); place it by
`references/decals.md` (offset, layering, the contact sheet).

### Warning signs: text plates and pictogram triangles (high voltage, flame)

Text warning plates and pictogram triangle decals: how many, how big on each grid, where.

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Put signs on most large blocks and about a third of small ones | 21 of 28 models | 4 of 12 models | 1 of 20 (the assembler) |
| Size text warning plates at real size, the same on both grids | 100-145 mm wide (120, about 1/20 cell), 45-85 mm tall; about 110 wide on 1-2 cell blocks, 115-225 (about 150) on blocks of 2x2 cells and up (safe zone 226, bulky hydrogen tank 177, medical room 170) | 97-114 mm wide (109, about 1/5 cell) | |
| Size pictogram-only triangles | 55-80 mm (68) | about 40-60 mm | |
| Count signs per block (repeats round a ring count once) | 4-9 (5), 2-5 different pieces, on 2-4 faces; 2-4 on the busiest face (keep to about 3) | 2-6, 1-3 per face | |
| Inset each sign from the nearest panel edge, square to it, not centred on the panel | 10-40 mm (18), about 5 in 6 within 1 degree of square; a few blocks 80-115 mm (centred door, battery, flare launcher, advanced refinery) | 10-20 mm (15) | |
| Choose a panel whose short side is about 4 times the sign height | 2.6-4.9 times | | |
| Butt related signs and codes together (an option: 10-25% of signs) | 5-10 mm apart edge to edge (8) | 2-12 mm | |
| Keep side-face text upright to the block's Up axis | 91% of signs, 84% of codes; 1% of signs and 4% of codes upside down (hydrogen thruster nozzle ring, bulky hydrogen tank) | 2 of 3 models; the small flare launcher's turn sideways | same |
| Leave sign and code UVs unmirrored | 98% | | same |
| Turn top-face text to read from a block edge | any side | the nearest block edge (6 of 6 models) | |

### Own-hazard signs

Give each signed block one readable sign for its own hazard (19 of 21 signed large models, 2 of 4 small), then add
generic extras anywhere. The groups are loose: a fitting generic sign is enough.

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Power and powered utility blocks (battery, jump drive, refinery, turret control, medical room, survival kit, safe zone): an electrical sign | 7 of 7: HV triangle Decals #38 66 x 55 mm, DANGER HIGH VOLTAGE Decals #37 119 x 84, HIGH VOLTAGE Atlas2 #13 54 x 31, CAUTION BATTERY BOX #31 119 x 62; the battery and turret control only through the HV triangle | battery bank carries #13, #31 and the HV triangle; small sizes: #13 88 x 50, #31 117 x 61, HV triangle 48 x 41 | assembler: four HV triangles, 91 x 75 |
| Hydrogen blocks: WARNING HIGH PRESSURE #18 or the flame triangle #16 | 4 of 4: #18 121 x 72, #16 65 x 57 (the hydrogen engine adds #17); the flame also suits hot blocks: the heat vent, welding, flares | | |
| Doors, tools and landing gear: CAUTION MOVING PARTS #17 | 5 of 6 (door, welder, drill, landing gear, flare launcher; the railgun carries only #18), 112 x 79 | | |
| Gun turrets: AMMUNITION #52 | 2 of 3 (gatling, rocket; the medium calibre turret has only a cropped #15), 137 x 65 | | |
| Life support (survival kit, medical room, safe zone): COMPRESSED OXYGEN #30 | 3 of 3, 170 x 87 | small survival kit: #30 129 x 66, with #31 | |
| Add generic extras on any block | #18 on 10 models (7 not hydrogen), HV triangle on 9 (5 not power), #17 on 9 (jump drive, safe zone and medical room have no moving parts), DANGER STRONG MAGNETIC FIELD #15 95 x 53 on 5 (medium calibre turret, welder, heat vent, turret control; the hydrogen thruster maps a scrap of it as a colour swatch) | #18 is 65 x 39 on small grid (about half its large size); the small railgun carries only #18, the small flare launcher only a #15 DANGER header | |
| Make a short CAUTION or WARNING tag from the header band and the bottom border | 4 of 21 signed models, all with #17 (drill, flare launcher, safe zone, welder): about 120 x 33 mm on 1-cell panels (flare launcher 121 x 35, four tags; welder 112 x 32 and 121 x 35), 200-300 wide on big panels (drill 207 x 59, safe zone 301 x 86); the drill adds two 93 x 27 #18 WARNING tags | small flare launcher: two #15 DANGER headers alone, 110 x 21 mm, no border | none |

- **Short tag UVs**: map only the coloured header band, the top third of the piece (v 0.66-1.00 within #17; the top
  43% of #18), and butt a second thin quad with the sign's bottom border (v 0-0.05) right under it, centred, with no
  gap; leave out the middle text.
- **Crop a sign to its text**: the welder and medium calibre turret map #15 without its header and pictogram
  (u 0.36-1.00, v 0-0.66 within the piece).
- **Atlas2 has no paint variants**: its signs keep their printed colours on any host (the medical room's sit on
  Darker).

### Codes and lettering

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Set stencil codes and serials (Atlas2 #41-51) at this cap height | 20-35 mm (30); a few at 12 mm (drill, survival kit) | 16-28 mm (20) | none |
| Inset codes from the nearest panel edge (a little further than signs on large grid) | 20-50 mm (42) | about 10-15 mm (11) | |
| Use these codes (models using each, both grids) | serial #49 198 x 22 (13), MXS-2859-B #41 216 x 32 (10), OB40-E #43 97 x 25 (8), ACG #45 91 x 38 (8), M.G.W. #48 111 x 32 (4); TYPE A barcode label #22 227 x 72 (4) | #49 116 x 13, #45 53 x 22, #22 93 x 29 | |
| Set codes as single lines | 92 of 99 code groups, and 12 of 16 code models use single lines only; 3-line stacks only on the drill and welder, 2-line on the safe zone and gatling turret | always | |
| Crop a code lengthwise for a shorter string, keeping its full height | on 6 of 13 code models, to 25-58% of its length (about half) | no crops | |
| Use TextAtlas letters for short IDs, instructions and gauge labels, never the full block name | IDs 40-85 mm (WLD0, DRL0, TERMINAL1; MX100 59 mm), instructions 18-22 mm (EMERGENCY DOOR RELEASE), gauge labels 13 mm (advanced refinery) | | the block name in letters 71-83 mm tall, on 6 of 20 models |

- **Printed code size varies widely**: #41 runs 73-531 mm wide and #49 75-684; the drill uses #41 at both 35-39 mm and
  12 mm line height.
- **Classic name lettering**: centred left-right, about 0.4 m below the top of a 1-cell face, on 4-6 faces including
  top and bottom: all 6 on the conveyor junction and small cargo container; front, back, top and bottom on the
  assembler and large reactor; one face on the small reactor (20 mm letters). The refinery's run 126-160 mm.

### Stripes and pointer marks

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Mark door thresholds, handles, recesses and access panels with the grey and black stripe band Atlas1 #10, unstretched, full piece height | 27-140 mm across the stripes (79), stretch 0.83-1.15 (mostly 1.0): about 30 mm as trim beside a handle or recess lip, 50-65 on small panels, 90-140 on thresholds and panel fills; on 8 models, half of them in Atlas1Colorable to take the paint | none | none |
| Point white triangles (Atlas2 #7) in facing pairs at a centre line, a face centre or a small part | 10 models, 7 with facing pairs; base 48 mm (17-114), about 50 x 30 typical | small survival kit: two single triangles, 46 x 30 mm | none |
| Across a face: centre the pair on the block's mirror line or face centre | 0.9-4.3 m apart, base about 55-80 mm (welder and beacon 54, safe zone 78), 110-115 on 3-cell blocks (bulk cargo, bulky hydrogen tank); or four at the corners or round a ring, pointing at its centre | | |
| Round a latch or piston fork | 0.1-0.3 m apart, about 30 x 20 mm (27-38) | | |
| Point white chevrons one way, singly or in a row, never in facing pairs; about 3/4 as deep as wide | solid #84 on 7 models, 53 mm across (22-93) x 39 deep; outline #83 on 5, 77 mm (45-85) x 57 | | none |
| Size the red down-triangle Atlas2 #33 | 39 x 33 mm (25-99), on 6 models | 19 x 16 (small survival kit) | |
| Size the octagon X frame Atlas1 #7, often as a mirrored left-right pair | 135 mm square (96-198), on 6 models, pairs on 4 | a 74 mm pair (small railgun) | |
| Size the three-dot cluster Atlas2 #20 | 53 x 51 mm (33-147), on 5 models | 46 mm (small gatling turret) | |
| Size the orange X square Atlas2 #24 | 48 mm (23-77), on 4 models | | |
| Scale marks up on 3-cell blocks | 2-3 times (bulk cargo: #33 99 mm, #20 147 mm) | | |

- **Yellow and black stripes** (Atlas2 #66) are a one-off, on the jump drive only.
- **Stripe widths by block**: door handle 27 mm and threshold 91, beacon-base recess 31, turret control 53, medical
  room 64, welder 42 and 94, advanced refinery 53-121, jump drive 55 and 132, drill panel fill 136.
- **Triangle layouts**: welder 0.94-0.99 m apart (its top pair 28 mm), safe zone 1.11, beacon 1.78 (four triangles
  0.89 m out, pointing at the bottom-face centre from four sides), centred door 2.90 (four on the diagonals,
  1.67 m across x 2.37 m up, pointing at the door centre; base only 23 mm), bulk cargo 4.28; landing gear latches
  0.11-0.16 m, drill piston forks 0.29 m. The bulky hydrogen tank points 16 of its 18 triangles out at the face
  corners instead.
- **Partner UV**: mirror or turn the partner's UV (mirrored on 4 of 7 pair models, turned on 3); #7 carries no text,
  so a mirrored UV is fine here.
- **Chevron layouts**: a lone chevron on a centre line points at the tool head (drill and welder tops); the drill's
  two bottom chevrons point away from it. The centred door jambs carry rows of 3 at a 54 mm pitch, the two rows on
  each jamb pointing away from each other. The outline #83 shrinks to 45 mm on the centred door and landing gear.

### Examples

- **Survival kit (N_L_SurvivalKitReskin) battery-box lid**: two signs 86 and 60 mm wide on one centre line, 9 mm
  apart; a two-line code block in 12 mm caps under the left sign, ending near its right edge; the group inset evenly,
  38 mm from the lid's right flat edge and 39 mm from its top.
- **Centred door (N_L_CentredDoor) emergency release**: TextAtlas EMERGENCY in 22 mm caps over DOOR RELEASE in 18 mm,
  both lines 183 mm wide and centred over the 200 mm handle recess on the panel above; a 28 mm Atlas1 #10 stripe sits
  8 mm above the recess (43 mm below the lettering, across the panel seam) and a matching stripe runs under it.
- **Drill (N_L_DrillReskin) top**: two pairs of 28 x 18 mm white triangles 294 mm apart point in at each piston fork;
  a 77 mm outline chevron #83 on the centre line points at the drill head; a 207 x 59 mm CAUTION tag (#17 header plus
  border); #41 cropped to S-2859-B on a 12 mm line, with the boxed 9 (#42) beside it in the same quad; 35 x 30 mm
  red triangles #33 on the metal plates at the drill-head end point outward.
- **Medical room (N_L_MedicalRoomReskin) oxygen box**: its own-hazard COMPRESSED OXYGEN #30 (171 x 90 mm) 12 mm from
  a generic WARNING HIGH PRESSURE #18 (124 x 76), bottoms within 3 mm of level, the pair roughly centred on the
  Darker box.
- **Welder (N_L_WelderReskin) underside**: two 54 x 35 mm white triangles 938 mm apart on the ledge below the vent
  strip, outboard of the two yellow lights, point in at the centre line; each side panel above carries an Atlas1 #10
  stripe fill, mirrored left and right, about 467 x 94 mm of stripes on a 500 mm wide quad.
