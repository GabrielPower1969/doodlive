"""Join one character's tiles into a labelled strip; then stack strips per story."""
import sys, glob, os, json
from PIL import Image, ImageDraw
R, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
import os as _os
order = _os.environ.get("STRIP_ORDER", "page_000,page_035,page_090,page_145,page_180,clay_035").split(",")
names = {"page_000": "front", "page_035": "3/4", "page_090": "side", "page_145": "back 3/4", "page_180": "back", "clay_035": "clay"}
stories = {}
for j in sorted(glob.glob(f"{R}/*.json")):
    d = json.load(open(j)); stories.setdefault(d["story"], []).append(d)
for s, chars in stories.items():
    strips = []
    for d in chars:
        tiles = [Image.open(f"{R}/{s}__{d['char']}__{k}.png").convert("RGB") for k in order]
        w, h = tiles[0].size
        strip = Image.new("RGB", (w * len(tiles), h + 22), "white"); dr = ImageDraw.Draw(strip)
        for i, t in enumerate(tiles):
            strip.paste(t, (i * w, 22)); dr.text((i * w + 6, 5), f"{s} / {d['char']} · {names[order[i]]}", fill="black")
        strips.append(strip)
    sheet = Image.new("RGB", (strips[0].width, sum(x.height for x in strips)), "white")
    y = 0
    for x in strips:
        sheet.paste(x, (0, y)); y += x.height
    sheet.save(f"{OUT}/{s}.jpg", quality=86)
    print(s, sheet.size)
