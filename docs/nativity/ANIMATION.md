# The First Christmas — animation

Script: `pipeline/nt_animate.py` (runs `pipeline/dg_animate.py` in its own namespace with asserted in-memory patches:
David & Goliath's channels, two-bone IK legs with heel / ball / toe contact, the gait, one key per frame).
`python3 pipeline/nt_animate.py build` → `assets/nativity/anim/<cast>.glb`, `anim/clips.json` (+ gabriel's 16 clips
from pack #0); `probe` → key-pose renders in `$NT_WORK/anim/`.

| Actor | Clips (loop = L) |
|---|---|
| mary | idle L, walk L, talk L, surprised (holds), accept (holds), kneel L, kneel_talk L |
| joseph | idle L, walk L, talk L, sleep L (sitting on the bench, seat 0.075, 0.03 behind the mark), wake (60 f, ends in idle), point (holds), wave L |
| shepherd | idle L, sit L (rock seat 0.045), cower L, talk L, run L, kneel L, cheer L |
| magus | idle L, walk L, point (up at the star, holds), kneel_give L |
| baby | idle L (= sleep), sleep L, wiggle L (all reclined 55° on the hay) |

Walk / run follow David's gait (stride 0.06 × k / 0.07 × k; `naturalSpeed` in clips.json). Translations scale with k.
Props: the staff stays upright in the world and slides through the fist so its foot never sinks into the ground; the
casket hangs upright from the fist. Checks (clips.json): loop seams 0; lowest mesh point ≥ −0.012 in every clip
(sitting / kneeling robes touch the ground).

Staging notes for the lead: kneel / kneel_give / sit / sleep start in their pose (the director's 0.25 s cross-fade is
the "sit down"); there is no separate kneel-down clip.
