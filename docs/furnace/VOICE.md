# Voices — Three Friends in the Fire (`furnace`)

Local Qwen3-TTS through `menv` only (no edge-tts), zh + en, made with `tools/story/voice_furnace.py gen` (a copy of
`voice_job.py`: voice.py + the runaway guard), cast in `tools/story/cast_furnace.json`. One TTS process on the machine:
the run held `/tmp/doodlive-tts.lock` (and `tts_lock.held` → `/tmp/doodlive_tts.lock`) and waited while
`voice_i18n.py | voice_yue | voice_creation` ran.

| Role | zh | en |
|---|---|---|
| narrator | stock `vivian` (the shared storyteller), 1 take | stock `vivian`, 1 take |
| king | stock `uncle_fu` (Daniel's / Esther's king: one stable person), 2 takes | stock `ryan` with a booming-king instruct, 2 takes (the first VoiceDesign king drifted far above its 95-140 Hz window on all 9 lines and was replaced, 2026-12-02 10:03) |
| shadrach | VoiceDesign bright big brother, f0 140-175 Hz | f0 150-185 Hz |
| meshach | VoiceDesign warm, low, calm, f0 115-145 Hz | f0 120-150 Hz |
| abednego | VoiceDesign youngest, f0 175-215 Hz | f0 185-225 Hz |
| gabriel | silent | silent |

sayMap: zh 米煞 → 米霎 (shà); en Shadrach → Shad-rack, Meshach → Mee-shack, Abednego → Ah-bed-nee-go,
Nebuchadnezzar → Neb-yoo-kad-nezzar, Dura → Doo-rah. Other languages (fr de ja es ar pt yue) are subtitles in
`assets/furnace/i18n.json`; their voices are a later run of `tools/story/voice_i18n.py` (not made here).

After any new take: `python3 tools/story/build_timeline.py furnace` (re-time), then `python3 tools/story/music_furnace.py`.

## fr de ja es pt (`voice_i18n.py`, 2026-12-04)

Run: `.venv-voice/bin/python -u tools/story/voice_i18n.py --stories creation,furnace --langs fr,de,ja,es,pt` (default
`--takes 3`; local Qwen3-TTS VoiceDesign, nothing leaves the machine, no edge-tts). Text from
`assets/furnace/i18n.json`; the names come from the translation (fr Shadrac / Méschac / Abed-Nego, de Schadrach /
Meschach / Abed-Nego, es Sadrac / Mesac / Abed-nego, pt Sadraque / Mesaque / Abede-Nego), not from the en sayMap.
Overrides in `voice_i18n.json`, `stories.furnace`:
- `king`: new VoiceDesign text ("a big, round, pompous king … deep, low, booming, grand bass-baritone, comic when he is
  cross, warm and kind at the end, never scary"). The en king is the stock voice `ryan` (no design to borrow) and zh is
  `uncle_fu`, so **the fr/de/ja/es/pt king is a different voice from zh/en**; nobody has listened to it.
- `shadrach`, `meshach`, `abednego`: the en design without "Clear standard English." (not stripped by the accent filter).
30/30 lines in each language, 150 clips. MP3s and `report-/sources-<lang>.json` in git, WAVs git-ignored.

Checks `[A · report-<lang>.json, scratch loudness pass, 2026-12-04]`:
- Mean transcript error fr 5.7 %, de 3.2 %, es 4.6 %, pt 3.7 %, ja 20.5 %. Flagged by the script: fr/es fu_06, fu_21,
  fu_24 and pt fu_06, fu_21; all of them the spelling of the three names or "Snif" (heard "Sniff"), no word missing.
- Loudness -16.2 to -15.8 LUFS, every true peak <= -1.5 dBTP.
- Re-taken with seeds 3-9: ja fu_11 できます (heard だけます; seed 3, err 33 % -> 26 %); ja fu_04 (seed 9, see below).
- Cut-off (`voice_fit.py`, as the app plays it): **0 lines cut**. ja runs 33 s longer than zh (+11 s against the
  authored play); pt is as long as en.

## Listen first, fr de ja es pt (nobody has listened yet)

- **ja fu_04** 角笛 (つのぶえ) and 竪琴 (たてごと): in 10 takes whisper heard カコディ / カドディ and チョウクン / トーコン,
  so Qwen probably reads these kanji wrong. Seed 9 is kept because it is one of the few where 金の像 is heard right (the
  lowest-error seed said カナの像). Fix if it sounds wrong: write つのぶえ / たてごと in the ja text of `i18n.json`
  (the subtitle changes too) and re-take.
- **The king** in every language (fu_02 04 10 15 18 19 21 26 27): a new voice, not the zh/en king. Big and comic,
  not scary?
- The three names in fr/de/es: whisper wrote them the English way (Shadrach, Meshach, Abednego), so check they are said
  the French / German / Spanish way. pt "Sadraki, Mezaki" is how pt-BR says Sadraque, Mesaque.
- Same person across lines (VoiceDesign has no fixed speaker): shadrach (fu_11 25 30), meshach (07 12), abednego
  (08 13 24 29) in each language; the three should sound like three different young men.
