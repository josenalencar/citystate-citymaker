# places3.py -- cemetery, plaza landmarks, athletics and stadium, solar and wind, sheep and horses. Same rules: metres, Z up, front -Y, pivot at base centre.
PAL.update({'granite': (0.42, 0.42, 0.43), 'marble': (0.84, 0.83, 0.80), 'sandst': (0.72, 0.64, 0.50), 'copper': (0.32, 0.52, 0.44), 'gold_': (0.80, 0.62, 0.20), 'lane': (0.60, 0.25, 0.16), 'wool': (0.88, 0.85, 0.78), 'face': (0.16, 0.14, 0.13), 'bay': (0.36, 0.20, 0.12), 'mane': (0.10, 0.08, 0.07), 'seatb': (0.12, 0.28, 0.52), 'seatr': (0.62, 0.14, 0.10), 'lampw': (0.92, 0.92, 0.88), 'cellb': (0.06, 0.11, 0.24)})
REG.update({'blocks': (2064, 5644, 3060, 6130, 0), 'marb': (5134, 4300, 6130, 5090, 0), 'verdi': (12, 30, 1010, 640, 0), 'clad': (7176, 1034, 7670, 1530, 0), 'corrw': (14, 1040, 1010, 1980, 0), 'conc': (1034, 5130, 2040, 5620, 0), 'cells': (6152, 1034, 7160, 1530, 0), 'ironf': (2060, 7176, 3060, 8184, 0), 'ashlar': (3084, 5132, 4084, 6132, 0)})
TEXMAP.update({'marble': ('marb', 2.4), 'granite': ('conc', 2.0), 'sandst': ('blocks', 3.0), 'copper': ('verdi', 2.6), 'concrete': ('conc', 3.0), 'roofw': ('corrw', 4.0), 'cladw': ('clad', 4.0), 'tower': ('blocks', 3.0), 'wallp': ('lightstone', 4.0)}); PAL.update({'roofw': (.8, .8, .8), 'wallp': (.8, .77, .68), 'cladw': (.7, .72, .74), 'tower': (.7, .66, .58)})
for c_, x_, y_ in (('bay', 3620, 4404), ('wool', 4668, 5212), ('face', 4684, 2740), ('mane', 2516, 2228)): pin(c_, x_, y_)
class M(M):   # everything from here on keeps its texture scale
    split = True
def lathe(m, c, prof, x=0, y=0, z=0, seg=32):   # turned shape from (radius, height) points; c is one colour or one per band
    rings = [[m.bm.verts.new((x + r_ * math.cos(2 * math.pi * k / seg), y + r_ * math.sin(2 * math.pi * k / seg), z + h)) for k in range(seg)] if r_ > 1e-4 else [m.bm.verts.new((x, y, z + h))] for r_, h in prof]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        mi_ = m.mi(c if isinstance(c, str) else c[min(i, len(c) - 1)]); flat = abs(prof[i][1] - prof[i + 1][1]) < .01 or abs(prof[i][0] - prof[i + 1][0]) < .01
        for k in range(seg):
            k2 = (k + 1) % seg; vs = [a[0], b[k2], b[k]] if len(a) == 1 else [a[k], a[k2], b[0]] if len(b) == 1 else [a[k], a[k2], b[k2], b[k]]
            if len(a) == 1 and len(b) == 1: continue
            f = m.bm.faces.new(vs); f.material_index = mi_; f.smooth = not flat
    if len(rings[0]) > 1: m.bm.faces.new(list(reversed(rings[0]))).material_index = m.mi(c if isinstance(c, str) else c[0])
def slab(m, c, pts, y0, y1):   # outline in x,z pulled along y
    a = [m.bm.verts.new((x, y0, z)) for x, z in pts]; b = [m.bm.verts.new((x, y1, z)) for x, z in pts]; i = m.mi(c); m.bm.faces.new(a).material_index = i; m.bm.faces.new(list(reversed(b))).material_index = i
    for k in range(len(pts)): f = m.bm.faces.new([a[k], b[k], b[(k + 1) % len(pts)], a[(k + 1) % len(pts)]]); f.material_index = i
def arch(w, h, n=14): return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(math.pi * k / n), h - w / 2 + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
def gable(m, c, w, d, z, h, over=.35, t=.16):   # pitched roof, ridge along y
    for s_ in (-1, 1):
        a = math.atan2(h, w / 2); L_ = math.hypot(w / 2, h) + over; vs = bmesh.ops.create_cube(m.bm, size=1.0)['verts']
        bmesh.ops.transform(m.bm, matrix=Matrix.Translation((0, 0, z + h)) @ Matrix.Rotation(s_ * a, 4, 'Y') @ Matrix.Translation((s_ * L_ / 2, 0, t / 2)) @ Matrix.Diagonal((L_, d + 2 * over, t, 1)), verts=vs); i = m.mi(c)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = i
# ---- cemetery
def graveplot(m, x, y, kind, col, seed):
    rnd = random.Random(seed); m.box('turf', (x, y - .95, .03), (.95, 1.9, .06))
    if kind == 0: slab(m, col, [(x + a, .12 + b) for a, b in arch(.72, 1.02)], y - .09, y + .09); m.box(col, (x, y, .07), (.95, .36, .14))
    elif kind == 1: m.box(col, (x, y, .09), (.95, .4, .18)); m.box(col, (x, y, .58), (.78, .16, .82)); m.box(col, (x, y, 1.02), (.88, .22, .07))
    elif kind == 2: m.box('granite', (x, y, .14), (.8, .6, .28)); m.box('granite', (x, y, .36), (.56, .42, .16)); m.box(col, (x, y, 1.05), (.16, .14, 1.25)); m.box(col, (x, y, 1.28), (.72, .13, .16))
    else: m.box(col, (x, y - .95, .13), (.92, 1.95, .2)); m.box(col, (x, y, .55), (.86, .14, .75))
    if rnd.random() < .6: plants(m, x, y - .42, .5, .3, .1, seed, 4, (rnd.choice(('roses', 'whitefl', 'yellowfl', 'pinkfl')),), True, (.2, .32))
def graves(name, seed, n=4):
    m = M(); rnd = random.Random(seed)
    for k in range(n): graveplot(m, -2.25 + 1.5 * k, .8, rnd.choice((0, 0, 1, 1, 2, 3)), rnd.choice(('granite', 'marble', 'stone', 'marble')), seed * 10 + k)
    m.save(name)
graves('PC Graves', 1); graves('PC Graves 2', 2); graves('PC Graves 3', 5)
m = M()   # family mausoleum
m.box('stone', (0, 0, .2), (4.4, 5.2, .4)); m.box('stone', (0, .2, .5), (4.0, 4.6, .2)); m.box('sandst', (0, .55, 2.0), (3.4, 3.5, 2.9))
for x in (-1.45, -.62, .62, 1.45): lathe(m, 'marble', [(.24, 0), (.24, .1), (.17, .16), (.15, 2.5), (.22, 2.62), (.24, 2.72)], x, -1.62, .6, 20)
m.box('marble', (0, .1, 3.5), (3.9, 4.5, .28)); slab(m, 'marble', [(-1.85, 3.64), (1.85, 3.64), (0, 4.5)], -2.05, 2.2); gable(m, 'copper', 3.8, 4.5, 3.66, .9, .14, .09); m.box('copper', (0, -1.22, 1.7), (1.0, .08, 2.1)); [m.box('gold_', (x, -1.27, 1.7), (.04, .03, 1.9)) for x in (-.05, .05)]; m.save('PC Mausoleum')
m = M()   # chapel with a bell tower
m.box('stone', (0, 1.2, .2), (7.6, 12.6, .4)); m.box('wallp', (0, 1.6, 2.6), (6.6, 11, 4.6)); gable(m, 'roof', 6.6, 11, 4.9, 3.0); _b = len(m.bm.verts)
for y0 in (-3.88, 7.08): slab(m, 'wallp', [(-3.3, 4.88), (3.3, 4.88), (0, 7.86)], y0, y0 + .06)
m.box('wallp', (0, -4.6, 4.6), (2.9, 2.9, 8.8)); m.box('stone', (0, -4.6, 6.6), (3.1, 3.1, .22)); m.box('stone', (0, -4.6, 9.05), (3.3, 3.3, .26)); lathe(m, 'roof', [(2.25, 0), (1.9, .25), (.85, 2.4), (0, 4.2)], 0, -4.6, 9.18, 4 * 6); tube(m, 'gold_', (0, -4.6, 13.2), (0, -4.6, 14.6), .05, 8); m.box('gold_', (0, -4.6, 14.1), (.75, .08, .1))
slab(m, 'wood', [(a, .4 + b) for a, b in arch(1.5, 2.9)], -6.12, -6.04); slab(m, 'stone', [(a, .4 + b) for a, b in arch(1.9, 3.15)], -6.08, -6.0)
for r_ in ((0, -6.07), (0, -3.13)): slab(m, 'pane', [(r_[0] + a, 7.0 + b) for a, b in arch(.9, 1.7)], r_[1] - .02, r_[1] + .02)
for y in (-1.6, .9, 3.4, 5.9):
    for s_ in (-1, 1):
        m.box('pane', (s_ * 3.31, y, 2.9), (.05, .95, 2.4)); m.box('stone', (s_ * 3.34, y, 1.62), (.12, 1.2, .14)); m.box('stone', (s_ * 3.34, y, 4.16), (.12, 1.2, .14)); m.box('stone', (s_ * 3.45, y + 1.25, 1.9), (.5, .45, 3.6))
m.save('PC Chapel')
m = M()   # cemetery gate: piers, iron leaves standing open
for s_ in (-1, 1):
    m.box('stone', (s_ * 2.5, 0, 1.4), (.8, .8, 2.8)); m.box('marble', (s_ * 2.5, 0, 2.88), (1.0, 1.0, .18)); lathe(m, 'marble', [(.12, 0), (.32, .22), (.34, .4), (.2, .66), (0, .75)], s_ * 2.5, 0, 2.97, 24)
    card(m, 'ironf', (s_ * 2.02, 1.12, .12), (0, 1.02, 0), (0, 0, 2.3))
m.save('PC Cemetery gate')
# ---- plaza landmarks
PAL['basin'] = (.13, .34, .40)
m = M(); lathe(m, ['stone', 'marble', 'marble', 'marble'], [(5.0, 0), (5.0, .55), (5.08, .62), (4.6, .62), (4.6, .3)], seg=56); lathe(m, 'basin', [(4.6, .46), (0, .46)], seg=40)   # great fountain
lathe(m, 'marble', [(1.1, .3), (1.0, .7), (.55, 1.0), (.42, 1.7), (.7, 1.95), (2.2, 2.25), (2.35, 2.45), (2.15, 2.42)]); lathe(m, 'basin', [(2.15, 2.4), (0, 2.4)]); lathe(m, 'marble', [(.45, 2.3), (.3, 2.6), (.26, 3.3), (.45, 3.45), (1.15, 3.65), (1.22, 3.8), (1.08, 3.78)]); lathe(m, 'basin', [(1.08, 3.76), (0, 3.76)]); lathe(m, 'marble', [(.2, 3.7), (.3, 4.0), (.16, 4.35), (.26, 4.6), (0, 4.95)], seg=20)
for k in range(16):   # falling water
    a = 2 * math.pi * k / 16; c_, s_ = math.cos(a), math.sin(a); pts = [(2.3 + .5 * t, 2.42 - 1.95 * t * t) for t in (0, .35, .7, 1)]; [tube(m, 'wrap', (p[0] * c_, p[0] * s_, p[1]), (q[0] * c_, q[0] * s_, q[1]), .035, 5) for p, q in zip(pts, pts[1:])]
for k in range(8): a = 2 * math.pi * k / 8 + .2; lathe(m, 'marble', [(.3, 0), (.3, .5), (.36, .58), (.2, .66), (.28, .95), (.34, 1.0)], 5.0 * math.cos(a) * .97, 5.0 * math.sin(a) * .97, .1, 14)
m.save('PC Fountain')
m = M()   # clock tower
m.box('stone', (0, 0, .25), (5.2, 5.2, .5)); m.box('stone', (0, 0, .65), (4.4, 4.4, .3)); m.box('tower', (0, 0, 7.2), (3.2, 3.2, 13)); m.box('stone', (0, 0, 2.1), (3.6, 3.6, 2.7)); m.box('stone', (0, 0, 3.55), (3.8, 3.8, .25)); m.box('stone', (0, 0, 10.4), (3.6, 3.6, .3)); m.box('tower', (0, 0, 12.4), (3.4, 3.4, 3.8)); m.box('stone', (0, 0, 14.4), (4.1, 4.1, .35))
for k in range(4):
    a = k * math.pi / 2; T = Matrix.Rotation(a, 4, 'Z'); P_ = lambda x, y, z: tuple(T @ Vector((x, y, z)))
    m.cyl('gold_', P_(0, -1.74, 12.4), 1.28, .1, 'Y' if k % 2 == 0 else 'X', 40); m.cyl('lampw', P_(0, -1.8, 12.4), 1.14, .08, 'Y' if k % 2 == 0 else 'X', 40)
    for q in range(12): b = q * math.pi / 6; m.box('dark', P_(math.sin(b) * .95, -1.86, 12.4 + math.cos(b) * .95), (.08, .08, .16) if q % 3 else (.12, .12, .24), a)
    tube(m, 'dark', P_(0, -1.88, 12.4), P_(.36, -1.88, 12.85), .045, 6); tube(m, 'dark', P_(0, -1.88, 12.4), P_(-.2, -1.88, 13.22), .03, 6)
    for z in (5.2, 7.9): m.box('pane', P_(0, -1.61, z), (.7, .05, 1.6) if k % 2 == 0 else (.05, .7, 1.6)); m.box('stone', P_(0, -1.64, z - .9), (1.0, .14, .14) if k % 2 == 0 else (.14, 1.0, .14))
    for s_ in (-1, 1): m.box('stone', P_(s_ * 1.5, -1.5, 7.0), (.4, .4, 6.6))
    lathe(m, 'stone', [(.2, 0), (.24, .5), (.1, .9), (0, 1.1)], *P_(1.85, -1.85, 0)[:2], 14.55, 12)
m.box('wood', (0, -1.82, 1.75), (1.2, .08, 2.0)); lathe(m, 'copper', [(2.5, 0), (2.2, .3), (1.5, 1.6), (1.15, 2.3), (1.1, 2.9), (1.25, 3.0), (.5, 4.3), (.1, 5.4), (0, 5.5)], 0, 0, 14.57, 24); tube(m, 'gold_', (0, 0, 20), (0, 0, 21.4), .05, 8); m.save('PC Clock tower')
m = M(); lathe(m, ['stone', 'stone', 'plank'], [(4.3, 0), (4.3, .9), (4.4, 1.0), (0, 1.0)], seg=8)   # bandstand
for k in range(8):
    a = 2 * math.pi * k / 8; b = a + math.pi / 4; x, y = 3.9 * math.cos(a), 3.9 * math.sin(a); u, v = 3.9 * math.cos(b), 3.9 * math.sin(b); lathe(m, 'white', [(.16, 0), (.16, .2), (.08, .3), (.07, 2.7), (.18, 3.0)], x, y, 1.0, 14); tube(m, 'white', (x, y, 4.0), (u, v, 4.0), .1, 8)
    if k != 5:
        for z in (1.25, 1.95): tube(m, 'white', (x, y, z), (u, v, z), .035, 6)
        for q in range(1, 9): t = q / 9; tube(m, 'white', (x + (u - x) * t, y + (v - y) * t, 1.25), (x + (u - x) * t, y + (v - y) * t, 1.95), .018, 5)
lathe(m, 'copper', [(4.7, 0), (4.6, .12), (3.2, 1.0), (1.5, 1.7), (1.1, 2.0), (1.1, 2.5), (.5, 3.1), (0, 3.7)], 0, 0, 4.05, 24)
for k in range(5): m.box('stone', (0, -4.35 - .3 * k, .9 - .18 * k - .09), (2.2, .34, .18 + 0))
m.save('PC Bandstand')
m = M(); m.box('stone', (0, 0, .2), (4.4, 4.4, .4)); m.box('stone', (0, 0, .6), (3.4, 3.4, .4)); m.box('granite', (0, 0, 1.7), (2.0, 2.0, 1.8)); m.box('granite', (0, 0, 2.7), (2.3, 2.3, .2)); lathe(m, 'sandst', [(1.13, 0), (.78, 10.2), (0, 11.5)], 0, 0, 2.8, 4); [m.box('gold_', (x, y, 1.75), (.9 if y else .04, .04 if y else .9, .9)) for x, y in ((0, 1.01), (0, -1.01), (1.01, 0), (-1.01, 0))]; m.save('PC Obelisk')
m = M()   # glasshouse: palm house with a dome between two wings
m.box('stone', (0, 0, .3), (19, 7.4, .6))
def glazed(rad, cx, x0, x1, base):
    n = 12
    for k in range(n):
        a, b = math.pi * k / n, math.pi * (k + 1) / n; ya, za, yb, zb = rad * math.cos(a), base + rad * math.sin(a), rad * math.cos(b), base + rad * math.sin(b); quad(m, 'pane', [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)])
    for i in range(int((x1 - x0) / 1.1) + 1):
        x = x0 + (x1 - x0) * i / int((x1 - x0) / 1.1); [tube(m, 'white', (x, rad * math.cos(math.pi * k / n), base + rad * math.sin(math.pi * k / n)), (x, rad * math.cos(math.pi * (k + 1) / n), base + rad * math.sin(math.pi * (k + 1) / n)), .05, 5) for k in range(n)]
    for k in (0, 3, 6, 9, 12): tube(m, 'white', (x0, rad * math.cos(math.pi * k / n), base + rad * math.sin(math.pi * k / n)), (x1, rad * math.cos(math.pi * k / n), base + rad * math.sin(math.pi * k / n)), .05, 5)
    for x in (x0, x1): slab_ = [m.bm.verts.new((x, rad * math.cos(math.pi * k / n), base + rad * math.sin(math.pi * k / n))) for k in range(n + 1)]; m.bm.faces.new(slab_).material_index = m.mi('pane'); [tube(m, 'white', (x, y_, base), (x, y_, base + math.sqrt(max(0, rad * rad - y_ * y_))), .05, 5) for y_ in (-2, -1, 0, 1, 2)]; tube(m, 'white', (x, -rad, base), (x, rad, base), .07, 5); tube(m, 'white', (x, -rad * .85, base + rad * .5), (x, rad * .85, base + rad * .5), .05, 5)
for x0, x1 in ((-9, -3), (3, 9)): m.box('stone', ((x0 + x1) / 2, 0, .9), (6, 6, .7)); m.box('pane', ((x0 + x1) / 2, 0, 1.9), (5.9, 5.9, 1.4)); glazed(2.95, 0, x0, x1, 2.6)
lathe(m, ['stone', 'pane', 'white', 'pane', 'pane', 'pane', 'white', 'pane'], [(3.7, .6), (3.7, 1.3), (3.6, 4.2), (3.75, 4.4), (3.5, 5.3), (2.8, 6.5), (1.5, 7.5), (1.0, 7.7), (.9, 8.4), (0, 9.2)], seg=24)
for k in range(24): a = 2 * math.pi * k / 24; pts = [(3.62, 1.3), (3.62, 4.3), (3.53, 5.3), (2.83, 6.5), (1.52, 7.52)]; [tube(m, 'white', (p[0] * math.cos(a), p[0] * math.sin(a), p[1]), (q[0] * math.cos(a), q[0] * math.sin(a), q[1]), .045, 5) for p, q in zip(pts, pts[1:])]
m.box('white', (0, -3.7, 1.9), (2.0, .5, 2.7)); m.box('pane', (0, -3.97, 1.8), (1.6, .05, 2.4)); m.save('PC Glasshouse')
# ---- athletics and stadium
def oval(m, c, L_, r0, r1, z, seg=36, ns=14):   # band between two stadium-shaped curves: straights of length L_, bends of radius r0..r1; c may be a function of the bay number
    def ring(r_):
        o = []
        for s_ in (1, -1): o += [(s_ * (L_ / 2 + r_ * math.sin(math.pi * k / seg)), -s_ * r_ * math.cos(math.pi * k / seg)) for k in range(seg + 1)] + [(s_ * (L_ / 2 - L_ * k / ns), s_ * r_) for k in range(1, ns)]
        return o
    z0, z1 = (z if isinstance(z, tuple) else (z, z)); a, b = [m.bm.verts.new((x, y, z0)) for x, y in ring(r0)], [m.bm.verts.new((x, y, z1)) for x, y in ring(r1)]
    for k in range(len(a)): f = m.bm.faces.new([a[k], b[k], b[(k + 1) % len(a)], a[(k + 1) % len(a)]]); f.material_index = m.mi(c if isinstance(c, str) else c(k))
def field(m, L_, w): [m.box('pitch2' if i % 2 else 'pitch', (-L_ / 2 + L_ / 12 * (i + .5), 0, -.19), (L_ / 12, w, .5)) for i in range(12)]
def markings(m, X, Y): rect_line(m, -X, -Y, X, Y); m.box('line', (0, 0, .07), (.12, 2 * Y, .01)); ring_line(m, 0, 0, 5); [rect_line(m, s_ * X, -Y * .55, s_ * (X - 9), Y * .55) for s_ in (-1, 1)]; [rect_line(m, s_ * X, -Y * .28, s_ * (X - 3.5), Y * .28) for s_ in (-1, 1)]
m = M(); LS, RI = 46, 19; oval(m, 'pitch', LS, 0.01, RI, .05); field(m, LS + 8, 2 * RI - 5); markings(m, 26, 15.5); oval(m, 'lane', LS, RI, RI + 7.4, .07); [oval(m, 'line', LS, RI + 1.22 * k - .035, RI + 1.22 * k + .035, .085) for k in range(7)]; oval(m, 'kerb', LS, RI + 7.4, RI + 7.8, (.09, .02))   # six-lane track, football pitch inside
m.box('line', (18, -RI - 3.7, .09), (.12, 7.3, .01)); [m.box('line', (18 - 2.4 * k, -RI - .6 - 1.22 * k, .09), (.08, 1.15, .01)) for k in range(6)]; m.box('sand_' if 'sand_' in PAL else 'straw_' if 'straw_' in PAL else 'sandst', (-30, 0, .08), (3, 8, .05)); m.save('PC Athletics')
m = M(); m.box('courtblue', (0, 0, -.19), (17, 34, .5)); m.box('courtred', (0, 0, .062), (11, 23.8, .01)); rect_line(m, -5.48, -11.88, 5.48, 11.88, .074); rect_line(m, -4.1, -11.88, 4.1, 11.88, .074); rect_line(m, -4.1, -6.4, 4.1, 6.4, .076); m.box('line', (0, 0, .076), (.08, 12.8, .01))   # tennis
[tube(m, 'dark', (x, 0, 0), (x, 0, 1.1), .05, 8) for x in (-6.2, 6.2)]; m.box('line', (0, 0, .98), (12.4, .05, .08)); [tube(m, 'dark', (-6.2 + .31 * k, 0, .1), (-6.2 + .31 * k, 0, .95), .006, 3) for k in range(41)]; [tube(m, 'dark', (-6.2, 0, .2 + .15 * k), (6.2, 0, .2 + .15 * k), .006, 3) for k in range(6)]; m.save('PC Tennis')
m = M(); lathe(m, 'steel', [(.5, 0), (.42, .3), (.3, .4), (.17, 21)], seg=16); m.box('steel', (0, -.1, 21.6), (4.2, .16, .12)); m.box('steel', (0, -.1, 23.2), (4.2, .16, .12))   # floodlight mast
for r_ in range(3):
    for k in range(5): x, z = -1.7 + .85 * k, 21.4 + .85 * r_; m.box('dark', (x, -.3, z), (.66, .3, .62), 0, R(-22)); m.box('lampw', (x, -.47, z - .06), (.58, .05, .54), 0, R(-22))
[m.box('steel', (x, 0, 22.3), (.1, .12, 2.6)) for x in (-1.3, 0, 1.3)]; m.save('PC Floodlight')
m = M()   # grandstand with a cantilever roof
for k in range(9): m.box('concrete', (0, -3.6 + .85 * k, (.7 + .46 * k) / 2), (24, .86, .7 + .46 * k)); [m.box('seatb' if (q // 6) % 2 else 'seatr', (-11.6 + .6 * q, -3.55 + .85 * k, .95 + .46 * k), (.46, .42, .42)) for q in range(39) if q not in (12, 26)]
for x in (-11.5, -5.75, 0, 5.75, 11.5): tube(m, 'steel', (x, 4.2, 0), (x, 4.2, 9.2), .16, 12); tube(m, 'steel', (x, 4.2, 9.2), (x, -4.6, 8.0), .13, 10); tube(m, 'steel', (x, 4.2, 6.2), (x, -.4, 8.4), .08, 8)
m.box('roofw', (0, -.2, 8.85), (24.8, 9.8, .16), 0, R(7.8)); m.box('sheet', (0, 4.35, 5.0), (24, .1, 8.4)); m.box('seatb', (0, -5.05, 8.12), (24.8, .12, .5)); m.save('PC Grandstand')
def stadium(far):   # 124 x 92 m bowl: pitch, two tiers all the way round, roof ring, four light towers
    m = M(); LS, R0 = 40, 26; sg = 14 if far else 40; oval(m, 'pitch', LS, .01, R0 + 1, -.02, sg); field(m, 84, 48) if not far else m.box('pitch', (0, 0, -.19), (84, 48, .5)); markings(m, 40, 22.5)
    def tier(r0, z0, rows, dr, dz, step):
        r_, z = r0, z0
        for k in range(0, rows, step): c = (lambda q: 'seatb') if far else (lambda q: 'concrete' if q % 6 == 0 else 'seatr' if (q // 6) % 3 == 1 else 'seatb'); oval(m, 'concrete', LS, r_, r_, (z, z + dz * step), sg); oval(m, c, LS, r_, r_ + dr * step, z + dz * step, sg); r_ += dr * step; z += dz * step
        return r_, z
    st = 6 if far else 1; oval(m, 'concrete', LS, R0 + 1, R0 + 3, .04, sg); oval(m, 'white', LS, R0 + 3, R0 + 3, (0, 1.2), sg); r1, z1 = tier(R0 + 3, 1.2, 12, .62, .34, st); oval(m, 'white', LS, r1, r1, (z1, z1 + 2.2), sg); r2, z2 = tier(r1, z1 + 2.2, 12, .62, .46, st); OUT_ = r2 + 1.2
    oval(m, 'concrete', LS, r2, OUT_, z2, sg); oval(m, 'cladw', LS, OUT_, OUT_ + .9, (z2 + 4.2, 6.5), sg); oval(m, 'pane', LS, OUT_ + .9, OUT_ + .5, (6.5, 1.0), sg); oval(m, 'concrete', LS, OUT_ + .5, OUT_ + .7, (1.0, 0), sg)
    oval(m, 'roofw', LS, R0 + 7, OUT_ + 1, (z2 + 6.4, z2 + 4.2), sg); [tube(m, 'steel', (sx * LS * q / 6, sy * (R0 + 7), z2 + 6.5), (sx * LS * q / 6, sy * (OUT_ + 1), z2 + 4.35), .16, 6) for sx in (-1, 1) for sy in (-1, 1) for q in (0, 1, 2, 3)] if not far else 0; oval(m, 'steel', LS, OUT_ + 1, R0 + 7, (z2 + 3.8, z2 + 6.0), sg); oval(m, 'white', LS, R0 + 7, R0 + 7, (z2 + 6.0, z2 + 6.4), sg)
    if not far:
        for k in range(44):
            t = k / 44 * (2 * LS + 2 * math.pi); 
            a = 2 * math.pi * k / 44; c_, s_ = math.cos(a), math.sin(a); x = math.copysign(LS / 2, c_) + (OUT_ + 1.3) * c_; y = (OUT_ + 1.3) * s_; tube(m, 'white', (x, y, 0), (x - c_ * .4, y - s_ * .4, z2 + 4.4), .28, 10)
        for q in range(1, 6): x = -LS / 2 + LS * q / 6; [tube(m, 'white', (x, s_ * (OUT_ + 1.3), 0), (x, s_ * (OUT_ + .9), z2 + 4.4), .28, 10) for s_ in (-1, 1)]
        for x, y in ((-24, -3), (-8, -3), (8, -3), (24, -3)): m.box('signgreen' if 'signgreen' in PAL else 'teal', (x * .6, -OUT_ - 1.1, 3.6), (6, .3, 1.4)); m.box('dark', (x * .6, -OUT_ - .9, 1.5), (4.4, .4, 2.8))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (LS / 2 + (OUT_ + 2) * .74), sy * (OUT_ + 2) * .74; tube(m, 'steel', (x, y, 0), (x, y, 33), .45, 14); m.box('dark', (x, y, 34.5), (5.5, .5, 3.6), -sx * sy * math.pi / 4); m.box('lampw', (x - sx * .25, y - sy * .25, 34.5), (5.2, .3, 3.3), -sx * sy * math.pi / 4)
    for s_ in (-1, 1): [tube(m, 'white', (s_ * 40, y, 0), (s_ * 40, y, 2.4), .07, 8) for y in (-3.6, 3.6)]; tube(m, 'white', (s_ * 40, -3.6, 2.4), (s_ * 40, 3.6, 2.4), .07, 8)
    m.save('PC Stadium' + (' far' if far else '')); print('STADIUM radius', OUT_ + 1.6, 'size', LS + 2 * OUT_ + 3.2, 2 * OUT_ + 3.2)
stadium(False); stadium(True)
# ---- solar and wind
m = M()   # one table of panels, tilted to the south
for x in (-3.4, 0, 3.4): tube(m, 'steel', (x, -1.1, 0), (x, -1.1, .85), .06, 8); tube(m, 'steel', (x, 1.1, 0), (x, 1.1, 2.15), .06, 8); tube(m, 'steel', (x, -1.7, .5), (x, 1.7, 2.5), .05, 8)
sl = math.atan2(2.0, 3.4); m.box('steel', (0, 0, 1.55), (8.9, 3.95, .05), 0, sl)
for r_ in range(2):
    for k in range(4):
        d0, d1 = -1.96 + 1.98 * r_, -.02 + 1.98 * r_; x0, x1 = -4.4 + 2.2 * k + .03, -4.4 + 2.2 * (k + 1) - .03; P4 = [(x0, d0), (x1, d0), (x1, d1), (x0, d1)]; up, dn = [[m.bm.verts.new((x, d * math.cos(sl), z_ + d * math.sin(sl))) for x, d in P4] for z_ in (1.62, 1.58)]; f = m.bm.faces.new(up); q_ = [m.bm.faces.new(dn[::-1])] + [m.bm.faces.new((dn[i_], dn[(i_ + 1) % 4], up[(i_ + 1) % 4], up[i_])) for i_ in range(4)]
        for e_ in q_: e_.material_index = m.mi('steel')
        f.material_index = m.mi('tex'); uvl = m.bm.loops.layers.uv.get('UVMap') or m.bm.loops.layers.uv.new('UVMap')
        for l, st in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvl].uv = reg_uv('cells', *st)
m.save('PC Solar')
# solar roof over two parking bays: steel T frame at the back, panels tilted a little, open to the lane
m = M(); sl = .09
for x in (-1.3, 1.3):
    m.box('concrete', (x, -1.9, .2), (.45, .45, .5)); m.box('steel', (x, -1.9, 1.45), (.18, .22, 2.6)); tube(m, 'steel', (x, -1.8, 1.7), (x, .3, 2.72), .05, 8); m.box('steel', (x, 0, 2.72), (.14, 5, .16), 0, sl)
for y_ in (-2.2, -.75, .75, 2.2): m.box('steel', (0, y_, 2.84 + y_ * sl), (5.2, .08, .09))
for c_ in range(3):
    for r_ in range(3):
        x0, x1 = -2.6 + 1.7333 * c_ + .02, -2.6 + 1.7333 * (c_ + 1) - .02; d0, d1 = -2.5 + 1.6667 * r_ + .02, -2.5 + 1.6667 * (r_ + 1) - .02; P4 = [(x0, d0), (x1, d0), (x1, d1), (x0, d1)]
        up, dn = [[m.bm.verts.new((x, d, z_ + d * sl)) for x, d in P4] for z_ in (2.94, 2.89)]; f = m.bm.faces.new(up); q_ = [m.bm.faces.new(dn[::-1])] + [m.bm.faces.new((dn[i_], dn[(i_ + 1) % 4], up[(i_ + 1) % 4], up[i_])) for i_ in range(4)]
        for e_ in q_: e_.material_index = m.mi('steel')
        f.material_index = m.mi('tex'); uvl = m.bm.loops.layers.uv.get('UVMap') or m.bm.loops.layers.uv.new('UVMap')
        for l, st in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvl].uv = reg_uv('cells', *st)
m.save('PC Carport')
m = M(); m.box('concrete', (0, 0, .12), (4.6, 3.2, .24)); m.box('white', (0, 0, 1.45), (4, 2.5, 2.4)); m.box('dark', (0, 0, 2.7), (4.2, 2.7, .12)); [m.box('steel', (x, -1.27, 1.35), (.9, .05, 1.9)) for x in (-1.2, 0)]; [m.box('dark', (1.2, -1.27, .8 + .16 * k), (1.0, .05, .07)) for k in range(9)]; m.box('sun', (-1.2, -1.31, 1.7), (.3, .02, .3)); m.save('PC Inverter')
m = M(); lathe(m, 'concrete', [(3.6, 0), (3.6, .25), (3.2, .4), (0, .4)], seg=36); lathe(m, 'hull', [(2.1, 0), (2.05, .3), (1.75, 12), (1.45, 34), (1.1, 58), (1.15, 58.3)], 0, 0, .4, 28); m.box('steel', (0, -2.06, 1.9), (.95, .12, 2.1)); lathe(m, 'hull', [(1.3, 0), (1.3, .5)], 0, 0, 58.6, 24)   # turbine tower, hub at 60.5 m
loft(m, 'hull', [[(math.cos(2 * math.pi * k / 16) * w * .5, y, 60.5 + math.sin(2 * math.pi * k / 16) * h * .5) for k in range(17)] for y, w, h in ((-2.6, 2.0, 2.2), (-1.5, 2.6, 2.8), (3.5, 2.7, 2.9), (6.2, 2.0, 2.2), (6.6, 1.2, 1.4))], False); m.box('dark', (0, 5.2, 62.2), (.5, .5, .7)); m.save('PC Turbine')
m = M()   # rotor, pivot at the hub so the mod can spin it
vs = [[m.bm.verts.new((r_ * math.cos(2 * math.pi * k / 24), y, r_ * math.sin(2 * math.pi * k / 24))) for k in range(24)] for y, r_ in ((.9, 1.15), (0, 1.25), (-.9, 1.0), (-1.5, .55), (-1.75, .12))]
for a, b in zip(vs, vs[1:]):
    for k in range(24): f = m.bm.faces.new([a[k], a[(k + 1) % 24], b[(k + 1) % 24], b[k]]); f.material_index = m.mi('hull'); f.smooth = True
m.bm.faces.new(vs[0]).material_index = m.mi('hull'); m.bm.faces.new(vs[-1]).material_index = m.mi('hull')
for q in range(3):
    T = Matrix.Rotation(q * 2 * math.pi / 3, 4, 'Y'); secs = []
    for z, chord, th, tw in ((.6, 1.0, .95, 20), (2.6, 1.3, .8, 20), (5.5, 2.5, .5, 15), (10, 2.1, .38, 10), (18, 1.4, .24, 5), (26, .8, .13, 1), (28.6, .25, .05, 0)):
        pts = []
        for k in range(15):
            a = 2 * math.pi * k / 14; cx, cy = chord * (.5 * math.cos(a) - .12), th * .5 * math.sin(a) * (1 - .35 * math.cos(a)); t = R(tw); pts.append(tuple(T @ Vector((cx * math.cos(t) - cy * math.sin(t), cx * math.sin(t) + cy * math.cos(t), z))))
        secs.append(pts)
    loft(m, 'hull', secs)
m.save('PC Rotor')
# ---- animals that walk: each is one animal at the origin, facing -Y
def beast(m, x, y, a, body, legs, face_, secs, neck, headd, legh, tail=None, seg=16, mane=None):
    c_, s_ = math.cos(a), math.sin(a); T = lambda p: (x + p[0] * c_ - p[1] * s_, y + p[0] * s_ + p[1] * c_, p[2])
    def skin(se, col):
        fine = []
        for (x0, c0, w0, h0), (x1, c1, w1, h1) in zip(se, se[1:]):
            for q in range(3): t = q / 3; fine.append((x0 + (x1 - x0) * t, c0 + (c1 - c0) * t, w0 + (w1 - w0) * t, h0 + (h1 - h0) * t))
        fine.append(se[-1]); vs = [[m.bm.verts.new(T((sx, rw * math.cos(k / seg * 6.2832), cz + rh * math.sin(k / seg * 6.2832)))) for k in range(seg)] for sx, cz, rw, rh in fine]
        for i in range(len(vs) - 1):
            for k in range(seg): f = m.bm.faces.new([vs[i][k], vs[i][(k + 1) % seg], vs[i + 1][(k + 1) % seg], vs[i + 1][k]]); f.smooth = True; f.material_index = m.mi(col)
        for e in (vs[0], vs[-1]): m.bm.faces.new(e).material_index = m.mi(col)
    skin(secs, body); skin(neck, body if mane else face_); skin(headd, face_)
    for lx in (secs[1][0] + .1, secs[-2][0] - .1):
        for ly in (-1, 1):
            r_ = secs[2][2] * .55; back = lx < 0; pts = [(lx, legh + .14, .17), (lx + (-.03 if back else .02), legh * .78, .115), (lx + (.02 if back else .0), legh * .52, .075), (lx + (-.05 if back else .0), legh * .46, .07), (lx + (-.03 if back else .0), legh * .12, .05), (lx + .02, legh * .07, .075), (lx + .03, 0, .08)]
            rs = [[m.bm.verts.new(T((px + legh * rr * math.cos(k / 10 * 6.2832), ly * r_ + legh * rr * .85 * math.sin(k / 10 * 6.2832), pz))) for k in range(10)] for px, pz, rr in pts]
            for n_, (u, v) in enumerate(zip(rs, rs[1:])):
                for k in range(10): f = m.bm.faces.new([u[k], u[(k + 1) % 10], v[(k + 1) % 10], v[k]]); f.smooth = True; f.material_index = m.mi(legs if (n_ > 1 or legs == 'face') else body)
    if tail: tube(m, tail, T((secs[0][0] + .04, 0, secs[0][1] + .05)), T((secs[0][0] - .16, 0, legh * .75)), .05, 7)
    hx, hz = headd[0][0], headd[0][1]; [tube(m, face_, T((hx + .05, sy * .045, hz + headd[0][3] * .55)), T((hx, sy * .09, hz + headd[0][3] + .07)), .032, 8) for sy in (-1, 1)]
    if mane: [tube(m, mane, T((neck[0][0] + (neck[-1][0] - neck[0][0]) * t - .06, 0, neck[0][1] + neck[0][3] + (neck[-1][1] + neck[-1][3] - neck[0][1] - neck[0][3]) * t)), T((neck[0][0] + (neck[-1][0] - neck[0][0]) * t - .16, 0, neck[0][1] + (neck[-1][1] - neck[0][1]) * t + .06)), .05, 5) for t in (.1, .3, .5, .7, .9)]
def sheep(m, x, y, a): beast(m, x, y, a, 'wool', 'face', 'face', [(-.52, .68, .1, .12), (-.46, .68, .24, .25), (-.2, .69, .31, .3), (.15, .69, .31, .3), (.4, .71, .25, .26), (.5, .74, .14, .16)], [(.4, .8, .15, .17), (.55, .88, .12, .14)], [(.52, .95, .09, .11), (.66, .92, .085, .1), (.8, .84, .05, .06)], .45, 'wool')
def horse(m, x, y, a): beast(m, x, y, a, 'bay', 'mane', 'bay', [(-.98, 1.26, .1, .13), (-.9, 1.27, .23, .27), (-.62, 1.26, .3, .32), (-.25, 1.2, .29, .29), (.1, 1.16, .29, .31), (.42, 1.2, .26, .35), (.62, 1.26, .2, .31), (.76, 1.3, .12, .2)], [(.5, 1.36, .17, .3), (.72, 1.58, .13, .24), (.9, 1.8, .1, .18), (1.04, 1.95, .085, .13)], [(1.0, 1.98, .09, .13), (1.2, 1.9, .085, .13), (1.42, 1.72, .06, .08), (1.52, 1.64, .055, .07)], .95, 'mane', 16, 'mane')
B = -math.pi / 2
m = M(); sheep(m, 0, 0, B); m.save('PC Sheep'); m = M(); horse(m, 0, 0, B); m.save('PC Horse'); m = M(); cow(m, 0, 0, B, 4, False, 7); m.save('PC Cow'); m = M(); cow(m, 0, 0, B, 12, True, 7); m.save('PC Cow grazing')

# ---- park bench: timber slats on cast-iron ends (sitter looks to -Y)
m = M()
for k in range(4): m.box('wood', (0, -.24 + .125 * k, .46), (1.8, .105, .045))
for k in range(3): m.box('wood', (0, .22 + .035 * k, .60 + .13 * k), (1.8, .035, .105), 0, math.radians(-14))
for s_ in (-1, 1):
    x = s_ * .78; tube(m, 'iron', (x, -.27, 0), (x, -.22, .44), .03, 8); tube(m, 'iron', (x, .28, 0), (x, .17, .44), .03, 8); tube(m, 'iron', (x, -.27, .43), (x, .2, .43), .026, 8); tube(m, 'iron', (x, .19, .42), (x, .33, .95), .026, 8); tube(m, 'iron', (x, -.24, .44), (x, -.24, .66), .022, 8); tube(m, 'iron', (x, -.27, .67), (x, .24, .67), .026, 8)
m.save('PC Bench')

# ---- fences: one segment along Y, repeated by the game along the line
m = M(); m.box('wood', (0, .07, .5), (.13, .13, 1.6)); [m.box('wood', (.08, 1.25, z), (.045, 2.5, .14)) for z in (.38, .74, 1.10)]; m.save('PC Fence rail')
m = M(); m.box('steel', (0, .04, .95), (.08, .08, 2.7)); [m.box('steel', (.03, 1.25, z), (.04, 2.5, .05)) for z in (.32, 1.92)]
for k in range(17): m.box('steel', (0, .16 + .14 * k, 1.14), (.018, .06, 2.1))
m.box('concrete', (0, 1.25, -.02), (.2, 2.5, .24)); m.save('PC Fence steel')
m = M(); lathe(m, 'iron', [(.13, -.3), (.13, .1), (.085, .16), (.075, .72), (.1, .76), (.1, .82), (.07, .86), (.09, .93), (.06, 1.0), (0, 1.02)], 0, .13, 0, 14)
_c = [(0, .13 + 2.74 * t, .78 - .34 * (1 - (2 * t - 1) ** 2)) for t in [k / 10 for k in range(11)]]; [tube(m, 'iron', p, q, .022, 6) for p, q in zip(_c, _c[1:])]; m.save('PC Fence bollards')
m = M(); tube(m, 'wood', (0, .08, -.3), (.02, .08, 1.02), .07, 9)
for z in (.86, .5): _c = [(0, .08 + 2.42 * t, z - .16 * (1 - (2 * t - 1) ** 2)) for t in [k / 8 for k in range(9)]]; [tube(m, 'cream', p, q, .02, 6) for p, q in zip(_c, _c[1:])]
m.save('PC Fence rope')

# ---- ponds: a still sheet of water with a stony, planted bank
PAL['pondw'] = (.07, .17, .17); PAL['bank'] = (.42, .37, .29)
def pond(name, a, b, seed):
    m = M(); r = random.Random(seed); n = 72; ph = [r.uniform(0, 6.28) for _ in range(3)]
    def rad(t): return 1 + .07 * math.sin(2 * t + ph[0]) + .05 * math.sin(3 * t + ph[1]) + .025 * math.sin(5 * t + ph[2])
    def ring(d, z): return [m.bm.verts.new(((a + d) * rad(6.28319 * k / n) * math.cos(6.28319 * k / n), (b + d) * rad(6.28319 * k / n) * math.sin(6.28319 * k / n), z)) for k in range(n)]
    rs = [ring(1.15, -.25), ring(.62, .13), ring(.3, .17), ring(-.05, .02)]
    for q0, q1, c in ((rs[0], rs[1], 'soil'), (rs[1], rs[2], 'bank'), (rs[2], rs[3], 'bank')):
        for k in range(n): m.bm.faces.new((q0[k], q0[(k + 1) % n], q1[(k + 1) % n], q1[k])).material_index = m.mi(c)
    w = ring(.12, .08); c0 = m.bm.verts.new((0, 0, .08))
    for k in range(n): m.bm.faces.new((w[k], w[(k + 1) % n], c0)).material_index = m.mi('pondw')
    for k in range(int(2.6 * a)):
        t = r.uniform(0, 6.28319); d = r.uniform(.05, .7); boulder(m, (a + d) * rad(t) * math.cos(t), (b + d) * rad(t) * math.sin(t), r.uniform(.2, .42), r.uniform(.55, .8), k)
    for t0 in (ph[0], ph[0] + 2.3, ph[1] + 4):
        for k in range(9): t = t0 + r.uniform(-.28, .28); d = r.uniform(-.45, .3); tuft(m, 'reeds' if k % 3 else 'grass', (a + d) * rad(t) * math.cos(t), (b + d) * rad(t) * math.sin(t), 0, .7, .8 + r.random() * .6, 2, r.random() * 3)
    for k in range(int(2.2 * a)):
        t = ph[2] + r.uniform(-.5, .5); d = r.uniform(.45, .85); x, y = a * d * math.cos(t), b * d * math.sin(t); lathe(m, 'leaf', [(r.uniform(.16, .3), .095), (0, .1)], x, y, 0, 10)
        if k % 4 == 0: tuft(m, 'peony', x, y, .09, .22, .2, 2, 0)
    m.save(name)
pond('PC Pond', 8, 5.2, 5); pond('PC Pond small', 4.3, 2.95, 9); pond('PC Lake', 13.6, 9, 3)
