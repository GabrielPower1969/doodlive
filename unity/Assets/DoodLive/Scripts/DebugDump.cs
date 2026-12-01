// A small on-device record for debugging a phone we cannot attach a console to (iPhone, 2026-12-01): the app's own log
// lines, frame-rate figures and the camera frames the sheet reader worked on, in <persistentDataPath>/debug.
// Pull it with scripts/pull-debug.sh. Files are overwritten, never uploaded, and stay inside the app's own folder.
using System;
using System.IO;
using UnityEngine;

namespace DoodLive
{
    public static class DebugDump
    {
        static string dir; static StreamWriter log; static readonly object gate = new object();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Init()
        {
            try
            {
                dir = Path.Combine(Application.persistentDataPath, "debug"); Directory.CreateDirectory(dir);
                string p = Path.Combine(dir, "log.txt");
                if (File.Exists(p) && new FileInfo(p).Length > 400 * 1024) File.Delete(p);
                log = new StreamWriter(p, true) { AutoFlush = true };
                log.WriteLine($"==== {DateTime.Now:yyyy-MM-dd HH:mm:ss} {SystemInfo.deviceModel} {SystemInfo.operatingSystem} {SystemInfo.graphicsDeviceType} screen {Screen.width}x{Screen.height} {Screen.currentResolution.refreshRateRatio.value:0} Hz");
                Application.logMessageReceivedThreaded += OnLog;
            }
            catch (Exception e) { Debug.LogWarning("DebugDump off: " + e.Message); log = null; }
        }

        static void OnLog(string msg, string stack, LogType type)
        {
            if (log == null || (type == LogType.Log && !msg.StartsWith("DoodLive"))) return;   // our own lines, plus every warning and error
            lock (gate)
            {
                log.WriteLine($"{DateTime.Now:HH:mm:ss.fff} {(type == LogType.Log ? "" : type + " ")}{msg}");
                if (type == LogType.Exception || type == LogType.Error) log.WriteLine(stack);
            }
        }

        /// <summary>Save an RGBA frame (rows bottom-up, as ReadPixels gives them) as a JPG, long side at most `maxSide`.</summary>
        public static void Image(string name, Color32[] px, int w, int h, int maxSide = 1280)
        {
            if (log == null || px == null) return;
            try
            {
                int k = Mathf.Max(1, Mathf.CeilToInt(Mathf.Max(w, h) / (float)maxSide)), sw = w / k, sh = h / k;
                var small = new Color32[sw * sh];
                for (int y = 0; y < sh; y++) for (int x = 0; x < sw; x++) small[y * sw + x] = px[y * k * w + x * k];
                var t = new Texture2D(sw, sh, TextureFormat.RGBA32, false); t.SetPixels32(small); t.Apply(false);
                File.WriteAllBytes(Path.Combine(dir, name + ".jpg"), t.EncodeToJPG(80)); UnityEngine.Object.Destroy(t);
            }
            catch (Exception e) { Debug.LogWarning("DebugDump image: " + e.Message); }
        }

        public static void Gray(string name, byte[] lum, int w, int h)
        {
            if (log == null || lum == null) return;
            var px = new Color32[w * h];
            for (int i = 0; i < px.Length; i++) { byte v = lum[i]; px[i] = new Color32(v, v, v, 255); }
            Image(name, px, w, h);
        }
    }

    /// <summary>Frame-rate figures every 5 seconds: average, the slowest frame, and how many frames ran long.</summary>
    public class FrameStats : MonoBehaviour
    {
        public static string Tag = "";
        float t0; int n, slow; float worst;
        void Update()
        {
            float dt = Time.unscaledDeltaTime; n++; if (dt > worst) worst = dt;
            float budget = 1f / Mathf.Max(30, Application.targetFrameRate);
            if (dt > budget * 1.5f) slow++;
            if (Time.unscaledTime - t0 < 5f) return;
            float span = Time.unscaledTime - t0;
            if (t0 > 0) Debug.Log($"DoodLive fps {Tag}: {n / span:0.0} avg (target {Application.targetFrameRate}), slowest frame {worst * 1000:0} ms, {slow}/{n} long frames");
            t0 = Time.unscaledTime; n = slow = 0; worst = 0;
        }
    }
}
