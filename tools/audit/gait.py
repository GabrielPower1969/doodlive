#!/usr/bin/env python3
"""顺拐 check: in every walk / run clip, does a hand swing forward together with the foot on the SAME side?

Forward kinematics on the clip in assets/<story>/anim/<cast>.glb (no Blender). For each side, the hand's and the
foot's position along the walking direction, relative to the hips, over one cycle; their correlation should be
clearly negative (opposite arm and leg). Positive = same-side gait (顺拐); near zero = the arm does not swing.

  python3 tools/audit/gait.py [story ...]          default: every pack
"""
import glob, json, os, struct, sys
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
WORDS = ("walk", "run", "march", "carry", "sneak", "stroll", "trudge", "jog")


def load(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + n]); return g, b[28 + n:]


def acc(g, bin_, i):
    a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
    arr = np.frombuffer(bin_, CT[a["componentType"]], a["count"] * NC[a["type"]], bv.get("byteOffset", 0) + a.get("byteOffset", 0))
    return arr.reshape(a["count"], NC[a["type"]]).astype(np.float64)


def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def sample(t, times, vals, quat):
    if t <= times[0]: return vals[0]
    if t >= times[-1]: return vals[-1]
    i = int(np.searchsorted(times, t)) - 1
    f = (t - times[i]) / max(times[i + 1] - times[i], 1e-9)
    a, b = vals[i], vals[i + 1]
    if quat:
        if np.dot(a, b) < 0: b = -b
        v = a + (b - a) * f
        return v / np.linalg.norm(v)
    return a + (b - a) * f


def check(path):
    g, bin_ = load(path)
    nodes = g["nodes"]; parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    name = {n.get("name", ""): i for i, n in enumerate(nodes)}
    need = ["hips", "handL", "handR", "footL", "footR"]
    if any(k not in name for k in need):
        return []
    out = []
    for an in g.get("animations", []):
        clip = an.get("name", "")
        short = clip.split("_", 1)[-1]
        if not any(w in short for w in WORDS):
            continue
        tracks = {}
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            tracks[(ch["target"]["node"], ch["target"]["path"])] = (acc(g, bin_, s["input"])[:, 0], acc(g, bin_, s["output"]))
        t0 = min(t[0][0] for t in tracks.values()); t1 = max(t[0][-1] for t in tracks.values())
        if t1 - t0 < 0.2:
            continue
        N = 48
        pos = {k: [] for k in need}
        for t in np.linspace(t0, t1, N, endpoint=False):
            cache = {}

            def world(i):
                if i in cache: return cache[i]
                n = nodes[i]
                T = sample(t, *tracks[(i, "translation")], False) if (i, "translation") in tracks else np.array(n.get("translation", [0, 0, 0]), float)
                R = qmat(sample(t, *tracks[(i, "rotation")], True) if (i, "rotation") in tracks else np.array(n.get("rotation", [0, 0, 0, 1]), float))
                if i in parent:
                    PR, PT = world(parent[i]); cache[i] = (PR @ R, PR @ T + PT)
                else:
                    cache[i] = (R, T)
                return cache[i]
            hr, ht = world(name["hips"])
            for k in need:
                pos[k].append(hr.T @ (world(name[k])[1] - ht))      # in the hips' own frame: the root's travel drops out
        P = {k: np.array(v) for k, v in pos.items()}
        ax = int(np.argmax([np.ptp(P["footL"][:, a]) + np.ptp(P["footR"][:, a]) for a in (0, 2)])) * 2   # x or z: where the feet swing
        res = []
        for s in "LR":
            f = P["foot" + s][:, ax]; h = P["hand" + s][:, ax]
            fa, ha = np.ptp(f), np.ptp(h)
            c = float(np.corrcoef(f, h)[0, 1]) if fa > 1e-5 and ha > 1e-5 else 0.0
            ph = lambda v: np.angle(np.fft.rfft(v - v.mean())[1])            # phase of the once-per-cycle part
            lag = (np.degrees(ph(h) - ph(f)) + 360) % 360                    # 180 = opposite (right), 0 = together (顺拐)
            res.append((c, ha / max(fa, 1e-9), lag))
        feet = float(np.corrcoef(P["footL"][:, ax], P["footR"][:, ax])[0, 1])
        out.append((clip, res, feet))
    return out


def main():
    stories = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(os.path.dirname(p))) for p in glob.glob("assets/*/anim/clips.json"))
    bad = n = 0
    for s in stories:
        for p in sorted(glob.glob(f"assets/{s}/anim/*.glb")):
            for clip, res, feet in check(p):
                n += 1
                worst = max(r[0] for r in res)
                swing = min(r[1] for r in res)
                verdict = "顺拐" if worst > 0.3 else ("arms still" if swing < 0.08 else ("weak" if worst > -0.3 else "ok"))
                if feet > -0.3:
                    verdict += " (feet not alternating: not a stepping clip?)"
                bad += verdict.startswith("顺拐")
                print(f"{s:14}{clip:28} hand~foot L {res[0][0]:+.2f} R {res[1][0]:+.2f}   arm/leg swing {res[0][1]:.2f} {res[1][1]:.2f}   arm lags leg {res[0][2]:3.0f}° {res[1][2]:3.0f}°   {verdict}")
    print(f"{n} stepping clips, {bad} with same-side arm and leg")


if __name__ == "__main__":
    main()
