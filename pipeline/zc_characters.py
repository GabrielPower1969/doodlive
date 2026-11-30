"""Zacchaeus (story pack `zacchaeus`): characters zacchaeus, jesus (printed) + baker, farmer (fixed paint, not printed).

Contract: docs/zacchaeus/CONTRACT.md §1-§4, look: docs/zacchaeus/DESIGN.md §1, notes for Animation:
docs/zacchaeus/RIG.md.

The pe_characters.py method: this script runs pipeline/ls_characters.py (The King Who Serves, which runs
mi_characters.py + story_kit/characters.py) in its own namespace with literal patches applied in memory (asserted, so a
change upstream fails loudly), plus two injected blocks of new code:
  * zacchaeus: NEW printed character (`build_zacchaeus`, below): the Miracles friend body at the shortest and roundest
    in the library (0.27 = 1.31 m, bodyX 1.25, belly), short dark hair under a small cream turban with a gold band and
    a gold knot, a short neat beard (The King Who Serves' James beard), an ankle-length purple robe with long sleeves,
    gold trim at the hem and both cuffs, a wide red sash (two wraps, a hanging end) with a fat brown money pouch on the
    right hip (spring bone `pouch`, the money changer's pouch), pointed red slippers. Printed regions: skin, hair, robe,
    trim, sash, pouch, turban, slippers. Seven new face decals: smug, talk, sad, amazed, joy, laugh, sorry.
  * jesus: the Real Miracles Jesus with The King Who Serves' prop bones (all hidden), unchanged.
  * baker = The King Who Serves `seller1` rig and paint, farmer = `seller2` (ids kept as seller1 / seller2 inside this
    script and the GLBs; the timeline actors `baker` / `farmer` load them, CONTRACT §2).
Neither ls_characters.py nor mi_characters.py is edited.

Run (repo root), same modes as ls_characters.py:
  python3 pipeline/zc_characters.py all          # faces, build (+ extras), proof, preview, uvcheck, posetest, verify, compose
  python3 pipeline/zc_characters.py faces
  blender -b --factory-startup --python-exit-code 1 --python pipeline/zc_characters.py -- build|extras|preview|verify
Work files: $ZC_WORK/chars (default /tmp/zacchaeus_work/chars).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LS_PATH = os.path.join(HERE, "ls_characters.py")
_PURPLE, _GOLD, _RED, _CREAM = "#7A4FA0", "#D9A93A", "#C2453A", "#F1E3C4"

# ------------------------------------------------------------------------------------------ injected: faces, tables
# (runs right after the expression tables, before the non-Blender mode dispatch)
FACES_BLOCK = r'''
# ---- zacchaeus (zc_characters.py): his tables and his seven faces
PROPS["zacchaeus"] = {}
BUDGET["zacchaeus"] = 25000
SWATCHES["zacchaeus"] = {}
ANCHORS["zacchaeus"] = {}
EXPRESSIONS["zacchaeus"] = ["smug", "talk", "sad", "amazed", "joy", "laugh", "sorry"]
DEFAULT_EXPR["zacchaeus"] = "smug"
CLIP_EXPRESSION["zacchaeus"] = {
    "idle": "smug", "walk": "smug", "run": "amazed", "talk": "talk", "count_coins": "smug", "shoo": "smug",
    "sad_sit": "sad", "amazed": "amazed", "hop": "amazed", "think": "talk", "climb_up": "joy", "peek": "joy",
    "cower": "amazed", "climb_down": "joy", "cheer": "joy", "promise": "joy", "give_back": "laugh", "laugh": "laugh",
    "wave": "joy", "sorry": "sorry"}
for _k in ("jesus", "zacchaeus"):
    CLIP_EXPRESSION.setdefault(_k, {})
CLIP_EXPRESSION["jesus"].update({"look_up": "look_up", "call_up": "smile"})
LS_LOOK["zacchaeus"] = dict(bcol=(42, 30, 22, 255), iris=(96, 64, 40), bw=0.056, nose=0.040, blush=0.36)
_ls_face_params_orig = ls_face_params


def ls_face_params(base):
    inner = _ls_face_params_orig(base)

    def fp(key, ex):
        if key != "zacchaeus":
            return inner(key, ex)
        E, Bp, Bl, Br, M, o = base("friend", "talk" if ex == "talk" else "happy")
        if ex == "smug":            # chin up, half lids, a sideways smirk: counting his extra coins
            E.update(top=0.52, bot=0.74, look=(0.35, 0.10), tilt=0.10); Bp.update(raise_=0.074, arch=0.46)
            M.update(kind="smirk", wd=0.084, side=1.0, jaw=0.0); o.update(bl=150, crow=1)
        elif ex == "talk":
            M.update(wd=0.084); o.update(bl=160)
        elif ex == "sad":           # alone behind his table
            E.update(top=0.78, bot=0.86, look=(0.0, -0.40)); Bp.update(inner=0.052, raise_=0.070, arch=0.03, outer=-0.026)
            M.update(kind="frown", wd=0.066, jaw=0.0); o.update(bl=90, crow=0)
        elif ex == "amazed":        # Jesus knows my name
            E.update(top=1.34, bot=1.12, pupil=0.36, lid=0.06, tilt=0.0); Bp.update(raise_=0.124, arch=0.66)
            M.update(kind="o", wd=0.064, jaw=0.30); o.update(bl=120, crow=0)
        elif ex == "joy":           # the most beaming face in the library
            E.update(mode="happy"); Bp.update(raise_=0.100, arch=0.62)
            M.update(kind="grin", wd=0.122, jaw=0.32); o.update(bl=220, crow=3)
        elif ex == "laugh":
            E.update(mode="happy"); Bp.update(raise_=0.090, arch=0.55)
            M.update(kind="grin", wd=0.108, jaw=0.24); o.update(bl=190, crow=2)
        elif ex == "sorry":         # apologising with a smile: brows up in the middle, eyes soft, a small smile
            E.update(top=0.84, bot=0.88, look=(0.30, -0.45)); Bp.update(inner=0.056, raise_=0.084, arch=0.08, outer=-0.022)
            M.update(kind="smile", wd=0.080); o.update(bl=180, crow=1)
        return E, Bp, Bl, Br, M, o
    return fp
'''

# ------------------------------------------------------------------------------------------ injected: the builder
BUILD_BLOCK = r'''

def build_zacchaeus(C):
    """Zacchaeus, printed (DESIGN.md §1): friend body + turban, beard, ankle robe with gold trim, red sash, pouch,
    pointed slippers."""
    ch = C.ch; fs = FRIEND[ch]; bx = fs["bodyX"]
    s = C.s; L = C.L; H = C.H; S = C.S; k = s["k"]
    nb = s["neckBase"]; wy = s["waistY"]; chestY = s["chestY"]
    cb = L["brow"] + 0.26 * H
    back = L["chin"] + 0.05 * H; sides = L["eye"] - 0.04 * H

    def rim(u):
        uu = mirror_u(u)
        return table([(0.00, cb), (0.08, cb - 0.01 * H), (0.13, L["brow"] + 0.14 * H), (0.17, L["eye"] + 0.08 * H),
                      (0.22, sides), (0.30, lerp(sides, back, 0.5)), (0.40, back), (0.50, back)], uu)[0]

    def cull(p):
        u = head_u(C, p); uu = mirror_u(u)
        if p.y < nb - 0.0060 * S or p.y > cb + 0.004 * S:
            return True
        return uu > 0.15 and p.y > rim(u) + 0.0045 * S
    skeleton(C)
    build_head(C, cull)

    def thick(u, y):
        uu = mirror_u(u)
        return (0.0026 + 0.0012 * smoothstep(L["eye"], L["top"], y) + 0.0006 * smoothstep(0.15, 0.40, uu)) * S

    def mess(u, y):
        return 0.0007 * S * (0.5 + 0.5 * math.cos(2 * math.pi * (u * 15 + 0.3 * math.sin(y * 300)))) \
            * smoothstep(L["top"] - 0.04 * H, L["eye"], y)
    hair_shell(C, rim, thick, "hair", "hair", plumb=lambda uu: smoothstep(0.30, 0.42, uu) * 0.5, tuck_front=0.15,
               grooves=36, groove_amp=0.00035, curls=mess, NU=26, NV=6, top_extra=0.0004)
    _extra_beard(C, "short")
    # ---- small cream turban: a squat rounded wrap sitting low on the brow, a gold band and a gold knot in front
    cg = Cage(); wfn = C.w(["head"])
    by = cb - 0.08 * H
    prof = [(-0.0050 * S, 1.07), (0.0, 1.12), (0.006 * S, 1.13), (0.013 * S, 1.08), (0.020 * S, 0.96),
            (0.026 * S, 0.78), (0.030 * S, 0.52), (0.032 * S, 0.26), (0.0328 * S, 0.0)]
    head_lathe(C, by, prof, 22, wfn, "turban", 0, cg, extra_x=0.0040 * S, extra_f=0.0032 * S, extra_b=0.0044 * S,
               tilt=math.radians(8))
    C.add("turban", cg, subdiv=1)
    cgb = Cage(); path = []
    for i in range(48):
        u = i / 48
        y = by + 0.0042 * S + 0.0016 * S * math.cos(2 * math.pi * u)
        ph, n = hair_pt(C, u, y, 0.0068 * S)
        path.append(ph)
    twisted_ring(cgb, path, 0.0050 * S, 0.0018 * S, wfn, "trim", 0, N=8, twist=0.0, ref=V(0, 1, 0))
    kp, kn = hair_pt(C, 0.0, by + 0.010 * S, 0.0080 * S)
    blob(cgb, kp, 0.0046 * S, 0.0050 * S, 0.0030 * S, wfn, "trim", 0, NU=10, NV=6)
    C.add("turbanBand", cgb, subdiv=0, piece_as="turban")
    # ---- ankle-length purple robe, long sleeves, round belly
    hemT = 0.034 * k
    RT = cut_rows(scale_rows(KING_ROBE, k, k * bx), hemT)
    yb = wy - 0.016 * S
    RT = [(y, hw * (1 + 0.04 * math.exp(-((y - chestY) / 0.025) ** 2)) + 0.0060 * S * math.exp(-((y - yb) / 0.034) ** 2),
           zf + 0.0200 * S * math.exp(-((y - yb) / 0.040) ** 2),
           zb - 0.0030 * S * math.exp(-((y - yb) / 0.034) ** 2)) for y, hw, zf, zb in RT]
    RT[0] = (RT[0][0] - 0.0036 * S, RT[0][1] * 1.14) + RT[0][2:]
    RT[1] = (RT[1][0] - 0.0024 * S, RT[1][1] * 1.05) + RT[1][2:]
    sb = min(1.15, bx)
    sleeve_t = [(0.004, 0.0126 * sb), (0.014, 0.0124 * sb), (0.030, 0.0118 * sb), (0.048, 0.0114 * sb),
                (0.062, 0.0116 * sb), (0.074, 0.0122 * sb), (0.084, 0.0130 * sb), (0.094, 0.0136 * sb)]
    build_robe(C, RT, sleeve_t, None, nf=12, fold_amp=0.0012, sleeve_fold=0.0007, reg="robe", name="robe", N=36,
               step=0.0074)
    C.tunic_rows = C.robe_rows
    # gold trim: a rolled band round the hem and round both cuffs
    cgt = Cage(); wsk = skirt_weights(C)
    for yy, off in ((hemT + 0.0068 * S, 0.0018 * S),):                # one broad band (>= 6 px on the print)
        ring = [shell_point(C.robe_rows, yy, 2 * math.pi * j / 64, off) for j in range(64)]
        ring.append(ring[0])
        tube(cgt, ring, [(0.0062 * S, 0.0018 * S)] * len(ring), 8, wsk, "trim", 0, ref=V(0, 1, 0))
    C.add("hemTrim", cgt, subdiv=0)
    cgc = Cage()
    for side in "LR":
        cuff_ring(C, side, 0.088, 0.0138 * sb, cgc, "trim", th=(0.0052, 0.0020), n=24)
    C.add("cuffs", cgc, subdiv=0, piece_as="trim")
    for side in "LR":
        build_forearm_hand(C, side, 0.040)
        build_leg(C, side, 0.0110 * C.S, "slippers", pointy=0.75, top_y=0.062)
    # ---- wide red sash: two wraps and a hanging end (stiff on the hips), then the money pouch on the right hip
    bw = wy - 0.012 * S
    wrap_band(C, "sashA", "sash", bw - 0.0150 * S, bw + 0.0010 * S, 0.0024, 0.0016, 0.0007, 1.5, phase=0.5, NA=48)
    C.parts[-1]["piece_as"] = "sash"
    wrap_band(C, "sashB", "sash", bw - 0.0020 * S, bw + 0.0130 * S, 0.0030, 0.0016, 0.0007, 1.5, phase=2.3, NA=48)
    C.parts[-1]["piece_as"] = "sash"
    hanging_end(C, "sashEnd", "sash", -0.0130 * S, bw - 0.004 * S, bw - 0.052 * S, 0.0050, "belt1", off=0.0046)
    C.parts[-1]["piece_as"] = "sash"
    _rename_bone(C, "belt1", "hips")
    hw, zf, zb = table(C.tunic_rows, bw)
    a = -0.80
    top = shell_point(C.tunic_rows, bw - 0.008 * S, a, 0.0060 * S)
    C.B["pouch"] = (top.copy(), top + V(-0.002 * S, -0.022 * S, 0.003 * S), "hips")
    wp = lambda p: {"pouch": 1.0}
    cgp = Cage()
    pc = top + V(-0.0020 * S, -0.0140 * S, 0.0046 * S)
    blob(cgp, pc, 0.0104 * S, 0.0116 * S, 0.0086 * S, wp, "pouch", 0, NU=12, NV=7)
    blob(cgp, top + V(-0.0008 * S, -0.0030 * S, 0.0018 * S), 0.0046 * S, 0.0024 * S, 0.0038 * S, wp, "pouch", 0, NU=8, NV=4)
    blob(cgp, top + V(-0.0008 * S, -0.0004 * S, 0.0020 * S), 0.0022 * S, 0.0022 * S, 0.0022 * S, wp, "sash", 0, NU=8, NV=4)
    C.add("pouch", cgp, subdiv=0)


BUILDERS["zacchaeus"] = build_zacchaeus
'''

PATCHES = [   # (old, new, expected count) applied to the ls_characters.py source before it runs here
    ('LS_WORK = os.environ.get("LS_WORK", "/tmp/lastsupper_chars/work")',
     'LS_WORK = os.path.join(os.environ.get("ZC_WORK", "/tmp/zacchaeus_work"), "chars")', 1),
    ('"assets/lastsupper/', '"assets/zacchaeus/', None),
    ('"docs/lastsupper/', '"docs/zacchaeus/', None),
    ('ENV = "LS_"', 'ENV = "ZC_"', 1),
    ('PAGE_MATERIAL = "ls_page"', 'PAGE_MATERIAL = "zc_page"', 1),
    ('REGIONS_KEY = "ls_regions"', 'REGIONS_KEY = "zc_regions"', 1),
    ('"ls_extras_paint"', '"zc_extras_paint"', 2),
    ('CHARS = ("donkey", "jesus", "peter")', 'CHARS = ("zacchaeus", "jesus")', 1),
    ('DISCIPLES = ("john", "james", "andrew")', 'DISCIPLES = ()', 1),
    ('QUADS = ("donkey",)', 'QUADS = ()', 1),
    ('"seller1": ["apron1"], "seller2": ["pouch"]}', '"seller1": ["apron1"], "seller2": ["pouch"], "zacchaeus": ["pouch"]}', 1),
    ('"seller1": 0.33, "seller2": 0.35}', '"seller1": 0.33, "seller2": 0.35, "zacchaeus": 0.285}', 1),
    ('DEFAULT_SHEET = {"donkey": (-0.32, 0.015), "jesus": (0.0, 0.015), "peter": (0.32, 0.015)}',
     'DEFAULT_SHEET = {"zacchaeus": (-0.32, 0.015), "jesus": (0.0, 0.015)}', 1),
    ('"tunic": "#7E4A86", "belt": _TAN, "sandals": _SANDAL,', '"tunic": "#7E8A4A", "belt": _TAN, "sandals": _SANDAL,', 1),   # seller2 = the farmer: olive, not a second purple
    ('"cap": "#9C3A3A", "pouch": "#8A5A3B"}}',
     '"cap": "#C9A15A", "pouch": "#8A5A3B"},\n'
     f'           "zacchaeus": {{"skin": "#D9A07A", "hair": "#2A1E16", "robe": "{_PURPLE}", "trim": "{_GOLD}", '
     f'"sash": "{_RED}", "pouch": "#8A5A3B", "turban": "{_CREAM}", "slippers": "{_RED}"}}}}', 1),
    ('    "band": ("头巾", "head cloth")})',
     '    "band": ("头巾", "head cloth"), "robe": ("长袍", "robe"), "trim": ("金边", "gold trim"),\n'
     '    "sash": ("腰带", "sash"), "turban": ("头巾帽", "turban"), "slippers": ("尖头鞋", "pointed slippers")})', 1),
    ('    "seller2": dict(k=0.880, bodyX=0.80, belly=0.0, hair="cap"),      # thin, long nose, pointed beard, felt cap, 0.35\n',
     '    "seller2": dict(k=0.880, bodyX=0.80, belly=0.0, hair="cap"),      # thin, long nose, pointed beard, felt cap, 0.35\n'
     '    "zacchaeus": dict(k=0.760, bodyX=1.25, belly=1.0, hair="short"),  # printed, the shortest and roundest, 0.27\n', 1),
    ('EYE.update({e: (0.405, 0.320, 0.222) for e in EXTRAS})',
     'EYE.update({e: (0.405, 0.320, 0.222) for e in EXTRAS + ("zacchaeus",)})', 1),
    ('    "seller2": dict(bcol=(40, 30, 24, 255), iris=(80, 60, 40), bw=0.046, nose=0.046, blush=0.31),\n',
     '    "seller2": dict(bcol=(40, 30, 24, 255), iris=(80, 60, 40), bw=0.046, nose=0.046, blush=0.31),\n'
     '    "zacchaeus": dict(bcol=(42, 30, 22, 255), iris=(96, 64, 40), bw=0.056, nose=0.040, blush=0.36),\n', 1),
    ('("jesus", "peter", "donkey") + EXTRAS', '("jesus", "zacchaeus") + EXTRAS', None),
    ('    copied = []\n    for ch in ("jesus", "peter"):', '    copied = []\n    for ch in ("jesus",):', 1),
    ('os.environ.get("LS_ONLY"', 'os.environ.get("ZC_ONLY"', None),
    ('os.environ.get("LS_NO_EXTRAS")', 'os.environ.get("ZC_NO_EXTRAS")', 1),
    ('"generatedBy": "pipeline/ls_characters.py"', '"generatedBy": "pipeline/zc_characters.py (via ls_characters.py)"', None),
    ('\n\nif not IN_BLENDER:\n    if __name__ == "__main__":', FACES_BLOCK + '\n\nif not IN_BLENDER:\n    if __name__ == "__main__":', 1),
    ('BUILDERS.update({e: build_extra for e in EXTRAS})\n', 'BUILDERS.update({e: build_extra for e in EXTRAS})\n' + BUILD_BLOCK, 1),
]


def patched_source():
    src = open(LS_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"ls_characters.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


exec(compile(patched_source(), LS_PATH, "exec"), globals())
