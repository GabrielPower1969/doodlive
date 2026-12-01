# Job and the Whirlwind — animation

Script: `pipeline/jb_animate.py` runs `pipeline/nt_animate.py` (which runs `pipeline/dg_animate.py`) in its own
namespace with asserted in-memory patches (Nativity's clip registrations removed): David & Goliath's channels,
two-bone IK legs with heel / ball / toe contact, the gait, one key per frame. `python3 pipeline/jb_animate.py build`
→ `assets/job/anim/<cast>.glb`, `anim/clips.json` (~15 s); `probe` → key-pose renders in `$JB_WORK/anim/probe/`
(`JB_PROBE_BLANKET=1` shows Job's blanket). Contact sheet: `assets/job/anim/contact_sheet.png`.

| Actor | Clips (L = loop, H = one-shot that holds its last frame) |
|---|---|
| job | idle L, walk L, talk L, wave L, cheer L, kneel L, pray L (kneeling, hands lifted), sit L, scratch L (seated self-hug, both hands scratching), sit_talk L, sit_look_up L, stand_up (60 f, sit → idle), praise L, worried L, amazed L (120 f, turning to look round) |
| eliphaz | idle L, walk L, sit L, duck H, peek L, plead L, cheer L, shocked H, wag_finger L |
| bildad | idle L, walk L, sit L, duck H, peek L, plead L, cheer L, arms_crossed L ("Hmph" bounce every 2 s) |
| zophar | idle L, walk L, sit L, duck H, peek L, plead L, cheer L, rant L |

40 clips, every clip story.py uses exists (checked against timeline.json). Walk = David's gait (stride 0.06 × k;
`naturalSpeed` in clips.json: job 0.1345, eliphaz 0.1448, bildad 0.1164, zophar 0.1293). Loop seams 0.
Eliphaz's `beard1` swings a little behind his head in every clip (more in wag_finger / shocked).

- **sit** (all four) = cross-legged on the ground, hips 0.036 × k above the base, ankles crossed in front, knees out;
  Job does it on the ash heap (the timeline gives him base y 0.02). The long robes follow thighs and shins: the back
  of the robe sinks up to 0.046 below the base (clips.json `checks.meshMinY`), i.e. under the opaque ground / into
  the heap; nothing pokes up. Zophar −0.011, kneels −0.005 … −0.008, standing clips ≥ −0.0014.
- **duck** crouches in 10 frames and holds (hands over the head); **peek** is the crouch with one hand sliding down to
  peek and back (72 f). **plead**, **kneel**, **pray** start in their kneeling pose (the director's 0.25 s cross-fade
  is the "kneel down"; no separate kneel-down clip, as Nativity). **shocked** steps back and holds.
- Staging note: `stand_up` ends in Job's idle standing on the heap (base 0.02); the next act snaps him to JOB_KNEEL
  at y 0.
