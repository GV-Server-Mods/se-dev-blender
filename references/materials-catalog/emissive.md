# Material behaviour catalog (paintable, decal, emissive): Emissive materials, presets, screens and glass

Part of `references/materials-catalog.md`, which lists the other parts.

## Emissive materials and state-driven glow

### Which materials the game drives [HARD, `MyCubeBlock.cs` and block classes]

The game finds glowing parts **by material name**. Blocks set colour and emissivity on the material whose
name matches:

| Material name | Driven by |
|---|---|
| `Emissive` and `Display` | default for every block with an emissive preset (`GetDefaultEmissiveParts`) |
| `Emissive0`..`Emissive3` | air vent, oxygen farm, solar panel (4 segments), upgrade modules (`Emissive` + index) |
| `Emissive2`, `Emissive3` | medical room; hydrogen engine uses `Emissive2` |
| `Emissive<N>` per button | button panel, one material per button |
| `Emissive` | heat vent (plus `EmissiveSpotlight` as a light dummy, not a material) |

To get state-driven glow, name the material exactly like that and give the block an `EmissiveColorPreset`.
Vanilla library materials with these names: `Emissive`, `Emissive0..4`, `EmissiveAtlas`, `EmissiveAtlas0`
(glow comes from the green channel of `EmissiveAtlas*_add`, 100% emissive).

### What the state does

`SetEmissiveState(state)` looks up the block's preset, takes the state's `EmissiveColor` and `Emissivity`
(0..1) and applies them to every default part. So one material named `Emissive` changes colour and
brightness as the block goes Working / Disabled / Damaged / Warning. The exact blend with the CM texture is
not verified; the wiki says the glow colour comes from CM at the same location [SOFT].

**Subparts follow the state too** [HARD, `MyCubeBlock.SetEmissiveState` calls `SetEmissivePartsForSubparts`,
which walks every subpart recursively; seen in game on a WeaponCore turret built on a vanilla turret type]: an
`Emissive` face on an azimuth or elevation subpart changed colour with power on and off, with no WeaponCore
emissive definition. So moving parts can carry state lights without script work.

**A lamp that stays white**: use `EmissiveAtlas0`. `Emissive` turns green, red or dark with the block's power state,
because the game drives the default names `Emissive` and `Display` only; no game code names `EmissiveAtlas0`
[HARD, `MyCubeBlock.GetDefaultEmissiveParts`, `MyConveyorSorter.UpdateEmissivity`, so every WeaponCore block built on
a conveyor sorter]. It has the same sheet as `Emissive`, a slightly stronger glow (ADD green 101 against 91) and no DLC
flag. Its even white patch is small, u 0.48 to 0.50, v 0.25 to 0.27 [HARD, texels read]: map the whole lens into it.

**Glow needs real geometry**: no decal sheet glows except `TextAtlas` and `TextAtlasDark` (faintly; 21% emissive). Put `Emissive` on a real
face (a lens recessed in a bezel, a window plate), not on a decal quad.

**`EmissiveAtlas` layout** (the texture behind `Emissive`) [HARD, read from the textures]: the top half
(v > 0.5) is fine horizontal scan lines; the bottom half is a grungy bright patch. The emissive mask (ADD
green) is even over the whole sheet, so the CM sets how bright it looks. For a plain lens, map the face into
the brightest plain area, about u 0.40-0.50, v 0.26-0.32; a face left on default UVs can land on the scan
lines and render striped. For a long glow strip, map like vanilla instead of squeezing it into that small
patch: Keen's `Emissive` faces are even in pixels, about 300-450 texture pixels per metre (Beacon about 305,
Conveyor Sorter about 450). The sheet is 1024 x 2048, so that is twice as many UV per metre along u as along v
(Beacon 0.30 u and 0.15 v per metre) [HARD, measured on the SDK FBX files]. A small patch stretched 10:1 along
a 3 m strip looked smeared [owner]. For a plain glow, lay the strip's length along u through the bright disc
of the lower half (centre about u 0.49, v 0.26); for a scan-line glow, lay it along v in the top half, so the
lines run across the strip. The scan-line half tiles along v: 64 lines on a 16 pixel period, its first and last
rows matching, so a long strip can repeat it for denser lines (two tiles of v 0.5 to 1.0 over a 3 m strip show
no join) [HARD, read from the CM and rendered]. A preview of the ADD or NG channels shows the scan lines soft and light; in game
they take the CM's colours, which are high contrast [HARD, read from the textures].

Other emissive materials are static unless named as above: `LightPanel_Light`, `ScreenArea*`,
`CockpitScreen_*`, `EmissiveColorable` (flat, fully paintable and emissive), `FoodDispenser`,
`LCD_Economy_Graph_4`.

## Emissive presets and colors [HARD, `Content\Data\EmissiveColors.sbc`]

Block SBC field: `<EmissiveColorPreset>Name</EmissiveColorPreset>`. Set it whenever the model has `Emissive`
faces [HARD, `MyCubeBlock`, `MyEmissiveColorPresets.LoadPresetState`]: without it the generic block code never
refreshes the lamps on working, functional or model changes (that runs only when `UsesEmissivePreset`, which
needs a preset), and a block class that sets states itself falls back to the `Default` colours (the timer
block uses `Timer`). `scripts/sbc_emissive.py` (run by `export_scenes.py`) finds blocks that need it and lack it. States the game uses: Working, Disabled, Damaged, Warning, Alternative, Locked, Autolock,
Constraint (event controller adds State0, State1).

| Preset | States (colour, emissivity) | Vanilla blocks using it |
|---|---|---|
| `Default` | Damaged black 0 / Disabled red 0.5 / Working green 1 / Warning yellow 1 | 133 |
| `Extended` | Default + Alternative light blue 1 | 86 |
| `ConnectBlock` | Damaged black 0 / Disabled red 0.5 / Working gray 1 / Constraint yellow 1 / Locked green 1 / Autolock light blue 1 | 19 |
| `Timer` | Damaged black 0 / Disabled red 0.5 / Working green 1 / Warning light blue 1 / Alternative blue 1 / Locked yellow 1 | 8 |
| `Basic` | Damaged black 0 / Disabled white 0.5 / Working white 1 / Warning white 1 | 5 |
| `Welder` | Working red 1 / Disabled black 0 | 4 |
| `JumpDrive` | Damaged black 0 / Disabled red 1 / Working green 1 / Warning yellow 1 | 4 |
| `GravityBlock` | Damaged black 0 / Disabled red 0.5 / Working green 1 | 4 |
| `Beacon` | Working light yellow 1 / Disabled dark gray 0 | 4 |
| `EventController` | Damaged black / Disabled red 0.5 / Working green / State0 light blue / State1 blue | 2 |
| `UnpoweredOccupancy` | Damaged black 0 / Disabled white 0.5 / Working white 1 / Warning white 1 / Alternative light blue 1 | not counted |

Colours (RGB): Red 255,0,0; Orange 255,128,0; Green 10,255,0; Black 0,0,0; White 255,255,255; Yellow 255,255,0;
LightBlue 0,255,255; Blue 0,0,255; Gray 128,128,128; LightYellow 255,255,128; DarkGray 30,30,30.
**Fixed-colour lamps** [format HARD, from `EmissiveColors.sbc` and `MyDefinitionManager.InitEmissiveColorPresets`;
not tested in a mod]: a mod adds its own colour and preset in an `.sbc` under `Data`, with SubtypeIds of its
own, and names the preset in the block's `EmissiveColorPreset`:

```xml
<EmissiveColors>
  <EmissiveColor>
    <Id><TypeId>MyObjectBuilder_EmissiveColorDefinition</TypeId><SubtypeId>MyMod_Amber</SubtypeId></Id>
    <ColorDefinition><R>255</R><G>150</G><B>0</B><A>255</A></ColorDefinition>
  </EmissiveColor>
</EmissiveColors>
<EmissiveColorStatePresets>
  <EmissiveColorStatePreset>
    <Id><TypeId>MyObjectBuilder_EmissiveColorStatePresetDefinition</TypeId><SubtypeId>MyMod_AmberLamp</SubtypeId></Id>
    <EmissiveStates>
      <EmissiveState StateName="Working" EmissiveColorName="MyMod_Amber" DisplayColorName="White" Emissivity="1" />
      <EmissiveState StateName="Disabled" EmissiveColorName="MyMod_Amber" DisplayColorName="White" Emissivity="0.2" />
      <EmissiveState StateName="Damaged" EmissiveColorName="Black" DisplayColorName="Black" Emissivity="0" />
    </EmissiveStates>
  </EmissiveColorStatePreset>
</EmissiveColorStatePresets>
```

Both lists go inside the file's `<Definitions>` root. One preset serves the whole block, so every `Emissive`
face shows the same colour; for a lamp in the player's paint colour use `EmissiveColorable` (above) instead.

## Screens, glass, holo

`ScreenArea*` / `TransparentScreenArea*` mark LCD surfaces (the rotated variants orient the screen).
`GLASS`, `HOLO`, `SHIELD` materials must match a TransparentMaterials SubtypeId [HARD, wiki]; counts per technique are in
`vanilla-materials.md`. `Terminal` is the keypad / terminal panel look (MESH, 50% emissive).

For glass the player should see through, use `WindowRectangularOutside` (the window blocks' outer glass,
reflectivity 0.1), not `GlassOutside` (0.7, otherwise the same settings): it read as a dark mirror that hid the
parts behind it [HARD, values in `TransparentMaterials.sbc`; owner saw `GlassOutside` in game; the swap is not
yet seen in game]. Both textures are a faint dirt rim round a clear middle, one per pane, so map each pane's face
to the whole 0..1 square (`RectangularWindowDirtInside` is 1:2, long side along V).

For dark, shiny glass, `GlassOutside` is right: Keen lays it over a `PaintedMetal_Darker` recess on the Inset Flare
Launcher. The glass itself is nearly clear (alpha 0.05); the recess makes it dark and the 0.7 reflectivity makes it shine.
For a dark tint with almost no mirror, use `GlassInside` (alpha 0.8, reflectivity 0.06), as on part of the large Torpedo
Launcher's windows [HARD, both models and `TransparentMaterials.sbc` read].

For a lens or sensor face, `CameraLens` is opaque dark glass (`MESH`, colour 30/255, no metalness, flat normal). It is
glossy only in the middle of the texture [HARD, `CameraLens_ng` alpha by radius]: 92% gloss out to 0.20 of the texture's
width from the centre, 79% to 0.25, 37% to 0.30, 17% beyond. A planar map 0.4 wide on that centre is clean glass; Keen's
own cameras map 0.62 to 0.86, so their lenses carry the rough worn ring.
