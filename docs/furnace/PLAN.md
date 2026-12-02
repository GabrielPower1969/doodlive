# Three Friends in the Fire (`furnace`) — pack plan and decisions

Built unattended on 2026-12-02 (09:23–11:15 NZDT) the David way, on the Nativity pack's machinery with this morning's
detail pass: `pipeline/fu_characters.py` / `fu_animate.py` run `nt_characters.py` / `nt_animate.py` (which run D&G's
`dg_build.py` / `dg_animate.py`) with asserted in-memory patches; `pipeline/fu_dura.py` carries `nt_stable.py`'s
machinery (whole-page ground + tufts). Nothing shared edited by hand; shared files only via `merge_packs.py` under
`/tmp/doodlive-merge.lock`.

## Stages

| Stage | State |
|---|---|
| 1 Story, lines, contract | done: 11 shots, 30 lines (STORY.md, storyboard/story.py, CONTRACT.md) |
| 2 Look | done: 4 printed characters + the angel, faces, set `dura`, sheet PASS, look audit clean (`docs/furnace/design/audit_strip.jpg`) |
| 3-4 | characters (4 GLBs ≤ 34k tris), animation (44 clips + gabriel's 16), set (verify PASS, 2 looping clips) |
| 5 Voice / music | done: local Qwen3-TTS zh + en (60 clips), timeline re-timed (211 s, longest of zh / en; zh play 192 s); 11 cues + 7 SFX, preview mix (voice over bed median 12.5 dB) |
| 6 Integration | done: manifest merged (registry order 22, library after `daniel`), pack.json, cover rendered to assets/furnace/cover.png, `check.py furnace` 12 checks 0 FAIL 0 WARN |
| 7 Device | lead: APK, phone, demo recording |

## Rebuild order

`python3 pipeline/fu_characters.py design faces build build gabriel` →
`blender -b --factory-startup --python-exit-code 1 --python pipeline/fu_dura.py -- all` →
`python3 tools/story/sheet_furnace.py` → `python3 pipeline/fu_characters.py build` (anchors off the printed lines; run
until the flat-part report is stable) → `python3 tools/story/sheet_furnace.py` → `python3 pipeline/fu_animate.py build`
→ voices `python3 tools/story/voice_furnace.py gen` (under the TTS locks) → `python3 tools/story/build_timeline.py
furnace` → `python3 tools/story/music_furnace.py` → cover (make_covers' `rendered()`; see the report).
Checks: `sheet_furnace.py signature` (title band NCC 0.33 < 0.6), the look audit (tools/audit/README.md),
`python3 tools/story/check.py furnace`.

## Decisions (each with its reason)

### Gate 1 — script (decided by the pack author; the owner reviews at the demo)

1. **11 shots, 30 lines** (brief: 10–12 / 28–35). One shot per beat of Daniel 3 a child can follow; no beat for the
   officials' accusation beyond one narrator line (3:8-12), because "someone ran to tell the king" is enough at 4–10.
2. **No soldiers at all, and 3:22 left out** (brief). The friends walk calmly in at the open door while the narrator
   says they were tied up and put into the furnace: the child sees courage, not violence.
3. **Ropes said, not shown.** "Unbound" is carried by the king's own words (3:24-25 "three men tied up … four men
   walking around"); modelling ropes that vanish would cost a prop bone per actor for one beat.
4. **The king's anger is comic** (a tomato-red face, `anger_steam`, a foot stamp) and he ends humble and kind (3:28-30),
   so the villain is never frightening and the ending is warm.
5. **"Even if He does not" (3:18) gets its own line and the music's biggest moment** (fu_13, horns + choir): it is the
   heart of the story for children (faith that is not a bargain).
6. **The fourth man = God's angel, silent.** 3:28 names him; the narrator says it plainly (fu_20) so no child wonders
   who the stranger is. He reuses pack #0's archangel exactly as `nativity` does (rescaled 0.645, fixed paint), smiles
   and vanishes when the friends walk out.
7. **No herald; the king reads his own order** (fu_04): the cast budget goes to the three friends' distinct looks, and
   a king proclaiming is funnier and clearer than a fifth printed person.
8. **The bowing crowd is a set prop**, six people kneeling and bowing low (hidden until S02; posed David bodies since
   2026-12-02, the first lumps read as pots on the phone, LESSONS L64), so
   "everybody bowed" is seen without more printed characters; they are not mocked by anyone.
9. **Closing line from Isaiah 43:2** ("when you walk through the fire, you will not be burned"), marked with its verse,
   spoken by Shadrach to the child: it ties the story to the child's own hard times. Everything else is Daniel 3.
10. Names follow 和合本 (尼布甲尼撒、沙得拉、米煞、亚伯尼歌); `sayMap` reads 米煞 as 米霎 (shà) so the TTS does not say
    shā; English names are respelled for the TTS (Shad-rack, Mee-shack, Ah-bed-nee-go).

### Gate 2 — look

11. **Three colours and three headwears** (blue + red headband + knee tunic / green + cream headcloth + long robe /
    purple + yellow cap + sash): a child can name each friend from any angle, also from the back (look audit).
12. **The king = red robe + blue open over-robe + gold crown with points + long square black beard**, broader (k 1.08)
    than the friends: unmistakably the king, rich but cartoon-friendly.
13. **Shadrach's headband was widened twice** (half width 0.0032 → 0.0068 David units) until it has its own clean
    texel on the print (flat-part depth 10 ≥ 9 px): narrower, it fell back to the tunic and printed as a 2 px sliver.
14. **The king's robe is a flat part** (one clean texel): it shows only as narrow strips beside the mantle, and the
    first audit showed dark dashes there from the mantle's printed edge (L55).
15. **The furnace is open toward the viewer** (tall back wall + chimney, side walls stepping down, two front pillars)
    instead of a closed kiln, so the four men inside are visible from every camera of S06–S09; its wall tops take one
    clean brick texel (in the oblique drawing they were all-outline slivers that the eraser turned white).
16. **The statue stays at the back left, top 0.54** (PITFALLS S2: tall things at the back), inside the wide orbit.
17. **Dry plain, not meadow**: `tufts` puts mostly dry tufts (the plain's tuft texel), a few green ones (palm leaf),
    stones, and a few red / gold flowers over the sand; denser along the road edges.
18. **Cover**: rendered offline (render_cover.py) from S07, the three friends unhurt among the flames with the king at
    the door. The angel is left out of the cover: render_cover paints every actor from the page texture, and the angel
    is a fixed-paint actor.

### Production

19. Voices: zh king = Daniel's / Esther's king (stock Qwen `uncle_fu`, stable); en king = stock Qwen `ryan` (the
    VoiceDesign king came out far above its pitch window on every line and was re-voiced); the three friends are
    new Qwen VoiceDesign roles with separate pitch windows; narrator = the shared storyteller; 1–2 takes per line to fit
    the deadline on a shared 16 GB Mac (one TTS process on the machine, both lock dirs held).
20. FX: existing ids only (`kiln_fire` from the Babel pack, `dawn_glow` from Daniel's); no C#.

## Risks / open points

- Not seen on a phone: flame and blaze loops in the app, the crowd prop's texels, gabriel inside the furnace (his
  wings may clip the back wall at IN_GA (0.26, −0.88)).
- `pipeline/jb_animate.py` no longer runs against today's `nt_animate.py` (its `'DG = os.path.join(ROOT,
  "assets/nativity")'` patch anchor is gone); not this pack's file, reported to the lead.

## Remodel after the three-views (2026-12-02, 10:17–10:39)

Owner's new process: research costume / make-up / props / eyes → three-view drawings → model. Research and drawings by
the lead: `design/turnaround/NOTES.md`, `king.png`, `friends.png`. Result side by side:
`design/turnaround/compare.jpg` (drawing front / side / back | our model, line-erased demo colouring, front / 90° /
back); look audit `design/audit_strip.jpg` (clean); sheet PASS, title NCC 0.33; king 39.6k triangles (cap 40k).

What changed:
- **King**: the spiked crown became a tall cream conical cap with a wide gold base band and three thin gold bands, two
  cream ribbons down the back (Nabonidus stele); short sleeves with a gold fringe; a royal-blue shawl wrapped
  diagonally (high at his left shoulder, low at his right hip, front and back) with smooth gold trims on both edges
  and a gold fringe below; a wide gold belt; gold arm cuffs; a gold fringed hem; a beard with curled rows; a gold ringed
  staff in his right fist on bone `staff` (nt's shepherd mechanism, extended to the king by asserted patches: fist,
  bone, bake keeps it upright in the fist with its foot on the ground). His gestures now use the LEFT hand (point,
  wave, call by mirroring; proud, angry, shocked, praise, talk keep the staff arm), so the staff never leaves his hand.
- **Shadrach**: David's curls (black), red headband with two tails at the back, ankle-length sky-blue tunic with short
  sleeves and a cream fringed hem, cream sash with one hanging end.
- **Meshach**: green tunic with long wide sleeves, cream headcloth, a thicker twisted brown cord, brown leather belt.
- **Abednego**: soft round yellow cap with a small rolled brim, purple ankle-length tunic with short sleeves, red sash
  with two long hanging tails.
- **Eyes**: larger dark-brown irises (r 46 px of 512), two catch-lights, bolder brows (22–32 px); L59 kept.
- Regions: meshach `robe` → `tunic`; king `mantle` → `shawl`, + `cap`; shadrach `belt` → `sash`.

Differences from the drawings (and why):
1. No fringe teeth on the sash ends: four thin strips print as one ink knot that the line eraser keeps as a dark
   fill (L54); the tunic faces round a hanging sash end take the tunic's clean texel for the same reason.
2. Abednego's two sash tails hang apart, not side by side (the narrow gap between them printed as ink).
3. The king's hair is David's short curls under the cap, not shoulder-length; his beard is shorter and its curled rows
   are a gentle relief, not separate curls (triangle cap 40k; the beard is already 6.5k).
4. The cap's lower part is one wide gold band (the drawing has a gold band under a cream fitted part): the cream band
   there sat on the printed outline and came out with dark dashes (L61).
5. Sandals are dark (the hair texel), not brown leather: a sandals region of its own is too small to colour on the
   print; flat parts take one clean texel of a region the child does colour.
6. Arms in the drawings hang relaxed; our rest pose is David's (arms 45° down) — the clips pose them.
7. The shawl's diagonal is a straight band (x-only rule) rather than a draped cloth; the robe under it is culled.

