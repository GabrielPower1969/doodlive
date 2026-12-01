"""Paul and the Big Storm (story pack `paul`): skeletal animation of paul, julius, skipper, publius and the elder
(docs/paul/CONTRACT.md §4). gabriel keeps pack #0's clips (his GLB is pipeline/pl_characters.py gabriel).

The David way: the characters are David's body (pipeline/pl_characters.py), so their motion is made with David &
Goliath's animation machinery. This script runs pipeline/nt_animate.py (The First Christmas, which runs
pipeline/dg_animate.py) in its own namespace with literal patches applied in memory (asserted; neither file is edited):
channels in design axes, two-bone IK legs with heel / ball / toe contact, the gait, one key per frame, and nt's shared
clips (idle, walk, talk, point, wave, cheer, kneel, seated). The clips below are new (acting per role). Translations
are scaled by each character's k (rig.H / 0.30). Paul's props (bread, sticks, viper) are rigid on bones under his hands
and simply follow them; the timeline shows / hides them. The elder is not in characters.blend (he is not printed): his
rig is appended from the extras build ($PL_WORK/chars/extras_model/characters.blend, `pl_characters.py extras`).

    python3 pipeline/pl_animate.py build      # actions + assets/paul/anim/<cast>.glb + anim/clips.json (+ gabriel)
    python3 pipeline/pl_animate.py probe      # $PL_WORK/anim/probe.png: key poses of every clip (workbench renders)
"""
import json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NT_ANIM = os.path.join(HERE, "nt_animate.py")
PL_WORK_ROOT = os.environ.get("PL_WORK", "/tmp/paul_work")
EXTRAS_BLEND = os.path.join(PL_WORK_ROOT, "chars", "extras_model", "characters.blend")
if "BLENDER" not in os.environ and os.path.exists("/tmp/paul_work/bl.sh"):
    os.environ["BLENDER"] = "/tmp/paul_work/bl.sh"
PL_CHARS = ("paul", "julius", "skipper", "publius", "elder")
PL_H = {"paul": 0.306, "julius": 0.318, "skipper": 0.288, "publius": 0.315, "elder": 0.291}
WADE = (0.046, 30, 0.55)                     # stride (x k), frames, duty
WALK = (0.060, 24, 0.58)                     # nt's walk


def PL_ANIM_CONST():
    global SID, NT, NT_WORK, NT_CHARS, NT_H
    SID = "paul"
    NT = os.path.join(ROOT, "assets", SID)
    NT_WORK = os.path.join(PL_WORK_ROOT, "anim")
    NT_CHARS, NT_H = PL_CHARS, PL_H


def PL_CLI():
    if __name__ != "__main__":
        return
    m = sys.argv[1] if len(sys.argv) > 1 else "build"
    os.makedirs(NT_WORK, exist_ok=True)
    if not os.path.exists(EXTRAS_BLEND):
        sys.exit(f"missing {EXTRAS_BLEND}: run `python3 pipeline/pl_characters.py extras` first")
    if m in ("build", "all"):
        run_blender("build"); merge_gabriel_clips()
    if m in ("probe", "all"):
        run_blender("probe"); compose_probe()


NT_PATCHES = [
    ('NT_H = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "baby": 0.148}\n',
     'NT_H = {"mary": 0.279, "joseph": 0.312, "shepherd": 0.300, "magus": 0.309, "baby": 0.148}\nPL_ANIM_CONST()\n', 1),
    ("'DG = os.path.join(ROOT, \"assets/nativity\")'", "'DG = os.path.join(ROOT, \"assets/paul\")'", 1),
    ('if not IN_BLENDER:\n    if __name__ == "__main__":', 'if not IN_BLENDER:\n    PL_CLI()\n    if False:', 1),
    ('{"build": mode_build, "probe": mode_probe}[argv_[0] if argv_ else "build"]()', 'pass', 1),
]


def patched_nt_source():
    src = open(NT_ANIM, encoding="utf-8").read()
    for old, new, n in NT_PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"nt_animate.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


exec(compile(patched_nt_source(), NT_ANIM, "exec"), globals())
# ---------------------------------------------------------------------------- from here on: Blender only
CLIPS[:] = []                                           # nativity's registrations are not ours
FISTS = {}


def open_scene():
    """characters.blend (the four printed) + the elder appended from the extras build"""
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.fps = FPS
    with bpy.data.libraries.load(EXTRAS_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("elder_")]
    for o in dst.objects:
        sc.collection.objects.link(o)
    bpy.context.view_layer.update()
    rigs = {ch: Rig(ch, bpy.data.objects[f"{ch}_rig"]) for ch in CHARS}
    return sc, rigs


def lerpc(a, b, t):
    """blend two channel dicts (numbers and vectors; others switch at the middle)"""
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


def cloak(rig, c, amt=0.0):
    if "cloak1" in rig.names:
        c["cloak1.rx"] = c.get("cloak1.rx", 0.0) - 3.0 + amt


_base_nt = base


def base(rig, f, N, breath_cycles=1):
    c = _base_nt(rig, f, N, breath_cycles)
    cloak(rig, c, 1.5 * wave(f, N, breath_cycles, 0.2))
    return c


# ----------------------------------------------------------------------------------------------- shared new clips
def hold_on(rig, f, N):
    """braced on a rocking deck: knees bent, wide stance, both fists forward gripping, swaying (feet planted)"""
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig)
    sw = wave(f, N, 1)
    tr(c, "hips.ty", -0.012 - 0.002 * abs(sw), rig); tr(c, "hips.tx", 0.006 * sw, rig); tr(c, "hips.tz", -0.004, rig)
    c["spine.rx"] = 10; c["chest.rx"] = 4; c["spine.rz"] = -4 * sw; c["chest.rz"] = -3 * sw
    c["head.rx"] = -6 + 3 * wave(f, N, 2, 0.2); c["head.ry"] = 8 * wave(f, N, 1, 0.3)
    lean = 0.006 * sw
    wx, wz = (0.046, 0.082) if rig.ch == "skipper" else (0.034, 0.072)     # the captain grips round his belly
    arms_ik(c, "L", V((wx + lean) * s, -0.034 * s, wz * s), V(0.8, -0.8, -0.2))
    arms_ik(c, "R", V((-wx + lean) * s, -0.034 * s, wz * s), V(-0.8, -0.8, -0.2))
    c["fingersL.curl"] = c["fingersR.curl"] = 70; c["fingerTipsL.curl"] = c["fingerTipsR.curl"] = 80
    c["thumbL.curl"] = c["thumbR.curl"] = 30
    stand_feet(rig, c, spread=0.014 * s, fwdL=0.012 * s, fwdR=-0.010 * s)
    cloak(rig, c, 6 * sw)
    return c


def wade(rig, f, N, L=WADE[0]):
    """walking through knee-deep water: shorter, high-lifting steps, arms out for balance"""
    c = base(rig, f, N)
    s = s_(rig)
    g = gait(rig, f, N, L=L * s, lift=0.032 * s, duty=WADE[2], heel=6, toeoff=20, lift_shape=0.7)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    tr(c, "hips.ty", -0.006 + 0.005 * math.cos(2 * ph), rig)
    c["hips.ry"] = 8 * math.sin(ph); c["chest.ry"] = -6 * math.sin(ph - 0.3); c["hips.rz"] = 4 * math.cos(ph)
    c["spine.rx"] = 9; c["head.rx"] = -4
    for side, sg in (("L", 1), ("R", -1)):
        c[f"upperArm{side}.raise"] = -8 + 10 * sg * math.sin(ph)
        c[f"upperArm{side}.bend"] = 14; c[f"forearm{side}.bend"] = 34 + 6 * math.sin(ph + sg)
    hands(c, rig, curl=14, tips=18, thumb=6)
    cloak(rig, c, 5 * math.sin(2 * ph))
    return c


def talk_cl(rig, f, N):
    """nt's talk; the round captain keeps his gesturing forearm off his belly"""
    c = talk(rig, f, N)
    if rig.ch == "skipper":
        c["upperArmL.raise"] = c.get("upperArmL.raise", 0.0) + 16; c["forearmL.bend"] = c.get("forearmL.bend", 0.0) - 16
        c["upperArmR.raise"] = c.get("upperArmR.raise", 0.0) + 8
    return c


def walk_cl(rig, f, N):
    c = walk(rig, f, N)
    cloak(rig, c, 6 * math.sin(4 * math.pi * f / N))
    return c


def encourage(rig, f, N):
    """both arms open, palms up, chest lifted: 'take heart!' (talking beats)"""
    c = base(rig, f, N)
    s = s_(rig)
    beat = K([(0, 0), (8, 1), (16, 0.4), (24, 1), (36, 0.3), (48, 0)], f, N, True)
    c["chest.rx"] = -4 - 2 * beat; c["head.rx"] = -4 + 3 * wave(f, N, 2, 0.1); c["head.ry"] = 6 * wave(f, N, 1)
    for side, sg in (("L", 1), ("R", -1)):
        c[f"upperArm{side}.raise"] = -6 + 10 * beat; c[f"upperArm{side}.bend"] = 30 + 6 * beat
        c[f"forearm{side}.bend"] = 36 + 10 * beat; c[f"forearm{side}.twist"] = -70 * sg
        c[f"hand{side}.bend"] = -12
        open_hand(c, side, curl=10 - 6 * beat, tips=12, thumb=-6)
    stand_feet(rig, c, spread=0.004 * s, fwdL=0.006 * s)
    c["jaw.rx"] = 5 * max(0.0, wave(f, N, 4))
    return c


def warn(rig, f, N):
    """one hand up, palm out: 'wait! danger ahead' (one-shot, holds)"""
    c = base(rig, f, N)
    s = s_(rig); t = smooth(f / 12)
    arms_ik(c, "R", V(-0.042 * s, 0.072 * s, 0.050 * s), V(-1.0, -0.6, -0.3), w=t)
    c["handR.bend"] = -36 * t; c["handR.raise"] = 6 * math.sin(2 * math.pi * max(0, f - 14) / 12) * smooth((f - 14) / 6)
    open_hand(c, "R", curl=lerp(18, 0, t), tips=lerp(24, 0, t), thumb=-8 * t)
    c["spine.rx"] = 4 * t; c["head.rx"] = -5 * t; c["head.rz"] = -3 * t
    c["upperArmL.raise"] = -38; c["upperArmL.bend"] = 18 * t; c["forearmL.bend"] = 40 * t
    stand_feet(rig, c, spread=0.003 * s, fwdR=0.008 * s)
    return c


def give_thanks(rig, f, N):
    """raises the loaf high and thanks God, then breaks it in front of his chest (one-shot, bread in the right hand)"""
    c = base(rig, f, N)
    s = s_(rig)
    up = smooth(f / 20) * (1 - smooth((f - 54) / 16))
    brk = smooth((f - 58) / 14); apart = smooth((f - 74) / 8)
    tR_up = V(-0.016 * s, 0.128 * s, 0.050 * s); tR_mid = V((-0.010 - 0.034 * apart) * s, 0.004 * s, 0.060 * s)
    tL_mid = V((0.010 + 0.034 * apart) * s, 0.004 * s, 0.060 * s)
    arms_ik(c, "R", tR_mid.lerp(tR_up, up), V(-1.0, -0.6, -0.3), w=max(up, brk))
    arms_ik(c, "L", V(0.010 * s, 0.000, 0.050 * s).lerp(tL_mid, brk), V(1.0, -0.8, -0.3), w=max(0.6 * smooth(f / 20), brk))
    open_hand(c, "R", curl=40, tips=50, thumb=20)
    open_hand(c, "L", curl=lerp(10, 40, brk), tips=lerp(10, 50, brk), thumb=lerp(0, 20, brk))
    c["head.rx"] = -22 * up + 10 * brk; c["chest.rx"] = -4 * up
    c["spine.rx"] = 6 * brk
    stand_feet(rig, c, spread=0.003 * s)
    return c


def gather(rig, f, N):
    """bends down and picks up a bundle of sticks with the right hand (prop shown by the timeline at +0.8 s)"""
    c = base(rig, f, N)
    s = s_(rig)
    dn = smooth(f / 18) * (1 - smooth((f - 30) / 20))
    hold = smooth((f - 30) / 20)
    tr(c, "hips.ty", -0.034 * dn, rig); tr(c, "hips.tz", -0.018 * dn, rig)
    c["spine.rx"] = 30 * dn; c["chest.rx"] = 12 * dn; c["head.rx"] = 10 * dn - 4 * hold
    low = V(-0.045 * s, 0.030 * s, 0.085 * s)
    arms_ik(c, "R", low, V(-0.8, -0.2, -0.6), space="root", w=dn)
    if hold > 0:
        arms_ik(c, "R", V(-0.018 * s, -0.004 * s, 0.058 * s), V(-1.0, -0.8, -0.2), space="chest", w=hold)
        arms_ik(c, "L", V(0.012 * s, -0.010 * s, 0.056 * s), V(1.0, -0.8, -0.2), w=hold)
    open_hand(c, "R", curl=lerp(10, 70, smooth((f - 20) / 8)), tips=lerp(12, 80, smooth((f - 20) / 8)), thumb=30)
    c["upperArmL.bend"] = c.get("upperArmL.bend", 0) + 20 * dn
    stand_feet(rig, c, spread=0.006 * s, fwdL=0.010 * s)
    return c


def feed_fire(rig, f, N):
    """holding the sticks at the chest, bends toward the fire and drops them in (the timeline hides the prop)"""
    c = base(rig, f, N)
    s = s_(rig)
    dn = smooth(f / 20) * (1 - smooth((f - 34) / 22))
    hold = 1 - smooth((f - 18) / 10)
    tr(c, "hips.ty", -0.022 * dn, rig); tr(c, "hips.tz", -0.010 * dn, rig)
    c["spine.rx"] = 24 * dn; c["chest.rx"] = 8 * dn; c["head.rx"] = 12 * dn
    arms_ik(c, "R", V(-0.018 * s, -0.004 * s, 0.058 * s), V(-1.0, -0.8, -0.2), space="chest", w=hold * (1 - dn))
    arms_ik(c, "R", V(-0.020 * s, 0.060 * s, 0.120 * s), V(-0.8, -0.4, -0.6), space="root", w=dn)
    arms_ik(c, "L", V(0.012 * s, -0.010 * s, 0.056 * s), V(1.0, -0.8, -0.2), w=hold * 0.8)
    rel = smooth((f - 22) / 4)
    open_hand(c, "R", curl=lerp(70, 6, rel), tips=lerp(80, 6, rel), thumb=lerp(30, 0, rel))
    stand_feet(rig, c, spread=0.006 * s, fwdR=0.010 * s)
    return c


def shake_off(rig, f, N):
    """a snake on the left wrist: one hard fling of the left hand out and down (viper hidden at +0.5 s), then calm"""
    c = base(rig, f, N)
    s = s_(rig)
    wind = smooth(f / 7) * (1 - smooth((f - 7) / 4))
    fling = smooth((f - 8) / 4) * (1 - smooth((f - 16) / 14))
    shake = math.sin(2 * math.pi * f / 5) * smooth((f - 12) / 3) * (1 - smooth((f - 20) / 6))
    c["upperArmL.raise"] = -38 + 70 * wind - 10 * fling; c["upperArmL.bend"] = -10 * wind + 34 * fling
    c["forearmL.bend"] = 16 + 60 * wind - 10 * fling; c["handL.bend"] = 30 * fling + 18 * shake
    c["chest.ry"] = 10 * wind - 14 * fling; c["spine.rz"] = -5 * fling
    look = smooth((f - 2) / 6) * (1 - smooth((f - 30) / 12))
    c["head.ry"] = 16 * look; c["head.rx"] = 8 * look
    open_hand(c, "L", curl=lerp(30, 0, fling), tips=lerp(40, 0, fling), thumb=0)
    stand_feet(rig, c, spread=0.004 * s, fwdR=-0.006 * s)
    return c


def lay_hands(rig, f, N):
    """kneeling at the bed's head end, both hands forward on the sick man, eyes closed (loop)"""
    c = base(rig, f, N)
    kneel_legs(rig, c)
    s = s_(rig)
    b = wave(f, N, 1)
    c["spine.rx"] = 16 + 1.5 * b; c["chest.rx"] = 4; c["neck.rx"] = 10; c["head.rx"] = 16 + 2 * b
    arms_ik(c, "L", V(0.022 * s, (-0.052 + 0.002 * b) * s, 0.100 * s), V(0.8, -1.0, -0.3))
    arms_ik(c, "R", V(-0.022 * s, (-0.052 + 0.002 * b) * s, 0.100 * s), V(-0.8, -1.0, -0.3))
    c["handL.bend"] = 18; c["handR.bend"] = 18
    open_hand(c, "L", curl=8, tips=10, thumb=4); open_hand(c, "R", curl=8, tips=10, thumb=4)
    return c


def think(rig, f, N):
    """hand on chin, the other arm across the belly holding the elbow, weight shifting (Julius)"""
    c = idle(rig, f, N)
    s = s_(rig)
    arms_ik(c, "R", V(-0.006 * s, 0.026 * s, 0.044 * s), V(-0.9, -1.0, 0.0))
    c["handR.bend"] = -50; open_hand(c, "R", curl=38, tips=44, thumb=10)
    arms_ik(c, "L", V(-0.012 * s, -0.022 * s, 0.046 * s), V(1.0, -0.6, -0.2))
    open_hand(c, "L", curl=30, tips=36, thumb=8)
    c["head.rz"] = 6 + 2 * wave(f, N, 1); c["head.rx"] = 2; c["head.ry"] = -8 + 6 * wave(f, N, 1, 0.3)
    return c


def command(rig, f, N):
    """the officer decides: the right arm sweeps from across the chest out to the side, firm, palm down; holds"""
    c = base(rig, f, N)
    s = s_(rig)
    a = smooth(f / 8); sw = smooth((f - 8) / 9)
    start = V(0.016 * s, -0.004 * s, 0.052 * s); end = V(-0.092 * s, 0.026 * s, 0.062 * s)
    arms_ik(c, "R", start.lerp(end, sw), V(-0.6, -1.0, -0.2), w=a)
    c["handR.bend"] = 6; c["forearmR.twist"] = 60 * sw
    open_hand(c, "R", curl=lerp(30, 0, sw), tips=lerp(36, 0, sw), thumb=-4)
    c["chest.ry"] = 8 * a - 14 * sw; c["head.ry"] = -12 * sw; c["head.rx"] = -6 * sw; c["chest.rx"] = -3 * sw
    step = smooth((f - 8) / 8)
    stand_feet(rig, c, spread=0.006 * s, fwdR=0.012 * s * step, liftR=0.010 * s * math.sin(math.pi * step))
    return c


def laugh_boast(rig, f, N):
    """the captain leans back laughing and pats his round belly, the other fist on his hip"""
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig)
    ph = 2 * math.pi * f / N
    bounce = abs(math.sin(2 * ph))
    tr(c, "hips.ty", -0.003 * bounce, rig); tr(c, "hips.tz", 0.004, rig)
    c["spine.rx"] = -10; c["chest.rx"] = -6 - 2 * bounce; c["head.rx"] = -14 - 4 * bounce
    c["jaw.rx"] = 4 + 8 * bounce
    pat = 0.010 * max(0.0, math.sin(4 * ph))
    arms_ik(c, "R", V(-0.012 * s, -0.044 * s, (0.074 + pat) * s), V(-1.0, -0.8, -0.3))
    c["handR.bend"] = -10; open_hand(c, "R", curl=12, tips=14, thumb=4)
    arms_ik(c, "L", V(0.050 * s, -0.050 * s, 0.006 * s), V(1.0, 0.0, -0.4))
    c["fingersL.curl"] = 70; c["fingerTipsL.curl"] = 80; c["thumbL.curl"] = 30
    stand_feet(rig, c, spread=0.008 * s, fwdL=0.010 * s)
    return c


def steer(rig, f, N):
    """both fists on the steering oar's tiller at his right, leaning and pushing it side to side"""
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig)
    sw = wave(f, N, 1)
    tr(c, "hips.ty", -0.008, rig); tr(c, "hips.tx", -0.006 * sw, rig)
    c["spine.rx"] = 8; c["spine.rz"] = 5 * sw; c["chest.ry"] = -10 - 4 * sw; c["head.ry"] = 8 * wave(f, N, 1, 0.25)
    dx = 0.018 * sw
    arms_ik(c, "R", V((-0.050 + dx) * s, 0.148 * s, 0.070 * s), V(-0.9, -0.6, -0.4), space="root")
    arms_ik(c, "L", V((-0.012 + dx) * s, 0.150 * s, 0.078 * s), V(0.6, -0.8, -0.4), space="root")
    for side in "LR":
        c[f"fingers{side}.curl"] = 70; c[f"fingerTips{side}.curl"] = 80; c[f"thumb{side}.curl"] = 30
    stand_feet(rig, c, spread=0.014 * s, fwdL=0.016 * s, fwdR=-0.008 * s)
    return c


def throw(rig, f, N):
    """heaves a (mimed) sack: grabs low, lifts it to his chest, throws it forward over the rail, recovers"""
    c = base(rig, f, N)
    s = s_(rig)
    dn = smooth(f / 10) * (1 - smooth((f - 12) / 10))
    lift = smooth((f - 12) / 12) * (1 - smooth((f - 30) / 6))
    toss = smooth((f - 28) / 6) * (1 - smooth((f - 38) / 10))
    w = max(dn, lift, toss)
    for side, sg in (("L", 1), ("R", -1)):
        lo = V(0.026 * sg * s, 0.060 * s, 0.075 * s)
        hi = V(0.024 * sg * s, 0.230 * s, 0.060 * s)
        out = V(0.020 * sg * s, 0.270 * s, 0.135 * s)
        tgt = lo if dn >= max(lift, toss) else (hi if lift >= toss else out)
        if dn > 0 and lift > 0:
            tgt = lo.lerp(hi, lift / (dn + lift))
        if lift > 0 and toss > 0:
            tgt = hi.lerp(out, toss / (lift + toss))
        arms_ik(c, side, tgt, V(0.9 * sg, -0.6, -0.4), space="root", w=w)
        op = smooth((f - 33) / 3)
        c[f"fingers{side}.curl"] = lerp(65, 8, op); c[f"fingerTips{side}.curl"] = lerp(75, 8, op)
    tr(c, "hips.ty", -0.024 * dn - 0.006 * lift, rig); tr(c, "hips.tz", -0.012 * dn + 0.008 * toss, rig)
    c["spine.rx"] = 26 * dn - 8 * lift + 10 * toss; c["chest.rx"] = 8 * dn - 4 * lift
    c["head.rx"] = 8 * dn - 10 * lift - 4 * toss
    c["jaw.rx"] = 8 * lift
    stand_feet(rig, c, spread=0.012 * s, fwdL=0.012 * s)
    return c


def surprised(rig, f, N):
    """nt's mary_surprised (steps back, hands up); the stepping foot lifts instead of sliding"""
    c = mary_surprised(rig, f, N)
    t = smooth(f / 10)
    if "ik.legL" in c:
        c["ik.legL"] = c["ik.legL"] + V(0, 0.010 * s_(rig) * math.sin(math.pi * t), 0)
    return c


def eat(rig, f, N):
    """sits on the deck (hips 0.04 above the base), knees up, munching bread from both hands"""
    c = base(rig, f, N)
    s = s_(rig)
    seated(rig, c, 0.040 - 0.014 * s, 0.010, feet_fwd=0.105)
    ph = 2 * math.pi * f / N
    c["spine.rx"] = 8; c["head.rx"] = 4 + 3 * math.sin(4 * ph); c["head.ry"] = 6 * math.sin(ph)
    arms_ik(c, "R", V(-0.006 * s, 0.040 * s, 0.046 * s), V(-1.0, -1.0, 0.0))
    arms_ik(c, "L", V(0.008 * s, 0.032 * s, 0.050 * s), V(1.0, -1.0, 0.0))
    c["handR.bend"] = -40; c["handL.bend"] = -40
    for side in "LR":
        c[f"fingers{side}.curl"] = 50; c[f"fingerTips{side}.curl"] = 60; c[f"thumb{side}.curl"] = 20
    c["jaw.rx"] = 7 * max(0.0, math.sin(6 * ph))
    return c


def welcome(rig, f, N):
    """arms open wide, palms up, beckoning: 'come in, come in!' (Publius)"""
    c = base(rig, f, N)
    s = s_(rig)
    beat = 0.5 + 0.5 * math.sin(2 * math.pi * f / N * 2)
    for side, sg in (("L", 1), ("R", -1)):
        c[f"upperArm{side}.raise"] = 18; c[f"upperArm{side}.bend"] = 22
        c[f"forearm{side}.bend"] = 18 + 34 * beat; c[f"forearm{side}.twist"] = -80 * sg
        c[f"hand{side}.bend"] = -10 - 20 * beat
        open_hand(c, side, curl=8 + 30 * beat, tips=10 + 30 * beat, thumb=-4)
    c["chest.rx"] = -3; c["head.rz"] = 4 * wave(f, N, 1); c["head.rx"] = -2
    tr(c, "hips.tz", 0.004 * wave(f, N, 1), rig)
    stand_feet(rig, c, spread=0.004 * s, fwdR=0.008 * s)
    return c


def gasp(rig, f, N):
    """hands to the cheeks, a step back (one-shot, holds)"""
    c = base(rig, f, N, breath_cycles=2)
    s = s_(rig); t = smooth(f / 8)
    tr(c, "hips.tz", -0.012 * t, rig); tr(c, "hips.ty", -0.002 * t, rig)
    c["spine.rx"] = -6 * t; c["head.rx"] = -4 * t
    arms_ik(c, "L", V(0.033 * s, 0.038 * s, 0.020 * s), V(1.0, -1.0, 0.0), w=t)
    arms_ik(c, "R", V(-0.033 * s, 0.038 * s, 0.020 * s), V(-1.0, -1.0, 0.0), w=t)
    c["handL.bend"] = -60 * t; c["handR.bend"] = -60 * t
    open_hand(c, "L", curl=6, tips=6, thumb=0); open_hand(c, "R", curl=6, tips=6, thumb=0)
    c["jaw.rx"] = 9 * t
    stand_feet(rig, c, spread=0.003 * s, fwdL=-0.020 * s * t, liftL=0.012 * s * math.sin(math.pi * t))
    return c


def amazed(rig, f, N):
    """leans in, hands half up in front, palms forward, staring (loop)"""
    c = base(rig, f, N)
    s = s_(rig)
    b = wave(f, N, 1)
    tr(c, "hips.tz", 0.004, rig)
    c["spine.rx"] = 12 + 1.5 * b; c["chest.rx"] = 4; c["head.rx"] = -10 + 2 * b; c["neck.rx"] = -4
    arms_ik(c, "L", V(0.030 * s, 0.000, 0.064 * s), V(1.0, -1.0, -0.2))
    arms_ik(c, "R", V(-0.030 * s, 0.000, 0.064 * s), V(-1.0, -1.0, -0.2))
    c["handL.bend"] = -40; c["handR.bend"] = -40
    open_hand(c, "L", curl=4, tips=4, thumb=-4); open_hand(c, "R", curl=4, tips=4, thumb=-4)
    c["jaw.rx"] = 5
    stand_feet(rig, c, spread=0.003 * s, fwdR=0.012 * s)
    return c


# ---- the elder in bed: the body faces +x (root yaw 90), legs stretched along the bed toward +x, hips on the mattress;
# lying = the upper body leaned back flat (head toward -x) with the face turned to the viewer (+z); sitting up = the
# upper body pivots up about the hips. The actor stands on the mark at y = BED_Y (the mattress top), yaw 0 (viewer).
BED_Y = 0.05


def in_bed(rig, f, N, back, hip_up):
    """back: 0 = sitting upright in bed, 1 = lying flat; hip_up: hips above the mattress"""
    c = {}
    s = s_(rig)
    b = wave(f, N, 1)
    hy = rig.head["hips"].y
    c["root.ry"] = 90.0; c["root.rx"] = 10.0 * back
    c["root.ty"] = hip_up - hy
    c["hips.rx"] = -84.0 * back - 4.0
    c["chest.s"] = 1.0 + 0.010 * b
    for side, sx in (("L", 1), ("R", -1)):
        bb = rig.head["foot" + side]
        c[f"ik.leg{side}"] = V(bb.x + sx * 0.004 * s, 0.013 * s - c["root.ty"], bb.z + 0.128 * s)
        c[f"foot{side}.pitch"] = -70
        c[f"pole.leg{side}"] = V(0.1 * sx, 1.0, 0.2)
    c["spine.ry"] = -12 * (1 - back); c["chest.ry"] = -18 * (1 - back) - 6 * back
    c["neck.ry"] = -14 - 12 * back; c["head.ry"] = -22 - 30 * back
    c["head.rx"] = 22 * back + 2; c["neck.rx"] = 12 * back
    return c


def lie_sick(rig, f, N):
    """feverish: lying in bed, face turned to the viewer, slow tossing (loop)"""
    s = s_(rig)
    c = in_bed(rig, f, N, 1.0, 0.024 * s)
    tw = wave(f, N, 1, 0.1)
    c["root.rx"] += 4 * tw; c["head.rz"] = 5 * tw; c["neck.rz"] = 3 * wave(f, N, 1, 0.35)
    arms_ik(c, "L", V(0.014 * s, -0.030 * s, 0.040 * s), V(1.0, -0.4, -0.2))
    arms_ik(c, "R", V(-0.020 * s, -0.020 * s, 0.040 * s + 0.004 * s * tw), V(-1.0, -0.4, -0.2))
    for side in "LR":
        open_hand(c, side, curl=26, tips=30, thumb=8)
    c["jaw.rx"] = 1.5
    return c


def sit_up(rig, f, N):
    """healed: he sits up in bed (the upper body pivots up about the hips), turns to the viewer beaming and lifts a
    hand (one-shot, ends sitting up in bed)"""
    s = s_(rig)
    t = smooth((f - 4) / 30)
    c = in_bed(rig, f, N, 1.0 - t, lerp(0.024, 0.030, t) * s)
    happy = smooth((f - 30) / 12)
    arms_ik(c, "R", V(-0.020 * s, -0.020 * s, 0.040 * s).lerp(V(-0.030 * s, -0.030 * s, 0.050 * s), t),
            V(-1.0, -0.4, -0.2))
    arms_ik(c, "L", V(0.014 * s, -0.030 * s, 0.040 * s).lerp(V(0.050 * s, 0.085 * s, 0.040 * s), happy),
            V(1.0, -0.6, -0.4))
    open_hand(c, "R", curl=20, tips=24, thumb=6)
    open_hand(c, "L", curl=lerp(26, 4, happy), tips=lerp(30, 4, happy), thumb=lerp(8, -4, happy))
    c["handL.raise"] = 10 * math.sin(2 * math.pi * max(0, f - 44) / 14) * happy
    c["head.rx"] -= 8 * happy; c["jaw.rx"] = 4 * happy
    return c


def elder_wave(rig, f, N):
    return wave_hi(rig, f, N)


# ----------------------------------------------------------------------------------------------- registration
for ch in ("paul", "julius", "skipper", "publius", "elder"):
    mk(ch, "idle", 60, True, idle, notes="breathing, weight shift, looks around")
for ch in ("paul", "julius", "skipper", "publius"):
    mk(ch, "walk", WALK[1], True, walk_cl, markers={"contactL": 0, "contactR": 12}, notes="David's walk, stride 0.06 k")
    mk(ch, "talk", 36, True, talk_cl)
    mk(ch, "cheer", 30, True, cheer, notes="both arms up, little bounces")
for ch in ("paul", "skipper", "publius", "elder"):
    mk(ch, "wave", 30, True, wave_hi, notes="waves to the viewer")
for ch in ("julius", "skipper"):
    mk(ch, "point", 40, False, point, notes="points ahead with the right hand; holds")
for ch in ("paul", "julius", "skipper"):
    mk(ch, "hold_on", 60, True, hold_on, notes="braced on the rocking deck, fists forward, feet planted (no glide)")
    mk(ch, "wade", WADE[1], True, wade, markers={"contactL": 0, "contactR": WADE[1] // 2},
       notes="through the shallows: high steps, arms out for balance")
mk("paul", "pray", 72, True, kneel, notes="kneels on the deck, hands folded, head bowed")
mk("paul", "warn", 36, False, warn, notes="right hand up, palm out: wait!; holds")
mk("paul", "encourage", 48, True, encourage, notes="arms open, palms up, chest up: take heart!")
mk("paul", "give_thanks", 96, False, give_thanks, notes="raises the loaf (bread prop, right hand), thanks God, breaks it at the chest; holds")
mk("paul", "gather", 54, False, gather, markers={"grab": 24}, notes="bends, picks up the sticks (prop shown at +0.8 s), holds them at the chest")
mk("paul", "feed_fire", 60, False, feed_fire, markers={"drop": 24}, notes="bends and drops the sticks into the fire; stands")
mk("paul", "shake_off", 45, False, shake_off, markers={"fling": 12}, notes="flings the left hand (viper hidden at +0.5 s), then calm")
mk("paul", "lay_hands", 60, True, lay_hands, notes="kneeling, both hands forward on the sick man, head bowed")
mk("julius", "think", 60, True, think, notes="hand on chin, the other arm across the belly")
mk("julius", "command", 36, False, command, notes="the right arm sweeps out, firm, palm down; holds")
mk("skipper", "laugh_boast", 48, True, laugh_boast, notes="leans back laughing, pats his belly, fist on hip")
mk("skipper", "steer", 72, True, steer, notes="both fists on the tiller at his right, pushing it side to side")
mk("skipper", "throw", 48, False, throw, notes="heaves a mimed sack over the rail")
mk("skipper", "surprised", 40, False, surprised, notes="steps back, hands up; holds")
mk("skipper", "eat", 60, True, eat, notes="sits on the deck (hips 0.04 above the base), munching from both hands")
mk("publius", "welcome", 48, True, welcome, notes="arms open, palms up, beckoning")
mk("publius", "gasp", 36, False, gasp, notes="hands to the cheeks, a step back; holds")
mk("publius", "amazed", 48, True, amazed, notes="leans in, hands half up, staring")
mk("elder", "lie_sick", 90, True, lie_sick, notes="lying in bed (actor on the mark at y = BED_Y, face='viewer'): body along "
   "x centred on the mark, head toward -x on the pillow, legs toward +x, face turned to the viewer; slow tossing")
mk("elder", "sit_up", 60, False, sit_up, notes="one-shot: sits up in bed (upper body pivots up about the hips, legs stay "
   "along the bed), turns to the viewer beaming, lifts his left hand; ends sitting up (keep face='viewer')")


_mode_build_nt = mode_build


def mode_build():
    _mode_build_nt()
    meta_p = os.path.join(ANIM, "clips.json")
    meta = json.load(open(meta_p))
    for cl in meta["clips"]:
        k = NT_H[cl["char"]] / 0.30
        if cl["clip"] == "wade":
            cl["naturalSpeed"] = round(WADE[0] * k / (WADE[2] * WADE[1] / FPS), 4)
        if cl["clip"] in ("hold_on",):
            cl["inPlace"] = True
    json.dump(meta, open(meta_p, "w"), indent=1)
    print("NT_BUILD_OK paul", len(meta["clips"]))


PROP_USE = {"paul_give_thanks": "bread", "paul_gather": "sticks", "paul_feed_fire": "sticks", "paul_shake_off": "viper"}


def mode_probe():
    """nt_animate's probe (workbench renders of each clip at 3 frames), with Paul's hand props hidden except in the
    clip that uses them (the timeline does the same)"""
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
        keep = PROP_USE.get(cl.action)
        for o in sc.objects:
            if o.type == 'MESH':
                prop_ = o.name.split("_", 1)[-1] in ("bread", "sticks", "viper")
                o.hide_render = not o.name.startswith(cl.ch + "_") or (prop_ and o.name != f"{cl.ch}_{keep}")
        frames = bake_clip(rig, cl)
        fr_list = [int(x) for x in os.environ.get("PL_PROBE_FRAMES", "").split(",") if x] or [0, cl.N // 2, cl.N]
        for fr in sorted({min(cl.N, max(0, x)) for x in fr_list}):
            apply_basis(rig, frames[fr][0]); bpy.context.view_layer.update()
            H = rig.H
            tgt = Vector((0, 0, H * 0.45))
            dist = H * 3.0 * float(os.environ.get("NT_PROBE_DIST", "1"))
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
