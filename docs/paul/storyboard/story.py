"""Paul and the Big Storm — the play, as beats relative to each other (docs/paul/CONTRACT.md §5).

`tools/story/build_timeline.py paul` turns this into assets/paul/timeline.json, placing every line by the real voice
durations. Helpers: shot / line / act / fx / sfx / music / prop / pause (same as every pack).
Marks are art-width units on the page (x right, z toward the viewer); the set's nodes and marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("ship", "beach", "fire", "sticks", "bed", "villa", "crete").

One page, the set `malta` (pipeline/pl_malta.py): the WHOLE A4 page is ground (CONTRACT §6.1: no white paper).
The sea fills the back left of the page, with the far coast of Crete at the back edge. A big Roman grain ship (square
sun-yellow sail, a curled swan-neck post at the stern) lies in the sea at the left, bow pointing right toward Malta;
a sandbank shows pale under the water just ahead of its bow. Malta is the land: a sandy beach along the whole front of
the page and up the right side, rocks at the water's edge, a fire pit and a pile of sticks on the front beach, and on
a low green hill at the back right Publius's white house with a red-tiled roof and a shady porch (the sick father's
bed stands on the porch). The ship never moves: it is at sea for S01-S08 and stuck on the sandbank from S08.

Staging rules (as Nativity / Zacchaeus):
- An actor who is not in a scene is HIDDEN with prop("<actor>", show=False) and moved with snap=True to PARK.
- Shots target an actor or a set node; `orbit` shots stay short (6 deg/s).
- On the ship actors stand at y = DECK. Nobody stands on the stern part (x < -0.44): it breaks away in S08.
- The angel (gabriel, the archangel of pack #0, rescaled to 0.40 as in Nativity) hovers over the water in front of
  the bow, high enough to face Paul on the deck.
Source: Acts 27:1-28:11 (+ 23:11, 25:11-12, 28:14-16, 28:31; 14:15 for one answer), public domain, in our own
child-friendly words. Left out: the lifeboat (27:30-32), the soldiers' plan against the prisoners (27:42), chains.
Nothing is taken from any film.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py

ID = "paul"
CAST = ["paul", "julius", "skipper", "publius", "elder", "gabriel"]
SET = "malta"

PARK = (0.80, 0.30)              # hidden actors wait here (beyond the page: the "all" camera skips them)
DECK = 0.10                      # the ship's deck top: everyone on board stands at y = DECK

# On the ship (hull x -0.56..-0.06, z -0.60..-0.42; mast (-0.30, -0.51); stern part x -0.56..-0.44 breaks away in S08)
P_DECK = (-0.18, -0.48)          # Paul, bow side of the mast
P_BOW = (-0.12, -0.50)           # Paul at the bow (storm, prayer)
P_MID = (-0.26, -0.46)           # Paul in front of the mast (S08, the skipper takes the bow)
J_DECK = (-0.39, -0.48)          # Julius, stern side of the mast (0.21 from Paul)
S_HELM = (-0.51, -0.54)          # the skipper at the steering oar (S01-S06 only: this is the part that breaks away)
S_CARGO = (-0.30, -0.57)         # the skipper by the cargo behind the mast (S04: throws a sack overboard)
S_EAT = (-0.34, -0.46)           # the skipper sits down to eat in front of the mast (S07; clear of the front rail)
S_BOW = (-0.11, -0.51)           # the skipper at the bow, looking at the beach (S08)
J_EAT = (-0.45, -0.50)           # Julius in S07, clear of the skipper sitting at S_EAT
ANGEL = (-0.12, -0.30)           # the angel hovers over the water in front of the bow ...
ANGEL_Y = 0.16                   # ... his face level with Paul kneeling on the deck

# Ashore (the water's edge runs (-0.60, -0.20) -> (-0.10, -0.22) -> (0.06, -0.30) -> (0.12, -0.50) -> (0.20, -1.49))
W_P, W_J, W_S = (-0.18, -0.30), (-0.32, -0.29), (-0.46, -0.31)     # S09: wading in the shallows in front of the ship
SH_P, SH_J, SH_S = (-0.12, -0.10), (-0.28, -0.11), (-0.44, -0.09)  # S09: on the front beach
FIRE = (0.18, -0.08)             # the fire pit (set node `fire`)
FIRE_P = (0.06, -0.03)           # around the fire: Paul (left of it) ...
FIRE_J = (0.10, -0.20)           # ... Julius (behind left) ...
FIRE_S = (0.27, -0.19)           # ... the skipper (behind right) ...
FIRE_PB = (0.31, -0.03)          # ... and Publius (right of it)
PB_IN = (0.52, 0.04)             # Publius comes along the beach from the right
STICKS_P = (-0.04, 0.05)         # Paul picks up sticks from the pile (set node `sticks` at (-0.10, 0.08))

# Publius's house (villa x 0.26..0.56, z -0.98..-0.80; porch z -0.80..-0.58; bed x 0.25..0.55, z -0.72..-0.64, see SET.md)
ELDER_BED = (0.40, -0.68)        # Publius's father lies on the bed (head toward -x)
BED_Y = 0.05                     # the bed's mattress top
PRAY_P = (0.19, -0.63)           # Paul kneels at the head end, facing +x (the bed is x 0.25..0.55)
PB_BED = (0.50, -0.57)           # Publius stands by the foot end, in front of the bed, facing -x
P_PORCH = (0.22, -0.56)          # Paul arrives on the porch

# Finale row on the front beach (S12)
END_S, END_J, END_P, END_PB, END_E = (-0.22, 0.06), (-0.08, 0.04), (0.06, 0.08), (0.20, 0.04), (0.34, 0.07)


def hide_all_but(*keep):
    ev = []
    for a in CAST:
        if a not in keep:
            ev += [prop(a, show=False), act(a, "idle", to=PARK, y=0.0, snap=True)]
    return ev


SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "去罗马的大船", "A ship to Rome", "orbit", "ship", dist=0.95, height=0.42, yawDeg=-25,
         desc="Orbit over the page: a blue sea with far hills at the back, a big wooden ship with a sun-yellow sail, "
              "and a sandy island with a white house on a hill. On the deck stand a bearded man in a red robe and a "
              "Roman officer with a red-crested helmet."),
    music("to_rome"),
    *hide_all_but("paul", "julius"),
    act("paul", "idle", to=P_DECK, y=DECK, face="viewer", snap=True),
    act("julius", "idle", to=J_DECK, y=DECK, face="paul", snap=True),
    prop("malta/planks", show=False),
    prop("paul/bread", show=False), prop("paul/sticks", show=False), prop("paul/viper", show=False),
    fx("cloud_drift", "stage", dur=13.0),
    sfx("waves_loop"), sfx("gulls", dt=1.0),
    line("pl_01", "narrator", "很久以前，有个勇敢的人叫保罗，他到处去讲耶稣的好消息。",
         "Long ago there lived a brave man named Paul, who told everyone the good news about Jesus.",
         "Acts 26:22; 28:31", dir="storyteller opening, warm and bright, a little adventure in the voice",
         pre=0.4, post=0.2),
    line("pl_02", "narrator", "有些人不喜欢，就把他关了起来。保罗请求去罗马，见皇帝。",
         "Some people didn't like that, and Paul was locked up. So he asked to see the emperor in Rome.",
         "Acts 25:11-12", dir="simple and clear; a firm little lift on 罗马 / 'Rome'", pre=0.2, post=0.3),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "保罗和百夫长", "Paul and the centurion", "fixed", "paul", dist=0.55, height=0.30, yawDeg=-20,
         desc="On the deck. The Roman officer, Julius, looks Paul up and down, then nods kindly. Paul smiles and "
              "tells him God's promise; a warm glow rises round him."),
    music("brave_paul"),
    line("pl_03", "narrator", "保罗坐上了去罗马的大船，由罗马军官犹流看守。",
         "Paul sailed for Rome on a big ship, guarded by a Roman officer named Julius.",
         "Acts 27:1-2", dir="storytelling, light and clear", pre=0.3, post=0.2),
    act("julius", "talk", face="paul", dt=-0.2),
    line("pl_04", "julius", "我是百夫长犹流。保罗，你虽然是犯人，可我看得出你是个好人。",
         "I'm Julius, a Roman centurion. You're my prisoner, Paul, but I can tell you're a good man.",
         "Acts 27:1, 3", dir="a firm officer's voice, then kind; respect growing in it", pre=0.2, post=0.3),
    act("julius", "idle", face="paul", dt=-0.2),
    act("paul", "talk", face="julius", dt=-0.1),
    fx("faith_glow", "paul", dur=5.0, dt=1.5),
    line("pl_05", "paul", "谢谢你！上帝对我说：“要勇敢！你也要去罗马讲我的事。”所以我不怕！",
         "Thank you! God told me, \"Be brave! You will tell about Me in Rome, too.\" So I'm not afraid!",
         "Acts 23:11", dir="warm older man, calm and sure; a glad brave smile on the last sentence", pre=0.2, post=0.4),
    act("paul", "idle", face="julius", dt=-0.2),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "保罗的提醒", "Paul's warning", "fixed", "ship", dist=0.68, height=0.30, yawDeg=-15,
         desc="The ship rests near the far hills of Crete. Paul holds up a hand: wait! The round, cheerful captain "
              "at the steering oar laughs and pats his belly. Julius rubs his chin and decides for the captain."),
    music("the_warning"),
    prop("skipper", show=True),
    act("skipper", "idle", to=S_HELM, y=DECK, face="paul", snap=True),
    fx("calm_wave", "ship", dur=5.0),
    line("pl_06", "narrator", "船到了克里特岛。已经是秋天了，在海上走船越来越危险。",
         "The ship reached Crete. It was autumn now, and sailing was getting dangerous.",
         "Acts 27:7-9", dir="calm, a small shadow on 越来越危险 / 'getting dangerous'", pre=0.3, post=0.2),
    act("paul", "warn", face="skipper", dt=-0.3),
    line("pl_07", "paul", "朋友们，现在开船会有大麻烦！船和货物都保不住，我们也会有危险！",
         "Friends, sailing now means big trouble! We could lose the ship and the cargo, and be in danger too!",
         "Acts 27:10", dir="earnest and caring, not panicky: a friend giving a serious warning", pre=0.2, post=0.2),
    act("skipper", "laugh_boast", face="paul", dt=-0.2),
    sfx("belly_pat", dt=0.3),
    line("pl_08", "skipper", "哈哈哈！我开了几十年船，这点小风算什么？我们去前面更好的港口过冬！",
         "Ha ha ha! I've sailed for years! A little wind? That's nothing! We'll winter in a better harbour up ahead!",
         "Acts 27:11-12", dir="big boastful laugh, cheerful and sure of himself; comic, never mean", pre=0.2, post=0.2),
    act("julius", "think", face="skipper", dt=-0.3),
    line("pl_09", "julius", "嗯……船长最懂大海。我们开船！",
         "Hmm... the captain knows the sea best. We sail!",
         "Acts 27:11", dir="a short thoughtful hum, then a crisp order", pre=0.3, post=0.3),
    act("julius", "point", face="viewer", dt=-0.6),
    act("paul", "idle", face="julius", dt=-0.4),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "大风暴", "The big storm", "fixed", "ship", dist=0.64, height=0.28, yawDeg=-12,
         desc="The sky goes dark: rain, wind streaks, waves slapping the hull. The captain heaves on the steering "
              "oar; Paul and Julius hold on. The sail comes down, and the captain throws a sack over the side."),
    music("big_storm"),
    fx("storm_rain", "stage", dur=23.5), fx("tension_dim", "stage", dur=23.5), fx("sea_wind", "stage", dur=9.0),
    sfx("thunder", dt=0.3), sfx("rain_loop"), sfx("wind_howl", dt=0.2),
    act("paul", "hold_on", to=P_BOW, y=DECK, face="viewer", snap=True),
    act("julius", "hold_on", face="viewer"),
    act("skipper", "steer", face="viewer"),
    line("pl_10", "narrator", "他们开船了。可是没多久，一阵狂风猛扑下来！呼——呼——！大浪把船推来推去。",
         "Off they sailed. But soon a wild wind came rushing down! Whoosh! Whoosh! Big waves tossed the ship about.",
         "Acts 27:13-15", dir="exciting and quick, wide-eyed; big on 呼——呼—— / 'Whoosh!'; thrilling, never frightening",
         pre=0.6, post=0.2),
    fx("wave_splash", "ship", dur=1.6, dt=-1.5),
    act("skipper", "walk", to=S_CARGO, y=DECK, face="viewer", dt=0.1),
    act("skipper", "talk", face="julius", dt=1.0),
    line("pl_11", "skipper", "抓紧！快把帆放下来！把货物扔到海里，让船轻一点！",
         "Hold on! Lower the sail! Throw the cargo overboard to make the ship lighter!",
         "Acts 27:17-19", dir="shouting over the wind, urgent and busy; no longer laughing", pre=0.9, post=0.2),
    prop("malta/sail", show=False, grow=0.6, dt=-0.8),
    act("skipper", "throw", face="viewer", dt=0.0),
    prop("malta/cargo", show=False, grow=0.5, dt=1.1),
    sfx("cargo_splash", dt=1.3), fx("wave_splash", "ship", dur=1.4, dt=1.3),
    sfx("thunder", dt=2.0),
    line("pl_12", "narrator", "一天又一天，看不见太阳，也看不见星星。大家都害怕极了。",
         "For days and days there was no sun and no stars. Everyone was very frightened.",
         "Acts 27:20", dir="slower and quieter, a little sad; soft at the end so the next scene can bring hope",
         pre=1.4, post=0.4),
    act("skipper", "hold_on", face="viewer", dt=-3.0),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "夜里的天使", "An angel in the night", "fixed", "paul", dist=0.55, height=0.26, yawDeg=20,
         desc="Night on the dark deck, rain still falling. Paul kneels at the bow and prays. A column of light comes "
              "down over the water and the angel stands in it, wings wide, speaking gently to him."),
    music("night_angel"),
    fx("night", "stage", dur=24.0), fx("storm_rain", "stage", dur=6.0),
    prop("julius", show=False), act("julius", "idle", to=PARK, y=0.0, snap=True),
    prop("skipper", show=False), act("skipper", "idle", to=PARK, y=0.0, snap=True),
    act("paul", "pray", to=P_BOW, y=DECK, face="viewer", snap=True),
    line("pl_13", "narrator", "那天夜里，保罗跪下来祷告。忽然，一位天使站在他身边！",
         "That night Paul knelt and prayed. Suddenly an angel was standing beside him!",
         "Acts 27:23", dir="hushed, a sense of wonder growing", pre=0.6, post=0.2),
    prop("gabriel", show=True, grow=0.5, dt=-1.6),
    act("gabriel", "hover", to=ANGEL, y=ANGEL_Y, face="paul", snap=True, dt=-1.6),
    fx("descend_light", "gabriel", dur=3.0, dt=-1.6),
    sfx("angel_shimmer", dt=-1.6),
    fx("bless_glow", "gabriel", dur=9.0, dt=0.2),
    act("gabriel", "talk", face="paul", dt=0.0),
    line("pl_14", "gabriel", "保罗，不要怕！你一定会到罗马。上帝要保护这船上所有的人！",
         "Don't be afraid, Paul! You will reach Rome. And God will keep everyone on this ship safe!",
         "Acts 27:24", dir="warm, bright, gentle; sure and comforting, never booming", pre=0.3, post=0.4),
    act("gabriel", "bless", face="paul", dt=-0.2),
    fx("feather_fall", "gabriel", dur=2.5, dt=0.6),
    act("gabriel", "fly_up", face="viewer", dt=1.4),
    prop("gabriel", show=False, dt=3.9, grow=0.4),
    pause(1.0),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "大家放心吧！", "Take heart!", "fixed", "paul", dist=0.62, height=0.28, yawDeg=-20,
         desc="Grey morning on deck. Paul stands up in the middle and opens his arms wide to everyone. The captain "
              "blinks, unbelieving; Julius steps closer and nods."),
    music("take_heart"),
    act("gabriel", "idle", to=PARK, y=0.0, snap=True),
    prop("julius", show=True), act("julius", "idle", to=J_DECK, y=DECK, face="paul", snap=True),
    prop("skipper", show=True), act("skipper", "hold_on", to=S_HELM, y=DECK, face="paul", snap=True),
    act("paul", "encourage", to=P_DECK, y=DECK, face="viewer", snap=True),
    fx("cloud_drift", "stage", dur=22.0),
    line("pl_15", "paul", "大家放心吧！上帝的天使告诉我：我们一个人也不会少，只是船保不住了。",
         "Take heart, everyone! God's angel told me: not one of us will be lost. Only the ship will be lost.",
         "Acts 27:22-24", dir="strong and warm, lifting everyone up; joyful conviction", pre=0.4, post=0.3),
    fx("faith_glow", "paul", dur=5.6, dt=-0.2),
    act("paul", "talk", face="viewer", dt=-0.2),
    line("pl_16", "paul", "我相信上帝，他怎么说，就一定怎么成就！",
         "I trust God. It will happen just as He told me!",
         "Acts 27:25", dir="simple, certain, glowing", pre=0.2, post=0.3),
    act("skipper", "surprised", face="paul", dt=-0.3),
    line("pl_17", "skipper", "真的吗？一个人都不会少？",
         "Really? Not one of us will be lost?",
         "Acts 27:22", dir="the boastful voice now small and amazed; hope creeping in", pre=0.2, post=0.3),
    act("julius", "talk", face="paul", dt=-0.2),
    line("pl_18", "julius", "保罗，上次我应该听你的。这一次，我听你的！",
         "Paul, I should have listened to you last time. This time, I will!",
         "Acts 27:21, 31-32", dir="honest and humble, then firm and friendly", pre=0.2, post=0.4),
    act("paul", "cheer", face="julius", dt=-0.2),
    act("skipper", "idle", face="paul", dt=0.0),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "吃点东西吧", "Let's eat!", "fixed", "paul", dist=0.55, height=0.26, yawDeg=-10,
         desc="Dawn light. Paul holds up a round loaf, thanks God for it and breaks it. The captain sits down and "
              "munches happily; Julius smiles. Somewhere below, many people cheer."),
    music("bread_at_dawn"),
    fx("dawn_glow", "stage", dur=20.0),
    act("paul", "idle", to=P_DECK, y=DECK, face="viewer", snap=True),
    act("skipper", "idle", to=S_EAT, y=DECK, face="paul", snap=True),
    act("julius", "idle", to=J_EAT, y=DECK, face="paul", snap=True),
    line("pl_19", "narrator", "第十四天，天快亮了。大家已经很久没吃东西了。",
         "On the fourteenth day, at dawn, nobody had eaten for a long, long time.",
         "Acts 27:27, 33", dir="gentle, a sleepy dawn hush", pre=0.4, post=0.2),
    prop("paul/bread", show=True, dt=-0.5),
    act("paul", "give_thanks", face="viewer", dt=-0.4),
    line("pl_20", "paul", "大家吃点东西吧！你们连一根头发都不会少。谢谢上帝赐给我们面包！",
         "Please eat something, everyone! Not one hair on your heads will be lost. Thank You, God, for this bread!",
         "Acts 27:34-35", dir="caring like a father at the table; the thank-you is a real little prayer",
         pre=0.2, post=0.3),
    sfx("bread_break", dt=-0.6),
    act("skipper", "eat", face="paul", dt=0.0),
    act("julius", "cheer", face="paul", dt=0.4),
    sfx("crowd_cheer", dt=1.0),
    fx("heart_glow", "paul", dur=5.0, dt=0.3),
    line("pl_21", "narrator", "保罗掰开饼吃了，大家都高兴起来，一起吃。船上一共有二百七十六个人呢！",
         "Paul broke the bread and ate, and everyone cheered up and ate too. Two hundred and seventy-six people!",
         "Acts 27:35-37", dir="warming up, glad; a playful wow on the big number", pre=0.3, post=0.4),
    prop("paul/bread", show=False, dt=0.0),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "搁浅了！", "Stuck on the sand!", "fixed", "ship", dist=0.72, height=0.30, yawDeg=-30,
         desc="Daylight. The captain at the bow points at a sandy beach. Crunch! The ship jolts to a stop on the "
              "sandbank; waves crash over the back of the ship, and the curled stern breaks away. Julius gives the "
              "order."),
    music("aground"),
    act("paul", "idle", to=P_MID, y=DECK, face="beach", snap=True),
    act("skipper", "point", to=S_BOW, y=DECK, face="beach", snap=True),
    act("julius", "idle", to=J_DECK, y=DECK, face="beach", snap=True),
    line("pl_22", "skipper", "快看！有陆地，还有沙滩！我们冲过去！",
         "Look! Land, and a sandy beach! Let's run the ship onto it!",
         "Acts 27:39-40", dir="his old cheer is back: excited, loud, hopeful", pre=0.4, post=0.1),
    sfx("wood_crunch", dt=0.4), fx("dust_puff", "sandbar", dur=1.0, dt=0.4), fx("wave_splash", "ship", dur=1.6, dt=0.4),
    act("skipper", "hold_on", face="viewer", dt=0.4),
    act("paul", "hold_on", face="viewer", dt=0.45),
    act("julius", "hold_on", face="viewer", dt=0.5),
    line("pl_23", "narrator", "可是，咔嚓！船头卡在了沙洲上，一动也不动。大浪把船尾打碎了！",
         "But, crunch! The ship stuck fast on a sandbank, and big waves broke the back of it apart!",
         "Acts 27:41", dir="a sharp pop on 咔嚓 / 'crunch', then quick and dramatic, not scary", pre=0.9, post=0.2),
    fx("wave_splash", "stern", dur=1.6, dt=-1.8), sfx("crash_wave", dt=-1.8),
    prop("malta/stern", show=False, grow=0.5, dt=-1.4),
    act("julius", "command", face="viewer", dt=0.1),
    line("pl_24", "julius", "大家听着！会游泳的，游到岸上去！不会游泳的，抓住木板漂过去！",
         "Listen, everyone! Swimmers, swim to shore! Everyone else, hold on to a plank and float!",
         "Acts 27:43-44", dir="a clear commanding officer, calm and strong, caring for everyone", pre=0.3, post=0.3),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "一个也没有少", "Not one was lost", "fixed", "beach", dist=0.72, height=0.26, yawDeg=5,
         desc="Planks bob in the shallows. Paul, Julius and the captain wade out of the waves onto the beach, "
              "dripping, and cheer. Rain begins; along the beach comes a smiling islander, and a fire flares up."),
    music("all_safe"),
    prop("malta/planks", show=True, grow=0.6),
    sfx("splash_big", dt=0.1), sfx("splash_big", dt=0.6), sfx("splash_big", dt=1.1),
    act("paul", "wade", to=W_P, y=0.0, face="viewer", snap=True),
    act("julius", "wade", to=W_J, y=0.0, face="viewer", snap=True),
    act("skipper", "wade", to=W_S, y=0.0, face="viewer", snap=True),
    fx("wave_splash", "paul", dur=1.2, dt=0.2), fx("wave_splash", "skipper", dur=1.2, dt=0.6),
    act("paul", "wade", to=SH_P, face="viewer", dt=0.3),
    act("julius", "wade", to=SH_J, face="viewer", dt=0.4),
    act("skipper", "wade", to=SH_S, face="viewer", dt=0.5),
    line("pl_25", "narrator", "扑通！扑通！大家都上了岸。二百七十六个人，一个也没有少！",
         "Splash! Splash! Everyone reached the shore: two hundred and seventy-six people, and not one was lost!",
         "Acts 27:44", dir="bouncy on 扑通 / 'Splash', then a big happy counting voice", pre=0.6, post=0.2),
    act("paul", "cheer", face="viewer", dt=-0.6),
    act("skipper", "cheer", face="viewer", dt=-0.5),
    act("julius", "cheer", face="viewer", dt=-0.4),
    sfx("crowd_cheer", dt=-0.6),
    fx("golden_rays", "paul", dur=4.0, dt=-0.4),
    line("pl_26", "paul", "上帝说到做到！",
         "God kept His promise!",
         "Acts 27:25, 44", dir="pure joy, almost laughing", pre=0.3, post=0.4),
    fx("storm_rain", "stage", dur=14.0, dt=0.2), sfx("rain_loop", dt=0.2),
    prop("publius", show=True, dt=0.2),
    act("publius", "walk", to=PB_IN, y=0.0, face="paul", snap=True, dt=0.2),
    act("publius", "walk", to=FIRE_PB, face="paul", dt=0.6),
    line("pl_27", "narrator", "这个岛叫马耳他。天下着雨，又冷又湿，可是岛上的人特别好。",
         "The island was called Malta. It was cold and rainy, but the islanders were very, very kind.",
         "Acts 28:1-2", dir="cosy storytelling, a smile on 特别好 / 'very, very kind'", pre=0.3, post=0.2),
    fx("beach_fire", "fire", dur=62.0, dt=-1.0), sfx("fire_crackle", dt=-1.0),
    act("publius", "welcome", face="paul", dt=-0.3),
    line("pl_28", "publius", "欢迎！欢迎！快来烤烤火，暖和暖和！",
         "Welcome, welcome! Come and warm up by the fire!",
         "Acts 28:2, 7", dir="a cheerful, generous host, bright and bubbly", pre=0.2, post=0.2),
    act("paul", "walk", to=FIRE_P, face="fire", dt=0.0),
    act("julius", "idle", face="fire", dt=0.2),
    act("skipper", "idle", face="fire", dt=0.3),
    pause(1.2),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "火里的蛇", "A snake in the fire", "fixed", "fire", dist=0.55, height=0.24, yawDeg=-15,
         desc="Around the crackling fire. Paul carries a bundle of sticks to the flames; a little brown snake slips "
              "out and grabs his hand. Everyone gasps. Paul shakes it off into the fire (a puff of smoke) and holds "
              "up his hand: not a scratch. The islander stares, then grins."),
    music("snake_fire"),
    act("julius", "idle", to=FIRE_J, y=0.0, face="fire", snap=True),
    act("skipper", "idle", to=FIRE_S, y=0.0, face="fire", snap=True),
    act("publius", "idle", to=FIRE_PB, y=0.0, face="fire", snap=True),
    act("paul", "idle", to=STICKS_P, y=0.0, face="sticks", snap=True),
    act("paul", "gather", face="sticks", dt=0.2),
    prop("paul/sticks", show=True, dt=1.0),
    act("paul", "walk", to=FIRE_P, face="fire", dt=2.2),
    act("paul", "feed_fire", face="fire", dt=3.6),
    prop("paul/sticks", show=False, dt=4.4),
    line("pl_29", "narrator", "保罗把一捆柴放进火里。忽然，一条毒蛇钻出来，咬住了他的手！",
         "Paul put a bundle of sticks on the fire. Suddenly a snake slid out and bit his hand!",
         "Acts 28:3", dir="cosy at first, then a quick surprise on 忽然 / 'Suddenly'; exciting, not scary",
         pre=0.4, post=0.1),
    prop("paul/viper", show=True, grow=0.2, dt=-0.9), sfx("snake_hiss", dt=-0.9),
    act("publius", "gasp", face="paul", dt=-0.4),
    act("skipper", "surprised", face="paul", dt=-0.3),
    line("pl_30", "publius", "哎呀！毒蛇！他一定是个坏人！",
         "Oh no! A snake! He must be a bad man!",
         "Acts 28:4", dir="a comic gasp, eyes popping; jumping to conclusions", pre=0.2, post=0.2),
    act("paul", "shake_off", face="fire", dt=-1.3),           # while Publius is still gasping: ~4 s on the hand
    prop("paul/viper", show=False, dt=-0.8),
    fx("steam_puff", "fire", dur=1.6, dt=-0.7), sfx("fire_flare", dt=-0.7),
    line("pl_31", "narrator", "保罗把蛇甩进火里。大家等啊等……可他一点事也没有！",
         "Paul shook the snake off into the fire. Everyone waited and waited... but he was perfectly fine!",
         "Acts 28:5-6", dir="calm and a bit amused; draw out 等啊等 / 'waited and waited', then a cheerful pop",
         pre=0.9, post=0.2),
    act("paul", "idle", face="publius", dt=-2.0),
    act("publius", "amazed", face="paul", dt=-0.4),
    line("pl_32", "publius", "他真的没事！他……他是神吗？",
         "He's really fine! Is he... is he a god?",
         "Acts 28:6", dir="amazed whisper growing into awe; comic", pre=0.2, post=0.2),
    act("paul", "talk", face="publius", dt=-0.1),
    fx("faith_glow", "paul", dur=5.0, dt=0.4),
    line("pl_33", "paul", "不，我只是个普通人。是真正的上帝保护了我！",
         "No, I'm just an ordinary man. It's the one true God who kept me safe!",
         "Acts 14:15; 28:5", dir="a friendly laugh, then sincere and clear", pre=0.2, post=0.4),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "保罗的祷告", "Paul prays", "fixed", "bed", dist=0.55, height=0.24, yawDeg=20,
         desc="On the shady porch of the white house on the hill an old man lies in bed, flushed with fever. Paul "
              "kneels at his head, lays his hands on him and prays. Light; the old man sits up, beaming. His son "
              "claps his hands."),
    music("healing"),
    prop("julius", show=False), act("julius", "idle", to=PARK, y=0.0, snap=True),
    prop("skipper", show=False), act("skipper", "idle", to=PARK, y=0.0, snap=True),
    prop("elder", show=True),
    act("elder", "lie_sick", to=ELDER_BED, y=BED_Y, face="viewer", snap=True),
    act("publius", "talk", to=PB_BED, y=0.0, face="paul", snap=True),
    act("paul", "idle", to=P_PORCH, y=0.0, face="publius", snap=True),
    line("pl_34", "publius", "我叫部百流。保罗，我爸爸病了，发着高烧……你能帮帮他吗？",
         "I'm Publius. Paul, my father is sick with a fever... can you help him?",
         "Acts 28:7-8", dir="worried and hopeful, soft; a loving son", pre=0.4, post=0.3),
    act("paul", "walk", to=PRAY_P, face="bed", dt=-0.2),
    act("paul", "lay_hands", face="elder", dt=1.0),
    line("pl_35", "paul", "主耶稣，求你医治他，让他好起来！",
         "Lord Jesus, please heal him and make him well!",
         "Acts 28:8", dir="a quiet, trusting prayer, eyes closed", pre=1.4, post=0.3),
    fx("golden_rays", "elder", dur=4.0, dt=0.0), sfx("sparkle_up", dt=0.0),
    act("elder", "sit_up", face="viewer", dt=0.6),   # he sits up in bed: keep his yaw (the bed runs along x)
    fx("heart_glow", "elder", dur=5.0, dt=1.0),
    act("publius", "cheer", face="elder", dt=1.4),
    line("pl_36", "narrator", "保罗为他祷告，他的病就好了！后来，岛上的病人都来了，也都被治好了。",
         "Paul prayed for him, and he was healed! Then the other sick people came, and they were healed too.",
         "Acts 28:8-9", dir="joyful and warm, a wonder in the voice", pre=0.8, post=0.4),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "上帝说到做到", "God keeps His promises", "orbit", "beach", dist=0.85, height=0.32, yawDeg=15,
         desc="Evening gold on the beach. A whole ship with a yellow sail rides in the bay again. Everyone stands in "
              "a row and waves: the captain, Julius, Paul, Publius and his father. Paul looks at the child and "
              "smiles."),
    music("promise_finale"),
    fx("sunset_glow", "stage", dur=24.0),
    prop("malta/stern", show=True, grow=0.8), prop("malta/sail", show=True, grow=0.8, dt=0.3),
    prop("malta/cargo", show=True, dt=0.3), prop("malta/planks", show=False, grow=0.4),
    prop("julius", show=True), prop("skipper", show=True),
    act("skipper", "wave", to=END_S, y=0.0, face="viewer", snap=True),
    act("julius", "idle", to=END_J, y=0.0, face="viewer", snap=True),
    act("paul", "idle", to=END_P, y=0.0, face="viewer", snap=True),
    act("publius", "wave", to=END_PB, y=0.0, face="viewer", snap=True),
    act("elder", "wave", to=END_E, y=0.0, face="viewer", snap=True),
    line("pl_37", "narrator", "三个月后，他们坐船出发了。保罗终于到了罗马，就像上帝说的一样！",
         "Three months later they sailed on, and Paul reached Rome at last, just as God had said!",
         "Acts 28:10-11, 14-16", dir="warm and satisfied, building to a happy finish", pre=0.4, post=0.3),
    act("paul", "talk", face="viewer", dt=-0.2),
    fx("heart_glow", "paul", dur=5.0, dt=0.4),
    line("pl_38", "paul", "小朋友，遇到风暴的时候不要怕！上帝和你在一起，他说到做到！",
         "When storms come, don't be afraid! God is with you, and He always keeps His promises!",
         "Acts 27:24-25", dir="straight to the child: warm, brave, smiling", pre=0.3, post=0.3),
    act("paul", "wave", face="viewer", dt=0.0),
    act("julius", "cheer", face="viewer", dt=0.1),
    act("skipper", "cheer", face="viewer", dt=0.2),
    act("publius", "cheer", face="viewer", dt=0.2),
    fx("confetti", "stage", dur=4.0, dt=0.2), sfx("crowd_cheer", dt=0.2),
    pause(2.0),
]
