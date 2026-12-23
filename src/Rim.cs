// Places that must stay flat (car parks, retail parks, yards, sports grounds, small squares) on land that is not. Along the steep sides the place keeps a few metres back from its outline:
// a retaining wall stands there, inside the land, with a planted strip between it and the boundary. Every wall has a railing on top, on whichever side people could fall from.
// At most three walls of 1.5 m on top of each other; what is left stays a planted bank inside the strip.
using System; using System.Collections.Generic; using System.Linq; using ParkComposer; using UnityEngine; using Tree = ParkComposer.Tree;

public partial class StudioTool {
  const float Hollow = 2.2f; float back; readonly List<(V m, V t, V o, float w, int k)> rim = new List<(V, V, V, float, int)>(); readonly List<(V a, V b, V o)> setBack = new List<(V, V, V)>();
  internal string RimStatus => rim.Count == 0 ? "no walls" : $"{rim.Count(r => r.k > 0)} pieces hold the place up, {rim.Count(r => r.k < 0)} hold the hill back, highest {rim.Max(r => Mathf.Abs(r.k)) * Terraces.Step:0.0} m, {back:0.0} m inside the outline";
  bool Shore => K.style is Style.Marina or Style.Riverside or Style.Beach;   // these want the water at their edge; everything else gets a wall and a railing there
  float G(V p) => Hg(p) - Slope(p);   // the land as seen from a floor that leans
  static float Hg(V p) { var v = new Vector3(p.x, 0, p.z); return H(v); }
  // the outline the plan gets: moved in along the sides where the land is much higher or lower than the floor. Null when no side needs it
  List<V> Inset(List<int> front, out List<int> newFront) {
    newFront = null; setBack.Clear(); rim.Clear(); if (!K.level || K.style == Style.Farm) return null; var pts = ring.Select(v => new V(v.x, v.z)).ToList(); int n = pts.Count; var pl = Ring(ring); back = Mathf.Clamp(Mathf.Sqrt(Mathf.Abs(Area.Signed(pts))) * .07f, 3.5f, 6);
    // the entrance is where the street meets the average level best, or where the player put it
    V gate = default; float best = 1e9f; if (entries.Count > 0) gate = new V(entries[0].x, entries[0].z); else foreach (int i in front) { V a = pts[i], b = pts[(i + 1) % n]; float l = V.Dist(a, b); for (float x = 5; x < l - 4; x += 3) { var p = a + (b - a) * (x / l); float e = Mathf.Abs(G(p) - plane) + Mathf.Abs(x / l - .5f) * .5f; if (e < best) { best = e; gate = p; } } } float floor = Mathf.Clamp(plane, G(gate) - Sill, G(gate) + Sill);
    var off = new List<(V p, V q, V o, bool on, int i)>(); bool any = false;
    for (int i = 0; i < n; i++) { V a = pts[i], b = pts[(i + 1) % n], t = (b - a).Norm, o = t.Perp; float l = V.Dist(a, b); var c = (a + b) * .5f + o; if (pl.Inside(new Vector3(c.x, 0, c.z))) o = o * -1; int m = Mathf.Max(1, Mathf.RoundToInt(l / 4)); var on = new bool[m];
      for (int j = 0; j < m; j++) { var p = a + t * (l * (j + .5f) / m); bool wet = Shore && Surface(new Vector3(p.x, Hg(p), p.z) + new Vector3(o.x, 0, o.z) * 4, out _); on[j] = !wet && V.Dist(p, gate) > 9 && Mathf.Abs(floor - (G(p + o * 2) + G(p - o * 2)) / 2) > 1.1f; }
      for (int pass = 0; pass < 2; pass++) { bool want = pass == 0; for (int j = 0; j < m;) { int e = j; while (e < m && on[e] == on[j]) e++; if (on[j] != want && e - j < 3 && j > 0 && e < m && (want ? V.Dist(gate, a + t * (l * (j + e) / 2 / m)) > 14 : true)) for (int q = j; q < e; q++) on[q] = want; j = e; } }
      for (int j = 0; j < m;) { int e = j; while (e < m && on[e] == on[j]) e++; off.Add((a + t * (l * j / m), a + t * (l * e / m), o, on[j], i)); any |= on[j]; j = e; } }
    if (!any) return null; var r = new List<V>(); newFront = new List<int>();
    for (int k = 0; k < off.Count; k++) { var s = off[k]; var before = off[(k + off.Count - 1) % off.Count]; var after = off[(k + 1) % off.Count]; V A = Corner(before, s, s.p, true), B = Corner(s, after, s.q, false); if (r.Count == 0 || V.Dist(r[^1], A) > .3f) r.Add(A); if (!s.on && front.Contains(s.i)) newFront.Add(r.Count - 1); if (V.Dist(A, B) > .3f) r.Add(B); if (s.on) setBack.Add((A, B, s.o)); }
    if (V.Dist(r[0], r[^1]) < .3f) r.RemoveAt(r.Count - 1); if (r.Count < 3 || newFront.Count == 0 || Mathf.Abs(Area.Signed(r)) < Mathf.Abs(Area.Signed(pts)) * .55f) { setBack.Clear(); return null; } return r; }
  // where two stretches of outline meet, each in its own distance from the boundary
  V Corner((V p, V q, V o, bool on, int i) x, (V p, V q, V o, bool on, int i) y, V at, bool second) { var a = at - x.o * (x.on ? back : 0); var b = at - y.o * (y.on ? back : 0); var u = (x.q - x.p).Norm; var v = (y.q - y.p).Norm; float det = u.x * v.z - u.z * v.x; if (Mathf.Abs(det) < .2f) return second ? b : a; float s = ((b.x - a.x) * v.z - (b.z - a.z) * v.x) / det; return a + u * s; }
  void Rim() {
    rim.Clear(); if (setBack.Count == 0 || plan.steps != null || plan.error != null) return; var add = new List<Prop>(); var trees = new List<Tree>(); int no = 0;
    foreach (var (a, b, o) in setBack) { V t = (b - a).Norm; float l = V.Dist(a, b);
      for (float x = 0; x < l - .3f;) { float w = l - x >= 3.9f ? 4 : 2; var m = a + t * (Mathf.Min(x, Mathf.Max(0, l - w)) + w / 2); x += w; if (plan.gates.Any(g => V.Dist(g, m) < w / 2 + 4)) continue; float dh = plane - (G(m + o * 1.5f) + G(m + o * (back - .5f))) / 2; int k = Mathf.Abs(dh) < .8f ? 0 : (int)Mathf.Sign(dh) * Mathf.Clamp(Mathf.RoundToInt(Mathf.Abs(dh) / Terraces.Step), 1, 3);
        if (k == 0) continue; rim.Add((m, t, o, w, k)); string plain = w == 4 ? "PC Wall" : "PC Wall 2", rail = w == 4 ? "PC Wall rail" : "PC Wall rail 2"; float yaw = Mathf.Atan2(o.x, o.z) * Mathf.Rad2Deg; int N = Mathf.Abs(k);
        for (int j = 1; j <= N; j++) add.Add(k > 0 ? new Prop { name = j == 1 ? rail : plain, p = m, yaw = yaw, w = w, d = .6f, still = true, lift = -j * Terraces.Step } : new Prop { name = j == N ? rail : plain, p = m - o * .45f, yaw = yaw + 180, w = w, d = .6f, still = true, lift = (j - 1) * Terraces.Step });
        if (k > 0) { const float s = 2; for (float u = -w / 2 + s / 2; u < w / 2; u += s) for (float v = s / 2; v < 2; v += s) add.Add(new Prop { name = "PC Paving 2", p = m + t * u - o * (.4f + v), yaw = yaw, w = s, d = s, flat = true, step = true }); }   // a walk along the railing, over the hollow the ground needs there
        no++; if (w == 4 && no % 2 == 0) trees.Add(new Tree { p = m + o * (back * .55f), species = 0 }); } }
    if (rim.Count == 0) return; bool At(V p, float deep) => rim.Any(r => Mathf.Abs(V.Dot(p - r.m, r.t)) <= r.w / 2 + .6f && -V.Dot(p - r.m, r.o) is var q && q > -.6f && q < (r.k > 0 ? deep : 1.2f));
    plan.trees.RemoveAll(e => At(e.p, 3)); plan.trees.AddRange(trees); plan.props.RemoveAll(e => !e.flat && !e.over && e.w < 5 && e.d < 5 && At(e.p, 2.5f)); plan.props.AddRange(add);
    var cut = new List<List<V>>(); foreach (var run in plan.border) { var part = new List<V>(); for (int i = 0; i + 1 < run.Count; i++) { V a = run[i], b = run[i + 1]; int n = Mathf.Max(1, Mathf.RoundToInt(V.Dist(a, b) / 2)); for (int j = 0; j <= n; j++) { if (j == 0 && i > 0) continue; var q = a + (b - a) * (j / (float)n); if (!At(q, 2)) { part.Add(q); continue; } if (part.Count > 1) cut.Add(part); part = new List<V>(); } } if (part.Count > 1) cut.Add(part); } plan.border.Clear(); plan.border.AddRange(cut); }
  // the ground under one cell of the slab: at the foot of the wall in front of it and in the hollow behind it, natural behind a wall that holds the hill back
  bool RimGround(V c, ref float y) { foreach (var r in rim) { if (Mathf.Abs(V.Dot(c - r.m, r.t)) > r.w / 2 + .5f) continue; float q = -V.Dot(c - r.m, r.o); if (q < -back - 2) continue; if (r.k > 0 && q < Hollow) { if (q < -back * .5f) return false; y -= r.k * Terraces.Step; return true; } if (r.k < 0 && q < .4f) return false; } return true; }
}
