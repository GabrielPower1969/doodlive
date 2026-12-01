# Paul and the Big Storm (paul) — voices

Cast: `tools/story/cast_paul.json`; run `python3 tools/story/voice_paul.py gen --lang zh|en` (copy of voice_nativity.py: runaway + crowd guards;
local Qwen3-TTS, nothing leaves the machine, no edge-tts), then `python3 tools/story/voice_paul.py check --asr` and
`python3 tools/story/build_timeline.py paul`. Cantonese (yue) not done in this pass.

| Role | Voice |
|---|---|
| narrator | `vivian`, same as every pack |
| gabriel (pl_14) | the shared angel (VoiceDesign, mfccRef pinned) |
| paul, julius, skipper, publius | new VoiceDesign roles, pitch windows kept apart (78-112 / 114-144 / 146-180 / 182-222 Hz) |

Takes (speed over takes, 2026-12-02): 1 take per line; 2 takes for pl_07 pl_14 pl_16 pl_26 pl_33 pl_38. Re-spoken after the check with
3 takes / seed 71: zh pl_01 (narrator said 春秋以前 for 很久以前; now heard right), pl_27 (true peak -0.9 dBTP, now -2.0), pl_34 (部百流, still
heard 布百流, a homophone-level spelling; kept).
Timeline after re-timing from real durations: **286.6 s** (38 lines, 12 shots; was 265.6 s estimated). zh and en both 38/38 voiced.

## Checks (`check --asr`, 2026-12-02)
- Every clip -16.0 LUFS (+-0.3), true peak <= -1.5 dBTP after the re-takes.
- Transcript error (whisper): zh mean 2.3 %, max 30 % (pl_25: 扑通 heard 普通, same sound; 二百七十六 written as 276: not a real error);
  en mean 1.6 %, max 29 % (pl_25 "276" vs words). pl_08 / pl_21 / pl_34 zh 10-17 % are numerals, laughs written as 哈哈 and name spelling.
- Names zh by transcript: 保罗 ok, 犹流 heard 游流 / 尤流 (same yóu liú, homophone), 部百流 heard 布百流 / 布柏刘, 马耳他 heard 马尔他,
  百夫长 / 罗马 / 克里特 ok. The transcript cannot tell these apart: listen.
- Slow narrator lines (the timeline was re-timed to fit): zh pl_12 10.9 s, pl_13 10.8 s; en pl_13 11.0 s.

## Listen first (nobody has listened yet)
- zh pl_12 and pl_13: narrator drags (about 10.8 s for one sentence)? en pl_13 too.
- zh pl_03 / pl_04: 犹流 is yóu liú, not 游 / 尤 with a wrong tone.
- zh pl_34: 部百流 (bù bǎi liú) and zh pl_27: 马耳他 (mǎ ěr tā).
- zh pl_08 / en pl_08: skipper's laugh is the written one, not extra; zh pl_25 扑通 is the splash sound.
- Same person across lines: paul (05 07 15 16 20 26 33 35 38), julius (04 09 18 24), skipper (08 11 17 22), publius (28 30 32 34): only 1-2 takes, drift possible.
