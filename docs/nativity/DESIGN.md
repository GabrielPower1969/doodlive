# The First Christmas — design

Palette inside `docs/DESIGN-DIRECTION.md` (Paper & Crayon). Mood: a warm, cosy night in Bethlehem — night-blue room,
gold star, warm lantern and firelight; earthy robes; Mary's blue veil. Reference viewing (Superbook S01E08) lent only
that mood; nothing of its designs, shots or lines is used (rule R6).

## 1. Characters — David's body for everyone (the David way)

Every person is `pipeline/dg_build.py`'s David: one continuous skin (head + ears, arms with palm, four fingers and a
thumb, legs with knees, calves and feet), built at David's size and scaled uniformly by k (CONTRACT §2). Clothes are new
shells on that body (`pipeline/nt_characters.py`); no kit tube robes, no ring sashes. Faces are decals (UV1) drawn in
David's decal style (`docs/nativity/design/faces/overview.png`).

| Id | Silhouette and costume | Demo colours | Faces |
|---|---|---|---|
| mary | slim; long rose dress with long sleeves, cream sash knotted at the side, a blue veil over brown hair that frames the face and falls over the shoulders, sandals | skin #ECB892, hair #6B4226, veil #4F7FC1, dress #D98A7E, sash #F2DFA6 | smile, talk, surprised, humble, love (lashes, blush) |
| joseph | a little taller and broader; mid-calf brown robe, green belt, cream headcloth with a brown band, short dark beard and moustache | robe #8C6A48, hair/beard #4A3222, headcloth #EADFC8 | kind, talk, sleep, smile, wow |
| shepherd | David's own shepherd tunic (blue-grey, knee length), a woolly sheepskin vest, ochre headcloth with a red band, short grey-brown beard, a crook staff in the right fist | tunic #6E8FA6, vest #F1E8D4, staff #9C7A52 | smile, talk, wow, joy |
| magus | rounder; ankle-length teal robe with wide gold-trimmed sleeves, gold hem band and sash, a big purple turban with a gold crown ring, long white beard, a golden casket hanging from his left fist | robe #2E7D7A, turban #7A4FA0, gold #E6B93A, beard #E9E5DC, skin #A8704C | kind, talk, wonder |
| baby | David's head on a swaddled bundle, two mitten hands at the chin, dark hair; lies along x (head left) in rest, reclined on the hay in every clip | swaddle #F5F0E2, skin #F2C6A2 | sleep, awake, coo |
| gabriel | pack #0's archangel, rescaled to 0.40, fixed paint (his own demo colouring through the app's line eraser) | gold armour, orange sash, white wings | pack #0's eight faces |

Dark hair and beards (Joseph, shepherd) are large enough on the print to survive the line eraser's 7 × 7 opening
(LESSONS L54); checked with the look audit (front, 3/4, back, clay).

## 2. Set and ground

The whole A4 page is ground (CONTRACT §6.1): grass, a sandy road, the stable's earth floor; colours from the child's
colouring of the ground drawings on the sheet, `unpaintedHex` for uncoloured paper. Bethlehem's open stable (stone back
wall, thatch over the back half only, a lantern), the manger with hay, a grey donkey, Mary's white house in Nazareth
with a bench, the full inn and two houses behind the stable, the shepherds' field with a campfire, a rock and four
sheep, low hills at the back, and the big gold star above the stable (`docs/nativity/SET.md`).

## 3. Light, FX, music

Night is the existing `night` FX over the stage; warm moments use `sunset_glow`, `bless_glow`, `heart_glow`; the angel
comes with `descend_light`, `heaven_rays`, `golden_rays`, `feather_fall`; the star twinkles with `sparkle`. Music
(`docs/nativity/MUSIC.md`): music box / celesta and soft strings, a lullaby for the holy night, a shepherd's pipe in
the field, a wordless choir pad for the gloria, a carol-like finale; all melodies original.
