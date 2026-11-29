# Peter and Jesus — design

Everything here follows `docs/DESIGN-DIRECTION.md` and reuses DoodLive's own existing designs. Nothing is taken from
any film or TV episode (STORY.md "Copyright").

## 1. Characters (all existing designs, unchanged)

| Id | Design | Expressions used here (decals in `docs/peter/design/faces/`) |
|---|---|---|
| `jesus` | Real Miracles Jesus (white tunic, brown mantle over one shoulder, sand sash, sandals); The King Who Serves prop bones | kind, talk, smile, laugh, sad, gentle, firm (+ look_up drawn, unused) |
| `peter` | Real Miracles Peter (big fisherman, blue head cloth, black beard, red tunic, cream vest, dark belt) | jolly, talk, laugh, amazed, shock, sheepish (+ proud, puzzled) |
| `andrew` | The King Who Serves Andrew (lanky, neat beard, yellow tunic, blue head band), fixed paint | happy, talk, laugh, amazed |
| `john` | The King Who Serves John (youngest, beardless, sky-blue tunic, white sash), fixed paint | happy, talk, laugh, amazed |

Decisions (2026-11-30, overnight, owner asleep; written down instead of asked):
- **Same design as Real Miracles / The King Who Serves**, at the owner's request. The owner's wishes for real-world
  scale and anatomical proportions were applied as far as they fit that rule: heights stay in proportion to a 1.75 m
  adult (CONTRACT §2: Jesus 1.73 m, Peter 1.85 m, Andrew 1.79 m, John 1.62 m), previews are lit key + fill (kit look),
  materials stay matte. The DoodLive head-to-body ratio was **not** changed: changing it would break the "same
  Jesus / same Peter" rule across four packs and every baked clip; if the owner wants a proportion pass, it has to be
  done once in `mi_characters.py` and rebuilt for every pack that uses these two.
- **UV = page position (invariant 1) unchanged**: Jesus and Peter are printed at the Miracles slots; their UVs follow
  this pack's sheet. Hidden props sample a printed region (RIG.md).
- **New expressions were not drawn.** Peter's crying uses `sheepish` (head down). A real `cry` face is the first
  improvement to make (open issue).

## 2. Set `shore`

Peter's home shore at Capernaum, the Real Miracles page reused (STORY: the house and the boat are his). New pieces:
a big round grey rock at the front left (printed, its own drawing), a plump white rooster with a red comb on the house's
right parapet (printed, its own drawing), a clay brazier with coals and a low stone seat in the yard (night, hidden),
two fixed-colour bystanders, a bulging net full of fish in the water, a heap of fish on the beach and a beach fire with
a ring of stones, crossed logs, two fish on a stick and a round loaf (all hidden until their scene).

## 3. Palette

The Miracles page colours (walls #E6CFA0, lake #4A9AD8, beach #CDBFA6, hull #8A5A3B, hills #8E86A8, fig #5E9A48) plus
rock #A39C92, rooster #F2E6CC, comb #D2402F, beak #E3A22A, tail #3E6E4E, clay #B5653A, net #E9DDBF, fish #8FA4B8.
New fixed pieces take named texels of printed regions (rock, boat sail / hull, house roof): they recolour with the
child's colouring.

## 4. Light and FX per scene

Dawn glow (S01, S11), daylight (S02-S05, S08, S12-S13), night + sea wind + spray (S06-S07), night + brazier fire
(S09-S10), sparkle on "You are the Christ", heart glow on "Feed My sheep", golden rays at the end.

## 5. Music direction

See `MUSIC.md`: the shared JESUS theme, a new rocking NETS motif for the boat, a lone cello TEARS line after the
rooster answered by the flute at "Do you love Me?". Gentle, never scary; the courtyard is a quiet B-minor pedal.
