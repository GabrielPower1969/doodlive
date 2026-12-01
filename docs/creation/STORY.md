# In the Beginning — God makes the world (story pack)

Title: **起初：上帝创造世界 / In the Beginning**. Id `creation`, script prefix `cr`, env prefix `CR_` (scratch
`$CR_WORK`, default `/tmp/creation_work`), set `eden`, line ids `cr_01…cr_32`. Shelf: the first Bible story, right
after pack #0 (`gabriel`).

Source: Genesis 1:1–2:3 (the seven days), 2:7–9 and 2:15 (Adam formed, the garden), 2:18–20 (Adam names the
animals), 2:21–24 (Eve), 3:20 (only the name Eve). Every line is our own child-friendly paraphrase with its verse
(public-domain text); nothing is taken from any film, series (no Superbook title or line) or Bible translation.
Audience 4–10.

One-sentence moral: **God made everything good, and He made you too.** (Genesis 1:31: "it was very good".)

Quality bar "the David way" (owner, 2026-11-30; LESSONS L51, L54, L55, L59–L61): the whole page is ground with grass
tufts, stones and flowers; Adam and Eve have David's body; one colour per region on the back; dark hair survives the
line eraser; phone-size faces. Details in DESIGN.md.

## Cast

| Id | Who | On the sheet | Voice |
|---|---|---|---|
| `adam` | the first man: young, warm, curious, delighted by everything; names the animals with a giggle | yes, left of centre | new VoiceDesign: a bright young man |
| `eve` | the first woman: warm, glad, friendly; speaks to Adam and to the child | yes, right of centre | new VoiceDesign: a warm young woman (kept apart from the narrator) |
| `god` | **voice and light only**: heaven rays, golden rays, a glow; never a person, never a figure | no | the library's God voice (`cast_job.json` / `cast_jonah.json`) |
| `narrator` | | | the shared storyteller (`vivian`) |

Sun, moon, stars, clouds, sea, plants, fish, birds and animals are set props that appear day by day (hidden props
shown per shot), coloured from printed set regions (as Job's creatures, `docs/job/PLAN.md` deviation 4).

## Beats (11 shots, 32 lines; 246.9 s by estimate)

| Shot | Title zh / en | What happens | Verses |
|---|---|---|---|
| S01 | 起初 / In the beginning | darkness; the whole page lies under deep still water; a faint glow moves over it | Gen 1:1–2 |
| S02 | 第一天：光 / Day one: light | "Let there be light!": golden rays, the dark melts into morning; day and night | Gen 1:3–5 |
| S03 | 第二天：天空 / Day two: the sky | clouds puff into being high above; a wide sky over the sea | Gen 1:6–8 |
| S04 | 第三天：花草树木 / Day three: land and plants | the water rolls back into the sea; meadow, flowers and fruit trees spring up | Gen 1:9–13 |
| S05 | 第四天：太阳、月亮和星星 / Day four: sun, moon and stars | the sun rises; night falls; moon and stars fill the sky | Gen 1:14–19 |
| S06 | 第五天：鱼和鸟 / Day five: fish and birds | fish leap in the sea and the pond; doves circle; an eagle lands | Gen 1:20–23 |
| S07 | 第六天：各种动物 / Day six: all the animals | lions, a horse, oxen, sheep, camels and a hippo pop up one by one | Gen 1:24–25 |
| S08 | 上帝造亚当 / God makes Adam | golden light on the grass; Adam appears asleep, breathes, wakes, "Thank You, God!"; the garden in Eden | Gen 1:26; 2:7–9, 15 |
| S09 | 亚当给动物起名 / Adam names the animals | Adam points and laughs: lion, horse, "big mouth… hippo!"; none is the right helper | Gen 2:19–20 |
| S10 | 上帝造夏娃 / God makes Eve | "not good to be alone"; Adam's deep sleep; a glow and Eve is there; "bone of my bones"; her name is Eve | Gen 2:18, 21–24; 3:20 |
| S11 | 第七天：一切都很好 / Day seven: very good | God blesses them; "very good"; day seven: rest; Adam and Eve to the child, wave | Gen 1:28, 31; 2:1–3 |

Lines, acting, FX and cues: `storyboard/story.py` (single source); timing: `STORYBOARD.md` (generated).

## Why these choices

- **The page fills up day by day.** It starts as dark water and ends as a full garden: every day adds something a
  child can point at (light, clouds, land, sun / moon / stars, fish and birds, animals, people). Creation is
  something to watch happen, not a list.
- **Every day is counted aloud** ("That was the first day…"): a rhythm small children join in with, and the
  structure of Genesis 1 itself.
- **God speaks, and it is so.** Each day opens with God's own short command (1:3, 6, 9, 11, 14, 20, 24) and the
  narrator answers with what happened and "God saw that it was good".
- **Adam's naming game is the comic beat** (2:19–20): it shows Adam's joy and his place in the world, and it sets up
  his need for a friend before Eve.
- **The finale turns to the child**: God made everything very good — and made you too (1:27, 31).

## Child-friendly choices (and where the play simplifies Scripture)

- **God is never shown as a person**: voice plus light (heaven rays, golden rays, a glow on Adam and Eve as they
  appear), as Job's whirlwind voice. Reason: Scripture never describes God's form here, and a picture of God would be
  ours, not the Bible's.
- **Adam and Eve are clothed in leaf garments from the start.** Genesis 2:25 says they were naked and not ashamed;
  for ages 4–10 we follow the clothed children's-book convention. Leaves (not skins) because the lead's research
  (`design/turnaround/NOTES.md`, sources graded there) found leaves the documented precedent and they belong to the
  garden; the three-views are `design/turnaround/adam_eve.png`.
- **The rib is told gently** (2:21–22): a deep sleep, a soft glow, and Eve is there; no wound, no surgery shown.
- **The narrator names Eve** (3:20) so children meet her by the name they know; nothing of chapter 3 is told.
- **The play stops before the fall**: no serpent, no forbidden tree, no fruit. 2:9b (the two trees) and 2:16–17 (the
  command) are left out so nothing sets up a fall the play does not tell.
- **Kept on purpose**: "Let Us make" (1:26, as "我们" / "Us"), "bone of my bones and flesh of my flesh" (2:23), the
  blessing on the animals (1:22) and on Adam and Eve (1:28, told as "take good care of the fish, the birds and all
  the animals"; "be fruitful and multiply" left out for this age).
- **Simplified**: 2:4–6 (the mist), 2:10–14 (the four rivers) and 2:24's "leave father and mother" are left out; the
  waters above and below (1:6–7) are kept in a child's words.

## Gate 1 — script (decided by the lead for the owner, 2026-12-02)

1. Title 起初：上帝创造世界 / In the Beginning (no Superbook title). Reason: the first words of the Bible, and a title
   that says what the story is.
2. 11 shots, 32 lines (target 10–12 / 28–35); lines cut from a 276 s estimate to 247 s so the play stays near 4 min.
3. God: voice and light only. Day count aloud every day. Day seven as the finale with Adam and Eve speaking to the
   child (1:27, 31).
4. Eve named by the narrator (3:20); the play ends before chapter 3.

## Gate 2 — look (decided by the lead, 2026-12-02)

1. Adam and Eve in leaf garments from the start (above), barefoot in the garden; Adam with a short neat beard and
   curly dark hair, Eve with long wavy dark hair and a small white flower (three-views in `design/turnaround/`).
2. Faces at phone size (L59): big clear whites, large dark-brown irises, two catch-lights, bold brows.
3. The whole page is meadow from the start, hidden under the `deep` water until day three; every other living thing
   is a hidden set prop shown on its day.
