"""bevel_borders.check() finds the mixed strips and corners a Bevel leaves between two materials, slot order makes no
difference to them, and the marker-slot recipe in references/bpy-recipes/bevels-shading.md clears them.

    blender -b --factory-startup --python tests/blender_bevel_borders.py

Exits 1 on a failure. Not collected by unittest discovery: it needs bpy.
"""
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import bevel_borders  # noqa: E402

PAINT, DARK = "PaintedMetal_Colorable", "PaintedMetal_Darker"
CASES = (("+z",), ("+z", "+x"), ("+z", "+x", "+y"), ("+z", "-z"), ("+x", "+y"))     # which sides of a box are painted


def side(normal) -> str:
    axis = max(range(3), key=lambda i: abs(normal[i]))
    return ("+" if normal[axis] > 0 else "-") + "xyz"[axis]


def box(painted: tuple[str, ...], order: list[str], segments: int, marker: bool = False) -> bpy.types.Object:
    """A 40 cm box with a 5 mm bevel on every edge; `marker` sends the new facets to an empty third slot."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.4)
    mesh = bpy.data.meshes.new("Box")
    bm.to_mesh(mesh)
    bm.free()
    for name in order:
        mesh.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
    for p in mesh.polygons:
        p.material_index = order.index(PAINT if side(p.normal) in painted else DARK)
    ob = bpy.data.objects.new("Box", mesh)
    bpy.context.scene.collection.objects.link(ob)
    bevel = ob.modifiers.new("Bevel", "BEVEL")
    bevel.width, bevel.segments, bevel.limit_method = 0.005, segments, "ANGLE"
    if marker:
        mesh.materials.append(None)
        bevel.material = len(order)
    return ob


def dress(ob: bpy.types.Object, ranks: list[int], marker: int) -> None:
    """The recipe: each strip takes the higher ranked of its two plates, then each corner the highest of its strips."""
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    shape = bevel_borders.Shape(mesh, bevel_borders.NARROW)
    new = [f for f in shape.facets.values() if f.slot == marker]
    for facet in new:
        found = shape.sides(facet)
        if found:
            facet.slot = min((plate.slot for plate in found[:2]), key=ranks.index)
    while corners := [f for f in new if f.slot == marker]:
        for facet in corners:
            joined = {shape.facets[i].slot for edge in facet.edges for i in shape.beside[edge]} - {marker}
            facet.slot = min(joined, key=ranks.index, default=marker)
    for facet in new:
        mesh.polygons[facet.index].material_index = facet.slot
    ob.modifiers.clear()
    ob.data = mesh


def look(ob: bpy.types.Object) -> list[str]:
    bpy.context.view_layer.update()
    return bevel_borders.check(bpy.context.scene, [ob])


def materials(ob: bpy.types.Object) -> list[str]:
    mesh = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return [mesh.materials[p.material_index].name for p in mesh.polygons]


def main() -> None:
    failures = []

    def expect(what: str, ok: bool, seen: object) -> None:
        print(("ok    " if ok else "FAIL  ") + what)
        if not ok:
            failures.append(what)
            print("      ", seen)

    for painted in CASES:
        for segments in (1, 2):
            what = f"{' '.join(painted)} painted, {segments} segments: "
            plain = box(painted, [PAINT, DARK], segments)
            first, seen = materials(plain), look(plain)
            expect(what + "a plain bevel is reported", bool(seen), seen)
            expect(what + "the slot order changes nothing", materials(box(painted, [DARK, PAINT], segments)) == first, "")
            fixed = box(painted, [PAINT, DARK], segments, marker=True)
            dress(fixed, ranks=[0, 1], marker=2)
            expect(what + "the recipe clears it", not look(fixed) and 2 not in {p.material_index for p in fixed.data.polygons}, look(fixed))
    whole = box(("+x", "-x", "+y", "-y", "+z", "-z"), [PAINT, DARK], 2)
    expect("a box of one material passes", not look(whole), look(whole))
    sys.exit(1 if failures else 0)


main()
