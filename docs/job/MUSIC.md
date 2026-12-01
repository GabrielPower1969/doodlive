# Job and the Whirlwind — music and sound effects

Script: `tools/story/music_job.py` (runs `music_saul.py` as a module, exactly like `music_nativity.py`: the shared
engine `music_kit.py`, the loop sections, loudness, the `cues.json` / `mix.json` formats and the preview mix are
Saul's; nativity's loop hand-over fix in `render_cue` is carried over unchanged; every cue and effect is new).
Re-run after any re-time of the timeline: `python3 tools/story/music_job.py` (about 2 minutes; scratch in
`/tmp/music_pj/job`, removed at exit), or `--skip-music --skip-sfx` for the preview mix and this page only. Sections
inside a cue follow the line ids (`jb_xx`) and the effects (`heaven_chime`, `dust_road`, `wind_gust`, `house_crash`,
`scratch`, `waves_wash`, `lion_purr` … `hippo_yawn`), so a re-time moves them.

## Origin and licence

- **Every melody is original**, written for this pack on 2026-12-02. Nothing quotes or paraphrases a hymn, pastoral
  classic, children's song or film tune; the reference viewing lent mood only (R6).
- Checked by scale degree against the openings of *Morning Has Broken* (Bunessan), *Edelweiss*, *The Ash Grove*,
  *Brahms' Lullaby*, *Amazing Grace*, *Ode to Joy*, *Joy to the World*, *When the Saints Go Marching In*, *Michael, Row
  the Boat Ashore*, *Kumbaya*, *Away in a Manger*, *Old Hundredth*, *Holy, Holy, Holy*, *Nun danket*, *Abide with Me*
  and the *Star Wars* main title (whose 1-5 · 4-3-2-8-5 shape a first GOD draft had: rewritten 2026-12-02 to open
  3-1-2). PRAISE's second phrase first ran 1'-7-6-5-4-3-2-1, the whole descending scale of *Joy to the World*; it now
  turns 1'-7-6-5-3 · 4-2-3-2 · 1. MEADOW was kept away from 1-3-5 arpeggio openings (*Morning Has Broken*) and from
  5-1-1-2-3 in 3/4 (*Away in a Manger*).
- **Engine and licence (R7)**: our own engine only. The script writes MIDI and renders it with FluidSynth through the
  macOS `gs_instruments.dls` bank, as every DoodLive pack does, with our own synthetic convolution hall. The effects
  are synthesised in numpy (sines, noise, resonators, formant voices); `crowd_cheer` is the kit's own `sfx_cheer`,
  `sparkle_up` is Saul's `sfx_sparkle_up`, `sheep_baa`, `donkey_hee` and `star_twinkle` follow nativity's recipes. No
  samples, loops or recordings from anyone else.

## Themes

| Theme | Key / meter | Notes (scale degrees) | Where |
|---|---|---|---|
| **MEADOW** | F major, 3/4, 8 bars | C-D · F-E-C · D-Bb · A ‖ C-D · F-A-G · F-D-E · F (5-6 · 1'-7-5 · 6-4 · 3 ‖ 5-6 · 1'-3'-2' · 1'-6-7 · 1'), on F-Dm · Bb-C · Gm · F ‖ F-Dm · F-C · Bb-Gm-C · F. A recorder-like flute over plucked strings, with oboe "baa" and bassoon "moo" answering in the held bars. **In F minor** (A → Ab, D → Db) it is the losses. | `uz_morning`, Job's lambs in `heaven_talk`, slow in minor in `bad_news`, doubled and full in `double_blessing` |
| **PRAISE** | F major, 4/4, 8 bars | A-Bb-C · D-C-A · Bb-A-G-C · A ‖ A-Bb-C-F' · E-D-C-A · Bb-G-A-G · F (3-4-5 · 6-5-3 · 4-3-2-5 · 3 ‖ 3-4-5-1' · 7-6-5-3 · 4-2-3-2 · 1). A plain, brave hymn. | `still_praise` (whole), "can't we trust Him?" (`itchy_ash`), "I'll shine like gold" (`like_gold`), Job's prayer for his friends (`job_understands`) |
| **GOD** | B flat major, 4/4, 8 bars | D-Bb-C · D-F-Eb · D-C-Bb-G · A ‖ D-Bb-C · D-G-F · Eb-D-C · Bb (3-1-2 · 3-5-4 · 3-2-1-6 · 7 ‖ 3-1-2 · 3-6-5 · 4-3-2 · 1). Broad and warm. | the voice from the whirlwind (`whirlwind`, horns + strings + choir), the stars (`creation_tour`, celesta, in F), Job's "You are so great" (`job_understands`) |
| **FRIENDS** | F major, 4/4, 2 bars | F-A-C-A-Bb-G · A-G-F-E-F, staccato | the three friends' walk (`three_friends`): oboe = Eliphaz, tuba = Bildad, muted trumpet = Zophar |

Also: a soft hymn of strings and wordless choir for God (`heaven_talk`), **one low held D** (cello and bass) for the
accuser's words and nothing more, the friends' own figures in `wrong_words` (Eliphaz's pompous dotted oboe, Bildad's
grumpy tuba, Zophar's impatient muted-trumpet triplets), a wriggling pizzicato "itch", seven celesta notes for seven
quiet days, and one motif per animal in `creation_tour`. No drum kit; the timpani only roll in the whirlwind and thud
softly once under `house_crash`. Nothing sad or loud lasts more than a phrase (R8).

## Cues

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `uz_morning` | 0.00 | 17.12 | 19.45 | 45.30 | 22.26–27.39 (3 bars on F) | F major | 10 × 105.1 (3/4) | -20.0 / -24.5 | -6.1 | MEADOW (3/4) on flute over pizz, harp and strings; celesta birds in the intro; oboe 'baa' / bassoon 'moo' answers; violins join the second time. |
| `heaven_talk` | 17.12 | 28.93 | 29.58 | 60.36 | 34.72–40.50 (3 bars on F) | F major | 15 × 93.3 (3/4) | -20.4 / -24.9 | -5.0 | MEADOW's first phrase for Job's lambs; at `heaven_chime` a hymn of strings + choir with celesta for God; one low held D for the accuser; the hymn returns, warm. |
| `bad_news` | 46.05 | 27.38 | 29.95 | 57.26 | 31.94–36.51 (2 bars on Fm) | F minor | 12 × 78.9 (3/4) | -20.8 / -25.3 | -6.7 | MEADOW slow in F minor on clarinet, then oboe; soft falling harp at each `dust_road`; tremolo swirl on `wind_gust`; soft timpani + low pizz on `house_crash`. |
| `still_praise` | 73.43 | 19.84 | 21.52 | 48.79 | 26.45–33.07 (2 bars on F) | F major | 6 × 72.6 (4/4) | -20.0 / -24.5 | -5.9 | PRAISE, a plain hymn: cello first, then horn + violins + choir for 'I will still praise the Lord!'. |
| `itchy_ash` | 93.27 | 20.80 | 20.80 | 47.07 | 26.74–32.69 (2 bars on F) | D minor -> F major | 7 × 80.8 (4/4) | -20.8 / -25.3 | -5.4 | Soft Dm bed with a cello sigh; wriggling pizz + xylophone tickle on `scratch`; PRAISE's end gently on flute for 'can't we trust Him?'. |
| `three_friends` | 114.07 | 29.76 | 29.76 | 57.06 | 34.72–39.68 (2 bars on F) | F major | 12 × 96.8 (4/4) | -20.4 / -24.9 | -3.5 | FRIENDS staccato walk: oboe (Eliphaz), tuba (Bildad), muted trumpet (Zophar), wood-block steps; oboe 'oh my!'; seven quiet celesta notes for seven days. |
| `wrong_words` | 143.83 | 23.97 | 24.61 | 50.44 | 28.76–33.56 (2 bars on C) | F major / D minor (ends on C) | 10 × 100.1 (4/4) | -20.0 / -24.5 | -1.7 | Pompous dotted oboe (Eliphaz), grumpy staccato tuba (Bildad), impatient muted-trumpet triplets (Zophar); Job's earnest cello in D minor rising to an open C. |
| `like_gold` | 167.80 | 8.87 | 9.02 | 35.02 | 14.78–20.70 (2 bars on F) | F major | 3 × 81.2 (4/4) | -20.0 / -24.5 | -7.1 | PRAISE's rising phrase on flute + violins over bright harp; glockenspiel / celesta glitter on the rays and sparkle; a high held F. |
| `whirlwind` | 176.67 | 19.69 | 19.69 | 44.69 | 25.32–30.94 (2 bars on F) | B flat major (ends on F) | 7 × 85.3 (4/4) | -19.5 / -24.0 | -4.4 | Swirl: tremolo strings, violin runs, timpani roll, choir rising; then the GOD theme's first phrase broad on horns + violins with choir; celesta morning stars. |
| `creation_tour` | 196.36 | 23.65 | 23.66 | 49.80 | 28.38–33.11 (2 bars on F) | F major | 10 × 101.5 (4/4) | -19.8 / -24.4 | -2.7 | GOD theme on celesta for the stars; rolling harp waves + flute for the sea; a little animal march with a motif per animal (lion bassoon/tuba, horse muted trumpet, eagle flute run, ostrich oboe, hippo tuba yawn). |
| `job_understands` | 220.01 | 37.03 | 37.73 | 73.19 | 43.76–50.50 (2 bars on F) | B flat major -> F major | 11 × 71.3 (4/4) | -20.0 / -24.5 | -5.1 | GOD theme humbly on violins (+ flute); firm low strings + horn for God to the friends; three sheepish notes (oboe, tuba, muted trumpet); PRAISE's end blooms with choir for Job's prayer. |
| `double_blessing` | 257.04 | 27.37 | 30.81 | 58.85 | 32.20–37.03 (3 bars on F) | F major | 17 × 111.8 (3/4) | -19.5 / -24.0 | -2.0 | MEADOW full: flute + glockenspiel, then oboe with animal answers, then violins + flute 8va + choir; tuba 'hmph' and a horn + trumpet 'hooray' chord; held F, harp roll, glockenspiel, triangle. |
<!-- cues:end -->

## Sound effects

All one-shots, sized to their scene, peaking at −3 dBFS; none loops. The animal voices (sheep, cow, camel, donkey,
lion, horse, ostrich, hippo) are formant-synth voices kept short (0.7–2.1 s), soft and comic (PITFALLS M4).

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `birds_morning` | 3.60 | one-shot | -3.0 | -3.0 | -13.8 | -18 | morning birds: three small birds: a rising 'tweet' sung four times, a fast trill (a 5 kHz whistle fluttering at 24 Hz) and a two-note 'tee-yoo' whistle, answering each other; soft and set back; 3.6 s |
| `camel_grunt` | 1.10 | one-shot | -3.0 | -3.0 | -21.2 | -16 | a grumpy camel: two 'hrrmph' grumbles (f0 95 -> 80 Hz with a 30 Hz rasp, 'o' -> 'a') and a snort; comic; 1.1 s |
| `cow_moo` | 1.40 | one-shot | -3.0 | -3.0 | -15.1 | -17 | a gentle cow: 'mmmooo' (f0 115 -> 130 -> 100 Hz, 'u' -> 'o', a closed 'm' start), soft and round; 1.4 s |
| `crowd_cheer` | 4.00 | one-shot | -3.0 | -3.0 | -16.8 | -9 | the big happy family cheers: the kit's crowd (22 formant voices 'yay' / 'wooo' / 'ah' and clapping hands); 4.0 s |
| `donkey_hee` | 1.20 | one-shot | -3.0 | -3.0 | -17.7 | -16 | a small, friendly 'hee-haw, hee-haw' (music_nativity.py's recipe): a breathy high 'hee' and a rounder 'haw' with a little rasp, twice, the second softer; short and cute; 1.2 s |
| `eagle_cry` | 1.30 | one-shot | -3.0 | -3.0 | -14.5 | -11 | an eagle high up: a short 'kee' and a long falling 'keeee-eer' (f0 gliding to ~2.5 kHz and down, a little 70 Hz rasp), far away in the air; 1.3 s |
| `heaven_chime` | 2.40 | one-shot | -3.0 | -3.0 | -13.5 | -11 | heaven opens: a soft F-major glow (F5 A5 C6 sines, slow attack) and four glassy chimes F6 A6 C7 F7 (90 ms apart) ringing out, in a hall; gentle, no attack; 2.4 s |
| `hippo_yawn` | 2.10 | one-shot | -3.0 | -3.0 | -16.0 | -14 | the hippo, big and sleepy: a long slow yawn ('oo-aaah-oh', f0 95 -> 150 -> 85 Hz, a huge mouth: formants x 0.78), breathy, then a little lip smack; comic; 2.1 s |
| `horse_neigh` | 1.30 | one-shot | -3.0 | -3.0 | -17.4 | -18 | a horse's whinny, friendly: a high voiced 'hee-hee-hee' falling 950 -> 420 Hz with a fast 11 Hz wobble, then a soft snort; 1.3 s |
| `house_crash` | 2.60 | one-shot | -3.0 | -3.0 | -21.8 | -12 | the empty house falls in the wind (soft, never scary): a wooden creak, then a tumble of wooden knocks (beams and boards, 220-850 Hz) spreading out, one round low thud and a hiss of dust; low-passed and set back; 2.6 s |
| `lion_purr` | 1.60 | one-shot | -3.0 | -3.0 | -19.3 | -14 | a young lion, more pussycat than beast: a deep purr (low noise pulsing 24 times a second) and a small 'rrrowr' (f0 150 -> 180 -> 120 Hz, 'a' -> 'o', a 28 Hz rasp); short and comic; 1.6 s |
| `ostrich_honk` | 0.70 | one-shot | -3.0 | -3.0 | -17.5 | -15 | the ostrich: two silly honks (a bright buzzy 'hah' at 240 / 215 Hz, nasal), like a bicycle horn with feathers; 0.7 s |
| `scratch` | 1.40 | one-shot | -3.0 | -2.9 | -18.4 | -12 | Job scratches his itchy arms: nine quick 'scritch-scratch' strokes (80-120 ms swells of 2-6 kHz noise, up / down strokes a little different in colour); comic; 1.4 s |
| `sheep_baa` | 1.50 | one-shot | -3.0 | -3.0 | -18.3 | -17 | a sleepy sheep 'baa' (f0 300 -> 250 Hz, 'eh' -> 'ah', the bleat's 8 Hz flutter) and a lamb answering softer and higher ('meh', 430 Hz) (music_nativity.py's recipe); small, soft, a little comic; 1.5 s |
| `sparkle_up` | 1.20 | one-shot | -3.0 | -2.9 | -13.4 | -11 | Joy: a quick rising run of nine bell pings (D6 ... A7, 70 ms apart) over a rising soft air shimmer; 1.2 s. |
| `star_twinkle` | 1.80 | one-shot | -3.0 | -3.0 | -11.8 | -14 | the stars: three glassy pings (A6, C7, F7) with a slow shimmer between two close partials, then a trail of tiny high pings fading out (music_nativity.py's recipe, in F); 1.8 s |
| `waves_wash` | 2.80 | one-shot | -3.0 | -2.9 | -18.1 | -12 | the sea comes up to its line and stops: one wave rising (low wash), breaking softly into foam hiss and a few drops, then drawing back; 2.8 s |
| `whirl_roar` | 4.60 | one-shot | -3.0 | -3.0 | -17.3 | -13 | the whirlwind: a roar of low noise (under 300 Hz) swelling in over 1.2 s, a swirling band (400-900 Hz and 900-2000 Hz bands trading places at 0.7 Hz), two soft whistles circling; big but warm (nothing above 5 kHz); 4.6 s |
| `wind_gust` | 2.60 | one-shot | -3.0 | -2.9 | -16.2 | -12 | a great wind: a gust of band noise (250-2500 Hz) swelling in 0.9 s and dying away, with a low soft whistle gliding 600 -> 900 -> 500 Hz; strong but not shrill; 2.6 s |
<!-- sfx:end -->

## Preview

`assets/job/audio/preview_mix.mp3`: the Chinese play as the engine mixes it (voice, music ducked 8 dB under each line,
effects at their `gainDb`).

<!-- preview:start -->
Last run: 287.41 s, -16.8 LUFS, -1.3 dBTP; zh voice clips present: 35/35; timeline `timedFrom`: voices.
<!-- preview:end -->

## Hits and checks

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `heaven_talk` | sfx `heaven_chime` | 7.19 | 6.03 | -1.2 |
| `bad_news` | sfx `wind_gust` | 16.38 | 13.61 | -2.8 |
| `bad_news` | sfx `house_crash` | 17.28 | 14.51 | -2.8 |
| `itchy_ash` | sfx `scratch` | 9.97 | 7.02 | -3.0 |
| `whirlwind` | sfx `whirl_roar` | 0.30 | 0.30 | -0.0 |
| `creation_tour` | sfx `star_twinkle` | 0.40 | 0.40 | +0.0 |
| `creation_tour` | sfx `waves_wash` | 5.20 | 5.20 | +0.0 |
| `creation_tour` | sfx `lion_purr` | 9.45 | 8.95 | -0.5 |
| `creation_tour` | sfx `horse_neigh` | 11.85 | 11.35 | -0.5 |
| `creation_tour` | sfx `eagle_cry` | 13.85 | 13.35 | -0.5 |
| `creation_tour` | sfx `ostrich_honk` | 15.83 | 15.30 | -0.5 |
| `creation_tour` | sfx `hippo_yawn` | 18.23 | 17.70 | -0.5 |
| `double_blessing` | sfx `sparkle_up` | 0.20 | 0.20 | +0.0 |
| `heaven_talk` | fx `golden_rays` | 22.16 | 20.39 | -1.8 |
| `bad_news` | fx `dust_road` | 0.80 | 0.80 | -0.0 |
| `bad_news` | fx `dust_road` | 3.00 | 3.00 | +0.0 |
| `bad_news` | fx `dust_road` | 5.20 | 5.20 | -0.0 |
| `bad_news` | fx `dust_road` | 7.00 | 7.00 | +0.0 |
| `like_gold` | fx `golden_rays` | 2.00 | 2.00 | +0.0 |
| `like_gold` | fx `sparkle` | 4.00 | 4.00 | +0.0 |
| `creation_tour` | fx `sparkle` | 0.40 | 0.40 | +0.0 |
| `double_blessing` | fx `golden_rays` | 0.20 | 0.20 | +0.0 |
<!-- hits:end -->

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| jb_01 | narrator | 0.4 | 12.8 | 13.3 | 22 |
| jb_02 | narrator | 9.0 | 12.2 | 12.2 | 99 |
| jb_03 | job | 17.3 | 9.5 | 9.6 | 26 |
| jb_04 | god | 24.9 | 11.0 | 12.0 | 18 |
| jb_05 | narrator | 31.1 | 22.1 | 22.1 | 99 |
| jb_06 | narrator | 39.8 | 10.8 | 10.8 | 99 |
| jb_07 | narrator | 46.6 | 11.6 | 11.6 | 99 |
| jb_08 | narrator | 63.6 | 16.7 | 18.2 | 22 |
| jb_09 | job | 74.0 | 11.3 | 11.3 | 99 |
| jb_10 | job | 80.8 | 10.6 | 10.6 | 99 |
| jb_11 | narrator | 87.9 | 11.5 | 11.5 | 99 |
| jb_12 | narrator | 93.8 | 16.6 | 16.8 | 29 |
| jb_13 | job | 104.5 | 11.3 | 11.3 | 99 |
| jb_14 | narrator | 114.5 | 12.8 | 12.8 | 99 |
| jb_15 | eliphaz | 123.6 | 15.5 | 15.5 | 99 |
| jb_16 | narrator | 130.7 | 14.9 | 14.9 | 99 |
| jb_17 | eliphaz | 144.6 | 14.1 | 14.1 | 99 |
| jb_18 | bildad | 151.9 | 10.9 | 10.9 | 99 |
| jb_19 | zophar | 156.2 | 18.9 | 18.9 | 99 |
| jb_20 | job | 159.7 | 9.9 | 9.9 | 99 |
| jb_21 | job | 168.3 | 12.2 | 12.2 | 99 |
| jb_22 | narrator | 177.5 | 12.5 | 13.5 | 20 |
| jb_23 | god | 186.4 | 9.2 | 9.2 | 99 |
| jb_24 | god | 196.9 | 9.2 | 10.0 | 17 |
| jb_25 | god | 205.4 | 10.0 | 11.0 | 17 |
| jb_26 | god | 212.2 | 13.2 | 14.7 | 19 |
| jb_27 | job | 220.4 | 10.2 | 10.2 | 99 |
| jb_28 | job | 228.7 | 12.5 | 12.5 | 99 |
| jb_29 | god | 235.1 | 19.1 | 19.1 | 99 |
| jb_30 | eliphaz | 245.3 | 15.3 | 15.3 | 99 |
| jb_31 | job | 251.4 | 10.4 | 10.4 | 99 |
| jb_32 | narrator | 257.6 | 14.6 | 16.1 | 20 |
| jb_33 | narrator | 263.9 | 15.5 | 17.2 | 20 |
| jb_34 | bildad | 271.4 | 12.6 | 12.6 | 99 |
| jb_35 | job | 275.4 | 10.1 | 10.1 | 99 |
| **median** | | | **12.2** | | |
| **worst 3** | | | **jb_23 9.2, jb_24 9.2, jb_03 9.5** | | |
<!-- margin:end -->

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `uz_morning` | x0.379 | +0.00 | 0 | 45.3 ≥ 25.9 | -6.1 |
| `heaven_talk` | x0.303 | +0.00 | 0 | 60.4 ≥ 39.1 | -5.0 |
| `bad_news` | x0.268 | +0.00 | 0 | 57.3 ≥ 39.5 | -6.7 |
| `still_praise` | x0.537 | +0.00 | 0 | 48.8 ≥ 28.6 | -5.9 |
| `itchy_ash` | x0.255 | +0.00 | 0 | 47.1 ≥ 27.6 | -5.4 |
| `three_friends` | x0.532 | +0.00 | 0 | 57.1 ≥ 39.3 | -3.5 |
| `wrong_words` | x0.434 | +0.00 | 0 | 50.4 ≥ 32.6 | -1.7 |
| `like_gold` | x0.4 | +0.00 | 0 | 35.0 ≥ 12.3 | -7.1 |
| `whirlwind` | x0.384 | +0.00 | 0 | 44.7 ≥ 26.2 | -4.4 |
| `creation_tour` | x0.42 | +0.00 | 0 | 49.8 ≥ 31.4 | -2.7 |
| `job_understands` | x0.258 | +0.00 | 0 | 73.2 ≥ 49.6 | -5.2 |
| `double_blessing` | x0.578 | +0.00 | 0 | 58.9 ≥ 40.7 | -2.0 |
<!-- checks:end -->

## How it sits under the voices

- Every cue is composed for its section of the play as the phone runs it in Chinese and continues after its cadence
  into a quiet loop section on its last chord (`loopStart`–`loopEnd` in `cues.json`), so a longer English line never
  runs the music out. Composed span −20 LUFS (±1: the losses and the itching at −20.8, the whirlwind and the finale at
  −19.5), loop section 4.5 dB under it.
- The engine ducks music 8 dB under every line; on top of that the score has Saul's speech pocket (−1.5 dB at 900 Hz,
  −3.5 dB at 2.4 kHz) and breathes 7 dB lower under the story than on the finale's last chord. No mid-cue swells.
  Extra dips under the lines that measured worst in the first full zh preview: jb_31 −4.5 dB (Job's prayer over the
  PRAISE bloom with choir; 7.1 dB over the bed before), jb_24 −4 dB (God over the celesta stars; `star_twinkle` also
  lowered to −14), jb_23 and jb_20 −2.5 / −2 dB, jb_10 −2 dB.
- Effect levels (`gainDb`) were set from the same engine mix: each effect against the score over its own loud frames
  (100 Hz–6 kHz): the animals about −1…+4 dB (soft, comic; the first `sheep_baa` +7 over the quiet birdsong intro),
  the other effects within about −5…+3 dB.
- `wrong_words` ends on an open C chord (Job: "I just want to ask God why!") and loops on it; `whirlwind` ends on the
  GOD theme's half cadence (F) and `like_gold` on a high held F.

## Listen first

1. `creation_tour` (jb_24–jb_26): five animal effects in eight seconds, each with its own little motif in the score
   (lion bassoon + tuba, horse muted trumpet, eagle flute run, ostrich oboe, hippo tuba yawn). Check they are funny
   and not a pile-up, and that God's lines stay clear.
2. The animal voices on their own: `cow_moo`, `camel_grunt`, `lion_purr`, `horse_neigh`, `ostrich_honk`,
   `hippo_yawn`, `sheep_baa`, `donkey_hee` (the weakest kind of synthesis, M4). If one sounds odd on the phone, drop
   its `gainDb` by 6 dB or cut it.
3. `whirlwind`: "big but warm": the swirl (tremolo, violin runs, timpani roll, choir) must not frighten; the GOD theme
   on horns should feel like awe and kindness.
4. `bad_news` and `house_crash`: the minor MEADOW should be tender; the house falling must stay soft (a wooden
   tumble, no boom).
5. `three_friends` / `wrong_words`: the comic trio (oboe, tuba, muted trumpet) under each friend's line.
6. `double_blessing`: Bildad's "Hmph... I mean, hooray!" gets a tuba grunt then a horn-and-trumpet chord; check it
   lands on the "hooray".

## Weak or not verified

- **Nobody has listened.** Everything above was measured (loudness, peaks, loop seams, whole-file step scan, per-stem
  levels), not heard. Musical taste, balance and the pastoral feel are unverified.
- The animal voices are formant synthesis and may sound synthetic; `ostrich_honk` is a deliberately silly "honk"
  (a real ostrich booms).
- Originality was checked against the listed tunes by scale degree from memory, not against a melody database.
- Sections follow line ids; very short sections (`like_gold`, 3 bars) can cut a phrase after a big re-time. Re-run
  after every re-time.
