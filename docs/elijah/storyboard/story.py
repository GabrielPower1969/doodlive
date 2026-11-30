"""Elijah and the Fire from Heaven — the play, as beats relative to each other (docs/elijah/CONTRACT.md §5).

`tools/story/build_timeline.py elijah` turns this into assets/elijah/timeline.json, placing every line by the real voice
durations (an estimate until the voices exist). Helpers: shot / line / act / fx / sfx / music / prop / pause (same as
every pack), plus `path()`, `hide()` and `show()` (the same three helpers as docs/babel/storyboard/story.py).
Marks are art-width units on the page (x right, z toward the viewer); the set's marks are in CONTRACT.md §6.

One page, one place: the top of Mount Carmel. The ridge rises at the back with the sea far off on the right; the
altar of Baal stands at the back left (a neat stone table with its wood and its gift), the old broken altar of the Lord
at the back right (a few tumbled stones), with twelve big stones lying ready beside it. The trench, the water, the
cloud and the rain appear only when the story needs them.

Bible text: 1 Kings 18:1-2, 17-39, 41-45. Left out on purpose (CONTRACT §0, PLAN.md): the prophets cutting themselves
(v28) and what happened to them at the brook Kishon (v40). The bull is called "the gift" (祭物 / the offering) and is
drawn as a bundle on the wood, never as an animal on the page.

Staging rules (learned in Jonah, Miracles, The King Who Serves, He Is Risen!, Saul and Babel):
- An actor who is not in a scene is HIDDEN and PARKED (`hide()`): moved with snap=True to PARK, beyond the page.
- No camera targets "all": shots target an actor or a set node.
- God is never shown in body: He answers with fire (`fire_from_heaven`, an alias of `descend_light`, on the Lord's
  altar, then `altar_fire`, an alias of `bush_fire`) and later with rain (`storm_rain`). No voice line for God.
- The prophets of Baal are silly, never mocked or frightening: they hop, shout and shrug; the joke in S06 is Elijah's
  own words (v27), said with a smile.
- Props take their colour from printed regions (CONTRACT §3); a prop is shown only while it is in a hand.
- Effect durations end at the shot change; they are set from the estimate and re-set after the voices re-time.
"""
from tools_story import shot, line, act, fx, sfx, music, prop, pause   # provided by build_timeline.py
import math

ID = "elijah"
CAST = ["elijah", "ahab", "farmer", "baal1", "baal2"]
SET = "carmel"

PARK = (0.80, 0.30)            # hidden actors wait here, beyond the page
V_WALK = 0.090                 # an ordinary walk (art units / s)
V_HOP = 0.070                  # the prophets' hopping dance round their altar

# the set (CONTRACT §6)
BAAL_FRONT = (-0.27, -0.17)    # in front of Baal's altar (altar centre (-0.27, -0.30))
LORD_FRONT = (0.22, -0.15)     # in front of the Lord's altar, outside the trench (altar centre (0.22, -0.30))
STONES = (0.36, -0.20)         # the twelve stones lie here, right of the old altar
E_MID = (0.02, -0.06)          # Elijah between the two altars, facing the people
PRAY = (0.09, -0.21)           # S09-S10: Elijah kneels at the altar's front left (S10's camera, yaw 0, sees the fire past him)
AHAB_MARK = (-0.13, 0.02)
FARMER_MARK = (0.14, 0.05)
B1_MARK = (-0.36, -0.06)
B2_MARK = (-0.20, -0.04)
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


# S02: Elijah walks up the ridge path from the right to meet the king
_up_e, T_UP = path("elijah", "walk", [(0.70, 0.06), (0.34, 0.04), (0.10, -0.02)], 0.4, V_WALK, face="ahab")
# S05: the two prophets hop round their altar, front -> left side -> front
_LAP1 = [(-0.44, -0.20), (-0.33, -0.16), B1_MARK]          # two laps of a little triangle in front of the altar
_LAP2 = [(-0.10, -0.20), (-0.21, -0.16), B2_MARK]
_hop1, T_HOP1 = path("baal1", "dance", [B1_MARK] + _LAP1 + _LAP1, 0.3, V_HOP, face="baalAltar")
_hop2, T_HOP2 = path("baal2", "dance", [B2_MARK] + _LAP2 + _LAP2, 0.8, V_HOP, face="baalAltar")
# S08: the farmer carries the water jar from the stones to the altar three times (short trips)
POUR = (0.35, -0.22)            # the farmer pours from the altar's right side (the camera keeps the altar clear)
_jar1, T_JAR = path("farmer", "carry_jar", [(0.40, -0.04), POUR], 0.2, V_WALK, face="lordAltar")

SEQUENCE = [
    # S01 --------------------------------------------------------------------------------------------------------
    shot("S01", "没有雨", "No rain", "fixed", "farmer", dist=0.70, height=0.26, yawDeg=15,
         desc="Long ago in Israel. A hot white sun, cracked brown ground, dry bushes. A kind old farmer looks up at "
              "the empty sky and shakes his empty water jar. On the ridge behind him stands a neat stone altar to "
              "Baal."),
    music("dry_land"),
    *hide("elijah"), *hide("ahab"), *hide("baal1"), *hide("baal2"),
    prop("carmel/trench", show=False), prop("carmel/trenchWater", show=False), prop("carmel/lordStones", show=False),
    prop("carmel/cloud", show=False), prop("carmel/lordGift", show=False), prop("carmel/lordWood", show=False),
    prop("farmer/jug", show=True),
    act("farmer", "look_up", to=(0.08, -0.02), face="viewer", snap=True), prop("farmer", show=True),
    fx("sun_scorch", "carmel.ground", dur=14.0, dt=0.2), fx("famine_haze", "carmel.ground", dur=14.0, dt=0.2),
    sfx("dry_wind", dt=0.3),
    line("el_01", "narrator", "很久以前，以色列的人忘记了真正的上帝，跑去拜一个叫巴力的假神。",
         "Long ago, the people of Israel forgot the true God, and began to pray to a pretend god called Baal.",
         "1 Kings 16:30-33; 18:18", dir="storyteller, warm, a little sad on 忘记 / 'forgot'", pre=0.8, post=0.3),
    line("el_02", "narrator", "于是，整整三年，一滴雨也没有下。",
         "And for three whole years, not one drop of rain fell.",
         "1 Kings 17:1; 18:1", dir="slow, dry, let 一滴 / 'one drop' hang", pre=0.2, post=0.3),
    act("farmer", "shake_jar", face="viewer", dt=0.0),
    line("el_03", "farmer", "唉，地都裂开了，罐子也空了……",
         "Oh dear. The ground is all cracked, and my jar is empty...",
         "1 Kings 18:2, 5", dir="an old farmer, gentle, tired, a sigh before he speaks", pre=0.3, post=0.3),
    act("farmer", "idle", face="baalAltar", dt=0.4),
    pause(1.2),
    # S02 --------------------------------------------------------------------------------------------------------
    shot("S02", "以利亚来了", "Here comes Elijah", "fixed", "ahab", dist=0.78, height=0.26, yawDeg=-15,
         desc="King Ahab, in a red robe and a gold crown, stands with his arms folded in front of Baal's altar, the two "
              "prophets of Baal beside him. A rugged prophet in a shaggy hair cloak and a leather belt strides up "
              "the ridge path from the right: Elijah. The king points at him crossly."),
    music("king_and_prophet"),
    *show("ahab", "idle", AHAB_MARK, "elijah"),
    *show("baal1", "idle", B1_MARK, "elijah"), *show("baal2", "idle", B2_MARK, "elijah"),
    act("farmer", "listen", to=FARMER_MARK, face="ahab", snap=True), prop("farmer/jug", show=False),
    act("elijah", "walk", to=(0.70, 0.06), face="ahab", snap=True), prop("elijah", show=True),
    *_up_e, act("elijah", "idle", face="ahab", dt=round(0.4 + T_UP, 2)),
    fx("dust_road", "elijah.root", dur=5.0, dt=0.4),
    line("el_04", "narrator", "这时候，上帝的先知以利亚来了。",
         "Then God's prophet, Elijah, came striding up the mountain.",
         "1 Kings 18:1-2, 17", dir="lifts, a hero arriving", pre=0.6, post=0.2),
    act("ahab", "angry_talk", face="elijah", dt=round(T_UP - 1.4, 2)),
    line("el_05", "ahab", "以利亚！就是你，害得以色列没有雨！",
         "Elijah! It's you! You're the one who brought all this trouble on Israel!",
         "1 Kings 18:17", dir="a grumpy king, loud and cross, more bluster than menace", pre=round(T_UP - 1.2, 2),
         post=0.3),
    act("elijah", "talk", face="ahab", dt=0.0),
    line("el_06", "elijah", "不是我，大王。是你们离开了上帝，去拜巴力。",
         "Not me, King Ahab. It's because you left the Lord and followed Baal.",
         "1 Kings 18:18", dir="calm, strong, unafraid; steady, not shouting", pre=0.2, post=0.3),
    line("el_07", "elijah", "请叫所有的人，还有巴力的先知，都到迦密山上来！",
         "Call all the people, and all the prophets of Baal, to Mount Carmel!",
         "1 Kings 18:19-20", dir="firm, a challenge, a big open gesture", pre=0.2, post=0.3),
    act("ahab", "idle", face="elijah", dt=0.0), act("baal1", "shrug", face="baal2", dt=0.3),
    pause(1.0),
    # S03 --------------------------------------------------------------------------------------------------------
    shot("S03", "选一个吧", "Choose!", "fixed", "elijah", dist=0.72, height=0.25, yawDeg=0,
         desc="The people have gathered on the mountain top. Elijah stands between the two altars and speaks to "
              "them; the farmer listens and looks at his feet. Nobody says a word."),
    music("choose"),
    act("elijah", "talk", to=E_MID, face="farmer", snap=True),
    act("ahab", "idle", to=AHAB_MARK, face="elijah", snap=True),
    line("el_08", "narrator", "大家都来到了迦密山顶。",
         "Everyone came up to the top of Mount Carmel.",
         "1 Kings 18:20", dir="plain, a breath of wind", pre=0.6, post=0.2),
    line("el_09", "elijah", "你们要犹豫到什么时候呢？如果耶和华是神，就跟从祂；如果巴力是神，就跟从巴力！",
         "How long will you keep wobbling between two choices? If the Lord is God, follow Him; if Baal is, follow "
         "Baal!",
         "1 Kings 18:21", dir="earnest and kind, a teacher's question; a small wobble gesture in the voice",
         pre=0.3, post=0.3),
    act("farmer", "look_down", face="elijah", dt=0.0),
    line("el_10", "narrator", "大家你看看我，我看看你，一句话也不说。",
         "The people looked at one another and said nothing at all.",
         "1 Kings 18:21", dir="quiet, a held breath; the silence is part of the line", pre=0.3, post=1.0),
    pause(0.8),
    # S04 --------------------------------------------------------------------------------------------------------
    shot("S04", "火的考验", "The fire test", "fixed", "carmel.baalAltar", dist=0.82, height=0.30, yawDeg=10,
         desc="Elijah points to the two altars in turn: Baal's tidy altar with its wood and gift, and the old broken "
              "altar of the Lord. The prophets of Baal puff out their chests; the farmer nods eagerly."),
    music("the_test"),
    act("elijah", "point", face="baalAltar", dt=0.0),
    line("el_11", "elijah", "我们各预备一份祭物，放在柴上，可是不点火。",
         "We'll each put a gift on the wood. But nobody lights a fire.",
         "1 Kings 18:23", dir="clear rules of a game, slow and fair", pre=0.4, post=0.2),
    act("elijah", "point", face="lordAltar", dt=0.2),
    line("el_12", "elijah", "你们求你们的神，我求耶和华。谁用火回答，谁就是真神！",
         "You call on your god, and I will call on the Lord. The God who answers with fire, He is the true God!",
         "1 Kings 18:24", dir="building, ringing on 真神 / 'true God'", pre=0.2, post=0.3),
    act("farmer", "cheer", face="elijah", dt=0.0),
    line("el_13", "farmer", "这个主意好！",
         "That's a good idea!",
         "1 Kings 18:24", dir="the whole crowd's answer in one cheerful old voice", pre=0.1, post=0.3),
    act("baal1", "boast", face="viewer", dt=0.0), act("baal2", "boast", face="viewer", dt=0.3),
    line("el_14", "baal1", "我们先来！巴力最厉害！",
         "We'll go first! Baal is the greatest!",
         "1 Kings 18:25-26", dir="tall, show-off, sing-song, very sure of himself (comic, not nasty)", pre=0.2,
         post=0.3),
    pause(0.8),
    # S05 --------------------------------------------------------------------------------------------------------
    shot("S05", "巴力啊，回答我们", "O Baal, answer us!", "fixed", "carmel.baalAltar", dist=0.70, height=0.26,
         yawDeg=20,
         desc="The two prophets of Baal hop and dance round their altar, waving their arms at the sky. The sun "
              "climbs. The wood stays cold. Elijah sits on a rock to the right and watches."),
    music("baal_dance"),
    *hide("ahab"),
    act("elijah", "sit_watch", to=(0.46, 0.15), face="baalAltar", snap=True),
    act("farmer", "listen", to=(0.16, 0.08), face="baalAltar", snap=True),
    *_hop1, act("baal1", "puff", face="baalAltar", dt=round(0.3 + T_HOP1, 2)),
    *_hop2, act("baal2", "puff", face="baalAltar", dt=round(0.8 + T_HOP2, 2)),
    sfx("drum_loop", dt=0.2),
    line("el_15", "baal1", "巴力啊，回答我们吧！",
         "O Baal, answer us!",
         "1 Kings 18:26", dir="shouting up at the sky, a chant", pre=0.6, post=0.2),
    line("el_16", "baal2", "巴力啊——回答我们吧——！",
         "O Baal — answer uuus —!",
         "1 Kings 18:26", dir="short round prophet, puffing, the chant again, longer and louder", pre=0.1,
         post=0.3),
    line("el_17", "narrator", "他们从早上喊到中午，可是，没有声音，也没有人回答。",
         "They shouted from morning till noon. But there was no voice, and no answer.",
         "1 Kings 18:26", dir="calm storyteller over the noise, a small shrug in the voice", pre=0.4, post=0.3),
    act("baal1", "shrug", face="baal2", dt=0.0), act("baal2", "puff", face="baal1", dt=0.2),
    pause(1.0),
    # S06 --------------------------------------------------------------------------------------------------------
    shot("S06", "大声一点", "Shout louder!", "fixed", "elijah", dist=0.64, height=0.24, yawDeg=-10,
         desc="Noon. Elijah stands up with a grin, cups his hand to his ear and calls across to the prophets. Little "
              "'zzz' bubbles float over Baal's altar. The prophets shout even louder, then flop down, tired."),
    music("louder"),
    act("elijah", "cup_ear", to=(0.24, -0.04), face="baal1", snap=True, dt=0.0),
    line("el_18", "elijah", "大声一点呀！说不定他在想事情，说不定他出门了……",
         "Shout louder! Maybe he's busy thinking. Maybe he's gone on a trip...",
         "1 Kings 18:27", dir="playful, a twinkle, gently teasing, never mean", pre=0.4, post=0.2),
    fx("zzz", "carmel.baalAltar", dur=4.0, dt=0.2),
    line("el_19", "elijah", "说不定他睡着了，要你们叫醒他呢！",
         "Or maybe he's asleep, and you need to wake him up!",
         "1 Kings 18:27", dir="the punchline, light and smiling", pre=0.1, post=0.4),
    act("baal1", "shout", face="baalAltar", dt=0.0), act("baal2", "shout", face="baalAltar", dt=0.2),
    line("el_20", "baal2", "巴力！醒醒啊！",
         "Baal! Wake up!",
         "1 Kings 18:28 (our words)", dir="desperate and funny, cracking voice", pre=0.2, post=0.2),
    line("el_21", "narrator", "他们一直喊到傍晚，还是没有声音，没有回答，没有一点火星。",
         "They kept on shouting until evening. Still no voice, no answer, not one little spark.",
         "1 Kings 18:29", dir="slower, the day running out; a soft list of three", pre=0.3, post=0.3),
    act("baal1", "flop", face="viewer", dt=0.0), act("baal2", "flop", face="viewer", dt=0.3),
    fx("sweat_drops", "baal2.head", dur=3.0, dt=0.3),
    pause(1.0),
    # S07 --------------------------------------------------------------------------------------------------------
    shot("S07", "十二块石头", "Twelve stones", "fixed", "carmel.lordAltar", dist=0.66, height=0.26, yawDeg=-20,
         desc="Evening light. Elijah calls the people close. He lifts the big stones one by one and builds the "
              "Lord's altar again: twelve stones. He digs a trench round it and lays the wood and the gift on top."),
    music("twelve_stones"),
    *hide("baal1"), *hide("baal2"),
    act("elijah", "build", to=STONES, face="lordAltar", snap=True),
    act("farmer", "listen", to=(0.06, -0.04), face="elijah", snap=True),
    fx("sunset_glow", "carmel.ground", dur=26.0, dt=0.0),
    line("el_22", "elijah", "大家靠近我来！",
         "Come close to me, everyone!",
         "1 Kings 18:30", dir="warm, inviting, quieter now", pre=0.5, post=0.3),
    prop("carmel/lordStones", show=True, dt=0.6, grow=1.2), prop("carmel/oldStones", show=False, dt=0.6, grow=0.6),
    sfx("stone_thud", dt=0.6),
    line("el_23", "narrator", "以利亚拿了十二块石头，重新修好上帝的祭坛。十二块，代表以色列的十二个支派。",
         "Elijah took twelve stones and built the Lord's altar again: twelve stones, one for each of the twelve "
         "tribes of Israel.",
         "1 Kings 18:30-31", dir="steady, counting rhythm, pride in 十二 / 'twelve'", pre=0.3, post=0.2),
    prop("carmel/trench", show=True, dt=0.2, grow=0.8), fx("dig_dirt", "carmel.trench", dur=2.0, dt=0.2),
    prop("carmel/lordWood", show=True, dt=1.4, grow=0.6), prop("carmel/lordGift", show=True, dt=2.0, grow=0.6),
    line("el_24", "narrator", "他在祭坛四周挖了一条沟，摆好柴，放上祭物。",
         "He dug a trench all round the altar, laid the wood, and put the gift on top.",
         "1 Kings 18:32-33", dir="plain, busy hands", pre=0.3, post=0.3),
    pause(0.8),
    # S08 --------------------------------------------------------------------------------------------------------
    shot("S08", "倒水！再倒！", "Water! More water!", "fixed", "carmel.lordAltar", dist=0.62, height=0.24,
         yawDeg=15,
         desc="Elijah points at the four big water jars. The farmer hurries to pour water over the altar, then "
              "again, then a third time, until the wood drips and the trench is full to the brim. The prophets of "
              "Baal peek in, puzzled."),
    music("water_three"),
    act("elijah", "point", to=(0.06, -0.12), face="farmer", snap=True),
    act("farmer", "carry_jar", to=(0.40, -0.04), face="lordAltar", snap=True), prop("farmer/jug", show=True),
    *show("baal1", "peek", (-0.28, 0.04), "lordAltar"), *show("baal2", "peek", (-0.16, 0.08), "lordAltar"),
    line("el_25", "elijah", "把四大罐水，倒在祭物和柴上！",
         "Fill four big jars with water and pour it on the gift and the wood!",
         "1 Kings 18:33", dir="bold and bright, enjoying the surprise", pre=0.4, post=0.2),
    *_jar1,
    act("farmer", "pour", face="lordAltar", dt=round(T_JAR + 0.2, 2)),
    fx("water_pour", "carmel.lordAltar", dur=1.6, dt=round(T_JAR + 0.87, 2)), sfx("water_splash", dt=round(T_JAR + 0.87, 2)),
    line("el_26", "farmer", "倒水？可是……水会把柴弄湿呀！",
         "Water? But... it'll make the wood all wet!",
         "1 Kings 18:33 (our words)", dir="puzzled old man, kind, half laughing", pre=round(T_JAR + 1.6, 2),
         post=0.2),
    act("elijah", "talk", face="farmer", dt=0.0),
    line("el_27", "elijah", "再倒一次！",
         "Do it again!",
         "1 Kings 18:34", dir="firm and cheerful", pre=0.2, post=0.2),
    act("farmer", "pour", face="lordAltar", dt=0.0),
    fx("water_pour", "carmel.lordAltar", dur=2.0, dt=0.2), sfx("water_splash", dt=0.2),
    line("el_28", "elijah", "第三次！",
         "A third time!",
         "1 Kings 18:34", dir="bigger still, a twinkle", pre=1.8, post=0.2),
    act("farmer", "pour", face="lordAltar", dt=0.0),
    fx("water_pour", "carmel.lordAltar", dur=2.0, dt=0.2), sfx("water_splash", dt=0.2),
    prop("carmel/trenchWater", show=True, dt=0.8, grow=1.5), fx("drips", "carmel.lordAltar", dur=6.0, dt=0.8),
    line("el_29", "narrator", "水流满了祭坛，连四周的沟里都装满了水。",
         "The water ran all over the altar and filled the trench right up to the top.",
         "1 Kings 18:35", dir="wonder, a soft laugh in the voice", pre=1.6, post=0.3),
    act("baal1", "scratch_head", face="lordAltar", dt=0.0), prop("farmer/jug", show=False, dt=0.4),
    pause(0.8),
    # S09 --------------------------------------------------------------------------------------------------------
    shot("S09", "以利亚祷告", "Elijah prays", "fixed", "elijah", dist=0.58, height=0.22, yawDeg=-5,
         desc="Quiet evening. Elijah kneels before the soaking altar, lifts his face and his hands to heaven and "
              "prays, simply and quietly. Everyone holds their breath. A soft glow round him."),
    music("prayer"),
    act("elijah", "pray_up", to=PRAY, face="lordAltar", snap=True),
    act("farmer", "listen", to=(0.04, 0.02), face="elijah", snap=True),
    fx("prayer_glow", "elijah.chest", dur=16.0, dt=0.4),
    line("el_30", "elijah", "亚伯拉罕、以撒、以色列的上帝啊，今天求你让大家知道，你是以色列的神。",
         "Lord, God of Abraham, Isaac and Israel, today let everyone know that You are God in Israel.",
         "1 Kings 18:36", dir="a real, quiet prayer: simple, trusting, unhurried", pre=1.0, post=0.3),
    line("el_31", "elijah", "上帝啊，求你应允我！让他们知道你是真神，让他们的心回转！",
         "Answer me, Lord, answer me! So these people know that You are the true God, and turn their hearts back "
         "to You!",
         "1 Kings 18:37", dir="rising with faith, not shouting; love for the people", pre=0.3, post=0.6),
    pause(0.6),
    # S10 --------------------------------------------------------------------------------------------------------
    shot("S10", "火从天降", "Fire from heaven", "fixed", "carmel.lordAltar", dist=0.86, height=0.32, yawDeg=0,
         desc="A beam of light bursts from the sky onto the altar and fire blazes up: it burns the gift, the wood, "
              "the stones, even the dust, and licks up all the water in the trench. The prophets of Baal duck; "
              "the farmer falls back amazed."),
    music("fire"),
    act("elijah", "amazed_back", face="lordAltar", dt=0.0),
    act("baal1", "duck", face="lordAltar", dt=0.3), act("baal2", "duck", face="lordAltar", dt=0.4),
    act("farmer", "amazed", face="lordAltar", dt=0.3),
    fx("fire_from_heaven", "carmel.lordAltar", dur=3.0, dt=0.0), sfx("whoosh_down", dt=0.0),
    fx("altar_flash", "carmel.lordAltar", dur=0.6, dt=0.8), sfx("fire_roar", dt=0.8),
    fx("altar_fire", "carmel.lordAltar", dur=12.0, dt=0.9),
    line("el_32", "narrator", "忽然，火从天上降下来！",
         "Suddenly, fire fell from heaven!",
         "1 Kings 18:38", dir="a burst, big and bright, then a breath", pre=1.6, post=0.4),
    prop("carmel/lordGift", show=False, dt=0.4, grow=0.8), prop("carmel/lordWood", show=False, dt=1.0, grow=0.8),
    prop("carmel/trenchWater", show=False, dt=2.0, grow=1.6), fx("steam_puff", "carmel.trench", dur=2.5, dt=2.0),
    line("el_33", "narrator", "火烧掉了祭物、柴、石头和尘土，连沟里的水都烧干了！",
         "It burned up the gift, the wood, the stones and the dust, and even dried up all the water in the trench!",
         "1 Kings 18:38", dir="amazed, rushing, each item a step bigger", pre=0.3, post=0.6),
    pause(0.8),
    # S11 --------------------------------------------------------------------------------------------------------
    shot("S11", "耶和华是神", "The Lord, He is God!", "fixed", "farmer", dist=0.74, height=0.26, yawDeg=10,
         desc="Everyone falls to their knees, faces to the ground. King Ahab too. Then the farmer lifts his head and "
              "cries out with all his heart, and everyone joins in."),
    music("the_lord_is_god"),
    *show("ahab", "kneel", (-0.14, -0.02), "lordAltar"),
    act("farmer", "kneel_pray", to=(0.06, 0.02), face="lordAltar", snap=True),
    act("baal1", "kneel", to=(-0.30, 0.04), face="lordAltar", snap=True),
    act("baal2", "kneel", to=(-0.20, 0.10), face="lordAltar", snap=True),
    act("elijah", "idle", to=(0.34, -0.10), face="farmer", snap=True),
    fx("altar_fire", "carmel.lordAltar", dur=10.0, dt=0.0), fx("golden_rays", "carmel.lordAltar", dur=10.0, dt=0.4),
    line("el_34", "narrator", "大家看见了，都俯伏在地上。",
         "When the people saw it, they all fell down with their faces to the ground.",
         "1 Kings 18:39", dir="hushed, reverent", pre=0.6, post=0.3),
    line("el_35", "farmer", "耶和华是神！耶和华是神！",
         "The Lord, He is God! The Lord, He is God!",
         "1 Kings 18:39", dir="from the heart, then louder: joy and a little tears", pre=0.3, post=0.4),
    pause(1.0),
    # S12 --------------------------------------------------------------------------------------------------------
    shot("S12", "下雨啦", "Rain!", "fixed", "elijah", dist=0.80, height=0.28, yawDeg=-10,
         desc="Elijah kneels on the ridge again and prays for rain. Far over the sea a cloud as small as a hand "
              "rises, grows, and darkens the sky; then rain pours down. Everyone stands in the rain laughing and "
              "waving to the child; the farmer holds up his jar to catch the drops."),
    music("rain_finale"),
    *hide("ahab"), *hide("baal1"), *hide("baal2"),
    act("elijah", "kneel_pray", to=(0.32, -0.17), face="carmel.sea", snap=True),
    act("farmer", "listen", to=(0.04, -0.02), face="elijah", snap=True),
    line("el_36", "narrator", "以利亚又跪下来，求上帝降雨。远远的海上，升起一小片云，只有手掌那么大。",
         "Elijah knelt again and prayed for rain. Far out over the sea a little cloud rose up, as small as a man's "
         "hand.",
         "1 Kings 18:42-44", dir="soft, hopeful, lean in on 手掌那么大 / 'as small as a hand'", pre=0.6, post=0.2),
    prop("carmel/cloud", show=True, dt=-1.8, grow=2.5),
    fx("cloud_drift", "carmel.cloud", dur=6.0, dt=0.0), sfx("thunder_far", dt=1.0),
    fx("storm_rain", "carmel.ground", dur=14.0, dt=2.2), sfx("rain_loop", dt=2.2),
    *show("ahab", "cheer", (-0.18, ROW_Z), "viewer", dt=2.6),
    act("elijah", "wave", to=(-0.04, ROW_Z), face="viewer", dt=2.6, snap=True),
    act("farmer", "cheer", to=(0.10, ROW_Z), face="viewer", dt=2.6, snap=True), prop("farmer/jug", show=True, dt=2.6),
    line("el_37", "farmer", "下雨啦！下雨啦！",
         "It's raining! It's raining!",
         "1 Kings 18:45", dir="pure joy, an old man laughing like a child", pre=2.8, post=0.3),
    line("el_38", "narrator", "真正的上帝听见祷告，也回答祷告。今天，你也可以向祂祷告。",
         "The true God hears prayer, and He answers. Today, you can pray to Him too.",
         "1 Kings 18:37-39; James 5:17-18", dir="warm, slow, straight to the child, a hush on the last words",
         pre=0.6, post=0.4),
    fx("heart_glow", "elijah.chest", dur=3.0, dt=0.0), sfx("sparkle_up", dt=0.0),
    act("elijah", "cheer", face="viewer", dt=0.2),
    pause(1.6),
]
