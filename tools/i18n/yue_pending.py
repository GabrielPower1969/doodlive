#!/usr/bin/env python3
"""Fold the Cantonese of packs that were still being built (tools/i18n/yue-pending.json) into tools/i18n/staging/yue.json.

    python3 tools/i18n/yue_pending.py [--stories peter,babel]

Run after tools/story/merge_packs.py has merged the pack, then tools/i18n/merge.py, tools/make_fonts.py and
`menv python tools/story/voice_yue.py --stories <id>` (docs/I18N.md §6). A line or chapter whose Mandarin in the pack's
timeline differs from the Mandarin it was translated from is reported and left out: the app shows and plays the zh
text for it until someone translates it again (edit staging/yue.json directly).
"""
import argparse, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PEND, STG = f"{ROOT}/tools/i18n/yue-pending.json", f"{ROOT}/tools/i18n/staging/yue.json"

ap = argparse.ArgumentParser()
ap.add_argument("--stories", default="")
a = ap.parse_args()
pend, stg = json.load(open(PEND, encoding="utf-8")), json.load(open(STG, encoding="utf-8"))
for sid, p in pend["stories"].items():
    if a.stories and sid not in a.stories.split(","):
        continue
    tlp = f"{ROOT}/assets/{sid}/timeline.json"
    if not os.path.exists(tlp):
        print(f"{sid}: no timeline yet, skipped"); continue
    tl = json.load(open(tlp, encoding="utf-8"))
    now = {**{s["id"]: s.get("title_zh", "") for s in tl.get("shots", [])}, **{l["id"]: l.get("zh", "") for l in tl["lines"]}}
    st = stg["stories"].setdefault(sid, {})
    kept, stale, missing = 0, [], [i for i in now if i not in p["shots"] and i not in p["lines"]]
    for kind in ("shots", "lines"):
        for i, t in p[kind].items():
            if i not in now or now[i] != p["zh"].get(i):
                stale.append(i); continue
            st.setdefault(kind, {})[i] = t; kept += 1
    man_p = f"{ROOT}/assets/{sid}/manifest.json"                # title and blurb come from the pack's manifest
    man = json.load(open(man_p, encoding="utf-8")) if os.path.exists(man_p) else {}
    for kind, zh_now in (("title", man.get("registry", {}).get("title_zh")), ("blurb", man.get("library", {}).get("blurb_zh"))):
        if p.get(kind) and zh_now and zh_now == p["zh"].get("_" + kind):
            st[kind] = p[kind]; kept += 1
        elif p.get(kind):
            stale.append(kind)
    json.dump(stg, open(STG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{sid}: {kept} kept" + (f", changed since translation (left out): {', '.join(stale)}" if stale else "")
          + (f", never translated: {', '.join(missing)}" if missing else ""))
print("next: python3 tools/i18n/merge.py && python3 tools/gen_i18n.py && python3 tools/make_fonts.py && "
      "menv python tools/story/voice_yue.py --stories <ids>")
