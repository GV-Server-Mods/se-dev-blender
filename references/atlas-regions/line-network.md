# Decal atlas region maps: Laying a panel-line network

Part of `references/atlas-regions.md`, which lists the other parts. How each join is shaped, and why:
`references/atlas-regions/seams.md`.

## Lay the lines with the script

`scripts/panel_lines.py` lays one face's whole network in one call [HARD, run: a test plate and a drone model, 730 ends
meeting, no overlap]. You give it plain point lists in metres on a flat board over the part. It chamfers corners, mitres
each run into the next, ends each stem in a point on the line it meets, cuts that wedge out of the other line, and
drapes the pieces over folds and bevels 1.5 mm off the surface. Its docstring has the call.

- **Draw all of a face's lines together.** Lines laid in separate calls, or on separate parts, are not joined.
- **Draw past the rim** where a line should leave the part, a few centimetres; the part's own edge cuts it. Working out
  the edge by hand left ends 14 mm to 13 cm short.
- **Lay on the finished shape**, bevels included, and lay again when it changes: after a 5 mm bevel was added, the old
  ends hovered over the new edge.
- **One board per way a part faces.** The script drops lines straight down from the board, so one running level along a
  face tilted from it comes out wider: 16 mm became 22.6 mm at 45 degrees and 32 mm at 60 [HARD, run]. Faces tilted past
  69 degrees get nothing. Give such a face its own board, lying flat on it.
- **Carry a line on across parts**: start the next part's line where this one ends. Two lines that end near each other
  and don't meet read as a mistake.
- **Corner style**: one 30 mm chamfer on a turn over 46 degrees by default. For plain sharp corners set
  `Style.sharpest` to 180 degrees; for Keen's stepped corners draw the steps. Where to put lines, and how many:
  `references/keen-style/panel-lines-bolts.md`, "Panel lines".
- **Far from the origin** set `Style.grid` to the game's rounding step there (up to 2 mm), or close corners collapse into
  faces with no area at export.

Lay these by hand:

- Lines round a cylinder, along a rounded edge or across an inner fold between two parts:
  `references/atlas-regions/seams-over-bends.md`.
- Lines meeting at under 25 degrees, and two stems closer than a line width on one line: `references/atlas-regions/seams.md`,
  "Joins and ends" and "Overlap order".

A one-sided strip (`Decals_Atlas_A_01` 51 or 58) also needs `scripts/seam_grooves.py` after the script.

## Lines that cross or differ in width

- **Two lines that cross meet in points** [SOFT, rendered]: draw one of them as two stems, one from each side, each
  ending on the other's centre line. Cut straight through under the other, it leaves a light slit along the top line's
  sides, since strip 58's outer 2 mm (at 37 mm wide) are clear; left overlapping, it shows a light box at the crossing.
- **A narrow line that ends on a wider one** starts its point half the wider line's width before that line's centre.

## Lines and the parts on top of them

- **A line that runs under a part** is cut at the part's outline, up to 1 mm outside it, and then the faces inside go
  [SOFT, built and rendered]. Deleting whole faces by their centres leaves the line ending where its last segment did,
  9 to 11 mm short in one build, so it reads as a line that stops in mid-air. Where the part lies flush on the surface,
  run the line on to the part's edge.
- **A part added over decals already laid** needs the same cut along every edge of its outline, level ones too, on the
  decals of the same moving part only.
- **Measure a line's shortfall with a ray along the line**, not to the nearest point: a part's rounded edge can be near
  while the way ahead is open.

## Check every end and joint

Run all four after each round of line work; a pass from one says nothing about the others:

- `scripts/line_ends.py`: where every end goes. OFF, GAP, LOOSE and CORNER are faults. An end up to 12 mm short of a rim or a
  part still reads as "edge" or "part", so look at those close up.
- `scripts/bend_ends.py`: lines that stop where a bevel or rounded corner begins, which `line_ends.py` passes as "edge"
  [HARD, run; owner on a model that passed: "a lot of seams that just end in the middle of nowhere and don't continue
  around bends so they look incomplete"]. SHORT is a fault: carry the line on round the bend
  (`references/atlas-regions/seams-over-bends.md`) to the rim, wall, gap, other material, line or decal it names.
- `scripts/seam_joints.py`: broken mitres, sharp turns, mixed corner styles, faces laid inside out.
- `scripts/decal_overlaps.py`: lines lying over each other.

"NOTHING READ" or "NOTHING CHECKED" is not a pass: no face lies in the strips it looks for (`--bands`). Nor is
a "NOT READ" row: that strip wasn't checked.

## Cutting overlaps in your own code

[SOFT, each seen in a build] Two faces lie together when the small one's corners are near the big one's plane: measured
the other way, a 1.87 m face a fraction of a degree off stood 3.5 mm away and went uncut. Rank crossing lines by the
whole line, joined by corner position, not by face size, or each goes over the other on a different facet. Skip a cut
that would shave under 0.3 mm off a face. Pass `dist=1e-4` to `bmesh.ops.bisect_plane` [HARD, run]: a smaller one leaves a
second corner 0.035 mm beside the first.
