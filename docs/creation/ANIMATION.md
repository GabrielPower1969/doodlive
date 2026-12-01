# In the Beginning (`creation`) — animation

`python3 pipeline/cr_animate.py build` (actions + `assets/creation/anim/{adam,eve}.glb` + `anim/clips.json`),
`python3 pipeline/cr_animate.py probe` (`$CR_WORK/anim/probe.png`, key poses of every clip). It runs `nt_animate.py`
(which runs D&G's `dg_animate.py`) with asserted in-memory patches, like `jb_animate.py`; nothing shared edited.
30 fps; clip names `<cast>_<clip>`; translations scale with k (rig.H / 0.30).

| Actor | Clip | Frames | Loop | Notes |
|---|---|---|---|---|
| adam, eve | idle | 60 | yes | breathing, weight shift, looks around (nt) |
| adam, eve | walk | 24 | yes | David's walk, stride 0.06 k; `naturalSpeed` in clips.json |
| adam, eve | talk | 36 | yes | open-hand beat (nt) |
| adam, eve | cheer | 30 | yes | both arms up, little bounces (nt) |
| adam, eve | wave | 30 | yes | waves to the viewer (nt `wave_hi`) |
| adam, eve | amazed | 120 | yes | standing in wonder, turning slowly to look round (jb) |
| adam | sleep | 90 | yes | asleep, sitting cross-legged on the grass (base y 0), back rounded, head drooped |
| adam | wake | 75 | no | from `sleep`: lifts the head, stands up, arms opening a little; ends in the idle pose |
| adam | point | 40 | no | points ahead with the right hand at what he faces (face = the animal), little bounce; holds |
| adam | sit | 90 | yes | resting cross-legged on the grass, hands on the knees (day seven) |
| eve | sit | 90 | yes | resting: kneeling, sitting back on her heels, hands in her lap (day seven) |

Faces per clip: `design.json` `faceDecals.<ch>.clipExpression` (sleep -> sleep, wake -> wow, amazed -> wonder,
point / cheer -> joy, Eve's sit -> love).

## Deviations

1. Eve's `sit` kneels instead of sitting cross-legged: in a long dress the cross-legged pose sank the skirt into the
   ground (Job pack risk); kneeling has the shins carry the skirt (nt's `skirt_fn` shin weights).
2. `point` is a one-shot that holds; S09 plays it three times with a new `face` each (lions, horse, hippo).
