# The First Christmas — set `stable` (Set role)

Built by `pipeline/nt_stable.py -- all` (build, preview, verify; Blender 5.2.3, ~1 min), 2026-12-02. story_kit
`stage` is included; the mesh builder, drawing / clearance / preview code follow `pipeline/zc_jericho.py`; the
pieces, ground, zone mapping, occlusion fix, armatures and clips are new. Contract: `CONTRACT.md` §6.

## Measured

- **Nodes** (root `stable`, every piece under it): `ground hills shed manger donkey house bench inn fire rock flock
  sheep1..sheep4 star olives`. `donkey`, `fire`, `flock`, `star` are armatures; their meshes `donkeyBody`,
  `fireFlame` (skinned) + `fireRing` (static), `flockMesh`, `starMesh` are children. `sheep1..4` are the flock's
  root bones (glTF nodes, one per sheep, at each sheep's feet). VERIFY PASS: 0 missing, 28,923 triangles on the
  re-imported GLB (budget 60k), 0 UVs outside 0..1, every node under `stable`.
- **`meadow`** (2026-12-02 detail pass, owner: 「草地是一块平涂的亮绿，像塑料」): ~1,400 tufts of double-sided
  grass blades over the grass zone, thicker in patches, a row of taller tufts along every road and stable-floor edge
  (half on the earth) so grass and earth meet softly, ~65 stones on the road edges and in the grass, ~55 flowers.
  No raster: blades take the meadow's texel (the child's grass colour), 7 % dry blades the hay's (18 % on the
  edges), stones the rock's, flowers the star's and the wool's. Clear of every mark and walk by 0.03, of footprints by
  0.012, and of the hills. Set total 40,709 triangles (budget raised to 75k).
- **Clips** (StoryDirector loops every set clip): `donkey_idle` 6 s (head nod, ear twitches, tail swish),
  `fire_flicker` 2 s (three flame tongues stretch and sway), `sheep_idle` 4 s (head bob, breathing),
  `star_twinkle` 8 s (±22° swing about its centre + 7 % pulse). Each clip only targets its own armature's joints;
  seam error 0 (frame 1 == last frame). The `star` node itself is never keyed (its bone is), so the timeline's
  grow / hide on `stable/star` composes with the clip; `starMesh` is under `star`, so hiding `star` hides it.
- **Hidden at start:** `star` (shown at S06). `giftBox` was dropped (lead, 2026-12-02).
- **CLEARANCE** (every mark and straight path of story.py, rule 0.05 low / 0.035 overhead): all OK except
  **S04 Joseph (0.57, 0.12) → (0.31, −0.06): 0.023 from the bench's front-left corner.** Proposal (checked, OK):
  Joseph's offsets beside Mary (+0.07, +0.01) at ROAD_0 and (+0.07, +0.02) at ROAD_1, i.e. (0.57, 0.16) →
  (0.31, −0.02). Tightest passing: MAGI_0→MAGI_1 overhead 0.050, STABLE_J 0.060, MAGI_1 0.063, FIRE_S 0.068,
  shepherd run 0.068. Contact marks exempt: BENCH_J (bench), STABLE_M (manger), FIRE_S (rock). All numbers in
  `design.json` `set.clearance`.

## Ground: the whole page (the David way)

`ground` is one mesh over the full page rectangle x −0.62…0.62, z −1.51…+0.244 (title band and the four corner
markers included), no holes, y 0.0005 (road 0.0009, floor 0.0007), relief ≤ 0.006 on the grass only, flat within
0.06 of every mark, path, road, floor edge and footprint. Zones: `grass`; `road` (Nazareth door → front right →
ROAD_0 → ROAD_1 → ROAD_2 → stable floor, plus the magi's branch MAGI_K → MAGI_1 → MAGI_0 → off the back right,
0.075–0.08 wide); `floor` (x −0.24…0.28, z −0.62…−0.30, rounded front corners).

**Colours:** each zone maps the page affinely into ONE CLEAN RECTANGLE (≥ 7 px from any printed line) inside its
printed swatch region, so the child's colouring of that swatch, magnified, fills the zone (crayon texture kept;
nothing samples a figure or a line):

| Zone | Swatch on the sheet | Rect (page px, 1x) |
|---|---|---|
| grass (+ the `hills`) | the meadow behind the sheep (`field` drawing) | 473,1030 – 587,1101 (114 × 71) |
| road | the path from Mary's door (`house` drawing) | 172,918 – 255,948 (83 × 30) |
| floor | the big hay pile (`stable` drawing) | 438,589 – 500,619 (62 × 30) |

Corners + centre of each rect are in `set_id_2x.json` `constUV`, so make_sheet's anchor check covers them.
`unpaintedHex` **#C4B98C** (soft dry-grass earth): uncoloured paper and near-white paint read as ground, not paper.

## Sheet layout (art units, x −0.5…0.5, y up from the art bottom)

Cast area kept free (lead's boxes): bottom row y 0…0.35, magus x 0.16…0.42 y 0.38…0.73, baby x −0.40…−0.18
y 0.40…0.50. No set pixel over the cast ID render; nearest gap 47 px.

| Drawing | View, scale | Box [x0, y0, x1, y1] | Regions |
|---|---|---|---|
| stable | oblique k 0.30, 1.30 | −0.485, 0.880, −0.051, 1.197 | stone, thatch, hay |
| inn | oblique k 0.25, 1.75 | −0.027, 0.962, 0.207, 1.197 | innWall, innDoor, townWall |
| star | front, 0.45 | 0.226, 0.952, 0.484, 1.210 | star (heart drawn as a circle) |
| manger | oblique k 0.45, 0.76 | −0.024, 0.780, 0.200, 0.896 | wood, hay |
| fire | oblique k 0.25, 0.70 | 0.216, 0.772, 0.484, 0.909 | flame, rock (+ the ring stones) |
| house | oblique k 0.35, 1.45 | −0.483, 0.553, −0.237, 0.857 | wall, door, window, bench, road |
| donkey | side (front proj.), 1.00 | −0.224, 0.527, 0.024, 0.759 | donkey, muzzle, blanket |
| field | side (front proj.), 0.90 | −0.155, 0.374, 0.135, 0.504 | field (meadow), wool, sheepFace |

Best printable cell per region (make_sheet-like measure: 4.5 / 3 px lines, decor dilated): all ≥ 6 mm —
sheepFace 6.1, muzzle 6.2, manger wood 6.3, donkey 6.4, bench 6.6, innWall 6.6, doors 6.8, blanket 6.9, window 7.1,
stone 8.1 … field 17.3. make_sheet's `checks.json` is the real measure (not run here: the lead runs it).

**Named texels** (too small to print, or hidden): posts / beam / lantern frame / roof beams / logs / olive trunks →
`manger.wood`; lantern glass, inn and town windows → `star.star` (warm gold light); town doors → `inn.innDoor`;
ember bed → `fire.flame`; olive crowns → `field.field`. Faces edge-on to their drawing (|n·D| < 0.22) or whose
centre lands on another region of their own drawing (hidden there: no "printed through", L51) take a clean texel of
their own region. Remapped into their drawing: the bench (beside the house), the two town houses (beside the inn),
the rock (beside the flame), every sheep (= the one sheep of the field drawing; far sides mirror, C5).

## Deviations from CONTRACT §6 (all inside the given footprints unless noted)

- **fire** at (−0.31, 0.10), not (−0.33, 0.02): the straight run FIRE_S → SHEP_K passes 0.035 from (−0.33, 0.02)
  (not ~0.06), so the stones would be crossed. At (−0.31, 0.10) the run clears it by 0.068 and the shepherd, facing
  the fire, turns 41° from the S07 camera (face visible) instead of ~95°. Smaller fire (stone ring r 0.028). The
  story.py comment "(fire at (-0.33, 0.02))" is stale.
- **sheep2** (−0.23, 0.20) and **sheep4** (−0.39, −0.24) moved from "around" (−0.26, 0.14) / (−0.30, −0.18): clear of
  the moved fire and of the S10 shepherd mark (−0.27, −0.21).
- **house** x 0.38…0.58, z −0.28…−0.10 (contract x 0.36…, z −0.30…): MAGI_1 (0.32, −0.30) and the magus walk need
  0.05 from its back-left corner.
- **inn** block x 0.32…0.47, z −0.78…−0.64, the two houses behind at z −0.86…−0.79 (inside the contract box x
  0.30…0.56, z −0.86…−0.62): MAGI_0 (0.58, −0.70) and its walk need the front-right corner cut back.
- **manger** 0.17 × 0.07 (x −0.065…0.105, z −0.436…−0.365; lead, 2026-12-02, for the 0.148 baby), top 0.0553; hay
  0.0501…0.0518 under the baby (measured on the GLB). Marks beside it: STABLE_M (−0.125, −0.38), STABLE_J (0.165, −0.43).

## For the lead

1. Joseph's S04 offsets (bench clearance), see above.
2. `face="stable"` resolves to the set's root transform (StoryDirector `Node("stable")` finds the instantiated GLB
   root first, at the page origin (0, 0)), not the shed at (0.02, −0.57). S04 / S09 / S10 face lines pointing at
   "stable" turn toward the art-bottom centre; `face="manger"` (0.02, −0.40) is the reliable target.

## Looked at (`assets/nativity/set/`)

`stable_preview_phone_set.png` (start, no star), `stable_preview_phone.png` (S12 stand-ins + star),
`stable_preview_topdown.png` (whole page = ground), `stable_preview_front.png`, `stable_preview_star.png`,
`pv_s01_house`, `pv_s02_angel`, `pv_s03_bench`, `pv_s05_inn`, `pv_s06_manger`, `pv_s07_fire`, `pv_s08_field`,
`pv_s10_magus`, `pv_s12_finale` (phone camera per story.py shot), `stable_drawings_lineart.png` (swatch rects in red),
`stable_drawings_demo.png`.

## Not verified

- Daylight previews only; the night look comes from the app's `night` FX (not rendered here).
- The ground zone mapping magnifies the swatch ~11–25× (grass) and ~30× (floor): on a real crayon scan the streaks
  and white gaps (→ `unpaintedHex`) have not been seen on a phone.
- make_sheet / coloured PDF / Unity import not run (lead's step); the clip layering in StoryDirector (four clips at
  weight 1 on separate armatures) is as in other packs but not seen in Unity for this set.
