# Paul and the Big Storm — music and sound effects

Script: `tools/story/music_paul.py` (runs `music_saul.py` as a module, exactly like `music_nativity.py`: the shared
engine `music_kit.py`, the loop sections, loudness, the `cues.json` / `mix.json` formats and the preview mix are
Saul's; nativity's loop hand-over fix in `render_cue` is carried over unchanged; every cue and effect is new).
Re-run after any re-time of the timeline: `python3 tools/story/music_paul.py` (about 2 minutes; scratch in
`/tmp/music_pj/paul`, removed at exit), or `--skip-music --skip-sfx` for the preview mix and this page only. Sections
inside a cue follow the line ids (`pl_xx`) and the effects (`wood_crunch`, `crash_wave`, `snake_hiss`, `fire_flare`,
`sparkle_up`, `angel_shimmer`, `bread_break`, `cargo_splash`), so a re-time moves them.

## Origin and licence

- **Every melody is original**, written for this pack on 2026-12-02, except the angel's four-bar call in
  `night_angel`, which is the first half of *The First Christmas*'s GLORIA theme (also ours): the same angel, the same
  call. Nothing quotes or paraphrases a sea shanty, hymn, children's song or film tune; the reference viewing lent
  mood only (R6).
- Checked by scale degree against the openings of *Drunken Sailor*, *My Bonnie Lies over the Ocean*, *Blow the Man
  Down*, *The Wellerman*, *Sailor's Hornpipe*, *Bobby Shafto*, *Row, Row, Row Your Boat*, *Skye Boat Song*, *Michael,
  Row the Boat Ashore*, *Kumbaya*, *Jamaica Farewell*, *Day-O*, *The Star-Spangled Banner*, *Taps*, *Amazing Grace*,
  *Away in a Manger*, *Joy to the World* and the *Pirates of the Caribbean* theme (a D-minor 6/8 film tune: the storm's
  HERO call is an arpeggio in a dotted 4/4, not its stepwise 5-7-1-1 figure). Two first drafts were rewritten
  (2026-12-02): ISLAND opened 1-3-5-3-5-6-5 (*Michael, Row the Boat Ashore*, note for note), and PROMISE opened with a
  dotted 5-3-1 and its second phrase ran 5-3-1-2-3-5-8 (*The Star-Spangled Banner*'s opening with one passing note).
  SAIL's second bar falls 4-2-7-5 over the dominant, a common shape (*Bobby Shafto* falls 2-2-7-5), but its opening
  1-3-5-3 arpeggio in a 6/8 long-short lilt is its own.
- **Engine and licence (R7)**: our own engine only. The script writes MIDI and renders it with FluidSynth through the
  macOS `gs_instruments.dls` bank, as every DoodLive pack does, with our own synthetic convolution hall. The effects
  are synthesised in numpy (sines, noise, resonators, formant voices); `crowd_cheer` is the kit's own `sfx_cheer`,
  `sparkle_up` is Saul's `sfx_sparkle_up`, `angel_shimmer` is nativity's recipe. No samples, loops or recordings from
  anyone else.

## Themes

| Theme | Key / meter | Notes (scale degrees) | Where |
|---|---|---|---|
| **SAIL** | D major, 6/8, 8 bars | D-F#-A-F# · G-E-C#-A · B-D-G-F# · E-A ‖ D-F#-A-B · A-F#-D-B · A-C#-E-G · F#-D (1-3-5-3 · 4-2-7-5 · 6-1-4-3 · 2-5 ‖ 1-3-5-6 · 5-3-1-6 · 5-7-2-4 · 3-1), on D · A7 · G · A ‖ D · D-Bm · A7 · D. A rolling broken chord in a long-short lilt, like a ship on the swell. | the voyage (`to_rome`), "Land!" (`aground`), the full band in `promise_finale` |
| **HERO** | D minor, dotted 4/4 | SAIL's head in minor, lurching: D-F-A-F · G-E-C#-A · Bb-D-G-F · E-A | the storm's horn call (`big_storm`) |
| **PROMISE** | G major, 4/4, 8 bars | D-B-G-A · B-C-D · E-D-C-A · B-A ‖ D-B-G-A · B-E-D-G' · F#-E-D-A · G (5-3-1-2 · 3-4-5 · 6-5-4-2 · 3-2 ‖ 5-3-1-2 · 3-6-5-8 · 7-6-5-2 · 1). It falls and climbs back up, like a promise kept. **PROMISE68** = its second half in 6/8. | Paul's "You will tell about Me in Rome" (`brave_paul`), the whole tune in `take_heart`, the dawn hymn (`bread_at_dawn`), "God kept His promise!" (`all_safe`), Paul's answer in `snake_fire`, the healing, Paul's last words (`promise_finale`, 6/8) |
| **ISLAND** | G major, 4/4, 4 bars | G-G-B-D · D-E · D-B-C-A-B · A-A-C-E · E-F# · G'-D-B-G (the third bar is the first a step up, calypso-style) on marimba, nylon off-beats, congas | Malta's welcome (`all_safe`), the fire (`snake_fire`) |
| **JULIUS** | G / D, 4/4 (and 6/8) | G-B-D-G'-D · E-D-B: a short horn call | the centurion (`brave_paul`, `the_warning`, `aground`) |
| **BOAST** | D major | staccato bassoon "ho-ho-ho": A-D-F#-A-D' · B-A-G-F#-E-C#-D, with a xylophone "ha-ha" | the captain (`the_warning`) |

Palette: flute, accordion off-beats, harp, pizzicato and tambourine for the voyage; cellos, horns, trombones and
timpani for the storm (a steady 126 pulse, comic-heroic; the wind, rain and thunder are effects, not music);
clarinet, choir and celesta for the night and the angel; marimba, nylon guitar and congas for Malta; bassoon for the
captain, horn for Julius. Nothing frightening lasts more than a bar or two (R8).

## Cues

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `to_rome` | 0.00 | 15.88 | 18.20 | 42.20 | 21.84–27.79 (3 bars on D) | D major | 8 × 181.4 (6/8) | -20.0 / -24.5 | -4.5 | SAIL (6/8) on flute over the rolling band (harp, pizz, accordion off-beats, strings); a cello takes the tune under 'Paul was locked up'. |
| `brave_paul` | 15.88 | 21.76 | 22.10 | 48.44 | 26.60–31.43 (2 bars on G) | G major | 9 × 99.3 (4/4) | -20.0 / -24.5 | -5.8 | Soft on-board march (pizz, hand drum, harp); JULIUS's horn call; the PROMISE theme's second half rises on violins + flute for Paul's promise. |
| `the_warning` | 37.64 | 25.34 | 29.19 | 56.00 | 30.97–36.60 (2 bars on A) | B minor -> D minor (ends on A) | 9 × 85.2 (4/4) | -20.3 / -24.8 | -5.6 | Autumn clarinet (Bm); Paul's warning on cello; the captain's staccato bassoon BOAST + xylophone 'ha-ha'; Julius's call, then SAIL in D minor on low strings, ending on A. |
| `big_storm` | 62.98 | 28.58 | 29.29 | 59.66 | 34.30–40.01 (3 bars on Dm) | D minor | 15 × 126.0 (4/4) | -19.5 / -24.0 | -3.1 | Driving cello ostinato, timpani, violin swirls, horns on HERO (SAIL head in D minor); trombone 'heave-ho' stabs; timpani hit on `cargo_splash`; thins to held strings + a hopeful oboe, ends on A. |
| `night_angel` | 91.56 | 18.53 | 18.75 | 50.68 | 25.94–33.35 (2 bars on D) | D minor -> D major | 5 × 64.8 (4/4) | -20.8 / -25.3 | -4.7 | Prayer in D minor (clarinet, slow harp, low strings); at `angel_shimmer` tremolo, harp glissando, choir glow in D and the angel's call on celesta + flute. |
| `take_heart` | 110.09 | 21.84 | 22.76 | 46.18 | 27.30–32.76 (2 bars on G) | G major | 8 × 87.9 (4/4) | -20.0 / -24.5 | -6.3 | The whole PROMISE theme: flute, then violins + flute 8va; bassoon 'really?' after the captain; horn doubles the tune for Julius. |
| `bread_at_dawn` | 131.93 | 25.64 | 25.64 | 53.78 | 32.05–38.46 (2 bars on G) | G major | 8 × 74.9 (4/4) | -20.6 / -25.1 | -5.7 | Dawn glints, the PROMISE first phrase as a hushed hymn (violins, string + choir chorale); after `bread_break` the second phrase bright on flute, pizz and glockenspiel. |
| `aground` | 157.57 | 19.57 | 21.38 | 45.55 | 25.44–31.31 (3 bars on A) | D major (ends on A) | 10 × 184.0 (6/8) | -19.8 / -24.3 | -2.3 | SAIL fast and bright (flute, xylophone, tambourine); `wood_crunch` stops the band (timpani bonk, bassoon slide down); tremolo Bm/F# and a roll to `crash_wave`; Julius's call over driving strings, ends on A. |
| `all_safe` | 177.14 | 22.18 | 27.02 | 54.25 | 27.11–32.04 (2 bars on G) | D major -> G major | 9 × 97.4 (4/4) | -19.6 / -24.1 | -1.6 | Harp glissandi on the splashes; PROMISE cadence big in D with choir, violins, flute, glockenspiel, timpani on 'God kept His promise!'; rain-drop celesta in G; the ISLAND tune on marimba for the welcome. |
| `snake_fire` | 199.32 | 26.80 | 32.44 | 60.57 | 31.27–35.73 (2 bars on G) | G major / E minor | 12 × 107.5 (4/4) | -20.0 / -24.5 | -4.4 | ISLAND groove; `snake_hiss`: bassoon slither + pizz in E minor, xylophone shiver; harp sweep on `fire_flare`; tick-tock waiting with a creeping clarinet; marimba run for 'He's fine!'; PROMISE close for Paul's answer. |
| `healing` | 226.12 | 20.16 | 20.16 | 49.54 | 26.88–33.60 (2 bars on G) | B minor -> G major | 6 × 71.4 (4/4) | -20.8 / -25.3 | -5.1 | Cello sigh + choir in B minor for Publius; hushed G pad for the prayer; at `sparkle_up` harp sweep, celesta and the PROMISE cadence on violins + flute. |
| `promise_finale` | 246.28 | 17.24 | 17.97 | 42.73 | 22.99–28.73 (3 bars on D) | D major | 9 × 187.9 (6/8) | -19.5 / -24.0 | -1.5 | SAIL with the whole band (flute, accordion, violins, harp, pizz, tambourine, glockenspiel); PROMISE in 6/8 with the choir for Paul's last words; held D, harp roll, glockenspiel, triangle. |
<!-- cues:end -->

## Sound effects

All one-shots are sized to their scene and peak at −3 dBFS. Three are ambience loops (whole file = seamless loop,
wrap-folded): the engine has **one** loop player, so a new loop replaces the old one, and a loop also fades when the
cue named in its `stopAtCue` starts. In this play: `waves_loop` (0 s) → replaced by `rain_loop` at `big_storm` (also
its stop cue) → the storm's rain fades over 4 s when `night_angel` starts (the storm FX's rain lasts 6 s into the
night) → `rain_loop` starts again on Malta (pl_26 + 0.6 s) and is cut when `fire_crackle` starts 6 s later (at
pl_27's end) → `fire_crackle` fades over 3 s when `healing` starts. The preview mix models exactly this.

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `angel_shimmer` | 2.40 | one-shot | -3.0 | -3.0 | -15.8 | -11 | the angel appears (music_nativity.py's recipe, the same angel): a soft D-major glow (D6 F#6 A6 E7 sines, slow attack, gentle tremolo), small bells rising D4 -> D7 (pentatonic) and a breath of air, in a hall; 2.4 s |
| `belly_pat` | 0.90 | one-shot | -3.0 | -3.0 | -18.7 | -10 | the captain pats his round belly: pat-pat ... pat (a round 105 Hz body thump with a soft skin slap), comic; 0.9 s |
| `bread_break` | 0.80 | one-shot | -3.0 | -2.8 | -19.2 | -12 | Paul breaks the loaf: a crusty tear (a soft 0.3 s rip of 0.8-3 kHz noise) dotted with two dozen tiny crust crackles (1-3 ms pops, 2-7 kHz), and a puff; 0.8 s |
| `cargo_splash` | 1.40 | one-shot | -3.0 | -3.0 | -21.9 | -11 | a sack goes over the side: a round 'ploonk' (150 -> 70 Hz), a short splash burst, foam fizz and a few droplets falling back; 1.4 s |
| `crash_wave` | 3.00 | one-shot | -3.0 | -2.7 | -18.4 | -13 | a big wave breaks over the stern: water noise swelling up (300 -> 1500 Hz band rising), a broad crash, then foam hissing away with a few drops; no low boom; 3.0 s |
| `crowd_cheer` | 4.00 | one-shot | -3.0 | -3.0 | -18.6 | -11 | 276 people cheer: the kit's crowd (22 formant voices 'yay' / 'wooo' / 'ah' with clapping hands, in a hall); 4.0 s |
| `fire_crackle` | 8.00 | whole file (seam x0.012, halves +0.47 dB), stop at `healing` | -3.0 | -2.8 | -30.7 | -14 | a beach campfire, 8 s seamless loop: a soft breathing flame (band-passed noise with a slow random level), a faint hiss, small crackles (1-3 ms pops of 2-8 kHz noise, in ones to threes) and softer low pops; wrap-folded |
| `fire_flare` | 1.50 | one-shot | -3.0 | -2.7 | -18.7 | -9 | the snake drops into the fire: a 'fwoomp' (a 70 Hz puff), a whoosh of noise opening from 400 Hz to 5 kHz in a quarter second, and a burst of crackles dying away; 1.5 s |
| `gulls` | 2.60 | one-shot | -3.0 | -3.0 | -17.3 | -18 | two far-off seagulls: a 'kyow-kyow-kyow' (f0 glides up to ~1.6 kHz and falls back, a little 55 Hz rasp) and a softer answer, high-passed and set back in the air; 2.6 s |
| `rain_loop` | 10.00 | whole file (seam x0.495, halves -0.23 dB), stop at `night_angel` | -3.0 | -2.9 | -13.2 | -20 | steady rain, 10 s seamless loop: hiss, a low wash, a patter of tiny drops and bigger plinks, slow gusts; wrap-folded |
| `snake_hiss` | 1.00 | one-shot | -3.0 | -2.4 | -15.4 | -12 | a small viper's hiss: a soft 'ssss' of 3-9 kHz noise with a little 17 Hz flutter, swelling and gone, then a tiny second 'ss'; short and a bit comic, never loud; 1.0 s |
| `sparkle_up` | 1.20 | one-shot | -3.0 | -2.9 | -14.2 | -8 | Joy: a quick rising run of nine bell pings (D6 ... A7, 70 ms apart) over a rising soft air shimmer; 1.2 s. |
| `splash_big` | 1.00 | one-shot | -3.0 | -3.0 | -21.8 | -9 | someone jumps into the sea (played three times, half a second apart): a lower 'ploonk' (120 -> 55 Hz), a splash burst and falling droplets; short so three can follow each other; 1.0 s |
| `thunder` | 3.40 | one-shot | -3.0 | -3.0 | -19.5 | -11 | thunder over the sea, rolling and a little far (child-friendly: no sharp crack): a soft-edged crack low-passed at 2.5 kHz, a rumble of low noise rolling in three waves, a gentle 45 Hz body; 3.4 s |
| `waves_loop` | 12.00 | whole file (seam x0.451, halves -0.10 dB), stop at `big_storm` | -3.0 | -3.0 | -18.2 | -23 | the open sea, 12 s seamless loop: a low wash rising and falling on a 5.3 s swell, foam hiss on each crest, soft lapping ticks against the hull; wrap-folded so the end flows into the start |
| `wind_howl` | 4.60 | one-shot | -3.0 | -3.0 | -16.3 | -14 | the wild wind rushes down: a gust of band noise swelling and falling twice, a soft whistle (a resonance gliding 450 -> 950 -> 600 Hz), never shrill; 4.6 s |
| `wood_crunch` | 1.80 | one-shot | -3.0 | -3.0 | -20.2 | -6 | the ship runs onto the sand: a groaning wooden creak (stick-slip pulses through 420 / 970 Hz), a gritty crunch of sand and timber (band noise bursts) and a round wooden thud; big but a little comic; 1.8 s |
<!-- sfx:end -->

## Preview

`assets/paul/audio/preview_mix.mp3`: the Chinese play as the engine mixes it (voice, music ducked 8 dB under each line,
effects at their `gainDb`, the single loop player).

<!-- preview:start -->
Last run: 266.52 s, -16.9 LUFS, -1.3 dBTP; zh voice clips present: 38/38; timeline `timedFrom`: voices.
<!-- preview:end -->

## Hits and checks

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `the_warning` | sfx `belly_pat` | 14.71 | 14.40 | -0.3 |
| `big_storm` | sfx `cargo_splash` | 17.17 | 17.49 | +0.3 |
| `night_angel` | sfx `angel_shimmer` | 10.01 | 10.19 | +0.2 |
| `bread_at_dawn` | sfx `bread_break` | 15.67 | 15.33 | -0.3 |
| `aground` | sfx `wood_crunch` | 4.62 | 5.65 | +1.0 |
| `aground` | sfx `crash_wave` | 11.71 | 10.42 | -1.3 |
| `all_safe` | sfx `splash_big` | 0.10 | 0.10 | -0.0 |
| `all_safe` | sfx `splash_big` | 0.60 | 0.60 | -0.0 |
| `all_safe` | sfx `splash_big` | 1.10 | 1.10 | -0.0 |
| `snake_fire` | sfx `snake_hiss` | 6.11 | 7.31 | +1.2 |
| `snake_fire` | sfx `fire_flare` | 9.64 | 11.65 | +2.0 |
| `healing` | sfx `sparkle_up` | 10.86 | 10.15 | -0.7 |
| `night_angel` | fx `descend_light` | 10.01 | 10.19 | +0.2 |
| `all_safe` | fx `golden_rays` | 6.95 | 9.36 | +2.4 |
| `healing` | fx `golden_rays` | 10.86 | 10.15 | -0.7 |
<!-- hits:end -->

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| pl_01 | narrator | 0.4 | 12.6 | 13.0 | 23 |
| pl_02 | narrator | 8.9 | 11.8 | 12.0 | 25 |
| pl_03 | narrator | 16.2 | 18.3 | 19.1 | 26 |
| pl_04 | julius | 23.4 | 11.1 | 11.3 | 25 |
| pl_05 | paul | 29.6 | 10.0 | 10.1 | 25 |
| pl_06 | narrator | 37.9 | 11.7 | 11.9 | 25 |
| pl_07 | paul | 45.7 | 11.3 | 11.5 | 25 |
| pl_08 | skipper | 52.2 | 11.4 | 12.0 | 20 |
| pl_09 | julius | 59.8 | 13.8 | 14.1 | 25 |
| pl_10 | narrator | 63.6 | 9.8 | 11.0 | 16 |
| pl_11 | skipper | 73.8 | 9.7 | 10.0 | 21 |
| pl_12 | narrator | 80.2 | 13.4 | 14.7 | 19 |
| pl_13 | narrator | 92.2 | 11.1 | 12.0 | 18 |
| pl_14 | gabriel | 103.5 | 11.4 | 11.4 | 46 |
| pl_15 | paul | 110.5 | 13.9 | 13.9 | 99 |
| pl_16 | paul | 117.8 | 13.3 | 13.3 | 99 |
| pl_17 | skipper | 122.9 | 10.6 | 10.6 | 99 |
| pl_18 | julius | 126.7 | 10.7 | 10.7 | 99 |
| pl_19 | narrator | 132.3 | 13.5 | 13.5 | 99 |
| pl_20 | paul | 141.1 | 13.1 | 13.2 | 28 |
| pl_21 | narrator | 148.5 | 10.4 | 11.0 | 19 |
| pl_22 | skipper | 158.0 | 9.5 | 9.5 | 99 |
| pl_23 | narrator | 162.7 | 14.7 | 15.3 | 24 |
| pl_24 | julius | 171.4 | 13.3 | 13.3 | 49 |
| pl_25 | narrator | 177.7 | 9.1 | 9.4 | 21 |
| pl_26 | paul | 184.8 | 10.0 | 11.4 | 15 |
| pl_27 | narrator | 187.1 | 18.3 | 20.2 | 23 |
| pl_28 | publius | 194.6 | 16.4 | 16.6 | 31 |
| pl_29 | narrator | 199.7 | 14.6 | 15.1 | 25 |
| pl_30 | publius | 206.5 | 10.2 | 10.9 | 18 |
| pl_31 | narrator | 210.6 | 12.7 | 12.8 | 32 |
| pl_32 | publius | 217.1 | 11.0 | 11.1 | 32 |
| pl_33 | paul | 220.7 | 9.4 | 9.5 | 31 |
| pl_34 | publius | 226.5 | 17.4 | 17.4 | 41 |
| pl_35 | paul | 233.2 | 17.4 | 17.4 | 99 |
| pl_36 | narrator | 237.8 | 11.4 | 11.4 | 34 |
| pl_37 | narrator | 246.7 | 14.7 | 14.7 | 99 |
| pl_38 | paul | 254.3 | 10.7 | 10.7 | 99 |
| **median** | | | **11.5** | | |
| **worst 3** | | | **pl_25 9.1, pl_33 9.4, pl_22 9.5** | | |
<!-- margin:end -->

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `to_rome` | x0.574 | +0.00 | 0 | 42.2 ≥ 24.3 | -4.6 |
| `brave_paul` | x0.53 | +0.00 | 0 | 48.4 ≥ 29.3 | -5.8 |
| `the_warning` | x0.411 | +0.00 | 0 | 56.0 ≥ 38.5 | -5.7 |
| `big_storm` | x0.502 | +0.00 | 0 | 59.7 ≥ 38.7 | -3.1 |
| `night_angel` | x0.291 | +0.00 | 0 | 50.7 ≥ 25.0 | -4.7 |
| `take_heart` | x0.295 | +0.00 | 0 | 46.2 ≥ 30.2 | -6.3 |
| `bread_at_dawn` | x0.388 | +0.00 | 0 | 53.8 ≥ 33.9 | -5.7 |
| `aground` | x0.37 | +0.00 | 0 | 45.6 ≥ 28.4 | -2.3 |
| `all_safe` | x0.137 | +0.00 | 0 | 54.3 ≥ 35.7 | -1.6 |
| `snake_fire` | x0.139 | +0.00 | 0 | 60.6 ≥ 42.8 | -4.4 |
| `healing` | x0.5 | +0.00 | 0 | 49.5 ≥ 26.8 | -5.1 |
| `promise_finale` | x0.466 | +0.00 | 0 | 42.7 ≥ 24.0 | -1.5 |
<!-- checks:end -->

## How it sits under the voices

- Every cue is composed for its section of the play as the phone runs it in Chinese and continues after its cadence
  into a quiet loop section on its last chord (`loopStart`–`loopEnd` in `cues.json`), so a longer English line never
  runs the music out. Composed span −20 LUFS (±1: the night, the dawn and the healing at −20.6 to −20.8, the storm,
  "not one was lost" and the finale at −19.5 / −19.6), loop section 4.5 dB under it.
- The engine ducks music 8 dB under every line; on top of that the score has Saul's speech pocket (−1.5 dB at 900 Hz,
  −3.5 dB at 2.4 kHz) and breathes 7 dB lower under the story than on the finale's last chord. No mid-cue swells:
  almost every hit (`wood_crunch`, `crash_wave`, `snake_hiss`) sits within a second of a line. Extra dips under the
  lines that measured worst in the first full zh preview: pl_26 −5 dB ("God kept His promise!" sits on the PROMISE
  cadence with choir; 6.4 dB over the bed before, 9.7 after), pl_33 −3 dB, pl_11 −2.5 dB (the captain shouting over
  the storm). `crowd_cheer` is shaped (1.5 s hold, then a 0.9 s decay) because its first use runs into pl_26.
- Effect levels (`gainDb`) were set from the same engine mix: each effect against the score over its own loud frames
  (100 Hz–6 kHz) lands within about −5…+4 dB (waves +2 under the quiet opening, `fire_crackle` −12, the second
  `rain_loop` −9).
- `the_warning`, `big_storm` and `aground` end on an A chord (and loop on it) so the next cue arrives as a
  resolution; every other cue ends on its tonic.

## Listen first

1. `big_storm` (pl_10–pl_12): the storm must feel like an adventure, not a fright. The cello ostinato, timpani and
   horns run at full tilt for ~20 s under `wind_howl`, `thunder` and `rain_loop`; check the timpani are not boomy on a
   phone and that pl_11 (the captain shouting) stays clear.
2. `snake_hiss` + `snake_fire` (pl_29–pl_31): the bassoon slither and the hiss should read as comic, and the waiting
   tick-tock should be funny, not tense.
3. `all_safe` at pl_26 "God kept His promise!": the PROMISE cadence with choir and timpani lands right on this short
   line; it was the worst voice-over-bed line in the first preview (see the margin table).
4. Creature / weather synthesis: `gulls`, `snake_hiss`, `wood_crunch`, `crash_wave` are synthetic; listen on the phone.
5. `night_angel`: the angel's call (from nativity) on celesta and flute under the angel's line; check it is a glow,
   not a second melody fighting the voice.
6. `promise_finale`: SAIL with the whole band, then PROMISE in 6/8 for Paul's last words, the held D under the cheer.

## Weak or not verified

- **Nobody has listened.** Everything above was measured (loudness, peaks, loop seams, whole-file step scan, per-stem
  levels), not heard. Musical taste, balance and the "sea adventure" feel are unverified.
- The accordion is the DLS bank's GM accordion played as short off-beat chords; it may sound cheap on its own.
- Originality was checked against the listed tunes by scale degree from memory, not against a melody database.
- `rain_loop` is cut, not faded, when `fire_crackle` starts on Malta (the engine has one loop player and the timeline
  starts the fire 6 s after the second rain); the storm FX keeps raining on screen for ~8 s more. A lead's choice:
  move `fire_crackle` later, or accept the cut (it sits under the narrator's pl_27).
- Sections follow line ids; if a re-time moves a line by more than a bar, very short sections (e.g. the two-bar
  promise cadence in `all_safe`) may cut a phrase. Re-run after every re-time.
