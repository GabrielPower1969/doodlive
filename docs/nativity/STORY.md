# The First Christmas — Jesus is born (story pack)

Title: **耶稣降生 / The First Christmas**. Id `nativity`, script prefix `nt`, env prefix `NT_`, set `stable`, line ids
`nt_01…nt_35`.

Source: Luke 1:26-38, 2:1-20; Matthew 1:18-25, 2:1-12 (public-domain text), plus Matthew 13:55 (Joseph the carpenter)
and John 3:16 (the closing line). Every line is our own child-friendly paraphrase with its verse; nothing is quoted from
any film or Bible translation. Audience 4-10. A reference viewing (Superbook S01E08) lent only mood and costume logic
(night-blue stable, warm firelight, earthy robes, a blue veil for Mary); characters, words, set and music are original.

Quality bar: "the David way" (docs/LESSONS.md L51, L54): the whole page is ground, the people have David's body
(`pipeline/dg_build.py`: one continuous skin with elbows, knees, tapering limbs and real hands), the back of every
figure is one colour per region, and dark hair / beards survive the line eraser.

## Cast

| Id | Who | On the sheet | Voice |
|---|---|---|---|
| `mary` | Mary of Nazareth, a young woman (≈ 16-18): gentle, brave, says yes to God | yes: blue veil, rose dress, brown hair | new: young, clear, gentle |
| `joseph` | Joseph the carpenter: steady, kind, protective; short dark beard | yes: brown robe, striped headcloth | new: warm low baritone |
| `shepherd` | a cheerful shepherd from the fields near Bethlehem, with a staff | yes: sheepskin vest, short tunic, headcloth, staff | new: hearty, smiling |
| `magus` | a wise man from the East with a golden gift box | yes: rich robe, crown-turban, gift box | new: low, dignified |
| `baby` | baby Jesus, wrapped in cloth, lying in the manger | yes (small): swaddling cloth, face | none (a coo SFX) |
| `gabriel` | the angel (the archangel of pack #0, rescaled to 0.40) | no: his own paint from the Gabriel sheet | the Gabriel pack's voice |
| `narrator` | | | the shared storyteller |

Set props (not actors): donkey, four sheep, the star, campfire, manger, the gift box.

## Beats (12 shots, about 3.9 minutes by estimate)

| Shot | Title zh / en | What happens | Verses |
|---|---|---|---|
| S01 | 拿撒勒的马利亚 / Mary of Nazareth | orbit over the page; Mary at her house | Lk 1:26-27 |
| S02 | 天使来了 / The angel comes | Gabriel greets Mary; "nothing is impossible with God"; Mary says yes | Lk 1:26-38 |
| S03 | 约瑟的梦 / Joseph's dream | night; the angel in Joseph's dream; Joseph will obey | Mt 1:18-24 |
| S04 | 去伯利恒 / Off to Bethlehem | the census; the long road to David's town | Lk 2:1-5 |
| S05 | 没有地方住 / No room | the inn is full; Joseph finds the stable | Lk 2:7 |
| S06 | 耶稣降生 / Jesus is born | the star; the baby wrapped in cloth in the manger; "Immanuel" | Lk 2:6-7; Mt 1:23, 25 |
| S07 | 野地里的牧羊人 / Shepherds in the field | a shepherd keeps watch by the fire | Lk 2:8 |
| S08 | 大喜的信息 / Good news of great joy | the angel's news; "Glory to God" | Lk 2:9-14 |
| S09 | 快去看看！ / Let's go and see! | the shepherd runs to the manger; Mary treasures it all | Lk 2:15-20 |
| S10 | 跟着星星走 / Following the star | later: a wise man follows the star | Mt 2:1-2, 9-10 |
| S11 | 献上礼物 / The gifts | he kneels and gives gold, frankincense and myrrh | Mt 2:10-11 |
| S12 | 最好的礼物 / The best gift | everyone at the manger; "Merry Christmas!" | Lk 2:10-11; Jn 3:16 |

Lines and acting notes: `storyboard/story.py` (single source).

## Child-friendly choices (and where the play simplifies Scripture)

- **Herod is left out** (Mt 2:3-8, 16-18): nothing frightening in a Christmas play for four-year-olds.
- **Joseph's worry** (Mt 1:19) is told as "he was worried and didn't know what to do", without the divorce.
- **The angel**: Luke names Gabriel only in Luke 1; in Joseph's dream and in the field the text says "an angel of the
  Lord". The play uses the same angel figure and the subtitle name "天使 / The angel" throughout; only the narrator
  names Gabriel, in S02.
- **One shepherd and one wise man stand for the group.** The narration keeps the plural ("some shepherds", "wise men");
  Scripture does not say how many wise men came.
- **The wise men came later, to a house** (Mt 2:11). The narration says "later" (后来); for one page the play shows them
  at the same manger, as most children's nativity plays do.
- 没药 is spoken mò yào (sayMap).
