# Modeling from reference images

Goal: turn a picture into measurable targets, build to the numbers, then check against the picture.

## 1. Read the reference before touching Blender

Look at the image and write down, in plain numbers where possible:

- Overall proportions (width : height : depth) and the one dimension the user fixed (a block grid size,
  a door height).
- Silhouette from each given view (front / side / top); say which views are missing.
- Primary forms, then secondary cuts, then small detail, in that order.
- Symmetry (which axes), repeating elements and their counts.
- Where the image is perspective (distorted) rather than orthographic; do not measure across perspective.

Ask for a missing side view or a scale cue when a dimension would otherwise be a guess. When straight-on views are
unavailable, ask for stills from a walkaround (a turntable of a real object, an orbit of an existing in-game
block): a few frames at known angles show proportions and hidden sides before the blockout. Ask for stills, not
the clip, since most agents cannot read a video file [SOFT].

### Ask for straight-on views first [SOFT, field-tested on a turret]

When the only reference is perspective concept art, ask the user before the blockout for straight-on front,
side and top views of the same design. An image generator can make them from the concept art. In a turret
build, four blockout rounds from two three-quarter views and camera fits still left the proportions wrong;
generated top and side views fixed the gunhouse, roof, front slope, rear section and roof gear in one round.

- Use generated views for shape and ratios, not exact sizes. Scale each to the dimensions already agreed
  (width, length, height; a different scale per axis is fine), and write the pixel-to-metre mapping down.
- Views from a generator disagree with each other and with the original art (a part's position, a length, a
  taper). Find them with the reference sheet (`measured-modelling.md`), follow the user's choice, and record it
  in the build log.
- Generators drift off-axis [SOFT, user report]: one kept drawing a rear view a few degrees to one side.
  Ask for an orthographic elevation drawing, camera level on the centreline, no side faces visible, flat light,
  no shadow. A slightly leaning view still works for the outline (`measured-modelling.md`, step 1.6, "Stretch").
  For a symmetric object the opposite view, mirrored, gives the same outline, and the leaning picture still
  serves the critic for details.
- Check every blockout pass with the silhouette check and a separate critic (`measured-modelling.md`).

### Measure, do not eyeball [HARD, hit in two test runs]

A preview of a picture is scaled, and reading coordinates off it by eye can be off by 40%. In a test the
"tower is about as wide as the crate" impression was wrong: pixel measurement gave 110 px against the crate's
152 px (1.8 m against 2.5 m). Measure instead:

- Open the file with Pillow (`PIL.Image`) in a normal Python, or load it in Blender and read `image.pixels`
  with numpy. Scan a row or column and find where the object colour changes to the background, then take
  widths in pixels. Pillow is optional (`setup.md`); when it is missing, Blender's loader reads every common
  format including `.webp`, and on Windows PowerShell's `System.Drawing` reads PNG, JPG and TIF (not `.webp`).
- Get the scale from one known dimension (a 2.5 m crate drawn 152 px wide gives 60.8 px/m), then convert every
  other measurement; compare with the written labels.
- In Blender, set the image colour space to Non-Color (or read `pixels` and gamma-correct) before judging
  colours, and write an opaque copy for crops when the image has alpha, or it previews white.

When the drawing's written dimensions disagree with the drawn ones, or between views (a generated or sloppy
blueprint), go by the dimension the user fixed (grid size, cell count) and the drawn proportions, and list
every disagreement in the report so the user can correct the table.

### Perspective concept art [SOFT, used to plan a turret from a three-quarter view]

A three-quarter view still gives proportions:
- Take ratios only along one axis between features close together (a barrel's length against the gunhouse
  beside it), never across the depth of the picture.
- Take fixed dimensions from the grid and from the block the model replaces (cell count, pivot height, muzzle
  reach), and let the art set only what they leave open.
- Settle the rest on blockout renders from a Blender camera matched to the art's angle (line up the block's
  edges with the art's), compared side by side with `look(image=...)`, or with the art and a `scripts/views.py`
  sheet from that camera read one after the other.

### Enlarge small parts before reading them [HARD, a user rejected the pass read at full size]

A small part (a sensor dome, a sight, a side box) covers a few dozen pixels of the art, and read at that size
its basic form came out wrong: windows modelled on the outside of a dome where the art sets them in, and a
sight looking at the sky instead of forward. Crop the part from every view the art has, upscale each crop 3-4x
(Pillow, `Image.LANCZOS`) into one side-by-side sheet, and write down for each feature whether it is recessed or
raised, which way it faces, and its outline from each side, before modelling it.

## 2. Build a target table

Put the numbers in a short table (feature, size, position) in the design doc, and log changes in
`build-log.md` beside it (`design-detailing.md`, "Workflow"), so a context compaction or a fresh session
continues from the files. Build from the table; when the user corrects something, update the table first.

## 3. Get the image into Blender when it helps

- Orthographic references: add an Empty of type Image per view, aligned to the axis planes, scaled so a
  known dimension matches, placed behind the model, display opacity about 0.5. Compare along the axes with
  `look` and `view=[0,-1,0]` style directions. `scripts/views.py` renders, so it never shows the Image empties:
  with it, render the same directions and read each reference file and the sheet one after the other.
- Perspective photos: use as a visual guide only; compare with `look` or `views.py` at a similar angle.
- `look(image="<path>")` shows a reference file next to renders; useful for side-by-side checks. Without `look`,
  read the reference file and the `views.py` sheet one after the other.
- Remove reference empties (or move them to a hidden collection) before export.

## 4. Check loop

After each pass, view the model at the reference's angle (`look` with `mode=angles`, or `scripts/views.py`;
`references/live-blender.md`, step 4), list what differs (proportion first,
then form, then detail), and fix the largest error. Stop at the level of detail the asset needs; game
blocks read at a distance, so silhouette and primary shapes matter more than micro detail.

## 5. When the user marks up your renders [owner, one turret footplate]

Read by eye, the user's hand markup gave three wrong rounds in a row ("you made literally everything worse").
Measure it instead:

- **Offer a view to draw on.** Once panel-line or decal layout takes a second round of words, render the part
  straight on, orthographic, looking square at the surface in question (top for a floor or footplate, side for
  a wall or flank, front for a face, the surface normal for a slope), at a stated scale (320 px per metre
  worked), with a 1 m scale bar and a caption saying which way the view faces and which way is up. Worked
  example: the footplate, where top-down was the square view; the round built from the markup on it matched
  first time.
- **Register the markup to your render.** It comes back cropped and at another scale. Search scale and offset
  for the least mean grey difference against the render, with the stroke colours masked out (Pillow and numpy
  are enough). Then mask each stroke colour, fit a line through each stroke's pixels (SVD), intersect the lines
  for corners, and convert to metres. On a mirrored part the two sides check each other (about 1 cm here).
- **Check with an overlay.** Lay the strokes, half clear, over the new render from the same camera (same view
  direction, scale and framing) at the same registration and read it at 3-4x zoom. Where a stroke hides a line, the line is where the user drew it.
- **"Not to scale" gives the idea, not the amount.** For a change of amount ("move these corners out a
  little"), build two or three amounts in scratch files and show them on one labelled sheet beside the current
  state, the literal reading as the middle option.
- **A small closed shape is likely a decal.** A handle-sized trapezoid on a line, or a bracket open to an edge
  with a pill inside, built as seam outlines for four rounds, was meant as one recess piece. Find candidates
  (`python <skill>/scripts/find_decal.py trapezoid`, `recess`) and show a contact sheet before drawing such a
  shape with lines (`references/decals.md`).
- **Offer a numbered render early [owner].** Whenever a part, panel line or decal layout is under discussion,
  offer a render with your own markup drawn in: a number and a short label on each part, panel line or decal
  piece. The user sees what you are thinking and picks parts exactly by number ("move 7 and 9"), not by
  describing them or by your part names ("make a fricken diagram"). Offer it before a misunderstanding, in the
  same orthographic view as the render to draw on when possible, and keep each number on the same part in every
  later round. No script draws numbers on a model render (`scripts/annotate_atlas.py` does atlas previews
  only): project each part's centre to pixels and draw the text with Pillow `ImageDraw`.
- **One number means one thing** [owner: "why did you put different numbers next to different numbers? what am I
  picking now? if I say 11 how do you know which 11?"]. On a sheet to pick from, give each tile one number from a
  single run, and give parts that aren't choices a word label. Measurements go in the caption.
- **Before and after shows only the change** [owner: "you're showing me a lot of before and after and I honestly cant
  tell the difference"]. Crop both pictures to the changed part from one camera, or mark it on the full view, and say in
  one line what to look at. If it can't be seen at the distance players see the block from, say that instead.
- **Draw every version before asking which look** [owner, asked to choose in words: "I don't understand the options
  here"]. Show them side by side from one camera, drop versions that look the same there, and say which you would pick.
- **Show pictures where they stay.** Put each picture the user should see in the final answer as a markdown
  image with its full path, and keep every shown file in place under its name: chats that fold tool steps
  when a reply ends (Orca) hide pictures opened only with a file-read tool.

## 6. Show a shape choice in the game's light [owner, one wheel]

Studio light oversells soft shapes. A wheel barrel approved from a spotlit AgX High Contrast render read "really flat and
boring" in game; in light matched to the user's screenshot the same mesh looked just as flat. So for any render the user
judges or picks a shape from:

- **Use daylight, twice:** once with the sun about 35 degrees up and once overhead. Settings that agreed with a daylight
  screenshot [SOFT, one match]: view transform Standard, exposure 0.2, a sun of strength 2.9 at 36 degrees, a plain pale
  sky at 0.95. Icons keep their own light (`references/bpy-recipes/icons.md`).
- **With a screenshot of the part in game, match that first:** set the camera from it, render the current model beside
  it, and change the light until the two agree. Only then render the options.
- **Offer shapes that read there:** a change of angle that catches the sun or drops into shade (a step, a bevel). A long
  gentle curve doesn't.

## When a generator is tempting

An image-to-3D mesh is a shape reference to model over at most, never the final mesh. Why, and asking before
spending credit: `references/live-blender.md`.
