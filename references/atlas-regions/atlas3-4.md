# Decal atlas region maps: Atlas3 and Atlas4

Part of `references/atlas-regions.md`, which lists the other parts.

## Atlas3

Full size 2048 x 2048 px, 46 pieces. The 6 x 10 dimple grid (46) is one decal.
The sheet has no door handle: 27 is a recessed hinge, and the clamp bar (18) only comes near [owner].

The X panel is four independent decals (42-45), not one [owner; HARD, normal map read and seen in game]:
the top (42) and right (44) triangles are recessed (debossed) and the left (43) and bottom (45) are raised
(embossed), each pair at two different depths (deeper: 42 and 43) [SOFT, depth from edge steepness]. A whole
square placed on a flat face looks lopsided. For a symmetric X, pick one triangle and build the X from four
triangle faces that all use its outline as UVs, with the world triangles rotated 90 degrees apart (tangent
space follows the UVs, so each rotated copy keeps correct lighting) [SOFT, UV recipe not yet seen in game].
The four triangles together span 477 px of opaque art, so a 1.6 m X is about 0.0034 m per px.

**One triangle, or a row of them** [HARD, outlines measured; owner: a box cut looked "incorrectly cut", a spaced row
should stand "shoulder to shoulder"]: cut each by its outline, since its UV box also shows slivers of the neighbours.
Turn it by rotating, never by mirroring: a mirrored face points inward and vanishes in game. The sides lean 45
degrees, so point up and point down in turn stand side to side at a step of 0.565 of the base (43, 44) or 0.62 (42,
45), plus 1.41 times the gap between them, and the row's ends run parallel to a plate's 45 degree cut corner.

Size the finished decal to the open area of its face with margin; the test crate's 1.8 m square looked
oversized against a 2.4 m face with corner brackets.

| id | u0 | v0 | u1 | v1 | px | piece | tags |
|---|---|---|---|---|---|---|---|
| 1 | 0.3823 | 0.8154 | 0.4941 | 0.9966 | 229x371 | rectangular plate with a tall black window | slot panel rect recessed hull machine paint |
| 2 | 0.7529 | 0.8164 | 0.9331 | 0.9966 | 369x369 | speaker grille: round plate with four rings of curved black slots round a centre boss | vent grille round raised machine console paint |
| 3 | 0.9404 | 0.8179 | 0.998 | 0.9976 | 118x368 | slide latch: tall narrow plate, a recessed slot above a small ringed knob | slot clamp rect recessed machine paint |
| 4 | 0.0088 | 0.8218 | 0.1772 | 0.9902 | 345x345 | hub cap: wide domed disc with a ringed hub and a black centre hole | hub round machine paint |
| 5 | 0.1929 | 0.8188 | 0.3071 | 0.9922 | 234x355 | plate cut across by a black notched slot, a small ring screw on its upper part | slot panel rect recessed machine paint |
| 6 | 0.3257 | 0.8174 | 0.3623 | 0.9946 | 75x363 | slim black slot, its right side chamfered (trapezoid) | slot strip trapezoid recessed hull machine paint |
| 7 | 0.5029 | 0.8193 | 0.6211 | 0.9927 | 242x355 | clamp block: a square block between two rounded bars, in a tray | clamp rect recessed machine paint |
| 8 | 0.6504 | 0.8179 | 0.731 | 0.9946 | 165x362 | trapezoid wedge: tall plate, its right side chamfered | panel trapezoid hull machine paint |
| 9 | 0.1782 | 0.688 | 0.248 | 0.8105 | 143x251 | plain rectangular pocket, bottom corners chamfered | panel rect recessed hull machine paint |
| 10 | 0.3774 | 0.6899 | 0.4976 | 0.8105 | 246x247 | ring disc on a boss: concentric rings round a ringed hub with a keyed bore | hub round ring recessed machine paint |
| 11 | 0.5078 | 0.6904 | 0.5552 | 0.8096 | 97x244 | pill strip: one round dome over two ringed black holes | socket light pill recessed machine console paint |
| 12 | 0.5703 | 0.6904 | 0.6177 | 0.8096 | 97x244 | plain pill pocket | panel pill recessed hull machine paint |
| 13 | 0.7554 | 0.6909 | 0.9326 | 0.8091 | 363x242 | plate with six round dimples (2 x 3) | panel pattern rect hull machine paint |
| 14 | 0.9399 | 0.752 | 0.999 | 0.8105 | 121x120 | round sunken head: a dome in a recessed ring (not a dimple) | fastener round hull machine paint |
| 15 | 0.0049 | 0.6929 | 0.0586 | 0.8071 | 110x234 | black pill slot | slot pill recessed hull machine paint |
| 16 | 0.0864 | 0.6924 | 0.1631 | 0.8076 | 157x236 | tab with a hex socket bolt: round top, flared base | fastener clamp rect recessed machine paint |
| 17 | 0.2554 | 0.6929 | 0.3706 | 0.8076 | 236x235 | cross-head screw cap: a cross in a black ring groove | fastener round recessed machine paint fixed |
| 18 | 0.6235 | 0.6982 | 0.7515 | 0.7979 | 262x204 | clamp bar: two horizontal round bars in a rounded tray | clamp pipe rect machine paint |
| 19 | 0.9463 | 0.689 | 0.999 | 0.749 | 108x123 | small plate with a black slot down its right edge, curved top | slot panel rect machine paint |
| 20 | 0.0049 | 0.4429 | 0.0586 | 0.6826 | 110x491 | tall black pill slot | slot pill strip recessed hull machine paint |
| 21 | 0.3164 | 0.4404 | 0.373 | 0.6846 | 116x500 | tall plain channel with rounded ends | panel pill strip recessed hull machine paint |
| 22 | 0.3804 | 0.4429 | 0.6196 | 0.6821 | 490x490 | square vent cover: chamfered corners, a two-part mesh grille in the middle, small edge slots and bars | vent grille hatch square recessed hull machine paint |
| 23 | 0.6289 | 0.4419 | 0.6831 | 0.6831 | 111x494 | fluted bar: tall dark channel with two vertical ribs | vent strip recessed machine paint fixed |
| 24 | 0.6924 | 0.4424 | 0.8076 | 0.6826 | 236x492 | slatted vent: two banks of vertical black slots in a rounded frame | vent rect recessed hull machine paint |
| 25 | 0.8184 | 0.4424 | 0.8696 | 0.6831 | 105x493 | tall pill bar with a square recess in the middle | panel pill strip recessed machine paint |
| 26 | 0.8823 | 0.5645 | 0.9307 | 0.6851 | 99x247 | plain pill pocket, short | panel pill recessed hull machine paint |
| 27 | 0.9443 | 0.5679 | 0.9951 | 0.6826 | 104x235 | recessed hinge: a pill pocket with a round bar across its middle | hinge pin pill recessed machine paint |
| 28 | 0.8813 | 0.3818 | 0.9937 | 0.4937 | 230x229 | shallow round dish | hub round recessed hull machine paint |
| 29 | 0.0024 | 0.2524 | 0.1851 | 0.4355 | 374x375 | corner bracket: triangular frame with two diagonal black slots | slot frame triangle recessed hull machine paint |
| 30 | 0.1919 | 0.2544 | 0.3706 | 0.4336 | 366x367 | square hatch: rounded square frame round an inner panel with two short handle slots and side tabs | hatch square raised hull machine paint |
| 31 | 0.3799 | 0.2559 | 0.4951 | 0.4312 | 236x359 | hinged lid: hinge barrel along the top, a seam across the lower third with a short handle slot, two screws | hatch hinge rect recessed hull machine paint |
| 32 | 0.5049 | 0.2534 | 0.6201 | 0.4331 | 236x368 | plate with four corner screws and a tall recessed slot in the middle | fastener slot panel rect recessed machine paint |
| 33 | 0.6245 | 0.2544 | 0.7505 | 0.4331 | 258x366 | access panel: two stacked inset rectangles, a ringed round screw, a small edge tab, corner rivets | panel hatch rect recessed machine paint |
| 34 | 0.7637 | 0.2554 | 0.8613 | 0.4321 | 200x362 | tall plate with a groove across the middle and four corner screws | fastener panel rect recessed hull machine paint |
| 35 | 0.8867 | 0.2617 | 0.9883 | 0.3633 | 208x208 | square stepped recess (two steps) | panel square recessed hull machine paint |
| 36 | 0.0088 | 0.189 | 0.4912 | 0.2485 | 988x122 | long bar with chamfered ends (trapezoid) | panel strip trapezoid recessed machine trim paint |
| 37 | 0.5039 | 0.1289 | 0.6211 | 0.2461 | 240x240 | perforated plate: 5 x 5 black round holes in a rounded square frame | vent grille pattern square recessed hull machine paint |
| 38 | 0.6274 | 0.1274 | 0.8726 | 0.2476 | 502x246 | wide rounded frame round a black rectangular opening | slot frame rect recessed hull machine paint |
| 39 | 0.8848 | 0.0073 | 0.9902 | 0.2432 | 216x483 | tall pill rim round a black slot holding three twisted strands (Keen uses it as a vent) | vent slot pipe pill recessed machine paint |
| 40 | 0.0078 | 0.0088 | 0.1172 | 0.1777 | 224x346 | plate with a round mounting hole notched into its top and bottom edges | panel clamp rect machine paint |
| 41 | 0.1445 | 0.0068 | 0.2222 | 0.1797 | 159x354 | small tall window: black slot in a rounded frame | slot frame rect recessed machine paint |
| 42 | 0.0858 | 0.5711 | 0.2887 | 0.6828 | 417x230 | X-panel triangle, top (debossed, deeper; outline) (outline below) | panel triangle recessed hull machine paint outline |
| 43 | 0.0703 | 0.4599 | 0.1782 | 0.6651 | 222x422 | X-panel triangle, left (embossed, deeper; outline) (outline below) | panel triangle raised hull machine paint outline |
| 44 | 0.1966 | 0.4598 | 0.3049 | 0.6652 | 223x422 | X-panel triangle, right (debossed, shallower; outline) (outline below) | panel triangle recessed hull machine paint outline |
| 45 | 0.0881 | 0.4436 | 0.2869 | 0.5525 | 408x224 | X-panel triangle, bottom (embossed, shallower; outline) (outline below) | panel triangle raised hull machine paint outline |
| 46 | 0.2617 | 0.0063 | 0.3633 | 0.1807 | 208x357 | field of 6 x 10 small recessed dimples (countersunk holes) in an even grid; Keen cuts short rows of it as rivets | fastener grille pattern rect recessed hull machine paint |

Outlines (UV points in order; the piece's polygon uses the same points as positions and UVs):

- 42 X-panel triangle, top (debossed, deeper; outline): (0.0858, 0.6706), (0.0873, 0.6654), (0.0909, 0.6603), (0.175, 0.5762), (0.1841, 0.5711), (0.1909, 0.5711), (0.2, 0.5762), (0.2841, 0.6603), (0.2877, 0.6655), (0.2887, 0.6701), (0.2887, 0.6749), (0.2855, 0.6792), (0.2803, 0.6817), (0.2743, 0.6828), (0.1007, 0.6828), (0.0947, 0.6817), (0.0895, 0.6792), (0.0864, 0.6749)
- 43 X-panel triangle, left (embossed, deeper; outline): (0.0703, 0.4659), (0.0719, 0.4621), (0.0742, 0.4605), (0.077, 0.4599), (0.0817, 0.462), (0.1761, 0.5565), (0.1782, 0.5606), (0.1782, 0.5644), (0.1761, 0.5685), (0.0817, 0.663), (0.0769, 0.6651), (0.073, 0.6639), (0.0703, 0.6591)
- 44 X-panel triangle, right (debossed, shallower; outline): (0.1966, 0.5606), (0.1988, 0.5564), (0.2932, 0.4619), (0.2992, 0.4598), (0.3032, 0.462), (0.3049, 0.4659), (0.3049, 0.6591), (0.3021, 0.664), (0.298, 0.6652), (0.2932, 0.6631), (0.1988, 0.5686), (0.1966, 0.5644)
- 45 X-panel triangle, bottom (embossed, shallower; outline): (0.0881, 0.4516), (0.0924, 0.4461), (0.1022, 0.4436), (0.2728, 0.4436), (0.2804, 0.4451), (0.2846, 0.4478), (0.2869, 0.4517), (0.2858, 0.4586), (0.2818, 0.4652), (0.2006, 0.5465), (0.193, 0.5514), (0.1857, 0.5525), (0.1789, 0.55), (0.1744, 0.5464), (0.0932, 0.4652), (0.0886, 0.4581)

## Atlas4

Full size 1024 x 1024 px, 6 pieces. The four trapezoid pockets (1) are one decal that repeats along a line; the five bands tile horizontally.

| id | u0 | v0 | u1 | v1 | px | piece | tags |
|---|---|---|---|---|---|---|---|
| 1 | 0.0068 | 0.6953 | 0.9932 | 0.7725 | 1010x79 | row of four recessed trapezoid pockets, alternately wide side up and down (repeats along a line) | panel strip trapezoid recessed machine trim paint tileable |
| 2 | 0 | 0.5693 | 1 | 0.6689 | 1024x102 | wide band with a row of eight recessed bolt holes | fastener strip machine trim paint tileable |
| 3 | 0 | 0.4834 | 1 | 0.5166 | 1024x34 | thin panel line: V groove with a dark centre line (Keen's panel line on newer blocks, see `references/atlas-regions/seams.md`, "Panel lines") | seam strip recessed hull trim paint tileable |
| 4 | 0 | 0.3359 | 1 | 0.4355 | 1024x102 | band with dark edge lines and a stained light centre; light in every variant | seam strip recessed hull trim paint fixed tileable |
| 5 | 0 | 0.124 | 1 | 0.3027 | 1024x183 | wide band of perforated bare metal: raised rims round a field of small round holes; bare metal in every variant | vent grille strip raised machine trim paint fixed tileable |
| 6 | 0 | 0.0166 | 1 | 0.1006 | 1024x86 | band with raised square blocks on a raised base, gear-like | pattern strip raised machine trim paint tileable |

**Repeats along bands 2 and 6** [HARD, read from `Atlas4_Colorable_ng`]: band 2's holes are recessed, one every
128 px centred at `58 + 128 j`; band 6's blocks are raised, one every 128 px, about 62 px wide, centred at
`63 + 128 j`, on a raised base band, and read like a gear rim. Band 6's pitch is `1.49` times its height, so
stretch U a little to land one block per facet (or per two) of a faceted cylinder: a block on a fold bends.

**Band 5 is bare metal in every colour variant** [HARD, read from the `_cm` maps]: its colour averages 154 of
255 in `Atlas4_VeryDark`, 165 in `_Darker` and 196 in `_Colorable`, with metalness (alpha) 202, so
`Atlas4_VeryDark` 5 renders as light perforated steel. Band 6 does follow the variant (60, 93 and 181).
