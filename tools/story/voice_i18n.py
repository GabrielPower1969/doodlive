#!/usr/bin/env python3
"""Voice lines for the extra story languages (fr de ja es pt) with Qwen3-TTS VoiceDesign, run locally.

    python3 tools/story/voice_i18n.py [--stories esther,ruth] [--langs fr,de] [--takes 3] [--force] [--progress FILE]

Reads the translated lines from assets/<id>/i18n.json (written by tools/i18n/merge.py) and the voices from
tools/story/voice_i18n.json. Writes assets/<id>/audio/voice/<lang>/<line>.wav + .mp3 (same contract as voice.py:
44.1 kHz mono, -16 LUFS, true peak <= -1.5 dBTP) and assets/<id>/audio/voice/report-<lang>.json.

Each line: up to --takes takes (different seeds). A take is checked by transcribing it locally (mlx-whisper) and by its
length against the English clip; the first take that passes is kept, otherwise the one with the fewest wrong words.
A line already done with the same text and voice is skipped (sources-<lang>.json), so the script can be stopped and
re-run at any time. Arabic is not handled: Qwen3-TTS has no Arabic, the app shows Arabic subtitles only.

Slots (docs/I18N.md §7). The voice stops when the next line starts. Story packs (engine "story") never cut a voice:
StoryDirector re-times the play to the installed clips (StoryRetime), so their lines have no slot. David & Goliath
(engine "dg") plays its authored times, so there a line's speech must end GAP s before the next line: the first take
that passes AND fits with at most SOFT_TEMPO speed-up is kept (sped up that little); otherwise the passing take that
needs the least speed-up (atempo, pitch kept, at most MAX_TEMPO), trying up to --fit-takes seeds before giving up.
`slot`, `tempo` and `over` go into report-<lang>.json. A finished line that overruns its slot is redone on the next
run (once per slot value). tools/story/voice_fit.py measures every pack the way the app plays it.
"""
import argparse, hashlib, json, os, re, shutil, sys, tempfile, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
VENV = os.path.join(ROOT, ".venv-voice/bin/python")
try:
    import mlx_audio  # noqa: F401
except ImportError:
    if os.path.exists(VENV) and os.path.realpath(VENV) != os.path.realpath(sys.executable):
        os.execv(VENV, [VENV, os.path.abspath(__file__), *sys.argv[1:]])
    sys.exit("mlx-audio not found: use the repo's .venv-voice")

sys.path.insert(0, HERE)
import voice as V          # noqa: E402  (audio helpers, FX chains, Qwen loader, whisper)
import tts_lock           # noqa: E402
import voice_fit as FIT   # noqa: E402  (speech end of a clip; which engine plays which pack)

CFG = json.load(open(os.path.join(HERE, "voice_i18n.json"), encoding="utf-8"))
CROWDS = {"crowd", "people", "friends", "servants", "reapers"}
ACCENT_RE = re.compile(r"\s*(Clear\s+)?(clear\s+)?[Ss]tandard (American|British) English\.?|\s*Standard American English[^.]*\.|\s*普通话标准。?")
OK_ERR = {"ja": 0.6}        # whisper writes kana as kanji and back: the character rate is noisy for Japanese
OK_ERR_DEFAULT = 0.22
MAX_TEMPO = 1.25            # fastest pitch-preserving speed-up (ffmpeg atempo) used to fit a slot
SOFT_TEMPO = 1.10           # a take that fits with this little speed-up is kept (no new seeds: same performance)
GAP = 0.15                  # a line's speech ends at least this long before the next line starts (engine "dg")
ENGINES = FIT.engines()


def slot_of(story, tl, line):
    """Seconds the speech may last before the next line stops it, or None when the play is re-timed to the clips
    (engine "story": StoryDirector loads the timeline through StoryRetime, so a longer clip moves the next line)."""
    if ENGINES.get(story, "story") != "dg":
        return None
    later = [l["t"] for l in tl["lines"] if l["t"] > line["t"]]
    return round(min(later) - line["t"] - GAP, 2) if later else None


def stories_in_order():
    ids = [s["id"] for s in sorted(json.load(open(f"{ROOT}/assets/stories.json", encoding="utf-8"))["stories"],
                                   key=lambda s: s.get("order", 99))]
    return [i for i in ids if os.path.exists(f"{ROOT}/assets/{i}/timeline.json")]


def role_voice(story, role):
    """(design, fx) for a role: story override, then the English cast's design, then the shared defaults."""
    over = CFG["stories"].get(story, {}).get(role)
    if over:
        return over["design"], over.get("fx", "plain")
    cast_p = f"{HERE}/cast_{story}.json"
    if os.path.exists(cast_p):
        en = json.load(open(cast_p, encoding="utf-8"))["cast"].get("en", {}).get(role, {})
        if en.get("design"):
            return ACCENT_RE.sub("", en["design"]).strip(), en.get("fx", "plain") if en.get("fx") in V.FX else "plain"
    if role in CFG["roles"]:
        r = CFG["roles"][role]
        return r["design"], r.get("fx", "plain")
    if role in CROWDS or story == "david-goliath" and role == "soldiers":
        r = CFG["roles"]["_crowd"]
        return r["design"], r["fx"]
    sys.exit(f"{story}: no voice for role {role!r}; add it to tools/story/voice_i18n.json")


def words(s, lang):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    if lang == "ja":
        return re.findall(r"[぀-ヿ一-鿿]", s)
    return re.findall(r"[^\W\d_]+", s)


def err_rate(ref, hyp, lang):
    r, h = words(ref, lang), words(hyp, lang)
    return V._edit(r, h) / max(1, len(r))


def transcribe(wav, lang):
    import mlx_whisper
    r = mlx_whisper.transcribe(wav, path_or_hf_repo=V.WHISPER, language=lang, condition_on_previous_text=False, verbose=None)
    return r["text"].strip()


def en_sec(story, lid):
    p = f"{ROOT}/assets/{story}/audio/voice/en/{lid}.wav"
    return V.duration(p) if os.path.exists(p) else None


def shape(raw, fx, out, tempo=1.0):
    """Trim, the role's FX chain, padding; atempo first, so an FX tail (offstage echo) is not sped up.
    Returns (seconds, speech end), the speech end measured at the level the clip will have after V.normalise."""
    speed = f"atempo={tempo:.3f}," if tempo > 1.0 else ""
    V.ffmpeg("-i", raw, "-af", f"{speed}{V.TRIM},{V.FX.get(fx, V.FX['plain'])},{V.PAD}", "-ac", "1", out)
    return V.duration(out), FIT.clip_info(out, round(V.LUFS_TTS - V.loudness(out)[0], 1))[1]


def render(story, line, lang, text, design, fx, takes, tmp, slot=None, fit_takes=0):
    accent = CFG["accent"][lang]
    note = (line.get("dir") or "").strip()
    instruct = f"{design} {accent}" + (f" This line: {note}" if note else "")
    ref_sec = en_sec(story, line["id"])
    ok_err = OK_ERR.get(lang, OK_ERR_DEFAULT)
    cands, limit, k = [], takes, 0
    while k < limit:
        key = hashlib.sha1(json.dumps([V.QWEN_DESIGN, instruct, lang, text, k]).encode()).hexdigest()[:16]
        raw = os.path.join(V.TAKE_CACHE, f"qwen_i18n_{key}.wav")
        if not os.path.exists(raw):
            os.makedirs(V.TAKE_CACHE, exist_ok=True)
            V.tts_qwen(text, None, instruct, lang, raw + ".tmp.wav", seed=k, model=V.QWEN_DESIGN)
            os.replace(raw + ".tmp.wav", raw)
        shaped = os.path.join(tmp, f"{lang}_{line['id']}_t{k}.wav")
        sec, speech = shape(raw, fx, shaped)
        hyp = transcribe(shaped, lang)
        e = err_rate(text, hyp, lang)
        too_long = ref_sec is not None and sec > 2.2 * ref_sec + 2.0      # a runaway take (babbling, repeats)
        need = speech / slot if slot else 1.0                              # speed-up this take needs to fit its slot
        cand = dict(take=k, sec=round(sec, 2), err=round(e, 3), asr=hyp, file=shaped, raw=raw, tooLong=too_long,
                    score=e + (1.0 if too_long else 0.0), ok=e <= ok_err and not too_long, need=need)
        cands.append(cand)
        print(f"   {lang} {line['id']} take {k}: err {e:.2f} {sec:.1f}s" + (" TOO LONG" if too_long else "")
              + (f" speech {speech:.2f}/{slot:.2f}s" if slot else "") + f"  {hyp[:70]}")
        if cand["ok"] and need <= SOFT_TEMPO:
            break
        k += 1
        pool = [c for c in cands if c["ok"]] or cands
        if k == limit and slot and limit < fit_takes and not any(c["need"] <= MAX_TEMPO for c in pool):
            limit = fit_takes                  # no take fits even at the speed-up cap: try more seeds
    passing = [c for c in cands if c["ok"]]
    best = min(passing, key=lambda c: (max(SOFT_TEMPO, c["need"]), c["score"])) if passing else \
        min(cands, key=lambda c: (c["score"], max(SOFT_TEMPO, c["need"])))     # ties: the earliest take
    best["tempo"] = 1.0
    if slot and best["need"] > 1.0:
        tempo = min(MAX_TEMPO, best["need"] * 1.02)
        fast = os.path.join(tmp, f"{lang}_{line['id']}_t{best['take']}_x{tempo:.2f}.wav")
        sec, speech = shape(best["raw"], fx, fast, tempo)
        hyp = transcribe(fast, lang)
        e = err_rate(text, hyp, lang)
        print(f"   {lang} {line['id']} take {best['take']} x{tempo:.2f}: err {e:.2f} speech {speech:.2f}/{slot:.2f}s  {hyp[:70]}")
        best.update(file=fast, sec=round(sec, 2), err=round(e, 3), asr=hyp, tempo=round(tempo, 3), need=speech / slot)
    if slot:
        best["slot"] = slot
        best["over"] = round(max(0.0, (best["need"] - 1.0) * slot), 2)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", default="")
    ap.add_argument("--langs", default=",".join(CFG["langs"]))
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--max-try", type=int, default=0, help="stop after this many takes (0 = --takes); not part of the "
                    "line's signature, so lowering it to save time does not redo finished lines")
    ap.add_argument("--fit-takes", type=int, default=8, help="seeds to try for a line that does not fit its slot even "
                    "at the MAX_TEMPO speed-up (engine \"dg\" only)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--progress", default="")
    a = ap.parse_args()
    stories = [s for s in a.stories.split(",") if s] or stories_in_order()
    langs = [l for l in a.langs.split(",") if l in CFG["langs"]]
    total = sum(len(json.load(open(f"{ROOT}/assets/{s}/timeline.json", encoding="utf-8"))["lines"]) for s in stories) * len(langs)
    done = 0
    t0 = time.time()

    def progress(state, current=""):
        if not a.progress:
            return
        json.dump({"state": state, "done": done, "total": total, "current": current, "elapsed": round(time.time() - t0),
                   "updated": time.strftime("%Y-%m-%d %H:%M:%S")}, open(a.progress, "w"), ensure_ascii=False)

    for story in stories:
        tl = json.load(open(f"{ROOT}/assets/{story}/timeline.json", encoding="utf-8"))
        tr_p = f"{ROOT}/assets/{story}/i18n.json"
        if not os.path.exists(tr_p):
            print(f"{story}: no i18n.json yet, skipped"); done += len(tl["lines"]) * len(langs); continue
        tr = json.load(open(tr_p, encoding="utf-8"))
        for lang in langs:
            out = f"{ROOT}/assets/{story}/audio/voice/{lang}"
            os.makedirs(out, exist_ok=True)
            src_p = f"{ROOT}/assets/{story}/audio/voice/sources-{lang}.json"
            rep_p = f"{ROOT}/assets/{story}/audio/voice/report-{lang}.json"
            sources = json.load(open(src_p)) if os.path.exists(src_p) else {}
            report = json.load(open(rep_p)) if os.path.exists(rep_p) else {}
            cast_p = f"{HERE}/cast_{story}.json"
            cast_lines = json.load(open(cast_p, encoding="utf-8")).get("lines", {}) if os.path.exists(cast_p) else {}
            with tts_lock.held(f"voice_i18n {story} {lang}"), tempfile.TemporaryDirectory() as tmp:
                for line in tl["lines"]:
                    lid = line["id"]
                    text = tr.get("lines", {}).get(lid, {}).get(lang, "").strip()
                    done += 1
                    if any(isinstance(v, dict) and v.get("speakLang") for v in cast_lines.get(lid, {}).values()):
                        en = f"{ROOT}/assets/{story}/audio/voice/en/{lid}"   # spoken in another language in every track
                        if os.path.exists(en + ".wav"):
                            for ext in ("wav", "mp3"):
                                if os.path.exists(f"{en}.{ext}"):
                                    shutil.copyfile(f"{en}.{ext}", f"{out}/{lid}.{ext}")
                            if not os.path.exists(f"{out}/{lid}.mp3"):
                                V.ffmpeg("-i", f"{en}.wav", "-ac", "1", "-b:a", "96k", f"{out}/{lid}.mp3")
                            sources[lid] = {"sig": "speakLang", "source": "copy:en (speakLang)"}
                            report[lid] = dict(take=0, sec=round(V.duration(f"{out}/{lid}.wav"), 2), err=0.0, asr="",
                                               tooLong=False, text=text, source="copy:en (speakLang)")
                            json.dump(sources, open(src_p, "w"), ensure_ascii=False, indent=1)
                            json.dump(report, open(rep_p, "w"), ensure_ascii=False, indent=1)
                        else:
                            print(f"   {lang} {lid}: speakLang line without an en clip yet, skipped")
                        continue
                    if not text:
                        print(f"   {lang} {lid}: no translation, skipped"); continue
                    role = line.get("voice") or line.get("who") or "narrator"
                    design, fx = role_voice(story, role)
                    sig = hashlib.sha1(json.dumps([text, design, fx, a.takes]).encode()).hexdigest()[:12]
                    wav, mp3 = f"{out}/{lid}.wav", f"{out}/{lid}.mp3"
                    slot = slot_of(story, tl, line)
                    if not a.force and sources.get(lid, {}).get("sig") == sig and os.path.exists(wav) and not (
                            slot and sources[lid].get("fitSlot") != slot and FIT.clip_info(wav)[1] > slot):
                        continue                   # done; or overrunning but already fitted to this slot as well as it goes
                    progress("running", f"{story} {lang} {lid}")
                    best = render(story, line, lang, text, design, fx, min(a.takes, a.max_try or a.takes), tmp, slot,
                                  a.fit_takes)
                    V.normalise(best["file"], wav, mp3, "expressive")
                    sources[lid] = {"sig": sig, "source": f"tts:qwen_design:{role}", "take": best["take"]}
                    report[lid] = {k: best[k] for k in ("take", "sec", "err", "asr", "tooLong")}
                    if slot:
                        best["over"] = round(max(0.0, FIT.clip_info(wav)[1] - slot), 2)   # the levelled clip, measured
                        sources[lid].update(fitSlot=slot, tempo=best["tempo"])
                        report[lid].update({k: best[k] for k in ("slot", "tempo", "over")})
                    report[lid]["text"] = text
                    json.dump(sources, open(src_p, "w"), ensure_ascii=False, indent=1)
                    json.dump(report, open(rep_p, "w"), ensure_ascii=False, indent=1)
            bad = [k for k, v in report.items() if v["err"] > OK_ERR.get(lang, OK_ERR_DEFAULT) or v["tooLong"]
                   or v.get("over", 0) > 0]
            print(f"== {story} {lang}: {len(report)} lines, {len(bad)} to listen to: {', '.join(bad)}")
            progress("running", f"{story} {lang} done")
    progress("finished")


if __name__ == "__main__":
    main()
