#!/usr/bin/env python3
"""Original score and sound effects for "Paul and the Big Storm" (story pack `paul`; docs/paul/CONTRACT.md §7,
docs/paul/DESIGN.md §4, docs/paul/MUSIC.md).

Built like tools/story/music_nativity.py: this script runs tools/story/music_saul.py as a module and re-points it at
this pack (paths, cue table, effect table), so the shared engine (music_kit), the loop-section / loudness machinery and
the cues.json / mix.json formats are exactly Saul's; nativity's loop hand-over fix (render_cue) is carried over. All
twelve cues and all seventeen effects are new and written for this pack (2026-12-02); the only borrowed notes are the
angel's call (the first four bars of nativity's GLORIA, our own tune), because it is the same angel.

Palette: a sea adventure. A rolling 6/8 band (flute, accordion "squeeze-box" off-beats, harp, pizzicato, tambourine)
for the voyage; low strings, horns and timpani for the storm (comic-heroic, a steady pulse, never a horror rumble; the
wind and rain are effects, not music); a wordless choir and celesta for the angel; marimba, nylon guitar and hand
drums for the island; a bassoon for the boastful captain and a horn call for Julius.

Four original themes (none quotes or paraphrases a sea shanty, hymn or film tune; see MUSIC.md):
  * SAIL (D major, 6/8, 8 bars, eighth-note beats): D-F#-A-F# | G-E-C#-A | B-D-G-F# | E-A ‖ D-F#-A-B | A-F#-D-B |
    A-C#-E-G | F#-D. A rolling broken chord in a long-short lilt, like a ship riding the swell. The voyage (to_rome),
    "Land!" (aground) and the full-band finale; its head in D MINOR in a lurching dotted 4/4 (HERO) is the storm's
    horn call.
  * PROMISE (G major, 4/4, 8 bars): D-B-G-A | B-C-D | E-D-C-A | B-A ‖ D-B-G-A | B-E-D-G' | F#-E-D-A | G. It falls
    and climbs back up, like a promise kept. Paul's "You will tell about Me in Rome" (brave_paul), the whole tune for
    "Take heart!", the dawn hymn, "God kept His promise!" (all_safe), "the one true God kept me safe", the healing,
    and in 6/8 (PROMISE68) at the finale.
  * ISLAND (G major, 4/4, 4 bars): G-G-B-D . D-E | D-B-C-A-B | A-A-C-E . E-F# | G'-D-B-G (the third bar is the first
    a step up, calypso-style). Marimba, nylon off-beats, congas:
    Malta's welcome (all_safe, snake_fire).
  * JULIUS (G / D, 4/4): G-B-D-G'-D | E-D-B, a short horn call for the centurion; BOAST: a staccato bassoon
    "ho-ho-ho" for the captain.

Every time comes from the timeline, read on every run (voice_margin.lang_timeline: the play as the phone runs it in
Chinese); sections inside a cue follow the line ids (pl_xx) and the effects (wood_crunch, crash_wave, snake_hiss ...),
so a re-time moves them. Rerun after any re-time:
  python3 tools/story/music_paul.py                         (all)
  python3 tools/story/music_paul.py --skip-music --skip-sfx (preview mix + doc only)
Usage: python3 tools/story/music_paul.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--stems]
       [--tmp DIR]   (scratch default /tmp/music_pj/paul, emptied per cue and removed at exit)
"""
import argparse, atexit, json, math, os, shutil, sys, tempfile
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (engine glue, build, doc)
import voice_margin as vm                                                  # noqa: E402

SID = "paul"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_paul_"

me = S.me
SR = S.SR
note, mel = me.note, me.mel
from music_kit import (HARP, CELESTA, GLOCK, XYLO, NYLON, STRINGS, SLOW_STR, TREM_STR, PIZZ, CELLO, CBASS,  # noqa: E402
                       CHOIR, OOHS, FLUTE, OBOE, BASSOON, CLARINET, TIMPANI, TROMBONE, TUBA, HORN, DRUMS,
                       TRIANGLE, HI_WOOD, LO_WOOD, SHAKER, TAMB, HI_BONGO, LO_BONGO, MUTE_CONGA, OPEN_CONGA, LO_CONGA)

ACCORDION, MARIMBA = 21, 12
S.SUSTAIN |= {OBOE, ACCORDION, TROMBONE}          # the DLS bank decays these too (Saul's sustain fix)
S.CH.update({"E7": ["E2", "B2", "D3", "G#3"], "F#7": ["F#2", "C#3", "E3", "A#3"], "B": ["B2", "F#3", "B3", "D#4"],
             "Gsus": ["G2", "D3", "G3", "C4"], "Am7": ["A2", "E3", "G3", "C4"], "Em7": ["E2", "B2", "D3", "G3"]})
P, pad, chord, low, segs = S.P, S.pad, S.chord, S.low, S.segs


# =============================================================================================== themes (original)
# SAIL: D major, 6/8, beats are eighth notes (6 a bar).
SAIL = {0: [("D5", 2), ("F#5", 1), ("A5", 2), ("F#5", 1)],
        1: [("G5", 2), ("E5", 1), ("C#5", 2), ("A4", 1)],
        2: [("B4", 2), ("D5", 1), ("G5", 2), ("F#5", 1)],
        3: [("E5", 3), ("A4", 3)],
        4: [("D5", 2), ("F#5", 1), ("A5", 2), ("B5", 1)],
        5: [("A5", 2), ("F#5", 1), ("D5", 2), ("B4", 1)],
        6: [("A4", 2), ("C#5", 1), ("E5", 2), ("G5", 1)],
        7: [("F#5", 3), ("D5", 3)]}
SAIL_HARM = {0: [("D", 6)], 1: [("A7", 6)], 2: [("G", 6)], 3: [("A", 6)],
             4: [("D", 6)], 5: [("D", 3), ("Bm", 3)], 6: [("A7", 6)], 7: [("D", 6)]}
# HERO: SAIL's head in D minor, re-barred in a lurching dotted 4/4 (the storm's horn call)
HERO = {0: [("D4", 1.5), ("F4", .5), ("A4", 1.5), ("F4", .5)],
        1: [("G4", 1.5), ("E4", .5), ("C#4", 1.5), ("A3", .5)],
        2: [("Bb3", 1.5), ("D4", .5), ("G4", 1.5), ("F4", .5)],
        3: [("E4", 2), ("A3", 2)]}
HERO_HARM = {0: [("Dm", 4)], 1: [("A7", 4)], 2: [("Gm", 2), ("Bb", 2)], 3: [("A", 4)]}

# PROMISE: G major, 4/4.
PROMISE = {0: [("D5", 2), ("B4", 1), ("G4", .5), ("A4", .5)],
           1: [("B4", 1), ("C5", 1), ("D5", 2)],
           2: [("E5", 1), ("D5", 1), ("C5", 1), ("A4", 1)],
           3: [("B4", 2), ("A4", 2)],
           4: [("D5", 2), ("B4", 1), ("G4", .5), ("A4", .5)],
           5: [("B4", 1), ("E5", 1), ("D5", 1), ("G5", 1)],
           6: [("F#5", 1), ("E5", 1), ("D5", 1), ("A4", 1)],
           7: [("G4", 4)]}
PROMISE_HARM = {0: [("G", 4)], 1: [("Em", 2), ("G", 2)], 2: [("C", 2), ("D7", 2)], 3: [("G", 2), ("D", 2)],
                4: [("G", 4)], 5: [("G", 1), ("C", 1), ("G", 1), ("Em", 1)], 6: [("D", 1), ("C", 1), ("D7", 2)],
                7: [("G", 4)]}
# PROMISE bars 4-7 in 6/8 (a quarter = a dotted quarter): 8 bars of 6/8, in G
PROMISE68 = [[("D5", 4), ("B4", 2)], [("G4", 3), ("A4", 3)], [("B4", 3), ("E5", 3)], [("D5", 3), ("G5", 3)],
             [("F#5", 3), ("E5", 3)], [("D5", 3), ("A4", 3)], [("G4", 6)], [("G4", 6)]]
PROMISE68_HARM = [[("G", 6)], [("G", 6)], [("G", 3), ("C", 3)], [("G", 3), ("Em", 3)], [("D", 3), ("C", 3)],
                  [("D7", 6)], [("G", 6)], [("G", 6)]]
TO_D = {"G": "D", "Em": "Bm", "C": "G", "D7": "A7", "D": "A", "Am": "Em"}      # a fifth up / a fourth down

ISLAND = {0: [("G4", .5), ("G4", .5), ("B4", .5), ("D5", .5), (None, .5), ("D5", .5), ("E5", 1)],
          1: [("D5", .5), ("B4", .5), ("C5", .5), ("A4", .5), ("B4", 2)],
          2: [("A4", .5), ("A4", .5), ("C5", .5), ("E5", .5), (None, .5), ("E5", .5), ("F#5", 1)],
          3: [("G5", 1), ("D5", .5), ("B4", .5), ("G4", 2)]}
ISLAND_HARM = {0: [("G", 3), ("C", 1)], 1: [("G", 1), ("D7", 1), ("G", 2)], 2: [("Am", 3), ("D7", 1)], 3: [("G", 4)]}

JULIUS = [[("G4", 1), ("B4", .5), ("D5", .5), ("G5", 1.5), ("D5", .5)], [("E5", 1), ("D5", 1), ("B4", 2)]]
JULIUS_HARM = [[("G", 4)], [("C", 2), ("G", 2)]]
JULIUS68 = [[("D4", 2), ("F#4", 1), ("A4", 2), ("D5", 1)], [("B4", 2), ("A4", 1), ("F#4", 3)]]     # in D, 6/8

BOAST = [[("A2.", .5), ("D3.", .5), ("F#3.", .5), ("A3.", .5), ("D4", 1), (None, .5), ("A3.", .5)],
         [("B3.", .5), ("A3.", .5), ("G3.", .5), ("F#3.", .5), ("E3.", .5), ("C#3.", .5), ("D3", 1)]]
BOAST_HARM = [[("D", 4)], [("G", 2), ("A7", 1), ("D", 1)]]

KIT = {"D": (LO_CONGA, 80), "t": (MUTE_CONGA, 50), "k": (OPEN_CONGA, 44), "b": (LO_BONGO, 52), "T": (HI_BONGO, 56)}
SHAKE = {"s": (SHAKER, 34), "S": (SHAKER, 46)}


# =============================================================================================== helpers
def shift_items(items, semis):
    return [(None if p is None else S.nm(note(p.rstrip(".")) + semis) + ("." if p.endswith(".") else ""), d)
            for p, d in items]


def arp(p, b, name, beats, vel, step=.5, up=12, pat=(0, 1, 2, 3, 2, 1), ring=2.2, accent=6):
    ps = chord(name); k = int(round(beats / step))
    for j in range(k):
        p.add(b + j * step, ps[pat[j % len(pat)]] + up, step * ring, vel + (accent if j == 0 else 0))


def lb(s, c, lid, edge="start", default=None):
    t = S.line_t(c, lid, edge)
    return default if t is None else s.beat(t - c.t)


def eb(s, c, sid, default=None, kind="sfx"):
    """Beat of the first `sid` effect inside this cue."""
    return S.beat_of(s, c.first(kind, id=sid), default)


def bar_at(s, n, beat, default, lo=0, hi=None):
    hi = n if hi is None else hi
    q = default if beat is None else int(math.floor(beat / s.bpb + .5))
    return int(np.clip(q, lo, max(lo, hi)))


def bar_of(s, n, beat, default, lo=0, hi=None):
    """The bar that contains a beat (clamped)."""
    hi = n - 1 if hi is None else hi
    q = default if beat is None else int(math.floor(beat / s.bpb + 1e-6))
    return int(np.clip(q, lo, max(lo, hi)))


def last_bars(count, seq):
    """The last `count` items of a phrase (None = accompaniment-only bars before it)."""
    if count <= 0: return []
    return list(seq[-count:]) if count <= len(seq) else [None] * (count - len(seq)) + list(seq)


def glints(p, b, pitches, step, vel, dur=2.5):
    for i, pt in enumerate(pitches): p.add(b + i * step, pt, dur, vel - 3 * i)


def gliss(p, b, pitches, step, vel, dur=2.0):
    for i, pt in enumerate(pitches): p.add(b + i * step, pt, dur, vel + 8 * i / max(1, len(pitches) - 1))


D_UP = ["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6"]
G_UP = ["G3", "A3", "B3", "D4", "E4", "G4", "A4", "B4", "D5", "E5", "G5"]


def sea_bed(harp=None, pz=None, cb=None, acc=None, padp=None, v=1.0):
    """The 6/8 voyage accompaniment: rocking harp eighths, pizz bass on the dotted quarters, accordion 'pah-pah'
    off-beats, soft strings."""
    def fn(bb, nme, d):
        ps = chord(nme)
        if harp:
            for j in range(int(d)): harp.add(bb + j, ps[(0, 1, 2, 3, 2, 1)[j % 6]] + 12, 2.0, (40 if j % 3 == 0 else 31) * v)
        if pz:
            for q in range(0, int(d), 3): pz.add(bb + q, low(ps[0]) + (0 if (q // 3) % 2 == 0 else 7), .8, 50 * v)
        if cb: cb.add(bb, low(ps[0]), d, 32 * v)
        if acc:
            for q in range(0, int(d), 3):
                for e in (1, 2):
                    if q + e < d: acc.chord(bb + q + e, ps[1:], .55, (38 if e == 1 else 32) * v)
        if padp: pad(padp, bb, nme, d, int(30 * v), (48, 66))
    return fn


def island_bed(mar=None, gtr=None, cb=None, drums=None, padp=None, v=1.0):
    """Malta: marimba broken chords, nylon off-beat 'skank', a round bass, soft congas and shaker."""
    def fn(bb, nme, d):
        ps = chord(nme)
        if gtr:
            for j in range(int(d)): gtr.chord(bb + j + .5, ps[1:], .3, 40 * v, strum=.012)
        if cb:
            for j in range(0, int(d), 2): cb.add(bb + j, low(ps[0]), .9, 44 * v); cb.add(bb + j + 1.5, low(ps[1]), .4, 36 * v)
        if mar:
            for j in range(int(d * 2)):
                if j % 4 in (1, 3): mar.add(bb + j * .5, ps[(1, 3, 2, 3)[j % 4]] + 12, .5, 30 * v)
        if drums:
            me.groove(drums, bb, "D.tk.tk."[:int(d * 2)], .5, KIT, .55 * v)
            me.groove(drums, bb, "s.S.s.S."[:int(d * 2)], .5, SHAKE, .7 * v)
        if padp: pad(padp, bb, nme, d, int(26 * v), (44, 60))
    return fn


def julius_call(p, b, items, vel=56):
    mel(p, b, items, vel, legato=.92, vib=True)


# =============================================================================================== the cues
def cue_to_rome(c):
    """SAIL (D major, 6/8): the voyage begins. Flute over the rolling band (harp, pizz, accordion off-beats, strings);
    under pl_02 ('Paul was locked up ... asked to see the emperor') the tune drops to a cello and the band thins, then
    the flute takes it home for the last two bars."""
    s = S.Score(c, 186, 6); n = s.bars
    fl = P(s, "flute (sail)", FLUTE, -6, .4, human=.006)
    vc = P(s, "cello (tune)", CELLO, -6, .45, lp=2600, human=.007)
    acc = P(s, "accordion", ACCORDION, -9, .3, lp=3200)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -10, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    gl = P(s, "glockenspiel", GLOCK, -12, .55)
    q2 = bar_at(s, n, lb(s, c, "pl_02"), n // 2, lo=1, hi=max(1, n - 2))
    plan = me.fill_phrase(n, 8, 2, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 6; quiet = q2 <= bar < n - 2
        hm = [("D", 6)] if k is None else SAIL_HARM[k]
        segs(b, hm, sea_bed(harp, pz, cb, None if quiet else acc, padp, .8 if quiet else 1.0))
        if k is None:
            glints(gl, b + 1, ["A6", "D7", "F#6"], 1.2, 34); continue
        if quiet: mel(vc, b, SAIL[k], 54, legato=.95, vib=True, shift=-12)
        else: mel(fl, b, SAIL[k], 58, legato=.92, vib=True)
    return s


def cue_brave_paul(c):
    """On board (G major, 4/4): a soft march for the voyage and the centurion (pizz bass in quarters, a hand drum, harp),
    JULIUS's horn call when he introduces himself (pl_04); one bar before Paul tells God's promise (pl_05) the PROMISE
    theme's second half rises on violins and flute (5-3-1-2 | 3-5-8 | 6-5-4-2 | 1) under the faith glow."""
    s = S.Score(c, 96, 4); n = s.bars
    hn = P(s, "horn (Julius)", HORN, -7, .45, lp=3500, human=.006)
    fl = P(s, "flute", FLUTE, -8, .45, human=.006)
    vln = P(s, "violins (promise)", STRINGS, -10, .5, lp=5500, human=.006)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    dr = P(s, "hand drum", DRUMS, -9, .18, human=.004)
    cel = P(s, "celesta", CELESTA, -13, .55)
    q_j = bar_at(s, n, lb(s, c, "pl_04"), max(1, n // 4), lo=1, hi=max(1, n - 5))
    q_p = bar_at(s, n, lb(s, c, "pl_05"), n - 3, lo=q_j + 1, hi=max(q_j + 1, n - 1)) - 1
    q_p = int(np.clip(q_p, q_j + 1, max(q_j + 1, n - 2)))
    march = ["G", "C", "D", "G"]
    for bar in range(q_p):
        b = bar * 4; nme = march[bar % 4]
        pad(padp, b, nme, 4, 30, (48, 64)); cb.add(b, low(chord(nme)[0]), 4, 30)
        for q in range(4): pz.add(b + q, low(chord(nme)[0]) + (0, 7, 12, 7)[q], .35, 50 if q % 2 == 0 else 40)
        arp(harp, b, nme, 4, 34, step=.5, pat=(0, 1, 2, 3))
        me.groove(dr, b, "D..tD.k.", .5, S.FRAME, .5)
        if bar >= q_j and bar - q_j < 2: julius_call(hn, b, JULIUS[(bar - q_j) % 2], 56)
    for i, k in enumerate(last_bars(n - q_p, [4, 5, 6, 7])):
        b = (q_p + i) * 4
        hm = [("D", 4)] if k is None else PROMISE_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 38, (60, 84)), cb.add(bb, low(chord(nme)[0]), d, 34),
                                         arp(harp, bb, nme, d, 38, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))))
        if k is None: continue
        mel(vln, b, PROMISE[k], 56, legato=.97, vib=True); mel(fl, b, PROMISE[k], 48, legato=.95, vib=True, shift=12)
        if k == 7: glints(cel, b + 1, ["G6", "B6", "D7"], .4, 34)
    return s


def cue_the_warning(c):
    """At Crete (B minor -> D -> D minor, 4/4): autumn on a clarinet over Bm Em F# (pl_06); Paul's warning on a solo
    cello, earnest, steady pizz (pl_07); the captain laughs: BOAST on a staccato bassoon with pizz oom-pah and a
    xylophone 'ha-ha' (pl_08, belly_pat); Julius decides (pl_09): his call on the horn in D, then the SAIL head in D
    minor on low strings, ending on A (the storm is coming)."""
    s = S.Score(c, 84, 4); n = s.bars
    cl = P(s, "clarinet (autumn)", CLARINET, -7, .4, lp=3200, human=.008)
    vc = P(s, "cello (Paul)", CELLO, -5, .45, lp=2600, human=.007)
    bsn = P(s, "bassoon (captain)", BASSOON, -4, .3, human=.005)
    xy = P(s, "xylophone", XYLO, -4, .35)
    hn = P(s, "horn (Julius)", HORN, -7, .45, lp=3500, human=.006)
    lo = P(s, "low strings", STRINGS, -10, .4, lp=2500)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=2800)
    harp = P(s, "harp", HARP, -8, .45)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    timp = P(s, "timpani", TIMPANI, -10, .35)
    q_w = bar_at(s, n, lb(s, c, "pl_07"), max(1, n // 4), lo=1, hi=max(1, n - 4))
    q_c = bar_at(s, n, lb(s, c, "pl_08"), q_w + 2, lo=q_w + 1, hi=max(q_w + 1, n - 3))
    q_j = bar_at(s, n, lb(s, c, "pl_09"), n - 2, lo=q_c + 1, hi=max(q_c + 1, n - 2))   # >= 2 bars: the call + the A
    AUT = [[("B4", 1), ("A4", .5), ("F#4", .5), ("D4", 2)], [("E4", 1), ("F#4", 1), ("C#4", 2)]]
    AUT_H = ["Bm", "Em", "F#", "Bm"]
    for bar in range(q_w):
        b = bar * 4; nme = AUT_H[bar % 4]
        pad(padp, b, nme, 4, 30, (46, 62)); cb.add(b, low(chord(nme)[0]), 4, 28)
        arp(harp, b, nme, 4, 30, step=1, pat=(0, 1, 2, 3))
        if bar % 2 == 0 or bar < q_w - 1: mel(cl, b, AUT[bar % 2], 48, legato=.96, vib=True)
    WARN = [[("F#3", 2), ("G3", 1), ("F#3", 1)], [("E3", 1), ("D3", 1), ("C#3", 2)], [("D3", 1), ("E3", 1), ("F#3", 2)],
            [("F#3", 4)]]
    WARN_H = ["Bm", "Em", "Bm", "F#"]
    for i, bar in enumerate(range(q_w, q_c)):
        b = bar * 4; nme = WARN_H[i % 4]
        mel(vc, b, WARN[i % 4], 54, legato=.97, vib=True)
        pad(padp, b, nme, 4, 32, (50, 66)); cb.add(b, low(chord(nme)[0]), 4, 30)
        for q in range(4): pz.add(b + q, low(chord(nme)[0]) + (0 if q % 2 == 0 else 7), .3, 44 if q % 2 == 0 else 36)
    for i, bar in enumerate(range(q_c, q_j)):
        b = bar * 4; k = i % 2
        mel(bsn, b, BOAST[k], 66, legato=.9)
        def acc(bb, nme, d):
            ps = chord(nme)
            for q in range(int(d)): pz.add(bb + q, low(ps[0]) if q % 2 == 0 else ps[1], .3, 52 if q % 2 == 0 else 42)
            pad(padp, bb, nme, d, 26, (44, 58))
        segs(b, BOAST_HARM[k], acc)
        if k == 0:
            for j, p_ in enumerate(("A5", "A5", "F#5")): xy.add(b + 2.5 + j * .33, p_, .3, 46 - 4 * j)
    m = n - q_j
    for i, bar in enumerate(range(q_j, n)):
        b = bar * 4
        if i == 0 and m >= 2:
            items = shift_items(JULIUS[0], -5); julius_call(hn, b, items, 54)
            pad(padp, b, "D", 4, 34, (56, 70)); cb.add(b, "D2", 4, 32); arp(harp, b, "D", 4, 34, step=1)
        elif bar < n - 1:
            mel(lo, b, [("D3", 1.5), ("F3", .5), ("A3", 1.5), ("F3", .5)], 52, legato=.95)
            pad(padp, b, "Dm", 4, 34, (56, 74)); cb.add(b, "D2", 4, 34)
            timp.add(b, "D2", 1, 40); timp.add(b + 2, "A1", 1, 36)
        else:
            mel(lo, b, [("E3", 2), ("A2", 2)], 50, legato=.97)
            pad(padp, b, "A", 4, 36, (60, 80)); cb.add(b, "A1", 4, 34)
            S.roll(timp, b + 1, b + 4, "A1", 28, 52, step=.17)
    return s


def cue_big_storm(c):
    """The big storm (D minor, 4/4, a steady 126): low strings drive an eighth-note ostinato (Dm Dm A7 / Gm Bb A),
    timpani on 1 and 3 and a roll every fourth bar, violin runs swirl up every other bar; horns sing HERO (the SAIL head
    in D minor, lurching) so it is an adventure, not a fright. From the captain's 'Hold on!' (pl_11) trombone 'heave-ho'
    stabs join; `cargo_splash` gets a timpani hit and a harp sweep down; under pl_12 ('no sun, no stars') the band
    thins to held low strings and a soft timpani heartbeat, with one hopeful oboe bar, and ends on A."""
    s = S.Score(c, 126, 4); n = s.bars
    ost = P(s, "cellos ostinato", CELLO, -5, .35, lp=2400, human=.004)
    cb = P(s, "contrabass", CBASS, -12, .3, lp=800)
    run_ = P(s, "violin runs", STRINGS, -13, .45, lp=6000, human=.003)
    trem = P(s, "swirl strings", TREM_STR, -13, .5, lp=5000)
    hn = P(s, "horns (hero)", HORN, -5, .45, lp=3500, human=.006)
    tb = P(s, "trombone", TROMBONE, -5, .35, lp=2500, human=.004)
    timp = P(s, "timpani", TIMPANI, -9, .35, human=.003)
    padp = P(s, "low strings", SLOW_STR, -9, .45, lp=2200)
    ob = P(s, "oboe (hope)", OBOE, -8, .45, human=.006)
    harp = P(s, "harp", HARP, -8, .45)
    q_c = bar_at(s, n, lb(s, c, "pl_11"), n // 3, lo=1, hi=max(1, n - 4))
    q_d = bar_at(s, n, lb(s, c, "pl_12"), n - 3, lo=q_c + 1, hi=max(q_c + 1, n - 2))
    hit = eb(s, c, "cargo_splash")
    OST = [0, 0, 1, 0, 3, 0, 1, 2]
    for bar in range(q_d):
        b = bar * 4; k = bar % 4; hm = HERO_HARM[k]
        def acc(bb, nme, d):
            ps = chord(nme)
            for j in range(int(d * 2)):
                ost.add(bb + j * .5, ps[OST[j % 8]] - 12, .45, 58 if j % 4 == 0 else 44)
            cb.add(bb, low(ps[0]), d, 40)
            pad(padp, bb, nme, d, 30, (50, 70))
        segs(b, hm, acc)
        timp.add(b, "D2" if k != 1 and k != 3 else "A1", 1, 52); timp.add(b + 2, "A1" if k != 2 else "G1", 1, 42)
        if k == 3: S.roll(timp, b + 2, b + 4, "A1", 34, 64, step=.125)
        if bar % 2 == 1:
            ps = chord(hm[0][0]); S.run(run_, b + 2, [ps[i % 4] + 12 * (1 + i // 4) for i in range(8)], .25, 34, .5)
        if bar == 0:
            trem.chord(0, ["D4", "A4", "D5"], 8, 34); trem.ramp(0, 6, 11, 30, 90)
        elif bar >= 1:
            mel(hn, b, HERO[(bar - 1) % 4], 62 if bar >= q_c else 54, legato=.93, vib=True)
        if bar >= q_c:
            for q in (1, 3): tb.chord(b + q, [chord(hm[-1][0])[0], chord(hm[-1][0])[1]], .35, 50)
    if hit is not None:
        timp.add(hit, "D2", 1.5, 70); gliss(harp, hit + .1, [note(p) for p in reversed(D_UP)], .06, 44, 1.5)
    for i, bar in enumerate(range(q_d, n)):
        b = bar * 4; last = bar == n - 1
        nme = "A" if last else ("Dm", "Bb", "Gm", "Dm")[i % 4]
        pad(padp, b, nme, 4, 36, (60, 78)); cb.add(b, low(chord(nme)[0]), 4, 36)
        timp.add(b, "D2" if not last else "A1", .8, 34); timp.add(b + 2, "A1", .8, 28)
        if i == 1 or (last and i == 0): mel(ob, b, [("D5", 1.5), ("E5", .5), ("F5", 1), ("A5", 1)], 46, legato=.95, vib=True)
        if last: trem.chord(b, ["C#5", "E5", "A5"], 4, 30); trem.ramp(b, b + 3, 11, 40, 80)
    return s


ANGEL_CALL = {0: [("A4", 1), ("F#5", 1.5), ("G5", .5), ("A5", 1)], 1: [("B5", 2), ("A5", 1), ("F#5", 1)],
              2: [("G5", 1.5), ("F#5", .5), ("E5", 1), ("C#5", 1)], 3: [("E5", 4)]}
ANGEL_HARM = {0: [("D", 4)], 1: [("G", 2), ("D", 2)], 2: [("Em", 2), ("A7", 2)], 3: [("Asus", 2), ("A", 2)]}


def cue_night_angel(c):
    """Night, Paul prays (D minor -> D major, 4/4, slow): low strings Dm Bb Gm A, single harp notes and a clarinet
    prayer line while the last rain fades; at `angel_shimmer` a high tremolo swells, a harp glissando and celesta glints,
    the wordless choir glows in D major and the angel's call (nativity's GLORIA bars 1-4: the same angel) sounds softly on
    celesta and flute under 'Don't be afraid, Paul!'; ends on a glowing D."""
    s = S.Score(c, 66, 4); n = s.bars
    cl = P(s, "clarinet (prayer)", CLARINET, -8, .45, lp=3000, human=.008)
    padp = P(s, "strings", SLOW_STR, -9, .55, lp=2600)
    trem = P(s, "shimmer strings", TREM_STR, -13, .55, lp=6000)
    harp = P(s, "harp", HARP, -7, .5)
    cel = P(s, "celesta", CELESTA, -7, .6)
    fl = P(s, "flute (angel)", FLUTE, -8, .5, human=.006)
    oohs = P(s, "choir ooh", OOHS, -17, .65, lp=4500)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=800)
    ab = eb(s, c, "angel_shimmer")
    q_a = bar_of(s, n, ab, max(1, n // 3), lo=1, hi=max(1, n - 1))
    PRAY = [[("D4", 2), ("E4", 1), ("F4", 1)], [("E4", 3), (None, 1)], [("D4", 1), ("C4", 1), ("D4", 2)], [("C#4", 4)]]
    PRAY_H = ["Dm", "Bb", "Gm", "A"]
    for bar in range(q_a):
        b = bar * 4; nme = PRAY_H[bar % 4]
        pad(padp, b, nme, 4, 30, (44, 60)); cb.add(b, low(chord(nme)[0]), 4, 28)
        harp.add(b, chord(nme)[2] + 12, 3, 30); harp.add(b + 2, chord(nme)[3] + 12, 2, 26)
        mel(cl, b, PRAY[bar % 4], 46, legato=.97, vib=True)
    a0 = ab if ab is not None else q_a * 4
    trem.chord(a0, ["D6", "F#6", "A6"], (n * 4 - a0) + .3, 34); trem.ramp(a0, a0 + 2, 11, 30, 95)
    gliss(harp, a0, [note(p) for p in D_UP], .12, 46)
    glints(cel, a0 + 1.2, ["A6", "D7", "F#6", "A6"], .5, 40)
    cnt = n - q_a
    seq = ([0, 1, 2, 3] + ["D"] * max(0, cnt - 4)) if cnt >= 5 else ([0, 1, 2, 3][:max(0, cnt - 1)] + ["D"])
    for i, k in enumerate(seq):
        b = (q_a + i) * 4
        hm = [("D", 4)] if k == "D" else ANGEL_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 34, (58, 80)), cb.add(bb, low(chord(nme)[0]), d, 30),
                                         oohs.chord(bb, [chord(nme)[2] + 12, chord(nme)[3] + 12], d + .2, 34),
                                         arp(harp, bb, nme, d, 34, step=.5, pat=(0, 1, 2, 3, 2, 1))))
        if k == "D":
            glints(cel, b + 1, ["D7", "A6", "F#6"], .5, 32); fl.add(b, "F#5", 3.8, 40); continue
        mel(cel, b, ANGEL_CALL[k], 44, legato=.9); mel(fl, b, ANGEL_CALL[k], 36, legato=.95, vib=True, shift=-12)
    return s


def cue_take_heart(c):
    """Take heart! (G major, 4/4): the whole PROMISE theme. First phrase on flute over harp and soft strings while Paul
    cheers everyone up; second phrase on violins with the flute an octave up ('It will happen just as He told me');
    a little bassoon question under the captain's 'Really?' (pl_17) and the horn doubling the tune for Julius's 'This
    time, I will!' (pl_18)."""
    s = S.Score(c, 84, 4); n = s.bars
    fl = P(s, "flute (promise)", FLUTE, -6, .45, human=.006)
    vln = P(s, "violins", STRINGS, -10, .5, lp=5500, human=.006)
    hn = P(s, "horn (Julius)", HORN, -10, .45, lp=3500, human=.006)
    bsn = P(s, "bassoon (captain)", BASSOON, -8, .3, human=.005)
    harp = P(s, "harp", HARP, -7, .5)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=3200)
    pz = P(s, "pizz", PIZZ, -11, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    cel = P(s, "celesta", CELESTA, -14, .55)
    q_j = bar_at(s, n, lb(s, c, "pl_18"), n - 2, lo=1, hi=n - 1)
    plan = me.fill_phrase(n, 8, 4, min_intro=0)
    for bar, k in enumerate(plan):
        b = bar * 4
        hm = [("G", 4)] if k is None else PROMISE_HARM[k]
        def acc(bb, nme, d):
            ps = chord(nme)
            pad(padp, bb, nme, d, 34, (52, 74)); cb.add(bb, low(ps[0]), d, 32)
            arp(harp, bb, nme, d, 36, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))
            for q in range(int(d)): pz.add(bb + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .3, 42 if q % 2 == 0 else 34)
        segs(b, hm, acc)
        if k is None:
            glints(cel, b + 1, ["G6", "D6", "B5"], .6, 34); continue
        if k < 4: mel(fl, b, PROMISE[k], 58, legato=.95, vib=True)
        else:
            mel(vln, b, PROMISE[k], 58, legato=.97, vib=True); mel(fl, b, PROMISE[k], 50, legato=.95, vib=True, shift=12)
        if bar >= q_j: mel(hn, b, PROMISE[k], 46, legato=.95, vib=True, shift=-12)
    rb = lb(s, c, "pl_17", "end")
    if rb is not None and rb + 1 < n * 4:
        mel(bsn, rb + .1, [("D3.", .5), ("G3.", .5), ("B3", 1.2)], 54, legato=.9)
    return s


def cue_bread_at_dawn(c):
    """Dawn on day fourteen (G major, 4/4, slow): celesta glints and a harp for first light, then the PROMISE theme's first
    phrase as a quiet hymn (violins over a string-and-choir chorale) while Paul gives thanks; at `bread_break` a soft
    harp sweep and the second phrase turns bright and happy on flute with pizzicato and glockenspiel as everyone eats."""
    s = S.Score(c, 72, 4); n = s.bars
    vln = P(s, "violins (hymn)", STRINGS, -10, .55, lp=5000, human=.006)
    fl = P(s, "flute", FLUTE, -6, .45, human=.006)
    oohs = P(s, "choir ooh", OOHS, -14, .6, lp=4200)
    padp = P(s, "strings", SLOW_STR, -9, .55, lp=3000)
    harp = P(s, "harp", HARP, -7, .5)
    cel = P(s, "celesta", CELESTA, -12, .55)
    gl = P(s, "glockenspiel", GLOCK, -11, .55)
    pz = P(s, "pizz", PIZZ, -10, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    bb_ = eb(s, c, "bread_break")
    q_b = bar_at(s, n, bb_, n - 3, lo=1, hi=max(1, n - 1))
    for i, k in enumerate(last_bars(q_b, [0, 1, 2, 3])):
        b = i * 4
        hm = [("G", 4)] if k is None else PROMISE_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 30, (46, 64)), cb.add(bb, low(chord(nme)[0]), d, 28),
                                         oohs.chord(bb, [chord(nme)[1] + 12, chord(nme)[3]], d + .2, 30),
                                         arp(harp, bb, nme, d, 30, step=1, pat=(0, 1, 2, 3))))
        if k is None or i == 0: glints(cel, b + .5, ["D6", "G6", "B6", "D7"], .5, 34)
        if k is not None: mel(vln, b, PROMISE[k], 50, legato=.98, vib=True)
    if bb_ is not None: gliss(harp, bb_ + .2, [note(p) + 12 for p in G_UP[3:]], .08, 40, 2)
    for i, k in enumerate(last_bars(n - q_b, [4, 5, 6, 7])):
        b = (q_b + i) * 4
        hm = [("G", 4)] if k is None else PROMISE_HARM[k]
        def acc(bb, nme, d):
            ps = chord(nme)
            pad(padp, bb, nme, d, 34, (54, 76)); cb.add(bb, low(ps[0]), d, 32)
            arp(harp, bb, nme, d, 36, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))
            for q in range(int(d * 2)): pz.add(bb + q * .5, low(ps[0]) + (0, 12, 7, 12)[q % 4], .25, 46 if q % 2 == 0 else 36)
        segs(b, hm, acc)
        if k is None: continue
        mel(fl, b, PROMISE[k], 60, legato=.93, vib=True)
        gl.add(b, note(PROMISE[k][0][0]) + 12, 1.5, 34)
    return s


def cue_aground(c):
    """Land! (D major, 6/8, quick): the SAIL theme bright on flute and xylophone with tambourine (pl_22); `wood_crunch`
    stops the band dead: a timpani bonk, low pizz and a bassoon sliding down (comic); then tremolo strings on Bm / F#
    and a timpani roll swelling to `crash_wave` (harp sweeps down); Julius takes charge (pl_24): his call on the horn in
    D over driving strings, ending on A."""
    s = S.Score(c, 192, 6); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .4, human=.005)
    xy = P(s, "xylophone", XYLO, -11, .35)
    hn = P(s, "horn (Julius)", HORN, -6, .45, lp=3500, human=.006)
    bsn = P(s, "bassoon", BASSOON, -6, .3, bend=True)
    vln = P(s, "violins", STRINGS, -10, .45, lp=5500, human=.004)
    trem = P(s, "tremolo strings", TREM_STR, -11, .5, lp=4000)
    acc = P(s, "accordion", ACCORDION, -9, .3, lp=3200)
    harp = P(s, "harp", HARP, -8, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    timp = P(s, "timpani", TIMPANI, -9, .35)
    tb = P(s, "tambourine", DRUMS, -2, .2, human=.003)
    cr = eb(s, c, "wood_crunch"); wv = eb(s, c, "crash_wave")
    q_cr = bar_of(s, n, cr, max(1, n // 4), lo=1, hi=max(1, n - 4))
    q_j = bar_at(s, n, lb(s, c, "pl_24"), n - 3, lo=q_cr + 2, hi=max(q_cr + 2, n - 1))
    cr = q_cr * 6 + 3 if cr is None else cr
    for bar in range(q_cr + 1):
        b = bar * 6; k = bar % 8; end = cr if bar == q_cr else b + 6
        if b >= end: break
        def acc_(bb, nme, d, end=end):
            if bb >= end: return
            sea_bed(harp, pz, cb, acc, None, 1.0)(bb, nme, min(d, end - bb))
        segs(b, SAIL_HARM[k], acc_)
        items = []; t = 0
        for p_, d in SAIL[k]:
            if b + t >= end - .05: break
            items.append((p_, min(d, end - b - t))); t += d
        mel(fl, b, items, 60, legato=.9); mel(xy, b, items, 40, legato=.5, shift=12)
        for q in (0, 3):
            if b + q < end: tb.add(b + q, TAMB, .2, 40 if q == 0 else 32)
    timp.add(cr, "D2", 2, 76); pz.chord(cr, ["D2", "A2"], .4, 64)
    bsn.add(cr + .3, "A3", 2.2, 70); bsn.glide(cr + .5, cr + 2.4, 0, -9, 1.5); bsn.bend(cr + 3.0, 0)
    wv = (q_j - 1) * 6 if wv is None else wv
    for i, bar in enumerate(range(q_cr + 1, q_j)):
        b = bar * 6; nme = ("Bm", "F#")[i % 2]
        trem.chord(b, [chord(nme)[1] + 12, chord(nme)[2] + 12, chord(nme)[3] + 12], 6.2, 40); trem.cc(b, 11, 80)
        cb.add(b, low(chord(nme)[0]), 6, 34)
        for q in (0, 3): pz.add(b + q, low(chord(nme)[0]), .5, 44)
    if wv > cr + 2: S.roll(timp, max(cr + 3, wv - 6), wv, "F#2", 26, 64, step=.33)
    timp.add(wv, "B1", 2, 70); gliss(harp, wv, [note(p) for p in reversed(D_UP)], .05, 46, 1.5)
    m = n - q_j
    for i, bar in enumerate(range(q_j, n)):
        b = bar * 6; last = bar == n - 1
        nme = "A" if last else ("D", "D", "G", "A")[i % 4]
        ps = chord(nme)
        for j in range(6): vln.add(b + j, ps[(0, 1, 2, 1, 3, 1)[j]] + 12, .7, 46 if j % 3 == 0 else 36)
        pad(padp, b, nme, 6, 34, (56, 76)); cb.add(b, low(ps[0]), 6, 36)
        for q in (0, 3): pz.add(b + q, low(ps[0]) + (0 if q == 0 else 7), .5, 50); tb.add(b + q, TAMB, .2, 34)
        if i < 2 and not last: mel(hn, b, JULIUS68[i], 60, legato=.93, vib=True)
        if last: mel(hn, b, [("E4", 3), ("A3", 3)], 54, legato=.95, vib=True); timp.add(b, "A1", 2, 50)
    return s


def cue_all_safe(c):
    """Not one was lost (D major -> G major, 4/4): bright harp glissandi on each `splash_big`, pizz and a rising string
    line; the PROMISE theme's cadence (6-5-4-2 | 1) big in D with the wordless choir, violins, flute, glockenspiel and a
    timpani roll, its tonic landing on 'God kept His promise!' (pl_26); then rain on Malta: soft harp and celesta
    'raindrops' in G (pl_27); Publius's welcome by the fire (pl_28): the ISLAND tune on marimba with nylon guitar and
    congas."""
    s = S.Score(c, 100, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -9, .5, lp=6000, human=.006)
    fl = P(s, "flute", FLUTE, -7, .45, human=.006)
    choir = P(s, "choir ah", CHOIR, -12, .65, lp=5000)
    mar = P(s, "marimba (tune)", MARIMBA, 1, .35, human=.004)
    marc = P(s, "marimba (comp)", MARIMBA, -4, .35, human=.004)
    gtr = P(s, "nylon guitar", NYLON, -10, .3)
    harp = P(s, "harp", HARP, -6, .5)
    cel = P(s, "celesta", CELESTA, -11, .55)
    gl = P(s, "glockenspiel", GLOCK, -9, .55)
    padp = P(s, "strings", SLOW_STR, -10, .5, lp=3400)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    timp = P(s, "timpani", TIMPANI, -8, .35)
    dr = P(s, "congas", DRUMS, -3, .18, human=.004)
    q_p = bar_at(s, n, lb(s, c, "pl_26"), 3, lo=1, hi=max(1, n - 4)) - 1
    q_p = int(np.clip(q_p, 1, max(1, n - 4)))
    q_r = bar_at(s, n, lb(s, c, "pl_27"), q_p + 2, lo=q_p + 2, hi=max(q_p + 2, n - 2))
    q_i = bar_at(s, n, lb(s, c, "pl_28"), n - 2, lo=q_r + 1, hi=max(q_r + 1, n - 1))
    for t in c.all("sfx", id="splash_big"):
        bt = s.at(t)
        if bt is not None and bt < q_p * 4: gliss(harp, bt, [note(p) for p in D_UP[2:]], .05, 42, 1.4)
    for bar in range(q_p):
        b = bar * 4; nme = ("D", "G", "A", "D")[bar % 4]; ps = chord(nme)
        pad(padp, b, nme, 4, 36, (56, 80)); cb.add(b, low(ps[0]), 4, 34)
        for j in range(8): pz.add(b + j * .5, ps[(0, 1, 2, 3, 2, 3, 2, 1)[j]], .25, 48 if j % 2 == 0 else 38)
        S.run(vln, b, [ps[i % 4] + 12 * (1 + i // 4) for i in range(8)], .5, 40, .6)
    for i, k in enumerate((6, 7)):
        b = (q_p + i) * 4
        hm = [(TO_D[h], d) for h, d in PROMISE_HARM[k]]
        def acc(bb, nme, d):
            ps = chord(nme)
            pad(padp, bb, nme, d, 44, (76, 104)); cb.add(bb, low(ps[0]), d, 40)
            choir.chord(bb, [ps[2] + 12, ps[3] + 12, ps[1] + 12], d + .2, 46); choir.cc(bb, 11, 96)
            arp(harp, bb, nme, d, 42, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))
        segs(b, hm, acc)
        items = shift_items(PROMISE[k], -5)
        mel(vln, b, items, 62, legato=.97, vib=True); mel(fl, b, items, 58, legato=.95, vib=True, shift=12)
        gl.add(b, note(items[0][0]) + 12, 2, 42)
        if k == 6: S.roll(timp, b + 2, b + 4, "A1", 30, 62, step=.125)
        else:
            timp.add(b, "D2", 2, 66); gliss(harp, b, [note(p) + 12 for p in D_UP[3:]], .07, 46, 2)
            glints(gl, b + 1, ["D7", "F#7", "A7"], .3, 36, 2)
    for i, bar in enumerate(range(q_p + 2, q_r)):
        b = bar * 4; pad(padp, b, "D", 4, 36, (60, 74)); cb.add(b, "D2", 4, 32); arp(harp, b, "D", 4, 34, step=1)
    drops = ["D6", "B5", "G6", "E6", "A5", "D6", "B6", "G5"]
    for i, bar in enumerate(range(q_r, q_i)):
        b = bar * 4; nme = ("G", "Em", "C", "D")[i % 4]; ps = chord(nme)
        pad(padp, b, nme, 4, 28, (44, 58)); cb.add(b, low(ps[0]), 4, 26)
        for j in range(4): cel.add(b + j + (.5 if j % 2 else 0), drops[(i * 4 + j) % 8], 1.2, 30 - 2 * (j % 2))
        harp.add(b, ps[2] + 12, 3, 30); harp.add(b + 2, ps[3] + 12, 2, 26)
    for i, k in enumerate(last_bars(n - q_i, [0, 1, 2, 3])):
        b = (q_i + i) * 4
        hm = [("G", 4)] if k is None else ISLAND_HARM[k]
        segs(b, hm, island_bed(marc, gtr, cb, dr, padp, .85 if i == 0 else 1.0))
        if k is not None: mel(mar, b, ISLAND[k], 58, legato=.6)
    return s


def cue_snake_fire(c):
    """A snake in the fire (G major / E minor, 4/4): the ISLAND groove, light, while Paul gathers sticks (pl_29); at
    `snake_hiss` a comic sting: a bassoon slithers down chromatically over staccato pizz in E minor, a xylophone shiver
    for Publius's 'Oh no!'; `fire_flare` (Paul shakes it off): a harp sweep up; 'Everyone waited and waited...' (pl_31):
    a tick-tock of wood blocks and pizz with a clarinet creeping up a note a bar; 'He's really fine!' (pl_32): a bright
    marimba run back to the ISLAND tune; Paul's answer (pl_33): the PROMISE theme's last bars, warm, on strings and flute."""
    s = S.Score(c, 104, 4); n = s.bars
    mar = P(s, "marimba (tune)", MARIMBA, 1, .35, human=.004)
    marc = P(s, "marimba (comp)", MARIMBA, -5, .35, human=.004)
    gtr = P(s, "nylon guitar", NYLON, -11, .3)
    bsn = P(s, "bassoon (snake)", BASSOON, -5, .3, human=.004)
    cl = P(s, "clarinet (waiting)", CLARINET, -8, .4, lp=3200, human=.006)
    xy = P(s, "xylophone", XYLO, -12, .35)
    vln = P(s, "violins", STRINGS, -10, .5, lp=5500, human=.006)
    fl = P(s, "flute", FLUTE, -7, .45, human=.006)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -8, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    dr = P(s, "congas", DRUMS, -3, .18, human=.004)
    wb = P(s, "wood blocks", DRUMS, -3, .15, human=.003)
    hs = eb(s, c, "snake_hiss"); fb = eb(s, c, "fire_flare")
    q_s = bar_of(s, n, hs, max(1, n // 4), lo=1, hi=max(1, n - 6))
    q_w = bar_at(s, n, lb(s, c, "pl_31"), q_s + 3, lo=q_s + 1, hi=max(q_s + 1, n - 4))
    q_f = bar_at(s, n, lb(s, c, "pl_32"), q_w + 3, lo=q_w + 1, hi=max(q_w + 1, n - 3))
    q_g = bar_at(s, n, lb(s, c, "pl_33"), n - 2, lo=q_f + 1, hi=max(q_f + 1, n - 1))
    hs = q_s * 4 + 1 if hs is None else hs
    for bar in range(q_s + 1):
        b = bar * 4; k = bar % 4
        if b >= hs - .05: break
        end = min(b + 4, hs)
        segs(b, ISLAND_HARM[k], lambda bb, nme, d, end=end: island_bed(marc, gtr, cb, dr, padp, .8)(bb, nme, min(d, end - bb))
             if bb < end else None)
        items = []; t = 0
        for p_, d in ISLAND[k]:
            if b + t >= end - .05: break
            items.append((p_, min(d, end - b - t))); t += d
        mel(mar, b, items, 52, legato=.6)
    SLITHER = [("B3", .5), ("A#3", .5), ("A3", .5), ("G#3", .5), ("G3", 1), ("F#3", 1)]
    mel(bsn, hs + .2, SLITHER, 58, legato=.85)
    for j in range(6): pz.add(hs + .2 + j * .5, ("E3", "B2")[j % 2], .25, 48)
    sb = math.ceil(hs + 4.2)
    pb = lb(s, c, "pl_30")
    if pb is not None:
        for j in range(10): xy.add(pb + .2 + j * .12, ("B5", "C6")[j % 2], .15, 40 - 2 * j)
    end_sting = fb if fb is not None else q_w * 4
    b = sb
    while b < min(end_sting, q_w * 4) - .5:
        nme = "Em" if int(b) % 8 < 4 else "B7"; ps = chord(nme)
        for q in range(4):
            if b + q < end_sting: pz.add(b + q, low(ps[0]) if q % 2 == 0 else ps[1], .25, 44 if q % 2 == 0 else 36)
        pad(padp, b, nme, min(4, end_sting - b), 26, (44, 58)); b += 4
    if fb is not None:
        gliss(harp, fb, [note(p) for p in G_UP[2:]], .05, 44, 1.5); xy.add(fb + .6, "G6", .3, 44)
    WAIT_H = ["C", "D", "Em", "D"]; WAIT = ["E4", "F#4", "G4", "A4"]
    for i, bar in enumerate(range(q_w, q_f)):
        b = bar * 4; nme = WAIT_H[i % 4]; ps = chord(nme)
        for q in range(4):
            wb.add(b + q, HI_WOOD if q % 2 == 0 else LO_WOOD, .2, 40 if q % 2 == 0 else 32)
            pz.add(b + q, low(ps[0]) if q % 2 == 0 else ps[1], .25, 40)
        cl.add(b, WAIT[i % 4], 3.8, 44 + 2 * i)
        pad(padp, b, nme, 4, 24, (40, 54))
    for i, bar in enumerate(range(q_f, q_g)):
        b = bar * 4; k = i % 4
        if i == 0: S.run(mar, b, [note(p) for p in ("G4", "B4", "D5", "G5", "B5", "D6")], .17, 46, .5)
        segs(b, ISLAND_HARM[k], island_bed(marc, gtr, cb, dr, padp, 1.0))
        mel(mar, b + (1 if i == 0 else 0), ISLAND[k] if i else ISLAND[k][2:], 58, legato=.6)
    for i, k in enumerate(last_bars(n - q_g, [4, 5, 6, 7])):
        b = (q_g + i) * 4
        hm = [("G", 4)] if k is None else PROMISE_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 36, (58, 80)), cb.add(bb, low(chord(nme)[0]), d, 32),
                                         arp(harp, bb, nme, d, 36, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))))
        if k is None: continue
        mel(vln, b, PROMISE[k], 56, legato=.97, vib=True); mel(fl, b, PROMISE[k], 48, legato=.95, vib=True, shift=12)
    return s


def cue_healing(c):
    """Paul prays (B minor -> G major, 4/4, slow): Publius asks for help: soft choir and a cello sigh over Bm G Em F#
    (pl_34); Paul's prayer (pl_35): a hushed G pad, slow harp and one long flute note; at `sparkle_up` the healing
    blooms: a harp sweep, celesta, and the PROMISE theme's last bars on violins and flute with the choir."""
    s = S.Score(c, 66, 4); n = s.bars
    vc = P(s, "cello (worry)", CELLO, -6, .45, lp=2400, human=.008)
    vln = P(s, "violins", STRINGS, -10, .55, lp=5500, human=.006)
    fl = P(s, "flute", FLUTE, -8, .5, human=.006)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -9, .55, lp=2800)
    harp = P(s, "harp", HARP, -7, .5)
    cel = P(s, "celesta", CELESTA, -11, .6)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=800)
    sp = eb(s, c, "sparkle_up")
    q_p = bar_at(s, n, lb(s, c, "pl_35"), max(1, n // 3), lo=1, hi=max(1, n - 2))
    q_h = bar_of(s, n, sp, n - 2, lo=q_p, hi=max(q_p, n - 1))
    SIGH = [[("F#3", 1.5), ("E3", .5), ("D3", 2)], [("D3", 1), ("E3", 1), ("B2", 2)], [("G3", 1.5), ("F#3", .5), ("E3", 2)],
            [("C#3", 4)]]
    for bar in range(q_p):
        b = bar * 4; nme = ("Bm", "G", "Em", "F#")[bar % 4]
        mel(vc, b, SIGH[bar % 4], 48, legato=.97, vib=True)
        pad(padp, b, nme, 4, 28, (42, 58)); cb.add(b, low(chord(nme)[0]), 4, 26)
        oohs.chord(b, [chord(nme)[1] + 12, chord(nme)[3]], 4.2, 28)
    for i, bar in enumerate(range(q_p, q_h)):
        b = bar * 4; nme = ("G", "C")[i % 2]
        pad(padp, b, nme, 4, 28, (40, 54)); cb.add(b, low(chord(nme)[0]), 4, 26)
        harp.add(b, chord(nme)[1] + 12, 3, 28); harp.add(b + 2, chord(nme)[3] + 12, 2, 24)
        if i == 0: fl.add(b + 1, "D5", 6, 36)
    if sp is not None:
        gliss(harp, sp, [note(p) + 12 for p in G_UP[3:]], .07, 44, 2.2); glints(cel, sp + .5, ["G6", "B6", "D7", "G7"], .3, 40)
    for i, k in enumerate(last_bars(n - q_h, [5, 6, 7])):
        b = (q_h + i) * 4
        hm = [("G", 4)] if k is None else PROMISE_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 36, (58, 82)), cb.add(bb, low(chord(nme)[0]), d, 32),
                                         oohs.chord(bb, [chord(nme)[2] + 12, chord(nme)[3] + 12], d + .2, 34),
                                         arp(harp, bb, nme, d, 36, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))))
        if k is None: continue
        mel(vln, b, PROMISE[k], 54, legato=.97, vib=True); mel(fl, b, PROMISE[k], 46, legato=.95, vib=True, shift=12)
        mel(cel, b, PROMISE[k], 28, legato=.9, shift=12)
    return s


def cue_promise_finale(c):
    """God keeps His promises (D major, 6/8): the SAIL theme with the whole band (flute and violins, accordion
    off-beats, harp, pizz, tambourine, glockenspiel) as they sail on to Rome (pl_37); for Paul's last words (pl_38) the
    PROMISE theme in 6/8 (PROMISE68, in D) on violins with the choir and the flute an octave up; a held D with a harp
    roll, glockenspiel and triangle under the closing cheer."""
    s = S.Score(c, 186, 6); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .4, human=.005)
    vln = P(s, "violins", STRINGS, -9, .5, lp=6000, human=.006)
    acc = P(s, "accordion", ACCORDION, -8, .3, lp=3200)
    acc_t = P(s, "accordion (tune)", ACCORDION, -10, .3, lp=3200)
    choir = P(s, "choir ooh", OOHS, -16, .65, lp=4500)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=3400)
    pz = P(s, "pizz", PIZZ, -10, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    tb = P(s, "tambourine", DRUMS, -2, .2, human=.003)
    tri = P(s, "triangle", DRUMS, 0, .4, human=.003)
    q_p = bar_at(s, n, lb(s, c, "pl_38"), n // 2, lo=2, hi=max(2, n - 3))
    for i, k in enumerate(last_bars(q_p, [0, 1, 2, 3, 4, 5, 6, 7][:max(4, q_p)] if q_p <= 8 else list(range(8)))):
        b = i * 6
        hm = [("D", 6)] if k is None else SAIL_HARM[k]
        segs(b, hm, sea_bed(harp, pz, cb, acc, padp, 1.0))
        for q in (0, 3): tb.add(b + q, TAMB, .2, 40 if q == 0 else 30)
        if k is None: continue
        mel(fl, b, SAIL[k], 60, legato=.92, vib=True); mel(acc_t, b, SAIL[k], 40, legato=.9, shift=-12)
        if i >= 2: mel(vln, b, SAIL[k], 46, legato=.95, vib=True, shift=-12)
        if k in (0, 4): gl.add(b, note(SAIL[k][0][0]) + 12, 2, 36)
    pseq = list(range(8))
    for i, k in enumerate(last_bars(n - q_p, pseq)):
        b = (q_p + i) * 6; last = q_p + i == n - 1
        hm = [("D", 6)] if k is None else [(TO_D[h], d) for h, d in PROMISE68_HARM[k]]
        def acc_(bb, nme, d, last=last):
            sea_bed(harp, pz, cb, None if last else acc, padp, 1.0)(bb, nme, d)
            choir.chord(bb, [chord(nme)[1] + 12, chord(nme)[2] + 12, chord(nme)[3] + 12], d + .2, 40)
        segs(b, hm, acc_)
        if not last:
            for q in (0, 3): tb.add(b + q, TAMB, .2, 40 if q == 0 else 30)
        if k is None: continue
        items = shift_items(PROMISE68[k], -5)
        mel(vln, b, items, 60, legato=.97, vib=True); mel(fl, b, items, 56, legato=.95, vib=True, shift=12)
    fe = (n - 1) * 6; ps = chord("D")
    gliss(harp, fe, [note(p) for p in ("D3", "A3", "D4", "F#4", "A4", "D5", "F#5", "A5", "D6")], .2, 48, 4)
    glints(gl, fe + 1, ["D6", "F#6", "A6", "D7"], .6, 42, 3); tri.add(fe, TRIANGLE, 4, 44)
    cb.add(fe, "D2", 6, 44)
    return s


# =============================================================================================== loop sections
ORIG_VAMP = S.add_vamp


def add_vamp(s, chord_name, style, need):
    """Saul's add_vamp, plus two styles of this pack (same rules: identical, un-humanised repeats of >= 4 s):
    storm = a held low pad with a soft timpani pulse and tremolo strings; isle = marimba broken chords, nylon off-beats,
    soft congas (Malta)."""
    if style not in ("storm", "isle"):
        return ORIG_VAMP(s, chord_name, style, need)
    bpb = s.bpb; nb = max(1, math.ceil(S.VAMP_MIN_SEC / s.sec(bpb) - 1e-6)); Lb = nb * bpb; L = s.sec(Lb)
    reps = max(4, math.ceil((need - s.span + 2.5) / L) + 2)
    v = dict(human=0.0, vel_sd=0.0)
    padp = P(s, "vamp pad", SLOW_STR, -7, .5, lp=2600, **v)
    cb = P(s, "vamp bass", CBASS, -14, .3, lp=800, **v)
    extra = {}
    if style == "storm":
        extra["timp"] = P(s, "vamp timpani", TIMPANI, -10, .35, **v)
        extra["trem"] = P(s, "vamp tremolo", TREM_STR, -14, .5, lp=3500, **v)
    else:
        extra["mar"] = P(s, "vamp marimba", MARIMBA, -5, .35, **v)
        extra["gtr"] = P(s, "vamp guitar", NYLON, -12, .3, **v)
        extra["dr"] = P(s, "vamp congas", DRUMS, -6, .18, **v)
    for p_ in [padp, cb] + list(extra.values()): p_.vamp = True
    ps = chord(chord_name); b0 = s.bars * bpb
    for r in range(reps):
        b = b0 + r * Lb
        padp.chord(b, ps[1:], Lb + .3, 34 if style == "storm" else 30); padp.cc(b, 11, 90)
        cb.add(b, low(ps[0]), Lb + .2, 38)
        if style == "storm":
            extra["trem"].chord(b, [ps[1] + 12, ps[2] + 12], Lb + .3, 28); extra["trem"].cc(b, 11, 80)
        for bar in range(nb):
            bb = b + bar * bpb
            if style == "storm":
                for q in range(0, bpb, 2): extra["timp"].add(bb + q, low(ps[0]) if low(ps[0]) < note("C3") else ps[0] - 12, .8, 34 if q == 0 else 26)
            else:
                for j in range(int(bpb)):
                    extra["gtr"].chord(bb + j + .5, ps[1:], .3, 32)
                    extra["mar"].add(bb + j, ps[(0, 2, 1, 3)[j % 4]] + 12, .8, 30 if j % 2 == 0 else 24)
                me.groove(extra["dr"], bb, "D.tk.tk."[:int(bpb * 2)], .5, KIT, .4)
    s.secs = s.span + reps * L + 2.5
    s.vamp = dict(start=s.span, secs=L, reps=reps, bars=nb, chord=chord_name, style=style)


S.add_vamp = add_vamp


def render_cue(tl, name, c, need):
    """music_nativity.render_cue, unchanged (nativity's loop hand-over fix: the first loop repeat is the bed as rendered,
    cross-faded (30 ms) into the tiled loop at loopStart, so no one-sample jump at the span end or at loopStart)."""
    mp = S.mp
    me.seed(f"{SID}/" + name); ctx = S.Ctx(tl, name, c["t"], c["span"], c["secs"], c["last"])
    sc = S.MUSIC[name](ctx)
    S.add_vamp(sc, *S.VAMP[name], need); vp = sc.vamp
    main, vamp = S.render_split(sc)
    main = me.hp(me.fit(main, sc.secs, fade_out=0), 45); vamp = me.hp(me.fit(vamp, sc.secs, fade_out=0), 45)
    main, vamp = mp.pocket(main), mp.pocket(vamp)
    hits = [t - c["t"] for kind, ids in (("sfx", S.HIT_SFX), ("fx", S.HIT_FX)) for e in tl[kind] if e["id"] in ids
            and (name, e["id"]) not in S.NO_SWELL for t in [e["t"]] if 0 <= t - c["t"] <= c["span"]]
    end_at = sc.sec(sc.bars * sc.bpb - 2) if name in S.END_SWELL else None
    main = main * mp.underscore(len(main), hits, end_at=end_at)
    if name in S.DIPS:
        sp = [(l["t"] - c["t"] - .2, l["t"] + l["clip"] - c["t"] + .2, db) for lid, db in S.DIPS[name]
              for l in tl["lines"] if l["id"] == lid]
        main = main * mp.dips(len(main), sp)
    if c["t"] > 0.5: kf = int(.3 * SR); main[:kf] *= np.linspace(0, 1, kf) ** 1.5
    n = len(main)
    ns, ls, le = int(c["span"] * SR), int(round((vp["start"] + vp["secs"]) * SR)), int(round((vp["start"] + 2 * vp["secs"]) * SR))
    L = le - ls; kx = int(.03 * SR); w = np.linspace(0, 1, kx)
    T = vamp[ls:le].copy(); T[:kx] = vamp[le:le + kx] * (1 - w) + vamp[ls:ls + kx] * w
    vs = np.zeros(n); p0 = ls - L
    vs[p0:ls] = vamp[p0:ls]
    vs[ls - kx:ls] = vamp[ls - kx:ls] * (1 - w) + vamp[le - kx:le] * w
    for j in range(1, (n - p0) // L + 1):
        q = p0 + j * L; m_ = min(L, n - q)
        if m_ > 0: vs[q:q + m_] = T[:m_]
    kf = int(.5 * SR); main[ls - kf:ls] *= np.linspace(1, 0, kf) ** 2; main[ls:] = 0
    target = S.CUE_LUFS.get(name, S.SPAN_LUFS)
    gm = target - S.lufs_of(main[:ns])["lufs"]
    gv = target + S.VAMP_REL_DB - S.lufs_of(T)["lufs"]
    for _ in range(3):
        x = main * 10 ** (gm / 20) + vs * 10 ** (gv / 20)
        if S.lufs_of(x)["truePeak"] <= -1.3: break
        cl = 10 ** (-1.6 / 20); x = np.tanh(x / cl) * cl
        err = target - S.lufs_of(x[:ns])["lufs"]
        if abs(err) < .1: break
        gm += err
    k = int(2.5 * SR); x[-k:] *= np.linspace(1, 0, k) ** 2
    path = f"{S.MUSIC_DIR}/{name}.wav"; me.write_wav(path, x); m = me.measure(path)
    m_span, m_loop = S.lufs_of(x[:ns]), S.lufs_of(x[ls:le])
    r = dict(secs=round(len(x) / SR, 3), loopStart=round(ls / SR, 6), loopEnd=round(le / SR, 6), loopStartSample=ls,
             loopEndSample=le, loopFromSec=round(vp["start"], 3), key=S.KEYS[name], meter=S.METER.get(name, "4/4"),
             bars=sc.bars, bpm=round(sc.bpm, 1), loopBars=vp["bars"], loopChord=vp["chord"],
             lufs=round(m_span["lufs"], 1), loopLufs=round(m_loop["lufs"], 1), truePeak=round(m["truePeak"], 1),
             samplePeak=round(m["samplePeak"], 1), composedFor=c["t"], composedSpan=c["span"])
    r.update(S.loop_check(x, ls, le))
    d = np.abs(np.diff(x[max(0, ns - 2000):ns + 2000])); r["spanEndStep"] = round(float(d.max() / (np.median(d) + 1e-9)), 1)
    S.clean_tmp()
    return r


S.render_cue = render_cue

S.MUSIC = {"to_rome": cue_to_rome, "brave_paul": cue_brave_paul, "the_warning": cue_the_warning,
           "big_storm": cue_big_storm, "night_angel": cue_night_angel, "take_heart": cue_take_heart,
           "bread_at_dawn": cue_bread_at_dawn, "aground": cue_aground, "all_safe": cue_all_safe,
           "snake_fire": cue_snake_fire, "healing": cue_healing, "promise_finale": cue_promise_finale}
S.VAMP = {"to_rome": ("D", "bed"), "brave_paul": ("G", "bed"), "the_warning": ("A", "hush"),
          "big_storm": ("Dm", "storm"), "night_angel": ("D", "choir"), "take_heart": ("G", "bed"),
          "bread_at_dawn": ("G", "bed"), "aground": ("A", "hush"), "all_safe": ("G", "isle"),
          "snake_fire": ("G", "isle"), "healing": ("G", "choir"), "promise_finale": ("D", "choir")}
S.METER = {"to_rome": "6/8", "aground": "6/8", "promise_finale": "6/8"}
S.KEYS = {"to_rome": "D major", "brave_paul": "G major", "the_warning": "B minor -> D minor (ends on A)",
          "big_storm": "D minor", "night_angel": "D minor -> D major", "take_heart": "G major",
          "bread_at_dawn": "G major", "aground": "D major (ends on A)", "all_safe": "D major -> G major",
          "snake_fire": "G major / E minor", "healing": "B minor -> G major", "promise_finale": "D major"}
S.CUE_NOTES = {
    "to_rome": "SAIL (6/8) on flute over the rolling band (harp, pizz, accordion off-beats, strings); a cello takes the tune under 'Paul was locked up'.",
    "brave_paul": "Soft on-board march (pizz, hand drum, harp); JULIUS's horn call; the PROMISE theme's second half rises on violins + flute for Paul's promise.",
    "the_warning": "Autumn clarinet (Bm); Paul's warning on cello; the captain's staccato bassoon BOAST + xylophone 'ha-ha'; Julius's call, then SAIL in D minor on low strings, ending on A.",
    "big_storm": "Driving cello ostinato, timpani, violin swirls, horns on HERO (SAIL head in D minor); trombone 'heave-ho' stabs; timpani hit on `cargo_splash`; thins to held strings + a hopeful oboe, ends on A.",
    "night_angel": "Prayer in D minor (clarinet, slow harp, low strings); at `angel_shimmer` tremolo, harp glissando, choir glow in D and the angel's call on celesta + flute.",
    "take_heart": "The whole PROMISE theme: flute, then violins + flute 8va; bassoon 'really?' after the captain; horn doubles the tune for Julius.",
    "bread_at_dawn": "Dawn glints, the PROMISE first phrase as a hushed hymn (violins, string + choir chorale); after `bread_break` the second phrase bright on flute, pizz and glockenspiel.",
    "aground": "SAIL fast and bright (flute, xylophone, tambourine); `wood_crunch` stops the band (timpani bonk, bassoon slide down); tremolo Bm/F# and a roll to `crash_wave`; Julius's call over driving strings, ends on A.",
    "all_safe": "Harp glissandi on the splashes; PROMISE cadence big in D with choir, violins, flute, glockenspiel, timpani on 'God kept His promise!'; rain-drop celesta in G; the ISLAND tune on marimba for the welcome.",
    "snake_fire": "ISLAND groove; `snake_hiss`: bassoon slither + pizz in E minor, xylophone shiver; harp sweep on `fire_flare`; tick-tock waiting with a creeping clarinet; marimba run for 'He's fine!'; PROMISE close for Paul's answer.",
    "healing": "Cello sigh + choir in B minor for Publius; hushed G pad for the prayer; at `sparkle_up` harp sweep, celesta and the PROMISE cadence on violins + flute.",
    "promise_finale": "SAIL with the whole band (flute, accordion, violins, harp, pizz, tambourine, glockenspiel); PROMISE in 6/8 with the choir for Paul's last words; held D, harp roll, glockenspiel, triangle.",
}
S.CUE_LUFS = {"night_angel": -20.8, "healing": -20.8, "bread_at_dawn": -20.6, "the_warning": -20.3,
              "big_storm": -19.5, "all_safe": -19.6, "promise_finale": -19.5, "aground": -19.8}
S.HIT_SFX = set()
S.HIT_FX = set()
S.NO_SWELL = set()
S.AFTER_LINE = {}
S.END_SWELL = {"promise_finale"}
# extra dips under the lines that measured worst in the first full zh preview (2026-12-02): pl_26 6.4 dB (the
# PROMISE cadence with choir lands on it), pl_33 7.6, pl_11 8.2 (the captain shouts over the storm)
S.DIPS = {"all_safe": [("pl_26", -5.0)], "snake_fire": [("pl_33", -3.0)], "big_storm": [("pl_11", -2.5)]}
S.HIT_ROWS_SFX = {"belly_pat", "cargo_splash", "angel_shimmer", "bread_break", "wood_crunch", "crash_wave",
                  "splash_big", "snake_hiss", "fire_flare", "sparkle_up"}
S.HIT_ROWS_FX = {"descend_light", "golden_rays"}


# =============================================================================================== sound effects
R = lambda: me.RNG
hz = S.note_hz
noise = lambda n: me.noise(n)
WRAP = 0.6


def make_loop(y, secs):
    """y is secs + WRAP long; fold the overhang onto the start so the end flows into the beginning (music_jonah's)."""
    n, k = int(secs * SR), int(WRAP * SR); out = y[:n].copy(); w = np.linspace(0, 1, k)
    out[:k] = y[:k] * np.sqrt(w) + y[n:n + k] * np.sqrt(1 - w)
    return out


def drops(n, count, t0, t1, amp, lo, hi, tau):
    """Scattered drop / foam ticks: short band-passed noise bursts."""
    y = np.zeros(n)
    for _ in range(count):
        m = int(.03 * SR); at = R().uniform(t0, t1)
        f = R().uniform(lo, hi)
        d = me.bp(noise(m), f * .7, min(f * 1.4, 18000)) * me.env_exp(m, tau * R().uniform(.6, 1.4))
        me.place(y, d * amp * R().uniform(.3, 1.0), at)
    return y


def ocean_bed(secs):
    n = int(secs * SR); t = np.arange(n) / SR
    swell = .55 + .45 * (.5 + .5 * np.sin(2 * np.pi * t / 5.3 + R().uniform(0, 6))) * (.7 + .3 * me.smooth_rand(n, .3, 0, 1))
    wash = me.lp(noise(n), 520) * swell
    foam = me.bp(noise(n), 1400, 6500) * np.clip(swell - .55, 0, 1) ** 1.6 * 1.3
    lap = drops(n, int(secs * 10), 0, secs - .05, .25, 600, 2500, .01)
    return wash * .9 + foam * .35 + lap


def sfx_waves_loop(ctx):
    """the open sea, 12 s seamless loop: a low wash rising and falling on a 5.3 s swell, foam hiss on each crest, soft
    lapping ticks against the hull; wrap-folded so the end flows into the start"""
    return make_loop(me.lp(ocean_bed(12.0 + WRAP), 7000), 12.0)


def rain_bed(secs):
    n = int(secs * SR)
    hiss = me.hp(me.lp(noise(n), 9000), 900) * .45
    wash = me.bp(noise(n), 250, 1100) * .3
    pat = drops(n, int(secs * 110), 0, secs - .05, .5, 1800, 8000, .003)
    big = drops(n, int(secs * 12), 0, secs - .05, .8, 500, 2200, .012)
    return (hiss + wash) * (1 + .07 * me.smooth_rand(n, .5)) + pat * .5 + big * .35


def sfx_rain_loop(ctx):
    """steady rain, 10 s seamless loop: hiss, a low wash, a patter of tiny drops and bigger plinks, slow gusts;
    wrap-folded"""
    return make_loop(rain_bed(10.0 + WRAP), 10.0)


def crackle_bed(secs):
    n = int(secs * SR); rng = R()
    y = me.bp(noise(n), 150, 1100) * (.4 + .6 * me.smooth_rand(n, 3, 0, 1)) * .22
    y += me.bp(noise(n), 2000, 6000) * .015 * me.smooth_rand(n, 5, 0, 1)
    tt = .02
    while tt < secs - .05:
        for j in range(int(rng.integers(1, 4))):
            m = int(.015 * SR); e = me.env_exp(m, rng.uniform(.0008, .0028))
            me.place(y, me.bp(noise(m), rng.uniform(1600, 3000), rng.uniform(5500, 9000)) * e * rng.uniform(.3, 1.0),
                     tt + j * rng.uniform(.008, .035))
        if rng.random() < .22:
            m = int(.05 * SR); me.place(y, me.bp(noise(m), 300, 1200) * me.env_exp(m, .012) * rng.uniform(.3, .6), tt + .05)
        tt += rng.exponential(.14) + .03
    return y


def sfx_fire_crackle(ctx):
    """a beach campfire, 8 s seamless loop: a soft breathing flame (band-passed noise with a slow random level), a faint
    hiss, small crackles (1-3 ms pops of 2-8 kHz noise, in ones to threes) and softer low pops; wrap-folded"""
    return make_loop(me.room(crackle_bed(8.0 + WRAP), "room", .12)[:int((8.0 + WRAP) * SR)], 8.0)


def gull_call(d, f_top, f_end, rasp=.35):
    m = int(d * SR); t = np.arange(m) / SR; u = t / d
    f0 = np.interp(u, [0, .18, .55, 1], [f_end * .9, f_top, f_top * .93, f_end])
    ph = 2 * np.pi * np.cumsum(f0) / SR
    y = np.sin(ph) + .45 * np.sin(2 * ph) + .2 * np.sin(3 * ph)
    y *= 1 + rasp * np.sin(2 * np.pi * 55 * t)
    return y * np.sin(np.pi * np.clip(u, 0, 1)) ** .6 * np.minimum(1, t / .01)


def sfx_gulls(ctx):
    """two far-off seagulls: a 'kyow-kyow-kyow' (f0 glides up to ~1.6 kHz and falls back, a little 55 Hz rasp) and a
    softer answer, high-passed and set back in the air; 2.6 s"""
    secs = 2.6; n = int(secs * SR); y = np.zeros(n)
    for i, at in enumerate((.05, .32, .58)): me.place(y, gull_call(.24, 1650 - 40 * i, 1100), at)
    for i, at in enumerate((1.35, 1.62)): me.place(y, gull_call(.22, 1850, 1300) * .55, at)
    y = me.lp(me.hp(y, 700), 6500)
    return me.fit(me.room(y, "hall", .35), secs, fade_in=.005, fade_out=.5)


def pat(amp, f_body=105):
    m = int(.25 * SR); t = np.arange(m) / SR
    body = np.sin(2 * np.pi * (f_body + 40 * np.exp(-t / .02)) * t) * np.exp(-t / .07)
    slap = me.bp(noise(m), 900, 4000) * np.exp(-t / .006) * .6
    return (body + slap + me.lp(noise(m), 600) * np.exp(-t / .03) * .4) * amp * np.minimum(1, t / .001)


def sfx_belly_pat(ctx):
    """the captain pats his round belly: pat-pat ... pat (a round 105 Hz body thump with a soft skin slap), comic; 0.9 s"""
    secs = .9; n = int(secs * SR); y = np.zeros(n)
    for at, a, f in ((.02, 1.0, 105), (.2, .8, 112), (.48, .9, 98)): me.place(y, pat(a, f), at)
    return me.fit(me.room(y, "room", .12), secs, fade_in=.001, fade_out=.15)


def sfx_thunder(ctx):
    """thunder over the sea, rolling and a little far (child-friendly: no sharp crack): a soft-edged crack low-passed at
    2.5 kHz, a rumble of low noise rolling in three waves, a gentle 45 Hz body; 3.4 s"""
    secs = 3.4; n = int(secs * SR); t = np.arange(n) / SR
    crack = me.lp(noise(n), 2500) * np.exp(-t / .09) * np.minimum(1, t / .02) * .5
    roll = me.lp(noise(n), 220) * (1 + .7 * me.smooth_rand(n, 6, 0, 1))
    roll *= np.minimum(1, t / .12) * (np.exp(-t / 1.1) + .45 * np.exp(-((t - 1.2) / .35) ** 2) + .3 * np.exp(-((t - 2.0) / .4) ** 2))
    sub = np.sin(2 * np.pi * (48 - 10 * np.minimum(t, 2) / 2) * t) * np.minimum(1, t / .1) * np.exp(-t / 1.0) * .3
    y = crack + roll * 2.0 + sub
    return me.fit(me.room(y, "hall", .3), secs, fade_out=1.0)


def sfx_wind_howl(ctx):
    """the wild wind rushes down: a gust of band noise swelling and falling twice, a soft whistle (a resonance gliding
    450 -> 950 -> 600 Hz), never shrill; 4.6 s"""
    secs = 4.6; n = int(secs * SR); t = np.arange(n) / SR
    env = np.clip(t / .7, 0, 1) ** 1.5 * (.75 + .25 * np.sin(2 * np.pi * t / 2.1 - 1.2)) * np.clip((secs - t) / 1.4, 0, 1)
    gust = me.bp(noise(n), 220, 2200) * env * (1 + .3 * me.smooth_rand(n, 2.5))
    fw = np.interp(t, [0, 1.4, 2.6, secs], [450, 950, 700, 600]) * (1 + .02 * me.smooth_rand(n, 3))
    whistle = np.sin(2 * np.pi * np.cumsum(fw) / SR) * (.5 + .5 * me.smooth_rand(n, 4, 0, 1))
    y = gust + whistle * env * .12
    return me.fit(me.room(y, "hall", .2), secs, fade_in=.05, fade_out=.8)


def plonk(f0, f1, secs, amp):
    m = int(secs * SR); t = np.arange(m) / SR
    f = f1 + (f0 - f1) * np.exp(-t / (secs / 4))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (secs / 3)) * np.minimum(1, t / .002) * amp


def splash(secs, amp=1.0, body=(150, 70), bright=6000):
    n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    me.place(y, plonk(body[0], body[1], .25, .8 * amp), 0)
    burst = me.bp(noise(n), 400, bright) * np.minimum(1, t / .006) * np.exp(-t / .16) * amp
    fizz = me.bp(noise(n), 2500, 9000) * np.exp(-((t - .25) / .2) ** 2) * .25 * amp
    y += burst + fizz + drops(n, 14, .12, min(secs - .1, .9), .45 * amp, 900, 3500, .008)
    return y


def sfx_cargo_splash(ctx):
    """a sack goes over the side: a round 'ploonk' (150 -> 70 Hz), a short splash burst, foam fizz and a few droplets
    falling back; 1.4 s"""
    secs = 1.4
    return me.fit(me.room(splash(secs, 1.0, (150, 70), 6000), "room", .2), secs, fade_in=.001, fade_out=.4)


def sfx_angel_shimmer(ctx):
    """the angel appears (music_nativity.py's recipe, the same angel): a soft D-major glow (D6 F#6 A6 E7 sines, slow
    attack, gentle tremolo), small bells rising D4 -> D7 (pentatonic) and a breath of air, in a hall; 2.4 s"""
    secs = 2.4; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for p, a in (("D6", 1.0), ("F#6", .7), ("A6", .8), ("E7", .3)):
        ph = R().uniform(0, 6)
        y += a * np.sin(2 * np.pi * hz(p) * t + ph) * (1 + .3 * np.sin(2 * np.pi * 5.5 * t + ph))
    y *= np.minimum(1, t / .5) ** 2 * np.exp(-np.maximum(0, t - .8) / .6) * .22
    for i, p in enumerate(D_UP + ["E6", "F#6", "A6", "B6", "D7"]):
        b = me.partials(1.2, hz(p), [1, 2.76, 5.4], [1, .3, .1], [.45, .18, .07], strike=.04)
        me.place(y, b * (.25 + .35 * i / 16), .03 + i * .065)
    y += me.hp(noise(n), 6000) * np.exp(-((t - .9) / .5) ** 2) * .05
    return me.fit(me.room(me.lp(y, 10000), "hall", .4), secs, fade_in=.01, fade_out=.7)


def sfx_bread_break(ctx):
    """Paul breaks the loaf: a crusty tear (a soft 0.3 s rip of 0.8-3 kHz noise) dotted with two dozen tiny crust
    crackles (1-3 ms pops, 2-7 kHz), and a puff; 0.8 s"""
    secs = .8; n = int(secs * SR); t = np.arange(n) / SR
    rip = me.bp(noise(n), 800, 3000) * np.exp(-((t - .18) / .1) ** 2) * .5
    y = rip + drops(n, 26, .05, .38, 1.0, 2000, 7000, .0015)
    y += me.lp(noise(n), 900) * np.exp(-((t - .3) / .06) ** 2) * .15
    return me.fit(me.room(y, "room", .1), secs, fade_in=.002, fade_out=.25)


def sfx_crowd_cheer(ctx):
    """276 people cheer: the kit's crowd (22 formant voices 'yay' / 'wooo' / 'ah' with clapping hands, in a hall);
    4.0 s"""
    return me.sfx_cheer()


def creak(secs, f_stick, f_res, amp):
    """Stick-slip wood creak: a train of small impulses at f_stick (wobbling) through two wood resonances."""
    n = int(secs * SR); t = np.arange(n) / SR; x = np.zeros(n)
    fr = f_stick * (1 + .25 * me.smooth_rand(n, 4)); ph = np.cumsum(fr) / SR
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    x[idx] = R().uniform(.5, 1.0, len(idx))
    y = me.resonator(x, f_res, 120) + .6 * me.resonator(x, f_res * 2.3, 200)
    return y / (np.max(np.abs(y)) + 1e-9) * amp * np.sin(np.pi * np.clip(t / secs, 0, 1)) ** .5


def sfx_wood_crunch(ctx):
    """the ship runs onto the sand: a groaning wooden creak (stick-slip pulses through 420 / 970 Hz), a gritty crunch of
    sand and timber (band noise bursts) and a round wooden thud; big but a little comic; 1.8 s"""
    secs = 1.8; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    me.place(y, creak(.9, 24, 420, .6), .05)
    crunch = me.bp(noise(n), 300, 3500) * np.exp(-((t - .35) / .14) ** 2) * (1 + .8 * me.smooth_rand(n, 40, 0, 1)) * .5
    y += crunch + drops(n, 30, .2, .7, .5, 700, 3000, .006)
    k = int(.5 * SR); tk = np.arange(k) / SR
    th = np.sin(2 * np.pi * (75 + 50 * np.exp(-tk / .03)) * tk) * np.exp(-tk / .12) + me.bp(noise(k), 150, 900) * np.exp(-tk / .04) * .7
    me.place(y, th * .9, .3)
    return me.fit(me.room(y, "room", .2), secs, fade_in=.003, fade_out=.5)


def sfx_crash_wave(ctx):
    """a big wave breaks over the stern: water noise swelling up (300 -> 1500 Hz band rising), a broad crash, then foam
    hissing away with a few drops; no low boom; 3.0 s"""
    secs = 3.0; n = int(secs * SR); t = np.arange(n) / SR
    x = noise(n); u = np.clip(t / .65, 0, 1)
    rise = (me.bp(x, 200, 700) * (1 - u) + me.bp(x, 650, 3000) * u) * u ** 2 * np.clip((.78 - t) / .06, 0, 1)
    crash = me.bp(noise(n), 250, 7000) * np.exp(-np.maximum(0, t - .68) / .35) * np.clip((t - .66) / .04, 0, 1) * 1.2
    foam = me.bp(noise(n), 1800, 9000) * np.exp(-np.maximum(0, t - .9) / .9) * np.clip((t - .68) / .1, 0, 1) * .4
    y = rise * .8 + crash + foam + drops(n, 30, .8, 2.4, .35, 900, 4000, .008)
    return me.fit(me.room(me.lp(y, 9000), "hall", .25), secs, fade_in=.02, fade_out=.9)


def sfx_splash_big(ctx):
    """someone jumps into the sea (played three times, half a second apart): a lower 'ploonk' (120 -> 55 Hz), a splash
    burst and falling droplets; short so three can follow each other; 1.0 s"""
    secs = 1.0
    return me.fit(me.room(splash(secs, 1.0, (120, 55), 5000), "room", .18), secs, fade_in=.001, fade_out=.3)


def sfx_snake_hiss(ctx):
    """a small viper's hiss: a soft 'ssss' of 3-9 kHz noise with a little 17 Hz flutter, swelling and gone, then a tiny
    second 'ss'; short and a bit comic, never loud; 1.0 s"""
    secs = 1.0; n = int(secs * SR); t = np.arange(n) / SR
    env = np.clip(t / .08, 0, 1) * np.clip((.62 - t) / .2, 0, 1) + .5 * np.exp(-((t - .8) / .06) ** 2)
    y = me.bp(noise(n), 3000, 9000) * env * (1 + .35 * np.sin(2 * np.pi * 17 * t))
    return me.fit(me.room(y, "room", .08), secs, fade_in=.005, fade_out=.1)


def sfx_fire_flare(ctx):
    """the snake drops into the fire: a 'fwoomp' (a 70 Hz puff), a whoosh of noise opening from 400 Hz to 5 kHz in a
    quarter second, and a burst of crackles dying away; 1.5 s"""
    secs = 1.5; n = int(secs * SR); t = np.arange(n) / SR
    x = noise(n); u = np.clip(t / .25, 0, 1)
    wh = (me.lp(x, 400) * (1 - u) + me.lp(x, 5000) * u * .7) * np.minimum(1, t / .03) * np.exp(-t / .35)
    puff = np.sin(2 * np.pi * 70 * t) * np.exp(-t / .12) * np.minimum(1, t / .01) * .6
    y = wh + puff + crackle_bed(secs) * np.exp(-t / .5) * 1.5
    return me.fit(me.room(y, "room", .15), secs, fade_in=.003, fade_out=.4)


S.SFX = {"waves_loop": sfx_waves_loop, "gulls": sfx_gulls, "belly_pat": sfx_belly_pat, "thunder": sfx_thunder,
         "rain_loop": sfx_rain_loop, "wind_howl": sfx_wind_howl, "cargo_splash": sfx_cargo_splash,
         "angel_shimmer": sfx_angel_shimmer, "bread_break": sfx_bread_break, "crowd_cheer": sfx_crowd_cheer,
         "wood_crunch": sfx_wood_crunch, "crash_wave": sfx_crash_wave, "splash_big": sfx_splash_big,
         "fire_crackle": sfx_fire_crackle, "snake_hiss": sfx_snake_hiss, "fire_flare": sfx_fire_flare,
         "sparkle_up": S.sfx_sparkle_up}
S.SFX_SEED = {}
S.SFX_SHAPE = {"crowd_cheer": (1.5, .9)}      # the cheer at pl_25 runs into "God kept His promise!" (pl_26)
# recommended playback gain (dB); the files peak at -3 dBFS. Set 2026-12-02 from the engine mix of the zh play
# (effect vs music over the effect's loud frames, 100 Hz - 6 kHz): one-shots within about -5..+3 dB of the score,
# the loops under it (waves ~+1 under the quiet opening, fire ~-12).
S.SFX_GAIN = {"waves_loop": -23, "gulls": -18, "belly_pat": -10, "thunder": -11, "rain_loop": -20, "wind_howl": -14,
              "cargo_splash": -11, "angel_shimmer": -11, "bread_break": -12, "crowd_cheer": -11, "wood_crunch": -6,
              "crash_wave": -13, "splash_big": -9, "fire_crackle": -14, "snake_hiss": -12, "fire_flare": -9,
              "sparkle_up": -8}
S.SFX_NOTES = {k: " ".join(l.strip() for l in (f.__doc__ or k).strip().split("\n")) for k, f in S.SFX.items()}
S.LOOP_SECS = {"waves_loop": 12.0, "rain_loop": 10.0, "fire_crackle": 8.0}
# the engine has one loop player: a new loop replaces the old one; stopAtCue fades it when that cue starts
S.LOOP_STOP_CUE = {"waves_loop": "big_storm", "rain_loop": "night_angel", "fire_crackle": "healing"}
LOOP_FADE = {"waves_loop": 1.5, "rain_loop": 4.0, "fire_crackle": 3.0}

ORIG_BUILD_SFX = S.build_sfx


def build_sfx(tl):
    """Saul's build_sfx, then this pack's loop fade-outs and rule text in mix.json."""
    man = ORIG_BUILD_SFX(tl)
    p = f"{S.SFX_DIR}/mix.json"; d = json.load(open(p))
    for e in d["sfx"]:
        if e.get("loop"): e["fadeOutSec"] = LOOP_FADE.get(e["id"], 1.5)
    d["rule"] = ("Files peak at -3 dBFS (CONTRACT section 7). Play each one-shot at its timeline t with gainDb (recommended "
                 "mix level). Entries with loop: true are ambience beds: the whole file is a seamless loop (loopStart 0, "
                 "loopEnd = secs); start it at its t and loop it until the music cue named in stopAtCue starts (fade out "
                 "over fadeOutSec) or the next loop replaces it (the engine has one loop player). waves_loop stops at "
                 "big_storm (rain_loop starts there), rain_loop at night_angel (the storm's rain fades as the night "
                 "begins; its second start, on Malta, is replaced by fire_crackle), fire_crackle at healing.")
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
    for e in man:
        if e.get("loop"): e["fadeOutSec"] = LOOP_FADE.get(e["id"], 1.5)
    return man


S.build_sfx = build_sfx


# =============================================================================================== preview (partial voices)
def engine_mix(tl):
    """voice_margin.engine_mix, but with the engine's single loop player: a loop runs until the next loop starts (cut)
    or until its stopAtCue starts (linear fade over fadeOutSec)."""
    mx = {m["id"]: m for m in json.load(open(f"{S.SFX_DIR}/mix.json"))["sfx"]}
    loops = {k for k, m in mx.items() if m.get("loop")}
    mix = vm.engine_mix(SID, dict(tl, sfx=[e for e in tl["sfx"] if e["id"] not in loops]), "zh", S.MUSIC_DIR, S.SFX_DIR)
    ev = sorted([e for e in tl["sfx"] if e["id"] in loops], key=lambda e: e["t"])
    seq = sorted(tl["music"], key=lambda c: c["t"]); n = mix["n"]
    for i, e in enumerate(ev):
        m = mx[e["id"]]; x = vm.load(f"{S.SFX_DIR}/{e['id']}.wav"); g = 10 ** (m["gainDb"] / 20)
        cut = ev[i + 1]["t"] if i + 1 < len(ev) else tl["duration"] + 3
        stop = [c["t"] for c in seq if c["cue"] == m.get("stopAtCue") and c["t"] >= e["t"]]
        stop = stop[0] if stop and stop[0] < cut else None
        fade = m.get("fadeOutSec", 1.5)
        end = min(cut, stop + fade) if stop is not None else cut
        i0 = int(round(e["t"] * SR)); ln = max(0, min(n - i0, int((end - e["t"]) * SR)))
        y = np.tile(x, ln // len(x) + 1)[:ln] * g
        if stop is not None:
            fi = int((stop - e["t"]) * SR)
            if fi < ln: y[fi:] *= np.linspace(1, 0, ln - fi)
        mix["sfx"][i0:i0 + ln] += y
    return mix


def build_preview(tl):
    """Saul's preview, tolerant of missing voice clips while the voices are still being made (missing lines are silent
    and left out of the voice-over-bed table), with the single-loop-player model above."""
    vd = f"{S.LS}/audio/voice/zh"
    voiced = [l for l in tl["lines"] if os.path.exists(f"{vd}/{l['id']}.wav")]
    orig = vm.load
    vm.load = lambda p: np.zeros(1) if (not os.path.exists(p) and "/voice/" in p) else orig(p)
    try:
        mix = engine_mix(tl)
    finally:
        vm.load = orig
    rows = vm.table(dict(tl, lines=voiced), mix) if voiced else []
    out = (mix["voice"] + mix["music"] + mix["sfx"]).astype(np.float32)
    tmp = tempfile.mkdtemp() + "/mix.wav"; wavfile.write(tmp, SR, out)
    me.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "alimiter=limit=0.89:level=false",
            "-ac", "1", "-ar", str(SR), "-c:a", "libmp3lame", "-b:a", "96k", S.PREVIEW])
    m = me.measure(S.PREVIEW); S.clean_tmp()
    msg = ""
    if rows:
        med, worst = vm.summary(rows); msg = f"; voice over bed: median {med:.1f} dB, worst {worst}"
    print(f"preview {me.probe_secs(S.PREVIEW):.2f}s I={m['lufs']:.1f} LUFS TP={m['truePeak']:.1f} dBTP, "
          f"zh voice clips included: {len(voiced)}/{len(tl['lines'])}{msg}")
    return dict(secs=round(me.probe_secs(S.PREVIEW), 2), lufs=round(m["lufs"], 1), truePeak=round(m["truePeak"], 1),
                voices=len(voiced), lines=len(tl["lines"]), rows=rows)


S.build_preview = build_preview


def fix_rule():
    """cues.json's rule text names the script to rerun: point it at this one."""
    p = f"{S.MUSIC_DIR}/cues.json"
    if not os.path.exists(p): return
    d = json.load(open(p)); d["rule"] = d["rule"].replace("music_saul.py", "music_paul.py")
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--stems", action="store_true", help="print per-stem levels while rendering")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("PL_MUSIC_WORK", "/tmp/music_pj"), "paul"))
    a = ap.parse_args(); me.STEM_REPORT = a.stems
    os.makedirs(a.tmp, exist_ok=True)
    tempfile.tempdir = tempfile.mkdtemp(prefix=S.TMP_PREFIX, dir=a.tmp)
    atexit.register(shutil.rmtree, tempfile.tempdir, True)
    os.makedirs(S.MUSIC_DIR, exist_ok=True); os.makedirs(S.SFX_DIR, exist_ok=True)
    tl = vm.lang_timeline(SID, "zh")          # the play as the phone runs it in Chinese (re-timed to the zh clips)
    spans = [tl, json.load(open(f"{S.LS}/timeline.json"))]
    try:
        spans.append(vm.lang_timeline(SID, "en"))
    except Exception:  # en voices not finished yet: zh timing only
        pass
    longest = S.max_spans(spans)
    only = set(x for x in a.only.split(",") if x)
    cues = None if a.skip_music else S.build_music(tl, longest, only or None)
    fix_rule()
    sfx = None if a.skip_sfx else S.build_sfx(tl)
    prev = None if a.skip_preview else S.build_preview(tl)
    S.update_doc(tl, cues, sfx, prev)
