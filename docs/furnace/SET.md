# Set `dura` — the plain of Dura (`pipeline/fu_dura.py`)

Machinery copied from `pipeline/nt_stable.py` (not imported; nt_stable.py is not edited): mesh builder, drawings and
the UV rule (story_kit/stage.py), clean texels, zone swatches, clearance checks, sheet compose, preview, verify.
Nodes, footprints, marks, clearances and texels are written to `assets/furnace/design.json` `set` on every build.

| Piece | Notes |
|---|---|
| `ground` | whole page; zones sand (default, swatch `plain.sand`) and road (gate → front, swatch `plain.road`); dunes ≤ 0.006 away from marks |
| `tufts` | ~800 dry / green tufts, ~100 stones, ~20 flowers; no raster (named texels of `plain.tuft`, `palm.palmLeaf`, `plain.stone`, `dais.cushion`, `statue.gold`) |
| `wall` | mud brick with crenellations; blue gate (two towers 0.26, an arched door); only x −0.30…0.30 is drawn, the outer segments repeat the drawn stubs |
| `statue` | gold crowned figure with folded hands on a two-step plinth, top 0.54; node origin at h 0.30 |
| `furnace` | open toward the viewer; wall tops take one clean brick texel (`brickTop`); coal floor 0.003–0.010 high |
| `fire` / `fireFlame` | 12 flames (bones fire1…12), `fire_flicker` 2 s loop |
| `blaze` / `blazeFlame` | hidden; 12 tall flames + 2 chimney flames (bones blaze1…14), `blaze_roar` 2 s loop; texel `furnace.flame` |
| `dais` | two steps (top 0.03), gold throne, red cushion on the seat and the back |
| `palms` | three identical date palms (all printed as the one palm of the palm drawing) |
| `crowd` | hidden; six people kneeling and bowing low to the statue, two staggered rows. Since 2026-12-02 they are the cast's own David bodies (shadrach / meshach / abednego GLBs) posed by `crowd_body` and decimated to ~3k triangles each, so the set is built after the characters. Colours (named texels): skin = wall, hair = door, robes and sashes = cushion red, brick, statue gold, throne ochre, stone, dais cream; never blue / green / purple, which are the three friends |
| `field` | empty at (0.0, −0.40) |

Measured (last build): 32.4k triangles (budget 80k), clearance OK for every mark and straight walk (nearest: the
friends inside the furnace 0.059 from the side flames, limit 0.05), verify PASS (both loops seamless).
Sheet regions under 7 mm best cell (thin by nature, coloured with one stroke): palm trunk / leaf 2.6, flame 3.0, wall
bricks 3.3, tuft 3.3.
