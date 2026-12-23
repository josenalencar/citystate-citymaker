// Walks nobody sees: people come in at the gate of a place, cross it, and reach its seats along them, also far from the pavement. They exist only while the city is open; the game's save holds nothing of them.
using System; using System.Collections.Generic; using System.Linq; using Dreamteck.Splines; using UnityEngine;
static class Walks {
  static readonly Dictionary<Place, List<GameObject>> made = new Dictionary<Place, List<GameObject>>();
  internal static void Clear() { foreach (var g in made.Values.SelectMany(l => l)) if (g != null) UnityEngine.Object.Destroy(g); made.Clear(); }
  internal static void Add(Place p) { if (p.ways.Count == 0 || made.ContainsKey(p)) return; var l = made[p] = new List<GameObject>(); var a = Activities._; if (a == null) return;
    foreach (var way in p.ways) { if (way.Count < 2) continue; try { var g = new GameObject("Studio walk"); var sp = g.AddComponent<SplineComputer>(); sp.type = Spline.Type.Linear; sp.SetPointsRaw(way.Select(v => new SplinePoint(new Vector3(v.x, v.y, v.z)) { normal = Vector3.up, size = 1 }).ToArray()); sp.sampleRate = 4; sp.RebuildImmediate(); float len = sp.CalculateLength(); l.Add(g);
        a.places.Add(new Activities.Place { prop = g, path = sp, position = sp.EvaluatePosition(.5), capacity = Mathf.Max(1, (int)(len / a.metersPerJogger)), stops = new List<int>(), stopPercents = new List<float>(), stopMeters = new List<float>() }); Dirty.SetValue(a, true); } catch (Exception e) { SceneryStudio.I.LogWarning("walk: " + e); } } }
  static readonly System.Reflection.FieldInfo Dirty = HarmonyLib.AccessTools.Field(typeof(Activities), "networkDirty");
  internal static void Remove(Place p) { if (!made.TryGetValue(p, out var l)) return; made.Remove(p); foreach (var g in l) { if (g == null) continue; Activities._?.RemovePlace(g); UnityEngine.Object.Destroy(g); } }
  internal static string Status() => made.Values.Sum(l => l.Count) + " walks in " + made.Count + " places";
}
