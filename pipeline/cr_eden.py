"""Blender (headless): In the Beginning (story pack `creation`), the set -> assets/creation/model/eden.glb

One tabletop page, the world God makes in seven days (docs/creation/storyboard/story.py, SET.md).
Made from pipeline/jb_uz.py (Job's set: ground with zones, drawings -> UVs, fix_faces, set_id, clearance, write_design,
verify, the animals) with nt_stable.py's meadow detail pass (grass tufts, stones, little flowers). jb_uz.py is not
edited; this is a copy with the Job pieces (house, ruin, ash heap, whirlwind, donkeys, ostrich, the doubled herds,
the path and golden fields) removed and the creation pieces added.
THE WHOLE A4 PAGE IS GROUND (the David way): `ground` covers x -0.62..0.62, z -1.51..+0.244 with two zones, the meadow
(default, the sheep drawing's pasture swatch) and the sea strip at the back (z < -1.32). `meadow` scatters tufts,
stones and flowers over it. `deep` (in hiddenAtStart only for the cover and sheet renders; story.py SHOWS it at t=0) is dark water over the whole page at h 0.04; the story hides it
with grow on day 3, and its origin at the back (0, 0.04, -1.40) draws it back into the sea.
Hidden at start: clouds, sun, moon, stars, trees, flowers, fish, birds, eagle, lions, horse, oxen, sheep, camels,
hippo. Empties: `field` (0, 0, -0.40), `sky` (0, 0.40, -1.00).
Looping set clips: sheep_idle oxen_idle camels_idle (6 s), fishLeap (armature `fish`, 4 s), birdsCircle (armature
`birds`, 8 s). Each keys only its armature's bones, never the node, so grow / hide composes with it.
Unprinted pieces take named texels of printed set regions (CONSTS); zones map the page into one clean swatch rectangle.

Modes (repo root, one Blender at a time, inside /tmp/creation_work/blender.lock):
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
      --python pipeline/cr_eden.py -- build          (build | check | verify | all = build + verify)
Work files: $CR_WORK/set (default /tmp/creation_work/set).
"""
import bpy, bmesh, math, os, sys, json, random, struct
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "all"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = os.path.join(ROOT, "assets/creation/model")
SETDIR = os.path.join(ROOT, "assets/creation/set")
GLB = os.path.join(MODEL, "eden.glb")
BLEND = os.path.join(MODEL, "eden.blend")
DESIGN_JSON = os.path.join(ROOT, "assets/creation/design.json")
ENV = "CR_"
WORK = os.path.join(os.environ.get(ENV + "WORK", "/tmp/creation_work"), "set")
PAGE_MATERIAL = "cr_page"
for d in (MODEL, WORK, SETDIR):
    os.makedirs(d, exist_ok=True)

ART_H = 1.227
PAGE = (1240, 1754)
ART = (120, 283, 1000, 1227)
MAX_TRIS = 75000
TAU = 2 * math.pi
UP = (0.0, 1.0, 0.0)
PAGE_RECT = (-0.62, 0.62, -1.51, 0.244)        # x0 x1 zBack zFront: the whole A4 sheet (page px 1240 x 1754)
FLOOR = PAGE_RECT                              # the kit's strip_poly clips to this
FPS = 24
sys.path.insert(0, HERE)                                                             # noqa: E402
import story_kit                                                                     # noqa: E402
story_kit.include(globals(), "stage")


# ============================================================================================ layout (CONTRACT §6.2)
FIELD_C = (0.0, -0.40)                                   # empty `field` (camera target)
BLOCK = (-0.140, 0.240, -1.040, -0.900, 0.190)           # house main block x0 x1 z0 z1 top (parapet to 0.202)
ROOFROOM = (0.100, 0.220, -1.030, -0.960, 0.236)         # little room on the roof (top <= 0.24)
YARD = (-0.160, 0.260, -0.900, -0.785, 0.050, 0.012)     # courtyard wall x0 x1 z0 zFront height thickness
GATE = (0.000, 0.090)                                    # gap in the front yard wall (x0 x1): the path comes in
DOOR = (0.012, 0.076, 0.104)                             # x0 x1 arch-top on the block front
WINDOWS = ((-0.105, -0.055, 0.112, 0.158), (0.150, 0.200, 0.112, 0.158))   # shutters x0 x1 h0 h1
AWNING = (-0.022, 0.110, -0.900, -0.840, 0.150, 0.124)   # x0 x1 zBack zFront hBack hFront (striped cloth)
ASH = (0.02, -0.22)                                      # ash heap centre (mark ASH, Job sits at y 0.02)
ASH_R, ASH_TOP = 0.070, 0.020
POTS = (((-0.045, -0.282), 0.0155, 0.034, 0.0), ((0.066, -0.274), 0.0140, 0.030, 0.0),
        ((-0.082, -0.200), 0.0125, 0.027, 1.25))         # (x, z), radius, height, tilt (rad, lying on its side)
TREES = ((-0.56, -0.24), (0.56, -0.22))                  # oaks (contract (-0.56, -0.30): moved, SET.md)
POND = (-0.14, -1.18, 0.100, 0.060)                      # centre x z, half axes (0.20 x 0.12)
SEA_Z = -1.32                                            # sea zone: z < SEA_Z + wobble
WHIRL = (0.30, -1.10)
WHIRL_H = 0.80
# herds: (x, z, facing (dx, dz))
HERDS = {
    "sheep": ("sheep", [((0.29, -0.35), (-0.8, 0.5)), ((0.41, -0.33), (0.9, 0.3)), ((0.47, -0.44), (-0.3, 0.95)),
                        ((0.35, -0.47), (-0.9, -0.2)), ((0.43, -0.56), (0.7, 0.6))]),
    "moreSheep": ("sheep", [((0.55, -0.33), (-0.2, 1.0)), ((0.565, -0.46), (-0.6, 0.8)), ((0.53, -0.58), (-1.0, 0.2)),
                            ((0.30, -0.57), (0.6, 0.8)), ((0.22, -0.46), (0.9, -0.4))]),
    "oxen": ("ox", [((-0.34, -0.36), (1.0, 0.12)), ((-0.34, -0.44), (1.0, 0.12)), ((-0.33, -0.53), (1.0, 0.1)),
                    ((-0.33, -0.61), (1.0, 0.1))]),
    "moreOxen": ("ox", [((-0.52, -0.40), (1.0, 0.15)), ((-0.52, -0.48), (1.0, 0.15)), ((-0.51, -0.57), (1.0, 0.1)),
                        ((-0.51, -0.65), (1.0, 0.1))]),
    "camels": ("camel", [((-0.28, -0.75), (1.0, 0.15)), ((-0.44, -0.80), (1.0, 0.1)), ((-0.31, -0.88), (1.0, 0.25))]),
    "moreCamels": ("camel", [((-0.53, -0.93), (1.0, 0.2)), ((-0.40, -1.00), (1.0, 0.3)), ((-0.52, -1.06), (1.0, 0.1))]),
    "donkeys": ("donkey", [((0.38, -0.72), (-1.0, 0.25)), ((0.48, -0.81), (-1.0, 0.3))]),
    "moreDonkeys": ("donkey", [((0.54, -0.67), (-1.0, 0.4)), ((0.53, -0.93), (-1.0, 0.2))]),
}
HERD_ORDER = ["sheep", "oxen", "camels", "donkeys", "moreSheep", "moreOxen", "moreCamels", "moreDonkeys"]
HERD_CENTRE = {}
for _h, (_k, _lst) in HERDS.items():
    HERD_CENTRE[_h] = (round(sum(p[0][0] for p in _lst) / len(_lst), 4), round(sum(p[0][1] for p in _lst) / len(_lst), 4))
LIONS = [((-0.42, -0.46), (1.0, 0.45), 1.0), ((-0.33, -0.41), (-0.6, 0.8), 0.56), ((-0.49, -0.37), (0.7, 0.7), 0.52)]
HORSE = ((0.40, -0.44), (-1.0, 0.35))
EAGLE = (-0.44, -0.90)
OSTRICH = ((0.44, -0.78), (-1.0, 0.25))
HIPPO = ((-0.13, -1.18), (1.0, 0.45))
# ground zones
PATH_W = [(-0.70, 0.050), (-0.46, 0.000), (-0.28, -0.070), (-0.14, -0.150), (-0.03, -0.205)]   # left edge -> ash
PATH_H = [(0.035, -0.265), (0.050, -0.420), (0.035, -0.600), (0.045, -0.800)]                    # ash -> gate
PATH_WIDTH = 0.060
FIELDS = (( -0.62, -0.27, -0.66, -0.29), (0.25, 0.62, -0.99, -0.62))    # x0 x1 z0 z1 (rounded, wobbly edges)


# ============================================================================================ creation layout (overrides)
HERDS = {
    "sheep": ("sheep", [((0.29, -0.52), (-0.8, 0.5)), ((0.41, -0.50), (0.9, 0.3)), ((0.47, -0.61), (-0.3, 0.95)),
                        ((0.35, -0.64), (-0.9, -0.2)), ((0.43, -0.73), (0.7, 0.6))]),
    "oxen": ("ox", [((-0.34, -0.52), (1.0, 0.12)), ((-0.34, -0.60), (1.0, 0.12)), ((-0.33, -0.69), (1.0, 0.1)),
                    ((-0.33, -0.77), (1.0, 0.1))]),
    "camels": ("camel", [((0.30, -0.92), (-1.0, 0.15)), ((0.46, -0.97), (-1.0, 0.1)), ((0.33, -1.06), (-1.0, 0.25))]),
}
HERD_ORDER = ["sheep", "oxen", "camels"]
HERD_CENTRE = {}
for _h, (_k, _lst) in HERDS.items():
    HERD_CENTRE[_h] = (round(sum(p[0][0] for p in _lst) / len(_lst), 4), round(sum(p[0][1] for p in _lst) / len(_lst), 4))
LIONS = [((-0.42, -0.30), (1.0, 0.45), 1.0), ((-0.33, -0.25), (-0.6, 0.8), 0.56), ((-0.49, -0.21), (0.7, 0.7), 0.52)]
HORSE = ((0.40, -0.28), (-1.0, 0.35))
EAGLE = (-0.50, -0.90)
HIPPO = ((-0.13, -1.18), (1.0, 0.45))
TREES = ((-0.56, 0.02), (0.56, 0.04), (-0.34, -1.06), (0.08, -1.02))
TREE_SCALE = (1.0, 1.0, 1.3, 1.25)
FIELDS = ()
SKY_C = (0.0, 0.40, -1.00)
DEEP_H = 0.040
CLOUDS = ((-0.30, 0.50, -1.10, 1.0), (0.10, 0.58, -1.25, 1.25), (0.44, 0.46, -0.92, 0.85))
SUN = (0.34, 0.62, -1.28)
MOON = (-0.36, 0.56, -1.22)
STARS = [(-0.50, 0.66, -1.30), (-0.22, 0.74, -1.38), (0.02, 0.70, -1.20), (0.16, 0.78, -1.40), (0.54, 0.70, -1.10),
         (-0.10, 0.60, -1.05), (0.24, 0.50, -0.98), (-0.42, 0.48, -0.98), (0.50, 0.82, -1.35), (-0.30, 0.82, -1.25)]
FISH = [(-0.40, -1.42), (0.05, -1.44), (0.40, -1.41), (-0.08, -1.16)]
BIRDS = [((-0.20, 0.42, -0.80), 0.09, 0.0), ((0.20, 0.46, -0.72), 0.08, 0.35), ((0.0, 0.50, -0.95), 0.10, 0.7)]
FLOWERS = [(-0.30, 0.12), (0.30, 0.14), (-0.22, -0.40), (0.22, -0.40), (0.0, -0.56), (-0.46, 0.15), (0.46, 0.17)]


# ============================================================================================ marks and paths
HEAD = {"adam": 0.312, "eve": 0.291}
G = 0.0
# label: (x, z, floor y, actor)   every ground mark of docs/creation/storyboard/story.py (PARK is off the page)
MARKS = {
    "ADAM_FORM": (-0.06, -0.14, G, "adam"), "ADAM_NAME": (-0.04, -0.06, G, "adam"),
    "ADAM_SLEEP": (-0.10, -0.12, G, "adam"), "ADAM_END": (-0.08, 0.02, G, "adam"),
    "EVE_AT": (0.12, -0.10, G, "eve"), "EVE_END": (0.08, 0.02, G, "eve"),
}
PATHS = []          # every move in story.py is a snap (no walks across the page)
EXEMPT = {}
PROPOSED = {}
TERRAIN = {"ground", "sea", "pond", "meadow", "deep"}
HARD_PTS = [(v[0], v[1]) for v in MARKS.values()]
HARD_SEGS = [((MARKS[a][0], MARKS[a][1]), (MARKS[b][0], MARKS[b][1])) for _, ls in PATHS for a, b in zip(ls[:-1], ls[1:])]
SOFT_SEGS = []

# demo colouring (DESIGN.md §2, DESIGN-DIRECTION crayons or a step of one). Near-white paint reads as unpainted in
# the app (DGPaperLit `paper` = smoothstep(.60, .86, min rgb)), so no demo colour is paper-white; dark fills are
# warm and saturated (L54).
COLOURS = {
    "pasture": "#7DC795", "field": "#FFD86B", "path": "#D9BC86", "sea": "#4BA3E3",
    "wall": "#E2C58F", "door": "#8E5F3A", "awning": "#F59A2F",
    "ash": "#A69E94", "pot": "#D9774A",
    "wool": "#E3D2AE", "sheepFace": "#6B4A33",
    "ox": "#A0663C", "oxMuzzle": "#D9B48A",
    "camel": "#D2A86A", "rug": "#F49AC1",
    "donkey": "#8F8983", "muzzle": "#D8CCB6",
    "crown": "#5BA35A", "trunk": "#8E5F3A",
}
COLOURS["pasture"] = "#6CC08A"
UNPAINTED = "#C9C391"        # set._BaseColor: unpainted paper (and near-white paint) = soft dry pasture, not paper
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
            self.W[len(self.V) - 1] = ({self.bone: 1.0} if isinstance(self.bone, str) else dict(self.bone))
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


def front_poly(mb, pts, z, reg):
    """a flat polygon (x, h) on the plane z facing +z (doors, windows, templates)"""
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


def ellipsoid(mb, c, axis, L, R, reg, seg=12, rings=7, sv=1.0, smooth=True):
    """ellipsoid with its long axis along `axis` (design, in the x-h plane or any), half length L, radius R"""
    A = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(A.z) < 0.9 else Vector((1, 0, 0))
    U = A.cross(ref).normalized(); V = A.cross(U).normalized()
    prof = [(R * math.sin(math.pi * i / rings), -L * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    prof[0] = (0.0, prof[0][1]); prof[-1] = (0.0, prof[-1][1])
    lathe(mb, prof, reg, C=c, A=tuple(A), U=tuple(U), V=tuple(V), seg=seg, smooth=smooth, sv=sv)


def dedupe_decor(g):
    if g in DECOR:
        seen, out = set(), []
        for e in DECOR[g]:
            if e not in seen:
                seen.add(e); out.append(e)
        DECOR[g] = out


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


# ============================================================================================ the farmhouse
def build_house(root):
    """`house`: a big flat-roofed house of sand-coloured stone (wooden door, two shuttered windows, a little room on
    the roof), a low courtyard wall with a gate, and a striped awning on two poles over the door"""
    mb = MB()
    x0, x1, z0, z1, h = BLOCK
    block(mb, x0, x1, 0.0, h, z0, z1, "wall", cell=0.035, skip=("bottom", "back", "top"))
    grid_z(mb, z0, x0, x1, 0.0, h, "wall", -1, 0.06)
    box(mb, x0 - 0.004, x1 + 0.004, h, h + 0.012, z0 - 0.004, z1 + 0.004, "wall", skip=("bottom",))   # parapet slab
    rx0, rx1, rz0, rz1, rh = ROOFROOM
    box(mb, rx0, rx1, h + 0.012, rh, rz0, rz1, "wall", skip=("bottom",))
    front_poly(mb, [(x_, h + 0.012 + y_) for x_, y_ in arch_pts(rx0 + 0.030, rx0 + 0.078, 0.016)], rz1 + 0.0007,
               "door")                                             # the roof room's door (sits on the roof)
    dx0, dx1, dt = DOOR
    front_poly(mb, arch_pts(dx0, dx1, dt), z1 + 0.0007, "door")
    for wx0, wx1, wh0, wh1 in WINDOWS:
        front_poly(mb, [(wx0, wh0), (wx1, wh0), (wx1, wh1), (wx0, wh1)], z1 + 0.0007, "door")
    # the courtyard wall (front with a gate, two sides)
    yx0, yx1, yz0, yz1, yh, yt = YARD
    gx0, gx1 = GATE
    box(mb, yx0, gx0, 0.0, yh, yz1 - yt, yz1, "wall", skip=("bottom",))
    box(mb, gx1, yx1, 0.0, yh, yz1 - yt, yz1, "wall", skip=("bottom",))
    box(mb, yx0, yx0 + yt, 0.0, yh, yz0, yz1 - yt, "wall", skip=("bottom", "front"))
    box(mb, yx1 - yt, yx1, 0.0, yh, yz0, yz1 - yt, "wall", skip=("bottom", "front"))
    # the awning: a thin sloping cloth (striped: stripes drawn) on two poles (named texel: wood)
    ax0, ax1, az0, az1, ah0, ah1 = AWNING
    th = 0.005
    nxs = 6
    xs = np.linspace(ax0, ax1, nxs + 1)
    T = [[mb.v(x, ah0, az0), mb.v(x, ah1, az1)] for x in xs]
    Bt = [[mb.v(x, ah0 - th, az0), mb.v(x, ah1 - th, az1)] for x in xs]
    for i in range(nxs):
        mb.fo([T[i][0], T[i + 1][0], T[i + 1][1], T[i][1]], "awning", (0, 1, 0.4))
        mb.fo([Bt[i][0], Bt[i + 1][0], Bt[i + 1][1], Bt[i][1]], "awning", (0, -1, -0.4))
        quad(mb, [(xs[i], ah1, az1), (xs[i + 1], ah1, az1), (xs[i + 1], ah1 - th - 0.010, az1 + 0.0005),
                  (xs[i], ah1 - th - 0.010, az1 + 0.0005)], "awning", (0, 0, 1))
    for xe, o in ((ax0, -1), (ax1, 1)):
        quad(mb, [(xe, ah0, az0), (xe, ah1, az1), (xe, ah1 - th, az1), (xe, ah0 - th, az0)], "awning", (o, 0, 0))
    mb.nr = True
    for px in (ax0 + 0.006, ax1 - 0.006):
        tube(mb, [(px, 0.0, az1 - 0.002), (px, ah1 - th, az1 - 0.002)], 0.0035, "pole", seg=6)
    for k in range(5):                                                  # roof beam ends (vigas)
        bx = x0 + 0.030 + k * (x1 - x0 - 0.060) / 4
        if not (AWNING[0] - 0.01 < bx < AWNING[1] + 0.01):
            tube(mb, [(bx, h - 0.016, z1 - 0.004), (bx, h - 0.016, z1 + 0.012)], 0.005, "beam", seg=6)
    mb.nr = False
    zf = z1 + 0.0009
    deco("house", (x0 + 0.002, h - 0.004, zf), (x1 - 0.002, h - 0.004, zf))                     # parapet line
    for k, yy in enumerate((0.045, 0.090)):                                                     # stone courses
        for xa, xb in ((x0 + 0.004, DOOR[0] - 0.004), (DOOR[1] + 0.004, x1 - 0.004)):
            if yy < WINDOWS[0][2] or True:
                deco("house", (xa, yy, zf), (xb, yy, zf))
    for wx0, wx1, wh0, wh1 in WINDOWS:                                                          # shutter split
        deco("house", ((wx0 + wx1) / 2, wh0 + 0.003, zf + 0.0003), ((wx0 + wx1) / 2, wh1 - 0.003, zf + 0.0003))
    deco("house", (dx1 - 0.012, 0.055, zf + 0.0002), (dx1 - 0.006, 0.055, zf + 0.0002))       # latch
    return make_obj("house", mb, root, origin=((x0 + x1) / 2, 0.0, (z0 + YARD[3]) / 2), smooth_angle=30)


def tpl_house():
    """template (not exported): the sandy path from the gate down the front of the house drawing = the path swatch"""
    mb = MB()
    k = 0.35
    zc = YARD[3] + 0.02
    b_gate = 0.0 + k * (-YARD[3])
    gx0, gx1 = GATE
    left = [(gx0 + 0.004, b_gate), (gx0 - 0.010, b_gate - 0.030), (gx0 - 0.040, b_gate - 0.060),
            (gx0 - 0.070, b_gate - 0.090)]
    right = [(gx1 - 0.004, b_gate), (gx1 + 0.020, b_gate - 0.030), (gx1 + 0.060, b_gate - 0.060),
             (gx1 + 0.090, b_gate - 0.090)]
    poly = left + right[::-1]
    front_poly(mb, [(a, b + k * zc) for a, b in poly], zc, "path")
    yx0, yx1, yz0, yz1 = YARD[0], YARD[1], YARD[2], YARD[3]
    ngon_top(mb, [(yx0, yz1), (yx1, yz1), (yx1, yz0), (yx0, yz0)], 0.0003, "path")       # the sandy yard
    for (a, b) in ((gx0 - 0.055, b_gate - 0.080), (gx1 + 0.070, b_gate - 0.080)):            # two pebbles (drawn)
        deco_poly("house", [(a + 0.008 * math.cos(t), b + k * zc + 0.005 * math.sin(t), zc + 0.0004)
                            for t in np.linspace(0, TAU, 8, endpoint=False)])
    return make_obj("tpl_house", mb, None, smooth_angle=30)


def build_ruin(root):
    """`ruin` (hidden S01-S02, shown S03 -> S12): a low heap of the house's stones, two broken beams, a stump of the
    yard wall and the torn awning, nothing taller than 0.08; all named texels (house regions)"""
    mb = MB()
    mb.nr = True
    rng = random.Random(11)
    x0, x1, z0, z1, _ = BLOCK
    stones = []
    for i in range(22):
        x = x0 + 0.03 + (x1 - x0 - 0.06) * rng.random()
        z = z0 + 0.02 + (z1 - z0 + 0.06) * rng.random()
        if x > 0.18 and z < -1.0:                       # keep the whirlwind's corner clear
            x -= 0.08
        r = 0.016 + 0.012 * rng.random()
        hc = 0.010 + 0.035 * rng.random() * (1.0 - abs((x - 0.05) / 0.25))
        stones.append((x, z, r, hc))
        lumpy(mb, (x, hc, z), r, "stone", seg=7, rings=4, sh=0.75, sx=1.2, sz=1.0, amp=0.16, seed=i * 1.7,
              flat_bottom=0.0)
    lumpy(mb, (0.05, 0.0, -0.97), 0.11, "stone", seg=12, rings=6, sh=0.40, sx=1.5, sz=0.75, amp=0.10, seed=4.0,
          flat_bottom=0.0)
    for p0, p1 in (((-0.10, 0.004, -0.93), (0.07, 0.062, -1.00)), ((0.02, 0.050, -1.02), (0.20, 0.006, -0.95))):
        tube(mb, [p0, p1], 0.008, "beam", seg=4)
    yx0, yx1, yz0, yz1, yh, yt = YARD
    box(mb, yx0, yx0 + 0.07, 0.0, 0.032, yz1 - yt, yz1, "stone", skip=("bottom",))
    box(mb, yx1 - 0.05, yx1, 0.0, 0.026, yz1 - yt, yz1, "stone", skip=("bottom",))
    blade(mb, [(-0.02, 0.012, -0.86), (0.03, 0.020, -0.855), (0.08, 0.010, -0.85)], [0.04, 0.05, 0.03], "awning",
          nrm=(0, 1, 0))
    mb.nr = False
    ob = make_obj("ruin", mb, root, origin=(0.05, 0.0, -0.95), smooth_angle=50)
    return ob


# ============================================================================================ the ash heap
def broken_pot(mb, c, r, h, tilt, seed):
    """small clay pot with a jagged broken rim (outer + inner wall); tilt > 0 lays it on its side (along +x)"""
    i0 = len(mb.V)
    seg = 10
    prof = [(r * 0.55, 0.0), (r * 0.95, h * 0.25), (r, h * 0.55), (r * 0.85, h * 0.85), (r * 0.80, h)]
    rings = []
    for j, (rr, hh) in enumerate(prof):
        ring = []
        for k in range(seg):
            a = TAU * k / seg
            hj = hh
            if j == len(prof) - 1:
                hj = h * (0.62 + 0.38 * nz(seed, k)) if k % 2 == 0 else h * (0.50 + 0.30 * nz(seed + 3, k))
            ring.append((rr * math.cos(a), hj, rr * math.sin(a)))
        rings.append(ring)
    outer = [[mb.v(*p) for p in ring] for ring in rings]
    inner = [[mb.v(p[0] * 0.82, max(p[1], 0.003), p[2] * 0.82) for p in ring] for ring in rings]
    for j in range(len(prof) - 1):
        for k in range(seg):
            k1 = (k + 1) % seg
            a = TAU * (k + 0.5) / seg
            mb.fo([outer[j][k], outer[j][k1], outer[j + 1][k1], outer[j + 1][k]], "pot", (math.cos(a), 0, math.sin(a)),
                  True)
            mb.fo([inner[j][k], inner[j][k1], inner[j + 1][k1], inner[j + 1][k]], "pot", (-math.cos(a), 0, -math.sin(a)),
                  True)
    top = len(prof) - 1
    for k in range(seg):
        k1 = (k + 1) % seg
        mb.fo([outer[top][k], outer[top][k1], inner[top][k1], inner[top][k]], "pot", (0, 1, 0))
    cb = mb.v(0.0, 0.0, 0.0)
    for k in range(seg):
        mb.fo([cb, outer[0][k], outer[0][(k + 1) % seg]], "pot", (0, -1, 0))
    ct, st = math.cos(tilt), math.sin(tilt)

    def f(p):
        x, hh, z = p
        x2, h2 = x * ct + hh * st, -x * st + hh * ct
        if tilt:
            h2 += r * 0.95
        return (c[0] + x2, c[1] + h2, c[2] + z)
    mb.transform(f, i0, p_too=True)


def ash_h(r):
    t = min(1.0, r / ASH_R)
    return ASH_TOP * (1.0 - t * t) ** 1.4 if t < 1 else 0.0


def build_ash(root):
    """`ash`: a broad low grey mound (top y 0.020 where Job sits, flat within 0.025 of the centre) with three broken
    pots at its back and left (clear of Job's knees and of every walk)"""
    mb = MB()
    cx, cz = ASH
    nr_, seg = 9, 22
    rings = [mb.v(cx, ASH_TOP, cz)]
    for i in range(1, nr_ + 1):
        rr = ASH_R * 1.06 * i / nr_
        ring = []
        for k in range(seg):
            a = TAU * k / seg
            wob = 1.0 + 0.08 * math.sin(3 * a + 0.4) + 0.05 * math.sin(5 * a + 1.3)
            r2 = rr * wob
            hh = ash_h(rr) + (0.0012 * math.sin(7 * a) * (rr / ASH_R) if 0.3 < rr / ASH_R < 0.95 else 0.0)
            ring.append(mb.v(cx + r2 * math.cos(a), max(0.0013, hh + 0.0013), cz + r2 * math.sin(a) * 0.92))
        rings.append(ring)
    for k in range(seg):
        mb.fo([rings[0], rings[1][k], rings[1][(k + 1) % seg]], "ash", UP, True)
    for i in range(1, nr_):
        for k in range(seg):
            k1 = (k + 1) % seg
            mb.fo([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]], "ash", UP, True)
    for k, ((px, pz), r, h, tilt) in enumerate(POTS):
        base = ash_h(math.hypot(px - cx, (pz - cz) / 0.92))
        broken_pot(mb, (px, base, pz), r, h, tilt, seed=3.0 + k)
    for a in (0.6, 2.2, 4.0):                                           # ash streaks (drawn)
        p0 = (cx + 0.030 * math.cos(a), ash_h(0.030) + 0.0008, cz + 0.028 * math.sin(a))
        p1 = (cx + 0.052 * math.cos(a + 0.3), ash_h(0.052) + 0.0008, cz + 0.048 * math.sin(a + 0.3))
        deco("ash", p0, p1)
    return make_obj("ash", mb, root, origin=(cx, 0.0, cz), smooth_angle=40)


# ============================================================================================ animals (herds)
def eyes(mb, x, h, z, r):
    """two little eye beads (named texel), one each side of the head; mb.bone must be the head bone"""
    old = mb.nr; mb.nr = True
    for lz in (-1, 1):
        sphere(mb, (x, h, z * lz), r, "eye", seg=6, rings=4)
    mb.nr = old


def sheep_mesh(pre, seed=0):
    """one sheep in local coords (facing +x, feet at h 0): bones pre (legs), preBody, preHead"""
    mb = MB()
    mb.bone = pre + "Body"
    lumpy(mb, (0.0, 0.053, 0.0), 0.030, "wool", seg=12, rings=7, sh=0.92, sx=1.45, sz=1.05, amp=0.10, seed=2.0)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        lumpy(mb, (0.024 * math.cos(a) * 1.2, 0.070 + 0.006 * math.sin(a), 0.016 * math.sin(2 * a)), 0.014, "wool",
              seg=7, rings=4, amp=0.10, seed=10 + k)
    sphere(mb, (-0.045, 0.058, 0.0), 0.009, "wool", seg=6, rings=4)
    mb.bone = pre + "Head"
    sphere(mb, (0.057, 0.064, 0.0), 0.023, "sheepFace", seg=10, rings=6, sx=1.20, sh=0.98, sz=0.76)
    for lz in (-1, 1):
        tube(mb, [(0.046, 0.076, 0.012 * lz), (0.040, 0.078, 0.030 * lz)], [0.0055, 0.0030], "sheepFace", seg=5)
    lumpy(mb, (0.043, 0.082, 0.0), 0.011, "wool", seg=7, rings=4, amp=0.12, seed=4.0)
    eyes(mb, 0.068, 0.070, 0.0150, 0.0045)
    for lz in (-1, 1):
        deco("sheep", (0.066, 0.071, 0.0160 * lz), (0.071, 0.070, 0.0160 * lz))                    # eye
    mb.bone = pre
    for lx in (0.022, -0.024):
        for lz in (-0.012, 0.012):
            tube(mb, [(lx, 0.034, lz), (lx, 0.0, lz)], [0.0062, 0.0052], "sheepFace", seg=5)
    mb.bone = None
    return mb


def sheep_bones(pre):
    return [(pre, (0, 0, 0), (0, 0.03, 0), None), (pre + "Body", (0, 0.053, 0), (0, 0.085, 0), pre),
            (pre + "Head", (0.036, 0.062, 0), (0.058, 0.090, 0), pre + "Body")]


def ox_mesh(pre, seed=0):
    """one ox (facing +x): broad brown body, a light muzzle, short horns (named texel: the muzzle colour)"""
    mb = MB()
    mb.bone = pre + "Body"
    sphere(mb, (0.0, 0.072, 0.0), 0.036, "ox", seg=14, rings=8, sx=1.70, sh=0.92, sz=0.82)
    lumpy(mb, (0.030, 0.090, 0.0), 0.022, "ox", seg=8, rings=5, sh=0.8, sx=1.2, sz=1.05, amp=0.05, seed=1.0)
    tube(mb, [(-0.058, 0.090, 0.0), (-0.067, 0.070, 0.0), (-0.069, 0.046, 0.0)], [0.004, 0.0035, 0.003], "ox", seg=4)
    sphere(mb, (-0.069, 0.040, 0.0), 0.0075, "ox", seg=6, rings=4, sh=1.4)
    mb.bone = pre + "Head"
    sphere(mb, (0.078, 0.084, 0.0), 0.027, "ox", seg=12, rings=7, sx=1.10, sh=1.0, sz=0.86)
    eyes(mb, 0.086, 0.092, 0.0205, 0.0045)
    sphere(mb, (0.107, 0.067, 0.0), 0.0265, "oxMuzzle", seg=10, rings=6, sx=0.92, sh=0.96, sz=1.0)
    for lz in (-1, 1):
        sphere(mb, (0.068, 0.095, 0.028 * lz), 0.009, "ox", seg=6, rings=4, sx=0.6, sh=0.55, sz=1.4)
        deco("ox", (0.083, 0.090, 0.0205 * lz), (0.089, 0.089, 0.0205 * lz))                      # eye
        deco("ox", (0.113, 0.070, 0.0080 * lz), (0.115, 0.066, 0.0080 * lz))                      # nostril
    for lz in (-1, 1):                                                  # stubby horns (printed: muzzle colour)
        tube(mb, [(0.072, 0.104, 0.012 * lz), (0.070, 0.118, 0.022 * lz), (0.078, 0.130, 0.028 * lz)],
             [0.0065, 0.0050, 0.0022], "oxMuzzle", seg=6)
    mb.bone = pre
    for lx in (0.038, -0.040):
        for lz in (-0.016, 0.016):
            tube(mb, [(lx, 0.050, lz), (lx, 0.0, lz)], [0.0105, 0.0092], "ox", seg=6)
            deco("ox", (lx - 0.009, 0.010, lz + 0.010), (lx + 0.009, 0.010, lz + 0.010))      # hoof line
    mb.bone = None
    return mb


def ox_bones(pre):
    return [(pre, (0, 0, 0), (0, 0.03, 0), None), (pre + "Body", (0, 0.072, 0), (0, 0.10, 0), pre),
            (pre + "Head", (0.052, 0.086, 0), (0.085, 0.112, 0), pre + "Body")]


def camel_mesh(pre, seed=0):
    """one camel (facing +x): sandy body and hump, a pink saddle rug hanging on both flanks, long neck"""
    mb = MB()
    mb.bone = pre + "Body"
    bc = (0.0, 0.120, 0.0)
    sphere(mb, bc, 0.034, "camel", seg=14, rings=8, sx=1.65, sh=0.85, sz=0.80)
    lumpy(mb, (-0.004, 0.146, 0.0), 0.026, "camel", seg=10, rings=6, sh=0.95, sx=1.15, sz=0.88, amp=0.04, seed=2.0)
    tube(mb, [(-0.054, 0.128, 0.0), (-0.060, 0.105, 0.0)], [0.003, 0.002], "camel", seg=4)
    # the rug: a cloth over the body around the hump, hanging on both flanks (fringe drawn)
    nx_, na = 8, 14
    th0 = math.radians(112)
    pts = []
    for i in range(nx_ + 1):
        x = -0.022 + 0.042 * i / nx_
        row = []
        for j in range(na + 1):
            fx = math.sqrt(max(0.0, 1 - (x / (0.034 * 1.65)) ** 2))
            th = th0 * (2 * j / na - 1)
            y = bc[1] + 0.034 * 0.85 * math.cos(th) * fx + 0.0028
            z = 0.034 * 0.80 * math.sin(th) * fx * 1.07
            row.append(mb.v(x, y, z))
        pts.append(row)
    for i in range(nx_):
        for j in range(na):
            mb.fo([pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]], "rug", (0, 1, 0), True)
    mb.bone = pre + "Head"
    tube(mb, [(0.046, 0.128, 0.0), (0.070, 0.150, 0.0), (0.081, 0.184, 0.0), (0.090, 0.207, 0.0)],
         [0.0185, 0.0155, 0.0140, 0.0125], "camel", seg=8)
    sphere(mb, (0.104, 0.211, 0.0), 0.0165, "camel", seg=10, rings=6, sx=1.55, sh=0.85, sz=0.80)
    eyes(mb, 0.100, 0.218, 0.0110, 0.0038)
    for lz in (-1, 1):
        sphere(mb, (0.089, 0.225, 0.008 * lz), 0.0055, "camel", seg=5, rings=3, sh=1.5)
        deco("camel", (0.102, 0.219, 0.0128 * lz), (0.108, 0.218, 0.0128 * lz))                  # eye
        deco("camel", (0.120, 0.204, 0.0090 * lz), (0.127, 0.205, 0.0090 * lz))                  # smile
    mb.bone = pre
    for lx in (0.036, -0.038):
        for lz in (-0.014, 0.014):
            tube(mb, [(lx, 0.100, lz), (lx + 0.003, 0.050, lz), (lx, 0.0, lz)], [0.0095, 0.0078, 0.0085], "camel",
                 seg=6)
    mb.bone = None
    return mb


def camel_bones(pre):
    return [(pre, (0, 0, 0), (0, 0.03, 0), None), (pre + "Body", (0, 0.120, 0), (0, 0.150, 0), pre),
            (pre + "Head", (0.048, 0.130, 0), (0.088, 0.205, 0), pre + "Body")]


def donkey_mesh(pre, seed=0):
    """one donkey (facing +x): grey body, long ears, a light muzzle"""
    mb = MB()
    mb.bone = pre + "Body"
    sphere(mb, (0.0, 0.085, 0.0), 0.031, "donkey", seg=14, rings=8, sx=1.75, sh=1.0, sz=0.85)
    tube(mb, [(-0.052, 0.098, 0.0), (-0.060, 0.075, 0.0), (-0.062, 0.052, 0.0)], [0.0035, 0.0030, 0.0025], "donkey",
         seg=4)
    lumpy(mb, (-0.062, 0.046, 0.0), 0.007, "donkey", seg=6, rings=4, sh=1.4, amp=0.15, seed=2.0)
    mb.bone = pre + "Head"
    tube(mb, [(0.040, 0.096, 0.0), (0.056, 0.125, 0.0), (0.066, 0.140, 0.0)], [0.017, 0.015, 0.014], "donkey", seg=8)
    tube(mb, [(0.064, 0.146, 0.0), (0.088, 0.132, 0.0), (0.100, 0.122, 0.0)], [0.016, 0.015, 0.013], "donkey", seg=8)
    sphere(mb, (0.119, 0.112, 0.0), 0.0260, "muzzle", seg=10, rings=6, sx=1.08, sh=0.96, sz=0.88)
    eyes(mb, 0.080, 0.142, 0.0140, 0.0042)
    for lz in (-1, 1):
        tube(mb, [(0.066, 0.156, 0.008 * lz), (0.062, 0.176, 0.013 * lz), (0.056, 0.195, 0.016 * lz)],
             [0.0065, 0.0058, 0.0012], "donkey", seg=6)
        deco("donkey", (0.080, 0.143, 0.0150 * lz), (0.086, 0.141, 0.0150 * lz))                 # eye
    for k in range(4):                                                                          # mane strokes
        t = k / 3.0
        p = (0.038 + 0.022 * t, 0.112 + 0.036 * t, 0.0)
        deco("donkey", (p[0] - 0.006, p[1] + 0.004, 0.0068), (p[0] + 0.002, p[1] - 0.006, 0.0068))
    mb.bone = pre
    for lx in (0.032, -0.034):
        for lz in (-0.013, 0.013):
            tube(mb, [(lx, 0.064, lz), (lx, 0.0, lz)], [0.0090, 0.0074], "donkey", seg=6)
            deco("donkey", (lx - 0.008, 0.010, lz + 0.009), (lx + 0.008, 0.010, lz + 0.009))  # hoof line
    mb.bone = None
    return mb


def donkey_bones(pre):
    return [(pre, (0, 0, 0), (0, 0.03, 0), None), (pre + "Body", (0, 0.085, 0), (0, 0.115, 0), pre),
            (pre + "Head", (0.040, 0.098, 0), (0.068, 0.140, 0), pre + "Body")]


KINDS = {"sheep": (sheep_mesh, sheep_bones, "sheep"), "ox": (ox_mesh, ox_bones, "ox"),
         "camel": (camel_mesh, camel_bones, "camel"), "donkey": (donkey_mesh, donkey_bones, "donkey")}
DRAW_OF_KIND = {"sheep": "sheep", "ox": "ox", "camel": "camel", "donkey": "donkey"}
BONE_INFO = {}


def build_herd(root, node):
    """armature `node` (at the herd's centre) with a root bone per animal (<node><i>, at its feet) and Body / Head
    children; the skinned `<node>Mesh` = all its animals, each drawn as the ONE animal of its kind's drawing (side
    view, far side mirrors, C5)"""
    kind, lst = HERDS[node]
    mfn, bfn, draw = KINDS[kind]
    cx, cz = HERD_CENTRE[node]
    bones = []
    allm = MB()
    for i, ((x, z), f) in enumerate(lst, start=1):
        yaw = math.atan2(f[0], f[1]) - math.pi / 2                    # local +x -> facing f
        c, s = math.cos(yaw), math.sin(yaw)

        def W(p, x=x, z=z, c=c, s=s):
            return (x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c)
        pre = "%s%d" % (node, i)
        for bn, hd, tl, par in bfn(pre):
            bones.append((bn, W(hd), W(tl), par))
            BONE_INFO[bn] = (node, kind, i, bn[len(pre):], f)
        m = mfn(pre, seed=i)
        base = len(allm.V)
        for j, (px, ph, pz) in enumerate(m.V):
            allm.V.append(W((px, ph, pz)))
            allm.P.append((px, ph, pz))                               # drawing model: the one animal at the origin
            allm.W[len(allm.V) - 1] = m.W[j]
        for fidx, r, sm, nr_ in zip(m.F, m.R, m.S, m.N):
            allm.F.append([j + base for j in fidx]); allm.R.append(r); allm.S.append(sm); allm.N.append(nr_)
    dedupe_decor(draw)
    rig = make_rig(node, root, (cx, 0.0, cz), bones)
    ob = make_obj(node + "Mesh", allm, rig, origin=(cx, 0.0, cz), smooth_angle=60)
    skin(ob, rig)
    return rig, ob


HERD_SEC = 6.0


def anim_herd(rig, node):
    n = int(HERD_SEC * FPS)
    kind = HERDS[node][0]
    dip = {"sheep": 18, "ox": 10, "camel": 9, "donkey": 13}[kind]
    salt = sum(ord(c) for c in node) * 0.37

    def fn(b, u):
        info = BONE_INFO.get(b)
        if info is None:
            return None
        _, _, i, part, f = info
        L = math.hypot(*f)
        lat = (f[1] / L, 0.0, -f[0] / L)
        ph = (0.23 * i + salt) % 1.0
        s = math.sin
        if part == "Head":
            c1 = (ph + 0.15) % 1.0
            ang = math.radians(-dip * bump(u, c1, 0.17) + 3 * s(TAU * 2 * u + i) +
                               (2.5 * s(TAU * 6 * u) * bump(u, c1, 0.17) if kind in ("camel", "ox") else 0.0))
            return (lat, ang, (1, 1, 1))
        if part == "Body":
            br = 0.020 * s(TAU * 3 * u + ph * TAU)
            return ((0, 1, 0), 0.0, (1 + 0.5 * br, 1 + br, 1 + 0.5 * br))
        return None
    return key_pose(rig, n, fn, node + "_idle")


def tpl_sheep():
    """template (not exported): the meadow the sheep stands on in its drawing = the pasture swatch"""
    mb = MB()
    pts = [(-0.070, -0.052), (0.095, -0.052), (0.100, -0.010), (0.096, 0.026), (0.060, 0.034), (-0.030, 0.036),
           (-0.066, 0.028), (-0.074, -0.010)]
    front_poly(mb, pts, -0.06, "pasture")
    for x0 in (-0.058, 0.080):                                         # two grass tufts at the ends (drawn)
        deco("sheep", (x0, -0.046, -0.059), (x0 + 0.004, -0.034, -0.059))
        deco("sheep", (x0 + 0.006, -0.046, -0.059), (x0 + 0.007, -0.032, -0.059))
    return make_obj("tpl_sheep", mb, None, smooth_angle=30)


def tpl_ox():
    """template (not exported): the golden field the ox stands in = the field swatch"""
    mb = MB()
    pts = [(-0.080, -0.060), (0.125, -0.060), (0.130, -0.010), (0.126, 0.030), (0.080, 0.040), (-0.040, 0.042),
           (-0.078, 0.034), (-0.084, -0.010)]
    front_poly(mb, pts, -0.07, "field")
    for x0 in (-0.072, 0.112):                                          # two wheat ears at the ends (drawn)
        deco("ox", (x0, -0.054, -0.069), (x0 + 0.002, -0.030, -0.069))
        deco("ox", (x0 + 0.002, -0.034, -0.069), (x0 + 0.007, -0.040, -0.069))
    return make_obj("tpl_ox", mb, None, smooth_angle=30)


def tpl_sea():
    """template (not exported): a band of sea with three wave crests = the sea swatch"""
    mb = MB()
    top = [(x, 0.088 + 0.006 * math.sin(x * 40.0)) for x in np.linspace(0.14, -0.14, 15)]
    pts = [(-0.14, 0.0), (0.14, 0.0)] + top
    front_poly(mb, pts, 0.0, "sea")
    for x0 in (-0.10, -0.01, 0.08):
        deco_poly("sea", [(x0 + 0.010 * t, 0.080 + 0.004 * math.sin(math.pi * t), 0.0004) for t in
                          np.linspace(0, 2.0, 7)], closed=False)
    return make_obj("tpl_sea", mb, None, smooth_angle=30)


# ============================================================================================ trees
def oak_mesh(mb):
    """one oak at the origin: a fat trunk (printed), two branches (named texel: trunk) and a round crown of five blobs"""
    tube(mb, [(0.0, 0.0, 0.0), (0.004, 0.070, 0.0), (-0.002, 0.135, 0.0)], [0.028, 0.024, 0.019], "trunk", seg=8)
    mb.nr = True
    tube(mb, [(0.0, 0.110, 0.0), (0.040, 0.150, 0.010)], [0.008, 0.005], "branch", seg=5)
    tube(mb, [(0.0, 0.120, 0.0), (-0.038, 0.160, -0.006)], [0.008, 0.005], "branch", seg=5)
    mb.nr = False
    for j, (dx, dh, dz, r) in enumerate(((0.0, 0.215, 0.0, 0.062), (0.050, 0.188, 0.012, 0.045),
                                         (-0.050, 0.190, -0.008, 0.046), (0.016, 0.255, -0.006, 0.042),
                                         (-0.022, 0.178, 0.030, 0.040))):
        lumpy(mb, (dx, dh, dz), r, "crown", seg=10, rings=6, sh=0.85, amp=0.14, seed=3 + j)


def build_trees(root):
    """`trees`: two oaks at the sides, the same oak twice (both map onto the one tree drawing)"""
    mb = MB()
    for k, (x, z) in enumerate(TREES):
        i0 = len(mb.V)
        oak_mesh(mb)
        ang = 0.6 if k else -0.4
        c, s = math.cos(ang), math.sin(ang)
        mb.transform(lambda p, x=x, z=z, c=c, s=s: (x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c), i0)
    dedupe_decor("tree")
    return make_obj("trees", mb, root, origin=(0.0, 0.0, TREES[0][1]), smooth_angle=60)


# ============================================================================================ God's creatures
def place(mb, i0, at, f, s=1.0):
    yaw = math.atan2(f[0], f[1]) - math.pi / 2
    c, sn = math.cos(yaw), math.sin(yaw)
    mb.transform(lambda p: (at[0] + s * (p[0] * c + p[2] * sn), s * p[1], at[1] + s * (-p[0] * sn + p[2] * c)), i0)


def lion_mesh(mb):
    """a lion lying like a sphinx, facing +x: round body, big round head, light muzzle, dark nose / eyes / tail tuft"""
    sphere(mb, (0.0, 0.032, 0.0), 0.032, "lion", seg=12, rings=7, sx=1.75, sh=0.95, sz=0.95)
    sphere(mb, (0.060, 0.066, 0.0), 0.030, "lion", seg=12, rings=7)
    sphere(mb, (0.084, 0.056, 0.0), 0.014, "lionMuzzle", seg=8, rings=5, sx=0.9, sh=0.8, sz=1.3)
    sphere(mb, (0.097, 0.063, 0.0), 0.0055, "lionDark", seg=6, rings=4, sz=1.3)
    for lz in (-1, 1):
        sphere(mb, (0.083, 0.075, 0.012 * lz), 0.0045, "lionDark", seg=6, rings=4)
        sphere(mb, (0.052, 0.093, 0.020 * lz), 0.0095, "lion", seg=6, rings=4, sx=0.6)
        sphere(mb, (0.060, 0.009, 0.016 * lz), 0.011, "lion", seg=8, rings=5, sx=2.0, sh=0.8)
    tube(mb, [(-0.052, 0.020, 0.010), (-0.074, 0.010, 0.030), (-0.086, 0.018, 0.050)], 0.0042, "lion", seg=5)
    sphere(mb, (-0.088, 0.022, 0.054), 0.0075, "lionDark", seg=6, rings=4)


def build_lions(root):
    mb = MB()
    mb.nr = True
    for (at, f, s) in LIONS:
        i0 = len(mb.V)
        lion_mesh(mb)
        place(mb, i0, at, f, s)
    mb.nr = False
    return make_obj("lions", mb, root, origin=(LIONS[0][0][0], 0.0, LIONS[0][0][1]), smooth_angle=60)


def build_horse(root):
    """`horse`: a chestnut horse rearing up (facing toward the page centre), dark mane and tail, a white blaze"""
    mb = MB()
    mb.nr = True
    for lz in (-1, 1):
        tube(mb, [(-0.030, 0.0, 0.013 * lz), (-0.030, 0.040, 0.013 * lz), (-0.020, 0.075, 0.013 * lz)],
             [0.0085, 0.010, 0.013], "coat", seg=6)
        sphere(mb, (-0.030, 0.004, 0.013 * lz), 0.008, "dark", seg=6, rings=3, sh=0.6)
        tube(mb, [(0.040, 0.118, 0.012 * lz), (0.068, 0.112, 0.012 * lz), (0.075, 0.086, 0.012 * lz)],
             [0.0090, 0.0080, 0.0072], "coat", seg=6)
        sphere(mb, (0.076, 0.082, 0.012 * lz), 0.0075, "dark", seg=6, rings=3, sh=0.8)
    ellipsoid(mb, (0.004, 0.100, 0.0), (math.cos(math.radians(42)), math.sin(math.radians(42)), 0), 0.056, 0.031,
              "coat", seg=12, rings=7)
    tube(mb, [(0.032, 0.135, 0.0), (0.048, 0.168, 0.0), (0.056, 0.194, 0.0)], [0.018, 0.015, 0.014], "coat", seg=8)
    ellipsoid(mb, (0.072, 0.200, 0.0), (math.cos(math.radians(-32)), math.sin(math.radians(-32)), 0), 0.027, 0.0145,
              "coat", seg=10, rings=6)
    sphere(mb, (0.089, 0.190, 0.0), 0.0105, "blaze", seg=8, rings=5, sx=1.1, sz=1.15)
    tube(mb, [(0.024, 0.148, 0.0), (0.036, 0.180, 0.0), (0.050, 0.212, 0.0)], [0.009, 0.0085, 0.006], "dark", seg=6)
    for lz in (-1, 1):
        tube(mb, [(0.058, 0.212, 0.007 * lz), (0.056, 0.228, 0.009 * lz)], [0.0045, 0.001], "coat", seg=5)
        sphere(mb, (0.073, 0.207, 0.0125 * lz), 0.0038, "dark", seg=6, rings=4)
    tube(mb, [(-0.036, 0.078, 0.0), (-0.056, 0.062, 0.0), (-0.064, 0.034, 0.0)], [0.006, 0.0095, 0.004], "dark", seg=6)
    mb.nr = False
    place(mb, 0, HORSE[0], HORSE[1])
    return make_obj("horse", mb, root, origin=(HORSE[0][0], 0.0, HORSE[0][1]), smooth_angle=60)


def build_eagle(root):
    """`eagle`: on a tall grey rock (top 0.165), wings open (brown), white head and tail, golden beak and feet;
    faces the viewer. Total height <= 0.30"""
    mb = MB()
    mb.nr = True
    lumpy(mb, (0.0, 0.070, 0.0), 0.052, "rock", seg=10, rings=7, sh=1.75, sx=1.1, sz=0.9, amp=0.10, seed=6.0,
          flat_bottom=0.0)
    top = 0.165
    mb.V = [(vx, min(vh, top), vz) for vx, vh, vz in mb.V]
    mb.P = list(mb.V)
    ellipsoid(mb, (0.0, 0.200, 0.0), (0, 1, 0.12), 0.032, 0.020, "feather", seg=10, rings=6)
    sphere(mb, (0.0, 0.240, 0.006), 0.0155, "white", seg=10, rings=6)
    ellipsoid(mb, (0.0, 0.236, 0.022), (0, -0.4, 1.0), 0.008, 0.0045, "beak", seg=6, rings=4)
    for lx in (-1, 1):
        sphere(mb, (0.0065 * lx, 0.245, 0.018), 0.0035, "dark", seg=6, rings=4)
        wing = [(0.012, 0.185), (0.040, 0.200), (0.070, 0.225), (0.094, 0.262), (0.082, 0.262), (0.072, 0.250),
                (0.064, 0.256), (0.052, 0.240), (0.040, 0.234), (0.014, 0.218)]
        puff(mb, [(lx * a, b) for a, b in wing], -0.004, 0.004, "feather", rad=0.006, edge=0.4, step=0.007)
        sphere(mb, (0.009 * lx, top + 0.004, 0.006), 0.0055, "beak", seg=6, rings=3, sh=0.6, sz=1.6)
    puff(mb, [(-0.016, 0.172), (0.016, 0.172), (0.020, 0.150), (-0.020, 0.150)], -0.016, 0.004, "white", rad=0.005,
         edge=0.4, step=0.006)
    mb.nr = False
    mb.transform(lambda p: (EAGLE[0] + p[0], p[1], EAGLE[1] + p[2]))
    return make_obj("eagle", mb, root, origin=(EAGLE[0], 0.0, EAGLE[1]), smooth_angle=60)


def build_ostrich(root):
    """`ostrich`: running (one leg forward, one back), a round dark-plumed body with white wing and tail puffs, a long
    pink neck and legs, big eyes"""
    mb = MB()
    mb.nr = True
    sphere(mb, (0.0, 0.130, 0.0), 0.040, "plume", seg=12, rings=7, sx=1.35, sh=0.85, sz=0.95)
    lumpy(mb, (-0.056, 0.146, 0.0), 0.020, "white", seg=8, rings=5, sh=0.9, sx=1.2, amp=0.15, seed=1.0)
    for lz in (-1, 1):
        lumpy(mb, (0.004, 0.140, 0.036 * lz), 0.022, "white", seg=8, rings=5, sh=0.7, sx=1.5, sz=0.5, amp=0.12,
              seed=2.0 + lz)
    tube(mb, [(0.040, 0.150, 0.0), (0.058, 0.185, 0.0), (0.055, 0.215, 0.0), (0.062, 0.240, 0.0)],
         [0.0100, 0.0080, 0.0070, 0.0070], "pink", seg=6)
    sphere(mb, (0.068, 0.248, 0.0), 0.013, "pink", seg=8, rings=5, sx=1.2)
    sphere(mb, (0.084, 0.245, 0.0), 0.007, "beak", seg=6, rings=4, sx=1.8, sh=0.6)
    for lz in (-1, 1):
        sphere(mb, (0.072, 0.254, 0.0095 * lz), 0.0045, "dark", seg=6, rings=4)
    tube(mb, [(0.010, 0.100, 0.012), (0.032, 0.058, 0.012), (0.052, 0.014, 0.012)], [0.0080, 0.0060, 0.0050], "pink",
         seg=6)
    sphere(mb, (0.058, 0.008, 0.012), 0.008, "pink", seg=6, rings=3, sx=1.6, sh=0.7)
    tube(mb, [(-0.006, 0.100, -0.012), (-0.026, 0.056, -0.012), (-0.010, 0.006, -0.012)], [0.0080, 0.0060, 0.0050],
         "pink", seg=6)
    sphere(mb, (-0.004, 0.005, -0.012), 0.008, "pink", seg=6, rings=3, sx=1.6, sh=0.6)
    mb.nr = False
    place(mb, 0, OSTRICH[0], OSTRICH[1])
    return make_obj("ostrich", mb, root, origin=(OSTRICH[0][0], 0.0, OSTRICH[0][1]), smooth_angle=60)


def build_hippo(root):
    """`hippo`: a big grey hippo half in the pond, mouth wide open in a yawn (pink inside, no teeth), little ears"""
    mb = MB()
    mb.nr = True
    sphere(mb, (0.0, 0.008, 0.0), 0.045, "hide", seg=14, rings=8, sx=1.6, sh=0.85, sz=1.05)
    sphere(mb, (0.072, 0.032, 0.0), 0.030, "hide", seg=12, rings=7, sx=1.2, sh=0.85, sz=1.0)
    ellipsoid(mb, (0.100, 0.062, 0.0), (math.cos(math.radians(40)), math.sin(math.radians(40)), 0), 0.026, 0.021,
              "hide", seg=12, rings=6, sv=1.05)
    sphere(mb, (0.104, 0.044, 0.0), 0.019, "mouth", seg=10, rings=6, sx=1.1, sh=0.55, sz=1.0)
    ellipsoid(mb, (0.104, 0.026, 0.0), (1, -0.1, 0), 0.024, 0.016, "hide", seg=10, rings=6, sv=1.2)
    for lz in (-1, 1):
        sphere(mb, (0.064, 0.060, 0.016 * lz), 0.0085, "hide", seg=8, rings=5)
        sphere(mb, (0.069, 0.064, 0.017 * lz), 0.0042, "dark", seg=6, rings=4)
        sphere(mb, (0.052, 0.064, 0.022 * lz), 0.0060, "hide", seg=6, rings=4, sx=0.6)
        sphere(mb, (0.114, 0.080, 0.007 * lz), 0.0045, "hide", seg=6, rings=4)
    mb.nr = False
    place(mb, 0, HIPPO[0], HIPPO[1])
    return make_obj("hippo", mb, root, origin=(HIPPO[0][0], 0.0, HIPPO[0][1]), smooth_angle=60)


# ============================================================================================ pond, sea, whirlwind
def pond_poly(n=28):
    cx, cz, rx, rz = POND
    return np.array([(cx + rx * (1 + 0.06 * math.sin(3 * a + 0.5)) * math.cos(a),
                      cz + rz * (1 + 0.06 * math.sin(3 * a + 0.5)) * math.sin(a)) for a in
                     np.linspace(0, TAU, n, endpoint=False)])


def build_pond(root):
    """`pond`: still water (the sea swatch, zone-mapped) with a ring of small stones and a few reeds"""
    mb = MB()
    cx, cz, rx, rz = POND
    poly = pond_poly()
    ctr = mb.v(cx, 0.0017, cz)
    ring = [mb.v(x, 0.0017, z) for x, z in poly]
    n = len(ring)
    for k in range(n):
        mb.fo([ctr, ring[k], ring[(k + 1) % n]], "water", UP)
    mb.nr = True
    for k in range(13):
        a = TAU * k / 13 + 0.2
        if 1.6 < a < 2.6:
            continue
        x = cx + rx * 1.06 * math.cos(a); z = cz + rz * 1.08 * math.sin(a)
        lumpy(mb, (x, 0.003, z), 0.0095, "stone", seg=6, rings=4, sh=0.7, amp=0.18, seed=k, flat_bottom=0.0)
    for k in range(5):
        x = cx - rx * 0.92 + 0.012 * k; z = cz - rz * 0.35 + 0.010 * (k % 2)
        blade(mb, [(x, 0.0, z), (x + 0.003, 0.040, z), (x + 0.008, 0.075 - 0.008 * k, z)], [0.006, 0.005, 0.0], "reed",
              nrm=(0, 0, 1))
    mb.nr = False
    return make_obj("pond", mb, root, origin=(cx, 0.0, cz), smooth_angle=40)


def sea_edge(x):
    return SEA_Z + 0.010 * math.sin(9.0 * x + 0.7) + 0.005 * math.sin(23.0 * x)


def build_sea(root):
    """`sea`: the far waves, a gently rolling surface over the sea zone (zone-mapped to the sea swatch)"""
    mb = MB()
    x0, x1 = PAGE_RECT[0], PAGE_RECT[1]
    xs = np.linspace(x0, x1, 63)
    nzs = 8
    ids = []
    for x in xs:
        ze = sea_edge(x) - 0.004
        row = []
        for j in range(nzs + 1):
            t = j / nzs
            z = PAGE_RECT[2] + (ze - PAGE_RECT[2]) * t
            hh = 0.0012 + 0.0022 * (0.5 + 0.5 * math.sin(34.0 * z + 3.0 * math.sin(6 * x))) * (1.0 - t ** 4)
            row.append(mb.v(x, hh, z))
        ids.append(row)
    for i in range(len(xs) - 1):
        for j in range(nzs):
            mb.fo([ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]], "wave", UP, True)
    return make_obj("sea", mb, root, origin=(0.0, 0.0, -1.41), smooth_angle=60)


WHIRL_BONES = [("whirlRoot", (WHIRL[0], 0.0, WHIRL[1]), (WHIRL[0], 0.30, WHIRL[1]), None),
               ("whirlTop", (WHIRL[0], 0.30, WHIRL[1]), (WHIRL[0], WHIRL_H, WHIRL[1]), "whirlRoot")]


def build_whirl(root):
    """armature `whirl` (bones whirlRoot, whirlTop) with the skinned `whirlMesh`: a tornado funnel (narrow at the
    ground, wide at the top) with three spiral ridges running up it, a flat cloud ring on top, a dust swirl at its
    foot and three thin wind streaks winding round it; hidden until S09. (2026-12-02: the first version was strings
    of round cloud puffs and read like a stack of balloons on the phone.)"""
    wx, wz = WHIRL
    rig = make_rig("whirl", root, (wx, 0.0, wz), WHIRL_BONES)
    mb = MB()

    def wts(h):
        t = min(1.0, max(0.0, (h - 0.15) / 0.45))
        return {"whirlRoot": 1.0 - t, "whirlTop": t}

    def weigh_from(i0):
        for j in range(i0, len(mb.V)):
            mb.W[j] = wts(mb.V[j][1])
    mb.nr = True
    top = WHIRL_H - 0.07
    n = 18
    prof = [(0.0, 0.012)]
    for i in range(n + 1):
        t = i / n
        prof.append((0.022 + 0.140 * t ** 1.35, 0.016 + (top - 0.016) * t))
    prof.append((0.0, top + 0.012))

    def ridges(th, i, k):
        t = min(1.0, max(0.0, (i - 1) / n))
        return 1.0 + 0.16 * math.sin(3 * th - TAU * 1.6 * t) * (0.3 + 0.7 * t)
    i0 = len(mb.V)
    lathe(mb, prof, "cloud", C=(wx, 0.0, wz), seg=36, rfun=ridges, sv=0.92)
    weigh_from(i0)
    i0 = len(mb.V)                                       # flat cloud ring crowning the funnel
    lathe(mb, [(0.0, top - 0.004), (0.120, top - 0.012), (0.205, top + 0.002), (0.215, top + 0.020),
               (0.170, top + 0.038), (0.0, top + 0.034)], "cloud2", C=(wx, 0.0, wz), seg=36, sv=0.92,
          rfun=lambda th, i, k: 1.0 + 0.06 * math.sin(5 * th + i))
    weigh_from(i0)
    for k in range(3):                                   # wind streaks winding up round the funnel
        pts, rad = [], []
        for i in range(48):
            t = i / 47
            h = 0.03 + (top - 0.08) * t
            R = 0.050 + 0.150 * t ** 1.3
            a = TAU * k / 3 + TAU * 1.8 * t
            pts.append((wx + R * math.cos(a), h, wz + R * math.sin(a) * 0.92))
            rad.append(0.0035 + 0.0040 * math.sin(math.pi * t))
        i0 = len(mb.V)
        tube(mb, pts, rad, "cloud2", seg=6)
        weigh_from(i0)
    pts = [(wx + 0.075 * math.cos(TAU * i / 40), 0.012 + 0.004 * math.sin(3 * TAU * i / 40),
            wz + 0.070 * math.sin(TAU * i / 40)) for i in range(40)]
    i0 = len(mb.V)                                       # dust swirl at the foot
    tube(mb, pts, 0.010, "cloud2", seg=6, closed=True)
    weigh_from(i0)
    mb.nr = False
    ob = make_obj("whirlMesh", mb, rig, origin=(wx, 0.0, wz), smooth_angle=70)
    skin(ob, rig)
    return rig, ob


def anim_whirl(rig):
    n = 8 * FPS

    def fn(b, u):
        if b == "whirlRoot":
            return ((0, 1, 0), 2 * TAU * u, (1.0, 1.0 + 0.03 * math.sin(2 * TAU * u), 1.0))
        if b == "whirlTop":
            a = TAU * u
            return ((math.cos(a), 0.0, math.sin(a)), math.radians(6.0), (1.0, 1.0, 1.0))
        return None
    return key_pose(rig, n, fn, "whirlSpin")


# ============================================================================================ creation pieces
def build_trees(root):
    """`trees` (hidden; day 3): the oak of the tree drawing four times (two big garden trees at the back), each crown
    hung with round fruit (no raster: the camel rug's red-pink)"""
    mb = MB()
    for k, (x, z) in enumerate(TREES):
        i0 = len(mb.V)
        oak_mesh(mb)
        mb.nr = True
        rnd = random.Random(31 + k)
        for j in range(9):
            th = rnd.uniform(0, TAU); ph = rnd.uniform(-0.55, 0.55)
            p = (0.064 * math.sin(th) * math.cos(ph), 0.208 + 0.060 * math.sin(ph), 0.064 * math.cos(th) * math.cos(ph))
            sphere(mb, p, 0.0095, "fruit", seg=8, rings=5)
        mb.nr = False
        ang = 0.6 if k % 2 else -0.4
        c, s = math.cos(ang), math.sin(ang)
        sc = TREE_SCALE[k]
        mb.transform(lambda p, x=x, z=z, c=c, s=s, sc=sc: (x + sc * (p[0] * c + p[2] * s), sc * p[1],
                                                         z + sc * (-p[0] * s + p[2] * c)), i0)
    dedupe_decor("tree")
    return make_obj("trees", mb, root, origin=(0.0, 0.0, -0.50), smooth_angle=60)


def build_deep(root):
    """`deep` (SHOWN at start; hidden with grow on day 3): dark water over the whole page at h 0.04 with gentle
    ripples; zone-mapped to the sea swatch; origin at the back so the shrink draws it into the sea"""
    mb = MB()
    x0, x1, z0, z1 = PAGE_RECT
    nx, nz = 44, 64
    idx = {}
    for j in range(nz + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; z = z0 + (z1 - z0) * j / nz
            h = DEEP_H + 0.0022 * math.sin(14 * x + 3 * z) * math.sin(11 * z - 2 * x)
            idx[i, j] = mb.v(x, h, z)
    for j in range(nz):
        for i in range(nx):
            mb.fo([idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]], "deepwater", UP, True)
    return make_obj("deep", mb, root, origin=(0.0, DEEP_H, -1.40), smooth_angle=60)


def build_clouds(root):
    mb = MB(); mb.nr = True
    for k, (x, h, z, s) in enumerate(CLOUDS):
        for j, (dx, dh, dz, r) in enumerate(((0, 0, 0, 0.045), (0.05, -0.008, 0.005, 0.034), (-0.05, -0.010, -0.004, 0.032),
                                             (0.02, 0.022, -0.006, 0.030), (-0.024, 0.016, 0.008, 0.028))):
            lumpy(mb, (x + s * dx, h + s * dh, z + s * dz), s * r, "cloud", seg=10, rings=6, sh=0.8, amp=0.10,
                  seed=k * 7 + j)
    mb.nr = False
    return make_obj("clouds", mb, root, origin=(0.05, 0.52, -1.10), smooth_angle=60)


def build_sun(root):
    mb = MB(); mb.nr = True
    sphere(mb, SUN, 0.055, "sunface", seg=16, rings=9, sz=0.55)
    for k in range(12):
        a = TAU * k / 12
        c, s = math.cos(a), math.sin(a)
        tube(mb, [(SUN[0] + 0.066 * c, SUN[1] + 0.066 * s, SUN[2]), (SUN[0] + 0.096 * c, SUN[1] + 0.096 * s, SUN[2])],
             [0.0095, 0.0025], "sunray", seg=6)
    mb.nr = False
    return make_obj("sun", mb, root, origin=SUN, smooth_angle=60)


def build_moon(root):
    mb = MB(); mb.nr = True
    pts, rr = [], []
    for k in range(15):
        a = math.radians(-120 + 240 * k / 14)
        pts.append((MOON[0] + 0.040 * math.cos(a), MOON[1] + 0.040 * math.sin(a), MOON[2]))
        rr.append(0.004 + 0.017 * math.sin(math.pi * k / 14))
    tube(mb, pts, rr, "moon", seg=8)
    mb.nr = False
    return make_obj("moon", mb, root, origin=MOON, smooth_angle=60)


def star_shape(mb, c, R, reg):
    rim = []
    for k in range(10):
        a = math.pi / 2 + TAU * k / 10; r = R if k % 2 == 0 else R * 0.45
        rim.append(mb.v(c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]))
    cf = mb.v(c[0], c[1], c[2] + R * 0.28); cb = mb.v(c[0], c[1], c[2] - R * 0.28)
    for k in range(10):
        a_, b_ = rim[k], rim[(k + 1) % 10]
        mb.fo([cf, a_, b_], reg, (0, 0, 1)); mb.fo([cb, b_, a_], reg, (0, 0, -1))


def build_stars(root):
    mb = MB(); mb.nr = True
    for k, c in enumerate(STARS):
        star_shape(mb, c, 0.020 + 0.008 * ((k * 7) % 3) / 2, "star")
    mb.nr = False
    return make_obj("stars", mb, root, origin=(0.0, 0.66, -1.20), smooth_angle=10, merge=False)


def build_fish(root):
    """armature `fish` (bones fish1..4, each pivot under the water); `fishMesh`: a round fish above each pivot that
    leaps in an arc (fishLeap)"""
    cx = sum(p[0] for p in FISH) / len(FISH); cz = sum(p[1] for p in FISH) / len(FISH)
    mb = MB(); mb.nr = True
    bones = []
    for i, (x, z) in enumerate(FISH, start=1):
        bn = "fish%d" % i
        bones.append((bn, (x, -0.030, z), (x, 0.0, z), None))
        mb.bone = bn
        sphere(mb, (x, 0.012, z), 0.011, "fish", seg=10, rings=6, sx=1.8, sh=0.95, sz=0.65)
        sphere(mb, (x + 0.012, 0.015, z + 0.006), 0.0024, "fishEye", seg=6, rings=4)
        sphere(mb, (x + 0.012, 0.015, z - 0.006), 0.0024, "fishEye", seg=6, rings=4)
        t0 = mb.v(x - 0.017, 0.012, z); t1 = mb.v(x - 0.030, 0.022, z); t2 = mb.v(x - 0.030, 0.002, z)
        mb.fo([t0, t1, t2], "fin", (0, 0, 1)); mb.fo([t0, t2, t1], "fin", (0, 0, -1))
        mb.bone = None
    mb.nr = False
    rig = make_rig("fish", root, (cx, 0.0, cz), bones)
    ob = make_obj("fishMesh", mb, rig, origin=(cx, 0.0, cz), smooth_angle=60, merge=False)
    skin(ob, rig)
    return rig, ob


def anim_fish(rig):
    n = 4 * FPS

    def fn(b, u):
        if not b.startswith("fish"):
            return None
        i = int(b[4:])
        t = (u - 0.27 * i) % 1.0
        if t < 0.40:
            ang = math.radians(-80 + 160 * t / 0.40)
            return ((0, 0, 1), -ang, (1.0, 1.0, 1.0))
        return ((0, 0, 1), math.radians(-80), (0.02, 0.02, 0.02))
    return key_pose(rig, n, fn, "fishLeap")


def build_birds(root):
    """armature `birds` (bones bird1..3 at the circle centres); `birdsMesh`: white doves gliding round them"""
    mb = MB(); mb.nr = True
    bones = []
    for i, ((x, h, z), r, ph) in enumerate(BIRDS, start=1):
        bn = "bird%d" % i
        bones.append((bn, (x, h, z), (x, h + 0.02, z), None))
        mb.bone = bn
        bx = x + r
        sphere(mb, (bx, h, z), 0.010, "dove", seg=10, rings=6, sx=0.8, sh=0.8, sz=1.7)       # flies along -z..+z
        sphere(mb, (bx, h + 0.006, z + 0.016), 0.0065, "dove", seg=8, rings=5)
        sphere(mb, (bx, h + 0.006, z + 0.0225), 0.0024, "beak", seg=6, rings=4)
        for sx in (-1, 1):
            w0 = mb.v(bx + sx * 0.006, h + 0.002, z + 0.008); w1 = mb.v(bx + sx * 0.034, h + 0.010, z + 0.002)
            w2 = mb.v(bx + sx * 0.030, h + 0.008, z - 0.010); w3 = mb.v(bx + sx * 0.006, h + 0.002, z - 0.008)
            mb.fo([w0, w1, w2, w3], "dove", (0, 1, 0)); mb.fo([w3, w2, w1, w0], "dove", (0, -1, 0))
        t0 = mb.v(bx, h, z - 0.012); t1 = mb.v(bx - 0.008, h + 0.002, z - 0.026); t2 = mb.v(bx + 0.008, h + 0.002, z - 0.026)
        mb.fo([t0, t1, t2], "dove", (0, 1, 0)); mb.fo([t0, t2, t1], "dove", (0, -1, 0))
        mb.bone = None
    mb.nr = False
    rig = make_rig("birds", root, (0.0, 0.45, -0.82), bones)
    ob = make_obj("birdsMesh", mb, rig, origin=(0.0, 0.45, -0.82), smooth_angle=60, merge=False)
    skin(ob, rig)
    return rig, ob


def anim_birds(rig):
    n = 8 * FPS

    def fn(b, u):
        if not b.startswith("bird"):
            return None
        i = int(b[4:])
        ph = BIRDS[i - 1][2]
        return ((0, 1, 0), TAU * (u + ph) * (1 if i % 2 else -1), (1.0, 1.0 + 0.04 * math.sin(TAU * 4 * u), 1.0))
    return key_pose(rig, n, fn, "birdsCircle")


def build_flowers(root):
    """`flowers` (hidden; day 3): clumps of tall flowers (green stems, pink and cream petals, gold centres)"""
    mb = MB(); mb.nr = True
    rnd = random.Random(5)
    for k, (x, z) in enumerate(FLOWERS):
        for j in range(4):
            fx_ = x + rnd.uniform(-0.018, 0.018); fz = z + rnd.uniform(-0.014, 0.014)
            hh = rnd.uniform(0.022, 0.036)
            tube(mb, [(fx_, 0.0, fz), (fx_ + 0.002, hh * 0.6, fz), (fx_, hh, fz)], [0.0016, 0.0013, 0.0011], "stem", seg=5)
            reg = "petal" if (j + k) % 3 else "petal2"
            for p in range(5):
                a = TAU * p / 5
                sphere(mb, (fx_ + 0.0052 * math.cos(a), hh + 0.0010, fz + 0.0052 * math.sin(a)), 0.0036, reg, seg=6,
                       rings=4, sh=0.45)
            sphere(mb, (fx_, hh + 0.0018, fz), 0.0028, "centre", seg=6, rings=4, sh=0.7)
            sphere(mb, (fx_ + 0.004, hh * 0.45, fz), 0.0040, "stem", seg=6, rings=4, sx=1.4, sh=0.35)   # a leaf
    mb.nr = False
    return make_obj("flowers", mb, root, origin=(0.0, 0.0, -0.20), smooth_angle=50, merge=False)


def build_meadow(root):
    """`meadow` (nt_stable.py's 2026-12-02 detail pass, simplified: no roads here): tufts of grass blades over the
    meadow, some dry blades, small stones, a few little flowers. No raster: blades take the pasture's texel (the
    child's grass colour), dry blades the golden field's, stones the camel's sand, flowers the rug's and the wool's.
    Clear of every mark (0.03), of footprints (+0.012) and of the sea."""
    rnd = random.Random(23)
    mb = MB()
    mb.nr = True
    feat = [np.asarray(p) for p in features()]
    x0, x1, z0, z1 = PAGE_RECT
    rcache = {}

    def ground_h(x, z):
        return 0.0005 + ground_relief(x, z, feat)

    def feat_ok(x, z, m):
        P = np.array([[x, z]])
        return all(not in_poly((x, z), p) and float(_edge_dist(P, p)[0]) > m for p in feat)

    def blade_tri(base, yaw, tilt, h, w, reg, y0):
        bx, bz = base
        dx, dz = math.cos(yaw), math.sin(yaw)
        sx, sz = -dz, dx
        tip = (bx + dx * h * tilt, y0 + h, bz + dz * h * tilt)
        L = (bx - sx * w / 2, y0, bz - sz * w / 2); R = (bx + sx * w / 2, y0, bz + sz * w / 2)
        n = Vector((dx * 0.9, -tilt * 0.4 + 0.25, dz * 0.9))
        for sgn in (1, -1):
            mb.fo([mb.v(*L), mb.v(*R), mb.v(*tip)], reg, tuple(n * sgn))

    def tuft(x, z, scale, dry=0.07):
        y0 = ground_h(x, z) - 0.0004
        nb = 3 if rnd.random() < 0.55 else 4
        a0 = rnd.uniform(0, TAU)
        for k in range(nb):
            a = a0 + TAU * k / nb + rnd.uniform(-0.5, 0.5)
            r = rnd.uniform(0.0008, 0.0030) * scale
            h = rnd.uniform(0.0065, 0.0125) * scale
            w = rnd.uniform(0.0030, 0.0042) * min(1.3, scale)
            blade_tri((x + r * math.cos(a), z + r * math.sin(a)), a, rnd.uniform(0.25, 0.55), h, w,
                      "dry" if rnd.random() < dry else "blade", y0)

    n_t = n_s = n_f = 0
    step = 0.024

    def patch(x, z):
        return min(1.0, max(0.0, 0.5 + 0.30 * math.sin(11.0 * x + 0.7) * math.sin(9.0 * z + 2.1)
                            + 0.25 * math.sin(23.0 * x - 17.0 * z + 1.3)))
    for j, z in enumerate(np.arange(z0 + 0.010, z1 - 0.008, step)):
        for x in np.arange(x0 + 0.010 + (j % 2) * step / 2, x1 - 0.008, step):
            x_ = float(x + rnd.uniform(-0.4, 0.4) * step); z_ = float(z + rnd.uniform(-0.4, 0.4) * step)
            if not (x0 + 0.008 < x_ < x1 - 0.008 and z0 < z_ < z1 - 0.008):
                continue
            if z_ < sea_edge(x_) + 0.020 or not feat_ok(x_, z_, 0.012) or clear_dist(x_, z_) < 0.030:
                continue
            g = patch(x_, z_)
            if rnd.random() < 0.40 + 0.50 * g:
                tuft(x_, z_, rnd.uniform(0.80, 1.05) * (0.85 + 0.35 * g)); n_t += 1
            if rnd.random() < 0.012:
                gy = ground_h(x_ + 0.008, z_ - 0.006)
                lumpy(mb, (x_ + 0.008, gy, z_ - 0.006), rnd.uniform(0.0040, 0.0065), "stone", seg=6, rings=3,
                      sh=0.55, amp=0.28, seed=rnd.uniform(0, 50), smooth=True, flat_bottom=gy); n_s += 1
            if rnd.random() < 0.040 and clear_dist(x_, z_) > 0.05:
                c = (x_ - 0.006, z_ + 0.005); g0 = ground_h(*c); hh = g0 + rnd.uniform(0.006, 0.009)
                reg = "flower" if rnd.random() < 0.6 else "bloom"
                for k in range(5):
                    a = TAU * k / 5 + rnd.uniform(-0.2, 0.2)
                    p0 = (c[0], hh, c[1]); p1 = (c[0] + 0.0040 * math.cos(a - 0.45), hh + 0.0006, c[1] + 0.0040 * math.sin(a - 0.45))
                    p2 = (c[0] + 0.0040 * math.cos(a + 0.45), hh + 0.0006, c[1] + 0.0040 * math.sin(a + 0.45))
                    for sgn in (1, -1):
                        mb.fo([mb.v(*p0), mb.v(*p1), mb.v(*p2)], reg, (0, sgn, 0))
                blade_tri((c[0], c[1]), rnd.uniform(0, TAU), 0.1, hh - g0, 0.0012, "blade", g0 - 0.0004); n_f += 1
    print("MEADOW", n_t, "tufts", n_s, "stones", n_f, "flowers", len(mb.F), "faces")
    return make_obj("meadow", mb, root, smooth_angle=30, merge=False)


# ============================================================================================ ground
def path_polys():
    return [strip_poly(catmull(PATH_W, 0.010), PATH_WIDTH, PATH_WIDTH),
            strip_poly(catmull(PATH_H, 0.010), PATH_WIDTH, PATH_WIDTH),
            _rect(YARD[0] - 0.006, YARD[1] + 0.006, BLOCK[2] - 0.010, YARD[3] + 0.004)]   # the sandy yard (+ under the house)


def field_polys():
    out = []
    for k, (x0, x1, z0, z1) in enumerate(FIELDS):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        hx, hz = (x1 - x0) / 2, (z1 - z0) / 2
        pts = []
        for a in np.linspace(0, TAU, 48, endpoint=False):
            c, s = math.cos(a), math.sin(a)
            px = cx + hx * np.sign(c) * abs(c) ** 0.25 * (1 + 0.025 * math.sin(5 * a + k))
            pz = cz + hz * np.sign(s) * abs(s) ** 0.25 * (1 + 0.025 * math.sin(4 * a + 2 * k))
            pts.append((min(max(px, PAGE_RECT[0]), PAGE_RECT[1]), pz))
        out.append(np.array(pts))
    return out


def sea_poly():
    xs = np.linspace(PAGE_RECT[0], PAGE_RECT[1], 63)
    return np.array([(x, sea_edge(x)) for x in xs] + [(PAGE_RECT[1], PAGE_RECT[2]), (PAGE_RECT[0], PAGE_RECT[2])])


def _circle(c, r, n=20):
    return np.array([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def _rect(x0, x1, z0, z1):
    return np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)])


def features():
    f = [_rect(BLOCK[0] - 0.03, BLOCK[1] + 0.03, BLOCK[2], YARD[3] + 0.02), _circle(ASH, ASH_R + 0.02), pond_poly()]
    f += [_circle(t, 0.04) for t in TREES]
    for node, (kind, lst) in HERDS.items():
        f += [_circle(p, 0.05) for p, _ in lst]
    f += [_circle(p, 0.05) for p, _, _ in LIONS] + [_circle(HORSE[0], 0.05), _circle(EAGLE, 0.06),
                                                     _circle(OSTRICH[0], 0.05), _circle(WHIRL, 0.10)]
    return f


def path_polys():
    return []


def features():
    f = [pond_poly()]
    f += [_circle(t, 0.04) for t in TREES]
    for node, (kind, lst) in HERDS.items():
        f += [_circle(p, 0.05) for p, _ in lst]
    f += [_circle(p, 0.05) for p, _, _ in LIONS] + [_circle(HORSE[0], 0.05), _circle(EAGLE, 0.06)]
    f += [_circle(p, 0.03) for p in FLOWERS]
    return f


def ground_relief(x, z, feat):
    """the ground's relief (same formula as build_ground's): the meadow's tufts stand on it"""
    d = clear_dist(x, z)
    P = np.array([[x, z]])
    for p in feat:
        d = min(d, float(_edge_dist(P, p)[0]) if not in_poly((x, z), p) else 0.0)
    d = min(d, abs(z - sea_edge(x)))
    w = min(1.0, max(0.0, (d - 0.06) / 0.10)); w = w * w * (3 - 2 * w)
    n = 0.5 + 0.30 * math.sin(9.0 * x + 1.3) * math.sin(7.0 * z + 0.4) + 0.20 * math.sin(17 * x - 11 * z + 2.0)
    return 0.006 * w * min(1.0, max(0.0, n))


def build_ground(root):
    """`ground`: ONE mesh over the whole page rectangle (no holes), zones pasture / field / path / sea (separate
    vertices at the zone borders), gentle relief (<= 0.006) on the pasture only, fading to flat within 0.06..0.16 of
    every mark, walk, path, field edge and footprint"""
    pps = path_polys(); fps = field_polys(); sp = sea_poly()
    x0, x1, z0, z1 = PAGE_RECT
    outlines = [_resample(np.array([(x0, z1), (x1, z1), (x1, z0), (x0, z0)]), 0.024)]
    outlines += [_resample(p, 0.012) for p in pps] + [_resample(p, 0.016) for p in fps]
    sea_line = np.array([(x, sea_edge(x)) for x in np.linspace(x0, x1, 63)])
    verts, edges = [], []
    for ol in outlines:
        b = len(verts)
        verts += [Vector((float(x), float(z))) for x, z in ol]
        edges += [(b + i, b + (i + 1) % len(ol)) for i in range(len(ol))]
    b = len(verts)
    verts += [Vector((float(x), float(z))) for x, z in sea_line]
    edges += [(b + i, b + i + 1) for i in range(len(sea_line) - 1)]
    allo = np.concatenate(outlines + [sea_line])
    step = 0.024
    for j, z in enumerate(np.arange(z0 + 0.012, z1 - 0.004, step)):
        for x in np.arange(x0 + 0.012 + (j % 2) * step / 2, x1 - 0.004, step):
            p = np.array([x, z])
            if np.min(np.hypot(*(allo - p).T)) > 0.008:
                verts.append(Vector((float(p[0]), float(p[1]))))
    vs, es, fs, ov, oe, of = delaunay_2d_cdt(verts, edges, [], 0, 1e-7, True)
    V = np.array([(v.x, v.y) for v in vs])
    feat = [np.asarray(p) for p in features()]

    def region(c):
        if c[1] < sea_edge(c[0]):
            return "sea"
        if any(in_poly(c, p) for p in pps):
            return "path"
        if any(in_poly(c, p) for p in fps):
            return "field"
        return "pasture"

    def relief(x, z):
        d = clear_dist(x, z)
        P = np.array([[x, z]])
        for p in pps + fps + feat:
            d = min(d, float(_edge_dist(P, p)[0]) if not in_poly((x, z), p) else 0.0)
        d = min(d, abs(z - sea_edge(x)))
        w = min(1.0, max(0.0, (d - 0.06) / 0.10)); w = w * w * (3 - 2 * w)
        n = 0.5 + 0.30 * math.sin(9.0 * x + 1.3) * math.sin(7.0 * z + 0.4) + 0.20 * math.sin(17 * x - 11 * z + 2.0)
        return 0.006 * w * min(1.0, max(0.0, n))
    base = {"pasture": 0.0005, "field": 0.0007, "path": 0.0009, "sea": 0.0005}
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
                if reg == "pasture":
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
    """the cast's boxes (sheet art units): the first row, Adam left of centre, Eve right of it"""
    return {"adam": {"sheetX": -0.16, "sheetY": 0.015, "height": 0.312, "box": [-0.30, 0.0, -0.02, 0.37]},
            "eve": {"sheetX": 0.16, "sheetY": 0.015, "height": 0.291, "box": [0.02, 0.0, 0.30, 0.37]}}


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
    "sea":    dict(P_FRONT(), scale=0.95, cx=-0.300, y0=0.500, decorOnly=["sea"], members=[]),
    "camel":  dict(P_FRONT(), scale=0.646, cx=0.044, y0=0.828, decorOnly=["rug"], members=["camelsMesh"]),
    "tree":   dict(P_FRONT(), scale=1.12, cx=0.340, y0=0.945, decorOnly=["crown", "trunk"], members=["trees"]),
    "sheep":  dict(P_FRONT(), scale=0.62, cx=0.025, y0=0.400, decorOnly=["pasture", "wool"], members=["sheepMesh"]),
    "ox":     dict(P_FRONT(), scale=0.745, cx=0.335, y0=0.400, decorOnly=["field", "oxMuzzle"], members=["oxenMesh"]),
}
TEMPLATES = {"sheep": [], "ox": [], "sea": []}
ALIAS = {}


def drawing_of(name):
    if name in ALIAS:
        return ALIAS[name]
    for g, d in DRAWINGS.items():
        if name in d["members"]:
            return g
    for g, obs in TEMPLATES.items():
        if name in obs:
            return g
    return None


# named texels: no-raster bits (and pieces with no drawing) take one clean texel of a printed region
_DARK = ("sheep", "sheepFace")
_ROCK = ("camel", "camel")
CONSTS = {"sheepMesh": {"eye": ("sheep", "wool")}, "oxenMesh": {"eye": _DARK}, "camelsMesh": {"eye": _DARK},
          "trees": {"branch": ("tree", "trunk"), "fruit": ("camel", "rug")},
          "lions": {"lion": ("camel", "camel"), "lionMuzzle": ("sheep", "wool"), "lionDark": ("sheep", "sheepFace")},
          "horse": {"coat": ("ox", "ox"), "dark": ("sheep", "sheepFace"), "blaze": ("sheep", "wool")},
          "eagle": {"rock": _ROCK, "feather": ("ox", "ox"), "white": ("sheep", "wool"),
                    "beak": ("ox", "field"), "dark": ("sheep", "sheepFace")},
          "hippo": {"hide": ("ox", "oxMuzzle"), "mouth": ("camel", "rug"), "dark": ("sheep", "sheepFace")},
          "pond": {"stone": _ROCK, "reed": ("tree", "crown")},
          "clouds": {"cloud": ("sheep", "wool")},
          "sun": {"sunface": ("ox", "field"), "sunray": ("ox", "field")},
          "moon": {"moon": ("sheep", "wool")},
          "stars": {"star": ("ox", "field")},
          "fishMesh": {"fish": ("camel", "rug"), "fishEye": _DARK, "fin": ("ox", "field")},
          "birdsMesh": {"dove": ("sheep", "wool"), "beak": ("ox", "field")},
          "flowers": {"stem": ("tree", "crown"), "petal": ("camel", "rug"), "petal2": ("sheep", "wool"),
                      "centre": ("ox", "field")},
          "meadow": {"blade": ("sheep", "pasture"), "dry": ("ox", "field"), "stone": _ROCK,
                     "flower": ("camel", "rug"), "bloom": ("sheep", "wool")}}
ZONES = {"ground": {"pasture": ("sheep", "pasture"), "sea": ("sea", "sea")},
         "sea": {"wave": ("sea", "sea")},
         "pond": {"water": ("sea", "sea")},
         "deep": {"deepwater": ("sea", "sea")}}
RS = [1]
ORDER = ["ground", "meadow", "field", "sky", "deep", "sea", "pond", "clouds", "sun", "moon", "stars", "trees",
         "flowers", "fish", "birds", "eagle", "lions", "horse", "oxen", "sheep", "camels", "hippo"]
MESH_OF = {h: h + "Mesh" for h in HERD_ORDER}
MESH_OF["fish"] = "fishMesh"
MESH_OF["birds"] = "birdsMesh"
EMPTIES = {"field": (FIELD_C[0], 0.0, FIELD_C[1]), "sky": SKY_C}
HIDDEN = ["deep", "clouds", "sun", "moon", "stars", "trees", "flowers", "fish", "birds", "eagle", "lions", "horse", "oxen",
          "sheep", "camels", "hippo"]
ANIMS = {h + "_idle": {"node": h, "mesh": h + "Mesh", "length": HERD_SEC} for h in HERD_ORDER}
ANIMS["fishLeap"] = {"node": "fish", "mesh": "fishMesh", "length": 4.0}
ANIMS["birdsCircle"] = {"node": "birds", "mesh": "birdsMesh", "length": 8.0}


def zone_boxes():
    bb = lambda a: (float(a[:, 0].min()), float(a[:, 0].max()), float(a[:, 1].min()), float(a[:, 1].max()))
    sea = (PAGE_RECT[0], PAGE_RECT[1], PAGE_RECT[2], SEA_Z + 0.016)
    return {"pasture": PAGE_RECT, "sea": sea, "wave": sea, "water": bb(pond_poly()), "deepwater": PAGE_RECT}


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
        if key not in rid:
            continue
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
    """zone-mapped regions: per-vertex UV = affine map of the zone's page box into its swatch rectangle"""
    boxes = zone_boxes()
    used = {}
    for name, zmap in ZONES.items():
        ob = objs[name]; me = ob.data
        P = P_OF[name]; regs = REG_OF[name]
        lay = me.uv_layers["UVMap"].data
        mw = ob.matrix_world
        for p in me.polygons:
            reg = regs[p.index]
            if reg not in zmap:
                continue
            key = zmap[reg]
            u0, v0, u1, v1 = rects[key]
            for li, vi in zip(p.loop_indices, p.vertices):
                x, hgt, z = P[vi]
                bx0, bx1, bz0, bz1 = boxes[reg]
                s = min(1.0, max(0.0, (x - bx0) / (bx1 - bx0))); t = min(1.0, max(0.0, (bz1 - z) / (bz1 - bz0)))
                lay[li].uv = (u0 + s * (u1 - u0), v0 + t * (v1 - v0))
            used.setdefault("%s/%s" % (name, reg), key)
    return used, boxes


def fix_faces(objs, idb, regname, crease):
    """faces nearly edge-on to their drawing's view (|n . d| < 0.22), and faces whose centre lands on another region
    of their own drawing (hidden behind it there: would print it through), take a clean texel deep inside their own
    region; no-raster faces and pieces without a drawing take their named texel (CONSTS); zone-mapped regions are
    left to zone_uvs"""
    tex = safe_texels(idb, regname, crease)
    rid = regid_map(regname)
    H, W = idb.shape
    count, missing, hidden = {}, set(), {}
    for name, ob in objs.items():
        if ob.type != 'MESH':
            continue
        zmap = ZONES.get(name, {})
        g = drawing_of(name)
        me = ob.data; lay = me.uv_layers["UVMap"].data
        P = P_OF[name]; nr = NR_OF[name]; regs = REG_OF[name]
        dsp = DRAWINGS[g] if g else None
        dv = np.array(dsp["D"], float) / np.linalg.norm(dsp["D"]) if g else None
        n = 0; nh = 0
        for p in me.polygons:
            reg = regs[p.index]
            if reg in zmap:
                continue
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
        nodes = [n for n in DRAWINGS[g]["members"]] + sorted(n for n, d in ALIAS.items() if d == g) + \
            list(TEMPLATES.get(g, ())) + sorted(n for n, c in CONSTS.items() if (g, reg) in c.values()) + \
            sorted(zone_users.get(key, ()))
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
                       "written by pipeline/cr_eden.py. constUV = texels the set samples (named texels, and the "
                       "corners + centre of each zone rectangle)",
               "size": [W, H], "scale": 2, "ids": ids, "constUV": const},
              open(os.path.join(MODEL, "set_id_2x.json"), "w"), indent=1)
    return const


def cast_overlap(idb2):
    """the set drawings against the Characters role's ID render (if it exists): overlapping pixels and the nearest
    gap in 1x px"""
    p = os.path.join(MODEL, "id_characters_2x.png")
    if not os.path.exists(p):
        return None
    img = bpy.data.images.load(p)
    W, H = img.size
    buf = np.empty(W * H * img.channels, np.float32); img.pixels.foreach_get(buf)
    ch = buf.reshape(H, W, img.channels)[::-1][..., 0] > 0.5 / 255
    del buf
    bpy.data.images.remove(img)
    if ch.shape != idb2.shape:
        return {"note": "size mismatch %s vs %s" % (ch.shape, idb2.shape)}
    st = idb2 > 0
    over = int((ch & st).sum())
    a1, b1 = st[::2, ::2], ch[::2, ::2]

    def edge_px(m):
        e = m & ~(shift(m, 0, 1) & shift(m, 0, -1) & shift(m, 1, 0) & shift(m, -1, 0))
        ys, xs = np.nonzero(e)
        P = np.stack([xs, ys], -1).astype(np.float32)
        return P[::max(1, len(P) // 4000)]
    A, Bp = edge_px(a1), edge_px(b1)
    gap = None
    if len(A) and len(Bp):
        gap = float(min(np.sqrt(((A[i:i + 400, None] - Bp[None]) ** 2).sum(-1)).min() for i in range(0, len(A), 400)))
    return {"overlapPx2x": over, "nearestGapPx1x": None if gap is None else round(gap, 1)}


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


NODE_OF_MESH = {v: k for k, v in MESH_OF.items()}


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
    root = link(bpy.data.objects.new("eden", None))
    objs, rigs = {}, {}
    objs["ground"] = build_ground(root)
    fe = empty("field", EMPTIES["field"], root)
    empty("sky", EMPTIES["sky"], root)
    objs["meadow"] = build_meadow(root)
    objs["deep"] = build_deep(root)
    for h in HERD_ORDER:
        rigs[h], objs[h + "Mesh"] = build_herd(root, h)
    objs["lions"] = build_lions(root)
    objs["horse"] = build_horse(root)
    objs["eagle"] = build_eagle(root)
    objs["hippo"] = build_hippo(root)
    objs["pond"] = build_pond(root)
    objs["sea"] = build_sea(root)
    objs["trees"] = build_trees(root)
    objs["clouds"] = build_clouds(root)
    objs["sun"] = build_sun(root)
    objs["moon"] = build_moon(root)
    objs["stars"] = build_stars(root)
    objs["flowers"] = build_flowers(root)
    rigs["fish"], objs["fishMesh"] = build_fish(root)
    rigs["birds"], objs["birdsMesh"] = build_birds(root)
    tmp = {"tpl_sheep": tpl_sheep(), "tpl_ox": tpl_ox(), "tpl_sea": tpl_sea()}
    bpy.context.view_layer.update()
    src = raster_sources(objs, tmp)
    setup_maps(src)
    apply_uvs(objs)
    tris = {}
    for n, ob in objs.items():
        ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles)
    total = sum(tris.values())
    print("EDEN_TRIS", total, json.dumps(tris))
    lay = check_layout()
    hard, phard, pmarg = check_clearance(objs)
    print("LAYOUT", "OK" if not lay else lay)
    print("BBOXES", json.dumps({g: [round(float(v), 3) for v in d["bboxSheet"]] for g, d in DRAWINGS.items()}))
    print("CLEARANCE", "OK" if not hard else json.dumps(hard))
    print("CLEARANCE_MIN", json.dumps(MARGINS))
    if total > MAX_TRIS:
        print("OVER_BUDGET", total)
    STATE.update(objs=objs, rigs=rigs, root=root, hard=hard, tris=tris, total=total, field=fe)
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
    cov = cast_overlap(idb2)
    print("CAST_OVERLAP", json.dumps(cov))
    print("FIXED_FACES", json.dumps(fixed), "HIDDEN_IN_DRAWING", json.dumps(hidden), "MISSING", missing)
    for o in tmp.values():
        bpy.data.objects.remove(o, do_unlink=True)
    acts = {h + "_idle": anim_herd(rigs[h], h) for h in HERD_ORDER}
    acts["fishLeap"] = anim_fish(rigs["fish"])
    acts["birdsCircle"] = anim_birds(rigs["birds"])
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
    write_design(objs, rigs, tris, total, hmax, const, hard, tex, rects, used, zboxes, cells, pxbox, cov)
    STATE.update(tex=tex_img, demo=demo, rects=rects)
    print("BUILD_OK", GLB, total, "MISSING" if missing else "")
    if missing:
        raise SystemExit("named texels missing: %s" % missing)


def write_design(objs, rigs, tris, total, hmax, const, hard, tex, rects, used, zboxes, cells, pxbox, cov):
    """read-modify-write ONLY the "set" key of the shared design.json (the Characters role owns the rest)"""
    pieces = []
    for name in ORDER:
        if name in EMPTIES:
            continue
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
                       "heightMax": max(hmax[m] for m in meshes), "tris": sum(tris[m] for m in meshes),
                       "hiddenAtStart": name in HIDDEN})
    drawings = {g: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in dsp.items()} for g, dsp in DRAWINGS.items()}
    nodes = {}
    for n in ORDER:
        if n in EMPTIES:
            nodes[n] = [round(c, 4) for c in EMPTIES[n]]; continue
        ob = rigs.get(n) or objs[n]
        nodes[n] = [round(c, 4) for c in D(ob.matrix_world.translation)]
    nodes["eden"] = [0.0, 0.0, 0.0]
    rectd = {"%s.%s" % k: {"uv": [round(c, 5) for c in v], "px": list(pxbox[k])} for k, v in rects.items()}
    ground = {
        "rect": list(PAGE_RECT), "y": 0.0005, "relief": "<= 0.006, pasture only, 0 within 0.06 of every mark, walk, "
                                                         "path, field edge and footprint (full at 0.16)",
        "zones": {"pasture": {"swatch": "sheep.pasture", "pageBox": list(zboxes["pasture"])},
                  "sea": {"swatch": "sea.sea", "pageBox": [round(c, 4) for c in zboxes["sea"]],
                          "edge": "z < -1.32 + 0.010 sin(9x + 0.7) + 0.005 sin(23x)"}},
        "alsoZoneMapped": {"sea/wave": "sea.sea", "pond/water": "sea.sea", "deep/deepwater": "sea.sea"},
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
        "generatedBy": "pipeline/cr_eden.py", "doc": "docs/creation/SET.md", "contract": "docs/creation/storyboard/story.py",
        "root": "eden",
        "units": "art-width units; glTF (x, h, z): page = XZ plane at h 0, +z toward the viewer, z 0 = art rect bottom",
        "nodes": nodes,
        "footprints": {
            "page": list(PAGE_RECT),
            "herds": {h: {"kind": HERDS[h][0], "centre": list(HERD_CENTRE[h]),
                          "animals": [{"bone": "%s%d" % (h, i), "at": list(p), "facing": list(f)}
                                      for i, (p, f) in enumerate(HERDS[h][1], 1)]} for h in HERD_ORDER},
            "lions": [{"at": list(p), "facing": list(f), "scale": s_} for p, f, s_ in LIONS],
            "horse": {"at": list(HORSE[0]), "facing": list(HORSE[1])}, "eagle": {"at": list(EAGLE), "rockTop": 0.165},
            "hippo": {"at": list(HIPPO[0]), "facing": list(HIPPO[1])},
            "pond": {"centre": list(POND[:2]), "halfAxes": list(POND[2:]), "waterY": 0.0017},
            "trees": [list(t) for t in TREES], "field": list(FIELD_C), "sky": list(SKY_C),
            "deep": {"rect": list(PAGE_RECT), "h": DEEP_H, "origin": [0.0, DEEP_H, -1.40]},
            "sun": list(SUN), "moon": list(MOON), "stars": [list(s) for s in STARS], "fish": [list(f) for f in FISH],
            "birds": [list(b[0]) for b in BIRDS], "flowers": [list(f) for f in FLOWERS]},
        "ground": ground,
        "animations": {k: {**v, "fps": FPS, "loop": True} for k, v in ANIMS.items()},
        "hiddenAtStart": list(HIDDEN),
        "propAnchors": {},
        "uvRule": {"linear": "a = A.P, b = B.P: u = a / scale + sheetX + 0.5, v = (b / scale + sheetY) / 1.227",
                   "drawingModel": "P = the vertex, or its place in the drawing for remapped pieces (every animal of a "
                                   "herd and its double = the one animal of its kind's drawing, both oaks = the one "
                                   "tree of the tree drawing)",
                   "edgeOn": "faces with |n . D| < 0.22 (n in drawing space), and faces whose centre lands on another "
                             "region of their own drawing, take one clean texel of their own region",
                   "namedTexels": "no-raster bits and unprinted pieces (lions, horse, eagle, hippo, deep water "
                                  "edges, clouds, sun, moon, stars, fish, birds, flowers, meadow, fruit, branches) take one texel of a named (drawing, "
                                  "region); constUV in model/set_id_2x.json",
                   "zones": "ground zones, the sea waves and the pond water: affine map of the page into one clean "
                            "swatch rectangle (see ground)"},
        "drawings": drawings, "pieces": pieces, "constUV": const, "regionCellsMm": cells,
        "clearance": clear, "castOverlap": cov,
        "sheetLayout": {"characters": CHAR_PROPOSAL, "charactersFrom": "the lead's boxes (CONTRACT §2)",
                        "charactersMeasured": CHARS_FROM_FILE,
                        "drawings": {g: d["bboxSheet"] for g, d in DRAWINGS.items()}},
        "demoColours": COLOURS, "unpaintedHex": UNPAINTED, "tris": total, "budget": MAX_TRIS,
    }
    d = json.load(open(DESIGN_JSON)) if os.path.exists(DESIGN_JSON) else {"version": 1, "artHeightUnits": ART_H}
    d["set"] = s
    tmpf = DESIGN_JSON + ".set.tmp"
    json.dump(d, open(tmpf, "w"), indent=1, ensure_ascii=False)
    d2 = json.load(open(DESIGN_JSON)) if os.path.exists(DESIGN_JSON) else d      # re-read right before replacing
    d2["set"] = s
    json.dump(d2, open(tmpf, "w"), indent=1, ensure_ascii=False)
    os.replace(tmpf, DESIGN_JSON)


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
    save_png(line, os.path.join(SETDIR, "eden_drawings_lineart.png"))
    save_png(demo, os.path.join(SETDIR, "eden_drawings_demo.png"))
    tex = np.where(mask[..., None], grain, 0.0); got = mask.copy()
    for _ in range(10):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = shift(got, dy, dx); sv = shift(tex, dy, dx)
            take = sm & ~got
            tex[take] = sv[take]; got |= take
    tex[~got] = 1.0
    return tex, demo


# ============================================================================================ preview
PV_COL = {"skin": "#E9B48F", "jRobe": "#4BA3E3", "jHair": "#D6CFC4", "eRobe": "#8A6FD1", "eCap": "#EFE4CC",
          "bRobe": "#3E9A66", "bTurban": "#F49AC1", "zTunic": "#F59A2F", "zHair": "#7A3B22"}
PV_SPEC = {"job": (0.312, "jRobe", "jRobe", "jHair"), "eliphaz": (0.37, "eRobe", "eRobe", "eCap"),
           "bildad": (0.29, "bRobe", "bRobe", "bTurban"), "zophar": (0.30, "zTunic", "zTunic", "zHair")}


def mannequins(layout):
    """preview stand-ins only (not shipped): who -> (x, z, y, face (dx, dz), pose); pose '' standing, 'kneel',
    'sit' (base = seat height), 'duck'"""
    for k, v in PV_COL.items():
        if k not in REGION_MATS:
            REGION_MATS[k] = flat_mat("pvm_" + k, v, 0.6)
    for who, (x, z, y, fc, pose) in layout.items():
        mb = MB()
        H, body, top, hair = PV_SPEC[who]
        k = {"kneel": 0.62, "sit": 0.55, "duck": 0.50}.get(pose, 1.0)
        Hh = H * k
        lathe(mb, [(0.0, 0.0), (0.045, 0.0), (0.043, 0.02), (0.038, 0.36 * Hh)], body, seg=18)
        lathe(mb, [(0.038, 0.36 * Hh), (0.042, 0.56 * Hh), (0.034, 0.75 * Hh), (0.0, 0.78 * Hh)], top, seg=18)
        sphere(mb, (0.0, Hh - 0.038, 0.0), 0.033, "skin", seg=14, rings=9)
        lathe(mb, [(0.0, Hh - 0.048), (0.035, Hh - 0.038), (0.034, Hh - 0.010), (0.0, Hh)], hair, C=(0, 0, -0.006),
              seg=16)
        ob = make_obj("pv_" + who, mb, None, origin=(0, 0, 0), smooth_angle=60, merge=False)
        ob["pv"] = 1
        ob.location = B(x, y, z)
        ob.rotation_euler = (0, 0, math.atan2(fc[0], fc[1]))


def toward(a, b):
    return (b[0] - a[0], b[1] - a[1])


def mode_preview():
    """phone-camera views of key shots with stand-ins, an overview and a top-down; lit warm key + cool rim + fill"""
    if not STATE or "tex" not in STATE:
        raise SystemExit("preview needs a build in the same run: use `-- all`")
    sc = bpy.context.scene
    objs = STATE["objs"]
    img = save_png(STATE["tex"], os.path.join(WORK, "uz_preview_texture.png")); img.pack()
    pmat = tex_mat("pv_set", img)
    for ob in objs.values():
        ob.data.materials.clear(); ob.data.materials.append(pmat)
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

    def show(nodes_on):
        for n, ob in objs.items():
            node = NODE_OF_MESH.get(n, n)
            if node in HIDDEN or node in ("ruin", "house") + tuple(HERD_ORDER):
                ob.hide_render = node not in nodes_on
    START = {"house", "sheep", "oxen", "camels", "donkeys"}
    M = {k: (v[0], v[1]) for k, v in MARKS.items()}
    show(START); cast({})
    phone = ((0.0, 1.45, 1.20), (0.0, 0.05, -0.62), 54, (720, 1280))
    shoot("uz_preview_phone_set", *phone)
    cast({"job": (0.20, -0.24, 0.0, toward(M["JOB_FARM"], (0.38, -0.40)), "")})
    phone_shot("pv_s01_farm", (0.0, 0.10, -0.40), 0.95, 0.42, 20)
    show({"ruin", "house"} - {"house"}); cast({
        "job": (0.02, -0.22, 0.02, (0, 1), "sit"),
        "eliphaz": (-0.22, -0.16, 0.0, toward(M["SIT_E"], ASH), "sit"),
        "bildad": (-0.12, -0.02, 0.0, toward(M["SIT_B"], ASH), "sit"),
        "zophar": (0.25, -0.15, 0.0, toward(M["SIT_Z"], ASH), "sit")})
    phone_shot("pv_s06_ash", (0.02, 0.10, -0.22), 0.72, 0.26, -25)
    show({"ruin", "whirl"}); cast({
        "job": (0.02, -0.22, 0.02, toward(ASH, WHIRL), ""),
        "eliphaz": (-0.21, -0.12, 0.0, toward(M["STAND_E"], WHIRL), "duck"),
        "bildad": (-0.11, 0.01, 0.0, toward(M["STAND_B"], WHIRL), "duck"),
        "zophar": (0.24, -0.10, 0.0, toward(M["STAND_Z"], WHIRL), "duck")})
    phone_shot("pv_s09_whirl", (0.0, 0.10, -0.40), 1.00, 0.45, 0)
    show({"ruin", "whirl", "lions", "horse", "eagle", "ostrich", "hippo"})
    phone_shot("pv_s10_creatures", (0.0, 0.10, -0.40), 1.05, 0.46, -10)
    show({"house", "sheep", "oxen", "camels", "donkeys", "moreSheep", "moreOxen", "moreCamels", "moreDonkeys"})
    cast({"job": (0.02, 0.02, 0.0, (0, 1), ""), "eliphaz": (-0.32, 0.03, 0.0, toward(M["END_E"], (0.02, 0.02)), ""),
          "bildad": (-0.17, 0.08, 0.0, toward(M["END_B"], (0.02, 0.02)), ""),
          "zophar": (0.18, 0.06, 0.0, toward(M["END_Z"], (0.02, 0.02)), "")})
    phone_shot("pv_s12_finale", (0.0, 0.10, -0.40), 0.95, 0.40, -15)
    cast({})
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.80
    cam.location = B(0.0, 3.0, -0.633); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1240, 1754; sc.render.resolution_percentage = 50
    show(START)
    sc.render.filepath = os.path.join(SETDIR, "uz_preview_topdown.png"); bpy.ops.render.render(write_still=True)
    show((set(HIDDEN) | START) - {"ruin"})
    sc.render.filepath = os.path.join(SETDIR, "uz_preview_topdown_all.png"); bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    print("PREVIEW_OK")


# ============================================================================================ verify
NEED = ["eden", "ground", "meadow", "field", "sky", "deep", "sea", "pond", "clouds", "sun", "moon", "stars", "trees",
        "flowers", "fish", "birds", "eagle", "lions", "horse", "oxen", "sheep", "camels", "hippo", "fishMesh",
        "birdsMesh"] + [h + "Mesh" for h in HERD_ORDER]
CLIPS = {h + "_idle": h for h in HERD_ORDER}
CLIPS["fishLeap"] = "fish"
CLIPS["birdsCircle"] = "birds"


def glb_json(path):
    with open(path, "rb") as f:
        data = f.read()
    clen, ctype = struct.unpack_from("<I4s", data, 12)
    return json.loads(data[20:20 + clen])


def mode_verify():
    """the GLB as a viewer sees it: nodes, parents, triangles, UVs in 0..1, the clips (each animates only its own
    armature's joints, never the node itself; loops seamlessly), the hidden props' renderers under their node"""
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
        anims[a["name"]] = len(a["channels"])
        own = CLIPS.get(a["name"])
        wrong = [names[c["target"]["node"]] for c in a["channels"]
                 if not (own and under(c["target"]["node"], own))]
        if wrong:
            bad_targets[a["name"]] = sorted(set(wrong))
    hidden_ok = {}
    for h in HIDDEN:
        mesh = MESH_OF.get(h, h)
        if h in names and mesh in names:
            hidden_ok[h] = (mesh == h) or under(names.index(mesh), h)
    under_root = all(under(names.index(n), "eden") for n in NEED[1:] if n in names)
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
          and all(hidden_ok.values()) and len(hidden_ok) == len(HIDDEN) and under_root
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
    if MODE == "preview":
        mode_preview()
    if MODE in ("verify", "all"):
        mode_verify()
