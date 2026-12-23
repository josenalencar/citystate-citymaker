// Working car parks. A driver on the way to a building nearby is routed to the car park's entrance instead, takes a numbered bay,
// stays as long as the visit lasts, backs out and drives home from the entrance. They are the city's own drivers and trips:
// this file only answers, for those few, "where does the drive end", "how do I get to my bay" and "where does the way back start".
using System; using System.Collections; using System.Collections.Generic; using System.Linq; using System.Reflection;
using Dreamteck.Splines; using HarmonyLib; using Unity.Mathematics; using UnityEngine;

class CarPark {
  internal const float Walk = 250, Close = 110; // metres from the entrance people accept: when their building has no space, and when it has
  internal readonly Place place; internal readonly int[] holder; internal int road = -1; internal float percent; internal bool left; float checkedAt = -99; LotData door;
  internal readonly Vector3 gate, inward, side; internal readonly bool lorries; internal const float LorryTurn = 11.5f; // yards: the same drive for the lorries that load there, longer turns, and they back into their slot
  internal readonly bool docks; internal readonly List<Vector4> slots; // docks: the free doors behind a retail park, for the lorries that deliver to it
  internal CarPark(Place p, bool back = false) { place = p; docks = back; slots = back ? p.docks : p.bays; lorries = back || Workplace.Hauls(p); holder = Enumerable.Repeat(-1, slots.Count).ToArray(); gate = new Vector3(p.gate.x, p.gate.y, p.gate.z); inward = Quaternion.Euler(0, p.gate.w, 0) * Vector3.forward; side = Vector3.Cross(Vector3.up, inward); }
  internal int Taken => holder.Count(h => h >= 0);
  // the street in front of the entrance; looked up again now and then because streets get rebuilt
  internal bool Open() {
    if (Time.unscaledTime - checkedAt < 5 && (road < 0 || RoadManager._.GetRoad(road) != null)) return road >= 0; checkedAt = Time.unscaledTime; int was = road; road = -1;
    if (Roads.Near(gate, 20, out var hit, true)) road = hit.road; var r = RoadManager._.GetRoad(road); if (r == null || r.roadData.RoadMesh().PedestrianStreet) { road = -1; return false; }
    percent = Mathf.Clamp(Utils.GetSplinePercentAtPosition(r, gate), .02f, .98f); left = Utils.IsLeftOfSpline(r, percent, gate); door = new LotData { accessAllRoadsIndex = road, accessSplinePercent = percent, center = gate }; if (was != road) SceneryStudio.I.Log($"car park: {holder.Length} bays, entrance on road {road} at {percent:0.00}"); return true; }
  internal LotData Door => door;
  static Vector3 Right(Vector3 d) => new Vector3(d.z, 0, -d.x);
  // the drive inside, as points with a heading: in along the entrance lane, round into the aisle, nose into the bay; or back out and away
  // shops and restaurants standing in the middle of a retail park, in the frame of the entrance: x to the right, y inward. Read from what really stands there
  List<Rect> blocks; List<float> lanes; List<float> aisles;
  void Look() {
    blocks = new List<Rect>(); lanes = new List<float> { 0 }; aisles = new List<float>(); if (place.kind != "Retail park") return; foreach (var (name, at, yaw) in StudioTool.Standing(place)) { bool shop = name.StartsWith("PC Shop"), food = name.StartsWith("PC Diner"); if (!shop && !food) continue; var rel = at - gate; float x = Vector3.Dot(rel, side), y = Vector3.Dot(rel, inward); bool across = Mathf.Abs(Vector3.Dot(Quaternion.Euler(0, yaw, 0) * Vector3.forward, side)) > .7f; float w = shop ? 10 : 18, d = shop ? 16 : 16; blocks.Add(across ? new Rect(x - d / 2, y - w / 2, d, w) : new Rect(x - w / 2, y - d / 2, w, d)); }
    for (bool more = true; more;) { more = false; for (int i = 0; i < blocks.Count && !more; i++) for (int j = i + 1; j < blocks.Count && !more; j++) { var a = blocks[i]; a.xMin -= .5f; a.xMax += .5f; a.yMin -= .5f; a.yMax += .5f; if (!a.Overlaps(blocks[j])) continue; var b = blocks[j]; blocks[i] = Rect.MinMaxRect(Mathf.Min(blocks[i].xMin, b.xMin), Mathf.Min(blocks[i].yMin, b.yMin), Mathf.Max(blocks[i].xMax, b.xMax), Mathf.Max(blocks[i].yMax, b.yMax)); blocks.RemoveAt(j); more = true; } }
    foreach (var b in place.bays) { float y = Row(b); if (!aisles.Any(q => Mathf.Abs(q - y) < 1)) aisles.Add(y); }
    // the lanes beside a block are the columns without bays nearest to its ends
    var xs = place.bays.Select(b => Vector3.Dot(new Vector3(b.x, b.y, b.z) - gate, side)).ToList(); foreach (var b in blocks.Where(b => b.width > 25 && b.height > 20 && b.height < 40)) foreach (float end in new[] { b.xMin - 9.6f, b.xMax + 9.6f }) { float best = end, room = -1; for (float x = end - 5; x <= end + 5; x += .4f) { float r = Mathf.Min(3.95f, xs.Min(q => Mathf.Abs(q - x))) - Mathf.Abs(x - end) * .01f; if (r > room) { room = r; best = x; } } if (room > 3) lanes.Add(best); } }
  float Row(Vector4 b) => Vector3.Dot(new Vector3(b.x, b.y, b.z) - gate, inward) + Vector3.Dot(Quaternion.Euler(0, b.w, 0) * Vector3.forward, inward) * 5.75f;
  bool Free(Vector2 a, Vector2 b) { var r = Rect.MinMaxRect(Mathf.Min(a.x, b.x) - 1.2f, Mathf.Min(a.y, b.y) - 1.2f, Mathf.Max(a.x, b.x) + 1.2f, Mathf.Max(a.y, b.y) + 1.2f); return !blocks.Any(q => q.Overlaps(r)); }
  // the corners of the shortest drive from the entrance to a bay along lanes and aisles, or null when the straight way is open
  List<Vector2> Detour(float x, float y) {
    if (blocks == null) Look(); var to = new Vector2(x, y); if (blocks.Count == 0 || Free(new Vector2(0, 3), new Vector2(0, y)) && Free(new Vector2(0, y), to)) return null; List<Vector2> best = null; float len = 1e9f;
    foreach (float ln in lanes) foreach (float a in aisles) { if (ln == 0) continue; var p = new[] { new Vector2(0, 0), new Vector2(0, a), new Vector2(ln, a), new Vector2(ln, y), to }; if (Mathf.Abs(a - y) < 1 || Mathf.Abs(ln) < 9 || Mathf.Abs(x - ln) < 6) continue; float l = 0; bool ok = true; for (int i = 0; i + 1 < p.Length && ok; i++) { l += (p[i + 1] - p[i]).magnitude; ok = Free(i == 0 ? new Vector2(0, 3) : p[i], p[i + 1]); } if (ok && l < len) { len = l; best = p.ToList(); } }
    return best; }
  List<(Vector3 at, Vector3 way)> Lorry(int bay, bool leaving) {
    var b = place.bays[bay]; var spot = new Vector3(b.x, b.y, b.z); var open = Quaternion.Euler(0, b.w, 0) * Vector3.forward; var rel = spot - gate; float u = Vector3.Dot(rel, side), v = Vector3.Dot(rel, inward) + Vector3.Dot(open, inward) * LorryTurn; var along = side * Mathf.Sign(u); u = Mathf.Abs(u); var r = new List<(Vector3, Vector3)>();
    Vector3 P(float x, float y, Vector3 way) { var p = gate + along * x + inward * y + Right(way) * .9f; p.y = y < 2.5f ? gate.y : spot.y; return p; }
    if (!leaving) { r.Add((P(0, .5f, inward), inward)); if (v > 13) r.Add((P(0, v - 8, inward), inward)); if (u > 12) r.Add((P(8, v, along), along)); r.Add((P(u + 5.5f, v, along), along)); r.Add((spot, -open)); }   // the last leg is driven backwards
    else { r.Add((P(Mathf.Max(u - 8, 3), v, -along), -along)); if (u > 20) r.Add((P(8, v, -along), -along)); if (v > 13) r.Add((P(0, v - 8, -inward), -inward)); r.Add((P(0, 1.5f, -inward), -inward)); }
    return r; }
  // round the end of the row: each corner is cut by a bend; the last leg in is driven backwards
  List<(Vector3 at, Vector3 way)> Behind(int bay, bool leaving) {
    var b = slots[bay]; var spot = new Vector3(b.x, b.y, b.z); var open = Quaternion.Euler(0, b.w, 0) * Vector3.forward; var c = place.service.Select(v => new Vector3(v.x, v.y, v.z)).ToList(); var way = (c[1] - c[0]).sqrMagnitude > 1 ? (c[0] - c[1]).normalized : side; if (Vector3.Dot(spot - c[2], way) < 0) way = -way; var turn = c[2] + way * Vector3.Dot(spot - c[2], way);
    var line = new List<Vector3> { gate }; line.AddRange(c); line.Add(turn + way * (leaving ? -7 : 6)); if (leaving) line.Reverse(); for (int i = line.Count - 2; i > 0; i--) if ((line[i] - line[i + 1]).sqrMagnitude < 9) line.RemoveAt(i); var r = new List<(Vector3, Vector3)>(); Vector3 P(Vector3 p, Vector3 d, float y) { p += Right(d) * .7f; p.y = y; return p; }
    for (int i = 0; i < line.Count; i++) { Vector3 e = i > 0 ? line[i] - line[i - 1] : line[1] - line[0], f = i + 1 < line.Count ? line[i + 1] - line[i] : e; e.y = f.y = 0; float el = e.magnitude, fl = f.magnitude; e /= el; f /= fl; if (i == 0) { r.Add((P(line[0] + e * (leaving ? 0 : .5f), e, leaving ? spot.y : gate.y), e)); continue; } if (i == line.Count - 1) { r.Add((P(line[i] - e * (leaving ? 1.5f : 0), e, leaving ? gate.y : spot.y), e)); continue; } r.Add((P(line[i] - e * Mathf.Min(7, el * .45f), e, spot.y), e)); r.Add((P(line[i] + f * Mathf.Min(7, fl * .45f), f, spot.y), f)); }
    if (!leaving) r.Add((spot, -open)); return r; }
  // on ground that leans the drive follows it
  internal List<(Vector3 at, Vector3 way)> Route(int bay, bool leaving) { var r = Level(bay, leaving); if (place.tilt == Vector2.zero) return r; var c = slots[bay]; for (int i = 0; i < r.Count; i++) { var p = r[i].at; p.y = c.y + place.Lean(p - new Vector3(c.x, c.y, c.z)); var w = r[i].way; w.y = 0; r[i] = (p, w); } return r; }
  List<(Vector3 at, Vector3 way)> Level(int bay, bool leaving) {
    if (docks) return Behind(bay, leaving); if (lorries) return Lorry(bay, leaving);
    { var q = place.bays[bay]; var c = new Vector3(q.x, q.y, q.z); var way = Detour(Vector3.Dot(c - gate, side), Row(q)); if (way != null) { if (leaving) way.Reverse(); var l = new List<(Vector3, Vector3)>(); Vector3 At(Vector2 p, Vector3 dir) { var g = gate + side * p.x + inward * p.y + Right(dir) * 1.3f; g.y = p.y < 2.5f ? gate.y : c.y; return g; } Vector3 Dir3(Vector2 e) => (side * e.x + inward * e.y).normalized;
      if (leaving) { var back = (way[1] - way[0]).normalized; l.Add((At(way[0] - back * 2, Dir3(back)), Dir3(back))); } else l.Add((At(new Vector2(0, .5f), inward), inward));
      for (int i = 1; i + 1 < way.Count; i++) { var e = (way[i] - way[i - 1]).normalized; var f = (way[i + 1] - way[i]).normalized; l.Add((At(way[i] - e * 5, Dir3(e)), Dir3(e))); l.Add((At(way[i] + f * 5, Dir3(f)), Dir3(f))); }
      if (leaving) l.Add((At(new Vector2(0, 1.5f), -inward), -inward)); else { var e = (way[^1] - way[^2]).normalized; l.Add((At(way[^1] - e * 4.8f, Dir3(e)), Dir3(e))); l.Add((c, -(Quaternion.Euler(0, q.w, 0) * Vector3.forward))); } return l; } }
    var b = place.bays[bay]; var spot = new Vector3(b.x, b.y, b.z); var open = Quaternion.Euler(0, b.w, 0) * Vector3.forward; var rel = spot - gate; float u = Vector3.Dot(rel, side), v = Vector3.Dot(rel, inward) + Vector3.Dot(open, inward) * 5.75f; var along = side * Mathf.Sign(u); u = Mathf.Abs(u);
    Vector3 P(float x, float y, Vector3 way) { var p = gate + along * x + inward * y + Right(way) * 1.3f; p.y = y < 2.5f ? gate.y : spot.y; return p; } var r = new List<(Vector3, Vector3)>();
    if (!leaving) { r.Add((P(0, .5f, inward), inward)); if (v > 9) r.Add((P(0, v - 5, inward), inward)); r.Add((P(Mathf.Max(u - 4.8f, 2.4f), v, along), along)); r.Add((spot, -open)); }
    else { r.Add((P(u + 2, v, -along), along)); if (u > 8) r.Add((P(5, v, -along), -along)); if (v > 9) r.Add((P(0, v - 5, -inward), -inward)); r.Add((P(0, 1.5f, -inward), -inward)); }
    return r; }
}

class Stay { internal enum Leg { Coming, In, Parked, Out, Joining } internal CarPark park; internal int bay, home, household, step, tries; internal Leg leg; internal bool routed; internal bool house /* a yard is where its lorries live: they come in on the way home and leave on the way out */; internal bool Toward(in TrafficAgent ta) => ta.goingToWork != house; internal List<(Vector3 at, Vector3 way)> way; }

static class Drivers {
  internal static readonly List<CarPark> Parks = new List<CarPark>(); static readonly Dictionary<int, Stay> stays = new Dictionary<int, Stay>(); static readonly HashSet<int> sendHome = new HashSet<int>(); static readonly HashSet<CarPark> fresh = new HashSet<CarPark>();
  internal static int arrived, left;
  delegate void Curve(ref TrafficAgent ta, float3 from, float3 fromHeading, float3 to, float3 toHeading); delegate void Trip(ref TrafficAgent self, ref TrafficAgent ta, float offset);
  static readonly Curve SetCurve = (Curve)Delegate.CreateDelegate(typeof(Curve), AccessTools.Method(typeof(TrafficAgent), "SetCurve")); static readonly Trip StartTrip = (Trip)Delegate.CreateDelegate(typeof(Trip), AccessTools.Method(typeof(TrafficAgent), "StartTrip"));

  internal static void Clear() { Parks.Clear(); stays.Clear(); sendHome.Clear(); fresh.Clear(); }
  internal static void Add(Place p) { if (p.bays.Count == 0) return; var c = new CarPark(p); Parks.Add(c); fresh.Add(c); c.Open(); if (p.docks.Count > 0 && p.service.Count == 3) { var b = new CarPark(p, true); Parks.Add(b); b.Open(); } }
  internal static void Again(int lot) { foreach (var c in Parks) if (c.place.lot == lot) fresh.Add(c); }
  internal static void Remove(Place p) { foreach (var c in Parks.Where(x => x.place == p).ToList()) Close(c); }
  static void Close(CarPark c) { Parks.Remove(c); fresh.Remove(c); foreach (var k in stays.Where(s => s.Value.park == c).Select(s => s.Key).ToList()) { stays.Remove(k); sendHome.Add(k); } }
  internal static string Status() => Parks.Count == 0 ? "no car parks" : string.Join("; ", Parks.Select(c => $"{c.holder.Length} bays, road {(c.Open() ? c.road : -1)}, {c.Taken} held: " + string.Join(" ", stays.Values.Where(s => s.park == c).GroupBy(s => s.leg).Select(g => g.Key + " " + g.Count())))) + $"; arrived {arrived}, left {left}";

  internal static Stay Of(in TrafficAgent ta) { if (stays.Count == 0 || !stays.TryGetValue(ta.allAgentsIndex, out var s)) return null; if (s.home == ta.homeLotIndex && s.household == ta.householdIndex && ta.commute == 0 && !Theirs(ta.allAgentsIndex)) return s; Drop(ta.allAgentsIndex); return null; }
  internal static void Drop(int agent) { if (stays.TryGetValue(agent, out var s)) { stays.Remove(agent); if (s.park.holder[s.bay] == agent) s.park.holder[s.bay] = -1; } sendHome.Remove(agent); }
  // AUTOPOLIS runs its own bookings: a driver it already looks after is left alone
  static IDictionary autopolis; static bool looked;
  static bool Theirs(int agent) { if (!looked) { looked = true; try { autopolis = AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("PublicParking")).FirstOrDefault(t => t != null)?.GetField("bookings", BindingFlags.NonPublic | BindingFlags.Static)?.GetValue(null) as IDictionary; } catch (Exception e) { SceneryStudio.I.LogWarning("autopolis: " + e.Message); } } return autopolis != null && autopolis.Contains(agent); }

  // a lorry whose load waits at one of our yards; the yard is a real lot of the game, so the trip is the city's own
  static bool Hauls(in TrafficAgent ta, out LotUnit to) { to = null; if (ta.householdType != 1 || ta.commute != 0 || Theirs(ta.allAgentsIndex)) return false; int k = ta.homeLotIndex; if (k < 0 || !Parks.Any(c => c.lorries && c.place.lot == k) || !LotManager._.TryGetAgentHousehold(ta, out _)) return false; to = LotManager._.GetLot(k); return to != null && to.data != null; }
  static bool Eligible(in TrafficAgent ta, out LotUnit to) { if (ta.householdType == 1) return Hauls(in ta, out to); to = null; if (ta.commute != 0 || ta.householdType != 0 || ta.agentTypeIndex == 10 || ta.vehicleLength > 5.8f || ta.vehicleLength < 2.5f || Activities.IsPlace(ta.activity) || Theirs(ta.allAgentsIndex) || !LotManager._.TryGetAgentHousehold(ta, out var h)) return false; to = LotManager._.GetLot(Activities.AwayLot(in ta, in h)); return to != null && to.data != null && !to.RequireUndergroundParking(); }
  static CarPark Near(LotUnit to, int agent) { foreach (var y in Parks) if (y.lorries && !y.docks && y.place.lot == to.data.lotIndex) return Array.IndexOf(y.holder, -1) >= 0 && y.Open() ? y : null; bool room = to.HasFreeParkingSlot(); if (room && agent * 7919L % 100 >= 40) return null; float reach = room ? CarPark.Close : CarPark.Walk; CarPark best = null; foreach (var c in Parks) { if (c.lorries) continue; float d = Vector3.Distance(c.gate, to.data.center); if (d < reach && Array.IndexOf(c.holder, -1) >= 0 && c.Open()) { reach = d; best = c; } } return best; }
  static Stay Take(CarPark c, in TrafficAgent ta, Stay.Leg leg) { int n = c.holder.Length, start = (int)(ta.allAgentsIndex * 7919L % n); for (int i = 0; i < n; i++) { int k = (start + i) % n; if (c.holder[k] >= 0) continue; c.holder[k] = ta.allAgentsIndex; return stays[ta.allAgentsIndex] = new Stay { park = c, bay = k, home = ta.homeLotIndex, household = ta.householdIndex, leg = leg, house = c.lorries && !c.docks }; } return null; }

  // ---- routes: out to the entrance, and home from it
  static bool Routed(ref TrafficAgent ta, Stay s) {
    if (!s.park.Open() || !LotManager._.TryGetAgentHousehold(ta, out var hh)) return false; var home = LotManager._.GetLot(s.house ? hh.workLotIndex : ta.homeLotIndex); if (home == null) return false; bool going = s.Toward(in ta); int k = ta.goingToWork ? ta.workPathIndex : ta.homePathIndex; if (k < 0 || k >= TrafficManager.allPaths.Length) return false; var path = TrafficManager.allPaths[k]; LotData from = going ? home.data : s.park.Door, to = going ? s.park.Door : home.data;
    if (s.routed && ++s.tries % 8 != 0 && path != null && path.Length > 1 && path[0].x == from.accessAllRoadsIndex && path[path.Length - 1].x == to.accessAllRoadsIndex) return true;
    bool? curb = null; if (going && ta.streetParkingRoad >= 0) curb = ta.slotIndex % 2 == 1; var found = TrafficNetwork._.PathfindLots(from, to, 0, curb); if (found == null || found.Length < 2) return false; TrafficManager.allPaths[k] = found; TrafficManager.allPathTimesPass[k] = 0; s.routed = true; return true; }
  internal static bool Repair(ref TrafficAgent ta, ref bool result) { if (ta.pathIndex != 0) return true; var s = Of(in ta); if (s == null || s.Toward(in ta) != (s.leg == Stay.Leg.Coming)) return true; if (!Routed(ref ta, s)) { if (s.leg != Stay.Leg.Coming) return true; Drop(ta.allAgentsIndex); return true; } result = true; return false; }

  // ---- leaving home, and leaving the bay
  internal static bool Unpark(ref TrafficAgent ta) {
    Housekeeping(ref ta); if (Parks.Count == 0 || ta.state == AgentState.Outdated) return ta.state != AgentState.Outdated; var s = Of(in ta); bool toward = ta.goingToWork != (s != null ? s.house : ta.householdType == 1);
    if (toward) { if (s != null && s.leg != Stay.Leg.Coming) { Drop(ta.allAgentsIndex); s = null; } if (s == null) { if (!Eligible(in ta, out var to)) return true; var c = Near(to, ta.allAgentsIndex); if (c == null) return true; s = Take(c, in ta, Stay.Leg.Coming); } if (!Routed(ref ta, s)) Drop(ta.allAgentsIndex); return true; }
    if (s == null) return true; if (s.leg != Stay.Leg.Parked) { Drop(ta.allAgentsIndex); return true; }
    ta.waitUntilTick = TrafficManager.RetryTick(ta.allAgentsIndex); if (!Routed(ref ta, s)) { Drop(ta.allAgentsIndex); return true; }
    s.way = s.park.Route(s.bay, true); if (++s.tries < 40 && Busy(s, ta.allAgentsIndex, s.way[0].at, 8)) return false; s.leg = Stay.Leg.Out; s.step = 0; ta.state = AgentState.Local; ta.isVisible = true; ta.pathIndex = 0; ta.parkingStep = 0; ta.offset = ta.nextOffset = 0; ta.deathCount = 0; Step(ref ta, s); return false; }
  static bool Busy(Stay s, int me, Vector3 at, float r) { foreach (var e in stays) { if (e.Key == me || e.Value.park != s.park || (e.Value.leg != Stay.Leg.In && e.Value.leg != Stay.Leg.Out)) continue; if (((Vector3)TrafficManager.allAgents[e.Key].lanePosition - at).sqrMagnitude < r * r) return true; } return false; }
  static Vector3 Nose(in TrafficAgent ta) { var f = (Quaternion)ta.rotation * Vector3.forward; f.y = 0; return f.normalized; }
  static void Step(ref TrafficAgent ta, Stay s) { var (at, way) = s.way[s.step]; bool back = s.park.lorries ? s.leg == Stay.Leg.In && s.step == s.way.Count - 1 : s.leg == Stay.Leg.Out && s.step == 0; ta.reversing = back; ta.speed = back ? 2f : 3.5f; SetCurve(ref ta, ta.lanePosition, back ? -Nose(in ta) : Nose(in ta), at, way); s.tries = 0; }
  static bool Held(ref TrafficAgent ta, Stay s) { var nose = Nose(in ta); if (s.step < s.way.Count && ++s.tries < 240 && Busy(s, ta.allAgentsIndex, (Vector3)ta.lanePosition + nose * 5.5f, 4)) { ta.speed = 0; ta.waitUntilTick = TrafficManager.gameTick + 10; return true; } return false; }

  // ---- arriving
  internal static bool Arrive(ref TrafficAgent ta, bool spawned) {
    var s = Of(in ta); if (s == null) return true; if (spawned || !s.Toward(in ta) || s.leg != Stay.Leg.Coming) { Drop(ta.allAgentsIndex); return true; }
    ta.goingToWork = !ta.goingToWork; ta.waitUntilTick = TrafficManager.gameTick + (ta.activity != Activity.None ? Activities._.StayTicks(ta.activity, false) : s.park.lorries ? UnityEngine.Random.Range(TrafficManager.framesParked / 12, TrafficManager.framesParked / 5) /* loading: one to two and a half minutes */ : UnityEngine.Random.Range(TrafficManager.framesParked / 2, TrafficManager.framesParked));
    ta.state = AgentState.Local; ta.parkingStep = 0; ta.streetParkingRoad = -1; ta.slotIndex = -1; ta.offset = ta.nextOffset = 0; s.leg = Stay.Leg.In; s.step = 0; s.routed = false; s.way = s.park.Route(s.bay, false); Step(ref ta, s); arrived++; if (s.house) Roamer.Load(s.park.place, true); return false; }
  // the game lets a lorry stop at the kerb of its customer for a moment; at our stores it drives round to a free dock
  internal static bool Deliver(ref TrafficAgent ta) { if (Parks.Count == 0 || ta.householdType != 1 || ta.commute != 0 || !ta.goingToWork || Theirs(ta.allAgentsIndex) || !LotManager._.TryGetAgentHousehold(ta, out var h)) return true; foreach (var c in Parks) { if (!c.docks || c.place.lot != h.workLotIndex || Array.IndexOf(c.holder, -1) < 0 || !c.Open() || ((Vector3)ta.lanePosition - c.gate).sqrMagnitude > 45 * 45) continue; Drop(ta.allAgentsIndex); if (Take(c, in ta, Stay.Leg.Coming) == null) return true; return Arrive(ref ta, false); } return true; }
  internal static bool Inside(ref TrafficAgent ta) { var s = Of(in ta); if (s == null || s.leg != Stay.Leg.In) return true; if (s.step + 1 >= s.way.Count) { Settle(ref ta, s); return false; } if (Held(ref ta, s)) return false; s.step++; Step(ref ta, s); return false; }
  static void Settle(ref TrafficAgent ta, Stay s) { var b = s.park.slots[s.bay]; var nose = Quaternion.Euler(0, b.w + (s.park.lorries ? 0 : 180), 0) * Vector3.forward; var at = new Vector3(b.x, b.y, b.z); s.leg = Stay.Leg.Parked; s.routed = false; s.tries = 0; ta.state = AgentState.Parked; ta.pathIndex = 0; ta.reversing = false; ta.speed = 0; ta.isVisible = true; ta.streetParkingRoad = -1; ta.slotIndex = -1; ta.p3 = at; ta.p2 = at - nose; ta.lanePosition = at; ta.rotation = Quaternion.LookRotation(nose, Vector3.up); }

  // ---- going: to the entrance, wait for a gap, join the street
  internal static bool Leaving(ref TrafficAgent ta) {
    var s = Of(in ta); if (s == null || s.leg < Stay.Leg.Out) return true;
    if (s.leg == Stay.Leg.Joining) { var park = s.park; StartTrip(ref ta, ref ta, 6); left++; if (s.house) Roamer.Load(park.place, false); Drop(ta.allAgentsIndex); if (park.docks && !ta.goingToWork && Eligible(in ta, out var yard)) { var c2 = Near(yard, ta.allAgentsIndex); if (c2 != null) Take(c2, in ta, Stay.Leg.Coming); } /* and home to its yard, if that is one of ours */ return false; }
    if (s.step + 1 < s.way.Count) { if (Held(ref ta, s)) return false; s.step++; Step(ref ta, s); return false; }
    ta.speed = 0; ta.waitUntilTick = TrafficManager.RetryTick(ta.allAgentsIndex); ta.reversing = false; if (ta.deathCount < 1300) ta.deathCount += 30; Vector2Int a = ta.GetNode(ta), b = ta.GetNode(ta, 1); if (a.x != s.park.road && !Routed(ref ta, s)) { TrafficManager._.FlagAgentOutdated(ref ta, true); return false; }
    a = ta.GetNode(ta); b = ta.GetNode(ta, 1); float at = Start(ta, s, 6); if (ta.deathCount < 1200) { if (!TrafficManager._.IsLaneClear(a, b, at, ta.vehicleLength, ta.deathCount < 480 ? 3 : 0, ta.allAgentsIndex, out var cut)) { if (cut) { s.routed = false; if (!Routed(ref ta, s)) TrafficManager._.FlagAgentOutdated(ref ta, true); } return false; } if (!TrafficManager._.IsStreetClear(a.x, s.park.percent, s.park.left, a, in ta, ta.deathCount > 480)) return false; }
    var c = TrafficNetwork._.GetBezierToOtherEnd(b, a); float3 to = Utils.GetPositionAlongBezierCurve(c.p0, c.p1, c.p2, c.p3, at), way = Utils.GetBezierTangent(c.p0, c.p1, c.p2, c.p3, at); ta.speed = 4; ta.waitUntilTick = 0; s.leg = Stay.Leg.Joining; SetCurve(ref ta, ta.lanePosition, Nose(in ta), to, way); return false; }
  static float Start(in TrafficAgent ta, Stay s, float offset) { var first = TrafficManager.allPaths[ta.goingToWork ? ta.workPathIndex : ta.homePathIndex][0]; var r = RoadManager._.GetRoad(first.x); return Mathf.Clamp01(TrafficNetwork.LanePercent(first, s.park.percent) + (r != null ? offset / r.roadData.splineLength : 0)); }
  internal static bool From(ref TrafficAgent ta, float offset, ref float result) { var s = Of(in ta); if (s == null || s.Toward(in ta) || s.leg < Stay.Leg.Out) return true; result = Start(in ta, s, offset); return false; }
  internal static bool To(ref TrafficAgent ta, ref float result) { var s = Of(in ta); if (s == null || !s.Toward(in ta) || s.leg != Stay.Leg.Coming) return true; var path = TrafficManager.allPaths[ta.goingToWork ? ta.workPathIndex : ta.homePathIndex]; var end = path[path.Length - 1]; if (!s.park.Open() || end.x != s.park.road) { Drop(ta.allAgentsIndex); return true; }
    ta.streetParkingRoad = -1; float d = TrafficNetwork._.GetConnectionDistance(end, out var cut, ta.start); result = cut ? 1 : Mathf.Clamp01(TrafficNetwork.LanePercent(ta.start, s.park.percent) - 7 / d); return false; }
  internal static bool MayTurn(ref TrafficAgent ta, ref bool result) { var s = Of(in ta); if (s == null || !s.Toward(in ta) || s.leg != Stay.Leg.Coming) return true; var r = RoadManager._.GetRoad(ta.start.x); result = r == null || r.roadData.RoadMesh().OneWay || ta.destination.y % 10 >= 5 == s.park.left || ta.deathCount > 480 || TrafficManager._.IsStreetClear(ta.start.x, s.park.percent, s.park.left, ta.destination, in ta, false); if (!result) ta.deathCount += 30; return false; }

  // ---- runs while the game hands out agents one by one, so the others can be changed safely
  static void Housekeeping(ref TrafficAgent me) {
    if (sendHome.Count > 0) { foreach (int k in sendHome) { if (k == me.allAgentsIndex) { TrafficManager._.FlagAgentOutdated(ref me, false); continue; } var a = TrafficManager.allAgents[k]; if (a.allAgentsIndex != k || a.state == AgentState.Empty || a.goingToWork && a.pathIndex == 0) continue; TrafficManager._.FlagAgentOutdated(ref a, false); TrafficManager.allAgents[k] = a; } sendHome.Clear(); }
    if (fresh.Count == 0) return; var open = fresh.Where(c => c.Open()).ToList(); fresh.Clear(); foreach (var c in open) MoveIn(c, me.allAgentsIndex); }
  // on opening day, and after loading a city, cars that stand along the streets and on pavements nearby come off the street and into the bays
  static void MoveIn(CarPark c, int skip) {
    int goal = c.holder.Length * 7 / 10, moved = 0, rerouted = 0; var all = TrafficManager.allAgents; var near = new List<(float d, int k)>();
    for (int k = 0; k < all.Length; k++) { if (k == skip) continue; var ta = all[k]; if (ta.state == AgentState.Empty || ta.allAgentsIndex != k || stays.ContainsKey(k) || !Eligible(in ta, out var to) || c.lorries != (ta.householdType == 1) || c.lorries && c.place.lot != to.data.lotIndex) continue;
      if (ta.goingToWork != c.lorries) { if (ta.pathIndex > 0 && ta.state == AgentState.Active) { var path = TrafficManager.allPaths[ta.goingToWork ? ta.workPathIndex : ta.homePathIndex]; if (path != null && path.Length > 0 && path[path.Length - 1].x == c.road && (c.lorries || c.road != to.data.accessAllRoadsIndex) && ta.pathIndex < path.Length - 1 && Take(c, in ta, Stay.Leg.Coming) != null) rerouted++; } continue; }
      if (ta.state != AgentState.Parked) continue; float d = Vector3.Distance(c.gate, to.data.center); if (d > CarPark.Walk && !c.lorries) continue; if (c.lorries) d = 0; bool onStreet = ta.streetParkingRoad >= 0 || ta.slotIndex < 0; near.Add((d + (onStreet ? 0 : 1000), k)); }
    foreach (var (d, k) in near.OrderBy(x => x.d)) { if (moved >= goal || d > 1000 + CarPark.Close) break; var ta = all[k]; if (!Eligible(in ta, out var to)) continue; var s = Take(c, in ta, Stay.Leg.Parked); if (s == null) break; ta.FreeParkingSlot(ref ta, to); Settle(ref ta, s); VPIGAgentManager._.ClearAgentHistory(k); all[k] = ta; moved++; }
    SceneryStudio.I.Log($"car park: {moved} parked cars nearby moved into {c.holder.Length} bays ({near.Count} candidates), {rerouted} drivers already on the way"); }
}

[HarmonyPatch(typeof(TrafficAgent), "UnparkAgent")] static class CpUnpark { static bool Prefix(ref TrafficAgent ta) => Drivers.Unpark(ref ta); }
[HarmonyPatch(typeof(TrafficAgent), "ParkAgent")] static class CpPark { static bool Prefix(ref TrafficAgent ta, bool isSpawned) => Drivers.Arrive(ref ta, isSpawned); }
[HarmonyPatch(typeof(TrafficAgent), "RoadsidePause")] static class CpDeliver { static bool Prefix(ref TrafficAgent ta) => Drivers.Deliver(ref ta); }
[HarmonyPatch(typeof(TrafficAgent), "ContinueParking")] static class CpInside { static bool Prefix(ref TrafficAgent ta) => Drivers.Inside(ref ta); }
[HarmonyPatch(typeof(TrafficAgent), "LeaveParking")] static class CpLeave { static bool Prefix(ref TrafficAgent ta) => Drivers.Leaving(ref ta); }
[HarmonyPatch(typeof(TrafficAgent), "CanTurnIntoLot")] static class CpTurn { static bool Prefix(ref TrafficAgent ta, ref bool __result) => Drivers.MayTurn(ref ta, ref __result); }
[HarmonyPatch(typeof(TrafficNetwork), "GetPercentDestination")] static class CpTo { static bool Prefix(ref TrafficAgent ta, ref float __result) => Drivers.To(ref ta, ref __result); }
[HarmonyPatch(typeof(TrafficNetwork), "GetPercentStart")] static class CpFrom { static bool Prefix(ref TrafficAgent ta, float offset, ref float __result) => Drivers.From(ref ta, offset, ref __result); }
[HarmonyPatch(typeof(TrafficNetwork), "RepairRoute")] static class CpRepair { static bool Prefix(ref TrafficAgent ta, ref bool __result) => Drivers.Repair(ref ta, ref __result); }
[HarmonyPatch(typeof(TrafficManager), "ResetAgent")] static class CpReset { static void Prefix(int agentIndex) => Drivers.Drop(agentIndex); }
[HarmonyPatch(typeof(TrafficManager), "RemoveAgent")] static class CpGone { static void Prefix(int allAgentIndex) => Drivers.Drop(allAgentIndex); }
// buildings within reach count the bays: their parking score rises
[HarmonyPatch(typeof(LotUnit), "UpdateParkingScore")] static class CpScore { static void Postfix(LotUnit __instance) { if (Drivers.Parks.Count == 0 || __instance.data == null) return; float s = __instance.realtime.parking; if (s >= 100) return; foreach (var c in Drivers.Parks) { if (c.lorries) continue; float d = Vector3.Distance(c.gate, __instance.data.center); if (d < CarPark.Walk && c.road >= 0) s = Mathf.Max(s, Mathf.Lerp(s, 100, (1 - d / CarPark.Walk * .5f) * Mathf.Clamp01(c.holder.Length / 40f))); } __instance.realtime.parking = s; } }
