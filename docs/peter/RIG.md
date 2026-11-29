# Peter and Jesus — rigs (Characters role)

Built by `python3 pipeline/pe_characters.py all` (patched run of `pipeline/ls_characters.py`; see its docstring).

## Measured (verify, 2026-11-30)

| Char | Bones match | Parents | Tris | Max influences | Height top | Error | Min y |
|---|---|---|---|---|---|---|---|
| jesus | yes | OK | 25,000 | 4 | 0.3553 | −1.31 % | 0.0002 |
| peter | yes | OK | 24,560 | 4 | 0.381 | +0.26 % | 0.0002 |
| andrew | yes | OK | 17,860 | 4 | 0.3682 | −0.49 % | 0.0002 |
| john | yes | OK | 17,168 | 4 | 0.3325 | +0.76 % | 0.0002 |

No animations in the model GLBs. Sheet: `print/peter-A4.png` checks PASS (no slivers, 62 / 62 anchors).

## Bones and props

Bones = The King Who Serves lists (`docs/lastsupper/RIG.md`). Props, all hidden by default in this pack:
jesus `towel` (hips), `basin` (root), `bread` (handL; shown in S11 "Come and have breakfast"), `cup` (handR);
peter `palm` (handR; **not printed** here, `PROPS.peter.palm = False`), `towel` (chest), `jug` (handR), `bucket` (bone
only). Hidden props sample printed regions (fallbacks of `PROP_ANCHORS`: jesus.belt / jesus.tunic / peter.tunic /
peter.vest, since this set has no cloth / clay regions).

## Faces

Copied from Real Miracles / drawn with The King Who Serves' patched drawing code into `docs/peter/design/faces/`
(28 PNG + overview). Clip → face: `assets/peter/faces.json`. Choices that differ from the source packs:
jesus `command_rise` → gentle (here He lifts Peter, not a command); peter `sit_bench` / `ashamed` / `kneel_serve` →
sheepish; peter `argue` / `refuse` / `steer_hard` / `cower` → shock; disciples `argue` → amazed (John's "ghost!").

## Previews

`assets/peter/model/preview_jesus.png`, `preview_peter.png`, `preview_extras.png`, `preview_all.png`,
`preview_uvcheck.png`, `preview_pose.png` (`preview_ride.png` is the ls fit-test sheet; only its props rows apply).
