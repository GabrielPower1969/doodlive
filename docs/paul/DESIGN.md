# Paul and the Big Storm — design

Inside `docs/DESIGN-DIRECTION.md` (Paper & Crayon: warm paper, soft clay shapes, bold pencil outlines on the sheet).
Demo colours below are the DESIGN-DIRECTION crayons (red `#E8553D`, orange `#F59A2F`, sun `#FFC93C`, leaf `#4DB37A`,
sky `#4BA3E3`, pink `#F49AC1`, grape `#8A6FD1`, gold foil `#E3B04B`, paper `#FBF5E6` / shade `#F1E6CC` / deep
`#E4D3AE`) or a darker / lighter step of one of them. Nothing is taken from any film (STORY.md "Copyright").

## 0. The David way (owner's quality bar, 2026-11-30; binding for every role)

1. **The whole A4 page is ground.** No white paper shows on the phone: sea, sand and grass cover the page edge to edge
   (CONTRACT §6.1).
2. **David's body for every person** (`pipeline/dg_build.py`: box-modelled cages, one continuous skin from head to
   fingers and toes, elbows and knees, tapering limbs, real hands with four fingers and a thumb). Built at David's
   size and scaled uniformly by `k`; a round figure gets its roundness from the costume shell (a padded tunic), not
   from stretching the body. **Not** the story kit's lathed tube robes: robes are separate shells with rolled hems,
   and the legs and feet under them exist.
3. **One colour per region on the back.** UV0 front projection only on faces that face the viewer; everything else
   takes one clean texel of its own region (`one_sided_uvs`, L51). No printed face, beard or belt line on the back.
4. **Dark hair and beards survive the line eraser** (L54): every hair / beard region is a broad shape (≥ 6 mm, never
   a fringe of thin strokes), and dark demo colours are warm and saturated (max − min ≥ 45 in RGB), not grey-black.
   Grey and white hair are light colours and safe.
5. A look audit (`tools/audit/`: front, 3/4, **back**, clay, after the eraser) passes for every printed character
   before Gate 2.

## 1. Characters (silhouette first)

| Id | k / height | Silhouette | Costume (demo colours) | Printed regions | Faces (decals) |
|---|---|---|---|---|---|
| `paul` | 1.02 / 0.306 | steady, slightly stooped older man; a **balding dome** with a broad band of hair round the back and sides; a **full, short beard** | **deep-red robe** to the shins (red, one step darker, `#B8432F`), **dark-blue travel cloak** over both shoulders and down the back (sky, two steps darker, `#2F5F9E`), wide brown leather belt (orange-brown `#9A5A2C`); hair and beard warm dark brown `#6B4226` with grey painted as broad side patches only (no thin streaks) | skin, hair + beard, robe, cloak, belt | kind (default), talk, warn (brows up, one hand raised in the clip), pray (eyes closed), awe (looking up at the angel), joy, determined |
| `julius` | 1.06 / 0.318 (0.353 to the crest top) | upright and square; a **helmet with a tall transverse red crest** is his whole silhouette from far away | helmet gold foil `#E3B04B`, crest red `#E8553D`, **armour chest** (one region, sun-gold step `#D9A93A`), red tunic sleeves and skirt (red), **red cloak** pinned on the shoulders, short (red, one step darker), strap skirt as detail lines, sandals as detail lines; short dark-auburn hair under the helmet (`#7A3B22`) | skin, helmet, crest, armour, tunic, cloak | stern (default), talk, think, alarmed, smile |
| `skipper` | 0.96 / 0.288 (+ cap) | the round one: **barrel belly** (padded tunic shell), short legs, big hands; a floppy **sailor's cap** | sky-blue tunic with two broad sun-yellow stripes across the belly (sky / sun), rope belt (detail), cap orange `#F59A2F`; bushy ginger beard (orange, one step darker `#C7652A`) | skin, beard, cap, tunic, stripes | grin (default), laugh (boast), talk, scared, amazed, munch |
| `publius` | 1.05 / 0.315 | tall and lean, **open arms**; a short curly beard; a draped **mantle** over one shoulder | cream tunic (paper shade `#F1E6CC`), **leaf-green mantle** (leaf), sun-gold sash (sun); dark curly hair and beard warm brown `#5E3A22` | skin, hair + beard, tunic, mantle, sash | smile (default), talk, gasp, amazed, joy |
| `elder` | 0.97 / 0.291, fixed paint | thin old man in a long night shirt, white hair and beard, a blanket (bed prop) | paper-white shirt, pink-grey blanket on the bed (set) | — (fixed paint) | sick (flushed cheeks, eyes half closed), joy |
| `gabriel` | 0.40 (pack #0 × 0.645) | the archangel of pack #0, unchanged | its own paint (`gabriel_paint.png`, as in *The First Christmas*) | — | pack #0's faces |

All four printed figures differ at thumbnail size: red + blue (Paul), red crest + gold armour (Julius), round blue
with stripes (captain), tall cream + green (Publius).

Props (hidden by default, prop bones; CONTRACT §3): Paul `bread` (a round flat loaf, sun-brown, handR, S07), `sticks`
(a bundle of four sticks tied in the middle, handR, S10), `viper` (a small cartoon snake, olive-brown with sun-yellow
belly, coiled round the left wrist, head up; friendly eyes, no fangs drawn, handL, S10). The captain's sack in S04 is
mimed (the set node `cargo` shrinks away).

## 2. Set `malta` (one page; CONTRACT §6)

- **Sea**: the back left of the page, sky-blue deepening to teal toward the back edge, a few wave curls (detail
  lines). The far coast of **Crete** along the back-left edge: low grape-grey hills with a tiny lighthouse.
- **The ship**: a Roman grain ship, round-bellied **brown hull** (orange-brown) with a darker rail stripe, one mast,
  a big square **sun-yellow sail with a red stripe** (`sail`, hidden S04-S11), a small foresail, two steering oars and
  a curled **swan-neck stern post** (the `stern` part, x −0.56…−0.44, breaks away in S08 and returns in S12). Cargo
  sacks and jars behind the mast (`cargo`). Deck at y 0.10 with a low rail; nothing tall on the viewer side of the
  deck (S2: the mast is thin, the sail is high and set back).
- **Sandbank** (`sandbar`): a pale sand shape under the water just ahead of the bow (paint only).
- **Malta**: a **sandy beach** (paper deep `#E4D3AE`) along the whole front of the page and up the right side, a few
  round grey **rocks** at the waterline, the **fire pit** (a ring of stones, logs; flames are FX) and a **pile of
  sticks** on the front beach; **planks** (`planks`, hidden until S09) bobbing in the shallows.
- **Publius's house** (`villa`): on a low **green hill** at the back right, a white house with a **red-orange tiled
  roof**, a sky-blue door, two olive trees beside it (never in front), and a shady **porch** with a low **bed**
  (`bed`, cream mattress, pink-grey blanket) facing the viewer.

## 3. Light and FX per scene (existing FX ids only)

Fair morning with drifting clouds (S01-S03: `cloud_drift`, `calm_wave` round the ship); the storm (S04: `storm_rain`
+ `tension_dim` + `sea_wind`, `wave_splash` on the hull); night (S05: `night`, then the angel's `descend_light`,
`bless_glow`, `feather_fall`); grey morning with hope (S06: `faith_glow` on Paul); dawn (S07: `dawn_glow`,
`heart_glow`); the wreck (S08: `dust_puff` on the sandbank, `wave_splash` on the stern); ashore (S09: `golden_rays`,
then a short rain `storm_rain` and the fire `beach_fire`); the snake (S10: `steam_puff` in the fire, `faith_glow`);
the healing (S11: `golden_rays`, `heart_glow`); evening gold (S12: `sunset_glow`, `heart_glow`, `confetti`).

## 4. Music direction (MUSIC.md, to write)

A sea-shanty lilt for the voyage (accordion-like reed + plucked strings, 6/8) that comes back full at the end; a
cocky little bassoon figure for the captain's boast; a storm built from timpani rolls and swirling strings, but with a
steady pulse so it feels like an adventure; a held, glowing choir pad for the angel; a warm hymn-like tune for the bread
at dawn; a big splashy major cadence for "not one was lost"; island marimba and hand drums for Malta; a quick comic
pizzicato sting for the snake; a quiet prayer pad turning bright for the healing; the shanty as a full-band finale.
