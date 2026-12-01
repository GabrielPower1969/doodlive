# The First Christmas (nativity) — voices

Cast: `tools/story/cast_nativity.json`; run `python3 tools/story/voice_nativity.py gen --lang zh|en` (voice.py with the
peter / zacchaeus guards: runaway + crowd; local Qwen3-TTS, nothing leaves the machine, no edge-tts), then
`python3 tools/story/voice_nativity.py check --asr` and `python3 tools/story/build_timeline.py nativity`.
Cantonese (yue) is not done in this pass.

| Role | zh / en (Qwen, local) | f0 target (zh) |
|---|---|---|
| narrator | `vivian`, same as every pack | n/a |
| gabriel | VoiceDesign, the same angel as the Gabriel pack: warm young baritone, never shouts | 130-172 Hz |
| mary | **new** VoiceDesign: a 17-18 year old girl, clear, soft, sweet | 205-290 Hz |
| joseph | **new**: about 30, a gentle steady carpenter, mid-low | 95-135 Hz |
| shepherd | **new**: 40s, bright, warm, a little country | 115-165 Hz |
| magus | **new**: about 60, deep, calm, kind (one line, nt_32) | 80-125 Hz |

Takes (the lead asked for speed over takes, 2026-12-02): 1 take for every line, 2 takes for the key lines of gabriel and
mary (nt_04 06 09 19 24 27 34). Re-spoken after the check with 3 takes / seed 71 ("lines" overrides in the cast file):
zh nt_01 (first take 14.1 s with long pauses, now 9.2 s), nt_14 (约瑟 heard as 耶瑟), nt_28 (伯利恒 heard as 博力行,
error 23 % -> 0 %), nt_29 (the voice added a laugh, 哈哈, that is not in the text; error 18 % -> 0 %).
Total timeline after re-timing from the real durations: **238.5 s** (35 lines, 12 shots; the estimate was shorter).
First attempt (original takes 16 / 3 for the roles) was abandoned after 22 min because the Mac was swapping; no audio from it is used.
Wall time: gen zh + en 84 min (about 1.2 min per line, the GPU shared with another session), check --asr about 5 min,
the four re-takes about 8 min.

## Checks (`voice_nativity.py check --asr`, 2026-12-02)

- Every clip -16.0 LUFS (+-0.2); true peak <= -1.5 dBTP except **en nt_31 (-1.4, 0.1 dB over)**; left as is.
- Transcript error (whisper large-v3-turbo): **zh** mean 2.4 %, max 10 % (nt_02, punctuation / name spelling differences);
  0 lines over 10 %. **en** mean 0.9 %; only nt_20 at 20 % and that is the spelling "Emmanuel" vs the text "Immanuel"
  (it says the name right; not re-spoken).
- Names, zh, by transcript: 拿撒勒 heard 拿萨勒, 马利亚 heard 玛利亚 / 玛丽亚 (homophones), 加百列 ok, 耶稣 ok, 约瑟 ok
  (one 耶瑟 in nt_14 before the re-take, gone now; heard right in nt_02), 伯利恒 ok, 以马内利 ok, 大卫 heard 大魏
  (same pinyin wèi), 没药 spoken 末药 via sayMap, heard 墨药 (same mò yào). The transcript cannot tell these homophone
  pairs apart, so **listen** for 拿撒勒 (not 拿萨勒) and 马利亚.
- The `check` PROBLEMS list before re-timing (maxSec / next line) was fixed by `build_timeline.py` (it re-times, it never
  stretches audio); after re-timing only the nt_31 en peak remains.

## Listen first (nobody has listened yet)

- `zh nt_01` and `zh nt_10`: the narrator opens slowly (pace 2.4 to 2.9 syllables per second), check it is not dragging.
  nt_13 zh is also slow (10.6 s).
- `zh nt_14`: that 约瑟 is yuē sè, and 大卫 does not sound like 大魏 (a different tone is fine, a wrong name is not).
- `zh nt_01`: 拿撒勒 and 马利亚 pronounced right (see above).
- `zh nt_29` / `nt_28`: the shepherd, one take re-spoken; no laugh at the start of nt_29.
- Same person across lines: mary (nt_05 07 09 19 34), joseph (12 15 17 20), shepherd (22 23 28 29), gabriel (04 06 08 11 24 25 27).
  Only two takes were allowed for the key lines, so drift is possible. The en median-pitch measure for en joseph and
  shepherd came out higher than the zh one (en joseph 168-309 Hz), which may be a pitch-tracker artefact or a real
  voice drift: listen to en nt_12 / 15 / 17 / 20 together.
- `en nt_20`: "Immanuel" spelling vs how it is spoken; `en nt_31` true peak 0.1 dB over.
