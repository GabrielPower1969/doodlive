# Peter and Jesus — voices

Engine: Qwen3-TTS on this Mac (Apache-2.0; `sources.json` records engine and licence per clip), no edge-tts.
`tools/story/cast_peter.json`: narrator, jesus, peter, john, andrew copied from `cast_lastsupper.json` (the same
people and voices as Real Miracles / The King Who Serves, incl. the f0 ranges and timbre pins); new role `girl`
(young servant girl, VoiceDesign, f0 200-300 Hz). Run: `python3 tools/story/voice_peter.py gen|check`
(voice.py + the lastsupper / risen runaway and crowd guards).

## State (2026-11-30 02:48)

- **zh: 44 / 44 clips**, `check` clean except `pe_41` true peak 0.7 dB over the −1.5 dBTP limit (the mix limiter
  catches it; regenerate or re-level when the en pass runs). Takes: 2 per line (not 4-8 as in the source packs: the
  shared GPU was loaded, the lock was busy for an hour).
- **en: not generated.** The lead queues the en pass after babel's zh: `python3 tools/story/voice_peter.py gen --lang en`,
  then `check`, `python3 tools/story/build_timeline.py peter` and `python3 tools/story/music_peter.py`.
- Timeline re-timed from the zh clips: 249.2 s (zh voice total 213 s); en will likely add 10-20 s (target 3:45-4:15).

## Listen first

1. `pe_08` Peter "Whoa! Fish! ... The net's breaking!" — transcript err 0.11 ("网又破了"); check the shout stays deep.
2. `pe_20` Jesus "你这小信的人" — heard as "小心" by ASR (homophone risk); a parent should hear 小信.
3. `pe_07` Peter "你说撒，我就撒" — heard as "仨" (homophone of 撒, fine in context; check meaning is clear).
4. `pe_37` narrator "一百五十三条" — err 0.22 only because ASR writes 153 in digits.
5. `pe_28` girl (new voice) and `pe_16` John's "鬼……鬼呀" (comic, not scary).
6. `pe_41` (true peak) and every Peter line for one consistent voice (V1).
