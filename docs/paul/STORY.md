# Paul and the Big Storm — the shipwreck and the island of Malta (story pack)

Title (proposal, owner confirms at Gate 1): **保罗与大风暴 / Paul and the Big Storm** (the library's "X 与 Y" pattern:
约拿与大鱼, 但以理与狮子). Id `paul`, script prefix `pl`, env prefix `PL_`, set `malta`, line ids `pl_01…pl_38`.

Source: Acts 27:1-28:11, with Acts 23:11 (the promise "you will testify in Rome"), 25:11-12 (the appeal to the
emperor), 28:14-16 (arrival in Rome), 26:22 and 28:31 (Paul's bold preaching) and 14:15 (one answer, see below)
(public-domain text). Every line is our own child-friendly paraphrase with its verse; nothing is quoted from any film
or Bible translation. Audience 4-10.

**Copyright.** The owner chose the subject after a children's TV episode (Superbook S02E07). A short reference viewing
lent only mood and costume logic (a night-blue storm at sea, a moonlit bay with fires on the beach, a red-crested
Roman officer, an older Paul with a greying beard, a sunlit sickroom); characters, words, shots, set and music are
original, and none of the episode's modern frame characters appear. The episode is never named in the play.

One-sentence moral: **Take heart: God is with us in every storm, and He keeps His promises.** (Acts 27:25: "I have
faith in God that it will happen just as he told me.")

Quality bar "the David way" (owner, 2026-11-30; docs/LESSONS.md L51, L54): the whole page is ground, every person has
David's body (`pipeline/dg_build.py`), the back of every figure is one colour per region, dark hair and beards survive
the line eraser. Details in DESIGN.md.

## Cast

| Id | Who | On the sheet | Voice |
|---|---|---|---|
| `paul` | Paul, now an older man (about 55): kind, brave, calm in danger; the same deep-red robe and dark-blue cloak as young Saul in *Saul Sees the Light!*, a balding head and a grey-streaked dark beard | yes, centre | new: warm, mature baritone |
| `julius` | Julius, the Roman centurion who guards him (27:1, 3, 43): upright and fair; listens to the captain at first, then to Paul; saves everyone with his order | yes, left | new: deep, firm, calm officer |
| `skipper` | the ship's captain (27:11, "the pilot and the owner" as one man): round, boastful, cheerful; scared in the storm, glad at the end (subtitle 船长 / The captain) | yes, right | new: loud, brassy, comic |
| `publius` | Publius, the chief man of Malta (28:7), who also stands for the kind islanders (28:2-6): a generous, excitable host | yes, second row | new: bright, bubbly tenor |
| `elder` | Publius's father, sick in bed (28:8); healed, he sits up beaming | no (fixed paint) | none |
| `gabriel` | the angel of 27:23 (pack #0's archangel, rescaled to 0.40, as in *The First Christmas*); subtitle 天使 / The angel | no (its own paint) | the Gabriel pack's voice |
| `narrator` | | | the shared storyteller |

The 276 people on board are heard (`crowd_cheer`), not seen. Speaking roles: 5 + narrator.

## Beats (12 shots, 38 lines, 4:26 by estimate)

| Shot | Title zh / en | What happens | Verses |
|---|---|---|---|
| S01 | 去罗马的大船 / A ship to Rome | orbit over sea, ship and island; Paul the brave preacher is locked up and asks to see the emperor | Acts 26:22; 28:31; 25:11-12 |
| S02 | 保罗和百夫长 / Paul and the centurion | on board: Julius the kind officer; Paul tells God's promise "you will tell about Me in Rome" | Acts 27:1-3; 23:11 |
| S03 | 保罗的提醒 / Paul's warning | autumn at Crete; Paul warns, the captain laughs, Julius sides with the captain | Acts 27:7-12 |
| S04 | 大风暴 / The big storm | the wild wind; the sail comes down, the cargo goes overboard; no sun, no stars | Acts 27:13-20 |
| S05 | 夜里的天使 / An angel in the night | Paul prays at night; the angel: "Don't be afraid, everyone will be safe" | Acts 27:23-24 |
| S06 | 大家放心吧！ / Take heart! | Paul cheers everyone up: "It will happen just as He told me"; Julius will listen now | Acts 27:21-25 |
| S07 | 吃点东西吧 / Let's eat! | dawn of day 14; Paul gives thanks for bread; everyone eats; 276 people | Acts 27:33-37 |
| S08 | 搁浅了！ / Stuck on the sand! | a beach! Crunch on the sandbank; the stern breaks; Julius: swim or float on planks | Acts 27:39-44 |
| S09 | 一个也没有少 / Not one was lost | everyone wades ashore; "God kept His promise!"; Malta in the rain; a kind islander lights a fire | Acts 27:44; 28:1-2 |
| S10 | 火里的蛇 / A snake in the fire | sticks on the fire, a snake bites Paul's hand, he shakes it off; "Is he a god?" "No, God kept me safe" | Acts 28:3-6; 14:15 |
| S11 | 保罗的祷告 / Paul prays | Publius's father is sick; Paul prays and lays hands on him; he is healed, and many others | Acts 28:7-9 |
| S12 | 上帝说到做到 / God keeps His promises | three months later, on to Rome; Paul to the child: "God keeps His promises" | Acts 28:10-16; 27:24-25 |

Lines, acting, FX and cues: `storyboard/story.py` (single source); timing: `STORYBOARD.md` (generated).

## Why these choices

- **The promise frames the play.** God's promise of Rome (S02, 23:11) and the angel's promise of safety (S05, 27:24)
  are both kept on screen (S09 "not one was lost", S12 "Paul reached Rome"). Paul's "It will happen just as He told
  me" (27:25) is the line children should take home; the last line says it to them.
- **Julius has a small arc.** He trusts the captain over Paul (27:11), says he will listen now (our paraphrase of the
  turn in 27:31-32), and his order saves everyone (27:43-44). He is never harsh.
- **The captain is the comic voice.** His boast (27:11-12) turns into "Really? Not one of us?" and then the cheer of
  "Land!", so the storm stays exciting rather than frightening.
- **The page is a little map.** The ship never moves (one page = one set): Crete is the far coast behind it, Malta is
  the beach in front of it. The stern breaks away in S08 and a whole ship (the narration says "another ship", 28:11)
  stands in the bay again in S12.

## Child-friendly choices (and where the play simplifies Scripture)

- **Nothing about death.** Left out: the soldiers' plan to kill the prisoners (27:42), Paul's chains (28:20), and the
  sailors' escape in the lifeboat (27:30-32). Paul's warning says "we'll be in danger too" (27:10), not "lose our
  lives".
- **The storm is short and busy, not scary**: about 24 s of wind and rain with work to do (sail down, cargo over),
  then the angel's light. The night scene has the angel, not the dark.
- **The snake is small and brief.** It is on Paul's hand for under 5 s (Paul shakes it into the fire while Publius
  is still gasping), gone with a puff of smoke; no swelling, no harm (28:5-6).
- **"Is he a god?" gets an answer.** Acts 28 records no reply from Paul; the play gives him the answer he gave at
  Lystra (Acts 14:15: "we are only human, like you") so children are not left thinking Paul is a god. *Gate 1
  check.*
- **Publius stands for the islanders.** In Scripture the islanders light the fire and react to the snake (28:2-6) and
  Publius welcomes them afterwards (28:7); one friendly islander, Publius, does all of it.
- **The father's illness** is "a fever" only (28:8 also names dysentery).
- **The captain is one man** for "the pilot and the owner of the ship" (27:11).
- **Paul's age.** About 25 years after his conversion; drawn older than young Saul (balding, grey in the beard) but
  in the same red robe and blue cloak, so children who know *Saul Sees the Light!* recognise him. *Gate 1 check.*

## Gate 1 — for the owner to decide

1. The title: 保罗与大风暴 / Paul and the Big Storm (alternative: 勇敢的保罗 / Brave Paul).
2. Paul's look: the older Saul (same robe and cloak, balding, grey-streaked beard) or a fresh design.
3. The "Is he a god?" exchange (pl_32-pl_33) with Paul's answer taken from Acts 14:15; cutting it saves about 10 s and
   leaves the narrator's "he was perfectly fine".
