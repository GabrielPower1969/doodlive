"""Blender (headless): The Tower of Babel story pack, the set -> assets/babel/model/shinar.glb

One tabletop page, one place: the plain of Shinar (docs/babel/CONTRACT.md §6, DESIGN.md §2).
Back centre = the `tower`, a stepped brick tower in four tiers that are separate nodes so the play can pop them in one
by one (`towerBase`, `tower2`, `tower3`, `tower4`) and an unfinished `scaffold` on top (ragged walls, wooden poles).
Back left = the domed brick `kiln` (fire in its mouth) with `brickYard` (rows of mud bricks drying in front of it) and a
brick stack (`bricks`); left of centre the low brick `platform` where the chief builder makes his speech. Back right =
the `tarPit` (with a pot), the `tents` (two striped tents) and a second brick stack (`bricks2`). Front right = a `palm`.
The rest of the floor is `ground` with the `road` (the travellers' track from the right edge). Back edge: `hills`.
Contract: docs/babel/CONTRACT.md §6. Nodes, measured clearances, deviations: docs/babel/SET.md.

Built from pipeline/sa_damascus.py (Saul Sees the Light!): the mesh builder, the drawing / UV machinery, the face fixes,
the clearance check, the sheet composition and the preview are that file's, copied; the pieces, the layout, the
marks, the drawings and the preview shots are new.

Coordinates. Design / glTF (x, h, z): art-width units, page = XZ plane at h = 0, +z toward the viewer, +x right,
z = 0 at the art rectangle's bottom edge. In Blender (Z up) a design point (x, h, z) is (X, Y, Z) = (x, -z, h);
export_yup turns that back into glTF (x, h, z). Scale: an adult (0.37) is 1.75 m, so 1 unit = 4.7 m; the tower as
far as it gets (0.555) is about 26 m, a bricks 0.050 x 0.024 = 23 x 11 cm.

UV0 (every mesh, one material `bb_page` = the scanned art rectangle): each piece belongs to one *drawing* on the
colouring sheet, a linear view a = A.P, b = B.P (depth D.P) of its drawing model P, and
u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227.

Modes (run from the repo root, one Blender at a time):
  nice -n 10 blender -b --factory-startup --python-exit-code 1 --python pipeline/bb_shinar.py -- all
  (build | check | preview | verify | all). Work files go to $BB_WORK/set (default /tmp/babel_work/set).
"""
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "all"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = os.path.join(ROOT, "assets/babel/model")
GLB = os.path.join(MODEL, "shinar.glb")
BLEND = os.path.join(MODEL, "shinar.blend")
DESIGN_JSON = os.path.join(ROOT, "assets/babel/design.json")
ENV = "BB_"
WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/babel_work"), "set")
PAGE_MATERIAL = "bb_page"
for d in (MODEL, WORK):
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
BACK_Z = (-0.5875, -0.5845)                    # the back-edge relief (hills)
TOWER_C = (0.0, -0.43)
# tiers: half width (x), half depth (z), bottom, top
TIERS = (("towerBase", 0.180, 0.145, 0.000, 0.110, "tier1"), ("tower2", 0.140, 0.115, 0.110, 0.220, "tier2"),
         ("tower3", 0.104, 0.090, 0.220, 0.330, "tier3"), ("tower4", 0.070, 0.064, 0.330, 0.440, "tier4"))
TOWER_FRONT = TOWER_C[1] + TIERS[0][2]         # -0.285
STAIR = (-0.040, 0.040, TOWER_FRONT, TOWER_FRONT + 0.048)   # x0 x1 z0 z1: four steps up to the base top
SCAF_TOP = 0.555
KILN_C, KILN_R, KILN_H = (-0.47, -0.43), 0.075, 0.125
PLATFORM = (-0.40, -0.27, -0.26, -0.17, 0.055)  # x0 x1 z0 z1 top
PLAT_Y = PLATFORM[4]
YARD = (-0.585, -0.375, -0.335, -0.285)        # x0 x1 z0 z1 of the drying bricks (flat, h 0.008)
STACK1 = (-0.335, -0.245, -0.505, -0.445, 0.066)
STACK2 = (0.230, 0.300, -0.565, -0.505, 0.072)
TAR_C, TAR_R = (0.37, -0.40), 0.072
TENTS = (((0.505, -0.50), 0.072, 0.150), ((0.535, -0.31), 0.060, 0.125))
PALM = (0.58, 0.16)


# ============================================================================================ marks and paths
HEAD = {"boss": 0.37, "brick": 0.33, "strong": 0.39, "mixer": 0.35, "lanky": 0.41, "stocky": 0.30}
G = 0.0
# label: (x, z, floor y, actor)    every mark of docs/babel/storyboard/story.py
MARKS = {
    "S01 boss in": (0.36, 0.02, G, "boss"), "S01 boss stop": (0.10, -0.02, G, "boss"),
    "S01 brick in": (0.46, 0.08, G, "brick"), "S01 brick stop": (0.22, 0.06, G, "brick"),
    "S01 strong in": (0.50, -0.06, G, "strong"), "S01 strong stop": (0.34, -0.06, G, "strong"),
    "KILN_FRONT": (-0.47, -0.23, G, "brick"), "S02 strong": (-0.26, -0.08, G, "strong"),
    "TAR_FRONT": (0.38, -0.26, G, "mixer"),
    "PLAT": (-0.335, -0.215, PLAT_Y, "boss"),
    "C_BRICK": (-0.16, -0.04, G, "brick"), "C_STRONG": (-0.04, -0.10, G, "strong"),
    "C_LANKY": (0.08, -0.03, G, "lanky"), "C_STOCKY": (0.19, -0.09, G, "stocky"), "C_MIXER": (0.31, -0.03, G, "mixer"),
    "S04 lanky a": (-0.42, -0.08, G, "lanky"), "S04 lanky b": (-0.22, -0.10, G, "lanky"),
    "S04 lanky c": (-0.08, -0.17, G, "lanky"),
    "S04 stocky a": (0.34, -0.12, G, "stocky"), "S04 stocky b": (0.20, -0.15, G, "stocky"),
    "S04 stocky c": (0.08, -0.17, G, "stocky"),
    "S05 strut a": (-0.18, -0.12, G, "boss"), "S05 strut b": (0.14, -0.12, G, "boss"),
    "S05 strut c": (-0.04, -0.12, G, "boss"),
    "S06 lanky a": (-0.30, -0.08, G, "lanky"), "S06 lanky b": (-0.10, -0.17, G, "lanky"),
    "S06 stocky": (0.14, -0.15, G, "stocky"),
    "M_BOSS": (0.0, -0.10, G, "boss"), "M_LANKY": (-0.16, -0.06, G, "lanky"), "M_STOCKY": (0.16, -0.05, G, "stocky"),
    "M_MIXER": (0.29, 0.01, G, "mixer"), "M_STRONG": (-0.30, 0.00, G, "strong"), "M_BRICK": (0.42, 0.06, G, "brick"),
    "TOWER_FOOT": (0.0, -0.17, G, "boss"), "S09 lanky": (-0.24, -0.10, G, "lanky"),
    "S09 stocky": (0.22, -0.10, G, "stocky"),
    "S11 lanky b": (-0.36, -0.10, G, "lanky"), "S11 lanky c": (-0.60, -0.10, G, "lanky"),
    "S11 stocky b": (0.30, 0.12, G, "stocky"), "S11 stocky c": (0.50, 0.10, G, "stocky"),
    "S11 strong b": (-0.48, 0.12, G, "strong"), "S11 brick": (0.06, 0.10, G, "brick"),
    "S11 mixer": (0.36, -0.14, G, "mixer"),
    "S12 boss": (-0.06, -0.10, G, "boss"), "S12 brick": (0.08, -0.10, G, "brick"),
    "ROW boss": (-0.20, 0.10, G, "boss"), "ROW brick": (-0.08, 0.10, G, "brick"), "ROW strong": (0.04, 0.10, G, "strong"),
    "ROW mixer": (0.16, 0.10, G, "mixer"), "ROW lanky": (0.28, 0.10, G, "lanky"), "ROW stocky": (0.40, 0.10, G, "stocky"),
}
PATHS = [   # story.py straight moves between consecutive marks of one actor (legs inside the page)
    ("S01 boss", ["S01 boss in", "S01 boss stop"]),
    ("S01 brick", ["S01 brick in", "S01 brick stop"]),
    ("S01 strong", ["S01 strong in", "S01 strong stop"]),
    ("S04 lanky", ["S04 lanky a", "S04 lanky b", "S04 lanky c"]),
    ("S04 stocky", ["S04 stocky a", "S04 stocky b", "S04 stocky c"]),
    ("S05 boss", ["S05 strut a", "S05 strut b", "S05 strut c"]),
    ("S06 lanky", ["S06 lanky a", "S06 lanky b"]),
    ("S11 lanky", ["M_LANKY", "S11 lanky b", "S11 lanky c"]),
    ("S11 stocky", ["M_STOCKY", "S11 stocky b", "S11 stocky c"]),
    ("S11 strong", ["M_STRONG", "S11 strong b"]),
]
PROPOSED = {}
TERRAIN = {"ground", "road", "brickYard"}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()]
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring (DESIGN.md §3)
COLOURS = {
    "tier1": "#D9A066", "tier2": "#E3B47A", "tier3": "#C98D5A", "tier4": "#E8C48E", "stair": "#B8784A",
    "doorway": "#3A2E2A", "wood": "#8A5A32", "kiln": "#C27048", "fire": "#F29A2E", "brick": "#C47A48",
    "platform": "#B98A5E", "rim": "#A8988A", "tar": "#2E2A2C", "jar": "#C46A3E", "tent": "#EADBB8",
    "stripe": "#B5523A", "ground": "#DCC79A", "road": "#E9CF96", "hills": "#C2B07A", "leaf": "#6E9A48",
    "sky": "#BFD8EA",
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




# ============================================================================================ the tower
def _courses(dec, x0, x1, h0, h1, z, step=0.055, joints=True, jstep=0.09):
    """brick courses (horizontal lines) and staggered joints drawn on a front face (z = const)"""
    zf = z + 0.0004
    ys = list(np.arange(h0 + step, h1 - 0.004, step))
    for y in ys:
        dec.append(((x0 + 0.002, y, zf), (x1 - 0.002, y, zf)))
    if not joints:
        return
    edges = [h0] + ys + [h1]
    for k in range(len(edges) - 1):
        off = 0.0 if k % 2 else 0.5
        xs = np.arange(x0 + (off + 0.5) * jstep, x1 - 0.020, jstep)
        for x in xs:
            dec.append(((x, edges[k] + 0.002, zf), (x, edges[k + 1] - 0.002, zf)))


def _top_courses(dec, x0, x1, z0, z1, h, step=0.030):
    """a few lines on a tier's top (seen in the oblique drawing)"""
    for z in np.arange(z0 + step, z1 - 0.008, step):
        dec.append(((x0 + 0.004, h + 0.0004, z), (x1 - 0.004, h + 0.0004, z)))


def build_tower(root):
    """`towerBase` `tower2` `tower3` `tower4` (stepped brick tiers, each its own node, origin at its top centre) and
    `scaffold` (the unfinished top: ragged low walls, four wooden poles, cross bars, a small brick pile)"""
    cx, cz = TOWER_C
    out = {}
    dec = DECOR.setdefault("tower", [])
    for i, (name, hx, hz, h0, h1, reg) in enumerate(TIERS):
        mb = MB()
        box(mb, cx - hx, cx + hx, h0, h1, cz - hz, cz + hz, reg, skip=("bottom", "back"))
        _courses(dec, cx - hx, cx + hx, h0, h1, cz + hz)
        dec.append(((cx - hx, h1, cz + hz + 0.0004), (cx + hx, h1, cz + hz + 0.0004)))   # front-top edge
        nxt = TIERS[i + 1] if i + 1 < len(TIERS) else None
        if name == "towerBase":                                         # four steps up the front
            sx0, sx1, sz0, sz1 = STAIR
            mb.nr = True                                                # one tier1 texel (steps too small to colour)
            for k in range(4):
                zf = sz1 - k * (sz1 - sz0) / 4
                box(mb, sx0, sx1, 0.0, h1 * (k + 1) / 4, sz0, zf, "stair", skip=("bottom", "back"))
            mb.nr = False
        if name == "tower2":                                            # an arched doorway above the stair
            zf = cz + hz + 0.0006
            pts = [(-0.022, h0 + 0.004), (0.022, h0 + 0.004), (0.022, h0 + 0.045)]
            pts += [(0.022 * math.cos(a), h0 + 0.045 + 0.022 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]]
            pts += [(-0.022, h0 + 0.045)]
            mb.fo([mb.v(cx + x, y, zf) for x, y in pts], "doorway", (0, 0, 1))
        if name in ("tower3", "tower4"):                                # small dark windows
            zf = cz + hz + 0.0006
            for wx in ((-0.05, 0.05) if name == "tower3" else (0.0,)):
                quad(mb, [(cx + wx - 0.011, h0 + 0.030, zf), (cx + wx + 0.011, h0 + 0.030, zf),
                          (cx + wx + 0.011, h0 + 0.060, zf), (cx + wx - 0.011, h0 + 0.060, zf)], "doorway", (0, 0, 1))
        out[name] = make_obj(name, mb, root, origin=(cx, h1, cz), smooth_angle=30)
    # the unfinished top
    mb = MB()
    h0 = TIERS[-1][4]
    rng = random.Random(5)
    s = 0.046
    for (x0, x1, z0, z1) in ((-s, s, s - 0.010, s), (-s, s, -s, -s + 0.010), (-s, -s + 0.010, -s, s), (s - 0.010, s, -s, s)):
        n = 4
        for k in range(n):
            a0 = x0 + (x1 - x0) * k / n if x1 - x0 > 0.02 else x0
            a1 = x0 + (x1 - x0) * (k + 1) / n if x1 - x0 > 0.02 else x1
            b0 = z0 + (z1 - z0) * k / n if z1 - z0 > 0.02 else z0
            b1 = z0 + (z1 - z0) * (k + 1) / n if z1 - z0 > 0.02 else z1
            top = h0 + rng.choice((0.012, 0.022, 0.032, 0.040))
            box(mb, cx + a0, cx + a1, h0, top, cz + b0, cz + b1, "tier4", skip=("bottom",))
    mb.nr = True                                                        # poles: one wood texel (too thin to colour)
    for px, pz in ((-s - 0.006, s + 0.006), (s + 0.006, s + 0.006), (-s - 0.006, -s - 0.006), (s + 0.006, -s - 0.006)):
        tube(mb, [(cx + px, h0, cz + pz), (cx + px, SCAF_TOP, cz + pz)], 0.0045, "wood", seg=6)
    for y in (h0 + 0.055, SCAF_TOP - 0.010):
        tube(mb, [(cx - s - 0.006, y, cz + s + 0.006), (cx + s + 0.006, y, cz + s + 0.006)], 0.0035, "wood", seg=5)
    tube(mb, [(cx - s - 0.006, h0 + 0.055, cz + s + 0.006), (cx + s + 0.006, SCAF_TOP - 0.010, cz + s + 0.006)], 0.0030,
         "wood", seg=5)
    mb.nr = False
    box(mb, cx - 0.020, cx + 0.010, h0, h0 + 0.012, cz - 0.010, cz + 0.012, "tier4", skip=("bottom",))   # brick pile
    out["scaffold"] = make_obj("scaffold", mb, root, origin=(cx, SCAF_TOP, cz), smooth_angle=30)
    return out


# ============================================================================================ brick works
def build_kiln(root):
    """`kiln`: a domed brick kiln (r 0.075, h 0.125) with a short chimney and a glowing arched mouth to the front"""
    mb = MB()
    kx, kz = KILN_C
    lathe(mb, [(0.0, 0.0), (KILN_R, 0.0), (KILN_R, 0.040), (0.069, 0.074), (0.054, 0.102), (0.030, 0.119),
               (0.0, KILN_H)], "kiln", C=(kx, 0.0, kz), seg=22, smooth=True)
    tube(mb, [(kx + 0.022, 0.095, kz - 0.022), (kx + 0.022, 0.165, kz - 0.022)], 0.011, "kiln", seg=10)
    zf = kz + KILN_R + 0.0006
    pts = [(-0.032, 0.003), (0.032, 0.003), (0.032, 0.034)]
    pts += [(0.032 * math.cos(a), 0.034 + 0.024 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]]
    pts += [(-0.032, 0.034)]
    mb.fo([mb.v(kx + x, y, zf) for x, y in pts], "fire", (0, 0, 1))
    dec = DECOR.setdefault("works", [])
    for y in ():                                                        # (no courses: the cells would be < 6 mm)
        for a0, a1 in zip(np.linspace(0.15, math.pi - 0.15, 7)[:-1], np.linspace(0.15, math.pi - 0.15, 7)[1:]):
            if abs(math.cos((a0 + a1) / 2)) < 0.35 and y < 0.05:
                continue                                                # not across the mouth
            dec.append(((kx + (KILN_R + 0.0004) * math.cos(a0), y, kz + (KILN_R + 0.0004) * math.sin(a0)),
                        (kx + (KILN_R + 0.0004) * math.cos(a1), y, kz + (KILN_R + 0.0004) * math.sin(a1))))
    for k in range(3):                                                  # flames drawn in the mouth
        x = kx - 0.012 + 0.012 * k
        dec.append(((x - 0.004, 0.006, zf + 0.0004), (x, 0.026 + 0.004 * (k % 2), zf + 0.0004)))
        dec.append(((x, 0.026 + 0.004 * (k % 2), zf + 0.0004), (x + 0.004, 0.006, zf + 0.0004)))
    return make_obj("kiln", mb, root, origin=(kx, 0.03, kz + KILN_R + 0.01), smooth_angle=50)


def build_yard(root):
    """`brickYard`: three rows of mud bricks drying flat on the ground (h 0.008)"""
    mb = MB()
    x0, x1, z0, z1 = YARD
    nx, nz = 6, 3
    for i in range(nx):
        for j in range(nz):
            bx = x0 + (i + 0.5) * (x1 - x0) / nx + (0.006 if j % 2 else -0.006)
            bz = z0 + (j + 0.5) * (z1 - z0) / nz
            box(mb, bx - 0.014, bx + 0.014, 0.0, 0.008, bz - 0.007, bz + 0.007, "brick", skip=("bottom",))
    return make_obj("brickYard", mb, root, origin=((x0 + x1) / 2, 0.0, (z0 + z1) / 2), smooth_angle=30)


def build_stack(root, name, st):
    """a neat stack of baked bricks (box with drawn courses and joints)"""
    mb = MB()
    x0, x1, z0, z1, h = st
    box(mb, x0, x1, 0.0, h, z0, z1, "brick", skip=("bottom", "back"))
    dec = DECOR.setdefault("works" if name == "bricks" else "camp", [])
    dec.append(((x0, h, z1 + 0.0004), (x1, h, z1 + 0.0004)))
    return make_obj(name, mb, root, origin=((x0 + x1) / 2, h, (z0 + z1) / 2), smooth_angle=30)


def build_platform(root):
    """`platform`: a low brick dais (x -0.40..-0.24, z -0.26..-0.14, top 0.04) for the chief builder's speech"""
    mb = MB()
    x0, x1, z0, z1, h = PLATFORM
    box(mb, x0, x1, 0.0, h, z0, z1, "platform", skip=("bottom",))
    DECOR.setdefault("works", []).append(((x0, h, z1 + 0.0004), (x1, h, z1 + 0.0004)))
    return make_obj("platform", mb, root, origin=((x0 + x1) / 2, h, (z0 + z1) / 2), smooth_angle=30)


# ============================================================================================ camp
def build_tarpit(root):
    """`tarPit`: a round pit of black tar (rim r 0.06, h 0.009) with a clay pot and a stirring stick"""
    mb = MB()
    tx, tz = TAR_C
    mb.nr = True                                                        # the rim: one kiln-clay texel (too thin)
    lathe(mb, [(TAR_R, 0.0), (TAR_R, 0.009), (TAR_R - 0.020, 0.009), (TAR_R - 0.020, 0.004)], "rim",
          C=(tx, 0.0, tz), seg=24, smooth=True)
    mb.nr = False
    ring = [(tx + (TAR_R - 0.020) * math.cos(a), tz + (TAR_R - 0.020) * math.sin(a))
            for a in np.linspace(0, TAU, 24, endpoint=False)]
    ngon_top(mb, ring, 0.004, "tar")
    px, pz = tx + 0.090, tz - 0.020
    lathe(mb, [(0.0, 0.0), (0.016, 0.0), (0.024, 0.028), (0.017, 0.052), (0.013, 0.058), (0.016, 0.064),
               (0.0, 0.061)], "jar", C=(px, 0.0, pz), seg=12)
    dec = DECOR.setdefault("camp", [])
    for k, (bx, bz, r) in enumerate(((tx + 0.012, tz + 0.010, 0.006), (tx - 0.020, tz - 0.012, 0.004),
                                     (tx + 0.008, tz - 0.022, 0.005))[:0]):   # (no bubbles: cells < 6 mm)
        for a0, a1 in zip(np.linspace(0, TAU, 9)[:-1], np.linspace(0, TAU, 9)[1:]):
            dec.append(((bx + r * math.cos(a0), 0.0045, bz + r * math.sin(a0)),
                        (bx + r * math.cos(a1), 0.0045, bz + r * math.sin(a1))))
    return make_obj("tarPit", mb, root, origin=(tx, 0.01, tz), smooth_angle=40)


def build_tents(root):
    """`tents`: two round striped tents (cone over a short drum), a dark door flap facing the viewer, a pole tip"""
    mb = MB()
    dec = DECOR.setdefault("camp", [])
    for (cx, cz), r, h in TENTS:
        lathe(mb, [(0.0, 0.0), (r, 0.0), (r, 0.048, "tent"), (r * 0.98, 0.052), (0.010, h * 0.94), (0.0, h)],
              "stripe", C=(cx, 0.0, cz), seg=16)
        # the door: a dark triangle on the front of the cone
        zf = cz + r * 0.86
        mb.nr = True
        mb.fo([mb.v(cx - 0.020, 0.002, cz + r + 0.0008), mb.v(cx + 0.020, 0.002, cz + r + 0.0008),
               mb.v(cx, 0.075, zf + 0.002)], "doorway", (0, 0.3, 1))
        mb.nr = False
        for k in range(4):                                              # stripes drawn on the roof
            a = TAU * k / 4 + 0.6
            if math.sin(a) < 0.1:
                continue
            dec.append(((cx + r * 0.97 * math.cos(a), 0.035, cz + r * 0.97 * math.sin(a) + 0.0006),
                        (cx + 0.011 * math.cos(a), h * 0.93, cz + 0.011 * math.sin(a) + 0.0006)))
    return make_obj("tents", mb, root, origin=(TENTS[0][0][0], 0.0, TENTS[0][0][1]), smooth_angle=40)


def build_palm(root):
    """`palm` at the front-right corner (0.58, 0.16): trunk r <= 0.02 (wood texel), crown underside >= 0.30, crown only beyond x 0.50 (printed alone in the `palm` drawing)"""
    mb = MB()
    px, pz = PALM
    top = (0.572, 0.355, 0.152)
    tube(mb, [(px + 0.004, 0.0, pz + 0.004), (px + 0.002, 0.12, pz), (px - 0.004, 0.25, pz - 0.004), top],
         [0.018, 0.015, 0.012, 0.010], "wood", seg=10)
    for h in np.arange(0.04, 0.32, 0.045):                                  # trunk rings
        f = h / top[1]
        cx, cz = px + 0.004 + (top[0] - px - 0.004) * f, pz + 0.004 + (top[2] - pz - 0.004) * f
        r = 0.018 - 0.008 * f
        lathe(mb, [(r - 0.001, h - 0.004), (r + 0.0025, h + 0.002), (r - 0.001, h + 0.006)], "wood",
              C=(cx, 0.0, cz), seg=10)
    i0 = len(mb.V)
    for k in range(8):                                                      # fronds
        a = TAU * k / 8 + 0.2
        dx, dz = math.cos(a), math.sin(a)
        L = 0.085
        if dx < 0:
            L = min(L, (top[0] - 0.542) / -dx)
        if dx > 0:
            L = min(L, (0.612 - top[0]) / dx)
        if dz > 0:
            L = min(L, (0.207 - top[2]) / dz)
        pts = [top, (top[0] + dx * L * 0.45, top[1] + 0.022, top[2] + dz * L * 0.45),
               (top[0] + dx * L * 0.80, top[1] - 0.006, top[2] + dz * L * 0.80),
               (top[0] + dx * L, top[1] - 0.040, top[2] + dz * L)]
        blade(mb, pts, [0.010, 0.030, 0.022, 0.0], "leaf", nrm=(0, 1, 0))
    lumpy(mb, (top[0], top[1] + 0.004, top[2]), 0.016, "leaf", seg=10, rings=6, sh=0.8, amp=0.1, seed=3)
    return make_obj("palm", mb, root, origin=(px, 0.0, pz), smooth_angle=55)




# ============================================================================================ ground, road
def road_poly():
    cl = catmull([(0.62, 0.030), (0.45, 0.032), (0.30, 0.020), (0.16, 0.000), (0.05, -0.030)], 0.012)
    return strip_poly(cl, 0.12, 0.10)


def _circle(c, r, n=24):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


_B = TIERS[0]
FOOT = [np.array(p) for p in (
    [(TOWER_C[0] - _B[1], TOWER_FRONT), (TOWER_C[0] + _B[1], TOWER_FRONT), (TOWER_C[0] + _B[1], TOWER_C[1] - _B[2]),
     (TOWER_C[0] - _B[1], TOWER_C[1] - _B[2])],
    [(STAIR[0], STAIR[3]), (STAIR[1], STAIR[3]), (STAIR[1], STAIR[2]), (STAIR[0], STAIR[2])],
    [(PLATFORM[0], PLATFORM[3]), (PLATFORM[1], PLATFORM[3]), (PLATFORM[1], PLATFORM[2]), (PLATFORM[0], PLATFORM[2])],
    [(STACK1[0], STACK1[3]), (STACK1[1], STACK1[3]), (STACK1[1], STACK1[2]), (STACK1[0], STACK1[2])],
    [(STACK2[0], STACK2[3]), (STACK2[1], STACK2[3]), (STACK2[1], STACK2[2]), (STACK2[0], STACK2[2])],
)] + [_circle(KILN_C, KILN_R), _circle(TAR_C, TAR_R)] + [_circle(c, r) for c, r, h in TENTS]


def land_h(x, z, reg):
    base = {"road": 0.0026, "ground": 0.0020}[reg]
    return base + 0.0004 * (nz(x * 7, z * 7) - 0.5)


def build_ground(root):
    """`ground` and `road` from one constrained triangulation of the floor (footprints left out)"""
    rp = road_poly()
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
        if in_poly(c, rp) and c[0] > FLOOR[0]:
            return "road"
        return "ground"
    mbs = {k: MB() for k in ("road", "ground")}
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
        mbs[reg].fo(q, "ground", UP, True)                 # the track is printed as ground (one region, no outline)
    dec = DECOR.setdefault("ground", [])
    rng = random.Random(21)
    for k in range(0):            # (no pebbles: on the 4.6x plan they print as blotches on the 3D ground)
        x = rng.uniform(-0.58, 0.58); z = rng.uniform(-0.56, 0.20)
        if any(in_poly((x + dx, z + dz), p) for p in FOOT for dx in (-0.014, 0.014) for dz in (-0.014, 0.014)):
            continue
        if YARD[0] - 0.01 < x < YARD[1] + 0.01 and YARD[2] - 0.01 < z < YARD[3] + 0.01:
            continue
        if in_poly((x, z), rp):
            if all(in_poly((x + dx, z + dz), rp) for dx in (-0.012, 0.012) for dz in (-0.012, 0.012)):
                dec.append(((x - 0.004, 0.0030, z), (x + 0.004, 0.0030, z + 0.002)))
            continue
        if any(in_poly((x + dx, z + dz), rp) for dx in (-0.014, 0.014) for dz in (-0.014, 0.014)):
            continue
        dec.append(((x - 0.005, 0.0024, z + 0.004), (x, 0.0024, z - 0.004)))
        dec.append(((x, 0.0024, z - 0.004), (x + 0.005, 0.0024, z + 0.004)))
    road = make_obj("road", mbs["road"], root, origin=(0.30, 0.0, 0.02), smooth_angle=35)
    ground = make_obj("ground", mbs["ground"], root, smooth_angle=35)
    return road, ground


# ============================================================================================ backdrop
def hills_top(x):
    t = (x - FLOOR[0]) / (FLOOR[1] - FLOOR[0])
    return 0.165 + 0.035 * math.sin(TAU * 1.3 * t + 0.4) + 0.014 * math.sin(TAU * 3.1 * t + 1.1)


def build_backdrop(root):
    """`hills`: a low relief of distant hills along the back edge, a river drawn along its foot"""
    mb = MB()
    xs = np.linspace(FLOOR[0], FLOOR[1], 60)
    poly = [(x, 0.0) for x in xs[::-1]] + [(x, hills_top(x)) for x in xs]
    extrude(mb, poly[::-1], BACK_Z[0], BACK_Z[1], "hills")
    dec = DECOR.setdefault("skyline", [])
    zf = BACK_Z[1] + 0.0002
    for x0 in np.arange(FLOOR[0] + 0.02, FLOOR[1] - 0.05, 0.09):             # the river's ripples
        dec.append(((x0, 0.020, zf), (x0 + 0.03, 0.022, zf)))
        dec.append(((x0 + 0.045, 0.032, zf), (x0 + 0.07, 0.030, zf)))
    for x in np.arange(FLOOR[0] + 0.05, FLOOR[1] - 0.04, 0.11):              # tufts on the hilltops
        h = hills_top(x) - 0.018
        dec.append(((x - 0.006, h - 0.004, zf), (x, h + 0.006, zf)))
        dec.append(((x, h + 0.006, zf), (x + 0.006, h - 0.004, zf)))
    return make_obj("hills", mb, root, origin=(0.0, 0.0, BACK_Z[1]), smooth_angle=30)


# ============================================================================================ drawings / UV
def _chars_proposal():
    """CONTRACT §2 start slots; boxes guessed from the heights until regions_characters.json exists"""
    return {"brick": {"sheetX": -0.32, "sheetY": 0.015, "height": 0.33, "box": [-0.455, 0.015, -0.185, 0.345]},
            "boss": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.37, "box": [-0.135, 0.015, 0.135, 0.385]},
            "strong": {"sheetX": 0.32, "sheetY": 0.015, "height": 0.39, "box": [0.18, 0.015, 0.46, 0.405]}}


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
    "tower":   dict(P_OBL(0.0, 0.35), scale=1.00, cx=0.000, y0=0.465,
                    decorOnly=["tier1", "tier2", "tier3", "tier4"], members=["towerBase", "tower2", "tower3", "tower4", "scaffold"]),
    "works":   dict(P_OBL(0.0, 0.50), scale=1.25, cx=-0.335, y0=0.470,
                    decorOnly=["kiln", "brick", "platform", "fire"], members=["kiln", "brickYard", "bricks", "platform"]),
    "camp":    dict(P_OBL(0.0, 0.50), scale=1.30, cx=0.340, y0=0.470,
                    decorOnly=["tar", "tent", "brick"], members=["tarPit", "tents", "bricks2"]),
    "palm":    dict(P_FRONT(), scale=1.20, cx=0.345, y0=0.750, decorOnly=["leaf"], members=["palm"]),
    "ground":  dict(P_PLAN(), scale=4.60, cx=-0.330, y0=0.980, decorOnly=["ground", "road"],
                    members=["ground", "road"]),
    "skyline": dict(P_FRONT(), scale=4.30, cx=0.340, y0=1.090, decorOnly=["hills"], members=["hills"]),
}
TEMPLATES = {}
CONSTS = {"ground": {"ground": ("ground", "ground")}, "road": {"ground": ("ground", "ground")},
          "towerBase": {"stair": ("tower", "tier1")}, "scaffold": {"wood": ("works", "platform")},
          "tents": {"doorway": ("tower", "doorway")}, "tarPit": {"rim": ("works", "kiln")}}
# hidden props of the Characters role take their colour from these printed regions (CONTRACT §3, C7)
PROP_ANCHORS = {"boss/plan": ("camp", "tent"), "brick/mudbrick": ("works", "brick"),
                "mixer/mudbrick": ("works", "brick")}
RS = [1]
ORDER = ["ground", "road", "brickYard", "towerBase", "tower2", "tower3", "tower4", "scaffold", "kiln", "bricks",
         "platform", "tarPit", "tents", "bricks2", "palm", "hills"]
HIDDEN = []          # the play hides towerBase .. scaffold at its start and pops them in (story.py); default: shown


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
                       "written by pipeline/bb_shinar.py", "size": [W, H], "scale": 2, "ids": ids, "constUV": const},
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

    def zone_test(label, a, b, y, head):
        lo_min, ov_min = 9.0, 9.0
        for name, P in pts.items():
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
        zone_test("mark " + label, (x, z), (x, z), y, HEAD[actor])
    for label, ls in paths:
        for a, b in zip(ls[:-1], ls[1:]):
            (ax, az, ay, actor), (bx, bz, by, _) = marks[a], marks[b]
            zone_test("walk %s %s>%s" % (label, a, b), (ax, az), (bx, bz), ay, HEAD[actor])
    return hard, margins




def check_clearance(objs):
    pts = sampled_points(objs)
    hard, margins = run_clearance(pts, MARKS, PATHS)
    MARGINS.clear(); MARGINS.update(margins)
    pm = dict(MARKS)
    for k, (x, z) in PROPOSED.items():
        pm[k] = (x, z) + MARKS[k][2:]
    phard, pmarg = run_clearance(pts, pm, PATHS)
    info = {"platformTop": PLAT_Y, "towerFront": TOWER_FRONT, "stairFront": STAIR[3]}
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



# ============================================================================================ build
STATE = {}


def mode_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    root = link(bpy.data.objects.new("shinar", None))
    objs = {}
    objs["road"], objs["ground"] = build_ground(root)
    objs.update(build_tower(root))
    objs["kiln"] = build_kiln(root)
    objs["brickYard"] = build_yard(root)
    objs["bricks"] = build_stack(root, "bricks", STACK1)
    objs["bricks2"] = build_stack(root, "bricks2", STACK2)
    objs["platform"] = build_platform(root)
    objs["tarPit"] = build_tarpit(root)
    objs["tents"] = build_tents(root)
    objs["palm"] = build_palm(root)
    objs["hills"] = build_backdrop(root)
    bpy.context.view_layer.update()
    tmp = {}
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("SHINAR_TRIS", total, json.dumps(tris))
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


TITLE = {"hanzi": "巴别塔", "pinyin": "bā bié tǎ", "english": "The Tower of Babel", "box": 92, "gap": 20,
         "cy": 112, "label": "DoodLive · 涂上颜色，再用手机扫一扫",
         "note": "placeholder until tools/story/sheet_babel.py title-search measures it against every other sheet"}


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
                                                            "创世记 11 · Genesis 11"],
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
        "generatedBy": "pipeline/bb_shinar.py", "doc": "docs/babel/SET.md",
        "contract": "docs/babel/CONTRACT.md §6", "root": "shinar",
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": {n: [round(c, 4) for c in D(objs[n].matrix_world.translation)] for n in ORDER},
        "footprints": {
            "floor": [FLOOR[0], FLOOR[2], FLOOR[1], FLOOR[3]],
            "tower": {"centre": list(TOWER_C), "tiers": [list(t[:5]) for t in TIERS], "stair": list(STAIR),
                      "scaffoldTop": SCAF_TOP, "front": TOWER_FRONT},
            "kiln": {"centre": list(KILN_C), "r": KILN_R, "h": KILN_H, "chimneyTop": 0.165},
            "brickYard": list(YARD), "bricks": list(STACK1), "bricks2": list(STACK2),
            "platform": list(PLATFORM), "tarPit": {"centre": list(TAR_C), "r": TAR_R, "rim": 0.009},
            "tents": [[list(c), r, h] for c, r, h in TENTS], "palm": list(PALM),
            "road": "from the right edge (0.62, 0.03) to (0.05, -0.03), 0.10-0.12 wide",
            "hills": {"z": list(BACK_Z), "top": "0.12-0.21"}},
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
    save_png(line, os.path.join(WORK, "shinar_drawings_lineart.png"))
    save_png(demo, os.path.join(WORK, "shinar_drawings_demo.png"))
    tex = np.where(mask[..., None], grain, 0.0); got = mask.copy()
    for _ in range(10):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = shift(got, dy, dx); sv = shift(tex, dy, dx)
            take = sm & ~got
            tex[take] = sv[take]; got |= take
    tex[~got] = 1.0
    return tex, demo




# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "bossT": "#E0A22E", "bossC": "#6E3F8E", "hairD": "#3E2A1E", "brickT": "#9A7650",
          "brickS": "#C45A36", "grey": "#A8A8A0", "strongT": "#2F8A9A", "strongM": "#F1E3C4", "black": "#2A2420",
          "mixT": "#E2C89A", "mixH": "#3E8E5E", "lankT": "#C9B07A", "lankC": "#B23A3A", "stockT": "#A8643E",
          "stockC": "#E0A22E"}
PV_SPEC = {"boss": (0.37, "bossT", "bossC", "hairD"), "brick": (0.33, "brickT", "brickS", "grey"),
           "strong": (0.39, "strongT", "strongM", "black"), "mixer": (0.35, "mixT", "mixT", "mixH"),
           "lanky": (0.41, "lankT", "lankT", "lankC"), "stocky": (0.30, "stockT", "stockT", "stockC")}


def mannequins(layout):
    """preview stand-ins only (not shipped): simple figures in the demo colours at the actors' marks.
    layout: who -> (x, z, y, face (dx, dz), pose); pose '' standing, 'kneel', 'seat'"""
    for k, v in PV_COL.items():
        if k not in REGION_MATS:
            REGION_MATS[k] = flat_mat("pvm_" + k, v, 0.6)
    for who, (x, z, y, fc, pose) in layout.items():
        mb = MB()
        H, body, top, hair = PV_SPEC[who]
        if pose == "seat":
            lathe(mb, [(0.0, 0.0), (0.055, 0.0), (0.050, 0.02), (0.0, 0.03)], body, seg=16)
            lathe(mb, [(0.0, 0.02), (0.040, 0.02), (0.038, 0.10), (0.030, 0.15), (0.0, 0.16)], top, seg=16)
            sphere(mb, (0.0, 0.185, 0.004), 0.030, "skin", seg=14, rings=9)
            sphere(mb, (0.0, 0.196, -0.008), 0.026, hair, seg=10, rings=7)
        elif pose == "kneel":
            lathe(mb, [(0.0, 0.0), (0.05, 0.0), (0.048, 0.03), (0.040, 0.10), (0.032, 0.16), (0.0, 0.17)], body, seg=16)
            sphere(mb, (0.0, 0.195, 0.004), 0.030, "skin", seg=14, rings=9)
            sphere(mb, (0.0, 0.205, -0.008), 0.026, hair, seg=10, rings=7)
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
    """Phone-camera views of every shot with stand-ins, plus overviews. Lit with a warm key (sun), a cool rim from
    behind and a soft fill, so the clay shapes read without a plastic look."""
    if not STATE or "tex" not in STATE:
        raise SystemExit("preview needs a build in the same run: use `-- all`")
    sc = bpy.context.scene
    objs = STATE["objs"]
    img = save_png(STATE["tex"], os.path.join(WORK, "shinar_preview_texture.png")); img.pack()
    pmat = tex_mat("pv_set", img)
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
    sheet = save_png(STATE["demo"], os.path.join(WORK, "shinar_preview_sheet.png")); sheet.pack()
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

    def shoot(name, eye, tgt, vfov, res, out=MODEL):
        e = B(*eye); g = B(*tgt)
        cam.location = e; cam.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler()
        cam.data.angle_y = math.radians(vfov)
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(out, name + ".png"); bpy.ops.render.render(write_still=True)

    def phone_shot(name, tgt, dist, height, yaw, out=WORK):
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

    def act_t(who, x, z, y=0.0):
        return (x, y + PV_SPEC[who][0] * 0.55, z)

    def node_t(n):
        p = D(objs[n].matrix_world.translation)
        return (p[0], p[1] + 0.08, p[2])

    def show_tiers(n):
        for i, nm in enumerate(("towerBase", "tower2", "tower3", "tower4", "scaffold")):
            objs[nm].hide_render = i >= n

    V_ = (0, 1)
    cast({})
    phone = ((0.0, 1.30, 1.55), (0.0, 0.05, -0.22), 50, (720, 1280))
    show_tiers(5)
    shoot("shinar_preview_phone_set", *phone)
    s03 = {"boss": (-0.335, -0.215, PLAT_Y, toward((-0.335, -0.215), (0.19, -0.09)), ""),
           "brick": (-0.16, -0.04, 0.0, toward((-0.16, -0.04), (-0.335, -0.215)), ""),
           "strong": (-0.04, -0.10, 0.0, toward((-0.04, -0.10), (-0.335, -0.215)), ""),
           "lanky": (0.08, -0.03, 0.0, toward((0.08, -0.03), (-0.335, -0.215)), ""),
           "stocky": (0.19, -0.09, 0.0, toward((0.19, -0.09), (-0.335, -0.215)), ""),
           "mixer": (0.31, -0.03, 0.0, toward((0.31, -0.03), (-0.32, -0.20)), "")}
    cast(s03)
    shoot("shinar_preview_phone", *phone)
    show_tiers(0)
    cast({"boss": (0.10, -0.02, 0.0, V_, ""), "brick": (0.22, 0.06, 0.0, toward((0.22, 0.06), (0.10, -0.02)), ""),
          "strong": (0.34, -0.06, 0.0, toward((0.34, -0.06), (0.10, -0.02)), "")})
    phone_shot("pv_s01", act_t("boss", 0.10, -0.02), 0.75, 0.26, 20)
    cast({"brick": (-0.47, -0.23, 0.0, V_, ""), "strong": (-0.26, -0.08, 0.0, (-1, 0), ""),
          "mixer": (0.38, -0.26, 0.0, (-1, 0), "")})
    phone_shot("pv_s02", node_t("kiln"), 0.62, 0.24, -15)
    show_tiers(1)
    cast(s03)
    phone_shot("pv_s03", node_t("platform"), 0.78, 0.26, 20)
    show_tiers(3)
    cast({"lanky": (-0.08, -0.17, 0.0, (0, -1), ""), "stocky": (0.08, -0.17, 0.0, (0, -1), ""),
          "mixer": (0.38, -0.26, 0.0, (0, -1), "")})
    phone_shot("pv_s04", node_t("towerBase"), 0.82, 0.30, -10)
    show_tiers(5)
    cast({"boss": (0.14, -0.12, 0.0, V_, "")})
    phone_shot("pv_s05", node_t("towerBase"), 0.95, 0.40, 8)
    cast({"lanky": (-0.10, -0.17, 0.0, (0, -1), ""), "stocky": (0.14, -0.15, 0.0, (0, -1), ""),
          "mixer": (0.38, -0.26, 0.0, (0, -1), "")})
    phone_shot("pv_s06", node_t("towerBase"), 1.05, 0.46, 0)
    s07 = {"boss": (0.0, -0.10, 0.0, V_, ""), "lanky": (-0.16, -0.06, 0.0, toward((-0.16, -0.06), (0.0, -0.10)), ""),
           "stocky": (0.16, -0.05, 0.0, toward((0.16, -0.05), (0.0, -0.10)), ""),
           "mixer": (0.29, 0.01, 0.0, toward((0.29, 0.01), (0.0, -0.10)), ""),
           "strong": (-0.30, 0.0, 0.0, toward((-0.30, 0.0), (0.0, -0.10)), ""),
           "brick": (0.42, 0.06, 0.0, toward((0.42, 0.06), (0.0, -0.10)), "")}
    cast(s07)
    phone_shot("pv_s07", act_t("boss", 0.0, -0.10), 0.72, 0.26, 0)
    s07["boss"] = (0.0, -0.10, 0.0, V_, "seat")
    cast(s07)
    phone_shot("pv_s08", act_t("boss", 0.0, -0.10), 0.62, 0.22, -12)
    cast({"boss": (0.0, -0.17, 0.0, (0, -1), "seat"), "lanky": (-0.24, -0.10, 0.0, (1, 0), ""),
          "stocky": (0.22, -0.10, 0.0, (-1, 0), "")})
    phone_shot("pv_s09", node_t("towerBase"), 0.92, 0.36, -8)
    phone_shot("pv_s10", node_t("towerBase"), 1.10, 0.48, 0)
    cast({"boss": (-0.06, -0.10, 0.0, V_, "kneel"), "brick": (0.08, -0.10, 0.0, V_, "kneel")})
    phone_shot("pv_s12", act_t("boss", -0.06, -0.10), 0.66, 0.24, 10)
    row = {w: (x, 0.10, 0.0, V_, "") for w, x in (("boss", -0.20), ("brick", -0.08), ("strong", 0.04),
                                                  ("mixer", 0.16), ("lanky", 0.28), ("stocky", 0.40))}
    cast(row)
    phone_shot("pv_s12b", act_t("boss", -0.06, -0.10), 0.66, 0.24, 10)
    cast({})
    shoot("shinar_preview_front", (0.0, 0.30, 2.3), (0.0, 0.18, -0.25), 22, (1600, 1000))
    shoot("shinar_preview_tower", (0.35, 0.40, 0.45), (0.0, 0.20, -0.43), 42, (1200, 900))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.64); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(MODEL, "shinar_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = ["shinar", "ground", "road", "brickYard", "towerBase", "tower2", "tower3", "tower4", "scaffold", "kiln",
        "bricks", "bricks2", "platform", "tarPit", "tents", "palm", "hills"]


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
