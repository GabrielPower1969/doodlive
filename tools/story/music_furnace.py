#!/usr/bin/env python3
"""Original score and sound effects for "Three Friends in the Fire" (story pack `furnace`; docs/furnace/CONTRACT.md §7,
docs/furnace/MUSIC.md).

Built like tools/story/music_job.py (copied, not imported): this script runs tools/story/music_saul.py as a module and
re-points it at this pack (paths, cue table, effect table), so the shared engine (music_kit), the loop-section /
loudness machinery and the cues.json / mix.json formats are exactly Saul's; nativity's loop hand-over fix (render_cue)
is carried over. All eleven cues and the effects are new and written for this pack (2026-12-02).

Palette: Babylon's court and the friends' quiet courage. The king has a pompous little brass march (horns, trumpet,
tambourine, timpani) that turns comic when he is cross (stomping bassoon and tuba, muted-trumpet squeals) and warm
when he praises God (the same tune as a slow hymn with choir). The three friends have a steady hymn (BRAVE) that grows
from a lone flute to horns, violins and choir. The furnace is a D minor ostinato of pizz and tremolo strings with
timpani: exciting, never frightening. The angel in the fire: soft strings, wordless choir, harp and celesta.

Two original themes (none quotes or paraphrases a hymn, march or film tune; see MUSIC.md):
  * KING (B flat major, 4/4, 4 bars): Bb-F-Bb-D | C-Bb-A-Bb | D-Eb-F-D | C-A-Bb.
  * BRAVE (F major, 4/4, 8 bars): C-F-E-F | G-F-D | C-D-F-G | A || A-G-F-D | C-D-F | E-G-F-E | F.

Every time comes from the timeline, read on every run (voice_margin.lang_timeline: the play as the phone runs it in
Chinese); sections inside a cue follow the line ids (fu_xx) and the effects, so a re-time moves them. Rerun after any
re-time:  python3 tools/story/music_furnace.py
Usage: python3 tools/story/music_furnace.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--stems]
       [--tmp DIR]   (scratch default /tmp/music_pj/furnace, emptied per cue and removed at exit)
"""
import argparse, atexit, json, math, os, shutil, sys, tempfile
import numpy as np
from scipy.io import wavfile


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (engine glue, build, doc)
import voice_margin as vm                                                  # noqa: E402

SID = "furnace"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_furnace_"

me = S.me
SR = S.SR
note, mel = me.note, me.mel
from music_kit import (HARP, CELESTA, GLOCK, XYLO, STRINGS, SLOW_STR, TREM_STR, PIZZ, CELLO, CBASS,  # noqa: E402
                       CHOIR, OOHS, FLUTE, RECORDER, OBOE, BASSOON, CLARINET, TIMPANI, TUBA, HORN, MUTED_TPT, TRUMPET,
                       DRUMS, TRIANGLE, HI_WOOD, LO_WOOD, TAMB)

S.SUSTAIN |= {OBOE, MUTED_TPT}            # the DLS bank decays these too (Saul's sustain fix)
S.CH.update({"Fm": ["F2", "C3", "F3", "Ab3"], "Db": ["Db3", "Ab3", "Db4", "F4"], "Bbm": ["Bb2", "F3", "Bb3", "Db4"],
             "C7": ["C3", "G3", "Bb3", "E4"], "Csus": ["C3", "G3", "C4", "F4"], "Fsus": ["F2", "C3", "F3", "Bb3"],
             "Ebm": ["Eb3", "Bb3", "Eb4", "Gb4"], "Bb": ["Bb2", "F3", "Bb3", "D4"], "Eb": ["Eb3", "Bb3", "Eb4", "G4"]})
P, pad, chord, low, segs = S.P, S.pad, S.chord, S.low, S.segs

# =============================================================================================== themes (original)
# KING (B flat major, 4/4, 4 bars): a pompous little march: Bb-F-Bb-D | C-Bb-A-Bb | D-Eb-F-D | C-A-Bb.
KING = {0: [("Bb4", 1.5), ("F4", .5), ("Bb4", 1), ("D5", 1)], 1: [("C5", 1), ("Bb4", .5), ("A4", .5), ("Bb4", 2)],
        2: [("D5", 1.5), ("Eb5", .5), ("F5", 1), ("D5", 1)], 3: [("C5", 1), ("A4", 1), ("Bb4", 2)]}
KING_HARM = {0: [("Bb", 4)], 1: [("F", 2), ("Bb", 2)], 2: [("Bb", 2), ("Eb", 2)], 3: [("F", 2), ("Bb", 2)]}
# BRAVE (F major, 4/4, 8 bars): the friends' steady hymn: C-F-E-F | G-F-D | C-D-F-G | A ‖ A-G-F-D | C-D-F | E-G-F-E | F.
BRAVE = {0: [("C5", 1), ("F5", 1), ("E5", 1), ("F5", 1)], 1: [("G5", 1.5), ("F5", .5), ("D5", 2)],
         2: [("C5", 1), ("D5", 1), ("F5", 1), ("G5", 1)], 3: [("A5", 3), (None, 1)],
         4: [("A5", 1), ("G5", 1), ("F5", 1), ("D5", 1)], 5: [("C5", 1.5), ("D5", .5), ("F5", 2)],
         6: [("E5", 1), ("G5", 1), ("F5", 1), ("E5", 1)], 7: [("F5", 3), (None, 1)]}
BRAVE_HARM = {0: [("F", 2), ("C", 2)], 1: [("Bb", 2), ("Gm", 2)], 2: [("F", 2), ("Bb", 2)], 3: [("F", 4)],
              4: [("F", 2), ("Bb", 2)], 5: [("F", 2), ("Bb", 2)], 6: [("C", 4)], 7: [("F", 4)]}
# FIRE: a D minor ostinato (eighths D-A-D'-A on low strings), the furnace's heartbeat.
FIRE_BASS = ["D2", "A2", "D3", "A2"]


def march_bed(snare=None, cb=None, padp=None, brass=None, v=1.0):
    """The king's march: tambourine on 2 and 4, bass on 1 and 3, a brass chord stab on 1."""
    def fn(bb, nme, d):
        ps = chord(nme)
        for q in range(int(d)):
            if cb: cb.add(bb + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .5, (44 if q % 2 == 0 else 34) * v)
            if snare and q % 2 == 1: snare.add(bb + q, TAMB, .2, 32 * v)
        if padp: pad(padp, bb, nme, d, int(26 * v), (44, 60))
        if brass: brass.chord(bb, [ps[1] + 12, ps[2] + 12, ps[3] + 12], .6, 40 * v)
    return fn


def fire_bed(pz=None, trem=None, cb=None, timp=None, v=1.0):
    def fn(bb, nme, d):
        ps = chord(nme)
        for j in range(int(d * 2)):
            if pz: pz.add(bb + j * .5, low(ps[0]) + (0, 7, 12, 7)[j % 4], .35, (44 if j % 4 == 0 else 32) * v)
        if trem: trem.chord(bb, [ps[1] + 12, ps[2] + 12], d + .1, 30 * v)
        if cb: cb.add(bb, low(ps[0]), d, 32 * v)
        if timp: timp.add(bb, "D2" if nme in ("Dm", "D", "Bb") else "A2", .8, 40 * v)
    return fn


def brave_bed(harp=None, padp=None, cb=None, oohs=None, v=1.0):
    def fn(bb, nme, d):
        ps = chord(nme)
        if padp: pad(padp, bb, nme, d, int(30 * v), (48, 66))
        if harp: arp(harp, bb, nme, d, 30 * v, step=.5, pat=(0, 1, 2, 3, 2, 1))
        if cb: cb.add(bb, low(ps[0]), d, 30 * v)
        if oohs: oohs.chord(bb, [ps[1] + 12, ps[3] + 12], d + .2, 32 * v)
    return fn


def play_plan(plan, s, bpb, harm, theme, bed, lead, vel, **kw):
    for bar, k in enumerate(plan):
        b = bar * bpb
        segs(b, [(harm[0][0][0], bpb)] if k is None else harm[k], bed)
        if k is not None and lead is not None:
            mel(lead, b, theme[k], vel, **kw)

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
    return S.beat_of(s, c.first(kind, id=sid), default)


def bar_at(s, n, beat, default, lo=0, hi=None):
    hi = n if hi is None else hi
    q = default if beat is None else int(math.floor(beat / s.bpb + .5))
    return int(np.clip(q, lo, max(lo, hi)))


def bar_of(s, n, beat, default, lo=0, hi=None):
    hi = n - 1 if hi is None else hi
    q = default if beat is None else int(math.floor(beat / s.bpb + 1e-6))
    return int(np.clip(q, lo, max(lo, hi)))


def last_bars(count, seq):
    if count <= 0: return []
    return list(seq[-count:]) if count <= len(seq) else [None] * (count - len(seq)) + list(seq)


def glints(p, b, pitches, step, vel, dur=2.5):
    for i, pt in enumerate(pitches): p.add(b + i * step, pt, dur, vel - 3 * i)


def gliss(p, b, pitches, step, vel, dur=2.0):
    for i, pt in enumerate(pitches): p.add(b + i * step, pt, dur, vel + 8 * i / max(1, len(pitches) - 1))


F_UP = ["F3", "G3", "A3", "C4", "D4", "F4", "G4", "A4", "C5", "D5", "F5", "G5", "A5", "C6"]


def pluck_bed(harp=None, pz=None, cb=None, padp=None, v=1.0):
    """Plucked strings in 3/4: pizz bass on 1 (fifth on 3), harp broken chord on the beats, soft strings."""
    def fn(bb, nme, d):
        ps = chord(nme)
        if pz:
            for q in range(int(d)): pz.add(bb + q, low(ps[0]) + (0 if q == 0 else 12 if q == 1 else 7), .4, (50 if q == 0 else 38) * v)
        if harp:
            for j in range(int(d * 2)): harp.add(bb + j * .5, ps[(0, 1, 2, 3, 2, 1)[j % 6]] + 12, 1.2, (38 if j == 0 else 30) * v)
        if cb: cb.add(bb, low(ps[0]), d, 30 * v)
        if padp: pad(padp, bb, nme, d, int(28 * v), (46, 62))
    return fn


def hymn_bed(padp=None, oohs=None, harp=None, cb=None, v=1.0):
    """The soft hymn for God: strings and wordless choir holding the chords, a slow harp."""
    def fn(bb, nme, d):
        ps = chord(nme)
        if padp: pad(padp, bb, nme, d, int(34 * v), (56, 80))
        if oohs: oohs.chord(bb, [ps[1] + 12, ps[2] + 12, ps[3] + 12], d + .2, 34 * v)
        if harp: arp(harp, bb, nme, d, 32 * v, step=1, pat=(0, 1, 2, 3))
        if cb: cb.add(bb, low(ps[0]), d, 30 * v)
    return fn


def answer(ob, bsn, b, k):
    """An animal answer in a held bar: oboe 'baa' (a bleating repeated note) or bassoon 'moo' (a low note that sags)."""
    if k % 2 == 0:
        for j in range(3): ob.add(b + 1 + j * .22, "A5", .18, 46 - 4 * j)
    else:
        bsn.add(b + 1, "C3", 1.6, 50)


# =============================================================================================== the cues


# =============================================================================================== the cues
def cue_gold_statue(c):
    """The gold statue of Babylon (B flat major, 4/4): the KING march on horns and trumpet over tambourine, bass and a
    brass stab, glockenspiel glints when the statue shines (`shine`); the second time with clarinet and xylophone, a
    little pompous and comic for the king's 'Look! My gold statue!' (fu_02)."""
    s = S.Score(c, 104, 4); n = s.bars
    hn = P(s, "horns", HORN, -6, .45, lp=3800, human=.005)
    tp = P(s, "trumpet", TRUMPET, -7, .45, lp=5000, human=.004)
    cl = P(s, "clarinet", CLARINET, -8, .4, human=.005)
    xy = P(s, "xylophone", XYLO, -10, .4)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    tb = P(s, "tambourine", DRUMS, 2, .2, human=.003)
    cb = P(s, "contrabass", CBASS, -14, .3, lp=1000)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3200)
    timp = P(s, "timpani", TIMPANI, -8, .35)
    plan = me.fill_phrase(n, 4, 4, min_intro=1)
    q2 = bar_at(s, n, lb(s, c, "fu_02"), n // 2, lo=1, hi=max(1, n - 1))
    for bar, k in enumerate(plan):
        b = bar * 4
        segs(b, [("Bb", 4)] if k is None else KING_HARM[k], march_bed(tb, cb, padp, None))
        if k is None:
            timp.add(b, "F2", .6, 40); timp.add(b + 2, "Bb1", .6, 44); continue
        if bar < q2:
            mel(hn, b, KING[k], 56, legato=.85); mel(tp, b, KING[k], 44, legato=.8, shift=12) if k in (2, 3) else None
        else:
            mel(cl, b, KING[k], 54, legato=.8); xy.add(b, note(KING[k][0][0]) + 12, .4, 36)
    sh = eb(s, c, "shine")
    if sh is not None: glints(gl, sh, ["Bb6", "D7", "F7", "Bb7"], .25, 44, 2.5)
    fe = (n - 1) * 4
    hn.chord(fe, ["Bb3", "D4", "F4"], 3.5, 48); cb.add(fe, "Bb1", 3.5, 40)
    return s


def cue_the_order(c):
    """The order (B flat major, 4/4): the KING tune soft on bassoon as the officials gather (fu_03); for the king's
    proclamation (fu_04) held low strings with horn calls between the phrases; then at `fanfare` the music of Babylon
    bursts out (fu_05: 'toot-toot, strum-strum, boom!'): the march on trumpet + horns, harp strums, xylophone,
    tambourine and timpani, cheerful and comic, landing on Bb."""
    s = S.Score(c, 100, 4); n = s.bars
    bsn = P(s, "bassoon", BASSOON, -6, .35, human=.005)
    hn = P(s, "horns", HORN, -6, .45, lp=3800, human=.005)
    tp = P(s, "trumpet", TRUMPET, -6, .45, lp=5000, human=.004)
    harp = P(s, "harp", HARP, -7, .45)
    xy = P(s, "xylophone", XYLO, -10, .4)
    tb = P(s, "tambourine", DRUMS, 2, .2, human=.003)
    timp = P(s, "timpani", TIMPANI, -7, .35)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=3000)
    cb = P(s, "contrabass", CBASS, -14, .3, lp=900)
    q_p = bar_at(s, n, lb(s, c, "fu_04"), max(1, n // 3), lo=1, hi=max(1, n - 4))
    q_f = bar_at(s, n, eb(s, c, "fanfare"), max(q_p + 1, n - 4), lo=q_p + 1, hi=max(q_p + 1, n - 2))
    for i, bar in enumerate(range(q_p)):
        k = i % 4; b = bar * 4
        segs(b, KING_HARM[k], lambda bb, nme, d: (pad(padp, bb, nme, d, 26, (44, 58)), cb.add(bb, low(chord(nme)[0]), d, 28)))
        mel(bsn, b, KING[k], 50, legato=.8, shift=-12)
    for bar in range(q_p, q_f):
        b = bar * 4; nme = ("Bb", "Gm", "Eb", "F")[(bar - q_p) % 4]
        pad(padp, b, nme, 4, 30, (48, 64)); cb.add(b, low(chord(nme)[0]), 4, 30)
        hn.add(b + 3, chord(nme)[3] + 12, .8, 40); hn.add(b + 3.5, chord(nme)[3] + 17, .5, 40)
    for i, bar in enumerate(range(q_f, n)):
        k = i % 4; b = bar * 4
        segs(b, KING_HARM[k], march_bed(tb, cb, padp, hn, 1.1))
        mel(tp, b, KING[k], 56, legato=.8)
        for q in range(4): harp.chord(b + q, [chord(KING_HARM[k][0][0])[j] + 12 for j in (1, 2, 3)], .5, 34, strum=.03)
        xy.add(b, note(KING[k][0][0]) + 12, .4, 38); xy.add(b + 2, note(KING[k][-1][0]) + 12, .4, 34)
        timp.add(b, "Bb1", .6, 46)
    fe = (n - 1) * 4
    tp.add(fe + 2, "Bb5", 1.8, 52); hn.chord(fe + 2, ["D4", "F4", "Bb4"], 1.8, 50); timp.add(fe + 2, "Bb1", 1.5, 52)
    return s


def cue_still_standing(c):
    """Three still standing (F major, 4/4): a hush after the march: a soft F pad; the BRAVE hymn's first phrase on a
    flute for 'three young men were still standing tall' (fu_06), the oboe for Meshach's 'We worship Him alone' and
    Abednego's polite no (fu_07-08), over harp; ends on F."""
    s = S.Score(c, 76, 4); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .4, human=.006)
    ob = P(s, "oboe", OBOE, -8, .4, human=.005)
    harp = P(s, "harp", HARP, -8, .45)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=3000)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    q_m = bar_at(s, n, lb(s, c, "fu_07"), n // 2, lo=1, hi=max(1, n - 2))
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 4
        segs(b, [("F", 4)] if k is None else BRAVE_HARM[k], brave_bed(harp, padp, cb, None, .85))
        if k is None: continue
        mel(ob if bar >= q_m else fl, b, BRAVE[k], 50, legato=.95, vib=True)
    return s


def cue_king_angry(c):
    """The king gets angry (D minor, 4/4): a comic temper: stomping bassoon and tuba staccato, muted-trumpet squeals,
    a timpani thump on every stamp and on `grumble`; for 'what god could save you?' (fu_10) a held tremolo D minor
    with low horn, ending on A (a question)."""
    s = S.Score(c, 112, 4); n = s.bars
    bsn = P(s, "bassoon", BASSOON, -5, .3, human=.004)
    tu = P(s, "tuba", TUBA, -6, .3, lp=1800, human=.004)
    mt = P(s, "muted trumpet", MUTED_TPT, -3, .35, human=.004)
    trem = P(s, "tremolo strings", TREM_STR, -9, .5, lp=3500)
    hn = P(s, "horn", HORN, -8, .45, lp=3000)
    timp = P(s, "timpani", TIMPANI, -6, .35)
    pz = P(s, "pizz", PIZZ, -9, .25)
    q_q = bar_at(s, n, lb(s, c, "fu_10"), max(2, n // 2), lo=1, hi=max(1, n - 2))
    STOMP = [("D3.", .5), ("D3.", .5), ("F3.", .5), ("D3.", .5), ("A3.", 1), ("G#3.", .5), ("A3.", .5)]
    for bar in range(q_q):
        b = bar * 4
        mel(bsn, b, STOMP, 52, legato=.6); mel(tu, b, STOMP, 46, legato=.6, shift=-12)
        timp.add(b, "D2", .5, 46); timp.add(b + 2, "A1", .5, 40)
        if bar % 2 == 1: mt.add(b + 3, "A5", .3, 44); mt.add(b + 3.3, "Bb5", .5, 46)
        for q in range(4): pz.add(b + q, "D3" if q % 2 == 0 else "A2", .3, 36)
    for bar in range(q_q, n):
        b = bar * 4; nme = "Dm" if bar < n - 1 else "A"
        trem.chord(b, [chord(nme)[j] + 12 for j in (1, 2, 3)], 4.1, 38); trem.ramp(b, b + 4, 11, 40, 85)
        hn.add(b, chord(nme)[0] + 12, 3.8, 38); pz.add(b, low(chord(nme)[0]), .4, 40)
    g = eb(s, c, "grumble")
    if g is not None: timp.add(g, "D2", .6, 50)
    return s


def cue_brave_answer(c):
    """Even if He does not (F major, 4/4): the BRAVE hymn whole: a warm cello for Shadrach (fu_11), the clarinet for
    Meshach (fu_12), the horn with violins and the wordless choir for Abednego's 'even if He does not' (fu_13, from
    `faith_glow`), gentle harp for the narrator's 'very, very brave' (fu_14); ends on F."""
    s = S.Score(c, 72, 4); n = s.bars
    vc = P(s, "cello", CELLO, -5, .45, lp=2600, human=.007)
    cl = P(s, "clarinet", CLARINET, -6, .45, human=.006)
    hn = P(s, "horn", HORN, -6, .45, lp=3500, human=.006)
    vln = P(s, "violins", STRINGS, -11, .5, lp=5500, human=.006)
    oohs = P(s, "choir ooh", OOHS, -15, .65, lp=4500)
    harp = P(s, "harp", HARP, -8, .45)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=3000)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    q_m = bar_at(s, n, lb(s, c, "fu_12"), max(1, n // 4), lo=1, hi=max(1, n - 3))
    q_a = bar_at(s, n, lb(s, c, "fu_13"), q_m + 1, lo=q_m + 1, hi=max(q_m + 1, n - 2))
    q_n = bar_at(s, n, lb(s, c, "fu_14"), n - 1, lo=q_a + 1, hi=max(q_a + 1, n - 1))
    plan = me.fill_phrase(n, 8, 4, min_intro=0)
    for bar, k in enumerate(plan):
        b = bar * 4
        big = q_a <= bar < q_n
        segs(b, [("F", 4)] if k is None else BRAVE_HARM[k], brave_bed(harp, padp, cb, oohs if big else None, 1.1 if big else .9))
        if k is None: continue
        if bar < q_m: mel(vc, b, BRAVE[k], 52, legato=.97, vib=True, shift=-12)
        elif bar < q_a: mel(cl, b, BRAVE[k], 52, legato=.95, vib=True)
        elif bar < q_n:
            mel(hn, b, BRAVE[k], 58, legato=.96, vib=True, shift=-12); mel(vln, b, BRAVE[k], 46, legato=.97, vib=True)
        else: mel(cl, b, BRAVE[k], 40, legato=.95, vib=True)
    return s


def cue_seven_times(c):
    """Seven times hotter (D minor, 4/4): the FIRE ostinato (pizz and low strings in eighths) with tremolo strings
    rising bar by bar; at `fire_roar` a timpani roll and a bright brass chord, then the ostinato gets busier while the
    three friends walk calmly to the door: the BRAVE hymn's first phrase on the horn above the fire (fu_16) – exciting,
    never frightening; ends on an open D."""
    s = S.Score(c, 96, 4); n = s.bars
    pz = P(s, "pizz", PIZZ, -7, .25)
    trem = P(s, "tremolo strings", TREM_STR, -9, .5, lp=4500)
    cb = P(s, "contrabass", CBASS, -13, .3, lp=900)
    timp = P(s, "timpani", TIMPANI, -7, .35)
    br = P(s, "brass", HORN, -6, .45, lp=4000)
    tp = P(s, "trumpet", TRUMPET, -8, .45, lp=5000)
    hn = P(s, "horn (brave)", HORN, -5, .45, lp=3500, human=.006)
    fr = eb(s, c, "fire_roar")
    q_r = bar_of(s, n, fr, 1, lo=0, hi=max(0, n - 2))
    q_b = bar_at(s, n, lb(s, c, "fu_16"), q_r + 1, lo=q_r + 1, hi=max(q_r + 1, n - 1))
    HARM = ["Dm", "Dm", "Bb", "A"]
    for bar in range(n):
        b = bar * 4; nme = HARM[bar % 4] if bar < n - 1 else "D"
        fire_bed(pz, trem, cb, timp, .8 + .25 * min(1.0, bar / max(1, q_r + 1)))(b, nme, 4)
        trem.ramp(b, b + 4, 11, 40 + 6 * min(bar, 6), 70 + 4 * min(bar, 6))
    if fr is not None:
        S.roll(timp, max(0.0, fr - 1.5), fr, "D2", 30, 62, step=.15)
        br.chord(fr, ["D4", "F4", "A4", "D5"], 2.5, 56); tp.add(fr, "A5", 2.0, 48)
    for i, k in enumerate(range(4)):
        bar = q_b + i
        if bar >= n: break
        mel(hn, bar * 4, BRAVE[k], 54, legato=.95, vib=True, shift=-12)
    return s


def cue_four_in_fire(c):
    """Four men in the fire (F major, 4/4): wonder. A xylophone and pizz 'jump' for the king's surprise (fu_17); then
    at `angel_chime` the hymn of strings and wordless choir with harp and celesta glints for the angel in the fire, the
    king's astonished questions over it (fu_18-19); the BRAVE hymn's last phrase on flute for 'God's angel, sent to keep
    them safe' (fu_20); ends on F."""
    s = S.Score(c, 80, 4); n = s.bars
    xy = P(s, "xylophone", XYLO, -9, .4)
    pz = P(s, "pizz", PIZZ, -8, .25)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3200)
    oohs = P(s, "choir ooh", OOHS, -15, .65, lp=4500)
    harp = P(s, "harp", HARP, -7, .45)
    cel = P(s, "celesta", CELESTA, -10, .6)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    fl = P(s, "flute", FLUTE, -6, .4, human=.006)
    ac = eb(s, c, "angel_chime")
    q_j = bar_at(s, n, lb(s, c, "fu_17"), 0, lo=0, hi=max(0, n - 4))
    q_n = bar_at(s, n, lb(s, c, "fu_20"), n - 2, lo=1, hi=max(1, n - 1))
    jb = lb(s, c, "fu_17")
    if jb is not None:
        xy.add(jb + 1, "D6", .3, 46); xy.add(jb + 1.25, "A6", .3, 50); pz.chord(jb + 1, ["D3", "A3"], .3, 46)
    if ac is not None: glints(cel, ac, ["F6", "A6", "C7", "F7"], .3, 42)
    HYMN = ["F", "Bb", "F", "C", "Dm", "Bb", "C", "F"]
    for i, bar in enumerate(range(n)):
        b = bar * 4; nme = HYMN[i % 8] if bar < n - 1 else "F"
        hymn_bed(padp, oohs, harp, cb, .9 if bar < q_n else 1.0)(b, nme, 4)
        if i % 2 == 1: glints(cel, b + 2, [chord(nme)[3] + 24, chord(nme)[2] + 24], .5, 30)
    for i, k in enumerate((4, 5, 6, 7)):
        bar = q_n - 2 + i
        if 0 <= bar < n: mel(fl, bar * 4, BRAVE[k], 46, legato=.96, vib=True)
    return s


def cue_come_out(c):
    """Come out! (F major, 4/4): bright and eager: the BRAVE hymn on clarinet over rippling harp arpeggios and pizz as
    the king calls (fu_21) and the three walk out of the fire; at the angel's goodbye (`angel_chime`) a celesta and harp
    glissando rising away; the hymn's end on flute (fu_22); ends on F."""
    s = S.Score(c, 92, 4); n = s.bars
    cl = P(s, "clarinet", CLARINET, -6, .4, human=.006)
    fl = P(s, "flute", FLUTE, -7, .4, human=.006)
    harp = P(s, "harp", HARP, -7, .45)
    pz = P(s, "pizz", PIZZ, -9, .25)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3200)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    cel = P(s, "celesta", CELESTA, -10, .6)
    q_g = bar_at(s, n, lb(s, c, "fu_22"), n - 2, lo=1, hi=max(1, n - 1))
    plan = me.fill_phrase(n, 8, 4, min_intro=0)
    for bar, k in enumerate(plan):
        b = bar * 4
        hm = [("F", 4)] if k is None else BRAVE_HARM[k]
        segs(b, hm, brave_bed(harp, padp, cb, None, 1.0))
        for q in range(4): pz.add(b + q, low(chord(hm[0][0])[0]) + (0 if q % 2 == 0 else 7), .3, 34)
        if k is None: continue
        mel(fl if bar >= q_g else cl, b, BRAVE[k], 52, legato=.92, vib=True)
    for t in c.all("sfx", id="angel_chime"):
        bt = s.at(t)
        if bt is not None:
            gliss(cel, bt, [note(p) for p in ("F5", "A5", "C6", "F6", "A6", "C7", "F7")], .12, 36, 1.5)
            gliss(harp, bt, [note(p) for p in ("F3", "A3", "C4", "F4", "A4", "C5", "F5", "A5")], .08, 34, 1.5)
    return s


def cue_not_a_hair(c):
    """Not one hair singed (F major, 4/4): playful counting: pizz and xylophone in staccato, an oboe ticking off the
    wonders one by one (fu_23), two oboe 'sniffs' and a bassoon chuckle for Abednego's sniff (fu_24), the BRAVE hymn's
    end bright on flute for 'God was with us in the fire!' (fu_25); ends on F."""
    s = S.Score(c, 108, 4); n = s.bars
    pz = P(s, "pizz", PIZZ, -8, .25)
    xy = P(s, "xylophone", XYLO, -10, .4)
    ob = P(s, "oboe", OBOE, -7, .35, human=.004)
    bsn = P(s, "bassoon", BASSOON, -7, .3, human=.004)
    fl = P(s, "flute", FLUTE, -6, .4, human=.006)
    harp = P(s, "harp", HARP, -8, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    q_s = bar_at(s, n, lb(s, c, "fu_24"), n // 2, lo=1, hi=max(1, n - 3))
    q_g = bar_at(s, n, lb(s, c, "fu_25"), n - 2, lo=q_s + 1, hi=max(q_s + 1, n - 1))
    TICK = [("C5.", .5), ("F5.", .5), (None, .5), ("A5.", .5), ("G5.", .5), ("F5.", .5), ("C5.", 1)]
    for bar in range(n):
        b = bar * 4; nme = ("F", "C", "Bb", "F")[bar % 4] if bar < n - 1 else "F"
        for q in range(4): pz.add(b + q, low(chord(nme)[0]) + (0 if q % 2 == 0 else 7), .3, 38)
        pad(padp, b, nme, 4, 24, (40, 56)); cb.add(b, low(chord(nme)[0]), 4, 26)
        if bar < q_s:
            mel(ob, b, TICK, 46, legato=.6); xy.add(b + 3, chord(nme)[3] + 24, .3, 32)
        elif bar < q_g:
            if bar == q_s:
                ob.add(b + .2, "A5", .15, 40); ob.add(b + .5, "A5", .15, 40)
                bsn.add(b + 1.5, "C3", .3, 46); bsn.add(b + 1.9, "F3", .3, 46); bsn.add(b + 2.3, "C3", .5, 44)
            arp(harp, b, nme, 4, 30, step=.5)
    for i, k in enumerate((6, 7)):
        bar = q_g + i
        if bar < n: mel(fl, bar * 4, BRAVE[k], 56, legato=.95, vib=True)
    return s


def cue_king_praises(c):
    """The king praises God (F major, 4/4): the KING tune turned into a warm hymn (in F, slow) on horns and strings with
    the wordless choir as the king, humbled, praises the God of the three friends (fu_26-27); then at `crowd_cheer` a
    bright tutti: trumpet, tambourine, glockenspiel and harp for the happy ending (fu_28); ends on F."""
    s = S.Score(c, 84, 4); n = s.bars
    hn = P(s, "horns", HORN, -6, .45, lp=3800, human=.006)
    vln = P(s, "violins", STRINGS, -10, .5, lp=6000, human=.006)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    tp = P(s, "trumpet", TRUMPET, -7, .45, lp=5000)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=3200)
    cb = P(s, "contrabass", CBASS, -14, .3, lp=1000)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    tb = P(s, "tambourine", DRUMS, 2, .2, human=.003)
    cc_ = eb(s, c, "crowd_cheer")
    q_c = bar_of(s, n, cc_, max(1, n - 3), lo=1, hi=max(1, n - 1))
    KF = {k: shift_items(v, -5) for k, v in KING.items()}                 # KING a fourth down: in F
    KFH = {0: [("F", 4)], 1: [("C", 2), ("F", 2)], 2: [("F", 2), ("Bb", 2)], 3: [("C", 2), ("F", 2)]}
    for bar in range(n):
        b = bar * 4; k = bar % 4
        big = bar >= q_c
        segs(b, KFH[k], hymn_bed(padp, oohs, harp, cb, 1.1 if big else .95))
        if bar < q_c:
            mel(hn, b, KF[k], 54, legato=.96, vib=True); mel(vln, b, KF[k], 40, legato=.97, vib=True, shift=12)
        else:
            mel(tp, b, KF[k], 54, legato=.85); tb.add(b + 1, TAMB, .2, 34); tb.add(b + 3, TAMB, .2, 34)
            gl.add(b, note(KF[k][0][0]) + 12, 1.2, 34)
    fe = (n - 1) * 4
    gliss(harp, fe, [note(p) for p in ("F2", "C3", "F3", "A3", "C4", "F4", "A4", "C5", "F5")], .07, 46, 3)
    return s


def cue_be_brave(c):
    """Be brave, love God (F major, 4/4): the BRAVE hymn full and warm: violins with the flute an octave up, horns and
    the wordless choir, harp arpeggios, for Abednego's and Shadrach's words to the child (fu_29-30, Isaiah 43:2); a held
    F with a harp roll, glockenspiel and triangle under the closing sparkle."""
    s = S.Score(c, 76, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -9, .5, lp=6000, human=.006)
    fl = P(s, "flute", FLUTE, -8, .4, human=.005)
    hn = P(s, "horns", HORN, -8, .45, lp=3600)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=3400)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    tri = P(s, "triangle", DRUMS, 4, .4, human=.003)
    plan = me.fill_phrase(n - 1, 8, 4, min_intro=0) + [None]
    for bar, k in enumerate(plan):
        b = bar * 4
        hm = [("F", 4)] if k is None else BRAVE_HARM[k]
        segs(b, hm, brave_bed(harp, padp, cb, oohs, 1.0))
        if k is None: continue
        mel(vln, b, BRAVE[k], 54, legato=.97, vib=True); mel(fl, b, BRAVE[k], 40, legato=.95, vib=True, shift=12)
        hn.add(b, chord(hm[0][0])[2] + 12, 3.6, 34)
    fe = (n - 1) * 4; ps = chord("F")
    vln.chord(fe, [note("A5"), note("C6"), note("F6")], 4, 50, strum=.04); fl.add(fe, "F6", 4, 48)
    oohs.chord(fe, [ps[1] + 12, ps[2] + 12, ps[3] + 12], 4, 42)
    gliss(harp, fe, [note(p) for p in ("F2", "C3", "F3", "A3", "C4", "F4", "A4", "C5", "F5")], .07, 46, 3)
    glints(gl, fe + .3, ["F6", "A6", "C7", "F7"], .28, 40, 3); tri.add(fe, TRIANGLE, 3, 42)
    cb.add(fe, "F2", 4, 42)
    return s


def _render_cue(tl, name, c, need):
    """music_nativity.render_cue, unchanged (via music_job.py) (nativity's loop hand-over fix: the first loop repeat is the bed as rendered,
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




S.render_cue = _render_cue

S.MUSIC = {"gold_statue": cue_gold_statue, "the_order": cue_the_order, "still_standing": cue_still_standing,
           "king_angry": cue_king_angry, "brave_answer": cue_brave_answer, "seven_times": cue_seven_times,
           "four_in_fire": cue_four_in_fire, "come_out": cue_come_out, "not_a_hair": cue_not_a_hair,
           "king_praises": cue_king_praises, "be_brave": cue_be_brave}
S.VAMP = {"gold_statue": ("Bb", "bed"), "the_order": ("Bb", "bed"), "still_standing": ("F", "hush"),
          "king_angry": ("Dm", "hush"), "brave_answer": ("F", "choir"), "seven_times": ("Dm", "hush"),
          "four_in_fire": ("F", "choir"), "come_out": ("F", "bed"), "not_a_hair": ("F", "bed"),
          "king_praises": ("F", "choir"), "be_brave": ("F", "choir")}
S.METER = {}
S.KEYS = {"gold_statue": "B flat major", "the_order": "B flat major", "still_standing": "F major",
          "king_angry": "D minor (ends on A)", "brave_answer": "F major", "seven_times": "D minor (ends on D)",
          "four_in_fire": "F major", "come_out": "F major", "not_a_hair": "F major", "king_praises": "F major",
          "be_brave": "F major"}
S.CUE_NOTES = {k: " ".join(l.strip() for l in (f.__doc__ or k).strip().split("\n")) for k, f in S.MUSIC.items()}
S.CUE_LUFS = {"still_standing": -20.8, "four_in_fire": -20.4, "seven_times": -19.8, "be_brave": -19.5}
S.HIT_SFX = set()
S.HIT_FX = set()
S.NO_SWELL = set()
S.AFTER_LINE = {}
S.END_SWELL = {"be_brave"}
# dips under the lines that measured worst in the first full zh preview (2026-12-02): fu_25 6.6 dB, fu_09 8.4, fu_02 9.0
S.DIPS = {"not_a_hair": [("fu_25", -3.5)], "king_angry": [("fu_09", -2.0)], "gold_statue": [("fu_02", -2.0)]}
S.HIT_ROWS_SFX = {"shine", "fanfare", "grumble", "fire_roar", "angel_chime", "sparkle_up"}
S.HIT_ROWS_FX = {"kiln_fire", "angel_light", "golden_rays", "sparkle"}


# =============================================================================================== sound effects
R = lambda: me.RNG
hz = S.note_hz
noise = lambda n: me.noise(n)


def drops(n, count, t0, t1, amp, lo, hi, tau):
    y = np.zeros(n)
    for _ in range(count):
        m = int(.03 * SR); at = R().uniform(t0, t1); f = R().uniform(lo, hi)
        d = me.bp(noise(m), f * .7, min(f * 1.4, 18000)) * me.env_exp(m, tau * R().uniform(.6, 1.4))
        me.place(y, d * amp * R().uniform(.3, 1.0), at)
    return y


def soft_voice(secs, f0, keys, scale, breath=.15, jitter=.012, vib=(5.5, .012), amp_env=None, tilt=1.8,
               gains=(0, -5, -14, -22)):
    """music_kit.voice with a softer source and quieter upper formants (music_nativity.py's)."""
    n = int(secs * SR); t = np.arange(n) / SR
    f = f0 * (1 + jitter * me.smooth_rand(n, 25)) * (1 + vib[1] * np.sin(2 * np.pi * vib[0] * t + R().uniform(0, 6)))
    src = me.glottal(f, tilt) * (1 + .06 * me.smooth_rand(n, 18))
    src = src / (np.std(src) + 1e-9) + breath * me.noise(n) * 2.2
    y = me.formant_filter(src, keys, scale, gains=gains)
    return y if amp_env is None else y * amp_env


def _syllable(secs, f0_pts, keys, scale, breath, jitter=.02, vib=(6.0, .012), am=None, tilt=1.8, gains=(0, -5, -14, -22)):
    """one short voiced sound for a creature: an f0 contour (Hz points spread over the length), moving formants."""
    n = int(secs * SR); t = np.arange(n) / SR
    f0 = np.interp(t, np.linspace(0, secs, len(f0_pts)), f0_pts)
    env = np.minimum(1, t / .03) * np.clip((secs - t) / .07, 0, 1)
    if am is not None: env = env * (1 + am[1] * np.sin(2 * np.pi * am[0] * t))
    y = soft_voice(secs, f0, keys, scale, breath=breath, jitter=jitter, vib=vib, amp_env=env, tilt=tilt, gains=gains)
    return y / (np.max(np.abs(y)) + 1e-9)


def chirp(f0, f1, secs, amp=1.0, curve=1.0):
    m = int(secs * SR); t = np.arange(m) / SR; u = t / secs
    f = f0 + (f1 - f0) * u ** curve
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 2




def knock(f, amp, tau=.05):
    m = int(.18 * SR); tt = np.arange(m) / SR
    ex = np.r_[1.0, np.zeros(m - 1)] + me.bp(noise(m), 300, 3000) * np.exp(-tt / .004) * .4
    y = me.resonator(ex, f, 60) + .5 * me.resonator(ex, f * 2.4, 120)
    return y / (np.max(np.abs(y)) + 1e-9) * amp * np.exp(-tt / tau)




def sfx_shine(ctx):
    """the gold statue shines: a soft B-flat glow (Bb5 D6 F6 sines) and five glassy glints Bb6 D7 F7 Bb7 D8 (70 ms
    apart) ringing out; bright, gentle; 1.8 s"""
    secs = 1.8; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for p, a in (("Bb5", .7), ("D6", .5), ("F6", .6)):
        y += a * np.sin(2 * np.pi * hz(p) * t + R().uniform(0, 6))
    y *= np.minimum(1, t / .25) ** 2 * np.exp(-np.maximum(0, t - .4) / .5) * .16
    for i, p in enumerate(("Bb6", "D7", "F7", "Bb7", "D8")):
        me.place(y, me.partials(1.2, hz(p), [1, 2.76, 5.4], [1, .3, .1], [.6, .2, .06], strike=.03) * (.5 - .05 * i), .03 + i * .07)
    return me.fit(me.room(y, "hall", .35), secs, fade_in=.005, fade_out=.5)


def brass_note(secs, f0, amp=1.0, bright=1.0):
    """a soft brass-like tone: harmonics 1..10 with a slow bright-up attack and a little vibrato"""
    n = int(secs * SR); t = np.arange(n) / SR
    att = np.minimum(1, t / .05)
    f = f0 * (1 + .004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for h in range(1, 11):
        y += (1 / h ** (1.3 / bright)) * np.sin(h * ph) * np.minimum(1, t / (.015 * h))
    env = att * np.clip((secs - t) / .08, 0, 1)
    return y * env * amp / 3.0


def sfx_fanfare(ctx):
    """the music of Babylon starts: a cheerful brass 'toot-toot-taaa' (Bb4 Bb4 F5, then a Bb major chord), a harp strum
    and a drum thump under it; comic, not military; 2.2 s"""
    secs = 2.2; n = int(secs * SR); y = np.zeros(n)
    me.place(y, brass_note(.16, hz("Bb4"), .8), .02); me.place(y, brass_note(.16, hz("Bb4"), .8), .24)
    me.place(y, brass_note(.5, hz("F5"), .9, 1.1), .46)
    for p in ("Bb4", "D5", "F5", "Bb5"):
        me.place(y, brass_note(1.1, hz(p), .45, 1.1), 1.0)
    for i, p in enumerate(("Bb3", "D4", "F4", "Bb4", "D5")):
        me.place(y, me.partials(1.0, hz(p), [1, 2, 3], [1, .4, .15], [.5, .2, .1], strike=.02) * .25, 1.0 + i * .025)
    m = int(.3 * SR); tk = np.arange(m) / SR
    me.place(y, np.sin(2 * np.pi * (80 + 40 * np.exp(-tk / .02)) * tk) * np.exp(-tk / .12) * .5, 1.0)
    return me.fit(me.room(me.lp(y, 7000), "hall", .25), secs, fade_in=.003, fade_out=.4)


def sfx_grumble(ctx):
    """the king grumbles: three low comic 'hmm-hrr-grr' syllables (f0 120 -> 95 Hz, 'u' -> 'o' -> 'a'), a little
    rumbling, never scary; 1.4 s"""
    secs = 1.4; n = int(secs * SR); y = np.zeros(n)
    a = _syllable(.32, [118, 112, 104], [(0, "u"), (1, "u")], .9, .2, .03, (7.0, .02), (14.0, .35), 2.0)
    b = _syllable(.30, [124, 108, 98], [(0, "o"), (1, "u")], .9, .25, .03, (7.0, .02), (16.0, .45), 2.0)
    d = _syllable(.42, [116, 100, 92], [(0, "eh"), (.5, "a"), (1, "o")], .9, .3, .035, (6.0, .02), (22.0, .5), 2.0)
    me.place(y, a * .7, .02); me.place(y, b * .8, .40); me.place(y, d * .9, .78)
    y = me.lp(me.hp(y, 70), 3000, order=4)
    return me.fit(me.room(y, "room", .15), secs, fade_in=.005, fade_out=.2)


def sfx_fire_roar(ctx):
    """the furnace roars up seven times hotter: a low whoosh of band noise (90-900 Hz) swelling in 0.7 s with a
    rumble under it and a spray of crackles (short bright clicks) on top; big but soft-edged, set back; 3.0 s"""
    secs = 3.0; n = int(secs * SR); t = np.arange(n) / SR
    env = np.clip(t / .7, 0, 1) ** 1.5 * np.clip((secs - t) / 1.8, 0, 1)
    w = me.bp(noise(n), 90, 900) * env * (1 + .4 * me.smooth_rand(n, 5))
    r = me.lp(noise(n), 120) * env * .8
    cr = drops(n, 60, .3, secs - .5, .5, 2500, 7000, .006)
    y = w + r + cr * np.clip(t / .5, 0, 1)
    return me.fit(me.room(y, "hall", .2), secs, fade_in=.02, fade_out=.8)


def sfx_angel_chime(ctx):
    """the angel appears / goes: a soft F-major glow (F5 A5 C6 sines, slow attack) and four glassy chimes F6 A6 C7 F7
    (90 ms apart) ringing out, in a hall; gentle; 2.4 s"""
    secs = 2.4; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for p, a in (("F5", .8), ("A5", .6), ("C6", .7), ("F6", .3)):
        y += a * np.sin(2 * np.pi * hz(p) * t + R().uniform(0, 6))
    y *= np.minimum(1, t / .45) ** 2 * np.exp(-np.maximum(0, t - .8) / .7) * .2
    for i, p in enumerate(("F6", "A6", "C7", "F7")):
        me.place(y, me.partials(1.8, hz(p), [1, 2.76, 5.4], [1, .3, .1], [.7, .25, .08], strike=.03) * (.55 - .05 * i), .05 + i * .09)
    return me.fit(me.room(y, "hall", .42), secs, fade_in=.01, fade_out=.7)


def sfx_crowd_cheer(ctx):
    """everyone cheers: the kit's crowd (22 formant voices 'yay' / 'wooo' / 'ah' and clapping hands); 4.0 s"""
    return me.sfx_cheer()


S.SFX = {"shine": sfx_shine, "fanfare": sfx_fanfare, "grumble": sfx_grumble, "fire_roar": sfx_fire_roar,
         "angel_chime": sfx_angel_chime, "crowd_cheer": sfx_crowd_cheer, "sparkle_up": S.sfx_sparkle_up}
S.SFX_SEED = {}
S.SFX_SHAPE = {}
S.SFX_GAIN = {"shine": -12, "fanfare": -11, "grumble": -10, "fire_roar": -12, "angel_chime": -11, "crowd_cheer": -9,
              "sparkle_up": -11}
S.SFX_NOTES = {k: " ".join(l.strip() for l in (f.__doc__ or k).strip().split("\n")) for k, f in S.SFX.items()}
S.LOOP_SECS = {}
S.LOOP_STOP_CUE = {}


# =============================================================================================== preview (partial voices)
def build_preview(tl):
    """Saul's preview, tolerant of missing voice clips while the voices are still being made (missing lines are silent
    and left out of the voice-over-bed table)."""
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
    p = f"{S.MUSIC_DIR}/cues.json"
    if not os.path.exists(p): return
    d = json.load(open(p)); d["rule"] = d["rule"].replace("music_saul.py", "music_furnace.py")
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--stems", action="store_true", help="print per-stem levels while rendering")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("FU_MUSIC_WORK", "/tmp/music_pj"), "furnace"))
    a = ap.parse_args(); me.STEM_REPORT = a.stems
    os.makedirs(a.tmp, exist_ok=True)
    tempfile.tempdir = tempfile.mkdtemp(prefix=S.TMP_PREFIX, dir=a.tmp)
    atexit.register(shutil.rmtree, tempfile.tempdir, True)
    os.makedirs(S.MUSIC_DIR, exist_ok=True); os.makedirs(S.SFX_DIR, exist_ok=True)
    tl = vm.lang_timeline(SID, "zh")
    spans = [tl, json.load(open(f"{S.LS}/timeline.json"))]
    try:
        spans.append(vm.lang_timeline(SID, "en"))
    except Exception:
        pass
    longest = S.max_spans(spans)
    only = set(x for x in a.only.split(",") if x)
    cues = None if a.skip_music else S.build_music(tl, longest, only or None)
    fix_rule()
    sfx = None if a.skip_sfx else S.build_sfx(tl)
    prev = None if a.skip_preview else S.build_preview(tl)
    S.update_doc(tl, cues, sfx, prev)
