#!/usr/bin/env python3
"""One colour per painted area on the back and sides of a kit character (the David & Goliath rule, LESSONS L51).

Kit characters take UV0 from the front drawing for every face; `fix_uvs_by_id` then moves each corner that lands on
the wrong area to the nearest pixel of its own. On the back that gives every little face its own texel: a mosaic as
soon as the colouring is not perfectly even. David's builder (`dg_build.one_sided_uvs`) gives every face that does
not look at the viewer ONE constant UV deep inside its area instead. This tool does the same to finished GLBs,
without Blender and without re-exporting: skin, clips and every other accessor stay byte-identical; only the meshes
that change get new vertex data (a vertex shared by a front face and a back face is split).

  menv python tools/story/flat_backs.py <story> [<story> ...]            report only
  menv python tools/story/flat_backs.py <story> --write                  rewrite assets/<story>/{model,anim}/<cast>.glb

A face is "back" when its rest-pose normal has n.front <= 0.22 (front = the side the face decal is on). Its area is
read from the pack's front ID render (`model/id_characters_2x.png`); the constant UV is the pixel of that area's
connected part that is farthest from its outline and from printed lines. Running it twice changes nothing.
"""
import json, os, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "audit"))
import linefree

NZ_FRONT = 0.22
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(self, path):
        b = open(path, "rb").read()
        assert b[:4] == b"glTF", path
        n = struct.unpack("<I", b[12:16])[0]
        self.json = json.loads(b[20:20 + n])
        m = struct.unpack("<I", b[20 + n:24 + n])[0]
        self.bin = b[28 + n:28 + n + m]
        self.new = {}                                   # accessor index -> numpy array that replaces it

    def read(self, ai):
        if ai in self.new:
            return self.new[ai]
        a = self.json["accessors"][ai]
        dt, nc = CT[a["componentType"]], NC[a["type"]]
        if "bufferView" in a:
            arr = self._view(a["bufferView"], a.get("byteOffset", 0), dt, a["count"] * nc, nc).reshape(a["count"], nc).copy()
        else:
            arr = np.zeros((a["count"], nc), dt)
        if "sparse" in a:                               # morph targets: only the vertices that move are stored
            sp = a["sparse"]
            idx = self._view(sp["indices"]["bufferView"], sp["indices"].get("byteOffset", 0), CT[sp["indices"]["componentType"]], sp["count"], 1)
            val = self._view(sp["values"]["bufferView"], sp["values"].get("byteOffset", 0), dt, sp["count"] * nc, nc).reshape(sp["count"], nc)
            arr[idx.astype(np.int64)] = val
        return arr

    def _view(self, bvi, extra, dt, n, nc):
        bv = self.json["bufferViews"][bvi]
        assert "byteStride" not in bv or bv["byteStride"] == np.dtype(dt).itemsize * nc, "interleaved"
        return np.frombuffer(self.bin, dt, n, bv.get("byteOffset", 0) + extra)

    def save(self, path):
        g = self.json
        views, chunks, pos = [], [], 0
        remap = {}

        def add(data, target=None):
            nonlocal pos
            pad = (-pos) % 4
            if pad:
                chunks.append(b"\0" * pad); pos += pad
            v = {"buffer": 0, "byteOffset": pos, "byteLength": len(data)}
            if target:
                v["target"] = target
            views.append(v); chunks.append(data); pos += len(data)
            return len(views) - 1

        used = {}                                       # old bufferView -> accessors still reading it
        for ai, a in enumerate(g["accessors"]):
            if ai in self.new:
                continue
            if "bufferView" in a:
                used.setdefault(a["bufferView"], []).append(ai)
            if "sparse" in a:
                used.setdefault(a["sparse"]["indices"]["bufferView"], []); used.setdefault(a["sparse"]["values"]["bufferView"], [])
        for im in g.get("images", []):
            if "bufferView" in im:
                used.setdefault(im["bufferView"], [])
        for old, bv in enumerate(g["bufferViews"]):
            if old in used:
                o = bv.get("byteOffset", 0)
                remap[old] = add(self.bin[o:o + bv["byteLength"]], bv.get("target"))
                if "byteStride" in bv:
                    views[-1]["byteStride"] = bv["byteStride"]
        for ai, a in enumerate(g["accessors"]):
            if ai in self.new:
                arr = self.new[ai]
                old_target = g["bufferViews"][a["bufferView"]].get("target") if "bufferView" in a else None
                a.pop("sparse", None)                   # written out dense
                a["bufferView"] = add(np.ascontiguousarray(arr).tobytes(), old_target)
                a["byteOffset"] = 0
                a["count"] = int(arr.shape[0])
                a["componentType"] = next(k for k, v in CT.items() if v == arr.dtype.type)
                if "min" in a:
                    a["min"] = [float(x) if arr.dtype == np.float32 else int(x) for x in arr.min(0)]
                    a["max"] = [float(x) if arr.dtype == np.float32 else int(x) for x in arr.max(0)]
            else:
                if "bufferView" in a:
                    a["bufferView"] = remap[a["bufferView"]]
                if "sparse" in a:
                    for k in ("indices", "values"):
                        a["sparse"][k]["bufferView"] = remap[a["sparse"][k]["bufferView"]]
        for im in g.get("images", []):
            if "bufferView" in im:
                im["bufferView"] = remap[im["bufferView"]]
        g["bufferViews"] = views
        blob = b"".join(chunks)
        blob += b"\0" * ((-len(blob)) % 4)
        g["buffers"] = [{"byteLength": len(blob)}]
        js = json.dumps(g, separators=(",", ":")).encode()
        js += b" " * ((-len(js)) % 4)
        with open(path, "wb") as f:
            f.write(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(blob)))
            f.write(struct.pack("<I", len(js)) + b"JSON" + js)
            f.write(struct.pack("<I", len(blob)) + b"BIN\0" + blob)


class Areas:
    """The pack's front ID render: which painted area a UV lands on, and one safe pixel deep inside each area."""

    def __init__(self, story):
        meta = json.load(open(f"assets/{story}/model/id_characters_2x.json"))
        img = np.array(Image.open(f"assets/{story}/model/id_characters_2x.png").convert("RGBA"))
        self.H, self.W = img.shape[:2]
        key = img[..., 0].astype(np.int64) * 65536 + img[..., 1].astype(np.int64) * 256 + img[..., 2]
        alpha = img[..., 3] > 127
        self.chars = sorted({e["char"] for e in meta["ids"]})
        demo = np.array(Image.open(f"assets/{story}/sheet/demo-colored.png").convert("RGB").resize((self.W, self.H), Image.NEAREST)).astype(np.int32)
        ink = linefree.is_ink(demo)
        line = ndimage.binary_dilation(ink & ~linefree.fills(ink, linefree.KEEP * 2), iterations=4)   # 2x render
        self.comp = np.zeros((self.H, self.W), np.int32)        # 0 = nothing, else a part of one area
        self.owner, self.anchor = {}, {}
        n = 0
        for e in meta["ids"]:
            m = (key == e["rgb"][0] * 65536 + e["rgb"][1] * 256 + e["rgb"][2]) & alpha
            lab, k = ndimage.label(m)
            for c in range(1, k + 1):
                part = lab == c
                if part.sum() < 12:
                    continue
                n += 1
                self.comp[part] = n
                self.owner[n] = (e["char"], e.get("part", ""), e["region"])
                safe = part & ~line
                d = ndimage.distance_transform_edt(safe if safe.sum() >= 4 else part)
                y, x = np.unravel_index(int(d.argmax()), d.shape)
                self.anchor[n] = ((x + 0.5) / self.W, (y + 0.5) / self.H, float(d.max()))

        # a sliver (its safest pixel is under 3 px, at 1x, from an outline or a line) borrows the anchor of the
        # deepest part of the same character and region: sampled on its own it lands on ink
        deep = {}
        for k, a in self.anchor.items():
            key = (self.owner[k][0], self.owner[k][2])
            if key not in deep or a[2] > self.anchor[deep[key]][2]:
                deep[key] = k
        for k, a in list(self.anchor.items()):
            d = deep[(self.owner[k][0], self.owner[k][2])]
            if a[2] < 6 and self.anchor[d][2] >= 6:
                self.anchor[k] = self.anchor[d][:2] + (a[2],)

    def at(self, uv, flip):
        x = np.clip((uv[:, 0] * self.W).astype(int), 0, self.W - 1)
        v = 1.0 - uv[:, 1] if flip else uv[:, 1]
        y = np.clip((v * self.H).astype(int), 0, self.H - 1)
        return self.comp[y, x]


def flatten(glb, areas, char, report):
    g = glb.json
    uses = {}                                           # accessor -> how many primitives read it
    for mesh in g["meshes"]:
        for prim in mesh["primitives"]:
            for ai in list(prim["attributes"].values()) + [prim.get("indices")] + [v for t in prim.get("targets", []) for v in t.values()]:
                uses[ai] = uses.get(ai, 0) + 1
    for mesh in g["meshes"]:
        if "eye" in mesh.get("name", "").lower():       # eyes, eyelids, eye lines: their own shader and UVs
            continue
        for prim in mesh["primitives"]:
            at = prim["attributes"]
            if "TEXCOORD_0" not in at or prim.get("mode", 4) != 4 or "indices" not in prim:
                continue
            P = glb.read(at["POSITION"]).astype(np.float64)
            uv = glb.read(at["TEXCOORD_0"]).astype(np.float64)
            tri = glb.read(prim["indices"]).reshape(-1, 3).astype(np.int64)
            fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
            ln = np.linalg.norm(fn, axis=1)
            ok = ln > 1e-14
            nz = np.where(ok, fn[:, 2] / np.maximum(ln, 1e-14), 1.0)
            # which way is v? glTF says v = 0 is the top row; use whichever puts more corners on this character
            own = np.array([k for k, o in areas.owner.items() if o[0] == char])
            hits = [np.isin(areas.at(uv, f), own).mean() for f in (False, True)]
            flip = hits[1] > hits[0]
            cen = (uv[tri[:, 0]] + uv[tri[:, 1]] + uv[tri[:, 2]]) / 3
            comp = areas.at(cen, flip)
            for c in range(3):                           # a centroid on a line or outside: fall back to a corner
                miss = ~np.isin(comp, own)
                comp[miss] = areas.at(uv[tri[miss, c]], flip)
            mine = np.isin(comp, own)
            # done already = all three corners sit on the anchor of their area part (a face with one constant UV somewhere
            # else in the area is NOT done: the kit gives each such face its own texel, which is the mosaic)
            want = np.zeros((len(tri), 2))
            for c in np.unique(comp[mine]):
                a = areas.anchor[int(c)]
                want[comp == c] = (a[0], 1.0 - a[1] if flip else a[1])
            flat_already = mine & (np.abs(uv[tri] - want[:, None, :]).max((1, 2)) < 2e-6)
            back = ok & (nz <= NZ_FRONT) & mine & ~flat_already
            away = ok & (nz <= NZ_FRONT)
            report.append((mesh.get("name", "?"), len(tri), int(away.sum()), int(back.sum()), round(float(max(hits)), 3),
                           int((away & flat_already).sum()), int((away & ~mine & ~flat_already).sum())))
            if not back.any():
                continue
            # split: one new vertex per (old vertex, area part) used by a back face
            bt = np.nonzero(back)[0]
            pairs = np.stack([tri[bt].reshape(-1), np.repeat(comp[bt], 3)], 1)
            uniq, inv = np.unique(pairs, axis=0, return_inverse=True)
            base = len(P)
            new_tri = tri.copy()
            new_tri[bt] = (base + inv).reshape(-1, 3)
            src = uniq[:, 0]
            anchors = np.array([areas.anchor[int(c)][:2] for c in uniq[:, 1]])
            if flip:
                anchors[:, 1] = 1.0 - anchors[:, 1]
            def own(holder, key):
                """The accessor behind holder[key], as one this primitive may rewrite (a shared one is copied first)."""
                ai = holder[key]
                if uses.get(ai, 0) > 1:
                    uses[ai] -= 1
                    g["accessors"].append(json.loads(json.dumps(g["accessors"][ai])))
                    data = glb.read(ai)
                    ai = holder[key] = len(g["accessors"]) - 1
                    glb.new[ai] = data
                    uses[ai] = 1
                return ai

            slots = [(at, k) for k in at] + [(t, k) for t in prim.get("targets", []) for k in t]
            for holder, k in slots:
                ai = own(holder, k)
                arr = glb.read(ai)
                add = anchors.astype(arr.dtype) if (holder is at and k == "TEXCOORD_0") else arr[src].copy()
                glb.new[ai] = np.concatenate([arr, add], 0)
            total = base + len(src)
            idx_t = np.uint16 if total < 65535 else np.uint32
            glb.new[own(prim, "indices")] = new_tri.reshape(-1, 1).astype(idx_t)
            report[-1] = report[-1] + (len(src),)


def main():
    write = "--write" in sys.argv
    stories = [a for a in sys.argv[1:] if not a.startswith("--")]
    for story in stories:
        areas = Areas(story)
        thin = [(areas.owner[k], round(a[2] / 2, 1)) for k, a in areas.anchor.items() if a[2] < 6]
        print(f"== {story}: {len(areas.anchor)} painted parts for {', '.join(areas.chars)}" + (f"; thin (< 3 px deep at 1x): {len(thin)}" if thin else ""))
        for char in areas.chars:
            for folder in ("model", "anim"):
                path = f"assets/{story}/{folder}/{char}.glb"
                if not os.path.exists(path):
                    continue
                glb = Glb(path)
                rep = []
                flatten(glb, areas, char, rep)
                for r in rep:
                    extra = f", +{r[7]} vertices" if len(r) > 7 else ""
                    print(f"   {folder}/{char}.glb {r[0]:22} {r[1]:6} faces, {r[2]:6} look away: {r[5]:6} flat already, {r[3]:6} to flatten, "
                          f"{r[6]:5} not on an own area{extra}")
                if write and glb.new:
                    glb.save(path)
    if not write:
        print("report only; add --write to rewrite the GLBs")


if __name__ == "__main__":
    main()
