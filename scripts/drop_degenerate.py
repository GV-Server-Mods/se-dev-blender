"""Drop zero-area faces and merge zero-length edges in every exported mesh, keeping every other corner's normal.
export_prep.py runs it in memory at export, after the triangle split; --apply fixes the .blend itself. Blender 4.1
or later.

MwmBuilder loads the exported FBX with Assimp's FindInvalidData step [HARD, MwmBuilder's code read]: one zero-length
normal in a material's mesh makes Assimp throw that mesh's whole normal array away and rebuild it from the faces.
A turret's plinth had 64 zero-area faces in one material after a buried-face cull, so it exported with about half
its normals pointing in and drew near black (2026-12-02). A zero-area face covers nothing, so deleting it changes no
surface. A zero-length edge (two vertices on one point, often left by deletes or merges) leaves its corners with no
normal at all, so its two ends are merged.

    blender -b <file>.blend --python drop_degenerate.py -- [--apply]

Without --apply it only reports. With it, it fixes the meshes and saves the file.
"""
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.modules.pop("triangulate", None)     # a worker may cache a stale copy or a project's own tool
from triangulate import exported_meshes, nothing_to_check  # noqa: E402

AREA = 1e-8     # m²; a real face, even a thin bevel strip or decal piece, is far larger
EDGE = 1e-6     # m; an edge this short joins two vertices on one point


def scan():
    """-> {mesh name: (object name, [face indices under AREA], zero-length edges, kept corners with a zero normal)}"""
    out = {}
    for me, o in exported_meshes().items():
        tiny = [p.index for p in me.polygons if p.area < AREA]
        bad = set(tiny)
        short = sum(1 for e in me.edges if (me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length < EDGE)
        zero = sum(1 for p in me.polygons if p.index not in bad
                   for li in p.loop_indices if me.corner_normals[li].vector.length < 0.5)
        if tiny or short or zero:
            out[me.name] = (o.name, tiny, short, zero)
    return out


def delete_faces(me, cut):
    """Delete faces by index, then loose edges and vertices; every kept corner keeps its normal."""
    cn = [tuple(c.vector) for c in me.corner_normals]
    keep = [tuple(cn[li] for li in p.loop_indices) for p in me.polygons if p.index not in cut]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sorted(cut)], context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set([n for f in keep for n in f])
    me.update()


def weld(me):
    """Merge the ends of zero-length edges; each corner keeps the normal it had at its face and position."""
    key = lambda c, v: (tuple(round(x, 4) for x in c), tuple(round(x, 5) for x in v))
    cn = {}
    for p in me.polygons:
        for li in p.loop_indices:
            cn[key(p.center, me.vertices[me.loops[li].vertex_index].co)] = me.corner_normals[li].vector.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    ends = {v for e in bm.edges if e.calc_length() < EDGE for v in e.verts}
    bmesh.ops.remove_doubles(bm, verts=list(ends), dist=EDGE)
    bm.to_mesh(me)
    bm.free()
    me.update()
    out = []
    for p in me.polygons:
        for li in p.loop_indices:
            n = cn.get(key(p.center, me.vertices[me.loops[li].vertex_index].co))
            out.append(tuple(n if n is not None and n.length > 0.5 else p.normal))
    me.normals_split_custom_set(out)
    me.update()


def fix(me, tiny, short):
    if tiny:
        delete_faces(me, set(tiny))
    if short:
        weld(me)
    cn = [c.vector.copy() for c in me.corner_normals]
    if any(v.length < 0.5 for v in cn):
        for p in me.polygons:
            for li in p.loop_indices:
                if cn[li].length < 0.5:
                    cn[li] = p.normal.copy()
        me.normals_split_custom_set([tuple(v) for v in cn])
        me.update()


if __name__ == "__main__":
    if nothing_to_check():
        raise SystemExit(nothing_to_check())
    apply = "--apply" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
    found = scan()
    for name, (obj, tiny, short, zero) in sorted(found.items()):
        print("DEGENERATE %s (%s): zero-area faces %d, zero-length edges %d, zero-normal corners %d"
              % (obj, name, len(tiny), short, zero))
    if apply and found:
        for name, (_, tiny, short, _) in found.items():
            fix(bpy.data.meshes[name], tiny, short)
        left = scan()
        print("LEFT", {n: (len(t), s, z) for n, (_, t, s, z) in left.items()})
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
