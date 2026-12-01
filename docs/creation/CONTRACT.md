# In the Beginning (`creation`) — production contract

Story: `STORY.md`; timing and words: `storyboard/story.py` (single source); look: `DESIGN.md`; plan and decisions:
`PLAN.md`. Story id `creation` · script prefix `cr` · env prefix `CR_` (scratch `$CR_WORK`, default
`/tmp/creation_work`) · set `eden` · line ids `cr_01…cr_32` · 11 shots. Every name below is fixed.
Quality bar "the David way" (DESIGN.md §0; LESSONS L51, L54, L55, L59–L61).

## 0. Content limits (child-friendly, STORY.md)

Never shown or said: God as a person or figure (voice + light only), the serpent, the forbidden tree, any fruit
being eaten, anything of Genesis 3 except the name Eve (3:20), a wound at the rib. Adam and Eve are always in their
leaf garments.

## 1. Files and owners

| Role | Writes |
|---|---|
| Lead / story | `docs/creation/{STORY,CONTRACT,DESIGN,PLAN}.md`, `docs/creation/storyboard/story.py`, `assets/creation/manifest.json`, `assets/creation/i18n.json`, `docs/creation/design/turnaround/*` |
| Characters | `pipeline/cr_characters.py` (runs `nt_characters.py` with asserted in-memory patches) → `assets/creation/design.json` (characters, palette, faceDecals, sheet), `faces.json`, `model/{adam,eve}.glb`, `characters.blend`, `id_characters_2x.*`, `regions_characters.json`, `docs/creation/design/{faces,preview_*,audit*}`, `docs/creation/RIG.md` |
| Animation | `pipeline/cr_animate.py` (runs `nt_animate.py` with patches) → `assets/creation/anim/{adam,eve}.glb`, `anim/clips.json`, `docs/creation/ANIMATION.md` |
| Set | `pipeline/cr_eden.py` → `assets/creation/model/eden.glb`, `eden.blend`, `set_id_2x.*`, `assets/creation/set/*`, design.json `set` key, `docs/creation/SET.md` |
| Sheet | `tools/story/sheet_creation.py` (a `make_sheet.py` wrapper with a stand-in registry entry and the title search) → `assets/creation/sheet/*`, `print/creation-A4.*` |
| Voice | `tools/story/voice_creation.py`, `tools/story/cast_creation.json`, `assets/creation/audio/voice/{zh,en}/**`, `docs/creation/VOICE.md` |
| Music + SFX | `tools/story/music_creation.py` → `assets/creation/audio/{music,sfx}/**`, `docs/creation/MUSIC.md` |
| FX | none: existing `FxLibrary` ids only (§8) |

Shared files (`assets/stories.json`, `assets/library.json`, `tools/i18n/strings.json`, `DGFxEffects.cs`) only through
`tools/story/merge_packs.py` under `/tmp/doodlive-merge.lock`. Never edited: `nt_*`, `jb_*`, `pl_*`, `dg_*`,
`story_kit`, `tools/audit`.

## 2. Cast (art-width units; David is 0.30 ≈ 1.5 m)

| Id | k | Height | Sheet slot (sheetX, sheetY) | Printed regions |
|---|---|---|---|---|
| `adam` | 1.04 | 0.312 | (−0.16, 0.015) | skin, hair (+ beard), tunic (leaves), belt (vine) |
| `eve` | 0.97 | 0.291 | (+0.16, 0.015) | skin, hair, dress (leaves), sash (vine) |
| `god` | — | voice + light only | — | — |

The first row x −0.30…0.30, y 0…0.37 is the characters'; the set's drawings go everywhere else. Subtitle names:
`dg_creation_<who>` (亚当 Adam, 夏娃 Eve, 上帝 God).

## 3. Rig

Bones = David's contract (`root hips spine chest neck head jaw shoulderL/R upperArmL/R forearmL/R handL/R thighL/R
shinL/R footL/R toeL/R` + finger bones), scaled by k. No prop bones.

## 4. Clips (`<cast>_<clip>`, 30 fps)

| Actor | Clips | Notes |
|---|---|---|
| adam | idle, walk, talk, sleep, wake, amazed, point, cheer, wave, sit | `sleep` = sitting cross-legged on the grass, head drooped, breathing (loop); `wake` = one-shot from `sleep` to standing, ends in idle; `point` = one arm toward what he faces |
| eve | idle, walk, talk, amazed, wave, cheer, sit | `sit` = kneeling sit back on the heels (a long dress sinks in a cross-legged sit) |

`walk` carries `naturalSpeed` in clips.json.

## 5. Timeline

`docs/creation/storyboard/story.py` → `python3 tools/story/build_timeline.py creation` → `assets/creation/timeline.json`
and `docs/creation/STORYBOARD.md`. Estimate (no voices): 11 shots, 32 lines, 246.9 s; re-timed from the voices.

## 6. Set `eden` (one page, `pipeline/cr_eden.py`)

Page coordinates: x right, z toward the viewer, art bottom edge z = 0; page x −0.62…0.62, z −1.510…+0.244.
Root node `eden`, every piece a child of it. Never face or target the root (L56).

### 6.1 Ground

`ground`: one mesh over the WHOLE page rectangle (no white paper): meadow (default), the `sea` strip along the back
edge and the `pond` at the back left; `meadow` = grass tufts, stones and small flowers scattered over it (as
`nt_stable.py build_meadow`), kept clear of the marks and walks. Each zone takes ONE clean texel rectangle inside its
printed swatch.

### 6.2 Nodes (names are the contract)

| Node | At start | Shown / hidden in | Notes |
|---|---|---|---|
| `ground`, `meadow`, `sea`, `pond` | shown | always | `sea` is an FX target (waves), `pond` the hippo's water |
| `field` | empty | — | the page centre (0, −0.40): camera target |
| `sky` | empty | — | high above the back of the page: camera / FX target for clouds, sun, moon, stars |
| `deep` | **shown** | hidden (shrinks back into the sea) S04 | dark water over the whole page, above the tufts |
| `clouds`* | hidden | shown S03 | puffy clouds high above the back |
| `trees`*, `flowers`* | hidden | shown S04 | fruit trees at the sides and back, big flower clumps |
| `sun`* | hidden | shown S05 → end | |
| `moon`*, `stars`* | hidden | shown S05, hidden at the end of S05 | |
| `fish`*, `birds`*, `eagle`* | hidden | shown S06 | fish leap in the sea / pond (loop), doves circle (loop), the eagle on a rock |
| `lions`*, `horse`*, `oxen`*, `sheep`*, `camels`*, `hippo`* | hidden | shown S07 | the hippo in the pond |

Prop paths `eden/<node>`; faces / camera targets used by story.py: `field`, `sky`, `sea`, `pond`, `lions`, `horse`,
`hippo`.

### 6.3 Marks (story.py constants; clearance must hold for every mark)

PARK (0.80, 0.30); ADAM_FORM (−0.06, −0.14); ADAM_NAME (−0.04, −0.06); ADAM_SLEEP (−0.10, −0.12); EVE_AT (0.12,
−0.10); ADAM_END (−0.08, 0.02), EVE_END (0.08, 0.02). Every actor snaps to its marks (no walks).

## 7. Audio ids

Voice lines `cr_01`…`cr_32` (zh, en); roles narrator, god, adam, eve. Music cues (11): `deep_dark first_light
sky_day land_grows sun_moon_stars fish_birds animals_parade adam_breath naming_game eve_friend very_good_rest`.
SFX: `waves_wash heaven_chime sparkle_up wind_gust star_twinkle birds_morning eagle_cry lion_purr horse_neigh
cow_moo sheep_baa camel_grunt hippo_yawn breath_whoosh`. Animal sounds short and comic.

## 8. FX

Existing `FxLibrary` ids only, no aliases, no C#: `night deep_glow heaven_rays dawn_glow cloud_drift sea_wind
calm_wave plant_grow petals butterflies golden_rays sparkle fish_splash bubbles doves_fly splash zzz heart_glow
bless_glow sunset_glow confetti`. `at` = an actor, `stage`, or a set node (`field`, `sky`, `sea`, `pond`).

## 9. Manifest (Integration)

`assets/creation/manifest.json`: `registry` (id `creation`, engine `story`, order 21, title 起初：上帝创造世界 / In
the Beginning, sheets `creation-A4`, `creation-A4-demo`, cast `adam eve`, set `eden`), `library` (after `gabriel`,
cover rendered by `tools/story/render_cover.py` through `make_covers.py`), `strings` `dg_creation_<who>`, `fx` empty.
