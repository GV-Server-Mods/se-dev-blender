# bpy recipes for SEUT: Decals from script

Part of `references/bpy-recipes.md`, which lists the other parts.

## Decals from script

- **Which way a new face faces** [HARD, hit in a test run and on a turret]: `bm.faces.new` winds a face in the order
  its corners are given, and its `face.normal` isn't worked out until `bm.normal_update()`; a builder that read the
  normal straight after `faces.new` laid four line tips facing into the surface, and the shading and groove checks
  passed them. Wind a face added beside another from that face's own loop, so the shared edge runs the other way:
  for the edge from `loop.vert` to `loop.link_loop_next.vert`, add `[loop.link_loop_next.vert, loop.vert, apex]`.
  Else call `bm.normal_update()` before reading a normal. `recalc_face_normals` guesses on isolated quads; flip
  with `bmesh.ops.reverse_faces`. `scripts/seam_joints.py` lists decal faces facing into their surface.
- **Area sums lose small faces far out** [HARD, run]: `mathutils.Vector` is single precision, so a polygon area summed
  about the world origin is off by up to 1e-6 m2 at 4.5 m and hides zero-size faces. Sum from the face's first corner.
- **Odd-shaped decals:** to take one piece out of a sheet where its bounding box overlaps a neighbour (the solid
  chevron of the Atlas2 double arrow), make the decal face the piece's outline (six corners for a chevron) with
  UVs on the same outline in pixel space, then triangulate. The transparent gap around the piece keeps the
  edges clean.
- **Bolt decals:** `Decals_Atlas_A_01` bolt heads 1-11 (`references/atlas-regions/decals-text.md`, "Decals_Atlas_A_01", one row per head), one head per
  quad: for example head 4 hex nut u 0.0957-0.123 v 0.9722-0.9966, head 6 round domed u 0.1587-0.1851 v
  0.9712-0.9976, head 11 hex nut on a round washer u 0.313-0.3428 v 0.9692-0.999. Material `Decals`,
  quad 1.5 mm off the surface (3 mm looked like floating heads in game [owner]). Turn every head to a random angle about its normal (and every 3D nut about its
  axis) so they look individually tightened [owner]. A turned head needs flat surface out to 0.71 of its size from its centre
  (31 mm for a 45 mm head); on a narrower strip use random quarter turns, square to it [HARD, measured]. Keep real 3D bolts few and low (about 12 mm tall).
  A flat hex decal alone reads as a pale sticker on dark metal (the sheet's colour is light grey, and the darker
  `Decals_Atlas_A_02` sheet used by `PanelingDarker` has the same light bolt row) [owner]. What worked: bolts of
  5 cm and up sit on a low 3D hex boss (about 16 mm; 10 mm read too thin [owner]; `Metal_Dull` so the boss
  matches the decal's bare-metal head [owner: dark painted bosses did not match]) with the hex decal on top, covering all of it: a smaller decal leaves a pale rim, and the boss reads as
  sticking out past it [owner]. Give the decal the boss top's own corner points, with no bevel round the top, and map
  them inside the art's solid part [HARD, alpha mask measured]: piece 11 (nut on a washer) round (0.3279, 0.9844) at a
  radius of 0.0138, piece 4 (hex) round (0.1093, 0.9843) with its flats at 0.0109, which crops its dark edge line. Corners right
  on the edge can fail the export's decal snap at 1.5 mm up; 4 mm passed [SOFT, one model]. Keep a round
  boss as thin as a washer, about 0.08 of its width [SOFT, renders; owner: a thick one looked like "a giant rod sticking out"].
  `Decals #4` is a **flat-top** hex in pixel space (corners at 0/60/120/180/240/300 degrees, points on ±U and flats on ±V), while Blender 5.x `bmesh.ops.create_cone(segments=6)` places its corners at 30/90/150/210/270/330 degrees (+30° from +X) [HARD, verified against `Decals_Atlas_A_01_cm.TIF` and Blender 5.3; owner saw every head 30 degrees off]. Map a 6-vertex hex decal at angles `k * 60° + 30° + rot_deg` directly to the 6 exact UV corners `[(u1, vm), (um+0.5*du, v1), (um-0.5*du, v1), (u0, vm), (um-0.5*du, v0), (um+0.5*du, v0)]` for 0.0° corner-to-corner alignment with zero square-corner clipping. Smaller bolts get head 3 (u
  0.0635-0.0928, v 0.9697-0.999, a dome inside a recessed ring in the normal map) about 1.5 times their size
  underneath as a counterbore (cut it round the head where you can: the height between them orders nothing in
  game, see "Decal offset"). Fit each ring to its face: ray-cast 16 rim points down with a
  2 mm tolerance and a normal check, shrink until all land on flat face, drop it otherwise (a 2 cm tolerance let
  rings lap over a pad's bevel).
  For fasteners with no 3D boss at all, use a sunken head instead: every `Decals` bolt head reads as raised
  in its normal map (even the hex sockets are raised heads with a socket cut in), while `Atlas3` piece 14 (a
  domed head in a counterbore) and piece 17 (a cross-head cap in a counterbore) read as sunk into the face
  [HARD, normal map read]. Replacing 20 coin bolts (3D bosses plus hex decals, 320 triangles) with Atlas3 14
  on `Atlas3_Darker` at 8 cm looked the same from a few metres [owner chose 14 over 17].
- **Decal offset** [HARD, measured; owner saw floating bolt heads in game]: build one `BVHTree` from every
  non-decal mesh in the scene (world space), then for each decal face `ray_cast(centre + n * 0.0001, -n, 0.06)`
  and list the gaps. To normalise, split each decal object into connected islands: a flat island moves as a
  whole by `target - min(gap)` along its normal (per-vertex rays would miss where a decal overhangs a small
  boss); an island on a curved surface sets each vertex to `hit + n * target` along its vertex normal. Target
  1.5 mm. The first pass found heads at 3-4 mm, one ring 26 mm off its face and another at 0.1 mm (a z-fighting
  risk). Rebuild LODs afterwards, since they copy the decals. A lower target for a ring under a bolt head orders
  nothing, since decals do not write depth (`references/decals.md`, "Lay layered decals side by side"). Where two decals must
  overlap, draw order decides which one shows.
  - **Rounding** [HARD, game code and an exported `.mwm`; owner saw "broken glass" wedges up close]: the gap above
    is the design gap. The game stores positions on a grid of about 1 mm per whole metre of the vertex's largest
    coordinate (`pack()` in `scripts/decal_snap.py` reproduces it exactly), and rounds the surface and the decal
    separately. On a 5x5 large turret reaching 6.7 m, 5,550 of 24,330 decal triangles came out under 0.3 mm after
    rounding, 2,390 at or behind their surface: a dome window, underside text, a whole sign. `snap()` left 166,
    all small pieces on 25 mm bevels or in recesses, where the rounding warps the solid parts themselves.
    Subpart scenes round about their own origin, so put a turret subpart's origin near its decals:
    `references/weapons-turrets/vanilla-and-splitting.md`, "Splitting a turret into subpart scenes", step 9.
  - Apply every modifier on a decal object before the export: the snap leaves such an object out, so its decals sink
    in game. `export_scenes.py` stops and names it [HARD, run].
  - What the snap costs: the gap becomes 0.6 mm up to one grid step (up to 6 mm at 6 m; `flush=True` lays sideways faces on the metal), and vertices shift
    sideways about as much as the game's own rounding (1.4 mm against 1.25 mm on a window 4.6 m out), so a round
    decal there shows a slight wobble either way. It records each corner's normal first and restores it as custom
    split normals, since the move tilts small faces by up to 10 degrees.
  - Traps met building it: ray-cast against the evaluated meshes (an unapplied 25 mm bevel modifier changes the
    surface near every edge); skip grid points on a whole metre (6.0 exported as 5.9999999 and took the next scale); re-set custom
    normals only after a real move (unchanged ones drift 0.0002 per rebuild, which fails a rebuild check).
  - **Dips the snap leaves** [HARD, run; owner saw broken seam corners]: `snap()` places corners, and reports a
    triangle already under `KEEP` before rounding as a design fault without moving it. A flat decal face laid
    across a rounded edge (a seam wrapped over a bevel corner) touches the bevel at its corners and passes under
    it between them; Blender showed the body through as white specks. Lift those first: every triangle whose
    lowest `gaps()` sample is under `KEEP` but less than about 1.2 mm under moves out along its normal to 0.9 mm
    (a corner shared by several takes the largest move), then snap. On a gunhouse that was 250 triangles. Deeper
    ones are usually a decal under another part: look at those instead of moving them. The design-fault count
    `snap()` reports is taken before it moves anything; counted again after a snap against the unrounded surface it
    comes out several times higher (42 became 181), since snapped corners sit on the grid in front of the rounded
    surface, not the modelled one. To compare a later edit, count gaps after rounding (`gaps(rb, ...)`).
    `snap(col, lift=True)` chases the design faults as well, standing them off like any broken triangle [HARD, run
    2026-11-29: it cleared the 8 left on a 7.5 m plate and its last build stage]; use it once the faults are known
    to be shallow wraps, not a decal under another part. Run live on a whole collection, `snap()` also moves decals that
    were sound, with or without `lift`, and can break them: one object went from 0 broken triangles to 4 [HARD, run]. To
    seat one decal, put the other objects' vertices back afterwards; the export snaps them itself.
  - **Decals an edit has covered** [HARD, measured on exported `.mwm` files; owner, 2026-12-20: "a few seams on
    the cone disappear under the surface when I get close"]: the snap and its gap count look down from 2.5 mm
    above a decal, so a face raised further than that over it goes unseen: the ray starts below that face and
    finds the old surface. Raising a turret cone's panels left 16 seam triangles 8.6 mm under them and the
    export reported no decal fault; in game the seams showed from afar and vanished close up.
    `scripts/decal_buried.py` looks down from 20 mm instead, and `export_scenes.py` prints its list after every
    export with the last export's count beside it. Look at each spot when the count rises or a spot is on a
    surface you edited: move the decal up with its surface, or cut it away under the part that covers it. Keen's
    own models tuck a few decals under thin parts, so a spot under a kitbashed vanilla part can stay.
    After editing a repeated feature, check every copy: 4 of that cone's 6 notches were wrong, and the only one
    rendered was right.
  - **Diagonal faces over a sharp corner** [HARD, run 2026-11-29]: `snap()` clears a vertex only from a surface
    within about 45 degrees of its normal (`base()` needs a dot above 0.7). A 45-degree decal face over a sharp
    90-degree edge (a bevel piece moved onto a LOD without the bevel) has neither face of the corner inside that,
    so rounding pushed it into the corner, and more passes did not help. Give such faces about 3.5 mm in the design
    where the grid step is 2.9 mm (the game moves the decal and the corner by up to half a step each).
  - **A decal corner right on a joint between two plates can find no surface** [HARD, run]: rounding opens a crack
    there when the plates' own corners don't match, and `snap()` then leaves the corner where rounding put it. Put
    the plates' joint 1 mm or more to the side of the seam's centre and corners.
  - **Faults left on one big flat face far out** [SOFT, one lift reaching past 6 m]: a flat plane rounds to slightly different heights along
    its length. Sweep the plane's height in 0.5 mm steps with `snap()` and keep one that leaves none.
  - **Folds over a convex edge** [HARD, run]: a vertex where decal faces fold (a weld bead's end on a bevel
    crease, a seam over an edge) was cleared only from the surface its averaged normal's ray hit, and on a convex
    edge it rounded onto the other face. Where a fold still leaves a triangle broken after the first pass,
    `snap()` now casts a ray along each face's normal too and clears every surface they find. On one turret model
    that fixed the last 18 broken triangles (10 of them weld-bead ends); those corners now stand about 3 mm off the
    modelled surface instead of 0.6 to 1.25 mm. Folds that were not broken keep the old placement: casting every
    face normal everywhere lifted 13 sound seam corners from 1.0 to 2.5 mm for nothing.
  - **Small decal faces far out** [HARD, run]: at 3 m from the origin the grid is 2.9 mm on every axis, so decal
    rows a few mm apart come out scrambled (a seam tip built in 4 mm rows over a rounded corner broke into
    shards). Keep faces there 15 mm or more across, and follow a curve with rows about 25 mm apart.
  - **Blender-only lift** [HARD, run]: two opaque decals at one stored height draw in mesh order in game but
    z-fight in Blender. Moving the upper one's corners less than half a grid step up (0.4 mm against 2.9 mm) fixes
    Blender while the game rounds them back to the snapped grid points. Check it with `pack()` before and after,
    and run it after the snap each build, since the snap moves them back. It changes only Blender's preview: to
    put one decal over another in game, cut the lower one (`references/decals.md`, "Lay layered decals side by
    side, not stacked").
- **Stripe bands round a cylinder** [HARD, run]: put one decal column on each of the part's own facet angles
  (read them from its outer vertices) at radius + 1.5 mm, so the decal chords stay parallel to the facets. Pick
  a tile count that divides the column count, then set the band height to tile length / the region's aspect
  (Atlas1 hazard stripe 1451x165: 16 tiles on a 1.35 m radius gave a 6 cm band). Inset the region's u range
  about 1% or the tile ends show as vertical lines. Orient each loose face outward yourself
  (`recalc_face_normals` guesses wrong on disconnected quads).
- **Rivets, blocks and holes round a faceted part** [HARD, run; owner]: bolt decals on a drum or cone looked
  uneven and bent over the folds (a flat quad across a fold sank up to 0.9 mm into one facet). Use a strip with a
  repeating feature (`references/atlas-regions/decals-text.md`: "Decals_Atlas_A_01" pieces 59/60; `references/atlas-regions/atlas3-4.md`: "Atlas4" pieces 2/6) and lay one flat quad per facet, its U
  window one feature pitch centred on the facet, so each feature sits mid-facet; set the band's width to
  `chord * piece_height_px / pitch_px` to keep the piece's shape. Lift each fold vertex by
  `DL * (n1 + n2) / (1 + n1·n2)` (it then sits DL off both facets), share it between the two quads and shade
  smooth, so the band reads round on a smoothed part; split a quad where the window passes the piece's end. A
  cone's facets are flat trapezoids, so the same works there. Run the band on under any part that covers it and
  leave out only facets hidden all over [owner: a band stopping short of a part "looks cut and incomplete"]; use
  one facet mask for both sides of a mirrored part so the bands match. A plain tiling band with no feature to
  centre: give each facet `width_px * k / n` px of U (n facets, k whole repeats) so the circle closes without a
  jump, and pick k for the band width you want.
- **Outlines and other flat shapes on a faceted cylinder** [HARD, run: a rounded-rectangle seam round a vent
  group on a 48-sided body]: the facets unroll flat without distortion, so lay the shape out in (s, h), with s
  the distance along the facet chords, then map each point back: facet `j = floor(s / chord)`, lerp between its
  two corners, add h. Put a vertex wherever the band crosses a facet edge (`s = k * chord`), so every quad lies
  on one facet, and lift those fold points by the formula above. Mitre the corners from averaged side normals.
  Every vertex measured 1.50-1.54 mm off the surface.
  On a cone, s measured at one radius is stretched by `r(h) / r_ref` at any other height, so a corner cut drawn at 45
  degrees comes out at 41 at the foot and 49 at the top (radii 1.67 and 1.26 m) [HARD, measured]. Scale s by that ratio
  at each corner before cutting it; a shape small against the cone can measure s at its own height.
- **Mirrored faces** [HARD, rendered 2026-11-29]: to copy a face's decals onto its mirror (the bottom deck of a
  two-sided plate, the far side of a symmetric block), negate the mirrored axis, reverse each face's vertex order,
  keep the UVs, and negate the same axis in each corner's custom normal. Negating alone leaves the face pointing
  inward. With the winding reversed it points out, but the copy is still a mirror image: (U, V, normal) turns
  left-handed, and a TextAtlas "R" copied this way read backwards from outside. Seams, outlines, bolts and other symmetric pieces come out right, and each
  groove shades as the mirror of its original, so the two sides match. Text, signs, arrows and other one-handed art
  read backwards: lay those again on the new face, or reverse U inside the piece's own region (`u = u0 + u1 - u`,
  which also fixes a sign laid mirrored by mistake).
- **Decals on curved surfaces:** split the quad into columns that follow the radius (8 columns for a 0.4 m
  sign on a 1.05 m cylinder) instead of one flat quad, which would float or sink by about 2 cm at the edges.
  Check text direction in a render AND numerically when laying any sign or stencil: verify
  `(u_dir.cross(v_dir)).dot(normal_out) > 0` (right-handed UV tangent frame facing outward); a negative dot means
  the text reads mirrored backwards from outside and needs `u_dir` negated (or `u = u0 + u1 - u`).
- **Circular decals on circular faces (`Atlas3` `#2`, `#4`, `#10`, etc.)** [SOFT, verified on breech caps, chin
  sockets and capacitor drums]: a square quad on a circular face of radius `R` hits the bevel edge at
  `diameter = R * sqrt(2)` (~70%) before transparent corners hang into empty air and trigger overhang design
  faults. Build a 24- to 32-segment circular triangle fan instead, mapping ring point `a = 2*pi*k/N` directly to
  `(um + du * cos(a), vm + dv * sin(a))` inside the region's square UV box (add `rot_deg` to the world basis
  vectors if the piece needs rotation). That cleanly fills 94–96% of a circular face with zero overhang and no
  faceted rim clipping (16 segments still showed visible chords on a 0.66 m cap; 24–32 read round).
- **Flush vanilla `Terminal` keypad screen in a simple beveled deboss** [HARD, inspected on `terminal_panel_cm.TIF`
  and vanilla `Pl_Keypad`]: `terminal_panel_cm.TIF` puts the front blue keypad screen only in the **left half**
  of the sheet (`u = 0.015..0.530, v = 0.052..0.990`, portrait ~146 × 250 mm; the right half is side bevels and
  `v < 0.04` bleeds blue across the bottom edge). When a clean flush keypad is wanted instead of a bulky
  kitbashed 3D keypad frame, carve a simple ~18 mm deep 45°-beveled deboss directly into the armor quad, place
  the `Terminal` quad 1.5 mm off the recessed back wall (`_section_1` + `detector_terminal_1`), and verify
  `u_dir.cross(v_dir).dot(normal_out) > 0` so digits `1 2 3` read left-to-right from outside.
