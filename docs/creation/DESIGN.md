# In the Beginning — design

Inside `docs/DESIGN-DIRECTION.md` (Paper & Crayon: warm paper, soft clay shapes, bold pencil outlines on the sheet).
Demo colours are the DESIGN-DIRECTION crayons (red `#E8553D`, orange `#F59A2F`, sun `#FFC93C`, leaf `#4DB37A`, sky
`#4BA3E3`, pink `#F49AC1`, grape `#8A6FD1`, gold foil `#E3B04B`, paper `#FBF5E6` / shade `#F1E6CC` / deep `#E4D3AE`)
or a darker / lighter step of one of them. Reference research and the three-views: `design/turnaround/NOTES.md`,
`design/turnaround/adam_eve.png` (lead, 2026-12-02). Nothing is taken from any film or series.

## 0. The David way (owner's quality bar, binding for every role)

1. **The whole A4 page is ground.** No white paper shows on the phone: meadow, sea strip and pond cover the page edge
   to edge, with grass tufts, stones and small flowers scattered over it (as `nt_stable.py build_meadow`, the
   2026-12-02 detail pass), matching texel points on the sheet.
2. **David's body for every person** (`pipeline/dg_build.py` through `nt_characters.py`): one continuous skin, real
   hands and feet, built at David's size and scaled uniformly by `k`; clothes are new shells with folds (gathers under
   the belt opening into flutes at the hem), a rolled hem and cuff bands (L60, L61).
3. **One colour per region on the back** (`one_sided_uvs`, L51); narrow parts (fingers, ears, feet, the vine belt,
   the flower) take one clean texel through the flat-part pass (L55).
4. **Dark hair survives the line eraser** (L54): hair is a broad shape, dark demo colours warm and saturated
   (max − min ≥ 45 in RGB).
5. **Faces at phone size** (L59): every decal stroke ≥ 14 px and every shape ≥ 24 px across at 512 px; checked at
   32 px. Big clear whites, a large dark-brown iris, two catch-lights, bold lids and brows (nt_characters.py
   `draw_face`).
6. A look audit (`tools/audit/`: front, 3/4, **back**, clay, after the eraser) passes for both characters.

## 1. Characters (silhouette first)

| Id | k / height | Silhouette | Costume (demo colours) | Printed regions | Faces |
|---|---|---|---|---|---|
| `adam` | 1.04 / 0.312 | a young man, warm brown skin, short dark wavy / curly hair, a short neat beard | a knee-length tunic of overlapping pointed green leaves (leaf `#4DB37A`), short leaf sleeves, a twisted vine belt (brown `#A8693A`); barefoot | skin, hair (+ beard), tunic, belt | smile (default), talk, sleep, wow, joy, wonder |
| `eve` | 0.97 / 0.291 | a young woman, warm brown skin, long wavy dark hair to the waist with front locks over the shoulders, a small white flower behind the right ear | an ankle-length dress of overlapping leaves in two greens (darker top, lighter lower rows; one region on the sheet unless there is room for two), short leaf sleeves, a vine belt; barefoot | skin, hair, dress, sash (vine) | smile (default), talk, wow, joy, love, wonder |

The two are told apart at thumbnail size by length (knee tunic / ankle dress), hair (short / to the waist) and the
beard. Bare feet in the garden: no sandals; legs and feet are skin (flat-part pass).

## 2. Set `eden` (one page; CONTRACT §6)

- **Ground**: a green meadow over the whole page (leaf, a lighter step) with grass tufts, stones and little flowers;
  a strip of sea along the back edge (sky blue) and a pond at the back left. Under the dark `deep` water until day
  three, then the water draws back into the sea.
- **Sky props** (hidden until their day, high above the back of the page): soft white `clouds` (2), a big round
  warm `sun` (4), a crescent `moon` and twinkling `stars` (4).
- **Life** (hidden until their day): fruit `trees` at the sides and back and big `flowers` clumps (3); leaping `fish`
  in the sea and the pond, circling `birds` (doves) and an `eagle` on a rock (5); `lions` (a lioness and cubs),
  a `horse`, `oxen`, `sheep`, `camels` and a `hippo` in the pond (6). Cute and round, nothing toothy; each pops in
  with `prop(..., grow)`. Unprinted pieces take named texels of printed set regions (as Job's creatures).
- All tall things stay at the back and the sides; the front of the page is open for Adam and Eve.

## 3. Light and FX per scene (existing FX ids only)

Darkness over the water (S01: `night`, `deep_glow`); light (S02: `heaven_rays`, `dawn_glow`); sky (S03:
`cloud_drift`, `sea_wind`); land and plants (S04: `calm_wave`, `plant_grow`, `petals`, `butterflies`); sun, moon and
stars (S05: `golden_rays`, `night`, `sparkle`, `dawn_glow`); fish and birds (S06: `fish_splash`, `bubbles`,
`doves_fly`); animals (S07: `splash` for the hippo); Adam (S08: `golden_rays`, `sparkle`, `butterflies`); Eve (S10:
`zzz`, `golden_rays`, `sparkle`, `heart_glow`); finale (S11: `bless_glow`, `golden_rays`, `sunset_glow`,
`heart_glow`, `confetti`). God's presence is always light, never a figure.

## 4. Music direction (MUSIC.md)

A low, hushed pad over water for the dark (S01) that opens into a bright major chord with celesta at "Let there
be light"; one short theme of wonder that grows a little fuller every day (strings, then flute, then birdsong and
harp, then a playful animal march); a tender, breathing theme for Adam; a light pizzicato game for the naming; a warm
duet colour for Eve; a calm, full, blessing finale that settles into rest on day seven.
