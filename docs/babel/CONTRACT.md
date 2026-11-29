# The Tower of Babel — production contract

Binding for every role. Story and lines: `STORY.md` + `storyboard/story.py`. Look: `DESIGN.md`. Order of work:
`docs/pack-plans/01-LIFECYCLE.md`. Shared rules: `docs/pack-plans/03-RULES.md`. Kit: `docs/STORY-KIT.md`.
Template pack: **Saul Sees the Light!** (`pipeline/sa_*.py`, `tools/story/{music,sheet,voice}_saul.py`): every man here
is built on one of its friend bodies, every clip is one of its clips, its set machinery builds the new set.

Ids: story `babel`, script prefix `bb` (no other pack uses `bb_` / `BB_`; checked 2026-11-30), env prefix `BB_`,
page material `bb_page`, set `shinar` (new). Cast ids are new and prefixed in the subtitle strings (`dg_babel_<id>`), so
nothing collides with another pack (I4). `god` is a voice id only; its subtitle string `dg_god` already exists.

## 1. Files and owners (built overnight 2026-11-30 by one agent in every role)

| Role | Owns |
|---|---|
| Lead (story + integration) | `docs/babel/*`, `assets/babel/{manifest,pack,faces}.json`, `assets/babel/timeline.json` (generated), `docs/babel/STORYBOARD.md` (generated) |
| Characters | `pipeline/bb_characters.py`, `assets/babel/model/{boss,brick,strong,mixer,lanky,stocky}.glb`, `extras_paint.png`, `characters.blend`, `preview_*.png`, `regions_characters.json`, `id_characters_2x.*`, `docs/babel/design/faces/`, `RIG.md` |
| Set + sheet | `pipeline/bb_shinar.py`, `assets/babel/model/shinar.{glb,blend}`, `shinar_preview_*.png`, `set_id_2x.*`, `tools/story/sheet_babel.py`, `assets/babel/sheet/`, `print/babel-A4.{png,pdf}`, `print/babel-A4-colored.pdf`, `assets/babel/design.json`, `SET.md` |
| Animation | `pipeline/bb_animate.py`, `assets/babel/anim/`, `ANIMATION.md` |
| Voice | `tools/story/cast_babel.json`, `tools/story/voice_babel.py`, `assets/babel/audio/voice/`, `VOICE.md` |
| Music + SFX | `tools/story/music_babel.py`, `assets/babel/audio/{music,sfx}/`, `assets/babel/audio/preview_mix.mp3`, `MUSIC.md` |
| FX | `manifest.json` `fx.aliases` only (no C#), `FX.md` |

Nobody edits `assets/stories.json`, `assets/library.json`, `tools/i18n/strings.json` or `DGFxEffects.cs` by hand, and
nothing in `sa_*` / `rs_*` / `ls_*` / `mi_*`, `story_kit`, `music_kit.py` or `music_saul.py` is edited: this pack reads them.

## 2. Cast

Units: art-width units (1.0 = art rectangle width), Y up, page = XZ plane at y = 0, +Z toward the viewer, +X right.
Scale: 0.37 = 1.75 m (an adult), so 1 unit ≈ 4.7 m.

| Id | Height (m) | Body (Saul pack) | Sheet | Paint |
|---|---|---|---|---|
| `brick` | 0.33 (1.56) | Ananias | sheetX −0.32, sheetY 0.015 | scanned |
| `boss` | 0.37 (1.75) | Saul | sheetX 0.0 | scanned |
| `strong` | 0.39 (1.84) | Barnabas | sheetX 0.32 | scanned |
| `mixer` | 0.35 (1.65) | Judas | — | fixed (`extras_paint.png`) |
| `lanky` | 0.41 (1.94) | the tall guard | — | fixed |
| `stocky` | 0.30 (1.42) | the short guard | — | fixed |

Budget: printed ≤ 25k triangles, extras ≤ 18k, ≤ 4 influences (measured: 17.5k-18.7k, RIG.md).

## 3. Skeletons and props

The kit contract bones (`root hips spine chest neck head jaw shoulderL/R upperArmL/R forearmL/R handL/R thighL/R shinL/R
footL/R toeL/R fingersL fingersR eyelids`). Extras: `boss` `cloak1` (chest) + prop `plan` (handR, mesh `boss_plan`, a
rolled plan); `brick` prop `mudbrick` (handR, `brick_mudbrick`, a baked brick); `strong` `mantle1` (chest); `mixer` prop
`mudbrick` (handR); `lanky`, `stocky` none. Props are hidden by default; their colour comes from a printed region
(`design.json set.propAnchors`: plan = camp tent, mudbrick = works brick).

## 4. Clips (names are the contract) — actions `<char>_<clip>`

| Actor | Clips (count) |
|---|---|
| `boss` (12) | `idle walk march angry_talk show_plan fall_down sit_look_up preach talk kneel wave cheer` |
| `brick` (9) | `idle walk talk kneel_pray startle nervous listen cheer wave` |
| `strong` (5) | `idle walk talk laugh wave` |
| `mixer` (5) | `idle listen laugh wave offer` |
| `lanky` (10) | `idle walk walk_puff puff shrug duck amazed listen scratch_head wave` |
| `stocky` (11) | `idle walk talk listen amazed walk_puff puff duck boast doze wave` |

Each is the Saul pack clip of the same body (`show_plan` = Saul's `take_letters`, `offer` = Judas's `offer_bread`), baked
on this pack's rigs. No two-person contact clip: story.py keeps every pair ≥ 0.12 apart.

## 5. Timeline

`python3 tools/story/build_timeline.py babel` from `storyboard/story.py`, timed by `assets/babel/audio/voice/durations.json`
(an estimate until the voices exist: 235.5 s). The chief builder on the platform uses `y=PLAT_Y` (0.055). Actors not in a
scene are parked at `PARK` (0.80, 0.30) and hidden. God is a voice with a light, never an actor. Cameras never target
`all`. The tower tiers are set nodes popped in with `prop("shinar/<node>", True, grow=…)`.

## 6. Set (`assets/babel/model/shinar.glb`, root node `shinar`)

Floor x ±0.60, z −0.5875…0.21. Nodes: `towerBase tower2 tower3 tower4 scaffold` (the tower, centre (0, −0.43), tiers
0.11 high each, base 0.36 × 0.29, front face z −0.285, a four-step stair to z −0.237; scaffold top 0.555; node origins
at each tier's top centre), `kiln` (dome r 0.075 at (−0.47, −0.43), origin at its glowing mouth), `brickYard` (flat),
`bricks` `bricks2` (stacks), `platform` (x −0.40…−0.27, z −0.26…−0.17, top 0.055), `tarPit` (r 0.072 at (0.37, −0.40)),
`tents` (two, back right), `palm` (front right), `ground`, `road`, `hills` (back relief). Marks and their measured
clearance: SET.md. Budget 60k triangles (measured ~7k).

## 7. Audio

Voice −16 LUFS, music −20 LUFS, SFX peak −3 dBFS, 44.1 kHz mono WAV + 96 kbps MP3. Voices: Qwen3-TTS only
(`cast_babel.json`); `narrator` = the family storyteller, `god` = the Jonah God voice. Lines with `speakLang` (bb_20,
22-25, 31-35) are spoken in French / German / Japanese / Spanish / Portuguese in both tracks. Music cues:
`one_people bricks big_plan building proud god_sees muddle muddle2 work_stops babel scatter finale`. SFX (one-shots):
`fire_crackle build_pop appear_chime swirl sit_thud sparkle_up`.

## 8. Effects

No new C#. Used as they are: `dust_road dust_puff sweat_drops dizzy_stars cloud_drift prayer_glow golden_rays
heart_glow`. Aliases (manifest `fx.aliases`): `lord_descends` → `descend_light`, `words_mixed` → `dizzy_stars`,
`kiln_fire` → `brazier_fire`, `tar_bubbles` → `bubbles`.

## 9. Manifest (lead writes the registry at Integration)

Strings `dg_babel_boss` 工头 / The chief builder, `dg_babel_brick` 老砖匠 / The old brickmaker, `dg_babel_strong` 大力 /
Big Strong, `dg_babel_mixer` 拌沥青的 / The tar mixer, `dg_babel_lanky` 高个子 / Lanky, `dg_babel_stocky` 矮胖子 /
Stocky (`dg_god` exists). Library and registry are stored as `_library_at_integration` / `_registry_at_integration`
(merge_packs ignores them); the lead renames them to `library` / `registry` at Integration: order 14 (after `peter`, 13;
the lead sets the final number), cast as story.py `CAST`, `paint` `extras_paint.png` for `mixer lanky stocky`, set
`shinar`, sheets `babel-A4`, `babel-A4-demo`.
