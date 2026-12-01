# Job and the Whirlwind (`job`) — pack plan

Made the David way (DESIGN.md §0), on the Nativity pack's machinery: `pipeline/jb_characters.py` /
`jb_animate.py` run `nt_characters.py` / `nt_animate.py` (which run D&G's `dg_build.py` / `dg_animate.py`) with
asserted in-memory patches; `pipeline/jb_uz.py` follows `nt_stable.py` (whole-page ground). Nothing shared edited.

## Stages

| Stage | State (2026-12-02) |
|---|---|
| 1 Story, lines, contract | done (12 shots, 35 lines) |
| 2 Look | characters, faces, set, sheet built; look audit clean (`docs/job/design/audit_strip.jpg`) |
| 3-4 | characters (4 GLBs), animation (40 clips), set `uz` (47k tris, 9 looping clips), sheet PASS |
| 5 Voice / music | not started (local TTS busy) |
| 6 Integration | manifest without `registry` (proposal kept as `_registry_at_integration`); merge, pack, check |
| 7 Device | APK, phone, demo recording |

## Rebuild order

`python3 pipeline/jb_characters.py design faces build build` → `blender … pipeline/jb_uz.py -- all` →
`python3 tools/story/sheet_job.py` → `python3 pipeline/jb_characters.py build` (anchors off the printed lines) →
`python3 tools/story/sheet_job.py` → `python3 pipeline/jb_animate.py build probe`. Check: `sheet_job.py signature`
(title band NCC < 0.6), the look audit (tools/audit/README.md).

## Deviations from DESIGN / CONTRACT (stages 2-4)

1. Job's mantle is an open cream over-robe (both shoulders, open in front), not a cloth over one shoulder: a
   diagonal band does not fit David's shoulder and arm port cleanly.
2. Job's blanket is a skinned mesh node `blanket` (no bone) and takes a texel of the set's ash-heap drawing (grey),
   not the robe's (CONTRACT §10).
3. Sandals take another region's colour (job cream, eliphaz cream, bildad brown, zophar red); no sandals region.
4. God's creatures and the whirlwind are not printed: they take named texels of printed set regions (SET.md).

## Risks / open points

- Cross-legged sitting in long robes deforms the skirt (the back sinks under the ground); seen only in probe renders.
- The blanket is a skinned mesh node found by name (`DGActor.Bone`): verify on the phone that prop("job/blanket")
  hides and shows it.
- Voices and music not made; timing is the estimate (263.8 s).
