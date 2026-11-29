# Peter and Jesus — music and sound effects

`python3 tools/story/music_peter.py` (this pack's cues and effects on the music_lastsupper.py build machinery and the
shared engine `music_kit.py`). All melodies are original; the JESUS theme is DoodLive's own (music_miracles.py).
Rerun after any re-time: `python3 tools/story/music_peter.py` (or `--skip-music --skip-sfx` for the preview only).

## Themes

- **JESUS theme** (shared with Real Miracles / The King Who Serves): the call, the rock, the beach, the finale.
- **NETS motif** (new): a rocking 6/8 figure on guitar + pizz for the boat and the fishing (dawn_lake, big_catch,
  morning_again, under the finale).
- **TEARS line**: the Jesus theme bars 1-2 in B minor on a lone cello after the rooster; the flute answers in D at
  "Do you love Me?".

## Listen first

1. `courtyard` + `rooster_tears` (S09-S10): must feel sad, never scary.
2. `sinking` (S07): the low cluster when Peter sinks lasts 2 beats; check it is not frightening.
3. `rooster` SFX: a synthesized comic crow; creature sounds are the weakest part of synthesis (M4).
4. `big_catch`: fast and bright; check it does not cover Peter's shouting line.
5. Loops: `wind_loop` stops at cue `the_rock`, `fire_crackle` at `morning_again`.

## Tables (rewritten by the script)

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `dawn_lake` | 0.00 | 15.60 | 17.54 | 38.90 | 20.80–26.00 (2 bars on D) | D (6/8 feel) | 6 × 69.2 (4/4) | -20.5 / -25.0 | -5.6 | Dawn on the lake: soft held D with a lapping guitar figure (the NETS motif, slow), a breathy flute high above;     tired and gentle (no fish). |
| `teacher` | 15.60 | 12.00 | 12.51 | 38.50 | 18.00–24.00 (2 bars on D) | D major | 4 × 80.0 (4/4) | -20.5 / -25.0 | -7.5 | Jesus arrives: the JESUS theme on flute over harp and strings, a light hand drum, warm D. |
| `deep_water` | 27.60 | 11.25 | 12.92 | 43.75 | 18.75–26.25 (2 bars on D) | B minor -> D | 3 × 64.0 (4/4) | -20.5 / -25.0 | -3.9 | "Out into the deep": questioning held chords (Bm, G, Em, A), clarinet asks the first bar of the theme, then the     strings lift to D on Peter's "if You say so". |
| `big_catch` | 38.85 | 9.21 | 9.21 | 32.76 | 14.47–19.74 (4 bars on D) | D / E (fast 3/4) | 7 × 136.8 (4/4) | -19.7 / -24.2 | -3.2 | The nets fill: the NETS motif fast and bouncing on pizz + guitar, xylophone splashes, shaker and congas, rising     a tone each pass (D, E). |
| `follow_me` | 48.06 | 21.55 | 27.79 | 59.97 | 28.73–35.92 (2 bars on D) | D major | 6 × 66.8 (4/4) | -20.5 / -25.0 | -4.7 | "From now on you'll catch people": tender JESUS theme on strings and harp, the flute takes the second phrase;     a warm, glowing close in D. |
| `night_wind` | 69.61 | 24.60 | 25.78 | 51.70 | 30.75–36.90 (2 bars on D) | B minor -> D | 8 × 78.0 (4/4) | -20.5 / -25.0 | -3.7 | Night wind on the lake: low tremolo strings in B minor, timpani rolls on each swell, a ghostly glass-harp     (celesta) slide when the figure walks on the water; turns to a held D when Jesus says "It's Me". |
| `sinking` | 94.21 | 19.76 | 25.12 | 50.49 | 25.41–31.05 (2 bars on D) | D -> cluster -> D | 7 × 85.0 (4/4) | -20.5 / -25.0 | -2.5 | Walking, then sinking: a hopeful rising harp + flute (bars 1-2 of the theme, bright), the floor drops out (low     cluster, timpani), then the strings swell up and land on D as Jesus lifts him. |
| `the_rock` | 113.97 | 25.91 | 29.75 | 60.80 | 32.39–38.86 (2 bars on D) | D major | 8 × 74.1 (4/4) | -20.5 / -25.0 | -4.9 | By the big rock: steady and sure. The JESUS theme on horn over a firm walking bass and hand drum, the choir     answers on "You are the Christ"; the last bars go quiet and minor-tinged under the rooster warning. |
| `courtyard` | 139.88 | 27.11 | 29.83 | 60.59 | 34.86–42.60 (2 bars on Bm) | B minor pedal | 7 × 62.0 (4/4) | -21.0 / -25.5 | -2.8 | Night courtyard: a low cello pedal on B with a soft pulse, a crackle-quiet bed; tension without fear; each "no"     is not underscored (the music thins). |
| `rooster_tears` | 166.99 | 25.20 | 28.22 | 52.90 | 29.40–33.60 (1 bar on D) | B minor -> D | 6 × 57.1 (4/4) | -21.0 / -25.5 | -5.8 | After the rooster: the TEARS line, the Jesus theme bars 1-2 in B minor on a lone cello over very soft strings;     then, for "on the third day", a single harp rising to a hopeful held D. |
| `morning_again` | 192.19 | 16.98 | 18.31 | 42.12 | 22.64–28.30 (3 bars on D) | D major | 9 × 95.4 (4/4) | -20.5 / -25.0 | -6.3 | Dawn again, the same lake: the NETS motif returns gently, then brightens into a run when John shouts "It's the     Lord!", and the JESUS theme blooms on flute for the breakfast fire. |
| `do_you_love_me` | 209.17 | 23.36 | 28.85 | 64.79 | 31.15–38.93 (2 bars on D) | D major | 6 × 61.6 (4/4) | -20.9 / -25.4 | -5.5 | "Do you love Me?": the most tender cue. Solo flute sings the JESUS theme slowly in D, answering the cello of     the rooster; harp and strings; it brightens on "Follow Me!". |
| `finale` | 232.53 | 16.62 | 18.22 | 41.28 | 22.16–27.70 (2 bars on D) | D major | 6 × 86.6 (4/4) | -19.8 / -24.4 | -3.2 | Love is bigger: the JESUS theme in full on flute + violins with the NETS motif on guitar under it, hand drums,     choir 'ah' on the last phrase, a bright held D, harp roll. |
<!-- cues:end -->

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `dawn_lake` | x0.443 | +0.00 | 0 | 38.9 ≥ 23.4 | -5.6 |
| `teacher` | x0.511 | +0.00 | 0 | 38.5 ≥ 16.9 | -7.5 |
| `deep_water` | x0.444 | +0.00 | 0 | 43.8 ≥ 17.4 | -3.9 |
| `big_catch` | x0.452 | +0.00 | 0 | 32.8 ≥ 12.6 | -3.2 |
| `follow_me` | x0.337 | +0.00 | 0 | 60.0 ≥ 36.7 | -4.7 |
| `night_wind` | x0.388 | +0.00 | 0 | 51.7 ≥ 34.1 | -3.7 |
| `sinking` | x0.339 | +0.00 | 0 | 50.5 ≥ 33.3 | -2.6 |
| `the_rock` | x0.542 | +0.00 | 0 | 60.8 ≥ 39.3 | -4.9 |
| `courtyard` | x0.399 | +0.00 | 0 | 60.6 ≥ 39.4 | -2.8 |
| `rooster_tears` | x0.488 | +0.00 | 0 | 52.9 ≥ 37.3 | -5.8 |
| `morning_again` | x0.201 | +0.00 | 0 | 42.1 ≥ 24.4 | -6.3 |
| `do_you_love_me` | x0.322 | +0.00 | 0 | 64.8 ≥ 38.1 | -5.5 |
| `finale` | x0.321 | +0.00 | 0 | 41.3 ≥ 24.3 | -3.2 |
<!-- checks:end -->

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `crowd_murmur` | 6.00 | one-shot | -3.0 | -3.0 | -20.1 | -20 | A full house: ~70 short murmured syllables (men, women, two children) at talking pitch with moving vowels, low     and blurred (low-passed, roomy), on a soft bed of shuffling; swells in, holds, fades. Words are not intelligible. |
| `fire_crackle` | 8.00 | whole file (seam x0.01, halves +0.82 dB), stop at `morning_again` | -3.0 | -3.0 | -29.2 | -21 | Seamless 8 s small fire (wrap-folded): soft roar of low noise, random crackles and pops. |
| `gust` | 2.20 | one-shot | -3.0 | -3.0 | -16.8 | -15 | One gust of wind: low-passed noise swelling and falling, a whistle on top; 2.2 s. |
| `lake_lap` | 7.00 | one-shot | -3.0 | -3.0 | -20.8 | -20 | Evening lake: 7 s of gentle lapping against the boat, fades in and out (one-shot). |
| `net_creak` | 3.40 | one-shot | -3.0 | -3.0 | -20.3 | -15 | The wet net hauled in: rope creaks (the Miracles rope creak) and drips; 1.6 s. |
| `rooster` | 1.70 | one-shot | -3.0 | -3.0 | -17.2 | -10 | A comic rooster crow "cock-a-doodle-doo": four voiced syllables (formant voice), the last long and falling;     1.7 s, bright, not shrill. |
| `splash_big` | 1.40 | one-shot | -3.0 | -3.0 | -24.6 | -12 | A big comic splash: a burst of band-passed noise, a low plop, bubbles and drips; 1.4 s. |
| `wind_loop` | 10.00 | whole file (seam x0.142, halves -0.48 dB), stop at `the_rock` | -3.0 | -2.9 | -16.9 | -19 | 10 s seamless storm wind (wrap-folded); `wind_stop` ends it. |
| `wind_stop` | 4.00 | one-shot | -3.0 | -2.9 | -23.6 | -16 | 'Wind, stop!': the wind collapses in ~1.2 s (the band falls, the roar drains), a last sigh of air, then still     water: two soft laps and a drip. |
<!-- sfx:end -->

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `big_catch` | sfx `splash_big` | 0.60 | 0.60 | +0.0 |
| `courtyard` | sfx `rooster` | 25.01 | 25.08 | +0.1 |
| `morning_again` | sfx `splash_big` | 5.98 | 5.43 | -0.5 |
| `morning_again` | sfx `splash_big` | 8.56 | 8.64 | +0.1 |
| `do_you_love_me` | fx `heart_glow` | 18.08 | 22.39 | +4.3 |
| `finale` | fx `golden_rays` | 0.30 | 0.30 | +0.0 |
<!-- hits:end -->

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| pe_01 | narrator | 0.4 | 12.2 | 12.3 | 29 |
| pe_02 | peter | 8.4 | 12.0 | 12.0 | 99 |
| pe_03 | andrew | 13.3 | 12.4 | 12.4 | 99 |
| pe_04 | narrator | 15.9 | 11.5 | 11.6 | 25 |
| pe_05 | jesus | 25.1 | 17.3 | 17.3 | 99 |
| pe_06 | jesus | 28.0 | 16.0 | 16.0 | 99 |
| pe_07 | peter | 31.9 | 10.3 | 10.3 | 99 |
| pe_08 | peter | 40.0 | 10.6 | 10.9 | 22 |
| pe_09 | peter | 49.1 | 14.4 | 14.4 | 99 |
| pe_10 | jesus | 55.6 | 13.5 | 13.5 | 99 |
| pe_11 | narrator | 63.7 | 9.3 | 9.3 | 99 |
| pe_12 | narrator | 70.2 | 11.0 | 11.5 | 21 |
| pe_13 | john | 81.0 | 10.1 | 10.4 | 21 |
| pe_14 | jesus | 83.4 | 13.2 | 14.1 | 21 |
| pe_15 | peter | 86.4 | 13.5 | 14.5 | 20 |
| pe_16 | jesus | 93.5 | 14.4 | 15.5 | 21 |
| pe_17 | peter | 94.6 | 10.7 | 11.2 | 21 |
| pe_18 | narrator | 100.5 | 11.0 | 11.9 | 18 |
| pe_19 | peter | 106.7 | 12.9 | 13.6 | 21 |
| pe_20 | jesus | 109.0 | 14.1 | 15.3 | 20 |
| pe_21 | jesus | 114.6 | 13.6 | 13.7 | 28 |
| pe_22 | andrew | 116.5 | 12.9 | 12.9 | 34 |
| pe_23 | jesus | 120.4 | 10.7 | 10.7 | 99 |
| pe_24 | peter | 123.8 | 13.4 | 13.4 | 99 |
| pe_25 | jesus | 127.9 | 12.2 | 12.2 | 99 |
| pe_26 | jesus | 134.9 | 12.3 | 12.3 | 99 |
| pe_27 | narrator | 140.5 | 14.7 | 14.7 | 39 |
| pe_28 | girl | 150.1 | 13.3 | 13.3 | 40 |
| pe_29 | peter | 152.9 | 13.0 | 13.0 | 38 |
| pe_30 | narrator | 155.9 | 15.8 | 15.8 | 39 |
| pe_31 | peter | 162.2 | 13.0 | 13.0 | 37 |
| pe_32 | narrator | 167.4 | 12.2 | 12.2 | 39 |
| pe_33 | narrator | 179.4 | 10.6 | 10.6 | 39 |
| pe_34 | narrator | 183.6 | 17.7 | 17.7 | 38 |
| pe_35 | jesus | 192.8 | 15.1 | 15.5 | 25 |
| pe_36 | john | 199.2 | 13.0 | 13.0 | 46 |
| pe_37 | narrator | 201.1 | 10.7 | 10.8 | 35 |
| pe_38 | jesus | 207.9 | 17.4 | 17.4 | 99 |
| pe_39 | jesus | 210.0 | 14.1 | 14.1 | 99 |
| pe_40 | peter | 212.1 | 13.4 | 13.4 | 99 |
| pe_41 | narrator | 215.3 | 9.5 | 9.5 | 99 |
| pe_42 | peter | 221.9 | 13.8 | 13.8 | 99 |
| pe_43 | jesus | 227.7 | 12.0 | 12.0 | 99 |
| pe_44 | narrator | 233.1 | 13.1 | 13.1 | 99 |
| **median** | | | **13.0** | | |
| **worst 3** | | | **pe_11 9.3, pe_41 9.5, pe_13 10.1** | | |
<!-- margin:end -->

<!-- preview:start -->
Last run: 252.15 s, -17.1 LUFS, -1.3 dBTP; zh voice clips present: 44/44; timeline `timedFrom`: voices.
<!-- preview:end -->
