# Paul and the Big Storm (`paul`) — production contract

Story: `STORY.md`; timing and words: `storyboard/story.py` (single source); look: `DESIGN.md`.
Story id `paul` · script prefix `pl` · env prefix `PL_` (scratch `$PL_WORK`, default `/tmp/paul_work`) · set `malta` ·
line ids `pl_01…pl_38` · 12 shots. Every name below is fixed; a role that must change one tells the lead (R13).
Quality bar "the David way" (DESIGN.md §0; docs/LESSONS.md L51, L54): whole page = ground, David's body for every
person, one colour per region on the back, dark hair / beards survive the line eraser, the look audit (`tools/audit/`,
front / 3/4 / back / clay) passes for every printed character.

## 1. Files and owners

| Role | Writes |
|---|---|
| Lead / story | `docs/paul/{STORY,CONTRACT,DESIGN,PLAN}.md`, `docs/paul/storyboard/story.py`, `assets/paul/manifest.json`, `assets/paul/faces.json` |
| Characters | `pipeline/pl_characters.py` → `assets/paul/design.json` (characters, palette, faceDecals, sheet), `assets/paul/model/{paul,julius,skipper,publius,elder}.glb`, `characters.blend`, `extras_paint.png` (elder), `id_characters_2x.png/.json`, `regions_characters.json`, `preview_*.png`, `docs/paul/design/faces/*.png`, `docs/paul/RIG.md` |
| Angel | `assets/paul/model/gabriel.glb` + `gabriel_paint.png` (pack #0's archangel, rescaled, fixed paint; `pipeline/pl_characters.py gabriel`, the same recipe as `nt_characters.py gabriel`) |
| Set | `pipeline/pl_malta.py` → `assets/paul/model/malta.glb`, `malta.blend`, `malta_preview_*.png`, `set_id_2x.png/.json`, `assets/paul/set/*.png`, `docs/paul/SET.md` |
| Sheet | `tools/story/make_sheet.py paul` (shared tool, not edited) → `assets/paul/sheet/*`, `print/paul-A4.*` |
| Animation | `pipeline/pl_animate.py` → `assets/paul/anim/*.glb`, `anim/clips.json`, `contact_sheet.png`, `docs/paul/ANIMATION.md` |
| Voice | `tools/story/voice_paul.py`, `tools/story/cast_paul.json`, `assets/paul/audio/voice/**`, `docs/paul/VOICE.md` |
| Music + SFX | `tools/story/music_paul.py` → `assets/paul/audio/{music,sfx}/**`, `preview_mix.mp3`, `docs/paul/MUSIC.md` |
| FX | `assets/paul/manifest.json` `fx` (none needed, §8), `docs/paul/FX.md` |

Nothing outside these paths is edited by this pack. Shared files (`assets/stories.json`, `assets/library.json`,
`tools/i18n/strings.json`, `DGFxEffects.cs`) only through `tools/story/merge_packs.py` (lead). Reused, read only:
`pipeline/dg_build.py` (body), pack #0's angel (`assets/gabriel/model/gabriel.glb`, its 16 clips),
`pipeline/jn_coast.py` (the Jonah ship: a starting point for the hull, copied, not imported).

## 2. Cast (art-width units; David & Goliath's David is 0.30 = about 1.5 m)

Every person is **David's body** built at David's size and then scaled uniformly by `k`; clothes are new shells on
that body (DESIGN.md §0).

| Id | k | Height | Sheet slot (sheetX, sheetY) | Printed regions |
|---|---|---|---|---|
| `julius` | 1.06 | 0.318 (0.353 with the crest) | (−0.34, 0.015) | skin, helmet, crest, armour, tunic, cloak |
| `paul` | 1.02 | 0.306 | (0.00, 0.015) | skin, hair + beard, robe, cloak, belt |
| `skipper` | 0.96 | 0.288 (+ cap) | (+0.34, 0.015) | skin, beard, cap, tunic, stripes |
| `publius` | 1.05 | 0.315 | (+0.28, 0.40) second row | skin, hair + beard, tunic, mantle, sash |
| `elder` | 0.97 | 0.291 | not printed (`extras_paint.png`) | — |
| `gabriel` | 0.645 of pack #0 | 0.40 | not printed (`gabriel_paint.png`) | — |

Area kept free for the set's drawings: everything above y = 0.36 except the Publius box x 0.15…0.41, y 0.38…0.75;
nothing of the set below y = 0.35 (the first row of people). Actor ids `skipper` and `elder` are new on purpose
(`captain` is Jonah's and `father` the Prodigal's, PITFALLS I4); subtitle names: `dg_paul_skipper` 船长 / The captain,
`dg_paul_gabriel` 天使 / The angel.

## 3. Rig

Bones = David's contract: `root hips spine chest neck head jaw shoulderL/R upperArmL/R forearmL/R handL/R thighL/R
shinL/R footL/R toeL/R` + finger bones `fingersL/R fingerTipsL/R thumbL/R`, scaled by k. Cloth bone: julius `cloak1`
(spring, chest). Prop bones (hidden by default): paul `bread` (handR), `sticks` (handR), `viper` (handL) — the prop meshes are
children of these bones in the GLB; "hidden by default" = story.py S01 hides `paul/bread`, `paul/sticks`, `paul/viper`. The elder
has the same bones; his lying clips rest the body on the bed (root at the mattress top, BED_Y 0.05, head toward −x,
face turned to +z). Gabriel: pack #0's rig unchanged.

## 4. Clips (names are `<cast>_<clip>` in the GLBs; 30 fps)

The people share one body, so a clip authored once plays on all of them (k scales the root motion): `idle walk talk
wave cheer point hold_on wade` are authored once and baked per actor.

| Actor | Clips | Notes |
|---|---|---|
| paul | idle, walk, talk, wave, cheer, pray, hold_on, wade; **warn**, **encourage**, **give_thanks**, **gather**, **feed_fire**, **shake_off**, **lay_hands** | `pray` = kneeling, hands folded (on the deck, S05); `give_thanks` raises the loaf, then breaks it (bread prop); `gather` bends and picks up the bundle (sticks prop shown by the timeline at +0.8 s); `feed_fire` bends and drops it; `shake_off` flings the left hand (viper hidden by the timeline at +0.5 s); `lay_hands` = kneeling lead-in, then both hands forward, eyes closed (loop) |
| julius | idle, walk, talk, cheer, point, hold_on, wade; **think** (hand on chin), **command** (arm sweeps out, firm) | |
| skipper | idle, walk, talk, wave, cheer, point, hold_on, wade; **laugh_boast** (leans back, pats belly), **steer** (both hands on the steering oar, swaying), **throw** (heaves a sack over the rail), **surprised**, **eat** (sits on the deck, munching) | `eat` is seated (hips 0.04 above the base) |
| publius | idle, walk, talk, wave, cheer; **welcome** (arms open, beckoning), **gasp** (hands to cheeks, a step back), **amazed** (leans in) | |
| elder | idle, wave; **lie_sick** (lying, slow toss, loop), **sit_up** (one-shot from lying to sitting up, beaming, ending seated) | in bed: the body runs along x centred on ELDER_BED, so both clips keep `face="viewer"` (2026-12-02: sit_up was `face="paul"`, which would turn the bed-long body across the bed) |
| gabriel | pack #0's clips; used: idle, hover, talk, bless, fly_up | |

Travel clips (`walk`, `wade`) carry `naturalSpeed` in clips.json. `hold_on` is a loop with feet planted (no glide).

## 5. Timeline

`docs/paul/storyboard/story.py` → `python3 tools/story/build_timeline.py paul` → `assets/paul/timeline.json` and
`docs/paul/STORYBOARD.md`. Estimate (no voices yet): 12 shots, 38 lines, 265.6 s.

## 6. Set `malta` (one page, `pipeline/pl_malta.py`)

Page coordinates: x right, z toward the viewer, art bottom edge z = 0; page x −0.62…0.62, z −1.510…+0.244; marks
stay inside x ±0.596, z −1.486…+0.22. Root node `malta`, all pieces children of it.

### 6.1 Ground (the whole A4 page is ground)

Node `ground`: one mesh over the WHOLE page rectangle at y = 0.0005 with three zones: `sea` (back left; the water's
edge runs (−0.60, −0.20) → (−0.10, −0.22) → (0.06, −0.30) → (0.12, −0.50) → (0.20, −1.49)), `sand` (the front strip
and the right side up to the hill) and `grass` (the hill round the villa, x > 0.22, z < −0.55). Each zone's UV0 is ONE
constant texel inside its printed swatch on the sheet, on clean paint (≥ 4 px from any line); unpainted paper shows as
`setUnpainted`. No part of the ground samples a character drawing or a line.

### 6.2 Pieces and nodes (names are the contract; hidden props are separate nodes)

| Node | Where (x, z) | Notes |
|---|---|---|
| `malta` (root) | — | |
| `ground` | whole page | §6.1 |
| `ship` | hull x −0.56…−0.06, z −0.60…−0.42, bow +x; deck top **y = 0.10**; mast (−0.30, −0.51), top ≤ 0.55 | Roman grain ship; looping action `shipRock` (6 s, ±2° roll, seamless) |
| `sail` | on the mast, y 0.272…0.52 (2026-12-02, was 0.22: overhead clearance for J_DECK / S_CARGO), set back on the mast's back side | hidden S04 (lowered) → shown S12 |
| `stern` | x −0.56…−0.44 of the hull, the swan-neck post and both steering oars | hidden S08 (breaks away) → shown S12; nobody stands there from S07 |
| `cargo` | sacks + jars behind the mast at x −0.27…−0.17, z −0.59…−0.53 (2026-12-02: right of S_CARGO, off the S04 walk), top ≤ 0.16 | hidden S04 → shown S12 |
| `sandbar` | (−0.01, −0.50), 0.14 × 0.12, under the bow | pale sand shape in the water (paint); an FX target |
| `planks`* | five planks in the water between the hull and the front beach, x −0.50…−0.05, z −0.38…−0.24 | shown S09 → hidden S12 |
| `crete` | back-left edge z −1.49…−1.20, x < −0.10 | far hills + a tiny lighthouse, ≤ 0.12 high |
| `beach` | empty at (−0.05, −0.05) | the front beach's centre: a camera target |
| `rocks` | at the waterline, e.g. (−0.56, −0.18), (0.10, −0.34), (0.16, −0.62) | low, ≤ 0.04 |
| `fire` | (0.18, −0.08), ring radius 0.05 | stones + logs; flames are FX (`beach_fire`) |
| `sticks` | (−0.03, 0.13) (2026-12-02, was (−0.10, 0.08): clear of END_J) | a small pile of sticks |
| `villa` | x 0.26…0.56, z −0.98…−0.80, roof ≤ 0.30 | white house, tiled roof, porch z −0.80…−0.60 (open, no front posts in front of the bed) |
| `bed` | (0.40, −0.68), x 0.25…0.55, z −0.72…−0.64 (2026-12-02, was x 0.33…0.47: the elder is 0.291 long), mattress top y 0.05 | on the porch, head end −x |
| `olives` | (0.22, −0.92), (0.58, −0.84) | beside the villa, never in front of the porch |

(* = hidden at the start.) Faces / camera targets used by story.py: `ship`, `beach`, `fire`, `sticks`, `bed` (bare node
names); prop paths `malta/sail`, `malta/stern`, `malta/cargo`, `malta/planks`.

### 6.3 Marks (story.py constants; CLEARANCE must hold for every mark and straight path)

PARK (0.80, 0.30). Deck (y 0.10): P_DECK (−0.18, −0.48), P_BOW (−0.12, −0.50), P_MID (−0.26, −0.46), J_DECK (−0.39,
−0.48), J_EAT (−0.45, −0.50), S_HELM (−0.51, −0.54), S_CARGO (−0.30, −0.57), S_EAT (−0.34, −0.46), S_BOW (−0.11,
−0.51). Angel: ANGEL (−0.12, −0.30) at y 0.16. Shallows (y 0): W_P (−0.18, −0.30), W_J (−0.32, −0.29), W_S (−0.46,
−0.31) → beach SH_P (−0.12, −0.10), SH_J (−0.28, −0.11), SH_S (−0.44, −0.09). Fire: FIRE_P (0.06, −0.03), FIRE_J
(0.10, −0.20), FIRE_S (0.27, −0.19), FIRE_PB (0.31, −0.03), PB_IN (0.52, 0.04), STICKS_P (−0.04, 0.05). Porch:
ELDER_BED (0.40, −0.68) at y 0.05, PRAY_P (0.19, −0.63), PB_BED (0.50, −0.57), P_PORCH (0.22, −0.56). Finale: END_S
(−0.22, 0.06), END_J (−0.08, 0.04), END_P (0.06, 0.08), END_PB (0.20, 0.04), END_E (0.34, 0.07).

## 7. Audio ids

Voice lines `pl_01`…`pl_38` (zh, en; yue later); roles narrator, paul, julius, skipper, publius, gabriel (one line,
pl_14). Music cues (12): `to_rome brave_paul the_warning big_storm night_angel take_heart bread_at_dawn aground
all_safe snake_fire healing promise_finale`. SFX: `waves_loop` (loop), `gulls`, `belly_pat`, `thunder`, `rain_loop`
(loop), `wind_howl`, `cargo_splash`, `angel_shimmer`, `bread_break`, `crowd_cheer`, `wood_crunch`, `crash_wave`,
`splash_big`, `fire_crackle` (loop), `snake_hiss`, `fire_flare`, `sparkle_up`.

## 8. FX

Existing `FxLibrary` ids only, no aliases, no C#: `cloud_drift faith_glow calm_wave storm_rain tension_dim sea_wind
wave_splash night descend_light bless_glow feather_fall dawn_glow heart_glow dust_puff golden_rays beach_fire
steam_puff sunset_glow confetti`. (`sea_wind`, `wave_splash`, `dawn_glow`, `beach_fire` are registered by the
Exodus, Real Miracles, Daniel and Peter packs.) `at` = an actor, `stage`, or a set node (`ship`, `stern`, `sandbar`,
`fire`).

## 9. Manifest (Integration)

`library` (after `saul`, Paul's earlier story), `strings` `dg_paul_<who>` per speaking role, `fx` empty. The `registry`
entry (id `paul`, engine `story`, title 保罗与大风暴 / Paul and the Big Storm, sheets `paul-A4`, `paul-A4-demo`, cast
`paul julius skipper publius elder gabriel`, paint `{elder: extras_paint.png, gabriel: gabriel_paint.png}`, set
`malta`) is kept as `_registry_at_integration` until characters, set, animation and sheet exist: a merged registry
entry puts the story in the next APK.
