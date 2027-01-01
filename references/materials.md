# SE materials and texture reuse

## Contents
- Texture types
- Techniques
- Reuse workflow (no baking)
- When a new material is unavoidable

## Texture types [HARD, wiki]

| Suffix | Content | RGB | Alpha |
|---|---|---|---|
| `_cm` | Color / Metalness | base color | metalness |
| `_ng` | Normal / Gloss | tangent normal map | gloss |
| `_add` | Additive | R = AO (white if none), G = emissive, B unused | paintability (whiter takes more paint) |
| `_alphamask` | Alpha mask | white opaque, black transparent | unused |

Transparent materials (GLASS, HOLO, SHIELD) use `_ca` (color + alpha, premultiplied recommended) and `_ng`.
DDS must be power-of-two sides, BC7 recommended. Blender cannot read BC7, so SEUT works from TIF and converts.

## Techniques [HARD, wiki]

`MESH` standard. `DECAL`, `DECAL_NOPREMULT`, `DECAL_CUTOUT` for decal-style surfaces. `ALPHA_MASKED`,
`FOLIAGE`. `GLASS`, `HOLO`, `SHIELD`: material name must equal a TransparentMaterials SubtypeId.
How many library materials use each technique: `vanilla-materials.md`.

## Reuse workflow (no baking)

All 165 materials in `Materials.blend` are Blender assets tagged `is_vanilla` (checked), so they need no
new textures. Many vanilla blocks share atlases and tiling materials, which is what makes reuse work. So:

1. Choose by name from `vanilla-materials.md`, or by behaviour from `materials-catalog.md`. The body of an
   armor or structural part usually takes `PaintedMetal_Colorable` (paint colour comes from the ADD alpha
   channel), or another tiling `PaintedMetal*` variant. `Atlas1Colorable`, `Atlas3_Colorable`,
   `Atlas4_Colorable`, `PanelingColorable` and the other `Atlas*`, `ButtonsAtlas_*`, `Decals` and `TextAtlas*`
   materials are `DECAL_CUTOUT` sheets: they go only on flat decal quads over a face, never on the body
   (`references/materials-catalog/paint-decal-dlc.md`, "Decal families").
2. Link the material from `<SEUT Assets>\Materials\Materials.blend` (`link=True`). Linked, not copied, so
   updates and the Vanilla flag follow it (`references/bpy-recipes/scene-materials-collision.md`, "Link a vanilla material").
3. Lay out UVs: scale and place islands over the region of the atlas that has the look you want.
   Region boxes for the decal and detail atlases are in `references/atlas-regions.md` [SOFT: boxes found by
   script, small-piece descriptions read by eye]. For anything else, import a vanilla block that uses the
   material from the ModSDK's FBX files (`kitbash.md`, "Where the parts are"; the game's `Content\Models`
   holds only `.mwm` files) and read its UV islands, or open the TIF in `<SEUT Assets>\Textures\Models\Cubes`.
4. Tiling materials (`PaintedMetal_*`, `RustyMetal`, `Rubber*`) take UVs scaled to texel density instead of
   an atlas region. Match vanilla neighbours; the SEUT `UV Grid Overlay` toggle shows texel density [HARD].
   Texture detail size is set by UV per metre: **fewer UVs per metre = bigger features** ("zoom in"). Do not
   take one vanilla number as the target, because each material's texture has its own baked scale.
   **Two scales exist in vanilla** [HARD, owner-observed, `PaintedMetal_Colorable` on a 2.5 m cube, all blocks
   wearing the same concrete skin]:
   - Deformable armor blocks have coarse detail. A probe at 0.145 UV/m looked about 2x too fine against light
     armor, 0.40 UV/m was far too fine, and 0.07 UV/m was still "a tad" too fine. For an armor-style block
     start at **about 0.05 UV/m** (a 2.5 m face spans about 0.13 of the tile) [SOFT: 0.05 is extrapolated].
   - Functional (non-armor) cube blocks have fine detail. For machines, panels, weapons and other functional
     blocks use Keen's measured **0.40 UV/m** (`references/keen-style/materials.md`, "Material shares and mapping"). A vanilla
     reinforced conveyor tube matched the 0.40 UV/m probe by eye [owner], and the vanilla small cargo
     container's own model measures 0.495 UV/m [HARD, measured on its SEUT import].
   Pick the scale by what the block is, then adjust by eye against a vanilla block of the same kind wearing the
   same skin and colour. Box-project each face (`uv = (a, b) * D + 0.5`, using the two axes across the face's
   dominant normal); overlapping islands are fine on a tiling material.
   **Keep the texture even in both directions.** `scripts/texture_stretch.py` lists what went wrong on an exported
   model. What avoids it:
   - Count the repeats from the surface's metres, both ways. One repeat fitted between two edges stretches as soon as
     the part is built in another size: a wheel's sidewall at 2.2 to 3.7 to 1 looked "very stretched" in game [owner];
     Keen's own wheels measure 1.1 to 1.4 [HARD].
   - Put a mesh edge along every line where the texture is mirrored. A triangle across it shrinks to a streak.
   - Round a wheel or pipe, angles from `atan2` jump by a full turn at 180 degrees: add the turn back for the corners
     past it, or one face runs the whole texture backwards.
   - On a disc or sidewall, let the scale along the radius follow 1/radius, as the scale round it does.
   Vanilla armor does not use `PaintedMetal_Colorable` directly: `LargeBlockArmorBlock` builds each side from
   `Models\Cubes\Large\Armor\SquarePlate.mwm` (material `SquarePlate`, 4x2 pattern sheet, UV span 0.25 x 0.5
   per 2.5 m plate, 0.141 UV/m averaged) [HARD, SBC and SDK FBX]. Look up the model a vanilla block really
   uses in `Content\Data\CubeBlocks\*.sbc` before measuring it (`ArmorCenter` is not the armor cube).
   **Those UV numbers are not what renders.** The armor plate `.mwm` files carry a `PatternScale` tag of 4, and
   the game divides every UV by it at load (`MyMwmData`, `MyMeshes.LoadMwm`; SEUT exports write 1) [HARD, game
   code and tag read from `HeavySquarePlate.mwm`]. So a 2.5 m heavy armor plate really shows 0.0625 x 0.125 of
   its sheet: **0.025 UV/m across and 0.05 UV/m up**, which is why the 0.07 UV/m probe above still looked "a tad"
   fine.
   Divide by the model's `PatternScale` before copying a vanilla UV span. Mapping `HeavySquarePlate` at the raw
   0.25 x 0.5 span made a slab's plates half vanilla size in game [owner].
5. If every material on the model is Vanilla, no textures need to ship with the mod [HARD, wiki].

W012 marks a DLC-flagged material. It is a warning only, and the game itself does not check materials; whether a
public block may use one is Keen's DLC policy and the user's call: `references/materials-catalog/paint-decal-dlc.md`, "DLC materials (W012)".

## When a new material is unavoidable

Only if no vanilla material gives the look. Create it with `object.create_material`, set textures as TIF
under a `...\Textures\...` path (E007), Color Space Non-Color for NG, Alpha Channel Packed, then set
technique and parameters in the SEUT Shader Editor panel. Textures are authored outside Blender; baking
inside Blender is the last resort.

**A vanilla decal piece with changed values** (run on SEUT 1.2.1 and exported; not yet seen in game). Use it when
a vanilla piece has the right shape but the wrong colour, gloss or paint behaviour:
1. Crop a power-of-two window round the piece from each of the atlas's four TIFs (`_cm`, `_ng`, `_add`,
   `_alphamask`, under `<SEUT Assets>\Textures\Models\Cubes`) with a few clear pixels of margin, change what
   needs changing, and save them as TIFs in a folder whose path contains `\Textures\`, for example
   `<source>\Textures\Cubes\Large\<Name>_cm.tif`. Load and save the pixels as raw values (Non-Color), and edit
   colour in linear. Scale gloss by an offset rather than a multiply, which clips the bright scratches.
2. Copy a linked vanilla material of the same kind (`mat = linked.copy(); mat.name = ...;
   mat.asset_clear()` if it has asset data) and point its image nodes `CM`, `NG`, `ADD` and `ALPHAMASK` at the
   new TIFs, keeping each old image's colour space and alpha mode. The copy keeps SEUT's node names and
   technique. Map the decal quads to the piece's box inside the window.
3. At export SEUT writes a `Material` entry for a local material with each texture path cut at the last
   `\Textures\` and ending `.dds` (E007 if the path has no `\Textures\`), and converts each TIF that is not in
   its own Assets folder to `<mod path>\<that path>.dds` when the source is newer (I002) [HARD, SEUT source
   `export\seut_export_utils.py` and `seut_export_texture.py`; run]. A 64 px set came out with 7 mips: `_cm` and
   `_add` BC7 sRGB, `_ng` and `_alphamask` BC7 linear, as vanilla except vanilla's BC4 alpha mask.
4. Ship the DDS files in the mod at that path. In game, "Reload models" is enough for new texture files: the
   renderer loads a texture path the first time a material asks for it, and "Reload textures" re-reads only
   textures already loaded [HARD, `MyFileTextureManager.GetTexture` and `ReloadTextures`; not yet seen in game].
   When a reload is not enough: `references/export-and-test.md`.
