# Paul and the Big Storm (`paul`) — pack plan

Acts 27-28 for children 4-10, made "the David way" (DESIGN.md §0). Stage 1 (story, lines, contract) by the lead;
stages 2-4 (look and production: characters, set, sheet, animation) built overnight 2026-12-02. Voices, music and
Unity integration are not done yet.

## What this pack reuses

- **David's body for every person** via `pipeline/pl_characters.py` → `nt_characters.py` → `dg_build.py`, and
  `pipeline/pl_animate.py` → `nt_animate.py` → `dg_animate.py` (each runs the next in its own namespace with asserted
  literal patches; nothing upstream is edited). The paul scripts hold only the pack constants, the builders, the
  faces and the new clips. If a third pack needs the same chain, the shared parts of nt_* belong in the story kit
  (docs/STORY-KIT.md rule).
- **Whole-page ground in the set** (`pipeline/pl_malta.py` → `nt_stable.py`, same method): sea / sand / grass zones,
  each sampling one clean swatch rectangle of a set drawing.
- **Gabriel** from pack #0 (scaled GLB, fixed paint), as in The First Christmas.

## Stages

| Stage | State (2026-12-02) |
|---|---|
| 1 Story, lines, contract | done (12 shots, 38 lines, 265.6 s estimate) |
| 2 Look | characters, faces, set, sheet built; look audit (front, 3/4, back, clay after the eraser) clean: `docs/paul/design/look_audit.jpg` |
| 3-4 Production | models (4 printed + elder + gabriel), set `malta`, sheet `paul-A4` (SHEET PASS, title band NCC 0.40), 49 new clips + gabriel's 16 |
| Voices zh / en, music + SFX | not started (VOICE.md, MUSIC.md to write) |
| 6 Integration | manifest.json written without `registry` (kept as `_registry_at_integration`); merge_packs not run |
| 7 Device | not started |

## Open look questions for the owner

1. Julius's transverse crest: from the front it reads as a big red fan behind the helmet (could be taken for a halo).
   Keep, or a smaller front-to-back crest?
2. The skipper's belly: a round tunic with two proud yellow hoops (reads as a "barrel"). Keep, or flatter stripes?
3. Paul's travel cloak is a sleeveless open coat (blue panels each side of the red robe, blue back). OK as "cloak
   over both shoulders and down the back"?
4. Publius's cream tunic (#F1E6CC) is near paper-white: on a phone an uncoloured tunic and a cream one look alike.
5. The elder lies on his back in bed with his face turned to the viewer and sits up in bed (legs stay on the bed);
   story.py's sit_up now keeps `face="viewer"`.
6. Marks moved for the 0.30-long bed and the deck rail: PRAY_P (0.19, −0.63), PB_BED (0.50, −0.57), S_EAT (−0.34, −0.46)
   (story.py, CONTRACT §6.3; timeline rebuilt, still 265.6 s).

## Risks / open points

- Small regions on the sheet: hands and ears are flat skin; the set's bed frame, jars and lighthouse are < 5 mm.
- The ground swatches are small (95-152 px): the child's crayon grain is magnified ~10× over sea and sand.
- The sail is two-sided with the front drawing mirrored on its back; actors on deck do not ride `shipRock`.
- Kneeling robes touch the deck (lowest point −0.004); the elder's body dips ≤ 0.03 into the mattress while sitting up.
