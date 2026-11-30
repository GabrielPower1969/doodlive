"""Elijah and the Fire from Heaven (story pack `elijah`): characters ahab, elijah, farmer (printed) + baal1, baal2 (fixed
paint, not on the sheet) — meshes, rigs, weights, UVs, face decals, previews, GLBs.

Contract: docs/elijah/CONTRACT.md §1-§4, look: docs/elijah/DESIGN.md §1.

Every man is a Babel body (pipeline/bb_characters.py: the Real Miracles friend body as re-proportioned in the Saul pack)
with this pack's OWN costume, hair and props, so the Babel clips play on these rigs unchanged (pipeline/el_animate.py):
  * elijah (Babel `strong`'s body: big, broad): wild curly hair, a long full beard, an undyed knee-length tunic, a
    wide leather belt, and a shaggy hair cloak over both shoulders with a ragged hem (cloak1);
  * ahab (Babel `boss`'s body: lean, upright): neat beard, wine-red robe to the shins, belt, royal cloak (cloak1), a gold
    crown with five points;
  * farmer (Babel `brick`'s body: small, round, old): grey fringe and round beard, a wide straw hat, a faded-blue robe,
    a cream shawl; prop jug (handR, the water jar);
  * baal1 / baal2 (Babel `lanky` / `stocky`'s bodies): a tall cone hat / a flat cap, each with a gold sun disc, striped
    orange robes; no bags.
It runs pipeline/bb_characters.py in its own namespace with literal patches applied in memory (asserted, the way
pe_characters.py runs ls_characters.py): paths and ids are re-pointed (boss -> ahab, brick -> farmer, strong -> elijah,
lanky -> baal1, stocky -> baal2; no mixer), and this pack's builders and palette are inserted before Babel's builder
table. bb_characters.py is not edited.

Run (repo root), same modes as bb_characters.py:
  python3 pipeline/el_characters.py all
  python3 pipeline/el_characters.py faces
  blender -b --factory-startup --python-exit-code 1 --python pipeline/el_characters.py -- build|extras|preview|uvcheck|posetest|verify
Work files: $EL_WORK/characters (default /tmp/elijah_work/characters).
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BB_PATH = os.path.join(HERE, "bb_characters.py")

IDS = {"boss": "ahab", "brick": "farmer", "strong": "elijah", "lanky": "baal1", "stocky": "baal2"}

PATCHES = [   # (old, new, expected count or None) on the bb_characters.py source, before the id renames
    ('os.environ.get("BB_WORK", "/tmp/babel_work")', 'os.environ.get("EL_WORK", "/tmp/elijah_work")', 1),
    ('"assets/babel/', '"assets/elijah/', None),
    ('"docs/babel/', '"docs/elijah/', None),
    ('ENV = "BB_"', 'ENV = "EL_"', 1),
    ('PAGE_MATERIAL = "bb_page"', 'PAGE_MATERIAL = "el_page"', 1),
    ('REGIONS_KEY = "bb_regions"', 'REGIONS_KEY = "el_regions"', 1),
    ('os.environ.get("BB_', 'os.environ.get("EL_', None),
    ('CHARS = ("brick", "boss", "strong")', 'CHARS = ("boss", "strong", "brick")', 1),
    ('EXTRAS = ("mixer", "lanky", "stocky")', 'EXTRAS = ("lanky", "stocky")', 1),
    ('DEFAULT_SHEET = {"brick": (-0.32, 0.015), "boss": (0.0, 0.015), "strong": (0.32, 0.015)}',
     'DEFAULT_SHEET = {"boss": (-0.32, 0.015), "strong": (0.0, 0.015), "brick": (0.32, 0.015)}', 1),
    ('EXTRA_PAGE = {"mixer": (-0.34, 0.015), "lanky": (0.0, 0.015), "stocky": (0.34, 0.015)}',
     'EXTRA_PAGE = {"lanky": (-0.20, 0.015), "stocky": (0.20, 0.015)}', 1),
    ('EXTRA_BLEND = {"mixer": (0.80, 0.0), "lanky": (1.00, 0.0), "stocky": (1.20, 0.0)}',
     'EXTRA_BLEND = {"lanky": (0.80, 0.0), "stocky": (1.00, 0.0)}', 1),
    ('LS_FACE_CHARS = ("boss", "brick", "strong", "mixer", "lanky", "stocky")',
     'LS_FACE_CHARS = ("boss", "brick", "strong", "lanky", "stocky")', 1),
    ('EXTRA_BONES = {"boss": ["cloak1", "plan"], "brick": ["mudbrick"], "strong": ["mantle1"],',
     'EXTRA_BONES = {"boss": ["cloak1"], "brick": ["jug"], "strong": ["cloak1"],', 1),
    ('PROPS = {"boss": {"plan": False}, "brick": {"mudbrick": False}, "strong": {},',
     'PROPS = {"boss": {}, "brick": {"jug": False}, "strong": {},', 1),
    ('CONTRACT_HEIGHT = {"brick": 0.33, "boss": 0.37, "strong": 0.39,',
     'CONTRACT_HEIGHT = {"brick": 0.33, "boss": 0.375, "strong": 0.39,', 1),
    ('"stocky": 0.30, "peter": 0.38}', '"stocky": 0.31, "peter": 0.38}', 1),
    ('"strong": ["happy", "talk", "laugh", "kind"],', '"strong": ["happy", "talk", "laugh", "kind", "pray", "amazed"],', 1),
    ('                M.update(kind="soft", wd=0.078); o.update(bl=110)\n',
     '                M.update(kind="soft", wd=0.078); o.update(bl=110)\n'
     '            elif ex == "pray":       # Elijah prays: eyes gently closed, brows lifted, a small calm mouth\n'
     '                E.update(mode="closed"); Bp.update(inner=0.016, raise_=0.072, arch=0.28)\n'
     '                M.update(kind="small", wd=0.054); o.update(crs=False, bl=80)\n'
     '            elif ex == "amazed":     # the fire falls: eyes wide and shining, brows high, an open O\n'
     '                E.update(top=1.34, bot=1.12, pupil=0.38, lid=0.06, tilt=0.0, wet=True)\n'
     '                Bp.update(raise_=0.125, arch=0.64); M.update(kind="o", wd=0.064, jaw=0.32)\n'
     '                o.update(bl=120, crow=0)\n', 1),
    ('\nBUILDERS = {', '\nexec(compile(open(os.path.join(os.path.dirname(BB_FILE), "el_costumes.py"), encoding="utf-8").read(), '
     '"el_costumes.py", "exec"), globals())\nBUILDERS = {', 1),
]


def patched_source():
    src = open(BB_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"bb_characters.py changed: {old!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    for a, b in IDS.items():             # quoted ids and "<id>.<region>" anchors only
        src = re.sub(rf'"{a}(["._])', rf'"{b}\1', src)
    src = src.replace('"mixer": ', '"_mixer": ')     # Babel's mixer keeps its table rows under a dead key
    return src


exec(compile(patched_source(), BB_PATH, "exec"), globals())
