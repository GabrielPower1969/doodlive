# In the Beginning (creation) — voices

Cast: `tools/story/cast_creation.json`; run `python3 tools/story/voice_creation.py gen --lang zh|en` (copy of
voice_job.py: local Qwen3-TTS only, never edge-tts; runaway guard; takes the `/tmp/doodlive_tts.lock` file lock, and the
run script also held the `/tmp/doodlive-tts.lock` mkdir lock), then `check --asr` and
`python3 tools/story/build_timeline.py creation`. Cantonese and the other 7 languages not done.

| Role | Lines | Voice |
|---|---|---|
| narrator | cr_01 02 04 06 09 11 13 15 17 19 20 22 24 27 29 30 | `vivian` (the shared storyteller, copied from cast_job.json) |
| god | cr_03 05 07 08 10 12 14 16 23 28 | VoiceDesign, the library's God voice (copied exactly from cast_job.json) |
| adam | cr_18 21 25 31 | new VoiceDesign: a young man, warm, bright, joyful; f0 zh 120-160 / en 125-165 Hz (above god) |
| eve | cr_26 32 | new VoiceDesign: a young woman, bright, gentle; f0 200-260 Hz; younger and lighter than the narrator |

Takes: 1 per line; 2 for cr_03. Re-spoken with 3 takes / seed 71 (cast `lines`): zh cr_01 cr_02 cr_06 and en cr_02
cr_15 cr_24 because the first take dragged (long pauses, ~2 characters/s: zh cr_01 13.6 -> 9.1 s, en cr_24 15.0 ->
9.0 s); every Adam line (zh + en) and en Eve because their pitch sat high (see below).
Timeline after re-timing: **269.8 s** (32 lines, 11 shots; estimate was 246.9 s). zh and en both 32/32 voiced.

## Checks (`check --asr`, 2026-12-02 11:06)
- Every clip -16.0 LUFS (+-0.3), true peak <= -1.5 dBTP; all clips fit maxSec with >= 0.2 s before the next line.
- Transcript error: zh mean 1.0 %, max 6.7 % (cr_07 旱地 heard 汉地, a homophone); en mean 0.5 %, max 8.3 % (cr_27
  "Adam and Eve" heard "Adam, Eve").
- **Adam's pitch is high for a young man**: median f0 zh 177-227 Hz, en 206-282 Hz (window 120-165), still after 3
  takes; Eve en 362-366 Hz (window 200-260). The f0 tracker can jump octaves on breathy frames, so listen before
  re-voicing (a lower design text, or f0Weight up, then `gen --only cr_18,cr_21,cr_25,cr_31 --force`).
- Preview (`assets/creation/audio/preview_mix.mp3`, zh): 243 s, -16.9 LUFS, voice over the bed median 12.5 dB, worst
  cr_01 10.4 dB.

## Listen first (nobody has listened yet)
- Adam (cr_18 21 25 31): does he sound like a young man, not a boy or a woman? Eve en (cr_26 32): not squeaky.
- zh cr_01 / cr_02 / cr_06 and en cr_15 / cr_24 after the re-takes: natural pace, no dead air.
- Adam (cr_18 21 25 31) is the same young man in every line; Eve (cr_26 32) sounds clearly different from the
  narrator (both are women).
- God's short "要有光！" (cr_03): strong and warm, not shouted.
- en "Eden", "Adam", "Eve" pronounced normally; zh 夏娃 (xià wá), 伊甸 (yī diàn).
