# Material behaviour catalog (paintable, decal, emissive): Paintable, decal and DLC families

Part of `references/materials-catalog.md`, which lists the other parts.

## Paintable (colorable) families

| Family | Technique | Behaviour |
|---|---|---|
| `PaintedMetal_Colorable`, `PaintedMetalScratched_Colorable`, `PaintedMetalColorableGlossy`, `PaintedMetal_Clean` | MESH | tiling metal, 100% paintable (flat ADD). Default for armor-style surfaces |
| `Atlas1Colorable`, `Atlas3_Colorable`, `Atlas4_Colorable` | DECAL_CUTOUT | cube detail atlases, 56-77% paintable; unpainted parts keep their own colour |
| `PanelingColorable`, `ButtonsAtlas_Colorable` | DECAL_CUTOUT | panelling and buttons decals, 45-82% paintable |
| `Doodads`, `InteriorWall`, `FabricColorable`, `SolarPanel_colorable`, `Stereolith`, `Monolith` | MESH | 79-100% paintable |
| `Grating` | ALPHA_MASKED | 70% paintable, AO baked into the ADD red channel; `Grating_alphamask` cuts the holes |
| `Cockpit`, `CockpitSmall`, `CockpitFighter_Interior` | MESH | `Cockpit` 68% paintable; `CockpitSmall` 78%, AO baked in; `CockpitFighter_Interior` 64%, emissive 36%. `CockpitLarge` takes no paint (emissive 22% only) |

The `cockpit_*` names (`cockpit_exterior_*`, `cockpit_small_*`) are texture files, not materials. Only `Grating` and
`CockpitSmall` bake AO into the ADD red channel; `Cockpit`, `CockpitLarge` and `CockpitFighter_Interior` have flat AO
[HARD, ModSDK `Materials.xml`; ADD maps read].

Fixed-colour siblings share the same atlas and UVs but are not paintable: `*_Darker`, `*_VeryDark`, `*_Yellow`,
`*_Chrome`, `Atlas3_Darker`, `Atlas4_Chrome`. Swap between a Colorable and a fixed sibling without changing
UVs [SOFT, same atlas file names in `vanilla-materials.md`].

`PaintedMetalScratched_*` looks clean on vanilla blocks, which use the clean textures under those names
(`vanilla-materials.md`, "Where Keen's SDK library differs from SEUT's"). SEUT's library keeps the scratched textures, so on a mod
block the Scratched variant shows scratched edges, and paint does not cover them [HARD, shader and textures read]:
about 35% of `PaintedMetalScratchedColorable_cm`'s texels have metalness 0.7 or more (75th percentile 0.965), so the
metalness rule in `references/materials-catalog.md`, "Reading the ADD texture", leaves those scratches bare metal, while the clean `PaintedMetalColorable_cm` sits at 0.40. Paint
also keeps the colour map's brightness, and the scratched map varies about three times as much (std 0.026 against
0.009). Its 100% paint share in the measured table (`references/materials-catalog.md`) is the flat 4 x 4 ADD alone. Pick it for that look; to match a vanilla
part, use the clean material.
One in-game look showed no wear on a paintable part [owner, `references/bpy-recipes/bevels-shading.md`, "Edge-only wear"]; that part may have
carried the clean material SEUT's importer swaps in for Scratched names [SOFT]. Before changing edge-wear advice,
give the user an in-game test with a part freshly linked to SEUT's `PaintedMetalScratched_Colorable`.

Paint keeps a colour map's brightness: in game, in sRGB HSV, the painted value is the colour map's value plus the
paint's full value offset less 0.1, and the saturation is the paint's saturation offset plus 0.8 [HARD, `ColorizeGray` in
`Shaders\Geometry\Materials\PixelUtilsMaterials.hlsli`, `ColorizeHSV` in `MyTextureDebugMultipliers.cs`; owner saw the
result in game]. (`colorize_1`, which halves the value offset, only colours exported textures.) So a paintable
decal on painted metal stays as much lighter or darker as its colour map is. `PanelingColorable` uses the light
`Decals_Atlas_A_01_cm`: its bolt heads 1-11 measured 0.11-0.40 above `PaintedMetalColorable_cm` (linear value
over the alpha-solid pixels; head 10 the lightest) and showed as bright spots on painted plate, while the
`Atlas3_Colorable` and `Atlas1Colorable` pieces measured 0.05-0.14 below it. Compare the values before picking
a paintable decal for a painted surface. When no piece is close, copy the piece with its colour map scaled to the
plate's value (`materials.md`, "A vanilla decal piece with changed values").

Armor skins swap textures by material name, so keep vanilla material names unchanged on armor-style
surfaces; glass, holo and shield materials are excluded (wiki, Materials reference).

Each skin covers only the materials its definition lists [HARD, `Data\AssetModifiers\ArmorModifiers.sbc`].
`PaintedMetal_Colorable` is in every skin. `Doodads` (the vanilla airtight and cargo-container corners) is not in
Battered, Wartorn, Weldless, Corrugated or Plastic. `PaintedMetal_Darker`, `Chrome`, `Metal_Dull` and
`PaintedMetal_Yellow` are only in Frozen and Heavy Rust. Battered covers no decal sheet. So a kitbashed vanilla
part whose paint sits on another material keeps flat paint beside the skinned `PaintedMetal_Colorable` round it
[HARD, owner saw it in game under Battered]. Put every large painted area on `PaintedMetal_Colorable`. To keep a
vanilla part's own texture where it is unpainted, cut its faces along the colour-mask outline (the `_add` alpha)
in UV space, using lines through the outline's straight edges; let each piece vote on the mask, and move the
painted pieces to `PaintedMetal_Colorable`, box mapped. Carry the custom normals across the cuts, and weld the
cut points within 10 µm: rounding to 1 µm left cracks.

**A skin can blank a decal** [HARD, `ArmorModifiers.sbc`, `MyDefinitionManager.InitAssetModifiersForRender`, and each
skin's atlas read; owner saw hinges "completely disappear" in game under Neon Surface]. A skin swaps the textures of the
materials it lists and never the alpha mask, so where its atlas is flat the decal keeps its outline and loses its art:

| Skin | Material | Pieces that go flat |
|---|---|---|
| Neon Colorable Surface | `Atlas3_Colorable` | 26, 27, 36-41, 46 |
| Neon Colorable Lights | `Atlas3_Colorable` | 37-41, 46 (27 and 36 glow instead) |
| both | `PanelingColorable` | 37, 38, 47, 48 |
| Neon Colorable Lights | `Atlas1Colorable` | 11, 12 (1-9 lose their relief only) |
| Golden, Silver, Retrofuture | `Atlas3_Colorable` | 46 |

No vanilla skin touches `Atlas4_Colorable`; `Atlas3_Darker` and `Atlas3_Chrome` change only under Frozen, which keeps
their relief. A copy of a material under a new name escapes every skin, the ones players want included.

Bare metals differ mostly in gloss, the `_ng` alpha (the `_cm` alpha is metalness) [HARD, mean of each texture]:
`Chrome` is fully metallic but only 38% gloss, with a smudged light colour map, so it reads as satin metal.
`Metal_Shiny` (`Aluminium_cm`, `AluminiumGlossy_ng`) is as light, clean and the glossiest at 87%; `BlackMetal` is a
dark metal (15% colour) at 55%; `Metal_Dull` 16%. The `_Chrome` decal sheets are about 30% gloss, so their pieces
read a little duller than a `Metal_Shiny` plate under them. Keen uses `Metal_Shiny` in 23 cube models and
`BlackMetal` in 15 (Cover Wall, Window Edge, Trapdoor and Basic Refinery have both), handy for a look in game
[HARD, search of `Content\Models\Cubes`]. A Blender preview on a plain backdrop shows little of the difference,
since the metal has nothing to reflect.
`ExhaustPipe` is heat-tempered steel, not rust [HARD, column means of `BurnedMetal_cm` and `_ng`; owner: "it isn't rusty,
it is heat tempering or bluing"]. The look runs along U: blue to purple at 0-0.12, straw at 0.12-0.3, bright bare steel at
0.3-0.6, dark dull soot above about 0.65. V runs round the pipe and tiles, so a patch at high U shows only dark grey.
**The names mislead** [owner, seen in game]: `Metal_Shiny` looks far more like chrome than `Chrome` does, and
`Chrome` reads as brushed stainless steel. For a mirror-bright part (a polished rod, a reflector) pick
`Metal_Shiny`; for brushed or satin steel pick `Chrome` or a `_Chrome` decal sheet.

## Decal families

`DECAL_CUTOUT` materials draw on top of the surface behind them using an alpha mask. Use them for panel
lines, vents, hazard stripes, buttons, text, labels. Vanilla list: `Atlas1`, `Atlas1Colorable`, `Atlas2`,
`Atlas3_*`, `Atlas4_*`, `ButtonsAtlas_*`, `Decals`, `PanelingColorable`, `PanelingDarker`,
`PanelingDarkerNoReskin`, `TextAtlas`, `TextAtlasDark`. Decal quads need an offset from the base surface to
avoid z-fighting: about 1.5 mm (`references/decals.md`; `references/bpy-recipes/decals.md`, "Decal offset").
`DECAL` and `DECAL_NOPREMULT` are other techniques for decal-style transparency (no vanilla library material
uses them). How many library materials use each technique, and which are `ALPHA_MASKED`: `vanilla-materials.md`.

**Decal materials are for flat quads only** [HARD, seen in game; cause SOFT]. A dome built from real geometry
with `ButtonsAtlas_Darker` rendered with broken transparency (parts of the dome were cut off by objects
that sit behind it, as if those were in front). Use a `MESH` material for any real 3D shape (a lamp dome,
knob, pipe), and put the decal only on a flat quad over a flat face. A decal quad must also sit fully
inside the face it is on: an LED decal that overhangs the edge of its panel hangs in the air (seen in
game), and a decal bigger than the open area of a framed face looks oversized.

Decal quad pitfalls: a quad facing into the block is invisible; wind new faces as in
`references/bpy-recipes/decals.md`, "Which way a new face faces". A decal on
curved geometry (a dome) misrenders, see above. Model decals are depth-tested without writing depth [HARD,
`MyGBufferRenderPass.InitPartForDecal`], yet a test crate's top vent decal 0.025 m below its surface still
showed in game (not explained). So a wrong offset can go unnoticed: measure every gap with a ray cast.

## DLC materials (W012) [HARD, `asset_data.seut.is_dlc` in `Materials.blend`]

SEUT flags these 17 and prints W012 when a model uses one: `AquariumGlass`, `BraidedSteel`, `Console`, `Cooker`,
`Dirt`, `FabricBlack`, `FabricWhite`, `Fish`, `FoodDispenser`, `HydrogenThrusterCone`,
`HydrogenThrusterConePlates`, `HydrogenThrusterInjector`, `LabEquipmentScreen_01`, `Leather_Dark`,
`LightPanel_Light`, `PaintedMetal_Red`, `WarningSignsEaster`. W012 is a warning; the export goes on.
- **The game does not check materials** [HARD, `MySessionComponentDLC.HasDefinitionDLC`, `MyCubeGrid`]: DLC is
  checked only through the block definition's `<DLC>` tag, and these textures ship with the base game. An
  untagged block that uses one builds and renders for everyone.
- **Keen's rule is policy** [HARD, ModSDK `OriginalContent\Models\readme.txt`]: content that contains DLC content
  "in its original form or a derivative form" must carry the DLC's `<DLC>` tag in the SBC; mods that break it
  are removed. The text says content and assets, never materials; a texture painted from scratch is not a DLC
  asset, one traced or edited from DLC art is the risky case.
- **Nine also ship on vanilla blocks with no DLC tag** [HARD, vanilla MWM scan and `CubeBlocks_*.sbc`]:
  `PaintedMetal_Red` (Refill Station, Irrigation System, Prototech Drill), `BraidedSteel` (short suspensions,
  Refill Station), `FabricBlack` and `FabricWhite` (the free Bed), `Console` (Food Processor),
  `WarningSignsEaster` (the free Easter warning signs) and the three `HydrogenThruster*` ones (Torpedo Launcher). Whether that makes them usable without a tag is the
  user's call: tell them, don't decide.
- **Free stand-ins**: `PaintedMetal_Colorable` painted dark red for `PaintedMetal_Red` (same normal map; Red is
  less metallic), `FabricColorable` painted for the two fabrics, the free glass textures with an own tint for
  `AquariumGlass`, `Emissive` for `LightPanel_Light` (41 vanilla lights use it), or
  `EmissiveAtlas0` where the lamp must stay white (`references/materials-catalog/emissive.md`, "A lamp that stays white"). For a small red lamp, a red
  region from `ButtonsAtlas_*` on a flat decal quad (never on a 3D dome). A local copy of a flagged material
  that still points at the same textures only hides W012. Re-read the flag with a background Blender
  (`blender -b Materials.blend --python ...`) after SEUT asset updates.
