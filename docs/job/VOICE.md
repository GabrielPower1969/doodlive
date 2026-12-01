# Job (job) — voices

Cast: `tools/story/cast_job.json` (sayMap zh 比勒达 -> 比乐达; en Job -> Jobe, Uz -> Ooz); run `python3 tools/story/voice_job.py gen --lang zh|en`
(copy of voice_nativity.py; local Qwen3-TTS, no edge-tts), then `check --asr` and `python3 tools/story/build_timeline.py job`. Cantonese not done.

| Role | Voice |
|---|---|
| narrator | `vivian` |
| god (jb_04 23 24 25 26 29) | VoiceDesign, shared voice of God as set in the cast file |
| job, eliphaz, bildad, zophar | new VoiceDesign roles |

Takes: 1 per line; 2 for jb_09 jb_10 jb_13 jb_21 jb_27 jb_35. Re-spoken after the check, 3 takes / seed 71: zh jb_02 (约伯 was dropped), jb_08
(约伯 heard 玉博, fixed), jb_23 (约伯 heard 岳伯, still not exact), jb_29; en jb_02 jb_05 jb_14 jb_17 jb_30 jb_32 (the name Job heard as Joop / Jopi /
Jujub / Joe; jb_02 jb_05 jb_17 jb_32 now fine).
Timeline after re-timing: **294.7 s** (35 lines, 12 shots; was 263.8 s estimated). zh and en both 35/35 voiced.

## Checks (`check --asr`, 2026-12-02)
- Every clip -16.0 LUFS (+-0.3), true peak <= -1.5 dBTP.
- Transcript error: zh mean 1.9 %, max 14 %; en mean 4.8 %, max 30 % (jb_15: "recognise" vs "recognize", spelling only).
- Still off by transcript: **en jb_30** says "Joe" for Job (still after 3 takes); **en jb_14** "Jobimd" and "Eliphas"; zh jb_23 约伯 heard 岳伯 (yuè vs yuē);
  zh jb_29 / jb_14 以利法 / 琐法 heard 依立法 / 所法 (homophones); zh jb_02 starts "也不爱上帝" in the transcript (约伯 is written in the text).

## Listen first (nobody has listened yet)
- en jb_30, en jb_14: is the name Job said as Job (not Joe)? en jb_01 "Uz" spoken as Ooz.
- zh jb_02 and jb_23: 约伯 is yuē bó, not yuè.
- zh jb_14 / jb_29: 以利法 比勒达 琐法 sound right.
- zh jb_34 and jb_30: Bildad's "哼……" and Eliphaz's "呃……" are short grunts, not long hums.
- Same person across lines: job (03 09 10 13 20 21 27 28 31 35), god (04 23-26 29): the god voice has 12 takes in cast; check it feels the same in 04 and 29.
