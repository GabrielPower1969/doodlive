# Zacchaeus — set and sheet (Set + sheet role)

Built by `pipeline/zc_jericho.py -- all` (build, preview, verify) and `tools/story/sheet_zacchaeus.py`, 2026-11-30.
The drawing / UV / clearance / sheet machinery is copied from `pipeline/bb_shinar.py`; pieces, layout, marks,
drawings and preview shots are new.

## Measured

- Nodes (CONTRACT §6): root `jericho`; `ground street booth coinStack giftCoins house feastTable backHouses gate palms
  pots tree`, children of `jericho`; empties `tree/fork`, `tree/branch`, `tree/climbPath0..3` under `tree`.
  VERIFY PASS: 0 missing, 11,062 triangles (budget 60k), 0 UVs outside 0-1.
- CLEARANCE OK for every ground mark and straight walk of `story.py` (MARKS / PATHS in the script). Contact marks
  exempt by design: BOOTH_Z (at his table) and TREE_FOOT (at the trunk, where climb_up starts).
- Hidden at the start: `feastTable`, `giftCoins`.
- Climb numbers (design.json `set.climb`): fork (0.288, 0.19, −0.110); branch seat (0.205, 0.365 top, 0.038);
  branch path and radii; trunk centre (0.30, −0.12) r 0.040.
- Sheet (`assets/zacchaeus/sheet/checks.json`): SHEET PASS, anchors 26 / 26, no slivers, no region without a
  colourable cell. Set regions' best cell (mm): street 4.7, booth table 6.0, gate 6.0, house window 6.7, coin 7.4,
  door 7.4, trunk 7.7, awning / stripe 7.7, roof 9.4, leaf 12.4, walls 14-16, ground 17.
- Made named texels instead of printed regions (too small at their drawing's scale): figs (the awning orange), booth
  legs / poles / scroll, the coin stack and the gift coins (the gold coin box), the whole feast table, the back
  houses' roofs / doors / windows (the house's), the gate arch (window), the palms (tree trunk / leaf), the pots (roof).
- `print/zacchaeus-A4.pdf`, `print/zacchaeus-A4-colored.pdf`: 210 × 297 mm, markers 0 px from the blank; copied to
  `unity/Assets/StreamingAssets/sheets/` (Unity writes the .meta files on import).

## Sheet layout (art units)

Bottom row: Zacchaeus (left), Jesus (centre), the tree (right, oblique so the sitting branch shows). Above: the booth
(left), Zacchaeus's house (left, top), the city strip (back houses + gate, right), the floor plan (centre).

## Looked at

`assets/zacchaeus/set/jericho_preview_phone.png` (stand-ins at S07: Zacchaeus on the branch, Jesus under it),
`jericho_preview_phone_set.png`, `jericho_preview_tree_side.png`, `jericho_preview_tree_front.png`,
`jericho_preview_front.png`, `jericho_preview_topdown.png`, `pv_s02_booth.png`, `pv_s07_tree.png`, `pv_s09_house.png`.
