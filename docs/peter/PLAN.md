# Peter and Jesus — pack plan (this pack's index)

Shared instructions: `docs/pack-plans/00-INDEX.md`. This page holds only what is specific to this pack.

Ids: story `peter` · prefix `pe` · env `PE_` · set `shore` · line ids `pe_01…pe_44` · 13 shots.

## How this pack was made (2026-11-30, one overnight run, owner asleep)

The owner waived Gate 1 and Gate 2 for this night ("能做多少做多少"); every decision below was taken without him and is
written down here for him to overrule. Process notes belong in Hours, not here.

Everything is reuse: Jesus / Peter (Real Miracles), Andrew / John (The King Who Serves), the Galilee page, all 38
clips, the music build machinery. Each `pe_*` script runs the source pack's script in its own namespace with asserted
literal patches (the method ls_characters.py already uses on mi_characters.py), so no kit file and no other pack's
file is edited, and a change upstream reaches this pack on the next run.

## State

| Stage | State |
|---|---|
| 1 Plan | done: STORY.md, storyboard/story.py, DESIGN.md, CONTRACT.md, manifest (with registry for the lead) |
| Gates 1-2 | waived by the owner for this run; owner review still owed |
| 3 Characters / Set + sheet | done: RIG.md, SET.md, sheet PASS, title band distinct, A4 PDFs |
| 4 Animation / FX | done: ANIMATION.md (38 reused clips), FX.md (aliases only) |
| 4 Voice | zh 44/44 done, timeline re-timed (249.2 s); en queued by the lead (VOICE.md) |
| 5 Music | 13 cues + 9 SFX + preview_mix (zh), rendered on the zh timing; re-render after en |
| 6 Integration | prepared: pack.json, faces.json, cover.png; registry not merged (lead) |
| 7 Device | not started (lead, after asking the owner) |

## Decisions taken tonight (for the owner)

- **Beats**: the call by the lake (Luke 5), walking on the water (Matt 14), "You are the Christ" (Matt 16), the denial
  and the rooster (Luke 22), breakfast and "Do you love Me?" (John 21). Not repeated: Miracles' storm, lastsupper's
  supper, risen's Easter beats (STORY.md table).
- **Peter's promise + the rooster warning** are said at the rock (S08), not at the supper (that scene belongs to
  The King Who Serves); verse refs keep Luke 22:33-34.
- **The courtyard is Peter's own yard by night** (one page, five places); the narrator names the high priest's
  courtyard. The girl is heard; the two figures at the fire are set props.
- **Peter does not walk out to weep**: he stays seated by the fire (there is no standing crying clip); line pe_33 says
  "Peter was so sorry, and he cried and cried" (Luke 22:62 paraphrase without "went out").
- **No new clips, no new faces** (time): see ANIMATION.md staging notes and DESIGN.md §1.
- **Cover** (`assets/peter/cover.png`) is a Blender render of S12 (Jesus with His hand on laughing Peter, the boat
  behind), not a device frame: no phone was allowed tonight. Replace it from the first demo (stage 7.5).
- **Shelf**: registry order 14, library `after: risen`. Check against babel before merging.

## First cuts if the voiced play runs long

`pe_37` (153 fish), `pe_22` (Andrew's answer), `pe_04` (crowd narration).

## Integration (lead)

```
python3 tools/story/merge_packs.py          # manifest -> stories.json, library.json, strings.json, DGFxEffects.cs aliases
python3 tools/make_fonts.py
python3 tools/story/pack.py peter
python3 tools/make_sheet_signatures.py
python3 tools/story/check.py peter          # expect 0 FAIL once merged and voiced
python3 tools/story/make_covers.py peter    # only after a demo exists; until then keep assets/peter/cover.png
```
