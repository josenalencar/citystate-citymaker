// Farms, yards and retail parks are real workplaces: behind each one stands an ordinary industry or retail lot of the game, laid out by the
// game's own lot tool at the place's entrance. It hires, pays tax and sends its trucks like any other; only its building is left out, because
// the barn, the cranes or the stores of the place are what you see. Without the mod the lot is gone with the rest (CleanSave.cs).
using System; using System.Collections; using System.Collections.Generic; using System.Linq; using System.Reflection;
using HarmonyLib; using ParkComposer; using UnityEngine;

static class Workplace {
  static LotUnit making; static readonly BindingFlags Any = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; internal static string last = "";
  static Place PlaceOf(LotData d) => d == null || d.lotIndex < 0 ? null : SceneryStudio.Places.FirstOrDefault(p => p.lot == d.lotIndex);
  internal static bool Own(LotData d) => d != null && (making != null && ReferenceEquals(making.data, d) || d.estate >= (byte)EstateType.BR && d.estate <= (byte)EstateType.AI && d.state != LotState.Provisional && (d.blockData != null && d.blockData.Length == 0 && d.jobs > 0 || PlaceOf(d) != null));
  internal static bool Own(LotUnit lu) => lu != null && Own(lu.data);
  internal static bool Hauls(Place p) => p.kind is "Container yard" or "Timber yard" || p.bays.Count > 0 && p.kind is "Farm" or "Livestock farm" or "Orchard and vineyard";   // the places where lorries live
  internal static int Fleet(LotData d) { var p = PlaceOf(d); return p == null ? 0 : Hauls(p) ? Mathf.Clamp(p.bays.Count * 2 / 3, 1, 24) : p.docks.Count; } // a retail park is supplied by one lorry for each free dock; the game gives every shop a single one, whatever its size
  internal static int Jobs(LotData d) { var p = PlaceOf(d); return p != null ? p.jobs : pending > 0 && making != null && ReferenceEquals(making.data, d) ? pending : Mathf.Max(4, d.households?.Length ?? 0); } static int pending;
  static T Get<T>(object o, string n) => (T)o.GetType().GetField(n, Any).GetValue(o); static void Set(object o, string n, object v) => o.GetType().GetField(n, Any).SetValue(o, v); static object Call(object o, string n, params object[] a) => o.GetType().GetMethod(n, Any).Invoke(o, a);

  // zoning points of the streets near the gate, nearest first
  static IEnumerable<BezierPoint> Spots(Vector3 gate) { var l = new List<(float d, BezierPoint p)>(); foreach (var road in RoadManager.allRoads) { if (road == null || road.roadData == null || road.zoningPointsLeft == null || road.zoningPointsRight == null || !LotManager.Zonable(road.roadData.RoadMesh())) continue; foreach (var side in new[] { road.zoningPointsLeft, road.zoningPointsRight }) foreach (var q in side) { float d = Utils.Distance2D(q.position, gate); if (d < 32) { var c = q; c.splineIndex = road.allRoadsIndex; l.Add((d, c)); } } } return l.OrderBy(x => x.d).Select(x => x.p); }

  // the lot tool finds the street by its zoning markers, which only stand while the player is zoning: put them up round the gate, as the game does round the cursor
  static void Markers(Vector3 gate) { gate.y = Raycaster._.GetTerrainHeightAt(gate); var was = Raycaster.hit; try { Raycaster.hit.point = gate; LotManager.updateAnchors = true; LotManager.isUpdatingAnchors = false; LotManager._.UpdateAnchorVisibility().MoveNext(); } finally { Raycaster.hit = was; LotManager.updateAnchors = false; } }
  static void Unmark() { LotManager._.HideAllAnchors(); foreach (var z in Get<List<LotUnit>>(LotManager._, "zonedLots")) if (z != null && z.lineRenderer != null) z.lineRenderer.enabled = false; }
  // before the place itself is built: the lot tool refuses ground with props on it. False: no room, the place is scenery only
  internal static bool Create(Place pl, Work w) {
    var lt = LotTool._; var ds = lt.lotDesigner; if (lt.enabled || lt.urbanPlannerLots.Count > 0 || lt.preparationLots.Count > 0 || SceneryStudio.Places.Contains(pl)) { last = "the lot tool is busy"; return false; } var gate = new Vector3(w.gate.x, 0, w.gate.z); var into = Quaternion.Euler(0, w.inward, 0) * Vector3.forward;
    var mode = lt.mode; var rci = ds.selectedRCI; float depth = ds.lotDepth.value; float radius = VPIGFloraManager.interactionRadius; bool cursor = VPIGFloraManager.cursorInteraction; bool ok = false; last = "no free frontage at the entrance"; var tried = new List<string>();
    var parks = typeof(LotTool).GetField("park", Any); bool wasPark = parks != null && (bool)parks.GetValue(lt); // game 2.0 draws its parks with the same tool
    try { parks?.SetValue(lt, false); lt.mode = LotTool.ToolMode.Multi; ds.selectedRCI = w.kind == "retail" ? RCI.C : RCI.I; Set(lt, "multiBuilding", true); Markers(gate); int tries = 0;
      foreach (var spot in Spots(gate)) { if (ok || ++tries > 7) break; foreach (var (cw, cd) in new[] { (3, 3), (4, 3), (3, 4), (2, 3) }) {
          ds.lotDepth.SetValueWithoutNotify(cd); lt.CreateHelperLot(); LotTool.lotPoints.Clear(); Call(lt, "AutoDelimitLot", spot, 0, cw); if (!Get<bool>(lt, "feasible")) { last = Get<string>(lt, "refusal") ?? "not feasible"; tried.Add($"{spot.position.x:0},{spot.position.z:0} {cw}x{cd} {last} {LotTool.lotPoints.Count}p"); continue; }
          var pv = Get<LotUnit>(lt, "lotUnitPreview"); if (!pl.Inside(pv.data.center)) { last = "the lot would lie outside the place"; tried.Add($"{spot.position.x:0},{spot.position.z:0} {cw}x{cd} outside at {pv.data.center.x:0},{pv.data.center.z:0}"); continue; }
          Set(lt, "previewConstructionCost", 0.0); lt.BuildDefinitive(); var lu = lt.preparationLots.LastOrDefault(); if (lu == null) { last = "the lot tool built nothing"; continue; }
          lt.preparationLots.Remove(lu); lt.urbanPlannerLots.Remove(lu); Get<List<LotUnit>>(lt, "provisionalLotOrder").Remove(lu); lt.provisionalLotCosts.Remove(lu); Start(pl, lu, w); ok = true; break; } } }
    catch (Exception e) { last = (e.InnerException ?? e).ToString(); SceneryStudio.I.LogWarning("workplace: " + last); }
    finally { parks?.SetValue(lt, wasPark); try { Set(lt, "multiBuilding", false); lt.mode = mode; ds.selectedRCI = rci; ds.lotDepth.SetValueWithoutNotify(depth); Call(lt, "ClearConstructionCostPreview"); Get<LotUnit>(lt, "lotUnitPreview")?.ClearLandUseDecals(); var g = Get<GameObject>(lt, "lotPreview"); if (g != null) UnityEngine.Object.Destroy(g); LotTool.lotPoints.Clear(); Unmark(); LotManager.updateAnchors = false; VPIGFloraManager.interactionRadius = radius; VPIGFloraManager.cursorInteraction = cursor; } catch (Exception e) { SceneryStudio.I.LogWarning("lot tool reset: " + (e.InnerException ?? e)); } }
    SceneryStudio.I.Log("workplace " + w.kind + ": " + (ok ? $"lot {pl.lot}, {pl.jobs} jobs" : last + " | gate " + gate + " | " + string.Join("; ", tried.Take(12)))); return ok; }

  static void Start(Place pl, LotUnit lu, Work w) {
    pl.jobs = w.jobs; lu.ClearLandUseDecals(); if (lu.lineRenderer != null) lu.lineRenderer.enabled = false; var d = lu.data; d.zoningMinFloors = d.zoningMaxFloors = 1; d.residents = 0; d.jobs = 0; d.state = LotState.Vacant;
    for (int i = 0; i < d.xSize; i++) for (int j = 0; j < d.zSize; j++) if (d.grid[i, j].exists && d.grid[i, j].type != (byte)TileType.Building) d.grid[i, j].type = (byte)TileType.Free;
    pl.lot = d.lotIndex; making = lu; pending = w.jobs; lu.StartCoroutine(Run(lu, w.kind == "retail" ? EstateType.BR : EstateType.BI)); }
  static IEnumerator Run(LotUnit lu, EstateType estate) { yield return lu.ConstructBuilding(estate, 1); if (making == lu) { making = null; pending = 0; } try { if (estate == EstateType.BI) Contracts(lu); } catch (Exception e) { SceneryStudio.I.LogWarning("contracts: " + e); } SceneryStudio.I.Log("open: " + Describe(lu)); }
  // a new yard in a grown city would wait for new shops before its first lorry leaves. It takes over deliveries from the suppliers with the most customers per lorry,
  // the measure the game itself shares them out by, until all are equally busy; nobody loses the last one
  static void Contracts(LotUnit yard) { int want = Fleet(yard.data), got = 0, tried = 0; if (yard.data.accessAllRoadsIndex < 0) return; float Load(LotUnit l, int more) => (l.data.CountFactoryClients() + more) / (float)Mathf.Max(1, (int)l.data.deliveries); var c = yard.data.center; var no = new HashSet<(int, int)>();
    while (yard.data.CountFactoryClients() < want && tried++ < 40) { LotUnit shop = null; int slot = -1; float worst = Load(yard, 1), near = 1e9f; foreach (var l in LotManager.lots) { if (l == null || l.data == null || l.data.state != LotState.Built || l.rci != RCI.C && l.rci != RCI.O || l.data.clients == null) continue; float d = Utils.Distance2D(l.data.center, c); if (d > 1500) continue; for (int k = 0; k < l.data.clients.Length; k++) { var h = l.data.clients[k]; if (h.homeLotIndex < 0 || h.homeLotIndex >= LotManager.lots.Length || h.homeLotIndex == yard.data.lotIndex || h.allAgentsIndex < 0 || no.Contains((l.data.lotIndex, k))) continue; var from = LotManager.lots[h.homeLotIndex]; if (from == null || from.data == null || from.data.CountFactoryClients() < 2) continue; float b = Load(from, 0); if (b > worst || b == worst && shop != null && d < near) { worst = b; near = d; shop = l; slot = k; } } }
      if (shop == null) break; no.Add((shop.data.lotIndex, slot)); var lh = new LotHousehold(0, yard.data.FreeFactoryClientIndex(), yard.data.lotIndex, 1) { workLotIndex = shop.data.lotIndex, workHouseholdIndex = (short)slot }; if (!TrafficNetwork._.IsPathfindSuccessful(out var there, out var back, out var commute, out var transit, lh)) continue; var was = shop.data.clients[slot]; if (!TrafficManager._.ResetAgent(was.allAgentsIndex, was.homeLotIndex, was.homeHouseholdIndex, was.householdType) || shop.data.clients[slot].homeLotIndex >= 0) continue; TrafficNetwork._.CreateTrafficAgent(lh, there, back, (Commute)commute, transit, false); got++; }
    if (got > 0) Drivers.Again(yard.data.lotIndex); SceneryStudio.I.Log($"yard: {got} deliveries taken over from busier suppliers, room for {want}"); }
  internal static void Remove(Place pl) { int k = pl.lot; pl.lot = -1; if (k < 0 || k >= LotManager.lots.Length) return; var lu = LotManager.lots[k]; if (lu == null || lu.data.blockData == null || lu.data.blockData.Length > 0) return; if (!SGModEdit.TryRemoveLot(lu, out string e)) SceneryStudio.I.LogWarning("workplace: " + e); }
  static string Describe(LotUnit lu) => $"lot {lu.data.lotIndex} {lu.estate} {lu.data.state} jobs {lu.data.jobs} workers {lu.data.workers} trucks {lu.data.deliveries} road {lu.data.accessAllRoadsIndex} at {lu.data.center.x:0},{lu.data.center.z:0} height {lu.data.height:0.0}";
  internal static string Status() => string.Join("; ", SceneryStudio.Places.Where(p => p.jobs > 0).Select(p => p.kind + ": " + (p.lot >= 0 && LotManager.lots[p.lot] != null ? Describe(LotManager.lots[p.lot]) : "no lot"))) + " | last: " + last;
  internal static void Gone(LotUnit lu) { foreach (var p in SceneryStudio.Places) if (p.lot >= 0 && lu != null && lu.data != null && p.lot == lu.data.lotIndex) p.lot = -1; }
  internal static IEnumerator Nothing() { yield break; }
}

[HarmonyPatch(typeof(LotBuilding), nameof(LotBuilding.ConstructBlockData))] static class NoBlocks { static bool Prefix(LotUnit lu) { if (!Workplace.Own(lu)) return true; int n = Workplace.Jobs(lu.data); lu.data.blockData = Array.Empty<BlockData>(); lu.data.SetJobs(n); return false; } }
// freight is what a truck yard does: it takes on more of the city's deliveries than a factory with as many workers
[HarmonyPatch(typeof(LotData), nameof(LotData.SetJobs))] static class YardFleet { static void Postfix(LotData __instance) { if (Workplace.Own(__instance)) __instance.deliveries = Mathf.Max(__instance.deliveries, Workplace.Fleet(__instance)); } }
[HarmonyPatch(typeof(LotData), nameof(LotData.BuiltCapacity))] static class PlaceCapacity { [HarmonyPriority(Priority.Last)] static void Postfix(LotData __instance, ref int __result) { if (Workplace.Own(__instance)) __result = Workplace.Jobs(__instance); } }
// everything the game would put on the lot is left out
// (game 1.2 and 2.0 spread this over different functions, some of them step by step in one version and at once in the other: whichever are there are used)
static class Dressing {
  static readonly (Type t, string n)[] all = { (typeof(LotBuilding), "BuildLotFence"), (typeof(LotBuilding), "BuildParkingFence"), (typeof(LotProping), "GatherPropsFromCatalog"), (typeof(LotProping), "GatherPropsOnParkingGrid"), (typeof(LotProping), "GatherAndCreateSignsFromCatalog"), (typeof(LotProping), "GatherPropsOnBuildingBlocks"), (typeof(LotProping), "GatherAndCreateSigns"), (typeof(LotProping), "InstantiateProps"), (typeof(LotProping), "CreateGroundProps") };
  internal static IEnumerable<MethodBase> Of(Type result) { foreach (var (t, n) in all) foreach (var m in t.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.DeclaredOnly)) if (m.Name == n && m.ReturnType == result && m.GetParameters().Any(p => p.Name == "lu" && p.ParameterType == typeof(LotUnit))) yield return m; }
}
[HarmonyPatch] static class NoDressing { static IEnumerable<MethodBase> TargetMethods() => Dressing.Of(typeof(void)); static bool Prefix(LotUnit lu) => !Workplace.Own(lu); }
[HarmonyPatch] static class NoDressingSteps { static IEnumerable<MethodBase> TargetMethods() => Dressing.Of(typeof(IEnumerator)); static bool Prefix(LotUnit lu, ref IEnumerator __result) { if (!Workplace.Own(lu)) return true; __result = Workplace.Nothing(); return false; } }
[HarmonyPatch(typeof(LotBuilding), nameof(LotBuilding.InstantiateBlocks))] static class NoStructure { static bool Prefix(LotBuilding __instance, LotUnit lu, ref IEnumerator __result) { if (!Workplace.Own(lu)) return true; __instance.ClearConstructionSite(lu); __result = Workplace.Nothing(); return false; } }
[HarmonyPatch] static class NoParkingGround {
  static IEnumerable<MethodBase> TargetMethods() { yield return AccessTools.Method(typeof(LotUnit), "TerraformUnderParkingLot"); yield return AccessTools.Method(typeof(LotUnit), "CombineParking"); }
  static bool Prefix(LotUnit __instance, ref IEnumerator __result) { if (!Workplace.Own(__instance)) return true; __result = Workplace.Nothing(); return false; } }
// no building, no shop signs: nothing to merge
[HarmonyPatch(typeof(LotUnit), "Combine", new[] { typeof(List<GameObject>), typeof(GameObject), typeof(Material), typeof(bool), typeof(bool) })] static class NothingToMerge { static bool Prefix(LotUnit __instance, List<GameObject> gos) => gos.Count > 0 || !Workplace.Own(__instance); }
[HarmonyPatch(typeof(LotUnit), nameof(LotUnit.FitParking))] static class NoParking { static bool Prefix(LotUnit __instance) => !Workplace.Own(__instance); }
[HarmonyPatch(typeof(LotUnit), nameof(LotUnit.AssignTreeOrProp))] static class NoGreen { static bool Prefix(LotUnit __instance, LotTile lt, ref TileType __result) { if (!Workplace.Own(__instance)) return true; __result = (TileType)lt.type; return false; } }
[HarmonyPatch(typeof(VPIGBuildingManager), nameof(VPIGBuildingManager.RegisterLot))] static class NoBuildingRecord { static bool Prefix(LotUnit __0) => !Workplace.Own(__0); }
[HarmonyPatch(typeof(VPIGGroundManager), nameof(VPIGGroundManager.RegisterLot))] static class NoGroundRecord { static bool Prefix(LotUnit __0) => !Workplace.Own(__0); }
