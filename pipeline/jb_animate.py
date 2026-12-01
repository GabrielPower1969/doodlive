"""Job and the Whirlwind (story pack `job`): skeletal animation of job, eliphaz, bildad, zophar
(docs/job/CONTRACT.md §4). God is a voice only.

The David way: the four are David's body (pipeline/jb_characters.py), so their motion is made with David & Goliath's
animation machinery. This script runs `pipeline/nt_animate.py` (The First Christmas, which runs dg_animate.py) in its
own namespace with literal patches applied in memory (asserted; neither file is edited): the pack constants, no
Nativity clip registrations, no gabriel merge, and the dispatch. Reused from nt as is: base / idle / walk / talk /
cheer / kneel / wave_hi / arms_ik / seated / mk and dg's channels, two-bone IK legs with heel / ball / toe contact,
the gait, one key per frame. New here: cross-legged sitting (hips 0.036 k above the base; Job does it on the ash
heap, the actor's base y = 0.02 from the timeline), scratch, sit_talk, sit_look_up, stand_up, praise, worried,
amazed, pray, duck, peek, plead, shocked, wag_finger (with a lagging beard bone), arms_crossed, rant.
Translations scale with each character's k (rig.H / 0.30).

    python3 pipeline/jb_animate.py build      # actions + assets/job/anim/<cast>.glb + anim/clips.json
    python3 pipeline/jb_animate.py probe      # $JB_WORK/anim/probe.png: key poses of every clip (workbench renders)
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT_ANIM_PATH = os.path.join(HERE, "nt_animate.py")


def jb_locked(fn, *a):
    """one Blender at a time for this pack (a mutex directory shared with jb_characters.py / jb_uz.py runs)"""
    lock = os.environ.get("JB_BLENDER_LOCK", "/tmp/job_work/blender.lock")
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
    ('SID = "nativity"', 'SID = "job"', 1),
    ('NT_WORK = os.path.join(os.environ.get("NT_WORK", "/tmp/nativity_work"), "anim")',
     'NT_WORK = os.path.join(os.environ.get("JB_WORK", "/tmp/job_work"), "anim")', 1),
    ('NT_CHARS = ("mary", "joseph", "shepherd", "magus", "baby")', 'NT_CHARS = ("job", "eliphaz", "bildad", "zophar")', 1),
    ('NT_H = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "baby": 0.148}',
     'NT_H = {"job": 0.312, "eliphaz": 0.336, "bildad": 0.270, "zophar": 0.300}', 1),
    ('            run_blender("build"); merge_gabriel_clips()', '            jb_locked(run_blender, "build")', 1),
    ('            run_blender("probe"); compose_probe()', '            jb_locked(run_blender, "probe"); compose_probe()', 1),
    ('\'DG = os.path.join(ROOT, "assets/nativity")\'', '\'DG = os.path.join(ROOT, "assets/job")\'', 1),
    ('                o.hide_render = not o.name.startswith(cl.ch + "_")',      # probe: JB_PROBE_BLANKET=1 shows it
     '                o.hide_render = not (o.name.startswith(cl.ch + "_") or (o.name == "blanket" and cl.ch == "job"'
     ' and bool(os.environ.get("JB_PROBE_BLANKET"))))', 1),
    ('keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_",',
     'keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_", "JB_",', 1),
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
def merge(a, b, t):
    """Channel dicts a -> b at t (numbers and vectors lerp; others switch at 0.5): nt's joseph_wake blend."""
    c = {}
    for k_ in set(a) | set(b):
        va, vb = a.get(k_), b.get(k_)
        if isinstance(va, (int, float)) or isinstance(vb, (int, float)):
            c[k_] = lerp(va if va is not None else 0.0, vb if vb is not None else 0.0, t)
        elif hasattr(va, "lerp") and hasattr(vb, "lerp"):
            c[k_] = va.lerp(vb, t)
        elif va is None or vb is None:
            c[k_] = va if vb is None else vb
        else:
            c[k_] = vb if t > 0.5 else va
    return c


SIT_H = 0.036                 # hips joint above the base when sitting cross-legged (x k); CONTRACT §4 "0.04"


def cross_legs(rig, c, h=SIT_H):
    """Sitting cross-legged on the ground (base y): hips down, ankles crossed in front, knees out to the sides."""
    s = s_(rig)
    hy = rig.head["hips"].y
    c["hips.ty"] = c.get("hips.ty", 0.0) + (h * s - hy)
    c["hips.tz"] = c.get("hips.tz", 0.0) - 0.004 * s
    for side in "LR":
        sx = 1 if side == "L" else -1
        c[f"ik.leg{side}"] = V(-sx * 0.014 * s, 0.011 * s, (0.044 if side == "L" else 0.036) * s)
        c[f"pole.leg{side}"] = V(sx * 1.0, -0.15, 0.55)
        c[f"foot{side}.pitch"] = 10
    c["spine.rx"] = c.get("spine.rx", 0.0) + 6


def hands_on_knees(rig, c, sides="LR", curl=30):
    s = s_(rig)
    for side in sides:
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.046 * s, -0.064 * s, 0.040 * s), V(sx * 0.8, -1.0, -0.3))
        open_hand(c, side, curl=curl, tips=curl + 10, thumb=10)


def sit(rig, f, N):
    c = base(rig, f, N)
    cross_legs(rig, c)
    b = wave(f, N, 1)
    c["spine.rx"] += 4 + 1.2 * b; c["chest.rx"] = c.get("chest.rx", 0.0) + 2
    c["head.rx"] = 6 + 2 * b; c["head.ry"] = 6 * wave(f, N, 1, 0.3)
    hands_on_knees(rig, c)
    return c


def scratch(rig, f, N):
    """Seated, arms crossed in a self-hug, both hands scratching the opposite upper arms fast: "Ow, so itchy!"."""
    c = base(rig, f, N)
    cross_legs(rig, c)
    s = s_(rig)
    fast = math.sin(2 * math.pi * f / N * 8)
    slow = wave(f, N, 1)
    arms_ik(c, "R", V((0.010 + 0.003 * slow) * s, (-0.012 + 0.005 * fast) * s, 0.040 * s), V(-0.9, -0.6, 0.1))
    arms_ik(c, "L", V((-0.010 + 0.003 * slow) * s, (-0.020 - 0.005 * fast) * s, 0.048 * s), V(0.9, -0.6, 0.1))
    open_hand(c, "L", curl=40 + 25 * fast, tips=50 + 25 * fast, thumb=10)
    open_hand(c, "R", curl=40 - 25 * fast, tips=50 - 25 * fast, thumb=10)
    c["chest.rz"] = 4 * slow; c["spine.rz"] = -3 * slow
    c["shoulderL.raise"] = 4 + 3 * fast; c["shoulderR.raise"] = 4 - 3 * fast
    c["head.rz"] = 6 * slow; c["head.rx"] = 4; c["head.ry"] = 8 * wave(f, N, 2, 0.2)
    c["jaw.rx"] = 4 + 3 * max(0.0, fast)
    return c


def sit_talk(rig, f, N):
    c = base(rig, f, N)
    cross_legs(rig, c)
    s = s_(rig)
    beat = K([(0, 0), (6, 1), (14, 0.4), (20, 1), (30, 0.3), (36, 0)], f, N, True)
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * (0.044 + 0.008 * beat) * s, (-0.012 + 0.010 * beat) * s, (0.064 + 0.006 * beat) * s),
                V(sx * 0.9, -1.0, -0.2))
        open_hand(c, side, curl=14 - 10 * beat, tips=16 - 12 * beat, thumb=-6 * beat)
        c[f"hand{side}.bend"] = -14 * beat
    c["head.rx"] = 3 * wave(f, N, 2, 0.1); c["head.ry"] = 5 * wave(f, N, 1); c["head.rz"] = 3 * wave(f, N, 1, 0.3)
    c["chest.rx"] = c.get("chest.rx", 0.0) + 2 * beat
    return c


def sit_look_up(rig, f, N):
    c = base(rig, f, N)
    cross_legs(rig, c)
    b = wave(f, N, 1)
    c["spine.rx"] -= 6; c["neck.rx"] = -10; c["head.rx"] = -18 + 2 * b; c["head.ry"] = 4 * wave(f, N, 1, 0.2)
    hands_on_knees(rig, c, sides="R")
    c["upperArmL.raise"] = 96 + 6 * b; c["upperArmL.bend"] = 26; c["forearmL.bend"] = 24 + 6 * b
    c["handL.bend"] = -18
    open_hand(c, "L", curl=8, tips=8, thumb=4)
    return c


def stand_up(rig, f, N):
    """One-shot from `sit` (on the ash heap) to standing: hands push on the knees, lean forward, up; ends in idle."""
    a = sit(rig, 0, 90)
    b = idle(rig, 0, 60)
    t = smooth((f - 8) / (N - 20))
    c = merge(a, b, t)
    lean = math.sin(math.pi * min(1.0, max(0.0, (f - 4) / (N - 14))))
    c["spine.rx"] = c.get("spine.rx", 0.0) + 22 * lean
    c["head.rx"] = c.get("head.rx", 0.0) - 10 * lean
    return c


def praise(rig, f, N):
    """Standing, both hands lifted to the sky, face up (S04 "I will still praise Him")."""
    c = base(rig, f, N)
    s = s_(rig)
    b = wave(f, N, 1)
    for side in "LR":
        c[f"upperArm{side}.raise"] = 128 + 5 * b; c[f"upperArm{side}.bend"] = 18
        c[f"forearm{side}.bend"] = 16 + 4 * b; c[f"hand{side}.bend"] = -20
        open_hand(c, side, curl=6, tips=6, thumb=4)
    c["head.rx"] = -16 + 2 * b; c["neck.rx"] = -6; c["chest.rx"] = -4
    tr(c, "hips.tx", 0.002 * wave(f, N, 1, 0.25), rig)
    stand_feet(rig, c, spread=0.002 * s)
    return c


def worried(rig, f, N):
    """Standing, both hands to the sides of the head, a slow head shake."""
    c = base(rig, f, N)
    s = s_(rig)
    sh = wave(f, N, 1)
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.026 * s, 0.064 * s, 0.006 * s), V(sx * 1.0, -0.2, 0.6))
        open_hand(c, side, curl=20, tips=24, thumb=6)
    c["head.ry"] = 9 * sh; c["head.rx"] = 6; c["neck.rx"] = 4; c["spine.rx"] = 6
    tr(c, "hips.ty", -0.002, rig)
    stand_feet(rig, c, spread=0.002 * s)
    return c


def amazed(rig, f, N):
    """Standing in wonder, turning slowly to look round (S10: the stars, the sea, the animals)."""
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


def pray(rig, f, N):
    """Kneeling, both hands lifted forward and up, face up (S04, S11)."""
    c = base(rig, f, N)
    kneel_legs(rig, c)
    s = s_(rig)
    b = wave(f, N, 1)
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.034 * s, (0.080 + 0.004 * b) * s, 0.058 * s), V(sx * 1.0, -0.6, -0.4))
        open_hand(c, side, curl=6, tips=6, thumb=4)
        c[f"hand{side}.bend"] = -16
    c["spine.rx"] = -2; c["head.rx"] = -14 + 2 * b; c["neck.rx"] = -4
    return c


def crouch(rig, c, w=1.0):
    """A deep squat, feet planted, back rounded, head down."""
    s = s_(rig)
    tr(c, "hips.ty", -0.072 * w, rig); tr(c, "hips.tz", -0.020 * w, rig)
    stand_feet(rig, c, spread=0.006 * s * w, fwdL=0.006 * s * w, fwdR=0.006 * s * w)
    for side in "LR":
        c[f"pole.leg{side}"] = V(0.3 * (1 if side == "L" else -1), 0.0, 1.0)
    c["spine.rx"] = 26 * w; c["chest.rx"] = 8 * w; c["neck.rx"] = 10 * w; c["head.rx"] = 12 * w


def duck(rig, f, N):
    """One-shot (holds): crouches fast, both hands over the head."""
    c = base(rig, f, N)
    s = s_(rig)
    t = smooth(f / 10)
    crouch(rig, c, t)
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.014 * s, 0.098 * s, 0.014 * s), V(sx * 1.0, 0.2, 0.4), w=t)
        open_hand(c, side, curl=lerp(18, 12, t), tips=14, thumb=4)
    c["jaw.rx"] = 4 * t
    return c


def peek(rig, f, N):
    """Loop: the same crouch, one hand slides down in front of the eyes and the head lifts to peek between the
    fingers, then hides again."""
    c = base(rig, f, N)
    s = s_(rig)
    crouch(rig, c)
    p = K([(0, 0), (14, 1), (40, 1), (54, 0), (72, 0)], f, N, True)
    tremble = 0.0015 * math.sin(2 * math.pi * f / N * 9)
    arms_ik(c, "L", V(0.014 * s, (0.098 + tremble) * s, 0.014 * s), V(1.0, 0.2, 0.4))
    arms_ik(c, "R", V(lerp(-0.014, -0.004, p) * s, lerp(0.098, 0.070, p) * s, lerp(0.014, 0.052, p) * s),
            V(-1.0, lerp(0.2, -0.4, p), 0.4))
    open_hand(c, "L", curl=12, tips=14, thumb=4)
    open_hand(c, "R", curl=lerp(12, 4, p), tips=lerp(14, 4, p), thumb=4)
    c["head.rx"] = lerp(12, -10, p); c["neck.rx"] = lerp(10, 0, p); c["head.ry"] = 10 * p * wave(f, N, 1)
    return c


def plead(rig, f, N):
    """Kneeling, hands together in front of the chest, a small pleading bob (S11 the friends ask Job to pray)."""
    c = base(rig, f, N)
    kneel_legs(rig, c)
    s = s_(rig)
    b = wave(f, N, 2)
    arms_ik(c, "L", V(0.005 * s, (0.012 + 0.004 * b) * s, 0.050 * s), V(0.6, -1.0, -0.3))
    arms_ik(c, "R", V(-0.005 * s, (0.012 + 0.004 * b) * s, 0.050 * s), V(-0.6, -1.0, -0.3))
    open_hand(c, "L", curl=6, tips=8, thumb=4); open_hand(c, "R", curl=6, tips=8, thumb=4)
    c["spine.rx"] = 10 + 3 * b; c["head.rx"] = -6 + 3 * b; c["head.rz"] = 5 * wave(f, N, 1)
    return c


def shocked(rig, f, N):
    """One-shot (holds): steps back, both hands up beside the shoulders, palms out, chin back."""
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig)
    t = smooth(f / 9)
    tr(c, "hips.tz", -0.014 * t, rig); tr(c, "hips.ty", -0.003 * t, rig)
    c["spine.rx"] = -8 * t; c["head.rx"] = -10 * t; c["neck.rx"] = -4 * t
    for side in "LR":
        sx = 1 if side == "L" else -1
        arms_ik(c, side, V(sx * 0.050 * s, 0.040 * s, 0.030 * s), V(sx * 1.0, -1.0, -0.4), w=t)
        open_hand(c, side, curl=lerp(18, 0, t), tips=lerp(24, 0, t), thumb=-6 * t)
        c[f"hand{side}.bend"] = -30 * t
    stand_feet(rig, c, spread=0.003 * s, fwdL=-0.016 * s * t, fwdR=0.002 * s * t)
    c["jaw.rx"] = 9 * smooth(f / 6)
    beard_lag(c, f, N, -6 * t)
    return c


def beard_lag(c, f, N, extra=0.0, amp=5.0):
    """Eliphaz's long beard (bone beard1, child of the jaw): swings a little behind the head's motion."""
    c["beard1.rx"] = c.get("beard1.rx", 0.0) + extra + amp * 0.3 * wave(f, N, 1, -0.2)
    c["beard1.rz"] = c.get("beard1.rz", 0.0) - 0.4 * c.get("head.rz", 0.0)


def wag_finger(rig, f, N):
    """Eliphaz lectures: right forearm up, the long fingers straight, the hand wagging side to side; left hand on
    his chest; chin up."""
    c = base(rig, f, N)
    s = s_(rig)
    w = math.sin(2 * math.pi * f / N * 2)
    arms_ik(c, "R", V(-0.040 * s, 0.050 * s, 0.050 * s), V(-1.0, -0.6, -0.2))
    open_hand(c, "R", curl=0, tips=0, thumb=30)
    c["handR.rz"] = 22 * w; c["forearmR.twist"] = 30
    arms_ik(c, "L", V(0.010 * s, 0.006 * s, 0.036 * s), V(0.8, -1.0, -0.3))
    open_hand(c, "L", curl=20, tips=24, thumb=6)
    c["head.rx"] = -8 + 2 * w; c["head.rz"] = 4 * w; c["chest.rx"] = -3
    tr(c, "hips.tx", 0.002 * wave(f, N, 1), rig)
    stand_feet(rig, c, spread=0.002 * s)
    beard_lag(c, f, N, 0.0, amp=8.0)
    return c


def arms_crossed(rig, f, N):
    """Bildad: arms folded on top of his round belly, chin up, head turned away; "Hmph!" bounces the belly."""
    c = base(rig, f, N)
    s = s_(rig)
    hm = K([(0, 0), (8, 1), (16, 0), (60, 0)], f, N, True)
    arms_ik(c, "R", V(0.006 * s, (-0.030 + 0.004 * hm) * s, 0.054 * s), V(-1.0, -0.4, 0.2))
    arms_ik(c, "L", V(-0.006 * s, (-0.024 + 0.004 * hm) * s, 0.060 * s), V(1.0, -0.4, 0.2))
    open_hand(c, "L", curl=30, tips=40, thumb=10); open_hand(c, "R", curl=30, tips=40, thumb=10)
    tr(c, "hips.ty", 0.004 * hm, rig)
    c["chest.rx"] = -4 - 3 * hm; c["head.rx"] = -10 - 4 * hm; c["head.ry"] = 18 + 2 * wave(f, N, 1)
    c["jaw.rx"] = 3 * hm
    stand_feet(rig, c, spread=0.004 * s)
    return c


def rant(rig, f, N):
    """Zophar, impatient: both arms waving up and down out of step, bobbing on his feet."""
    c = base(rig, f, N)
    s = s_(rig)
    ph = 2 * math.pi * f / N
    c["upperArmL.raise"] = 70 + 40 * math.sin(2 * ph); c["upperArmL.bend"] = 30
    c["forearmL.bend"] = 50 + 30 * math.sin(2 * ph - 0.8)
    c["upperArmR.raise"] = 70 + 40 * math.sin(2 * ph + 2.2); c["upperArmR.bend"] = 30
    c["forearmR.bend"] = 50 + 30 * math.sin(2 * ph + 1.4)
    open_hand(c, "L", curl=6, tips=6, thumb=0); open_hand(c, "R", curl=6, tips=6, thumb=0)
    tr(c, "hips.ty", -0.004 * abs(math.sin(2 * ph)), rig)
    c["spine.rx"] = 6; c["head.rx"] = 4 + 4 * math.sin(4 * ph); c["head.ry"] = 8 * math.sin(ph)
    c["jaw.rx"] = 8 * abs(math.sin(4 * ph))
    stand_feet(rig, c, spread=0.004 * s)
    return c


def with_beard(fn):
    """Eliphaz's clips: + the beard lag (the beard bone follows the jaw otherwise)."""
    def g(rig, f, N):
        c = fn(rig, f, N)
        if rig.ch == "eliphaz" and "beard1.rx" not in c:
            beard_lag(c, f, N)
        return c
    return g


for ch in ("job", "eliphaz", "bildad", "zophar"):
    mk(ch, "idle", 60, True, with_beard(idle), notes="breathing, weight shift, looks around")
    mk(ch, "walk", 24, True, with_beard(walk), markers={"contactL": 0, "contactR": 12}, notes="David's walk, stride 0.06 k")
    mk(ch, "cheer", 30, True, with_beard(cheer), notes="both arms up, little bounces")
for ch in ("eliphaz", "bildad", "zophar"):
    mk(ch, "sit", 90, True, with_beard(sit), notes="cross-legged on the ground, hips 0.036 k above the base")
    mk(ch, "duck", 30, False, with_beard(duck), notes="crouches, hands over the head; holds")
    mk(ch, "peek", 72, True, with_beard(peek), notes="crouched, peeks out between the fingers, hides again")
    mk(ch, "plead", 60, True, with_beard(plead), notes="kneeling, hands together, pleading bob (starts kneeling)")
mk("job", "talk", 36, True, talk)
mk("job", "wave", 30, True, wave_hi, notes="waves to the viewer")
mk("job", "kneel", 72, True, kneel, notes="kneels, hands together, looks down")
mk("job", "pray", 72, True, pray, notes="kneeling, both hands lifted forward and up")
mk("job", "sit", 90, True, sit, notes="cross-legged on the ash heap (base y 0.02 from the timeline), hands on the knees")
mk("job", "scratch", 48, True, scratch, notes="seated, self-hug, scratching both upper arms (comic)")
mk("job", "sit_talk", 36, True, sit_talk, notes="seated, both hands out, talking")
mk("job", "sit_look_up", 90, True, sit_look_up, notes="seated, face and the left hand up to the sky")
mk("job", "stand_up", 60, False, stand_up, notes="from sit to standing, ends in idle")
mk("job", "praise", 72, True, praise, notes="standing, both hands lifted to the sky")
mk("job", "worried", 60, True, worried, notes="standing, hands to the head, slow head shake")
mk("job", "amazed", 120, True, amazed, notes="standing in wonder, turning slowly to look round")
mk("eliphaz", "shocked", 30, False, with_beard(shocked), notes="steps back, hands up, palms out; holds")
mk("eliphaz", "wag_finger", 36, True, with_beard(wag_finger), notes="lectures with a long wagging finger; beard lags")
mk("bildad", "arms_crossed", 60, True, arms_crossed, notes="arms folded on the belly, chin up, \"Hmph!\" bounce")
mk("zophar", "rant", 30, True, rant, notes="both arms waving, impatient bobbing")


def contract_clips():
    return {ch: sorted({c.name for c in CLIPS if c.ch == ch}) for ch in CHARS}


_mode_build_nt = mode_build


def mode_build():
    _mode_build_nt()
    print("JB_BUILD_OK", len(CLIPS))


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
{"build": mode_build, "probe": mode_probe}[argv_[0] if argv_ else "build"]()
