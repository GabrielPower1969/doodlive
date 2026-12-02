# Three Friends in the Fire (`furnace`) — production contract

Story: `STORY.md`; timing and words: `storyboard/story.py` (single source); look: `DESIGN.md`; decisions: `PLAN.md`.
Story id `furnace` · script prefix `fu` · env prefix `FU_` (scratch `$FU_WORK`, default `/tmp/furnace_work`) · set
`dura` · line ids `fu_01…fu_30` · 11 shots. Quality bar "the David way" with the 2026-12-02 detail pass (LESSONS
L51, L54, L55, L59-L61): whole page = ground (with tufts and stones), David's body for every person, phone-size faces,
cloth folds, rolled hems and cuff bands, one colour per region on the back, dark hair and beards survive the line eraser,
the look audit (`tools/audit/`, front / 3/4 / back / clay) passes for every printed character.

## 0. Content limits (STORY.md §0)

Never shown or said: the soldiers killed by the heat (3:22), any soldier, ropes on screen, anything burning a person.
The king is comic when angry and kind at the end.

## 1. Files

| Role | Writes |
|---|---|
| Story | `docs/furnace/{STORY,CONTRACT,DESIGN,PLAN}.md`, `docs/furnace/storyboard/story.py`, `assets/furnace/{manifest,i18n}.json` |
| Characters | `pipeline/fu_characters.py` → `assets/furnace/design.json` (characters, palette, faceDecals, sheet), `assets/furnace/model/{characters.blend, id_characters_2x.*, regions_characters.json, gabriel_paint.png, face3d_gabriel.json, eyes_gabriel.png}`, `docs/furnace/design/{faces/*,preview_*.png}` |
| Set | `pipeline/fu_dura.py` → `assets/furnace/model/{dura.glb, dura.blend, set_id_2x.*}`, `assets/furnace/set/*.png`, design.json `set` |
| Sheet | `tools/story/sheet_furnace.py` (make_sheet.py wrapper) → `assets/furnace/sheet/*`, `print/furnace-A4.*` |
| Animation | `pipeline/fu_animate.py` → `assets/furnace/anim/{shadrach,meshach,abednego,king}.glb`, `anim/clips.json` (+ gabriel's pack #0 clips); `fu_characters.py gabriel` → `anim/gabriel.glb` |
| Voice | `tools/story/voice_furnace.py`, `tools/story/cast_furnace.json` → `assets/furnace/audio/voice/{zh,en}/*` |
| Music + SFX | `tools/story/music_furnace.py` → `assets/furnace/audio/{music,sfx}/*`, `preview_mix.mp3`, `docs/furnace/MUSIC.md` |

Reused read-only (exec'd with asserted in-memory patches, never edited): `pipeline/nt_characters.py`,
`pipeline/nt_animate.py` (→ `dg_build.py`, `dg_animate.py`); machinery copied from `pipeline/nt_stable.py` into
`fu_dura.py`; `tools/story/music_job.py` engine glue copied into `music_furnace.py`.

## 2. Cast (art-width units; David is 0.30)

| Id | k | Height | Sheet slot | Printed regions |
|---|---|---|---|---|
| `shadrach` | 1.00 | 0.300 | (−0.34, 0.015) | skin, hair, tunic, band, sash |
| `meshach` | 1.02 | 0.306 | (0.00, 0.015) | skin, tunic, headcloth, band (cord + belt) |
| `abednego` | 0.98 | 0.294 | (+0.34, 0.015) | skin, hair, tunic, sash, cap |
| `king` | 1.08 | 0.324 (+ cap ~0.37) | (+0.29, 0.385) second row | skin, hair (+ beard), robe, shawl, cap (+ ribbons), gold (cap bands, trims, fringes, belt, cuffs, staff) |
| `gabriel` | 0.645 × pack #0 | 0.40 | not printed (`registry.paint.gabriel = gabriel_paint.png`) | — |

Subtitle names: `dg_furnace_<who>` (尼布甲尼撒王 King Nebuchadnezzar, 沙得拉 Shadrach, 米煞 Meshach, 亚伯尼歌 Abednego).

## 3. Rig

David's bones (`root hips spine chest neck head jaw shoulder/upperArm/forearm/hand L/R` + fingers, `thigh/shin/foot/toe
L/R`), scaled by k. Prop bone: king `staff` (child of handR, as nativity's shepherd; the bake keeps it upright in
the fist with its foot on the ground). gabriel: pack #0's rig and clips unchanged.

## 4. Clips (`<cast>_<clip>`, 30 fps)

| Actor | Clips |
|---|---|
| shadrach, meshach, abednego | idle, walk, talk, cheer, wave, praise, **stand_firm** (tall, hands clasped), **point_up** (talking, pointing to heaven), **shake_head** (polite no), **amazed**, **sniff** (comic) |
| king | idle, walk, talk, cheer, wave, praise, **proud**, **point** (one-shot), **angry** (comic, foot stamp), **shocked** (one-shot), **call**: the staff stays in his right fist, gestures with the left hand |
| gabriel | pack #0: idle, walk, bless, spread_wings, … (anim/clips.json) |

## 5. Timeline

`storyboard/story.py` → `python3 tools/story/build_timeline.py furnace` → `assets/furnace/timeline.json`.

## 6. Set `dura` (`pipeline/fu_dura.py`)

Page x −0.62…0.62, z −1.51…+0.244. Root `dura`; children:

| Node | Where (x, z) | Notes |
|---|---|---|
| `ground` | whole page | zones sand (default) / road (gate → front), dunes ≤ 0.006 |
| `tufts` | over the sand | dry tufts, some green, stones, a few flowers (no raster) |
| `field` | empty (0.0, −0.40) | camera target |
| `wall` | z −1.45…−1.38, h 0.15 | mud brick; blue gate (towers 0.26) at x −0.14…0.14 |
| `statue` | plinth (−0.34, −1.06), top 0.54 | node origin at h 0.30 |
| `furnace` | outer x −0.04…0.48, z −1.04…−0.62; door x 0.03…0.41 | node origin (0.22, −0.80) = camera target |
| `fire` | armature + `fireFlame` | 12 looping flames along the inner walls (`fire_flicker`, 2 s) |
| `blaze`* | armature + `blazeFlame` | tall flames + chimney flame (`blaze_roar`, 2 s); S06 → S08 |
| `dais` | (−0.42, −0.30), top 0.03 | steps + gold throne + red cushion |
| `palms` | (−0.56, −0.80), (0.56, −0.38), (0.55, −1.22) | |
| `crowd`* | six people kneeling and bowing to the statue (the cast's David bodies posed, 2026-12-02), hips x −0.50…−0.16, z −0.80…−0.57 | S02 → S04 |

(* hidden at the start.) Marks: see `story.py` and `fu_dura.py MARKS` (clearance OK for every mark and walk).

## 7. Audio ids

Voice `fu_01…fu_30` (zh, en); roles narrator, king, shadrach, meshach, abednego. Music cues (11): `gold_statue
the_order still_standing king_angry brave_answer seven_times four_in_fire come_out not_a_hair king_praises be_brave`.
SFX: `shine fanfare grumble fire_roar angel_chime crowd_cheer sparkle_up`.

## 8. FX

Existing `FxLibrary` ids only, no new C#: `dawn_glow crown_sparkle trumpet_notes music_notes anger_steam faith_glow
kiln_fire sun_scorch angel_light heaven_rays feather_fall sparkle golden_rays confetti heart_glow` (`kiln_fire` is the
Babel pack's alias of `brazier_fire`, `dawn_glow` the Daniel pack's).

## 9. Manifest

Registry order 22 (creation takes 21), cast `gabriel shadrach meshach abednego king` with `paint.gabriel`, set `dura`;
library after `daniel`, rendered cover (S07 in the furnace).
