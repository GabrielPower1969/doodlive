// Film mode (no AR) backdrop: a sky behind the stage instead of the old flat brown "table" (2026-12-03, owner: the
// brown looked wrong behind the sky and stars of 起初, LESSONS L65).
//
// A camera-space strip of quads just inside the far plane, drawn first (queue 1000, no depth write, so the whole stage
// draws over it). Each row's colour comes from the WORLD elevation of its view ray, so the horizon stays level while the
// story camera orbits and tilts: sky blue overhead -> pale at the horizon -> a warm haze below it (the far "ground"
// around the page). The stage tints recolour it with the play: sunset_glow -> dusk, night -> night sky, Esther-style
// dims -> darker (StoryTintStage.Tint / Level, StoryFxStage.Dim). Colours: DesignTokens.Film*.
using UnityEngine;
using DoodLive.DavidGoliath;

namespace DoodLive
{
    [DefaultExecutionOrder(200)]   // after StoryFxStage (0) and StoryTintStage (100): this frame's tint
    public sealed class FilmBackdrop : MonoBehaviour
    {
        const int Rows = 40;
        /// <summary>Where the pale band sits, in degrees of world elevation. Story cameras look down at the page, so a true
        /// horizon (0) left only pale haze above the page; 18 degrees lower, whatever shows above the page reads as sky
        /// (first phone test of creation's day two, 2026-12-03). make_covers.film_sky uses the same value.</summary>
        public const float HorizonDeg = -18f;
        Camera cam;
        GameObject quadGo;
        Mesh mesh;
        Material mat;
        Vector3[] v;
        Color[] col;

        /// <summary>Show the sky behind `camera` (film mode).</summary>
        public static void On(Camera camera)
        {
            if (!camera) return;
            var fb = camera.GetComponent<FilmBackdrop>();
            if (!fb) fb = camera.gameObject.AddComponent<FilmBackdrop>();
            fb.cam = camera;
            fb.enabled = true;
        }

        /// <summary>Hide it again (AR: the camera feed is the background).</summary>
        public static void Off(Camera camera)
        {
            var fb = camera ? camera.GetComponent<FilmBackdrop>() : null;
            if (fb) fb.enabled = false;
        }

        void OnEnable()
        {
            if (!cam) cam = GetComponent<Camera>();
            if (!quadGo) Build();
            if (quadGo) quadGo.SetActive(true);
            LateUpdate();
        }

        void OnDisable()
        {
            if (quadGo) quadGo.SetActive(false);
        }

        void OnDestroy()
        {
            if (quadGo) Destroy(quadGo);
            if (mesh) Destroy(mesh);
            if (mat) Destroy(mat);
        }

        void Build()
        {
            DGFxAssets.Ensure();
            if (!DGFxAssets.AlphaMat) return;
            mat = new Material(DGFxAssets.AlphaMat) { name = "FilmBackdrop", mainTexture = Texture2D.whiteTexture, renderQueue = 1000 };
            v = new Vector3[Rows * 2];
            col = new Color[Rows * 2];
            var uv = new Vector2[Rows * 2];
            for (int i = 0; i < uv.Length; i++) uv[i] = new Vector2(0.5f, 0.5f);
            var tri = new int[(Rows - 1) * 6];
            for (int r = 0; r < Rows - 1; r++)
            {
                int a = r * 2, k = r * 6;
                tri[k] = a; tri[k + 1] = a + 2; tri[k + 2] = a + 1;
                tri[k + 3] = a + 1; tri[k + 4] = a + 2; tri[k + 5] = a + 3;
            }
            mesh = new Mesh { name = "FilmBackdrop" };
            mesh.MarkDynamic();
            mesh.vertices = v; mesh.colors = col; mesh.uv = uv; mesh.triangles = tri;
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);   // never culled
            quadGo = new GameObject("FilmBackdrop") { hideFlags = HideFlags.DontSave };
            quadGo.transform.SetParent(transform, false);
            quadGo.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = quadGo.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
        }

        void LateUpdate()
        {
            if (!cam || !mesh) return;
            // the strip fills the view (10 % margin) just inside the far plane, in camera space
            float d = cam.farClipPlane * 0.9f;
            float hy = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * d * 1.1f, hx = hy * Mathf.Max(cam.aspect, 0.2f) * 1.1f;
            Palette(out Color top, out Color hor, out Color gnd);
            Color c0 = Color.white;
            for (int r = 0; r < Rows; r++)
            {
                float y = Mathf.Lerp(-hy, hy, r / (float)(Rows - 1));
                v[r * 2] = new Vector3(-hx, y, d); v[r * 2 + 1] = new Vector3(hx, y, d);
                float e = Mathf.Asin(Mathf.Clamp(transform.TransformDirection(new Vector3(0f, y, d).normalized).y, -1f, 1f))
                          * Mathf.Rad2Deg - HorizonDeg;
                Color c = e >= 0f ? Color.Lerp(hor, top, Smooth(e / 40f)) : Color.Lerp(hor, gnd, Smooth(-e / 12f));
                if (r == 0) c0 = c;
                col[r * 2] = col[r * 2 + 1] = DGFxAssets.Linear ? DGFxAssets.ToLinear(c) : c;
            }
            mesh.vertices = v; mesh.colors = col;
            cam.backgroundColor = c0;   // behind the strip's edges, if any
        }

        static float Smooth(float t) { t = Mathf.Clamp01(t); return t * t * (3f - 2f * t); }

        /// <summary>Day sky, moved toward dusk (warm tint) or night (cool tint) as far as the stage tint darkens the stage,
        /// then darkened by dims. StoryTintStage.Tint already carries its level. Scale: sunset_glow (1, .86, .66) is full
        /// dusk and night (.46, .54, .90) full night; mild tints only lean (dawn_glow ~0.3 dusk, sea_wind / hail ~0.3 night,
        /// the golden hour ~0.15 dusk). A first version sent any cool tint to full night: sea_wind turned day two slate.</summary>
        static void Palette(out Color top, out Color hor, out Color gnd)
        {
            top = DesignTokens.FilmSkyTop; hor = DesignTokens.FilmSkyHorizon; gnd = DesignTokens.FilmGround;
            if (StoryTintStage.Level > 0.001f)
            {
                Color t = StoryTintStage.Tint;
                float dark = 1f - (0.30f * t.r + 0.59f * t.g + 0.11f * t.b);
                float warm = Mathf.Clamp01((t.r - t.b) * 3f);
                float dusk = Mathf.Clamp01(dark / 0.12f) * warm, night = Mathf.Clamp01(dark / 0.44f) * (1f - warm);
                top = Color.Lerp(Color.Lerp(top, DesignTokens.FilmDuskTop, dusk), DesignTokens.FilmNightTop, night);
                hor = Color.Lerp(Color.Lerp(hor, DesignTokens.FilmDuskHorizon, dusk), DesignTokens.FilmNightHorizon, night);
                gnd = Color.Lerp(Color.Lerp(gnd, DesignTokens.FilmDuskGround, dusk), DesignTokens.FilmNightGround, night);
            }
            float dim = StoryFxStage.Dim;
            if (dim > 0.001f)
            {
                float k = Mathf.Clamp01(dim * 1.4f);
                top = Color.Lerp(top, DesignTokens.FilmNightTop, k);
                hor = Color.Lerp(hor, DesignTokens.FilmNightHorizon, k);
                gnd = Color.Lerp(gnd, DesignTokens.FilmNightGround, k);
            }
        }
    }
}
