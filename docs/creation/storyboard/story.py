"""In the Beginning (起初：上帝创造世界) — the play, as beats relative to each other (docs/creation/CONTRACT.md §5).

`tools/story/build_timeline.py creation` turns this into assets/creation/timeline.json, placing every line by the real
voice durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's nodes and marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("field", "sky", "sea", "pond", "lions", "horse", "hippo" ...).

One page, the set `eden` (pipeline/cr_eden.py): the WHOLE A4 page is ground (CONTRACT §6.1: no white paper), a
meadow with grass tufts, stones and little flowers, a strip of sea along the back edge and a pond at the back left.
At the start the page lies under deep dark water (`deep`, shown), which draws back into the sea on day three. Hidden
until their day: `clouds` (2), `trees` and `flowers` (3), `sun`, `moon`, `stars` (4), `fish`, `birds`, `eagle` (5),
`lions`, `horse`, `sheep`, `oxen`, `camels`, `hippo` (6). The front of the page stays open for Adam and Eve.

Child-friendly (STORY.md): God is never shown as a person, only His voice and light (heaven rays, golden rays, a
glow). Adam and Eve wear simple garments from the start. The rib is told gently (a deep sleep, a glow, no wound).
The play stops before the fall: no serpent, no forbidden tree, no command of 2:16-17.

Staging rules (as Job / Nativity):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- Shots target an actor or a set node; `orbit` shots stay short. `field` is the centre of the play area (an empty),
  `sky` an empty high above the back of the page (sun, moon, stars, clouds).
- God is a voice only (`god`, the library's God voice): his presence is light.
Source: Genesis 1:1-2:3; 2:7-9, 15, 18-24 (public domain), in our own child-friendly words. Nothing is taken from any
film or children's series.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "creation"
CAST = ["adam", "eve"]
SET = "eden"

PARK = (0.80, 0.30)              # hidden actors wait here (beyond the page: the "all" camera skips them)
ADAM_FORM = (-0.06, -0.14)       # S08: Adam is formed here (sitting asleep on the grass, then he stands up)
ADAM_NAME = (-0.04, -0.06)       # S09: Adam names the animals (lions left, horse right, hippo back left)
ADAM_SLEEP = (-0.10, -0.12)      # S10: Adam's deep sleep
EVE_AT = (0.12, -0.10)           # S10: Eve appears here
ADAM_END, EVE_END = (-0.08, 0.02), (0.08, 0.02)   # S11: rest on day seven, then wave to the child

SKY_PROPS = ["clouds", "sun", "moon", "stars"]
LIFE_PROPS = ["trees", "flowers", "fish", "birds", "eagle"]
ANIMALS = ["lions", "horse", "oxen", "sheep", "camels", "hippo"]


def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "起初", "In the beginning", "orbit", "field", dist=1.00, height=0.44, yawDeg=20,
         desc="Darkness. The whole page lies under deep, still water; only a faint glow moves slowly over it."),
    music("deep_dark"),
    *hide_all_but(),
    prop("eden/deep", show=True),
    *[prop("eden/" + p, show=False) for p in SKY_PROPS + LIFE_PROPS + ANIMALS],
    fx("night", "stage", dur=21.5),        # until the light (S02): the film sky follows it (FilmBackdrop)
    fx("deep_glow", "field", dur=10.0, dt=4.0),
    sfx("waves_wash", dt=0.6),
    line("cr_01", "narrator", "很久很久以前，还什么都没有的时候，上帝创造了天和地。",
         "In the beginning, before there was anything at all, God made the heavens and the earth.",
         "Genesis 1:1", dir="storyteller opening, hushed and full of wonder", pre=1.0, post=0.3),
    line("cr_02", "narrator", "那时候，地上空空的，黑漆漆的，只有深深的水。上帝的灵在水面上运行。",
         "The earth was empty and dark, with deep water everywhere, and God's Spirit moved over it.",
         "Genesis 1:2", dir="slow and soft, a little mysterious but never scary", pre=0.3, post=0.5),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "第一天：光", "Day one: light", "fixed", "field", dist=0.95, height=0.42, yawDeg=-10,
         desc="God speaks, and light bursts over the water: golden rays from above, the dark melts into morning."),
    music("first_light"),
    line("cr_03", "god", "要有光！光啊，照亮这个世界吧！",
         "Let there be light! Shine, light, all over the world!",
         "Genesis 1:3", dir="warm, strong and joyful; a smile on 光 / 'light'", pre=0.6, post=0.2),
    fx("heaven_rays", "stage", dur=7.0, dt=-0.4), sfx("heaven_chime", dt=-0.4),
    fx("dawn_glow", "stage", dur=8.0, dt=0.2), sfx("sparkle_up", dt=0.3),
    line("cr_04", "narrator", "就有了光！上帝看光是好的，光是白天，黑暗是夜晚。这是第一天。",
         "And there was light! God saw it was good: light for day, dark for night. That was the first day.",
         "Genesis 1:3-5", dir="bright and amazed on 就有了光 / 'there was light', then a cosy counting tone",
         pre=0.9, post=0.4),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "第二天：天空", "Day two: the sky", "fixed", "sky", dist=1.00, height=0.30, yawDeg=0,
         desc="Soft white clouds puff into being high above the water; a wide blue sky opens over the sea."),
    music("sky_day"),
    line("cr_05", "god", "要有天空，把上面的水和下面的水分开！",
         "Let there be a sky, to split the waters above from the waters below!",
         "Genesis 1:6", dir="calm and big, like a father opening his arms wide", pre=0.5, post=0.2),
    prop("eden/clouds", show=True, grow=1.6, dt=-0.6), fx("cloud_drift", "sky", dur=8.0, dt=-0.4),
    fx("sea_wind", "stage", dur=5.0, dt=0.0), sfx("wind_gust", dt=0.0),
    line("cr_06", "narrator", "上帝造了高高的天空，上面飘着白云，下面是大海。这是第二天。",
         "So God made the wide sky, with clouds above and the sea below. That was the second day.",
         "Genesis 1:7-8", dir="light and airy, floating like the clouds", pre=0.8, post=0.5),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "第三天：花草树木", "Day three: land and plants", "orbit", "field", dist=0.95, height=0.40,
         yawDeg=-20,
         desc="The water rolls back into the sea and green land appears; grass, flowers and fruit trees spring up "
              "all over the page."),
    music("land_grows"),
    line("cr_07", "god", "天下的水要聚在一处，让旱地露出来！",
         "Waters under the sky, gather together, and let dry land appear!",
         "Genesis 1:9", dir="strong and clear, a gentle command", pre=0.4, post=0.2),
    prop("eden/deep", show=False, grow=2.6, dt=0.0), sfx("waves_wash", dt=0.0),
    fx("calm_wave", "sea", dur=3.0, dt=1.6),
    line("cr_08", "god", "地上要长出青草和花朵，还有结满果子的树！",
         "Land, grow green grass and flowers, and trees full of fruit!",
         "Genesis 1:11", dir="delighted, like planting a garden for someone you love", pre=2.4, post=0.2),
    prop("eden/trees", show=True, grow=1.4, dt=-0.4), fx("plant_grow", "field", dur=3.0, dt=-0.4),
    prop("eden/flowers", show=True, grow=1.0, dt=0.2), fx("petals", "stage", dur=5.0, dt=0.6),
    sfx("sparkle_up", dt=0.0), fx("butterflies", "field", dur=7.0, dt=1.0),
    line("cr_09", "narrator", "到处都绿了，开满了花。上帝看着是好的。这是第三天。",
         "Everything turned green and full of flowers. God saw that it was good. That was the third day.",
         "Genesis 1:12-13", dir="happy and fresh, a little bounce", pre=1.2, post=0.5),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "第四天：太阳、月亮和星星", "Day four: sun, moon and stars", "fixed", "sky", dist=1.05,
         height=0.30, yawDeg=10,
         desc="A big warm sun rises over the sea; then night falls and the moon and twinkling stars fill the sky."),
    music("sun_moon_stars"),
    line("cr_10", "god", "天上要有光体，分出白天和夜晚，定出日子和年份！",
         "Let there be lights in the sky, for day and night, for days and years!",
         "Genesis 1:14", dir="warm and wise, unhurried", pre=0.4, post=0.2),
    prop("eden/sun", show=True, grow=1.4, dt=-0.2), fx("golden_rays", "sky", dur=5.0, dt=0.2),
    sfx("sparkle_up", dt=0.0),
    fx("night", "stage", dur=9.0, dt=3.0),
    prop("eden/moon", show=True, grow=1.0, dt=3.6), prop("eden/stars", show=True, grow=1.4, dt=4.2),
    fx("sparkle", "sky", dur=5.0, dt=4.4), sfx("star_twinkle", dt=4.4),
    line("cr_11", "narrator", "上帝造了太阳管白天，月亮和星星管夜晚。这是第四天。",
         "God made the sun for the day, and the moon and stars for the night. That was the fourth day.",
         "Genesis 1:16-19", dir="cosy wonder, softer on the stars", pre=0.6, post=0.6),
    fx("dawn_glow", "stage", dur=5.0, dt=0.0),
    prop("eden/moon", show=False, grow=0.6, dt=0.4), prop("eden/stars", show=False, grow=0.8, dt=0.6),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "第五天：鱼和鸟", "Day five: fish and birds", "fixed", "field", dist=1.00, height=0.40, yawDeg=-5,
         desc="Fish leap and splash in the sea and the pond; doves circle in the air and an eagle lands on a rock."),
    music("fish_birds"),
    line("cr_12", "god", "水里要有许多游来游去的鱼，天上要有飞来飞去的鸟！",
         "Let the waters be full of swimming fish, and the sky full of flying birds!",
         "Genesis 1:20", dir="playful, a lively bounce", pre=0.6, post=0.2),
    prop("eden/fish", show=True, grow=0.8, dt=-0.2), fx("fish_splash", "sea", dur=2.0, dt=0.0),
    fx("bubbles", "pond", dur=4.0, dt=0.4), sfx("waves_wash", dt=0.0),
    prop("eden/birds", show=True, grow=0.8, dt=1.2), fx("doves_fly", "sky", dur=5.0, dt=1.2),
    sfx("birds_morning", dt=1.2),
    prop("eden/eagle", show=True, grow=0.6, dt=2.6), sfx("eagle_cry", dt=2.8),
    line("cr_13", "narrator", "大鱼小鱼在水里游，小鸟在天上唱歌。上帝赐福给它们。这是第五天。",
         "Big fish and little fish swam, and birds sang in the sky. God blessed them. That was the fifth day.",
         "Genesis 1:21-23", dir="sing-song and happy", pre=1.0, post=0.5),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "第六天：各种动物", "Day six: all the animals", "orbit", "field", dist=0.95, height=0.38,
         yawDeg=15,
         desc="One after another the animals pop up on the page: a lioness and her cubs, a horse, oxen, sheep, "
              "camels and a big hippo yawning in the pond."),
    music("animals_parade"),
    line("cr_14", "god", "地上要有各种各样的动物，有温顺的，也有野生的！",
         "Let the land be full of animals of every kind, gentle ones and wild ones!",
         "Genesis 1:24", dir="delighted, a smile in the voice", pre=0.4, post=0.2),
    prop("eden/lions", show=True, grow=0.6, dt=0.0), sfx("lion_purr", dt=0.2),
    prop("eden/horse", show=True, grow=0.6, dt=1.0), sfx("horse_neigh", dt=1.2),
    prop("eden/oxen", show=True, grow=0.6, dt=2.0), sfx("cow_moo", dt=2.2),
    prop("eden/sheep", show=True, grow=0.6, dt=2.8), sfx("sheep_baa", dt=3.0),
    prop("eden/camels", show=True, grow=0.6, dt=3.6), sfx("camel_grunt", dt=3.8),
    prop("eden/hippo", show=True, grow=0.8, dt=4.4), sfx("hippo_yawn", dt=4.8), fx("splash", "pond", dur=1.2, dt=4.4),
    line("cr_15", "narrator", "狮子、马、牛、羊、骆驼，还有大河马……都来了！上帝看着是好的。",
         "Lions and horses, oxen and sheep, camels, and a big hippo... here they all came! God saw that it was good.",
         "Genesis 1:25", dir="a happy counting bounce on the animals", pre=2.6, post=0.5),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "上帝造亚当", "God makes Adam", "fixed", "adam", dist=0.55, height=0.22, yawDeg=-15,
         desc="Golden light gathers on the grass in the middle of the page; a young man appears there, sitting "
              "asleep. A soft breath of light: he opens his eyes, stands up and looks around in wonder."),
    music("adam_breath"),
    act("adam", "sleep", to=ADAM_FORM, y=0.0, face="viewer", snap=True),
    line("cr_16", "god", "我们要照着我们的样子造人，让他们照管这整个世界。",
         "Let Us make people like Us, to take care of this whole world.",
         "Genesis 1:26", dir="gentle and full of love, slower; something very special is coming", pre=0.4,
         post=0.3),
    fx("golden_rays", "adam", dur=6.0, dt=-0.6), fx("sparkle", "adam", dur=3.0, dt=-0.2),
    prop("adam", show=True, grow=1.6, dt=0.0),
    line("cr_17", "narrator", "上帝用尘土造了一个人，向他吹了一口生命的气，他就活了！他叫亚当。",
         "God made a man from the dust and breathed life into him, and he came alive! His name was Adam.",
         "Genesis 2:7", dir="tender wonder, a little breath before 他就活了 / 'he came alive'", pre=1.4, post=0.2),
    sfx("breath_whoosh", dt=-1.6),
    act("adam", "wake", face="viewer", dt=0.0),
    line("cr_18", "adam", "哇，我活了！这一切好美啊！谢谢你，上帝！",
         "Wow, I'm alive! Everything is so beautiful! Thank You, God!",
         "Genesis 2:7", dir="a young man's first breath: amazed, joyful, grateful", pre=2.0, post=0.3),
    act("adam", "amazed", face="field", dt=-0.6),
    fx("butterflies", "adam", dur=6.0, dt=0.0),
    line("cr_19", "narrator", "上帝在伊甸造了一个美丽的园子，结满好吃的果子，让亚当住在里面，照顾它。",
         "God planted a beautiful garden in Eden, full of tasty fruit, and put Adam there to take care of it.",
         "Genesis 2:8-9, 15", dir="warm and cosy, a garden you want to live in", pre=0.4, post=0.5),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "亚当给动物起名", "Adam names the animals", "fixed", "adam", dist=0.70, height=0.26, yawDeg=10,
         desc="Adam walks among the animals and points at each one, laughing, giving it a name."),
    music("naming_game"),
    act("adam", "idle", to=ADAM_NAME, y=0.0, face="viewer", snap=True),
    line("cr_20", "narrator", "上帝把所有的动物都带到亚当面前，看他给它们起什么名字。",
         "God brought all the animals to Adam, to see what he would name them.",
         "Genesis 2:19", dir="playful, setting up a game", pre=0.4, post=0.2),
    act("adam", "point", face="lions", dt=0.0), sfx("lion_purr", dt=0.6),
    line("cr_21", "adam", "你叫狮子！你叫马！还有你，大嘴巴……你就叫河马吧！",
         "You're a lion! You're a horse! And you, big mouth... you'll be a hippo!",
         "Genesis 2:19-20", dir="bright and funny, a little giggle before 河马 / 'hippo'", pre=0.6, post=0.2),
    act("adam", "point", face="horse", dt=-3.4), sfx("horse_neigh", dt=-3.0),
    act("adam", "point", face="hippo", dt=-1.6), sfx("hippo_yawn", dt=-1.0),
    act("adam", "cheer", face="viewer", dt=0.2),
    line("cr_22", "narrator", "亚当给每一种动物都起了名字。可是，没有一个能做他的好帮手。",
         "Adam named every animal. But none of them was the right helper for him.",
         "Genesis 2:20", dir="cheerful, then softer and a little wistful on the last sentence", pre=0.6, post=0.4),
    act("adam", "idle", face="viewer", dt=-1.0),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "上帝造夏娃", "God makes Eve", "fixed", "field", dist=0.60, height=0.22, yawDeg=-10,
         desc="Adam sits down on the grass and falls fast asleep. A soft glow, and a young woman is there beside "
              "him. Adam wakes up, jumps to his feet and stares in delight; she smiles and waves."),
    music("eve_friend"),
    line("cr_23", "god", "那人独自一个不好。我要为他造一个合适的帮手。",
         "It is not good for the man to be alone. I will make a helper just right for him.",
         "Genesis 2:18", dir="kind and caring, like a father planning a surprise", pre=0.4, post=0.3),
    act("adam", "sleep", to=ADAM_SLEEP, y=0.0, face="viewer", snap=True),
    fx("zzz", "adam", dur=4.0, dt=0.4),
    line("cr_24", "narrator", "上帝让亚当沉沉地睡了，用他的一根肋骨造了一个女人，带她到亚当面前。",
         "God made Adam fall into a deep sleep, made a woman from one of his ribs, and brought her to him.",
         "Genesis 2:21-22", dir="soft and gentle, like a lullaby; no drama", pre=0.8, post=0.2),
    act("eve", "idle", to=EVE_AT, y=0.0, face="adam", snap=True, dt=-1.6),
    fx("golden_rays", "eve", dur=5.0, dt=-1.8), fx("sparkle", "eve", dur=3.0, dt=-1.4),
    prop("eve", show=True, grow=1.6, dt=-1.6),
    act("adam", "wake", face="eve", dt=0.2),
    line("cr_25", "adam", "哇！终于有一个像我的人了！她是我骨中的骨，肉中的肉！",
         "Wow! At last, someone just like me! Bone of my bones, and flesh of my flesh!",
         "Genesis 2:23", dir="overjoyed, laughing with delight", pre=2.0, post=0.3),
    act("adam", "amazed", face="eve", dt=-1.0),
    act("eve", "wave", face="adam", dt=0.0),
    line("cr_26", "eve", "你好，亚当！我们一起来照顾上帝的世界吧！",
         "Hello, Adam! Let's take care of God's world together!",
         "Genesis 1:28; 2:15", dir="a warm, bright young woman; friendly and glad", pre=0.3, post=0.3),
    act("eve", "talk", face="adam", dt=-2.6),
    fx("heart_glow", "stage", dur=4.0, dt=0.0),
    line("cr_27", "narrator", "她的名字叫夏娃。亚当和夏娃是世界上的第一个家。",
         "Her name was Eve. Adam and Eve were the very first family.",
         "Genesis 2:24; 3:20", dir="warm and happy", pre=0.3, post=0.5),
    act("eve", "idle", face="adam", dt=-1.0), act("adam", "idle", face="eve", dt=-1.0),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "第七天：一切都很好", "Day seven: very good", "orbit", "field", dist=0.95, height=0.36,
         yawDeg=-15,
         desc="The whole world shines: sun, sea, trees, flowers, fish, birds and animals. God blesses Adam and Eve. "
              "On the seventh day everything is quiet: Adam and Eve sit and rest on the grass in the warm light, "
              "then turn to the child and wave."),
    music("very_good_rest"),
    act("adam", "talk", to=ADAM_END, y=0.0, face="viewer", snap=True),
    act("eve", "idle", to=EVE_END, y=0.0, face="viewer", snap=True),
    act("adam", "idle", face="viewer", dt=0.0),
    fx("bless_glow", "stage", dur=6.0, dt=0.2),
    line("cr_28", "god", "我赐福给你们！要好好照顾鱼、鸟和所有的动物。",
         "I bless you both! Take good care of the fish, the birds and all the animals.",
         "Genesis 1:28", dir="warm, blessing like a smiling father", pre=0.6, post=0.3),
    act("adam", "cheer", face="viewer", dt=-0.4), act("eve", "cheer", face="viewer", dt=-0.4),
    fx("golden_rays", "stage", dur=5.0, dt=0.0), sfx("sparkle_up", dt=0.0),
    line("cr_29", "narrator", "上帝看着他所造的一切，都非常好！这是第六天。",
         "God looked at everything He had made, and it was very good! That was the sixth day.",
         "Genesis 1:31", dir="big joy on 非常好 / 'very good'", pre=0.4, post=0.4),
    act("adam", "sit", face="viewer", dt=0.0), act("eve", "sit", face="viewer", dt=0.2),
    fx("sunset_glow", "stage", dur=9.0, dt=0.4),
    line("cr_30", "narrator", "第七天，上帝的工作都做完了，他就安息了，还赐福这一天。",
         "On the seventh day God's work was done, so He rested, and He blessed that day.",
         "Genesis 2:1-3", dir="slow, peaceful and content, almost a whisper at the end", pre=1.4, post=0.6),
    act("adam", "idle", face="viewer", dt=0.0), act("eve", "idle", face="viewer", dt=0.2),
    line("cr_31", "adam", "小朋友，你看！天空、大海、花草和动物，都是上帝造的！",
         "Look! The sky, the sea, the flowers and the animals: God made them all!",
         "Genesis 1:31", dir="straight to the child, warm and proud", pre=1.0, post=0.2),
    act("adam", "talk", face="viewer", dt=-3.4),
    act("eve", "talk", face="viewer", dt=0.0),
    line("cr_32", "eve", "上帝也造了你！在他眼里，你也是非常好的！",
         "And God made you too! To Him, you are very good!",
         "Genesis 1:27, 31", dir="straight to the child, tender and glowing", pre=0.2, post=0.3),
    act("adam", "wave", face="viewer", dt=0.0), act("eve", "wave", face="viewer", dt=0.1),
    fx("heart_glow", "stage", dur=4.0, dt=0.0), fx("confetti", "stage", dur=4.0, dt=0.2),
    sfx("sparkle_up", dt=0.2),
    pause(1.6),
]
