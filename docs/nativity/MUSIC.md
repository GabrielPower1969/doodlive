# The First Christmas — music and sound effects

Script: `tools/story/music_nativity.py` (runs `music_saul.py` as a module, like `music_zacchaeus.py`; the shared
engine `music_kit.py`, the loop sections, loudness, the `cues.json` / `mix.json` formats and the preview mix are
Saul's, the cues and effects are all new). Re-run after any re-time of the timeline:
`python3 tools/story/music_nativity.py` (about 3 minutes; scratch in `/tmp/nativity_music`, removed at exit), or
`--skip-music --skip-sfx` for the preview mix and this page only. Sections inside a cue follow the line ids
(`nt_xx`), the shepherd's `kneel` and the `choir_glory` / `gift_chime` effects, so a re-time moves them.

## Origin and licence

- **Every melody is original**, written for this pack on 2026-12-02. None quotes or paraphrases an existing carol,
  hymn or lullaby (not *Silent Night*, *Away in a Manger*, *Hark! the Herald Angels Sing*, *O Come, All Ye Faithful*,
  *Joy to the World*, *The First Noel*, *Angels We Have Heard on High*, *O Little Town of Bethlehem*,
  *We Three Kings*, *What Child Is This*, *O Holy Night*, *Once in Royal David's City*, *Carol of the Bells*,
  *Twinkle, Twinkle* or Brahms' *Lullaby*), and nothing comes from any film; the reference viewing lent mood only
  (R6).
- Checked by scale degree against those openings, and three first drafts were rewritten (2026-12-02): GLORIA and PIPE
  opened 5-1-2-3 (the opening of *Away in a Manger*, Murray tune) and MORNING ran 8-7 · 6-5 in a long-short rhythm
  (*Joy to the World*); a 3-2-3-5 alternative was dropped (*Angels We Have Heard on High*, verse). Also avoided on
  purpose: 5-1-1-7-1 (*Hark!*), 5-6-5-3 (*Silent Night*), 1-1-5-1-2 (*O Come*), 3-2-1-2-3 (*The First Noel*), a
  falling melisma on "Gloria", a stepwise four-note minor ostinato (*Carol of the Bells*), a minor tune in 3 for the
  wise man (*We Three Kings*: `star_road` is in 4/4 and carries this pack's own STAR motif), 1-1-5-5-6-6-5.
- **Engine and licence (R7)**: our own engine only. The script writes MIDI and renders it with FluidSynth through the
  macOS `gs_instruments.dls` bank, as every DoodLive pack does, with our own synthetic convolution hall. The sound
  effects are synthesised in numpy (sines, noise, formant voices); `gift_chime` and `choir_glory` also play a few
  notes of the same DLS bank (celesta, glockenspiel, choir "aah"). No samples, loops or recordings from anyone else.

## Themes

| Theme | Key / meter | Notes (scale degrees) | Where |
|---|---|---|---|
| **STAR** | G major, 3/4, 8 bars | D-B · C-E-D · B-A-G · A ‖ D-B · C-E-G · F#-E-D-A · G (5-3 · 4-6-5 · 3-2-1 · 2 ‖ 5-3 · 4-6-8 · 7-6-5-2 · 1), on G · Am-D · Em-C · D ‖ G · C · D7 · G. A falling third and a small turn up, like a star blinking. **STAR44** = its opening stretched into 4/4: D-B-C · E-D. | the whole lullaby in `holy_night` (celesta = the music box); its ending on cello in D for Joseph's promise (`dream`); STAR44 in D at Mary's "Yes" (`annunciation`) and for Mary's heart (`hurry_joy`); a first hint in G when the stable is found (`no_room`); in E minor on the star road, home in G when the star stops (`star_road`); its second phrase for the gifts (`gifts`); as much as fits, always ending on its last bar, in the carol-like `christmas_finale` |
| **GLORIA** | D major, 4/4, 8 bars | A-F#'-G-A · B-A-F# · G-F#-E-C# · E ‖ A-F#'-G-A · D'-B-A · G-F#-E-C# · D (5-3'-4-5 · 6-5-3 · …). The first four bars are the angel's call: a leap of a sixth, then up to the top. | the call greets Mary (`annunciation`, flute) and glows in Joseph's dream (`dream`, in 3/4 on celesta); the whole tune with the wordless choir is the angels' song over the field (`gloria`) |
| **PIPE** | D mixolydian, 6/8, 8 bars | D-F#-A-G-E · F#-D-E-C · D-B-G-A-C · A ‖ D-F#-A-B-A · G-E-C-D · E-C-A-C · D. The C natural gives it a country sound. | the shepherd's pipe (recorder) over an open-fifth drone in `field_night` |
| **MORNING** | G major, 6/8, 4 bars | G-B-D-G-A · G-E-D-B · C-A-C-E-D · B-A-F#-G | `nazareth_morning` |
| **ROAD** + ostinato | D major, 4/4, 4 bars | D-E-F#-E-D-B · A-B-D · E-F#-G-F#-E-C# · D over harp eighths (root-fifth-third-fifth), pizzicato and soft wood-block hooves | `journey`; the same ostinato in E minor carries STAR on the star road |
| **HURRY** | D major, 4/4 | running staccato eighths (D-F#-A-F#-G-E-C#-E · D-F#-A-D'-A) | the shepherd's run in `hurry_joy` |

Palette: celesta (the music box), harp, soft strings, flute, recorder (the pipe), clarinet and cello for the night
voices, a wordless choir for the angels, pizzicato and soft wood blocks for walking feet, glockenspiel and a triangle
for the brightest moments. No drum kit, no brass, no low rumble; nothing dark lasts more than a bar (R8).

## Cues

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `nazareth_morning` | 0.00 | 20.26 | 20.54 | 45.27 | 24.76–29.26 (2 bars on G) | G major | 9 × 159.9 (6/8) | -20.0 / -24.5 | -5.6 | MORNING tune (6/8) on flute over rocking harp, pizz and strings; celesta glints, then doubles the tune. |
| `annunciation` | 20.26 | 31.56 | 34.41 | 69.13 | 38.57–45.59 (2 bars on D) | D major | 9 × 68.4 (4/4) | -20.0 / -24.5 | -4.5 | Shimmer + harp glissando for the angel; his call (GLORIA bars 1-4) on flute; a pizz heartbeat when Mary is startled, calm harp; STAR motif in D at her yes; harp rises as he flies. |
| `dream` | 51.82 | 26.85 | 26.85 | 53.22 | 32.82–38.78 (2 bars on D) | B minor -> D major | 9 × 60.3 (3/4) | -20.8 / -25.3 | -6.6 | Night: low clarinet sighs (Bm G Em F#); the angel's call on celesta with high tremolo; Joseph's promise = STAR theme's end in D on cello. |
| `journey` | 78.67 | 26.82 | 27.48 | 51.67 | 31.29–35.76 (2 bars on D) | D major | 12 × 107.4 (4/4) | -19.9 / -24.4 | -3.7 | ROAD tune on recorder / flute + celesta / violins over the travelling ostinato (harp eighths, pizz) and soft wood-block hooves. |
| `no_room` | 105.49 | 13.21 | 13.21 | 42.13 | 19.82–26.42 (2 bars on G) | E minor -> G major | 4 × 72.7 (4/4) | -20.6 / -25.1 | -6.1 | Solo cello sighs in E minor (Em Am B); at 'Here's a stable' warm G major and the STAR motif on celesta. |
| `holy_night` | 118.70 | 19.64 | 20.93 | 43.96 | 24.00–28.37 (2 bars on G) | G major | 9 × 82.5 (3/4) | -20.8 / -25.3 | -5.1 | The lullaby: STAR theme whole on celesta (music box), rocking harp, hushed strings; flute an octave down on the second phrase; glockenspiel twinkles. |
| `field_night` | 138.34 | 11.78 | 13.23 | 33.13 | 16.49–21.20 (2 bars on D5th) | D mixolydian (drone) | 5 × 152.8 (6/8) | -20.6 / -25.1 | -9.3 | Open-fifth drone (strings, cello, bass), the PIPE tune on recorder, harp fifths and ninths, far celesta stars. |
| `gloria` | 150.12 | 31.98 | 32.33 | 59.08 | 36.90–41.82 (2 bars on D) | D major | 13 × 97.6 (4/4) | -19.5 / -24.0 | -4.5 | Burst of light (tremolo, harp glissando, sparkles), GLORIA softly on flute under the news; from `choir_glory` the whole tune on violins + flute with the wordless choir, glockenspiel, triangle. |
| `hurry_joy` | 182.10 | 17.17 | 17.92 | 42.56 | 22.89–28.62 (3 bars on D) | D major | 9 × 125.8 (4/4) | -19.8 / -24.3 | -4.1 | HURRY: staccato flute, pizz eighths, wood-block trot, tambourine; hushed harp + celesta at 'It's true!'; STAR motif in D, tender, for Mary. |
| `star_road` | 199.27 | 12.71 | 15.56 | 40.63 | 17.79–22.88 (2 bars on G) | E minor -> G major | 5 × 94.4 (4/4) | -20.3 / -24.8 | -6.7 | Road ostinato in E minor, STAR motif in minor on celesta answered by clarinet; harp glissando and STAR home in G major when the star stops. |
| `gifts` | 211.98 | 7.45 | 9.49 | 29.82 | 12.42–17.38 (2 bars on G) | G major | 3 × 72.5 (3/4) | -20.0 / -24.5 | -6.7 | Celesta + glockenspiel arpeggio after `gift_chime`; STAR theme's second phrase on flute and violins, reverent. |
| `christmas_finale` | 219.43 | 12.89 | 13.30 | 37.49 | 18.41–23.94 (3 bars on G) | G major | 7 × 97.8 (3/4) | -19.5 / -24.0 | -3.3 | Carol-like: the STAR theme on violins + flute with the choir humming, rocking harp; held G with harp roll, glockenspiel bells, triangle. |
<!-- cues:end -->

## Sound effects

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `angel_shimmer` | 2.40 | one-shot | -3.0 | -2.9 | -15.4 | -11 | the angel appears: a soft D-major glow (D6 F#6 A6 E7 sines, slow attack, gentle tremolo), eleven small bells rising D5 -> D7 (pentatonic) and a breath of air, in a hall; warm, no attack, no low end; 2.4 s |
| `baby_coo` | 0.90 | one-shot | -3.0 | -3.0 | -16.4 | -17 | a baby's soft coo: two tiny breathy syllables, 'ah' (420 -> 470 Hz) and 'ooh' (470 -> 560 -> 430 Hz) with a baby-sized vocal tract (formants x 1.55), low-passed and close; 0.9 s |
| `choir_glory` | 3.40 | one-shot | -3.0 | -3.0 | -14.6 | -8 | the sky full of angels: a wordless 'aah' D-major chord (GM choir A3 D4 F#4 A4 D5 + 'ooh' doubling, nothing under 140 Hz) thickened by ten soft formant voices with their own vibrato, swelling in over 0.4 s, glowing, then settling to a soft halo under the angel's line; the kit sparkle on top; 3.4 s |
| `donkey_hee` | 1.20 | one-shot | -3.0 | -3.0 | -18.3 | -9 | a small, friendly 'hee-haw, hee-haw': a breathy high 'hee' (620-700 Hz, 'i') and a rounder 'haw' (330 -> 260 Hz, 'a' -> 'o') with a little rasp, twice, the second softer; short and cute, not a real bray; 1.2 s |
| `fire_crackle` | 3.60 | one-shot | -3.0 | -3.0 | -28.8 | -6 | a little campfire: a soft breathing flame (band-passed noise with a slow random level) and a faint hiss, with small crackles (1-3 ms pops of 2-8 kHz noise, sometimes two or three together) and a few softer low pops; fades in and out; 3.6 s |
| `gift_chime` | 2.00 | one-shot | -3.0 | -3.0 | -15.5 | -9 | the golden gift box opens: a music-box chime G5 B5 D6 G6 on the GM celesta (70 ms apart), glockenspiel G6 + D7 on top, a few tiny synthetic pings; warm and short; 2.0 s |
| `sheep_baa` | 1.50 | one-shot | -3.0 | -3.0 | -17.7 | -13 | a sleepy sheep 'baa' (f0 300 -> 250 Hz, 'eh' -> 'ah', the bleat's 8 Hz flutter) and a lamb answering softer and higher ('meh', 430 Hz); small, soft, a little comic; 1.5 s |
| `star_twinkle` | 1.80 | one-shot | -3.0 | -3.0 | -12.3 | -10 | the star appears: three glassy pings (B6, D7, G7) with a slow shimmer between two close partials (the twinkle), then a trail of fourteen tiny high pings fading out; G major (the holy night's key); 1.8 s |
<!-- sfx:end -->

## Preview

<!-- preview:start -->
Last run: 235.32 s, -16.8 LUFS, -1.4 dBTP; zh voice clips present: 35/35; timeline `timedFrom`: voices.
<!-- preview:end -->

## Hits and checks

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `annunciation` | sfx `angel_shimmer` | 0.00 | 0.00 | +0.0 |
| `no_room` | sfx `donkey_hee` | 7.67 | 6.54 | -1.1 |
| `holy_night` | sfx `star_twinkle` | 0.00 | 0.00 | +0.0 |
| `holy_night` | sfx `baby_coo` | 10.28 | 11.56 | +1.3 |
| `field_night` | sfx `sheep_baa` | 6.91 | 7.71 | +0.8 |
| `gloria` | sfx `angel_shimmer` | 0.00 | 0.00 | +0.0 |
| `gloria` | sfx `choir_glory` | 23.38 | 23.04 | -0.3 |
| `gifts` | sfx `gift_chime` | 0.80 | 0.80 | -0.0 |
| `gloria` | fx `heaven_rays` | 0.00 | 0.00 | +0.0 |
| `gloria` | fx `golden_rays` | 16.68 | 16.00 | -0.7 |
<!-- hits:end -->

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| nt_01 | narrator | 0.4 | 12.3 | 12.3 | 99 |
| nt_02 | narrator | 14.9 | 12.2 | 12.2 | 99 |
| nt_03 | narrator | 20.6 | 10.9 | 11.5 | 20 |
| nt_04 | gabriel | 25.6 | 9.3 | 9.3 | 99 |
| nt_05 | mary | 31.1 | 19.5 | 19.5 | 99 |
| nt_06 | gabriel | 34.5 | 13.2 | 13.2 | 99 |
| nt_07 | mary | 41.9 | 13.7 | 13.7 | 99 |
| nt_08 | gabriel | 44.7 | 12.8 | 12.8 | 99 |
| nt_09 | mary | 47.6 | 11.4 | 11.4 | 99 |
| nt_10 | narrator | 52.2 | 12.5 | 12.5 | 99 |
| nt_11 | gabriel | 63.1 | 15.8 | 15.8 | 99 |
| nt_12 | joseph | 73.3 | 10.9 | 10.9 | 99 |
| nt_13 | narrator | 79.0 | 12.0 | 12.0 | 99 |
| nt_14 | narrator | 90.0 | 12.7 | 12.7 | 99 |
| nt_15 | joseph | 101.5 | 13.7 | 13.7 | 99 |
| nt_16 | narrator | 106.1 | 13.4 | 13.4 | 99 |
| nt_17 | joseph | 113.3 | 9.9 | 10.9 | 17 |
| nt_18 | narrator | 119.3 | 13.0 | 13.4 | 23 |
| nt_19 | mary | 129.2 | 14.6 | 15.1 | 24 |
| nt_20 | joseph | 133.1 | 10.9 | 10.9 | 99 |
| nt_21 | narrator | 138.7 | 14.1 | 14.4 | 26 |
| nt_22 | shepherd | 145.4 | 10.9 | 11.5 | 20 |
| nt_23 | shepherd | 150.4 | 9.5 | 12.2 | 13 |
| nt_24 | gabriel | 152.7 | 12.2 | 12.2 | 99 |
| nt_25 | gabriel | 162.3 | 14.4 | 14.4 | 99 |
| nt_26 | narrator | 166.9 | 12.1 | 12.1 | 99 |
| nt_27 | gabriel | 173.9 | 8.6 | 10.2 | 14 |
| nt_28 | shepherd | 182.3 | 9.5 | 9.5 | 99 |
| nt_29 | shepherd | 185.2 | 10.2 | 10.2 | 99 |
| nt_30 | narrator | 189.8 | 12.7 | 12.7 | 99 |
| nt_31 | narrator | 199.7 | 13.7 | 13.7 | 99 |
| nt_32 | magus | 206.9 | 11.8 | 11.8 | 99 |
| nt_33 | narrator | 212.3 | 10.5 | 11.6 | 17 |
| nt_34 | mary | 219.7 | 18.7 | 18.7 | 99 |
| nt_35 | narrator | 225.1 | 12.4 | 12.4 | 99 |
| **median** | | | **12.3** | | |
| **worst 3** | | | **nt_27 8.6, nt_04 9.3, nt_28 9.5** | | |
<!-- margin:end -->

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `nazareth_morning` | x0.59 | +0.00 | 0 | 45.3 ≥ 27.3 | -5.6 |
| `annunciation` | x0.334 | +0.00 | 0 | 69.1 ≥ 45.3 | -4.5 |
| `dream` | x0.454 | +0.00 | 0 | 53.2 ≥ 35.5 | -6.6 |
| `journey` | x0.34 | +0.00 | 0 | 51.7 ≥ 36.3 | -3.7 |
| `no_room` | x0.443 | +0.00 | 0 | 42.1 ≥ 17.8 | -6.1 |
| `holy_night` | x0.11 | +0.00 | 0 | 44.0 ≥ 27.8 | -5.1 |
| `field_night` | x0.274 | +0.00 | 0 | 33.1 ≥ 17.8 | -9.4 |
| `gloria` | x0.32 | +0.00 | 0 | 59.1 ≥ 42.6 | -4.5 |
| `hurry_joy` | x0.302 | +0.00 | 0 | 42.6 ≥ 23.9 | -4.1 |
| `star_road` | x0.316 | +0.00 | 0 | 40.6 ≥ 20.8 | -6.7 |
| `gifts` | x0.148 | +0.00 | 0 | 29.8 ≥ 12.9 | -6.7 |
| `christmas_finale` | x0.328 | +0.00 | 0 | 37.5 ≥ 17.9 | -3.3 |
<!-- checks:end -->

## How it sits under the voices

- Every cue is composed for its section of the play as the phone runs it in Chinese and continues after its cadence
  into a quiet loop section on its last chord (`loopStart`–`loopEnd` in `cues.json`), so a longer English line never
  runs the music out. Composed span −20 LUFS (±1: the lullaby and the dream at −20.8, the angels and the finale at
  −19.5), loop section 4.5 dB under it.
- The engine ducks music 8 dB under every line; on top of that the score has Saul's speech pocket (−1.5 dB at 900 Hz,
  −3.5 dB at 2.4 kHz) and breathes 7 dB lower under the story than on the finale's last chord. There is no other
  swell: every second of the gloria is under speech (a swell on `choir_glory` left nt_27 only 6.5 dB over the music in
  a first preview), so the angels' moment is carried by the score's choir entering on that bar and by the effect.
  Extra dips under nt_04 (3 dB: the angel greets Mary while his call plays on the flute) and nt_27 (4.5 dB: "Glory
  to God" over the full choir).
- Pack fix in the loop machinery (`render_cue` is overridden in the pack script, `music_saul.py` is untouched): Saul's
  version tiles the loop section from its second repeat starting right at the span end, which put a one-sample jump
  there (0.084 full scale in `holy_night`, ~30× the surrounding steps) and FluidSynth's 64-sample event grid makes the
  repeats a few samples apart, so a hard hand-over at `loopStart` jumped too. The first repeat is now the bed as
  rendered, cross-faded (30 ms) into the loop at `loopStart`. A whole-file scan (step > 8 × local 10 ms RMS step) now
  finds 0 steps in all 12 files. Other packs that use `music_saul.render_cue` (zacchaeus, elijah, babel …) probably
  have the same span-end jump; not checked or changed here.

## Listen first

1. `holy_night` with nt_18–nt_20: the lullaby is the heart of the pack. The celesta (music box) carries the whole
   STAR theme; check it is tender, not tinkly, and that `baby_coo` (at nt_18's end) is cute and not eerie.
2. `donkey_hee` (S05, after "no room") and `sheep_baa` (S07): synthetic creature voices are the weakest sounds (M4).
   Both are short (1.2 / 1.5 s) and played 13 dB down; if either sounds odd on the phone, drop its `gainDb` to −18 or
   cut the second syllable.
3. `gloria` around `choir_glory`: the wordless choir effect and the score's choir enter together before "Glory to
   God"; the effect must settle under the angel's line (it drops to about −9 dB after 1.1 s) and the line must stay
   clear (nt_27 was the worst line before the 2026-12-02 fix).
4. `annunciation` at nt_04: the worst voice-over-bed margin in the first preview (9.3 dB).
5. `field_night`: the recorder pipe over the drone; check the pipe is sweet, not shrill, on a phone speaker.
6. `christmas_finale`: the last held G must land on (or just after) "Merry Christmas!".

## Weak or not verified

- **Nobody has listened.** Everything above was measured (loudness, peaks, loop seams, whole-file step scan,
  spectrograms of the creature effects and the choir), not heard. Musical taste, balance and the "Christmas" feel are
  unverified.
- The creature effects (`baby_coo`, `donkey_hee`, `sheep_baa`) are formant-synth voices: after the 2026-12-02 pass
  their 2.5–5.5 kHz band is ~20 dB lower than the kit's default voice, but they may still sound synthetic.
- Originality was checked against a list of carols by scale-degree openings from memory, not against a melody
  database; a short, common figure can always resemble something.
- Sections inside a cue follow line ids; if a re-time moves a line by more than a bar, the matching musical moment
  moves with it but the phrase lengths are fixed by bars, so very short sections (e.g. `gifts`, 3 bars) may cut a
  phrase. Re-run after every re-time.
