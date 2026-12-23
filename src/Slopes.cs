// Gentle slopes, up to 3.5 metres in a hundred: squares and car parks lie on the ground as it is, one even slope without steps.
// The game keeps only a direction for each prop, so its paving would lie in small flat steps; the pieces are leaned again each time the city opens. Without the mod they simply lie level.
using System; using ParkComposer; using UnityEngine;

static class Slopes {
  internal static void Lay(Place pl) {
    if (pl.tilt == Vector2.zero) return; var lean = Quaternion.FromToRotation(Vector3.up, new Vector3(-pl.tilt.x, 1, -pl.tilt.y).normalized); VPIGPropManager.BeginBatch();
    try { foreach (var e in DataManager._.allProps) { if (e.go == null || !pl.props.Contains(Place.Key(e.data.position)) || !pl.Near(e.data.position)) continue; int k = ByName.Index(e.data); if (k < 0) continue; var d = PropsLibrary._.playerProps[k]; if (!Flat(d.prefab)) continue; var t = e.go.transform; t.rotation = lean * Quaternion.Euler(0, e.data.rotation, 0); VPIGPropManager.Unregister(e.go); VPIGPropManager.Register(e.go, d.prefab, t.localToWorldMatrix, d.propSize); } }
    finally { VPIGPropManager.EndBatch(); } }
  static bool Flat(GameObject g) { if (!g.name.StartsWith("PC ") || !g.TryGetComponent<MeshFilter>(out var f) || f.sharedMesh == null) return false; var s = f.sharedMesh.bounds.size; return s.y < .7f && Mathf.Max(s.x, s.z) >= .9f; }
}
public partial class StudioTool {
  const float Gentle = .035f; V tilt, middle; bool Leaning => V.Dot(tilt, tilt) > 0; float Slope(V p) => V.Dot(tilt, p - middle);
  // the even slope that fits the ground best. A square steeper than that gets levels and stairs instead; a car park keeps the gentle slope and walls take up the rest
  void Lean(int n, double sx, double sz, double xx, double xz, double zz, double xh, double zh, double sum, float x0, float z0, ref float lo, ref float hi) {
    tilt = default; middle = default; if (n < 40 || !(K.style is Style.Plaza or Style.Parking) || K.style == Style.Plaza && Planner.LookName(K.style, K.variant, seed).Contains("Pond") /* water lies level */) return; double mx = sx / n, mz = sz / n, mh = sum / n; middle = new V(x0 + (float)mx, z0 + (float)mz); double a = xx - n * mx * mx, b = xz - n * mx * mz, c = zz - n * mz * mz, p = xh - n * mx * mh, q = zh - n * mz * mh, det = a * c - b * b; if (det < 1) return;
    var g = new V((float)((p * c - q * b) / det), (float)((q * a - p * b) / det)); float m = Mathf.Sqrt(V.Dot(g, g)); if (m < .004f) return; if (K.style == Style.Plaza && m > Gentle && !(m < .06f && hi - lo < 1.8f)) return; if (K.style == Style.Parking && m > Gentle) { g = g * (Gentle / m); m = Gentle; }
    tilt = g; float l = 1e9f, h = -1e9f; foreach (var v in ring) { float s = Slope(new V(v.x, v.z)); l = Mathf.Min(l, s); h = Mathf.Max(h, s); } float rest = Mathf.Max(0, hi - lo - (h - l)); hi = lo + rest; }
}
