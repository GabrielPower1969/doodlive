// One copy of what the AR camera shows, in screen space (the same picture the user sees, without the 3D or the UI).
// Two ways to get it, because the first came back unusable on the iPhone (2026-12-01) and a phone cannot be debugged
// from here: 0 = draw the camera background's own material into the target (what every Android phone has used);
// 1 = ask the render pipeline to draw the AR camera, with nothing but its background, into the target.
// The reader reports blank copies (Blank); after a run of them the other way is tried, and the choice is logged.
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.XR.ARFoundation;

namespace DoodLive
{
    public static class CameraFrame
    {
        public static int Method { get; private set; }
        public static int Switches { get; private set; }
        static int blanks;

        public static void Into(RenderTexture rt, ARCameraBackground bg, Camera cam)
        {
            if (Method == 1 && RenderCamera(cam, rt)) return;
            Graphics.Blit(null, rt, bg.material);
        }

        static bool RenderCamera(Camera cam, RenderTexture rt)
        {
            var req = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
            if (!RenderPipeline.SupportsRenderRequest(cam, req)) return false;
            int mask = cam.cullingMask; cam.cullingMask = 0;
            try { RenderPipeline.SubmitRenderRequest(cam, req); } finally { cam.cullingMask = mask; }
            return true;
        }

        /// <summary>Tell it whether the last copy had any picture in it. True when the method was just switched.</summary>
        public static bool Report(bool blank)
        {
            if (!blank) { blanks = 0; return false; }
            if (++blanks < 6) return false;
            blanks = 0; Method = 1 - Method; Switches++;
            Debug.Log($"DoodLive camera copy: 6 blank frames in a row, switching to method {Method} ({(Method == 0 ? "background material" : "camera render")})");
            return true;
        }
    }
}
