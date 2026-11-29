# The Tower of Babel — animation (Animation role)

`python3 pipeline/bb_animate.py all` (build, verify, contact sheet, freshness), 2026-11-30, after the final set.

## Clips

52 actions, exactly CONTRACT §4 (boss 12, brick 9, strong 5, mixer 5, lanky 10, stocky 11); `timelineMissing []`.
Every clip is the Saul pack clip of the same body (CONTRACT §4), baked on this pack's rigs. Loops: every seam OK; lowest
mesh point ≥ −0.0005 in every clip (kneel / sit / fall clips included); verify sampleErr ≤ 7e-6.
Travel speeds (`clips.json` naturalSpeed): walk 0.09, boss `march` 0.11, `walk_puff` 0.085 = story.py's V_WALK,
V_MARCH, V_PUFF. `setCheck`: the speech clips (`show_plan`, `preach`) on the platform (y 0.055): 0 proxy points inside
the set. `BB_FRESH OK` (anim exports newer than the model files). Contact sheet: `assets/babel/anim/contact_sheet.png`.

## Staging notes for the lead

- No pair clip: keep every two actors ≥ 0.12 apart (the muddle ring is 0.13-0.16).
- `show_plan` shows `boss/plan` at 0.33 s (story.py does).
- `fall_down` (1.4 s) ends seated; S08 then plays `sit_look_up` from 1.6 s and S09 snaps him seated to TOWER_FOOT.
- `boss_kneel` / `brick_kneel_pray` are loops that start kneeling (snap on the S12 cut, as written).
- The S01 arrival walks end long before the next act (the director idles them): fine, no glide.
