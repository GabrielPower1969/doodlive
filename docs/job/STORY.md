# Job and the Whirlwind — Job's trouble and God's answer (story pack)

Title (proposal, owner confirms at Gate 1): **约伯与旋风 / Job and the Whirlwind** (the library's "X 与 Y" pattern:
约拿与大鱼, 但以理与狮子). Fallback: 约伯不放弃 / Job Never Gives Up. Id `job`, script prefix `jb`, env prefix `JB_`,
set `uz`, line ids `jb_01…jb_35`.

Source: Job 1-2; 4:7-8; 8:4-6; 11:2-6; 13:3; 16:2; 19:25; 23:3-10; 31:35; 38:1-41; 39:13-27; 40:15-18; 42:1-17; and
James 5:11 for the closing line (public-domain text). Every line is our own child-friendly paraphrase with its verse;
nothing is quoted from any film or Bible translation. Audience 4-10.

**Copyright.** The owner chose the subject after a children's TV episode (Superbook S02E08). A short reference viewing
lent only mood and costume logic (green countryside and a stone farmhouse, a man in a plain grey robe sitting among
ruins, a huge white storm cloud with light breaking through it); characters, words, shots, set and music are
original. Nothing of its dark heavenly-accuser figure or its modern frame characters is used. The episode is never
named in the play.

One-sentence moral: **Even when we don't understand, God is good, and we can trust Him.** (James 5:11: "the Lord is
full of compassion and mercy"; Job 23:10: "when he has tested me, I will come forth as gold.")

Quality bar "the David way" (owner, 2026-11-30; docs/LESSONS.md L51, L54): the whole page is ground, every person has
David's body (`pipeline/dg_build.py`), the back of every figure is one colour per region, dark hair and beards survive
the line eraser. Details in DESIGN.md.

## Cast

| Id | Who | On the sheet | Voice |
|---|---|---|---|
| `job` | Job of Uz (about 60): rich, kind, generous; loves God; sad but honest in trouble, humble and joyful at the end; a big grey beard; an old grey blanket over his shoulders while he is ill | yes, centre | new: warm, mellow baritone |
| `eliphaz` | the oldest friend: very tall and thin, a long white beard, a know-it-all who wags a long finger | yes, left | new: thin, reedy, pompous |
| `zophar` | the youngest friend: quick, loud, impatient, arms always moving | yes, right | new: high, quick, loud |
| `bildad` | the short, round friend: folds his arms and says "Hmph!" | yes, second row | new: low, gruff, grumbly |
| `god` | **voice only**, out of the whirlwind (the `whirl` set node and its light) | no | the library's God voice (`cast_jonah.json`, as in Exodus) |
| `narrator` | | | the shared storyteller |

Animals (herds, and God's creatures in S10) are set props, not actors. Speaking roles: 5 + narrator.

## Beats (12 shots, 35 lines, 4:24 by estimate)

| Shot | Title zh / en | What happens | Verses |
|---|---|---|---|
| S01 | 乌斯地的约伯 / Job of Uz | orbit over the farm; a good man who loves God, a big family, so many animals | Job 1:1-3 |
| S02 | 天上的谈话 / A talk in heaven | Job thanks God; God: "No one loves Me like Job"; Satan's challenge (narrated); God keeps watching over him | Job 1:3-12; 2:6 |
| S03 | 坏消息 / Bad news | the herds vanish one by one; a great wind blows the house down; "Job lost almost everything" | Job 1:13-19 |
| S04 | 约伯还赞美上帝 / Job still praises God | "Everything I had was a gift from God... The Lord gave, the Lord took away; I will still praise Him" | Job 1:20-22 |
| S05 | 又痒又痛 / Itchy and sore | Job falls ill and sits in the ashes; "can't we trust Him in hard times too?" | Job 2:7-10 |
| S06 | 三个朋友 / Three friends | Eliphaz, Bildad and Zophar come; "Is this Job?"; seven days and nights of kind silence | Job 2:11-13 |
| S07 | 朋友们说错了话 / The friends get it wrong | "You must have done something wrong!" "Hmph! Say sorry!" "You talk too much!"; Job: "I want to ask God why" | Job 4:7-8; 8:4-6; 11:2-6; 13:3; 16:2; 31:35 |
| S08 | 像金子一样 / Like gold | "I don't understand why, but God is alive; I'll shine like gold" | Job 19:25; 23:10 |
| S09 | 旋风中的声音 / A voice from the whirlwind | the whirlwind; the friends duck; God: "Where were you when I made the world?" | Job 38:1-7 |
| S10 | 星星、大海和动物 / Stars, sea and animals | the stars, the sea's limit, lions, horse, eagle, ostrich, hippo appear one by one | Job 38:8-11, 31-39; 39:13-27; 40:15-18 |
| S11 | 约伯明白了 / Job understands | "You are so great; I'm sorry; now I have seen You"; God sends the friends to Job; Job prays for them | Job 42:1-10 |
| S12 | 加倍的祝福 / Twice the blessing | Job is well; house and animals come back, twice as many; a big happy family; Job to the child | Job 42:10-13; James 5:11 |

Lines, acting, FX and cues: `storyboard/story.py` (single source); timing: `STORYBOARD.md` (generated).

## Why these choices

- **The animals carry the story.** The herds a child sees in S01 vanish in S03 and come back doubled in S12 (two of
  every group): loss and blessing are something to count, not something to fear. God's creatures in S10 fill the same
  empty fields, so God's answer literally fills the page.
- **God answers with wonder, not with reasons.** Children get the same answer Job got: look how great and kind God is
  (stars, sea, animals). The point is said plainly by Job in S11 and by Job to the child in S12.
- **The friends are funny, and they change.** Pompous, grumpy, impatient (each one line in S07), they duck from the
  whirlwind, ask Job to pray for them, and Bildad's last "Hmph... I mean, hooray!" closes their arc. Their seven quiet
  days are praised (2:13): sitting with a sad friend is kind.
- **Job prays for the friends who hurt him** (42:10): forgiveness comes right before the blessing.

## Child-friendly choices (and where the play simplifies Scripture)

- **The children's death is never shown or said** (1:18-19). The start says "a big family"; S03 shows the herds
  vanishing and the empty house falling in the wind (nobody is seen in it), and the narrator says Job "lost almost
  everything"; the end says God gave him "a big, happy family again" (42:13). *Gate 1 check.*
- **Satan** is named once by the narrator (jb_05), never seen or heard; a short grey dim is the only effect. God's limit
  (1:12; 2:6) is said as "He never stopped watching over him" (jb_06). *Gate 1 check.*
- **The sores** are a few red dots on the face decal and an old grey blanket; Job scratches his arms with his hands
  (no potsherd, 2:8), a comic "Ow, so itchy!".
- **Left out**: Job's wife (2:9-10; her "curse God and die" is not for this age, and Job's answer 2:10 is kept as his
  own line), the long speeches (3-37) apart from one line each, Elihu (32-37), Leviathan (41), the offerings of 1:5 and
  42:8. **Behemoth is told as the hippo** (a common reading of 40:15).
- **Job's own complaint** is kept gentle: "I just want to ask God why" (13:3; 31:35), and "you're no good at cheering
  me up" (16:2, "miserable comforters").

## Gate 1 — for the owner to decide

1. The title: 约伯与旋风 / Job and the Whirlwind, or 约伯不放弃 / Job Never Gives Up.
2. Job's children: "a big family" at the start, the house falling in S03 (implied loss only), "a big, happy family
   again" at the end. The softer alternative: no family at the start or end, and the house does not fall (only the
   herds vanish).
3. Satan: named once by the narrator (jb_05). Alternative: "Someone said to God..." or no heaven scene at all (S02
   would then end on God's line, about 15 s shorter).
