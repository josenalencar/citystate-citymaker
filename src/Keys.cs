// Shortcuts. They are registered with the game, so they show up under Settings > Input > Mods, can be changed there, and rest while the player types.
// None is a key of the game itself: Q E R F W A S D Z X (camera), U B Space, 1-4, F1-F7 are taken.
using System.Collections.Generic; using System.Linq; using HarmonyLib; using ParkComposer; using UnityEngine;

static class Keys {
  public static SGModKey Entrance, Layout, Fence, Look, Less, More;
  public static void Register(SGCodeMod m) { SGModKey K(string id, string label, KeyCode k) => SGModAPI.RegisterKey(m, id, "Scenery: " + label, k); Entrance = K("entrance", "place entrances", KeyCode.G); Layout = K("layout", "new layout", KeyCode.N); Fence = K("fence", "fence on or off", KeyCode.H); Look = K("fence-look", "another fence", KeyCode.J); Less = K("brush-less", "smaller brush", KeyCode.LeftBracket); More = K("brush-more", "larger brush", KeyCode.RightBracket); }
  static SGModKey[] All => new[] { Entrance, Layout, Fence, Look, Less, More };
  internal static bool Taken(SGModKey k) => !All.Contains(k) && All.Any(o => o != null && o.key == k.key);
  public static string Name(SGModKey k) => k.key switch { KeyCode.LeftBracket => "[", KeyCode.RightBracket => "]", _ => k.key.ToString() };
}

// Other mods use the same keys for things of their own (G opens the City Hall of one). While this tool is open its keys are its own
[HarmonyPatch(typeof(SGModKey), nameof(SGModKey.Down), MethodType.Getter)] static class KeysAreOurs { static void Postfix(SGModKey __instance, ref bool __result) { if (__result && SceneryStudio.Tool != null && SceneryStudio.Tool.enabled && Keys.Taken(__instance)) __result = false; } }

public partial class StudioTool {
  // ---- every entrance on the preview can be taken with the mouse and moved along its road
  int gripSide = -1, gripGate; Vector3 gripAt;
  bool Grip(Vector3 p, bool over, bool down, bool held, MoneyToolTip tip) {
    p.y = 0; if (gripSide >= pieces.Count) gripSide = -1;
    if (gripSide >= 0) { var q = pieces[gripSide]; if (held) { if (!over && OnFront(q, p, out var at)) gripAt = at; Circle(gripAt, 3.2f, White); tip.ShowMessage("Entrance", false, ToolManager.Lines("Release: move it here")); return true; } MoveGate(q, gripGate, gripAt); gripSide = -1; return true; }
    if (over || stroke) return false; float best = Mathf.Max(3.2f, Reach * .7f); int s = -1, g = -1; for (int i = 0; i < pieces.Count; i++) { var q = pieces[i]; if (q.problem != null || q.noRoad) continue; for (int k = 0; k < q.plan.gates.Count; k++) { float d = Flat(At3(q.plan.gates[k]) - p); if (d < best) { best = d; s = i; g = k; } } }
    if (s < 0) return false; var side = pieces[s]; bool many = side.plan.gates.Count > 1; Circle(At3(side.plan.gates[g]), 3.4f, White); tip.ShowMessage("Entrance", false, ToolManager.Lines("Drag: move it along the road", many ? "Right click: remove it" : null));
    if (down) { gripSide = s; gripGate = g; gripAt = At3(side.plan.gates[g]); SFX._.PlayUI("click"); } else if (many && SGInput._.GetSecondaryClick()) { var l = GateList(side); l.RemoveAt(g); SetGates(side, l); } return true; }
  static Vector3 At3(V v) => new Vector3(v.x, 0, v.z); static List<Vector3> GateList(Piece q) => q.plan.gates.Select(At3).ToList();
  void MoveGate(Piece q, int g, Vector3 to) { if (q.plan == null || g >= q.plan.gates.Count || Flat(At3(q.plan.gates[g]) - to) < .5f) return; var l = GateList(q); l[g] = to; SetGates(q, l); }
  void SetGates(Piece q, List<Vector3> l) { foreach (var e in q.entries) entries.Remove(e); entries.AddRange(l); asked = true; Compose(); StudioBar.Refresh(); SFX._.PlayUI("click"); }
  // for testing without the mouse
  public static string TestGrip(int s, int g, float x, float z) { var t = SceneryStudio.Tool; if (s >= t.pieces.Count) return "no such side"; var q = t.pieces[s]; string was = string.Join(" ", q.plan.gates.Select(v => $"{v.x:0},{v.z:0}")); if (!OnFront(q, new Vector3(x, 0, z), out var at)) return "no road"; t.MoveGate(q, g, at); return $"{was} -> {string.Join(" ", t.pieces[s].plan.gates.Select(v => $"{v.x:0},{v.z:0}"))} | {Report(t)}"; }
}
