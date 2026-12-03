"""Saul Sees the Light! (story pack `saul`): characters ananias, saul, barnabas (printed) + judas, priest, tallguard,
shortguard, peter (not printed: fixed paint `model/extras_paint.png`). Contract: docs/saul/CONTRACT.md §2-§4, look:
docs/saul/DESIGN.md §1, three-views: docs/saul/design/turnaround/ (NOTES.md, the drawings, compare.jpg).

The David way (owner 2026-11-30, docs/LESSONS.md L51 / L54 / L55 / L59-L61; rebuilt 2026-12-04, the old lathe-tube
"balloon" bodies are gone): every person is David & Goliath's David body (`pipeline/dg_build.py`: one continuous skin,
elbows, knees, calves, palm + four fingers + thumb), built at David's size with new clothes on that body, then scaled
uniformly by k BEFORE UVs. Method (pipeline/pl_characters.py's, the closest pack: Paul is Saul twenty years on): this
script runs `pipeline/nt_characters.py` (The First Christmas, with its 2026-12-02 detail pass) in its own namespace with
literal patches applied in memory (asserted, so a change upstream fails loudly). Reused as is: the k-scaling, the
clothing helpers (garment_rows / build_garment with cloth folds, rolled hems and cuff bands / belt_band / cap_shell /
drape / head_band / beard_shell / strand_hair / tube_path / box), the one-sided UV pass (the back of every part is one
colour) and the FLAT + FALLBACK flat-part pass (reads the previous build's ID render: run `build` twice). New here: the
pack constants, eight builders, the phone-size face decals with this pack's expressions (Saul's face carries the
change: angry -> blind -> kind), the hidden hand props (letters, bread, jug, lantern) and Saul's basket with its four
rope segments (bones rope1..rope4 under `basket`; the clip places them between the rim and `ropeTop`, the window).

The basket bone is a child of the root: the basket clips place it (sa_animate.py). Printed props take their colour from the set's printed regions (design.json set.propAnchors: the bread from the bread
basket, the jug from the water jar, the scroll from the synagogue column, the basket from the straw): one texel each.

Run from the repo root:
  python3 pipeline/sa_characters.py design      # assets/saul/design.json: characters, palette, faceDecals, sheet
  python3 pipeline/sa_characters.py faces       # docs/saul/design/faces/<ch>_<expr>.png (PIL, 512 px) + faces.json
  python3 pipeline/sa_characters.py build       # Blender: printed GLBs, characters.blend, ID render (+ compose); twice
  python3 pipeline/sa_characters.py extras      # Blender: the five extras (twice) -> model/<id>.glb + extras_paint.png
  python3 pipeline/sa_characters.py previews    # docs/saul/design/preview_<ch>.png (front, 3/4, side, back)
  python3 pipeline/sa_characters.py verify      # re-import every printed GLB (bones, tris, UV sets)
  python3 pipeline/sa_characters.py all
Work files: $SA_WORK/chars (default /tmp/saul_work/chars). One Blender at a time.
"""
import json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NT_PATH = os.path.join(HERE, "nt_characters.py")
SA_EXTRAS_RUN = os.environ.get("SA_EXTRAS") == "1"           # the extras' own build (not printed)
SA_WORK_ROOT = os.environ.get("SA_WORK", "/tmp/saul_work")

PRINTED = ("ananias", "saul", "barnabas")
EXTRAS = ("judas", "priest", "tallguard", "shortguard", "peter")
ALL_CHARS = PRINTED + EXTRAS
# heights kept near the staged contract (CONTRACT §2: 0.33 / 0.37 / 0.39 ...): David's 0.30 x k (+ hair / caps)
SA_K = {"ananias": 1.08, "saul": 1.22, "barnabas": 1.25, "judas": 1.15, "priest": 1.17, "tallguard": 1.22,
        "shortguard": 0.99, "peter": 1.24}
SA_SLOT = {"ananias": (-0.335, 0.015), "saul": (0.0, 0.015), "barnabas": (0.33, 0.015),
           # extras: their place in extras_paint.png (art-rect space), two rows
           "judas": (-0.33, 0.015), "priest": (0.0, 0.015), "peter": (0.33, 0.015),
           "tallguard": (-0.20, 0.46), "shortguard": (0.20, 0.46)}
SA_PALETTE = {   # DESIGN.md §3, checked against the three-views (docs/saul/design/turnaround/NOTES.md)
    "saul": {"skin": "#D9A07A", "hair": "#3E2A1E", "robe": "#B23A3A", "cloak": "#2F4A7A", "belt": "#8A5A32"},
    "ananias": {"skin": "#E8B08A", "beard": "#B4B2AA", "cap": "#7A5532", "robe": "#6E8F4E", "shawl": "#D9A93A"},
    "barnabas": {"skin": "#C98F66", "hair": "#2A2420", "robe": "#D9773A", "mantle": "#F1E3C4", "sash": "#3E6B4A"},
    "judas": {"skin": "#D9A07A", "hair": "#6B4226", "tunic": "#E2C89A", "headcloth": "#4A78B0", "band": "#F4F2EA",
              "apron": "#8A6A4A", "bread": "#C98A4A"},
    "priest": {"skin": "#E2B08E", "hair": "#F2F0EA", "robe": "#EDE6D2", "overrobe": "#3D5FA0", "gold": "#E2B44A",
               "turban": "#FAF8F2"},
    "tallguard": {"skin": "#D9A07A", "hair": "#2A201C", "tunic": "#7F93A8", "sash": "#B4502F", "cap": "#D9A93A",
                  "lantern": "#C46A3E"},
    "shortguard": {"skin": "#C98F66", "hair": "#2A201C", "tunic": "#7F93A8", "sash": "#B4502F", "cap": "#7A5532"},
    "peter": {"skin": "#C98F66", "hair": "#231A16", "tunic": "#B4502F", "vest": "#D9C29A", "waist": "#5A3A26",
              "headcloth": "#6E8AA6"},
}
SA_REGION_NAMES = {"skin": ("皮肤", "skin"), "hair": ("头发和胡子", "hair and beard"), "beard": ("胡子和头发", "beard and hair"),
                   "robe": ("长袍", "robe"), "cloak": ("斗篷", "travel cloak"), "belt": ("皮带", "belt"),
                   "cap": ("小帽", "cap"), "shawl": ("披肩", "shawl"), "mantle": ("披巾", "mantle"),
                   "sash": ("腰带", "sash"), "tunic": ("外衣", "tunic"), "headcloth": ("头巾", "head cloth"),
                   "band": ("头带", "band"), "apron": ("围裙", "apron"), "bread": ("饼", "bread"),
                   "overrobe": ("外袍", "over-robe"), "gold": ("金边", "gold trim"), "turban": ("头巾", "turban"),
                   "lantern": ("灯笼", "lantern"), "vest": ("背心", "vest"), "waist": ("腰布", "waist cloth")}
SA_EXPRESSIONS = {
    "saul": ["angry", "shout", "shock", "look_up", "blind", "pray", "see", "kind", "talk", "laugh", "chew", "whisper"],
    "ananias": ["gentle", "talk", "look_up", "fright", "gulp", "brave", "joy", "whisper"],
    "barnabas": ["happy", "talk", "laugh", "kind"],
    "judas": ["happy", "talk", "amazed", "laugh"],
    "priest": ["grave", "talk"],
    "tallguard": ["happy", "talk", "amazed", "shock", "puff", "puzzled"],
    "shortguard": ["happy", "talk", "amazed", "shock", "puff", "sleepy", "asleep"],
    "peter": ["jolly", "talk", "shock", "laugh", "afraid"],
}
SA_DEFAULT = {"saul": "kind", "ananias": "gentle", "barnabas": "happy", "judas": "happy", "priest": "grave",
              "tallguard": "happy", "shortguard": "happy", "peter": "jolly"}
SA_CLIP_EXPRESSION = {   # = the staged faces.json (2026-11-18), unchanged
    "saul": {"idle": "kind", "walk": "kind", "march": "angry", "angry_talk": "shout", "take_letters": "angry",
             "fall_down": "shock", "sit_look_up": "look_up", "get_up_blind": "blind", "walk_blind": "blind",
             "sit_pray": "pray", "see_again": "see", "kneel": "pray", "eat_bread": "chew", "preach": "talk",
             "talk": "talk", "basket_wait": "whisper", "basket_down": "whisper", "basket_out": "whisper",
             "tiptoe": "whisper", "hug": "laugh", "wave": "kind", "cheer": "laugh"},
    "ananias": {"idle": "gentle", "walk": "gentle", "talk": "talk", "kneel_pray": "gentle", "kneel_look_up": "look_up",
                "startle": "fright", "nervous": "gulp", "tiptoe": "gulp", "knock": "gulp", "hands_on": "brave",
                "pour": "joy", "listen": "joy", "cheer": "joy", "wave": "joy"},
    "barnabas": {"idle": "happy", "walk": "happy", "talk": "talk", "laugh": "laugh", "wave": "happy", "arm_round": "kind"},
    "judas": {"idle": "happy", "listen": "happy", "laugh": "laugh", "wave": "happy", "offer_bread": "happy"},
    "priest": {"idle": "grave", "give_letters": "talk"},
    "tallguard": {"idle": "happy", "walk": "happy", "walk_puff": "puff", "puff": "puff", "shrug": "puzzled",
                  "duck": "shock", "amazed": "amazed", "lead_hand": "happy", "listen": "happy",
                  "scratch_head": "puzzled", "lantern_peer": "puzzled", "wave": "happy"},
    "shortguard": {"idle": "happy", "walk": "happy", "talk": "talk", "listen": "happy", "amazed": "amazed",
                   "walk_puff": "puff", "puff": "puff", "duck": "shock", "boast": "happy", "doze": "asleep",
                   "wave": "happy"},
    "peter": {"idle": "jolly", "peek_afraid": "afraid", "hug": "laugh", "wave": "jolly"},
}
PROP_PARTS = ("letters", "bread", "basket", "rope1", "rope2", "rope3", "rope4", "jug", "lantern")   # hidden hand props
ROPE_SEG = 4                                    # rope segments (bones rope1..4 under `basket`)
SA_TITLE = {"hanzi": "扫罗变了", "pinyin": "sǎo luó biàn le", "english": "Saul Sees the Light!", "box": 80, "gap": 16,
            "cy": 110, "note": "box / gap / cy from tools/story/sheet_saul.py title-search (2026-11-18): worst NCC "
                               "0.459 (risen-A4) against every other registered sheet"}


def SA_CONSTANTS():
    """runs inside nt_characters.py's source right after its constants (the hook patch below)"""
    global SID, NT_ASSETS, NT_MODEL, NT_SHEET, NT_WORK, NT_DESIGN_JSON, FACE_DIR, NT_CHARS, K, SLOT, PALETTE, \
        REGION_NAMES, EXPRESSIONS, DEFAULT_EXPR, CLIP_EXPRESSION, TRIS_MAX
    SID = "saul"
    NT_ASSETS = os.path.join(ROOT, "assets", SID)
    NT_DESIGN_JSON = os.path.join(NT_ASSETS, "design.json")
    FACE_DIR = os.path.join(ROOT, "docs", SID, "design", "faces")
    if SA_EXTRAS_RUN:
        NT_WORK = os.path.join(SA_WORK_ROOT, "chars", "extras")
        NT_MODEL = os.path.join(SA_WORK_ROOT, "chars", "extras_model")
        NT_SHEET = os.path.join(SA_WORK_ROOT, "chars", "extras_nosheet")      # no line art: fixed paint
        NT_CHARS = EXTRAS
    else:
        NT_WORK = os.path.join(SA_WORK_ROOT, "chars")
        NT_MODEL = os.path.join(NT_ASSETS, "model")
        NT_SHEET = os.path.join(NT_ASSETS, "sheet")
        NT_CHARS = PRINTED
    for d in (NT_WORK, NT_MODEL):
        os.makedirs(d, exist_ok=True)
    K, SLOT, PALETTE, REGION_NAMES = SA_K, SA_SLOT, SA_PALETTE, SA_REGION_NAMES
    EXPRESSIONS, DEFAULT_EXPR, CLIP_EXPRESSION = SA_EXPRESSIONS, SA_DEFAULT, SA_CLIP_EXPRESSION
    TRIS_MAX = 40000


# =============================================================================================== design.json
HAND_R = (-0.1080, 0.1380, 0.0060)              # David space: in front of the open right palm (Paul's bread bone)
BASKET_R, BASKET_H = 0.045, 0.060              # David space: 0.11 across, 0.073 high (final)
ROPE_TOP_FINAL = (-0.065, 0.235, 0.0)           # final rig-local, CONTRACT §3 (the window end of the ropes)


def bones_david_space(ch, dg):
    """David's local bones, open hands both sides (right fingers mirror the left) + this pack's prop bones."""
    B = json.loads(json.dumps(dg["characters"]["david"]["bonesLocal"]))
    for n in ("slingCord1", "slingCord2", "slingPouch", "stone"):
        B.pop(n)
    for n in ("fingers", "fingerTips", "thumb"):
        L = B[n + "L"]
        B[n + "R"] = {"head": [-L["head"][0], L["head"][1], L["head"][2]], "tail": [-L["tail"][0], L["tail"][1], L["tail"][2]],
                      "parent": L["parent"][:-1] + "R"}
    hx, hy, hz = HAND_R
    hand_prop = lambda: {"head": [hx, hy, hz], "tail": [hx, hy + 0.012, hz], "parent": "handR"}
    if ch == "saul":
        B["letters"] = hand_prop(); B["bread"] = hand_prop()
        B["basket"] = {"head": [0.0, 0.0, 0.0], "tail": [0.0, 0.020, 0.0], "parent": "root"}   # placed by the clips
        k = SA_K["saul"]
        rt = [v / k for v in ROPE_TOP_FINAL]
        B["ropeTop"] = {"head": rt, "tail": [rt[0], rt[1] + 0.010, rt[2]], "parent": "root"}
        rim = BASKET_H
        for i in range(ROPE_SEG):                 # rest: a short stack above the rim on the wall (-x) side
            y0 = rim + 0.004 * i
            B[f"rope{i + 1}"] = {"head": [-BASKET_R + 0.004, y0, 0.0], "tail": [-BASKET_R + 0.004, y0 + 0.010, 0.0],
                                 "parent": "basket"}
    if ch in ("judas",):
        B["bread"] = hand_prop()
    if ch == "ananias":
        B["jug"] = hand_prop()
    if ch == "tallguard":
        B["lantern"] = hand_prop()
    return B


def SA_EXTRA_BONES(FINGER_BONES):
    out = {ch: list(FINGER_BONES) for ch in ALL_CHARS}
    out["saul"] = FINGER_BONES + ["letters", "bread", "basket", "ropeTop"] + [f"rope{i + 1}" for i in range(ROPE_SEG)]
    out["judas"] = FINGER_BONES + ["bread"]
    out["ananias"] = FINGER_BONES + ["jug"]
    out["tallguard"] = FINGER_BONES + ["lantern"]
    return out


def design_doc(final=True):
    dg = dg_design()
    z = json.load(open(os.path.join(ROOT, "assets/zacchaeus/design.json")))
    out = json.load(open(NT_DESIGN_JSON)) if os.path.exists(NT_DESIGN_JSON) else {}
    out.update({
        "version": 1, "generatedBy": "pipeline/sa_characters.py design (characters, palette, faceDecals, sheet, lines); "
                                     "the \"set\" key is written by pipeline/sa_damascus.py",
        "artHeightUnits": 1.227, "lines": z["lines"], "units": dg["units"],
        "restPose": {"armDegBelowHorizontal": 45.0, "facing": "+Z", "body": "David & Goliath's David (pipeline/dg_build.py), "
                     "scaled by characters.<id>.k"},
        "modelling": {"trisMax": {ch: TRIS_MAX for ch in ALL_CHARS}, "method": dg["modelling"]["method"]},
        "characters": {ch: char_entry(ch, dg, final) for ch in ALL_CHARS},
        "palette": {ch: PALETTE[ch] for ch in ALL_CHARS},
        "faceDecals": {ch: {"rectLocal": rect_of(ch) if final else [-0.0175, 0.2425, 0.0175, 0.2775], "px": 512,
                            "files": {e: f"docs/{SID}/design/faces/{ch}_{e}.png" for e in EXPRESSIONS[ch]},
                            "clipExpression": CLIP_EXPRESSION[ch], "default": DEFAULT_EXPR[ch]} for ch in ALL_CHARS},
        "props": {"saul": {p: {"bone": p, "mesh": f"saul_{p}", "hiddenByDefault": True} for p in
                           ("letters", "bread", "basket")},
                  "ananias": {"jug": {"bone": "jug", "mesh": "ananias_jug", "hiddenByDefault": True}},
                  "judas": {"bread": {"bone": "bread", "mesh": "judas_bread", "hiddenByDefault": True}},
                  "tallguard": {"lantern": {"bone": "lantern", "mesh": "tallguard_lantern", "hiddenByDefault": True}},
                  "note": "saul/basket also carries the four rope segments (bones rope1..4 under basket, meshes "
                          "saul_rope1..4); printed props take one texel of the set's printed region (set.propAnchors)"},
    })
    sheet = json.loads(json.dumps(z["sheet"]))
    sheet["title"].update(SA_TITLE)
    sheet["footer"]["lines"] = ["四个黑方块要完整拍进画面 · 不要涂到黑方块上", "使徒行传 9 · Acts 9"]
    out["sheet"] = sheet
    return out


def mode_design():
    out = design_doc(True)
    for ch in EXTRAS:                                 # not on the sheet: no sheet place, own paint texture
        e = out["characters"][ch]
        e.pop("sheetX", None); e.pop("sheetY", None)
        e["paint"] = "extras_paint.png"
        e["paintNote"] = "built at %s of extras_paint.png (art-rect UV space); pipeline/sa_characters.py extras" % (SLOT[ch],)
    if os.path.exists(NT_DESIGN_JSON):                # merge with a concurrent writer of the "set" key
        cur = json.load(open(NT_DESIGN_JSON))
        if "set" in cur:
            out["set"] = cur["set"]
    os.makedirs(NT_ASSETS, exist_ok=True)
    json.dump(out, open(NT_DESIGN_JSON, "w"), ensure_ascii=False, indent=1)
    print("design.json:", {ch: (out["characters"][ch]["height"], SLOT[ch]) for ch in ALL_CHARS})


# =============================================================================================== face decals (PIL)
# nt's 2026-12-02 phone-size style (LESSONS L59: every stroke >= 14 px, every shape >= 24 px at 512 px), as the furnace
# pack draws it, with this pack's expressions. All eight are men: no lashes, no lip colour.
SA_BROW = {"saul": (40, 26, 20, 255), "ananias": (150, 148, 140, 255), "barnabas": (30, 24, 20, 255),
           "judas": (84, 54, 34, 255), "priest": (200, 198, 190, 255), "tallguard": (34, 26, 22, 255),
           "shortguard": (30, 24, 20, 255), "peter": (30, 22, 18, 255)}
SA_BROW_W = {"ananias": (30, 38), "shortguard": (28, 36), "peter": (26, 34), "saul": (26, 34), "tallguard": (16, 20)}
SA_IRIS = {"saul": (70, 44, 26), "ananias": (84, 60, 40), "barnabas": (62, 40, 24), "judas": (80, 54, 32),
           "priest": (78, 62, 48), "tallguard": (66, 44, 28), "shortguard": (62, 40, 24), "peter": (66, 46, 30)}
# expression -> eye mode, brow lift (px, - = up), brow tilt (+ = inner ends down: cross), mouth, cheeks, asym brow
SA_EXPR = {
    "kind": ("open", -6, -6, "smile", None, 0), "gentle": ("open", -8, -8, "smile", "rosy", 0),
    "happy": ("open", -4, 0, "smile", None, 0), "jolly": ("open", -8, 0, "joy", None, 0),
    "talk": ("open", -4, 0, "talk", None, 0), "angry": ("open", 14, 24, "tight", None, 0),
    "shout": ("open", 14, 26, "shout", None, 0), "shock": ("wide", -26, 0, "o", None, 0),
    "look_up": ("up", -18, -6, "small_o", None, 0), "blind": ("closed", -12, -6, "calm", None, 0),
    "pray": ("closed", -4, -6, "small", None, 0), "see": ("wide", -22, -4, "joy", "joy", 0),
    "laugh": ("happy", -10, 0, "joy", "joy", 0), "chew": ("happy", -6, 0, "chew", "joy", 0),
    "whisper": ("open", -12, -4, "small_o", None, 0), "fright": ("wide", -30, -8, "zigzag", None, 0),
    "gulp": ("squeeze", 4, 6, "puffed", "puff", 0), "brave": ("open", 4, 10, "firm", None, 0),
    "joy": ("happy", -10, 0, "joy", "joy", 0), "amazed": ("wide", -22, 0, "o", None, 0),
    "grave": ("open", 2, 4, "line", None, 0), "puff": ("open", -6, -6, "pant", "puff", 0),
    "puzzled": ("open", 2, 6, "side", None, 1), "sleepy": ("half", 2, -4, "smile", None, 0),
    "asleep": ("closed", 4, -2, "small_o", None, 0), "afraid": ("wide", -24, -10, "wobbly", None, 0),
}


def draw_face(ch, ex, path):
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    S = 4; W = 512 * S
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ink = (44, 30, 22, 255)
    brow_col = SA_BROW[ch]; iris = SA_IRIS[ch]
    mode, lift, tilt, mouth, cheeks, asym = SA_EXPR[ex]

    def P(x, y): return (x * S, y * S)

    def layer():
        return Image.new("RGBA", (W, W), (0, 0, 0, 0))

    def line(d, pts, w, col=ink):
        pts = [P(*p) for p in pts]
        d.line(pts, fill=col, width=int(w * S), joint="curve")
        for p in (pts[0], pts[-1]):
            r = w * S / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

    def taper(d, pts, w0, w1, col=ink):
        acc = []
        for a, b in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.5))
            for i in range(n):
                t = i / n; acc.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        acc.append(pts[-1])
        for i, (x, y) in enumerate(acc):
            r = (w0 + (w1 - w0) * i / max(1, len(acc) - 1)) * S / 2
            d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=col)

    def arc_pts(cx, cy, rx, ry, a0, a1, n=32):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]

    d = ImageDraw.Draw(im)
    if cheeks:                                       # rosy (Ananias), joy, puffing red
        blush = layer(); bd = ImageDraw.Draw(blush)
        col = {"joy": (236, 112, 104, 120), "rosy": (236, 120, 110, 110), "puff": (226, 70, 60, 150)}[cheeks]
        if ch == "ananias" and cheeks != "puff":
            col = (236, 110, 100, 140)
        grow = 12 if cheeks == "puff" else 0
        for ex_ in (EYE_L, EYE_R):
            bd.ellipse((*P(ex_ - 54 - grow, EYE_Y + 76 - grow), *P(ex_ + 54 + grow, EYE_Y + 122 + grow)), fill=col)
        im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(9 * S)))
    elif ch == "ananias":
        blush = layer(); bd = ImageDraw.Draw(blush)
        for ex_ in (EYE_L, EYE_R):
            bd.ellipse((*P(ex_ - 50, EYE_Y + 80), *P(ex_ + 50, EYE_Y + 120)), fill=(236, 120, 110, 95))
        im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(9 * S)))
    d = ImageDraw.Draw(im)
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        rx, ry = 66, (60 if mode == "wide" else 52)
        cy = EYE_Y
        if mode in ("open", "wide", "up", "half"):
            eye = layer(); ed = ImageDraw.Draw(eye)
            pts = []
            for i in range(72):
                a = 2 * math.pi * i / 72
                c, s = math.cos(a), math.sin(a)
                yy = ry * (s if s < 0 else 0.86 * s)
                pts.append(P(ex_ + rx * math.copysign(abs(c) ** 0.85, c), cy + yy))
            ed.polygon(pts, fill=(255, 255, 255, 255))
            mask = eye.split()[3]
            ir = 46 if mode != "wide" else 40           # large dark iris (L59 rule kept)
            dy = {"up": -20, "half": 10}.get(mode, 4); ix = ex_ - sx * 3
            irl = layer(); idr = ImageDraw.Draw(irl)
            dark = tuple(int(v * 0.55) for v in iris)
            idr.ellipse((*P(ix - ir, cy + dy - ir), *P(ix + ir, cy + dy + ir)), fill=(*dark, 255))
            idr.ellipse((*P(ix - ir * 0.84, cy + dy - ir * 0.84), *P(ix + ir * 0.84, cy + dy + ir * 0.84)), fill=(*iris, 255))
            lite = tuple(min(255, int(v * 1.35 + 30)) for v in iris)
            idr.chord((*P(ix - ir * 0.7, cy + dy - ir * 0.2), *P(ix + ir * 0.7, cy + dy + ir * 0.8)), 0, 180, fill=(*lite, 255))
            pr = ir * 0.48
            idr.ellipse((*P(ix - pr, cy + dy - pr), *P(ix + pr, cy + dy + pr)), fill=(20, 14, 12, 255))
            h1 = ir * (0.40 if ex in ("see", "whisper") else 0.34); hx, hy = ix + 0.36 * ir, cy + dy - 0.40 * ir
            idr.ellipse((*P(hx - h1, hy - h1), *P(hx + h1, hy + h1)), fill=(255, 255, 255, 255))
            h2 = ir * 0.15; hx, hy = ix - 0.40 * ir, cy + dy + 0.38 * ir
            idr.ellipse((*P(hx - h2, hy - h2), *P(hx + h2, hy + h2)), fill=(255, 255, 255, 235))
            eye.alpha_composite(Image.composite(irl, layer(), ImageChops.multiply(mask, irl.split()[3])))
            if mode == "half":                                    # sleepy: heavy lids to the middle
                lid = layer(); ld = ImageDraw.Draw(lid)
                ld.rectangle((*P(ex_ - rx - 4, cy - ry - 4), *P(ex_ + rx + 4, cy + 2)), fill=(0, 0, 0, 255))
                eye = Image.composite(layer(), eye, lid.split()[3])
            im.alpha_composite(eye)
            d = ImageDraw.Draw(im)
            lid_y = cy + 2 if mode == "half" else cy
            top = [(ex_ + rx * math.cos(math.radians(a)), lid_y + (ry if mode != "half" else ry * 0.1) * math.sin(math.radians(a)) - 2)
                   for a in range(190, 351, 8)]
            if mode == "half":
                top = [(x, lid_y + 2 + 6 * math.sin(math.pi * i / (len(top) - 1))) for i, (x, _) in enumerate(top)]
            if sx < 0:
                top = top[::-1]
            taper(d, top, 12, 22)
            ox, oy = top[-1]
            taper(d, [(ox, oy), (ox + sx * 14, oy - 9)], 18, 8)
            low = [(ex_ + sx * rx * math.cos(math.radians(a)), cy + ry * 0.86 * math.sin(math.radians(a)) + 1) for a in range(60, 12, -8)]
            taper(d, low, 4, 7, (110, 70, 52, 200))
        elif mode == "happy":
            pts = arc_pts(ex_, cy + 22, rx * 0.88, ry * 1.05, 200, 340)
            taper(d, pts if sx > 0 else pts[::-1], 16, 20)
        elif mode == "closed":                                    # calm closed lids (blind, praying, asleep): a soft
            pts = arc_pts(ex_, cy - 6, rx * 0.86, ry * 0.62, 20, 160)   # downward curve, lashes at the outer end
            taper(d, pts if sx < 0 else pts[::-1], 16, 22)
            ox, oy = (pts[0] if sx > 0 else pts[-1])
            taper(d, [(ox, oy), (ox + sx * 14, oy + 6)], 14, 8)
        elif mode == "squeeze":                                   # gulp: eyes squeezed shut, > <
            a = (ex_ - sx * 40, cy - 26); b = (ex_ + sx * 30, cy + 2); c = (ex_ - sx * 40, cy + 30)
            taper(d, [a, b], 16, 22); taper(d, [b, c], 22, 16)
    bw = SA_BROW_W.get(ch, (22, 28))
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        up = -14 if (asym and sx > 0) else 0
        pts = [(ex_ - sx * 58, BROW_Y + lift + up + 16 + tilt), (ex_ - sx * 18, BROW_Y + lift + up - 2 + tilt * 0.4),
               (ex_ + sx * 30, BROW_Y + lift + up - 4), (ex_ + sx * 62, BROW_Y + lift + up + 10 - tilt * 0.5)]
        if ch == "ananias":                                     # bushy grey brows: a second, lighter lock under
            taper(d, [(x, y + 8) for x, y in pts], bw[1] - 6, bw[0] - 6, (186, 184, 176, 255))
        taper(d, pts, bw[1], bw[0], brow_col)
    sh = layer(); sd = ImageDraw.Draw(sh)
    sd.ellipse((*P(232, 300), *P(280, 336)), fill=(150, 80, 60, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * S)))
    d = ImageDraw.Draw(im)
    line(d, arc_pts(256, 316, 18, 10, 20, 160, 12), 7, (150, 92, 70, 190))
    if ch == "tallguard":                                       # his thin moustache (drawn: too thin for a 3D part)
        for sx in (1, -1):
            taper(d, [(256 + sx * 8, 352), (256 + sx * 40, 356), (256 + sx * 70, 346), (256 + sx * 84, 332)], 16, 8,
                  (34, 26, 22, 255))
    mx, my = 256, MOUTH_Y
    mouth_dark, tongue = (112, 34, 30, 255), (222, 108, 100, 255)
    teeth = (250, 246, 240, 255)
    if mouth == "talk":
        d.ellipse((*P(mx - 50, my - 24), *P(mx + 50, my + 34)), fill=mouth_dark, outline=ink, width=9 * S)
        d.ellipse((*P(mx - 30, my + 8), *P(mx + 30, my + 28)), fill=tongue)
        d.rectangle((*P(mx - 30, my - 18), *P(mx + 30, my - 8)), fill=teeth)
    elif mouth in ("o", "small_o", "pant"):
        r = {"o": 34, "small_o": 22, "pant": 30}[mouth]
        d.ellipse((*P(mx - r * 0.82, my - r), *P(mx + r * 0.82, my + r)), fill=mouth_dark, outline=ink, width=9 * S)
        if mouth != "small_o":
            d.ellipse((*P(mx - r * 0.45, my + r * 0.2), *P(mx + r * 0.45, my + r * 0.75)), fill=tongue)
    elif mouth == "shout":                                      # "March!": a wide open square mouth, top teeth
        d.rounded_rectangle((*P(mx - 62, my - 30), *P(mx + 62, my + 40)), radius=18 * S, fill=mouth_dark, outline=ink,
                            width=9 * S)
        d.rectangle((*P(mx - 46, my - 22), *P(mx + 46, my - 8)), fill=teeth)
        d.ellipse((*P(mx - 32, my + 14), *P(mx + 32, my + 34)), fill=tongue)
    elif mouth == "joy":
        wd, hh = 74, 54
        d.chord((*P(mx - wd, my - hh), *P(mx + wd, my + hh)), 0, 180, fill=mouth_dark, outline=ink, width=9 * S)
        d.chord((*P(mx - wd * 0.55, my + hh * 0.25), *P(mx + wd * 0.55, my + hh * 0.95)), 0, 180, fill=tongue)
        d.rectangle((*P(mx - wd * 0.86, my - 4), *P(mx + wd * 0.86, my + 9)), fill=teeth)
        line(d, [(mx - wd, my), (mx + wd, my)], 9, ink)
    elif mouth == "tight":                                      # angry: a thick tight line, corners down
        taper(d, [(mx - 56, my + 18), (mx - 30, my + 6), (mx, my + 4), (mx + 30, my + 6), (mx + 56, my + 18)], 16, 16)
    elif mouth == "line":                                       # grave: straight, calm
        taper(d, [(mx - 46, my + 6), (mx, my + 4), (mx + 46, my + 6)], 15, 15)
    elif mouth == "frown":
        pts = arc_pts(mx, my + 34, 56, 30, 205, 335)
        taper(d, pts[:len(pts) // 2 + 1], 14, 22); taper(d, pts[len(pts) // 2:], 22, 14)
    elif mouth == "firm":
        pts = arc_pts(mx, my - 22, 48, 24, 30, 150)
        taper(d, pts[:len(pts) // 2 + 1], 14, 20); taper(d, pts[len(pts) // 2:], 20, 14)
    elif mouth in ("calm", "small"):                            # blind / pray: a small peaceful closed smile
        wdt = 44 if mouth == "calm" else 34
        pts = arc_pts(mx, my - 16, wdt, 18, 30, 150)
        taper(d, pts[:len(pts) // 2 + 1], 14, 18); taper(d, pts[len(pts) // 2:], 18, 14)
    elif mouth == "chew":                                       # chewing: a wavy closed smile
        taper(d, [(mx - 60, my - 4), (mx - 30, my + 10), (mx, my + 2), (mx + 30, my + 12), (mx + 60, my - 4)], 15, 15)
    elif mouth == "puffed":                                     # gulp: cheeks full, lips pressed
        taper(d, [(mx - 26, my + 4), (mx, my + 10), (mx + 26, my + 4)], 16, 16)
    elif mouth == "zigzag":                                     # fright: a wobbly zigzag
        taper(d, [(mx - 62, my + 10), (mx - 40, my - 6), (mx - 18, my + 12), (mx + 4, my - 6), (mx + 24, my + 12),
                  (mx + 44, my - 6), (mx + 62, my + 10)], 14, 14)
    elif mouth == "wobbly":                                     # afraid: small and wavy
        taper(d, [(mx - 40, my + 8), (mx - 20, my - 2), (mx, my + 8), (mx + 20, my - 2), (mx + 40, my + 8)], 14, 14)
    elif mouth == "side":                                       # puzzled: pushed to one side
        taper(d, [(mx - 20, my + 10), (mx + 18, my + 6), (mx + 50, my - 8)], 15, 18)
    else:   # smile
        wdt = 74 if ex in ("happy",) else 64
        pts = arc_pts(mx, my - 30, wdt, 36, 22, 158)
        taper(d, pts[:len(pts) // 2 + 1], 14, 22); taper(d, pts[len(pts) // 2:], 22, 14)
    im = im.resize((512, 512), Image.LANCZOS)
    im.save(path)


def mode_faces():
    os.makedirs(FACE_DIR, exist_ok=True)
    from PIL import Image
    tiles = []
    for ch in ALL_CHARS:
        for ex in EXPRESSIONS[ch]:
            p = os.path.join(FACE_DIR, f"{ch}_{ex}.png"); draw_face(ch, ex, p); tiles.append(p)
    Wn = 8; sheet = Image.new("RGBA", (192 * Wn, 192 * ((len(tiles) + Wn - 1) // Wn)), (226, 186, 150, 255))
    for i, p in enumerate(tiles):
        sheet.alpha_composite(Image.open(p).resize((192, 192)), ((i % Wn) * 192, (i // Wn) * 192))
    sheet.convert("RGB").save(os.path.join(FACE_DIR, "overview.png"))
    faces = {"_doc": "Face decal per clip (docs/saul/CONTRACT.md §4; pipeline/sa_characters.py SA_CLIP_EXPRESSION, "
                     "written by `faces`). Read by tools/story/pack.py. StorySetup loads docs/saul/design/faces/<cast id>_<face>.png."}
    for ch in ALL_CHARS:
        faces[ch] = {"default": DEFAULT_EXPR[ch], "clips": CLIP_EXPRESSION[ch]}
    json.dump(faces, open(os.path.join(NT_ASSETS, "faces.json"), "w"), ensure_ascii=False, indent=1)
    print("faces:", len(tiles))


# =============================================================================================== extras + previews (python3)
def mode_extras_compose():
    """the extras' build -> model/<id>.glb and extras_paint.png (their ID render painted in their palette, a soft crayon
    grain, colours bled outward so silhouette samples never reach the background)"""
    import numpy as np
    from PIL import Image
    ew = os.path.join(SA_WORK_ROOT, "chars", "extras"); em = os.path.join(SA_WORK_ROOT, "chars", "extras_model")
    src = json.load(open(os.path.join(ew, "id_2x.json")))
    shutil.copy(os.path.join(ew, "id_2x.png"), os.path.join(em, "id_characters_2x.png"))
    json.dump({"size": src["size"], "ids": src["ids"]}, open(os.path.join(em, "id_characters_2x.json"), "w"), indent=1)
    a = np.asarray(Image.open(os.path.join(ew, "id_2x.png")).convert("RGBA")).astype(int)
    kk = np.rint((a[..., 0] - 16) / 16) + 15 * np.rint((a[..., 1] - 16) / 16) + 225 * np.rint((a[..., 2] - 64) / 64)
    kk = np.where(a[..., 3] > 127, kk, 0).astype(int)
    h, w = kk.shape
    out = np.zeros((h, w, 3), np.float32); got = kk > 0
    for e in src["ids"]:
        hx = SA_PALETTE[e["char"]].get(e["region"], "#cccccc").lstrip("#")
        out[kk == e["id"]] = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rng = np.random.default_rng(5)
    n = rng.random((h, w)).astype(np.float32)
    n = sum(np.roll(n, s, axis=1) for s in range(-4, 5)) / 9.0
    out *= (1.0 - 0.06 * (n - 0.5))[..., None]
    for _ in range(24):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = np.roll(got, (dy, dx), (0, 1)); sv = np.roll(out, (dy, dx), (0, 1))
            take = sm & ~got
            out[take] = sv[take]; got |= take
    out[~got] = [0.94, 0.90, 0.82]
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((1000, 1227), Image.BOX)
    im.save(os.path.join(ROOT, "assets/saul/model/extras_paint.png"))
    for ch in EXTRAS:
        shutil.copy(os.path.join(em, f"{ch}.glb"), os.path.join(ROOT, "assets/saul/model", f"{ch}.glb"))
    print("extras:", ", ".join(f"{ch}.glb" for ch in EXTRAS), "+ extras_paint.png", im.size)


def mode_previews():
    """docs/saul/design/preview_<ch>.png: front, 3/4, side, back (+ head close-up) side by side, 300 px each"""
    from PIL import Image
    out = os.path.join(ROOT, "docs", "saul", "design"); os.makedirs(out, exist_ok=True)
    for ch in ALL_CHARS:
        wdir = os.path.join(SA_WORK_ROOT, "chars", "extras" if ch in EXTRAS else "")
        names = [f"prev_{ch}_{y}.png" for y in (0, 35, 90, 180)] + [f"prev_{ch}_head.png"]
        ims = [Image.open(os.path.join(wdir, n)).convert("RGB").resize((300, 300)) for n in names
               if os.path.exists(os.path.join(wdir, n))]
        if not ims:
            continue
        s = Image.new("RGB", (300 * len(ims), 300), (250, 246, 236))
        for i, m in enumerate(ims):
            s.paste(m, (300 * i, 0))
        s.save(os.path.join(out, f"preview_{ch}.png"))
    print("previews written:", out)


# =============================================================================================== exec nt_characters.py
NT_PATCHES = [   # (old, new, expected count) applied to nt_characters.py's source before it runs here
    ('TRIS_MAX = 40000\n', 'TRIS_MAX = 40000\nSA_CONSTANTS()\n', 1),
    ('def bones_david_space(ch, dg):', 'def _nt_bones_david_space(ch, dg):', 1),
    ('def design_doc(final=True):', 'def _nt_design_doc(final=True):', 1),
    ('def mode_design():', 'def _nt_mode_design():', 1),
    ('def draw_face(ch, ex, path):', 'def _nt_draw_face(ch, ex, path):', 1),
    ('def mode_faces():', 'def _nt_mode_faces():', 1),
    ('if not IN_BLENDER:\n    if __name__ == "__main__":', 'if not IN_BLENDER:\n    if False:', 1),
    ('    EXTRA_BONES = {"mary": FINGER_BONES,', '    EXTRA_BONES = SA_EXTRA_BONES(FINGER_BONES); _nt_extra = {"mary": FINGER_BONES,', 1),
    ('    MIN_DEPTH = 9 ', '    FLAT, FALLBACK = SA_FLAT, SA_FALLBACK\n    MIN_DEPTH = 9 ', 1),
    ('    NT_BUILDERS.update({"mary": build_mary, "joseph": build_joseph, "shepherd": build_shepherd, "magus": build_magus,\n'
     '                        "baby": build_baby})', '    NT_BUILDERS.update(SA_BUILDERS())', 1),
    ('    ONLY = os.environ.get("NT_ONLY")', '    ONLY = os.environ.get("SA_ONLY")', 1),
    ('"pipeline/nt_characters.py', '"pipeline/sa_characters.py (via nt_characters.py)', None),
    ('written by pipeline/nt_stable.py', 'written by pipeline/sa_damascus.py', 1),
    ('The baby is drawn lying (head to -x). gabriel is not "\n                       "printed (fixed paint).',
     'judas, priest, tallguard, shortguard, peter are not "\n                       "printed (fixed paint, extras_paint.png).', 1),
    ('David-body characters (pipeline/nt_characters.py via dg_build.py)',
     'David-body characters (pipeline/sa_characters.py via nt_characters.py and dg_build.py)', 1),
    ("    ('{\"build\": mode_build, \"uvcheck\": mode_uvcheck, \"verify\": mode_verify}[MODE]()', '', 1),\n]",   # previews
     "    ('{\"build\": mode_build, \"uvcheck\": mode_uvcheck, \"verify\": mode_verify}[MODE]()', '', 1),\n"   # aim at
     "    ('tgt = Vector((x, 0, Hh * 0.52))', 'tgt = Vector((x, 0, Hh * 0.52 + info.get(\"sheetY\", 0.0)))', 1),\n]", 1),  # sheetY
    ('    {"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()',
     '    SA_BEFORE_DISPATCH()\n    {"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()', 1),
]


def patched_nt_source():
    src = open(NT_PATH, encoding="utf-8").read()
    for old, new, n in NT_PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"nt_characters.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


# ----------------------------------------------------------------------------------------------- Blender: builders
# (defined before the exec; they call nt_characters.py / dg_build.py helpers, which exist by the time they run)
_LIMBS = {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin"}


def _sand(reg):
    return {"sandalL": reg, "sandalR": reg, "sandalStrapsL": reg, "sandalStrapsR": reg}


SA_FLAT = {
    "saul": dict(_LIMBS, **_sand("belt"), belt="belt", hair="hair", tassels="cloak", letters="skin", bread="belt",
                 basket="belt", rope1="belt", rope2="belt", rope3="belt", rope4="belt", pouch="belt"),
    "ananias": dict(_LIMBS, **_sand("cap"), cap="cap", belt="cap", beltEnds="cap", jug="cap", hair="beard"),
    "barnabas": dict(_LIMBS, **_sand("hair"), sash="sash", sashEnds="sash", mantle="mantle", hair="hair"),
    "judas": dict(_LIMBS, **_sand("apron"), headcloth="headcloth", band="band", apron="apron", apronEnd="apron",
                  bread="bread"),
    "priest": dict(_LIMBS, **_sand("gold"), hemTrim="gold", sash="gold", turban="turban", turbanBand="gold", hair="hair"),
    "tallguard": dict(_LIMBS, **_sand("sash"), sash="sash", sashEnds="sash", cap="cap", lantern="lantern", hair="hair"),
    "shortguard": dict(_LIMBS, **_sand("sash"), sash="sash", sashEnds="sash", cap="cap", hair="hair"),
    "peter": dict(_LIMBS, **_sand("waist"), waist="waist", waistEnds="waist", band="headcloth", bandTails="headcloth", vest="vest",
                  hair="hair"),
}
SA_FALLBACK = {("saul", "belt"): "robe", ("saul", "hair"): "cloak", ("ananias", "cap"): "robe",
               ("ananias", "beard"): "shawl", ("barnabas", "sash"): "robe", ("barnabas", "hair"): "robe",
               ("judas", "band"): "headcloth", ("judas", "apron"): "tunic", ("priest", "gold"): "overrobe",
               ("priest", "hair"): "robe", ("tallguard", "sash"): "tunic", ("shortguard", "sash"): "tunic",
               ("peter", "waist"): "tunic", ("peter", "headcloth"): "tunic", ("tallguard", "cap"): "tunic",
               ("shortguard", "cap"): "tunic"}


def sa_sandals(C, reg):
    """David's sandals (soles + ankle strap + instep strap) in a given region (pl_characters.pl_sandals)"""
    for s in "LR":
        sd = 1 if s == "L" else -1
        cg = Cage(); ws = C.w([("foot" + s, None), ("toe" + s, None), ("shin" + s, 0.006)])
        bot = [leg_point_full(C, s, 0.0014, a) for a in [math.pi / 2 - 2 * math.pi * u for u in front_dense(12, 0.35)]]
        cen = sum(bot, V()) / len(bot)
        rr = []
        for scl, y in ((0.78, 0.0000), (1.07, 0.0001), (1.09, 0.0010), (1.07, 0.0019), (0.80, 0.0021)):
            rr.append(cg.ring([V(cen.x + (p.x - cen.x) * scl, y, cen.z + (p.z - cen.z) * scl) for p in bot], ws))
        for a, b in zip(rr, rr[1:]):
            cg.bridge(a, b, reg, 0)
        cg.grid_cap(rr[0], ws, reg, 0); cg.grid_cap(rr[-1], ws, reg, 0)
        C.add("sandal" + s, cg)
        cg = Cage()
        ank = [leg_point_full(C, s, 0.0175, 2 * math.pi * j / 24, 0.0004) for j in range(24)]
        ac = sum(ank, V()) / len(ank)
        band_loop(cg, ank, [(p - ac).normalized() for p in ank], [V(0, 1, 0)] * len(ank), 0.0011, 0.0006, ws, reg, 1)
        loop = instep_loop(C, s, 0.45, 0.0005)
        lc = sum(loop, V()) / len(loop)
        nr = [(p - lc).normalized() for p in loop]
        ax = rot_about(V(0, 0, 1), V(0, 1, 0), math.radians(6.0) * sd)
        band_loop(cg, loop, nr, [ax] * len(loop), 0.0012, 0.0006, ws, reg, 1)
        C.add("sandalStraps" + s, cg, subdiv=0)


def sa_hair_band(C, name, reg, u0, u1, rim, top, thick, NU=28, NV=7, curls=0.0):
    """an open band of hair round the sides and back of the head (pl_characters.pl_hair_band) + optional curl bumps"""
    Hd = C.head; L = C.headL
    cg = Cage(); wfn = C.w(["head"])
    Hc = V(0, 0.270, L["zc"] - 0.001)
    idx = []
    for j in range(NV + 1):
        t = j / NV; row = []
        for i in range(NU + 1):
            s = i / NU; u = lerp(u0, u1, s)
            y = lerp(rim(u), top(u), t)
            p = Hd.at(u % 1.0, min(y, L["top"] - 0.0002))
            env = (math.sin(math.pi * t) ** 0.5) * (math.sin(math.pi * s) ** 0.30)
            n = (p - Hc).normalized()
            row.append(cg.add(p + n * (thick(u, y) * env - 0.0006 * (1 - env)), wfn))
        idx.append(row)
    for j in range(NV):
        for i in range(NU):
            cg.face((idx[j][i], idx[j][i + 1], idx[j + 1][i + 1], idx[j + 1][i]), reg, 0)
    post = None
    if curls:
        def post(pts, nrm):
            out = []
            for p, n in zip(pts, nrm):
                a = math.atan2(p.x, p.z - L["zc"])
                g = math.cos(9 * a) * math.cos(2 * math.pi * p.y / 0.0050)
                out.append(p + n * curls * max(0.0, g))
            return out
    C.add(name, cg, post=post)


def sa_curly_beard(C, reg, length, thick_c, thick_s, amp=0.0008, period=0.0042):
    """nt's beard_shell + round curls (the king's lock rows, gentler): Ananias, Barnabas, Peter, the short guard"""
    beard_shell(C, "beard", reg, length=length, thick_c=thick_c, thick_s=thick_s)
    pt = C.parts[-2] if C.parts[-1]["name"].endswith("Moustache") else C.parts[-1]
    f0 = pt.get("post"); chin = C.headL["chin"]

    def curls(pts, nrm):
        pts = f0(pts, nrm) if f0 else pts
        out = []
        for p, n in zip(pts, nrm):
            g = math.cos(2 * math.pi * (p.y - chin) / period) * math.cos(2 * math.pi * p.x / period)
            out.append(p + n * amp * max(0.0, g) * smoothstep(chin + 0.006, chin - 0.002, p.y))
        return out
    pt["post"] = curls


def sa_open_coat(C, name, reg, R, hem, open_ang=math.radians(31.5), off=0.0032, skirt_amount=0.50, shin=0.0,
                 fold_amp=0.0011, n_folds=9):
    """a sleeveless open coat over a garment (pl_characters.pl_open_coat: Paul's travel cloak): the garment's rows
    pushed out, open arm holes, the front cut open, a rolled hem, thickness, folds below the waist"""
    rows = [(y, hw + off, zf + off, zb - off) for y, hw, zf, zb in R if hem - 1e-6 <= y <= 0.2287 + 1e-6]
    if rows[-1][0] > hem + 1e-6:
        hw, zf, zb = table(R, hem)
        rows.append((hem, hw + off, zf + off, zb - off))
    ys = [0.2287, 0.2275, 0.2262] + [0.2262 - (0.2262 - 0.2040) * i / 4 for i in range(1, 5)]
    nn = max(6, int((0.2040 - hem) / 0.006))
    ys += [0.2040 - (0.2040 - hem) * i / nn for i in range(1, nn + 1)]
    TT = resample_rows(rows, [y for y in ys if y <= rows[0][0] + 1e-9])
    wt0 = C.w(["hips", "spine", "chest", ("neck", 0.008), ("shoulderL", 0.012), ("shoulderR", 0.012)])
    sk = skirt_fn(C, hem, skirt_amount, shin)
    cg = torso_shell(C, TT, 40, (0.2040, 0.2262), math.radians(36), {}, lambda p: sk(wt0(p), p), reg, e=2.5,
                     lip_top=None, lip_bot=(0.96, 0.0002, 0.0035), direct=True)
    s0 = se(math.sin(open_ang), 2.5)

    def cull(p):
        hw, zf, zb = table(TT, min(max(p.y, TT[-1][0]), TT[0][0]))
        return p.z - (zf + zb) / 2 > 0.0 and abs(p.x) < s0 * hw

    def folds(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            q = p.copy()
            if p.y < 0.17:
                a = math.atan2(p.x, p.z + 0.0005)
                amp = fold_amp * smoothstep(0.17, hem + 0.02, max(p.y, hem + 0.002))
                q += V(p.x, 0, p.z + 0.0005).normalized() * amp * math.cos(n_folds * a + 1.1)
            out.append(q)
        return out
    C.add(name, cg, post=folds, cull=cull, solidify=0.0010, subdiv=0)
    return TT


def sa_blob(cg, c, rx, ry, rz, wfn, reg, pc=0, NU=12, NV=7):
    rings = []
    for j in range(1, NV):
        th = math.pi * j / NV
        rings.append(cg.ring([c + V(rx * math.sin(th) * math.cos(2 * math.pi * i / NU), ry * math.cos(th),
                                    rz * math.sin(th) * math.sin(2 * math.pi * i / NU)) for i in range(NU)], wfn))
    for a, b in zip(rings, rings[1:]):
        cg.bridge(b, a, reg, pc)
    cg.fan(rings[0], c + V(0, ry, 0), wfn, reg, pc)
    cg.fan(list(reversed(rings[-1])), c + V(0, -ry, 0), wfn, reg, pc)


def sa_sash_end(C, rows, y_top, x0, length, half_w=0.0050, name="sashEnd", reg="sash"):
    """ONE broad hanging sash / apron end on the garment's front (fu_characters.sash_end, no fringe)"""
    cg = Cage(); wb = C.w(["hips", "spine"])
    sk = skirt_fn(C, rows[-1][0], 0.45, 0.0)
    pp, nn = [], []
    for i in range(6):
        y = y_top - length * i / 5; x = x0 + 0.0010 * i
        a = math.asin(max(-1.0, min(1.0, x / (table(rows, max(y, rows[-1][0]))[0] + 0.004))))
        p = shell_point(rows, max(y, rows[-1][0]), a, 0.0024 + 0.0003 * i)
        p = V(p.x, y, p.z)
        if getattr(C, "fold", None):
            p = p + C.fold(p) * 0.5
        pp.append(p); nn.append((p - V(0, y, 0)).normalized())
    strip(cg, pp, nn, [half_w * (1.0 + 0.06 * i) for i in range(6)], 0.0009, lambda p: sk(wb(p), p), reg, 1)
    C.add(name, cg)


def sa_head_tails(C, reg, name, y_band, n_off, length=0.026, half_w=0.0020, spread=0.0034):
    """two short tails hanging from the back of a headband (fu_characters.head_tails)"""
    Hd = C.head; L = C.headL
    cg = Cage(); wn = C.w(["head", ("neck", 0.010)])
    for sx in (-1, 1):
        u = 0.5 + sx * 0.015
        p0 = Hd.at(u, y_band); n0 = (p0 - V(0, 0.270, L["zc"])).normalized()
        p0 = p0 + n0 * n_off
        pts = [p0]
        for i in range(1, 5):
            t = i / 4
            pts.append(p0 + V(sx * spread * t, -length * t, -0.0030 * t - 0.0015 * math.sin(math.pi * t)))
        nn = [V(0, 0, -1)] * len(pts)
        strip(cg, pts, nn, [half_w, half_w * 1.05, half_w, half_w * 0.95, half_w * 0.85], 0.0008, wn, reg, 1)
    C.add(name, cg)


def sa_mantle(C, TT, reg, end_to=0.088):
    """a broad band from the left shoulder across the front to the right hip and back round + a long end down the left
    front (pl_characters.build_publius's mantle): Barnabas's cream mantle"""
    cg = Cage(); wst = C.w(["chest", "spine", "hips"])
    fr = [(0.0215, 0.2275), (0.0130, 0.2180), (0.0020, 0.2050), (-0.0100, 0.1900), (-0.0210, 0.1740), (-0.0285, 0.1600)]
    path = []
    for x, y in fr:
        a = math.asin(max(-1, min(1, x / (table(TT, y)[0] + 0.003))))
        path.append(shell_point(TT, y, a, 0.0036))
    a_f = math.asin(max(-1, min(1, fr[-1][0] / (table(TT, fr[-1][1])[0] + 0.003))))
    for k_ in (1, 2, 3):                          # round the right side at the hip (it cut straight through before)
        a = lerp(a_f, -math.pi - a_f, k_ / 4)
        path.append(shell_point(TT, fr[-1][1] - 0.002, a, 0.0040))
    for x, y in reversed(fr):
        a = math.pi - math.asin(max(-1, min(1, x / (table(TT, y)[0] + 0.003))))
        path.append(shell_point(TT, y, a, 0.0036))
    path.append(V(0.0235, 0.2318, -0.0012))
    nrms = []
    for p in path:
        n = p - V(0, min(p.y, 0.212), 0); n.y *= 1.0 if p.y > 0.222 else 0.2; nrms.append(n.normalized())
    # broad across the chest and back, narrow where it goes over the shoulder (a broad band folded over itself there
    # and printed as a jagged, torn-looking edge, 2026-12-04)
    hw = [0.0120, 0.0175, 0.0215, 0.0215, 0.0200, 0.0180] + [0.0175] * 3 + [0.0180, 0.0200, 0.0215, 0.0215, 0.0175, 0.0120] + [0.0100]
    pth = path + [path[0]]; nr_ = nrms + [nrms[0]]; hw_ = hw + [hw[0]]
    strip(cg, pth, nr_, hw_, 0.0012, wst, reg, 0, cap=False)
    C.add("mantle", cg, subdiv=1)
    cg = Cage()
    sk = skirt_fn(C, end_to - 0.003, 0.55, 0.0)
    pp, nn, hw = [], [], []
    for i in range(9):
        t = i / 8
        y = lerp(0.2230, end_to, t); x = lerp(0.0255, 0.0320, t)
        a = math.asin(max(-1, min(1, x / (table(TT, max(y, TT[-1][0]))[0] + 0.004))))
        p = shell_point(TT, max(y, TT[-1][0]), a, 0.0040 + 0.0020 * t); p = V(p.x, y, p.z)
        pp.append(p); nn.append((p - V(0, y, 0)).normalized())
        hw.append(lerp(0.0150, 0.0190, t))
    strip(cg, pp, nn, hw, 0.0011, lambda p: sk(wst(p), p), reg, 0)
    C.add("mantleEnd", cg, subdiv=1, piece_as="mantle")


def sa_vest(C, reg, rows, low=0.150, name="vest", off=0.0024):
    """a sleeveless over-vest on the torso (nt's shepherd vest, no wool): open arm holes, a rolled lower edge"""
    V_ = [(y, hw + off, zf + off, zb - off) for y, hw, zf, zb in rows if y >= low]
    ys = [0.2287, 0.2275, 0.2262] + [0.2262 - (0.2262 - 0.2040) * i / 4 for i in range(1, 5)] + \
         [0.2040 - (0.2040 - low) * i / 8 for i in range(1, 9)]
    VV = resample_rows(V_, ys)
    wv = C.w(["hips", "spine", "chest", ("shoulderL", 0.012), ("shoulderR", 0.012)])
    cg = torso_shell(C, VV, 40, (0.2040, 0.2262), math.radians(34), {}, wv, reg, e=2.5,
                     lip_bot=(0.96, 0.0002, 0.0030), direct=True)
    C.add(name, cg, subdiv=0, solidify=0.0008)


def sa_cap(C, name, reg, rim_front, rim_back, thick, NU=40, NV=9, post=None):
    """a cap over the crown: rim from rim_front (brow) to rim_back, thickness thick(u, y)"""
    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(rim_front, rim_back, smoothstep(0.10, 0.42, uu))
    cap_shell(C, name, reg, rim, thick, NU=NU, NV=NV, post=post, top_extra=0.0)
    return rim


def sa_cone_cap(C, name, reg, y_b=0.2900, y_top=0.3380, rim_front=0.2795, rim_back=0.2690, droop=0.010, off=0.0042):
    """the tall guard's tall pointed cloth cap: fitted over the head from the rim to y_b, then a soft cone to a point
    that flops a little backwards"""
    Hd = C.head; L = C.headL
    cg = Cage(); wfn = C.w(["head"])
    Hc = V(0, 0.270, L["zc"] - 0.001)
    NU = 32; us = [k_ / NU for k_ in range(NU)]
    rows = []
    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(rim_front, rim_back, smoothstep(0.10, 0.45, uu))
    for j in range(5):
        row = []
        for u in us:
            y = lerp(rim(u), y_b, j / 4)
            p = Hd.at(u, min(y, L["top"] - 0.0006))
            p = p + (p - Hc).normalized() * (off if j else off * 0.55)
            row.append(p)
        rows.append(row)
    base = [V(q.x, y_b, q.z) for q in rows[-1]]
    rows[-1] = base
    ax = V(0, y_b, L["zc"] - 0.001)
    for j in range(1, 11):
        t = j / 10
        y = lerp(y_b, y_top, t)
        c = ax + V(0, y - y_b, -droop * t * t)
        rows.append([c + (b - ax) * (1 - t) ** 1.15 for b in base])
    rr = [cg.ring(r, wfn) for r in rows]
    for a, b in zip(rr, rr[1:]):
        cg.bridge(a, b, reg, 0)
    cg.fan(rr[-1], ax + V(0, y_top - y_b + 0.0010, -droop), wfn, reg, 0)
    C.add(name, cg, subdiv=1)


# ---- props (rigid on their bones; hidden by the timeline until used; never printed)
def prop_letters(C):
    """a rolled scroll tied with a cord, across the right palm (0.06 final long)"""
    cg = Cage(); hx, hy, hz = HAND_R
    c = V(hx - 0.0020, hy - 0.0040, hz + 0.0050); d = V(0.25, 0.10, 1.0).normalized()
    path = [c + d * (-0.024 + 0.048 * i / 6) for i in range(7)]
    tube_path(cg, path, [0.0048] * 7, 12, None, "letters", 0)
    a = perp(V(0, 1, 0), d); b = d.cross(a)
    ring = [c + a * 0.0052 * math.cos(2 * math.pi * j / 12) + b * 0.0052 * math.sin(2 * math.pi * j / 12) for j in range(13)]
    tube_path(cg, ring, [0.0010] * 13, 6, None, "letters", 0, cap=False)
    C.add("letters", cg, rigid="letters", subdiv=0)


def prop_bread(C):
    """a round flat loaf (0.05 final across) on the right palm"""
    cg = Cage(); hx, hy, hz = HAND_R
    sa_blob(cg, V(hx - 0.0020, hy - 0.0010, hz + 0.0040), 0.0190, 0.0060, 0.0190, None, "bread", 0, NU=20, NV=8)
    C.add("bread", cg, rigid="bread", subdiv=0)


def prop_jug(C):
    """a terracotta water jug with one handle, hanging from the right hand by the handle (0.06 final high)"""
    cg = Cage(); hx, hy, hz = HAND_R
    top = V(hx, hy - 0.0080, hz + 0.0020)
    prof = [(-0.0480, 0.0060), (-0.0470, 0.0120), (-0.0400, 0.0170), (-0.0280, 0.0180), (-0.0160, 0.0140),
            (-0.0080, 0.0075), (-0.0030, 0.0070), (0.0000, 0.0085)]
    lathe_y(cg, top, prof, 18, None, "jug", 0, top_pole=True, bot_pole=True)
    ring = [top + V(0.0, -0.0020 - 0.0100 * (1 - math.cos(math.pi * t)) / 2, 0.0) + V(0, 0, 0.0090 * math.sin(math.pi * t) + 0.0080)
            for t in [i / 10 for i in range(11)]]
    tube_path(cg, ring, [0.0016] * 11, 6, None, "jug", 0)
    C.add("jug", cg, rigid="jug", subdiv=0)


def prop_lantern(C):
    """a small clay lantern hanging 0.03 below the fist on a cord"""
    cg = Cage(); hx, hy, hz = HAND_R
    tube_path(cg, [V(hx, hy - 0.002 - 0.006 * i, hz) for i in range(5)], [0.0008] * 5, 6, None, "lantern", 0)
    c = V(hx, hy - 0.040, hz)
    prof = [(-0.0110, 0.0040), (-0.0100, 0.0095), (-0.0040, 0.0110), (0.0040, 0.0100), (0.0090, 0.0060),
            (0.0120, 0.0030)]
    lathe_y(cg, c, prof, 16, None, "lantern", 0, top_pole=True, bot_pole=True)
    C.add("lantern", cg, rigid="lantern", subdiv=0)


def prop_basket(C):
    """Saul's big woven basket (bone `basket`, under the hips: he kneels inside it) + four rope segments (two ropes
    each) on bones rope1..4 (children of `basket`): the clip lays them along the line rim -> window"""
    floor = 0.0                                   # rest: round his feet (hidden); the clips place the bone
    cg = Cage()
    c = V(0, floor, 0)
    prof = [(0.0000, 0.0300), (0.0000, BASKET_R * 0.86), (0.0060, BASKET_R * 0.96)] + \
           [(0.0060 + (BASKET_H - 0.0100) * i / 11, BASKET_R * (0.98 + 0.07 * i / 11)) for i in range(1, 12)] + \
           [(BASKET_H, BASKET_R * 1.08),
            (BASKET_H + 0.0016, BASKET_R * 1.08 - 0.0040), (BASKET_H - 0.0030, BASKET_R * 1.05 - 0.0035),
            (0.0060, BASKET_R * 0.86 - 0.0030), (0.0040, 0.0200)]
    lathe_y(cg, c, prof, 48, None, "basket", 0, top_pole=True, bot_pole=True, e=2.0)

    def weave(pts, nrm):                          # basket weave: a checker of shallow bumps on the outside
        out = []
        for p, n in zip(pts, nrm):
            r = math.hypot(p.x, p.z)
            if r > BASKET_R * 0.9 and floor + 0.002 < p.y < floor + BASKET_H - 0.002:
                a = math.atan2(p.x, p.z)
                g = math.cos(14 * a + (math.pi if int((p.y - floor) / 0.010) % 2 else 0.0)) * \
                    math.sin(math.pi * ((p.y - floor) % 0.010) / 0.010)
                out.append(p + n * 0.0011 * g)
            else:
                out.append(p)
        return out
    C.add("basket", cg, rigid="basket", subdiv=0, post=weave)
    rim = floor + BASKET_H
    for i in range(ROPE_SEG):                    # each segment: two parallel rope pieces, 0.045 final long, up +y
        cg = Cage()
        b = C.B[f"rope{i + 1}"][0]
        for z in (-0.0055, 0.0055):
            path = [V(b.x, b.y + 0.0350 * t / 6, z) for t in range(7)]
            tube_path(cg, path, [0.0016] * 7, 6, None, "rope", 0)
        C.add(f"rope{i + 1}", cg, rigid=f"rope{i + 1}", subdiv=0)


def build_saul(C):
    """Saul (DESIGN.md §1; three-view turnaround/saul.png): short dark hair and a short neat beard, thick dark brows
    (decal); a deep-red robe to the shins with long sleeves, a wide brown leather belt with a pouch on the right hip, a
    dark-blue open travel cloak over both shoulders and down the back to the calves, with tassels at its two front
    corners (Num 15:38, NOTES.md); sandals. Props: letters, bread, basket + ropes."""
    body(C, sleeve_hide=0.074, leg_hide=0.058)
    build_hair(C)
    R = garment_rows(0.045, flare=1.07, chest=1.02)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.082, sleeve_r=(0.0098, 0.0088), cuff=1.08, folds=0.0030,
                       belt_lo=0.163, skirt_amount=0.55, shin=0.40, seed=41)
    belt_band(C, TT, 0.163, 0.184, "belt")
    cg = Cage(); wb = C.w(["hips", "spine"])       # the pouch on the right hip
    sa_blob(cg, shell_point(TT, 0.155, math.radians(-62), 0.0062), 0.0070, 0.0085, 0.0040, wb, "belt", 0, NU=12, NV=6)
    C.add("pouch", cg, subdiv=1)
    beard_shell(C, "beard", "hair", length=0.0040, thick_c=0.0032, thick_s=0.0022)
    CT = sa_open_coat(C, "cloak", "cloak", R, 0.062, math.radians(30), off=0.0036, skirt_amount=0.55, fold_amp=0.0016)
    cg = Cage(); wsk = C.w(["hips", "spine"])     # tassels: a short cord + a knot at each front corner of the cloak
    sk = skirt_fn(C, 0.062, 0.55, 0.0)
    for sx in (1, -1):
        a = sx * math.radians(32)
        p = shell_point(CT, 0.066, a, 0.0012)
        path = [V(p.x, 0.066 - 0.0048 * i, p.z + 0.0010) for i in range(6)]     # long (Mt 23:5), blue (Num 15:38)
        tube_path(cg, path, [0.0016, 0.0016, 0.0016, 0.0018, 0.0032, 0.0036], 6, lambda q: sk(wsk(q), q), "cloak", 0)
    C.add("tassels", cg, subdiv=0)
    sa_sandals(C, "belt")
    prop_letters(C); prop_bread(C); prop_basket(C)


def build_ananias(C):
    """Ananias (DESIGN.md §1; turnaround/ananias_barnabas.png): small, round, older; rosy cheeks (decal); a grey curly
    beard and a band of grey curls round the back of a bald head under a small brown round cap; a moss-green robe to
    the ankles over a round belly, a brown cord belt; a mustard shawl over both shoulders; sandals. Prop: jug."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    HR = [(0.13, 0.2735), (0.17, 0.2680), (0.205, 0.2610), (0.225, 0.2680), (0.25, 0.2712), (0.275, 0.2690),
          (0.30, 0.2600), (0.36, 0.2565), (0.50, 0.2550)]
    TP = [(0.13, 0.2775), (0.17, 0.2780), (0.25, 0.2830), (0.36, 0.2860), (0.50, 0.2870)]
    mir = lambda u: (u % 1.0) if (u % 1.0) <= 0.5 else 1 - (u % 1.0)
    sa_hair_band(C, "hair", "beard", 0.14, 0.86, lambda u: table(HR, mir(u))[0], lambda u: table(TP, mir(u))[0],
                 lambda u, y: 0.0042, curls=0.0010)
    sa_curly_beard(C, "beard", length=0.0120, thick_c=0.0048, thick_s=0.0032, amp=0.0006)
    R = garment_rows(0.018, flare=1.08, chest=1.04, belly=1.2)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.082, sleeve_r=(0.0100, 0.0098), cuff=1.14, folds=0.0034,
                       belt_lo=0.168, skirt_amount=0.45, shin=0.55, seed=43)
    belt_band(C, TT, 0.168, 0.176, "cap", name="belt", knot=0.012)
    sa_open_coat(C, "shawl", "shawl", R, 0.150, math.radians(22), off=0.0038, skirt_amount=0.30, fold_amp=0.0010,
                 n_folds=7)
    sa_cap(C, "cap", "cap", 0.2895, 0.2860, lambda u, y: 0.0034 + 0.0010 * smoothstep(0.290, 0.298, y))
    sa_sandals(C, "cap")
    prop_jug(C)


def build_barnabas(C):
    """Barnabas (DESIGN.md §1; turnaround/ananias_barnabas.png): big, broad, warm; black curly hair and a full curly
    black beard; a terracotta-orange robe to the lower shin; a cream mantle over the left shoulder, across the chest to
    the right hip, a long end down the left front; a dark-green sash knotted at the side; sandals."""
    body(C, sleeve_hide=0.074, leg_hide=0.044)
    build_hair(C)
    sa_curly_beard(C, "hair", length=0.0105, thick_c=0.0050, thick_s=0.0034, amp=0.0008)
    R = garment_rows(0.032, flare=1.08, chest=1.07, belly=0.6)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.084, sleeve_r=(0.0100, 0.0090), cuff=1.10, folds=0.0032,
                       belt_lo=0.166, skirt_amount=0.50, shin=0.45, seed=47)
    belt_band(C, TT, 0.166, 0.181, "sash", name="sash", knot=-0.020)
    sa_mantle(C, TT, "mantle", end_to=0.090)
    sa_sandals(C, "hair")


def build_judas(C):
    """Judas of Straight Street (fixed paint; turnaround/extras.png): a short brown beard; a blue head cloth to the
    shoulders held by a white band; a sand tunic to the lower shin; a brown apron-sash. Prop: bread."""
    body(C, sleeve_hide=0.074, leg_hide=0.044)
    drop_ears(C)
    beard_shell(C, "beard", "hair", length=0.0080, thick_c=0.0036, thick_s=0.0024)
    R = garment_rows(0.032, flare=1.06)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.070, sleeve_r=(0.0098, 0.0092), cuff=1.10, folds=0.0028,
                       belt_lo=0.168, skirt_amount=0.50, shin=0.45, seed=51)
    belt_band(C, TT, 0.164, 0.182, "apron", name="apron")
    sa_sash_end(C, TT, 0.166, -0.004, 0.072, half_w=0.0110, name="apronEnd", reg="apron")
    headcloth(C, "headcloth", "band", TT)
    sa_sandals(C, "apron")
    prop_bread(C)


def build_priest(C):
    """The high priest (fixed paint; turnaround/extras.png): old, calm, a long white beard; a cream-white robe to the
    ankles with a gold hem band, a gold sash; a blue sleeveless over-robe to mid-shin; a white wrapped turban."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    sa_curly_beard(C, "hair", length=0.0280, thick_c=0.0050, thick_s=0.0030, amp=0.0006, period=0.0060)
    R = garment_rows(0.016, flare=1.10, chest=1.02)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.084, sleeve_r=(0.0100, 0.0118), cuff=1.22, folds=0.0030,
                       belt_lo=0.170, skirt_amount=0.40, shin=0.55, seed=53)
    cg = Cage(); wsk = C.w(["hips", "spine"])
    hem = TT[-1][0]
    ring = [shell_point(TT, hem + 0.0040, 2 * math.pi * j / 96, 0.0010) for j in range(96)]
    ring = [p + C.fold(p) for p in ring]; ring.append(ring[0])
    sk_trim = skirt_fn(C, hem, 0.40, 0.55)
    tube_path(cg, ring, [0.0034] * len(ring), 8, lambda p: sk_trim(wsk(p), p), "gold", 0, cap=False)
    C.add("hemTrim", cg, subdiv=0)
    sa_open_coat(C, "overrobe", "overrobe", R, 0.058, math.radians(26), off=0.0036, skirt_amount=0.45, fold_amp=0.0014)
    belt_band(C, TT, 0.168, 0.180, "gold", name="sash", off=0.0046)
    L = C.headL

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(0.2810, 0.2600, smoothstep(0.10, 0.40, uu))

    def thick(u, y):
        return 0.0068 + 0.0046 * smoothstep(0.280, 0.296, y) - 0.0026 * smoothstep(0.298, 0.304, y)

    def folds(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            a = math.atan2(p.x, p.z)
            out.append(p + n * 0.0007 * math.sin(2 * math.pi * ((p.y - 0.27) / 0.0060) + 1.6 * a))
        return out
    cap_shell(C, "turban", "turban", rim, thick, NU=36, NV=9, post=folds, top_extra=0.0)
    cg = Cage(); wfn = C.w(["head"]); Hd = C.head; Hc = V(0, 0.270, L["zc"] - 0.001)   # the gold front band, on
    NB = 40; pts, nr = [], []                                                             # the turban's surface
    for j in range(NB):
        u = j / NB; uu = u if u <= 0.5 else 1 - u
        y = lerp(0.2852, 0.2790, smoothstep(0.0, 0.5, uu))
        q = Hd.at(u, y); n = (q - Hc).normalized()
        pts.append(q + n * (thick(u, y) + 0.0009)); nr.append(n)
    tang = [(pts[(i + 1) % NB] - pts[i - 1]).normalized() for i in range(NB)]
    band_loop(cg, pts, nr, [t.cross(n).normalized() for t, n in zip(tang, nr)], 0.0026, 0.0010, wfn, "gold", 0)
    C.add("turbanBand", cg, subdiv=1)
    sa_sandals(C, "gold")


def build_tallguard(C):
    """The tall guard (fixed paint; turnaround/extras.png): long and thin, a thin moustache (decal), a tall pointed
    mustard cloth cap that flops back a little; a grey-blue tunic to the knee with short sleeves, a rust sash with a
    hanging end; sandals; no weapons. Prop: lantern."""
    body(C, sleeve_hide=None, leg_hide=0.090)
    HR = [(0.10, 0.2700), (0.20, 0.2610), (0.30, 0.2570), (0.50, 0.2560)]
    TP = [(0.10, 0.2760), (0.20, 0.2745), (0.30, 0.2730), (0.50, 0.2710)]
    mir = lambda u: (u % 1.0) if (u % 1.0) <= 0.5 else 1 - (u % 1.0)
    sa_hair_band(C, "hair", "hair", 0.30, 0.70, lambda u: table(HR, mir(u))[0], lambda u: table(TP, mir(u))[0],
                 lambda u, y: 0.0036)        # dark hair round the back under the cap
    R = garment_rows(0.088, slim=0.90, chest=0.94)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.036, sleeve_r=(0.0098, 0.0094), cuff=1.08, folds=0.0024,
                       belt_lo=0.170, skirt_amount=0.65, seed=55)
    belt_band(C, TT, 0.168, 0.180, "sash", name="sash", knot=0.012)
    sa_cone_cap(C, "cap", "cap")
    sa_sandals(C, "sash")
    prop_lantern(C)


def build_shortguard(C):
    """The short guard (fixed paint; turnaround/extras.png): short and round, a big belly, a bushy black beard, a flat
    round brown cap; the same grey-blue knee tunic and rust sash; sandals; no weapons."""
    body(C, sleeve_hide=None, leg_hide=0.090)
    build_hair(C)
    sa_curly_beard(C, "hair", length=0.0130, thick_c=0.0056, thick_s=0.0036, amp=0.0010)
    R = garment_rows(0.088, chest=1.05, belly=2.4)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.036, sleeve_r=(0.0102, 0.0098), cuff=1.08, folds=0.0024,
                       belt_lo=0.172, skirt_amount=0.65, seed=57)
    belt_band(C, TT, 0.172, 0.184, "sash", name="sash", off=0.0010, knot=0.016)

    def thick(u, y):                              # a flat round cap (pillbox): straight sides, a flat top
        return 0.0094 + 0.0040 * smoothstep(0.284, 0.292, y) - 0.0040 * smoothstep(0.298, 0.302, y)
    sa_cap(C, "cap", "cap", 0.2850, 0.2800, thick)
    sa_sandals(C, "sash")


def build_peter(C):
    """Peter (fixed paint; Real Miracles design, docs/miracles/DESIGN.md §1, on David's body): thick curly black hair
    and beard; a rust-red knee tunic with sleeves rolled to the elbow; a sand sleeveless over-vest; a dark-brown waist
    cloth; a blue-grey head cloth band tied at the back with two tails; sandals."""
    body(C, sleeve_hide=0.052, leg_hide=0.090)
    build_hair(C)
    sa_curly_beard(C, "hair", length=0.0130, thick_c=0.0052, thick_s=0.0034, amp=0.0010)
    R = garment_rows(0.088, chest=1.05)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.058, sleeve_r=(0.0100, 0.0094), cuff=1.16, folds=0.0024,
                       belt_lo=0.168, skirt_amount=0.65, seed=59)
    sa_vest(C, "vest", TT, low=0.148)
    belt_band(C, TT, 0.160, 0.178, "waist", name="waist", off=0.0032, knot=0.010)
    head_band(C, "band", "headcloth", 0.2866, 0.2745, off=0.0068, half_w=0.0068, th=0.0018)
    sa_head_tails(C, "headcloth", "bandTails", 0.2745, 0.0078)
    sa_sandals(C, "waist")


def SA_BUILDERS():
    return {"saul": build_saul, "ananias": build_ananias, "barnabas": build_barnabas, "judas": build_judas,
            "priest": build_priest, "tallguard": build_tallguard, "shortguard": build_shortguard, "peter": build_peter}


UPPER = ("chest", "neck", "shoulderL", "shoulderR", "upperArmL", "upperArmR")
ARM = ("forearmL", "forearmR", "handL", "handR", "fingersL", "fingersR", "fingerTipsL", "fingerTipsR", "thumbL", "thumbR")


def skirt_off_chest(rig, bodyo):
    """LESSONS L64 / L66: nt's garment weights leave chest, neck and shoulder weights (up to 0.75) on robe and cloak
    vertices below the waist, so a bow or a crouch swings the hem up behind like a sail. Every non-arm vertex below the
    spine head gets those weights moved to the spine (near the waist) and the hips (lower), then re-normalised."""
    M = rig.matrix_world
    zs = (M @ rig.data.bones["spine"].head_local).z
    zh = (M @ rig.data.bones["hips"].head_local).z
    me = bodyo.data; Mo = bodyo.matrix_world
    names = {g.index: g.name for g in bodyo.vertex_groups}
    gi = {g.name: g for g in bodyo.vertex_groups}
    for n_ in ("hips", "spine"):
        if n_ not in gi:
            gi[n_] = bodyo.vertex_groups.new(name=n_)
    moved = 0; worst = 0.0
    for v in me.vertices:
        z = (Mo @ v.co).z
        if z >= zs:
            continue
        ws = {names[g.group]: g.weight for g in v.groups}
        if any(ws.get(a, 0.0) > 1e-4 for a in ARM):
            continue
        up = sum(ws.get(u, 0.0) for u in UPPER)
        if up <= 1e-4:
            continue
        worst = max(worst, up)
        t = min(1.0, max(0.0, (zs - z) / max(1e-6, zs - zh)))          # 0 at the waist .. 1 at the hips joint
        for u in UPPER:
            if ws.get(u, 0.0) > 0:
                gi[u].remove([v.index])
        gi["spine"].add([v.index], ws.get("spine", 0.0) + up * (1 - t), 'REPLACE')
        gi["hips"].add([v.index], ws.get("hips", 0.0) + up * t, 'REPLACE')
        moved += 1
    bpy.ops.object.select_all(action='DESELECT'); bodyo.select_set(True); bpy.context.view_layer.objects.active = bodyo
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    print(f"[{rig.name[:-4]}] skirt off the chest: {moved} vertices below the waist, upper weights up to {worst:.2f} "
          f"moved to spine / hips")


COLLAR_Y = 0.2272                               # David space: garment faces above this are the neck opening's lip
NECK_Y = 0.2398                                 # David space: "face" faces wholly below this are the neck (chin 0.241)
GARMENTS = {"robe": "robe", "tunic": "tunic", "cloak": "cloak", "shawl": "shawl", "overrobe": "overrobe"}


def flat_collar(ch, bodyo):
    """The garment's neck opening (the lip round the collar) projected onto the printed beard / neck lines and showed
    as a black ring with white specks under Saul's short beard (A53 + cover render 2026-12-04, LESSONS L66): every
    garment face above COLLAR_Y takes the garment's own clean texel (the flat-part pass's anchor)"""
    if not NT_ANCHORS:
        return
    me = bodyo.data
    pid = [0] * len(me.polygons); me.attributes["dg_piece"].data.foreach_get("value", pid)
    uv = me.uv_layers["UVMap"].data; n = 0; nk = 0
    for p in me.polygons:
        c_, part, _k = PIECE_TABLE[pid[p.index] - 1]
        if part == "face" and max(me.vertices[v].co.z for v in p.vertices) / K[ch] < NECK_Y:
            a = NT_ANCHORS.get((ch, "skin"))           # the neck under the chin: printed between the beard and the
            if a is not None:                          # collar lines, where they merge into a kept dark block
                for li in p.loop_indices:
                    uv[li].uv = a[0]
                nk += 1
            continue
        reg = GARMENTS.get(part)
        if not reg:
            continue
        if min(me.vertices[v].co.z for v in p.vertices) / K[ch] < COLLAR_Y:
            continue
        a = NT_ANCHORS.get((ch, reg))
        if a is None:
            continue
        for li in p.loop_indices:
            uv[li].uv = a[0]
        n += 1
    print(f"[{ch}] collar: {n} garment faces above the neck line, {nk} neck faces under the chin -> one clean texel")


def SA_BEFORE_DISPATCH():
    """(1) the hidden hand props are never on the colouring sheet: hide them for the printed cast's ID render (the
    extras' paint keeps them: their colour comes from that render); (2) printed props take one texel of the set's
    printed region (design.json set.propAnchors), rope segments the basket's."""
    global render, build_character
    _render = render

    def render(path):
        if os.path.basename(path) == "id_2x.png" and not SA_EXTRAS_RUN:
            hid = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split("_", 1)[-1] in PROP_PARTS]
            for o in hid:
                o.hide_render = True
            _render(path)
            for o in hid:
                o.hide_render = False
        else:
            _render(path)
    _bc = build_character

    def build_character(ch):
        rig, bodyo, props, cq = _bc(ch)
        skirt_off_chest(rig, bodyo)
        flat_collar(ch, bodyo)
        if SA_EXTRAS_RUN:
            return rig, bodyo, props, cq
        try:
            anchors = json.load(open(NT_DESIGN_JSON)).get("set", {}).get("propAnchors", {})
        except Exception:
            anchors = {}
        for o in props:
            part = o.name.split("_", 1)[-1]
            key = f"{ch}/{'basket' if part.startswith('rope') else part}"
            a = anchors.get(key, {}).get("uv")
            if not a:
                print(f"[{ch}] prop {part}: no set anchor {key} (keeps its flat texel)")
                continue
            uv = o.data.uv_layers["UVMap"].data
            for li in range(len(uv)):
                uv[li].uv = (a[0], a[1])
            print(f"[{ch}] prop {part}: set anchor {key} -> {a}")
        return rig, bodyo, props, cq


# ----------------------------------------------------------------------------------------------- run it
exec(compile(patched_nt_source(), NT_PATH, "exec"), globals())


def run(m):
    os.makedirs(NT_WORK, exist_ok=True)
    if m in ("design", "all"):
        mode_design()
    if m in ("faces", "all"):
        mode_faces()
    if m in ("build", "all"):
        run_blender("build"); mode_compose()
    if m == "all":                                 # second pass: the flat parts read the first pass's ID render
        run_blender("build"); mode_compose()
    if m == "compose":
        mode_compose()
    if m in ("extras", "all"):
        os.environ["SA_EXTRAS"] = "1"
        try:
            run_blender("build"); mode_extras_compose()
            run_blender("build"); mode_extras_compose()
        finally:
            os.environ.pop("SA_EXTRAS", None)
    if m in ("previews", "all"):
        mode_previews()
    if m in ("verify",):
        run_blender("verify")


if not IN_BLENDER and __name__ == "__main__":
    for m_ in (sys.argv[1:] or ["all"]):
        run(m_)
