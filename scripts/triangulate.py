"""Split every exported face with more than three corners into triangles, keeping each corner's normal, UVs and
material. export_prep.py runs it in memory at export; the .blend keeps its faces as modelled. Blender 4.1 or later.

The export splits faces into triangles itself and gets some wrong [HARD, .mwm read back against the .blend,
2026-12-02]: a 12-cornered bevel strip with 8 corners in a line along one edge reached the .mwm as one real triangle
and a fan of zero-area ones, so half of it was a hole in game while the .blend looked right. Decimated LODs lost
concave faces and bent quads the same way. Blender's own split covers every face, so the exporter gets triangles
only. Collision meshes are left alone: Havok builds its own shapes from them.

    blender -b <file>.blend --python triangulate.py        reports the faces export_prep.py would split

exported_collections() and exported_meshes() also serve drop_degenerate.py and export_prep.py.
"""
import math

import bmesh
import bpy

KEEP = "tri_keep_normal"
EXPORTED = {"main", "lod", "bs"}     # SEUT's col_type; collision is "hkt", the parent "SEUT (...)" collection "seut"


def exported_collections(types=EXPORTED):
    """Every SEUT scene's collections of these types: Main, LODs (build-stage LODs too) and build stages."""
    for sc in bpy.data.scenes:
        for c in sc.collection.children_recursive:
            if hasattr(c, "seut") and c.seut.scene is sc and c.seut.col_type in types:
                yield c


def nothing_to_check():
    """A line to print, and a reason to fail, when the file has no exported mesh: a pass there would mean nothing."""
    if exported_meshes():
        return ""
    return ("NOTHING CHECKED: no mesh in a SEUT Main, LOD or build-stage collection (a builder's plain output, or "
            "Blender started with --factory-startup, which leaves SEUT out)")


def exported_meshes():
    """-> {mesh: first object using it} for every local mesh in an exported collection; collision is left out."""
    out = {}
    for c in exported_collections():
        for o in c.all_objects:
            me = o.data if o.type == "MESH" else None
            if me is not None and not me.library and me not in out:
                out[me] = o
    return out


def split(me):
    """Triangulate me in place; -> (faces before, faces after, area change m², worst normal change in degrees)."""
    n0, a0 = len(me.polygons), sum(p.area for p in me.polygons)
    cn = [c.vector[:] for c in me.corner_normals]
    att = me.attributes.new(KEEP, "FLOAT_VECTOR", "CORNER")
    att.data.foreach_set("vector", [x for v in cn for x in v])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY",
                          ngon_method="BEAUTY")
    bm.to_mesh(me)
    bm.free()
    att = me.attributes[KEEP]
    flat = [0.0] * (3 * len(me.loops))
    att.data.foreach_get("vector", flat)
    keep = [tuple(flat[i:i + 3]) for i in range(0, len(flat), 3)]
    me.attributes.remove(att)
    me.normals_split_custom_set(keep)
    me.update()
    worst = max((math.degrees(c.vector.angle(k, 0.0)) for c, k in zip(me.corner_normals, keep)
                 if sum(x * x for x in k) > 0.5), default=0.0)
    return n0, len(me.polygons), sum(p.area for p in me.polygons) - a0, worst


if __name__ == "__main__":
    if nothing_to_check():
        raise SystemExit(nothing_to_check())
    todo = {me: o for me, o in exported_meshes().items() if any(p.loop_total > 3 for p in me.polygons)}
    print("TRIANGULATE meshes %d, faces over 3 corners %d" % (
        len(todo), sum(1 for me in todo for p in me.polygons if p.loop_total > 3)))
