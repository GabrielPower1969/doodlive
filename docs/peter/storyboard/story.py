"""Peter and Jesus — the play, as beats relative to each other (docs/peter/CONTRACT.md §5).

`tools/story/build_timeline.py peter` turns this into assets/peter/timeline.json, placing every line by the real voice
durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("boat", "fire", "brazier", "bigRock").

One page, the set `shore` (pipeline/pe_shore.py, built on the Real Miracles Galilee page): Peter's house in Capernaum
(left, its yard doubles as the high priest's courtyard at night: `brazier`, two fixed-colour bystanders, the
`rooster` on the parapet), the lake with Peter's boat (right back, deck y DECK, water y WATER), the pebble beach in
front of it (the breakfast `fire`), and the `bigRock` at the front left (Matt 16:18).

Staging rules (same director as Real Miracles; docs/miracles/storyboard/story.py):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- No camera targets "all": shots target an actor or a set node; `orbit` shots stay short.
- A locomotion clip travels at its naturalSpeed (at most 1.6x when the next beat comes sooner); any other clip with a
  `to` glides; `y` eases only while walking (Peter stepping onto the water and sinking walks a few cm while his base
  height eases: his legs tread water).
- Boarding and going ashore are cuts (snap), never a walk through the hull.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "peter"
CAST = ["jesus", "peter", "andrew", "john"]
SET = "shore"
DISCIPLES = ("andrew", "john")

DECK = 0.06                    # the boat's deck (Real Miracles boat, unchanged)
WATER = 0.012                  # the lake surface
SINK = -0.075                  # Peter up to his chest in the water
PARK = (0.80, 0.30)            # hidden actors wait here

# the beach (z -0.12 .. 0.0 in front of the lake) and the ground in front of it
NETS_P = (0.30, -0.05)         # S01: Peter washing the nets on the beach
NETS_A = (0.42, -0.06)         # Andrew beside him
J_ROAD = (0.02, 0.04)          # S02: Jesus comes along the front road
J_BEACH = (0.20, -0.04)
# in the boat (deck y DECK; hull x 0.16..0.56, z -0.41..-0.27; mast (0.218, -0.34); cushion (0.505, -0.34))
B_JESUS = (0.45, -0.35)        # Jesus at the stern (Miracles BOAT_JESUS)
B_PETER = (0.355, -0.325)      # Peter amidships, 0.098 from Jesus
B_ANDREW = (0.275, -0.325)     # Andrew forward, 0.057 from the mast
B_JOHN = (0.45, -0.35)         # S06 / S11: John takes the stern (Jesus is not aboard)
P_KNEEL = (0.365, -0.335)      # S05: Peter kneels 0.086 in front of Jesus
# on the water, in front of the boat (z -0.27 .. -0.12)
J_WATER0 = (0.60, -0.20)       # S06: Jesus comes walking from the right edge
J_WATER = (0.49, -0.195)
P_STEP = (0.37, -0.205)        # S07: Peter steps over the side
P_SINK = (0.385, -0.200)       # ... walks 0.015 more while he sinks to SINK
P_SAVED = (0.395, -0.198)      # Jesus has him: 0.095 from J_WATER
# the big rock (front left)
R_JESUS = (-0.33, 0.06)        # S08 (the rock at (-0.47, 0.11))
R_PETER = (-0.22, 0.10)
R_ANDREW = (-0.13, 0.04)
R_JOHN = (-0.12, 0.15)
# the courtyard at night (the yard; brazier at (0.02, -0.295), bystanders behind it, rooster on the right parapet)
C_PETER = (0.015, -0.20)       # warming his hands, the brazier 0.095 behind him
C_JESUS = (0.080, -0.40)       # S10: across the courtyard, clear of the open door and the fig tree
# breakfast on the beach (the fire at (0.26, -0.07))
F_JESUS = (0.19, -0.02)        # Jesus by the fire
P_WADE = (0.33, -0.17)         # S11: Peter in the shallows (y SINK / 2)
P_SHORE = (0.33, -0.05)
F_PETER = (0.30, 0.02)         # S12: Peter 0.11 from Jesus at the fire
F_ANDREW = (0.40, -0.02)
F_JOHN = (0.42, 0.06)
END_J, END_P = (0.16, 0.06), (0.28, 0.08)


def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "打了一整夜", "Nothing all night", "orbit", "boat", dist=0.95, height=0.42, yawDeg=-30,
         desc="Early morning orbit over the page: a lake with a fishing boat pulled in, a pebble beach, a house and a "
              "big rock. On the beach Peter and his brother Andrew wash their empty nets."),
    music("dawn_lake"),
    *hide_all_but("peter", "andrew"),
    act("peter", "idle", to=NETS_P, y=0.0, face="boat", snap=True),
    act("andrew", "idle", to=NETS_A, y=0.0, face="peter", snap=True),
    prop("shore/fishNet", show=False), prop("shore/fishPile", show=False), prop("shore/fire", show=False),
    prop("shore/brazier", show=False), prop("shore/bystander1", show=False), prop("shore/bystander2", show=False),
    prop("shore/roosterCrow", show=False),
    fx("dawn_glow", "stage", dur=10.0),
    sfx("lake_lap"),
    line("pe_01", "narrator", "加利利湖边，住着渔夫西门彼得。他和弟弟安得烈打了一整夜的鱼……",
         "By the Sea of Galilee lived a fisherman, Simon Peter. He and his brother Andrew fished all night...",
         "Luke 5:1-2; Matthew 4:18", dir="storyteller opening, warm, a dawn hush; a little pause on the dots",
         pre=0.4, post=0.2),
    act("peter", "talk", face="andrew", dt=-0.2),
    line("pe_02", "peter", "唉！撒了一整夜的网，一条鱼也没有！",
         "Oh, no! We threw the nets all night, and not one single fish!",
         "Luke 5:5", dir="big, tired, comic groan; deep voice; a sigh first", pre=0.2, post=0.2),
    act("andrew", "talk", face="peter", dt=-0.3),
    line("pe_03", "andrew", "连一条小小鱼都没有。",
         "Not even a teeny tiny one.",
         "Luke 5:5", dir="dry deadpan, little brother; tiny pause before 小小鱼 / 'teeny tiny'", pre=0.2, post=0.4),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "借你的船", "May I use your boat?", "follow", "jesus", dist=0.7, height=0.22, yawDeg=-25,
         desc="Jesus comes along the road to the beach; a crowd follows Him (heard, not seen). He asks Peter for his "
              "boat. Then He sits in the boat and teaches the people on the shore."),
    music("teacher"),
    prop("jesus", show=True),
    act("jesus", "walk", to=J_ROAD, y=0.0, face="viewer", snap=True),
    act("jesus", "walk", to=J_BEACH, face="peter", dt=0.1),
    sfx("crowd_murmur", dt=0.3),
    act("peter", "idle", face="jesus", dt=1.2), act("andrew", "idle", face="jesus", dt=1.4),
    line("pe_04", "narrator", "这时，耶稣来到湖边，一大群人挤来挤去，都想听他讲上帝的话。",
         "Just then Jesus came to the shore, and a big crowd came pushing and squeezing to hear Him.",
         "Luke 5:1", dir="bright, busy, a smile on 挤来挤去 / 'pushing and squeezing'", pre=0.3, post=0.2),
    act("jesus", "talk", face="peter", dt=-0.3),
    line("pe_05", "jesus", "西门，可以借你的船用一用吗？",
         "Simon, may I use your boat for a while?",
         "Luke 5:3", dir="warm, friendly, a little smile; a real question", pre=0.3, post=0.2),
    act("peter", "wave", face="jesus", dt=0.3),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "再撒一次网", "One more time", "fixed", "peter", dist=0.5, height=0.17, yawDeg=-50,
         desc="In the boat: Jesus tells Peter to go out into the deep water and let down the nets. Peter scratches his "
              "head, then shrugs and says yes."),
    music("deep_water"),
    act("jesus", "talk", to=B_JESUS, y=DECK, face="peter", snap=True),
    act("peter", "idle", to=B_PETER, y=DECK, face="jesus", snap=True),
    act("andrew", "idle", to=B_ANDREW, y=DECK, face="jesus", snap=True),
    line("pe_06", "jesus", "彼得，把船开到深水的地方，撒网打鱼吧！",
         "Peter, take the boat out into the deep water, and let down your nets for a catch!",
         "Luke 5:4", dir="cheerful and sure, a sparkle in the voice", pre=0.4, post=0.2),
    act("peter", "talk", face="jesus", dt=-0.2),
    line("pe_07", "peter", "老师，我们忙了一整夜，什么也没打着……不过，你说撒，我就撒！",
         "Teacher, we worked all night and caught nothing... but if You say so, I'll do it!",
         "Luke 5:5", dir="tired and doubtful at first, a big breath on the dots, then a hearty decision", pre=0.2,
         post=0.4),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "好多好多鱼！", "So many fish!", "fixed", "boat", dist=0.55, height=0.2, yawDeg=-20,
         desc="The net comes up bulging with fish, splashing at the side of the boat. Peter and Andrew heave at it; "
              "the boat tips; Peter shouts for help."),
    music("big_catch"),
    act("peter", "steer_hard", face="fishNet"),
    act("andrew", "cheer", face="fishNet", dt=0.4),
    prop("shore/fishNet", show=True, dt=0.6, grow=0.5),
    fx("fish_splash", "shore.fishNet", dur=6.0, dt=0.6), sfx("splash_big", dt=0.6), sfx("net_creak", dt=1.6),
    line("pe_08", "peter", "哇！哇！鱼！好多鱼！网要破了——约翰！雅各！快来帮忙！",
         "Whoa! Whoa! Fish! So many fish! The net's breaking! John! James! Come and help!",
         "Luke 5:6-7", dir="huge comic excitement, out of breath, shouting across the water; stays deep", pre=1.2,
         post=0.2),
    act("andrew", "laugh", face="peter", dt=-0.6),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "得人如得鱼", "Fishing for people", "fixed", "jesus", dist=0.5, height=0.15, yawDeg=-40,
         desc="Peter drops to his knees in front of Jesus among the fish, ashamed. Jesus smiles and lifts him up with "
              "His words: from now on he will bring people to God."),
    music("follow_me"),
    act("peter", "walk", to=P_KNEEL, y=DECK, face="jesus"),
    act("peter", "kneel_serve", face="jesus", dt=0.7),
    line("pe_09", "peter", "主啊，离开我吧……我是个有罪的人，配不上你。",
         "Lord, please go away from me... I'm a sinful man. I'm not good enough for You.",
         "Luke 5:8", dir="sudden quiet, small and ashamed for such a big man; slow", pre=1.0, post=0.4),
    act("jesus", "command_rise", face="peter", dt=-0.4),
    line("pe_10", "jesus", "不要怕。从今以后，你要得人，像得鱼一样——带人来认识上帝。",
         "Don't be afraid. From now on you'll catch people instead of fish... you'll bring them to God.",
         "Luke 5:10", dir="very warm, gentle smile; playful on 像得鱼一样 / 'instead of fish'", pre=0.4, post=0.3),
    act("peter", "idle", face="jesus", dt=0.2),
    act("andrew", "cheer", face="jesus", dt=0.4),
    line("pe_11", "narrator", "他们把船靠了岸，撇下一切，跟从了耶稣。",
         "So they brought the boats to shore, left everything behind, and followed Jesus.",
         "Luke 5:11", dir="glowing, a turning point; slow on 跟从了耶稣 / 'followed Jesus'", pre=0.4, post=0.6),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "水面上走来的人", "Someone on the water", "fixed", "boat", dist=0.62, height=0.2, yawDeg=-15,
         desc="Night, wind and waves. Peter, Andrew and John in the boat. A figure comes walking on the water from the "
              "right: Jesus. John points and squeaks, Peter is scared."),
    music("night_wind"),
    prop("john", show=True),
    act("peter", "steer_hard", to=B_PETER, y=DECK, face="viewer", snap=True),
    act("andrew", "idle", to=B_ANDREW, y=DECK, face="viewer", snap=True),
    act("john", "idle", to=B_JOHN, y=DECK, face="viewer", snap=True),
    act("jesus", "idle", to=J_WATER0, y=WATER, face="boat", snap=True),
    prop("shore/fishNet", show=False),
    fx("night", "stage", dur=40.0), fx("sea_wind", "stage", dur=26.0), fx("wave_splash", "shore.boat", dur=20.0),
    sfx("wind_loop"),
    line("pe_12", "narrator", "一天夜里，门徒在湖上划船，风大浪高。忽然，有人在水面上走过来了！",
         "One night, out on the windy lake, the disciples saw someone coming towards them... walking on the water!",
         "Matthew 14:22-25", dir="hushed and exciting; slow down and widen on 在水面上 / 'on the water'", pre=0.6,
         post=0.2),
    act("jesus", "walk", to=J_WATER, y=WATER, face="boat", dt=-3.5),
    act("john", "argue", face="jesus", dt=-0.2),
    line("pe_13", "john", "鬼……鬼呀！",
         "A g-g-ghost!",
         "Matthew 14:26", dir="squeaky young voice, a comic scared stammer; short", pre=0.2, post=0.2),
    act("peter", "cower", face="jesus", dt=-0.3), act("andrew", "idle", face="jesus", dt=-0.2),
    act("jesus", "talk", face="boat", dt=0.2),
    line("pe_14", "jesus", "放心，是我！不要怕。",
         "Be brave! It's Me. Don't be afraid.",
         "Matthew 14:27", dir="clear and calm over the wind, warm, reassuring", pre=0.4, post=0.3),
    act("peter", "talk", face="jesus", dt=0.1),
    line("pe_15", "peter", "主啊，如果真的是你，叫我从水面上走到你那里去！",
         "Lord, if it's really You, tell me to come to You on the water!",
         "Matthew 14:28", dir="bold, brave and a bit wobbly; deep", pre=0.3, post=0.2),
    act("jesus", "wave", face="peter", dt=-0.1),
    line("pe_16", "jesus", "来吧！",
         "Come!",
         "Matthew 14:29", dir="one warm, inviting word, smiling", pre=0.2, post=0.3),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "主啊，救我！", "Lord, save me!", "fixed", "peter", dist=0.48, height=0.12, yawDeg=-20,
         desc="Peter climbs over the side and walks on the water toward Jesus. A big wave and a gust: he looks at the "
              "wind, wobbles and starts to sink. Jesus reaches out and catches his hands."),
    music("sinking"),
    act("peter", "walk", to=P_STEP, y=WATER, face="jesus", snap=True),
    act("jesus", "idle", face="peter"),
    act("peter", "amazed", face="jesus", dt=0.2),
    line("pe_17", "peter", "哈！我……我在水上走！我在水上走啦！",
         "Ha! I'm... I'm walking on water! I'm walking on the water!",
         "Matthew 14:29", dir="amazed little laugh, then pure delight; deep", pre=0.4, post=0.2),
    sfx("gust", dt=0.0), fx("splash", "peter.root", dur=1.5, dt=0.2),
    line("pe_18", "narrator", "可是，彼得一看风浪那么大，心里就害怕了，开始往下沉！",
         "But when Peter looked at the big wind and the waves, he got scared... and he began to sink!",
         "Matthew 14:30", dir="tense for a moment, then quick on 往下沉 / 'began to sink'", pre=0.2, post=0.15),
    act("peter", "walk", to=P_SINK, y=SINK, face="jesus", dt=-2.2),
    act("peter", "roof_shock", face="jesus", dt=-0.8),
    line("pe_19", "peter", "主啊，救我！",
         "Lord, save me!",
         "Matthew 14:30", dir="a real cry for help, but short; deep", pre=0.1, post=0.1),
    act("jesus", "command_rise", face="peter", dt=0.0),
    act("peter", "walk", to=P_SAVED, y=WATER, face="jesus", dt=0.2),
    act("peter", "idle", face="jesus", dt=1.0),
    line("pe_20", "jesus", "我抓住你了。你这小信的人，为什么疑惑呢？",
         "I've got you. Oh, Peter, you have so little faith. Why did you doubt?",
         "Matthew 14:31", dir="gentle, holding him, a tender smile; never scolding", pre=0.6, post=0.3),
    fx("calm_wave", "shore.lake", dur=4.0, dt=-0.4), sfx("wind_stop", dt=-0.4),
    act("andrew", "idle", face="jesus", dt=-0.2), act("john", "laugh", face="jesus", dt=0.0),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "你是基督", "You are the Christ", "fixed", "jesus", dist=0.6, height=0.18, yawDeg=15,
         desc="Daylight, by a big rock. Jesus asks His friends who people say He is. Peter steps forward and says it "
              "loud and clear. Jesus pats the rock and smiles."),
    music("the_rock"),
    act("jesus", "idle", to=R_JESUS, y=0.0, face="peter", snap=True),
    act("peter", "idle", to=R_PETER, y=0.0, face="jesus", snap=True),
    act("andrew", "idle", to=R_ANDREW, y=0.0, face="jesus", snap=True),
    act("john", "idle", to=R_JOHN, y=0.0, face="jesus", snap=True),
    act("jesus", "talk", face="andrew", dt=0.3),
    line("pe_21", "jesus", "人们都说我是谁？",
         "Who do people say I am?",
         "Matthew 16:13", dir="curious, friendly", pre=0.6, post=0.2),
    act("andrew", "talk", face="jesus", dt=-0.2),
    line("pe_22", "andrew", "有人说你是以利亚，有人说你是一位先知。",
         "Some say You're Elijah. Some say You're a prophet.",
         "Matthew 16:14", dir="careful, counting on his fingers", pre=0.2, post=0.2),
    act("jesus", "talk", face="peter", dt=-0.2),
    line("pe_23", "jesus", "那你们呢？你们说我是谁？",
         "And what about you? Who do you say I am?",
         "Matthew 16:15", dir="slower, looking right at them; the big question, warm", pre=0.3, post=0.6),
    act("peter", "talk", face="jesus", dt=-0.4),
    line("pe_24", "peter", "你是基督，是永生上帝的儿子！",
         "You are the Christ, the Son of the living God!",
         "Matthew 16:16", dir="strong and sure, straight from the heart; big and deep, not shouting", pre=0.2,
         post=0.5),
    act("jesus", "laugh", face="peter", dt=-0.2), fx("sparkle", "peter.root", dur=2.0, dt=-0.2),
    line("pe_25", "jesus", "说得好！你是彼得，就是“磐石”。我要在这磐石上建造我的教会。",
         "Well said! You are Peter, the Rock. On this rock I will build My church.",
         "Matthew 16:17-18", dir="joyful, proud of him; pat the rock on 磐石 / 'rock'", pre=0.3, post=0.4),
    act("peter", "cheer", face="viewer", dt=-0.4),
    act("jesus", "sad_look", face="peter", dt=-0.2),
    line("pe_26", "jesus", "彼得，鸡叫以前，你要三次说你不认识我。",
         "Peter... before the rooster crows, you will say three times that you don't know Me.",
         "Luke 22:34", dir="quiet and kind, a little sad; slow", pre=0.4, post=0.6),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "我不认识他", "I don't know Him", "fixed", "peter", dist=0.48, height=0.14, yawDeg=-25,
         desc="Night, a courtyard. People warm their hands at a fire. Peter sits on a low stone by the fire. "
              "Two people by the fire point at him; he shakes his head and waves them away."),
    music("courtyard"),
    *hide_all_but("peter"),
    prop("shore/brazier", show=True), prop("shore/bystander1", show=True), prop("shore/bystander2", show=True),
    act("peter", "sit_bench", to=C_PETER, y=0.0, face="viewer", snap=True),
    fx("night", "stage", dur=44.0), fx("brazier_fire", "shore.brazier", dur=44.0),
    sfx("fire_crackle"),
    line("pe_27", "narrator", "后来一天夜里，有人把耶稣抓走了。彼得远远跟着，在大祭司的院子里烤火。",
         "Later, one night, men took Jesus away. Peter followed far behind and warmed his hands at a fire.",
         "Luke 22:54-55", dir="quiet, serious but gentle; no drama on 抓走 / 'took Jesus away'", pre=0.6, post=0.2),
    line("pe_28", "girl", "咦？你不是跟耶稣一伙的吗？",
         "Hey! Weren't you with Jesus?",
         "Luke 22:56", dir="a young servant girl, curious and pointy, not nasty", pre=0.4, post=0.1),
    act("peter", "refuse", face="viewer", dt=-0.2),
    line("pe_29", "peter", "不，不！我不认识他！",
         "No, no! I don't know Him!",
         "Luke 22:57", dir="quick, scared, too loud; deep", pre=0.1, post=0.3),
    line("pe_30", "narrator", "过了一会儿，又有人问他，问了两次。彼得都说：",
         "Then other people asked him too, two more times. And Peter said:",
         "Luke 22:58-59", dir="quick, gentle, leading into his answer", pre=0.3, post=0.1),
    act("peter", "refuse", face="viewer", dt=-0.1),
    line("pe_31", "peter", "我不是！我真的不认识他！",
         "I'm not! I really don't know Him!",
         "Luke 22:58-60", dir="louder, desperate, the third no; deep", pre=0.1, post=0.2),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "鸡叫了", "The rooster crowed", "fixed", "peter", dist=0.62, height=0.2, yawDeg=-5,
         desc="On the roof edge a rooster stretches up and crows. Across the courtyard Jesus turns and looks at Peter. "
              "Peter remembers; he sits by the fire, head down, and cries."),
    prop("jesus", show=True),
    act("jesus", "sad_look", to=C_JESUS, y=0.0, face="peter", snap=True),
    prop("shore/rooster", show=False, dt=0.3), prop("shore/roosterCrow", show=True, dt=0.3),
    sfx("rooster", dt=0.3), fx("music_notes", "shore.roosterCrow", dur=2.0, dt=0.3),
    prop("shore/roosterCrow", show=False, dt=2.6), prop("shore/rooster", show=True, dt=2.6),
    music("rooster_tears", dt=2.4),
    line("pe_32", "narrator", "就在这时候，鸡叫了。耶稣转过身来，看着彼得。彼得想起了耶稣说过的话。",
         "Just then, the rooster crowed. Jesus turned and looked at Peter. And Peter remembered what Jesus had said.",
         "Luke 22:60-61", dir="slow and soft, a pause after 鸡叫了 / 'the rooster crowed'", pre=2.8, post=0.2),
    act("peter", "ashamed", face="jesus", dt=-1.6),
    line("pe_33", "narrator", "彼得难过极了，哭了又哭。",
         "Peter was so sorry, and he cried and cried.",
         "Luke 22:62", dir="very gentle and tender; slow", pre=1.6, post=0.4),
    act("peter", "ashamed", face="viewer", dt=-0.6),
    line("pe_34", "narrator", "耶稣为我们死在十字架上，第三天又复活了！可是彼得心里，还是很难过……",
         "Jesus died on the cross for us, and on the third day He came back to life! But Peter still felt sad...",
         "Luke 24:6-7, 34", dir="first sentence calm and simple, then light on 复活了 / 'back to life', then soft",
         pre=0.6, post=0.5),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "海边的早餐", "Breakfast on the beach", "fixed", "boat", dist=0.7, height=0.22, yawDeg=-30,
         desc="Dawn on the lake again. Peter, Andrew and John in the boat, nets empty. A man on the beach calls to them. "
              "The net fills with fish; John knows Him; Peter jumps into the water and splashes to the shore."),
    music("morning_again"),
    prop("shore/brazier", show=False), prop("shore/bystander1", show=False), prop("shore/bystander2", show=False),
    prop("andrew", show=True), prop("john", show=True),
    act("peter", "idle", to=B_PETER, y=DECK, face="viewer", snap=True),
    act("andrew", "idle", to=B_ANDREW, y=DECK, face="viewer", snap=True),
    act("john", "idle", to=B_JOHN, y=DECK, face="viewer", snap=True),
    act("jesus", "wave", to=F_JESUS, y=0.0, face="boat", snap=True),
    fx("dawn_glow", "stage", dur=14.0), sfx("lake_lap"),
    line("pe_35", "jesus", "朋友们，打着鱼了吗？把网撒在船的右边吧！",
         "Friends, caught any fish? Throw your net on the right side of the boat!",
         "John 21:5-6", dir="cheerful, calling across the water, a hidden smile", pre=0.6, post=0.2),
    act("peter", "steer_hard", face="fishNet", dt=0.2),
    prop("shore/fishNet", show=True, dt=0.8, grow=0.5),
    fx("fish_splash", "shore.fishNet", dur=4.0, dt=0.8), sfx("splash_big", dt=0.8),
    act("john", "cheer", face="jesus", dt=1.6),
    line("pe_36", "john", "是主！是耶稣！",
         "It's the Lord! It's Jesus!",
         "John 21:7", dir="young, breathless, joyful recognition", pre=1.8, post=0.1),
    act("peter", "walk", to=P_WADE, y=SINK * 0.5, face="jesus", snap=True),
    fx("splash", "peter.root", dur=1.2), sfx("splash_big"),
    act("peter", "walk", to=P_SHORE, y=0.0, face="jesus", dt=0.4),
    prop("shore/fire", show=True, dt=-0.4, grow=0.4), fx("beach_fire", "shore.fire", dur=60.0, dt=-0.2),
    prop("shore/fishPile", show=True, dt=0.4, grow=0.4),
    line("pe_37", "narrator", "岸上生好了火，有鱼也有饼。网里一共一百五十三条大鱼！",
         "On the beach was a fire, with fish and bread. And in the net: a hundred and fifty-three big fish!",
         "John 21:9-11", dir="warm, cosy, then a fun rising count on 一百五十三 / 'one hundred and fifty-three'",
         pre=0.3, post=0.2),
    act("jesus", "talk", face="peter", dt=-0.5), prop("jesus/bread", show=True, dt=-0.3),
    line("pe_38", "jesus", "来吃早饭吧！",
         "Come and have breakfast!",
         "John 21:12-13", dir="warm and homely, like a friend at the table", pre=0.2, post=0.4),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "你爱我吗？", "Do you love Me?", "fixed", "jesus", dist=0.5, height=0.15, yawDeg=-35,
         desc="After breakfast, by the fire. Jesus and Peter face each other. Three times Jesus asks; Peter answers, "
              "sad and then with all his heart. Jesus holds his hands."),
    music("do_you_love_me"),
    prop("jesus/bread", show=False),
    act("peter", "idle", to=F_PETER, y=0.0, face="jesus", snap=True),
    act("andrew", "idle", to=F_ANDREW, y=0.0, face="fire", snap=True),
    act("john", "idle", to=F_JOHN, y=0.0, face="fire", snap=True),
    act("jesus", "talk", to=F_JESUS, y=0.0, face="peter", snap=True),
    line("pe_39", "jesus", "西门，你爱我吗？",
         "Simon, do you love Me?",
         "John 21:15", dir="very gentle, slow, looking him in the eye", pre=0.8, post=0.2),
    act("peter", "talk", face="jesus", dt=-0.2),
    line("pe_40", "peter", "是的，主，你知道我爱你。",
         "Yes, Lord. You know that I love You.",
         "John 21:15", dir="quiet, careful, still ashamed; deep", pre=0.2, post=0.3),
    line("pe_41", "narrator", "耶稣一共问了三次，就像彼得说过三次“不认识他”。",
         "Jesus asked him three times, just as Peter had said three times, 'I don't know Him.'",
         "John 21:16-17", dir="soft, so the child understands the three", pre=0.3, post=0.2),
    act("peter", "idle", face="jesus", dt=-0.4),
    line("pe_42", "peter", "主啊，你什么都知道……你知道我爱你！",
         "Lord, You know everything... You know that I love You!",
         "John 21:17", dir="tears in the voice, then from the whole heart on 我爱你 / 'I love You'; deep", pre=0.4,
         post=0.3),
    act("jesus", "command_rise", face="peter", dt=-0.4), act("peter", "idle", face="jesus", dt=-0.3),
    fx("heart_glow", "peter.chest", dur=6.0, dt=0.0),
    line("pe_43", "jesus", "那就喂养我的羊，照顾我的人。来，跟从我！",
         "Then feed My sheep, and take care of My people. Come, follow Me!",
         "John 21:17, 19", dir="warm, glad, a fresh start; smile on 跟从我 / 'follow Me'", pre=0.4, post=0.5),
    act("peter", "laugh", face="jesus", dt=-0.2),
    # S13 --------------------------------------------------------------------------------------------------------
    shot("S13", "爱比失败更大", "Love is bigger", "fixed", "shore", dist=0.95, height=0.48, yawDeg=6,
         desc="Morning: the whole page from the front. Jesus and Peter walk together along the beach; Andrew and John "
              "wave by the fire; the rock and the boat in the sun. Golden light."),
    music("finale"),
    act("jesus", "wave", to=END_J, y=0.0, face="viewer", snap=True),
    act("peter", "wave", to=END_P, y=0.0, face="viewer", snap=True),
    act("andrew", "wave", face="viewer", dt=0.3), act("john", "wave", face="viewer", dt=0.5),
    fx("golden_rays", "jesus.root", dur=12.0, dt=0.3),
    line("pe_44", "narrator", "彼得往下沉，耶稣拉住他；彼得做错了，耶稣还是爱他。我们做错事，也可以回到耶稣身边：他的爱，比我们的错更大！",
         "When Peter sank, Jesus caught him. When Peter got it wrong, Jesus still loved him. We can come back to Jesus "
         "too: His love is bigger than our mistakes!",
         "Matthew 14:31; John 21:15-17; 1 John 1:9", dir="warm moral, straight to the child; slow and clear; lift on "
         "更大 / 'bigger'", pre=0.6, post=0.4),
    pause(1.2),
]
