# The Tower of Babel — rigs (Characters role)

Built by `pipeline/bb_characters.py` (`faces`, `-- build`, `proof`, `-- preview / uvcheck / posetest / verify`,
`compose`), 2026-11-30. Every man is the Real Miracles friend body via the Saul pack's costume builders (CONTRACT §2).

## Measured (`verify`, re-imported GLBs)

| Actor | Height (target) | Triangles (budget) | Bones match | Max influences | Actions in model GLB |
|---|---|---|---|---|---|
| brick | 0.3305 (0.33, +0.15 %) | 18,656 (25k) | yes | 4 | 0 |
| boss | 0.3709 (0.37, +0.24 %) | 18,732 (25k) | yes | 4 | 0 |
| strong | 0.3900 (0.39, 0 %) | 18,268 (25k) | yes | 4 | 0 |
| mixer | 0.3507 (0.35, +0.2 %) | 17,764 (18k) | yes | 4 | 0 |
| lanky | 0.4139 (0.41, +0.95 %) | 17,740 (18k) | yes | 4 | 0 |
| stocky | 0.2989 (0.30, −0.37 %) | 17,574 (18k) | yes | 4 | 0 |

Feet at y 0.0002. Parents OK; UV order OK.

## Bones, props

Contract bones + `boss.cloak1` (chest), `strong.mantle1` (chest); props `boss/plan` (rolled plan, handR),
`brick/mudbrick` and `mixer/mudbrick` (a baked brick 0.050 × 0.024 × 0.030 on the right palm). Props hidden by default;
colour from the set's printed regions (plan = camp tent cream, brick = works brick).

## Faces

Decals in `docs/babel/design/faces/` (`overview.png`): boss 12, brick 8, strong 4, mixer 4, lanky 8, stocky 8. Eyes
close (eyelids bone, closed scale 12.78) and the jaw opens (pose test `preview_pose.png`). Per-clip faces:
`assets/babel/faces.json`.

## Sheet

Printed: brick (−0.32), boss (0), strong (+0.32), sheetY 0.015; regions: tunic, shawl / cloak / mantle, belt, cap, hair,
skin, sandals (detail lines). Hair, beards and faces are under 6 mm on the print, as on every sheet (C3).
Fixed paint: `model/extras_paint.png` for mixer, lanky, stocky.

## Looked at

`preview_all.png` (front, phone-like high angle), `preview_boss/brick/strong.png` (front, 3/4, side, back),
`preview_extras.png`, `preview_uvcheck.png`, `preview_pose.png`, `preview_fit.png` (props in hand). Weak: the brick
prop is a plain box; Brick's shawl reads as a waistcoat from the front.
