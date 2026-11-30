"""Per character GLB: triangles, vertices, bones (finger bones), blend shapes, materials, UV sets. No Blender needed."""
import json, struct, sys, glob, os
def load(p):
    b = open(p, "rb").read()
    assert b[:4] == b"glTF"
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n])
SETS = {"desert","palace","bethlehem","babylon","egypt","homeland","heaven","coast","twolands","galilee","jerusalem","garden","damascus","shore","shinar","jericho","carmel"}
rows = []
for s in sys.argv[1:]:
    for p in sorted(glob.glob(f"assets/{s}/model/*.glb")):
        name = os.path.basename(p)[:-4]
        if name in SETS: continue
        g = load(p); acc = g.get("accessors", [])
        tris = verts = 0; uvs = set(); morph = 0
        for m in g.get("meshes", []):
            for pr in m.get("primitives", []):
                tris += acc[pr["indices"]]["count"] // 3 if "indices" in pr else acc[pr["attributes"]["POSITION"]]["count"] // 3
                verts += acc[pr["attributes"]["POSITION"]]["count"]
                uvs |= {k for k in pr["attributes"] if k.startswith("TEXCOORD")}
                morph = max(morph, len(pr.get("targets", [])))
        joints = [g["nodes"][j].get("name", "") for sk in g.get("skins", []) for j in sk["joints"]]
        fingers = [j for j in joints if any(t in j.lower() for t in ("finger", "thumb", "index", "middle", "ring", "pinky"))]
        rows.append((s, name, tris, verts, len(joints), len(fingers), morph, len(uvs), len(g.get("materials", [])), os.path.getsize(p) // 1024))
print(f"{'story':14}{'char':12}{'tris':>7}{'verts':>7}{'bones':>6}{'finger':>7}{'morph':>6}{'uv':>3}{'mat':>4}{'KB':>6}")
for r in rows: print(f"{r[0]:14}{r[1]:12}{r[2]:>7}{r[3]:>7}{r[4]:>6}{r[5]:>7}{r[6]:>6}{r[7]:>3}{r[8]:>4}{r[9]:>6}")
