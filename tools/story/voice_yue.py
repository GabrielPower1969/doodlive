#!/usr/bin/env python3
"""Cantonese (yue) voice lines for every story pack, with Microsoft Edge neural voices (edge-tts).

    menv python tools/story/voice_yue.py [--stories esther,ruth] [--force] [--jobs 6] [--no-asr]

Why not Qwen3-TTS like fr/de/ja/es/pt (voice_i18n.py): it reads Cantonese characters in Mandarin (tested 2026-11-29).
The zh-HK Edge voices speak real Cantonese. The line text is sent to Microsoft's TTS service: accepted for these
public Bible-story lines, never use this for anything private (docs/I18N.md §6).

Reads the Cantonese lines from assets/<id>/i18n.json (written by tools/i18n/merge.py from tools/i18n/staging/yue.json)
and the casting from tools/story/voice_yue.json. Writes assets/<id>/audio/voice/yue/<line>.wav + .mp3 (same contract as
voice.py / voice_i18n.py: 44.1 kHz mono s16, the "expressive" chain to -16 LUFS, true peak <= -1.5 dBTP; the MP3 is
committed, the WAV is git-ignored and rebuilt by tools/story/voice_wavs.sh), sources-yue.json (signature per line, so
a re-run skips finished lines) and report-yue.json.

Checks per line, written to report-yue.json:
  slot   the line's time slot in the play (timeline maxSec, else the Mandarin clip). A take longer than the slot is
         re-spoken faster (edge rate, up to +35 %); `over` is what still overruns.
  sim    character similarity between the text and a local mlx-whisper transcription (language="yue", the whisper
         model of voice.py). Lines below SIM_OK, or overrunning by more than OVER_OK s, are `flag`ged: listen to them.
"""
import argparse, asyncio, concurrent.futures as cf, hashlib, json, os, re, shutil, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MENV_PY = os.path.expanduser("~/media-env/py/bin/python")
try:
    import edge_tts, mlx_whisper  # noqa: F401
except ImportError:
    if os.path.exists(MENV_PY) and os.path.realpath(MENV_PY) != os.path.realpath(sys.executable):
        os.execv(MENV_PY, [MENV_PY, os.path.abspath(__file__), *sys.argv[1:]])
    sys.exit("edge_tts / mlx_whisper not found: run with `menv python` (shared env ~/media-env)")

sys.path.insert(0, HERE)
import voice as V  # noqa: E402  (ffmpeg, duration, FX chains, normalise, edge engine, whisper model, edit distance)

CFG = json.load(open(os.path.join(HERE, "voice_yue.json"), encoding="utf-8"))
ALGO = 1                 # bump to redo every line after changing how lines are rendered
MAX_RATE = 35            # fastest edge rate (%) used to fit a slot
FIT = 1.03               # a take may be 3 % longer than its slot before it is re-spoken faster
SIM_OK = 0.6             # character similarity (after the normalisation in chars()) below this: flag
OVER_OK = 0.4            # seconds over the slot that still play fine (the next line usually starts later)


def stories_in_order():
    ids = [s["id"] for s in sorted(json.load(open(f"{ROOT}/assets/stories.json", encoding="utf-8"))["stories"],
                                   key=lambda s: s.get("order", 99))]
    return [i for i in ids if os.path.exists(f"{ROOT}/assets/{i}/timeline.json")]


def role_cfg(story, role):
    r = CFG["stories"].get(story, {}).get(role) or CFG["roles"].get(role) or \
        (CFG["roles"]["_crowd"] if role in CFG["crowds"] else CFG["roles"]["_man"])
    return dict(voice=CFG["voices"][r["voice"]], rate=r["rate"], pitch=r["pitch"], fx=r.get("fx", "plain"))


def pct(rate):
    return int(rate.rstrip("%"))


def raw_take(text, voice, rate, pitch):
    """The Edge take (MP3), cached by text and voice settings in voice.py's take cache."""
    key = hashlib.sha1(json.dumps(["edge-yue", text, voice, rate, pitch]).encode()).hexdigest()[:16]
    p = os.path.join(V.TAKE_CACHE, f"edge_yue_{key}.mp3")
    if not os.path.exists(p):
        os.makedirs(V.TAKE_CACHE, exist_ok=True)
        tmp = f"{p}.{os.getpid()}.{threading.get_ident()}.tmp.mp3"
        edge(text, voice, rate, pitch, tmp)
        os.replace(tmp, p)
    return p


def edge(text, voice, rate, pitch, out, tries=10, timeout=45):
    """voice.py's tts_edge with a timeout: a stalled websocket once hung three runs for minutes (2026-11-30)."""
    async def go():
        await asyncio.wait_for(edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out), timeout)
    err = "?"
    for k in range(tries):
        try:
            asyncio.run(go())
            if os.path.getsize(out) > 1000:
                return
            err = "empty media"
        except Exception as e:                      # timeout, no audio, throttling: wait a little and try again
            err = repr(e)
        time.sleep(min(30, 2 + 4 * k))            # rides out a short network or DNS drop (2026-11-30)
    sys.exit(f"edge-tts failed for {voice}: {text!r}: {err}")


def shape(raw, fx, out):
    V.ffmpeg("-i", raw, "-af", f"aresample=44100,{V.TRIM},{V.FX.get(fx, V.FX['plain'])},{V.PAD}", "-ac", "1", out)
    return V.duration(out)


CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿\U00020000-\U0002FFFF]")
# Whisper (language="yue") writes what it hears as standard written Chinese, mostly Simplified: 嘅 -> 的, 喺 -> 在,
# 佢 -> 他 (measured 2026-11-30). So both sides go to Simplified (OpenCC t2s) and the common Cantonese words to their
# written twins before comparing; what is left is a rough score (whisper also rephrases, 話佢知 -> 告訴他).
COLLOQUIAL = [("唔使", "不要"), ("唔好", "不要"), ("佢哋", "他们"), ("我哋", "我们"), ("你哋", "你们"), ("乜嘢", "什么"),
              ("点解", "为什么"), ("边个", "谁"), ("而家", "现在"), ("好耐", "好久"), ("女仔", "女孩"), ("细路", "小孩"),
              ("呢个", "这个"), ("嗰个", "那个"), ("系", "是"), ("係", "是"), ("喺", "在"), ("嘅", "的"), ("咗", "了"),
              ("佢", "他"), ("她", "他"), ("祂", "他"), ("它", "他"), ("哋", "们"), ("啲", "些"), ("冇", "没"), ("嚟", "来"),
              ("睇", "看"), ("讲", "说"), ("话", "说"), ("畀", "给"), ("俾", "给"), ("嘢", "西"), ("咁", "这么"), ("嗰", "那"),
              ("呢", "这"), ("唔", "不"), ("噉", "这样"), ("企", "站"), ("返", "回"), ("瞓", "睡"), ("揾", "找"), ("食", "吃"),
              ("饮", "喝"), ("攞", "拿"), ("仔", "子"), ("啦", ""), ("喎", ""), ("㗎", ""), ("呀", ""), ("啊", ""), ("嘞", ""),
              ("咩", ""), ("囉", ""), ("啰", ""), ("嘛", ""), ("吖", "")]
_T2S = None


def chars(s):
    global _T2S
    if _T2S is None:
        try:
            import opencc
            _T2S = opencc.OpenCC("t2s").convert
        except ImportError:                       # without OpenCC the score is lower, never wrong the other way
            _T2S = lambda x: x
    s = _T2S(s)
    for a, b in COLLOQUIAL:
        s = s.replace(a, b)
    return CJK.findall(s)


def similarity(ref, hyp):
    r, h = chars(ref), chars(hyp)
    return 1.0 - V._edit(r, h) / max(1, len(r))


def transcribe(wav):
    r = mlx_whisper.transcribe(wav, path_or_hf_repo=V.WHISPER, language="yue", condition_on_previous_text=False, verbose=None)
    return r["text"].strip()


def slot_of(story, line):
    if line.get("maxSec"):
        return float(line["maxSec"])
    zh = f"{ROOT}/assets/{story}/audio/voice/zh/{line['id']}.wav"
    return V.duration(zh) if os.path.exists(zh) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--jobs", type=int, default=6, help="Edge requests in parallel")
    ap.add_argument("--no-asr", action="store_true", help="skip the whisper check (keeps the previous report entries)")
    ap.add_argument("--rescore", action="store_true", help="only recompute sim/flag in the reports from the stored asr text")
    ap.add_argument("--asr-only", action="store_true", help="only transcribe the finished lines that have no asr yet "
                    "(pairs with --no-asr: make the voices first, check them in a second pass)")
    a = ap.parse_args()
    stories = [s for s in a.stories.split(",") if s] or stories_in_order()
    t0, totals = time.time(), {}
    if a.asr_only:
        for story in stories:
            rep_p = f"{ROOT}/assets/{story}/audio/voice/report-yue.json"
            if not os.path.exists(rep_p):
                continue
            report = json.load(open(rep_p))
            for lid, v in report.items():
                wav = f"{ROOT}/assets/{story}/audio/voice/yue/{lid}.wav"
                if "asr" in v or v.get("source") or not os.path.exists(wav):
                    continue
                v["asr"] = transcribe(wav)
                v["sim"] = round(similarity(v["text"], v["asr"]), 3)
                v["flag"] = bool(v["sim"] < SIM_OK or v["over"] > OVER_OK)
                print(f"   yue {story} {lid} sim {v['sim']}" + ("  FLAG" if v["flag"] else "") + f"  {v['asr'][:40]}", flush=True)
                cur = json.load(open(rep_p))          # a generator may be writing this report at the same time
                cur.setdefault(lid, v).update({k: v[k] for k in ("asr", "sim", "flag")})
                json.dump(cur, open(rep_p, "w"), ensure_ascii=False, indent=1)
                report = {**cur, **{k: x for k, x in report.items() if k not in cur}}
        return
    if a.rescore:
        for story in stories:
            rep_p = f"{ROOT}/assets/{story}/audio/voice/report-yue.json"
            if not os.path.exists(rep_p):
                continue
            report = json.load(open(rep_p))
            for v in report.values():
                if "asr" in v:
                    v["sim"] = round(similarity(v["text"], v["asr"]), 3)
                v["flag"] = bool(v.get("sim", 1.0) < SIM_OK or v.get("over", 0) > OVER_OK)
            json.dump(report, open(rep_p, "w"), ensure_ascii=False, indent=1)
            print(f"{story}: {sum(v['flag'] for v in report.values())}/{len(report)} flagged")
        return
    for story in stories:
        tl = json.load(open(f"{ROOT}/assets/{story}/timeline.json", encoding="utf-8"))
        ip = f"{ROOT}/assets/{story}/i18n.json"
        tr = json.load(open(ip, encoding="utf-8")).get("lines", {}) if os.path.exists(ip) else {}
        out = f"{ROOT}/assets/{story}/audio/voice/yue"
        os.makedirs(out, exist_ok=True)
        src_p, rep_p = f"{ROOT}/assets/{story}/audio/voice/sources-yue.json", f"{ROOT}/assets/{story}/audio/voice/report-yue.json"
        sources = json.load(open(src_p)) if os.path.exists(src_p) else {}
        report = json.load(open(rep_p)) if os.path.exists(rep_p) else {}
        cast_p = f"{HERE}/cast_{story}.json"
        cast_lines = json.load(open(cast_p, encoding="utf-8")).get("lines", {}) if os.path.exists(cast_p) else {}
        todo = []
        for line in tl["lines"]:
            lid, text = line["id"], tr.get(line["id"], {}).get("yue", "").strip()
            if any(isinstance(v, dict) and v.get("speakLang") for v in cast_lines.get(lid, {}).values()):
                zh = f"{ROOT}/assets/{story}/audio/voice/zh/{lid}"          # spoken in another language in every track
                if os.path.exists(zh + ".mp3") or os.path.exists(zh + ".wav"):
                    for ext in ("mp3", "wav"):
                        if os.path.exists(f"{zh}.{ext}"):
                            shutil.copyfile(f"{zh}.{ext}", f"{out}/{lid}.{ext}")
                    sources[lid] = {"sig": "speakLang", "source": "copy:zh (speakLang)"}
                    report[lid] = dict(role=line.get("voice") or line.get("who"), source="copy:zh (speakLang)",
                                       text=line.get("zh", ""), over=0.0, flag=False)
                else:
                    print(f"   yue {story} {lid}: speakLang line without a zh clip yet, skipped (the app plays zh)")
                continue
            if not text:
                print(f"   yue {story} {lid}: no Cantonese text, skipped (the app plays the zh clip)"); continue
            role = line.get("voice") or line.get("who") or "narrator"
            rc = role_cfg(story, role)
            sig = hashlib.sha1(json.dumps([text, rc, ALGO]).encode()).hexdigest()[:12]
            if not a.force and sources.get(lid, {}).get("sig") == sig and os.path.exists(f"{out}/{lid}.mp3"):
                continue
            todo.append((line, text, role, rc, sig))
        # fetch the first takes in parallel (network bound), then shape, fit and check one by one
        with cf.ThreadPoolExecutor(a.jobs) as ex:
            list(ex.map(lambda t: raw_take(t[1], t[3]["voice"], t[3]["rate"], t[3]["pitch"]), todo))
        with tempfile.TemporaryDirectory() as tmp:
            for line, text, role, rc, sig in todo:
                lid, slot = line["id"], slot_of(story, line)
                rate = rc["rate"]
                shaped = os.path.join(tmp, f"{lid}.wav")
                sec = shape(raw_take(text, rc["voice"], rate, rc["pitch"]), rc["fx"], shaped)
                for _ in range(2):                         # too long for its slot: say it faster (edge rate), twice at most
                    if slot is None or sec <= slot * FIT or pct(rate) >= MAX_RATE:
                        break
                    need = (100 + pct(rate)) * sec / slot * 1.02 - 100
                    rate = f"{min(MAX_RATE, max(pct(rate) + 3, round(need))):+d}%"
                    sec = shape(raw_take(text, rc["voice"], rate, rc["pitch"]), rc["fx"], shaped)
                V.normalise(shaped, f"{out}/{lid}.wav", f"{out}/{lid}.mp3", "expressive")
                sec = round(V.duration(f"{out}/{lid}.wav"), 2)
                over = round(max(0.0, sec - slot), 2) if slot else 0.0
                ent = dict(role=role, voice=rc["voice"], rate=rate, pitch=rc["pitch"], fx=rc["fx"], sec=sec,
                           slot=round(slot, 2) if slot else None, over=over, text=text)
                if not a.no_asr:
                    hyp = transcribe(f"{out}/{lid}.wav")
                    ent.update(asr=hyp, sim=round(similarity(text, hyp), 3))
                elif lid in report:
                    ent.update({k: report[lid][k] for k in ("asr", "sim") if k in report[lid]})
                ent["flag"] = bool(ent.get("sim", 1.0) < SIM_OK or over > OVER_OK)
                report[lid] = ent
                sources[lid] = {"sig": sig, "source": f"tts:edge:{rc['voice']}", "rate": rate}
                print(f"   yue {story} {lid} {role:10s} {sec:5.2f}s/{(slot or 0):5.2f}s rate {rate:>5s} "
                      f"sim {ent.get('sim', '-')}" + ("  FLAG" if ent["flag"] else "") + f"  {ent.get('asr', '')[:40]}", flush=True)
                json.dump(sources, open(src_p, "w"), ensure_ascii=False, indent=1)
                json.dump(report, open(rep_p, "w"), ensure_ascii=False, indent=1)
        flagged = [k for k, v in report.items() if v.get("flag")]
        totals[story] = (len(report), len(flagged))
        print(f"== {story} yue: {len(report)} lines, {len(flagged)} to listen to: {', '.join(flagged)}", flush=True)
    print(f"done in {time.time() - t0:.0f} s: " + ", ".join(f"{s} {n}/{f} flagged" for s, (n, f) in totals.items()))


if __name__ == "__main__":
    main()
