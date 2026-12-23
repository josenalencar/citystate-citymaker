// People use what stands here. The game sends its residents to any prop that says where its seats are; the mod's own models get theirs at the moment they are placed or loaded.
// Nothing is added to a save: without the mod the same props are simply not sat on.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using UnityEngine;

static class Seats {
  static Seat S(float x, float y, float z, float yaw) => new Seat { position = new Vector3(x, y, z), yaw = yaw };
  // metres from the middle of the model, front +z; y is the ground under a sitter's feet: the seat itself is .37 higher
  static readonly Dictionary<string, Seat[]> Of = new Dictionary<string, Seat[]> {
    ["PC Bench"] = new[] { S(-.5f, .11f, .02f, 0), S(.5f, .11f, .02f, 0) },
    ["PC Beach set"] = new[] { S(-1.02f, .03f, .05f, -90), S(1.02f, .03f, .05f, 90) },
    ["PC Seat steps"] = Tiers(new[] { (.5f, 2.72f), (1f, 1.57f), (1.5f, .42f) }, new[] { -2.9f, -1.7f, -.5f, .8f, 2f, 3f }, .37f),
    ["PC Grandstand"] = Tiers(Enumerable.Range(0, 9).Select(k => (1.16f + .46f * k, 3.5f - .85f * k)).ToArray(), new[] { -10.4f, -8, -5.6f, -2.6f, -.8f, 1.6f, 2.8f, 5.8f, 8.2f, 10.6f }, .37f) };
  static Seat[] Tiers((float top, float z)[] rows, float[] xs, float low) => rows.SelectMany((r, k) => xs.Where((_, i) => (i + k) % 2 == 0).Select(x => S(x, r.top - low, r.z, 0))).ToArray();
  internal static bool Ours(GameObject g) => g != null && g.name.StartsWith("PC ");
  internal static void Give(int index) { var lib = PropsLibrary._.playerProps; if (index < 0 || index >= lib.Count) return; var d = lib[index]; if (d == null || d.prefab == null || d.seats != null && d.seats.Length > 0 || !d.prefab.name.StartsWith("PC ")) return; string n = d.prefab.name; if (n.StartsWith("PC Beach set")) n = "PC Beach set"; if (Of.TryGetValue(n, out var s)) d.seats = s; }
  internal static string Status() { var l = Activities._.places.Where(p => p != null && p.path == null && Ours(p.prop)).ToList(); return $"{l.Count} of our props have seats: {l.Sum(p => p.capacity)} seats, {l.Sum(p => p.visitors)} people on their way or there, {l.Sum(p => p.sitters.Count(i => i >= 0))} sitting"; }
}
[HarmonyPatch(typeof(DataManager), nameof(DataManager.RegisterProp))] static class SeatsForOurs { static void Prefix(PropData data) => Seats.Give(data.propIndex); }
// everybody walks to the nearest bench, and only to that one: a whole square would fill two seats. Whoever would sit in one of our places picks any free seat of it
[HarmonyPatch(typeof(Activities), "Destination")] static class AnyBenchOfThePlace {
  static void Postfix(Activities __instance, Activity activity, ref int __result) {
    if (activity != Activity.Bench || __result < 0) return; var at = __instance.places[__result].position; if (!SceneryStudio.Places.Any(q => q.Inside(at))) return; var pl = SceneryStudio.Places.First(q => q.Inside(at)); int seen = 0;
    for (int i = 0; i < __instance.places.Count; i++) { var p = __instance.places[i]; if (p == null || p.path != null || p.lot >= 0 || p.visitors >= p.capacity || (p.position - at).sqrMagnitude > 40000 || !pl.Inside(p.position)) continue; seen++; if (UnityEngine.Random.Range(0, seen) == 0) __result = i; } } }
