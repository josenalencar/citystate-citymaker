// One outline may lie across a road, a stream or a building. The tool then lays out every side as a place of its own: its edge follows the road, its entrances open onto it,
// and its ground sits at the height of that road. All sides are built together and removed together.
using System; using System.Collections.Generic; using System.Linq; using ParkComposer; using UnityEngine;

public partial class StudioTool {
  sealed class Piece { public List<Vector3> ring, entries; public List<List<V>> holes; public Plan plan; public List<(Prop p, Vector3 at, bool ok)> items; public HashSet<(int, int)> taken; public float plane, water; public bool hasWater, noRoad; public List<int> fronts; public string problem; }
  readonly List<Piece> pieces = new List<Piece>(); bool trimmed; IEnumerable<Piece> Good_ => pieces.Where(q => q.problem == null);
  bool WaterKind => K.style is Style.Marina or Style.Riverside or Style.Beach;

  static bool Stands(Vector3 v, Vector3 half) { if (!Physics.CheckBox(v, half, Quaternion.identity, Raycaster._.terraformingBlockers, QueryTriggerInteraction.Ignore)) return false; if (Time.time > padUntil) return true; foreach (var c in Physics.OverlapBox(v, half, Quaternion.identity, Raycaster._.terraformingBlockers, QueryTriggerInteraction.Ignore)) if (c.name != PadName) return true; return false; } // the pad that levels the ground lives for ten seconds after a build and is nothing that stands there
  internal const string PadName = "Studio level pad"; static float padUntil;
  static bool Busy(Vector3 v) => Stands(v, new Vector3(.5f, 3, .5f)) || Physics.Raycast(v + Vector3.up * 60, Vector3.down, 58, Raycaster._.roadsOnly, QueryTriggerInteraction.Ignore);
  bool Blocked(V v) { var q = new Vector3(v.x, 0, v.z); q.y = H(q); return Surface(q, out _) ? !WaterKind : Busy(q); }
  // the drawn or painted shape without what is already there, as separate outlines, largest first
  System.Collections.IEnumerator Split(Action<List<(List<V> ring, List<List<V>> holes)>> done) {
    Physics.SyncTransforms(); trimmed = false; var a = mode == Mode.Points || area == null ? Area.From(ring.Select(v => new V(v.x, v.z)).ToList()) : area; var spots = new List<V>(); a.Trim(v => { spots.Add(v); return false; }); if (Late) yield return null; var hit = new HashSet<(float, float)>(); foreach (var v in spots) { if (Blocked(v)) hit.Add((v.x, v.z)); if (Late) yield return null; } var b = hit.Count == 0 ? a : a.Trim(v => hit.Contains((v.x, v.z))); trimmed = !ReferenceEquals(a, b);
    if (!trimmed && mode == Mode.Points) { done(new List<(List<V>, List<List<V>>)> { (ring.Select(v => new V(v.x, v.z)).ToList(), new List<List<V>>()) }); yield break; } // nothing in the way: exactly what was drawn
    done(b.Shapes(150).Take(12).ToList()); }

  void Use(Piece q) { ring.Clear(); ring.AddRange(q.ring); entries.Clear(); entries.AddRange(q.entries); holes = q.holes; plan = q.plan; items = q.items; taken = q.taken; plane = q.plane; water = q.water; hasWater = q.hasWater; noRoad = q.noRoad; fronts = q.fronts; problem = q.problem; }
  static float Away(List<V> g, Vector3 p) { float m = 1e9f; var v = new V(p.x, p.z); for (int i = 0; i < g.Count; i++) { V a = g[i], d = g[(i + 1) % g.Count] - a; float l = V.Dot(d, d), t = l < 1e-6f ? 0 : Mathf.Clamp01(V.Dot(v - a, d) / l); m = Mathf.Min(m, V.Dist(a + d * t, v)); } return m; }

  // laying out a large place takes a second, so it is spread over many frames (and the planning itself runs beside the game): the city never stops
  Coroutine job; bool running; static bool instant; readonly System.Diagnostics.Stopwatch slice = new System.Diagnostics.Stopwatch(); List<Vector3> heldRing, heldEntries; internal bool Planning => running; bool Late => !instant && slice.ElapsedMilliseconds >= 5;
  void Abort() { if (!running) return; if (job != null) StopCoroutine(job); job = null; running = false; ring.Clear(); ring.AddRange(heldRing); entries.Clear(); entries.AddRange(heldEntries); pieces.Clear(); problem = null; plan = null; }
  void Compose(Action then = null) {
    Abort(); heldRing = ring.ToList(); heldEntries = entries.ToList(); running = true; var e = Pump(Composing(), then); if (instant) { while (e.MoveNext()) { } return; } var c = StartCoroutine(e); job = running ? c : null; }
  System.Collections.IEnumerator Pump(System.Collections.IEnumerator e, Action then) { long worst = 0; float t0 = Time.realtimeSinceStartup; while (true) { slice.Restart(); bool more; try { more = e.MoveNext(); } catch (Exception x) { SceneryStudio.I.LogError("laying out: " + x); running = false; job = null; ring.Clear(); ring.AddRange(heldRing); entries.Clear(); entries.AddRange(heldEntries); pieces.Clear(); ClearGhosts(); problem = "This shape could not be laid out: change it a little"; plan = new Plan(); break; } worst = Math.Max(worst, slice.ElapsedMilliseconds); if (!more) break; yield return null; }
    running = false; job = null; if (worst > 30 && !instant) SceneryStudio.I.Log($"preview {K.name}: longest step {worst} ms, {Time.realtimeSinceStartup - t0:0.0} s in all"); then?.Invoke(); StudioBar.Refresh(); }

  System.Collections.IEnumerator Composing() {
    ClearGhosts(); pieces.Clear(); others.Clear(); problem = null; plan = null; stage = Stage.Preview; void Stop(string why) { problem = why; plan = new Plan(); Show(); }
    waiting = !WaterKnown(); if (waiting) { Stop("The city is still loading its rivers: the plan appears in a few seconds"); yield break; }
    var drawn = ring.ToList(); if (mode == Mode.Points && drawn.Any(v => Mathf.Max(Mathf.Abs(v.x), Mathf.Abs(v.z)) > SG.HALFWORLD - 3)) { Stop("Over the edge of the map"); yield break; }
    List<(List<V> ring, List<List<V>> holes)> outs = null; var cut = Split(r => outs = r); while (cut.MoveNext()) yield return null; if (outs.Count == 0) { Stop(trimmed ? "No free ground here" : "Too small"); yield break; }
    var chosen = entries.GroupBy(e => Enumerable.Range(0, outs.Count).OrderBy(i => Away(outs[i].ring, e)).First()).ToDictionary(g => g.Key, g => g.ToList());
    for (int i = 0; i < outs.Count; i++) { ring.Clear(); ring.AddRange(outs[i].ring.Select(v => new Vector3(v.x, 0, v.z))); holes = outs[i].holes; entries.Clear(); if (chosen.TryGetValue(i, out var es)) entries.AddRange(es);
      items = new List<(Prop, Vector3, bool)>(); taken = new HashSet<(int, int)>(); fronts = new List<int>(); noRoad = true; hasWater = false; problem = null; plan = null; var lay = Layout(); while (lay.MoveNext()) yield return null;
      pieces.Add(new Piece { ring = ring.ToList(), entries = entries.ToList(), holes = holes, plan = plan, items = items, taken = taken, plane = plane, water = water, hasWater = hasWater, noRoad = noRoad, fronts = fronts, problem = problem }); }
    var first = Good_.FirstOrDefault() ?? pieces[0]; Use(first); noRoad = Good_.All(q => q.noRoad); entries.Clear(); entries.AddRange(pieces.SelectMany(q => q.entries)); if (mode == Mode.Points) { ring.Clear(); ring.AddRange(drawn); } Show(); }

  // the way in belongs to the side it was placed on; the other sides keep theirs
  bool OnFront(Vector3 p, out Vector3 at, out Piece side) { at = p; side = null; float best = 1e9f; foreach (var q in Good_) if (!q.noRoad && OnFront(q, p, out var v) && Flat(v - p) < best) { best = Flat(v - p); at = v; side = q; } return side != null; }
  static bool OnFront(Piece q, Vector3 p, out Vector3 at) { at = p; float best = 1e9f; foreach (int i in q.fronts) { Vector3 a = q.ring[i], b = q.ring[(i + 1) % q.ring.Count]; float l = Flat(b - a); if (l < 3) continue; float t = Mathf.Clamp(Vector3.Dot(p - a, b - a) / (l * l), Mathf.Min(.5f, 3 / l), 1 - Mathf.Min(.5f, 3 / l)); var v = Vector3.Lerp(a, b, t); v.y = 0; float d = Flat(v - p); if (d < best) { best = d; at = v; } } return best < 1e8f; }

  static double Cost(Plan p) => p.props.Sum(e => e.flat ? 2.0 : 15.0) + p.trees.Count * 5.0 + (p.paths.Count + p.border.Count) * 15.0 + p.area * .5; // hundreds of small pieces: a quarter of what the game asks for a single prop
  float Monthly() => Good_.Sum(q => Upkeep.Monthly(K.name, (float)q.plan.area));
  double Cost() => Good_.Sum(q => Cost(q.plan));
  string Note() { var l = Good_.Select(q => q.plan.note).Where(n => !string.IsNullOrEmpty(n)).ToList(); int n = Good_.Count(); return n < 2 ? l.FirstOrDefault() ?? "" : $"{n} parts" + (l.Count > 0 ? ": " + string.Join(" + ", l.Take(3)) : ""); }
  string Rest() { int bad = pieces.Count(q => q.problem != null); return bad > 0 && problem == null ? $"{bad} part{(bad > 1 ? "s" : "")} left as it is: {pieces.First(q => q.problem != null).problem.ToLower()}" : noRoad ? (motorway ? "Only a motorway beside it: no entrance" : "No road beside it") : null; }

  void Build() {
    var sw = System.Diagnostics.Stopwatch.StartNew(); double cost = Cost(); var todo = Good_.ToList(); int group = todo.Count > 1 ? 1 + SceneryStudio.Places.Select(p => p.group).DefaultIfEmpty(0).Max() : 0; string note = Note(), name = K.name; pads.Clear(); int n = 0;
    foreach (var q in todo) { Use(q); BuildPiece(group); n += q.items.Count; }
    if (pads.Count > 0) PropTool._.LevelGround(new List<GameObject>(pads)); pads.Clear(); foreach (var (pl, trees, lay) in planting) TerrainBlend._.StartCoroutine(Plant(pl, trees, lay)); planting.Clear();
    Budget._.Charge(cost); Upkeep.Balance(); Cars.Rebuild(); Movers.Rebuild(); if (note.Length > 0) SGModAPI.Notify(name + ": " + note, 5); SFX._.PlayUI("prop"); SceneryStudio.I.Log($"built {name}: {todo.Count} parts, {n} props in {sw.ElapsedMilliseconds} ms"); seed++; Cancel(); }
  readonly List<GameObject> pads = new List<GameObject>(); readonly List<(Place, List<(byte, Vector3)>, Action)> planting = new List<(Place, List<(byte, Vector3)>, Action)>();

  // a levelled place must meet its road, and must not lie below the river or the sea next to it
  float Sill => K.style is Style.Farm or Style.Solar or Style.Parking or Style.Retail or Style.Depot or Style.Camp or Style.Golf ? .3f : .6f;   // the step between street and place at the entrance: hardly any where wheels go in
  void Seat() {
    if (!K.level) return; if (plan.steps != null) plane = plan.level; if (!noRoad && plan.gates.Count > 0) { var g = new Vector3(plan.gates[0].x, 0, plan.gates[0].z); float h = H(g); h -= Slope(plan.gates[0]); plane = Mathf.Clamp(plane, h - Sill, h + Sill); }
    var pl = Ring(ring); for (int i = 0; i < ring.Count; i++) { Vector3 a = ring[i], b = ring[(i + 1) % ring.Count]; float l = Flat(b - a); var o = Vector3.Cross(Vector3.up, (b - a).normalized); if (pl.Inside((a + b) / 2 + o)) o = -o; for (float t = 0; t < l; t += 6) foreach (float d in new[] { 3f, 9f, 16f }) if (Surface(Vector3.Lerp(a, b, t / l) + o * d, out float s)) { var e = Vector3.Lerp(a, b, t / l); plane = Mathf.Max(plane, s + .6f - Slope(new V(e.x, e.z))); } } }

  // 0 no road here, 1 a street one can walk or turn in from, 2 a motorway
  bool motorway; static int RoadAt(Vector3 q) { if (!Physics.CheckSphere(q, 1, Raycaster._.roadsSidewalks)) return 0; var r = Raycaster._.RaycastRoads(8, q); return r != null && r.roadData != null && r.roadData.RoadMesh().sidewalkType == SidewalkType.Highspeed ? 2 : 1; }
  // the outline keeps a little off the road: paths, tracks and driveways run on until they touch it
  void Doorstep() {
    if (noRoad) return; foreach (var g in plan.gates.ToList()) { int k = Enumerable.Range(0, ring.Count).OrderBy(i => Off(i, g)).First(); Vector3 a = ring[k], b = ring[(k + 1) % ring.Count]; var o = Vector3.Cross(Vector3.up, (b - a).normalized); if (Ring(ring).Inside((a + b) / 2 + o * .5f)) o = -o; float gap = 0; bool found = false;
      while (gap < 14 && !found) { gap += .4f; var q = At3(g) + o * gap; q.y = H(q); found = Physics.CheckSphere(q, .3f, Raycaster._.roadsSidewalks); } if (!found || gap < .5f) continue; var end = new V(g.x + o.x * (gap + .2f), g.z + o.z * (gap + .2f));
      foreach (var p in plan.paths) { if (p.closed || p.pts.Count < 2) continue; if (V.Dist(p.pts[0], g) < .8f) p.pts.Insert(0, end); else if (V.Dist(p.pts[p.pts.Count - 1], g) < .8f) p.pts.Add(end); }
      string tile = K.style is Style.Depot or Style.Parking or Style.Retail ? "PC Yard 2" : K.style is Style.Farm or Style.Solar ? "PC Track" : null; if (tile == null) continue; float s = tile == "PC Track" ? 4 : 2, yaw = Mathf.Atan2(o.x, o.z) * Mathf.Rad2Deg; int half = tile == "PC Track" ? 0 : 1; var side = Vector3.Cross(Vector3.up, o);
      for (float at = gap + .15f - s / 2; at > -s / 2 + .05f; at -= s) for (int c = -half; c <= half; c++) { var v = At3(g) + o * at + side * (c * s); plan.props.Add(new Prop { name = tile, p = new V(v.x, v.z), yaw = yaw, w = s, d = s, flat = true, step = true }); } } }
  float Off(int i, V g) { V a = new V(ring[i].x, ring[i].z), b = new V(ring[(i + 1) % ring.Count].x, ring[(i + 1) % ring.Count].z), d = b - a; float l = V.Dot(d, d), t = l < 1e-6f ? 0 : Mathf.Clamp01(V.Dot(g - a, d) / l); return V.Dist(a + d * t, g); }

  // a trail on a slope lies on a ledge: a level strip along it that the game presses the ground to. The heights of all trails of a place are worked out together, so that they rise gently and are level with each other wherever they meet or pass close by
  static Dictionary<Path, List<Vector3>> Ledges(List<Path> paths) {
    var res = new Dictionary<Path, List<Vector3>>(); var at = new List<Vector3>(); var ground = new List<float>(); var from = new List<int>(); var hubs = new List<(int, int)>(); var links = new List<(int a, int b, float w)>();
    foreach (var q in paths) { int s = at.Count; for (int i = 0; i + 1 < q.pts.Count; i++) { float d = V.Dist(q.pts[i], q.pts[i + 1]); int m = Mathf.Max(1, Mathf.RoundToInt(d / 1.5f)); for (int k = 0; k < m; k++) at.Add(Vector3.Lerp(At3(q.pts[i]), At3(q.pts[i + 1]), k / (float)m)); } at.Add(At3(q.pts[q.pts.Count - 1])); from.Add(s); for (int i = s + 1; i < at.Count; i++) links.Add((i - 1, i, 1)); if (q.kind == "plaza") hubs.Add((s, at.Count)); }
    from.Add(at.Count); var line = new int[at.Count]; for (int p = 0; p < paths.Count; p++) for (int i = from[p]; i < from[p + 1]; i++) line[i] = p;
    var near = new Dictionary<(int, int), List<int>>(); for (int i = 0; i < at.Count; i++) { var v = at[i]; v.y = H(v); at[i] = v; ground.Add(v.y); var c = (Mathf.FloorToInt(v.x / 5), Mathf.FloorToInt(v.z / 5)); for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) if (near.TryGetValue((c.Item1 + a, c.Item2 + b), out var l)) foreach (int o in l) { if (line[o] == line[i] && i - o < 5) continue; float d = new Vector2(at[o].x - v.x, at[o].z - v.z).magnitude; if (d < 5) links.Add((o, i, d < 2 ? 4 : 2 - .35f * d)); } if (!near.TryGetValue(c, out var mine)) near[c] = mine = new List<int>(); mine.Add(i); }
    var sum = new float[at.Count]; var w = new float[at.Count]; for (int r = 0; r < 150; r++) { for (int i = 0; i < at.Count; i++) { sum[i] = ground[i] * .06f + at[i].y; w[i] = 1.06f; } foreach (var (a, b, k) in links) { sum[a] += k * at[b].y; w[a] += k; sum[b] += k * at[a].y; w[b] += k; } for (int i = 0; i < at.Count; i++) { var v = at[i]; v.y = sum[i] / w[i]; at[i] = v; } foreach (var (a, b) in hubs) { float y = 0; for (int i = a; i < b; i++) y += at[i].y; y /= b - a; for (int i = a; i < b; i++) { var v = at[i]; v.y = y; at[i] = v; } } }
    for (int p = 0; p < paths.Count; p++) res[paths[p]] = at.GetRange(from[p], from[p + 1] - from[p]); return res; }
  static GameObject Ledge(Path q, List<Vector3> l) {
    if (l.Count < 3) return null; var vs = new List<Vector3>(); var ix = new List<int>(); var mid = l[l.Count / 2]; float half = q.width / 2 + 1.7f; for (int i = 0; i < l.Count; i++) { var t = l[Mathf.Min(i + 1, l.Count - 1)] - l[Mathf.Max(i - 1, 0)]; t.y = 0; var s = Vector3.Cross(Vector3.up, t.normalized) * half; vs.Add(l[i] - s - mid); vs.Add(l[i] + s - mid); if (i == 0) continue; int b = 2 * i; ix.AddRange(new[] { b - 2, b, b - 1, b - 1, b, b + 1, b - 2, b - 1, b, b - 1, b + 1, b }); }
    var ms = new Mesh(); ms.SetVertices(vs); ms.SetTriangles(ix, 0); ms.RecalculateBounds(); var o = new GameObject(PadName) { layer = 11 }; o.transform.position = mid; o.AddComponent<MeshFilter>().sharedMesh = ms; o.AddComponent<MeshCollider>().sharedMesh = ms; Destroy(o, 10); padUntil = Time.time + 11; return o; }

  internal static void Remove(Place pl) { if (!SceneryStudio.Places.Contains(pl)) return; foreach (var p in Together(pl)) RemoveOne(p); Cars.Rebuild(); Movers.Rebuild(); }
  internal static List<Place> Together(Place pl) => pl.group == 0 ? new List<Place> { pl } : SceneryStudio.Places.Where(p => p.group == pl.group).ToList();
}
