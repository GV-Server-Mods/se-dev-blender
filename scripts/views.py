"""See a model from several angles in one small tiled image: a `look` for MCP servers that have none.

Works on Blender 4.x and 5.x, in a background Blender or inside the user's open one through any MCP's
execute-code tool. It renders the scene as it is in memory, restores every setting it changes and removes
everything it adds. It never saves the .blend.

Background (sees the saved file):
    blender.exe -b <file.blend> --python views.py -- <out.png> [--scene S] [--collection C | --objects A,B]
        [--views front,right,top,three_quarter] [--shading solid] [--size 768] [--distance D] [--center x:y:z]
Live, through an MCP (sees unsaved edits too):
    ns = {"__name__": "views"}; exec(open(r"<skill>/scripts/views.py").read(), ns)
    result = ns["shoot"](r"<out.png>", collection="Main", views=["three_quarter", "graze"], shading="wireframe")

views    front, back, left, right, top, bottom, three_quarter, rear_three_quarter, under (3/4 from below), graze
         (low along the front face: floating, sunken or overhanging parts), camera (the scene's camera, as framed,
         for an icon camera), or (x, y, z) directions from the target to the eye (x:y:z on the command line).
         Subparts live in their own scenes, so a turret shows only its base: pass each subpart scene as `scene`.
shading  solid (Workbench, studio light), material (Workbench, texture colours), wireframe, xray, rendered (EEVEE).
targets  the named objects with their children, or the objects of one collection (a name, or its start, so "Main"
         finds "Main (SubtypeId)"); default every object visible in the view layer. Everything else is hidden.
size     the sheet's longest side in pixels. Tiles run left to right, top to bottom, in the order of `views`.
center, distance   aim at a point from this many metres, for close-ups; default the targets' box centre, each view
         framed tight to the box.
Returns {"out", "tiles", "grid", "size", "center", "distance" (one per view)}.
"""
import bpy, json, math, os, shutil, sys, tempfile
import numpy as np
from mathutils import Vector

VIEWS = {
    "front": (0, -1, 0), "back": (0, 1, 0), "left": (-1, 0, 0), "right": (1, 0, 0),
    "top": (0, 0, 1), "bottom": (0, 0, -1),
    "three_quarter": (0.62, -0.72, 0.45), "rear_three_quarter": (-0.62, 0.72, 0.45),
    "under": (0.62, -0.72, -0.45), "graze": (0.30, -0.95, 0.04),
}
SHADINGS = ("solid", "material", "wireframe", "xray", "rendered")
GREY = (0.36, 0.37, 0.40)
TAN = 18 / 50                         # tan(half field of view): 50 mm lens on a 36 mm sensor, square frame
DECALS = ("DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT")


def _targets(sc, objects, collection):
    if objects:
        keep = set()
        for n in objects:
            o = sc.objects.get(n)
            if o is None:
                raise ValueError("no object %r in scene %r" % (n, sc.name))
            keep.add(o)
            keep.update(o.children_recursive)
        return keep
    if collection:
        cols = [c for c in sc.collection.children_recursive
                if c.name == collection or c.name.startswith(collection + " (")]
        if not cols:
            raise ValueError("no collection %r in scene %r" % (collection, sc.name))
        return set(cols[0].all_objects)
    vl = sc.view_layers[0]
    return {o for o in sc.objects if o.visible_get(view_layer=vl)}


def _is_decal(o):
    ms = [m for m in getattr(o.data, "materials", []) if m]
    return bool(ms) and all(getattr(getattr(m, "seut", None), "technique", "") in DECALS for m in ms)


def shoot(out, scene=None, objects=None, collection=None, views=("front", "right", "top", "three_quarter"),
          shading="solid", size=768, distance=None, center=None):
    if shading not in SHADINGS:
        raise ValueError("shading must be one of %s" % ", ".join(SHADINGS))
    sc = bpy.data.scenes[scene] if scene else bpy.context.scene
    keep = _targets(sc, objects, collection)
    win = bpy.context.window or next(iter(bpy.context.window_manager.windows), None)
    prev_scene = None
    if sc.view_layers[0].depsgraph is None and win:  # a background Blender has one only for the window's scene [HARD]
        prev_scene, win.scene = win.scene, sc
        sc.view_layers[0].update()
    dg = sc.view_layers[0].depsgraph
    dg.update()
    pts = []
    for o in keep:
        if o.type in {"MESH", "CURVE", "SURFACE", "META", "FONT"}:
            ev = o.evaluated_get(dg)
            pts += [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    if not pts:
        raise ValueError("nothing to frame: no visible geometry among the targets")
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    mid = Vector(center) if center else (lo + hi) / 2
    rad = max((p - mid).length for p in pts)
    dist = distance or rad / math.sin(math.atan(TAN)) * 1.05   # bounding-sphere fit: the farthest any view needs
    names = [v if isinstance(v, str) else "(%g, %g, %g)" % tuple(v) for v in views]
    dirs = [None if v == "camera" else Vector(VIEWS[v] if isinstance(v, str) else v).normalized() for v in views]
    n = len(dirs)
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    tile = max(64, int(size) // max(cols, rows))

    saved, objs, datas, mods, dists = [], [], [], [], []   # datas: (bpy.data collection name, datablock)
    if prev_scene:
        saved.append((win, "scene", prev_scene))           # restored last

    def setp(owner, attr, val):
        saved.append((owner, attr, getattr(owner, attr)))
        setattr(owner, attr, val)

    tmp = tempfile.mkdtemp(prefix="views_")
    try:
        for o in list(sc.objects):                     # copy: never loop a live collection while adding data
            setp(o, "hide_render", o not in keep)
        for c in sc.collection.children_recursive:
            if c.hide_render and any(o in keep for o in c.all_objects):
                setp(c, "hide_render", False)
        r = sc.render
        for e in (("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if shading == "rendered" else ("BLENDER_WORKBENCH",)):
            try:
                setp(r, "engine", e)                   # EEVEE_NEXT on 4.2 to 4.5, EEVEE again on 5.x
                break
            except TypeError:
                pass
        for attr, val in (("resolution_x", tile), ("resolution_y", tile), ("resolution_percentage", 100),
                          ("use_compositing", False), ("use_sequencer", False), ("film_transparent", False),
                          ("use_border", False), ("filepath", os.path.join(tmp, "t"))):
            setp(r, attr, val)
        setp(r.image_settings, "file_format", "PNG")
        setp(r.image_settings, "color_mode", "RGB")
        vs = sc.view_settings
        for attr, val in (("view_transform", "Standard"), ("look", "None"), ("exposure", 0.0), ("gamma", 1.0)):
            setp(vs, attr, val)
        w = bpy.data.worlds.new("views_world")
        datas.append(("worlds", w))
        w.color = GREY
        bg = next((nd for nd in w.node_tree.nodes if nd.type == "BACKGROUND"), None) if w.node_tree else None
        if bg:
            bg.inputs[0].default_value = GREY + (1.0,)
            bg.inputs[1].default_value = 1.2
        setp(sc, "world", w)
        if shading == "rendered":
            setp(sc.eevee, "taa_render_samples", 16)
            for o in keep:
                if o.type == "MESH" and _is_decal(o):
                    setp(o, "visible_shadow", False)   # a decal's shadow darkens the face it sits on
            for nm, rot, en in (("key", (50, 0, 35), 3.5), ("fill", (115, 0, -150), 1.4)):
                ld = bpy.data.lights.new("views_" + nm, "SUN")
                ld.energy = en
                lo_ = bpy.data.objects.new("views_" + nm, ld)
                lo_.rotation_euler = [math.radians(a) for a in rot]
                sc.collection.objects.link(lo_)
                objs.append(lo_)
                datas.append(("lights", ld))
        else:
            d = sc.display.shading
            setp(d, "light", "STUDIO")
            setp(d, "color_type", "TEXTURE" if shading == "material" else "MATERIAL")
            setp(d, "show_xray", shading == "xray")
            if shading == "xray":
                setp(d, "xray_alpha", 0.5)
            setp(sc.display, "render_aa", "8")
            if shading == "wireframe":                 # Workbench renders ignore display_type, so wire is a modifier
                for o in keep:
                    if o.type == "MESH":
                        wm = o.modifiers.new("views_wire", "WIREFRAME")
                        wm.thickness, wm.use_relative_offset, wm.use_even_offset = dist * 0.0015, False, False
                        mods.append((o, wm))
        cd = bpy.data.cameras.new("views_cam")
        datas.append(("cameras", cd))
        cd.lens, cd.sensor_width = 50, 36
        cd.clip_start, cd.clip_end = max(0.001, dist * 0.002), dist + rad * 3
        co = bpy.data.objects.new("views_cam", cd)
        sc.collection.objects.link(co)
        objs.append(co)
        cam0 = sc.camera
        if dirs.count(None) and not cam0:
            raise ValueError("view 'camera' needs a scene camera")
        setp(sc, "camera", co)

        sheet = np.empty((rows * tile, cols * tile, 4), np.float32)
        sheet[:] = (0.1, 0.1, 0.1, 1.0)
        for k, dv in enumerate(dirs):
            sc.camera = co
            if dv is None:                             # "camera": through the scene's own camera, as framed
                sc.camera = cam0
                dists.append(None)
            else:
                if abs(dv.z) > 0.999:                  # straight down or up: +Y (back) at the top of the frame
                    co.rotation_euler = (0, 0, 0) if dv.z > 0 else (math.pi, 0, 0)
                else:
                    co.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
                rm = co.rotation_euler.to_matrix()
                d = distance or max((p - mid).dot(dv) + max(abs((p - mid).dot(rm.col[0])),
                                    abs((p - mid).dot(rm.col[1]))) * 1.08 / TAN for p in pts)  # tightest fit
                dists.append(round(d, 3))
                co.location = mid + dv * d
            f = os.path.join(tmp, "%02d.png" % k)
            r.filepath = f
            bpy.ops.render.render(write_still=True, scene=sc.name)
            im = bpy.data.images.load(f, check_existing=False)
            iw, ih = im.size
            px = np.empty(iw * ih * 4, np.float32)
            im.pixels.foreach_get(px)
            bpy.data.images.remove(im)
            rr, cc = divmod(k, cols)
            y0, x0 = (rows - 1 - rr) * tile, cc * tile
            sheet[y0:y0 + ih, x0:x0 + iw] = px.reshape(ih, iw, 4)
        for cc in range(1, cols):                      # 2 px dark lines between tiles
            sheet[:, cc * tile - 1:cc * tile + 1] = (0.1, 0.1, 0.1, 1.0)
        for rr in range(1, rows):
            sheet[rr * tile - 1:rr * tile + 1, :] = (0.1, 0.1, 0.1, 1.0)
        img = bpy.data.images.new("views_sheet", cols * tile, rows * tile, alpha=False)
        img.pixels.foreach_set(sheet.ravel())
        img.filepath_raw = out
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
    finally:
        for owner, attr, val in reversed(saved):
            setattr(owner, attr, val)
        for o, wm in mods:
            o.modifiers.remove(wm)
        for o in objs:
            bpy.data.objects.remove(o)
        for coll, dt in datas:
            if dt.users == 0:
                getattr(bpy.data, coll).remove(dt)
        shutil.rmtree(tmp, ignore_errors=True)
    return {"out": out, "tiles": names, "grid": [cols, rows], "size": [cols * tile, rows * tile],
            "center": [round(x, 3) for x in mid], "distance": dists}


def _cli():
    a = sys.argv[sys.argv.index("--") + 1:]
    kw, i = {}, 1
    while i + 1 < len(a):
        k, v = a[i].lstrip("-").replace("-", "_"), a[i + 1]
        i += 2
        if k == "views":
            v = [tuple(float(x) for x in t.split(":")) if ":" in t else t for t in v.split(",")]
        elif k == "objects":
            v = v.split(",")
        elif k == "center":
            v = tuple(float(x) for x in v.split(":"))
        elif k in ("size", "distance"):
            v = float(v)
        kw[k] = v
    print("VIEWS " + json.dumps(shoot(a[0], **kw)))


if __name__ == "__main__" and "--" in sys.argv:
    _cli()
