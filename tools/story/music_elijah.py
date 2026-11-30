#!/usr/bin/env python3
"""Score and sound effects for "Elijah and the Fire from Heaven" (story pack `elijah`; docs/elijah/CONTRACT.md §7,
docs/elijah/MUSIC.md).

Built 2026-11-30 the same way as tools/story/music_babel.py: this script runs tools/story/music_saul.py as a module and
re-points it at this pack (paths, cue table, effect table, dips), so the shared engine (music_kit), the vamp /
loudness machinery and the preview mix are exactly Saul's. Eight cues re-use the Saul pack's own compositions by mood
(our music, written for DoodLive; nothing from any film); four are new: the original Carmel theme at the end of this
file (a steady, stepping tune, like stones set one on another), firm for Elijah's arrival, blazing for the fire,
a choir for "The Lord, He is God!", and raindrops growing into the finale.

Usage: python3 tools/story/music_elijah.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--tmp DIR]
"""
import argparse, atexit, json, os, shutil, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (cues, engine glue)
import voice_margin as vm                                                  # noqa: E402

SID = "elijah"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_elijah_"
# this pack's cue -> the Saul composition it re-uses (moods as in music_babel.py)
FROM = {"dry_land": "three_days", "king_and_prophet": "angry_march", "choose": "dark_walk", "the_test": "barnabas",
        "baal_dance": "basket", "louder": "basket", "twelve_stones": "road", "water_three": "new_saul",
        "prayer": "three_days", "fire": "light", "the_lord_is_god": "finale", "rain_finale": "finale"}
SAUL_MUSIC = dict(S.MUSIC)
S.MUSIC = {k: SAUL_MUSIC[v] for k, v in FROM.items()}
for tab in ("VAMP", "METER", "KEYS", "CUE_NOTES"):
    src = getattr(S, tab, None)
    if isinstance(src, dict):
        setattr(S, tab, {k: src[v] for k, v in FROM.items() if v in src})
S.CUE_NOTES = {k: f"re-uses Saul's `{v}` composition" for k, v in FROM.items()}
S.CUE_LUFS = {"dry_land": -21.0, "choose": -21.0, "prayer": -21.5, "baal_dance": -20.0, "louder": -20.4,
              "fire": -18.8, "the_lord_is_god": -19.2, "rain_finale": -19.5}
S.HIT_SFX = {"whoosh_down", "fire_roar"}
S.HIT_FX = set()
S.END_SWELL = {"rain_finale"}
S.DIPS = {"choose": [("el_09", -2.5), ("el_10", -3.0)], "prayer": [("el_30", -3.5), ("el_31", -3.0)],
          "fire": [("el_32", -2.5), ("el_33", -2.5)], "the_lord_is_god": [("el_34", -2.5), ("el_35", -2.0)],
          "rain_finale": [("el_36", -2.5), ("el_38", -3.0)], "baal_dance": [("el_17", -2.5)]}


# ---------------------------------------------------------------------------------------------------- effects
def _env(n, sr, a, r):
    t = np.arange(n) / sr; secs = n / sr
    return np.minimum(1, t / max(a, 1e-3)) * np.minimum(1, (secs - t) / max(r, 1e-3))


def sfx_dry_wind(ctx):
    """dry hot wind over cracked ground: a slow swell of band noise (250-1600 Hz) with a gently moving filter; 4.0 s"""
    sr = S.SR; secs = 4.0; n = int(secs * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(21)
    lo = S.me.bp(rng.standard_normal(n), 250, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t))
    hi = S.me.bp(rng.standard_normal(n), 900, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.22 * t + 1.0)) * 0.5
    y = (lo + hi) * _env(n, sr, 1.4, 1.6)
    return S.me.fit(S.me.room(y, "room", .2), secs, fade_in=.3, fade_out=.8)


def sfx_drum_loop(ctx):
    """the prophets' hopping dance: a light, bouncy frame-drum pattern (a round low thump and two dry taps per beat at
    132 bpm) with little bell jingles; comic, not exotic; 6.0 s, fades in and out"""
    sr = S.SR; secs = 6.0; n = int(secs * sr); y = np.zeros(n)
    rng = np.random.default_rng(5); beat = 60 / 132
    for i in range(int(secs / beat)):
        k = int(i * beat * sr); m = int(0.18 * sr)
        if k + m >= n:
            break
        tt = np.arange(m) / sr
        f = 95 * np.exp(-tt * 6)
        y[k:k + m] += np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 18) * 0.9
        for off in (0.5, 0.75) if i % 2 else (0.5,):
            kk = int((i + off) * beat * sr); mm = int(0.05 * sr)
            if kk + mm < n:
                y[kk:kk + mm] += S.me.bp(rng.standard_normal(mm), 700, 3500) * np.exp(-np.arange(mm) / (0.008 * sr)) * .5
        if i % 4 == 3:
            mm = int(0.25 * sr); tt2 = np.arange(mm) / sr
            if k + mm < n:
                y[k:k + mm] += sum(np.sin(2 * np.pi * fr * tt2) for fr in (2900, 4300, 5100)) * np.exp(-tt2 * 14) * .08
    y *= _env(n, sr, .4, 1.2)
    return S.me.fit(S.me.room(y, "room", .15), secs, fade_in=.05, fade_out=.6)


def sfx_stone_thud(ctx):
    """a big round stone set down on the altar: Saul's basket_land bump, deeper; 0.5 s"""
    return S.sfx_basket_land(ctx)


def sfx_whoosh_down(ctx):
    """the beam from heaven: Saul's warm rising light_whoosh played backwards, so it sweeps DOWN and lands; 1.5 s"""
    y = np.asarray(S.sfx_light_whoosh(ctx))
    return y[::-1].copy()


def sfx_fire_roar(ctx):
    """the altar fire: a warm whoomp (low swell 60-400 Hz) blooming into a bright roar with many crackles; big but not
    harsh; 3.2 s"""
    sr = S.SR; secs = 3.2; n = int(secs * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(13)
    whoomp = S.me.bp(rng.standard_normal(n), 60, 400) * np.exp(-np.maximum(t - .25, 0) * 1.6) * np.minimum(1, t / .25) * 1.3
    roar = S.me.bp(rng.standard_normal(n), 300, 2200) * 0.45 * np.minimum(1, t / .5)
    cr = np.zeros(n)
    for t0 in rng.uniform(0.2, secs - 0.1, 40):
        k = int(t0 * sr); m = int(0.012 * sr)
        cr[k:k + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / (0.003 * sr)) * rng.uniform(0.4, 1.0)
    y = (whoomp + roar + S.me.bp(cr, 1500, 7000)) * np.minimum(1, (secs - t) / 1.2)
    return S.me.fit(S.me.room(y, "hall", .2), secs, fade_in=.02, fade_out=.8)


def sfx_thunder_far(ctx):
    """far thunder over the sea: a soft, low rolling rumble (low-passed noise, two swells); 3.0 s"""
    sr = S.SR; secs = 3.0; n = int(secs * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(8)
    r = S.me.bp(rng.standard_normal(n), 30, 160)
    env = np.exp(-((t - .5) / .35) ** 2) + .7 * np.exp(-((t - 1.6) / .6) ** 2)
    return S.me.fit(S.me.room(r * env * 1.6, "hall", .25), secs, fade_in=.1, fade_out=.8)


def sfx_rain_loop(ctx):
    """the rain arrives: a soft hiss of rain (band noise 1-7 kHz) growing over 2 s, with a few hundred drop plinks on
    leaves and stones; 7.0 s, fades out at the end"""
    sr = S.SR; secs = 7.0; n = int(secs * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(31)
    hiss = S.me.bp(rng.standard_normal(n), 1000, 7000) * .35
    drops = np.zeros(n)
    for t0 in rng.uniform(0.0, secs - .05, 320):
        k = int(t0 * sr); m = int(.03 * sr); tt = np.arange(m) / sr
        f = rng.uniform(900, 2600)
        drops[k:k + m] += np.sin(2 * np.pi * f * tt * (1 + 2 * tt)) * np.exp(-tt * 140) * rng.uniform(.1, .35)
    y = (hiss + drops) * np.minimum(1, t / 2.0) * np.minimum(1, (secs - t) / 1.5)
    return S.me.fit(S.me.room(y, "room", .2), secs, fade_in=.1, fade_out=1.0)


S.SFX = {"dry_wind": sfx_dry_wind, "drum_loop": sfx_drum_loop, "stone_thud": sfx_stone_thud,
         "water_splash": S.sfx_water_splash, "whoosh_down": sfx_whoosh_down, "fire_roar": sfx_fire_roar,
         "thunder_far": sfx_thunder_far, "rain_loop": sfx_rain_loop, "sparkle_up": S.sfx_sparkle_up}
S.SFX_GAIN = {"dry_wind": -14, "drum_loop": -13, "stone_thud": -10, "water_splash": -10, "whoosh_down": -8,
              "fire_roar": -8, "thunder_far": -12, "rain_loop": -13, "sparkle_up": -11}
S.SFX_NOTES = {k: (v.__doc__ or "").strip().split("\n")[0] for k, v in S.SFX.items()}

# ------------------------------------------------------------------------------------------- the Carmel theme
# Original (written for this pack, 2026-11-30): a steady tune that steps up like stones set one on another
# (G-B-D-E / D-B-A), climbs to the high G and comes home. Firm on horn for Elijah, blazing on brass for the fire,
# sung by the choir for "The Lord, He is God!", and on flute over raindrop pizzicato for the finale.
CARMEL = {0: [("G4", 1), ("B4", 1), ("D5", 1.5), ("E5", .5)],
          1: [("D5", 1), ("B4", 1), ("A4", 2)],
          2: [("B4", 1), ("C5", 1), ("D5", 1), ("G5", 1)],
          3: [("F#5", 1), ("E5", .5), ("D5", .5), ("G4", 2)]}
CARMEL_HARM = ["G", "Em", "C", "D"]


def cue_carmel_walk(c):
    """Elijah's theme, firm and steady: horn tune over a striding cello / bass ostinato, soft timpani on beats 1 and 3,
    a string pad. Strong, never menacing (King Ahab's bluster is in the words, not the music)."""
    s = S.Score(c, 96, 4); n = s.bars
    hn = S.P(s, "horn", S.HORN, -4, .4, human=.006)
    vc = S.P(s, "cello", S.CELLO, -8, .3, lp=1600)
    tim = S.P(s, "timpani", S.TIMPANI, -14, .4, lp=1000)
    pad = S.P(s, "pad", S.SLOW_STR, -13, .5, lp=3000)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = CARMEL_HARM[k]; ps = S.chord(nme)
        S.mel(hn, b, CARMEL[k], 64, legato=.9, vib=True)
        for q in range(4):
            vc.add(b + q, S.low(ps[0]) if q % 2 == 0 else S.low(ps[1]), .9, 52 if q % 2 == 0 else 42)
        tim.add(b, S.low(ps[0]), .5, 40); tim.add(b + 2, S.low(ps[1]), .5, 32)
        S.pad(pad, b, nme, 4, 30, (50, 66))
    return s


def cue_carmel_fire(c):
    """The fire: the Carmel theme blazing on trumpets and horns over tremolo strings, a timpani roll into every bar,
    choir 'ah' and tubular bells on the downbeats. Bright and glad, a wonder, not a terror."""
    s = S.Score(c, 84, 4); n = s.bars
    tp = S.P(s, "trumpets", S.TRUMPET, -5, .4, human=.004)
    hn = S.P(s, "horns", S.HORN, -7, .4, human=.006)
    tr = S.P(s, "tremolo strings", S.TREM_STR, -9, .5, lp=5000)
    ch = S.P(s, "choir", S.CHOIR, -10, .5, lp=4200)
    tim = S.P(s, "timpani", S.TIMPANI, -11, .4, lp=1200)
    bl = S.P(s, "bells", S.me.TUBULAR, -14, .5)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = CARMEL_HARM[k]; ps = S.chord(nme)
        S.mel(tp, b, CARMEL[k], 72, legato=.92, vib=True)
        S.mel(hn, b, CARMEL[k], 60, legato=.95, shift=-12)
        S.pad(tr, b, nme, 4, 44, (60, 84)); S.pad(ch, b, nme, 4, 40, (58, 80))
        for i in range(12):
            tim.add(b + 3 + i / 12, S.low(ps[0]), .08, 26 + 3 * i)
        bl.add(b, ps[2] + 12, 2.0, 46)
    return s


def cue_carmel_choir(c):
    """'The Lord, He is God!': the Carmel theme sung by the choir in long notes, warm strings and harp under it, a
    soft bell on each downbeat; reverent, then glad."""
    s = S.Score(c, 80, 4); n = s.bars
    ch = S.P(s, "choir tune", S.CHOIR, -5, .5, lp=4400)
    st = S.P(s, "strings", S.SLOW_STR, -10, .5, lp=3600)
    harp = S.P(s, "harp", S.HARP, -9, .45)
    cb = S.P(s, "contrabass", S.CBASS, -14, .3, lp=1000)
    bl = S.P(s, "bells", S.me.TUBULAR, -16, .5)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = CARMEL_HARM[k]; ps = S.chord(nme)
        S.mel(ch, b, CARMEL[k], 60, legato=.98)
        S.pad(st, b, nme, 4, 34, (50, 70)); S.harp_arp(harp, b, nme, 4, 40, step=.5)
        cb.add(b, S.low(ps[0]), 4, 34); bl.add(b, ps[2] + 12, 2.0, 36)
    return s


def cue_carmel_rain(c):
    """Rain: two bars of raindrop pizzicato and celesta plinks alone, then the Carmel theme on flute over harp, choir and
    the plinks, the last bar held. Joyful and light."""
    s = S.Score(c, 100, 4); n = s.bars
    fl = S.P(s, "flute", S.FLUTE, -4, .4, human=.006)
    pz = S.P(s, "pizz drops", S.PIZZ, -8, .25)
    ce = S.P(s, "celesta drops", S.CELESTA, -12, .3)
    harp = S.P(s, "harp", S.HARP, -6, .45)
    ch = S.P(s, "choir", S.CHOIR, -12, .5, lp=3800)
    cb = S.P(s, "contrabass", S.CBASS, -14, .3, lp=1000)
    rng = np.random.default_rng(3)
    for bar in range(n):
        b = bar * 4; k = bar % 4; nme = CARMEL_HARM[k]; ps = S.chord(nme)
        for q in range(8):
            pz.add(b + q / 2, ps[int(rng.integers(1, 4))] + 12, .2, int(rng.integers(34, 50)))
            if rng.random() < .5:
                ce.add(b + q / 2 + .25, ps[int(rng.integers(1, 4))] + 24, .2, int(rng.integers(28, 42)))
        cb.add(b, S.low(ps[0]), 4, 30)
        if bar >= 2:
            S.mel(fl, b, CARMEL[k], 58, legato=.94, vib=True, shift=12)
            S.harp_arp(harp, b, nme, 4, 42, step=.5); S.pad(ch, b, nme, 4, 30, (50, 72))
    return s


S.MUSIC.update(king_and_prophet=cue_carmel_walk, fire=cue_carmel_fire, the_lord_is_god=cue_carmel_choir,
               rain_finale=cue_carmel_rain)
_NEW = {"king_and_prophet": ("march", "horn + cello stride, firm"), "fire": ("march", "trumpets + timpani rolls, blazing"),
        "the_lord_is_god": ("choir", "choir + harp, reverent then glad"),
        "rain_finale": ("choir", "pizzicato raindrops, then flute + harp + choir")}
for _k, (_vamp, _note) in _NEW.items():
    if isinstance(getattr(S, "VAMP", None), dict):
        S.VAMP[_k] = ("G", _vamp)
    if isinstance(getattr(S, "KEYS", None), dict):
        S.KEYS[_k] = "G major"
    S.CUE_NOTES[_k] = "original Carmel theme (G-B-D-E stepping up), " + _note


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("EL_WORK", "/tmp/elijah_work"), "music"))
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
