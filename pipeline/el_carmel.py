"""Blender (headless): Elijah and the Fire from Heaven (story pack `elijah`), the set -> assets/elijah/model/carmel.glb

One tabletop page, one place: the top of Mount Carmel (docs/elijah/CONTRACT.md §6, DESIGN.md §2).
Back = a rocky `ridge` (lumpy boulders) that falls away at the right, where the `sea` lies far off (the little `cloud`
rises over it in S12, hidden until then). Back left = Baal's altar: a neat stone table with an orange cloth
(`baalAltar`), the wood stacked crosswise (`baalWood`) and the gift bundle tied with rope (`baalGift`). Back right =
the Lord's altar: a round earth platform (`lordAltar`, its pivot at the altar top so the fire and the water land
there) with a few tumbled `oldStones`; in S07 the `lordStones` (twelve round stones, two layers of 3 x 2) grow on it,
then the `trench` ring (a low lip and a dark channel, radius 0.10-0.13), the `lordWood` and the `lordGift`; in S08 the
`trenchWater` (blue ring) fills the channel. Four clay water `jars` stand right of the altar, a flat `seatRock` where
Elijah sits in S05, two dry `olive1` / `olive2` trees and a few `rocks` at the sides; a dusty `path` comes up the
ridge from the right; the `ground` is cracked (detail lines). All tall things at the back; the front stays open.
Contract: docs/elijah/CONTRACT.md §6. Nodes, measured clearances, deviations: docs/elijah/SET.md.

Built from pipeline/zc_jericho.py (Zacchaeus), which was built from bb_shinar.py: the mesh builder, the drawing / UV
machinery, the face fixes, the clearance check, the sheet composition and the preview are that file's, copied; the
pieces, the layout, the marks, the drawings and the preview shots are new.

Coordinates. Design / glTF (x, h, z): art-width units, page = XZ plane at h = 0, +z toward the viewer, +x right,
z = 0 at the art rectangle's bottom edge. In Blender (Z up) a design point (x, h, z) is (X, Y, Z) = (x, -z, h);
export_yup turns that back into glTF (x, h, z). Scale: Elijah (0.39) is 1.85 m, so 1 unit = 4.7 m.

UV0 (every mesh, one material `el_page` = the scanned art rectangle): each piece belongs to one *drawing* on the
colouring sheet, a linear view a = A.P, b = B.P (depth D.P) of its drawing model P, and
u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227.

Modes (run from the repo root, one Blender at a time):
  nice -n 10 blender -b --factory-startup --python-exit-code 1 --python pipeline/el_carmel.py -- all
  (build | check | preview | verify | all). Work files go to $EL_WORK/set (default /tmp/elijah_work/set).
"""
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "all"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = os.path.join(ROOT, "assets/elijah/model")
SETDIR = os.path.join(ROOT, "assets/elijah/set")
GLB = os.path.join(MODEL, "carmel.glb")
BLEND = os.path.join(MODEL, "carmel.blend")
DESIGN_JSON = os.path.join(ROOT, "assets/elijah/design.json")
ENV = "EL_"
WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/elijah_work"), "set")
PAGE_MATERIAL = "el_page"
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
BAAL = (-0.27, -0.30)                          # Baal's altar centre
BAAL_BOX = (-0.355, -0.185, -0.348, -0.252, 0.082)   # x0 x1 z0 z1 top
LORD = (0.22, -0.30)                           # the Lord's altar centre
PLAT_R = 0.096                                 # the earth platform inside the trench
TRENCH = (0.100, 0.119, 0.130)                 # channel inner, channel outer, outer lip foot (radius)
STONE_R = 0.026                                # the twelve stones (3 x 2 x 2)
STONE_DX, STONE_DZ = 0.050, 0.044
ALTAR_TOP = 0.092                              # top of the twelve stones = the wood's base
JARS = ((0.455, -0.150), (0.505, -0.170), (0.475, -0.205), (0.530, -0.128))
SEAT = (0.46, 0.15)
SEAT_TOP = 0.036
OLIVES = (("olive1", (-0.545, -0.06), 0.9), ("olive2", (-0.035, -0.425), 1.0))
ROCKS = ((-0.565, 0.165, 0.030), (0.575, 0.090, 0.024), (-0.090, -0.300, 0.024), (0.555, -0.300, 0.028),
         (-0.470, -0.430, 0.032), (0.360, -0.420, 0.030))
SEA_X0 = 0.30                                  # the sea: x >= SEA_X0 behind the ridge line
CLOUD = (0.47, 0.34, -0.53)


# ============================================================================================ marks and paths
HEAD = {"elijah": 0.39, "ahab": 0.37, "farmer": 0.33, "baal1": 0.41, "baal2": 0.31}
G = 0.0
# label: (x, z, floor y, actor)    every ground mark of docs/elijah/storyboard/story.py
MARKS = {
    "E_PATH": (0.34, 0.04, G, "elijah"), "E_MEET": (0.10, -0.02, G, "elijah"), "E_MID": (0.02, -0.06, G, "elijah"),
    "E_SEAT": (SEAT[0], SEAT[1], G, "elijah"), "E_EAR": (0.24, -0.04, G, "elijah"),
    "STONES": (0.36, -0.20, G, "elijah"), "E_POINT": (0.06, -0.12, G, "elijah"),
    "PRAY": (0.09, -0.21, G, "elijah"), "E_S11": (0.34, -0.10, G, "elijah"), "E_RAIN": (0.32, -0.17, G, "elijah"),
    "E_ROW": (-0.04, 0.10, G, "elijah"),
    "AHAB": (-0.13, 0.02, G, "ahab"), "AHAB_KNEEL": (-0.14, -0.02, G, "ahab"), "AHAB_ROW": (-0.18, 0.10, G, "ahab"),
    "F_S01": (0.08, -0.02, G, "farmer"), "FARMER": (0.14, 0.05, G, "farmer"), "F_S05": (0.16, 0.08, G, "farmer"),
    "F_S07": (0.06, -0.04, G, "farmer"), "F_JARS": (0.40, -0.04, G, "farmer"), "F_POUR": (0.35, -0.22, G, "farmer"),
    "F_S09": (0.04, 0.02, G, "farmer"), "F_S11": (0.06, 0.02, G, "farmer"), "F_S12": (0.04, -0.02, G, "farmer"),
    "F_ROW": (0.10, 0.10, G, "farmer"),
    "B1": (-0.36, -0.06, G, "baal1"), "B1_HOP": (-0.44, -0.20, G, "baal1"), "B1_IN": (-0.33, -0.16, G, "baal1"),
    "B1_PEEK": (-0.28, 0.04, G, "baal1"), "B1_KNEEL": (-0.30, 0.04, G, "baal1"),
    "B2": (-0.20, -0.04, G, "baal2"), "B2_HOP": (-0.10, -0.20, G, "baal2"), "B2_IN": (-0.21, -0.16, G, "baal2"),
    "B2_PEEK": (-0.16, 0.08, G, "baal2"), "B2_KNEEL": (-0.20, 0.10, G, "baal2"),
}
PATHS = [   # story.py straight moves between consecutive marks of one actor
    ("S02 elijah", ["E_PATH", "E_MEET"]),
    ("S05 baal1", ["B1", "B1_HOP", "B1_IN", "B1"]),
    ("S05 baal2", ["B2", "B2_HOP", "B2_IN", "B2"]),
    ("S08 farmer", ["F_JARS", "F_POUR"]),
]
EXEMPT = {"E_SEAT": {"seatRock"}}   # contact mark: he sits on the rock
PROPOSED = {}
TERRAIN = {"ground", "path", "sea"}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()]
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring (DESIGN.md §3)
COLOURS = {
    "ground": "#D8B575", "path": "#E6CC94", "rock": "#B5A48C", "sea": "#4F8FB8",
    "stone": "#CDBF9F", "cloth": "#E58A3A", "wood": "#8A5A33", "gift": "#EBDDBA", "rope": "#A0763F",
    "lstone": "#9DA7AE", "earth": "#B98E5A", "trench": "#7A5A3A", "water": "#59A6D9", "jar": "#C2703F",
    "trunk": "#7E6A55", "leaf": "#8FA068", "cloud": "#E9EEF3",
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





# ============================================================================================ helpers
def ring(mb, c, r0, r1, h0, h1, reg, n=48, out=UP):
    """flat-ish annulus from radius r0 (height h0) to r1 (height h1) round c (x, z)"""
    for k in range(n):
        a0, a1 = TAU * k / n, TAU * (k + 1) / n
        p = [(c[0] + r0 * math.cos(a0), h0, c[1] + r0 * math.sin(a0)), (c[0] + r1 * math.cos(a0), h1, c[1] + r1 * math.sin(a0)),
             (c[0] + r1 * math.cos(a1), h1, c[1] + r1 * math.sin(a1)), (c[0] + r0 * math.cos(a1), h0, c[1] + r0 * math.sin(a1))]
        quad(mb, p, reg, out, smooth=True)


def disc(mb, c, r, h, reg, n=40):
    ngon_top(mb, [(c[0] + r * math.cos(TAU * k / n), c[1] + r * math.sin(TAU * k / n)) for k in range(n)], h, reg)


def logs(mb, cx, cz, h0, w, d, reg, r=0.0075, seed=0):
    """wood stacked crosswise: three logs along x, then three along z on top"""
    rng = random.Random(seed)
    for k in range(3):
        z = cz - d / 2 + d * (k + 0.5) / 3
        tube(mb, [(cx - w / 2, h0 + r, z + rng.uniform(-0.002, 0.002)), (cx + w / 2, h0 + r, z)], r, reg, seg=8)
    for k in range(3):
        x = cx - w / 2 + w * (k + 0.5) / 3
        tube(mb, [(x, h0 + 3 * r, cz - d / 2 - 0.004), (x + rng.uniform(-0.002, 0.002), h0 + 3 * r, cz + d / 2 + 0.004)],
             r, reg, seg=8)
    return h0 + 4 * r


def gift(mb, cx, h0, cz, seed=0.0):
    """the gift: a soft cream bundle (no animal) tied with two rope bands and a knot"""
    rx, rh, rz = 0.040, 0.022, 0.026
    lumpy(mb, (cx, h0 + rh, cz), rx, "gift", seg=16, rings=8, sh=rh / rx, sz=rz / rx, amp=0.06, seed=seed,
          flat_bottom=h0 + 0.001)
    mb.nr = True                                                         # rope: one wood texel (too thin to print)
    for dx in (-0.016, 0.016):
        f = math.sqrt(1 - (dx / rx) ** 2)
        pts = []
        for k in range(17):
            a = math.pi * k / 16
            pts.append((cx + dx, h0 + rh + (rh * f + 0.0012) * math.sin(a - math.pi / 2) * -1 if False else
                        h0 + rh - (rh * f + 0.0012) * math.cos(a), cz - (rz * f + 0.0012) * math.cos(a) * 0 + 0.0))
        pts = [(cx + dx, h0 + rh + (rh * f + 0.0012) * math.sin(a), cz + (rz * f + 0.0012) * math.cos(a))
               for a in np.linspace(math.radians(-10), math.radians(190), 17)]
        tube(mb, pts, 0.0028, "rope", seg=6)
    sphere(mb, (cx, h0 + 2 * rh + 0.002, cz), 0.0055, "rope", seg=8, rings=5)
    mb.nr = False


# ============================================================================================ Baal's altar
def build_baal(root):
    """`baalAltar`: a neat stone table (stone courses drawn), an orange cloth over the front; pivot at the altar top
    (the `zzz` and the camera aim there); `baalWood` and `baalGift` on top"""
    mb = MB()
    x0, x1, z0, z1, h = BAAL_BOX
    box(mb, x0, x1, 0.0, h - 0.010, z0, z1, "stone", skip=("bottom",))
    box(mb, x0 - 0.008, x1 + 0.008, h - 0.010, h, z0 - 0.008, z1 + 0.008, "stone", skip=("bottom",))   # top slab
    # the cloth: hangs over the front face, a V hem
    zc = z1 + 0.0008
    cx = (x0 + x1) / 2
    pts = [(x0 + 0.020, h - 0.010), (x1 - 0.020, h - 0.010), (x1 - 0.020, 0.030), (cx, 0.016), (x0 + 0.020, 0.030)]
    mb.fo([mb.v(x, y, zc) for x, y in pts], "cloth", (0, 0, 1))
    dec = DECOR.setdefault("baal", [])
    for y in (0.024, 0.048):                                           # stone courses at the sides of the cloth
        dec.append(((x0 + 0.002, y, z1 + 0.0004), (x0 + 0.018, y, z1 + 0.0004)))
        dec.append(((x1 - 0.018, y, z1 + 0.0004), (x1 - 0.002, y, z1 + 0.0004)))
    for x in (x0 + 0.010, x1 - 0.010):
        dec.append(((x, 0.024, z1 + 0.0004), (x, 0.048, z1 + 0.0004)))
    # a sun disc stitched on the cloth (detail line circle)
    r = 0.014; cy = 0.050
    for k in range(16):
        a0, a1 = TAU * k / 16, TAU * (k + 1) / 16
        dec.append(((cx + r * math.cos(a0), cy + r * math.sin(a0), zc + 0.0004), (cx + r * math.cos(a1), cy + r * math.sin(a1), zc + 0.0004)))
    ob = make_obj("baalAltar", mb, root, origin=(BAAL[0], h, BAAL[1]), smooth_angle=30)
    mw = MB()
    top = logs(mw, BAAL[0], BAAL[1], h, 0.120, 0.060, "wood", seed=3)
    wood = make_obj("baalWood", mw, root, origin=(BAAL[0], h, BAAL[1]), smooth_angle=50)
    mg = MB()
    gift(mg, BAAL[0], top, BAAL[1], seed=4.0)
    gf = make_obj("baalGift", mg, root, origin=(BAAL[0], top, BAAL[1]), smooth_angle=50)
    return ob, wood, gf, top


# ============================================================================================ the Lord's altar
def stone_centres():
    out = []
    for layer in range(2):
        for i in range(3):
            for j in range(2):
                out.append((LORD[0] + (i - 1) * STONE_DX + (0.004 if layer else 0.0),
                            0.006 + STONE_R * 0.85 * (1 + 2 * layer),
                            LORD[1] + (j - 0.5) * STONE_DZ))
    return out


def build_lord(root):
    """`lordAltar` (earth platform, pivot at the altar top), `oldStones` (the broken altar, hidden in S07),
    `lordStones` (12), `trench`, `trenchWater`, `lordWood`, `lordGift`"""
    mb = MB()
    disc(mb, LORD, PLAT_R, 0.006, "earth")
    ring(mb, LORD, PLAT_R, PLAT_R + 0.002, 0.006, 0.0035, "earth")
    alt = make_obj("lordAltar", mb, root, origin=(LORD[0], ALTAR_TOP, LORD[1]), smooth_angle=40)
    mo = MB()
    rng = random.Random(21)
    for k, (dx, dz, r) in enumerate(((-0.050, 0.020, 0.024), (-0.010, -0.025, 0.021), (0.040, 0.012, 0.023),
                                     (0.010, 0.035, 0.018), (0.060, -0.030, 0.019))):
        lumpy(mo, (LORD[0] + dx, 0.006 + r * 0.55, LORD[1] + dz), r, "lstone", seg=12, rings=6, sh=0.62,
              amp=0.16, seed=30 + k, flat_bottom=0.006)
    old = make_obj("oldStones", mo, root, origin=(LORD[0], 0.006, LORD[1]), smooth_angle=50)
    ms = MB()
    for k, c in enumerate(stone_centres()):
        lumpy(ms, c, STONE_R, "lstone", seg=14, rings=7, sh=0.86, sx=1.0, sz=0.88, amp=0.07, seed=50 + 1.7 * k)
    dec = DECOR.setdefault("lord", [])
    for k, (x, y, z) in enumerate(stone_centres()):                      # each stone's outline (front row, top row)
        front = z > LORD[1]
        top = y > 0.05
        for i in range(20):
            a0, a1 = TAU * i / 20, TAU * (i + 1) / 20
            rr = STONE_R * 0.92
            if front:
                zf = z + STONE_R * 0.88 * 0.9
                dec.append(((x + rr * math.cos(a0), y + rr * 0.86 * math.sin(a0), zf), (x + rr * math.cos(a1), y + rr * 0.86 * math.sin(a1), zf)))
            elif top:
                yt = y + STONE_R * 0.86 * 0.85
                dec.append(((x + rr * math.cos(a0), yt, z + rr * 0.88 * math.sin(a0)), (x + rr * math.cos(a1), yt, z + rr * 0.88 * math.sin(a1))))
    stones = make_obj("lordStones", ms, root, origin=(LORD[0], 0.006, LORD[1]), smooth_angle=55)
    mt = MB()
    ci, co, cf = TRENCH
    ring(mt, LORD, PLAT_R + 0.001, ci, 0.0060, 0.0030, "trench")                 # inner slope down
    ring(mt, LORD, ci, co, 0.0030, 0.0030, "trench")                              # the channel floor
    ring(mt, LORD, co, co + 0.004, 0.0030, 0.0085, "trench")                      # outer wall up
    ring(mt, LORD, co + 0.004, cf, 0.0085, 0.0022, "trench")                      # dug earth lip, down to the ground
    trench = make_obj("trench", mt, root, origin=(LORD[0], 0.003, LORD[1]), smooth_angle=60)
    mw2 = MB()
    ring(mw2, LORD, ci + 0.0005, co + 0.0015, 0.0052, 0.0052, "water")
    water = make_obj("trenchWater", mw2, root, origin=(LORD[0], 0.005, LORD[1]), smooth_angle=60)
    mwd = MB()
    top = logs(mwd, LORD[0], LORD[1], ALTAR_TOP - 0.004, 0.130, 0.072, "wood", seed=7)
    wood = make_obj("lordWood", mwd, root, origin=(LORD[0], ALTAR_TOP, LORD[1]), smooth_angle=50)
    mg = MB()
    gift(mg, LORD[0], top, LORD[1], seed=9.0)
    gf = make_obj("lordGift", mg, root, origin=(LORD[0], top, LORD[1]), smooth_angle=50)
    return alt, old, stones, trench, water, wood, gf


JAR_SHIFT = 0.10


JAR_GRID = ((-0.034, 0.0), (0.034, 0.0), (-0.034, 0.088), (0.034, 0.088))   # drawn as a 2 x 2 still life, apart


def build_jars(root):
    """`jars`: four tall clay water jars with two little handles; on the sheet each jar is drawn on its own (a 2 x 2
    grid, gaps between them) so a child can colour every jar"""
    mb = MB()
    for k, (px, pz) in enumerate(JARS):
        s = (1.0, 0.92, 1.06, 0.88)[k]
        i0 = len(mb.V)
        prof = [(0.0, 0.0), (0.014 * s, 0.0), (0.022 * s, 0.020 * s), (0.023 * s, 0.034 * s), (0.016 * s, 0.054 * s),
                (0.010 * s, 0.062 * s), (0.013 * s, 0.068 * s), (0.0, 0.066 * s)]
        lathe(mb, prof, "jar", C=(px, 0.0, pz), seg=14)
        mb.nr = True
        for sd in (-1, 1):
            tube(mb, [(px + sd * 0.011 * s, 0.060 * s, pz), (px + sd * 0.022 * s, 0.056 * s, pz),
                      (px + sd * 0.020 * s, 0.040 * s, pz)], 0.0028, "jar", seg=6)
        mb.nr = False
        gx, gh = JAR_GRID[k]
        mb.remap((px, 0.0, pz), (gx, gh, 0.0), i0=i0)
    dec = DECOR.setdefault("jars", [])
    for k, (px, pz) in enumerate(JARS):                                 # a painted band on each jar
        s = (1.0, 0.92, 1.06, 0.88)[k]
        r = 0.0232 * s; y = 0.030 * s
        gx, gh = JAR_GRID[k]
        for i in range(10):
            a0, a1 = math.pi * i / 10, math.pi * (i + 1) / 10
            dec.append(((gx + r * math.cos(a0), gh + y, r * math.sin(a0)),
                        (gx + r * math.cos(a1), gh + y, r * math.sin(a1))))
    return make_obj("jars", mb, root, origin=(JARS[0][0], 0.0, JARS[0][1]), smooth_angle=50)


# ============================================================================================ ridge, sea, olives, rocks
def ridge_blobs():
    out = []
    rng = random.Random(5)
    x = -0.60
    k = 0
    while x < SEA_X0 + 0.02:
        r = rng.uniform(0.060, 0.085) * (0.75 if x > 0.15 else 1.0)
        h = r * rng.uniform(0.9, 1.5) * (0.6 if x > 0.18 else 1.0)
        out.append(((x, h * 0.45, -0.535 + rng.uniform(-0.015, 0.015)), r, h / r, 60 + k))
        x += r * 1.15; k += 1
    return out


def build_ridge(root):
    """`ridge`: lumpy rock humps along the back, lower toward the sea (all behind z -0.45)"""
    mb = MB()
    for c, r, sh, seed in ridge_blobs():
        lumpy(mb, c, r, "rock", seg=14, rings=7, sh=sh * 0.75, sz=0.62, amp=0.18, seed=seed, flat_bottom=0.001)
    dec = DECOR.setdefault("ground", [])
    return make_obj("ridge", mb, root, origin=(-0.15, 0.0, -0.535), smooth_angle=50)


def build_olive(root, name, c, s):
    """a dry olive tree: a twisted short trunk forking into two, grey-green leaf clumps"""
    mb = MB()
    x, z = c
    tube(mb, [(x, 0.0, z), (x + 0.010 * s, 0.06 * s, z + 0.004), (x - 0.006 * s, 0.13 * s, z), (x + 0.004 * s, 0.17 * s, z)],
         [0.026 * s, 0.021 * s, 0.018 * s, 0.014 * s], "trunk", seg=10)
    for sd in (-1, 1):
        tube(mb, [(x + 0.004 * s, 0.16 * s, z), (x + sd * 0.045 * s, 0.22 * s, z - 0.006), (x + sd * 0.060 * s, 0.25 * s, z - 0.01)],
             [0.013 * s, 0.010 * s, 0.008 * s], "trunk", seg=8)
    for k, (dx, dy, dz, r) in enumerate(((-0.055, 0.265, -0.010, 0.055), (0.058, 0.270, -0.012, 0.055),
                                          (0.0, 0.300, -0.020, 0.060), (0.0, 0.250, 0.020, 0.040))):
        lumpy(mb, (x + dx * s, dy * s, z + dz * s), r * s, "leaf", seg=14, rings=8, sh=0.72, amp=0.20, seed=70 + 3 * k + s)
    return make_obj(name, mb, root, origin=(x, 0.0, z), smooth_angle=55)


def build_rocks(root):
    mb = MB()
    for k, (x, z, r) in enumerate(ROCKS):
        lumpy(mb, (x, r * 0.35, z), r, "rock", seg=12, rings=6, sh=0.70, amp=0.18, seed=90 + k, flat_bottom=0.001)
    return make_obj("rocks", mb, root, origin=(ROCKS[0][0], 0.0, ROCKS[0][1]), smooth_angle=50)


def build_seat(root):
    mb = MB()
    # set toward his front (he faces Baal's altar, up-left) and a little smaller, so the hair cloak hanging behind
    # him drapes past the rock's back instead of through it
    lumpy(mb, (SEAT[0] - 0.007, SEAT_TOP - 0.021, SEAT[1] - 0.009), 0.032, "rock", seg=14, rings=7, sh=0.68, sz=0.80,
          amp=0.08, seed=97, flat_bottom=0.001)
    return make_obj("seatRock", mb, root, origin=(SEAT[0], 0.0, SEAT[1]), smooth_angle=50)


def build_cloud(root):
    mb = MB()
    cx, cy, cz = CLOUD
    for k, (dx, dy, r) in enumerate(((0.0, 0.0, 0.045), (-0.045, -0.010, 0.032), (0.046, -0.008, 0.034),
                                      (0.020, 0.020, 0.030), (-0.020, 0.016, 0.028))):
        lumpy(mb, (cx + dx, cy + dy, cz), r, "cloud", seg=14, rings=8, sh=0.78, sz=0.7, amp=0.10, seed=110 + k)
    return make_obj("cloud", mb, root, origin=CLOUD, smooth_angle=60)


# ============================================================================================ ground, path, sea
def path_poly():
    cl = catmull([(0.66, 0.08), (0.52, 0.06), (0.34, 0.035), (0.20, 0.005), (0.08, -0.03), (-0.02, -0.07)], 0.012)
    return strip_poly(cl, 0.135, 0.095)


def sea_poly():
    pts = [(SEA_X0, -0.5875)]
    for k in range(13):
        x = SEA_X0 + (0.60 - SEA_X0) * k / 12
        pts.append((x, -0.470 - 0.012 * math.sin(k * 1.3) - (0.02 if k < 2 else 0.0)))
    pts.append((0.60, -0.5875))
    return np.array(pts[::-1])


def _circle(c, r, n=24):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def _rect(x0, x1, z0, z1):
    return np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)])


FOOT = [_rect(BAAL_BOX[0], BAAL_BOX[1], BAAL_BOX[2], BAAL_BOX[3])] + [_circle(p, 0.014) for p in JARS]


def land_h(x, z, reg):
    base = {"path": 0.0026, "ground": 0.0020, "sea": 0.0030}[reg]
    return base + (0.0004 * (nz(x * 7, z * 7) - 0.5) if reg != "sea" else 0.0)


def cracks():
    """dry cracks on the ground: zigzag detail lines (plan), kept off the path, the altars and the sea"""
    rng = random.Random(13)
    pp, sp = path_poly(), sea_poly()
    out = []
    tries = 0
    while len(out) < 120 and tries < 4000:
        tries += 1
        x, z = rng.uniform(-0.58, 0.58), rng.uniform(-0.45, 0.19)
        bad = in_poly((x, z), pp) or in_poly((x, z), sp) or math.dist((x, z), LORD) < 0.16 or \
            (BAAL_BOX[0] - 0.03 < x < BAAL_BOX[1] + 0.03 and BAAL_BOX[2] - 0.03 < z < BAAL_BOX[3] + 0.03)
        if bad:
            continue
        a = rng.uniform(0, TAU)
        p = (x, z)
        for s in range(rng.randint(3, 5)):
            a += rng.uniform(-0.9, 0.9)
            L = rng.uniform(0.012, 0.022)
            q = (p[0] + L * math.cos(a), p[1] + L * math.sin(a))
            if in_poly(q, pp) or in_poly(q, sp) or not (-0.59 < q[0] < 0.59 and -0.46 < q[1] < 0.20):
                break
            out.append(((p[0], 0.0026, p[1]), (q[0], 0.0026, q[1])))
            if s == 1 and rng.random() < 0.5:                           # a little branch
                b = a + rng.choice((-1, 1)) * rng.uniform(0.8, 1.3)
                out.append(((q[0], 0.0026, q[1]), (q[0] + 0.012 * math.cos(b), 0.0026, q[1] + 0.012 * math.sin(b))))
            p = q
    return out


def build_ground(root):
    """`ground`, `path` and `sea` from one constrained triangulation of the floor (footprints left out); cracks and
    little waves drawn"""
    pp, sp = path_poly(), sea_poly()
    outlines = [_resample(np.array([(FLOOR[0], FLOOR[3]), (FLOOR[1], FLOOR[3]), (FLOOR[1], FLOOR[2]),
                                    (FLOOR[0], FLOOR[2])]), 0.02)]
    outlines += [_resample(p, 0.015) for p in FOOT] + [_resample(pp, 0.010), _resample(sp, 0.010)]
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
        if in_poly(c, sp):
            return "sea"
        if in_poly(c, pp) and FLOOR[0] < c[0] < FLOOR[1] and c[1] > FLOOR[2]:
            return "path"
        return "ground"
    mbs = {k: MB() for k in ("path", "ground", "sea")}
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
    dec = DECOR.setdefault("ground", [])
    dec += cracks()
    path = make_obj("path", mbs["path"], root, origin=(0.30, 0.0, 0.02), smooth_angle=35)
    sea = make_obj("sea", mbs["sea"], root, origin=(0.45, 0.003, -0.53), smooth_angle=35)
    ground = make_obj("ground", mbs["ground"], root, smooth_angle=35)
    return path, ground, sea


# ============================================================================================ drawings / UV
def _chars_proposal():
    return {"ahab": {"sheetX": -0.32, "sheetY": 0.015, "height": 0.37, "box": [-0.4564, 0.0193, -0.1836, 0.394]},
            "elijah": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.39, "box": [-0.1412, 0.0194, 0.1412, 0.405]},
            "farmer": {"sheetX": 0.32, "sheetY": 0.015, "height": 0.33, "box": [0.1901, 0.0188, 0.4499, 0.3433]}}


def _chars():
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
    "lord":   dict(P_OBL(0.0, 0.55), scale=0.555, cx=0.247, y0=0.428, decorOnly=["lstone", "wood", "gift", "trench"],
                   members=["lordAltar", "lordStones", "trench", "lordWood", "lordGift"]),
    "jars":   dict(P_FRONT(), scale=0.62, cx=-0.097, y0=0.440, decorOnly=["jar"], members=["jars"]),
    "baal":   dict(P_OBL(0.0, 0.50), scale=0.665, cx=-0.3425, y0=0.440, decorOnly=["stone", "cloth", "wood", "gift"],
                   members=["baalAltar", "baalWood", "baalGift"]),
    "olive":  dict(P_FRONT(), scale=0.74, cx=-0.335, y0=0.780, decorOnly=["trunk", "leaf"], members=["olive1"]),
    "ground": dict(P_PLAN(), scale=2.35, cx=0.180, y0=0.868, decorOnly=["ground", "path", "sea", "rock"],
                   members=["ground", "path", "sea", "ridge", "rocks", "seatRock"]),
}
TEMPLATES = {}
CONSTS = {"oldStones": {"lstone": ("lord", "lstone")}, "baalGift": {"rope": ("baal", "wood")},
          "lordGift": {"rope": ("lord", "wood")}, "trenchWater": {"water": ("ground", "sea")},
          "olive2": {"trunk": ("olive", "trunk"), "leaf": ("olive", "leaf")},
          "cloud": {"cloud": ("lord", "gift")}, "jars": {"jar": ("jars", "jar")}}
# hidden props of the Characters role take their colour from these printed regions (CONTRACT §3)
PROP_ANCHORS = {"farmer/jug": ("jars", "jar")}
RS = [1]
ORDER = ["ground", "path", "sea", "ridge", "baalAltar", "baalWood", "baalGift", "lordAltar", "oldStones", "lordStones",
         "trench", "trenchWater", "lordWood", "lordGift", "jars", "seatRock", "olive1", "olive2", "rocks", "cloud"]
HIDDEN = ["lordStones", "trench", "trenchWater", "lordWood", "lordGift", "cloud"]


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
                       "written by pipeline/el_carmel.py", "size": [W, H], "scale": 2, "ids": ids, "constUV": const},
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
    info = {"lordAltar": [LORD[0], ALTAR_TOP, LORD[1]], "trench": list(TRENCH), "seatTop": SEAT_TOP}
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
            k = "%s:%s" % key                     # several objects share a region (rocks, ridge, seat): keep the best
            out[k] = max(out.get(k, 0.0), round(float((2 * r - 4.5) / 150 * 25.4), 1))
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
    root = link(bpy.data.objects.new("carmel", None))
    objs = {}
    objs["path"], objs["ground"], objs["sea"] = build_ground(root)
    objs["ridge"] = build_ridge(root)
    objs["baalAltar"], objs["baalWood"], objs["baalGift"], _ = build_baal(root)
    (objs["lordAltar"], objs["oldStones"], objs["lordStones"], objs["trench"], objs["trenchWater"], objs["lordWood"],
     objs["lordGift"]) = build_lord(root)
    objs["jars"] = build_jars(root)
    objs["seatRock"] = build_seat(root)
    for name, c, s in OLIVES:
        objs[name] = build_olive(root, name, c, s)
    objs["rocks"] = build_rocks(root)
    objs["cloud"] = build_cloud(root)
    bpy.context.view_layer.update()
    tmp = {}
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("CARMEL_TRIS", total, json.dumps(tris))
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


TITLE = {"hanzi": "火从天降", "pinyin": "huǒ cóng tiān jiàng", "english": "Elijah and the Fire from Heaven", "box": 78, "gap": 44,
         "cy": 106, "label": "DoodLive · 涂上颜色，再用手机扫一扫",
         "note": "tools/story/sheet_elijah.py title-search 2026-11-30: worst NCC 0.469 (joseph-A4)"}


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
                                                            "列王纪上 18 · 1 Kings 18"],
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
        "generatedBy": "pipeline/el_carmel.py", "doc": "docs/elijah/SET.md",
        "contract": "docs/elijah/CONTRACT.md §6", "root": "carmel",
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": {n: [round(c, 4) for c in D(objs[n].matrix_world.translation)] for n in ORDER},
        "altar": {"lord": [LORD[0], ALTAR_TOP, LORD[1]], "baal": [BAAL[0], BAAL_BOX[4], BAAL[1]], "trench": list(TRENCH),
                  "seatRock": [SEAT[0], SEAT_TOP, SEAT[1]],
                  "note": "lordAltar / baalAltar pivots sit on the altar tops (fx and camera aim there)"},
        "footprints": {
            "floor": [FLOOR[0], FLOOR[2], FLOOR[1], FLOOR[3]],
            "baalAltar": list(BAAL_BOX), "lordPlatformR": PLAT_R, "jars": [list(p) for p in JARS],
            "olives": {n: list(c) for n, c, _ in OLIVES}, "rocks": [list(r) for r in ROCKS], "seaX0": SEA_X0,
            "cloud": list(CLOUD)},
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
    save_png(line, os.path.join(WORK, "carmel_drawings_lineart.png"))
    save_png(demo, os.path.join(WORK, "carmel_drawings_demo.png"))
    tex = np.where(mask[..., None], grain, 0.0); got = mask.copy()
    for _ in range(10):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = shift(got, dy, dx); sv = shift(tex, dy, dx)
            take = sm & ~got
            tex[take] = sv[take]; got |= take
    tex[~got] = 1.0
    return tex, demo





# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "eCloak": "#8A6440", "eTunic": "#E8DCC0", "aRobe": "#9C2F3F", "gold": "#E2B13C",
          "fTunic": "#6E8DB0", "hat": "#D9BE7A", "bRobe": "#E58A3A", "bHat": "#F2C84B", "hairD": "#3E2A1E", "hairW": "#E8E4DC"}
PV_SPEC = {"elijah": (0.39, "eTunic", "eCloak", "hairD"), "ahab": (0.37, "aRobe", "aRobe", "gold"),
           "farmer": (0.33, "fTunic", "fTunic", "hat"), "baal1": (0.41, "bRobe", "bRobe", "bHat"),
           "baal2": (0.31, "bRobe", "bRobe", "bHat")}


def mannequins(layout):
    """preview stand-ins only (not shipped): simple figures in the demo colours at the actors' marks.
    layout: who -> (x, z, y, face (dx, dz), pose); pose '' standing, 'branch' seated astride (base = branch top)"""
    for k, v in PV_COL.items():
        if k not in REGION_MATS:
            REGION_MATS[k] = flat_mat("pvm_" + k, v, 0.6)
    for who, (x, z, y, fc, pose) in layout.items():
        mb = MB()
        H, body, top, hair = PV_SPEC[who]
        if pose == "sit":                          # seated on a low rock: hips at 0.04, legs forward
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
    img = save_png(STATE["tex"], os.path.join(WORK, "carmel_preview_texture.png")); img.pack()
    pmat = tex_mat("pv_set", img)
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
    sheet = save_png(STATE["demo"], os.path.join(WORK, "carmel_preview_sheet.png")); sheet.pack()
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
    hid = ["lordStones", "trench", "trenchWater", "lordWood", "lordGift", "cloud"]
    for n in hid:
        show(n, False)
    cast({})
    phone = ((0.0, 1.30, 1.55), (0.0, 0.08, -0.20), 50, (720, 1280))
    shoot("carmel_preview_phone_set", *phone)
    cast({"elijah": (0.02, -0.06, 0.0, toward((0.02, -0.06), (0.14, 0.05)), ""),
          "ahab": (-0.13, 0.02, 0.0, toward((-0.13, 0.02), (0.02, -0.06)), ""),
          "farmer": (0.14, 0.05, 0.0, toward((0.14, 0.05), (0.02, -0.06)), ""),
          "baal1": (-0.36, -0.06, 0.0, toward((-0.36, -0.06), (0.02, -0.06)), ""),
          "baal2": (-0.20, -0.04, 0.0, toward((-0.20, -0.04), (0.02, -0.06)), "")})
    shoot("carmel_preview_phone", *phone)
    phone_shot("pv_s03_choose", (0.02, 0.20, -0.06), 0.72, 0.25, 0)
    cast({"elijah": (0.46, 0.15, 0.04, toward((0.46, 0.15), (-0.27, -0.30)), "sit"),
          "baal1": (-0.44, -0.20, 0.0, toward((-0.44, -0.20), (-0.27, -0.30)), ""),
          "baal2": (-0.10, -0.20, 0.0, toward((-0.10, -0.20), (-0.27, -0.30)), ""),
          "farmer": (0.16, 0.08, 0.0, toward((0.16, 0.08), (-0.27, -0.30)), "")})
    phone_shot("pv_s05_baal", (-0.27, 0.12, -0.30), 0.70, 0.26, 20)
    for n in hid[:-2]:
        show(n, True)
    show("lordGift", True)
    cast({"elijah": (0.06, -0.12, 0.0, toward((0.06, -0.12), (0.22, -0.15)), ""),
          "farmer": (0.35, -0.22, 0.0, toward((0.35, -0.22), (0.22, -0.30)), ""),
          "baal1": (-0.28, 0.04, 0.0, toward((-0.28, 0.04), (0.22, -0.30)), ""),
          "baal2": (-0.16, 0.08, 0.0, toward((-0.16, 0.08), (0.22, -0.30)), "")})
    objs["oldStones"].hide_render = True
    phone_shot("pv_s08_water", (0.22, 0.09, -0.30), 0.62, 0.24, 15)
    cast({"elijah": (0.09, -0.21, 0.0, toward((0.09, -0.21), (0.22, -0.30)), ""),
          "farmer": (0.04, 0.02, 0.0, toward((0.04, 0.02), (0.22, -0.30)), ""),
          "baal1": (-0.28, 0.04, 0.0, toward((-0.28, 0.04), (0.22, -0.30)), ""),
          "baal2": (-0.16, 0.08, 0.0, toward((-0.16, 0.08), (0.22, -0.30)), "")})
    phone_shot("pv_s10_fire", (0.22, 0.092, -0.30), 0.86, 0.32, 0)
    cast({})
    shoot("carmel_preview_altar", (0.22, 0.30, 0.25), (0.22, 0.06, -0.30), 34, (1200, 900))
    show("trenchWater", False); show("lordGift", False); show("lordWood", False); show("cloud", True)
    cast({"elijah": (0.32, -0.17, 0.04, toward((0.32, -0.17), (0.45, -0.53)), "sit")})
    phone_shot("pv_s12_rain", (0.10, 0.20, -0.20), 0.80, 0.28, -10)
    show("trenchWater", True); show("lordGift", True); show("lordWood", True)
    cast({})
    shoot("carmel_preview_front", (0.0, 0.32, 2.3), (0.0, 0.20, -0.25), 22, (1600, 1000))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.64); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(SETDIR, "carmel_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = ["carmel"] + ORDER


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
