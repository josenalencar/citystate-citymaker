// The game's bulldozer treats a place as one thing: point at any piece of it, the whole outline turns red, one click takes all of it. Alt: only that piece.
using System.Collections.Generic; using System.Linq; using Dreamteck.Splines; using HarmonyLib; using UnityEngine;

static class WholePlace {
  static readonly SGModDraw red = new SGModDraw(); static Place shown;
  internal static bool Single => Input.GetKey(KeyCode.LeftAlt) || Input.GetKey(KeyCode.RightAlt) || Filtered;
  // with one of Better Bulldozer's filters on (only props, only fences...) the player wants pieces, not places
  static System.Reflection.FieldInfo filter; static bool looked;
  static bool Filtered { get { if (!looked) { looked = true; filter = AccessTools.Field(AccessTools.TypeByName("DAVICC.AdvancedBulldozer.State"), "Mode"); } return filter != null && System.Convert.ToInt32(filter.GetValue(null)) != 0; } }
  // the place a prop, path, hedge or fence belongs to; roads and buildings never belong to one
  internal static Place Of(Object o) { var lot = o as LotUnit; if (lot != null) return Workplace.Own(lot) ? SceneryStudio.Places.FirstOrDefault(p => p.lot == lot.data.lotIndex) : null; if (o is GameObject g) { var k = Place.Key(g.transform.position); return SceneryStudio.Places.FirstOrDefault(p => p.props.Contains(k)); }
    if (o is SplineComputer { roadData: null } s) { foreach (var e in DataManager._.allFences) if (e.go == s.gameObject && e.data.bezierPoints != null && e.data.bezierPoints.Length > 0) { var k = Place.Key(e.data.bezierPoints[0].position); return SceneryStudio.Places.FirstOrDefault(p => p.fences.Contains(k)); } } return null; }
  // over open ground, trees or parked cars inside a place there is no object to point at: the ground itself counts
  internal static Place Under() => Raycaster.targetObject != null ? null : SceneryStudio.Places.LastOrDefault(p => p.Inside(Raycaster.hit.point));
  internal static void Show(Place p) { if (p == shown) return; shown = p; red.Clear(); if (p != null) foreach (var o in StudioTool.Together(p)) StudioTool.Line(red, o.ring.Select(v => new Vector3(v.x, 0, v.y)).ToList(), new Color(1, .3f, .22f), true); }
}
[HarmonyPatch(typeof(Bulldozer), "Update")] static class BulldozerShows {
  static Place pressed;
  static void Postfix(Bulldozer __instance, List<Object> ___selection) {
    if (!__instance.enabled || Raycaster.overUI || WholePlace.Single) { WholePlace.Show(null); pressed = null; return; }
    Place p = ___selection.Count > 0 ? WholePlace.Of(___selection[___selection.Count - 1]) : null, ground = ___selection.Count == 0 ? WholePlace.Under() : null; WholePlace.Show(p ?? ground);
    if ((p ?? ground) != null) __instance.constructionCostToolTip.ShowMessage("Remove this " + (p ?? ground).kind.ToLower(), false, ToolManager.Lines("Click: all of it", p != null ? "Alt: only this piece" : null));
    if (SGInput._.GetActionDown(PlayerInputAction.PrimaryAction)) pressed = ground; else if (!SGInput._.GetAction(PlayerInputAction.PrimaryAction)) { if (pressed != null && pressed == ground) { StudioTool.Remove(pressed); WholePlace.Show(null); SFX._.PlayUI("prop"); __instance.dragging = false; } pressed = null; } }
}
[HarmonyPatch(typeof(Bulldozer), nameof(Bulldozer.DestroySelection))] static class BulldozerTakesAll {
  static void Prefix(List<Object> ___selection) { if (WholePlace.Single) return; var gone = new HashSet<Place>(); foreach (var o in ___selection.ToList()) { var p = WholePlace.Of(o); if (p == null) continue; gone.Add(p); ___selection.Remove(o); } foreach (var p in gone) StudioTool.Remove(p); if (gone.Count > 0) { WholePlace.Show(null); SFX._.PlayUI("prop"); } }
}
[HarmonyPatch(typeof(Bulldozer), "OnDisable")] static class BulldozerEnds { static void Postfix() => WholePlace.Show(null); }
