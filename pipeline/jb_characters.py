"""Job and the Whirlwind (story pack `job`): characters job, eliphaz, bildad, zophar (all printed). God is a voice only.
Contract: docs/job/CONTRACT.md §2-§4; look: docs/job/DESIGN.md §0-§1; notes for Animation: docs/job/RIG.md.

The David way (owner 2026-11-30, docs/LESSONS.md L51 / L54): every person is David & Goliath's David body
(`pipeline/dg_build.py`: one continuous skin, head + ears, arms with palm, four fingers and a thumb, legs with knees,
calves and feet), built at David's size with new clothes on that body, then scaled uniformly by k BEFORE UVs.

Method (the zc_characters.py method, one level up): this script runs `pipeline/nt_characters.py` (The First
Christmas, which itself runs dg_build.py) in its own namespace with literal patches applied in memory (asserted, so a
change upstream fails loudly): the pack constants (cast, k, sheet slots, palette, regions, faces, clip -> face), the
sheet title, one hook for this pack's extra bones, and the dispatch. Everything else is nt's David-body machinery,
reused as is: the k-scaling before UVs, the clothing helpers (garment_rows / build_garment / belt_band / cap_shell /
head_band / beard_shell / sandals / body / smooth_hair / tube_path), the one-sided UV pass and the FLAT + FALLBACK
flat-part pass (which reads the previous build's ID render: run `build` twice, and once more after the sheet exists,
because one_sided_uvs reads assets/job/sheet/lineart.png). New here: the four builders, the face drawings (PIL,
David's decal layout), the open over-robe ("mantle") of Job, Eliphaz's cone cap, the beard clearance over the chest,
Eliphaz's beard bone, and Job's blanket.

Job's blanket (CONTRACT §3, hidden by default): a shawl over the shoulders and down the back, skinned to the chest and
shoulders like the robe (so it follows the body when he sits, scratches and prays), split into its own mesh named
`blanket` (the glTF node `blanket` under the actor; StoryDirector's prop("job/blanket") finds it by name through
DGActor.Bone, which looks up any child transform). It is not printed (not in the ID render, not in the sheet): it takes
one clean texel deep inside the set's ash-heap drawing (`ash`, grey in the demo: an old ash-grey blanket, distinct
from the cream mantle; it takes the child's colour of the ash heap); before the sheet exists, Job's `hair` texel.

Run from the repo root:
  python3 pipeline/jb_characters.py design      # assets/job/design.json: characters, palette, faceDecals, sheet
  python3 pipeline/jb_characters.py faces       # docs/job/design/faces/<ch>_<expr>.png (PIL, 512 px)
  python3 pipeline/jb_characters.py build       # Blender: GLBs, characters.blend, ID render, previews (+ compose)
  python3 pipeline/jb_characters.py compose     # work ID render -> model/id_characters_2x.*, regions_characters.json
  python3 pipeline/jb_characters.py previews    # docs/job/design/preview_<ch>.png from the work previews
  python3 pipeline/jb_characters.py all         # design, faces, build (+ compose), previews
Work files: $JB_WORK/chars (default /tmp/job_work/chars). One Blender at a time (JB_BLENDER_LOCK mutex dir).
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT_PATH = os.path.join(HERE, "nt_characters.py")

# ------------------------------------------------------------------------------------------ the pack constants
# (replace nt_characters.py's block from `SID = "nativity"` to `TRIS_MAX = 40000`; the NT_* names are kept so the
# rest of nt's code runs unchanged)
CONSTANTS = r'''SID = "job"
DG_PATH = os.path.join(HERE, "dg_build.py")
NT_ASSETS = os.path.join(ROOT, "assets", SID)
NT_MODEL = os.path.join(NT_ASSETS, "model")
NT_SHEET = os.path.join(NT_ASSETS, "sheet")
NT_WORK = os.path.join(os.environ.get("JB_WORK", "/tmp/job_work"), "chars")
NT_DESIGN_JSON = os.path.join(NT_ASSETS, "design.json")
FACE_DIR = os.path.join(ROOT, "docs", SID, "design", "faces")
DG_DESIGN = os.path.join(ROOT, "assets/david-goliath/design.json")
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")

NT_CHARS = ("job", "eliphaz", "bildad", "zophar")
K = {"job": 1.04, "eliphaz": 1.12, "bildad": 0.90, "zophar": 1.00}
SLOT = {"eliphaz": (-0.34, 0.015), "job": (0.0, 0.015), "zophar": (0.34, 0.015), "bildad": (-0.28, 0.40)}
PALETTE = {
    "job": {"skin": "#E2AA84", "hair": "#D6CFC4", "robe": "#4BA3E3", "mantle": "#F1E6CC", "sash": "#FFC93C"},
    "eliphaz": {"skin": "#E8B48E", "beard": "#F4F1EA", "cap": "#F1E3C4", "robe": "#8A6FD1"},
    "bildad": {"skin": "#C98F66", "beard": "#6B4226", "turban": "#F49AC1", "robe": "#3E9A66"},
    "zophar": {"skin": "#D9A07A", "hair": "#7A3B22", "tunic": "#F59A2F", "belt": "#E8553D"},
}
REGION_NAMES = {"skin": ("皮肤", "skin"), "hair": ("头发和胡子", "hair and beard"), "robe": ("长袍", "robe"),
                "mantle": ("外袍", "mantle"), "sash": ("腰带", "sash"), "beard": ("胡子", "beard"),
                "cap": ("尖帽", "tall cap"), "turban": ("头巾帽", "turban"), "tunic": ("短袍", "tunic"),
                "belt": ("宽腰带", "wide belt")}
EXPRESSIONS = {
    "job": ["happy", "talk", "sad", "sick", "hope", "awe", "sorry", "joy"],
    "eliphaz": ["prim", "talk", "shocked", "scared", "sheepish", "joy"],
    "bildad": ["grumpy", "talk", "scared", "sheepish", "joy"],
    "zophar": ["cheeky", "talk", "scared", "sheepish", "joy"],
}
DEFAULT_EXPR = {"job": "happy", "eliphaz": "prim", "bildad": "grumpy", "zophar": "cheeky"}
CLIP_EXPRESSION = {
    "job": {"idle": "happy", "walk": "happy", "talk": "talk", "wave": "happy", "cheer": "joy", "kneel": "sorry",
            "pray": "hope", "sit": "sick", "praise": "hope", "worried": "sad", "scratch": "sick", "sit_talk": "sad",
            "sit_look_up": "hope", "stand_up": "joy", "amazed": "awe"},
    "eliphaz": {"idle": "prim", "walk": "prim", "sit": "prim", "duck": "scared", "peek": "scared",
                "plead": "sheepish", "cheer": "joy", "shocked": "shocked", "wag_finger": "talk"},
    "bildad": {"idle": "grumpy", "walk": "grumpy", "sit": "grumpy", "duck": "scared", "peek": "scared",
               "plead": "sheepish", "cheer": "joy", "arms_crossed": "grumpy"},
    "zophar": {"idle": "cheeky", "walk": "cheeky", "sit": "cheeky", "duck": "scared", "peek": "scared",
               "plead": "sheepish", "cheer": "joy", "rant": "talk"},
}
TRIS_MAX = 25000
'''

TITLE = r'''    sheet["title"].update({"hanzi": "约伯与旋风", "pinyin": "yuē bó yǔ xuán fēng", "english": "Job and the Whirlwind",
                           "box": JB_TITLE["box"], "gap": JB_TITLE["gap"], "cy": JB_TITLE["cy"],
                           "note": JB_TITLE["note"]})
    sheet["footer"]["lines"] = ["四个黑方块要完整拍进画面 · 不要涂到黑方块上", "约伯记 1-2 · 38-42 · Job 1-2 · 38-42"]
'''
JB_TITLE = {"box": 70, "gap": 56, "cy": 98,
            "note": "box/gap/cy picked 2026-12-02 with tools/story/sheet_job.py title-search (worst title-band NCC "
                    "against every other sheet; quality bar < 0.6)"}


def jb_extra_bones(ch):
    """This pack's extra bones in David space (scaled by k with the rest; CONTRACT §3)."""
    if ch == "eliphaz":        # the long beard: from under the chin down to its tip, child of the jaw
        return {"beard1": {"head": [0.0, 0.2370, 0.0170], "tail": [0.0, 0.2010, 0.0215], "parent": "jaw"}}
    return {}


def _between(src, start, end, new):
    a = src.find(start); b = src.find(end)
    assert a >= 0 and b > a and src.count(start) == 1 and src.count(end) == 1, \
        f"nt_characters.py changed: block {start[:40]!r} .. {end[:40]!r}"
    return src[:a] + new + src[b + len(end):]


PATCHES = [   # (old, new, expected count) applied to the nt_characters.py source before it runs here
    ('    if ch == "shepherd":       # the staff runs through the right fist',
     '    B.update(jb_extra_bones(ch))\n    if ch == "shepherd":       # the staff runs through the right fist', 1),
    ('the baby lies along x (head to -x), face to +Z"', 'face to +Z"', 1),
    ('"pipeline/nt_characters.py', '"pipeline/jb_characters.py (via nt_characters.py)', None),
    ('written by pipeline/nt_stable.py', 'written by pipeline/jb_uz.py', 1),
    ('The baby is drawn lying (head to -x). gabriel is not "\n                       "printed (fixed paint).',
     'God is a voice only (not printed)."\n                       "', 1),
    ('David-body characters (pipeline/nt_characters.py via dg_build.py)',
     'David-body characters (pipeline/jb_characters.py via nt_characters.py and dg_build.py)', 1),
    # dispatch: done by this script after its own definitions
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
FACE = {   # brow colour, iris, brow width, blush on joy only
    "job": dict(brow=(128, 118, 108, 255), iris=(92, 66, 44), bw=17),
    "eliphaz": dict(brow=(132, 126, 120, 255), iris=(74, 92, 112), bw=13),
    "bildad": dict(brow=(84, 52, 30, 255), iris=(70, 46, 28), bw=21),
    "zophar": dict(brow=(116, 50, 26, 255), iris=(98, 62, 32), bw=16),
}
# expression -> eyes, brow lift (px, - = up), brow tilt (+ = inner ends down: cross; - = inner ends up: worried),
# mouth, extras
EXPR = {
    "happy": ("open", 0, 0, "smile", ()), "talk": ("open", -4, 0, "talk", ()),
    "sad": ("worry", 4, -12, "frown", ()), "sick": ("half", 6, -8, "wobble", ("spots",)),
    "hope": ("up", -10, -6, "smile_small", ()), "awe": ("wide_up", -20, 0, "o", ()),
    "sorry": ("down", 6, -12, "sorry", ()), "joy": ("happy", -8, 0, "big", ("blush",)),
    "prim": ("half", -8, 0, "pursed", ()), "shocked": ("wide", -24, 0, "o_big", ()),
    "scared": ("wide", -18, -10, "wobble_open", ()), "sheepish": ("side_down", 0, -10, "wobble", ("sweat",)),
    "grumpy": ("half", 8, 12, "grump", ()), "cheeky": ("side", -6, 0, "smirk", ()),
}
TALK_OVERRIDE = {"eliphaz": ("half", -10, 0, "talk", ()),       # lecturing: chin up, lids down
                 "bildad": ("half", 6, 12, "hmph", ()),        # "Hmph!"
                 "zophar": ("open", 4, 10, "yell", ())}        # shouting


def draw_face(ch, ex, path):
    from PIL import Image, ImageDraw, ImageFilter
    S = 4; W = 512 * S
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = (38, 30, 24, 255)
    F = FACE[ch]
    eyes, lift, tilt, mouth, extras = (TALK_OVERRIDE.get(ch) if ex == "talk" and ch in TALK_OVERRIDE else EXPR[ex])
    if ch == "zophar" and ex == "cheeky":
        lift_r = -16                                              # one brow up
    else:
        lift_r = lift

    def P(x, y): return (x * S, y * S)

    def line(pts, w, col=ink):
        pts = [P(*p) for p in pts]
        d.line(pts, fill=col, width=int(w * S), joint="curve")
        for p in (pts[0], pts[-1]):
            r = w * S / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

    def arc_pts(cx, cy, rx, ry, a0, a1, n=24):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]
    for side, ex_ in (("L", EYE_L), ("R", EYE_R)):
        sx = 1 if side == "L" else -1
        wide = eyes.startswith("wide")
        rx, ry = 60, (44 if wide else 34)
        if eyes in ("open", "wide", "up", "wide_up", "half", "worry", "side", "side_down"):
            d.ellipse((*P(ex_ - rx, EYE_Y - ry), *P(ex_ + rx, EYE_Y + ry)), fill=(255, 255, 255, 255), outline=ink, width=4 * S)
            ir = 22 if wide else 27
            dy = {"up": -12, "wide_up": -16, "side_down": 8, "worry": 4}.get(eyes, 2)
            dx = {"side": 18, "side_down": -16}.get(eyes, 0)                   # both irises look the same way
            ix = ex_ - sx * 2 + dx
            d.ellipse((*P(ix - ir, EYE_Y + dy - ir), *P(ix + ir, EYE_Y + dy + ir)), fill=(*F["iris"], 255))
            pr = ir * (0.38 if wide else 0.5)
            d.ellipse((*P(ix - pr, EYE_Y + dy - pr), *P(ix + pr, EYE_Y + dy + pr)), fill=(25, 18, 14, 255))
            hr = ir * 0.32
            d.ellipse((*P(ix + 0.35 * ir - hr, EYE_Y + dy - 0.45 * ir - hr), *P(ix + 0.35 * ir + hr, EYE_Y + dy - 0.45 * ir + hr)),
                      fill=(255, 255, 255, 255))
            if eyes == "half":                                                # heavy lids: the top half is skin
                mask = Image.new("L", (W, W), 0); md = ImageDraw.Draw(mask)
                md.rectangle((*P(ex_ - rx - 8, EYE_Y - ry - 10), *P(ex_ + rx + 8, EYE_Y - 4)), fill=255)
                im.paste((0, 0, 0, 0), None, mask)                           # clear the top half of the eye
                d = ImageDraw.Draw(im)
                line([(ex_ - rx - 4, EYE_Y - 4), (ex_ + rx + 4, EYE_Y - 4)], 12)
            elif eyes == "worry":
                line(arc_pts(ex_, EYE_Y + 4, rx + 3, ry + 6, 200, 340), 12)
            else:
                line(arc_pts(ex_, EYE_Y + 4, rx + 3, ry + 6, 200, 340), 13)  # heavy upper lid
        elif eyes == "happy":
            line(arc_pts(ex_, EYE_Y + 16, rx * 0.9, ry * 1.1, 200, 340), 13)
        elif eyes == "down":
            line(arc_pts(ex_, EYE_Y - 3, rx * 0.95, ry * 0.7, 20, 160), 12)
        else:   # closed
            line(arc_pts(ex_, EYE_Y - 6, rx * 0.95, ry * 0.9, 20, 160), 12)
    # brows
    for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
        lf = lift if sx == 1 else lift_r
        pts = [(ex_ - sx * 62, BROW_Y + lf + 14 + tilt), (ex_ - sx * 14, BROW_Y + lf - 4), (ex_ + sx * 56, BROW_Y + lf + 10 - tilt)]
        line(pts, F["bw"], F["brow"])
    # cheeks
    if "blush" in extras:
        for ex_ in (EYE_L, EYE_R):
            blush = Image.new("RGBA", (W, W), (0, 0, 0, 0)); bd = ImageDraw.Draw(blush)
            bd.ellipse((*P(ex_ - 50, EYE_Y + 62), *P(ex_ + 50, EYE_Y + 104)), fill=(235, 120, 110, 100))
            im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(10 * S)))
            d = ImageDraw.Draw(im)
    if "spots" in extras:              # a few small red dots on the cheeks (the sores, child-friendly)
        for ex_, sx in ((EYE_L, 1), (EYE_R, -1)):
            for dx, dy, r in ((-14, 74, 9), (16, 86, 8), (-2, 104, 7), (30, 66, 6)):
                cx, cy = ex_ + sx * dx, EYE_Y + dy
                d.ellipse((*P(cx - r, cy - r), *P(cx + r, cy + r)), fill=(214, 70, 60, 255))
    if "sweat" in extras:              # one sweat drop at the temple
        cx, cy = EYE_L + 92, BROW_Y - 6
        d.polygon([P(cx, cy - 34), P(cx - 16, cy + 2), P(cx + 16, cy + 2)], fill=(150, 205, 240, 255))
        d.ellipse((*P(cx - 16, cy - 12), *P(cx + 16, cy + 18)), fill=(150, 205, 240, 255), outline=(90, 150, 200, 255), width=2 * S)
    # mouth
    mx, my = 256, MOUTH_Y
    red, tongue = (122, 40, 34, 255), (214, 104, 96, 255)
    if mouth == "talk":
        d.ellipse((*P(mx - 42, my - 24), *P(mx + 42, my + 28)), fill=red, outline=ink, width=8 * S)
        d.ellipse((*P(mx - 24, my + 6), *P(mx + 24, my + 22)), fill=tongue)
    elif mouth == "yell":
        d.chord((*P(mx - 60, my - 40), *P(mx + 60, my + 50)), 0, 180, fill=red, outline=ink, width=8 * S)
        d.ellipse((*P(mx - 30, my + 16), *P(mx + 30, my + 40)), fill=tongue)
        line([(mx - 60, my + 5), (mx + 60, my + 5)], 8)
    elif mouth in ("o", "o_big"):
        r = 26 if mouth == "o" else 36
        d.ellipse((*P(mx - r * 0.8, my - r), *P(mx + r * 0.8, my + r)), fill=red, outline=ink, width=8 * S)
    elif mouth == "big":
        d.chord((*P(mx - 74, my - 46), *P(mx + 74, my + 52)), 0, 180, fill=red, outline=ink, width=8 * S)
        d.ellipse((*P(mx - 34, my + 18), *P(mx + 34, my + 44)), fill=tongue)
        line([(mx - 74, my + 3), (mx + 74, my + 3)], 8)
    elif mouth == "frown":
        line(arc_pts(mx, my + 34, 46, 26, 205, 335), 11)
    elif mouth == "grump":
        line([(mx - 44, my + 14), (mx - 10, my + 2), (mx + 22, my + 4), (mx + 46, my + 18)], 11)
    elif mouth == "hmph":
        d.ellipse((*P(mx - 22, my - 12), *P(mx + 22, my + 20)), fill=red, outline=ink, width=7 * S)
    elif mouth == "pursed":
        line([(mx - 22, my + 4), (mx, my), (mx + 22, my + 4)], 10)
    elif mouth == "smirk":
        line([(mx - 40, my + 2), (mx + 10, my + 4), (mx + 40, my - 14)], 11)
    elif mouth == "wobble":
        line([(mx - 40, my + 6), (mx - 20, my - 2), (mx, my + 6), (mx + 20, my - 2), (mx + 40, my + 6)], 9)
    elif mouth == "wobble_open":
        d.ellipse((*P(mx - 30, my - 12), *P(mx + 30, my + 22)), fill=red, outline=ink, width=7 * S)
        line([(mx - 30, my - 2), (mx - 15, my - 8), (mx, my - 2), (mx + 15, my - 8), (mx + 30, my - 2)], 6)
    elif mouth == "sorry":
        line(arc_pts(mx, my - 6, 36, 14, 30, 150), 10)
    elif mouth == "smile_small":
        line(arc_pts(mx, my - 22, 50, 28, 30, 150), 11)
    else:   # smile
        line(arc_pts(mx, my - 24, 64, 30, 25, 155), 11)
    im = im.resize((512, 512), Image.LANCZOS)
    im.save(path)


def mode_previews():
    """docs/job/design/preview_<ch>.png: front / 35 / 90 / 180 work previews side by side + the head close-up."""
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
    """nt's run_blender under the pack's one-Blender-at-a-time mutex (a directory)."""
    lock = os.environ.get("JB_BLENDER_LOCK", "/tmp/job_work/blender.lock")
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
            if m in ("previews", "all"):
                mode_previews()
            if m == "verify":
                blender_locked("verify")
    raise SystemExit(0)


# =============================================================================================== Blender: builders
EXTRA_BONES = {"job": FINGER_BONES, "eliphaz": FINGER_BONES + ["beard1"], "bildad": FINGER_BONES,
               "zophar": FINGER_BONES}


def reregion(C, names, reg):
    """Give every face of the named parts (sandals: their own region is not printed on this sheet) region `reg`."""
    for pt in C.parts:
        if pt["name"] in names:
            pt["cage"].reg = [reg] * len(pt["cage"].reg)


def sandals_as(C, reg):
    sandals(C)
    reregion(C, ("sandalL", "sandalR", "sandalStrapsL", "sandalStrapsR"), reg)


def beard_clear(C, rows, gap=0.0036, x_fall=0.030):
    """The beard part just added hangs over the chest: push its points forward so its inner surface (solidify goes
    inward) stays `gap` in front of the garment's front (rows = the outermost garment at the front centre)."""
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
                zfront = zf * max(0.0, 1.0 - (p.x / max(hw, 1e-6)) ** 2) ** 0.4    # the garment's front at this x
                need = zfront + gap - q.z
                if need > 0:
                    q.z += need * smoothstep(chin + 0.004, chin - 0.002, p.y) * max(0.0, 1.0 - abs(p.x) / x_fall)
            out.append(q)
        return out
    pt["post"] = post


def beard_round(C, length, widen=0.7, fwd=0.0012):
    """A big rounded beard: below the chin the beard_shell narrows to a point; widen it back into a broad U."""
    pt = C.parts[-2] if C.parts[-1]["name"].endswith("Moustache") else C.parts[-1]
    chin = C.headL["chin"]; zc = C.headL["zc"]
    f0 = pt.get("post")

    def post(pts, nrm):
        pts = f0(pts, nrm) if f0 else pts
        out = []
        for p in pts:
            t = smoothstep(chin + 0.002, chin - length, p.y)
            out.append(V(p.x * (1 + widen * t), p.y, p.z + fwd * t))
        return out
    pt["post"] = post


def build_job(C):
    """Job (DESIGN §1): a broad, kind old man; grey hair and a big rounded grey beard; a sky-blue robe to the ankles
    with long sleeves; a cream open over-robe ("mantle", sleeveless, to mid-calf); a gold sash with a hanging end over
    both; sandals (mantle colour). Hidden prop: the blanket (a shawl over the shoulders and down the back)."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    smooth_hair(C)
    R = garment_rows(0.017, flare=1.10, chest=1.05, belly=0.5)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.083, sleeve_r=(0.0100, 0.0094), cuff=1.14, folds=0.0011,
                       fold_from=0.150, skirt_amount=0.45, shin=0.55)
    hemM = 0.060
    # the robe under the mantle is never seen: keep only the hem below the mantle, the collar, the front strip that
    # shows through the opening (+ a margin under the mantle's edges), the sleeves and the ring round each sleeve root
    rc = C.parts[-1]["cage"]; keep = []
    for i, f in enumerate(rc.f):
        c = sum((rc.v[j] for j in f), V()) / len(f)
        hw, zf, zb = table(R, min(max(c.y, R[-1][0]), R[0][0]))
        frac = lerp(0.40, 0.56, smoothstep(0.2287, hemM, c.y))
        if rc.pc[i] != 0 or c.y < hemM + 0.012 or c.y > 0.2220 or (c.z > (zf + zb) / 2 and abs(c.x) < (frac + 0.16) * hw) \
                or (abs(c.x) > 0.78 * hw and 0.1960 < c.y < 0.2290):
            keep.append(i)
    rc.f = [rc.f[i] for i in keep]; rc.reg = [rc.reg[i] for i in keep]; rc.pc = [rc.pc[i] for i in keep]
    # ---- the mantle: an open, sleeveless over-robe on the robe's surface + 0.0026, hem at 0.060, open in front
    M_ = [(y, hw + 0.0026, zf + 0.0026, zb - 0.0026) for y, hw, zf, zb in R if y >= hemM - 1e-6]
    if M_[-1][0] > hemM + 1e-6:
        hw, zf, zb = table(R, hemM); M_.append((hemM, hw + 0.0026, zf + 0.0026, zb - 0.0026))
    ys = [0.2287, 0.2275, 0.2262] + [0.2262 - (0.2262 - 0.2040) * i / 4 for i in range(1, 5)]
    nlow = int((0.2040 - hemM) / 0.006)
    ys += [0.2040 - (0.2040 - hemM) * i / nlow for i in range(1, nlow + 1)]
    MT = resample_rows(M_, ys)
    wt0 = C.w(["hips", "spine", "chest", ("neck", 0.008), ("shoulderL", 0.012), ("shoulderR", 0.012)])
    sk = skirt_fn(C, R[-1][0], 0.45, 0.55)
    cg = torso_shell(C, MT, 40, (0.2040, 0.2262), math.radians(36), {}, lambda p: sk(wt0(p), p), "mantle", e=2.5,
                     lip_bot=(0.97, 0.0002, 0.0032), direct=True)
    keep = []
    for i, f in enumerate(cg.f):
        c = sum((cg.v[j] for j in f), V()) / len(f)
        hw, zf, zb = table(MT, min(max(c.y, MT[-1][0]), MT[0][0]))
        frac = lerp(0.40, 0.56, smoothstep(0.2287, hemM, c.y))
        if c.z > (zf + zb) / 2 and abs(c.x) < frac * hw:
            continue                                     # the open front: the robe and the sash show through
        keep.append(i)
    cg.f = [cg.f[i] for i in keep]; cg.reg = [cg.reg[i] for i in keep]; cg.pc = [cg.pc[i] for i in keep]

    def mfolds(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            a = math.atan2(p.x, p.z + 0.0005)
            amp = 0.0010 * smoothstep(0.150, hemM + 0.02, max(p.y, hemM + 0.002))
            out.append(p + n * amp * (math.cos(9 * a + 0.8) + 0.3 * math.cos(5 * a)))
        return out
    C.add("mantle", cg, post=mfolds, subdiv=0, solidify=0.0009)
    # ---- the gold sash over both, a hanging end on his right
    belt_band(C, MT, 0.166, 0.184, "sash", name="sash", off=0.0004)
    sash_end(C, MT, 0.168, -0.017, 0.032)
    beard_shell(C, "beard", "hair", length=0.020, thick_c=0.0064, thick_s=0.0038)
    beard_round(C, 0.020, widen=0.75)
    beard_clear(C, R)
    sandals_as(C, "mantle")
    build_blanket(C, MT)


def sash_end(C, rows, y_top, x0, length, half_w=0.0050, name="sashEnd", reg="sash"):
    """ONE broad hanging end (belt_band's knot makes two thin strips side by side: on the sheet their four outlines
    merge into an ink knot that survives the line eraser as a dark fill, L54)."""
    cg = Cage(); wb = C.w(["hips", "spine"])
    pp, nn = [], []
    for i in range(5):
        y = y_top - length * i / 4; x = x0 + 0.0010 * i
        a = math.asin(max(-1.0, min(1.0, x / (table(rows, y)[0] + 0.004))))
        p = shell_point(rows, y, a, 0.0022 + 0.0003 * i); pp.append(p); nn.append((p - V(0, y, 0)).normalized())
    strip(cg, pp, nn, [half_w * (1.0 + 0.08 * i) for i in range(5)], 0.0009, wb, reg, 1)
    C.add(name, cg)


def build_blanket(C, rows):
    """Job's old blanket (hidden prop, CONTRACT §3): a shawl from the neck over both shoulders and down the back to
    the seat, the two front ends hanging on the chest; cut high under the arms. Skinned like the garments."""
    cg = Cage()
    wt = C.w(["hips", "spine", "chest", ("neck", 0.008), ("shoulderL", 0.012), ("shoulderR", 0.012)])
    a0 = 0.62; NU, NV = 44, 16
    tops = [0.2296, 0.2262]

    def ybot(a):
        d = abs(((a - math.pi) + math.pi) % (2 * math.pi) - math.pi)     # 0 at the back, pi at the front
        side = math.exp(-((d - math.pi / 2) / 0.45) ** 2)               # under the arms
        front = smoothstep(math.pi / 2 + 0.3, math.pi - a0, d)
        return lerp(lerp(0.112, 0.214, side), 0.176, front)

    def off(y, a):
        s = abs(math.sin(a))
        bulge = 0.0070 * s ** 6 * smoothstep(0.2296, 0.2262, y) * smoothstep(0.196, 0.218, y)
        return 0.0040 + 0.0008 * smoothstep(0.2296, 0.200, y) + bulge
    idx = []
    for j in range(NV + 1):
        row = []
        for i in range(NU + 1):
            a = lerp(a0, 2 * math.pi - a0, i / NU)
            t = j / NV
            y = tops[0] if j == 0 else (tops[1] if j == 1 else lerp(tops[1], ybot(a), (j - 1) / (NV - 1)))
            p = shell_point(rows, max(y, rows[-1][0]), a, off(y, a))
            if j == 0:
                p = shell_point(rows, y, a, 0.0030)
            row.append(cg.add(p, wt))
        idx.append(row)
    for j in range(NV):
        for i in range(NU):
            cg.face((idx[j][i], idx[j][i + 1], idx[j + 1][i + 1], idx[j + 1][i]), "mantle", 0)

    def wool(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            a = math.atan2(p.x, p.z)
            out.append(p + n * 0.0006 * math.cos(14 * a + 40 * p.y))
        return out
    C.add("blanket", cg, post=wool, solidify=0.0012, subdiv=0)


def cone_cap(C, name, reg, rim, thick, apex, NU=36, NV_head=2, NV_cone=10):
    """Eliphaz's tall cone cap: a fitted band over the skull from rim(u) up 0.006, then a cone to `apex` that never
    dips inside the skull (+ thick)."""
    Hd = C.head; L = C.headL
    cg = Cage(); wfn = C.w(["head"])
    Hc = V(0, 0.270, L["zc"] - 0.001)
    us = [k_ / NU for k_ in range(NU)]
    rows = []
    for j in range(NV_head + 1):
        row = []
        for u in us:
            ry = rim(u); t = j / NV_head
            y = ry + 0.006 * t
            if j == 0:
                p = Hd.at(u, ry) - Hd.normal(u, ry) * 0.0006
            else:
                p = Hd.at(u, y); p = p + (p - Hc).normalized() * thick
            row.append(p)
        rows.append(cg.ring(row, wfn))
    last = [cg.v[i].copy() for i in rows[-1]]
    cen = sum(last, V()) / len(last)
    for j in range(1, NV_cone + 1):
        t = j / NV_cone
        c = cen.lerp(apex, t)
        sh = (1 - t) ** 1.10
        ring = []
        for u, p in zip(us, last):
            q = c + (p - cen) * sh * (1 + 0.12 * math.sin(math.pi * t))
            if q.y < L["top"] - 0.0003:              # keep outside the skull + thick
                s = Hd.at(u, q.y); ax = V(0, q.y, L["zc"])
                rs = (V(s.x, 0, s.z) - V(0, 0, L["zc"])).length + thick
                rq = (V(q.x, 0, q.z) - V(0, 0, L["zc"])).length
                if rq < rs:
                    d_ = V(q.x, 0, q.z - L["zc"]).normalized()
                    q = V(d_.x * rs, q.y, L["zc"] + d_.z * rs)
            ring.append(q)
        rows.append(cg.ring(ring, wfn))
    for a, b in zip(rows, rows[1:]):
        cg.bridge(a, b, reg, 0)
    cg.fan(rows[-1], apex + (apex - cen).normalized() * 0.0010, wfn, reg, 0)
    C.add(name, cg, subdiv=1)


def build_eliphaz(C):
    """Eliphaz (DESIGN §1): the tall thin one: a narrow grape robe to the ankles, long sleeves; a very long pointed
    white beard (bone beard1); a tall cream cone cap with a grape band; sandals (cap colour)."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    R = garment_rows(0.016, flare=1.05, slim=0.88, chest=0.92)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.084, sleeve_r=(0.0092, 0.0088), cuff=1.20, folds=0.0010,
                       fold_from=0.150, skirt_amount=0.45, shin=0.55)
    beard_shell(C, "beard", "beard", length=0.046, thick_c=0.0048, thick_s=0.0026)
    beard_clear(C, R, gap=0.0040, x_fall=0.034)
    pt = C.parts[-2]                                    # the beard (not its moustache): lower part on bone beard1
    chin = C.headL["chin"]
    for i, p in enumerate(pt["cage"].v):
        t = smoothstep(chin - 0.006, chin - 0.030, p.y)
        if t > 0:
            w = {b: v * (1 - t) for b, v in pt["cage"].w[i].items()}
            w["beard1"] = w.get("beard1", 0.0) + t
            pt["cage"].w[i] = w
    L = C.headL

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(0.2795, 0.2600, smoothstep(0.10, 0.42, uu))
    cone_cap(C, "cap", "cap", rim, 0.0034, V(0.0, 0.3320, L["zc"] - 0.0070))
    head_band(C, "capBand", "robe", 0.2836, 0.2652, off=0.0040, half_w=0.0046, th=0.0014)
    sandals_as(C, "cap")


def build_bildad(C):
    """Bildad (DESIGN §1): the short round one: a padded green robe with a big round belly, long sleeves; a big
    round pink turban; a dark-brown short square beard; sandals (beard colour)."""
    body(C, sleeve_hide=0.074, leg_hide=0.030)
    R = garment_rows(0.016, flare=1.12, chest=1.06, belly=2.4)
    TT = build_garment(C, "robe", "robe", R, sleeve_to=0.080, sleeve_r=(0.0106, 0.0100), cuff=1.12, folds=0.0010,
                       fold_from=0.140, skirt_amount=0.45, shin=0.55)
    beard_shell(C, "beard", "beard", length=0.0125, thick_c=0.0052, thick_s=0.0036)
    pt = C.parts[-2]; f0 = pt["post"]; chin = C.headL["chin"]
    sq = chin - 0.0105

    def square(pts, nrm):                   # flatten the point of the beard into a square bottom
        pts = f0(pts, nrm)
        return [V(p.x, max(p.y, sq + (p.y - sq) * 0.25) if p.y < sq else p.y, p.z) for p in pts]
    pt["post"] = square
    beard_clear(C, R, gap=0.0030)
    L = C.headL

    def rim(u):
        uu = u % 1.0; uu = uu if uu <= 0.5 else 1 - uu
        return lerp(0.2800, 0.2590, smoothstep(0.10, 0.42, uu))

    def thick(u, y):
        return 0.0070 + 0.0066 * smoothstep(0.278, 0.292, y) - 0.0026 * smoothstep(0.297, 0.3035, y)

    def folds(pts, nrm):
        out = []
        for p, n in zip(pts, nrm):
            a = math.atan2(p.x, p.z)
            out.append(p + n * 0.0008 * math.sin(2 * math.pi * ((p.y - 0.27) / 0.0068) - 1.4 * a))
        return out
    cap_shell(C, "turban", "turban", rim, thick, NU=36, NV=9, post=folds, top_extra=0.0)
    sandals_as(C, "beard")


def build_zophar(C):
    """Zophar (DESIGN §1): the lively young one: David's curly hair (dark auburn) and a short beard, an orange tunic
    to the knee with short sleeves, a wide red belt with hanging ends, bare shins, sandals (belt colour)."""
    body(C, fists=(), sleeve_hide=None, leg_hide=0.106)
    build_hair(C)
    TT = build_garment(C, "tunic", "tunic", list(T_DAVID), sleeve_to=0.030, folds=0.0012, skirt_amount=0.65)
    belt_band(C, TT, 0.163, 0.185, "belt")              # no hanging ends: two thin strips print as an ink knot (L54)
    beard_shell(C, "beard", "hair", length=0.0068, thick_c=0.0034, thick_s=0.0024)
    sandals_as(C, "belt")


NT_BUILDERS.update({"job": build_job, "eliphaz": build_eliphaz, "bildad": build_bildad, "zophar": build_zophar})

# ------------------------------------------------------------------ flat parts (nt's pass, this pack's tables)
_LIMBS = {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin"}


def _sand(reg):
    return {"sandalL": reg, "sandalR": reg, "sandalStrapsL": reg, "sandalStrapsR": reg}


FLAT = {
    "job": dict(_LIMBS, **_sand("mantle"), sash="sash", sashEnd="sash"),
    "eliphaz": dict(_LIMBS, **_sand("cap"), capBand="robe"),
    "bildad": dict(_LIMBS, **_sand("beard"), beard="beard"),
    "zophar": dict(_LIMBS, **_sand("belt"), belt="belt", beard="hair"),
}
FALLBACK = {("job", "sash"): "mantle", ("job", "mantle"): "robe", ("eliphaz", "cap"): "robe",
            ("bildad", "beard"): "robe", ("zophar", "belt"): "tunic", ("zophar", "hair"): "tunic"}

# ------------------------------------------------------------------ Job's blanket: its own mesh node, not printed
_one_sided_orig = one_sided_uvs
JB_BLANKET = {}


def one_sided_uvs(ch, objs):
    """Split the blanket off the joined body BEFORE the one-sided pass, so it neither hides parts of the robe from the
    sheet nor gets printed; it becomes the mesh `blanket` (Armature modifier and weights kept, parent = the rig)."""
    if ch == "job":
        bodyo = objs[0]
        ids = {i + 1 for i, (c_, part, _k) in enumerate(PIECE_TABLE) if c_ == ch and part == "blanket"}
        me = bodyo.data
        pid = [0] * len(me.polygons); me.attributes["dg_piece"].data.foreach_get("value", pid)
        for v in me.vertices: v.select = False
        for e in me.edges: e.select = False
        sel = 0
        for p in me.polygons:
            p.select = pid[p.index] in ids
            if p.select:
                sel += 1
                for vi in p.vertices: me.vertices[vi].select = True
        if sel:
            bpy.ops.object.select_all(action='DESELECT')
            bodyo.select_set(True); bpy.context.view_layer.objects.active = bodyo
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
            bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
            new = [o for o in bpy.context.selected_objects if o is not bodyo][0]
            new.name = "blanket"; new.data.name = "blanket"
            new.hide_render = True                    # not in the ID render (not printed); shown by the story
            JB_BLANKET[ch] = new
            print(f"[{ch}] blanket: {sel} faces split into mesh 'blanket' (parent {new.parent.name})")
        objs = [o for o in objs if o is not JB_BLANKET.get(ch)]
    return _one_sided_orig(ch, objs)


_nt_build_character = build_character


def jb_set_texel(region):
    """((u, v), depth px) of the deepest pixel of a SET drawing region on the sheet (assets/job/sheet/regions.*, made
    by tools/story/sheet_job.py): the blanket takes the ash heap's grey. None before the sheet exists."""
    import numpy as np
    rj = os.path.join(NT_SHEET, "regions.json"); rp = os.path.join(NT_SHEET, "regions.png")
    if not (os.path.exists(rj) and os.path.exists(rp)):
        return None
    ids = [e["id"] for e in json.load(open(rj))["ids"] if e["char"] == "set" and e["region"] == region]
    if not ids:
        return None
    im = bpy.data.images.load(rp); w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]          # row 0 = top
    bpy.data.images.remove(im)
    cur = np.isin(np.rint(px[..., 0] * 255).astype(int), ids)
    depth = 0; last = cur
    while cur.any() and depth < 60:
        last = cur; pad = np.pad(cur, 1)
        cur = cur & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
        depth += 1
    yy, xx = np.nonzero(last)
    if not len(yy):
        return None
    i = len(yy) // 2
    return ((float((xx[i] + 0.5) / w), float(1.0 - (yy[i] + 0.5) / h)), depth)


def build_character(ch):
    rig, bodyo, props, cq = _nt_build_character(ch)
    bl = JB_BLANKET.get(ch)
    if bl is not None:
        a = jb_set_texel("ash") or NT_ANCHORS.get((ch, "hair"))
        if a:
            uv = bl.data.uv_layers["UVMap"].data
            for li in range(len(uv)):
                uv[li].uv = a[0]
            print(f"[{ch}] blanket -> one texel {a}")
        else:
            print(f"[{ch}] blanket: no texel yet (run build twice)")
    return rig, bodyo, props, cq


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = os.environ.get("JB_ONLY")
if ONLY:
    CHARS = tuple(c for c in NT_CHARS if c in ONLY.split(","))
{"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()
