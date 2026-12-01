#!/usr/bin/env python3
"""Every character the app shows must be in the face that draws it (a missing one falls back to a system font and
looks foreign, or shows as a box). Reads tools/i18n/strings.json, assets/library.json, assets/*/i18n.json and
assets/*/timeline.json against unity/Assets/DoodLive/Resources/Fonts. Exit 1 when a character is missing."""
import glob, json, os, sys
from fontTools.ttLib import TTFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = f"{ROOT}/unity/Assets/DoodLive/Resources/Fonts/"
cmap = lambda n: set(TTFont(F + n + ".ttf").getBestCmap())
FACE = {"zh": "LXGWWenKai-Medium", "ja": "NotoSansJP-Bold", "ar": "NotoSansArabic-Bold", "yue": "NotoSansHK-Bold"}   # FontOf() in ARColoringController.UI.cs
LATIN = "EBGaramond-SemiBold"
SYMBOLS = "▶⚔\ufe0f"   # drawn by the system's symbol and emoji fonts on purpose
text = {}
def add(lang, s):
    if isinstance(s, str): text.setdefault(lang, set()).update(s)
strings = json.load(open(f"{ROOT}/tools/i18n/strings.json", encoding="utf-8"))
for k, v in strings.items():
    if not k.startswith("_"):
        for lang, s in v.items(): add(lang, s)
for b in json.load(open(f"{ROOT}/assets/library.json", encoding="utf-8"))["books"]:
    for k in ("title_zh", "blurb_zh"): add("zh", b.get(k))
    for k in ("title_en", "blurb_en", "pinyin"): add("en", b.get(k))
for p in glob.glob(f"{ROOT}/assets/*/i18n.json"):
    d = json.load(open(p, encoding="utf-8"))
    for part in ("title", "blurb"):
        for lang, s in d.get(part, {}).items(): add(lang, s)
    for kind in ("shots", "lines"):
        for m in d.get(kind, {}).values():
            for lang, s in m.items(): add(lang, s)
for p in glob.glob(f"{ROOT}/assets/*/timeline.json"):
    tl = json.load(open(p, encoding="utf-8"))
    for x in tl.get("lines", []) + tl.get("shots", []):
        for k in ("zh", "title_zh"): add("zh", x.get(k))
        for k in ("en", "title_en"): add("en", x.get(k))
bad = 0
for lang in sorted(text):
    face = FACE.get(lang, LATIN); have = cmap(face)
    # Arabic is shaped into presentation forms at run time (ArabicText.cs); the base letters only need those forms
    miss = sorted(c for c in text[lang] if ord(c) > 0x20 and c not in SYMBOLS and ord(c) not in have and not (lang == "ar" and 0x600 <= ord(c) <= 0x6FF))
    print(f"{lang:4} {len(text[lang]):5} characters in {face:22} {'ok' if not miss else 'MISSING ' + ''.join(miss)}")
    bad += len(miss)
name = set("OneStoryAlive") - {chr(c) for c in cmap("Cinzel-Bold")}
print(f"name OneStoryAlive in Cinzel-Bold        {'ok' if not name else 'MISSING ' + ''.join(sorted(name))}")
sys.exit(1 if bad or name else 0)
