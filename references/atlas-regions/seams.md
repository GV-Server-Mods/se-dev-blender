# Decal atlas region maps: Laying seams, joins and welds

Part of `references/atlas-regions.md`, which lists the other parts.

## Laying seams, joins and welds

How to lay line decals (panel seams, rivet bands, weld beads) so that joins, ends and edges read as one cut. Lay panel
lines with `scripts/panel_lines.py` (`references/atlas-regions/line-network.md`); these are the rules behind it. Pieces: `references/atlas-regions/decals-text.md` (`Decals_Atlas_A_01` 49-61) and `references/atlas-regions/atlas3-4.md` (`Atlas4` 3).

### Panel lines

`Decals_Atlas_A_01` strips 51, 54 and 58 and Atlas4 piece 3 are panel seams [HARD, read from the `_ng` and `_cm`
textures, used on a model]. Their colour is a flat mid grey and the line comes from the normal map (piece 3 also has
a dark centre in its colour map), so put
them on the paintable variant (`PanelingColorable`, `Atlas4_Colorable`) on painted surfaces or the dark one
(`PanelingDarker`, `Atlas4_Darker`) on dark fixed metal, not on `Decals` (which would paint a grey band).
Keen's choice [HARD, measured on 60 vanilla models]: newer blocks use Atlas4 piece 3, in the variant that matches
the surface under it; classic blocks use strip 58 or 61; no vanilla model uses 51 or 54 as a seam. Keen's line width:
13-23 mm (median 16) on newer large-grid blocks, 7-12 mm (median 10) on small grid, 29-51 mm (median 37) on classic
blocks (one user also found 1 cm right and 2 cm heavy on a part about 1.3 m across [SOFT]). Map V exactly across
the piece's box (Atlas4 piece 3 is transparent outside it, so a quad whose V runs past the box draws narrower than
the quad) and U along its length; on `Atlas4_Colorable` U can run past 1 and wrap, so a long ring
or seam can use `u = length * 0.5`. **On `Atlas4_Darker`, `_VeryDark` and `_Yellow` pale marks cross piece 3 at
u 0.051 and 0.088** [HARD, read from the textures and rendered]: a light tick every 2 m, like a break in the seam. Keep
each face's U inside 0.14 to 0.48 or 0.66 to 0.97 there; faces with different U still meet as one line. The line checks
don't look at textures, so look down on dark lines in a close render. Where Keen puts lines (insets, spacing, corners, how much of a face): `references/keen-style/panel-lines-bolts.md`, "Panel
lines". Build the band from many short quads that follow the surface (rings, meridians, radial lines), 1.5 mm off
it like every decal (`references/decals.md`). On a curved surface a flat quad's middle sits about `length² / (8 × radius)` below
its corners, so keep the quads short enough that this sag stays well under the offset, and check with a ray cast
(`references/bpy-recipes/decals.md`, "Decal offset").

How they read differs, so offer the user both kinds where a line parts two panels: strip 58 at Keen's classic 37 mm
on light paint reads as a bead roll pressed into one sheet, not as a gap between two panels [owner: "they look more
like bead rolls to me"]; for a gap, compare a piece with a dark centre line such as Atlas4 piece 3 on a contact sheet.

Width sets how far a line holds [SOFT, in-game test 2026-12-18]: strip 58 stays visible to about 1 m per 1 mm of width
(8 mm ~7 m, 16 mm ~15 m, 29 mm ~27 m, 37 mm ~36 m). A thin classic line is right for close-up detail; pick the width for
the viewing distance. A thin line that must read from far off (a major panel break on a large block or turret) takes
Atlas4 piece 3 in the matching variant (50-85 m across 8-37 mm) or a wider strip 58 (`references/decals.md`, "Thin pieces
fade with distance").

Strip 58 is not even along U [HARD, read from the `_cm` and `_add` alpha of `Decals_Atlas_A_01`, and rendered]: light
scratch marks cross it at u 0.132-0.133, 0.142-0.143 and 0.962-0.963, fainter over about 0.75-0.86 and under 0.14, and a
line whose U runs over one shows a light band across the groove that reads as a break or a broken mitre. Keep every
face's U inside the clean run, about 0.15 to 0.74: shift it by whole repeats where it fits, else start it at 0.15
(squeezed if longer); the groove is even along U there, so faces meeting square across the line still read as one
line with different U offsets. Pieces of one face cut at a slant (under a tip) move as one, or the cut shows as a
joint at its slant [rendered; owner saw a wrong mitre]. `scripts/seam_grooves.py` does both. Strips 49, 51 and 52 carry
no such marks, so any U range works there [HARD, the same two channels read along the whole strip].

### Joins and ends

A stem that stops square at a cross seam looks pasted on [HARD, rendered; owner asked]. Stop the stem's band half the
cross line's width short, then close it with two triangles meeting at a tip on the cross seam's centre line, tip UV at the
middle of the strip (`v = (v0 + v1) / 2`), side corners at `v0` and `v1`. Give the tip its own U as well (offset by
its distance along the seam times the U scale): with one U for all three corners the triangle has no tangent
direction and the groove renders flipped (seen in a render). That compresses each half of the groove into a
45-degree mitre against the cross groove. Cut the cross seam away under the tip ("Overlap order"). Free ends get the same pointed cap, extended half a width past the end. Polyline corners mitre by
themselves when each row's side vector comes from the averaged tangent.

The same cap works at any angle [HARD, rendered; owner: square T-ends were wrong]: end the stem's centre line on
the cross seam's centre line, stop each side of the band where it reaches the cross seam's near edge (a line in
the face), and close the end with the tip at the centre-line point. A stem that runs into the corner of two
seams (a diagonal into a T) stops each side on whichever near edge it reaches last and puts its tip where the
centre lines cross. A square end, even one cut flush along the cross seam, still reads as pasted on.

A panel line on fixed white (`PlasticWhite`) has no light fixed Atlas4 variant to match: offer `Atlas4_Colorable` (takes the
player's paint, holds at distance) beside strip 58 on `Decals` (fixed grey, fades close in) [owner chose paint].

Body border seams should never terminate in mid-air on an open face [owner]: keep an equal margin from every edge
around a panel, wrap across corners onto adjacent rear/side faces where needed, and terminate every seam into a
3D joint, collar, chamfer edge, or cross seam.

The exception is a very shallow meeting (about 20 degrees) far from the origin [SOFT, rendered, not seen in game]:
the tip becomes a sliver several centimetres long, and the vertex rounding breaks its thin rows into shards. There,
run the stem on in rows about 25 mm long and end it flush along the cross seam's near edge; pull back any corner that
already lies past that edge.

### Overlap order

A stem's tip lies over its cross seam's near half, and decals draw in draw order, not by height
(`references/decals.md`, "Lay layered decals side by side, not stacked"). Cut the cross seam away under every tip, so
nothing overlaps: bisect its faces along the tip's sides (planes through each side, square to the face), then delete
the pieces whose middle lies inside the tip. Face order decides only inside one mesh [SOFT: GPUs draw a mesh's
triangles in index order]: a stem built in another object than its cross seam showed its tip on one facet of a cone
and lost it under the cross seam on the next, which read as a broken mitre [owner, rendered]. Keep stem and cross
seam at the one decal offset; lifting the stem only changes what the Blender viewport shows.
`scripts/decal_overlaps.py` lists every decal face lying over another.

### Lines on a material border

A seam line that separates two textures (a plate's outline where the material changes, the foot of a raised part)
is centred on that border, half on each side, never inset inside one of them [owner, rendered: a chrome plate
outlined in a dark gap]. Inset, the strip leaves a sliver of the inner surface between its outer edge and the
border, and the sliver shows as a thin light (or dark) edge on the wrong side of the line. Build the material
border and the line from the same centre polyline so they cannot drift apart. At the foot of a raised part (a pad,
a lip) lay only the half strip on the open side: centre line on the foot, V from the middle of the box to its outer
edge; the other half would lie under the part. Keen's centred door does the same (`references/keen-style/panel-lines-bolts.md`, "Panel lines",
Examples).

To end a second material under a line, split the faces along its centre line and give every face that touches a split
point that vertex: a point left on a neighbour's edge cost the edges there their bevel. An angle-limited Bevel skips the
flat split itself. Which material a chamfer between the two takes can't be set by slot order [HARD, run on Blender 5.3]: set it as in
`references/bpy-recipes/bevels-shading.md`, "Bevels between two materials".

Two looks to offer beside the centred line [SOFT, owner chose each on one turret]:
- **A dark panel in paint**: the dark variant (Atlas4 piece 3 on `Atlas4_Darker`, 16 mm) wholly on the dark metal, with the
  material border moved out to the line's outer edge, chamfers included, so no sliver shows. A paintable line centred
  there puts a light strip on the dark metal.
- **A panel sunk into a real recess**: the recess's wall on the line's centre and the overhanging half cut off. Lay the
  lines before the recess is cut: a nearest-surface lookup along the finished rim returns the wall as often as the top.

### Inherited seams

These rules cover every seam on the model, not only the ones you lay [owner: had to ask for every junction to be
mitred on a deck another author laid]. When you take over a model (another author's pass, a vanilla kitbash), list
its seam junctions and line ends first and fix them before adding decals. Seen: single quads with square ends
overlapping at every join, rim lines stopping inside a corner pad, and a vanilla joint line tapering to nothing just
past a cross seam. Rebuild such a network as closed, mitred outlines plus pointed stems, outlines first in the mesh.

### Pointing a vanilla half strip

Keen often lays a line as two half-width strips whose outer V runs past the piece's box into transparent atlas, so
only part of each quad's width shows [HARD, rendered]. Cut to a point the plain way, its visible edge ends short of
the tip and leaves a dark notch. Move each side corner back from the tip by the cross seam's half-width divided by
`frac`, the visible share of the strip's width: `frac = (box_edge - v_centre) / (v_outer - v_centre)` in V.

### Groove direction

Piece 51's groove is lopsided [HARD, read from the `_ng` texture of `Decals_Atlas_A_01`; owner saw the jog]. Across
the strip its normal map tilts towards `v1` over the first 11 px and towards `v0` over the last 16 px, so the wide
wall is on the `v1` side. Two strips laid in opposite directions meet with a visible jog, most often where one seam
wraps from one face onto the next. Pick one rule in world space and use it for the whole model, for example `v1`
towards the rear for seams running across the block, `v1` towards +X for seams running front to back, and the same
side (inside or outside) all the way round a closed outline. Apply it when building each strip (reverse the polyline
when its first segment's `v1` side breaks the rule), then check it: from each seam face's positions and UVs, solve
the world direction V increases in and count the faces that break the rule. Piece 58 is one-sided by design; measure
54 the same way before using it; `scripts/seam_grooves.py` checks strip 58 (or any strip, `--box`) and with `--fix`
lays every face right-handed and turns each run of touching faces to run one way. Atlas4 piece 3 needs no rule: its groove is symmetric [HARD, read from
`Atlas4_Colorable_ng.TIF`: across its 35 rows the green channel falls from 80 to 1 over the first 17 and from 251 to
175 over the last 17, mirror images within 4 of 255], so a strip reads the same laid either way.

### Lines over bends

A line over an edge, bevel or fold, along a rounded edge, or on a cone or cylinder:
`references/atlas-regions/seams-over-bends.md`.

### Check the finished lines

Run the three checks in `references/atlas-regions/line-network.md` ("Check every end and joint") after each round of line
work [owner saw faults the other checks passed]. Keep one corner style per model.

### Riveted bands

`Decals_Atlas_A_01` pieces 50 and 53 look alike in colour but not in relief [HARD, read from the `_ng` and alpha
textures; owner saw the difference]. In 53 (and band 60) both normal channels tilt in towards each dot, as in
`Atlas4` piece 2's bolt holes and opposite to piece 6's raised blocks, so they are recessed dimples. In 50 (and
band 59) the green channel tilts out like a dome, so with light from above or below the heads read raised; the
red channel still tilts in, so light from the side makes them read recessed [SOFT: 50 looks like 53 flipped top
to bottom with its green values left as they were]. Use 59 for raised rivets, 60 for dimples. Both rows: 23 px
dots every 68.27 px (30 per U span), filling the 26 px strip and centred in the 109 px band. **In 50 and 59 one
rivet sits on the texture's edge with a dark slot across it** in the `_add` map, so it looks like a slotted screw
[HARD, read from the textures of `A_01` and `A_02`; owner saw it]. Start U in the gap after it (35.3 px, u 0.0172) and
put at most 29 heads on a quad, starting the next quad there again; 53 and 60 wrap cleanly. The band's pitch is `0.626` times its width (at `0.171` m
wide, one rivet per side of a 48-sided, 0.82 m radius drum).

### Weld lines

`Decals_Atlas_A_01` piece 55 is a weld bead (overlapping ripples in the colour and normal maps, ragged alpha edges)
[HARD, read from the A_01 and A_02 colour, normal and alpha textures, and rendered; owner saw beads in game], and the
bead sits at the same place on the `Decals_Atlas_A_02` sheet, so it works on `PanelingDarker` (dark metal),
`PanelingColorable` (paint) and `Decals`; compare them in the first render. Map V across the bead and U along it,
as for panel lines. At about 5 cm wide one U span covers about 1.4 m (the strip is 2048 x 74 px).

- **Repeat one way, from a window inside the capped ends** [owner: mirrored spans read as breaks where the bead
  turns round]. The ripples point one way, so alternate spans run backwards (U 0 to 1, then 1 to 0) show a break
  every span. The piece's ends are capped: texels 0 and 2047 are a crease in the normal map and the
  `PanelingDarker` colour fades dark from about texel 2020, so repeating the full width shows a dark crease at
  every joint. Repeat texels 62 to 1931 (u 0.0303 to 0.9429): that pair joins as smoothly as two neighbouring
  columns (A_01 normal, A_02 colour and alpha), about 1.26 m per repeat at 5 cm wide. Seam pieces 51 and 54 have
  no caps and wrap as they are. For another strip, compare each map's end columns with its median column, and
  search for the column pair that joins as smoothly as neighbours do.
- **One direction per line.** Lay every bead along one direction of its edge (say, the edge direction with its
  first non-zero component positive) and measure U from the world origin along it,
  `U = position · direction × UV per metre`, so separate beads on one line run on in step.
- **Joints between repeats.** Put a row of vertices at each repeat boundary and give each face the repeat it lies
  in, `u = u0 + U - n × window`. Cut those rows square across the strip, each side's vertex where its own U
  reaches the boundary: a mitred end shifts the side corners along the strip (5 cm seen), and a row lerped
  between them straddles the joint. Keep the window a few dozen texels inside the caps so a tip that reaches past
  a joint still lands on clean texture, then check that every bead UV lies in the clean range.
- **Beads round a bevel** [owner: the harsh welded edge needed "a little bevel", on the corner and on the weld
  decal both]. A rounder bevel alone changed nothing: the bead was still drawn in flat facets with a crease down
  its middle. Bevel welded corners rounder than plate edges (2.5 cm in 6 segments, each step under the 30 degree
  smoothing angle), lay the bead on the bevelled surface as in `references/atlas-regions/seams-over-bends.md` with 8 rows across
  (seams need 4), then merge its vertices and shade it smooth.
  - **Check the bevel is there under every weld** [HARD, measured; owner saw welded corners with no bevel at all]:
    the Bevel modifier's `use_clamp_overlap` (on by default) shrinks a bevel to fit the shortest neighbouring
    edge, and on a part with short edges near its welded corners it shrank them to zero width. Turn it off on
    welded parts, then check the evaluated mesh for flipped and self-intersecting faces. Take a cross-section
    under a few beads to confirm the bevel's steps are there.
  - **Keep the laid bead off the surface between its vertices** [HARD, measured; owner saw a bead 0.06 mm off the
    surface z-fight in game as a jagged line]. Each face is flat, so it dips into the bevel between vertices
    laid on it. Across the bead, a row crossing one of a 4-segment bevel's folds dipped about 1.1 mm; 6 segments
    fixed it. Along the bead, a long face dips wherever the bevel bends along the weld: corner patches where
    bevels meet, and mitred ends. Before laying, add cross-steps along the strip wherever an edge between two
    laid vertices dips more than 0.25 mm below its ends (sample every cm, halve the step until it passes). Give
    every row the same steps so the strip stays in one piece, and let a mitred end face blend into its tip across
    the steps so it can split too. Do not split faces after laying (bmesh `subdivide_edges`): faces that get only
    some edges cut become many-sided polygons, and they fold once their new vertices are laid.
  - In a concave groove the lifted point is nearer the other face: push it out along that face's normal until it
    clears both. Check every bead's gap at face centres and edge midpoints: aim for at least 0.7 mm with a 1.5 mm
    lift [SOFT].
- **Three beads in one inside corner: mitre them, no cap** [owner: "broken weld seams inside corners"; HARD, the fix
  rendered clean]. A fillet bead is bent across (toe, body, toe), so a flat triangle through the three beads' outer
  corners leaves slivers at each bead's end and catches the light as a pale shard. Run each bead on to the third
  face and cut it on two mitres, one per face it shares with a neighbour: the plane square to that face through the
  three faces' corner point and the point where the two beads' outer edges cross on it. The three then meet like a
  picture frame. Cut with `bmesh.ops.bisect_plane(..., clear_outer=True)` on the strip's end faces only (those with
  a vertex near the third face), before the clearance check, and give the fallbacks (plain strip, higher lift) the
  same cut. Beads with very different legs may leave a hairline where their bodies meet [SOFT].
- **Where beads meet at a corner, mitre them plate by plate**, unless the user asks for another corner [HARD,
  measured on one turret: every joint closed]. A bead has a half on each of its two plates. End each half on the line
  it shares with the next bead on that plate: its outer edge stops half width x cot(angle / 2) back from the corner,
  angle being the one between the two beads (at a bare crease, cot(angle) to the crease). Give both beads the same
  surface points there and merge them: only free ends may stay open.

Round joints get a ring of short quads; a fillet weld in an inside corner is a strip at 45 degrees across the
corner, one edge on each face. Which joints get a weld: `design-detailing.md`, "Every joint says how it was
made".
