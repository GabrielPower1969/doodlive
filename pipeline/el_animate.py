"""Elijah and the Fire from Heaven skeletal animation (story pack `elijah`): assets/elijah/anim/{ahab,elijah,farmer,baal1,
baal2}.glb + clips.json + contact_sheet.png.

Every actor is a Babel body (pipeline/el_characters.py), so this script runs pipeline/bb_animate.py (The Tower of
Babel, which runs rs -> ls -> mi) in its own namespace with literal patches applied in memory (asserted; bb_animate.py
is never edited) and the actor ids renamed the way el_characters.py renames them (boss -> ahab, brick -> farmer,
strong -> elijah, lanky -> baal1, stocky -> baal2; Babel's mixer is not in this pack). Babel's clips of those bodies
are kept where docs/elijah/CONTRACT.md §4 lists them; the new clips are below:

  elijah  point, cup_ear (the v27 joke), sit_watch (on the seat rock, BENCH_SEAT), build (heave a stone up and set it
          on the altar), pray_up (kneeling, face and hands lifted), kneel_pray (bowed, for the rain), amazed_back (from
          the kneel: up and back, an arm up against the glare), cheer
  farmer  look_up (shading his eyes at the empty sky, the jar in his right hand), shake_jar (upside down, not a
          drop), look_down, carry_jar (a careful walk, the jar held in both hands), pour (lifts the jar and tips it
          over the altar), amazed (a little jump back, hands up)
  baal1/2 dance (a hopping, arm-waving travel round their altar), shout (hands cupped at the mouth, shouting up at the
          sky), flop (worn out, sits down hard, panting), peek (craning to see the wet altar), kneel; baal1 also
          gets Babel's boast

    python3 pipeline/el_animate.py all       # build + verify + contact sheet + freshness check
    EL_PROBE="elijah_pray_up:0,40:side,phone" python3 pipeline/el_animate.py probe
Intermediates: $EL_WORK/animation (default /tmp/elijah_work/animation).
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BB_PATH = os.path.join(HERE, "bb_animate.py")

IDS = {"boss": "ahab", "brick": "farmer", "strong": "elijah", "lanky": "baal1", "stocky": "baal2"}

PATCHES = [   # (old, new, expected count or None) on the bb_animate.py source, before the id renames
    ('SA = os.path.join(ROOT, "assets/babel")', 'SA = os.path.join(ROOT, "assets/elijah")', 1),
    ('SET_GLB=os.path.join(model, "shinar.glb")', 'SET_GLB=os.path.join(model, "carmel.glb")', 1),
    ('FACE_DIR=os.path.join(ROOT, "docs/babel/design/faces")', 'FACE_DIR=os.path.join(ROOT, "docs/elijah/design/faces")', 1),
    ('WORK=os.environ.get("BB_ANIM_WORK") or os.path.join(os.environ.get("BB_WORK", "/tmp/babel_work"), "animation"),',
     'WORK=os.environ.get("EL_ANIM_WORK") or os.path.join(os.environ.get("EL_WORK", "/tmp/elijah_work"), "animation"),', 1),
    ('ENV="BB_",', 'ENV="EL_",', 1),
    ('CHARS=("boss", "brick", "strong", "mixer", "lanky", "stocky"),', 'CHARS=("boss", "brick", "strong", "lanky", "stocky"),', 1),
    ('EXTRAS=("mixer", "lanky", "stocky"),', 'EXTRAS=("lanky", "stocky"),', 1),
    ('    "strong": [(("mantle1",), 70.0, 7.0, 0.30, 14.0)],', '    "strong": [(("cloak1",), 60.0, 6.5, 0.35, 16.0)],', 1),
    ('os.environ.get("BB_', 'os.environ.get("EL_', None),
    ('print("BB_', 'print("EL_', None),
    ('    skip = {"ground", "road", "brickYard", "hills"}', '    skip = {"ground", "path", "sea"}', 1),
    ('"The Tower of Babel - key poses', '"Elijah and the Fire from Heaven - key poses', 1),
    ('if not IN_BLENDER:\n    if __name__ == "__main__":\n        main_cli()\n    sys.exit(0) if __name__ == "__main__" else None',
     'if not IN_BLENDER:\n    raise _ElOutside()', 1),
    ('\n{"build": mode_build, "verify": mode_verify, "contact": mode_contact, "probe": mode_probe, "debug": mode_debug}[MODE]()',
     '\n_EL_MODES = {"build": mode_build, "verify": mode_verify, "contact": mode_contact, "probe": mode_probe, '
     '"debug": mode_debug}', 1),
]


def _patched():
    src = open(BB_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"bb_animate.py changed: {old[:80]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    for a, b in IDS.items():             # quoted ids only (as el_characters.py)
        src = re.sub(rf'"{a}(["._])', rf'"{b}\1', src)
    return src


class _ElOutside(Exception):
    """raised by the patched bb_animate source outside Blender, after its orchestration functions are defined"""


_EL_FILE = os.path.abspath(__file__)
try:
    exec(compile(_patched(), BB_PATH, "exec"), globals())
except _ElOutside:
    __file__ = _EL_FILE                  # run_blender re-runs __file__ inside Blender: this script, not bb_animate.py
    if __name__ == "__main__":
        main_cli()
    raise SystemExit(0)
__file__ = _EL_FILE

# ================================================================================================ Blender half
# the set's numbers (pipeline/el_carmel.py, docs/elijah/storyboard/story.py)
LORD_C = (0.22, -0.30)
ALTAR_TOP = 0.092
POUR_M = (0.35, -0.22)               # the farmer pours from here, facing the altar centre
PRAY_M = (0.09, -0.21)              # S09-S10 (story.py PRAY)
SEAT_M = (0.46, 0.15)
BAAL_C = (-0.27, -0.30)
V_WALK = 0.090
V_HOP = 0.070


def stand_base(rig, f, N, cycles=2, amp=0.8, spread=0.008):
    c = h_base(rig, f, N, cycles=cycles, amp=amp)
    stand_feet(rig, c, spread=spread)
    return c


def hand_on_hip(c, rig, side, w=1.0):
    sx = 1 if side == "L" else -1
    k = kH(rig)
    arm_ik(c, side, V(0.070 * sx, 0.165, 0.004) * k, V(1.0 * sx, -0.2, -0.6), "root", w)
    c[f"hand{side}.bend"] = lerp(c.get(f"hand{side}.bend", 6), 30, w)
    fingers(c, side, lerp(c.get(f"fingers{side}.curl", 22), 70, w))


# ---------------------------------------------------------------------------------------------- ELIJAH
reuse_mi("elijah", "friend1_cheer", name="cheer")


@reg("elijah", "point", 72, True, markers={"jab": 14},
     notes="points straight ahead at the altar he faces (the timeline turns him), the right arm out at shoulder "
           "height, a firm jab on `jab`, the left fist on his hip, weight on the front foot, small sure nods; face talk")
def elijah_point(rig, f, N):
    c = stand_base(rig, f, N, cycles=2, amp=0.6, spread=0.012)
    k = kH(rig)
    jab = bump(f, 10, 22) + 0.5 * bump(f, 46, 58)
    arm_ik(c, "R", V(-0.050, 0.300 + 0.004 * jab, 0.150 + 0.012 * jab) * k, V(-0.6, -0.8, 0.0), "root", 1.0)
    c["handR.bend"] = -6; fingers(c, "R", 45); c["forearmR.twist"] = -10
    hand_on_hip(c, rig, "L")
    c["spine.rx"] = 3 + 2 * jab; c["chest.ry"] = -10; c["hips.ry"] = -4
    c["head.rx"] = -2 + 4 * jab; c["head.ry"] = 6
    c["hips.tz"] = 0.004 + 0.003 * jab
    c["jaw.rx"] = 3 * bump(f, 8, 30)
    blink_ch(c, rig, f, N, [36])
    return c


@reg("elijah", "cup_ear", 60, True, markers={"lean": 12},
     notes="v27, with a twinkle: the right hand cupped behind his right ear, leaning over toward the prophets, "
           "the left hand on his hip, a cheeky little bounce, head tilted, grinning; face happy")
def elijah_cup_ear(rig, f, N):
    c = stand_base(rig, f, N, cycles=2, amp=0.5, spread=0.012)
    lean = 0.7 + 0.3 * wave(f, N, 2, -0.2)
    arm_ik(c, "R", V(-0.054, -0.014, -0.002), V(-0.7, -1.0, 0.3), "head", 1.0)
    c["handR.bend"] = -10; fingers(c, "R", 45); c["forearmR.twist"] = 20
    hand_on_hip(c, rig, "L")
    c["spine.rz"] = -6 * lean; c["chest.rz"] = -5 * lean; c["head.rz"] = -12 * lean
    c["hips.tx"] = 0.006 * lean; c["spine.rx"] = 6 * lean; c["head.rx"] = -2
    c["hips.ty"] = 0.003 * abs(math.sin(2 * math.pi * f / 30))
    c["jaw.rx"] = 2
    blink_ch(c, rig, f, N, [44])
    return c


@reg("elijah", "sit_watch", 120, True, seated=True,
     notes="sitting on the seat rock (BENCH_SEAT), legs a little apart, the right elbow on his knee and his chin on "
           "the fist, the left hand on the left knee; watching the dance, an amused slow head tilt, a tap of the "
           "left fingers; face kind")
def elijah_sit_watch(rig, f, N):
    c = seated_base(rig, f, N, "bench", cycles=2, amp=0.6, spread=0.020)
    cloak_seated(c, rig, 1.0, 22.0)                                                    # the hair cloak over the rock
    k = kH(rig)
    c["spine.rx"] = c.get("spine.rx", 0.0) + 12; c["chest.rx"] += 6
    arm_ik(c, "R", V(-0.006, -0.040, 0.034), V(-0.6, -0.9, 0.3), "head", 1.0)       # chin on the fist
    c["handR.bend"] = 30; fingers(c, "R", 80); c["forearmR.twist"] = 30
    arm_ik(c, "L", V(0.036, 0.086, 0.066) * k, V(0.8, -0.4, 0.2), "root", 1.0)       # hand on the knee
    c["handL.bend"] = -40; fingers(c, "L", 30 + 15 * bump(f, 60, 72) + 15 * bump(f, 74, 86))
    c["head.rz"] = 6 * wave(f, N, 1); c["head.ry"] = 8 * wave(f, N, 1, 0.3); c["neck.rx"] = 4
    blink_ch(c, rig, f, N, [30, 90])
    return c


BUILD_N = 96


@reg("elijah", "build", BUILD_N, True, markers={"grab": 14, "lift": 30, "set": 62},
     notes="builds the altar again: squats with a straight back, both hands under a big stone at his feet "
           "(`grab`), heaves it up to his chest (`lift`), a twist to his left, sets it down at knee height (`set`), "
           "straightens, wipes his brow; in place (no stone prop: the stones grow on the altar); face happy")
def elijah_build(rig, f, N):
    c = h_base(rig, f, N, cycles=1, amp=0.4)
    k = kH(rig)
    keys_sq = [(0, 0.0), (6, 0.0), (14, 1.0), (22, 1.0), (32, 0.25), (48, 0.20), (60, 0.85), (68, 0.80), (78, 0.0),
               (96, 0.0)]
    sq = K(keys_sq, f, N, True)
    hold = K([(0, 0), (14, 0), (18, 1), (64, 1), (70, 0), (96, 0)], f, N, True)        # holding the stone
    tw = K([(0, 0), (34, 0), (48, 1), (66, 1), (80, 0), (96, 0)], f, N, True)          # turn to his left to set it
    c["hips.ty"] = -0.075 * k * sq; c["hips.tz"] = -0.030 * sq; c["hips.rx"] = 26 * sq
    c["spine.rx"] = 10 * sq; c["chest.rx"] += 4 * sq; c["neck.rx"] = -8 * sq; c["head.rx"] = -10 * sq
    c["hips.ry"] = 18 * tw; c["chest.ry"] = 14 * tw; c["head.ry"] = 10 * tw
    stand_feet(rig, c, spread=0.020)
    # the stone between the hands: low at the feet (squat), at the chest (lifted), the hands either side of it
    lo = V(0.0, 0.040, 0.075) * k
    hi = V(0.0, 0.215, 0.070) * k
    st = vlerp(lo, hi, 1.0 - sq) if hold > 0.5 else lo
    st = rot_y(st, 26 * tw)
    gap = 0.034 * k
    side_ax = rot_y(V(1, 0, 0), 26 * tw)
    reach = 1.0 if hold > 0.01 else 0.6
    for side, sx in (("L", 1), ("R", -1)):
        arm_ik(c, side, st + side_ax * (gap * sx), V(0.9 * sx, -0.6, 0.2), "root", reach)
        c[f"hand{side}.bend"] = -20; fingers(c, side, 40)
        c[f"forearm{side}.twist"] = -40 * sx
    wipe = bump(f, 80, 94)
    if wipe > 0:
        arm_ik(c, "R", V(-0.010, 0.040, 0.050), V(-0.8, -0.3, -0.2), "head", wipe)
        c["handR.bend"] = lerp(-20, 10, wipe)
    c["jaw.rx"] = 5 * bump(f, 24, 40) + 3 * bump(f, 56, 66)
    c["eyelids.sy"] = 1.0 + 5.0 * bump(f, 24, 38)
    c["floorclamp"] = True
    blink_ch(c, rig, f, N, [88])
    return c


def pray_up_pose(rig, f, N):
    c = h_base(rig, f, N, cycles=2, amp=0.7)
    kneel_both(rig, c, 1.0, lean=0.0)
    cloak_seated(c, rig, 1.0, 35.0)
    lift = 0.85 + 0.15 * wave(f, N, 1)
    for side, sx in (("L", 1), ("R", -1)):
        arm_ik(c, side, V(0.120 * sx, 0.090 + 0.050 * lift, 0.120), V(0.9 * sx, -0.7, -0.2), "chest", 1.0)
        c[f"forearm{side}.twist"] = -80 * sx; c[f"hand{side}.bend"] = -22; fingers(c, side, 8)
    c["chest.rx"] += -6; c["neck.rx"] = -10; c["head.rx"] = -18 + 3 * wave(f, N, 2)
    c["spine.rx"] = c.get("spine.rx", 0.0) - 4
    c["floorclamp"] = True
    return c


@reg("elijah", "pray_up", 120, True, seated=True,
     notes="kneeling before the altar, upright, both arms lifted forward and up with the palms open to heaven, the "
           "face lifted, eyes closed, a slow breathing lift of the hands; face pray")
def elijah_pray_up(rig, f, N):
    c = pray_up_pose(rig, f, N)
    eyes(c, rig, 1.0)
    c["jaw.rx"] = 2 * bump(f, 20, 60) + 2 * bump(f, 70, 110)
    return c


reg("elijah", "kneel_pray", 120, True, seated=True,
    notes="on both knees, head bowed, hands folded at the chest, eyes closed (S12, praying for rain) [Babel boss "
          "kneel, the same function]")(kneel_pray_fn)


@reg("elijah", "amazed_back", 45, False, seated=True, markers={"rise": 6, "up": 20},
     notes="from pray_up: the fire falls; he rocks back and rises to his feet (`up`), stepping back, the right arm up "
           "against the glare (above the eyes), the left hand open toward the fire, mouth open in wonder; holds; "
           "face amazed")
def elijah_amazed_back(rig, f, N):
    a = pray_up_pose(rig, 0, 120)
    b = stand_base(rig, f, N, cycles=1, amp=0.3, spread=0.016)
    k = kH(rig)
    shade_eyes(b, rig, 1.0, "R")
    arm_ik(b, "L", V(0.100, 0.230, 0.110) * k, V(0.9, -0.6, -0.2), "root", 1.0)
    b["forearmL.twist"] = -70; b["handL.bend"] = -20; fingers(b, "L", 6)
    b["spine.rx"] = -6; b["chest.rx"] += -6; b["head.rx"] = -10; b["hips.tz"] = -0.012
    b["jaw.rx"] = 10
    w = ease_io((f - 2) / 18)
    c = mix(a, b, w)
    c["head.rx"] = c.get("head.rx", 0.0) + 4 * bump(f, 2, 14)
    c["eyelids.sy"] = 1.0
    c["floorclamp"] = True
    return c


# ---------------------------------------------------------------------------------------------- FARMER
def jar_in_right(c, rig, w=1.0, at=None):
    """the jar hangs from his right fist by its handle (jug bone, handR)"""
    k = kH(rig)
    arm_ik(c, "R", at if at is not None else V(-0.080, 0.150, 0.030) * k, V(-0.8, -0.5, -0.3), "root", w)
    fingers(c, "R", 80); c["handR.bend"] = 6


@reg("farmer", "look_up", 96, True, props=["jug"],
     notes="S01: looks up at the hot empty sky, the left hand shading his eyes, the empty jar hanging from his right "
           "hand, a slow tired sway, a sigh at the shoulders; face look_up")
def farmer_look_up(rig, f, N):
    c = stand_base(rig, f, N, cycles=2, amp=0.8)
    shade_eyes(c, rig, 1.0, "L")
    jar_in_right(c, rig)
    c["jug.tilt"] = 4 * wave(f, N, 2)
    c["neck.rx"] = -10; c["head.rx"] = -16 + 2 * wave(f, N, 1)
    c["head.ry"] = 10 * wave(f, N, 1, 0.25)
    s = bump(f, 50, 80)
    c["shoulderL.raise"] += 4 * s; c["shoulderR.raise"] += 4 * s; c["chest.rx"] += 2 * s
    blink_ch(c, rig, f, N, [30, 70], slow=1.4)
    return c


@reg("farmer", "shake_jar", 48, True, props=["jug"], markers={"shake": 12},
     notes="holds the jar up in front of his face upside down and shakes it: not one drop; the left hand cupped "
           "underneath to catch it, peering in; face gulp")
def farmer_shake_jar(rig, f, N):
    c = stand_base(rig, f, N, cycles=1, amp=0.5)
    k = kH(rig)
    sh = math.sin(2 * math.pi * f / 8)
    arm_ik(c, "R", V(-0.030 + 0.006 * sh, 0.300 + 0.004 * sh, 0.080) * k, V(-0.8, -0.4, -0.3), "root", 1.0)
    fingers(c, "R", 80); c["handR.bend"] = 10
    c["jug.tilt"] = 150 + 10 * sh
    c["jug.axis"] = V(1, 0, 0)
    arm_ik(c, "L", V(0.030, 0.240, 0.070) * k, V(0.9, -0.8, -0.1), "root", 1.0)
    c["forearmL.twist"] = -75; c["handL.bend"] = -18; fingers(c, "L", 20)
    c["head.rx"] = -8; c["neck.rx"] = -2; c["head.rz"] = 6
    c["jaw.rx"] = 3
    blink_ch(c, rig, f, N, [30])
    return c


@reg("farmer", "look_down", 72, True,
     notes="S03: nobody answers Elijah: eyes down at his feet, shoulders slumped, hands clasped low, a small shuffle "
           "of the weight; face whisper")
def farmer_look_down(rig, f, N):
    c = stand_base(rig, f, N, cycles=2, amp=0.6)
    hands_clasped(c, rig, V(0.0, 0.130, 0.040) * kH(rig), w=1.0)
    c["neck.rx"] = 14; c["head.rx"] = 14 + 2 * wave(f, N, 1); c["spine.rx"] = 6
    c["shoulderL.raise"] -= 4; c["shoulderR.raise"] -= 4
    c["head.ry"] = 6 * wave(f, N, 1, 0.3)
    blink_ch(c, rig, f, N, [20, 56], slow=1.5)
    return c


CARRY_N = 32
CARRY = (V_WALK * 0.5 * CARRY_N / 30.0, 0.55)


@reg("farmer", "carry_jar", CARRY_N, True, phase=False, props=["jug"], markers={"contactL": 0, "contactR": 16},
     speed=CARRY,
     notes="hurries with the full jar: short careful steps, the jar held against his belly in both hands (right on "
           "the handle, left under it), leaning back a little under the weight, eyes on the jar")
def farmer_carry_jar(rig, f, N):
    L, duty = CARRY
    c = h_base(rig, f, N, cycles=1, amp=0.5)
    g = gait(rig, f, N, L=L, lift=0.010, duty=duty, heel=8, toeoff=16)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    k = kH(rig)
    c["hips.ty"] = -0.004 + 0.003 * math.cos(2 * ph - 0.5)
    c["spine.rx"] = -4; c["chest.rx"] += -3; c["neck.rx"] = 8; c["head.rx"] = 8
    c["hips.rz"] = 3 * math.cos(ph); c["chest.rz"] = -2 * math.cos(ph - 0.5); c["hips.ry"] = 2 * math.sin(ph)
    bob = 0.004 * math.cos(2 * ph - 0.9)
    arm_ik(c, "R", V(-0.026, 0.170 + bob, 0.070) * k, V(-0.8, -0.5, -0.3), "root", 1.0)
    fingers(c, "R", 80); c["handR.bend"] = 6
    c["jug.tilt"] = 2 * math.sin(ph)
    arm_ik(c, "L", V(0.012, 0.120 + bob, 0.080) * k, V(0.8, -0.6, -0.2), "root", 1.0)
    c["forearmL.twist"] = -70; c["handL.bend"] = -20; fingers(c, "L", 30)
    blink_ch(c, rig, f, N, [10])
    return c


PJ_N = 72
PJ_A, PJ_B = 20, 58


@reg("farmer", "pour", PJ_N, False, props=["jug"], markers={"lift": 6, "pour": PJ_A, "stop": PJ_B},
     notes="facing the altar: lifts the jar in both hands, steps in on his toes and tips it out over the altar (`pour` "
           "0.67 s ... `stop` 1.93 s: the timeline plays water_pour on the altar), a little shake to empty it, then "
           "rights it and lowers it; holds")
def farmer_pour(rig, f, N):
    c = h_base(rig, f, N, cycles=1, amp=0.4)
    k = kH(rig)
    up = ease_io((f - 2) / 14) * (1 - ease_io((f - PJ_B - 2) / 10))
    rest = V(-0.026, 0.170, 0.070) * k
    over = V(-0.010, 0.270, 0.120) * k
    arm_ik(c, "R", vlerp(rest, over, up), V(-0.8, -0.5, -0.3), "root", 1.0)
    fingers(c, "R", 80); c["handR.bend"] = 6
    tilt = ease_io((f - PJ_A + 6) / 8) * (1 - ease_io((f - PJ_B) / 8))
    c["jug.tilt"] = 95 * tilt + 6 * tilt * math.sin(2 * math.pi * f / 10)
    c["jug.axis"] = V(1, 0, 0)
    arm_ik(c, "L", vlerp(V(0.012, 0.120, 0.080) * k, V(0.030, 0.250, 0.120) * k, up), V(0.8, -0.6, -0.2), "root", 1.0)
    c["forearmL.twist"] = -70; c["handL.bend"] = -20; fingers(c, "L", 30)
    c["spine.rx"] = 10 * up; c["neck.rx"] = 6 * up; c["head.rx"] = 10 * up; c["hips.tz"] = 0.008 * up
    toe = ease_io((f - 4) / 10) * (1 - ease_io((f - PJ_B) / 8))
    c["hips.ty"] = 0.012 * toe
    stand_feet(rig, c, spread=0.010, pitchL=24 * toe, pitchR=24 * toe)
    c["jaw.rx"] = 3 * bump(f, 24, 54)
    blink_ch(c, rig, f, N, [64], loop=False)
    return c


@reg("farmer", "amazed", 36, False, markers={"jump": 4, "land": 14},
     notes="the fire falls: he jumps back in alarm (a little hop), hands up by his face (palms out, eyes clear), "
           "knees knocking, mouth open; holds; face fright")
def farmer_amazed(rig, f, N):
    a = listen_fn(rig, 0, 96)
    b = brick_alarm(rig, f, N)
    jump(b, rig, f, 4, 14, 0.014, crouch=0.008)
    b["hips.tz"] = -0.012 * ease_io((f - 4) / 10)
    c = mix(a, b, ease_io((f - 1) / 6))
    c["eyelids.sy"] = 1.0
    c["floorclamp"] = True
    return c


# ---------------------------------------------------------------------------------------------- BAAL'S PROPHETS
reg("baal1", "boast", 72, True,
    notes="chest out, thumbs at the chest, chin up, rocking on his heels [Babel stocky boast, boast_fn]")(boast_fn)

DANCE_N = {"baal1": 24, "baal2": 20}


def dance_stride(ch):
    return (V_HOP * 0.5 * DANCE_N[ch] / 30.0, 0.42)


def dance_fn(rig, f, N):
    """a hopping skip round the altar: knees lifted high, a bounce on each step, both arms flung up and waving at the
    sky in turn, head back, mouth open (chanting)"""
    L, duty = dance_stride(rig.ch)
    c = h_base(rig, f, N, cycles=1, amp=0.6)
    g = gait(rig, f, N, L=L, lift=0.026, duty=duty, heel=6, toeoff=24, lift_shape=0.8)
    legs_ik_channels(c, g)
    ph = 2 * math.pi * f / N
    k = kH(rig)
    c["hips.ty"] = 0.006 + 0.008 * abs(math.sin(ph))
    c["hips.rz"] = 5 * math.cos(ph); c["chest.rz"] = -6 * math.cos(ph - 0.4); c["hips.ry"] = 6 * math.sin(ph)
    c["spine.rx"] = -4; c["chest.rx"] += -6; c["neck.rx"] = -8; c["head.rx"] = -12
    for side, sx, off in (("L", 1, 0.0), ("R", -1, math.pi)):
        s = 0.5 + 0.5 * math.sin(ph + off)
        arm_ik(c, side, V((0.090 + 0.030 * s) * sx, 0.330 + 0.090 * s, 0.040 + 0.020 * s) * k,
               V(0.9 * sx, -0.3, -0.4), "root", 1.0)
        c[f"forearm{side}.twist"] = -60 * sx; c[f"hand{side}.bend"] = -20 + 30 * s; fingers(c, side, 6)
    c["jaw.rx"] = 6 + 4 * abs(math.sin(ph))
    blink_ch(c, rig, f, N, [8])
    return c


for _g in ("baal1", "baal2"):
    reg(_g, "dance", DANCE_N[_g], True, phase=False, markers={"contactL": 0, "contactR": DANCE_N[_g] // 2},
        speed=dance_stride(_g),
        notes="a hopping skip (V_HOP 0.07 u/s): knees high, a bounce each step, both arms flung up and waving at the sky "
              "in turn, head back, chanting; comic, never mocking")(dance_fn)


def shout_fn(rig, f, N):
    c = stand_base(rig, f, N, cycles=2, amp=0.6, spread=0.014)
    for side, sx in (("L", 1), ("R", -1)):
        arm_ik(c, side, V(0.026 * sx, -0.050, 0.050), V(0.9 * sx, -0.5, 0.2), "head", 1.0)
        c[f"hand{side}.bend"] = -10; fingers(c, side, 25); c[f"forearm{side}.twist"] = -30 * sx
    sh = sum(bump(f, a0, a0 + 14) for a0 in (4, 22, 40))
    c["spine.rx"] = -8 - 4 * sh; c["chest.rx"] += -6 - 3 * sh; c["neck.rx"] = -10; c["head.rx"] = -14 - 4 * sh
    c["hips.ty"] = 0.010 * sh
    stand_feet(rig, c, spread=0.014, pitchL=20 * sh, pitchR=20 * sh)
    c["jaw.rx"] = 4 + 10 * sh
    blink_ch(c, rig, f, N, [30])
    return c


reg(("baal1", "baal2"), "shout", 60, True,
    notes="both hands cupped round his mouth, leaning back and shouting up at the sky, up on his toes on each "
          "shout (three per loop); face shock")(shout_fn)


FLOP_N = 90


def flop_fn(rig, f, N):
    """worn out: knees give, he sits down hard on the ground (legs out, both hands planted behind), head back,
    panting"""
    a = stand_base(rig, f, N, cycles=1, amp=0.3)
    a["hips.ty"] = -0.016 * ease_io((f - 2) / 6)
    b = h_base(rig, f, N, cycles=3, amp=0.9)
    seat_legs(rig, b, "out", kneeL=0.35, kneeR=0.25)
    hand_back_ground(b, "R"); hand_back_ground(b, "L")
    pant = math.sin(2 * math.pi * f / 15)
    b["spine.rx"] = b.get("spine.rx", 0.0) - 12; b["chest.rx"] += -6 + 2 * pant
    b["neck.rx"] = -10; b["head.rx"] = -14 + 3 * pant
    b["jaw.rx"] = 8 + 3 * pant
    b["coatfollow"] = 0.0
    w = ease_io((f - 4) / 14)
    c = mix(a, b, w)
    c["hips.ty"] = c.get("hips.ty", 0.0) + 0.006 * bump(f, 16, 24)
    c["floorclamp"] = True
    blink_ch(c, rig, f, N, [50], loop=False, slow=1.6)
    return c


reg(("baal1", "baal2"), "flop", FLOP_N, False, seated=True, markers={"bump": 18},
    notes="worn out after a day of shouting: the knees give and he sits down hard (`bump`), legs out, both hands "
          "planted behind, head back, panting; holds; face sleepy")(flop_fn)


def peek_fn(rig, f, N):
    c = stand_base(rig, f, N, cycles=2, amp=0.6, spread=0.012)
    shade_eyes(c, rig, 1.0, "L")
    hand_on_hip(c, rig, "R")
    crane = 0.7 + 0.3 * wave(f, N, 2)
    c["spine.rx"] = 10 * crane; c["chest.rx"] += 6 * crane; c["neck.rx"] = -6; c["head.rx"] = -4
    c["hips.tz"] = -0.008; c["head.ry"] = 14 * wave(f, N, 1, 0.2); c["head.rz"] = 8 * wave(f, N, 1)
    stand_feet(rig, c, spread=0.012, pitchL=14 * crane, pitchR=14 * crane)
    c["hips.ty"] = 0.006 * crane
    blink_ch(c, rig, f, N, [36])
    return c


reg(("baal1", "baal2"), "peek", 72, True,
    notes="up on his toes, craning forward, a hand shading his eyes, peering at the soaking altar, head tilting "
          "this way and that; face puzzled")(peek_fn)

reg(("baal1", "baal2"), "kneel", 120, True, seated=True,
    notes="S11: on both knees, head bowed, hands folded, eyes closed [Babel boss kneel, kneel_pray_fn]")(kneel_pray_fn)


# ---------------------------------------------------------------------------------------------- the contract
def contract_clips():
    return {
        "elijah": ["idle", "walk", "talk", "wave", "point", "cup_ear", "sit_watch", "build", "pray_up", "kneel_pray",
                   "amazed_back", "cheer"],
        "ahab": ["idle", "angry_talk", "kneel", "cheer", "walk", "talk", "wave"],
        "farmer": ["idle", "listen", "cheer", "kneel_pray", "amazed", "look_up", "shake_jar", "look_down", "carry_jar",
                   "pour", "walk", "wave"],
        "baal1": ["idle", "walk", "shrug", "duck", "scratch_head", "dance", "boast", "shout", "flop", "peek", "kneel",
                  "listen", "puff"],
        "baal2": ["idle", "walk", "puff", "duck", "boast", "dance", "shout", "flop", "peek", "kneel", "listen"]}


_WANT = contract_clips()
CLIPS[:] = [c for c in CLIPS if c.ch in _WANT and c.name in _WANT[c.ch]]
PROPS = ("jug",)


def stage_of(cl):
    """the altar clips are staged on their story marks with the real set; everything else in the open middle"""
    if cl.ch == "farmer" and cl.name == "pour":
        return (POUR_M[0], POUR_M[1], yaw_to(POUR_M, LORD_C), 0.0, True)
    if cl.ch == "elijah" and cl.name in ("pray_up", "amazed_back"):
        return (PRAY_M[0], PRAY_M[1], yaw_to(PRAY_M, LORD_C), 0.0, True)
    if cl.ch == "elijah" and cl.name == "sit_watch":
        return (SEAT_M[0], SEAT_M[1], yaw_to(SEAT_M, BAAL_C), 0.0, True)
    return (OPEN[0], OPEN[1], 0.0, 0.0, False)


_EL_MODES[MODE]()
