# Three Friends in the Fire (`furnace`) — design

## 0. The David way, with the 2026-12-02 detail pass

Every person is David & Goliath's David body (`pipeline/dg_build.py`) reached through `pipeline/nt_characters.py`
(asserted in-memory patches, `pipeline/fu_characters.py`), so this pack gets the nativity detail pass for free:
phone-size face decals (LESSONS L59), cloth folds (gathers under the belt opening into flutes at the hem), a rolled hem
and cuff bands (L60, L61: their edge faces take one clean texel), headcloths that hang onto the shoulders, hair in locks,
≤ 40k triangles per actor. The whole page is ground; tufts, stones and a few flowers are scattered over it.

## 1. Characters (demo colours; the child colours them)

Three friends who must be told apart at a glance by a 4-year-old: **three colours and three headwears**.

| Who | Silhouette | Headwear | Colours (demo) |
|---|---|---|---|
| Shadrach | ankle-length tunic, short sleeves, cream fringed hem; cream sash with one hanging end | David's black curls, red headband with two tails at the back | tunic `#4A9BE0`, band `#E04A3C`, sash `#F1E3C4`, hair `#2A201C` |
| Meshach | ankle-length tunic, long wide sleeves; brown leather belt | cream headcloth to the shoulders, thick twisted brown cord | tunic `#4E9A4E`, headcloth `#F1E6CC`, band (cord + belt) `#7A5236` |
| Abednego | ankle-length tunic, short sleeves; red sash with two long hanging tails | soft round yellow cap with a small rolled brim over brown hair | tunic `#8A5FC8`, sash `#D8403A`, cap `#F2C14C`, hair `#5A3A24` |
| King Nebuchadnezzar | red ankle-length robe, short sleeves with gold fringe, gold fringed hem; royal-blue shawl wrapped diagonally with gold trims and fringe; wide gold belt; gold arm cuffs; gold ringed staff in his right fist | tall cream conical cap (Nabonidus stele) with gold bands and two cream ribbons down the back; black curls; long black beard in curled rows | robe `#B8323A`, shawl `#2F4FB0`, gold `#E8B84A`, cap `#F1E6C8`, hair + beard `#2A1E1A` |
| The angel (gabriel) | pack #0's archangel, white robe and wings | — | fixed paint (pack #0's demo colouring through the line eraser) |

Three-views and research: `design/turnaround/` (NOTES.md, king.png, friends.png); model vs drawing: `compare.jpg`.

Faces (nt's phone-size style, men: no lashes; large dark-brown irises r 46 px, two catch-lights, brows 22–32 px): friends `smile talk brave wow joy`; the king `proud` (heavy lids, a
smirk), `talk`, `angry` (brows down in a V, red cheeks, a pout: comic), `wow`, `kind`, `joy`.
Flat parts (L55): limbs, sandals, belts, bands, sashes and sash ends, every fringe, cuffs, cap bands, ribbons, the
staff, the king's hair and robe take one clean texel each; tunic faces round a hanging sash end too.

## 2. Set `dura`

Sunny Babylon (the Daniel pack's palette where it fits): mud-brick wall `#D8B07A` with a lapis-blue gate `#2E5FA8`,
gold statue `#E8B84A` on a stone plinth, brick furnace `#B5653A` with a glowing coal floor `#D9452B` and orange
flames `#F59A2F`, pale paving road `#CDB892`, sand `#E2C48A`, palms `#4F8A3C` / `#8A6A44`; unpainted paper reads as
pale dry sand `#D9C9A0`. The statue stands at the back (top 0.54, never between the camera and a face); the furnace is
open toward the viewer so the four men in the fire are always visible; the dais is low (0.03) so the king's feet stay
on it.

On the sheet: statue (left), furnace (centre), Babylon wall with the gate, a palm, the dais + throne, and the `plain`
swatch (sand, a stone, a dry tuft, a strip of road) whose colours fill the ground and the scattered tufts.

## 3. Music

Two original themes: the king's pompous little march (KING) and the friends' steady hymn (BRAVE); the furnace is a D
minor ostinato; the angel is strings, wordless choir, harp and celesta. Details in MUSIC.md.
