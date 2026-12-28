# SEUT errors and pre-export checklist

Codes are from `seut_errors.py` in SEUT 1.2.1 [HARD]. The Notifications panel (SEUT main panel, turns red
on error) shows them; `Delete Temporary Files` off keeps `*.mwm.log` for export failures.

## Contents
- Setup prerequisites and the Notifications panel
- When Blender crashes or the MCP connection drops
- Pre-export checklist
- Errors with a fix
- Game load errors from the block SBC
- Warnings

## Setup prerequisites and the Notifications panel [HARD, wiki Installation Guide, Addon Preferences, Notifications]

- If an export reports E012, E013 or missing textures, check the install first: `setup.md`, "Install order" and
  "First-run configuration". A "Rate Limit Exceeded" message from the asset or MwmBuilder download is GitHub
  throttling; wait 30 to 60 minutes.
- The Notifications panel has three levels (INFO, WARNING, ERROR) with an ID and timestamp. Errors link to a
  wiki page per ID (`.../wiki/Modding/Tools/SEUT/Notifications/E0xx`). Hidden types are only filtered, not
  deleted. `Export SEUT Logs` saves the Blender System Console to a file and `Toggle System Console` shows
  problems the panel missed; use them before clearing notifications. The wiki lists E001 to E056 and W001 to
  W020 (this skill's table follows SEUT 1.2.1 source).

## When Blender crashes or the MCP connection drops

Calls fail with "Connection to Blender lost" / WinError 10054, or `get_addon_status` stops answering.

1. **Record two things at the start of every session** [HARD, Windows, Blender 4.5.10: Blender force-killed and
   relaunched], while Blender still answers:
   `bpy.app.binary_path` (the exact `blender.exe`, so nothing has to be guessed for a non-default install)
   and `bpy.data.filepath`. Also save the .blend before each risky script step; a crash loses the rest.
2. **Read the crash log** [HARD, Windows, Blender 4.5.10: `Crate2.crash.txt` and `GatlingTurret.crash.txt` read]:
   `%TEMP%\<blend name>.crash.txt` (stack trace plus the last operators run). A trace through `pyrna_prop_collection_iter_next` means a loop over a live collection while data changed
   (`references/bpy-recipes/moving-parts.md`, "Moving parts between .blend files, LODs from script"). A trace through `bpy_lib_exit`,
   `BKE_blendfile_append` and `BLI_strncpy` came from listing one name twice in a single
   `bpy.data.libraries.load` call (`dst.meshes = ["Body", "Body"]`) [HARD, Blender 4.5.10]. List each name once.
   To compare a mesh before and after an edit, keep a copy in memory
   (`[c.vector.copy() for c in me.corner_normals]`) instead of loading the checkpoint again.
3. **Ask before restarting** [HARD, Windows, Blender 4.5.10] unless the user already said to: it closes their other work and may need
   permission to start a process. If allowed, relaunch with the launcher beside the recorded path (see the
   `blender-launcher.exe` note below), for example
   `Start-Process "<folder of binary_path>\blender-launcher.exe" -ArgumentList '"<blend path>"'` (PowerShell).
   Only the saved state comes back; check `bpy.data.filepath` and the scene list, then redo anything after
   the last save. After `Stop-Process -Force` on `blender.exe`, the file reopens and the MCP answers again within
   about 20 seconds with no click, on an install where the add-on auto-starts its server.
4. **Reconnect** [HARD, Windows, Blender 4.5.10, on an install whose add-on auto-starts its server; SOFT
   otherwise]: poll `get_addon_status` for a short while. If it never answers, the add-on's server is not
   auto-starting on this machine (some installs start it automatically, others do not). Tell the user to open the
   side panel (N) in Blender and press Start MCP Server, or enable the add-on's auto-start option if its
   preferences have one. Do not loop restarts.
5. **Calls time out though Blender is idle** while its panel says the server is running [HARD, Windows, Blender
   5.3, 2026-11-26]: check who holds the port (`netstat -ano | grep :9876`). Several `mcp-for-blender.exe`
   processes connected at once (left over from timed-out calls, another client window or another agent) keep the
   add-on's server busy, so a raw request to the port gets no reply and every new session's connect times out
   after 30 s. Stopping a process needs the user's permission: ask them to restart the server from Blender's side
   panel (or restart Blender), reconnect the MCP in your client, and keep one MCP client on Blender at a time.
   Blender Lab's MCP connected while the community one still timed out.
6. **If the recorded path is missing** [SOFT] (context lost too), look in `C:\Program Files\Blender Foundation\`,
   the Steam library (`steamapps\common\Blender`), or ask the user; do not search the whole drive.

- **Two kinds of Blender MCP server** [HARD, both used]: `references/live-blender.md`, step 1 (Blender
  Lab's returns prints as `stdout` and has no `look`: check a model with `scripts/views.py`, `references/tools.md`, "Use these
  tools first").
- **"Cannot relocate indirectly linked library ...SEUT.blend"** when opening a SEUT file on Blender 5.3 [HARD,
  seen 2026-11-26] is harmless: `Materials.blend` links `SEUT.blend` itself, both libraries load and none is
  missing (`[l for l in bpy.data.libraries if l.is_missing]` is empty).
- **A crash dialog blocks the MCP** [HARD, seen on Windows, Blender 4.5.10]: when Blender crashes, its error
  dialog stays open and the MCP call does not fail; it just waits for a result that never comes. If a call
  hangs, ask the user whether a Blender error window is open; once they close it or click Restart, read the
  crash log and go on from step 3.
- **Check which file reopened** [HARD, seen]: after a crash restart Blender may open an autosave from `%TEMP%`
  instead of the user's file. Compare `bpy.data.filepath` with the path recorded in step 1 and open the right
  one with `bpy.ops.wm.open_mainfile(filepath=...)`.
- **Relaunch with `blender-launcher.exe`, not `blender.exe`** [HARD, tested on Windows 11, Blender 4.5.10]:
  `blender.exe` opens a console window (Windows Terminal on Windows 11) that stays open for the whole session.
  SEUT's tools (MwmBuilder, Havok) run for a fraction of a second and write their progress into that console's
  title bar (`MwmBuilder: 100.0%`), which makes it look like an MwmBuilder window. Closing that window closes
  Blender with no `.crash.txt`. `blender-launcher.exe` in the same folder starts Blender with no console at all,
  and exports still work. Derive its path from `bpy.app.binary_path` (same folder). If Blender was started
  with a console anyway, tell the user not to close it; `Toggle System Console` did not hide it here.
  A Blender that vanishes with no `.crash.txt` was probably closed by the user or by closing that console.

## Pre-export checklist

1. .blend saved (E008), SubtypeId set and unique in the file (E004, E018), ASCII names (E033).
2. Every mesh has a valid UV map with real coordinates (E032, E042, W002) and no empty meshes (W013). This
   includes highlight target meshes and collision meshes (collision UVs: E044).
3. Materials: no custom node trees (E053), texture paths contain `Textures\` (E007), valid resolutions (W004).
4. Collision: at most 10 objects (E022), modifiers applied (E034), rigid body shape allowed (E054), no
   external HKT plus objects (E055), all inside the bounding box.
   - 4a. Each `detector_*` empty covers the whole mesh it highlights (aim areas smaller than the mesh leave dead
     spots in game; `references/interaction-highlights.md`, "Detector size"). Each highlight empty already has its
     `highlight` key (set by `add_highlight_empty`, or by hand): filling `highlight_objects` alone exports no
     highlight [HARD, `seut_export_utils.py`]. Every name in it is a `_section` mesh of the main model.
   - 4b. Each conveyor empty (`detector_conveyorline_N`, or `detector_conveyor_N` where the port opens the
     inventory) sits inside the block cell whose face carries the port, offset from that cell's centre toward the
     neighbour [HARD, game code] (`references/interaction-highlights.md`, "Conveyor connection points").
5. Each exported collection has one unparented top-level object (E031); LOD indexes continuous (E006) and
   distances increasing (E011). `scripts/shading_check.py` (shading, custom normals, clamped bevels, decal UV area,
   coplanar z-fighting) and `scripts/scene_checks.py` (collision, highlights, hierarchy, ASCII, LODs) both pass
   with zero faults — enforced automatically by `scripts/export_scenes.py`, which also fixes LOD base `_section`
   names and prints `scripts/mwm_dummies.py` readback.
6. Paths: Export Folder contains `Models\` (E014), Mod folder set and model path inside it (E045),
   MwmBuilder and Havok paths valid in Addon Preferences (E012, E013).
7. Decal seams, on the whole model and not only the decals you laid: every T-join pointed, every corner mitred,
   no line that fades out or stops inside a plate. Check top-down close renders of each junction and line end,
   inherited and kitbashed lines included (`references/atlas-regions/seams.md`, "Joins and ends", "Inherited seams").
   `scripts/seam_joints.py` reports no broken mitre, no sharp turn, one corner style and no decal face facing into
   its surface ("Check the finished lines"). The decal snap runs last, in memory, at export (`scripts/export_scenes.py`).
8. `export_sbc_type` read back before the export: `'new'` or `'update'` the first time, `'update'` after that
   (`'new'` again writes `<SubtypeId>_1.sbc`) [HARD, `seut_ot_export.py`]: `references/bpy-recipes/export.md`, "Export
   through the MCP".
9. Each `muzzle_*` empty's local +Y points out of the barrel: vanilla and WeaponCore weapons both fire along it
   (`references/silent-failures.md`, "Check every muzzle dummy against the system that fires the weapon").

After the export, before loading the game:

10. Grep the main `.mwm` for each `highlight` name, and each LOD `.mwm` for section names with a `.001` suffix:
   `grep -aoE '[A-Za-z0-9_]+_section(_?[0-9]+)?(\.[0-9]+)?' <file>.mwm` (`references/bpy-recipes/export.md`, "Base
   section names on the LODs").
11. Compare each muzzle with the vanilla `.mwm`, or with the direction you meant, using `scripts/mwm_dummies.py`.
12. No `EMISSIVE PRESET: FAULT` line in the export output, and after any later SBC edit `scripts/sbc_emissive.py` passes:
   a block whose model or subparts have `Emissive` or `Display` parts names an `<EmissiveColorPreset>` (usually
   `Default`), a test block's SBC you write by hand included. Without one its status lamps stay white in game
   [HARD, `MyCubeBlock.cs:810`; owner, Apollo test block, 2026-12-19: "the status light on the sensor on top, its always
   white"] (`references/materials-catalog/emissive.md`, "Emissive presets and colors").
13. Every `DECALS UNDER A SURFACE: LOOK` line in the export output looked at: a count above the last export's, or a
   spot on a surface you edited, is a decal your edit covered (`references/bpy-recipes/decals.md`, "Decal offset").
14. Every `INSIDE-OUT FACES`, `SEE-THROUGH GAPS` and `OVERLAPPING FACES` line in the export output looked at. The other
   checks pass all three. A closed block should have none; an open one keeps a few (Keen's refinery has 9, 18 and 4)
   [HARD, run].
   - Inside out: flip that part's faces. Recalculating normals only guesses on an open shell, such as raised letters
     with no bottom.
   - See-through: where a wall stops at a part with a rounded edge, give the wall a return face at least as deep as the
     rounding, and run a floor about 10 mm in under its walls.
   - Overlapping: `references/bpy-recipes/shaped-parts.md`, "Fixing a flush pair".

## Errors with a fix

| Code | Meaning | Fix |
|---|---|---|
| E002 | SEUT collection missing, excluded or empty | Recreate Collections; include it in the view layer |
| E004 | no SubtypeId | set `scene.seut.subtypeId` |
| E005 | subpart instancing loop | remove the circular subpart link |
| E006 | collection indexes missing | restore the gap (e.g. LOD2 without LOD1) |
| E007 | texture path lacks `Textures\` | move TIF under a `Textures` folder |
| E008 | .blend unsaved | save |
| E011 | LOD distance order wrong | raise the higher LOD's distance |
| E012 / E013 | tool path invalid or wrong file | fix Addon Preferences |
| E014 | export path lacks `Models\` | set Export Folder inside `...\Models\` |
| E017 | FBX exporter RuntimeError | leave Edit Mode, export again |
| E018 | duplicate SubtypeId | rename |
| E022 | over 10 collision objects | merge into convex pieces |
| E023 | mirror empty rotation invalid | try another axis combination |
| E031 | collection has several top-level objects | parent them under one object |
| E032 / E042 | missing or broken UV map | unwrap; UV verts all at (0,0) means broken |
| E033 | non-ASCII characters | rename to ASCII |
| E034 | collision has unapplied modifiers | apply them |
| E037 | Havok `hctFilterManager.dll` not found | install Havok Content Tools 2013 |
| E039 / E050 | Assimp32.dll / VC++ redist missing | install .NET 3.5 SP1, VC++ 2012 x86 |
| E043 / E044 | MWM conversion failed | read `*.mwm.log` (turn `Delete Temporary Files` off first). Seen: `Mesh 'pc' has no UV map/channel` for `<SubtypeId>.hkt.fbx` means a collision mesh has no UVs or all UVs at (0,0): MwmBuilder builds the collision FBX too, so give collision meshes a real UV map (Blender's primitives have one). The main `.mwm` is still written, but without the collision. The same log line comes when every face of one material in an object sits on one UV point, whichever point it is, as on a small lamp glass: spread its UVs a little. One such face beside others of its material only gets the 0-size UV warning [HARD, run]. After a failure the old `.mwm` stays in place and passes every readback. `scripts/export_scenes.py` checks for both and exits 1 on any SEUT error; after an export by hand, check each `.mwm` is newer than its scene |
| E045 | model path outside mod folder | fix Mod / Export paths |
| (no code) | export stops with a Python error, `rigidbody.object_add.poll() Cannot edit hidden object` | the Collision collection or its object is hidden in the viewport (layer collection or object `hide_viewport`). SEUT adds a rigid body to each collision object with an operator. Unhide both for the export and hide them again afterwards [HARD, run]. The `Collision - Main (...)` layer collection is nested under the SEUT one, so `view_layer.layer_collection.children` does not list it: walk the children recursively to find it [HARD, run]. The next clean run removes the FBX and XML files the failed one left |
| E046 | DDS conversion failed | check texture file and `texconv` |
| E053 | custom node tree | use SEUT material; change textures instead |
| E054 | rigid body shape COMPOUND | Box / Sphere / Capsule / Cylinder / Convex Hull |
| E055 | external HKT and objects both present | clear one |

Other codes (E001, E003, E009, E010, E015, E016, E019-E021, E024-E030, E035, E036, E038, E040, E041, E047-E049,
E051, E052) cover import, planets, animation, armatures and tool setup; read the message, it names the target.

## Game load errors from the block SBC

SEUT writes only the SBC fields it owns; an `'update'` export keeps the components, PCU and other values you add
[HARD, `seut_ot_export.py`; `references/bpy-recipes/export.md`, "Export through the MCP"]. Only the game reads those values, so
these errors show only when the world loads.

| Symptom in game | Cause | Fix |
|---|---|---|
| `MOD_CRITICAL_ERROR ... MOD SKIPPED, Cannot load definition file`, naming a file you did not touch | the whole mod is skipped when any of its files fails to read, and the message names the file the loader stopped on, not the one at fault. The real error is in `SpaceEngineers.log` under `Exception during objectbuilder read` | read the exception lines after that entry |
| that log entry says `OverflowException: Value was either too large or too small for a UInt16`, in `CubeBlockComponent` | a `<Component Subtype="..." Count="..."/>` above 65,535: `Count` is a `ushort` [HARD, `MyObjectBuilder_CubeBlockDefinition.CubeBlockComponent`; a count of 100,000 skipped a whole mod in game] | split it into several entries of the same subtype, each at most 65,535 (vanilla repeats subtypes the same way); the total, mass and build cost stay the same |

## Warnings

| Code | Meaning |
|---|---|
| W001 / W020 | subpart grid size differs from parent / subpart empties cannot export to another grid |
| W002 | many UV verts at (0,0), shading may break |
| W004 | texture resolution not power of two |
| W005-W007 | empty without parent / parent has parent / highlight parent mismatch |
| W012 | DLC material; the export goes on, and the game does not check materials (`references/materials-catalog/paint-decal-dlc.md`, "DLC materials (W012)") |
| W013 | object without geometry |
| W014 / W019 | texture slot empty / texture unsupported by the technique |
