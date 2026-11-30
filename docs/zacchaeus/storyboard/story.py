"""Zacchaeus — the play, as beats relative to each other (docs/zacchaeus/CONTRACT.md §5).

`tools/story/build_timeline.py zacchaeus` turns this into assets/zacchaeus/timeline.json, placing every line by the
real voice durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("tree", "booth", "house", "gate").

One page, the set `jericho` (pipeline/zc_jericho.py, planned): the city gate at the right back with a palm, the main
street running from the gate (right) to the front left, Zacchaeus's tax booth at the front left (a table with a coin
box and a scroll), the hero prop — a big sycamore-fig tree — in the middle of the street's bend (trunk at TREE, a
low fork at FORK_Y and the sitting branch at BRANCH_Y), and Zacchaeus's fine house with a courtyard table at the
left back.

Staging rules (same director as Real Miracles / Peter):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- No camera targets "all": shots target an actor or a set node; `orbit` shots stay short.
- Climbing is two clips that travel (`climb_up`, `climb_down`): the base height eases from 0 to BRANCH_Y while the
  actor moves 0.02 to the branch mark. The crowd are two neighbours (the baker, the farmer) plus crowd sound.
- Zacchaeus is short (0.27 against Jesus 0.36): every two-shot is framed low enough that he is not cut off.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "zacchaeus"
CAST = ["jesus", "zacchaeus", "seller1", "seller2"]   # seller1 = the baker, seller2 = the farmer (rig ids)
SET = "jericho"

PARK = (0.80, 0.30)            # hidden actors wait here
BRANCH_Y = 0.365               # the branch top at the seat = Zacchaeus's base y on the branch (1.78 m: above Jesus's head)
FORK_Y = 0.19                  # the low fork (his shoulder height)

BOOTH_Z = (-0.42, 0.03)        # S01-S02: Zacchaeus behind his booth table (x -0.50..-0.34, z 0.10..0.16)
BOOTH_B = (-0.26, 0.20)        # the baker in front of the booth
BOOTH_F = (-0.16, 0.17)        # the farmer beside him
CROWD_B = (0.10, 0.06)         # S03-S04: the neighbours on the street, facing the gate
CROWD_F = (0.17, 0.00)
HOP_Z0 = (0.02, 0.13)          # S04: Zacchaeus hops behind them
HOP_Z1 = (0.11, 0.13)
TREE_FOOT = (0.30, -0.02)      # S05: in front of the trunk (centre (0.30, -0.12), r 0.04), facing it: climb_up starts here
TREE_BRANCH = (0.205, 0.038)   # the seat on the branch (climb_up ends here; base y BRANCH_Y, facing the viewer)
LAND = (0.205, 0.068)          # S08: climb_down ends here, on the street, under the seat
GATE = (0.50, -0.45)           # S06: Jesus comes in through the gate
ROAD_J = (0.44, -0.04)         # ... down the street, right of the tree
UNDER_TREE = (0.33, 0.10)      # Jesus stops under the branch and looks up
HOUSE_J = (-0.30, -0.22)       # S09-S11: in Zacchaeus's courtyard (feast table x -0.50..-0.38, z -0.34..-0.29)
HOUSE_Z = (-0.20, -0.18)
HOUSE_B = (-0.08, -0.10)
HOUSE_F = (-0.03, -0.18)
END_J, END_Z = (-0.06, 0.06), (0.05, 0.08)

def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "耶利哥的税吏长", "The chief tax collector", "orbit", "booth", dist=0.95, height=0.40, yawDeg=-25,
         desc="Morning orbit over Jericho: a city gate with palm trees, a busy street, a big sycamore-fig tree in "
              "the middle and a fine house. At the front, a very short man in a rich purple robe sits behind a table "
              "and counts a tall stack of coins."),
    music("jericho_morning"),
    *hide_all_but("zacchaeus"),
    act("zacchaeus", "count_coins", to=BOOTH_Z, y=0.0, face="viewer", snap=True),
    prop("jericho/coinStack", show=True), prop("jericho/giftCoins", show=False), prop("jericho/feastTable", show=False),
    fx("dawn_glow", "stage", dur=8.0),
    sfx("street_bustle"),
    line("zc_01", "narrator", "在热闹的耶利哥城，住着一个很有钱、个子却很矮的人，他的名字叫撒该。",
         "In the busy city of Jericho lived a man who was very rich... and very short. His name was Zacchaeus.",
         "Luke 19:1-3", dir="storyteller opening, warm and playful; a tiny comic pause before 个子却很矮 / 'and very short'",
         pre=0.4, post=0.2),
    sfx("coin_clink", dt=-1.2),
    line("zc_02", "zacchaeus", "一个、两个、三个……嘿嘿，今天又多收了好多钱！",
         "One, two, three... hee hee! I collected lots of extra money again today!",
         "Luke 19:2, 8", dir="small, quick, a bit squeaky and greedy-pleased; whispers the counting, giggles at the end",
         pre=0.2, post=0.3),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "没有人喜欢他", "Nobody liked him", "fixed", "booth", dist=0.55, height=0.17, yawDeg=-15,
         desc="The baker and the farmer stand in front of the booth and pay. They frown and grumble. Zacchaeus "
              "pulls the coins over and turns his nose up; when they walk off he is all alone behind his table."),
    music("lonely_coins"),
    prop("seller1", show=True), prop("seller2", show=True),
    act("seller1", "argue", to=BOOTH_B, y=0.0, face="zacchaeus", snap=True),
    act("seller2", "idle", to=BOOTH_F, y=0.0, face="zacchaeus", snap=True),
    line("zc_03", "narrator", "撒该是税吏长，专门替罗马人收税。他常常多收别人的钱，放进自己的口袋。",
         "Zacchaeus was the chief tax collector. He collected money for the Romans... and he often took extra for "
         "himself.",
         "Luke 19:2", dir="clear and simple; a knowing tone on 自己的口袋 / 'for himself'", pre=0.3, post=0.2),
    act("seller1", "argue", face="zacchaeus", dt=-0.2),
    line("zc_04", "seller1", "撒该！你又多收我的钱！",
         "Zacchaeus! You took too much of my money again!",
         "Luke 19:8", dir="round jolly baker, now cross; loud but comic, not scary", pre=0.2, post=0.2),
    act("zacchaeus", "shoo", face="seller1", dt=-0.2),
    line("zc_05", "zacchaeus", "哼！交税，交税！下一个！",
         "Hmph! Pay your tax! Next!",
         "Luke 19:2", dir="snooty, short, chin up; quick", pre=0.2, post=0.2),
    act("seller2", "talk", face="seller1", dt=-0.1),
    line("zc_06", "seller2", "走吧，走吧，没有人愿意跟他做朋友。",
         "Come on, let's go. Nobody wants to be his friend.",
         "Luke 19:7", dir="thin farmer, dry and grumpy, half under his breath", pre=0.2, post=0.2),
    act("seller1", "walk", to=CROWD_B, face="tree", dt=0.2),
    act("seller2", "walk", to=CROWD_F, face="tree", dt=0.3),
    act("zacchaeus", "lonely", face="viewer", dt=0.6),
    line("zc_07", "narrator", "撒该虽然有很多很多钱，可是他一个朋友也没有，心里空空的。",
         "Zacchaeus had lots and lots of money... but not one friend. His heart felt empty.",
         "Luke 19:7", dir="soft and slow, a little sad; let 空空的 / 'empty' hang", pre=0.5, post=0.6),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "耶稣要来了！", "Jesus is coming!", "fixed", "gate", dist=0.8, height=0.25, yawDeg=-10,
         desc="A shout runs down the street. People crowd along the road toward the gate. Zacchaeus jumps up behind "
              "his booth, his ears pricked."),
    music("news_runs"),
    sfx("crowd_murmur"),
    act("seller1", "cheer", face="gate"),
    line("zc_08", "seller1", "快来看哪！耶稣要经过我们耶利哥了！",
         "Come and see! Jesus is coming through Jericho!",
         "Luke 19:1, 3", dir="excited shout down the street, happy now", pre=0.3, post=0.2),
    act("zacchaeus", "amazed", face="gate", dt=-0.3),
    line("zc_09", "zacchaeus", "耶稣？就是那个会医治人、对谁都好的耶稣？我也要看看他！",
         "Jesus? The one who heals people and is kind to everyone? I want to see Him too!",
         "Luke 19:3", dir="curious and eager, a little hope breaking through; speeds up at the end", pre=0.2,
         post=0.3),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "太矮了！", "Too short!", "follow", "zacchaeus", dist=0.45, height=0.13, yawDeg=-30,
         desc="Behind the neighbours' backs Zacchaeus hops and hops, on tiptoe, squeezing left and right. All he "
              "sees is backs and elbows. Nobody lets him through."),
    music("too_short"),
    act("zacchaeus", "walk", to=HOP_Z0, y=0.0, face="gate"),
    act("zacchaeus", "hop", face="gate", dt=3.2),
    line("zc_10", "narrator", "可是人太多了，撒该又太矮，他跳啊跳，什么也看不见。",
         "But the crowd was so big, and Zacchaeus was so short... he jumped and jumped, but he couldn't see a thing.",
         "Luke 19:3", dir="bouncy rhythm on 跳啊跳 / 'jumped and jumped', comic", pre=0.2, post=0.2),
    act("zacchaeus", "hop", to=HOP_Z1, face="gate", dt=-0.1),
    line("zc_11", "zacchaeus", "让一让！让一让！我看不见啦！",
         "Excuse me! Excuse me! I can't see!",
         "Luke 19:3", dir="high, breathless, between hops", pre=0.2, post=0.1),
    act("seller2", "refuse", face="zacchaeus", dt=-0.1),
    line("zc_12", "seller2", "不让！谁叫你多收我们的钱！",
         "No way! Not after you took our money!",
         "Luke 19:7", dir="grumpy, turns his shoulder; short", pre=0.1, post=0.3),
    act("zacchaeus", "think", face="tree", dt=0.2),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "爬上桑树", "Up the sycamore tree", "fixed", "tree", dist=0.55, height=0.22, yawDeg=-20,
         desc="Zacchaeus spots the big sycamore-fig tree. He hitches up his fine robe, runs ahead and climbs it, "
              "hand over hand, and sits on a branch right above the road, peeking through the leaves."),
    music("climb"),
    line("zc_13", "zacchaeus", "嗯……有了！我爬到那棵大桑树上去！",
         "Hmm... I know! I'll climb that big sycamore tree!",
         "Luke 19:4", dir="a thinking hum, then a bright 'aha!'", pre=0.3, post=0.2),
    act("zacchaeus", "run", to=TREE_FOOT, y=0.0, face="tree"),
    act("zacchaeus", "climb_up", face="tree", dt=0.8),
    sfx("leaves_rustle", dt=2.4),
    line("zc_14", "narrator", "他提起漂亮的长袍，跑到前头，手脚并用，爬上了路边的桑树。",
         "He picked up his fancy robe, ran ahead, and climbed, hand over hand, up a sycamore tree by the road.",
         "Luke 19:4", dir="lively and quick; 手脚并用 / 'hand over hand' with effort", pre=0.6, post=0.2),
    act("zacchaeus", "peek", to=TREE_BRANCH, y=BRANCH_Y, face="viewer", snap=True, blend=0.0, dt=0.2),
    line("zc_15", "zacchaeus", "哈！这下我看得清清楚楚！",
         "Ha! Now I can see everything!",
         "Luke 19:4", dir="proud and delighted, a little giggle", pre=0.3, post=0.3),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "耶稣停下来", "Jesus stops", "follow", "jesus", dist=0.7, height=0.2, yawDeg=-30,
         desc="Jesus comes in through the gate and walks down the road with the people around Him. Right under the "
              "sycamore tree He stops... and looks up into the leaves."),
    music("jesus_comes"),
    prop("jesus", show=True),
    act("jesus", "walk", to=GATE, y=0.0, face="viewer", snap=True),
    act("jesus", "walk", to=ROAD_J, face="viewer", dt=0.2),
    act("jesus", "walk", to=UNDER_TREE, face="zacchaeus", dt=2.8),
    act("seller1", "wave", face="jesus", dt=1.0), act("seller2", "cheer", face="jesus", dt=1.3),
    line("zc_16", "narrator", "耶稣来了！人们挤在路边。耶稣走到那棵桑树底下，忽然停住了脚步……",
         "Here came Jesus! People crowded along the road. When Jesus came to the sycamore tree, He stopped...",
         "Luke 19:5", dir="build up, then a hush and slow down on 停住了脚步 / 'He stopped'", pre=0.4, post=0.5),
    act("jesus", "look_up", face="zacchaeus", dt=0.0),
    act("zacchaeus", "branch_cower", face="viewer", dt=0.4),
    pause(0.6),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "他叫我的名字", "He called my name", "fixed", "tree", dist=0.5, height=0.16, yawDeg=-35,
         desc="Low under the tree: Jesus looks up and smiles. Up on the branch, Zacchaeus nearly falls off in "
              "surprise."),
    music("my_name"),
    fx("golden_rays", "jericho.tree", dur=5.0),
    act("jesus", "call_up", face="zacchaeus", dt=0.0),
    line("zc_17", "jesus", "撒该，快下来！今天我要住在你家里。",
         "Zacchaeus, hurry and come down! Today I must stay at your house.",
         "Luke 19:5", dir="warm, bright, a friendly smile you can hear; calling up into a tree", pre=0.3, post=0.4),
    act("zacchaeus", "branch_amazed", face="viewer", dt=-0.2),
    line("zc_18", "zacchaeus", "他……他知道我的名字！他要来我家！",
         "He... He knows my name! He's coming to my house!",
         "Luke 19:5-6", dir="stunned whisper first, then bursting joy", pre=0.3, post=0.2),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "欢欢喜喜下来", "Down with joy", "fixed", "tree", dist=0.6, height=0.2, yawDeg=-15,
         desc="Zacchaeus scrambles down the tree in a hurry and lands with a hop in front of Jesus, beaming. The "
              "neighbours frown and whisper."),
    music("down_with_joy"),
    act("zacchaeus", "climb_down", face="viewer"),
    sfx("leaves_rustle", dt=0.2), sfx("hop_land", dt=1.4),
    act("zacchaeus", "idle", to=LAND, y=0.0, face="jesus", snap=True, blend=0.0, dt=2.1),
    line("zc_19", "narrator", "撒该急忙爬下来，欢欢喜喜地接待耶稣。",
         "Zacchaeus hurried down and welcomed Jesus with great joy.",
         "Luke 19:6", dir="happy, quick, smiling", pre=1.4, post=0.2),
    act("zacchaeus", "cheer", face="jesus", dt=-0.2),
    act("seller1", "argue", face="seller2", dt=0.2),
    line("zc_20", "seller1", "什么？耶稣要去那个罪人的家？",
         "What? Jesus is going to that sinner's house?",
         "Luke 19:7", dir="shocked gossip, loud whisper", pre=0.2, post=0.1),
    act("seller2", "talk", face="seller1", dt=-0.1),
    line("zc_21", "seller2", "他可是最坏的税吏呀！",
         "But he's the worst tax collector of all!",
         "Luke 19:7", dir="grumbling, shaking his head", pre=0.1, post=0.3),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "撒该站起来", "Zacchaeus stands up", "fixed", "house", dist=0.6, height=0.2, yawDeg=-20,
         desc="In Zacchaeus's courtyard, by a table full of food. Jesus sits as his guest. Zacchaeus climbs onto a "
              "stool so everyone can see him and makes a big promise."),
    music("a_new_heart"),
    prop("jericho/feastTable", show=True), prop("jericho/coinStack", show=False),
    act("jesus", "idle", to=HOUSE_J, y=0.0, face="zacchaeus", snap=True),
    act("zacchaeus", "idle", to=HOUSE_Z, y=0.0, face="jesus", snap=True),
    act("seller1", "idle", to=HOUSE_B, y=0.0, face="zacchaeus", snap=True),
    act("seller2", "idle", to=HOUSE_F, y=0.0, face="zacchaeus", snap=True),
    line("zc_22", "narrator", "在撒该家里，耶稣像好朋友一样跟他一起吃饭。撒该的心，一下子变得暖暖的。",
         "At his house, Jesus ate with Zacchaeus like a good friend. And Zacchaeus's heart grew warm.",
         "Luke 19:6-7", dir="gentle and glowing; slow on 暖暖的 / 'grew warm'", pre=0.4, post=0.3),
    act("zacchaeus", "promise", face="viewer", dt=0.1),
    line("zc_23", "zacchaeus", "主啊！我要把我的财产，分一半给穷人！",
         "Lord! I will give half of everything I own to the poor!",
         "Luke 19:8", dir="standing tall for a small man, sincere, brave; a breath before 一半 / 'half'", pre=0.3,
         post=0.2),
    line("zc_24", "zacchaeus", "我多收过谁的钱，我就还他四倍！",
         "And if I've cheated anyone, I'll pay them back four times as much!",
         "Luke 19:8", dir="eager, joyful, almost laughing; strong on 四倍 / 'four times'", pre=0.2, post=0.3),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "还他四倍", "Four times back", "fixed", "zacchaeus", dist=0.5, height=0.15, yawDeg=-35,
         desc="Zacchaeus hurries to the baker and the farmer and pours shining coins into their hands, four "
              "handfuls each. Their frowns turn to big surprised smiles."),
    music("four_times"),
    prop("jericho/giftCoins", show=True),
    act("zacchaeus", "give_back", face="seller1"),
    sfx("coin_shower", dt=0.3),
    fx("sparkle", "zacchaeus", dur=2.5, dt=0.3),
    act("seller1", "amazed", face="zacchaeus", dt=0.6),
    line("zc_25", "seller1", "哇！这……这是还给我的？",
         "Whoa! Is... is this for me?",
         "Luke 19:8", dir="big surprised baker, voice cracking with joy", pre=0.5, post=0.1),
    act("zacchaeus", "laugh", face="seller1", dt=-0.1),
    line("zc_26", "zacchaeus", "对不起！一、二、三、四——四倍还给你！",
         "I'm sorry! One, two, three, four... four times back to you!",
         "Luke 19:8", dir="happy counting this time, the same counting as zc_02 but joyful and generous", pre=0.1,
         post=0.2),
    act("zacchaeus", "give_back", face="seller2", dt=0.1),
    act("seller2", "laugh", face="zacchaeus", dt=0.5),
    line("zc_27", "seller2", "撒该，你……你真的变了！",
         "Zacchaeus... you've really changed!",
         "Luke 19:8-9", dir="the grumpy farmer melts, warm and a little choked", pre=0.4, post=0.3),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "寻找失丧的人", "Seeking the lost", "fixed", "jesus", dist=0.5, height=0.17, yawDeg=-25,
         desc="Jesus stands up, puts a hand on Zacchaeus's shoulder and speaks to everyone in the courtyard."),
    music("seek_and_save"),
    act("jesus", "talk", face="zacchaeus"),
    line("zc_28", "jesus", "今天，救恩到了这一家。",
         "Today salvation has come to this house.",
         "Luke 19:9", dir="warm and strong, glad; a smile toward Zacchaeus", pre=0.4, post=0.3),
    act("jesus", "teach", face="viewer", dt=0.1),
    line("zc_29", "jesus", "因为我来，就是要寻找、拯救失丧的人。",
         "For I came to seek and to save the lost.",
         "Luke 19:10", dir="gentle and clear, slower, every word lands; the heart of the story", pre=0.3, post=0.5),
    act("zacchaeus", "laugh", face="jesus", dt=-0.2),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "耶稣知道你的名字", "Jesus knows your name", "orbit", "tree", dist=0.9, height=0.3, yawDeg=10,
         desc="Evening light. Jesus and Zacchaeus walk out together under the sycamore tree; the baker and the farmer "
              "wave from the courtyard. Then they both turn and wave to the child holding the phone."),
    music("finale"),
    act("jesus", "walk", to=END_J, y=0.0, face="viewer"),
    act("zacchaeus", "walk", to=END_Z, y=0.0, face="viewer", dt=0.1),
    act("seller1", "wave", face="zacchaeus", dt=1.0), act("seller2", "wave", face="zacchaeus", dt=1.2),
    fx("heart_glow", "zacchaeus", dur=4.0, dt=1.0),
    line("zc_30", "narrator", "那个躲在树上的小个子，被耶稣找到了。撒该不再孤单，他有了最好的朋友。",
         "The little man hiding up in the tree was found by Jesus. Zacchaeus wasn't lonely anymore: he had the best "
         "Friend of all.",
         "Luke 19:10", dir="warm, glowing, a smile on 最好的朋友 / 'the best Friend'", pre=0.5, post=0.3),
    act("jesus", "wave", face="viewer", dt=0.1),
    act("zacchaeus", "wave", face="viewer", dt=0.3),
    line("zc_31", "narrator", "小朋友，耶稣也知道你的名字。不管你在哪里，他都会来找你。",
         "And you know what? Jesus knows your name too. Wherever you are, He comes looking for you.",
         "Luke 19:10; John 10:3", dir="intimate and tender, straight to the child; slow, a smile at the end",
         pre=0.4, post=1.2),
]
