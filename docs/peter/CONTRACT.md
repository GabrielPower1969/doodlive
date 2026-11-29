# Peter and Jesus — contract (ids, files, names)

Story id `peter` · script prefix `pe` · env prefix `PE_` (scratch `$PE_WORK`, default `/tmp/peter_work`) · set `shore` ·
line ids `pe_01…pe_44`. Every name below is fixed; a role that must change one tells the lead (R13).

## 1. Files and owners

| Role | Files (only these) | Kit / reused code |
|---|---|---|
| Lead | `docs/peter/{STORY,DESIGN,CONTRACT,PLAN}.md`, `docs/peter/storyboard/story.py`, `assets/peter/{manifest,faces}.json` | `tools/story/build_timeline.py` |
| Characters | `pipeline/pe_characters.py`, `assets/peter/model/{jesus,peter,andrew,john}.glb`, `characters.blend`, `extras_paint.png`, `id_characters_2x.*`, `regions_characters.json`, `preview_*.png`, `docs/peter/design/faces/*`, `docs/peter/RIG.md` | runs `pipeline/ls_characters.py` (which runs `mi_characters.py` + `story_kit/characters.py`) with patched literals; nothing copied |
| Set + sheet | `pipeline/pe_shore.py`, `assets/peter/model/shore.{glb,blend}`, `shore_preview_*.png`, `set_id_2x.*`, `assets/peter/design.json`, `tools/story/sheet_peter.py`, `assets/peter/sheet/*`, `print/peter-A4{,-colored}.pdf`, `print/peter-A4.png`, `docs/peter/SET.md` | runs `pipeline/mi_galilee.py` (+ `story_kit/stage.py`) with patched literals; `make_sheet.py`, `make_colored_pdf.py` unchanged |
| Animation | `pipeline/pe_animate.py`, `assets/peter/anim/*`, `docs/peter/ANIMATION.md` | runs `pipeline/ls_animate.py` (which runs `mi_animate.py` + `story_kit/animation.py`) with patched literals; every clip reused unchanged |
| Voice | `tools/story/cast_peter.json`, `tools/story/voice_peter.py`, `assets/peter/audio/voice/**`, `docs/peter/VOICE.md` | `voice.py` + the lastsupper / risen guards (`voice_exodus.py` pins) |
| Music + SFX | `tools/story/music_peter.py`, `assets/peter/audio/{music,sfx}/**`, `assets/peter/audio/preview_mix.mp3`, `docs/peter/MUSIC.md` | runs `music_lastsupper.py` machinery; `music_kit.py`, `music_miracles.JESUS`, `music_miracles` lake SFX |
| FX | `assets/peter/manifest.json` `fx.aliases`, `docs/peter/FX.md` | no C#: existing `FxLibrary` ids + two aliases |

No kit file and no other pack's file is edited. `tools/story/merge_packs.py` is run by the lead only.

## 2. Cast, sizes, sheet

| Id | Height (art units) | Real-world scale (0.36 = 1.75 m) | Sheet | Paint |
|---|---|---|---|---|
| `jesus` | 0.36 (measured top 0.355) | 1.73 m | centre, sheetX 0.0, sheetY 0.015 | printed |
| `peter` | 0.38 (0.381) | 1.85 m | right, sheetX 0.32, sheetY 0.015 | printed |
| `andrew` | 0.37 (0.368) | 1.79 m | off the sheet | `extras_paint.png` |
| `john` | 0.33 (0.333) | 1.62 m | off the sheet | `extras_paint.png` |

The left figure slot (sheetX −0.32) holds the set's `bigRock` drawing; the rooster is drawn above it.

## 3. Bones and props

Same skeletons as The King Who Serves (`docs/lastsupper/RIG.md`), so every reused clip plays unchanged.
Prop bones (all hidden by default here): jesus `towel`, `basin`, `bread` (handL, shown in S11), `cup`; peter `palm`,
`towel`, `jug`, `bucket` (no mesh). Andrew `cloth1`, John `sash1` (cloth springs).

## 4. Clips (`assets/peter/anim/clips.json`, 38 actions)

| Char | Clips (source) |
|---|---|
| jesus | idle, talk, walk, laugh, wave, sad_look (ls); teach, command_rise, calm_storm (mi) |
| peter | idle, talk, walk, laugh, wave, cheer, argue, kneel_serve, sit_bench, refuse, ashamed (ls); amazed, cower, roof_shock, steer_hard (mi) |
| andrew, john | idle, walk, wave, cheer, argue, laugh, talk (ls) |

`ls` = The King Who Serves clip, `mi` = Real Miracles clip; seated clips (`sit_bench`, `refuse`, `ashamed`,
`kneel_serve`) put the hips 0.04 above the actor's base: in S09 / S10 Peter sits on the brazier node's stone seat.

## 5. Timeline

`docs/peter/storyboard/story.py` is the single source of words and timing; `build_timeline.py peter` writes
`assets/peter/timeline.json` and `docs/peter/STORYBOARD.md`.

## 6. Set `shore` (root node `shore`)

Nodes: everything of the Real Miracles Galilee page (`house`, `houseIn`, `roofPatch`, `roofHole`*, `rubble`*, `stair`,
`yard`, `figTree`, `olivePress`, `road`, `ground`, `beach`, `lake` + `lakeWater` (action `lakeWave`), `boat` (action
`boatRock`) + `cushion`, `hills`) minus its townsfolk, plus: `bigRock`, `rooster`, `roosterCrow`*, `brazier`* (with
Peter's stone seat), `bystander1`*, `bystander2`*, `fishNet`*, `fishPile`*, `fire`* (* = hidden by default).
Heights: deck 0.06, water 0.012, roof 0.40, rooster on the parapet at 0.43.

| Mark | (x, z, y) | Use |
|---|---|---|
| NETS_P / NETS_A | (0.30, −0.05, 0) / (0.42, −0.06, 0) | S01 on the beach |
| J_ROAD → J_BEACH | (0.02, 0.04) → (0.20, −0.04) | S02 Jesus arrives |
| B_JESUS / B_PETER / B_ANDREW | (0.45, −0.35) / (0.355, −0.325) / (0.275, −0.325), y 0.06 | in the boat (B_JOHN = B_JESUS when Jesus is not aboard) |
| P_KNEEL | (0.365, −0.335, 0.06) | S05 Peter kneels in front of Jesus |
| J_WATER0 → J_WATER | (0.60, −0.20) → (0.49, −0.195), y 0.012 | S06 Jesus walks on the water |
| P_STEP → P_SINK → P_SAVED | (0.37, −0.205) → (0.385, −0.20, y −0.075) → (0.395, −0.198, y 0.012) | S07 |
| R_JESUS / R_PETER / R_ANDREW / R_JOHN | (−0.33, 0.06) / (−0.22, 0.10) / (−0.13, 0.04) / (−0.12, 0.15) | S08 at the rock (−0.47, 0.11) |
| C_PETER / C_JESUS | (0.015, −0.20) seated / (0.08, −0.40) | S09-S10 courtyard (brazier (0.02, −0.295)) |
| P_WADE → P_SHORE | (0.33, −0.17, y −0.0375) → (0.33, −0.05, 0) | S11 Peter splashes ashore |
| F_JESUS / F_PETER / F_ANDREW / F_JOHN | (0.19, −0.02) / (0.30, 0.02) / (0.40, −0.02) / (0.42, 0.06) | S11-S12 at the fire (0.26, −0.075) |
| END_J / END_P | (0.16, 0.06) / (0.28, 0.08) | S13 |

## 7. Audio ids

Voices: `assets/peter/audio/voice/{zh,en}/pe_01…pe_44.{wav,mp3}`; roles narrator, jesus, peter, andrew, john, girl.
Music cues (13): `dawn_lake`, `teacher`, `deep_water`, `big_catch`, `follow_me`, `night_wind`, `sinking`, `the_rock`,
`courtyard`, `rooster_tears`, `morning_again`, `do_you_love_me`, `finale`.
SFX (9): `lake_lap`, `crowd_murmur`, `splash_big`, `net_creak`, `wind_loop` (loop, stops at cue `the_rock`), `gust`,
`wind_stop`, `fire_crackle` (loop, stops at cue `morning_again`), `rooster`.

## 8. FX

Existing ids: `dawn_glow`, `night`, `sea_wind`, `wave_splash` (Real Miracles alias of `splash`), `calm_wave`, `splash`,
`sparkle`, `brazier_fire`, `music_notes`, `heart_glow`, `golden_rays`. New aliases (manifest `fx.aliases`, no C#):
`fish_splash` → `splash`, `beach_fire` → `brazier_fire`. No new FX class.

## 9. Integration (lead)

The manifest carries the `registry` entry (order 14, after `risen` on the shelf; check against babel's order before
merging), `library`, `strings` (`dg_jesus`, `dg_peter`, `dg_andrew`, `dg_john`, `dg_peter_girl`) and `fx`.
Commands: see `PLAN.md` "Integration".
