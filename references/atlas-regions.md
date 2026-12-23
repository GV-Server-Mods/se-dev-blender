# Decal atlas region maps

Where each piece sits in the vanilla decal atlases, so a decal quad can be UV-mapped to a known piece instead of guessing.

- UV values use Blender's convention: (0, 0) is the **bottom left** of the image, so they can be typed straight into the UV editor.
- Boxes are bounding boxes of the piece's pixels in the `_alphamask` texture, reported as fractions of the full image.
- `px` is the piece size at the texture's full resolution.
- Ids change when an atlas is re-catalogued. When someone asks for a piece by number, look it up in the atlas parts (`references/atlas-regions/`)
  every time, and never reuse an id or box from an earlier session [owner: a decal placed from a stale id was
  the wrong piece]. Confirm by the piece's description too.
- Every atlas was re-catalogued at its full resolution and checked piece by piece against the owner's markup
  [HARD]: faint faded edges are included, touching pieces are split on the emptiest line between them, pieces
  that cannot be boxed without catching a neighbour (diamonds, nested chevrons, diagonal splits, an L-shaped
  pipe, the X-panel triangles) have outlines, and a repeating pattern or a multi-part panel is one decal.
  The raw numbers, outlines included, are in `atlas-regions.json` (script data, too large to read; search it with
`python <skill>/scripts/find_decal.py <words>`).
- An outline is listed under its atlas's table (ButtonsAtlas outlines are in `references/atlas-regions/buttons-outlines.md`): use it as the decal face's shape: the points unchanged as
  UVs, and mapped from the box into the decal's size as positions, then triangulate. `inside` rows sit within a larger opaque piece, so their boxes are measured
  from the colour or normal map instead of snapped.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/atlas-regions.md` (this index) | Which materials use which atlas; Tags; Mapping a piece onto a quad; Regenerating |
| `references/atlas-regions/line-network.md` | Laying a face's panel lines with the script; crossing lines, lines under a part, checking every end and joint |
| `references/atlas-regions/seams.md` | Laying seams, joins and welds (Panel lines, Joins and ends, Overlap order, Lines on a material border, Inherited seams, Pointing a vanilla half strip, Groove direction, Riveted bands, Weld lines) |
| `references/atlas-regions/seams-over-bends.md` | Lines over edges, bevels and folds, along a rounded edge, and on cones and cylinders |
| `references/atlas-regions/atlas1-2.md` | Atlas1; Atlas2 |
| `references/atlas-regions/atlas3-4.md` | Atlas3; Atlas4 |
| `references/atlas-regions/buttons.md` | ButtonsAtlas |
| `references/atlas-regions/buttons-outlines.md` | ButtonsAtlas outlines |
| `references/atlas-regions/decals-text.md` | Decals_Atlas_A_01; TextAtlas |

## Which materials use which atlas

| Atlas | Materials (variant word) | Content |
|---|---|---|
| `Atlas1` | `Atlas1` (plain), `Atlas1Colorable` (colorable) | Plate and panel decals. |
| `Atlas2` | `Atlas2` (plain) | Sticker and label sheet: hazard signs, HUD marks, food and ship-system icons. |
| `Atlas3` | `Atlas3_Colorable` (colorable), `Atlas3_Darker` (darker), `Atlas3_Chrome` (chrome) | Mechanical detail plates: vents, slots, hatches, hubs, panels. |
| `Atlas4` | `Atlas4_Colorable` (colorable), `Atlas4_Darker` (darker), `Atlas4_VeryDark` (verydark), `Atlas4_Chrome` (chrome), `Atlas4_Yellow` (yellow) | Trim bands and a row of trapezoid pockets. |
| `ButtonsAtlas` | `ButtonsAtlas_Colorable` (colorable), `ButtonsAtlas_Darker` (darker) | Buttons, switches, LEDs, keypads and connectors for control panels. |
| `Decals_Atlas_A_01` | `Decals` (plain), `PanelingColorable` (colorable), `PanelingDarker` and `PanelingDarkerNoReskin` (darker) | Large decal sheet: signs, fittings, plates, grime and trim strips. |
| `TextAtlas` | `TextAtlas` (plain), `TextAtlasDark` (darker) | Capital letters, digits and a human silhouette. |

Every material of an atlas uses that atlas's `_alphamask`, so every box in the atlas parts fits every variant
[HARD, material definitions in `vanilla-materials.md`]. Only the colorable material has a paint mask; every
other variant keeps its own colours [HARD, `_add` alpha read]. `PanelingDarker` and `PanelingDarkerNoReskin`
take the `Decals_Atlas_A_02` colour map: its plates and bars are darker, its signs, bolt heads, chevrons and
weld bead match A_01, and its scratches (15, 26) and vent grille (30) are lighter [HARD, measured]. On Atlas1
only the thin rib (12) differs: mid grey on `Atlas1Colorable`, dark on `Atlas1`. The `chrome` variant reads
as brushed steel in game, not a mirror (`references/materials-catalog/paint-decal-dlc.md`, "Paintable (colorable) families").

## Tags

Each row's `tags` cell uses only the words below, in facet order, so a search by word finds every candidate:
`python <skill>/scripts/find_decal.py vent round` (all words must match; `-h` for options). The function, shape, relief
and surface words describe hard-surface parts in general, so other part catalogues can reuse them.

- **function**, what the piece is: `fastener` (bolt, screw, rivet), `vent`, `grille` (mesh, perforation,
  speaker), `slot` (black opening or window), `panel` (plate, pocket, pad), `hatch` (lid or access cover),
  `clamp` (latch, bracket, lug, handle), `hinge`, `seam` (panel line, groove, weld bead, bevel), `frame` (rim
  round an opening), `hub` (disc, cap, dish), `pipe` (pipe, bar, rod, cable), `truss` (lattice or struts),
  `pattern` (repeated dimples, holes or links), `socket` (jack or connector), `button` (key, switch, knob,
  lever), `light` (LED or lamp), `sign` (warning or label plate), `marking` (icon, stripe, arrow, badge),
  `text` (words, codes, letters, digits), `grime` (stains and scratches).
- **shape**, its outline: `round`, `ring` (annulus or arc), `square`, `rect`, `pill` (rounded ends), `strip`
  (long and thin: a bar, band or line), `triangle`, `trapezoid`, `polygon` (hex, octagon, diamond, chevron,
  L), `glyph` (a letter or symbol).
- **relief**, from the normal map [HARD]: `raised`, `recessed`, `flat`. The score is the mean outward tilt of
  the normal about each connected part's centre: +0.12 or more is raised, -0.12 or less recessed, and a piece
  with under 8 % of its texels tilted is flat; checked against the X panel (42-45) and bolt heads seen in game.
  Atlas2 and TextAtlas are stickers with almost no relief, so all flat. A piece that mixes both, or scores in
  between, has no relief word (Atlas1 6, Atlas4 2, Decals 57).
- **surface**, where it suits [SOFT, suggestion from what the piece shows]: `hull` (armour and outer plating),
  `machine` (engines, machinery, functional blocks), `console` (control panels, interiors), `trim` (edges and
  bands along seams), `cargo` (containers and storage).
- **variant** [HARD, measured]: `paint` takes the player's colour on the colorable material (over half the
  piece is in its paint mask). `fixed` looks the same whichever variant you pick: each variant shifts its
  luminance less than 60 % as much as it shifts the sheet's paintable plates. A piece with neither shifts with
  the variant. Only Atlas3, Atlas4, ButtonsAtlas and Decals rows carry `fixed`: Atlas2 has one colour map,
  every TextAtlas glyph darkens on `TextAtlasDark`, and Atlas1's two colour maps match except at the rib (12).
- **flags**: `tileable` (repeats cleanly along its long axis: the end columns join like neighbours [HARD,
  measured]), `seethrough` (transparent holes inside the piece), `outline` (use the outline under the table, or in `references/atlas-regions/buttons-outlines.md` for ButtonsAtlas:
  the box would catch a neighbour, or a key needs rounded corners), `inside` (sits inside a larger opaque piece;
  box measured from the colour or normal map).

The variant words (plain, colorable, darker, verydark, chrome, yellow) come from the materials table, not the
rows: `find_decal.py` adds each sheet's words, so `find_decal.py slot chrome` lists slots on chrome sheets.

## Mapping a piece onto a quad

```python
def map_quad_to_region(obj, u0, v0, u1, v1, uv_name='UVMap'):
    # obj: one quad mesh. Corners go bottom-left, bottom-right, top-right, top-left in loop order.
    uv = obj.data.uv_layers[uv_name].data
    for loop, (u, v) in zip(obj.data.polygons[0].loop_indices, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        uv[loop].uv = (u, v)
```

Rotate the quad (or reorder the corner list) rather than flipping UVs when a piece is the wrong way up. Keep the quad's aspect ratio equal to the region's `px` ratio so the piece is not stretched.

**Cropping a round piece to a smaller circle** [SOFT, built and ray-checked, not yet seen in game]: a square crop
leaves the ring's outer lip in the corners. Lay a disc instead, a 48-gon whose vertices sit at radius `k * size` round
the piece's centre, with UVs `(cu + k * (u1 - u0) * cos t, cv + k * (v1 - v0) * sin t)`, where `k` is the cut as a
fraction of the piece's width. Pick `k` from a radial profile of the lit texture (colour, alpha and normal map
averaged over angle) instead of by eye. To make the edge the darkest line, cut at the bottom of the outer groove,
where the normal map's z is lowest and the colour darkest. Atlas3 10 (concentric rings) has that groove at
k = 0.4675; its alpha runs out at 0.497.

**Cropping a piece without Pillow** (for a contact sheet or a pixel check) [HARD, run on Windows]: PowerShell's
`System.Drawing` reads the asset TIFs (`<SEUT Assets>\Textures\Models\Cubes\*.TIF`). Atlas4 and TextAtlas are
1024 px square, the other sheets 2048 px (each atlas section's "Full size" line in `references/atlas-regions/`); `Decals_Atlas_A_02_alphamask` is
1024 px though its colour map is 2048 (`PanelingDarker` uses A_01's alphamask, so the boxes still fit). Pixel rows
count from the top, so a box's top row is `(1 - v1) * size`:

```powershell
Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Image]::FromFile('<SEUT Assets>\Textures\Models\Cubes\Decals_Atlas_A_01_cm.TIF')
$box = [System.Drawing.Rectangle]::new(0, 1689, 2048, 74)        # piece 55: x, top row, width, height
$out = [System.Drawing.Bitmap]::new($box.Width, $box.Height, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
[System.Drawing.Graphics]::FromImage($out).DrawImage($src, [System.Drawing.Rectangle]::new(0, 0, $box.Width, $box.Height), $box, [System.Drawing.GraphicsUnit]::Pixel)
$out.Save("$env:TEMP\piece55_cm.png", [System.Drawing.Imaging.ImageFormat]::Png)
```

## Regenerating

1. In Blender, run `<skill>/scripts/extract_atlas_regions.py` through the Blender MCP (set `ASSET_TEXTURES` and `OUT_DIR` first). It writes `regions.json` and `<atlas>_prev.png`.
2. Run `python <skill>/scripts/annotate_atlas.py <OUT_DIR>` to draw numbered boxes.
3. Read the annotated images and fix descriptions. For touching pieces, add rough rectangles to `SPLIT_HINTS`.
4. Write the checked boxes, descriptions, tags and outlines into the atlas parts' tables (`references/atlas-regions/`) and into `atlas-regions.json`.
   No script does this step. `scripts/find_decal.py` reads those tables and `scripts/keen_check.py` reads the
   JSON, so keep the two in step.

How the full-resolution pass worked, and what the owner's review caught [HARD]:
- Draw a generous rectangle per piece, then snap it to the pixels inside at full resolution. Snapping only shrinks
  a box, so a hint drawn too small stays clipped; draw them large but clear of neighbours.
- Snap at a low alpha (0.02), grown only through pixels connected to the piece: a 0.5 cutoff dropped soft edges
  (bolt halos, faded grunge borders, bevel strips), while a global low cutoff caught haze and neighbours.
- Where pieces touch (a gauge tile against a chain strip, grime drips under a scratched strip), cut both boxes on
  the emptiest row or column between them, then check every pair of boxes for overlap.
- Use an outline when a box cannot avoid a neighbour: a diamond's four corners, nested chevrons, a square or
  diamond split along a diagonal, an L-shaped pipe, a tile stepping around a strip's end. Cut a diagonal pair
  down the middle of the gap between its halves, which need not run corner to corner (Atlas2 85-88).
- Check every box and every outline for alpha it cuts, down to 1 px: the owner saw 1-2 px cuts on letter
  bottoms, triangle corners and diagonal halves that a check hiding growth under 3 px had passed. Widen an
  outline until it holds every texel of its piece and none of a neighbour's.
- Pieces inside a sign or panel cannot be snapped (the background is opaque): measure them from the colour
  texture (dark pixels for a barcode, red for a prohibition circle) and give icons a square centred on the icon.
- Tiles laid edge to edge (four food icons on one strip, colour bands in one stripe row) get equal boxes from the
  strip they sit on, split at the real colour changes, not by eye.
- Draw review outlines just outside each box; a line on the box edge hides the piece's outermost pixels and makes
  the box look clipped.
