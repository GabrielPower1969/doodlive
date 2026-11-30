# Elijah — animation

Built by `python3 pipeline/el_animate.py all` (runs `bb_animate.py` with patches and the el_characters.py id renames;
the new clips are in el_animate.py). 55 actions, `assets/elijah/anim/{ahab,elijah,farmer,baal1,baal2}.glb` +
`clips.json`; VERIFY sample errors <= 8e-6; FRESH OK; `contact_sheet.png` (looked at, 2026-11-30).

## New clips

- elijah: `point` (the right arm out, a jab, fist on hip), `cup_ear` (v27: hand cupped at the ear, leaning over,
  grinning), `sit_watch` (on the seat rock, chin on fist), `build` (squat, heave a stone to the chest, turn, set it
  down, wipe the brow), `pray_up` (kneeling, arms lifted, face up, eyes closed), `kneel_pray` (Babel kneel),
  `amazed_back` (from pray_up: up on his feet, an arm against the glare), `cheer` (friend cheer).
- farmer: `look_up` (shading his eyes, the jar in his hand), `shake_jar` (upside down, not a drop), `look_down`,
  `carry_jar` (walk 0.09 u/s with the jar), `pour` (lifts and tips the jar on tiptoe, `pour` 0.67 s ... `stop` 1.93 s),
  `amazed` (a jump back, hands up; from standing, not from Babel's kneel).
- baal1 / baal2: `dance` (a hopping skip 0.07 u/s, arms waving at the sky), `shout` (hands cupped, up on toes), `flop`
  (sits down hard, legs out, panting), `peek` (on tiptoe, shading the eyes), `kneel`; baal1 also `boast` and `puff`.

## Checks worth knowing

- setCheck: `elijah_sit_watch` 62 proxy points of the hair cloak (shoulder-weighted) inside `seatRock`: he sits on it and
  the cloak hangs over the back of the rock (cloak swung back 22 degrees); pray_up / amazed_back / pour clear.
- Travel: every walk and dance runs at rate 0.84-1.1 of its natural speed after the story fixes (S02 Elijah stops with
  `idle`, S05 the prophets `puff` after two laps, S08 the pour waits for the walk).
