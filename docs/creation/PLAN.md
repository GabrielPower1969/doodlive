# In the Beginning (`creation`) — pack plan

Made the David way (DESIGN.md §0), on the Nativity / Job machinery: `pipeline/cr_characters.py` / `cr_animate.py`
run `nt_characters.py` / `nt_animate.py` (which run D&G's `dg_build.py` / `dg_animate.py`) with asserted in-memory
patches; `pipeline/cr_eden.py` follows `jb_uz.py` / `nt_stable.py` (whole-page ground with the meadow scatter).
Nothing shared edited. Built unattended on 2026-12-02 (09:23–11:30 NZDT) by the lead's helper sessions.

## Stages

State at hand-over (2026-12-02 11:12 NZDT).

| Stage | State |
|---|---|
| 1 Story, lines, contract | done: 11 shots, 32 lines (STORY.md, CONTRACT.md, `storyboard/story.py`) |
| 2 Look | Adam and Eve remodelled to the lead's three-views (`design/turnaround/compare.jpg`); faces at phone size (L59); look audit clean after the line eraser (`design/audit_strip.jpg`). Adam 28.1k tris, Eve 39.8k |
| 3 Characters / set / sheet | set `eden` 60.5k tris, VERIFY PASS, CLEARANCE OK (nearest piece 0.22 from a mark); sheet PASS (anchors 65/65); title band box 78 / gap 56 / cy 110, worst NCC 0.474 (risen) |
| 4 Animation | `anim/{adam,eve}.glb`, 17 clips, re-baked on the final meshes (10:51); probe stills only, no contact sheet after the remodel |
| 5 Voice / music | zh + en 32/32 (local Qwen3-TTS), `check --asr` mean error zh 1.0 % / en 0.5 %; timeline re-timed from the voices: 269.8 s; 11 music cues + 14 SFX |
| 6 Integration | registry order 21, library after `gabriel`, strings merged (9 languages), cover rendered in Blender; `check.py creation`: 12 checks, 0 FAIL |
| 7 Device | not done: APK, phone, demo recording (lead) |

## Rebuild order

```
python3 pipeline/cr_characters.py design faces build build
nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
    --python pipeline/cr_eden.py -- all
python3 tools/story/sheet_creation.py
python3 pipeline/cr_characters.py build          # anchors off the printed lines (one_sided_uvs reads lineart.png)
python3 tools/story/sheet_creation.py
python3 pipeline/cr_animate.py build
python3 tools/story/voice_creation.py gen         # local Qwen3-TTS, zh + en; inside the TTS locks
python3 tools/story/build_timeline.py creation    # re-time from the voices
python3 tools/story/music_creation.py
python3 tools/story/merge_packs.py && python3 tools/gen_i18n.py && python3 tools/make_fonts.py   # inside /tmp/doodlive-merge.lock
python3 tools/story/make_covers.py creation       # render cover (tools/story/render_cover.py)
python3 tools/story/check.py creation
```

One Blender at a time in this pack (`/tmp/creation_work/blender.lock`). Checks: `sheet_creation.py signature`
(title band NCC < 0.6), the look audit (`tools/audit/README.md`), `check.py creation` 0 FAIL.

## Decisions (with reasons)

1. **Id `creation`, prefix `cr`, env `CR_`, set `eden`** (the lead's brief). Speaker strings `dg_creation_<who>`
   (adam, eve, god), as every pack.
2. **Registry order 21** (furnace takes 22, built in parallel).
3. **Shelf: after `gabriel`.** The brief asked for "first on the shelf in Bible order"; `merge_packs.py` can only
   place a book *after* another one (no "before"), and editing it was not allowed. `gabriel` is pack #0 (the app's
   first archangel demo), so after it, creation is the first Bible story on the shelf, before nativity and babel.
4. **God is voice and light only** (heaven rays, golden rays, a glow), as Job's whirlwind voice: Scripture gives no
   form here, and a picture of God would be ours.
5. **Adam and Eve in leaf garments from the start**: Genesis 2:25 says they were naked and unashamed; for ages 4–10
   we follow the clothed children's-book convention. Leaves per the lead's research (`design/turnaround/NOTES.md`),
   modelled to the three-views; barefoot in the garden.
6. **The rib told gently** (2:21–22): a deep sleep, a glow, Eve is there; no wound.
7. **The narrator names Eve** (3:20) so children know her by her name; nothing of chapter 3 is told.
8. **Stop before the fall**: no serpent, no forbidden tree, no fruit eaten; 2:9b and 2:16–17 left out so nothing
   sets up a fall the play does not tell. Also left out for length / age: 2:4–6, 2:10–14, "be fruitful and
   multiply" (1:28 told as caring for the animals), "leave father and mother" (2:24).
9. **Kept**: "Let Us make" (1:26), "bone of my bones" (2:23), every day counted aloud ("That was the first day"),
   day seven's rest and blessing as the finale, Adam and Eve turning to the child (1:27, 31).
10. **11 shots, 32 lines** (target 10–12 / 28–35). The first draft was 276 s by estimate (4.6 min, likely ~5 min
    voiced); lines were shortened (the waters' blessing, seasons, "be fruitful" dropped; the garden and rib lines
    tightened) to 247 s, so the voiced play should land near 4 min.
11. **The page starts under water** (`deep`, a set prop shown at the start and shrunk back into the sea on day
    three): the meadow scatter is static, so the "formless and empty" earth is shown by covering it, not by building
    two grounds.
12. **Eve's `sit` is a kneeling sit** (back on the heels): a cross-legged sit sank Job's long robes into the ground
    (Job PLAN risk); Adam's knee-length tunic can sit cross-legged.
13. **Voices**: local Qwen3-TTS through `menv` like `voice_job.py`, zh + en only, never edge-tts; the God voice is the
    library's; Adam and Eve are new VoiceDesign roles kept apart in pitch from the narrator and God.

## Risks / open points

- Eve's long hair and the leaf rows after the app's line eraser on a real crayon page (the audit uses the demo
  colouring).
- `deep` hidden with `grow` shrinks toward its origin: check on the phone that it reads as the water drawing back
  into the sea, not as a plate shrinking.
- The cover config hides nothing explicitly: `render_cover.py` hides only `hiddenAtStart` nodes not in `show`; `deep`
  is shown at start, so the set role must keep `deep` out of the cover (TODO(lead): look at `assets/creation/cover.png`).

## Late decision (11:10)

- **`deep` is listed in `set.hiddenAtStart`** (pipeline/cr_eden.py `HIDDEN`, design.json): that list is read only by
  `tools/story/render_cover.py` and `make_sheet.py`'s textured renders (not by the app), and without it the cover would
  show the page under the dark water. The play is unchanged: story.py shows `eden/deep` at t = 0 and hides it on day 3.

