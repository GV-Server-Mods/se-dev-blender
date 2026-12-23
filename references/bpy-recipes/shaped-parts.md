# bpy recipes for SEUT: Shaped parts and booleans

Part of `references/bpy-recipes.md`, which lists the other parts.

## Shaped parts and booleans

First used on the gatling turret [HARD]; each item carries its own tag.

- **Profile prism:** build a 2D outline (rounded rectangle, clevis tab = base edge plus a half circle around
  the pin, U cradle = rectangle with an arc cut) and extrude it with a local frame matrix whose X and Y span the
  outline's plane: `M = Matrix((ex, ey, ex.cross(ey))).transposed().to_4x4(); M.translation = origin`. A pad
  "parallel to a sloped face" uses `ex` = the slope direction and `ey` = the world axis along the face.
  Triangulate the caps of concave outlines (`bmesh.ops.triangulate`) before export. Call `f.normal_update()`
  on a new face first [HARD, seen on a muzzle brake]: triangulate projects the ngon along its normal, and a face
  without one came out filled across its concave side (the slots' round ends closed over in game).
- **Booleans:** cut pockets into the *unbevelled* solid first, then bevel; an exact boolean on an already
  bevelled mesh produced stray geometry. A feature that pokes through the far side of a plate shows as a dark
  slot there: ray-cast from the camera (`scene.ray_cast`, with helper objects hidden) to find which object it is.
  Hide the cutters too (`hide_viewport = True`, then update the view layer; the cut stays): a ray stops on a cutter shown
  as wire, and stepping past that hit skips the cut face lying in the same plane, which reads as a hole [HARD, run].
  Two cutters that share a plane left six zero-area faces in a cone [HARD, run]: cut a stepped pocket with one
  lofted cutter, and keep a part that fills the pocket (a lamp shroud) 2 mm off the cutter's faces, so no two
  faces coincide. The exact solver wants the target to be one closed shell [HARD, run]: cut the solid first,
  then join loose extras that only touch it (brows, lips, fins) afterwards.
  **Solids inside one EXACT operand must not overlap or share a wall while Self Intersection is off** [HARD, run on
  Blender 5.3]: a union whose operand held two overlapping pads returned an empty mesh every time (60 of 60 runs), two
  pads sharing a wall in 28 of 60, with no error. `use_self = True`, a 1 mm slit between them, or one prism bevelled with
  `bmesh.ops.bevel` all came out closed.
  **A cutter with no UVs gives the cut walls zero-area UVs** [HARD, counted on a port cut into a vanilla model]:
  the walls are built from the cutter's faces and take its UVs, so with none they collapse to one point, which risks
  E032 and the game crash (`references/silent-failures.md`, "UV-less or all-at-(0,0) UVs crash the game"). Unwrap the cutter before the cut, or fix the walls after it. Walls hidden
  behind a part fitted into the hole (a kitbashed port) can go: delete the faces whose vertices all lie on the cutter
  (`BVHTree.find_nearest` against the cutter, within a small tolerance such as 0.1 mm). UV the rest. Decal meshes are open, so
  cut them with `use_hole_tolerant = True`.
- **Material indices through bmesh** [HARD, run: every face of a multi-material part came out index 0]:
  `bm.to_mesh(me)` clamps each face's `material_index` to the mesh's slot count, so a mesh with no slots yet
  loses them all. Append the materials to `me.materials` before `to_mesh`. Joining bmeshes through a temporary
  mesh has the same trap: record each face's index before the round trip and set it again after.
- **Moving vertices of a textured part** [HARD, run; the owner saw the broken texture]: UVs stay on the
  corners, so a stretched face stretches its texture. Record each face's corners and UVs before the move. A face
  whose corners all moved by one offset keeps its UVs; a stretched face gets an affine fit of its old UVs in its
  own plane, so the texel size stays:

  ```python
  # P: a face's corners before the move, U: their uvs, Q: its corners after (numpy arrays, one row per corner)
  n = sum(np.cross(a, b) for a, b in zip(P, np.roll(P, -1, 0))); n /= np.linalg.norm(n)   # Newell normal
  e = max((b - a for a, b in zip(P, np.roll(P, -1, 0))), key=np.linalg.norm)               # longest edge
  t1 = e - n * (e @ n); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1); c = P.mean(0)
  A = np.linalg.lstsq(np.c_[(P - c) @ t1, (P - c) @ t2, np.ones(len(P))], U, rcond=None)[0]
  new_uvs = np.c_[(Q - c) @ t1, (Q - c) @ t2, np.ones(len(Q))] @ A
  ```

  Fit in the face's plane, never u and v on x, y, z and 1: a flat face's corners give that fit no data along its
  normal, so the coefficient there is noise (worst on small faces far from the origin), and any move off the old
  plane multiplies it. A 5.3 cm lift threw a handwheel's UVs out to 1e5 and slid a pipe's texture along it.
- **UVs on round painted shells** [HARD, owner saw hard skin seams in game]: box projection switches axis every
  90 degrees round a cylinder or dome, so a paint skin (camouflage) breaks in four vertical seams. Map the shell
  cylindrically instead: `u = theta * R * upm`, with `theta = atan2(x, -y)` so the one wrap seam sits at the
  back; `v = z * upm` on the wall and `v = z_dome_start + R * asin((z - z_dome_start) / R) * upm` (arc length)
  on the dome, so wall and dome join without a step. Per face, add `2*pi` to negative angles when the face
  straddles the wrap. Map only faces whose normal is within 60 degrees of radial; leave pocket walls on box
  UVs. A pole vertex gets each triangle's average angle, which leaves a tiny pinch at the very top. Check by
  listing edges between faces under 15 degrees apart whose two UVs differ; only the back seam should remain.
- **Custom lengthwise UVs on lofted barrels/blades & planar sloped tips** [HARD, seen on notched barrel tips]:
  a custom UV helper that maps `(co.y, r)` along a Y-axis barrel collapses any perpendicular end cap (`Y = const`)
  into a zero-width 1D UV line, causing vertical dark streaks on flat step/muzzle faces. Always branch
  `is_cap = abs(f.normal.y) > 0.72` and project caps in the local `(tang, radial)` plane. On stepped or notched
  sloped tips, keep cross-section widths constant across the sloped nose so every side and slope quad stays
  mathematically planar (simultaneous width taper + radial drop twists side quads into visible diagonal
  triangulation creases), split multi-point flat step caps into quads, and set `WeightedNormal.weight = 100`
  so flat beveled noses shade dead-flat.
- **Axis-aligned circular cutouts into curved cylinders** [SOFT, verified on a 1.25 m cylindrical drum]: to bore
  a clean circular recess facing straight along `±Y` or `±X` into a curved cylinder without boolean artifacts or
  cylindrical shading pinches, split a rectangular wall patch around the opening so its outer perimeter has `N`
  verts (e.g. 28), project a **uniform equal-angle** circle (`ang0 + 2*pi*k/N` — never rectangle-corner angles,
  which leave flat chords at 45°) onto the exact cylinder equation `y = ym - sqrt(R² - x²)`, bridge the outer
  quad collar in the hull material, and extrude the circle straight inward to a flat back plate in the darker
  interior material with a light bevel weight (`~3.5 mm`) on the mouth and back rims only.
- **Triangle budget** [HARD, measured on a large turret]: the first full detail pass reached about 74,000
  triangles, almost all from over-segmented round parts. Segment counts that still read smooth at play distance:
  48 around a 2 m radome (14 rows in its cap), 64 for 2.7 m turned rings, 40 for 0.5-1 m rings and drums, 28-32
  for 0.5 m cylinders, 12-16 for barrels, pins and tubes under 0.15 m, 8 for hoses. That pass brought it to
  about 43,600 with no visible faceting. Count early (sum `len(p.vertices) - 2` over polygons per object).
  Halving a finished revolved part [HARD, run]: find its segment angles about its own axis, then
  `bmesh.ops.dissolve_edges(use_verts=True)` on the meridian edges at every second angle; the profile is kept
  and flat decal faces stay planar. 64 to 32 on 1.1-1.3 m rings read fine; 40 to 20 on a 0.45 m mantlet
  showed corners close up, where the manual-control camera looks at it [owner], and was undone by
  `subdivide_edges(cuts=1)` on the ring edges plus pushing each new vertex back out to its neighbours' radius.
  Smoothing hides facets on the surface, not on the outline, so judge the silhouette at the distance players
  actually see the part from.
  Halving a finished tube along its length [HARD, run; hoses 11,600 to 6,300 triangles with no visible change]:
  find the closed edge loops round it, chain neighbouring loops along each tube, and dissolve every second loop
  (`dissolve_edges(use_verts=True)`), keeping each tube's end loops and any loop with a crease across it. Test the
  crease on the corner normals of the two faces beside each loop edge, not on vertex smoothness: a faceted 12-sided
  tube has no smooth vertex at all. Restore each kept corner's normal from the old corner of its vertex whose face
  pointed most the same way (carry the old vertex index in an int layer through bmesh).
- **Many small cuts:** an exact boolean that slotted six small turned tubes at once collapsed them to fragments
  (two tries). Build such features by construction instead: a slotted tube is a base ring, partial tube
  sections (wall rings swept over an angle range, capped at both ends) and an end ring. Build each copy from a
  base pattern rotated by its position angle so a cluster stays radially symmetric [owner].
- **Buried faces** [HARD, took a turret from 43,600 to 39,000 triangles with no visible change]: a face is
  hidden when all its corners and its centre, nudged 0.5 mm along its normal, lie inside another closed solid.
  Split every mesh into connected islands in world space and keep only closed ones (every edge has two faces) that
  don't cross themselves (`tree.overlap(tree)` finds no pair of faces sharing no corner): inside an overlap the test cuts
  faces in plain view, and a plate offset deeper than its corner radius folds that way [HARD, run];
  build a `BVHTree.FromBMesh` per island and test points by ray parity in two directions (an odd hit count
  both times means inside). Compare only against solids of the same moving part, so no rotation can reveal a
  deleted face, and skip decals, glass, screens and vanilla parts. Always skip the interaction highlight meshes,
  even when you do cull vanilla parts: every mesh an empty's `seut.highlight_objects` or `highlight` property
  names (split on `;`) and every `*_section_*` mesh. The game outlines whatever faces such a mesh has left
  [HARD, measured: a cull cut 694 of a sunk vanilla conveyor port's 750 faces; SOFT: the cut outline itself,
  not seen in game]. Keep them as solids that hide other faces. Do a dry run listing counts per object, then
  delete the faces plus loose edges and verts, and render the busiest areas to check for holes. The biggest
  wins are ends of rods and tubes inside housings, bands and straps sunk into the part they wrap, and shell
  rims inside the plate they sit on. Two follow-ups [HARD, run]: a cross-part version (a face goes only if it
  stays inside the other part's solids at every relative angle, sampled in 5-15 degree steps about each pivot)
  found almost nothing on a turret, because hidden space between moving parts is usually a cavity, not a solid.
  Sealed cavities (the hollow under a turntable, closed by a ring and a lid) need explicit bounds: delete faces
  wholly inside the cavity, plus walls and caps that face only into it, and flat faces covered by a part
  sitting on them (a ring gear's top and bottom). Re-check flat-face normals afterwards.
  The all-corners test is strict: on a second turret it cut 6,650 triangles against 15,800 estimated from part
  overlaps, so budget with the dry run, not the estimate. Check decals afterwards by listing decal triangles that
  have no surface under them before and after the cut; test the new ones for being inside a solid in the checkpoint,
  since after the cut the overlapping solids are open and every inside test fails [HARD, run: 359 such decal
  triangles lay inside a closed gunhouse shell, never seen].
  Faces inside open parts (no closed solid) need a visibility test instead [HARD, run]. A ray test (no ray from the
  face escapes) is only a candidate list: its rays stop on the back of faces, which the game does not draw, so a
  player sees through a single-sided panel from behind. On a base, 211 of its 1,244 candidates were visible, and
  a cut that trusted it opened strips along the frames. Filter with face-ID renders: draw every face into one temp
  mesh in a flat colour that encodes its index (Workbench, `light = "FLAT"`, `color_type = "VERTEX"`, back faces
  culled, Standard view transform, a FLOAT_COLOR attribute holding the linear value of each sRGB byte), render
  1,000+ views round the part plus close views a player could have, and cut only faces whose ID never appears.
  Traps: `render.opengl` takes anti-aliasing from `preferences.system.viewport_aa`, not the scene, and blended
  edge pixels decode as other faces' IDs, so set it `"OFF"` for the run and restore it; load one image and
  `reload()` it per render (loading and removing one per render crashed Blender 4.5.10 after about 1,400);
  material-preview renders made right after opening a file differ while shaders compile, so render a warm-up set
  before a before/after comparison. A never-seen face may be a duplicate lying level with another face, which the
  game shows as flicker: cutting it is a fix, and it shows in the before/after diff as thin triangles.
  The inside test misses **flush joints** [HARD, owner saw z-fighting in game]: a cross beam whose ends stop
  exactly at a long beam's outer face leaves its end cap and end chamfers in the same plane as the long beam's
  faces, facing the same way, and they flicker. Find them with a `BVHTree.find_nearest_range(centre, 0.0015)`
  pass that lists non-adjacent faces whose normals agree (`dot > 0.95`), then delete the buried member's copies
  (its end cap and chamfers; the joined beam's end cap if it is buried in the other). Faces pressed against
  another part with opposite normals (a tie under a box) are hidden too and can go, but the inside test keeps a flat end
  whose rim lies on the other solid's edge (36 of 36 [HARD, run]). Delete one only if every probe lies on the
  partner and the partner is solid behind it; open air there means a thin wall seen from both sides.
  **Whole-model z-fight scan** [HARD, run on a turret]: merge every Main mesh of every scene in its assembled
  rest pose into one BVH and search at 0.3 mm (1.2 mm flags every decal over its surface and every bolt over
  its ring, which are layered on purpose). Typical finds and fixes: barrel back caps on a rotor face and
  bearing caps flush with a leg (cut the caps); doubled faces inside one object (keep the larger); a black
  floor on the floor of its socket (lift it 1 mm); thin strap plates modelled on the side faces of the bands they
  hold (slide each plate 2 mm out); a shell's flat bottom repeating the ceiling of a notch in the plate below it (cut the shell's copy); a ring
  round a drum built as a closed cylinder, its end disc in the drum's end face [owner saw it flicker] (build the
  ring as an outer wall and two end faces, open on the inside where the drum fills it, its vertices on the drum's
  angles); a frame lining a recess in the recess walls' own planes (set the lining 2 mm into the opening).
  **Scan rules that keep false finds out** [HARD, a turret, 2026-12-02; owner saw the flush hinge ends in game]:
  - Probe each triangle's centre and points 15% in from its corners, not the face's vertex average: a concave
    n-gon's average lies in its hole (a 14-sided deck ring "covered" the deck plate inside it).
  - Count a probe only where it lies straight over the other face (the offset to the nearest point runs along
    that face's normal). Faces side by side across a small gap cannot fight.
  - Normals within about 3.6 degrees (`dot > 0.998`): faces further apart touch in a band under 5 mm wide.
  - Skip decal over decal: decals write no depth, so draw order decides (`references/decals.md`, "Lay layered decals side by side"). A
    pass that deleted "doubled" decal faces removed every pointed T-join tip lying on its cross seam.
  - Scan the game-rounded positions too (`decal_snap.pack`): 3.7 m from the origin, faces level in Blender read
    0.5 mm apart, and faces 4-8 mm apart round to within 0.3 mm.
  **Fixing a flush pair** [HARD, same turret]: the scan reports and a script deletes only exact duplicates (a face
  another covers completely, same material); fix every other find by hand, one at a time, after looking at it
  [owner, 2026-12-02: a bulk mover moved the wrong part and cut weld decals twice]. Checkpoint the .blend first.
  Find the part that really overlaps and fix that one: a strut's side moved out cut 14 weld triangles, where the
  real overlap was its toe dipping 6 mm into the box below (lift the toe onto the box top). Where moving a face is
  the fix, move the smaller face, with every face of its welded island in that plane, to 1.5 mm plus one grid step
  plus 0.5 mm clear of the other, on the side it is already on. A level face (an offset under 0.05 mm, printed as
  -0.00) stands out, unless that leaves the bounding box; reading -0.00 as a side sank one half of a symmetric
  part. Moving 1 mm at a time against a 1.5 mm check ratchets a part into its neighbour. Then check the decal
  snap's design faults (`export_prep.prepare()` prints them; revert after): a new one means the fix cut a weld or
  decal traced along the face, so restore the checkpoint and fix the real overlap. Rebuild the LODs afterwards:
  they are copies of the Main meshes.
  **A flat plate tangent to a faceted round** lies within 2 mm of its first facet. Moving the plate back changes the
  look: sink the facet's covered patch instead (`bmesh.ops.inset_individual(thickness=0.004, depth=-0.003)`), mark its rim
  sharp, then cull it [SOFT, one model].
  **Nudge rather than cut when in doubt** [owner saw both mistakes in game]: cutting a radome's window walls
  because a frame sat on them let players see the sky through the gap at an angle, and cutting a brace's end
  chamfers left a broken corner where the brace stuck out past the beam it joined. Only cut a face that is
  covered from every angle; otherwise move the copy that should win 0.7-1 mm in front along its normal (a
  window frame's inner edges into the opening, a brace's ends 1 mm back behind the beam face). Render the
  spot from grazing angles before export.
  **A cover is not a nudge** [HARD, owner saw z-fighting in game]: a cap laid over a beam 2 mm above it, with the
  beam running 6-15 cm on underneath, flickered in a jagged band seen from a few metres away, and a 0.3 mm scan
  does not flag a 2 mm gap. End the covered part just under the cover's edge: move its end vertices out to the
  cover's own end at each point of the profile, plus about 2 mm under the cover's bevelled lip. Check it with
  rays at 1 mm steps along the joint from several angles: what is left should be a 1-3 mm sliver where the lip
  crosses the beam at an angle. Sinking a part with a plain shift also pushes its downward- and inward-facing
  lips out past the cover; check those faces too.
