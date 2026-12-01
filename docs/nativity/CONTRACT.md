# The First Christmas (`nativity`) — production contract

Story: `STORY.md`; timing and words: `storyboard/story.py` (single source); look: `DESIGN.md`.
Quality bar "the David way" (docs/LESSONS.md L51, L54; Hours `07-现状分析-按大卫的方式`): whole page = ground, David's
body for every person, one colour per region on the back, dark hair / beards survive the line eraser, a look audit
(`tools/audit/`, front / 3/4 / back / clay) passes for every printed character.

## 1. Files and owners

| Role | Writes |
|---|---|
| Lead / story | `docs/nativity/{STORY,CONTRACT,DESIGN,PLAN}.md`, `docs/nativity/storyboard/story.py`, `assets/nativity/manifest.json`, `assets/nativity/faces.json` |
| Characters | `pipeline/nt_characters.py` → `assets/nativity/design.json` (characters, palette, faceDecals, sheet), `assets/nativity/model/{mary,joseph,shepherd,magus,baby}.glb`, `characters.blend`, `id_characters_2x.png/.json`, `regions_characters.json`, `preview_*.png`, `docs/nativity/design/faces/*.png`, `docs/nativity/RIG.md` |
| Angel | `assets/nativity/model/gabriel.glb` + `gabriel_paint.png` (pack #0's archangel, rescaled, fixed paint; made by `pipeline/nt_characters.py gabriel`) |
| Set | `pipeline/nt_stable.py` → `assets/nativity/model/stable.glb`, `stable.blend`, `set_id_2x.png/.json`, `assets/nativity/set/*.png`, `docs/nativity/SET.md` |
| Sheet | `tools/story/make_sheet.py nativity` (shared tool, not edited) → `assets/nativity/sheet/*`, `print/nativity-A4.*` |
| Animation | `pipeline/nt_animate.py` → `assets/nativity/anim/*.glb`, `anim/clips.json`, `docs/nativity/ANIMATION.md` |
| Voice | `tools/story/voice_nativity.py`, `tools/story/cast_nativity.json`, `assets/nativity/audio/voice/**`, `docs/nativity/VOICE.md` |
| Music + SFX | `tools/story/music_nativity.py` → `assets/nativity/audio/{music,sfx}/**`, `preview_mix.mp3`, `docs/nativity/MUSIC.md` |

Nothing outside these paths is edited by this pack. Shared files (`assets/stories.json`, `assets/library.json`,
`tools/i18n/strings.json`, `DGFxEffects.cs`) only through `tools/story/merge_packs.py`.

## 2. Cast (art-width units; David & Goliath's David is 0.30 = about 1.5 m)

Every person is **David's body** (`pipeline/dg_build.py`: head, ears, arms with four fingers and a thumb, legs with
feet, all one skin) built at David's size and then scaled uniformly by `k`; clothes are new shells on that body.

| Id | k | Height | Sheet slot (sheetX, sheetY) | Printed regions (zh / en) |
|---|---|---|---|---|
| `mary` | 0.93 | 0.279 | (−0.34, 0.015) | skin, hair, veil, dress, sash, sandals |
| `joseph` | 1.04 | 0.312 | (0.00, 0.015) | skin, hair (hair + beard), headcloth, robe, cloak, belt, sandals |
| `shepherd` | 1.00 | 0.300 | (+0.34, 0.015) | skin, hair (beard), headcloth, tunic, vest (sheepskin), belt, sandals, staff |
| `magus` | 1.03 | 0.309 | (+0.28, 0.40) second row | skin, beard, turban, crown, robe, trim, sandals, gift |
| `baby` | 0.64 | 0.148 long, lying | (−0.29, 0.425) second row | skin, hair, swaddle |
| `gabriel` | 0.645 of pack #0 | 0.40 | not printed (fixed paint `gabriel_paint.png`) | — |

Area kept free for the set's drawings: everything above y = 0.36 except the magus box x 0.16…0.42, y 0.38…0.73 and
the baby box x −0.40…−0.18, y 0.40…0.50; nothing of the set below y = 0.35 (the first row of people).

## 3. Rig

Bones = David's contract: `root hips spine chest neck head jaw shoulderL/R upperArmL/R forearmL/R handL/R thighL/R
shinL/R footL/R toeL/R` + finger bones `fingersL/R fingerTipsL/R thumbL/R` (open hands both sides; the right hand's
finger bones mirror the left), scaled by k. Extra bones: shepherd `staff` (child of handR), magus `gift` (child of
handL). The baby has the same bone names on a lying body (root at the bundle's centre on the hay, head toward −x,
face turned to +z) so `DGActor` and lip / face code find `root hips head jaw handR`.

## 4. Clips (names are `<cast>_<clip>` in the GLBs; 30 fps)

| Actor | Clips | Loops |
|---|---|---|
| mary | idle, walk, talk, surprised, accept, kneel, kneel_talk | idle walk talk kneel kneel_talk |
| joseph | idle, walk, talk, sleep, wake, point, wave | idle walk talk sleep wave |
| shepherd | idle, sit, cower, talk, run, kneel, cheer | idle sit talk run kneel cheer |
| magus | idle, walk, point, kneel_give | idle walk kneel_give |
| baby | idle, sleep, wiggle | all |
| gabriel | pack #0's 16 clips (idle hover talk bless fly_up … ) unchanged | as pack #0 |

Walk / run are travelling clips (`naturalSpeed` in clips.json). `kneel`, `kneel_talk` and `kneel_give` start from a
kneeling pose (the director cross-fades 0.25 s into them). `sleep` = sitting asleep on the bench (seat height 0.075);
`wake` = one-shot from that pose to standing, ending in the idle pose. `sit` = sitting on a rock by the fire (seat
0.045).

## 5. Timeline

`docs/nativity/storyboard/story.py` → `tools/story/build_timeline.py nativity` → `assets/nativity/timeline.json`.

## 6. Set `stable` (one page, `pipeline/nt_stable.py`)

Page coordinates: x right, z toward the viewer, art bottom edge z = 0; page x −0.62…0.62, z −1.510…+0.244; marks
must stay inside x ±0.596, z −1.486…+0.22 (LESSONS L41). Root node `stable`, all pieces children of it.

### 6.1 Ground (the David way: the whole A4 page is ground)

Node `ground`: one mesh covering the WHOLE page rectangle (x −0.62…0.62, z −1.51…+0.244) at y = 0.0005, with gentle
low relief (≤ 0.006) away from the marks and paths, and three zones: `grass` (default), `road` (the winding road from
Nazareth to the stable, ~0.07 wide) and `floor` (the stable's earth floor + hay, x −0.24…0.28, z −0.62…−0.30).
Each zone's UV0 is ONE constant texel inside its printed swatch region on the sheet (the hill `field`, the `road`
strip, the `hay` pile), chosen on clean paint (≥ 4 px from any line), so the child's colour fills the whole ground and
unpainted paper shows as `setUnpainted`. No part of the ground samples a character drawing or a line.

### 6.2 Pieces and nodes (names are the contract; hidden props are separate nodes)

| Node | Where (x, z) | Notes |
|---|---|---|
| `stable` (root) | — | |
| `ground` | whole page | §6.1 |
| `shed` | x −0.24…0.28, z −0.64…−0.50, roof to y ≈ 0.36 | open lean-to: stone back wall, two front posts at z −0.50, thatched roof over the BACK half only (nothing over z > −0.50), a lantern on the left post |
| `manger` | centre (0.02, −0.40), 0.17 × 0.07, top y 0.055 | wooden trough on legs with a hay bed; the baby lies on it at y 0.052 |
| `donkey` | (−0.16, −0.55) facing +x | static prop with a looping ear / tail clip `donkey_idle` |
| `house` | x 0.36…0.58, z −0.30…−0.10 | Mary's small white flat-roofed house in Nazareth, door facing front-left |
| `bench` | (0.47, −0.03), seat y 0.075 | Joseph sleeps on it (S03) |
| `inn` | x 0.30…0.56, z −0.86…−0.62 | Bethlehem: the inn (two storeys, glowing windows, closed door) + 2 small houses behind it |
| `fire` | (−0.33, 0.02) | campfire: stones + logs + a flame mesh with a looping flicker clip `fire_flicker` |
| `rock` | (−0.40, 0.06), seat y 0.045 | the shepherd sits on it |
| `sheep1`…`sheep4` | around (−0.48, −0.10), (−0.26, 0.14), (−0.52, 0.13), (−0.30, −0.18) | woolly sheep, looping `sheep_idle` (head bob, breathing) |
| `star` | (0.04, y 0.72, z −0.52) | eight-point star, hidden at start, shown at S06; looping `star_twinkle` (slow spin + pulse) |
| `hills` | back edge z −1.2…−0.9 | low Bethlehem hills, nothing taller than 0.18 in front of the stable |

Faces / camera targets used by story.py: `house`, `shed`, `inn`, `manger`, `fire`, `star` (bare node names; NOT `stable`, the root at the page origin).

### 6.3 Marks (story.py constants; CLEARANCE must hold)

PARK (0.80, 0.30); MANGER (0.02, −0.40); BABY (0.02, −0.405) at y 0.052; HOUSE_M (0.30, 0.03); HOUSE_G (0.12, 0.08);
BENCH_J (0.47, 0.00); DREAM_G (0.27, 0.12); ROAD_0 (0.50, 0.15) → ROAD_1 (0.24, −0.04) → ROAD_2 (0.20, −0.22);
STABLE_M (−0.125, −0.38); STABLE_J (0.165, −0.43); FIRE_S (−0.40, 0.06); FIELD_G (−0.18, 0.12); SHEP_K (−0.17, −0.27);
MAGI_0 (0.58, −0.70) → MAGI_1 (0.32, −0.30) → MAGI_K (0.13, −0.28).

## 7. Audio ids

Voice lines `nt_01`…`nt_35` (zh, en). Music cues: `nazareth_morning annunciation dream journey no_room holy_night
field_night gloria hurry_joy star_road gifts christmas_finale`. SFX: `angel_shimmer donkey_hee star_twinkle baby_coo
fire_crackle sheep_baa choir_glory gift_chime`.

## 8. FX

Only existing ids (no new C#): `sunset_glow descend_light feather_fall night bless_glow dust_road sparkle heaven_rays
golden_rays heart_glow`. `at` = an actor, `stage`, or a set node path (`stable/star`).

## 9. Manifest (Integration)

`registry`: id `nativity`, engine `story`, title 耶稣降生 / The First Christmas, sheets `nativity-A4`,
`nativity-A4-demo`, cast `gabriel mary joseph shepherd magus baby`, paint `{gabriel: gabriel_paint.png}`, set
`stable`. `library.after` = `gabriel` (the angel's own book); strings `dg_nativity_<who>` per speaking role.
