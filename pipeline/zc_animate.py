"""Zacchaeus Climbs a Tree skeletal animation (story pack `zacchaeus`): assets/zacchaeus/anim/{jesus,zacchaeus,seller1,
seller2}.glb + clips.json + contact_sheet.png.

The pe_animate.py method: this script runs pipeline/ls_animate.py (The King Who Serves, which runs mi_animate.py and
the story_kit animation functions) in its own namespace with literal patches applied in memory (asserted;
ls_animate.py / mi_animate.py are never edited), then registers this pack's own clips and keeps only CLIP_LIST
(docs/zacchaeus/CONTRACT.md §4).

Cast: jesus (Real Miracles rig), zacchaeus (new printed character on the Miracles friend body: the disciple clip
functions of The King Who Serves fit him), seller1 = the baker and seller2 = the farmer (The King Who Serves seller
rigs).

The hero is the climb (Gabriel: "这个爬树动作要fancy"), all new and driven by the set's numbers
(model/design.json set.climb; the same constants are below):
  climb_up    run-up skid, a look up and a hand rub, crouch, a hop to the fork, legs scrabbling on the trunk,
              a pull-up with a wobble, standing up on the fork, hoisting onto the branch with a leg swing, a hand-over-
              hand shimmy along the branch, a near-slip roll with a branch bounce, a recovery, settling astride at the
              seat. In-place clip with root motion: it starts at TREE_FOOT facing the trunk and ends with the root at the
              seat (offset and turn baked), so the timeline snaps the base to TREE_BRANCH (y BRANCH_Y, facing the
              viewer) with blend 0 and `peek` continues from the same pose.
  climb_down  bouncing excitement, a turn to face the street, sliding off to hang from the branch, a bicycle kick,
              the drop and a squash-bounce landing, dusting off his robe, turning to Jesus with a beam; root motion to
              LAND, ends in the idle start pose (the timeline snaps the base to LAND with `idle`, blend 0).
  peek / branch_cower / branch_amazed: astride on the branch (same seated base pose).
Plus count_coins, shoo, lonely, hop, think, run, promise, give_back, Jesus look_up / call_up, the sellers' refuse.

    python3 pipeline/zc_animate.py all       # build + verify + contact sheet + freshness check
    ZC_PROBE="zacchaeus_climb_up:0,40,80:side,phone" ZC_PROBE_SET=1 python3 pipeline/zc_animate.py probe
Intermediates: $ZC_WORK/anim (default /tmp/zacchaeus_work/anim).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LS_PATH = os.path.join(HERE, "ls_animate.py")

CLIP_LIST = {   # docs/zacchaeus/CONTRACT.md §4: clip -> source
    "jesus": {"idle": "ls", "talk": "ls", "walk": "ls", "laugh": "ls", "wave": "ls", "teach": "mi",
              "look_up": "zc", "call_up": "zc"},
    "zacchaeus": {"idle": "zc", "walk": "zc", "run": "zc", "talk": "ls", "laugh": "ls", "cheer": "ls", "wave": "zc",
                  "amazed": "zc", "count_coins": "zc", "shoo": "zc", "lonely": "zc", "hop": "zc", "think": "zc",
                  "climb_up": "zc", "peek": "zc", "branch_cower": "zc", "branch_amazed": "zc", "climb_down": "zc",
                  "promise": "zc", "give_back": "zc"},
    "seller1": {"idle": "ls", "walk": "ls", "argue": "zc", "talk": "zc", "cheer": "zc", "wave": "zc", "laugh": "zc",
                "amazed": "zc", "refuse": "zc"},
    "seller2": {"idle": "ls", "walk": "ls", "argue": "zc", "talk": "zc", "cheer": "zc", "wave": "zc", "laugh": "zc",
                "amazed": "zc", "refuse": "zc"},
}

PATCHES = [
    ('LS = os.path.join(ROOT, "assets/lastsupper")', 'LS = os.path.join(ROOT, "assets/zacchaeus")', 1),
    ('SET_GLB=os.path.join(model, "jerusalem.glb")', 'SET_GLB=os.path.join(model, "jericho.glb")', 1),
    ('FACE_DIR=os.path.join(ROOT, "docs/lastsupper/design/faces")', 'FACE_DIR=os.path.join(ROOT, "docs/zacchaeus/design/faces")', 1),
    ('WORK=os.environ.get("LS_ANIM_WORK") or "/tmp/lastsupper_anim"',
     'WORK=os.path.join(os.environ.get("ZC_WORK") or "/tmp/zacchaeus_work", "anim")', 1),
    ('ENV="LS_",', 'ENV="ZC_",', 1),
    ('DISCIPLES=("john", "james", "andrew"), SELLERS=("seller1", "seller2"),',
     'DISCIPLES=("zacchaeus",), SELLERS=("seller1", "seller2"),', 1),
    ('EXTRAS=("john", "james", "andrew", "seller1", "seller2"),', 'EXTRAS=("seller1", "seller2"),', 1),
    ('CHARS=("jesus", "peter", "donkey", "john", "james", "andrew", "seller1", "seller2"),',
     'CHARS=("jesus", "zacchaeus", "seller1", "seller2"),', 1),
    ('ARM_REST = {"jesus": -18.0, "peter": -12.0,', 'ARM_REST = {"zacchaeus": -8.0, "jesus": -18.0, "peter": -12.0,', 1),
    ('FV = {"john": dict(ph=0.00, amp=1.15),', 'FV = {"zacchaeus": dict(ph=0.0, amp=1.25), "john": dict(ph=0.00, amp=1.15),', 1),
    ('    "seller2": [(("pouch",), 120.0, 6.0, 0.30, 30.0)],',
     '    "seller2": [(("pouch",), 120.0, 6.0, 0.30, 30.0)],\n    "zacchaeus": [(("pouch",), 110.0, 5.5, 0.30, 34.0)],', 1),
    ('    H_OF = {"jesus": 0.36, "peter": 0.38,', '    H_OF = {"zacchaeus": 0.285, "jesus": 0.36, "peter": 0.38,', 1),
    ('NUDGE_SIDE = {"james": "L", "john": "R", "andrew": "R"}', 'NUDGE_SIDE = {"james": "L", "john": "R", "andrew": "R", "zacchaeus": "R"}', 1),
    ('HIDE_SET = ("palmsRoad", "table2Tipped", "coinsFloor", "cagesOpen")', 'HIDE_SET = ("feastTable", "giftCoins")', 1),
    ('os.environ.get("LS_', 'os.environ.get("ZC_', None),
    ('print("LS_', 'print("ZC_', None),
    ('        on_road = mark[3] == 0.0 and mark[1] > 0.0 or cl.name.startswith("ride") or cl.ch == "donkey"',
     '        on_road = want_set(cl, mark)', 1),
    ('            mark_cam(cam, rig, mark, "q3", DIST_K[cl.ch])',
     '            mark_cam(cam, rig, mark, CAM_VIEW.get(cl.action, "q3"), CAM_DIST.get(cl.action, DIST_K[cl.ch]), CAM_H.get(cl.action))', 1),
    ('    for a, b, dist, mode, label in [("jesus_ride", "donkey_walk", 0.0, "ride", "pair: ride + donkey walk (one mark)"),\n'
     '                                    ("jesus_ride_wave", "donkey_walk", 0.0, "ride", "pair: ride_wave + donkey walk")] + \\\n'
     '            [(a, b, dd, m, "pair: " + lb) for a, b, dd, m, lb in KNEEL_PAIRS]:',
     '    for a, b, dist, mode, label in []:      # zc_animate: no ride / kneel pairs in this pack', 1),
    ('"The King Who Serves - key poses', '"Zacchaeus Climbs a Tree - key poses', 1),
    ('\n{"build": mode_build, "verify": mode_verify, "contact": mode_contact, "probe": mode_probe, "debug": mode_debug}[MODE]()',
     '\n_ZC_MODES = {"build": mode_build, "verify": mode_verify, "contact": mode_contact, "probe": mode_probe, '
     '"debug": mode_debug}', 1),
]


def _patched():
    src = open(LS_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"ls_animate.py changed: {old[:80]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


exec(compile(_patched(), LS_PATH, "exec"), globals())     # outside Blender this runs main_cli() and exits

# ================================================================================================ Blender half
from mathutils import Matrix as _Mx  # noqa: E402,F401

_ls = {(c.ch, c.name): c for c in CLIPS}
CLIPS.clear()

# ---------------------------------------------------------------------------------------------- the set's numbers
# (design.json set.climb, pipeline/zc_jericho.py); clip spaces are derived from them below
TREE_FOOT = (0.30, -0.02)          # climb_up starts here facing the trunk (world -z)
TRUNK_C, TRUNK_R = (0.30, -0.12), 0.040
FORK_W = (0.288, 0.19, -0.110)
BRANCH_W = [FORK_W, (0.272, 0.290, -0.072), (0.252, 0.344, -0.030), (0.236, 0.348, -0.004), (0.205, 0.352, 0.038),
            (0.168, 0.358, 0.082)]
BRANCH_RAD = (0.026, 0.023, 0.018, 0.016, 0.013, 0.010)
SEAT_W = (0.205, 0.038)
BRANCH_Y = 0.365                   # branch top at the seat (base y of every branch clip)
SEAT_YAW = -38.5                   # world heading along the branch toward its tip (astride)
LAND_W = (0.205, 0.068)            # climb_down ends here
JESUS_UNDER = (0.33, 0.10)
LIMB_L_W, LIMB_R_W = (0.235, 0.36, -0.150), (0.345, 0.37, -0.140)


def CL(p):
    """world (x, h, z) -> climb_up base space (at TREE_FOOT, facing the trunk = world -z)"""
    return V(TREE_FOOT[0] - p[0], p[1], TREE_FOOT[1] - p[2])


def SL(p):
    """world (x, h, z) -> branch base space (at the seat, base y BRANCH_Y, facing the viewer = world axes)"""
    return V(p[0] - SEAT_W[0], p[1] - BRANCH_Y, p[2] - SEAT_W[1])


def branch_top(i):
    x, h, z = BRANCH_W[i]
    return (x, h + BRANCH_RAD[i], z)


FORK_L = CL(FORK_W)
TOP_L = [CL(branch_top(i)) for i in range(len(BRANCH_W))]
SEAT_L = V(TREE_FOOT[0] - SEAT_W[0], BRANCH_Y, TREE_FOOT[1] - SEAT_W[1])       # (0.095, 0.365, -0.058)
SEAT_YAW_L = SEAT_YAW - 180.0 + 360.0                                           # 141.5 in the climb space
TRUNK_FRONT_Z = (TREE_FOOT[1] - TRUNK_C[1]) - TRUNK_R                           # 0.06: trunk surface ahead of the base
LIMB_L_L, LIMB_R_L = CL(LIMB_L_W), CL(LIMB_R_W)
LAND_S = V(LAND_W[0] - SEAT_W[0], -BRANCH_Y, LAND_W[1] - SEAT_W[1])            # (0, -0.365, 0.03)
TO_JESUS_YAW = math.degrees(math.atan2(JESUS_UNDER[0] - LAND_W[0], JESUS_UNDER[1] - LAND_W[1]))


# ---------------------------------------------------------------------------------------------- helpers
def root_R(c):
    """the root bone's rotation (Blender coords), built the way Rig.basis_from builds it (rx, ry, rz, then yaw)"""
    R = _Mx.Identity(3)
    for ax, k in (((1, 0, 0), "root.rx"), ((0, 1, 0), "root.ry"), ((0, 0, 1), "root.rz")):
        if c.get(k):
            R = R @ rot_d(ax, c[k])
    if c.get("root.yaw"):
        R = rot_d((0, 1, 0), c["root.yaw"]) @ R
    return R


def b2r(c, P):
    """a point in the clip's base space (the actor's mark) -> the root bone's space (IK targets follow the root)"""
    off = V(c.get("root.tx", 0.0), c.get("root.ty", 0.0), c.get("root.tz", 0.0))
    return to_d(root_R(c).inverted() @ to_bl(V(*P) - off))


def d2r(c, d):
    """a direction in base space -> root space (poles)"""
    return to_d(root_R(c).inverted() @ to_bl(V(*d)))


def KV(keys, f):
    """vector keys [(frame, (x, y, z))], Catmull-Rom per component, clamped"""
    return V(*(K([(fr, v[i]) for fr, v in keys], f) for i in range(3)))


def set_root(c, p, yaw=0.0, rz=0.0, rx=0.0):
    c["root.tx"], c["root.ty"], c["root.tz"] = p[0], p[1], p[2]
    c["root.yaw"] = yaw
    if rz:
        c["root.rz"] = rz
    if rx:
        c["root.rx"] = rx


def hand_at(c, side, P, pole, w=1.0, curl=60):
    """hand gripping at base-space point P (bark / branch): IK in root space, fingers wrapped"""
    arm_ik(c, side, b2r(c, P), d2r(c, pole), "root", w)
    c[f"hand{side}.bend"] = lerp(c.get(f"hand{side}.bend", 6), 18, w)
    fingers(c, side, lerp(c.get(f"fingers{side}.curl", 22), curl, w))


def foot_at(c, side, P, pitch=0.0, pole=None):
    c[f"ik.leg{side}"] = b2r(c, P)
    c[f"foot{side}.pitch"] = pitch
    if pole is not None:
        c[f"pole.leg{side}"] = d2r(c, pole)


def zfaceforward(c):
    c["eyelids.sy"] = c.get("eyelids.sy", 1.0)


# ---------------------------------------------------------------------------------------------- astride (seated)
SEAT_HIPS = 0.004             # the lowest hips point this far above the root (the robe's thickness on the bark)


def astride(rig, c, f=0, N=60, cycles=1, w=1.0, lean=0.0, legs=1.0):
    """Seated astride on the branch, root at the branch top under him (root space; root.yaw = heading along the
    branch is the caller's): legs straddle and dangle (feet IK below and a little ahead, knees out), hands rest on the
    branch in front of him, chest slightly forward; breathing; `settle` puts the seat on the bark."""
    b = wave(f, N, cycles)
    c["spine.rx"] = c.get("spine.rx", 0.0) + 4 + 6 * lean - 0.6 * b
    c["chest.rx"] = c.get("chest.rx", 0.0) + 2 + 4 * lean - 1.2 * b
    sw = 0.006 * wave(f, N, cycles * 2, 0.3) * legs
    for side, sx in (("L", 1), ("R", -1)):
        c[f"ik.leg{side}"] = V(0.050 * sx, -0.085 + sw * sx, 0.040)
        c[f"pole.leg{side}"] = V(0.8 * sx, 0.0, 1.0)
        c[f"foot{side}.pitch"] = -28
        arm_ik(c, side, V(0.016 * sx, 0.010, 0.050 + 0.004 * lean), V(0.8 * sx, -0.4, -0.3), "root", w)
        c[f"hand{side}.bend"] = 14; fingers(c, side, 62)
    c["settle"] = ("hips", ["hips"], SEAT_HIPS, 1.0)
    c["nofootfix"] = 1
    return c


def branch_base(rig, f, N, cycles=1):
    c = h_base(rig, f, N, cycles=cycles, amp=0.6)
    c["root.yaw"] = SEAT_YAW
    astride(rig, c, f, N, cycles)
    return c


# ---------------------------------------------------------------------------------------------- ZACCHAEUS: simple
def z_idle(rig, f, N):
    c = h_base(rig, f, N, cycles=3, amp=0.9)
    sh = K([(0, -0.6), (30, -0.6), (56, 0.8), (90, 0.8), (110, -0.6), (120, -0.6)], f, N, True)
    c["hips.tx"] = 0.003 * sh; c["hips.rz"] = -2.4 * sh; c["spine.rz"] = 1.2 * sh; c["head.rz"] = -1.5 * sh
    look_keys(c, [(0, 0), (16, 0), (30, 22), (54, 22), (68, -14), (96, -14), (110, 0), (120, 0)], f, N)
    hp = K([(0, 0), (60, 0), (70, 1), (100, 1), (110, 0), (120, 0)], f, N, True)
    hand_on_hip(c, rig, "L", hp)
    hand_on_hip(c, rig, "R", hp)
    c["chest.rx"] -= 3 * hp                                 # chest out, hands on hips: a little self-important
    stand_feet(rig, c, spread=0.006)
    blink_ch(c, rig, f, N, [12, 64, 71])
    return c


Z_WALK = (0.056, 0.60)          # short legs: short quick steps


def z_walk(rig, f, N):
    c = h_base(rig, f, N, cycles=1, amp=0.5)
    g = gait(rig, f, N, L=Z_WALK[0], lift=0.011, duty=Z_WALK[1], heel=12, toeoff=24)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    c["hips.ty"] = -0.003 + 0.0028 * math.cos(2 * ph - 0.4)
    c["hips.ry"] = 6 * math.sin(ph); c["chest.ry"] = -6 * math.sin(ph - 0.35); c["head.ry"] = 2 * math.sin(ph - 0.7)
    c["hips.rz"] = 4.0 * math.cos(ph); c["head.rz"] = 2.0 * math.cos(ph - 0.9)      # a waddle
    c["upperArmL.bend"] = 8 - 22 * math.sin(ph - 0.25); c["upperArmR.bend"] = 8 + 22 * math.sin(ph - 0.25)
    c["forearmL.bend"] = 30 - 12 * math.sin(ph - 1.0); c["forearmR.bend"] = 30 + 12 * math.sin(ph - 1.0)
    c["chest.rx"] -= 3
    blink_ch(c, rig, f, N, [20])
    return c


Z_RUN = (0.078, 0.38)


def z_run(rig, f, N):
    """a hurried little run: robe hitched up in both fists, elbows out, quick feet, bouncing"""
    c = h_base(rig, f, N, cycles=1, amp=0.3)
    g = gait(rig, f, N, L=Z_RUN[0], lift=0.020, duty=Z_RUN[1], heel=8, toeoff=30)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    c["hips.ty"] = 0.004 + 0.007 * abs(math.sin(ph)) - 0.010
    c["hips.rx"] = 8; c["spine.rx"] = 6; c["head.rx"] = -10
    c["hips.ry"] = 7 * math.sin(ph); c["chest.ry"] = -8 * math.sin(ph - 0.3); c["hips.rz"] = 3 * math.cos(ph)
    for side, sx in (("L", 1), ("R", -1)):          # fists at the hips holding the robe up
        arm_ik(c, side, V(0.050 * sx, 0.118 + 0.006 * math.sin(ph + (0 if side == "L" else math.pi)), 0.032),
               V(0.9 * sx, -0.2, -0.5), "root", 1.0)
        c[f"hand{side}.bend"] = 10; fingers(c, side, 85)
    blink_ch(c, rig, f, N, [6])
    return c


def z_wave(rig, f, N):
    c = h_base(rig, f, N, cycles=1, amp=0.6)
    hand_wave(c, rig, "R", f, N, 3, high=1.2)
    hand_wave(c, rig, "L", f, N, 3, high=0.8, w=K([(0, 0), (20, 1), (60, 1), (N, 0)], f, N, True))
    c["hips.ty"] = 0.004 * max(0.0, wave(f, N, 3))                                        # bouncing on his toes
    stand_feet(rig, c, spread=0.006, pitchL=10 * max(0.0, wave(f, N, 3)), pitchR=10 * max(0.0, wave(f, N, 3)))
    c["head.rz"] = 4 * wave(f, N, 1.5)
    blink_ch(c, rig, f, N, [30])
    return c


def z_amazed(rig, f, N):
    """standing: a jolt, eyes up, both hands to his cheeks, then up on his toes leaning toward the news"""
    c = h_base(rig, f, N, cycles=1, amp=0.4)
    k = kH(rig)
    j = ease_io((f - 2) / 8); t = ease_io((f - 20) / 14)
    for side, sx in (("L", 1), ("R", -1)):
        arm_ik(c, side, V(0.026 * sx, 0.000, 0.026), V(0.8 * sx, -0.6, 0.2), "head", j * (1 - 0.5 * t))
        c[f"hand{side}.bend"] = 20 * j; fingers(c, side, 10)
    c["chest.rx"] += -6 * j + 6 * t; c["spine.rx"] = -4 * j + 5 * t; c["head.rx"] = -8 * j
    c["hips.ty"] = 0.006 * t
    stand_feet(rig, c, spread=0.006, pitchL=18 * t, pitchR=18 * t)
    c["jaw.rx"] = 8 * j
    blink_ch(c, rig, f, N, [44], loop=False)
    return c


def z_count_coins(rig, f, N):
    """at the booth table (top 0.10, ~0.08 ahead): sliding coins one by one from the left hand pile to the right, a
    greedy giggle (shoulders bob) on every third coin, glancing left and right; loop"""
    c = h_base(rig, f, N, cycles=2, amp=0.6)
    T = 0.100
    cyc = (f % 30) / 30.0
    pick = V(0.030, T + 0.010 + 0.012 * bump(cyc * 30, 0, 12), 0.085)
    drop = V(-0.035, T + 0.010 + 0.014 * bump(cyc * 30, 12, 26), 0.080)
    pr = V(*(pick.lerp(drop, ease_io((cyc - 0.15) / 0.55))))
    arm_ik(c, "R", pr, V(-0.8, -0.5, -0.4), "root", 1.0); c["handR.bend"] = -10; fingers(c, "R", 55)
    arm_ik(c, "L", V(0.034, T + 0.008, 0.080), V(0.8, -0.5, -0.4), "root", 1.0); c["handL.bend"] = -6; fingers(c, "L", 30)
    gig = pulses(f, N, [(26, 1.0), (86, 1.0)], decay=3.0)
    c["shoulderL.raise"] += 4 * gig; c["shoulderR.raise"] += 4 * gig; c["jaw.rx"] = 5 * gig
    c["spine.rx"] = 10; c["chest.rx"] += 6; c["neck.rx"] = 10; c["head.rx"] = 6
    look_keys(c, [(0, 0), (30, 0), (38, -22), (48, -22), (56, 18), (66, 18), (74, 0), (N, 0)], f, N)
    stand_feet(rig, c, spread=0.005)
    blink_ch(c, rig, f, N, [18, 70])
    return c


def z_shoo(rig, f, N):
    """chin up, a dismissive back-hand flick twice ('Next!'), the other hand on the coins; one-shot"""
    c = h_base(rig, f, N, cycles=1, amp=0.5)
    up = ease_io(f / 8)
    c["neck.rx"] = -8 * up; c["head.rx"] = -10 * up; c["head.rz"] = 6 * up; c["chest.rx"] -= 4 * up
    fl = pulses(f, N, [(8, 1.0), (20, 1.0)], decay=3.0, loop=False)
    arm_ik(c, "R", V(-0.060 + 0.030 * fl, 0.150 + 0.010 * fl, 0.070), V(-0.9, -0.3, -0.3), "root", up)
    c["handR.bend"] = 40 * fl - 10; c["forearmR.twist"] = 60; fingers(c, "R", 10)
    arm_ik(c, "L", V(0.034, 0.108, 0.080), V(0.8, -0.5, -0.4), "root", 1.0); fingers(c, "L", 40)
    c["jaw.rx"] = 6 * bump(f, 4, 14) + 5 * bump(f, 16, 26)
    stand_feet(rig, c, spread=0.005)
    blink_ch(c, rig, f, N, [30], loop=False)
    return c


def z_lonely(rig, f, N):
    """alone behind his table: shoulders drop, a long sigh, he pushes the coin stack away a little, looks down,
    then glances after the neighbours; one-shot, holds"""
    c = h_base(rig, f, N, cycles=1, amp=1.2)
    s = ease_io((f - 6) / 30)
    c["shoulderL.raise"] -= 6 * s; c["shoulderR.raise"] -= 6 * s
    c["spine.rx"] = 8 * s; c["chest.rx"] += 6 * s; c["neck.rx"] = 10 * s; c["head.rx"] = 10 * s
    sig = bump(f, 10, 40)
    c["chest.rx"] -= 5 * sig; c["shoulderL.raise"] += 4 * sig; c["shoulderR.raise"] += 4 * sig
    push = bump(f, 40, 70)
    arm_ik(c, "R", V(-0.010, 0.108, 0.080 + 0.020 * push), V(-0.8, -0.5, -0.4), "root", ease_io((f - 34) / 8))
    fingers(c, "R", 30)
    look_keys(c, [(0, 0), (70, 0), (80, 30), (100, 30), (110, 0), (N, 0)], f, N, loop=False)
    stand_feet(rig, c, spread=0.004)
    blink_ch(c, rig, f, N, [20, 56], loop=False, base=1.0 + 2.0 * s)
    return c


def z_hop(rig, f, N):
    """trying to see over the crowd: hop, hop on tiptoe, craning left / right, hands on the people's shoulders
    (imagined), one hand flapping; loop, glides when given a `to`"""
    c = h_base(rig, f, N, cycles=1, amp=0.3)
    stand_feet(rig, c, spread=0.006)
    for a_, b_ in ((2, 13), (17, 28)):
        jump(c, rig, f, a_, b_, 0.030, crouch=0.010)
    side = 1 if f < N / 2 else -1
    c["neck.ry"] = 18 * side; c["head.ry"] = 14 * side; c["head.rx"] = -12; c["neck.rx"] = -10
    c["hips.rz"] = 4 * side
    arm_ik(c, "R", V(-0.060, 0.300, 0.040), V(-0.8, -0.6, 0.0), "root", 0.8)
    c["handR.twist"] = -40 * wave(f, N, 4); fingers(c, "R", 8)
    arm_ik(c, "L", V(0.050, 0.210, 0.060), V(0.8, -0.6, -0.2), "root", 0.7); fingers(c, "L", 20)
    c["jaw.rx"] = 6 * bump(f % 15, 0, 10)
    blink_ch(c, rig, f, N, [22])
    return c


def z_think(rig, f, N):
    """hand to chin, eyes up, tapping a finger... then a finger shoots up: 'I know!' (the tree)"""
    c = h_base(rig, f, N, cycles=1, amp=0.5)
    th = ease_io(f / 10) * (1 - ease_io((f - 44) / 6))
    arm_ik(c, "R", V(-0.004, -0.030, 0.034), V(-0.8, -0.6, 0.2), "head", th)
    fingers(c, "R", 50 + 20 * wave(f, 12, 1)); c["handR.bend"] = 10
    arm_ik(c, "L", V(-0.010, -0.034, 0.040), V(0.8, -0.6, 0.0), "chest", th)                # elbow cradled
    c["neck.rx"] = -6 * th; c["head.rx"] = -8 * th; c["head.rz"] = 8 * th
    aha = ease_io((f - 45) / 8)
    arm_ik(c, "R", V(-0.040, 0.330, 0.050), V(-0.8, -0.7, 0.0), "root", aha)
    fingers(c, "R", lerp(c.get("fingersR.curl", 22), 70, aha)); c["handR.bend"] = lerp(10, -30, aha)
    c["hips.ty"] = 0.010 * bump(f, 46, 62); c["chest.rx"] += -8 * aha; c["head.rx"] += -6 * aha
    stand_feet(rig, c, spread=0.005, pitchL=14 * bump(f, 46, 62), pitchR=14 * bump(f, 46, 62))
    blink_ch(c, rig, f, N, [20], loop=False)
    return c


def z_promise(rig, f, N):
    """standing tall for a small man: up on his toes, right hand on his heart, then both arms flung wide (giving
    half of everything away), a happy bounce; one-shot, holds"""
    c = h_base(rig, f, N, cycles=1, amp=0.6)
    up = ease_io(f / 10)
    c["hips.ty"] = 0.010 * up; c["chest.rx"] -= 6 * up; c["head.rx"] = -6 * up
    heart = ease_io(f / 8) * (1 - ease_io((f - 40) / 10))
    arm_ik(c, "R", V(0.016, 0.004, 0.040), V(-0.8, -0.6, -0.2), "chest", heart); fingers(c, "R", 15)
    wide = ease_io((f - 44) / 12)
    for side, sx in (("L", 1), ("R", -1)):
        c[f"upperArm{side}.raise"] = lerp(c[f"upperArm{side}.raise"], 55, wide)
        c[f"upperArm{side}.bend"] = lerp(c[f"upperArm{side}.bend"], 20, wide)
        c[f"forearm{side}.bend"] = lerp(c[f"forearm{side}.bend"], 10, wide)
        c[f"forearm{side}.twist"] = lerp(c.get(f"forearm{side}.twist", 0), -70 * sx, wide); fingers(c, side, lerp(22, 4, wide))
    bnc = pulses(f, N, [(58, 1.0), (70, 0.6)], decay=3.0, loop=False)
    c["hips.ty"] += 0.006 * bnc
    stand_feet(rig, c, spread=0.008, pitchL=20 * up, pitchR=20 * up)
    c["jaw.rx"] = 5 * wide
    blink_ch(c, rig, f, N, [30, 80], loop=False)
    return c


def z_give_back(rig, f, N):
    """dips both hands into the money pouch, scoops coins, and with a joyful little hop pours / tosses them into the
    hands of the person in front of him (0.10 ahead), then again; one-shot 2.4 s"""
    c = h_base(rig, f, N, cycles=1, amp=0.6)
    pouch = V(-0.040, 0.130, 0.050)
    out_ = V(0.0, 0.185, 0.105)
    for side, sx, off in (("L", 1, 0), ("R", -1, 6)):
        dip = bump(f - off, 0, 18) + bump(f - off, 36, 52)
        toss = bump(f - off, 16, 34) + bump(f - off, 50, 66)
        p = pouch + V(0.012 * sx, 0, 0)
        q = out_ + V(0.022 * sx, 0.020 * toss, 0)
        tgt = p.lerp(q, min(1.0, toss)) if toss > dip else p
        arm_ik(c, side, tgt, V(0.8 * sx, -0.5, -0.4), "root", max(dip, toss, 0.3))
        c[f"forearm{side}.twist"] = -70 * sx * toss; fingers(c, side, 60 * dip + 5 * toss)
    hop = pulses(f, N, [(20, 1.0), (54, 1.0)], decay=2.5, loop=False)
    c["hips.ty"] = 0.012 * hop; c["chest.rx"] += 6 * hop - 4
    stand_feet(rig, c, spread=0.006, pitchL=16 * hop, pitchR=16 * hop)
    c["jaw.rx"] = 8 * hop
    blink_ch(c, rig, f, N, [44], loop=False)
    return c


# ---------------------------------------------------------------------------------------------- ZACCHAEUS: the climb
CU_N = 186


def z_climb_up(rig, f, N):
    c = h_base(rig, f, N, cycles=1, amp=0.3)
    k = kH(rig)
    # ---------------------------------------------------------------- root path (climb space: facing the trunk)
    grip_y = FORK_L.y + 0.030                                     # on top of the fork (bark top ~0.216)
    hang = V(0.004, 0.068, 0.018)
    stand_fork = V(FORK_L.x, FORK_L.y + 0.026, FORK_L.z - 0.004)
    mount = TOP_L[2] + V(0.0, 0.0, 0.0)
    rootp = KV([(0, (0, 0, 0)), (8, (0, 0, 0.012)), (40, (0, 0, 0.012)), (46, (0, 0, 0.014)),
                (52, (0.004, 0.080, 0.026)), (56, tuple(hang)), (70, tuple(hang + V(0, 0.006, 0))),
                (84, tuple(hang + V(0, -0.004, 0))), (96, tuple(hang + V(0, 0.004, 0))),
                (110, (0.008, 0.140, 0.052)), (120, tuple(stand_fork)), (136, tuple(stand_fork)),
                (144, tuple(stand_fork.lerp(mount, 0.5) + V(0, 0.022, 0))), (152, tuple(mount)),
                (176, tuple(SEAT_L)), (186, tuple(SEAT_L))], f)
    # the scoot along the branch: three little lifts and the slip sag
    sc = sum(bump(f, a_, a_ + 7) for a_ in (154, 161, 177)) * 0.006
    slip = bump(f, 164, 178)
    bounce = 0.007 * math.sin(2 * math.pi * (f - 170) / 7) * math.exp(-(f - 170) / 6) if f > 170 else 0.0
    rootp = rootp + V(0, sc - 0.012 * slip + bounce, 0)
    yaw = K([(0, 0), (136, 0), (140, 30), (150, 120), (156, SEAT_YAW_L), (186, SEAT_YAW_L)], f)
    roll = K([(0, 0), (163, 0), (167, -30), (172, -24), (176, 6), (180, -2), (186, 0)], f)
    set_root(c, rootp, yaw=yaw, rz=roll)
    # ---------------------------------------------------------------- legs
    stand_w = 1 - ease_io((f - 44) / 6)
    if f < 50:
        stand_feet(rig, c, spread=0.006, fwdL=0.0, fwdR=0.004)
        if f < 12:                                                 # the skid: heels dig in, toes up
            c["footL.pitch"] = -16 * bump(f, 0, 12); c["footR.pitch"] = -20 * bump(f, 0, 12)
        cr = bump(f, 36, 50)
        c["hips.ty"] = c.get("hips.ty", 0.0) - 0.030 * cr
    elif f < 98:                                                   # scrabbling on the trunk
        for side, sx, ph0 in (("L", 1, 0.0), ("R", -1, 0.5)):
            u = ((f - 50) / 11.0 + ph0) % 1.0
            y = lerp(0.105, 0.025, u) if u < 0.75 else lerp(0.025, 0.105, (u - 0.75) / 0.25)
            foot_at(c, side, (0.020 * sx, y, TRUNK_FRONT_Z - 0.018), pitch=-40, pole=(0.3 * sx, 0, 1))
    elif f < 120:                                                  # right knee up on the fork, left leg kicks then follows
        t = ease_io((f - 98) / 10)
        foot_at(c, "R", V(-0.012, 0.070, 0.050).lerp(V(-0.012, FORK_L.y + 0.040, FORK_L.z - 0.020), t), pitch=-30,
                pole=(0, 0.3, 1))
        tl = ease_io((f - 110) / 10)
        kick = math.sin(2 * math.pi * (f - 98) / 6) * (1 - tl)
        foot_at(c, "L", V(0.022, 0.050 + 0.020 * kick, 0.040).lerp(V(0.020, FORK_L.y + 0.040, FORK_L.z - 0.010), tl),
                pitch=-20, pole=(0.3, 0, 1))
    elif f < 140:                                                  # standing on the fork (feet on the bark)
        foot_at(c, "L", (0.020, FORK_L.y + 0.040, FORK_L.z - 0.010), pitch=0)
        foot_at(c, "R", (-0.012, FORK_L.y + 0.040, FORK_L.z - 0.016), pitch=0)
    elif f < 152:                                                  # the leg swing over the branch
        t = ease_io((f - 140) / 12)
        foot_at(c, "L", V(0.020, FORK_L.y + 0.040, FORK_L.z - 0.010).lerp(b2r_back(c, (0.050, -0.085, 0.040)), t), pitch=-20)
        swing = bump(f, 140, 152)
        foot_at(c, "R", V(-0.012, FORK_L.y + 0.040, FORK_L.z - 0.016).lerp(b2r_back(c, (-0.050, -0.085, 0.040)), t)
                + V(0, 0.08 * swing, 0), pitch=-20)
    # ---------------------------------------------------------------- arms
    if f < 16:                                                     # windmill on the skid
        wm = bump(f, 0, 16)
        for side, sx, ph0 in (("L", 1, 0.0), ("R", -1, 0.5)):
            a_ = math.sin(2 * math.pi * (f / 8 + ph0))
            c[f"upperArm{side}.raise"] += 70 * wm * (0.6 + 0.4 * a_); c[f"upperArm{side}.bend"] += 50 * wm * a_
        c["spine.rx"] = -12 * wm; c["chest.rx"] += -6 * wm
    elif f < 36:                                                   # look up the tree, rub hands, a nod
        lk = bump(f, 14, 34)
        c["neck.rx"] = -14 * lk; c["head.rx"] = -18 * lk
        rub = ease_io((f - 22) / 4) * (1 - ease_io((f - 32) / 4))
        hands_clasped(c, rig, V(0.0, 0.150, 0.050) * k, wring=math.sin(2 * math.pi * f / 5), w=rub)
        c["head.rx"] += 8 * bump(f, 31, 36)
    elif f < 56:                                                   # crouch, arms swing back (handing over to the grab IK)
        cr = ease_io((f - 36) / 8) * (1 - ease_io((f - 43) / 12))
        for side in "LR":
            c[f"upperArm{side}.bend"] = lerp(c[f"upperArm{side}.bend"], -40, cr)
        c["spine.rx"] = 14 * cr; c["head.rx"] = -10 * cr
    if 44 <= f < 140:                                              # hands at the fork (grab at the top of the hop)
        g = ease_io((f - 43) / 12)
        if f < 120:
            hand_at(c, "L", (FORK_L.x + 0.022, grip_y, FORK_L.z - 0.012), (0.8, -0.4, -0.6), g)
            hand_at(c, "R", (FORK_L.x - 0.022, grip_y, FORK_L.z - 0.008), (-0.8, -0.4, -0.6), g)
        else:                                                      # standing on the fork: hands up on the two limbs
            t = ease_io((f - 120) / 8)
            hand_at(c, "L", V(FORK_L.x + 0.022, grip_y, FORK_L.z - 0.012).lerp(LIMB_L_L + V(-0.010, -0.030, -0.020), t),
                    (0.8, -0.6, -0.2))
            hand_at(c, "R", V(FORK_L.x - 0.022, grip_y, FORK_L.z - 0.008).lerp(LIMB_R_L + V(0.010, -0.030, -0.020), t),
                    (-0.8, -0.6, -0.2))
    if 140 <= f < 156:                                             # hands slide from the limbs to the branch: hoist
        t = ease_io((f - 140) / 7)
        hand_at(c, "L", (LIMB_L_L + V(-0.010, -0.030, -0.020)).lerp(TOP_L[2] + V(0.020, 0.004, 0.012), t), (0.8, -0.5, -0.3))
        hand_at(c, "R", (LIMB_R_L + V(0.010, -0.030, -0.020)).lerp(TOP_L[1] + V(-0.010, 0.004, 0.010), t), (-0.8, -0.5, -0.3))
    # scrabble body: strain, wriggle; pull-up wobble; balance on the fork
    if 50 <= f < 98:
        c["spine.rx"] = 18; c["chest.rx"] += 6; c["neck.rx"] = -18; c["head.rx"] = -10
        c["hips.rz"] = 8 * math.sin(2 * math.pi * f / 11); c["hips.ry"] = 6 * math.sin(2 * math.pi * f / 11 + 1)
        c["jaw.rx"] = 3 + 3 * math.sin(2 * math.pi * f / 7)
    if 98 <= f < 120:
        wob = math.sin(2 * math.pi * (f - 98) / 9) * math.exp(-(f - 98) / 12)
        c["spine.rx"] = 26 - 10 * ease_io((f - 108) / 12); c["chest.rx"] += 8
        c["hips.rz"] = 14 * wob; c["chest.rz"] = -10 * wob
    if 120 <= f < 140:
        bal = math.sin(2 * math.pi * (f - 120) / 10) * math.exp(-(f - 120) / 10)
        c["hips.rz"] = 8 * bal; c["chest.rz"] = -6 * bal; c["neck.rx"] = -10; c["head.rx"] = -8
    # ---------------------------------------------------------------- astride from the mount on (same as `peek` f0)
    if f >= 152:
        sitw = ease_io((f - 150) / 6)
        a = {}
        astride(rig, a, f, N, 2)
        if f < 186:
            # hand over hand along the branch ahead (the hands reach to the branch top 0.06 ahead and pull)
            for side, sx, ph0 in (("L", 1, 0.0), ("R", -1, 0.5)):
                u = ((f - 152) / 8.0 + ph0) % 1.0
                reach = 0.050 + 0.030 * (1 - u)
                a[f"ik.arm{side}"] = V(0.016 * sx, 0.014 + 0.010 * bump(u * 10, 0, 4), reach)
            if 162 <= f <= 180:                                    # the slip: clutch the branch, left leg flails up
                cl_ = bump(f, 162, 180)
                for side, sx in (("L", 1), ("R", -1)):
                    a[f"ik.arm{side}"] = Vector(a[f"ik.arm{side}"]).lerp(V(0.010 * sx, 0.006, 0.026), cl_)
                a["ik.legL"] = Vector(a["ik.legL"]).lerp(V(0.070, -0.010, 0.060), cl_)
                a["spine.rx"] = a.get("spine.rx", 0.0) + 18 * cl_; a["neck.rx"] = -10 * cl_
            w_ = ease_io((f - 176) / 10)
            for side in "LR":
                a[f"ik.arm{side}"] = Vector(a[f"ik.arm{side}"]).lerp(astride(rig, {}, 0, 60, 1)[f"ik.arm{side}"], w_)
        for kk, vv in a.items():
            if kk == "settle" or kk.startswith(("ik.", "ikw.", "ikspace.", "pole.", "foot", "hand", "fingers")) \
                    or kk in ("nofootfix",):
                if isinstance(vv, (int, float)) and not isinstance(vv, bool) and kk in c and not kk.startswith("ik"):
                    c[kk] = lerp(c[kk], vv, sitw)
                else:
                    c[kk] = vv
            elif isinstance(vv, (int, float)):
                c[kk] = lerp(c.get(kk, 0.0), vv, sitw)
        if f < 160:
            c["settle"] = ("hips", ["hips"], SEAT_HIPS, sitw)
    # the face: a wide-eyed look at the slip, a grin at the end; blinks
    c["jaw.rx"] = c.get("jaw.rx", 0.0) + 8 * bump(f, 164, 176) + 4 * bump(f, 178, 186)
    blink_ch(c, rig, f, N, [30, 126], loop=False)
    return c


def b2r_back(c, p_root):
    """an astride foot target (root space) as a point usable by foot_at (which converts base -> root)"""
    off = V(c.get("root.tx", 0.0), c.get("root.ty", 0.0), c.get("root.tz", 0.0))
    return off + to_d(root_R(c) @ to_bl(V(*p_root)))


def z_peek(rig, f, N):
    """astride on the branch: leans out, the right hand up parting the leaves above, peering toward the gate (his
    right), a delighted grin; ducks back, peers again; loop (frame 0 = the astride pose climb_up ends in)"""
    c = branch_base(rig, f, N, cycles=1)
    pk = K([(0, 0), (16, 0), (30, 1), (70, 1), (84, 0.3), (100, 1), (140, 1), (160, 0), (N, 0)], f, N, True)
    arm_ik(c, "R", V(-0.040, 0.175, 0.030), V(-0.8, -0.7, 0.0), "root", pk)
    c["handR.bend"] = lerp(14, -20, pk); fingers(c, "R", lerp(62, 8, pk))
    c["spine.rz"] = -8 * pk; c["chest.rz"] = -6 * pk
    c["neck.ry"] = -24 * pk; c["head.ry"] = -18 * pk; c["head.rx"] = -4 * pk
    c["jaw.rx"] = 3 * pk
    blink_ch(c, rig, f, N, [40, 118])
    return c


def z_branch_cower(rig, f, N):
    """Jesus stops right under him: he flattens himself along the branch, hugging it, peeking over it with one eye;
    one-shot, holds"""
    c = branch_base(rig, f, N)
    h = ease_io((f - 2) / 10)
    c["spine.rx"] = lerp(c["spine.rx"], 34, h); c["chest.rx"] = lerp(c["chest.rx"], 16, h)
    c["neck.rx"] = -26 * h; c["head.rx"] = -10 * h
    for side, sx in (("L", 1), ("R", -1)):
        arm_ik(c, side, V(0.020 * sx, 0.006, 0.070), V(0.9 * sx, -0.2, -0.3), "root", 1.0)
        c[f"ik.leg{side}"] = V(0.044 * sx, -0.060, 0.010)
    c["shoulderL.raise"] += 6 * h; c["shoulderR.raise"] += 6 * h
    c["hips.ty"] = c.get("hips.ty", 0.0)
    blink_ch(c, rig, f, N, [20, 50], loop=False)
    return c


def z_branch_amazed(rig, f, N):
    """'He knows my name!': sits bolt upright, both hands to his cheeks, then points at himself ('me?'), then both
    fists up with joy, bouncing on the branch; one-shot, holds the joy"""
    c = branch_base(rig, f, N)
    up = ease_io(f / 6)
    c["spine.rx"] -= 6 * up; c["chest.rx"] -= 8 * up
    ch_ = ease_io((f - 2) / 6) * (1 - ease_io((f - 26) / 6))
    me = ease_io((f - 30) / 6) * (1 - ease_io((f - 50) / 6))
    joy = ease_io((f - 54) / 8)
    for side, sx in (("L", 1), ("R", -1)):
        arm_ik(c, side, V(0.026 * sx, 0.000, 0.026), V(0.8 * sx, -0.6, 0.2), "head", ch_)
    arm_ik2(c, "R", V(-0.004, -0.010, 0.040), V(-0.8, -0.6, -0.2), "chest", me)
    if joy > 0:
        for side, sx in (("L", 1), ("R", -1)):
            arm_ik(c, side, V(0.060 * sx, 0.185, 0.020), V(0.8 * sx, -0.6, 0.0), "root", joy); fingers(c, side, 80)
    bnc = sum(bump(f, a_, a_ + 8) for a_ in (58, 66, 74))
    c["hips.ty"] = c.get("hips.ty", 0.0) + 0.010 * bnc
    c["jaw.rx"] = 8 * ch_ + 6 * joy
    blink_ch(c, rig, f, N, [44], loop=False)
    return c


CD_N = 96


def z_climb_down(rig, f, N):
    """from the branch to the street (branch space, base at the seat facing the viewer): excited bouncing, a turn to
    face the street, sliding off to hang by his hands, a bicycle kick, the drop and a squash-bounce landing, dusting
    off his robe, a turn to Jesus with a beam; ends in the idle start pose at LAND (root offset LAND_S, yaw toward
    Jesus)"""
    c = h_base(rig, f, N, cycles=1, amp=0.4)
    hang = V(0.0, -0.300, 0.004)
    rootp = KV([(0, (0, 0, 0)), (14, (0, 0, 0)), (24, (0.0, 0.004, 0.006)), (32, tuple(hang + V(0, 0.040, 0))),
                (38, tuple(hang)), (44, tuple(hang)), (50, tuple(LAND_S + V(0, -0.000, 0))), (96, tuple(LAND_S))], f)
    hop = bump(f, 56, 64) * 0.022
    rootp = rootp + V(0, hop, 0)
    yaw = K([(0, SEAT_YAW), (16, SEAT_YAW), (26, 0.0), (74, 0.0), (86, TO_JESUS_YAW), (96, TO_JESUS_YAW)], f)
    set_root(c, rootp, yaw=yaw)
    top_y = 0.0                                                   # the branch top at the seat (base y)
    if f < 26:
        a = {}
        astride(rig, a, f, 40, 2)
        bnc = sum(bump(f, a_, a_ + 6) for a_ in (0, 6, 12))
        for kk, vv in a.items():
            c[kk] = vv if not isinstance(vv, (int, float)) or isinstance(vv, bool) else (c.get(kk, 0.0) + vv if kk.endswith((".rx", ".ry", ".rz")) else vv)
        c["hips.ty"] = c.get("hips.ty", 0.0) + 0.008 * bnc
        c["neck.ry"] = 20; c["head.ry"] = 14; c["head.rx"] = 8          # looking down at Jesus
    elif f < 50:                                                  # slide off, hang, kick, let go
        hg = ease_io((f - 26) / 8)
        let = ease_io((f - 42) / 6)
        for side, sx in (("L", 1), ("R", -1)):
            c[f"upperArm{side}.raise"] = lerp(c[f"upperArm{side}.raise"], 120, let)     # fling the arms up as he drops
            if f < 48:
                hand_at(c, side, (0.016 * sx, top_y + 0.004, 0.0), (0.8 * sx, -0.5, -0.3), 1.0 - let, curl=lerp(80, 10, let))
            u = ((f - 30) / 8.0 + (0.5 if side == "R" else 0.0)) % 1.0
            kick = bump(f, 31, 45)
            hangf = V(0.026 * sx, 0.020 + 0.028 * math.sin(2 * math.pi * u) * kick, 0.012 + 0.026 * math.cos(2 * math.pi * u) * kick)
            seat_f = V(0.050 * sx, -0.085, 0.040)
            c[f"ik.leg{side}"] = seat_f.lerp(hangf, hg) if f < 44 else V(0.020 * sx, 0.016, 0.004)
            c[f"foot{side}.pitch"] = lerp(-28, 10, hg)
        c["spine.rx"] = -4 * hg; c["head.rx"] = 10 * hg
        c["nofootfix"] = 1
        if f < 34:
            c["settle"] = ("hips", ["hips"], SEAT_HIPS, 1 - hg)
    else:                                                         # landed: squash, bounce, dust off, turn, beam
        sq = pulses(f, N, [(50, 1.0), (64, 0.5)], decay=3.0, loop=False)
        stand_feet(rig, c, spread=0.008)
        c["hips.ty"] = c.get("hips.ty", 0.0) - 0.034 * sq
        c["spine.rx"] = 14 * sq; c["chest.rx"] += 6 * sq
        fall = 1 - ease_io((f - 50) / 8)
        for side in "LR":
            c[f"upperArm{side}.raise"] = lerp(c[f"upperArm{side}.raise"] + 40 * sq, 120, fall)
        dust = bump(f, 64, 80)
        for side, sx, ph0 in (("L", 1, 0.0), ("R", -1, 0.5)):
            u = ((f - 64) / 6.0 + ph0) % 1.0
            arm_ik(c, side, V(0.030 * sx, lerp(0.110, 0.060, u), 0.050), V(0.8 * sx, -0.5, -0.5), "root", dust)
            fingers(c, side, 10)
        c["spine.rx"] += 16 * dust; c["neck.rx"] = 10 * dust
        beam = ease_io((f - 80) / 10)
        end = z_idle(rig, 0, 120)
        for kk, vv in end.items():
            if kk in ("settle",):
                continue
            if isinstance(vv, (int, float)) and not isinstance(vv, bool) and not kk.startswith("root."):
                c[kk] = lerp(c.get(kk, 0.0), vv, ease_io((f - 86) / 10))
            elif not kk.startswith("root.") and f >= 91:
                c[kk] = vv
        c["jaw.rx"] = c.get("jaw.rx", 0.0) + 6 * beam * (1 - ease_io((f - 90) / 6))
    c["nofootfix"] = 1                  # the kit's foot fix measures in armature space: the root is 0.365 below the base
    blink_ch(c, rig, f, N, [20, 70], loop=False)
    return c


# ---------------------------------------------------------------------------------------------- JESUS (new)
def jesus_look_up(rig, f, N):
    """stops under the tree, looks up into the branches (neck first, then head, chin high), a slow smile; the right
    hand comes up shading nothing, just open toward the branch; loop after the look"""
    c = h_base(rig, f, N, cycles=1, amp=0.6)
    up = ease_io(f / 18); upl = ease_io((f - 4) / 18)
    c["spine.rx"] = -3 * up; c["chest.rx"] += -6 * up; c["neck.rx"] = -18 * up; c["head.rx"] = -2 - 20 * upl
    c["head.rz"] = 4 * upl * wave(f, N, 1)
    palm_up(c, "R", 0.5 * ease_io((f - 20) / 14))
    stand_feet(rig, c, spread=0.004)
    blink_ch(c, rig, f, N, [10, 50])
    return c


def jesus_call_up(rig, f, N):
    """calling up into the tree ('Zacchaeus, hurry and come down!'): head up, warm, the right hand beckons twice
    (palm up, fingers curling in), then the left hand opens toward his own house; talking jaw; loop"""
    c = h_base(rig, f, N, cycles=2, amp=0.6)
    c["spine.rx"] = -3; c["chest.rx"] += -6; c["neck.rx"] = -16; c["head.rx"] = -18
    beats = talk_jaw(c, f, N, 41, amp=(5, 12))
    bt = beat_curve(beats, f, N, width=9)
    c["head.rx"] += 2.5 * bt
    bk = K([(0, 0.4), (10, 1.0), (50, 1.0), (60, 0.4), (96, 0.4)], f, N, True)
    palm_up(c, "R", 0.9 * bk)
    c["upperArmR.raise"] += 18 * bk; c["upperArmR.bend"] += 14 * bk
    curl = 0.5 + 0.5 * math.sin(2 * math.pi * f / 16)
    fingers(c, "R", lerp(10, 70, curl * bk)); c["handR.bend"] = -20 + 30 * curl * bk
    hm = K([(0, 0), (56, 0), (66, 1), (86, 1), (96, 0)], f, N, True)
    palm_up(c, "L", 0.7 * hm)
    stand_feet(rig, c, spread=0.004)
    blink_ch(c, rig, f, N, [30, 80])
    return c


# ---------------------------------------------------------------------------------------------- SELLERS (new)
def s_refuse(rig, f, N):
    """'No way!': arms folded tight, a huff, the shoulder turned, chin up and away; one-shot, holds"""
    c = h_base(rig, f, N, cycles=1, amp=0.4)
    fo = ease_io(f / 8)
    folded_arms(c, rig, fo)
    c["chest.ry"] = -18 * fo; c["spine.ry"] = -8 * fo; c["neck.ry"] = -16 * fo; c["head.ry"] = -10 * fo
    c["head.rx"] = -8 * fo; c["head.rz"] = 6 * fo
    huff = bump(f, 6, 18)
    c["shoulderL.raise"] += 6 * huff; c["shoulderR.raise"] += 6 * huff
    stand_feet(rig, c, spread=0.008)
    c["eyelids.sy"] = 1.0
    return c


# ---------------------------------------------------------------------------------------------- registration
NOTES = {
    "climb_up": "THE CLIMB (6.2 s, root motion): skid stop with windmilling arms, a look up and a hand rub, crouch, a hop "
                "to the fork (hands on the bark), legs scrabbling on the trunk, a pull-up with a wobble, standing on the "
                "fork, a hoist onto the branch with a leg swing, a hand-over-hand shimmy, a near-slip roll and a branch "
                "bounce, settling astride. Starts at TREE_FOOT facing the tree; ends with the root at the seat "
                "(offset %s, yaw %.1f): snap the base to TREE_BRANCH, y BRANCH_Y, face viewer, blend 0, clip peek"
                % (tuple(round(v, 3) for v in SEAT_L), SEAT_YAW_L),
    "climb_down": "from the branch to LAND (3.2 s, root motion %s, yaw -> %.1f): bounce, turn, slide off and hang, "
                  "bicycle kick, drop, squash-bounce landing, dust off, a beam at Jesus; ends in the idle f0 pose: snap "
                  "the base to LAND facing jesus with idle, blend 0" % (tuple(round(v, 3) for v in LAND_S), TO_JESUS_YAW),
}
add_clip("zacchaeus", "idle", 120, True, z_idle, notes="hands on hips, chest out, weight shifts, looking round")
add_clip("zacchaeus", "walk", 30, True, z_walk, speed=Z_WALK, markers={"contactL": 0, "contactR": 15},
         notes="short quick steps with a little waddle")
add_clip("zacchaeus", "run", 18, True, z_run, speed=Z_RUN, markers={"contactL": 0, "contactR": 9},
         notes="hurried run, robe hitched up in his fists")
add_clip("zacchaeus", "wave", 60, True, z_wave, notes="both hands waving, bouncing on his toes")
add_clip("zacchaeus", "amazed", 60, False, z_amazed, markers={"jolt": 4},
         notes="a jolt, hands to his cheeks, up on his toes leaning toward the news")
add_clip("zacchaeus", "count_coins", 120, True, z_count_coins, notes="sliding coins one by one at the booth table")
add_clip("zacchaeus", "shoo", 40, False, z_shoo, markers={"flick1": 8, "flick2": 20}, notes="chin up, back-hand flicks")
add_clip("zacchaeus", "lonely", 120, False, z_lonely, notes="alone behind his table: a sigh, the coins pushed away")
add_clip("zacchaeus", "hop", 30, True, z_hop, markers={"hop1": 2, "hop2": 17}, notes="hopping to see over the crowd")
add_clip("zacchaeus", "think", 70, False, z_think, markers={"aha": 48}, notes="hand to chin... finger up: 'I know!'")
add_clip("zacchaeus", "climb_up", CU_N, False, z_climb_up, notes=NOTES["climb_up"], root_motion="climb to the seat",
         markers={"skid": 4, "hop": 48, "scrabble": 60, "pullUp": 100, "onFork": 122, "mount": 146, "slip": 166,
                  "seated": 186})
add_clip("zacchaeus", "peek", 180, True, z_peek, seated=True,
         notes="astride on the branch, parting the leaves, peering toward the gate, grinning")
add_clip("zacchaeus", "branch_cower", 40, False, z_branch_cower, seated=True, notes="hugging the branch, peeking over it")
add_clip("zacchaeus", "branch_amazed", 90, False, z_branch_amazed, seated=True, markers={"me": 34, "joy": 58},
         notes="hands to cheeks, 'me?', fists up with joy, bouncing on the branch")
add_clip("zacchaeus", "climb_down", CD_N, False, z_climb_down, notes=NOTES["climb_down"], root_motion="drop to LAND",
         markers={"hang": 34, "drop": 44, "land": 50, "dust": 66, "beam": 86})
add_clip("zacchaeus", "promise", 90, False, z_promise, markers={"wide": 50}, notes="hand on heart, arms flung wide")
add_clip("zacchaeus", "give_back", 72, False, z_give_back, markers={"toss1": 24, "toss2": 58},
         notes="scoops coins from his pouch and tosses them into the hands in front, twice, hopping")
for _nm in ("talk", "laugh", "cheer"):
    CLIPS.append(_ls[("zacchaeus", _nm)])
CLIPS.append(_ls[("jesus", "idle")]); CLIPS.append(_ls[("jesus", "talk")]); CLIPS.append(_ls[("jesus", "walk")])
CLIPS.append(_ls[("jesus", "laugh")]); CLIPS.append(_ls[("jesus", "wave")])
reuse("jesus", "jesus_teach")
add_clip("jesus", "look_up", 60, False, jesus_look_up, notes="looking up into the branches with a slow smile")
add_clip("jesus", "call_up", 96, True, jesus_call_up, notes="calling up into the tree, beckoning")
for _s in ("seller1", "seller2"):
    CLIPS.append(_ls[(_s, "idle")]); CLIPS.append(_ls[(_s, "walk")])
    add_clip(_s, "argue", 48, True, s_shout, markers={"cry": 8}, notes="The King Who Serves s_shout (hawking) as 'argue'")
    add_clip(_s, "amazed", 40, False, s_shock, markers={"jump": 4, "land": 16}, notes="The King Who Serves s_shock")
    add_clip(_s, "talk", 96, True, d_talk, notes="The King Who Serves disciple talk")
    add_clip(_s, "cheer", 40, True, cheer_fn, markers={"bounce": 10}, notes="The King Who Serves cheer")
    add_clip(_s, "refuse", 40, False, s_refuse, notes="arms folded, a huff, turning away")
    reuse(_s, "friend1_wave", name="wave", phase=FV[_s]["ph"])
    reuse(_s, "peter_laugh", name="laugh", phase=FV[_s]["ph"], props=[])
for _cl in CLIPS:                    # the zacchaeus pack's d_talk / cheer for the sellers: their own phase
    pass


def contract_clips():
    return {ch: list(v) for ch, v in CLIP_LIST.items()}


def ride_check():
    return {"note": "no donkey in this pack"}


def ride_travel(travel):
    return []


def kneel_check():
    return {"note": "no kneel pair in this pack"}


# ---------------------------------------------------------------------------------------------- renders on jericho
CAM_VIEW = {"zacchaeus_climb_up": "wright", "zacchaeus_climb_down": "wfront", "zacchaeus_peek": "wfront",
            "zacchaeus_branch_cower": "wfront", "zacchaeus_branch_amazed": "wfront"}
CAM_DIST = {"zacchaeus_climb_up": 2.6, "zacchaeus_climb_down": 2.6, "zacchaeus_peek": 1.6,
            "zacchaeus_branch_cower": 1.6, "zacchaeus_branch_amazed": 1.6}
CAM_H = {"zacchaeus_climb_up": 0.60, "zacchaeus_climb_down": 0.60}
CAM_DY = {"zacchaeus_climb_down": -0.20}
CUR = [""]
_ls_mark_cam = mark_cam


def mark_cam(cam, rig, mark, view, dist_k, H=None):
    H = H or (float(os.environ.get("ZC_PROBE_H", "0")) or None)
    if view.startswith("w"):                     # world-fixed views (the phone's side of the page)
        x, z, yaw0, y = mark
        H = H or rig.H
        yaw = {"wfront": 0, "wphone": 15, "wright": 70, "wleft": -55}[view]
        tg = V(x, y + H * 0.45 + float(os.environ.get("ZC_PROBE_DY", "0")) + CAM_DY.get(rig.ch + "_" + CUR[0], 0.0), z)
        dist = H * dist_k * 0.8
        hgt = tg.y + H * (0.9 if view == "wphone" else 0.25)
        a_ = math.radians(yaw)
        look(cam, tg, V(tg.x + math.sin(a_) * dist, hgt, tg.z + math.cos(a_) * dist))
        return
    if H:
        x, z, yaw0, y = mark
        yaw = {"front": 0, "q3": 32, "side": 90, "back": 180, "q3l": -32, "lside": -90, "top": 25, "low": 25,
               "phone": 15}[view] + yaw0
        tg = V(x, y + H * 0.45, z)
        dist = H * dist_k * 0.8
        hgt = tg.y + H * (0.15 if view not in ("top", "phone") else (1.2 if view == "top" else 0.9))
        a_ = math.radians(yaw)
        look(cam, tg, V(tg.x + math.sin(a_) * dist, hgt, tg.z + math.cos(a_) * dist))
        return
    _ls_mark_cam(cam, rig, mark, view, dist_k, H)


BRANCH_CLIPS = ("peek", "branch_cower", "branch_amazed", "climb_down")


def stage_of(cl):
    """Where a clip is shown in renders: (x, z, yaw, base y) on the jericho set."""
    n, ch = cl.name, cl.ch
    CUR[0] = n
    if n == "climb_up":
        return (TREE_FOOT[0], TREE_FOOT[1], 180.0, 0.0)
    if n in BRANCH_CLIPS:
        return (SEAT_W[0], SEAT_W[1], 0.0, BRANCH_Y)
    if n in ("count_coins", "shoo", "lonely"):
        return (-0.42, 0.03, 0.0, 0.0)
    if ch == "jesus" and n in ("look_up", "call_up"):
        return (JESUS_UNDER[0], JESUS_UNDER[1], yaw_to(JESUS_UNDER, SEAT_W), 0.0)
    return (0.02, 0.13, 0.0, 0.0)


def want_set(cl, mark):
    return cl.name in ("climb_up",) + BRANCH_CLIPS or (cl.ch == "jesus" and cl.name in ("look_up", "call_up")) \
        or cl.name in ("count_coins", "shoo", "lonely")


DIST_K.update({ch: 1.35 for ch in CHARS})
_ZC_MODES[MODE]()
