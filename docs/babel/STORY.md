# The Tower of Babel — one language, a proud tower and a lot of mixed-up words (story pack)

Title: **巴别塔 / The Tower of Babel** (theme verse Psalm 127:1, "unless the Lord builds the house…"; the moral line also
leans on 1 Peter 5:5, "God gives grace to the humble"). Id `babel`, script prefix `bb`, env prefix `BB_`, set `shinar`,
line ids `bb_01…bb_39`.

Source: Genesis 11:1-9 (public-domain text). Every line is our own child-friendly paraphrase with its verse; nothing is
quoted from any film or Bible translation. Audience 4-10, written first for a four-year-old. The owner watched the CBN
*Superbook* episode S03E02 "Tower of Babel" as inspiration; **nothing is taken from it or from any other film**: no
character designs, no dialogue, no shots, no music, and none of its modern frame characters (Chris, Joy, Gizmo …). The
Bible text is the source; the characters are DoodLive's own friend bodies (the Saul pack's builds, re-costumed), the
set is new, the words are ours.

One-sentence moral: **We don't build to make our own name great; we build for God, and God loves a humble heart.**

## Cast

| Id | Who | On the sheet | Voice |
|---|---|---|---|
| `boss` | the chief builder: young, clever, a born showman, proud of his big plan; comic, never mean; at the end he kneels and says God is the greatest | yes, centre | young bright tenor, bossy then humble |
| `brick` | the old brickmaker: small, round, kind, a little timid; asks "shouldn't we ask God first?" and tells the child God understands every language | yes, left | old, soft, gentle |
| `strong` | Big Strong: a big, jolly builder who laughs at everything (Spanish at the muddle) | yes, right | big warm baritone |
| `mixer` | the tar mixer: cheerful, sing-song, offers the wrong thing (Japanese) | no (fixed paint) | light, nasal, cheerful |
| `lanky` | a very tall, thin builder, nervous (French) | no (fixed paint) | thin and high |
| `stocky` | a very short, round builder who grumbles about heavy bricks (German) | no (fixed paint) | round and gruff |
| `god` | **voice only**, never a body: a soft golden light comes down on the top of the tower (`lord_descends`) | no | the God voice of Jonah (`cast_jonah.json`) |
| `narrator` | | | the family storyteller (same as every pack) |

Names: the Bible names none of the builders; ours are roles, not names (工头, 老砖匠, 大力, 拌沥青的, 高个子, 矮胖子).
Nimrod is not in Genesis 11 and is left out.

## Beats (12 shots, estimate 3:55 by `build_timeline.py`; target 3:45-4:15)

| Shot | Title zh / en | What happens | Verses |
|---|---|---|---|
| S01 | 一样的话 / One language | everyone speaks one language; travellers walk in from the east onto a wide flat plain; "Let's live right here!" | Gen 11:1-2 |
| S02 | 做砖 / Making bricks | the old brickmaker: mud into bricks, baked hard; the mixer: sticky tar to glue them; bricks for stone, tar for mortar | Gen 11:3 |
| S03 | 我们要出名 / A name for ourselves | on the brick platform the chief builder shows his plan: a city and a tower up to the sky, "then the whole world will know how great we are!"; the brickmaker's small "shouldn't we ask God first?"; "No need!" | Gen 11:4 |
| S04 | 越盖越高 / Higher and higher | Lanky and Stocky trot with bricks; tiers pop up; "my arms feel like noodles!" "Shh! Don't let the boss hear!" | Gen 11:3-4 |
| S05 | 骄傲的心 / A proud heart | a fourth tier and a scaffold; the chief struts: "Higher! Our name will be the greatest!"; they forgot all about God | Gen 11:4 |
| S06 | 上帝来看 / God comes down | a soft golden light on the tower top; God, calm and kind: "they build only for their own name… pride will hurt them; I will mix up their words" | Gen 11:5-7 |
| S07 | 听不懂了 / Mixed-up words | "Pass me a brick!" — answers in French, German, Japanese, Spanish, Portuguese; dizzy stars | Gen 11:7 |
| S08 | 乱成一团 / What a muddle | nobody understands anybody; the chief sits down hard, bewildered | Gen 11:7 |
| S09 | 停工了 / The work stops | the unfinished tower; "My tower… my great name…" | Gen 11:8 |
| S10 | 巴别 / Babel | the city is called Babel, "mixed up" | Gen 11:9 |
| S11 | 分散各地 / Scattered | goodbyes in five languages; they walk off in different directions | Gen 11:8-9 |
| S12 | 为上帝而建 / Building for God | the chief kneels: "God is the greatest of all"; the brickmaker: "God understands every language!"; everyone waves; moral | Gen 11:4-9; Ps 115:1; 127:1; Rev 7:9; 1 Pet 5:5 |

The lines, acting notes and every beat are in `storyboard/story.py` (single source; do not copy lines elsewhere).

## Child-friendly choices (do not undo)

- **God is not angry and nobody is punished on screen.** God's words (`bb_17`, `bb_18`) are a loving father's: pride
  would hurt them, so He mixes up their words. Genesis 11:6-7 ("nothing will be impossible for them… let us go down")
  is softened to that one idea.
- **The confusion is the comedy**: each builder answers in a different real language with a short, simple, friendly
  line (French, German, Japanese, Spanish, Portuguese — languages the app speaks). The subtitle shows the words and a
  bracketed gloss. Cantonese is being added to the app at the same time; a Cantonese builder line is an open option
  (the house TTS has no Cantonese voice; PLAN.md).
- **Our additions, marked "(our addition)" in story.py or explained here**: the old brickmaker's question "shouldn't we
  ask God first?" (`bb_09`, the humility voice), the grumbling "arms like noodles" (`bb_12`), the chief sitting down
  hard (S08), the chief's change of heart in S12 (`bb_37`) and the brickmaker's tie-in that God understands every
  language (`bb_38`, Revelation 7:9). Genesis says only that the people scattered; the reconciliation is ours.
- The tower is never knocked down (Genesis does not say it fell): the work simply stops and the tower stays unfinished.
- Scattering is gentle: friendly goodbyes, people walking off, no fear.

## Writing rules (same as every pack)

Said aloud to a child; people talk to each other, the narrator bridges; one light moment per act; every line keeps its
verse reference; interjections stay inside a phrase with words. No line is a bare interjection.
