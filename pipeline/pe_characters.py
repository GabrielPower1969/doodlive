"""Peter and Jesus (story pack `peter`): characters jesus, peter (printed) + andrew, john (fixed paint, not printed).

Contract: docs/peter/CONTRACT.md §1-§4, look: docs/peter/DESIGN.md §1, notes for Animation: docs/peter/RIG.md.

Every person in this pack is an existing DoodLive design, so this script builds nothing new. It runs
pipeline/ls_characters.py (The King Who Serves) in its own namespace with a few literal patches applied in memory
(asserted, so a change in ls_characters.py fails loudly instead of silently building something else), exactly the way
ls_characters.py itself runs pipeline/mi_characters.py:
  * Jesus and Peter: the Real Miracles builders (`build_jesus` / `build_peter`, unchanged) with The King Who Serves'
    prop bones (`towel`, `basin`, `bread`, `cup` / `palm`, `towel`, `jug`, `bucket`), all hidden by default here (Peter's
    palm frond is hidden and not printed). Same bones, same faces, same proportions as in those packs, so their baked
    clips play on these rigs unchanged (pipeline/pe_animate.py).
  * Andrew and John: The King Who Serves' fixed-paint disciples (the Miracles friend body + that pack's costume parts),
    painted into model/extras_paint.png.
  * No donkey, no sellers, no James.
Neither ls_characters.py nor mi_characters.py is edited.

Run (repo root), same modes as ls_characters.py:
  python3 pipeline/pe_characters.py all          # faces, build, proof, preview, uvcheck, posetest, verify, compose
  python3 pipeline/pe_characters.py faces
  blender -b --factory-startup --python-exit-code 1 --python pipeline/pe_characters.py -- build|extras|preview|uvcheck|posetest|verify
Work files: $PE_WORK/chars (default /tmp/peter_work/chars).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LS_PATH = os.path.join(HERE, "ls_characters.py")

PATCHES = [   # (old, new, expected count) applied to the ls_characters.py source before it runs here
    ('LS_WORK = os.environ.get("LS_WORK", "/tmp/lastsupper_chars/work")',
     'LS_WORK = os.path.join(os.environ.get("PE_WORK", "/tmp/peter_work"), "chars")', 1),
    ('"assets/lastsupper/', '"assets/peter/', None),
    ('"docs/lastsupper/', '"docs/peter/', None),
    ('ENV = "LS_"', 'ENV = "PE_"', 1),
    ('PAGE_MATERIAL = "ls_page"', 'PAGE_MATERIAL = "pe_page"', 1),
    ('REGIONS_KEY = "ls_regions"', 'REGIONS_KEY = "pe_regions"', 1),
    ('"ls_extras_paint"', '"pe_extras_paint"', 2),
    ('CHARS = ("donkey", "jesus", "peter")', 'CHARS = ("jesus", "peter")', 1),
    ('DISCIPLES = ("john", "james", "andrew")', 'DISCIPLES = ("andrew", "john")', 1),
    ('SELLERS = ("seller1", "seller2")', 'SELLERS = ()', 1),
    ('QUADS = ("donkey",)', 'QUADS = ()', 1),
    ('"peter": {"palm": True, "towel": False, "jug": False}', '"peter": {"palm": False, "towel": False, "jug": False}', 1),
    ('os.environ.get("LS_ONLY"', 'os.environ.get("PE_ONLY"', None),
    ('os.environ.get("LS_NO_EXTRAS")', 'os.environ.get("PE_NO_EXTRAS")', 1),
    ('("jesus", "peter", "donkey") + EXTRAS', '("jesus", "peter") + EXTRAS', 2),
    ('"generatedBy": "pipeline/ls_characters.py"', '"generatedBy": "pipeline/pe_characters.py (via ls_characters.py)"', None),
]


def patched_source():
    src = open(LS_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"ls_characters.py changed: {old!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


exec(compile(patched_source(), LS_PATH, "exec"), globals())
