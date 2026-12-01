# Music and sound effects — Three Friends in the Fire (`furnace`)

Made by `tools/story/music_furnace.py` (the Saul / Job engine glue; see its docstring). All cues, both themes and all
effects are original, written for this pack on 2026-12-02; none quotes or paraphrases a hymn, march, folk or film tune.

Themes:

- **KING** (B flat major, 4/4, 4 bars): Bb-F-Bb-D | C-Bb-A-Bb | D-Eb-F-D | C-A-Bb. The king's pompous little march
  (gold_statue, the_order); turned comic (stomping bassoon / tuba, king_angry) and, a fourth lower and slow with choir,
  his hymn of praise (king_praises).
- **BRAVE** (F major, 4/4, 8 bars): C-F-E-F | G-F-D | C-D-F-G | A ‖ A-G-F-D | C-D-F | E-G-F-E | F. The friends'
  steady hymn: a lone flute (still_standing), cello → clarinet → horns + choir for "even if He does not"
  (brave_answer), on the horn above the fire (seven_times), for the angel (four_in_fire), coming out (come_out), and
  full for the ending (be_brave).
- The furnace: a D minor ostinato (pizz + low strings in eighths, timpani), exciting, never frightening.

Rerun after any re-time: `python3 tools/story/music_furnace.py`.

## Cues

<!-- cues:start -->
| Cue | t zh (s) | Span zh (s) | Longest span (s) | File (s) | Loop (s) | Key | Bars × bpm | LUFS span / loop | TP (dBTP) | Content |
|---|---|---|---|---|---|---|---|---|---|---|
| `gold_statue` | 0.00 | 18.35 | 24.56 | 48.38 | 22.94–27.52 (2 bars on Bb) | B flat major | 8 × 104.6 (4/4) | -20.0 / -24.5 | -4.2 | The gold statue of Babylon (B flat major, 4/4): the KING march on horns and trumpet over tambourine, bass and a brass stab, glockenspiel glints when the statue shines (`shine`); the second time with clarinet and xylophone, a little pompous and comic for the king's 'Look! My gold statue!' (fu_02). |
| `the_order` | 18.35 | 27.23 | 28.10 | 54.48 | 32.18–37.13 (2 bars on Bb) | B flat major | 11 × 97.0 (4/4) | -20.0 / -24.5 | -3.3 | The order (B flat major, 4/4): the KING tune soft on bassoon as the officials gather (fu_03); for the king's proclamation (fu_04) held low strings with horn calls between the phrases; then at `fanfare` the music of Babylon bursts out (fu_05: 'toot-toot, strum-strum, boom!'): the march on trumpet + horns, harp strums, xylophone, tambourine and timpani, cheerful and comic, landing on Bb. |
| `still_standing` | 45.58 | 15.20 | 16.97 | 42.02 | 21.28–27.36 (2 bars on F) | F major | 5 × 78.9 (4/4) | -20.8 / -25.3 | -7.5 | Three still standing (F major, 4/4): a hush after the march: a soft F pad; the BRAVE hymn's first phrase on a flute for 'three young men were still standing tall' (fu_06), the oboe for Meshach's 'We worship Him alone' and Abednego's polite no (fu_07-08), over harp; ends on F. |
| `king_angry` | 60.78 | 17.02 | 18.90 | 40.80 | 21.27–25.53 (2 bars on Dm) | D minor (ends on A) | 8 × 112.8 (4/4) | -20.0 / -24.6 | -3.1 | The king gets angry (D minor, 4/4): a comic temper: stomping bassoon and tuba staccato, muted-trumpet squeals, a timpani thump on every stamp and on `grumble`; for 'what god could save you?' (fu_10) a held tremolo D minor with low horn, ending on A (a question). |
| `brave_answer` | 77.80 | 15.20 | 19.29 | 48.10 | 21.28–27.36 (2 bars on F) | F major | 5 × 78.9 (4/4) | -20.0 / -24.5 | -5.4 | Even if He does not (F major, 4/4): the BRAVE hymn whole: a warm cello for Shadrach (fu_11), the clarinet for Meshach (fu_12), the horn with violins and the wordless choir for Abednego's 'even if He does not' (fu_13, from `faith_glow`), gentle harp for the narrator's 'very, very brave' (fu_14); ends on F. |
| `seven_times` | 93.00 | 16.02 | 16.12 | 39.88 | 21.36–26.70 (2 bars on Dm) | D minor (ends on D) | 6 × 89.9 (4/4) | -19.8 / -24.3 | -2.7 | Seven times hotter (D minor, 4/4): the FIRE ostinato (pizz and low strings in eighths) with tremolo strings rising bar by bar; at `fire_roar` a timpani roll and a bright brass chord, then the ostinato gets busier while the three friends walk calmly to the door: the BRAVE hymn's first phrase on the horn above the fire (fu_16) – exciting, never frightening; ends on an open D. |
| `four_in_fire` | 109.02 | 22.23 | 24.98 | 56.49 | 28.58–34.93 (2 bars on F) | F major | 7 × 75.6 (4/4) | -20.4 / -24.9 | -5.1 | Four men in the fire (F major, 4/4): wonder. A xylophone and pizz 'jump' for the king's surprise (fu_17); then at `angel_chime` the hymn of strings and wordless choir with harp and celesta glints for the angel in the fire, the king's astonished questions over it (fu_18-19); the BRAVE hymn's last phrase on flute for 'God's angel, sent to keep them safe' (fu_20); ends on F. |
| `come_out` | 131.25 | 13.69 | 15.08 | 38.09 | 19.17–24.64 (2 bars on F) | F major | 5 × 87.7 (4/4) | -20.0 / -24.5 | -6.4 | Come out! (F major, 4/4): bright and eager: the BRAVE hymn on clarinet over rippling harp arpeggios and pizz as the king calls (fu_21) and the three walk out of the fire; at the angel's goodbye (`angel_chime`) a celesta and harp glissando rising away; the hymn's end on flute (fu_22); ends on F. |
| `not_a_hair` | 144.94 | 14.69 | 16.95 | 38.18 | 18.89–23.08 (2 bars on F) | F major | 7 × 114.4 (4/4) | -20.0 / -24.5 | -4.0 | Not one hair singed (F major, 4/4): playful counting: pizz and xylophone in staccato, an oboe ticking off the wonders one by one (fu_23), two oboe 'sniffs' and a bassoon chuckle for Abednego's sniff (fu_24), the BRAVE hymn's end bright on flute for 'God was with us in the fire!' (fu_25); ends on F. |
| `king_praises` | 159.63 | 18.96 | 19.39 | 43.13 | 24.38–29.79 (2 bars on F) | F major | 7 × 88.6 (4/4) | -20.0 / -24.5 | -3.1 | The king praises God (F major, 4/4): the KING tune turned into a warm hymn (in F, slow) on horns and strings with the wordless choir as the king, humbled, praises the God of the three friends (fu_26-27); then at `crowd_cheer` a bright tutti: trumpet, tambourine, glockenspiel and harp for the happy ending (fu_28); ends on F. |
| `be_brave` | 178.59 | 10.98 | 10.98 | 42.76 | 18.30–25.62 (2 bars on F) | F major | 3 × 65.6 (4/4) | -19.5 / -24.0 | -3.3 | Be brave, love God (F major, 4/4): the BRAVE hymn full and warm: violins with the flute an octave up, horns and the wordless choir, harp arpeggios, for Abednego's and Shadrach's words to the child (fu_29-30, Isaiah 43:2); a held F with a harp roll, glockenspiel and triangle under the closing sparkle. |
<!-- cues:end -->

## Sound effects

<!-- sfx:start -->
| Id | Length (s) | Loop | Sample peak (dBFS) | True peak (dBTP) | LUFS | gainDb | Notes |
|---|---|---|---|---|---|---|---|
| `angel_chime` | 2.40 | one-shot | -3.0 | -2.9 | -13.2 | -11 | the angel appears / goes: a soft F-major glow (F5 A5 C6 sines, slow attack) and four glassy chimes F6 A6 C7 F7 (90 ms apart) ringing out, in a hall; gentle; 2.4 s |
| `crowd_cheer` | 4.00 | one-shot | -3.0 | -3.0 | -17.5 | -9 | everyone cheers: the kit's crowd (22 formant voices 'yay' / 'wooo' / 'ah' and clapping hands); 4.0 s |
| `fanfare` | 2.20 | one-shot | -3.0 | -3.0 | -19.5 | -11 | the music of Babylon starts: a cheerful brass 'toot-toot-taaa' (Bb4 Bb4 F5, then a Bb major chord), a harp strum and a drum thump under it; comic, not military; 2.2 s |
| `fire_roar` | 3.00 | one-shot | -3.0 | -3.0 | -19.3 | -12 | the furnace roars up seven times hotter: a low whoosh of band noise (90-900 Hz) swelling in 0.7 s with a rumble under it and a spray of crackles (short bright clicks) on top; big but soft-edged, set back; 3.0 s |
| `grumble` | 1.40 | one-shot | -3.0 | -3.0 | -18.5 | -10 | the king grumbles: three low comic 'hmm-hrr-grr' syllables (f0 120 -> 95 Hz, 'u' -> 'o' -> 'a'), a little rumbling, never scary; 1.4 s |
| `shine` | 1.80 | one-shot | -3.0 | -2.9 | -12.5 | -12 | the gold statue shines: a soft B-flat glow (Bb5 D6 F6 sines) and five glassy glints Bb6 D7 F7 Bb7 D8 (70 ms apart) ringing out; bright, gentle; 1.8 s |
| `sparkle_up` | 1.20 | one-shot | -3.0 | -3.0 | -14.6 | -11 | Joy: a quick rising run of nine bell pings (D6 ... A7, 70 ms apart) over a rising soft air shimmer; 1.2 s. |
<!-- sfx:end -->

## Hits

<!-- hits:start -->
| Cue | Event | In-cue time zh (composed for) | en play | Drift (s) |
|---|---|---|---|---|
| `gold_statue` | sfx `shine` | 1.50 | 1.50 | +0.0 |
| `the_order` | sfx `fanfare` | 14.86 | 15.73 | +0.9 |
| `king_angry` | sfx `grumble` | 0.60 | 0.60 | -0.0 |
| `seven_times` | sfx `fire_roar` | 3.61 | 2.99 | -0.6 |
| `four_in_fire` | sfx `angel_chime` | 0.40 | 0.40 | +0.0 |
| `come_out` | sfx `angel_chime` | 8.69 | 9.29 | +0.6 |
| `be_brave` | sfx `sparkle_up` | 9.38 | 8.95 | -0.4 |
| `seven_times` | fx `kiln_fire` | 3.61 | 2.99 | -0.6 |
| `four_in_fire` | fx `angel_light` | 0.40 | 0.40 | +0.0 |
| `not_a_hair` | fx `sparkle` | 0.60 | 0.60 | +0.0 |
| `king_praises` | fx `golden_rays` | 0.20 | 0.20 | -0.0 |
| `be_brave` | fx `sparkle` | 9.38 | 8.95 | -0.4 |
<!-- hits:end -->

## Voice over the bed

<!-- margin:start -->
| Line | Who | t zh (s) | Voice over bed (dB) | over music | over SFX |
|---|---|---|---|---|---|
| fu_01 | narrator | 0.6 | 14.7 | 15.6 | 22 |
| fu_02 | king | 12.5 | 9.3 | 9.3 | 99 |
| fu_03 | narrator | 18.6 | 13.6 | 13.6 | 99 |
| fu_04 | king | 22.9 | 19.8 | 19.8 | 99 |
| fu_05 | narrator | 34.6 | 11.4 | 11.5 | 27 |
| fu_06 | narrator | 46.2 | 14.2 | 14.2 | 99 |
| fu_07 | meshach | 54.5 | 15.8 | 15.8 | 99 |
| fu_08 | abednego | 57.9 | 15.4 | 15.4 | 99 |
| fu_09 | narrator | 61.2 | 9.0 | 9.5 | 18 |
| fu_10 | king | 67.9 | 13.9 | 13.9 | 99 |
| fu_11 | shadrach | 78.2 | 18.6 | 18.6 | 99 |
| fu_12 | meshach | 81.6 | 10.4 | 10.4 | 99 |
| fu_13 | abednego | 83.9 | 12.3 | 12.3 | 99 |
| fu_14 | narrator | 87.6 | 13.0 | 13.0 | 99 |
| fu_15 | king | 93.3 | 19.0 | 19.0 | 99 |
| fu_16 | narrator | 98.0 | 12.4 | 12.6 | 24 |
| fu_17 | narrator | 109.4 | 10.2 | 13.1 | 13 |
| fu_18 | king | 113.6 | 13.4 | 13.4 | 99 |
| fu_19 | king | 122.2 | 9.2 | 9.2 | 99 |
| fu_20 | narrator | 126.9 | 10.7 | 10.7 | 99 |
| fu_21 | king | 131.6 | 12.7 | 12.7 | 99 |
| fu_22 | narrator | 138.7 | 11.6 | 13.8 | 16 |
| fu_23 | narrator | 145.3 | 13.8 | 13.8 | 99 |
| fu_24 | abednego | 154.6 | 13.2 | 13.2 | 99 |
| fu_25 | shadrach | 157.7 | 8.9 | 8.9 | 99 |
| fu_26 | king | 160.0 | 11.3 | 11.3 | 99 |
| fu_27 | king | 169.3 | 10.9 | 10.9 | 99 |
| fu_28 | narrator | 172.9 | 9.4 | 11.0 | 15 |
| fu_29 | abednego | 178.9 | 19.1 | 19.1 | 99 |
| fu_30 | shadrach | 183.1 | 10.8 | 10.8 | 99 |
| **median** | | | **12.5** | | |
| **worst 3** | | | **fu_25 8.9, fu_09 9.0, fu_19 9.2** | | |
<!-- margin:end -->

## Preview

<!-- preview:start -->
Last run: 192.57 s, -16.9 LUFS, -1.3 dBTP; zh voice clips present: 30/30; timeline `timedFrom`: voices.
<!-- preview:end -->

## Checks

<!-- checks:start -->
| Cue | Loop seam (step across join / largest step inside) | Level, repeat 2 vs 1 (dB) | Click-like steps in the loop | File ≥ 1.3 × longest span + 0.6 s | Sample peak (dBFS) |
|---|---|---|---|---|---|
| `gold_statue` | x0.338 | +0.00 | 0 | 48.4 ≥ 32.5 | -4.2 |
| `the_order` | x0.351 | +0.00 | 0 | 54.5 ≥ 37.1 | -3.3 |
| `still_standing` | x0.318 | +0.00 | 0 | 42.0 ≥ 22.7 | -7.5 |
| `king_angry` | x0.328 | +0.00 | 0 | 40.8 ≥ 25.2 | -3.1 |
| `brave_answer` | x0.308 | +0.00 | 0 | 48.1 ≥ 25.7 | -5.4 |
| `seven_times` | x0.378 | +0.00 | 0 | 39.9 ≥ 21.6 | -2.7 |
| `four_in_fire` | x0.537 | +0.00 | 0 | 56.5 ≥ 33.1 | -5.1 |
| `come_out` | x0.317 | +0.00 | 0 | 38.1 ≥ 20.2 | -6.4 |
| `not_a_hair` | x0.379 | +0.00 | 0 | 38.2 ≥ 22.6 | -4.0 |
| `king_praises` | x0.428 | +0.00 | 0 | 43.1 ≥ 25.8 | -3.1 |
| `be_brave` | x0.358 | +0.00 | 0 | 42.8 ≥ 14.9 | -3.3 |
<!-- checks:end -->
