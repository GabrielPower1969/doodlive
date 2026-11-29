# Peter and Jesus — the nets, the water, the rooster and the fire (story pack)

Title: **彼得和耶稣 / Peter and Jesus**. Id `peter`, script prefix `pe`, env prefix `PE_`, set `shore`, line ids
`pe_01…pe_44`.

Source: Luke 5:1-11, Matthew 4:18, Matthew 14:22-33, Matthew 16:13-18, Luke 22:33-34, 54-62, Luke 24:6-7, 34,
John 21:1-19, 1 John 1:9 (public-domain text). Every line is our own child-friendly paraphrase with its verse; nothing
is quoted from any film or Bible translation. Audience 4-10.

**Copyright.** The owner watched a children's TV episode about Peter (Superbook S02E11) as inspiration for the choice
of subject only. Nothing is taken from it or from any other film: no character designs, no dialogue, no shots, no
music, and none of its modern frame characters. The Bible text is the only source of the story; the characters, set
and props are DoodLive's own existing designs (Real Miracles / The King Who Serves) and `docs/DESIGN-DIRECTION.md`;
words, staging and music are original.

One-sentence moral: **When we fall, Jesus catches us; when we get things wrong, He still loves us — His love is bigger
than our mistakes.**

## What the other packs already tell (so this one does not repeat it)

| Pack | Peter / Jesus beats already used | Here |
|---|---|---|
| Real Miracles | the roof, the calming of the storm (Jesus asleep), "who is this?" | the lake and the boat come back, but the night beat is **walking on the water**, a different miracle (Matt 14, not Mark 4); no sleeping, no "be still" |
| The King Who Serves | palm road, temple, foot washing, bread and cup | not used; Peter's promise "I will never leave You" and Jesus's rooster warning (Luke 22:33-34) are said by the rock instead of at the supper |
| He Is Risen! | empty tomb, race, Mary, Thomas, the fish in the locked room | not used; the cross and the resurrection are one bridging narrator sentence (`pe_34`); **John 21** (breakfast on the beach, "Do you love Me?") was not told there |

## Cast

| Id | Who | On the sheet | Voice |
|---|---|---|---|
| `jesus` | Jesus: calm, warm, a hidden smile; gentle even when Peter fails. **Same design as Real Miracles** | yes, centre | same voice as `miracles` / `lastsupper` |
| `peter` | Simon Peter: big, loud, brave, quick to promise, quick to fall, the one Jesus never gives up on. **Same design as Real Miracles** | yes, right | same voice as `miracles` / `lastsupper` |
| `andrew` | Andrew, Peter's little brother: dry, calm, deadpan. **Same design as The King Who Serves** (fixed paint) | no | same voice as `lastsupper` |
| `john` | John: the youngest, quick, squeaky when scared, first to know Jesus on the beach. **Same design as The King Who Serves** (fixed paint) | no | same voice as `lastsupper` |
| `girl` | the servant girl in the courtyard (Luke 22:56): heard, not seen (she is one of the two figures at the fire) | no | new: bright, curious, not nasty |
| `narrator` | | | the family storyteller (same as every pack) |

The two bystanders at the courtyard fire are fixed-colour set figures (`shore/bystander1`, `shore/bystander2`), not
actors. The rooster is a set prop (`shore/rooster`, `shore/roosterCrow`) and is printed on the sheet.

## Beats (13 shots, 44 lines; 4:09 timed from the zh voices, en not voiced yet; target 3:45-4:15)

| Shot | Title zh / en | What happens | Verses |
|---|---|---|---|
| S01 | 打了一整夜 / Nothing all night | dawn orbit; Peter and Andrew wash their empty nets on the beach; "not one single fish!" / "not even a teeny tiny one" | Luke 5:1-2, 5; Matt 4:18 |
| S02 | 借你的船 / May I use your boat? | Jesus comes along the shore with a crowd (heard); "Simon, may I use your boat?" | Luke 5:1-3 |
| S03 | 再撒一次网 / One more time | in the boat: "go out into the deep water"; Peter: "we caught nothing... but if You say so" | Luke 5:4-5 |
| S04 | 好多好多鱼！/ So many fish! | the net pops up bulging with fish; "The net's breaking! John! James!" | Luke 5:6-7 |
| S05 | 得人如得鱼 / Fishing for people | Peter kneels: "go away from me, I'm not good enough"; Jesus: "Don't be afraid... you'll catch people"; they leave everything | Luke 5:8-11 |
| S06 | 水面上走来的人 / Someone on the water | night wind; Jesus walks on the water; John: "A g-g-ghost!"; "It's Me"; Peter: "tell me to come"; "Come!" | Matt 14:22-29 |
| S07 | 主啊，救我！/ Lord, save me! | Peter walks on the water, looks at the wind, sinks; "Lord, save me!"; Jesus lifts him: "why did you doubt?"; the wind stops | Matt 14:29-32 |
| S08 | 你是基督 / You are the Christ | by the big rock: "Who do people say I am?" / "Who do you say I am?" / "You are the Christ!" / "You are Peter, the Rock"; then Peter's big promise and Jesus's quiet rooster warning | Matt 16:13-18; Luke 22:33-34 |
| S09 | 我不认识他 / I don't know Him | night courtyard; Jesus taken away (one gentle sentence); Peter sits at the fire; the girl: "weren't you with Jesus?"; three times "I don't know Him!" | Luke 22:54-60 |
| S10 | 鸡叫了 / The rooster crowed | the rooster crows; Jesus turns and looks at Peter; Peter cries; one bridging sentence: the cross and the third day | Luke 22:60-62; 24:6-7, 34 |
| S11 | 海边的早餐 / Breakfast on the beach | dawn again, empty nets; "Throw your net on the right side!"; 153 fish; John: "It's the Lord!"; Peter splashes ashore; a fire with fish and bread; "Come and have breakfast!" | John 21:1-13 |
| S12 | 你爱我吗？/ Do you love Me? | three times "Do you love Me?" for three times "I don't know Him"; "Feed My sheep. Follow Me!" | John 21:15-19 |
| S13 | 爱比失败更大 / Love is bigger | the whole page in morning sun; moral | Matt 14:31; John 21:15-17; 1 John 1:9 |

The lines, acting notes and every beat are in `storyboard/story.py` (single source; do not copy lines elsewhere).
If the real voices run past 4:30, cut first: `pe_37` (153 fish count, keep the fire), `pe_22` (Andrew's answer), `pe_04`
(narrator crowd line), in that order.

## Child-friendly choices (do not undo)

- **The arrest is half a sentence** (`pe_27`: "men took Jesus away"); no soldiers, no trial, no blows, nothing on
  screen. **The cross is half a sentence** (`pe_34`), followed at once by "on the third day He came back to life".
- **The denial is sad, not scary.** The courtyard people are curious, not threatening; Peter sits by a warm fire; his
  "no" is panicky, not cruel. Peter's tears last two short lines and the story turns to the beach.
- **Sinking is a few seconds**: Peter splashes up to his chest, cries "Lord, save me!", Jesus lifts him at once. Nobody
  goes under.
- **"A g-g-ghost!" is a joke** (John's squeak), answered at once by "It's Me. Don't be afraid."
- **The three questions are explained** in one narrator line (`pe_41`) so a four-year-old sees why Jesus asks three
  times: it is forgiveness, not a test.
- The moral is about coming back after a mistake, said so a child can use it the same day.

## Writing rules (same as Ruth / Daniel / Jonah / Miracles)

Said aloud to a child; people talk to each other, the narrator bridges; one light moment per act (Andrew's "teeny tiny
one", "The net's breaking!", "A g-g-ghost!", "I'm walking on water!", "153 big fish"); every line keeps its verse
reference.
