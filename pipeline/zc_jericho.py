"""Blender (headless): Zacchaeus Climbs a Tree (story pack `zacchaeus`), the set -> assets/zacchaeus/model/jericho.glb

One tabletop page, one place: a street of Jericho (docs/zacchaeus/CONTRACT.md §6, DESIGN.md §2).
Back left = Zacchaeus's fine two-storey `house` (blue door, a courtyard wall) with the `feastTable` in its courtyard
(hidden until S09). Back middle = `backHouses` (two sand houses with terracotta roofs). Back right = the city `gate`
(an arched gate between two wall stubs) and two date `palms`. Middle right = the hero prop, the sycamore-fig `tree`:
a short thick trunk, a LOW FORK at h 0.14 (a foothold a 1.36 m man can reach), three limbs carrying the crown, and the
SITTING BRANCH that rises from the fork and runs out flat over the street (top 0.364 at the seat, 1.78 m: above Jesus's head, so Jesus looks up); the crown is OPEN above the branch so his head is never hidden (clumps behind, to the
sides and high above). Front left = the tax `booth` (a table under a striped awning on two side poles, a coin box, a
scroll) with the `coinStack` (shown at the start) and the `giftCoins` (hidden until S10, on the courtyard floor).
`street`: the paved street bending from the gate to the front left; `ground` the rest; `pots` three clay jars.
Contract: docs/zacchaeus/CONTRACT.md §6. Nodes, measured clearances, deviations: docs/zacchaeus/SET.md.

Built from pipeline/zc_jericho.py (The Tower of Babel), which was built from sa_damascus.py: the mesh builder, the
drawing / UV machinery, the face fixes, the clearance check, the sheet composition and the preview are that file's,
copied; the pieces, the layout, the marks, the drawings and the preview shots are new. The tree also writes climb
empties (`tree/fork`, `tree/branch`, `tree/climbPath0..3`) for the animator.

Coordinates. Design / glTF (x, h, z): art-width units, page = XZ plane at h = 0, +z toward the viewer, +x right,
z = 0 at the art rectangle's bottom edge. In Blender (Z up) a design point (x, h, z) is (X, Y, Z) = (x, -z, h);
export_yup turns that back into glTF (x, h, z). Scale: Jesus (0.36) is 1.75 m, so 1 unit = 4.9 m.

UV0 (every mesh, one material `zc_page` = the scanned art rectangle): each piece belongs to one *drawing* on the
colouring sheet, a linear view a = A.P, b = B.P (depth D.P) of its drawing model P, and
u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227.

Modes (run from the repo root, one Blender at a time):
  nice -n 10 blender -b --factory-startup --python-exit-code 1 --python pipeline/zc_jericho.py -- all
  (build | check | preview | verify | all). Work files go to $ZC_WORK/set (default /tmp/zacchaeus_work/set).
"""
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "all"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = os.path.join(ROOT, "assets/zacchaeus/model")
SETDIR = os.path.join(ROOT, "assets/zacchaeus/set")
GLB = os.path.join(MODEL, "jericho.glb")
BLEND = os.path.join(MODEL, "jericho.blend")
DESIGN_JSON = os.path.join(ROOT, "assets/zacchaeus/design.json")
ENV = "ZC_"
WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/zacchaeus_work"), "set")
PAGE_MATERIAL = "zc_page"
for d in (MODEL, WORK, SETDIR):
    os.makedirs(d, exist_ok=True)

ART_H = 1.227
PAGE = (1240, 1754)
ART = (120, 283, 1000, 1227)
MAX_TRIS = 60000
TAU = 2 * math.pi
UP = (0.0, 1.0, 0.0)
FLOOR = (-0.60, 0.60, -0.5875, 0.21)          # x0 x1 zBack zFront
sys.path.insert(0, HERE)                                                             # noqa: E402
import story_kit                                                                     # noqa: E402
story_kit.include(globals(), "stage")


# ============================================================================================ layout (CONTRACT §6)
TREE = (0.30, -0.12)                           # the trunk
TRUNK_R = 0.040
FORK = (0.288, 0.19, -0.110)                   # (x, h, z): the low fork at his shoulder height (he hops, scrabbles, pulls up)
BRANCH_Y = 0.365                               # the branch TOP at the seat = Zacchaeus's base y on the branch (1.78 m:
                                               # above Jesus's head, so Jesus looks up; seated, his head is ~0.53)
TREE_BRANCH = (0.205, 0.038)                   # where he sits (astride, facing along the branch to its tip)
BRANCH_PATH = [FORK, (0.272, 0.290, -0.072), (0.252, 0.344, -0.030), (0.236, 0.348, -0.004),
               (0.205, 0.352, 0.038), (0.168, 0.358, 0.082)]
BRANCH_R = (0.026, 0.023, 0.018, 0.016, 0.013, 0.010)
LIMBS = (("limbL", [FORK, (0.235, 0.36, -0.150), (0.170, 0.48, -0.170)], (0.026, 0.018, 0.010)),
         ("limbR", [FORK, (0.345, 0.37, -0.140), (0.420, 0.49, -0.140)], (0.026, 0.018, 0.010)),
         ("limbB", [FORK, (0.300, 0.42, -0.190), (0.300, 0.60, -0.210)], (0.024, 0.017, 0.010)))
CROWN = (((0.310, 0.565, -0.215), 0.095), ((0.170, 0.510, -0.175), 0.072), ((0.430, 0.510, -0.150), 0.072),
         ((0.300, 0.690, -0.120), 0.090), ((0.385, 0.635, -0.030), 0.060), ((0.195, 0.660, -0.060), 0.058),
         ((0.110, 0.455, -0.040), 0.050), ((0.470, 0.530, -0.170), 0.048))
HOLDS = [(0.302, 0.060, -0.082), (0.296, 0.120, -0.082), (0.290, 0.195, -0.080), (0.268, 0.290, -0.050)]
BOOTH = (-0.50, -0.34, 0.10, 0.16, 0.100)      # table x0 x1 z0 z1 top
AWNING = (-0.53, -0.31, 0.04, 0.20, 0.340)     # x0 x1 z0 z1 h
POLES = ((-0.53, 0.12), (-0.31, 0.12))
COINS = (-0.40, 0.13)
ZHOUSE = (-0.60, -0.22, -0.56, -0.40, 0.40)    # x0 x1 z0 z1 top (ground floor)
ZHOUSE_UP = (-0.56, -0.36, -0.56, -0.44, 0.58)
COURT_WALL = (-0.60, -0.585, -0.40, -0.22, 0.10)
FEAST = (-0.50, -0.38, -0.34, -0.29, 0.075)    # table x0 x1 z0 z1 top
GIFT = (-0.12, -0.13)                          # S10 coins on the courtyard floor
BACKH = ((-0.12, 0.10, -0.56, -0.45, 0.38), (0.12, 0.30, -0.56, -0.47, 0.32))
GATE = (0.40, 0.60, -0.585, -0.52, 0.46)       # x0 x1 z0 z1 top
GATE_ARCH = (0.455, 0.545, 0.33)               # opening x0 x1 top
PALMS = ((0.36, -0.46), (0.585, -0.44))
POTS = ((0.06, -0.33), (-0.15, -0.36), (0.55, 0.12))


# ============================================================================================ marks and paths
HEAD = {"jesus": 0.36, "zacchaeus": 0.285, "seller1": 0.33, "seller2": 0.35}
G = 0.0
# label: (x, z, floor y, actor)    every ground mark of docs/zacchaeus/storyboard/story.py (the branch seat is a contact
# mark, checked by the animator's probe, not by this clearance rule)
MARKS = {
    "BOOTH_Z": (-0.42, 0.03, G, "zacchaeus"), "BOOTH_B": (-0.26, 0.20, G, "seller1"),
    "BOOTH_F": (-0.16, 0.17, G, "seller2"),
    "CROWD_B": (0.10, 0.06, G, "seller1"), "CROWD_F": (0.17, 0.00, G, "seller2"),
    "HOP_Z0": (0.02, 0.13, G, "zacchaeus"), "HOP_Z1": (0.11, 0.13, G, "zacchaeus"),
    "TREE_FOOT": (0.30, -0.02, G, "zacchaeus"), "LAND": (0.205, 0.068, G, "zacchaeus"),
    "GATE": (0.50, -0.45, G, "jesus"), "ROAD_J": (0.44, -0.04, G, "jesus"), "UNDER_TREE": (0.33, 0.10, G, "jesus"),
    "HOUSE_J": (-0.30, -0.22, G, "jesus"), "HOUSE_Z": (-0.20, -0.18, G, "zacchaeus"),
    "HOUSE_B": (-0.08, -0.10, G, "seller1"), "HOUSE_F": (-0.03, -0.18, G, "seller2"),
    "END_J": (-0.06, 0.06, G, "jesus"), "END_Z": (0.05, 0.08, G, "zacchaeus"),
}
PATHS = [   # story.py straight moves between consecutive marks of one actor (legs inside the page)
    ("S02 baker", ["BOOTH_B", "CROWD_B"]),
    ("S02 farmer", ["BOOTH_F", "CROWD_F"]),
    ("S04 zacchaeus", ["BOOTH_Z", "HOP_Z0", "HOP_Z1", "TREE_FOOT"]),
    ("S06 jesus", ["GATE", "ROAD_J", "UNDER_TREE"]),
    ("S12 jesus", ["HOUSE_J", "END_J"]),
    ("S12 zacchaeus", ["HOUSE_Z", "END_Z"]),
]
EXEMPT = {"BOOTH_Z": {"booth"}, "TREE_FOOT": {"tree"}}   # contact marks: he stands at his table / at the trunk
PROPOSED = {}
TERRAIN = {"ground", "street"}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()]
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring (DESIGN.md §2)
COLOURS = {
    "wall": "#E6CFA0", "roof": "#C46A3E", "door": "#3E78B8", "gate": "#D2B27A", "arch": "#5A4232",
    "trunk": "#8A6A4A", "leaf": "#5E9A48", "fig": "#B5653A", "palmTrunk": "#9C7A52", "palmLeaf": "#6E9A48",
    "awning": "#E8843A", "stripe": "#F1E3C4", "table": "#A57A4E", "coin": "#D9A93A", "scroll": "#F1E3C4",
    "cloth": "#F5F1E6", "food": "#C98A4A", "jar": "#B5653A", "ground": "#E9D8AE", "street": "#D9C08E",
    "window": "#4A3A30", "sky": "#BFE0F5",
}
REGION_HEX = {}



# ============================================================================================ mesh builder
class MB:
    """vertices (design coords) + P (the vertex in its drawing's model), faces with region, smooth flag, a
    no-raster flag (bits that sample a named texel) (as He Is Risen!)"""

    def __init__(self):
        self.V, self.P, self.F, self.R, self.S, self.N = [], [], [], [], [], []
        self.W = {}
        self.nr = False

    def v(self, x, h, z, p=None):
        self.V.append((float(x), float(h), float(z)))
        self.P.append(tuple(float(c) for c in p) if p is not None else self.V[-1])
        return len(self.V) - 1

    def fo(self, idx, reg, out, smooth=False):
        idx = list(idx)
        if len(set(idx)) < 3:
            return
        P = [Vector(self.V[i]) for i in idx]
        n = Vector((0, 0, 0))
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            n.x += (a.y - b.y) * (a.z + b.z); n.y += (a.z - b.z) * (a.x + b.x); n.z += (a.x - b.x) * (a.y + b.y)
        if n.dot(Vector(out)) < 0:
            idx.reverse()
        self.F.append(idx); self.R.append(reg); self.S.append(smooth); self.N.append(self.nr)

    def remap(self, c, at, k=1.0, i0=0):
        """drawing model of vertices i0..: P = at + k * (V - c) (a prop moved / scaled into a still-life drawing)"""
        for i in range(i0, len(self.V)):
            x, h, z = self.V[i]
            self.P[i] = (at[0] + k * (x - c[0]), at[1] + k * (h - c[1]), at[2] + k * (z - c[2]))


REGION_MATS = {}
P_OF, NR_OF, REG_OF = {}, {}, {}
DECOR = {}                    # drawing -> [(p0, p1)] single drawn lines in drawing-model coords


def quad(mb, pts, reg, out, smooth=False):
    mb.fo([mb.v(*p) for p in pts], reg, out, smooth)


def qx(mb, x, z0, z1, h0, h1, reg, sgn):
    """quad in the plane x = const, facing +x (sgn 1) or -x"""
    quad(mb, [(x, h0, z0), (x, h0, z1), (x, h1, z1), (x, h1, z0)], reg, (sgn, 0, 0))


def qz(mb, z, x0, x1, h0, h1, reg, sgn):
    quad(mb, [(x0, h0, z), (x1, h0, z), (x1, h1, z), (x0, h1, z)], reg, (0, 0, sgn))


def qy(mb, h, x0, x1, z0, z1, reg, sgn):
    quad(mb, [(x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)], reg, (0, sgn, 0))


def nrbox(mb, *a, **k):
    old = mb.nr; mb.nr = True
    box(mb, *a, **k)
    mb.nr = old


def holed_x(mb, x, z0, z1, h0, h1, hole, reg, sgn):
    """the plane x = const over z0..z1, h0..h1 with a rectangular hole (hz0, hz1, hh0, hh1)"""
    hz0, hz1, hh0, hh1 = hole
    qx(mb, x, z0, z1, h0, hh0, reg, sgn)
    qx(mb, x, z0, z1, hh1, h1, reg, sgn)
    qx(mb, x, z0, hz0, hh0, hh1, reg, sgn)
    qx(mb, x, hz1, z1, hh0, hh1, reg, sgn)


def holed_z(mb, z, x0, x1, h0, h1, hole, reg, sgn):
    hx0, hx1, hh0, hh1 = hole
    if hh0 > h0:
        qz(mb, z, x0, x1, h0, hh0, reg, sgn)
    qz(mb, z, x0, x1, hh1, h1, reg, sgn)
    qz(mb, z, x0, hx0, hh0, hh1, reg, sgn)
    qz(mb, z, hx1, x1, hh0, hh1, reg, sgn)


def prism_x(mb, x0, x1, poly, reg, end_nr=(False, False), skip_edges=(), edge_mb=None, edge_set=(), edge_reg=None):
    """solid along x (x0..x1) with cross-section poly [(z, h)...]; the end faces at x0 / x1 get the no-raster flags
    end_nr (None = left out); side edge i (poly[i] -> poly[i + 1]) is left out when i in skip_edges, and goes to
    edge_mb (region edge_reg) when i in edge_set"""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2
    tris = tessellate_polygon([[Vector((z, h, 0)) for z, h in poly]])
    for k, (x, o) in enumerate(((x0, -1), (x1, 1))):
        if end_nr[k] is None:
            continue
        old = mb.nr; mb.nr = end_nr[k]
        ids = [mb.v(x, h, z) for z, h in poly]
        for t in tris:
            mb.fo([ids[i] for i in t], reg, (o, 0, 0))
        mb.nr = old
    for i in range(n):
        if i in skip_edges:
            continue
        m = edge_mb if (i in edge_set and edge_mb is not None) else mb
        r = edge_reg if (i in edge_set and edge_reg) else reg
        j = (i + 1) % n
        (za, ha), (zb, hb) = poly[i], poly[j]
        dz, dh = zb - za, hb - ha
        oz, oh = (dh, -dz) if area > 0 else (-dh, dz)
        m.fo([m.v(x0, ha, za), m.v(x1, ha, za), m.v(x1, hb, zb), m.v(x0, hb, zb)], r, (0, oh, oz))


def merlon_poly(zc, w, h0, top, n=8):
    """cross-section (z, h) of one rounded merlon: a block with a half-round top"""
    r = w / 2
    pts = [(zc - r, h0), (zc + r, h0)]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((zc + r * math.cos(a), top - r + r * math.sin(a)))
    return pts


def lamp_mesh(mb, x, h, z, reg="jar", toward=1):
    """a small clay oil lamp, nozzle toward +x (toward=1) or -x; returns the wick point"""
    lathe(mb, [(0.0, 0.0), (0.007, 0.0), (0.010, 0.004), (0.009, 0.008), (0.004, 0.009), (0.0, 0.009)], reg,
          C=(x, h, z), seg=10, sx=1.4)
    tube(mb, [(x + toward * 0.009, h + 0.005, z), (x + toward * 0.017, h + 0.007, z)], 0.003, reg, seg=6)
    return (x + toward * 0.017, h + 0.010, z)


def flat_slab(mb, outline, h0, h1, reg):
    """flat polygon (x, z) slab from h0 to h1"""
    ngon_top(mb, outline, h1, reg, hb=h0)





# ============================================================================================ the sycamore-fig (hero)
def build_tree(root):
    """`tree`: trunk (r 0.040, slight lean, root flare), the low fork at h 0.14, the sitting branch out over the street
    (flat at h ~0.29, seat at TREE_BRANCH), three limbs, an OPEN crown (clumps behind, beside and high above the seat:
    nothing within 0.07 of his seated head), figs as no-raster dots; empties for the climb"""
    mb = MB()
    tx, tz = TREE
    dec = DECOR.setdefault("tree", [])
    # trunk: a tapered lathe leaning a little back toward the fork
    lathe(mb, [(0.0, 0.0), (TRUNK_R + 0.010, 0.0), (TRUNK_R + 0.002, 0.016), (TRUNK_R, 0.05), (TRUNK_R - 0.004, 0.10),
               (TRUNK_R - 0.008, FORK[1] + 0.012), (0.0, FORK[1] + 0.020)], "trunk", C=(tx, 0.0, tz), seg=18, sx=1.0)
    for k in range(5):                                                  # root flare
        a = TAU * k / 5 + 0.4
        tube(mb, [(tx + 0.030 * math.cos(a), 0.016, tz + 0.030 * math.sin(a)),
                  (tx + 0.058 * math.cos(a), 0.003, tz + 0.058 * math.sin(a))], [0.012, 0.004], "trunk", seg=7)
    # the sitting branch (the hero: thick, smooth, flat where he sits) and the three crown limbs
    tube(mb, BRANCH_PATH, list(BRANCH_R), "trunk", seg=12)
    for name, pts, rs in LIMBS:
        tube(mb, pts, list(rs), "trunk", seg=10)
    # bark lines on the trunk front (drawn)
    for k, (x0, h0, h1) in enumerate(((-0.014, 0.03, 0.11), (0.004, 0.05, 0.13), (0.018, 0.02, 0.09))):
        dec.append(((tx + x0, h0, tz + TRUNK_R + 0.0006), (tx + x0 + 0.004, h1, tz + TRUNK_R - 0.004)))
    # the crown: lumpy clumps
    for k, (c, r) in enumerate(CROWN):
        lumpy(mb, c, r, "leaf", seg=14, rings=8, sh=0.80, amp=0.14, seed=11.0 + 3 * k)
    # figs: little no-raster dots on the clump undersides (one fig texel)
    mb.nr = True
    rng = random.Random(9)
    for k in range(18):
        c, r = CROWN[k % len(CROWN)]
        a = rng.uniform(0, TAU)
        p = (c[0] + math.cos(a) * r * 0.85, c[1] - r * 0.45 + rng.uniform(0.0, r * 0.4), c[2] + math.sin(a) * r * 0.85)
        sphere(mb, p, 0.0075, "fig", seg=8, rings=5)
    mb.nr = False
    ob = make_obj("tree", mb, root, origin=(tx, 0.0, tz), smooth_angle=55)
    empty("tree/fork", FORK, ob)
    empty("tree/branch", (TREE_BRANCH[0], BRANCH_Y, TREE_BRANCH[1]), ob)
    for k, h in enumerate(HOLDS):
        empty("tree/climbPath%d" % k, h, ob)
    return ob


# ============================================================================================ the tax booth
def build_booth(root):
    """`booth`: a low table (top 0.10) with a coin box and a rolled scroll, under a striped awning (h 0.34) on two
    side poles (out of every walk); `coinStack` on the table (shown at the start)"""
    mb = MB()
    x0, x1, z0, z1, h = BOOTH
    box(mb, x0, x1, h - 0.046, h, z0, z1, "table", skip=())
    mb.nr = True
    for lx in (x0 + 0.010, x1 - 0.010):
        for lz in (z0 + 0.008, z1 - 0.008):
            box(mb, lx - 0.005, lx + 0.005, 0.0, h - 0.046, lz - 0.005, lz + 0.005, "table", skip=("bottom",))
    mb.nr = False
    box(mb, -0.485, -0.425, h, h + 0.034, 0.110, 0.150, "coin", skip=("bottom",))          # the gold coin box
    mb.nr = True
    tube(mb, [(-0.37, h + 0.008, 0.115), (-0.37, h + 0.008, 0.150)], 0.008, "scroll", seg=10)
    mb.nr = False
    # awning: alternating stripes (one region each), sloping down to the front
    ax0, ax1, az0, az1, ah = AWNING
    n = 4
    for k in range(n):
        a0 = ax0 + (ax1 - ax0) * k / n; a1 = ax0 + (ax1 - ax0) * (k + 1) / n
        reg = "awning" if k % 2 == 0 else "stripe"
        quad(mb, [(a0, ah + 0.015, az0), (a1, ah + 0.015, az0), (a1, ah - 0.015, az1), (a0, ah - 0.015, az1)], reg,
             (0, 1, 0.2))
        quad(mb, [(a0, ah + 0.013, az0), (a1, ah + 0.013, az0), (a1, ah - 0.017, az1), (a0, ah - 0.017, az1)], reg,
             (0, -1, -0.2))
        quad(mb, [(a0, ah - 0.015, az1), (a1, ah - 0.015, az1), (a1, ah - 0.040, az1 + 0.004),
                  (a0, ah - 0.040, az1 + 0.004)], reg, (0, 0, 1))                         # the scalloped front valance
    mb.nr = True
    for px, pz in POLES:
        tube(mb, [(px, 0.0, pz), (px, ah + 0.012, pz)], 0.0055, "table", seg=8)
    mb.nr = False
    DECOR.setdefault("booth", []).append(((x0, h, z1 + 0.0004), (x1, h, z1 + 0.0004)))
    return make_obj("booth", mb, root, origin=((x0 + x1) / 2, h, (z0 + z1) / 2), smooth_angle=30)


def build_coins(root, name, c, h0, n, spread):
    """a little stack / scatter of gold coins (flat cylinders)"""
    mb = MB()
    rng = random.Random(len(name))
    for k in range(n):
        if spread:
            x = c[0] + rng.uniform(-0.035, 0.035); z = c[1] + rng.uniform(-0.025, 0.025); y = h0
        else:
            x = c[0] + 0.0015 * (k % 2); z = c[1]; y = h0 + k * 0.0042
        mb.nr = True                                                    # one gold texel (the booth's coin box)
        lathe(mb, [(0.0, 0.0), (0.0105, 0.0), (0.0105, 0.0038), (0.0, 0.0038)], "coin", C=(x, y, z), seg=14,
              smooth=False)
        mb.nr = False
    return make_obj(name, mb, root, origin=(c[0], h0, c[1]), smooth_angle=30)


# ============================================================================================ houses, gate, palms
def window(mb, x0, x1, h0, h1, z):
    quad(mb, [(x0, h0, z), (x1, h0, z), (x1, h1, z), (x0, h1, z)], "window", (0, 0, 1))


def door(mb, x0, x1, h1, z, arch=True):
    pts = [(x0, 0.002), (x1, 0.002), (x1, h1)]
    if arch:
        r = (x1 - x0) / 2
        pts += [((x0 + x1) / 2 + r * math.cos(a), h1 + r * 0.8 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]]
    pts += [(x0, h1)]
    mb.fo([mb.v(x, y, z) for x, y in pts], "door", (0, 0, 1))


def build_house(root):
    """`house`: Zacchaeus's fine two-storey house (a terracotta roof edge, a blue arched door, windows, an upper storey
    set back, a low courtyard wall on its left)"""
    mb = MB()
    x0, x1, z0, z1, h = ZHOUSE
    box(mb, x0, x1, 0.0, h, z0, z1, "wall", skip=("bottom", "back"))
    box(mb, x0 - 0.008, x1 + 0.008, h, h + 0.016, z0 - 0.008, z1 + 0.010, "roof", skip=("bottom",))
    ux0, ux1, uz0, uz1, uh = ZHOUSE_UP
    box(mb, ux0, ux1, h + 0.016, uh, uz0, uz1, "wall", skip=("bottom", "back"))
    box(mb, ux0 - 0.008, ux1 + 0.008, uh, uh + 0.016, uz0 - 0.008, uz1 + 0.010, "roof", skip=("bottom",))
    door(mb, -0.43, -0.36, 0.19, z1 + 0.0006)
    for wx in (-0.53, -0.27):
        window(mb, wx - 0.032, wx + 0.032, 0.21, 0.30, z1 + 0.0006)
    for wx in (-0.50, -0.42):
        window(mb, wx - 0.026, wx + 0.026, 0.45, 0.53, uz1 + 0.0006)
    cx0, cx1, cz0, cz1, ch = COURT_WALL
    box(mb, cx0, cx1, 0.0, ch, cz0, cz1, "wall", skip=("bottom",))
    dec = DECOR.setdefault("house", [])
    dec.append(((x0, h, z1 + 0.0004), (x1, h, z1 + 0.0004)))
    for y in (0.10, 0.30):                                            # a few stone courses
        dec.append(((x0 + 0.01, y, z1 + 0.0004), (-0.45, y, z1 + 0.0004)))
    return make_obj("house", mb, root, origin=((x0 + x1) / 2, 0.0, z1), smooth_angle=30)


def build_feast(root):
    """`feastTable` (hidden until S09): a low table with a white cloth, a round loaf, a bowl of figs and a jug; too
    small to colour on its own: every part takes a named texel (wood, the awning's cream, clay)"""
    mb = MB()
    mb.nr = True
    x0, x1, z0, z1, h = FEAST
    box(mb, x0, x1, h - 0.008, h, z0, z1, "table", skip=())
    box(mb, x0 + 0.006, x1 - 0.006, h, h + 0.002, z0 + 0.004, z1 - 0.004, "cloth", skip=("bottom",))
    mb.nr = True
    for lx in (x0 + 0.008, x1 - 0.008):
        for lz in (z0 + 0.006, z1 - 0.006):
            box(mb, lx - 0.004, lx + 0.004, 0.0, h - 0.008, lz - 0.004, lz + 0.004, "table", skip=("bottom",))
    cz = (z0 + z1) / 2
    lumpy(mb, (x0 + 0.025, h + 0.012, cz), 0.016, "food", seg=12, rings=6, sh=0.6, amp=0.06, seed=2.0)   # loaf
    lathe(mb, [(0.0, 0.0), (0.016, 0.002), (0.022, 0.014), (0.0, 0.010)], "jar", C=(x0 + 0.062, h + 0.002, cz), seg=12)
    lathe(mb, [(0.0, 0.0), (0.012, 0.0), (0.016, 0.022), (0.009, 0.040), (0.011, 0.046), (0.0, 0.044)], "jar",
          C=(x1 - 0.020, h + 0.002, cz), seg=12)
    mb.nr = True
    return make_obj("feastTable", mb, root, origin=((x0 + x1) / 2, h, cz), smooth_angle=40)


def build_backhouses(root):
    """`backHouses`: two plain sand houses with terracotta roof edges, dark doors and windows"""
    mb = MB()
    dec = DECOR.setdefault("city", [])
    for k, (x0, x1, z0, z1, h) in enumerate(BACKH):
        box(mb, x0, x1, 0.0, h, z0, z1, "wall", skip=("bottom", "back"))
        mb.nr = True                                                    # too small at the city scale: named texels
        box(mb, x0 - 0.006, x1 + 0.006, h, h + 0.014, z0 - 0.006, z1 + 0.008, "roof", skip=("bottom",))
        cx = (x0 + x1) / 2
        door(mb, cx - 0.030, cx + 0.030, 0.15, z1 + 0.0006)
        window(mb, x0 + 0.020, x0 + 0.055, h - 0.11, h - 0.06, z1 + 0.0006)
        mb.nr = False
        dec.append(((x0, h, z1 + 0.0004), (x1, h, z1 + 0.0004)))
        zf = z1 + 0.0008                                                # door and window outlines (detail lines)
        for (p0, p1) in (((cx - 0.030, 0.002), (cx - 0.030, 0.15)), ((cx - 0.030, 0.15), (cx + 0.030, 0.15)),
                         ((cx + 0.030, 0.15), (cx + 0.030, 0.002)),
                         ((x0 + 0.020, h - 0.11), (x0 + 0.055, h - 0.11)), ((x0 + 0.055, h - 0.11), (x0 + 0.055, h - 0.06)),
                         ((x0 + 0.055, h - 0.06), (x0 + 0.020, h - 0.06)), ((x0 + 0.020, h - 0.06), (x0 + 0.020, h - 0.11))):
            dec.append(((p0[0], p0[1], zf), (p1[0], p1[1], zf)))
    return make_obj("backHouses", mb, root, origin=(0.09, 0.0, -0.45), smooth_angle=30)


def build_gate(root):
    """`gate`: Jericho's arched gate between two wall stubs (the road comes in under it)"""
    mb = MB()
    x0, x1, z0, z1, h = GATE
    ax0, ax1, atop = GATE_ARCH
    holed_z(mb, z1, x0, x1, 0.0, h, (ax0, ax1, 0.0, atop), "gate", 1)
    qx(mb, x0, z0, z1, 0.0, h, "gate", -1); qx(mb, x1, z0, z1, 0.0, h, "gate", 1)
    qy(mb, h, x0, x1, z0, z1, "gate", 1)
    qx(mb, ax0, z0, z1, 0.0, atop, "gate", 1); qx(mb, ax1, z0, z1, 0.0, atop, "gate", -1)
    qy(mb, atop, ax0, ax1, z0, z1, "gate", -1)
    # the dark opening seen through the arch, and a rounded arch top
    r = (ax1 - ax0) / 2
    pts = [(ax0, 0.002), (ax1, 0.002), (ax1, atop - 0.002)] + \
          [((ax0 + ax1) / 2 + r * math.cos(a), atop - 0.002 - r * 0.0 + 0.0 * a) for a in ()] + [(ax0, atop - 0.002)]
    mb.nr = True
    mb.fo([mb.v(x, y, z0 + 0.002) for x, y in pts], "arch", (0, 0, 1))
    mb.nr = False
    for k in range(5):                                                  # crenellations along the top
        cx = x0 + 0.020 + k * (x1 - x0 - 0.040) / 4
        box(mb, cx - 0.012, cx + 0.012, h, h + 0.024, z0 + 0.010, z1, "gate", skip=("bottom", "back"))
    box(mb, 0.30, x0, 0.0, 0.26, -0.585, -0.555, "gate", skip=("bottom", "back"))           # wall stubs
    box(mb, x1, 0.60, 0.0, 0.26, -0.585, -0.555, "gate", skip=("bottom", "back"))
    dec = DECOR.setdefault("city", [])
    for y in (0.09, 0.18, 0.27, 0.36):                                  # stone courses
        dec.append(((x0 + 0.004, y, z1 + 0.0004), (ax0 - 0.004, y, z1 + 0.0004)) if y < atop else
                   ((x0 + 0.004, y, z1 + 0.0004), (x1 - 0.004, y, z1 + 0.0004)))
        if y < atop:
            dec.append(((ax1 + 0.004, y, z1 + 0.0004), (x1 - 0.004, y, z1 + 0.0004)))
    return make_obj("gate", mb, root, origin=((x0 + x1) / 2, 0.0, z1), smooth_angle=30)


def build_palms(root):
    """`palms`: two date palms by the gate (trunk r <= 0.018 one texel, crown >= 0.50)"""
    mb = MB()
    mb.nr = True                                    # thin at the city scale: trunk = tree trunk, fronds = tree leaf
    for i, (px, pz) in enumerate(PALMS):
        lean = 0.025 * (1 if i == 0 else -1)
        top = (px - lean, 0.60 - 0.04 * i, pz + 0.01)
        tube(mb, [(px, 0.0, pz), (px - lean * 0.3, 0.25, pz), (px - lean * 0.75, 0.45, pz + 0.005), top],
             [0.018, 0.015, 0.012, 0.010], "palmTrunk", seg=10)
        for k in range(9):
            a = TAU * k / 9 + 0.3 * i
            dx, dz = math.cos(a), math.sin(a)
            L = 0.12
            pts = [top, (top[0] + dx * L * 0.45, top[1] + 0.030, top[2] + dz * L * 0.45),
                   (top[0] + dx * L * 0.80, top[1] - 0.004, top[2] + dz * L * 0.80),
                   (top[0] + dx * L, top[1] - 0.055, top[2] + dz * L)]
            blade(mb, pts, [0.012, 0.036, 0.026, 0.0], "palmLeaf", nrm=(0, 1, 0))
        lumpy(mb, (top[0], top[1] + 0.004, top[2]), 0.018, "palmLeaf", seg=10, rings=6, sh=0.8, amp=0.1, seed=3 + i)
    return make_obj("palms", mb, root, origin=(PALMS[0][0], 0.0, PALMS[0][1]), smooth_angle=55)


def build_pots(root):
    """`pots`: three clay storage jars along the street (one clay texel: the house roof)"""
    mb = MB()
    mb.nr = True
    for k, (px, pz) in enumerate(POTS):
        s = 1.0 if k != 2 else 0.85
        lathe(mb, [(0.0, 0.0), (0.016 * s, 0.0), (0.024 * s, 0.026 * s), (0.017 * s, 0.050 * s), (0.012 * s, 0.056 * s),
                   (0.015 * s, 0.062 * s), (0.0, 0.059 * s)], "jar", C=(px, 0.0, pz), seg=12)
    return make_obj("pots", mb, root, origin=(POTS[0][0], 0.0, POTS[0][1]), smooth_angle=40)


# ============================================================================================ ground, street
def street_poly():
    cl = catmull([(0.50, -0.56), (0.49, -0.40), (0.44, -0.16), (0.36, 0.00), (0.20, 0.09), (0.00, 0.13), (-0.25, 0.16),
                  (-0.62, 0.19)], 0.012)
    return strip_poly(cl, 0.13, 0.13)


def _circle(c, r, n=24):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def _rect(x0, x1, z0, z1):
    return np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)])


FOOT = [_rect(*ZHOUSE[:4]), _rect(*BACKH[0][:4]), _rect(*BACKH[1][:4]), _rect(GATE[0], GATE[1], GATE[2], GATE[3]),
        _rect(COURT_WALL[0], COURT_WALL[1], COURT_WALL[2], COURT_WALL[3]), _circle(TREE, TRUNK_R + 0.004)] + \
       [_circle(p, 0.024) for p in POTS]


def land_h(x, z, reg):
    base = {"street": 0.0026, "ground": 0.0020}[reg]
    return base + 0.0004 * (nz(x * 7, z * 7) - 0.5)


def build_ground(root):
    """`ground` and `street` from one constrained triangulation of the floor (footprints left out); paving lines drawn"""
    rp = street_poly()
    outlines = [_resample(np.array([(FLOOR[0], FLOOR[3]), (FLOOR[1], FLOOR[3]), (FLOOR[1], FLOOR[2]),
                                    (FLOOR[0], FLOOR[2])]), 0.02)]
    outlines += [_resample(p, 0.015) for p in FOOT] + [_resample(rp, 0.010)]
    verts, edges = [], []
    for ol in outlines:
        b = len(verts)
        verts += [Vector((float(x), float(z))) for x, z in ol]
        edges += [(b + i, b + (i + 1) % len(ol)) for i in range(len(ol))]
    allo = np.concatenate(outlines)
    for j, z in enumerate(np.arange(FLOOR[2] + 0.01, FLOOR[3] - 0.005, 0.02)):
        for x in np.arange(FLOOR[0] + 0.01 + (j % 2) * 0.01, FLOOR[1] - 0.005, 0.02):
            p = np.array([x, z])
            if np.min(np.hypot(*(allo - p).T)) > 0.007:
                verts.append(Vector((float(p[0]), float(p[1]))))
    vs, es, fs, ov, oe, of = delaunay_2d_cdt(verts, edges, [], 0, 1e-7, True)
    V = np.array([(v.x, v.y) for v in vs])

    def region(c):
        if any(in_poly(c, p) for p in FOOT):
            return None
        if in_poly(c, rp) and FLOOR[0] < c[0] < FLOOR[1] and c[1] > FLOOR[2]:
            return "street"
        return "ground"
    mbs = {k: MB() for k in ("street", "ground")}
    idx = {k: {} for k in mbs}
    for f in fs:
        if len(f) != 3:
            continue
        c = tuple(V[list(f)].mean(0))
        reg = region(c)
        if reg is None:
            continue
        q = []
        for i in f:
            if i not in idx[reg]:
                idx[reg][i] = mbs[reg].v(V[i][0], land_h(V[i][0], V[i][1], reg), V[i][1])
            q.append(idx[reg][i])
        mbs[reg].fo(q, reg, UP, True)
    street = make_obj("street", mbs["street"], root, origin=(0.30, 0.0, 0.02), smooth_angle=35)
    ground = make_obj("ground", mbs["ground"], root, smooth_angle=35)
    return street, ground


# ============================================================================================ drawings / UV
def _chars_proposal():
    """CONTRACT §2 sheet slots; boxes guessed from the heights until regions_characters.json exists"""
    return {"zacchaeus": {"sheetX": -0.32, "sheetY": 0.015, "height": 0.285, "box": [-0.44, 0.015, -0.20, 0.30]},
            "jesus": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.36, "box": [-0.135, 0.015, 0.135, 0.375]}}


def _chars():
    """kit _chars, tolerant of a cast file still being written"""
    prop = _chars_proposal()
    p = os.path.join(MODEL, "regions_characters.json")
    if not os.path.exists(p):
        return prop, False
    try:
        rc = json.load(open(p))
    except Exception:
        return prop, False
    got = {}
    for c, v in rc.get("characters", {}).items():
        if c not in rc.get("sheet", {}) or "bboxSheet" not in v:
            continue
        h = v.get("height") or prop.get(c, {}).get("height")
        got[c] = {"sheetX": rc["sheet"][c]["sheetX"], "sheetY": rc["sheet"][c]["sheetY"], "height": h,
                  "box": v["bboxSheet"]}
    for c, v in prop.items():
        got.setdefault(c, v)
    return got, all(c in rc.get("sheet", {}) for c in prop)


CHAR_PROPOSAL, CHARS_FROM_FILE = _chars()
DRAWINGS = {
    "tree":   dict(P_OBL(0.55, 0.12), scale=1.70, cx=0.320, y0=0.020, decorOnly=["trunk", "leaf"], members=["tree"]),
    "booth":  dict(P_OBL(0.0, 0.45), scale=1.10, cx=-0.310, y0=0.340,
                   decorOnly=["table", "awning", "stripe", "coin", "scroll"], members=["booth", "coinStack"]),
    "house":  dict(P_OBL(0.0, 0.40), scale=1.45, cx=-0.300, y0=0.680, decorOnly=["wall", "roof", "door"],
                   members=["house"]),
    "city":   dict(P_FRONT(), scale=2.50, cx=0.290, y0=0.500, decorOnly=["wall", "gate"],
                   members=["backHouses", "gate"]),
    "ground": dict(P_PLAN(), scale=4.00, cx=0.045, y0=0.800, decorOnly=["ground", "street"],
                   members=["ground", "street"]),
}
TEMPLATES = {}
CONSTS = {"tree": {"fig": ("booth", "awning")}, "booth": {"table": ("booth", "table"), "scroll": ("booth", "stripe")},
          "coinStack": {"coin": ("booth", "coin")}, "giftCoins": {"coin": ("booth", "coin")},
          "feastTable": {"table": ("booth", "table"), "cloth": ("booth", "stripe"), "food": ("booth", "table"),
                         "jar": ("house", "roof")},
          "backHouses": {"roof": ("house", "roof"), "door": ("house", "door"), "window": ("house", "window")},
          "gate": {"arch": ("house", "window")},
          "palms": {"palmTrunk": ("tree", "trunk"), "palmLeaf": ("tree", "leaf")}, "pots": {"jar": ("house", "roof")}}
# hidden props of the Characters role take their colour from these printed regions (CONTRACT §3)
PROP_ANCHORS = {"jesus/towel": ("house", "wall"), "jesus/basin": ("booth", "table"),
                "jesus/bread": ("booth", "table"), "jesus/cup": ("booth", "table")}
RS = [1]
ORDER = ["ground", "street", "booth", "coinStack", "giftCoins", "house", "feastTable", "backHouses", "gate", "palms",
         "pots", "tree"]
HIDDEN = ["feastTable", "giftCoins"]


def fix_faces(objs, idb, regname, crease):
    """(Ruth) faces nearly edge-on to their drawing's view (|n . d| < 0.22, n from P) take a clean texel deep inside
    their own region; no-raster faces take their named texel (CONSTS)"""
    tex = safe_texels(idb, regname, crease)
    count, missing = {}, set()
    for name, ob in objs.items():
        if ob.type != 'MESH':
            continue
        g = drawing_of(name)
        me = ob.data; lay = me.uv_layers["UVMap"].data
        P = P_OF[name]; nr = NR_OF[name]; regs = REG_OF[name]
        dv = np.array(DRAWINGS[g]["D"], float) / np.linalg.norm(DRAWINGS[g]["D"]) if g else None
        n = 0
        for p in me.polygons:
            reg = regs[p.index]
            if nr[p.index] or g is None:
                key = CONSTS.get(name, {}).get(reg)
                if key is None:
                    missing.add((name, reg)); continue
            else:
                Q = P[list(p.vertices)]
                nn = np.zeros(3)
                for i in range(len(Q)):
                    a, b = Q[i], Q[(i + 1) % len(Q)]
                    nn += np.cross(a, b)
                L = np.linalg.norm(nn)
                if L < 1e-12 or abs(nn @ dv) / L >= 0.22:
                    continue
                key = (g, reg)
            uv = tex.get(key)
            if uv is None:
                missing.add((name, reg)); continue
            for li in p.loop_indices:
                lay[li].uv = uv
            n += 1
        if n:
            count[name] = n
    return count, sorted(missing), tex


def write_set_id(idb2, regname, crease2, tex):
    H, W = idb2.shape
    a = np.zeros((H, W, 4), np.float32)
    a[..., 0] = idb2 / 255.0; a[..., 1] = crease2.astype(np.float32); a[..., 3] = 1.0
    save_png(a, os.path.join(MODEL, "set_id_2x.png"))
    ids = []
    for rid, key in regname.items():
        if not key:
            continue
        g, reg = key
        nodes = list(DRAWINGS[g]["members"]) + list(TEMPLATES.get(g, ())) + \
            sorted(n for n, c in CONSTS.items() if (g, reg) in c.values())
        ids.append({"id": rid, "char": "set", "part": g, "region": reg, "hex": COLOURS.get(reg, "#FFFFFF"),
                    "nodes": nodes})
    const = []
    for name, m in CONSTS.items():
        for reg, key in m.items():
            if key in tex:
                const.append({"node": "%s/%s" % (name, reg), "uv": [round(c, 5) for c in tex[key]], "region": key[1]})
    json.dump({"note": "set drawings at 2x of the page (1240 x 1754 @150 dpi): R = id, G = detail line mask; "
                       "written by pipeline/zc_jericho.py", "size": [W, H], "scale": 2, "ids": ids, "constUV": const},
              open(os.path.join(MODEL, "set_id_2x.json"), "w"), indent=1)
    return const


# ============================================================================================ checks
LOW, OVER = 0.012, 0.17
R_STAND, R_HEAD = 0.05, 0.035
MARGINS = {}


def tri_points(ob, step=0.008):
    """local points densely covering every triangle of the mesh (vertices alone miss the middle of big faces)"""
    me = ob.data; me.calc_loop_triangles()
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    tri = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    out = [co]
    if len(tri):
        A, Bq, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
        L = np.maximum(np.maximum(np.linalg.norm(Bq - A, axis=1), np.linalg.norm(C - Bq, axis=1)),
                       np.linalg.norm(A - C, axis=1))
        nseg = np.ceil(L / step).astype(int)
        for n in np.unique(nseg):
            if n < 2:
                continue
            sel = nseg == n
            uv = np.array([(i / n, j / n) for i in range(n + 1) for j in range(n + 1 - i)])
            a, b = uv[:, 0][None, :, None], uv[:, 1][None, :, None]
            P = A[sel][:, None] + a * (Bq[sel] - A[sel])[:, None] + b * (C[sel] - A[sel])[:, None]
            out.append(P.reshape(-1, 3))
    return np.concatenate(out)


def to_design(M, P):
    W = (np.array(M) @ np.c_[P, np.ones(len(P))].T).T[:, :3]
    return np.stack([W[:, 0], W[:, 2], -W[:, 1]], -1)


def sampled_points(objs):
    out = {}
    for n, ob in objs.items():
        if ob.type != 'MESH' or n in TERRAIN:
            continue
        out[n] = to_design(ob.matrix_world, tri_points(ob))
    return out


def run_clearance(pts, marks, paths):
    """CONTRACT §6 rule per mark and per straight walk, relative to the walker's floor y: nothing above y + 0.012
    within 0.05; overhead parts (y + 0.17 .. head top) need 0.035; above the actor's head ignored. Walking surfaces
    (ground, road, straightStreet) do not count."""
    hard, margins = {}, {}

    def zone_test(label, a, b, y, head, skip=()):
        lo_min, ov_min = 9.0, 9.0
        for name, P in pts.items():
            if name in skip:
                continue
            X, Hh, Z = P[:, 0], P[:, 1], P[:, 2]
            ax, az = a; bx, bz = b
            dx, dz = bx - ax, bz - az; L2 = max(dx * dx + dz * dz, 1e-12)
            t = np.clip(((X - ax) * dx + (Z - az) * dz) / L2, 0, 1)
            d = np.hypot(X - ax - t * dx, Z - az - t * dz)
            rel = Hh - y
            lz = (rel > LOW) & (rel < OVER); oz = (rel >= OVER) & (rel < head)
            if lz.any():
                lo_min = min(lo_min, float(d[lz].min()))
            if oz.any():
                ov_min = min(ov_min, float(d[oz].min()))
            sel = (lz & (d < R_STAND)) | (oz & (d < R_HEAD))
            if sel.any():
                hard.setdefault(label, []).append([name, round(float(d[sel].min()), 4), round(float(Hh[sel].max()), 4)])
        margins[label] = [round(lo_min, 3), round(ov_min, 3)]

    for label, (x, z, y, actor) in marks.items():
        zone_test("mark " + label, (x, z), (x, z), y, HEAD[actor], EXEMPT.get(label, ()))
    for label, ls in paths:
        for a, b in zip(ls[:-1], ls[1:]):
            (ax, az, ay, actor), (bx, bz, by, _) = marks[a], marks[b]
            zone_test("walk %s %s>%s" % (label, a, b), (ax, az), (bx, bz), ay, HEAD[actor], set(EXEMPT.get(a, ())) | set(EXEMPT.get(b, ())))
    return hard, margins




def check_clearance(objs):
    pts = sampled_points(objs)
    hard, margins = run_clearance(pts, MARKS, PATHS)
    MARGINS.clear(); MARGINS.update(margins)
    pm = dict(MARKS)
    for k, (x, z) in PROPOSED.items():
        pm[k] = (x, z) + MARKS[k][2:]
    phard, pmarg = run_clearance(pts, pm, PATHS)
    info = {"branchSeat": [TREE_BRANCH[0], BRANCH_Y, TREE_BRANCH[1]], "fork": list(FORK), "trunkR": TRUNK_R}
    return hard, info, phard, pmarg


def region_cells(idb, regname, crease):
    """rough best printable cell per set region (mm): the largest disc inside the region with its creases as lines
    (make_sheet's checks.json is the real measure; this one only steers the layout)"""
    out = {}
    ink = dilate(crease, 2)
    for rid, key in regname.items():
        if not key:
            continue
        m = (idb == rid) & ~ink
        r = 0
        while m.any():
            nxt = m.copy()
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nxt &= shift(m, dy, dx)
            m = nxt; r += 1
        if r:
            out["%s:%s" % key] = round(float((2 * r - 4.5) / 150 * 25.4), 1)
    small = {k: v for k, v in sorted(out.items(), key=lambda kv: kv[1]) if v < 7.0}
    print("SET_REGION_CELLS_MM", json.dumps(dict(sorted(out.items(), key=lambda kv: kv[1]))))
    print("SET_REGIONS_UNDER_7MM", json.dumps(small))
    return out



# ============================================================================================ build
STATE = {}


def mode_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    root = link(bpy.data.objects.new("jericho", None))
    objs = {}
    objs["street"], objs["ground"] = build_ground(root)
    objs["booth"] = build_booth(root)
    objs["coinStack"] = build_coins(root, "coinStack", COINS, BOOTH[4], 6, False)
    objs["giftCoins"] = build_coins(root, "giftCoins", GIFT, 0.003, 12, True)
    objs["house"] = build_house(root)
    objs["feastTable"] = build_feast(root)
    objs["backHouses"] = build_backhouses(root)
    objs["gate"] = build_gate(root)
    objs["palms"] = build_palms(root)
    objs["pots"] = build_pots(root)
    objs["tree"] = build_tree(root)
    bpy.context.view_layer.update()
    tmp = {}
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("JERICHO_TRIS", total, json.dumps(tris))
    lay = check_layout()
    hard, info, phard, pmarg = check_clearance(objs)
    print("LAYOUT", "OK" if not lay else lay)
    print("BBOXES", json.dumps({g: [round(float(v), 3) for v in d["bboxSheet"]] for g, d in DRAWINGS.items()}))
    print("CLEARANCE", "OK" if not hard else json.dumps(hard))
    print("CLEARANCE_MIN", json.dumps(MARGINS))
    if total > MAX_TRIS:
        print("OVER_BUDGET", total)
    STATE.update(objs=objs, root=root, hard=hard, info=info, phard=phard, pmarg=pmarg)
    if MODE == "check":
        return
    RS[0] = 2
    idb2, regname, crease2 = raster_drawings(src)
    RS[0] = 1
    idb = idb2[1::2, 1::2]
    crease = crease2.reshape(PAGE[1], 2, PAGE[0], 2).any(axis=(1, 3))
    fixed, missing, tex = fix_faces(objs, idb, regname, crease)
    region_cells(idb, regname, crease)
    const = write_set_id(idb2, regname, crease2, tex)
    print("FIXED_FACES", json.dumps(fixed), "MISSING", missing)
    tex_img, demo = compose_sheets(idb, regname, crease)
    for n in HIDDEN:
        objs[n].hide_render = False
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
                              export_skins=False, export_animations=False, export_texcoords=True,
                              export_normals=True, export_materials='EXPORT', export_morph=False)
    hmax = {n: round(float(max(v[1] for v in world_verts(ob))), 4) for n, ob in objs.items()}
    write_design(objs, tris, total, hmax, const, hard, info, tex, phard, pmarg)
    STATE.update(tex=tex_img, demo=demo)
    print("BUILD_OK", GLB, total, "MISSING" if missing else "")
    if missing:
        raise SystemExit("named texels missing: %s" % missing)


TITLE = {"hanzi": "撒该爬树", "pinyin": "sā gāi pá shù", "english": "Zacchaeus Climbs a Tree", "box": 92, "gap": 20,
         "cy": 112, "label": "DoodLive · 涂上颜色，再用手机扫一扫",
         "note": "placeholder until tools/story/sheet_zacchaeus.py title-search measures it against every other sheet"}


def write_design(objs, tris, total, hmax, const, hard, info, tex, phard, pmarg):
    d = json.load(open(DESIGN_JSON)) if os.path.exists(DESIGN_JSON) else {}
    d.setdefault("version", 1)
    d.setdefault("artHeightUnits", ART_H)
    d.setdefault("lines", {"outerPx": 4.5, "detailPx": 3.0,
                           "note": "same weights as every story pack; faces come from decals"})
    d.setdefault("sheet", {
        "page": [1240, 1754], "dpi": 150, "art": [120, 283, 1000, 1227],
        "markers": [[62, 225], [1178, 225], [1178, 1568], [62, 1568]], "markerSize": 64,
        "title": dict(TITLE),
        "footer": {"rect": [210, 1604, 820, 110], "lines": ["四个黑方块要完整拍进画面 · 不要涂到黑方块上",
                                                            "路加福音 19 · Luke 19"],
                   "note": "centred on the page (x 620); line 1 at rect y + 40, line 2 at y + 76"},
        "edgeRule": "all ink except the four markers (fixed by the template) >= 6 mm (35.4 px) from every page edge; "
                    "title cy keeps the pinyin >= 6 mm from the top"})
    if d["sheet"]["title"].get("note", "").startswith("placeholder") or not TITLE["note"].startswith("placeholder"):
        d["sheet"]["title"] = dict(TITLE)
    ch = d.get("characters", {})
    for c, v in CHAR_PROPOSAL.items():
        e = ch.get(c, {})
        e.update({"height": v["height"], "sheetX": v["sheetX"], "sheetY": v["sheetY"]})
        ch[c] = e
    d["characters"] = ch
    pieces = []
    for name in ORDER:
        g = drawing_of(name)
        sp = DRAWINGS[g] if g else None
        fu = ({k: (round(sp[k], 5) if isinstance(sp[k], float) else sp[k]) for k in ("A", "B", "D", "scale", "sheetX",
                                                                                   "sheetY")} if sp else None)
        pieces.append({"id": name, "drawing": g, "frontUV": fu, "instanced": False,
                       "namedTexels": {r: list(k) for r, k in CONSTS.get(name, {}).items()} or None,
                       "regions": sorted(set(REG_OF[name])), "heightMax": hmax[name], "tris": tris[name]})
    drawings = {g: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in dsp.items()} for g, dsp in DRAWINGS.items()}
    anchors = {k: {"region": list(v), "uv": [round(c, 5) for c in tex[v]] if v in tex else None}
               for k, v in PROP_ANCHORS.items()}
    d["set"] = {
        "generatedBy": "pipeline/zc_jericho.py", "doc": "docs/zacchaeus/SET.md",
        "contract": "docs/zacchaeus/CONTRACT.md §6", "root": "jericho",
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": {n: [round(c, 4) for c in D(objs[n].matrix_world.translation)] for n in ORDER},
        "climb": {"fork": list(FORK), "branchSeat": [TREE_BRANCH[0], BRANCH_Y, TREE_BRANCH[1]],
                  "branchPath": [list(p) for p in BRANCH_PATH], "branchRadius": list(BRANCH_R),
                  "holds": [list(h) for h in HOLDS], "trunk": {"centre": list(TREE), "r": TRUNK_R},
                  "note": "empties tree/fork, tree/branch, tree/climbPath0..3 in the GLB at the same places"},
        "footprints": {
            "floor": [FLOOR[0], FLOOR[2], FLOOR[1], FLOOR[3]],
            "booth": {"table": list(BOOTH), "awning": list(AWNING), "poles": [list(p) for p in POLES]},
            "house": list(ZHOUSE), "houseUpper": list(ZHOUSE_UP), "courtWall": list(COURT_WALL),
            "feastTable": list(FEAST), "giftCoins": list(GIFT), "coinStack": list(COINS),
            "backHouses": [list(b) for b in BACKH], "gate": {"box": list(GATE), "arch": list(GATE_ARCH)},
            "palms": [list(p) for p in PALMS], "pots": [list(p) for p in POTS],
            "street": "from the gate (0.50, -0.56) bending to the front left (-0.62, 0.19), 0.13 wide"},
        "hiddenAtStart": list(HIDDEN),
        "propAnchors": anchors,
        "uvRule": {"linear": "a = A.P, b = B.P: u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227",
                   "drawingModel": "P = the vertex",
                   "edgeOn": "faces with |n . D| < 0.22 (n in drawing space) take one clean texel of their region",
                   "namedTexels": "no-raster bits take one texel of a named (drawing, region); constUV in "
                                  "model/set_id_2x.json"},
        "drawings": drawings, "pieces": pieces, "constUV": const,
        "clearance": {"hard": "OK" if not hard else hard,
                      "nearest": {"note": "[low zone (y+0.012..0.17), overhead (y+0.17..head top)] nearest plan distance "
                                          "(needs >= 0.05 / 0.035)", **MARGINS},
                      "exempt": {k: sorted(v) for k, v in EXEMPT.items()},
                      "info": info},
        "sheetLayout": {"characters": CHAR_PROPOSAL, "charactersFrom": "model/regions_characters.json" if CHARS_FROM_FILE
                        else "proposal (regions_characters.json not there yet)"},
        "demoColours": COLOURS, "tris": total, "budget": MAX_TRIS,
    }
    json.dump(d, open(DESIGN_JSON, "w"), indent=1, ensure_ascii=False)


def compose_sheets(idb, regname, crease):
    """(Ruth) quick-look line art + demo colouring of the set drawings, and the preview texture (colours, no lines)"""
    H, W = idb.shape
    mask = idb > 0
    edge = np.zeros_like(mask)
    for dy, dx in ((0, 1), (1, 0)):
        s = shift(idb, dy, dx)
        edge |= (idb != s) & mask & (s > 0)
    inner = dilate(edge, 1)
    outer = dilate(mask, 4) & ~mask
    lut = np.ones((max(regname) + 1, 3), np.float32)
    for rid, key in regname.items():
        if key:
            lut[rid] = hex_rgb(COLOURS.get(key[1], "#FFFFFF"))
    fill = lut[idb]
    rng = np.random.default_rng(7)
    n = rng.random((H, W)).astype(np.float32)
    st = sum(shift(n, k, k) for k in range(-5, 6)) / 11.0
    grain = fill * (1.0 - 0.10 * (st - 0.5)[..., None])
    demo = np.where(mask[..., None], grain, np.ones((H, W, 3), np.float32))
    line = np.ones((H, W, 3), np.float32)
    for arr in (line, demo):
        arr[crease & mask & ~inner] = (0.55, 0.55, 0.55)
        arr[inner | outer] = (0.08, 0.08, 0.08)
    for ch, c in CHAR_PROPOSAL.items():
        x0, y0, x1, y1 = c["box"]
        X0, Y1 = to_px(x0 + 0.5, y0 / ART_H); X1, Y0 = to_px(x1 + 0.5, y1 / ART_H)
        X0, X1, Y0, Y1 = int(X0), int(X1), int(Y0), int(Y1)
        for arr in (line, demo):
            for xx in range(X0, X1, 12):
                arr[Y0:Y0 + 3, xx:xx + 6] = 0.6; arr[Y1 - 3:Y1, xx:xx + 6] = 0.6
            for yy in range(Y0, Y1, 12):
                arr[yy:yy + 6, X0:X0 + 3] = 0.6; arr[yy:yy + 6, X1 - 3:X1] = 0.6
    ax0, ay0 = ART[0], ART[1]; ax1, ay1 = ART[0] + ART[2], ART[1] + ART[3]
    for arr in (line, demo):
        arr[ay0:ay0 + 2, ax0:ax1] = 0.75; arr[ay1 - 2:ay1, ax0:ax1] = 0.75
        arr[ay0:ay1, ax0:ax0 + 2] = 0.75; arr[ay0:ay1, ax1 - 2:ax1] = 0.75
    save_png(line, os.path.join(WORK, "jericho_drawings_lineart.png"))
    save_png(demo, os.path.join(WORK, "jericho_drawings_demo.png"))
    tex = np.where(mask[..., None], grain, 0.0); got = mask.copy()
    for _ in range(10):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = shift(got, dy, dx); sv = shift(tex, dy, dx)
            take = sm & ~got
            tex[take] = sv[take]; got |= take
    tex[~got] = 1.0
    return tex, demo





# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "zRobe": "#7A4FA0", "zTurban": "#F1E3C4", "jTunic": "#F5F1E6", "jMantle": "#B8693E",
          "hairD": "#3E2A1E", "bTunic": "#E8843A", "bApron": "#F1E3C4", "fTunic": "#7E4A86", "fCap": "#9C3A3A"}
PV_SPEC = {"jesus": (0.36, "jTunic", "jMantle", "hairD"), "zacchaeus": (0.285, "zRobe", "zRobe", "zTurban"),
           "baker": (0.33, "bTunic", "bApron", "hairD"), "farmer": (0.35, "fTunic", "fTunic", "fCap")}


def mannequins(layout):
    """preview stand-ins only (not shipped): simple figures in the demo colours at the actors' marks.
    layout: who -> (x, z, y, face (dx, dz), pose); pose '' standing, 'branch' seated astride (base = branch top)"""
    for k, v in PV_COL.items():
        if k not in REGION_MATS:
            REGION_MATS[k] = flat_mat("pvm_" + k, v, 0.6)
    for who, (x, z, y, fc, pose) in layout.items():
        mb = MB()
        H, body, top, hair = PV_SPEC[who]
        if pose == "branch":                       # seated astride: legs hang either side, body upright
            lathe(mb, [(0.0, -0.010), (0.034, -0.010), (0.036, 0.04), (0.030, 0.12), (0.0, 0.13)], body, seg=16)
            for sx in (-1, 1):
                tube(mb, [(sx * 0.020, 0.0, 0.010), (sx * 0.030, -0.040, 0.030), (sx * 0.028, -0.090, 0.020)],
                     0.011, body, seg=8)
            sphere(mb, (0.0, 0.160, 0.004), 0.034, "skin", seg=14, rings=9)
            lathe(mb, [(0.0, 0.165), (0.038, 0.170), (0.034, 0.196), (0.0, 0.205)], hair, seg=16)
        else:
            lathe(mb, [(0.0, 0.0), (0.048, 0.0), (0.046, 0.02), (0.040, 0.36 * H)], body, seg=18)
            lathe(mb, [(0.040, 0.36 * H), (0.044, 0.56 * H), (0.036, 0.75 * H), (0.0, 0.78 * H)], top, seg=18)
            sphere(mb, (0.0, H - 0.04, 0.0), 0.034, "skin", seg=14, rings=9)
            lathe(mb, [(0.0, H - 0.05), (0.036, H - 0.04), (0.035, H - 0.010), (0.0, H)], hair, C=(0, 0, -0.006), seg=16)
        ob = make_obj("pv_" + who, mb, None, origin=(0, 0, 0), smooth_angle=60, merge=False)
        ob["pv"] = 1
        ob.location = B(x, y, z)
        ob.rotation_euler = (0, 0, math.atan2(fc[0], fc[1]))


def toward(a, b):
    return (b[0] - a[0], b[1] - a[1])


def mode_preview():
    """Phone-camera views of the key shots with stand-ins, plus overviews and the tree close-ups. Lit with a warm key
    (sun), a cool rim from behind and a soft fill."""
    if not STATE or "tex" not in STATE:
        raise SystemExit("preview needs a build in the same run: use `-- all`")
    sc = bpy.context.scene
    objs = STATE["objs"]
    img = save_png(STATE["tex"], os.path.join(WORK, "jericho_preview_texture.png")); img.pack()
    pmat = tex_mat("pv_set", img)
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
    sheet = save_png(STATE["demo"], os.path.join(WORK, "jericho_preview_sheet.png")); sheet.pack()
    W, H = PAGE; px = ART[2]
    x0, x1 = -ART[0] / px - 0.5, (W - ART[0]) / px - 0.5
    ztop = -(ART[1] + ART[3]) / px; zbot = (H - ART[1] - ART[3]) / px
    me = bpy.data.meshes.new("paper")
    me.from_pydata([B(x0, -0.003, zbot), B(x1, -0.003, zbot), B(x1, -0.003, ztop), B(x0, -0.003, ztop)], [],
                   [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(name="UVMap")
    for li, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uvl.data[li].uv = uv
    link(bpy.data.objects.new("pv_paper", me))
    pm = bpy.data.materials.new("pv_paper_m")
    t = pm.node_tree.nodes.new("ShaderNodeTexImage"); t.image = sheet
    pm.node_tree.links.new(t.outputs[0], pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(pm)
    tb = bpy.data.meshes.new("tabletop")
    tb.from_pydata([B(-4, -0.006, 4), B(4, -0.006, 4), B(4, -0.006, -4), B(-4, -0.006, -4)], [], [(0, 1, 2, 3)])
    tb.materials.append(flat_mat("pv_wood", "#6E4A33", 0.6))
    link(bpy.data.objects.new("pv_table", tb))
    sun = link(bpy.data.objects.new("pv_key", bpy.data.lights.new("pv_key", 'SUN')))
    sun.data.angle = math.radians(4); sun.data.energy = 3.0; sun.data.color = (1.0, 0.94, 0.84)
    sun.rotation_euler = (math.radians(42), math.radians(18), math.radians(30))
    rim = link(bpy.data.objects.new("pv_rim", bpy.data.lights.new("pv_rim", 'SUN')))
    rim.data.angle = math.radians(8); rim.data.energy = 1.4; rim.data.color = (0.80, 0.88, 1.0)
    rim.rotation_euler = (math.radians(-60), math.radians(-10), math.radians(200))
    fill = link(bpy.data.objects.new("pv_fill", bpy.data.lights.new("pv_fill", 'AREA')))
    fill.data.size = 1.5; fill.data.energy = 6.0; fill.data.color = (1.0, 0.88, 0.72)
    fill.location = B(0.0, 0.8, 1.2); fill.rotation_euler = (B(0, 0.1, -0.2) - fill.location).to_track_quat('-Z', 'Y').to_euler()
    sc.world = bpy.data.worlds.new("w")
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.80, 0.84, 0.90, 1); bg.inputs[1].default_value = 0.7
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.eevee.taa_render_samples = 24
    except AttributeError:
        pass
    cam = link(bpy.data.objects.new("pv_cam", bpy.data.cameras.new("pv_cam"))); sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = 0.005; cam.data.clip_end = 30
    sc.frame_set(1)

    def shoot(name, eye, tgt, vfov, res, out=SETDIR):
        e = B(*eye); g = B(*tgt)
        cam.location = e; cam.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler()
        cam.data.angle_y = math.radians(vfov)
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(out, name + ".png"); bpy.ops.render.render(write_still=True)

    def phone_shot(name, tgt, dist, height, yaw, out=SETDIR):
        """StoryDirector.DriveCamera on a portrait phone (1080 x 2340): vfov 60, distance and height scaled up"""
        aspect = 1080 / 2340
        k = math.tan(math.radians(31)) / (math.tan(math.radians(30)) * aspect)
        a = math.radians(yaw)
        eye = (tgt[0] + math.sin(a) * dist * k, tgt[1] + height * k, tgt[2] + math.cos(a) * dist * k)
        shoot(name, eye, tgt, 60, (540, 1170), out)

    def cast(layout):
        for o in [o for o in bpy.data.objects if o.get("pv")]:
            bpy.data.objects.remove(o, do_unlink=True)
        if layout:
            mannequins(layout)

    def show(n, on):
        objs[n].hide_render = not on

    V_ = (0, 1)
    seat = (TREE_BRANCH[0], TREE_BRANCH[1], BRANCH_Y, V_, "branch")
    show("feastTable", False); show("giftCoins", False)
    cast({})
    phone = ((0.0, 1.30, 1.55), (0.0, 0.08, -0.20), 50, (720, 1280))
    shoot("jericho_preview_phone_set", *phone)
    cast({"zacchaeus": seat, "jesus": (0.33, 0.10, 0.0, toward((0.33, 0.10), TREE_BRANCH), ""),
          "baker": (0.10, 0.06, 0.0, toward((0.10, 0.06), (0.33, 0.10)), ""),
          "farmer": (0.17, 0.00, 0.0, toward((0.17, 0.00), (0.33, 0.10)), "")})
    shoot("jericho_preview_phone", *phone)
    phone_shot("pv_s07_tree", (0.27, 0.36, 0.00), 0.60, 0.22, -30)
    shoot("jericho_preview_tree_side", (0.95, 0.30, -0.05), (0.27, 0.27, -0.06), 34, (1200, 900))
    shoot("jericho_preview_tree_front", (0.20, 0.40, 0.95), (0.27, 0.32, -0.06), 34, (1200, 900))
    cast({"zacchaeus": (-0.42, 0.03, 0.0, V_, ""), "baker": (-0.26, 0.20, 0.0, toward((-0.26, 0.20), (-0.42, 0.03)), ""),
          "farmer": (-0.16, 0.17, 0.0, toward((-0.16, 0.17), (-0.42, 0.03)), "")})
    phone_shot("pv_s02_booth", (-0.40, 0.14, 0.12), 0.55, 0.17, -15)
    show("feastTable", True); show("giftCoins", True)
    cast({"jesus": (-0.30, -0.22, 0.0, toward((-0.30, -0.22), (-0.20, -0.18)), ""),
          "zacchaeus": (-0.20, -0.18, 0.0, toward((-0.20, -0.18), (-0.30, -0.22)), ""),
          "baker": (-0.08, -0.10, 0.0, toward((-0.08, -0.10), (-0.20, -0.18)), ""),
          "farmer": (-0.03, -0.18, 0.0, toward((-0.03, -0.18), (-0.20, -0.18)), "")})
    phone_shot("pv_s09_house", (-0.25, 0.18, -0.25), 0.60, 0.20, -20)
    cast({})
    shoot("jericho_preview_front", (0.0, 0.32, 2.3), (0.0, 0.20, -0.25), 22, (1600, 1000))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.64); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(SETDIR, "jericho_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = ["jericho", "ground", "street", "booth", "coinStack", "giftCoins", "house", "feastTable", "backHouses", "gate",
        "palms", "pots", "tree", "tree/fork", "tree/branch", "tree/climbPath0", "tree/climbPath3"]


def mode_verify():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    names = {o.name for o in bpy.data.objects}
    missing = [n for n in NEED if n not in names]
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
    parents = {n: (bpy.data.objects[n].parent.name if bpy.data.objects[n].parent else None) for n in NEED[1:]
               if n in names}
    ok = not missing and tris <= MAX_TRIS and uv_bad == 0
    print("VERIFY", "PASS" if ok else "FAIL", json.dumps({"missing": missing, "tris": tris, "uvOutside": uv_bad,
                                                         "parents": parents}))
    if not ok:
        raise SystemExit("VERIFY FAIL")


if __name__ == "__main__":
    if MODE in ("build", "all", "preview", "check"):
        mode_build()
    if MODE in ("preview", "all"):
        mode_preview()
    if MODE in ("verify", "all"):
        mode_verify()
