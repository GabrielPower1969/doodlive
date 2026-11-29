"""The Tower of Babel — the play, as beats relative to each other (docs/babel/CONTRACT.md §5).

`tools/story/build_timeline.py babel` turns this into assets/babel/timeline.json, placing every line by the real voice
durations (an estimate until the voices exist). Helpers: shot / line / act / fx / sfx / music / prop / pause (same as
every pack), plus `path()`, `hide()` and `show()` below (copied from docs/saul/storyboard/story.py).
Marks are art-width units on the page (x right, z toward the viewer); the set's marks are in CONTRACT.md §6.
`face` takes an actor id, "viewer", or a set node name ("tower", "kiln", "platform", "tarPit").

One page, one place: the plain of Shinar. The tower rises at the back centre in four tiers that pop in one by one
(`towerBase`, `tower2`, `tower3`, `tower4`, then the unfinished `scaffold` on top); the brick kiln is at the back left
with the drying bricks in front of it, the brick platform (where the chief builder makes his speech) left of centre,
the tar pit and the tents at the back right, a palm at the front right. The people arrive from the right (the east).

Staging rules (learned in Jonah, Miracles, The King Who Serves, He Is Risen! and Saul):
- An actor who is not in a scene is HIDDEN and PARKED (`hide()`): moved with snap=True to PARK, beyond the page.
- No camera targets "all": shots target an actor or a set node.
- Multi-leg moves use `path()`: each leg starts when the previous one ends at the clip's planned speed (V_*).
- God is never shown in body: He is a light (`lord_descends`, an alias of `descend_light`, on the tower top) and a
  voice (who="god", not in CAST; StoryDirector skips the talking head for a speaker with no actor).
- The confusion lines (S07, S11) are spoken in French, German, Japanese, Spanish and Portuguese in BOTH the zh and the
  en voice track (cast_babel.json `speakLang`); the subtitle shows the words and a short gloss in brackets.
- Props take their colour from printed regions (CONTRACT §3); a prop is shown only while it is in a hand.
- Effect durations end at the shot change (F2); they are set from the estimate and re-set after the voices re-time.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py
import math

ID = "babel"
CAST = ["boss", "brick", "strong", "mixer", "lanky", "stocky"]
SET = "shinar"

PARK = (0.80, 0.30)            # hidden actors wait here, beyond the page
PLAT_Y = 0.055                 # top of the brick platform
# planned travel speeds (art units / s): the clips.json naturalSpeed of the Saul clips these are built from
V_MARCH = 0.110                # the chief builder's proud strut (Saul's march)
V_PUFF = 0.085                 # Lanky and Stocky trotting with bricks (the guards' walk_puff)
V_WALK = 0.090                 # an ordinary walk

# the set (CONTRACT §6): tower front face z -0.285 (base tier), kiln mouth z -0.345, platform x -0.40..-0.27,
# z -0.26..-0.17, tar pit centre (0.38, -0.40)
PLAT = (-0.335, -0.215)          # the chief builder on the platform (y PLAT_Y), facing the crowd
KILN_FRONT = (-0.47, -0.23)    # the old brickmaker at the kiln mouth
TAR_FRONT = (0.38, -0.26)      # the tar mixer at the tar pit
TOWER_FOOT = (0.0, -0.17)      # in front of the tower, 0.115 clear of the base tier
# the crowd in S03, a loose arc in front of the platform
C_BRICK = (-0.16, -0.04)
C_STRONG = (-0.04, -0.10)
C_LANKY = (0.08, -0.03)
C_STOCKY = (0.19, -0.09)
C_MIXER = (0.31, -0.03)
# S07-S08 the muddle: a ring round the chief builder in front of the tower
M_BOSS = (0.0, -0.10)
M_LANKY = (-0.16, -0.06)
M_STOCKY = (0.16, -0.05)
M_MIXER = (0.29, 0.01)
M_STRONG = (-0.30, 0.00)
M_BRICK = (0.42, 0.06)
ROW_Z = 0.10                   # the finale row


def path(who, clip, pts, dt, v, face=None):
    """Walk `who` through the marks `pts` (the first is where it stands): one act per leg, each leg timed at the
    planned speed v so the next leg starts when this one ends. Returns (events, seconds)."""
    out, t = [], dt
    for a, b in zip(pts, pts[1:]):
        out.append(act(who, clip, to=b, face=face if b == pts[-1] else None, dt=round(t, 3)))
        t += math.dist(a, b) / v
    return out, round(t - dt, 3)


def hide(who, dt=0.0):
    """Park an actor beyond the page and hide it (on a cut)."""
    return [act(who, "idle", to=PARK, snap=True, dt=dt), prop(who, show=False, dt=dt)]


def show(who, clip, to, face, y=0.0, dt=0.0):
    """Place an actor on a cut and make sure it is visible."""
    return [act(who, clip, to=to, y=y, face=face, snap=True, dt=dt), prop(who, show=True, dt=dt)]


# S01: the travellers arrive from the right (the east) along the front of the page
_arr_boss, T_ARR = path("boss", "walk", [(0.70, 0.02), (0.36, 0.02), (0.10, -0.02)], 0.3, V_WALK, face="viewer")
_arr_brick, _ = path("brick", "walk", [(0.82, 0.08), (0.46, 0.08), (0.22, 0.06)], 0.9, V_WALK, face="boss")
_arr_strong, _ = path("strong", "walk", [(0.92, -0.04), (0.50, -0.06), (0.34, -0.06)], 1.5, V_WALK, face="boss")
# S04: Lanky and Stocky carry bricks from the kiln and from the stacks to the tower foot and back
_carry_l, T_CL = path("lanky", "walk_puff", [(-0.42, -0.08), (-0.22, -0.10), (-0.08, -0.17)], 0.4, V_PUFF,
                      face="tower")
_carry_s, T_CS = path("stocky", "walk_puff", [(0.34, -0.12), (0.20, -0.15), (0.08, -0.17)], 1.0, V_PUFF,
                      face="tower")
# S05: the chief builder struts up and down in front of the tower, chin up
_strut, T_STRUT = path("boss", "march", [(-0.18, -0.12), (0.14, -0.12), (-0.04, -0.12)], 0.6, V_MARCH,
                       face="viewer")
# S11: the builders walk away in four directions; the mixer waves and walks off to the back right
# (staging sim: Lanky leaves behind Big Strong, Stocky right past the palm, nobody passes through anybody)
S11_BRICK = (0.06, 0.10)       # Brick waves from the front middle
S11_MIXER = (0.36, -0.14)      # the mixer waves from beside his tar pit
_off_g, _ = path("strong", "walk", [M_STRONG, (-0.48, 0.12), (-0.74, 0.12)], 1.0, V_WALK)
_off_l, _ = path("lanky", "walk", [M_LANKY, (-0.36, -0.10), (-0.74, -0.10)], 2.8, V_WALK)
_off_s, _ = path("stocky", "walk", [M_STOCKY, (0.30, 0.12), (0.50, 0.10), (0.74, 0.02)], 1.6, V_WALK)

SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "一样的话", "One language", "fixed", "boss", dist=0.75, height=0.26, yawDeg=20,
         desc="Long ago, on a wide flat plain under a big sky. A small band of travellers walks in from the right "
              "(the east): a proud young chief builder in a red tunic and blue cloak, a small round old brickmaker, a "
              "big strong builder. They stop and look round at the flat land."),
    music("one_people"),
    *hide("mixer"), *hide("lanky"), *hide("stocky"),
    act("boss", "walk", to=(0.70, 0.02), face="viewer", snap=True),
    act("brick", "walk", to=(0.82, 0.08), face="viewer", snap=True),
    act("strong", "walk", to=(0.92, -0.04), face="viewer", snap=True),
    prop("shinar/towerBase", show=False), prop("shinar/tower2", show=False), prop("shinar/tower3", show=False),
    prop("shinar/tower4", show=False), prop("shinar/scaffold", show=False),
    prop("boss/plan", show=False), prop("brick/brick", show=False), prop("mixer/brick", show=False),
    *_arr_boss, *_arr_brick, *_arr_strong,
    fx("dust_road", "boss.root", dur=6.0, dt=0.3),
    line("bb_01", "narrator", "很久很久以前，全世界的人都说一样的话。",
         "Long, long ago, everyone in the whole world spoke the same language.",
         "Genesis 11:1", dir="storyteller, warm and wide, 'once upon a time'", pre=0.8, post=0.3),
    line("bb_02", "narrator", "他们从东边走来，到了示拿，找到一片又大又平的平原。",
         "They came from the east to the land of Shinar, and found a wide, flat plain.",
         "Genesis 11:2", dir="travelling rhythm, a little wonder on 又大又平 / 'wide, flat'", pre=0.3, post=0.3),
    act("boss", "talk", face="brick", dt=-0.6),
    line("bb_03", "boss", "看哪！这么平的地！我们就住在这儿吧！",
         "Look! Such flat land! Let's live right here!",
         "Genesis 11:2", dir="young, bright, full of plans; a big gesture in the voice", pre=0.2, post=0.2),
    act("brick", "cheer", face="boss", dt=0.0), act("strong", "laugh", face="boss", dt=0.2),
    act("boss", "idle", face="viewer", dt=1.0),
    pause(1.4),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "做砖", "Making bricks", "fixed", "kiln", dist=0.62, height=0.24, yawDeg=-15,
         desc="The kiln at the back left glows; rows of mud bricks dry in the sun in front of it. The old brickmaker "
              "holds up a brick proudly. At the tar pit a cheerful mixer with a striped head cloth stirs the black "
              "tar. The strong builder laughs."),
    music("bricks"),
    *show("brick", "talk", KILN_FRONT, "viewer"), prop("brick/brick", show=True),
    *show("strong", "idle", (-0.26, -0.08), "brick"),
    *show("mixer", "idle", TAR_FRONT, "brick"),
    *hide("boss"),
    fx("kiln_fire", "shinar.kiln", dur=17.0), fx("tar_bubbles", "shinar.tarPit", dur=17.0),
    sfx("fire_crackle", dt=0.4),
    line("bb_04", "brick", "大家来做砖吧！把泥做成砖，再用火烧得硬硬的！",
         "Come on, let's make bricks! Mud into bricks, then bake them hard in the fire!",
         "Genesis 11:3", dir="an old craftsman, small and round, cheerful and proud of his work", pre=0.8, post=0.2),
    act("strong", "laugh", face="brick", dt=0.0),
    act("mixer", "offer", face="brick", dt=0.2), prop("mixer/brick", show=True, dt=0.2),
    line("bb_05", "mixer", "还有黑黑的沥青，可以把砖粘在一起！",
         "And sticky black tar, to glue the bricks together!",
         "Genesis 11:3", dir="cheerful, a little sing-song, pleased with his sticky tar", pre=0.4, post=0.2),
    act("mixer", "laugh", face="brick", dt=0.2), prop("mixer/brick", show=False, dt=0.2),
    act("brick", "idle", face="mixer", dt=0.0),
    line("bb_06", "narrator", "他们拿砖当石头，拿沥青当灰泥。",
         "They used bricks instead of stone, and tar instead of mortar.",
         "Genesis 11:3", dir="plain and clear, a craftsman's satisfaction", pre=0.4, post=0.4),
    prop("brick/brick", show=False),
    pause(0.8),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "我们要出名", "A name for ourselves", "fixed", "platform", dist=0.78, height=0.26, yawDeg=20,
         desc="The chief builder stands on the brick platform and unrolls his big plan for everyone; the builders "
              "gather in front of him. The first tier of the tower already stands behind them."),
    music("big_plan"),
    prop("shinar/towerBase", show=True, grow=0.5),
    *show("boss", "show_plan", PLAT, "stocky", y=PLAT_Y), prop("boss/plan", show=True, dt=0.33),
    *show("brick", "listen", C_BRICK, "boss"), *show("strong", "idle", C_STRONG, "boss"),
    *show("lanky", "listen", C_LANKY, "boss"), *show("stocky", "listen", C_STOCKY, "boss"),
    *show("mixer", "listen", C_MIXER, "boss"),
    act("boss", "preach", face="stocky", dt=2.4),
    line("bb_07", "boss", "大家听着！我们要建一座城，再盖一座高塔，塔顶要通到天上！",
         "Listen, everyone! We'll build a city, and a tower so tall it reaches the sky!",
         "Genesis 11:4", dir="proud, loud, a born showman; a big rise on 天上 / 'the sky'", pre=2.6, post=0.3),
    line("bb_08", "boss", "这样，全世界都会知道我们有多了不起！",
         "Then the whole world will know how great we are!",
         "Genesis 11:4", dir="puffed-up, delighted with himself", pre=0.2, post=0.3),
    act("lanky", "wave", face="boss", dt=0.0), act("stocky", "boast", face="boss", dt=0.2),
    act("strong", "laugh", face="boss", dt=0.1),
    act("brick", "nervous", face="boss", dt=0.6),
    line("bb_09", "brick", "通到天上？我们……要不要先问问上帝呢？",
         "Up to the sky? Shouldn't we... ask God first?",
         "Genesis 11:4 (our addition)", dir="small, worried, gentle; a careful little question", pre=0.8, post=0.3),
    act("boss", "angry_talk", face="brick", dt=-0.2),
    line("bb_10", "boss", "不用问！我们自己就行！",
         "No need! We can do it all by ourselves!",
         "Genesis 11:4", dir="brushing it off, bossy, a stamp in the voice", pre=0.1, post=0.3),
    act("boss", "show_plan", face="stocky", dt=0.2),
    act("lanky", "idle", face="boss", dt=0.0), act("stocky", "idle", face="boss", dt=0.0),
    pause(1.0),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "越盖越高", "Higher and higher", "fixed", "tower", dist=0.82, height=0.30, yawDeg=-10,
         desc="Busy building: tall thin Lanky and short round Stocky trot to and fro with bricks, puffing. The "
              "tower grows: a second tier, then a third pop up behind them."),
    music("building"),
    *hide("boss"), *hide("brick"), *hide("strong"), prop("boss/plan", show=False),
    *show("mixer", "idle", TAR_FRONT, "tower"),
    *show("lanky", "walk_puff", (-0.42, -0.08), "tower"), *show("stocky", "walk_puff", (0.34, -0.12), "tower"),
    *_carry_l, *_carry_s,
    act("lanky", "puff", face="stocky", dt=round(0.4 + T_CL, 2)),
    act("stocky", "puff", face="lanky", dt=round(1.0 + T_CS, 2)),
    prop("shinar/tower2", show=True, dt=1.2, grow=0.6), sfx("build_pop", dt=1.2),
    fx("dust_puff", "shinar.tower2", dur=1.2, dt=1.2),
    line("bb_11", "narrator", "大家天天搬砖，塔一层一层，越盖越高。",
         "Day after day they carried bricks, and the tower grew higher, layer by layer.",
         "Genesis 11:4", dir="busy, rhythmic, a building-site bounce", pre=0.8, post=0.3),
    prop("shinar/tower3", show=True, dt=0.0, grow=0.6), sfx("build_pop", dt=0.0),
    fx("dust_puff", "shinar.tower3", dur=1.2, dt=0.0),
    act("stocky", "talk", face="lanky", dt=0.2),
    line("bb_12", "stocky", "哎哟，砖好重啊！我的胳膊都变成面条了！",
         "Oof, these bricks are so heavy! My arms feel like noodles!",
         "Genesis 11:3-4", dir="round, gruff, puffing, comic grumble", pre=0.6, post=0.2),
    fx("sweat_drops", "stocky.head", dur=2.5, dt=-2.0),
    act("lanky", "listen", face="stocky", dt=0.0),
    line("bb_13", "lanky", "嘘！别让工头听见！",
         "Shh! Don't let the boss hear you!",
         "Genesis 11:4", dir="thin, high, a nervous comic whisper", pre=0.2, post=0.4),
    act("stocky", "idle", face="lanky", dt=0.0),
    pause(1.0),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "骄傲的心", "A proud heart", "fixed", "tower", dist=0.95, height=0.40, yawDeg=8,
         desc="The tower is very tall now: a fourth tier and a wooden scaffold on top. The chief builder struts up "
              "and down in front of it with his chin in the air, pointing up: higher!"),
    music("proud"),
    *hide("mixer"), *hide("lanky"), *hide("stocky"),
    prop("shinar/tower4", show=True, dt=0.4, grow=0.6), prop("shinar/scaffold", show=True, dt=1.0, grow=0.5),
    sfx("build_pop", dt=0.4),
    *show("boss", "march", (-0.18, -0.12), "viewer"),
    *_strut,
    act("boss", "angry_talk", face="viewer", dt=round(0.6 + T_STRUT, 2)),
    line("bb_14", "boss", "再高一点！再高一点！我们的名字要最大！",
         "Higher! Higher! Our name will be the greatest of all!",
         "Genesis 11:4", dir="proud and bossy, almost singing it, very pleased with himself",
         pre=round(0.6 + T_STRUT + 0.2, 2), post=0.3),
    act("boss", "idle", face="tower", dt=0.4),
    line("bb_15", "narrator", "他们只想让自己出名，却把上帝忘了。",
         "They only wanted to make themselves famous. They forgot all about God.",
         "Genesis 11:4", dir="gentle, a little sad, slower", pre=0.4, post=0.6),
    pause(0.6),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "上帝来看", "God comes down", "fixed", "tower", dist=1.05, height=0.46, yawDeg=0,
         desc="A soft golden light comes down from the sky onto the top of the tower. The builders below do not "
              "notice; they keep working. God speaks, calm and kind; nobody is frightened."),
    music("god_sees"),
    *hide("boss"),
    fx("lord_descends", "shinar.scaffold", dur=26.0, dt=0.4), sfx("appear_chime", dt=0.6),
    *show("lanky", "walk_puff", (-0.30, -0.08), "tower"), act("lanky", "walk_puff", to=(-0.10, -0.17), face="tower",
                                                              dt=0.3),
    *show("stocky", "idle", (0.14, -0.15), "tower"), *show("mixer", "idle", TAR_FRONT, "tower"),
    line("bb_16", "narrator", "上帝从天上下来，看看人们盖的城和塔。",
         "The Lord came down to see the city and the tower the people were building.",
         "Genesis 11:5", dir="hushed wonder, slow and warm", pre=1.2, post=0.4),
    act("lanky", "idle", face="tower", dt=-1.0),
    line("bb_17", "god", "看哪，他们是一家人，说一样的话。可是他们只为自己的名字盖塔。",
         "Look, they are one people, with one language. But they are building only for their own name.",
         "Genesis 11:6", dir="calm, warm, fatherly, a little sad; never angry; the same God as in Jonah",
         pre=0.4, post=0.4),
    line("bb_18", "god", "骄傲会伤害他们。我要变乱他们的话，让他们彼此听不懂。",
         "Pride will hurt them. I will mix up their words, so they cannot understand each other.",
         "Genesis 11:6-7", dir="gentle and firm, kind; a loving father protecting his children",
         pre=0.3, post=0.6),
    pause(0.4),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "听不懂了", "Mixed-up words", "fixed", "boss", dist=0.72, height=0.26, yawDeg=0,
         desc="In front of the tower the chief builder calls for a brick. One after another the builders answer, "
              "each in a different language, and each looks more puzzled than the last. Dizzy little stars spin over "
              "their heads."),
    music("muddle"),
    *show("boss", "angry_talk", M_BOSS, "lanky"),
    *show("lanky", "idle", M_LANKY, "boss"), *show("stocky", "idle", M_STOCKY, "boss"),
    *show("mixer", "idle", M_MIXER, "boss"), *show("strong", "idle", M_STRONG, "boss"),
    *show("brick", "idle", M_BRICK, "boss"),
    fx("words_mixed", "stage", dur=2.0, dt=0.2), sfx("swirl", dt=0.2),
    line("bb_19", "boss", "喂，快给我递一块砖！",
         "Hey, pass me a brick, quick!",
         "Genesis 11:7", dir="bossy, busy, impatient", pre=1.6, post=0.2),
    act("lanky", "shrug", face="boss", dt=0.0), fx("dizzy_stars", "lanky.head", dur=3.0, dt=0.3),
    line("bb_20", "lanky", "Comment ? Je ne comprends pas !（法语：什么？我听不懂！）",
         "Comment ? Je ne comprends pas ! (French: What? I don't understand!)",
         "Genesis 11:7", dir="French, thin and high, completely puzzled", pre=0.2, post=0.3),
    line("bb_21", "boss", "砖！我要砖！",
         "A BRICK! I need a BRICK!",
         "Genesis 11:7", dir="louder, slower, as if that would help; comic", pre=0.1, post=0.3),
    act("stocky", "amazed", face="boss", dt=0.0), fx("dizzy_stars", "stocky.head", dur=3.0, dt=0.3),
    line("bb_22", "stocky", "Was? Was sagst du da?（德语：啥？你说啥？）",
         "Was? Was sagst du da? (German: What? What are you saying?)",
         "Genesis 11:7", dir="German, round and gruff, baffled", pre=0.2, post=0.3),
    act("mixer", "offer", face="boss", dt=0.0), prop("mixer/brick", show=True, dt=0.3),
    fx("dizzy_stars", "mixer.head", dur=3.0, dt=0.3),
    line("bb_23", "mixer", "えっ？なに？わからないよ！（日语：咦？什么？我不懂！）",
         "Eh? Nani? Wakaranai yo! (Japanese: Huh? What? I don't get it!)",
         "Genesis 11:7", dir="Japanese, cheerful and confused, offering the wrong thing", pre=0.2, post=0.3),
    act("strong", "talk", face="boss", dt=0.0), fx("dizzy_stars", "strong.head", dur=3.0, dt=0.3),
    line("bb_24", "strong", "¿Qué? ¡No entiendo nada!（西班牙语：什么？我一点儿也不懂！）",
         "¿Qué? ¡No entiendo nada! (Spanish: What? I don't understand a thing!)",
         "Genesis 11:7", dir="Spanish, big warm voice, laughing in confusion", pre=0.2, post=0.3),
    act("brick", "startle", face="boss", dt=0.0), fx("dizzy_stars", "brick.head", dur=3.0, dt=0.3),
    line("bb_25", "brick", "O quê? Eu não entendo!（葡萄牙语：什么？我听不懂！）",
         "O quê? Eu não entendo! (Portuguese: What? I don't understand!)",
         "Genesis 11:7", dir="Portuguese, small old voice, startled", pre=0.2, post=0.4),
    act("brick", "nervous", face="boss", dt=0.0), act("mixer", "idle", face="boss", dt=0.0),
    prop("mixer/brick", show=False, dt=0.0),
    pause(0.6),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "乱成一团", "What a muddle", "fixed", "boss", dist=0.62, height=0.22, yawDeg=-12,
         desc="Everyone talks at once and nobody understands anybody. The chief builder turns round and round, "
              "then sits down hard on his bottom, dizzy stars over his head; the others shrug and scratch their "
              "heads."),
    music("muddle2"),
    act("lanky", "scratch_head", face="stocky", dt=0.0), act("stocky", "talk", face="lanky", dt=0.2),
    act("strong", "laugh", face="mixer", dt=0.3), act("mixer", "laugh", face="strong", dt=0.4),
    line("bb_26", "narrator", "谁也听不懂谁！你说东，他说西，大家乱成了一团！",
         "Nobody could understand anybody! One said this, another said that. What a muddle!",
         "Genesis 11:7", dir="playful, quick, enjoying the muddle", pre=0.6, post=0.2),
    act("boss", "talk", face="viewer", dt=0.0),
    line("bb_27", "boss", "你们……你们到底在说什么呀？",
         "What... what are you all saying?",
         "Genesis 11:7", dir="the bossiness gone, bewildered, a bit wobbly", pre=0.2, post=0.2),
    act("boss", "fall_down", face="viewer", dt=0.2), sfx("sit_thud", dt=0.9),
    fx("dizzy_stars", "boss.head", dur=3.5, dt=1.0),
    act("boss", "sit_look_up", face="viewer", dt=1.6),
    act("stocky", "idle", face="boss", dt=1.0),
    pause(3.2),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "停工了", "The work stops", "fixed", "tower", dist=0.92, height=0.36, yawDeg=-8,
         desc="The tower stands unfinished, the scaffold empty. The builders have put down their bricks. The chief "
              "builder sits on the ground in front of it and looks up sadly at his tower."),
    music("work_stops"),
    *hide("mixer"), *hide("strong"), *hide("brick"),
    act("boss", "sit_look_up", to=TOWER_FOOT, face="tower", snap=True),
    *show("lanky", "shrug", (-0.24, -0.10), "boss"), *show("stocky", "puff", (0.22, -0.10), "boss"),
    line("bb_28", "narrator", "塔再也盖不下去了。大家只好停了工。",
         "They could not go on building. The work on the tower stopped.",
         "Genesis 11:8", dir="quiet, slower, the music thins out", pre=1.0, post=0.4),
    line("bb_29", "boss", "我的塔……我的大名字……",
         "My tower... my great name...",
         "Genesis 11:8", dir="small, sad, a little comic sigh; not crying", pre=0.4, post=0.6),
    act("lanky", "idle", face="boss", dt=0.0),
    pause(0.8),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "巴别", "Babel", "fixed", "tower", dist=1.10, height=0.48, yawDeg=0,
         desc="The whole plain from the front: the unfinished tower in the middle, the kiln, the tar pit, the "
              "tents. A wind blows a little dust across the empty building site."),
    music("babel"),
    *hide("lanky"), *hide("stocky"),
    act("boss", "sit_look_up", to=TOWER_FOOT, face="tower", snap=True),
    fx("cloud_drift", "stage", dur=11.0, dt=0.2),
    line("bb_30", "narrator", "所以那座城叫巴别，意思是“变乱”，因为上帝在那里变乱了天下人的话。",
         "So the city was called Babel, which sounds like 'mixed up', because there the Lord mixed up the language "
         "of the whole world.",
         "Genesis 11:9", dir="clear, like explaining a secret word; a little smile on 变乱 / 'mixed up'",
         pre=1.0, post=0.8),
    pause(0.6),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "分散各地", "Scattered", "fixed", "tower", dist=0.90, height=0.30, yawDeg=0,
         desc="The builders wave goodbye to one another, each in his own language, and walk away in different "
              "directions: Lanky to the left, Stocky to the right, the strong builder off the front, the mixer "
              "waving from his tar pit."),
    music("scatter"),
    *hide("boss"),
    *show("lanky", "wave", M_LANKY, "stocky"), *show("stocky", "wave", M_STOCKY, "lanky"),
    *show("mixer", "wave", S11_MIXER, "lanky"), *show("strong", "wave", M_STRONG, "lanky"),
    *show("brick", "wave", S11_BRICK, "strong"),
    line("bb_31", "lanky", "Au revoir !（法语：再见！）",
         "Au revoir ! (French: Goodbye!)",
         "Genesis 11:8", dir="French, a shy little goodbye", pre=0.8, post=0.2),
    line("bb_32", "stocky", "Tschüss!（德语：再见！）",
         "Tschüss! (German: Bye!)",
         "Genesis 11:8", dir="German, gruff but friendly", pre=0.1, post=0.2),
    *_off_g, *_off_l, *_off_s,
    line("bb_33", "mixer", "さようなら！（日语：再见！）",
         "Sayōnara! (Japanese: Goodbye!)",
         "Genesis 11:8", dir="Japanese, cheerful, sing-song", pre=0.1, post=0.2),
    line("bb_34", "strong", "¡Adiós, amigos!（西班牙语：再见，朋友们！）",
         "¡Adiós, amigos! (Spanish: Goodbye, friends!)",
         "Genesis 11:8", dir="Spanish, big and warm", pre=0.1, post=0.2),
    prop("mixer", show=False, dt=0.6, grow=0.5),
    line("bb_35", "brick", "Tchau, tchau!（葡萄牙语：拜拜！）",
         "Tchau, tchau! (Portuguese: Bye-bye!)",
         "Genesis 11:8", dir="Portuguese, small old voice, a little sad", pre=0.3, post=0.3),
    line("bb_36", "narrator", "就这样，上帝让人们分散到世界各地，每个地方都说着不一样的话。",
         "And so the Lord scattered the people all over the world, each place with its own language.",
         "Genesis 11:8-9", dir="wide and calm, the map of the world opening up", pre=0.4, post=0.6),
    *hide("lanky"), *hide("stocky"), *hide("strong"),
    pause(0.4),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "为上帝而建", "Building for God", "fixed", "boss", dist=0.66, height=0.24, yawDeg=10,
         desc="In front of the unfinished tower the chief builder kneels down humbly beside the old brickmaker; "
              "then everyone stands in a row along the front in warm sunshine and waves to the child."),
    music("finale"),
    act("boss", "kneel", to=(-0.06, -0.10), face="viewer", snap=True), prop("boss", show=True),
    act("brick", "kneel_pray", to=(0.08, -0.10), face="viewer", snap=True), prop("brick", show=True),
    fx("prayer_glow", "boss.chest", dur=9.0, dt=0.6),
    line("bb_37", "boss", "我只想让自己出名……可是，上帝才是最伟大的。",
         "I only wanted to make my own name great... but God is the greatest of all.",
         "Genesis 11:4-9; Psalm 115:1", dir="humble, quiet, honest; a real change of heart", pre=1.0, post=0.4),
    act("brick", "talk", face="viewer", dt=-0.3),
    line("bb_38", "brick", "今天世界上有好多种不同的话，可是每一种，上帝都听得懂！",
         "Today the world speaks many, many languages, and God understands every one!",
         "Revelation 7:9", dir="warm and twinkly, straight to the child, a happy secret", pre=0.6, post=0.4),
    act("boss", "wave", to=(-0.20, ROW_Z), y=0.0, face="viewer", snap=True),
    act("brick", "cheer", to=(-0.08, ROW_Z), y=0.0, face="viewer", snap=True),
    *show("strong", "wave", (0.04, ROW_Z), "viewer"), *show("mixer", "wave", (0.16, ROW_Z), "viewer"),
    *show("lanky", "wave", (0.28, ROW_Z), "viewer"), *show("stocky", "wave", (0.40, ROW_Z), "viewer"),
    fx("golden_rays", "shinar.tower4", dur=12.0, dt=0.3), fx("heart_glow", "boss.chest", dur=3.0, dt=0.6),
    line("bb_39", "narrator", "我们盖房子、做事情，不是为了让自己出名，而是为了上帝。谦卑的心，上帝最喜欢。",
         "We don't build and work to make our own name great; we do it for God. And God loves a humble heart.",
         "Genesis 11:4; Psalm 127:1; 1 Peter 5:5", dir="warm, slow, a hush on the last words", pre=0.8, post=0.4),
    sfx("sparkle_up", dt=0.0),
    act("boss", "cheer", face="viewer", dt=0.0),
    pause(1.4),
]
