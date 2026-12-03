"""Three-view check (docs/NEW-STORY.md stage 2, owner's rule 2026-12-02): every character of a pack rendered front /
side / back wearing what the app will show (the demo colouring with the printed lines erased for printed figures,
`model/extras_paint.png` for fixed-paint figures, and the default face decal), next to the generated three-view.

  blender -b --factory-startup --python-exit-code 1 --python tools/story/turnaround_compare.py -- <id> <work dir>
  python3 tools/story/turnaround_compare.py <id> <work dir> compose <drawing.png>:<cast,...> [...]
      -> docs/<id>/design/turnaround/compare.jpg (each drawing row, then that row's models front / side / back)

The page fill is tools/story/make_sheet.py's $STORY_WORK/<id>_demo_page_fill.png (run the sheet first).
"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def blender_part(sid, work):
    import bpy
    from mathutils import Vector
    A = os.path.join(ROOT, "assets", sid)
    D = json.load(open(os.path.join(A, "design.json")))
    sheet = D["sheet"]; PW, PH = sheet["page"]; AX, AY, AW, AH = sheet["art"]
    fill_p = os.path.join(os.environ.get("STORY_WORK", "/tmp/story_work"), f"{sid}_demo_page_fill.png")
    os.makedirs(work, exist_ok=True)
    out = []
    for ch, e in D["characters"].items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        paint = e.get("paint")
        img = bpy.data.images.load(os.path.join(A, "model", paint) if paint else fill_p)
        fd = D["faceDecals"][ch]
        face = bpy.data.images.load(os.path.join(ROOT, fd["files"][fd["default"]]))
        m = bpy.data.materials.new("m"); nt = m.node_tree
        b = nt.nodes.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.85
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = 'EXTEND'; tex.interpolation = 'Closest'
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
        if not paint:                                   # page UV -> the art rectangle of the page-sized fill
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Location"].default_value = (AX / PW, (PH - AY - AH) / PH, 0)
            mp.inputs["Scale"].default_value = (AW / PW, AH / PH, 1)
            nt.links.new(uvn.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], tex.inputs[0])
        else:
            nt.links.new(uvn.outputs[0], tex.inputs[0])
        fu = nt.nodes.new("ShaderNodeUVMap"); fu.uv_map = "decal"
        ft = nt.nodes.new("ShaderNodeTexImage"); ft.image = face; ft.extension = 'CLIP'
        nt.links.new(fu.outputs[0], ft.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
        nt.links.new(ft.outputs["Alpha"], mix.inputs["Factor"])
        nt.links.new(tex.outputs[0], mix.inputs[6]); nt.links.new(ft.outputs[0], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        bpy.ops.import_scene.gltf(filepath=os.path.join(A, "model", f"{ch}.glb"))
        objs = [o for o in bpy.data.objects]
        for o in objs:
            if o.type != 'MESH':
                continue
            if o.parent_type == 'BONE' or "_" in o.name and o.name.split("_", 1)[1] in (
                    "letters", "bread", "basket", "rope1", "rope2", "rope3", "rope4", "jug", "lantern", "staff", "gift"):
                o.hide_render = True
                continue
            names = [u.name for u in o.data.uv_layers]
            if "decal" not in names and len(names) > 1:
                o.data.uv_layers[1].name = "decal"
            if names:
                o.data.uv_layers[0].name = "UVMap"
            o.data.materials.clear(); o.data.materials.append(m)
        roots = [o for o in objs if o.parent is None]
        H = e["height"] + 0.03
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sc.collection.objects.link(sun)
        sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), math.radians(-20), math.radians(-25))
        sc.world = bpy.data.worlds.new("w")
        bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.98, 0.96, 0.90, 1)
        bg.inputs[1].default_value = 1.0
        sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
        sc.eevee.taa_render_samples = 16
        sc.render.resolution_x, sc.render.resolution_y = 360, 520
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = H * 1.12
        for yaw in (0, 90, 180):
            a = math.radians(yaw)
            # glTF +z (toward the viewer) = Blender -Y; turn the camera round the figure
            tgt = Vector((0, 0, H * 0.48))
            cam.location = tgt + Vector((-math.sin(a) * 3, -math.cos(a) * 3, 0))
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
            for r in roots:
                r.location = (0, 0, 0)
            p = os.path.join(work, f"cmp_{ch}_{yaw}.png")
            sc.render.filepath = p; bpy.ops.render.render(write_still=True); out.append(p)
    print("COMPARE_RENDERS", len(out))


def compose(sid, work, rows):
    """each drawing (fitted to the sheet width, at most 640 high), then its models: two characters (six views) a row"""
    from PIL import Image, ImageDraw
    W = 2160
    blocks = []
    for spec in rows:
        path, cast = spec.split(":")
        im = Image.open(os.path.join(ROOT, path)).convert("RGB")
        sc = min(W / im.width, 640 / im.height)
        blocks.append(("drawing (Figma AI three-view): " + os.path.basename(path), im.resize((int(im.width * sc), int(im.height * sc)))))
        cs = cast.split(",")
        for i in range(0, len(cs), 2):
            row = Image.new("RGB", (W, 520), (250, 246, 236))
            for k, ch in enumerate(cs[i:i + 2]):
                for j, yaw in enumerate((0, 90, 180)):
                    row.paste(Image.open(os.path.join(work, f"cmp_{ch}_{yaw}.png")).convert("RGB"), ((k * 3 + j) * 360, 0))
            blocks.append(("model front / side / back (demo colouring, default face): " + ", ".join(cs[i:i + 2]), row))
    sheet = Image.new("RGB", (W, sum(b.height + 34 for _, b in blocks)), (255, 255, 255))
    y = 0; d = ImageDraw.Draw(sheet)
    for label, b in blocks:
        d.text((10, y + 10), label, fill=(60, 60, 60))
        sheet.paste(b, (0, y + 34)); y += b.height + 34
    out = os.path.join(ROOT, "docs", sid, "design", "turnaround", "compare.jpg")
    sheet.save(out, quality=86)
    print("compare:", out, sheet.size)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        blender_part(a[0], a[1])
    else:
        compose(sys.argv[1], sys.argv[2], sys.argv[4:])
