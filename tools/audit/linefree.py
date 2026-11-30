"""Python copy of PageWarp.EraseLines + IsInk (unity/Assets/DoodLive/Scripts/PageWarp.cs), applied to each story's
demo-colored.png, so offline renders show what the app shows. Keep the two in step: if they drift, the audit lies.

  menv python tools/audit/linefree.py <out dir> <story> [<story> ...]
  LINEFREE_KEEP=0  the eraser as it was until 2026-11-30: every dark, grey-ish pixel is ink (dark hair and beards too)
  LINEFREE_KEEP=3  (default, = PageWarp.FillKeep) ink that survives an opening with a (2k+1)^2 square is a painted
                   fill, not a line, and is kept; only the thin strokes are erased
"""
import os, sys, numpy as np
from PIL import Image

KEEP = int(os.environ.get("LINEFREE_KEEP", "3"))
RADIUS = 4


def is_ink(im):
    mx, mn = im.max(2), im.min(2)
    return (mx < 175) & (mx - mn < 45)


def window_sum(mask, k):
    """Number of set pixels in the (2k+1)^2 window, the window clamped to the image; also the window's area."""
    H, W = mask.shape
    S = np.zeros((H + 1, W + 1), np.int64)
    S[1:, 1:] = mask.astype(np.int64).cumsum(0).cumsum(1)
    y0 = np.clip(np.arange(H) - k, 0, H)[:, None]; y1 = np.clip(np.arange(H) + k + 1, 0, H)[:, None]
    x0 = np.clip(np.arange(W) - k, 0, W)[None, :]; x1 = np.clip(np.arange(W) + k + 1, 0, W)[None, :]
    return S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0], (y1 - y0) * (x1 - x0)


def fills(ink, k):
    """Ink that is part of a painted area at least 2k+1 pixels across (morphological opening, kept inside the ink)."""
    if k <= 0:
        return np.zeros_like(ink)
    n, area = window_sum(ink, k)
    core = n == area
    m, _ = window_sum(core, k)
    return ink & (m > 0)


NEAR_FILL = os.environ.get("LINEFREE_NEAR_FILL", "0") == "1"   # tried 2026-11-30: no visible gain, not in PageWarp


def erase_lines(im, keep=KEEP, radius=RADIUS, near_fill=NEAR_FILL):
    """near_fill (experiment, NOT in PageWarp: a line next to a kept dark fill takes the fill's colour, the first one met going
    outwards; otherwise the brightest colour around). Without it the thin tips and the outline of a dark beard take
    the skin or the paper next to them and leave pale flecks."""
    H, W, _ = im.shape
    ink = is_ink(im)
    fill = fills(ink, keep)
    line = ink & ~fill
    ssum = im.sum(2)
    best = np.full((H, W), -1); res = im.copy()
    got_fill = np.zeros((H, W), bool)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    for r in range(1, radius + 1):          # same order as the C# loops: ties go to the first candidate
        for dx, dy in dirs:
            sx, sy = dx * r, dy * r
            cand = np.full((H, W), -1); col = np.zeros_like(im); cfill = np.zeros((H, W), bool)
            ys = slice(max(0, -sy), min(H, H - sy)); xs = slice(max(0, -sx), min(W, W - sx))
            yt = slice(max(0, sy), min(H, H + sy)); xt = slice(max(0, sx), min(W, W + sx))
            cand[ys, xs] = np.where(~line[yt, xt], ssum[yt, xt], -1); col[ys, xs] = im[yt, xt]; cfill[ys, xs] = fill[yt, xt]
            if near_fill:
                first = line & cfill & ~got_fill
                res[first] = col[first]; got_fill |= first
                best = np.where(first, np.maximum(best, 0), best)
            better = line & ~got_fill & (cand > best)
            best = np.where(better, cand, best); res[better] = col[better]
    return res, ink, line, best


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    print(f"keep = {KEEP}")
    print(f"{'story':14}{'ink %':>7}{'kept as fill %':>15}{'erased %':>9}{'line left %':>12}")
    for s in sys.argv[2:]:
        im = np.array(Image.open(f"assets/{s}/sheet/demo-colored.png").convert("RGB")).astype(np.int32)
        res, ink, line, best = erase_lines(im)
        Image.fromarray(res.astype(np.uint8)).save(f"{out}/{s}.png")
        print(f"{s:14}{100 * ink.mean():7.2f}{100 * (ink & ~line).mean():15.2f}{100 * (line & (best >= 0)).mean():9.2f}"
              f"{100 * (line & (best < 0)).mean():12.2f}")
