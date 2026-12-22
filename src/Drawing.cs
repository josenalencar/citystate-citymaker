// Drawing the area: a paint brush (add, erase, any number of strokes) or corner points that stay visible and can be dragged. Edges glow through trees and grass.
using System; using System.Collections.Generic; using System.Linq; using HarmonyLib; using ParkComposer; using TMPro; using UnityEngine; using UnityEngine.UI;

public partial class StudioTool {
  internal enum Mode { Paint, Erase, Points } internal Mode mode = Mode.Paint; enum Stage { Drawing, Preview } Stage stage; int kind, seed = 1; float turn; readonly List<Vector3> ring = new List<Vector3>(); Plan plan; string problem; bool noRoad;
  Area area; readonly List<Area> undo = new List<Area>(); List<List<V>> holes = new List<List<V>>(), others = new List<List<V>>(); bool stroke, closed; V lastP; internal float brush = 16; int grab = -1; float redraw;
  readonly SGModDraw edge = new SGModDraw(), cursor = new SGModDraw();
  static readonly Color Good = new Color(1f, .8f, .25f), Bad = new Color(1, .3f, .22f), Under = new Color(.05f, .06f, .08f, .85f), White = new Color(1, 1, 1, .95f);

  // ---- the entrance: after the outline is drawn the player says where the way in goes; the layout is planned from it
  readonly List<Vector3> entries = new List<Vector3>(); List<int> fronts = new List<int>(); bool asking, asked; static readonly Color Way = new Color(.35f, .95f, .55f);
  bool Wheels => K.style is Style.Farm or Style.Parking or Style.Depot or Style.Retail or Style.Camp or Style.Solar; string Entrance => Wheels ? "entrance for vehicles" : "entrance on foot"; internal bool Asking => asking;
  void SnapEntries() { if (noRoad) { entries.Clear(); return; } for (int i = 0; i < entries.Count; i++) if (OnFront(new Piece { ring = ring, fronts = fronts }, entries[i], out var q)) entries[i] = q; }
  internal void FenceToggle() { Fences.Toggle(K); Fenced(); } internal void FenceNext(int step) { Fences.Next(K, step); Fenced(); } void Fenced() { if (stage == Stage.Preview) Compose(null); StudioBar.Refresh(); SFX._.PlayUI("click"); } internal bool HasFence => Fences.On(K); internal string FenceLabel => Fences.Label(K);
  internal void Ask() { if (running || stage != Stage.Preview || plan == null || noRoad) return; asking = asked = true; StudioBar.Refresh(); SFX._.PlayUI("click"); }
  void Entering(Vector3 p, bool over, bool down, MoneyToolTip tip) { if (over) { tip.Hide(); return; } p.y = 0; if (!OnFront(p, out var at, out var side)) { asking = false; return; } Circle(at, 2.6f, Way); Line(cursor, new List<Vector3> { p, at }, Way, false); bool more = !Wheels && side.entries.Count > 0;
    int sides = Good_.Count(q => !q.noRoad); tip.ShowMessage("Now place the " + Entrance + (sides > 1 ? $" ({sides} sides: point at the one you mean)" : ""), false, ToolManager.Lines(more ? "Click beside the road: one more entrance" : "Click beside the road: entrance here", "Drag an entrance: move it", "Enter: build", Keys.Name(Keys.Entrance) + " or right click: done"));
    if (down) { if (!more) foreach (var e in side.entries) entries.Remove(e); entries.Add(at); Compose(() => asking = problem == null && (!Wheels || Good_.Any(q => !q.noRoad && q.entries.Count == 0))); SFX._.PlayUI("click"); } }

  internal void Select(int k) { Abort(); bool keep = kind >= 0 && k >= 0 && ring.Count > 2 && (closed || area != null); kind = k; asking = asked = false; entries.Clear(); if (!enabled) { setActive.Invoke(null, new object[] { this }); enabled = true; } if (keep) Compose(); else Cancel(); StudioBar.Refresh(); }
  internal void SetMode(Mode m) { if (running || m == mode) return; if (m == Mode.Points && area != null) { area = null; undo.Clear(); closed = ring.Count > 2; } else if (m != Mode.Points && mode == Mode.Points && closed) { area = Area.From(ring.Select(v => new V(v.x, v.z)).ToList()); } else if (m != Mode.Points && mode == Mode.Points) Cancel(); mode = m; Show(); StudioBar.Refresh(); }
  internal void Resize(float by) { brush = Mathf.Clamp(Mathf.Round(brush + by), 4, 60); StudioBar.Refresh(); }
  internal void Another() { if (stage != Stage.Preview) return; seed++; Compose(); SFX._.PlayUI("click"); }
  internal bool Ready => !running && stage == Stage.Preview && problem == null && plan != null && Budget._.CanAfford(Cost());
  internal void Confirm() { if (running) return; if (Ready && !asked && !noRoad) Ask(); else if (Ready) Build(); else SFX._.PlayUI("wrong"); }
  void OnEnable() => StudioBar.Refresh();
  void OnDisable() { Cancel(); cursor.Clear(); if (PropTool._ != null) PropTool._.constructionCostToolTip.Hide(); if (ToolManager._ != null) ToolManager._.proceduralButtonSelector.SetActive(false); StudioBar.Refresh(); }
  internal void Cancel() { Abort(); ClearGhosts(); ring.Clear(); entries.Clear(); asking = asked = false; gripSide = -1; pieces.Clear(); holes.Clear(); others.Clear(); area = null; undo.Clear(); plan = null; problem = null; waiting = stroke = closed = false; grab = -1; stage = Stage.Drawing; edge.Clear(); StudioBar.Refresh(); }
  void ClearGhosts() { foreach (var g in ghosts) if (g != null) Destroy(g); ghosts.Clear(); items.Clear(); ShowGrowth(); }
  static float Reach => Mathf.Clamp(Metropolis_Camera._.transform.position.y * .02f, 3, 12); // how near a corner counts as on it, wider from high up

  void Update() {
    instant = false; if (running) { cursor.Clear(); if (Raycaster.overUI) PropTool._.constructionCostToolTip.Hide(); else PropTool._.constructionCostToolTip.ShowMessage("Laying it out...", false); return; }
    if (waiting && stage == Stage.Preview && (ring.Count > 2 || area != null) && WaterKnown()) { Compose(() => { if (problem == null) Ask(); }); return; }
    var tip = PropTool._.constructionCostToolTip; Vector3 p = Raycaster.hit.point; bool over = Raycaster.overUI, down = !over && SGInput._.GetActionDown(PlayerInputAction.PrimaryAction), held = Input.GetMouseButton(0); cursor.Clear();
    if (kind < 0) { if (over) { tip.Hide(); return; } var hit = SceneryStudio.Places.LastOrDefault(x => x.Inside(p)); edge.Clear(); if (hit != null) foreach (var o in Together(hit)) Line(edge, o.ring.Select(v => new Vector3(v.x, 0, v.y)).ToList(), Bad, true); tip.ShowMessage(hit != null ? "Remove this " + hit.kind.ToLower() : "Point at a place", false, ToolManager.Lines(hit != null ? "Click: remove all of it" : "Only places made with this tool")); if (down && hit != null) { Remove(hit); SFX._.PlayUI("prop"); } if (SGInput._.GetSecondaryClick()) SGModAPI.CloseTool(); return; }
    if (Keys.Layout.Down) Another(); if (Keys.Fence.Down) FenceToggle(); if (Keys.Look.Down) FenceNext(1); if (stage == Stage.Preview && SGInput._.GetActionDown(PlayerInputAction.Confirm)) { asking = false; Confirm(); return; }
    if (Keys.Entrance.Down) { if (asking) { asking = false; StudioBar.Refresh(); SFX._.PlayUI("click"); } else Ask(); }
    if (stage == Stage.Preview && problem == null && Grip(p, over, down, held, tip)) return;
    if (asking) { Entering(p, over, down, tip); if (!over && SGInput._.GetSecondaryClick()) { asking = false; SFX._.PlayUI("cancel"); StudioBar.Refresh(); } return; }
    if (mode == Mode.Points) Points(p, over, down, held, tip); else Brush(p, over, down, held, tip);
    if (enabled && !over && SGInput._.GetSecondaryClick()) Back(); }

  void Tip(MoneyToolTip tip, params string[] lines) { if (stage != Stage.Preview) { tip.ShowMessage(K.name, false, ToolManager.Lines(lines)); return; } double cost = Cost(); string rest = Rest(), note = Note(); tip.ShowMessage(problem ?? SG.MetroDollar(cost) + (note.Length > 0 ? "  " + note : ""), problem != null || !Budget._.CanAfford(cost), ToolManager.Lines(new[] { problem == null ? (asked || noRoad ? "Enter or Build: place it" : "Enter: next, the entrance") : null, Keys.Name(Keys.Entrance) + ": place entrances", Keys.Name(Keys.Layout) + (Planner.Looks(K.style, K.variant).Length > 0 ? ": next design, now " + Planner.LookName(K.style, K.variant, seed) : ": another layout"), Fences.On(K) ? Keys.Name(Keys.Fence) + ": no fence   " + Keys.Name(Keys.Look) + ": another fence" : Keys.Name(Keys.Fence) + ": fence it, open at the entrances", rest }.Concat(lines).ToArray())); }

  // ---- brush
  void Brush(Vector3 p, bool over, bool down, bool held, MoneyToolTip tip) {
    bool erase = mode == Mode.Erase || Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift); float wheel = SGInput._.GetAction(PlayerInputAction.Modifier) ? Input.mouseScrollDelta.y : 0; if (wheel != 0) Resize(Mathf.Sign(wheel) * 2); if (Keys.Less.Down) Resize(-3); if (Keys.More.Down) Resize(3);
    var at = new V(p.x, p.z); if (down && (area != null || !erase)) { undo.Add(area?.Clone()); while (undo.Count > 8) undo.RemoveAt(0); if (area == null) area = new Area(at); ClearGhosts(); plan = null; stage = Stage.Drawing; stroke = true; lastP = at; area.Stamp(at, at, brush, erase); Show(); StudioBar.Refresh(); }
    else if (stroke && held && !over && V.Dist(at, lastP) > .7f) { area.Stamp(lastP, at, brush, erase); lastP = at; if (Time.unscaledTime > redraw) { Show(); redraw = Time.unscaledTime + .03f; } }
    if (stroke && !held) { stroke = false; Painted(); }
    if (over) { tip.Hide(); return; } Circle(p, brush, erase ? Bad : White);
    if (stroke) tip.ShowMessage($"{Mathf.Max(0, area.Edges().Sum(l => Area.Signed(l))):0} m2", false); else Tip(tip, erase ? "Hold and paint: take away" : "Hold and paint: add", "Ctrl + wheel or " + Keys.Name(Keys.Less) + " " + Keys.Name(Keys.More) + ": brush size", "Shift: erase", undo.Count > 0 ? "Right click: undo" : null); }
  // a stroke has ended: keep clear of roads and buildings, tidy the edge, lay it out
  void Painted() { if (area.Edges().Count == 0) { Cancel(); return; } Compose(() => { if (pieces.Count == 0 && !waiting) { problem = null; plan = null; stage = Stage.Drawing; Show(); } }); }

  // ---- corner points
  void Points(Vector3 p, bool over, bool down, bool held, MoneyToolTip tip) {
    p.y = 0; float reach = Reach; int hot = -1; for (int i = 0; i < ring.Count; i++) if (Flat(ring[i] - p) < (hot < 0 ? reach : Flat(ring[hot] - p))) hot = i;
    if (grab >= 0) { if (held) { if (!over && Flat(ring[grab] - p) > .3f) { ring[grab] = p; if (ghosts.Count > 0) { ClearGhosts(); plan = null; stage = Stage.Drawing; } Show(); } tip.ShowMessage("Move this corner", false); return; } grab = -1; Compose(); StudioBar.Refresh(); return; }
    if (over) { tip.Hide(); return; }
    if (closed) { int side = -1; var foot = p; if (hot < 0) for (int i = 0; i < ring.Count; i++) { Vector3 a = ring[i], b = ring[(i + 1) % ring.Count]; var f = a + Vector3.Project(p - a, b - a); if (Vector3.Dot(f - a, b - a) > 0 && Vector3.Dot(f - b, a - b) > 0 && Flat(f - p) < reach) { side = i; foot = f; } }
      if (hot >= 0) Circle(ring[hot], reach * .8f, White); else if (side >= 0) Circle(foot, reach * .5f, White); if (down && side >= 0) { ring.Insert(side + 1, foot); hot = side + 1; } if (down && hot >= 0) { grab = hot; return; }
      Tip(tip, "Drag a corner: move it", "Drag an edge: new corner", "Right click: open it again"); return; }
    if (ring.Count > 0 && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) { var from = ring[ring.Count - 1]; float zero = ring.Count > 1 ? Heading(ring[ring.Count - 1] - ring[ring.Count - 2]) : RoadAngle(from), h = zero + Mathf.Round((Heading(p - from) - zero) / 45) * 45; var dir = Quaternion.Euler(0, h, 0) * Vector3.forward; p = from + dir * Mathf.Max(0, Vector3.Dot(p - from, dir)); }
    bool shut = ring.Count > 2 && (hot == 0 || Flat(ring[0] - p) < reach); Show(shut ? ring[0] : p, shut); if (shut) Circle(ring[0], reach, White); else Circle(p, 1.2f, White);
    if (down) { if (shut) { Close(); return; } if (ring.Count == 0 || Flat(ring[ring.Count - 1] - p) > 2) { ring.Add(p); SFX._.PlayUI("click"); StudioBar.Refresh(); } }
    if (ring.Count > 2 && SGInput._.GetActionDown(PlayerInputAction.Confirm)) { Close(); return; }
    Tip(tip, ring.Count == 0 ? "Click: first corner" : "Click: next corner", ring.Count > 2 ? "First corner or Enter: close" : null, ring.Count > 0 ? "Shift: straight and square" : null, ring.Count > 0 ? "Right click: undo" : null); }
  void Close() { closed = true; Compose(() => { if (problem == null) Ask(); }); }
  static float Flat(Vector3 v) => new Vector2(v.x, v.z).magnitude; static float Heading(Vector3 v) => Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;

  internal void Back() { if (running) return; SFX._.PlayUI("cancel"); if (mode == Mode.Points) { if (closed) { closed = false; ClearGhosts(); plan = null; stage = Stage.Drawing; Show(); } else if (ring.Count > 0) { ring.RemoveAt(ring.Count - 1); if (ring.Count == 0) Cancel(); } else SGModAPI.CloseTool(); }
    else if (undo.Count > 0) { area = undo[undo.Count - 1]; undo.RemoveAt(undo.Count - 1); ClearGhosts(); plan = null; stage = Stage.Drawing; if (area == null) Cancel(); else Painted(); } else if (area != null) Cancel(); else SGModAPI.CloseTool(); StudioBar.Refresh(); }

  // ---- what you see: a dark line under a bright one, on the ground or the water, plus corners with the length of every side
  void Show() => Show(null, false);
  void Show(Vector3? next, bool shut) { edge.Clear(); var c = problem != null ? Bad : Good; if (stage == Stage.Preview) foreach (var g in Good_.SelectMany(q => q.plan.gates)) { var v = new Vector3(g.x, 0, g.z); Circle(v, 2.6f, Way, edge); edge.Label(OnGround(v) + Vector3.up * 3, "Entrance", Way); }
    if (stage == Stage.Preview && (trimmed || mode != Mode.Points)) foreach (var q in pieces) { Line(edge, q.ring, q.problem == null ? Good : Bad, true); foreach (var h in q.holes) Line(edge, Up(h), Bad, true); }
    if (mode == Mode.Points) { var l = new List<Vector3>(ring); if (next != null && !shut) l.Add(next.Value); Line(edge, l, stage == Stage.Preview && trimmed && problem == null ? White : c, closed || shut || stage == Stage.Preview);
      if (mode == Mode.Points) { bool loop = closed || shut; for (int i = 0; i < ring.Count; i++) { Circle(ring[i], 1.6f, i == 0 && !closed ? White : c, edge); } for (int i = 0; i < l.Count - (loop ? 0 : 1); i++) { Vector3 a = l[i], b = l[(i + 1) % l.Count], m = (a + b) / 2; float d = Flat(a - b); if (d > 6) edge.Label(OnGround(m) + Vector3.up * 2, $"{d:0} m", White); } } return; }
    if (area == null || stage == Stage.Preview && pieces.Count > 0) return; var all = area.Edges(); foreach (var e in all) Line(edge, Up(Thin(e)), Area.Signed(e) > 0 ? Good : Bad, true); Hatch(); }
  static List<V> Thin(List<V> l) => l.Where((v, i) => i % 3 == 0).ToList(); static List<Vector3> Up(List<V> l) => l.Select(v => new Vector3(v.x, 0, v.z)).ToList();
  void Hatch() { var tint = new Color(Good.r, Good.g, Good.b, .35f); var es = area.Edges(); if (es.Count == 0) return; float x0 = es.Min(e => e.Min(v => v.x)), x1 = es.Max(e => e.Max(v => v.x)), z0 = es.Min(e => e.Min(v => v.z)), z1 = es.Max(e => e.Max(v => v.z)); const float gap = 5; // slanted lines, so the area reads as filled without hiding the city
    for (float o = Mathf.Floor((x0 - z1) / gap) * gap; o < x1 - z0; o += gap) { var run = new List<Vector3>(); for (float z = z0; z <= z1 + 2; z += 2) { bool on = z <= z1 && area.At(new V(o + z, z)) > .5f; if (on) run.Add(OnGround(new Vector3(o + z, 0, z))); else { if (run.Count > 1) edge.Polyline(run, tint, .35f); run.Clear(); } } } }
  static Vector3 OnGround(Vector3 v) { v.y = H(v); if (Surface(v, out float s)) v.y = Mathf.Max(v.y, s); v.y += .5f; return v; }
  internal static void Line(SGModDraw d, List<Vector3> r, Color c, bool loop) { if (r.Count < 2) return; var pts = new List<Vector3>(); int n = loop ? r.Count : r.Count - 1; for (int i = 0; i < n; i++) { Vector3 a = r[i], b = r[(i + 1) % r.Count]; int m = Mathf.Max(1, Mathf.CeilToInt(Flat(a - b) / 3)); for (int k = 0; k < m; k++) pts.Add(OnGround(Vector3.Lerp(a, b, k / (float)m))); } if (!loop) pts.Add(OnGround(r[r.Count - 1])); if (pts.Count < 2) return; float w = Mathf.Clamp(Metropolis_Camera._.transform.position.y * .006f, .7f, 3); d.Polyline(pts, Under, w * 2, loop); d.Polyline(pts, c, w, loop); }
  void Circle(Vector3 c, float r, Color col, SGModDraw on = null) { var l = new List<Vector3>(); int n = Mathf.Clamp((int)(r * 2), 12, 64); for (int i = 0; i < n; i++) l.Add(c + Quaternion.Euler(0, 360f * i / n, 0) * Vector3.forward * r); Line(on ?? cursor, l, col, true); }

  // for testing without the mouse: paint a stroke through points, or give corners
  public static string TestPaint(int k, float brush, float[] xz, bool build) { instant = true; var t = SceneryStudio.Tool; t.mode = Mode.Paint; t.Select(k); t.Cancel(); t.area = new Area(new V(xz[0], xz[1])); for (int i = 0; i + 1 < xz.Length; i += 2) { int j = Mathf.Min(i + 2, xz.Length - 2); t.area.Stamp(new V(xz[i], xz[i + 1]), new V(xz[j], xz[j + 1]), brush, false); } t.Show(); if (!build) return "painting, edges " + t.area.Edges().Count; t.Painted(); return Report(t); }
  public static string TestPoints(int k, float[] xz, bool shut) { instant = true; var t = SceneryStudio.Tool; t.mode = Mode.Points; t.Select(k); t.Cancel(); for (int i = 0; i + 1 < xz.Length; i += 2) t.ring.Add(new Vector3(xz[i], 0, xz[i + 1])); if (shut) t.Close(); else t.Show(); return shut ? Report(t) : "open outline"; }
  public static string TestBulldoze() { var b = FindObjectOfType<Bulldozer>(true); var pl = SceneryStudio.Places.LastOrDefault(); if (pl == null) return "no place"; int before = SceneryStudio.Places.Count, props = DataManager._.allProps.Count(), fences = DataManager._.allFences.Count(); var one = DataManager._.allProps.First(e => e.go != null && pl.props.Contains(Place.Key(e.data.position))).go; b.selection.Clear(); b.selection.Add(one); b.DestroySelection(); return $"bulldozed one {one.name}: places {before} to {SceneryStudio.Places.Count}, props {props} to {DataManager._.allProps.Count()}, fences {fences} to {DataManager._.allFences.Count()}"; }
  static string Report(StudioTool t) => $"{t.K.name}: {t.problem ?? "ok"} props {t.Good_.Sum(q => q.items.Count)} trees {t.Good_.Sum(q => q.plan.trees.Count)} paths {t.Good_.Sum(q => q.plan.paths.Count)} cars {t.Good_.Sum(q => q.plan.cars.Count)} parts [{string.Join("; ", t.pieces.Select(q => $"{(q.problem ?? "ok")} {q.plan?.area:0} m2 corners {q.ring.Count} holes {q.holes.Count} gates {q.plan?.gates.Count} road {!q.noRoad}"))}] road {!t.noRoad} water {t.pieces.Any(q => q.hasWater)}";
}
// Ctrl + wheel sizes the brush, so the camera must not zoom with it
[HarmonyPatch(typeof(Metropolis_Camera), "HandleScrollWheelZoom")] static class WheelIsBrush { static bool Prefix() => !(SceneryStudio.Tool != null && SceneryStudio.Tool.enabled && SGInput._.GetAction(PlayerInputAction.Modifier)); }

// ---- the bar above the city's own toolbar: how to draw, brush size, and the two things to do with a layout
static class StudioBar {
  static RectTransform bar; static Button paint, erase, points, less, more, again, entry, fence, look, clear, build; static TextMeshProUGUI size;
  static void Make() { var ui = SGModUIResources._; const float w = 1970, h = 76; bar = ui.CreatePanel(ui.parent, 0, 0, w, h); bar.name = "Studio bar"; bar.anchorMin = bar.anchorMax = new Vector2(.5f, 0); bar.pivot = new Vector2(.5f, 0); bar.anchoredPosition = new Vector2(-330, 120); float x = 12; Button B(string t, float bw, Action a, string tip) { var b = ui.CreateButton(bar, t, x, 10, bw, 56, () => { a(); SFX._.PlayUI("click"); }, 26); SGModUIResources.SetTooltip(b, tip); x += bw + 8; return b; }
    paint = B("Paint", 130, () => T.SetMode(StudioTool.Mode.Paint), "Hold and paint the area"); erase = B("Erase", 130, () => T.SetMode(StudioTool.Mode.Erase), "Paint away what is too much"); points = B("Points", 130, () => T.SetMode(StudioTool.Mode.Points), "Click corners one by one, drag them afterwards"); x += 14;
    less = B("-", 56, () => T.Resize(-3), "Smaller brush"); size = ui.CreateLabel(bar, "", x, 10, 104, 56, 26, TextAlignmentOptions.Center); x += 112; more = B("+", 56, () => T.Resize(3), "Larger brush"); x += 14;
    again = B("New layout", 200, () => T.Another(), "Same area, another design (N)"); entry = B("Entrance", 170, () => T.Ask(), "Place entrances, or drag the ones shown (G)"); fence = B("Fence", 120, () => T.FenceToggle(), "A fence round the whole place, open at the entrances, or none (H)"); look = B("", 270, () => T.FenceNext(1), "Another kind of fence (J)"); clear = B("Clear", 130, () => T.Cancel(), "Start over"); build = B("Build", 170, () => T.Confirm(), "Place it in the city (Enter)"); bar.sizeDelta = new Vector2(x + 4, h); }
  static StudioTool T => SceneryStudio.Tool;
  internal static void Refresh() { try { if (T == null || SGModUIResources._ == null) return; bool on = T.enabled && T.Drawing; if (bar == null) { if (!on) return; Make(); } bar.gameObject.SetActive(on); if (!on) return; var ui = SGModUIResources._; ui.SetButtonColors(paint, T.mode == StudioTool.Mode.Paint); ui.SetButtonColors(erase, T.mode == StudioTool.Mode.Erase); ui.SetButtonColors(points, T.mode == StudioTool.Mode.Points); size.text = $"{T.brush * 2:0} m"; less.interactable = more.interactable = T.mode != StudioTool.Mode.Points; ui.SetButtonColors(build, T.Ready); again.interactable = entry.interactable = build.interactable = T.HasPlan; ui.SetButtonColors(entry, T.Asking); ui.SetButtonColors(fence, T.HasFence); look.interactable = T.HasFence; var lt = look.GetComponentInChildren<TextMeshProUGUI>(true); if (lt != null) lt.text = T.FenceLabel; } catch (Exception e) { SceneryStudio.I.LogWarning("bar: " + e); } }
}
public partial class StudioTool { internal bool Drawing => kind >= 0; internal bool HasPlan => stage == Stage.Preview && problem == null; }
