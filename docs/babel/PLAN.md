# The Tower of Babel — pack plan (this pack's index)

Shared instructions: `docs/pack-plans/00-INDEX.md`. This page holds only what is specific to this pack.

Ids: story `babel` · prefix `bb` · env `BB_` · set `shinar` · line ids `bb_01…bb_39` · 12 shots · estimate 235.5 s
(3:55); real voices added 6-7 % in the last packs, so expect about 4:10, inside the 3:45-4:15 target. First cuts if it
runs long: `bb_13` (Lanky's "Shh!"), `bb_35` (Brick's "Tchau"), `bb_21` (the chief's second "A BRICK!").

## State (overnight build 2026-11-30, one agent in every role; both gates waived by the owner for this night)

| Stage | State |
|---|---|
| 1 Plan | done: `STORY.md`, `storyboard/story.py`, `DESIGN.md`, `CONTRACT.md`, `assets/babel/manifest.json` |
| Gates 1-2 | waived for the night by the owner; his review of script, look and sheet is still owed |
| 3 Characters / Set + sheet | done: `RIG.md`, `SET.md`; sheet PASS, title band distinct (NCC 0.434 vs miracles) |
| 4 Animation / Voice / FX | animation done (52 clips); FX = aliases only; voices: see VOICE.md for how far they got |
| 5 Music | done on the estimate timeline; re-run `music_babel.py` after the voices re-time the play |
| 6 Integration | prepared, not merged: the lead renames `_registry_at_integration` / `_library_at_integration` and runs the commands in "Integration" below |
| 7 Device | not started (lead only) |

## Decisions taken overnight (for the owner)

- **Built on the Saul pack**: the six men are the Saul pack's friend bodies re-costumed (boss = Saul's build, brick =
  Ananias's, strong = Barnabas's, mixer = Judas's, lanky / stocky = the guards'); every clip is a Saul clip baked on these
  rigs (two renamed: `show_plan`, `offer`). The scripts are copies of `sa_*.py` with the ids renamed, not imports of
  them, because importing would also have built Saul's basket rig, priest and Peter. Cost: about 4.5k lines of copied
  code (bb_characters 1.2k, bb_animate 2.0k), which a later kit pass could fold back.
- **The six-language muddle** (S07, S11): French, German, Japanese, Spanish, Portuguese, one short line each, spoken in
  that language in both the zh and the en track; subtitles show the words with a bracketed gloss. **No Cantonese line**:
  the house TTS (Qwen3-TTS) has no Cantonese voice and edge-tts is not allowed (R7). Option: a Cantonese line recorded
  by a person (`voice.py babel import`).
- **Our additions to Genesis 11** (marked in STORY.md): Brick's "shouldn't we ask God first?", the chief's change of heart
  at the end, and "God understands every language" (Rev 7:9).
- **God is a light and a voice**, the Jonah God voice; no body.
- **Tower taller than the first draft** (0.555 = about 26 m with the scaffold, was 0.445): in the phone view a tower only
  1.2 people high did not read as "up to the sky".
- **Takes 1 per line** for the voices (local TTS took ~2 min per take with three agents on one GPU).
- **Cover is provisional**: `assets/babel/cover.png` is a Blender render (the five builders with their face decals in
  front of the tower, the set wearing the demo colouring; `pipeline/bb_animate.py debug` with a scene script kept in the
  scratch folder), not a device frame. Replace it from the first device demo with `make_covers.py babel` (I3, I3a).
- **Music**: `big_plan`, `proud`, `finale` carry a new original tower theme; the other nine cues re-use Saul-pack
  compositions by mood (MUSIC.md).
- **Staging check**: a small director simulation over the timeline (snaps, walks at clip speed, shown / hidden) found
  four close passes (boss left visible in S06; S11 exits through each other); fixed in story.py, now no two visible
  actors closer than 0.11.

## Integration (lead)

```
# 1. in assets/babel/manifest.json rename "_registry_at_integration" -> "registry" and
#    "_library_at_integration" -> "library" (set "order" and "after" for the shelf you want)
python3 tools/story/merge_packs.py
python3 tools/make_fonts.py
python3 tools/story/pack.py babel
python3 tools/make_sheet_signatures.py
python3 tools/story/check.py babel          # expect 0 FAIL once the voices are complete
```

If the voices were not finished overnight: `python3 tools/story/voice_babel.py gen` (waits for the TTS lock, resumes,
cached takes are free), then `python3 tools/story/build_timeline.py babel` and `python3 tools/story/music_babel.py`.

## Open risks (look on the phone)

- No staging pass in Unity: only set clearance (CLEARANCE OK) and a rough position simulation (no pair < 0.11) were
  checked; facing, arms and cameras were not.
- S07-S08: six actors in a ring in front of the tower; the camera targets the chief; Brick (0.42, 0.06) may be at the
  frame edge.
- `lord_descends` (= `descend_light`) was made for Gabriel; check it reads warm on the brick tower top.
- The mixer has no `walk` clip: in S11 he waves and shrinks away (`prop(..., grow=0.5)`) instead of walking off.
- Foreign lines: Qwen3-TTS's French / German / Japanese / Spanish / Portuguese have not been heard by a native speaker.
