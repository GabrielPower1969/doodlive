"""Blender (headless): The First Christmas (story pack `nativity`), the set -> assets/nativity/model/stable.glb

One tabletop page, Bethlehem on the first Christmas night (docs/nativity/CONTRACT.md §6, STORY.md).
THE WHOLE A4 PAGE IS GROUND (the David way, LESSONS L51 / L54, CONTRACT §6.1): `ground` covers the page rectangle
x -0.62..0.62, z -1.51..+0.244 (title band and corner markers included) at y ~0.0005, with gentle relief away from the
marks and three zones: grass, the winding road (Nazareth -> stable -> Bethlehem) and the stable's earth floor.
Back middle = the `shed`: an open lean-to (stone back wall, two front posts at z -0.50, a thatched roof over the back
half only, a lantern on the left post, a hay pile in the right corner) with the `manger` in front of it and the
`donkey` inside on the left. Back right = Bethlehem: the two-storey `inn` (glowing windows, closed door) and two small
houses behind it. Front right = Mary's white flat-roofed `house` in Nazareth and the `bench` beside its door.
Front left = the shepherds' field: the `fire`, the `rock` the shepherd sits on and `sheep1`..`sheep4`.
High above the stable = the `star` (hidden until S06). Back edge = the low `hills` of Bethlehem; `olives` a few trees.
Hidden prop: `star` (story.py shows it at S06).

Looping set clips (StoryDirector plays every clip in the set GLB, looping, layered):
  donkey_idle  (armature `donkey`: head nod, ear twitches, tail swish; 6 s)
  fire_flicker (armature `fire`: three flame tongues stretch and sway; 2 s)
  sheep_idle   (armature `flock`, bones sheep1..sheep4 = the contract nodes: head bob, breathing; 4 s)
  star_twinkle (armature `star`: slow swing about its centre + pulse; 8 s; the node `star` itself is never keyed, so
               the timeline's grow / hide on `stable/star` composes with the clip)

UV0 (every mesh, one material `nt_page` = the scanned art rectangle): each piece belongs to one *drawing* on the
colouring sheet, a linear view a = A.P, b = B.P (depth D.P) of its drawing model P, and
u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227 (story_kit/stage.py). Faces edge-on to their view, or
hidden behind another region in their own drawing, take one clean texel of their own region (no "printed through").
The ground and the hills are not drawn: each ground zone maps the page affinely into ONE CLEAN RECTANGLE inside its
printed swatch region (grass <- the meadow of the `field` drawing, road <- the path in front of Mary's house in the
`house` drawing, floor <- the hay pile of the `stable` drawing), >= 7 px from any printed line, so the child's colour
(with its crayon texture, magnified) fills the whole page and no part of the ground samples a figure or a line.

Coordinates. Design / glTF (x, h, z): art-width units, page = XZ plane at h = 0, +z toward the viewer, +x right,
z = 0 at the art rectangle's bottom edge. In Blender (Z up) a design point (x, h, z) is (X, Y, Z) = (x, -z, h).

Modes (run from the repo root, one Blender at a time):
  nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
      --python pipeline/nt_stable.py -- all          (build | check | preview | verify | all)
Work files go to $NT_WORK/set (default /tmp/nativity_set/set). Contract: docs/nativity/CONTRACT.md §6.
Nodes, measured clearances, deviations: docs/nativity/SET.md.
"""
import bpy, bmesh, math, os, sys, json, random, struct
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "all"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.environ.get("NT_ASSETS") or os.path.join(ROOT, "assets/nativity")     # NT_ASSETS: a staging copy
MODEL = os.path.join(ASSETS, "model")
SETDIR = os.path.join(ASSETS, "set")
GLB = os.path.join(MODEL, "stable.glb")
BLEND = os.path.join(MODEL, "stable.blend")
DESIGN_JSON = os.path.join(ASSETS, "design.json")
ENV = "NT_"
WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/nativity_set"), "set")
PAGE_MATERIAL = "nt_page"
for d in (MODEL, WORK, SETDIR):
    os.makedirs(d, exist_ok=True)

ART_H = 1.227
PAGE = (1240, 1754)
ART = (120, 283, 1000, 1227)
MAX_TRIS = 75000          # 2026-12-02: + the meadow's grass tufts, stones and flowers (~25k)
TAU = 2 * math.pi
UP = (0.0, 1.0, 0.0)
PAGE_RECT = (-0.62, 0.62, -1.51, 0.244)        # x0 x1 zBack zFront: the whole A4 sheet (page px 1240 x 1754)
FLOOR = PAGE_RECT                              # the kit's strip_poly clips to this
FPS = 24
sys.path.insert(0, HERE)                                                             # noqa: E402
import story_kit                                                                     # noqa: E402
story_kit.include(globals(), "stage")


# ============================================================================================ layout (CONTRACT §6.2)
WALL = (-0.240, 0.280, -0.640, -0.600, 0.320)            # stone back wall x0 x1 z0 z1 top
ROOF = (-0.262, 0.302, -0.668, -0.500, 0.372, 0.296, 0.026)   # thatch x0 x1 zBack zFront hBack hFront thickness
POST_R = 0.011
POSTS = ((-0.226, -0.500 - POST_R), (0.266, -0.500 - POST_R))   # front posts: front face at z -0.50
BEAM = (-0.240, 0.280, -0.522, -0.500, 0.252, 0.272)     # x0 x1 z0 z1 h0 h1 (under the roof's front edge)
LANTERN = (-0.226, 0.205, -0.488)                        # hangs on the left post's front
HAY = ((0.175, -0.568), 0.075, 0.034, 0.066)             # hay pile in the right back corner: centre, rx, rz, height
HAY2 = ((-0.035, -0.575), 0.030, 0.024, 0.034)           # a little heap in front of the donkey's nose
MANGER = (0.02, -0.40)                                   # centre; trough x -0.065..0.105, z -0.435..-0.365, top 0.055
MANGER_HX, MANGER_HZ = 0.085, 0.035                      # half length / depth (0.17 x 0.07: the baby is 0.148 long)
MANGER_TOP = 0.055
MANGER_HAY = 0.050                                       # hay surface at the centre (the baby lies at y 0.052)
DONKEY = (-0.16, -0.55)                                  # facing +x
HOUSE = (0.380, 0.580, -0.280, -0.100, 0.262)            # x0 x1 z0 z1 top (contract x 0.36.., z -0.30..: see SET.md)
DOOR = (0.390, 0.452, 0.166)                             # x0 x1 top (front face, left part: "front-left")
WINDOW = (0.492, 0.557, 0.112, 0.182)                    # x0 x1 h0 h1
BENCH = (0.47, -0.03, 0.075)                             # centre x, z, seat top
INN = (0.320, 0.470, -0.780, -0.640, 0.360)              # two storeys
INN_DOOR = (0.358, 0.432, 0.138)
TOWN = ((0.300, 0.400, -0.860, -0.790, 0.220), (0.430, 0.550, -0.860, -0.800, 0.262))   # 2 small houses behind
FIRE = (-0.31, 0.10)                                     # campfire (contract (-0.33, 0.02): moved, see SET.md)
ROCK = (-0.40, 0.06, 0.045)                              # x z seat top
SHEEP = (((-0.49, -0.10), (0.6, -0.8)), ((-0.23, 0.20), (-1.0, 0.15)), ((-0.52, 0.15), (0.9, 0.4)),
         ((-0.39, -0.24), (0.3, 0.95)))                  # (x, z), facing (dx, dz)
STAR = (0.04, 0.72, -0.52)                               # x h z
STAR_R = (0.058, 0.041, 0.024)                           # long points, short points, inner radius
OLIVES = ((-0.53, -0.62, 0.13), (-0.40, -0.84, 0.15), (-0.10, -0.86, 0.12), (0.17, -1.00, 0.14), (0.585, -0.98, 0.13))
HILLS = (-1.225, -0.880)                                 # z back, z front (contract z -1.2..-0.9), max height 0.18
FLOOR_ZONE = (-0.240, 0.280, -0.620, -0.300)             # the stable's earth floor + hay (ground zone `floor`)
ROAD_MAIN = [(0.70, 0.235), (0.50, 0.150), (0.37, 0.068), (0.24, -0.040), (0.220, -0.140), (0.200, -0.220),
             (0.165, -0.310)]
ROAD_MAGI = [(0.160, -0.275), (0.320, -0.300), (0.420, -0.420), (0.510, -0.570), (0.580, -0.700), (0.70, -0.82)]
ROAD_DOOR = [(0.420, -0.098), (0.405, -0.020), (0.375, 0.062)]
ROAD_W = (0.080, 0.075, 0.050)                           # main, magus road, door path


# ============================================================================================ marks and paths
HEAD = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "gabriel": 0.40}
G = 0.0
# label: (x, z, floor y, actor)   every ground / hover mark of docs/nativity/storyboard/story.py (BABY lies in the
# manger: a contact mark, checked by the animator, not by this rule; PARK is off the page)
MARKS = {
    "HOUSE_M": (0.30, 0.03, G, "mary"), "HOUSE_G": (0.12, 0.08, 0.06, "gabriel"),
    "BENCH_J": (0.47, 0.00, G, "joseph"), "DREAM_G": (0.27, 0.12, 0.10, "gabriel"),
    "ROAD_0": (0.50, 0.15, G, "mary"), "ROAD_0J": (0.57, 0.12, G, "joseph"),
    "ROAD_1": (0.24, -0.04, G, "mary"), "ROAD_1J": (0.31, -0.06, G, "joseph"),
    "ROAD_B": (0.22, -0.14, G, "mary"), "ROAD_BJ": (0.29, -0.16, G, "joseph"),
    "ROAD_2": (0.20, -0.22, G, "mary"), "ROAD_2J": (0.27, -0.25, G, "joseph"),
    "STABLE_M": (-0.125, -0.38, G, "mary"), "STABLE_J": (0.165, -0.43, G, "joseph"),
    "FIRE_S": (-0.40, 0.06, G, "shepherd"), "FIELD_G": (-0.18, 0.12, 0.10, "gabriel"),
    "SHEP_K": (-0.17, -0.27, G, "shepherd"),
    "SHEP_I": (-0.27, -0.21, G, "shepherd"),
    "MAGI_0": (0.58, -0.70, G, "magus"), "MAGI_1": (0.32, -0.30, G, "magus"), "MAGI_K": (0.13, -0.28, G, "magus"),
}
PATHS = [   # story.py straight moves between consecutive marks of one actor
    ("S04-05 mary", ["ROAD_0", "ROAD_1", "ROAD_B", "ROAD_2"]),
    ("S04-05 joseph", ["ROAD_0J", "ROAD_1J", "ROAD_BJ", "ROAD_2J"]),
    ("S09 shepherd", ["FIRE_S", "SHEP_K"]),
    ("S10-11 magus", ["MAGI_0", "MAGI_1", "MAGI_K"]),
]
EXEMPT = {"BENCH_J": {"bench"}, "STABLE_M": {"manger"}, "FIRE_S": {"rock"}}   # contact marks (sits / kneels at it)
PROPOSED = {"ROAD_0J": (0.57, 0.16), "ROAD_1J": (0.31, -0.02)}   # Joseph's S04 offsets (+0.07, +0.01 / +0.02)
TERRAIN = {"ground", "meadow"}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()]
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring: warm, cosy, readable at night (DESIGN-DIRECTION crayon family). Near-white paint reads as
# unpainted in the app (DGPaperLit `paper` = smoothstep(.60, .86, min rgb)), so no demo colour is paper-white.
COLOURS = {
    "stone": "#A89880", "thatch": "#C9A04A", "hay": "#E2B84E", "wood": "#8E5F3A",
    "donkey": "#8F8983", "muzzle": "#D8CCB6", "blanket": "#C2453A",
    "wall": "#E6D3A8", "door": "#3F7CB8", "window": "#5A4636", "bench": "#B0875A", "road": "#D2AE74",
    "innWall": "#D6B482", "innDoor": "#7A4A2E", "townWall": "#E0C49A",
    "flame": "#F59A2F", "rock": "#9A9086",
    "field": "#86B357", "wool": "#E3D2AE", "sheepFace": "#5C4A3E",
    "star": "#F2C23A",
}
UNPAINTED = "#C4B98C"        # set._BaseColor: unpainted paper (and near-white paint) = soft dry-grass earth, not paper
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


# ============================================================================================ the stable (shed)
def build_shed(root):
    """`shed`: open lean-to: stone back wall, two wooden front posts, a front beam, a thatched roof over the back half
    only (front edge at z -0.50), a lantern on the left post, a hay pile in the right corner and a little heap by the
    donkey's nose. Posts / beam / lantern are named texels (wood, the star's gold)."""
    mb = MB()
    x0, x1, z0, z1, top = WALL
    block(mb, x0, x1, 0.0, top, z0, z1, "stone", cell=0.035, skip=("bottom", "top"))
    # an uneven stone top: low bumps on the wall crest (under the roof)
    quad(mb, [(x0, top, z0), (x1, top, z0), (x1, top, z1), (x0, top, z1)], "stone", (0, 1, 0))
    for k, y in enumerate((0.060, 0.125, 0.190, 0.255)):                       # stone courses + joints (drawn)
        deco("stable", (x0 + 0.004, y, z1 + 0.0005), (x1 - 0.004, y, z1 + 0.0005))
        yb = y - 0.065
        for j, xx in enumerate(np.arange(x0 + 0.03 + 0.03 * (k % 2), x1 - 0.02, 0.065)):
            deco("stable", (xx, max(yb, 0.004), z1 + 0.0005), (xx, y, z1 + 0.0005))
    xx = x0 + 0.06
    while xx < x1 - 0.01:
        deco("stable", (xx, 0.255, z1 + 0.0005), (xx, top - 0.004, z1 + 0.0005)); xx += 0.065
    # the thatched roof: a slab sloping from the back (h 0.372) to the front edge at z -0.50 (h 0.296)
    rx0, rx1, rzb, rzf, rhb, rhf, th = ROOF

    def rtop(z):
        return rhb + (rhf - rhb) * (z - rzb) / (rzf - rzb)
    nzs = 6; nxs = 16
    zs = np.linspace(rzb, rzf, nzs + 1); xs = np.linspace(rx0, rx1, nxs + 1)
    rng = random.Random(4)
    T = [[mb.v(x, rtop(z) + (0.004 * math.sin(41 * x + 3 * z) if 0 < i < nzs and 0 < j < nxs else 0.0), z)
          for i, z in enumerate(zs)] for j, x in enumerate(xs)]
    for j in range(nxs):
        for i in range(nzs):
            mb.fo([T[j][i], T[j + 1][i], T[j + 1][i + 1], T[j][i + 1]], "thatch", (0, 1, 0.45), True)
    Bt = [[mb.v(x, rtop(z) - th, z) for z in zs] for x in xs]
    for j in range(nxs):
        for i in range(nzs):
            mb.fo([Bt[j][i], Bt[j + 1][i], Bt[j + 1][i + 1], Bt[j][i + 1]], "thatch", (0, -1, -0.45))
    for j in range(nxs):                                                 # front edge (shaggy) and back edge
        quad(mb, [(xs[j], rhf, rzf), (xs[j + 1], rhf, rzf), (xs[j + 1], rhf - th - 0.006 * (j % 2), rzf + 0.0004),
                  (xs[j], rhf - th - 0.006 * ((j + 1) % 2), rzf + 0.0004)], "thatch", (0, 0, 1))
        quad(mb, [(xs[j], rhb, rzb), (xs[j + 1], rhb, rzb), (xs[j + 1], rhb - th, rzb), (xs[j], rhb - th, rzb)],
             "thatch", (0, 0, -1))
    for sx, xe in ((-1, rx0), (1, rx1)):
        for i in range(nzs):
            quad(mb, [(xe, rtop(zs[i]), zs[i]), (xe, rtop(zs[i + 1]), zs[i + 1]), (xe, rtop(zs[i + 1]) - th, zs[i + 1]),
                      (xe, rtop(zs[i]) - th, zs[i])], "thatch", (sx, 0, 0))
    for k in range(int((rx1 - rx0) / 0.056)):                                    # thatch strokes (drawn)
        x = rx0 + 0.030 + 0.056 * k
        z_a = rzf - 0.002; z_b = rzf - 0.05 - 0.03 * rng.random()
        deco("stable", (x, rtop(z_a) + 0.001, z_a), (x + 0.004, rtop(z_b) + 0.001, z_b))
    # posts, beam, lantern: named texels
    mb.nr = True
    for px, pz in POSTS:
        tube(mb, [(px, 0.0, pz), (px, 0.135, pz), (px, BEAM[5], pz)], POST_R, "wood", seg=10)
    box(mb, BEAM[0], BEAM[1], BEAM[4], BEAM[5], BEAM[2], BEAM[3], "wood")
    lx, lh, lz = LANTERN
    tube(mb, [(lx, lh + 0.030, lz - 0.010), (lx, lh + 0.030, lz), (lx, lh + 0.018, lz + 0.004)], 0.0022, "wood", seg=6)
    box(mb, lx - 0.011, lx + 0.011, lh - 0.012, lh + 0.014, lz - 0.007, lz + 0.015, "lantern")
    box(mb, lx - 0.013, lx + 0.013, lh + 0.014, lh + 0.019, lz - 0.009, lz + 0.017, "wood")
    box(mb, lx - 0.013, lx + 0.013, lh - 0.017, lh - 0.012, lz - 0.009, lz + 0.017, "wood")
    mb.nr = False
    # hay: the big pile (swatch of the floor zone) and a small heap by the donkey (lumpy mounds, flat bottom)
    for (c, rx, rz, h), seed in ((HAY, 3.0), (HAY2, 7.0)):
        lumpy(mb, (c[0], 0.0, c[1]), rx, "hay", seg=18, rings=8, sh=h / rx, sx=1.0, sz=rz / rx, amp=0.10, seed=seed,
              flat_bottom=0.0005)
        for k in (range(3) if seed > 5 else ()):                        # straw strokes on the small heap only
            a = -0.5 + 0.5 * k
            deco("stable", (c[0] + rx * 0.6 * math.sin(a), h * 0.25, c[1] + rz * 0.95),
                 (c[0] + rx * 0.35 * math.sin(a), h * 0.75, c[1] + rz * 0.75))
    return make_obj("shed", mb, root, origin=(0.02, 0.0, -0.57), smooth_angle=35)


# ============================================================================================ the manger
def build_manger(root):
    """`manger`: wooden trough on crossed legs (0.17 x 0.07, top 0.055) with a hay bed at 0.050-0.052 where the baby
    lies, heaped to 0.055 at the rim; drawn on its own"""
    mb = MB()
    cx, cz = MANGER
    xa, xb = cx - MANGER_HX, cx + MANGER_HX
    hz = MANGER_HZ
    sec = [(cz - hz + 0.012, 0.009), (cz + hz - 0.012, 0.009), (cz + hz, 0.046), (cz - hz, 0.046)]   # (z, h); hay on top
    prism_x(mb, xa, xb, sec, "wood")
    # crossed legs at both ends (in the drawing: wood)
    for xe in (xa + 0.012, xb - 0.012):
        for s in (-1, 1):
            p0 = (xe, 0.0, cz - (hz - 0.004) * s); p1 = (xe, 0.020, cz + (hz - 0.016) * s)
            tube(mb, [p0, p1], 0.0045, "wood", seg=6)
    # hay bed: fills the open trough, low in the middle (the baby at 0.052), heaped to ~0.058 at the rim
    nxs, nzs = 18, 7
    xs = np.linspace(xa + 0.001, xb - 0.001, nxs + 1); zs = np.linspace(cz - hz - 0.0005, cz + hz + 0.0005, nzs + 1)

    def hh(x, z):
        ex = (x - cx) / (MANGER_HX - 0.001); ez = (z - cz) / (hz + 0.0005)
        rim = max(abs(ex) ** 6, abs(ez) ** 3)
        return MANGER_HAY + 0.0045 * rim + 0.0008 * nz(x * 90, z * 90)
    T = [[mb.v(x, hh(x, z), z) for z in zs] for x in xs]
    for i in range(nxs):
        for j in range(nzs):
            mb.fo([T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]], "hay", (0, 1, 0), True)
    for i in range(nxs):                                                  # skirt down to the trough top
        for j, o in ((0, -1), (nzs, 1)):
            a_, b_ = T[i][j], T[i + 1][j]
            mb.fo([a_, b_, mb.v(xs[i + 1], 0.045, zs[j]), mb.v(xs[i], 0.045, zs[j])], "hay", (0, 0, o))
    for j in range(nzs):
        for i, o in ((0, -1), (nxs, 1)):
            a_, b_ = T[i][j], T[i][j + 1]
            mb.fo([a_, b_, mb.v(xs[i], 0.045, zs[j + 1]), mb.v(xs[i], 0.045, zs[j])], "hay", (o, 0, 0))
    return make_obj("manger", mb, root, origin=(cx, 0.0, cz), smooth_angle=40)


def prism_x(mb, x0, x1, poly, reg):
    """solid along x with cross-section poly [(z, h)...]"""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2
    tris = tessellate_polygon([[Vector((z, h, 0)) for z, h in poly]])
    for x, o in ((x0, -1), (x1, 1)):
        ids = [mb.v(x, h, z) for z, h in poly]
        for t in tris:
            mb.fo([ids[i] for i in t], reg, (o, 0, 0))
    for i in range(n):
        j = (i + 1) % n
        (za, ha), (zb, hb) = poly[i], poly[j]
        dz, dh = zb - za, hb - ha
        oz, oh = (dh, -dz) if area > 0 else (-dh, dz)
        nseg = max(1, int(abs(x1 - x0) / 0.03))
        for k in range(nseg):
            xa_ = x0 + (x1 - x0) * k / nseg; xb_ = x0 + (x1 - x0) * (k + 1) / nseg
            mb.fo([mb.v(xa_, ha, za), mb.v(xb_, ha, za), mb.v(xb_, hb, zb), mb.v(xa_, hb, zb)], reg, (0, oh, oz))


# ============================================================================================ the donkey
def donkey_mesh():
    """the donkey in local coords (facing +x, feet at h 0, centre line z 0); weights to its bones"""
    mb = MB()
    mb.bone = "donkeyRoot"
    body = (0.0, 0.092, 0.0)
    sphere(mb, body, 0.036, "donkey", seg=20, rings=10, sx=0.068 / 0.036, sh=1.0, sz=0.031 / 0.036)
    for lx in (0.040, -0.042):                                          # legs (front / back), both sides
        for lz in (-0.016, 0.016):
            tube(mb, [(lx, 0.085, lz), (lx + 0.002, 0.045, lz), (lx, 0.012, lz)], [0.012, 0.0085, 0.0080], "donkey",
                 seg=8)
            lathe(mb, [(0.0, 0.0), (0.0095, 0.0), (0.0085, 0.012), (0.0, 0.0125)], "donkey", C=(lx, 0.0, lz), seg=8)
            deco("donkey", (lx - 0.009, 0.012, lz + 0.010), (lx + 0.009, 0.012, lz + 0.010))      # hoof line
    mb.bone = "donkeyTail"
    tube(mb, [(-0.064, 0.106, 0.0), (-0.074, 0.080, 0.0), (-0.077, 0.048, 0.0)], [0.0045, 0.0040, 0.0035], "donkey",
         seg=6)
    lumpy(mb, (-0.078, 0.040, 0.0), 0.009, "donkey", seg=8, rings=5, sh=1.4, amp=0.15, seed=2.0)
    mb.bone = "donkeyHead"
    tube(mb, [(0.046, 0.104, 0.0), (0.066, 0.140, 0.0), (0.078, 0.162, 0.0)], [0.022, 0.018, 0.016], "donkey", seg=12)
    tube(mb, [(0.068, 0.170, 0.0), (0.098, 0.156, 0.0), (0.118, 0.140, 0.0)], [0.020, 0.018, 0.016], "donkey", seg=12)
    sphere(mb, (0.138, 0.128, 0.0), 0.0225, "muzzle", seg=12, rings=7, sx=1.05, sh=0.92, sz=0.84)
    tube(mb, [(0.040, 0.128, 0.0), (0.060, 0.162, 0.0), (0.072, 0.184, 0.0)], [0.006, 0.0065, 0.004], "donkey", seg=6)
    for lz in (-1, 1):
        deco("donkey", (0.092, 0.166, 0.0175 * lz), (0.099, 0.164, 0.0175 * lz))                # the eye
    for k in range(5):                                                                            # mane strokes
        t = k / 4.0
        p = (0.042 + 0.030 * t, 0.130 + 0.052 * t, 0.0)
        deco("donkey", (p[0] - 0.006, p[1] + 0.004, 0.0068), (p[0] + 0.002, p[1] - 0.006, 0.0068))
    for lz, bn in ((-0.011, "donkeyEarB"), (0.011, "donkeyEarF")):
        mb.bone = bn
        tube(mb, [(0.074, 0.184, lz), (0.068, 0.208, lz * 1.6), (0.060, 0.232, lz * 2.0)], [0.0075, 0.0068, 0.0015],
             "donkey", seg=7)
    mb.bone = "donkeyRoot"
    # the blanket (Mary rode a donkey): a cloth draped over the back, red, fringe drawn
    nx_, na = 8, 14
    th0 = math.radians(104)
    pts = []
    for i in range(nx_ + 1):
        x = -0.026 + 0.058 * i / nx_
        row = []
        for j in range(na + 1):
            ph = math.pi + math.pi * j / na                      # from the -z side over the top to the +z side
            fx = math.sqrt(max(0.0, 1 - (x / 0.068) ** 2))
            th = th0 * (2 * j / na - 1)
            y = body[1] + 0.036 * math.cos(th) * fx + 0.0025
            z = 0.031 * math.sin(th) * fx * 1.06
            row.append(mb.v(x, y, z))
        pts.append(row)
    for i in range(nx_):
        for j in range(na):
            mb.fo([pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]], "blanket", (0, 1, 0), True)
    mb.bone = None
    return mb


DONKEY_BONES = [("donkeyRoot", (0.0, 0.0, 0.0), (0.0, 0.06, 0.0), None),
                ("donkeyHead", (0.052, 0.118, 0.0), (0.075, 0.165, 0.0), "donkeyRoot"),
                ("donkeyEarF", (0.074, 0.184, 0.011), (0.064, 0.230, 0.022), "donkeyHead"),
                ("donkeyEarB", (0.074, 0.184, -0.011), (0.064, 0.230, -0.022), "donkeyHead"),
                ("donkeyTail", (-0.064, 0.106, 0.0), (-0.076, 0.050, 0.0), "donkeyRoot")]


def build_donkey(root):
    """armature `donkey` (bones donkeyRoot / Head / EarF / EarB / Tail) with the skinned `donkeyBody`; the drawing is
    its side view (front projection) at a larger scale, the far side mirrors it (C5)"""
    dx, dz = DONKEY
    mb = donkey_mesh()
    mb.transform(lambda p: (p[0] + dx, p[1], p[2] + dz), p_too=True)
    rig = make_rig("donkey", root, (dx, 0.0, dz),
                   [(b, (h[0] + dx, h[1], h[2] + dz), (t[0] + dx, t[1], t[2] + dz), p) for b, h, t, p in DONKEY_BONES])
    for i, (p0, p1) in enumerate(DECOR.get("donkey", [])):
        DECOR["donkey"][i] = ((p0[0] + dx, p0[1], p0[2] + dz), (p1[0] + dx, p1[1], p1[2] + dz))
    ob = make_obj("donkeyBody", mb, rig, origin=(dx, 0.0, dz), smooth_angle=60)
    skin(ob, rig)
    return rig, ob


def anim_donkey(rig):
    n = 6 * FPS

    def fn(b, u):
        s = math.sin
        if b == "donkeyHead":
            return ((0, 0, 1), math.radians(3.5 * s(TAU * u) + 2.0 * s(2 * TAU * u + 0.7) - 6.0 * bump(u, 0.55, 0.12)),
                    (1, 1, 1))
        if b == "donkeyEarF":
            return ((1, 0, 0.3), math.radians(4 * s(TAU * u + 1.0) + 24 * bump(u, 0.22, 0.05)), (1, 1, 1))
        if b == "donkeyEarB":
            return ((1, 0, -0.3), math.radians(-4 * s(TAU * u + 2.0) - 22 * bump(u, 0.70, 0.05)), (1, 1, 1))
        if b == "donkeyTail":
            return ((0, 1, 0.4), math.radians(16 * s(2 * TAU * u) + 6 * s(3 * TAU * u + 0.5)), (1, 1, 1))
        if b == "donkeyRoot":
            return ((0, 0, 1), 0.0, (1.0, 1.0 + 0.006 * s(3 * TAU * u), 1.0))
        return None
    return key_pose(rig, n, fn, "donkey_idle")


# ============================================================================================ house, bench
def build_house(root):
    """`house`: Mary's small white flat-roofed house in Nazareth (door on the front-left, a window, roof beams), with a
    parapet line drawn"""
    mb = MB()
    x0, x1, z0, z1, h = HOUSE
    block(mb, x0, x1, 0.0, h, z0, z1, "wall", cell=0.03, skip=("bottom", "back"))
    grid_z(mb, z0, x0, x1, 0.0, h, "wall", -1, 0.05)
    box(mb, x0 - 0.004, x1 + 0.004, h, h + 0.014, z0 - 0.004, z1 + 0.004, "wall", skip=("bottom",))   # parapet slab
    dx0, dx1, dt = DOOR
    front_poly(mb, arch_pts(dx0, dx1, dt), z1 + 0.0007, "door")
    wx0, wx1, wh0, wh1 = WINDOW
    front_poly(mb, [(wx0, wh0), (wx1, wh0), (wx1, wh1), (wx0, wh1)], z1 + 0.0007, "window")
    mb.nr = True
    for k in range(4):                                                    # roof beam ends (vigas): wood texel
        bx = x0 + 0.030 + k * (x1 - x0 - 0.060) / 3
        tube(mb, [(bx, h - 0.016, z1 - 0.004), (bx, h - 0.016, z1 + 0.014)], 0.0055, "beam", seg=6)
    mb.nr = False
    zf = z1 + 0.0009
    deco("house", (x0 + 0.002, h - 0.006, zf), (x1 - 0.002, h - 0.006, zf))                    # parapet line
    deco("house", (dx1 - 0.011, 0.085, zf + 0.0002), (dx1 - 0.006, 0.085, zf + 0.0002))       # latch
    return make_obj("house", mb, root, origin=((x0 + x1) / 2, 0.0, z1), smooth_angle=30)


BENCH_AT = (0.637, 0.0, -0.115)          # the bench's place in the house drawing (beside the house, to the right)


def build_bench(root):
    """`bench`: a low mud-brick bench beside Mary's door (seat top 0.075); Joseph sleeps sitting on it (S03)"""
    mb = MB()
    bx, bz, top = BENCH
    box(mb, bx - 0.035, bx + 0.035, 0.0, top - 0.013, bz - 0.022, bz + 0.020, "bench", skip=("bottom",))
    box(mb, bx - 0.041, bx + 0.041, top - 0.013, top, bz - 0.027, bz + 0.025, "bench", skip=())
    mb.remap((bx, 0.0, bz), BENCH_AT)
    deco("house", (BENCH_AT[0] - 0.041, top - 0.013, BENCH_AT[2] + 0.0256),
         (BENCH_AT[0] + 0.041, top - 0.013, BENCH_AT[2] + 0.0256))
    return make_obj("bench", mb, root, origin=(bx, 0.0, bz), smooth_angle=30)


def tpl_road():
    """template (not exported): the path from Mary's door down to the front of the house drawing = the road swatch"""
    mb = MB()
    dx0, dx1, _ = DOOR
    zc = HOUSE[3] + 0.06
    k = 0.35
    # (a, b) on the sheet = (x, h - k z): a winding path from the door (b at the house's bottom) down-left
    b_door = 0.0 + k * (-HOUSE[3])
    left = [(dx0 - 0.002, b_door), (dx0 - 0.020, b_door - 0.030), (dx0 - 0.048, b_door - 0.065),
            (dx0 - 0.068, b_door - 0.100)]
    right = [(dx1 + 0.002, b_door), (dx1 + 0.040, b_door - 0.030), (dx1 + 0.100, b_door - 0.065),
             (dx1 + 0.140, b_door - 0.100)]
    poly = left + right[::-1]
    # (a, b) -> P with z = zc: h = b + k * zc
    front_poly(mb, [(a, b + k * zc) for a, b in poly], zc, "road")
    for t in (0.25, 0.55, 0.85):                                       # a few pebbles (drawn) at the path's edges
        pass
    return make_obj("tpl_house", mb, None, smooth_angle=30)


# ============================================================================================ Bethlehem: inn + houses
TOWN_AT = ((0.255, -0.700), (0.545, -0.700))     # the two small houses' places in the inn drawing (centre x, z)


def build_inn(root):
    """`inn`: two-storey inn (sand walls, closed door, glowing upper windows, a lantern by the door) and two small
    houses behind it (drawn beside it)"""
    mb = MB()
    x0, x1, z0, z1, h = INN
    block(mb, x0, x1, 0.0, h, z0, z1, "innWall", cell=0.03, skip=("bottom", "back"))
    grid_z(mb, z0, x0, x1, 0.0, h, "innWall", -1, 0.06)
    box(mb, x0 - 0.004, x1 + 0.004, h, h + 0.016, z0 - 0.004, z1 + 0.004, "innWall", skip=("bottom",))
    box(mb, x0 - 0.006, x1 + 0.006, 0.176, 0.186, z1 - 0.002, z1 + 0.008, "innWall", skip=("bottom", "back"))
    dx0, dx1, dt = INN_DOOR
    front_poly(mb, arch_pts(dx0, dx1, dt), z1 + 0.0007, "innDoor")
    zf = z1 + 0.0009
    deco("inn", (x0 + 0.002, h - 0.006, zf), (x1 - 0.002, h - 0.006, zf))
    for wx in (0.343, 0.413):                                             # the glowing windows' outlines (drawn)
        deco_poly("inn", [(wx, 0.225, zf), (wx + 0.040, 0.225, zf), (wx + 0.040, 0.285, zf), (wx, 0.285, zf)])
    mb.nr = True
    for wx in (0.343, 0.413):                                             # glowing windows: the star's gold
        box(mb, wx, wx + 0.040, 0.225, 0.285, z1 - 0.004, z1 + 0.0012, "glow", skip=("back", "bottom"))
    box(mb, 0.436, 0.456, 0.090, 0.118, z1 + 0.002, z1 + 0.016, "glow")   # lantern by the door
    box(mb, 0.434, 0.458, 0.118, 0.123, z1 + 0.001, z1 + 0.018, "beam")
    mb.nr = False
    n0 = len(mb.V)
    for k, (tx0, tx1, tz0, tz1, th) in enumerate(TOWN):
        i0 = len(mb.V)
        block(mb, tx0, tx1, 0.0, th, tz0, tz1, "townWall", cell=0.035, skip=("bottom", "back"))
        box(mb, tx0 - 0.004, tx1 + 0.004, th, th + 0.012, tz0 - 0.004, tz1 + 0.004, "townWall", skip=("bottom",))
        cxh = (tx0 + tx1) / 2
        mb.nr = True
        front_poly(mb, arch_pts(cxh - 0.018, cxh + 0.018, 0.10), tz1 + 0.0007, "innDoor")
        box(mb, tx0 + 0.012, tx0 + 0.036, th - 0.075, th - 0.040, tz1 - 0.003, tz1 + 0.0012, "glow", skip=("back",))
        mb.nr = False
        at = TOWN_AT[k]
        mb.remap((cxh, 0.0, tz1), (at[0], 0.0, at[1]), i0=i0)
        pz = at[1] + 0.0009
        hw = (tx1 - tx0) / 2
        deco("inn", (at[0] - hw + 0.002, th - 0.005, pz), (at[0] + hw - 0.002, th - 0.005, pz))
        deco_poly("inn", [(at[0] - hw + 0.012, th - 0.075, pz), (at[0] - hw + 0.036, th - 0.075, pz),
                          (at[0] - hw + 0.036, th - 0.040, pz), (at[0] - hw + 0.012, th - 0.040, pz)])
        deco_poly("inn", [(at[0] + x_ * 0.018, 0.002 + y_, pz) for x_, y_ in
                          [(-1, 0.0), (1, 0.0), (1, 0.098), (0.5, 0.112), (-0.5, 0.112), (-1, 0.098)]])
    return make_obj("inn", mb, root, origin=((x0 + x1) / 2, 0.0, z1), smooth_angle=30)


# ============================================================================================ field: fire, rock, sheep
FIRE_DRAW_ROCK = (FIRE[0] + 0.105, 0.0, FIRE[1])          # the rock's place in the fire drawing (right of the flame)
FLAMES = ((0.0, 0.0, 0.078, 0.021), (0.019, 0.004, 0.054, 0.013), (-0.018, -0.003, 0.050, 0.013))  # dx dz height r


def build_fire(root):
    """armature `fire` (bones flame1..3) with the skinned `fireFlame` (three tongues + ember bed) and the static
    `fireRing` (a ring of stones = the rock's colour, three crossed logs = wood): the campfire"""
    fx, fz = FIRE
    bones = [("fireRoot", (fx, 0.0, fz), (fx, 0.03, fz), None)]
    for k, (dx, dz, H, r) in enumerate(FLAMES):
        bones.append(("flame%d" % (k + 1), (fx + dx, 0.010, fz + dz), (fx + dx, 0.010 + H, fz + dz), "fireRoot"))
    rig = make_rig("fire", root, (fx, 0.0, fz), bones)
    mb = MB()
    for k, (dx, dz, H, r) in enumerate(FLAMES):
        mb.bone = "flame%d" % (k + 1)
        prof = [(0.0, 0.008), (r * 0.80, 0.012), (r, 0.020 + H * 0.12), (r * 0.80, 0.010 + H * 0.45),
                (r * 0.42, 0.010 + H * 0.72), (r * 0.12, 0.010 + H * 0.93), (0.0, 0.010 + H)]
        lathe(mb, prof, "flame", C=(fx + dx, 0.0, fz + dz), seg=12, sx=1.0, sv=0.8,
              rfun=lambda t, i, j, k=k: 1.0 + 0.10 * math.sin(3 * t + k))
    mb.bone = "fireRoot"
    mb.nr = True
    sphere(mb, (fx, 0.004, fz), 0.024, "flame", seg=12, rings=4, sh=0.22)          # ember bed: flame texel
    mb.nr = False
    mb.bone = None
    flame = skin(make_obj("fireFlame", mb, rig, origin=(fx, 0.0, fz), smooth_angle=70), rig)
    ring = MB()
    for k in range(9):
        a = TAU * k / 9 + 0.2
        lumpy(ring, (fx + 0.028 * math.cos(a), 0.005, fz + 0.028 * math.sin(a) * 0.9), 0.0095, "rock", seg=8,
              rings=5, sh=0.75, amp=0.18, seed=5 + k, flat_bottom=0.0)
    ring.nr = True
    for k in range(3):
        a = TAU * k / 3 + 0.5
        tube(ring, [(fx + 0.025 * math.cos(a), 0.005, fz + 0.022 * math.sin(a)),
                    (fx - 0.006 * math.cos(a), 0.020, fz - 0.005 * math.sin(a))], 0.0058, "log", seg=7)
    ob = make_obj("fireRing", ring, rig, origin=(fx, 0.0, fz), smooth_angle=50)
    return rig, flame, ob


def anim_fire(rig):
    n = 2 * FPS

    def fn(b, u):
        if not b.startswith("flame"):
            return None
        k = int(b[-1])
        s = math.sin
        st = 1.0 + 0.16 * s(TAU * 2 * u + k) + 0.07 * s(TAU * 5 * u + 2.1 * k)
        sw = 1.0 - 0.06 * s(TAU * 3 * u + 0.6 * k)
        return ((0, 0, 1) if k != 2 else (1, 0, 0), math.radians(6 * s(TAU * 3 * u + 1.3 * k) + 3 * s(TAU * 4 * u + k)),
                (sw, st, sw))
    return key_pose(rig, n, fn, "fire_flicker")


def build_rock(root):
    """`rock`: the shepherd's seat (flat top 0.045)"""
    mb = MB()
    x, z, top = ROCK
    lumpy(mb, (x, 0.018, z), 0.040, "rock", seg=16, rings=8, sh=0.68, sx=1.12, sz=0.92, amp=0.08, seed=1.5,
          flat_bottom=0.0)
    mb.V = [(vx, min(vh, top), vz) for vx, vh, vz in mb.V]
    mb.P = list(mb.V)
    mb.remap((x, 0.0, z), FIRE_DRAW_ROCK)
    for a in (-0.4, 0.5):                                                # cracks (drawn)
        c = FIRE_DRAW_ROCK
        deco("fire", (c[0] + 0.020 * math.sin(a), 0.012, c[2] + 0.036), (c[0] + 0.010 * math.sin(a), 0.032, c[2] + 0.033))
    return make_obj("rock", mb, root, origin=(x, 0.0, z), smooth_angle=50)


def sheep_mesh(i):
    """one sheep in local coords (facing +x); bones sheep<i> (legs), sheep<i>Body, sheep<i>Head"""
    mb = MB()
    mb.bone = "sheep%dBody" % i
    lumpy(mb, (0.0, 0.053, 0.0), 0.031, "wool", seg=16, rings=9, sh=0.92, sx=1.50, sz=1.02, amp=0.10, seed=2.0)
    for k in range(7):                                                    # wool curls
        a = TAU * k / 7
        lumpy(mb, (0.030 * math.cos(a) * 1.2, 0.060 + 0.018 * math.sin(a), 0.014 * math.sin(a * 2)), 0.014, "wool",
              seg=8, rings=5, amp=0.10, seed=10 + k)
    sphere(mb, (-0.048, 0.058, 0.0), 0.009, "wool", seg=8, rings=5)
    mb.bone = "sheep%dHead" % i
    sphere(mb, (0.060, 0.065, 0.0), 0.0225, "sheepFace", seg=12, rings=7, sx=1.22, sh=0.98, sz=0.74)
    for lz in (-1, 1):
        tube(mb, [(0.050, 0.074, 0.010 * lz), (0.046, 0.072, 0.026 * lz)], [0.0055, 0.0030], "sheepFace", seg=6)
    lumpy(mb, (0.046, 0.083, 0.0), 0.012, "wool", seg=8, rings=5, amp=0.12, seed=4.0)
    for lz in (-1, 1):
        deco("field", (0.070, 0.074, 0.0150 * lz), (0.075, 0.073, 0.0150 * lz))                  # eye
    mb.bone = "sheep%d" % i
    for lx in (0.024, -0.026):
        for lz in (-0.013, 0.013):
            tube(mb, [(lx, 0.034, lz), (lx, 0.0, lz)], [0.0065, 0.0055], "sheepFace", seg=6)
    mb.bone = None
    return mb


def tpl_field():
    """template (not exported): the meadow behind the sheep in the field drawing = the grass swatch (big and clean on
    the left of the sheep)"""
    mb = MB()
    pts = [(-0.175, -0.022), (0.085, -0.022), (0.085, 0.030), (0.060, 0.046), (0.020, 0.064), (-0.040, 0.082),
           (-0.090, 0.092), (-0.135, 0.090), (-0.175, 0.078)]
    front_poly(mb, pts, -0.06, "field")
    for x0 in (-0.160, -0.110, -0.050):                                  # a few grass tufts (drawn)
        deco("field", (x0, -0.012, -0.059), (x0 + 0.004, 0.000, -0.059))
        deco("field", (x0 + 0.006, -0.012, -0.059), (x0 + 0.007, 0.002, -0.059))
    return make_obj("tpl_field", mb, None, smooth_angle=30)


def build_flock(root):
    """armature `flock`: bones sheep1..sheep4 (the contract nodes, at each sheep's feet) with Body / Head children; the
    skinned `flockMesh` = four sheep, each drawn as the one sheep of the field drawing (side view, far side mirrors)"""
    bones = []
    for i, ((x, z), f) in enumerate(SHEEP, start=1):
        yaw = math.atan2(f[0], f[1]) - math.pi / 2                    # local +x -> facing f
        c, s = math.cos(yaw), math.sin(yaw)

        def W(p, x=x, z=z, c=c, s=s):
            return (x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c)
        bones += [("sheep%d" % i, W((0, 0, 0)), W((0, 0.03, 0)), None),
                  ("sheep%dBody" % i, W((0, 0.053, 0)), W((0, 0.085, 0)), "sheep%d" % i),
                  ("sheep%dHead" % i, W((0.040, 0.062, 0)), W((0.060, 0.090, 0)), "sheep%dBody" % i)]
    rig = make_rig("flock", root, (-0.40, 0.0, 0.0), bones)
    allm = MB()
    for i, ((x, z), f) in enumerate(SHEEP, start=1):
        yaw = math.atan2(f[0], f[1]) - math.pi / 2
        c, s = math.cos(yaw), math.sin(yaw)
        m = sheep_mesh(i)
        base = len(allm.V)
        for (px, ph, pz), w in zip(m.V, [m.W[j] for j in range(len(m.V))]):
            allm.V.append((x + px * c + pz * s, ph, z - px * s + pz * c))
            allm.P.append((px, ph, pz))                               # drawing model: the one sheep at the origin
            allm.W[len(allm.V) - 1] = w
        for fidx, r, sm, nr_ in zip(m.F, m.R, m.S, m.N):
            allm.F.append([j + base for j in fidx]); allm.R.append(r); allm.S.append(sm); allm.N.append(nr_)
    if "field" in DECOR:                       # sheep_mesh ran 4 times: keep one copy of its drawn lines
        seen, out = set(), []
        for e in DECOR["field"]:
            if e not in seen:
                seen.add(e); out.append(e)
        DECOR["field"] = out
    ob = make_obj("flockMesh", allm, rig, origin=(-0.40, 0.0, 0.0), smooth_angle=60)
    skin(ob, rig)
    return rig, ob


def anim_flock(rig):
    n = 4 * FPS
    lat = {}
    for i, ((x, z), f) in enumerate(SHEEP, start=1):
        L = math.hypot(*f)
        lat[i] = (-f[1] / L, 0.0, f[0] / L)                               # lateral axis (pitch the head down)
        lat[i] = (f[1] / L, 0.0, -f[0] / L)

    def fn(b, u):
        i = int(b[5])
        rest = b[6:]
        ph = 0.23 * i
        s = math.sin
        if rest == "Head":
            ang = math.radians(-16 * bump(u, (0.30 + 0.27 * i) % 1.0, 0.16) + 3 * s(TAU * 2 * u + i))
            return (lat[i], ang, (1, 1, 1))
        if rest == "Body":
            br = 0.022 * s(TAU * 3 * u + ph * TAU)
            return ((0, 1, 0), 0.0, (1 + 0.5 * br, 1 + br, 1 + 0.5 * br))
        return ((0, 1, 0), 0.0, (1, 1, 1))
    return key_pose(rig, n, fn, "sheep_idle")


# ============================================================================================ the star, olives
def star_poly():
    x, h, _ = STAR
    rl, rs, ri = STAR_R
    pts = []
    for k in range(16):
        a = math.pi / 2 - TAU * k / 16
        r = (rl if k % 4 == 0 else rs) if k % 2 == 0 else ri
        pts.append((x + r * math.cos(a), h + r * math.sin(a)))
    return pts


def build_star(root):
    """armature `star` (bone starSpin along +z at the centre) with the skinned `starMesh`: a puffy eight-point star
    (four long points, four short), its round heart drawn as a line; hidden until S06 by the timeline"""
    x, h, z = STAR
    rig = make_rig("star", root, STAR, [("starSpin", (x, h, z), (x, h, z + 0.05), None)])
    mb = MB()
    mb.bone = "starSpin"
    puff(mb, star_poly(), z, 0.0085, "star", rad=0.016, edge=0.30, step=0.0042)
    mb.bone = None
    heart = [(x + 0.0135 * math.cos(a), h + 0.0135 * math.sin(a), z + 0.0090) for a in np.linspace(0, TAU, 28,
                                                                                                    endpoint=False)]
    deco_poly("star", heart)                                             # the star's heart (a drawn circle)
    ob = make_obj("starMesh", mb, rig, origin=STAR, smooth_angle=70)
    skin(ob, rig)
    return rig, ob


def anim_star(rig):
    n = 8 * FPS

    def fn(b, u):
        pul = 1.0 + 0.07 * math.sin(2 * TAU * u)
        return ((0, 0, 1), math.radians(22 * math.sin(TAU * u)), (pul, pul, pul))
    return key_pose(rig, n, fn, "star_twinkle")


def build_olives(root):
    """`olives`: five small olive trees on the plain behind the stable (trunk = wood, crown = the meadow's green)"""
    mb = MB()
    mb.nr = True
    for k, (x, z, H) in enumerate(OLIVES):
        tube(mb, [(x, 0.0, z), (x + 0.006, H * 0.35, z), (x - 0.004, H * 0.55, z + 0.004)], [0.010, 0.008, 0.006],
             "trunk", seg=7)
        for j, (dx, dh, dz, r) in enumerate(((0.0, 0.70, 0.0, 0.040), (0.030, 0.58, 0.008, 0.030),
                                              (-0.028, 0.60, -0.006, 0.030), (0.006, 0.84, -0.004, 0.026))):
            lumpy(mb, (x + dx, H * dh, z + dz), r * H / 0.14, "crown", seg=10, rings=6, sh=0.75, amp=0.16,
                  seed=3 * k + j)
    return make_obj("olives", mb, root, origin=(OLIVES[0][0], 0.0, OLIVES[0][1]), smooth_angle=60)


# ============================================================================================ meadow (detail pass)
def build_meadow(root):
    """`meadow` (2026-12-02 detail pass, owner: "草地是一块平涂的亮绿，像塑料"): tufts of grass blades over the grass
    zone, denser and taller along the road and stable-floor edges so grass and earth meet softly instead of at a cut;
    some dry blades; small stones along the road edges and here and there; a few flowers. No raster: blades take the
    meadow's texel (the child's grass colour), dry blades the hay's, stones the rock's, flowers the star's and the
    wool's, so every colour still comes from the page. Light and shadow on the blades make the texture. Clear of every
    mark and walk (0.03: the robes cover the low tufts), of footprints (+0.012) and of the hills."""
    rnd = random.Random(23)
    mb = MB()
    mb.nr = True
    rps = road_polys(); fp = floor_poly(); feat = [np.asarray(p) for p in FEATURES]
    edges = rps + [fp]
    x0, x1, z0, z1 = PAGE_RECT

    def edge_d(x, z):                                  # + outside every road / floor, - inside one
        P = np.array([[x, z]])
        d = min(float(_edge_dist(P, p)[0]) for p in edges)
        return -d if any(in_poly((x, z), p) for p in edges) else d

    def feat_ok(x, z, m):
        P = np.array([[x, z]])
        return all(not in_poly((x, z), p) and float(_edge_dist(P, p)[0]) > m for p in feat)

    def ground_h(x, z):
        e = edge_d(x, z)
        if e < 0:
            return 0.0007 if in_poly((x, z), fp) else 0.0009
        return 0.0005 + grass_relief(x, z, rps, fp, feat)

    def blade_tri(base, yaw, tilt, h, w, reg):
        """one double-sided triangle blade (separate front / back vertices: flat light on both sides)"""
        bx, bz = base
        y0 = ground_h(bx, bz) - 0.0004
        dx, dz = math.cos(yaw), math.sin(yaw)          # the blade leans this way
        sx, sz = -dz, dx                               # its width runs this way
        tip = (bx + dx * h * tilt, y0 + h, bz + dz * h * tilt)
        L = (bx - sx * w / 2, y0, bz - sz * w / 2); R = (bx + sx * w / 2, y0, bz + sz * w / 2)
        n = Vector((dx * 0.9, -tilt * 0.4 + 0.25, dz * 0.9))
        for sgn in (1, -1):
            mb.fo([mb.v(*L), mb.v(*R), mb.v(*tip)], reg, tuple(n * sgn))

    def tuft(x, z, scale, dry=0.07):
        nb = 3 if rnd.random() < 0.55 else 4
        a0 = rnd.uniform(0, TAU)
        for k in range(nb):
            a = a0 + TAU * k / nb + rnd.uniform(-0.5, 0.5)
            r = rnd.uniform(0.0008, 0.0030) * scale
            h = rnd.uniform(0.0065, 0.0125) * scale
            w = rnd.uniform(0.0030, 0.0042) * min(1.3, scale)
            blade_tri((x + r * math.cos(a), z + r * math.sin(a)), a, rnd.uniform(0.25, 0.55), h, w,
                      "dry" if rnd.random() < dry else "blade")

    n_t = n_s = n_f = 0
    step = 0.022

    def patch(x, z):                                   # 0..1: where the grass grows thick and tall (not a lattice)
        return min(1.0, max(0.0, 0.5 + 0.30 * math.sin(11.0 * x + 0.7) * math.sin(9.0 * z + 2.1)
                            + 0.25 * math.sin(23.0 * x - 17.0 * z + 1.3)))
    for j, z in enumerate(np.arange(-0.895, z1 - 0.008, step)):
        for x in np.arange(x0 + 0.010 + (j % 2) * step / 2, x1 - 0.008, step):
            x_ = float(x + rnd.uniform(-0.4, 0.4) * step); z_ = float(z + rnd.uniform(-0.4, 0.4) * step)
            if not (x0 + 0.008 < x_ < x1 - 0.008 and z0 < z_ < z1 - 0.008):
                continue
            e = edge_d(x_, z_)
            if e < 0.004 or not feat_ok(x_, z_, 0.012) or clear_dist(x_, z_) < 0.030:
                continue
            g = patch(x_, z_)
            if rnd.random() < 0.45 + 0.50 * g:
                tuft(x_, z_, rnd.uniform(0.80, 1.05) * (0.85 + 0.35 * g)); n_t += 1
            if rnd.random() < 0.010:
                gy = ground_h(x_ + 0.008, z_ - 0.006)
                lumpy(mb, (x_ + 0.008, gy, z_ - 0.006), rnd.uniform(0.0040, 0.0065), "stone", seg=6, rings=3,
                      sh=0.55, amp=0.28, seed=rnd.uniform(0, 50), smooth=True, flat_bottom=gy); n_s += 1
            if rnd.random() < 0.035 and clear_dist(x_, z_) > 0.05:
                c = (x_ - 0.006, z_ + 0.005); hh = ground_h(*c) + rnd.uniform(0.006, 0.009)
                reg = "flower" if rnd.random() < 0.6 else "bloom"
                for k in range(5):                     # five petals round a raised centre, facing up
                    a = TAU * k / 5 + rnd.uniform(-0.2, 0.2)
                    p0 = (c[0], hh, c[1]); p1 = (c[0] + 0.0040 * math.cos(a - 0.45), hh + 0.0006, c[1] + 0.0040 * math.sin(a - 0.45))
                    p2 = (c[0] + 0.0040 * math.cos(a + 0.45), hh + 0.0006, c[1] + 0.0040 * math.sin(a + 0.45))
                    for sgn in (1, -1):
                        mb.fo([mb.v(*p0), mb.v(*p1), mb.v(*p2)], reg, (0, sgn, 0))
                blade_tri((c[0], c[1]), rnd.uniform(0, TAU), 0.1, hh - ground_h(*c), 0.0012, "blade"); n_f += 1
    # the soft border: a row of taller tufts along every road / floor edge, half on the earth, with stones
    for poly in edges:
        ring = _resample(np.asarray(poly), 0.016)
        for i, (x, z) in enumerate(ring):
            x = float(x) + rnd.uniform(-0.004, 0.004); z = float(z) + rnd.uniform(-0.004, 0.004)
            if not (x0 + 0.008 < x < x1 - 0.008 and z0 < z < z1 - 0.008) or z < -0.895:
                continue
            if not feat_ok(x, z, 0.010) or clear_dist(x, z) < 0.030:
                continue
            if rnd.random() < 0.80:
                tuft(x, z, rnd.uniform(1.05, 1.45), dry=0.18); n_t += 1
            if rnd.random() < 0.22:
                c = np.asarray(poly).mean(0); d = np.array([x, z]) - c; d = d / (np.linalg.norm(d) + 1e-9)
                sx, sz = x - 0.010 * float(d[0]), z - 0.010 * float(d[1])      # a little inside, on the earth
                if clear_dist(sx, sz) > 0.030 and edge_d(sx, sz) < 0.0:
                    gy = ground_h(sx, sz)
                    lumpy(mb, (sx, gy, sz), rnd.uniform(0.0035, 0.0070), "stone", seg=6, rings=3, sh=0.5,
                          amp=0.30, seed=rnd.uniform(0, 50), smooth=True, flat_bottom=gy); n_s += 1
    print("MEADOW", n_t, "tufts", n_s, "stones", n_f, "flowers", len(mb.F), "faces")
    return make_obj("meadow", mb, root, smooth_angle=30, merge=False)


# ============================================================================================ hills, ground
def hill_top(x):
    return 0.112 + 0.042 * math.sin(5.3 * x + 0.9) + 0.020 * math.sin(13.0 * x + 2.2) + 0.008 * math.sin(29 * x)


def build_hills(root):
    """`hills`: a low rolling ridge along the back (z -1.225..-0.88, max 0.18), smooth"""
    mb = MB()
    zb, zf = HILLS
    xs = np.linspace(PAGE_RECT[0], PAGE_RECT[1], 63)
    zs = np.linspace(zb, zf, 19)
    ids = []
    for x in xs:
        row = []
        zc = -1.06 + 0.03 * math.sin(4.0 * x)
        for z in zs:
            t = (z - zb) / (zf - zb)
            prof = math.sin(math.pi * min(1.0, max(0.0, t))) ** 1.6
            skew = 1.0 - 0.25 * (z - zc) / (zf - zb)
            row.append(mb.v(x, 0.0003 + min(0.18, hill_top(x)) * prof * max(0.3, skew), z))
        ids.append(row)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            mb.fo([ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]], "hill", (0, 1, 0), True)
    return make_obj("hills", mb, root, origin=(0.0, 0.0, -1.05), smooth_angle=60)


def road_polys():
    out = []
    for cl, w in ((ROAD_MAIN, ROAD_W[0]), (ROAD_MAGI, ROAD_W[1]), (ROAD_DOOR, ROAD_W[2])):
        out.append(strip_poly(catmull(cl, 0.010), w, w))
    return out


def floor_poly():
    x0, x1, z0, z1 = FLOOR_ZONE
    r = 0.05
    pts = [(x0, z0), (x1, z0)]
    for a in np.linspace(0, math.pi / 2, 6):
        pts.append((x1 - r + r * math.cos(a), z1 - r + r * math.sin(a)))
    for a in np.linspace(math.pi / 2, math.pi, 6):
        pts.append((x0 + r + r * math.cos(a), z1 - r + r * math.sin(a)))
    return np.array(pts)


def _circle(c, r, n=20):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def _rect(x0, x1, z0, z1):
    return np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)])


FEATURES = [_rect(WALL[0], WALL[1], WALL[2], WALL[3]), _rect(*HOUSE[:4]), _rect(*INN[:4])] + \
           [_rect(*t[:4]) for t in TOWN] + [_circle(FIRE, 0.04), _circle(ROCK[:2], 0.045)] + \
           [_circle(s[0], 0.05) for s in SHEEP] + [_circle(o[:2], 0.05) for o in OLIVES]


def grass_relief(x, z, rps, fp, feat):
    """gentle relief of the grass zone (<= 0.006), flat within 0.06..0.16 of every mark, path, road, floor, footprint"""
    d = clear_dist(x, z)
    P = np.array([[x, z]])
    for p in rps + [fp]:
        d = min(d, float(_edge_dist(P, p)[0]) if not in_poly((x, z), p) else 0.0)
    for p in feat:
        d = min(d, float(_edge_dist(P, p)[0]) if not in_poly((x, z), p) else 0.0)
    w = min(1.0, max(0.0, (d - 0.06) / 0.10)); w = w * w * (3 - 2 * w)
    n = 0.5 + 0.30 * math.sin(9.0 * x + 1.3) * math.sin(7.0 * z + 0.4) + 0.20 * math.sin(17 * x - 11 * z + 2.0)
    return 0.006 * w * min(1.0, max(0.0, n))


def build_ground(root):
    """`ground`: ONE mesh over the whole page rectangle (no holes), zones grass / road / floor (separate vertices at the
    zone borders), gentle relief (<= 0.006) on the grass only, fading to flat within 0.06..0.16 of every mark, path,
    road, floor edge and footprint"""
    rps = road_polys(); fp = floor_poly()
    x0, x1, z0, z1 = PAGE_RECT
    outlines = [_resample(np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)]), 0.02)]
    outlines += [_resample(p, 0.010) for p in rps] + [_resample(fp, 0.012)]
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
        if in_poly(c, fp):
            return "floor"
        if any(in_poly(c, p) for p in rps):
            return "road"
        return "grass"

    def relief(x, z):
        return grass_relief(x, z, rps, fp, feat)
    base = {"grass": 0.0005, "road": 0.0009, "floor": 0.0007}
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
                if reg == "grass":
                    if i not in hcache:
                        hcache[i] = relief(x, z)
                    hh = base[reg] + hcache[i]
                else:
                    hh = base[reg]
                idx[reg][i] = mb.v(x, hh, z)
            q.append(idx[reg][i])
        mb.fo(q, reg, UP, True)
    return make_obj("ground", mb, root, smooth_angle=35)


# ============================================================================================ drawings / UV
def _chars_proposal():
    """the lead's boxes for the cast (sheet art units): bottom row y 0..0.35 across, magus and baby boxes (CONTRACT §2)"""
    return {"mary": {"sheetX": -0.34, "sheetY": 0.015, "height": 0.279, "box": [-0.485, 0.0, -0.17, 0.35]},
            "joseph": {"sheetX": 0.0, "sheetY": 0.015, "height": 0.312, "box": [-0.17, 0.0, 0.17, 0.35]},
            "shepherd": {"sheetX": 0.34, "sheetY": 0.015, "height": 0.300, "box": [0.17, 0.0, 0.485, 0.35]},
            "magus": {"sheetX": 0.29, "sheetY": 0.385, "height": 0.309, "box": [0.16, 0.38, 0.42, 0.73]},
            "baby": {"sheetX": -0.29, "sheetY": 0.425, "height": 0.13, "box": [-0.40, 0.40, -0.18, 0.50]}}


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
    "stable": dict(P_OBL(0.0, 0.30), scale=1.30, cx=-0.268, y0=0.880, decorOnly=["stone", "thatch", "hay"],
                   members=["shed"]),
    "inn":    dict(P_OBL(0.0, 0.25), scale=1.75, cx=0.090, y0=0.962, decorOnly=["innWall", "innDoor", "townWall"],
                   members=["inn"]),
    "star":   dict(P_FRONT(), scale=0.45, cx=0.355, y0=0.952, decorOnly=["star"], members=["starMesh"]),
    "manger": dict(P_OBL(0.0, 0.45), scale=0.76, cx=0.088, y0=0.780, decorOnly=["wood", "hay"], members=["manger"]),
    "fire":   dict(P_OBL(0.0, 0.25), scale=0.70, cx=0.350, y0=0.772, decorOnly=["flame", "rock"],
                   members=["fireFlame", "fireRing", "rock"]),
    "house":  dict(P_OBL(0.0, 0.35), scale=1.45, cx=-0.360, y0=0.553, decorOnly=["wall", "door", "window", "bench", "road"],
                   members=["house", "bench"]),
    "donkey": dict(P_FRONT(), scale=1.00, cx=-0.100, y0=0.527, decorOnly=["blanket", "muzzle"], members=["donkeyBody"]),
    "field":  dict(P_FRONT(), scale=0.90, cx=-0.010, y0=0.374, decorOnly=["field", "wool"], members=["flockMesh"]),
}
TEMPLATES = {"field": [], "house": []}
# named texels: no-raster bits take one clean texel of a printed region
CONSTS = {"shed": {"wood": ("manger", "wood"), "lantern": ("star", "star")},
          "house": {"beam": ("manger", "wood")},
          "inn": {"glow": ("star", "star"), "beam": ("manger", "wood"), "innDoor": ("inn", "innDoor")},
          "fireFlame": {"flame": ("fire", "flame")},
          "fireRing": {"log": ("manger", "wood")},
          "olives": {"trunk": ("manger", "wood"), "crown": ("field", "field")},
          "meadow": {"blade": ("field", "field"), "dry": ("stable", "hay"), "stone": ("fire", "rock"),
                     "flower": ("star", "star"), "bloom": ("field", "wool")}}
# zone maps: ground zones and the hills sample one clean rectangle of a printed swatch region (affine in the page)
ZONES = {"ground": {"grass": ("field", "field"), "road": ("house", "road"), "floor": ("stable", "hay")},
         "hills": {"hill": ("field", "field")}}
ZONE_BOX = {"grass": PAGE_RECT, "road": None, "floor": (FLOOR_ZONE[0], FLOOR_ZONE[1], FLOOR_ZONE[2], FLOOR_ZONE[3])}
RS = [1]
ORDER = ["ground", "hills", "shed", "manger", "donkey", "house", "bench", "inn", "fire", "rock", "flock", "star",
         "olives", "meadow"]
MESH_OF = {"donkey": "donkeyBody", "fire": "fireFlame", "flock": "flockMesh", "star": "starMesh"}
HIDDEN = ["star"]
ANIMS = {"donkey_idle": {"node": "donkey", "mesh": "donkeyBody", "length": 6.0},
         "fire_flicker": {"node": "fire", "mesh": "fireFlame", "length": 2.0},
         "sheep_idle": {"node": "flock", "mesh": "flockMesh", "length": 4.0, "bones": ["sheep1", "sheep2", "sheep3", "sheep4"]},
         "star_twinkle": {"node": "star", "mesh": "starMesh", "length": 8.0}}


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
                       "written by pipeline/nt_stable.py. constUV = texels the set samples (named texels, and the "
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


# ============================================================================================ build
STATE = {}


def mode_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    root = link(bpy.data.objects.new("stable", None))
    objs, rigs = {}, {}
    objs["ground"] = build_ground(root)
    objs["hills"] = build_hills(root)
    objs["shed"] = build_shed(root)
    objs["manger"] = build_manger(root)
    rigs["donkey"], objs["donkeyBody"] = build_donkey(root)
    objs["house"] = build_house(root)
    objs["bench"] = build_bench(root)
    objs["inn"] = build_inn(root)
    rigs["fire"], objs["fireFlame"], objs["fireRing"] = build_fire(root)
    objs["rock"] = build_rock(root)
    rigs["flock"], objs["flockMesh"] = build_flock(root)
    rigs["star"], objs["starMesh"] = build_star(root)
    objs["olives"] = build_olives(root)
    objs["meadow"] = build_meadow(root)
    tmp = {"tpl_field": tpl_field(), "tpl_house": tpl_road()}
    bpy.context.view_layer.update()
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("STABLE_TRIS", total, json.dumps(tris))
    lay = check_layout()
    hard, phard, pmarg = check_clearance(objs)
    print("LAYOUT", "OK" if not lay else lay)
    print("BBOXES", json.dumps({g: [round(float(v), 3) for v in d["bboxSheet"]] for g, d in DRAWINGS.items()}))
    print("CLEARANCE", "OK" if not hard else json.dumps(hard))
    print("CLEARANCE_MIN", json.dumps(MARGINS))
    if PROPOSED:
        print("CLEARANCE_PROPOSED", "OK" if not phard else json.dumps(phard))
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
    # the looping set clips
    acts = {"donkey_idle": anim_donkey(rigs["donkey"]), "fire_flicker": anim_fire(rigs["fire"]),
            "sheep_idle": anim_flock(rigs["flock"]), "star_twinkle": anim_star(rigs["star"])}
    sc.frame_start, sc.frame_end = 1, 8 * FPS + 1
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
        meshes = [mesh] + (["fireRing"] if name == "fire" else [])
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
    for i, ((x, z), f) in enumerate(SHEEP, start=1):
        nodes["sheep%d" % i] = [round(x, 4), 0.0, round(z, 4)]
    nodes["stable"] = [0.0, 0.0, 0.0]
    rectd = {"%s.%s" % k: {"uv": [round(c, 5) for c in v], "px": list(pxbox[k])} for k, v in rects.items()}
    ground = {
        "rect": list(PAGE_RECT), "y": 0.0005, "relief": "<= 0.006, grass only, 0 within 0.06 of every mark, path, "
                                                         "road, floor edge and footprint (full at 0.16)",
        "zones": {"grass": {"swatch": "field.field", "pageBox": list(zboxes["grass"])},
                  "road": {"swatch": "house.road", "pageBox": [round(c, 4) for c in zboxes["road"]],
                           "centrelines": {"main": ROAD_MAIN, "magi": ROAD_MAGI, "door": ROAD_DOOR},
                           "width": list(ROAD_W)},
                  "floor": {"swatch": "stable.hay", "pageBox": list(zboxes["floor"])}},
        "hills": {"swatch": "field.field", "map": "u = x across the page, v = height / 0.18"},
        "swatchRects": rectd,
        "mapping": "per vertex: (s, t) = ((x - box.x0) / (box.x1 - box.x0), (box.z1 - z) / (box.z1 - box.z0)); "
                   "uv = rect.uv0 + (s, t) * (rect.uv1 - rect.uv0): the child's colouring of the swatch, magnified, "
                   "fills the zone; every rect is >= 7 px from any printed line",
    }
    clear = {"hard": "OK" if not hard else hard,
             "nearest": {"note": "[low zone (y+0.012..0.17), overhead (y+0.17..head top)] nearest plan distance "
                                 "(needs >= 0.05 / 0.035)", **MARGINS},
             "exempt": {k: sorted(v) for k, v in EXEMPT.items()},
             "marks": {k: list(v) for k, v in MARKS.items()}, "paths": [[l, ls] for l, ls in PATHS]}
    s = {
        "generatedBy": "pipeline/nt_stable.py", "doc": "docs/nativity/SET.md", "contract": "docs/nativity/CONTRACT.md §6",
        "root": "stable",
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": nodes,
        "footprints": {
            "page": list(PAGE_RECT), "floorZone": list(FLOOR_ZONE),
            "shed": {"wall": list(WALL), "roof": list(ROOF), "posts": [list(p) for p in POSTS], "postR": POST_R,
                     "beam": list(BEAM), "lantern": list(LANTERN), "hayPile": [list(HAY[0]), HAY[1], HAY[2], HAY[3]]},
            "manger": {"centre": list(MANGER), "size": [2 * MANGER_HX, 2 * MANGER_HZ], "top": MANGER_TOP,
                       "hayAtCentre": MANGER_HAY, "hayUnderBaby": [0.050, 0.052]},
            "donkey": {"at": list(DONKEY), "facing": "+x", "bodyX": [DONKEY[0] - 0.078, DONKEY[0] + 0.152],
                       "bodyZ": [DONKEY[1] - 0.036, DONKEY[1] + 0.036], "earTop": 0.233},
            "house": list(HOUSE), "door": list(DOOR), "window": list(WINDOW),
            "bench": {"centre": [BENCH[0], BENCH[1]], "seatTop": BENCH[2], "x": [BENCH[0] - 0.041, BENCH[0] + 0.041],
                      "z": [BENCH[1] - 0.027, BENCH[1] + 0.025]},
            "inn": list(INN), "innDoor": list(INN_DOOR), "townHouses": [list(t) for t in TOWN],
            "fire": {"centre": list(FIRE), "stoneRingOuter": 0.038}, "rock": list(ROCK),
            "sheep": [{"node": "sheep%d" % i, "at": list(p), "facing": list(f)} for i, (p, f) in enumerate(SHEEP, 1)],
            "star": {"centre": list(STAR), "radii": list(STAR_R)},
            "olives": [list(o) for o in OLIVES], "hills": {"z": list(HILLS), "maxHeight": 0.18}},
        "ground": ground,
        "animations": {k: {**v, "fps": FPS, "loop": True} for k, v in ANIMS.items()},
        "hiddenAtStart": list(HIDDEN),
        "propAnchors": {},
        "uvRule": {"linear": "a = A.P, b = B.P: u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227",
                   "drawingModel": "P = the vertex, or its place in the drawing for remapped pieces (bench beside the "
                                   "house, the two town houses beside the inn, the rock beside the flame, every sheep "
                                   "= the one sheep of the field drawing)",
                   "edgeOn": "faces with |n . D| < 0.22 (n in drawing space), and faces whose centre lands on another "
                             "region of their own drawing, take one clean texel of their own region",
                   "namedTexels": "no-raster bits take one texel of a named (drawing, region); constUV in "
                                  "model/set_id_2x.json",
                   "zones": "ground zones and the hills: affine map of the page into one clean swatch rectangle "
                            "(see ground)"},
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
    save_png(line, os.path.join(SETDIR, "stable_drawings_lineart.png"))
    save_png(demo, os.path.join(SETDIR, "stable_drawings_demo.png"))
    tex = np.where(mask[..., None], grain, 0.0); got = mask.copy()
    for _ in range(10):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = shift(got, dy, dx); sv = shift(tex, dy, dx)
            take = sm & ~got
            tex[take] = sv[take]; got |= take
    tex[~got] = 1.0
    return tex, demo


# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "veil": "#4F7FC1", "dress": "#D98A7E", "jRobe": "#8C6A48", "jHead": "#EADFC8",
          "sTunic": "#6E8FA6", "sVest": "#F1E8D4", "mRobe": "#2E7D7A", "mTurban": "#7A4FA0", "gRobe": "#F4F0FF",
          "gWing": "#FFFFFF", "swaddle": "#F5F0E2", "hairD": "#4A3222"}
PV_SPEC = {"mary": (0.279, "dress", "veil", "veil"), "joseph": (0.312, "jRobe", "jRobe", "jHead"),
           "shepherd": (0.300, "sTunic", "sVest", "jHead"), "magus": (0.309, "mRobe", "mRobe", "mTurban"),
           "gabriel": (0.40, "gRobe", "gRobe", "hairD")}


def mannequins(layout):
    """preview stand-ins only (not shipped): who -> (x, z, y, face (dx, dz), pose); pose '' standing, 'kneel',
    'sit' (base = seat height), 'lie' (the baby, along x)"""
    for k, v in PV_COL.items():
        if k not in REGION_MATS:
            REGION_MATS[k] = flat_mat("pvm_" + k, v, 0.6)
    for who, (x, z, y, fc, pose) in layout.items():
        mb = MB()
        if who == "baby":
            sphere(mb, (0.0, 0.016, 0.0), 0.022, "swaddle", seg=12, rings=7, sx=2.2, sh=0.8, sz=0.9)
            sphere(mb, (-0.050, 0.020, 0.004), 0.016, "skin", seg=12, rings=7)
        else:
            H, body, top, hair = PV_SPEC[who]
            k = 0.62 if pose == "kneel" else (0.55 if pose == "sit" else 1.0)
            Hh = H * k
            lathe(mb, [(0.0, 0.0), (0.045, 0.0), (0.043, 0.02), (0.038, 0.36 * Hh)], body, seg=18)
            lathe(mb, [(0.038, 0.36 * Hh), (0.042, 0.56 * Hh), (0.034, 0.75 * Hh), (0.0, 0.78 * Hh)], top, seg=18)
            sphere(mb, (0.0, Hh - 0.038, 0.0), 0.033, "skin", seg=14, rings=9)
            lathe(mb, [(0.0, Hh - 0.048), (0.035, Hh - 0.038), (0.034, Hh - 0.010), (0.0, Hh)], hair, C=(0, 0, -0.006),
                  seg=16)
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
    """phone-camera views of the key shots with stand-ins, overviews and close-ups; lit warm key + cool rim + fill"""
    if not STATE or "tex" not in STATE:
        raise SystemExit("preview needs a build in the same run: use `-- all`")
    sc = bpy.context.scene
    objs = STATE["objs"]
    img = save_png(STATE["tex"], os.path.join(WORK, "stable_preview_texture.png")); img.pack()
    pmat = tex_mat("pv_set", img)
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
    sheet = save_png(STATE["demo"], os.path.join(WORK, "stable_preview_sheet.png")); sheet.pack()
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
    try:
        pm.use_nodes = True
    except Exception:
        pass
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
    fill.location = B(0.0, 0.8, 1.2)
    fill.rotation_euler = (B(0, 0.1, -0.2) - fill.location).to_track_quat('-Z', 'Y').to_euler()
    sc.world = bpy.data.worlds.new("w")
    try:
        sc.world.use_nodes = True
    except Exception:
        pass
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
    M = {k: (v[0], v[1]) for k, v in MARKS.items()}
    show("starMesh", False)
    cast({})
    phone = ((0.0, 1.40, 1.30), (0.0, 0.06, -0.42), 52, (720, 1280))
    shoot("stable_preview_phone_set", *phone)
    show("starMesh", True)
    finale = {"mary": (M["STABLE_M"][0], M["STABLE_M"][1], 0.0, toward(M["STABLE_M"], MANGER), "kneel"),
              "joseph": (M["STABLE_J"][0], M["STABLE_J"][1], 0.0, toward(M["STABLE_J"], MANGER), ""),
              "shepherd": (-0.17, -0.27, 0.0, toward(M["SHEP_K"], MANGER), "kneel"),
              "magus": (0.13, -0.28, 0.0, toward(M["MAGI_K"], MANGER), "kneel"),
              "baby": (0.02, -0.405, MANGER_HAY, V_, "lie")}
    cast(finale)
    shoot("stable_preview_phone", *phone)
    phone_shot("pv_s06_manger", (0.02, 0.10, -0.42), 0.50, 0.20, -10)
    phone_shot("pv_s12_finale", (0.02, 0.10, -0.40), 0.80, 0.30, 10)
    shoot("stable_preview_star", (0.10, 0.55, 0.60), (0.04, 0.45, -0.50), 38, (900, 1200))
    show("starMesh", False)
    cast({"mary": (0.30, 0.03, 0.0, toward(M["HOUSE_M"], (0.12, 0.08)), ""),
          "gabriel": (0.12, 0.08, 0.06, toward((0.12, 0.08), M["HOUSE_M"]), "")})
    phone_shot("pv_s01_house", (0.40, 0.12, -0.10), 0.95, 0.40, 20)
    phone_shot("pv_s02_angel", (0.30, 0.14, 0.03), 0.55, 0.18, -35)
    cast({"joseph": (0.47, 0.00, BENCH[2] - 0.075, V_, "sit"),
          "gabriel": (0.27, 0.12, 0.10, toward((0.27, 0.12), (0.47, 0.0)), "")})
    phone_shot("pv_s03_bench", (0.47, 0.12, 0.0), 0.55, 0.16, -30)
    cast({"mary": (0.20, -0.22, 0.0, toward(M["ROAD_2"], (0.40, -0.70)), ""),
          "joseph": (0.27, -0.25, 0.0, toward(M["ROAD_2J"], (0.0, -0.57)), "")})
    phone_shot("pv_s05_inn", (0.40, 0.15, -0.70), 0.75, 0.24, -25)
    cast({"shepherd": (-0.40, 0.06, 0.0, toward(M["FIRE_S"], FIRE), "sit"),
          "gabriel": (-0.18, 0.12, 0.10, toward(M["FIELD_G"], M["FIRE_S"]), "")})
    phone_shot("pv_s07_fire", (-0.40, 0.12, 0.06), 0.55, 0.18, 25)
    phone_shot("pv_s08_field", (-0.30, 0.14, 0.08), 0.70, 0.26, 15)
    cast({"magus": (0.58, -0.70, 0.0, toward(M["MAGI_0"], M["MAGI_1"]), "")})
    phone_shot("pv_s10_magus", (0.58, 0.16, -0.70), 0.75, 0.26, -35)
    show("starMesh", True)
    cast({})
    shoot("stable_preview_front", (0.0, 0.30, 2.4), (0.0, 0.20, -0.45), 24, (1600, 1000))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.633); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(SETDIR, "stable_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = ["stable", "ground", "hills", "shed", "manger", "donkey", "house", "bench", "inn", "fire", "rock", "sheep1",
        "sheep2", "sheep3", "sheep4", "star", "olives", "donkeyBody", "fireFlame", "fireRing", "flockMesh",
        "starMesh", "flock"]
CLIPS = {"donkey_idle": "donkey", "fire_flicker": "fire", "sheep_idle": "flock", "star_twinkle": "star"}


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
    for h, mesh in (("star", "starMesh"),):
        if h in names and mesh in names:
            hidden_ok[h] = (mesh == h) or under(names.index(mesh), h)
    under_root = all(under(names.index(n), "stable") for n in NEED[1:] if n in names)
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
