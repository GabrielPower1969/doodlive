// Reads "which sheet, where" out of one camera copy, and finds out which way up this device hands the copy over.
// Pure C# (tests/vision). Rows of the buffers count up from the bottom (y up), as Unity's ReadPixels gives them.
//
// Why the probe: the corner markers look the same in a mirrored picture, but the title band does not, and the marker
// detector rejects a quad wound the wrong way. A camera copy with its rows reversed (iPhone, 2026-12-01) therefore
// found nothing at all, silently. Until a device's way up is settled, both are tried and the better title match wins.
using System;
using System.Collections.Generic;

namespace DoodLive.Vision
{
    public sealed class ReadState
    {
        public bool FlipY;      // the copy arrives upside down: turn every grab over
        public bool Known;      // settled (the same answer on three reads); no more probing
        internal int Votes;
        public void Reset() { FlipY = false; Known = false; Votes = 0; }
    }

    public static class SheetReader
    {
        public static void FlipRows(byte[] a, int w, int h)
        {
            var row = new byte[w];
            for (int y = 0; y < h / 2; y++)
            {
                Buffer.BlockCopy(a, y * w, row, 0, w); Buffer.BlockCopy(a, (h - 1 - y) * w, a, y * w, w); Buffer.BlockCopy(row, 0, a, (h - 1 - y) * w, w);
            }
        }

        /// <summary>The best title match among the candidates (points from the small frame, scale k to the full one).</summary>
        public static SheetMatch Best(byte[] full, int W, int H, List<MarkerResult> cands, double k, IList<SheetSignature> sigs)
        {
            SheetMatch best = null;
            foreach (var c in cands)
            {
                var p = new P2[4];
                for (int i = 0; i < 4; i++) p[i] = new P2((c.Points[i].X + 0.5) * k - 0.5, (c.Points[i].Y + 0.5) * k - 0.5);
                p = MarkerDetector.Refine(full, W, H, p, c.MarkerPx * k * 0.9);
                var m = SheetIdentifier.Identify(full, W, H, p, sigs, yDown: false);
                if (m != null && (best == null || m.Ncc > best.Ncc)) best = m;
            }
            return best;
        }

        /// <summary>Both ways up. `small` must already be turned by st.FlipY, and so must what `getFull` returns (it is
        /// only called when the small frame shows marker candidates: the full-size copy is the expensive part).
        /// The buffers are left the way that read, so later steps see an upright picture, and `st` learns from it.</summary>
        public static SheetMatch Probe(byte[] small, int sw, int sh, Func<byte[]> getFull, int W, int H, double k, IList<SheetSignature> sigs, ReadState st)
        {
            var ca = MarkerDetector.DetectTop(small, sw, sh, 6, 0.5, yDown: false);
            FlipRows(small, sw, sh);
            var cb = MarkerDetector.DetectTop(small, sw, sh, 6, 0.5, yDown: false);
            if (ca.Count == 0 && cb.Count == 0) { FlipRows(small, sw, sh); return null; }
            var full = getFull();
            var a = ca.Count > 0 ? Best(full, W, H, ca, k, sigs) : null;
            SheetMatch b = null;
            if (cb.Count > 0) { FlipRows(full, W, H); b = Best(full, W, H, cb, k, sigs); }
            bool flip = b != null && (a == null || b.Ncc > a.Ncc);
            if (!flip) { FlipRows(small, sw, sh); if (cb.Count > 0) FlipRows(full, W, H); }
            var best = flip ? b : a;
            if (best == null) return null;
            if (flip) { st.FlipY = !st.FlipY; st.Votes = 0; } else if (++st.Votes >= 3) st.Known = true;
            return best;
        }
    }
}
