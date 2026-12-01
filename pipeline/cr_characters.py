"""In the Beginning (story pack `creation`): characters adam and eve (both printed). God is a voice only (light).
Contract: docs/creation/CONTRACT.md §2-§4; notes for Animation: docs/creation/RIG.md.

The David way (owner 2026-11-30, docs/LESSONS.md L51 / L54 / L55 / L59-L61): every person is David & Goliath's David
body (`pipeline/dg_build.py`), built at David's size with new clothes on that body, then scaled uniformly by k BEFORE
UVs.

Method (jb_characters.py's): this script runs `pipeline/nt_characters.py` (The First Christmas, which itself runs
dg_build.py) in its own namespace with literal patches applied in memory (asserted, so a change upstream fails loudly):
the pack constants (cast, k, sheet slots, palette, regions, faces, clip -> face), the sheet title, the face decal's
per-character colours (nt's draw_face with the 2026-12-02 phone-size detail pass, L59, is used as is), and the
dispatch. Everything else is nt's David-body machinery reused as is: k-scaling before UVs, the clothing helpers with
the detail pass (fold_field gathers -> flutes, the rolled hem bead, cuff bands: L60 / L61, NT_HEMS / NT_CUFFS),
strand_hair, drape, the one-sided UV pass and the FLAT + FALLBACK flat-part pass (which reads the previous build's ID
render: run `build` twice, and once more after the sheet exists, because one_sided_uvs reads
assets/creation/sheet/lineart.png). New here: the two builders.

  Adam: a young man, David's curly dark-brown hair, no beard; a knee-length leaf-green tunic with short sleeves (the
        shepherd's tunic), a brown belt; bare feet.
  Eve:  a young woman, long warm-auburn hair (strand hair on the head + a hair drape over the shoulders and down the
        back), a long pink dress with short sleeves, a leaf-green sash; bare feet.

Run from the repo root:
  python3 pipeline/cr_characters.py design      # assets/creation/design.json: characters, palette, faceDecals, sheet
  python3 pipeline/cr_characters.py faces       # docs/creation/design/faces/<ch>_<expr>.png (PIL, 512 px)
  python3 pipeline/cr_characters.py build       # Blender: GLBs, characters.blend, ID render, previews (+ compose)
  python3 pipeline/cr_characters.py compose     # work ID render -> model/id_characters_2x.*, regions_characters.json
  python3 pipeline/cr_characters.py previews    # docs/creation/design/preview_<ch>.png from the work previews
  python3 pipeline/cr_characters.py all         # design, faces, build (+ compose), previews
Work files: $CR_WORK/chars (default /tmp/creation_work/chars). One Blender at a time (CR_BLENDER_LOCK mutex dir,
shared with pipeline/cr_eden.py and cr_animate.py).
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT_PATH = os.path.join(HERE, "nt_characters.py")

# ------------------------------------------------------------------------------------------ the pack constants
# (replace nt_characters.py's block from `SID = "nativity"` to `TRIS_MAX = 40000`; the NT_* names are kept so the
# rest of nt's code runs unchanged)
CONSTANTS = r'''SID = "creation"
DG_PATH = os.path.join(HERE, "dg_build.py")
NT_ASSETS = os.path.join(ROOT, "assets", SID)
NT_MODEL = os.path.join(NT_ASSETS, "model")
NT_SHEET = os.path.join(NT_ASSETS, "sheet")
NT_WORK = os.path.join(os.environ.get("CR_WORK", "/tmp/creation_work"), "chars")
NT_DESIGN_JSON = os.path.join(NT_ASSETS, "design.json")
FACE_DIR = os.path.join(ROOT, "docs", SID, "design", "faces")
DG_DESIGN = os.path.join(ROOT, "assets/david-goliath/design.json")
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")

NT_CHARS = ("adam", "eve")
K = {"adam": 1.04, "eve": 0.97}
SLOT = {"adam": (-0.16, 0.015), "eve": (0.16, 0.015)}
PALETTE = {   # 2026-12-02 remodel to the three-views (docs/creation/design/turnaround/NOTES.md)
    "adam": {"skin": "#B97A52", "hair": "#5A3220", "tunic": "#3E9A66", "belt": "#7A5236"},
    "eve": {"skin": "#C68A60", "hair": "#5A3220", "dress": "#3E9A66", "skirt": "#7CC47F", "belt": "#7A5236",
            "flower": "#FFF6E0"},
}
REGION_NAMES = {"skin": ("皮肤", "skin"), "hair": ("头发和胡子", "hair and beard"), "tunic": ("树叶短衣", "leaf tunic"),
                "belt": ("藤蔓腰带", "vine belt"), "dress": ("深绿树叶", "dark leaves"),
                "skirt": ("浅绿树叶", "light leaves"), "flower": ("小白花", "white flower")}


def HEM_TEST(ch, hp, hy, cos):
    """nt's rolled-hem flat band (L61): below hem + 0.005. Overridden below for the leaf hems (pointed leaves)."""
    return max(c.z for c in cos) < hy * K[ch]
EXPRESSIONS = {
    "adam": ["smile", "talk", "sleep", "wow", "joy", "wonder"],
    "eve": ["smile", "talk", "wow", "joy", "love", "wonder"],
}
DEFAULT_EXPR = {"adam": "smile", "eve": "smile"}
CLIP_EXPRESSION = {
    "adam": {"idle": "smile", "walk": "smile", "talk": "talk", "sleep": "sleep", "wake": "wow", "amazed": "wonder",
             "point": "joy", "cheer": "joy", "wave": "smile", "sit": "smile"},
    "eve": {"idle": "smile", "walk": "smile", "talk": "talk", "amazed": "wonder", "wave": "smile", "cheer": "joy",
            "sit": "love"},
}
TRIS_MAX = 40000
'''

TITLE = r'''    sheet["title"].update({"hanzi": CR_TITLE["hanzi"], "pinyin": CR_TITLE["pinyin"], "english": CR_TITLE["english"],
                           "box": CR_TITLE["box"], "gap": CR_TITLE["gap"], "cy": CR_TITLE["cy"],
                           "note": CR_TITLE["note"]})
    sheet["footer"]["lines"] = ["四个黑方块要完整拍进画面 · 不要涂到黑方块上", "创世记 1-2 · Genesis 1-2"]
'''
CR_TITLE = {"hanzi": "上帝创造世界", "pinyin": "shàng dì chuàng zào shì jiè", "english": "In the Beginning",
            "box": 78, "gap": 56, "cy": 110,
            "note": "tuned by tools/story/sheet_creation.py title-search: worst NCC 0.474 (risen-A4)"}


def _between(src, start, end, new):
    a = src.find(start); b = src.find(end)
    assert a >= 0 and b > a and src.count(start) == 1 and src.count(end) == 1, \
        f"nt_characters.py changed: block {start[:40]!r} .. {end[:40]!r}"
    return src[:a] + new + src[b + len(end):]


PATCHES = [   # (old, new, expected count) applied to the nt_characters.py source before it runs here
    ('the baby lies along x (head to -x), face to +Z"', 'face to +Z"', 1),
    ('"pipeline/nt_characters.py', '"pipeline/cr_characters.py (via nt_characters.py)', None),
    ('written by pipeline/nt_stable.py', 'written by pipeline/cr_eden.py', 1),
    ('The baby is drawn lying (head to -x). gabriel is not "\n                       "printed (fixed paint).',
     'God is a voice only (not printed)."\n                       "', 1),
    ('David-body characters (pipeline/nt_characters.py via dg_build.py)',
     'David-body characters (pipeline/cr_characters.py via nt_characters.py and dg_build.py)', 1),
    # the face decal (nt's draw_face, L59 detail pass): this pack's brow / iris colours; Eve draws as a girl
    ('"magus": (236, 232, 222, 255), "baby": (122, 88, 62, 255)}[ch]',
     '"magus": (236, 232, 222, 255), "baby": (122, 88, 62, 255),\n'
     '                "adam": (52, 32, 20, 255), "eve": (60, 36, 22, 255)}[ch]', 1),
    ('"baby": (88, 66, 46)}[ch]', '"baby": (88, 66, 46), "adam": (74, 44, 26), "eve": (78, 46, 28)}[ch]', 1),
    ('girl = ch in ("mary", "baby")', 'girl = ch in ("mary", "baby", "eve")', 1),
    # the hem flat band follows a pointed leaf hem (HEM_TEST, defined with the constants, overridden below)
    ('                        if part == hp and max(me.vertices[v].co.z for v in p.vertices) < hy * K[ch]:',
     '                        if part == hp and HEM_TEST(ch, hp, hy, [me.vertices[v].co for v in p.vertices]):', 1),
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


def mode_previews():
    """docs/creation/design/preview_<ch>.png: front / 35 / 90 / 180 work previews side by side + the head close-up."""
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
    lock = os.environ.get("CR_BLENDER_LOCK", "/tmp/creation_work/blender.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    while True:
        try:
            os.mkdir(lock); break
        except FileExistsError:
            time.sleep(5)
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
            if m in ("previews", "all", "build"):
                mode_previews()
            if m == "verify":
                blender_locked("verify")
    raise SystemExit(0)


# =============================================================================================== Blender: builders
EXTRA_BONES = {"adam": FINGER_BONES, "eve": FINGER_BONES}


# ------------------------------------------------------------------ leaf garments (three-views, 2026-12-02)
# A garment of overlapping pointed leaves: the hem is cut into leaf points (tips lowest), and above it tiers of
# leaves overlap like roof tiles (each tier's lower part stands out, its top tucks under the tier above; alternate
# tiers are offset by half a leaf). Displacement on top of nt's cloth folds (build_garment's post), David space.
LEAF = {}             # (ch, part) -> dict(n, A, H, T, hem, top)


def leaf_edge(f, A):
    """height of a leaf tier's edge above its base at leaf phase f (tip at f = 0.5: 0; notch at f = 0 / 1: A)"""
    return A * (abs(((f % 1.0) - 0.5) * 2.0) ** 1.25)


def leaf_lift(L, a, k=0):
    f = a * L["n"] / (2 * math.pi) + 0.5 * k
    return leaf_edge(f, L["A"])


def leafify(C, part, n, A, H, T, top, two_tone=None, upper=None):
    """Turn the garment part `part` (built by build_garment just before) into leaves: pointed hem + overlapping tiers
    from the hem up to `top`. two_tone = (region, tiers): the faces of the lowest `tiers` tiers take `region`."""
    pt = [q for q in C.parts if q["name"] == part][0]
    cg = pt["cage"]
    hem = min(v.y for v in cg.v) + 0.0013          # the bead hangs ~1.2 mm below the hem row
    L = dict(n=n, A=A, H=H, T=T, hem=hem, top=top)
    LEAF[(C.ch, part)] = L
    f0 = pt.get("post")

    def ang(p):
        return math.atan2(p.x, p.z + 0.0005)

    def tier_of(p, a):
        k = int(max(0.0, (p.y - hem)) // H)
        for kk in (k + 1, k, k - 1):
            if kk >= 0 and p.y >= hem + kk * H + leaf_lift(L, a, kk) - 1e-9:
                return kk
        return -1

    def upper_tiles(p):
        """the bodice above the belt: two short tiers of leaves (base y0, up to y1), no hem cut"""
        y0, y1 = upper
        a = ang(p); Hu = (y1 - y0) / 2.0
        k = int((p.y - y0) // Hu)
        e0 = y0 + k * Hu + leaf_lift(L, a, k + 1) * 0.7
        if p.y < e0:
            k -= 1; e0 = y0 + k * Hu + leaf_lift(L, a, k + 1) * 0.7
        e1 = y0 + (k + 1) * Hu + leaf_lift(L, a, k + 2) * 0.7
        sv = min(1.0, max(0.0, (p.y - e0) / max(1e-6, e1 - e0)))
        d = T * 0.6 * (1.0 - sv) ** 1.6 * smoothstep(y0, y0 + 0.003, p.y) * smoothstep(y1, y1 - 0.004, p.y) * smoothstep(0.0, 0.006, p.z)
        hn = V(p.x, 0, p.z + 0.0005)
        return p + hn.normalized() * d if hn.length > 1e-9 else p

    def post(pts, nrm):
        pts = f0(pts, nrm) if f0 else pts
        out = []
        for p in pts:
            if upper and upper[0] <= p.y <= upper[1] and abs(p.x) < 0.045 and p.z > 0.0:   # front only (the back is under the hair)
                out.append(upper_tiles(p)); continue
            if abs(p.x) > 0.090 or p.y > top:              # sleeves / arms / above the leaf zone: unchanged
                out.append(p); continue
            a = ang(p)
            q = V(p.x, p.y, p.z)
            lift = leaf_lift(L, a, 0)
            fade = smoothstep(hem + 0.016, hem + 0.003, p.y)
            q.y += lift * fade                               # the pointed hem (the bead follows)
            k = tier_of(p, a)
            if k >= 1 or (k == 0 and p.y > hem + 0.003):
                e0 = hem + k * H + leaf_lift(L, a, k); e1 = hem + (k + 1) * H + leaf_lift(L, a, k + 1)
                sv = min(1.0, max(0.0, (p.y - e0) / max(1e-6, e1 - e0)))
                d = T * (1.0 - sv) ** 1.6 * smoothstep(top, top - 0.010, p.y)
                hn = V(p.x, 0, p.z + 0.0005)
                if hn.length > 1e-9:
                    q = q + hn.normalized() * d
            out.append(q)
        return out
    pt["post"] = post
    if two_tone:
        reg2, tiers = two_tone
        for i, f in enumerate(cg.f):
            if cg.pc[i] != 0:
                continue
            c = sum((cg.v[j] for j in f), V()) / len(f)
            if abs(c.x) > 0.090:
                continue
            if c.y < hem + tiers * H + leaf_lift(L, math.atan2(c.x, c.z + 0.0005), tiers):
                cg.reg[i] = reg2


def leaf_sleeves(C, part, n=6, A=0.0035):
    """Short leaf sleeves: the sleeve end cut into leaf points (the cuff band is dropped)."""
    C.parts = [q for q in C.parts if q["name"] != part + "Cuffs"]


def vine(C, part):
    """The belt as a twisted vine: a two-strand twist bulge along the band."""
    pt = [q for q in C.parts if q["name"] == part][0]
    f0 = pt.get("post")

    def post(pts, nrm):
        pts = f0(pts, nrm) if f0 else pts
        out = []
        for p, n_ in zip(pts, nrm):
            a = math.atan2(p.x, p.z)
            out.append(p + n_ * 0.0006 * math.cos(2 * (11 * a + 2 * math.pi * p.y / 0.0050)))
        return out
    pt["post"] = post


def flower(C, u=0.795, y=0.2735, out=0.0118, r=0.0070, reg="flower"):
    """Eve's small white flower above the right ear (character's right = -x): five petals, a lens-shaped disc
    facing out and forward, on the hair (one region, flat-part pass)."""
    Hd = C.head
    c = Hd.at(u, y) + Hd.normal(u, y) * out
    nz = (Hd.normal(u, y) * 0.55 + V(0, 0.10, 1.0) * 0.45).normalized()
    ax = perp(V(0, 1, 0), nz); bx = nz.cross(ax)
    wfn = C.w(["head"])
    cg = Cage()
    pts = []
    for j in range(20):
        t = 2 * math.pi * j / 20
        rr = r * (0.62 + 0.38 * abs(math.cos(2.5 * t)))
        pts.append(c + ax * (rr * math.cos(t)) + bx * (rr * math.sin(t)))
    ring = cg.ring(pts, wfn)
    cg.fan(ring, c + nz * 0.0016, wfn, reg, 0)
    cg.fan(list(reversed(ring)), c - nz * 0.0010, wfn, reg, 0)
    C.add("flower", cg, subdiv=1)


def build_adam(C):
    """Adam (three-views 2026-12-02): warm brown skin, short dark wavy hair (David's curls) and a short neat beard; a
    knee-length tunic of overlapping pointed green leaves (the shepherd's tunic rows + folds, then leafify), short
    leaf sleeves, a twisted vine belt; barefoot (legs and feet are skin)."""
    body(C, sleeve_hide=None, leg_hide=0.106)
    build_hair(C)
    beard_shell(C, "beard", "hair", length=0.0042, thick_c=0.0036, thick_s=0.0026)
    pt = C.parts[-2]; f0 = pt["post"]; chin = C.headL["chin"]
    sq = chin - 0.0046

    def neat(pts, nrm):                     # a short neat beard: round the point off into a soft square bottom
        pts = f0(pts, nrm)
        return [V(p.x, max(p.y, sq + (p.y - sq) * 0.25) if p.y < sq else p.y, p.z) for p in pts]
    pt["post"] = neat
    TT = build_garment(C, "tunic", "tunic", list(T_DAVID), sleeve_to=0.0225, folds=0.0020, belt_lo=0.171,
                       skirt_amount=0.65, seed=23)
    leafify(C, "tunic", n=12, A=0.0095, H=0.0220, T=0.0042, top=0.168, upper=(0.184, 0.214))
    belt_band(C, TT, 0.171, 0.181, "belt")
    vine(C, "belt")


def build_eve(C):
    """Eve (three-views 2026-12-02): warm brown skin, long wavy dark-brown hair to the waist (locks on the head, a
    hair drape over the shoulders and down the back), a small white flower above the right ear; an ankle-length dress
    of overlapping leaves in two greens (dark upper tiers `dress`, light lower tiers `skirt`), short leaf sleeves, a
    vine belt; barefoot."""
    body(C, sleeve_hide=None, leg_hide=0.030)
    drop_ears(C)                                    # under the long hair (they poked through it at the sides)
    strand_hair(C, front=0.0050, temple=0.0012, cull_back=False)
    R = garment_rows(0.018, flare=1.10, slim=0.94, chest=0.97)
    TT = build_garment(C, "dress", "dress", R, sleeve_to=0.0225, folds=0.0032, belt_lo=0.171, skirt_amount=0.45,
                       shin=0.55, seed=29)
    leafify(C, "dress", n=14, A=0.0105, H=0.0255, T=0.0044, top=0.168, two_tone=("skirt", 3), upper=(0.184, 0.212))
    # the hem band and the hem bead are in the light lower leaves: their flat texel is `skirt`, not `dress`
    NT_HEMS[C.ch] = [(n_, ("skirt" if n_ == "dress" else r_), y_) for n_, r_, y_ in NT_HEMS.get(C.ch, [])]
    belt_band(C, TT, 0.171, 0.181, "belt", name="belt")
    vine(C, "belt")
    # the long hair: an open drape round the back from the temples, outside the hair shell, onto the shoulders and
    # down the back to the waist (above the belt); the front sides a little longer (locks framing the face)
    bot = [(0.15, 0.200), (0.20, 0.200), (0.25, 0.206), (0.31, 0.190), (0.40, 0.180), (0.50, 0.177)]
    drape(C, "hairLong", "hair", 0.150, 0.850, TT, 0.2840,
          lambda u: table(bot, u if u <= 0.5 else 1 - u)[0], off_head=0.0064, off_body=0.0026, NU=40, NV=18,
          folds=0.0020, edge_roll=0.0004, seed=31, wrap=0.0, off_face=0.0040,
          sag=lambda u: table([(0.15, 0.0030), (0.25, 0.0010), (0.50, 0.0030)], u if u <= 0.5 else 1 - u)[0])
    C.parts[-1]["piece_as"] = "hair"
    hl = C.parts[-1]; f0 = hl.get("post")

    def waves(pts, nrm):                    # long wavy hair (three-views): soft waves running down the locks
        pts = f0(pts, nrm) if f0 else pts
        out = []
        for p, n_ in zip(pts, nrm):
            a = math.atan2(p.x, p.z - C.headL["zc"])
            w = math.sin(2 * math.pi * (0.262 - p.y) / 0.0140 + 5.0 * a) * smoothstep(0.262, 0.240, p.y)
            out.append(p + n_ * 0.0012 * (0.5 + 0.5 * w))       # outward only (no dress poking through)
        return out
    hl["post"] = waves
    flower(C)


NT_BUILDERS.update({"adam": build_adam, "eve": build_eve})

# ------------------------------------------------------------------ flat parts (nt's pass, this pack's tables)
_LIMBS = {"armL": "skin", "armR": "skin", "earL": "skin", "earR": "skin", "legL": "skin", "legR": "skin"}
FLAT = {
    "adam": dict(_LIMBS, belt="belt"),
    "eve": dict(_LIMBS, belt="belt", flower="flower"),
}
FALLBACK = {("adam", "belt"): "tunic", ("eve", "belt"): "dress", ("eve", "hair"): "dress",
            ("eve", "flower"): "skirt"}


def HEM_TEST(ch, hp, hy, cos):
    """The flat hem band of a leaf hem follows the leaf points (hem + 0.005 + the lift at that angle)."""
    L = LEAF.get((ch, hp))
    k = K[ch]
    if not L:
        return max(c.z for c in cos) < hy * k
    for c in cos:
        a = math.atan2(c.x, -c.y + 0.0005 * k)
        if c.z >= (hy + leaf_lift(L, a, 0)) * k:
            return False
    return True


argv_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = os.environ.get("CR_ONLY")
if ONLY:
    CHARS = tuple(c for c in NT_CHARS if c in ONLY.split(","))
{"build": mode_build, "uvcheck": mode_uvcheck, "verify": mode_verify}[argv_[0] if argv_ else "build"]()
