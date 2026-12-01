# In the Beginning (`creation`) — rig and characters

Built by `pipeline/cr_characters.py` (runs `nt_characters.py`, which runs D&G's `dg_build.py`, with asserted in-memory
patches; nothing shared edited). Every person is **David's body**, built at David's size and scaled by `k` before UVs.
God is not a character: a voice and light only.

| Id | k | Height | Sheet slot (x, y) | Printed regions | Faces (decals, nt's L59 phone-size style) |
|---|---|---|---|---|---|
| `adam` | 1.04 | 0.312 | (−0.16, 0.015) | skin, hair (hair + beard), tunic, belt | smile (default), talk, sleep, wow, joy, wonder |
| `eve` | 0.97 | 0.291 | (+0.16, 0.015) | skin, hair, dress (dark leaves), skirt (light leaves), belt, flower | smile (default), talk, wow, joy, love, wonder |

Bones = David's contract with open hands on both sides: `root hips spine chest neck head jaw shoulderL/R upperArmL/R
forearmL/R handL/R fingersL/R fingerTipsL/R thumbL/R thighL/R shinL/R footL/R toeL/R` (29). No props, no extra bones.

## Looks: remodelled 2026-12-02 10:45-10:51 to the three-views (`design/turnaround/adam_eve.png`, NOTES.md)

Comparison: `design/turnaround/compare.jpg` (drawing | our front / side / back). Look audit with the real sheet and the
app's line eraser: `design/audit_strip.jpg` (front, 3/4, back, clay).

- **Adam**: warm brown skin `#B97A52`; David's curly hair and a short neat beard (`beard_shell` in the hair region,
  its point squared off 4.6 mm under the chin; dark brown `#5A3220`, saturated, survives the eraser, L54); a
  knee-length tunic of overlapping pointed leaves `#3E9A66` (the shepherd's tunic rows + nt folds, then `leafify`:
  the hem cut into 12 leaf points, tiers of leaves 22 mm tall overlapping like roof tiles below the belt, two short
  tiers on the front of the bodice); short sleeves with the cuff band; a twisted vine belt `#7A5236` (`vine`);
  barefoot (feet are skin, flat part).
- **Eve**: warm brown skin `#C68A60`; long wavy dark-brown hair to the waist (`strand_hair` on the head + the hair
  drape `hairLong` over the shoulders and down the back to y 0.177, soft outward waves); a small white flower above
  the right ear (`flower`, five petals); an ankle-length dress of overlapping leaves in two greens: dark `dress`
  `#3E9A66` on the upper tiers, light `skirt` `#7CC47F` on the lowest three tiers (14 leaf points at the hem); short
  sleeves, vine belt, barefoot. Ears dropped (under the hair).
- Eyes (nt `draw_face`, L59): iris dark brown (adam (74, 44, 26), eve (78, 46, 28)), brows dark brown; Eve draws as a
  girl (lashes, lip colour, blush).
- Triangles: adam 28,128, eve 39,816 (cap 40k).

## Deviations

1. Eve's long hair is nt's veil drape machinery in the hair region (`hairLong`, printed as part of `hair`).
2. Bare feet: no sandal region; the feet are part of the legs (skin, flat part).
3. Eve's `sit` is a kneeling sit back on the heels (ANIMATION.md): cross-legged sitting sank a long dress (Job).
4. Leaves are relief on one garment shell (displacement), not separate leaf meshes: one colour per region, no
   printed leaf outlines except the two-green boundary and the pointed hem.
5. The white flower is too small on the print for a clean texel (depth < 9 px at 2x): it takes the light-leaf texel
   (`FALLBACK eve.flower -> skirt`), so on the phone it is a small pale-green flower, printed as its own little region.
6. The leaf hem's flat band follows the points (`HEM_TEST` patched into nt's hem check); Eve's hem band takes the
   `skirt` texel (no dark rim).

## Flat parts (L55) and clean texels

`FLAT`: arms, ears, legs -> skin; belt -> belt (fallback tunic / dress); eve flower -> flower (fallback skirt). Hems and
cuffs take their region's clean texel through nt's `NT_HEMS` / `NT_CUFFS` (L61).

## State (2026-12-02 10:52)

Rebuilt after the final sheet (`one_sided_uvs` anchors off `sheet/lineart.png` of 10:50; geometry unchanged since
10:49, so the sheet matches), animation re-baked on the final meshes (17 clips, `CR_BUILD_OK 17`), look audit clean.
Rebuild order: `python3 pipeline/cr_characters.py design faces build build` → sheet → `python3
pipeline/cr_characters.py build` → `python3 pipeline/cr_animate.py build`.
