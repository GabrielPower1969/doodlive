"""Three Friends in the Fire (story pack `furnace`): characters shadrach, meshach, abednego, king (printed) + gabriel
(pack #0's archangel, rescaled and painted exactly as `nativity` does it; not printed). Contract: docs/furnace/CONTRACT.md
§2-§4; look: docs/furnace/DESIGN.md.

The David way (owner 2026-11-30, docs/LESSONS.md L51 / L54 / L55 / L59-L61): every person is David & Goliath's David
body (`pipeline/dg_build.py`), built at David's size with new clothes on that body, then scaled uniformly by k BEFORE
UVs. Method (pipeline/jb_characters.py's): this script runs `pipeline/nt_characters.py` (The First Christmas, with its
2026-12-02 detail pass: phone-size faces, cloth folds, rolled hems, cuff bands, headcloths that hang onto the
shoulders, hair in locks) in its own namespace with literal patches applied in memory (asserted, so a change upstream
fails loudly): the pack constants, the sheet title and the dispatch. Reused as is: the k-scaling, the clothing helpers
(garment_rows / build_garment / belt_band / cap_shell / head_band / headcloth / beard_shell / strand_hair / sandals /
body / tube_path), the one-sided UV pass and the FLAT + FALLBACK flat-part pass with the hem / cuff texels (which read
the previous build's ID render: run `build` twice, and once more after the sheet exists). New here: the four builders,
the face drawings (nt's phone-size style with this pack's expressions: proud, angry, brave). 2026-12-02 remodel after
the three-views (docs/furnace/design/turnaround/: NOTES.md, king.png, friends.png; compare.jpg): the king's tall
conical cap with gold bands and ribbons, diagonal fringed shawl, short fringed sleeves, cuffs, belt, curled beard and
a gold staff on bone `staff` (nt's shepherd staff, by patch); fringed hems, sash ends, headband tails, a twisted cord.

The angel: `python3 pipeline/fu_characters.py gabriel` = nt's mode_gabriel with this pack's paths: anim/gabriel.glb
(pack #0 scaled 0.645), model/gabriel_paint.png (pack #0's demo colouring through the line eraser), his faces.

Run from the repo root:
  python3 pipeline/fu_characters.py design faces build build gabriel previews
  python3 pipeline/fu_characters.py build        # after the sheet exists (one_sided_uvs reads sheet/lineart.png)
Work files: $FU_WORK/chars (default /tmp/furnace_work/chars). One Blender at a time (FU_BLENDER_LOCK mutex dir).
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT_PATH = os.path.join(HERE, "nt_characters.py")

CONSTANTS = r'''SID = "furnace"
DG_PATH = os.path.join(HERE, "dg_build.py")
NT_ASSETS = os.path.join(ROOT, "assets", SID)
NT_MODEL = os.path.join(NT_ASSETS, "model")
NT_SHEET = os.path.join(NT_ASSETS, "sheet")
NT_WORK = os.path.join(os.environ.get("FU_WORK", "/tmp/furnace_work"), "chars")
NT_DESIGN_JSON = os.path.join(NT_ASSETS, "design.json")
FACE_DIR = os.path.join(ROOT, "docs", SID, "design", "faces")
DG_DESIGN = os.path.join(ROOT, "assets/david-goliath/design.json")
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")

NT_CHARS = ("shadrach", "meshach", "abednego", "king")
K = {"shadrach": 1.00, "meshach": 1.02, "abednego": 0.98, "king": 1.08}
SLOT = {"shadrach": (-0.34, 0.015), "meshach": (0.0, 0.015), "abednego": (0.34, 0.015), "king": (0.29, 0.385)}
PALETTE = {   # 2026-12-02 remodel after the three-views (docs/furnace/design/turnaround/NOTES.md)
    "shadrach": {"skin": "#D9A07A", "hair": "#2A201C", "tunic": "#4A9BE0", "band": "#E04A3C", "sash": "#F1E3C4"},
    "meshach": {"skin": "#C98F66", "tunic": "#4E9A4E", "headcloth": "#F1E6CC", "band": "#7A5236"},
    "abednego": {"skin": "#E2AA84", "hair": "#5A3A24", "tunic": "#8A5FC8", "cap": "#F2C14C", "sash": "#D8403A"},
    "king": {"skin": "#D9A07A", "hair": "#2A1E1A", "robe": "#B8323A", "shawl": "#2F4FB0", "gold": "#E8B84A",
             "cap": "#F1E6C8"},
}
REGION_NAMES = {"skin": ("皮肤", "skin"), "hair": ("头发和胡子", "hair and beard"), "tunic": ("长衣", "tunic"),
                "band": ("头带和腰带", "band and belt"), "sash": ("腰带", "sash"), "robe": ("长袍", "robe"),
                "headcloth": ("头巾", "headcloth"), "cap": ("帽子", "cap"), "shawl": ("披巾", "shawl"),
                "gold": ("金边和金杖", "gold trim and staff")}
EXPRESSIONS = {
    "shadrach": ["smile", "talk", "brave", "wow", "joy"],
    "meshach": ["smile", "talk", "brave", "wow", "joy"],
    "abednego": ["smile", "talk", "brave", "wow", "joy"],
    "king": ["proud", "talk", "angry", "wow", "kind", "joy"],
}
DEFAULT_EXPR = {"shadrach": "smile", "meshach": "smile", "abednego": "smile", "king": "proud"}
_FRIEND_FACES = {"idle": "smile", "walk": "smile", "talk": "talk", "stand_firm": "brave", "point_up": "talk",
                 "shake_head": "talk", "amazed": "wow", "praise": "joy", "cheer": "joy", "wave": "smile", "sniff": "joy"}
CLIP_EXPRESSION = {
    "shadrach": dict(_FRIEND_FACES), "meshach": dict(_FRIEND_FACES), "abednego": dict(_FRIEND_FACES),
    "king": {"idle": "proud", "walk": "proud", "talk": "talk", "proud": "proud", "point": "talk", "angry": "angry",
             "shocked": "wow", "call": "talk", "praise": "joy", "cheer": "joy", "wave": "kind"},
}
TRIS_MAX = 40000
'''

TITLE = r'''    sheet["title"].update({"hanzi": "火窑中的三个朋友", "pinyin": "huǒ yáo zhōng de sān gè péng you",
                           "english": "Three Friends in the Fire",
                           "box": FU_TITLE["box"], "gap": FU_TITLE["gap"], "cy": FU_TITLE["cy"],
                           "note": FU_TITLE["note"]})
    sheet["footer"]["lines"] = ["四个黑方块要完整拍进画面 · 不要涂到黑方块上", "但以理书 3 · Daniel 3"]
'''
FU_TITLE = {"box": 70, "gap": 40, "cy": 106,
            "note": "box/gap/cy picked 2026-12-02 with tools/story/sheet_furnace.py title-search (worst title-band NCC "
                    "against every other sheet; quality bar < 0.6)"}


def _between(src, start, end, new):
    a = src.find(start); b = src.find(end)
    assert a >= 0 and b > a and src.count(start) == 1 and src.count(end) == 1, \
        f"nt_characters.py changed: block {start[:40]!r} .. {end[:40]!r}"
    return src[:a] + new + src[b + len(end):]


PATCHES = [   # (old, new, expected count) applied to the nt_characters.py source before it runs here
    ('the baby lies along x (head to -x), face to +Z"', 'face to +Z"', 1),
    ('    fist_R = ch == "shepherd"; fist_L = ch == "magus"',
     '    fist_R = ch in ("shepherd", "king"); fist_L = ch == "magus"', 1),
    ('    if ch == "shepherd":       # the staff runs through the right fist, vertical, foot on the ground',
     '    if ch in ("shepherd", "king"):       # the staff runs through the right fist, vertical, foot on the ground', 1),
    ('"pipeline/nt_characters.py', '"pipeline/fu_characters.py (via nt_characters.py)', None),
    ('written by pipeline/nt_stable.py', 'written by pipeline/fu_dura.py', 1),
    ('The baby is drawn lying (head to -x). gabriel is not "\n                       "printed (fixed paint).',
     'gabriel (the angel in the fire) is not printed "\n                       "(fixed paint).', 1),
    ('David-body characters (pipeline/nt_characters.py via dg_build.py)',
     'David-body characters (pipeline/fu_characters.py via nt_characters.py and dg_build.py)', 1),
    ('if not IN_BLENDER:\n    if __name__ == "__main__":\n        m = sys.argv[1]',
     'if not IN_BLENDER:\n    if False:\n        m = sys.argv[1]', 1),
    ('    ONLY = os.environ.get("NT_ONLY")\n    if ONLY:\n        CHARS = tuple(c for c in NT_CHARS if c in ONLY.split(","))\n'
     '    {"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()',
     '', 1),
]


def patched_source():
    src = open(NT_PATH, encoding="utf-8").read()
    src = _between(src, 'SID = "nativity"\n', 'TRIS_MAX = 40000\n', CONSTANTS)
    src = _between(src, '    sheet["title"].update({"hanzi": "耶稣降生"',
                   '    sheet["footer"]["lines"] = ["四个黑方块要完整拍进画面 · 不要涂到黑方块上", "路加福音 2 · 马太福音 2 · Luke 2 · Matthew 2"]\n',
                   TITLE)
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"nt_characters.py changed: {old[:70]!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


__file__ = os.path.abspath(__file__)          # nt's run_blender re-runs THIS file inside Blender
exec(compile(patched_source(), NT_PATH, "exec"), globals())


# =============================================================================================== face decals (PIL)
# nt's 2026-12-02 phone-size style (LESSONS L59: every stroke >= 14 px, every shape >= 24 px at 512 px), this pack's
# people and expressions. All four are men: no lashes, no lip colour.
FU_BROW = {"shadrach": (34, 26, 22, 255), "meshach": (52, 36, 26, 255), "abednego": (66, 42, 28, 255),
           "king": (34, 24, 20, 255)}
FU_IRIS = {"shadrach": (74, 46, 26), "meshach": (70, 44, 26), "abednego": (82, 52, 30), "king": (62, 40, 24)}   # dark brown (three-views)
# expression -> eye mode, brow lift (px, - = up), brow tilt (+ = inner ends down: cross / determined), mouth
FU_EXPR = {"smile": ("open", 0, 0, "smile"), "talk": ("open", -4, 0, "talk"), "brave": ("open", 4, 8, "firm"),
           "wow": ("wide", -22, 0, "o"), "joy": ("happy", -10, 0, "joy"), "proud": ("down", -12, -2, "smirk"),
           "angry": ("open", 10, 18, "frown"), "kind": ("open", -4, -4, "smile")}


def draw_face(ch, ex, path):
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    S = 4; W = 512 * S
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ink = (44, 30, 22, 255)
    brow_col = FU_BROW[ch]; iris = FU_IRIS[ch]
    mode, lift, tilt, mouth = FU_EXPR[ex]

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
    if ex in ("joy", "angry"):                       # cheeks: warm for joy, red for the (comic) angry king
        blush = layer(); bd = ImageDraw.Draw(blush)
        col = (236, 112, 104, 120) if ex == "joy" else (226, 70, 60, 150)
        for ex_ in (EYE_L, EYE_R):
            bd.ellipse((*P(ex_ - 54, EYE_Y + 76), *P(ex_ + 54, EYE_Y + 122)), fill=col)
        im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(9 * S)))
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        rx, ry = 66, (52 if mode != "wide" else 60)
        cy = EYE_Y
        if mode in ("open", "wide", "down"):
            eye = layer(); ed = ImageDraw.Draw(eye)
            pts = []
            for i in range(72):
                a = 2 * math.pi * i / 72
                c, s = math.cos(a), math.sin(a)
                yy = ry * (s if s < 0 else 0.86 * s)
                pts.append(P(ex_ + rx * math.copysign(abs(c) ** 0.85, c), cy + yy))
            ed.polygon(pts, fill=(255, 255, 255, 255))
            mask = eye.split()[3]
            ir = 46 if mode != "wide" else 40           # large dark iris (three-views; L59 rule kept)
            dy = {"down": 14}.get(mode, 4); ix = ex_ - sx * 3
            irl = layer(); idr = ImageDraw.Draw(irl)
            dark = tuple(int(v * 0.55) for v in iris)
            idr.ellipse((*P(ix - ir, cy + dy - ir), *P(ix + ir, cy + dy + ir)), fill=(*dark, 255))
            idr.ellipse((*P(ix - ir * 0.84, cy + dy - ir * 0.84), *P(ix + ir * 0.84, cy + dy + ir * 0.84)), fill=(*iris, 255))
            lite = tuple(min(255, int(v * 1.35 + 30)) for v in iris)
            idr.chord((*P(ix - ir * 0.7, cy + dy - ir * 0.2), *P(ix + ir * 0.7, cy + dy + ir * 0.8)), 0, 180, fill=(*lite, 255))
            pr = ir * 0.48
            idr.ellipse((*P(ix - pr, cy + dy - pr), *P(ix + pr, cy + dy + pr)), fill=(20, 14, 12, 255))
            h1 = ir * 0.34; hx, hy = ix + 0.36 * ir, cy + dy - 0.40 * ir
            idr.ellipse((*P(hx - h1, hy - h1), *P(hx + h1, hy + h1)), fill=(255, 255, 255, 255))
            h2 = ir * 0.15; hx, hy = ix - 0.40 * ir, cy + dy + 0.38 * ir
            idr.ellipse((*P(hx - h2, hy - h2), *P(hx + h2, hy + h2)), fill=(255, 255, 255, 235))
            eye.alpha_composite(Image.composite(irl, layer(), ImageChops.multiply(mask, irl.split()[3])))
            if mode == "down":                                    # heavy lids (the proud king looks down his nose)
                lid = layer(); ld = ImageDraw.Draw(lid)
                ld.rectangle((*P(ex_ - rx - 4, cy - ry - 4), *P(ex_ + rx + 4, cy - ry * 0.05)), fill=(0, 0, 0, 255))
                eye = Image.composite(layer(), eye, lid.split()[3])
            im.alpha_composite(eye)
            d = ImageDraw.Draw(im)
            lid_y = cy - ry * 0.05 if mode == "down" else cy
            top = [(ex_ + rx * math.cos(math.radians(a)), lid_y + (ry if mode != "down" else ry * 0.1) * math.sin(math.radians(a)) - 2)
                   for a in range(190, 351, 8)]
            if mode == "down":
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
    bw = (26, 32) if ch == "king" else (22, 28)     # bold brows (three-views)
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        pts = [(ex_ - sx * 58, BROW_Y + lift + 16 + tilt), (ex_ - sx * 18, BROW_Y + lift - 2 + tilt * 0.4),
               (ex_ + sx * 30, BROW_Y + lift - 4), (ex_ + sx * 62, BROW_Y + lift + 10 - tilt * 0.5)]
        taper(d, pts, bw[1], bw[0], brow_col)
    sh = layer(); sd = ImageDraw.Draw(sh)
    sd.ellipse((*P(232, 300), *P(280, 336)), fill=(150, 80, 60, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * S)))
    d = ImageDraw.Draw(im)
    line(d, arc_pts(256, 316, 18, 10, 20, 160, 12), 7, (150, 92, 70, 190))
    mx, my = 256, MOUTH_Y
    mouth_dark, tongue = (112, 34, 30, 255), (222, 108, 100, 255)
    if mouth == "talk":
        d.ellipse((*P(mx - 50, my - 24), *P(mx + 50, my + 34)), fill=mouth_dark, outline=ink, width=9 * S)
        d.ellipse((*P(mx - 30, my + 8), *P(mx + 30, my + 28)), fill=tongue)
        d.rectangle((*P(mx - 30, my - 18), *P(mx + 30, my - 8)), fill=(250, 246, 240, 255))
    elif mouth == "o":
        r = 34
        d.ellipse((*P(mx - r * 0.82, my - r), *P(mx + r * 0.82, my + r)), fill=mouth_dark, outline=ink, width=9 * S)
        d.ellipse((*P(mx - r * 0.45, my + r * 0.2), *P(mx + r * 0.45, my + r * 0.75)), fill=tongue)
    elif mouth == "joy":
        wd, hh = 74, 54
        d.chord((*P(mx - wd, my - hh), *P(mx + wd, my + hh)), 0, 180, fill=mouth_dark, outline=ink, width=9 * S)
        d.chord((*P(mx - wd * 0.55, my + hh * 0.25), *P(mx + wd * 0.55, my + hh * 0.95)), 0, 180, fill=tongue)
        d.rectangle((*P(mx - wd * 0.86, my - 4), *P(mx + wd * 0.86, my + 9)), fill=(250, 246, 240, 255))
        line(d, [(mx - wd, my), (mx + wd, my)], 9, ink)
    elif mouth == "frown":                                      # the angry king: a thick downturned pout
        pts = arc_pts(mx, my + 34, 56, 30, 205, 335)
        taper(d, pts[:len(pts) // 2 + 1], 14, 22); taper(d, pts[len(pts) // 2:], 22, 14)
    elif mouth == "smirk":                                      # proud: one corner up
        taper(d, [(mx - 52, my + 2), (mx - 10, my + 8), (mx + 26, my + 2), (mx + 56, my - 16)], 15, 21)
    elif mouth == "firm":                                       # brave: a small closed, steady smile
        pts = arc_pts(mx, my - 22, 48, 24, 30, 150)
        taper(d, pts[:len(pts) // 2 + 1], 14, 20); taper(d, pts[len(pts) // 2:], 20, 14)
    else:   # smile / kind
        wdt = 74 if ex == "smile" else 64
        pts = arc_pts(mx, my - 30, wdt, 36, 22, 158)
        taper(d, pts[:len(pts) // 2 + 1], 14, 22); taper(d, pts[len(pts) // 2:], 22, 14)
    im = im.resize((512, 512), Image.LANCZOS)
    im.save(path)


def mode_previews():
    """docs/furnace/design/preview_<ch>.png: front / 35 / 90 / 180 work previews side by side + the head close-up."""
    from PIL import Image
    out = os.path.join(ROOT, "docs", SID, "design"); os.makedirs(out, exist_ok=True)
    for ch in NT_CHARS:
        names = [f"prev_{ch}_{a}.png" for a in (0, 35, 90, 180)] + [f"prev_{ch}_head.png"]
        ims = [Image.open(os.path.join(NT_WORK, n)).convert("RGB").resize((360, 360)) for n in names
               if os.path.exists(os.path.join(NT_WORK, n))]
        if not ims:
            continue
        sheet = Image.new("RGB", (360 * len(ims), 360), (250, 245, 230))
        for i, im in enumerate(ims):
            sheet.paste(im, (360 * i, 0))
        sheet.save(os.path.join(out, f"preview_{ch}.png"))
    print("previews:", out)


def blender_locked(mode):
    lock = os.environ.get("FU_BLENDER_LOCK", "/tmp/furnace_work/blender.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    while True:
        try:
            os.mkdir(lock); break
        except FileExistsError:
            time.sleep(10)
    try:
        run_blender(mode)
    finally:
        os.rmdir(lock)


if not IN_BLENDER:
    if __name__ == "__main__":
        modes = sys.argv[1:] or ["all"]
        os.makedirs(NT_WORK, exist_ok=True)
        for m in modes:
            if m in ("design", "all"):
                mode_design()
            if m in ("faces", "all"):
                mode_faces()
            if m in ("build", "all"):
                blender_locked("build"); mode_compose()
            if m == "compose":
                mode_compose()
            if m in ("gabriel", "all"):
                mode_gabriel()
            if m in ("previews", "all"):
                mode_previews()
            if m == "verify":
                blender_locked("verify")
    raise SystemExit(0)


# =============================================================================================== Blender: builders
EXTRA_BONES = {ch: FINGER_BONES for ch in NT_CHARS}
EXTRA_BONES["king"] = FINGER_BONES + ["staff"]


def reregion(C, names, reg):
    for pt in C.parts:
        if pt["name"] in names:
            pt["cage"].reg = [reg] * len(pt["cage"].reg)


def sandals_as(C, reg):
    sandals(C)
    reregion(C, ("sandalL", "sandalR", "sandalStrapsL", "sandalStrapsR"), reg)


def beard_clear(C, rows, gap=0.0036, x_fall=0.030):
    """(jb_characters.py) The beard just added hangs over the chest: keep its inner surface in front of the garment."""
    pt = C.parts[-2] if C.parts[-1]["name"].endswith("Moustache") else C.parts[-1]
    chin = C.headL["chin"]
    f0 = pt.get("post")

    def post(pts, nrm):
        pts = f0(pts, nrm) if f0 else pts
        out = []
        for p in pts:
            q = p.copy()
            if p.y < chin + 0.004 and rows[-1][0] <= p.y <= rows[0][0]:
                hw, zf, zb = table(rows, p.y)
                zfront = zf * max(0.0, 1.0 - (p.x / max(hw, 1e-6)) ** 2) ** 0.4
                need = zfront + gap - q.z
                if need > 0:
                    q.z += need * smoothstep(chin + 0.004, chin - 0.002, p.y) * max(0.0, 1.0 - abs(p.x) / x_fall)
            out.append(q)
        return out
    pt["post"] = post


FU_TAILS = {}          # ch -> [(x0, x1, y0, y1)] David space: garment faces round a hanging sash end take a clean texel


def sash_end(C, rows, y_top, x0, length, half_w=0.0050, name="sashEnd", reg="sash", fringe=0.0):
    """(jb_characters.py) ONE broad hanging sash end on the garment's front, + optional fringe teeth at its foot
    (three thin strips; narrow: the flat-part pass gives them one texel)"""
    cg = Cage(); wb = C.w(["hips", "spine"])
    pp, nn = [], []
    for i in range(6):
        y = y_top - length * i / 5; x = x0 + 0.0010 * i
        a = math.asin(max(-1.0, min(1.0, x / (table(rows, max(y, rows[-1][0]))[0] + 0.004))))
        p = shell_point(rows, max(y, rows[-1][0]), a, 0.0024 + 0.0003 * i)
        p = V(p.x, y, p.z)
        if getattr(C, "fold", None):
            p = p + C.fold(p) * 0.5
        pp.append(p); nn.append((p - V(0, y, 0)).normalized())
    strip(cg, pp, nn, [half_w * (1.0 + 0.06 * i) for i in range(6)], 0.0009, wb, reg, 1)
    FU_TAILS.setdefault(C.ch, []).append((x0 - half_w - 0.0045, x0 + 0.0060 + half_w * 1.3 + 0.0045,
                                          y_top - length - 0.010, y_top + 0.002))
    if fringe and False:   # fringe teeth: their outlines merge into an ink knot on the print (L54); left out
        end = pp[-1]; n_ = nn[-1]
        for k in range(4):
            dx = (k - 1.5) / 1.5 * half_w * 0.85
            path = [end + V(dx, 0.0004, 0), end + V(dx * 1.05, -fringe * 0.5, 0.0002), end + V(dx * 1.1, -fringe, 0.0004)]
            strip(cg, path, [n_] * 3, [0.0008, 0.0007, 0.0005], 0.0006, wb, reg, 1)
    C.add(name, cg)


def fringe_ring(C, rows, y_top, depth, reg, name, off=0.0012, N=112, amount=0.45, shin=0.55):
    """A fringed hem: a band from y_top down by `depth` whose foot is a row of teeth (alternate long / short), on the
    garment's surface + off, following its folds and skirt weights"""
    cg = Cage(); wb = C.w(["hips", "spine"])
    hem = rows[-1][0]
    sk = skirt_fn(C, hem, amount, shin)
    fold = getattr(C, "fold", None)

    def P(y, a, o):
        p = shell_point(rows, max(y, hem), a, o)
        p = V(p.x, y, p.z)
        return p + (fold(p) if fold else V())
    angs = [2 * math.pi * j / N for j in range(N)]
    r0 = cg.ring([P(y_top, a, off) for a in angs], lambda p: sk(wb(p), p))
    r1 = cg.ring([P(y_top - depth * (1.0 if j % 2 == 0 else 0.40), a, off + 0.0007) for j, a in enumerate(angs)],
                 lambda p: sk(wb(p), p))
    cg.bridge(r0, r1, reg, 0)
    C.add(name, cg, subdiv=0, solidify=0.0006)


def arm_ring(C, s, bone, at, r, depth, reg, cg, fringe=False, half_w=0.0040, th=0.0012):
    """a band round the arm (cuff) or a fringe hanging from a short sleeve's end, `at` along the bone"""
    S, E = C.B[bone + s][0], C.B[("forearm" if bone == "upperArm" else "hand") + s][0]
    d = (E - S).normalized(); a_ = perp(V(0, 0, 1), d); b_ = d.cross(a_)
    c = S + d * at
    wfn = C.w([bone + s])
    N = 28
    rad = [a_ * math.cos(2 * math.pi * j / N) + b_ * math.sin(2 * math.pi * j / N) for j in range(N)]
    if fringe:
        r0 = cg.ring([c + q * r for q in rad], wfn)
        r1 = cg.ring([c + d * (depth * (1.0 if j % 2 == 0 else 0.4)) + q * (r * 1.06) for j, q in enumerate(rad)], wfn)
        cg.bridge(r0, r1, reg, 0)
    else:
        band_loop(cg, [c + q * r for q in rad], rad, [d] * N, half_w, th, wfn, reg, 0)


def head_tails(C, reg, name, y_band, n_off, length=0.026, half_w=0.0020, spread=0.0034):
    """two short tails hanging from the back of a headband (tied at the back of the head)"""
    Hd = C.head; L = C.headL
    cg = Cage(); wh = C.w(["head"]); wn = C.w(["head", ("neck", 0.010)])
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


def build_shadrach(C):
    """Shadrach (three-view 2026-12-02, turnaround/friends.png row 1): curly black hair; a red headband tied at the back
    with two short tails; a sky-blue ankle-length tunic with short sleeves and a cream fringed hem; a cream sash with one
    fringed end hanging at his left front; sandals (dark, flat)."""
    body(C, sleeve_hide=None, leg_hide=0.030)
    build_hair(C)
    R = garment_rows(0.022, flare=1.06, chest=1.0)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.032, sleeve_r=(0.0102, 0.0098), cuff=1.08, folds=0.0030,
                       belt_lo=0.171, skirt_amount=0.45, shin=0.55, seed=23)
    belt_band(C, TT, 0.167, 0.186, "sash", name="sash", off=0.0008)
    sash_end(C, TT, 0.170, 0.013, 0.058, half_w=0.0060, name="sashEnd", reg="sash")
    fringe_ring(C, TT, TT[-1][0] + 0.0030, 0.0075, "sash", "hemFringe")
    head_band(C, "band", "band", 0.2866, 0.2745, off=0.0068, half_w=0.0068, th=0.0018)
    head_tails(C, "band", "bandTails", 0.2745, 0.0078)
    sandals_as(C, "hair")


def build_meshach(C):
    """Meshach (turnaround/friends.png row 2): a green ankle-length tunic with long wide sleeves; a brown leather belt;
    a cream headcloth to the shoulders held by a twisted brown cord; sandals (cord colour)."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    drop_ears(C)
    R = garment_rows(0.018, flare=1.08, chest=1.0)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.080, sleeve_r=(0.0102, 0.0128), cuff=1.30, folds=0.0036,
                       belt_lo=0.170, skirt_amount=0.45, shin=0.55, seed=29)
    belt_band(C, TT, 0.168, 0.182, "band", name="belt", off=0.0008)
    front = 0.2850

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(front, 0.2560, smoothstep(0.12, 0.30, uu))
    cap_shell(C, "headcloth", "headcloth", rim, lambda u, y: 0.0048, NU=36, NV=7)
    drape(C, "headclothTail", "headcloth", 0.14, 0.86, TT, 0.2640,
          lambda u: lerp(0.2230, 0.1990, smoothstep(0.20, 0.50, u if u <= 0.5 else 1 - u)), off_head=0.0046,
          off_body=0.0026, NU=36, NV=12, folds=0.0012, edge_roll=0.0005, seed=13, wrap=0.85, off_face=0.0024,
          sag=lambda u: table([(0.14, 0.0040), (0.25, 0.0010), (0.50, 0.0035)], u if u <= 0.5 else 1 - u)[0])
    C.parts[-1]["piece_as"] = "headcloth"
    head_band(C, "band", "band", front + 0.0046, 0.2700, off=0.0054, half_w=0.0026, th=0.0022)

    def twist(pts, nrm):                          # a twisted cord: bumps running round the band
        out = []
        for p, n in zip(pts, nrm):
            a = math.atan2(p.x, p.z)
            out.append(p + n * 0.0005 * math.cos(46 * a + 900 * p.y))
        return out
    C.parts[-1]["post"] = twist
    sandals_as(C, "band")


def build_abednego(C):
    """Abednego (turnaround/friends.png row 3): brown hair; a soft round yellow cap; a purple ankle-length tunic with
    short sleeves; a red sash with two long fringed tails at his left front; sandals (dark, flat)."""
    body(C, sleeve_hide=None, leg_hide=0.030)

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(0.2830, 0.2700, smoothstep(0.10, 0.42, uu))
    strand_hair(C, cull_back=False, cover=rim)
    R = garment_rows(0.022, flare=1.06, chest=1.02)
    TT = build_garment(C, "tunic", "tunic", R, sleeve_to=0.032, sleeve_r=(0.0102, 0.0098), cuff=1.08, folds=0.0032,
                       belt_lo=0.170, skirt_amount=0.45, shin=0.55, seed=31)
    belt_band(C, TT, 0.166, 0.187, "sash", name="sash", off=0.0008)
    sash_end(C, TT, 0.170, 0.005, 0.078, half_w=0.0050, name="sashEnd", reg="sash")
    sash_end(C, TT, 0.170, 0.025, 0.068, half_w=0.0046, name="sashEnd2", reg="sash")

    def thick(u, y):                              # a soft round cap: puffy crown, a small rolled brim
        r = rim(u)
        return 0.0050 + 0.0044 * smoothstep(0.278, 0.294, y) - 0.0022 * smoothstep(0.297, 0.303, y) \
            + 0.0016 * math.exp(-((y - r - 0.0022) / 0.0020) ** 2)
    cap_shell(C, "cap", "cap", rim, thick, NU=40, NV=10, top_extra=0.0)
    sandals_as(C, "hair")


def tall_cap(C, y_b=0.2895, y_top=0.3420, taper=0.80):
    """The king's tall conical cap (Nabonidus stele, BM 90837): fitted over the curls from the rim to y_b, then a
    straight truncated cone to y_top (radius x taper) with a flat top; cream. Returns surf(u, y) for the bands."""
    Hd = C.head; L = C.headL
    cg = Cage(); wfn = C.w(["head"])
    Hc = V(0, 0.270, L["zc"] - 0.001)
    NU = 44; us = [k_ / NU for k_ in range(NU)]

    def rim(u):                                     # level all round: the curls show below it at the back (three-view)
        return 0.2830
    thick = 0.0092                                  # over David's curls (0.006 + curl bumps): none show through
    base = {}
    rows = []
    for j in range(4):
        row = []
        for u in us:
            ry = rim(u); y = lerp(ry, y_b, j / 3)
            if j == 0:
                p = Hd.at(u, ry) - Hd.normal(u, ry) * 0.0006
            else:
                p = Hd.at(u, min(y, L["top"] - 0.0006)); p = p + (p - Hc).normalized() * thick
            row.append(p)
        rows.append(row)
    ax_b = V(0, y_b, L["zc"] - 0.001)
    top_row = rows[-1]
    for i, u in enumerate(us):                     # the cone starts from a level ring at y_b
        q = top_row[i]; base[u] = V(q.x, y_b, q.z)
    rows[-1] = [base[u] for u in us]

    def surf(u, y, extra=0.0):
        t = (y - y_b) / (y_top - y_b)
        b = base[min(us, key=lambda x: abs(x - u))]
        off = (b - ax_b) * lerp(1.0, taper, t)
        return V(0, y, ax_b.z) + off + off.normalized() * extra
    for j in range(1, 13):
        y = lerp(y_b, y_top, j / 12)
        rows.append([surf(u, y) for u in us])
    rr = [cg.ring(r, wfn) for r in rows]
    for a, b in zip(rr, rr[1:]):
        cg.bridge(a, b, "cap", 0)
    cg.fan(rr[-1], V(0, y_top + 0.0006, ax_b.z), wfn, "cap", 0)
    C.add("cap", cg, subdiv=0)
    return surf, us, y_b, y_top


def build_king(C):
    """King Nebuchadnezzar (three-view 2026-12-02, turnaround/king.png; NOTES.md): a tall cream conical cap with gold
    bands and two cream ribbons down the back; black curls; a long black beard in curled rows; a red ankle-length robe
    with SHORT sleeves edged with gold fringe and a gold fringed hem; a royal-blue shawl wrapped diagonally from his left
    shoulder round the body, gold-edged with a gold fringe; a wide gold belt; gold arm cuffs; a gold ringed staff in his
    right fist (bone `staff`, as the shepherd's); sandals (dark, flat)."""
    body(C, fists=("R",), sleeve_hide=None, leg_hide=0.030)
    build_hair(C)
    R = garment_rows(0.016, flare=1.10, chest=1.05, belly=0.8)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.032, sleeve_r=(0.0106, 0.0104), cuff=1.10, folds=0.0032,
                       belt_lo=0.170, skirt_amount=0.40, shin=0.55, seed=37, cuff_band=False, N=72)
    hem = TT[-1][0]
    # gold hem: a trim band and a fringe below it
    cg = Cage(); wsk = C.w(["hips", "spine"])
    ring = [shell_point(TT, hem + 0.0060, 2 * math.pi * j / 96, 0.0010) for j in range(96)]
    ring = [p + C.fold(p) for p in ring]; ring.append(ring[0])
    sk_trim = skirt_fn(C, hem, 0.40, 0.55)
    tube_path(cg, ring, [0.0030] * len(ring), 6, lambda p: sk_trim(wsk(p), p), "gold", 0, cap=False)
    C.add("hemTrim", cg, subdiv=0)
    fringe_ring(C, TT, hem + 0.0040, 0.0085, "gold", "hemFringe", off=0.0016, amount=0.40)
    # short-sleeve fringe and arm cuffs
    cg = Cage()
    for s in "LR":
        arm_ring(C, s, "upperArm", 0.028, 0.0104 * 1.10 + 0.0010, 0.0080, "gold", cg, fringe=True)
    C.add("sleeveFringe", cg, subdiv=0, solidify=0.0005)
    cg = Cage()
    for s in "LR":
        arm_ring(C, s, "forearm", 0.034, 0.0092, 0.0, "gold", cg, half_w=0.0048, th=0.0014)
    C.add("cuffs", cg, subdiv=0)
    # the shawl: a shell on the robe + 0.0030 kept in a diagonal band (high at his left shoulder, low at his right hip)
    hw0 = 0.036

    def upper(x): return lerp(0.150, 0.240, smoothstep(-hw0, hw0, x))

    def lower(x): return upper(x) - 0.088
    robe = next(pt for pt in C.parts if pt["name"] == "robe")["cage"]   # the robe under the shawl is never seen
    keep = []
    for i, f in enumerate(robe.f):
        c = sum((robe.v[j] for j in f), V()) / len(f)
        if robe.pc[i] != 0 or not (lower(c.x) + 0.012 < c.y < upper(c.x) - 0.012) or c.y > 0.2240:
            keep.append(i)
    robe.f = [robe.f[i] for i in keep]; robe.reg = [robe.reg[i] for i in keep]; robe.pc = [robe.pc[i] for i in keep]
    S_ = [(y, hw + 0.0030, zf + 0.0030, zb - 0.0030) for y, hw, zf, zb in R if y >= 0.050]
    ys = [0.2287, 0.2275, 0.2262] + [0.2262 - (0.2262 - 0.2040) * i / 4 for i in range(1, 5)]
    nlow = int((0.2040 - 0.052) / 0.005)
    ys += [0.2040 - (0.2040 - 0.052) * i / nlow for i in range(1, nlow)] + [0.052]
    ST = resample_rows(S_, ys)
    wt0 = C.w(["hips", "spine", "chest", ("neck", 0.008), ("shoulderL", 0.012), ("shoulderR", 0.012)])
    sk = skirt_fn(C, R[-1][0], 0.40, 0.55)

    def shell(off_extra, keep_fn, reg, name):
        rows_ = [(y, hw + off_extra, zf + off_extra, zb - off_extra) for y, hw, zf, zb in ST]
        cg_ = torso_shell(C, rows_, 48, (0.2040, 0.2262), math.radians(30), {}, lambda p: sk(wt0(p), p), reg, e=2.5,
                          direct=True)
        keep = []
        for i, f in enumerate(cg_.f):
            c = sum((cg_.v[j] for j in f), V()) / len(f)
            if keep_fn(c):
                keep.append(i)
        cg_.f = [cg_.f[i] for i in keep]; cg_.reg = [cg_.reg[i] for i in keep]; cg_.pc = [cg_.pc[i] for i in keep]
        C.add(name, cg_, post=C.fold and (lambda pts, nrm: [p + C.fold(p) * 0.6 for p in pts]), subdiv=0,
              solidify=0.0009)
    shell(0.0, lambda c: lower(c.x) + 0.0010 < c.y < upper(c.x) - 0.0010, "shawl", "shawl")

    def on_line(fn, a, off):
        """point on the shawl rows at angle a where y = fn(x) (fixed-point iteration)"""
        y = 0.15
        for _ in range(4):
            p = shell_point(ST, max(min(y, ST[0][0]), ST[-1][0]), a, off); y = fn(p.x)
        return y
    # smooth gold trims along both diagonal edges (they cover the shell's stepped edge)
    cg = Cage(); NA = 120; hwt = 0.0068; fold = C.fold
    wfn_ = lambda p: sk(wt0(p), p)
    for fn, closed in ((lower, True), (upper, False)):
        pts = []
        for j in range(NA):
            a = 2 * math.pi * j / NA
            y = on_line(fn, a, 0.0034)
            ok = ST[-1][0] + 0.006 < y < 0.2240
            pts.append((a, y, ok))
        runs, cur = [], []
        for a, y, ok in pts + ([pts[0]] if closed else []):
            if ok:
                cur.append((a, y))
            elif cur:
                runs.append(cur); cur = []
        if cur:
            runs.append(cur)
        for run in runs:
            if len(run) < 2:
                continue
            hi = [shell_point(ST, min(y + hwt, ST[0][0]), a, 0.0034) for a, y in run]
            lo = [shell_point(ST, max(y - hwt, ST[-1][0]), a, 0.0034) for a, y in run]
            r_hi = cg.ring([p + fold(p) * 0.6 for p in hi], wfn_); r_lo = cg.ring([p + fold(p) * 0.6 for p in lo], wfn_)
            for i in range(len(run) - 1):
                cg.face((r_lo[i], r_lo[i + 1], r_hi[i + 1], r_hi[i]), "gold", 0)
    C.add("shawlTrim", cg, subdiv=0, solidify=0.0007)
    # gold fringe along the shawl's lower edge
    cg = Cage(); N = 96
    top, bot = [], []
    for j in range(N):
        a = 2 * math.pi * j / N; y = 0.12
        for _ in range(3):
            p = shell_point(ST, max(min(y, ST[0][0]), ST[-1][0]), a, 0.0036); y = lower(p.x)
        y -= 0.0040
        if y < ST[-1][0] + 0.004:
            y = ST[-1][0] + 0.004
        p = shell_point(ST, y, a, 0.0036)
        top.append(p); bot.append(V(p.x, y - (0.0080 if j % 2 == 0 else 0.0032), p.z) + (p - V(0, y, 0)).normalized() * 0.0006)
    fold = C.fold
    r0 = cg.ring([p + fold(p) * 0.6 for p in top], lambda p: sk(wt0(p), p))
    r1 = cg.ring([p + fold(p) * 0.6 for p in bot], lambda p: sk(wt0(p), p))
    cg.bridge(r0, r1, "gold", 0)
    C.add("shawlFringe", cg, subdiv=0, solidify=0.0005)
    belt_band(C, ST, 0.164, 0.186, "gold", name="belt", off=0.0042)
    # beard in curled rows
    beard_shell(C, "beard", "hair", length=0.028, thick_c=0.0058, thick_s=0.0034)
    pt = C.parts[-2]; f0 = pt["post"]; chin = C.headL["chin"]
    sq = chin - 0.0245

    def locks(pts, nrm):
        pts = f0(pts, nrm)
        out = []
        for p, n in zip(pts, nrm):
            g = math.cos(2 * math.pi * (p.y - chin) / 0.0046) * math.cos(2 * math.pi * p.x / 0.0042)
            q = p + n * 0.0009 * max(0.0, g) * smoothstep(chin + 0.004, chin - 0.002, p.y)
            q = V(q.x * (1 + 0.45 * smoothstep(chin, chin - 0.020, q.y)), max(q.y, sq + (q.y - sq) * 0.25) if q.y < sq else q.y, q.z)
            out.append(q)
        return out
    pt["post"] = locks
    beard_clear(C, R, gap=0.0042, x_fall=0.034)
    # the tall cap, its gold bands and the two ribbons
    surf, us, y_b, y_top = tall_cap(C)
    cg = Cage(); wfn = C.w(["head"])
    for y, hw_, th in ((0.2890, 0.0062, 0.0018), (0.3080, 0.0018, 0.0012), (0.3220, 0.0018, 0.0012),
                       (0.3335, 0.0016, 0.0012)):
        pts = [surf(u, min(y, y_top - 0.002), 0.0004) for u in us]
        nr = [(p - V(0, p.y, C.headL["zc"])).normalized() for p in pts]
        band_loop(cg, pts, nr, [V(0, 1, 0)] * len(pts), hw_, th, wfn, "gold", 0)
    C.add("capBands", cg, subdiv=0)
    cg = Cage(); wr = C.w(["head", ("neck", 0.012)])
    Hd = C.head
    for sx in (-1, 1):
        u = 0.5 + sx * 0.022
        p0 = surf(u, y_b + 0.0040, 0.0012)
        pts = [p0]
        for y in (0.272, 0.258, 0.246, 0.236, 0.226):
            hb = Hd.at(u, max(y, 0.2560)); zb_ = min(hb.z - 0.0068, p0.z)
            if y < 0.2290:
                zb_ = min(zb_, table(TT, y)[2] - 0.0034)
            pts.append(V(p0.x + sx * 0.0008 * (0.272 - y) / 0.05, y, zb_))
        strip(cg, pts, [V(0, 0, -1)] * len(pts), [0.0028] * len(pts), 0.0008, wr, "cap", 1)
    C.add("ribbons", cg)
    # the staff: through the right fist, foot on the ground, gold rings along it and a knob on top
    cg = Cage(); x = -0.107; z = 0.0015
    path, radii = [], []
    for i in range(41):
        y = 0.0020 + (0.3300 - 0.0020) * i / 40
        ringy = (i % 5 == 0 and 0 < i < 40)
        path.append(V(x, y, z)); radii.append(0.0040 if ringy else 0.0027)
    tube_path(cg, path, radii, 8, None, "gold", 0)
    lathe_y(cg, V(x, 0.3300, z), [(0.0, 0.0030), (0.0022, 0.0050), (0.0050, 0.0054), (0.0078, 0.0040)], 10, None, "gold",
            0, top_pole=True, bot_pole=False)                     # the knob on top (one piece with the staff)
    C.add("staff", cg, rigid="staff", subdiv=0)
    sandals_as(C, "hair")


NT_BUILDERS.update({"shadrach": build_shadrach, "meshach": build_meshach, "abednego": build_abednego,
                    "king": build_king})

# ------------------------------------------------------------------ flat parts (nt's pass, this pack's tables)
_LIMBS = {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin"}


def _sand(reg):
    return {"sandalL": reg, "sandalR": reg, "sandalStrapsL": reg, "sandalStrapsR": reg}


FLAT = {
    "shadrach": dict(_LIMBS, **_sand("hair"), band="band", bandTails="band", sash="sash", sashEnd="sash",
                     hemFringe="sash"),
    "meshach": dict(_LIMBS, **_sand("band"), headcloth="headcloth", band="band", belt="band"),
    "abednego": dict(_LIMBS, **_sand("hair"), sash="sash", sashEnd="sash", sashEnd2="sash"),
    "king": dict(_LIMBS, **_sand("hair"), hemTrim="gold", hemFringe="gold", sleeveFringe="gold", cuffs="gold",
                 belt="gold", shawlTrim="gold", shawlFringe="gold", capBands="gold", ribbons="cap", staff="gold",
                 robe="robe", hair="hair"),
}
FALLBACK = {("shadrach", "band"): "sash", ("shadrach", "sash"): "tunic", ("meshach", "band"): "headcloth",
            ("meshach", "headcloth"): "tunic", ("abednego", "sash"): "tunic", ("abednego", "cap"): "tunic",
            ("king", "gold"): "shawl", ("king", "cap"): "gold", ("king", "shawl"): "robe", ("shadrach", "hair"): "tunic",
            ("abednego", "hair"): "tunic", ("king", "hair"): "robe"}

_fu_build_character = build_character


def build_character(ch):
    """nt's build + flat-part pass, then: tunic / robe faces in front, round a hanging sash end (FU_TAILS), take the
    garment's one clean texel (the tail's outline merged with the folds into ink there, L54 / L55)"""
    rig, bodyo, props, cq = _fu_build_character(ch)
    boxes = FU_TAILS.get(ch, [])
    if not boxes or not NT_ANCHORS:
        return rig, bodyo, props, cq
    me = bodyo.data
    pid = [0] * len(me.polygons); me.attributes["dg_piece"].data.foreach_get("value", pid)
    uv = me.uv_layers["UVMap"].data; n = 0
    for p in me.polygons:
        c_, part, _k = PIECE_TABLE[pid[p.index] - 1]
        if part not in ("tunic", "robe"):
            continue
        reg = "tunic" if part == "tunic" else "robe"
        a = NT_ANCHORS.get((ch, reg))
        if a is None:
            continue
        cen = sum((me.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
        q = V(cen.x, cen.z, -cen.y) / K[ch]
        if q.z <= 0:
            continue
        if any(x0 <= q.x <= x1 and y0 <= q.y <= y1 for x0, x1, y0, y1 in boxes):
            for li in p.loop_indices:
                uv[li].uv = a[0]
            n += 1
    print(f"[{ch}] round the sash ends: {n} garment faces -> one clean texel")
    return rig, bodyo, props, cq


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = os.environ.get("FU_ONLY")
if ONLY:
    CHARS = tuple(c for c in NT_CHARS if c in ONLY.split(","))
{"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()
