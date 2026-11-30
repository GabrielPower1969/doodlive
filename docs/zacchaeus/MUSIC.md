# Zacchaeus — music and sound effects

Script: `tools/story/music_zacchaeus.py` (runs `music_saul.py` as a module, like `music_babel.py`). Re-run after any
re-time: `python3 tools/story/music_zacchaeus.py` (or `--skip-music --skip-sfx` for the preview mix only). All music is
DoodLive's own; nothing from any film.

## Themes

- **COUNT** (new): 1-2-3 up the scale and a coin pocketed with a little flick. Sly on pizzicato + xylophone for the
  coins he keeps (`lonely_coins`), generous on flute + harp + strings when he counts them back four times
  (`four_times`): the music tells the change of heart, like the counting lines zc_02 → zc_26.
- **CLIMB** (new): a scale step per beat, hand over hand, ending on a held "ta-da" chord with a harp glissando (`climb`).
- **JESUS** (shared, `music_miracles.py`, unchanged): `seek_and_save` on flute over harp and strings; `jesus_comes`
  re-uses Saul's `light` (which also carries the JESUS theme).
- Re-used by mood (Saul pack compositions, re-seeded): `jericho_morning` (barnabas, warm 6/8), `news_runs` and
  `down_with_joy` (new_saul, skipping D major), `too_short` (basket, tiptoe comedy), `my_name` (three_days, the hush),
  `a_new_heart` (baptism), `finale` (finale).

## Cues

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `jericho_morning` | 0.00 | 12.63 | 17.20 | 42.19 | 18.04–23.46 (3 bars on D) | D major | 7 × 199.5 (6/8) | -20.0 / -24.5 | -3.3 | re-uses Saul's `barnabas` composition |
| `lonely_coins` | 12.63 | 26.69 | 27.53 | 51.43 | 31.14–35.59 (2 bars on D) | D major | 12 × 107.9 (4/4) | -21.0 / -25.5 | -2.8 | original (2026-11-30): COUNT motif, sly: pizzicato + xylophone plink |
| `news_runs` | 39.32 | 10.43 | 10.90 | 33.79 | 15.64–20.86 (3 bars on D) | D major | 6 × 138.1 (4/4) | -20.0 / -24.5 | -6.2 | re-uses Saul's `new_saul` composition |
| `too_short` | 49.75 | 14.83 | 18.06 | 41.06 | 20.76–26.69 (2 bars on D) | D minor -> D major | 5 × 80.9 (4/4) | -20.0 / -24.6 | -2.7 | re-uses Saul's `basket` composition |
| `climb` | 64.58 | 12.61 | 15.39 | 36.13 | 16.81–21.02 (2 bars on D) | D major | 6 × 114.2 (4/4) | -19.8 / -24.3 | -1.9 | original (2026-11-30): CLIMB: a scale step per beat, hand over hand, a held 'ta-da' chord |
| `jesus_comes` | 77.19 | 13.09 | 13.09 | 33.04 | 17.45–21.82 (1 bar on D) | D add9 -> D major | 3 × 55.0 (4/4) | -20.0 / -24.5 | -4.9 | re-uses Saul's `light` composition |
| `my_name` | 90.28 | 7.29 | 11.05 | 38.95 | 14.58–21.87 (2 bars on Asus) | D major -> Asus | 2 × 65.8 (4/4) | -21.0 / -25.5 | -7.7 | re-uses Saul's `three_days` composition |
| `down_with_joy` | 97.57 | 12.06 | 12.80 | 35.23 | 17.23–22.40 (3 bars on D) | D major | 7 × 139.3 (4/4) | -20.0 / -24.5 | -6.9 | re-uses Saul's `new_saul` composition |
| `a_new_heart` | 109.63 | 17.90 | 19.25 | 42.77 | 22.38–26.85 (2 bars on D) | D major | 8 × 107.3 (4/4) | -20.6 / -25.1 | -4.7 | re-uses Saul's `baptism` composition |
| `four_times` | 127.53 | 11.09 | 12.71 | 31.33 | 15.53–19.96 (2 bars on D) | D major | 5 × 108.2 (4/4) | -19.8 / -24.3 | -5.9 | original (2026-11-30): COUNT motif, generous: flute + harp + strings + taps |
| `seek_and_save` | 138.62 | 8.55 | 8.92 | 28.15 | 12.82–17.10 (1 bar on D) | D major | 2 × 56.1 (4/4) | -20.8 / -25.3 | -6.6 | original (2026-11-30): the shared JESUS theme, flute + harp + strings |
| `finale` | 147.17 | 18.52 | 23.45 | 45.71 | 22.64–26.75 (2 bars on D) | D major | 9 × 116.6 (4/4) | -19.5 / -24.1 | -3.3 | re-uses Saul's `finale` composition |
<!-- cues:end -->

## Sound effects

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `coin_clink` | 1.20 | one-shot | -3.0 | -3.0 | -15.3 | -10 | three coins on a table: inharmonic metal partials + a soft wood knock; 1.2 s |
| `coin_shower` | 2.40 | one-shot | -3.0 | -3.0 | -13.2 | -9 | 40 thinning coin clinks + the kit sparkle at -9 dB; 2.4 s |
| `crowd_murmur` | 4.00 | one-shot | -3.0 | -3.0 | -19.2 | -14 | wordless crowd murmur swelling in and settling; 4 s |
| `hop_land` | 0.40 | one-shot | -3.0 | -3.0 | -17.8 | -10 | Saul's sit_thud (soft comic bump); 0.4 s |
| `leaves_rustle` | 1.60 | one-shot | -3.0 | -2.9 | -17.9 | -11 | three band-passed noise swishes (1.8-7 kHz); 1.6 s |
| `street_bustle` | 6.00 | one-shot | -3.0 | -3.0 | -17.9 | -16 | far crowd murmur (14 formant-noise voices) + Saul's march_steps at -12 dB; 6 s |
<!-- sfx:end -->

## Preview

<!-- preview:start -->
Last run: 168.69 s, -16.9 LUFS, -1.4 dBTP; zh voice clips present: 31/31; timeline `timedFrom`: voices.
<!-- preview:end -->

## Hits and checks

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `my_name` | fx `golden_rays` | 0.00 | 0.00 | +0.0 |
<!-- hits:end -->

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| zc_01 | narrator | 0.4 | 12.4 | 13.6 | 18 |
| zc_02 | zacchaeus | 8.4 | 8.8 | 8.8 | 99 |
| zc_03 | narrator | 12.9 | 12.5 | 12.5 | 99 |
| zc_04 | seller1 | 20.6 | 14.5 | 14.5 | 99 |
| zc_05 | zacchaeus | 24.3 | 10.5 | 10.5 | 99 |
| zc_06 | seller2 | 27.0 | 11.5 | 11.5 | 99 |
| zc_07 | narrator | 30.6 | 12.8 | 12.8 | 99 |
| zc_08 | seller1 | 39.6 | 16.0 | 21.5 | 17 |
| zc_09 | zacchaeus | 43.5 | 11.6 | 11.6 | 99 |
| zc_10 | narrator | 50.0 | 12.9 | 12.9 | 99 |
| zc_11 | zacchaeus | 59.3 | 8.5 | 8.5 | 99 |
| zc_12 | seller2 | 62.0 | 13.5 | 13.5 | 99 |
| zc_13 | zacchaeus | 64.9 | 19.2 | 19.2 | 99 |
| zc_14 | narrator | 68.7 | 16.5 | 17.5 | 23 |
| zc_15 | zacchaeus | 74.8 | 6.1 | 6.1 | 99 |
| zc_16 | narrator | 77.6 | 12.9 | 12.9 | 99 |
| zc_17 | jesus | 90.6 | 14.3 | 14.3 | 99 |
| zc_18 | zacchaeus | 94.6 | 13.7 | 13.7 | 99 |
| zc_19 | narrator | 99.0 | 20.6 | 23.2 | 24 |
| zc_20 | seller1 | 103.3 | 10.5 | 10.5 | 99 |
| zc_21 | seller2 | 106.8 | 10.3 | 10.3 | 99 |
| zc_22 | narrator | 110.0 | 11.1 | 11.1 | 99 |
| zc_23 | zacchaeus | 120.4 | 15.5 | 15.5 | 99 |
| zc_24 | zacchaeus | 124.5 | 14.0 | 14.0 | 99 |
| zc_25 | seller1 | 128.0 | 8.3 | 10.5 | 12 |
| zc_26 | zacchaeus | 130.9 | 10.8 | 10.8 | 99 |
| zc_27 | seller2 | 134.8 | 12.1 | 12.1 | 99 |
| zc_28 | jesus | 139.0 | 12.8 | 12.8 | 99 |
| zc_29 | jesus | 142.0 | 13.5 | 13.5 | 99 |
| zc_30 | narrator | 147.7 | 12.6 | 12.6 | 99 |
| zc_31 | narrator | 155.2 | 13.5 | 13.5 | 99 |
| **median** | | | **12.8** | | |
| **worst 3** | | | **zc_15 6.1, zc_25 8.3, zc_11 8.5** | | |
<!-- margin:end -->

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `jericho_morning` | x0.349 | +0.00 | 0 | 42.2 ≥ 23.0 | -3.3 |
| `lonely_coins` | x0.464 | +0.00 | 0 | 51.4 ≥ 36.4 | -2.8 |
| `news_runs` | x0.589 | +0.00 | 0 | 33.8 ≥ 14.8 | -6.2 |
| `too_short` | x0.401 | +0.00 | 0 | 41.1 ≥ 24.1 | -2.7 |
| `climb` | x0.568 | +0.00 | 0 | 36.1 ≥ 20.6 | -1.9 |
| `jesus_comes` | x0.392 | +0.00 | 0 | 33.0 ≥ 17.6 | -5.0 |
| `my_name` | x0.365 | +0.00 | 0 | 39.0 ≥ 15.0 | -7.7 |
| `down_with_joy` | x0.446 | +0.00 | 0 | 35.2 ≥ 17.2 | -6.9 |
| `a_new_heart` | x0.295 | +0.00 | 0 | 42.8 ≥ 25.6 | -4.8 |
| `four_times` | x0.501 | +0.00 | 0 | 31.3 ≥ 17.1 | -5.9 |
| `seek_and_save` | x0.239 | +0.00 | 0 | 28.1 ≥ 12.2 | -6.6 |
| `finale` | x0.339 | +0.00 | 0 | 45.7 ≥ 31.1 | -3.3 |
<!-- checks:end -->

## Listen first

- `climb` against the (future) climb_up clip: the held chord should land when he sits on the branch.
- `lonely_coins` under zc_03: the counting must stay under the narrator (voice over bed median 12.7 dB; worst zc_15
  6.1 dB, zc_25 8.2 dB, zc_11 8.5 dB in the first preview).
