"""Find block definitions whose model has state lamps but that name no EmissiveColorPreset. Plain Python:

    python sbc_emissive.py <model.mwm> [...]      checks the block SBCs of the mod each model sits in

A model part on the material `Emissive` or `Display` takes the block's state colours (Working green, Disabled red)
only when the block's SBC names an `<EmissiveColorPreset>`; without one the generic block code never applies them,
and the lamp keeps its texture's colour [HARD, decompiled MyCubeBlock.cs:810, UsesEmissivePreset]. Rule and
presets: references/materials-catalog/emissive.md, "Emissive presets and colors". export_scenes.py runs it.
"""
from __future__ import annotations

import glob
import os
import re
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwm_mesh  # noqa: E402

PRESET_MATERIALS = {"Emissive", "Display"}
DEFINITION_RE = re.compile(r"<Definition\b.*?</Definition>", re.S)
MODEL_RE = re.compile(r"<Model>\s*([^<]+?)\s*</Model>")
SUBTYPE_RE = re.compile(r"<SubtypeId>\s*([^<]*?)\s*</SubtypeId>")
PRESET_RE = re.compile(r"<EmissiveColorPreset>\s*\S[^<]*</EmissiveColorPreset>")


@dataclass
class MissingPreset:
    sbc: str
    subtype_id: str
    model: str


def preset_materials(mwm: str) -> list[str]:
    """Names of the preset-driven lamp materials the model's parts use."""
    _, parts = mwm_mesh.read(mwm)
    return sorted({material for material, _, _ in parts if material in PRESET_MATERIALS})


def mod_root(path: str) -> str | None:
    """The mod folder above a model path: the parent of its last `Models` folder."""
    parts = os.path.normpath(os.path.abspath(path)).split(os.sep)
    lowered = [p.lower() for p in parts]
    if "models" not in lowered:
        return None
    last = len(lowered) - 1 - lowered[::-1].index("models")
    return os.sep.join(parts[:last])


def missing_presets(mod_dir: str, model_names: list[str]) -> list[MissingPreset]:
    """Block definitions under mod_dir/Data whose <Model> file is one of model_names and that name no preset."""
    names = {n.lower() for n in model_names}
    found = []
    for sbc in sorted(glob.glob(os.path.join(mod_dir, "Data", "**", "*.sbc"), recursive=True)):
        with open(sbc, encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
        for definition in DEFINITION_RE.findall(text):
            found.extend(_check_definition(sbc, definition, names))
    return found


def _check_definition(sbc: str, definition: str, names: set[str]) -> list[MissingPreset]:
    model = MODEL_RE.search(definition)
    if not model or PRESET_RE.search(definition):
        return []
    file_name = os.path.basename(model.group(1).replace("\\", "/"))
    if file_name.lower() not in names:
        return []
    subtype = SUBTYPE_RE.search(definition)
    return [MissingPreset(sbc, subtype.group(1) if subtype else "?", file_name)]


def report(main_mwms: list[str], lamp_mwms: list[str]) -> list[str]:
    """Lines for each main model whose block needs a preset: lamps on lamp_mwms (main or subparts), none in its SBC."""
    lamps = {os.path.basename(m): preset_materials(m) for m in lamp_mwms if os.path.isfile(m)}
    lamps = {m: mats for m, mats in lamps.items() if mats}
    if not lamps:
        return ["EMISSIVE PRESET: OK (no part on Emissive or Display)"]
    lines = []
    for mwm in main_mwms:
        root = mod_root(mwm)
        if root is None or not os.path.isdir(os.path.join(root, "Data")):
            lines.append("EMISSIVE PRESET: CHECK BY HAND, no mod Data folder above %s; lamps on %s" % (mwm, lamps))
            continue
        for miss in missing_presets(root, [os.path.basename(mwm)]):
            lines.append("EMISSIVE PRESET: FAULT %s in %s shows %s with lamps on %s but names no "
                         "<EmissiveColorPreset>: its status lamps will not change colour in game"
                         % (miss.subtype_id, miss.sbc, miss.model, lamps))
    return lines or ["EMISSIVE PRESET: OK (every block showing these models names a preset)"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for line in report(sys.argv[1:], sys.argv[1:]):
        print(line)
