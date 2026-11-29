"""Blender (headless): Peter and Jesus story pack, the lake shore -> assets/peter/model/shore.glb

The page is the Real Miracles Galilee page (pipeline/mi_galilee.py: Peter's house in Capernaum, the yard with the fig
tree, the lake with Peter's boat, the pebble beach, the far hills), run here in this module's namespace with a few
literal patches applied in memory (asserted; mi_galilee.py is never edited), the way pipeline/pe_characters.py runs the
characters. It is Peter's own home shore, so the house and the boat are his in this story too. Changed for this pack:
  * the Miracles townsfolk are gone; two fixed-colour `bystander1` / `bystander2` (hidden, shown at night in S09)
    stand at the `brazier` (hidden) in the yard, which plays the high priest's courtyard (Luke 22:55);
  * `rooster` on the house's right parapet over the yard, and `roosterCrow` (hidden: head up, beak open, wings out);
  * `bigRock`: a big round boulder at the front left (Matthew 16:18, "on this rock"), printed as its own drawing;
  * `fishNet` (hidden): a net bulging with fish in the water in front of the boat (Luke 5:6, John 21:6);
  * `fishPile` (hidden): the catch dragged up on the beach (John 21:11);
  * `fire` (hidden): the breakfast fire on the beach, a ring of stones, logs, two fish on a stick and a loaf
    (John 21:9).
The roof patch / hole / rubble nodes of the Miracles house stay in the GLB (hidden props there), unused here.
Marks and clearances: docs/peter/SET.md; contract: docs/peter/CONTRACT.md §6.

Modes (repo root, one Blender at a time):
  nice -n 10 blender -b --factory-startup --python pipeline/pe_shore.py -- all       build, preview, verify
  nice -n 10 blender -b --factory-startup --python pipeline/pe_shore.py -- check     build in memory, print checks
Work files: $PE_WORK/set (default /tmp/peter_work/set).
"""
import os, math, json

HERE = os.path.dirname(os.path.abspath(__file__))
MI_PATH = os.path.join(HERE, "mi_galilee.py")

PATCHES = [
    ('"assets/miracles/', '"assets/peter/', None),
    ('"docs/miracles/', '"docs/peter/', None),
    ('"galilee.glb"', '"shore.glb"', 1),
    ('"galilee.blend"', '"shore.blend"', 1),
    ('ENV = "MI_"', 'ENV = "PE_"', 1),
    ('WORK = os.environ.get(ENV + "WORK", "/tmp/miracles_set")',
     'WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/peter_work"), "set")', 1),
    ('PAGE_MATERIAL = "mi_page"', 'PAGE_MATERIAL = "pe_page"', 1),
    ('"galilee', '"shore', None),
    ('"pipeline/mi_galilee.py"', '"pipeline/pe_shore.py (via mi_galilee.py)"', 1),
    ('"马可福音 · Mark 2; 4"', '"路加福音 5; 22 · 马太福音 14; 16 · 约翰福音 21"', 1),
    ('if __name__ == "__main__":', 'if __name__ == "__pe_dispatch__":', 1),
    # the townsfolk -> two bystanders at the courtyard fire (hidden by default)
    ('CROWD = [("crowd1", 0.020, -0.425, 0.285, 95, "stand", "door", "sail"),',
     'CROWD = [("bystander1", 0.105, -0.345, 0.285, -60, "stand", "door", "sail"),\n'
     '         ("bystander2", -0.060, -0.340, 0.300, 58, "stand", "cushion", "deck")]\n'
     '_MI_CROWD = [("crowd1", 0.020, -0.425, 0.285, 95, "stand", "door", "sail"),', 1),
]
src = open(MI_PATH, encoding="utf-8").read()
for old, new, n in PATCHES:
    got = src.count(old)
    assert got and (n is None or got == n), f"mi_galilee.py changed: {old!r} found {got}x (expected {n})"
    src = src.replace(old, new)
exec(compile(src, MI_PATH, "exec"), globals())

import bpy                                                                       # noqa: E402
import numpy as np                                                               # noqa: E402

# ============================================================================================ this pack's layout
ROCK = (-0.470, 0.110)
BRAZIER = (0.020, -0.295)
STOOL = (0.015, -0.215)                       # under Peter's hips when he sits at C_PETER (0.015, -0.20)
ROOSTER = (-0.027, -0.300, PARA)              # standing on the right parapet, facing the yard (+x)
NET_C = (0.360, -0.215)                       # in the water in front of the boat (hull front z -0.27)
PILE = (0.470, -0.045)                        # on the beach, right of the fire
FIRE = (0.260, -0.075)
TIMELINE = os.path.join(ROOT, "assets/peter/timeline.json")
HIDDEN = ["roofHole", "rubble", "roosterCrow", "fishNet", "fishPile", "fire", "brazier", "bystander1", "bystander2"]
COLOURS.update({"rock": "#A39C92", "clay": "#B5653A", "coal": "#3A3330", "rooster": "#F2E6CC", "comb": "#D2402F",
                "beak": "#E3A22A", "tailF": "#3E6E4E", "net": "#E9DDBF", "fish": "#8FA4B8", "stone": "#9C958C",
                "wood": "#6B4A30", "bread": "#C98A4A"})

G = 0.0
MARKS = {   # label: (x, z, floor y, head top or None)   docs/peter/CONTRACT.md §6 (from storyboard/story.py)
    "NETS_P": (0.30, -0.05, G, None), "NETS_A": (0.42, -0.06, G, None), "J_BEACH": (0.20, -0.04, G, None),
    "J_ROAD": (0.02, 0.04, G, None),
    "B_JESUS": (0.45, -0.35, DECK, None), "B_PETER": (0.355, -0.325, DECK, None),
    "B_ANDREW": (0.275, -0.325, DECK, None), "P_KNEEL": (0.365, -0.335, DECK, None),
    "J_WATER": (0.49, -0.195, LAKE_Y, None), "P_STEP": (0.37, -0.205, LAKE_Y, None),
    "P_SAVED": (0.395, -0.198, LAKE_Y, None),
    "R_JESUS": (-0.33, 0.06, G, None), "R_PETER": (-0.22, 0.10, G, None), "R_ANDREW": (-0.13, 0.04, G, None),
    "R_JOHN": (-0.12, 0.15, G, None),
    "C_PETER": (0.015, -0.20, G, None), "C_JESUS": (0.080, -0.40, G, None),
    "F_JESUS": (0.19, -0.02, G, None), "F_PETER": (0.30, 0.02, G, None), "F_ANDREW": (0.40, -0.02, G, None),
    "F_JOHN": (0.42, 0.06, G, None), "P_SHORE": (0.33, -0.05, G, None), "END_J": (0.16, 0.06, G, None),
    "END_P": (0.28, 0.08, G, None)}
INDOOR = set()
HEIGHTS = {"jesus": 0.36, "peter": 0.381, "man": 0.34, "andrew": 0.37, "john": 0.33}
CONTRACT_PATHS = []
TL_MOVES = _timeline_moves()
HARD_PTS = [(x, z) for x, z, _, _ in MARKS.values()]
HARD_SEGS = [((a[0], a[1]), (b[0], b[1])) for _, a, b, _, _ in TL_MOVES]
NEED = ["shore", "house", "roofPatch", "roofHole", "rubble", "stair", "bystander1", "bystander2", "yard", "figTree",
        "olivePress", "road", "ground", "beach", "lake", "lakeWater", "boat", "cushion", "hills", "bigRock", "brazier",
        "rooster", "roosterCrow", "fishNet", "fishPile", "fire"]


def _chars_proposal():
    """docs/peter/CONTRACT.md §2: Jesus centre, Peter right (the Miracles slots); the left slot holds the rock"""
    return {"jesus": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.36, "box": [-0.15, 0.015, 0.15, 0.38]},
            "peter": {"sheetX": 0.32, "sheetY": 0.015, "height": 0.38, "box": [0.17, 0.015, 0.47, 0.40]}}


CHAR_PROPOSAL, CHARS_FROM_FILE = _chars()
CHAR_PROPOSAL.pop("man", None); CHAR_PROPOSAL.pop("man_mat", None)
# the man's slot (left) and his mat's place (middle band, left) are free: the rock and the rooster are drawn there
DRAWINGS["rock"] = dict(P_FRONT(), scale=0.85, cx=-0.320, y0=0.040, members=["bigRock"])
DRAWINGS["rooster"] = dict(P_FRONT(), scale=0.42, cx=-0.300, y0=0.360, members=["rooster"])
CONSTS.update({
    "roosterCrow": {"rooster": ("rooster", "rooster"), "comb": ("rooster", "comb"), "beak": ("rooster", "beak"),
                    "tailF": ("rooster", "tailF")},
    "brazier": {"clay": ("house", "roof"), "coal": ("rock", "rock"), "stone": ("rock", "rock")},
    "fishNet": {"net": ("boat", "sail"), "fish": ("rock", "rock")},
    "fishPile": {"fish": ("rock", "rock")},
    "fire": {"stone": ("rock", "rock"), "wood": ("boat", "hull"), "fish": ("rock", "rock"), "bread": ("house", "roof")},
})
ORDER = [n for n in ORDER if not n.startswith("crowd")] + ["bigRock", "brazier", "rooster", "roosterCrow", "fishNet",
                                                            "fishPile", "fire"]


# ============================================================================================ new pieces
def build_rock(root):
    """bigRock: one big round boulder with a smaller one leaning on its right (printed front view)"""
    mb = MB()
    rx, rz = ROCK
    lumpy(mb, (rx, 0.058, rz), 0.072, "rock", seg=20, rings=10, sh=0.88, sx=1.18, sz=0.80, amp=0.10, seed=3,
          flat_bottom=0.0)
    lumpy(mb, (rx + 0.112, 0.026, rz + 0.026), 0.034, "rock", seg=14, rings=8, sh=0.85, sx=1.1, sz=0.85, amp=0.14,
          seed=7, flat_bottom=0.0)
    return make_obj("bigRock", mb, root, origin=(rx, 0.0, rz), smooth_angle=55)


def _rooster_mesh(mb, crow):
    """a plump rooster in profile, beak to +x, standing on the parapet; crow = head thrown up, beak open, wings out"""
    x, z, y0 = ROOSTER
    k = 1.0
    sphere(mb, (x, y0 + 0.030, z), 0.022, "rooster", seg=14, rings=9, sx=1.25, sh=0.95, sz=0.85)      # body
    hx, hy = (x + 0.020, y0 + 0.060) if not crow else (x + 0.014, y0 + 0.068)
    tube(mb, [(x + 0.012, y0 + 0.040, z), (hx, hy - 0.006, z)], 0.009, "rooster", seg=10)          # neck
    sphere(mb, (hx, hy, z), 0.011, "rooster", seg=12, rings=8)                                     # head
    for i in range(3):                                                                              # comb
        sphere(mb, (hx - 0.007 + 0.006 * i, hy + 0.011 + (0.002 if i == 1 else 0.0), z), 0.0058, "comb", seg=8, rings=5)
    sphere(mb, (hx + 0.004, hy - 0.012, z), 0.0055, "comb", seg=8, rings=5, sh=1.4)                # wattle
    if not crow:
        tube(mb, [(hx + 0.008, hy, z), (hx + 0.020, hy - 0.003, z)], [0.0050, 0.0015], "beak", seg=6)
    else:                                                                                           # beak up, open
        tube(mb, [(hx + 0.006, hy + 0.006, z), (hx + 0.013, hy + 0.018, z)], [0.0045, 0.0012], "beak", seg=6)
        tube(mb, [(hx + 0.008, hy + 0.002, z), (hx + 0.019, hy + 0.006, z)], [0.0042, 0.0012], "beak", seg=6)
    for j, (dy, dx) in enumerate(((0.040, -0.040), (0.050, -0.034), (0.030, -0.042))):              # tail feathers
        tube(mb, [(x - 0.018, y0 + 0.032, z), (x - 0.026, y0 + dy - 0.004, z), (x + dx, y0 + dy + 0.006, z)],
             [0.007, 0.006, 0.002], "tailF", seg=8)
    if crow:                                                                                        # wings out
        for s in (-1, 1):
            tube(mb, [(x, y0 + 0.036, z + s * 0.016), (x - 0.010, y0 + 0.052, z + s * 0.030),
                      (x - 0.020, y0 + 0.058, z + s * 0.034)], [0.008, 0.006, 0.002], "rooster", seg=8)
    for s in (-1, 1):                                                                               # legs
        tube(mb, [(x + 0.002, y0 + 0.012, z + s * 0.007), (x + 0.004, y0 + 0.0, z + s * 0.007)], 0.0022, "beak",
             seg=6)
    mb.P = list(mb.V)


def build_rooster(root):
    mb = MB(); _rooster_mesh(mb, False)
    ob = make_obj("rooster", mb, root, origin=ROOSTER[:1] + (ROOSTER[2], ROOSTER[1]), smooth_angle=60)
    mb2 = MB(); mb2.nr = True; _rooster_mesh(mb2, True)
    ob2 = make_obj("roosterCrow", mb2, root, origin=ROOSTER[:1] + (ROOSTER[2], ROOSTER[1]), smooth_angle=60)
    return ob, ob2


def build_brazier(root):
    """brazier: a clay fire bowl on three short legs, glowing coals (named texels; the flames are FX brazier_fire)"""
    mb = MB(); mb.nr = True
    bx, bz = BRAZIER
    lathe(mb, [(0.0, 0.040), (0.020, 0.040), (0.034, 0.052), (0.038, 0.068), (0.034, 0.070), (0.030, 0.058),
               (0.0, 0.056)], "clay", C=(bx, 0.0, bz), seg=18)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        tube(mb, [(bx + 0.022 * math.cos(a), 0.044, bz + 0.022 * math.sin(a)),
                  (bx + 0.030 * math.cos(a), 0.0, bz + 0.030 * math.sin(a))], 0.0045, "clay", seg=6)
    for k in range(7):
        a = 2.3 * k; r = 0.016 * (k % 3) / 2.0
        lumpy(mb, (bx + r * math.cos(a), 0.062, bz + r * math.sin(a)), 0.009, "coal", seg=8, rings=5, sh=0.7,
              amp=0.25, seed=k + 11)
    sx, sz = STOOL                                       # Peter's low stone seat (top 0.04 = the seated clips' seat)
    lathe(mb, [(0.0, 0.0), (0.034, 0.0), (0.036, 0.020), (0.032, 0.037), (0.024, 0.041), (0.0, 0.042)], "stone",
          C=(sx, 0.0, sz), seg=16)
    mb.nr = False
    return make_obj("brazier", mb, root, origin=(bx, 0.0, bz), smooth_angle=50)


def _fish(mb, c, L, yaw, reg="fish", tilt=0.0):
    """a small fish: a squashed spindle and a forked tail, length L, heading yaw (deg, 0 = +x)"""
    x, y, z = c; a = math.radians(yaw)
    ux, uz = math.cos(a), math.sin(a)
    i0 = len(mb.V)
    sphere(mb, (x, y, z), L * 0.36, reg, seg=10, rings=6, sx=1.0, sh=0.42, sz=0.42)
    for i in range(i0, len(mb.V)):                       # stretch along the heading
        vx, vy, vz = mb.V[i]
        dx, dy, dz = vx - x, vy - y, vz - z
        along = dx * ux + dz * uz; side = -dx * uz + dz * ux
        along *= 1.4
        dy += along * tilt
        mb.V[i] = (x + along * ux - side * uz, y + dy, z + along * uz + side * ux)
    tx, tz = x - ux * L * 0.55, z - uz * L * 0.55
    for s in (-1, 1):
        tube(mb, [(tx + ux * 0.004, y, tz + uz * 0.004), (tx - ux * L * 0.18, y + s * L * 0.14, tz - uz * L * 0.18)],
             [L * 0.08, L * 0.02], reg, seg=6)


def build_net(root):
    """fishNet: a round bulging net in the water, fish heads and tails poking out, the rim floating"""
    mb = MB(); mb.nr = True
    nx, nz = NET_C
    lumpy(mb, (nx, 0.010, nz), 0.060, "net", seg=22, rings=8, sh=0.40, sx=1.5, sz=0.62, amp=0.10, seed=21)
    rnd = np.random.RandomState(5)
    for k in range(14):
        a = TAU * k / 14 + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(0.2, 0.85)
        _fish(mb, (nx + 0.080 * r * math.cos(a), 0.024 + 0.006 * rnd.rand(), nz + 0.034 * r * math.sin(a)),
              rnd.uniform(0.022, 0.030), rnd.uniform(0, 360), tilt=rnd.uniform(-0.3, 0.3))
    mb.nr = False
    mb.P = list(mb.V)
    return make_obj("fishNet", mb, root, origin=(nx, 0.0, nz), smooth_angle=60)


def build_pile(root):
    """fishPile: the big catch heaped on the beach"""
    mb = MB(); mb.nr = True
    px, pz = PILE
    rnd = np.random.RandomState(9)
    for k in range(18):
        r = 0.045 * math.sqrt(rnd.rand()); a = rnd.uniform(0, TAU)
        h = 0.006 + 0.020 * max(0.0, 1 - r / 0.045) * rnd.uniform(0.5, 1.0)
        _fish(mb, (px + r * math.cos(a) * 1.3, h, pz + r * math.sin(a) * 0.7), rnd.uniform(0.024, 0.032),
              rnd.uniform(0, 360), tilt=rnd.uniform(-0.2, 0.2))
    mb.nr = False
    mb.P = list(mb.V)
    return make_obj("fishPile", mb, root, origin=(px, 0.0, pz), smooth_angle=60)


def build_fire(root):
    """fire: a ring of stones, crossed logs, two fish on a stick over it and a round loaf on a stone (the flames are
    FX beach_fire = brazier_fire)"""
    mb = MB(); mb.nr = True
    fx_, fz = FIRE
    for k in range(9):
        a = TAU * k / 9
        lumpy(mb, (fx_ + 0.040 * math.cos(a), 0.008, fz + 0.026 * math.sin(a)), 0.012, "stone", seg=8, rings=5,
              sh=0.7, amp=0.2, seed=k + 31, flat_bottom=0.0)
    for a in (20, 80, 140):
        r = math.radians(a)
        tube(mb, [(fx_ - 0.030 * math.cos(r), 0.006, fz - 0.018 * math.sin(r)),
                  (fx_ + 0.030 * math.cos(r), 0.016, fz + 0.018 * math.sin(r))], 0.0055, "wood", seg=7)
    tube(mb, [(fx_ - 0.050, 0.040, fz - 0.004), (fx_ + 0.050, 0.040, fz + 0.004)], 0.0022, "wood", seg=6)   # spit
    for s in (-1, 1):
        tube(mb, [(fx_ + s * 0.050, 0.0, fz + s * 0.004), (fx_ + s * 0.050, 0.044, fz + s * 0.004)], 0.0028, "wood",
             seg=6)
        _fish(mb, (fx_ + s * 0.016, 0.034, fz), 0.028, 0.0, tilt=0.0)
    lathe(mb, [(0.0, 0.018), (0.016, 0.018), (0.018, 0.024), (0.012, 0.030), (0.0, 0.031)], "bread",
          C=(fx_ + 0.060, 0.0, fz + 0.026), seg=14)
    lumpy(mb, (fx_ + 0.060, 0.009, fz + 0.026), 0.013, "stone", seg=8, rings=5, sh=0.7, amp=0.15, seed=51,
          flat_bottom=0.0)
    mb.nr = False
    mb.P = list(mb.V)
    return make_obj("fire", mb, root, origin=(fx_, 0.0, fz), smooth_angle=55)


def mode_build():
    """mi_galilee.mode_build with this pack's root name and pieces (the original, unchanged, is not called: it would
    build the Miracles townsfolk list and omit the new nodes)"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    root = link(bpy.data.objects.new("shore", None))
    objs = {}
    objs["house"], objs["houseIn"], objs["roofPatch"], objs["roofHole"], objs["rubble"] = build_house(root)
    objs["stair"] = build_stair(root)
    for c in CROWD:
        objs[c[0]] = build_person(root, *c)
    objs["yard"], objs["road"], objs["ground"], objs["beach"], roads = build_ground(root)
    objs["figTree"] = build_fig(objs["yard"])
    objs["olivePress"] = build_press(objs["yard"])
    rig, objs["lakeWater"] = build_lake(root)
    objs["boat"], objs["cushion"] = build_boat(root)
    objs["hills"] = build_hills(root)
    objs["bigRock"] = build_rock(root)
    objs["rooster"], objs["roosterCrow"] = build_rooster(root)
    objs["brazier"] = build_brazier(root)
    objs["fishNet"] = build_net(root)
    objs["fishPile"] = build_pile(root)
    objs["fire"] = build_fire(root)
    boat_rock(objs["boat"])
    bpy.context.view_layer.update()
    src = raster_sources(objs, {})
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("SHORE_TRIS", total, json.dumps(tris))
    lay = check_layout()
    hard, info = check_clearance(objs)
    print("LAYOUT", "OK" if not lay else lay)
    print("BBOXES", json.dumps({g: [round(float(v), 3) for v in d["bboxSheet"]] for g, d in DRAWINGS.items()}))
    print("CLEARANCE", "OK" if not hard else json.dumps(hard))
    print("CLEARANCE_MIN", json.dumps(MARGINS))
    if total > MAX_TRIS:
        print("OVER_BUDGET", total)
    if MODE == "check":
        return
    RS[0] = 2
    idb2, regname, crease2 = raster_drawings(src)
    RS[0] = 1
    idb = idb2[1::2, 1::2]
    crease = crease2.reshape(PAGE[1], 2, PAGE[0], 2).any(axis=(1, 3))
    fixed, missing, tex = fix_faces(objs, idb, regname, crease)
    const = write_set_id(idb2, regname, crease2, tex)
    print("FIXED_FACES", json.dumps(fixed), "MISSING", missing)
    tex_img, demo = compose_sheets(idb, regname, crease)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    pm = page_mat()
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pm)
        ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
        for an in ("px", "ph", "pz", "nr"):
            if an in ob.data.attributes:
                ob.data.attributes.remove(ob.data.attributes[an])
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [root] + list(root.children_recursive):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = root
    sc.frame_set(1)
    bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_yup=True, export_apply=False,
                              export_skins=True, export_animations=True, export_def_bones=False,
                              export_texcoords=True, export_normals=True, export_materials='EXPORT',
                              export_morph=False, export_anim_single_armature=False)
    hmax = {n: round(float(max(v[1] for v in world_verts(ob))), 4) for n, ob in objs.items()}
    write_design(objs, tris, total, hmax, const, hard, info)
    STATE.update(objs=objs, tex=tex_img, demo=demo, root=root, rig=rig)
    print("BUILD_OK", GLB, total, "MISSING" if missing else "")


def pe_views():
    """this pack's places with every new prop shown (after mode_preview, same camera, lights and printed texture)"""
    sc = bpy.context.scene; cam = sc.camera; objs = STATE["objs"]

    def vis(n, on):
        for o in [objs[n]] + list(objs[n].children_recursive):
            o.hide_render = not on

    def shoot(name, eye, tgt, vfov, res):
        e = B(*eye); g = B(*tgt)
        cam.location = e; cam.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler()
        cam.data.angle_y = math.radians(vfov)
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = os.path.join(MODEL, name + ".png"); bpy.ops.render.render(write_still=True)
    for n in ("fishNet", "fishPile", "fire", "brazier", "bystander1", "bystander2", "rooster"):
        vis(n, True)
    vis("roosterCrow", False)
    for n in ("roofHole", "rubble"):
        vis(n, False)
    shoot("shore_preview_pe_courtyard", (0.30, 0.24, 0.22), (0.0, 0.12, -0.32), 46, (1200, 900))
    shoot("shore_preview_pe_lake", (0.26, 0.20, 0.22), (0.42, 0.06, -0.25), 46, (1200, 900))
    shoot("shore_preview_pe_rock_fire", (-0.05, 0.32, 0.62), (-0.08, 0.05, -0.02), 50, (1400, 900))
    vis("rooster", False); vis("roosterCrow", True)
    shoot("shore_preview_pe_rooster_crow", (0.14, 0.52, -0.08), (-0.027, 0.46, -0.30), 28, (900, 900))
    vis("rooster", True); vis("roosterCrow", False)


TITLE = {"hanzi": "彼得和耶稣", "pinyin": "bǐ dé hé yē sū", "english": "Peter and Jesus", "box": 76, "gap": 60,
         "cy": 110, "label": "DoodLive · 涂上颜色，再用手机扫一扫",
         "note": "box / gap / cy from tools/story/sheet_peter.py title-search (worst NCC 0.432, lastsupper-A4)"}

if MODE in ("build", "all", "preview", "check"):
    mode_build()
if MODE in ("preview", "all"):
    mode_preview()
if MODE in ("preview", "all"):
    pe_views()
if MODE in ("verify", "all"):
    mode_verify()
