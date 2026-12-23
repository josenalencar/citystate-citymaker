// What a place costs the city. The game bills every prop monthly as if it stood alone in a park, and raises the land around it by the same measure. One of our places has hundreds of pieces, down to
// single slabs and kerbs, so it drained the budget. A public place is billed by its size instead; what a business runs costs the city nothing and does not make the land around it any finer.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using UnityEngine;

static class Upkeep {
  static readonly HashSet<string> Public = new HashSet<string> { "Park", "Formal garden", "Nature reserve", "Square", "Market square", "Sports ground", "Riverside walk", "Beach", "Cemetery" };
  static readonly HashSet<string> Work = new HashSet<string> { "Farm", "Orchard and vineyard", "Car park", "Container yard", "Timber yard", "Livestock farm", "Retail park", "Solar farm", "Wind farm" };
  const float PerProp = 20f, Meters = 200f, Most = 60f;   // $20 a month for every 200 m2, $1,200 at most (before the city's wage level, as for the game's own props)
  internal static float Units(string kind, float area) => Public.Contains(kind) ? Mathf.Clamp(area * (kind == "Nature reserve" ? .25f : 1) / Meters, 1, Most) : 0;
  internal static float Monthly(string kind, float area) => Units(kind, area) * PerProp * Budget._.WageIndex();
  static float Area(List<Vector2> r) { float a = 0; for (int i = 0, j = r.Count - 1; i < r.Count; j = i++) a += r[j].x * r[i].y - r[i].x * r[j].y; return Mathf.Abs(a) / 2; }
  static readonly Dictionary<(int, int), Place> of = new Dictionary<(int, int), Place>(); static int places = -1, pieces = -1;
  static Place Owner(in BuildingData d) { if (of.TryGetValue(Place.Key(d.position), out var p)) return p; if (d.radius != 6f) return null; Vector3 at = d.position; return SceneryStudio.Places.FirstOrDefault(q => q.fences.Count > 0 && q.Near(at)); }   // a fence is filed under its middle, not its first point
  internal static float before, after;
  // the props outside our places as the game counts them, ours by size
  internal static float Total() { int n = SceneryStudio.Places.Sum(p => p.props.Count + p.fences.Count); if (places != SceneryStudio.Places.Count || pieces != n) { of.Clear(); foreach (var p in SceneryStudio.Places) foreach (var k in p.props) of[k] = p; places = SceneryStudio.Places.Count; pieces = n; }
    float sum = 0, ours = 0; var l = LotManager.propAreaData; for (int i = 0; i < l.Count; i++) { var d = l[i]; var p = places == 0 ? null : Owner(d); if (p == null) { sum += d.values.x; continue; } ours += d.values.x; if (d.values.x != 0 && Work.Contains(p.kind)) { d.values = new Vector4(0, d.values.y, d.values.z, d.values.w); l[i] = d; } }
    float was = after; before = (sum + ours) * PerProp; after = (sum + SceneryStudio.Places.Sum(p => Units(p.kind, Area(p.ring)))) * PerProp; if (Mathf.Abs(after - was) > 1) SceneryStudio.I.Log($"parks upkeep: {after:0} a month for {places} places and the city's own props; piece by piece it would be {before:0}"); return after; }
}
[HarmonyPatch(typeof(Budget), nameof(Budget.UpdateRoadsParksUpkeep))] static class BillBySize { /* only our part is changed: other mods bill parks their own way */ static void Prefix(ref float parks) { if (SceneryStudio.Places.Count == 0) return; try { Upkeep.Total(); parks = Mathf.Max(0, parks - (Upkeep.before - Upkeep.after) * Budget._.WageIndex()); } catch (Exception e) { SceneryStudio.I.LogWarning("upkeep: " + e.Message); } } }
