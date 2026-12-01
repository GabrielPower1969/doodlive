// Two suites added 2026-12-01 after the iPhone test (page not found, wrong colours):
//   reader  SheetReader.Probe: a camera copy the right way up and one with its rows reversed must both be read, at the
//           true corners, with the device's way up learnt; a frame without a sheet must read as nothing either way
//   page    PageWarp.ReadPage: the colours of the art rectangle it returns, against the page that was put in the
//           frame; again for a frame handed over upside down; and expected points that are far off must be reported
// Frames: make_synthetic.py OUT N SEED colour.  Buffers here are as the app has them: rows bottom-up, y up.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using DoodLive;
using DoodLive.Vision;
using UnityEngine;

static class Suites
{
    static string Root => Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../../"));
    static List<SheetSignature> Sigs() => SheetIdentifier.Parse(File.ReadAllText(Path.Combine(Root, "unity/Assets/DoodLive/Resources/sheet_signatures.json")));

    public static int Reader(string dir)
    {
        var sigs = Sigs();
        var truth = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "truth.json"))).RootElement;
        int pos = 0, neg = 0, falsePos = 0, wrong = 0; var ok = new int[2]; var fails = new List<string>();
        var seq = new ReadState(); int seqReads = 0;      // one "device" that always hands frames over upside down
        foreach (var e in truth.EnumerateArray())
        {
            string file = e.GetProperty("file").GetString();
            var (pgm, w, h) = Program.ReadPgm(Path.Combine(dir, file));
            SheetReader.FlipRows(pgm, w, h);                                   // file rows are top-down; the app's are bottom-up
            bool hasSheet = e.GetProperty("sheet").ValueKind != JsonValueKind.Null;
            if (hasSheet) pos++; else neg++;
            for (int variant = 0; variant < 2; variant++)                      // 0: right way up, 1: rows reversed
            {
                var full = (byte[])pgm.Clone(); if (variant == 1) SheetReader.FlipRows(full, w, h);
                var (small, sw, sh, k) = Program.Downscale(full, w, h, 360);
                var st = new ReadState();
                var m = SheetReader.Probe(small, sw, sh, () => full, w, h, k, sigs, st);
                if (!hasSheet) { if (m != null) { falsePos++; fails.Add($"{file} v{variant}: false positive {m.Sheet.Name} ncc {m.Ncc:0.00}"); } continue; }
                string name = e.GetProperty("sheet").GetString();
                if (m == null) { fails.Add($"{file} v{variant} {name}: not read"); continue; }
                if (st.FlipY != (variant == 1)) { fails.Add($"{file} v{variant} {name}: way up learnt wrong (flipY={st.FlipY})"); continue; }
                var gt = e.GetProperty("markers"); double tol = Math.Min(w, h) * 0.025, err = 0;
                for (int i = 0; i < 4; i++)
                {
                    double gx = gt[i][0].GetDouble(), gy = h - 1 - gt[i][1].GetDouble();
                    err = Math.Max(err, Math.Sqrt(Math.Pow(m.Points[i].X - gx, 2) + Math.Pow(m.Points[i].Y - gy, 2)));
                }
                string trueStory = sigs.Find(g => g.Name == name)?.Story ?? (name.StartsWith("david") ? "david-goliath" : "angel");
                if (m.Sheet.Story != trueStory) { wrong++; fails.Add($"{file} v{variant} {name}: WRONG STORY {m.Sheet.Name}"); continue; }
                if (err > tol) { fails.Add($"{file} v{variant} {name}: corner error {err:0.0}px (tol {tol:0.0})"); continue; }
                ok[variant]++;
            }
            if (hasSheet && !seq.Known)
            {   // the same device over several frames: every grab is turned by what was learnt so far
                var full = (byte[])pgm.Clone(); SheetReader.FlipRows(full, w, h);
                if (seq.FlipY) SheetReader.FlipRows(full, w, h);
                var (small, sw, sh, k) = Program.Downscale(full, w, h, 360);
                if (SheetReader.Probe(small, sw, sh, () => full, w, h, k, sigs, seq) != null) seqReads++;
            }
        }
        foreach (var f in fails) Console.WriteLine("  " + f);
        Console.WriteLine($"reader: sheets {pos}: read right way up {ok[0]}, read upside down {ok[1]}; wrong story {wrong}; no-sheet frames {neg}: false positives {falsePos}; " +
                          $"an upside-down device settled after {seqReads} reads (flipY={seq.FlipY}, settled={seq.Known})");
        bool pass = ok[0] >= pos * 0.95 && ok[1] >= pos * 0.95 && wrong == 0 && falsePos == 0 && seq.Known && seq.FlipY && seqReads <= 6;
        Console.WriteLine(pass ? "PASS" : "FAIL");
        return pass ? 0 : 1;
    }

    public static int Page(string dir)
    {
        var truth = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "truth.json"))).RootElement;
        var tplM = new Vector2[4]; for (int i = 0; i < 4; i++) tplM[i] = new Vector2((float)MarkerDetector.TemplateMarkers[i].X, (float)MarkerDetector.TemplateMarkers[i].Y);
        var a = MarkerDetector.TemplateArt; var art = new Rect((float)a[0], (float)a[1], (float)a[2], (float)a[3]);
        int pos = 0, offCaught = 0; var good = new int[2]; double errSum = 0, ctlSum = 0; int ctlN = 0; var fails = new List<string>();
        var rnd = new Random(3); byte[] prevArt = null;
        foreach (var e in truth.EnumerateArray())
        {
            if (e.GetProperty("sheet").ValueKind == JsonValueKind.Null) continue;
            string file = e.GetProperty("file").GetString(), stem = Path.GetFileNameWithoutExtension(file);
            var (rgb, w, h) = ReadPpm(Path.Combine(dir, stem + ".ppm")); var (want, _, _) = ReadPpm(Path.Combine(dir, stem + ".art.ppm"));
            pos++;
            var gt = e.GetProperty("markers"); var exp = new Vector2[4];
            float mpx = (float)(Math.Sqrt(Math.Pow(gt[1][0].GetDouble() - gt[0][0].GetDouble(), 2) + Math.Pow(gt[1][1].GetDouble() - gt[0][1].GetDouble(), 2)) / (1178 - 62) * 64);
            for (int i = 0; i < 4; i++)   // where the tracker thinks the markers are: the truth, off by up to 0.4 of a marker (the search window is 1.5 markers, a turned marker is 0.7 wide from its centre)
                exp[i] = new Vector2((float)(gt[i][0].GetDouble() + (rnd.NextDouble() * 2 - 1) * mpx * 0.4), (float)(h - 1 - gt[i][1].GetDouble() + (rnd.NextDouble() * 2 - 1) * mpx * 0.4));
            for (int variant = 0; variant < 2; variant++)
            {
                var frame = ToFrame(rgb, w, h); if (variant == 1) PageWarp.FlipRows(frame, w, h);
                var px = PageWarp.ReadPage(frame, w, h, exp, tplM, art, 256, out bool refined, out bool flipped, out _);
                if (px == null || !refined) { fails.Add($"{file} v{variant}: markers not found near the expected points"); continue; }
                if (flipped != (variant == 1)) { fails.Add($"{file} v{variant}: flipped={flipped}"); continue; }
                double err = Diff(px, want);
                if (variant == 0) { errSum += err; if (prevArt != null) { ctlSum += Diff(px, prevArt); ctlN++; } }
                if (err > 40) { fails.Add($"{file} v{variant}: colours off by {err:0} of 255 on average"); continue; }
                good[variant]++;
            }
            prevArt = want;
            // expected points a third of the screen away (a wrong pose): must come back as "not refined", not as a page
            var off = new Vector2[4]; for (int i = 0; i < 4; i++) off[i] = new Vector2(exp[i].x + w * 0.33f, exp[i].y + h * 0.2f);
            PageWarp.ReadPage(ToFrame(rgb, w, h), w, h, off, tplM, art, 64, out bool r2, out _, out _);
            if (!r2) offCaught++;
        }
        foreach (var f in fails) Console.WriteLine("  " + f);
        Console.WriteLine($"page: sheets {pos}: colours right {good[0]} (upside-down frame {good[1]}); average error {errSum / Math.Max(1, pos):0.0} of 255, " +
                          $"against a different page {ctlSum / Math.Max(1, ctlN):0.0}; a wrong pose was caught {offCaught} of {pos} times");
        bool pass = good[0] >= pos * 0.95 && good[1] >= pos * 0.95 && offCaught >= pos * 0.9;
        Console.WriteLine(pass ? "PASS" : "FAIL");
        return pass ? 0 : 1;
    }

    // mean absolute difference between the read texture (N x N, rows from the art's bottom) and the 64 x 64 truth (rows from the top)
    static double Diff(Color32[] px, byte[] want)
    {
        int N = (int)Math.Sqrt(px.Length), b = N / 64; double sum = 0;
        for (int gy = 0; gy < 64; gy++) for (int gx = 0; gx < 64; gx++)
        {
            double r = 0, g = 0, bl = 0;
            for (int y = 0; y < b; y++) for (int x = 0; x < b; x++) { var c = px[(N - 1 - (gy * b + y)) * N + gx * b + x]; r += c.r; g += c.g; bl += c.b; }
            int n = b * b, i = (gy * 64 + gx) * 3;
            sum += Math.Abs(r / n - want[i]) + Math.Abs(g / n - want[i + 1]) + Math.Abs(bl / n - want[i + 2]);
        }
        return sum / (64 * 64 * 3);
    }

    static Color32[] ToFrame(byte[] rgb, int w, int h)
    {
        var f = new Color32[w * h];
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { int i = (y * w + x) * 3; f[(h - 1 - y) * w + x] = new Color32(rgb[i], rgb[i + 1], rgb[i + 2], 255); }
        return f;
    }

    static (byte[], int, int) ReadPpm(string path)
    {
        var b = File.ReadAllBytes(path); int i = 0; var v = new int[3]; int f = 0;
        while (b[i] != (byte)' ' && b[i] != (byte)'\n') i++;
        while (f < 3) { i++; int n = 0; while (b[i] >= '0' && b[i] <= '9') { n = n * 10 + (b[i] - '0'); i++; } v[f++] = n; }
        var d = new byte[v[0] * v[1] * 3]; Buffer.BlockCopy(b, i + 1, d, 0, d.Length);
        return (d, v[0], v[1]);
    }
}
