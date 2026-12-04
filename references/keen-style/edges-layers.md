# Keen's block style: measured sizes: Edges, rounds, shading, layers and silhouette

Part of `references/keen-style.md`, which lists the other parts.

## Edges, rounds and shading

### Chamfers and rounds

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Chamfer hard edges with one flat 45-degree facet | 8 mm (7-10); 10 most common, then 7 and 5; housings about 10, small parts about 7 | 3.4 mm (3-5), most often 3 or 5 | about 9 mm large grid, 5 mm small |
| Bevel nearly every hard edge, most as one facet | 90% (80-99) of hard edges; about 80% of them one flat 45-degree face | 85% (70-100); about 80% one face | same, mostly single chamfers |
| Give inner corners the same bevel or a little smaller | 7 mm (6.5-10) | 5 mm (3-9) | |
| Keep a bevel one flat 45-degree face up to | about 20 mm; under 12 mm one facet on 99-100% of edges | about 12 mm; one facet on 96% at 5-8 mm, 70% at 8-12 mm | same switch point |
| At 12-20 mm, mostly keep one 45-degree face (plain or creased), sometimes a true round | true round 37% (15-63), 45-degree face split by a slight 5-degree crease 30% (5-56), plain 45-degree face 14% (0-44); 61% one facet with all models pooled | one facet 54%, creased 45-degree face 26%, true round 16% | mostly creased 45-degree faces (61%), not rounds |
| Above about 20 mm, round the edge with 3 facets | 20-70 mm: a round on 79% (60-90), 3 facets on 79% of those; 70-150 mm: a round on 77% (23-100), 3 facets on 70%, 4-6 on 18% | 20-50 mm: rounds, 3 facets on 93% | 20-150 mm: rounds mostly 3 facets |
| Turn a 3-facet round on a 90-degree corner in four equal 22.5-degree steps | on 93% (77-100) of rounds; end facets 0.56 (0.38-0.80) of the middle facet's width | | |

- **A creased bevel still reads as one face**: a wide 45-degree bevel split into two strips by a slight 5-degree
  crease looks like a single 45-degree face.
- **Build the round by hand**: make a 45-degree middle facet, often the widest, and soften its two edges with
  22.5-degree end facets. A default 3-segment Blender bevel gives a different round (15 / 30 / 30 / 15-degree steps).

### Cylinders

Choose the side count from the diameter so the facets stay about 15 mm wide on thin rods, 30 mm on mid sizes and
60 mm on big drums. Use even counts, mostly multiples of 4, and shade the sides smooth.

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Give a rod under 60 mm across | 8 sides (8-9) | 8 under 30 mm; 10 (8-12) at 30-60 mm | 8 |
| Give a 60-120 mm cylinder | 8 or 16 (median 10, 8-14) | 16 (16-21) | 8 |
| Give a 120-250 mm cylinder | 16 most often (median 13, 10-16) | 24 (22-28) | 12 |
| Give a 250-500 mm cylinder | 20 (14-24) | | |
| Give a 0.5-1 m cylinder | 24 (20-32) | | |
| Give a 1-2 m cylinder | 32 | | |
| Give a cylinder over 2 m | 56 (36-64) | | |
| Check the facet width | 14 mm (12-18) under 60 mm; 31 (26-34) at 60-250 mm; 60 (50-78) at 0.25-1 m; 179 over 1 m | 9.5 mm (7.6-11.3) at 15-60 mm; 16 (12-19) at 60-250 mm | coarser on mid sizes |

### Shading

Keen shades by the angle between faces and weights the normals toward the bigger face, so flat faces stay flat and a
chamfer reads as a soft round. Values are the share of edge length shaded smooth, except the last row.

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Edges under 35 degrees | 93-100% | | |
| 45-degree chamfer edges | 93% (83-97) | 90% (76-94) | |
| 46-60 degree edges | 89% (55-96) | | |
| 60-80 degree edges | 52% (35-94) | 68% (27-99) | mostly smooth: 92% large grid, 97% small |
| Keep 90-degree edges hard | outer 7% (1-30), inner 5% (0-62) | outer 13% (2-84) | outer edges mostly smooth: 70% (15-94) on large grid |
| Weight the normals toward the bigger face | on 84% (68-91) of smooth 40-50 degree edge length; plain averaging 9% (4-25) | 88% (77-91) | same (88%) |

- **Smoothing angle**: Keen's value on newer blocks is about 60 degrees, 45-degree chamfers included, with normals
  weighted by face area. The skill's default for a part on its own smooths by angle at 30 degrees, then applies
  Weighted Normal (Face Area, Keep Sharp) (`modeling-rules.md`, "Geometry and shading"), which leaves 45-degree
  chamfers hard-shaded where Keen's read as soft rounds. Where built parts sit beside kitbashed vanilla ones, match
  Keen instead: `references/bpy-recipes/bevels-shading.md`, "Matching vanilla shading".

### Examples

- **Centred Door (N_L_CentredDoor)**: the frame is an 86 mm flat face with a single 7 mm 45-degree chamfer on each
  edge, 100 mm across in all.
- **Beacon (N_L_BeaconReskin)**: the 734 mm column has 32 sides (facets about 72 mm), the 234 mm lamp-housing bore 16
  (about 46 mm) and the 26 mm antenna rods 8 (about 10 mm).
- **Turret Control Block (N_L_TurretControlBlock)**: the block corner is a 38 mm 3-facet round, far larger than the
  usual 8-10 mm chamfer.
- **Flare Launcher (N_L_FlareLauncher)**: the end of the 134 mm frame band has 30 mm 3-facet rounds in even
  22.5-degree steps.

## Layers and silhouette

### Layers and depth

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Step surfaces in layers, raised plates and sunk panels alike | 30-50 mm: most near 33 (28-40), all steps 43 (31-62) | raised 13 mm (9-16), sunk 13.5 (10-16.5) | shallower: about 28 mm large grid, 7 mm small |
| Add deeper insets, about 100 mm, on turret and thruster bodies | 75-150 mm; about a third of all steps | | |
| Make separate plate parts | 44 mm thick (30-53) | 15 mm (14-31) | |
| Leave a flat frame round an inset panel, about 3-5% of the cell | 81 mm (59-125) round closed pockets, 97 (67-132) over all insets | 26 mm (17-39) | narrower: 30-40 mm on large grid (cargo-style 19 mm ribs: `references/keen-style/surface-layout.md`, "Surface layout") |
| Split flush plates with a V seam, both plate edges chamfered at 45 degrees | 11 mm wall to wall (7-13), 21 (15-30) at the top, 12 deep (9-17); in 22 of 28 models | 3 mm wall to wall (2-3.5), about 9 (6-14) at the top, 3 deep (2.5-6); in 5 of 12 | rare between separate plates: about 6 mm (2 large models); grooves are cut into one part instead: V about 28 x 7 mm with 40-degree sides, flat-bottomed U about 37 x 5 mm in 8 of 10 models (about 1 groove in 8) |
| Give each face 3-4 depth levels, counting every level that holds at least 5% of its flat area ('Surface layout' names only the outer surface and the main recess depths) | 3.5 (3-4); faces with 2 levels 20%, 3 26%, 4 23%, 5 16% | 3.5 (2.9-5) | 3.1 (2-4.5) |
| Put two thirds to three quarters of the flat area on the top two levels | 64% (47-78) of the flat area; 72% (61-88) of the area on counted levels | 62% (41-86); 67% | |
| Keep each face's front-to-back depth about | 100 mm (40-171) on mostly mounted faces; 316 (183-704) over all faces | 41 mm (31-128) | not shallower: about 100 mm on mounted faces, 347 (99-1327) over all |

### Tilts, ramps and corner cuts

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Keep tilted faces to about a fifth of the big-face area | 23% (15-29) | 21% (17-35) | more: 32% (24-41) |
| Prefer 45 degrees for a tilted big face | a third of single-axis tilted area (33%; 42% counting 39-46 degrees), three times the next, 22.5 degrees (10%); then 17.5, 27.5 and 5 degrees at 5-6% each | 36% at 45 degrees | less at 45 degrees: 29% |
| Tilt round one axis only | compound tilts 8% (5-13) of tilted area | 3% (0-13) | |
| Make steps between layers walls with their chamfers, not ramps | a real 35-60 degree ramp on about 1 in 6 steps (14%, 10-19); of steps 10 mm or more, 60-69% steeper than 60 degrees (74-80% at 30 mm or more), 16-19% at 35-60 | ramps about 1 in 5 (20%, 16-28); 64-72% steeper than 60 degrees | ramps about 1 in 5 (19%, 7-25) |
| Cut an outer silhouette corner (some blocks) with one flat 45-degree face | in 9 of 27 models (about 16 of 28 counting 20- and 40-degree cuts); legs 261 mm (222-396), often 230-290, 0.10 (0.09-0.16) of the cell | in 4 of 12; legs 68 mm (50-84), 0.14 of the cell | in 7 of 12 large models; legs 236 mm (236-244) |
| Run the corner cut as far along the edge as the design needs | 0.42 cell (0.15-0.88): a sixth of the cell to most of it | | 0.63 cell |

### Mount faces

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Keep part of a fully mounted face flush with the cell boundary (rims, frames, plates); set the rest in | 56% (49-62), about half | 32% (23-43), about a third | large grid about the same (53%, 52-65); small grid much less (19%, 11-26) |
| Keep this share of the mount area flush | 0.58 (0.51-0.81), about 0.6 | 0.33 (0.29-0.48), about a third | 0.52 on large grid |
| On a partly mounted face, keep almost nothing flush outside the mount area | 56% (45-72) flush inside it, 2% (1-7) outside | 26% inside, 1% outside | |
| Set the main face plane on the boundary | 0 mm (0-18) back | | |
| Keep faces with no mount points off the boundary: the body sits back | 0% (0-1) flush | 0% | large grid not empty: 7% (1-23) flush |

### Joining parts

| What | Newer large grid | Newer small grid | Classic |
|---|---|---|---|
| Sink each part into the part it sits on by a quarter to a third of its thickness | 0.30 (0.20-0.42) | 0.25 (0.18-0.31) | same: 0.26 (0.14-0.30) large grid, 0.28 small |
| Sink a part this deep, by its size | 11 mm (4-29) for 30-150 mm parts, 17 (11-38) for 150-500 mm, 43 (29-73) over 500 mm | 7.5 mm (3.5-9.4) for 30-100 mm parts, 14 (8-21) over 100 mm | |
| Sink most parts; leave almost nothing floating | 71% (56-82) sunk over 0.5 mm, 91% (89-96) intersect a bigger neighbour; 14% (6-30) of sunk parts go deeper than their own thickness | 68% (47-73) sunk | 80% sunk on large grid |
| Keep a deliberate gap rare and thin | 2% of parts, 1.3 mm (1.0-3.1) wide | | |
| Overlap subparts with their parent | 22 of 27 subpart pairs | | |

### Examples

- **Turret Control Block**: the inset wall panel sits 30 mm below a 144 mm flat frame and climbs to it over a 50 mm
  S-shaped ramp.
- **Welder (N_L_WelderReskin)**: the fully mounted back is about 56% flush (the rims and the X frame). On the side
  and top the mount area covers only the box half of the 5 m face; about 45% of it is flush and under 5% outside it,
  and the hatches and panels sit in. The arm side has no mount points, and nothing on it comes within 15 mm of the
  boundary.
- **Flare Launcher**: the silhouette corner is one flat 45-degree face with 293 mm legs (307 mm to the virtual
  corner), a little over a tenth of the cell.
