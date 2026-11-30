# Elijah — set and sheet (Set + sheet role)

Built by `pipeline/el_carmel.py -- all` (build, preview, verify) and `tools/story/sheet_elijah.py`, 2026-11-30 afternoon.
The drawing / UV / clearance / sheet machinery is copied from `pipeline/zc_jericho.py` (from `bb_shinar.py`); pieces,
layout, marks, drawings and preview shots are new.

## Measured

- Nodes (CONTRACT §6): root `carmel`; `ground path sea ridge baalAltar baalWood baalGift lordAltar oldStones lordStones
  trench trenchWater lordWood lordGift jars seatRock olive1 olive2 rocks cloud`, children of `carmel`.
  VERIFY PASS: 0 missing, 17,194 triangles (budget 60k), 0 UVs outside 0-1.
- Pivots where the effects and the camera aim: `lordAltar` at the top of the twelve stones (0.22, 0.092, -0.30),
  `baalAltar` at its table top (-0.27, 0.082, -0.30), `trench` / `trenchWater` at the ring centre, `cloud` at its centre,
  `sea` at (0.45, 0.003, -0.53).
- Hidden at the start: `lordStones trench trenchWater lordWood lordGift cloud`. `oldStones` (the broken altar) is hidden
  by story.py when the twelve stones grow in S07.
- CLEARANCE OK for every ground mark and straight walk of story.py (MARKS / PATHS in the script). Contact mark exempt:
  E_SEAT (Elijah sits on `seatRock`, top ~0.04 = the bench seat height of the animation kit).
- Sheet (`assets/elijah/sheet/checks.json`): SHEET PASS, anchors 36 / 36, no region without a colourable cell. Title
  band 火从天降 box 78 gap 44 cy 106: SIGNATURE DISTINCT (closest joseph-A4, NCC 0.469; the first try, box 92 gap 20,
  was 0.723 against zacchaeus-A4). Set regions' best cell (mm): lstone 4.3, trench 4.7, olive trunk 4.7, path 5.3,
  earth / jar / baal stone 5.7, rock 6.0, wood 6.3-7.0, cloth 7.4, sea 7.4, gift 7.7, leaf 14.5, ground 19.6.
- Named texels instead of printed regions: `oldStones` (the twelve stones' grey), `trenchWater` (the sea's blue: colour
  the sea and the trench fills with the same water), `olive2` (olive1), `cloud` (the gift's cream), the gift ropes (the
  wood), the jar handles. The farmer's jug prop anchors to the jars (`propAnchors farmer/jug`).
- `print/elijah-A4.pdf`, `print/elijah-A4-colored.pdf`: 210 x 297 mm, markers 0 px from the blank; copied to
  `unity/Assets/StreamingAssets/sheets/`.

## Staging changes made with the set (story.py)

- Elijah's seat rock is at the front right (0.46, 0.15): anywhere between the altars it sat on someone's walk.
  S06 `cup_ear` snaps him to (0.24, -0.04) on the cut.
- S08: the farmer carries from (0.40, -0.04) and pours from the altar's right side (0.35, -0.22), so the camera
  (yaw 15) keeps the altar clear; Elijah's S12 kneel moved to (0.32, -0.17).
- S05: the prophets dance two laps of a small triangle in front of their altar, then `puff`.

## Sheet layout (art units)

Bottom row: Ahab (left), Elijah (centre), the farmer (right). Above: Baal's altar (left), the Lord's altar with the
trench and the four jars (right), the olive tree (top left), the floor plan with the ridge, the sea and the path
(top right).

## Looked at

`assets/elijah/set/carmel_preview_phone.png` (stand-ins at S03), `carmel_preview_phone_set.png`,
`carmel_preview_altar.png`, `pv_s03_choose.png`, `pv_s05_baal.png`, `pv_s08_water.png`, `pv_s12_rain.png`,
`carmel_preview_front.png`, `carmel_preview_topdown.png`; `assets/elijah/sheet/demo-sheet.png`.

## Polish 2026-11-30 15:00 (sheet sizes, crown, seat rock)

- Sheet re-laid out so children can colour the small parts: the Lord's altar drawing scale 0.90 -> 0.555 (bigger),
  the four jars moved to their own `jars` drawing (front view, a 2 x 2 still life with gaps; `JAR_GRID`), Baal's altar
  cx -0.29 -> -0.33, the olive scale 0.92 -> 0.74 with a thicker trunk (radii x1.3, the 3D trees too), the floor plan
  up (y0 0.868, scale 2.35). Best cell (mm) before -> after: lstone 4.3 -> 8.0, trench 4.7 -> 8.0, olive trunk
  4.7 -> 7.7, jar 5.7 -> 7.7. Still under 7 mm: path 5.3, baal stone 5.7, rock 5.7, baal wood 6.3. SHEET PASS, anchors
  36/36, signature closest joseph-A4 NCC 0.469.
- `seatRock` moved (-0.007, -0.009) toward Elijah's front and made a little smaller (r 0.036 -> 0.032, top kept ~0.036):
  EL_SET elijah_sit_watch inside 62 -> 0 (the hair cloak no longer passes through the rock).
- Ahab's crown points (pipeline/el_costumes.py `_crown_points`) are sharp six-sided spikes seated in the band
  (radius 0.0228 S) instead of rounded blobs; sheet crown region 10.2 -> 12.0 px-cell.

## Polish 2026-11-30 16:04 (remaining small sheet areas)

- Baal's drawing scale 0.85 -> 0.665 (bigger), cx -0.330 -> -0.3425; jars cx -0.104 -> -0.097 to make room. The path
  strip is wider (0.10/0.07 -> 0.135/0.095). Best cell (mm): baal stone 5.7 -> 7.4, baal wood 6.3 -> 8.4, path 5.3 -> 7.4.
  Layout, clearance, verify, SHEET PASS (36/36), signature joseph-A4 NCC 0.469.
- Rocks stay at 5.7: radii up to 0.05 did not change the region's best cell (the limiting cell is likely the ridge band
  or the plan's edge cutting the rocks), and r 0.05 hit mark B2_HOP. Reverted. `region_cells` now keeps the best cell
  when several objects share a region.
