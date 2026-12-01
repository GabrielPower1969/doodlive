# Job and the Whirlwind (`job`) — production contract

Story: `STORY.md`; timing and words: `storyboard/story.py` (single source); look: `DESIGN.md`.
Story id `job` · script prefix `jb` · env prefix `JB_` (scratch `$JB_WORK`, default `/tmp/job_work`) · set `uz` ·
line ids `jb_01…jb_35` · 12 shots. Every name below is fixed; a role that must change one tells the lead (R13).
Quality bar "the David way" (DESIGN.md §0; docs/LESSONS.md L51, L54): whole page = ground, David's body for every
person, one colour per region on the back, dark hair / beards survive the line eraser, the look audit (`tools/audit/`,
front / 3/4 / back / clay) passes for every printed character.

## 0. Content limits (child-friendly, STORY.md)

Never shown or said: the death of Job's children (1:18-19; only "lost almost everything"), anyone inside the falling
house, Satan's figure or voice (one narrator sentence only), the potsherd (2:8), Job's wife's words (2:9), Leviathan.
The friends are comic, never cruel; the sores are a face decal and a blanket.

## 1. Files and owners

| Role | Writes |
|---|---|
| Lead / story | `docs/job/{STORY,CONTRACT,DESIGN,PLAN}.md`, `docs/job/storyboard/story.py`, `assets/job/manifest.json`, `assets/job/faces.json` |
| Characters | `pipeline/jb_characters.py` → `assets/job/design.json` (characters, palette, faceDecals, sheet), `assets/job/model/{job,eliphaz,bildad,zophar}.glb`, `characters.blend`, `id_characters_2x.png/.json`, `regions_characters.json`, `preview_*.png`, `docs/job/design/faces/*.png`, `docs/job/RIG.md` |
| Set | `pipeline/jb_uz.py` → `assets/job/model/uz.glb`, `uz.blend`, `uz_preview_*.png`, `set_id_2x.png/.json`, `assets/job/set/*.png`, `docs/job/SET.md` |
| Sheet | `tools/story/make_sheet.py job` (shared tool, not edited) → `assets/job/sheet/*`, `print/job-A4.*` |
| Animation | `pipeline/jb_animate.py` → `assets/job/anim/*.glb`, `anim/clips.json`, `contact_sheet.png`, `docs/job/ANIMATION.md` |
| Voice | `tools/story/voice_job.py`, `tools/story/cast_job.json`, `assets/job/audio/voice/**`, `docs/job/VOICE.md` |
| Music + SFX | `tools/story/music_job.py` → `assets/job/audio/{music,sfx}/**`, `preview_mix.mp3`, `docs/job/MUSIC.md` |
| FX | `assets/job/manifest.json` `fx` (none needed, §8), `docs/job/FX.md` |

Nothing outside these paths is edited by this pack. Shared files (`assets/stories.json`, `assets/library.json`,
`tools/i18n/strings.json`, `DGFxEffects.cs`) only through `tools/story/merge_packs.py` (lead). Reused, read only:
`pipeline/dg_build.py` (body); animal builders as a starting point, copied into `jb_uz.py`, not imported (sheep and
donkey: Nativity / Exodus; camels: `pipeline/js_twolands.py`; a lion: Daniel).

## 2. Cast (art-width units; David & Goliath's David is 0.30 = about 1.5 m)

Every person is **David's body** built at David's size and then scaled uniformly by `k`; clothes are new shells on
that body (DESIGN.md §0).

| Id | k | Height | Sheet slot (sheetX, sheetY) | Printed regions |
|---|---|---|---|---|
| `eliphaz` | 1.12 | 0.336 (0.37 with the cap) | (−0.34, 0.015) | skin, beard, cap, robe |
| `job` | 1.04 | 0.312 | (0.00, 0.015) | skin, hair + beard, robe, mantle, sash |
| `zophar` | 1.00 | 0.300 | (+0.34, 0.015) | skin, hair + beard, tunic, belt |
| `bildad` | 0.90 | 0.270 (+ turban) | (−0.28, 0.40) second row | skin, beard, turban, robe |
| `god` | — | voice only | — | — |

Area kept free for the set's drawings: everything above y = 0.38 except the Bildad box x −0.42…−0.14, y 0.38…0.72;
nothing of the set below y = 0.37 (the first row of people; Eliphaz's cap reaches 0.385). Subtitle names:
`dg_job_<who>` (约伯 Job, 以利法 Eliphaz, 比勒达 Bildad, 琐法 Zophar, 上帝 God).

## 3. Rig

Bones = David's contract: `root hips spine chest neck head jaw shoulderL/R upperArmL/R forearmL/R handL/R thighL/R
shinL/R footL/R toeL/R` + finger bones `fingersL/R fingerTipsL/R thumbL/R`, scaled by k. Prop bone (hidden by
default): job `blanket` (child of chest; S05-S11). Cloth bone: eliphaz `beard1` (spring on the long beard, chest).

## 4. Clips (names are `<cast>_<clip>` in the GLBs; 30 fps)

The people share one body, so a clip authored once plays on all of them (k scales the root motion): `idle walk sit
duck peek plead cheer` are authored once and baked per actor.

| Actor | Clips | Notes |
|---|---|---|
| job | idle, walk, talk, wave, cheer, kneel, pray, sit; **praise** (standing, hands lifted to the sky), **worried** (hands to the head), **scratch** (seated, scratching both arms, comic), **sit_talk** (seated, hands out), **sit_look_up** (seated, face and one hand up), **stand_up** (one-shot from `sit` on the ash heap to standing, ends in idle), **amazed** (standing, turning to look) | `sit*` at seat y 0.02 (the ash heap top); `pray` is kneeling, hands lifted (S04 and S11, from `kneel`) |
| eliphaz | idle, walk, sit, duck, peek, plead, cheer; **shocked** (steps back, hands up), **wag_finger** (lecture, long finger wagging) | `plead` = kneel down, hands together (one-shot into a loop) |
| bildad | idle, walk, sit, duck, peek, plead, cheer; **arms_crossed** ("Hmph", a little bounce of the belly) | |
| zophar | idle, walk, sit, duck, peek, plead, cheer; **rant** (both arms waving, impatient) | |

`sit` = sitting on the ground cross-legged, hips 0.04 above the base. `duck` = crouch with hands over the head
(one-shot into a loop); `peek` = the same crouch, peeking between the fingers (loop). Travel clip `walk` carries
`naturalSpeed` in clips.json.

## 5. Timeline

`docs/job/storyboard/story.py` → `python3 tools/story/build_timeline.py job` → `assets/job/timeline.json` and
`docs/job/STORYBOARD.md`. Estimate (no voices yet): 12 shots, 35 lines, 263.8 s.

## 6. Set `uz` (one page, `pipeline/jb_uz.py`)

Page coordinates: x right, z toward the viewer, art bottom edge z = 0; page x −0.62…0.62, z −1.510…+0.244; marks
stay inside x ±0.596, z −1.486…+0.22. Root node `uz`, all pieces children of it.

### 6.1 Ground (the whole A4 page is ground)

Node `ground`: one mesh over the WHOLE page rectangle at y = 0.0005 with gentle relief (≤ 0.006) away from the marks,
and four zones: `pasture` (default), `field` (two golden fields at the sides), `path` (~0.06 wide, from the left edge
to the ash heap and on to the house) and `sea` (the back strip, z < −1.32). Each zone's UV0 is ONE constant texel inside
its printed swatch on the sheet, on clean paint (≥ 4 px from any line); unpainted paper shows as `setUnpainted`. No
part of the ground samples a character drawing or a line.

### 6.2 Pieces and nodes (names are the contract; hidden props are separate nodes)

| Node | Where (x, z) | Notes |
|---|---|---|
| `uz` (root) | — | |
| `ground` | whole page | §6.1 |
| `field` | empty at (0.0, −0.40) | the page centre: a camera target |
| `house` | x −0.16…0.26, z −1.05…−0.78, roof ≤ 0.24 | Job's farmhouse; hidden S03 → shown S12 |
| `ruin`* | same place, ≤ 0.08 high | stones + two beams; shown S03 → hidden S12 |
| `ash` | (0.02, −0.22), radius 0.07, top y 0.02 | the ash heap with three broken pots |
| `sheep` / `oxen` / `camels` / `donkeys` | around (0.38, −0.40) / (−0.42, −0.42) / (−0.42, −0.74) / (0.42, −0.74) | herds (groups of static animals with a looping idle each); hidden in S03 one by one → shown S12 |
| `moreSheep` / `moreOxen` / `moreCamels` / `moreDonkeys`* | beside each herd, toward the page edge | the doubles; shown S12 |
| `lions`* / `horse`* / `eagle`* / `ostrich`* / `hippo`* | (−0.42, −0.46) / (0.40, −0.44) / (−0.44, −0.90) on a rock, top ≤ 0.30 / (0.44, −0.78) / (−0.14, −1.18) in a pond | God's creatures; shown in S10, hidden at the end of S11 |
| `pond` | (−0.14, −1.18), 0.20 × 0.12 | water, always there (the hippo's place) |
| `sea` | back strip z −1.49…−1.32 | far waves; an FX target |
| `whirl`* | (0.30, −1.10), base radius 0.10, height ≤ 0.85 | the whirlwind; shown S09 → hidden S11; looping action `whirlSpin` (8 s, seamless) |
| `trees` | two oaks at the sides, (−0.56, −0.30) and (0.56, −0.20) | never in front of a mark |

(* = hidden at the start.) Faces / camera targets used by story.py: `field`, `house`, `ruin`, `ash`, `whirl`, `sheep`,
`sea`, `lions`, `eagle`, `hippo`; prop paths `uz/<node>`.

### 6.3 Marks (story.py constants; CLEARANCE must hold for every mark and straight path)

PARK (0.80, 0.30); JOB_FARM (0.20, −0.24) (S01 walk-in from (0.12, −0.18)); JOB_KNEEL (0.04, −0.08); ASH (0.02, −0.22)
at y 0.02; SIT_E (−0.22, −0.16), SIT_B (−0.12, −0.02), SIT_Z (0.25, −0.15); STAND_E (−0.21, −0.12), STAND_B (−0.11,
0.01), STAND_Z (0.24, −0.10) (S07-S11; the friends duck, peek and kneel there); arrivals ARR_E (−0.58, −0.02) →
(−0.30, −0.10), ARR_B (−0.58, 0.10) → (−0.24, 0.04), ARR_Z (0.58, −0.06) → (0.38, −0.10); finale END_E (−0.32, 0.03),
END_B (−0.17, 0.08), END_J (0.02, 0.02), END_Z (0.18, 0.06).

## 7. Audio ids

Voice lines `jb_01`…`jb_35` (zh, en; yue later); roles narrator, job, god, eliphaz, bildad, zophar. Music cues (12):
`uz_morning heaven_talk bad_news still_praise itchy_ash three_friends wrong_words like_gold whirlwind creation_tour
job_understands double_blessing`. SFX: `birds_morning`, `sheep_baa`, `heaven_chime`, `wind_gust`, `house_crash`,
`scratch`, `whirl_roar`, `star_twinkle`, `waves_wash`, `lion_purr`, `horse_neigh`, `eagle_cry`, `ostrich_honk`,
`hippo_yawn`, `sparkle_up`, `cow_moo`, `camel_grunt`, `donkey_hee`, `crowd_cheer`. Animal sounds short and comic
(PITFALLS M4).

## 8. FX

Existing `FxLibrary` ids only, no aliases, no C#: `dawn_glow heaven_rays tension_dim golden_rays dust_road wing_gust
dust_puff prayer_glow night steam_puff sparkle sea_wind wave_splash calm_wave bless_glow heart_glow confetti`.
(`dawn_glow`, `prayer_glow`, `sea_wind`, `wave_splash` are registered by the Daniel, Esther, Exodus and Real Miracles
packs.) `at` = an actor, `stage`, or a set node (`house`, `ruin`, `whirl`, `sea`, `uz/oxen` …).

## 9. Manifest (Integration)

`library` (after `jonah`), `strings` `dg_job_<who>` per speaking role, `fx` empty. The `registry` entry (id `job`,
engine `story`, title 约伯与旋风 / Job and the Whirlwind, sheets `job-A4`, `job-A4-demo`, cast `job eliphaz bildad
zophar`, set `uz`) is kept as `_registry_at_integration` until characters, set, animation and sheet exist: a merged
registry entry puts the story in the next APK.

## 10. Changes made at stages 2-4 (2026-12-02; Characters / Set / Sheet / Animation)

- §1 Sheet: `tools/story/sheet_job.py` (a make_sheet.py wrapper with a stand-in registry entry, like
  `sheet_zacchaeus.py`) until Integration adds the registry entry; make_sheet.py itself is unchanged. Title band:
  box 70, gap 56, cy 98 (worst NCC against every other sheet 0.463, david-goliath).
- §3 Job's `blanket` is not a bone: it is a mesh node named `blanket` under `job_rig`, skinned to the chest,
  shoulders, spine and hips (so it follows sitting, scratching and praying); `prop("job/blanket")` finds it by name
  (DGActor.Bone looks up any child transform). It takes a texel of the set's ash-heap drawing (grey), not the robe's.
  Eliphaz's `beard1` is a child of `jaw` (not chest).
- §2 Printed regions as listed; sandals take the colour of another region (job mantle, eliphaz cap, bildad beard,
  zophar belt); Eliphaz's cap band takes the robe region; Job's mantle is an open over-robe (both shoulders).
- §4 `sit` = cross-legged, hips 0.036 × k above the base; `duck` and `shocked` are one-shots that hold their last
  frame; `plead`, `kneel`, `pray` loop from the kneeling pose. Eliphaz has a `joy` face too (finale cheer).
- §6 Set: see SET.md (oak positions, oxen and camel centres moved; no mark changes needed).
