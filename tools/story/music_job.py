#!/usr/bin/env python3
"""Original score and sound effects for "Job and the Whirlwind" (story pack `job`; docs/job/CONTRACT.md §7,
docs/job/DESIGN.md §4, docs/job/MUSIC.md).

Built like tools/story/music_nativity.py: this script runs tools/story/music_saul.py as a module and re-points it at
this pack (paths, cue table, effect table), so the shared engine (music_kit), the loop-section / loudness machinery and
the cues.json / mix.json formats are exactly Saul's; nativity's loop hand-over fix (render_cue) is carried over. All
twelve cues and all nineteen effects are new and written for this pack (2026-12-02); the sheep and donkey voices and the
star twinkle follow nativity's recipes (our own code).

Palette: pastoral and gentle. A flute (recorder-like) over plucked strings (pizzicato, harp) with oboe and bassoon
"animal answers"; a soft hymn of strings and wordless choir for God; one low held note for the accuser; the morning
tune slow in F minor for the losses (tender, never thunderous); a plain brave hymn for Job's praise; a comic trio for
the three friends (oboe = Eliphaz, tuba = Bildad, muted trumpet = Zophar); swirling strings, timpani and choir that
open into wonder for the whirlwind (big but warm); celesta stars, rolling harp waves and a little march of animal
motifs for the tour of creation; the morning tune doubled and full for the finale.

Four original themes (none quotes or paraphrases a hymn, pastoral classic or film tune; see MUSIC.md):
  * MEADOW (F major, 3/4, 8 bars): C-D | F-E-C | D-Bb | A ‖ C-D | F-A-G | F-D-E | F (5-6 · 1'-7-5 · 6-4 · 3 ‖ …).
    Job's morning in Uz (uz_morning), "Good morning, little lambs!" (heaven_talk), slow in F MINOR for the losses
    (bad_news: Ab, Db), doubled and full for the blessing (double_blessing).
  * PRAISE (F major, 4/4, 8 bars): A-Bb-C | D-C-A | Bb-A-G-C | A ‖ A-Bb-C-F' | E-D-C-A | Bb-G-A-G | F. A plain hymn:
    Job's "I will still praise the Lord!" (still_praise), "can't we trust Him?" (itchy_ash), "I'll shine like gold"
    (like_gold), Job's prayer for his friends (job_understands).
  * GOD (B flat major, 4/4, 8 bars): D-Bb-C | D-F-Eb | D-C-Bb-G | A ‖ D-Bb-C | D-G-F | Eb-D-C | Bb. Broad and warm:
    God's voice from the whirlwind (horns, strings, choir), the stars of creation (celesta), Job's "You are so great".
  * FRIENDS (F major, 4/4, 2 bars): F-A-C-A-Bb-G | A-G-F-E-F, a staccato walk the three friends share, each on his
    own instrument.

Every time comes from the timeline, read on every run (voice_margin.lang_timeline: the play as the phone runs it in
Chinese); sections inside a cue follow the line ids (jb_xx) and the effects (house_crash, scratch, lion_purr ...), so a
re-time moves them. Rerun after any re-time:
  python3 tools/story/music_job.py                          (all)
  python3 tools/story/music_job.py --skip-music --skip-sfx  (preview mix + doc only)
Usage: python3 tools/story/music_job.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--stems]
       [--tmp DIR]   (scratch default /tmp/music_pj/job, emptied per cue and removed at exit)
"""
import argparse, atexit, json, math, os, shutil, sys, tempfile
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_saul as S                                                     # noqa: E402  (engine glue, build, doc)
import voice_margin as vm                                                  # noqa: E402

SID = "job"
S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_job_"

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
# MEADOW: F major, 3/4 (quarter-note beats).
MEADOW = {0: [("C5", 2), ("D5", 1)], 1: [("F5", 1), ("E5", 1), ("C5", 1)], 2: [("D5", 2), ("Bb4", 1)], 3: [("A4", 3)],
          4: [("C5", 2), ("D5", 1)], 5: [("F5", 1), ("A5", 1), ("G5", 1)], 6: [("F5", 1), ("D5", 1), ("E5", 1)],
          7: [("F5", 3)]}
MEADOW_HARM = {0: [("F", 2), ("Dm", 1)], 1: [("Bb", 1), ("C", 2)], 2: [("Gm", 3)], 3: [("F", 3)],
               4: [("F", 2), ("Dm", 1)], 5: [("F", 2), ("C", 1)], 6: [("Bb", 1), ("Gm", 1), ("C", 1)], 7: [("F", 3)]}
MINOR = {"A": "Ab", "D": "Db"}                            # MEADOW in F minor: 3 -> b3, 6 -> b6 (E stays: leading note)
MEADOW_MIN_HARM = {0: [("Fm", 2), ("Db", 1)], 1: [("Bbm", 1), ("C", 2)], 2: [("Bbm", 3)], 3: [("Fm", 3)],
                   4: [("Fm", 2), ("Db", 1)], 5: [("Fm", 2), ("C", 1)], 6: [("Bbm", 1), ("Db", 1), ("C", 1)], 7: [("Fm", 3)]}


def minor(items):
    out = []
    for p, d in items:
        if p is None: out.append((p, d)); continue
        core = p.rstrip("."); suf = p[len(core):]
        out.append((MINOR.get(core[:-1], core[:-1]) + core[-1] + suf, d))
    return out


# PRAISE: F major, 4/4.
PRAISE = {0: [("A4", 1), ("Bb4", 1), ("C5", 2)], 1: [("D5", 1), ("C5", 1), ("A4", 2)],
          2: [("Bb4", 1), ("A4", 1), ("G4", 1), ("C5", 1)], 3: [("A4", 4)],
          4: [("A4", 1), ("Bb4", 1), ("C5", 1), ("F5", 1)], 5: [("E5", 1), ("D5", 1), ("C5", 1), ("A4", 1)],
          6: [("Bb4", 1), ("G4", 1), ("A4", 1), ("G4", 1)], 7: [("F4", 4)]}
PRAISE_HARM = {0: [("F", 1), ("Gm", 1), ("F", 2)], 1: [("Bb", 1), ("F", 1), ("Dm", 2)], 2: [("Gm", 1), ("F", 1), ("C", 2)],
               3: [("F", 4)], 4: [("F", 1), ("Gm", 1), ("F", 1), ("Dm", 1)], 5: [("C", 1), ("Bb", 1), ("F", 2)],
               6: [("Gm", 2), ("F", 1), ("C", 1)], 7: [("F", 4)]}


def praise_plan(n):
    """Bars of PRAISE that fit n bars and end on its last bar: the whole tune, or its opening two bars + the second
    phrase, or the second phrase only (None = accompaniment)."""
    if n >= 8: return [None] * (n - 8) + list(range(8))
    if n >= 6: return [None] * (n - 6) + [0, 1, 4, 5, 6, 7]
    if n >= 4: return [None] * (n - 4) + [4, 5, 6, 7]
    return [4, 5, 6, 7][-n:] if n > 0 else []


# GOD: B flat major, 4/4.
GOD = {0: [("D5", 2), ("Bb4", 1), ("C5", 1)], 1: [("D5", 1), ("F5", 1), ("Eb5", 2)],
       2: [("D5", 1), ("C5", 1), ("Bb4", 1), ("G4", 1)], 3: [("A4", 4)],
       4: [("D5", 2), ("Bb4", 1), ("C5", 1)], 5: [("D5", 1), ("G5", 1), ("F5", 2)],
       6: [("Eb5", 1), ("D5", 1), ("C5", 2)], 7: [("Bb4", 4)]}
GOD_HARM = {0: [("Bb", 4)], 1: [("Bb", 2), ("Eb", 2)], 2: [("Bb", 2), ("Gm", 2)], 3: [("F", 4)],
            4: [("Bb", 4)], 5: [("Bb", 1), ("Eb", 1), ("Bb", 2)], 6: [("Eb", 1), ("Bb", 1), ("F", 2)], 7: [("Bb", 4)]}
TO_F = {"Bb": "F", "Eb": "Bb", "Gm": "Dm", "F": "C", "Cm": "Gm"}            # GOD a fourth down / fifth up, in F

FRIENDS = [[("F4.", .5), ("A4.", .5), ("C5.", .5), ("A4.", .5), ("Bb4.", 1), ("G4.", 1)],
           [("A4.", .5), ("G4.", .5), ("F4.", .5), ("E4.", .5), ("F4.", 1), (None, 1)]]
FRIENDS_HARM = [[("F", 2), ("C", 2)], [("C", 2), ("F", 2)]]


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
def cue_uz_morning(c):
    """MEADOW (F major, 3/4): morning in Uz. Birdsong celesta in the intro bars, then the tune on flute over pizzicato,
    harp and soft strings, the oboe 'baa' and bassoon 'moo' answering in each phrase's held bar; the second time the
    violins join an octave down."""
    s = S.Score(c, 108, 3); n = s.bars
    fl = P(s, "flute (meadow)", FLUTE, -6, .4, human=.006)
    vln = P(s, "violins", STRINGS, -12, .5, lp=5000, human=.006)
    ob = P(s, "oboe (sheep)", OBOE, -2, .35, human=.004)
    bsn = P(s, "bassoon (ox)", BASSOON, -3, .3, human=.004)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    cel = P(s, "celesta (birds)", CELESTA, -11, .5)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 3
        segs(b, [("F", 3)] if k is None else MEADOW_HARM[k], pluck_bed(harp, pz, cb, padp))
        if k is None:
            glints(cel, b + .5, ["C7", "A6", "F7", "C7"], .5, 34, 1.5); continue
        mel(fl, b, MEADOW[k], 58, legato=.93, vib=True)
        if S_phrase(plan, bar) >= 1: mel(vln, b, MEADOW[k], 40, legato=.96, vib=True, shift=-12)
        if k in (3, 7): answer(ob, bsn, b, k // 4 + bar)
    return s


def S_phrase(plan, bar):
    ks = [k for k in plan if k is not None]
    if not ks: return 0
    return sum(1 for j in range(bar + 1) if plan[j] == 0) - (1 if ks[0] == 0 else 0)


def cue_heaven_talk(c):
    """A talk in heaven (F major, 3/4): Job greets his lambs: MEADOW's first phrase on flute over pizz and harp (jb_03);
    at `heaven_chime` a soft hymn of strings and wordless choir with celesta glints while God speaks (jb_04); for the
    accuser (jb_05) one low held note (D on cello and bass), nothing else; then the hymn returns, warm, as God keeps
    watching over Job (jb_06), ending on F."""
    s = S.Score(c, 96, 3); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .4, human=.006)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3200)
    oohs = P(s, "choir ooh", OOHS, -16, .65, lp=4500)
    cel = P(s, "celesta", CELESTA, -11, .6)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    low_ = P(s, "low note (accuser)", CELLO, -6, .35, lp=900)
    hn = P(s, "horn", HORN, -6, .45, lp=3200)
    hc = eb(s, c, "heaven_chime")
    q_h = bar_at(s, n, hc, max(1, n // 4), lo=1, hi=max(1, n - 4))
    q_s = bar_at(s, n, lb(s, c, "jb_05"), q_h + 2, lo=q_h + 1, hi=max(q_h + 1, n - 2))
    q_w = bar_at(s, n, lb(s, c, "jb_06"), n - 2, lo=q_s + 1, hi=max(q_s + 1, n - 1))
    for i, k in enumerate(last_bars(q_h, [0, 1, 2, 3])):
        b = i * 3
        segs(b, [("F", 3)] if k is None else MEADOW_HARM[k], pluck_bed(harp, pz, cb, padp, .9))
        if k is not None: mel(fl, b, MEADOW[k], 54, legato=.93, vib=True)
    HYMN = ["F", "Bb", "F", "C", "Dm", "Bb", "C", "F"]
    if hc is not None: glints(cel, hc + .3, ["F6", "A6", "C7", "F7"], .3, 40)
    for i, bar in enumerate(range(q_h, q_s)):
        b = bar * 3; nme = HYMN[i % 8]
        hymn_bed(padp, oohs, harp, cb)(b, nme, 3)
        if i % 2 == 1: glints(cel, b + 1, [chord(nme)[3] + 24, chord(nme)[2] + 24], .5, 30)
        if i >= 2: hn.add(b, chord(nme)[3] + 12, 2.8, 36)
    d_s = (q_w - q_s) * 3
    low_.add(q_s * 3, "D2", d_s - .2, 48); cb.add(q_s * 3, "D2", d_s - .2, 34)
    low_.ramp(q_s * 3, q_s * 3 + 1.5, 11, 40, 90); low_.ramp(q_w * 3 - 1.2, q_w * 3, 11, 90, 30)
    WARM = ["Bb", "F", "Gm", "C", "F", "Bb", "C", "F"]
    for i, k in enumerate(last_bars(n - q_w, WARM)):
        b = (q_w + i) * 3; nme = k or "F"
        hymn_bed(padp, oohs, harp, cb, 1.05)(b, nme, 3)
        if i == 0: glints(cel, b + .3, ["C6", "F6", "A6", "C7"], .35, 38)
        if i % 2 == 0: fl.add(b, chord(nme)[3] + 12, 2.8, 42)
    return s


def cue_bad_news(c):
    """Bad news (F minor, 3/4, slow): MEADOW in F minor (Ab, Db) on a clarinet over hushed strings and a slow harp, a
    soft falling harp sweep as each herd vanishes (`dust_road`); at `wind_gust` a tremolo swirl, at `house_crash` a soft
    timpani thud and low pizz; the oboe takes the tune for 'Job lost almost everything'. Tender, never thunderous."""
    s = S.Score(c, 80, 3); n = s.bars
    cl = P(s, "clarinet (loss)", CLARINET, -6, .45, lp=3000, human=.008)
    ob = P(s, "oboe", OBOE, -8, .45, human=.006)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=2600)
    harp = P(s, "harp", HARP, -7, .5)
    trem = P(s, "tremolo strings", TREM_STR, -6, .5, lp=3500)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    timp = P(s, "timpani", TIMPANI, -5, .35)
    q_wind = bar_of(s, n, eb(s, c, "wind_gust"), n // 2)
    hc = eb(s, c, "house_crash")
    plan = me.fill_phrase(n, 8, 4, min_intro=0)
    for bar, k in enumerate(plan):
        b = bar * 3
        hm = [("Fm", 3)] if k is None else MEADOW_MIN_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 30, (46, 62)), cb.add(bb, low(chord(nme)[0]), d, 28),
                                         arp(harp, bb, nme, d, 28, step=1, pat=(0, 1, 3))))
        if k is None: continue
        inst = ob if bar >= q_wind + 1 else cl
        mel(inst, b, minor(MEADOW[k]), 50, legato=.97, vib=True)
    for t in c.all("fx", id="dust_road"):
        bt = s.at(t)
        if bt is not None: gliss(harp, bt + .2, [note(p) for p in ("C6", "Ab5", "F5", "Db5", "C5")], .12, 34, 1.2)
    wg = eb(s, c, "wind_gust")
    if wg is not None:
        trem.chord(wg - .5, ["C4", "F4", "Ab4"], 3.0, 34); trem.ramp(wg - .5, wg + .8, 11, 30, 95); trem.ramp(wg + .8, wg + 2.5, 11, 95, 20)
    if hc is not None:
        timp.add(hc, "F2", 1.5, 52); pz.chord(hc, ["F2", "C3"], .4, 50)
    return s


def cue_still_praise(c):
    """Job still praises God (F major, 4/4): PRAISE, a plain brave hymn: its opening on a warm cello over strings and
    harp (jb_09), the second phrase on the horn with violins and the wordless choir when Job says 'I will still praise
    the Lord!' (from `prayer_glow`), softer for the narrator's 'very, very sad, but he did not blame God'; ends on F."""
    s = S.Score(c, 72, 4); n = s.bars
    vc = P(s, "cello", CELLO, -5, .45, lp=2600, human=.007)
    hn = P(s, "horn", HORN, -6, .45, lp=3500, human=.006)
    vln = P(s, "violins", STRINGS, -11, .5, lp=5500, human=.006)
    oohs = P(s, "choir ooh", OOHS, -15, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3000)
    harp = P(s, "harp", HARP, -7, .5)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    for bar, k in enumerate(praise_plan(n)):
        b = bar * 4
        hm = [("F", 4)] if k is None else PRAISE_HARM[k]
        segs(b, hm, lambda bb, nme, d, k=k: (pad(padp, bb, nme, d, 32, (52, 72)), cb.add(bb, low(chord(nme)[0]), d, 30),
                                              arp(harp, bb, nme, d, 32, step=1, pat=(0, 1, 2, 3)),
                                              oohs.chord(bb, [chord(nme)[1] + 12, chord(nme)[3]], d + .2, 30) if k is not None and k >= 4 else None))
        if k is None: continue
        if k < 4: mel(vc, b, PRAISE[k], 54, legato=.97, vib=True, shift=-12)
        else:
            mel(hn, b, PRAISE[k], 56 if k < 6 else 48, legato=.95, vib=True)
            mel(vln, b, PRAISE[k], 42, legato=.97, vib=True, shift=12)
    return s


def cue_itchy_ash(c):
    """Itchy and sore (D minor -> F major, 4/4): a soft sad bed (Dm Bb Gm A) with a cello sigh while Job sits in the ashes
    (jb_12); at `scratch` a comic itchy figure (wriggling staccato pizz and a xylophone tickle) for 'Ow, so itchy!';
    then the end of PRAISE, gently, on flute over harp for 'can't we trust Him in hard times too?'."""
    s = S.Score(c, 76, 4); n = s.bars
    vc = P(s, "cello (sigh)", CELLO, -6, .45, lp=2400, human=.008)
    fl = P(s, "flute", FLUTE, -7, .45, human=.006)
    xy = P(s, "xylophone", XYLO, -6, .35)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=2800)
    harp = P(s, "harp", HARP, -7, .5)
    pz = P(s, "pizz", PIZZ, -7, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=800)
    sc = eb(s, c, "scratch")
    q_i = bar_of(s, n, sc, n // 2, lo=1, hi=max(1, n - 2))
    SIGH = [[("A3", 1.5), ("G3", .5), ("F3", 2)], [("F3", 1), ("E3", 1), ("D3", 2)], [("D3", 1), ("E3", 1), ("F3", 1), ("G3", 1)],
            [("E3", 4)]]
    for bar in range(q_i):
        b = bar * 4; nme = ("Dm", "Bb", "Gm", "A")[bar % 4]
        mel(vc, b, SIGH[bar % 4], 48, legato=.97, vib=True)
        pad(padp, b, nme, 4, 28, (42, 58)); cb.add(b, low(chord(nme)[0]), 4, 26)
        harp.add(b, chord(nme)[2] + 12, 3, 28)
    b = q_i * 4; st = sc if sc is not None else b + 1
    WRIG = ["D4", "C#4", "D4", "E4", "D4", "C#4", "D4", "F4"]
    for j, p_ in enumerate(WRIG): pz.add(st + j * .25, p_, .15, 50)
    for j in range(6): xy.add(st + 2.1 + j * .1, ("A5", "Bb5")[j % 2], .1, 40)
    pad(padp, b, "Dm", 4, 24, (40, 52)); cb.add(b, "D2", 4, 24)
    for i, k in enumerate(last_bars(n - q_i - 1, [4, 5, 6, 7])):
        b = (q_i + 1 + i) * 4
        hm = [("F", 4)] if k is None else PRAISE_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 32, (52, 72)), cb.add(bb, low(chord(nme)[0]), d, 28),
                                         arp(harp, bb, nme, d, 32, step=.5, pat=(0, 1, 2, 3))))
        if k is not None: mel(fl, b, PRAISE[k], 52, legato=.95, vib=True, shift=12)
    return s


def cue_three_friends(c):
    """Three friends (F major, 4/4): a little staccato walk (FRIENDS) over pizz and wood-block steps, each friend on his
    own instrument: oboe (Eliphaz), tuba (Bildad), muted trumpet (Zophar), then all three; Eliphaz's 'Oh my!' (jb_15): an
    oboe sliding up; seven days and nights of kind silence (jb_16): a held F pad and seven soft celesta notes, one a day."""
    s = S.Score(c, 100, 4); n = s.bars
    ob = P(s, "oboe (Eliphaz)", OBOE, -6, .35, human=.004)
    tu = P(s, "tuba (Bildad)", TUBA, -6, .3, lp=1800, human=.004)
    mt = P(s, "muted trumpet (Zophar)", MUTED_TPT, -1, .35, human=.004)
    pz = P(s, "pizz", PIZZ, -8, .25)
    wb = P(s, "steps", DRUMS, 2, .15, human=.004)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=2800)
    harp = P(s, "harp", HARP, -8, .5)
    cel = P(s, "celesta (days)", CELESTA, -9, .6)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    q_e = bar_at(s, n, lb(s, c, "jb_15"), max(2, n // 3), lo=2, hi=max(2, n - 3))
    q_s = bar_at(s, n, lb(s, c, "jb_16"), q_e + 1, lo=q_e + 1, hi=max(q_e + 1, n - 2))
    who = [(None, 0), (ob, 0), (tu, -24), (mt, 0)]
    for bar in range(q_e):
        b = bar * 4; k = bar % 2
        segs(b, FRIENDS_HARM[k], lambda bb, nme, d: [pz.add(bb + q, low(chord(nme)[0]) + (0 if q % 2 == 0 else 7), .3, 46)
                                                     for q in range(int(d))])
        for q in range(4): wb.add(b + q, LO_WOOD if q % 2 == 0 else HI_WOOD, .2, 34 if q % 2 == 0 else 26)
        idx = bar if bar < 4 else 0
        if idx == 0 and bar >= 4:
            mel(ob, b, FRIENDS[k], 50, legato=.8); mel(tu, b, FRIENDS[k], 50, legato=.8, shift=-24)
            mel(mt, b, FRIENDS[k], 44, legato=.8, shift=12)
        elif who[idx][0] is not None:
            p_, sh = who[idx]; mel(p_, b, FRIENDS[k], 54, legato=.8, shift=sh)
    for i, bar in enumerate(range(q_e, q_s)):
        b = bar * 4
        if i == 0:
            ob.add(b + .1, "E5", .4, 52); ob.add(b + .55, "A5", 1.2, 56)
            pz.add(b, "F3", .3, 50); pz.add(b + 2, "C3", .3, 40)
        pad(padp, b, "Dm" if i == 0 else "Bb", 4, 28, (44, 58)); cb.add(b, "D2" if i == 0 else "Bb1", 4, 26)
    d0, d1 = q_s * 4, n * 4
    pad(padp, d0, "F", d1 - d0, 26, (40, 56)); cb.add(d0, "F2", d1 - d0, 24)
    harp.add(d0, "F3", 4, 30)
    days = ["C6", "A5", "F5", "C6", "D6", "A5", "F6"]
    for j, p_ in enumerate(days): cel.add(d0 + .5 + j * (d1 - d0 - 1.5) / 7, p_, 2.2, 34 if j < 6 else 40)
    return s


def cue_wrong_words(c):
    """The friends get it wrong (F major / D minor, 4/4): each friend's line has his instrument: Eliphaz (jb_17) a pompous
    dotted oboe figure going up its nose; Bildad's 'Hmph!' (jb_18) a grumpy staccato tuba; Zophar (jb_19) quick impatient
    muted-trumpet triplets; Job answers (jb_20): an earnest cello in D minor rising to an open C chord ('I just want to
    ask God why!'), unresolved."""
    s = S.Score(c, 96, 4); n = s.bars
    ob = P(s, "oboe (Eliphaz)", OBOE, -7, .35, human=.004)
    tu = P(s, "tuba (Bildad)", TUBA, -6, .3, lp=1800, human=.004)
    mt = P(s, "muted trumpet (Zophar)", MUTED_TPT, -1, .35, human=.004)
    vc = P(s, "cello (Job)", CELLO, -5, .45, lp=2600, human=.007)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=2800)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=800)
    harp = P(s, "harp", HARP, -8, .45)
    q1 = bar_at(s, n, lb(s, c, "jb_17"), 0, lo=0, hi=max(0, n - 6))
    q2 = bar_at(s, n, lb(s, c, "jb_18"), q1 + 2, lo=q1 + 1, hi=max(q1 + 1, n - 5))
    q3 = bar_at(s, n, lb(s, c, "jb_19"), q2 + 2, lo=q2 + 1, hi=max(q2 + 1, n - 4))
    q4 = bar_at(s, n, lb(s, c, "jb_20"), q3 + 2, lo=q3 + 1, hi=max(q3 + 1, n - 2))
    for bar in range(q1):
        b = bar * 4; pad(padp, b, "F", 4, 26, (40, 54)); cb.add(b, "F2", 4, 24)
    POMP = [[("C5", .75), ("D5", .25), ("F5", 1), (None, 1), ("E5", .5), ("F5", .5)], [("G5", 1.5), ("F5", .5), ("C5", 1), (None, 1)]]
    for i, bar in enumerate(range(q1, q2)):
        b = bar * 4; nme = ("F", "C")[i % 2]
        pad(padp, b, nme, 4, 26, (42, 56)); cb.add(b, low(chord(nme)[0]), 4, 26)
        for q in (0, 2): pz.add(b + q, low(chord(nme)[0]), .3, 44)
        if i < 2: mel(ob, b, POMP[i], 50, legato=.85)
    GRUMP = [[("F2.", .5), (None, .5), ("C2.", .5), (None, .5), ("F2.", .5), ("E2.", .5), ("F2", 1)],
             [("Bb1.", .5), (None, .5), ("C2.", .5), (None, .5), ("F1", 2)]]
    for i, bar in enumerate(range(q2, q3)):
        b = bar * 4; nme = ("F", "Bb")[i % 2]
        pad(padp, b, nme, 4, 24, (40, 54))
        if i < 2: mel(tu, b, GRUMP[i], 58, legato=.85)
    for i, bar in enumerate(range(q3, q4)):
        b = bar * 4; nme = ("Dm", "A")[i % 2]
        pad(padp, b, nme, 4, 26, (42, 56)); cb.add(b, low(chord(nme)[0]), 4, 26)
        if i < 2:
            trip = 1 / 3
            mel(mt, b, [("A4.", trip), ("A4.", trip), ("A4.", trip), ("D5.", trip), ("D5.", trip), ("D5.", trip),
                        ("F5.", .5), ("E5.", .5), ("D5", 1)] if i == 0 else
                [("C#5.", trip), ("D5.", trip), ("E5.", trip), ("F5.", trip), ("E5.", trip), ("D5.", trip), ("C#5", 1), (None, 1)], 48, legato=.8)
    JOB = [[("D3", 1.5), ("E3", .5), ("F3", 2)], [("G3", 1), ("A3", 1), ("Bb3", 2)], [("A3", 1), ("C4", 1), ("D4", 2)],
           [("C4", 4)]]
    JOB_H = ["Dm", "Gm", "F", "C"]
    for i, j in enumerate(last_bars(n - q4, [0, 1, 2, 3])):
        b = (q4 + i) * 4
        nme = "Dm" if j is None else JOB_H[j]
        pad(padp, b, nme, 4, 32, (50, 70)); cb.add(b, low(chord(nme)[0]), 4, 30)
        arp(harp, b, nme, 4, 30, step=1, pat=(0, 1, 2, 3))
        if j is not None: mel(vc, b, JOB[j], 54, legato=.97, vib=True)
    return s


def cue_like_gold(c):
    """Like gold (F major, 4/4): PRAISE's rising second phrase (3-4-5-1') on flute and violins over a bright harp, with
    glockenspiel and celesta glitter on `golden_rays` / `sparkle`; ends on a high, held F."""
    s = S.Score(c, 72, 4); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .45, human=.006)
    vln = P(s, "violins", STRINGS, -10, .5, lp=5500, human=.006)
    harp = P(s, "harp", HARP, -6, .5)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3200)
    cel = P(s, "celesta", CELESTA, -11, .6)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    seq = {1: [7], 2: [4, 7], 3: [4, 5, 7]}.get(n, [None] * max(0, n - 4) + [4, 5, 6, 7])
    for bar, k in enumerate(seq):
        b = bar * 4
        hm = [("F", 4)] if k is None else PRAISE_HARM[k]
        segs(b, hm, lambda bb, nme, d: (pad(padp, bb, nme, d, 34, (56, 80)), cb.add(bb, low(chord(nme)[0]), d, 30),
                                         arp(harp, bb, nme, d, 38, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))))
        if k is None: continue
        items = PRAISE[k] if k != 7 else [("F5", 4)]
        mel(fl, b, items, 58, legato=.95, vib=True); mel(vln, b, items, 46, legato=.97, vib=True, shift=-12)
    for sid in ("golden_rays", "sparkle"):
        t = eb(s, c, sid, kind="fx")
        if t is not None:
            glints(gl if sid == "sparkle" else cel, t + .2, ["F6", "A6", "C7", "F7"], .25, 38)
    fe = (n - 1) * 4; gliss(harp, fe, [note(p) for p in F_UP[5:]], .08, 40, 2.5)
    return s


def cue_whirlwind(c):
    """The voice from the whirlwind (B flat major, 4/4): `whirl_roar` opens a swirl: tremolo strings swelling, violin runs
    up and down, a timpani roll, the wordless choir rising on Bb / Gm; then the GOD theme's first phrase broad on horns
    and strings with the choir (big but warm) as God speaks, celesta 'morning stars' at its end, landing on F."""
    s = S.Score(c, 84, 4); n = s.bars
    hn = P(s, "horns (God)", HORN, -4, .5, lp=3800, human=.006)
    vln = P(s, "violins", STRINGS, -9, .5, lp=6000, human=.006)
    run_ = P(s, "violin runs", STRINGS, -13, .45, lp=6000, human=.003)
    trem = P(s, "swirl strings", TREM_STR, -11, .55, lp=5000)
    choir = P(s, "choir ah", CHOIR, -12, .7, lp=5000)
    padp = P(s, "strings", SLOW_STR, -9, .55, lp=3200)
    timp = P(s, "timpani", TIMPANI, -10, .4)
    cb = P(s, "contrabass", CBASS, -13, .3, lp=900)
    harp = P(s, "harp", HARP, -7, .5)
    cel = P(s, "celesta (stars)", CELESTA, -9, .6)
    m = min(4, n - 1); q_g = n - m
    for bar in range(q_g):
        b = bar * 4; nme = ("Gm", "Eb", "Bb", "F")[bar % 4]; ps = chord(nme)
        trem.chord(b, [ps[1] + 12, ps[2] + 12, ps[3] + 12], 4.2, 40); trem.ramp(b, b + 2, 11, 50 if bar else 30, 100)
        trem.ramp(b + 2, b + 4, 11, 100, 70)
        S.run(run_, b + (0 if bar % 2 == 0 else 2), [ps[i % 4] + 12 * (1 + i // 4) for i in range(8)], .25, 34, .5)
        S.run(run_, b + (2 if bar % 2 == 0 else 0), [ps[3 - i % 4] + 12 * (2 - i // 4) for i in range(8)], .25, 34, .5)
        choir.chord(b, [ps[1] + 12, ps[3] + 12], 4.2, 40); choir.ramp(b, b + 4, 11, 50, 100)
        cb.add(b, low(ps[0]), 4, 34); pad(padp, b, nme, 4, 34, (50, 80))
        S.roll(timp, b, b + 4, "F2" if nme in ("Bb", "F") else "G2", 26, 54, step=.17)
    for i, k in enumerate(range(4 - m, 4)):
        b = (q_g + i) * 4
        def acc(bb, nme, d):
            ps = chord(nme)
            pad(padp, bb, nme, d, 40, (70, 100)); cb.add(bb, low(ps[0]), d, 38)
            choir.chord(bb, [ps[1] + 12, ps[2] + 12, ps[3] + 12], d + .2, 44); choir.cc(bb, 11, 96)
            arp(harp, bb, nme, d, 38, step=.5, pat=(0, 1, 2, 3, 2, 3, 2, 1))
        segs(b, GOD_HARM[k], acc)
        mel(hn, b, GOD[k], 62, legato=.96, vib=True, shift=-12); mel(vln, b, GOD[k], 54, legato=.97, vib=True)
        timp.add(b, "Bb1" if k < 3 else "F2", 1.5, 44)
    fe = (n - 1) * 4
    glints(cel, fe + 1, ["F6", "A6", "C7", "F7", "A7"], .35, 42, 2.5)
    return s


def cue_creation_tour(c):
    """Stars, sea and animals (F major, 4/4): the stars (`star_twinkle`): the GOD theme's opening on celesta, twinkling,
    over a hushed pad; the sea (`waves_wash`): rolling harp arpeggios up and down and the flute continuing the theme;
    then a little march of the animals (pizz, wood-block trot, tambourine) with a motif at each one: lion = a bassoon and
    tuba 'grr' (`lion_purr`), horse = a muted-trumpet gallop (`horse_neigh`), eagle = a flute run soaring up
    (`eagle_cry`), ostrich = a scurrying staccato oboe (`ostrich_honk`), hippo = a big slow tuba yawn (`hippo_yawn`)."""
    s = S.Score(c, 100, 4); n = s.bars
    cel = P(s, "celesta (stars)", CELESTA, -6, .6)
    fl = P(s, "flute", FLUTE, -6, .45, human=.006)
    ob = P(s, "oboe (ostrich)", OBOE, -2, .35, human=.004)
    bsn = P(s, "bassoon (lion)", BASSOON, -5, .3, human=.004)
    tu = P(s, "tuba (hippo)", TUBA, -5, .3, lp=1800, bend=True)
    mt = P(s, "muted trumpet (horse)", MUTED_TPT, 0, .35, human=.004)
    harp = P(s, "harp (waves)", HARP, -6, .5)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=3000)
    pz = P(s, "pizz", PIZZ, -8, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    wb = P(s, "trot", DRUMS, 2, .15, human=.004)
    tb = P(s, "tambourine", DRUMS, 2, .2, human=.003)
    wv = eb(s, c, "waves_wash"); li = eb(s, c, "lion_purr")
    q_w = bar_of(s, n, wv, max(1, n // 4), lo=1, hi=max(1, n - 3))
    q_m = bar_of(s, n, li, q_w + 1, lo=q_w + 1, hi=max(q_w + 1, n - 1))
    GODF = {k: shift_items(v, -5) for k, v in GOD.items()}
    GODF_H = {k: [(TO_F[h], d) for h, d in v] for k, v in GOD_HARM.items()}
    for bar in range(q_w):
        b = bar * 4; k = bar % 4
        segs(b, GODF_H[k], lambda bb, nme, d: (pad(padp, bb, nme, d, 26, (40, 56)), cb.add(bb, low(chord(nme)[0]), d, 24)))
        mel(cel, b, GODF[k], 50, legato=.9, shift=12)
        glints(cel, b + 1.5, ["C7", "F7"], .5, 28, 1.5)
    for i, bar in enumerate(range(q_w, q_m)):
        b = bar * 4; k = (q_w + i) % 4
        def acc(bb, nme, d):
            ps = chord(nme)
            for j in range(int(d * 4)):
                harp.add(bb + j * .25, ps[(0, 1, 2, 3, 2, 1)[j % 6]] + (12 if (j // 6) % 2 == 0 else 24), .8, 36 if j % 6 == 0 else 28)
            pad(padp, bb, nme, d, 32, (54, 76)); cb.add(bb, low(ps[0]), d, 28)
        segs(b, GODF_H[k], acc)
        mel(fl, b, GODF[k], 56, legato=.95, vib=True, shift=12)
    MARCH = ["F", "Bb", "C", "F"]
    for i, bar in enumerate(range(q_m, n)):
        b = bar * 4; nme = MARCH[i % 4] if bar < n - 1 else "F"; ps = chord(nme)
        for q in range(4): pz.add(b + q, low(ps[0]) + (0 if q % 2 == 0 else 7), .3, 50 if q % 2 == 0 else 40)
        pad(padp, b, nme, 4, 26, (42, 56))
        for q in range(8): wb.add(b + q * .5, HI_WOOD if q % 2 == 0 else LO_WOOD, .15, 30 if q % 2 == 0 else 22)
        tb.add(b + 1, TAMB, .2, 30); tb.add(b + 3, TAMB, .2, 30)
    if li is not None: mel(bsn, li + .1, [("C3", .5), ("F2", 1.2)], 60, legato=.9); tu.add(li + .1, "C2", 1.6, 50)
    hn_ = eb(s, c, "horse_neigh")
    if hn_ is not None: mel(mt, hn_ + .1, [("C5.", .25), ("C5.", .25), ("F5.", .25), ("A5", .75)], 50, legato=.8)
    ea = eb(s, c, "eagle_cry")
    if ea is not None: S.run(fl, ea + .1, [note(p) for p in ("F5", "G5", "A5", "C6", "D6", "F6")], .12, 46, .6)
    os_ = eb(s, c, "ostrich_honk")
    if os_ is not None:
        for j, p_ in enumerate(("C5", "D5", "E5", "F5", "G5", "A5", "G5", "F5")): ob.add(os_ + .2 + j * .18, p_, .12, 48)
    hp_ = eb(s, c, "hippo_yawn")
    if hp_ is not None: tu.add(hp_ + .1, "C2", 2.4, 56); tu.glide(hp_ + .4, hp_ + 2.3, 0, -5, 1.2); tu.bend(hp_ + 2.6, 0)
    return s


def cue_job_understands(c):
    """Job understands (B flat -> F major, 4/4, slow): the GOD theme humbly on strings and flute while Job says 'You are
    so great ... now I have seen You' (jb_27-28); God speaks to the friends (jb_29): firm low strings (Gm Eb F Bb) and the
    theme's opening on a soft horn; the friends' sheepish 'Um ...' (jb_30): one small note each on oboe, tuba and muted
    trumpet; Job prays for them (jb_31): PRAISE's last bars bloom on strings, harp and choir, ending on F."""
    s = S.Score(c, 72, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -10, .55, lp=5500, human=.006)
    fl = P(s, "flute", FLUTE, -8, .5, human=.006)
    hn = P(s, "horn", HORN, -8, .45, lp=3500, human=.006)
    ob = P(s, "oboe (Eliphaz)", OBOE, -3, .35, human=.004)
    tu = P(s, "tuba (Bildad)", TUBA, -3, .3, lp=1800, human=.004)
    mt = P(s, "muted trumpet (Zophar)", MUTED_TPT, -1, .35, human=.004)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -9, .55, lp=3000)
    harp = P(s, "harp", HARP, -7, .5)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    q_g = bar_at(s, n, lb(s, c, "jb_29"), n // 2, lo=1, hi=max(1, n - 4))
    q_u = bar_at(s, n, lb(s, c, "jb_30"), q_g + 2, lo=q_g + 1, hi=max(q_g + 1, n - 3))
    q_p = bar_at(s, n, lb(s, c, "jb_31"), q_u + 1, lo=q_u + 1, hi=max(q_u + 1, n - 2))
    for i, k in enumerate(last_bars(q_g, list(range(8))) if q_g <= 8 else list(range(8)) + [None] * (q_g - 8)):
        b = i * 4
        hm = [("Bb", 4)] if k is None else GOD_HARM[k]
        segs(b, hm, hymn_bed(padp, None, harp, cb, .9))
        if k is None: continue
        mel(vln, b, GOD[k], 48, legato=.98, vib=True)
        if k >= 4: mel(fl, b, GOD[k], 40, legato=.96, vib=True, shift=12)
    FIRM = ["Gm", "Eb", "F", "Bb"]
    for i, bar in enumerate(range(q_g, q_u)):
        b = bar * 4; nme = FIRM[i % 4]
        pad(padp, b, nme, 4, 36, (56, 76)); cb.add(b, low(chord(nme)[0]), 4, 36)
        if i < 2: mel(hn, b, GOD[i], 46, legato=.95, vib=True, shift=-12)
    for i, bar in enumerate(range(q_u, q_p)):
        b = bar * 4
        pad(padp, b, "F", 4, 26, (40, 54)); cb.add(b, "F2", 4, 24)
        if i == 0:
            ob.add(b + .3, "C5", .7, 44); ob.add(b + 1.1, "A4", 1.2, 40)
            tu.add(b + 2.2, "F2", .6, 46); mt.add(b + 3.0, "C5", .6, 40)
    for i, k in enumerate(last_bars(n - q_p, [4, 5, 6, 7])):
        b = (q_p + i) * 4
        hm = [("F", 4)] if k is None else PRAISE_HARM[k]
        segs(b, hm, hymn_bed(padp, oohs, harp, cb, 1.05))
        if k is None: continue
        mel(vln, b, PRAISE[k], 54, legato=.97, vib=True); mel(fl, b, PRAISE[k], 46, legato=.95, vib=True, shift=12)
    return s


def cue_double_blessing(c):
    """Twice the blessing (F major, 3/4): MEADOW doubled and full: flute and glockenspiel over pizz, harp and tambourine;
    the second time (the animals come back) the oboe has the tune and the oboe / bassoon answer each animal; Bildad's
    'Hmph ... I mean, hooray!' (jb_34): a grumpy tuba note, then a bright horn-and-trumpet 'hooray' chord; for Job's last
    words the tune on violins, flute an octave up and the choir; a held F with harp roll, glockenspiel and triangle under
    the cheer."""
    s = S.Score(c, 112, 3); n = s.bars
    fl = P(s, "flute", FLUTE, -6, .4, human=.005)
    vln = P(s, "violins", STRINGS, -9, .5, lp=6000, human=.006)
    ob = P(s, "oboe", OBOE, -7, .35, human=.004)
    bsn = P(s, "bassoon", BASSOON, -7, .3, human=.004)
    tu = P(s, "tuba (Bildad)", TUBA, -5, .3, lp=1800)
    br = P(s, "horns (hooray)", HORN, -6, .45, lp=4000)
    tp = P(s, "trumpet (hooray)", TRUMPET, -4, .45, lp=5000)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -11, .5, lp=3400)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    tb = P(s, "tambourine", DRUMS, 2, .2, human=.003)
    tri = P(s, "triangle", DRUMS, 4, .4, human=.003)
    q_a = bar_at(s, n, lb(s, c, "jb_33"), n // 3, lo=1, hi=max(1, n - 6))
    q_b = bar_at(s, n, lb(s, c, "jb_34"), n - 6, lo=q_a + 1, hi=max(q_a + 1, n - 3))
    q_j = bar_at(s, n, lb(s, c, "jb_35"), n - 4, lo=q_b + 1, hi=max(q_b + 1, n - 2))
    plan = me.fill_phrase(n - 1, 8, 4, min_intro=0) + [None]
    for bar, k in enumerate(plan):
        b = bar * 3; last = bar == n - 1
        hm = [("F", 3)] if k is None else MEADOW_HARM[k]
        segs(b, hm, pluck_bed(harp, pz, cb, padp, 1.0))
        if not last: tb.add(b, TAMB, .2, 36); tb.add(b + 1.5, TAMB, .2, 26)
        if bar >= q_j and k is not None: oohs.chord(b, [chord(hm[0][0])[1] + 12, chord(hm[0][0])[3] + 12], 3.2, 36)
        if k is None: continue
        if bar >= q_j:
            mel(vln, b, MEADOW[k], 58, legato=.97, vib=True); mel(fl, b, MEADOW[k], 52, legato=.95, vib=True, shift=12)
        elif bar >= q_a:
            mel(ob, b, MEADOW[k], 56, legato=.9)
            if k in (3, 7): answer(ob, bsn, b, bar)
        else:
            mel(fl, b, MEADOW[k], 60, legato=.93, vib=True); gl.add(b, note(MEADOW[k][0][0]) + 12, 1.5, 32)
    hb = lb(s, c, "jb_34")
    if hb is not None:
        tu.add(hb + .1, "F2", .5, 60)
        hb2 = hb + s.beat(1.2)
        br.chord(hb2, ["F4", "A4", "C5"], 1.4, 56); tp.add(hb2, "F5", 1.2, 50)
    fe = (n - 1) * 3; ps = chord("F")
    vln.chord(fe, [note("A5"), note("C6"), note("F6")], 3, 52, strum=.04); fl.add(fe, "F6", 3, 54)
    oohs.chord(fe, [ps[1] + 12, ps[2] + 12, ps[3] + 12], 3, 44)
    gliss(harp, fe, [note(p) for p in ("F2", "C3", "F3", "A3", "C4", "F4", "A4", "C5", "F5")], .07, 48, 3)
    glints(gl, fe + .3, ["F6", "A6", "C7", "F7"], .28, 42, 3); tri.add(fe, TRIANGLE, 3, 44)
    cb.add(fe, "F2", 3, 44)
    return s


# =============================================================================================== loop sections
def _render_cue(tl, name, c, need):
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


S.render_cue = _render_cue

S.MUSIC = {"uz_morning": cue_uz_morning, "heaven_talk": cue_heaven_talk, "bad_news": cue_bad_news,
           "still_praise": cue_still_praise, "itchy_ash": cue_itchy_ash, "three_friends": cue_three_friends,
           "wrong_words": cue_wrong_words, "like_gold": cue_like_gold, "whirlwind": cue_whirlwind,
           "creation_tour": cue_creation_tour, "job_understands": cue_job_understands,
           "double_blessing": cue_double_blessing}
S.VAMP = {"uz_morning": ("F", "bed"), "heaven_talk": ("F", "choir"), "bad_news": ("Fm", "hush"),
          "still_praise": ("F", "choir"), "itchy_ash": ("F", "hush"), "three_friends": ("F", "hush"),
          "wrong_words": ("C", "hush"), "like_gold": ("F", "bed"), "whirlwind": ("F", "choir"),
          "creation_tour": ("F", "bed"), "job_understands": ("F", "choir"), "double_blessing": ("F", "choir")}
S.METER = {"uz_morning": "3/4", "heaven_talk": "3/4", "bad_news": "3/4", "double_blessing": "3/4"}
S.KEYS = {"uz_morning": "F major", "heaven_talk": "F major", "bad_news": "F minor", "still_praise": "F major",
          "itchy_ash": "D minor -> F major", "three_friends": "F major", "wrong_words": "F major / D minor (ends on C)",
          "like_gold": "F major", "whirlwind": "B flat major (ends on F)", "creation_tour": "F major",
          "job_understands": "B flat major -> F major", "double_blessing": "F major"}
S.CUE_NOTES = {
    "uz_morning": "MEADOW (3/4) on flute over pizz, harp and strings; celesta birds in the intro; oboe 'baa' / bassoon 'moo' answers; violins join the second time.",
    "heaven_talk": "MEADOW's first phrase for Job's lambs; at `heaven_chime` a hymn of strings + choir with celesta for God; one low held D for the accuser; the hymn returns, warm.",
    "bad_news": "MEADOW slow in F minor on clarinet, then oboe; soft falling harp at each `dust_road`; tremolo swirl on `wind_gust`; soft timpani + low pizz on `house_crash`.",
    "still_praise": "PRAISE, a plain hymn: cello first, then horn + violins + choir for 'I will still praise the Lord!'.",
    "itchy_ash": "Soft Dm bed with a cello sigh; wriggling pizz + xylophone tickle on `scratch`; PRAISE's end gently on flute for 'can't we trust Him?'.",
    "three_friends": "FRIENDS staccato walk: oboe (Eliphaz), tuba (Bildad), muted trumpet (Zophar), wood-block steps; oboe 'oh my!'; seven quiet celesta notes for seven days.",
    "wrong_words": "Pompous dotted oboe (Eliphaz), grumpy staccato tuba (Bildad), impatient muted-trumpet triplets (Zophar); Job's earnest cello in D minor rising to an open C.",
    "like_gold": "PRAISE's rising phrase on flute + violins over bright harp; glockenspiel / celesta glitter on the rays and sparkle; a high held F.",
    "whirlwind": "Swirl: tremolo strings, violin runs, timpani roll, choir rising; then the GOD theme's first phrase broad on horns + violins with choir; celesta morning stars.",
    "creation_tour": "GOD theme on celesta for the stars; rolling harp waves + flute for the sea; a little animal march with a motif per animal (lion bassoon/tuba, horse muted trumpet, eagle flute run, ostrich oboe, hippo tuba yawn).",
    "job_understands": "GOD theme humbly on violins (+ flute); firm low strings + horn for God to the friends; three sheepish notes (oboe, tuba, muted trumpet); PRAISE's end blooms with choir for Job's prayer.",
    "double_blessing": "MEADOW full: flute + glockenspiel, then oboe with animal answers, then violins + flute 8va + choir; tuba 'hmph' and a horn + trumpet 'hooray' chord; held F, harp roll, glockenspiel, triangle.",
}
S.CUE_LUFS = {"bad_news": -20.8, "itchy_ash": -20.8, "heaven_talk": -20.4, "three_friends": -20.4, "whirlwind": -19.5,
              "double_blessing": -19.5, "creation_tour": -19.8}
S.HIT_SFX = set()
S.HIT_FX = set()
S.NO_SWELL = set()
S.AFTER_LINE = {}
S.END_SWELL = {"double_blessing"}
# extra dips under the lines that measured worst in the first full zh preview (2026-12-02): jb_31 7.1 dB (Job's prayer
# over the PRAISE bloom with choir), jb_24 8.1 (God over the celesta stars), jb_23 8.8 (God over the horns), jb_20 8.9,
# jb_10 9.4
S.DIPS = {"job_understands": [("jb_31", -4.5)], "creation_tour": [("jb_24", -4.0)], "whirlwind": [("jb_23", -2.5)],
          "wrong_words": [("jb_20", -2.0)], "still_praise": [("jb_10", -2.0)]}
S.HIT_ROWS_SFX = {"heaven_chime", "wind_gust", "house_crash", "scratch", "whirl_roar", "star_twinkle", "waves_wash",
                  "lion_purr", "horse_neigh", "eagle_cry", "ostrich_honk", "hippo_yawn", "sparkle_up"}
S.HIT_ROWS_FX = {"golden_rays", "sparkle", "dust_road"}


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


def sfx_birds_morning(ctx):
    """morning birds: three small birds: a rising 'tweet' sung four times, a fast trill (a 5 kHz whistle fluttering at 24
    Hz) and a two-note 'tee-yoo' whistle, answering each other; soft and set back; 3.6 s"""
    secs = 3.6; n = int(secs * SR); y = np.zeros(n)
    for i, at in enumerate((.05, .22, .39, .56)): me.place(y, chirp(3200, 4600, .09, .7 - .08 * i, 1.5), at)
    for i, at in enumerate((1.9, 2.07, 2.24)): me.place(y, chirp(3400, 4800, .08, .45, 1.5), at)
    m = int(.42 * SR); tt = np.arange(m) / SR
    trill = np.sin(2 * np.pi * np.cumsum(5000 + 300 * np.sin(2 * np.pi * 24 * tt)) / SR) * (.5 + .5 * np.sin(2 * np.pi * 24 * tt)) ** 2
    me.place(y, trill * np.sin(np.pi * tt / .42) * .45, .9)
    me.place(y, chirp(2900, 3000, .16, .55), 1.45); me.place(y, chirp(2500, 2150, .2, .5), 1.63)
    me.place(y, chirp(2900, 3000, .16, .35), 2.9); me.place(y, chirp(2500, 2150, .2, .3), 3.08)
    return me.fit(me.room(me.hp(y, 1200), "hall", .3), secs, fade_in=.005, fade_out=.4)


def sfx_sheep_baa(ctx):
    """a sleepy sheep 'baa' (f0 300 -> 250 Hz, 'eh' -> 'ah', the bleat's 8 Hz flutter) and a lamb answering softer and
    higher ('meh', 430 Hz) (music_nativity.py's recipe); small, soft, a little comic; 1.5 s"""
    secs = 1.5; n = int(secs * SR); y = np.zeros(n)
    a = _syllable(.62, [310, 300, 285, 255], [(0, "eh"), (.3, "a"), (1, "ah")], 1.12, .28, .02, (8.0, .03), (8.0, .4), 1.5)
    b = _syllable(.36, [440, 430, 395], [(0, "eh"), (1, "a")], 1.32, .3, .02, (9.5, .03), (9.5, .4), 1.5)
    me.place(y, a, .02); me.place(y, b * .45, .86)
    y = me.lp(me.hp(y, 180), 4200, order=4)
    return me.fit(me.room(y, "room", .18), secs, fade_in=.005, fade_out=.25)


def sfx_heaven_chime(ctx):
    """heaven opens: a soft F-major glow (F5 A5 C6 sines, slow attack) and four glassy chimes F6 A6 C7 F7 (90 ms apart)
    ringing out, in a hall; gentle, no attack; 2.4 s"""
    secs = 2.4; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for p, a in (("F5", .8), ("A5", .6), ("C6", .7), ("F6", .3)):
        y += a * np.sin(2 * np.pi * hz(p) * t + R().uniform(0, 6))
    y *= np.minimum(1, t / .45) ** 2 * np.exp(-np.maximum(0, t - .8) / .7) * .2
    for i, p in enumerate(("F6", "A6", "C7", "F7")):
        me.place(y, me.partials(1.8, hz(p), [1, 2.76, 5.4], [1, .3, .1], [.7, .25, .08], strike=.03) * (.55 - .05 * i), .05 + i * .09)
    return me.fit(me.room(y, "hall", .42), secs, fade_in=.01, fade_out=.7)


def sfx_wind_gust(ctx):
    """a great wind: a gust of band noise (250-2500 Hz) swelling in 0.9 s and dying away, with a low soft whistle gliding
    600 -> 900 -> 500 Hz; strong but not shrill; 2.6 s"""
    secs = 2.6; n = int(secs * SR); t = np.arange(n) / SR
    env = np.clip(t / .9, 0, 1) ** 1.6 * np.clip((secs - t) / 1.6, 0, 1)
    g = me.bp(noise(n), 250, 2500) * env * (1 + .35 * me.smooth_rand(n, 3))
    fw = np.interp(t, [0, 1.0, secs], [600, 900, 500])
    wh = np.sin(2 * np.pi * np.cumsum(fw) / SR) * env * (.5 + .5 * me.smooth_rand(n, 4, 0, 1)) * .1
    return me.fit(me.room(g + wh, "hall", .2), secs, fade_in=.02, fade_out=.6)


def knock(f, amp, tau=.05):
    m = int(.18 * SR); tt = np.arange(m) / SR
    ex = np.r_[1.0, np.zeros(m - 1)] + me.bp(noise(m), 300, 3000) * np.exp(-tt / .004) * .4
    y = me.resonator(ex, f, 60) + .5 * me.resonator(ex, f * 2.4, 120)
    return y / (np.max(np.abs(y)) + 1e-9) * amp * np.exp(-tt / tau)


def sfx_house_crash(ctx):
    """the empty house falls in the wind (soft, never scary): a wooden creak, then a tumble of wooden knocks (beams and
    boards, 220-850 Hz) spreading out, one round low thud and a hiss of dust; low-passed and set back; 2.6 s"""
    secs = 2.6; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    m = int(.5 * SR); tt = np.arange(m) / SR; x = np.zeros(m)
    ph = np.cumsum(20 * (1 + .3 * me.smooth_rand(m, 4))) / SR; x[np.nonzero(np.diff(np.floor(ph)) > 0)[0]] = 1.0
    cr = me.resonator(x, 520, 140); me.place(y, cr / (np.max(np.abs(cr)) + 1e-9) * .5 * np.sin(np.pi * tt / .5), 0)
    at = .5
    for i in range(18):
        me.place(y, knock(R().uniform(220, 850), R().uniform(.3, .9) * (1 - i / 22)), at); at += .03 + i * .006 + R().uniform(0, .03)
    k = int(.6 * SR); tk = np.arange(k) / SR
    me.place(y, (np.sin(2 * np.pi * (62 + 30 * np.exp(-tk / .03)) * tk) * np.exp(-tk / .15) + me.lp(noise(k), 300) * np.exp(-tk / .08) * .5) * .8, .68)
    y += me.bp(noise(n), 1000, 5000) * np.exp(-np.maximum(0, t - .7) / .6) * np.clip((t - .66) / .08, 0, 1) * .06
    return me.fit(me.room(me.lp(y, 6000), "room", .22), secs, fade_in=.005, fade_out=.6)


def sfx_scratch(ctx):
    """Job scratches his itchy arms: nine quick 'scritch-scratch' strokes (80-120 ms swells of 2-6 kHz noise, up / down
    strokes a little different in colour); comic; 1.4 s"""
    secs = 1.4; n = int(secs * SR); y = np.zeros(n); at = .02
    for i in range(9):
        d = R().uniform(.08, .12); m = int(d * SR); tt = np.arange(m) / SR
        lo_, hi_ = (2200, 5000) if i % 2 == 0 else (3000, 6500)
        s_ = me.bp(noise(m), lo_, hi_) * np.sin(np.pi * tt / d) ** 1.5 * (1 + .4 * np.sin(2 * np.pi * 90 * tt))
        me.place(y, s_ * R().uniform(.7, 1.0), at); at += d + R().uniform(.02, .05)
    return me.fit(me.room(y, "room", .08), secs, fade_in=.003, fade_out=.15)


def sfx_whirl_roar(ctx):
    """the whirlwind: a roar of low noise (under 300 Hz) swelling in over 1.2 s, a swirling band (400-900 Hz and
    900-2000 Hz bands trading places at 0.7 Hz), two soft whistles circling; big but warm (nothing above 5 kHz); 4.6 s"""
    secs = 4.6; n = int(secs * SR); t = np.arange(n) / SR
    env = np.clip(t / 1.2, 0, 1) ** 1.5 * np.clip((secs - t) / 1.6, 0, 1)
    roar = me.lp(noise(n), 300) * (1 + .3 * me.smooth_rand(n, 3)) * 1.4
    sw = .5 + .5 * np.sin(2 * np.pi * .7 * t)
    swirl = me.bp(noise(n), 400, 900) * sw + me.bp(noise(n), 900, 2000) * (1 - sw) * .7
    wh = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.sin(2 * np.pi * r * t + ph))) / SR) * .05
             for f0, r, ph in ((520, .7, 0), (780, .5, 2)))
    y = (roar + swirl + wh) * env
    return me.fit(me.room(me.lp(y, 5000), "hall", .3), secs, fade_in=.05, fade_out=1.0)


def sfx_star_twinkle(ctx):
    """the stars: three glassy pings (A6, C7, F7) with a slow shimmer between two close partials, then a trail of tiny
    high pings fading out (music_nativity.py's recipe, in F); 1.8 s"""
    secs = 1.8; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for at, p, a in ((0.0, "A6", .8), (.13, "C7", .9), (.29, "F7", 1.0)):
        b = me.partials(1.4, hz(p), [1, 2.0, 3.01, 4.2], [1, .35, .12, .06], [.55, .25, .12, .06], strike=.03, detune=.004)
        me.place(y, b * a, at)
    dust = ["F7", "G7", "A7", "C8", "D7", "F7", "A7", "G7", "C8", "F7", "D7", "A7", "C8", "F7"]
    for i, p in enumerate(dust):
        b = me.partials(.4, hz(p), [1, 2.0], [1, .2], [.12, .05])
        me.place(y, b * .22 * (1 - i / 16), max(0, .38 + i * .065 + R().normal(0, .01)))
    y += me.hp(noise(n), 7000) * np.exp(-((t - .6) / .45) ** 2) * .03
    return me.fit(me.room(y, "hall", .38), secs, fade_in=.002, fade_out=.6)


def sfx_waves_wash(ctx):
    """the sea comes up to its line and stops: one wave rising (low wash), breaking softly into foam hiss and a few
    drops, then drawing back; 2.8 s"""
    secs = 2.8; n = int(secs * SR); t = np.arange(n) / SR
    sw = np.exp(-((t - .9) / .45) ** 2) + .5 * np.exp(-((t - 1.8) / .5) ** 2)
    y = me.lp(noise(n), 600) * sw + me.bp(noise(n), 1500, 7000) * np.exp(-((t - 1.15) / .4) ** 2) * .4
    y += drops(n, 22, .9, 2.2, .25, 700, 3000, .01)
    return me.fit(me.room(y, "hall", .2), secs, fade_in=.05, fade_out=.6)


def sfx_lion_purr(ctx):
    """a young lion, more pussycat than beast: a deep purr (low noise pulsing 24 times a second) and a small 'rrrowr'
    (f0 150 -> 180 -> 120 Hz, 'a' -> 'o', a 28 Hz rasp); short and comic; 1.6 s"""
    secs = 1.6; n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    m = int(.75 * SR); tt = np.arange(m) / SR
    purr = me.lp(noise(m), 350) * (.5 + .5 * np.sin(2 * np.pi * 24 * tt)) ** 3 * np.sin(np.pi * tt / .75) * 1.6
    me.place(y, purr, .02)
    r = _syllable(.55, [150, 182, 165, 120], [(0, "a"), (.5, "ah"), (1, "o")], .8, .4, .05, (8, .02), (28, .5), 1.3)
    me.place(y, r * .7, .85)
    y = me.lp(me.hp(y, 50), 3500, order=4)
    return me.fit(me.room(y, "room", .15), secs, fade_in=.01, fade_out=.25)


def sfx_horse_neigh(ctx):
    """a horse's whinny, friendly: a high voiced 'hee-hee-hee' falling 950 -> 420 Hz with a fast 11 Hz wobble, then a
    soft snort; 1.3 s"""
    secs = 1.3; n = int(secs * SR); y = np.zeros(n)
    w = _syllable(.85, [720, 950, 900, 820, 700, 560, 420], [(0, "i"), (.4, "e"), (1, "eh")], 1.25, .35, .03, (11, .06),
                  (11, .35), 1.5)
    me.place(y, w, .02)
    m = int(.16 * SR); tt = np.arange(m) / SR
    me.place(y, me.bp(noise(m), 400, 2200) * np.sin(np.pi * tt / .16) * .35, 1.0)
    y = me.lp(me.hp(y, 200), 4500, order=4)
    return me.fit(me.room(y, "room", .15), secs, fade_in=.005, fade_out=.2)


def bird_call(d, f_top, f_end, rasp=.25):
    m = int(d * SR); t = np.arange(m) / SR; u = t / d
    f0 = np.interp(u, [0, .15, .5, 1], [f_end * .92, f_top, f_top * .96, f_end])
    ph = 2 * np.pi * np.cumsum(f0) / SR
    y = (np.sin(ph) + .3 * np.sin(2 * ph)) * (1 + rasp * np.sin(2 * np.pi * 70 * t))
    return y * np.sin(np.pi * np.clip(u, 0, 1)) ** .6


def sfx_eagle_cry(ctx):
    """an eagle high up: a short 'kee' and a long falling 'keeee-eer' (f0 gliding to ~2.5 kHz and down, a little 70 Hz
    rasp), far away in the air; 1.3 s"""
    secs = 1.3; n = int(secs * SR); y = np.zeros(n)
    me.place(y, bird_call(.16, 2500, 2100) * .6, .02); me.place(y, bird_call(.75, 2650, 1700), .3)
    return me.fit(me.room(me.lp(me.hp(y, 900), 7000), "hall", .4), secs, fade_in=.005, fade_out=.3)


def sfx_ostrich_honk(ctx):
    """the ostrich: two silly honks (a bright buzzy 'hah' at 240 / 215 Hz, nasal), like a bicycle horn with feathers;
    0.7 s"""
    secs = .7; n = int(secs * SR); y = np.zeros(n)
    for at, f in ((.02, 240), (.26, 215)):
        h = _syllable(.17, [f * 1.05, f, f * .97], [(0, "a"), (1, "eh")], .95, .1, .01, (6, .005), tilt=.95,
                      gains=(0, -2, -8, -16))
        me.place(y, h * (1.0 if f == 240 else .85), at)
    y = me.lp(me.hp(y, 150), 5000, order=4)
    return me.fit(me.room(y, "room", .12), secs, fade_in=.003, fade_out=.15)


def sfx_hippo_yawn(ctx):
    """the hippo, big and sleepy: a long slow yawn ('oo-aaah-oh', f0 95 -> 150 -> 85 Hz, a huge mouth: formants x 0.78),
    breathy, then a little lip smack; comic; 2.1 s"""
    secs = 2.1; n = int(secs * SR); y = np.zeros(n)
    yw = _syllable(1.55, [95, 125, 150, 140, 110, 85], [(0, "u"), (.25, "o"), (.5, "a"), (.8, "ah"), (1, "o")], .78,
                   .4, .02, (4, .01), tilt=1.6)
    me.place(y, yw, .02)
    m = int(.05 * SR); tt = np.arange(m) / SR
    me.place(y, me.bp(noise(m), 500, 2500) * np.exp(-tt / .006) * .5, 1.72)
    me.place(y, me.lp(noise(m), 1200) * np.exp(-tt / .01) * .4, 1.8)
    y = me.lp(me.hp(y, 50), 3000, order=4)
    return me.fit(me.room(y, "room", .15), secs, fade_in=.01, fade_out=.25)


def sfx_cow_moo(ctx):
    """a gentle cow: 'mmmooo' (f0 115 -> 130 -> 100 Hz, 'u' -> 'o', a closed 'm' start), soft and round; 1.4 s"""
    secs = 1.4; n = int(secs * SR); y = np.zeros(n)
    mo = _syllable(1.2, [115, 128, 130, 122, 100], [(0, "u"), (.3, "u"), (.6, "o"), (1, "o")], .9, .15, .02, (5, .01),
                   tilt=1.5)
    tt = np.arange(len(mo)) / SR; mo = mo * (.35 + .65 * np.clip((tt - .1) / .2, 0, 1))
    me.place(y, mo, .02)
    y = me.lp(me.hp(y, 60), 2800, order=4)
    return me.fit(me.room(y, "room", .15), secs, fade_in=.01, fade_out=.25)


def sfx_camel_grunt(ctx):
    """a grumpy camel: two 'hrrmph' grumbles (f0 95 -> 80 Hz with a 30 Hz rasp, 'o' -> 'a') and a snort; comic; 1.1 s"""
    secs = 1.1; n = int(secs * SR); y = np.zeros(n)
    for at, f, a in ((.02, 95, 1.0), (.38, 88, .8)):
        g = _syllable(.3, [f, f * .95, f * .84], [(0, "o"), (1, "a")], .85, .3, .04, (6, .02), (30, .6), 1.3)
        me.place(y, g * a, at)
    m = int(.18 * SR); tt = np.arange(m) / SR
    me.place(y, me.bp(noise(m), 300, 1800) * np.sin(np.pi * tt / .18) * .4, .8)
    y = me.lp(me.hp(y, 60), 3500, order=4)
    return me.fit(me.room(y, "room", .12), secs, fade_in=.005, fade_out=.15)


def sfx_donkey_hee(ctx):
    """a small, friendly 'hee-haw, hee-haw' (music_nativity.py's recipe): a breathy high 'hee' and a rounder 'haw' with
    a little rasp, twice, the second softer; short and cute; 1.2 s"""
    secs = 1.2; n = int(secs * SR); y = np.zeros(n)
    def haw(d, pts):
        h = _syllable(d, pts, [(0, "a"), (.6, "ah"), (1, "o")], 1.05, .18, .03, (7.0, .015), tilt=1.5)
        tt = np.arange(len(h)) / SR
        return h * (1 + .3 * np.sin(2 * np.pi * pts[0] / 2 * tt))
    hee = lambda d, pts: _syllable(d, pts, [(0, "i"), (1, "i")], 1.2, .5, .03, (7.0, .01), tilt=1.7)
    me.place(y, hee(.2, [620, 700, 660]) * .5, .02); me.place(y, haw(.28, [330, 305, 265]) * .8, .23)
    me.place(y, hee(.17, [600, 680, 640]) * .32, .55); me.place(y, haw(.25, [310, 285, 245]) * .55, .73)
    y = me.lp(me.hp(y, 200), 4000, order=4)
    return me.fit(me.room(y, "room", .12), secs, fade_in=.005, fade_out=.2)


def sfx_crowd_cheer(ctx):
    """the big happy family cheers: the kit's crowd (22 formant voices 'yay' / 'wooo' / 'ah' and clapping hands);
    4.0 s"""
    return me.sfx_cheer()


S.SFX = {"birds_morning": sfx_birds_morning, "sheep_baa": sfx_sheep_baa, "heaven_chime": sfx_heaven_chime,
         "wind_gust": sfx_wind_gust, "house_crash": sfx_house_crash, "scratch": sfx_scratch,
         "whirl_roar": sfx_whirl_roar, "star_twinkle": sfx_star_twinkle, "waves_wash": sfx_waves_wash,
         "lion_purr": sfx_lion_purr, "horse_neigh": sfx_horse_neigh, "eagle_cry": sfx_eagle_cry,
         "ostrich_honk": sfx_ostrich_honk, "hippo_yawn": sfx_hippo_yawn, "sparkle_up": S.sfx_sparkle_up,
         "cow_moo": sfx_cow_moo, "camel_grunt": sfx_camel_grunt, "donkey_hee": sfx_donkey_hee,
         "crowd_cheer": sfx_crowd_cheer}
S.SFX_SEED = {}
S.SFX_SHAPE = {}
# recommended playback gain (dB); the files peak at -3 dBFS. Set 2026-12-02 from the engine mix of the zh play
# (effect vs music over the effect's loud frames, 100 Hz - 6 kHz): the animals about -2..+3 dB against the score
# (soft, comic), the other effects within about -5..+3 dB.
S.SFX_GAIN = {"birds_morning": -18, "sheep_baa": -17, "heaven_chime": -11, "wind_gust": -12, "house_crash": -12,
              "scratch": -12, "whirl_roar": -13, "star_twinkle": -14, "waves_wash": -12, "lion_purr": -14,
              "horse_neigh": -18, "eagle_cry": -11, "ostrich_honk": -15, "hippo_yawn": -14, "sparkle_up": -11,
              "cow_moo": -17, "camel_grunt": -16, "donkey_hee": -16, "crowd_cheer": -9}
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
    d = json.load(open(p)); d["rule"] = d["rule"].replace("music_saul.py", "music_job.py")
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--stems", action="store_true", help="print per-stem levels while rendering")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("JB_MUSIC_WORK", "/tmp/music_pj"), "job"))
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
