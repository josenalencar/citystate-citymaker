// The preview must show the whole place before the ground is touched: on a slope it is laid over the hill (building levels it), and what grows there now is out of sight meanwhile.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using ParkComposer; using TMPro; using UnityEngine; using UnityEngine.UI;

partial class StudioTool {
  const float Over = .12f;
  // the surface the preview lies on: the level it will get. Where today's ground still sticks out above that level, a soft swell carries the preview over it
  float Top(float x, float z) => K.level ? plane + (plan == null ? 0 : plan.Rise(new V(x, z))) + Swell(x, z) + Over : H(new Vector3(x, 0, z));
  Vector3 Drape(V p) { var v = At(p, false); if (K.level) v.y = Top(p.x, p.z); return v; }
  float[] swell; int swX, swZ, swW, swH; const int SwS = 2; bool swells;
  float Swell(float x, float z) { if (!swells) return 0; float fx = Mathf.Clamp((x - swX) / SwS, 0, swW - 1.001f), fz = Mathf.Clamp((z - swZ) / SwS, 0, swH - 1.001f); int ix = (int)fx, iz = (int)fz, k = iz * swW + ix; fx -= ix; fz -= iz; return (swell[k] * (1 - fx) + swell[k + 1] * fx) * (1 - fz) + (swell[k + swW] * (1 - fx) + swell[k + swW + 1] * fx) * fz; }
  // how far the ground stands above the level, widened by 10 m and then smoothed over 8 m: never below the ground, and without a crease
  System.Collections.IEnumerator Swelling() {
    swells = false; if (!K.level) yield break; const int M = 14; swX = Mathf.FloorToInt(ring.Min(v => v.x)) - M; swZ = Mathf.FloorToInt(ring.Min(v => v.z)) - M; swW = Mathf.CeilToInt((ring.Max(v => v.x) + M - swX) / SwS) + 2; swH = Mathf.CeilToInt((ring.Max(v => v.z) + M - swZ) / SwS) + 2; var a = new float[swW * swH]; bool any = false; var pl = Ring(ring);
    for (int z = 0; z < swH; z++) for (int x = 0; x < swW; x++) { if (Late) yield return null; var v = new Vector3(swX + x * SwS, 0, swZ + z * SwS); bool near = pl.Inside(v) || pl.Inside(v + new Vector3(3, 0, 0)) || pl.Inside(v - new Vector3(3, 0, 0)) || pl.Inside(v + new Vector3(0, 0, 3)) || pl.Inside(v - new Vector3(0, 0, 3)); if (!near) continue; float d = H(v) - plane - plan.Rise(new V(v.x, v.z)); if (d > .02f) { a[z * swW + x] = d; any = true; } }
    if (!any) yield break; float[] Pass(float[] f, int r, bool most, bool along) { var g = new float[f.Length]; for (int z = 0; z < swH; z++) for (int x = 0; x < swW; x++) { float m = 0; for (int k = -r; k <= r; k++) { int px = along ? Mathf.Clamp(x + k, 0, swW - 1) : x, pz = along ? z : Mathf.Clamp(z + k, 0, swH - 1); float q = f[pz * swW + px]; m = most ? Mathf.Max(m, q) : m + q; } g[z * swW + x] = most ? m : m / (2 * r + 1); } return g; }
    foreach (var (r, most) in new[] { (5, true), (2, false), (2, false) }) foreach (bool along in new[] { true, false }) { a = Pass(a, r, most, along); if (Late) yield return null; } swell = a; swells = true; }

  // the pieces are handed to the game's own way of drawing props: many at once, lighter models far away. As separate objects a farm took the game from 40 frames a second to 8
  object crowd; readonly List<(GameObject pf, Matrix4x4 m, int size)> queue = new List<(GameObject, Matrix4x4, int)>();
  void Stand(GameObject pf, int k, Vector3 at, Quaternion q) => queue.Add((pf, Matrix4x4.TRS(at, q, pf.transform.localScale), PropsLibrary._.playerProps[k].propSize));
  void Crowd() { FloorDone(); if (queue.Count == 0) return; crowd ??= new object(); VPIGPropManager.BeginBatch(); try { foreach (var (pf, m, size) in queue) VPIGPropManager.Register(crowd, pf, m, size); } finally { queue.Clear(); VPIGPropManager.EndBatch(); } }
  void Disperse() { queue.Clear(); fv.Clear(); fn.Clear(); ft.Clear(); fu.Clear(); fi.Clear(); if (crowd == null) return; if (VPIGPropManager._ != null) VPIGPropManager.Unregister(crowd); crowd = null; }

  // paving over a swell: every corner of every slab goes to the smooth surface, so neighbours meet
  readonly List<Vector3> fv = new List<Vector3>(), fn = new List<Vector3>(); readonly List<Vector4> ft = new List<Vector4>(); readonly List<Vector2> fu = new List<Vector2>(); readonly List<int> fi = new List<int>();
  static readonly Dictionary<Mesh, (Vector3[] v, Vector3[] n, Vector4[] t, Vector2[] u, int[] i)> cut = new Dictionary<Mesh, (Vector3[], Vector3[], Vector4[], Vector2[], int[])>();
  void Floor(Mesh m, Vector3 at, Quaternion q, float level) { if (!cut.TryGetValue(m, out var c)) cut[m] = c = (m.vertices, m.normals, m.tangents, m.uv, m.triangles); int b = fv.Count; bool tan = c.t.Length == c.v.Length, uv = c.u.Length == c.v.Length;
    for (int i = 0; i < c.v.Length; i++) { var v = at + q * c.v[i]; v.y += Top(v.x, v.z) - level; fv.Add(v); fn.Add(q * c.n[i]); var t = tan ? c.t[i] : new Vector4(1, 0, 0, 1); var d = q * new Vector3(t.x, t.y, t.z); ft.Add(new Vector4(d.x, d.y, d.z, t.w)); fu.Add(uv ? c.u[i] : default); } foreach (int i in c.i) fi.Add(b + i); if (fv.Count > 60000) FloorDone(); }
  void FloorDone() { if (fv.Count == 0) return; var m = new Mesh { name = "paving preview", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; m.SetVertices(fv); m.SetNormals(fn); m.SetTangents(ft); m.SetUVs(0, fu); m.SetTriangles(fi, 0); m.RecalculateBounds(); var o = new GameObject("paving preview") { layer = 2 }; o.AddComponent<MeshFilter>().sharedMesh = m; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = Assets._.Props0; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; ghosts.Add(o); fv.Clear(); fn.Clear(); ft.Clear(); fu.Clear(); fi.Clear(); }

  // a piece of the preview: flat ones follow the surface, the others stand clear of it
  void GhostOn(Prop p, GameObject pf, int k, Vector3 at, float yaw) {
    var q = Quaternion.Euler(0, yaw, 0); if (!K.level || p.wet) { Stand(pf, k, at, q); return; } float floor = plane + plan.Rise(p); if (p.still) { Stand(pf, k, at + Vector3.up * Over, q); return; } float hx = Mathf.Max(p.w / 2, .3f), hz = Mathf.Max(p.d / 2, .3f);
    float S(float a, float b) { var v = at + q * new Vector3(a * hx, 0, b * hz); return Top(v.x, v.z); }
    if (p.flat || hx > 14 && p.name != "PC Stadium") { var mesh = pf.GetComponent<MeshFilter>().sharedMesh; if (swells && p.flat && mesh.vertexCount < 3000 && mesh.isReadable) { Floor(mesh, at, q, floor); return; }
      float e = S(1, 0), w = S(-1, 0), n = S(0, 1), s = S(0, -1), c = S(0, 0); var up = new Vector3(-(e - w) / (2 * hx), 1, -(n - s) / (2 * hz)).normalized; at.y += Mathf.Max(c, (e + w + n + s) / 4) - floor; Stand(pf, k, at, q * Quaternion.FromToRotation(Vector3.up, up)); return; }
    float high = floor + Over; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) high = Mathf.Max(high, S(a * .9f, b * .9f)); at.y += high - floor; Stand(pf, k, at, q); }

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

// flat paving casts no shadow: side by side the slabs only darkened each other's edges, a black line along every row of a car park
[HarmonyPatch(typeof(VPIGPropManager), nameof(VPIGPropManager.Register))] static class PavingNoShadow {
  static readonly HashSet<GameObject> seen = new HashSet<GameObject>();
  static void Prefix(GameObject prefab) { if (prefab == null || !seen.Add(prefab) || !prefab.name.StartsWith("PC ") || !prefab.TryGetComponent<MeshFilter>(out var f) || f.sharedMesh == null || f.sharedMesh.bounds.max.y > .2f) return; var d = PropsLibrary._.allProps.Find(x => x != null && x.prefab == prefab); if (d != null) d.noShadows = true; } }
