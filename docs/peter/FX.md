# Peter and Jesus — FX

No C#. Every id in `storyboard/story.py` is an existing FxDef or a manifest alias:

| Id | Kind | Where |
|---|---|---|
| dawn_glow, night, sea_wind, calm_wave, splash, sparkle, brazier_fire, music_notes, heart_glow, golden_rays | existing | S01/S11, S06-S10, S06, S07, S07/S11, S08, S09-S10, S10, S12, S13 |
| wave_splash | existing alias (Real Miracles: → splash) | S06 boat spray |
| fish_splash | new alias → splash | S04, S11 on `shore.fishNet` |
| beach_fire | new alias → brazier_fire | S11-S13 on `shore.fire` |

`check.py` reports the two new aliases as missing until the lead runs `merge_packs.py` (it writes them into
`DGFxEffects.cs` as `StoryFxAlias`). Not previewed in the FX harness (needs the merged registration).
Timing: `night` (40 s in S06-S07, 44 s in S09-S10) ends before the next dawn; the night FX of S06 may still be on at
the start of S08 if the voices run long: shorten its `dur` after the re-time if the rock scene starts dark.
