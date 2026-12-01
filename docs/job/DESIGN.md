# Job and the Whirlwind — design

Inside `docs/DESIGN-DIRECTION.md` (Paper & Crayon: warm paper, soft clay shapes, bold pencil outlines on the sheet).
Demo colours below are the DESIGN-DIRECTION crayons (red `#E8553D`, orange `#F59A2F`, sun `#FFC93C`, leaf `#4DB37A`,
sky `#4BA3E3`, pink `#F49AC1`, grape `#8A6FD1`, gold foil `#E3B04B`, paper `#FBF5E6` / shade `#F1E6CC` / deep
`#E4D3AE`) or a darker / lighter step of one of them. Nothing is taken from any film (STORY.md "Copyright").

## 0. The David way (owner's quality bar, 2026-11-30; binding for every role)

1. **The whole A4 page is ground.** No white paper shows on the phone: pasture, fields, paths and the far sea cover the
   page edge to edge (CONTRACT §6.1).
2. **David's body for every person** (`pipeline/dg_build.py`: box-modelled cages, one continuous skin from head to
   fingers and toes, elbows and knees, tapering limbs, real hands with four fingers and a thumb). Built at David's
   size and scaled uniformly by `k`; Bildad's roundness comes from a padded robe shell, Eliphaz's thinness from a
   narrow robe and a long neck-line, never from stretching the body. **Not** the story kit's lathed tube robes: robes
   are separate shells with rolled hems, and the legs and feet under them exist.
3. **One colour per region on the back.** UV0 front projection only on faces that face the viewer; everything else
   takes one clean texel of its own region (`one_sided_uvs`, L51). No printed face, beard or belt line on the back.
4. **Dark hair and beards survive the line eraser** (L54): every hair / beard region is a broad shape (≥ 6 mm, never
   a fringe of thin strokes); dark demo colours are warm and saturated (max − min ≥ 45 in RGB), not grey-black. Job's
   grey and Eliphaz's white are light colours and safe.
5. A look audit (`tools/audit/`: front, 3/4, **back**, clay, after the eraser) passes for every printed character
   before Gate 2.

## 1. Characters (silhouette first)

| Id | k / height | Silhouette | Costume (demo colours) | Printed regions | Faces (decals) |
|---|---|---|---|---|---|
| `job` | 1.04 / 0.312 | a broad, kind old man; a **big rounded grey beard** and a short grey fringe of hair; a sash with a hanging end | **sky-blue robe** to the ankles (sky), **sun-gold sash** (sun), a **cream mantle** over one shoulder (paper shade); hair and beard light warm grey `#D6CFC4` | skin, hair + beard, robe, mantle, sash | happy (default), talk, sad, sick (a few small red dots on the cheeks, tired eyes), hope (looking up), awe, sorry, joy |
| `eliphaz` | 1.12 / 0.336 | the tall thin one: narrow shoulders, a **very long pointed white beard**, a **tall cone cap**; one long wagging finger | **grape-purple robe** (grape), cream cap with a grape band, white beard `#F4F1EA` | skin, beard, cap, robe | prim (default), talk (lecturing), shocked, scared, sheepish |
| `zophar` | 1.00 / 0.300 | lively young man; **spiky dark curly hair** with a short beard, a short tunic and bare shins (moves fast) | **orange tunic** to the knee (orange), **red belt** wide (red), sandals as detail lines; hair and beard warm dark auburn `#7A3B22` (saturated) | skin, hair + beard, tunic, belt | cheeky (default), talk (shouting), scared, sheepish, joy |
| `bildad` | 0.90 / 0.270 | the short round one: **big round belly** (padded robe shell), short arms that fold on top of it, a **round turban** | **leaf-green robe** (leaf, one step darker `#3E9A66`), **pink turban** (pink), a dark-brown short square beard `#6B4226` (saturated) | skin, beard, turban, robe | grumpy (default), talk ("Hmph!"), scared, sheepish, joy |

The four are told apart at thumbnail size by shape (broad / tall / lively / round) and by colour (blue / purple /
orange / green).

Prop (hidden by default; prop bone, CONTRACT §3): Job `blanket`, an old grey-brown blanket round his shoulders and down
his back (soft grey `#A8A29A`, from S05 to S11; it takes the robe's UV region on the sheet, C7, unless the sheet role
prints it).

## 2. Set `uz` (one page; CONTRACT §6)

- **Ground**: green **pasture** (leaf, lighter step) over most of the page, two **golden fields** (sun, one step
  lighter) at the sides, sandy **paths** (paper deep) from the left edge to the farmhouse and to the ash heap, and a
  thin strip of **sea** (sky) along the back edge.
- **Job's farmhouse** (`house`): back centre, a big flat-roofed house of sand-coloured stone with a wooden door, a
  low courtyard wall and a striped awning (orange / paper). The **ruin** (`ruin`, hidden; same place): a low heap of the
  same stones with two broken beams, nothing taller than 0.08.
- **The ash heap** (`ash`): front centre, a low grey mound (shade grey, broad: survives the eraser) with three broken
  pots; Job sits on its top (y 0.02).
- **Herds** (printed as part of the page): `sheep` (five, cream wool, right), `oxen` (two pairs, brown, left), `camels`
  (three, sand, back left), `donkeys` (two, grey, back right). Their doubles `moreSheep`, `moreOxen`, `moreCamels`,
  `moreDonkeys` (hidden until S12) stand beside them and take the same printed regions (C7).
- **God's creatures** (hidden until S10, fixed demo paint): `lions` (a lioness and two cubs, sun-gold, left), `horse`
  (chestnut, rearing, right), `eagle` (brown and white, wings open, on a tall rock at the back left), `ostrich` (black
  and white with pink legs, running, back right), `hippo` (grape-grey with a pink mouth, yawning, in a pond at the back
  centre-left). Each pops in with `prop(..., grow)`; cute and round, nothing toothy.
- **The whirlwind** (`whirl`, hidden until S09): a tall spiral of white and pale-sky cloud at the back right, taller
  than the house (≤ 0.85), a warm **sun-gold light** at its heart; fixed paint. All tall things stay at the back; the
  front of the page is open for the actors.

## 3. Light and FX per scene (existing FX ids only)

Dawn on the farm (S01: `dawn_glow`); God's voice (S02: `heaven_rays`, then a 6 s `tension_dim` for Satan's words, then
`golden_rays` on Job); bad news (S03: `tension_dim`, `dust_road` as each herd goes, `wing_gust` + `dust_puff` as the
house falls); Job's praise (S04: `prayer_glow`); the friends' seven days (S06: `night`, then `dawn_glow`); Bildad's
"Hmph" (S07: a small `steam_puff`); like gold (S08: `golden_rays`, `sparkle`); the whirlwind (S09: `tension_dim`,
`sea_wind`, `wing_gust`, `heaven_rays` on `whirl`); creation (S10: `night` + `sparkle` stars, `wave_splash` +
`calm_wave` on the sea, `dawn_glow` as the animals come); forgiveness (S11: `bless_glow`, `heart_glow`); blessing
(S12: `golden_rays`, `heart_glow`, `confetti`).

## 4. Music direction (MUSIC.md, to write)

A pastoral morning tune (recorder-like flute over plucked strings, with animal "answers") that returns doubled and
full in S12; a soft hymn pad for God; one low held note for Satan's words, no more; a slow minor version of the
morning tune for the losses (never thunderous); a plain, brave hymn under Job's praise; a comic bassoon / tuba trio for
the three friends (one instrument each: oboe for Eliphaz, tuba for Bildad, trumpet mute for Zophar); a wind-and-choir
swell for the whirlwind that opens into wonder (celesta stars, rolling harp waves, a little march of animal themes);
a quiet prayer under S11 that blooms into the finale.
