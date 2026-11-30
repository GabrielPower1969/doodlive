#!/usr/bin/env python3
"""Score and sound effects for "Zacchaeus Climbs a Tree" (story pack `zacchaeus`; docs/zacchaeus/CONTRACT.md §7,
docs/zacchaeus/MUSIC.md).

Like music_babel.py, this script runs tools/story/music_saul.py as a module and re-points it at this pack (paths, cue
table, effect table, dips), so the shared engine (music_kit), the loop / vamp / loudness machinery and the preview mix
are exactly Saul's. Cues re-used by mood are DoodLive's own compositions (nothing from any film). Four cues are new and
written for this pack (2026-11-30):
  * COUNT, the counting motif: a plucked figure that counts up 1-2-3 (D-E-F#) and pockets a coin (a little A-D'
    flick). Sly and small on pizzicato + xylophone for the coins he keeps (`lonely_coins`); full, major and generous
    on marimba-like harp, flute, strings and tambourine when he counts the coins back four times (`four_times`).
  * CLIMB, a scale that climbs a step per beat with a hand-over-hand rhythm (pizzicato + xylophone + woodblock-like
    snare taps), ending on a high held 'ta-da' chord (`climb`).
  * `seek_and_save`: the shared JESUS theme (music_miracles.py, unchanged) on flute over harp and strings.

Usage: python3 tools/story/music_zacchaeus.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--tmp DIR]
"""
import argparse, atexit, json, os, shutil, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (cues, engine glue)
import voice_margin as vm                                                  # noqa: E402

SID = "zacchaeus"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_zacchaeus_"
# this pack's cue -> the Saul composition it re-uses (the four new cues are replaced below)
FROM = {"jericho_morning": "barnabas", "lonely_coins": "basket", "news_runs": "new_saul", "too_short": "basket",
        "climb": "new_saul", "jesus_comes": "light", "my_name": "three_days", "down_with_joy": "new_saul",
        "a_new_heart": "baptism", "four_times": "barnabas", "seek_and_save": "light", "finale": "finale"}
SAUL_MUSIC = dict(S.MUSIC)
S.MUSIC = {k: SAUL_MUSIC[v] for k, v in FROM.items()}
for tab in ("VAMP", "METER", "KEYS", "CUE_NOTES"):
    src = getattr(S, tab, None)
    if isinstance(src, dict):
        setattr(S, tab, {k: src[v] for k, v in FROM.items() if v in src})
S.CUE_NOTES = {k: f"re-uses Saul's `{v}` composition" for k, v in FROM.items()}
S.CUE_LUFS = {"lonely_coins": -21.0, "my_name": -21.0, "a_new_heart": -20.6, "seek_and_save": -20.8,
              "finale": -19.5, "climb": -19.8, "four_times": -19.8}
S.HIT_SFX = {"coin_shower"}
S.HIT_FX = set()
S.END_SWELL = {"finale"}
S.DIPS = {"my_name": [("zc_17", -2.5), ("zc_18", -2.0)], "seek_and_save": [("zc_28", -2.5), ("zc_29", -3.0)],
          "finale": [("zc_31", -3.0)], "a_new_heart": [("zc_23", -2.0), ("zc_24", -2.0)]}

SR = S.SR
me = S.me


# ------------------------------------------------------------------------------------------------- sound effects
def _bell(f, secs, amp=1.0, decay=.25, seed=0):
    """one small metal coin: inharmonic partials, fast decay."""
    n = int(secs * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    y = np.zeros(n)
    for r, a, tau in ((1.0, 1.0, decay), (2.76, .5, decay * .6), (5.40, .3, decay * .35), (8.93, .15, decay * .2)):
        y += a * np.sin(2 * np.pi * f * r * (1 + rng.normal(0, .002)) * t) * np.exp(-t / tau)
    y[:int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR))
    return y * amp


def sfx_coin_clink(ctx):
    """three coins dropped on a wooden table one by one (he is counting): bright clinks with a soft wood knock; 1.2 s"""
    secs = 1.2; n = int(secs * SR); y = np.zeros(n)
    for i, (t0, f) in enumerate(((0.05, 3150), (0.42, 3420), (0.80, 3010))):
        c = _bell(f, .4, 1.0, .12, seed=i) + S.thud(240, .25, .4, (300, 1800)) * .3
        me.place(y, c, t0)
    return me.fit(me.room(y, "room", .15), secs, fade_in=.002, fade_out=.15)


def sfx_coin_shower(ctx):
    """a double handful of coins poured into open hands: ~40 clinks thinning out, plus a soft sparkle; 2.4 s"""
    secs = 2.4; n = int(secs * SR); y = np.zeros(n)
    rng = np.random.default_rng(7)
    for i in range(40):
        t0 = .02 + 1.4 * (i / 40) ** 1.4 + rng.normal(0, .01)
        me.place(y, _bell(rng.uniform(2600, 4200), .35, rng.uniform(.25, .7), .09, seed=100 + i), max(0, t0))
    sp = me.sfx_sparkle()[:n]
    y[:len(sp)] += sp * .35
    return me.fit(me.room(y, "room", .2), secs, fade_in=.002, fade_out=.4)


def sfx_leaves_rustle(ctx):
    """leaves shaken as he climbs: three soft band-passed noise swishes; 1.6 s"""
    secs = 1.6; n = int(secs * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(3)
    y = np.zeros(n)
    for t0, w in ((.1, .25), (.55, .3), (1.0, .35)):
        env = np.exp(-((t - t0 - w / 2) / (w / 2.4)) ** 2)
        y += me.bp(rng.standard_normal(n), 1800, 7000) * env * rng.uniform(.6, 1.0)
    return me.fit(me.room(y * .5, "room", .12), secs, fade_in=.02, fade_out=.2)


def sfx_hop_land(ctx):
    """the little man lands from the last branch: Saul's soft comic sit_thud; 0.4 s"""
    return S.sfx_sit_thud(ctx)


def _murmur(secs, level, seed):
    """a crowd talking far off: many formant-coloured noise voices with slow syllable envelopes (no words)."""
    n = int(secs * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    y = np.zeros(n)
    for k in range(14):
        lo = rng.uniform(250, 500); hi = lo * rng.uniform(3.0, 5.0)
        syl = np.clip(np.sin(2 * np.pi * rng.uniform(2.5, 4.5) * t + rng.uniform(0, 6)), 0, None) ** 2
        phrase = np.clip(np.sin(2 * np.pi * rng.uniform(.15, .35) * t + rng.uniform(0, 6)), 0, None)
        y += me.bp(rng.standard_normal(n), lo, hi) * syl * phrase
    y = me.lp(y, 3200)
    return y / (np.max(np.abs(y)) + 1e-9) * level


def sfx_crowd_murmur(ctx):
    """people crowding to the road: a warm wordless murmur swelling in and settling; 4 s"""
    secs = 4.0; y = _murmur(secs, .9, 21)
    t = np.arange(len(y)) / SR
    y *= np.minimum(1, t / .8) * np.minimum(1, (secs - t) / 1.2)
    return me.fit(me.room(y, "hall", .25), secs, fade_in=.3, fade_out=.8)


def sfx_street_bustle(ctx):
    """a busy morning street, far off: low murmur, a few sandal steps; 6 s, soft"""
    secs = 6.0; y = _murmur(secs, .55, 33)
    steps = S.sfx_march_steps(ctx)
    m = min(len(steps), len(y))
    y[:m] += steps[:m] * .25
    t = np.arange(len(y)) / SR
    y *= np.minimum(1, t / 1.0) * np.minimum(1, (secs - t) / 1.5)
    return me.fit(me.room(y, "hall", .2), secs, fade_in=.5, fade_out=1.2)


S.SFX = {"street_bustle": sfx_street_bustle, "coin_clink": sfx_coin_clink, "crowd_murmur": sfx_crowd_murmur,
         "leaves_rustle": sfx_leaves_rustle, "hop_land": sfx_hop_land, "coin_shower": sfx_coin_shower}
S.SFX_GAIN = {"street_bustle": -16, "coin_clink": -10, "crowd_murmur": -14, "leaves_rustle": -11, "hop_land": -10,
              "coin_shower": -9}
S.SFX_NOTES = {"street_bustle": "far crowd murmur (14 formant-noise voices) + Saul's march_steps at -12 dB; 6 s",
               "coin_clink": "three coins on a table: inharmonic metal partials + a soft wood knock; 1.2 s",
               "crowd_murmur": "wordless crowd murmur swelling in and settling; 4 s",
               "leaves_rustle": "three band-passed noise swishes (1.8-7 kHz); 1.6 s",
               "hop_land": "Saul's sit_thud (soft comic bump); 0.4 s",
               "coin_shower": "40 thinning coin clinks + the kit sparkle at -9 dB; 2.4 s"}

# ------------------------------------------------------------------------------------------------- the new cues
# COUNT (original, 2026-11-30): 1-2-3 up the scale, then the coin is pocketed (a quick flick up and a 'plink').
COUNT = {0: [("D4", .5), ("E4", .5), ("F#4", .5), (None, .5), ("A4", .25), ("D5", .25), (None, 1.5)],
         1: [("D4", .5), ("E4", .5), ("F#4", .5), (None, .5), ("G4", .5), ("F#4", .5), ("E4", 1)],
         2: [("B3", .5), ("C#4", .5), ("D4", .5), (None, .5), ("A4", .25), ("D5", .25), (None, 1.5)],
         3: [("E4", .5), ("F#4", .5), ("G4", .5), ("E4", .5), ("D4", 2)]}
COUNT_HARM = ["D", "A", "Bm", "D"]
COUNT_GIVE = {0: [("D5", .5), ("E5", .5), ("F#5", .5), ("A5", .5), ("B5", 1), ("A5", 1)],
              1: [("D5", .5), ("E5", .5), ("F#5", .5), ("A5", .5), ("D6", 2)],
              2: [("B5", 1), ("A5", .5), ("F#5", .5), ("G5", 1), ("E5", 1)],
              3: [("F#5", .5), ("E5", .5), ("D5", .5), ("E5", .5), ("D5", 2)]}
GIVE_HARM = ["D", "G", "Em", "D"]


def _mel(part, b, notes, vel, **kw):
    t = b
    for p_, d in notes:
        if p_ is not None:
            part.add(t, S.note(p_) + kw.get("shift", 0), d * kw.get("legato", .9), vel)
        t += d


def cue_lonely_coins(c):
    """COUNT, sly and small: pizzicato counting with a xylophone 'plink' for every pocketed coin, a bassoon-like low
    pizz on the beat, a thin string pad. Played at 104 bpm, mezzo-piano: it must sit under the narrator."""
    s = S.Score(c, 104, 4); n = s.bars
    pz = S.P(s, "pizz count", S.PIZZ, -6, .3)
    xy = S.P(s, "xylo plink", S.XYLO, -12, .35)
    padp = S.P(s, "strings", S.SLOW_STR, -15, .5, lp=2800)
    cb = S.P(s, "contrabass", S.CBASS, -14, .3, lp=900)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = COUNT_HARM[k]; ps = S.chord(nme)
        _mel(pz, b, COUNT[k], 60)
        if k in (0, 2):
            xy.add(b + 2.25, S.note("D6"), .3, 44)
        cb.add(b, S.low(ps[0]), 1, 40); cb.add(b + 2, S.low(ps[0]) + 7, 1, 32)
        S.pad(padp, b, nme, 4, 24, (40, 56))
    return s


def cue_four_times(c):
    """COUNT turned generous: the counting climbs higher and lands open (D-E-F#-A-B), flute + harp arpeggios +
    pizzicato bass + tambourine-like snare taps, strings swelling; D major, 112 bpm, glad."""
    s = S.Score(c, 112, 4); n = s.bars
    fl = S.P(s, "flute", S.FLUTE, -4, .4, human=.006)
    harp = S.P(s, "harp", S.HARP, -6, .45)
    pz = S.P(s, "pizz", S.PIZZ, -9, .25)
    xy = S.P(s, "xylo coins", S.XYLO, -13, .4)
    padp = S.P(s, "strings", S.SLOW_STR, -11, .5, lp=3800)
    dr = S.P(s, "tambourine taps", S.DRUMS, -16, .2, human=.004)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = GIVE_HARM[k]; ps = S.chord(nme)
        _mel(fl, b, COUNT_GIVE[k], 62, legato=.95)
        S.harp_arp(harp, b, nme, 4, 44, step=.5)
        for q in range(4):
            pz.add(b + q, S.low(ps[0]) + (12 if q % 2 else 0), .25, 48 if q % 2 == 0 else 38)
            dr.add(b + q + .5, S.SNARE, .1, 26)
        for q in range(4):
            xy.add(b + q * .5 + 2, ps[q % 3] + 24, .15, 34)
        S.pad(padp, b, nme, 4, 32, (54, 74))
    return s


CLIMB = [("D4", "D"), ("E4", "Em"), ("F#4", "D"), ("G4", "G"), ("A4", "A"), ("B4", "Bm"), ("C#5", "A"), ("D5", "D")]


def cue_climb(c):
    """CLIMB: one step of the D-major scale per beat, hand over hand (pizzicato on the beat, xylophone on the 'and',
    a light tap like a hand on bark), the scale restarts an octave up each 2 bars; the last bar is a bright held D
    chord with a harp glissando ('ta-da! I can see everything')."""
    s = S.Score(c, 116, 4); n = s.bars
    pz = S.P(s, "pizz steps", S.PIZZ, -6, .3)
    xy = S.P(s, "xylo", S.XYLO, -11, .35)
    dr = S.P(s, "taps", S.DRUMS, -15, .2)
    harp = S.P(s, "harp", S.HARP, -6, .5)
    padp = S.P(s, "strings", S.SLOW_STR, -12, .5, lp=3600)
    fl = S.P(s, "flute", S.FLUTE, -6, .4)
    for bar in range(n):
        b = bar * 4
        if bar == n - 1:
            S.pad(padp, b, "D", 4, 50, (70, 96))
            fl.add(b, S.note("A5"), 3.5, 60); fl.add(b, S.note("D6"), 3.5, 54)
            for k_, p_ in enumerate(("D4", "F#4", "A4", "D5", "F#5", "A5", "D6")):
                harp.add(b + k_ * .08, S.note(p_), 3, 46)
            continue
        octv = 12 * ((bar // 2) % 2)
        for q in range(4):
            p_, nme = CLIMB[(bar % 2) * 4 + q]
            pz.add(b + q, S.note(p_) + octv, .4, 54 + 2 * q)
            xy.add(b + q + .5, S.note(p_) + octv + 12, .2, 34 + 2 * q)
            dr.add(b + q + .5, S.SNARE, .08, 20)
        S.pad(padp, b, CLIMB[(bar % 2) * 4][1], 4, 28, (44, 62))
    return s


def cue_seek_and_save(c):
    """The shared JESUS theme (music_miracles.py, unchanged), slow and warm on flute over harp and strings, under
    "Today salvation has come... to seek and to save the lost"; ends on a held D."""
    s = S.Score(c, 66, 4); n = s.bars
    fl = S.P(s, "flute (Jesus)", S.FLUTE, -5, .45, human=.008)
    harp = S.P(s, "harp", S.HARP, -6, .5)
    padp = S.P(s, "strings", S.SLOW_STR, -9, .55, lp=3500)
    cb = S.P(s, "contrabass", S.CBASS, -14, .3, lp=900)
    for bar in range(n):
        b = bar * 4; k = bar % 8 + 1
        _mel(fl, b, S.JESUS[k], 56 if k < 5 else 62, legato=.97)
        for nme, d in S.JESUS_HARM[k]:
            S.pad(padp, b, nme, d, 36, (56, 80)); cb.add(b, S.low(S.chord(nme)[0]), d, 34)
            S.harp_arp(harp, b, nme, d, 36, step=1.0)
            b += d
    return s


S.MUSIC.update(lonely_coins=cue_lonely_coins, four_times=cue_four_times, climb=cue_climb,
               seek_and_save=cue_seek_and_save)
_NEW = {"lonely_coins": ("D major", "COUNT motif, sly: pizzicato + xylophone plink"),
        "four_times": ("D major", "COUNT motif, generous: flute + harp + strings + taps"),
        "climb": ("D major", "CLIMB: a scale step per beat, hand over hand, a held 'ta-da' chord"),
        "seek_and_save": ("D major", "the shared JESUS theme, flute + harp + strings")}
for _k, (_key, _note) in _NEW.items():
    if isinstance(getattr(S, "VAMP", None), dict):
        S.VAMP[_k] = ("D", "choir" if _k == "seek_and_save" else "march")
    if isinstance(getattr(S, "KEYS", None), dict):
        S.KEYS[_k] = _key
    if isinstance(getattr(S, "METER", None), dict):
        S.METER.pop(_k, None)
    S.CUE_NOTES[_k] = "original (2026-11-30): " + _note


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("ZC_WORK", "/tmp/zacchaeus_work"), "music"))
    a = ap.parse_args()
    os.makedirs(a.tmp, exist_ok=True)
    tempfile.tempdir = tempfile.mkdtemp(prefix=S.TMP_PREFIX, dir=a.tmp)
    atexit.register(shutil.rmtree, tempfile.tempdir, True)
    os.makedirs(S.MUSIC_DIR, exist_ok=True); os.makedirs(S.SFX_DIR, exist_ok=True)
    tl = vm.lang_timeline(SID, "zh")
    spans = [tl, json.load(open(f"{S.LS}/timeline.json"))]
    try:
        spans.append(vm.lang_timeline(SID, "en"))
    except Exception:  # en voices not finished yet: zh timing only
        pass
    longest = S.max_spans(spans)
    only = set(x for x in a.only.split(",") if x)
    cues = None if a.skip_music else S.build_music(tl, longest, only or None)
    sfx = None if a.skip_sfx else S.build_sfx(tl)
    prev = None if a.skip_preview else S.build_preview(tl)
    S.update_doc(tl, cues, sfx, prev)
