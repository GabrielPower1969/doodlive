"""The First Christmas (Jesus is born) — the play, as beats relative to each other (docs/nativity/CONTRACT.md §5).

`tools/story/build_timeline.py nativity` turns this into assets/nativity/timeline.json, placing every line by the
real voice durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's nodes and marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("shed", "manger", "house", "fire", "star", "inn"); NOT
"stable" (the set root sits at the page origin).

One page, the set `stable` (pipeline/nt_stable.py): the WHOLE A4 page is ground (CONTRACT §6.1: no white paper).
Bethlehem's stable stands in the middle at the back (an open lean-to: a back wall of stone, a short thatched roof over
the back half only, so nobody under it is hidden), the manger with hay in front of it, a donkey inside on the left,
the town of Bethlehem with the full inn behind it on the right. The road winds from Mary's little white house in
Nazareth (front right) to the stable. The shepherds' field with a campfire and four sheep is the front left.
The star hangs high above the stable (hidden until S06).

Staging rules (as Zacchaeus / Real Miracles):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- Shots target an actor or a set node; `orbit` shots stay short.
- The angel (gabriel, the archangel of pack #0, rescaled to 0.40) hovers at y 0.06-0.10 when he appears.
- The baby lies in the manger the whole time from S06 (base y = MANGER_Y, his own looping clips).
Source: Luke 1:26-38, 2:1-20; Matthew 1:18-25, 2:1-12 (public domain), in our own child-friendly words. Herod is left
out (child-friendly choice, STORY.md). Nothing is taken from any film.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "nativity"
CAST = ["gabriel", "mary", "joseph", "shepherd", "magus", "baby"]
SET = "stable"

PARK = (0.80, 0.30)              # hidden actors wait here (beyond the page: the "all" camera skips them)
MANGER = (0.02, -0.40)           # the manger's centre (set node `manger`); its hay bed top at MANGER_Y
MANGER_Y = 0.052                 # the baby's base height in the manger
BABY = (0.02, -0.405)            # the baby's mark (lies along x, face toward the viewer)

HOUSE_M = (0.30, 0.03)           # S01-S02: Mary in front of her house in Nazareth (house x 0.36..0.58, z -0.30..-0.10)
HOUSE_G = (0.12, 0.08)           # the angel lands here, facing Mary
BENCH_J = (0.47, 0.00)           # S03: Joseph asleep, sitting on the bench beside the house door
DREAM_G = (0.27, 0.12)           # the angel in Joseph's dream, hovering
ROAD_0 = (0.50, 0.15)            # S04: the road starts at the front right ...
ROAD_1 = (0.24, -0.04)           # ... bends past the field ...
ROAD_2 = (0.20, -0.22)           # ... and reaches the stable front (S05: they stop here, the inn behind them is full)
STABLE_M = (-0.125, -0.38)       # S06-S12: Mary kneels left of the manger, facing it
STABLE_J = (0.165, -0.43)        # Joseph stands right of the manger, facing it
FIRE_S = (-0.40, 0.06)           # S07-S08: the shepherd sits on the rock by the campfire (fire at (-0.31, 0.10))
FIELD_G = (-0.18, 0.12)          # the angel over the field
SHEP_K = (-0.17, -0.27)          # S09: the shepherd kneels in front left of the manger
MAGI_0 = (0.58, -0.70)           # S10: the wise man comes from behind the town (right back) ...
MAGI_1 = (0.32, -0.30)           # ... down the road ...
MAGI_K = (0.13, -0.28)           # S11: ... and kneels in front right of the manger with his gift


def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "拿撒勒的马利亚", "Mary of Nazareth", "orbit", "house", dist=0.95, height=0.40, yawDeg=20,
         desc="Morning orbit over the page: hills of Bethlehem with a little stable at the back, a field with sheep, "
              "a winding road, and at the front right a small white house. A young woman in a blue veil sweeps in "
              "front of it."),
    music("nazareth_morning"),
    *hide_all_but("mary"),
    act("mary", "idle", to=HOUSE_M, y=0.0, face="viewer", snap=True),
    prop("stable/star", show=False),
    fx("sunset_glow", "stage", dur=6.0),
    line("nt_01", "narrator", "很久很久以前，在一个叫拿撒勒的小城里，住着一个善良的姑娘，她的名字叫马利亚。",
         "Long, long ago, in a little town called Nazareth, there lived a kind young woman named Mary.",
         "Luke 1:26-27", dir="storyteller opening, warm and cosy, a Christmas-story smile", pre=0.4, post=0.2),
    line("nt_02", "narrator", "马利亚已经和一个木匠订了婚，他的名字叫约瑟。",
         "Mary was promised in marriage to a carpenter named Joseph.",
         "Luke 1:27; Matthew 13:55", dir="light and simple", pre=0.2, post=0.3),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "天使来了", "The angel comes", "fixed", "mary", dist=0.78, height=0.26, yawDeg=-35,
         desc="A column of light comes down beside Mary. The angel Gabriel stands in it, wings wide, and greets her. "
              "Mary steps back, hands to her chest; then she listens, and at the end bows her head and says yes."),
    music("annunciation"),
    prop("gabriel", show=True, grow=0.5),
    act("gabriel", "hover", to=HOUSE_G, y=0.06, face="mary", snap=True),
    fx("descend_light", "gabriel", dur=3.0),
    sfx("angel_shimmer"),
    line("nt_03", "narrator", "有一天，上帝派天使加百列去见马利亚。",
         "One day, God sent the angel Gabriel to visit Mary.",
         "Luke 1:26", dir="a little hush of wonder", pre=0.3, post=0.2),
    act("gabriel", "talk", face="mary", dt=-0.2),
    line("nt_04", "gabriel", "马利亚，你好！上帝很爱你，他和你在一起！",
         "Hello, Mary! God loves you very much, and He is with you!",
         "Luke 1:28", dir="warm, bright, gentle; a friendly greeting, never booming", pre=0.2, post=0.2),
    act("mary", "surprised", face="gabriel", dt=-0.4),
    line("nt_05", "mary", "啊！你……你是谁呀？",
         "Oh! Who... who are you?",
         "Luke 1:29", dir="startled young woman, soft and breathy, not screaming", pre=0.1, post=0.2),
    act("gabriel", "talk", face="mary", dt=-0.1),
    line("nt_06", "gabriel", "马利亚，不要怕！你要生一个男孩，给他起名叫耶稣。他是上帝的儿子！",
         "Don't be afraid, Mary! You will have a baby boy, and you will name Him Jesus. He is the Son of God!",
         "Luke 1:30-32, 35", dir="kind and reassuring, then joyful on 上帝的儿子 / 'the Son of God'", pre=0.2,
         post=0.3),
    act("mary", "talk", face="gabriel", dt=-0.2),
    line("nt_07", "mary", "可是……这怎么可能呢？",
         "But... how can that be?",
         "Luke 1:34", dir="puzzled, wondering, quiet", pre=0.2, post=0.2),
    act("gabriel", "talk", face="mary", dt=-0.1),
    line("nt_08", "gabriel", "因为在上帝，没有做不到的事！",
         "Because nothing is impossible with God!",
         "Luke 1:37", dir="a smile in the voice, confident and glad", pre=0.2, post=0.3),
    act("mary", "accept", face="gabriel", dt=-0.1),
    line("nt_09", "mary", "我愿意！我是上帝的使女，就照你说的成就吧。",
         "Yes, I will! I am the Lord's servant. Let it happen just as you said.",
         "Luke 1:38", dir="humble and brave, a gentle yes; calm joy", pre=0.3, post=0.4),
    act("gabriel", "fly_up", face="viewer", dt=0.0),
    fx("feather_fall", "gabriel", dur=2.5, dt=0.3),
    prop("gabriel", show=False, dt=2.6, grow=0.4),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "约瑟的梦", "Joseph's dream", "fixed", "joseph", dist=0.55, height=0.16, yawDeg=-30,
         desc="Night. Joseph, a bearded carpenter, sits asleep on the bench by the house, his head nodding. The angel "
              "glows above him in his dream. Joseph wakes up, stands and nods: he will do what God says."),
    music("dream"),
    fx("night", "stage", dur=14.0),
    prop("mary", show=False), act("mary", "idle", to=PARK, y=0.0, snap=True),
    prop("joseph", show=True),
    act("joseph", "sleep", to=BENCH_J, y=0.0, face="viewer", snap=True),
    line("nt_10", "narrator", "约瑟听说了这件事，心里很难过，不知道该怎么办。那天夜里，他做了一个梦。",
         "When Joseph heard the news, he was worried and didn't know what to do. That night, he had a dream.",
         "Matthew 1:18-20", dir="gentle, a little sad, slowing toward 做了一个梦 / 'had a dream'", pre=0.4, post=0.3),
    prop("gabriel", show=True, grow=0.6),
    act("gabriel", "hover", to=DREAM_G, y=0.10, face="joseph", snap=True),
    fx("bless_glow", "gabriel", dur=6.0),
    line("nt_11", "gabriel", "约瑟，不要怕！马利亚的孩子是从上帝来的。你要给他起名叫耶稣，因为他要救他的百姓。",
         "Joseph, don't be afraid! Mary's baby comes from God. Name Him Jesus, because He will save His people.",
         "Matthew 1:20-21", dir="soft dream voice, kind and certain", pre=0.2, post=0.3),
    prop("gabriel", show=False, grow=0.5),
    act("joseph", "wake", face="viewer", dt=0.1),
    line("nt_12", "joseph", "我听上帝的话！我要娶马利亚，好好照顾她和孩子。",
         "I will obey God! I'll marry Mary and take good care of her and the baby.",
         "Matthew 1:24", dir="warm grown man, steady and kind; waking up, then sure and glad", pre=0.9, post=0.4),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "去伯利恒", "Off to Bethlehem", "follow", "joseph", dist=0.70, height=0.22, yawDeg=-20,
         desc="Daylight. Joseph and Mary walk side by side along the winding road from Nazareth toward the stable "
              "and the little town on the hill."),
    music("journey"),
    act("gabriel", "idle", to=PARK, y=0.0, snap=True),
    prop("mary", show=True),
    act("mary", "idle", to=ROAD_0, y=0.0, face="shed", snap=True),
    act("joseph", "idle", to=(ROAD_0[0] + 0.07, ROAD_0[1] + 0.01), y=0.0, face="shed", snap=True),
    act("mary", "walk", to=ROAD_1, face="shed", dt=0.6),
    act("joseph", "walk", to=(ROAD_1[0] + 0.07, ROAD_1[1] + 0.02), face="shed", dt=0.1),
    line("nt_13", "narrator", "后来，罗马皇帝下了一道命令：每个人都要回自己的老家，登记名字。",
         "Later, the Roman emperor gave an order: everyone had to go back to their hometown to be counted.",
         "Luke 2:1-3", dir="clear storytelling, a touch of importance on 罗马皇帝 / 'the Roman emperor'",
         pre=0.3, post=0.2),
    act("mary", "walk", to=(ROAD_1[0] - 0.02, ROAD_1[1] - 0.10), face="shed"),
    act("joseph", "walk", to=(ROAD_1[0] + 0.05, ROAD_1[1] - 0.12), face="shed", dt=0.1),
    fx("dust_road", "joseph", dur=4.0),
    line("nt_14", "narrator", "约瑟是大卫王家族的人，就带着马利亚，走了很远很远的路，去大卫的城——伯利恒。",
         "Joseph was from King David's family, so he and Mary walked a long, long way to David's town, Bethlehem.",
         "Luke 2:4-5", dir="a travelling rhythm on 很远很远 / 'a long, long way'", pre=0.2, post=0.2),
    act("joseph", "talk", face="mary", dt=0.2),
    line("nt_15", "joseph", "马利亚，累了吧？快到了，伯利恒就在前面！",
         "Are you tired, Mary? We're almost there. Bethlehem is just ahead!",
         "Luke 2:4-5", dir="caring husband, warm and encouraging", pre=0.2, post=0.2),
    act("mary", "idle", face="joseph", dt=-0.3),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "没有地方住", "No room", "fixed", "inn", dist=0.75, height=0.24, yawDeg=-25,
         desc="Evening. They reach the stable front. Behind them the inn's windows glow and its door stays shut. "
              "Joseph looks around and points at the stable with the donkey inside."),
    music("no_room"),
    fx("sunset_glow", "stage", dur=10.0),
    act("mary", "walk", to=ROAD_2, face="inn"),
    act("joseph", "walk", to=(ROAD_2[0] + 0.07, ROAD_2[1] - 0.03), face="inn", dt=0.1),
    line("nt_16", "narrator", "可是城里的人太多了，客店里都住满了，没有地方给他们住。",
         "But the town was so crowded that the inn was full. There was no room for them.",
         "Luke 2:7", dir="a small sad drop on 没有地方 / 'no room'", pre=0.6, post=0.3),
    act("joseph", "point", face="shed", dt=0.1),
    sfx("donkey_hee", dt=0.2),
    line("nt_17", "joseph", "这里有个马棚。虽然简单，可是很暖和，我们就住这儿吧！",
         "Here's a stable. It's simple, but it's warm. Let's stay here!",
         "Luke 2:7", dir="finding the bright side, gentle and cheerful", pre=0.3, post=0.4),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "耶稣降生", "Jesus is born", "fixed", "manger", dist=0.50, height=0.20, yawDeg=-10,
         desc="Night in the stable. A big star shines above the roof. Mary kneels by the manger; in the hay lies a "
              "baby wrapped in cloth, waving tiny arms. Joseph stands beside them, smiling."),
    music("holy_night"),
    fx("night", "stage", dur=140.0),            # the holy night lasts to the end: shepherds, the star road, the gifts
    act("mary", "kneel", to=STABLE_M, y=0.0, face="manger", snap=True),
    act("joseph", "idle", to=STABLE_J, y=0.0, face="manger", snap=True),
    prop("baby", show=True),
    act("baby", "sleep", to=BABY, y=MANGER_Y, face="viewer", snap=True),
    prop("stable/star", show=True, grow=1.2),
    fx("sparkle", "stable/star", dur=4.0),
    sfx("star_twinkle"),
    line("nt_18", "narrator", "就在那天夜里，马利亚生下了一个男孩。她用布把宝宝包好，放在马槽里。",
         "That very night, Mary gave birth to a baby boy. She wrapped Him snugly in cloths and laid Him in a manger.",
         "Luke 2:6-7", dir="hushed, tender, full of wonder; slow and soft", pre=0.6, post=0.4),
    act("baby", "wiggle", face="viewer", dt=-0.4),
    sfx("baby_coo", dt=0.2),
    act("mary", "kneel_talk", face="baby", dt=0.1),
    line("nt_19", "mary", "宝宝，你好！你的名字叫耶稣。",
         "Hello, little one. Your name is Jesus.",
         "Luke 2:21; Matthew 1:25", dir="a mother's whisper, overflowing with love", pre=0.4, post=0.4),
    act("mary", "kneel", face="baby", dt=-0.2),
    act("joseph", "talk", face="baby", dt=0.0),
    line("nt_20", "joseph", "以马内利——上帝和我们在一起！",
         "Immanuel... God is with us!",
         "Matthew 1:23", dir="quiet awe, then a glad smile on the second half", pre=0.2, post=0.5),
    act("joseph", "idle", face="manger", dt=0.0),
    act("baby", "sleep", face="viewer", dt=0.2),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "野地里的牧羊人", "Shepherds in the field", "fixed", "shepherd", dist=0.55, height=0.18, yawDeg=25,
         desc="Out in the field at the front left a shepherd with a staff sits by a little campfire; four sheep "
              "sleep around him under the stars."),
    music("field_night"),
    prop("shepherd", show=True),
    act("shepherd", "sit", to=FIRE_S, y=0.0, face="fire", snap=True),
    sfx("fire_crackle"),
    line("nt_21", "narrator", "在伯利恒城外的野地里，有几个牧羊人，夜里守着他们的羊群。",
         "Out in the fields near Bethlehem, some shepherds were keeping watch over their sheep at night.",
         "Luke 2:8", dir="calm night storytelling", pre=0.4, post=0.3),
    sfx("sheep_baa", dt=0.1),
    line("nt_22", "shepherd", "嘘——小羊都睡着了。今天晚上的星星真亮啊！",
         "Shh... the little lambs are all asleep. The stars are so bright tonight!",
         "Luke 2:8", dir="friendly older shepherd, hushed and content; amazed on 真亮啊 / 'so bright'", pre=0.3,
         post=0.3),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "大喜的信息", "Good news of great joy", "fixed", "shepherd", dist=0.70, height=0.26, yawDeg=15,
         desc="A great light falls over the field. The angel hovers above it; the shepherd jumps up and shields his "
              "eyes. Then golden rays and singing fill the sky."),
    music("gloria"),
    prop("gabriel", show=True, grow=0.6),
    act("gabriel", "hover", to=FIELD_G, y=0.10, face="shepherd", snap=True),
    fx("heaven_rays", "gabriel", dur=6.0),
    sfx("angel_shimmer"),
    act("shepherd", "cower", face="gabriel", dt=0.1),
    line("nt_23", "shepherd", "哇！好亮的光！",
         "Whoa! What a bright light!",
         "Luke 2:9", dir="startled and dazzled, more amazed than scared", pre=0.3, post=0.2),
    act("gabriel", "talk", face="shepherd", dt=-0.1),
    line("nt_24", "gabriel", "不要怕！我要告诉你们一个大好消息，是给所有人的：今天在大卫的城里，救主为你们出生了！",
         "Don't be afraid! I bring you good news of great joy for everyone: today in David's town, a Saviour has "
         "been born for you!",
         "Luke 2:10-11", dir="joyful announcement, big smile, rising on 救主 / 'a Saviour'", pre=0.2, post=0.3),
    act("shepherd", "idle", face="gabriel", dt=-0.2),
    line("nt_25", "gabriel", "你们会看见一个婴孩，用布包着，躺在马槽里。",
         "You will find a baby wrapped in cloths, lying in a manger.",
         "Luke 2:12", dir="gentle, like telling a happy secret", pre=0.2, post=0.3),
    act("gabriel", "bless", face="viewer", dt=0.0),
    fx("golden_rays", "gabriel", dur=7.0, dt=0.2),
    line("nt_26", "narrator", "忽然，天上出现了好多好多天使，一起唱歌赞美上帝：",
         "Suddenly the sky was full of angels, all singing praise to God:",
         "Luke 2:13", dir="growing wonder and joy", pre=0.3, post=0.2),
    sfx("choir_glory", dt=-0.2),
    line("nt_27", "gabriel", "在高高的天上，荣耀归给上帝！在地上，平安归给他喜爱的人！",
         "Glory to God in the highest heaven, and peace on earth to the people He loves!",
         "Luke 2:14", dir="sung-spoken, radiant and slow, like the first line of a carol", pre=0.2, post=0.6),
    act("gabriel", "fly_up", face="viewer", dt=0.0),
    prop("gabriel", show=False, dt=2.6, grow=0.4),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "快去看看！", "Let's go and see!", "fixed", "manger", dist=0.65, height=0.24, yawDeg=-30,
         desc="The shepherd grabs his staff and runs across the field to the stable. He kneels in front of the "
              "manger; Mary and Joseph smile at him."),
    music("hurry_joy"),
    act("shepherd", "talk", face="shed"),
    line("nt_28", "shepherd", "快！我们快去伯利恒，看看这件事！",
         "Quick! Let's hurry to Bethlehem and see it for ourselves!",
         "Luke 2:15", dir="excited, breathless, eager", pre=0.2, post=0.1),
    act("shepherd", "run", to=SHEP_K, face="manger", dt=0.1),
    act("shepherd", "kneel", face="manger", dt=2.4),
    act("baby", "wiggle", face="viewer", dt=0.3),
    line("nt_29", "shepherd", "真的！跟天使说的一模一样！",
         "It's true! It's just like the angel said!",
         "Luke 2:16, 20", dir="whispered joy, almost laughing", pre=0.3, post=0.3),
    act("mary", "kneel_talk", face="shepherd", dt=0.2),
    line("nt_30", "narrator", "牧羊人把天使的话告诉了每一个人。马利亚把这些事都记在心里，细细地想。",
         "The shepherds told everyone what the angel had said. And Mary kept all these things in her heart and "
         "thought about them.",
         "Luke 2:17-19", dir="warm and thoughtful, slow at the end", pre=0.3, post=0.4),
    act("mary", "kneel", face="baby", dt=-0.2),
    act("shepherd", "cheer", face="viewer", dt=0.0),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "跟着星星走", "Following the star", "follow", "magus", dist=0.75, height=0.26, yawDeg=-35,
         desc="Later. A wise man in a rich robe and a crown-like turban, carrying a golden box, walks down the road "
              "from behind the town, looking up at the star. A trail of sparkles leads to the stable."),
    music("star_road"),
    prop("magus", show=True),
    act("magus", "idle", to=MAGI_0, y=0.0, face="shed", snap=True),
    act("magus", "walk", to=MAGI_1, face="shed", dt=0.4),
    act("shepherd", "idle", to=(SHEP_K[0] - 0.10, SHEP_K[1] + 0.06), face="manger", snap=True),
    line("nt_31", "narrator", "后来，东方的博士们看见天上有一颗特别的星，就一路跟着它走。",
         "Later, wise men from the East saw a special star in the sky, and they followed it all the way.",
         "Matthew 2:1-2, 9", dir="adventurous, a little mysterious", pre=0.4, post=0.2),
    fx("sparkle", "stable/star", dur=5.0, dt=0.2),
    act("magus", "point", face="star", dt=0.1),
    line("nt_32", "magus", "看，星星停住了！我们要找的王，就在这里！",
         "Look, the star has stopped! The King we have been looking for is right here!",
         "Matthew 2:2, 9-10", dir="dignified older wise man, deep and kind, delighted", pre=0.3, post=0.3),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "献上礼物", "The gifts", "fixed", "manger", dist=0.55, height=0.20, yawDeg=-20,
         desc="The wise man kneels in front of the manger and holds out his shining golden box. Everyone gathers "
              "round the baby under the star."),
    music("gifts"),
    act("magus", "walk", to=MAGI_K, face="manger"),
    act("magus", "kneel_give", face="manger", dt=2.0),
    sfx("gift_chime", dt=0.8),
    fx("sparkle", "magus", dur=3.0, dt=0.8),
    line("nt_33", "narrator", "博士们非常非常高兴，就跪下来拜他，献上黄金、乳香和没药。",
         "The wise men were filled with joy. They knelt down and worshipped Him, and gave Him gold, frankincense "
         "and myrrh.",
         "Matthew 2:10-11", dir="joyful and reverent; clear on the three gifts", pre=0.3, post=0.4),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "最好的礼物", "The best gift", "orbit", "manger", dist=0.80, height=0.30, yawDeg=10,
         desc="Everyone around the manger under the shining star: Mary, Joseph, the shepherd and the wise man. "
              "Mary looks up at the child holding the phone and smiles."),
    music("christmas_finale"),
    act("mary", "kneel_talk", face="viewer"),
    fx("heart_glow", "baby", dur=5.0, dt=0.3),
    line("nt_34", "mary", "上帝把耶稣送给我们，他是世界上最好的礼物！",
         "God gave us Jesus. He is the best gift in the whole world!",
         "Luke 2:10-11; John 3:16", dir="glowing, tender, straight to the child", pre=0.3, post=0.4),
    act("shepherd", "cheer", face="viewer", dt=0.0),
    act("joseph", "wave", face="viewer", dt=0.2),
    act("baby", "wiggle", face="viewer", dt=0.2),
    line("nt_35", "narrator", "这就是第一个圣诞节。小朋友，圣诞快乐！",
         "And that was the very first Christmas. Merry Christmas!",
         "Luke 2:11", dir="warm, happy, a big smile on 圣诞快乐 / 'Merry Christmas'", pre=0.4, post=1.5),
]
