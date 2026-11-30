# Zacchaeus — rigs (Characters role → Animation)

Built by `pipeline/zc_characters.py all` (runs `ls_characters.py` with patches; see its docstring).

| Rig | Bones | Height (measured) | Tris (budget) | Notes |
|---|---|---|---|---|
| `zacchaeus` | contract skeleton (root … toeR, jaw, eyelids, fingers) + `pouch` (spring, parent hips) | 0.2861 (turban top; contract 0.285) | 20.2k (25k) | printed; friend body k 0.76, bodyX 1.25, belly; arms 0.108 long, hips 0.144, shoulders 0.204 |
| `jesus` | Real Miracles + The King Who Serves prop bones (towel, basin, bread, cup: hidden) | 0.3553 | 25.0k (25k) | printed; unchanged design |
| `seller1` | The King Who Serves seller1 (+ `apron1`) | 0.3289 | 17.1k (18k) | fixed paint (`extras_paint.png`); the baker |
| `seller2` | The King Who Serves seller2 (+ `pouch`) | 0.3481 | 18.0k (18k) | fixed paint, re-coloured olive tunic / straw cap; the farmer |

Verify (`$ZC_WORK/chars/verify.json`): bonesMatch, parentsOK, uvOrderOK, ≤ 4 influences for all four.

Face decals (`docs/zacchaeus/design/faces/`, 512 px, UV1): Zacchaeus smug, talk, sad, amazed, joy, laugh, sorry (new,
drawn with the Miracles face code); Jesus kind, talk, smile, laugh, firm, gentle, look_up (Real Miracles), sad; the
sellers' shared set hawk, talk, shock, wail, fluster.

Printed regions, Zacchaeus: skin, hair (hair + beard), robe, trim (hem band, cuffs, turban band and knot), sash (two
wraps, the hanging end, the pouch string), pouch, turban, slippers. The sheet check had no slivers left after the
trim bands were widened; the hands (4.5 px best cell) are the only small cells (as on every friend body).
