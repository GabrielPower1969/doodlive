# Zacchaeus — design

Follows `docs/DESIGN-DIRECTION.md`. Nothing is taken from any film or TV episode (STORY.md "Copyright").

## 1. Characters

| Id | Design | Expressions (decals in `docs/zacchaeus/design/faces/`) |
|---|---|---|
| `jesus` | Real Miracles Jesus, unchanged (white tunic, brown mantle, sand sash, sandals) | kind, talk, smile, laugh, look_up, gentle |
| `zacchaeus` | **new**, printed (below) | smug, talk, sad, amazed, joy, laugh, sorry |
| `seller1` = the baker | The King Who Serves dove seller, unchanged (round, bald with a fringe, orange tunic, striped apron) | the seller set: hawk, talk, shock, wail, fluster |
| `seller2` = the farmer | The King Who Serves money changer body, **re-coloured** for this pack so he never reads as a second Zacchaeus: olive tunic, straw-coloured cap (the money changer's plum robe was too close to Zacchaeus's purple) | the seller set |

### Zacchaeus (new printed character)

- **Silhouette first:** the shortest adult in DoodLive (0.285 art units with the turban, 1.39 m; built k 0.76) and
  the widest for his height (bodyX 1.25, belly): a pear shape with a big round head (the friend head scale, so his face reads at phone size), short
  arms, small feet in pointed red slippers (rich, not sandals). Built: `pipeline/zc_characters.py build_zacchaeus`,
  20.2k triangles, verify: bones / parents / UV order OK, height error 0.4 %. Readable from the phone view as "the little round man".
- **Costume = money:** a long rich purple robe (#7A4FA0) to the ankles with a broad gold band at the hem and at both cuffs
  (#D9A93A, printed region `trim`, widened until the sheet check had no slivers); a wide red sash (#C2453A) with a fat brown money pouch on the right hip (#8A5A3B,
  prop bone `pouch`, jiggles: a spring bone); a small cream turban (#F1E3C4) with one gold band; short neat dark beard.
- **Face:** round cheeks, small eyes that go big (amazed / joy), a pointy little nose. Seven decals: smug (S01-S02),
  talk, sad (S02 alone), amazed (S03, S07), joy (S08, S09 — the "most beaming" face in the library), laugh, sorry
  (S10 apologising while smiling).
- **Printed regions:** skin, hair (beard + brows), robe, trim, sash, pouch, turban, slippers. Eight regions: enough
  to colour, few enough for small hands.

## 2. Set `jericho` (built: `pipeline/zc_jericho.py`, SET.md)

A warm, sunny street of Jericho on one page: Zacchaeus's two-storey house with a blue arched door at the left back
(feast table in its courtyard, hidden until S09), two sand houses and the city gate with two date palms at the back,
the paved street bending from the gate to the front left, the tax booth (table, gold coin box, scroll, coin stack,
striped awning on two side poles) at the front left, and the hero: the sycamore-fig.

**The sycamore-fig tree** (printed as its own drawing, right of Jesus on the sheet): a thick trunk (r 0.04) with a
root flare, a fork at h 0.19 (his shoulder height: he must hop, scrabble and pull himself up), three limbs and an
**open crown** (clumps behind, beside and high above the seat), figs as small dots. The sitting branch rises from the
fork and runs out flat over the street; its top at the seat is 0.365 (1.78 m: above Jesus's head, so Jesus looks
up; seated, Zacchaeus's head is at 0.49, nothing of the crown within reach of it). Climb empties in the GLB:
`tree/fork`, `tree/branch`, `tree/climbPath0..3`.

## 3. Light and FX per scene

Morning glow (S01), daylight (S02-S11), evening gold (S12). `golden_rays` on the tree when Jesus calls his name (S07),
`sparkle` on the coins given back (S10), `heart_glow` on Zacchaeus at the end (S12). No new FX class.

## 4. Music direction (MUSIC.md, to write)

A light plucked "counting" motif (pizzicato + marimba) for Zacchaeus's coins that comes back major and full when he
pays everyone back; the shared JESUS theme for Jesus's entrance and S11; a climbing scale for the tree; a hush (strings
pedal) for "He stopped"; a festive tambourine-and-flute finale. Gentle, never mocking.
