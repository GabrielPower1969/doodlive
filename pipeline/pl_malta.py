"""Blender (headless): Paul and the Big Storm (story pack `paul`), the set -> assets/paul/model/malta.glb

One tabletop page, the voyage and Malta (docs/paul/CONTRACT.md §6, DESIGN.md §2, storyboard/story.py).
THE WHOLE A4 PAGE IS GROUND (the David way, LESSONS L51 / L54, CONTRACT §6.1): `ground` covers the page rectangle
x -0.62..0.62, z -1.51..+0.244 at y ~0.0005 with three zones: `sea` (back left, behind the water's edge), `grass` (the
low hill round Publius's house at the back right) and `sand` (the rest: the front beach and the strip up the right
side). Each zone maps the page affinely into ONE clean rectangle (>= 7 px from any printed line) of its printed swatch:
sea <- the water band under the ship drawing, sand <- the dune behind the fire drawing, grass <- the lawn in front of
the villa drawing. Gentle relief (sea ripples, dunes, the hill) fades to flat near every mark, walk and footprint.

Pieces: `ship` (a Roman grain ship, bow +x, deck top 0.10, low rail; looping action `shipRock`, 6 s, +-2 deg roll about
its long axis at deck height) with the children `mast` (mast + yard), `sail` (square sun-yellow sail with a red stripe,
hidden S04 -> S12), `stern` (the stern end of the hull, the swan-neck post and both steering oars; hidden S08 -> S12)
and `cargo` (sacks + jars; hidden S04 -> S12) — all four rock with the ship and are their own nodes. `sandbar` (pale
sand shape in the water under the bow), `planks` (five boards in the shallows, hidden at the start), `crete` (far hills
+ a tiny lighthouse at the back-left edge), `beach` (empty, camera target), `rocks` (three, at the waterline), `fire`
(ring of stones + logs; flames are FX), `sticks` (a small pile), `villa` (white house, tiled hip roof, sky-blue door
and shutters, a paved porch with an awning, no posts), `bed` (on the porch, head end -x), `olives` (two trees).

Method: pipeline/nt_stable.py (The First Christmas) runs here in this script's namespace with literal patches applied in
memory (asserted, so a change upstream fails loudly; nt_stable.py is not edited): its generic machinery (MB, story_kit
stage, fix_faces, clean_rects, write_set_id, the clearance rule, region_cells, compose_sheets, mannequins) is reused;
the layout, the pieces, the ground, build / design / preview / verify are this pack's own.

UV0 (every mesh, one material `pl_page` = the scanned art rectangle): as nt_stable.py — each piece belongs to one
drawing on the sheet (u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227); faces edge-on or hidden in their
own drawing take one clean texel of their own region; no-raster bits (mast, yard, sandbar, planks, crete, olive
trunks) take a named texel; the ground takes its zone rectangles.

Coordinates. Design / glTF (x, h, z): art-width units, page = XZ plane at h = 0, +z toward the viewer, +x right,
z = 0 at the art rectangle's bottom edge. In Blender (Z up) a design point (x, h, z) is (X, Y, Z) = (x, -z, h).

Modes (repo root; one Blender at a time):
  nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
      --python pipeline/pl_malta.py -- all          (build | check | preview | verify | all)
Work files: $PL_WORK/set (default /tmp/paul_work/set). Nodes, clearances, deviations: docs/paul/SET.md.
"""
import os, sys, math, json

_HERE = os.path.dirname(os.path.abspath(__file__))
NT_PATH = os.path.join(_HERE, "nt_stable.py")
PATCHES = [   # (old, new, expected count) applied to nt_stable.py's source before it runs here
    ('MODEL = os.path.join(ROOT, "assets/nativity/model")', 'MODEL = os.path.join(ROOT, "assets/paul/model")', 1),
    ('SETDIR = os.path.join(ROOT, "assets/nativity/set")', 'SETDIR = os.path.join(ROOT, "assets/paul/set")', 1),
    ('GLB = os.path.join(MODEL, "stable.glb")', 'GLB = os.path.join(MODEL, "malta.glb")', 1),
    ('BLEND = os.path.join(MODEL, "stable.blend")', 'BLEND = os.path.join(MODEL, "malta.blend")', 1),
    ('DESIGN_JSON = os.path.join(ROOT, "assets/nativity/design.json")',
     'DESIGN_JSON = os.path.join(ROOT, "assets/paul/design.json")', 1),
    ('ENV = "NT_"', 'ENV = "PL_"', 1),
    ('WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/nativity_set"), "set")',
     'WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/paul_work"), "set")', 1),
    ('PAGE_MATERIAL = "nt_page"', 'PAGE_MATERIAL = "pl_page"', 1),
    ('save_png(line, os.path.join(SETDIR, "stable_drawings_lineart.png"))',
     'save_png(line, os.path.join(WORK, "malta_drawings_lineart.png"))', 1),
    ('save_png(demo, os.path.join(SETDIR, "stable_drawings_demo.png"))',
     'save_png(demo, os.path.join(WORK, "malta_drawings_demo.png"))', 1),
    ('if __name__ == "__main__":\n    if MODE in ("build", "all", "preview", "check"):',
     'if False:\n    if MODE in ("build", "all", "preview", "check"):', 1),
]


def _patched_nt():
    src = open(NT_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"nt_stable.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


exec(compile(_patched_nt(), NT_PATH, "exec"), globals())      # noqa: S102  (MB, stage, fix_faces, checks, ...)
import bpy                                                     # noqa: E402
import numpy as np                                             # noqa: E402
from mathutils import Vector                                   # noqa: E402

# ============================================================================================ layout (CONTRACT §6.2)
DECK = 0.10
SHIP_X = (-0.56, -0.06)                    # stern end, bow end
SHIP_ZC = -0.51                            # hull centre line (hull z -0.60..-0.42)
SHIP_HB = 0.09                             # half beam at the widest (x -0.32)
SHIP_O = (-0.31, DECK, SHIP_ZC)            # pivot of `ship` (shipRock rolls about the long axis at deck height)
KEEL = -0.022                              # hull bottom (under the sea surface)
RAIL = 0.125                               # gunwale top amidships (rail 0.025 above the deck)
CAP = 0.006                                # bulwark thickness
STERN_X = -0.44                            # the stern part (x < -0.44) breaks away in S08
MAST = (-0.30, -0.51)
MAST_TOP = 0.55
SAIL = (-0.41, -0.19, 0.272, 0.52, -0.5245)   # x0 x1 h0 h1 z: behind the mast; bottom 0.272 = deck + 0.172 (overhead)
SAIL_YAW = math.radians(5.0)               # braced 5 deg about the mast (left end forward): the helm -> cargo walk and
                                           # J_DECK both keep >= 0.035 under it
STRIPE = (0.374, 0.426)
CARGO_AT = (-0.072, 0.300, -0.51)          # the cargo's place in the ship drawing (1.9x, right of the sail)
CARGO = [("sack", -0.248, -0.566, 0.020), ("sack", -0.222, -0.542, 0.016), ("jar", -0.199, -0.568, 0.012),
         ("jar", -0.186, -0.548, 0.011), ("sack", -0.214, -0.578, 0.013)]
SANDBAR = (-0.01, -0.50, 0.070)            # centre, radius (0.14 x 0.112)
PLANKS = [(-0.47, -0.33, 0.4), (-0.38, -0.36, -0.3), (-0.27, -0.27, 0.2), (-0.15, -0.35, -0.5), (-0.08, -0.26, 0.9)]
CRETE = (-0.62, -0.10, -1.49, -1.20)       # x0 x1 z0 z1
LIGHTHOUSE = (-0.14, -1.33)
ROCKS = [(-0.56, -0.18, 0.034), (0.10, -0.34, 0.028), (0.13, -0.72, 0.030)]   # (0.16, -0.62) moved: see SET.md
FIRE = (0.18, -0.08)
FIRE_R = 0.046                             # stone ring radius (stone centres; outer edge ~0.058)
STICKS = (-0.03, 0.13)                     # contract (-0.10, 0.08) moved: see SET.md (END_J stood in it)
VILLA = (0.26, 0.56, -0.98, -0.80, 0.20, 0.30)   # x0 x1 z0 z1 wall top roof ridge
PORCH = (0.16, 0.60, -0.80, -0.58)         # paved porch at ground level (h 0.003)
AWNING = (0.27, 0.55, -0.80, -0.735, 0.205, 0.188)   # x0 x1 zWall zFront hWall hFront (no posts)
DOOR = (0.385, 0.445, 0.112)
WINDOWS = ((0.295, 0.345), (0.485, 0.535))
WIN_H = (0.085, 0.145)
BED = (0.25, 0.55, -0.72, -0.64)           # x0 x1 z0 z1 (0.30 long: the elder is 0.291; contract 0.33..0.47)
BED_Y = 0.05
OLIVES = [(0.22, -0.92), (0.58, -0.84)]
OLIVE_H = 0.14
BEACH = (-0.05, -0.05)
WATERLINE = [(-0.70, -0.20), (-0.60, -0.20), (-0.35, -0.205), (-0.10, -0.22), (0.06, -0.30), (0.12, -0.50),
             (0.155, -0.95), (0.20, -1.49), (0.21, -1.62)]
GRASS = [(0.70, -0.48), (0.42, -0.50), (0.27, -0.53), (0.205, -0.62), (0.185, -0.80), (0.21, -1.05), (0.25, -1.30),
         (0.28, -1.62)]

# ============================================================================================ marks and paths
HEAD = {"paul": 0.306, "julius": 0.353, "skipper": 0.31, "publius": 0.315, "elder": 0.291, "gabriel": 0.40}
G, DK = 0.0, DECK
MARKS = {   # label: (x, z, floor y, actor) — every mark of docs/paul/storyboard/story.py (PARK is off the page)
    "P_DECK": (-0.18, -0.48, DK, "paul"), "P_BOW": (-0.12, -0.50, DK, "paul"), "P_MID": (-0.26, -0.46, DK, "paul"),
    "J_DECK": (-0.39, -0.48, DK, "julius"), "J_EAT": (-0.45, -0.50, DK, "julius"),
    "S_HELM": (-0.51, -0.54, DK, "skipper"), "S_CARGO": (-0.30, -0.57, DK, "skipper"),
    "S_EAT": (-0.34, -0.46, DK, "skipper"), "S_BOW": (-0.11, -0.51, DK, "skipper"),
    "ANGEL": (-0.12, -0.30, 0.16, "gabriel"),
    "W_P": (-0.18, -0.30, G, "paul"), "W_J": (-0.32, -0.29, G, "julius"), "W_S": (-0.46, -0.31, G, "skipper"),
    "SH_P": (-0.12, -0.10, G, "paul"), "SH_J": (-0.28, -0.11, G, "julius"), "SH_S": (-0.44, -0.09, G, "skipper"),
    "FIRE_P": (0.06, -0.03, G, "paul"), "FIRE_J": (0.10, -0.20, G, "julius"), "FIRE_S": (0.27, -0.19, G, "skipper"),
    "FIRE_PB": (0.31, -0.03, G, "publius"), "PB_IN": (0.52, 0.04, G, "publius"), "STICKS_P": (-0.04, 0.05, G, "paul"),
    "ELDER_BED": (0.40, -0.68, BED_Y, "elder"), "PRAY_P": (0.19, -0.63, G, "paul"), "PB_BED": (0.50, -0.57, G, "publius"),
    "P_PORCH": (0.22, -0.56, G, "paul"),
    "END_S": (-0.22, 0.06, G, "skipper"), "END_J": (-0.08, 0.04, G, "julius"), "END_P": (0.06, 0.08, G, "paul"),
    "END_PB": (0.20, 0.04, G, "publius"), "END_E": (0.34, 0.07, G, "elder"),
}
PATHS = [   # story.py straight moves between consecutive marks of one actor (no snap)
    ("S04 skipper", ["S_HELM", "S_CARGO"]),
    ("S09 paul", ["W_P", "SH_P", "FIRE_P"]), ("S09 julius", ["W_J", "SH_J"]), ("S09 skipper", ["W_S", "SH_S"]),
    ("S09 publius", ["PB_IN", "FIRE_PB"]),
    ("S10 paul", ["STICKS_P", "FIRE_P"]),
    ("S11 paul", ["P_PORCH", "PRAY_P"]),
]
DECK_MARKS = [k for k, v in MARKS.items() if v[2] == DK]
# the hull, deck and rail are the floor of every deck mark (contact geometry); the mast, sail and cargo are checked
EXEMPT = {k: {"ship"} for k in DECK_MARKS}
EXEMPT["S_HELM"] = {"ship", "stern"}          # the skipper holds the steering oar
EXEMPT["S_CARGO"] = {"ship", "cargo"}         # ... and heaves a sack from the pile beside him
EXEMPT["ELDER_BED"] = {"bed"}                 # lies on it
EXEMPT["STICKS_P"] = {"sticks"}               # picks them up
# the bed has to be as long as the elder (0.30): PRAY_P (0.25, -0.65) -> (0.19, -0.63) and PB_BED (0.55, -0.63) ->
# (0.50, -0.57) moved off it, S_EAT (-0.32, -0.44) -> (-0.34, -0.46) away from the front rail (story.py follows, 2026-12-02)
PROPOSED = {}
TERRAIN = {"ground", "sandbar", "planks"}
NODE_OF_MESH = {}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()] + list(PROPOSED.values())
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring: DESIGN-DIRECTION crayons; no near-white demo paint (DGPaperLit reads min rgb > ~0.6 as unpainted)
COLOURS = {
    "sea": "#3E9AD8", "sand": "#E3C38A", "grass": "#5DB36A",
    "hull": "#9A5A2C", "deck": "#C98B4E", "sail": "#FFC93C", "stripe": "#E8553D", "wood": "#7A4A2E",
    "sack": "#D8B27A", "jar": "#C8663C", "plank": "#C98B4E", "sandbar": "#E3C38A",
    "rock": "#8F8A84", "sticks": "#A8743F",
    "wall": "#E6CC98", "roof": "#D9623B", "door": "#4BA3E3", "porch": "#C9A27A", "olive": "#7FA05A",
    "trunk": "#8E5F3A", "frame": "#8E5F3A", "mattress": "#EBD28F", "blanket": "#C99AA8",
    "hills": "#8E82A6", "tower": "#DDBE8E", "light": "#F59A2F",
}
UNPAINTED = "#D6C39A"         # set._BaseColor: unpainted paper (and near-white paint) = pale dry sand, not paper
REGION_HEX = {}


# ============================================================================================ small helpers
def smooth01(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def hull_hb(x):
    """half beam of the hull at x: a round belly, a blunt rounded bow (+x) and a rounded stern"""
    if x >= -0.32:
        t = min(0.999, (x + 0.32) / 0.265)
        return SHIP_HB * math.sqrt(1 - t * t) ** 0.85
    t = min(0.999, (-0.32 - x) / 0.275)
    return SHIP_HB * math.sqrt(1 - t * t)


def hull_g(x):
    """gunwale height: the bow rises a little, the stern sweeps up toward the post"""
    return RAIL + 0.030 * smooth01(-0.15, -0.06, x) + 0.022 * smooth01(-0.47, -0.56, x)


def hull_sec(t):
    return 0.62 + 0.38 * math.sin(0.5 * math.pi * min(1.0, t / 0.7))


HULL_TS = [0.0, 0.12, 0.26, 0.42, 0.58, 0.74, 0.88, 1.0]


def deck_inner(x):
    return max(0.0, hull_hb(x) * hull_sec(1.0) - CAP)


def cap_x(mb, ids, sgn, reg="hull"):
    """close a hull section (vertex ids, a simple polygon in the plane x = const) facing sgn * x"""
    pts = [mb.V[i] for i in ids]
    tris = tessellate_polygon([[Vector((p[2], p[1], 0.0)) for p in pts]])
    for t in tris:
        mb.fo([ids[i] for i in t], reg, (sgn, 0, 0))


def hull_part(mb, xs, cap_lo=None, cap_hi=None, deck_strips=4):
    """hull skin both sides (keel -> gunwale), bottom, gunwale cap, inner bulwark, deck (strips across), end caps"""
    zc = SHIP_ZC
    outer = {}
    for side in (1, -1):
        rows = []
        for x in xs:
            w = hull_hb(x); g = hull_g(x)
            rows.append([mb.v(x, KEEL + (g - KEEL) * t, zc + side * w * hull_sec(t)) for t in HULL_TS])
        outer[side] = rows
        for i in range(len(xs) - 1):
            for k in range(len(HULL_TS) - 1):
                mb.fo([rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]], "hull", (0, 0.1, side), True)
    for i in range(len(xs) - 1):
        mb.fo([outer[1][i][0], outer[1][i + 1][0], outer[-1][i + 1][0], outer[-1][i][0]], "hull", (0, -1, 0), True)
    inner = {}
    for side in (1, -1):
        ti, dk = [], []
        for x in xs:
            wi = deck_inner(x); g = hull_g(x)
            ti.append(mb.v(x, g, zc + side * wi)); dk.append(mb.v(x, DECK, zc + side * wi))
        inner[side] = (ti, dk)
        for i in range(len(xs) - 1):
            mb.fo([outer[side][i][-1], outer[side][i + 1][-1], ti[i + 1], ti[i]], "hull", (0, 1, 0), False)
            mb.fo([ti[i], ti[i + 1], dk[i + 1], dk[i]], "hull", (0, 0, -side), False)
    cols = []
    for x in xs:
        wi = deck_inner(x)
        cols.append([mb.v(x, DECK, zc - wi + 2 * wi * j / deck_strips) for j in range(deck_strips + 1)])
    for i in range(len(xs) - 1):
        for j in range(deck_strips):
            mb.fo([cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]], "deck", (0, 1, 0), False)
    for ix, sgn in ((cap_lo, -1), (cap_hi, 1)):
        if ix is None:
            continue
        ids = [outer[1][ix][k] for k in range(len(HULL_TS))] + [inner[1][0][ix], inner[1][1][ix],
                                                                inner[-1][1][ix], inner[-1][0][ix]] + \
              [outer[-1][ix][k] for k in reversed(range(len(HULL_TS)))]
        cap_x(mb, ids, sgn)


# ============================================================================================ the ship
def sail_pt(x, h, dz=0.0):
    """a point of the sail plane (x along the yard, dz aft offset) braced SAIL_YAW about the mast's back"""
    mx, sz = MAST[0], SAIL[4]
    c, s = math.cos(SAIL_YAW), math.sin(SAIL_YAW)
    return (mx + (x - mx) * c, h, sz + dz - (x - mx) * s)


def build_ship(root):
    """`ship` (pivot at the deck centre line, action shipRock) = hull x -0.44..-0.06 + deck + rail; children `mast`,
    `sail`, `stern`, `cargo`"""
    out = {}
    mb = MB()
    xs = [STERN_X + (SHIP_X[1] - STERN_X) * (0.5 - 0.5 * math.cos(math.pi * i / 34)) for i in range(35)]
    hull_part(mb, xs, cap_lo=0, cap_hi=len(xs) - 1)
    ship = make_obj("ship", mb, root, origin=SHIP_O, smooth_angle=50)
    out["ship"] = ship
    # ---- mast + yard (no raster: the hull's wood texel; two drawn lines on the sail show it on the sheet)
    mb = MB(); mb.nr = True
    mx, mz = MAST
    lathe(mb, [(0.0, DECK - 0.004), (0.0095, DECK - 0.004), (0.0088, 0.40), (0.0072, MAST_TOP - 0.012),
               (0.0, MAST_TOP - 0.008)], "wood", C=(mx, 0, mz), seg=10)
    sphere(mb, (mx, MAST_TOP - 0.0085, mz), 0.0085, "wood", seg=10, rings=6)
    x0, x1, h0, h1, sz = SAIL
    tube(mb, [sail_pt(x0 - 0.010, h1 + 0.007, 0.0005), sail_pt((x0 + x1) / 2, h1 + 0.010, 0.0005),
              sail_pt(x1 + 0.010, h1 + 0.007, 0.0005)], [0.0045, 0.0060, 0.0045], "wood", seg=8)
    box(mb, mx - 0.015, mx + 0.015, DECK, DECK + 0.010, mz - 0.015, mz + 0.015, "wood", skip=("bottom",))
    out["mast"] = make_obj("mast", mb, ship, origin=(mx, DECK, mz), smooth_angle=50)
    # ---- sail: square, flat with a little belly aft, two-sided, red stripe across the middle
    mb = MB()
    us = list(np.linspace(0, 1, 15))
    hs = list(np.linspace(h0, STRIPE[0], 5)) + list(np.linspace(STRIPE[0], STRIPE[1], 3))[1:] + \
        list(np.linspace(STRIPE[1], h1, 5))[1:]
    for side, dz in ((1, 0.0), (-1, -0.0016)):
        ids = [[mb.v(*sail_pt(x0 + (x1 - x0) * u, h, dz - 0.003 * math.sin(math.pi * u) * math.sin(math.pi * (h - h0) / (h1 - h0))))
                for h in hs] for u in us]
        for i in range(len(us) - 1):
            for j in range(len(hs) - 1):
                hm = (hs[j] + hs[j + 1]) / 2
                reg = "stripe" if STRIPE[0] <= hm <= STRIPE[1] else "sail"
                mb.fo([ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]], reg, (0, 0, side), True)
    out["sail"] = make_obj("sail", mb, ship, origin=((x0 + x1) / 2, h1, sz), smooth_angle=60)
    # ---- stern: hull x -0.56..-0.44 (closed at the transom), the swan-neck post, two steering oars
    mb = MB()
    xs = list(np.linspace(SHIP_X[0], STERN_X, 9))
    hull_part(mb, xs, cap_lo=0)
    sx0 = SHIP_X[0]
    post = [(sx0 + 0.008, 0.06), (sx0 - 0.004, 0.14), (sx0 - 0.016, 0.205), (sx0 - 0.020, 0.255), (sx0 - 0.010, 0.293),
            (sx0 + 0.010, 0.312), (sx0 + 0.026, 0.305), (sx0 + 0.030, 0.288), (sx0 + 0.022, 0.278)]
    tube(mb, [(x, h, SHIP_ZC) for x, h in post], [0.0135, 0.0130, 0.0120, 0.0110, 0.0100, 0.0092, 0.0085, 0.0080, 0.0070],
         "hull", seg=10, smooth=True, ref=(0, 0, 1))
    sphere(mb, (sx0 + 0.020, 0.280, SHIP_ZC), 0.0105, "hull", seg=10, rings=6, sx=1.25)       # the swan's head
    for side in (1, -1):
        top = Vector((-0.535, 0.205, SHIP_ZC + side * 0.064))          # the tillers: either side of the helm
        thole = Vector((-0.540, hull_g(-0.540) + 0.004, SHIP_ZC + side * (hull_hb(-0.540) * hull_sec(1.0) + 0.006)))
        d = (thole - top).normalized()
        foot = thole + d * 0.135
        tube(mb, [tuple(top), tuple(thole), tuple(foot)], [0.0055, 0.0058, 0.0050], "hull", seg=8)
        sd = d.cross(Vector((0, 0, 1))).normalized()
        L_, R_ = [], []
        for u in np.linspace(0, 1, 6):                                         # the blade, flat to the hull side
            c = foot + d * (0.075 * u - 0.005)
            w = 0.017 * (0.7 + 0.3 * math.sin(math.pi * min(1.0, u * 1.25)))
            L_.append((mb.v(*(c - sd * w + Vector((0, 0, 0.0028)))), mb.v(*(c - sd * w - Vector((0, 0, 0.0028))))))
            R_.append((mb.v(*(c + sd * w + Vector((0, 0, 0.0028)))), mb.v(*(c + sd * w - Vector((0, 0, 0.0028))))))
        for i in range(len(L_) - 1):
            for f, o in ((0, (0, 0, 1)), (1, (0, 0, -1))):
                mb.fo([L_[i][f], R_[i][f], R_[i + 1][f], L_[i + 1][f]], "hull", o)
            mb.fo([L_[i][0], L_[i + 1][0], L_[i + 1][1], L_[i][1]], "hull", tuple(-sd))
            mb.fo([R_[i][0], R_[i + 1][0], R_[i + 1][1], R_[i][1]], "hull", tuple(sd))
        mb.fo([L_[0][0], R_[0][0], R_[0][1], L_[0][1]], "hull", tuple(-d))
        mb.fo([L_[-1][0], R_[-1][0], R_[-1][1], L_[-1][1]], "hull", tuple(d))
    out["stern"] = make_obj("stern", mb, ship, origin=(STERN_X, DECK, SHIP_ZC), smooth_angle=50)
    # ---- cargo: sacks and jars right of the skipper's cargo mark (his walk from the helm stays clear)
    mb = MB()
    for i, (kind, x, z, r) in enumerate(CARGO):
        if kind == "sack":
            lumpy(mb, (x, DECK + r * 0.98, z), r, "sack", seg=12, rings=7, sh=1.0, amp=0.06, seed=40 + i,
                  flat_bottom=DECK + 0.0004)
            lathe(mb, [(0.0, DECK + r * 1.80), (r * 0.46, DECK + r * 1.82), (r * 0.30, DECK + r * 2.02),
                       (r * 0.46, DECK + r * 2.34), (0.0, DECK + r * 2.40)], "sack", C=(x, 0, z), seg=10)
        else:
            H = r * 3.4
            lathe(mb, [(0.0, DECK), (r * 0.55, DECK), (r * 0.95, DECK + H * 0.25), (r, DECK + H * 0.55),
                       (r * 0.62, DECK + H * 0.84), (r * 0.42, DECK + H * 0.9), (r * 0.52, DECK + H), (r * 0.36, DECK + H),
                       (0.0, DECK + H * 0.96)], "jar", C=(x, 0, z), seg=12)
    hmax = max(v[1] for v in mb.V)
    assert hmax <= 0.16 + 1e-6, hmax
    mb.remap((-0.22, DECK, -0.56), CARGO_AT, 1.9)                            # drawn 1.9x right of the sail
    out["cargo"] = make_obj("cargo", mb, ship, origin=(-0.22, DECK, -0.56), smooth_angle=55)
    return out


def ship_rock(ship):
    """shipRock: 6 s loop at 24 fps (frame 1 == frame 145): +-2 deg roll about the long axis at deck height, a
    little pitch"""
    ship.animation_data_create()
    ship.rotation_mode = 'XYZ'
    loc = ship.location.copy()
    for f in range(1, 146, 4):
        u = TAU * (f - 1) / 144
        ship.rotation_euler = (math.radians(2.0) * math.sin(u), math.radians(0.4) * math.sin(2 * u + 0.8), 0.0)
        ship.location = loc
        ship.keyframe_insert("rotation_euler", frame=f)
        ship.keyframe_insert("location", frame=f)
    ship.animation_data.action.name = "shipRock"
    ship.rotation_euler = (0, 0, 0)
    bpy.context.scene.frame_set(1)
    return ship.animation_data.action


# ============================================================================================ sea pieces
def build_sandbar(root):
    mb = MB(); mb.nr = True
    cx, cz, r = SANDBAR
    poly = blob_poly(cx, cz, r, 3.0, n=18, amp=0.18)
    ngon_top(mb, [tuple(p) for p in poly], 0.0024, "sandbar", hb=0.0002)
    return make_obj("sandbar", mb, root, origin=(cx, 0.0, cz), smooth_angle=30)


def build_planks(root):
    mb = MB(); mb.nr = True
    for i, (x, z, yaw) in enumerate(PLANKS):
        c, s = math.cos(yaw), math.sin(yaw)
        L, W = 0.050 - 0.006 * (i % 2), 0.012
        corners = [(x + c * a - s * b, z - s * a - c * b) for a, b in ((-L, -W), (L, -W), (L, W), (-L, W))]
        ngon_top(mb, corners, 0.0060 + 0.0006 * (i % 3), "plank", hb=0.0010)
    return make_obj("planks", mb, root, origin=(-0.27, 0.0, -0.31), smooth_angle=20)


CRETE_HILLS = [(-0.525, -1.405, 0.072, 0.070), (-0.420, -1.355, 0.085, 0.100), (-0.310, -1.410, 0.075, 0.075),
               (-0.215, -1.370, 0.060, 0.052)]          # x z radius height: low domes, longer along x (sx 1.3)


def build_crete(root):
    """`crete`: the far coast, four low hills along the back-left edge and a tiny lighthouse on a rock (no raster:
    the crete drawing's hills / tower / light texels)"""
    mb = MB(); mb.nr = True
    for i, (x, z, r, h) in enumerate(CRETE_HILLS):
        lumpy(mb, (x, 0.0, z), r, "hills", seg=18, rings=8, sh=h / r, sx=1.30, sz=0.95, amp=0.06, seed=20 + i,
              flat_bottom=0.0)
    lx, lz = LIGHTHOUSE
    lumpy(mb, (lx, 0.0, lz), 0.024, "hills", seg=10, rings=6, sh=0.6, amp=0.10, seed=31, flat_bottom=0.0)
    b = 0.012
    lathe(mb, [(0.0, b), (0.011, b), (0.0085, b + 0.060), (0.0, b + 0.060)], "tower", C=(lx, 0, lz), seg=10)
    lathe(mb, [(0.0, b + 0.060), (0.0095, b + 0.060), (0.0095, b + 0.074), (0.0, b + 0.074)], "light", C=(lx, 0, lz), seg=10)
    lathe(mb, [(0.0, b + 0.074), (0.0115, b + 0.074), (0.0, b + 0.088)], "tower", C=(lx, 0, lz), seg=10)
    x0, x1, z0, z1 = CRETE
    return make_obj("crete", mb, root, origin=((x0 + x1) / 2, 0.0, (z0 + z1) / 2), smooth_angle=60)


def tpl_crete():
    """template (not exported): the printed far coast = three hill humps and the lighthouse, front view"""
    mb = MB()
    pts = [(-0.20, 0.0), (0.20, 0.0), (0.20, 0.020)]
    for x in np.linspace(0.20, -0.20, 25)[1:-1]:
        u = (x + 0.20) / 0.40
        pts.append((float(x), 0.030 + 0.050 * math.sin(math.pi * u * 2.6 + 0.3) ** 2))
    pts.append((-0.20, 0.030))
    front_poly(mb, pts, 0.0, "hills")
    front_poly(mb, [(0.085, 0.030), (0.145, 0.030), (0.138, 0.118), (0.092, 0.118)], 0.001, "tower")
    front_poly(mb, [(0.080, 0.118), (0.150, 0.118), (0.150, 0.168), (0.080, 0.168)], 0.001, "light")
    front_poly(mb, [(0.074, 0.168), (0.156, 0.168), (0.115, 0.196)], 0.001, "tower")
    return make_obj("tpl_crete", mb, None, smooth_angle=30)


def tpl_ship():
    """template (not exported): the water band the ship sits in on the ship drawing = the sea swatch; the mast and
    the yard (thin: no raster in 3D, the hull's texel) are drawn here as part of the hull's region"""
    mb = MB()
    mx, mz = MAST
    front_poly(mb, [(mx - 0.0095, DECK), (mx + 0.0095, DECK), (mx + 0.0075, MAST_TOP - 0.012), (mx - 0.0075, MAST_TOP - 0.012)],
               mz + 0.0096, "hull")
    sx0, sx1, sh0, sh1, _ = SAIL
    ya, yb = sail_pt(sx0 - 0.012, sh1 + 0.002), sail_pt(sx1 + 0.012, sh1 + 0.002)
    front_poly(mb, [(ya[0], sh1 + 0.001), (yb[0], sh1 + 0.001), (yb[0], sh1 + 0.013), (ya[0], sh1 + 0.013)], -0.5150, "hull")
    x0, x1 = -0.60, -0.02
    pts = [(x0, -0.080), (x1, -0.080)]
    for x in np.linspace(x1, x0, 30):
        pts.append((float(x), 0.034 + 0.006 * math.sin(40 * x)))
    front_poly(mb, pts, -0.400, "sea")
    for xc in (-0.53, -0.36, -0.14):                                        # a few wave curls (drawn)
        arc = [(xc + 0.022 * math.cos(a), -0.040 + 0.010 * math.sin(a), -0.399) for a in np.linspace(math.pi, 0, 7)]
        deco_poly("ship", arc, closed=False)
    return make_obj("tpl_ship", mb, None, smooth_angle=30)


# ============================================================================================ the beach
STICKS_AT = (FIRE[0] + 0.150, 0.0, FIRE[1] + 0.005)     # the sticks' place in the fire drawing
ROCK_AT = (FIRE[0] - 0.135, 0.0, FIRE[1])              # the one drawn rock (every rock wears it)


def build_fire(root):
    """`fire`: a ring of stones (rock) and three leaning logs (sticks); flames are FX (beach_fire)"""
    mb = MB()
    fx, fz = FIRE
    for k in range(10):
        a = TAU * k / 10 + 0.15
        lumpy(mb, (fx + FIRE_R * math.cos(a), 0.0055, fz + FIRE_R * math.sin(a) * 0.92), 0.0115, "rock", seg=8, rings=5,
              sh=0.72, amp=0.18, seed=5 + k, flat_bottom=0.0)
    mb.nr = True                                                          # logs: the sticks' texel
    for k in range(3):
        a = TAU * k / 3 + 0.5
        tube(mb, [(fx + 0.030 * math.cos(a), 0.004, fz + 0.026 * math.sin(a)), (fx - 0.004 * math.cos(a), 0.024, fz - 0.004 * math.sin(a))],
             0.0068, "log", seg=7)
    mb.nr = False
    return make_obj("fire", mb, root, origin=(fx, 0.0, fz), smooth_angle=50)


def build_sticks(root):
    """`sticks`: a small pile of sticks on the front beach (Paul gathers a bundle from it in S10)"""
    mb = MB()
    sx, sz = STICKS
    spec = [(0.0, 0.0, 0.2, 0.0050), (0.006, -0.008, 1.2, 0.0130), (-0.008, 0.006, 2.3, 0.0120), (0.004, 0.010, 0.8, 0.0195),
            (-0.004, -0.004, 1.8, 0.0205), (0.002, 0.002, 2.8, 0.0255)]
    for i, (dx, dz, yaw, h) in enumerate(spec):
        L = 0.034 - 0.003 * (i % 3)
        c, s = math.cos(yaw), math.sin(yaw)
        tube(mb, [(sx + dx - c * L, h, sz + dz - s * L), (sx + dx + c * L, h + 0.002 * (i % 2), sz + dz + s * L)],
             [0.0046, 0.0040], "sticks", seg=6)
    mb.remap((sx, 0.0, sz), STICKS_AT, 2.0)                                # drawn 2x beside the fire
    return make_obj("sticks", mb, root, origin=(sx, 0.0, sz), smooth_angle=50)


def build_rocks(root):
    mb = MB()
    for i, (x, z, r) in enumerate(ROCKS):
        i0 = len(mb.V)
        lumpy(mb, (x, r * 0.42, z), r, "rock", seg=12, rings=7, sh=0.70, sx=1.15, sz=0.90, amp=0.10, seed=1.5,
              flat_bottom=0.0)
        mb.remap((x, 0.0, z), ROCK_AT, 0.039 / r, i0)
    return make_obj("rocks", mb, root, origin=(ROCKS[0][0], 0.0, ROCKS[0][1]), smooth_angle=50)


def tpl_fire():
    """template (not exported): the sand dune behind the fire drawing = the sand swatch"""
    mb = MB()
    fx, fz = FIRE
    x0, x1 = fx - 0.195, fx + 0.240
    pts = [(x0, -0.065), (x1, -0.065)]
    for x in np.linspace(x1, x0, 24):
        u = (x - x0) / (x1 - x0)
        pts.append((float(x), 0.080 + 0.018 * math.sin(math.pi * u * 1.6 + 0.4)))
    front_poly(mb, pts, fz - 0.090, "sand")
    return make_obj("tpl_fire", mb, None, smooth_angle=30)


# ============================================================================================ Publius's house


def build_villa(root):
    """`villa`: white house (walls), red-orange tiled hip roof, sky-blue door and shutters, the paved porch at ground
    level and a sloping awning over its back strip (no posts: the bed is seen whole)"""
    mb = MB()
    x0, x1, z0, z1, wh, rh = VILLA
    block(mb, x0, x1, 0.0, wh, z0, z1, "wall", cell=0.03, skip=("bottom", "top"))
    ov = 0.016; eave = wh - 0.004
    X0, X1, Z0, Z1 = x0 - ov, x1 + ov, z0 - ov, z1 + ov
    zm = (z0 + z1) / 2; rx0, rx1 = x0 + 0.075, x1 - 0.075
    n = 6
    for j in range(n):                                     # front slope in strips (tile rows)
        a, b = j / n, (j + 1) / n
        pa = [(X0 + (rx0 - X0) * a, eave + (rh - eave) * a, Z1 + (zm - Z1) * a), (X1 + (rx1 - X1) * a, eave + (rh - eave) * a, Z1 + (zm - Z1) * a)]
        pb = [(X0 + (rx0 - X0) * b, eave + (rh - eave) * b, Z1 + (zm - Z1) * b), (X1 + (rx1 - X1) * b, eave + (rh - eave) * b, Z1 + (zm - Z1) * b)]
        quad(mb, [pa[0], pa[1], pb[1], pb[0]], "roof", (0, 1, 1))
    quad(mb, [(X1, eave, Z0), (X0, eave, Z0), (rx0, rh, zm), (rx1, rh, zm)], "roof", (0, 1, -1))
    quad(mb, [(X0, eave, Z0), (X0, eave, Z1), (rx0, rh, zm)], "roof", (-1, 1, 0))
    quad(mb, [(X1, eave, Z1), (X1, eave, Z0), (rx1, rh, zm)], "roof", (1, 1, 0))
    fz = 0.008                                                              # fascia band round the eaves
    for (pa, pb, o) in (((X0, Z1), (X1, Z1), (0, 0, 1)), ((X1, Z0), (X0, Z0), (0, 0, -1)), ((X0, Z0), (X0, Z1), (-1, 0, 0)),
                        ((X1, Z1), (X1, Z0), (1, 0, 0))):
        quad(mb, [(pa[0], eave - fz, pa[1]), (pb[0], eave - fz, pb[1]), (pb[0], eave, pb[1]), (pa[0], eave, pa[1])], "roof", o)
    quad(mb, [(X0, eave - fz, Z0), (X1, eave - fz, Z0), (X1, eave - fz, Z1), (X0, eave - fz, Z1)], "roof", (0, -1, 0))
    deco("villa", (X0 + 0.002, eave + 0.001, Z1 + 0.001), (rx0, rh + 0.0005, zm + 0.0006))
    deco("villa", (X1 - 0.002, eave + 0.001, Z1 + 0.001), (rx1, rh + 0.0005, zm + 0.0006))
    dx0, dx1, dt = DOOR
    front_poly(mb, arch_pts(dx0, dx1, dt), z1 + 0.0007, "door")
    for wx0, wx1 in WINDOWS:
        front_poly(mb, [(wx0, WIN_H[0]), (wx1, WIN_H[0]), (wx1, WIN_H[1]), (wx0, WIN_H[1])], z1 + 0.0007, "door")
        deco("villa", ((wx0 + wx1) / 2, WIN_H[0] + 0.002, z1 + 0.0012), ((wx0 + wx1) / 2, WIN_H[1] - 0.002, z1 + 0.0012))
    deco("villa", (dx1 - 0.012, 0.060, z1 + 0.0012), (dx1 - 0.006, 0.060, z1 + 0.0012))          # latch
    # porch: pavers at ground level (h 0.003)
    px0, px1, pz0, pz1 = PORCH
    nx, nz_ = 11, 5
    ids = [[mb.v(px0 + (px1 - px0) * i / nx, 0.003, pz0 + (pz1 - pz0) * j / nz_) for j in range(nz_ + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz_):
            mb.fo([ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]], "porch", (0, 1, 0))
    for i in range(nx):                                                    # the pavers' front edge
        xa, xb = px0 + (px1 - px0) * i / nx, px0 + (px1 - px0) * (i + 1) / nx
        quad(mb, [(xa, 0.0, pz1), (xb, 0.0, pz1), (xb, 0.003, pz1), (xa, 0.003, pz1)], "porch", (0, 0, 1))
    for xx in np.linspace(px0, px1, 6)[1:-1]:
        deco("villa", (float(xx), 0.0036, pz0 + 0.002), (float(xx), 0.0036, pz1 - 0.002))
    # awning: a thin sloping slab from the wall over the back strip of the porch
    ax0, ax1, azw, azf, ahw, ahf = AWNING
    t = 0.006
    top = [(ax0, ahw, azw), (ax1, ahw, azw), (ax1, ahf, azf), (ax0, ahf, azf)]
    bot = [(x, h - t, z) for x, h, z in top]
    quad(mb, top, "roof", (0, 1, 0.3))
    quad(mb, bot, "roof", (0, -1, 0))
    quad(mb, [bot[3], bot[2], top[2], top[3]], "roof", (0, 0, 1))
    quad(mb, [bot[0], bot[3], top[3], top[0]], "roof", (-1, 0, 0))
    quad(mb, [bot[2], bot[1], top[1], top[2]], "roof", (1, 0, 0))
    return make_obj("villa", mb, root, origin=((x0 + x1) / 2, 0.0, z1), smooth_angle=30)


def olive_tree(mb, x, z, H, seed):
    tube(mb, [(x, 0.0, z), (x + 0.006, H * 0.35, z), (x - 0.004, H * 0.55, z + 0.004)], [0.011, 0.009, 0.007], "trunk", seg=7)
    for j, (dx, dh, dz, r) in enumerate(((0.0, 0.70, 0.0, 0.040), (0.030, 0.58, 0.008, 0.030), (-0.028, 0.60, -0.006, 0.030),
                                          (0.006, 0.84, -0.004, 0.026))):
        lumpy(mb, (x + dx, H * dh, z + dz), r * H / 0.14, "olive", seg=10, rings=6, sh=0.75, amp=0.16, seed=seed + j)


def build_olives(root):
    """`olives`: two olive trees beside the house, not drawn (small): crown = the lawn's texel, trunk = the bed's wood"""
    mb = MB(); mb.nr = True
    for x, z in OLIVES:
        olive_tree(mb, x, z, OLIVE_H, 7)
    return make_obj("olives", mb, root, origin=(OLIVES[0][0], 0.0, OLIVES[0][1]), smooth_angle=60)


def build_bed(root):
    """`bed`: a low wooden bed on the porch (head end -x, headboard), cream mattress top 0.05 with a pillow, a
    pink-grey blanket hanging over the front edge (nothing on the mattress where the elder lies)"""
    mb = MB()
    x0, x1, z0, z1 = BED
    box(mb, x0 + 0.020, x1 - 0.016, 0.0, 0.033, z0, z1, "frame", skip=("bottom",))
    box(mb, x0, x0 + 0.026, 0.0, 0.110, z0 - 0.002, z1 + 0.002, "frame", skip=("bottom",))
    box(mb, x1 - 0.022, x1, 0.0, 0.068, z0 - 0.002, z1 + 0.002, "frame", skip=("bottom",))
    box(mb, x0 + 0.026, x1 - 0.022, 0.033, BED_Y, z0 + 0.004, z1 - 0.004, "mattress", skip=("bottom",))
    lumpy(mb, (x0 + 0.050, BED_Y + 0.004, (z0 + z1) / 2), 0.024, "mattress", seg=10, rings=6, sh=0.40, sx=1.0, sz=1.30,
          amp=0.05, seed=9.0)
    bx0, bx1 = x0 + 0.090, x1 - 0.020
    zf = z1 + 0.0010
    nseg = 8
    top_b = [mb.v(bx0 + (bx1 - bx0) * i / nseg, BED_Y + 0.0008, z1 - 0.020) for i in range(nseg + 1)]
    edge = [mb.v(bx0 + (bx1 - bx0) * i / nseg, BED_Y + 0.0012, zf + 0.0012) for i in range(nseg + 1)]
    hem = [mb.v(bx0 + (bx1 - bx0) * i / nseg, 0.005 + 0.003 * math.sin(i * 1.7), zf + 0.0020) for i in range(nseg + 1)]
    for i in range(nseg):
        mb.fo([top_b[i], top_b[i + 1], edge[i + 1], edge[i]], "blanket", (0, 1, 0.2))
        mb.fo([edge[i], edge[i + 1], hem[i + 1], hem[i]], "blanket", (0, 0, 1))
    return make_obj("bed", mb, root, origin=((x0 + x1) / 2, 0.0, (z0 + z1) / 2), smooth_angle=40)


def tpl_villa():
    """template (not exported): the lawn in front of the porch on the villa drawing = the grass swatch"""
    mb = MB()
    pts = [(PORCH[0], -0.085), (PORCH[1], -0.085), (PORCH[1], 0.0), (PORCH[0], 0.0)]
    front_poly(mb, pts, PORCH[3] + 0.010, "grass")
    for x in (0.20, 0.27, 0.50, 0.56):                                     # grass tufts (drawn)
        deco("villa", (x, -0.040, PORCH[3] + 0.011), (x + 0.004, -0.028, PORCH[3] + 0.011))
        deco("villa", (x + 0.007, -0.040, PORCH[3] + 0.011), (x + 0.008, -0.026, PORCH[3] + 0.011))
    return make_obj("tpl_villa", mb, None, smooth_angle=30)


# ============================================================================================ ground
def _clip_poly(pts):
    x0, x1, z0, z1 = PAGE_RECT
    out = []
    for x, z in pts:
        p = (min(x1, max(x0, float(x))), min(z1, max(z0, float(z))))
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    return out


def sea_poly():
    wl = _clip_poly(catmull(WATERLINE, 0.010))
    return np.array(wl + [(PAGE_RECT[0], PAGE_RECT[2])])


def grass_poly():
    gl = _clip_poly(catmull(GRASS, 0.010))
    return np.array(gl + [(PAGE_RECT[1], PAGE_RECT[2])])


def _circle(c, r, n=20):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def _rect(x0, x1, z0, z1):
    return np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)])


FEATURES = [_rect(SHIP_X[0] - 0.04, SHIP_X[1] + 0.02, SHIP_ZC - 0.11, SHIP_ZC + 0.12),
            _rect(VILLA[0] - 0.02, VILLA[1] + 0.02, VILLA[2] - 0.02, VILLA[3]), _rect(*PORCH), _rect(*BED),
            _rect(CRETE[0], CRETE[1] + 0.03, CRETE[2], CRETE[3] + 0.03), _rect(-0.53, -0.03, -0.40, -0.22),
            _circle(FIRE, 0.065), _circle(STICKS, 0.045), _circle(SANDBAR[:2], 0.085)] + \
           [_circle((x, z), r + 0.012) for x, z, r in ROCKS] + [_circle(o, 0.055) for o in OLIVES]


def build_ground(root):
    """`ground`: ONE mesh over the whole page rectangle (no holes), zones sea / sand / grass (separate vertices at the
    zone borders); gentle relief (sea ripples <= 0.0025, dunes <= 0.005, the hill <= 0.010) fading to flat within
    0.06..0.16 of every mark, walk and footprint"""
    sp, gp = sea_poly(), grass_poly()
    x0, x1, z0, z1 = PAGE_RECT
    outlines = [_resample(np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)]), 0.02), _resample(sp, 0.010),
                _resample(gp, 0.010)]
    verts, edges = [], []
    for ol in outlines:
        b = len(verts)
        verts += [Vector((float(x), float(z))) for x, z in ol]
        edges += [(b + i, b + (i + 1) % len(ol)) for i in range(len(ol))]
    allo = np.concatenate(outlines)
    for j, z in enumerate(np.arange(z0 + 0.01, z1 - 0.004, 0.02)):
        for x in np.arange(x0 + 0.01 + (j % 2) * 0.01, x1 - 0.004, 0.02):
            p = np.array([x, z])
            if np.min(np.hypot(*(allo - p).T)) > 0.007:
                verts.append(Vector((float(p[0]), float(p[1]))))
    vs, es, fs, ov, oe, of = delaunay_2d_cdt(verts, edges, [], 0, 1e-7, True)
    V = np.array([(v.x, v.y) for v in vs])
    feat = [np.asarray(p) for p in FEATURES]

    def region(c):
        if in_poly(c, sp):
            return "sea"
        if in_poly(c, gp):
            return "grass"
        return "sand"

    def fade(x, z):
        d = clear_dist(x, z)
        P = np.array([[x, z]])
        for p in feat:
            d = min(d, float(_edge_dist(P, p)[0]) if not in_poly((x, z), p) else 0.0)
        w = min(1.0, max(0.0, (d - 0.06) / 0.10))
        return w * w * (3 - 2 * w)

    def relief(reg, x, z):
        if reg == "sea":
            n = 0.5 + 0.5 * math.sin(38 * x + 9 * z) * math.sin(13 * z - 4 * x + 1.1)
            return 0.0025 * n
        if reg == "sand":
            n = 0.5 + 0.30 * math.sin(9.0 * x + 1.3) * math.sin(7.0 * z + 0.4) + 0.20 * math.sin(17 * x - 11 * z + 2.0)
            return 0.005 * min(1.0, max(0.0, n))
        rise = smooth01(-0.60, -1.30, z) * smooth01(0.20, 0.40, x)
        return 0.010 * rise * (0.75 + 0.25 * math.sin(11 * x + 7 * z))
    base = {"sea": 0.0004, "sand": 0.0008, "grass": 0.0010}
    mb = MB()
    idx = {k: {} for k in base}
    hcache = {}
    for f in fs:
        if len(f) != 3:
            continue
        c = tuple(V[list(f)].mean(0))
        reg = region(c)
        q = []
        for i in f:
            if i not in idx[reg]:
                x, z = V[i]
                key = (reg, i)
                if key not in hcache:
                    hcache[key] = relief(reg, x, z) * fade(x, z)
                idx[reg][i] = mb.v(x, base[reg] + hcache[key], z)
            q.append(idx[reg][i])
        mb.fo(q, reg, UP, True)
    return make_obj("ground", mb, root, smooth_angle=35)


# ============================================================================================ drawings / UV
def _chars_proposal():
    """the lead's boxes for the cast (sheet art units): bottom row y 0..0.35 across, Publius's box (CONTRACT §2)"""
    return {"julius": {"sheetX": -0.34, "sheetY": 0.015, "height": 0.353, "box": [-0.485, 0.0, -0.17, 0.35]},
            "paul": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.306, "box": [-0.17, 0.0, 0.17, 0.35]},
            "skipper": {"sheetX": 0.34, "sheetY": 0.015, "height": 0.30, "box": [0.17, 0.0, 0.485, 0.35]},
            "publius": {"sheetX": 0.28, "sheetY": 0.40, "height": 0.315, "box": [0.15, 0.38, 0.41, 0.75]}}


CHAR_PROPOSAL = _chars_proposal()
CHARS_FROM_FILE = _chars_file()
DRAWINGS = {
    "ship":  dict(P_OBL(0.0, 0.45), scale=1.25, cx=-0.200, y0=0.676, decorOnly=["sail", "stripe", "sea"],
                  members=["ship", "stern", "sail", "cargo"]),
    "villa": dict(P_OBL(0.0, 0.30), scale=1.27, cx=0.309, y0=0.795, decorOnly=["roof", "porch", "grass"],
                  members=["villa"]),
    "fire":  dict(P_OBL(0.0, 0.50), scale=1.20, cx=-0.300, y0=0.378, decorOnly=["sand", "sticks"],
                  members=["fire", "sticks", "rocks"]),
    "bed":   dict(P_OBL(0.0, 0.80), scale=1.30, cx=0.012, y0=0.378, decorOnly=[], members=["bed"]),
    "crete": dict(P_FRONT(), scale=1.50, cx=-0.165, y0=0.531, decorOnly=["hills"], members=[]),
}
TEMPLATES = {"ship": [], "fire": [], "villa": [], "crete": []}
# named texels: no-raster bits take one clean texel of a printed region
CONSTS = {"mast": {"wood": ("ship", "hull")},
          "sandbar": {"sandbar": ("fire", "sand")},
          "planks": {"plank": ("ship", "deck")},
          "crete": {"hills": ("crete", "hills"), "tower": ("crete", "tower"), "light": ("crete", "light")},
          "olives": {"trunk": ("bed", "frame"), "olive": ("villa", "grass")},
          "fire": {"log": ("fire", "sticks")}}
ZONES = {"ground": {"sea": ("ship", "sea"), "sand": ("fire", "sand"), "grass": ("villa", "grass")}}
RS = [1]
ORDER = ["ground", "ship", "mast", "sail", "stern", "cargo", "sandbar", "planks", "crete", "rocks", "fire", "sticks",
         "villa", "bed", "olives"]
MESH_OF = {}
HIDDEN = ["planks"]
ANIMS = {"shipRock": {"node": "ship", "length": 6.0, "fps": 24, "loop": True,
                      "motion": "+-2 deg roll about the hull's long axis at deck height (0.10), +-0.4 deg pitch; "
                                "children mast / sail / stern / cargo ride along"}}


def zone_boxes():
    sp, gp = sea_poly(), grass_poly()
    bb = lambda p: (float(p[:, 0].min()), float(p[:, 0].max()), float(p[:, 1].min()), float(p[:, 1].max()))
    return {"sea": bb(sp), "grass": bb(gp), "sand": PAGE_RECT}


def zone_uvs(objs, rects):
    """ground zones: per-vertex UV = affine map of the zone's page box into its swatch rectangle"""
    boxes = zone_boxes()
    used = {}
    for name, zmap in ZONES.items():
        ob = objs[name]; me = ob.data
        P = P_OF[name]; regs = REG_OF[name]
        lay = me.uv_layers["UVMap"].data
        for p in me.polygons:
            reg = regs[p.index]
            u0, v0, u1, v1 = rects[zmap[reg]]
            bx0, bx1, bz0, bz1 = boxes[reg]
            for li, vi in zip(p.loop_indices, p.vertices):
                x, hgt, z = P[vi]
                s = min(1.0, max(0.0, (x - bx0) / (bx1 - bx0))); t = min(1.0, max(0.0, (bz1 - z) / (bz1 - bz0)))
                lay[li].uv = (u0 + s * (u1 - u0), v0 + t * (v1 - v0))
            used.setdefault("%s/%s" % (name, reg), zmap[reg])
    return used, boxes


def deck_margins():
    """plan distance of every deck mark to the inside of the bulwark (the floor's edge) and to the stern break"""
    out = {}
    for k in DECK_MARKS:
        x, z = MARKS[k][:2]
        out[k] = round(deck_inner(x) - abs(z - SHIP_ZC), 4)
    return out


# ============================================================================================ build
def downscale_to(src, dst, factor=2):
    im = bpy.data.images.load(src); w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    h2, w2 = h // factor, w // factor
    small = px[:h2 * factor, :w2 * factor].reshape(h2, factor, w2, factor, 4).mean(axis=(1, 3))
    img = bpy.data.images.new(os.path.basename(dst), w2, h2, alpha=True)
    img.pixels.foreach_set(small.ravel())
    img.filepath_raw = dst; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)


def mode_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    root = link(bpy.data.objects.new("malta", None))
    objs = {}
    objs["ground"] = build_ground(root)
    objs.update(build_ship(root))
    objs["sandbar"] = build_sandbar(root)
    objs["planks"] = build_planks(root)
    objs["crete"] = build_crete(root)
    objs["rocks"] = build_rocks(root)
    objs["fire"] = build_fire(root)
    objs["sticks"] = build_sticks(root)
    objs["villa"] = build_villa(root)
    objs["bed"] = build_bed(root)
    objs["olives"] = build_olives(root)
    beach = empty("beach", (BEACH[0], 0.0, BEACH[1]), root)
    tmp = {"tpl_ship": tpl_ship(), "tpl_fire": tpl_fire(), "tpl_villa": tpl_villa(), "tpl_crete": tpl_crete()}
    bpy.context.view_layer.update()
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("MALTA_TRIS", total, json.dumps(tris))
    lay = check_layout()
    hard, phard, pmarg = check_clearance(objs)
    print("LAYOUT", "OK" if not lay else lay)
    print("BBOXES", json.dumps({g: [round(float(v), 3) for v in d["bboxSheet"]] for g, d in DRAWINGS.items()}))
    print("CLEARANCE", "OK" if not hard else json.dumps(hard))
    print("CLEARANCE_MIN", json.dumps(MARGINS))
    print("CLEARANCE_PROPOSED", "OK" if not phard else json.dumps(phard))
    print("DECK_MARGIN", json.dumps(deck_margins()))
    if total > MAX_TRIS:
        print("OVER_BUDGET", total)
    STATE.update(objs=objs, root=root, hard=hard, phard=phard, tris=tris, total=total)
    if MODE == "check":
        return
    RS[0] = 2
    idb2, regname, crease2 = raster_drawings(src)
    RS[0] = 1
    idb = idb2[1::2, 1::2]
    crease = crease2.reshape(PAGE[1], 2, PAGE[0], 2).any(axis=(1, 3))
    fixed, missing, tex, hidden = fix_faces(objs, idb, regname, crease)
    rects, pxbox = clean_rects(idb, regname, crease, sorted({k for z in ZONES.values() for k in z.values()}))
    print("ZONE_RECTS", json.dumps({"%s:%s" % k: [round(c, 4) for c in v] for k, v in rects.items()}),
          json.dumps({"%s:%s" % k: v for k, v in pxbox.items()}))
    used, zboxes = zone_uvs(objs, rects)
    cells = region_cells(idb, regname, crease)
    const = write_set_id(idb2, regname, crease2, tex, rects, used)
    print("FIXED_FACES", json.dumps(fixed), "HIDDEN_IN_DRAWING", json.dumps(hidden), "MISSING", missing)
    for o in tmp.values():
        bpy.data.objects.remove(o, do_unlink=True)
    act = ship_rock(objs["ship"])
    sc.frame_start, sc.frame_end = 1, 6 * FPS + 1
    sc.frame_set(1)
    tex_img, demo = compose_sheets(idb, regname, crease, pxbox)
    for nm in ("malta_drawings_lineart.png", "malta_drawings_demo.png"):
        downscale_to(os.path.join(WORK, nm), os.path.join(SETDIR, nm), 2)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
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
    write_design(objs, tris, total, hmax, const, hard, phard, tex, rects, used, zboxes, cells, pxbox)
    STATE.update(tex=tex_img, demo=demo, rects=rects)
    print("BUILD_OK", GLB, total, "MISSING" if missing else "")
    if missing:
        raise SystemExit("named texels missing: %s" % missing)


def write_design(objs, tris, total, hmax, const, hard, phard, tex, rects, used, zboxes, cells, pxbox):
    """read-modify-write ONLY the "set" key of the shared design.json (the Characters role owns the rest)"""
    pieces = []
    for name in ORDER:
        g = drawing_of(name)
        sp = DRAWINGS[g] if g else None
        fu = ({k: (round(sp[k], 5) if isinstance(sp[k], float) else sp[k]) for k in ("A", "B", "D", "scale", "sheetX",
                                                                                   "sheetY")} if sp else None)
        pieces.append({"id": name, "meshes": [name], "drawing": g, "frontUV": fu,
                       "namedTexels": {r: list(k) for r, k in CONSTS.get(name, {}).items()} or None,
                       "zones": {r: list(k) for r, k in ZONES.get(name, {}).items()} or None,
                       "regions": sorted(set(REG_OF[name])), "heightMax": hmax[name], "tris": tris[name],
                       "parent": "ship" if name in ("mast", "sail", "stern", "cargo") else "malta"})
    drawings = {g: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in dsp.items()} for g, dsp in DRAWINGS.items()}
    nodes = {n: [round(c, 4) for c in D(objs[n].matrix_world.translation)] for n in ORDER}
    nodes["beach"] = [BEACH[0], 0.0, BEACH[1]]
    nodes["malta"] = [0.0, 0.0, 0.0]
    rectd = {"%s.%s" % k: {"uv": [round(c, 5) for c in v], "px": list(pxbox[k])} for k, v in rects.items()}
    ground = {
        "rect": list(PAGE_RECT), "y": [0.0004, 0.0010],
        "relief": "sea ripples <= 0.0025, dunes <= 0.005, the hill <= 0.010 (rising to the back right); 0 within "
                  "0.06 of every mark, walk and footprint (full at 0.16)",
        "zones": {"sea": {"swatch": "ship.sea", "pageBox": [round(c, 4) for c in zboxes["sea"]],
                          "waterline": WATERLINE},
                  "sand": {"swatch": "fire.sand", "pageBox": list(zboxes["sand"])},
                  "grass": {"swatch": "villa.grass", "pageBox": [round(c, 4) for c in zboxes["grass"]],
                            "edge": GRASS}},
        "swatchRects": rectd,
        "mapping": "per vertex: (s, t) = ((x - box.x0) / (box.x1 - box.x0), (box.z1 - z) / (box.z1 - box.z0)); "
                   "uv = rect.uv0 + (s, t) * (rect.uv1 - rect.uv0): the child's colouring of the swatch, magnified, "
                   "fills the zone; every rect is >= 7 px from any printed line",
    }
    clear = {"hard": "OK" if not hard else hard,
             "proposed": {"marks": {k: list(v) for k, v in PROPOSED.items()}, "hard": "OK" if not phard else phard},
             "nearest": {"note": "[low zone (y+0.012..0.17), overhead (y+0.17..head top)] nearest plan distance "
                                 "(needs >= 0.05 / 0.035)", **MARGINS},
             "deckMargin": {"note": "plan distance of each deck mark to the inside of the bulwark (the deck's edge)",
                            **deck_margins()},
             "exempt": {k: sorted(v) for k, v in EXEMPT.items()},
             "marks": {k: list(v) for k, v in MARKS.items()}, "paths": [[l, ls] for l, ls in PATHS]}
    s = {
        "generatedBy": "pipeline/pl_malta.py", "doc": "docs/paul/SET.md", "contract": "docs/paul/CONTRACT.md §6",
        "root": "malta",
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": nodes,
        "footprints": {
            "page": list(PAGE_RECT),
            "ship": {"hullX": list(SHIP_X), "hullZ": [SHIP_ZC - SHIP_HB, SHIP_ZC + SHIP_HB], "deckTop": DECK,
                     "railTop": RAIL, "pivot": list(SHIP_O), "mast": list(MAST), "mastTop": MAST_TOP,
                     "sail": {"x": [SAIL[0], SAIL[1]], "h": [SAIL[2], SAIL[3]], "z": SAIL[4], "stripeH": list(STRIPE)},
                     "sternBreakX": STERN_X, "cargo": [list(c) for c in CARGO]},
            "sandbar": {"centre": list(SANDBAR[:2]), "size": [2 * SANDBAR[2], 1.6 * SANDBAR[2]], "top": 0.0024},
            "planks": [list(p) for p in PLANKS], "crete": list(CRETE), "lighthouse": list(LIGHTHOUSE),
            "rocks": [list(r) for r in ROCKS], "fire": {"centre": list(FIRE), "stoneRing": FIRE_R, "outer": 0.058},
            "sticks": {"centre": list(STICKS), "radius": 0.035}, "villa": list(VILLA), "porch": list(PORCH),
            "awning": list(AWNING), "door": list(DOOR),
            "bed": {"x": [BED[0], BED[1]], "z": [BED[2], BED[3]], "mattressTop": BED_Y, "headEnd": "-x",
                    "headboardTop": 0.110},
            "olives": [list(o) for o in OLIVES], "beach": list(BEACH)},
        "ground": ground,
        "animations": ANIMS,
        "hiddenAtStart": list(HIDDEN),
        "uvRule": {"linear": "a = A.P, b = B.P: u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227",
                   "drawingModel": "P = the vertex, or its place in the drawing for remapped pieces (the sticks beside "
                                   "the fire, every rock = the one rock left of the fire, both olives = the one tree "
                                   "right of the house)",
                   "edgeOn": "faces with |n . D| < 0.22, and faces whose centre lands on another region of their own "
                             "drawing, take one clean texel of their own region",
                   "namedTexels": "no-raster bits take one texel of a named (drawing, region); constUV in "
                                  "model/set_id_2x.json",
                   "zones": "ground zones: affine map of the page into one clean swatch rectangle (see ground)"},
        "drawings": drawings, "pieces": pieces, "constUV": const, "regionCellsMm": cells,
        "clearance": clear,
        "sheetLayout": {"characters": CHAR_PROPOSAL, "charactersFrom": "the lead's boxes (CONTRACT §2 + brief)",
                        "charactersMeasured": CHARS_FROM_FILE,
                        "drawings": {g: d["bboxSheet"] for g, d in DRAWINGS.items()}},
        "demoColours": COLOURS, "unpaintedHex": UNPAINTED, "tris": total, "budget": MAX_TRIS,
    }
    d = json.load(open(DESIGN_JSON)) if os.path.exists(DESIGN_JSON) else {"version": 1, "artHeightUnits": ART_H}
    d["set"] = s
    json.dump(d, open(DESIGN_JSON, "w"), indent=1, ensure_ascii=False)


# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "pRobe": "#B8432F", "pCloak": "#2F5F9E", "jArm": "#D9A93A", "jTunic": "#E8553D",
          "sTunic": "#4BA3E3", "sCap": "#F59A2F", "pbTunic": "#E6D3A8", "pbMantle": "#4DB37A", "eShirt": "#E6DCC8",
          "hairD": "#6B4226", "gRobe": "#F4F0FF", "gWing": "#FFFFFF", "swaddle": "#F5F0E2"}
PV_SPEC = {"paul": (0.306, "pRobe", "pCloak", "hairD"), "julius": (0.318, "jTunic", "jArm", "jTunic"),
           "skipper": (0.288, "sTunic", "sTunic", "sCap"), "publius": (0.315, "pbTunic", "pbMantle", "hairD"),
           "elder": (0.291, "eShirt", "eShirt", "eShirt"), "gabriel": (0.40, "gRobe", "gRobe", "hairD")}


def mode_preview():
    """small workbench renders with the demo texture: the phone view with stand-ins on the deck, and top-down"""
    if not STATE or "tex" not in STATE:
        raise SystemExit("preview needs a build in the same run: use `-- all`")
    sc = bpy.context.scene
    objs = STATE["objs"]
    crop = STATE["tex"][ART[1]:ART[1] + ART[3], ART[0]:ART[0] + ART[2]]     # the art rect = UV0 space
    img = save_png(crop, os.path.join(WORK, "malta_preview_texture.png")); img.pack()
    pmat = bpy.data.materials.new("pv_set")
    try:
        pmat.use_nodes = True
    except Exception:
        pass
    tn = pmat.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = img; tn.extension = 'EXTEND'
    pmat.node_tree.links.new(tn.outputs[0], pmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    pmat.node_tree.nodes.active = tn
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.show_cavity = False
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.80, 0.84, 0.90)
    cam = link(bpy.data.objects.new("pv_cam", bpy.data.cameras.new("pv_cam"))); sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = 0.005; cam.data.clip_end = 30
    sc.frame_set(1)

    def shoot(name, eye, tgt, vfov, res):
        e = B(*eye); g = B(*tgt)
        cam.location = e; cam.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler()
        cam.data.angle_y = math.radians(vfov)
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(SETDIR, name + ".png"); bpy.ops.render.render(write_still=True)

    def tw(a, b):
        return (b[0] - a[0], b[1] - a[1])
    M = {k: (v[0], v[1]) for k, v in MARKS.items()}
    mannequins({"paul": (M["P_DECK"][0], M["P_DECK"][1], DECK, (0, 1), ""),
                "julius": (M["J_DECK"][0], M["J_DECK"][1], DECK, tw(M["J_DECK"], M["P_DECK"]), ""),
                "skipper": (M["S_HELM"][0], M["S_HELM"][1], DECK, tw(M["S_HELM"], M["P_DECK"]), ""),
                "publius": (M["FIRE_PB"][0], M["FIRE_PB"][1], 0.0, tw(M["FIRE_PB"], FIRE), ""),
                "elder": (0.40, -0.68, BED_Y, (0, 1), "kneel")})
    for m in bpy.data.materials:                                           # workbench shows diffuse_color
        if m.name.startswith("pvm_") and m.node_tree:
            m.diffuse_color = tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)
    shoot("malta_preview_phone", (0.0, 1.30, 1.25), (0.0, 0.06, -0.48), 52, (720, 1100))
    for o in [o for o in bpy.data.objects if o.get("pv")]:
        bpy.data.objects.remove(o, do_unlink=True)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.633); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(SETDIR, "malta_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = ["malta", "ground", "ship", "mast", "sail", "stern", "cargo", "sandbar", "planks", "crete", "beach", "rocks",
        "fire", "sticks", "villa", "bed", "olives"]


def mode_verify():
    """the GLB as a viewer sees it: nodes, parents, triangles, UVs in 0..1, shipRock animates only `ship` and loops
    seamlessly, the hidden pieces are their own nodes under the ship"""
    gj = glb_json(GLB)
    nodes = gj["nodes"]
    names = [n.get("name") for n in nodes]
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i

    def under(i, anc):
        while i in parent:
            i = parent[i]
            if names[i] == anc:
                return True
        return False
    missing = [n for n in NEED if n not in names]
    anims, bad = {}, {}
    for a in gj.get("animations", []):
        tg = sorted({names[c["target"]["node"]] for c in a["channels"]})
        anims[a["name"]] = tg
        if tg != ["ship"]:
            bad[a["name"]] = tg
    riders = {n: (n in names and under(names.index(n), "ship")) for n in ("mast", "sail", "stern", "cargo")}
    under_root = all(under(names.index(n), "malta") for n in NEED[1:] if n in names)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    tris = 0; uv_bad = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
            if o.data.uv_layers:
                uv = np.zeros(len(o.data.loops) * 2); o.data.uv_layers[0].data.foreach_get("uv", uv)
                nb = int(((uv < -1e-5) | (uv > 1 + 1e-5)).sum()); uv_bad += nb
                if nb:
                    print("UV_OUTSIDE", o.name, nb)
            else:
                uv_bad += 1
    sc = bpy.context.scene
    ship = bpy.data.objects.get("ship")
    act = next((a for a in bpy.data.actions if a.name.startswith("shipRock")), None)
    seam = None
    if ship is not None and act is not None:
        ship.animation_data_create()
        for t in list(ship.animation_data.nla_tracks):
            ship.animation_data.nla_tracks.remove(t)
        ship.animation_data.action = act
        try:
            ship.animation_data.action_slot = act.slots[0]
        except (AttributeError, IndexError):
            pass
        f0, f1 = act.frame_range
        mats = []
        for f in (f0, f1, f0 + (f1 - f0) / 4):
            sc.frame_set(int(round(f))); bpy.context.view_layer.update()
            mats.append(ship.matrix_world.copy())
        err = max(abs(mats[0][i][j] - mats[1][i][j]) for i in range(4) for j in range(4))
        mid = max(abs(mats[0][i][j] - mats[2][i][j]) for i in range(4) for j in range(4))
        seam = {"frames": [f0, f1], "seamErr": round(err, 6), "midMove": round(mid, 4)}
    ok = (not missing and tris <= MAX_TRIS and uv_bad == 0 and list(anims) == ["shipRock"] and not bad
          and all(riders.values()) and under_root and seam and seam["seamErr"] < 1e-3 and seam["midMove"] > 1e-4)
    print("VERIFY", "PASS" if ok else "FAIL", json.dumps({"missing": missing, "tris": tris, "uvOutside": uv_bad,
                                                         "animations": anims, "badTargets": bad, "ridesShip": riders,
                                                         "allUnderRoot": under_root, "loop": seam}))
    if not ok:
        raise SystemExit("VERIFY FAIL")


if __name__ == "__main__":
    if MODE in ("build", "all", "preview", "check"):
        mode_build()
    if MODE in ("preview", "all"):
        mode_preview()
    if MODE in ("verify", "all"):
        mode_verify()
