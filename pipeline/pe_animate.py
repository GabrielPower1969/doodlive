"""Peter and Jesus skeletal animation (story pack `peter`): assets/peter/anim/{jesus,peter,andrew,john}.glb + clips.json.

Every clip in this pack already exists: the cast is the Real Miracles / The King Who Serves cast with the same rigs
(pipeline/pe_characters.py), so this script makes no new motion. It runs pipeline/ls_animate.py in its own namespace
with literal patches applied in memory (asserted; ls_animate.py / mi_animate.py are never edited), the way
ls_animate.py runs mi_animate.py, then keeps only this pack's clip list (CLIP_LIST below, docs/peter/CONTRACT.md §4):
the Miracles clips come from mi_animate.py (`reuse`), The King Who Serves clips from ls_animate.py, unchanged.
The donkey's ride and the supper-room kneel pair checks of ls_animate.py do not apply (no donkey, no kneel pair).

    python3 pipeline/pe_animate.py all       # build + verify + freshness check (same modes as ls_animate.py)
    python3 pipeline/pe_animate.py build
Intermediates: $PE_WORK/anim (default /tmp/peter_work/anim).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LS_PATH = os.path.join(HERE, "ls_animate.py")

CLIP_LIST = {   # docs/peter/CONTRACT.md §4: clip -> source ("mi" = Real Miracles clip, "ls" = The King Who Serves)
    "jesus": {"idle": "ls", "talk": "ls", "walk": "ls", "laugh": "ls", "wave": "ls", "sad_look": "ls",
              "teach": "mi", "command_rise": "mi", "calm_storm": "mi"},
    "peter": {"idle": "ls", "talk": "ls", "walk": "ls", "laugh": "ls", "wave": "ls", "cheer": "ls", "argue": "ls",
              "kneel_serve": "ls", "sit_bench": "ls", "refuse": "ls", "ashamed": "ls",
              "amazed": "mi", "cower": "mi", "roof_shock": "mi", "steer_hard": "mi"},
    "andrew": {c: "ls" for c in ("idle", "walk", "wave", "cheer", "argue", "laugh", "talk")},
    "john": {c: "ls" for c in ("idle", "walk", "wave", "cheer", "argue", "laugh", "talk")},
}

PATCHES = [
    ('LS = os.path.join(ROOT, "assets/lastsupper")', 'LS = os.path.join(ROOT, "assets/peter")', 1),
    ('SET_GLB=os.path.join(model, "jerusalem.glb")', 'SET_GLB=os.path.join(model, "shore.glb")', 1),
    ('FACE_DIR=os.path.join(ROOT, "docs/lastsupper/design/faces")', 'FACE_DIR=os.path.join(ROOT, "docs/peter/design/faces")', 1),
    ('WORK=os.environ.get("LS_ANIM_WORK") or "/tmp/lastsupper_anim"',
     'WORK=os.path.join(os.environ.get("PE_WORK") or "/tmp/peter_work", "anim")', 1),
    ('ENV="LS_",', 'ENV="PE_",', 1),
    ('DISCIPLES=("john", "james", "andrew"), SELLERS=("seller1", "seller2"),',
     'DISCIPLES=("andrew", "john"), SELLERS=(),', 1),
    ('EXTRAS=("john", "james", "andrew", "seller1", "seller2"),', 'EXTRAS=("andrew", "john"),', 1),
    ('CHARS=("jesus", "peter", "donkey", "john", "james", "andrew", "seller1", "seller2"),',
     'CHARS=("jesus", "peter", "andrew", "john"),', 1),
    ('os.environ.get("LS_', 'os.environ.get("PE_', None),
    ('print("LS_', 'print("PE_', None),
    ('    for a, b, dist, mode, label in [("jesus_ride", "donkey_walk", 0.0, "ride", "pair: ride + donkey walk (one mark)"),\n'
     '                                    ("jesus_ride_wave", "donkey_walk", 0.0, "ride", "pair: ride_wave + donkey walk")] + \\\n'
     '            [(a, b, dd, m, "pair: " + lb) for a, b, dd, m, lb in KNEEL_PAIRS]:',
     '    for a, b, dist, mode, label in []:      # pe_animate: no ride / kneel pairs in this pack', 1),
    ('"The King Who Serves - key poses', '"Peter and Jesus - key poses', 1),
    ('\n{"build": mode_build, "verify": mode_verify, "contact": mode_contact, "probe": mode_probe, "debug": mode_debug}[MODE]()',
     '\n_PE_MODES = {"build": mode_build, "verify": mode_verify, "contact": mode_contact, "probe": mode_probe, '
     '"debug": mode_debug}', 1),
]


def _patched():
    src = open(LS_PATH, encoding="utf-8").read()
    for old, new, n in PATCHES:
        got = src.count(old)
        assert got and (n is None or got == n), f"ls_animate.py changed: {old!r} found {got}x (expected {n})"
        src = src.replace(old, new)
    return src


exec(compile(_patched(), LS_PATH, "exec"), globals())     # outside Blender this runs main_cli() and exits

# ---------------------------------------------------------------------------------------------- Blender half
_ls = {(c.ch, c.name): c for c in CLIPS}
CLIPS.clear()
for _ch, _clips in CLIP_LIST.items():
    for _nm, _src in _clips.items():
        if _src == "ls":
            CLIPS.append(_ls[(_ch, _nm)])
        else:
            reuse(_ch, f"{_ch}_{_nm}")


def contract_clips():
    return {ch: list(v) for ch, v in CLIP_LIST.items()}


def ride_check():
    return {"note": "no donkey in this pack"}


def ride_travel(travel):
    return []


def kneel_check():
    return {"note": "no kneel pair in this pack (kneel_serve is played alone, in front of Jesus standing)"}


_PE_MODES[MODE]()
