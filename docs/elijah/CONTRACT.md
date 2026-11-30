# Elijah and the Fire from Heaven — contract (ids, files, names)

Story id `elijah` · script prefix `el` · env prefix `EL_` (scratch `$EL_WORK`, default `/tmp/elijah_work`) · set `carmel` ·
line ids `el_01…el_38`. Every name below is fixed; a role that must change one tells the lead (R13).

## 0. Content limits (owner's brief, 2026-11-30)

Stop at 1 Kings 18:39 for the contest, then the rain (v41-45). Never shown or said: v28 (self-cutting), v40 (the
prophets at the Kishon), a killed animal (the bull is "the gift", a bundle). The prophets of Baal are comic, not mocked.

## 1. Files and owners

| Role | Files (only these) | Kit / reused code |
|---|---|---|
| Lead | `docs/elijah/{STORY,DESIGN,CONTRACT,PLAN}.md`, `docs/elijah/storyboard/story.py`, `assets/elijah/{manifest,faces}.json` | `tools/story/build_timeline.py` |
| Characters | `pipeline/el_characters.py`, `assets/elijah/model/{elijah,ahab,farmer,baal1,baal2}.glb`, `characters.blend`, `extras_paint.png`, `id_characters_2x.*`, `regions_characters.json`, `preview_*.png`, `docs/elijah/design/faces/*`, `docs/elijah/RIG.md` | runs `pipeline/bb_characters.py` definitions (friend bodies) with this pack's costume builders; nothing in bb_* edited |
| Set + sheet | `pipeline/el_carmel.py`, `assets/elijah/model/carmel.{glb,blend}`, `carmel_preview_*.png`, `set_id_2x.*`, `assets/elijah/design.json`, `tools/story/sheet_elijah.py`, `assets/elijah/sheet/*`, `print/elijah-A4{,-colored}.pdf`, `print/elijah-A4.png`, `docs/elijah/SET.md` | `story_kit/stage.py` primitives; `make_sheet.py`, `make_colored_pdf.py` unchanged |
| Animation | `pipeline/el_animate.py`, `assets/elijah/anim/*`, `docs/elijah/ANIMATION.md` | runs `pipeline/bb_animate.py` definitions (+ `story_kit/animation.py`); Babel clips reused where listed in §4 |
| Voice | `tools/story/cast_elijah.json`, `tools/story/voice_elijah.py`, `assets/elijah/audio/voice/**`, `docs/elijah/VOICE.md`; the `elijah` keys of `tools/i18n/staging/yue.json` and `tools/story/voice_yue.json` | `voice.py` + the Babel guards (`voice_babel.py` copied, `speakLang` unused) |
| Music + SFX | `tools/story/music_elijah.py`, `assets/elijah/audio/{music,sfx}/**`, `assets/elijah/audio/preview_mix.mp3`, `docs/elijah/MUSIC.md` | `music_kit.py` |
| FX | `assets/elijah/manifest.json` `fx.aliases`, `docs/elijah/FX.md` | no C#: existing `FxLibrary` ids + aliases (§8) |

No kit file and no other pack's file is edited. `tools/story/merge_packs.py` is run by the lead only.

## 2. Cast, sizes, sheet

| Id | Height (art units) | Real-world | Sheet | Paint |
|---|---|---|---|---|
| `ahab` | 0.37 | 1.75 m | left, sheetX −0.32, sheetY 0.015 | printed |
| `elijah` | 0.39 | 1.85 m | centre, sheetX 0.0, sheetY 0.015 | printed |
| `farmer` | 0.33 | 1.56 m | right, sheetX 0.32, sheetY 0.015 | printed |
| `baal1` | 0.41 | 1.94 m | off the sheet | `extras_paint.png` |
| `baal2` | 0.31 | 1.47 m | off the sheet | `extras_paint.png` |

## 3. Bones and props

Friend-body skeleton as in Babel (`docs/babel/RIG.md`). Cloth bones: elijah `cloak1` (hair cloak, chest), ahab
`cloak1`. Prop bones: farmer `jug` (handR, the clay water jar; shown in S01, S08, S12). Hidden by default.

## 4. Clips (`assets/elijah/anim/clips.json`)

`bb` = Babel clip reused unchanged on the same body; **new** = to animate for this pack.

| Char | Clips |
|---|---|
| elijah | idle, walk, talk, wave (bb `strong`); **new**: point, cup_ear, sit_watch, build (lift and set a stone), pray_up (kneel, hands and face lifted), kneel_pray, amazed_back, cheer |
| ahab | idle, angry_talk, kneel, cheer (bb `boss`) |
| farmer | idle, listen, cheer, kneel_pray (bb `brick`), amazed (bb `brick` startle, renamed); **new**: look_up, shake_jar, look_down, carry_jar, pour |
| baal1 | idle, walk, shrug, duck, scratch_head (bb `lanky`); **new**: dance, boast, shout, flop, peek, kneel |
| baal2 | idle, walk, puff, duck, boast (bb `stocky`); **new**: dance, shout, flop, peek, kneel |

Seated / low clips (`sit_watch`, `flop`, `kneel*`, `pray_up`) keep the hips 0.04 above the actor's base.

## 5. Timeline

`docs/elijah/storyboard/story.py` is the single source of words and timing; `build_timeline.py elijah` writes
`assets/elijah/timeline.json` and `docs/elijah/STORYBOARD.md`.

## 6. Set `carmel` (root node `carmel`)

Nodes: `ground` (cracked), `ridge`, `sea`, `cloud`*, `baalAltar` (+ `baalWood`, `baalGift`), `lordAltar` (base, with
`oldStones`), `lordStones`*, `trench`*, `trenchWater`*, `lordWood`*, `lordGift`*, `jars` (four), `seatRock`,
`olive1`, `olive2`, `rocks` (* = hidden by default).

| Mark | (x, z) | Use |
|---|---|---|
| baalAltar centre / BAAL_FRONT | (−0.27, −0.30) / (−0.27, −0.17) | S04-S06 |
| lordAltar centre / LORD_FRONT | (0.22, −0.30) / (0.22, −0.15) | S07-S11; trench ring radius 0.10 round the centre |
| STONES / jars | (0.36, −0.20) / (0.42, −0.10) | S07 building, S08 water |
| E_MID | (0.02, −0.06) | S03 Elijah between the altars |
| AHAB / FARMER / B1 / B2 | (−0.13, 0.02) / (0.14, 0.05) / (−0.36, −0.06) / (−0.20, −0.04) | S02-S04 |
| seatRock | (0.30, −0.02) | S05 Elijah sits and watches |
| sea / cloud | back right, beyond (0.40, −0.45) | S12 |
| ROW_Z | z 0.10 | S12 finale row |

## 7. Audio ids

Voices: `assets/elijah/audio/voice/{zh,en,yue}/el_01…el_38.{wav,mp3}`; roles narrator, elijah, ahab, farmer, baal1,
baal2. Music cues (12): `dry_land`, `king_and_prophet`, `choose`, `the_test`, `baal_dance`, `louder`,
`twelve_stones`, `water_three`, `prayer`, `fire`, `the_lord_is_god`, `rain_finale`.
SFX: `dry_wind`, `drum_loop` (loop, stops at cue `louder`), `stone_thud`, `water_splash`, `whoosh_down`, `fire_roar`,
`thunder_far`, `rain_loop` (loop), `sparkle_up`.

## 8. FX

Existing ids: `sun_scorch`, `famine_haze`, `dust_road`, `zzz`, `sweat_drops`, `sunset_glow`, `dig_dirt`, `water_pour`,
`drips`, `prayer_glow`, `golden_rays`, `cloud_drift`, `storm_rain`, `heart_glow`. New aliases (manifest `fx.aliases`,
no C#): `fire_from_heaven` → `descend_light`, `altar_flash` → `hit_flash`, `altar_fire` → `bush_fire`,
`steam_puff` → `dust_puff`. No new FX class.

## 9. Integration (lead)

The manifest carries `library` (after `zacchaeus`), `strings` (`dg_elijah_<id>`) and `fx`. The `registry` entry
(order 17) is kept as `_registry_at_integration` until the pack has characters, set, animation and sheet: a merged
registry entry puts the story in the next APK (NEW-STORY.md §0).
