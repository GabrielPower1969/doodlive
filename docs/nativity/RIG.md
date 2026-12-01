# The First Christmas — rig (Characters role)

Script: `pipeline/nt_characters.py` (runs `pipeline/dg_build.py` in its own namespace with asserted in-memory patches;
dg_build.py is not edited). `python3 pipeline/nt_characters.py design faces build gabriel`.

- **Body**: David's (CONTRACT §2-3). Bones = David's contract (23) + finger bones (6); open hands both sides except the
  shepherd's right fist (staff, like David's sling) and the magus's left fist (casket handle). Extra bones: `staff`
  (shepherd, child of handR), `gift` (magus, child of handL). The baby has the 23 contract bones on a lying bundle
  (no finger bones), root at the bundle's bottom centre.
- **Scale**: built at David's size, then every cage vertex, bone, displacement and cull function and the face decal
  rectangle are mapped by k (baby: + rotation 90° about z and a shift) BEFORE subdivision, weights, UVs and the
  one-sided UV pass — so the sheet ID render, the decal and the back views belong to the final model.
- **UVs**: UV0 = front projection at the sheet slot, then dg_build's `one_sided_uvs` (faces not facing the viewer or
  hidden in rest pose take one clean texel of their own (piece, region)); UV1 = face decal (David's rectangle × k).
  Re-run `build` after the sheet exists so the anchors avoid the printed lines (`one_sided_uvs` reads lineart.png).
- **Robes**: long robes give their lower part to the thighs (David's skirt weights) and, below the knee, to the shins
  (mary / magus 0.55, joseph 0.35) so a kneeling robe lies on the shins instead of sinking into the ground.
- **Triangles** (re-imported GLB, budget 25,000): mary 22,032, joseph 21,672, shepherd 24,808 (staff 1,120), magus
  20,592 (casket 720), baby 8,584.
- **Gabriel**: `assets/gabriel/anim/gabriel.glb` with its scene root scaled 0.645 (0.62 → 0.40); clips unchanged;
  paint = pack #0's demo colouring through `tools/audit/linefree.py` (`model/gabriel_paint.png`).
- Detail lines / anchored parts: none; all regions are printed (the casket ring and the crown points are part of their
  region's drawing).
