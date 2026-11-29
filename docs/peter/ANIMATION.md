# Peter and Jesus — animation (Animation role)

`python3 pipeline/pe_animate.py all` (patched run of `pipeline/ls_animate.py`): 38 actions, all reused unchanged from
Real Miracles / The King Who Serves (CONTRACT §4). Build, verify (sample error ≤ 8e-6, UV0 in the unit square, no
missing actions), contact sheet `assets/peter/anim/contact_sheet.png`, freshness OK (anim newer than models).
Timeline: every (actor, clip) the timeline plays exists (`timelineMissing` empty).

## Staging notes for the lead

- No new acting was made. Moments without a matching clip are approximated: walking on the water = `walk` at base
  y 0.012; sinking = a 0.015 walk while the base eases to −0.075, then `roof_shock` (hands on head, flailing);
  Jesus catching him = `command_rise` (palms lifting) 0.095 in front of him (no hand contact); the three questions =
  `talk` / `command_rise`; Peter's tears = seated `ashamed` on the brazier stone; "go away from me" = `kneel_serve`
  (kneels, hands low toward Jesus' feet; its towel / jug props stay hidden).
- Seated clips (`sit_bench`, `refuse`, `ashamed`) need the stone seat: only at C_PETER (S09-S10).
- S11 Peter "jumps in": a cut to P_WADE (half sunk) with a splash, then a walk ashore while his base eases up.
- Ride / supper kneel pair checks of ls_animate.py are disabled (no donkey, no kneel pair).
- Not checked: two-person intersections (the only close pair is Jesus / Peter at 0.095-0.11 in S07 and S12; probe
  with `PE_PROBE=... python3 pipeline/pe_animate.py probe` before the device run).
