"""Check shading and custom normals on Main and non-BS LOD collections (references/bpy-recipes/bevels-shading.md).

    blender -b <file>.blend --python shading_check.py [-- --strict]

Runs three checks on every non-decal mesh in Main and non-BS LOD collections, evaluated with modifiers:
1. Missing custom normals: any smooth mesh (> 6 faces) lacking Weighted Normal / custom split normals.
2. Flat-shaded curved surfaces: >= 4 connected flat faces meeting across shallow 4-34 deg turns (faceted drums/cylinders).
3. Soft folds / tilted flat faces (Main): flat faces > 0.01 m^2 and >= 4 cm wide whose corner normals deviate > 3 deg
   from the face normal (uniform smooth cylinder rings are excluded automatically).

export_prep.py calls scan() before triangulation so export_scenes.py stops when shading faults remain.
"""
from collections import defaultdict, deque
import math
import os
import sys
from typing import Dict, List, Set, Tuple

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import triangulate  # noqa: E402

DECAL_PREFIX = ("Atlas", "ButtonsAtlas", "Decals", "Paneling", "TextAtlas")
DECAL_TECH = {"ALPHA_MASKED", "DECAL", "DECAL_NOPREMULT"}


def is_decal_mesh(obj) -> bool:
    """True when obj is marked as a decal or uses only decal materials."""
    if obj.get("is_decal"):
        return True
    mats = [m for m in obj.data.materials if m is not None]
    if not mats:
        return False
    for m in mats:
        tech = getattr(getattr(m, "seut", None), "technique", "")
        if tech in DECAL_TECH:
            continue
        if m.name.startswith(DECAL_PREFIX) and m.name != "AtlasGlass":
            continue
        return False
    return True


def shading_collections():
    """Yield (collection, is_main) for Main and non-BS LOD collections."""
    for col in triangulate.exported_collections({"main", "lod"}):
        col_type = col.seut.col_type
        if col_type == "lod":
            ref = getattr(col.seut, "ref_col", None)
            if ref is not None and getattr(getattr(ref, "seut", None), "col_type", "") == "bs":
                continue
        yield col, (col_type == "main")


def _edge_adjacency(me) -> Tuple[Dict[int, List[Tuple[int, float, bool]]], Dict[int, float]]:
    """Build per-polygon neighbor list (nbr_idx, dihedral_deg, is_sharp) and per-polygon max edge length."""
    edge_polys: Dict[Tuple[int, int], List[int]] = defaultdict(list)
    edge_sharp: Dict[Tuple[int, int], bool] = {}
    for e in me.edges:
        k = (e.vertices[0], e.vertices[1]) if e.vertices[0] < e.vertices[1] else (e.vertices[1], e.vertices[0])
        edge_sharp[k] = bool(e.use_edge_sharp)
    max_edge: Dict[int, float] = {}
    verts = me.vertices
    for p in me.polygons:
        vs = list(p.vertices)
        longest = 0.0
        n = len(vs)
        for i in range(n):
            a, b = vs[i], vs[(i + 1) % n]
            k = (a, b) if a < b else (b, a)
            edge_polys[k].append(p.index)
            elen = (verts[a].co - verts[b].co).length
            if elen > longest:
                longest = elen
        max_edge[p.index] = longest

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
    return adj, max_edge


def _curved_components(me, adj, want_smooth: bool, min_deg: float, max_deg: float, min_faces: int = 4) -> Set[int]:
    """Return polygon indices belonging to >= min_faces connected curved strips matching want_smooth."""
    visited: Set[int] = set()
    curved: Set[int] = set()
    polys = me.polygons
    for p in polys:
        if p.index in visited or bool(p.use_smooth) != want_smooth:
            continue
        comp: List[int] = []
        q = deque([p.index])
        visited.add(p.index)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for nb, ang, sharp in adj.get(cur, ()):
                if nb in visited or bool(polys[nb].use_smooth) != want_smooth:
                    continue
                if want_smooth and sharp:
                    continue
                if min_deg <= ang <= max_deg:
                    visited.add(nb)
                    q.append(nb)
        if len(comp) >= min_faces:
            curved.update(comp)
    return curved


def inspect_mesh(me, is_main: bool, tilt_deg: float = 3.5) -> List[str]:
    """Inspect an evaluated mesh and return a list of shading fault descriptions (empty when clean)."""
    n_poly = len(me.polygons)
    if n_poly == 0:
        return []
    faults: List[str] = []
    has_smooth = any(p.use_smooth for p in me.polygons)
    if has_smooth and n_poly > 6 and not me.has_custom_normals:
        faults.append("missing custom/weighted normals (apply WeightedNormal FACE_AREA weight=100 keep_sharp)")

    adj, max_edge = _edge_adjacency(me)
    flat_curves = _curved_components(me, adj, want_smooth=False, min_deg=4.0, max_deg=34.0, min_faces=4)
    if flat_curves:
        faults.append("flat-shaded curved surface (%d faces)" % len(flat_curves))

    if not is_main:
        return faults

    smooth_curves = _curved_components(me, adj, want_smooth=True, min_deg=2.0, max_deg=34.0, min_faces=3)
    cn = me.corner_normals
    tilted: List[float] = []
    for p in me.polygons:
        if p.area <= 0.01:
            continue
        longest = max_edge.get(p.index, 0.0)
        if longest <= 0.0 or (p.area / longest) <= 0.04:
            continue
        dev = max(math.degrees(cn[li].vector.angle(p.normal, 0.0)) for li in p.loop_indices)
        if dev <= tilt_deg:
            continue
        if p.index in smooth_curves:
            smooth_angs = [ang for _, ang, sh in adj.get(p.index, ()) if not sh]
            if smooth_angs and dev <= max(smooth_angs) * 0.70 + 1.5:
                continue
        tilted.append(dev)
    if tilted:
        faults.append("flat-face tilt/soft fold (%d faces, max %.1f deg)" % (len(tilted), max(tilted)))
    return faults


def scan(scenes=None, tilt_deg: float = 3.5) -> Dict[str, str]:
    """Scan Main and non-BS LOD meshes (with modifiers evaluated); -> {collection/object: faults}."""
    dg = bpy.context.evaluated_depsgraph_get()
    wanted = set(scenes) if scenes else None
    findings: Dict[str, str] = {}
    for col, is_main in shading_collections():
        if wanted is not None and col.seut.scene.name not in wanted:
            continue
        for obj in sorted(col.all_objects, key=lambda o: o.name):
            if obj.type != "MESH" or obj.data is None or obj.data.library or is_decal_mesh(obj):
                continue
            oe = obj.evaluated_get(dg)
            me = oe.to_mesh()
            try:
                faults = inspect_mesh(me, is_main=is_main, tilt_deg=tilt_deg)
            finally:
                oe.to_mesh_clear()
            if faults:
                findings[f"{col.name}/{obj.name}"] = "; ".join(faults)
    return findings


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    strict = "--strict" in argv
    scenes = [a for a in argv if not a.startswith("--")] or None
    findings = scan(scenes=scenes)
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
