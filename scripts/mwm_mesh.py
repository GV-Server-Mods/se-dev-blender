"""Read an .mwm's vertex positions and triangles per mesh part (file version 1157001 and later). Plain Python:

    python mwm_mesh.py <model.mwm>      prints the vertex count, bounds and each part's material and triangles

Positions are in the game's axes (x, y up, -z forward): Blender (x, y, z) = (x, -z, y). Triangles are in the
game's winding; swap two corners for Blender's. Layout from VRage.Render MyModelImporter, MyMeshPartInfo and
MyMaterialDescriptor.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mwm_normals_vs_vanilla import r7, tags  # noqa: E402


def _s(b, p):
    n, p = r7(b, p)
    return b[p:p + n].decode("utf-8"), p + n


def geometry_file(stub, asset):
    """The .mwm a stub names (MyMwmData.LoadFromFile): "Models\\...\\<name>_LOD0", from the folder holding the stub's Models."""
    full = os.path.abspath(stub)
    cut = full.lower().rfind(os.sep + "models" + os.sep)
    root = full[:cut] if cut >= 0 else ""
    name = asset.replace("\\", os.sep)
    name += "" if name.lower().endswith(".mwm") else ".mwm"
    beside = os.path.join(os.path.dirname(full), os.path.basename(name))
    return next((f for f in (os.path.join(root, name), beside) if os.path.isfile(f)), None)


def read(path):
    """-> (positions [(x, y, z)], parts [(material, technique, [(i, j, k)])])"""
    b, t = tags(path)
    if "Vertices" not in t and "GeometryDataAsset" in t:
        data = geometry_file(path, _s(b, t["GeometryDataAsset"])[0])
        b, t = tags(data) if data else (b, t)
    p = t["Vertices"]
    n = struct.unpack_from("<i", b, p)[0]
    r = struct.unpack_from("<%de" % (4 * n), b, p + 4)
    pos = [(r[i] * r[i + 3], r[i + 1] * r[i + 3], r[i + 2] * r[i + 3]) for i in range(0, 4 * n, 4)]
    p = t["MeshParts"]
    cnt = struct.unpack_from("<i", b, p)[0]
    p += 4
    parts = []
    for _ in range(cnt):
        p += 4                                          # material hash
        ni = struct.unpack_from("<i", b, p)[0]
        idx = struct.unpack_from("<%di" % ni, b, p + 4)
        p += 4 + 4 * ni
        has = b[p]
        p += 1
        name = tech = ""
        if has:
            name, p = _s(b, p)
            for _ in range(2):                          # textures, then user data: count, then key/value pairs
                k = struct.unpack_from("<i", b, p)[0]
                p += 4
                for _ in range(2 * k):
                    p = _s(b, p)[1]
            tech, p = _s(b, p)
            if tech == "GLASS":
                p = _s(b, p)[1]
                p = _s(b, p)[1] + 1
        parts.append((name, tech, [idx[i:i + 3] for i in range(0, ni, 3)]))
    return pos, parts


if __name__ == "__main__":
    pos, parts = read(sys.argv[1])
    print("verts", len(pos), "bounds", [(round(min(a), 3), round(max(a), 3)) for a in zip(*pos)])
    for name, tech, tris in parts:
        print("part %-40s %-14s tris %d" % (name, tech, len(tris)))
