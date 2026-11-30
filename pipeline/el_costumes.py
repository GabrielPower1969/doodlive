# Elijah and the Fire from Heaven: this pack's costumes, palette and prop anchors (docs/elijah/DESIGN.md §1).
# Not a module: pipeline/el_characters.py executes this file inside the patched bb_characters.py namespace, right
# before Babel's builder table, so the five builder names below (Babel's names, this pack's people) replace Babel's.
# Names used here (Cage, V, blob, shell_point, build_beard, moustache, lerp, smoothstep, _friend, _long_robe, _drape,
# _cloth_weights, _wide_belt, _cap_lathe, _hide_hair_under, _drop, add_jug, FRIEND ...) come from that namespace.
# flake8: noqa: F821

_SAND = "#7A4E2E"
PALETTE = {
    "ahab": {"skin": "#D2A07A", "hair": "#3E2A1E", "tunic": "#8E2A3A", "cloak": "#5A2A6E", "belt": "#C9A03A",
             "crown": "#E8C040", "sandals": _SAND},
    "elijah": {"skin": "#B87C56", "hair": "#2E241C", "tunic": "#E6D8B8", "cloak": "#6A4A30", "belt": "#5A3A22",
               "sandals": _SAND},
    "farmer": {"skin": "#E0AE8A", "hair": "#A8A8A0", "cap": "#E2C46A", "tunic": "#6E8EB0", "shawl": "#EADBB8",
               "sandals": _SAND, "jug": "#C0703E"},
    "baal1": {"skin": "#C99268", "hair": "#2A2018", "tunic": "#E8862E", "belt": "#F2C84A", "cap": "#E8862E",
              "disc": "#F4D23A", "sandals": _SAND},
    "baal2": {"skin": "#C08A62", "hair": "#1E1814", "tunic": "#F2C84A", "belt": "#E8862E", "cap": "#E8862E",
              "disc": "#F4D23A", "sandals": _SAND},
}
REGION_NAMES.update({"crown": ("王冠", "crown"), "cloak": ("披风", "cloak"), "jug": ("水罐", "water jar"),
                     "disc": ("太阳牌", "sun disc"), "cap": ("帽子", "hat")})
PROP_ANCHORS = {"farmer": {"jug": ["set.jars", "farmer.shawl"]}}
EXPRESSIONS_NOTE = "faces: Babel's drawings per body (CONTRACT §4 maps clips to them)"
DEFAULT_EXPR.update({"ahab": "angry", "elijah": "kind", "farmer": "gentle", "baal1": "happy", "baal2": "happy"})
EXTRA_LOOK.update({"baal1": "very tall and thin, tall orange cone hat with a gold sun disc, thin moustache, orange robe, "
                            "yellow sash", "baal2": "short and round, flat orange cap with a gold sun disc, bushy black "
                            "beard, yellow robe, orange sash"}) if "EXTRA_LOOK" in globals() else None


def _sun_disc(C, y, fwd):
    """A gold sun disc on the front of a hat: a flat round plate (0.020 across) with a rim."""
    S = C.S; cg = Cage(); wfn = C.w(["head"])
    c = V(0.0, y, fwd)
    blob(cg, c, 0.0100 * S, 0.0100 * S, 0.0022 * S, wfn, "disc", 0, NU=12, NV=5)
    C.add("disc", cg, subdiv=0)


def _crown_points(C, base_y, r, n=5):
    """Five sharp points standing on the crown band (front, two at the sides, two at the back): each a flattened
    pyramid-ish spike, wide at the band and closing to a sharp tip, so it reads as a crown point (not a bump) from the
    phone."""
    S = C.S; cg = Cage(); wfn = C.w(["head"])
    NU = 6
    for i in range(n):
        a = math.pi * 2 * i / n
        ca, sa = math.cos(a), math.sin(a)
        cx, cz = sa * r, ca * r
        tx, tz = ca, -sa                                   # tangent (wide side of the point)
        rx, rz = 0.0064 * S, 0.0030 * S                    # half width along the band / half depth
        rings = []
        for y, k in ((base_y + 0.0085 * S, 0.30), (base_y + 0.0030 * S, 0.70), (base_y - 0.0045 * S, 1.0)):
            pts = []
            for j in range(NU):
                u = 2 * math.pi * j / NU
                dx, dz = math.cos(u) * rx * k, math.sin(u) * rz * k
                pts.append(V(cx + tx * dx + sa * dz, y, cz + tz * dx + ca * dz))
            rings.append(cg.ring(pts, wfn))
        for ra, rb in zip(rings, rings[1:]):
            cg.bridge(ra, rb, "crown", 0)
        cg.fan(rings[0], V(cx, base_y + 0.0145 * S, cz), wfn, "crown", 0)
        cg.fan(list(reversed(rings[-1])), V(cx, base_y - 0.0045 * S, cz), wfn, "crown", 0)
    C.add("crownPoints", cg, subdiv=0, piece_as="crown")


def build_boss(C):
    """King Ahab (Babel boss's body): neat dark beard and moustache, wine-red robe to the shins, a gold belt, a purple
    royal cloak over both shoulders (cloak1), a gold crown band with five points over the short hair."""
    _friend(C, belt=False)
    s = C.s; S = C.S; k = s["k"]; L = C.L; H = C.H
    nb, chestY, hipY = s["neckBase"], s["chestY"], s["hipY"]
    _extra_beard(C, "neat")
    moustache(C, "moustache", L["mouth"] + 0.092 * H, 0.52 * s["hw"], 0.03 * H, 0.0, 0.0014 * S, reg="hair", off=0.0014)
    C.parts[-1]["piece_as"] = "beard"
    _long_robe(C, FRIEND["ahab"]["robe"])
    _wide_belt(C, "belt", 0.0130)
    p_top = shell_point(C.robe_rows, nb - 0.008 * S, math.pi, 0.004 * S)
    p_bot = shell_point(C.robe_rows, hipY - 0.010 * S, math.pi, 0.008 * S)
    C.B["cloak1"] = (p_top, p_bot, "chest")
    wfn = _cloth_weights(C, ["chest", "shoulderL", "shoulderR", "spine"], "cloak1", skirt=0.25)
    cols = [0.70 + (2 * math.pi - 1.40) * i / 17 for i in range(18)]
    calf = 0.070 * k

    def ybot(a):
        return lerp(chestY - 0.006 * S, calf, smoothstep(0.30, -0.80, math.cos(a)) ** 0.8)
    _drape(C, "cloak", "cloak", cols, ybot, lambda a: nb - 0.0015 * S, lambda a, v: (0.0036 + 0.0020 * (1 - v)) * S,
           wfn, NV=10, solid=0.0011, plumb_y=hipY)
    cb = L["brow"] + 0.28 * H
    # an open band: the profile turns inward (k < 1) under the hair before it closes, so the hair shows above it
    _cap_lathe(C, "crown", "crown", cb,
               [(-0.0012, 1.03), (0.0, 1.08), (0.0062, 1.08), (0.0068, 0.98), (0.0074, 0.70), (0.0078, 0.0)],
               N=20, tilt=math.radians(-4), ex=0.0030, ef=0.0024, eb=0.0030)
    _crown_points(C, cb - 0.0010 * S, 0.0228 * S)


def build_strong(C):
    """Elijah (Babel strong's body): wild curly black hair, a long full dark beard, an undyed tunic to the knee, a wide
    leather belt, and a shaggy dark-brown hair cloak over both shoulders, down to the back of the knees, with a ragged,
    tufted hem (cloak1)."""
    _friend(C, belt=False)
    s = C.s; S = C.S; k = s["k"]; L = C.L; H = C.H
    nb, wy, chestY, hipY = s["neckBase"], s["waistY"], s["chestY"], s["hipY"]
    _drop(C, "beard", "moustache")
    top = [(0.00, L["mouth"] - 0.085 * H), (0.035, L["mouth"] - 0.07 * H), (0.07, L["mouth"] + 0.0 * H),
           (0.10, L["nose"] - 0.06 * H), (0.15, L["nose"] - 0.01 * H), (0.20, L["eye"] - 0.16 * H), (0.245, L["eye"] - 0.04 * H)]
    bot = [(0.00, L["chin"] - 0.52 * H), (0.06, L["chin"] - 0.50 * H), (0.12, L["chin"] - 0.36 * H),
           (0.17, L["chin"] - 0.10 * H), (0.21, L["mouth"] - 0.04 * H), (0.245, L["nose"] - 0.06 * H)]

    def bthick(uu, y, v):
        t = lerp(0.0055, 0.0032, smoothstep(0.05, 0.24, uu)) * S * smoothstep(0.0, 0.20, v)
        if uu < 0.06 and y > L["mouth"] - 0.10 * H:
            t *= 0.35
        return t + 0.0005 * S

    def bwave(u, y):
        return 0.0007 * S * math.cos(2 * math.pi * u * 14)
    build_beard(C, top, bot, bthick, bwave, 0.245, L["chin"] - 0.52 * H, reg="hair", NU=11, NV=9)
    C.parts[-1]["piece_as"] = "beard"
    moustache(C, "moustache", L["mouth"] + 0.092 * H, 0.62 * s["hw"], 0.06 * H, 0.0, 0.0018 * S, reg="hair", off=0.0016)
    C.parts[-1]["piece_as"] = "beard"
    _long_robe(C, 0.110)
    _wide_belt(C, "belt", 0.0170)
    p_top = shell_point(C.robe_rows, nb - 0.008 * S, math.pi, 0.004 * S)
    p_bot = shell_point(C.robe_rows, hipY - 0.010 * S, math.pi, 0.010 * S)
    C.B["cloak1"] = (p_top, p_bot, "chest")
    wfn = _cloth_weights(C, ["chest", "shoulderL", "shoulderR", "spine"], "cloak1", skirt=0.25)
    cols = [0.34 + (2 * math.pi - 0.68) * i / 31 for i in range(32)]
    knee = 0.135 * k

    def ybot(a):
        # a long open coat of hair: the front edges hang to the knee, the back to mid-calf; a jagged, tufted hem
        base = lerp(knee - 0.005 * k, knee - 0.040 * k, smoothstep(0.45, -0.70, math.cos(a)) ** 0.7)
        return base + 0.0110 * S * abs(math.cos(a * 8.5))

    def off(a, v):   # shaggy, lumpy hair cloth: a coarse ripple across and down
        return (0.0050 + 0.0030 * (1 - v) + 0.0016 * math.cos(a * 23.0 + v * 9.0) * (0.4 + 0.6 * (1 - v))) * S
    _drape(C, "cloak", "cloak", cols, ybot, lambda a: nb + 0.0010 * S, off, wfn, NV=14, solid=0.0016, plumb_y=hipY)


def build_brick(C):
    """The old farmer (Babel brick's body): grey fringe and round beard, a wide straw hat, a faded-blue robe to the
    ankles, a cream shawl over both shoulders; the clay water jar hangs from his right hand (jug, hidden by default)."""
    _friend(C, belt=False)
    s = C.s; S = C.S; L = C.L; H = C.H
    nb, wy, chestY = s["neckBase"], s["waistY"], s["chestY"]
    _cap_lathe(C, "hat", "cap", L["eye"] + 0.36 * H,
               [(-0.0030, 1.60), (-0.0010, 1.66), (0.0010, 1.62), (0.0030, 1.10), (0.0090, 1.00), (0.0150, 0.84),
                (0.0185, 0.55), (0.0200, 0.0)], N=24, tilt=math.radians(8), ex=0.0022, ef=0.0018, eb=0.0024)
    _hide_hair_under(C, L["eye"] + 0.36 * H + 0.010 * S)
    _long_robe(C, FRIEND["farmer"]["robe"])
    wfn = _cloth_weights(C, ["chest", "shoulderL", "shoulderR", "spine"], None)
    cols = [0.26 + (2 * math.pi - 0.52) * i / 19 for i in range(20)]

    def ybot(a):
        return lerp(wy - 0.018 * S, chestY - 0.030 * S, smoothstep(0.30, -0.80, math.cos(a)))
    _drape(C, "shawl", "shawl", cols, ybot, lambda a: nb - 0.0015 * S, lambda a, v: (0.0030 + 0.0016 * (1 - v)) * S,
           wfn, NV=7, solid=0.0011)
    add_jug(C)


def build_lanky(C):
    """The tall prophet of Baal (Babel lanky's body): a tall orange cone hat with a gold sun disc, a thin moustache,
    an orange tunic with a yellow sash. No bags."""
    _friend(C)
    s = C.s; S = C.S; L = C.L; H = C.H
    _drop(C, "cap")
    cb = L["brow"] + 0.26 * H
    _cap_lathe(C, "cap", "cap", cb - 0.06 * H,
               [(-0.0060, 1.06), (0.0, 1.10), (0.0060, 1.02), (0.0160, 0.80), (0.0280, 0.56), (0.0400, 0.34),
                (0.0500, 0.16), (0.0560, 0.05), (0.0575, 0.0)], N=18, tilt=math.radians(4),
               ex=0.0036, ef=0.0030, eb=0.0040, subdiv=0)
    moustache(C, "moustache", L["mouth"] + 0.092 * H, 0.62 * s["hw"], 0.06 * H, 0.0, 0.0011 * S, reg="hair", off=0.0014)
    C.parts[-1]["piece_as"] = "beard"
    _sun_disc(C, cb - 0.06 * H + 0.0120 * S, 0.0300 * S)


def build_stocky(C):
    """The short prophet of Baal (Babel stocky's body): big round face, bushy black beard, a flat orange cap with a gold
    sun disc, a yellow tunic with an orange sash. No bags."""
    _friend(C)
    s = C.s; S = C.S; L = C.L; H = C.H
    _extra_beard(C, "short")
    cb = L["brow"] + 0.26 * H
    _cap_lathe(C, "cap", "cap", cb,
               [(-0.0040, 1.08), (0.0, 1.12), (0.0070, 1.12), (0.0110, 1.02), (0.0130, 0.70), (0.0138, 0.0)], N=20,
               tilt=math.radians(-6), ex=0.0030, ef=0.0024, eb=0.0030, subdiv=0)
    _hide_hair_under(C, cb + 0.008 * S)
    _sun_disc(C, cb + 0.0070 * S, 0.0320 * S)
