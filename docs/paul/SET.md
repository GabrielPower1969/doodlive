# Paul and the Big Storm — set `malta`

Script: `pipeline/pl_malta.py` (runs `pipeline/nt_stable.py` in its own namespace with asserted in-memory patches, so
the generic set machinery — MB, story_kit stage, fix_faces, clean_rects, write_set_id, the clearance rule,
region_cells, compose_sheets — is reused, not copied; nt_stable.py is not edited). Contract: CONTRACT.md §6.

```
nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
    --python pipeline/pl_malta.py -- all        # build + preview + verify (check = layout / clearance only)
```

Outputs: `assets/paul/model/malta.glb` (+ `malta.blend`), `model/set_id_2x.png/.json` (make_sheet input),
`design.json` key `set` (only that key; read-modify-write), `assets/paul/set/malta_drawings_{lineart,demo}.png`
(the set's drawings on the page, half size; red boxes = the ground swatch rectangles), `malta_preview_phone.png`
(stand-ins on the deck), `malta_preview_topdown.png`.

## Nodes (glTF, design units; all children of `malta`)

| Node | Where | Notes | Tris |
|---|---|---|---|
| `ground` | whole page x −0.62…0.62, z −1.51…+0.244 | zones sea / sand / grass (below) | 12,173 |
| `ship` | hull x −0.44…−0.06 (+ stern), z −0.60…−0.42; deck top 0.10, rail 0.125 (bow 0.154) | pivot (−0.31, 0.10, −0.51); action `shipRock` (6 s, 24 fps, ±2° roll about the long axis at deck height, ±0.4° pitch; seam error 0) | 1,600 |
| `mast` (child of ship) | (−0.30, −0.51), top 0.55, yard at 0.53 | flat: the hull's texel | 218 |
| `sail` (child of ship) | x −0.41…−0.19, h 0.272…0.52, behind the mast, braced 5° | two-sided; red stripe h 0.374…0.426; origin at the yard (grows down) | 560 |
| `stern` (child of ship) | hull x −0.56…−0.44, swan-neck post to 0.322, two steering oars (tillers at (−0.535, 0.205, z ±0.064)) | origin at the break x −0.44; the main hull is closed there | 850 |
| `cargo` (child of ship) | 3 sacks + 2 jars at x −0.27…−0.17, z −0.59…−0.53, top 0.148 | right of S_CARGO | 948 |
| `sandbar` | (−0.01, −0.50), 0.14 × 0.11, top 0.0024 | flat: the sand texel | 52 |
| `planks` | five boards x −0.52…−0.03, z −0.38…−0.24, top ≤ 0.0072 | **hidden at start**; flat: the deck texel | 50 |
| `crete` | x −0.62…−0.12, z −1.49…−1.30: four low domes ≤ 0.10, lighthouse (−0.14, −1.33) top 0.10 | flat: the crete drawing's hills / tower / light texels | 1,208 |
| `beach` | empty at (−0.05, 0, −0.05) | camera target | — |
| `rocks` | (−0.56, −0.18), (0.10, −0.34), (0.13, −0.72); ≤ 0.038 high | all wear the one rock of the fire drawing | 432 |
| `fire` | (0.18, −0.08): 10 stones on r 0.046 (outer 0.058), 3 logs; top 0.030 | flames are FX (`beach_fire`); logs = the sticks' texel | 724 |
| `sticks` | (−0.03, 0.13), radius 0.035, ≤ 0.03 | drawn 2× beside the fire | 144 |
| `villa` | house x 0.26…0.56, z −0.98…−0.80, walls 0.20, hip roof ridge 0.30; porch pavers x 0.16…0.60, z −0.80…−0.58 at h 0.003; awning x 0.27…0.55, z −0.80…−0.735, h 0.205→0.188, no posts | sky-blue door + two shuttered windows | 657 |
| `bed` | x 0.25…0.55, z −0.72…−0.64, mattress top **0.05**, headboard (−x) 0.11, footboard 0.068 | pillow at the head end; blanket hangs over the front edge only (nothing on top where the elder lies) | 172 |
| `olives` | (0.22, −0.92), (0.58, −0.84), 0.14 tall | not drawn: crown = the lawn texel, trunk = the bed frame texel | 884 |

Total 20,672 triangles (budget 60,000). Verify (re-imported GLB): every node present and under `malta`; `mast`,
`sail`, `stern`, `cargo` ride the ship; one animation `shipRock` targets only `ship`; UVs in 0…1.

## Ground: the whole page

One mesh, no holes. Zone edges: the waterline (−0.60, −0.20) → (−0.35, −0.205) → (−0.10, −0.22) → (0.06, −0.30) →
(0.12, −0.50) → (0.155, −0.95) → (0.20, −1.49) (sea behind it, left); the lawn edge (0.62, −0.48) → (0.27, −0.53) →
(0.205, −0.62) → (0.185, −0.80) → (0.21, −1.05) → (0.28, −1.51) (grass right of it); sand everywhere else (front beach,
the strip between sea and lawn). Heights 0.0004 / 0.0008 / 0.0010 + relief (sea ripples ≤ 0.0025, dunes ≤ 0.005, the
hill ≤ 0.010 rising to the back right), faded to flat within 0.06…0.16 of every mark, walk and footprint.

Each zone maps its page box affinely into ONE clean rectangle (≥ 7 px from any printed line) of its swatch:

| Zone | Swatch | Rect (page px @150 dpi) |
|---|---|---|
| sea | `ship.sea` — the water band under the ship drawing | (358, 755)–(453, 786) |
| sand | `fire.sand` — the dune behind the fire drawing | (194, 1021)–(319, 1062) |
| grass | `villa.grass` — the lawn in front of the villa drawing | (859, 656)–(1011, 706) |

Unpainted paper shows as `setUnpainted` **#D6C39A** (pale dry sand).

## Drawings on the sheet (bboxSheet, art units)

| Drawing | View | bbox x0 y0 x1 y1 | Regions (demo colour) |
|---|---|---|---|
| `ship` | oblique k 0.45, scale 1.25 | −0.445 0.676 0.045 1.208 | hull #9A5A2C, deck #C98B4E, sail #FFC93C, stripe #E8553D, sack #D8B27A, jar #C8663C, sea #3E9AD8 |
| `villa` | oblique k 0.30, scale 1.27 | 0.136 0.795 0.482 1.174 | wall #E6CC98, roof #D9623B, door #4BA3E3, porch #C9A27A, grass #5DB36A |
| `fire` | oblique k 0.50, scale 1.20 | −0.481 0.378 −0.119 0.518 | sand #E3C38A, rock #8F8A84, sticks #A8743F |
| `bed` | oblique k 0.80, scale 1.30 | −0.103 0.378 0.127 0.514 | frame #8E5F3A, mattress #EBD28F, blanket #C99AA8 |
| `crete` | front, scale 1.50 (template only) | −0.298 0.531 −0.032 0.662 | hills #8E82A6, tower #DDBE8E, light #F59A2F |

Cast boxes kept free: julius x −0.485…−0.17, paul −0.17…0.17, skipper 0.17…0.485 (y 0…0.35), Publius x 0.15…0.41,
y 0.38…0.75; check_layout OK (every drawing ≥ 0.02 from them, ≥ 0.012 apart). Drawn helpers (not exported): the sea
band, the mast + yard (hull region), the dune, the lawn, the far coast. Remapped into their drawing: the cargo (1.9×,
right of the sail), the sticks (2×, right of the fire), every rock (one rock, left of the fire).

Region cells (largest clean disc, mm): bed frame 2.6, jar 3.3, crete tower / light 4.0, mattress 4.3, blanket 4.7,
sticks 5.0, deck 5.3, sack 5.3, rock 5.7, stripe 6.3, hills 6.3, door 6.7, porch 8.4, wall 9.4, grass 10.8, hull 12.4,
sail 12.4, sand 12.8, sea 13.8, roof 19.9 (The First Christmas: 4.0 … 14.8).

Named texels (flat colour): mast + yard ← ship.hull; planks ← ship.deck; sandbar ← fire.sand; fire logs ← fire.sticks;
olive crowns ← villa.grass; olive trunks ← bed.frame; crete ← crete.hills / tower / light (constUV in set_id_2x.json).

## Clearance (nt_stable's rule: nothing above floor + 0.012 within 0.05, overhead parts within 0.035, below the head)

Deck marks stand at floor y 0.10: the hull, deck and rail (`ship`) are their floor and are exempt; the mast, sail,
cargo and stern are checked. Other exemptions (contact): S_HELM – stern (holds the oar), S_CARGO – cargo, ELDER_BED –
bed, STICKS_P – sticks. **Result: CLEARANCE OK for every mark and straight walk of story.py** (2026-12-02, after three
marks moved; story.py, CONTRACT §6.3 and this script now agree):

| Mark | Was | Now | Why |
|---|---|---|---|
| PRAY_P | (0.25, −0.65) | (0.19, −0.63) | inside the headboard of the 0.30-long bed; Paul kneels at the head end facing +x |
| PB_BED | (0.55, −0.63) | (0.50, −0.57) | inside the footboard; Publius stands in front of the foot end |
| S_EAT | (−0.32, −0.44) | (−0.34, −0.46) | 0.014 from the front bulwark: the round skipper sitting there poked through the rail |

Tightest clear margins [low, overhead]: J_DECK [0.067, 0.036] (sail), S_CARGO [0.051, 0.041], walk S_HELM → S_CARGO
[0.050, 0.037], J_EAT [0.062, 0.043], P_DECK / P_MID / S_EAT 0.055.

Deck margin (plan distance from a deck mark to the inside of the bulwark): P_DECK 0.042, P_BOW 0.047, P_MID 0.032,
J_DECK 0.051, J_EAT 0.063, S_HELM 0.029, S_CARGO 0.024, S_EAT 0.034, S_BOW 0.053. S_CARGO is close to the back rail on
purpose (he heaves a sack overboard).

## Deviations from CONTRACT §6

1. `bed` 0.30 long, x 0.25…0.55 (contract 0.33…0.47 = 0.14): the elder is 0.291 tall. This moved PRAY_P / PB_BED
   (table above); ELDER_BED (0.40, −0.68) stays the bed's centre and the lying clips centre the body on it.
2. `sticks` at (−0.03, 0.13) (contract (−0.10, 0.08)): END_J (−0.08, 0.04) stood 0.045 from the pile centre. STICKS_P
   (−0.04, 0.05) is 0.08 behind the pile: Paul bends forward to it (S10 `gather`).
3. The third rock at (0.13, −0.72) (contract "e.g." (0.16, −0.62)): clear of the new PRAY_P.
4. `cargo` right of S_CARGO (x −0.27…−0.17) instead of "around (−0.30, −0.57)": the skipper's S04 walk
   S_HELM → S_CARGO crosses x −0.51…−0.30 at z −0.54…−0.57, so nothing stands there.
5. `sail` h 0.272…0.52 (contract 0.22…0.52) and braced 5° about the mast: its bottom is overhead (deck + 0.172) so
   J_DECK, S_CARGO and the S04 walk keep ≥ 0.035 under it.
6. No foresail and no stays (they would cross the bow marks overhead); the mast and yard are flat wood.
7. `crete` and `olives` are not drawn as themselves: crete is a front-view template on the sheet (flat texels in 3D),
   the olive crowns take the lawn's colour.

## Not done / weak

- The sail is two-sided with the front drawing on both faces (seen from behind in the orbit shots it shows the same
  colouring, mirrored).
- Small set regions (< 5 mm): bed frame, jars, the lighthouse; children may leave them blank (then `setUnpainted`).
- Swatch rectangles are 95–152 px wide: the child's crayon texture is magnified ~10× over the sea and sand.
- Actors on the deck do not ride `shipRock` (the deck moves ±0.003 at the rail, ±0.001 at the marks).
- `malta_preview_*` use stand-ins; the real cast on the set with the demo colouring: `docs/paul/design/textured_phone.jpg`,
  `textured_fire.jpg` (`tools/story/sheet_paul.py -- render`, written to a scratch root).
