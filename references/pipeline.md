# Pipeline: stage order and the source of truth

The order of a whole block build, from design doc to icon, and how an agent that models through scripts keeps one
source of truth. The how of each stage is in the file it points to. Tags as in SKILL.md.

## Contents
- Stage order
- Builders, editors and the freeze
- Telling the user where the job stands

## Stage order

Each stage ends at a **gate**: the user signs it off from renders (`design-detailing.md`, "Workflow" step 2).
A gate **locks** what later stages build on, so going back past it redoes their work. A plain armour block
needs only stages 1, 2 and 7 to 13.

1. **Design doc.** Done when the user confirms intent, size, mount faces, parts table, decal table, the
   interaction points (terminals, inventories, keypads, conveyor ports) with the fixed part that carries each,
   and the gates (`design-detailing.md`, "Workflow").
2. **Blockout.** Done when the silhouette check passes, the critic finds nothing high, and the user signs the
   silhouette off at the reference's angle and in orthographic views (`measured-modelling.md`,
   `reference-images.md`). Locks proportions and pivots; going back moves every detail on the moved parts.
3. **Kitbash check.** Each part marked vanilla or custom (`kitbash.md`).
4. **Detail, one part group at a time** (`design-detailing.md`, `hard-surface.md`). Locks shapes and bevels.
   Bevels stay live modifiers until stage 10 applies them (rule 4 under "Builders, editors and the freeze").
   Each interaction point's mesh is built with the part that carries it, as its own object with its detector
   (`references/interaction-highlights/build-steps.md`, "Build steps", step 1).
5. **Shading check.** Run `scripts/shading_check.py` (`--strict`). Done when it passes with zero faults across
   `Main` (no flat-face tilt / soft fold > 3.5 degrees, no flat-shaded or hard-faceted round shape, every smooth mesh
   carrying weighted/custom normals; `references/bpy-recipes/bevels-shading.md`, "Shading check"), no `Bevel` modifier is
   silently clamped by `use_clamp_overlap`, and `scripts/keen_check.py` reports no WARN the user has not accepted
   (`references/keen-style.md`, "Checking a model"). Some fixes add or move geometry, so this comes before decals.
   **The user decides what a failed check may keep [owner].** Fix each fault and WARN, or list it for the user with
   what the fix changes in the look (a before and after of that part), and ask. Another model with the same fault
   (the part's source file, an older or unfinished block, a kitbashed vanilla part) is a fact for that question,
   never a reason to keep the fault by yourself: the user called that an "excuse ... how about you ask me?" and said
   "don't assume anything on another block overrides the skill, ask me". Faults the model had before your task count the
   same: never keep a list of known findings to skip, in your own script or a wrapper round the export (eight
   shading faults rode through several exports of one turret that way; the user: "stop using was already there on
   an old model, that doesn't mean it was made right"). Once the user has named the vanilla model a part came from and
   said its faults may stay, `--vanilla` lets through what is no worse than Keen's and stops the rest; give them its
   WARN lines (`references/bpy-recipes/bevels-shading.md`, "Shading check"). A line that starts "NOTHING CHECKED" is a
   failure, not a pass: the file has no mesh in a SEUT collection, or Blender started without SEUT
   (`--factory-startup`). Before calling a finding intended, read what the check measures in its script, so the reason
   you give is the check's own.
6. **Triangle trim of the parts that will carry decals** (`references/bpy-recipes/shaped-parts.md`, "Triangle budget"). Decals are laid
   onto the surface, so cutting segments or bevel steps under them afterwards means laying them again. To find
   which heavy parts carry decals, count decal vertices within 6 mm of each part (`BVHTree.find_nearest`)
   [HARD, run]. Parts with none (hoses, handles, pipes, fittings) wait for stage 10.
7. **Decal pass and pre-freeze flat-feature audit**, one decal group at a time from a contact sheet (`references/decals.md`).
   Before moving to stage 8, audit every non-silhouette 3D feature proud or recessed by `<= 2 cm` (thin slabs, bezels,
   inlays, backing pads, tiny slats) and list them with tri counts so the user can choose which to demote to decals or
   seams while builders are still live (`references/design-detailing.md`, "Small raised hatches and plates can be decals").
   Re-run `scripts/keen_check.py` before freezing.
8. **Freeze** (next section). Locks every shape: a change after this is hand work, done by editors.
9. **Split into subpart scenes** if anything moves (`weapons-turrets.md`, `doors-subparts.md`).
10. **LODs, buried-face cull, build stages** (`block-scenes.md`; `references/bpy-recipes/shaped-parts.md`, "Buried faces";
    `references/bpy-recipes/moving-parts.md`, "Moving parts between .blend files, LODs from script"). Apply the modifiers first: the cull reads the final surface.
    Trim the parts without decals here too. Every LOD keeps every material of Main. After any geometry edit, run
    the whole order again [HARD, a turret, 2026-12-02: each step caught a fault the one before it left]:
    1. Buried-face cull, then the whole-model z-fight scan until it is clean. The scan reports; delete exact
       duplicate faces by script and fix every other find by hand (`references/bpy-recipes/shaped-parts.md`, "Whole-model z-fight scan"
       and "Fixing a flush pair").
    2. Seam ends: every free decal seam end square, as Keen ends them (`references/atlas-regions/seams.md`, "Joins and ends").
    3. LODs and build stages, rebuilt from Main. Give every non-BS LOD shell `shade_smooth` + `set_sharp_from_angle`
       + `WeightedNormal` (`FACE_AREA`, weight 100, `keep_sharp`) — not `EdgeSplit` alone — and smooth curved bodies
       on hand-built far LODs (`LOD3`). Verify with `scripts/shading_check.py` (enforced by `export_scenes.py`).
    The .blend keeps its faces as modelled: triangles, degenerate faces and the decal snap happen in memory at
    export (stage 12), so they can never be stale or make the file hard to edit.
11. **Collision, mountpoints, mirroring, interaction points** (`modeling-rules.md`, `interaction-highlights.md`).
    Interaction points are done when each detector covers its whole mesh (`errors.md`, "Pre-export checklist", item 4a),
    each conveyor detector sits inside the block cell whose face carries the port, offset from that cell's centre
    toward the neighbour (`interaction-highlights.md`, "Conveyor connection points"; `errors.md` item 4b), and every detector is on a fixed part (`turret-design.md`).
12. **Export and in-game test** (SKILL.md steps 7 and 8, `references/export-and-test.md`, `errors.md`). `scripts/export_scenes.py` in a fresh
    background Blender: in memory, every face split into triangles (the exporter splits some wrong), degenerate
    faces dropped (one zero normal darkens a whole material), the decal snap on Main, every LOD and every
    build stage, degenerate faces dropped again; then its checks, the export, and the readback: no face of any model or LOD
    missing. Done when the user has loaded it in game
    and aimed at every interaction point up to the rim of its mesh: the outline shows, the terminal or inventory
    opens, and a conveyor placed against each port connects.
13. **Icon**: full colour (vanilla Warfare III style) unless the user prefers another style — SE Icon Studio first, then `scripts/icon_render_bg.py` in a background Blender when it fails or the block needs Blender (`references/bpy-recipes/icons.md`, "Icons").
14. **Publish** to the Workshop (`setup.md`, "Publishing to the Workshop").

## Builders, editors and the freeze

Through the MCP every change is a script, and scripts come in two kinds:

- A **builder** makes a part from nothing, from a table of numbers, and replaces whatever was there. While a part
  has a builder, the builder is that part's source of truth.
- An **editor** reads the part as it is in the .blend and changes it in place, as a tool used by hand would:
  delete these faces, mark these edges sharp, lay decals onto this surface, run a check. What editors make lives
  in the .blend, which is then the source of truth.

One part gets one source. An editor's change to a built part is lost at the next rebuild, and copying the fix
into the builder afterwards leaves two copies that drift apart [HARD, a large turret: in-place fixes mirrored
into builders that had not been rebuilt for many rounds; owner: "this two sources of truth thing hurts my head"].

Builders suit an agent while the shape is still changing: a script says what a part is and why, survives a
context compaction, diffs in git (a .blend is binary), and moves a part and everything on it from one number.
They stay worth it only under four rules:

1. **One builder per part** (or mirrored pair), rerunnable on its own, that also lays that part's decals again.
   One long build of the whole block, whose steps reset each other when run out of order, stops being run and
   then stops matching the file [HARD, same turret].
2. **Fixes go into the builder**, then rebuild that part. The built mesh is output, never edited.
3. **Drift check at every gate**: build each part into a fresh bmesh in the object's local space and compare it
   with the saved mesh. [HARD, run: matched its saved part, and flagged a 1 cm shift.]

   ```python
   def drift(me, bm, tol=1e-5):         # True when the builder still makes the saved mesh
       key = lambda co: tuple(round(c / tol) for c in co)
       return len(bm.faces) == len(me.polygons) and \
           sorted(key(v.co) for v in bm.verts) == sorted(key(v.co) for v in me.vertices)
   ```

   For the whole model, `scripts/rebuild_check.py` runs the full rebuild on a copy in a background Blender and
   compares every object with the saved file (shape, materials, modifiers, sharp edges, UVs), leaving the user's
   open file untouched. [HARD, run on a large turret: 177 of 183 objects matched; it found a fix made only in the
   .blend and decals left off a surface that an edit had moved.] The rebuild must also repeat: run the check
   several times with `PYTHONHASHSEED` set to different values (each run is a fresh Blender session), and every
   run must match the saved file. Two things broke that on the same turret [HARD, run]:
   - A builder that ray-casts against the scene (laying decals onto surfaces) saw its own previous output and
     parts not yet rebuilt. Build what it tests against first, and delete its old output before it runs.
   - `bmesh.ops.bevel` made the same faces in a different order in each session, and seam strips laid along the
     faces followed that order (tips moved up to 1.5 mm). Sort the faces by position before writing the mesh:
     `rank = {f: i for i, f in enumerate(sorted(bm.faces, key=key))}`, then `bm.faces.sort(key=lambda f:
     rank[f])` (the sort key must return a number).

   Build geometry lists for bmesh operators with `list(dict.fromkeys(...))`, not through a set: a set of mesh
   elements is ordered by memory address [SOFT: seen on a second turret, where three builds of unchanged code gave
   4,692, 4,688 and 4,690 triangles on one part until sets passed to `dissolve_limit`, `remove_doubles`,
   `bisect_plane` and `split_edges` became ordered lists]. Triangle counts that drift between runs of the same
   code are the sign, and checks diffed between two builds then show changes no edit made.
4. **Freeze at stage 8 at the latest**: save a checkpoint (commit the .blend) and write in the build log that the
   builders are retired. From then on, editors only. A new part made later by code is built once into the
   .blend; the old builders are never rerun over it. Bevels and other modifiers stay live until stage 10, which
   applies them for the cull and LODs; a finish pass rerun over applied bevels would bevel them twice.

Freeze earlier when the builders cannot keep rules 1 to 3, and ask the user first: a freeze trades cheap
changes by number for one simple source. Scripts that only read or edit the current model (decal layers, a
finish pass that sets materials, bevels and normals, clearance checks, renders) keep working after the freeze.
An edit that moves a surface lays that surface's decals again in the same step [HARD, run: a cleanup that moved
a bevelled surface left its seam decals up to 14 mm off it].

## Telling the user where the job stands

Many users have never modelled in 3D, and the order gets lost over a long chat, for them and for you [owner: agents
should "constantly review the stage and inform the user which stage they are at and what is next in the list"].

- **Every couple of turns, unasked**, compare the work with "Stage order": which stage is this, did every earlier gate
  pass, was one skipped? Then end the reply with one or two plain lines, for example: "Stage 5 of 14, shading check:
  four parts left to fix. Next: stage 6, triangle trim."
- **When the user asks for something out of order**, say at once which stage it belongs to, which one the model is at,
  and what doing it now costs: what has to be redone, or nothing. Then let the user choose.
- **Check your own next step the same way.** If a stage was skipped, say so and offer to go back.
- **After a context summary, reread "Stage order" before the next reply**: a summary keeps the task and loses the order.
- **At each gate**, also say what signing it off locks, and whether the model is still built by builders or frozen.

Name stages in plain words, not scripts or functions.
