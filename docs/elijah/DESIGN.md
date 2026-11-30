# Elijah and the Fire from Heaven — design

Inside `docs/DESIGN-DIRECTION.md` (Paper & Crayon, warm sand page, soft clay shapes, bold outlines on the sheet). Nothing
is taken from any film.

## 1. Characters (silhouette first)

Planned on the DoodLive friend body as re-proportioned in the Saul and Babel packs (`pipeline/bb_characters.py`): each
actor is the Babel build of the same body with **this pack's own costume and hair parts** on top, so the Babel /
Saul clips play on the rigs (CONTRACT §3-4). Real-world scale as in Babel: 0.37 art units = 1.75 m.

| Actor | Planned body (Babel id) | Silhouette | Costume (demo colours) | Faces |
|---|---|---|---|---|
| elijah | `strong` (big, broad) | big shoulders, a **shaggy hair cloak** with a ragged hem over both shoulders, wild long hair and full beard | undyed wool tunic to the knee, dark-brown hair cloak (ragged, tufted edge), **wide leather belt** with a knot, bare strong forearms, sandals | calm (default), talk, smile (tease), pray, amazed |
| ahab | `boss` (lean, upright) | upright, a cloak that flares, a **gold crown** | wine-red robe, gold cloak trim, crown with five points, rings; arms folded | cross (default), shout, shock, kneel/awe, joy |
| farmer | `brick` (small, round) | small and round, a **straw hat**, a water jar on the hip | faded blue tunic, cream head cloth under the hat, rope belt; prop: clay water jar (handR) | gentle (default), sigh, puzzled, amazed, joy, tears of joy |
| baal1 | `lanky` (very tall, thin) | very tall and thin, **tall cone hat with a sun disc** | orange-and-yellow striped robe, tassels | happy, chant, puzzled, puff, sleepy |
| baal2 | `stocky` (very short, round) | very short and round, **flat sun-disc cap** | yellow robe, orange sash, bead necklace | as baal1 |

Elijah must not read as Babel's Big Strong: the hair cloak, the wild hair and the leather belt change the outline, and
on the printed sheet he stands centre in the largest slot. Lighting of every preview: warm key (sun), cool rim from
behind, soft warm fill; matte, no "plastic" sheen.

## 2. Set: the top of Mount Carmel

A rocky ridge top under a big sky; the ridge falls away at the back and **the sea** is far off at the back right (the
little cloud rises there in S12). At the back left, **Baal's altar**: a neat stone table, wood stacked on top, the gift
bundle. At the back right, **the Lord's altar**: at first only a few tumbled old stones (`oldStones`), then **twelve big
round stones** (`lordStones`, two rows of six, pop in S07), the **trench** ring round it (`trench`), the water in it
(`trenchWater`, blue, pops in S08, shrinks away in S10), the **wood** and the **gift** on top (`lordWood`, `lordGift`).
Four big **water jars** by the twelve stones. Dry olive trees and rocks at the sides, a flat rock where Elijah sits in
S05. All tall things at the back; the front of the page stays open. The **cloud** (`cloud`, hidden) sits over the sea.

## 3. Palette (demo colouring)

Dry ground ochre #D8B575 with cracks #A9824C, rocks warm grey #B5A48C, sea #4F8FB8, sky haze, Baal's altar pale stone
#CDBF9F with orange cloth #E58A3A, the Lord's stones grey-blue #9DA7AE, trench water #59A6D9, wood #8A5A33, gift bundle
cream #EBDDBA with rope #A0763F, fire #F7A23A → #FFD45E. Cast: Elijah brown and cream, Ahab wine red and gold, farmer
faded blue, prophets orange and yellow: distinct from each other and from the set.

## 4. Effects and light

Drought: `sun_scorch` + `famine_haze` (S01). Evening: `sunset_glow` (S07-S08). God's answer: a bright beam
(`fire_from_heaven` = `descend_light`), a short flash (`altar_flash` = `hit_flash`), warm flames on the altar only
(`altar_fire` = `bush_fire`), steam as the water goes (`steam_puff` = `dust_puff`, pale), then `golden_rays`. The
prophets' noon: `zzz` over their altar, `sweat_drops`. Rain: `cloud_drift`, `storm_rain`, a `heart_glow` on Elijah.

## 5. Music direction

The warm acoustic band of the house engine (`music_kit`). A dry, sparse open for the drought; a firm walking theme for
Elijah; a light, slightly silly drum dance for the prophets (comic, not exotic or mocking); a held-breath hush for the
prayer; a big bright swell for the fire; a joyful choir for "The Lord, He is God!"; rain-drop pizzicato growing into a
full happy finale (MUSIC.md, `tools/story/music_elijah.py`).
