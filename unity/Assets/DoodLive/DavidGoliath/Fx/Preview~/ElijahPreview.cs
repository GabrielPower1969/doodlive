// Elijah rows of the off-Unity preview (run.sh elijah), built from RisenPreview.cs: runs the real StoryFxElijah code (new ids from
// ElijahFx.Defs; reused ids from FxLibrary) at 60 fps over a stand-in altar (twelve stones, wood, trench).
// There is no garden stand-in in render.py, so this file draws one into the same batch before the effect (alpha
// sprites, depth-tested against the Ruth yard): a green lawn, the reddish rock hill with the dark door, the folded
// cloths inside, the rolled-away stone and blooms in the two flower beds (CONTRACT §6 positions, DESIGN §3 colours).
// Actors are the yard's slabs at the CONTRACT heights. Optional under-layers (dawn_glow, golden_rays) run first.
// Same frames.json format as the other packs.
using System; using System.IO; using System.Text; using System.Collections.Generic; using System.Globalization;
using UnityEngine; using DoodLive.DavidGoliath;
static class ElijahPreview {
  static string F(float v) => v.ToString("0.#####", CultureInfo.InvariantCulture);
  static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
  static Color Hex(uint h) => new Color(((h >> 16) & 255) / 255f, ((h >> 8) & 255) / 255f, (h & 255) / 255f, 1f);
  // camera from a shot's dist / height / yawDeg (approximate: yaw turns the camera to +x)
  static Vector3 Cam(float dist, float height, float yawDeg) { float y = yawDeg * Mathf.Deg2Rad; return V(dist * Mathf.Sin(y), height, dist * Mathf.Cos(y)); }
  struct Row { public string name; public float dur; public Vector3 anchor, look, camOff; public string under; public Vector3 underAt; public float[][] actors; public string[] colours; public float[] times; public bool stone; }
  static readonly Row[] Rows = {
    new Row{name="altar_fire@S10", dur=12f, anchor=V(0.22f,0.092f,-0.30f), look=V(0.22f,0.12f,-0.30f), camOff=Cam(0.86f,0.32f,0f),
      under="descend_light", underAt=V(0.22f,0.092f,-0.30f), actors=new[]{new[]{0.06f,-0.12f,0.39f},new[]{0.35f,-0.22f,0.33f}}, colours=new[]{"#8A6440","#6E8DB0"}, stone=true, times=new[]{0.15f,0.5f,1.0f,2.5f,6.0f,11.2f}},
    new Row{name="altar_fire@close", dur=12f, anchor=V(0.22f,0.092f,-0.30f), look=V(0.22f,0.14f,-0.30f), camOff=Cam(0.45f,0.10f,15f),
      actors=new float[0][], colours=new string[0], stone=true, times=new[]{0.3f,1.5f,4.0f,8.0f}},
    new Row{name="steam_puff@S10", dur=2.5f, anchor=V(0.22f,0.003f,-0.30f), look=V(0.22f,0.08f,-0.30f), camOff=Cam(0.60f,0.25f,0f),
      actors=new float[0][], colours=new string[0], stone=true, times=new[]{0.2f,0.6f,1.0f,1.6f,2.2f}},
  };
  static FxDef Find(string id) {
    foreach (var d in ElijahFx.Defs) if (d.Id == id) return d;
    var f = FxLibrary.Get(id); if (f == null) throw new Exception("missing " + id); return f;
  }
  // the garden stand-in, drawn into the batch first (alpha sprites; the yard's z-buffer hides what is behind)
  static void Garden(FxBatch b, bool stone) {
    Color sand = Hex(0xD8B575), grey = Hex(0x9DA7AE), wood = Hex(0x8A5A33), trench = Hex(0x7A5A3A), water = Hex(0x59A6D9);
    for (int k = 0; k < 2; k++) b.Sprite(V(0.10f, 0.0025f, -0.20f), 1.10f, 0.60f, sand, DGFxPaint.Puff, 0f, false, FxFace.Ground);
    b.Sprite(V(0.22f, 0.0035f, -0.30f), 0.26f, 0.26f, trench, DGFxPaint.ConfettiDot, 0f, false, FxFace.Ground);
    for (int i = 0; i < 3; i++) for (int j = 0; j < 2; j++) for (int l = 0; l < 2; l++)
      b.Sprite(V(0.17f + 0.05f*i, 0.028f + 0.044f*l, -0.30f + (j-0.5f)*0.044f), 0.052f, grey, DGFxPaint.ConfettiDot, 0f, false, FxFace.Camera);
    b.Sprite(V(0.22f, 0.10f, -0.30f), 0.14f, 0.025f, wood, DGFxPaint.ConfettiRect, 0f, false, FxFace.Camera);
  }
  public static void Run(string outDir, Vector2[] mn, Vector2[] sz) {
    foreach (var id in new[]{"altar_fire","steam_puff","descend_light","hit_flash","golden_rays"})
      Console.WriteLine($"id {id,-12} -> {(Array.Exists(ElijahFx.Defs, d => d.Id == id) ? "new ElijahFx" : FxLibrary.Get(id) == null ? "MISSING" : FxLibrary.Get(id).GetType().Name)}");
    var sb = new StringBuilder(); sb.Append("{"); bool first = true;
    foreach (var row in Rows) {
      string id = row.name.Split('@')[0]; var def = Find(id);
      RuthFx.Actors.Clear();
      var anchor = row.anchor; var look = row.look; var camPos = look + row.camOff; float dur = row.dur;
      var fwd = (look - camPos).normalized; var right = Vector3.Cross(Vector3.up, fwd).normalized; var up = Vector3.Cross(fwd, right);
      var ctx = new FxCtx { dur = dur, seed = 12345, camPos = camPos, camRight = right, camUp = up };
      FxDef underDef = row.under != null ? Find(row.under) : null;
      var uctx = new FxCtx { dur = 3f, seed = 700, camPos = camPos, camRight = right, camUp = up };
      float[] times = row.times;
      var batch = new FxBatch();
      var v = new List<Vector3>(); var uv = new List<Vector2>(); var col = new List<Color>(); var ta = new List<int>(); var tb = new List<int>();
      sb.Append(first ? "" : ","); first = false;
      sb.Append($"\"{row.name}\":{{\"dur\":{F(dur)},\"scene\":\"ruth\",\"wings\":0,\"cam\":[{F(camPos.x)},{F(camPos.y)},{F(camPos.z)},{F(look.x)},{F(look.y)},{F(look.z)}],\"actors\":[");
      for (int i = 0; i < row.actors.Length; i++) { var a = row.actors[i]; sb.Append((i>0?",":"") + $"[{F(a[0])},{F(a[1])},{F(a[2])},\"{row.colours[i]}\"]"); }
      sb.Append("],\"frames\":[");
      float dt = 1f/60f; int fi = 0; int maxSprites = 0, maxRibbons = 0, base0 = 0;
      StoryTint.Clear(); StoryLight.Reset(); ctx.start = anchor;
      for (float t = 0; t < dur + 1e-3f && fi < times.Length; t += dt) {
        ctx.t = t; ctx.anchor = anchor; ctx.track.Add(t, anchor);
        batch.Clear();
        Garden(batch, row.stone);
        if (underDef != null) { uctx.t = t; uctx.anchor = uctx.start = row.underAt; underDef.Emit(uctx, batch); }
        base0 = batch.sprites.Count; int r0 = batch.ribbons.Count;
        def.Emit(ctx, batch);
        StoryTint.Resolve(out Color tint, out Color rim, out float level);
        StoryLight.Resolve(out float dim, out float flash);
        maxSprites = Math.Max(maxSprites, batch.sprites.Count - base0); maxRibbons = Math.Max(maxRibbons, batch.ribbons.Count - r0);
        if (t + dt * 0.5f >= times[fi]) {
          FxMeshBuilder.Build(batch, ctx, mn, sz, v, uv, col, ta, tb);
          sb.Append(fi==0?"":","); sb.Append($"{{\"t\":{F(t)},\"tint\":[{F(tint.r)},{F(tint.g)},{F(tint.b)}],\"dim\":{F(dim)},\"flash\":{F(flash)},\"v\":[");
          for (int i=0;i<v.Count;i++) sb.Append((i>0?",":"")+$"{F(v[i].x)},{F(v[i].y)},{F(v[i].z)},{F(uv[i].x)},{F(uv[i].y)},{F(col[i].r)},{F(col[i].g)},{F(col[i].b)},{F(col[i].a)}");
          sb.Append("],\"a\":["+string.Join(",",ta)+"],\"b\":["+string.Join(",",tb)+"]}");
          fi++;
        }
      }
      sb.Append($"],\"maxSprites\":{maxSprites}}}");
      Console.WriteLine($"{row.name,-20} dur {dur} follow {def.Follow} frames {fi} maxSprites {maxSprites} maxRibbons {maxRibbons}");
    }
    sb.Append("}");
    File.WriteAllText(Path.Combine(outDir, "frames.json"), sb.ToString());
  }
}
