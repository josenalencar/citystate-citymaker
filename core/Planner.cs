// Park composer: turns any outline + the roads around it into a designed park. Pure C#, no Unity.
// Order matters: gates -> focal point -> path network -> rooms in the voids -> ground -> planting -> furniture.
// Each step reads what the earlier ones left, so nothing is ever scattered blindly.
using System; using System.Collections.Generic; using System.Linq;
namespace ParkComposer {
public struct V { public float x, z; public V(float a, float b) { x = a; z = b; }
  public static V operator +(V a, V b) => new V(a.x + b.x, a.z + b.z); public static V operator -(V a, V b) => new V(a.x - b.x, a.z - b.z); public static V operator *(V a, float s) => new V(a.x * s, a.z * s);
  public float Len => MathF.Sqrt(x * x + z * z); public V Norm { get { float l = Len; return l < 1e-5f ? new V(1, 0) : this * (1 / l); } } public V Perp => new V(-z, x);
  public static float Dot(V a, V b) => a.x * b.x + a.z * b.z; public static float Dist(V a, V b) => (a - b).Len; }
public enum Ground : byte { None, Lawn, Wild, Gravel, Sand }
public enum Style { Natural, Formal, Plaza, Farm, Parking, Marina, Riverside, Beach, Sports, Depot, Retail, Camp, Golf, Cemetery, Solar, Wind }
public class Path { public List<V> pts; public float width; public bool closed; public string kind; }
public class Prop { public bool step, flat, wet, over, still, load; public string name; public V p; public float yaw, w, d, lift; }   // yaw: degrees, clockwise from +z; w across, d along the facing direction
public class Tree { public V p; public int species; }
public class Room { public string kind; public V c; public float r; }
public class Site { public bool held; /* a wall already stands along the sides that drop: no narrow leftover levels beside it */ public List<V> ring; public List<int> frontage; public int seed; public Style style; public Func<V, bool> water, taken; public Func<V, float> height, terrain; public string variant = ""; public List<V> entries = new(); public bool fence; }   // frontage: ring edges that face a road
public class Plan { public Func<List<List<(V p, float h)>>> ways; /* asked for only when the place is built */ public Terraces steps; public float level; public V tilt, middle; /* a gentle slope: metres up per metre along x and z, measured from the middle */ public float Rise(V p) => steps == null ? V.Dot(tilt, p - middle) : steps.Rise(p); public float Rise(Prop p) => steps == null ? V.Dot(tilt, p.p - middle) : p.still ? steps.Foot(p.p) : steps.Rise(p.p); public bool sloping; public int gw, gh; public float ox, oz; public Ground[] ground; public List<Path> paths = new(); public List<Prop> props = new(); public List<Tree> trees = new(); public List<Room> rooms = new();
  public List<V> gates = new(); public List<List<V>> hedges = new(), walls = new(), rails = new(); public float area; public string error, note; public List<(V p, float yaw)> cars = new(), bays = new(); public float inward; public Work work; public List<(V p, float yaw)> docks = new(); public List<V> service = new(); /* free docks behind the stores, and the corners of the way there from the gate */ public List<Herd> herds = new(); public List<List<V>> border = new(); }

class Heap { readonly List<(float k, int v)> a = new();
  public void Enqueue(int v, float k) { a.Add((k, v)); int i = a.Count - 1; while (i > 0 && a[(i - 1) / 2].k > a[i].k) { (a[i], a[(i - 1) / 2]) = (a[(i - 1) / 2], a[i]); i = (i - 1) / 2; } }
  public bool TryDequeue(out int v, out float k) { if (a.Count == 0) { v = 0; k = 0; return false; } (k, v) = a[0]; a[0] = a[^1]; a.RemoveAt(a.Count - 1); int i = 0; while (true) { int c = 2 * i + 1; if (c >= a.Count) break; if (c + 1 < a.Count && a[c + 1].k < a[c].k) c++; if (a[i].k <= a[c].k) break; (a[i], a[c]) = (a[c], a[i]); i = c; } return true; } }

public partial class Planner {
  readonly Site s; readonly Random rnd; readonly Plan o = new(); readonly bool formal;
  bool[] inside; float[] edge, path; V focal; float plazaR, inradius; Room meadow; int W, H; uint salt;
  Planner(Site site) { s = site; rnd = new Random(site.seed); salt = (uint)site.seed * 2654435761u; formal = site.style == Style.Formal; }
  public static bool RawSlabs;   // only the slope check sets it, to compare
  public static Plan Make(Site site) { var p = new Planner(site); p.SetLook(); p.Run(); if (p.look != "") p.o.note = p.look + (string.IsNullOrEmpty(p.o.note) ? "" : ": " + p.o.note); if (p.o.error == null && !RawSlabs) p.EvenOut(); p.Border(); p.o.ways = p.Ways; return p.o; }

  // ---- geometry helpers
  float R(float a, float b) => a + (float)rnd.NextDouble() * (b - a);
  int I(V v) { int x = (int)MathF.Floor(v.x - o.ox), z = (int)MathF.Floor(v.z - o.oz); return x < 0 || z < 0 || x >= W || z >= H ? -1 : z * W + x; }
  V C(int i) => new V(o.ox + i % W + .5f, o.oz + i / W + .5f);
  static V Near(V a, V b, V p) { var d = b - a; float l = V.Dot(d, d); return a + d * (l < 1e-6f ? 0 : Math.Clamp(V.Dot(p - a, d) / l, 0, 1)); }
  bool In(V p) { bool c = false; var r = s.ring; for (int i = 0, j = r.Count - 1; i < r.Count; j = i++) if ((r[i].z > p.z) != (r[j].z > p.z) && p.x < (r[j].x - r[i].x) * (p.z - r[i].z) / (r[j].z - r[i].z) + r[i].x) c = !c; return c; }
  float EdgeAt(V p) { int i = I(p); return i < 0 || !inside[i] ? -1 : edge[i]; }
  float PathAt(V p) { int i = I(p); return i < 0 ? 0 : path[i]; }
  float Hash(int x, int z, uint k) { uint h = (uint)x * 374761393u + (uint)z * 668265263u + salt + k * 1274126177u; h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffff) / 65535f; }
  float Noise(V p, float scale, uint k) { float x = p.x / scale, z = p.z / scale; int a = (int)MathF.Floor(x), b = (int)MathF.Floor(z); float u = x - a, v = z - b; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    return (Hash(a, b, k) * (1 - u) + Hash(a + 1, b, k) * u) * (1 - v) + (Hash(a, b + 1, k) * (1 - u) + Hash(a + 1, b + 1, k) * u) * v; }
  static float Smooth(float a, float b, float x) { x = Math.Clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }

  void Run() {
    float minx = s.ring.Min(p => p.x), maxx = s.ring.Max(p => p.x), minz = s.ring.Min(p => p.z), maxz = s.ring.Max(p => p.z);
    o.ox = MathF.Floor(minx) - 1; o.oz = MathF.Floor(minz) - 1; W = o.gw = (int)(maxx - minx) + 3; H = o.gh = (int)(maxz - minz) + 3;
    inside = new bool[W * H]; edge = new float[W * H]; path = new float[W * H]; Array.Fill(path, 99f); o.ground = new Ground[W * H];
    for (int i = 0; i < W * H; i++) { var c = C(i); if (!(inside[i] = In(c))) continue; o.area++; float d = 1e9f; for (int k = 0; k < s.ring.Count; k++) d = MathF.Min(d, V.Dist(c, Near(s.ring[k], s.ring[(k + 1) % s.ring.Count], c))); edge[i] = d; if (d > inradius) { inradius = d; focal = c; } }
    if (s.taken != null) Avoid();
    if (o.area < 150 || inradius < 5) { o.error = "too small or too narrow"; return; }
    Centre(); if (s.style == Style.Natural && inradius > 15) Drift(); if (s.height != null) Slopes(); if (o.error != null) return; if (s.style > Style.Formal) { Special(); return; } Gates(); Network(); Rooms(); Paint(); Focal(); Furnish(); Plant(); if (s.variant == "reserve") Reserve();
  }
  // ---- hills: how steep every spot is, averaged over a few metres. Places to stand go where it is flattest, and paths climb along the slope, not straight up it
  float[] high, rough, land; bool hilly;
  void Slopes() {
    high = new float[W * H]; for (int i = 0; i < high.Length; i++) high[i] = s.height(C(i)); land = high; var g = new float[W * H]; bool any = false; for (int z = 1; z < H - 1; z++) for (int x = 1; x < W - 1; x++) { int i = z * W + x; float a = (high[i + 1] - high[i - 1]) / 2, b = (high[i + W] - high[i - W]) / 2; g[i] = MathF.Sqrt(a * a + b * b); any |= g[i] > .15f; } if (!any) { high = null; return; } o.sloping = true;
    const int R = 5; var sum = new double[(W + 1) * (H + 1)]; for (int z = 0; z < H; z++) { double row = 0; for (int x = 0; x < W; x++) { row += g[z * W + x]; sum[(z + 1) * (W + 1) + x + 1] = sum[z * (W + 1) + x + 1] + row; } } rough = new float[W * H]; int steep = 0, all = 0; for (int z = 0; z < H; z++) for (int x = 0; x < W; x++) { int x0 = Math.Max(0, x - R), x1 = Math.Min(W, x + R + 1), z0 = Math.Max(0, z - R), z1 = Math.Min(H, z + R + 1); int i = z * W + x; rough[i] = (float)((sum[z1 * (W + 1) + x1] - sum[z0 * (W + 1) + x1] - sum[z1 * (W + 1) + x0] + sum[z0 * (W + 1) + x0]) / ((x1 - x0) * (z1 - z0))); if (inside[i]) { all++; if (rough[i] > .2f) steep++; } }
    hilly = steep > all * .2f; if (!hilly) return; if (formal) { o.error = "too steep for a formal garden: a park or a nature reserve fits a hillside"; return; } float best = -1e9f; for (int i = 0; i < edge.Length; i++) { if (!inside[i] || edge[i] < MathF.Min(inradius * .5f, 14)) continue; float f = MathF.Min(edge[i], 40) * .25f - 60 * MathF.Max(0, rough[i] - .1f); if (f > best) { best = f; focal = C(i); } } }
  float Climb(int a, int b, float step) { if (high == null) return 1; float k = MathF.Abs(high[a] - high[b]) / step / .11f; return 1 + MathF.Min(k * k, 7); } // a walk steeper than about 1 in 9 is dear, so it turns along the slope
  void Reserve() { o.props.RemoveAll(p => p.name is "Playground" or "SmallSlide" or "BarbecueA" or "RoseVase" or "PurpleVase" or "Light_Normal"); for (int i = 0; i < edge.Length; i++) if (inside[i]) o.ground[i] = Ground.Wild; // boards lie on the wild ground, no paving under them
    foreach (var r in o.rooms.Where(r => r.kind != "meadow").ToList()) if (!o.props.Any(p => V.Dist(p.p, r.c) < r.r)) o.paths.RemoveAll(q => q.kind == "side" && q.pts.Any(p => V.Dist(p, r.c) < r.r)); // what stood there has been taken out: no walk to nowhere
  }
  // whatever already stands inside the outline (roads, buildings, props) is cut out of it, and the distances are measured again
  void Avoid() { bool any = false; var d = new float[W * H]; Array.Fill(d, 1e6f); for (int i = 0; i < edge.Length; i++) if (inside[i] && s.taken(C(i))) { any = true; inside[i] = false; o.area--; d[i] = 0; } if (!any) return;
    for (int pass = 0; pass < 2; pass++) for (int q = 0; q < W * H; q++) { int i = pass == 0 ? q : W * H - 1 - q, x = i % W, z = i / W, k = pass == 0 ? -1 : 1; void T(int dx, int dz, float c) { int nx = x + dx, nz = z + dz; if (nx >= 0 && nz >= 0 && nx < W && nz < H) d[i] = MathF.Min(d[i], d[nz * W + nx] + c); } T(k, 0, 1); T(0, k, 1); T(k, k, 1.414f); T(-k, k, 1.414f); }
    inradius = 0; for (int i = 0; i < edge.Length; i++) if (inside[i]) { edge[i] = MathF.Min(edge[i], d[i] - .5f); if (edge[i] > inradius) { inradius = edge[i]; focal = C(i); } } }
  // the deepest point is not always unique (long shapes): take the one nearest the middle of all deep cells
  void Centre() { V m = default; int n = 0; for (int i = 0; i < edge.Length; i++) if (inside[i] && edge[i] > inradius * .9f) { m += C(i); n++; } m = m * (1f / n); float b = 1e9f; for (int i = 0; i < edge.Length; i++) if (inside[i] && edge[i] > inradius * .9f && V.Dist(C(i), m) < b) { b = V.Dist(C(i), m); focal = C(i); } }

  // two parks in three put their centre off the middle, so the walks and the big lawn are different every time
  void Drift() { int k = rnd.Next(3); if (k == 0) return; float a0 = R(0, 360), want = inradius * (k == 1 ? .3f : .45f); for (int i = 0; i < 8; i++) { var p = focal + Dir(a0 + i * 45) * want; if (EdgeAt(p) > inradius * .52f) { focal = p; return; } } }

  void Gates() {
    int want = o.area < 900 ? 2 : o.area < 4000 ? 3 : o.area < 12000 ? 4 : 5; var cand = new List<V>();
    foreach (int k in s.frontage) { V a = s.ring[k], b = s.ring[(k + 1) % s.ring.Count]; float l = V.Dist(a, b); if (l < 8) continue; float m = MathF.Min(l * .35f, 12); if (formal) { cand.Add((a + b) * .5f); continue; } for (float t = m; t <= l - m + .01f; t += 3) cand.Add(a + (b - a) * (t / l)); }
    if (cand.Count == 0) foreach (int k in s.frontage.OrderByDescending(k => V.Dist(s.ring[k], s.ring[(k + 1) % s.ring.Count])).Take(8)) cand.Add((s.ring[k] + s.ring[(k + 1) % s.ring.Count]) * .5f); // along a curved road every side is short
    if (cand.Count == 0) { o.error = "no road beside it"; return; }
    if (hilly) { want = Math.Min(want, 2); float RoughAt(V p) => rough[Math.Clamp((int)(p.z - o.oz), 0, H - 1) * W + Math.Clamp((int)(p.x - o.ox), 0, W - 1)]; float least = cand.Min(RoughAt); cand = cand.Where(p => RoughAt(p) < MathF.Max(.25f, least + .05f)).ToList(); } // no way in up a cliff
    if (Chosen) { foreach (var e in s.entries) if (o.gates.All(q => V.Dist(e, q) > 6)) o.gates.Add(e); return; }
    // first gate: nearest the centre (short, inviting); next ones: as far from the others as possible
    var g = cand.OrderBy(c => V.Dist(c, focal) + R(0, 6)).First(); o.gates.Add(g);
    while (o.gates.Count < want) { var n = cand.OrderByDescending(c => o.gates.Min(q => V.Dist(c, q))).First(); if (o.gates.Min(q => V.Dist(n, q)) < 26) break; o.gates.Add(n); }
  }

  // ---- paths
  void AddPath(List<V> pts, float width, string kind, bool closed = false) {
    o.paths.Add(new Path { pts = pts, width = width, kind = kind, closed = closed });
    for (int k = 0; k + 1 < pts.Count; k++) { V a = pts[k], b = pts[k + 1]; int r = 14; int x0 = Math.Max(0, (int)(MathF.Min(a.x, b.x) - o.ox) - r), x1 = Math.Min(W - 1, (int)(MathF.Max(a.x, b.x) - o.ox) + r), z0 = Math.Max(0, (int)(MathF.Min(a.z, b.z) - o.oz) - r), z1 = Math.Min(H - 1, (int)(MathF.Max(a.z, b.z) - o.oz) + r);
      for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++) { int i = z * W + x; path[i] = MathF.Min(path[i], V.Dist(C(i), Near(a, b, C(i))) - width / 2); } }
  }
  V OnNetwork(V p) { V best = p; float d = 1e9f; foreach (var q in o.paths) for (int k = 0; k + 1 < q.pts.Count; k++) { var n = Near(q.pts[k], q.pts[k + 1], p); if (V.Dist(n, p) < d) { d = V.Dist(n, p); best = n; } } return best; }
  static List<V> Chaikin(List<V> p, int n, bool closed) { for (int r = 0; r < n; r++) { var q = new List<V>(); if (!closed) q.Add(p[0]); int m = closed ? p.Count : p.Count - 1; for (int i = 0; i < m; i++) { V a = p[i], b = p[(i + 1) % p.Count]; q.Add(a * .75f + b * .25f); q.Add(a * .25f + b * .75f); } if (!closed) q.Add(p[^1]); p = q; } if (closed) p.Add(p[0]); return p; }
  static List<V> Simplify(List<V> p, float tol) { if (p.Count < 3) return p; int m = 0; float d = 0; for (int i = 1; i < p.Count - 1; i++) { float e = V.Dist(p[i], Near(p[0], p[^1], p[i])); if (e > d) { d = e; m = i; } } if (d < tol) return new List<V> { p[0], p[^1] }; var a = Simplify(p.GetRange(0, m + 1), tol); a.RemoveAt(a.Count - 1); a.AddRange(Simplify(p.GetRange(m, p.Count - m), tol)); return a; }
  // cheapest walk from `from` to `done`; a noise term in the cost makes it meander like a garden path and keeps it off the boundary
  List<V> Route(V from, Func<int, bool> done, float wander) {
    int st = I(from); if (st < 0 || !inside[st]) { float b = 1e9f; for (int i = 0; i < edge.Length; i++) if (inside[i] && V.Dist(C(i), from) < b) { b = V.Dist(C(i), from); st = i; } }
    var g = new float[W * H]; Array.Fill(g, 1e9f); var prev = new int[W * H]; var q = new Heap(); g[st] = 0; prev[st] = -1; q.Enqueue(st, 0);
    while (q.TryDequeue(out int c, out float pc)) { if (pc > g[c] + 1e-4f) continue;
      if (done(c)) { var l = new List<V>(); for (int i = c; i >= 0; i = prev[i]) l.Add(C(i)); l.Reverse(); return l; }
      int cx = c % W, cz = c / W; for (int dz = -1; dz <= 1; dz++) for (int dx = -1; dx <= 1; dx++) { if (dx == 0 && dz == 0) continue; int nx = cx + dx, nz = cz + dz; if (nx < 0 || nz < 0 || nx >= W || nz >= H) continue; int n = nz * W + nx; if (!inside[n]) continue;
        float near = MathF.Max(0, 5 - edge[n]) * .5f * Smooth(3, 9, V.Dist(C(n), from)); float w = (dx != 0 && dz != 0 ? 1.414f : 1) * (near + wander * Wander(n) + Climb(c, n, dx != 0 && dz != 0 ? 1.414f : 1)); if (g[c] + w < g[n]) { g[n] = g[c] + w; prev[n] = c; q.Enqueue(n, g[n]); } } }
    return null;
  }
  float[] wanderAt; float Wander(int i) { if (wanderAt == null) { wanderAt = new float[W * H]; Array.Fill(wanderAt, -1); } return wanderAt[i] >= 0 ? wanderAt[i] : wanderAt[i] = Noise(C(i), 13, 7); }
  bool Link(V from, float width, string kind, float wander, float stop = .3f) {
    var r = Route(from, i => path[i] < stop, wander); if (r == null) return false; r[0] = from; r[^1] = OnNetwork(r[^1]);
    foreach (float tol in new[] { 2.2f, 1.2f, .5f }) { var c = Chaikin(Simplify(r, tol), 3, false); if (c.Skip(4).All(p => EdgeAt(p) > .6f || V.Dist(p, from) < 5) || tol < 1) { AddPath(c, width, kind); return true; } }
    return false;
  }
  void Ring(V c, float r, float width, string kind) { var l = new List<V>(); for (int i = 0; i <= 32; i++) l.Add(c + new V(MathF.Cos(i * MathF.PI / 16), MathF.Sin(i * MathF.PI / 16)) * r); l[32] = l[0]; AddPath(l, width, kind, true); }

  void Network() {
    if (o.error != null) return; plazaR = Math.Clamp(inradius * (formal ? .34f : .26f), 3.6f, formal ? 10 : 8);
    Ring(focal, plazaR, 3, "plaza");
    bool loop = inradius > 17 && !hilly;
    if (loop) { // the circuit: a slow closed curve at a share of the distance to the boundary in every direction
      int n = 40; var rad = new float[n]; for (int i = 0; i < n; i++) { var d = new V(MathF.Cos(i * (2 * MathF.PI) / n), MathF.Sin(i * (2 * MathF.PI) / n)); float t = 0; while (EdgeAt(focal + d * t) > 0) t += .5f; rad[i] = formal ? inradius * .72f : MathF.Min(t * (.58f + .16f * Noise(d * 10, 5, 3)), t - 6); }
      for (int r = 0; r < 5 && !formal; r++) { var c = (float[])rad.Clone(); for (int i = 0; i < n; i++) rad[i] = MathF.Min(c[i] * 1.05f, (c[(i + n - 1) % n] + 2 * c[i] + c[(i + 1) % n]) / 4); }
      var l = new List<V>(); for (int i = 0; i < n; i++) l.Add(focal + new V(MathF.Cos(i * (2 * MathF.PI) / n), MathF.Sin(i * (2 * MathF.PI) / n)) * MathF.Max(rad[i], plazaR + 5)); AddPath(Chaikin(l, 2, true), 3, "circuit", true);
    }
    if (formal) { // axes from the gates straight to the centre, cut at the plaza
      foreach (var g in o.gates) { var d = (focal - g).Norm; var e = focal - d * plazaR; bool ok = true; for (float t = 2; t < V.Dist(g, e); t++) if (EdgeAt(g + d * t) < 1) ok = false; if (ok) AddPath(new List<V> { g, (g + e) * .5f, e }, 3, "axis"); else Link(g, 3, "main", 0); }
      if (loop && !o.paths.Any(p => p.kind == "axis")) Spoke((o.gates[0] - focal).Norm); // no straight way in: the centre still needs a walk to it
    } else { foreach (var g in o.gates.OrderBy(g => V.Dist(g, focal)).ToList()) Link(g, 3, "main", 1.6f);
      if (loop) { // spokes leave the plaza towards the gates; at least two, never two in the same direction
        var used = new List<float>(); foreach (var g in o.gates) { var d = (g - focal).Norm; float a = MathF.Atan2(d.z, d.x); if (used.Any(u => MathF.Abs(MathF.IEEERemainder(a - u, (2 * MathF.PI))) < 1.1f)) continue; used.Add(a); Spoke(d); } if (used.Count == 1) Spoke(new V(-MathF.Cos(used[0]), -MathF.Sin(used[0]))); } }
  }
  void Spoke(V d) { var circ = o.paths.First(p => p.kind == "circuit"); var end = circ.pts.OrderByDescending(p => V.Dot((p - focal).Norm, d)).First(); var a = focal + d * plazaR; var m = (a + end) * .5f + d.Perp * (R(-.18f, .18f) * V.Dist(a, end)); AddPath(Chaikin(new List<V> { a, m, end }, 3, false), 1.5f, "spoke"); }

  // ---- rooms: the biggest voids between the paths become places, the biggest one stays open
  void Rooms() {
    if (o.error != null) return; string[] kinds = formal ? new[] { "garden", "garden", "garden", "garden", "play", "picnic" } : ParkRooms(); if (!formal && s.variant == "reserve" && o.area > 14000) kinds = kinds.Concat(Enumerable.Range(0, 34).Select(k => (k % 5) switch { 0 => "garden", 1 => "picnic", 2 => "pergola", 3 => "garden", _ => "play" })).ToArray();
    int max = formal ? 4 : o.area < 1500 ? 1 : o.area < 4000 ? 3 : o.area < 12000 ? 5 : Math.Min(40, 7 + (int)((o.area - 12000) / 5000)); int k0 = !formal && o.area < 1500 && kinds[0] == "meadow" ? 1 : 0;
    var free = new float[edge.Length]; for (int i = 0; i < edge.Length; i++) free[i] = !inside[i] || V.Dist(C(i), focal) < plazaR + 2 ? -1 : MathF.Min(edge[i] - 1.5f, path[i] - 1) - (hilly ? 45 * MathF.Max(0, rough[i] - .13f) : 0); foreach (var r in o.rooms) Shut(r); void Shut(Room r) { for (int i = 0; i < free.Length; i++) if (free[i] > 0) free[i] = MathF.Min(free[i], V.Dist(C(i), r.c) - r.r - 3); }
    for (int k = 0; k < max && k + k0 < kinds.Length; k++) { float best = 0; V at = default;
      for (int i = 0; i < free.Length; i++) if (free[i] > best) { best = free[i]; at = C(i); }
      string kind = kinds[k + k0]; if (best < (kind == "meadow" ? 6 : 4)) break; float rr = MathF.Min(best, kind == "meadow" ? 20 : kind == "play" ? 7 : 6); var room = new Room { kind = kind, c = at, r = rr }; o.rooms.Add(room); Shut(room); if (kind == "meadow") meadow = room; }
    foreach (var r in o.rooms.Where(r => r.kind != "meadow" && !(formal && r.kind == "garden"))) { var n = OnNetwork(r.c); if (V.Dist(n, r.c) < r.r + .5f) continue; var from = r.c + (n - r.c).Norm * MathF.Max(1, r.r - 1.6f); Link(from, 1.5f, "side", .8f); }
  }

  void Paint() {
    if (o.error != null) return;
    for (int i = 0; i < edge.Length; i++) { if (!inside[i]) continue; var c = C(i); float w = Noise(c, 9, 11), big = Noise(c, 24, 21); var g = Ground.Lawn;
      if (!formal) { bool open = meadow != null && V.Dist(c, meadow.c) < meadow.r; if (!open && path[i] > 2.2f + w * 2 && (edge[i] < 3 + 5 * w || big > .56f)) g = Ground.Wild; }
      if (V.Dist(c, focal) < plazaR + .4f) g = Ground.Sand;
      foreach (var r in o.rooms) { float d = V.Dist(c, r.c) + (w - .5f) * (formal ? 0 : 2.4f); if (d < r.r) g = r.kind switch { "play" => Ground.Sand, "picnic" => Ground.Sand, "pergola" => d < r.r * .9f ? Ground.Sand : g, _ => r.kind == "garden" ? Ground.Lawn : g }; }
      o.ground[i] = g; }
  }
  // the fence round the whole place, open at every entrance and wherever a path, a prop or the water is in the way; which fence it is, the mod decides
  void Border() { if (o.error != null || !s.fence) return; const float inset = .35f; bool wheels = s.style is Style.Farm or Style.Parking or Style.Depot or Style.Retail or Style.Camp or Style.Solar or Style.Golf; float gap = wheels ? 4.5f : s.style == Style.Cemetery ? 3 : 2.4f;
    var run = new List<V>(); V dir = default; void End() { if (run.Count > 1 && Length(run) > 1.6f) o.border.Add(new List<V>(run)); run.Clear(); }
    for (int k = 0; k < s.ring.Count; k++) { V a = s.ring[k], b = s.ring[(k + 1) % s.ring.Count], t = (b - a).Norm, n = t.Perp; float l = V.Dist(a, b); if (l < .05f) continue; if (!In((a + b) * .5f + n * .3f)) n = n * -1; if (run.Count > 0 && V.Dot(dir, t) < .9f) { var c = run[^1]; End(); run.Add(c); } dir = t; bool first = true;
      for (float x = MathF.Min(inset, l / 2); x <= l - MathF.Min(inset, l / 2) + .01f; x += .5f) { var p = a + t * x + n * inset; bool shut = o.gates.All(g => V.Dist(g, p) > gap) && PathAt(p) >= 1 && In(p) && (wet == null || I(p) < 0 || !wet[I(p)]) && (s.taken == null || !s.taken(p)) && !o.props.Any(e => !e.flat && V.Dist(e.p, p) < e.w + e.d && Hit(new Prop { p = p, w = .1f, d = .1f }, e, 0));
        if (!shut) { End(); first = true; continue; } if (first || run.Count < 2) run.Add(p); else run[^1] = p; if (first && run.Count > 1) { first = false; run.Add(p); } } }
    End(); }

  // ---- props: exact oriented footprints against paths, outline and everything already placed
  public static readonly Dictionary<string, (float w, float d)> Size = new() { ["PC Bench"] = (2.3f, .6f), ["Light_Normal"] = (.4f, .4f), ["GazeboA"] = (5.2f, 5.2f), ["PergolaC"] = (4.9f, 4.7f), ["PicnicTable"] = (1.7f, 1.7f), ["Playground"] = (3.8f, 1.9f), ["SmallSlide"] = (1.3f, 5.4f), ["CementBushRound"] = (6.4f, 6.4f), ["VenusBlendered"] = (.7f, .7f), ["RoseVase"] = (2.5f, 2.4f), ["PurpleVase"] = (2.9f, 2.9f), ["Rosier_A"] = (2.5f, 2.4f), ["Back_Shrub"] = (2.4f, 2f), ["Tropical"] = (4.1f, 3.9f), ["PlazaFlowersA"] = (6.7f, 6.1f), ["StatueHorse"] = (3.8f, 3.8f), ["PergolaA"] = (5.4f, 4.3f), ["PergolaB"] = (5.7f, 5.1f), ["BarbecueA"] = (2.3f, 1.4f), ["Filler_PlantsC"] = (4.1f, 3.8f), ["Filler_PlantsG"] = (5f, 5f), ["Filler_PlantsE"] = (4f, 4f) };
  static V[] Corners(V p, float yaw, float w, float d) { float a = yaw * MathF.PI / 180; var f = new V(MathF.Sin(a), MathF.Cos(a)); var r = new V(f.z, -f.x); return new[] { p + r * (w / 2) + f * (d / 2), p + r * (w / 2) - f * (d / 2), p - r * (w / 2) - f * (d / 2), p - r * (w / 2) + f * (d / 2) }; }
  public static bool Hit(Prop a, Prop b, float gap) { if (V.Dist(a.p, b.p) > (a.w + a.d + b.w + b.d) / 2 + gap) return false; var A = Corners(a.p, a.yaw, a.w + gap, a.d + gap); var B = Corners(b.p, b.yaw, b.w, b.d); foreach (var q in new[] { A, B }) for (int i = 0; i < 2; i++) { var n = (q[i + 1] - q[i]).Norm; if (A.Max(p => V.Dot(p, n)) < B.Min(p => V.Dot(p, n)) || B.Max(p => V.Dot(p, n)) < A.Min(p => V.Dot(p, n))) return false; } return true; }
  bool Put(string name, V p, float yaw, float gap = .4f, bool onPlaza = false) { var z = Size[name]; var q = new Prop { name = name, p = p, yaw = yaw, w = z.w, d = z.d }; foreach (var c in Corners(p, yaw, z.w, z.d).Append(p)) { if (EdgeAt(c) < .4f) return false; if (!onPlaza && PathAt(c) < .15f) return false; } if (o.props.Any(e => !e.flat && Hit(q, e, gap))) return false; o.props.Add(q); return true; }
  static float Face(V from, V to) => MathF.Atan2(to.x - from.x, to.z - from.z) * 180 / MathF.PI;
  T Pick<T>(params T[] a) => a[rnd.Next(a.Length)];

  void Focal() {
    if (o.error != null) return; float inner = plazaR - 1.5f; // clear radius inside the ring walk
    if (s.variant == "reserve") Put(inner >= 5f && Has("PC Lookout") && Fit("PC Lookout", inner) ? "PC Lookout" : Has("PC Shelter") && Fit("PC Shelter", inner) ? "PC Shelter" : "PicnicTable", focal, Face(focal, o.gates.Count > 0 ? o.gates[0] : focal + new V(0, -1)), .3f, true); // no bandstand in the wild
    else if (inner >= 5f) Put(formal ? Is("Obelisk") ? "PC Obelisk" : Is("Statue") ? "StatueHorse" : "PC Fountain" : Pick("PC Bandstand", "GazeboA", "PC Fountain"), focal, Face(focal, o.gates.Count > 0 ? o.gates[0] : focal + new V(0, -1)), .3f, true); else if (inner >= 3.2f) Put(Pick("GazeboA", "StatueHorse"), focal, 0, .3f, true); else Put(Pick("VenusBlendered", "RoseVase"), focal, 0, .3f, true);
    int n = plazaR > 5 ? 4 : 3; float a0 = R(0, (2 * MathF.PI)); for (int i = 0; i < n; i++) { float a = a0 + i * (2 * MathF.PI) / n; var d = new V(MathF.Cos(a), MathF.Sin(a)); var p = focal + d * (plazaR + 2.1f); Put("PC Bench", p, Face(p, focal)); } // seats round the centre, looking in
    if (meadow != null && look != "Open lawns") { string pond = meadow.r > 17.5f && look != "" ? "PC Lake" : meadow.r > 11.5f ? "PC Pond" : "PC Pond small"; if (meadow.r > 7) { float y = Face(meadow.c, OnNetwork(meadow.c)) + 90; if (Put(pond, meadow.c, y, 2.6f)) foreach (int sd in new[] { -1, 1 }) { var p = meadow.c + Dir(y - 90 + sd * 16) * (Size[pond].d / 2 + 1.9f); Put("PC Bench", p, Face(p, meadow.c)); } } if (!o.props.Any(e => e.name.StartsWith("PC Lake") || e.name.StartsWith("PC Pond"))) foreach (var n2 in new[] { "PC Lake", "PC Pond", "PC Pond small" }) { bool wet2 = false; foreach (float tn in new[] { 0f, 45f, 90f, 135f }) if (Spot(n2, 2.6f, q => V.Dist(q, meadow.c), q => tn, 1.2f)) { wet2 = true; break; } if (!wet2) continue; var lk = o.props[^1]; foreach (int sd in new[] { -1, 1 }) { var bf = Dir(lk.yaw); var bp = lk.p + bf * (sd * (lk.d / 2 + 1.9f)); Put("PC Bench", bp, Face(bp, lk.p)); } break; } } // a pond in the open lawn, seats looking over it
    if (formal) ParkPieces();
    foreach (var r in o.rooms) switch (r.kind) {
      case "play": { float y = Face(r.c, OnNetwork(r.c)); Put("Playground", r.c + Dir(y + 90) * 2.2f, y); if (r.r > 5) Put("SmallSlide", r.c - Dir(y + 90) * 2.4f, y); for (int i = -1; i <= 1; i += 2) { var p = r.c + Dir(y + 90 * i + 25 * i) * (r.r - .2f); Put("PC Bench", p, Face(p, r.c)); } break; } // parents sit at the rim
      case "picnic": { int m = r.r > 5 ? 4 : 3; float a = R(0, 360); for (int i = 0; i < m; i++) Put("PicnicTable", r.c + Dir(a + i * 360f / m) * (r.r * .48f), a + i * 360f / m); Put("BarbecueA", r.c, a + 45, .3f); break; }
      case "pergola": { float y = Face(r.c, OnNetwork(r.c)); Put(Pick("PergolaA", "PergolaB", "PergolaC"), r.c, y); break; }
      case "garden": { if (formal && o.props.Any(e => (e.name.StartsWith("PC Parterre") || e.name is "PC Pergola" or "PC Long pool") && V.Dist(e.p, r.c) < r.r + 5)) break; Put(formal ? "RoseVase" : "Rosier_A", r.c, 0); int m = 6; float a = formal ? 0 : R(0, 60); string f = Pick("Rosier_A", "PurpleVase", "RoseVase"); if (r.r > 3.8f) for (int i = 0; i < m; i++) Put(f, r.c + Dir(a + i * 60) * (r.r - 1.6f), a + i * 60, .1f); break; } }
    if (!formal) ParkPieces();
    foreach (var r in o.rooms.Where(r => r.kind != "meadow").ToList()) if (!o.props.Any(p => V.Dist(p.p, r.c) < r.r)) o.paths.RemoveAll(q => q.kind == "side" && q.pts.Any(p => V.Dist(p, r.c) < r.r)); // nothing fitted: no path to nowhere
  }
  static bool Fit(string n, float r) => MathF.Max(Size[n].w, Size[n].d) / 2 < r;
  public static V Dir(float deg) { float a = deg * MathF.PI / 180; return new V(MathF.Sin(a), MathF.Cos(a)); }
  // how leafy a spot will be; furniture is placed before trees, so both read this same field and agree
  float Leaf(V p) { float e = EdgeAt(p); if (e < 0) return 0; float v = .62f * Noise(p, 19, 5) + .25f * Noise(p, 7, 6) + .34f * (1 - Smooth(2, 15, e)) + LeafMore; if (meadow != null) { float d = V.Dist(p, meadow.c); v = d < meadow.r ? 0 : v + .22f * (1 - Smooth(0, 6, d - meadow.r)); } foreach (var r in o.rooms) if (r != meadow) { float d = V.Dist(p, r.c) - r.r; v = d < .8f ? 0 : v + .15f * (1 - Smooth(.8f, 5, d)); } return v; }

  void Furnish() {
    if (o.error != null) return; int lampSide = 1;
    foreach (var q in o.paths.Where(p => p.kind != "plaza")) { float len = 0; for (int i = 0; i + 1 < q.pts.Count; i++) len += V.Dist(q.pts[i], q.pts[i + 1]); if (len < 9) continue;
      float lampStep = formal ? 22 : 30; int n = Math.Max(1, (int)MathF.Round(len / lampStep)); for (int i = 0; i < n; i++) { var (p, t) = At(q, len * (i + .5f) / n); var side = t.Perp * lampSide; if (!formal) lampSide = -lampSide; for (int k = 0; k < (formal ? 2 : 1); k++) { var at = p + side * (k == 0 ? 1 : -1) * (q.width / 2 + .7f); Put("Light_Normal", at, Face(at, p), .3f); } }
      if (q.width < 2 && q.kind != "spoke") continue; int b = (int)MathF.Round(len / (formal ? 24 : 32)); for (int i = 0; i < b; i++) { float at = len * (i + 1f) / (b + 1); var (p, t) = At(q, at); // benches: leaves behind the back, the open side in front
        V l = t.Perp, r = t.Perp * -1; bool left = Leaf(p + l * 6) > Leaf(p + r * 6); foreach (var sd in formal ? new[] { l, r } : new[] { left ? l : r }) { var c = p + sd * (q.width / 2 + .95f); Put("PC Bench", c, Face(c, p)); } } }
  }
  static (V p, V t) At(Path q, float d) { for (int i = 0; i + 1 < q.pts.Count; i++) { float l = V.Dist(q.pts[i], q.pts[i + 1]); if (d <= l || i + 2 == q.pts.Count) return (q.pts[i] + (q.pts[i + 1] - q.pts[i]) * (l < 1e-4f ? 0 : MathF.Min(1, d / l)), (q.pts[i + 1] - q.pts[i]).Norm); d -= l; } return (q.pts[0], new V(1, 0)); }

  readonly HashSet<(int, int)> cells = new();
  bool Tree(V p, int sp, float space, float trunk = 1.1f) { if (sp < 2 && Is("Pine")) sp = 2; if (sp < 2 && s.style != Style.Farm) { space = MathF.Max(space, formal ? 6.9f : s.variant == "reserve" ? 6.5f : 8.6f); if (s.style == Style.Natural) trunk = MathF.Max(trunk, 2.4f); } if (sp == 3) space = MathF.Max(space, 7); var c = ((int)MathF.Floor(p.x / 4), (int)MathF.Floor(p.z / 4)); if (cells.Contains(c) || EdgeAt(p) < 1.2f || PathAt(p) < trunk) return false; if (V.Dist(p, focal) < plazaR + (sp < 2 && s.style == Style.Natural ? 6 : 3) && s.style <= Style.Plaza) return false; if (NearTree(p, space) < space) return false; var q = new Prop { p = p, w = 1, d = 1 }; if (o.props.Any(e => !e.flat && Hit(q, e, .5f))) return false; cells.Add(c); o.trees.Add(new Tree { p = p, species = sp }); var tc = TreeCell(p); if (!treeAt.TryGetValue(tc, out var tl)) treeAt[tc] = tl = new List<V>(); tl.Add(p); return true; }
  // trees by 12 m squares, so a large place does not compare every tree with every other; the distance to the nearest one, or 99 if none is within reach
  readonly Dictionary<(int, int), List<V>> treeAt = new(); static (int, int) TreeCell(V p) => ((int)MathF.Floor(p.x / 12), (int)MathF.Floor(p.z / 12));
  float NearTree(V p, float reach) { float m = 99; var (a, b) = TreeCell(p); int r = (int)MathF.Ceiling(reach / 12); for (int x = a - r; x <= a + r; x++) for (int z = b - r; z <= b + r; z++) if (treeAt.TryGetValue((x, z), out var l)) foreach (var t in l) m = MathF.Min(m, V.Dist(t, p)); return m; }
  bool Bush(V p) => Tree(p, 5 + Math.Min(2, (int)(Noise(p, 11, 13) * 3)), 2.2f, 1.2f);
  void Plant() {
    if (o.error != null) return;
    if (formal) { int sp = rnd.Next(2) == 0 ? 8 : 2; foreach (var q in o.paths.Where(p => p.kind is "axis" or "main" or "circuit")) { float len = 0; for (int i = 0; i + 1 < q.pts.Count; i++) len += V.Dist(q.pts[i], q.pts[i + 1]); int n = Math.Max(1, (int)(len / 9.5f)); for (int i = 0; i < n; i++) { var (p, t) = At(q, len * (i + .5f) / n); Tree(p + t.Perp * 3.6f, sp, 5.6f); Tree(p - t.Perp * 3.6f, sp, 5.6f); } } // allees
      for (int k = 0; k < s.ring.Count; k++) { V a = s.ring[k], b = s.ring[(k + 1) % s.ring.Count]; float l = V.Dist(a, b); int n = Math.Max(1, (int)(l / 11)); for (int i = 0; i < n; i++) { var p = a + (b - a) * ((i + .5f) / n); var m = (b - a).Norm.Perp; var c = p + m * 3.8f; if (EdgeAt(c) < 0) c = p - m * 3.8f; Tree(c, 4, 5.6f); } } return; }
    var cand = new List<V>(); for (float x = o.ox; x < o.ox + W; x += 3.1f) for (float z = o.oz; z < o.oz + H; z += 3.1f) cand.Add(new V(x + R(0, 3.1f), z + R(0, 3.1f)));
    foreach (var p in cand.OrderByDescending(p => Leaf(p) + R(0, .08f))) { float v = Leaf(p); if (v < (s.variant == "reserve" ? .36f : .57f)) break; Tree(p, (int)(Noise(p, 26, 9) * 2.999f), v > .66f ? 4.6f : 6.2f); } // one species per patch of ground, so groves read as groves
    int solo = (int)(o.area / 900); for (int i = 0, tries = 0; i < solo && tries < 200; tries++) { var p = cand[rnd.Next(cand.Count)]; if (EdgeAt(p) > 5 && Leaf(p) > .15f && Tree(p, 0, 11, 2)) i++; } // single specimens on the lawns
    foreach (var p in cand.OrderBy(_ => rnd.Next())) { float v = Leaf(p); if (v < .5f || PathAt(p) > 7) continue; float near = NearTree(p, 5); if (near < 1.5f || near > 4.5f || rnd.NextDouble() > .55) continue; Bush(p); } // understorey only where a grove meets a path
  }
}}
