# bpy recipes for SEUT: Icons

Part of `references/bpy-recipes.md`, which lists the other parts.

## Icons

Vanilla icons since Warfare III (1.211) are **full colour** with no blue filter ("Icon style and SE Icon Studio"),
so take the camera angle from "Keen's icon cameras" below, never by eye, and render new icons in full colour by default unless the user specifies another preferred style (for example, legacy
blue-grey with `--blue`, or a custom paint/lighting look). Try Keen's SE Icon Studio
first ("Icon style and SE Icon Studio"); it is hit and miss [owner, 2026-12-05]. Render in Blender when it fails
(a crash, a freeze, or a wrong icon) or when that section names Blender for the block (animated subparts beyond
azimuth and elevation, `.mwm` files older than `01157001`). In Blender, render in a background Blender with
`scripts/icon_render_bg.py` ("Icons without a window"): it leaves the user's Blender alone. SEUT's own
`icon_render_preview` is the last fallback; it adds a window to the user's Blender with each render [owner: about ten
piled up in one session]. Both Blender routes use SEUT's rig and compositor. A SEUT-rendered icon loads in game
[owner, crate 2].

### Icons without a window: scripts/icon_render_bg.py

[HARD, tested] Render the saved .blend in a background Blender:
`blender.exe -b <file.blend> --python <skill>/scripts/icon_render_bg.py -- <out.png> [res] [SubtypeId] [--subparts] [--fit [FILL]] [--blue | --scene-style]`.
It rebuilds SEUT's rig and compositor from the scene's saved render settings, renders Main only and never writes the
.blend. By default it renders in **full colour** with Keen's lighting and tone ("Full colour that matches Keen's icons"
below), whatever the `.blend`'s `renderColorOverlay` says. `--blue` gives SEUT's legacy blue-grey overlay, and
`--scene-style` the scene's saved `renderColorOverlay`, both under SEUT's own lighting. Every style renders at 4 times
the size and shrinks. `<out.png>` is resolved with
`os.path.abspath`, so relative output paths write relative to the current working directory. An unknown `--` option
stops the script, so a typo such as `--blu` cannot quietly give the wrong style. `--subparts` instances every subpart empty to its subpart
scene's Main for this render, so a turret shows whole (what step 4 of "SEUT's icon renderer" does by hand, without
touching the file). `--fit` ignores the saved zoom and empty location: it centres the model and sets the lens so its
longest side fills FILL of the frame (default 0.9), measured from 128 px test renders, and prints the fill and
centre offset of the result; the saved rotation still sets the angle. Past 7.5 m it also moves the camera back and
brightens the lights to match, so a huge block isn't cropped or bent [HARD, run on a 17.5 m block]. [HARD, tested on Blender 5.2.1, SEUT 1.2.1: a
fixed gun, a cargo container, and a turret with two nested subparts; default full colour, `--blue`, and `--scene-style`;
fill within 0.01 of the target, centre within 0.5 %.] Blender 5.x: the
compositor is a node group (`scene.compositing_node_group`; `scene.node_tree`, the Composite node and MixRGB are
gone) and the engine is `BLENDER_EEVEE`; the script builds the same tree either way. Point the Render Layers node's
`scene` at the icon scene: left alone it renders the file's active scene, which in a turret file was a subpart scene
("Cannot render, no camera") [HARD, tested]. With that, the other scenes stay in the file, and `--subparts` needs
them [HARD, run on Blender 4.5.10: a fix that deleted the other scenes first left the turret's base alone; a
non-active scene of a 67-scene icon file rendered right with them kept, with and without `--fit`]. For icons that match Keen's, pass `--fit 0.77`: Keen's fill about 75 to 79% (below), the
default 0.9 fills more.

Then convert with SEUT's own preset, `texconv.exe <png> -ft DDS -f BC7_UNORM_SRGB -pmalpha -srgb -y -o <dir>`
(texconv is in the add-on's `tools` folder). The result had SEUT's format (128 x 128, BC7 sRGB, 8 mips, same file
size). "Cannot relocate indirectly linked library" lines in its output are harmless. Inside the live MCP session
`save_render` wrote no pixels for a render started from the MCP timer; a SEUT scene's compositor stops a render
from writing a file (`references/bpy-recipes/scene-materials-collision.md`, "A render that saves nothing", "Preview renders"). Checking a model live works with
`scripts/views.py`.

### SEUT's icon renderer

[HARD, tested] SEUT's icon renderer (`seut_icon_render.py`, the Icon Render panel) builds a `Render (<SubtypeId>)`
collection with an `Icon Render` empty, an `ICON` camera, key, fill and rim lights, and a compositor tree that gives
the blue Space Engineers look (or the full colour render when `renderColorOverlay` is on). Then
`scene.icon_render_preview` renders the Main model only (LODs, build stages and collision are hidden for the
render) and writes `<SubtypeId>.dds`, converted by SEUT's own texture converter (header DX10, format 99 = BC7 sRGB,
128 x 128, the same as vanilla icons). Script recipe:

1. `scene.render.filepath = r"<mod>\Textures\GUI\Icons" + "\\"` (it must contain `Textures`; the folder is
   created if missing). The operator refuses to run while the path is still `/tmp\`.
2. `scene.seut.render_output_type = 'dds'` (or `'png'`), `renderResolution = 128`, `renderZoom`, `renderDistance`,
   `renderEmptyLocation`, `renderEmptyRotation` to frame the shot (they move the `Icon Render` empty and camera), and
   full colour unless the user prefers the legacy blue style: SEUT defaults `renderColorOverlay` to `False` (blue
   overlay on; UI checkbox inverted via `invert_checkbox=True` in `seut_pt_toolbar.py` [HARD, read in SEUT 1.2.1
   source]), so set `renderColorOverlay = True` for full colour. From script, write
   `scene.seut['renderColorOverlay'] = 1` instead: the property's update callback mutes the blue-filter nodes by
   name in the compositor `renderToggle = 'on'` builds, so assigning it before then raises an error. SEUT 1.2.1 reads
   `scene.node_tree.nodes['RGB']`, which also fails at any time on Blender 5.x, where `scene.node_tree` is gone;
   SEUT 1.2.2 reads `scene.compositing_node_group.nodes['Color']` [HARD, read in SEUT 1.2.1 and 1.2.2
   `seut_scene.py`; the workaround tested on Blender 5.2.1 with SEUT 1.2.1].
3. `scene.seut.renderToggle = 'on'` with a 3D viewport context override (as for export). Turning it on also
   activates every other scene's render setup (the video author calls that an unfortunate side effect; it
   does no damage). `look` through the `ICON` camera to check the framing (`views.py`: `views=["camera"]`).
4. `bpy.ops.scene.icon_render_preview()` under the same override; it opens a render window and ends with
   `I018` and the file path. Then `renderToggle = 'off'`, which removes the helper objects again.
   **Leave the preview window open; the user closes it** [owner, 2026-11-01]: it is a small extra window
   (320 x 256, screen named `temp`). Closing it from script (`bpy.ops.wm.window_close()` under a
   `temp_override(window=w)`) works, but crashed Blender 4.5.10 in a session of render-and-close runs
   (`references/sources/subparts-shading-style.md`, "Icons"). Each render reuses or adds a preview window; when you are done, tell the user to close them.
   Never close the user's main window. Save the .blend before each render. Find the main window as the one whose
   screen is not named `temp` when you need a context override.
   **Subparts are not in the icon** [HARD, tested]: the renderer shows only the base scene's `Main`
   collection, so a turret renders as its base plate. Instance each subpart by hand for the render: for every
   subpart empty, in the base scene and inside the subpart scenes (nested subparts follow on their own),
   `e.instance_type = 'COLLECTION'; e.instance_collection = <that subpart scene's Main collection>`. Set them
   back (`instance_type = 'NONE'`, `instance_collection = None`) before saving or exporting. Do not use
   `scene.update_subpart_instances` for this (it crashed Blender: `references/bpy-recipes/subparts.md`, "Subparts, dummies, mirroring and mountpoints
   from script").
   On a vanilla-type turret or door, whose subpart content is turned 180 degrees in its scene
   (`modeling-rules.md`, "Which way a subpart faces"), also turn the base scene's subpart empty 180 degrees about
   Z for the render, and only that one (nested ones follow), then restore its matrix [HARD, run: without it the
   guns pointed over the turret's back].
   Frame with SEUT's own settings (`renderZoom`, `renderDistance`, `renderEmptyLocation`,
   `renderEmptyRotation`) set before `renderToggle = 'on'`, and leave the rig, camera and lights SEUT builds as
   they are [owner: "Just use SEUT the way it was meant to be used!", after a session overrode its light energies
   by hand].
   Framing: `renderEmptyRotation` z turns the model; if the gun points away from the camera, add or subtract
   180 degrees. Check the PNG's bounding box for clipping; move `renderEmptyLocation` toward the clipped side
   and lower `renderZoom` until there is a margin on every side.
5. The next export with `'new'` or `'update'` writes `Icon` as `Textures\GUI\Icons\<SubtypeId>.dds` because
   that file exists under `scene.render.filepath`. Copy the file into the mod's `Textures\GUI\Icons`.

`scene.copy_render_options` and `scene.copy_render_offset` copy these settings to every scene in the file.
Run on scratch block `S4Test` [HARD, tested]. The Pillow route (render a PNG,
`Image.save('X.dds', pixel_format='DXT5')`) also works [HARD, tested] but needs the `seut` collection left visible.

### Icon style and SE Icon Studio

Icon style [HARD, game files]: Warfare III (1.211, 2026-11-16) rewrote 1,136 of the 1,279 files in
`Textures\GUI\Icons\Cubes`, all 128 x 128 BC7 sRGB with 8 mips, full colour with no blue filter. Accordingly,
`scripts/icon_render_bg.py` renders full colour by default (`--blue` for the legacy blue-grey style, `--scene-style`
to read the `.blend`'s saved setting); when using SEUT's own `icon_render_preview`, set `renderColorOverlay = True`
(or `scene.seut['renderColorOverlay'] = 1` from script before `renderToggle = 'on'`). SEUT's default (`False`) gives
the legacy blue filter matching older icons. 195 definitions
changed their `<Icon>`, mostly to give small-grid blocks icons of their own (`SmallBattery.dds`, `beacon_small.dds`,
`container_small.dds`), so render a small-grid variant its own icon too.

**SE Icon Studio**, Keen's icon tool [HARD, read in its files; the owner's runs below]: new in the
ModSDK on 2026-11-16 as `Tools\SEIconStudio\SEIconStudio.exe` (a Godot app with SE's shaders ported). Keen's
override file covers every W3 block, so it is probably the tool that made the W3 icons. Agents run it first for any
icon, driving its window with computer use, and check each icon it writes; a failed one goes to Blender [owner,
2026-12-05]. It fits best when a whole mod needs icons (batch runs with glob filters or filter files; "Run Auto", "Run with Pauses", "Start
at"), or when the SBC `<Icon>` paths should follow (option "Update SBC Icon Paths on Export", one DDS per
definition). It reads the game's `Content` folder, the ModSDK folder and a tools folder, all set in Settings before
it loads anything; mods through "Load Mod" as `.mwm` files. Output is a PNG, then the SDK's texconv makes a BC7 sRGB
DDS like SEUT's, into `Textures\GUI\Icons\Cubes\` (or `Components`, `Items`, `Ammo`). texconv needs the Visual C++
2012 runtime. No command-line or headless mode was found, and where its PNGs and mod output land is not confirmed.

**Subparts in Icon Studio** [owner, 2026-12-01]: a turret whose subparts are only an azimuth and an elevation part
renders right. Blocks with other animated subparts usually came out with those parts in the wrong orientation, even
Keen's own torpedo launcher (its hatch). Render those in Blender (`icon_render_bg.py --subparts`, "Without a
window").

**Full colour that matches Keen's icons** [HARD, measured on Blender 5.3; the owner asked for it, 2026-11-22: "make the
lighting match a little closer to keens", "white balance and tone"]. `icon_render_bg.py` does this by default. SEUT's
full colour keeps the compositor lift tuned for its blue look, and AgX flattens it further; a render straight to 128 px
also blurs decals. The script uses view transform Standard, Color Correction gains 1/1, brightness 0, contrast 0.25,
exposure +1.4, key light x1.6 with colour (1, 0.95, 0.95) and no shadow, fill light x0.25. Checked on Keen's small cargo
container, gyroscope and assembler against Keen's icons, and a modded turret against its Icon Studio icon:

| | Before | Now | Keen's |
|---|---|---|---|
| Luminance percentiles 10/50/90 over opaque pixels, mean miss (of 255) | 16 | 6 | |
| Detail (mean step between neighbouring pixels) | 9 to 10 | 13 to 15 | 13 to 16 |

- With the key light's shadow on, the miss is 10 and the turret's 10th percentile falls to 30 against 52. Blender 4.5 is
  reported to show no such shadow from the same rig [SOFT, one comparison, not rerun]; the script turns it off in
  every version.
- A model in darker materials comes out darker. Values tuned until one dark turret matched a lighter one (fill x0.35,
  exposure +2.2) missed these four by 28, nearly all too bright. To tune further, render a vanilla block that shares the model's style
  through the script and compare it with Keen's icon.
- Get contrast and warmth from the lights: a hard tone curve speckled rubber, and a white-balance gain tinted the blacks
  red.

Keen's full colour icons come from Icon Studio, about 75 to 79% fill. Its default camera is 35 degrees up
and 135 around (the 45 degree diagonal; SEUT's default is 20 up), but Keen sets many blocks by hand.

**Keen's icon cameras** [HARD, read in Keen's override file, the copy built into `SEIconStudio.pck`: 438 of its
1,479 entries set a camera]. The file is `default_icon_render_overrides.json` next to `SEIconStudio.exe`, one entry
per subtype: `"cam_rot": [-up, -around, 0]` and an optional `"model_rot": [x, y, z]` that turns the model, in radians.

- 20 up, 155 around is Keen's camera for long, tall and big blocks, not only weapons (87 entries): every turret and
  missile launcher, all thrusters, drills, grinders, ore detectors, the 3x conveyor tubes and pipes, support beams,
  exhaust pipes, the hydrogen engine, assembler, bulk containers and upgrade modules. The radio antenna mast is
  15 up, 160 around.
- Long fixed guns: 20 up, 160 around (small autocannon and assault cannon), 25 up for the artillery, 20 up and 147
  around for the railguns. Pistons 20 to 25 up, 150 around; beacons 30 up and the compact antenna 35 up, both 150.
- Ammo: 40 up, 145 around (35 for torpedoes). Flat things look down further at 135 around: floor slab, interior
  plate and laser antenna 45, steel plate 55, datapad 65. Signs and LCD symbols face on (0 up).
- A subtype without its own entry takes Keen's entry for its TypeId (`LargeMissileTurret#EMPTY_SUBTYPE` and the
  gatling and small launcher ones at 20 up, 155 around; `SmallGatlingGun` and `OxygenTank` 30 up, 155) before the
  35 up default [owner saw a modded missile turret load at 20]. A batch run for a mod therefore needs an entry for
  every block it renders, even one that wants the default.
- For modded blocks, follow these groups [owner, 2026-11-23]. Keep the 155 around: turning the camera round to fill
  the frame pointed barrels at it. Raise a long block from 20 only where that fills clearly more (10% or so), and no
  higher than about 35: 60 up was "way too steep". Turn a long item with `model_rot` instead (a missile pointing down
  to the lower right, like Keen's ammo).

SEUT's own renderer darkens a large block as `renderDistance` grows: use `icon_render_bg.py --fit` for those.

A wheel on a suspension: the wheel's `wheel` dummy goes on the suspension's `electric_motor` dummy, same
orientation; the axle is the mwm +Y. The Left icon is the Right one mirrored across the vertical plane facing the
camera's right (normal along the camera's x axis), which keeps the lights where they are; mirroring the model's own
axis shows the block's other side instead. Rolling a suspension about its axle: Keen draws the wheel at the bottom
of the icon, so put the `electric_motor` dummy below the block's centre. Keen's regular suspension centres it, so a
roll calibrated on it can come out 180 degrees wrong; a modded lifted suspension, with its mount far along the
model's +Z, then shows the wheel above the arm [owner saw every lifted icon upside down]. Pick the roll per model
from where that dummy sits, and calibrate the angle on a vanilla model whose mount is off centre (Keen's compact).
Since Warfare III (1.211) Keen's suspensions use only Right icons: a mod copying an older vanilla definition can
still name a removed `...Left` icon (blank in the G menu) or a retired blue one that is still in the game folder
(check the file's date). Compare the copy's icon with Keen's current definition.

**An icon with the block's lights on** [HARD, read in the material and measured; a hover-engine mod's icons,
2026-11]. SEUT's node group has no emissive colour: Emission Color is the ADD map's green channel (the glow mask),
strength from `Emission Strength`. The library loads `_add` maps as sRGB while the game reads them raw, so a mask
Keen stores at 0.25 reads about 0.05 in Blender and any glow comes out faint. Find which materials the block lights
in its script (`SetEmissiveParts(material, colour, emissivity)`): one mod lit `emissive10` green at 5 and
`emissive11` dark red at 1, which reads as grey; lighting both put green where the owner sees grey [owner]. In a
copy of the group for those materials only: raise G to the power 1/2.2, multiply by that colour into Emission Color
and by that emissivity into Emission Strength, and fade Base Color and Specular IOR Level to 0 under the mask (mask
x4, clamped), or the white base washes the colour out [owner: "too washed out"]. Multiply the strength by Light Path
"Is Camera Ray" as well: in game an emissive part lights nothing else and shows in no reflection [owner: "the green
is reflecting off of other surfaces which isn't how SE works"].

**Chrome like Icon Studio's** [SOFT, matched by eye; owner asked for its reflections]: Icon Studio draws `Chrome`
and `Metal_Shiny` as near mirrors over a dark studio; through SEUT's materials in Cycles they read as satin.
Roughness x0.3 on those materials, plus an HDRI that only glossy rays see (Light Path "Is Glossy Ray" mixes the world
from the plain background to Blender's `datafiles\studiolights\world\studio.exr` at strength 0.6), matched it. City
and courtyard tinted the chrome.

**Rendering a modded `.mwm`**: older mods reuse names like `Material.125` for parts with different textures, so map
parts to library materials by their CM texture, not their name. Icon Studio does not always show a model from the
side its neighbours use: render a family of icons (sizes, armoured variants) facing the same way [owner: a 1x1 icon
facing right "should follow the others and face left"]. Icon Studio crashes with a memory error on `.mwm` files
older than `01157001` [HARD, owner run; those carry 7 more floats per mesh part]. A copy rewritten in the current
format loads, but it froze the owner's PC on one ("extremely unstable"), so render those models in Blender.
