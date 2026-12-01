# Job and the Whirlwind — set `uz` (Set role)

Built by `pipeline/jb_uz.py -- all` (build, preview, verify; Blender 5.2.3, ~1 min), 2026-12-02. story_kit `stage`
is included; the mesh builder, drawings / UV mapping, ground zone mapping, `fix_faces`, `set_id_2x` writer, clearance
check, `write_design`, previews and verify follow `pipeline/nt_stable.py`; the layout, the pieces, the herds and the
whirlwind are new. Contract: `CONTRACT.md` §6.

## Measured

- **Nodes** (root `uz`, every piece under it): `ground field house ruin ash sheep oxen camels donkeys moreSheep
  moreOxen moreCamels moreDonkeys lions horse eagle ostrich hippo pond sea whirl trees`. `field` is an empty at
  (0.0, −0.40). The eight herds are armatures at the herd's centre, each with its skinned `<herd>Mesh` child and one
  root bone per animal (`sheep1..5`, `oxen1..4`, `camels1..3`, `donkeys1..2`, the same for `more*`) with `Body` /
  `Head` children. `whirl` is an armature (bones `whirlRoot`, `whirlTop`) with `whirlMesh`. The others are meshes.
- **Hidden at start** (`design.json` `set.hiddenAtStart`): `ruin moreSheep moreOxen moreCamels moreDonkeys lions
  horse eagle ostrich hippo whirl`. Every hidden node's renderers are under it (verify).
- **VERIFY PASS**: 0 missing, **47,402 triangles** on the re-imported GLB (46,696 at build; budget 60k), 0 UVs outside
  0..1, every node under `uz`. Largest: ground 8,671, whirl 5,068, each oxen herd 3,504, each sheep herd 3,200.
- **Clips** (9; StoryDirector loops every set clip, layered): `sheep_idle oxen_idle camels_idle donkeys_idle
  moreSheep_idle moreOxen_idle moreCamels_idle moreDonkeys_idle` (6 s: a grazing head dip per animal at its own
  phase, a little chewing for oxen / camels, breathing on the body) and `whirlSpin` (8 s: two full turns, the top bone
  leans 6° and the lean goes round once, a 3 % pulse). Each clip keys only its own armature's bones, never the node,
  so the timeline's grow / hide on `uz/<node>` composes with it. Seam error 0 on every clip.
- **Heights**: house 0.237 (≤ 0.24), ruin 0.070 (≤ 0.08), ash top 0.020 (pots to 0.029), whirl 0.795 (≤ 0.85; base
  radius 0.07), eagle 0.262 (rock top 0.165), trees 0.291, camels 0.233.
- **CLEARANCE OK** (every mark and straight walk of `story.py`, rule 0.05 low / 0.035 overhead; `ASH` exempt for the
  heap, Job sits on it). Tightest: JOB_IN 0.063 and the S01 walk 0.063 (the left pot), JOB_FARM 0.066 (a sheep),
  Zophar's walk ARR_Z→MID_Z 0.079 / 0.072 overhead (the right oak), ARR_Z 0.087. **No mark changes needed.**

## Ground: the whole page (the David way)

`ground` is one mesh over x −0.62…0.62, z −1.51…+0.244 (no holes) at y 0.0005 (field 0.0007, path 0.0009), relief
≤ 0.006 on the pasture only, flat within 0.06 of every mark, walk, path, field edge and footprint. Zones: `pasture`
(default); `field` (two rounded golden fields: x −0.62…−0.27, z −0.66…−0.29 under the oxen / lions, and x 0.25…0.62,
z −0.99…−0.62 under the donkeys / ostrich); `path` (0.06 wide: left edge → ash heap, ash heap → house gate, plus the
sandy courtyard of the house); `sea` (z < −1.32 with a gentle wave edge). The `sea` node (rolling waves just above the
sea zone) and the `pond` water are zone-mapped to the same sea swatch.

Each zone maps the page affinely into ONE CLEAN RECTANGLE (≥ 7 px from any printed line) inside its printed swatch:

| Zone | Swatch on the sheet | Rect (page px, 1x) |
|---|---|---|
| pasture | the meadow the sheep stands on (`sheep` drawing) | 549,1036 – 745,1101 (196 × 65) |
| field | the golden field the ox stands in (`ox` drawing) | 863,1041 – 1045,1101 (182 × 60) |
| path (+ yard) | the path from the gate (`house` drawing) | 288,564 – 342,661 (54 × 97) |
| sea, waves, pond | the sea band (`sea` drawing) | 251,711 – 388,756 (137 × 45) |

Corners + centre of each rect are in `set_id_2x.json` `constUV`. `unpaintedHex` **#C9C391** (soft dry pasture).

## Sheet layout (art units, x −0.5…0.5, y up from the art bottom)

Cast area kept free (CONTRACT §2 boxes): bottom row y 0…0.37 (Eliphaz's cap 0.385), Bildad x −0.42…−0.14,
y 0.38…0.72. Nearest set bbox to a cast box: 0.025 (sheep / Bildad, sea / Bildad), 0.03 above the bottom row. The cast
ID render did not exist at build time: re-run `-- build` once `id_characters_2x.png` exists, it prints `CAST_OVERLAP`
(overlap px + nearest gap).

| Drawing | View, scale | Box [x0, y0, x1, y1] | Regions (best cell, mm) |
|---|---|---|---|
| house | oblique k 0.35, 1.15 | −0.483, 0.840, −0.117, 1.198 | wall 11.4, door (+ shutters, roof door) 6.7, awning 8.4, path (+ yard) 12.1 |
| sea | front, 1.25 (template only) | −0.412, 0.745, −0.188, 0.820 | sea 9.7 |
| camel | side (front proj.), 0.646 | −0.104, 0.828, 0.192, 1.193 | camel 6.3, rug 6.7 |
| ash | oblique k 0.45, 0.62 | −0.109, 0.670, 0.189, 0.816 | ash 10.1, pot 6.0 |
| tree | front, 1.12 | 0.257, 0.945, 0.423, 1.212 | crown 13.1, trunk 7.0 |
| donkey | side (front proj.), 0.78 | 0.206, 0.672, 0.484, 0.925 | donkey 9.4, muzzle 6.7 |
| sheep | side (front proj.), 0.62 | −0.115, 0.400, 0.165, 0.634 | wool 11.1, sheepFace (+ legs) 6.7, pasture 15.2 |
| ox | side (front proj.), 0.745 | 0.190, 0.400, 0.480, 0.657 | ox 12.1, oxMuzzle (+ horns) 6.0, field 13.8 |

Best cell = nt's make_sheet-like measure (largest inscribed square, 4.5 px lines): every region ≥ 6.0 mm (tightest:
pot 6.0, oxMuzzle 6.0, camel 6.3). make_sheet's `checks.json` is the real measure (lead's step). Dark fills: only
`sheepFace` (#6B4A33, warm, max−min 56, a broad head + legs: L54). Every animal of a herd and its double is drawn as
the ONE animal of its kind (side view, far side mirrors); both oaks are the one tree. Faces edge-on to their drawing
(|n·D| < 0.22) or whose centre lands on another region of their own drawing take a clean texel of their own region
(no printed line on the back, L51).

## "Fixed paint": named texels (not printed)

The engine gives the whole set ONE material, the scanned page (`StorySetup.MakeSet`; the `paint` texture exists only
for cast members), so unprinted pieces take **named texels of printed regions** (CONSTS, as in every pack), chosen so
the demo colours match DESIGN.md §2. With a real scan they follow the child's colour of that region.

| Piece | Takes |
|---|---|
| lions (lioness + 2 cubs) | body → camel (tawny; the gold field swatch would hide them on the golden field), muzzle → wool, nose / eyes / tail tuft → sheepFace |
| horse | coat → ox (chestnut), mane / tail / hooves / eyes → sheepFace, blaze → wool |
| eagle (+ its rock) | wings / body → ox, head / tail → wool, beak / feet → field (gold), rock → ash |
| ostrich | plumes → sheepFace, wing / tail puffs → wool, neck / head / legs → camel rug (pink), beak → field |
| hippo | hide → donkey (grey), open mouth → camel rug (pink), eyes → sheepFace; no teeth |
| whirl | cloud puffs → sea (pale sky) and wool (cream), mixed per puff; the heart (3 spheres) → field (gold) |
| ruin | stones → house wall, two beams → house door (wood), torn awning → awning |
| small bits | animal eyes → sheepFace (sheep: wool), house poles / vigas → door, oak branches → trunk, pond stones → ash, reeds → crown |

## Deviations from CONTRACT §6.2 (inside the page, clear of every mark)

- **trees** at (−0.56, −0.24) and (0.56, −0.22), not (−0.56, −0.30) / (0.56, −0.20): room for the `moreOxen` column on
  the left, more room for Zophar's walk on the right.
- **oxen** centre (−0.335, −0.485), not "around (−0.42, −0.42)": two pairs in a column at x −0.34, so `moreOxen` stands
  beside them toward the left edge (x −0.52); the lions (−0.42, −0.46) lie between the two columns.
- **camels** centre (−0.34, −0.81), not "around (−0.42, −0.74)": clear of the oxen; `moreCamels` behind them toward
  the back-left corner (around (−0.48, −1.00)). `moreSheep` sits round the right / back of the sheep, `moreDonkeys` at
  (0.54, −0.67) and (0.53, −0.93).
- **house** adds a sandy courtyard (path zone) inside the low yard wall; the awning has no printed stripes (the stripe
  cells were 2.3 mm). **eagle**'s rock is part of `eagle` (pops in and out with it). **ash** heap is drawn with its
  three broken pots at the back / left (none in front: Job's knees, the S01 walk).

## Looked at (`assets/job/set/`)

`uz_preview_phone_set.png` (start), `uz_preview_topdown.png` (whole page = ground, no white paper),
`uz_preview_topdown_all.png` (every piece shown at once), `pv_s01_farm`, `pv_s06_ash`, `pv_s09_whirl`,
`pv_s10_creatures`, `pv_s12_finale` (phone camera per story.py shot, stand-in mannequins), `uz_drawings_lineart.png`
(swatch rects in red), `uz_drawings_demo.png`.

## Not verified / weak

- God's creatures and the whirlwind are only "fixed" with the demo sheet: on a real scan they wear the child's colours
  of the borrowed regions (a blue camel rug makes a blue-necked ostrich). A true fixed paint needs an engine feature.
- 9 set clips (nt has 4); each is small (18–45 channels), but the layered mixer cost is not measured on a phone.
- The zone mapping magnifies the swatches anisotropically (pasture ≈ 5.6× across, 24× deep); crayon streaks and white
  gaps (→ `unpaintedHex`) on a real scan are not seen on a phone. The sea rect is 137 × 45 px.
- Daylight previews with stand-ins only; make_sheet, the coloured PDF, Unity import and the phone are the lead's steps.
- Animals are cute round toys (head bob + breathing only, no walking); the whirlwind is a column of cloud puffs that
  turns, not a simulated vortex.
