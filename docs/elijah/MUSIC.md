# Elijah and the Fire from Heaven — music and sound effects

Built by `tools/story/music_elijah.py` (the Saul engine via `music_saul.py`, as `music_babel.py`). All music is ours,
written for DoodLive; nothing from any film. Eight cues re-use Saul-pack compositions by mood; four are new, on the
original **Carmel theme** (G-B-D-E stepping up like stones set one on another, G-Em-C-D):

| Cue | Shot | Source | Mood |
|---|---|---|---|
| `dry_land` | S01 | Saul `three_days` | sparse, dry hush |
| `king_and_prophet` | S02 | **new**: Carmel theme on horn over striding cello and timpani | firm, steady |
| `choose` | S03 | Saul `dark_walk` | serious, held breath |
| `the_test` | S04 | Saul `barnabas` | warm 6/8, "a fair game" |
| `baal_dance` | S05 | Saul `basket` | tiptoe comic |
| `louder` | S06 | Saul `basket` | comic, tired |
| `twelve_stones` | S07 | Saul `road` | busy building |
| `water_three` | S08 | Saul `new_saul` | skipping, playful |
| `prayer` | S09 | Saul `three_days` | quiet prayer |
| `fire` | S10 | **new**: Carmel theme on trumpets and horns, tremolo strings, timpani rolls, choir, bells | blazing, glad |
| `the_lord_is_god` | S11 | **new**: Carmel theme sung by the choir over strings and harp | reverent, then glad |
| `rain_finale` | S12 | **new**: raindrop pizzicato and celesta, then the theme on flute over harp and choir | joyful finale |

SFX (one-shots, procedural): `dry_wind`, `drum_loop` (light frame-drum dance with jingles, comic, 6 s),
`stone_thud`, `water_splash`, `whoosh_down` (Saul's light_whoosh reversed, sweeping down), `fire_roar` (warm whoomp
+ roar + crackles), `thunder_far`, `rain_loop` (hiss + drop plinks, 7 s), `sparkle_up`.

## State (2026-11-30)

Rendered on the **estimated** timeline (no zh/en voices yet): 12 cues + 9 SFX in `assets/elijah/audio/{music,sfx}`.
The preview mix needs the zh voices. Re-run `python3 tools/story/music_elijah.py` after
`build_timeline.py elijah` with the real voices.

## Listen first

`fire` (must feel like wonder, not a horror sting), `baal_dance` + `drum_loop` (comic, not exotic or mocking),
`rain_finale` (do the raindrops read as rain?).

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `dry_land` | 0.00 | 26.28 | 26.63 | 58.81 | 33.79–41.30 (2 bars on Asus) | D major -> Asus | 7 × 63.9 (4/4) | -21.0 / -25.5 | -4.4 | re-uses Saul's `three_days` composition |
| `king_and_prophet` | 26.28 | 29.46 | 29.54 | 56.51 | 34.37–39.28 (2 bars on G) | G major | 12 × 97.8 (4/4) | -20.0 / -24.5 | -6.7 | original Carmel theme (G-B-D-E stepping up), horn + cello stride, firm |
| `choose` | 55.74 | 17.76 | 19.85 | 42.46 | 22.20–26.64 (1 bar on Dm) | D minor | 4 × 54.1 (4/4) | -21.0 / -25.5 | -8.0 | re-uses Saul's `dark_walk` composition |
| `the_test` | 73.50 | 18.57 | 23.78 | 48.92 | 24.14–29.71 (3 bars on D) | D major | 10 × 193.9 (6/8) | -20.0 / -24.5 | -3.1 | re-uses Saul's `barnabas` composition |
| `baal_dance` | 92.07 | 17.89 | 17.89 | 44.24 | 23.85–29.82 (2 bars on D) | D minor -> D major | 6 × 80.5 (4/4) | -20.0 / -24.6 | -2.8 | re-uses Saul's `basket` composition |
| `louder` | 109.96 | 22.53 | 25.16 | 53.19 | 28.16–33.80 (2 bars on D) | D minor -> D major | 8 × 85.2 (4/4) | -20.4 / -24.9 | -3.5 | re-uses Saul's `basket` composition |
| `twelve_stones` | 132.49 | 17.79 | 20.65 | 49.94 | 23.72–29.65 (2 bars on Dm) | D minor | 6 × 80.9 (4/4) | -20.0 / -24.5 | -4.9 | re-uses Saul's `road` composition |
| `water_three` | 150.28 | 27.58 | 30.14 | 57.66 | 33.10–38.61 (3 bars on D) | D major | 15 × 130.5 (4/4) | -20.0 / -24.5 | -6.3 | re-uses Saul's `new_saul` composition |
| `prayer` | 177.86 | 20.63 | 20.73 | 50.64 | 27.51–34.38 (2 bars on Asus) | D major -> Asus | 6 × 69.8 (4/4) | -21.5 / -26.0 | -2.8 | re-uses Saul's `three_days` composition |
| `fire` | 198.49 | 13.92 | 15.21 | 38.69 | 19.49–25.06 (2 bars on G) | G major | 5 × 86.2 (4/4) | -18.8 / -23.4 | -3.6 | original Carmel theme (G-B-D-E stepping up), trumpets + timpani rolls, blazing |
| `the_lord_is_god` | 212.41 | 9.98 | 12.13 | 39.09 | 16.63–23.29 (2 bars on G) | G major | 3 × 72.1 (4/4) | -19.2 / -23.7 | -5.9 | original Carmel theme (G-B-D-E stepping up), choir + harp, reverent then glad |
| `rain_finale` | 222.39 | 29.53 | 30.77 | 56.64 | 34.45–39.37 (2 bars on G) | G major | 12 × 97.5 (4/4) | -19.5 / -24.0 | -1.6 | original Carmel theme (G-B-D-E stepping up), pizzicato raindrops, then flute + harp + choir |
<!-- cues:end -->
<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `drum_loop` | 6.00 | one-shot | -3.0 | -2.9 | -20.8 | -13 | the prophets' hopping dance: a light, bouncy frame-drum pattern (a round low thump and two dry taps per beat at |
| `dry_wind` | 4.00 | one-shot | -3.0 | -3.0 | -18.4 | -14 | dry hot wind over cracked ground: a slow swell of band noise (250-1600 Hz) with a gently moving filter; 4.0 s |
| `fire_roar` | 3.20 | one-shot | -3.0 | -3.0 | -23.1 | -8 | the altar fire: a warm whoomp (low swell 60-400 Hz) blooming into a bright roar with many crackles; big but not |
| `rain_loop` | 7.00 | one-shot | -3.0 | -2.9 | -15.4 | -13 | the rain arrives: a soft hiss of rain (band noise 1-7 kHz) growing over 2 s, with a few hundred drop plinks on |
| `sparkle_up` | 1.20 | one-shot | -3.0 | -3.0 | -13.8 | -11 | Joy: a quick rising run of nine bell pings (D6 ... A7, 70 ms apart) over a rising soft air shimmer; 1.2 s. |
| `stone_thud` | 0.40 | one-shot | -3.0 | -3.0 | -18.4 | -10 | a big round stone set down on the altar: Saul's basket_land bump, deeper; 0.5 s |
| `thunder_far` | 3.00 | one-shot | -3.0 | -3.0 | -18.0 | -12 | far thunder over the sea: a soft, low rolling rumble (low-passed noise, two swells); 3.0 s |
| `water_splash` | 0.80 | one-shot | -3.0 | -2.7 | -18.0 | -10 | A gentle pour and splash, 0.8 s: a soft stream of water (band noise 800-4000 Hz, bubbling amplitude) for 0.45 s, a |
| `whoosh_down` | 1.50 | one-shot | -3.0 | -3.0 | -18.7 | -8 | the beam from heaven: Saul's warm rising light_whoosh played backwards, so it sweeps DOWN and lands; 1.5 s |
<!-- sfx:end -->
<!-- preview:start -->
Last run: 254.92 s, -17.1 LUFS, -1.3 dBTP; zh voice clips present: 38/38; timeline `timedFrom`: voices.
<!-- preview:end -->
<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `water_three` | sfx `water_splash` | 5.84 | 7.20 | +1.4 |
| `water_three` | sfx `water_splash` | 16.36 | 14.29 | -2.1 |
| `water_three` | sfx `water_splash` | 19.45 | 17.48 | -2.0 |
| `rain_finale` | sfx `sparkle_up` | 27.93 | 24.96 | -3.0 |
| `the_lord_is_god` | fx `golden_rays` | 0.40 | 0.40 | +0.0 |
<!-- hits:end -->
<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| el_01 | narrator | 0.8 | 14.5 | 15.5 | 22 |
| el_02 | narrator | 11.4 | 14.6 | 14.6 | 99 |
| el_03 | farmer | 19.7 | 9.8 | 9.8 | 99 |
| el_04 | narrator | 26.9 | 11.4 | 11.4 | 99 |
| el_05 | ahab | 38.0 | 10.3 | 10.3 | 99 |
| el_06 | elijah | 43.0 | 11.3 | 11.3 | 99 |
| el_07 | elijah | 48.8 | 11.3 | 11.3 | 99 |
| el_08 | narrator | 56.3 | 10.2 | 10.2 | 99 |
| el_09 | elijah | 59.1 | 13.4 | 13.4 | 99 |
| el_10 | narrator | 67.6 | 16.1 | 16.1 | 99 |
| el_11 | elijah | 73.9 | 14.1 | 14.1 | 99 |
| el_12 | elijah | 78.1 | 13.7 | 13.7 | 99 |
| el_13 | farmer | 85.0 | 9.6 | 9.6 | 99 |
| el_14 | baal1 | 88.8 | 8.2 | 8.2 | 99 |
| el_15 | baal1 | 92.7 | 9.7 | 10.3 | 19 |
| el_16 | baal2 | 95.1 | 10.7 | 10.9 | 24 |
| el_17 | narrator | 102.1 | 12.1 | 12.1 | 99 |
| el_18 | elijah | 110.4 | 10.4 | 10.4 | 99 |
| el_19 | elijah | 115.5 | 15.3 | 15.3 | 99 |
| el_20 | baal2 | 119.1 | 15.3 | 15.3 | 99 |
| el_21 | narrator | 122.4 | 10.3 | 10.3 | 99 |
| el_22 | elijah | 133.0 | 17.6 | 17.6 | 99 |
| el_23 | narrator | 135.2 | 11.8 | 12.1 | 24 |
| el_24 | narrator | 143.4 | 10.8 | 10.8 | 99 |
| el_25 | elijah | 150.7 | 23.4 | 23.4 | 99 |
| el_26 | farmer | 157.3 | 12.3 | 12.3 | 99 |
| el_27 | elijah | 165.3 | 10.6 | 10.6 | 99 |
| el_28 | elijah | 168.2 | 9.3 | 9.3 | 99 |
| el_29 | narrator | 171.1 | 11.2 | 11.2 | 99 |
| el_30 | elijah | 178.9 | 17.0 | 17.0 | 99 |
| el_31 | elijah | 187.7 | 13.1 | 13.1 | 99 |
| el_32 | narrator | 200.1 | 11.3 | 12.4 | 18 |
| el_33 | narrator | 203.0 | 13.1 | 13.1 | 99 |
| el_34 | narrator | 213.0 | 11.5 | 11.5 | 99 |
| el_35 | farmer | 216.1 | 11.7 | 11.7 | 99 |
| el_36 | narrator | 223.0 | 14.8 | 14.8 | 99 |
| el_37 | farmer | 235.1 | 9.2 | 10.2 | 16 |
| el_38 | narrator | 239.6 | 15.1 | 15.6 | 25 |
| **median** | | | **11.6** | | |
| **worst 3** | | | **el_14 8.2, el_37 9.2, el_28 9.3** | | |
<!-- margin:end -->
<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `dry_land` | x0.53 | +0.00 | 0 | 58.8 ≥ 35.2 | -4.4 |
| `king_and_prophet` | x0.489 | +0.00 | 0 | 56.5 ≥ 39.0 | -6.7 |
| `choose` | x0.702 | +0.00 | 0 | 42.5 ≥ 26.4 | -8.0 |
| `the_test` | x0.378 | +0.00 | 0 | 48.9 ≥ 31.5 | -3.1 |
| `baal_dance` | x0.406 | +0.00 | 0 | 44.2 ≥ 23.9 | -2.8 |
| `louder` | x0.431 | +0.00 | 0 | 53.2 ≥ 33.3 | -3.5 |
| `twelve_stones` | x0.385 | +0.00 | 0 | 49.9 ≥ 27.4 | -4.9 |
| `water_three` | x0.629 | +0.00 | 0 | 57.7 ≥ 39.8 | -6.3 |
| `prayer` | x0.419 | +0.00 | 0 | 50.6 ≥ 27.5 | -2.8 |
| `fire` | x0.471 | +0.00 | 0 | 38.7 ≥ 20.4 | -3.6 |
| `the_lord_is_god` | x0.423 | +0.00 | 0 | 39.1 ≥ 16.4 | -5.9 |
| `rain_finale` | x0.374 | +0.00 | 0 | 56.6 ≥ 40.6 | -1.6 |
<!-- checks:end -->
