#!/usr/bin/env python3
"""Original score and sound effects for "The First Christmas" (story pack `nativity`; docs/nativity/CONTRACT.md §7,
docs/nativity/MUSIC.md).

Like music_zacchaeus.py, this script runs tools/story/music_saul.py as a module and re-points it at this pack (paths,
cue table, effect table), so the shared engine (music_kit), the loop-section / loudness machinery and the cues.json /
mix.json formats are exactly Saul's. Unlike zacchaeus, nothing is re-used: all twelve cues and all eight effects are
new and written for this pack (2026-12-02).

Palette: a warm, gentle Christmas: celesta (the music box), harp, soft strings, flute, a recorder for the shepherd's
pipe, a wordless choir ("ah" / "ooh") for the angels, pizzicato and soft wood blocks for walking feet. No drums kit,
no brass, nothing loud or dark (ages 4-10).

Three original themes (none of them quotes or paraphrases any existing carol, hymn, lullaby or film tune):
  * STAR (G major, 3/4, 8 bars): D-B | C-E-D | B-A-G | A ... D-B | C-E-G | F#-E-D-A | G. A falling third and a little
    turn up, like a star blinking. The lullaby of the holy night (celesta music box), Joseph's waking promise (cello,
    in D), the wise man's star road (minor, then home in G), the gifts and the carol-like finale. STAR44 is the same
    opening stretched into 4/4 (D-B-C | E-D).
  * GLORIA (D major, 4/4, 8 bars): A-F#'-G-A | B-A-F# | G-F#-E-C# | E ... A-F#'-G-A | D'-B-A | G-F#-E-C# | D.
    The angel's call: its first four bars greet Mary (annunciation) and glow in Joseph's dream (ANGEL3, in 3/4);
    the whole tune with the wordless choir is the angels' song over the field (gloria).
  * PIPE (D mixolydian, 6/8, 8 bars): D-F#-A-G-E | F#-D-E-C ... the shepherd's pipe (recorder) over an open-fifth
    drone (field_night); the C natural gives it a country sound.
  Plus the MORNING tune (G major, 6/8: Nazareth), the ROAD tune and its walking ostinato (D major: the journey; the
  same ostinato in E minor carries the STAR motif on the star road), HURRY (the shepherd's run).

Every time comes from the timeline, read on every run (voice_margin.lang_timeline: the play as the phone runs it in
Chinese); sections inside a cue follow the line ids (nt_xx), so a re-time moves them. Rerun after any re-time:
  python3 tools/story/music_nativity.py                       (all)
  python3 tools/story/music_nativity.py --skip-music --skip-sfx   (preview mix + doc only)
Usage: python3 tools/story/music_nativity.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--stems]
       [--tmp DIR]   (scratch default /tmp/nativity_music, emptied per cue and removed at exit)
"""
import argparse, atexit, json, math, os, shutil, sys, tempfile
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (engine glue, build, doc)
import voice_margin as vm                                                  # noqa: E402

SID = "nativity"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_nativity_"

me = S.me
SR = S.SR
note, mel = me.note, me.mel
from music_kit import (HARP, CELESTA, GLOCK, STRINGS, SLOW_STR, TREM_STR, PIZZ, CELLO, CBASS, CHOIR, OOHS,  # noqa: E402
                       FLUTE, RECORDER, CLARINET, DRUMS, TRIANGLE, HI_WOOD, LO_WOOD, SHAKER, TAMB)

S.CH.update({"B": ["B2", "F#3", "B3", "D#4"], "B7": ["B2", "F#3", "A3", "D#4"], "D5th": ["D2", "A2", "D3", "A3"],
             "Cmaj7": ["C3", "G3", "B3", "E4"], "Em7": ["E2", "B2", "D3", "G3"], "Gsus": ["G2", "D3", "G3", "C4"],
             "Am7": ["A2", "E3", "G3", "C4"]})
P, pad, chord, low, segs = S.P, S.pad, S.chord, S.low, S.segs


# =============================================================================================== themes (original)
# STAR: G major, 3/4. Beats are quarter notes.
STAR = {0: [("D5", 2), ("B4", 1)],
        1: [("C5", 1), ("E5", 1), ("D5", 1)],
        2: [("B4", 1.5), ("A4", .5), ("G4", 1)],
        3: [("A4", 3)],
        4: [("D5", 2), ("B4", 1)],
        5: [("C5", 1), ("E5", 1), ("G5", 1)],
        6: [("F#5", 1.5), ("E5", .5), ("D5", .5), ("A4", .5)],
        7: [("G4", 3)]}
STAR_HARM = {0: [("G", 3)], 1: [("Am", 2), ("D", 1)], 2: [("Em", 2), ("C", 1)], 3: [("D", 3)],
             4: [("G", 3)], 5: [("C", 3)], 6: [("D7", 3)], 7: [("G", 3)]}
TO_D = {"G": "D", "Am": "Em", "D": "A", "Em": "Bm", "C": "G", "D7": "A7"}       # STAR_HARM a fifth higher / fourth lower
# STAR44: the STAR opening in 4/4 (two bars), in G; the same in E minor for the star road (diatonic, not chromatic)
STAR44 = [[("D5", 2), ("B4", 1), ("C5", 1)], [("E5", 1), ("D5", 3)]]
STAR44_HARM = [[("G", 3), ("C", 1)], [("C", 1), ("G", 3)]]
STAR_ROAD = {0: [("B4", 2), ("G4", 1), ("A4", 1)], 1: [("C5", 1), ("B4", 3)],
             2: [("A4", 1), ("C5", 1), ("E5", 1), ("D5", 1)], 3: [("B4", 4)]}
STAR_ROAD_HARM = {0: [("Em", 4)], 1: [("C", 4)], 2: [("Am", 4)], 3: [("B", 4)]}

# GLORIA: D major, 4/4. The first four bars are the angel's call.
GLORIA = {0: [("A4", 1), ("F#5", 1.5), ("G5", .5), ("A5", 1)],
          1: [("B5", 2), ("A5", 1), ("F#5", 1)],
          2: [("G5", 1.5), ("F#5", .5), ("E5", 1), ("C#5", 1)],
          3: [("E5", 4)],
          4: [("A4", 1), ("F#5", 1.5), ("G5", .5), ("A5", 1)],
          5: [("D6", 2), ("B5", 1), ("A5", 1)],
          6: [("G5", 1), ("F#5", 1), ("E5", 1), ("C#5", 1)],
          7: [("D5", 4)]}
GLORIA_HARM = {0: [("D", 4)], 1: [("G", 2), ("D", 2)], 2: [("Em", 2), ("A7", 2)], 3: [("Asus", 2), ("A", 2)],
               4: [("D", 4)], 5: [("G", 3), ("D", 1)], 6: [("Em", 2), ("A7", 2)], 7: [("D", 4)]}
# the angel's call in 3/4, an octave up (Joseph's dream)
ANGEL3 = {0: [("A5", 1), ("F#6", 1.5), ("G6", .5)], 1: [("A6", 1), ("B6", 1), ("A6", 1)],
          2: [("G6", 1), ("E6", 1), ("C#6", 1)], 3: [("E6", 3)]}
ANGEL3_HARM = {0: [("D", 3)], 1: [("D", 3)], 2: [("A7", 3)], 3: [("A", 3)]}

# PIPE: D mixolydian, 6/8, beats are eighth notes (6 a bar).
PIPE = {0: [("D5", 1), ("F#5", 1), ("A5", 1), ("G5", 2), ("E5", 1)],
        1: [("F#5", 1), ("D5", 1), ("E5", 1), ("C5", 3)],
        2: [("D5", 1), ("B4", 1), ("G4", 1), ("A4", 2), ("C5", 1)],
        3: [("A4", 6)],
        4: [("D5", 1), ("F#5", 1), ("A5", 1), ("B5", 2), ("A5", 1)],
        5: [("G5", 1), ("E5", 1), ("C5", 1), ("D5", 3)],
        6: [("E5", 2), ("C5", 1), ("A4", 2), ("C5", 1)],
        7: [("D5", 6)]}

# MORNING: G major, 6/8 (eighth-note beats).
MORNING = {0: [("G4", 1), ("B4", 1), ("D5", 1), ("G5", 2), ("A5", 1)],
           1: [("G5", 1), ("E5", 1), ("D5", 1), ("B4", 3)],
           2: [("C5", 1), ("A4", 1), ("C5", 1), ("E5", 2), ("D5", 1)],
           3: [("B4", 1), ("A4", 1), ("F#4", 1), ("G4", 3)]}
MORNING_HARM = {0: [("G", 6)], 1: [("C", 3), ("G", 3)], 2: [("Am", 3), ("C", 3)], 3: [("D", 3), ("G", 3)]}

# ROAD: D major, 4/4 (the journey).
ROAD = {0: [("D5", .5), ("E5", .5), ("F#5", 1), ("E5", .5), ("D5", .5), ("B4", 1)],
        1: [("A4", 1.5), ("B4", .5), ("D5", 2)],
        2: [("E5", .5), ("F#5", .5), ("G5", 1), ("F#5", .5), ("E5", .5), ("C#5", 1)],
        3: [("D5", 3), (None, 1)]}
ROAD_HARM = {0: [("D", 2), ("G", 2)], 1: [("A", 2), ("D", 2)], 2: [("Em", 2), ("A", 2)], 3: [("D", 4)]}

# HURRY: D major, 4/4, running eighths (the shepherd's run).
HURRY = {0: [("D5", .5), ("F#5", .5), ("A5", .5), ("F#5", .5), ("G5", .5), ("E5", .5), ("C#5", .5), ("E5", .5)],
         1: [("D5", .5), ("F#5", .5), ("A5", .5), ("D6", .5), ("A5", 1), (None, 1)],
         2: [("B4", .5), ("D5", .5), ("G5", .5), ("D5", .5), ("A4", .5), ("C#5", .5), ("E5", .5), ("C#5", .5)],
         3: [("D5", .5), ("A4", .5), ("F#4", .5), ("A4", .5), ("D5", 1), (None, 1)]}
HURRY_HARM = {0: [("D", 2), ("A", 2)], 1: [("D", 4)], 2: [("G", 2), ("A", 2)], 3: [("D", 4)]}

HOOVES = {"H": (HI_WOOD, 58), "L": (LO_WOOD, 50), "h": (HI_WOOD, 36), "l": (LO_WOOD, 30)}


# =============================================================================================== helpers
def shift_items(items, semis):
    return [(None if p is None else S.nm(note(p.rstrip(".")) + semis) + ("." if p.endswith(".") else ""), d)
            for p, d in items]


def arp(p, b, name, beats, vel, step=.5, up=12, pat=(0, 1, 2, 3, 2, 1), ring=2.2, accent=6):
    """Broken chord (harp / music box): pattern indices into the 4-note voicing, `up` semitones above it."""
    ps = chord(name); k = int(round(beats / step))
    for j in range(k):
        p.add(b + j * step, ps[pat[j % len(pat)]] + up, step * ring, vel + (accent if j == 0 else 0))


def lb(s, c, lid, edge="start", default=None):
    """Beat of a line's start / end inside this cue (default when the line is not in the timeline)."""
    t = S.line_t(c, lid, edge)
    return default if t is None else s.beat(t - c.t)


def bar_at(s, n, beat, default, lo=0, hi=None):
    """Nearest bar line to a beat, clamped to [lo, hi]."""
    hi = n if hi is None else hi
    q = default if beat is None else int(math.floor(beat / s.bpb + .5))
    return int(np.clip(q, lo, hi))


def tail(count, L):
    """The last `count` bars of an L-bar phrase, starting on a 2-bar boundary (None = a bar of accompaniment only)."""
    return me.fill_phrase(count, L, 2, min_intro=0) if count > 0 else []


def phrase_no(plan, bar):
    """0 for the first time through the tune (a partial first phrase counts), 1 for the second time, ..."""
    ks = [k for k in plan if k is not None]
    if not ks: return 0
    return sum(1 for j in range(bar + 1) if plan[j] == 0) - (1 if ks[0] == 0 else 0)


def glints(p, b, pitches, step, vel, dur=2.5):
    for i, pt in enumerate(pitches): p.add(b + i * step, pt, dur, vel - 3 * i)


def gliss(p, b, pitches, step, vel, dur=2.0):
    for i, pt in enumerate(pitches): p.add(b + i * step, pt, dur, vel + 8 * i / max(1, len(pitches) - 1))


D_UP = ["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6"]
G_UP = ["G4", "A4", "B4", "D5", "E5", "G5", "A5", "B5", "D6", "E6", "G6"]


# =============================================================================================== the cues
def cue_nazareth_morning(c):
    """MORNING tune (G major, 6/8): a fresh, rocking morning in Nazareth. Flute over harp arpeggios, pizzicato bass and
    soft strings; celesta glints in the intro bar(s) and doubles the tune an octave up the second time."""
    s = S.Score(c, 168, 6); n = s.bars
    fl = P(s, "flute (morning)", FLUTE, -6, .4, human=.006)
    cel = P(s, "celesta", CELESTA, -13, .5)
    harp = P(s, "harp", HARP, -6, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3200)
    pz = P(s, "pizz", PIZZ, -10, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    plan = me.fill_phrase(n, 4, 2, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 6
        def acc(bb, nme, d):
            pad(padp, bb, nme, d, 32, (50, 70)); cb.add(bb, low(chord(nme)[0]), d, 32)
            arp(harp, bb, nme, d, 40, step=1, up=12)
            for q in range(0, int(d), 3): pz.add(bb + q, low(chord(nme)[0]) + (0 if q == 0 else 7), .6, 46)
        segs(b, [("G", 6)] if k is None else MORNING_HARM[k], acc)
        if k is None:
            glints(cel, b + 1, ["D6", "G6", "B6"], 1, 34); continue
        mel(fl, b, MORNING[k], 58, legato=.93, vib=True)
        if phrase_no(plan, bar) >= 1: mel(cel, b, MORNING[k], 36, legato=.9, shift=12)
    return s


def cue_annunciation(c):
    """The angel comes (D major, 4/4): a high shimmer of tremolo strings, a harp glissando and celesta glints on the
    angel's arrival; the angel's call (GLORIA bars 1-4) softly on flute while he greets Mary; Mary startled: a little
    pizzicato heartbeat, then calm harp and strings while he reassures her (Bm G D A); at her "Yes, I will!" the
    STAR motif in D on celesta and flute (the yes that starts Christmas), and a rising harp glissando as he flies up."""
    s = S.Score(c, 72, 4); n = s.bars
    trem = P(s, "shimmer strings", TREM_STR, -13, .55, lp=6000)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3400)
    harp = P(s, "harp", HARP, -6, .5)
    cel = P(s, "celesta", CELESTA, -11, .55)
    fl = P(s, "flute (angel)", FLUTE, -7, .45, human=.007)
    pz = P(s, "pizz", PIZZ, -11, .3)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    oohs = P(s, "choir ooh", OOHS, -15, .6, lp=4200)
    q_afraid = bar_at(s, n, lb(s, c, "nt_05", default=None), max(2, n // 3), lo=2, hi=max(2, n - 3))
    q_yes = bar_at(s, n, lb(s, c, "nt_09", default=None), n - 2, lo=q_afraid + 1, hi=max(q_afraid + 1, n - 2))
    # arrival (bar 0)
    trem.chord(0, ["D5", "F#5", "A5", "E6"], 4.5, 40); trem.ramp(0, 2, 11, 40, 100, .7); trem.ramp(2, 4.5, 11, 100, 50)
    gliss(harp, 0, [note(p) for p in D_UP], .14, 46)
    glints(cel, 1.6, ["A6", "D7", "F#6", "A6"], .55, 40)
    pad(padp, 0, "Dadd9", 4, 34, (40, 70)); cb.add(0, "D2", 4, 30)
    oohs.chord(.5, ["A4", "D5"], 3.5, 30); oohs.ramp(.5, 3, 11, 40, 85)
    # the greeting: the angel's call
    for i, bar in enumerate(range(1, q_afraid)):
        b = bar * 4; k = i % 4
        mel(fl, b, GLORIA[k], 54, legato=.96, vib=True)
        def acc(bb, nme, d):
            pad(padp, bb, nme, d, 36, (58, 80)); cb.add(bb, low(chord(nme)[0]), d, 32)
            arp(harp, bb, nme, d, 38, step=1, pat=(0, 1, 2, 3))
        segs(b, GLORIA_HARM[k], acc)
        if k in (1, 3): glints(cel, b + 2, ["A6", "F#6"], .5, 30)
    # Mary is startled, the angel reassures her
    calm = ["Bm", "G", "D", "A"]
    for i, bar in enumerate(range(q_afraid, q_yes)):
        b = bar * 4; nme = calm[i % 4]
        pad(padp, b, nme, 4, 34, (54, 76)); cb.add(b, low(chord(nme)[0]), 4, 30)
        if i == 0:
            for q in (0, .75, 2, 2.75): pz.add(b + q, chord(nme)[0] + 12, .3, 46 if q in (0, 2) else 36)
            harp.add(b + 3, chord(nme)[3] + 12, 2, 30)
        else:
            arp(harp, b, nme, 4, 36, step=.5, pat=(0, 1, 2, 3, 2, 1, 2, 3))
            fl.add(b, chord(nme)[3] + 12, 3.6, 40)
        if i >= 2: oohs.chord(b, [chord(nme)[2] + 12, chord(nme)[3] + 12], 4, 28)
    # "Yes, I will!": STAR in D, then the angel flies up
    ys = n - q_yes
    star = [(STAR44[0], STAR44_HARM[0]), (STAR44[1], STAR44_HARM[1])]
    for i, bar in enumerate(range(q_yes, n)):
        b = bar * 4
        if i < 2:
            items, hm = star[i]
            mel(cel, b, shift_items(items, 7), 44, legato=.9)
            mel(fl, b, shift_items(items, -5), 50, legato=.96, vib=True)
            segs(b, [(TO_D[h], d) for h, d in hm], lambda bb, nme, d: (pad(padp, bb, nme, d, 38, (62, 84)),
                                                                        cb.add(bb, low(chord(nme)[0]), d, 34),
                                                                        arp(harp, bb, nme, d, 38, step=1, pat=(0, 1, 2, 3))))
        else:
            pad(padp, b, "D", 4, 36, (60, 80)); cb.add(b, "D2", 4, 32); arp(harp, b, "D", 4, 34, step=1)
    fe = (n - 1) * 4
    gliss(harp, fe + 1.5, [note(p) + 12 for p in D_UP[3:]], .1, 40, 2.5)
    glints(cel, fe + 2.2, ["D7", "A6", "F#6"], .35, 34)
    trem.chord(fe, ["A5", "D6", "F#6"], 4.2, 30); trem.ramp(fe, fe + 3, 11, 50, 85)
    return s


def cue_dream(c):
    """Joseph's dream (3/4, B minor -> D major): night. Joseph is worried: a low clarinet sighs (F#-E-D, B) over soft
    strings and slow harp notes (Bm G Em F#). The angel glows in the dream: high tremolo strings, celesta and harp play
    the angel's call (ANGEL3, D major). Joseph wakes and promises: the STAR theme's ending in D on a warm cello over
    rocking harp; ends on a held D."""
    s = S.Score(c, 63, 3); n = s.bars
    cl = P(s, "clarinet (worry)", CLARINET, -7, .4, lp=3000, human=.008)
    vc = P(s, "cello (Joseph)", CELLO, -5, .45, lp=2600, human=.007)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=2600)
    trem = P(s, "dream shimmer", TREM_STR, -15, .6, lp=6000)
    harp = P(s, "harp", HARP, -7, .5)
    cel = P(s, "celesta (angel)", CELESTA, -11, .6)
    cb = P(s, "contrabass", CBASS, -17, .3, lp=800)
    q_angel = bar_at(s, n, lb(s, c, "nt_10", "end"), max(1, n // 3), lo=1, hi=max(1, n - 2))
    q_wake = bar_at(s, n, lb(s, c, "nt_12", default=None), n - 2, lo=q_angel + 1, hi=max(q_angel + 1, n - 1))
    WORRY = {0: [("F#4", 1.5), ("E4", .5), ("D4", 1)], 1: [("B3", 3)], 2: [("E4", 1), ("D4", 1), ("C#4", 1)],
             3: [("C#4", 2), (None, 1)]}
    WORRY_HARM = ["Bm", "G", "Em", "F#"]
    for bar in range(q_angel):
        b = bar * 3; k = bar % 4; nme = WORRY_HARM[k]
        if bar < q_angel - 1 or q_angel == 1: mel(cl, b, WORRY[k], 48, legato=.97, vib=True)
        pad(padp, b, nme, 3, 28, (44, 62)); cb.add(b, low(chord(nme)[0]), 3, 28)
        arp(harp, b, nme, 3, 30, step=1, pat=(0, 1, 3))
    for i, bar in enumerate(range(q_angel, q_wake)):
        b = bar * 3; k = i % 4
        mel(cel, b, ANGEL3[k], 44, legato=.9)
        for nme, d in ANGEL3_HARM[k]:
            pad(padp, b, nme, d, 32, (56, 78)); cb.add(b, low(chord(nme)[0]), d, 30)
            arp(harp, b, nme, d, 34, step=.5, pat=(0, 1, 2, 3, 2, 1))
        if i == 0:
            trem.chord(b, ["D6", "F#6", "A6"], (q_wake - q_angel) * 3 + .3, 36)
            trem.ramp(b, b + 2, 11, 30, 90); trem.ramp(b + (q_wake - q_angel) * 3 - 2, b + (q_wake - q_angel) * 3, 11, 90, 20)
    plan = tail(n - q_wake, 8)
    for i, k in enumerate(plan):
        b = (q_wake + i) * 3
        hm = [("D", 3)] if k is None else [(TO_D[h], d) for h, d in STAR_HARM[k]]
        if k is not None: mel(vc, b, shift_items(STAR[k], -17), 56, legato=.97, vib=True)
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 36, (60, 82)), cb.add(bb, low(chord(nme)[0]), d, 34),
                                         arp(harp, bb, nme, d, 38, step=.5, pat=(0, 1, 3, 1, 2, 1))))
    return s


def cue_journey(c):
    """Off to Bethlehem (D major, 4/4): the ROAD tune on a recorder (second time on flute with celesta, third time with
    strings), over a small travelling ostinato (harp eighths D-A-F#-A, pizzicato root and fifth) and a soft
    'clip-clop' of wood blocks; the last phrase (Joseph: 'We're almost there') warmer, on strings."""
    s = S.Score(c, 104, 4); n = s.bars
    rec = P(s, "recorder (road)", RECORDER, -5, .4, human=.006)
    fl = P(s, "flute", FLUTE, -7, .4, human=.006)
    cel = P(s, "celesta", CELESTA, -14, .45)
    vln = P(s, "violins", STRINGS, -12, .5, lp=5000)
    harp = P(s, "harp ostinato", HARP, -8, .4)
    padp = P(s, "strings", SLOW_STR, -13, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -9, .25)
    wb = P(s, "hooves", DRUMS, -5, .15, human=.004)
    plan = me.fill_phrase(n, 4, 2, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 4
        hm = [("D", 4)] if k is None else ROAD_HARM[k]
        def acc(bb, nme, d):
            ps = chord(nme)
            for j in range(int(d * 2)): harp.add(bb + j * .5, ps[(0, 1, 3, 1)[j % 4]], .9, 42 if j % 2 == 0 else 34)
            for q in range(int(d)): pz.add(bb + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .35, 50 if q % 2 == 0 else 40)
            pad(padp, bb, nme, d, 30, (48, 66))
        segs(b, hm, acc)
        me.groove(wb, b, "HlLh" * 2, .5, HOOVES, .55)
        if k is None: continue
        ph = phrase_no(plan, bar)
        last = bar >= n - 4
        if last and ph > 0:
            mel(vln, b, ROAD[k], 52, legato=.95, vib=True)
        elif ph % 2 == 0:
            mel(rec, b, ROAD[k], 60, legato=.9)
        else:
            mel(fl, b, ROAD[k], 56, legato=.92); mel(cel, b, ROAD[k], 34, legato=.85, shift=12)
    return s


def cue_no_room(c):
    """No room (E minor -> G major, 4/4, slow): tired arrival; a solo cello sighs downward (E-D-B, C-B-A, B-A-F#) over
    Em Am B, a small sad drop on 'no room'. At Joseph's 'Here's a stable ... it's warm!' it turns warm: G major strings
    and the STAR motif's first hint on celesta (D-B-C | E-D)."""
    s = S.Score(c, 66, 4); n = s.bars
    vc = P(s, "cello (sigh)", CELLO, -5, .45, lp=2400, human=.008)
    cel = P(s, "celesta (star)", CELESTA, -11, .55)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=2800)
    harp = P(s, "harp", HARP, -8, .5)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=800)
    q_warm = bar_at(s, n, lb(s, c, "nt_17", default=None), n - 2, lo=1, hi=n - 1)
    SIGH = [[("E4", 1.5), ("D4", .5), ("B3", 2)], [("C4", 1.5), ("B3", .5), ("A3", 2)], [("B3", 1), ("A3", 1), ("F#3", 2)]]
    SIGH_HARM = ["Em", "Am", "B"]
    for bar in range(q_warm):
        b = bar * 4; k = bar % 3; nme = SIGH_HARM[k]
        mel(vc, b, SIGH[k], 50 - 3 * k, legato=.97, vib=True)
        pad(padp, b, nme, 4, 30, (50, 66)); cb.add(b, low(chord(nme)[0]), 4, 30)
        harp.add(b, chord(nme)[2] + 12, 3, 30); harp.add(b + 2, chord(nme)[3] + 12, 2, 26)
    m = n - q_warm
    for i, bar in enumerate(range(q_warm, n)):
        b = bar * 4; j = i - (m - 2)                      # the last two bars carry the STAR motif
        if j >= 0:
            mel(cel, b, STAR44[j], 46, legato=.9)
            segs(b, STAR44_HARM[j], lambda bb, nme, d: (pad(padp, bb, nme, d, 38, (62, 84)),
                                                         cb.add(bb, low(chord(nme)[0]), d, 34),
                                                         arp(harp, bb, nme, d, 36, step=.5, pat=(0, 1, 2, 3))))
            vc.add(b, "G2", 4, 40)
        elif m == 1:
            mel(cel, b, [("D5", 1.5), ("B4", .5), ("C5", .5), ("E5", .5), ("D5", 1)], 46, legato=.9)
            pad(padp, b, "G", 4, 38, (62, 84)); cb.add(b, "G2", 4, 34); arp(harp, b, "G", 4, 36, step=.5)
        else:
            nme = "C" if (m - 2 - i) % 2 == 1 else "D"
            pad(padp, b, nme, 4, 36, (58, 80)); cb.add(b, low(chord(nme)[0]), 4, 32); arp(harp, b, nme, 4, 34, step=.5)
    return s


def cue_holy_night(c):
    """Jesus is born: the lullaby (G major, 3/4). The STAR theme whole on celesta, the music box, over a rocking harp
    (G-D-B-D ...), hushed strings and a soft bass; the flute joins an octave down for the second phrase. The first bar
    answers the star with high glints; the last chord rings with a glockenspiel twinkle."""
    s = S.Score(c, 80, 3, min_bars=9); n = s.bars
    cel = P(s, "celesta (music box)", CELESTA, -8, .6)
    fl = P(s, "flute", FLUTE, -10, .45, human=.006)
    harp = P(s, "harp (rocking)", HARP, -7, .5)
    padp = P(s, "strings", SLOW_STR, -8, .55, lp=2600)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    gl = P(s, "glockenspiel", GLOCK, -9, .6)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 3
        hm = [("G", 3)] if k is None else STAR_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 28, (44, 62)), cb.add(bb, low(chord(nme)[0]), d, 28),
                                         arp(harp, bb, nme, d, 34, step=.5, pat=(0, 1, 3, 1, 2, 1), ring=2.6)))
        if k is None:
            glints(gl, b + .5, ["D7", "G7", "B6"], .6, 34); glints(cel, b + 1, ["G6", "D6"], .8, 30); continue
        mel(cel, b, STAR[k], 52, legato=.92)
        if k >= 4: mel(fl, b, STAR[k], 40, legato=.95, shift=-12, vib=True)
    fe = (n - 1) * 3
    glints(gl, fe + 1, ["G6", "B6", "D7"], .4, 30, 3)
    return s


def cue_field_night(c):
    """Shepherds in the field (6/8, D): an open-fifth drone (D-A) in low strings and bass, the PIPE tune on a recorder
    (D mixolydian, the C natural gives it a country sound), a harp plucking open fifths and ninths, a few far star
    glints on celesta. Quiet, wide, peaceful."""
    s = S.Score(c, 150, 6); n = s.bars
    pipe = P(s, "recorder (pipe)", RECORDER, -4, .45, human=.01)
    drone = P(s, "drone strings", SLOW_STR, -10, .5, lp=2000)
    vc = P(s, "cello drone", CELLO, -14, .4, lp=1200)
    harp = P(s, "harp", HARP, -9, .5)
    cel = P(s, "celesta (stars)", CELESTA, -11, .7)
    cb = P(s, "contrabass", CBASS, -17, .3, lp=700)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    drone.chord(0, ["A2", "D3", "A3"], n * 6 + .5, 34); drone.ramp(0, 6, 11, 40, 80)
    vc.add(0, "D2", n * 6 + .5, 34); cb.add(0, "D2", n * 6 + .5, 28)
    twinkle = ["A6", "D7", "E6", "F#6", "A6", "B6", "D7", "E7"]
    for bar, k in enumerate(plan):
        b = bar * 6
        for j, p_ in enumerate(("D3", "A3", "D4", "E4", "D4", "A3")): harp.add(b + j, p_, 2.0, 34 if j else 40)
        if bar % 2 == 1: cel.add(b + 4, twinkle[bar % len(twinkle)], 3, 30)
        if k is None: continue
        mel(pipe, b, PIPE[k], 56, legato=.9, vib=True)
    return s


def cue_gloria(c):
    """Good news of great joy (D major, 4/4): a bright burst of light (tremolo strings swelling, harp glissando,
    celesta and glockenspiel sparkles; amazed, never scary), then the GLORIA tune softly on flute over harp, strings and
    pizzicato under the angel's news; from `choir_glory` the whole tune sings on violins and flute with the wordless
    choir ("ah" + "ooh"), glockenspiel and a triangle on the bar; a held D and a rising harp as the angel flies up."""
    s = S.Score(c, 96, 4); n = s.bars
    trem = P(s, "shimmer strings", TREM_STR, -12, .55, lp=6500)
    fl = P(s, "flute (gloria)", FLUTE, -6, .45, human=.006)
    vln = P(s, "violins (gloria)", STRINGS, -11, .5, lp=6000, human=.006)
    choir = P(s, "choir ah", CHOIR, -11, .65, lp=5000)
    oohs = P(s, "choir ooh", OOHS, -13, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .5, lp=3500)
    harp = P(s, "harp", HARP, -6, .5)
    cel = P(s, "celesta", CELESTA, -13, .55)
    gl = P(s, "glockenspiel", GLOCK, -8, .55)
    pz = P(s, "pizz", PIZZ, -10, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    tri = P(s, "triangle", DRUMS, -5, .4, human=.003)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    gb = S.beat_of(s, c.first("sfx", id="choir_glory"), None)
    q_glory = n - 3 if gb is None else int(np.clip(math.floor(gb / 4 + .25), 1, n - 1))
    # the burst of light
    i0 = plan.index(next(k for k in plan if k is not None)) if any(k is not None for k in plan) else n
    trem.chord(0, ["D5", "F#5", "A5", "E6"], i0 * 4 + .5, 42); trem.ramp(0, 1.5, 11, 50, 110, .7)
    trem.ramp(1.5, i0 * 4, 11, 110, 55)
    gliss(harp, 0, [note(p) for p in D_UP], .1, 50)
    glints(cel, .9, ["A6", "D7", "F#7", "A6"], .45, 42); glints(gl, 1.2, ["D7", "A6", "F#7"], .5, 34)
    for bar, k in enumerate(plan):
        b = bar * 4; glory = bar >= q_glory
        hm = [("Dadd9", 4)] if k is None else GLORIA_HARM[k]
        def acc(bb, nme, d, glory=glory):
            ps = chord(nme)
            pad(padp, bb, nme, d, 40 if glory else 34, (70, 100) if glory else (54, 76)); cb.add(bb, low(ps[0]), d, 38 if glory else 30)
            arp(harp, bb, nme, d, 42 if glory else 36, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))
            for q in range(int(d)): pz.add(bb + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .3, 50 if glory else 40)
            if glory:
                choir.chord(bb, [ps[2] + 12, ps[3] + 12], d + .2, 44); choir.cc(bb, 11, 92)
                oohs.chord(bb, [ps[2], ps[3]], d + .2, 36)
        segs(b, hm, acc)
        if k is None: continue
        if glory:
            mel(vln, b, GLORIA[k], 60, legato=.97, vib=True); mel(fl, b, GLORIA[k], 62, legato=.95, vib=True, shift=12)
            for it, d in GLORIA[k][:1]: gl.add(b, note(it) + 12, 2, 40)
            tri.add(b, TRIANGLE, 2, 40)
        else:
            mel(fl, b, GLORIA[k], 54, legato=.95, vib=True)
            if k >= 4: mel(cel, b, GLORIA[k], 30, legato=.85, shift=12)
    if q_glory < n: choir.ramp(q_glory * 4, q_glory * 4 + 2, 11, 60, 96)
    fe = (n - 1) * 4
    gliss(harp, fe + 1.5, [note(p) + 12 for p in D_UP[3:]], .09, 44, 2.5)
    glints(gl, fe + 2, ["D7", "F#7", "A7"], .3, 32, 3)
    return s


def cue_hurry_joy(c):
    """Let's go and see! (D major, 4/4): the shepherd runs (until his `kneel`): HURRY on staccato flute, pizzicato
    eighths, a light wood-block trot and tambourine; then hushed joy at the manger: harp and celesta, very soft; then
    Mary keeps it all in her heart: the STAR motif in D, slow and tender on flute over strings; ends on D."""
    s = S.Score(c, 126, 4); n = s.bars
    fl = P(s, "flute (run)", FLUTE, -6, .4, human=.005)
    pz = P(s, "pizz", PIZZ, -8, .25)
    wb = P(s, "trot", DRUMS, -4, .15, human=.004)
    tb = P(s, "tambourine", DRUMS, -6, .2, human=.004)
    harp = P(s, "harp", HARP, -7, .5)
    cel = P(s, "celesta", CELESTA, -12, .55)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=3000)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    kneel = S.beat_of(s, c.first("acting", who="shepherd", clip="kneel"), None)     # the run ends when he kneels
    q_true = bar_at(s, n, kneel if kneel is not None else lb(s, c, "nt_29", default=None), n // 3, lo=1, hi=max(1, n - 3))
    q_heart = bar_at(s, n, lb(s, c, "nt_30", default=None), n - 3, lo=q_true, hi=max(q_true, n - 2))
    for bar in range(q_true):
        b = bar * 4; k = bar % 4
        mel(fl, b, [(p + "." if p and d <= .5 else p, d) for p, d in HURRY[k]], 60, legato=.9)
        def acc(bb, nme, d):
            ps = chord(nme)
            for j in range(int(d * 2)): pz.add(bb + j * .5, low(ps[0]) + (0, 7, 12, 7)[j % 4], .25, 52 if j % 2 == 0 else 42)
            pad(padp, bb, nme, d, 30, (50, 66))
        segs(b, HURRY_HARM[k], acc)
        me.groove(wb, b, "HlHl" * 2, .5, HOOVES, .6)
        tb.add(b + 1, TAMB, .2, 40); tb.add(b + 3, TAMB, .2, 40)
    for i, bar in enumerate(range(q_true, q_heart)):
        b = bar * 4; nme = ("D", "G")[i % 2]
        pad(padp, b, nme, 4, 28, (44, 60)); cb.add(b, low(chord(nme)[0]), 4, 28)
        arp(harp, b, nme, 4, 32, step=1, pat=(0, 1, 2, 3))
        glints(cel, b + .5, ["F#6", "A6", "D7"], .25, 34, 1.5)
    m = n - q_heart
    for i, bar in enumerate(range(q_heart, n)):
        b = bar * 4; j = i - (m - 2)
        if j >= 0:
            mel(fl, b, shift_items(STAR44[j], -5), 52, legato=.97, vib=True)
            mel(cel, b, shift_items(STAR44[j], 7), 30, legato=.9)
            hm = [(TO_D[h], d) for h, d in STAR44_HARM[j]]
        else:
            hm = [("G", 4)] if (m - 2 - i) % 2 == 1 else [("A", 4)]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 36, (58, 80)), cb.add(bb, low(chord(nme)[0]), d, 32),
                                         arp(harp, bb, nme, d, 34, step=.5, pat=(0, 1, 2, 3))))
    return s


def cue_star_road(c):
    """Following the star (E minor -> G major, 4/4): the road ostinato in E minor (harp eighths, pizzicato, a soft wood
    and shaker sway), the STAR motif in E minor on celesta answered by a clarinet (a little mysterious, adventurous);
    at 'Look, the star has stopped!' a harp glissando and the STAR motif home in G major on celesta and glockenspiel."""
    s = S.Score(c, 92, 4); n = s.bars
    cel = P(s, "celesta (star)", CELESTA, -10, .55)
    cl = P(s, "clarinet (wise man)", CLARINET, -8, .4, lp=3500, human=.007)
    fl = P(s, "flute", FLUTE, -9, .45, human=.006)
    harp = P(s, "harp ostinato", HARP, -8, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -10, .25)
    gl = P(s, "glockenspiel", GLOCK, -8, .6)
    sway = P(s, "sway", DRUMS, -6, .15, human=.004)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    q_star = bar_at(s, n, lb(s, c, "nt_32", default=None), n - 2, lo=1, hi=n - 1)
    for bar in range(q_star):
        b = bar * 4; k = None if bar == 0 and q_star > 2 else (bar - (1 if q_star > 2 else 0)) % 4
        hm = [("Em", 4)] if k is None else STAR_ROAD_HARM[k]
        def acc(bb, nme, d):
            ps = chord(nme)
            for j in range(int(d * 2)): harp.add(bb + j * .5, ps[(0, 1, 3, 1)[j % 4]], .9, 40 if j % 2 == 0 else 32)
            for q in range(int(d)): pz.add(bb + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .35, 46 if q % 2 == 0 else 36)
            pad(padp, bb, nme, d, 30, (48, 66)); cb.add(bb, low(ps[0]), d, 28)
        segs(b, hm, acc)
        for q in range(4):
            sway.add(b + q, LO_WOOD if q % 2 == 0 else SHAKER, .2, 34 if q % 2 == 0 else 26)
        if k is None: continue
        if k < 2: mel(cel, b, STAR_ROAD[k], 50, legato=.9, shift=12); mel(cl, b, STAR_ROAD[k], 36, legato=.95)
        else: mel(cl, b, STAR_ROAD[k], 52, legato=.95, vib=True)
    m = n - q_star
    gliss(harp, q_star * 4, [note(p) for p in G_UP], .1, 48)
    STAR_HOME = STAR44 + [[("A4", 1), ("C5", 1), ("B4", 1), ("A4", 1)], [("G4", 4)]]
    HOME_HARM = STAR44_HARM + [[("D", 4)], [("G", 4)]]
    for i, bar in enumerate(range(q_star, n)):
        b = bar * 4
        j = (i - m) % 4 if m >= 4 else (i - (m - 2) if m >= 2 else None)   # always end on the tune's last bar
        if m == 1:
            mel(cel, b, [("D6", 1.5), ("B5", .5), ("C6", .5), ("E6", .5), ("D6", 1)], 50, legato=.9); hm = [("G", 4)]
        elif j is None or j < 0:
            glints(cel, b + .5, ["G6", "D6", "B5"], .5, 36); hm = [("G", 4)]
        else:
            mel(cel, b, STAR_HOME[j], 52, legato=.9, shift=12); mel(fl, b, STAR_HOME[j], 46, legato=.95, vib=True)
            if j < 2: gl.add(b, note(STAR_HOME[j][0][0]) + 24, 2, 34)
            hm = HOME_HARM[j]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 36, (58, 82)), cb.add(bb, low(chord(nme)[0]), d, 32),
                                         arp(harp, bb, nme, d, 38, step=.5, pat=(0, 1, 2, 3))))
    return s


def cue_gifts(c):
    """The gifts (G major, 3/4, reverent): a celesta + glockenspiel arpeggio answers the `gift_chime`, then the STAR
    theme's second phrase (D-B | C-E-G | F#-E-D-A | G) on flute and violins over harp and strings, celesta doubling."""
    s = S.Score(c, 66, 3); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .45, human=.006)
    vln = P(s, "violins", STRINGS, -12, .5, lp=5000)
    cel = P(s, "celesta", CELESTA, -11, .55)
    gl = P(s, "glockenspiel", GLOCK, -9, .55)
    harp = P(s, "harp", HARP, -7, .5)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3000)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    plan = me.fill_phrase(n, 4, 2, min_intro=1)
    ch = S.beat_of(s, c.first("sfx", id="gift_chime"), .9)
    glints(cel, ch + .7, ["G5", "B5", "D6", "G6"], .2, 44, 2.5); gl.add(ch + 1.4, "G7", 2.5, 30)
    for bar, k in enumerate(plan):
        b = bar * 3
        hm = [("G", 3)] if k is None else STAR_HARM[4 + k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 36, (58, 82)), cb.add(bb, low(chord(nme)[0]), d, 32),
                                         arp(harp, bb, nme, d, 36, step=.5, pat=(0, 1, 3, 1, 2, 1))))
        if k is None: continue
        mel(fl, b, STAR[4 + k], 56, legato=.96, vib=True); mel(vln, b, STAR[4 + k], 44, legato=.97, shift=-12)
        mel(cel, b, STAR[4 + k], 34, legato=.9, shift=12)
    return s


def cue_christmas_finale(c):
    """The best gift (G major, 3/4, like a carol): the STAR theme (as much of it as the scene holds, always ending on
    its last bar) on violins and flute, celesta doubling, the wordless choir humming the chords, a rocking harp and a
    music-box arpeggio in the bars before it; a last held G with a harp roll, glockenspiel bells and a soft triangle."""
    s = S.Score(c, 96, 3); n = s.bars
    vln = P(s, "violins (star)", STRINGS, -9, .5, lp=6000, human=.006)
    fl = P(s, "flute", FLUTE, -6, .45, human=.006)
    cel = P(s, "celesta", CELESTA, -11, .55)
    oohs = P(s, "choir ooh", OOHS, -11, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .5, lp=3500)
    harp = P(s, "harp", HARP, -7, .5)
    pz = P(s, "pizz", PIZZ, -11, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    gl = P(s, "glockenspiel", GLOCK, -8, .55)
    tri = P(s, "triangle", DRUMS, -6, .4, human=.003)
    plan = me.fill_phrase(n - 1, 8, 4, min_intro=0)
    for bar, k in enumerate(plan):
        b = bar * 3
        hm = [("G", 3)] if k is None else STAR_HARM[k]
        def acc(bb, nme, d, k=k):
            ps = chord(nme)
            pad(padp, bb, nme, d, 38, (62, 90)); cb.add(bb, low(ps[0]), d, 36)
            arp(harp, bb, nme, d, 38, step=.5, pat=(0, 1, 3, 1, 2, 1))
            pz.add(bb, low(ps[0]), .4, 48)
            if k is not None: oohs.chord(bb, [ps[1] + 12, ps[2] + 12, ps[3]], d + .2, 40)
            else: arp(cel, bb, nme, d, 34, step=.5, up=24, pat=(0, 2, 3, 2, 1, 2))
        segs(b, hm, acc)
        if k is None: continue
        mel(vln, b, STAR[k], 58, legato=.97, vib=True); mel(fl, b, STAR[k], 54, legato=.95, vib=True, shift=12)
        mel(cel, b, STAR[k], 30, legato=.9, shift=12)
        if k in (0, 4): tri.add(b, TRIANGLE, 2, 34)
    fe = (n - 1) * 3; ps = chord("G")
    vln.chord(fe, [note("B5"), note("D6"), note("G6")], 3, 52, strum=.04); fl.add(fe, "G5", 3, 60)
    padp.chord(fe, ps[1:] + [ps[3] + 12], 3, 52); oohs.chord(fe, [ps[2], ps[3], ps[2] + 12], 3, 46)
    gliss(harp, fe, [note(p) for p in ("G2", "D3", "G3", "B3", "D4", "G4", "B4", "D5", "G5")], .07, 48, 3)
    glints(gl, fe + .3, ["G6", "B6", "D7", "G7"], .28, 44, 3); tri.add(fe, TRIANGLE, 3, 44)
    cb.add(fe, "G2", 3, 44)
    return s


# =============================================================================================== loop sections
ORIG_VAMP = S.add_vamp


def add_vamp(s, chord_name, style, need):
    """Saul's add_vamp, plus three styles of this pack (same rules: identical, un-humanised repeats of >= 4 s):
    box = music-box celesta arpeggio over a hushed pad (the lullaby), drone = open fifths with a slow harp and far
    celesta (the field), walk = the travelling ostinato (harp eighths, pizzicato, soft hooves)."""
    if style not in ("box", "drone", "walk"):
        return ORIG_VAMP(s, chord_name, style, need)
    bpb = s.bpb; nb = max(1, math.ceil(S.VAMP_MIN_SEC / s.sec(bpb) - 1e-6)); Lb = nb * bpb; L = s.sec(Lb)
    reps = max(4, math.ceil((need - s.span + 2.5) / L) + 2)
    v = dict(human=0.0, vel_sd=0.0)
    padp = P(s, "vamp pad", SLOW_STR, -7, .5, lp=2800, **v)
    cb = P(s, "vamp bass", CBASS, -16, .3, lp=800, **v)
    harp = P(s, "vamp harp", HARP, -8, .45, **v)
    extra = {}
    if style in ("box", "drone"): extra["cel"] = P(s, "vamp celesta", CELESTA, -10 if style == "box" else -14, .6, **v)
    if style == "walk":
        extra["pz"] = P(s, "vamp pizz", PIZZ, -8, .25, **v); extra["wb"] = P(s, "vamp hooves", DRUMS, -6, .15, **v)
    for p_ in [padp, cb, harp] + list(extra.values()): p_.vamp = True
    ps = chord(chord_name); b0 = s.bars * bpb
    eighth = 1.0 if bpb == 6 else .5                    # 6/8 cues count eighth-note beats
    for r in range(reps):
        b = b0 + r * Lb
        padp.chord(b, ps[1:], Lb + .3, 32 if style != "walk" else 38); padp.cc(b, 11, 90)
        cb.add(b, low(ps[0]), Lb + .2, 38)
        for bar in range(nb):
            bb = b + bar * bpb
            if style == "box":
                k = int(round(bpb / eighth)); pat = (0, 1, 3, 1, 2, 1, 3, 1)
                for j in range(k): harp.add(bb + j * eighth, ps[pat[j % 8]] + 12, eighth * 2.6, 30 if j else 36)
                for j, idx in enumerate((3, 2, 1) if bar % 2 == 0 else (2, 3, 1)):
                    extra["cel"].add(bb + j * (bpb / 3), ps[idx] + 24, bpb / 3 * 2.5, 34 if j == 0 else 28)
            if style == "drone":
                for j, p_ in enumerate((ps[0] + 12, ps[1] + 12, ps[2] + 12, ps[1] + 14, ps[2] + 12, ps[1] + 12)[:int(bpb / eighth)]):
                    harp.add(bb + j * eighth, p_, eighth * 2.2, 30 if j else 34)
                if bar % 2 == 1: extra["cel"].add(bb + bpb * .66, ps[1] + 36, 3, 26)
            if style == "walk":
                for j in range(int(bpb / eighth)): harp.add(bb + j * eighth, ps[(0, 1, 3, 1)[j % 4]], eighth * 1.8, 38 if j % 2 == 0 else 30)
                for q in range(int(bpb)): extra["pz"].add(bb + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .3, 44 if q % 2 == 0 else 36)
                me.groove(extra["wb"], bb, "HlLh" * 2, .5, HOOVES, .45)
    s.secs = s.span + reps * L + 2.5
    s.vamp = dict(start=s.span, secs=L, reps=reps, bars=nb, chord=chord_name, style=style)


S.add_vamp = add_vamp


def render_cue(tl, name, c, need):
    """music_saul.render_cue with one fix: Saul tiles the loop section from its SECOND repeat starting at the span end,
    and that repeat's first sample already carries the first repeat's ringing pad, so the file jumped from the
    composed tail to a sounding bed in one sample there (measured 2026-12-02: 0.084 in holy_night, ~30x the local step).
    Here the first repeat is the bed exactly as rendered (it starts from silence) and the tiled loop takes over at
    loopStart through a 30 ms cross-fade (FluidSynth places notes on 64-sample blocks, so the repeats are not
    sample-identical: a hard hand-over there jumped too). Loop points, loudness and the loop itself are unchanged."""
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
    vs[p0:ls] = vamp[p0:ls]                                   # the fix: first repeat as rendered ...
    vs[ls - kx:ls] = vamp[ls - kx:ls] * (1 - w) + vamp[le - kx:le] * w   # ... cross-faded into what precedes T[0]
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

S.MUSIC = {"nazareth_morning": cue_nazareth_morning, "annunciation": cue_annunciation, "dream": cue_dream,
           "journey": cue_journey, "no_room": cue_no_room, "holy_night": cue_holy_night,
           "field_night": cue_field_night, "gloria": cue_gloria, "hurry_joy": cue_hurry_joy,
           "star_road": cue_star_road, "gifts": cue_gifts, "christmas_finale": cue_christmas_finale}
S.VAMP = {"nazareth_morning": ("G", "bed"), "annunciation": ("D", "choir"), "dream": ("D", "hush"),
          "journey": ("D", "walk"), "no_room": ("G", "hush"), "holy_night": ("G", "box"),
          "field_night": ("D5th", "drone"), "gloria": ("D", "choir"), "hurry_joy": ("D", "bed"),
          "star_road": ("G", "walk"), "gifts": ("G", "box"), "christmas_finale": ("G", "choir")}
S.METER = {"nazareth_morning": "6/8", "dream": "3/4", "holy_night": "3/4", "field_night": "6/8", "gifts": "3/4",
           "christmas_finale": "3/4"}
S.KEYS = {"nazareth_morning": "G major", "annunciation": "D major", "dream": "B minor -> D major",
          "journey": "D major", "no_room": "E minor -> G major", "holy_night": "G major",
          "field_night": "D mixolydian (drone)", "gloria": "D major", "hurry_joy": "D major",
          "star_road": "E minor -> G major", "gifts": "G major", "christmas_finale": "G major"}
S.CUE_NOTES = {
    "nazareth_morning": "MORNING tune (6/8) on flute over rocking harp, pizz and strings; celesta glints, then doubles the tune.",
    "annunciation": "Shimmer + harp glissando for the angel; his call (GLORIA bars 1-4) on flute; a pizz heartbeat when Mary is startled, calm harp; STAR motif in D at her yes; harp rises as he flies.",
    "dream": "Night: low clarinet sighs (Bm G Em F#); the angel's call on celesta with high tremolo; Joseph's promise = STAR theme's end in D on cello.",
    "journey": "ROAD tune on recorder / flute + celesta / violins over the travelling ostinato (harp eighths, pizz) and soft wood-block hooves.",
    "no_room": "Solo cello sighs in E minor (Em Am B); at 'Here's a stable' warm G major and the STAR motif on celesta.",
    "holy_night": "The lullaby: STAR theme whole on celesta (music box), rocking harp, hushed strings; flute an octave down on the second phrase; glockenspiel twinkles.",
    "field_night": "Open-fifth drone (strings, cello, bass), the PIPE tune on recorder, harp fifths and ninths, far celesta stars.",
    "gloria": "Burst of light (tremolo, harp glissando, sparkles), GLORIA softly on flute under the news; from `choir_glory` the whole tune on violins + flute with the wordless choir, glockenspiel, triangle.",
    "hurry_joy": "HURRY: staccato flute, pizz eighths, wood-block trot, tambourine; hushed harp + celesta at 'It's true!'; STAR motif in D, tender, for Mary.",
    "star_road": "Road ostinato in E minor, STAR motif in minor on celesta answered by clarinet; harp glissando and STAR home in G major when the star stops.",
    "gifts": "Celesta + glockenspiel arpeggio after `gift_chime`; STAR theme's second phrase on flute and violins, reverent.",
    "christmas_finale": "Carol-like: the STAR theme on violins + flute with the choir humming, rocking harp; held G with harp roll, glockenspiel bells, triangle.",
}
S.CUE_LUFS = {"holy_night": -20.8, "dream": -20.8, "no_room": -20.6, "field_night": -20.6, "star_road": -20.3,
              "gloria": -19.5, "christmas_finale": -19.5, "hurry_joy": -19.8, "journey": -19.9}
# No mid-cue swell: in the gloria every second is under speech and nt_27 starts 0.2 s after `choir_glory`
# (a swell there left nt_27 only 6.5 dB over the music in the 2026-12-02 preview); the score's choir entering and the
# effect itself carry the moment.
S.HIT_SFX = set()
S.HIT_FX = set()
S.NO_SWELL = set()
S.AFTER_LINE = {}
S.END_SWELL = {"christmas_finale"}
S.DIPS = {"annunciation": [("nt_04", -3.0)],    # the angel's call on flute sits right under his greeting
          "gloria": [("nt_27", -4.5)]}            # "Glory to God ..." over the full choir
S.HIT_ROWS_SFX = {"angel_shimmer", "star_twinkle", "choir_glory", "gift_chime", "donkey_hee", "baby_coo", "sheep_baa"}
S.HIT_ROWS_FX = {"heaven_rays", "golden_rays"}


# =============================================================================================== sound effects
R = lambda: me.RNG
hz = S.note_hz


def sfx_angel_shimmer(ctx):
    """the angel appears: a soft D-major glow (D6 F#6 A6 E7 sines, slow attack, gentle tremolo), eleven small bells
    rising D5 -> D7 (pentatonic) and a breath of air, in a hall; warm, no attack, no low end; 2.4 s"""
    secs = 2.4; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for p, a in (("D6", 1.0), ("F#6", .7), ("A6", .8), ("E7", .3)):
        ph = R().uniform(0, 6)
        y += a * np.sin(2 * np.pi * hz(p) * t + ph) * (1 + .3 * np.sin(2 * np.pi * 5.5 * t + ph))
    y *= np.minimum(1, t / .5) ** 2 * np.exp(-np.maximum(0, t - .8) / .6) * .22
    for i, p in enumerate(D_UP + ["E6", "F#6", "A6", "B6", "D7"]):
        b = me.partials(1.2, hz(p), [1, 2.76, 5.4], [1, .3, .1], [.45, .18, .07], strike=.04)
        me.place(y, b * (.25 + .35 * i / 16), .03 + i * .065)
    y += me.hp(me.noise(n), 6000) * np.exp(-((t - .9) / .5) ** 2) * .05
    return me.fit(me.room(me.lp(y, 10000), "hall", .4), secs, fade_in=.01, fade_out=.7)


def sfx_star_twinkle(ctx):
    """the star appears: three glassy pings (B6, D7, G7) with a slow shimmer between two close partials (the twinkle),
    then a trail of fourteen tiny high pings fading out; G major (the holy night's key); 1.8 s"""
    secs = 1.8; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for at, p, a in ((0.0, "B6", .8), (.13, "D7", .9), (.29, "G7", 1.0)):
        b = me.partials(1.4, hz(p), [1, 2.0, 3.01, 4.2], [1, .35, .12, .06], [.55, .25, .12, .06], strike=.03, detune=.004)
        me.place(y, b * a, at)
    dust = ["G7", "A7", "B7", "D8", "E7", "G7", "B7", "A7", "D8", "G7", "E7", "B7", "D8", "G7"]
    for i, p in enumerate(dust):
        at = .38 + i * .065 + R().normal(0, .01)
        b = me.partials(.4, hz(p), [1, 2.0], [1, .2], [.12, .05])
        me.place(y, b * .22 * (1 - i / 16), max(0, at))
    y += me.hp(me.noise(n), 7000) * np.exp(-((t - .6) / .45) ** 2) * .03
    return me.fit(me.room(y, "hall", .38), secs, fade_in=.002, fade_out=.6)


def sfx_gift_chime(ctx):
    """the golden gift box opens: a music-box chime G5 B5 D6 G6 on the GM celesta (70 ms apart), glockenspiel G6 + D7
    on top, a few tiny synthetic pings; warm and short; 2.0 s"""
    secs = 2.0
    ev = [(i * .07, 1.6, p, 100 - 5 * i, CELESTA, []) for i, p in enumerate(["G5", "B5", "D6", "G6"])]
    ev += [(.30, 1.4, "G6", 64, GLOCK, []), (.32, 1.4, "D7", 72, GLOCK, [])]
    x = me.gm_notes(ev, secs); x = x / (np.max(np.abs(x)) + 1e-9)
    n = len(x); sp = np.zeros(n)
    for i, p in enumerate(["D7", "G7", "B7", "D8", "G7", "B7"]):
        me.place(sp, me.partials(.5, hz(p), [1, 2.76], [1, .2], [.15, .06]) * (.5 - .06 * i), .42 + i * .07)
    return me.fit(me.room(x + .35 * sp, "hall", .3), secs, fade_in=.002, fade_out=.5)


def sfx_fire_crackle(ctx):
    """a little campfire: a soft breathing flame (band-passed noise with a slow random level) and a faint hiss, with
    small crackles (1-3 ms pops of 2-8 kHz noise, sometimes two or three together) and a few softer low pops;
    fades in and out; 3.6 s"""
    secs = 3.6; n = int(secs * SR); rng = R()
    y = me.bp(me.noise(n), 150, 1100) * (.4 + .6 * me.smooth_rand(n, 3, 0, 1)) * .22
    y += me.bp(me.noise(n), 2000, 6000) * .015 * me.smooth_rand(n, 5, 0, 1)
    tt = .08
    while tt < secs - .3:
        for j in range(int(rng.integers(1, 4))):
            m = int(.015 * SR); e = me.env_exp(m, rng.uniform(.0008, .0028))
            pop = me.bp(me.noise(m), rng.uniform(1600, 3000), rng.uniform(5500, 9000)) * e * rng.uniform(.3, 1.0)
            me.place(y, pop, tt + j * rng.uniform(.008, .035))
        if rng.random() < .22:
            m = int(.05 * SR); me.place(y, me.bp(me.noise(m), 300, 1200) * me.env_exp(m, .012) * rng.uniform(.3, .6), tt + .05)
        tt += rng.exponential(.14) + .03
    return me.fit(me.room(y, "room", .15), secs, fade_in=.3, fade_out=1.0)


def soft_voice(secs, f0, keys, scale, breath=.15, jitter=.012, vib=(5.5, .012), amp_env=None, tilt=1.8,
               gains=(0, -5, -14, -22)):
    """music_kit.voice with a softer source (harmonics falling 1/k^tilt) and quieter upper formants: rounder, less
    buzzy (the kit's voice is tuned for shouting crowds)."""
    n = int(secs * SR); t = np.arange(n) / SR
    f = f0 * (1 + jitter * me.smooth_rand(n, 25)) * (1 + vib[1] * np.sin(2 * np.pi * vib[0] * t + R().uniform(0, 6)))
    src = me.glottal(f, tilt) * (1 + .06 * me.smooth_rand(n, 18))
    src = src / (np.std(src) + 1e-9) + breath * me.noise(n) * 2.2
    y = me.formant_filter(src, keys, scale, gains=gains)
    return y if amp_env is None else y * amp_env


def _syllable(secs, f0_pts, keys, scale, breath, jitter=.02, vib=(6.0, .012), am=None, tilt=1.8):
    """one short voiced sound for a creature: an f0 contour (Hz points spread over the length), moving formants."""
    n = int(secs * SR); t = np.arange(n) / SR
    f0 = np.interp(t, np.linspace(0, secs, len(f0_pts)), f0_pts)
    env = np.minimum(1, t / .03) * np.clip((secs - t) / .07, 0, 1)
    if am is not None: env = env * (1 + am[1] * np.sin(2 * np.pi * am[0] * t))
    y = soft_voice(secs, f0, keys, scale, breath=breath, jitter=jitter, vib=vib, amp_env=env, tilt=tilt)
    return y / (np.max(np.abs(y)) + 1e-9)


def sfx_sheep_baa(ctx):
    """a sleepy sheep 'baa' (f0 300 -> 250 Hz, 'eh' -> 'ah', the bleat's 8 Hz flutter) and a lamb answering softer and
    higher ('meh', 430 Hz); small, soft, a little comic; 1.5 s"""
    secs = 1.5; n = int(secs * SR); y = np.zeros(n)
    a = _syllable(.62, [310, 300, 285, 255], [(0, "eh"), (.3, "a"), (1, "ah")], 1.12, .28, .02, (8.0, .03), (8.0, .4), 1.5)
    b = _syllable(.36, [440, 430, 395], [(0, "eh"), (1, "a")], 1.32, .3, .02, (9.5, .03), (9.5, .4), 1.5)
    me.place(y, a, .02); me.place(y, b * .45, .86)
    y = me.lp(me.hp(y, 180), 4200, order=4)
    return me.fit(me.room(y, "room", .18), secs, fade_in=.005, fade_out=.25)


def sfx_donkey_hee(ctx):
    """a small, friendly 'hee-haw, hee-haw': a breathy high 'hee' (620-700 Hz, 'i') and a rounder 'haw' (330 -> 260 Hz,
    'a' -> 'o') with a little rasp, twice, the second softer; short and cute, not a real bray; 1.2 s"""
    secs = 1.2; n = int(secs * SR); y = np.zeros(n)
    def haw(d, pts):
        h = _syllable(d, pts, [(0, "a"), (.6, "ah"), (1, "o")], 1.05, .18, .03, (7.0, .015), tilt=1.5)
        tt = np.arange(len(h)) / SR
        return h * (1 + .3 * np.sin(2 * np.pi * pts[0] / 2 * tt))       # a touch of rasp (subharmonic)
    hee = lambda d, pts: _syllable(d, pts, [(0, "i"), (1, "i")], 1.2, .5, .03, (7.0, .01), tilt=1.7)
    me.place(y, hee(.2, [620, 700, 660]) * .5, .02); me.place(y, haw(.28, [330, 305, 265]) * .8, .23)
    me.place(y, hee(.17, [600, 680, 640]) * .32, .55); me.place(y, haw(.25, [310, 285, 245]) * .55, .73)
    y = me.lp(me.hp(y, 200), 4000, order=4)
    return me.fit(me.room(y, "room", .12), secs, fade_in=.005, fade_out=.2)


def sfx_baby_coo(ctx):
    """a baby's soft coo: two tiny breathy syllables, 'ah' (420 -> 470 Hz) and 'ooh' (470 -> 560 -> 430 Hz) with a
    baby-sized vocal tract (formants x 1.55), low-passed and close; 0.9 s"""
    secs = .9; n = int(secs * SR); y = np.zeros(n)
    a = _syllable(.24, [420, 470, 455], [(0, "a"), (1, "eh")], 1.55, .3, .02, (5.0, .01), tilt=2.3)
    b = _syllable(.38, [470, 560, 520, 430], [(0, "u"), (.5, "o"), (1, "u")], 1.55, .25, .02, (5.0, .012), tilt=2.3)
    me.place(y, a * .65, .02); me.place(y, b, .29)
    y = me.lp(me.hp(y, 250), 3000, order=4)
    return me.fit(me.room(y, "room", .1), secs, fade_in=.005, fade_out=.18)


def sfx_choir_glory(ctx):
    """the sky full of angels: a wordless 'aah' D-major chord (GM choir A3 D4 F#4 A4 D5 + 'ooh' doubling, nothing under 140 Hz) thickened by
    ten soft formant voices with their own vibrato, swelling in over 0.4 s, glowing, then settling to a soft halo under the
    angel's line; the kit sparkle on top; 3.4 s"""
    secs = 3.4; n = int(secs * SR); t = np.arange(n) / SR
    pitches = ["A3", "D4", "F#4", "A4", "D5"]
    ev = [(0.0, 3.0, p, 92, CHOIR, []) for p in pitches] + [(.05, 2.9, p, 70, OOHS, []) for p in ("F#5", "A5")]
    x = me.gm_notes(ev, secs); x = x / (np.max(np.abs(x)) + 1e-9)
    v = np.zeros(n)
    for i in range(10):
        p = pitches[1 + i % 4]; d = 2.9; m = int(d * SR); tt = np.arange(m) / SR
        env = np.minimum(1, tt / .45) * np.clip((d - tt) / .6, 0, 1)
        s_ = soft_voice(d, np.full(m, hz(p) * (1 + R().normal(0, .003))), [(0, "a"), (1, "ah")], 1.18, breath=.12,
                        jitter=.006, vib=(5.2 + R().uniform(-.5, .5), .012), amp_env=env, tilt=1.6)
        me.place(v, s_ / (np.std(s_) + 1e-9), R().uniform(0, .08))
    v = me.lp(v / (np.max(np.abs(v)) + 1e-9), 6000)
    sp = me.sfx_sparkle(); spark = np.zeros(n); me.place(spark, sp, .15)
    y = me.hp(x + .45 * v, 140, order=4) + .25 * spark
    shape = np.minimum(1, t / .4) ** 1.5 * np.where(t < 1.1, 1.0, .35 + .65 * np.exp(-(t - 1.1) / .5))
    return me.fit(me.room(y * shape, "hall", .45), secs, fade_in=.01, fade_out=.8)


S.SFX = {"angel_shimmer": sfx_angel_shimmer, "donkey_hee": sfx_donkey_hee, "star_twinkle": sfx_star_twinkle,
         "baby_coo": sfx_baby_coo, "fire_crackle": sfx_fire_crackle, "sheep_baa": sfx_sheep_baa,
         "choir_glory": sfx_choir_glory, "gift_chime": sfx_gift_chime}
S.SFX_SEED = {}
S.SFX_SHAPE = {}
# recommended playback gain (dB); the files peak at -3 dBFS
# (measured in the engine mix 2026-12-02, effect vs music over the effect's loud frames: shimmer -4/+1 dB, donkey -1,
# twinkle +4, coo +4 (kept back: a weak synth sound), fire crackles -5, sheep -2, choir -3 (blends with the score's
# own choir), gift chime -1)
S.SFX_GAIN = {"angel_shimmer": -11, "donkey_hee": -9, "star_twinkle": -10, "baby_coo": -17, "fire_crackle": -6,
              "sheep_baa": -13, "choir_glory": -8, "gift_chime": -9}
S.SFX_NOTES = {k: f.__doc__.split("\n")[0].strip() + (" " + " ".join(l.strip() for l in f.__doc__.split("\n")[1:]) if "\n" in f.__doc__ else "")
               for k, f in S.SFX.items()}
S.LOOP_SECS = {}
S.LOOP_STOP_CUE = {}


# =============================================================================================== preview (partial voices)
def build_preview(tl):
    """Saul's preview, but it tolerates missing voice clips while the voices are still being made: missing lines are
    silent in the mix and left out of the voice-over-bed table."""
    vd = f"{S.LS}/audio/voice/zh"
    voiced = [l for l in tl["lines"] if os.path.exists(f"{vd}/{l['id']}.wav")]
    orig = vm.load
    vm.load = lambda p: np.zeros(1) if (not os.path.exists(p) and "/voice/" in p) else orig(p)
    try:
        mix = vm.engine_mix(SID, tl, "zh", S.MUSIC_DIR, S.SFX_DIR)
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
    d = json.load(open(p)); d["rule"] = d["rule"].replace("music_saul.py", "music_nativity.py")
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--stems", action="store_true", help="print per-stem levels while rendering")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("NT_WORK", "/tmp/nativity_music"), "music"))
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
