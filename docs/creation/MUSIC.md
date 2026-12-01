# In the Beginning (creation) — music and sound effects

Made by `python3 tools/story/music_creation.py` (imports `tools/story/music_job.py`, which runs `music_saul.py`: the
shared music_kit engine, loop sections, loudness, cues.json / mix.json). Every time comes from
`assets/creation/timeline.json` (the zh play, voice-timed); rerun the script after any re-time. Outputs:
`assets/creation/audio/music/*.wav|mp3` + `cues.json`, `assets/creation/audio/sfx/*.wav|mp3` + `mix.json`,
`assets/creation/audio/preview_mix.mp3` (zh voices + music + effects, the way the engine mixes them).

## Themes (original, 2026-12-02)

- **DAYS** (F major, 3/4): the creation tune. It grows a little each day: flute alone (day 2, `sky_day`), + violins an
  octave down (day 3, `land_grows`), + pizzicato, glockenspiel, clarinet and xylophone bubbles (day 5, `fish_birds`);
  in 4/4 on oboe for the animal march (`animals_parade`) and on clarinet / xylophone for the naming game.
- **TENDER** (F major, 4/4): Adam's wonder (`adam_breath`), Eve (`eve_friend`, a celesta lullaby for Adam's sleep, then
  violins and flute with choir), and the rest of day seven (`very_good_rest`).
- **GOD** (B flat, from `music_job.py`, played in F): the first light (`first_light`, bright on horn + violins with choir
  after `heaven_chime`), the sun (`sun_moon_stars`, then celesta stars after `star_twinkle`), God's blessing.
- `deep_dark`: Dm - Bb - Gm - Csus on low strings and a choir hum with faint celesta (the deep, never scary).

Effects: Job's recipes for `birds_morning sheep_baa heaven_chime wind_gust star_twinkle waves_wash lion_purr
horse_neigh eagle_cry hippo_yawn cow_moo camel_grunt`, Saul's `sparkle_up`; new `breath_whoosh` (the breath of life:
a soft warm breath with a rising shimmer and a faint chime).

## Listen first (nobody has listened yet)
- `deep_dark` into `first_light`: the dark must feel calm and mysterious for a 4-year-old, and the light a real lift.
- `animals_parade` / `naming_game`: the animal motifs land on the animals (they follow the sfx times).
- `very_good_rest`: the held final F under the confetti.

## Cues
<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `deep_dark` | 0.00 | 22.37 | 22.37 | 54.70 | 29.83–37.28 (2 bars on Dm) | D minor (ends on Csus) | 6 × 64.4 (4/4) | -21.0 / -25.5 | -8.1 | The deep (D minor / F, 4/4, slow): low strings and a wordless choir hum holding Dm - Bb - Gm - Csus under the narrator, a slow harp, faint celesta glints like a light moving over the water; never scary; ends open on Csus. |
| `first_light` | 22.37 | 12.52 | 17.52 | 46.32 | 18.78–25.04 (2 bars on F) | F major | 4 × 76.7 (4/4) | -20.0 / -24.5 | -3.6 | Day one (F major, 4/4): a held Csus hush; at `heaven_chime` (God's 'Let there be light!') a harp sweep and the GOD theme bright and broad on horn + violins with choir and glockenspiel, ending on F. |
| `sky_day` | 34.89 | 16.70 | 19.45 | 47.03 | 22.27–27.83 (3 bars on F) | F major | 9 × 97.0 (3/4) | -20.0 / -24.5 | -6.0 | Day two: DAYS on flute alone over harp and soft strings, airy (3/4). |
| `land_grows` | 51.59 | 20.07 | 22.75 | 47.66 | 25.09–30.10 (3 bars on F) | F major | 12 × 107.6 (3/4) | -20.0 / -24.5 | -3.2 | Day three: DAYS on flute with violins an octave down the second time, harp and strings (3/4). |
| `sun_moon_stars` | 71.66 | 14.74 | 14.75 | 40.82 | 20.64–26.53 (2 bars on F) | F major | 5 × 81.4 (4/4) | -20.0 / -24.5 | -4.2 | Day four (F major, 4/4): the GOD theme warm on horn and violins for the sun; after `star_twinkle` the night: the theme on celesta over a hushed pad, twinkling glints (as Job's stars). |
| `fish_birds` | 86.40 | 14.91 | 16.97 | 42.26 | 19.88–24.85 (3 bars on F) | F major | 9 × 108.7 (3/4) | -20.0 / -24.5 | -6.7 | Day five: DAYS with pizzicato, glockenspiel, clarinet and xylophone bubbles (3/4). |
| `animals_parade` | 101.31 | 17.62 | 20.31 | 42.15 | 22.03–26.43 (2 bars on F) | F major | 8 × 109.0 (4/4) | -20.0 / -24.5 | -2.7 | Day six (F major, 4/4): a little animal march (pizz, wood-block trot, tambourine) with DAYS on oboe and a motif at each animal: lion = bassoon + tuba 'grr', horse = muted-trumpet gallop, ox = a low bassoon 'moo', sheep = oboe bleat, camel = a lumpy tuba, hippo = a big slow tuba yawn (Job's recipes). |
| `adam_breath` | 118.93 | 30.94 | 34.92 | 67.82 | 37.82–44.69 (2 bars on F) | F major | 9 × 69.8 (4/4) | -20.6 / -25.1 | -1.9 | God makes Adam (F major, 4/4, slow): a hush of strings and choir; at `breath_whoosh` a harp sweep and a soft swell; then TENDER on cello, then violins with flute an octave up (Adam's wonder and the garden). |
| `naming_game` | 149.87 | 17.80 | 19.54 | 42.55 | 22.25–26.70 (2 bars on F) | F major | 8 × 107.9 (4/4) | -20.0 / -24.5 | -5.4 | Adam names the animals (F major, 4/4, playful): pizzicato, xylophone and clarinet play DAYS bouncing; comic motifs at the lion, the horse and the hippo; a little glockenspiel laugh at the end. |
| `eve_friend` | 167.67 | 36.25 | 40.18 | 71.70 | 42.84–49.43 (2 bars on F) | F major | 11 × 72.8 (4/4) | -20.6 / -25.1 | -5.1 | God makes Eve (F major, 4/4): God's line on a soft hymn; a celesta-and-harp lullaby for Adam's deep sleep (cr_24); at Adam's 'At last!' (cr_25) TENDER blooms on violins and flute with choir; warm to the end. |
| `very_good_rest` | 203.92 | 36.14 | 41.07 | 78.06 | 42.71–49.28 (2 bars on F) | F major | 11 × 73.0 (4/4) | -19.8 / -24.4 | -3.5 | Very good / day seven (F major, 4/4): the GOD theme as a warm blessing (cr_28); DAYS-in-4/4 full and glad for 'very good' (cr_29); a peaceful hymn of TENDER on strings and choir for the rest (cr_30); Adam and Eve to the child: violins and flute; a held F with harp roll, glockenspiel and triangle under the confetti. |
<!-- cues:end -->

## Effects
<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `birds_morning` | 3.60 | one-shot | -3.0 | -3.0 | -13.8 | -18 | morning birds: three small birds: a rising 'tweet' sung four times, a fast trill (a 5 kHz whistle fluttering at 24 Hz) and a two-note 'tee-yoo' whistle, answering each other; soft and set back; 3.6 s |
| `breath_whoosh` | 2.20 | one-shot | -3.0 | -3.0 | -15.9 | -12 | the breath of life: a soft, warm breath (band noise 300-3000 Hz swelling in 0.6 s and fading) with a rising shimmer of high sine partials F6 -> C7 -> F7 and a faint chime at the end; gentle, never windy; 2.2 s |
| `camel_grunt` | 1.10 | one-shot | -3.0 | -3.0 | -21.7 | -16 | a grumpy camel: two 'hrrmph' grumbles (f0 95 -> 80 Hz with a 30 Hz rasp, 'o' -> 'a') and a snort; comic; 1.1 s |
| `cow_moo` | 1.40 | one-shot | -3.0 | -3.0 | -14.7 | -17 | a gentle cow: 'mmmooo' (f0 115 -> 130 -> 100 Hz, 'u' -> 'o', a closed 'm' start), soft and round; 1.4 s |
| `eagle_cry` | 1.30 | one-shot | -3.0 | -3.0 | -14.5 | -11 | an eagle high up: a short 'kee' and a long falling 'keeee-eer' (f0 gliding to ~2.5 kHz and down, a little 70 Hz rasp), far away in the air; 1.3 s |
| `heaven_chime` | 2.40 | one-shot | -3.0 | -2.9 | -13.6 | -11 | heaven opens: a soft F-major glow (F5 A5 C6 sines, slow attack) and four glassy chimes F6 A6 C7 F7 (90 ms apart) ringing out, in a hall; gentle, no attack; 2.4 s |
| `hippo_yawn` | 2.10 | one-shot | -3.0 | -3.0 | -16.4 | -14 | the hippo, big and sleepy: a long slow yawn ('oo-aaah-oh', f0 95 -> 150 -> 85 Hz, a huge mouth: formants x 0.78), breathy, then a little lip smack; comic; 2.1 s |
| `horse_neigh` | 1.30 | one-shot | -3.0 | -3.0 | -18.4 | -18 | a horse's whinny, friendly: a high voiced 'hee-hee-hee' falling 950 -> 420 Hz with a fast 11 Hz wobble, then a soft snort; 1.3 s |
| `lion_purr` | 1.60 | one-shot | -3.0 | -3.0 | -18.9 | -14 | a young lion, more pussycat than beast: a deep purr (low noise pulsing 24 times a second) and a small 'rrrowr' (f0 150 -> 180 -> 120 Hz, 'a' -> 'o', a 28 Hz rasp); short and comic; 1.6 s |
| `sheep_baa` | 1.50 | one-shot | -3.0 | -3.0 | -18.4 | -17 | a sleepy sheep 'baa' (f0 300 -> 250 Hz, 'eh' -> 'ah', the bleat's 8 Hz flutter) and a lamb answering softer and higher ('meh', 430 Hz) (music_nativity.py's recipe); small, soft, a little comic; 1.5 s |
| `sparkle_up` | 1.20 | one-shot | -3.0 | -2.9 | -13.0 | -11 | Joy: a quick rising run of nine bell pings (D6 ... A7, 70 ms apart) over a rising soft air shimmer; 1.2 s. |
| `star_twinkle` | 1.80 | one-shot | -3.0 | -3.0 | -12.0 | -14 | the stars: three glassy pings (A6, C7, F7) with a slow shimmer between two close partials, then a trail of tiny high pings fading out (music_nativity.py's recipe, in F); 1.8 s |
| `waves_wash` | 2.80 | one-shot | -3.0 | -3.0 | -17.1 | -12 | the sea comes up to its line and stops: one wave rising (low wash), breaking softly into foam hiss and a few drops, then drawing back; 2.8 s |
| `wind_gust` | 2.60 | one-shot | -3.0 | -3.0 | -16.0 | -12 | a great wind: a gust of band noise (250-2500 Hz) swelling in 0.9 s and dying away, with a low soft whistle gliding 600 -> 900 -> 500 Hz; strong but not shrill; 2.6 s |
<!-- sfx:end -->

## Hits
<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `deep_dark` | sfx `waves_wash` | 0.60 | 0.60 | +0.0 |
| `first_light` | sfx `heaven_chime` | 4.22 | 5.18 | +1.0 |
| `first_light` | sfx `sparkle_up` | 4.92 | 5.88 | +1.0 |
| `sky_day` | sfx `wind_gust` | 4.43 | 7.18 | +2.8 |
| `land_grows` | sfx `waves_wash` | 4.93 | 5.74 | +0.8 |
| `land_grows` | sfx `sparkle_up` | 11.42 | 13.20 | +1.8 |
| `sun_moon_stars` | sfx `sparkle_up` | 6.08 | 6.02 | -0.1 |
| `sun_moon_stars` | sfx `star_twinkle` | 10.48 | 10.42 | -0.1 |
| `fish_birds` | sfx `waves_wash` | 5.95 | 6.67 | +0.7 |
| `fish_birds` | sfx `eagle_cry` | 8.75 | 9.47 | +0.7 |
| `animals_parade` | sfx `lion_purr` | 5.24 | 7.86 | +2.6 |
| `animals_parade` | sfx `horse_neigh` | 6.24 | 8.86 | +2.6 |
| `animals_parade` | sfx `cow_moo` | 7.24 | 9.86 | +2.6 |
| `animals_parade` | sfx `camel_grunt` | 8.84 | 11.46 | +2.6 |
| `animals_parade` | sfx `hippo_yawn` | 9.84 | 12.46 | +2.6 |
| `adam_breath` | sfx `breath_whoosh` | 14.34 | 14.61 | +0.3 |
| `naming_game` | sfx `lion_purr` | 6.75 | 7.32 | +0.6 |
| `naming_game` | sfx `horse_neigh` | 8.36 | 10.10 | +1.7 |
| `naming_game` | sfx `hippo_yawn` | 10.36 | 12.10 | +1.7 |
| `very_good_rest` | sfx `sparkle_up` | 6.78 | 7.10 | +0.3 |
| `very_good_rest` | sfx `sparkle_up` | 34.74 | 39.53 | +4.8 |
| `first_light` | fx `heaven_rays` | 4.22 | 5.18 | +1.0 |
| `sun_moon_stars` | fx `golden_rays` | 6.28 | 6.22 | -0.1 |
| `sun_moon_stars` | fx `sparkle` | 10.48 | 10.42 | -0.1 |
| `adam_breath` | fx `golden_rays` | 5.51 | 4.15 | -1.4 |
| `adam_breath` | fx `sparkle` | 5.91 | 4.55 | -1.4 |
| `eve_friend` | fx `golden_rays` | 13.98 | 15.54 | +1.6 |
| `eve_friend` | fx `sparkle` | 14.38 | 15.94 | +1.6 |
| `very_good_rest` | fx `golden_rays` | 6.78 | 7.10 | +0.3 |
<!-- hits:end -->

## Voice over the bed
<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| cr_01 | narrator | 1.0 | 10.4 | 10.7 | 21 |
| cr_02 | narrator | 10.7 | 12.7 | 12.7 | 99 |
| cr_03 | god | 23.0 | 14.8 | 14.8 | 99 |
| cr_04 | narrator | 27.9 | 12.4 | 12.9 | 22 |
| cr_05 | god | 35.4 | 12.5 | 12.5 | 99 |
| cr_06 | narrator | 40.1 | 11.3 | 11.8 | 21 |
| cr_07 | god | 52.0 | 15.6 | 15.6 | 99 |
| cr_08 | god | 58.9 | 10.5 | 10.5 | 58 |
| cr_09 | narrator | 64.2 | 10.7 | 10.7 | 99 |
| cr_10 | god | 72.1 | 12.6 | 12.6 | 99 |
| cr_11 | narrator | 78.3 | 11.4 | 12.4 | 18 |
| cr_12 | god | 87.0 | 12.6 | 12.6 | 99 |
| cr_13 | narrator | 93.3 | 10.6 | 11.7 | 17 |
| cr_14 | god | 101.7 | 21.6 | 21.6 | 99 |
| cr_15 | narrator | 109.0 | 10.6 | 11.3 | 19 |
| cr_16 | god | 119.3 | 20.1 | 20.1 | 99 |
| cr_17 | narrator | 126.4 | 13.2 | 13.9 | 21 |
| cr_18 | adam | 136.9 | 11.1 | 11.1 | 99 |
| cr_19 | narrator | 141.8 | 11.8 | 11.8 | 99 |
| cr_20 | narrator | 150.3 | 26.2 | 26.2 | 99 |
| cr_21 | adam | 156.6 | 13.3 | 15.9 | 17 |
| cr_22 | narrator | 161.8 | 11.6 | 11.6 | 48 |
| cr_23 | god | 168.1 | 26.7 | 26.7 | 99 |
| cr_24 | narrator | 173.2 | 17.8 | 17.8 | 99 |
| cr_25 | adam | 185.4 | 11.6 | 11.6 | 99 |
| cr_26 | eve | 192.4 | 10.5 | 10.5 | 99 |
| cr_27 | narrator | 195.9 | 11.4 | 11.4 | 99 |
| cr_28 | god | 204.5 | 19.7 | 19.7 | 99 |
| cr_29 | narrator | 211.1 | 11.6 | 12.3 | 20 |
| cr_30 | narrator | 219.8 | 13.0 | 13.0 | 99 |
| cr_31 | adam | 228.5 | 13.8 | 13.8 | 99 |
| cr_32 | eve | 233.7 | 10.8 | 10.8 | 99 |
| **median** | | | **12.5** | | |
| **worst 3** | | | **cr_01 10.4, cr_08 10.5, cr_26 10.5** | | |
<!-- margin:end -->

## Preview
<!-- preview:start -->
Last run: 243.06 s, -16.9 LUFS, -1.4 dBTP; zh voice clips present: 32/32; timeline `timedFrom`: voices.
<!-- preview:end -->

## Checks
<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `deep_dark` | x0.38 | +0.00 | 0 | 54.7 ≥ 29.7 | -8.2 |
| `first_light` | x0.359 | +0.00 | 0 | 46.3 ≥ 23.4 | -3.6 |
| `sky_day` | x0.33 | +0.00 | 0 | 47.0 ≥ 25.9 | -6.0 |
| `land_grows` | x0.275 | +0.00 | 0 | 47.7 ≥ 30.2 | -3.2 |
| `sun_moon_stars` | x0.628 | +0.00 | 0 | 40.8 ≥ 19.8 | -4.3 |
| `fish_birds` | x0.356 | +0.00 | 0 | 42.3 ≥ 22.7 | -6.7 |
| `animals_parade` | x0.379 | +0.00 | 0 | 42.1 ≥ 27.0 | -2.7 |
| `adam_breath` | x0.536 | +0.00 | 0 | 67.8 ≥ 46.0 | -1.9 |
| `naming_game` | x0.366 | +0.00 | 0 | 42.5 ≥ 26.0 | -5.4 |
| `eve_friend` | x0.308 | +0.00 | 0 | 71.7 ≥ 52.8 | -5.1 |
| `very_good_rest` | x0.251 | +0.00 | 0 | 78.1 ≥ 54.0 | -3.5 |
<!-- checks:end -->
