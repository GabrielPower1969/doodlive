# In the Beginning — set `eden` (Set role)

Built by `pipeline/cr_eden.py -- all` (build + verify; Blender 5.2.3, about 1 min), 2026-12-02. It is a copy of
`pipeline/jb_uz.py` (Job's set: whole-page ground with zones, drawings → UVs, `fix_faces`, `set_id_2x`, clearance
check, `write_design`, verify, the animal builders) with nt_stable.py's meadow detail pass (grass tufts, stones,
little flowers) added. jb_uz.py and nt_stable.py are not edited. Sheet: `tools/story/sheet_creation.py` (a
make_sheet.py wrapper copied from sheet_job.py).

## Nodes (root `eden`)

| Node | What | At start |
|---|---|---|
| `ground` | the whole page x −0.62…0.62, z −1.51…+0.244; zones `pasture` (meadow, default; sheep drawing's pasture swatch) and `sea` (z < −1.32 + wobble; sea swatch); relief ≤ 0.006, flat near marks | shown |
| `meadow` | 1,748 grass tufts, 30 stones, 113 little flowers (no raster: pasture / golden field / sand / rug / wool texels) | shown |
| `deep` | dark water over the whole page at h 0.04 (ripples ±0.002), zone-mapped to the sea swatch; origin (0, 0.04, −1.40): hiding it with grow draws it back into the sea (day 3) | **shown** |
| `sea`, `pond` | far waves; the pond (−0.14, −1.18) with stones and reeds (the hippo's place) | shown |
| `field`, `sky` | empties at (0, 0, −0.40) and (0, 0.40, −1.00): camera / FX targets | — |
| `clouds` | three puffy clouds h 0.46–0.58 at the back (wool texel) | hidden |
| `sun` | disc + 12 rays at (0.34, 0.62, −1.28) (golden field texel) | hidden |
| `moon` | crescent at (−0.36, 0.56, −1.22) (wool texel) | hidden |
| `stars` | 10 five-point stars h 0.48–0.82 over the back (golden field texel) | hidden |
| `trees` | the tree drawing's oak four times: two at the front sides (±0.56, ~0.03) and two big garden trees (×1.3) at (−0.34, −1.06) and (0.08, −1.02), each with 9 round fruits (rug texel) | hidden |
| `flowers` | seven clumps of four tall flowers (stems, pink / cream petals, gold centres) | hidden |
| `fish` | armature (bones fish1..4) + `fishMesh`: three fish in the sea, one in the pond; clip `fishLeap` (4 s) | hidden |
| `birds` | armature (bones bird1..3) + `birdsMesh`: three white doves gliding in circles h 0.42–0.50; clip `birdsCircle` (8 s) | hidden |
| `eagle` | Job's eagle on its rock at (−0.50, −0.90) | hidden |
| `lions` | a lioness and two cubs, front left (−0.42, −0.30) | hidden |
| `horse` | Job's rearing horse, front right (0.40, −0.28) | hidden |
| `oxen`, `sheep`, `camels` | herds (armatures, one root bone per animal, `<herd>_idle` 6 s): oxen middle left, sheep middle right, camels back right | hidden |
| `hippo` | in the pond | hidden |

## Measured (2026-12-02)

- VERIFY PASS: 0 missing nodes, 0 UVs outside 0..1, all under `eden`, every hidden node's renderers under it, 5 looping
  clips with seam error ≤ 1e-6. **60.5k triangles** (budget 75k): meadow 14.2k, flowers 7.9k, ground 7.8k, deep 5.6k.
- CLEARANCE OK for every mark of story.py (no walks: every move is a snap). Nearest [low, overhead]: EVE_AT 0.25 / 0.24,
  ADAM_END 0.22, ADAM_SLEEP 0.25.
- Sheet: `SHEET PASS`, anchors 65/65; title band box 78, gap 56, cy 110 (`sheet_creation.py title-search`):
  worst NCC 0.474 (risen-A4), `SIGNATURE DISTINCT`.

## Deviations

1. No golden fields and no path zone (nobody walks across the page): the ground is meadow + sea.
2. The unprinted pieces take texels of the five printed set drawings (sea, camel, tree, sheep, ox): clouds, moon, doves
   = wool; sun, stars, fish fins = golden field; fruit, fish, petals = the camel's rug; rocks and stones = the camel's
   sand; the hippo takes the ox's muzzle (light tan); the eagle's rock the camel's sand.
3. Hippo, eagle, lions and horse are Job's builders unchanged (cute and round). No donkeys or ostrich.
4. `deep` is above every meadow tuft and flower (h 0.04), so the page reads as water until day 3. It covers the
   ground only while it is shown; the story hides it with grow in S04.
5. Doves glide (no wing flap); fish leap in an arc and shrink under the water between leaps.
6. No preview renders of the set (jb's preview mode is Job-specific); `sheet_creation.py -- render` writes the
   textured renders (`assets/creation/sheet/textured_*.png`); they show the start state, i.e. `deep` covering the page.
   A cover of the garden must hide `deep` and show the hidden pieces it wants.
7. The sea drawing is printed larger than Job's (scale 0.95 at (-0.30, 0.50), left of the sheep): the deep water, the
   sea and the pond all sample it, so the child gets a big swatch to colour.
