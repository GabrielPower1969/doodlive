# Paul and the Big Storm — rig (Characters role)

Script: `pipeline/pl_characters.py`. It runs `pipeline/nt_characters.py` (The First Christmas, which itself runs
`pipeline/dg_build.py`) in its own namespace with asserted in-memory patches (the zc_characters.py method); neither
file is edited. Run order (repo root):

```
python3 pipeline/pl_characters.py design faces          # design.json (characters, palette, faceDecals, sheet), faces
python3 pipeline/pl_characters.py build                 # twice: the flat parts read the previous ID render
python3 tools/story/sheet_paul.py                       # the sheet (needs the set: pipeline/pl_malta.py)
python3 pipeline/pl_characters.py build                 # once more: one_sided_uvs reads the sheet's lineart.png
python3 pipeline/pl_characters.py extras gabriel previews verify
```
(`all` runs design, faces, build ×2, extras, gabriel, previews.) Blender runs go through `$BLENDER` (default
`/tmp/paul_work/bl.sh` when present, a one-Blender-at-a-time lock). Work files: `$PL_WORK/chars`.

- **Body**: David's (CONTRACT §2-3), built at David's size, then cage, bones, displacements, cull functions and the
  face-decal rectangle are scaled by k BEFORE subdivision, weights, UVs and the one-sided UV pass. k: julius 1.06,
  paul 1.02, skipper 0.96, publius 1.05, elder 0.97. Open hands on both sides for everyone.
- **Bones**: David's contract (23) + finger bones (6). Extra: paul `bread`, `sticks` (children of handR), `viper`
  (child of handL); julius `cloak1` (child of chest, down the back; the lower cloak carries up to 35 % of its weight —
  no spring runtime, the clips sway it a little).
- **Clothes** (new shells on the body; nothing is a lathed tube robe):
  - paul: robe to the shins with long sleeves (`build_garment`, shins 0.40 so a kneeling robe follows them), wide
    leather belt, an open sleeveless travel cloak (`pl_open_coat`: the robe's rows pushed out, open arm holes, the front
    cut between two shell columns so the edge is straight), a band of hair round the sides and back only
    (`pl_hair_band`: every edge tucked under the scalp; the dome is bald skin), David-method beard + moustache,
    sandals in the belt region.
  - julius: knee tunic with short sleeves, a muscle cuirass (open arm holes, chest / belly relief), helmet bowl with a
    flared neck guard, a transverse crest (a fan of brush ±64° from ear to ear, 0.035 above the helmet), a cloak from
    two shoulder pins round the neck and down the back to the knees (flaring: seen between arms and body on the
    sheet), gold fibulae, sandals in the cloak region. No hair (under the helmet).
  - skipper: knee tunic with a round belly (rows widened / deepened round y 0.157, hem tucked in), two proud stripe
    bands, a beanie cap with a rolled brim (slight slouch), bushy ginger beard + a ginger band of hair under the cap,
    bare feet.
  - publius: David's curly hair, short beard, ankle tunic with long sleeves, gold sash with a knot, a green mantle
    (a broad band from the left shoulder across the chest to the right hip and round the back + a long end down the
    left front), sandals in the hair region.
  - elder (not printed): smooth white hair, long beard, ankle night shirt, bare feet.
- **UVs**: UV0 = front projection at the sheet slot, then dg_build's `one_sided_uvs` (faces not facing the viewer or
  hidden behind another part take one clean texel of their own (piece, region), chosen off the line art's ink);
  UV1 = face decal (David's rectangle × k). **Flat parts** (one clean texel of a region, the deepest pixel of that
  region in the previous ID render, ≥ 9 px at 2×; FALLBACK chain if too thin): arms, ears, legs → skin everywhere;
  paul hair band → hair (the beard's texel), belt + sandals + sticks → belt, bread → skin, viper → hair; julius cloak
  → cloak, fibulae → armour, sandals → cloak; skipper stripes → stripes, cap roll → cap, hair band → beard; publius
  mantle → mantle, sash + knot → sash, sandals → hair. Report: `$PL_WORK/chars/flat_parts.json`.
- **Props**: `paul_bread`, `paul_sticks`, `paul_viper` are rigid meshes parented to their bones (children of the bone
  nodes in the GLB, so `prop("paul/bread")` finds them). They are hidden from the sheet's ID render (never printed)
  and take flat texels. story.py hides all three at S01 and shows each in its scene.
- **Printed regions** (regions_characters.json): julius skin, tunic, armour, helmet, crest, cloak; paul skin, robe,
  belt, hair, cloak; skipper skin, tunic, stripes, beard, cap; publius skin, hair, tunic, sash, mantle.
- **Elder**: a second build (`extras`, env `PL_EXTRAS=1`) into `$PL_WORK/chars/extras_model` at (0, 0.015) of
  `model/extras_paint.png` (1000 × 1227, art-rect UV space): his ID render painted in his palette with a soft grain,
  colours bled 24 px outward. design.json `characters.elder` has no sheetX / sheetY and `paint: extras_paint.png`.
  pl_animate.py appends his rig from the extras blend, so run `extras` before animating.
- **Gabriel**: `assets/gabriel/anim/gabriel.glb` with its scene root scaled 0.645 (0.62 → 0.40), clips unchanged,
  paint = pack #0's demo colouring through `tools/audit/linefree.py` (`model/gabriel_paint.png`), as in Nativity.
- **Triangles** (budget 25,000): julius 22,792, paul 23,848 (props 3,296), skipper 21,656, publius 18,616, elder
  15,488; gabriel 89,992 (pack #0).
- **Faces** (`docs/paul/design/faces/`, 512 px, PIL, David's decal style; mouths on bearded faces get a light rim and a
  red interior, L42): paul kind / talk / warn / pray / awe / joy / determined; julius stern / talk / think / alarmed /
  smile; skipper grin / laugh / talk / scared / amazed / munch; publius smile / talk / gasp / amazed / joy; elder sick /
  joy. `assets/paul/faces.json` maps clips to faces.
- **Look audit** (front, 3/4, back, clay after the line eraser): `docs/paul/design/look_audit.jpg`.
