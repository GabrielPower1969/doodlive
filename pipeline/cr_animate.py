"""In the Beginning (story pack `creation`): skeletal animation of adam and eve (docs/creation/CONTRACT.md §4).
God is a voice only (light).

The David way: Adam and Eve are David's body (pipeline/cr_characters.py), so their motion is made with David &
Goliath's animation machinery. This script runs `pipeline/nt_animate.py` (The First Christmas, which runs
dg_animate.py) in its own namespace with literal patches applied in memory (asserted; neither file is edited): the
pack constants, no Nativity clip registrations, no gabriel merge, and the dispatch (jb_animate.py's method). Reused
from nt as is: base / idle / walk / talk / cheer / point / wave_hi / kneel_legs / arms_ik / mk and dg's channels,
two-bone IK legs with heel / ball / toe contact, the gait. Copied from jb_animate.py (it cannot be imported: it runs
nt with Job's constants): merge, cross_legs, hands_on_knees, sit, stand_up's blend, amazed.
New here: Adam's `sleep` (cross-legged on the grass, head drooped, slow breathing) and `wake` (one-shot: lifts his
head, stands up with his arms opening a little in wonder, ends in idle), Eve's `sit` (kneeling, sitting back on her
heels with her hands in her lap: a long dress follows the shins, cross-legged sitting sank the skirt, docs/job/PLAN.md).
Translations scale with each character's k (rig.H / 0.30).

    python3 pipeline/cr_animate.py build      # actions + assets/creation/anim/<cast>.glb + anim/clips.json
    python3 pipeline/cr_animate.py probe      # $CR_WORK/anim/probe.png: key poses of every clip (workbench renders)
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT_ANIM_PATH = os.path.join(HERE, "nt_animate.py")


def cr_locked(fn, *a):
    """one Blender at a time for this pack (a mutex directory shared with cr_characters.py / cr_eden.py runs)"""
    lock = os.environ.get("CR_BLENDER_LOCK", "/tmp/creation_work/blender.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    while True:
        try:
            os.mkdir(lock); break
        except FileExistsError:
            time.sleep(5)
    try:
        return fn(*a)
    finally:
        os.rmdir(lock)


PATCHES = [   # (old, new, expected count) applied to the nt_animate.py source before it runs here
    ('SID = "nativity"', 'SID = "creation"', 1),
    ('NT_WORK = os.path.join(os.environ.get("NT_WORK", "/tmp/nativity_work"), "anim")',
     'NT_WORK = os.path.join(os.environ.get("CR_WORK", "/tmp/creation_work"), "anim")', 1),
    ('NT_CHARS = ("mary", "joseph", "shepherd", "magus", "baby")', 'NT_CHARS = ("adam", "eve")', 1),
    ('NT_H = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "baby": 0.148}',
     'NT_H = {"adam": 0.312, "eve": 0.291}', 1),
    ('            run_blender("build"); merge_gabriel_clips()', '            cr_locked(run_blender, "build")', 1),
    ('            run_blender("probe"); compose_probe()', '            cr_locked(run_blender, "probe"); compose_probe()', 1),
    ('keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_",',
     'keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_", "CR_",', 1),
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


SIT_H = 0.036                 # hips joint above the base when sitting cross-legged (x k)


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
    """Adam resting on the grass, cross-legged, hands on the knees, looking round contentedly."""
    c = base(rig, f, N)
    cross_legs(rig, c)
    b = wave(f, N, 1)
    c["spine.rx"] += 2 + 1.2 * b; c["chest.rx"] = c.get("chest.rx", 0.0) + 1
    c["head.rx"] = 2 + 2 * b; c["head.ry"] = 8 * wave(f, N, 1, 0.3)
    hands_on_knees(rig, c)
    return c


def sleep(rig, f, N):
    """Adam asleep, sitting cross-legged on the grass: back rounded, head drooped to one side, slow deep breaths."""
    c = base(rig, f, N)
    cross_legs(rig, c)
    b = wave(f, N, 1)
    c["spine.rx"] += 10 + 2.0 * b; c["chest.rx"] = c.get("chest.rx", 0.0) + 4 - 1.5 * b
    c["neck.rx"] = 16; c["head.rx"] = 14 + 3 * b; c["head.rz"] = 10
    hands_on_knees(rig, c, curl=36)
    return c


def wake(rig, f, N):
    """One-shot (75 frames): asleep -> lifts the head with a little start -> stands up, the arms opening a little in
    wonder -> ends in the idle pose."""
    a = sleep(rig, 0, 120)
    b = idle(rig, 0, 60)
    up = smooth((f - 16) / (N - 30))
    look = smooth(f / 10) * (1 - smooth((f - 24) / 20))
    c = merge(a, b, up)
    lean = math.sin(math.pi * min(1.0, max(0.0, (f - 12) / (N - 26))))
    c["spine.rx"] = c.get("spine.rx", 0.0) + 18 * lean
    c["head.rx"] = c.get("head.rx", 0.0) - 24 * look * (1 - up) - 8 * lean
    c["neck.rx"] = c.get("neck.rx", 0.0) - 12 * look * (1 - up)
    c["head.rz"] = c.get("head.rz", 0.0) * (1 - look)
    c["jaw.rx"] = 5 * look
    # arms open a little in wonder as he comes up (peak near the end, back to idle on the last frames)
    op = math.sin(math.pi * min(1.0, max(0.0, (f - 30) / (N - 32))))
    for side in "LR":
        c[f"upperArm{side}.raise"] = c.get(f"upperArm{side}.raise", 0.0) + 22 * op
        c[f"forearm{side}.bend"] = c.get(f"forearm{side}.bend", 0.0) - 6 * op
    return c


def amazed(rig, f, N):
    """Standing in wonder, turning slowly to look round (the garden, the animals, Eve)."""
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


def point_hold(rig, f, N):
    """Points ahead at what he faces with the right hand, cheerful little bounce (Adam names the animals)."""
    c = point(rig, f, N)
    bounce = 0.5 + 0.5 * math.sin(2 * math.pi * f / N * 2)
    t = smooth(f / 14)
    tr(c, "hips.ty", -0.002 * bounce * t, rig)
    c["head.rz"] = 3 * math.sin(2 * math.pi * f / N * 2) * t
    c["jaw.rx"] = 5 * bounce * t
    return c


def kneel_sit(rig, f, N):
    """Eve resting: kneeling and sitting back on her heels, hands in her lap, head tilted, content."""
    c = base(rig, f, N)
    kneel_legs(rig, c)
    s = s_(rig)
    b = wave(f, N, 1)
    tr(c, "hips.ty", -0.010, rig); tr(c, "hips.tz", -0.008, rig)
    c["spine.rx"] = 2 + 1.0 * b; c["neck.rx"] = 2; c["head.rx"] = 4 + 2 * b; c["head.rz"] = 6 * wave(f, N, 1, 0.3)
    c["head.ry"] = 6 * wave(f, N, 1, 0.1)
    arms_ik(c, "L", V(0.010 * s, -0.050 * s, 0.050 * s), V(0.6, -1.0, -0.3))
    arms_ik(c, "R", V(-0.010 * s, -0.052 * s, 0.052 * s), V(-0.6, -1.0, -0.3))
    open_hand(c, "L", curl=26, tips=34, thumb=10); open_hand(c, "R", curl=26, tips=34, thumb=10)
    return c


for ch in ("adam", "eve"):
    mk(ch, "idle", 60, True, idle, notes="breathing, weight shift, looks around")
    mk(ch, "walk", 24, True, walk, markers={"contactL": 0, "contactR": 12}, notes="David's walk, stride 0.06 k")
    mk(ch, "talk", 36, True, talk)
    mk(ch, "cheer", 30, True, cheer, notes="both arms up, little bounces")
    mk(ch, "wave", 30, True, wave_hi, notes="waves to the viewer")
    mk(ch, "amazed", 120, True, amazed, notes="standing in wonder, turning slowly to look round")
mk("adam", "sleep", 90, True, sleep, notes="asleep sitting cross-legged on the grass (base y 0), head drooped")
mk("adam", "wake", 75, False, wake, notes="from sleep: lifts the head, stands up, arms open a little; ends in idle")
mk("adam", "point", 40, False, point_hold, notes="points ahead with the right hand (at what he faces); holds")
mk("adam", "sit", 90, True, sit, notes="resting cross-legged on the grass, hands on the knees")
mk("eve", "sit", 90, True, kneel_sit, notes="resting: kneeling, sitting back on her heels, hands in her lap")


def contract_clips():
    return {ch: sorted({c.name for c in CLIPS if c.ch == ch}) for ch in CHARS}


_mode_build_nt = mode_build


def mode_build():
    _mode_build_nt()
    print("CR_BUILD_OK", len(CLIPS))


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
{"build": mode_build, "probe": mode_probe}[argv_[0] if argv_ else "build"]()
