# The Tower of Babel — music and sound effects (Music + SFX role)

`python3 tools/story/music_babel.py` (runs `music_saul.py` as a module re-pointed at this pack; engine `music_kit.py`).
Tables between the markers are rewritten by the script on every run. Three cues carry this pack's own original **tower theme** (a tune that climbs like stacked bricks, D-E-F#-A /
B-A-B-D, and steps back home): `big_plan`, `proud` (horn, tuba oom-pah, xylophone "bricks") and `finale` (flute,
harp, choir). The other nine re-use the Saul pack's compositions by mood (our own music, nothing from any film).

| Cue | Re-uses (Saul pack) | Why |
|---|---|---|
| `one_people` | `barnabas` (warm 6/8, D major) | the arrival: wide and friendly |
| `bricks` | `new_saul` (skipping D major) | cheerful work |
| `big_plan`, `proud` | **original tower theme**, pompous | the chief's showing off |
| `building` | `road` (trudging march, puffing bassoon) | carrying bricks |
| `god_sees` | `light` (shimmer, choir, then the warm theme) | God comes down, wonder not fear |
| `muddle`, `muddle2` | `basket` (tiptoe, comic) | the mixed-up words |
| `work_stops` | `dark_walk` (broken-off cello) | the work stops |
| `babel` | `three_days` (soft, unresolved) | the name "Babel" |
| `scatter` | `baptism` (gentle D major) | goodbyes |
| `finale` | **original tower theme**, glad | moral and waving |

## Music cues

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `one_people` | 0.00 | 25.22 | 28.28 | 56.82 | 31.04–36.86 (3 bars on D) | D major | 13 × 185.6 (6/8) | -20.0 / -24.5 | -3.2 | re-uses Saul's `barnabas` composition |
| `bricks` | 25.22 | 15.63 | 20.05 | 44.18 | 20.84–26.05 (3 bars on D) | D major | 9 × 138.2 (4/4) | -19.7 / -24.2 | -6.6 | re-uses Saul's `new_saul` composition |
| `big_plan` | 40.85 | 24.20 | 24.70 | 50.90 | 29.04–33.88 (2 bars on D) | D major | 10 × 99.2 (4/4) | -20.0 / -24.5 | -6.5 | original Babel tower theme (climbing D-E-F#-A), horn + tuba, pompous |
| `building` | 65.05 | 15.81 | 18.99 | 44.66 | 21.08–26.35 (2 bars on Dm) | D minor | 6 × 91.1 (4/4) | -20.0 / -24.5 | -4.4 | re-uses Saul's `road` composition |
| `proud` | 80.86 | 16.02 | 16.88 | 36.83 | 20.60–25.17 (2 bars on D) | D major | 7 × 104.9 (4/4) | -20.0 / -24.5 | -7.0 | original Babel tower theme (climbing D-E-F#-A), horn + tuba, pompous |
| `god_sees` | 96.88 | 21.95 | 21.96 | 46.40 | 26.34–30.73 (1 bar on D) | D add9 -> D major | 5 × 54.7 (4/4) | -20.0 / -24.5 | -5.4 | re-uses Saul's `light` composition |
| `muddle` | 118.83 | 20.24 | 20.84 | 45.87 | 26.02–31.81 (2 bars on D) | D minor -> D major | 7 × 83.0 (4/4) | -20.4 / -24.9 | -2.8 | re-uses Saul's `basket` composition |
| `muddle2` | 139.07 | 12.54 | 15.00 | 40.12 | 18.81–25.08 (2 bars on D) | D minor -> D major | 4 × 76.6 (4/4) | -20.4 / -24.9 | -1.3 | re-uses Saul's `basket` composition |
| `work_stops` | 151.61 | 12.57 | 13.20 | 31.83 | 16.76–20.95 (1 bar on Dm) | D minor | 3 × 57.3 (4/4) | -21.0 / -25.5 | -7.5 | re-uses Saul's `dark_walk` composition |
| `babel` | 164.18 | 12.38 | 12.38 | 31.39 | 16.51–20.63 (1 bar on Asus) | D major -> Asus | 3 × 58.2 (4/4) | -21.0 / -25.5 | -6.1 | re-uses Saul's `three_days` composition |
| `scatter` | 176.56 | 17.39 | 18.20 | 41.63 | 21.74–26.08 (2 bars on D) | D major | 8 × 110.4 (4/4) | -20.0 / -24.5 | -3.0 | re-uses Saul's `baptism` composition |
| `finale` | 193.95 | 32.53 | 34.07 | 62.14 | 37.95–43.37 (2 bars on D) | D major | 12 × 88.5 (4/4) | -19.5 / -24.0 | -2.7 | original Babel tower theme (climbing D-E-F#-A), flute + harp + choir, glad |
<!-- cues:end -->

## Loop checks

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `one_people` | x0.24 | +0.00 | 0 | 56.8 ≥ 37.4 | -3.2 |
| `bricks` | x0.435 | +0.00 | 0 | 44.2 ≥ 26.7 | -6.7 |
| `big_plan` | x0.544 | +0.00 | 0 | 50.9 ≥ 32.7 | -6.5 |
| `building` | x0.321 | +0.00 | 0 | 44.7 ≥ 25.3 | -4.4 |
| `proud` | x0.248 | +0.00 | 0 | 36.8 ≥ 22.5 | -7.0 |
| `god_sees` | x0.545 | +0.00 | 0 | 46.4 ≥ 29.1 | -5.4 |
| `muddle` | x0.426 | +0.00 | 0 | 45.9 ≥ 27.7 | -2.8 |
| `muddle2` | x0.444 | +0.00 | 0 | 40.1 ≥ 20.1 | -1.3 |
| `work_stops` | x0.528 | +0.00 | 0 | 31.8 ≥ 17.8 | -7.5 |
| `babel` | x0.539 | +0.00 | 0 | 31.4 ≥ 16.7 | -6.2 |
| `scatter` | x0.298 | +0.00 | 0 | 41.6 ≥ 24.3 | -3.0 |
| `finale` | x0.304 | +0.00 | 0 | 62.1 ≥ 44.9 | -2.7 |
<!-- checks:end -->

## Sound effects

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `appear_chime` | 1.50 | one-shot | -3.0 | -3.0 | -13.6 | -11 | Saul's appear_chime (warm bells D6 F#6 A6 D7); 1.5 s |
| `build_pop` | 0.40 | one-shot | -3.0 | -3.0 | -18.1 | -9 | Saul's basket_land (round 130 Hz bump + knock + rustle) as the tier pop; 0.4 s |
| `fire_crackle` | 2.40 | one-shot | -3.0 | -2.9 | -26.1 | -12 | kiln fire: low band-passed roar + 14 sparse crackles; 2.4 s |
| `sit_thud` | 0.40 | one-shot | -3.0 | -3.0 | -17.2 | -10 | Saul's sit_thud (soft comic bump); 0.4 s |
| `sparkle_up` | 1.20 | one-shot | -3.0 | -3.0 | -14.6 | -11 | Saul's sparkle_up (nine rising bell pings); 1.2 s |
| `swirl` | 1.50 | one-shot | -3.0 | -3.0 | -17.8 | -8 | Saul's light_whoosh (warm rising shimmer) as the words get mixed up; 1.5 s |
<!-- sfx:end -->

## In-cue hits

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `god_sees` | sfx `appear_chime` | 0.60 | 0.60 | +0.0 |
| `finale` | sfx `sparkle_up` | 31.13 | 25.23 | -5.9 |
| `finale` | fx `golden_rays` | 13.88 | 15.42 | +1.5 |
<!-- hits:end -->

## Voice over the bed

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| bb_01 | narrator | 0.8 | 14.4 | 14.4 | 99 |
| bb_02 | narrator | 14.1 | 10.8 | 10.8 | 99 |
| bb_03 | boss | 20.3 | 9.3 | 9.3 | 99 |
| bb_04 | brick | 26.0 | 12.0 | 12.2 | 27 |
| bb_05 | mixer | 31.7 | 12.0 | 12.0 | 99 |
| bb_06 | narrator | 35.5 | 11.0 | 11.0 | 99 |
| bb_07 | boss | 43.5 | 12.2 | 12.2 | 99 |
| bb_08 | boss | 51.0 | 11.7 | 11.7 | 99 |
| bb_09 | brick | 55.8 | 10.4 | 10.4 | 99 |
| bb_10 | boss | 61.1 | 9.9 | 9.9 | 99 |
| bb_11 | narrator | 65.8 | 16.6 | 19.1 | 20 |
| bb_12 | stocky | 70.3 | 10.0 | 10.0 | 99 |
| bb_13 | lanky | 77.0 | 9.3 | 9.3 | 99 |
| bb_14 | boss | 86.2 | 13.1 | 13.1 | 99 |
| bb_15 | narrator | 90.7 | 11.3 | 11.3 | 99 |
| bb_16 | narrator | 98.1 | 11.2 | 11.6 | 22 |
| bb_17 | god | 104.8 | 11.9 | 11.9 | 99 |
| bb_18 | god | 112.3 | 11.7 | 11.7 | 99 |
| bb_19 | boss | 120.4 | 10.8 | 10.8 | 70 |
| bb_20 | lanky | 122.6 | 16.0 | 16.0 | 99 |
| bb_21 | boss | 125.5 | 16.4 | 16.4 | 99 |
| bb_22 | stocky | 127.6 | 16.7 | 16.7 | 99 |
| bb_23 | mixer | 130.0 | 13.1 | 13.1 | 99 |
| bb_24 | strong | 133.0 | 9.0 | 9.0 | 99 |
| bb_25 | brick | 135.8 | 15.6 | 15.6 | 99 |
| bb_26 | narrator | 139.7 | 14.2 | 14.2 | 99 |
| bb_27 | boss | 145.6 | 9.7 | 9.7 | 99 |
| bb_28 | narrator | 152.6 | 12.5 | 12.5 | 99 |
| bb_29 | boss | 160.7 | 15.6 | 15.6 | 99 |
| bb_30 | narrator | 165.2 | 12.8 | 12.8 | 99 |
| bb_31 | lanky | 177.4 | 8.3 | 8.3 | 99 |
| bb_32 | stocky | 179.2 | 8.6 | 8.6 | 99 |
| bb_33 | mixer | 180.6 | 12.4 | 12.4 | 99 |
| bb_34 | strong | 181.8 | 11.1 | 11.1 | 99 |
| bb_35 | brick | 184.1 | 12.6 | 12.6 | 99 |
| bb_36 | narrator | 186.4 | 12.1 | 12.1 | 99 |
| bb_37 | boss | 194.9 | 9.9 | 9.9 | 99 |
| bb_38 | brick | 200.7 | 10.8 | 10.8 | 99 |
| bb_39 | narrator | 208.3 | 13.8 | 13.8 | 99 |
| **median** | | | **11.9** | | |
| **worst 3** | | | **bb_31 8.3, bb_32 8.6, bb_24 9.0** | | |
<!-- margin:end -->

## Preview mix

<!-- preview:start -->
Last run: 229.48 s, -17.4 LUFS, -1.4 dBTP; zh voice clips present: 39/39; timeline `timedFrom`: voices.
<!-- preview:end -->

## Listen first / weak

- Nobody has listened; all judgements are measurements.
- The re-used cues were composed for Saul's scenes: in-cue hits look for Saul's line ids, which do not exist here, so
  they fall back to proportional positions (e.g. `muddle` = Saul's `basket`: its "gate" change lands at a default beat,
  not on a Babel line).
- `god_sees` carries the Real Miracles "Jesus theme" (inside Saul's `light`); for an Old Testament scene the owner may
  prefer a different theme.
- Rendered on the estimate timeline if the voices were not finished: re-run after `build_timeline.py babel`.
