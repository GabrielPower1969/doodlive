# Elijah and the Fire from Heaven — pack plan (this pack's index)

Shared instructions: `docs/pack-plans/00-INDEX.md`. This page holds only what is specific to this pack.

Ids: story `elijah` · prefix `el` · env `EL_` · set `carmel` · line ids `el_01…el_38` · 12 shots.

## How this pack was started (2026-11-30, 08:00-09:30, a two-hour run on the MacBook)

The owner asked for more stories "still to a high standard, in fine detail" (故事仍旧高标准，精细化) within two hours,
and waived Gates 1 and 2 as on the night before. Two packs were started side by side (`zacchaeus` and this one), sharing
one local TTS lock. Rather than ship re-used Babel builders as "Elijah", this run stopped at a clean line: the story,
the words in three voiced languages, the score and the plan for the look are done; the Blender work (characters, set,
animation, sheet) is planned in CONTRACT.md and not started. Every decision below was taken without the owner and is
written down for him to overrule.

## State

| Stage | State |
|---|---|
| 1 Plan | done: STORY.md, storyboard/story.py (12 shots, 38 lines, estimate 4:08), DESIGN.md, CONTRACT.md, manifest (registry kept as `_registry_at_integration`) |
| Gates 1-2 | waived by the owner for this run; owner review still owed (script and look) |
| 3 Characters | **look draft done**: `pipeline/el_characters.py` + `el_costumes.py`; 5 GLBs, faces, previews in `docs/elijah/design/previews/`, verify passes (RIG.md) |
| 3 Set + sheet | **done** 2026-11-30 afternoon: `pipeline/el_carmel.py`, `tools/story/sheet_elijah.py`; VERIFY PASS, CLEARANCE OK, SHEET PASS, SIGNATURE DISTINCT (SET.md) |
| 4 Animation | **done**: `pipeline/el_animate.py`, 55 actions on the Babel rigs (ANIMATION.md), contact sheet + `anim/key_frames.png` looked at |
| 4 Voice | zh + en + yue 38/38; fr de ja es pt with `voice_i18n.py` (2026-11-30 afternoon); Arabic subtitles only |
| 4 FX | **new C#** `StoryFxElijah.cs` (`altar_fire`, `steam_puff`), checked with `Preview~/run.sh elijah`; aliases for the beam and the flash (FX.md) |
| 5 Music | 12 cues + 9 SFX + preview_mix.mp3 on the voiced timing (I -17.1 LUFS; voice over bed median 11.6 dB) |
| 6 Integration | **done**: registry order 17, library after zacchaeus; merge_packs, make_fonts, pack.py, make_sheet_signatures, i18n merge; `check.py elijah` 12 checks 0 FAIL |
| 7 Device | not yet: APK build, install and demo recording are the main session's (then `make_covers.py elijah` with a cover second in library.json) |

## Decisions taken in this run (for the owner)

- **Beats**: the drought, Ahab meets Elijah, "how long will you wobble?", the fire test, Baal's prophets from morning
  to evening, twelve stones, water three times, Elijah's prayer, fire from heaven, "The Lord, He is God!", and the
  rain (1 Kings 18:41-45) as a happy ending. Left out: v28 (self-cutting), v40 (Kishon), Jezebel, Obadiah, the numbers.
- **The bull is "the gift" (祭物)**, a bundle on the wood; no animal on the page.
- **A kind old farmer** (ours) speaks for "the people" and carries the water: the child's eyes in the story.
- **Ahab** is a blusterer, kneels at the fire and cheers in the rain (the Bible has him ride off; the cheer is ours).
- **Two prophets of Baal** stand for "many"; they are comic, never mocked; the only joke is Elijah's own (v27).
- **No God voice**: God answers with fire and rain only.
- **Look**: each actor is planned on a Babel body (elijah <- strong, ahab <- boss, farmer <- brick, baal1 <- lanky,
  baal2 <- stocky) with **new costume and hair parts** (Elijah's shaggy hair cloak and leather belt, Ahab's crown,
  the farmer's straw hat and jar, the prophets' sun-disc hats), so Babel's clips play and the sheet still shows three
  new people. Babel's own figures are not re-used as they are: a child who has coloured Babel would see the same three
  men.
- **Shelf**: library `after: zacchaeus`, registry order 17 (zacchaeus 16).
- **Cantonese** follows the app rule (Edge zh-HK; Qwen has no Cantonese).

## Next steps (in order)

1. zh + en voices: `python3 tools/story/voice_elijah.py gen --lang zh`, then `--lang en` (queued in this run; check
   `assets/elijah/audio/voice/{zh,en}`), then `python3 tools/story/build_timeline.py elijah`.
2. Re-run `python3 tools/story/voice_yue.py --stories elijah --force` (slots from the real zh timing) and
   `python3 tools/story/music_elijah.py` (writes MUSIC.md and the preview mix).
3. Characters: `pipeline/el_characters.py` on the Babel bodies with this pack's costume builders (DESIGN.md §1).
4. Set: `pipeline/el_carmel.py` (DESIGN.md §2, marks CONTRACT §6) and `tools/story/sheet_elijah.py`.
5. Animation: `pipeline/el_animate.py` (CONTRACT §4; the new clips first: pray_up, pour, dance, build).
6. Six more languages (fr de ja es ar pt): text, then `voice_i18n.py`.
7. Integration (lead): rename `_registry_at_integration` to `registry`, merge, pack, check, device.

## First cuts if the voiced play runs long

`el_08` (everyone came up), `el_14` (Baal's prophet boasts), `el_24` (trench and wood: the picture shows it).
