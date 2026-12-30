"""The few SEUT properties the skill's scripts read, so their Blender tests run under --factory-startup, without SEUT."""
from typing import Iterable, Sequence

import bpy
from bpy.props import BoolProperty, FloatProperty, FloatVectorProperty, IntProperty, PointerProperty, StringProperty

Vertex = Sequence[float]
MAIN = "Main (T)"


class FakeCollection(bpy.types.PropertyGroup):
    scene: PointerProperty(type=bpy.types.Scene)
    col_type: StringProperty()
    type_index: IntProperty()
    lod_distance: FloatProperty()
    ref_col: PointerProperty(type=bpy.types.Collection)


class FakeScene(bpy.types.PropertyGroup):
    sceneType: StringProperty(default="mainScene")
    subtypeId: StringProperty(default="T")
    gridScale: StringProperty(default="large")
    bBox_X: IntProperty(default=9)
    bBox_Y: IntProperty(default=9)
    bBox_Z: IntProperty(default=9)
    export_exportPath: StringProperty()
    mod_path: StringProperty()
    export_sbc_type: StringProperty()
    export_deleteLooseFiles: BoolProperty()
    renderDistance: FloatProperty(default=1.0)
    renderZoom: IntProperty(default=70)
    renderResolution: IntProperty(default=128)
    renderColorOverlay: BoolProperty()
    renderEmptyLocation: FloatVectorProperty()
    renderEmptyRotation: FloatVectorProperty(default=(-0.35, 0.0, 0.785))


class FakeObject(bpy.types.PropertyGroup):
    linkedScene: PointerProperty(type=bpy.types.Scene)


class FakeMaterial(bpy.types.PropertyGroup):
    technique: StringProperty()


def register() -> None:
    owners = {FakeCollection: bpy.types.Collection, FakeScene: bpy.types.Scene, FakeObject: bpy.types.Object,
              FakeMaterial: bpy.types.Material}
    for group, owner in owners.items():
        bpy.utils.register_class(group)
        owner.seut = PointerProperty(type=group)


def new_main() -> bpy.types.Collection:
    """An empty Main collection in the open scene; an earlier one goes, with its objects."""
    old = bpy.data.collections.get(MAIN)
    if old:
        for ob in list(old.all_objects):
            bpy.data.objects.remove(ob)
        bpy.data.collections.remove(old)
    main = bpy.data.collections.new(MAIN)
    bpy.context.scene.collection.children.link(main)
    main.seut.scene = bpy.context.scene
    main.seut.col_type = "main"
    return main


def material(name: str, technique: str = "MESH") -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.seut.technique = technique
    return mat


def add_mesh(main: bpy.types.Collection, name: str, vertices: Iterable[Vertex], faces: Iterable[Sequence[int]],
             materials: Iterable[bpy.types.Material]) -> bpy.types.Object:
    """A mesh object in `main` with a UV map that has area on every face."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vertices], [], list(faces))
    for mat in materials:
        me.materials.append(mat)
    uv = me.uv_layers.new(name="UVMap")
    for i in range(len(me.loops)):
        uv.data[i].uv = (0.1 + 0.05 * (i % 3), 0.1 + 0.07 * ((i * 2) % 5))
    ob = bpy.data.objects.new(name, me)
    main.objects.link(ob)
    return ob
