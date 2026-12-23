// The street next to a point. The game's own question "which road is here" only answers within a metre of the middle of a road and of its height.
using UnityEngine;
static class Roads {
  internal struct Hit { public int road; public float t, away; public Vector3 centre, way, edge; } // away: metres from the edge of the pavement, less than 0 on the road; edge: the nearest point of that edge
  internal static bool Near(Vector3 p, float reach, out Hit hit, bool cars = false) {
    hit = new Hit { road = -1, away = reach }; float ground = Raycaster._.GetTerrainHeightAt(p); for (int i = 0; i < SGModEdit.RoadSlots; i++) {
      var sp = RoadManager._.GetRoad(i); if (sp == null || sp.roadData == null || sp.roadData.tunnelSpan || cars && (sp.roadData.RoadMesh().PedestrianStreet || !LotManager.Zonable(sp.roadData.RoadMesh())) || !SGModEdit.TryGetRoad(i, out var r)) continue; float half = r.width / 2, m = half + hit.away; Vector3 a = Vector3.Min(Vector3.Min(r.start, r.startHandle), Vector3.Min(r.endHandle, r.end)), b = Vector3.Max(Vector3.Max(r.start, r.startHandle), Vector3.Max(r.endHandle, r.end)); if (p.x < a.x - m || p.z < a.z - m || p.x > b.x + m || p.z > b.z + m) continue;
      float best = 1e9f, at = 0; float D(float t) { var q = SGModEdit.PointOn(r, t) - p; return q.x * q.x + q.z * q.z; } for (int k = 0; k <= 24; k++) { float d = D(k / 24f); if (d < best) { best = d; at = k / 24f; } } for (float s = 1 / 48f; s > .0005f; s /= 2) foreach (float t in new[] { at - s, at + s }) if (t >= 0 && t <= 1 && D(t) < best) { best = D(t); at = t; }
      float away = Mathf.Sqrt(best) - half; if (away >= hit.away) continue; var c = SGModEdit.PointOn(r, at); if (Mathf.Abs(c.y - ground) > 6) continue; /* a bridge overhead */ var w = SGModEdit.PointOn(r, Mathf.Min(1, at + .01f)) - SGModEdit.PointOn(r, Mathf.Max(0, at - .01f)); w.y = 0; if (w.sqrMagnitude < 1e-6f) continue; w.Normalize(); var o = Vector3.Cross(Vector3.up, w); var to = p - c; to.y = 0; if (Vector3.Dot(to, o) < 0) o = -o;
      hit = new Hit { road = i, t = at, away = away, centre = c, way = w, edge = c + o * half }; }
    return hit.road >= 0; }
}
