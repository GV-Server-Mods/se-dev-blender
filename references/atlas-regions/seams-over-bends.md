# Decal atlas region maps: Lines over edges, bevels and folds

Part of `references/atlas-regions.md`, which lists the other parts. Joins, ends and overlaps:
`references/atlas-regions/seams.md`.

## Seams over edges and bevels

A seam that stops short of an edge leaves a gap at each bevel, and it shows from most angles [HARD, rendered; owner
saw a gap at every edge]. Run every seam that crosses a plate edge right up to the edge, and carry it on across the
next face at the same place along the edge (over a chamfer face too) so the plates read as one cut. A seam end that sits on
a face edge needs no cap.

**Lay it flat, then fold it on** [HARD, run on Blender 5.3]:

1. Measure the bend on the evaluated mesh: where each fold lies and each facet's normal. A Bevel modifier's facets don't
   turn evenly (9.1, 13.4, 13.4 and 9.1 degrees on a 45 degree edge with 3 segments).
2. Draw the line flat in one face's plane, with the other face unfolded into it about the sharp edge the bevel replaces.
3. Cut it at each fold with a plane parallel to the edge. Spread the bend's arc length over the flat stretch it
   replaces, so the line keeps its width.
4. Map each piece onto its facet, with the points on a fold set as in "Points on a fold" below.
5. Cut it at holes and recess mouths last, where it now lies. Cut while still flat, the hole in one face takes a strip out
   of the part that belongs to the other.

Moving each vertex to the nearest point of the bevelled mesh, 1.5 mm off it, works only for a line that crosses the edge
square on. On a 37 mm line over that edge the lowest gap was 0.99 mm square on, 0.56 mm at 20 degrees off square, and 0.52
mm under the surface at 40. Use it as the fallback where the surface isn't flat for half a line's width each side.

If the line ends on another bevel (a floor edge), end it on that bevel's first facet, not at the sharp edge [SOFT, built].

With `scripts/panel_lines.py`, the boards carry a line round a bend [SOFT, built on one model]:

- **A wide rounded corner**: run each side's lines to the corner's 45 degree line, where the other board's lines take over
  at the same place along the edge.
- **A thin rim**: use two boards leaning 45 degrees that meet halfway down the rim's flat. One board across all of it, or
  a joint on a fold, left gaps of 2 to 3 mm.
- **Over a change of material**: pick the line's atlas variant from the material under each piece, and run on.

## Points on a fold

A point of the line on a fold belongs to both faces. Put it at `fold + m * DL / m.dot(n)`: `m` the normalised sum of the
two faces' normals, `n` either normal, `DL` the 1.5 mm. That lies `DL` off both faces, on an outer edge and on an inner
fold alike [HARD, run]. A nearest-surface lookup there returns either face: on a 45 degree inner fold it gave the wall 33
times of 41.

- **An inner fold** (a wall standing on a deck): use that point, or lay each side as its own line and stop it
  `DL * tan(turn / 2)` short of the fold (0.62 mm for a 45 degree turn), its end cut along the fold. Run right up to the
  fold, the deck's half pokes into the wall.
- **A line cut away under a decal that folds**: carry the fold to the decal's height along `m`, not along the decal's own
  normal, or a sliver `DL * tan(turn / 2)` wide is left beside it.

## A line along a rounded edge

Lay it flat and fold it on the same way; the edge runs in every facet's plane, so points keep their place along it. By
nearest point the outer half bunches up at the edge: a 37 mm line came out 30 mm wide [HARD, run]. Three things to watch
[SOFT, built]:

- Its square end leans off a seam it meets, by the side's slope. Near such a seam slide the wrapped points back along the
  edge to their own place.
- A stem's point split by folds is several faces; cut the cross line away under all of them.
- Drop cut pieces narrower than 0.3 mm (2 x area / perimeter) as well as those under 1 mm2.

## Lines on a faceted round surface

On a faceted cone or cylinder a line is laid as one run per facet, and where runs meet [rendered; owner saw each as a
broken line or mitre]:

- **Cut each run's ends along the fold** (the edge both facets share), not square across the line. The line turns
  slightly at each fold, so square ends leave a hairline wedge that shows light across the groove at every fold.
- **Don't split a line at a fold within about a line width of a path corner** (4 cm for a 37 mm line). The short piece
  between fold and corner is shorter than the corner's mitre reaches, its corners cross and it turns over (a dark
  folded triangle; `keen_check.py` reports decals behind their surface). Let the run carry on over the fold and drape
  that face onto both facets (`references/hard-surface.md`, "Common failures").
- **Don't split a line where it crosses a fold at under 45 degrees** either: cut along the fold, its end corners land
  far apart along the fold and the faces skew, so the groove runs along the line. Drape it over the fold too.
- **A line that turns off another and back** (a step round a part standing on a belt line) takes the other line over
  from a fold at least 3 cm past the turn, and the other line is taken away to that fold, so the turn is chamfered
  like any corner. Where it ends on a line it takes over, run it on a few centimetres past its last chamfer and end
  both lines on one cut.
- **Make level cuts at the decals' height.** Decals stand 1.5 mm off the face, so on a sloping face a line's edge at
  height z on the face is 1.5 mm times the face normal's z higher on the decal (0.6 mm on a face sloping 66 degrees).
  A cutting plane at the face's height left the two lines meeting there overlapping or parted by that much [measured].

## A line that breaks at an outer corner

A line can stop where the bevel begins on both sides of an upright corner and leave the bevel bare [HARD, measured:
16.7 mm bare at 8 corners of a stretched vanilla platform; owner: "you have a broken seam here on the plinth corners"].
Cutting or stretching a vanilla mesh does it: the narrow decal piece that closes the corner collapses to no width or is
lost. **The giveaway is decal faces with no area at a corner.** Delete them and lay a quad across the bevel from one
end to the other, in every LOD and build stage, or copy the piece from the vanilla mesh.

`scripts/line_ends.py` reports each such end as CORNER, with the bare width; `bend_ends.py` passes it as "rim" or "off
the part". It reads Atlas4 piece 3 with the clear margin Keen's faces take in (V 0.4756-0.5230 on that platform's
groove, against the piece's 0.4834-0.5166) [HARD, measured]. A "NOT READ" row means a strip just outside the known
ones went unchecked: run again with its V box in `--bands`.

## Check the fit

Measure a line's gap along each face's own normal, to surfaces within 30 degrees of it. The nearest point also finds walls
the line only touches: 258 of 842 corners on one build read as off the surface, none of them real [SOFT].
