# bpy recipes for SEUT: Bevels and shading

Part of `references/bpy-recipes.md`, which lists the other parts.

## Bevels and shading

- **Angle-limited bevels and segment counts**: a 12-sided cylinder's side edges meet at exactly 30 degrees, so a
  Bevel with `angle_limit = 30` bevels every side edge and multiplies the triangles. Use 14 or more sides, raise
  the limit, or skip the bevel on small cylinders (barrels, pins, piston bodies). Small hex bosses need no bevel.
  The same trap hits shading: a 30-degree smooth-by-angle marks every side edge of a 12-sided (and a 10-sided,
  36 degrees) cylinder sharp, so barrels and piston rods render faceted [owner]. On round parts, smooth edges
  under 40 degrees, then add a Weighted Normal modifier (`FACE_AREA`, weight 50, `keep_sharp`) and apply it so
  flat caps stay flat while sides and rim bevels read round.
- **Silent bevel collapse from `use_clamp_overlap`** [HARD, run on Blender 5.3; owner saw razor-sharp housing edges]:
  Blender's `Bevel` modifier enables `use_clamp_overlap = True` by default, clamping the bevel across the *whole*
  object to whatever its tightest edge allows. A single `10 mm` shallow pocket, thin louver slat, acute corner fan,
  or non-manifold T-junction on the same mesh silently crushed a `6-8 mm` housing bevel down to `0.0-0.4 mm` with no
  error. Fix non-manifold edges first (`sum(1 for e in bm.edges if not e.is_manifold) == 0`), then use per-edge
  weights (`limit_method = 'WEIGHT'`, edge float layer `'bevel_weight_edge'`) so major outer corners get full housing
  chamfers (`8-16 mm`) while small recesses stay unweighted or lightly weighted. At stage 5, check evaluated shortest
  and 10th-percentile edge lengths on every bevelled mesh against the modifier's requested `width` to catch clamping.
- **Uneven chamfers beside a boolean cut** [HARD, run on Blender 5.3]: the Bevel modifier's `loop_slide` (on by
  default) slides a chamfer's corners along the unbevelled edges a boolean leaves, so one side comes out narrow (an 8
  mm chamfer read 2 mm on one face). Set `loop_slide = False` on parts cut by a boolean: uneven chamfer went from 1.32 m
  of 4.26 to 0 round a hole, and from 1.32 m of 5.26 to 0 round a pocket. A pocket open at the part's edge kept 0.30 m
  either way, so look at that one.
- **Bevels between two materials** [HARD, run on Blender 5.3; owner saw "a ton of facets that are taking the wrong textures"
  in game under a skin]: with the modifier's Material Index at -1, each strip and corner takes one side's material by
  itself, so round one painted plate some edges come out painted and others dark. Slot order makes no difference. Grey
  paint hides it, so render in a bright paint too. Check with `scripts/bevel_borders.py`. To set it yourself:
  1. Add an empty material slot last and set the modifier's `material` to its index, so every new facet is marked.
  2. Rank the materials once for the whole model, paint first, dark metals last.
  3. Apply the bevel. Give each strip the higher ranked of the two plates it lies between, then each corner facet the
     highest ranked of the strips it joins. No facet may stay in the empty slot.
  4. Leave an inside corner between two materials unbevelled: the wall simply ends on the floor [SOFT, one model].
- **Painted stripes over a bevelled edge: bevel first, then cut** [HARD, run on Blender 5.3; owner: "look closer at where
  it wraps around the panel edges"]: a diagonal colour boundary cut before the bevel jogs sideways at every fold it
  crosses (5.7 mm on an 8 mm bevel), because the bevel moves the cut's points straight out along each face. Apply the
  bevel, cut only that plate's faces with `bmesh.ops.bisect_plane` (pass its faces, edges and verts as `geom`), then
  set each face's material by its distance along the stripe's normal. The boundary then stays exactly on its plane.
- **Flat faces next to smoothed bevels** [HARD, owner saw a fake angled shade on a flat slab face in game]: a
  2-segment bevel on a 90-degree edge makes 30-degree steps, so smooth-by-angle 30 smooths them, and the big
  face's vertex normals tilt toward the bevel (measured 20-45 degrees on plates, boxes and drum caps). Apply the
  same Weighted Normal modifier (`FACE_AREA`, weight 100, `keep_sharp`) to every bevelled part, boxes
  included, then run the shading check below.
- **Sharp marks, Booleans and Smooth by Angle** [HARD, run on Blender 5.3; one turret's footplate failed
  `shading_check.py` and keen_check's "Edges under 35 degrees (shaded smooth)" row (70% against Keen's 93%) until
  fixed]:
  - A Bevel modifier copies a bevelled edge's sharp mark onto the two edges where the bevel meets the faces beside
    it. Marking folds with `set_sharp_from_angle(30)` and then bevelling them leaves both sides of every chamfer and
    round hard, though they turn only 15-30 degrees. Before the Bevel, mark sharp only the folds it leaves alone
    (steeper than the smoothing angle, shallower than its `angle_limit`).
  - An EXACT Boolean keeps each cutter face's shading. bmesh faces are flat by default (`smooth=False`), so a
    scripted cutter's faces come out flat with every edge hard, whatever runs after, and `shading_check.py` reports
    them as flat-shaded curved surfaces (98 faces on that footplate). Set `f.smooth = True` on every cutter face.
  - Then add Smooth by Angle after the Bevel and every Boolean, ahead of Weighted Normal:
    `bpy.ops.object.shade_auto_smooth(use_auto_smooth=True, angle=math.radians(35))`. The operator pins it last
    (`use_pin_to_last = True`), behind Weighted Normal, which throws the weighted normals away (4 faces 4.2 degrees
    off), and a pinned modifier ignores a move: set `use_pin_to_last = False`, then
    `bpy.ops.object.modifier_move_to_index`. It keeps the sharp marks made before it. On that turret: 90% of edges
    under 35 degrees smooth, both checks passing, the render unchanged (0.14% of pixels).
- **Shading check** [HARD, run on every part of a large turret; the owner saw each fault below in solid view]:
  run `blender -b <file>.blend --python <skill>/scripts/shading_check.py -- --strict` (also enforced automatically
  by `scripts/export_prep.py` / `scripts/export_scenes.py` before export and reported by `scripts/keen_check.py`).
  On `Main` and non-BS `LOD*` collections (evaluated with modifiers), it checks:
  1. **Missing custom normals**: any smooth mesh (> 6 faces) lacking `WeightedNormal` / custom split normals.
  2. **Flat-shaded curved surfaces**: `>= 4` connected flat faces meeting across shallow `4-34` degree turns (faceted
     drums/cylinders on `Main` or hand-built far LODs). Judged by the normals shown, not the smooth flag.
  3. **Flat-face tilt / soft folds (`Main`)**: flat faces over `0.01 m²` and at least `4 cm` wide (area over longest
     edge) whose corner normals deviate over `3.5` degrees from the face normal, unless they shade a round shape (below).
     These limits are metres whatever the model's size, so a design scaled up can fail where its small twin passes:
     narrow its bevels under 4 cm, or crease them. Look at each face first; one of the kinds found that way was a real
     fault the small model hid.
  4. **Hard facets on a round shape (`Main`)**: 3 or more hard folds in a row, up to 40 degrees each, turning the same way
     between facets of like width.

  **Round shapes stay smooth [owner: the flat facets "everywhere" looked "awful"].** Tires, cones, domes and slot ends pass
  when smooth-shaded: the next facets turn on the same way by folds up to 40 degrees, none is a strip under a quarter of
  the face's width (a bevel or cut), and each corner normal lies between those of the facets meeting there or, where the
  round ends, leans out alike at both ends of the face's edges. So a tire skin of few, uneven triangles lit as the true
  round passes. A long flat side may run into a fine curve (folds up to 16 degrees). Keen shades rounds so: on 18
  vanilla models none had 3 hard folds in a row, and a slot end's last facet takes the flat side's normal, which keeps
  the side flat [HARD, measured].
  So clear a tilt on a round by smoothing the run and giving a flat neighbour its own normal; marking the folds sharp
  fails check 4. Shapes meant to look faceted pass when they turn over 40 degrees a side (hexagon, octagon): the one
  hard-edged band on those 18 is an octagon (`BulkyHydrogenTank`). Where the user asks for a finer faceted shape, set
  `ob["faceted"] = "<their words>"` on that part: checks 2 and 4 then warn.

  **Built from Keen's parts** [HARD, run on a stretched suspension arm]: Keen ships real smears too (a rail end 45 degrees
  off). Ask the user which vanilla model to measure against and whether its faults may stay, then run
  `scripts/vanilla_baseline.py` on its ModSDK FBX and pass the file as `--vanilla` to `shading_check.py` and
  `export_scenes.py`. `Main` parts are matched by object name: a fault no worse than Keen's prints as WARN, for shading
  and for decals the snap leaves; more places, a larger lean or a deeper decal still stops the export (past
  2.5 mm the snap sees no decal: read the export's `DECALS UNDER A SURFACE`).

  Each scene is read with its own depsgraph, so parts in subpart scenes are checked with their modifiers. A check
  of your own does the same (`shading_check.scene_depsgraph(scene)`): the active scene's depsgraph returns other
  scenes' meshes without modifiers and their objects at stale world matrices [HARD, run in Blender 5.3]. After
  applying the check's Weighted Normal fix, run it again: on a dome of quad rings with a few big flat panels,
  weight 100 tilted 10 faces up to 8 degrees and weight 50 passed [SOFT, one model].

  **LOD shading**: apply `shade_smooth` + `set_sharp_from_angle` (`30` degrees on decimated `LOD1`/`LOD2`, `35` degrees
  on 12-sided curved `LOD3`) + `WeightedNormal` (`FACE_AREA`, weight 100, `keep_sharp`) on every non-BS LOD shell
  instead of `EdgeSplit` alone, so LODs keep smooth curves and weighted flat normals matching `Main`. Build stages
  (`BS1..BS3`): frames stay flat-shaded `Construction`; panels and parts taken from `Main` keep its sharp marks
  and get the same `WeightedNormal` (`block-scenes.md`, "Designing the stages").

  To see what the user sees, render their exact view: read the 3D viewport's `region_3d` (`view_location`,
  `view_rotation`, `view_distance`), put a camera at `view_location + view_rotation @ (0, 0, view_distance)`
  and render with Workbench using their `shading.light` and `studio_light`, with cavity and shadows off.
  Faults found and their fixes:
  - **Soft folds**: two wide faces meeting at 10-30 degrees, under the 30 degree bevel and smoothing limits and
    not sharp, shade as one curved gradient and the fold barely shows (corner normals 20-24 degrees off on 2-3 m²
    armour sides). With nothing lying on the fold, lower that part's Bevel `angle_limit` below its folds (9-10
    degrees). Where decals run along the fold, mark it sharp instead
    (`me.set_sharp_from_angle(angle=math.radians(10))`, kept by Weighted Normal's `keep_sharp`): a 2 cm bevel
    on a 20 degree fold drops the surface 2-4 mm under the decal, enough to show it floating.
  - **Wide faces beside thin strips** on a part with no modifiers: 1.8 cm lip strips folding 24 degrees off
    8 cm wide arms pulled the arms 19 degrees off. The Weighted Normal modifier above fixes it; the strips then
    carry the turn as a bevel would.
  - **A narrow groove between wide flat panels** [SOFT, one model]: Weighted Normal (face area, weight 100) pulled
    the groove's edge faces about 12.6 degrees (a flat-face tilt). Mark only the groove-to-panel edges sharp;
    marking every edge sharp turns the groove into facets.
  - **A lofted part whose base follows the shapes under it** (a ridge lofted over a drum, the gap behind a cone
    and the cone): with a fixed top width its sides twist between sections, and a base that narrows toward the
    nose twists them more; smooth shading turns each twist into streaks. Make each side one flat plane running
    down to a flat base buried below everything under it, place sections only on the profile's corners, and
    narrow a nose with a flat facet (a vertical plane across each lower front corner) instead of a taper; check
    the facet's crease stays clear of the surface it crosses. The rebuilt ridge went from 740 to 296 triangles.
  - **Zero-area faces from a convex hull cut with `bisect_plane`**: near-coincident cuts left 26 on an 80-face
    hull, and one threw a neighbour's normals 54 degrees off. Run
    `bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)` after the cuts.
- **A cut into a low-poly round part** [HARD, run on Blender 4.5; owner saw "funky surface issues" round a trough
  cut into a 32-sided cone]: the boolean leaves uneven pieces of the round surface, and smooth or area-weighted
  normals shade them in streaks (Weighted Normal at weight 100 snaps each vertex to its largest face). Give that
  part true normals instead. Sort its faces into round surface, cut surface and flat ends, and mark the edges
  between sorts sharp. Set each round-surface corner to the analytic normal, `normalize(radial - dr/da * axis)`
  (radial from the part's axis, `dr/da` the profile's slope), each corner on a cylindrical cut to its normal
  round the cut's axis, and the rest to their current `me.corner_normals`; then `me.normals_split_custom_set()`.
  The Bevel modifier drops custom normals, with or without `harden_normals` (10-16 of 2,096 corners kept), and
  Weighted Normal replaces them. So bevel that part in the mesh first (`bmesh.ops.bevel` on edges over 30
  degrees, leaving the cut's lip crisp) and leave both modifiers off it. Custom normals survive a
  `bm.from_mesh` / `bm.to_mesh` round trip.
- **Custom normals are stored once per smooth fan** [HARD, Blender 4.5.10]: corners that meet across an edge
  not marked sharp share one stored normal, so `normals_split_custom_set()` blends corners you set to
  different normals. Setting a 150 mm slope flat without splitting its edges left the result changing on every
  rerun. Before the call, mark sharp (`e.smooth = False` in bmesh, then `bm.to_mesh`) every edge whose two
  faces' wanted normals differ at either end. Stored normals come back about 1e-3 off, so compare with a 2e-3
  tolerance, or a rerun reports changes that are not there.
- **Matching vanilla shading** [HARD, measured on one newer large-grid vanilla model before any change, then run
  over a block built on it; not yet seen in game]: use it where built parts sit beside kitbashed vanilla ones and
  must shade like them. Keen's normals there smooth every edge up to 60 degrees, most up to 70, and keep 90-degree
  corners hard; large faces dominate the shared normal, so a large flat face stays flat and the bevel beside it
  shades round. Many of Keen's normals are blends no rule rebuilds exactly. Share of Keen's corners each weighting
  rebuilt within 2 / 6 degrees: face area 36 / 74%, area squared 72 / 84, area cubed 78 / 87, largest face only
  83 / 83, flat-region area cubed 81 / 86 (95% of Keen's flat corners kept flat). Material boundaries made no
  difference. The rule that came closest, per corner:
  - Smooth across edges under 65 degrees; mark every edge over it sharp first (bullet above).
  - Group faces into flat regions (joined edge to edge within 0.5 degree) and weight each face by its region's area
    cubed, a region counting once at each corner. With plain area cubed, a bevel tinted the narrow strip of a large
    flat top beside it into a dark wedge; the region gives the strip the whole top's weight.
  - Join corners by position (rounded to 0.1 mm), not by vertex, so faces split apart in the mesh shade as one.
  - Leave decal faces out: they keep their normals and add no weight.
  - Keen's blends do not survive stretching [HARD, owner saw it]: a vanilla top face stretched to a 12.5 m deck kept
    Keen's corners, which lean 45 degrees into the bevels, and the whole deck shaded as one slope. Run the shading check
    on a kitbashed mesh you scaled or extended, and give its large flat faces (and the bevel corners in their fans)
    the area-weighted rule instead of Keen's normals.
  - Tell a shading fault from a rounded edge before fixing it [HARD, measured]: a check for corners far off their
    face normal also flags every intended rounded edge. Set the flagged corners flat, render the same views, diff
    them and revert the file. A rounded edge shows as a thin line along the edge; a fault shows as a patch across a
    face. On a 12.5 m base, 217 corners up to 90 degrees off were all rounded rail edges or hidden behind other
    parts. A corner that changes no pixel in any view is not worth fixing.
  - Kitbashed vanilla parts keep Keen's normals ("Built from Keen's parts" above gets them past the check). On a
    vanilla mesh you extended, keep every corner whose normal is more than 0.5 degrees off its face normal (Keen's
    shading) and recompute the flat ones; where a recomputed corner's smooth fan reaches a kept corner, take the kept
    normal nearest the rule's, so new and vanilla faces join without a shading seam (674 such seams on the block
    before this step).

  Then `use_smooth = True` on every face and `me.normals_split_custom_set()`, after the last Bevel or Weighted
  Normal modifier is applied (both replace custom normals, above). A rerun changes nothing. Afterwards seams over
  15 degrees remained only on tiny faces (small chamfers where two trims meet) and in the vanilla model itself.
- **Edge-only wear**, only when the user asks for wear (`references/design-detailing.md`, "Edge wear only when the user asks"):
  `md = ob.modifiers.new('bev','BEVEL'); md.material = 1`, then give the mesh the slots
  `[PaintedMetal_Darker, PaintedMetalScratched_Darker]` so only the bevel faces get scratches. For meshes that
  are already bevelled, set `material_index = 1` on faces where `area / longest edge < 0.03`.
  On painted metal, `PaintedMetalScratched_Colorable` shows bare metal through the paint [HARD, shader and textures read;
  owner saw it in game on 17 mm bevel strips]: its ADD is flat (colour mask 1 everywhere), but paint is also cut by
  metalness, scaled down above 0.4 and to zero at 0.7 unless an armor skin sets `MetalnessColorable`, and about 35% of
  the texels in SEUT's scratched colour map sit at 0.7 or more. A part that shows no wear probably carries the clean
  textures that SEUT's importer or Keen's library swap in for Scratched names (`vanilla-materials.md`, "Where Keen's SDK
  library differs from SEUT's").
  Taking such strips out again: a script that finds bevels by their Scratched material stops finding them, and the flat
  faces beside them go soft. Mark bevel faces with their own flag (a bmesh int layer) instead.
