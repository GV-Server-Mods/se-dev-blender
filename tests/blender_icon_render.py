"""icon_render_bg.py: the default icon has the Keen lighting, --blue keeps SEUT's, and the shrunk edge keeps its colour.

    blender -b --factory-startup --python tests/blender_icon_render.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import runpy
import sys
import tempfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fake_seut  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(HERE), "scripts", "icon_render_bg.py")
SIZE = 32
CUBE = [(x, y, z) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def render(out: str, *flags: str) -> dict:
    """Run the script as Blender would; its globals."""
    sys.argv = ["blender", "--", out, str(SIZE), *flags]
    return runpy.run_path(SCRIPT)


def pixels(path: str) -> tuple[tuple[int, int], list[float]]:
    image = bpy.data.images.load(path)
    return tuple(image.size), image.pixels[:]


def check_styles(folder: str) -> list[str]:
    faults = []
    bpy.context.scene.view_settings.view_transform = "AgX"
    for flags, view, shadow in ((("--blue",), "AgX", True), (("--scene-style",), "AgX", True), ((), "Standard", False)):
        out = os.path.join(folder, "icon.png")
        run = render(out, *flags)
        found = run["sc"].view_settings.view_transform, run["lights"]["Key Light"].use_shadow
        if found != (view, shadow):
            faults.append(f"{flags or 'default'}: view transform and key shadow are {found}, not {(view, shadow)}")
        size, px = pixels(out)
        if size != (SIZE, SIZE) or max(px[3::4]) < 0.99:
            faults.append(f"{flags or 'default'}: a {size} picture with alpha up to {max(px[3::4]):.2f}")
    return faults


def check_edge(folder: str) -> list[str]:
    """One red pixel beside three clear black ones shrinks to clear red, not dark red."""
    path = os.path.join(folder, "edge.png")
    image = bpy.data.images.new("Edge", 2, 2, alpha=True)
    image.pixels = [1.0, 0.0, 0.0, 1.0] + [0.0] * 12
    image.filepath_raw, image.file_format = path, "PNG"
    image.save()
    render(os.path.join(folder, "icon.png"))["shrink"](path, 1, 2)
    red, alpha = pixels(path)[1][0::3]
    return [] if red > 0.98 and abs(alpha - 0.25) < 0.01 else [f"edge pixel: red {red:.2f}, alpha {alpha:.2f}"]


def main() -> int:
    fake_seut.register()
    fake_seut.add_mesh(fake_seut.new_main(), "Cube", CUBE, FACES, [fake_seut.material("Grey")])
    with tempfile.TemporaryDirectory() as folder:
        faults = check_styles(folder) + check_edge(folder)
    print("\n".join(f"FAIL: {f}" for f in faults) or "PASS: icon styles, size and edge colour")
    return 1 if faults else 0


sys.exit(main())
