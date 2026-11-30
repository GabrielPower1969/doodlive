# Zacchaeus — pack plan (this pack's index)

Shared instructions: `docs/pack-plans/00-INDEX.md`. This page holds only what is specific to this pack.

Ids: story `zacchaeus` · prefix `zc` · env `ZC_` · set `jericho` · line ids `zc_01…zc_31` · 12 shots.

## How this pack was made (2026-11-30)

08:00-09:30: script, voices, music and a look draft (Gabriel asked for two hours of new stories, "仍旧高标准，精细化").
After 09:30 Gabriel decided "先做完撒该 - 这个爬树动作要fancy": the printed Zacchaeus, the Jericho set with the hero
tree, the sheet, all the animation with the climb as the hero, through stage 6. Process notes belong in Hours.

## State (2026-11-30, after Gabriel's "先做完撒该 - 这个爬树动作要fancy")

| Stage | State |
|---|---|
| 1 Plan | done: STORY.md, storyboard/story.py (12 shots, 31 lines), DESIGN.md, CONTRACT.md |
| Gates 1-2 | waived by the owner; his review of the script and the look is still owed |
| Text | zh + en in story.py; yue, fr, de, ja, es, ar, pt in `tools/i18n/staging/*.json` and `assets/zacchaeus/i18n.json` |
| 3 Characters | done: printed Zacchaeus (`build_zacchaeus`), seven faces, verify OK (RIG.md) |
| 3 Set + sheet | done: `zc_jericho.py` on the stage kit machinery, VERIFY PASS, CLEARANCE OK; SHEET PASS; PDFs in print/ and StreamingAssets (SET.md) |
| 4 Animation | done: `zc_animate.py`, the fancy climb up and down + 14 more new clips (ANIMATION.md) |
| 4 Voice | done: zh, en (Qwen), yue (Edge); 190.3 s (VOICE.md) |
| 5 Music | done: 12 cues, 6 SFX, preview mix (MUSIC.md) |
| 6 Integration | prepared: manifest `registry` (order 16) + `library` (after babel), faces.json, pack.json (stand-in registry); the lead runs merge_packs.py, make_fonts.py, make_sheet_signatures.py, check.py |
| 7 Device | not started (lead) |

## Decisions taken in this run (for the owner to overrule)

- **Subject**: Luke 19:1-10 only. 12 beats (STORY.md table). The counting rhyme (zc_02 → zc_26) carries the change
  of heart; the grumpy farmer's turn (zc_06 → zc_27) answers "nobody wants to be his friend".
- **Cast**: Jesus (existing design), Zacchaeus (new, printed, shortest adult in the library), two neighbours on the
  existing seller bodies (fixed paint, re-costumed as a baker and a farmer). No disciples on screen (the story is about
  Zacchaeus and Jesus; the crowd is sound).
- **Sheet**: Zacchaeus left, Jesus centre, the sycamore-fig tree right (printed): the child colours the tree he climbs.
- **Length**: 31 lines, 3:10 with the real voices (longest language per line). The climb / give-back clips will add
  a few seconds; if the owner wants 3:30+, add beats, not padding.
- **Shelf**: registry order 16, library `after: babel`.
- **Cast ids**: the baker and the farmer are the seller rigs `seller1` / `seller2` (subtitle names come from
  `dg_zacchaeus_seller1` / `_seller2`); seller2 is re-coloured olive so he never reads as a second Zacchaeus.
- **The tree is higher than first planned**: fork 0.19 (his shoulders), seat 0.365 (above Jesus's head) so the climb is
  a real climb and Jesus really looks up.

## Next (lead / owner)

1. Integration: `python3 tools/story/merge_packs.py`, `python3 tools/make_fonts.py`, `python3 tools/story/pack.py zacchaeus`,
   `python3 tools/make_sheet_signatures.py`, `python3 tools/story/check.py zacchaeus`.
2. Device: APK, scan the sheet, record the demo; replace the cover from the demo.
3. Owner: the climb (`assets/zacchaeus/anim/climb_*.png`, contact sheet), the faces, the script.
