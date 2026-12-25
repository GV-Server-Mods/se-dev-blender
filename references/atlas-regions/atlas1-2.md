# Decal atlas region maps: Atlas1 and Atlas2

Part of `references/atlas-regions.md`, which lists the other parts.

## Atlas1

Full size 2048 x 2048 px, 12 pieces. The schematic panel (11) is one decal: its plates, rings, bars, discs and cable run are not separate pieces. The X inside the octagon frame (8) also works on its own. Repeating patterns (five dimples, six slots, 25 holes) are one decal each.

| id | u0 | v0 | u1 | v1 | px | piece | tags |
|---|---|---|---|---|---|---|---|
| 1 | 0.0002 | 0.7371 | 0.3918 | 0.9998 | 802x538 | big dark plate with four tall see-through slots; L-shaped, the six-slot comb (5) sits in its notch (outline below) | slot panel rect flat hull machine paint seethrough outline |
| 2 | 0.4003 | 0.6113 | 0.4766 | 0.9976 | 156x791 | truss column: tall frame with a cross-braced lattice in four cells, see-through | frame truss strip hull machine paint seethrough |
| 3 | 0.6807 | 0.8076 | 0.9956 | 0.9829 | 645x359 | louvre: horizontal slats in a rounded frame (the slats are in the normal map; the colour map is plain) | vent grille rect hull machine paint |
| 4 | 0.5205 | 0.8208 | 0.6704 | 0.9702 | 307x306 | five round dimples in a dice-five layout | pattern round recessed hull machine paint |
| 5 | 0.2993 | 0.6162 | 0.3877 | 0.8354 | 181x449 | comb of six tall see-through slots in a dark frame | vent slot rect recessed hull machine paint seethrough |
| 6 | 0.4888 | 0.6162 | 0.7134 | 0.7886 | 460x353 | louvred plate: horizontal slats crossed by a raised A-frame of two diagonal struts | vent panel truss rect hull machine paint |
| 7 | 0.7549 | 0.5044 | 0.9976 | 0.7471 | 497x497 | octagonal frame round an X of recessed pill grooves (one long, two short; hazard-style) | frame marking polygon recessed hull machine paint |
| 8 | 0.7939 | 0.543 | 0.9585 | 0.708 | 337x338 | the X from the octagon frame on its own: one long and two short recessed pill grooves [inside] | marking pill recessed hull machine paint inside |
| 9 | 0.001 | 0.6299 | 0.2773 | 0.7109 | 566x166 | perforation field: 25 black rimmed round holes in staggered rows | vent grille pattern round strip recessed hull machine paint |
| 10 | 0 | 0.519 | 0.7085 | 0.5996 | 1451x165 | hazard stripes: grey diagonal bands with see-through gaps (the `Atlas1` colour map is neutral grey; for yellow use Atlas2 66) | marking strip flat hull trim seethrough |
| 11 | 0.0151 | 0.1211 | 0.9741 | 0.501 | 1964x778 | schematic panel (one decal: side plates, four rings, bars, two discs, cable run) | panel pipe rect machine console paint |
| 12 | 0 | 0.0234 | 1 | 0.0562 | 2048x67 | thin raised rib: dark, soft-edged half-round ridge, full width | seam pipe strip raised trim tileable |

Outlines (UV points in order; the piece's polygon uses the same points as positions and UVs):

- 1 big dark plate with four tall see-through slots; L-shaped, the six-slot comb (5) sits in its notch: (0.0002, 0.7371), (0.281, 0.7371), (0.2815, 0.844), (0.3918, 0.844), (0.3918, 0.9998), (0.0002, 0.9998)

## Atlas2

Full size 2048 x 2048 px, 89 pieces. `inside` rows are pieces within a larger sign.

Warfare III (1.211) re-exported all four Atlas2 textures on 2026-11-16 with the layout unchanged [HARD, pixel diff
against SEUT's TIFs; not checked in game]: the cargo label block ("MXS-2859-B / NET / TARE", pixels 24,1222 to
311,1590) moved 1-2 px at its edges, and the rest changed only by re-compression. The boxes below were measured on
SEUT's older TIFs and fit the game's textures too, apart from those 1-2 px. SEUT's TIFs stay at the old version
until "Update Textures from Game Files" is run again; after that, re-run `references/atlas-regions.md`, "Regenerating" on this sheet to pick up the
moved pixels.

| id | u0 | v0 | u1 | v1 | px | piece | tags |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 0.8721 | 0.127 | 0.9971 | 260x256 | medical icon: white heart with a pulse line on a worn dark red rounded tile | marking square flat console cargo |
| 2 | 0.1289 | 0.8789 | 0.2461 | 0.9961 | 240x240 | disc icon: left arrow, grey on a black disc with a grey ring | marking round flat console |
| 3 | 0.2539 | 0.8789 | 0.3711 | 0.9961 | 240x240 | disc icon: shopping cart with a down arrow | marking round flat console |
| 4 | 0.3789 | 0.8789 | 0.4961 | 0.9961 | 240x240 | disc icon: skip back | marking round flat console |
| 5 | 0.5039 | 0.8789 | 0.6211 | 0.9961 | 240x240 | disc icon: play/pause | marking round flat console |
| 6 | 0.6245 | 0.875 | 0.8516 | 1 | 465x256 | WARNING TIP OVER HAZARD sign (orange header, no-pushing pictogram, small print) | sign rect flat hull machine cargo |
| 7 | 0.8794 | 0.897 | 0.9312 | 0.9766 | 106x163 | white left-pointing triangle (arrow mark) | marking triangle flat hull machine console |
| 8 | 0.9536 | 0.8306 | 0.9927 | 0.9878 | 80x322 | word RIGHT, black, vertical (letters rotated 90 degrees) | text strip flat hull console |
| 9 | 0.0244 | 0.8149 | 0.0981 | 0.855 | 151x82 | words "medical kit", red, two lines | text rect flat console cargo |
| 10 | 0.1226 | 0.8267 | 0.2324 | 0.8643 | 225x77 | word LEFT, black | text rect flat hull console |
| 11 | 0.2441 | 0.8271 | 0.4107 | 0.8657 | 341x79 | word DOWN, black | text rect flat hull console |
| 12 | 0.4233 | 0.8257 | 0.4897 | 0.8643 | 136x79 | word UP, black | text rect flat hull console |
| 13 | 0.5 | 0.8174 | 0.5957 | 0.8721 | 196x112 | HIGH VOLTAGE label, black on a white plate | sign rect flat hull machine |
| 14 | 0.6074 | 0.8179 | 0.8604 | 0.8677 | 518x102 | Engine / Remote Operated System label, white on black | sign strip flat machine console |
| 15 | 0 | 0.687 | 0.2251 | 0.813 | 461x258 | DANGER STRONG MAGNETIC FIELD sign (red header, magnet pictogram, small print) | sign rect flat hull machine |
| 16 | 0.2495 | 0.6904 | 0.3887 | 0.813 | 285x251 | flame hazard triangle, yellow | sign triangle flat hull machine cargo |
| 17 | 0.4131 | 0.6899 | 0.5869 | 0.813 | 356x252 | CAUTION MOVING PARTS sign, black on yellow | sign rect flat machine |
| 18 | 0.5991 | 0.6899 | 0.8071 | 0.813 | 426x252 | WARNING HIGH PRESSURE sign, black on yellow | sign rect flat machine cargo |
| 19 | 0.8218 | 0.6811 | 0.9888 | 0.8487 | 343x345 | explosive hazard diamond, orange, division 1 (diamond outline) (outline below) | sign polygon flat machine cargo outline |
| 20 | 0.8134 | 0.6854 | 0.8692 | 0.7384 | 116x110 | three white dots, triangle cluster (box cut along the diamond edge) (outline below) | marking round flat hull console outline |
| 21 | 0.9395 | 0.6787 | 0.9937 | 0.7227 | 111x90 | red ring between two arcs, like (( O )) (box cut along the diamond edge) (outline below) | marking ring flat console outline |
| 22 | 0 | 0.5571 | 0.3657 | 0.6733 | 749x238 | TYPE A label: barcode and corner brackets, black on white | sign rect flat cargo |
| 23 | 0.3872 | 0.6099 | 0.5928 | 0.6855 | 421x155 | RESTRICTED AREA sign, white on red | sign rect flat hull |
| 24 | 0.6099 | 0.6191 | 0.6724 | 0.6816 | 128x128 | irritant hazard: black X on an orange square in a black frame | sign square flat machine cargo |
| 25 | 0.688 | 0.6216 | 0.748 | 0.6816 | 123x123 | battery icon on a red rounded tile | marking square flat machine console |
| 26 | 0.8628 | 0.6079 | 0.9263 | 0.6719 | 130x131 | white square outline with a chamfered corner and a small solid triangle in the opposite corner | frame marking square flat hull console |
| 27 | 0.9365 | 0.6084 | 0.9927 | 0.6699 | 115x126 | white tile crossed by three diagonal see-through stripes (corner mark) | marking square flat hull seethrough |
| 28 | 0.3857 | 0.5595 | 0.5473 | 0.5958 | 331x74 | word SIGNAL on a white plate | sign strip flat console |
| 29 | 0.8555 | 0.5215 | 1 | 0.6021 | 296x165 | ENERGY SOURCE sign, black on yellow with a lightning bolt | sign rect flat machine |
| 30 | 0.0078 | 0.4146 | 0.2681 | 0.5469 | 533x271 | COMPRESSED OXYGEN label, green and white, small print | sign rect flat cargo |
| 31 | 0.2832 | 0.4224 | 0.5044 | 0.5376 | 453x236 | CAUTION BATTERY BOX label, red on white with a striped border | sign rect flat machine cargo |
| 32 | 0.5234 | 0.5078 | 0.5396 | 0.5415 | 33x69 | small red rectangle, tall | marking rect flat console |
| 33 | 0.5576 | 0.5088 | 0.5947 | 0.5405 | 76x65 | small red down-pointing triangle | marking triangle flat hull console |
| 34 | 0.5264 | 0.4355 | 0.5894 | 0.4985 | 129x129 | red prohibition circle (crossed-out ring) | sign ring flat hull |
| 35 | 0.5947 | 0.4707 | 0.7266 | 0.4858 | 270x31 | word WARNING, red outline letters | text strip flat hull |
| 36 | 0.5952 | 0.4561 | 0.689 | 0.4639 | 192x16 | words DO NOT OPEN, red | text strip flat hull |
| 37 | 0.5947 | 0.4443 | 0.8047 | 0.4517 | 430x15 | words AUTHORIZED PERSONNEL ONLY, red | text strip flat hull |
| 38 | 0.8237 | 0.4492 | 0.8701 | 0.5132 | 95x131 | white X with a small triangle above and below (no frame) | marking polygon flat hull console |
| 39 | 0.873 | 0.4399 | 0.9517 | 0.5088 | 161x141 | white triangle outline, broken at the lower left | marking triangle flat hull console |
| 40 | 0.9517 | 0.4404 | 0.9917 | 0.5112 | 82x145 | white left-pointing chevron beside a short split bar | marking polygon flat hull console |
| 41 | 0.0126 | 0.3857 | 0.1285 | 0.4034 | 237x36 | stencil code MXS-2859-B | text strip flat hull cargo |
| 42 | 0.1353 | 0.3809 | 0.1533 | 0.4082 | 37x56 | digit 9 in a box outline | text square flat cargo |
| 43 | 0.061 | 0.3643 | 0.1284 | 0.3818 | 138x36 | stencil code OB40-E | text strip flat cargo |
| 44 | 0.0117 | 0.3394 | 0.0327 | 0.3569 | 43x36 | number 52 | text rect flat cargo |
| 45 | 0.0391 | 0.3394 | 0.0811 | 0.3569 | 86x36 | stencil code .ACG | text rect flat cargo |
| 46 | 0.0132 | 0.3086 | 0.0488 | 0.3257 | 73x35 | word NET | text rect flat cargo |
| 47 | 0.0137 | 0.2852 | 0.0601 | 0.3027 | 95x36 | word TARE | text rect flat cargo |
| 48 | 0.0137 | 0.2637 | 0.0737 | 0.2812 | 123x36 | stencil M.G.W. | text rect flat cargo |
| 49 | 0.0132 | 0.2373 | 0.123 | 0.2495 | 225x25 | serial D0124D0000E4 | text strip flat cargo |
| 50 | 0.1274 | 0.2373 | 0.1533 | 0.2495 | 53x25 | number 210 | text rect flat cargo |
| 51 | 0.0127 | 0.2236 | 0.1123 | 0.2344 | 204x22 | words MADE IN SPACE | text strip flat cargo |
| 52 | 0.1646 | 0.2881 | 0.4058 | 0.4028 | 494x235 | AMMUNITION label (heavy calibre rounds, tare mass, warfare) | sign rect flat cargo |
| 53 | 0.4189 | 0.2866 | 0.4551 | 0.4121 | 74x257 | bullet / shell icon, white | marking pill flat cargo |
| 54 | 0.4648 | 0.354 | 0.5342 | 0.4141 | 142x123 | red warning triangle outline with ! | sign triangle flat hull machine |
| 55 | 0.5391 | 0.2515 | 0.7153 | 0.4282 | 361x362 | RADIOACTIVE II diamond, transport class 7 | sign polygon flat machine cargo |
| 56 | 0.7236 | 0.3584 | 0.7959 | 0.4287 | 148x144 | food icon: knife and fork, grey tile | marking square flat console cargo |
| 57 | 0.7236 | 0.2881 | 0.7959 | 0.3584 | 148x144 | food icon: heat waves, cyan tile | marking square flat console cargo |
| 58 | 0.7236 | 0.2173 | 0.7959 | 0.2881 | 148x145 | food icon: wheat, orange tile | marking square flat console cargo |
| 59 | 0.7236 | 0.147 | 0.7959 | 0.2173 | 148x144 | food icon: mushroom, brown tile | marking square flat console cargo |
| 60 | 0.8008 | 0.1553 | 0.9951 | 0.4287 | 398x560 | DEHYDRATED MEAL PACK nutrition label (leaf icon, QR code) | sign rect flat cargo |
| 61 | 0.1655 | 0.21 | 0.2383 | 0.2808 | 149x145 | icon: spider, purple tile | marking square flat console cargo |
| 62 | 0.2383 | 0.21 | 0.3096 | 0.2808 | 146x145 | icon: steak, red tile | marking square flat console cargo |
| 63 | 0.0059 | 0.1138 | 0.3052 | 0.2036 | 613x184 | SEEDS label with apple icon | sign strip flat cargo |
| 64 | 0.8101 | 0.1211 | 1 | 0.1528 | 389x65 | word SPORES, black on a white plate | sign strip flat cargo |
| 65 | 0 | 0.0552 | 0.25 | 0.105 | 512x102 | orange diagonal stripes with see-through gaps | marking strip flat hull trim seethrough |
| 66 | 0 | 0 | 0.25 | 0.0498 | 512x102 | yellow and black hazard stripes: five pairs at 45 degrees, one per 102 px (the piece's height) | marking strip flat hull trim tileable |
| 67 | 0.25 | 0 | 0.5 | 0.0498 | 512x102 | white diagonal stripes with see-through gaps | marking strip flat hull trim tileable seethrough |
| 68 | 0.5 | 0 | 0.75 | 0.0498 | 512x102 | red and white diagonal stripes | marking strip flat hull trim tileable |
| 69 | 0.75 | 0 | 1 | 0.0498 | 512x102 | black diagonal stripes at 45 degrees with see-through gaps, one pair per 102 px (the piece's height); end it with a slanted cut through a gap, as a square cut leaves clipped stripe tips | marking strip flat hull trim tileable seethrough |
| 70 | 0.9082 | 0.2422 | 0.9766 | 0.3105 | 140x140 | leaf icon, green tile (inside MEAL PACK) | marking square flat cargo inside |
| 71 | 0.9082 | 0.1699 | 0.9766 | 0.2383 | 140x140 | QR code (inside MEAL PACK) | marking square flat cargo inside |
| 72 | 0.0273 | 0.127 | 0.0898 | 0.1895 | 128x128 | apple icon, green tile (inside SEEDS) | marking square flat cargo inside |
| 73 | 0.0449 | 0.5801 | 0.2056 | 0.6143 | 329x70 | barcode (inside TYPE A) | marking strip flat cargo inside |
| 74 | 0.627 | 0.8784 | 0.7031 | 0.9551 | 156x157 | no-pushing pictogram: person pushing a tipping crate in a red crossed circle (inside TIP OVER sign) | sign round flat cargo inside |
| 75 | 0.0049 | 0.6929 | 0.0767 | 0.7646 | 147x147 | magnet pictogram (inside DANGER magnetic sign) | marking square flat machine inside |
| 76 | 0.103 | 0.3076 | 0.1519 | 0.3262 | 100x38 | weights: 30.480 KGS / 67.200 LBS | text rect flat cargo |
| 77 | 0.1079 | 0.2852 | 0.1519 | 0.3027 | 90x36 | weights: 2.180 KGS / 4.810 LBS | text rect flat cargo |
| 78 | 0.1015 | 0.2631 | 0.1509 | 0.2813 | 101x37 | weights: 20.800 KGS / 64.100 LBS | text rect flat cargo |
| 79 | 0.5991 | 0.5684 | 0.6387 | 0.6069 | 81x79 | target icon quarter, top left: solid quarter disc | marking round flat console |
| 80 | 0.6431 | 0.5635 | 0.6826 | 0.6035 | 81x82 | target icon quarter, top right: two quarter arcs | marking ring flat console |
| 81 | 0.6045 | 0.5254 | 0.6431 | 0.5645 | 79x80 | target icon quarter, bottom left: thick quarter ring | marking ring flat console |
| 82 | 0.6475 | 0.5239 | 0.6831 | 0.5591 | 73x72 | target icon quarter, bottom right: thin quarter ring | marking ring flat console |
| 83 | 0.7577 | 0.6078 | 0.8115 | 0.6764 | 111x142 | chevron, left: black, white-outlined, pointing right (one of a double chevron; outline, boxes overlap) (outline below) | marking polygon flat hull outline |
| 84 | 0.7924 | 0.608 | 0.8449 | 0.6761 | 109x140 | chevron, right: white, pointing right (one of a double chevron; outline, boxes overlap) (outline below) | marking polygon flat hull outline |
| 85 | 0.7021 | 0.5302 | 0.7642 | 0.5923 | 127x127 | square frame with a solid triangle, upper-left half, cut along the diagonal (outline below) | marking triangle flat hull outline |
| 86 | 0.7021 | 0.5302 | 0.7642 | 0.5923 | 127x127 | the same square frame, lower-right half (only its bottom and right edges), cut along the diagonal (outline below) | marking triangle flat hull outline |
| 87 | 0.7753 | 0.5224 | 0.8492 | 0.5967 | 151x152 | striped badge, upper-right half, cut along the diagonal (outline below) | marking triangle flat hull outline |
| 88 | 0.7753 | 0.5224 | 0.8492 | 0.5967 | 151x152 | striped badge, lower-left half, cut along the diagonal (outline below) | marking triangle flat hull outline |
| 89 | 0.5508 | 0.5595 | 0.5865 | 0.5958 | 73x74 | radio-wave icon, orange square (right end of the SIGNAL label) | marking square flat console |

Outlines (UV points in order; the piece's quad or polygon uses the same points as positions and UVs):

- 19 explosive hazard diamond, orange, division 1 (diamond outline): (0.9048, 0.8487), (0.8218, 0.7642), (0.9048, 0.6811), (0.9888, 0.7642)
- 20 three white dots, triangle cluster (box cut along the diamond edge): (0.8134, 0.6854), (0.8692, 0.6854), (0.8692, 0.7123), (0.8431, 0.7384), (0.8134, 0.7384)
- 21 red ring between two arcs, like (( O )) (box cut along the diamond edge): (0.9395, 0.6787), (0.9937, 0.6787), (0.9937, 0.7227), (0.9539, 0.7227), (0.9395, 0.7083)
- 83 chevron, left: black, white-outlined, pointing right (one of a double chevron; outline, boxes overlap): (0.7577, 0.6078), (0.7845, 0.6078), (0.8115, 0.6414), (0.7846, 0.6759), (0.7577, 0.6764), (0.7847, 0.6423)
- 84 chevron, right: white, pointing right (one of a double chevron; outline, boxes overlap): (0.7924, 0.608), (0.8181, 0.608), (0.8449, 0.6418), (0.8181, 0.6761), (0.7924, 0.6761), (0.8192, 0.6423)
- 85 square frame with a solid triangle, upper-left half, cut along the diagonal: (0.7021, 0.5923), (0.7642, 0.5923), (0.7642, 0.5874), (0.707, 0.5303), (0.7021, 0.5303)
- 86 the same square frame, lower-right half (only its bottom and right edges), cut along the diagonal: (0.7642, 0.5874), (0.7642, 0.5303), (0.707, 0.5303)
- 87 striped badge, upper-right half, cut along the diagonal: (0.7786, 0.5967), (0.8491, 0.5967), (0.8491, 0.5261)
- 88 striped badge, lower-left half, cut along the diagonal: (0.7754, 0.5967), (0.7786, 0.5967), (0.8491, 0.5261), (0.8491, 0.5225), (0.7754, 0.5225)
