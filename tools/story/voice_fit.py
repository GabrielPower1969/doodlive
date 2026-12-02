#!/usr/bin/env python3
"""voice_fit: does every voice clip finish speaking before the next line starts, as the app plays it?

    python3 tools/story/voice_fit.py [--stories paul,job] [--langs ja,pt] [--model app|authored] [--list] [--json OUT]

Both directors stop the voice when the next line starts (`voice.Stop()` in Say: Story/StoryDirector.cs and
DavidGoliath/Scripts/DGDirector.cs), so speech that runs past the next line's start is cut off. Where that start is
depends on the director (read the C# again if the engines change):

  * engine "story" (every pack but David & Goliath): StoryDirector loads the timeline through StoryRetime.Load with the
    clips installed for the play's language (VoiceBank.Resolve; Cantonese falls back to the zh clip per line), so every
    line, event and shot moves by the shift of its anchor. Python twin: tools/voice/retime.py `retime()`.
  * engine "dg" (David & Goliath): DGDirector loads the timeline as authored (DGTimeline.Load, no re-timing).

--model authored ignores the re-timing (every pack as if it were played at its authored times): that is what a
comparison of clip lengths with timeline.json shows, and it is NOT what the phone plays for "story" packs.

Per line: speech end = the end of the last 10 ms frame louder than SPEECH_DB dBFS (the clips are normalised to
-16 LUFS and carry 0.06 s of padding); overrun = start + speech end - next line's start. Lines over TOL seconds are
listed. `stretch` is how much longer the play runs in that language than its authored duration (story packs only).
Exit status 0 always: this is a measurement. tools/story/check.py runs `fit()` as a WARN.
"""
import argparse, json, os, subprocess, sys, wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "voice"))
import retime as RT  # noqa: E402

LANGS = ["zh", "en", "fr", "de", "ja", "es", "pt", "yue"]   # ar has no voices (subtitles only, docs/I18N.md §4)
FALLBACK = {"yue": "zh"}                                       # VoiceBank.FallbackLang
SPEECH_DB = -40.0
TOL = 0.05
_cache = {}


def engines():
    return {s["id"]: s.get("engine", "story") for s in json.load(open(f"{ROOT}/assets/stories.json", encoding="utf-8"))["stories"]}


def samples(path):
    """Mono float samples and the rate. WAV directly (what Unity imports); MP3 through ffmpeg when the WAV is missing."""
    if path.endswith(".wav"):
        with wave.open(path) as w:
            n, rate, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(n)
        x = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float32) / (2 ** (8 * sw - 1))
        return x.reshape(-1, ch).mean(axis=1), rate
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "44100", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(out, dtype=np.int16).astype(np.float32) / 32768, 44100


def speech_end(x, rate, gain_db=0.0):
    """Seconds to the end of the last 10 ms frame louder than SPEECH_DB, after `gain_db` (a take before levelling)."""
    hop = rate // 100
    n = len(x) // hop
    if n == 0:
        return 0.0
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    loud = np.nonzero(20 * np.log10(rms) + gain_db > SPEECH_DB)[0]
    return (loud[-1] + 1) * hop / rate if len(loud) else 0.0


def clip_info(path, gain_db=0.0):
    """(clip seconds, speech end seconds) for one clip file; cached per path, mtime and gain."""
    key = (path, os.path.getmtime(path), gain_db)
    if key not in _cache:
        x, rate = samples(path)
        _cache[key] = (len(x) / rate, speech_end(x, rate, gain_db))
    return _cache[key]


def clip_path(story, lang, lid):
    for L in [lang] + ([FALLBACK[lang]] if lang in FALLBACK else []):
        for ext in (".wav", ".mp3"):
            p = f"{ROOT}/assets/{story}/audio/voice/{L}/{lid}{ext}"
            if os.path.exists(p):
                return p
    return None


def fit(story, lang, model="app", engine=None):
    """Measure one pack in one language. Returns dict(lines, over=[...], stretch, played) or None (no clips)."""
    tl = json.load(open(f"{ROOT}/assets/{story}/timeline.json", encoding="utf-8"))
    engine = engine or engines().get(story, "story")
    info = {}
    for l in tl["lines"]:
        p = clip_path(story, lang, l["id"])
        if p:
            info[l["id"]] = clip_info(p)
    if not info:
        return None
    if model == "app" and engine == "story":
        played = RT.retime(tl, lambda lid: info[lid][0] if lid in info else None)
    else:
        played = tl
    lines = sorted(played["lines"], key=lambda l: l["t"])
    over = []
    for i, l in enumerate(lines[:-1]):
        if l["id"] not in info:
            continue
        sec, speech = info[l["id"]]
        nxt = lines[i + 1]
        o = l["t"] + speech - nxt["t"]
        if o > TOL:
            over.append(dict(id=l["id"], over=round(o, 2), speech=round(speech, 2), clip=round(sec, 2),
                             slot=round(nxt["t"] - l["t"], 2), next=nxt["id"]))
    return dict(lines=len(lines), voiced=len(info), over=over, stretch=round(played["duration"] - tl["duration"], 2),
                duration=round(played["duration"], 2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stories", default="")
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--model", choices=["app", "authored"], default="app")
    ap.add_argument("--list", action="store_true", help="list every overrunning line")
    ap.add_argument("--json", default="", help="write the full result here")
    a = ap.parse_args()
    eng = engines()
    stories = [s for s in a.stories.split(",") if s] or \
        [s for s in eng if os.path.exists(f"{ROOT}/assets/{s}/timeline.json")]
    langs = [l for l in a.langs.split(",") if l]
    res, tot_n, tot_lines = {}, 0, 0
    print(f"model: {a.model}  (speech end = last 10 ms frame > {SPEECH_DB:.0f} dBFS; overrun > {TOL} s)")
    print(f"{'story':14s} {'engine':6s} " + " ".join(f"{l:>13s}" for l in langs))
    for s in stories:
        row = []
        for lang in langs:
            r = fit(s, lang, a.model, eng.get(s))
            res.setdefault(s, {})[lang] = r
            if r is None:
                row.append(f"{'-':>13s}")
                continue
            tot_n += len(r["over"]); tot_lines += r["voiced"]
            mx = max((o["over"] for o in r["over"]), default=0.0)
            cell = f"{len(r['over'])}/{mx:.1f}s" if r["over"] else "ok"
            if a.model == "app" and eng.get(s) == "story" and r["stretch"]:
                cell += f" {r['stretch']:+.0f}"
            row.append(f"{cell:>13s}")
        print(f"{s:14s} {eng.get(s, '?'):6s} " + " ".join(row))
    print(f"total: {tot_n} of {tot_lines} voiced lines overrun (cell = lines over / worst overrun"
          + ("; +N = the play runs N s longer than authored" if a.model == "app" else "") + ")")
    if a.list:
        for s, by in res.items():
            for lang, r in by.items():
                for o in (r or {}).get("over", []):
                    print(f"  {s} {lang} {o['id']}: speech {o['speech']:.2f}s in a {o['slot']:.2f}s slot, "
                          f"{o['over']:.2f}s cut by {o['next']}")
    if a.json:
        json.dump(dict(model=a.model, speechDb=SPEECH_DB, tol=TOL, result=res), open(a.json, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
