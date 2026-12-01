"""The First Christmas (story pack `nativity`): skeletal animation of mary, joseph, shepherd, magus and the baby
(docs/nativity/CONTRACT.md §4). gabriel keeps pack #0's clips (his GLB is pipeline/nt_characters.py gabriel).

The David way: the characters are David's body (pipeline/nt_characters.py), so their motion is made with David &
Goliath's animation machinery — pipeline/dg_animate.py runs here in its own namespace with literal patches applied in
memory (asserted; dg_animate.py is not edited): channels in design axes, two-bone IK legs with heel / ball / toe
contact, the gait, one key per frame. The clips below are new (acting per role); walk / talk / run follow David's.
Translations are scaled by each character's k (rig.H / 0.30). Props: the shepherd's staff stays upright in the world
and slides through his fist so it never sinks into the ground; the wise man's casket hangs upright from his fist.

    python3 pipeline/nt_animate.py build      # actions + assets/nativity/anim/<cast>.glb + anim/clips.json (+ gabriel)
    python3 pipeline/nt_animate.py probe      # $NT_WORK/anim/probe.png: key poses of every clip (workbench renders)
"""
import json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SID = "nativity"
DG_ANIM = os.path.join(HERE, "dg_animate.py")
NT = os.environ.get("NT_ASSETS") or os.path.join(ROOT, "assets", SID)      # NT_ASSETS: a staging copy
NT_WORK = os.path.join(os.environ.get("NT_WORK", "/tmp/nativity_work"), "anim")
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")
NT_CHARS = ("mary", "joseph", "shepherd", "magus", "baby")
NT_H = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "baby": 0.148}

try:
    import bpy  # noqa: F401
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False


def run_blender(mode):
    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", mode]
    print("+", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    keep = [ln for ln in p.stdout.splitlines() if ln.startswith(("DG_", "NT_", "Traceback", "  File")) or "Error" in ln]
    print("\n".join(keep[-200:]))
    if p.returncode != 0 or "Traceback" in p.stdout or "Traceback" in p.stderr:
        print(p.stderr[-5000:]); sys.exit(f"blender {mode} failed")


def merge_gabriel_clips():
    """clips.json lists every actor's clips (StorySetup reads loop flags / speeds from it): add pack #0's gabriel."""
    p = os.path.join(NT, "anim", "clips.json")
    meta = json.load(open(p))
    g = json.load(open(os.path.join(ROOT, "assets/gabriel/anim/clips.json")))
    meta["clips"] = [c for c in meta["clips"] if not c["action"].startswith("gabriel_")] + \
        [dict(c, char="gabriel", note="pack #0 (assets/gabriel/anim/clips.json), unchanged; GLB scaled 0.645")
         for c in g["clips"]]
    json.dump(meta, open(p, "w"), indent=1)
    print("clips.json:", len(meta["clips"]), "clips incl. gabriel")


def compose_probe():
    from PIL import Image
    d = os.path.join(NT_WORK, "probe")
    names = json.load(open(os.path.join(d, "probe.json")))
    ims = [Image.open(os.path.join(d, n)).convert("RGB") for n in names]
    w, h = ims[0].size; cols = int(os.environ.get("NT_PROBE_COLS", "8"))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    out = os.path.join(NT_WORK, os.environ.get("NT_PROBE_OUT", "probe.png"))
    sheet.save(out); print("NT_PROBE", out)


if not IN_BLENDER:
    if __name__ == "__main__":
        m = sys.argv[1] if len(sys.argv) > 1 else "build"
        os.makedirs(NT_WORK, exist_ok=True)
        if m in ("build", "all"):
            run_blender("build"); merge_gabriel_clips()
        if m in ("probe", "all"):
            run_blender("probe"); compose_probe()
    raise SystemExit(0)


# =============================================================================================== Blender half
PATCHES = [
    ('DG = os.path.join(ROOT, "assets/david-goliath")', 'DG = NT', 1),
    ('BLEND = os.path.join(MODEL, "dg_characters.blend")', 'BLEND = os.path.join(MODEL, "characters.blend")', 1),
    ('WORK = os.environ.get("DG_ANIM_WORK") or os.path.join(os.environ.get("DG_WORK", "/tmp/dg_work"), "anim")',
     'WORK = NT_WORK', 1),
    ('CHARS = ("david", "goliath")', 'CHARS = NT_CHARS', 1),
    ('self.H = {"david": 0.30, "goliath": 0.80}[ch]', 'self.H = NT_H[ch]', 1),
    ('if not IN_BLENDER:\n    if __name__ == "__main__":\n        main_cli()\n    sys.exit(0) if __name__ == "__main__" else None',
     'pass', 1),
    ('    {"build": mode_build, "verify": mode_verify, "contact": mode_contact, "preview": mode_preview, "probe": mode_probe}[MODE]()',
     '    pass', 1),
]


def patched_source():
    src = open(DG_ANIM, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"dg_animate.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


os.makedirs(NT_WORK, exist_ok=True)
_src = patched_source()
exec(compile(_src, DG_ANIM, "exec"), globals())
CLIPS[:] = []                                         # David's and Goliath's clip registrations are not ours
FISTS = {"shepherd": ("R",), "magus": ("L",)}


def s_(rig):
    return rig.H / 0.30


def hands(c, rig, curl=18, tips=24, thumb=4, sides="LR"):
    for side in sides:
        if side in FISTS.get(rig.ch, ()):
            fist(c, side, 0.0)
        else:
            open_hand(c, side, curl=curl, tips=tips, thumb=thumb)


def base(rig, f, N, breath_cycles=1):
    c = {}
    b = wave(f, N, breath_cycles)
    c["chest.rx"] = -1.5 * b
    c["shoulderL.raise"] = 1.2 * b; c["shoulderR.raise"] = 1.2 * b
    c["upperArmL.raise"] = -42; c["upperArmR.raise"] = -42
    c["upperArmL.bend"] = 5; c["upperArmR.bend"] = 5
    c["forearmL.bend"] = 16; c["forearmR.bend"] = 16
    c["handL.bend"] = 6; c["handR.bend"] = 6
    hands(c, rig)
    if rig.ch == "shepherd":           # right fist holds the staff out at the side
        c["upperArmR.raise"] = -18; c["upperArmR.bend"] = 10; c["forearmR.bend"] = 26; c["handR.bend"] = 0
    if rig.ch == "magus":              # left forearm forward, the casket in front of the belly
        c["upperArmL.raise"] = -38; c["upperArmL.bend"] = 22; c["forearmL.bend"] = 70; c["forearmL.twist"] = -20
    return c


def tr(c, k, v, rig):
    c[k] = c.get(k, 0.0) + v * s_(rig)


def idle(rig, f, N):
    c = base(rig, f, N)
    sh = wave(f, N, 1, 0.25)
    tr(c, "hips.tx", 0.004 * sh, rig); tr(c, "hips.ty", -0.0015 - 0.001 * abs(sh), rig)
    c["hips.rz"] = -2.0 * sh; c["spine.rz"] = 1.2 * sh; c["chest.rz"] = 1.0 * sh
    c["head.ry"] = 6 * wave(f, N, 1, 0.1); c["head.rx"] = 2 * wave(f, N, 2, 0.3)
    c["neck.rz"] = -1.0 * sh
    stand_feet(rig, c, spread=0.002 * s_(rig))
    return c


def walk(rig, f, N, L=0.060):
    c = base(rig, f, N)
    s = s_(rig)
    g = gait(rig, f, N, L=L * s, lift=0.016 * s, duty=0.58, heel=14, toeoff=28)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    tr(c, "hips.ty", -0.004 + 0.004 * math.cos(2 * ph), rig)
    c["hips.ry"] = 6 * math.sin(ph); c["chest.ry"] = -9 * math.sin(ph - 0.3); c["head.ry"] = 4 * math.sin(ph - 0.5)
    c["hips.rz"] = 3 * math.cos(ph); c["chest.rz"] = -2 * math.cos(ph - 0.4)
    c["spine.rx"] = 4; c["head.rx"] = -3 + 1.5 * math.cos(2 * ph - 0.6)
    if rig.ch != "magus":
        c["upperArmL.bend"] = 4 - 22 * math.sin(ph - 0.25); c["forearmL.bend"] = 22 - 10 * math.sin(ph - 0.9)
    if rig.ch != "shepherd":
        c["upperArmR.bend"] = 6 + 22 * math.sin(ph - 0.25); c["forearmR.bend"] = 24 + 10 * math.sin(ph - 0.9)
    hands(c, rig, curl=26 + 6 * math.sin(ph - 1.2), tips=30, thumb=6)
    return c


def talk(rig, f, N):
    c = base(rig, f, N)
    beat = K([(0, 0), (6, 1), (14, 0.4), (20, 1), (30, 0.3), (36, 0)], f, N, True)
    c["head.rx"] = 3 * wave(f, N, 2, 0.1); c["head.ry"] = 5 * wave(f, N, 1); c["head.rz"] = 2 * wave(f, N, 1, 0.3)
    side = "R" if rig.ch in ("magus",) else "L"
    o = "L" if side == "R" else "R"
    c[f"upperArm{side}.raise"] = -34 + 6 * beat; c[f"upperArm{side}.bend"] = 26 + 8 * beat
    c[f"forearm{side}.bend"] = 62 + 12 * beat; c[f"forearm{side}.twist"] = -40 if side == "L" else 40
    c[f"hand{side}.bend"] = -10 * beat
    open_hand(c, side, curl=22 - 18 * beat, tips=26 - 22 * beat, thumb=-10 * beat)
    c["chest.ry"] = 4 * wave(f, N, 1, 0.05); c["chest.rx"] += 2 * beat
    stand_feet(rig, c, spread=0.002 * s_(rig))
    return c


def run(rig, f, N):
    c = base(rig, f, N)
    s = s_(rig)
    g = gait(rig, f, N, L=0.070 * s, lift=0.030 * s, duty=0.40, heel=6, toeoff=36, lift_shape=0.8)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    tr(c, "hips.ty", -0.006 + 0.006 * math.cos(2 * ph - 0.8), rig)
    c["hips.ry"] = 8 * math.sin(ph); c["chest.ry"] = -12 * math.sin(ph - 0.3)
    c["spine.rx"] = 12; c["chest.rx"] = 4; c["head.rx"] = -10
    c["upperArmL.raise"] = -40
    c["upperArmL.bend"] = 10 - 40 * math.sin(ph - 0.2); c["forearmL.bend"] = 80 - 12 * math.sin(ph - 0.8)
    if rig.ch != "shepherd":
        c["upperArmR.raise"] = -38
        c["upperArmR.bend"] = 10 + 40 * math.sin(ph - 0.2); c["forearmR.bend"] = 80 + 12 * math.sin(ph - 0.8)
    else:
        c["upperArmR.bend"] = 20 + 10 * math.sin(ph - 0.2)
    hands(c, rig, curl=55, tips=65, thumb=10)
    return c


def kneel_legs(rig, c, w=1.0, wl=None):
    """Both knees down (David's pray legs): ankles back, feet pitched, hips lowered."""
    s = s_(rig)
    wl = w if wl is None else wl
    tr(c, "hips.ty", -0.060 * 0.5 * (w + wl), rig)
    tr(c, "hips.tz", -0.010 * 0.5 * (w + wl), rig)
    for side, ww in (("L", wl), ("R", w)):
        b = rig.head["foot" + side]
        c[f"ik.leg{side}"] = V(b.x, max(planted_ankle_y(rig, side, 72 * ww) + 0.003 * s * ww,
                                         lerp(planted_ankle_y(rig, side, 0), 0.027 * s, ww)), b.z - 0.066 * s * ww)
        c[f"foot{side}.pitch"] = 72 * ww


def arms_ik(c, side, target, pole, space="chest", w=1.0):
    c["ik.arm" + side] = target; c["ikspace.arm" + side] = space
    c["pole.arm" + side] = pole; c["ikw.arm" + side] = w


def kneel(rig, f, N, talk_=False):
    c = base(rig, f, N)
    kneel_legs(rig, c)
    s = s_(rig)
    c["spine.rx"] = 6; c["neck.rx"] = 8 + 3 * wave(f, N, 1, 0.2); c["head.rx"] = 14 + 3 * wave(f, N, 1)
    c["head.rz"] = 4 * wave(f, N, 1, 0.4)
    if not talk_:
        arms_ik(c, "L", V(0.006 * s, -0.016 * s, 0.040 * s), V(0.5, -1.0, -0.3))
        arms_ik(c, "R", V(-0.006 * s, -0.016 * s, 0.040 * s), V(-0.5, -1.0, -0.3))
        open_hand(c, "L", curl=30, tips=40, thumb=10); open_hand(c, "R", curl=30, tips=40, thumb=10)
    else:
        beat = K([(0, 0), (6, 1), (14, 0.4), (20, 1), (30, 0.3), (36, 0)], f, N, True)
        arms_ik(c, "R", V(-0.006 * s, -0.016 * s, 0.040 * s), V(-0.5, -1.0, -0.3))
        c["upperArmL.raise"] = -30 + 6 * beat; c["upperArmL.bend"] = 34 + 8 * beat
        c["forearmL.bend"] = 58 + 10 * beat; c["forearmL.twist"] = -40; c["handL.bend"] = -10 * beat
        open_hand(c, "L", curl=22 - 18 * beat, tips=26 - 22 * beat, thumb=-10 * beat)
        open_hand(c, "R", curl=30, tips=40, thumb=10)
        c["head.ry"] = 5 * wave(f, N, 1); c["head.rx"] = 8 + 3 * wave(f, N, 2, 0.1)
    return c


def seated(rig, c, seat_y, back, feet_fwd=0.075):
    """Sit on a seat whose top is seat_y, `back` behind the mark; thighs forward, shins down, feet on the ground."""
    s = s_(rig)
    hy = rig.head["hips"].y
    c["hips.ty"] = c.get("hips.ty", 0.0) + (seat_y + 0.014 * s - hy)
    c["hips.tz"] = c.get("hips.tz", 0.0) - back
    for side in "LR":
        b = rig.head["foot" + side]; sx = 1 if side == "L" else -1
        c[f"ik.leg{side}"] = V(b.x + sx * 0.008 * s, planted_ankle_y(rig, side, 0), b.z - back + feet_fwd * s)
        c[f"foot{side}.pitch"] = 0
        c[f"pole.leg{side}"] = V(0.15 * sx, 0.3, 1)


def mk(ch, name, N, loop, fn, markers=None, notes=""):
    CLIPS.append(Clip(ch, name, N, loop, fn, markers=markers or {}, notes=notes))


# ----------------------------------------------------------------------------------------------- per-role clips
def mary_surprised(rig, f, N):
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig); t = smooth(f / 10)
    tr(c, "hips.tz", -0.010 * t, rig); tr(c, "hips.ty", -0.003 * t, rig)
    c["spine.rx"] = -6 * t; c["head.rx"] = -8 * t; c["head.ry"] = 0
    arms_ik(c, "L", V(0.010 * s, -0.004 * s, 0.030 * s), V(0.6, -1.0, -0.2), w=t)
    arms_ik(c, "R", V(-0.012 * s, -0.010 * s, 0.032 * s), V(-0.6, -1.0, -0.2), w=t)
    open_hand(c, "L", curl=lerp(18, 8, t), tips=10, thumb=0); open_hand(c, "R", curl=lerp(18, 8, t), tips=10, thumb=0)
    b = rig.head["footL"]
    stand_feet(rig, c, spread=0.002 * s, fwdL=-0.014 * s * t, fwdR=0.004 * s * t)
    c["jaw.rx"] = 8 * smooth(f / 6) * (1 - smooth((f - 30) / 20))
    return c


def mary_accept(rig, f, N):
    c = base(rig, f, N)
    s = s_(rig); t = smooth(f / 24); bow = smooth((f - 14) / 26)
    arms_ik(c, "L", V(0.004 * s, -0.006 * s, 0.030 * s), V(0.6, -1.0, -0.2), w=t)
    arms_ik(c, "R", V(-0.004 * s, -0.012 * s, 0.032 * s), V(-0.6, -1.0, -0.2), w=t)
    open_hand(c, "L", curl=12, tips=16, thumb=4); open_hand(c, "R", curl=12, tips=16, thumb=4)
    c["spine.rx"] = 8 * bow; c["neck.rx"] = 8 * bow; c["head.rx"] = 14 * bow + 2 * wave(f, N, 1)
    tr(c, "hips.ty", -0.003 * bow, rig)
    stand_feet(rig, c, spread=0.002 * s)
    return c


def joseph_sleep(rig, f, N):
    c = base(rig, f, N)
    seated(rig, c, 0.075, 0.030)
    b = wave(f, N, 1)
    c["spine.rx"] = 14 + 1.5 * b; c["chest.rx"] = 4; c["neck.rx"] = 18; c["head.rx"] = 14 + 3 * b; c["head.rz"] = 8
    c["upperArmL.raise"] = -48; c["upperArmR.raise"] = -48; c["upperArmL.bend"] = 30; c["upperArmR.bend"] = 30
    c["forearmL.bend"] = 50; c["forearmR.bend"] = 50
    hands(c, rig, curl=35, tips=45, thumb=10)
    return c


def joseph_wake(rig, f, N):
    """One-shot: asleep on the bench -> startled awake -> stands up, ending in the idle pose (60 frames)."""
    a = joseph_sleep(rig, 0, 120)
    b = idle(rig, 0, 60)
    up = smooth((f - 18) / 28)
    startle = smooth(f / 8) * (1 - smooth((f - 20) / 20))
    c = {}
    keys = set(a) | set(b)
    for k_ in keys:
        va, vb = a.get(k_), b.get(k_)
        if isinstance(va, (int, float)) or isinstance(vb, (int, float)):
            c[k_] = lerp(va if va is not None else 0.0, vb if vb is not None else 0.0, up)
        elif hasattr(va, "lerp") and hasattr(vb, "lerp"):
            c[k_] = va.lerp(vb, up)
        elif va is None or vb is None:
            c[k_] = va if vb is None else vb
        else:
            c[k_] = vb if up > 0.5 else va
    c["head.rx"] = c.get("head.rx", 0.0) - 26 * startle * (1 - up)
    c["neck.rx"] = c.get("neck.rx", 0.0) - 14 * startle * (1 - up)
    c["jaw.rx"] = 6 * startle
    return c


def point(rig, f, N, up_=False):
    c = base(rig, f, N)
    s = s_(rig); t = smooth(f / 14)
    tgt = V(-0.060 * s, 0.075 * s if up_ else 0.030 * s, 0.085 * s)
    arms_ik(c, "R", tgt, V(-1.0, -0.4, -0.2), w=t)
    open_hand(c, "R", curl=lerp(18, 4, t), tips=lerp(24, 4, t), thumb=8)
    c["head.rx"] = (-18 if up_ else -4) * t + 2 * wave(f, N, 1); c["head.ry"] = -10 * t
    c["chest.ry"] = -6 * t
    stand_feet(rig, c, spread=0.002 * s)
    return c


def wave_hi(rig, f, N):
    c = base(rig, f, N)
    s = s_(rig); t = smooth(f / 10)
    w = math.sin(2 * math.pi * f / N * 2)
    arms_ik(c, "R", V((-0.050 + 0.010 * w) * s, 0.090 * s, 0.025 * s), V(-1.0, -0.6, -0.4), w=1.0)
    open_hand(c, "R", curl=4, tips=4, thumb=6)
    c["handR.raise"] = 14 * w
    c["head.rx"] = -3; c["head.rz"] = 3 * w
    stand_feet(rig, c, spread=0.002 * s)
    return c


def shepherd_sit(rig, f, N):
    c = base(rig, f, N)
    seated(rig, c, 0.045, 0.0, feet_fwd=0.080)
    b = wave(f, N, 1)
    c["spine.rx"] = 10 + 1.2 * b; c["head.rx"] = 4 + 2 * b; c["head.ry"] = -8 * wave(f, N, 1, 0.3)
    arms_ik(c, "L", V(0.024, -0.070, 0.050), V(0.6, -0.6, -0.4))
    open_hand(c, "L", curl=30, tips=40, thumb=10)
    return c


def shepherd_cower(rig, f, N):
    c = base(rig, f, N, breath_cycles=3)
    s = s_(rig)
    tr(c, "hips.ty", -0.010, rig); tr(c, "hips.tz", -0.008, rig)
    c["spine.rx"] = -8; c["chest.rx"] = -4; c["head.rx"] = -6 + 2 * math.sin(2 * math.pi * f / N * 3)
    c["head.ry"] = 10
    arms_ik(c, "L", V(-0.004 * s, 0.050 * s, 0.040 * s), V(1.0, -0.2, -0.5))
    open_hand(c, "L", curl=6, tips=6, thumb=4)
    stand_feet(rig, c, spread=0.008 * s, fwdL=0.010 * s, fwdR=-0.012 * s)
    c["jaw.rx"] = 6
    return c


def cheer(rig, f, N):
    c = base(rig, f, N)
    s = s_(rig)
    bounce = abs(math.sin(2 * math.pi * f / N))
    tr(c, "hips.ty", -0.006 * (1 - bounce), rig)
    c["upperArmL.raise"] = 120 + 8 * bounce; c["upperArmL.bend"] = 16; c["forearmL.bend"] = 24
    if rig.ch != "shepherd":
        c["upperArmR.raise"] = 120 + 8 * bounce; c["upperArmR.bend"] = 16; c["forearmR.bend"] = 24
    else:
        c["upperArmR.raise"] = 30 + 10 * bounce
    open_hand(c, "L", curl=10, tips=10, thumb=6)
    c["head.rx"] = -10; c["jaw.rx"] = 10 * bounce
    stand_feet(rig, c, spread=0.004 * s)
    return c


def magus_kneel_give(rig, f, N):
    c = base(rig, f, N)
    kneel_legs(rig, c)
    s = s_(rig)
    c["spine.rx"] = 10; c["neck.rx"] = 6; c["head.rx"] = 12 + 2 * wave(f, N, 1)
    lift = 0.004 * wave(f, N, 1)
    arms_ik(c, "L", V(0.010 * s, (-0.020 + lift) * s, 0.075 * s), V(0.8, -1.0, -0.3))
    arms_ik(c, "R", V(-0.012 * s, (-0.040 + lift) * s, 0.070 * s), V(-0.8, -1.0, -0.3))
    open_hand(c, "R", curl=30, tips=40, thumb=10)
    return c


def baby_base(rig, f, N):
    c = {}
    c["root.rx"] = -55
    b = wave(f, N, 1)
    c["chest.s"] = 1.0 + 0.010 * b
    c["head.ry"] = 0; c["head.rz"] = 2 * wave(f, N, 1, 0.3)
    return c


def baby_sleep(rig, f, N):
    c = baby_base(rig, f, N)
    c["spine.bend"] = 1.5 * wave(f, N, 1)
    return c


def baby_wiggle(rig, f, N):
    c = baby_base(rig, f, N)
    ph = 2 * math.pi * f / N
    c["forearmL.bend"] = 25 * math.sin(ph * 2); c["forearmR.bend"] = 25 * math.sin(ph * 2 + 1.3)
    c["upperArmL.raise"] = 15 * math.sin(ph * 2 + 0.6); c["upperArmR.raise"] = -15 * math.sin(ph * 2 + 2.0)
    c["head.rz"] = 8 * math.sin(ph); c["neck.rz"] = 4 * math.sin(ph)
    c["jaw.rx"] = 6 * max(0.0, math.sin(ph * 2))
    return c


for ch in ("mary", "joseph", "shepherd", "magus"):
    mk(ch, "idle", 60, True, idle, notes="breathing, weight shift, looks around")
    mk(ch, "walk", 24, True, walk, markers={"contactL": 0, "contactR": 12}, notes="David's walk, stride 0.06 k")
mk("mary", "talk", 36, True, talk); mk("joseph", "talk", 36, True, talk); mk("shepherd", "talk", 36, True, talk)
mk("mary", "surprised", 40, False, mary_surprised, notes="steps back, hands to the chest; holds")
mk("mary", "accept", 48, False, mary_accept, notes="hands to the heart, bows her head: yes; holds")
mk("mary", "kneel", 72, True, kneel, notes="kneels by the manger, hands together, looks down")
mk("mary", "kneel_talk", 36, True, lambda r, f, N: kneel(r, f, N, True), notes="kneeling, open-hand gesture")
mk("joseph", "sleep", 90, True, joseph_sleep, notes="asleep sitting on the bench (seat 0.075, 0.03 behind the mark)")
mk("joseph", "wake", 60, False, joseph_wake, notes="startles awake and stands up, ends in idle")
mk("joseph", "point", 40, False, point, notes="points ahead with the right hand; holds")
mk("joseph", "wave", 30, True, wave_hi, notes="waves to the viewer")
mk("shepherd", "sit", 90, True, shepherd_sit, notes="sits on the rock by the fire (seat 0.045), staff upright")
mk("shepherd", "cower", 45, True, shepherd_cower, notes="dazzled: leans back, shields his eyes with the left arm")
mk("shepherd", "run", 18, True, run, notes="David's run; staff upright in the right fist")
mk("shepherd", "kneel", 72, True, kneel, notes="kneels at the manger")
mk("shepherd", "cheer", 30, True, cheer, notes="left arm and the staff up, little bounces")
mk("magus", "point", 40, False, lambda r, f, N: point(r, f, N, True), notes="points up at the star; holds")
mk("magus", "kneel_give", 72, True, magus_kneel_give, notes="kneels and holds out the golden casket")
mk("baby", "idle", 90, True, baby_sleep, notes="= sleep")
mk("baby", "sleep", 90, True, baby_sleep, notes="reclined on the hay, breathing")
mk("baby", "wiggle", 60, True, baby_wiggle, notes="awake: waves tiny arms, turns his head, coos")


def contract_clips():
    return {ch: sorted({c.name for c in CLIPS if c.ch == ch}) for ch in CHARS}


def requested_clips():
    return [], []


STAFF_BELOW = 0.1380          # David space: fist (staff bone head) to the staff's foot
_bake_orig = bake_clip


def bake_clip(rig, clip_):
    N = clip_.N
    res = []
    for f in range(N + 1):
        chs, basis, M = evaluate_primary(rig, clip_, f)
        if rig.ch == "shepherd" and "staff" in rig.names:
            # upright in the armature (world) frame, sliding through the fist so the foot stays on the ground
            Rw = M["root"].to_3x3().normalized() @ rig.rest3["root"].inverted() @ rig.rest3["staff"]
            rig.set_world_rot(basis, M, "staff", Rw)
            head = rig.pos(M, "staff")
            foot = head.y - STAFF_BELOW * s_(rig)
            if foot < 0.002:
                basis["staff"][1] = basis["staff"][1] + Vector((0, (0.002 - foot), 0))
                rig.fk(basis, M, only={"staff"})
        if rig.ch == "magus" and "gift" in rig.names:
            Rw = M["root"].to_3x3().normalized() @ rig.rest3["root"].inverted() @ rig.rest3["gift"]
            rig.set_world_rot(basis, M, "gift", Rw)
        res.append((basis, M))
    return res


_mode_build_orig = mode_build


def mode_build():
    _mode_build_orig()
    meta_p = os.path.join(ANIM, "clips.json")
    meta = json.load(open(meta_p))
    for cl in meta["clips"]:
        k = NT_H[cl["char"]] / 0.30
        if cl["clip"] == "walk":
            cl["naturalSpeed"] = round(0.060 * k / (0.58 * 24 / FPS), 4)
        if cl["clip"] == "run":
            cl["naturalSpeed"] = round(0.070 * k / (0.40 * 18 / FPS), 4)
    json.dump(meta, open(meta_p, "w"), indent=1)
    print("NT_BUILD_OK", len(meta["clips"]))


def mode_probe():
    """Workbench renders of each clip at 3 frames (front-ish 3/4 view), one PNG each, listed in probe.json."""
    sc, rigs = open_scene()
    d = os.path.join(NT_WORK, "probe"); os.makedirs(d, exist_ok=True)
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get("NT_PROBE_RES", "260"))
    only = os.environ.get("NT_PROBE_CLIPS")
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.show_cavity = True
    cam = bpy.data.objects.new("PCam", bpy.data.cameras.new("PCam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    names = []
    for rig in rigs.values():
        rig.obj.location = (0, 0, 0)
    for cl in CLIPS:
        if only and cl.action not in only.split(","):
            continue
        rig = rigs[cl.ch]
        for o in sc.objects:
            if o.type == 'MESH':
                o.hide_render = not o.name.startswith(cl.ch + "_")
        frames = bake_clip(rig, cl)
        for fr in sorted({0, cl.N // 2, cl.N}):
            apply_basis(rig, frames[fr][0]); bpy.context.view_layer.update()
            H = rig.H
            tgt = Vector((0, 0, H * 0.45)) if cl.ch != "baby" else Vector((0, 0, 0.05))
            dist = (H * 3.0 if cl.ch != "baby" else 0.40) * float(os.environ.get("NT_PROBE_DIST", "1"))
            a = math.radians(float(os.environ.get("NT_PROBE_YAW", "30")))
            cam.location = tgt + Vector((math.sin(a) * dist, -math.cos(a) * dist, H * 0.35))
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
            n = f"{cl.action}_{fr}.png"
            sc.render.filepath = os.path.join(d, n); bpy.ops.render.render(write_still=True); names.append(n)
        reset_pose(rig)
    json.dump(names, open(os.path.join(d, "probe.json"), "w"))
    print("NT_PROBE_OK", len(names))


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
{"build": mode_build, "probe": mode_probe}[argv_[0] if argv_ else "build"]()
