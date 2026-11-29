#!/usr/bin/env python3
"""Original score and sound effects for "Peter and Jesus" (story pack `peter`; docs/peter/CONTRACT.md section 7,
docs/peter/DESIGN.md section 5, docs/peter/MUSIC.md).

The build machinery (cue spans from the timeline, loop sections, loudness, cues.json / mix.json, preview mix, the
MUSIC.md tables) is tools/story/music_lastsupper.py, run here in this module's namespace with its pack id patched
(asserted; music_lastsupper.py is never edited), exactly as pipeline/pe_*.py run their Blender counterparts. This file
holds only this pack's cues, effects and tables, on the shared engine tools/story/music_kit.py.

The band: the lake shore of Real Miracles (harp, nylon guitar, flute, strings, soft hand drums) and the shared JESUS
theme (music_miracles.JESUS). One melody per face of the story:
  * the JESUS theme (imported): the call, the rock, the beach, the finale;
  * the NETS motif (new, original): a rocking 6/8 figure on guitar + pizz, the boat and the fishing (dawn, big catch,
    morning again);
  * the TEARS line: the Jesus theme bars 1-2 in B minor on a lone cello (the rooster), answered by the flute in D at
    "Do you love Me?".
Every melody is original; nothing is taken from any film.

Usage: python3 tools/story/music_peter.py [--skip-music] [--skip-sfx] [--skip-preview] [--only a,b] [--tmp DIR]
Scratch: $PE_WORK/music (default /tmp/peter_work/music). Rerun after the voices re-time the timeline (M3).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LS_PATH = os.path.join(HERE, "music_lastsupper.py")
PATCHES = [
    ('SID = "lastsupper"', 'SID = "peter"', 1),
    ('TMP_PREFIX = "music_lastsupper_"', 'TMP_PREFIX = "music_peter_"', 1),
    ('if __name__ == "__main__":\n    ap = argparse.ArgumentParser()', 'def _main():\n    ap = argparse.ArgumentParser()', 1),
    ('ap.add_argument("--tmp", default=f"/tmp/{SID}_music"',
     'ap.add_argument("--tmp", default=os.path.join(os.environ.get("PE_WORK", "/tmp/peter_work"), "music")', 1),
]
_src = open(LS_PATH, encoding="utf-8").read()
for _old, _new, _n in PATCHES:
    _got = _src.count(_old)
    assert _got and (_n is None or _got == _n), f"music_lastsupper.py changed: {_old!r} found {_got}x"
    _src = _src.replace(_old, _new)
_keep = {k: globals().get(k) for k in ("__file__", "__doc__")}
exec(compile(_src, LS_PATH, "exec"), globals())
globals().update(_keep)

import music_miracles as mm                                                # noqa: E402  (lake sfx)

# =============================================================================================== themes
NETS = {   # the NETS motif: 6/8 (beats = eighths x 0.5), rocking like a boat; D major
    1: [("D4", .75), ("F#4", .25), ("A4", .5), ("B4", .75), ("A4", .25), ("F#4", .5)],
    2: [("E4", .75), ("G4", .25), ("B4", .5), ("A4", 1.5)],
    3: [("D4", .75), ("F#4", .25), ("A4", .5), ("D5", .75), ("C#5", .25), ("B4", .5)],
    4: [("A4", .75), ("G4", .25), ("E4", .5), ("D4", 1.5)],
}
NETS_HARM = {1: [("D", 3)], 2: [("Em", 1.5), ("A", 1.5)], 3: [("D", 1.5), ("Bm", 1.5)], 4: [("A", 1.5), ("D", 1.5)]}
BM_HARM = ["Bm", "G", "Em", "F#"]
LAKE_KIT = {"D": (LO_CONGA, 70), "t": (MUTE_CONGA, 42), "k": (OPEN_CONGA, 30), "s": (SHAKER, 26)}
CH.update({"F#": ["F#2", "C#3", "F#3", "A#3"], "Bm7": ["B2", "F#3", "A3", "D4"]})


def nets(bars, shift=0, scale=1.0, stacc=False):
    out = []
    for k in bars:
        out += [(nm(note(p) + shift) + ("." if stacc else ""), d * scale) for p, d in NETS[k]]
    return out


def bed(s, prog, beats_per_chord, vel=40, strings=True, harp=True, bass=True, lp=3000, harp_vel=40, step=.5):
    """Held strings + harp arpeggio + contrabass over a repeating chord list until the cue's last bar, then the tonic."""
    total = s.bars * s.bpb
    padp = P(s, "strings", SLOW_STR, -6, .5, lp=lp) if strings else None
    hp = P(s, "harp", HARP, -7, .45) if harp else None
    cb = P(s, "contrabass", CBASS, -12, .35, lp=900) if bass else None
    b, k = 0.0, 0
    while b < total - 1e-6:
        name = prog[k % len(prog)]; d = min(beats_per_chord, total - b)
        if padp: pad(padp, b, name, d, vel, (66, 88))
        if cb: cb.add(b, low(chord(name)[0]), d, vel - 4)
        if hp: harp_arp(hp, b, name, d, harp_vel, step=step)
        b += d; k += 1
    return padp, hp, cb


def lead(s, program, notes, vel=64, b0=0.0, gain=-5, vib=True, lp=None):
    p = P(s, "lead", program, gain, .45, **({"lp": lp} if lp else {}))
    total = s.bars * s.bpb; out, t = [], b0
    for n_, d in notes:
        if t + d > total - .5: break
        out.append((n_, d)); t += d
    mel(p, b0, out, vel, legato=.96, vib=vib)
    return p


def drums(s, pat, step, kit=LAKE_KIT, scale=1.0, until=None):
    dr = P(s, "hand drums", DRUMS, -11, .2, lp=3200)
    total = s.bars * s.bpb if until is None else until
    L = len(pat) * step; b = 0.0
    while b < total - 1e-6:
        groove(dr, b, pat, step, kit, scale, until=total); b += L
    return dr


# =============================================================================================== cues
def cue_dawn_lake(c):
    """Dawn on the lake: soft held D with a lapping guitar figure (the NETS motif, slow), a breathy flute high above;
    tired and gentle (no fish)."""
    s = Score(c, 66, 3)
    bed(s, ["D", "Gadd9", "D", "A"], 3, 34, harp=False)
    g = P(s, "guitar", NYLON, -5, .35, human=.006)
    total = s.bars * 3; b = 0
    while b < total - 3:
        mel(g, b, nets([1, 2], scale=1.0), 52, legato=.9); b += 6
    lead(s, FLUTE, [(None, 6)] + jesus([1, 2], scale=.75), 46, gain=-9)
    return s


def cue_teacher(c):
    """Jesus arrives: the JESUS theme on flute over harp and strings, a light hand drum, warm D."""
    s = Score(c, 84, 4)
    bed(s, ["D", "A", "G", "D"], 4, 40)
    lead(s, FLUTE, jesus([1, 2, 3, 4]), 64)
    drums(s, "D..t..k.D..t.sk.", .25, scale=.7)
    return s


def cue_deep_water(c):
    """"Out into the deep": questioning held chords (Bm, G, Em, A), clarinet asks the first bar of the theme, then the
    strings lift to D on Peter's "if You say so"."""
    s = Score(c, 72, 4)
    bed(s, ["Bm", "G", "Em", "A", "D"], 4, 38)
    lead(s, CLARINET, [(None, 4)] + jesus([1]) + [(None, 4)] + jesus([1, 2]), 56, gain=-7)
    return s


def cue_big_catch(c):
    """The nets fill: the NETS motif fast and bouncing on pizz + guitar, xylophone splashes, shaker and congas, rising
    a tone each pass (D, E)."""
    s = Score(c, 132, 3)
    total = s.bars * 3
    pz = P(s, "pizz", PIZZ, -3, .25); g = P(s, "guitar", NYLON, -4, .3); xy = P(s, "xylophone", XYLO, -12, .3)
    b, shift = 0.0, 0
    while b < total - 1:
        mel(pz, b, nets([1, 2, 3, 4], shift=shift, stacc=True), 64)
        mel(g, b, nets([1, 2, 3, 4], shift=shift - 12), 54, legato=.8)
        for k in range(4): xy.add(b + k * 3 + 1.5, note("D6") + shift, .3, 44)
        b += 12; shift = 2 if shift == 0 else 0
    bed(s, ["D", "Em", "D", "A"], 3, 36, harp=False)
    drums(s, "D.tkD.tks.", .3, scale=.9)
    return s


def cue_follow_me(c):
    """"From now on you'll catch people": tender JESUS theme on strings and harp, the flute takes the second phrase;
    a warm, glowing close in D."""
    s = Score(c, 64, 4)
    bed(s, ["D", "A", "Bm", "G", "Em", "A7", "D"], 4, 42)
    lead(s, STRINGS, jesus([1, 2, 3, 4]), 50, gain=-9)
    lead(s, FLUTE, [(None, 16)] + jesus([5, 6, 7, 8]), 60, gain=-6)
    return s


def cue_night_wind(c):
    """Night wind on the lake: low tremolo strings in B minor, timpani rolls on each swell, a ghostly glass-harp
    (celesta) slide when the figure walks on the water; turns to a held D when Jesus says "It's Me"."""
    s = Score(c, 76, 4)
    total = s.bars * 4
    tr = P(s, "tremolo strings", TREM_STR, -6, .4, lp=2400)
    cb = P(s, "contrabass", CBASS, -11, .35, lp=800)
    tp = P(s, "timpani", TIMPANI, -10, .4)
    cel = P(s, "celesta", CELESTA, -16, .6)
    half = total * .55
    b, k = 0.0, 0
    while b < half - 1e-6:
        name = BM_HARM[k % 4]; d = min(4, half - b)
        tr.chord(b, chord(name)[1:], d + .2, 52); tr.ramp(b, b + d, 11, 60, 100, .7)
        cb.add(b, low(chord(name)[0]), d, 50); roll(tp, b + d - 1.5, b + d, note("B2") if k % 2 == 0 else note("F#2"), 30, 70)
        b += d; k += 1
    for j, p_ in enumerate(["B5", "D6", "F#6", "B6"]): cel.add(total * .3 + j * .5, p_, 2.0, 40)
    bed_s = int(half // 4 * 4)
    padp = P(s, "warm strings", SLOW_STR, -7, .5, lp=3000); hp = P(s, "harp", HARP, -8, .45)
    b = bed_s
    for name in ["D", "G", "D", "A", "D", "D"]:
        if b >= total - 1e-6: break
        d = min(4, total - b); pad(padp, b, name, d, 40, (70, 86)); harp_arp(hp, b, name, d, 38); b += d
    return s


def cue_sinking(c):
    """Walking, then sinking: a hopeful rising harp + flute (bars 1-2 of the theme, bright), the floor drops out (low
    cluster, timpani), then the strings swell up and land on D as Jesus lifts him."""
    s = Score(c, 80, 4)
    total = s.bars * 4
    third = int(total / 3 // 2 * 2) or 2
    hp = P(s, "harp", HARP, -6, .45); fl = P(s, "flute", FLUTE, -6, .45)
    padp = P(s, "strings", SLOW_STR, -6, .5, lp=3200); cb = P(s, "contrabass", CBASS, -11, .35, lp=900)
    tp = P(s, "timpani", TIMPANI, -10, .4); vc = P(s, "cellos", CELLO, -8, .4, lp=2500)
    harp_arp(hp, 0, "D", third, 46); mel(fl, 0, jesus([1, 2], scale=third / 8.0), 60, vib=True)
    pad(padp, 0, "D", third, 40)
    vc.chord(third, [note("B1"), note("C2"), note("F2")], 2.5, 60); roll(tp, third, third + 2, note("C2"), 40, 85)
    b = third + 2
    for name in ["Bm", "G", "A", "D", "D"]:
        if b >= total - 1e-6: break
        d = min(4, total - b); pad(padp, b, name, d, 46, (70, 100)); cb.add(b, low(chord(name)[0]), d, 44)
        harp_arp(hp, b, name, d, 40); b += d
    return s


def cue_the_rock(c):
    """By the big rock: steady and sure. The JESUS theme on horn over a firm walking bass and hand drum, the choir
    answers on "You are the Christ"; the last bars go quiet and minor-tinged under the rooster warning."""
    s = Score(c, 78, 4)
    total = s.bars * 4
    bed(s, ["D", "G", "A", "D", "Bm", "G", "Em", "A"], 4, 42)
    lead(s, HORN, jesus([1, 2, 3, 4, 5, 6, 7, 8]), 58, gain=-7)
    ch = P(s, "oohs", OOHS, -14, .6, lp=4000)
    for b in range(8, int(total) - 4, 8): ch.chord(b, [note("A4"), note("D5"), note("F#5")], 4, 40)
    drums(s, "D...t...D.k.t...", .25, scale=.6, until=total * .7)
    return s


def cue_courtyard(c):
    """Night courtyard: a low cello pedal on B with a soft pulse, a crackle-quiet bed; tension without fear; each "no"
    is not underscored (the music thins)."""
    s = Score(c, 60, 4)
    total = s.bars * 4
    vc = P(s, "cello pedal", CELLO, -8, .4, lp=2000); padp = P(s, "dark strings", SLOW_STR, -9, .5, lp=1800)
    pz = P(s, "pizz pulse", PIZZ, -10, .25)
    for b in range(0, int(total), 4):
        vc.add(b, "B1", 4.2, 48); pad(padp, b, ["Bm", "Em", "Bm", "F#"][(b // 4) % 4], 4, 30, (50, 70))
        pz.add(b, "B2", .3, 40); pz.add(b + 2, "F#2", .3, 34)
    return s


def cue_rooster_tears(c):
    """After the rooster: the TEARS line, the Jesus theme bars 1-2 in B minor on a lone cello over very soft strings;
    then, for "on the third day", a single harp rising to a hopeful held D."""
    s = Score(c, 54, 4)
    total = s.bars * 4
    vc = P(s, "cello (tears)", CELLO, -5, .45, lp=3000, human=.008)
    padp = P(s, "soft strings", SLOW_STR, -8, .5, lp=2400); hp = P(s, "harp", HARP, -7, .45)
    tears = [(nm(note(p) - 3 - 12 if p[0] != "F" else note(p) - 4 - 12), d) for p, d in JESUS[1] + JESUS[2]]
    two = total * .65
    mel(vc, 0, [(n_, d * max(1.0, two / 8.0) * .9) for n_, d in tears], 56, legato=.98, vib=True)
    b = 0.0
    for name in ["Bm", "Em", "G", "F#"]:
        if b >= two: break
        d = min(two / 4, total - b); pad(padp, b, name, d, 32, (50, 72)); b += d
    run(hp, two, ["D4", "F#4", "A4", "D5", "F#5", "A5"], .5, 40, 3.0)
    pad(padp, two, "D", total - two, 36, (60, 84))
    return s


def cue_morning_again(c):
    """Dawn again, the same lake: the NETS motif returns gently, then brightens into a run when John shouts "It's the
    Lord!", and the JESUS theme blooms on flute for the breakfast fire."""
    s = Score(c, 92, 3)
    total = s.bars * 3
    bed(s, ["D", "Gadd9", "D", "A", "D", "G", "A", "D"], 3, 38)
    g = P(s, "guitar", NYLON, -5, .35)
    half = total * .45; b = 0.0
    while b < half - 1:
        mel(g, b, nets([1, 2, 3, 4]), 54, legato=.9); b += 12
    lead(s, FLUTE, jesus([1, 2, 3, 4], scale=.75), 62, b0=int(half // 3 * 3))
    drums(s, "D.tks.", .5, scale=.6)
    return s


def cue_do_you_love_me(c):
    """"Do you love Me?": the most tender cue. Solo flute sings the JESUS theme slowly in D, answering the cello of
    the rooster; harp and strings; it brightens on "Follow Me!"."""
    s = Score(c, 58, 4)
    bed(s, ["D", "Bm", "G", "A", "D", "G", "Em", "A7", "D"], 4, 36, harp_vel=36)
    lead(s, FLUTE, jesus([1, 2, 3, 4, 5, 6, 7, 8], scale=1.0), 58, gain=-6)
    return s


def cue_finale(c):
    """Love is bigger: the JESUS theme in full on flute + violins with the NETS motif on guitar under it, hand drums,
    choir 'ah' on the last phrase, a bright held D, harp roll."""
    s = Score(c, 88, 4)
    total = s.bars * 4
    bed(s, ["D", "A", "Bm", "G", "D", "G", "Em", "A7"], 4, 46)
    lead(s, FLUTE, jesus([1, 2, 3, 4, 5, 6, 7, 8]), 68, gain=-4)
    vl = P(s, "violins", STRINGS, -11, .5, lp=4500); mel(vl, 0, jesus([1, 2, 3, 4, 5, 6, 7, 8], shift=-12)[:-1], 40)
    g = P(s, "guitar", NYLON, -7, .3); b = 0.0
    while b < total - 4:
        mel(g, b, nets([1, 2, 3, 4], scale=4 / 3), 44, legato=.85); b += 16
    ch = P(s, "choir", CHOIR, -12, .6, lp=4500); ch.chord(max(0, total - 8), [note("D4"), note("A4"), note("F#5")], 7.5, 44)
    drums(s, "D..tD.k.D..tD.ks", .25, scale=.8, until=total - 2)
    return s


MUSIC = {"dawn_lake": cue_dawn_lake, "teacher": cue_teacher, "deep_water": cue_deep_water, "big_catch": cue_big_catch,
         "follow_me": cue_follow_me, "night_wind": cue_night_wind, "sinking": cue_sinking, "the_rock": cue_the_rock,
         "courtyard": cue_courtyard, "rooster_tears": cue_rooster_tears, "morning_again": cue_morning_again,
         "do_you_love_me": cue_do_you_love_me, "finale": cue_finale}
VAMP = {"dawn_lake": ("D", "hush"), "teacher": ("D", "bed"), "deep_water": ("D", "hush"), "big_catch": ("D", "march"),
        "follow_me": ("D", "bed"), "night_wind": ("D", "hush"), "sinking": ("D", "hush"), "the_rock": ("D", "bed"),
        "courtyard": ("Bm", "hush"), "rooster_tears": ("D", "hush"), "morning_again": ("D", "tiptoe"),
        "do_you_love_me": ("D", "hush"), "finale": ("D", "choir")}
KEYS = {"dawn_lake": "D (6/8 feel)", "teacher": "D major", "deep_water": "B minor -> D", "big_catch": "D / E (fast 3/4)",
        "follow_me": "D major", "night_wind": "B minor -> D", "sinking": "D -> cluster -> D", "the_rock": "D major",
        "courtyard": "B minor pedal", "rooster_tears": "B minor -> D", "morning_again": "D major",
        "do_you_love_me": "D major", "finale": "D major"}
CUE_NOTES = {k: (v.__doc__ or "").strip().replace("\n", " ") for k, v in MUSIC.items()}
CUE_LUFS = {"courtyard": -21.0, "rooster_tears": -21.0, "do_you_love_me": -20.9, "big_catch": -19.7, "finale": -19.8}
DIPS = {}
HIT_SFX = {"rooster"}
HIT_FX = set()
NO_SWELL = set()
AFTER_LINE = {}
END_SWELL = {"finale"}


# =============================================================================================== sfx
def sfx_splash_big(ctx):
    """A big comic splash: a burst of band-passed noise, a low plop, bubbles and drips; 1.4 s."""
    secs = 1.4; n = int(secs * SR); y = np.zeros(n)
    k = int(.5 * SR); tt = np.arange(k) / SR
    place_(y, me.bp(noise(k), 400, 5000) * np.exp(-tt / .12) * np.minimum(1, tt / .004), 0.0)
    place_(y, np.sin(2 * np.pi * (90 + 120 * np.exp(-tt / .03)) * tt) * np.exp(-tt / .1) * .8, 0.0)
    for _ in range(14): place_(y, bubble(R().uniform(500, 1400), .1, .6, R().uniform(.1, .3)), R().uniform(.1, 1.0))
    return me.fit(me.room(y, "room", .2), secs, fade_out=.3)


def sfx_gust(ctx):
    """One gust of wind: low-passed noise swelling and falling, a whistle on top; 2.2 s."""
    secs = 2.2; n = int(secs * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / secs, 0, 1)) ** 1.5
    y = me.bp(noise(n), 200, 1600) * env
    y += np.sin(2 * np.pi * np.cumsum(700 + 250 * env) / SR) * env * .08
    return me.fit(me.room(y, "hall", .25), secs, fade_out=.4)


def sfx_net_creak(ctx):
    """The wet net hauled in: rope creaks (the Miracles rope creak) and drips; 1.6 s."""
    y = mm.sfx_rope_creak(ctx)
    return y


def sfx_fire_crackle(ctx):
    """Seamless 8 s small fire (wrap-folded): soft roar of low noise, random crackles and pops."""
    secs = 8.0; tot = secs + WRAP; n = int(tot * SR)
    y = me.lp(noise(n), 700) * .08
    for _ in range(140):
        k = int(R().uniform(.004, .02) * SR)
        place_(y, me.bp(noise(k), 1500, 7000) * me.env_exp(k, .003) * R().uniform(.1, .6), R().uniform(0, tot - .03))
    return make_loop(me.room(y, "room", .1)[:n], secs)


def sfx_rooster(ctx):
    """A comic rooster crow "cock-a-doodle-doo": four voiced syllables (formant voice), the last long and falling;
    1.7 s, bright, not shrill."""
    secs = 1.7; n = int(secs * SR); y = np.zeros(n)
    at = 0.0
    for d, f0, f1, v in ((.14, 620, 700, "o"), (.12, 700, 760, "a"), (.16, 760, 820, "u"), (.75, 900, 640, "u")):
        m = int(d * SR); tt = np.arange(m) / SR
        f = np.interp(tt, [0, d * .3, d], [f0, f1, f1 * .92]) * (1 + .03 * np.sin(2 * np.pi * 9 * tt))
        x = me.voice(d, f, [(0, "a"), (1, v)], 1.45, breath=.35, jitter=.03, vib=(8, .02),
                     amp_env=np.minimum(1, tt / .015) * np.minimum(1, (d - tt) / .05))
        place_(y, x / (np.std(x) + 1e-9) * (.8 if d < .5 else 1.0), at); at += d + .02
    return me.fit(me.room(y, "room", .2), secs, fade_out=.2)


LOOP_SECS = {"fire_crackle": 8.0, "wind_loop": 10.0}        # whole-file seamless loops
LOOP_STOP_CUE = {"wind_loop": "the_rock", "fire_crackle": "morning_again"}
SFX = {"lake_lap": mm.sfx_lake_lap, "crowd_murmur": mm.sfx_crowd_murmur, "wind_loop": mm.sfx_wind_loop,
       "wind_stop": mm.sfx_wind_stop, "splash_big": sfx_splash_big, "gust": sfx_gust, "net_creak": sfx_net_creak,
       "fire_crackle": sfx_fire_crackle, "rooster": sfx_rooster}
SFX_SEED = {}
SFX_GAIN = {"lake_lap": -20, "crowd_murmur": -20, "wind_loop": -19, "wind_stop": -16, "splash_big": -12, "gust": -15,
            "net_creak": -15, "fire_crackle": -21, "rooster": -10}
SFX_SHAPE = {}
SFX_NOTES = {k: (v.__doc__ or "").strip().replace("\n", " ") for k, v in SFX.items()}
HIT_ROWS_SFX = {"rooster", "splash_big"}
HIT_ROWS_FX = {"golden_rays", "heart_glow"}

if __name__ == "__main__":
    _main()
