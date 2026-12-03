"""Shelf cover rendered offline in Blender (2026-12-02, owner: the cover cut from a demo recording looked soft and foggy).

The set and the cast exactly as the app shows them (DGPaperLit: the demo colouring after the app's line eraser on UV0,
unpainted paper mixed toward the unpainted colour, the face decal on UV1), posed with their real clips, lit for the
scene, rendered at 2x and composited over a painted sky. The pose comes from the book's cover entry in
assets/library.json (written there from assets/<id>/manifest.json by merge_packs.py):

  "cover": {"render": {"light": "night", "frame": 40, "cam": {"pos": [x, h, z], "look": [x, h, z], "lens": 40},
            "cast": [{"id": "mary", "clip": "mary_kneel", "frame": 60, "at": [x, z], "y": 0, "face": [x, z] | yawDeg,
                      "expr": "love"}], "show": ["star"], "glows": [[[x, h, z], watts, [r, g, b]]], "emit": ["star"]}}
  optional per cast member: "paint": "extras_paint.png" (a fixed-paint figure: its own texture in model/, no page),
  "hide": ["letters", "bread"] (hand-prop meshes <id>_<name> the timeline keeps hidden at that moment)

Design coordinates (art-width units, +z toward the viewer, h up); Blender (x, -z, h). Run by tools/story/make_covers.py
(which composites the sky and writes assets/<id>/cover.png + Resources/Covers/<id>.png), or by hand:
  blender -b --factory-startup --python tools/story/render_cover.py -- <id> <out.png> [assets dir] [faces dir]
  (COVER_CFG=<file.json>: try a pose before it goes into the manifest)
Output: RGBA (transparent sky), size cover.render.res (default 1200 x 1600).
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SID, OUT = argv[0], argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = argv[2] if len(argv) > 2 else os.path.join(ROOT, "assets", SID)
FACES = argv[3] if len(argv) > 3 else os.path.join(ROOT, "docs", SID, "design", "faces")
book = next(b for b in json.load(open(os.path.join(ROOT, "assets/library.json"), encoding="utf-8"))["books"] if b["id"] == SID)
cfg = json.load(open(os.environ["COVER_CFG"])) if os.environ.get("COVER_CFG") else book["cover"]["render"]
stories = json.load(open(os.path.join(ROOT, "assets/stories.json"), encoding="utf-8"))["stories"]
SET = next(s for s in stories if s["id"] == SID).get("set", "")
design = json.load(open(os.path.join(A, "design.json")))


def B(x, h, z):
    return Vector((x, -z, h))


def hexc(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lin(c):
    return [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c]


# the page the app would show: the demo colouring through the app's line eraser (tools/audit/linefree.py = PageWarp.cs)
sys.path.insert(0, os.path.join(ROOT, "tools", "audit"))
try:
    import PIL                                                                           # noqa: F401
except ImportError:                     # Blender's Python has no Pillow; linefree uses it only in its __main__
    import types
    sys.modules["PIL"] = types.ModuleType("PIL"); sys.modules["PIL"].Image = None
import linefree                                                                          # noqa: E402
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
src = bpy.data.images.load(os.path.join(A, "sheet", "demo-colored.png"))
w, h = src.size
px = (np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3] * 255 + 0.5).astype(np.int32)
erased = linefree.erase_lines(px)[0].astype(np.float32) / 255.0
tmp = bpy.data.images.new("page_linefree", w, h, alpha=False)
rgba = np.concatenate([erased[::-1], np.ones((h, w, 1), np.float32)], 2)
tmp.pixels.foreach_set(rgba.ravel())
tmp.filepath_raw = os.path.splitext(OUT)[0] + "_page.png"; tmp.file_format = "PNG"; tmp.save()
img = bpy.data.images.load(tmp.filepath_raw)                     # sRGB from the file, like the app's import

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except Exception:
        pass
try:
    sc.eevee.taa_render_samples = cfg.get("samples", 96)
    sc.eevee.use_shadows = True
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y = cfg.get("res", [1200, 1600])
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"


def page_mat(name, unpainted, amt, uvn, decal=None, rough=0.78, emit=0.0, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in bs.inputs:
            bs.inputs[k].default_value = 0.25
    L.new(bs.outputs[0], out.inputs[0])
    uv0 = nt.nodes.new("ShaderNodeUVMap"); uv0.uv_map = uvn[0]
    t0 = nt.nodes.new("ShaderNodeTexImage"); t0.image = image or img; L.new(uv0.outputs[0], t0.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); L.new(t0.outputs[0], sep.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MINIMUM"; L.new(sep.outputs[0], m1.inputs[0]); L.new(sep.outputs[1], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MINIMUM"; L.new(m1.outputs[0], m2.inputs[0]); L.new(sep.outputs[2], m2.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs[1].default_value = 0.60; mr.inputs[2].default_value = 0.86; L.new(m2.outputs[0], mr.inputs[0])
    mk = nt.nodes.new("ShaderNodeMath"); mk.operation = "MULTIPLY"; mk.inputs[1].default_value = amt; L.new(mr.outputs[0], mk.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(mk.outputs[0], mix.inputs[0]); L.new(t0.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*lin(unpainted), 1)
    col = mix.outputs[2]
    if decal:
        uv1 = nt.nodes.new("ShaderNodeUVMap"); uv1.uv_map = uvn[1]
        t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = bpy.data.images.load(decal); t1.extension = "CLIP"
        L.new(uv1.outputs[0], t1.inputs[0])
        m3 = nt.nodes.new("ShaderNodeMix"); m3.data_type = "RGBA"
        L.new(t1.outputs["Alpha"], m3.inputs[0]); L.new(col, m3.inputs[6]); L.new(t1.outputs["Color"], m3.inputs[7])
        col = m3.outputs[2]
    L.new(col, bs.inputs["Base Color"])
    if emit:
        L.new(col, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit
    return m


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    for o in [o for o in bpy.data.objects if o not in before and o.type == "MESH" and o.name.startswith("Icosphere")]:
        bpy.data.objects.remove(o, do_unlink=True)
    return [o for o in bpy.data.objects if o not in before]


def uv_names(objs):
    me = next(o for o in objs if o.type == "MESH").data
    n = [l.name for l in me.uv_layers]
    return (n[0], n[1] if len(n) > 1 else n[0])


def play(objs, clip, frame):
    """pose the armature at `frame` of `clip`, then drop the action so the pose holds (each actor its own frame)"""
    for o in objs:
        if o.type != "ARMATURE":
            continue
        act = bpy.data.actions.get(clip) or next((a for a in bpy.data.actions if a.name.startswith(clip)), None)
        if act is None:
            print("COVER no clip", clip); continue
        o.animation_data_create(); o.animation_data.action = act
        try:
            if act.slots:
                o.animation_data.action_slot = act.slots[0]
        except Exception:
            pass
        sc.frame_set(int(frame))
        o.animation_data.action = None


if SET:
    objs = import_glb(os.path.join(A, "model", SET + ".glb"))
    un = hexc(design.get("set", {}).get("unpaintedHex", "#EFE6D4"))
    m = page_mat("set", un, 1.0, uv_names(objs), rough=0.85)
    me_ = page_mat("set_emit", un, 1.0, uv_names(objs), rough=0.6, emit=cfg.get("emitStrength", 2.5))
    hidden = set(design.get("set", {}).get("hiddenAtStart", [])) - set(cfg.get("show", []))
    for o in objs:
        if o.type == "MESH":
            glow = any(o.name == e or o.name.startswith(e) or (o.parent and o.parent.name.startswith(e)) for e in cfg.get("emit", []))
            o.data.materials.clear(); o.data.materials.append(me_ if glow else m)
        if any(o.name == hd or o.name.startswith(hd + ".") for hd in hidden):
            for c in [o] + list(o.children_recursive):
                c.hide_render = True
    for o in objs:                                     # the set's looping clips at the cover frame
        if o.type == "ARMATURE" and o.animation_data is None:
            pass

for c in cfg.get("cast", []):
    objs = import_glb(os.path.join(A, "anim", c["id"] + ".glb"))
    dec = os.path.join(FACES, f"{c['id']}_{c.get('expr', '')}.png")
    paint = bpy.data.images.load(os.path.join(A, "model", c["paint"])) if c.get("paint") else None   # fixed-paint extras
    m = page_mat("c_" + c["id"], [0.97, 0.95, 0.90], 0.0 if paint else 0.9, uv_names(objs),
                 dec if os.path.exists(dec) else None, rough=0.72, image=paint)
    for o in objs:                                      # hand props the timeline would hide ("hide": mesh suffixes)
        if o.type == "MESH" and o.name.split("_", 1)[-1] in c.get("hide", []):
            o.hide_render = True
    piv = bpy.data.objects.new("piv_" + c["id"], None); sc.collection.objects.link(piv)
    for o in objs:
        if o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(m)
        if o.parent is None:
            o.parent = piv
    play(objs, c["clip"], c.get("frame", 1))
    x, z = c["at"]
    piv.location = B(x, c.get("y", 0.0), z)
    f = c.get("face", 0.0)
    piv.rotation_euler = (0, 0, math.atan2(f[0] - x, f[1] - z) if isinstance(f, list) else math.radians(f))
sc.frame_set(int(cfg.get("frame", 1)))         # the set's loops (flock, fire, star)

world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
night = cfg.get("light", "day") == "night"
bg.inputs[0].default_value = (*lin(hexc("#3A4680" if night else "#F3EDE0")), 1)
bg.inputs[1].default_value = cfg.get("ambient", 0.9 if night else 0.85)


def sun(name, rot, energy, color, angle=3.0):
    d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.color = color; d.angle = math.radians(angle)
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]


if night:
    sun("moon", (50, 0, -30), cfg.get("moon", 1.6), (0.74, 0.82, 1.0))
else:
    sun("key", (50, 0, -30), 3.2, (1.0, 0.96, 0.88)); sun("fill", (70, 0, 150), 0.6, (0.85, 0.90, 1.0), 10)
for p, e, col in cfg.get("glows", []):
    d = bpy.data.lights.new("glow", "POINT"); d.energy = e; d.color = col; d.shadow_soft_size = 0.04
    o = bpy.data.objects.new("glow", d); sc.collection.objects.link(o); o.location = B(*p)

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
sc.camera = cam
cc = cfg["cam"]
cam.location = B(*cc["pos"])
cam.rotation_euler = (B(*cc["look"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_d.lens = cc.get("lens", 40); cam_d.clip_start = 0.005; cam_d.clip_end = 50
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("COVER_RENDER_OK", OUT)
