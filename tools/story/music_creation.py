#!/usr/bin/env python3
"""Original score and sound effects for "In the Beginning" (story pack `creation`; docs/creation/MUSIC.md).

Built like tools/story/music_job.py, one level up: this script imports music_job.py as a module (which itself runs
tools/story/music_saul.py and re-points it), then re-points the shared engine at this pack (paths, cue table, effect
table). The engine (music_kit), the loop-section / loudness machinery, nativity's loop hand-over fix and the
cues.json / mix.json formats are exactly Job's. All eleven cues are new for this pack (2026-12-02); the animal, wind,
wave, bird, star and chime effects are Job's recipes (our own code); `breath_whoosh` is new.

Palette: a soft dark pad for the deep (low strings, choir hum, faint celesta), opening into a bright major hymn at the
first light; one creation tune (DAYS) that grows a little every day (flute alone -> + violins -> + glockenspiel and
pizzicato -> + clarinet and xylophone); a little animal march with a motif per animal; a tender tune (TENDER) for Adam
and for Eve; the GOD theme (Job's, the library's God theme) for God's light and blessing; a peaceful hymn for the
seventh day that ends warm on F.

Themes (original; none quotes a hymn, a classic or a film tune):
  * DAYS (F major, 3/4, 8 bars): F-A | C-F | E-D-C | D ‖ F-A | C-A | G-E-C | F (1-3 · 5-1' · 7-6-5 · 6 ‖ ...).
  * TENDER (F major, 4/4, 8 bars): A-C-Bb | A-G-F | G-A-Bb | C ‖ D-C-Bb | A-G-A | G-F-E-G | F.
  * GOD (B flat, from music_job.py; played in F here as in Job's creation tour).

Every time comes from the timeline, read on every run (voice_margin.lang_timeline: the play as the phone runs it in
Chinese); sections inside a cue follow the line ids (cr_xx) and the effects (heaven_chime, breath_whoosh ...), so a
re-time moves them. Rerun after any re-time:
  python3 tools/story/music_creation.py                          (all)
  python3 tools/story/music_creation.py --skip-music --skip-sfx  (preview mix + doc only)
"""
import argparse, atexit, json, math, os, shutil, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_job as J                                                       # noqa: E402  (Job's engine glue)

S, me, vm = J.S, J.me, J.vm
SID = "creation"
J.SID = SID; S.SID = SID
S.LS = f"{S.ROOT}/assets/{SID}"
S.MUSIC_DIR, S.SFX_DIR = f"{S.LS}/audio/music", f"{S.LS}/audio/sfx"
S.PREVIEW = f"{S.LS}/audio/preview_mix.mp3"
S.DOC = f"{S.ROOT}/docs/{SID}/MUSIC.md"
S.TMP_PREFIX = "music_creation_"

SR = S.SR
note, mel = me.note, me.mel
P, pad, chord, low, segs = S.P, S.pad, S.chord, S.low, S.segs
from music_kit import (HARP, CELESTA, GLOCK, XYLO, STRINGS, SLOW_STR, TREM_STR, PIZZ, CELLO, CBASS,  # noqa: E402
                       CHOIR, OOHS, FLUTE, OBOE, BASSOON, CLARINET, TIMPANI, TUBA, HORN, MUTED_TPT, TRUMPET,
                       DRUMS, TRIANGLE, HI_WOOD, LO_WOOD, TAMB)

lb, eb, bar_at, bar_of, last_bars = J.lb, J.eb, J.bar_at, J.bar_of, J.last_bars
glints, gliss, arp, pluck_bed, hymn_bed, answer = J.glints, J.gliss, J.arp, J.pluck_bed, J.hymn_bed, J.answer
GODF = {k: J.shift_items(v, -5) for k, v in J.GOD.items()}
GODF_H = {k: [(J.TO_F[h], d) for h, d in v] for k, v in J.GOD_HARM.items()}

# =============================================================================================== themes (original)
DAYS = {0: [("F4", 2), ("A4", 1)], 1: [("C5", 2), ("F5", 1)], 2: [("E5", 1), ("D5", 1), ("C5", 1)], 3: [("D5", 3)],
        4: [("F4", 2), ("A4", 1)], 5: [("C5", 2), ("A5", 1)], 6: [("G5", 1), ("E5", 1), ("C5", 1)], 7: [("F5", 3)]}
DAYS_HARM = {0: [("F", 3)], 1: [("F", 2), ("Dm", 1)], 2: [("C", 3)], 3: [("Bb", 3)], 4: [("F", 3)],
             5: [("F", 2), ("Dm", 1)], 6: [("Gm", 1), ("C", 2)], 7: [("F", 3)]}
DAYS4 = {k: [(v[0][0], v[0][1] + 1)] + v[1:] for k, v in DAYS.items()}          # DAYS in 4/4: the first note held
DAYS4_HARM = {k: [(v[0][0], v[0][1] + 1)] + v[1:] for k, v in DAYS_HARM.items()}
TENDER = {0: [("A4", 2), ("C5", 1), ("Bb4", 1)], 1: [("A4", 1), ("G4", 1), ("F4", 2)],
          2: [("G4", 2), ("A4", 1), ("Bb4", 1)], 3: [("C5", 4)],
          4: [("D5", 2), ("C5", 1), ("Bb4", 1)], 5: [("A4", 1), ("G4", 1), ("A4", 2)],
          6: [("G4", 1), ("F4", 1), ("E4", 1), ("G4", 1)], 7: [("F4", 4)]}
TENDER_HARM = {0: [("F", 4)], 1: [("C", 2), ("F", 2)], 2: [("C", 2), ("Gm", 2)], 3: [("C", 4)],
               4: [("Bb", 2), ("Gm", 2)], 5: [("F", 2), ("Dm", 2)], 6: [("Gm", 2), ("C", 2)], 7: [("F", 4)]}


def phrase_no(plan, bar):
    return J.S_phrase(plan, bar)


def days_cue(c, bpm, level):
    """DAYS (3/4) at a growth `level` (1 sky .. 4 fish & birds): more instruments each day."""
    s = S.Score(c, bpm, 3); n = s.bars
    fl = P(s, "flute (days)", FLUTE, -6, .4, human=.006)
    vln = P(s, "violins", STRINGS, -12, .5, lp=5000, human=.006)
    cl = P(s, "clarinet", CLARINET, -8, .4, human=.006)
    harp = P(s, "harp", HARP, -7, .45)
    padp = P(s, "strings", SLOW_STR, -12, .5, lp=3000)
    pz = P(s, "pizz", PIZZ, -9, .25)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    cel = P(s, "celesta", CELESTA, -11, .5)
    gl = P(s, "glockenspiel", GLOCK, -12, .55)
    xy = P(s, "xylophone", XYLO, -9, .35)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 3
        bed = pluck_bed(harp, pz if level >= 3 else None, cb, padp, .9 + .05 * level)
        segs(b, [("F", 3)] if k is None else DAYS_HARM[k], bed)
        if k is None:
            glints(cel, b + .5, ["C7", "A6", "F7", "C7"], .5, 32, 1.5); continue
        lead = cl if (level >= 4 and phrase_no(plan, bar) % 2 == 1) else fl
        mel(lead, b, DAYS[k], 58, legato=.93, vib=True)
        if level >= 2 and phrase_no(plan, bar) >= 1: mel(vln, b, DAYS[k], 40, legato=.96, vib=True, shift=-12)
        if level >= 3 and k in (1, 5): gl.add(b, note(DAYS[k][0][0]) + 12, 1.5, 32)
        if level >= 4 and k in (3, 7):
            for j in range(4): xy.add(b + 1 + j * .25, ["C6", "D6", "F6", "A6"][j], .2, 40 - 3 * j)   # bubbles
    return s


def cue_deep_dark(c):
    """The deep (D minor / F, 4/4, slow): low strings and a wordless choir hum holding Dm - Bb - Gm - Csus under the
    narrator, a slow harp, faint celesta glints like a light moving over the water; never scary; ends open on Csus."""
    s = S.Score(c, 60, 4); n = s.bars
    padp = P(s, "low strings", SLOW_STR, -9, .6, lp=1800)
    oohs = P(s, "choir hum", OOHS, -17, .7, lp=2500)
    harp = P(s, "harp", HARP, -10, .55)
    cel = P(s, "celesta (glow)", CELESTA, -14, .6)
    cb = P(s, "contrabass", CBASS, -14, .35, lp=600)
    seq = ["Dm", "Bb", "Gm", "Csus"]
    for bar in range(n):
        b = bar * 4; nme = seq[bar % 4] if bar < n - 1 else "Csus"; ps = chord(nme)
        pad(padp, b, nme, 4, 30, (40, 58)); cb.add(b, low(ps[0]), 4, 30)
        oohs.chord(b, [ps[1], ps[2]], 4.1, 26)
        harp.add(b + 1, ps[2] + 12, 2.5, 26); harp.add(b + 2.5, ps[3] + 12, 2.0, 22)
        if bar % 2 == 1: glints(cel, b + 1.5, ["A6", "D7"], .75, 24, 1.8)
    return s


def cue_first_light(c):
    """Day one (F major, 4/4): a held Csus hush; at `heaven_chime` (God's 'Let there be light!') a harp sweep and the
    GOD theme bright and broad on horn + violins with choir and glockenspiel, ending on F."""
    s = S.Score(c, 76, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -9, .55, lp=6000, human=.006)
    hn = P(s, "horn", HORN, -7, .45, lp=3600, human=.006)
    fl = P(s, "flute", FLUTE, -9, .45, human=.006)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3200)
    harp = P(s, "harp", HARP, -6, .5)
    gl = P(s, "glockenspiel", GLOCK, -11, .55)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    hc = eb(s, c, "heaven_chime")
    q = bar_of(s, n, hc, 1, lo=0, hi=max(0, n - 2))
    for bar in range(q):
        b = bar * 4; pad(padp, b, "Csus", 4, 24, (40, 54)); cb.add(b, "C2", 4, 22)
    if hc is not None:
        gliss(harp, hc, [note(p) for p in ("F3", "A3", "C4", "F4", "A4", "C5", "F5", "A5", "C6", "F6")], .06, 46, 2.5)
        glints(gl, hc + .4, ["F6", "A6", "C7", "F7"], .25, 40, 2.5)
    ks = last_bars(n - q, list(range(8)))
    for i, k in enumerate(ks):
        b = (q + i) * 4
        segs(b, [("F", 4)] if k is None else GODF_H[k], hymn_bed(padp, oohs, harp, cb, 1.0))
        if k is None: continue
        mel(vln, b, GODF[k], 56, legato=.97, vib=True, shift=12)
        mel(hn, b, GODF[k], 46, legato=.95, vib=True)
        if k >= 4: mel(fl, b, GODF[k], 40, legato=.95, vib=True, shift=12)
    return s


def cue_sky_day(c):
    """Day two: DAYS on flute alone over harp and soft strings, airy (3/4)."""
    return days_cue(c, 100, 1)


def cue_land_grows(c):
    """Day three: DAYS on flute with violins an octave down the second time, harp and strings (3/4)."""
    return days_cue(c, 104, 2)


def cue_sun_moon_stars(c):
    """Day four (F major, 4/4): the GOD theme warm on horn and violins for the sun; after `star_twinkle` the night:
    the theme on celesta over a hushed pad, twinkling glints (as Job's stars)."""
    s = S.Score(c, 84, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -10, .55, lp=5500, human=.006)
    hn = P(s, "horn (sun)", HORN, -7, .45, lp=3600, human=.006)
    cel = P(s, "celesta (stars)", CELESTA, -6, .6)
    padp = P(s, "strings", SLOW_STR, -11, .55, lp=3000)
    harp = P(s, "harp", HARP, -8, .5)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    st = eb(s, c, "star_twinkle")
    q = bar_of(s, n, st, n // 2, lo=1, hi=max(1, n - 2))
    for bar in range(n):
        b = bar * 4; k = bar % 8
        night = bar >= q
        segs(b, GODF_H[k], hymn_bed(padp, None, harp, cb, .8 if night else 1.0))
        if night:
            mel(cel, b, GODF[k], 50, legato=.9, shift=12); glints(cel, b + 1.5, ["C7", "F7"], .5, 28, 1.5)
        else:
            mel(hn, b, GODF[k], 48, legato=.95, vib=True); mel(vln, b, GODF[k], 44, legato=.97, vib=True, shift=12)
    return s


def cue_fish_birds(c):
    """Day five: DAYS with pizzicato, glockenspiel, clarinet and xylophone bubbles (3/4)."""
    return days_cue(c, 112, 4)


def cue_animals_parade(c):
    """Day six (F major, 4/4): a little animal march (pizz, wood-block trot, tambourine) with DAYS on oboe and a motif
    at each animal: lion = bassoon + tuba 'grr', horse = muted-trumpet gallop, ox = a low bassoon 'moo', sheep = oboe
    bleat, camel = a lumpy tuba, hippo = a big slow tuba yawn (Job's recipes)."""
    s = S.Score(c, 104, 4); n = s.bars
    ob = P(s, "oboe", OBOE, -5, .35, human=.004)
    bsn = P(s, "bassoon", BASSOON, -5, .3, human=.004)
    tu = P(s, "tuba", TUBA, -5, .3, lp=1800, bend=True)
    mt = P(s, "muted trumpet (horse)", MUTED_TPT, 0, .35, human=.004)
    padp = P(s, "strings", SLOW_STR, -12, .55, lp=3000)
    pz = P(s, "pizz", PIZZ, -8, .25)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    wb = P(s, "trot", DRUMS, 2, .15, human=.004)
    tb = P(s, "tambourine", DRUMS, 2, .2, human=.003)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 4
        hm = [("F", 4)] if k is None else DAYS4_HARM[k]
        def bed(bb, nme, d):
            ps = chord(nme)
            for q_ in range(int(d)): pz.add(bb + q_, low(ps[0]) + (0 if q_ % 2 == 0 else 7), .3, 48 if q_ % 2 == 0 else 38)
            pad(padp, bb, nme, d, 24, (42, 56))
        segs(b, hm, bed)
        for q_ in range(8): wb.add(b + q_ * .5, HI_WOOD if q_ % 2 == 0 else LO_WOOD, .15, 28 if q_ % 2 == 0 else 20)
        tb.add(b + 1, TAMB, .2, 28); tb.add(b + 3, TAMB, .2, 28)
        if k is not None: mel(ob, b, DAYS4[k], 50, legato=.85)
    li = eb(s, c, "lion_purr")
    if li is not None: mel(bsn, li + .1, [("C3", .5), ("F2", 1.2)], 60, legato=.9); tu.add(li + .1, "C2", 1.6, 48)
    hn_ = eb(s, c, "horse_neigh")
    if hn_ is not None: mel(mt, hn_ + .1, [("C5.", .25), ("C5.", .25), ("F5.", .25), ("A5", .75)], 50, legato=.8)
    mo = eb(s, c, "cow_moo")
    if mo is not None: bsn.add(mo + .1, "C3", 1.6, 52)
    sh = eb(s, c, "sheep_baa")
    if sh is not None:
        for j in range(3): ob.add(sh + .1 + j * .22, "A5", .18, 46 - 4 * j)
    ca = eb(s, c, "camel_grunt")
    if ca is not None: mel(tu, ca + .1, [("F2", .4), ("G2", .4), ("F2", .8)], 50, legato=.8)
    hp_ = eb(s, c, "hippo_yawn")
    if hp_ is not None: tu.add(hp_ + .1, "C2", 2.4, 56); tu.glide(hp_ + .4, hp_ + 2.3, 0, -5, 1.2); tu.bend(hp_ + 2.6, 0)
    return s


def cue_adam_breath(c):
    """God makes Adam (F major, 4/4, slow): a hush of strings and choir; at `breath_whoosh` a harp sweep and a soft
    swell; then TENDER on cello, then violins with flute an octave up (Adam's wonder and the garden)."""
    s = S.Score(c, 66, 4); n = s.bars
    vc = P(s, "cello", CELLO, -6, .45, lp=2600, human=.007)
    vln = P(s, "violins", STRINGS, -10, .55, lp=5500, human=.006)
    fl = P(s, "flute", FLUTE, -9, .45, human=.006)
    oohs = P(s, "choir ooh", OOHS, -15, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3000)
    harp = P(s, "harp", HARP, -7, .5)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    br = eb(s, c, "breath_whoosh")
    q = bar_of(s, n, br, max(1, n // 3), lo=1, hi=max(1, n - 4))
    for bar in range(q):
        b = bar * 4; nme = ["F", "Dm", "Bb", "Csus"][bar % 4]
        pad(padp, b, nme, 4, 26, (44, 60)); oohs.chord(b, [chord(nme)[1] + 12, chord(nme)[2] + 12], 4.1, 24)
        cb.add(b, low(chord(nme)[0]), 4, 24)
    if br is not None:
        gliss(harp, br, [note(p) for p in ("C3", "F3", "A3", "C4", "F4", "A4", "C5", "F5", "A5")], .08, 44, 2.5)
    rest = n - q
    ks = list(range(8)) + [None] * max(0, rest - 8) if rest >= 8 else last_bars(rest, list(range(8)))
    for i, k in enumerate(ks):
        b = (q + i) * 4
        segs(b, [("F", 4)] if k is None else TENDER_HARM[k], hymn_bed(padp, None, harp, cb, .9))
        if k is None: continue
        if i < 4 and rest >= 8: mel(vc, b, TENDER[k], 52, legato=.97, vib=True, shift=-12)
        else:
            mel(vln, b, TENDER[k], 50, legato=.97, vib=True); mel(fl, b, TENDER[k], 38, legato=.95, vib=True, shift=12)
    return s


def cue_naming_game(c):
    """Adam names the animals (F major, 4/4, playful): pizzicato, xylophone and clarinet play DAYS bouncing; comic
    motifs at the lion, the horse and the hippo; a little glockenspiel laugh at the end."""
    s = S.Score(c, 112, 4); n = s.bars
    cl = P(s, "clarinet", CLARINET, -7, .4, human=.005)
    xy = P(s, "xylophone", XYLO, -7, .35)
    bsn = P(s, "bassoon", BASSOON, -5, .3, human=.004)
    tu = P(s, "tuba", TUBA, -5, .3, lp=1800, bend=True)
    mt = P(s, "muted trumpet", MUTED_TPT, 0, .35, human=.004)
    pz = P(s, "pizz", PIZZ, -8, .25)
    padp = P(s, "strings", SLOW_STR, -13, .55, lp=3000)
    cb = P(s, "contrabass", CBASS, -16, .3, lp=900)
    gl = P(s, "glockenspiel", GLOCK, -11, .55)
    plan = me.fill_phrase(n, 8, 4, min_intro=1)
    for bar, k in enumerate(plan):
        b = bar * 4
        hm = [("F", 4)] if k is None else DAYS4_HARM[k]
        def bed(bb, nme, d):
            ps = chord(nme)
            for q_ in range(int(d)): pz.add(bb + q_, low(ps[0]) + (0 if q_ % 2 == 0 else 12), .3, 46 if q_ % 2 == 0 else 36)
            pad(padp, bb, nme, d, 22, (42, 54))
        segs(b, hm, bed)
        if k is None: continue
        mel(cl if phrase_no(plan, bar) % 2 == 0 else xy, b, DAYS4[k], 50, legato=.8)
    li = eb(s, c, "lion_purr")
    if li is not None: mel(bsn, li + .1, [("C3", .5), ("F2", 1.2)], 58, legato=.9)
    hn_ = eb(s, c, "horse_neigh")
    if hn_ is not None: mel(mt, hn_ + .1, [("C5.", .25), ("C5.", .25), ("F5.", .25), ("A5", .75)], 48, legato=.8)
    hp_ = eb(s, c, "hippo_yawn")
    if hp_ is not None: tu.add(hp_ + .1, "C2", 2.4, 54); tu.glide(hp_ + .4, hp_ + 2.3, 0, -5, 1.2); tu.bend(hp_ + 2.6, 0)
    fe = (n - 1) * 4
    glints(gl, fe + .2, ["C6", "F6", "A6", "C7"], .2, 36, 1.5)
    return s


def cue_eve_friend(c):
    """God makes Eve (F major, 4/4): God's line on a soft hymn; a celesta-and-harp lullaby for Adam's deep sleep (cr_24);
    at Adam's 'At last!' (cr_25) TENDER blooms on violins and flute with choir; warm to the end."""
    s = S.Score(c, 72, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -9, .55, lp=5500, human=.006)
    fl = P(s, "flute", FLUTE, -8, .45, human=.006)
    cel = P(s, "celesta (lullaby)", CELESTA, -8, .6)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3000)
    harp = P(s, "harp", HARP, -7, .5)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=900)
    q_s = bar_at(s, n, lb(s, c, "cr_24"), max(1, n // 4), lo=1, hi=max(1, n - 6))
    q_w = bar_at(s, n, lb(s, c, "cr_25"), q_s + 3, lo=q_s + 1, hi=max(q_s + 1, n - 4))
    for bar in range(q_s):
        b = bar * 4; k = bar % 8
        segs(b, GODF_H[k], hymn_bed(padp, None, harp, cb, .8))
    for i, bar in enumerate(range(q_s, q_w)):
        b = bar * 4; k = (4 + i) % 8
        segs(b, TENDER_HARM[k], hymn_bed(padp, None, None, cb, .7))
        mel(cel, b, TENDER[k], 46, legato=.9, shift=12)
        J.arp(harp, b, TENDER_HARM[k][0][0], 4, 26, step=1, pat=(0, 1, 2, 3))
    rest = n - q_w
    for i, k in enumerate(list(range(8))[:rest] + [None] * max(0, rest - 8)):
        b = (q_w + i) * 4
        segs(b, [("F", 4)] if k is None else TENDER_HARM[k], hymn_bed(padp, oohs, harp, cb, 1.0))
        if k is None: continue
        mel(vln, b, TENDER[k], 54, legato=.97, vib=True); mel(fl, b, TENDER[k], 44, legato=.95, vib=True, shift=12)
    return s


def cue_very_good_rest(c):
    """Very good / day seven (F major, 4/4): the GOD theme as a warm blessing (cr_28); DAYS-in-4/4 full and glad for
    'very good' (cr_29); a peaceful hymn of TENDER on strings and choir for the rest (cr_30); Adam and Eve to the child:
    violins and flute; a held F with harp roll, glockenspiel and triangle under the confetti."""
    s = S.Score(c, 72, 4); n = s.bars
    vln = P(s, "violins", STRINGS, -9, .55, lp=6000, human=.006)
    fl = P(s, "flute", FLUTE, -8, .45, human=.006)
    hn = P(s, "horn", HORN, -8, .45, lp=3600, human=.006)
    oohs = P(s, "choir ooh", OOHS, -14, .65, lp=4500)
    padp = P(s, "strings", SLOW_STR, -10, .55, lp=3200)
    harp = P(s, "harp", HARP, -7, .5)
    cb = P(s, "contrabass", CBASS, -15, .3, lp=1000)
    gl = P(s, "glockenspiel", GLOCK, -10, .55)
    tri = P(s, "triangle", DRUMS, 4, .4, human=.003)
    q_g = bar_at(s, n, lb(s, c, "cr_29"), max(1, n // 4), lo=1, hi=max(1, n - 6))
    q_r = bar_at(s, n, lb(s, c, "cr_30"), q_g + 2, lo=q_g + 1, hi=max(q_g + 1, n - 4))
    for bar in range(q_g):
        b = bar * 4; k = bar % 8
        segs(b, GODF_H[k], hymn_bed(padp, None, harp, cb, .9)); mel(hn, b, GODF[k], 44, legato=.95, vib=True)
    for i, bar in enumerate(range(q_g, q_r)):
        b = bar * 4; k = (i + 4) % 8
        segs(b, DAYS4_HARM[k], hymn_bed(padp, oohs, harp, cb, 1.0))
        mel(vln, b, DAYS4[k], 54, legato=.95, vib=True); gl.add(b, note(DAYS4[k][0][0]) + 12, 1.5, 30)
    rest = n - 1 - q_r
    ks = list(range(8)) + [None] * max(0, rest - 8) if rest >= 8 else last_bars(rest, list(range(8)))
    for i, k in enumerate(ks):
        b = (q_r + i) * 4
        segs(b, [("F", 4)] if k is None else TENDER_HARM[k], hymn_bed(padp, oohs, harp, cb, .95))
        if k is None: continue
        mel(vln, b, TENDER[k], 50, legato=.98, vib=True)
        if i >= 4: mel(fl, b, TENDER[k], 42, legato=.95, vib=True, shift=12)
    fe = (n - 1) * 4; ps = chord("F")
    vln.chord(fe, [note("A5"), note("C6"), note("F6")], 4, 50, strum=.04); fl.add(fe, "F6", 4, 50)
    oohs.chord(fe, [ps[1] + 12, ps[2] + 12, ps[3] + 12], 4, 42)
    gliss(harp, fe, [note(p) for p in ("F2", "C3", "F3", "A3", "C4", "F4", "A4", "C5", "F5")], .07, 46, 3.5)
    glints(gl, fe + .3, ["F6", "A6", "C7", "F7"], .28, 40, 3); tri.add(fe, TRIANGLE, 3, 42)
    cb.add(fe, "F2", 4, 42)
    return s


S.MUSIC = {"deep_dark": cue_deep_dark, "first_light": cue_first_light, "sky_day": cue_sky_day,
           "land_grows": cue_land_grows, "sun_moon_stars": cue_sun_moon_stars, "fish_birds": cue_fish_birds,
           "animals_parade": cue_animals_parade, "adam_breath": cue_adam_breath, "naming_game": cue_naming_game,
           "eve_friend": cue_eve_friend, "very_good_rest": cue_very_good_rest}
S.VAMP = {"deep_dark": ("Dm", "hush"), "first_light": ("F", "choir"), "sky_day": ("F", "bed"),
          "land_grows": ("F", "bed"), "sun_moon_stars": ("F", "hush"), "fish_birds": ("F", "bed"),
          "animals_parade": ("F", "bed"), "adam_breath": ("F", "choir"), "naming_game": ("F", "bed"),
          "eve_friend": ("F", "choir"), "very_good_rest": ("F", "choir")}
S.METER = {"sky_day": "3/4", "land_grows": "3/4", "fish_birds": "3/4"}
S.KEYS = {k: "F major" for k in S.MUSIC}
S.KEYS["deep_dark"] = "D minor (ends on Csus)"
S.CUE_NOTES = {k: " ".join(l.strip() for l in (f.__doc__ or k).strip().split("\n")) for k, f in S.MUSIC.items()}
S.CUE_LUFS = {"deep_dark": -21.0, "adam_breath": -20.6, "eve_friend": -20.6, "very_good_rest": -19.8,
              "animals_parade": -20.0}
S.HIT_SFX = set()
S.HIT_FX = set()
S.NO_SWELL = set()
S.AFTER_LINE = {}
S.END_SWELL = {"very_good_rest"}
S.DIPS = {"first_light": [("cr_04", -2.0)], "adam_breath": [("cr_17", -2.0)], "very_good_rest": [("cr_32", -2.5)]}
S.HIT_ROWS_SFX = {"heaven_chime", "wind_gust", "star_twinkle", "waves_wash", "lion_purr", "horse_neigh", "eagle_cry",
                  "hippo_yawn", "sparkle_up", "breath_whoosh", "cow_moo", "camel_grunt"}
S.HIT_ROWS_FX = {"golden_rays", "sparkle", "heaven_rays"}


# =============================================================================================== sound effects
def sfx_breath_whoosh(ctx):
    """the breath of life: a soft, warm breath (band noise 300-3000 Hz swelling in 0.6 s and fading) with a rising
    shimmer of high sine partials F6 -> C7 -> F7 and a faint chime at the end; gentle, never windy; 2.2 s"""
    secs = 2.2; n = int(secs * SR); t = np.arange(n) / SR
    env = np.clip(t / .6, 0, 1) ** 1.4 * np.clip((secs - t) / 1.4, 0, 1)
    br = me.bp(me.noise(n), 300, 3000) * env * (1 + .25 * me.smooth_rand(n, 4)) * .5
    sh = np.zeros(n)
    for i, p in enumerate(("F6", "C7", "F7")):
        f = S.note_hz(p); e = np.clip((t - .3 - .25 * i) / .4, 0, 1) * np.exp(-np.maximum(0, t - .9 - .25 * i) / .5)
        sh += np.sin(2 * np.pi * f * t + me.RNG.uniform(0, 6)) * e * (.08 - .015 * i)
    me.place(sh, me.partials(1.0, S.note_hz("A7"), [1, 2.76], [1, .3], [.5, .2], strike=.02) * .12, 1.4)
    return me.fit(me.room(br + sh, "hall", .35), secs, fade_in=.02, fade_out=.6)


S.SFX = {k: J.S.SFX[k] for k in ("birds_morning", "sheep_baa", "heaven_chime", "wind_gust", "star_twinkle",
                                  "waves_wash", "lion_purr", "horse_neigh", "eagle_cry", "hippo_yawn", "sparkle_up",
                                  "cow_moo", "camel_grunt")}
S.SFX["breath_whoosh"] = sfx_breath_whoosh
S.SFX_SEED = {}
S.SFX_SHAPE = {}
S.SFX_GAIN = {k: v for k, v in J.S.SFX_GAIN.items() if k in S.SFX}
S.SFX_GAIN["breath_whoosh"] = -12
S.SFX_NOTES = {k: " ".join(l.strip() for l in (f.__doc__ or k).strip().split("\n")) for k, f in S.SFX.items()}
S.LOOP_SECS = {}
S.LOOP_STOP_CUE = {}


def fix_rule():
    p = f"{S.MUSIC_DIR}/cues.json"
    if not os.path.exists(p): return
    d = json.load(open(p)); d["rule"] = d["rule"].replace("music_saul.py", "music_creation.py")
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-music", action="store_true"); ap.add_argument("--skip-sfx", action="store_true")
    ap.add_argument("--skip-preview", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--stems", action="store_true", help="print per-stem levels while rendering")
    ap.add_argument("--tmp", default=os.path.join(os.environ.get("CR_MUSIC_WORK", "/tmp/music_pj"), "creation"))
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
    prev = None if a.skip_preview else J.build_preview(tl)
    S.update_doc(tl, cues, sfx, prev)
