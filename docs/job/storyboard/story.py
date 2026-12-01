"""Job and the Whirlwind — the play, as beats relative to each other (docs/job/CONTRACT.md §5).

`tools/story/build_timeline.py job` turns this into assets/job/timeline.json, placing every line by the real voice
durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's nodes and marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("field", "house", "ruin", "ash", "whirl", "sheep",
"sea").

One page, the set `uz` (pipeline/jb_uz.py): the WHOLE A4 page is ground (CONTRACT §6.1: no white paper). Green
pasture and golden fields of the land of Uz, with a far strip of sea at the back edge. Job's big flat-roofed stone
farmhouse stands at the back centre (a heap of stones and beams, `ruin`, takes its place from S03 to S11). His herds
graze around the page: sheep at the right, oxen at the left, camels at the back left, donkeys at the back right.
At the front centre lies the grey ash heap with a few broken pots; the front of the page stays open for the
actors (the friends arrive along a path from the left). Hidden until their scenes: the whirlwind (`whirl`, a tall swirl of white cloud with a gold
light inside, back right), God's creatures (`lions`, `horse`, `eagle`, `ostrich`, `hippo`; S10), and the second herd
of each kind (`moreSheep`, `moreOxen`, `moreCamels`, `moreDonkeys`; S12: twice as much).

Child-friendly (STORY.md): no death on screen or in words: Job "lost almost everything"; the house falls in the wind
with nobody seen in it; Satan is named once by the narrator and never seen or heard; the sores are a few red dots and a
blanket; the friends are comic-grumpy, not cruel. Job's wife, Elihu and Leviathan are left out.

Staging rules (as Nativity / Zacchaeus):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- Shots target an actor or a set node; `orbit` shots stay short (6 deg/s). `field` is the centre of the play area (an empty).
- God is a voice only (`god`, the same voice as the Jonah pack): his presence is the whirlwind and its light.
Source: Job 1-2, 4:7-8, 8:4-6, 11:2-6, 13:3, 16:2, 19:25, 23:3-10, 38-39, 40:15-18, 42:1-17, James 5:11 (public
domain), in our own child-friendly words. Nothing is taken from any film.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "job"
CAST = ["job", "eliphaz", "bildad", "zophar"]
SET = "uz"

PARK = (0.80, 0.30)              # hidden actors wait here (beyond the page: the "all" camera skips them)
JOB_FARM = (0.20, -0.24)         # S01-S03: Job in the pasture, near his sheep (herd `sheep` around (0.38, -0.40))
JOB_KNEEL = (0.04, -0.08)        # S04, S11: Job kneels in front of the ash heap (clear of it facing either way)
ASH = (0.02, -0.22)              # the ash heap's centre (set node `ash`); Job sits on it at y ASH_Y
ASH_Y = 0.02
# the friends round the ash heap (sitting S06, standing S07-S08)
SIT_E, SIT_B, SIT_Z = (-0.22, -0.16), (-0.12, -0.02), (0.25, -0.15)
STAND_E, STAND_B, STAND_Z = (-0.21, -0.12), (-0.11, 0.01), (0.24, -0.10)
ARR_E, ARR_B = (-0.58, -0.02), (-0.58, 0.10)   # Eliphaz and Bildad arrive along the path from the left ...
ARR_Z = (0.58, -0.06)                          # ... Zophar from the right (a path from the left crossed Job)
# S09-S10 the friends duck and peek where they stand (no running: every path across the page crossed Job or the
# ash heap); S11 they stand up at the same marks, heads down, and kneel there (0.17-0.22 from Job at JOB_KNEEL)
# finale row (S12)
END_E, END_B, END_J, END_Z = (-0.32, 0.03), (-0.17, 0.08), (0.02, 0.02), (0.18, 0.06)


def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


HERDS = ["oxen", "sheep", "camels", "donkeys"]
CREATURES = ["lions", "horse", "eagle", "ostrich", "hippo"]

SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "乌斯地的约伯", "Job of Uz", "orbit", "field", dist=0.95, height=0.42, yawDeg=20,
         desc="Morning orbit over the page: green pasture and golden fields, a big stone farmhouse, sheep, oxen, "
              "camels and donkeys everywhere, a glint of sea far away. A kind man with a big grey beard walks among "
              "his sheep."),
    music("uz_morning"),
    *hide_all_but("job"),
    act("job", "walk", to=(JOB_FARM[0] - 0.08, JOB_FARM[1] + 0.06), y=0.0, face="sheep", snap=True),
    act("job", "walk", to=JOB_FARM, face="sheep", dt=0.4),
    prop("job/blanket", show=False), prop("uz/ruin", show=False), prop("uz/whirl", show=False),
    *[prop("uz/" + c, show=False) for c in CREATURES],
    *[prop("uz/more" + h.capitalize(), show=False) for h in HERDS],
    fx("dawn_glow", "stage", dur=9.0),
    sfx("sheep_baa", dt=1.0), sfx("birds_morning"),
    line("jb_01", "narrator", "很久很久以前，在一个叫乌斯的地方，住着一个好人，他的名字叫约伯。",
         "Long, long ago, in a land called Uz, there lived a good man named Job.",
         "Job 1:1", dir="storyteller opening, warm and cosy", pre=0.4, post=0.2),
    line("jb_02", "narrator", "约伯爱上帝，对谁都很好。他有一个大家庭，还有好多好多的羊、牛、骆驼和驴。",
         "Job loved God and was kind to all. He had a big family and lots of sheep, oxen, camels and donkeys.",
         "Job 1:1-3", dir="bright and generous; a counting bounce on the animals", pre=0.2, post=0.3),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "天上的谈话", "A talk in heaven", "fixed", "job", dist=0.60, height=0.34, yawDeg=-15,
         desc="Job lifts his hands to the sky, smiling. Soft golden rays fall from above while God speaks; for a "
              "moment the light dims grey; then a warm ray rests on Job, who does not know anything about it."),
    music("heaven_talk"),
    act("job", "praise", face="viewer"),
    sfx("sheep_baa", dt=0.4),
    line("jb_03", "job", "小羊们，早上好！上帝给了我们这么多好东西。谢谢你，上帝！",
         "Good morning, little lambs! God has given us so many good things. Thank You, God!",
         "Job 1:3-5", dir="a big kind grandfatherly smile; the thank-you is heartfelt", pre=0.2, post=0.3),
    fx("heaven_rays", "stage", dur=6.0, dt=-0.2), sfx("heaven_chime", dt=-0.2),
    act("job", "idle", face="sheep", dt=0.2),
    line("jb_04", "god", "你看见我的仆人约伯了吗？地上没有人像他那样爱我！",
         "Have you seen My servant Job? No one on earth loves Me the way he does!",
         "Job 1:8", dir="warm, calm, proud of Job like a loving father", pre=0.4, post=0.3),
    fx("tension_dim", "stage", dur=6.0, dt=0.2),
    line("jb_05", "narrator", "可是撒但说：“约伯爱你，只是因为你给了他好东西。拿走了，他就不爱你了！”",
         "But Satan said, \"Job only loves You for the good things. Take them away, and he'll stop!\"",
         "Job 1:9-11", dir="the narrator reports it plainly, a little sly on the quote; never spooky", pre=0.4,
         post=0.3),
    fx("golden_rays", "job", dur=5.0, dt=-0.2),
    line("jb_06", "narrator", "上帝知道约伯的心。他让约伯受考验，可是一直看顾着他。",
         "God knew Job's heart. He let Job be tested, but He kept watching over him.",
         "Job 1:12; 2:6", dir="reassuring and gentle; a soft smile on 一直看顾着他 / 'never stopped watching'",
         pre=0.3, post=0.4),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "坏消息", "Bad news", "fixed", "field", dist=0.88, height=0.38, yawDeg=0,
         desc="A wide view of the farm under a darkening sky. One group of animals after another vanishes in a puff "
              "of dust: the oxen, the sheep, the camels, the donkeys. A great wind rolls across the page and the "
              "farmhouse tumbles into a heap of stones. Job stands in the empty field, hands on his head."),
    music("bad_news"),
    fx("tension_dim", "stage", dur=22.0),
    act("job", "worried", face="field", dt=0.2),
    fx("dust_road", "uz/oxen", dur=3.0, dt=0.8), prop("uz/oxen", show=False, grow=0.6, dt=1.0),
    fx("dust_road", "uz/sheep", dur=3.0, dt=3.0), prop("uz/sheep", show=False, grow=0.6, dt=3.2),
    fx("dust_road", "uz/camels", dur=3.0, dt=5.2), prop("uz/camels", show=False, grow=0.6, dt=5.4),
    fx("dust_road", "uz/donkeys", dur=3.0, dt=7.0), prop("uz/donkeys", show=False, grow=0.6, dt=7.2),
    line("jb_07", "narrator", "有一天，坏消息一个接一个：牛没有了，羊没有了，骆驼和驴也都没有了……",
         "Then one day, bad news came again and again: the oxen, the sheep, the camels, the donkeys... all gone!",
         "Job 1:13-17", dir="slower, a sad hush; each 没有了 / 'gone' a little softer", pre=0.6, post=0.3),
    fx("wing_gust", "house", dur=1.4, dt=0.2), sfx("wind_gust", dt=0.2),
    prop("uz/house", show=False, grow=0.4, dt=1.0),
    prop("uz/ruin", show=True, grow=0.4, dt=1.1), fx("dust_puff", "ruin", dur=1.2, dt=1.2), sfx("house_crash", dt=1.1),
    line("jb_08", "narrator", "一阵大风把房子也吹倒了。就在一天里，约伯失去了几乎所有的东西。",
         "Then a great wind blew the house down. In just one day, Job lost almost everything.",
         "Job 1:18-19", dir="gentle and sad, slow on 几乎所有的东西 / 'almost everything'; not dramatic", pre=1.4,
         post=0.5),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "约伯还赞美上帝", "Job still praises God", "fixed", "job", dist=0.52, height=0.20, yawDeg=15,
         desc="Grey light. Job kneels in front of the fallen house, head bowed. Then he lifts his face and his hands "
              "to heaven; a soft glow surrounds him."),
    music("still_praise"),
    act("job", "kneel", to=JOB_KNEEL, y=0.0, face="viewer", snap=True),
    line("jb_09", "job", "我生下来的时候，什么都没有。我有的一切，都是上帝给的。",
         "When I was born, I had nothing. Everything I had was a gift from God.",
         "Job 1:21", dir="quiet, sad but steady; an old man thinking aloud", pre=0.6, post=0.3),
    act("job", "pray", face="viewer", dt=-0.4),
    fx("prayer_glow", "job", dur=6.0, dt=0.2),
    line("jb_10", "job", "上帝赏赐，上帝收回。我还是要赞美上帝！",
         "The Lord gave, and the Lord has taken away. I will still praise the Lord!",
         "Job 1:21", dir="slow, then rising: brave faith on 我还是要赞美 / 'I will still praise'", pre=0.6, post=0.4),
    line("jb_11", "narrator", "约伯虽然很伤心，可是他没有怪上帝。",
         "Job was very, very sad. But he did not blame God.",
         "Job 1:22", dir="tender and admiring", pre=0.2, post=0.4),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "又痒又痛", "Itchy and sore", "fixed", "job", dist=0.50, height=0.20, yawDeg=-20,
         desc="Job, now wrapped in an old grey blanket, sits on the ash heap among broken pots. A few red spots on "
              "his cheeks. He scratches his arms (comic, not gross), sighs, then looks up with a small brave smile."),
    music("itchy_ash"),
    prop("job/blanket", show=True),
    act("job", "sit", to=ASH, y=ASH_Y, face="viewer", snap=True),
    line("jb_12", "narrator", "后来，约伯又生病了，从头到脚长满了疮，又痒又痛。他只好坐在灰堆里。",
         "Then Job got sick, with itchy sores from head to toe. He sat down in a pile of ashes.",
         "Job 2:7-8", dir="sympathetic, a tiny comic wince on 又痒又痛 / 'itchy and sore'", pre=0.5, post=0.2),
    act("job", "scratch", face="viewer", dt=-1.2), sfx("scratch", dt=-1.0),
    line("jb_13", "job", "哎哟，好痒啊！可是，我们从上帝那里得到好事，难道就不能在难的时候相信他吗？",
         "Ow, so itchy! But if we take the good things from God, can't we trust Him in hard times too?",
         "Job 2:10", dir="a comic groan on 哎哟, then quiet and sincere: a real question, a brave little smile", pre=0.3,
         post=0.4),
    act("job", "sit", face="viewer", dt=-0.2),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "三个朋友", "Three friends", "fixed", "ash", dist=0.72, height=0.26, yawDeg=-25,
         desc="Three friends arrive, two from the left and one from the right: a tall thin old man with a long "
              "white beard, a short round man and a quick young man. They stop and stare, then sit down round Job in silence while "
              "night falls and the sky turns to dawn."),
    music("three_friends"),
    prop("eliphaz", show=True), prop("bildad", show=True), prop("zophar", show=True),
    act("eliphaz", "walk", to=ARR_E, y=0.0, face="job", snap=True),
    act("bildad", "walk", to=ARR_B, y=0.0, face="job", snap=True),
    act("zophar", "walk", to=ARR_Z, y=0.0, face="job", snap=True),
    act("eliphaz", "walk", to=(-0.30, -0.10), face="job", dt=0.3),
    act("bildad", "walk", to=(-0.24, 0.04), face="job", dt=0.6),
    act("zophar", "walk", to=(0.38, -0.10), face="job", dt=0.9),
    line("jb_14", "narrator", "约伯有三个朋友：以利法、比勒达和琐法。他们从很远的地方赶来安慰他。",
         "Job had three friends: Eliphaz, Bildad and Zophar. They came from far away to comfort him.",
         "Job 2:11", dir="lighter, introducing three funny uncles; a tiny beat between the names", pre=0.4, post=0.2),
    act("eliphaz", "shocked", face="job", dt=-0.3),
    line("jb_15", "eliphaz", "哎呀，这……这是约伯吗？我都认不出来了！",
         "Oh my! Is... is this Job? I hardly recognise him!",
         "Job 2:12", dir="a reedy old voice, genuinely shocked and sorry", pre=0.2, post=0.3),
    act("eliphaz", "walk", to=SIT_E, face="job", dt=0.0),
    act("bildad", "walk", to=SIT_B, face="job", dt=0.2),
    act("zophar", "walk", to=SIT_Z, face="job", dt=0.1),
    act("eliphaz", "sit", face="job", dt=1.6),
    act("bildad", "sit", face="job", dt=1.8),
    act("zophar", "sit", face="job", dt=1.4),
    fx("night", "stage", dur=5.0, dt=3.0),
    fx("dawn_glow", "stage", dur=6.0, dt=8.2),
    line("jb_16", "narrator", "他们陪约伯坐了七天七夜，一句话也没说。静静地陪着难过的朋友，真好。",
         "They sat with Job for seven days and nights, without a word. Staying close to a sad friend is kind.",
         "Job 2:13", dir="slow and soft, almost a whisper; warm on the last sentence", pre=1.2, post=0.4),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "朋友们说错了话", "The friends get it wrong", "fixed", "ash", dist=0.62, height=0.22, yawDeg=10,
         desc="The friends stand up round Job and lecture him one after another: the tall one wags a long finger, "
              "the round one folds his arms and puffs, the young one waves his arms. Job, sitting on the ash heap, "
              "throws up his hands."),
    music("wrong_words"),
    act("eliphaz", "idle", to=STAND_E, y=0.0, face="job", snap=True),
    act("bildad", "idle", to=STAND_B, y=0.0, face="job", snap=True),
    act("zophar", "idle", to=STAND_Z, y=0.0, face="job", snap=True),
    act("eliphaz", "wag_finger", face="job", dt=0.3),
    line("jb_17", "eliphaz", "约伯呀，好人是不会遇到坏事的。你一定是做错了什么！",
         "Job, good people don't get into trouble. You must have done something wrong!",
         "Job 4:7-8", dir="a pompous know-it-all, wagging a finger; comic, not cruel", pre=0.8, post=0.2),
    act("bildad", "arms_crossed", face="job", dt=-0.2),
    fx("steam_puff", "bildad", dur=1.4, dt=0.0),
    line("jb_18", "bildad", "哼！快向上帝认错，一切就都好了！",
         "Hmph! Just say sorry to God, and everything will be fine!",
         "Job 8:4-6", dir="a grumpy little 'Hmph!', then bossy; comic", pre=0.3, post=0.2),
    act("zophar", "rant", face="job", dt=-0.2),
    line("jb_19", "zophar", "约伯，你的话太多了！上帝知道你做了什么！",
         "Job, you talk too much! God knows what you did!",
         "Job 11:2-6", dir="quick, loud, impatient young man; comic", pre=0.2, post=0.3),
    act("job", "sit_talk", face="eliphaz", dt=-0.2),
    line("jb_20", "job", "我没有做坏事！你们真不会安慰人。我只想去问问上帝：为什么？",
         "I didn't do anything wrong! You're no good at cheering me up. I just want to ask God why!",
         "Job 13:3; 16:2; 31:35", dir="hurt and a bit cross, then longing; never shouting", pre=0.3, post=0.4),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "像金子一样", "Like gold", "fixed", "job", dist=0.48, height=0.20, yawDeg=-10,
         desc="The friends turn away, grumbling to each other. Job looks up at the sky; a golden light and sparkles "
              "gather round him."),
    music("like_gold"),
    act("eliphaz", "idle", face="bildad"), act("bildad", "idle", face="eliphaz"), act("zophar", "idle", face="eliphaz"),
    act("job", "sit_look_up", face="viewer", dt=0.2),
    fx("golden_rays", "job", dur=6.0, dt=2.0), fx("sparkle", "job", dur=4.0, dt=4.0),
    line("jb_21", "job", "我不明白为什么。可是我知道，上帝是活着的。考验过后，我会像金子一样发光！",
         "I don't understand why. But I know God is alive, and after this test, I'll shine like gold!",
         "Job 19:25; 23:10", dir="quiet wonder growing into hope; shining on 像金子一样 / 'like gold'", pre=0.5,
         post=0.5),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "旋风中的声音", "A voice from the whirlwind", "fixed", "field", dist=1.00, height=0.45, yawDeg=0,
         desc="The sky darkens and a huge swirl of white cloud with a gold light inside spins up behind the fallen "
              "house; wind streaks race across the page. The three friends drop into a crouch with their hands over "
              "their heads, then peek out between their fingers. Job slowly stands up and faces the whirlwind."),
    music("whirlwind"),
    fx("tension_dim", "stage", dur=5.0),
    prop("uz/whirl", show=True, grow=1.6, dt=0.3), sfx("whirl_roar", dt=0.3),
    fx("sea_wind", "stage", dur=8.0, dt=0.4), fx("wing_gust", "whirl", dur=1.4, dt=1.0),
    fx("heaven_rays", "whirl", dur=24.0, dt=1.6),
    act("eliphaz", "duck", face="whirl", dt=0.8),
    act("zophar", "duck", face="whirl", dt=1.0),
    act("bildad", "duck", face="whirl", dt=1.2),
    act("job", "stand_up", face="whirl", dt=1.2),
    line("jb_22", "narrator", "忽然，天黑了，刮起了一阵大旋风！上帝从旋风里对约伯说话了。",
         "Suddenly the sky went dark, and a great whirlwind came roaring! God spoke to Job from the whirlwind.",
         "Job 38:1", dir="big and exciting, then hushed with awe on 上帝 / 'God'", pre=0.8, post=0.3),
    act("job", "amazed", face="whirl", dt=-0.6),
    line("jb_23", "god", "约伯，我创造大地的时候，你在哪里呢？那时候，晨星一起歌唱，天使们都欢呼！",
         "Job, where were you when I made the world? The morning stars sang, and the angels shouted for joy!",
         "Job 38:4-7", dir="big, warm and full of wonder; strong but kind, never angry", pre=0.3, post=0.3),
    act("eliphaz", "peek", face="whirl", dt=-1.6),
    act("bildad", "peek", face="whirl", dt=-1.2),
    act("zophar", "peek", face="whirl", dt=-1.4),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "星星、大海和动物", "Stars, sea and animals", "fixed", "field", dist=1.05, height=0.46, yawDeg=-10,
         desc="Night falls and the sky fills with twinkling stars; far away the sea's waves roll in and stop at the "
              "shore. Then morning: one by one God's creatures appear on the page: a lioness with her cubs, a "
              "galloping horse, an eagle on a high rock, an ostrich running past, a big hippo yawning in the water. "
              "Job turns to look at each, amazed."),
    music("creation_tour"),
    fx("night", "stage", dur=11.0),
    fx("sparkle", "whirl", dur=6.0, dt=0.4), sfx("star_twinkle", dt=0.4),
    act("job", "amazed", face="whirl", dt=0.2),
    fx("wave_splash", "sea", dur=1.6, dt=5.2), fx("calm_wave", "sea", dur=3.0, dt=6.4), sfx("waves_wash", dt=5.2),
    line("jb_24", "god", "你能把星星一颗一颗领出来吗？是谁对大海说：“只能到这里，不能再往前”？",
         "Can you lead out the stars one by one? Who told the sea, \"This far, and no farther\"?",
         "Job 38:8-11, 31-32", dir="playful wonder, like a father showing his child the sky", pre=0.5, post=0.3),
    fx("dawn_glow", "stage", dur=10.0, dt=0.0),
    prop("uz/lions", show=True, grow=0.6, dt=0.6), sfx("lion_purr", dt=0.8),
    prop("uz/horse", show=True, grow=0.6, dt=3.0), sfx("horse_neigh", dt=3.2),
    prop("uz/eagle", show=True, grow=0.6, dt=5.0), sfx("eagle_cry", dt=5.2),
    line("jb_25", "god", "是谁喂饱小狮子？是谁让马有力气，教老鹰高高地飞？",
         "Who feeds the young lions? Who makes the horse strong, and teaches the eagle to soar?",
         "Job 38:39; 39:19, 27", dir="warm, a smile in each question", pre=0.4, post=0.3),
    act("job", "amazed", face="lions", dt=-4.0),
    act("job", "amazed", face="eagle", dt=-1.0),
    prop("uz/ostrich", show=True, grow=0.6, dt=0.2), sfx("ostrich_honk", dt=0.4),
    prop("uz/hippo", show=True, grow=0.8, dt=2.4), sfx("hippo_yawn", dt=2.8),
    line("jb_26", "god", "看那鸵鸟，跑得比马还快！看那河马，多么强壮！这些都是我造的。",
         "Look at the ostrich, faster than a horse! Look at the hippo, so strong! I made them all.",
         "Job 39:13-18; 40:15-18", dir="delighted, a chuckle on the ostrich; proud and gentle on the last sentence",
         pre=0.4, post=0.5),
    act("eliphaz", "peek", face="hippo", dt=-2.0),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "约伯明白了", "Job understands", "fixed", "job", dist=0.58, height=0.24, yawDeg=15,
         desc="Job kneels before the whirlwind with open hands; the three friends, upright again, stand beside "
              "him with their heads down. When God speaks to them they kneel too; Job prays for them with his hands lifted, and a warm glow spreads "
              "over all four. The whirlwind softens away and the animals fade."),
    music("job_understands"),
    act("job", "kneel", to=JOB_KNEEL, y=0.0, face="whirl", snap=True),
    act("eliphaz", "idle", to=STAND_E, y=0.0, face="whirl", snap=True),   # sheepish, heads down (faces.json)
    act("bildad", "idle", to=STAND_B, y=0.0, face="whirl", snap=True),
    act("zophar", "idle", to=STAND_Z, y=0.0, face="whirl", snap=True),
    fx("bless_glow", "whirl", dur=8.0, dt=0.2),
    line("jb_27", "job", "上帝啊，你真伟大，你什么都能做！我说了自己不明白的事，对不起！",
         "O God, You are so great, You can do anything! I spoke about things I didn't understand. I'm sorry!",
         "Job 42:2-3, 6", dir="humble and full of awe; a sincere sorry", pre=0.4, post=0.3),
    line("jb_28", "job", "以前我只是听别人说起你，现在我亲眼看见你了！",
         "Before, I had only heard about You. Now I have seen You with my own eyes!",
         "Job 42:5", dir="tears of joy in the voice; glowing", pre=0.3, post=0.4),
    line("jb_29", "god", "以利法、比勒达、琐法！你们说我的话不对。去请约伯为你们祷告吧！",
         "Eliphaz, Bildad, Zophar! You did not speak the truth about Me. Ask Job to pray for you!",
         "Job 42:7-8", dir="firm but kind, like a dad sorting out a quarrel", pre=0.4, post=0.3),
    act("eliphaz", "plead", face="job", dt=-0.6),
    act("bildad", "plead", face="job", dt=-0.4),
    act("zophar", "plead", face="job", dt=-0.5),
    line("jb_30", "eliphaz", "呃……约伯，你……能为我们祷告吗？",
         "Um... Job... would you please pray for us?",
         "Job 42:8", dir="sheepish and small, all the pompousness gone", pre=0.3, post=0.3),
    act("job", "pray", face="eliphaz", dt=-0.1),
    line("jb_31", "job", "当然可以！上帝啊，求你原谅我的朋友们。",
         "Of course! Dear God, please forgive my friends.",
         "Job 42:9-10", dir="warm, no grudge at all; a gentle prayer", pre=0.3, post=0.3),
    fx("heart_glow", "job", dur=5.0, dt=-0.6),
    prop("uz/whirl", show=False, grow=1.2, dt=0.2),
    *[prop("uz/" + c, show=False, grow=0.4, dt=0.3 + 0.2 * i) for i, c in enumerate(CREATURES)],
    pause(0.8),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "加倍的祝福", "Twice the blessing", "orbit", "field", dist=0.95, height=0.40, yawDeg=-15,
         desc="Bright morning. The blanket is gone and Job stands up well and strong. The farmhouse pops back up, "
              "bigger, and the animals come back, twice as many as before. The friends cheer (the round one too, "
              "after a 'Hmph'). Job turns to the child and smiles."),
    music("double_blessing"),
    prop("job/blanket", show=False),
    act("job", "cheer", to=END_J, y=0.0, face="viewer", snap=True),
    act("eliphaz", "idle", to=END_E, y=0.0, face="job", snap=True),
    act("bildad", "idle", to=END_B, y=0.0, face="job", snap=True),
    act("zophar", "idle", to=END_Z, y=0.0, face="job", snap=True),
    fx("golden_rays", "job", dur=4.0, dt=0.2), sfx("sparkle_up", dt=0.2),
    prop("uz/ruin", show=False, grow=0.4, dt=0.4), prop("uz/house", show=True, grow=0.8, dt=0.7),
    line("jb_32", "narrator", "约伯为朋友祷告以后，上帝让他好了起来，还加倍地赐福给他！",
         "After Job prayed for his friends, God made him well and gave him twice as much as before!",
         "Job 42:10", dir="joy bursting through; big on 加倍 / 'twice as much'", pre=0.6, post=0.2),
    *[ev for i, h in enumerate(HERDS) for ev in (
        prop("uz/" + h, show=True, grow=0.6, dt=0.3 + 1.6 * i),
        prop("uz/more" + h.capitalize(), show=True, grow=0.6, dt=0.9 + 1.6 * i))],
    sfx("cow_moo", dt=0.4), sfx("sheep_baa", dt=2.0), sfx("camel_grunt", dt=3.6), sfx("donkey_hee", dt=5.2),
    line("jb_33", "narrator", "羊、牛、骆驼和驴，都比以前多了一倍。上帝又给了他一个热热闹闹的大家庭。",
         "Twice as many sheep, oxen, camels and donkeys! And God gave him a big, happy family again.",
         "Job 42:12-13", dir="a happy counting bounce, warm on 大家庭 / 'big, happy family'", pre=0.3, post=0.3),
    act("bildad", "arms_crossed", face="job", dt=-0.4),
    line("jb_34", "bildad", "哼……我是说，太好啦！",
         "Hmph... I mean, hooray!",
         "Job 42:11", dir="starts grumpy out of habit, then bursts into a happy cheer", pre=0.2, post=0.2),
    act("bildad", "cheer", face="job", dt=-0.6),
    act("eliphaz", "cheer", face="job", dt=-0.5),
    act("zophar", "cheer", face="job", dt=-0.4),
    act("job", "talk", face="viewer", dt=0.0),
    fx("heart_glow", "job", dur=5.0, dt=0.4),
    line("jb_35", "job", "小朋友，就算遇到难过的事，也要相信上帝。他满有慈爱，一直爱着你！",
         "Even when sad things happen, keep trusting God. He is full of kindness, and He loves you always!",
         "James 5:11", dir="straight to the child: warm, wise, smiling grandfather", pre=0.3, post=0.3),
    act("job", "wave", face="viewer", dt=0.0),
    fx("confetti", "stage", dur=4.0, dt=0.2), sfx("crowd_cheer", dt=0.2),
    pause(1.5),
]
