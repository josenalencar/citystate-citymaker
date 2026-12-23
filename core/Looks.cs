using System; using System.Collections.Generic; using System.Linq;
namespace ParkComposer {
// every kind has a few designs with a name; "another layout" goes to the next one, so each press shows a really different place
public partial class Planner {
  public static string[] Looks(Style st, string v) => (st, v ?? "") switch {
    (Style.Farm, "ranch") => new[] { "Cattle ranch", "Sheep farm", "Horse farm", "Dairy and hay" }, (Style.Farm, "orchard") => new[] { "Vineyard", "Fruit orchard", "Vines and fruit" },
    (Style.Farm, _) => new[] { "Wheat farm", "Dairy farm", "Corn farm", "Rice farm", "Sheep farm", "Canola farm", "Vegetable farm", "Horse farm", "Mixed farm" },
    (Style.Plaza, "market") => new[] { "Market square", "Brick market", "Flower market" }, (Style.Plaza, _) => new[] { "Fountain square", "Pond square", "Garden square", "Shady grove", "Monument square", "Café square", "Quiet square" },
    (Style.Natural, "reserve") => new[] { "Old forest", "Meadow and ponds", "Pine wood" }, (Style.Natural, _) => new[] { "Lake park", "Play park", "Open lawns", "Flower park", "Woodland park" },
    (Style.Formal, _) => new[] { "Fountain garden", "Obelisk garden", "Statue garden" }, (Style.Sports, _) => new[] { "Sports centre", "Football ground", "Tennis club", "Basketball courts" },
    (Style.Parking, _) => new[] { "Palm car park", "Solar car park", "Open car park" }, (Style.Retail, _) => new[] { "Palm-lined park", "Café-front park", "Open-lot park", "Solar-roof park" },
    (Style.Marina, _) => new[] { "Mixed marina", "Yacht harbour", "Fishing harbour", "Motorboat marina" }, (Style.Riverside, _) => new[] { "Reed banks", "River promenade", "Fishing decks" },
    (Style.Beach, _) => new[] { "Family beach", "Quiet beach", "Beach club", "Volleyball beach" }, (Style.Depot, "timber") => new[] { "Sawmill", "Log yard", "Lumber yard" }, (Style.Depot, _) => new[] { "Container terminal", "Truck yard", "Mixed terminal" },
    (Style.Camp, _) => new[] { "Mixed campsite", "Tent field", "Caravan park", "Woodland camp" }, (Style.Golf, _) => new[] { "Parkland course", "Links course", "Pine course" }, (Style.Cemetery, _) => new[] { "Conifer avenue", "Lawn cemetery", "Memorial park" },
    (Style.Solar, _) => new[] { "Open solar rows", "Solar and sheep", "Solar with hedgerows" }, (Style.Wind, _) => new[] { "Open wind farm", "Wind and cattle", "Wind and sheep" }, _ => new string[0] };
  public static string LookName(Style st, string v, int seed) { var l = Looks(st, v); return l.Length == 0 ? "" : l[(seed & 0x7fffffff) % l.Length]; }
  string look = "", beast; bool Is(string word) => look.Contains(word);

  // ---- square
  // ---- lamps: wherever people walk or work after sunset, and nowhere else (no lamps in fields, on greens or in the wild)
  bool Lit(V p, float r) => o.props.Any(e => e.name is "Light_Normal" or "PC Floodlight" && V.Dist(e.p, p) < r);
  static bool Drive(string n) => n is "PC Track" or "PC Aisle" or "PC Bay" or "PC Bay road" or "PC Trolley bay" or "PC Entry" or "PC Tree pit" or "PC Green" or "PC Tee" || n.StartsWith("PC Rice") || n.StartsWith("PC Wheat") || n.StartsWith("PC Corn") || n.StartsWith("PC Canola") || n.StartsWith("PC Cabbage") || n.StartsWith("PC Vines") || n.StartsWith("PC Plough");
  bool Lamp(V p, float yaw, float apart, float gap = .35f) { if (Lit(p, apart) || o.gates.Any(g => V.Dist(g, p) < 3.2f)) return false; var me = new Prop { p = p, w = .5f, d = .5f }; if (o.props.Any(e => e.flat && Drive(e.name) && Hit(me, e, 0)) || o.trees.Any(t => V.Dist(t.p, p) < 1.15f)) return false; return Put("Light_Normal", p, yaw, gap); }
  bool LampNear(V p, float yaw, float apart) { if (Lamp(p, yaw, apart)) return true; for (int k = 0; k < 16; k++) if (Lamp(p + Dir(k * 45) * (k < 8 ? 1.2f : 2.4f), yaw, apart)) return true; return false; }
  void Lamps() {
    float y = Yaw(N); var (a, b, c, d) = Extent();
    switch (s.style) {
      case Style.Plaza: { float fu = U_(focal), fv = V_(focal); const float g = 13; for (int j = -(int)((fv - c) / g) - 1; fv + (j + .5f) * g < d; j++) for (int i = -(int)((fu - a) / g) - 1; fu + (i + .5f) * g < b; i++) { var p = L(fu + (i + .5f) * g, fv + (j + .5f) * g); if (EdgeAt(p) > .8f) LampNear(p, Face(p, focal), 9); } break; }
      case Style.Retail: foreach (var e in o.props.Where(e => e.name.StartsWith("PC Store") || e.name.StartsWith("PC Giant") || e.name == "PC Super").ToList()) { float u = U_(e.p), v = V_(e.p) - e.d / 2; foreach (float f in new[] { -.46f, 0, .46f }) LampNear(L(u + e.w * f, v - 5.6f), y, 9); LampNear(L(u, v + e.d + 2), y + 180, 9); } break;
      case Style.Cemetery: foreach (var q in o.paths.ToList()) { float ln = Length(q.pts); int side = 1; for (float t = 4; t < ln; t += 2.5f) { var (p, tan) = At(q, t); if (Lamp(p + tan.Perp * (side * (q.width / 2 + .7f)), Yaw(tan.Perp * -side), 15)) side = -side; } } break;
      case Style.Farm: case Style.Golf: case Style.Camp: case Style.Solar: case Style.Sports:
        foreach (var e in o.props.Where(e => e.name is "PC Barn" or "PC Farmhouse" or "PC Machine shed" or "PC Silos" or "PC Inverter" or "Gatehouse" or "OldCabin").ToList()) { var f = Dir(e.yaw); var r = new V(f.z, -f.x); foreach (var p in new[] { e.p + f * (e.d / 2 + 1.4f) + r * (e.w / 2 - .4f), e.p + f * (e.d / 2 + 1.4f) - r * (e.w / 2 - .4f), e.p - f * (e.d / 2 + 1.4f) }) if (LampNear(p, Face(e.p, p), 13)) break; }
        if (o.gates.Count > 0) foreach (int sd in new[] { -1, 1 }) if (Lamp(o.gates[0] + N * 2 + U * (sd * 4.4f), y, 11)) break; break;
    } }

  void Plaza() {
    var (a, b, c, d) = Extent(); float y = Yaw(N); var (fu, fv) = (U_(focal), V_(focal)); Gates(); if (o.error != null) return; bool market = s.variant == "market", pond = Is("Pond"), garden = Is("Garden"), grove = Is("grove"), monument = Is("Monument"), cafes = Is("Café"), quiet = Is("Quiet");
    if (!Terrace(pond ? (inradius > 15 ? 13 : 9) : market ? 6 : quiet ? 4 : Math.Clamp(inradius * .3f, 4, 8) + 1.6f)) return;
    int Cu(V p) => (int)MathF.Round((U_(p) - fu) / 4); int Cv(V p) => (int)MathF.Round((V_(p) - fv) / 4); V At4(int i, int j) => L(fu + i * 4, fv + j * 4);
    bool Walk(V p, float w = 2.2f) => o.gates.Any(g => V.Dist(Near(g, focal, p), p) < w); // the straight walk from every entrance stays free
    // lawns are whole 4 m cells left out of the paving
    var pondName = inradius > 15 ? "PC Pond" : "PC Pond small"; int pu = inradius > 15 ? 3 : 2, pv = inradius > 15 ? 2 : 1; if (pond && inradius < 9) pond = false;
    bool Lawn(int i, int j) { var q = At4(i, j); if (steps != null && (steps.Bridged(q, 2.2f) || steps.Bridged(q + steps.up * 2, 2.2f))) return false; if (EdgeAt(q) < (garden ? 6.5f : 4)) return false; if (pond) return Math.Abs(i) <= pu && Math.Abs(j) <= pv; if (garden) return i != 0 && j != 0 && !(Math.Abs(i) <= 1 && Math.Abs(j) <= 1) && i % 5 != 0 && j % 5 != 0 && !Walk(q, 3.4f); return false; }
    string Slab(V p) { int i = Cu(p), j = Cv(p); string main = grove || monument || Is("Brick") || cafes && s.seed % 2 == 0 ? "PC Brick" : "PC Paving"; if (quiet) return main; if (monument) return Math.Max(Math.Abs(i), Math.Abs(j)) % 3 == 2 ? "PC Band" : main; if (cafes) return (i % 3 + 3) % 3 == 1 ? "PC Band" : main; if (garden || pond) { for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) if (Lawn(i + x, j + z)) return "PC Band"; return main; } if (grove) return main; return ((i % 4) + 4) % 4 == 0 || ((j % 4) + 4) % 4 == 0 ? "PC Band" : main; }
    if (Cover(Slab, 4, 1, fu - 2 - 4 * MathF.Ceiling((fu - 2 - a) / 4), b, fv - 2 - 4 * MathF.Ceiling((fv - 2 - c) / 4), d, .02f, (p, _) => !Lawn(Cu(p), Cv(p))) <= 0) { o.error = "too small or too narrow"; return; }
    Fill(p => EdgeAt(p) > 1.5f ? Lawn(Cu(p), Cv(p)) ? Ground.Lawn : Ground.Gravel : Ground.None); plazaR = Math.Clamp(inradius * .3f, 4, 8);
    // the middle
    string mid = quiet ? null : pond ? pondName : monument ? inradius > 9 ? "PC Obelisk" : "StatueHorse" : cafes ? inradius > 13 ? Pick("PC Bandstand", "PC Clock tower") : "StatueHorse" : garden ? inradius > 13 ? "PC Bandstand" : "VenusBlendered" : grove ? "StatueHorse" : market ? Landmark() : inradius > 9 ? "PC Fountain" : "VenusBlendered"; if (mid is "PC Fountain" or "PC Bandstand") plazaR = MathF.Max(plazaR, 7);
    if (market) Market(y); else if (mid != null) Put(mid, focal, y + (pond ? 0 : 180), .3f); if (!pond && !garden && !quiet) Glasshouse(y);
    if (pond) { foreach (int su in new[] { -1, 1 }) foreach (int sv in new[] { -1, 1 }) { var q = At4(su * pu, sv * pv); if (!Tree(q, 1, 4)) Bush(q); } for (int side = 0; side < 4; side++) for (int k = -1; k <= 1; k++) { bool lng = side < 2; int sg = side % 2 == 0 ? 1 : -1; var q = lng ? L(fu + k * 6.4f, fv + sg * (pv * 4 + 3.4f)) : L(fu + sg * (pu * 4 + 3.4f), fv + k * 5.2f); Put("PC Bench", q, Yaw(lng ? N * -sg : U * -sg), .3f); } }
    else if (!quiet && !market) { int seats = plazaR > 5 ? 6 : 4; for (int i = 0; i < seats; i++) { var q = focal + Dir(y + 22.5f + i * 360f / seats) * (plazaR + .6f); if (!Walk(q)) Put("PC Bench", q, Face(q, focal)); } }
    if (garden) for (int i = -14; i <= 14; i++) for (int j = -14; j <= 14; j++) { if (!Lawn(i, j)) continue; var q = At4(i, j); int m = ((i * 7 + j * 3) % 5 + 5) % 5; bool rim = !Lawn(i + 1, j) || !Lawn(i - 1, j) || !Lawn(i, j + 1) || !Lawn(i, j - 1); if (rim) Put(m % 2 == 0 ? "Rosier_A" : "PurpleVase", q, y, .2f); else if (m < 3) Tree(q, m == 0 ? 1 : 8, 5); else Bush(q); }
    // the edge: terraces and tree pairs in one rhythm on the sides, everything looks inwards
    float back = inradius > 11 ? 3.6f : 2.6f; for (int k = 0; k < s.ring.Count; k++) { V p = s.ring[k], q = s.ring[(k + 1) % s.ring.Count], t = (q - p).Norm, m = t.Perp; float l = V.Dist(p, q); if (EdgeAt((p + q) * .5f + m * 2) < 0) m = m * -1; if (l < 12) continue; float yaw = Yaw(m); bool street = s.frontage.Contains(k);
      int cells = Math.Max(1, (int)((l - 6) / 10.5f)), mid0 = cells / 2, wide = cafes ? cells : Math.Max(1, cells / 4); if (cafes) mid0 = 0; float step = (l - 6) / cells; string set = Pick("RestoFancy_C", "RestoCheap_C", "GoogleTableA", "RestoFancy_A"); int terrace = rnd.Next(2);
      for (int i = 0; i < cells; i++) { var at = p + t * (3 + step * (i + .5f)) + m * back; if (Walk(at) || PathAt(at) < 1) continue; bool cafe = !quiet && !pond && inradius > 9 && (street || cafes) && i >= mid0 && i < mid0 + wide; if (cafe && (i + terrace) % (cafes ? 3 : 9) != 2 && Put(set, at, yaw, .5f)) continue; Tree(at, 8, 5); var bench = at + m * 2.3f; if ((quiet || (i + terrace) % 2 == 0) && !Walk(bench)) Put("PC Bench", bench, yaw); } }
    // big round planters with a seat edge, in the same places on every side of the middle
    if (!market && !pond && !quiet && !garden && inradius > 13 && Has("PC Planter")) { float pr = plazaR + 6.4f; foreach (int i in new[] { -1, 1 }) foreach (int j in new[] { -1, 1 }) { var q = L(fu + i * pr * .78f, fv + j * pr * .78f); if (EdgeAt(q) > 6 && !Walk(q, 4)) Put("PC Planter", q, y, .8f); } }
    // trees standing in the paving
    if (!market && !pond && !garden && !quiet && inradius > (grove ? 7 : 10)) { float g = grove ? 8 : 12, near = plazaR + (grove ? 3 : 8), rim = grove ? 7.5f : 11; int n = (int)(56 / g); for (int i = -n; i <= n; i++) for (int j = -n; j <= n; j++) { var q = L(fu + i * g, fv + j * g); if (V.Dist(q, focal) < near || EdgeAt(q) < rim || Walk(q) || !grove && (monument || cafes || Noise(q, 22, 27) < .42f)) continue; if (!Lay("PC Tree pit", q, y)) continue; if (!Tree(q, 8, 5, -9)) { o.props.RemoveAt(o.props.Count - 1); continue; } if ((i + j & 1) == 0) Put("PC Bench", q + (focal - q).Norm * 2.2f, Face(q, focal), .3f); } }
    if (cafes) for (int i = -6; i <= 6; i++) for (int j = -6; j <= 6; j++) { var q = L(fu + i * 9, fv + j * 9); if (V.Dist(q, focal) < plazaR + 4.5f || EdgeAt(q) < 9.5f || Walk(q, 3.6f) || Hash(i, j, 31) < .35f) continue; Put(Hash(i, j, 32) < .5f ? "GoogleTableA" : "RestoFancy_C", q, y + 90 * (i + j & 1), .6f); }
    if (quiet && inradius > 9) for (int sd = -1; sd <= 1; sd += 2) for (int i = -4; i <= 4; i++) { var q = L(fu + i * 5, fv + sd * 3); if (EdgeAt(q) > 7.5f && !Walk(q, 2.6f)) Put("PC Bench", q, Yaw(N * -sd), .3f); }
    if (inradius > 14 && !pond && !garden && !quiet) for (int i = 0; i < (monument ? 8 : 4); i++) { var q = focal + Dir(y + (monument ? 22.5f + 45 * i : 45 + 90 * i)) * (inradius * (monument ? .5f : .66f)); if (!Walk(q)) Put(i % 2 == 0 ? "CementBushRect" : "LongConcretePotUltra", q, y + 90 * (i % 2)); }
    foreach (var g in o.gates) { var t = (focal - g).Norm; foreach (int sd in new[] { -1, 1 }) { Put("Light_Normal", g + t * 2.5f + t.Perp * (3 * sd), Yaw(t)); Put("RoseVase", g + t * 5.5f + t.Perp * (3.6f * sd), Yaw(t)); } } if (!quiet) Put("VendingMachine_Ultra", o.gates[0] + (focal - o.gates[0]).Norm * 3.5f + (focal - o.gates[0]).Norm.Perp * 5, y); }

  // ---- park: which corners it has
  string[] ParkRooms() { string[] Rep(int n, params string[] l) => Enumerable.Range(0, n).Select(i => l[i % l.Length]).ToArray(); return look switch { "Lake park" => new[] { "meadow" }.Concat(Rep(40, "picnic", "pergola", "garden")).ToArray(), "Play park" => Rep(40, "play", "play", "picnic", "play", "garden"), "Open lawns" => new[] { "meadow" }.Concat(Rep(40, "picnic", "play")).ToArray(), "Flower park" => Rep(40, "garden", "garden", "pergola", "garden", "picnic"), "Woodland park" => Rep(4, "picnic", "pergola"), _ => new[] { "meadow" }.Concat(new[] { "play", "picnic", "garden", "pergola", "picnic", "garden" }.OrderBy(_ => rnd.Next())).ToArray() }; }
  float LeafMore => look switch { "Woodland park" => .2f, "Open lawns" => -.16f, "Flower park" => -.05f, "Old forest" => .12f, "Meadow and ponds" => -.14f, "Pine wood" => .06f, _ => 0 };

  // ---- farm: what grows or lives there
  string[] FarmPool() => look switch { "Wheat farm" => new[] { "PC Wheat" }, "Corn farm" => new[] { "PC Corn" }, "Rice farm" => new[] { "PC Rice" }, "Canola farm" => new[] { "PC Canola" }, "Vegetable farm" => new[] { "PC Cabbage" }, "Vineyard" => new[] { "PC Vines" }, "Fruit orchard" => new[] { "fruit" }, "Vines and fruit" => new[] { "PC Vines", "fruit" }, "Dairy and hay" => new[] { "paddock", "PC Wheat" }, "Mixed farm" => new[] { "PC Wheat", "paddock", "PC Corn", "PC Canola", "paddock", "PC Cabbage" }, _ => new[] { "paddock" } };
  void SetLook() { look = LookName(s.style, s.variant, s.seed); beast = Is("Sheep") || Is("sheep") ? "PC Sheep" : Is("Horse") ? "PC Horse" : Is("Dairy") || Is("Cattle") || Is("cattle") ? "PC Cow" : null; }
} }
