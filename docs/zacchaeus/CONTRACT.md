# Zacchaeus — contract (ids, files, names)

Story id `zacchaeus` · script prefix `zc` · env prefix `ZC_` (scratch `$ZC_WORK`, default `/tmp/zacchaeus_work`) · set
`jericho` · line ids `zc_01…zc_31` · 12 shots. Every name below is fixed; a role that must change one tells the lead.

## 1. Files and owners

| Role | Files (only these) | Kit / reused code |
|---|---|---|
| Lead | `docs/zacchaeus/{STORY,DESIGN,CONTRACT,PLAN}.md`, `docs/zacchaeus/storyboard/story.py`, `assets/zacchaeus/{manifest,faces,i18n}.json` | `build_timeline.py` |
| Characters | `pipeline/zc_characters.py`, `assets/zacchaeus/model/{jesus,zacchaeus,seller1,seller2}.glb`, `characters.blend`, `extras_paint.png`, `id_characters_2x.*`, `regions_characters.json`, `preview_*.png`, `docs/zacchaeus/design/faces/*`, `docs/zacchaeus/RIG.md` | runs `pipeline/ls_characters.py` with patched literals (the `pe_characters.py` method) + a new printed `build_zacchaeus` (friend body spec, own costume, seven faces) |
| Set + sheet | `pipeline/zc_jericho.py`, `assets/zacchaeus/model/jericho.{glb,blend}`, `jericho_preview_*.png`, `set_id_2x.*`, `assets/zacchaeus/design.json`, `tools/story/sheet_zacchaeus.py`, `assets/zacchaeus/sheet/*`, `print/zacchaeus-A4{,-colored}.pdf`, `print/zacchaeus-A4.png`, `docs/zacchaeus/SET.md` | `story_kit/stage.py` + the machinery of `bb_shinar.py` (copied), new pieces and drawings |
| Animation | `pipeline/zc_animate.py`, `assets/zacchaeus/anim/*`, `docs/zacchaeus/ANIMATION.md` | runs `pipeline/ls_animate.py` with patches (reused Jesus / seller / disciple clips) + the new clips in `zc_animate.py` |
| Voice | `tools/story/cast_zacchaeus.json`, `tools/story/voice_zacchaeus.py`, `assets/zacchaeus/audio/voice/**`, `docs/zacchaeus/VOICE.md` | `voice.py` + the peter guards; Cantonese `voice_yue.py` |
| Music + SFX | `tools/story/music_zacchaeus.py`, `assets/zacchaeus/audio/{music,sfx}/**`, `preview_mix.mp3`, `docs/zacchaeus/MUSIC.md` | `music_kit.py`, `music_miracles.JESUS` |
| FX | `assets/zacchaeus/manifest.json` `fx`, `docs/zacchaeus/FX.md` | existing `FxLibrary` ids only |

No kit file and no other pack's file is edited. `tools/story/merge_packs.py` and `tools/i18n/merge.py` are run by the
lead only.

## 2. Cast, sizes, sheet

| Id | Height (art units) | Real-world (0.36 = 1.75 m) | Sheet | Paint |
|---|---|---|---|---|
| `jesus` | 0.36 | 1.73 m | centre, sheetX 0.0 | printed |
| `zacchaeus` | 0.285 (incl. turban) | 1.39 m | left, sheetX −0.32 | printed |
| `seller1` (the baker) | 0.33 | 1.60 m | off the sheet | `extras_paint.png` |
| `seller2` (the farmer) | 0.35 | 1.70 m | off the sheet | `extras_paint.png` |

Actor ids `seller1` / `seller2` are the rig ids of The King Who Serves' sellers; their subtitle names are `dg_zacchaeus_seller1` (卖饼的大叔 / The baker) and `dg_zacchaeus_seller2` (种田的大叔 / The farmer).

The right figure slot (sheetX 0.32) holds the sycamore-fig tree's own drawing.

## 3. Bones and props

Jesus: the Real Miracles / The King Who Serves skeleton (every reused clip plays). Zacchaeus: the contract skeleton
(`docs/lastsupper/RIG.md`) + `pouch` (spring, parent hips). No prop bones (the coins are set nodes `coinStack`, `giftCoins`).
seller1 / seller2: the seller rigs unchanged.

## 4. Clips (`assets/zacchaeus/anim/clips.json`)

| Char | Clips |
|---|---|
| jesus | idle, talk, walk, laugh, wave (The King Who Serves), teach (Real Miracles), **look_up**, **call_up** (new) |
| zacchaeus (new unless noted) | idle, walk, run, wave, amazed, count_coins, shoo, lonely, hop, think, **climb_up**, peek, branch_cower, branch_amazed, **climb_down**, promise, give_back; talk, laugh, cheer (The King Who Serves disciple functions) |
| seller1 / seller2 | idle, walk (The King Who Serves); argue (= s_shout), amazed (= s_shock), talk, cheer (disciple functions), wave, laugh (reused), refuse (new) |

Root-motion clips (the timeline snaps the base afterwards with blend 0; the poses match within 1 mm, measured):
- `climb_up` (186 f) starts at TREE_FOOT facing `tree`; ends with the root at the seat (climb space (0.095, 0.365,
  −0.058), yaw 141.5) → `act(peek, to=TREE_BRANCH, y=BRANCH_Y, face=viewer, snap=True, blend=0)`.
- `climb_down` (96 f) starts at TREE_BRANCH facing `viewer`; ends at LAND (offset (0, −0.365, 0.03), yaw toward Jesus
  at UNDER_TREE) → `act(idle, to=LAND, y=0, face=jesus, snap=True, blend=0)`.
- Branch clips (`peek`, `branch_cower`, `branch_amazed`) are at base TREE_BRANCH, y BRANCH_Y (the branch top), facing
  `viewer`; the body heads along the branch (root yaw −38.5) and the legs hang below the base (meshMinY −0.085 is
  expected there).

## 5. Timeline

`docs/zacchaeus/storyboard/story.py` is the single source of words and timing; `build_timeline.py zacchaeus` writes
`assets/zacchaeus/timeline.json` and `docs/zacchaeus/STORYBOARD.md`.

## 6. Set `jericho` (root node `jericho`) — marks (built: `pipeline/zc_jericho.py`, CLEARANCE OK)

Nodes: `ground`, `street`, `booth`, `coinStack`, `giftCoins`*, `house`, `feastTable`*, `backHouses`, `gate`, `palms`,
`pots`, `tree` (empties `tree/fork`, `tree/branch`, `tree/climbPath0..3`) (* = hidden at the start).

| Mark | (x, z, y) | Use |
|---|---|---|
| BOOTH_Z / BOOTH_B / BOOTH_F | (−0.42, 0.03) / (−0.26, 0.20) / (−0.16, 0.17) | S01-S02 at the booth |
| CROWD_B / CROWD_F | (0.10, 0.06) / (0.17, 0.00) | S03-S04 the neighbours on the street |
| HOP_Z0 → HOP_Z1 | (0.02, 0.13) → (0.11, 0.13) | S04 hops behind them |
| TREE / TREE_FOOT / TREE_BRANCH / LAND | (0.30, −0.12) / (0.30, −0.02) / (0.205, 0.038, y 0.365) / (0.205, 0.068); fork y 0.19 | S05-S08 |
| GATE → ROAD_J → UNDER_TREE | (0.50, −0.45) → (0.44, −0.04) → (0.33, 0.10) | S06 Jesus arrives |
| HOUSE_J / _Z / _B / _F | (−0.30, −0.22) / (−0.20, −0.18) / (−0.08, −0.10) / (−0.03, −0.18) | S09-S11 courtyard |
| END_J / END_Z | (−0.06, 0.06) / (0.05, 0.08) | S12 |

## 7. Audio ids

Voices: `assets/zacchaeus/audio/voice/{zh,en,yue}/zc_01…zc_31.{wav,mp3}`; roles narrator, jesus, zacchaeus, seller1 (baker),
seller2 (farmer). Music cues (12): `jericho_morning`, `lonely_coins`, `news_runs`, `too_short`, `climb`, `jesus_comes`,
`my_name`, `down_with_joy`, `a_new_heart`, `four_times`, `seek_and_save`, `finale`. SFX: `street_bustle` (loop),
`coin_clink`, `crowd_murmur`, `leaves_rustle`, `hop_land`, `coin_shower`.

## 8. FX

Existing ids only: `dawn_glow`, `golden_rays`, `sparkle`, `heart_glow`. No aliases, no new class.

## 9. Integration (lead)

The manifest carries the `registry` entry (order 16, cast jesus / zacchaeus / seller1 / seller2, paint for the sellers,
set jericho) and `library` (after `babel`). `pack.json` is generated (stand-in registry from the manifest).
