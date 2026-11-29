# Peter and Jesus — set `shore` and sheet (Set + sheet role)

Built by `nice -n 10 blender -b --factory-startup --python pipeline/pe_shore.py -- all` (patched run of
`pipeline/mi_galilee.py`; see its docstring), then `python3 tools/story/sheet_peter.py` and
`python3 tools/story/make_colored_pdf.py peter`.

## Measured (2026-11-30)

- Triangles 26,582 (budget 60k); verify PASS (all nodes, UV inside 0-1, `lakeWave` + `boatRock` loop).
- Layout OK; drawings: house, room, ground, boat, hills, fig (Miracles) + `rock` (left slot, front view, scale 0.85)
  and `rooster` (above it, front view = profile, scale 0.42).
- Sheet: `checks.json` SHEET PASS, no slivers, anchors 62 / 62; title band vs every other sheet: worst NCC 0.432
  (lastsupper-A4), DISTINCT (box 76, gap 60, cy 110 from `sheet_peter.py title-search`).
- `print/peter-A4.pdf` and `print/peter-A4-colored.pdf`: 210 x 297 mm, 4 markers within 0 px of the blank.
- Regions under 6 mm (known, same as the source packs): hair, beards, head cloth, waist cloth, faces, Jesus' belt,
  and the rooster's beak (10 px) and comb (17 px). The rooster's tail is 26 px.

## Clearance (rule: nothing within 0.05 low / 0.035 overhead of a mark or a straight walk)

All marks and walks of `storyboard/story.py` pass except, by design:
- `B_JESUS` (0.45, −0.35): the stern cushion 0.011 away. Same mark as Real Miracles' BOAT_JESUS, which allows the
  cushion there; Jesus stands in front of it.
- "roof above 0.412": the rooster stands on the parapet; nobody walks on the roof in this pack.
- `C_PETER`: the stone seat is under Peter on purpose (hidden with the brazier node; shown only in S09-S10).
Minimum margins: CLEARANCE_MIN line of the build log (B_ANDREW 0.052 from the mast; C_JESUS 0.050 / 0.038).

## Hidden props (one visible at a time)

`fishNet` S04 and S11; `fishPile`, `fire` from S11; `brazier` + `bystander1/2` S09-S10; `roosterCrow` swaps with
`rooster` for 2.3 s in S10. Their colours: named texels of printed regions (CONSTS in `pe_shore.py`): fish and stones
→ rock, net → boat sail, logs → boat hull, brazier clay and bread → house roof, rooster crow → rooster regions.

## Previews

`assets/peter/model/shore_preview_phone_set.png` (phone view), `shore_preview_pe_courtyard.png`,
`shore_preview_pe_lake.png`, `shore_preview_pe_rock_fire.png`, `shore_preview_pe_rooster_crow.png`, the Miracles views
(`shore_preview_*`), and `assets/peter/sheet/textured_*.png` (the demo colouring on set + cast; rest pose, props shown,
no face decals: that harness does not hide props).
