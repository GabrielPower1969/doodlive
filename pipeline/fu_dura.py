"""Blender (headless): Three Friends in the Fire (story pack `furnace`), the set -> assets/furnace/model/dura.glb

One tabletop page, the plain of Dura outside Babylon (docs/furnace/CONTRACT.md §6, DESIGN.md §2, STORY.md).
Machinery copied from pipeline/nt_stable.py (the First Christmas set, with its 2026-12-02 detail pass), not imported:
the mesh builder, drawings / UV rule, zone swatches, clean texels, clearance checks, sheet compose, preview, verify.
THE WHOLE A4 PAGE IS GROUND (the David way, LESSONS L51 / L54): `ground` covers the page rectangle x -0.62..0.62,
z -1.51..+0.244 at y ~0.0005 with gentle dunes away from the marks and two zones: sand (default) and the paved
processional road from the Babylon gate down to the front of the page. `tufts` (the detail pass, nt's meadow on a dry
plain) scatters dry grass tufts, a few green ones, stones and a few small flowers over the sand.
Back = the mud-brick Babylon `wall` with a blue `gate`; back left = the tall gold `statue` on a stepped plinth (top
0.54, inside the wide camera); back right = the brick `furnace` (back wall 0.34 + chimney 0.48, side walls stepping
down to the front, open toward the viewer, glowing coal floor, the looping `fire` flames along its inner walls);
front left = the king's `dais` with a throne; `palms` at the sides. Hidden props: `crowd` (six people kneeling and
bowing low to the statue, S02-S04: the cast's own David bodies posed by `crowd_body`, so the set is built AFTER the
characters), `blaze` (the furnace seven times hotter: tall flames and a flame out of the chimney, S06-S08).
`field` = an empty at the page centre (a camera target).

Looping set clips (StoryDirector plays every clip in the set GLB, looping, layered):
  fire_flicker (armature `fire`: twelve flame tongues stretch and sway; 2 s)
  blaze_roar   (armature `blaze`: the tall flames; 2 s; the node is hidden until S06)

UV0: as nt_stable.py (story_kit/stage.py): each printed piece belongs to one drawing on the colouring sheet; edge-on
or hidden faces take one clean texel of their own region; no-raster bits (crowd, blaze, tufts) take named texels of
printed regions; the ground zones map the page into one clean rectangle of the `plain` swatch drawing.

Coordinates. Design / glTF (x, h, z): art-width units, page = XZ plane at h = 0, +z toward the viewer, +x right,
z = 0 at the art rectangle's bottom edge. In Blender (Z up) a design point (x, h, z) is (X, Y, Z) = (x, -z, h).

Modes (run from the repo root, one Blender at a time):
  nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
      --python pipeline/fu_dura.py -- all          (build | check | preview | verify | all)
Work files go to $FU_WORK/set (default /tmp/furnace_work/set). Contract: docs/furnace/CONTRACT.md §6.
"""
import bpy, bmesh, math, os, sys, json, random, struct
import numpy as np
from mathutils import Vector, Quaternion, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "all"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets/furnace")
MODEL = os.path.join(ASSETS, "model")
SETDIR = os.path.join(ASSETS, "set")
SET_ID = "dura"
GLB = os.path.join(MODEL, SET_ID + ".glb")
BLEND = os.path.join(MODEL, SET_ID + ".blend")
DESIGN_JSON = os.path.join(ASSETS, "design.json")
ENV = "FU_"
WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/furnace_work"), "set")
PAGE_MATERIAL = "fu_page"
for d in (MODEL, WORK, SETDIR):
    os.makedirs(d, exist_ok=True)

ART_H = 1.227
PAGE = (1240, 1754)
ART = (120, 283, 1000, 1227)
MAX_TRIS = 80000
TAU = 2 * math.pi
UP = (0.0, 1.0, 0.0)
PAGE_RECT = (-0.62, 0.62, -1.51, 0.244)
FLOOR = PAGE_RECT
FPS = 24
sys.path.insert(0, HERE)                                                             # noqa: E402
import story_kit                                                                     # noqa: E402
story_kit.include(globals(), "stage")


# ============================================================================================ layout (CONTRACT §6.2)
FIELD_C = (0.0, -0.40)
WALL_Z = (-1.45, -1.38)                       # z back, z front
WALL_H = 0.15
GATE = (-0.14, 0.14, 0.26)                    # towers x0 x1 (each 0.08 wide), tower height
STATUE = (-0.34, -1.06)                       # plinth centre; plinth 0.18 square, top 0.085; figure to 0.54
FURN = (-0.04, 0.48, -1.04, -0.62)            # outer x0 x1 zBack zFront
FURN_IN = (0.00, 0.44, -1.00, -0.66)          # inner floor
FURN_C = (0.22, -0.80)                        # node origin (camera target: the middle of the fire)
PILLARS = ((-0.04, 0.03), (0.41, 0.48))       # front pillars x ranges (z -0.66..-0.62, h 0.16); opening 0.03..0.41
DAIS = (-0.42, -0.30)
DAIS_Y = 0.03
PALMS = ((-0.56, -0.80), (0.56, -0.38), (0.55, -1.22))
CROWD = ((-0.50, -0.57), (-0.36, -0.58), (-0.22, -0.57),          # hips of the six bowing people (two staggered
         (-0.44, -0.79), (-0.30, -0.80), (-0.16, -0.78))           # rows, each facing the statue; hands ~0.14 ahead)
# who kneels where: the cast's own David body (pipeline/fu_characters.py -> model/<who>.glb), bow angle, and the
# crowd colours of its regions (no blue / green / purple: those are the three friends, who do NOT bow)
CROWD_CAST = (
    ("shadrach", 82, {"tunic": "crRed", "sash": "crGold", "band": "crCream"}),
    ("meshach", 78, {"tunic": "crOchre", "headcloth": "crCream", "band": "crBrick"}),
    ("abednego", 85, {"tunic": "crBrick", "sash": "crCream", "cap": "crRed"}),
    ("meshach", 80, {"tunic": "crRed", "headcloth": "crStone", "band": "crGold"}),
    ("shadrach", 84, {"tunic": "crStone", "sash": "crRed", "band": "crGold"}),
    ("abednego", 79, {"tunic": "crGold", "sash": "crRed", "cap": "crCream"}),
)
CROWD_BASE = {"skin": "crSkin", "hair": "crHair"}
CROWD_TRIS = 3000                             # per person after decimation (the David bodies are 28-34k)
ROAD = [(0.00, -1.40), (-0.06, -1.15), (-0.12, -0.90), (-0.11, -0.66), (-0.05, -0.40), (0.00, -0.15), (0.03, 0.26)]
ROAD_W = 0.10
# flames (dx from the furnace inner walls): (x, z, height, radius)
FLAMES = [(0.05 + 0.068 * k, -0.972, 0.10 + 0.04 * ((k * 7) % 3) / 2, 0.019) for k in range(6)] + \
         [(0.020, z, 0.075 + 0.02 * (i % 2), 0.015) for i, z in enumerate((-0.92, -0.82, -0.72))] + \
         [(0.420, z, 0.075 + 0.02 * ((i + 1) % 2), 0.015) for i, z in enumerate((-0.92, -0.82, -0.72))]
BLAZE = [(0.06 + 0.064 * k, -0.968, 0.24 + 0.06 * ((k * 5) % 3) / 2, 0.026) for k in range(6)] + \
        [(0.022, z, 0.20, 0.020) for z in (-0.90, -0.78)] + [(0.418, z, 0.20, 0.020) for z in (-0.90, -0.78)] + \
        [(-0.005, -0.64, 0.12, 0.020), (0.445, -0.64, 0.12, 0.020)]           # on the front pillars (base h 0.16)
CHIMNEY = (0.22, -1.025, 0.48)


# ============================================================================================ marks and paths
HEAD = {"shadrach": 0.30, "meshach": 0.31, "abednego": 0.30, "king": 0.36, "gabriel": 0.40}
G = 0.0
MARKS = {
    "KING_WALK_IN": (-0.30, -0.12, G, "king"), "KING_DAIS": (-0.42, -0.30, DAIS_Y, "king"),
    "SH": (-0.12, -0.36, G, "shadrach"), "ME": (0.00, -0.31, G, "meshach"), "AB": (0.12, -0.36, G, "abednego"),
    "DOOR_SH": (0.14, -0.56, G, "shadrach"), "DOOR_ME": (0.22, -0.54, G, "meshach"), "DOOR_AB": (0.30, -0.56, G, "abednego"),
    "IN_SH": (0.10, -0.80, G, "shadrach"), "IN_ME": (0.18, -0.74, G, "meshach"), "IN_AB": (0.34, -0.78, G, "abednego"),
    "IN_GA": (0.26, -0.88, G, "gabriel"),
    "IN2_SH": (0.11, -0.88, G, "shadrach"), "IN2_ME": (0.17, -0.82, G, "meshach"), "IN2_AB": (0.33, -0.86, G, "abednego"),
    "KING_DOOR": (-0.06, -0.50, G, "king"), "KING_LOOK": (-0.04, -0.42, G, "king"),
    "OUT_SH": (0.12, -0.40, G, "shadrach"), "OUT_ME": (0.22, -0.36, G, "meshach"), "OUT_AB": (0.32, -0.40, G, "abednego"),
    "END_SH": (-0.18, -0.14, G, "shadrach"), "END_ME": (-0.05, -0.10, G, "meshach"), "END_AB": (0.08, -0.14, G, "abednego"),
    "END_K": (0.24, -0.18, G, "king"),
}
PATHS = [
    ("S01 king", ["KING_WALK_IN", "KING_DAIS"]),
    ("S02-09 shadrach", ["SH", "DOOR_SH", "IN_SH", "IN2_SH", "OUT_SH"]),
    ("S02-09 meshach", ["ME", "DOOR_ME", "IN_ME", "IN2_ME", "OUT_ME"]),
    ("S02-09 abednego", ["AB", "DOOR_AB", "IN_AB", "IN2_AB", "OUT_AB"]),
    ("S09 king", ["KING_DOOR", "KING_LOOK"]),
]
EXEMPT = {"KING_DAIS": {"dais"}, "KING_WALK_IN": {"dais"}}      # the king steps up onto his dais (contact)
PROPOSED = {}
TERRAIN = {"ground", "tufts"}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()]
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring: sunny Babylon (Daniel pack palette where it fits: wall, gate, palms, paving). No paper-white.
COLOURS = {
    "wall": "#D8B07A", "gate": "#2E5FA8", "door": "#6B4A2E",
    "gold": "#E8B84A", "plinth": "#C9B48A",
    "brick": "#B5653A", "coal": "#D9452B", "flame": "#F59A2F",
    "dais": "#E6D6B4", "throne": "#D9A63A", "cushion": "#B8423A",
    "palmLeaf": "#4F8A3C", "palmTrunk": "#8A6A44",
    "sand": "#E2C48A", "road": "#CDB892", "stone": "#9C8A72", "tuft": "#C9A85A",
}
UNPAINTED = "#D9C9A0"        # set._BaseColor: unpainted paper (and near-white paint) = pale dry sand, not paper
REGION_HEX = {}


# ============================================================================================ mesh builder
class MB:
    """vertices (design coords) + P (the vertex in its drawing's model), faces with region, smooth flag, a
    no-raster flag (bits that sample a named texel), optional skin weights W {vertex: {bone: w}}"""

    def __init__(self):
        self.V, self.P, self.F, self.R, self.S, self.N = [], [], [], [], [], []
        self.W = {}
        self.nr = False
        self.bone = None

    def v(self, x, h, z, p=None):
        self.V.append((float(x), float(h), float(z)))
        self.P.append(tuple(float(c) for c in p) if p is not None else self.V[-1])
        if self.bone:
            self.W[len(self.V) - 1] = {self.bone: 1.0}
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
        """drawing model of vertices i0..: P = at + k * (V - c) (a prop moved / scaled into its drawing place)"""
        for i in range(i0, len(self.V)):
            x, h, z = self.V[i]
            self.P[i] = (at[0] + k * (x - c[0]), at[1] + k * (h - c[1]), at[2] + k * (z - c[2]))

    def transform(self, f, i0=0, p_too=False):
        for i in range(i0, len(self.V)):
            self.V[i] = tuple(float(c) for c in f(self.V[i]))
            if p_too:
                self.P[i] = self.V[i]


REGION_MATS = {}
P_OF, NR_OF, REG_OF = {}, {}, {}
DECOR = {}                    # drawing -> [(p0, p1)] single drawn lines in drawing-model coords


def quad(mb, pts, reg, out, smooth=False):
    mb.fo([mb.v(*p) for p in pts], reg, out, smooth)


def grid_z(mb, z, x0, x1, h0, h1, reg, sgn, cell=0.03):
    """a front / back facing wall plane split into cells (so a cell hidden behind a door or a prop can take its own
    region's clean texel without the whole wall doing so)"""
    nx = max(1, int(math.ceil((x1 - x0) / cell))); nh = max(1, int(math.ceil((h1 - h0) / cell)))
    ids = [[mb.v(x0 + (x1 - x0) * i / nx, h0 + (h1 - h0) * j / nh, z) for j in range(nh + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nh):
            mb.fo([ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]], reg, (0, 0, sgn))


def grid_x(mb, x, z0, z1, h0, h1, reg, sgn, cell=0.03):
    nz_ = max(1, int(math.ceil((z1 - z0) / cell))); nh = max(1, int(math.ceil((h1 - h0) / cell)))
    ids = [[mb.v(x, h0 + (h1 - h0) * j / nh, z0 + (z1 - z0) * i / nz_) for j in range(nh + 1)] for i in range(nz_ + 1)]
    for i in range(nz_):
        for j in range(nh):
            mb.fo([ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]], reg, (sgn, 0, 0))


def block(mb, x0, x1, h0, h1, z0, z1, reg, cell=0.03, skip=("bottom",)):
    """a box whose four walls are gridded (top as one face unless 'top' in skip)"""
    if "front" not in skip:
        grid_z(mb, z1, x0, x1, h0, h1, reg, 1, cell)
    if "back" not in skip:
        grid_z(mb, z0, x0, x1, h0, h1, reg, -1, cell)
    if "left" not in skip:
        grid_x(mb, x0, z0, z1, h0, h1, reg, -1, cell)
    if "right" not in skip:
        grid_x(mb, x1, z0, z1, h0, h1, reg, 1, cell)
    if "top" not in skip:
        quad(mb, [(x0, h1, z0), (x1, h1, z0), (x1, h1, z1), (x0, h1, z1)], reg, (0, 1, 0))


def nrbox(mb, *a, **k):
    old = mb.nr; mb.nr = True
    box(mb, *a, **k)
    mb.nr = old


def front_poly(mb, pts, z, reg):
    """a flat polygon (x, h) on the plane z facing +z (doors, windows)"""
    ids = [mb.v(x, h, z) for x, h in pts]
    tris = tessellate_polygon([[Vector((x, h, 0)) for x, h in pts]])
    for t in tris:
        mb.fo([ids[i] for i in t], reg, (0, 0, 1))


def arch_pts(x0, x1, h1, n=9):
    r = (x1 - x0) / 2
    pts = [(x0, 0.002), (x1, 0.002), (x1, h1)]
    pts += [((x0 + x1) / 2 + r * math.cos(a), h1 + r * 0.8 * math.sin(a)) for a in np.linspace(0, math.pi, n)[1:-1]]
    pts += [(x0, h1)]
    return pts


def deco(g, p0, p1):
    DECOR.setdefault(g, []).append((tuple(p0), tuple(p1)))


def deco_poly(g, pts, closed=True):
    n = len(pts)
    for i in range(n if closed else n - 1):
        deco(g, pts[i], pts[(i + 1) % n])


def ell_pt(c, r, sx, sh, sz, th, ph):
    """point on an ellipsoid: th from the top (0) to the bottom (pi), ph around"""
    return (c[0] + r * sx * math.sin(th) * math.cos(ph), c[1] + r * sh * math.cos(th), c[2] + r * sz * math.sin(th) * math.sin(ph))


# ============================================================================================ armatures
def make_rig(name, parent, origin, bones):
    """armature object `name` at origin (design), bones [(bone, head, tail, parent)] in design coords"""
    arm = bpy.data.armatures.new(name + "_arm")
    rig = link(bpy.data.objects.new(name, arm))
    rig.location = B(*origin)
    parent_keep(rig, parent)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    o = B(*origin)
    for bn, hd, tl, par in bones:
        b = arm.edit_bones.new(bn)
        b.head = B(*hd) - o; b.tail = B(*tl) - o; b.roll = 0.0
        if par:
            b.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.select_set(False)
    return rig


def skin(ob, rig):
    mod = ob.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
    return ob


def key_pose(rig, frames, fn, name):
    """fn(bone, u) -> (axis (design), angle rad, scale (bone axes x, y=along bone, z)) for u in [0, 1); keys every
    2nd frame, frame 1 == frame frames + 1 (seamless loop)"""
    rig.animation_data_create()
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    for fr in list(range(1, frames + 2, 2)) + ([frames + 1] if frames % 2 else []):
        u = (fr - 1) / frames
        for pb in rig.pose.bones:
            r = fn(pb.name, u)
            if r is None:
                continue
            axis, ang, sc = r
            M3 = rig.data.bones[pb.name].matrix_local.to_3x3()
            q = Quaternion(Vector(B(*axis)).normalized(), ang)
            pb.rotation_quaternion = (M3.inverted() @ q.to_matrix() @ M3).to_quaternion()
            pb.scale = sc
            pb.keyframe_insert("rotation_quaternion", frame=fr)
            pb.keyframe_insert("scale", frame=fr)
    rig.animation_data.action.name = name
    for fc in _fcurves(rig.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
    return rig.animation_data.action


def _fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:                       # Blender 5: layered actions
        out = []
        for ly in act.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
        return out


def bump(u, c, w):
    """smooth 0 -> 1 -> 0 bump centred at c (cyclic u), half width w"""
    d = abs((u - c + 0.5) % 1.0 - 0.5)
    return 0.5 * (1 + math.cos(math.pi * d / w)) if d < w else 0.0



# ============================================================================================ the Babylon wall + gate
def wall_block(mb, xa, xb, draw_xa, deco_on):
    """one wall segment xa..xb (crenellations on top); drawn at draw_xa.. (outer segments repeat the drawn stubs)"""
    i0 = len(mb.V)
    z0, z1 = WALL_Z
    block(mb, xa, xb, 0.0, WALL_H, z0, z1, "wall", cell=0.04, skip=("bottom",))
    x = xa + 0.006
    while x + 0.022 <= xb - 0.004:
        box(mb, x, x + 0.022, WALL_H, WALL_H + 0.020, z0 + 0.012, z1, "wall", skip=("bottom",))
        x += 0.040
    mb.remap((xa, 0.0, 0.0), (draw_xa, 0.0, 0.0), 1.0, i0)
    if deco_on:
        zf = z1 + 0.0005
        for k, h in enumerate(np.arange(0.050, WALL_H - 0.005, 0.050)):          # brick courses + joints (drawn)
            deco("wall", (draw_xa + 0.002, h, zf), (draw_xa + (xb - xa) - 0.002, h, zf))
            for xx in np.arange(draw_xa + 0.040 + 0.040 * (k % 2), draw_xa + (xb - xa) - 0.02, 0.080):
                deco("wall", (xx, h - 0.050 + 0.002, zf), (xx, h - 0.002, zf))


def build_wall(root):
    """`wall`: the mud-brick city wall along the back (z -1.45..-1.38, h 0.15, crenellations) with the blue `gate` in
    the middle (two towers 0.26 high, an arched wooden door). Only x -0.30..0.30 is drawn; the outer segments repeat
    the drawn stubs (remapped)."""
    mb = MB()
    z0, z1 = WALL_Z
    gx0, gx1, gh = GATE
    for s in (-1, 1):
        for a, b in ((0.14, 0.30), (0.30, 0.46), (0.46, 0.62)):
            xa, xb = (a, b) if s > 0 else (-b, -a)
            wall_block(mb, xa, xb, 0.14 if s > 0 else -0.30, deco_on=(a == 0.14))
    # the gate: two towers and the wall between them, glazed blue
    for tx0, tx1 in ((gx0, gx0 + 0.08), (gx1 - 0.08, gx1)):
        block(mb, tx0, tx1, 0.0, gh, z0 - 0.010, z1 + 0.020, "gate", cell=0.04, skip=("bottom",))
        x = tx0 + 0.004
        while x + 0.020 <= tx1:
            box(mb, x, x + 0.020, gh, gh + 0.022, z0, z1 + 0.020, "gate", skip=("bottom",))
            x += 0.030
        zf = z1 + 0.0205
        for h in (0.07, 0.15):                                                  # gold animal bands (drawn lines)
            deco("wall", (tx0 + 0.006, h, zf), (tx1 - 0.006, h, zf))
            deco("wall", (tx0 + 0.006, h + 0.025, zf), (tx1 - 0.006, h + 0.025, zf))
    block(mb, gx0 + 0.08, gx1 - 0.08, 0.0, 0.21, z0, z1 + 0.010, "gate", cell=0.04, skip=("bottom",))
    front_poly(mb, arch_pts(-0.045, 0.045, 0.110), z1 + 0.0112, "door")
    return make_obj("wall", mb, root, origin=(0.0, 0.0, (z0 + z1) / 2), smooth_angle=30)


# ============================================================================================ the gold statue
def build_statue(root):
    """`statue`: Nebuchadnezzar's gold statue (Daniel 3:1) on a two-step stone plinth: a crowned standing figure with
    folded hands, all gold; top 0.54 (inside the wide camera; LESSONS / PITFALLS S2: at the back)"""
    mb = MB()
    sx, sz = STATUE
    box(mb, sx - 0.090, sx + 0.090, 0.0, 0.045, sz - 0.090, sz + 0.090, "plinth", skip=("bottom",))
    box(mb, sx - 0.066, sx + 0.066, 0.045, 0.085, sz - 0.066, sz + 0.066, "plinth", skip=("bottom",))
    deco("statue", (sx - 0.086, 0.022, sz + 0.0905), (sx + 0.086, 0.022, sz + 0.0905))
    C = (sx, 0.0, sz)
    prof = [(0.0, 0.085), (0.052, 0.085), (0.054, 0.100), (0.048, 0.180), (0.042, 0.260), (0.040, 0.320),
            (0.047, 0.372), (0.040, 0.392), (0.022, 0.402), (0.013, 0.410)]
    lathe(mb, prof, "gold", C=C, seg=22, sv=0.72)
    sphere(mb, (sx, 0.437, sz), 0.031, "gold", seg=16, rings=10, sz=0.95)
    lumpy(mb, (sx, 0.413, sz + 0.018), 0.017, "gold", seg=10, rings=6, sh=1.4, sz=0.7, amp=0.10, seed=2.0)   # beard
    lathe(mb, [(0.0, 0.455), (0.030, 0.455), (0.029, 0.490), (0.022, 0.528), (0.0, 0.540)], "gold", C=C, seg=16)
    for s in (-1, 1):                                                                       # folded arms
        tube(mb, [(sx + s * 0.044, 0.372, sz), (sx + s * 0.046, 0.320, sz + 0.012), (sx + s * 0.016, 0.292, sz + 0.040)],
             [0.0125, 0.0115, 0.0105], "gold", seg=10)
    sphere(mb, (sx, 0.292, sz + 0.043), 0.014, "gold", seg=10, rings=6)
    zf = sz + 0.0395
    for h in (0.150, 0.230):                                                                # robe bands (drawn)
        deco("statue", (sx - 0.036, h, zf), (sx + 0.036, h, zf))
    for s in (-1, 1):                                                                       # eyes (drawn)
        deco("statue", (sx + s * 0.017, 0.444, sz + 0.0302), (sx + s * 0.006, 0.444, sz + 0.0302))
    deco("statue", (sx - 0.026, 0.470, sz + 0.0295), (sx + 0.026, 0.470, sz + 0.0295))      # crown band
    return make_obj("statue", mb, root, origin=(sx, 0.30, sz), smooth_angle=50)


# ============================================================================================ the furnace
def block_top_nr(mb, x0, x1, h0, h1, z0, z1, reg, cell=0.04):
    """block() whose top is a no-raster face (a named texel): in the furnace drawing's oblique view the wall tops are
    slivers of a few px, all outline, which the app's line eraser turns paper-white (LESSONS L55 / L61)"""
    block(mb, x0, x1, h0, h1, z0, z1, reg, cell=cell, skip=("bottom", "top"))
    old = mb.nr; mb.nr = True
    quad(mb, [(x0, h1, z0), (x1, h1, z0), (x1, h1, z1), (x0, h1, z1)], reg + "Top", (0, 1, 0))
    mb.nr = old


def build_furnace(root):
    """`furnace`: the king's brick kiln (Daniel 3:6, 19): a tall back wall with a chimney, two side walls stepping down
    toward the front, two front pillars (the door between them is wide open toward the viewer), a glowing coal floor
    (low in the middle, where the friends walk)"""
    mb = MB()
    x0, x1, zb, zf = FURN
    ix0, ix1, izb, izf = FURN_IN
    block_top_nr(mb, x0, x1, 0.0, 0.34, zb, izb, "brick")
    cx, cz, ch = CHIMNEY
    block_top_nr(mb, cx - 0.07, cx + 0.07, 0.34, ch, zb - 0.020, izb + 0.010, "brick")
    for wx0, wx1 in ((x0, ix0), (ix1, x1)):
        for (za, zb_), h in (((izb, -0.88), 0.30), ((-0.88, -0.76), 0.22), ((-0.76, -0.66), 0.14)):
            block_top_nr(mb, wx0, wx1, 0.0, h, za, zb_, "brick")
    for px0, px1 in PILLARS:
        block(mb, px0, px1, 0.0, 0.16, izf, zf, "brick", cell=0.04, skip=("bottom",))
        block_top_nr(mb, px0 - 0.004, px1 + 0.004, 0.16, 0.172, izf - 0.004, zf + 0.004, "brick", cell=0.02)
    # coal floor: a gridded sheet, low in the middle, heaped a little along the walls
    nx, nzs = 22, 18
    xs = np.linspace(ix0, ix1, nx + 1); zs = np.linspace(izb, zf, nzs + 1)

    def hh(x, z):
        d = min(x - ix0, ix1 - x, z - izb)
        return 0.003 + 0.007 * max(0.0, 1.0 - d / 0.035) + 0.0012 * nz(x * 70, z * 70)
    T = [[mb.v(x, hh(x, z), z) for z in zs] for x in xs]
    for i in range(nx):
        for j in range(nzs):
            mb.fo([T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]], "coal", (0, 1, 0), True)
    rnd = random.Random(5)
    for k in range(14):                                                    # ember cracks (drawn)
        x = rnd.uniform(ix0 + 0.03, ix1 - 0.03); z = rnd.uniform(izb + 0.03, zf - 0.03)
        a = rnd.uniform(0, TAU)
        deco("furnace", (x, hh(x, z) + 0.0008, z), (x + 0.020 * math.cos(a), hh(x, z) + 0.0008, z + 0.014 * math.sin(a)))
    # brick courses on the faces the drawing sees (front faces, drawn)
    for h in np.arange(0.060, 0.34, 0.060):
        deco("furnace", (ix0 + 0.002, h, izb + 0.0006), (ix1 - 0.002, h, izb + 0.0006))
    for px0, px1 in PILLARS:
        for h in np.arange(0.060, 0.16, 0.060):
            deco("furnace", (px0 + 0.002, h, zf + 0.0006), (px1 - 0.002, h, zf + 0.0006))
    for h in np.arange(0.400, ch, 0.060):
        deco("furnace", (cx - 0.068, h, izb + 0.0106), (cx + 0.068, h, izb + 0.0106))
    return make_obj("furnace", mb, root, origin=(FURN_C[0], 0.0, FURN_C[1]), smooth_angle=30)


def flame_rig(root, name, flames, base_h, mesh_name, nr):
    fx, fz = FURN_C
    bones = [(name + "Root", (fx, 0.0, fz), (fx, 0.03, fz), None)]
    for k, (x, z, H, r) in enumerate(flames):
        b0 = base_h(k)
        bones.append(("%s%d" % (name, k + 1), (x, b0, z), (x, b0 + H, z), name + "Root"))
    rig = make_rig(name, root, (fx, 0.0, fz), bones)
    mb = MB()
    mb.nr = nr
    for k, (x, z, H, r) in enumerate(flames):
        mb.bone = "%s%d" % (name, k + 1)
        b0 = base_h(k)
        prof = [(0.0, b0 - 0.002), (r * 0.80, b0 + 0.002), (r, b0 + H * 0.12), (r * 0.80, b0 + H * 0.45),
                (r * 0.42, b0 + H * 0.72), (r * 0.12, b0 + H * 0.93), (0.0, b0 + H)]
        lathe(mb, prof, "flame", C=(x, 0.0, z), seg=10, sx=1.0, sv=0.8,
              rfun=lambda t, i, j, k=k: 1.0 + 0.10 * math.sin(3 * t + k))
    mb.bone = None
    ob = skin(make_obj(mesh_name, mb, rig, origin=(fx, 0.0, fz), smooth_angle=70), rig)
    return rig, ob


def build_fire(root):
    """armature `fire` (bones fire1..12) with the skinned `fireFlame`: the furnace's everyday flames along its inner
    back and side walls (printed in the furnace drawing)"""
    return flame_rig(root, "fire", FLAMES, lambda k: 0.006, "fireFlame", False)


def build_blaze(root):
    """armature `blaze` (hidden until S06): tall flames along the walls, on the front pillars and out of the chimney;
    no raster: the furnace drawing's flame texel"""
    fl = list(BLAZE) + [(CHIMNEY[0] - 0.03, CHIMNEY[1], 0.16, 0.030), (CHIMNEY[0] + 0.03, CHIMNEY[1], 0.13, 0.026)]
    nb = len(BLAZE)
    return flame_rig(root, "blaze", fl,
                     lambda k: (0.170 if k in (nb - 2, nb - 1) else (CHIMNEY[2] if k >= nb else 0.006)),
                     "blazeFlame", True)


def anim_flames(rig, name, amp=1.0):
    n = 2 * FPS

    def fn(b, u):
        if not b.startswith(name) or b.endswith("Root"):
            return None
        k = int(b[len(name):])
        s = math.sin
        st = 1.0 + amp * (0.16 * s(TAU * 2 * u + k) + 0.07 * s(TAU * 5 * u + 2.1 * k))
        sw = 1.0 - 0.06 * s(TAU * 3 * u + 0.6 * k)
        return ((0, 0, 1) if k % 2 else (1, 0, 0), math.radians(amp * (6 * s(TAU * 3 * u + 1.3 * k) + 3 * s(TAU * 4 * u + k))),
                (sw, st, sw))
    return key_pose(rig, n, fn, "fire_flicker" if name == "fire" else "blaze_roar")


# ============================================================================================ the king's dais
def build_dais(root):
    """`dais`: two low stone steps (top 0.03, where the king stands) and a gold throne with a red cushion behind him"""
    mb = MB()
    dx, dz = DAIS
    box(mb, dx - 0.120, dx + 0.120, 0.0, 0.015, dz - 0.110, dz + 0.100, "dais", skip=("bottom",))
    box(mb, dx - 0.085, dx + 0.085, 0.015, DAIS_Y, dz - 0.098, dz + 0.070, "dais", skip=("bottom",))
    box(mb, dx - 0.050, dx + 0.050, DAIS_Y, 0.082, dz - 0.092, dz - 0.050, "throne", skip=("bottom",))
    box(mb, dx - 0.055, dx + 0.055, DAIS_Y, 0.200, dz - 0.098, dz - 0.084, "throne", skip=("bottom",))
    for s in (-1, 1):
        box(mb, dx + s * 0.050 - 0.008, dx + s * 0.050 + 0.008, 0.082, 0.112, dz - 0.092, dz - 0.054, "throne",
            skip=("bottom",))
        sphere(mb, (dx + s * 0.052, 0.208, dz - 0.091), 0.011, "throne", seg=10, rings=6)
    box(mb, dx - 0.043, dx + 0.043, 0.082, 0.094, dz - 0.084, dz - 0.054, "cushion", skip=("bottom",), smooth=True)
    box(mb, dx - 0.044, dx + 0.044, 0.100, 0.186, dz - 0.084, dz - 0.076, "cushion", skip=("bottom",), smooth=True)
    return make_obj("dais", mb, root, origin=(dx, 0.0, dz), smooth_angle=30)


# ============================================================================================ palms
def palm(mb):
    """one date palm in local coords at the origin (drawn once: every palm is the same palm)"""
    tube(mb, [(0.0, 0.0, 0.0), (0.010, 0.12, 0.0), (0.020, 0.24, 0.0), (0.016, 0.345, 0.0)],
         [0.015, 0.013, 0.011, 0.010], "palmTrunk", seg=8)
    for h in np.arange(0.050, 0.33, 0.070):                               # trunk rings (drawn)
        x = 0.020 * h / 0.24
        deco("palm", (x - 0.012, h, 0.0125), (x + 0.012, h + 0.004, 0.0125))
    top = Vector((0.016, 0.345, 0.0))
    for k in range(6):
        a = TAU * k / 6 + 0.3
        d = Vector((math.cos(a), 0.0, math.sin(a) * 0.55))
        pts = [top, top + d * 0.060 + Vector((0, 0.030, 0)), top + d * 0.115 + Vector((0, 0.020, 0)),
               top + d * 0.160 - Vector((0, 0.030, 0))]
        blade(mb, [tuple(p) for p in pts], [0.024, 0.066, 0.050, 0.0], "palmLeaf", nrm=(0, 1, 0))


def build_palms(root):
    """`palms`: three date palms at the page sides (never in front of a mark)"""
    mb = MB()
    for k, (x, z) in enumerate(PALMS):
        i0 = len(mb.V)
        palm(mb)
        for i in range(i0, len(mb.V)):
            vx, vh, vz = mb.V[i]
            mb.V[i] = (vx + x, vh, vz + z)
        mb.remap((x, 0.0, z), (0.0, 0.0, 0.0), 1.0, i0)
    return make_obj("palms", mb, root, origin=(PALMS[0][0], 0.0, PALMS[0][1]), smooth_angle=60, merge=False)


# ============================================================================================ the bowing crowd (hidden)
def _cb_pitch(arm, name, deg):
    """rotate a pose bone (with its children) about the world X axis through its head"""
    pb = arm.pose.bones[name]
    M = pb.matrix.copy(); hd = M.translation.copy()
    pb.matrix = Matrix.Translation(hd) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-hd) @ M
    bpy.context.view_layer.update()


def _cb_pitch_to(arm, name, deg):
    """pitch a bone so that, seen from the side, it makes `deg` with forward (-Y in Blender; + = up)"""
    pb = arm.pose.bones[name]
    d = (pb.tail - pb.head).normalized()
    _cb_pitch(arm, name, -(deg - math.degrees(math.atan2(d.z, -d.y))))


def _cb_aim(arm, name, target):
    pb = arm.pose.bones[name]
    q = (pb.tail - pb.head).normalized().rotation_difference(Vector(target).normalized())
    M = pb.matrix.copy(); hd = M.translation.copy()
    pb.matrix = Matrix.Translation(hd) @ q.to_matrix().to_4x4() @ Matrix.Translation(-hd) @ M
    bpy.context.view_layer.update()


def _cb_reach(arm, side, target, out_sign):
    """two-bone reach: upper arm + forearm put the wrist on `target`, the elbow bent outward and up"""
    ua, fa = arm.pose.bones["upperArm" + side], arm.pose.bones["forearm" + side]
    S, T = ua.head.copy(), Vector(target)
    a, b = (ua.tail - ua.head).length, (fa.tail - fa.head).length
    L = min((T - S).length, (a + b) * 0.999); dn = (T - S).normalized()
    A = math.acos(max(-1.0, min(1.0, (a * a + L * L - b * b) / (2 * a * L))))
    pole = Vector((out_sign, 0.0, 0.6)); pole = (pole - dn * pole.dot(dn)).normalized()
    E = S + (dn * math.cos(A) + pole * math.sin(A)) * a
    _cb_aim(arm, "upperArm" + side, E - S)
    _cb_aim(arm, "forearm" + side, T - fa.head)


def _cb_pose_bow(arm, bow):
    """kneeling on the heels (knees on the page, shins flat behind, soles up), bowed toward the page by `bow` degrees,
    hands flat on the page in front of the head"""
    for s in "LR":
        _cb_pitch_to(arm, "thigh" + s, -22.0)
        _cb_pitch_to(arm, "shin" + s, 184.0)
        _cb_pitch_to(arm, "foot" + s, 180.0)
        _cb_pitch_to(arm, "toe" + s, 180.0)
    knee = min(arm.pose.bones["shin" + s].head.z for s in "LR")
    pb = arm.pose.bones["root"]
    pb.matrix = Matrix.Translation((0.0, 0.0, -(knee - 0.011))) @ pb.matrix
    bpy.context.view_layer.update()
    _cb_pitch(arm, "spine", bow * 0.62); _cb_pitch(arm, "chest", bow * 0.38)
    _cb_pitch(arm, "neck", 14.0); _cb_pitch(arm, "head", 12.0)
    hy = arm.pose.bones["head"].tail.y
    for s, sg in (("L", 1), ("R", -1)):
        sh = arm.pose.bones["upperArm" + s].head
        _cb_reach(arm, s, (sh.x + sg * 0.012, hy - 0.020, 0.010), sg)
        _cb_aim(arm, "hand" + s, (sg * 0.05, -1.0, -0.12))
        _cb_aim(arm, "fingers" + s, (sg * 0.05, -1.0, -0.10))
        _cb_aim(arm, "fingerTips" + s, (sg * 0.05, -1.0, -0.05))


def _cb_regions():
    """the character ID map (front-ortho render at the sheet places): packed rgb -> its id entry"""
    j = json.load(open(os.path.join(MODEL, "id_characters_2x.json")))
    img = bpy.data.images.load(os.path.join(MODEL, "id_characters_2x.png"))
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    rgb = np.round(px[:, :, :3] * 255).astype(np.int64)
    key = np.where(px[:, :, 3] > 0.5, (rgb[:, :, 0] << 16) | (rgb[:, :, 1] << 8) | rgb[:, :, 2], -1)
    return key, {(c["rgb"][0] << 16) | (c["rgb"][1] << 8) | c["rgb"][2]: c for c in j["ids"]}


def crowd_body(who, bow, regmap):
    """One bowing person from the cast's own David body: import model/<who>.glb, move the skirt below the waist onto
    the hips (the export lets the chest / shoulder bones win part of it, so a deep bow swings the hem up behind like a
    sail, LESSONS L64), pose `_cb_pose_bow`, squash what follows the shins onto the page, read each face's region
    from the character ID map (votes at the UV centre and towards its corners) and decimate to CROWD_TRIS.
    Returns design-space vertices (facing +z, hips at the origin), triangles and their crowd region names."""
    before = {c: set(getattr(bpy.data, c)) for c in ("objects", "meshes", "materials", "images", "armatures")}
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODEL, who + ".glb"))
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o not in before["objects"]][0]
    body = [o for o in arm.children if o.type == 'MESH'][0]
    vg = body.vertex_groups
    upper = {g.index for g in vg if g.name in ("spine", "chest", "neck", "head", "shoulderL", "shoulderR")}
    waist = arm.data.bones["spine"].head_local.z + 0.002
    for v in body.data.vertices:
        mv = sum(g.weight for g in v.groups if g.group in upper)
        if (body.matrix_world @ v.co).z < waist and mv > 0:
            for g in [g for g in v.groups if g.group in upper]:
                vg[g.group].remove([v.index])
            vg["hips"].add([v.index], mv, 'ADD')
    _cb_pose_bow(arm, bow)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(body.matrix_world)
    legs = {g.index for g in vg if g.name.startswith(("shin", "foot", "toe"))}
    for v, v0 in zip(me.vertices, body.data.vertices):
        w = min(1.0, sum(g.weight for g in v0.groups if g.group in legs))
        v.co.z = max(v.co.z * (1.0 - 0.7 * w), 0.0015)
    key, by_key = _cb_regions()
    h, w = key.shape
    uv = me.uv_layers.active.data
    names, regs, miss = [], [], 0
    for p in me.polygons:
        cu = sum((uv[li].uv for li in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
        votes = {}
        for s in [cu] + [cu * 0.6 + uv[li].uv * 0.4 for li in p.loop_indices]:
            c = by_key.get(int(key[min(h - 1, max(0, int(s.y * h))), min(w - 1, max(0, int(s.x * w)))]))
            if c and c["char"] == who:
                votes[c["region"]] = votes.get(c["region"], 0) + 1
        r = max(votes, key=votes.get) if votes else "skin"
        miss += not votes
        if r not in names:
            names.append(r)
        regs.append(names.index(r))
    for n in names:
        me.materials.append(bpy.data.materials.new("cb_" + n))
    me.polygons.foreach_set("material_index", regs)
    ob = link(bpy.data.objects.new("cb_" + who, me))
    dec = ob.modifiers.new("dec", 'DECIMATE'); dec.ratio = min(1.0, CROWD_TRIS / len(me.polygons))
    dec.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    m2.calc_loop_triangles()
    V = [(v.co.x, v.co.z, -v.co.y) for v in m2.vertices]
    T = [(tuple(t.vertices), regmap.get(names[t.material_index], CROWD_BASE.get(names[t.material_index], "crSkin")))
         for t in m2.loop_triangles]
    bpy.data.meshes.remove(m2)
    for c, old in before.items():
        coll = getattr(bpy.data, c)
        for d in [d for d in coll if d not in old]:
            coll.remove(d)
    print("CROWD_BODY", who, bow, "tris", len(T), "regions", names, "unmapped", miss)
    return V, T


def build_crowd(root):
    """`crowd` (hidden S01, shown S02-S04): six people of Babylon kneeling and bowing low to the statue (Daniel 3:7),
    the cast's own David bodies posed by `crowd_body` (so they read as people on a phone, not as round lumps), each
    facing the statue. Not printed: their regions take named texels of printed set regions (CONSTS["crowd"]).
    Needs model/{shadrach,meshach,abednego}.glb and model/id_characters_2x.* (build the characters first)."""
    sc = bpy.context.scene
    keep = (sc.render.fps, sc.frame_start, sc.frame_end)
    mb = MB()
    mb.nr = True
    for (x, z), (who, bow, cols) in zip(CROWD, CROWD_CAST):
        V, T = crowd_body(who, bow, {**CROWD_BASE, **cols})
        i0 = len(mb.V)
        for p in V:
            mb.v(*p)
        for (a, b, c), reg in T:
            pa, pb, pc = (Vector(mb.V[i0 + i]) for i in (a, b, c))
            mb.fo([i0 + a, i0 + b, i0 + c], reg, tuple((pb - pa).cross(pc - pa)), smooth=True)
        d = (STATUE[0] - x, STATUE[1] - z)
        mb.transform(yaw_fn(x, z, math.atan2(-d[0], d[1])), i0)
    sc.render.fps, sc.frame_start, sc.frame_end = keep
    return make_obj("crowd", mb, root, origin=(-0.33, 0.0, -0.68), smooth_angle=60, merge=False)


# ============================================================================================ the plain swatch (template)
def tpl_plain():
    """template (not exported): the `plain` drawing = the colouring swatches of the ground: a big patch of sand, a
    stone, a dry grass tuft and a strip of the paved road"""
    mb = MB()
    sand = [(-0.21, 0.0), (0.06, 0.0), (0.06, 0.120), (0.02, 0.134), (-0.08, 0.138), (-0.17, 0.132), (-0.21, 0.118)]
    front_poly(mb, sand, 0.0, "sand")
    road = [(0.085, 0.0), (0.205, 0.0), (0.205, 0.132), (0.085, 0.132)]
    front_poly(mb, road, 0.0, "road")
    deco("plain", (0.087, 0.030, 0.0006), (0.203, 0.030, 0.0006))      # one paving joint (the swatch stays clean)
    deco("plain", (0.145, 0.002, 0.0006), (0.145, 0.028, 0.0006))
    lumpy(mb, (0.010, 0.026, 0.030), 0.028, "stone", seg=16, rings=8, sh=0.85, sx=1.25, amp=0.04, seed=3.0)
    bx, by = -0.150, 0.004                                   # one dry grass clump: a single zig-zag outline
    tuft = [(bx - 0.036, by), (bx + 0.040, by), (bx + 0.050, by + 0.044), (bx + 0.024, by + 0.022),
            (bx + 0.022, by + 0.062), (bx + 0.006, by + 0.028), (bx - 0.002, by + 0.074), (bx - 0.012, by + 0.028),
            (bx - 0.026, by + 0.060), (bx - 0.026, by + 0.022), (bx - 0.052, by + 0.046)]
    front_poly(mb, tuft, 0.020, "tuft")
    return make_obj("tpl_plain", mb, None, smooth_angle=70)


# ============================================================================================ tufts (detail pass)
def build_tufts(root):
    """`tufts` (the 2026-12-02 detail pass, nt's meadow on a dry plain): dry grass tufts over the sand, denser along the
    road edges, a few green ones, stones here and there and along the road, a few small red and gold flowers. No
    raster: blades take the plain's tuft texel (dry) or the palm leaf's (green), stones the plain's stone, flowers the
    cushion's and the statue's gold, so every colour still comes from the page. Clear of every mark and walk (0.03),
    of every footprint (+0.012) and of the wall."""
    rnd = random.Random(31)
    mb = MB()
    mb.nr = True
    rps = road_polys(); feat = [np.asarray(p) for p in FEATURES]
    x0, x1, z0, z1 = PAGE_RECT

    def edge_d(x, z):
        P = np.array([[x, z]])
        d = min(float(_edge_dist(P, p)[0]) for p in rps)
        return -d if any(in_poly((x, z), p) for p in rps) else d

    def feat_ok(x, z, m):
        P = np.array([[x, z]])
        return all(not in_poly((x, z), p) and float(_edge_dist(P, p)[0]) > m for p in feat)

    def ground_h(x, z):
        return 0.0009 if edge_d(x, z) < 0 else 0.0005 + sand_relief(x, z, rps, feat)

    def blade_tri(base, yaw, tilt, h, w, reg):
        bx, bz = base
        y0 = ground_h(bx, bz) - 0.0004
        dx, dz = math.cos(yaw), math.sin(yaw)
        sx, sz = -dz, dx
        tip = (bx + dx * h * tilt, y0 + h, bz + dz * h * tilt)
        L = (bx - sx * w / 2, y0, bz - sz * w / 2); R = (bx + sx * w / 2, y0, bz + sz * w / 2)
        n = Vector((dx * 0.9, -tilt * 0.4 + 0.25, dz * 0.9))
        for sgn in (1, -1):
            mb.fo([mb.v(*L), mb.v(*R), mb.v(*tip)], reg, tuple(n * sgn))

    def tuft(x, z, scale, green=0.12):
        nb = 3 if rnd.random() < 0.5 else 4
        a0 = rnd.uniform(0, TAU)
        reg = "blade" if rnd.random() < green else "dry"
        for k in range(nb):
            a = a0 + TAU * k / nb + rnd.uniform(-0.5, 0.5)
            r = rnd.uniform(0.0008, 0.0030) * scale
            h = rnd.uniform(0.0060, 0.0115) * scale
            w = rnd.uniform(0.0028, 0.0040) * min(1.3, scale)
            blade_tri((x + r * math.cos(a), z + r * math.sin(a)), a, rnd.uniform(0.30, 0.65), h, w, reg)

    n_t = n_s = n_f = 0
    step = 0.026

    def patch(x, z):
        return min(1.0, max(0.0, 0.45 + 0.30 * math.sin(10.0 * x + 0.4) * math.sin(8.0 * z + 1.7)
                            + 0.25 * math.sin(21.0 * x - 15.0 * z + 0.9)))
    for j, z in enumerate(np.arange(WALL_Z[1] + 0.03, z1 - 0.008, step)):
        for x in np.arange(x0 + 0.010 + (j % 2) * step / 2, x1 - 0.008, step):
            x_ = float(x + rnd.uniform(-0.4, 0.4) * step); z_ = float(z + rnd.uniform(-0.4, 0.4) * step)
            if not (x0 + 0.008 < x_ < x1 - 0.008 and z0 < z_ < z1 - 0.008):
                continue
            e = edge_d(x_, z_)
            if e < 0.004 or not feat_ok(x_, z_, 0.012) or clear_dist(x_, z_) < 0.030:
                continue
            g = patch(x_, z_)
            if rnd.random() < 0.20 + 0.45 * g:
                tuft(x_, z_, rnd.uniform(0.80, 1.05) * (0.85 + 0.35 * g)); n_t += 1
            if rnd.random() < 0.030:
                gy = ground_h(x_ + 0.008, z_ - 0.006)
                lumpy(mb, (x_ + 0.008, gy, z_ - 0.006), rnd.uniform(0.0040, 0.0070), "stone", seg=6, rings=3,
                      sh=0.55, amp=0.28, seed=rnd.uniform(0, 50), smooth=True, flat_bottom=gy); n_s += 1
            if rnd.random() < 0.012 and clear_dist(x_, z_) > 0.05:
                c = (x_ - 0.006, z_ + 0.005); hh = ground_h(*c) + rnd.uniform(0.005, 0.008)
                reg = "flower" if rnd.random() < 0.6 else "bloom"
                for k in range(5):
                    a = TAU * k / 5 + rnd.uniform(-0.2, 0.2)
                    p0 = (c[0], hh, c[1]); p1 = (c[0] + 0.0038 * math.cos(a - 0.45), hh + 0.0006, c[1] + 0.0038 * math.sin(a - 0.45))
                    p2 = (c[0] + 0.0038 * math.cos(a + 0.45), hh + 0.0006, c[1] + 0.0038 * math.sin(a + 0.45))
                    for sgn in (1, -1):
                        mb.fo([mb.v(*p0), mb.v(*p1), mb.v(*p2)], reg, (0, sgn, 0))
                blade_tri((c[0], c[1]), rnd.uniform(0, TAU), 0.1, hh - ground_h(*c), 0.0012, "blade"); n_f += 1
    for poly in rps:                                   # the road's soft border: tufts and stones along both edges
        ring = _resample(np.asarray(poly), 0.018)
        for i, (x, z) in enumerate(ring):
            x = float(x) + rnd.uniform(-0.004, 0.004); z = float(z) + rnd.uniform(-0.004, 0.004)
            if not (x0 + 0.008 < x < x1 - 0.008 and z0 < z < z1 - 0.008) or z < WALL_Z[1] + 0.02:
                continue
            if not feat_ok(x, z, 0.010) or clear_dist(x, z) < 0.030:
                continue
            if rnd.random() < 0.55:
                tuft(x, z, rnd.uniform(1.0, 1.35), green=0.05); n_t += 1
            if rnd.random() < 0.30:
                gy = ground_h(x, z)
                lumpy(mb, (x, gy, z), rnd.uniform(0.0035, 0.0065), "stone", seg=6, rings=3, sh=0.5,
                      amp=0.30, seed=rnd.uniform(0, 50), smooth=True, flat_bottom=gy); n_s += 1
    print("TUFTS", n_t, "tufts", n_s, "stones", n_f, "flowers", len(mb.F), "faces")
    return make_obj("tufts", mb, root, smooth_angle=30, merge=False)


# ============================================================================================ ground
def road_polys():
    return [strip_poly(catmull(ROAD, 0.010), ROAD_W, ROAD_W)]


def _circle(c, r, n=20):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def _rect(x0, x1, z0, z1):
    return np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)])


FEATURES = [_rect(-0.62, 0.62, WALL_Z[0] - 0.02, WALL_Z[1] + 0.03), _rect(GATE[0], GATE[1], WALL_Z[0], WALL_Z[1] + 0.05),
            _rect(STATUE[0] - 0.09, STATUE[0] + 0.09, STATUE[1] - 0.09, STATUE[1] + 0.09),
            _rect(FURN[0], FURN[1], FURN[2] - 0.03, FURN[3]),
            _rect(DAIS[0] - 0.12, DAIS[0] + 0.12, DAIS[1] - 0.11, DAIS[1] + 0.10)] + \
           [_circle(p, 0.03) for p in PALMS] + \
           [_circle((c[0] + 0.045 * u[0], c[1] + 0.045 * u[1]), 0.10) for c in CROWD           # each body, hands
            for u in [(lambda dx, dz: (dx / math.hypot(dx, dz), dz / math.hypot(dx, dz)))(STATUE[0] - c[0],  # ahead
                                                                                       STATUE[1] - c[1])]]


def sand_relief(x, z, rps, feat):
    """gentle dunes of the sand (<= 0.006), flat within 0.06..0.16 of every mark, path, road and footprint"""
    d = clear_dist(x, z)
    P = np.array([[x, z]])
    for p in rps + feat:
        d = min(d, float(_edge_dist(P, p)[0]) if not in_poly((x, z), p) else 0.0)
    w = min(1.0, max(0.0, (d - 0.06) / 0.10)); w = w * w * (3 - 2 * w)
    n = 0.5 + 0.30 * math.sin(7.0 * x + 1.1) * math.sin(6.0 * z + 0.2) + 0.20 * math.sin(13 * x - 9 * z + 2.0)
    return 0.006 * w * min(1.0, max(0.0, n))


def build_ground(root):
    """`ground`: ONE mesh over the whole page rectangle (no holes), zones sand / road (separate vertices at the zone
    border), gentle dunes (<= 0.006) on the sand only"""
    rps = road_polys()
    x0, x1, z0, z1 = PAGE_RECT
    outlines = [_resample(np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)]), 0.02)]
    outlines += [_resample(p, 0.010) for p in rps]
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
        return "road" if any(in_poly(c, p) for p in rps) else "sand"
    base = {"sand": 0.0005, "road": 0.0009}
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
                if reg == "sand":
                    if i not in hcache:
                        hcache[i] = sand_relief(x, z, rps, feat)
                    hh = base[reg] + hcache[i]
                else:
                    hh = base[reg]
                idx[reg][i] = mb.v(x, hh, z)
            q.append(idx[reg][i])
        mb.fo(q, reg, UP, True)
    return make_obj("ground", mb, root, smooth_angle=35)


# ============================================================================================ drawings / UV
def _chars_proposal():
    """the cast boxes on the sheet (art units): bottom row y 0..0.35 across, the king's box (CONTRACT §2)"""
    return {"shadrach": {"sheetX": -0.34, "sheetY": 0.015, "height": 0.300, "box": [-0.485, 0.0, -0.17, 0.35]},
            "meshach": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.306, "box": [-0.17, 0.0, 0.17, 0.35]},
            "abednego": {"sheetX": 0.34, "sheetY": 0.015, "height": 0.294, "box": [0.17, 0.0, 0.485, 0.35]},
            "king": {"sheetX": 0.29, "sheetY": 0.385, "height": 0.324, "box": [0.16, 0.38, 0.42, 0.75]}}


def _chars_file():
    p = os.path.join(MODEL, "regions_characters.json")
    try:
        rc = json.load(open(p))
        return {c: {"sheetX": rc["sheet"][c]["sheetX"], "sheetY": rc["sheet"][c]["sheetY"], "height": v.get("height"),
                    "box": v["bboxSheet"]} for c, v in rc["characters"].items() if c in rc.get("sheet", {})}
    except Exception:
        return {}


CHAR_PROPOSAL = _chars_proposal()
CHARS_FROM_FILE = _chars_file()
DRAWINGS = {
    "statue":  dict(P_FRONT(), scale=1.45, cx=-0.375, y0=0.400, decorOnly=["gold", "plinth"], members=["statue"]),
    "furnace": dict(P_OBL(0.0, 0.30), scale=1.50, cx=-0.070, y0=0.400, decorOnly=["brick", "coal", "flame"],
                    members=["furnace", "fireFlame"]),
    "wall":    dict(P_FRONT(), scale=2.00, cx=-0.240, y0=0.865, decorOnly=["wall", "gate", "door"], members=["wall"]),
    "palm":    dict(P_FRONT(), scale=1.50, cx=0.118, y0=0.865, decorOnly=["palmTrunk", "palmLeaf"], members=["palms"]),
    "dais":    dict(P_OBL(0.0, 0.35), scale=1.10, cx=0.350, y0=0.790, decorOnly=["throne"], members=["dais"]),
    "plain":   dict(P_FRONT(), scale=1.00, cx=-0.215, y0=1.045, decorOnly=["road"], members=[]),
}
TEMPLATES = {"plain": []}
CONSTS = {"blazeFlame": {"flame": ("furnace", "flame")}, "furnace": {"brickTop": ("furnace", "brick")},
          "crowd": {"crSkin": ("wall", "wall"), "crHair": ("wall", "door"), "crRed": ("dais", "cushion"),
                    "crBrick": ("furnace", "brick"), "crGold": ("statue", "gold"), "crOchre": ("dais", "throne"),
                    "crStone": ("plain", "stone"), "crCream": ("dais", "dais")},
          "tufts": {"dry": ("plain", "tuft"), "blade": ("palm", "palmLeaf"), "stone": ("plain", "stone"),
                    "flower": ("dais", "cushion"), "bloom": ("statue", "gold")}}
ZONES = {"ground": {"sand": ("plain", "sand"), "road": ("plain", "road")}}
ZONE_BOX = {"sand": PAGE_RECT, "road": None}
RS = [1]
ORDER = ["ground", "wall", "statue", "furnace", "fire", "blaze", "dais", "palms", "crowd", "tufts"]
MESH_OF = {"fire": "fireFlame", "blaze": "blazeFlame"}
HIDDEN = ["crowd", "blaze"]
ANIMS = {"fire_flicker": {"node": "fire", "mesh": "fireFlame", "length": 2.0},
         "blaze_roar": {"node": "blaze", "mesh": "blazeFlame", "length": 2.0}}


def regid_map(regname):
    return {k: r for r, k in regname.items() if k}


def clean_rects(idb, regname, crease, keys, margin=7):
    """largest axis-aligned rectangle of clean paint (>= margin px from any other id, paper or drawn line) inside each
    printed region `key`; returns {key: (u0, v0, u1, v1)} in art UV, and the pixel boxes"""
    rid = regid_map(regname)
    edge = np.zeros_like(idb, bool)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        edge |= idb != shift(idb, dy, dx)
    ink = dilate(edge | crease, margin)
    out, pxbox = {}, {}
    for key in keys:
        m = (idb == rid[key]) & ~ink
        ys, xs = np.nonzero(m)
        if not len(ys):
            continue
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        r = largest_rect(m[y0:y1, x0:x1])
        if r is None:
            continue
        ry0, rx0, ry1, rx1 = r
        hh, ww = ry1 - ry0, rx1 - rx0
        if ww > 3 * hh:                                   # keep it from being a sliver (centre crop)
            c = (rx0 + rx1) / 2; rx0, rx1 = int(c - 1.5 * hh), int(c + 1.5 * hh)
        if hh > 3 * ww:
            c = (ry0 + ry1) / 2; ry0, ry1 = int(c - 1.5 * ww), int(c + 1.5 * ww)
        X0, X1, Y0, Y1 = x0 + rx0 + 0.5, x0 + rx1 - 0.5, y0 + ry0 + 0.5, y0 + ry1 - 0.5
        out[key] = ((X0 - ART[0]) / ART[2], 1.0 - (Y1 - ART[1]) / ART[3], (X1 - ART[0]) / ART[2], 1.0 - (Y0 - ART[1]) / ART[3])
        pxbox[key] = (int(X0), int(Y0), int(X1), int(Y1))
    return out, pxbox


def largest_rect(m):
    H, W = m.shape
    h = np.zeros(W + 1, int)
    best, box_ = 0, None
    for y in range(H):
        h[:W] = np.where(m[y], h[:W] + 1, 0)
        st = []
        for x in range(W + 1):
            cur = int(h[x]); start = x
            while st and st[-1][1] >= cur:
                s, hh = st.pop()
                a = hh * (x - s)
                if a > best:
                    best, box_ = a, (y - hh + 1, s, y + 1, x)
                start = s
            st.append((start, cur))
    return box_


def zone_uvs(objs, rects):
    """ground zones and the hills: per-vertex UV = affine map of the zone's page box into its swatch rectangle"""
    rp = road_polys()
    allr = np.concatenate(rp)
    road_box = (float(allr[:, 0].min()), float(allr[:, 0].max()), float(allr[:, 1].min()), float(allr[:, 1].max()))
    boxes = dict(ZONE_BOX); boxes["road"] = road_box
    used = {}
    for name, zmap in ZONES.items():
        ob = objs[name]; me = ob.data
        P = P_OF[name]; regs = REG_OF[name]
        lay = me.uv_layers["UVMap"].data
        uvv = np.zeros((len(P), 2))
        for p in me.polygons:
            reg = regs[p.index]
            key = zmap[reg]
            u0, v0, u1, v1 = rects[key]
            for li, vi in zip(p.loop_indices, p.vertices):
                x, hgt, z = P[vi]
                if name == "hills":
                    s = (x - PAGE_RECT[0]) / (PAGE_RECT[1] - PAGE_RECT[0]); t = min(1.0, max(0.0, hgt / 0.18))
                else:
                    bx0, bx1, bz0, bz1 = boxes[reg]
                    s = min(1.0, max(0.0, (x - bx0) / (bx1 - bx0))); t = min(1.0, max(0.0, (bz1 - z) / (bz1 - bz0)))
                lay[li].uv = (u0 + s * (u1 - u0), v0 + t * (v1 - v0))
            used.setdefault("%s/%s" % (name, reg), key)
    return used, boxes


def fix_faces(objs, idb, regname, crease):
    """faces nearly edge-on to their drawing's view (|n . d| < 0.22), and faces whose centre lands on another region
    of their own drawing (hidden behind it there: would print it through), take a clean texel deep inside their own
    region; no-raster faces take their named texel (CONSTS)"""
    tex = safe_texels(idb, regname, crease)
    rid = regid_map(regname)
    H, W = idb.shape
    count, missing, hidden = {}, set(), {}
    for name, ob in objs.items():
        if ob.type != 'MESH' or name in ZONES:
            continue
        g = drawing_of(name)
        me = ob.data; lay = me.uv_layers["UVMap"].data
        P = P_OF[name]; nr = NR_OF[name]; regs = REG_OF[name]
        dsp = DRAWINGS[g] if g else None
        dv = np.array(dsp["D"], float) / np.linalg.norm(dsp["D"]) if g else None
        n = 0; nh = 0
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
                    nn += np.cross(Q[i], Q[(i + 1) % len(Q)])
                L = np.linalg.norm(nn)
                key = (g, reg)
                if not (L < 1e-12 or abs(nn @ dv) / L < 0.22):
                    uv = uv_of(dsp, Q.mean(0)[None])[0]
                    X, Y = to_px(uv[0], uv[1])
                    xi, yi = int(X), int(Y)
                    if 0 <= xi < W and 0 <= yi < H and idb[yi, xi] == rid.get(key, -1):
                        continue
                    nh += 1
            uv = tex.get(key)
            if uv is None:
                missing.add((name, reg)); continue
            for li in p.loop_indices:
                lay[li].uv = uv
            n += 1
        if n:
            count[name] = n
        if nh:
            hidden[name] = nh
    return count, sorted(missing), tex, hidden


def write_set_id(idb2, regname, crease2, tex, rects, used):
    H, W = idb2.shape
    a = np.zeros((H, W, 4), np.float32)
    a[..., 0] = idb2 / 255.0; a[..., 1] = crease2.astype(np.float32); a[..., 3] = 1.0
    save_png(a, os.path.join(MODEL, "set_id_2x.png"))
    ids = []
    zone_users = {}
    for zk, key in used.items():
        zone_users.setdefault(key, set()).add(zk.split("/")[0])
    for rid, key in regname.items():
        if not key:
            continue
        g, reg = key
        nodes = [n for n in DRAWINGS[g]["members"]] + list(TEMPLATES.get(g, ())) + \
            sorted(n for n, c in CONSTS.items() if (g, reg) in c.values()) + sorted(zone_users.get(key, ()))
        ids.append({"id": rid, "char": "set", "part": g, "region": reg, "hex": COLOURS.get(reg, "#FFFFFF"),
                    "nodes": sorted(set(nodes), key=nodes.index)})
    const = []
    for name, m in CONSTS.items():
        for reg, key in m.items():
            if key in tex:
                const.append({"node": "%s/%s" % (name, reg), "uv": [round(c, 5) for c in tex[key]], "region": key[1]})
    for zk, key in used.items():                              # the zone rectangles: corners + centre are checked
        u0, v0, u1, v1 = rects[key]
        for tag, (u, v) in (("c", ((u0 + u1) / 2, (v0 + v1) / 2)), ("00", (u0, v0)), ("11", (u1, v1)),
                            ("01", (u0, v1)), ("10", (u1, v0))):
            const.append({"node": "%s@%s" % (zk, tag), "uv": [round(u, 5), round(v, 5)], "region": key[1]})
    json.dump({"note": "set drawings at 2x of the page (1240 x 1754 @150 dpi): R = id, G = detail line mask; "
                       "written by pipeline/fu_dura.py. constUV = texels the set samples (named texels, and the "
                       "corners + centre of each ground / hills zone rectangle)",
               "size": [W, H], "scale": 2, "ids": ids, "constUV": const},
              open(os.path.join(MODEL, "set_id_2x.json"), "w"), indent=1)
    return const


# ============================================================================================ checks
LOW, OVER = 0.012, 0.17
R_STAND, R_HEAD = 0.05, 0.035
MARGINS = {}


def tri_points(ob, step=0.008):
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


NODE_OF_MESH = {"donkeyBody": "donkey", "fireFlame": "fire", "fireRing": "fire", "flockMesh": "flock",
                "starMesh": "star"}


def sampled_points(objs):
    out = {}
    for n, ob in objs.items():
        if ob.type != 'MESH' or n in TERRAIN:
            continue
        key = NODE_OF_MESH.get(n, n)
        P = to_design(ob.matrix_world, tri_points(ob))
        out[key] = np.concatenate([out[key], P]) if key in out else P
    return out


def run_clearance(pts, marks, paths):
    """CONTRACT rule per mark and per straight walk, relative to the walker's floor y: nothing above y + 0.012 within
    0.05; overhead parts (y + 0.17 .. head top) need 0.035; above the actor's head ignored; the ground does not count"""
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
            zone_test("walk %s %s>%s" % (label, a, b), (ax, az), (bx, bz), ay, HEAD[actor],
                      set(EXEMPT.get(a, ())) | set(EXEMPT.get(b, ())))
    return hard, margins


def check_clearance(objs):
    pts = sampled_points(objs)
    hard, margins = run_clearance(pts, MARKS, PATHS)
    MARGINS.clear(); MARGINS.update(margins)
    pm = dict(MARKS)
    for k, (x, z) in PROPOSED.items():
        pm[k] = (x, z) + MARKS[k][2:]
    phard, pmarg = run_clearance(pts, pm, PATHS) if PROPOSED else ({}, {})
    return hard, phard, pmarg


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




NODE_OF_MESH = {"fireFlame": "fire", "blazeFlame": "blaze"}


# ============================================================================================ build
STATE = {}


def mode_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    root = link(bpy.data.objects.new(SET_ID, None))
    objs, rigs = {}, {}
    objs["ground"] = build_ground(root)
    objs["wall"] = build_wall(root)
    objs["statue"] = build_statue(root)
    objs["furnace"] = build_furnace(root)
    rigs["fire"], objs["fireFlame"] = build_fire(root)
    rigs["blaze"], objs["blazeFlame"] = build_blaze(root)
    objs["dais"] = build_dais(root)
    objs["palms"] = build_palms(root)
    objs["crowd"] = build_crowd(root)
    objs["tufts"] = build_tufts(root)
    empty("field", (FIELD_C[0], 0.0, FIELD_C[1]), root)
    tmp = {"tpl_plain": tpl_plain()}
    bpy.context.view_layer.update()
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("DURA_TRIS", total, json.dumps(tris))
    lay = check_layout()
    hard, phard, pmarg = check_clearance(objs)
    print("LAYOUT", "OK" if not lay else lay)
    print("BBOXES", json.dumps({g: [round(float(v), 3) for v in d["bboxSheet"]] for g, d in DRAWINGS.items()}))
    print("CLEARANCE", "OK" if not hard else json.dumps(hard))
    print("CLEARANCE_MIN", json.dumps(MARGINS))
    if total > MAX_TRIS:
        print("OVER_BUDGET", total)
    STATE.update(objs=objs, rigs=rigs, root=root, hard=hard, tris=tris, total=total)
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
    acts = {"fire_flicker": anim_flames(rigs["fire"], "fire"), "blaze_roar": anim_flames(rigs["blaze"], "blaze", 1.4)}
    sc.frame_start, sc.frame_end = 1, 2 * FPS + 1
    sc.frame_set(1)
    tex_img, demo = compose_sheets(idb, regname, crease, pxbox)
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
    write_design(objs, rigs, tris, total, hmax, const, hard, tex, rects, used, zboxes, cells, pxbox)
    STATE.update(tex=tex_img, demo=demo, rects=rects)
    print("BUILD_OK", GLB, total, "MISSING" if missing else "")
    if missing:
        raise SystemExit("named texels missing: %s" % missing)


def write_design(objs, rigs, tris, total, hmax, const, hard, tex, rects, used, zboxes, cells, pxbox):
    """read-modify-write ONLY the "set" key of the shared design.json (the Characters role owns the rest)"""
    pieces = []
    for name in ORDER:
        mesh = MESH_OF.get(name, name)
        g = drawing_of(mesh)
        sp = DRAWINGS[g] if g else None
        fu = ({k: (round(sp[k], 5) if isinstance(sp[k], float) else sp[k]) for k in ("A", "B", "D", "scale", "sheetX",
                                                                                   "sheetY")} if sp else None)
        meshes = [mesh]
        pieces.append({"id": name, "meshes": meshes, "drawing": g, "frontUV": fu,
                       "namedTexels": {r: list(k) for m in meshes for r, k in CONSTS.get(m, {}).items()} or None,
                       "zones": {r: list(k) for r, k in ZONES.get(name, {}).items()} or None,
                       "regions": sorted(set(r for m in meshes for r in REG_OF[m])),
                       "heightMax": max(hmax[m] for m in meshes), "tris": sum(tris[m] for m in meshes)})
    drawings = {g: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in dsp.items()} for g, dsp in DRAWINGS.items()}
    nodes = {}
    for n in ORDER:
        ob = rigs.get(n) or objs[n]
        nodes[n] = [round(c, 4) for c in D(ob.matrix_world.translation)]
    nodes["field"] = [FIELD_C[0], 0.0, FIELD_C[1]]
    nodes[SET_ID] = [0.0, 0.0, 0.0]
    rectd = {"%s.%s" % k: {"uv": [round(c, 5) for c in v], "px": list(pxbox[k])} for k, v in rects.items()}
    ground = {
        "rect": list(PAGE_RECT), "y": 0.0005, "relief": "<= 0.006, sand only, 0 within 0.06 of every mark, path, "
                                                         "road and footprint (full at 0.16)",
        "zones": {"sand": {"swatch": "plain.sand", "pageBox": list(zboxes["sand"])},
                  "road": {"swatch": "plain.road", "pageBox": [round(c, 4) for c in zboxes["road"]],
                           "centreline": ROAD, "width": ROAD_W}},
        "swatchRects": rectd,
        "mapping": "per vertex: (s, t) = ((x - box.x0) / (box.x1 - box.x0), (box.z1 - z) / (box.z1 - box.z0)); "
                   "uv = rect.uv0 + (s, t) * (rect.uv1 - rect.uv0); every rect is >= 7 px from any printed line",
    }
    clear = {"hard": "OK" if not hard else hard,
             "nearest": {"note": "[low zone (y+0.012..0.17), overhead (y+0.17..head top)] nearest plan distance "
                                 "(needs >= 0.05 / 0.035)", **MARGINS},
             "exempt": {k: sorted(v) for k, v in EXEMPT.items()},
             "marks": {k: list(v) for k, v in MARKS.items()}, "paths": [[l, ls] for l, ls in PATHS]}
    s = {
        "generatedBy": "pipeline/fu_dura.py", "doc": "docs/furnace/SET.md", "contract": "docs/furnace/CONTRACT.md §6",
        "root": SET_ID,
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": nodes,
        "footprints": {"page": list(PAGE_RECT), "wall": {"z": list(WALL_Z), "h": WALL_H, "gate": list(GATE)},
                       "statue": {"centre": list(STATUE), "plinth": 0.18, "top": 0.54},
                       "furnace": {"outer": list(FURN), "inner": list(FURN_IN), "pillars": [list(p) for p in PILLARS],
                                   "door": [PILLARS[0][1], PILLARS[1][0]], "chimneyTop": CHIMNEY[2]},
                       "dais": {"centre": list(DAIS), "top": DAIS_Y}, "palms": [list(p) for p in PALMS],
                       "crowd": [list(c) for c in CROWD]},
        "ground": ground,
        "animations": {k: {**v, "fps": FPS, "loop": True} for k, v in ANIMS.items()},
        "hiddenAtStart": list(HIDDEN),
        "propAnchors": {},
        "uvRule": {"linear": "a = A.P, b = B.P: u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227",
                   "drawingModel": "P = the vertex, or its place in the drawing for remapped pieces (outer wall "
                                   "segments = the drawn stubs, every palm = the one palm of the palm drawing)",
                   "edgeOn": "faces with |n . D| < 0.22, and faces whose centre lands on another region of their own "
                             "drawing, take one clean texel of their own region",
                   "namedTexels": "no-raster bits (crowd, blaze, tufts) take one texel of a named (drawing, region)",
                   "zones": "ground zones: affine map of the page into one clean swatch rectangle (see ground)"},
        "drawings": drawings, "pieces": pieces, "constUV": const, "regionCellsMm": cells,
        "clearance": clear,
        "sheetLayout": {"characters": CHAR_PROPOSAL, "charactersFrom": "the lead's boxes (CONTRACT §2)",
                        "charactersMeasured": CHARS_FROM_FILE,
                        "drawings": {g: d["bboxSheet"] for g, d in DRAWINGS.items()}},
        "demoColours": COLOURS, "unpaintedHex": UNPAINTED, "tris": total, "budget": MAX_TRIS,
    }
    d = json.load(open(DESIGN_JSON)) if os.path.exists(DESIGN_JSON) else {"version": 1, "artHeightUnits": ART_H}
    d["set"] = s
    json.dump(d, open(DESIGN_JSON, "w"), indent=1, ensure_ascii=False)


# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "sh": "#3F8FD8", "me": "#4FA35A", "ab": "#8A6FD1", "kr": "#B8423A", "km": "#3B4F9A",
          "hairD": "#2E2420", "cloth": "#F1E6CC", "cap": "#F2C94C", "gold": "#E8B84A", "gRobe": "#F4F0FF",
          "gWing": "#FFFFFF"}
PV_SPEC = {"shadrach": (0.300, "sh", "sh", "hairD"), "meshach": (0.306, "me", "me", "cloth"),
           "abednego": (0.294, "ab", "ab", "cap"), "king": (0.324, "kr", "km", "gold"),
           "gabriel": (0.40, "gRobe", "gRobe", "gold")}


def mannequins(layout):
    for k, v in PV_COL.items():
        if k not in REGION_MATS:
            REGION_MATS[k] = flat_mat("pvm_" + k, v, 0.6)
    for who, (x, z, y, fc) in layout.items():
        mb = MB()
        H, body, top, hair = PV_SPEC[who]
        lathe(mb, [(0.0, 0.0), (0.045, 0.0), (0.043, 0.02), (0.038, 0.36 * H)], body, seg=18)
        lathe(mb, [(0.038, 0.36 * H), (0.042, 0.56 * H), (0.034, 0.75 * H), (0.0, 0.78 * H)], top, seg=18)
        sphere(mb, (0.0, H - 0.038, 0.0), 0.033, "skin", seg=14, rings=9)
        lathe(mb, [(0.0, H - 0.048), (0.035, H - 0.038), (0.034, H - 0.010), (0.0, H)], hair, C=(0, 0, -0.006), seg=16)
        if who == "gabriel":
            for s in (-1, 1):
                blade(mb, [(s * 0.03, 0.26, -0.03), (s * 0.12, 0.33, -0.05), (s * 0.17, 0.22, -0.06)],
                      [0.06, 0.08, 0.0], "gWing", nrm=(0, 0, 1))
        ob = make_obj("pv_" + who, mb, None, origin=(0, 0, 0), smooth_angle=60, merge=False)
        ob["pv"] = 1
        ob.location = B(x, y, z)
        ob.rotation_euler = (0, 0, math.atan2(fc[0], fc[1]))


def toward(a, b):
    return (b[0] - a[0], b[1] - a[1])


def mode_preview():
    """phone-camera views of the key shots with stand-ins, an overview and the top-down page"""
    if not STATE or "tex" not in STATE:
        raise SystemExit("preview needs a build in the same run: use `-- all`")
    sc = bpy.context.scene
    objs = STATE["objs"]
    img = save_png(STATE["tex"], os.path.join(WORK, "dura_preview_texture.png")); img.pack()
    pmat = tex_mat("pv_set", img)
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
    sheet = save_png(STATE["demo"], os.path.join(WORK, "dura_preview_sheet.png")); sheet.pack()
    W, H = PAGE; px = ART[2]
    x0, x1 = -ART[0] / px - 0.5, (W - ART[0]) / px - 0.5
    ztop = -(ART[1] + ART[3]) / px; zbot = (H - ART[1] - ART[3]) / px
    tb = bpy.data.meshes.new("tabletop")
    tb.from_pydata([B(-4, -0.006, 4), B(4, -0.006, 4), B(4, -0.006, -4), B(-4, -0.006, -4)], [], [(0, 1, 2, 3)])
    tb.materials.append(flat_mat("pv_wood", "#6E4A33", 0.6))
    link(bpy.data.objects.new("pv_table", tb))
    sun = link(bpy.data.objects.new("pv_key", bpy.data.lights.new("pv_key", 'SUN')))
    sun.data.angle = math.radians(4); sun.data.energy = 3.2; sun.data.color = (1.0, 0.95, 0.86)
    sun.rotation_euler = (math.radians(42), math.radians(18), math.radians(30))
    fill = link(bpy.data.objects.new("pv_fill", bpy.data.lights.new("pv_fill", 'AREA')))
    fill.data.size = 1.5; fill.data.energy = 6.0; fill.data.color = (1.0, 0.90, 0.76)
    fill.location = B(0.0, 0.8, 1.2)
    fill.rotation_euler = (B(0, 0.1, -0.2) - fill.location).to_track_quat('-Z', 'Y').to_euler()
    sc.world = bpy.data.worlds.new("w")
    try:
        sc.world.use_nodes = True
    except Exception:
        pass
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.82, 0.86, 0.92, 1); bg.inputs[1].default_value = 0.8
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.eevee.taa_render_samples = 16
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

    M = {k: (v[0], v[1]) for k, v in MARKS.items()}
    show("blazeFlame", False)
    cast({"king": (DAIS[0], DAIS[1], DAIS_Y, toward(DAIS, M["ME"])),
          "shadrach": (*M["SH"], 0.0, toward(M["SH"], DAIS)), "meshach": (*M["ME"], 0.0, toward(M["ME"], DAIS)),
          "abednego": (*M["AB"], 0.0, toward(M["AB"], DAIS))})
    shoot("dura_preview_phone", (0.0, 1.40, 1.30), (0.0, 0.06, -0.50), 52, (720, 1280))
    phone_shot("pv_s01_orbit", (0.0, 0.0, -0.40), 1.00, 0.46, -20)
    phone_shot("pv_s02_king", (DAIS[0], 0.20, DAIS[1]), 0.62, 0.26, 25)
    phone_shot("pv_s03_friends", (M["ME"][0], 0.20, M["ME"][1]), 0.56, 0.22, -15)
    show("blazeFlame", True)
    cast({"shadrach": (*M["IN2_SH"], 0.0, (0, 1)), "meshach": (*M["IN2_ME"], 0.0, (0, 1)),
          "abednego": (*M["IN2_AB"], 0.0, (0, 1)), "gabriel": (*M["IN_GA"], 0.0, (0, 1)),
          "king": (*M["KING_DOOR"], 0.0, toward(M["KING_DOOR"], FURN_C))})
    phone_shot("pv_s07_fire", (FURN_C[0], 0.0, FURN_C[1]), 0.66, 0.28, 10)
    phone_shot("pv_s06_blaze", (FURN_C[0], 0.0, FURN_C[1]), 0.82, 0.34, -30)
    show("blazeFlame", False)
    cast({"shadrach": (*M["END_SH"], 0.0, (0, 1)), "meshach": (*M["END_ME"], 0.0, (0, 1)),
          "abednego": (*M["END_AB"], 0.0, (0, 1)), "king": (*M["END_K"], 0.0, (0, 1))})
    phone_shot("pv_s10_finale", (M["END_K"][0], 0.20, M["END_K"][1]), 0.62, 0.26, -20)
    cast({})
    shoot("dura_preview_front", (0.0, 0.30, 2.4), (0.0, 0.20, -0.55), 24, (1600, 1000))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.633); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(SETDIR, "dura_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = [SET_ID, "ground", "wall", "statue", "furnace", "fire", "blaze", "fireFlame", "blazeFlame", "dais", "palms",
        "crowd", "tufts", "field"]
CLIPS = {"fire_flicker": "fire", "blaze_roar": "blaze"}


def compose_sheets(idb, regname, crease, pxbox):
    """quick-look line art + demo colouring of the set drawings (swatch rectangles outlined in the line art), and the
    preview texture (colours, no lines)"""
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
        arr[crease & mask & ~inner] = (0.30, 0.30, 0.30)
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
    for (X0, Y0, X1, Y1) in pxbox.values():
        line[Y0:Y1 + 1, X0:X0 + 2] = (0.9, 0.2, 0.2); line[Y0:Y1 + 1, X1 - 1:X1 + 1] = (0.9, 0.2, 0.2)
        line[Y0:Y0 + 2, X0:X1 + 1] = (0.9, 0.2, 0.2); line[Y1 - 1:Y1 + 1, X0:X1 + 1] = (0.9, 0.2, 0.2)
    ax0, ay0 = ART[0], ART[1]; ax1, ay1 = ART[0] + ART[2], ART[1] + ART[3]
    for arr in (line, demo):
        arr[ay0:ay0 + 2, ax0:ax1] = 0.75; arr[ay1 - 2:ay1, ax0:ax1] = 0.75
        arr[ay0:ay1, ax0:ax0 + 2] = 0.75; arr[ay0:ay1, ax1 - 2:ax1] = 0.75
    save_png(line, os.path.join(SETDIR, "dura_drawings_lineart.png"))
    save_png(demo, os.path.join(SETDIR, "dura_drawings_demo.png"))
    tex = np.where(mask[..., None], grain, 0.0); got = mask.copy()
    for _ in range(10):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = shift(got, dy, dx); sv = shift(tex, dy, dx)
            take = sm & ~got
            tex[take] = sv[take]; got |= take
    tex[~got] = 1.0
    return tex, demo




def glb_json(path):
    with open(path, "rb") as f:
        data = f.read()
    clen, ctype = struct.unpack_from("<I4s", data, 12)
    return json.loads(data[20:20 + clen])


def mode_verify():
    """the GLB as a viewer sees it: nodes, parents, triangles, UVs in 0..1, the four clips (each animates only its own
    armature's joints, loops seamlessly), the hidden props' renderers under their node"""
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
    anims = {}
    bad_targets = {}
    for a in gj.get("animations", []):
        tg = sorted({names[c["target"]["node"]] for c in a["channels"]})
        anims[a["name"]] = len(a["channels"])
        own = CLIPS.get(a["name"])
        wrong = [names[c["target"]["node"]] for c in a["channels"]
                 if not (own and under(c["target"]["node"], own))]
        if wrong:
            bad_targets[a["name"]] = sorted(set(wrong))
    hidden_ok = {}
    for h, mesh in (("blaze", "blazeFlame"),):
        if h in names and mesh in names:
            hidden_ok[h] = (mesh == h) or under(names.index(mesh), h)
    under_root = all(under(names.index(n), SET_ID) for n in NEED[1:] if n in names)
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
    # loop seams: evaluate each clip at its first and last frame on the re-imported scene
    sc = bpy.context.scene
    seams = {}
    for an, node in CLIPS.items():
        rig = bpy.data.objects.get(node)
        act = next((a for a in bpy.data.actions if a.name.startswith(an)), None)
        if rig is None or act is None:
            seams[an] = None; continue
        rig.animation_data_create()
        for t in list(rig.animation_data.nla_tracks):
            rig.animation_data.nla_tracks.remove(t)
        rig.animation_data.action = act
        try:
            rig.animation_data.action_slot = act.slots[0]
        except (AttributeError, IndexError):
            pass
        f0, f1 = act.frame_range
        mats = []
        for f in (f0, f1, f0 + (f1 - f0) / 4):
            sc.frame_set(int(round(f)))
            bpy.context.view_layer.update()
            mats.append([pb.matrix.copy() for pb in rig.pose.bones])
        err = max(max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) for a, b in zip(mats[0], mats[1]))
        mid = max(max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) for a, b in zip(mats[0], mats[2]))
        seams[an] = {"frames": [f0, f1], "seamErr": round(err, 6), "midMove": round(mid, 4)}
    sc.frame_set(1)
    ok = (not missing and tris <= MAX_TRIS and uv_bad == 0 and sorted(anims) == sorted(CLIPS) and not bad_targets
          and all(hidden_ok.values()) and under_root
          and all(s and s["seamErr"] < 1e-3 and s["midMove"] > 1e-4 for s in seams.values()))
    print("VERIFY", "PASS" if ok else "FAIL", json.dumps({"missing": missing, "tris": tris, "uvOutside": uv_bad,
                                                         "animations": anims, "badTargets": bad_targets,
                                                         "hiddenUnderNode": hidden_ok, "allUnderRoot": under_root,
                                                         "loops": seams}))
    if not ok:
        raise SystemExit("VERIFY FAIL")


if __name__ == "__main__":
    if MODE in ("build", "all", "preview", "check"):
        mode_build()
    if MODE in ("preview", "all"):
        mode_preview()
    if MODE in ("verify", "all"):
        mode_verify()
