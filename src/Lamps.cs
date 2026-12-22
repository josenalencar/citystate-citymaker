using System; using System.Collections.Generic; using System.Linq; using UnityEngine; using UnityEngine.Rendering.HighDefinition;

// The lamps of our places give light when the sun is low. Only the nearest ones are real lights, without shadows, so the cost does not grow with the city.
public class Lamps : MonoBehaviour {
  const int Max = 24; const float Far = 380, From = 16.05f, Full = 16.75f;   // hours on the game's sun, which sets at 16:44
  readonly List<(Vector3 at, bool flood)> all = new List<(Vector3, bool)>(); readonly List<(Light l, HDAdditionalLightData h)> pool = new List<(Light, HDAdditionalLightData)>(); int places = -1, props = -1; float next; bool dark = true;
  internal static Lamps I; internal string Status => all.Count + " lamps, " + pool.Count(p => p.l.enabled) + " lit"; void Awake() { I = this; }
  void Read() {
    places = SceneryStudio.Places.Count; props = DataManager._.allProps.Count; all.Clear(); if (places == 0) return;
    foreach (var e in DataManager._.allProps) { if (e.go == null) continue; string n = e.go.name; bool flood = n.StartsWith("PC Floodlight"), fire = n.StartsWith("PC Campfire"); if (!flood && !fire && !n.StartsWith("Light_Normal")) continue; var pos = e.data.position; if (!SceneryStudio.Places.Any(p => p.props.Contains(Place.Key(pos)) && p.Near(pos))) continue;
      var b = e.go.GetComponent<MeshFilter>().sharedMesh.bounds; all.Add((e.go.transform.TransformPoint(new Vector3(b.center.x, fire ? 1.2f : b.max.y - .35f, b.center.z)), flood)); } }
  void Update() {
    if (Time.unscaledTime < next) return; next = Time.unscaledTime + .4f; float on = Sun._ == null ? 0 : Mathf.InverseLerp(From, Full, Sun._.hour);
    if (on <= 0) { if (dark) return; dark = true; foreach (var (l, _) in pool) l.enabled = false; return; }
    dark = false; if (places != SceneryStudio.Places.Count || props != DataManager._.allProps.Count) Read(); var cam = Metropolis_Camera._.transform.position; var eye = Metropolis_Camera._.transform.forward; if (eye.y < -.2f) cam += eye * Mathf.Min(150, cam.y / -eye.y * .6f);
    int k = 0; foreach (var (at, flood) in all.Where(q => (q.at - cam).sqrMagnitude < Far * Far).OrderBy(q => (q.at - cam).sqrMagnitude).Take(Max)) { if (k == pool.Count) { var g = new GameObject("Studio lamp light"); g.transform.SetParent(transform, false); var nl = g.AddComponent<Light>(); nl.type = LightType.Point; nl.color = new Color(1, .8f, .55f); nl.shadows = LightShadows.None; pool.Add((nl, g.AddComponent<HDAdditionalLightData>())); }
      var (l, h) = pool[k++]; l.transform.position = at; h.SetRange(flood ? 45 : 17); h.SetIntensity((flood ? 60000 : 7000) * on, LightUnit.Lumen); l.enabled = true; }
    for (; k < pool.Count; k++) pool[k].l.enabled = false; }
}
