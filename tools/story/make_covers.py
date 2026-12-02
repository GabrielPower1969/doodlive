#!/usr/bin/env python3
"""Library covers: one 3:4 picture per story, cut from a real on-device demo recording (scripts/record-demo.sh).

Each cover is the frame at a chosen second, cropped to the stage (everything that is not the warm table colour,
ignoring the top bar and the subtitle card) and padded to 3:4. Output: assets/<id>/cover.png (600x800) and the copy
the app loads, unity/Assets/DoodLive/Resources/Covers/<id>.png. The choice of video and second lives in
assets/library.json ("cover": {"video": "<file in unity/Builds>", "t": 62}); the recordings themselves stay out of git.
Also writes unity/Assets/DoodLive/Resources/library.json: shelf order, titles, pinyin, blurbs, minutes and the shot
titles of each timeline (the chapter list), so the home screen needs no story loaded.
A cover entry with "render" instead of "video" is rendered offline in Blender from the pack's own assets by
tools/story/render_cover.py (2026-12-02: recorded frames looked soft and foggy on the shelf), composited over a painted
night sky or (day) the app's film-mode sky (`film_sky`: the same tokens and elevation rule as Scripts/FilmBackdrop.cs,
since 2026-12-03; before that the brown table colour left an empty brown band on top), saved at 900 x 1200.
Usage: python3 tools/story/make_covers.py [id ...]
"""
import json, math, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE = np.array([0x9C, 0x6B, 0x45], float)   # the film backdrop BEFORE 2026-12-03 (cover() finds the stage against it,
#                                               so it only works on recordings made before FilmBackdrop.cs)
W, H = 600, 800


def frame(video, t):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "f.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1", out], check=True)
        return Image.open(out).convert("RGB")


def boxed(img, box):
    """Hand-picked crop: [centre x, centre y, height] in source pixels (library.json cover.box), 3:4."""
    cx, cy, bh = box; bw = bh * W / H
    canvas = Image.new("RGB", (int(bw), int(bh)), tuple(int(v) for v in TABLE))
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    canvas.paste(img.crop((max(0, x0), max(0, y0), min(img.width, x0 + int(bw)), min(img.height, y0 + int(bh)))), (max(0, -x0), max(0, -y0)))
    return canvas.resize((W, H), Image.LANCZOS)


def cover(img, pad=0.06):
    a = np.asarray(img).astype(float); h, w, _ = a.shape
    a[: int(h * 0.11)] = TABLE; a[int(h * 0.80):] = TABLE   # UI chips / subtitles never appear on a cover
    img = Image.fromarray(a.astype(np.uint8))
    diff = np.abs(a - TABLE).sum(2) > 60
    diff[: int(h * 0.11)] = False          # top chips / chapter title
    diff[int(h * 0.80):] = False           # subtitle card, bottom chips
    ys, xs = np.nonzero(diff)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # a wide stage would leave the frame half empty: crop its sides instead (keep ~62 % of its width), centred on
    # where the picture is busiest, so the characters fill the cover
    bw, bh = (x1 - x0) * (1 + 2 * pad), (y1 - y0) * (1 + 2 * pad)
    bh = max(bh, min(bw, w) * 0.5 * H / W); bw = bh * W / H
    cx = float(np.clip(xs.mean(), x0 + bw / 2 - (x1 - x0) * pad, x1 - bw / 2 + (x1 - x0) * pad)) if bw < (x1 - x0) else (x0 + x1) / 2
    cy = min((y0 + y1) / 2, y1 + (y1 - y0) * pad - bh / 2) if bh > (y1 - y0) * (1 + 2 * pad) else (y0 + y1) / 2   # stage at the bottom
    cy = max(cy, y0 - (y1 - y0) * pad + bh / 2 - bh * 0.35)
    box = [int(cx - bw / 2), int(cy - bh / 2), int(cx + bw / 2), int(cy + bh / 2)]
    canvas = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), tuple(int(v) for v in TABLE))
    canvas.paste(img.crop((max(0, box[0]), max(0, box[1]), min(w, box[2]), min(h, box[3]))),
                 (max(0, -box[0]), max(0, -box[1])))
    return canvas.resize((W, H), Image.LANCZOS)


BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")
RW, RH = 900, 1200


HORIZON_DEG = -18.0   # FilmBackdrop.HorizonDeg: the pale band sits 18 degrees below the true horizon


def film_sky(w, h, cam):
    """The app's film-mode sky (unity Scripts/FilmBackdrop.cs, tokens film*) behind a rendered cover: each row's colour
    from its world elevation, sky blue overhead -> pale at the horizon -> warm haze below. Elevation of the centre
    column = camera pitch + atan(t), t = row offset x tan(vfov / 2); Blender's 36 mm sensor spans the long (vertical) side."""
    tok = json.load(open(os.path.join(ROOT, "tools/design/tokens.json"), encoding="utf-8"))["color"]
    top, hor, gnd = (np.array([int(tok[k][i:i + 2], 16) for i in (1, 3, 5)], float)
                     for k in ("filmSkyTop", "filmSkyHorizon", "filmGround"))
    (px, ph, pz), (lx, lh, lz) = cam["pos"], cam["look"]
    pitch = math.atan2(lh - ph, math.hypot(lx - px, lz - pz))
    th = 18.0 / cam.get("lens", 40)
    smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, t)))
    a = np.zeros((h, w, 3))
    for y in range(h):
        e = math.degrees(pitch + math.atan((1 - 2 * (y + 0.5) / h) * th)) - HORIZON_DEG
        a[y] = hor + (top - hor) * smooth(e / 40) if e >= 0 else hor + (gnd - hor) * smooth(-e / 12)
    return Image.fromarray(np.round(a).astype(np.uint8))


def rendered(sid, c):
    """Blender render (RGBA, transparent sky) over a painted sky (night: gradient + stars) or the table colour."""
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "cover.png")
        p = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                            os.path.join(ROOT, "tools/story/render_cover.py"), "--", sid, out], cwd=ROOT,
                           capture_output=True, text=True)
        if p.returncode != 0 or not os.path.exists(out):
            print(p.stdout[-3000:], p.stderr[-3000:]); raise SystemExit(f"{sid}: cover render failed")
        im = Image.open(out).convert("RGBA")
    w, h = im.size
    if c["render"].get("light") == "night":
        sky = Image.new("RGB", (w, h)); dr = ImageDraw.Draw(sky)
        top, bot = (22, 28, 70), (70, 84, 150)
        for y in range(h):
            t = y / h; dr.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
        rnd = random.Random(5)
        for _ in range(70):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h * 0.55), rnd.choice([1.5, 2, 2.5, 3.5]) * w / 1200
            dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 220))
    else:
        sky = film_sky(w, h, c["render"]["cam"])
    sky = sky.convert("RGBA"); sky.alpha_composite(im)
    return sky.convert("RGB").resize((RW, RH), Image.LANCZOS)


def main(ids):
    lib = json.load(open(os.path.join(ROOT, "assets/library.json"), encoding="utf-8"))
    reg = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "assets/stories.json"), encoding="utf-8"))["stories"]}
    entries = [s for s in lib["books"] if "cover" in s and (not ids or s["id"] in ids)]
    res = os.path.join(ROOT, "unity/Assets/DoodLive/Resources/Covers"); os.makedirs(res, exist_ok=True)
    books = []
    for b in lib["books"]:
        r = reg.get(b["id"], {}); tl_path = os.path.join(ROOT, "assets", b["id"], "timeline.json")
        shots = []
        if os.path.exists(tl_path):
            tl = json.load(open(tl_path, encoding="utf-8"))
            shots = [{"zh": sh.get("title_zh", ""), "en": sh.get("title_en", "")} for sh in tl.get("shots", [])]
        books.append({"id": b["id"], "zh": b.get("title_zh", r.get("title_zh", "")), "en": b.get("title_en", r.get("title_en", "")),
                      "pinyin": b.get("pinyin", ""), "blurbZh": b["blurb_zh"], "blurbEn": b["blurb_en"],
                      "minutes": b.get("minutes", 0), "shots": shots})
    json.dump({"books": books}, open(os.path.join(ROOT, "unity/Assets/DoodLive/Resources/library.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"library.json: {len(books)} books")
    for s in entries:
        c = s["cover"]
        if "render" in c:
            img = rendered(s["id"], c)
            dst = os.path.join(ROOT, "assets", s["id"], "cover.png")
            img.save(dst, optimize=True); img.save(os.path.join(res, s["id"] + ".png"), optimize=True)
            print(f"{s['id']}: cover rendered in Blender ({RW}x{RH}) -> {os.path.relpath(dst, ROOT)}")
            continue
        video = os.path.join(ROOT, "unity/Builds", c["video"])
        if not os.path.exists(video):
            print(f"{s['id']}: recording {c['video']} not found, keeping the existing cover"); continue
        f = frame(video, c["t"])
        img = boxed(f, c["box"]) if "box" in c else cover(f)
        dst = os.path.join(ROOT, "assets", s["id"], "cover.png"); os.makedirs(os.path.dirname(dst), exist_ok=True)
        img.save(dst, optimize=True); img.save(os.path.join(res, s["id"] + ".png"), optimize=True)
        print(f"{s['id']}: cover from {c['video']} @ {c['t']} s -> {os.path.relpath(dst, ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
