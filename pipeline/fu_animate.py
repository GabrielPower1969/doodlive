"""Three Friends in the Fire (story pack `furnace`): skeletal animation of shadrach, meshach, abednego and the king
(docs/furnace/CONTRACT.md §4). gabriel (the angel in the fire) keeps pack #0's clips (his GLB is
`pipeline/fu_characters.py gabriel`); his clips are merged into anim/clips.json as nativity does it.

The David way: the four are David's body (pipeline/fu_characters.py), so their motion is made with David & Goliath's
animation machinery. This script runs `pipeline/nt_animate.py` (The First Christmas, which runs dg_animate.py) in its
own namespace with literal patches applied in memory (asserted; neither file is edited): the pack constants, no
Nativity clip registrations, and the dispatch (gabriel's clip merge kept). Reused from nt as is: base / idle / walk /
talk / cheer / wave_hi / point / arms_ik and dg's channels, two-bone IK legs with heel / ball / toe contact, the gait,
one key per frame. New here (jb_animate.py's method): stand_firm, point_up, shake_head, amazed, praise, sniff (the
friends); proud, angry, shocked, call (the king). Translations scale with each character's k (rig.H / 0.30).

    python3 pipeline/fu_animate.py build      # actions + assets/furnace/anim/<cast>.glb + anim/clips.json (+ gabriel)
    python3 pipeline/fu_animate.py probe      # $FU_WORK/anim/probe.png: key poses of every clip (workbench renders)
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT_ANIM_PATH = os.path.join(HERE, "nt_animate.py")


def fu_locked(fn, *a):
    """one Blender at a time for this pack (a mutex directory shared with fu_characters.py / fu_dura.py runs)"""
    lock = os.environ.get("FU_BLENDER_LOCK", "/tmp/furnace_work/blender.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    while True:
        try:
            os.mkdir(lock); break
        except FileExistsError:
            time.sleep(10)
    try:
        return fn(*a)
    finally:
        os.rmdir(lock)


PATCHES = [   # (old, new, expected count) applied to the nt_animate.py source before it runs here
    ('SID = "nativity"', 'SID = "furnace"', 1),
    ('NT_WORK = os.path.join(os.environ.get("NT_WORK", "/tmp/nativity_work"), "anim")',
     'NT_WORK = os.path.join(os.environ.get("FU_WORK", "/tmp/furnace_work"), "anim")', 1),
    ('NT_CHARS = ("mary", "joseph", "shepherd", "magus", "baby")',
     'NT_CHARS = ("shadrach", "meshach", "abednego", "king")', 1),
    ('NT_H = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "baby": 0.148}',
     'NT_H = {"shadrach": 0.300, "meshach": 0.306, "abednego": 0.294, "king": 0.324}', 1),
    ('            run_blender("build"); merge_gabriel_clips()',
     '            fu_locked(run_blender, "build"); merge_gabriel_clips()', 1),
    ('            run_blender("probe"); compose_probe()', '            fu_locked(run_blender, "probe"); compose_probe()', 1),
    ('keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_",',
     'keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_", "FU_",', 1),
    # the king's gold staff (2026-12-02 remodel): nt's shepherd-staff machinery, extended to the king
    ('FISTS = {"shepherd": ("R",), "magus": ("L",)}', 'FISTS = {"shepherd": ("R",), "magus": ("L",), "king": ("R",)}', 1),
    ('    if rig.ch == "shepherd":           # right fist holds the staff out at the side',
     '    if rig.ch in ("shepherd", "king"):           # right fist holds the staff out at the side', 1),
    ('    if rig.ch != "shepherd":\n        c["upperArmR.bend"] = 6 + 22',
     '    if rig.ch not in ("shepherd", "king"):\n        c["upperArmR.bend"] = 6 + 22', 1),
    ('    if rig.ch != "shepherd":\n        c["upperArmR.raise"] = 120 + 8 * bounce',
     '    if rig.ch not in ("shepherd", "king"):\n        c["upperArmR.raise"] = 120 + 8 * bounce', 1),
    ('        if rig.ch == "shepherd" and "staff" in rig.names:',
     '        if rig.ch in ("shepherd", "king") and "staff" in rig.names:', 1),
    ('\nargv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []\n'
     '{"build": mode_build, "probe": mode_probe}[argv_[0] if argv_ else "build"]()', '\n', 1),
]


def patched_source():
    src = open(NT_ANIM_PATH, encoding="utf-8").read()
    a = src.find('for ch in ("mary", "joseph", "shepherd", "magus"):\n    mk(ch, "idle"')
    b = src.find('\n\ndef contract_clips():')
    assert a > 0 and b > a, "nt_animate.py changed: the clip registration block moved"
    src = src[:a] + src[b:]                                       # Nativity's clips are not ours
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"nt_animate.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


__file__ = os.path.abspath(__file__)          # nt's run_blender re-runs THIS file inside Blender
exec(compile(patched_source(), NT_ANIM_PATH, "exec"), globals())   # outside Blender this dispatches and exits


# =============================================================================================== Blender: the clips
def stand_firm(rig, f, N):
    """Standing tall and calm: hands clasped in front of the belt, chin a little up, a slow steady breath (the
    friends do not bow, S03 / S05)."""
    c = base(rig, f, N)
    s = s_(rig)
    b = wave(f, N, 1)
    arms_ik(c, "L", V(0.004 * s, -0.050 * s, 0.040 * s), V(0.8, -1.0, -0.2))
    arms_ik(c, "R", V(-0.004 * s, -0.046 * s, 0.044 * s), V(-0.8, -1.0, -0.2))
    open_hand(c, "L", curl=30, tips=36, thumb=10); open_hand(c, "R", curl=24, tips=30, thumb=10)
    c["chest.rx"] = -4; c["spine.rx"] = -2; c["head.rx"] = -6 + 1.5 * b; c["neck.rx"] = -2
    stand_feet(rig, c, spread=0.004 * s)
    return c


def point_up(rig, f, N):
    """Talking with the right hand lifted, pointing up to heaven; the left hand on the chest (S03, S05, S09)."""
    c = base(rig, f, N)
    s = s_(rig)
    beat = K([(0, 0), (8, 1), (18, 0.3), (26, 1), (36, 0)], f, N, True)
    arms_ik(c, "R", V(-0.040 * s, (0.118 + 0.006 * beat) * s, 0.030 * s), V(-1.0, -0.4, -0.3))
    open_hand(c, "R", curl=6, tips=6, thumb=10)
    c["handR.bend"] = -10 - 6 * beat
    arms_ik(c, "L", V(0.012 * s, 0.006 * s, 0.040 * s), V(0.8, -1.0, -0.3))
    open_hand(c, "L", curl=14, tips=18, thumb=6)
    c["head.rx"] = -8 - 4 * beat; c["head.ry"] = 6 * wave(f, N, 1); c["chest.rx"] = -2
    stand_feet(rig, c, spread=0.003 * s)
    return c


def shake_head(rig, f, N):
    """A polite "no": one hand on the heart, the other open low at the side, the head shaking gently (S03, S05)."""
    c = base(rig, f, N)
    s = s_(rig)
    sh = math.sin(2 * math.pi * f / N * 2)
    arms_ik(c, "R", V(-0.012 * s, 0.006 * s, 0.040 * s), V(-0.8, -1.0, -0.3))
    open_hand(c, "R", curl=14, tips=18, thumb=6)
    arms_ik(c, "L", V(0.060 * s, -0.050 * s, 0.040 * s), V(0.9, -1.0, -0.2))
    open_hand(c, "L", curl=6, tips=6, thumb=4)
    c["handL.bend"] = -20
    c["head.ry"] = 12 * sh; c["neck.ry"] = 4 * sh; c["head.rx"] = 2
    stand_feet(rig, c, spread=0.003 * s)
    return c


def amazed(rig, f, N):
    """(jb_animate.py) Standing in wonder, turning slowly to look round (S07: the angel in the fire)."""
    c = base(rig, f, N)
    s = s_(rig)
    turn = math.sin(2 * math.pi * f / N)
    c["chest.ry"] = 10 * turn; c["neck.ry"] = 8 * turn; c["head.ry"] = 14 * math.sin(2 * math.pi * f / N - 0.4)
    c["head.rx"] = -10 + 3 * wave(f, N, 2); c["spine.rx"] = -4
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.056 * s, -0.026 * s, 0.040 * s), V(sx * 1.0, -1.0, -0.2))
        open_hand(c, side, curl=8, tips=8, thumb=0)
        c[f"hand{side}.bend"] = -12
    c["jaw.rx"] = 6
    stand_feet(rig, c, spread=0.003 * s)
    return c


def praise(rig, f, N):
    """(jb_animate.py) Standing, both hands lifted to the sky, face up (S07 in the fire; the king in S10)."""
    c = base(rig, f, N)
    s = s_(rig)
    b = wave(f, N, 1)
    for side in "LR":
        c[f"upperArm{side}.raise"] = 128 + 5 * b; c[f"upperArm{side}.bend"] = 18
        c[f"forearm{side}.bend"] = 16 + 4 * b; c[f"hand{side}.bend"] = -20
        open_hand(c, side, curl=6, tips=6, thumb=4)
    c["head.rx"] = -16 + 2 * b; c["neck.rx"] = -6; c["chest.rx"] = -4
    c["jaw.rx"] = 5 + 3 * b
    tr(c, "hips.tx", 0.002 * wave(f, N, 1, 0.25), rig)
    stand_feet(rig, c, spread=0.002 * s)
    return c


def sniff(rig, f, N):
    """Comic: lifts his sleeve to his nose, sniffs (head dips, shoulders up), then looks up with a grin (S09)."""
    c = base(rig, f, N)
    s = s_(rig)
    up = K([(0, 0), (10, 1), (40, 1), (52, 0), (72, 0)], f, N, True)
    sn = K([(0, 0), (14, 0), (18, 1), (22, 0), (26, 1), (30, 0), (34, 1), (38, 0), (72, 0)], f, N, True)
    arms_ik(c, "R", V((-0.014 + 0.010 * (1 - up)) * s, lerp(-0.040, 0.050, up) * s, lerp(0.030, 0.050, up) * s),
            V(-1.0, -0.6, -0.2))
    open_hand(c, "R", curl=30, tips=36, thumb=8)
    c["forearmR.twist"] = 40 * up
    arms_ik(c, "L", V(0.050 * s, -0.050 * s, 0.030 * s), V(0.9, -1.0, -0.2))
    open_hand(c, "L", curl=10, tips=10, thumb=4)
    c["head.rx"] = 12 * up + 3 * sn - 8 * (1 - up); c["head.ry"] = -10 * up
    c["shoulderL.raise"] = 3 * sn; c["shoulderR.raise"] = 3 * sn
    c["jaw.rx"] = 6 * (1 - up)
    stand_feet(rig, c, spread=0.003 * s)
    return c


def proud(rig, f, N):
    """The king, pleased with himself: fists on his hips, elbows out, chest out, chin up, a slow sway (S01-S02)."""
    c = base(rig, f, N)
    s = s_(rig)
    b = wave(f, N, 1)
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.036 * s, -0.060 * s, 0.006 * s), V(sx * 1.0, 0.2, -0.6))
        open_hand(c, side, curl=70, tips=80, thumb=30)
    c["chest.rx"] = -7; c["spine.rx"] = -3; c["head.rx"] = -9 + 2 * b; c["head.ry"] = 8 * wave(f, N, 1, 0.3)
    tr(c, "hips.tx", 0.003 * b, rig)
    stand_feet(rig, c, spread=0.006 * s)
    return c


def angry(rig, f, N):
    """The king in a (comic) temper: fists shaking in front, a stamp of the right foot, head shaking (S04, S06)."""
    c = base(rig, f, N)
    s = s_(rig)
    ph = 2 * math.pi * f / N
    st = K([(0, 0), (6, 1), (10, 0), (30, 0), (36, 1), (40, 0), (60, 0)], f, N, True)
    shake = math.sin(ph * 6)
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.030 * s, (0.020 + 0.006 * shake * sx) * s, 0.050 * s), V(sx * 1.0, -1.0, -0.2))
        open_hand(c, side, curl=80, tips=90, thumb=40)
    tr(c, "hips.ty", -0.004 * st, rig)
    c["spine.rx"] = 6; c["chest.rx"] = 4; c["head.rx"] = 6; c["head.ry"] = 10 * math.sin(ph * 2)
    c["jaw.rx"] = 6 * abs(math.sin(ph * 4))
    stand_feet(rig, c, spread=0.006 * s, liftR=0.012 * s * K([(0, 0), (3, 1), (6, 0), (33, 0), (36, 0), (60, 0)], f, N, True))
    return c


def shocked(rig, f, N):
    """(jb_animate.py) One-shot (holds): jumps back, both hands up beside the shoulders, palms out (S07)."""
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig)
    t = smooth(f / 9)
    hop = math.sin(math.pi * min(1.0, f / 10))
    tr(c, "hips.tz", -0.016 * t, rig); tr(c, "hips.ty", 0.010 * hop - 0.003 * t, rig)
    c["spine.rx"] = -8 * t; c["head.rx"] = -10 * t; c["neck.rx"] = -4 * t
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.050 * s, 0.040 * s, 0.030 * s), V(sx * 1.0, -1.0, -0.4), w=t)
        open_hand(c, side, curl=lerp(18, 0, t), tips=lerp(24, 0, t), thumb=-6 * t)
        c[f"hand{side}.bend"] = -30 * t
    stand_feet(rig, c, spread=0.003 * s, fwdL=-0.016 * s * t, fwdR=0.002 * s * t)
    c["jaw.rx"] = 9 * smooth(f / 6)
    return c


def call(rig, f, N):
    """The king calls them out: the right arm reaches forward and beckons (hand waves toward himself), talking (S08)."""
    c = base(rig, f, N)
    s = s_(rig)
    w = math.sin(2 * math.pi * f / N * 2)
    arms_ik(c, "R", V(-0.040 * s, (0.040 + 0.008 * w) * s, (0.080 - 0.010 * w) * s), V(-1.0, -0.6, -0.3))
    open_hand(c, "R", curl=20 + 30 * max(0.0, w), tips=24 + 30 * max(0.0, w), thumb=8)
    c["handR.bend"] = -20 * w
    arms_ik(c, "L", V(0.050 * s, -0.040 * s, 0.040 * s), V(0.9, -1.0, -0.2))
    open_hand(c, "L", curl=10, tips=10, thumb=4)
    c["spine.rx"] = 6; c["head.rx"] = -2; c["jaw.rx"] = 6 * abs(math.sin(2 * math.pi * f / N * 3))
    stand_feet(rig, c, spread=0.004 * s, fwdR=0.010 * s)
    return c


def staff_arm(fn):
    """the king's clips: the right arm keeps holding the staff at his side (base's pose); only the left gestures"""
    def g(rig, f, N):
        c = fn(rig, f, N)
        if rig.ch == "king":
            for k_ in [k_ for k_ in c if k_.endswith(".armR")]:
                del c[k_]
            ref = base(rig, f, N)
            for k_ in ("upperArmR.raise", "upperArmR.bend", "upperArmR.twist", "forearmR.bend", "forearmR.twist",
                       "handR.bend", "handR.raise", "handR.rz"):
                if k_ in ref:
                    c[k_] = ref[k_]
                else:
                    c.pop(k_, None)
            fist(c, "R", 0.0)
        return c
    return g


def mirror_L(fn):
    """a right-handed gesture done with the LEFT hand (the king's right hand holds the staff): IK targets and poles
    mirrored in x, R channels moved to L"""
    def g(rig, f, N):
        c = fn(rig, f, N)
        out = {}
        for k_, v in c.items():
            if k_.endswith(".armR"):
                nk = k_[:-1] + "L"
                out[nk] = V(-v.x, v.y, v.z) if hasattr(v, "x") else v
            elif k_.endswith(".armL"):
                continue
            elif k_.startswith(("upperArmR", "forearmR", "handR", "fingersR", "fingerTipsR", "thumbR")):
                nk = k_.replace("R.", "L.", 1)
                out[nk] = -v if k_.endswith((".rz", ".twist")) and isinstance(v, (int, float)) else v
            elif k_.startswith(("upperArmL", "forearmL", "handL", "fingersL", "fingerTipsL", "thumbL")):
                continue
            else:
                out[k_] = -v if k_.endswith((".ry", ".rz")) and k_.startswith(("head", "chest", "neck", "spine", "hips")) \
                    and isinstance(v, (int, float)) else v
        return staff_arm(lambda r, f_, N_: out)(rig, f, N)
    return g


for ch in ("shadrach", "meshach", "abednego"):
    mk(ch, "idle", 60, True, idle, notes="breathing, weight shift, looks around")
    mk(ch, "walk", 24, True, walk, markers={"contactL": 0, "contactR": 12}, notes="David's walk, stride 0.06 k")
    mk(ch, "talk", 36, True, talk)
    mk(ch, "cheer", 30, True, cheer, notes="both arms up, little bounces")
    mk(ch, "wave", 30, True, wave_hi, notes="waves to the viewer")
    mk(ch, "praise", 72, True, praise, notes="standing, both hands lifted to the sky")
mk("king", "idle", 60, True, staff_arm(idle), notes="breathing, weight shift, looks around; staff in the right fist")
mk("king", "walk", 24, True, walk, markers={"contactL": 0, "contactR": 12}, notes="David's walk; the staff upright in the right fist")
mk("king", "talk", 36, True, staff_arm(talk), notes="left-hand gestures, staff in the right fist")
mk("king", "cheer", 30, True, cheer, notes="left arm up (nt's shepherd variant), staff in the right fist")
mk("king", "wave", 30, True, mirror_L(wave_hi), notes="waves with the left hand, staff in the right fist")
mk("king", "praise", 72, True, staff_arm(praise), notes="left hand lifted to the sky, staff in the right fist")
for ch in ("shadrach", "meshach", "abednego"):
    mk(ch, "stand_firm", 90, True, stand_firm, notes="standing tall, hands clasped in front, chin up")
    mk(ch, "point_up", 36, True, point_up, notes="talking, right hand points up to heaven, left hand on the chest")
    mk(ch, "shake_head", 48, True, shake_head, notes="a polite no: hand on the heart, head shaking")
    mk(ch, "amazed", 120, True, amazed, notes="standing in wonder, turning slowly to look round")
    mk(ch, "sniff", 72, True, sniff, notes="sniffs his sleeve, looks up with a grin (comic)")
mk("king", "proud", 90, True, staff_arm(proud), notes="left fist on the hip, chest out, chin up; staff in the right fist")
mk("king", "point", 40, False, mirror_L(point), notes="points ahead with the left hand; holds; staff in the right fist")
mk("king", "angry", 60, True, staff_arm(angry), notes="left fist shaking, a foot stamp, head shaking (comic)")
mk("king", "shocked", 30, False, staff_arm(shocked), notes="jumps back, left hand up, palm out; holds")
mk("king", "call", 48, True, mirror_L(call), notes="beckons with the left hand, talking")


def contract_clips():
    return {ch: sorted({c.name for c in CLIPS if c.ch == ch}) for ch in CHARS}


_mode_build_nt = mode_build


def mode_build():
    _mode_build_nt()
    print("FU_BUILD_OK", len(CLIPS))


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
{"build": mode_build, "probe": mode_probe}[argv_[0] if argv_ else "build"]()
