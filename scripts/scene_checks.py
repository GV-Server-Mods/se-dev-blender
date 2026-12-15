"""Check SEUT scene integrity before export: collision, highlights, hierarchy, ASCII names, and LOD setup.

    blender -b <file>.blend --python scene_checks.py [-- --strict] [scene ...]

Covers the deterministic rules in references/errors.md and references/silent-failures.md:
- Collision (E022, E034, E054, silent cube fallback): <= 10 shapes, no unapplied modifiers, allowed rigid-body
  shape, applied rotation and scale, all vertices inside bBox_X/Y/Z.
- Highlights (detector_*): every name in the `highlight` property exists as a `_section` mesh in Main, and the
  detector's exported unit-cube box covers the target mesh's world bounds.
- Hierarchy, naming and LODs (E006, E011, E031, E033, W013): ASCII-only SubtypeId/object/mesh/material names,
  one unparented top-level object per exported collection, no empty meshes, continuous LOD indexes with
  strictly increasing distances.

export_prep.check() calls check_all() so export_scenes.py stops before writing when any check fails.
"""
from collections import defaultdict
import os
import sys
from typing import Dict, List, Optional, Set, Tuple

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import triangulate  # noqa: E402

ALLOWED_RB_SHAPES = {"BOX", "SPHERE", "CAPSULE", "CYLINDER", "CONVEX_HULL"}


def _seut_scenes(names: Optional[List[str]] = None):
    wanted: Optional[Set[str]] = set(names) if names else None
    for sc in bpy.data.scenes:
        if wanted is not None and sc.name not in wanted:
            continue
        has_main = any(
            hasattr(c, "seut") and c.seut.scene is sc and c.seut.col_type == "main"
            for c in sc.collection.children_recursive
        )
        if has_main:
            # A scene that is not active keeps stale world matrices until its view layer updates.
            sc.view_layers[0].update()
            yield sc


def _is_ascii(text: str) -> bool:
    return all(ord(ch) < 128 for ch in text)


def check_collision(scenes: Optional[List[str]] = None) -> Dict[str, str]:
    """Validate Collision (hkt) collections against SEUT and Havok rules."""
    issues: Dict[str, str] = {}
    for sc in _seut_scenes(scenes):
        s = sc.seut
        cell = 2.5 if s.gridScale == "large" else 0.5
        hx = 0.5 * s.bBox_X * cell + 0.002
        hy = 0.5 * s.bBox_Y * cell + 0.002
        hz = 0.5 * s.bBox_Z * cell + 0.002
        for col in sc.collection.children_recursive:
            if not (hasattr(col, "seut") and col.seut.scene is sc and col.seut.col_type == "hkt"):
                continue
            meshes = [o for o in col.all_objects if o.type == "MESH"]
            if len(meshes) > 10:
                issues[col.name] = f"E022: {len(meshes)} collision objects (max 10)"
            for o in sorted(meshes, key=lambda x: x.name):
                errs: List[str] = []
                if o.modifiers:
                    errs.append(f"E034: unapplied modifiers {[m.name for m in o.modifiers]}")
                rb = o.rigid_body
                if rb is None:
                    errs.append("missing rigid_body")
                elif rb.collision_shape not in ALLOWED_RB_SHAPES:
                    errs.append(f"E054: disallowed shape {rb.collision_shape}")
                if any(abs(a) > 1e-3 for a in o.rotation_euler):
                    errs.append("unapplied rotation (Havok ignores collision rotation)")
                if any(abs(c - 1.0) > 1e-3 for c in o.scale):
                    errs.append("unapplied scale on collision object")
                if o.data and o.data.vertices:
                    pts = [o.matrix_world @ v.co for v in o.data.vertices]
                    ox = max(abs(p.x) for p in pts)
                    oy = max(abs(p.y) for p in pts)
                    oz = max(abs(p.z) for p in pts)
                    if ox > hx or oy > hy or oz > hz:
                        errs.append(
                            f"outside bbox ({ox:.3f},{oy:.3f},{oz:.3f}) > ({hx - 0.002:.3f},{hy - 0.002:.3f},{hz - 0.002:.3f})"
                        )
                if errs:
                    issues[f"{col.name}/{o.name}"] = "; ".join(errs)
    return issues


def _world_aabb(points: List[Vector]) -> Tuple[Vector, Vector]:
    mn = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    mx = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    return mn, mx


def check_highlights(scenes: Optional[List[str]] = None, tol: float = 0.025) -> Dict[str, str]:
    """Validate detector_* highlight targets and detector box coverage."""
    issues: Dict[str, str] = {}
    for sc in _seut_scenes(scenes):
        main_col = next(
            (c for c in sc.collection.children_recursive
             if hasattr(c, "seut") and c.seut.scene is sc and c.seut.col_type == "main"),
            None,
        )
        if main_col is None:
            continue
        main_meshes = {o.name: o for o in main_col.all_objects if o.type == "MESH"}
        for o in sorted(main_col.all_objects, key=lambda x: x.name):
            if o.type != "EMPTY" or not o.name.startswith("detector_"):
                continue
            hl_raw = o.get("highlight")
            if not hl_raw:
                continue
            names = [n.strip() for n in str(hl_raw).split(";") if n.strip()]
            mw = o.matrix_world
            e_pts = [mw @ Vector((sx * 0.5, sy * 0.5, sz * 0.5)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            emn, emx = _world_aabb(e_pts)
            errs: List[str] = []
            for name in names:
                if "_section" not in name:
                    errs.append(f"target '{name}' lacks '_section' in name")
                target = main_meshes.get(name)
                if target is None:
                    errs.append(f"target '{name}' missing from Main")
                    continue
                if not target.data or not target.data.vertices:
                    continue
                t_pts = [target.matrix_world @ v.co for v in target.data.vertices]
                tmn, tmx = _world_aabb(t_pts)
                miss = max(
                    max(0.0, emn[i] - tmn[i], tmx[i] - emx[i]) for i in range(3)
                )
                if miss > tol:
                    errs.append(f"detector does not cover '{name}' by {miss * 1000:.0f} mm")
            if errs:
                issues[f"{main_col.name}/{o.name}"] = "; ".join(errs)
    return issues


def check_hierarchy_and_lods(scenes: Optional[List[str]] = None) -> Dict[str, str]:
    """Validate ASCII names (E033), single root per collection (E031), non-empty meshes (W013), and LOD order (E006/E011)."""
    issues: Dict[str, str] = {}
    for sc in _seut_scenes(scenes):
        if not _is_ascii(sc.seut.subtypeId or ""):
            issues[sc.name] = f"E033: non-ASCII SubtypeId '{sc.seut.subtypeId}'"
        lods_by_ref: Dict[str, List[Tuple[int, float, str]]] = defaultdict(list)
        for col in sc.collection.children_recursive:
            if not (hasattr(col, "seut") and col.seut.scene is sc):
                continue
            ctype = col.seut.col_type
            if ctype not in triangulate.EXPORTED:
                continue
            objs = list(col.all_objects)
            if not objs:
                continue
            roots = [o for o in objs if o.parent is None]
            if len(roots) > 1:
                issues[col.name] = f"E031: {len(roots)} unparented top-level objects ({[o.name for o in roots[:4]]})"
            for o in objs:
                if not _is_ascii(o.name):
                    issues[f"{col.name}/{o.name}"] = "E033: non-ASCII object name"
                if o.type == "MESH":
                    if o.data is None or len(o.data.polygons) == 0:
                        issues[f"{col.name}/{o.name}"] = "W013: empty mesh (0 faces)"
                    else:
                        if not _is_ascii(o.data.name):
                            issues[f"{col.name}/{o.name}"] = f"E033: non-ASCII mesh name '{o.data.name}'"
                        for m in o.data.materials:
                            if m and not _is_ascii(m.name):
                                issues[f"{col.name}/{o.name}"] = f"E033: non-ASCII material name '{m.name}'"
            if ctype == "lod":
                ref = getattr(col.seut, "ref_col", None)
                ref_name = ref.name if ref is not None else "Main"
                lods_by_ref[ref_name].append((int(col.seut.type_index), float(col.seut.lod_distance), col.name))
        for ref_name, entries in lods_by_ref.items():
            entries.sort(key=lambda x: x[0])
            idxs = [e[0] for e in entries]
            if idxs != list(range(1, len(idxs) + 1)):
                issues[f"{sc.name}/{ref_name}"] = f"E006: non-continuous LOD indexes {idxs}"
            dists = [e[1] for e in entries]
            for i in range(1, len(dists)):
                if dists[i] <= dists[i - 1]:
                    issues[entries[i][2]] = f"E011: LOD distance {dists[i]} <= previous {dists[i - 1]}"
    return issues


def check_all(scenes: Optional[List[str]] = None) -> Dict[str, Dict[str, str]]:
    """Run all scene integrity checks; -> {category: {item: message}}."""
    return {
        "collision (E022, E034, E054, bbox)": check_collision(scenes),
        "highlights (detector_* targets & bounds)": check_highlights(scenes),
        "hierarchy / LODs / ASCII (E006, E011, E031, E033, W013)": check_hierarchy_and_lods(scenes),
    }


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    strict = "--strict" in argv
    scenes = [a for a in argv if not a.startswith("--")] or None
    results = check_all(scenes)
    total = sum(len(v) for v in results.values())
    if total == 0:
        print("SCENE CHECKS: PASS (0 faults)")
        return 0
    print(f"SCENE CHECKS: {total} fault(s)")
    for cat, items in results.items():
        for k, msg in sorted(items.items()):
            print(f"  [{cat}] {k}: {msg}")
    return 1 if strict else 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
