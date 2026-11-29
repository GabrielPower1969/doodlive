#!/usr/bin/env python3
"""Score and sound effects for "The Tower of Babel" (story pack `babel`; docs/babel/CONTRACT.md §7, docs/babel/MUSIC.md).

Overnight build (2026-11-30, unattended): this script runs tools/story/music_saul.py as a module and re-points it at
this pack (paths, cue table, effect table, dips), so the shared engine (music_kit), the loop / vamp / loudness
machinery and the preview mix are exactly Saul's. The cues are the Saul pack's own original compositions re-used by
mood (our music, written for DoodLive; nothing from any film): the busy road march for building, the warm 6/8 for the arrival, the skipping D-major tune for
brick-making, the shimmering light for God coming down, the tiptoe / basket music for the muddle, the hush for the
work stopping and for "Babel", the gentle baptism tune for the goodbyes and the full finale. Each cue is re-seeded with
this pack's name. Three cues (`big_plan`, `proud`, `finale`) are new: the original Babel tower theme at the end of
this file.

Usage: python3 tools/story/music_babel.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--tmp DIR]
"""
import argparse, atexit, json, os, shutil, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (cues, engine glue)
import voice_margin as vm                                                  # noqa: E402

SID = "babel"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_babel_"
# this pack's cue -> the Saul composition it re-uses
FROM = {"one_people": "barnabas", "bricks": "new_saul", "big_plan": "angry_march", "building": "road",
        "proud": "angry_march", "god_sees": "light", "muddle": "basket", "muddle2": "basket",
        "work_stops": "dark_walk", "babel": "three_days", "scatter": "baptism", "finale": "finale"}
SAUL_MUSIC = dict(S.MUSIC)
S.MUSIC = {k: SAUL_MUSIC[v] for k, v in FROM.items()}
for tab in ("VAMP", "METER", "KEYS", "CUE_NOTES"):
    src = getattr(S, tab, None)
    if isinstance(src, dict):
        setattr(S, tab, {k: src[v] for k, v in FROM.items() if v in src})
S.CUE_NOTES = {k: f"re-uses Saul's `{v}` composition" for k, v in FROM.items()}
S.CUE_LUFS = {"work_stops": -21.0, "babel": -21.0, "muddle": -20.4, "muddle2": -20.4, "finale": -19.5,
              "bricks": -19.7}
S.HIT_SFX = {"swirl"}
S.HIT_FX = set()
S.END_SWELL = {"finale"}
S.DIPS = {"big_plan": [("bb_07", -2.5), ("bb_08", -2.0)], "god_sees": [("bb_17", -2.5), ("bb_18", -2.5)],
          "muddle": [("bb_20", -2.0), ("bb_22", -2.0), ("bb_23", -2.0), ("bb_24", -2.0), ("bb_25", -2.0)],
          "finale": [("bb_39", -3.0)]}


def sfx_fire_crackle(ctx):
    """kiln fire: soft low roar and a dozen sparse crackles; 2.4 s"""
    sr = S.SR; secs = 2.4; n = int(secs * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(11)
    roar = S.me.bp(rng.standard_normal(n), 120, 700) * 0.25
    cr = np.zeros(n)
    for t0 in rng.uniform(0.05, secs - 0.1, 14):
        k = int(t0 * sr); m = int(0.012 * sr)
        cr[k:k + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / (0.003 * sr)) * rng.uniform(0.4, 1.0)
    y = roar + S.me.bp(cr, 1500, 7000)
    y *= np.minimum(1, t / 0.3) * np.minimum(1, (secs - t) / 0.6)
    return S.me.fit(S.me.room(y, "room", .15), secs, fade_in=.05, fade_out=.3)


def sfx_build_pop(ctx):
    """a tier of the tower pops up: a round wooden bump with a little brick clatter; 0.5 s"""
    return S.sfx_basket_land(ctx)


S.SFX = {"fire_crackle": sfx_fire_crackle, "build_pop": sfx_build_pop, "appear_chime": S.sfx_appear_chime,
         "swirl": S.sfx_light_whoosh, "sit_thud": S.sfx_sit_thud, "sparkle_up": S.sfx_sparkle_up}
S.SFX_GAIN = {"fire_crackle": -12, "build_pop": -9, "appear_chime": -11, "swirl": -8, "sit_thud": -10,
              "sparkle_up": -11}
S.SFX_NOTES = {"fire_crackle": "kiln fire: low band-passed roar + 14 sparse crackles; 2.4 s",
               "build_pop": "Saul's basket_land (round 130 Hz bump + knock + rustle) as the tier pop; 0.4 s",
               "appear_chime": "Saul's appear_chime (warm bells D6 F#6 A6 D7); 1.5 s",
               "swirl": "Saul's light_whoosh (warm rising shimmer) as the words get mixed up; 1.5 s",
               "sit_thud": "Saul's sit_thud (soft comic bump); 0.4 s",
               "sparkle_up": "Saul's sparkle_up (nine rising bell pings); 1.2 s"}

# ------------------------------------------------------------------------------------------- the Babel tower theme
# Original (written for this pack, 2026-11-30): a tune that climbs like bricks stacked one on another
# (D-E-F#-A / B-A-B-D), reaches high, and steps back down home. Pompous on horn and tuba for the chief's big plan and
# his strut, gentle on flute and harp for the finale.
TOWER = {0: [("D4", 1), ("E4", 1), ("F#4", 1), ("A4", 1)],
         1: [("B4", 1), ("A4", .5), ("B4", .5), ("D5", 2)],
         2: [("E5", 1), ("D5", .5), ("B4", .5), ("A4", 1), ("F#4", 1)],
         3: [("E4", 1), ("F#4", 1), ("D4", 2)]}
TOWER_HARM = ["D", "G", "A", "D"]


def cue_tower_proud(c):
    """The tower theme, pompous and comic: horn tune, tuba oom-pah, a light snare tap, a xylophone 'brick' on every beat
    of the climbing bars. 4-bar tune repeated over the cue."""
    s = S.Score(c, 100, 4); n = s.bars
    hn = S.P(s, "horn", S.HORN, -4, .4, human=.006)
    tb = S.P(s, "tuba", S.TUBA, -8, .3, lp=1200)
    xy = S.P(s, "xylo bricks", S.XYLO, -12, .4)
    dr = S.P(s, "snare", S.DRUMS, -14, .2, human=.004)
    padp = S.P(s, "pad", S.SLOW_STR, -13, .5, lp=3000)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = TOWER_HARM[k]; ps = S.chord(nme)
        S.mel(hn, b, TOWER[k], 66, legato=.9, vib=True)
        for q in range(4):
            tb.add(b + q, S.low(ps[0]) if q % 2 == 0 else S.low(ps[0]) + 7, .45, 58 if q % 2 == 0 else 46)
            dr.add(b + q + .5, S.SNARE, .1, 30)
        if k in (0, 1):
            for q in range(4):
                xy.add(b + q, ps[(q % 3)] + 12, .2, 40 + 3 * q)
        S.pad(padp, b, nme, 4, 30, (52, 70))
    return s


def cue_tower_finale(c):
    """The tower theme gentle and glad: flute over harp arpeggios, pizzicato, a choir 'ah' pad; the last bar held."""
    s = S.Score(c, 92, 4); n = s.bars
    fl = S.P(s, "flute", S.FLUTE, -4, .4, human=.006)
    harp = S.P(s, "harp", S.HARP, -5, .45)
    pz = S.P(s, "pizz", S.PIZZ, -8, .25)
    ch = S.P(s, "choir", S.CHOIR, -12, .5, lp=3800)
    cb = S.P(s, "contrabass", S.CBASS, -14, .3, lp=1000)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = TOWER_HARM[k]; ps = S.chord(nme)
        S.mel(fl, b, TOWER[k], 58, legato=.94, vib=True, shift=12)
        S.harp_arp(harp, b, nme, 4, 42, step=.5); cb.add(b, S.low(ps[0]), 4, 34)
        S.pad(ch, b, nme, 4, 30, (50, 72))
        for q in range(4): pz.add(b + q, S.low(ps[0]) + (12 if q % 2 else 0), .25, 46 if q % 2 == 0 else 36)
    return s


S.MUSIC.update(big_plan=cue_tower_proud, proud=cue_tower_proud, finale=cue_tower_finale)
for _k in ("big_plan", "proud", "finale"):
    if isinstance(getattr(S, "VAMP", None), dict):
        S.VAMP[_k] = ("D", "choir" if _k == "finale" else "march")
    if isinstance(getattr(S, "KEYS", None), dict):
        S.KEYS[_k] = "D major"
    S.CUE_NOTES[_k] = "original Babel tower theme (climbing D-E-F#-A), " + ("horn + tuba, pompous" if _k != "finale" else "flute + harp + choir, glad")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("BB_WORK", "/tmp/babel_work"), "music"))
    a = ap.parse_args()
    os.makedirs(a.tmp, exist_ok=True)
    tempfile.tempdir = tempfile.mkdtemp(prefix=S.TMP_PREFIX, dir=a.tmp)
    atexit.register(shutil.rmtree, tempfile.tempdir, True)
    os.makedirs(S.MUSIC_DIR, exist_ok=True); os.makedirs(S.SFX_DIR, exist_ok=True)
    tl = vm.lang_timeline(SID, "zh")
    longest = S.max_spans([tl, vm.lang_timeline(SID, "en"), json.load(open(f"{S.LS}/timeline.json"))])
    only = set(x for x in a.only.split(",") if x)
    cues = None if a.skip_music else S.build_music(tl, longest, only or None)
    sfx = None if a.skip_sfx else S.build_sfx(tl)
    prev = None if a.skip_preview else S.build_preview(tl)
    S.update_doc(tl, cues, sfx, prev)
