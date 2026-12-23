// Take the mod away and what was built with it is gone, and the city goes on. Every save therefore holds the city twice: the game's own files describe it as if each place had been
// bulldozed (no models, paths, workplaces, trees or ground paint of ours), and the mod's own folder keeps the whole of it. With the mod, the whole city is read.
// If the city was saved without the mod in between, the two no longer belong together: what was kept is dropped, and one starts from scratch.
using System; using System.Collections; using System.Collections.Generic; using System.IO; using System.Linq; using System.Security.Cryptography; using HarmonyLib; using MemoryPack; using UnityEngine; using IOPath = System.IO.Path;

static class CleanSave {
  internal const string Id = "47e54b787d62432a8aa18cf087de2999"; const string Buildings = "buildings.csm", Props = "props.csm", Fences = "fences.csm", Stamp = "stamp.bin", Ground = "ground.bin", Bak = ".bak";
  static readonly string[] Marked = { "economy.csm", Buildings, "misc.csm", Props, Fences };   // files the game writes anew at every save
  internal static readonly HashSet<string> SwitchedOn = new HashSet<string>();                 // the game's own models that only this mod offers
  internal static string From;          // folder with the whole city while one is being loaded, else null
  internal static bool Scratch, Grounded; // saved without the mod since; trees and paint came from our folder

  static string Kept(string core) => IOPath.Combine(core, "mods", Id, "whole");
  static byte[] Print(string core) { using var sha = SHA256.Create(); var all = new List<byte>(); foreach (var f in Marked) { var p = IOPath.Combine(core, f); using var s = File.OpenRead(p); all.AddRange(sha.ComputeHash(s)); } return sha.ComputeHash(all.ToArray()); }

  // the game's own format, by reflection: the compiler does not know the memory types in the signatures
  static object Call<T>(string name, params object[] a) { var m = typeof(MemoryPackSerializer).GetMethods().First(q => q.Name == name && q.IsGenericMethodDefinition && q.GetParameters()[0].ParameterType == typeof(Stream)).MakeGenericMethod(typeof(T)); var all = new object[m.GetParameters().Length]; a.CopyTo(all, 0); if (all[all.Length - 1] == null) all[all.Length - 1] = default(System.Threading.CancellationToken); var v = m.Invoke(null, all); var t = (System.Threading.Tasks.Task)v.GetType().GetMethod("AsTask").Invoke(v, null); t.GetAwaiter().GetResult(); return t is System.Threading.Tasks.Task<T> r ? (object)r.Result : null; }
  static T Read<T>(string file) { var b = File.ReadAllBytes(file); using var m = new MemoryStream(b, 0, b.Length, false, true); return (T)Call<T>("DeserializeAsync", m); }
  static byte[] Bytes<T>(T v) { using var m = new MemoryStream(); Call<T>("SerializeAsync", m, v); return m.ToArray(); }

  // ---- loading
  internal static void Look(string core) { From = null; Scratch = Grounded = false; string w = Kept(core), st = IOPath.Combine(w, Stamp); if (!File.Exists(st)) return; // no stamp: a city from before 1.1, its pieces are in the game's own files
    try { if (Print(core).SequenceEqual(File.ReadAllBytes(st))) From = w; else { Scratch = true; SceneryStudio.I.Log("this city was saved without Citymaker: its places are gone"); } } catch (Exception e) { Scratch = true; SceneryStudio.I.LogWarning("whole city not readable: " + e.Message); } }
  static readonly System.Reflection.MethodInfo core_ = AccessTools.Method(typeof(DataManager), "GetCoreFolder");
  internal static IEnumerator Terrains(DataManager dm, IEnumerator game) { Look((string)core_.Invoke(dm, null)); while (game.MoveNext()) yield return game.Current; if (From != null) try { Unpack(IOPath.Combine(From, Ground)); Grounded = true; } catch (Exception e) { SceneryStudio.I.LogWarning("trees and ground: " + e.Message); } }
  internal static LotData[] Lots(LotData[] lots) { if (From == null) return lots; var all = Read<AllLotsData>(IOPath.Combine(From, Buildings)); if (all.lotData == null || all.lotData.Length != lots.Length) { SceneryStudio.I.LogWarning("workplaces: the two lists of lots differ in length"); return lots; } LotManager.freeIndices = all.freeIndices ?? new Stack<int>(); LotManager._.nextAvailableIndex = all.nextAvailableIndex; return all.lotData; }

  // ---- trees and paint: by tile, which cells are ours and what is in them
  class Tile { public readonly Dictionary<int, byte> paint = new Dictionary<int, byte>(); public readonly Dictionary<int, (byte kind, byte offset)> trees = new Dictionary<int, (byte, byte)>(); public bool Any => paint.Count + trees.Count > 0; }
  static Dictionary<(int, int), Tile> tiles = new Dictionary<(int, int), Tile>();
  static Tile Of(Dictionary<(int, int), Tile> all, TerrainID id) { if (!all.TryGetValue((id.x, id.y), out var t)) all[(id.x, id.y)] = t = new Tile(); return t; }
  static bool Within(List<Vector2> r, float x, float z) { bool c = false; for (int i = 0, j = r.Count - 1; i < r.Count; j = i++) if ((r[i].y > z) != (r[j].y > z) && x < (r[j].x - r[i].x) * (z - r[i].y) / (r[j].y - r[i].y) + r[i].x) c = !c; return c; }
  static LotUnit LotOf(Place p) { if (p.lot < 0 || p.lot >= LotManager.lots.Length) return null; var l = LotManager.lots[p.lot]; return l != null && l.data != null && Workplace.Own(l) ? l : null; }
  static Dictionary<(int, int), Tile> Ours() { var all = new Dictionary<(int, int), Tile>(); float half = SG.HALFWORLD;
    foreach (var p in SceneryStudio.Places) { var lot = LotOf(p); List<Vector2> yard = null; if (lot != null && lot.lotSpline != null) yard = lot.lotSpline.GetPoints().Select(q => new Vector2(q.position.x, q.position.z)).ToList();
      foreach (var r in yard == null ? new[] { p.ring } : new[] { p.ring, yard }) for (float x = Mathf.Floor(r.Min(v => v.x)) - .5f; x < r.Max(v => v.x) + 1; x++) for (float z = Mathf.Floor(r.Min(v => v.y)) - .5f; z < r.Max(v => v.y) + 1; z++) {
        bool mine = yard != null && (Within(yard, x, z) || r == yard && (Within(yard, x + 1, z) || Within(yard, x - 1, z) || Within(yard, x, z + 1) || Within(yard, x, z - 1))); if (!mine && !Within(p.ring, x, z)) continue;
        var id = TerrainManager._.GetTerrainIdFromWorldPosition(new Vector3(x, 0, z)); if (id?.lots == null) continue; var pos = TerrainManager._.terrainArray[id.terrainArrayIndex].GetPosition(); int cx = Mathf.FloorToInt(x - pos.x), cz = Mathf.FloorToInt(z - pos.z); if (cx < 0 || cz < 0 || cx > 511 || cz > 511) continue; int k = cz * 512 + cx; byte v = id.lots[k]; if (v == 0 || v >= 128 && !mine) continue; Of(all, id).paint[k] = v; }
      foreach (var t in p.trees) { var id = TerrainManager._.GetTerrainIdFromWorldPosition(t); if (id == null) continue; int k = Mathf.Clamp((int)((t.z - (id.posPositive.y - half)) * .25f), 0, 127) * 128 + Mathf.Clamp((int)((t.x - (id.posPositive.x - half)) * .25f), 0, 127); if (id.cellPrototype[k] != 255) Of(all, id).trees[k] = (id.cellPrototype[k], id.cellOffset[k]); } }
    return all; }
  internal static void BeforeTerrains() { try { tiles = Ours(); } catch (Exception e) { tiles = new Dictionary<(int, int), Tile>(); SceneryStudio.I.LogError("trees and ground: " + e); } }
  internal static void Strip(SGTerrainData d) { if (d?.terrainID == null || !tiles.TryGetValue((d.terrainID.x, d.terrainID.y), out var t)) return; if (d.lots != null) foreach (int k in t.paint.Keys) d.lots[k] = 0; foreach (int k in t.trees.Keys) d.terrainID.cellPrototype[k] = 255; }
  // tiles written by an older version still hold our trees: have them written again
  internal static void Refresh() { if (Grounded || Scratch) return; foreach (var k in Ours().Where(t => t.Value.Any).Select(t => t.Key)) TerrainManager._.GetTerrainIdFrom2dIndex(k.Item1, k.Item2)?.MarkModified(); }
  static void Pack(string file) { using var w = new BinaryWriter(File.Create(file)); w.Write(1); w.Write(tiles.Count); foreach (var (k, t) in tiles.Select(q => (q.Key, q.Value))) { w.Write(k.Item1); w.Write(k.Item2); w.Write(t.paint.Count); foreach (var c in t.paint) { w.Write(c.Key); w.Write(c.Value); } w.Write(t.trees.Count); foreach (var c in t.trees) { w.Write(c.Key); w.Write(c.Value.kind); w.Write(c.Value.offset); } } }
  static void Unpack(string file) { using var r = new BinaryReader(File.OpenRead(file)); r.ReadInt32(); int n = r.ReadInt32(); while (n-- > 0) { var id = TerrainManager._.GetTerrainIdFrom2dIndex(r.ReadInt32(), r.ReadInt32()); int m = r.ReadInt32(); if (m > 0) id.lots ??= new byte[512 * 512]; while (m-- > 0) { int k = r.ReadInt32(); id.lots[k] = r.ReadByte(); } m = r.ReadInt32(); while (m-- > 0) { int k = r.ReadInt32(); id.cellPrototype[k] = r.ReadByte(); id.cellOffset[k] = r.ReadByte(); } if (id.lots != null) TerrainManager._.terrainPainter.WriteGround(TerrainManager._.terrainArray[id.terrainArrayIndex], id.paved, id.lots); } }

  // ---- saving: the last moment before the new files take the place of the old ones
  internal static void Split(string core) { string w = Kept(core); if (Directory.Exists(w)) Directory.Delete(w, true); string F(string n) => IOPath.Combine(core, n);
    var props = Read<AllPropsData>(F(Props)); var fences = Read<AllFencesData>(F(Fences));
    var pk = new HashSet<(int, int)>(SceneryStudio.Places.SelectMany(p => p.props)); var fk = new HashSet<(int, int)>(SceneryStudio.Places.SelectMany(p => p.fences)); bool Mine(string id) => id != null && (id.StartsWith(Id) || SwitchedOn.Contains(id));
    var keepP = (props.propData ?? new PropData[0]).Where(d => !Mine(d.contentID) && !(pk.Contains(Place.Key(d.position)) && SceneryStudio.Places.Any(p => p.props.Contains(Place.Key(d.position)) && p.Near(d.position)))).ToArray();
    var keepF = (fences.fenceData ?? new FenceData[0]).Where(d => !Mine(d.contentID) && !(d.bezierPoints != null && d.bezierPoints.Length > 0 && fk.Contains(Place.Key(d.bezierPoints[0].position)))).ToArray();
    if (SceneryStudio.Places.Count == 0 && keepP.Length == (props.propData?.Length ?? 0) && keepF.Length == (fences.fenceData?.Length ?? 0)) return;   // nothing of ours in this city
    var gone = new HashSet<int>(SceneryStudio.Places.Select(LotOf).Where(l => l != null).Select(l => l.data.lotIndex)); byte[] lots = null; if (gone.Count > 0) { var all = Read<AllLotsData>(F(Buildings)); Close(ref all, gone); lots = Bytes(all); }
    int was = props.propData?.Length ?? 0; props.propData = keepP; fences.fenceData = keepF; byte[] pb = Bytes(props), fb = Bytes(fences);
    Directory.CreateDirectory(w); foreach (var n in new[] { Buildings, Props, Fences }) File.Copy(F(n), IOPath.Combine(w, n)); Pack(IOPath.Combine(w, Ground));
    try { File.WriteAllBytes(F(Props), pb); File.WriteAllBytes(F(Fences), fb); if (lots != null) File.WriteAllBytes(F(Buildings), lots); File.WriteAllBytes(IOPath.Combine(w, Stamp), Print(core)); }
    catch { foreach (var n in new[] { Buildings, Props, Fences }) File.Copy(IOPath.Combine(w, n), F(n), true); throw; }
    SceneryStudio.I.Log($"saved: {was} props of which {was - keepP.Length} go with the mod, {gone.Count} workplaces, {tiles.Values.Sum(t => t.trees.Count)} trees"); }

  // what the game does when a lot is demolished, on the saved list: the workers look for another job, the shops for another supplier
  static void Close(ref AllLotsData all, HashSet<int> gone) { var free = all.freeIndices ?? new Stack<int>();
    foreach (var l in all.lotData) { if (l == null || gone.Contains(l.lotIndex)) continue; Drop(l.households, l, 0); Drop(l.clients, l, 1); Drop(l.serviceFleet, l, 2); if (l.serviceSubTo != null) for (int i = 0; i < l.serviceSubTo.Length; i++) if (gone.Contains(l.serviceSubTo[i])) l.serviceSubTo[i] = -1; }
    foreach (int k in gone) { all.lotData[k] = null; if (!free.Contains(k)) free.Push(k); } all.freeIndices = free;
    void Drop(LotHousehold[] a, LotData l, int type) { if (a == null) return; for (int i = 0; i < a.Length; i++) { var h = a[i]; if (h.homeLotIndex >= 0 && h.homeLotIndex != l.lotIndex && gone.Contains(h.homeLotIndex)) { if (type == 0) l.workers -= h.GetWorkingMembers(h.members); a[i] = new LotHousehold(0, -1, -1, (byte)type); if (type == 1) l.needsClientSearch = true; continue; }
        if (h.homeLotIndex != l.lotIndex || !gone.Contains(h.workLotIndex)) continue; h.allAgentsIndex = h.homePathIndex = h.workPathIndex = h.workLotIndex = -1; h.workHouseholdIndex = -1; h.pathIndex = 0; h.percentTraveled = 0; h.state = h.commute = h.transitUse = 0; h.goingToWork = false; a[i] = h; if (type == 0) l.needsJobSearch = true; if (type == 1) l.needsClientSearch = true; } } }
}
[HarmonyPatch(typeof(DataManager), "PublishCoreFolder")] static class SaveSplit { [HarmonyPriority(Priority.Last)] static void Prefix(string temporaryFolder) { try { CleanSave.Split(temporaryFolder); } catch (Exception e) { SceneryStudio.I.LogError("the save keeps our pieces in the game's files: " + e); try { var w = System.IO.Path.Combine(temporaryFolder, "mods", CleanSave.Id, "whole", "stamp.bin"); if (File.Exists(w)) File.Delete(w); } catch { } } } }
[HarmonyPatch(typeof(DataManager), nameof(DataManager.SaveTerrainsCoroutine))] static class SaveTiles { static void Prefix() => CleanSave.BeforeTerrains(); }
[HarmonyPatch(typeof(DataManager), "SaveSingleTerrainAsync")] static class SaveTile { static void Prefix(SGTerrainData data) => CleanSave.Strip(data); }
[HarmonyPatch(typeof(DataManager), "LoadAndRebuildAllTerrains")] static class LoadTiles { static void Postfix(DataManager __instance, ref IEnumerator __result) => __result = CleanSave.Terrains(__instance, __result); }
[HarmonyPatch(typeof(DataManager), nameof(DataManager.LoadProps))] static class LoadWholeProps { static void Prefix(ref string coreFolder) { if (CleanSave.From != null) coreFolder = CleanSave.From; } }
[HarmonyPatch(typeof(DataManager), nameof(DataManager.LoadFences))] static class LoadWholeFences { static void Prefix(ref string coreFolder) { if (CleanSave.From != null) coreFolder = CleanSave.From; } }
[HarmonyPatch(typeof(DataManager), nameof(DataManager.RebuildLots))] static class LoadWholeLots { static void Prefix(ref LotData[] lotData) => lotData = CleanSave.Lots(lotData); }
// the list of mods a city cannot do without: this one is no longer on it
[HarmonyPatch(typeof(SGModManager), nameof(SGModManager.SaveModList))] static class NotNeeded { static void Postfix(ref string[] __result) => __result = __result?.Where(m => !m.StartsWith(CleanSave.Id)).ToArray(); }
