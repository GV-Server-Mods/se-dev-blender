"""Check shading, custom normals, clamped bevels, decal UV area, and coplanar z-fighting across Main and non-BS LODs.

    blender -b <file>.blend --python shading_check.py [-- --strict] [--vanilla <baseline>.json] [scene ...]

Runs six checks across Main and non-BS LOD collections, evaluated with modifiers:
1. Missing custom normals: any smooth mesh (> 6 faces) lacking Weighted Normal / custom split normals.
2. Flat-shaded curved surfaces: >= 4 connected flat faces meeting across shallow 4-34 deg turns (faceted drums/cylinders).
3. Soft folds / tilted flat faces (Main): flat faces > 0.01 m^2 and >= 4 cm wide whose corner normals deviate > 3.5 deg
   from the face normal. Smooth round shapes pass: a face whose neighbours turn on the same way by shallow folds, with
   each corner normal between the normals of the facets that meet there (curved_runs.py).
4. Hard facets on a round shape (Main): ROW or more hard shallow folds in a row, turning the same way.
5. Clamped live Bevel modifiers (Main): live BEVEL with use_clamp_overlap=True whose base mesh has beveled edges
   shorter than half the requested bevel width (silent bevel collapse).
6. Zero-area decal UVs (Main & LODs) and coplanar overlapping faces (Main z-fighting within 0.25 mm).

Sizes are metres in the exported pose, object scale included. A part the user wants faceted carries the custom property
`faceted` (ob["faceted"] = "<their words>"): checks 2 and 4 then print a WARN line. --vanilla: vanilla_baseline.py.

export_prep.py calls survey() before triangulation so export_scenes.py stops when faults remain.
Each scene is evaluated with its own depsgraph: the active scene's one leaves other scenes' modifiers unapplied.
"""
from collections import defaultdict, deque
from dataclasses import dataclass, field
import math
import os
import sys
from typing import Dict, List, Optional, Set, Tuple

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import curved_runs  # noqa: E402
import triangulate  # noqa: E402
from vanilla_baseline import Fault, VanillaModel, source_of, take_options  # noqa: E402

ROW = 3             # hard folds in a row that read as facets; Keen's round parts have at most 2 (18 models measured)
WIDE_AREA = 0.01    # m^2, a face big enough for a lean to show
FACETED = "faceted"
FLAT_CURVE, HARD_FACETS = "flat-shaded curve", "hard facets"
DECAL_PREFIX = ("Atlas", "ButtonsAtlas", "Decals", "Paneling", "TextAtlas")
DECAL_TECH = {"ALPHA_MASKED", "DECAL", "DECAL_NOPREMULT"}


def is_decal_material(material) -> bool:
    if getattr(getattr(material, "seut", None), "technique", "") in DECAL_TECH:
        return True
    return material.name.startswith(DECAL_PREFIX) and material.name != "AtlasGlass"


def is_decal_mesh(obj) -> bool:
    """True when obj is marked as a decal or uses only decal materials."""
    if obj.get("is_decal"):
        return True
    mats = [m for m in obj.data.materials if m is not None]
    return bool(mats) and all(is_decal_material(m) for m in mats)


def shading_collections():
    """Yield (collection, is_main) for Main and non-BS LOD collections."""
    for col in triangulate.exported_collections({"main", "lod"}):
        col_type = col.seut.col_type
        if col_type == "lod":
            ref = getattr(col.seut, "ref_col", None)
            if ref is not None and getattr(getattr(ref, "seut", None), "col_type", "") == "bs":
                continue
        yield col, (col_type == "main")


def _edge_adjacency(me) -> Dict[int, List[Tuple[int, float, bool]]]:
    """Build per-polygon neighbor list (nbr_idx, dihedral_deg, is_sharp)."""
    edge_polys: Dict[Tuple[int, int], List[int]] = defaultdict(list)
    edge_sharp = {tuple(sorted(e.vertices)): bool(e.use_edge_sharp) for e in me.edges}
    for p in me.polygons:
        for key in p.edge_keys:
            edge_polys[key].append(p.index)

    adj: Dict[int, List[Tuple[int, float, bool]]] = defaultdict(list)
    polys = me.polygons
    for k, plist in edge_polys.items():
        if len(plist) != 2:
            continue
        i0, i1 = plist[0], plist[1]
        ang = math.degrees(polys[i0].normal.angle(polys[i1].normal, 0.0))
        sharp = edge_sharp.get(k, False)
        adj[i0].append((i1, ang, sharp))
        adj[i1].append((i0, ang, sharp))
    return adj


def _shown_smooth(me) -> List[bool]:
    """Per polygon: marked smooth, or marked flat with custom normals that lean (some of Keen's models import so)."""
    corners = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", corners)
    corners = corners.reshape(-1, 3)
    lean = math.cos(math.radians(curved_runs.FLAT_DEG))
    return [p.use_smooth or bool((corners[p.loop_start:p.loop_start + p.loop_total] @ np.array(p.normal)).min() < lean)
            for p in me.polygons]


def _curved_components(me, adj, smooth: List[bool], want_smooth: bool, min_deg: float, max_deg: float, min_faces: int = 4) -> Set[int]:
    """Return polygon indices belonging to >= min_faces connected curved strips matching want_smooth."""
    visited: Set[int] = set()
    curved: Set[int] = set()
    polys = me.polygons
    for p in polys:
        if p.index in visited or smooth[p.index] != want_smooth:
            continue
        comp: List[int] = []
        q = deque([p.index])
        visited.add(p.index)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for nb, ang, sharp in adj.get(cur, ()):
                if nb in visited or smooth[nb] != want_smooth:
                    continue
                if want_smooth and sharp:
                    continue
                if min_deg <= ang <= max_deg:
                    visited.add(nb)
                    q.append(nb)
        if len(comp) >= min_faces:
            curved.update(comp)
    return curved


def _tilted_faces(me, surface: curved_runs.Surface, adj, smooth: List[bool],
                  tilt_deg: float) -> Dict[int, float]:
    """-> {face: lean in degrees}, for every wide flat face pulled over by something that is not its own round shape."""
    # min_deg 0: a triangulated quad's two halves meet at 0 degrees; 2.0 cut curves into pairs and flagged every face.
    smooth_curves = _curved_components(me, adj, smooth, want_smooth=True, min_deg=0.0, max_deg=34.0, min_faces=3)
    leaning = np.maximum.reduceat(surface.loop_tilt, surface.start) > tilt_deg
    wide = (surface.face_area > WIDE_AREA) & (surface.face_width > curved_runs.WIDE_M)
    tilted: Dict[int, float] = {}
    for face in np.nonzero(leaning & wide)[0].tolist():
        corners = range(surface.start[face], surface.start[face] + surface.count[face])
        worst = max(surface.loop_tilt[c] for c in corners)
        smooth_folds = [ang for _, ang, sharp in adj.get(face, ()) if not sharp]
        if face in smooth_curves and smooth_folds and worst <= max(smooth_folds) * 0.70 + 1.5:
            continue
        lean = [float(surface.loop_tilt[c]) for c in corners
                if surface.loop_tilt[c] > tilt_deg and not surface.is_curved_corner(c)]
        if lean:
            tilted[face] = max(lean)
    return tilted


def inspect_faults(me, is_main: bool, tilt_deg: float = 3.5, matrix=None) -> List[Fault]:
    """Inspect an evaluated mesh, placed by matrix, and return its shading faults (empty when clean)."""
    n_poly = len(me.polygons)
    if n_poly == 0:
        return []
    faults: List[Fault] = []
    smooth = _shown_smooth(me)
    if any(smooth) and n_poly > 6 and not me.has_custom_normals:
        faults.append(Fault("missing normals", 1, 0.0, "missing custom/weighted normals (apply WeightedNormal FACE_AREA "
                                                       "weight=100 keep_sharp)"))

    adj = _edge_adjacency(me)
    flat_curves = _curved_components(me, adj, smooth, want_smooth=False, min_deg=4.0, max_deg=34.0, min_faces=4)
    if flat_curves:
        faults.append(Fault(FLAT_CURVE, len(flat_curves), 0.0, "flat-shaded curved surface (%d faces)" % len(flat_curves)))
    if not is_main:
        return faults

    surface = curved_runs.Surface(me, matrix)
    if tilted := _tilted_faces(me, surface, adj, smooth, tilt_deg):
        patches = {int(surface.facet_of[face]) for face in tilted}      # a face cut in two is still one smear
        worst = max(tilted.values())
        faults.append(Fault("tilt", len(patches), worst,
                            "flat-face tilt/soft fold (%d faces, max %.1f deg)" % (len(tilted), worst)))
    folds = [len(row) - 1 for row in surface.hard_rows() if len(row) > ROW]
    if folds and not flat_curves:
        faults.append(Fault(HARD_FACETS, sum(folds), 0.0,
                            "hard facets on a round shape (%d hard shallow folds, up to %d in a row, want smoothing)"
                            % (sum(folds), max(folds))))
    return faults


def inspect_mesh(me, is_main: bool, tilt_deg: float = 3.5, matrix=None) -> List[str]:
    """inspect_faults() as descriptions."""
    return [fault.text for fault in inspect_faults(me, is_main, tilt_deg, matrix)]


def check_decal_uv_area(me) -> Optional[Fault]:
    """Flag decal polygons whose UVs collapse to a line (du < 1e-6 or dv < 1e-6 -> flipped normal map)."""
    uv_layer = me.uv_layers.active
    if uv_layer is None:
        return None
    uvs = uv_layer.data
    bad = 0
    for p in me.polygons:
        us = [uvs[li].uv.x for li in p.loop_indices]
        vs = [uvs[li].uv.y for li in p.loop_indices]
        if (max(us) - min(us)) < 1e-6 or (max(vs) - min(vs)) < 1e-6:
            bad += 1
    return Fault("decal UV", bad, 0.0, f"zero-area decal UV ({bad} faces; normal map flips)") if bad else None


def check_clamped_bevels(obj) -> List[Fault]:
    """Flag live BEVEL modifiers with use_clamp_overlap where a base edge is far shorter than requested width."""
    faults: List[Fault] = []
    me = obj.data
    if me is None or not me.edges:
        return faults
    for mod in obj.modifiers:
        if mod.type != "BEVEL" or not mod.show_viewport or not getattr(mod, "use_clamp_overlap", False):
            continue
        if mod.limit_method == "WEIGHT":
            continue
        req = float(mod.width)
        if req <= 1e-4:
            continue
        verts = me.vertices
        shortest = min((verts[e.vertices[0]].co - verts[e.vertices[1]].co).length for e in me.edges)
        if shortest < req * 0.25:
            text = f"clamped Bevel '{mod.name}' (width {req * 1000:.1f} mm vs {shortest * 1000:.2f} mm shortest edge)"
            faults.append(Fault("clamped bevel", 1, 0.0, text))
    return faults


def check_coplanar_zfight(col, dg, dist_tol: float = 0.00025) -> Dict[str, Fault]:
    """-> {part or pair of parts: fault}, for duplicate or flush overlapping faces of Main (within 0.25 mm)."""
    cell = 0.02
    buckets: Dict[Tuple[int, int, int], List[Tuple[str, object, object, float]]] = defaultdict(list)
    hits: Dict[str, int] = defaultdict(int)
    for obj in sorted(col.all_objects, key=lambda o: o.name):
        if obj.type != "MESH" or obj.data is None or obj.data.library or is_decal_mesh(obj):
            continue
        oe = obj.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        try:
            for p in me.polygons:
                if p.area < 1e-4:
                    continue
                c = mw @ p.center
                n = (nm @ p.normal).normalized()
                key = (int(math.floor(c.x / cell)), int(math.floor(c.y / cell)), int(math.floor(c.z / cell)))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            for oname, oc, on, oarea in buckets.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                                if n.dot(on) < 0.9995:
                                    continue
                                if (c - oc).length > 0.001:
                                    continue
                                if abs((c - oc).dot(n)) <= dist_tol and min(p.area, oarea) / max(p.area, oarea) > 0.8:
                                    pair = obj.name if obj.name == oname else f"{oname} <-> {obj.name}"
                                    hits[pair] += 1
                buckets[key].append((obj.name, c, n, p.area))
        finally:
            oe.to_mesh_clear()
    return {k: Fault("z-fight", n, 0.0, f"coplanar duplicate/z-fight ({n} face pair(s))") for k, n in hits.items()}


def scene_depsgraph(sc):
    """Evaluated depsgraph of scene sc; the context's one covers only the active scene."""
    if sc == bpy.context.scene:
        return bpy.context.evaluated_depsgraph_get()
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        return bpy.context.evaluated_depsgraph_get()


@dataclass
class Report:
    """{collection/part: text}: faults stop the export, warnings are for the user to read."""
    faults: Dict[str, str] = field(default_factory=dict)
    warnings: Dict[str, str] = field(default_factory=dict)
    main_parts: Dict[str, List[Fault]] = field(default_factory=dict)

    def add(self, collection: str, part: str, faults: List[Fault], excuses: List[Optional[str]]) -> None:
        for fault, excuse in zip(faults, excuses):
            texts, text = (self.warnings, f"{fault.text} [{excuse}]") if excuse else (self.faults, fault.text)
            key = f"{collection}/{part}"
            texts[key] = f"{texts[key]}; {text}" if key in texts else text


def _part_faults(obj, depsgraph, is_main: bool, tilt_deg: float) -> List[Fault]:
    evaluated = obj.evaluated_get(depsgraph)
    me = evaluated.to_mesh()
    try:
        if is_decal_mesh(obj):
            uv_fault = check_decal_uv_area(me)
            return [uv_fault] if uv_fault else []
        faults = inspect_faults(me, is_main, tilt_deg, evaluated.matrix_world)
        return faults + check_clamped_bevels(obj) if is_main else faults
    finally:
        evaluated.to_mesh_clear()


def _excuse(fault: Fault, part: str, obj, vanilla: List[VanillaModel]) -> Optional[str]:
    """Why the user lets this fault stay, or None."""
    if obj is not None and obj.get(FACETED) and fault.kind in (FLAT_CURVE, HARD_FACETS):
        return f"meant to be faceted: {obj[FACETED]}"
    source = source_of(part, fault, vanilla)
    return f"no worse than {source}" if source else None


def survey(scenes=None, tilt_deg: float = 3.5, vanilla: Optional[List[VanillaModel]] = None) -> Report:
    """Check Main and non-BS LOD meshes, with modifiers evaluated."""
    wanted = set(scenes) if scenes else None
    depsgraphs: Dict[str, object] = {}
    report = Report()
    for col, is_main in shading_collections():
        sc = col.seut.scene
        if wanted is not None and sc.name not in wanted:
            continue
        if sc.name not in depsgraphs:
            depsgraphs[sc.name] = scene_depsgraph(sc)
        dg = depsgraphs[sc.name]
        baseline = (vanilla or []) if is_main else []
        meshes = [o for o in col.all_objects if o.type == "MESH" and o.data is not None and not o.data.library]
        found = [(o.name, o, _part_faults(o, dg, is_main, tilt_deg)) for o in sorted(meshes, key=lambda o: o.name)]
        if is_main:
            found += [(pair, None, [fault]) for pair, fault in check_coplanar_zfight(col, dg).items()]
        for part, obj, faults in found:
            report.add(col.name, part, faults, [_excuse(fault, part, obj, baseline) for fault in faults])
            if is_main and faults:
                report.main_parts.setdefault(part, []).extend(faults)
    return report


def scan(scenes=None, tilt_deg: float = 3.5) -> Dict[str, str]:
    """survey()'s faults alone: {collection/object: faults}."""
    return survey(scenes, tilt_deg).faults


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    vanilla = take_options(argv)
    strict = "--strict" in argv
    scenes = [a for a in argv if not a.startswith("--")] or None
    if triangulate.nothing_to_check():
        print(triangulate.nothing_to_check())
        return 1
    report = survey(scenes=scenes, vanilla=vanilla)
    findings = report.faults
    for key, msg in sorted(report.warnings.items()):
        print(f"SHADING WARN {key}: {msg}")
    if not findings:
        print("SHADING CHECK: PASS (0 faults across Main & LODs)")
        return 0
    print(f"SHADING CHECK: {len(findings)} fault(s)")
    for key, msg in sorted(findings.items()):
        print(f"  {key}: {msg}")
    return 1 if strict else 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
