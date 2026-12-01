# The First Christmas (`nativity`) — pack plan

Brief (owner, 2026-12-01): a Christmas story pack "made the David way", unattended overnight, Gate 1 and Gate 2 decided
by the lead (recorded with reasons in the owner's Hours progress page, to be countersigned in the morning).

## What is new in this pack

- **First story-engine pack on David's body.** `pipeline/nt_characters.py` / `nt_animate.py` run D&G's
  `dg_build.py` / `dg_animate.py` in their own namespace with asserted literal patches (the zc_characters.py method):
  no story-kit tube robes. A second pack can do the same (or the machinery can move into the kit once a second pack
  needs it — docs/STORY-KIT.md rule).
- **Whole-page ground inside the pack's set** (`pipeline/nt_stable.py`): the story engine has no DGGround layer, so the
  set's own `ground` mesh covers the full A4 page; no engine change.
- **Reused actor from another pack**: Gabriel (pack #0) with a scaled GLB and a fixed paint texture.
- **A lying actor**: the baby's rest pose lies along x so the sheet shows a lying baby; clips recline him.

## Stages

| Stage | State |
|---|---|
| 1 Story, lines, contract | done 2026-12-02 (12 shots, 35 lines) |
| Gate 1 | decided by the lead overnight (owner to countersign) |
| 2 Look | characters built and previewed; set by the Set role |
| Gate 2 | decided by the lead overnight (owner to countersign) |
| 3-5 | characters, animation (29 clips + gabriel's 16), voices zh/en, music, set, sheet |
| 6 Integration | manifest, merge, pack, check |
| 7 Device | APK, A53, demo recording |

## Risks / open points

- Voices: nobody has listened yet (VOICE.md "listen first").
- Kneeling robes rest on the shins (shin weights); a robe may still clip the ground by up to ~1 cm while kneeling.
- The baby is small on the sheet (head ≈ 6 mm): colourable as one swaddle region + hair; the face is a decal.
- The wise men visit a house later (Mt 2:11); the play shows one wise man at the same manger (STORY.md).
