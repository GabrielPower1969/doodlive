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

## fr de ja es pt (`voice_i18n.py`, 2026-12-02)

Run: `.venv-voice/bin/python -u tools/story/voice_i18n.py --stories nativity,paul,job --langs fr,de,ja,es,pt` (default
`--takes 3`; local Qwen3-TTS VoiceDesign, nothing leaves the machine, no edge-tts). Text from `assets/paul/i18n.json`.
Each role is its English design from `cast_paul.json` (accent words stripped) plus "a native <language> speaker"; the
narrator is the shared i18n storyteller of `voice_i18n.json` (not `vivian`). No overrides. Nothing keeps the four men's
pitches apart here (the zh/en cast pins pitch windows; VoiceDesign from text cannot). 38/38 lines in each language.
Git keeps the MP3s and `report-/sources-<lang>.json`; the WAVs are git-ignored (`tools/story/voice_wavs.sh` after a
clone). The next APK build picks them up (`DGSetup` copies every `audio/voice/<lang>`).

Checks `[A · report-<lang>.json, scratch loudness pass, 2026-12-02]`:
- Mean transcript error fr 2.2 %, de 2.0 %, es 1.2 %, pt 3.9 %, ja 24.7 % (ja is a character rate, noisy: the text is
  mostly kana and whisper writes kanji). Flagged by the script: pt pl_21 pl_25, only because whisper writes "276"
  for "duzentas e setenta e seis".
- Loudness -16.5 to -15.8 LUFS, true peak <= -1.5 dBTP.
- Re-taken because the transcript missed a word (extra seeds 3-9, kept the first take whose transcript has it;
  `sources-<lang>.json` records the take): ja pl_05 (ローマ was どうま), pl_19 (十四日目 was 十四ないめ, plus a trailing
  "あっあっ"), pl_24 (岸 / 板に). pt pl_25: the script had kept take 1 ("Dezentas e setente … se perda") because the digits
  cost takes 0 and 2 more; take 0 ("Todos … 276 pessoas e ninguém se perdeu") is kept now.
  `voice_i18n.py --force` would bring back the script's own choice for these lines.

## Listen first, fr de ja es pt (nobody has listened yet)

- **ja pl_23** 大波で (おおなみ): 5 takes, never heard right (胴渡部 / ダイラミ / たいまみ), so the voice may read だいなみ.
  **ja pl_25** 岸に: 5 takes heard 歌詞 / 串 / クシ. If wrong, write the word in kana in `i18n.json` (the subtitle changes too)
  and re-take.
- ja names and words: pl_01 パウロ (heard パオロ), pl_13 いのりました (heard 乗りました), pl_07 大さわぎ, pl_28 火のそば (heard 歯),
  pl_36 島 (heard ティマ).
- pt pl_19 "comia" (heard "caminha"), pl_32 "Ele está" (heard "Eu está"), pl_34 Públio (heard "Pudlio"), pl_09 "zarpar".
- Sounds whisper cannot check: the skipper's laugh in pl_08 and the wind (Ouuuh / Huuu / Fuuu) in pl_10, all languages.
- **Not cut in the app** (corrected 2026-12-02). An earlier note here listed up to 21 lines per language that
  `DGDirector.Say` would cut, measured against the authored line times. This pack plays on StoryDirector, which
  re-times the play to the installed clips (StoryRetime), so a longer line moves the next one later:
  `tools/story/voice_fit.py` finds no cut line in any language `[A · measured]`. Recorded on the A53 in ja: pl_05
  (12.7 s) plays to its end and pl_06 starts 0.7 s later. The cost is a longer play: ja 319 s against zh 265 s
  (+55 s), pt 300 s (docs/I18N.md §7).
- Same person across lines and the four men apart: paul (05 07 15 16 20 26 33 35 38), julius (04 09 18 24), skipper
  (08 11 17 22), publius (28 30 32 34); gabriel (14) once. Each line is designed again from the description.
