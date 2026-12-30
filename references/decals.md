# Decals before geometry (default)

The default for every flat surface detail. Atlas pieces: `references/atlas-regions.md`; placing them from
script: `references/bpy-recipes/decals.md`; Keen's sizes: `references/keen-style.md`. Tags as in SKILL.md.

**Every flat surface detail is a decal unless you can say why it cannot be.** Panel lines, weld lines, access
panels, hatches, vents and grilles, window plates, hinge panels, rivet and bolt rows, buttons, keypads, hazard
stripes, warning signs: reach for a vanilla `DECAL_CUTOUT` decal first, every time, and actively look for more
places a decal improves a plain surface; offer them unasked [owner: had to ask for decals again and again].
Large features can be decals too (big bay panels, X panels and corner vent plates on a flat face instead of
modelled recesses); how far to take that is the user's call, so ask.

1. **Propose before you model.** When a surface needs detail, crop the candidate atlas regions into a
   labelled contact sheet (normal-map relief preview, `references/atlas-regions.md` for the boxes), show it,
   and let the user pick with a multiple-choice prompt. Offer several options per surface, not one.
   Blender's preview can misread a line piece: strip 49 looked like a thin gap in renders and a doubled line in
   game, while Atlas4 piece 3 read as a clean panel split in both [owner]. Before a line piece no one has seen in
   game goes on a whole model, put the candidates side by side on a look-test block for the user to judge in game.
2. **Paint-colour panels first on painted surfaces.** `Atlas3_Colorable` (access panels, hinge panels, window
   plates, slatted vents, grilles, dimple plates), `Atlas4_Colorable` (thin panel lines and trim bands),
   `Atlas1Colorable` (plates, circuit schematic pieces) and `PanelingColorable` (panel seams) take the block's paint and get their relief from the normal map, so they read
   as real panels. Prefer them over the light-grey `Decals` sheet, which nearly vanishes on
   light paint.
3. **Signs and hazards at Keen's sizes** [HARD, measured on 40 newer vanilla models]. Warning signs and hazard
   marks, mostly on `Atlas2` (the HV triangle and DANGER HIGH VOLTAGE are `Decals_Atlas_A_01` #38 and #37;
   find any with `python <skill>/scripts/find_decal.py <words>`), placed asymmetrically: text warning plates about 100-145 mm wide, the same real size on small
   grid, about 150 mm (up to 225) on blocks of 2x2 cells and up; pictogram triangles 55-80 mm on large grid and
   about 40-60 mm on small grid; stencil codes 20-35 mm tall. Count, placement and which sign fits which block: `references/keen-style/signs.md`
   ("Signs and markings").
4. **Geometry only for silhouette, grazing light or collision.** Say which decal you rejected and why when you
   model a surface detail in 3D instead.
5. **At the end, revisit every plain face** and offer more decals.

Decals cost almost nothing in triangles and keep blocks consistent with vanilla. Wrap them to curved surfaces
in narrow columns, mitre every seam join (T-joins end in a pointed tip, never square), and audit the seams you
inherit (another author's pass, kitbashed vanilla lines) the same way before adding your own [owner: had to ask for
it on an inherited deck; `references/atlas-regions/seams.md`, "Inherited seams"], place bolts from one
written fastener plan, check text direction and obstruction with a render and a ray cast
(`references/bpy-recipes/decals.md`, "Decals from script"; `references/design-detailing.md`).
Decal quads sit just off the surface (not coplanar) to avoid z-fighting: about 1.5 mm [owner: bolt decals at
3-4 mm looked like they floated in game]. Measure every decal's gap with a ray cast before export
(`references/bpy-recipes/decals.md`, "Decal offset"); past 2 m from the origin the game's vertex rounding sets the real gap
(`references/silent-failures.md`, "The game rounds vertex positions"), so judge it on the exported `.mwm`, not in the
.blend ("Flush or a storage step off", below). See `references/materials-catalog/paint-decal-dlc.md` ("Decal families" and "DLC materials (W012)") for normals and DLC pitfalls.
**Flush or a storage step off.** So that none sinks, the export's snap stands a decal at the next height the game can
store over the metal: 2.9 mm off a side 3 m out, 5.9 mm at 6 m. On flat sides such lines look like they float [owner, in game]. A decal exactly
on the stored metal still draws [HARD, `Shaders/Geometry/Passes/GBuffer/VertexStage.hlsli` adds 0.0001 to a decal's
clip z; with the 0.05 m near plane and reversed depth that pulls it 2 mm toward the camera per metre of distance]. One
under the metal vanishes up close and shows from afar: 1 mm under is hidden nearer than 0.5 m, seen straight on. Keen's
`Structural_5_platform` lays its long lines and small rivets on the metal and stands its gusset outlines and larger vents one
step off [HARD, `.mwm` read]. After an export, read the `DECALS OFF THE SURFACE` lines
(`scripts/decal_buried.py`); if they count sideways faces of a flat-sided block, export that scene again with
`scripts/export_scenes.py ... --flush` [HARD, run: 2,628 of a turret base's 2,846 sideways decal triangles stood 2.5 mm
or more off, 18 with it]. Decals cast no shadow (the depth pass, below), so a "shadow" under a line is a gap.
Decimation can shrink a LOD's bevel and leave its side metal one step in, so its lines float: level that metal after
decimating [SOFT, one model].
**Lay layered decals side by side, not stacked.** Model decals are drawn with a depth test but no depth write,
and the depth pass skips them [HARD, `VRage.Render11` `MyGBufferRenderPass.InitPartForDecal` line 139,
`DepthTestReadOnly` (`MyDepthStencilStateManager`: depth on, `DepthWriteMask.Zero`); `MyDepthRenderPass.GetDepthPartType`
line 106-109, `NOT_DRAWN`]. So where two opaque decals overlap, the higher one does not win: draw order decides. Cut the
lower piece round the upper one instead: a plate with a round hole round a ring, a ring with a hole round a centre button,
all at the same height.
A lift layers nothing in game [HARD]: both decals test only against the hull (neither writes depth), a `DECAL_CUTOUT`
part has no blend state (`InitPartForDecal` line 140) so its texels overwrite what is under them, and parts draw sorted by
technique, then in part order, triangles in index order (`MyMwmData` line 230, `MyGBufferRenderPass.DrawInstanceLodGroup`).
Hinges and recesses set 0.5 mm above the seams they sat on showed on top in Blender, and in game the seams drew over them
[owner, Apollo h85]. Cut along what the game draws of the upper decal, its
texels with alpha 0.5 or more (`DECAL_CUTOUT` clips below that [HARD, `Shaders/Geometry/Materials/Standard/Pixel.hlsl`,
`clip(alphamask - 0.5)`]): the hull of those texels through the face's UVs, clipped to the line faces it meets. A
cut along the quad leaves a gap in the line at the quad's clear corners [SOFT, measured on one turret].
`scripts/decal_overlaps.py` lists every decal face lying over another; a line's end tip over the line it ends on is
the commonest (`references/atlas-regions/seams.md`, "Overlap order"). Cutting a line under a part added on top:
`references/atlas-regions/line-network.md`, "Lines and the parts on top of them".
(A ring 0.8 mm above a plate broke into wedges in game [owner]; the vertex rounding caused that, and it still
did once the two lay side by side, until the decals were snapped.)

**Keep a decal at its own proportions.** A decal cut or stretched past its original proportions often shows on the
model, most on pieces with depth (recesses, raised plates). Change only its size. Cut or stretch one only for an edge
case you choose, and say so before building [owner: artists should avoid it "except some specific edge cases
decided by the artist"].

**Thin pieces fade with distance.** The game drops every decal pixel whose alpha mask reads under one half [HARD,
`Shaders/Geometry/Materials/Standard/Pixel.hlsl`, `clip(alphamask - 0.5)`], and the mask blurs as the game samples
smaller mips farther off. The masks of `Decals_Atlas_A_01` and `_02`, `Atlas1`, `Atlas2`, `TextAtlas`, `ButtonsAtlas`
and `Prototech_Atlas` run down to 1 px (11 or 12 mips); `Atlas3` and `Atlas4` stop at 5 [HARD, the DDS headers in
`Content/Textures/Models/Cubes`]. On a full-mip sheet a narrower piece packs more texels per millimetre, so it blurs
under the clip closer to the camera. Strip 58's 34 px band reads 0.47 from mip 5 on.

Measured rule [SOFT, owner's in-game test with `GVK_SeamWidthTest`, 2026-12-18, flat faces]: strip 58 holds for about
1 m of viewing distance per 1 mm of width.

| Width | 8 mm | 12 mm | 16 mm | 22 mm | 29 mm | 37 mm |
|---|---|---|---|---|---|---|
| Strip 58 vanishes at | 7 m | 11.5 m | 15 m | 21 m | 27 m | 36 m |
| Atlas4 piece 3 vanishes at | 50 m | 60 m | 65 m | 68 m | 75 m | 85 m |

On a curved bump, 1 mm and 4 mm offsets at 16 mm and 29 mm followed the same trend, so the loss is distance fade and
not the line sinking into the surface. Atlas4 piece 3 is harder to pinpoint straight on and clearer at an angle.
[owner, earlier: "the seam lines on the radome disappear when i pull back only a few meters"]

Choose the width for the distance. A thin strip 58 line is right for close-up detail; do not widen it for show. For a
thin line that stays visible from far off (a major panel break on a large block or turret), widen strip 58 to match the
distance (29-37 mm for 27-36 m) or use Atlas4 piece 3 in the variant that matches the surface.
