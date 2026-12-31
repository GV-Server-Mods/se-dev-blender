"""Measure a Keen model with the export's own shading and decal checks, so a model built from its parts is refused only
for what is worse than Keen's. Use it once the user has named the vanilla model and said its faults may stay.

    blender -b --python vanilla_baseline.py -- <ModSDK model>.fbx <out>.json      SEUT loaded, no .blend open
    blender -b <file>.blend --python shading_check.py -- --strict --vanilla <out>.json
    blender -b <file>.blend --python export_scenes.py -- --vanilla <out>.json     repeat --vanilla for each source model

Parts are matched by object name, with or without a .001 suffix, so keep Keen's names on the parts you take. A fault of
a kind Keen's part has, in no more places and no more than SLACK worse, prints as a WARN line for the user; anything
else, and any part with no namesake, still stops the export. Only Main is measured, and only Main is compared.
"""
import contextlib
from dataclasses import dataclass, field
import io
import json
import os
import re
import shutil
import sys
import tempfile
from typing import Dict, Iterable, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
SLACK = 0.5     # degrees or millimetres: the same part measured through another import differs by less
COPY_SUFFIX = re.compile(r"\.\d{3}$")


@dataclass(frozen=True)
class Fault:
    """One kind of fault on one part. count is flat patches for a tilt, else faces, triangles or folds; worst is in
    degrees for a tilt, millimetres for decals, 0 when not measured."""
    kind: str
    count: int
    worst: float
    text: str


@dataclass
class VanillaModel:
    name: str
    parts: Dict[str, List[Fault]] = field(default_factory=dict)

    @classmethod
    def from_json(cls, path: str) -> "VanillaModel":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return cls(data["model"], {part: [Fault(**fault) for fault in faults] for part, faults in data["parts"].items()})

    def to_json(self, path: str) -> None:
        parts = {part: [vars(fault) for fault in faults] for part, faults in sorted(self.parts.items())}
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"model": self.name, "parts": parts}, f, indent=1)

    def has(self, part: str, fault: Fault) -> bool:
        """Keen's part of this name has the same kind of fault, at least as bad."""
        theirs = self.parts.get(part) or self.parts.get(COPY_SUFFIX.sub("", part)) or []
        return any(t.kind == fault.kind and t.count >= fault.count and t.worst + SLACK >= fault.worst for t in theirs)


def load(paths: Iterable[str]) -> List[VanillaModel]:
    return [VanillaModel.from_json(path) for path in paths]


def source_of(part: str, fault: Fault, models: Iterable[VanillaModel]) -> Optional[str]:
    """Name of the vanilla model that shares this fault, or None."""
    return next((model.name for model in models if model.has(part, fault)), None)


def take_options(args: List[str]) -> List[VanillaModel]:
    """Remove every `--vanilla <json>` from a script's arguments and load them."""
    paths = []
    while "--vanilla" in args:
        i = args.index("--vanilla")
        paths.append(args[i + 1])
        del args[i:i + 2]
    return load(paths)


def import_model(fbx: str) -> None:
    """Bring a ModSDK model into Main of a new SEUT scene. SEUT leaves a .glb beside the file, so it gets a copy."""
    import bpy
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    window = bpy.context.window_manager.windows[0]
    window.scene.seut.sceneType = "mainScene"
    window.scene.seut.subtypeId = "Vanilla"
    bpy.ops.scene.recreate_collections()
    layer = window.scene.view_layers[0]
    main = next(c for c in bpy.data.collections if c.seut.scene is window.scene and c.seut.col_type == "main")
    queue = [layer.layer_collection]
    while queue[0].collection != main:
        queue += queue.pop(0).children
    layer.active_layer_collection = queue[0]
    area = next(a for a in window.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    with tempfile.TemporaryDirectory() as folder:
        copy = shutil.copy(fbx, folder)
        with bpy.context.temp_override(window=window, scene=window.scene, view_layer=layer, area=area, region=region):
            with contextlib.redirect_stdout(io.StringIO()):
                getattr(bpy.ops.scene, "import")(filepath=copy)
    if not any(ob.type == "MESH" for ob in main.all_objects):
        raise RuntimeError("SEUT imported no mesh from %s" % fbx)


def main() -> None:
    fbx, out = sys.argv[sys.argv.index("--") + 1:]
    sys.path.insert(0, HERE)
    import export_prep
    import_model(fbx)
    export_prep.prepare(log=lambda line: None)
    model = VanillaModel(os.path.splitext(os.path.basename(fbx))[0], export_prep.main_faults())
    model.to_json(out)
    print("VANILLA BASELINE: %s, %d part(s) with faults -> %s" % (model.name, len(model.parts), out))


if __name__ == "__main__":
    main()
