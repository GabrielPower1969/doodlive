# Zacchaeus — animation

Built by `python3 pipeline/zc_animate.py all` (runs `ls_animate.py` with patches; the new clips are in zc_animate.py).
46 actions, `assets/zacchaeus/anim/{jesus,zacchaeus,seller1,seller2}.glb` + `clips.json`; VERIFY sample errors
≤ 7e-6; FRESH OK; `contact_sheet.png`. Climb frame sheets for the owner: `anim/climb_side.png` (street side),
`anim/climb_phone.png` (the phone's side of the page), `anim/climb_down.png`.

## The climb (the hero)

`climb_up` (186 f, 6.2 s): skid stop with windmilling arms (heels dig in) → a look up the tree and a hand rub → crouch,
arms swing back → a hop, both hands catch the top of the fork → legs scrabbling against the trunk, feet slipping
down (two kicks per 11 frames, body wriggling, jaw clenched) → a pull-up with a wobble, right knee onto the fork,
the left leg kicking then following → standing on the fork, hands up on the two limbs, balancing → turning round and
hoisting onto the branch with a leg swing → a hand-over-hand shimmy along the branch (three scoots) → a near-slip:
he rolls 30° off to his right, clutches the branch, the left leg flails up, the branch bounces (damped 0.007) → he
rights himself and settles astride at the seat.

`climb_down` (96 f, 3.2 s): bouncing with excitement and looking down at Jesus → turns to face the street, slides
off and hangs by his hands (a bicycle kick) → lets go with his arms flung up → squash-bounce landing and a little
hop → dusts off his robe → turns to Jesus with a beam, ending in the idle start pose.

Hand / foot targets are the set's own points (fork top, trunk front, limbs, branch top along its path) converted into
the root's space every frame (`b2r`), so the hands stay on the bark while the body moves. The hand-offs to the
timeline were measured in world space: climb_up f186 vs peek f0 and climb_down f96 vs idle f0 agree within 1 mm.

## Staging notes for the lead

- climb_up is played without `to` (face `tree` at TREE_FOOT); peek follows with `to=TREE_BRANCH, y=BRANCH_Y,
  face=viewer, snap=True, blend=0`. climb_down likewise, then `idle` with `to=LAND, y=0, face=jesus, snap=True,
  blend=0` (story.py does this).
- Branch clips have meshMinY −0.085 (the legs hang below the branch top = the base): expected, not a floor dip.
- `run` (natural speed 0.34) reaches TREE_FOOT from HOP_Z1 in 0.8 s at rate 0.89.
- The kit's foot fix measures in armature space, so every clip with a vertical root offset sets `nofootfix`.

## Checks worth knowing

maxStep (largest per-frame bone-tail step) per new clip: climb_up 0.080 (windmill fingers, f8), climb_down 0.060,
think 0.048, peek 0.026; the sellers' reused shock / refuse 0.05-0.07 at the start (as in The King Who Serves).
