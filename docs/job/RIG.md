# Job and the Whirlwind — rig (Characters role)

Script: `pipeline/jb_characters.py` runs `pipeline/nt_characters.py` (The First Christmas, which runs
`pipeline/dg_build.py`) in its own namespace with asserted in-memory patches; neither file is edited.
`python3 pipeline/jb_characters.py design faces build previews` (Blender part ~15 s). Run `build` twice, and once
more after `tools/story/sheet_job.py` has written the sheet (the flat-part pass reads the previous ID render; the
one-sided pass reads `sheet/lineart.png`; the blanket reads `sheet/regions.*`).

- **Body**: David's (CONTRACT §2-3), built at David's size, then every cage vertex, bone, displacement and cull
  function and the face decal rectangle are scaled by k BEFORE subdivision, weights, UVs and the one-sided UV pass
  (job 1.04, eliphaz 1.12, bildad 0.90, zophar 1.00). Bones = David's contract (23) + finger bones (6), open hands on
  both sides. Extra bone: eliphaz `beard1` (child of `jaw`; the lower beard is weighted to it; jb_animate swings it a
  little behind the head).
- **Clothes** (new shells on that body): job — sky robe to the ankles with long sleeves, a cream open sleeveless
  over-robe (`mantle`, to mid-calf; the robe under it is culled where it can never be seen), a gold sash over both
  with ONE broad hanging end, a big rounded grey beard (widened beard_shell), David's hair in grey. eliphaz — narrow
  grape robe, a very long white beard pushed clear of the chest, a tall cream cone cap (never inside the skull) with
  a grape band. bildad — green robe with a padded belly (garment_rows belly 2.4), a big round pink turban with wrap
  folds, a short squared dark-brown beard. zophar — David's knee tunic in orange with short sleeves, a wide red
  belt (no hanging ends: two thin strips print as an ink knot that the eraser keeps, L54), David's curly hair and a
  short beard in auburn. Everyone wears David's sandals; they take the colour of another region (job mantle,
  eliphaz cap, bildad beard, zophar belt), so no extra region is printed.
- **Regions printed**: job skin / hair (+ beard) / robe / mantle / sash; eliphaz skin / beard / cap / robe (+ the cap
  band); bildad skin / beard / turban / robe; zophar skin / hair (+ beard) / tunic / belt.
- **UVs**: UV0 = front projection at the sheet slot + dg_build's `one_sided_uvs` (faces that do not face the viewer
  or are hidden in rest pose take one clean texel of their own (piece, region)); UV1 = face decal (David's rectangle
  × k). **Flat parts** (nt's FLAT pass, one clean texel = the deepest pixel of the region on the previous ID render):
  arms + hands + fingers, ears, legs + feet → skin; sandals → their region; job sash + end → sash; eliphaz cap band
  → robe; bildad beard → beard; zophar belt → belt, beard → hair. Depths 14-80 px at 2x (min 9).
- **Job's blanket** (prop, hidden by the timeline at t = 0, shown S05-S11): a shawl over the shoulders and down the
  back, skinned like the garments (chest, shoulders, spine, hips), split off the body into its own mesh named
  `blanket`: the glTF node `blanket` is a child of `job_rig`, so `prop("job/blanket")` finds it through
  `DGActor.Bone` (any child transform by name). There is no `blanket` bone (CONTRACT §3 changed, §10). Not in the ID
  render, not printed; it takes one texel deep inside the set's ash-heap drawing (grey; the child's ash colour).
- **Triangles** (re-imported GLB, budget 25,000): job 23,740 (blanket 3,056), eliphaz 19,600, bildad 17,376, zophar
  18,512. `tools/audit/glbstat.py job`.
- **Faces**: `docs/job/design/faces/<ch>_<expr>.png` (PIL, David's 512 px decal layout); job happy talk sad sick
  (red dots, heavy lids) hope awe sorry joy; eliphaz prim talk (lecturing) shocked scared sheepish joy; bildad grumpy
  talk ("Hmph") scared sheepish joy; zophar cheeky talk (shouting) scared sheepish joy. Clip → face in
  `assets/job/faces.json` (eliphaz `joy` added for the finale cheer).
- **Look audit** (`docs/job/design/audit_strip.jpg`; front, 3/4, back, clay with the line-erased demo colouring;
  `jobBlanket` = Job with the blanket): clean backs, one colour per region, no white fingertips, dark beards and hair
  intact after the eraser. Known small thing: a few blue robe pixels show at the top corners of Job's mantle.
