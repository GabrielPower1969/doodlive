# Furnace: reference research and three-views (2026-12-02, lead)

Owner's instruction (10:12): eyes, costume/make-up/props → research online → generate three-views → then model.

## Research (source grade per hours/docs/AUDIT.md; checked 2026-12-02)
- Neo-Babylonian king's dress: the Stela of Nabonidus (British Museum 90837 / 1825,0503.99) shows the king with a
  **conical headdress**, a **long fringed robe reaching the ankles**, one hand raised, the other holding a **ringed
  staff**. [B/C: World History Encyclopedia image pages 5239 / 8412 summarising the BM object; not read on
  britishmuseum.org] → the furnace king gets a tall conical cap, not a European spiked crown.
- Young Judean men at the court (Dan 1:3-7): trained to serve at the king's court; no source found on their dress
  [C, search summary] → plain ankle-length tunics with fringed hems, sashes, headbands/headcloth (D: our design).
- Eyes for stylized 3D children's animation: expression lives in eyelid shape, gaze direction and catch-lights;
  restraint ("less is more"); catch-lights should follow the light, not be glued to the iris [C: shots.net
  interview, Animation Mentor blog, Pixar Inside Out 2 rig paper via search]. → big clear whites, large dark iris,
  two catch-lights, bold brows; heads/eyes turn to whoever speaks.

## Three-views (generated with Figma AI, gpt-image-2.5-flare, file "DoodLive 角色三视图 2026-12-02")
- `king.png`: tall cream conical cap with 3 gold bands + gold brow band and two cream ribbons hanging down the back;
  black shoulder-length hair; long black beard in curled rows, moustache; red robe, SHORT sleeves with gold fringe;
  royal-blue shawl wrapped diagonally from the left shoulder around the body with gold fringe on its edges; wide
  gold belt; gold arm cuffs; ankle-length robe with gold fringed hem; brown sandals; tall gold staff with ring knobs.
- `friends.png` (rows top→bottom):
  1. Shadrach: curly black hair; red headband tied at the back with two short tails; sky-blue ankle-length tunic,
     short sleeves, fringed hem; cream sash with one fringed end hanging at the front-left.
  2. Meshach: cream headcloth to the shoulders held by a brown twisted cord; green tunic, long wide sleeves;
     brown leather belt with buckle.
  3. Abednego: brown hair; yellow rounded soft cap; purple tunic, short sleeves; red sash with two long fringed
     tails hanging at the front-left.
  All: clean-shaven, brown leather sandals, big eyes with whites, dark brown iris, 2 catch-lights, bold brows.

## What to change in the models (remodel pass)
King: replace the spiked crown with the conical cap + ribbons; short fringed sleeves; diagonal blue shawl with
fringe (front and back as in the three-view); gold belt and cuffs; beard as curled rows (locks); add the staff prop
(bone `staff` on handR, like the shepherd's). Friends: add the hanging sash ends, the headband tails, fringed hems;
Shadrach's hair curly. Keep the David body, one colour per region, flat-part pass for narrow parts (fringe = trim
region), ≤ 40k tris, the look audit, then re-run sheet → anchors → sheet, animation, cover.
