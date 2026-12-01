"""Paul and the Big Storm (story pack `paul`): characters julius, paul, skipper, publius (printed), elder (fixed paint,
`model/extras_paint.png`) + gabriel (pack #0's archangel, rescaled, fixed paint). Contract: docs/paul/CONTRACT.md §2-§4,
look: docs/paul/DESIGN.md §0-§1, notes: docs/paul/RIG.md.

The David way (owner 2026-11-30, docs/LESSONS.md L51 / L54): every person is David & Goliath's David body. This script
runs pipeline/nt_characters.py (The First Christmas, which runs pipeline/dg_build.py) in its own namespace with literal
patches applied in memory (asserted, so a change upstream fails loudly; the zc_characters.py method). Neither
nt_characters.py nor dg_build.py is edited. What nt_characters.py brings: the build at David's size then scaled by k
BEFORE UVs, the clothing helpers (garment_rows / build_garment / belt_band / cap_shell / beard_shell / tube_path / box),
one_sided_uvs, the FLAT + FALLBACK flat-part pass (reads the previous build's ID render: run `build` twice), compose,
gabriel. What this file adds: the pack constants, five builders (new clothes on David's body), the hidden hand props
(bread, sticks, viper: rigid on prop bones, never printed, one clean texel of a printed region), the faces (PIL, David's
decal style), the not-printed elder (a second build into a work folder -> elder.glb + extras_paint.png).

Run from the repo root:
  python3 pipeline/pl_characters.py design      # assets/paul/design.json: characters, palette, faceDecals, sheet
  python3 pipeline/pl_characters.py faces       # docs/paul/design/faces/<ch>_<expr>.png (PIL, 512 px)
  python3 pipeline/pl_characters.py build       # Blender: GLBs, characters.blend, ID render (+ compose); run twice
  python3 pipeline/pl_characters.py extras      # Blender: the elder (twice) -> model/elder.glb + extras_paint.png
  python3 pipeline/pl_characters.py gabriel     # model/gabriel.glb (pack #0, scaled 0.645) + gabriel_paint.png
  python3 pipeline/pl_characters.py previews    # model/preview_<ch>.png (front, 3/4, side, back)
  python3 pipeline/pl_characters.py verify      # re-import every GLB (bones, tris, UV sets)
  python3 pipeline/pl_characters.py all
Blender: $BLENDER (default /tmp/paul_work/bl.sh if it exists: one Blender at a time). Work files: $PL_WORK/chars
(default /tmp/paul_work/chars).
"""
import json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NT_PATH = os.path.join(HERE, "nt_characters.py")
PL_EXTRAS_RUN = os.environ.get("PL_EXTRAS") == "1"           # the elder's own build (not printed)
PL_WORK_ROOT = os.environ.get("PL_WORK", "/tmp/paul_work")
if "BLENDER" not in os.environ and os.path.exists("/tmp/paul_work/bl.sh"):
    os.environ["BLENDER"] = "/tmp/paul_work/bl.sh"

PRINTED = ("julius", "paul", "skipper", "publius")
EXTRAS = ("elder",)
ALL_CHARS = PRINTED + EXTRAS
PL_K = {"julius": 1.06, "paul": 1.02, "skipper": 0.96, "publius": 1.05, "elder": 0.97}
PL_SLOT = {"julius": (-0.34, 0.015), "paul": (0.0, 0.015), "skipper": (0.34, 0.015), "publius": (0.28, 0.40),
           "elder": (0.0, 0.015)}                            # elder: his place in extras_paint.png (art-rect space)
PL_PALETTE = {
    "julius": {"skin": "#E0A982", "helmet": "#E3B04B", "crest": "#E8553D", "armour": "#D9A93A", "tunic": "#E8553D",
               "cloak": "#B8432F"},
    "paul": {"skin": "#D9A07A", "hair": "#6B4226", "robe": "#B8432F", "cloak": "#2F5F9E", "belt": "#9A5A2C"},
    "skipper": {"skin": "#E8B48C", "beard": "#C7652A", "cap": "#F59A2F", "tunic": "#4BA3E3", "stripes": "#FFC93C"},
    "publius": {"skin": "#D29A70", "hair": "#5E3A22", "tunic": "#F1E6CC", "mantle": "#4DB37A", "sash": "#FFC93C"},
    "elder": {"skin": "#E6B89A", "hair": "#F4F2EC", "shirt": "#E6D8BA"},       # linen shirt: the white head stays apart
}
PL_REGION_NAMES = {"skin": ("皮肤", "skin"), "hair": ("头发和胡子", "hair and beard"), "beard": ("胡子", "beard"),
                   "robe": ("长袍", "robe"), "cloak": ("斗篷", "cloak"), "belt": ("皮带", "belt"),
                   "helmet": ("头盔", "helmet"), "crest": ("盔缨", "crest"), "armour": ("铠甲", "armour"),
                   "tunic": ("外衣", "tunic"), "cap": ("水手帽", "cap"), "stripes": ("条纹", "stripes"),
                   "mantle": ("披肩", "mantle"), "sash": ("腰带", "sash"), "shirt": ("睡袍", "night shirt")}
PL_EXPRESSIONS = {
    "paul": ["kind", "talk", "warn", "pray", "awe", "joy", "determined"],
    "julius": ["stern", "talk", "think", "alarmed", "smile"],
    "skipper": ["grin", "laugh", "talk", "scared", "amazed", "munch"],
    "publius": ["smile", "talk", "gasp", "amazed", "joy"],
    "elder": ["sick", "joy"],
}
PL_DEFAULT = {"paul": "kind", "julius": "stern", "skipper": "grin", "publius": "smile", "elder": "sick"}
PL_CLIP_EXPRESSION = {
    "paul": {"idle": "kind", "walk": "kind", "talk": "talk", "wave": "joy", "cheer": "joy", "pray": "pray",
             "hold_on": "determined", "wade": "determined", "warn": "warn", "encourage": "talk",
             "give_thanks": "pray", "gather": "kind", "feed_fire": "kind", "shake_off": "determined",
             "lay_hands": "pray"},
    "julius": {"idle": "stern", "walk": "stern", "talk": "talk", "cheer": "smile", "point": "stern",
               "hold_on": "alarmed", "wade": "stern", "think": "think", "command": "stern"},
    "skipper": {"idle": "grin", "walk": "grin", "talk": "talk", "wave": "grin", "cheer": "laugh", "point": "grin",
                "hold_on": "scared", "wade": "scared", "laugh_boast": "laugh", "steer": "grin", "throw": "scared",
                "surprised": "amazed", "eat": "munch"},
    "publius": {"idle": "smile", "walk": "smile", "talk": "talk", "wave": "joy", "cheer": "joy", "welcome": "smile",
                "gasp": "gasp", "amazed": "amazed"},
    "elder": {"idle": "joy", "wave": "joy", "lie_sick": "sick", "sit_up": "joy"},
}
PROP_PARTS = ("bread", "sticks", "viper")                   # hidden hand props of paul (never printed)


def PL_CONSTANTS():
    """runs inside nt_characters.py's source right after its constants (the hook patch below)"""
    global SID, NT_ASSETS, NT_MODEL, NT_SHEET, NT_WORK, NT_DESIGN_JSON, FACE_DIR, NT_CHARS, K, SLOT, PALETTE, \
        REGION_NAMES, EXPRESSIONS, DEFAULT_EXPR, CLIP_EXPRESSION, TRIS_MAX
    SID = "paul"
    NT_ASSETS = os.path.join(ROOT, "assets", SID)
    NT_DESIGN_JSON = os.path.join(NT_ASSETS, "design.json")
    FACE_DIR = os.path.join(ROOT, "docs", SID, "design", "faces")
    if PL_EXTRAS_RUN:
        NT_WORK = os.path.join(PL_WORK_ROOT, "chars", "extras")
        NT_MODEL = os.path.join(PL_WORK_ROOT, "chars", "extras_model")
        NT_SHEET = os.path.join(PL_WORK_ROOT, "chars", "extras_nosheet")      # no line art: fixed paint
        NT_CHARS = EXTRAS
    else:
        NT_WORK = os.path.join(PL_WORK_ROOT, "chars")
        NT_MODEL = os.path.join(NT_ASSETS, "model")
        NT_SHEET = os.path.join(NT_ASSETS, "sheet")
        NT_CHARS = PRINTED
    for d in (NT_WORK, NT_MODEL):
        os.makedirs(d, exist_ok=True)
    K, SLOT, PALETTE, REGION_NAMES = PL_K, PL_SLOT, PL_PALETTE, PL_REGION_NAMES
    EXPRESSIONS, DEFAULT_EXPR, CLIP_EXPRESSION = PL_EXPRESSIONS, PL_DEFAULT, PL_CLIP_EXPRESSION
    TRIS_MAX = 25000


# =============================================================================================== design.json
def bones_david_space(ch, dg):
    """David's local bones, open hands both sides (right fingers mirror the left) + this pack's extra bones:
    paul: prop bones bread / sticks (handR) and viper (handL); julius: cloak1 (chest, the cloak's swing bone)."""
    B = json.loads(json.dumps(dg["characters"]["david"]["bonesLocal"]))
    for n in ("slingCord1", "slingCord2", "slingPouch", "stone"):
        B.pop(n)
    for n in ("fingers", "fingerTips", "thumb"):
        L = B[n + "L"]
        B[n + "R"] = {"head": [-L["head"][0], L["head"][1], L["head"][2]], "tail": [-L["tail"][0], L["tail"][1], L["tail"][2]],
                      "parent": L["parent"][:-1] + "R"}
    if ch == "paul":
        B["bread"] = {"head": [-0.1080, 0.1380, 0.0060], "tail": [-0.1080, 0.1500, 0.0060], "parent": "handR"}
        B["sticks"] = {"head": [-0.1075, 0.1385, 0.0050], "tail": [-0.1075, 0.1505, 0.0050], "parent": "handR"}
        B["viper"] = {"head": [0.0989, 0.1521, 0.0], "tail": [0.1060, 0.1450, 0.0], "parent": "handL"}
    if ch == "julius":
        B["cloak1"] = {"head": [0.0, 0.2180, -0.0170], "tail": [0.0, 0.1500, -0.0260], "parent": "chest"}
    return B


def PL_EXTRA_BONES(FINGER_BONES):
    return {"julius": FINGER_BONES + ["cloak1"], "paul": FINGER_BONES + ["bread", "sticks", "viper"],
            "skipper": list(FINGER_BONES), "publius": list(FINGER_BONES), "elder": list(FINGER_BONES)}


def design_doc(final=True):
    dg = dg_design()
    z = json.load(open(os.path.join(ROOT, "assets/zacchaeus/design.json")))
    out = json.load(open(NT_DESIGN_JSON)) if os.path.exists(NT_DESIGN_JSON) else {}
    out.update({
        "version": 1, "generatedBy": "pipeline/pl_characters.py design (characters, palette, faceDecals, sheet, lines); "
                                     "the \"set\" key is written by pipeline/pl_malta.py",
        "artHeightUnits": 1.227, "lines": z["lines"], "units": dg["units"],
        "restPose": {"armDegBelowHorizontal": 45.0, "facing": "+Z", "body": "David & Goliath's David (pipeline/dg_build.py), "
                     "scaled by characters.<id>.k"},
        "modelling": {"trisMax": {ch: TRIS_MAX for ch in ALL_CHARS}, "method": dg["modelling"]["method"]},
        "characters": {ch: char_entry(ch, dg, final) for ch in ALL_CHARS},
        "palette": {ch: PALETTE[ch] for ch in ALL_CHARS},
        "faceDecals": {ch: {"rectLocal": rect_of(ch) if final else [-0.0175, 0.2425, 0.0175, 0.2775], "px": 512,
                            "files": {e: f"docs/{SID}/design/faces/{ch}_{e}.png" for e in EXPRESSIONS[ch]},
                            "clipExpression": CLIP_EXPRESSION[ch], "default": DEFAULT_EXPR[ch]} for ch in ALL_CHARS},
        "props": {"paul": {p: {"bone": p, "mesh": f"paul_{p}", "hiddenByDefault": True,
                               "texel": "one clean texel of a printed region (FLAT)"} for p in PROP_PARTS}},
    })
    sheet = json.loads(json.dumps(z["sheet"]))
    sheet["title"].update(PL_TITLE)
    sheet["footer"]["lines"] = ["四个黑方块要完整拍进画面 · 不要涂到黑方块上", "使徒行传 27–28 · Acts 27–28"]
    out["sheet"] = sheet
    return out


PL_TITLE = {"hanzi": "保罗与大风暴", "pinyin": "bǎo luó yǔ dà fēng bào", "english": "Paul and the Big Storm",
            "box": 70, "gap": 48, "cy": 98,
            "note": "box/gap/cy chosen 2026-12-02 with tools/story/sheet_paul.py title-search: worst title-band NCC "
                    "against every other sheet 0.40 (gabriel-A4); box 74 / gap 20 gave 0.57"}


def mode_design():
    out = design_doc(True)
    for ch in EXTRAS:                                 # not on the sheet: no sheet place, own paint texture
        e = out["characters"][ch]
        e.pop("sheetX", None); e.pop("sheetY", None)
        e["paint"] = "extras_paint.png"
        e["paintNote"] = "built at (0, 0.015) of extras_paint.png (art-rect UV space); pipeline/pl_characters.py extras"
    if os.path.exists(NT_DESIGN_JSON):                # merge with a concurrent writer of the "set" key
        cur = json.load(open(NT_DESIGN_JSON))
        if "set" in cur:
            out["set"] = cur["set"]
    os.makedirs(NT_ASSETS, exist_ok=True)
    json.dump(out, open(NT_DESIGN_JSON, "w"), ensure_ascii=False, indent=1)
    print("design.json:", {ch: (out["characters"][ch]["height"], SLOT[ch]) for ch in ALL_CHARS})


# =============================================================================================== faces (PIL)
FACE_LOOK = {   # brow colour, iris, eye scale, lid weight, beard (light rim under the mouth strokes, L42)
    "paul": ((84, 56, 38, 255), (92, 62, 40), 0.96, 13, True),
    "julius": ((110, 58, 36, 255), (70, 92, 70), 1.0, 13, False),
    "skipper": ((176, 92, 40, 255), (70, 110, 150), 1.04, 12, True),
    "publius": ((74, 48, 32, 255), (84, 58, 38), 1.0, 13, True),
    "elder": ((214, 208, 198, 255), (96, 80, 66), 0.94, 11, True),
}


def draw_face(ch, ex, path):
    """512 px face decal in David's style (nt_characters.draw_face, extended with this pack's expressions)."""
    from PIL import Image, ImageDraw, ImageFilter
    EYE_L, EYE_R, EYE_Y, BROW_Y, MOUTH_Y = 372, 140, 151, 92, 404
    S = 4; W = 512 * S
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = (38, 30, 24, 255); rimc = (236, 214, 190, 255)
    brow_col, iris, big, lid_w, beard = FACE_LOOK[ch]
    mode = {"pray": "closed", "sick": "half", "joy": "happy", "laugh": "happy", "munch": "happy", "warn": "wide",
            "alarmed": "wide", "scared": "wide", "amazed": "wide", "gasp": "wide", "awe": "up", "think": "side",
            "determined": "narrow", "stern": "narrow"}.get(ex, "open")

    def P(x, y): return (x * S, y * S)

    def line(pts, w, col=ink, rim=False):
        pts = [P(*p) for p in pts]
        if rim and beard:
            d.line(pts, fill=rimc, width=int((w + 9) * S), joint="curve")
            for p in (pts[0], pts[-1]):
                r = (w + 9) * S / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=rimc)
        d.line(pts, fill=col, width=int(w * S), joint="curve")
        for p in (pts[0], pts[-1]):
            r = w * S / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

    def arc_pts(cx, cy, rx, ry, a0, a1, n=24):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]

    def blob(box, fill, rim_w=8):
        if beard:
            x0, y0, x1, y1 = box
            d.ellipse((*P(x0 - rim_w, y0 - rim_w), *P(x1 + rim_w, y1 + rim_w)), fill=rimc)
        return box
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        rx, ry = 62 * big, (44 if mode == "wide" else (26 if mode == "narrow" else 34)) * big
        if mode in ("open", "wide", "up", "side", "narrow", "half"):
            d.ellipse((*P(ex_ - rx, EYE_Y - ry), *P(ex_ + rx, EYE_Y + ry)), fill=(255, 255, 255, 255), outline=ink, width=4 * S)
            ir = (24 if mode == "wide" else 27) * big
            dy = {"up": -13, "half": 8}.get(mode, 2)
            ix = ex_ - sx * 2 + (22 if mode == "side" else 0)
            d.ellipse((*P(ix - ir, EYE_Y + dy - ir), *P(ix + ir, EYE_Y + dy + ir)), fill=(*iris, 255))
            pr = ir * 0.5
            d.ellipse((*P(ix - pr, EYE_Y + dy - pr), *P(ix + pr, EYE_Y + dy + pr)), fill=(25, 18, 14, 255))
            hr = ir * 0.32
            d.ellipse((*P(ix + 0.35 * ir - hr, EYE_Y + dy - 0.45 * ir - hr), *P(ix + 0.35 * ir + hr, EYE_Y + dy - 0.45 * ir + hr)),
                      fill=(255, 255, 255, 255))
            if mode == "half":                                   # heavy, drooping lids (fever)
                d.chord((*P(ex_ - rx - 4, EYE_Y - ry - 6), *P(ex_ + rx + 4, EYE_Y + ry + 2)), 180, 360,
                        fill=(214, 150, 120, 255))
                line(arc_pts(ex_, EYE_Y - 2, rx + 3, 6, 180, 360), lid_w)
            else:
                line(arc_pts(ex_, EYE_Y + 4, rx + 3, ry + 6, 200, 340), lid_w)
        elif mode == "closed":
            line(arc_pts(ex_, EYE_Y - 6, rx * 0.95, ry * 0.9, 20, 160), 12)
        elif mode == "happy":
            line(arc_pts(ex_, EYE_Y + 16, rx * 0.9, ry * 1.1, 200, 340), 13)
    # brows: (lift, inner tilt) per expression
    lift, tilt = {"warn": (-22, 0), "alarmed": (-24, -6), "scared": (-18, -14), "amazed": (-22, 0), "gasp": (-24, 0),
                  "awe": (-18, -4), "pray": (8, 0), "sick": (2, -12), "joy": (-8, 0), "laugh": (-10, 0),
                  "determined": (6, 14), "stern": (8, 16), "think": (-6, 8), "munch": (-4, 0)}.get(ex, (0, 0))
    bw = 17 if ch in ("julius", "paul", "skipper") else 15
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        pts = [(ex_ - sx * 62, BROW_Y + lift + 14 + tilt), (ex_ - sx * 14, BROW_Y + lift - 4 + tilt * 0.3),
               (ex_ + sx * 56, BROW_Y + lift + 10 - tilt * 0.5)]
        if ex == "think" and sx == -1:
            pts = [(x, y - 14) for x, y in pts]                  # one brow up
        line(pts, bw, brow_col)
    # cheeks
    if ex in ("joy", "laugh", "sick", "munch", "grin", "smile") or ch == "skipper":
        strength = 130 if ex == "sick" else (100 if ch == "skipper" else 80)
        for ex_ in (EYE_L, EYE_R):
            blush = Image.new("RGBA", (W, W), (0, 0, 0, 0)); bd = ImageDraw.Draw(blush)
            rr = 62 if ex == "munch" else 50
            bd.ellipse((*P(ex_ - rr, EYE_Y + 60), *P(ex_ + rr, EYE_Y + 60 + rr * 0.9)), fill=(235, 110, 100, strength))
            im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(10 * S)))
        d = ImageDraw.Draw(im)
    # mouth (light rim on bearded faces, red interior: L42)
    mx, my = 256, MOUTH_Y
    red, pink = (122, 40, 34, 255), (214, 104, 96, 255)
    if ex == "talk":
        blob((mx - 46, my - 26, mx + 46, my + 30), None)
        d.ellipse((*P(mx - 46, my - 26), *P(mx + 46, my + 30)), fill=red, outline=ink, width=8 * S)
        d.ellipse((*P(mx - 26, my + 6), *P(mx + 26, my + 24)), fill=pink)
    elif ex in ("warn", "alarmed", "amazed", "gasp", "awe"):
        r = {"warn": 24, "awe": 22, "gasp": 32}.get(ex, 28)
        blob((mx - r * 0.8, my - r, mx + r * 0.8, my + r), None)
        d.ellipse((*P(mx - r * 0.8, my - r), *P(mx + r * 0.8, my + r)), fill=red, outline=ink, width=8 * S)
    elif ex in ("joy", "laugh", "grin"):
        wd = {"laugh": 80, "grin": 70}.get(ex, 74)
        blob((mx - wd, my - 46, mx + wd, my + 52), None)
        d.chord((*P(mx - wd, my - 46), *P(mx + wd, my + 52)), 0, 180, fill=red, outline=ink, width=8 * S)
        if ex == "grin":
            d.rectangle((*P(mx - wd * 0.8, my + 4), *P(mx + wd * 0.8, my + 16)), fill=(250, 246, 236, 255))
        else:
            d.ellipse((*P(mx - 34, my + 18), *P(mx + 34, my + 44)), fill=pink)
        line([(mx - wd, my + 3), (mx + wd, my + 3)], 8)
    elif ex == "scared":
        pts = [(mx - 50 + 100 * i / 8, my + 6 + (8 if i % 2 else -8)) for i in range(9)]
        line(pts, 9, rim=True)
    elif ex == "munch":
        line([(mx - 40, my + 4), (mx - 14, my - 4), (mx + 12, my + 6), (mx + 40, my - 2)], 10, rim=True)
    elif ex in ("pray", "sick"):
        if ex == "sick":
            line(arc_pts(mx, my + 22, 30, 16, 205, 335), 9, rim=True)
        else:
            line([(mx - 22, my + 2), (mx, my + 6), (mx + 22, my + 2)], 9, rim=True)
    elif ex in ("stern", "determined"):
        line([(mx - 36, my + 4), (mx + 36, my + 4)] if ex == "stern" else arc_pts(mx, my - 12, 40, 16, 30, 150),
             11, rim=True)
    elif ex == "think":
        line([(mx - 30, my + 8), (mx + 4, my + 4), (mx + 30, my - 6)], 10, rim=True)
    else:   # kind / smile
        wdt = {"smile": 72, "kind": 64}.get(ex, 64)
        line(arc_pts(mx, my - 24, wdt, 30, 25, 155), 11, rim=True)
    im = im.resize((512, 512), Image.LANCZOS)
    im.save(path)


def mode_faces():
    os.makedirs(FACE_DIR, exist_ok=True)
    from PIL import Image
    tiles = []
    for ch in ALL_CHARS:
        for ex in EXPRESSIONS[ch]:
            p = os.path.join(FACE_DIR, f"{ch}_{ex}.png"); draw_face(ch, ex, p); tiles.append(p)
    Wn = 7; sheet = Image.new("RGBA", (192 * Wn, 192 * ((len(tiles) + Wn - 1) // Wn)), (226, 186, 150, 255))
    for i, p in enumerate(tiles):
        sheet.alpha_composite(Image.open(p).resize((192, 192)), ((i % Wn) * 192, (i // Wn) * 192))
    sheet.convert("RGB").save(os.path.join(FACE_DIR, "overview.png"))
    print("faces:", len(tiles))


# =============================================================================================== extras + previews (python3)
def mode_extras_compose():
    """the elder's build -> model/elder.glb and extras_paint.png (his ID render painted in his palette, a soft crayon
    grain, colours bled 12 px outward so silhouette samples never reach the background)"""
    import numpy as np
    from PIL import Image
    ew = os.path.join(PL_WORK_ROOT, "chars", "extras"); em = os.path.join(PL_WORK_ROOT, "chars", "extras_model")
    src = json.load(open(os.path.join(ew, "id_2x.json")))
    shutil.copy(os.path.join(ew, "id_2x.png"), os.path.join(em, "id_characters_2x.png"))
    json.dump({"size": src["size"], "ids": src["ids"]}, open(os.path.join(em, "id_characters_2x.json"), "w"), indent=1)
    a = np.asarray(Image.open(os.path.join(ew, "id_2x.png")).convert("RGBA")).astype(int)
    kk = np.rint((a[..., 0] - 16) / 16) + 15 * np.rint((a[..., 1] - 16) / 16) + 225 * np.rint((a[..., 2] - 64) / 64)
    kk = np.where(a[..., 3] > 127, kk, 0).astype(int)
    h, w = kk.shape
    out = np.zeros((h, w, 3), np.float32); got = kk > 0
    for e in src["ids"]:
        hx = PL_PALETTE[e["char"]].get(e["region"], "#cccccc").lstrip("#")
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
    im.save(os.path.join(ROOT, "assets/paul/model/extras_paint.png"))
    shutil.copy(os.path.join(em, "elder.glb"), os.path.join(ROOT, "assets/paul/model/elder.glb"))
    print("extras: elder.glb + extras_paint.png", im.size)


def mode_previews():
    """model/preview_<ch>.png: front, 3/4, side, back (demo palette, workbench) side by side, 300 px each"""
    from PIL import Image
    for ch in ALL_CHARS:
        wdir = os.path.join(PL_WORK_ROOT, "chars", "extras" if ch in EXTRAS else "")
        ims = [Image.open(os.path.join(wdir, f"prev_{ch}_{y}.png")).convert("RGB").resize((300, 300))
               for y in (0, 35, 90, 180) if os.path.exists(os.path.join(wdir, f"prev_{ch}_{y}.png"))]
        if not ims:
            continue
        s = Image.new("RGB", (300 * len(ims), 300), (250, 246, 236))
        for i, m in enumerate(ims):
            s.paste(m, (300 * i, 0))
        s.save(os.path.join(ROOT, "assets/paul/model", f"preview_{ch}.png"))
    print("previews written")


# =============================================================================================== exec nt_characters.py
NT_PATCHES = [   # (old, new, expected count) applied to nt_characters.py's source before it runs here
    ('TRIS_MAX = 40000\n', 'TRIS_MAX = 40000\nPL_CONSTANTS()\n', 1),
    ('def bones_david_space(ch, dg):', 'def _nt_bones_david_space(ch, dg):', 1),
    ('def design_doc(final=True):', 'def _nt_design_doc(final=True):', 1),
    ('def mode_design():', 'def _nt_mode_design():', 1),
    ('def draw_face(ch, ex, path):', 'def _nt_draw_face(ch, ex, path):', 1),
    ('def mode_faces():', 'def _nt_mode_faces():', 1),
    ('if not IN_BLENDER:\n    if __name__ == "__main__":', 'if not IN_BLENDER:\n    if False:', 1),
    ('    EXTRA_BONES = {"mary": FINGER_BONES,', '    EXTRA_BONES = PL_EXTRA_BONES(FINGER_BONES); _nt_extra = {"mary": FINGER_BONES,', 1),
    ('    MIN_DEPTH = 9 ', '    FLAT, FALLBACK = PL_FLAT, PL_FALLBACK\n    MIN_DEPTH = 9 ', 1),
    ('    NT_BUILDERS.update({"mary": build_mary, "joseph": build_joseph, "shepherd": build_shepherd, "magus": build_magus,\n'
     '                        "baby": build_baby})', '    NT_BUILDERS.update(PL_BUILDERS())', 1),
    ('    ONLY = os.environ.get("NT_ONLY")', '    ONLY = os.environ.get("PL_ONLY")', 1),
    ('    {"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()',
     '    PL_BEFORE_DISPATCH()\n    {"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()', 1),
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
PL_FLAT = {
    "julius": {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin",
               "sandalL": "cloak", "sandalR": "cloak", "sandalStrapsL": "cloak", "sandalStrapsR": "cloak",
               "fibulae": "armour", "cloak": "cloak"},
    "paul": {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin",
             "sandalL": "belt", "sandalR": "belt", "sandalStrapsL": "belt", "sandalStrapsR": "belt",
             "hair": "hair", "belt": "belt", "beltEnds": "belt", "bread": "skin", "sticks": "belt", "viper": "hair"},
    "skipper": {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin",
                "stripe1": "stripes", "stripe2": "stripes", "capRoll": "cap", "hair": "beard"},
    "publius": {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin",
                "sandalL": "hair", "sandalR": "hair", "sandalStrapsL": "hair", "sandalStrapsR": "hair",
                "sash": "sash", "sashEnds": "sash", "mantle": "mantle"},
    "elder": {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin"},
}
PL_FALLBACK = {("paul", "belt"): "robe", ("julius", "cloak"): "tunic", ("julius", "armour"): "helmet",
               ("skipper", "stripes"): "tunic", ("skipper", "beard"): "cap", ("publius", "sash"): "tunic",
               ("publius", "hair"): "tunic"}


def pl_sandals(C, reg):
    """David's sandals (soles + ankle strap + instep strap) in a given region (nt_characters.sandals, region param)"""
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


def pl_hair_band(C, name, reg, u0, u1, rim, top, thick, NU=28, NV=7):
    """an open band of hair round the sides and back of the head (u0 -> u1 through the back, u = 0 is the face),
    rows rim(u) -> top(u); every edge is tucked under the scalp, so the bald dome above has no visible rim"""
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
    C.add(name, cg)


def pl_shell_rows(R, hem, off_side, off_front, off_back, top=0.2287):
    rows = [(y, hw + off_side, zf + off_front, zb - off_back) for y, hw, zf, zb in R if hem - 1e-6 <= y <= top + 1e-6]
    if rows[-1][0] > hem + 1e-6:
        hw, zf, zb = table(R, hem)
        rows.append((hem, hw + off_side, zf + off_front, zb - off_back))
    return rows


def pl_dense(rows, hem, top=0.2287):
    ys = [top, 0.2275, 0.2262] + [0.2262 - (0.2262 - 0.2040) * i / 4 for i in range(1, 5)]
    n = max(6, int((0.2040 - hem) / 0.006))
    ys += [0.2040 - (0.2040 - hem) * i / n for i in range(1, n + 1)]
    return resample_rows(rows, [y for y in ys if y <= rows[0][0] + 1e-9])


def pl_open_coat(C, name, reg, R, hem, open_ang=math.radians(31.5), off=0.0032, skirt_amount=0.50, shin=0.0):
    """a sleeveless open coat over a garment (Paul's travel cloak): the garment's rows pushed out, open arm holes, the
    front cut open (the shell columns within open_ang of the front, N = 40: 9 deg apart), a rolled hem, thickness"""
    rows = pl_shell_rows(R, hem, off, off, off)
    TT = pl_dense(rows, hem)
    wt0 = C.w(["hips", "spine", "chest", ("neck", 0.008), ("shoulderL", 0.012), ("shoulderR", 0.012)])
    sk = skirt_fn(C, hem, skirt_amount, shin)
    cg = torso_shell(C, TT, 40, (0.2040, 0.2262), math.radians(36), {}, lambda p: sk(wt0(p), p), reg, e=2.5,
                     lip_top=None, lip_bot=(0.96, 0.0002, 0.0035), direct=True)

    s0 = se(math.sin(open_ang), 2.5)                  # cut between two columns of the shell: a clean straight edge

    def cull(p):
        hw, zf, zb = table(TT, min(max(p.y, TT[-1][0]), TT[0][0]))
        return p.z - (zf + zb) / 2 > 0.0 and abs(p.x) < s0 * hw

    def folds(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            q = p.copy()
            if p.y < 0.17:
                a = math.atan2(p.x, p.z + 0.0005)
                amp = 0.0011 * smoothstep(0.17, hem + 0.02, max(p.y, hem + 0.002))
                q += V(p.x, 0, p.z + 0.0005).normalized() * amp * math.cos(9 * a + 1.1)
            out.append(q)
        return out
    C.add(name, cg, post=folds, cull=cull, solidify=0.0010, subdiv=0)
    return TT


def pl_blob(cg, c, rx, ry, rz, wfn, reg, pc=0, NU=12, NV=7):
    rings = []
    for j in range(1, NV):
        th = math.pi * j / NV
        rings.append(cg.ring([c + V(rx * math.sin(th) * math.cos(2 * math.pi * i / NU), ry * math.cos(th),
                                    rz * math.sin(th) * math.sin(2 * math.pi * i / NU)) for i in range(NU)], wfn))
    for a, b in zip(rings, rings[1:]):
        cg.bridge(b, a, reg, pc)
    cg.fan(rings[0], c + V(0, ry, 0), wfn, reg, pc)
    cg.fan(list(reversed(rings[-1])), c + V(0, -ry, 0), wfn, reg, pc)


def build_paul(C):
    """Paul (DESIGN.md §1): balding dome with a broad band of hair round the back and sides, full short beard, deep-red
    robe to the shins with long sleeves, wide leather belt, a dark-blue open travel cloak over both shoulders and down
    the back, sandals; hidden props bread / sticks (right hand) and viper (left wrist)."""
    body(C, sleeve_hide=0.074, leg_hide=0.058)
    R = garment_rows(0.045, flare=1.07, chest=1.02)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.082, sleeve_r=(0.0098, 0.0088), cuff=1.08, folds=0.0012,
                       skirt_amount=0.55, shin=0.40)
    belt_band(C, TT, 0.165, 0.182, "belt")
    beard_shell(C, "beard", "hair", length=0.0105, thick_c=0.0044, thick_s=0.0028)
    HR = [(0.13, 0.2745), (0.17, 0.2690), (0.205, 0.2615), (0.225, 0.2690), (0.25, 0.2722), (0.275, 0.2700),
          (0.30, 0.2605), (0.36, 0.2565), (0.50, 0.2550)]
    TP = [(0.13, 0.2785), (0.17, 0.2790), (0.25, 0.2840), (0.36, 0.2875), (0.50, 0.2885)]

    def mir(u):
        uu = u % 1.0
        return uu if uu <= 0.5 else 1 - uu
    pl_hair_band(C, "hair", "hair", 0.14, 0.86, lambda u: table(HR, mir(u))[0], lambda u: table(TP, mir(u))[0],
                 lambda u, y: 0.0040)
    pl_open_coat(C, "cloak", "cloak", R, 0.078, math.radians(31.5), off=0.0034, skirt_amount=0.55, shin=0.0)
    pl_sandals(C, "belt")
    # ---- props (rigid on their bones, hidden by the timeline until used; never printed)
    cg = Cage()
    c = V(-0.1100, 0.1355, 0.0080)
    pl_blob(cg, c, 0.0140, 0.0125, 0.0055, None, "skin", 0, NU=14, NV=7)
    C.add("bread", cg, rigid="bread", subdiv=1)
    cg = Cage()
    d = V(0.80, 0.60, 0.0).normalized(); c = V(-0.1090, 0.1380, 0.0075)
    for (ox, oz) in ((0.0, 0.0), (0.0034, 0.0016), (-0.0030, 0.0020), (0.0010, -0.0026)):
        o = V(ox * 0.6, ox * -0.8, oz)
        path = [c + o + d * (-0.036 + 0.072 * i / 5) for i in range(6)]
        tube_path(cg, path, [0.0019] * len(path), 6, None, "belt", 0)
    tube_path(cg, [c + V(0.0062 * math.cos(2 * math.pi * j / 12) * 0.6, 0.0062 * math.cos(2 * math.pi * j / 12) * -0.8,
                         0.0062 * math.sin(2 * math.pi * j / 12)) for j in range(13)], [0.0012] * 13, 6, None, "belt", 0,
              cap=False)
    C.add("sticks", cg, rigid="sticks", subdiv=0)
    cg = Cage()
    w0 = V(0.0989, 0.1521, 0.0); ax = V(0.0304, -0.0304, 0).normalized()
    e1 = V(0, 0, 1); e2 = ax.cross(e1).normalized()
    path, radii = [], []
    n = 22
    for i in range(n):
        t = i / (n - 1); a = 2 * math.pi * 1.55 * t
        p = w0 + ax * (-0.006 + 0.016 * t) + (e1 * math.cos(a) + e2 * math.sin(a)) * 0.0088
        path.append(p); radii.append(0.0013 + 0.0011 * math.sin(math.pi * min(1.0, t * 1.3)))
    last = path[-1]
    for i in range(1, 5):
        path.append(last + V(0.0, 0.0034 * i, 0.0018 * i)); radii.append(0.0020)
    tube_path(cg, path, radii, 8, None, "hair", 0)
    pl_blob(cg, path[-1] + V(0.0005, 0.0030, 0.0020), 0.0034, 0.0026, 0.0040, None, "hair", 0, NU=10, NV=6)
    C.add("viper", cg, rigid="viper", subdiv=1)


def build_julius(C):
    """Julius (DESIGN.md §1): Roman helmet with a tall transverse red crest, gold muscle cuirass, red tunic with short
    sleeves and a knee-length skirt, a short red cloak pinned on both shoulders hanging down the back, sandals."""
    body(C, sleeve_hide=None, leg_hide=0.106)
    TT = build_garment(C, "tunic", "tunic", list(T_DAVID), sleeve_to=0.030, sleeve_r=(0.0098, 0.0092), folds=0.0012,
                       skirt_amount=0.65)
    # ---- cuirass: the tunic rows pushed out, open arm holes, chest and belly relief, flared lower edge
    AR = [(y, hw + 0.0028, zf + 0.0034, zb - 0.0028) for y, hw, zf, zb in T_DAVID if y >= 0.139]
    hemA = 0.146
    rows = pl_shell_rows(AR, hemA, 0.0, 0.0, 0.0)
    ys = [0.2287, 0.2275, 0.2262] + [0.2262 - (0.2262 - 0.2040) * i / 4 for i in range(1, 5)] + \
         [0.2040 - (0.2040 - hemA) * i / 9 for i in range(1, 10)]
    AA = resample_rows(rows, ys)
    wa = C.w(["hips", "spine", "chest", ("shoulderL", 0.012), ("shoulderR", 0.012)])
    cg = torso_shell(C, AA, 40, (0.2040, 0.2262), math.radians(34), {}, wa, "armour", e=2.5,
                     lip_top=(0.92, -0.0004, 0.0026), lip_bot=(1.03, 0.0003, 0.0040), direct=True)

    def muscles(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            q = p.copy()
            if p.z > 0:
                for sx in (-1, 1):
                    q.z += 0.0016 * math.exp(-((p.x - sx * 0.0135) / 0.010) ** 2 - ((p.y - 0.2050) / 0.010) ** 2)
                q.z += 0.0009 * math.exp(-(p.x / 0.012) ** 2 - ((p.y - 0.1720) / 0.016) ** 2)
                q.z -= 0.0006 * math.exp(-(p.x / 0.0018) ** 2) * smoothstep(0.214, 0.200, p.y)
            out.append(q)
        return out
    C.add("armour", cg, post=muscles, subdiv=0)
    # ---- helmet: a bowl from the brow over the skull, a neck guard flaring at the back, a brow ridge
    L = C.headL
    HRIM = [(0.00, 0.2788), (0.12, 0.2775), (0.20, 0.2738), (0.25, 0.2722), (0.31, 0.2640), (0.40, 0.2560), (0.50, 0.2530)]

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return table(HRIM, uu)[0]

    def thick(u, y):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return 0.0058 + 0.0042 * smoothstep(0.30, 0.48, uu) * smoothstep(0.266, 0.254, y)
    cap_shell(C, "helmet", "helmet", rim, thick, NU=36, NV=8, top_extra=0.0004)
    # ---- transverse crest: a fan of brush from ear to ear over the helmet top (x-y plane, a little behind centre)
    cg = Cage(); wfn = C.w(["head"])
    zc = L["zc"] - 0.0020
    Hc = V(0, 0.2690, zc)
    NA = 26
    rings = []
    for i in range(NA + 1):
        th = math.radians(-64 + 128 * i / NA)
        dirv = V(math.sin(th), math.cos(th), 0)
        r_in = 0.0225 + 0.0045 * math.cos(th) ** 2           # just inside the helmet surface
        r_out = r_in + 0.0070 + 0.0300 * math.cos(th) ** 1.3
        hz = 0.0042 * (0.75 + 0.25 * math.cos(th))
        a0 = Hc + dirv * r_in; a1 = Hc + dirv * r_out
        rings.append(cg.ring([a0 + V(0, 0, -hz), a1 + V(0, 0, -hz * 0.8), a1 + V(0, 0, hz * 0.8), a0 + V(0, 0, hz)], wfn))
    for a, b in zip(rings, rings[1:]):
        cg.bridge(b, a, "crest", 0)
    cg.face(tuple(rings[0]), "crest", 0); cg.face(tuple(reversed(rings[-1])), "crest", 0)

    def brush(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            q = p - Hc
            a = math.atan2(q.x, q.y)
            g = 0.00045 * math.cos(a * 46) * smoothstep(0.024, 0.040, q.length)
            out.append(p + V(0, 0, 1) * g * (1 if p.z > zc else -1))
        return out
    C.add("crest", cg, post=brush, subdiv=1)
    # ---- cloak: from both shoulder pins round behind the neck, down the back to the knees, flaring
    cg = Cage()
    wtop = C.w(["chest", ("neck", 0.006)])
    skc = skirt_fn(C, 0.085, 0.45, 0.0)
    wlow = C.w(["spine", "hips", ("chest", 0.01)])
    NS, NT = 16, 12
    idx = []
    for j in range(NT + 1):
        t = j / NT
        y = lerp(0.2272, 0.0860, t ** 0.92)
        row = []
        for i in range(NS + 1):
            s = -1 + 2 * i / NS
            if t == 0:
                p = V(s * 0.0255, 0.2272 - 0.0018 * s * s, lerp(-0.0125, 0.0010, s * s))
            else:
                alpha = math.radians(lerp(62, 102, smoothstep(0.0, 0.5, t)))
                a = math.pi + s * alpha
                off = 0.0030 + 0.0200 * t ** 1.3
                p = shell_point(TT, max(y, TT[-1][0]), a, off)
                p.y = y
                if t < 0.25:                                   # blend from the pin line onto the back
                    p0 = V(s * 0.0255, 0.2272 - 0.0018 * s * s, lerp(-0.0125, 0.0010, s * s))
                    p = p0.lerp(p, smoothstep(0.0, 0.25, t)); p.y = y
            wt = smoothstep(0.20, 0.55, t)
            wv = mixw((wtop(p), 1 - wt), (skc(wlow(p), p), wt))
            if t > 0.3:
                c1 = 0.35 * smoothstep(0.3, 1.0, t)
                wv = {b: v * (1 - c1) for b, v in wv.items()}; wv["cloak1"] = wv.get("cloak1", 0.0) + c1
            row.append(cg.add(p, (lambda w: (lambda q: w))(wv)))
        idx.append(row)
    for j in range(NT):
        for i in range(NS):
            cg.face((idx[j][i + 1], idx[j][i], idx[j + 1][i], idx[j + 1][i + 1]), "cloak", 0)

    def drapes(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            a = math.atan2(p.x, -p.z)
            g = 0.0012 * math.cos(7 * a + 0.5) * smoothstep(0.20, 0.10, p.y)
            out.append(p + V(p.x, 0, p.z).normalized() * g)
        return out
    C.add("cloak", cg, post=drapes, solidify=0.0011, subdiv=1)
    cg = Cage()
    for sx in (-1, 1):
        pl_blob(cg, V(sx * 0.0250, 0.2262, 0.0040), 0.0036, 0.0036, 0.0020, C.w(["chest"]), "armour", 0, NU=10, NV=6)
    C.add("fibulae", cg, subdiv=0)
    pl_sandals(C, "cloak")


def build_skipper(C):
    """The ship's captain (DESIGN.md §1): the round one, a barrel belly (padded tunic shell), a sky-blue knee tunic with
    two broad yellow stripes across the belly, a floppy orange sailor's cap with a rolled brim, a bushy ginger beard,
    bare feet."""
    body(C, sleeve_hide=None, leg_hide=0.106)
    R = [(y, hw * (0.90 if y < 0.13 else 1.0) + 0.0150 * math.exp(-((y - 0.158) / 0.040) ** 2),
          zf + 0.0170 * math.exp(-((y - 0.156) / 0.036) ** 2), zb - 0.0030 * math.exp(-((y - 0.160) / 0.040) ** 2))
         for y, hw, zf, zb in garment_rows(0.0975, chest=1.05)]          # a round belly, the hem tucked in
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.032, sleeve_r=(0.0102, 0.0096), folds=0.0010,
                       skirt_amount=0.60)
    belt_band(C, TT, 0.151, 0.166, "stripes", name="stripe1", off=0.0004)
    belt_band(C, TT, 0.177, 0.192, "stripes", name="stripe2", off=0.0004)
    beard_shell(C, "beard", "beard", length=0.0165, thick_c=0.0062, thick_s=0.0040)
    HR = [(0.17, 0.2700), (0.205, 0.2630), (0.25, 0.2650), (0.30, 0.2600), (0.50, 0.2560)]
    TP = [(0.17, 0.2760), (0.25, 0.2770), (0.50, 0.2740)]

    def mir(u):
        uu = u % 1.0
        return uu if uu <= 0.5 else 1 - uu
    pl_hair_band(C, "hair", "beard", 0.16, 0.84, lambda u: table(HR, mir(u))[0], lambda u: table(TP, mir(u))[0],
                 lambda u, y: 0.0042)
    L = C.headL

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(0.2790, 0.2685, smoothstep(0.10, 0.40, uu))

    def thick(u, y):
        return 0.0054 + 0.0032 * smoothstep(0.284, 0.298, y)

    def slouch(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            t = smoothstep(0.286, 0.306, p.y)
            q = p.copy()
            q.x -= 0.0080 * t * t; q.y -= 0.0020 * t ** 3; q.z -= 0.0020 * t
            out.append(q)
        return out
    cap_shell(C, "cap", "cap", rim, thick, NU=36, NV=9, post=slouch, top_extra=0.0)
    Hd = C.head
    cg = Cage(); wfn = C.w(["head"])
    Hc = V(0, 0.270, L["zc"] - 0.001)
    N = 40; pts, nr = [], []
    for j in range(N):
        u = j / N
        y = rim(u) + 0.0018
        p = Hd.at(u, y); n = (p - Hc).normalized(); n.y = 0; n = n.normalized()
        pts.append(p + n * 0.0060); nr.append(n)
    rings = []
    for k_ in range(8):
        a = 2 * math.pi * k_ / 8
        rings.append(cg.ring([p + n * (0.0026 * math.cos(a)) + V(0, 0.0026 * math.sin(a), 0) for p, n in zip(pts, nr)], wfn))
    for a, b in zip(rings, rings[1:] + rings[:1]):
        cg.bridge(a, b, "cap", 1)
    C.add("capRoll", cg, subdiv=1)


def build_publius(C):
    """Publius (DESIGN.md §1): tall and lean, dark curly hair (David's) and a short curly beard, an ankle-length cream
    tunic with long sleeves, a golden sash, a leaf-green mantle over the left shoulder (diagonal across the chest to the
    right hip, round the back, a long end hanging down the left front), sandals."""
    body(C, sleeve_hide=0.074, leg_hide=0.044)
    build_hair(C)
    beard_shell(C, "beard", "hair", length=0.0075, thick_c=0.0036, thick_s=0.0024)
    R = garment_rows(0.032, flare=1.07, slim=0.96)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.084, sleeve_r=(0.0094, 0.0086), cuff=1.10, folds=0.0011,
                       fold_from=0.155, skirt_amount=0.50, shin=0.45)
    belt_band(C, TT, 0.168, 0.180, "sash", name="sash", knot=-0.020)
    # ---- mantle: a broad band from the left shoulder across the front to the right hip and back round
    cg = Cage(); wst = C.w(["chest", "spine", "hips"])
    fr = [(0.0215, 0.2275), (0.0130, 0.2180), (0.0020, 0.2050), (-0.0100, 0.1900), (-0.0210, 0.1740), (-0.0285, 0.1600)]
    path = []
    for x, y in fr:
        a = math.asin(max(-1, min(1, x / (table(TT, y)[0] + 0.003))))
        path.append(shell_point(TT, y, a, 0.0036))
    for x, y in reversed(fr):
        a = math.pi - math.asin(max(-1, min(1, x / (table(TT, y)[0] + 0.003))))
        path.append(shell_point(TT, y, a, 0.0036))
    path.append(V(0.0235, 0.2318, -0.0012))
    nrms = []
    for p in path:
        n = p - V(0, min(p.y, 0.212), 0); n.y *= 1.0 if p.y > 0.222 else 0.2; nrms.append(n.normalized())
    tang = [(path[(i + 1) % len(path)] - path[i - 1]).normalized() for i in range(len(path))]
    wdir = [t.cross(n).normalized() for t, n in zip(tang, nrms)]
    band_loop(cg, path, nrms, wdir, 0.0140, 0.0012, wst, "mantle", 0)
    C.add("mantle", cg, subdiv=1)
    # the long end down the left front, from the shoulder to below the knee
    cg = Cage()
    sk = skirt_fn(C, 0.085, 0.55, 0.0)
    pp, nn, hw = [], [], []
    for i in range(9):
        t = i / 8
        y = lerp(0.2230, 0.0880, t); x = lerp(0.0255, 0.0320, t)
        a = math.asin(max(-1, min(1, x / (table(TT, y)[0] + 0.004))))
        p = shell_point(TT, y, a, 0.0040 + 0.0020 * t); pp.append(p); nn.append((p - V(0, y, 0)).normalized())
        hw.append(lerp(0.0115, 0.0150, t))
    strip(cg, pp, nn, hw, 0.0011, lambda p: sk(wst(p), p), "mantle", 0)
    C.add("mantleEnd", cg, subdiv=1, piece_as="mantle")
    pl_sandals(C, "hair")


def build_elder(C):
    """Publius's father (not printed: extras_paint.png): a thin old man, white hair and beard, a long night shirt."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    smooth_hair(C)
    beard_shell(C, "beard", "hair", length=0.0150, thick_c=0.0040, thick_s=0.0026)
    R = garment_rows(0.018, flare=1.06, slim=0.92, chest=0.96)
    build_garment(C, "shirt", "shirt", R, sleeve_to=0.084, sleeve_r=(0.0092, 0.0084), cuff=1.08, folds=0.0012,
                  fold_from=0.150, skirt_amount=0.45, shin=0.55)


def PL_BUILDERS():
    return {"julius": build_julius, "paul": build_paul, "skipper": build_skipper, "publius": build_publius,
            "elder": build_elder}


def PL_BEFORE_DISPATCH():
    """the hidden hand props are never on the colouring sheet: hide them for the sheet's ID render only"""
    global render
    _render = render

    def render(path):
        if os.path.basename(path) == "id_2x.png":
            hid = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split("_", 1)[-1] in PROP_PARTS]
            for o in hid:
                o.hide_render = True
            _render(path)
            for o in hid:
                o.hide_render = False
        else:
            _render(path)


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
        os.environ["PL_EXTRAS"] = "1"
        try:
            run_blender("build"); mode_extras_compose()
            run_blender("build"); mode_extras_compose()
        finally:
            os.environ.pop("PL_EXTRAS", None)
    if m in ("gabriel", "all"):
        mode_gabriel()
    if m in ("previews", "all"):
        mode_previews()
    if m in ("verify",):
        run_blender("verify")


if not IN_BLENDER and __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
