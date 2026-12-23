// The preview must show the whole place before the ground is touched: on a slope it is laid over the hill (building levels it), and what grows there now is out of sight meanwhile.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using ParkComposer; using TMPro; using UnityEngine; using UnityEngine.UI;

partial class StudioTool {
  const float Over = .12f;
  // the surface the preview lies on: the level it will get, or today's ground where that is higher
  float Top(float x, float z) => K.level ? Mathf.Max(plane + (plan == null ? 0 : plan.Rise(new V(x, z))), H(new Vector3(x, 0, z))) + Over : H(new Vector3(x, 0, z));
  Vector3 Drape(V p) { var v = At(p, false); if (K.level) v.y = Top(p.x, p.z); return v; }
  // a piece of the preview: flat ones lean with the hill, the others stand clear of it
  void GhostOn(Prop p, GameObject pf, Vector3 at, float yaw) {
    Ghost(pf, at, yaw); if (!K.level || p.wet) return; var t = ghosts[ghosts.Count - 1].transform; float floor = plane + plan.Rise(p); if (p.still) { t.position = at + Vector3.up * Over; return; } float hx = Mathf.Max(p.w / 2, .3f), hz = Mathf.Max(p.d / 2, .3f); var q = Quaternion.Euler(0, yaw, 0);
    float S(float a, float b) { var v = at + q * new Vector3(a * hx, 0, b * hz); return Top(v.x, v.z); }
    if (p.flat || hx > 14 && p.name != "PC Stadium") { float e = S(1, 0), w = S(-1, 0), n = S(0, 1), s = S(0, -1), c = S(0, 0); var up = new Vector3(-(e - w) / (2 * hx), 1, -(n - s) / (2 * hz)).normalized; at.y += Mathf.Max(c, (e + w + n + s) / 4) - floor; t.SetPositionAndRotation(at, q * Quaternion.FromToRotation(Vector3.up, up)); return; }
    float high = floor + Over; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) high = Mathf.Max(high, S(a * .9f, b * .9f)); at.y += high - floor; t.position = at; }

  // ---- wild growth inside the outline is not drawn while the preview stands; nothing about the city changes
  struct Plant0 { public TerrainID id; public Vector2 pos; public int cell, slot; public byte kind; public VPIGPackedMatrix m; }
  readonly List<Plant0> growth = new List<Plant0>();
  void HideGrowth() {
    var fm = FloraMatrix._; var vm = VPIGFloraManager._; if (fm == null || vm == null) return; var pl = Ring(ring);
    float x0 = float.MaxValue, x1 = float.MinValue, z0 = x0, z1 = x1; foreach (var v in ring) { x0 = Mathf.Min(x0, v.x); x1 = Mathf.Max(x1, v.x); z0 = Mathf.Min(z0, v.z); z1 = Mathf.Max(z1, v.z); }
    for (float x = Mathf.Floor(x0 / 4) * 4 + 2; x < x1; x += 4) for (float z = Mathf.Floor(z0 / 4) * 4 + 2; z < z1; z += 4) {
      var v = new Vector3(x, 0, z); if (!pl.Inside(v) || taken.Contains((Mathf.FloorToInt(x), Mathf.FloorToInt(z)))) continue; var id = TerrainManager._.GetTerrainIdFromWorldPosition(v); if (id == null) continue;
      int cx = Mathf.Clamp((int)((x - (id.posPositive.x - SG.HALFWORLD)) * .25f), 0, 127), cz = Mathf.Clamp((int)((z - (id.posPositive.y - SG.HALFWORLD)) * .25f), 0, 127), c = cz * 128 + cx; byte k = id.cellPrototype[c]; int s = id.cellMatrixIndex[c];
      if (k == byte.MaxValue || s < 0 || k >= fm.floraTypes.Count) continue; var ft = fm.floraTypes[k]; if (ft.vpigTypeIndex < 0 || s >= ft.matrixSize) continue; var m = vm.objectMatrices[vm.types[ft.vpigTypeIndex].typeBase + s]; if (Gone(m)) continue;
      growth.Add(new Plant0 { id = id, pos = id.posPositive, cell = c, slot = s, kind = k, m = m }); VPIGFloraManager.ClearInstance(ft.vpigTypeIndex, s); } }
  static bool Gone(VPIGPackedMatrix m) => m.c1y == 0 && m.c0x == 0 && m.c0z == 0 && m.c3x == 0 && m.c3z == 0;
  // only what is still the same plant in the same place comes back: ground may have been streamed out, or cleared by building
  void ShowGrowth() {
    if (growth.Count == 0) return; var fm = FloraMatrix._; var vm = VPIGFloraManager._; if (fm != null && vm != null) foreach (var g in growth) {
      if (g.id == null || g.id.cellPrototype == null || g.id.posPositive != g.pos || g.id.cellPrototype[g.cell] != g.kind || g.id.cellMatrixIndex[g.cell] != g.slot) continue; var ft = fm.floraTypes[g.kind]; if (ft.vpigTypeIndex < 0 || !Gone(vm.objectMatrices[vm.types[ft.vpigTypeIndex].typeBase + g.slot])) continue;
      var a = g.m; var m = Matrix4x4.identity; m.m00 = a.c0x; m.m10 = a.c0y; m.m20 = a.c0z; m.m01 = a.c1x; m.m11 = a.c1y; m.m21 = a.c1z; m.m02 = a.c2x; m.m12 = a.c2y; m.m22 = a.c2z; m.m03 = a.c3x; m.m13 = a.c3y; m.m23 = a.c3z; VPIGFloraManager.SetInstance(ft.vpigTypeIndex, g.slot, m); }
    growth.Clear(); }
  public static string TestGrowth() { var t = SceneryStudio.Tool; int live = 0; foreach (var g in t.growth) if (g.id.cellPrototype[g.cell] == g.kind) live++; return $"hidden {t.growth.Count} still theirs {live}"; }
}
