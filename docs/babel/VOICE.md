# The Tower of Babel — voices (Voice role)

Engine: Qwen3-TTS (Apache-2.0) on this Mac, through `tools/story/voice_babel.py` (voice.py + the Saul pack's runaway /
crowd guards + `speakLang`). No edge-tts. Cast: `tools/story/cast_babel.json`.

| Role | Voice | Why |
|---|---|---|
| narrator | Qwen `vivian`, the family storyteller | same as every pack |
| god | the Jonah God VoiceDesign (warm fatherly baritone, f0 80-125 Hz, light hall) | one God voice across packs |
| boss | VoiceDesign, young bright tenor (f0 150-215) | from the Saul voice description, re-worded (showman, bossy then humble) |
| brick | VoiceDesign, old soft voice (f0 130-210) | Ananias-like body, re-worded |
| strong | VoiceDesign, big warm baritone (f0 105-150) | Barnabas-like body, re-worded |
| mixer | VoiceDesign, light cheerful nasal (f0 120-190) | new |
| lanky / stocky | VoiceDesign, thin and high (175-260) / round and gruff (95-140) | the Saul guards' comic pair, re-worded |

`speakLang` lines (bb_20, bb_22-25, bb_31-35): the en role speaks the foreign `say` text in French, German, Japanese,
Spanish or Portuguese (Qwen3-TTS language codes); the zh track gets the same take (one cache key). Japanese lines are
one take (the transcript check cannot score them). The subtitles keep the bracketed gloss; it is not spoken.

## State of the overnight run (2026-11-30)

Takes were cut to 1 per line after measuring ~2 min per take with three agents on one GPU. The TTS lock
(`/tmp/doodlive_tts.lock`) was then taken by the `peter` pack's voice run at 01:22 and still held at the end of the
night, so this pack's generation waited (never killed, R: respect the lock). Done before that: zh `bb_01`-`bb_04`
(3 takes each). See the lead's report for the final count. To finish:

```
python3 tools/story/voice_babel.py gen        # waits for the lock; resumes; cached takes are free
python3 tools/story/voice_babel.py check
python3 tools/story/build_timeline.py babel   # re-time the play to the real clips
python3 tools/story/music_babel.py            # re-fit the music
```

## Listen first

- Every foreign-language line (bb_20, 22-25, 31-35): pronunciation not checked by a native speaker; Qwen3's
  VoiceDesign voices were described in English for them.
- `bb_17`, `bb_18` (God): the gentlest lines; must not sound stern.
- `bb_30` (Babel / 变乱): the pun is explained, not played; check 巴别 is read bā bié.
- `bb_12` (Stocky's noodle arms) and `bb_21` (the shouted "A BRICK!"): comic delivery with one take only.
- Names / words to check in transcripts: 示拿, 巴别, 沥青, 上帝.
