"""mwm_vs_blend.compare() finds every long thin triangle the .mwm holds, and still reports one that is really missing, and reads
an item scene in the axes SEUT exports it in.

    blender -b --factory-startup --python tests/blender_mwm_vs_blend.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import sys
import tempfile

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts")]
import fake_seut  # noqa: E402

fake_seut.register()
import mwm_vs_blend  # noqa: E402

Triangle = tuple[int, int, int]
SLIVERS = 200
LENGTH, WIDTH = 5.85, 0.013     # m


def sliver(seed: int) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    at, (along, across) = rng.uniform(-3, 3, 3), rng.normal(size=(2, 3))
    along /= np.linalg.norm(along)
    across -= along * (across @ along)
    across /= np.linalg.norm(across)
    return [at, at + along * LENGTH, at + along * LENGTH * rng.random() + across * WIDTH]


def quiet(_line: str) -> None:
    pass


def missing(folder: str, positions: list[tuple[float, float, float]], held: list[Triangle]) -> int:
    mwm_vs_blend.read = lambda _path: (positions, [("Paint", "", held)])
    return mwm_vs_blend.compare(folder, log=quiet)


def main() -> int:
    scene = bpy.context.scene
    scene.seut.sceneType = "subpart"
    faces: list[Triangle] = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(SLIVERS)]
    vertices = [corner for i in range(SLIVERS) for corner in sliver(i)]
    body = fake_seut.add_mesh(fake_seut.new_main(), "Body", vertices, faces, [fake_seut.material("Paint")])
    bpy.context.view_layer.update()
    stored = [(v.co.x, v.co.z, -v.co.y) for v in body.data.vertices]    # undoes compare()'s subpart axes
    turned: list[Triangle] = [(f[i % 3], f[(i + 1) % 3], f[(i + 2) % 3]) for i, f in enumerate(faces)]
    with tempfile.TemporaryDirectory() as folder:
        open(os.path.join(folder, scene.name + ".mwm"), "wb").close()
        found = {"all held": missing(folder, stored, turned), "one lost": missing(folder, stored, turned[:-1])}
    scene.seut.sceneType = "item"
    as_item = [(-v.co.x, v.co.z, v.co.y) for v in body.data.vertices]   # undoes compare()'s main and item axes
    with tempfile.TemporaryDirectory() as folder:
        open(os.path.join(folder, scene.name + ".mwm"), "wb").close()
        found["item scene"] = missing(folder, as_item, turned)
    print(found)
    ok = found == {"all held": 0, "one lost": 1, "item scene": 0}
    if not ok:
        print("FAIL: expected 0, 1 and 0 missing")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
