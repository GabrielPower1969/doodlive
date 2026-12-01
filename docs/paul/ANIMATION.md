# Paul and the Big Storm — animation

Script: `pipeline/pl_animate.py`. It runs `pipeline/nt_animate.py` (The First Christmas, which runs
`pipeline/dg_animate.py`) in its own namespace with asserted in-memory patches; neither file is edited. Reused from
there: D&G's channels, two-bone IK legs with heel / ball / toe contact, the gait, one key per frame, and nt's clips
idle, walk, talk, point, wave, cheer, kneel, seated, surprised. New here: the clips below. Needs
`pipeline/pl_characters.py build` and `extras` first (the elder's rig is appended from the extras blend).

```
python3 pipeline/pl_animate.py build     # assets/paul/anim/<cast>.glb + anim/clips.json (+ gabriel's 16 clips)
python3 pipeline/pl_animate.py probe     # $PL_WORK/anim/probe/*.png (NT_PROBE_CLIPS / _DIST / _YAW, PL_PROBE_FRAMES)
```
`assets/paul/anim/contact_sheet.png`: the middle frame of every clip (workbench).

| Actor | Clips (L = loop; one-shots hold their last frame) |
|---|---|
| paul | idle L, walk L, talk L, cheer L, wave L, hold_on L, wade L, pray L (kneeling, hands folded), warn (right hand up, palm out), encourage L (arms open, palms up), give_thanks (raises the loaf high, then breaks it at the chest; 96 f), gather (bends, right hand to the ground at f 24 = +0.8 s, stands with the bundle at the chest), feed_fire (bends, drops the sticks at f 24), shake_off (left hand flung out and down at f 12), lay_hands L (kneeling, both hands forward and down, head bowed) |
| julius | idle L, walk L, talk L, cheer L, point, hold_on L, wade L, think L (hand on chin, arm across the belly), command (right arm sweeps out, palm down) |
| skipper | idle L, walk L, talk L (forearm kept off the belly), cheer L, wave L, point, hold_on L (wider grip round the belly), wade L, laugh_boast L (leans back, pats the belly, fist on hip), steer L (both fists on the tiller at his right, pushing it), throw (grabs low, lifts, throws over the rail; hands open at f 34), surprised, eat L (sits on the deck, hips 0.04 above the base, munching) |
| publius | idle L, walk L, talk L, cheer L, wave L, welcome L (arms open, palms up, beckoning), gasp (hands to the cheeks, a step back), amazed L (leans in) |
| elder | idle L, wave L, lie_sick L, sit_up (60 f) |
| gabriel | pack #0's 16 clips, unchanged (merged into clips.json) |

- **Travel clips**: walk (stride 0.060 k, 24 f, duty 0.58) and wade (stride 0.046 k, 30 f, duty 0.55, high steps,
  arms out) carry `naturalSpeed` in clips.json (walk 0.13, wade 0.08-0.09 art units / s). `hold_on` is in place,
  feet planted (`inPlace: true`).
- **The elder in bed** (actor on ELDER_BED at y = BED_Y 0.05, `face="viewer"`): the body faces +x (root yaw 90), the
  legs lie along the bed toward +x, the hips rest on the mattress at the mark; lying = the upper body leaned back flat
  (head toward −x, toward Paul) with the face turned to the viewer; `sit_up` pivots the upper body up about the hips,
  turns him to the viewer and lifts his left hand. Both keep yaw 0: story.py's sit_up now uses `face="viewer"` (with
  `face="paul"` the director would turn the bed-long body across the bed). The body spans ±0.15 along x on the 0.30
  bed; parts below the mattress top (≤ 0.03 while sitting up) are inside the bed.
- **Props** ride their bones (bread / sticks in the right hand, the viper on the left wrist); the timeline shows and
  hides them. Julius's `cloak1` sways a little in walk / wade / hold_on.
- **Checks** (clips.json `checks`): loop seams 0 in every loop; lowest mesh point ≥ −0.004 for standing / kneeling
  clips (kneeling robes touch the deck); planted-toe drift ≤ 0.004 outside the travel clips (stepping feet lift).
- **Staging notes for the lead**: pray / lay_hands / eat start in their pose (the director's cross-fade is the "kneel
  down" / "sit down"); give_thanks, gather, feed_fire, shake_off, warn, command, gasp, surprised, throw hold their last
  frame, so follow them with idle / talk.
