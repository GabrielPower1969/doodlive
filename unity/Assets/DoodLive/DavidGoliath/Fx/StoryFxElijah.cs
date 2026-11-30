// Elijah and the Fire from Heaven (story pack `elijah`, docs/elijah/FX.md) effects. Same engine as the earlier packs: every
// effect is a pure function of (time, anchor, camera, seed) drawn by DGFxInstance, played through DGFx.Play(id, at, dur)
// and registered in FxLibrary after the earlier packs (an existing id is never replaced), through the manifest
// `fx.class` = ElijahFx. New: altar_fire (the fire from heaven on the Lord's altar), steam_puff (the water in the trench
// boiling away as white steam). Aliases (manifest): fire_from_heaven -> descend_light, altar_flash -> hit_flash.
// Only managed UnityEngine value types are used here (no engine calls), so the off-Unity preview harness runs it
// (Preview~/run.sh elijah).
// Child-friendly rules as before: warm and wonderful, never scary; no strobe, no cold flash; the fire burns only on the
// altar (it licks up the water, nobody is near it), and the steam is soft and white.
using UnityEngine;
using static DoodLive.DavidGoliath.FxMath;

namespace DoodLive.DavidGoliath
{
    /// <summary>Elijah registry and palette (docs/elijah/CONTRACT.md §8, DESIGN.md §3-§4).</summary>
    public static class ElijahFx
    {
        internal static FxDef[] Defs => new FxDef[] { new ElAltarFire(), new ElSteamPuff() };

        internal static readonly Color Red = new Color32(0xF2, 0x6B, 0x3A, 255), Amber = new Color32(0xF7, 0xA2, 0x3A, 255),
                                       Gold = new Color32(0xFF, 0xD4, 0x5E, 255), White = new Color32(0xFF, 0xF8, 0xE2, 255);
        internal static readonly Color Steam = new Color32(0xF4, 0xF7, 0xFA, 255), SteamShade = new Color32(0xD8, 0xE2, 0xEA, 255);

        // the Lord's altar (pipeline/el_carmel.py): the pivot sits on top of the twelve stones; the wood is 0.13 x 0.072
        internal static readonly Vector3 AltarTop = new Vector3(0.22f, 0.092f, -0.30f);
        internal const float WoodW = 0.13f, WoodD = 0.072f;
        internal const float TrenchR = 0.110f;          // the middle of the channel

        /// <summary>The anchor, or the fallback when the anchor sits at the stage origin (node missing).</summary>
        internal static Vector3 NodeOr(Vector3 p, Vector3 fallback) =>
            p.x * p.x + p.z * p.z < 0.03f * 0.03f && Mathf.Abs(p.y) < 0.03f ? fallback : p;
    }

    // ------------------------------------------------------------------ S10-S11: the fire from heaven on the altar (loop)
    /// <summary>
    /// The fire on the Lord's altar (node = carmel.lordAltar, its pivot on top of the stones; stays where it started).
    /// 0-1.2 s: the fire roars up high (up to ~0.30 above the stones) out of the beam, then settles into a big steady blaze
    /// over the wood (~0.12-0.18 tall): a row of amber-to-gold tongues, back ones first, a white-gold heart, a warm pool of
    /// light on the page, a soft glow behind, sparks drifting up. Ends with a 1.5 s fade (dur from the timeline).
    /// </summary>
    public sealed class ElAltarFire : FxDef
    {
        public override string Id => "altar_fire";
        public override float DefaultDur => 12f;
        public override bool Follow => false;
        public override float ShakeAmp => 0.003f;
        public override float ShakeDur => 0.4f;

        public override void Emit(FxCtx c, FxBatch b)
        {
            float env = Env(c.t, c.dur, 0.25f, 1.5f);
            if (env <= 0) return;
            Vector3 o = ElijahFx.NodeOr(c.start, ElijahFx.AltarTop);
            float t = c.t;
            float roar = 1f + 1.1f * (1 - Smooth(0.2f, 1.4f, t)) * Smooth(0f, 0.25f, t);   // the first big flare
            float br = 0.94f + 0.04f * Mathf.Sin(t * 1.9f) + 0.02f * Mathf.Sin(t * 4.7f + 1f);
            Vector3 toCam = (c.camPos - o).normalized;
            Vector3 flatCam = c.ToCamFlat(o);

            // light: a warm pool on the page round the altar, a wide faint one, a glow behind the flames
            b.Sprite(FxCtx.Ground(o, 0.006f), 0.46f * br, A(ElijahFx.Gold, 0.30f * env), DGFxPaint.SoftDot, 0, false, FxFace.Ground);
            b.Sprite(FxCtx.Ground(o, 0.007f), 0.80f, A(ElijahFx.Amber, 0.12f * env * br), DGFxPaint.SoftDot, 0, true, FxFace.Ground);
            b.Sprite(o - toCam * 0.06f + Vector3.up * (0.07f * roar), 0.36f * br * roar, A(ElijahFx.Amber, 0.40f * env), DGFxPaint.SoftDot, 0, false);
            b.Sprite(o - toCam * 0.03f + Vector3.up * (0.05f * roar), 0.22f * br * roar, A(ElijahFx.Gold, 0.35f * env), DGFxPaint.SoftDot, 0, true);

            // tongues over the whole wood: a 5 x 2 grid of bases, sorted back to front
            const int nx = 5, nz = 2, n = nx * nz;
            for (int j = 0; j < n; j++)
            {
                Vector3 off = Base(c, j, nx, nz);
                ExodusFx.SortKey[j] = -Vector3.Dot(off, flatCam);
            }
            ExodusFx.SortBackToFront(n);
            for (int q = 0; q < n; q++)
            {
                int j = ExodusFx.SortIdx[q];
                Vector3 bs = o + Base(c, j, nx, nz) + Vector3.up * 0.012f;
                float mid = 1f - Mathf.Abs((j % nx) - (nx - 1) * 0.5f) / (nx * 0.5f);          // taller in the middle
                float hgt = Mathf.Lerp(0.08f, 0.15f, mid) * Mathf.Lerp(0.85f, 1.15f, FxRand.H(c.seed, j, 4)) * roar;
                Color baseCol = (j % 3 == 0) ? ElijahFx.Red : ElijahFx.Amber;
                ExodusFx.Tongue(b, c, bs, t + j * 0.7f, hgt, Mathf.Lerp(0.026f, 0.036f, FxRand.H(c.seed, j, 5)), baseCol,
                                ElijahFx.Gold, 1.3f * j, 0.88f * env);
            }
            // the heart: a tall white-gold tongue and a bright core, in front
            ExodusFx.Tongue(b, c, o + toCam * 0.012f + Vector3.up * 0.010f, t, 0.13f * roar, 0.048f, ElijahFx.Gold, ElijahFx.White, 0.4f, 0.95f * env);
            ExodusFx.Tongue(b, c, o + toCam * 0.018f + Vector3.up * 0.012f, t, 0.07f * roar, 0.026f, ElijahFx.White, Color.white, 2.9f, env);
            b.Sprite(o + Vector3.up * 0.03f + toCam * 0.025f, 0.12f * br * roar, A(ElijahFx.Gold, 0.40f * env), DGFxPaint.SoftDot, 0, true);

            // sparks: rising, drifting, winking out
            for (int i = 0; i < 14; i++)
            {
                float period = Mathf.Lerp(1.6f, 2.6f, FxRand.H(c.seed, i, 10));
                float ph = c.t / period + FxRand.H(c.seed, i, 11);
                float a = ph - Mathf.Floor(ph);
                int cyc = (int)Mathf.Floor(ph);
                Vector3 s0 = o + new Vector3((FxRand.H(c.seed, i * 13 + cyc, 12) - 0.5f) * ElijahFx.WoodW, 0.02f,
                                             (FxRand.H(c.seed, i * 13 + cyc, 13) - 0.5f) * ElijahFx.WoodD);
                float rise = Mathf.Lerp(0.18f, 0.32f, FxRand.H(c.seed, i * 13 + cyc, 14)) * (0.8f + 0.2f * roar);
                Vector3 p = s0 + Vector3.up * (rise * a) + c.camRight * (0.016f * Mathf.Sin(a * 6f + i));
                float al = Sat(a * 5f) * (1 - a) * env;
                Color col = i % 2 == 0 ? ElijahFx.White : ElijahFx.Gold;
                b.Sprite(p, 0.013f * (1 - 0.6f * a) + 0.004f, A(col, al), DGFxPaint.Sparkle, a * 2f + i, false);
            }
        }

        static Vector3 Base(FxCtx c, int j, int nx, int nz)
        {
            int ix = j % nx, iz = j / nx;
            float x = ((ix + 0.5f) / nx - 0.5f) * ElijahFx.WoodW * 0.95f;
            float z = ((iz + 0.5f) / nz - 0.5f) * ElijahFx.WoodD * 0.8f;
            return new Vector3(x + 0.006f * FxRand.Signed(c.seed, j, 1), 0, z + 0.006f * FxRand.Signed(c.seed, j, 2));
        }
    }

    // ------------------------------------------------------------------ S10: the water in the trench boils away
    /// <summary>
    /// White steam from the trench ring as the fire licks up the water (node = carmel.trench, the ring's centre; stays where
    /// it started). Soft white puffs rise all round the ring (front ones drawn last), swell and drift up, thinning out;
    /// strongest in the first second, gone by the end. A pale shadowed underside keeps them readable on the light page.
    /// </summary>
    public sealed class ElSteamPuff : FxDef
    {
        public override string Id => "steam_puff";
        public override float DefaultDur => 2.5f;
        public override bool Follow => false;

        public override void Emit(FxCtx c, FxBatch b)
        {
            float env = Env(c.t, c.dur, 0.1f, 0.8f);
            if (env <= 0) return;
            Vector3 o = ElijahFx.NodeOr(c.start, ElijahFx.AltarTop);
            Vector3 g = FxCtx.Ground(o, 0.006f);
            Vector3 flatCam = c.ToCamFlat(o);
            const int n = 22;
            float span = Mathf.Max(0.4f, c.dur - 0.6f);                       // puffs keep starting until here
            // the back of the ring first, the front last
            for (int pass = 0; pass < 2; pass++)
                for (int i = 0; i < n; i++)
                {
                    float ang = Tau * (i + 0.5f * FxRand.H(c.seed, i, 0)) / n;
                    Vector3 rim = Flat(ang, ElijahFx.TrenchR);
                    bool isBack = Vector3.Dot(rim, flatCam) < 0;
                    if ((pass == 0) != isBack) continue;
                    for (int k = 0; k < 2; k++)
                    {
                        float t0 = span * FxRand.H(c.seed, i, 1 + k) * (k == 0 ? 0.45f : 1f);
                        float life = Mathf.Lerp(1.0f, 1.5f, FxRand.H(c.seed, i, 3 + k));
                        float a = (c.t - t0) / life;
                        if (a <= 0 || a >= 1) continue;
                        float e = OutCubic(a);
                        Vector3 p = g + rim + Vector3.up * (0.010f + 0.16f * e) + c.camRight * (0.012f * Mathf.Sin(a * 4f + i));
                        float size = Mathf.Lerp(0.030f, 0.085f, e) * Mathf.Lerp(0.8f, 1.2f, FxRand.H(c.seed, i, 5 + k));
                        float al = 0.85f * Sat(a * 6f) * Mathf.Pow(1 - a, 1.3f) * env;
                        b.Sprite(p - Vector3.up * size * 0.12f, size * 1.05f, A(ElijahFx.SteamShade, al * 0.7f), DGFxPaint.Puff,
                                 FxRand.H(c.seed, i, 7) * Tau, false);
                        b.Sprite(p, size, A(ElijahFx.Steam, al), DGFxPaint.Puff, FxRand.H(c.seed, i, 8) * Tau + a, false);
                    }
                }
        }
    }
}
