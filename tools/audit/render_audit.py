"""Uniform look audit: every character GLB as the app shows it (page colour through UV0 + default face decal on UV1),
same camera, same light, turned 0 / 35 / 90 / 145 / 180 degrees, plus a grey clay view. Run inside Blender:
  blender -b --factory-startup --python render_audit.py -- <repo> <out dir> story:char[,char...] ...
"""
import bpy, sys, os, glob, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
REPO, OUT, JOBS = argv[0], argv[1], argv[2:]
ANGLES = [int(x) for x in os.environ.get("AUDIT_ANGLES", "0,35,90,145,180").split(",")]
TEX = os.environ.get("AUDIT_TEX")
W, H = 380, 560


def decal_for(story, char):
    face = None
    fj = os.path.join(REPO, "assets", story, "faces.json")
    if os.path.exists(fj):
        face = (json.load(open(fj)).get(char) or {}).get("default")
    pats = []
    if face:
        pats += [f"docs/{story}/design/faces/{char}_{face}.png", f"unity/Assets/DoodLive/Stories/{story}/**/{char}_{face}.png",
                 f"docs/*/design/faces/{char}_{face}.png", f"unity/Assets/DoodLive/**/{char}_{face}.png"]
    pats += [f"docs/{story}/design/faces/{char}_kind.png", f"docs/{story}/design/faces/{char}_*.png",
             f"unity/Assets/DoodLive/DavidGoliath/Faces/{char}_kind.png", f"unity/Assets/DoodLive/DavidGoliath/Faces/{char}_*.png",
             f"docs/*/design/faces/{char}_*.png"]
    for p in pats:
        hit = sorted(glob.glob(os.path.join(REPO, p), recursive=True))
        if hit:
            return hit[0]
    return None


def page_material(name, base, decal, uv0, uv1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    for k in ("Specular IOR Level", "Specular"):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 0.0
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    if base is None:
        bsdf.inputs["Base Color"].default_value = (0.62, 0.62, 0.62, 1)
        return m
    t0 = nt.nodes.new("ShaderNodeTexImage"); t0.image = base
    u0 = nt.nodes.new("ShaderNodeUVMap"); u0.uv_map = uv0
    nt.links.new(u0.outputs[0], t0.inputs[0])
    if decal is not None and uv1:
        t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = decal; t1.extension = "CLIP"
        u1 = nt.nodes.new("ShaderNodeUVMap"); u1.uv_map = uv1
        nt.links.new(u1.outputs[0], t1.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(t1.outputs["Alpha"], mix.inputs[0])
        nt.links.new(t0.outputs["Color"], mix.inputs[6])
        nt.links.new(t1.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    else:
        nt.links.new(t0.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def run(story, char):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except Exception:
            pass
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 0.985, 0.95, 1); bg.inputs[1].default_value = 0.75
    bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "assets", story, "model", char + ".glb"))
    for o in [o for o in sc.objects if o.type == "MESH" and o.name.startswith("Icosphere")]:   # the importer's bone shape
        bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in sc.objects if o.type == "MESH"]
    tex = os.path.join(TEX, story + ".png") if TEX else ""
    base = bpy.data.images.load(tex if TEX and os.path.exists(tex) else os.path.join(REPO, "assets", story, "sheet", "demo-colored.png"))
    dp = decal_for(story, char)
    decal = bpy.data.images.load(dp) if dp else None
    mats = {}
    for o in meshes:
        uvs = [l.name for l in o.data.uv_layers]
        mats[o.name] = (page_material("page_" + o.name, base, decal, uvs[0] if uvs else "", uvs[1] if len(uvs) > 1 else None),
                        page_material("clay_" + o.name, None, None, "", None))
    pivot = bpy.data.objects.new("pivot", None); sc.collection.objects.link(pivot)
    for o in list(sc.objects):
        if o.parent is None and o is not pivot:
            o.parent = pivot
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    height = hi.z - lo.z
    width = max(hi.x - lo.x, hi.y - lo.y)
    cam_d = bpy.data.cameras.new("cam"); cam_d.type = "ORTHO"
    cam_d.ortho_scale = max(height, width * H / W) * 1.12
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (c.x, c.y - 10, c.z); cam.rotation_euler = (math.radians(90), 0, 0)
    cam_d.clip_end = 100
    sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = 2.6
    sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
    pivot.location = (c.x, c.y, 0)
    for o in list(sc.objects):               # keep the figure centred on the pivot
        if o.parent is pivot:
            o.location = o.location - Vector((c.x, c.y, 0))
    info = {"story": story, "char": char, "decal": os.path.relpath(dp, REPO) if dp else None, "height": round(height, 4)}
    for kind in ("page", "clay"):
        for o in meshes:
            o.data.materials.clear(); o.data.materials.append(mats[o.name][0 if kind == "page" else 1])
        for a in (ANGLES if kind == "page" else [35]):
            pivot.rotation_euler = (0, 0, math.radians(a))
            sc.render.filepath = os.path.join(OUT, f"{story}__{char}__{kind}_{a:03d}.png")
            bpy.ops.render.render(write_still=True)
    json.dump(info, open(os.path.join(OUT, f"{story}__{char}.json"), "w"))


os.makedirs(OUT, exist_ok=True)
for job in JOBS:
    story, chars = job.split(":")
    for ch in chars.split(","):
        try:
            run(story, ch)
            print("AUDIT OK", story, ch, flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            print("AUDIT FAIL", story, ch, e, flush=True)
