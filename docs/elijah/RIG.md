# Elijah and the Fire from Heaven — rigs (for Animation)

Built by `pipeline/el_characters.py` (runs `bb_characters.py` with patched ids + `pipeline/el_costumes.py`).
Each rig is the Babel rig of the same body, so Babel's clips of that body play unchanged:

| Actor | Babel body | Height (measured) | Tris / budget | Cloth / prop bones | Faces |
|---|---|---|---|---|---|
| ahab | boss | 0.379 | 19532 / 25000 | cloak1 | angry (default), shout, shock, look_up, blind, pray, see, kind, talk, laugh, chew, whisper |
| elijah | strong | 0.390 | 19252 / 25000 | cloak1 (Babel strong had mantle1) | happy, talk, laugh, kind (default), pray, amazed |
| farmer | brick | 0.3283 | 19388 / 25000 | jug (handR, hidden) | gentle (default), talk, look_up, fright, gulp, brave, joy, whisper |
| baal1 | lanky | 0.4391 with the cone hat (contract 0.41, +7 %) | 17576 / 18000 | — | happy, talk, amazed, shock, puff, sleepy, asleep, puzzled |
| baal2 | stocky | 0.3047 | 17502 / 18000 | — | as baal1 |

verify (2026-11-30): bones match, parents OK, UV order OK, minY 0.0002 for all five. `posetest` fails: its fit views
are Babel/Saul-specific (basket, ropes, plan); not run for this pack yet.

Notes for Animation: Elijah's cloak bone is `cloak1` (not `mantle1`), so Babel strong's clips need the cloth spring
re-pointed. baal1's hat makes him 7 %
taller than the contract: check the camera framing in S05.
