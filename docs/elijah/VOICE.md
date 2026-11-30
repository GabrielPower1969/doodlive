# Elijah and the Fire from Heaven — voice

Cast: `tools/story/cast_elijah.json` (zh, en; Qwen3-TTS, VoiceDesign per role, takes 1) and the `elijah` entry of
`tools/story/voice_yue.json` (Cantonese, Edge zh-HK: Qwen reads Cantonese characters in Mandarin). Roles: narrator
(the family storyteller, unchanged), elijah, ahab, farmer, baal1, baal2. No God voice.

Run: `python3 tools/story/voice_elijah.py gen --lang zh|en` (holds `/tmp/doodlive_tts.lock`), then
`python3 tools/story/build_timeline.py elijah`; Cantonese: `menv python tools/story/voice_yue.py --stories elijah`
(text from `tools/i18n/staging/yue.json` via `assets/elijah/i18n.json`).

## State (2026-11-30)

- zh 38/38, en 38/38 (Qwen, takes 1); `build_timeline.py elijah` -> 272.5 s; `voice_elijah.py check`: all clips fit
  maxSec and leave >= 0.2 s before the next line.
- yue 38/38 re-rendered with `--force` on the voiced timing; 5 flagged by the transcript check (listen first).

## Listen first (yue, flagged)

| Line | Role | Text | Whisper heard | Similarity |
|---|---|---|---|---|
| `el_03` | farmer | 唉，啲地都爆晒，個罐都空晒…… | 哎呀,地都爆了,各罐都空了。 | 0.545 |
| `el_18` | elijah | 大聲啲呀！可能佢諗緊嘢，可能佢出咗街…… | 大聲點呀!可能他在想事,可能他在出街上。 | 0.533 |
| `el_20` | baal2 | 巴力！醒吓呀！ | 巴力,省下! | 0.5 |
| `el_22` | elijah | 大家行近啲嚟！ | 大家 Yas binONG DE LILEY ! | 0.333 |
| `el_26` | farmer | 倒水？但係……啲水會整濕晒啲柴喎！ | 《堵水》?但是,《堵水》会整湿曹洋草的柴禍。 | 0.462 |
