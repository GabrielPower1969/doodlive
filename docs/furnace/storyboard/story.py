"""Three Friends in the Fire — the play, as beats relative to each other (docs/furnace/CONTRACT.md §5).

`tools/story/build_timeline.py furnace` turns this into assets/furnace/timeline.json, placing every line by the real
voice durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's nodes and marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("field", "statue", "dais", "furnace", "door").

One page, the set `dura` (pipeline/fu_dura.py): the WHOLE A4 page is ground (no white paper): the sandy plain of Dura
outside Babylon, dry grass tufts and stones scattered over it. At the back a mud-brick Babylon wall with a blue gate;
back left the tall gold statue on a stepped plinth; back right the brick furnace (a tall back wall with a chimney, two
side walls stepping down to the front, open toward the viewer, a glowing floor and looping flames `flames`); front
left the king's dais with a throne. Palms at the sides. Hidden until their scenes: `crowd` (a row of small bowing
people, S02-S04), `blaze` (the furnace seven times hotter, S05-S08).

Child-friendly (STORY.md §0): the soldiers killed by the heat (3:22) are left out; no soldiers at all (the narrator says
the friends were put into the furnace; the three walk in at the door); the fire is bright and dramatic, never scary;
the king shouts once and then ends kind and amazed. The fourth man is God's angel (3:28): pack #0's archangel
(`gabriel`, rescaled 0.645 like nativity), not printed, silent; he walks with the friends in the fire.

Staging rules (as Nativity / Job):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- Shots target an actor or a set node; `orbit` shots stay short. `field` is the centre of the play area (an empty).
- Never face or aim at the set root `dura` (LESSONS L56): face named pieces.
Source: Daniel 3:1-30, Isaiah 43:2 for the closing line (public domain), in our own child-friendly words. Nothing is
taken from any film or series.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "furnace"
CAST = ["shadrach", "meshach", "abednego", "king", "gabriel"]
SET = "dura"

PARK = (0.80, 0.30)               # hidden actors wait here (beyond the page: the "all" camera skips them)
KING_DAIS = (-0.42, -0.30)        # the king stands on his dais (top y DAIS_Y), in front of the throne
DAIS_Y = 0.03
KING_WALK_IN = (-0.30, -0.12)     # S01: the king walks up to his dais from the front
# the friends on the plain, facing the king / the statue (S02-S05)
SH, ME, AB = (-0.12, -0.36), (0.00, -0.31), (0.12, -0.36)
# the door of the furnace (front opening z -0.62, x 0.10..0.34) and inside it (floor x 0.02..0.42, z -0.96..-0.66)
DOOR_SH, DOOR_ME, DOOR_AB = (0.14, -0.56), (0.22, -0.54), (0.30, -0.56)
IN_SH, IN_ME, IN_AB, IN_GA = (0.10, -0.80), (0.18, -0.74), (0.34, -0.78), (0.26, -0.88)
IN2_SH, IN2_ME, IN2_AB = (0.11, -0.88), (0.17, -0.82), (0.33, -0.86)    # S07: they walk about in the fire
KING_DOOR = (-0.06, -0.50)        # S07-S08: the king comes near the door of the furnace (3:26)
KING_LOOK = (-0.04, -0.42)        # S09: he steps up to look at them
OUT_SH, OUT_ME, OUT_AB = (0.12, -0.40), (0.22, -0.36), (0.32, -0.40)
# finale row (S10-S11)
END_SH, END_ME, END_AB, END_K = (-0.18, -0.14), (-0.05, -0.10), (0.08, -0.14), (0.24, -0.18)


def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


FRIENDS = ["shadrach", "meshach", "abednego"]

SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "巴比伦的金像", "The gold statue of Babylon", "orbit", "field", dist=1.00, height=0.46, yawDeg=-20,
         desc="Morning orbit over the sandy plain of Dura: the blue-gated mud-brick wall of Babylon at the back, "
              "palms, a brick furnace with a glowing mouth, and, shining on its plinth, a tall gold statue. The king "
              "in his red robe and gold crown strides up to his dais and spreads his arms, proud."),
    music("gold_statue"),
    *hide_all_but("king"),
    prop("dura/crowd", show=False), prop("dura/blaze", show=False),
    act("king", "walk", to=KING_WALK_IN, y=0.0, face="dais", snap=True),
    act("king", "walk", to=KING_DAIS, y=DAIS_Y, face="statue", dt=0.6),
    fx("dawn_glow", "stage", dur=8.0),
    fx("crown_sparkle", "statue", dur=4.0, dt=1.5), sfx("shine", dt=1.5),
    line("fu_01", "narrator", "很久以前，在巴比伦，有一位尼布甲尼撒王。他造了一个好高好高的金像，立在杜拉平原上。",
         "Long ago in Babylon lived King Nebuchadnezzar. He made a gold statue, very, very tall, and set it up "
         "on the plain of Dura.",
         "Daniel 3:1", dir="storyteller opening, warm; a little wonder on 好高好高 / 'very, very tall'", pre=0.6, post=0.3),
    act("king", "proud", face="viewer", dt=-0.4),
    line("fu_02", "king", "看！我的金像多么闪亮！大家都要来看！",
         "Look! My gold statue shines so bright! Everyone, come and see!",
         "Daniel 3:2", dir="a big, booming, show-off king; comic pride, not mean", pre=0.2, post=0.4),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "听到音乐就下拜", "When the music plays, bow!", "fixed", "king", dist=0.62, height=0.26, yawDeg=25,
         desc="The king on his dais points at the statue and gives his order. The three friends have come with the "
              "other officials and stand on the plain. Music bursts out (horns, harps, drums: floating notes); a "
              "row of small people pops up on the plain and bows to the statue."),
    music("the_order"),
    *[prop(f, show=True) for f in FRIENDS],
    act("shadrach", "idle", to=SH, y=0.0, face="king", snap=True),
    act("meshach", "idle", to=ME, y=0.0, face="king", snap=True),
    act("abednego", "idle", to=AB, y=0.0, face="king", snap=True),
    act("king", "talk", face="shadrach", dt=0.2),
    line("fu_03", "narrator", "国王把所有的官员都叫来，又下了一道命令。",
         "The king called all his officials together and gave an order.",
         "Daniel 3:2-4", dir="bright and brisk, setting up the scene", pre=0.3, post=0.2),
    act("king", "point", face="statue", dt=-0.2),
    line("fu_04", "king", "你们一听见号角、琴和各样乐器的声音，就要向金像下拜！不拜的，就要扔进烈火的窑里！",
         "When you hear the horn, the harp and all the music, bow down to my gold statue! Whoever won't bow goes "
         "into the blazing furnace!",
         "Daniel 3:4-6", dir="loud royal proclamation; grand, a bit pompous; stern on 烈火 / 'blazing' but not scary",
         pre=0.3, post=0.4),
    fx("trumpet_notes", "king", dur=5.0, dt=0.0), fx("music_notes", "statue", dur=7.0, dt=0.3), sfx("fanfare", dt=0.0),
    prop("dura/crowd", show=True, grow=0.6, dt=0.6),
    act("king", "proud", face="statue", dt=0.2),
    line("fu_05", "narrator", "音乐响起来了：嘀嘀嗒，叮叮咚，咚咚锵！大家都赶快跪下，向金像下拜。",
         "Then the music played: toot-toot, strum-strum, boom-boom! And everybody bowed down to the statue.",
         "Daniel 3:7", dir="playful musical sounds, then a hush on 下拜 / 'bowed down'", pre=1.4, post=0.4),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "三个人站着", "Three still standing", "fixed", "meshach", dist=0.56, height=0.22, yawDeg=-15,
         desc="Low view across the bowing crowd: three young men are still standing straight, side by side: one in "
              "blue with a red headband, one in green with a cream headcloth, one in orange with a yellow cap. They "
              "look at each other and shake their heads politely."),
    music("still_standing"),
    act("shadrach", "stand_firm", face="statue", dt=0.0),
    act("meshach", "stand_firm", face="statue", dt=0.2),
    act("abednego", "stand_firm", face="statue", dt=0.4),
    line("fu_06", "narrator", "可是，有三个年轻人还站得直直的。他们是沙得拉、米煞和亚伯尼歌。",
         "But three young men were still standing tall: Shadrach, Meshach and Abednego.",
         "Daniel 3:12", dir="quiet surprise, then proud of them; a tiny beat between the three names", pre=0.6,
         post=0.3),
    act("meshach", "point_up", face="viewer", dt=-0.2),
    line("fu_07", "meshach", "我们爱上帝，只敬拜他一位。",
         "We love God. We worship Him alone.",
         "Daniel 3:12, 18", dir="gentle, sure, a warm smile; not proud", pre=0.2, post=0.3),
    act("abednego", "shake_head", face="viewer", dt=-0.2),
    line("fu_08", "abednego", "就算别人都跪下，我们也不拜金像。",
         "Even if everyone else bows down, we won't bow to a statue.",
         "Daniel 3:12", dir="young, bright, brave; polite, not cheeky", pre=0.2, post=0.4),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "国王生气了", "The king gets angry", "fixed", "king", dist=0.60, height=0.24, yawDeg=20,
         desc="The music stops. The king on his dais stamps his foot; steam puffs from his crown (comic). He jabs a "
              "finger at the three friends, who stand calm."),
    music("king_angry"),
    act("shadrach", "idle", face="king"), act("meshach", "idle", face="king"), act("abednego", "idle", face="king"),
    act("king", "angry", face="meshach", dt=0.3),
    fx("anger_steam", "king", dur=4.0, dt=0.6), sfx("grumble", dt=0.6),
    line("fu_09", "narrator", "有人跑去告诉国王。国王气得脸都红了，像个熟透的大番茄！",
         "Someone ran to tell the king. The king got so cross, his face turned as red as a tomato!",
         "Daniel 3:8-13", dir="comic, a giggle on 大番茄 / 'tomato'", pre=0.4, post=0.3),
    act("king", "point", face="meshach", dt=-0.2),
    line("fu_10", "king", "沙得拉、米煞、亚伯尼歌！我再给你们一次机会。要是还不拜，谁能救你们脱离我的手？",
         "Shadrach, Meshach, Abednego! I'll give you one more chance. If you still won't bow, what god could save "
         "you from my hand?",
         "Daniel 3:13-15", dir="stern, loud, a proud challenge; never cruel", pre=0.3, post=0.4),
    prop("dura/crowd", show=False, grow=0.5, dt=0.2),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "就算他不救我们", "Even if He does not", "fixed", "meshach", dist=0.50, height=0.22, yawDeg=-25,
         desc="The three friends face the king together, calm and polite. Shadrach puts his hand on his heart, "
              "Meshach points up to heaven, Abednego shakes his head. A soft golden light gathers round them."),
    music("brave_answer"),
    act("king", "idle", face="meshach"),
    act("shadrach", "talk", face="king", dt=0.2),
    line("fu_11", "shadrach", "王啊，我们的上帝能救我们脱离烈火！",
         "O King, our God is able to save us from the fire!",
         "Daniel 3:16-17", dir="respectful, calm, full of faith", pre=0.4, post=0.2),
    act("meshach", "point_up", face="king", dt=-0.2),
    line("fu_12", "meshach", "他也会救我们脱离你的手。",
         "And He will rescue us from your hand.",
         "Daniel 3:17", dir="steady and warm", pre=0.2, post=0.2),
    act("abednego", "shake_head", face="king", dt=-0.2),
    fx("faith_glow", "meshach", dur=7.0, dt=0.0),
    line("fu_13", "abednego", "就算他不救我们，我们也绝不拜你的金像！",
         "But even if He does not, we will never bow down to your gold statue!",
         "Daniel 3:18", dir="the brave heart of the story: slow, clear, strong on 就算他不救 / 'even if He does not'",
         pre=0.3, post=0.3),
    act("shadrach", "stand_firm", face="king", dt=-0.2),
    act("meshach", "stand_firm", face="king", dt=-0.1),
    act("abednego", "stand_firm", face="king", dt=0.0),
    line("fu_14", "narrator", "他们说话很有礼貌，心里却非常非常勇敢。",
         "They spoke politely, and they were very, very brave.",
         "Daniel 3:16-18", dir="admiring, tender", pre=0.2, post=0.4),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "七倍的火", "Seven times hotter", "fixed", "furnace", dist=0.82, height=0.34, yawDeg=-30,
         desc="The king stamps and points at the furnace; the fire roars up, huge and bright orange, sparks "
              "flying. The three friends walk side by side to its glowing door, calm, and step inside."),
    music("seven_times"),
    act("king", "angry", face="furnace", dt=0.0),
    line("fu_15", "king", "把窑烧得比平常热七倍！",
         "Heat the furnace seven times hotter!",
         "Daniel 3:19", dir="a big royal bellow, comic-dramatic", pre=0.3, post=0.2),
    prop("dura/blaze", show=True, grow=1.2, dt=0.0), fx("kiln_fire", "furnace", dur=26.0, dt=0.0),
    sfx("fire_roar", dt=0.0), fx("sun_scorch", "furnace", dur=5.0, dt=0.4),
    act("shadrach", "walk", to=DOOR_SH, face="furnace", dt=1.2),
    act("meshach", "walk", to=DOOR_ME, face="furnace", dt=0.1),
    act("abednego", "walk", to=DOOR_AB, face="furnace", dt=0.1),
    line("fu_16", "narrator", "火呼呼地烧，又红又亮！三个朋友被绑起来，放进了火窑里。",
         "The fire roared, red and blazing! The three friends were tied up and put into the furnace.",
         "Daniel 3:20-21, 23", dir="dramatic and fast, then softer on 放进了火窑里 / 'put into the furnace'; "
                                  "never frightening", pre=1.4, post=0.2),
    act("shadrach", "walk", to=IN_SH, face="viewer", dt=0.0),
    act("meshach", "walk", to=IN_ME, face="viewer", dt=0.2),
    act("abednego", "walk", to=IN_AB, face="viewer", dt=0.4),
    pause(2.4),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "火里有四个人", "Four men in the fire", "fixed", "furnace", dist=0.66, height=0.28, yawDeg=10,
         desc="The king comes close to the furnace door and jumps back in surprise. Inside the fire the three "
              "friends walk about, unhurt, smiling, and a fourth figure in shining white with great wings walks "
              "with them, a gentle light all round him."),
    music("four_in_fire"),
    act("king", "walk", to=KING_DOOR, y=0.0, face="furnace", snap=True),
    prop("gabriel", show=True, grow=0.8, dt=0.4),
    act("gabriel", "idle", to=IN_GA, y=0.0, face="viewer", snap=True, dt=0.4),
    fx("angel_light", "gabriel", dur=20.0, dt=0.4), sfx("angel_chime", dt=0.4),
    act("shadrach", "walk", to=IN2_SH, face="gabriel", dt=0.2),
    act("meshach", "walk", to=IN2_ME, face="gabriel", dt=0.1),
    act("abednego", "walk", to=IN2_AB, face="gabriel", dt=0.1),
    act("king", "shocked", face="furnace", dt=0.4),
    line("fu_17", "narrator", "国王往火窑里一看，吓得跳了起来！",
         "The king looked into the furnace, and jumped up in surprise!",
         "Daniel 3:24", dir="sudden, comic surprise", pre=0.4, post=0.2),
    act("shadrach", "amazed", face="gabriel", dt=-0.6),
    act("meshach", "praise", face="gabriel", dt=-0.4),
    act("abednego", "amazed", face="gabriel", dt=-0.2),
    act("gabriel", "bless", face="viewer", dt=0.0),
    line("fu_18", "king", "我们不是把三个人绑着扔进去了吗？你们看！我看见四个人，在火里走来走去，一点也没受伤！",
         "Didn't we put three men in, tied up? Look! I see four men walking around in the fire, and they're not "
         "hurt at all!",
         "Daniel 3:24-25", dir="astonished, rubbing his eyes, voice cracking with surprise; comic", pre=0.3, post=0.3),
    line("fu_19", "king", "第四个人的样子，好像神的儿子！",
         "And the fourth one looks like a son of the gods!",
         "Daniel 3:25", dir="hushed awe, slow", pre=0.3, post=0.4),
    fx("heaven_rays", "gabriel", dur=6.0, dt=-0.2),
    line("fu_20", "narrator", "那是上帝派来的天使，在火里保护他们。",
         "It was God's angel, sent to keep them safe in the fire.",
         "Daniel 3:28", dir="warm and reassuring, a smile in the voice", pre=0.3, post=0.4),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "出来吧！", "Come out!", "fixed", "furnace", dist=0.78, height=0.30, yawDeg=-15,
         desc="The king calls at the door, waving them out. The three friends walk out of the fire, one by one. "
              "The angel smiles, lifts his wings and is gone in a shimmer; the great blaze sinks down."),
    music("come_out"),
    act("king", "call", face="furnace", dt=0.0),
    line("fu_21", "king", "至高上帝的仆人沙得拉、米煞、亚伯尼歌，出来吧！到这里来！",
         "Shadrach, Meshach and Abednego, servants of the Most High God, come out! Come here!",
         "Daniel 3:26", dir="calling loudly, but now eager and amazed, no anger left", pre=0.3, post=0.2),
    act("shadrach", "walk", to=OUT_SH, face="king", dt=0.2),
    act("meshach", "walk", to=OUT_ME, face="king", dt=0.6),
    act("abednego", "walk", to=OUT_AB, face="king", dt=0.6),
    act("king", "idle", face="meshach", dt=0.2),
    act("gabriel", "spread_wings", face="viewer", dt=0.6),
    fx("feather_fall", "gabriel", dur=2.5, dt=0.6),
    prop("gabriel", show=False, grow=0.8, dt=1.4), sfx("angel_chime", dt=1.4),
    prop("dura/blaze", show=False, grow=1.0, dt=0.2),
    line("fu_22", "narrator", "三个朋友从火里走了出来。天使微微一笑，就不见了。",
         "The three friends walked right out of the fire. The angel smiled... and was gone.",
         "Daniel 3:26", dir="calm, wondering; soft on the angel", pre=0.2, post=0.4),
    act("gabriel", "idle", to=PARK, y=0.0, snap=True, dt=0.0),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "一根头发也没烧焦", "Not one hair singed", "fixed", "meshach", dist=0.50, height=0.22, yawDeg=20,
         desc="Close on the three friends: the king leans in to look at their hair and sleeves. Abednego sniffs "
              "his sleeve, grins; Shadrach points up and laughs. Sparkles."),
    music("not_a_hair"),
    act("king", "walk", to=KING_LOOK, face="meshach", dt=0.0),
    act("shadrach", "idle", face="king"), act("meshach", "idle", face="king"),
    fx("sparkle", "meshach", dur=4.0, dt=0.6),
    line("fu_23", "narrator", "大家围过来一看：他们的头发一根也没烧焦，衣服也没烧坏，身上连一点烟味都没有！",
         "Everyone crowded round: not one hair was singed, their clothes weren't burnt, and they didn't even smell "
         "of smoke!",
         "Daniel 3:27", dir="counting the wonders one by one, delighted", pre=0.4, post=0.2),
    act("abednego", "sniff", face="viewer", dt=-1.0),
    line("fu_24", "abednego", "闻一闻……一点烟味也没有！",
         "Sniff, sniff... no smoky smell at all!",
         "Daniel 3:27", dir="comic sniffing, then a happy laugh", pre=0.2, post=0.2),
    act("shadrach", "point_up", face="viewer", dt=-0.2),
    line("fu_25", "shadrach", "上帝和我们一起在火里！",
         "God was with us in the fire!",
         "Daniel 3:25, 28", dir="joyful, sure, glowing", pre=0.2, post=0.4),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "国王赞美上帝", "The king praises God", "fixed", "king", dist=0.62, height=0.26, yawDeg=-20,
         desc="The king, humbled and amazed, lifts both hands to heaven; golden rays fall on the plain. The three "
              "friends smile at each other."),
    music("king_praises"),
    act("king", "praise", to=END_K, y=0.0, face="viewer", snap=True),
    act("shadrach", "idle", to=END_SH, y=0.0, face="king", snap=True),
    act("meshach", "idle", to=END_ME, y=0.0, face="king", snap=True),
    act("abednego", "idle", to=END_AB, y=0.0, face="king", snap=True),
    fx("golden_rays", "king", dur=6.0, dt=0.2),
    line("fu_26", "king", "沙得拉、米煞、亚伯尼歌的上帝真是伟大！他派天使救了信靠他的人。",
         "Praise the God of Shadrach, Meshach and Abednego! He sent His angel and saved the ones who trusted Him.",
         "Daniel 3:28", dir="warm, humble and amazed; the big voice now kind", pre=0.4, post=0.3),
    line("fu_27", "king", "没有别的神能这样救人！",
         "No other god can save like this!",
         "Daniel 3:29", dir="certain, joyful", pre=0.2, post=0.3),
    act("king", "cheer", face="shadrach", dt=-0.2),
    act("shadrach", "cheer", face="king", dt=0.0), act("meshach", "cheer", face="king", dt=0.1),
    act("abednego", "cheer", face="king", dt=0.2),
    fx("confetti", "stage", dur=4.0, dt=0.2), sfx("crowd_cheer", dt=0.2),
    line("fu_28", "narrator", "国王还让这三个朋友在巴比伦做了更大的官。",
         "And the king gave the three friends even more important jobs in Babylon.",
         "Daniel 3:30", dir="happy ending, bright", pre=0.6, post=0.4),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "勇敢地爱上帝", "Be brave, love God", "orbit", "meshach", dist=0.62, height=0.26, yawDeg=0,
         desc="The three friends turn to the child and wave; the king waves too. A warm glow, sparkles, and the "
              "furnace's small friendly flames dance at the back."),
    music("be_brave"),
    act("king", "wave", face="viewer", dt=0.0),
    act("abednego", "talk", face="viewer", dt=0.0),
    fx("heart_glow", "meshach", dur=6.0, dt=0.2),
    line("fu_29", "abednego", "小朋友，就算很难，也要勇敢地爱上帝。",
         "Friends, even when it's hard, be brave and keep loving God.",
         "Daniel 3:17-18", dir="straight to the child: warm, encouraging big brother", pre=0.3, post=0.2),
    act("shadrach", "talk", face="viewer", dt=-0.2),
    line("fu_30", "shadrach", "你走过火的时候，也不会被烧着，因为上帝一直和你在一起！",
         "When you walk through the fire, you won't be burned, because God is always with you!",
         "Isaiah 43:2; Daniel 3:25", dir="joyful promise, smiling", pre=0.2, post=0.3),
    act("shadrach", "wave", face="viewer", dt=0.0), act("meshach", "wave", face="viewer", dt=0.1),
    act("abednego", "wave", face="viewer", dt=0.2),
    fx("sparkle", "stage", dur=4.0, dt=0.2), sfx("sparkle_up", dt=0.2),
    pause(1.8),
]
