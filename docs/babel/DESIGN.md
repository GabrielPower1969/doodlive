# The Tower of Babel — design

Inside `docs/DESIGN-DIRECTION.md` (Paper & Crayon, warm sand page, soft clay shapes, bold outlines on the sheet). Nothing
is taken from any film; the bodies are DoodLive's Real Miracles friend body as re-proportioned in the Saul pack.

## 1. Characters (silhouette first)

Real-world scale: adult men 1.42-1.94 m (0.30-0.41 art units at 0.37 = 1.75 m). The friend body keeps a head of about
1/7 of the height, shoulders about two head widths, the pelvis narrower than the shoulders (wider only on the round
men), the hands reaching mid-thigh in the A-pose, and box hands with a thumb. Silhouettes were judged front / 3-4 / side
/ back (`assets/babel/model/preview_*.png`); each actor reads by outline alone:

| Actor | Silhouette | Costume (demo colours) | Faces |
|---|---|---|---|
| boss | lean, upright, a cloak that flares behind | saffron robe to the shins, purple cloak, brown belt with pouch, neat dark beard; prop: rolled plan | kind (default), angry (strut), shout, laugh (plan), talk, shock, look_up, pray |
| brick | small and round, a little cap | clay-brown robe, brick-red shawl, grey fringe and round beard; prop: a brick | gentle, talk, fright, gulp, joy, brave |
| strong | big and broad, mantle on one shoulder | teal robe, cream mantle, rust sash, black curly hair and beard | happy, talk, laugh, kind |
| mixer | medium, striped head cloth, apron | sand tunic, green-and-white striped cloth, dark tar-stained apron; prop: a brick | happy, talk, amazed, laugh |
| lanky | very tall and thin, tall pointed cap | sand tunic, blue sash, red cap, sack on the back | happy, talk, amazed, shock, puff, puzzled, sleepy, asleep |
| stocky | very short and round, flat cap | rust tunic, green sash, saffron cap, bushy beard, a sack | as lanky |

Lighting of every preview: warm key (sun), cool rim from behind, soft warm fill; matte (roughness 0.8), no specular
"plastic" sheen.

## 2. Set: the plain of Shinar

A wide, flat, warm plain under a big sky; low hills and a river drawn along the back. The **tower** stands at the back
centre: four stepped brick tiers (each its own node, so the play builds it up), dark doorway and windows, a stair to
the first tier, and on top an unfinished ragged wall with wooden scaffold poles — it never gets finished. The domed
**kiln** glows at the back left with rows of drying bricks in front; a low brick **platform** for the chief's speech; a
**tar pit** with a clay pot, two striped **tents** and a brick stack at the back right; a palm at the front right. All
tall things are at the back (S2), the front of the page stays open for the actors.

## 3. Palette (demo colouring)

Tower tiers in four warm brick tones (#D9A066 #E3B47A #C98D5A #E8C48E), kiln clay #C27048 with fire #F29A2E, bricks
#C47A48, tar #2E2A2C, tents cream #EADBB8 with brick-red stripes, ground sand #DCC79A, hills olive-sand #C2B07A, palm
leaf #6E9A48. The cast wears saffron, purple, teal, clay and brick red: distinct from each other and from the set.

## 4. Effects and light

God never appears in a body: a soft golden column comes down on the tower top (`lord_descends` = `descend_light`), warm,
never a flash or thunder. The muddle is comic: a warm swirl and little dizzy stars over each head. The finale is sunshine
(`golden_rays`) and a heart glow on the chief builder.

## 5. Music direction

The warm acoustic band of the house engine (`music_kit`). Pompous little march for the chief's big plan and his strut,
busy marching for building, a shimmering choir when God comes down, tiptoe-comic for the muddle, a hush for the work
stopping and the word "Babel", a gentle tune for the goodbyes, a full happy finale. Overnight the cues re-use the Saul
pack's own compositions by mood (MUSIC.md); a Babel theme of its own is an open item.
