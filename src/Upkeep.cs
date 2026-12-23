// What a place costs the city. The game bills every prop monthly as if it stood alone in a park, and raises the land around it by the same measure. One of our places has hundreds of pieces, down to
// single slabs and kerbs, so it drained the budget. A public place is billed by its size instead; what a business runs costs the city nothing, and a yard, a farm or a shop does not make the land around it any finer.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using UnityEngine;

static class Upkeep {
  static readonly HashSet<string> Public = new HashSet<string> { "Park", "Formal garden", "Nature reserve", "Square", "Market square", "Sports ground", "Riverside walk", "Beach", "Cemetery" };
  static readonly HashSet<string> Club = new HashSet<string> { "Marina", "Campsite", "Golf course" };   // run by their owners, but pleasant to live near
  const float PerProp = 20f, Meters = 200f, Most = 60f;   // $20 a month for every 200 m2, $1,200 at most (before the city's wage level, as for the game's own props)
  internal static float Units(string kind, float area) => Public.Contains(kind) ? Mathf.Clamp(area * (kind == "Nature reserve" ? .25f : 1) / Meters, 1, Most) : Club.Contains(kind) ? .01f : 0;
  internal static float Monthly(string kind, float area) => Units(kind, area) * PerProp * Budget._.WageIndex();
  static float Area(List<Vector2> r) { float a = 0; for (int i = 0, j = r.Count - 1; i < r.Count; j = i++) a += r[j].x * r[i].y - r[i].x * r[j].y; return Mathf.Abs(a) / 2; }
  static readonly Dictionary<(int, int), Place> of = new Dictionary<(int, int), Place>(); static readonly HashSet<(int, int)> others = new HashSet<(int, int)>(); static int places = -1, pieces = -1;
  static Place Owner(in BuildingData d) { var key = Place.Key(d.position); if (of.TryGetValue(key, out var p)) return p; if (d.radius < 5 || others.Contains(key)) return null; Vector3 at = d.position; p = SceneryStudio.Places.FirstOrDefault(q => q.fences.Count > 0 && q.Near(at)); if (p != null) of[key] = p; else others.Add(key); return p; }   // a fence is filed under its middle, not its first point
  // The bill is the sum of a list of weights, and other mods add up the same list. So our pieces carry their share of the place's bill in the list itself; how much of its full weight that is, is kept
  // for each place. A radius a hair larger marks a piece that has been set.
  const float Mark = .001f; static bool Marked(in BuildingData d) => d.radius % 1 > .0002f; static readonly Dictionary<Place, float> share = new Dictionary<Place, float>(); static float last = -1;
  internal static float Balance() { var l = LotManager.propAreaData; int n = SceneryStudio.Places.Sum(p => p.props.Count + p.fences.Count); if (places != SceneryStudio.Places.Count || pieces != n) { of.Clear(); others.Clear(); foreach (var p in SceneryStudio.Places) foreach (var k in p.props) of[k] = p; places = SceneryStudio.Places.Count; pieces = n; }
    if (places == 0) { share.Clear(); return 0; } var own = new Place[l.Count]; var full = new Dictionary<Place, float>(); float was = 0, rest = 0, ours = 0;
    for (int i = 0; i < l.Count; i++) { var d = l[i]; float v = d.values.x; was += v; var p = Owner(d); if (p == null) { rest += v; continue; } own[i] = p; if (Marked(d)) { v = share.TryGetValue(p, out float k) && k > 0 ? v / k : 0; } full[p] = (full.TryGetValue(p, out float f) ? f : 0) + v; ours += v; }
    var now = full.ToDictionary(q => q.Key, q => q.Value > .001f ? Units(q.Key.kind, Area(q.Key.ring)) / q.Value : 0); float sum = rest;
    for (int i = 0; i < l.Count; i++) { var p = own[i]; if (p == null) continue; var d = l[i]; float v = d.values.x; if (Marked(d)) v = share.TryGetValue(p, out float k) && k > 0 ? v / k : 0; else d.radius += Mark; d.values = new Vector4(v * now[p], d.values.y, d.values.z, d.values.w); l[i] = d; sum += d.values.x; }
    share.Clear(); foreach (var q in now) share[q.Key] = q.Value; if (Mathf.Abs(sum - last) > .1f) { last = sum; SceneryStudio.I.Log($"parks upkeep: {sum * PerProp:0} a month with {places} places; piece by piece it would be {(rest + ours) * PerProp:0}"); } return was - sum; }
  // land value: a public place counts with its full weight, as before
  internal static void Full(bool on) { if (share.Count == 0) return; var l = LotManager.propAreaData; for (int i = 0; i < l.Count; i++) { var d = l[i]; if (!Marked(d)) continue; var p = Owner(d); if (p == null || !share.TryGetValue(p, out float k) || k <= 0) continue; d.values = new Vector4(on ? d.values.x / k : d.values.x * k, d.values.y, d.values.z, d.values.w); l[i] = d; } }
}
[HarmonyPatch(typeof(Budget), nameof(Budget.UpdateRoadsParksUpkeep))] static class BillBySize { [HarmonyPriority(Priority.First)] static void Prefix(ref float parks) { if (SceneryStudio.Places.Count == 0) return; try { parks = Mathf.Max(0, parks - Upkeep.Balance() * 20 * Budget._.WageIndex()); } catch (Exception e) { SceneryStudio.I.LogWarning("upkeep: " + e.Message); } } }
[HarmonyPatch(typeof(Overlays), nameof(Overlays.DispatchComputeShader))] static class LandValue { static void Prefix(out bool __state) { __state = false; try { Upkeep.Full(true); __state = true; } catch (Exception e) { SceneryStudio.I.LogWarning("land value: " + e.Message); } } static void Finalizer(bool __state) { if (__state) Upkeep.Full(false); } }
