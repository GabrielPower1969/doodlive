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

## fr de ja es pt (`voice_i18n.py`, 2026-12-04)

Run: `.venv-voice/bin/python -u tools/story/voice_i18n.py --stories creation,furnace --langs fr,de,ja,es,pt` (default
`--takes 3`; local Qwen3-TTS VoiceDesign, nothing leaves the machine, no edge-tts; held `/tmp/doodlive_tts.lock` per
story and language). Text from `assets/creation/i18n.json`. Each role is its English design from `cast_creation.json`
(accent words stripped) plus "a native <language> speaker"; the narrator is the shared i18n storyteller of
`voice_i18n.json` (not `vivian`), as in every other pack. One override in `voice_i18n.json`: `stories.creation.god` =
the en design without "Clear standard English." (the accent filter does not strip that wording; same as job.god).
32/32 lines in each language, 160 clips, 49 min for both packs. Git keeps the MP3s and `report-/sources-<lang>.json`;
the WAVs are git-ignored (`tools/story/voice_wavs.sh` after a clone). The next APK build picks them up.

Checks `[A · report-<lang>.json, scratch loudness pass, 2026-12-04]`:
- Mean transcript error fr 0.9 %, de 0.6 %, es 0.4 %, pt 1.6 %, ja 24.1 % (ja is a character rate, noisy: the text is
  mostly kana with spaces and whisper writes kanji). Nothing flagged by the script.
- Loudness -16.6 to -15.9 LUFS; true peak <= -1.5 dBTP except **fr cr_08 (-1.3)** and **de cr_28 (-1.2)**, left as is.
- Re-taken with extra seeds 3-9 where the transcript missed a word (`sources-<lang>.json` records the take):
  fr cr_17 "devint" (err 19 % -> 0 %), de cr_27 "Eva" (was heard "Ava", -> 0 %), es cr_26 "Adán" (was "Abain", -> 0 %),
  pt cr_24 "costelas" (was "castelas", -> 0 %), ja cr_02 水 (seed 3), cr_07 天 (seed 3), cr_25 人 (seed 5).
  ja cr_13 (seed 8), cr_26 (seed 6), cr_31 (seed 6): no seed got the key word through, kept the lowest error.
  `voice_i18n.py --force` would bring back the best of takes 0-2 for these lines.
- Cut-off (`voice_fit.py`, as the app plays it): **0 lines cut** in any language. The play re-times to the clips: ja
  runs 33 s longer than zh (+3 s against the authored 270 s), fr/de/es/pt are shorter than authored.

## Listen first, fr de ja es pt (nobody has listened yet)

- **ja cr_31** 「空も 海も 花も 動物も、ぜんぶ 神さまが」: in 10 takes whisper never heard 海 or 花 and heard 神さま as
  沢様 / 戦士山 / サン様. If the voice garbles it, write the words in kana in the ja text of `i18n.json` (the subtitle
  changes too: うみ, はな) and re-take the line.
- **ja cr_13** 五日め (heard 宇治雨 / うにざめ) and 小さな (そさな); **ja cr_26** 神さま (heard ささま / サナ);
  **ja cr_21** 馬 (heard マ in every take: it may just be a short word).
- ja cr_07 乾いた地 is heard 渇いた地 / 血 (same sound, ち), fine if the line sounds right.
- pt cr_25 "Uau!" was heard "Oh, Adó!", pt cr_32 "Aos olhos dele" heard "Olha os olhos dele".
- Same person across lines: VoiceDesign has no fixed speaker, each line is designed again from the description. Check
  god (cr_03 05 07 08 10 12 14 16 23 28), adam (18 21 25 31), eve (26 32) in each language.
