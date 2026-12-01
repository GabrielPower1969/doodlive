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
