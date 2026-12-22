// The fence round a place: on or off with F, and a style that suits the place; the button beside it goes through the others.
using System; using System.Collections.Generic; using System.Linq; using ParkComposer; using UnityEngine;

static class Fences {
  static readonly (string label, string prefab)[] all = { ("Low hedge", "RoundHedge"), ("Tall hedge", "TallHedge"), ("Piers and railings", "Wallard"), ("Balustrade", "Stone"), ("White picket", "SimplePicket"), ("Low wall", "BeigeOldWall"), ("Iron railings", "CleanGrillWall"), ("Mesh on a wall", "GrillNewWall"), ("Dark boards", "NewWood"), ("Boards on brick", "NewWoodOnBricks"), ("Post and rail", "PC Fence rail"), ("Steel security", "PC Fence steel"), ("Bollards and chain", "PC Fence bollards"), ("Posts and rope", "PC Fence rope") };
  static readonly Dictionary<string, (bool on, int look)> chosen = new Dictionary<string, (bool, int)>();
  static int Named(string label) => Mathf.Max(0, Array.FindIndex(all, a => a.label == label));
  // what suits each kind, and whether it is normally fenced at all
  static (bool, int) Usual(Kind k) => k.style switch { Style.Natural => (false, Named(k.variant == "reserve" ? "Post and rail" : "Piers and railings")), Style.Formal => (true, Named("Low hedge")), Style.Plaza => (false, Named("Bollards and chain")), Style.Farm => (false, Named("Post and rail")), Style.Parking => (true, Named("Low hedge")), Style.Marina => (false, Named("Bollards and chain")), Style.Riverside => (false, Named("Post and rail")), Style.Beach => (false, Named("Posts and rope")), Style.Sports => (true, Named("Iron railings")), Style.Depot => (true, Named("Steel security")), Style.Retail => (false, Named("Low hedge")), Style.Camp => (true, Named("Post and rail")), Style.Golf => (false, Named("Tall hedge")), Style.Cemetery => (true, Named("Piers and railings")), Style.Solar => (true, Named("Steel security")), _ => (false, Named("Post and rail")) };
  static (bool on, int look) Of(Kind k) => chosen.TryGetValue(k.name, out var c) ? c : Usual(k);
  public static bool On(Kind k) => Of(k).on; public static string Label(Kind k) => all[Of(k).look].label;
  public static void Toggle(Kind k) { var (on, look) = Of(k); chosen[k.name] = (!on, look); }
  public static void Next(Kind k, int step) { var (_, look) = Of(k); for (int i = 0; i < all.Length; i++) { look = (look + step + all.Length) % all.Length; if (Index(look) >= 0) break; } chosen[k.name] = (true, look); }
  static int Index(int look) => Array.FindIndex(Assets._.Fences_FenceTool, g => g != null && g.name == all[look].prefab);
  public static int Prefab(Kind k) { int i = Index(Of(k).look); return i >= 0 ? i : Content.wall; }
  public static string Missing() => string.Join(", ", Enumerable.Range(0, all.Length).Where(i => Index(i) < 0).Select(i => all[i].prefab));
}
