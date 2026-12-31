# Material behaviour catalog (paintable, decal, emissive)

How vanilla materials behave in game, so you can pick one by behaviour instead of by name.
Measured on SEUT assets 1.7.3 textures and SE game files; tags as in `SKILL.md`.

## Parts

This file is split so each part stays small. Open the part that holds the section you need, or search every part at once: `python <skill>/scripts/how.py <words>`.

| Part | Sections |
|---|---|
| `references/materials-catalog/paint-decal-dlc.md` | Paintable (colorable) families; Decal families; DLC materials (W012) |
| `references/materials-catalog/emissive.md` | Emissive materials and state-driven glow (Which materials the game drives, What the state does); Emissive presets and colors; Screens, glass, holo |

## Reading the ADD texture [HARD, wiki; coverage measured]

`_add`: R = ambient occlusion, G = emissive mask, A = paintability (whiter takes more of the block's paint
colour). A texture can carry several of these at once, so one material can be partly paintable and partly
glowing. The table at the end shows the share of each texture that is paintable (alpha > 0.15) or emissive
(green > 0.15), measured at 128 x 128. A 4 x 4 ADD texture is a flat value for the whole material.

Those paint shares read the ADD alpha only. In game, metalness also cuts paint: the shader scales the paint amount
down above metalness 0.4 (the `_cm` alpha) and to zero at 0.7, unless an armor skin sets `MetalnessColorable`
[HARD, `RemoveMetalnessFromColoring` in `Shaders\Geometry\Materials\PixelUtilsMaterials.hlsli`;
`MyCubeBlock.UpdateVisual`]. So the bright-metal parts of a "100% paintable" texture stay bare.

## Picking a material

1. Surface detail (lines, vents, stripes, labels, buttons): decal first (`PanelingColorable`, `Atlas*`,
   `ButtonsAtlas_*`, `TextAtlas`).
2. Main body: a Colorable tiling material (`PaintedMetal_Colorable`, or the Glossy variant; Scratched only when the user
   asks for wear).
3. Fixed-colour accents: `*_Darker`, `*_VeryDark`, `*_Yellow`, `*_Chrome` of the same atlas.
   For a hole that must read as black, use `CockpitScreen_01`: its colour averages 1 of 255 and it has no metal, while
   `*_VeryDark` (63, half metal) shows as grey metal [HARD, textures read; owner: not dark enough].
4. Glowing indicators that follow block state: a material named `Emissive` (or `Emissive0..3` where the block
   class drives them) plus an `EmissiveColorPreset`.
5. Static light panels and screens: the dedicated materials in `references/materials-catalog/emissive.md`, "Screens, glass, holo";
   a screen on a block without LCD areas: the painted ring display in `references/keen-style/standard-parts.md`.
6. Only if nothing fits: a new material (`materials.md`).

## Measured table for all 165 materials, plus VoidMaterial

| Material | Technique | Measured behaviour (share of ADD texture) |
|---|---|---|
| AquariumGlass | GLASS | no ADD texture |
| ArmsDamaged | MESH | paint 13%, emissive 3% |
| Astronaut_Damaged | MESH | paint 33% |
| AstronautStatue | MESH | fixed color |
| Atlas1 | DECAL_CUTOUT | fixed color |
| Atlas1Colorable | DECAL_CUTOUT | paint 57% |
| Atlas2 | DECAL_CUTOUT | fixed color |
| Atlas3_Chrome | DECAL_CUTOUT | fixed color |
| Atlas3_Colorable | DECAL_CUTOUT | paint 77% |
| Atlas3_Darker | DECAL_CUTOUT | fixed color |
| Atlas4_Chrome | DECAL_CUTOUT | no ADD texture |
| Atlas4_Colorable | DECAL_CUTOUT | paint 56% |
| Atlas4_Darker | DECAL_CUTOUT | no ADD texture |
| Atlas4_VeryDark | DECAL_CUTOUT | no ADD texture |
| Atlas4_Yellow | DECAL_CUTOUT | no ADD texture |
| ATM_Keyboard | MESH | emissive 100% |
| ATM_Numpad | MESH | emissive 100% |
| ATM_Screen | MESH | emissive 100% |
| BlackMattePlastic | MESH | no ADD texture |
| BlackMetal | MESH | no ADD texture |
| BlueFrostedMetal | MESH | no ADD texture |
| BraidedSteel | MESH | fixed color |
| ButtonsAtlas_Colorable | DECAL_CUTOUT | paint 82% |
| ButtonsAtlas_Darker | DECAL_CUTOUT | fixed color |
| CameraLens | MESH | no ADD texture |
| CargoNet | ALPHA_MASKED | fixed color |
| Chrome | MESH | no ADD texture |
| ClangCola | MESH | fixed color |
| ClothBag | MESH | fixed color |
| ClothStripe | MESH | fixed color |
| Cockpit | MESH | paint 68% |
| CockpitFighter_Interior | MESH | paint 64%, emissive 36% |
| CockpitFighterGlassInside | GLASS | no ADD texture |
| CockpitFighterGlassOutside | GLASS | no ADD texture |
| CockpitGlassInside | GLASS | no ADD texture |
| CockpitGlassOutside | GLASS | no ADD texture |
| CockpitIndustrialGlassInside | GLASS | no ADD texture |
| CockpitIndustrialGlassOutside | GLASS | no ADD texture |
| CockpitLarge | MESH | emissive 22% |
| CockpitScreen_01 | MESH | emissive 100% |
| CockpitScreen_02 | MESH | emissive 100% |
| CockpitScreen_03 | MESH | emissive 100% |
| CockpitScreen_04 | MESH | emissive 100% |
| CockpitScreen_05 | MESH | emissive 100% |
| CockpitScreen_06 | MESH | emissive 100% |
| CockpitScreen_07 | MESH | emissive 100% |
| CockpitScreen_08 | MESH | emissive 100% |
| CockpitScreen_09 | MESH | emissive 100% |
| CockpitScreen_10 | MESH | emissive 100% |
| CockpitSmall | MESH | paint 78%, emissive 2% |
| Console | MESH | emissive 6% |
| Construction | MESH | no ADD texture |
| ContractsScreen_01 | MESH | emissive 100% |
| ContractsScreen_02 | MESH | emissive 100% |
| Conveyor | MESH | fixed color |
| Conveyor_Yellow | MESH | fixed color |
| Cooker | MESH | emissive 7% |
| CosmicCoffee | MESH | fixed color |
| Decals | DECAL_CUTOUT | fixed color |
| Dirt | MESH | fixed color |
| Doodads | MESH | paint 79% |
| Emissive | MESH | emissive 100% |
| Emissive0 | MESH | emissive 100% |
| Emissive1 | MESH | emissive 100% |
| Emissive2 | MESH | emissive 100% |
| Emissive3 | MESH | emissive 100% |
| Emissive4 | MESH | emissive 100% |
| EmissiveAtlas | MESH | emissive 100% |
| EmissiveAtlas0 | MESH | emissive 100% |
| EmissiveAtlasUnlit | MESH | emissive 100% |
| EmissiveColorable | MESH | paint 100%, emissive 100% |
| EmissiveSpotlight | MESH | no ADD texture |
| ExhaustPipe | MESH | no ADD texture |
| FabricBlack | MESH | no ADD texture |
| FabricColorable | MESH | paint 100% |
| FabricWhite | MESH | no ADD texture |
| Fish | ALPHA_MASKED | no ADD texture |
| FoodDispenser | MESH | emissive 100% |
| FoodPackaging | MESH | no ADD texture |
| FrostedGlass | GLASS | no ADD texture |
| FrostedGlassLarger | GLASS | no ADD texture |
| GenericGlass | GLASS | no ADD texture |
| GlassInside | GLASS | no ADD texture |
| GlassOutside | GLASS | no ADD texture |
| Grating | ALPHA_MASKED | paint 70% |
| GratingMetallic | ALPHA_MASKED | fixed color |
| HydrogenThrusterCone | MESH | no ADD texture |
| HydrogenThrusterConePlates | MESH | no ADD texture |
| HydrogenThrusterInjector | MESH | no ADD texture |
| HydrogenThrusterNozzle | MESH | fixed color |
| IngotsAtlas | ALPHA_MASKED | no ADD texture |
| InteriorWall | MESH | paint 100% |
| LabEquipmentScreen_01 | MESH | emissive 99% |
| Leather_Dark | MESH | fixed color |
| LightPanel_Light | MESH | emissive 100% |
| Metal_Dull | MESH | no ADD texture |
| Metal_Shiny | MESH | no ADD texture |
| MetalMilitary | MESH | fixed color |
| MetalMilitary_Scratched | MESH | fixed color |
| Monolith | MESH | paint 100% |
| MonolithText | ALPHA_MASKED | paint 100% |
| PaintedMetal_Clean | MESH | paint 100% |
| PaintedMetal_Colorable | MESH | paint 100% |
| PaintedMetal_Darker | MESH | no ADD texture |
| PaintedMetal_Red | MESH | no ADD texture |
| PaintedMetal_VeryDark | MESH | no ADD texture |
| PaintedMetal_Yellow | MESH | no ADD texture |
| PaintedMetalColorableGlossy | MESH | paint 100% |
| PaintedMetalScratched_Colorable | MESH | paint 100% by the ADD; the scratches stay bare metal under paint (`references/materials-catalog/paint-decal-dlc.md`, "Paintable (colorable) families") |
| PaintedMetalScratched_Darker | MESH | no ADD texture |
| PaintedMetalScratched_VeryDark | MESH | no ADD texture |
| PaintedMetalScratched_Yellow | MESH | no ADD texture. Worn edges on a mod block; vanilla blocks render it clean (`vanilla-materials.md`), so use `PaintedMetal_Yellow` to match them |
| PanelingColorable | DECAL_CUTOUT | paint 45% |
| PanelingDarker | DECAL_CUTOUT | fixed color |
| PanelingDarkerNoReskin | DECAL_CUTOUT | fixed color |
| PlantedSoil | MESH | no ADD texture |
| PlasticPink | MESH | no ADD texture |
| PlasticWhite | MESH | no ADD texture |
| Plushie | MESH | paint 56% |
| PlushieSE2 | MESH | paint 52% |
| ProgrammingBlock | MESH | emissive 53% |
| Prototech | MESH | fixed color |
| Prototech_Atlas | MESH | fixed color |
| Prototech_Clean | MESH | fixed color |
| RightArmDamaged | MESH | paint 13% |
| Rubber | MESH | no ADD texture |
| RubberDry | MESH | no ADD texture |
| RubberScratched | MESH | no ADD texture |
| RubberWheels | MESH | no ADD texture |
| RubberWheelsScratched | MESH | no ADD texture |
| RustyMetal | MESH | fixed color |
| RustyMetalScratched | MESH | fixed color |
| SabiroidPlushie | MESH | ADD not measured |
| ScreenArea | MESH | emissive 100% |
| ScreenArea180 | MESH | emissive 100% |
| ScreenArea270 | MESH | emissive 100% |
| ScreenArea90 | MESH | emissive 100% |
| Seat | MESH | fixed color |
| SmallTires | MESH | fixed color |
| SmallTiresMotion | MESH | fixed color |
| SolarPanel | MESH | no ADD texture |
| SolarPanel_colorable | MESH | paint 98% |
| StatuePlaque | MESH | fixed color |
| Stereolith | MESH | paint 100% |
| StereolithText | ALPHA_MASKED | paint 100% |
| StoreScreen_01 | MESH | emissive 100% |
| StoreScreen_02 | MESH | emissive 100% |
| Terminal | MESH | emissive 50% |
| TextAtlas | DECAL_CUTOUT | emissive 21% |
| TextAtlasDark | DECAL_CUTOUT | emissive 21% |
| TextureAtlas | MESH | paint 12% |
| ThrusterCones | MESH | no ADD texture |
| TransparentScreenArea | HOLO | no ADD texture |
| TransparentScreenArea180 | HOLO | no ADD texture |
| TransparentScreenArea270 | HOLO | no ADD texture |
| TransparentScreenArea90 | HOLO | no ADD texture |
| TransparentScreenArea_Outside | GLASS | no ADD texture |
| VendingScreen_01 | MESH | emissive 100% |
| VoidMaterial | MESH | paint 12% (the top grey strip only; not in SEUT assets 1.7.3, from the game DDS). Eight swatch strips, one of them bright metal, each fading to black at U = 0 (`vanilla-materials.md`) |
| WarningSigns1 | MESH | fixed color |
| WarningSignsEaster | MESH | fixed color |
| WindowInside | GLASS | no ADD texture |
| WindowRectangularInside | GLASS | no ADD texture |
| WindowRectangularOutside | GLASS | no ADD texture |
| WindowTriangularInside | GLASS | no ADD texture |
| WindowTriangularOutside | GLASS | no ADD texture |
