#!/usr/bin/env python3
"""Put the arm swing of every looping walk / run clip opposite the legs (owner 2026-12-01: 「走路不要顺拐」).

tools/audit/gait.py measured it: in almost every pack the hand trails the same-side foot by about 90 degrees
instead of 180 (the kit swings the arms on sin where the legs run on cos), so for half of every step arm and leg
on one side travel together. This shifts the arm bones' keys in time, inside the clip, by the missing part of the
cycle. Keys are rewritten in place: same accessors, same byte sizes, nothing else in the GLB changes.

  python3 tools/story/fix_gait.py [story ...]            report
  python3 tools/story/fix_gait.py [story ...] --write    rewrite assets/<story>/anim/<cast>.glb
Skipped: clips whose arms hardly move (carrying, holding a staff), whose feet do not alternate, or whose two
arms disagree (one busy hand): those are acted, not a plain gait.
"""
import glob, json, os, struct, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "audit"))
import gait

ARM = ("shoulder", "upperarm", "forearm", "hand", "finger", "thumb")


def lag_of(res):
    """Mean arm-behind-leg angle of the two sides, or None when the clip is not a plain two-arm gait."""
    if min(r[1] for r in res) < 0.2:
        return None
    a, b = res[0][2], res[1][2]
    d = (b - a + 180) % 360 - 180
    if abs(d) > 40:
        return None
    return (a + d / 2) % 360


def main():
    write = "--write" in sys.argv
    stories = [a for a in sys.argv[1:] if not a.startswith("--")] or sorted(os.path.basename(os.path.dirname(os.path.dirname(p))) for p in glob.glob("assets/*/anim/clips.json"))
    fixed = skipped = fine = 0
    for s in stories:
        for path in sorted(glob.glob(f"assets/{s}/anim/*.glb")):
            before = {c: (r, f) for c, r, f in gait.check(path)}
            if not before:
                continue
            raw = bytearray(open(path, "rb").read())
            n = struct.unpack("<I", raw[12:16])[0]
            g = json.loads(raw[20:20 + n]); base = 28 + n
            done = set(); todo = {}
            for an in g.get("animations", []):
                clip = an.get("name", "")
                if clip not in before:
                    continue
                res, feet = before[clip]
                lag = lag_of(res) if feet <= -0.3 else None
                if lag is None:
                    skipped += 1; continue
                turn = (180 - lag + 180) % 360 - 180            # degrees the arms must move later (+) or earlier (-)
                if abs(turn) < 25:
                    fine += 1; continue
                for ch in an["channels"]:
                    nm = g["nodes"][ch["target"]["node"]].get("name", "").lower()
                    if not any(k in nm for k in ARM):
                        continue
                    smp = an["samplers"][ch["sampler"]]
                    ai = smp["output"]
                    if ai in done:
                        continue
                    done.add(ai)
                    a = g["accessors"][ai]; bv = g["bufferViews"][a["bufferView"]]
                    nc = gait.NC[a["type"]]; cnt = a["count"]
                    off = base + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
                    arr = np.frombuffer(raw, np.float32, cnt * nc, off).reshape(cnt, nc).copy()
                    loop = cnt > 2 and np.allclose(arr[0], arr[-1], atol=1e-4)
                    m = cnt - 1 if loop else cnt
                    k = -int(round(turn / 360 * m))             # measured: rolling forward lowers the angle
                    body = np.roll(arr[:m], k, axis=0)
                    new = np.concatenate([body, body[:1]], 0) if loop else body
                    raw[off:off + cnt * nc * 4] = new.astype(np.float32).tobytes()
                todo[clip] = (lag, turn)
            if not todo:
                continue
            tmp = path + ".gait.tmp"
            open(tmp, "wb").write(raw)
            after = {c: (r, f) for c, r, f in gait.check(tmp)}
            ok = True
            for clip, (lag, turn) in todo.items():
                new = lag_of(after[clip][0])
                good = new is not None and abs((new - 180 + 180) % 360 - 180) < 30
                ok &= good
                fixed += good
                print(f"{s:14}{clip:28} arm behind leg {lag:4.0f}° -> {new if new is None else round(new):>4}°   {'ok' if good else 'NOT FIXED'}")
            if write and ok:
                os.replace(tmp, path)
            else:
                os.remove(tmp)
    print(f"{fixed} clips fixed{'' if write else ' (report only, add --write)'}, {fine} already opposite, {skipped} skipped (acted or one-armed)")


if __name__ == "__main__":
    main()
