#!/usr/bin/env python3
"""Does tools/audit/linefree.py still do exactly what PageWarp.EraseLines does?

Compiles the eraser straight out of unity/Assets/DoodLive/Scripts/PageWarp.cs (with two tiny UnityEngine stubs),
runs it on each story's demo-colored.png and compares every byte with the Python copy.

  menv python tools/audit/eraser_check.py [story ...]        (needs dotnet 8; default: every pack with a demo sheet)
"""
import glob, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import linefree

SRC = "unity/Assets/DoodLive/Scripts/PageWarp.cs"
HARNESS = r'''
using System; using System.IO;
namespace UnityEngine {
    public struct Color32 { public byte r, g, b, a; public Color32(byte r, byte g, byte b, byte a) { this.r = r; this.g = g; this.b = b; this.a = a; } }
    public static class Mathf { public static int Max(int a, int b) => Math.Max(a, b); public static int Min(int a, int b) => Math.Min(a, b); }
}
namespace Check {
    using UnityEngine;
    static class PageWarp {
//SNIPPET
        static int Main(string[] a) {
            for (int k = 0; k + 3 < a.Length; k += 4) {
                int W = int.Parse(a[k + 1]), H = int.Parse(a[k + 2]);
                var raw = File.ReadAllBytes(a[k]); var px = new Color32[W * H];
                for (int i = 0; i < W * H; i++) px[i] = new Color32(raw[3 * i], raw[3 * i + 1], raw[3 * i + 2], 255);
                var o = EraseLines(px, W, H); var b = new byte[W * H * 3];
                for (int i = 0; i < W * H; i++) { b[3 * i] = o[i].r; b[3 * i + 1] = o[i].g; b[3 * i + 2] = o[i].b; }
                File.WriteAllBytes(a[k + 3], b);
            }
            Console.WriteLine("FillKeep=" + FillKeep);
            return 0;
        }
    }
}
'''
CSPROJ = '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework><Nullable>disable</Nullable></PropertyGroup></Project>'


def main():
    stories = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(os.path.dirname(p))) for p in glob.glob("assets/*/sheet/demo-colored.png"))
    cs = open(SRC, encoding="utf-8").read()
    start = cs.index("        /// <summary>Dark ink at least")
    snippet = cs[start:cs.rindex("    }\n}")]
    with tempfile.TemporaryDirectory() as tmp:
        open(f"{tmp}/Program.cs", "w").write(HARNESS.replace("//SNIPPET", snippet))
        open(f"{tmp}/check.csproj", "w").write(CSPROJ)
        b = subprocess.run(["dotnet", "build", f"{tmp}/check.csproj", "-nologo", "-v", "q", "-o", f"{tmp}/bin"], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stdout[-2000:] + b.stderr[-2000:])
        args, ims = [], {}
        for s in stories:
            im = np.array(Image.open(f"assets/{s}/sheet/demo-colored.png").convert("RGB"))
            ims[s] = im
            im.tofile(f"{tmp}/{s}.rgb")
            args += [f"{tmp}/{s}.rgb", str(im.shape[1]), str(im.shape[0]), f"{tmp}/{s}.out"]
        r = subprocess.run(["dotnet", f"{tmp}/bin/check.dll", *args], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stdout + r.stderr)
        keep = int(r.stdout.strip().split("=")[1])
        bad = 0
        for s in stories:
            cs_out = np.fromfile(f"{tmp}/{s}.out", np.uint8).reshape(ims[s].shape)
            py_out = linefree.erase_lines(ims[s].astype(np.int32), keep=keep)[0].astype(np.uint8)
            diff = int((cs_out != py_out).any(2).sum())
            bad += diff > 0
            print(f"{s:14} {'same' if diff == 0 else f'DIFFERENT in {diff} pixels'}")
        print(f"PageWarp.FillKeep = {keep}; linefree.KEEP default = {linefree.KEEP}" + ("" if keep == linefree.KEEP else "  <-- not the same value"))
        sys.exit(1 if bad or keep != linefree.KEEP else 0)


if __name__ == "__main__":
    main()
