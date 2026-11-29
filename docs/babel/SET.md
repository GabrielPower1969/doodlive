# The Tower of Babel — set and sheet (Set + sheet role)

Built by `pipeline/bb_shinar.py -- all` (build, preview, verify) and `tools/story/sheet_babel.py`, 2026-11-30.

## Measured

- Nodes (CONTRACT §6): `shinar` root; `ground road brickYard towerBase tower2 tower3 tower4 scaffold kiln bricks bricks2
  platform tarPit tents palm hills`, all children of `shinar`. VERIFY PASS: 0 missing, 7,072 triangles (budget 60k),
  0 UVs outside 0-1.
- CLEARANCE OK for every mark and straight walk of `story.py` (marks copied into the script's MARKS / PATHS). Tightest:
  TOWER_FOOT 0.067 (the stair), KILN_FRONT 0.070, S09 Lanky 0.076, S04 walk ends 0.078 (rule: ≥ 0.05 low, ≥ 0.035 overhead).
- Moves this role asked the lead for (applied in story.py): the platform shrank to x −0.40…−0.27, z −0.26…−0.17 and rose to
  0.055 (the front face was under 6 mm on the print); PLAT (−0.335, −0.215); KILN_FRONT (−0.47, −0.23); Lanky's S04 / S06
  walks start at z −0.08 (they crossed the platform).
- Sheet (`checks.json`): SHEET PASS, anchors 34 / 34, no slivers; title band most similar to miracles-A4, NCC 0.434 (< 0.6).
  Set regions under 6 mm (best cell, 2× px; 35.4 = 6 mm): palm wood 24, palm leaf 25.6, camp jar 31.6, tent stripe 34.0.
  Made named texels instead of printed regions: the tower stair (tier1), the scaffold poles (works platform colour), the
  tent doors (tower doorway), the tar-pit rim (kiln), the road (ground).
- `print/babel-A4.pdf` and `print/babel-A4-colored.pdf`: 210 × 297 mm, markers 0 px from the blank.

## Sheet layout (art units)

Tower drawing centre (front oblique, k 0.35, scale 1.0) y 0.465-1.107; works (kiln, drying bricks, stack, platform) left
y 0.47-0.72; camp (tar pit, tents, stack) right y 0.47-0.70; palm right middle; floor plan top left; hills top right;
the three printed builders along the bottom.

## Looked at

`shinar_preview_phone_set.png`, `shinar_preview_phone.png` (S03 stand-ins), `shinar_preview_front.png`,
`shinar_preview_tower.png`, `shinar_preview_topdown.png`; per-shot phone views in `$BB_WORK/set/pv_s*.png` (not kept);
`print/babel-A4.png`; `assets/babel/sheet/textured_*.png`. Weak: the palm is small and spiky on the sheet; the drying
bricks print as one dotted strip; the hills drawing is thin.
