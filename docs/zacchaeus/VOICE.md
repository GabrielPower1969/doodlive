# Zacchaeus — voices

Cast: `tools/story/cast_zacchaeus.json`; run `python3 tools/story/voice_zacchaeus.py gen --lang zh|en` (voice.py with the
peter guards, local Qwen3-TTS, nothing leaves the machine), then `python3 tools/story/build_timeline.py zacchaeus`.
Cantonese: `menv python tools/story/voice_yue.py --stories zacchaeus` (Edge zh-HK voices; the public Bible-story lines
are sent to Microsoft's TTS, docs/I18N.md §6). Casting in `tools/story/voice_yue.json` `stories.zacchaeus`.

| Role | zh / en (Qwen) | yue (Edge) |
|---|---|---|
| narrator | `vivian`, same as every pack | HiuMaan −6 % |
| jesus | the shared VoiceDesign Jesus + timbre pin (cast_peter.json) | WanLung −8 %, −3 Hz |
| zacchaeus | **new** VoiceDesign: a short rich man, higher and quicker than any other man, squirrel-like; smug, then sincere and joyful (f0 150-230 Hz) | WanLung +8 %, +14 Hz |
| seller1 (the baker) | **new**: round jolly booming baker (f0 100-150 Hz, warm) | WanLung −2 %, −6 Hz |
| seller2 (the farmer) | **new**: thin dry grumbling farmer (f0 110-160 Hz) | WanLung −6 %, −2 Hz |

Two takes per line (the peter setting); zc_04 and zc_19 re-spoken with 4 takes / seed 71 (the name 撒该 was misheard by
the transcript check; now 0 % error). The timeline is timed from the longest language per line: 190.3 s.

Checks (`voice_zacchaeus.py check --asr`, 2026-11-30): every clip fits its slot; en 0 lines over 10 % transcript
error; zh zc_27 12 %, zc_28 11 % (救恩 heard as 就恩, a homophone). Cantonese: 31/31, 2 to listen to (zc_05, zc_11).

## Listen first

- `zc_02` / `zc_26`: the counting rhyme must sound like the same man, greedy then generous.
- `zc_17`: Jesus calling up into the tree; must be warm, not shouted.
- `zc_18`: the stunned whisper turning into joy.
- Cantonese: the three new men are all WanLung with offsets; Zacchaeus +14 Hz may sound thin.
