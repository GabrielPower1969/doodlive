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

## fr de ja es pt (`voice_i18n.py`, 2026-12-02)

Run: `.venv-voice/bin/python -u tools/story/voice_i18n.py --stories nativity,paul,job --langs fr,de,ja,es,pt` (default
`--takes 3`; local Qwen3-TTS VoiceDesign, nothing leaves the machine, no edge-tts). Text from `assets/job/i18n.json`.
Each role is its English design from `cast_job.json` (accent words stripped) plus "a native <language> speaker"; the
narrator is the shared i18n storyteller of `voice_i18n.json` (not `vivian`). **One override**, `stories.job.god` in
`voice_i18n.json`: the en design without its last sentence "Clear standard English.", which the script's accent filter
does not strip (every language would have been asked for English). 35/35 lines in each language. Git keeps the MP3s and
`report-/sources-<lang>.json`; the WAVs are git-ignored (`tools/story/voice_wavs.sh` after a clone). The next APK build
picks them up (`DGSetup` copies every `audio/voice/<lang>`).

Checks `[A · report-<lang>.json, scratch loudness pass, 2026-12-02]`:
- Mean transcript error fr 3.6 %, de 2.5 %, es 2.9 %, pt 5.5 %, ja 25.5 % (ja is a character rate, noisy: the text is
  mostly kana and whisper writes kanji). Flagged by the script: fr jb_34, de jb_18, pt jb_34, all Bildad's "Hmpf" /
  "hourra" spelled differently.
- Loudness -16.5 to -15.8 LUFS, true peak <= -1.5 dBTP.
- Re-taken because the transcript missed a word (extra seeds 3-9, kept the first take whose transcript has it;
  `sources-<lang>.json` records the take): ja jb_10 (主が was ルムが), jb_16 (ヨブ was ジョブ, 七日七晩), jb_20 (わるい), jb_22 /
  jb_31 / jb_35 (神さま was はみさま / 三味様), jb_23 (大地 was バイジ, あけの星 was 明け直し), jb_26 (馬より was ヴァヨリ; the
  kept take is heard 魔より, i.e. a devoiced u); es jb_04 (siervo was "siebel"); pt jb_14 (Jó was "Eu").
  `voice_i18n.py --force` would bring back the best of takes 0-2 for these lines.

## Listen first, fr de ja es pt (nobody has listened yet)

- **The name Job** in each language: fr Job (jb_01 heard "Jab"), de Hiob (jb_01 heard "Siob"), es Job is said "Hob" (jb_08
  heard "Hope", jb_14 "Zop"), pt Jó (jb_02 heard "E ó", jb_08 "já", jb_30 "Jã"), ja ヨブ (jb_14 / jb_19 heard ヨーブ).
- ja jb_08 大風 (heard 東風), jb_25 子ライオン (heard クライオン), jb_33 前の (heard アエの), jb_26 馬より (see above).
- de jb_14 "trösten" (heard "trasten"); de jb_03 runs 1.8x the English length (Job sounds slow?). fr jb_01 "d'Outs".
- Bildad's "Hmpf" (jb_18, jb_34) and Eliphaz's stammer (jb_30) in every language: short sounds, not words.
- **Not cut in the app** (corrected 2026-12-02). An earlier note here listed up to 21 lines per language that
  `DGDirector.Say` would cut, measured against the authored line times. This pack plays on StoryDirector, which
  re-times the play to the installed clips (StoryRetime), so a longer line moves the next one later:
  `tools/story/voice_fit.py` finds no cut line in any language `[A · measured]`. The cost is a longer
  play: ja 334 s against zh 282 s (+52 s), pt 291 s (docs/I18N.md §7).
- Same person across lines: job (03 09 10 13 20 21 27 28 31 35), god (04 23 24 25 26 29), eliphaz (15 17 30); each line is
  designed again from the description, so the voice can drift.
