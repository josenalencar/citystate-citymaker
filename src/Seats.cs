// People use what stands here. The game sends its residents to any prop that says where its seats are; the mod's own models get theirs at the moment they are placed or loaded.
// Nothing is added to a save: without the mod the same props are simply not sat on.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using UnityEngine;

static class Seats {
  static Seat S(float x, float y, float z, float yaw) => new Seat { position = new Vector3(x, y, z), yaw = yaw };
  // metres from the middle of the model, front +z; y is the ground under a sitter's feet: the seat itself is .37 higher
  static readonly Dictionary<string, Seat[]> Of = new Dictionary<string, Seat[]> {
    ["PC Bench"] = new[] { S(-.5f, .11f, .02f, 0), S(.5f, .11f, .02f, 0) },
    ["PC Beach set"] = new[] { S(-1.02f, .03f, .05f, -90), S(1.02f, .03f, .05f, 90) },
    ["PC Campfire"] = Enumerable.Range(0, 4).SelectMany(k => new[] { -.38f, .38f }.Select(t => { float a = k * Mathf.PI / 2; return S(1.75f * Mathf.Sin(a) + t * Mathf.Cos(a), .03f, 1.75f * Mathf.Cos(a) - t * Mathf.Sin(a), k * 90 + 180); })).ToArray(),
    ["PC Stand"] = Tiers(Enumerable.Range(0, 4).Select(k => (.645f + .38f * k, 1.1f - .7f * k)).ToArray(), new[] { -3.4f, -2.2f, -1f, .3f, 1.5f, 2.9f }, .37f),
    ["PC Seat steps"] = Tiers(new[] { (.5f, 2.72f), (1f, 1.57f), (1.5f, .42f) }, new[] { -2.9f, -1.7f, -.5f, .8f, 2f, 3f }, .37f),
    ["PC Grandstand"] = Tiers(Enumerable.Range(0, 9).Select(k => (1.16f + .46f * k, 3.5f - .85f * k)).ToArray(), new[] { -10.4f, -8, -5.6f, -2.6f, -.8f, 1.6f, 2.8f, 5.8f, 8.2f, 10.6f }, .37f) };
  // the models are drawn with their front to -y: x changes sign and y becomes -z
  static Seat B(float x, float y, float top, float yaw) => S(-x, top - .37f, -y, yaw);
  static IEnumerable<Seat> Chairs(float y, params float[] xs) => xs.SelectMany(x => new[] { B(x + .85f, y, .46f, 90), B(x - .85f, y, .46f, -90) });
  static Seats() {
    Of["PC Shelter"] = new[] { -3.8f, 0, 3.8f }.SelectMany(x => new[] { -1.8f, 1.8f }.SelectMany(y => new[] { -1, 1 }.SelectMany(s => new[] { -.5f, .5f }.Select(e => B(x + e, y + s * .74f, .56f, s > 0 ? 0 : 180))))).ToArray();
    Of["PC Golf club"] = Chairs(-7.8f, -4.3f, -1.4f, 1.5f, 4.4f).ToArray(); Of["PC Clubhouse"] = Chairs(-5.6f, -10, -7, -4).Concat(Chairs(-7.1f, 0, 4.4f)).Append(B(8.6f, -4.72f, .59f, 0)).Append(B(10, -4.72f, .59f, 0)).ToArray();
    Of["PC Pool"] = Enumerable.Range(0, 8).Select(k => B(-10.2f + k * 2.35f, -4.4f, .44f, 180)).ToArray(); Of["PC Columbarium"] = new[] { B(-.5f, -1.07f, .54f, 0), B(.5f, -1.07f, .54f, 0) };
    Of["PC Pergola"] = new[] { -2.8f, 2.8f }.SelectMany(x => new[] { -.5f, .5f }.Select(e => B(x + e, 1, .49f, 0))).ToArray();
    Of["PC Planter"] = Enumerable.Range(0, 8).Select(k => { float a = k * 45 * Mathf.Deg2Rad; return S(1.86f * Mathf.Sin(a), .49f - .37f, 1.86f * Mathf.Cos(a), k * 45); }).ToArray();
    Of["PC Visitor centre"] = new[] { -7.2f, -4.4f, -1.6f }.SelectMany(x => new[] { -1, 1 }.SelectMany(s => new[] { -.45f, .45f }.Select(e => B(x + e, -4.4f + s * .68f, .475f, s > 0 ? 0 : 180)))).ToArray();
    Of["PC Beach house"] = new[] { -3.7f, -2.7f, -.5f, .5f }.Select(x => B(x, -3, .78f, 0)).ToArray(); }
  static Seat[] Tiers((float top, float z)[] rows, float[] xs, float low) => rows.SelectMany((r, k) => xs.Where((_, i) => (i + k) % 2 == 0).Select(x => S(x, r.top - low, r.z, 0))).ToArray();
  internal static bool Ours(GameObject g) => g != null && g.name.StartsWith("PC ");
  internal static void Give(int index) { var lib = PropsLibrary._.playerProps; if (index < 0 || index >= lib.Count) return; var d = lib[index]; if (d == null || d.prefab == null || d.seats != null && d.seats.Length > 0 || !d.prefab.name.StartsWith("PC ")) return; string n = d.prefab.name; if (n.StartsWith("PC Beach set")) n = "PC Beach set"; if (Of.TryGetValue(n, out var s)) d.seats = s; }
  internal static string Status() { var l = Activities._.places.Where(p => p != null && p.path == null && Ours(p.prop)).ToList(); return $"{l.Count} of our props have seats: {l.Sum(p => p.capacity)} seats, {l.Sum(p => p.visitors)} people on their way or there, {l.Sum(p => p.sitters.Count(i => i >= 0))} sitting"; }
}
// The game saves a piece with its name and with its number in the list of models. It loads by name, but asks for the seats by number, and a number past the end of the list stops the whole city from loading:
// that is what happened when a mod with models was removed. So the number is looked up by name here, and the mod's own pieces are kept without one: a city opens without Citymaker, and is whole again when it comes back.
[HarmonyPatch(typeof(DataManager), nameof(DataManager.RegisterProp))] static class ByName {
  static bool Added(string id) => id != null && (id.StartsWith("sgiii:prop:") && !int.TryParse(id.Substring(11), out _) || Mine.Contains(id)); static readonly HashSet<string> Mine = new HashSet<string>();
  internal static int Index(in PropData d) { string id = d.contentID; return string.IsNullOrEmpty(id) ? d.propIndex : SGModManager.ResolveProp(ref id, d.propIndex); }
  static void Prefix(ref PropData data) { data.propIndex = (short)Index(data); int k = data.propIndex; var lib = PropsLibrary._.playerProps; if (k < 0 || k >= lib.Count) return; if (string.IsNullOrEmpty(data.contentID)) data.contentID = SGModManager.GetPropID(k); if (lib[k]?.prefab != null && lib[k].prefab.name.StartsWith("PC ")) Mine.Add(data.contentID); Seats.Give(k); }
  static void Postfix(PropData data, GameObject go) { if (!Added(data.contentID)) return; var all = DataManager._.allProps; int i = all.Count - 1; if (i < 0 || all[i].go != go) return; var e = all[i]; e.data.propIndex = -1; all[i] = e; } }
// The game sends everybody to the bench nearest to their door, which is nearly always one of their own building, remembers it for a day, and gives up when it is taken.
// Here more than half of the outings go to one of our places within a walk, to any free seat of it, and people choose afresh next time.
static class Outings {
  const float Ours = .75f, Straight = 120; const int Again = 4000; static readonly Dictionary<Place, (int tick, bool ok)> reach = new Dictionary<Place, (int, bool)>();
  static readonly System.Reflection.MethodInfo road = AccessTools.Method(typeof(Activities), "NearestRoad");
  internal static Place Of(Activities.Place p) { if (p == null || p.path != null || p.lot >= 0) return null; foreach (var q in SceneryStudio.Places) if (q.Inside(p.position)) return q; return null; }
  // where people come in from the street: the gate of the place, for seats further from the pavement than the game looks
  internal static bool Door(Place q, Vector3 seat, out Vector3 door) { door = q.gate; return door.sqrMagnitude > 1 && (door - seat).sqrMagnitude < Straight * Straight; }
  static bool Near(Activities a, Vector3 p) { var arg = new object[] { p, null, 0f }; road.Invoke(a, arg); return !ReferenceEquals(arg[1], null); }
  static bool Reached(Activities a, Place q) { int now = TrafficManager.gameTick; if (reach.TryGetValue(q, out var r) && now >= r.tick && now - r.tick < Again) return r.ok; if (reach.Count > 400) reach.Clear(); Vector3 g = q.gate; bool ok = g.sqrMagnitude > 1 && Near(a, g); reach[q] = (now, ok); return ok; }
  internal static int Pick(Activities a, Vector3 home, float walk, int nearest) { if (SceneryStudio.Places.Count == 0 || UnityEngine.Random.value > Ours) return nearest; float seen = 0; int got = nearest; float far = walk * Farther, w2 = far * far; // near ones first: a seat across the street is far more likely than one ten minutes away
    for (int i = 0; i < a.places.Count; i++) { var p = a.places[i]; if (p == null || p.path != null || p.lot >= 0 || p.visitors >= p.capacity) continue; float x = p.position.x - home.x, z = p.position.z - home.z; if (x * x + z * z > w2) continue; var q = Of(p); if (q == null || x * x + z * z > Reach(q, walk) * Reach(q, walk) || !(Reached(a, q) && Door(q, p.position, out _)) && !Near(a, p.position)) continue; float like = 1 / (1 + (x * x + z * z) / (110f * 110)); seen += like; if (UnityEngine.Random.value * seen <= like) got = i; }
    return got; }
  // people walk further to a park than to a bench, and furthest to the beach
  const float Farther = 1.8f; static float Reach(Place q, float walk) => walk * (q.kind == "Beach" ? Farther : q.kind is "Park" or "Nature reserve" or "Riverside walk" or "Marina" or "Formal garden" ? 1.4f : 1);
  // who lives near one of our places goes out more often, and more often to sit there. Only for the moment of choosing: the game's own numbers are put back at once
  internal static bool Close(Vector3 home, float walk) { foreach (var q in SceneryStudio.Places) { Vector3 g = q.gate; if (g.sqrMagnitude < 1 || !Draws(q.kind)) continue; float x = g.x - home.x, z = g.z - home.z, w = Reach(q, walk); if (x * x + z * z < w * w) return true; } return false; }
  static bool Draws(string kind) => !(kind is "Container yard" or "Timber yard" or "Farm" or "Livestock farm" or "Orchard and vineyard" or "Car park" or "Solar farm" or "Wind farm");
  internal static int Free(Activities a, int taken) { var q = Of(a.places[taken]); if (q == null) return -1; var at = a.places[taken].position; int best = -1; float d = 60 * 60; for (int i = 0; i < a.places.Count; i++) { var p = a.places[i]; if (p == null || p.path != null || p.lot >= 0 || p.visitors >= p.capacity) continue; float e = (p.position - at).sqrMagnitude; if (e < d && q.Inside(p.position)) { d = e; best = i; } } return best; }
  internal static bool Stale(in ActivityRoutes r) => r.searched && TrafficManager.gameTick - r.tick > Again;
}
[HarmonyPatch(typeof(Activities), "Destination")] static class OutToOurs { static void Postfix(Activities __instance, LotUnit home, Activity activity, bool drives, ref int __result) { if (activity == Activity.Bench && !drives) __result = Outings.Pick(__instance, home.data.center, __instance.rules[(int)activity].walkRadius, __result); } }
[HarmonyPatch(typeof(Activities), "Room")] static class AnotherSeat { static void Postfix(Activities __instance, int target, ref int __result) { if (__result < 0 && target >= 0) __result = Outings.Free(__instance, target); } }
[HarmonyPatch(typeof(Activities), "Routes")] static class ChooseAgain { static void Prefix(LotUnit home, Activity activity, bool drives) { if (activity != Activity.Bench || drives || SceneryStudio.Places.Count == 0) return; int n = 2 * (int)activity; if (Outings.Stale(home.activityRoutes[n])) home.activityRoutes[n].searched = false; } }
[HarmonyPatch(typeof(Activities), "Gate")] static class ThroughTheGate { static void Postfix(Activities.Place place, ref Vector3 gate) { if (place == null || place.path != null || place.lot >= 0 || gate != place.position) return; var q = Outings.Of(place); if (q != null && Outings.Door(q, place.position, out var door)) gate = door; } }

[HarmonyPatch(typeof(Activities), nameof(Activities.Depart))] static class OutMoreOften {
  static void Prefix(Activities __instance, ref TrafficAgent ta, out (bool on, float chance, float weight) __state) { __state = default; if (SceneryStudio.Places.Count == 0 || ta.commute != 1 || __instance.rules == null || __instance.rules.Length <= (int)Activity.Bench) return; var home = LotManager.lots[ta.homeLotIndex]; var rule = __instance.rules[(int)Activity.Bench]; if (home == null || home.data == null || rule.weight <= 0 || !Outings.Close(home.data.center, rule.walkRadius)) return; __state = (true, __instance.chance, rule.weight); __instance.chance = Mathf.Max(__instance.chance, .7f); rule.weight *= 5; }
  static void Finalizer(Activities __instance, (bool on, float chance, float weight) __state) { if (!__state.on) return; __instance.chance = __state.chance; __instance.rules[(int)Activity.Bench].weight = __state.weight; } }
// an hour in the park, not a minute on a bench: whoever sits down in one of our places stays longer
[HarmonyPatch(typeof(TrafficAgent), "Sit")] static class StayAWhile { static void Postfix(ref TrafficAgent ta, bool startStay) { if (!startStay || ta.activity != Activity.Bench || ta.state != AgentState.Parked || ta.activityTarget < 0 || ta.activityTarget >= Activities._.places.Count) return; if (Outings.Of(Activities._.places[ta.activityTarget]) == null) return; long left = (long)ta.waitUntilTick - TrafficManager.gameTick; if (left > 0) ta.waitUntilTick = (int)(TrafficManager.gameTick + left * 5 / 2); } }
