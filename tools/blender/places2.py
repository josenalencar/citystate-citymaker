# places2.py -- second set of models: working farms, container terminal, timber yard, retail park, squares. Run after props.py's helpers (exec'd by it).
REG.update({'sheetyel': (1040, 14, 2036, 960, 0), 'sheetold': (14, 14, 1010, 780, 0), 'bark': (4110, 2064, 4600, 2540, 0), 'pale': (7180, 4110, 8180, 5106, 0), 'conc': (1040, 5190, 1500, 5440, 0), 'glassy': (7180, 520, 8180, 1010, 0), 'blades': (6156, 7840, 6340, 8180, 0), 'thin': (6900, 7680, 7172, 8180, 0), 'crust': (5134, 1040, 6130, 1510, 0), 'gold3': (5134, 1040, 6130, 1290, 0), 'lumber': (2078, 18, 3052, 1002, 0), 'rust': (6160, 14, 7150, 1010, 0), 'pan': (3084, 5132, 4084, 6132, 0), 'big': (2070, 5640, 3060, 6130, 0), 'brickred': (4110, 1550, 4111, 1551, 0)})
REG['calm'] = (484, 3748, 732, 3996, 0); PAL['pondw'] = (.07, .17, .17); PAL['paddy'] = (.25, .36, .36); PAL['rice1'] = (.42, .56, .18)
PAL.update({'dirt': (.43, .33, .22), 'dirt2': (.38, .29, .19), 'tilled': (.29, .2, .12), 'rut': (.33, .25, .16), 'bark': (.24, .16, .1), 'cutend': (.72, .56, .36), 'crane': (.86, .62, .05), 'cow': (.86, .84, .8), 'cowb': (.09, .08, .08), 'muzzle': (.72, .5, .45), 'canola': (.86, .74, .08), 'green1': (.32, .46, .14), 'green2': (.24, .4, .11), 'stalk': (.42, .5, .2), 'tassel': (.8, .68, .36), 'saw': (.8, .64, .4), 'store': (.86, .86, .84), 'signred': (.62, .08, .08), 'signblue': (.06, .22, .5), 'signgreen': (.1, .4, .2), 'signorange': (.85, .38, .06), 'glassw': (.12, .2, .24), 'fascia': (.2, .21, .23), 'band': (.36, .35, .34)})
TEXMAP.update({'bark': ('bark', 1.6), 'cutend': ('gold3', 3.0), 'saw': ('gold3', 2.0), 'lum': ('lumber', 2.0), 'store': ('pale', 5.0), 'glassw': ('glassy', 4.0), 'seam': ('greysheet', 4.0), 'white2': ('steelsheet', 4.0), 'band': ('calm', 4.2)}); PAL.update({'lum': (.6, .45, .28), 'seam': (.35, .38, .42), 'white2': (.8, .8, .8)})
[TEXMAP.pop(k, None) for k in ('ear2', 'ear3')]
for c_, x_, y_ in (('dirt', 7160, 3408), ('dirt2', 7240, 3936), ('tilled', 7268, 3244), ('rut', 5760, 5568), ('green1', 1188, 2772), ('green2', 1220, 2932), ('stalk', 7708, 7820), ('canola', 2516, 1932), ('ear2', 4076, 4932), ('ear3', 4076, 4932)): pin(c_, x_, y_)   # spots without baked shading: the game darkens the others almost to black
def grid(m, c, pts):  # smooth surface from a grid of points
    v = [[m.bm.verts.new(p) for p in row] for row in pts]; i = m.mi(c)
    for a, b in zip(v, v[1:]):
        for k in range(len(a) - 1): f = m.bm.faces.new([a[k], a[k + 1], b[k + 1], b[k]]); f.material_index = i; f.smooth = True

def blade(m, c, x, y, z, a, l, h, w): dx, dy = math.cos(a), math.sin(a); quad(m, c, [(x - dy * w, y + dx * w, z), (x + dy * w, y - dx * w, z), (x + dx * l * .6 + dy * w * .8, y + dy * l * .6 - dx * w * .8, z + h), (x + dx * l * .6 - dy * w * .8, y + dy * l * .6 + dx * w * .8, z + h)]); quad(m, c, [(x + dx * l * .6 + dy * w * .8, y + dy * l * .6 - dx * w * .8, z + h), (x + dx * l * .6 - dy * w * .8, y + dy * l * .6 + dx * w * .8, z + h), (x + dx * l, y + dy * l, z + h * .55)][::-1])
def specks(m, w, d, seed, gap=0):   # flat colour has no seams between pieces; a few darker trodden patches keep it from looking plain
    r = random.Random(seed)
    for j in range(int(w * d * .9)):
        s_ = r.uniform(.12, .42); x, y = r.uniform(-w / 2 + s_, w / 2 - s_), r.uniform(-d / 2 + s_, d / 2 - s_)
        if abs(x) < gap: continue
        quad(m, 'dirt2', [(x + s_ * r.uniform(.6, 1) * math.cos(q * 1.047), y + s_ * r.uniform(.5, .9) * math.sin(q * 1.047), .056 + .0004 * (j % 9)) for q in range(6)])
# ---- ground: dry earth yard, two-rut farm track
for k in (4, 2, 1): m = M(); slab(m, 'dirt', k, k, .05); specks(m, k, k, k); m.save('PC Dirt' + ('' if k == 4 else ' %d' % k))
for k in (4, 2):
    m = M(); slab(m, 'dirt', 4, k, .05); r = random.Random(5)
    for x in (-.85, .85): m.box('rut', (x, 0, .052), (.5, k, .012))
    specks(m, 4, k, 9 + k, 1.2)
    for j in range(60 * k): blade(m, ('green1', 'green2')[j % 2], r.gauss(0, .17), r.uniform(-k / 2 + .1, k / 2 - .1), .05, r.random() * 6.28, .12, .07 + r.random() * .08, .03)
    for j in range(45 * k): blade(m, ('green1', 'green2')[j % 2], r.choice((-1, 1)) * r.triangular(1.6, 1.95, 1.95), r.uniform(-k / 2 + .1, k / 2 - .1), .05, r.random() * 6.28, .13, .08 + r.random() * .1, .03)
    m.save('PC Track' + ('' if k == 4 else ' 2'))

# ---- crops, as 8 m, 4 m and 2 m pieces so a field reaches its own edge; rows run along the piece's depth
def crop(S, name, fn, ridge, base='earth', lift=0):   # lift: soil a little above the light copy that lies under it (see far)
    m = M(); m.box(base, (0, 0, -.17), (S, S, .4)); n = int(round(S / ridge)); r = random.Random(S * 7 + len(name)); fn(m, S, [-S / 2 + ridge * (k + .5) for k in range(n)], r); bmesh.ops.translate(m.bm, vec=(0, 0, lift), verts=m.bm.verts[:]); m.save(name + ('' if S == 8 else ' %d' % S))
def wheat(m, S, xs, r):
    m.box('ear3', (0, 0, .33), (S, S, .3))
    for k in range(int(36 * S * S)):
        x, y = r.uniform(-S / 2 + .03, S / 2 - .03), r.uniform(-S / 2 + .03, S / 2 - .03); a = r.random() * 3.14; w_, h_ = .038 + r.random() * .018, .8 + r.random() * .24; dx, dy = math.cos(a) * w_, math.sin(a) * w_; lx, ly = r.uniform(-.12, .12), r.uniform(-.12, .12)
        quad(m, ('ear', 'ear', 'ear2', 'ear3')[k % 4], [(x - dx * .3, y - dy * .3, .42), (x + dx * .3, y + dy * .3, .42), (x + lx + dx, y + ly + dy, h_ - .1), (x + lx * 1.3, y + ly * 1.3, h_), (x + lx - dx, y + ly - dy, h_ - .1)])
def corn(m, S, xs, r):   # broad arching leaves in two greens and a pale tassel: bright from above
    for x in xs:
        for k in range(int(S / .5)):
            y = -S / 2 + .5 * (k + .5) + r.uniform(-.05, .05); h = 1.75 + r.random() * .35; m.box('stalk', (x, y, h / 2), (.035, .035, h))
            for j in range(6): blade(m, ('green1', 'green2')[(j + k) % 2], x, y, .35 + j * .24, r.random() * 6.28, .62 - j * .03, .26, .05)
            for j in range(3): a = r.random() * 6.28; quad(m, 'tassel', [(x - .015, y, h), (x + .015, y, h), (x + math.cos(a) * .12, y + math.sin(a) * .12, h + .28)])
def bloom(m, c, x, y, z, s, a):   # a low four-sided cone: a flat petal has no sure upper side, and the game does not draw a face seen from behind
    top = m.bm.verts.new((x, y, z + s * .55)); e = [m.bm.verts.new((x + s * math.cos(a + q * 1.571), y + s * math.sin(a + q * 1.571), z)) for q in range(4)]; i = m.mi(c)
    for q in range(4): m.bm.faces.new([e[q], e[(q + 1) % 4], top]).material_index = i
def canola(m, S, xs, r):
    m.box('green2', (0, 0, .3), (S, S, .45))
    for k in range(int(46 * S * S)):
        x, y = r.uniform(-S / 2 + .08, S / 2 - .08), r.uniform(-S / 2 + .08, S / 2 - .08); a = r.random() * 6.28; s_ = .075 + r.random() * .07; z = .6 + r.random() * .3; bloom(m, 'canola' if k % 6 else 'green1', x, y, z, s_, a)
BUND = ['']
def rice(m, S, xs, r):   # flooded paddy: dense clumps of shoots standing in the water; low mud banks on the sides named in BUND
    m.box('paddy', (0, 0, .03), (S, S, .06))
    for x in xs:
        for k in range(int(S / .4)):
            y = -S / 2 + .4 * (k + .5) + r.uniform(-.05, .05); a = r.random() * 3.14
            if ('u' in BUND[0] and x < -3.6) or ('v' in BUND[0] and y < -3.6): continue
            for j in range(5): blade(m, ('green1', 'rice1', 'rice1', 'green1', 'rice1')[j], x + r.uniform(-.05, .05), y, .04, a + j * 1.257, .24, .46, .06)
    if 'u' in BUND[0]: m.box('dirt', (-3.8, 0, .1), (.4, 8, .3)); m.box('green1', (-3.8, 0, .255), (.24, 8, .02))
    if 'v' in BUND[0]: m.box('dirt', (0, -3.8, .1), (8, .4, .3)); m.box('green1', (0, -3.8, .255), (8, .24, .02))
def rows(m, S, xs, r):   # low vegetables: round heads of overlapping leaves
    for x in xs:
        m.box('earth', (x, 0, .05), (.55, S, .1))
        for k in range(int(S / .6)):
            y = -S / 2 + .6 * (k + .5); a0 = r.random() * 6
            for j in range(7): blade(m, ('green1', 'green2')[j % 2], x, y, .1, a0 + j * .9, .3, .2, .1)
            sph(m, 'green1', (x, y, .2), .13, .85, 1)
def plough(m, S, xs, r):
    for x in xs: quad(m, 'earth', [(x - .3, -S / 2, .03), (x, -S / 2, .24), (x, S / 2, .24), (x - .3, S / 2, .03)][::-1]); quad(m, 'earth', [(x, -S / 2, .24), (x + .3, -S / 2, .03), (x + .3, S / 2, .03), (x, S / 2, .24)][::-1])
def vines(m, S, xs, r):
    for x in xs:
        [m.box('dirt', (x + q * .78, 0, .035), (.44, S, .02)) for q in (-1, 1)]
        for k in range(int(S / 4) + 1): y = min(S / 2 - .05, -S / 2 + 4 * k + .05); m.cyl('wood', (x, y, .85), .05, 1.7, 'Z', 8)
        for z in (.8, 1.2, 1.6): tube(m, 'steel', (x, -S / 2, z), (x, S / 2, z), .012, 4)
        for k in range(int(S / .8)):
            y = -S / 2 + .8 * (k + .5); m.cyl('bark', (x, y, .4), .035, .8, 'Z', 6)
            for j in range(16): blade(m, ('green1', 'green2')[j % 2], x + r.uniform(-.14, .14), y + r.uniform(-.4, .4), .72 + r.random() * .9, r.random() * 6.28, .26, .08, .1)
for S in (8, 4, 2): crop(S, "PC Wheat", wheat, .5, "dirt"); crop(S, 'PC Corn', corn, 1.0, 'tilled', .09); crop(S, 'PC Canola', canola, .5); crop(S, 'PC Cabbage', rows, 1.0, 'tilled', .09); crop(S, 'PC Plough', plough, .6 if S != 8 else .6153); crop(S, 'PC Vines', vines, 2.0, 'turf', .09); crop(S, 'PC Rice', rice, .4, 'dirt', .09)

# ---- farm buildings
def gable(m, w, d, h, rise, wall, roof, over=.45):
    for sy in (-1, 1): quad(m, wall, [(-w / 2, sy * d / 2, 0), (w / 2, sy * d / 2, 0), (w / 2, sy * d / 2, h), (0, sy * d / 2, h + rise), (-w / 2, sy * d / 2, h)])
    for sx in (-1, 1):
        quad(m, wall, [(sx * w / 2, -d / 2, 0), (sx * w / 2, d / 2, 0), (sx * w / 2, d / 2, h), (sx * w / 2, -d / 2, h)]); roofside(m, roof, sx, w, d, h, rise, over)
def roofside(m, roof, sx, w, d, h, rise, over):
    L2 = math.hypot(w / 2 + over, rise * (1 + over / (w / 2))); a = math.atan2(rise, w / 2); cx = sx * (w / 2 + over) / 2; cz = h + rise - (rise * (1 + over / (w / 2))) / 2; r_ = bmesh.ops.create_cube(m.bm, size=1.0)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation((cx, 0, cz + .08)) @ Matrix.Rotation(sx * a, 4, 'Y') @ Matrix.Diagonal((L2, d + over * 2, .14, 1)), verts=r_); i = m.mi(roof)
    for f in {f for v in r_ for f in v.link_faces}: f.material_index = i
def window(m, x, y, z, w_, h_, axis, s, frame='white'):   # axis 'y': on a wall facing +-y
    if axis == 'y': m.box(frame, (x, y + s * .03, z), (w_ + .2, .08, h_ + .2)); m.box('pane', (x, y + s * .06, z), (w_, .08, h_)); m.box(frame, (x, y + s * .11, z), (.05, .04, h_)); m.box(frame, (x, y + s * .11, z), (w_, .04, .05))
    else: m.box(frame, (x + s * .03, y, z), (.08, w_ + .2, h_ + .2)); m.box('pane', (x + s * .06, y, z), (.08, w_, h_)); m.box(frame, (x + s * .11, y, z), (.04, .05, h_)); m.box(frame, (x + s * .11, y, z), (.04, w_, .05))
m = M(); w, d, h = 7.4, 10.4, 5.4; m.box('kerb', (0, 0, .15), (w + .25, d + .25, .5)); gable(m, w, d, h, 2.7, 'cream2', 'roof') if False else gable(m, w, d, h, 2.7, 'store', 'roof')   # farmhouse: two storeys, tiled roof, porch along the front
for z in (1.75, 4.3):
    for y in (-3.6, -1.2, 1.2, 3.6):
        for sx in (-1, 1): window(m, sx * w / 2, y, z, .95, 1.25, 'x', sx)
    for x in (-2, 2): window(m, x, d / 2, z, .95, 1.25, 'y', 1); window(m, x, -d / 2, z, .95, 1.25, 'y', -1)
m.box('signgreen', (0, -d / 2 - .06, 1.45), (1.0, .1, 2.1)); m.box('white', (0, -d / 2 - .03, 1.5), (1.25, .08, 2.35)); m.box('wood', (0, -d / 2 - 1.05, .25), (w, 2.1, .3)); m.box('roof', (0, -d / 2 - 1.05, 2.95), (w + .3, 2.4, .13), 0, R(9)); [m.box('white', (x, -d / 2 - 1.95, 1.55), (.13, .13, 2.5)) for x in (-3.5, -1.2, 1.2, 3.5)]; [m.box('white', (sx * 2.35, -d / 2 - 1.95, .95), (2.3, .06, .08)) for sx in (-1, 1)]; [m.box('white', (sx * (1.25 + k * .28), -d / 2 - 1.95, .68), (.05, .05, .55)) for sx in (-1, 1) for k in range(9)]; m.box('concrete', (0, -d / 2 - 2.4, .1), (1.8, .5, .22))
m.box('brick', (1.6, 2.4, h + 2.5), (.8, .8, 2.6)); m.box('concrete', (1.6, 2.4, h + 3.85), (.95, .95, .14)); m.box('dark', (0, -d / 2 - .02, h + 1.1), (.8, .06, .9)); m.save('PC Farmhouse')
m = M(); w, d = 16, 8.5   # open machinery shed: steel portal frame, clad back and sides, bays with implements
for x in (-8, -4, 0, 4, 8): m.box('steel', (x, -d / 2 + .15, 2.2), (.22, .22, 4.4)); m.box('steel', (x, d / 2 - .1, 1.8), (.2, .2, 3.6)); tube(m, 'steel', (x, -d / 2, 4.4), (x, d / 2, 3.6), .1, 8)
m.box('gsheet', (0, d / 2, 1.85), (w, .1, 3.6)); [m.box('gsheet', (sx * w / 2, 0, 1.95), (.1, d, 3.8)) for sx in (-1, 1)]; m.box('sheet', (0, 0, 4.12), (w + .8, d + 1.1, .12), 0, R(-5.4)); m.box('concrete', (0, 0, .02), (w, d, .1)); m.box('gsheet', (0, -d / 2 - .02, 4.25), (w + .8, .08, .45))
for x in (-1.35, 1.35): bale_ = [m.cyl('hay', (x + dx - 4.6, 2.2, .75 + dz), .72, 1.3, 'X', 24) for dx in (0,) for dz in (0, 1.4)]
m.box('tractor', (2, 1.4, .8), (3.0, 1.2, .3)); [m.cyl('steel', (.8 + k * .3, 1.2, .55), .34, .04, 'X', 18) for k in range(9)]; tube(m, 'dark', (2, .8, .8), (2, -1.2, .6), .07, 8); m.box('sun', (6, 1.4, 1.0), (2.6, 3.0, .9)); wheel(m, 4.8, 1.4, .5, .3); wheel(m, 7.2, 1.4, .5, .3); m.save('PC Machine shed')
m = M()   # grain silos: three corrugated bins with cones, walkway and a leg elevator
for x in (-6.2, 0, 6.2):
    m.cyl('sheet', (x, 0, 4.0), 2.8, 7.6, 'Z', 36); m.cyl('concrete', (x, 0, .12), 3.05, .3, 'Z', 36); rr = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=36, radius1=2.95, radius2=.35, depth=1.7)['verts']; bmesh.ops.translate(m.bm, vec=Vector((x, 0, 8.65)), verts=rr); i = m.mi('sheet')
    for f in {f for v in rr for f in v.link_faces}: f.material_index = i
    for k in range(6): m.cyl('steel', (x, 0, 1.2 + k * 1.2), 2.83, .05, 'Z', 36)
    m.box('dark', (x, -2.82, 1.1), (.8, .08, 1.7)); [m.box('steel', (x + .9, -2.9, .5 + k * .4), (.45, .04, .04)) for k in range(20)]; [m.box('steel', (x + .9 + s_ * .23, -2.9, 4.3), (.04, .04, 8)) for s_ in (-1, 1)]
m.box('steel', (0, 0, 10.2), (15.5, .9, .1)); [m.box('steel', (0, s_ * .45, 11.1), (15.5, .04, .04)) for s_ in (-1, 1)]; m.box('sheet', (0, 0, 10.5), (15, .4, .4)); m.box('sheet', (8.6, 0, 5.9), (.7, .7, 11.8)); [tube(m, 'steel', (x, 0, 10.3), (x, 0, 9.3), .12, 8) for x in (-6.2, 0, 6.2)]; m.save('PC Silos')
def fire(m, x, y, z, h, cols, seed=1):   # tongues of flame: bent, tapering, the inner ones brighter
    r = random.Random(seed)
    for k in range(7):
        a = 6.283 * k / 6; c = cols[0] if k < 6 else cols[1]; d = h * .2 if k < 6 else 0; hh = h * (r.uniform(.5, .8) if k < 6 else 1); w = h * (.13 if k < 6 else .19); cx, cy = x + d * math.cos(a), y + d * math.sin(a); sw = r.uniform(-.12, .12) * h; prev = None
        for j in range(8):
            t = j / 7; q = w * (math.sin(math.pi * min(1, t * .95 + .16)) ** 1.1) * (1 - .55 * t) + .002; ox = sw * t * t - d * .5 * t * math.cos(a); oy = sw * t - d * .5 * t * math.sin(a)
            ring = [m.bm.verts.new((cx + ox + q * math.cos(6.283 * i / 9), cy + oy + q * math.sin(6.283 * i / 9), z + hh * t)) for i in range(9)]
            if prev:
                for i in range(9): f = m.bm.faces.new([prev[i], prev[(i + 1) % 9], ring[(i + 1) % 9], ring[i]]); f.material_index = m.mi(c); f.smooth = True
            prev = ring
def cow(m, x, y, a, seed, graze, fine_=3):   # Holstein: one smooth body skin with irregular black patches, shaped head, jointed legs
    ca, sa = math.cos(a), math.sin(a); T = lambda p: (x + p[0] * ca - p[1] * sa, y + p[0] * sa + p[1] * ca, p[2]); rnd = random.Random(seed); spots = [(rnd.uniform(-.9, .9), rnd.random() * 6.28, rnd.uniform(.26, .42)) for _ in range(6)]
    def skin(secs, col, seg=20):
        seg = seg * fine_ // 3   # secs: x, centre z, half width, half height
        fine = []
        for (x0, c0, w0, h0), (x1, c1, w1, h1) in zip(secs, secs[1:]):
            for q in range(fine_): t = q / fine_; fine.append((x0 + (x1 - x0) * t, c0 + (c1 - c0) * t, w0 + (w1 - w0) * t, h0 + (h1 - h0) * t))
        fine.append(secs[-1]); vs = [[m.bm.verts.new(T((sx, rw * math.copysign(abs(math.cos(k / seg * 6.2832)) ** .85, math.cos(k / seg * 6.2832)), cz + rh * math.sin(k / seg * 6.2832)))) for k in range(seg)] for sx, cz, rw, rh in fine]
        for i in range(len(vs) - 1):
            for k in range(seg):
                cs = [vs[i][k], vs[i][(k + 1) % seg], vs[i + 1][(k + 1) % seg], vs[i + 1][k]]
                if col is not patch: f = m.bm.faces.new(cs); f.smooth = True; f.material_index = m.mi(col(fine[i][0], (k + .5) / seg * 6.2832)); continue
                D = [edge(fine[p][0], q / seg * 6.2832) for p, q in ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))]; parts = {True: [], False: []}   # the black patches end in a smooth line, not in steps
                for j in range(4):
                    u, v, du, dv = cs[j], cs[(j + 1) % 4], D[j], D[(j + 1) % 4]; parts[du < 0].append(u)
                    if (du < 0) != (dv < 0):
                        key = frozenset((u, v))
                        if key not in cut: cut[key] = m.bm.verts.new(u.co.lerp(v.co, du / (du - dv)))
                        parts[True].append(cut[key]); parts[False].append(cut[key])
                for black, pts in parts.items():
                    if len(pts) > 2: f = m.bm.faces.new(pts); f.smooth = True; f.material_index = m.mi('cowb' if black else 'cow')
        for e in (vs[0], vs[-1]): m.bm.faces.new(e).material_index = m.mi(col(fine[0][0], 0))
    cut = {}
    def edge(px, t): t %= 6.2832; return min(math.hypot(px - sx, .38 * min(abs(t - st), 6.2832 - abs(t - st))) - r_ * (1 + .16 * math.sin(3 * math.atan2(px - sx, .38 * (t - st)) + sx * 9)) for sx, st, r_ in spots)
    def patch(px, t): return 'cowb' if edge(px, t) < 0 else 'cow'
    skin([(-1.0, 1.18, .1, .12), (-.95, 1.14, .22, .25), (-.78, 1.09, .29, .33), (-.4, 1.02, .33, .38), (0, .98, .36, .41), (.4, 1.02, .31, .37), (.68, 1.08, .24, .31), (.85, 1.12, .17, .24)], patch)
    n1 = (1.22, .62) if graze else (1.2, 1.38); skin([(.72, 1.14, .15, .24), (.95, (1.14 + n1[1]) / 2, .12, .19), (n1[0], n1[1], .1, .14)], lambda *_: 'cowb'); dz = -.24 if graze else -.12
    skin([(n1[0] - .08, n1[1] + .05, .1, .12), (n1[0] + .08, n1[1] + dz * .3, .115, .13), (n1[0] + .26, n1[1] + dz, .075, .09), (n1[0] + .36, n1[1] + dz * 1.4, .07, .075)], lambda px, t: 'muzzle' if px > n1[0] + .27 else 'cow' if abs(t - 1.57) < .5 else 'cowb', 14)
    for sy in (-1, 1): tube(m, 'cowb', T((n1[0] - .02, sy * .08, n1[1] + .12)), T((n1[0] - .08, sy * .24, n1[1] + .1)), .035, 6)
    for lx, kn in ((-.76, .07), (.56, -.02)):
        for ly in (-.18, .18): tube(m, 'cow', T((lx, ly, .92)), T((lx + kn, ly, .46)), .075, 10); tube(m, 'cow', T((lx + kn, ly, .48)), T((lx, ly, .08)), .045, 10); tube(m, 'cowb', T((lx, ly, .09)), T((lx, ly, 0)), .06, 10)
    tube(m, 'cow', T((-.98, 0, 1.2)), T((-1.06, 0, .6)), .018, 6); tube(m, 'cowb', T((-1.06, 0, .62)), T((-1.07, 0, .42)), .035, 6); sph(m, 'muzzle', T((-.5, 0, .64)), .13, .8, 2)
m = M(); cow(m, -2.2, .4, .5, 4, True); cow(m, 1.6, -1.2, 2.6, 11, False); cow(m, 1.2, 1.9, -1.0, 7, True); m.save('PC Cows')
m = M(); cow(m, 0, 0, .3, 21, True); cow(m, 2.4, 1.0, 1.9, 33, True); m.save('PC Cows 2')
m = M(); m.box('concrete', (0, 0, .3), (3, .9, .6)); m.box('pane', (0, 0, .57), (2.76, .66, .1)); m.save('PC Trough')
m = M(); m.cyl('hay', (0, 0, .72), .72, 1.35, 'X', 28); [m.cyl('cream', (dx, 0, .72), .728, .05, 'X', 28) for dx in (-.4, 0, .4)]; m.save('PC Bale')
PAL['combine'] = (.16, .40, .14); UVS['combine'] = UVS['green2']
m = M()   # combine harvester
for x in (-1.35, 1.35): wheel(m, x, -.9, .95, .6, 'sun'); wheel(m, x * .82, 2.3, .55, .4, 'sun')
loft(m, 'combine', [[(-1.35, y, zb), (-1.4, y, zt - .35), (-1.1, y, zt), (1.1, y, zt), (1.4, y, zt - .35), (1.35, y, zb)] for y, zb, zt in ((-1.5, 1.1, 2.7), (-.6, 1.0, 3.3), (1.6, .9, 3.25), (3.0, 1.3, 2.6))]); m.box('pane', (0, -2.0, 2.45), (1.7, 1.1, 1.5)); m.box('combine', (0, -1.95, 3.25), (1.9, 1.4, .14)); m.box('dark', (0, .4, 3.4), (2.0, 1.8, .25)); m.box('sun', (0, 1.0, 2.2), (2.84, 2.4, .12))
m.box('combine', (0, -3.3, .75), (5.4, .1, 1.05)); m.box('combine', (0, -3.8, .2), (5.4, 1.1, .08)); m.box('dark', (0, -4.38, .2), (5.4, .1, .05)); m.cyl('steel', (0, -3.62, .5), .2, 5.2, 'X', 16)
[m.box('combine', (sx * 2.72, -3.85, .55), (.07, 1.3, .75)) for sx in (-1, 1)]; [loft(m, 'sun', [[(sx * 2.72 - .06, y, z0), (sx * 2.72 - .06, y, z1), (sx * 2.72 + .06, y, z1), (sx * 2.72 + .06, y, z0), (sx * 2.72 - .06, y, z0)] for y, z0, z1 in ((-4.4, .15, .85), (-4.8, .12, .5), (-5.15, .1, .16))]) for sx in (-1, 1)]
for j in range(6):
    a = 6.283 * j / 6 + .2; y_, z_ = -4.15 + .5 * math.cos(a), .95 + .5 * math.sin(a); tube(m, 'sun', (-2.6, y_, z_), (2.6, y_, z_), .03, 6); [tube(m, 'steel', (-2.5 + .25 * q, y_, z_), (-2.5 + .25 * q, y_ - .05, z_ - .22), .009, 4) for q in range(21)]
    for x_ in (-2.6, -.87, .87, 2.6): tube(m, 'sun', (x_, -4.15, .95), (x_, y_, z_), .022, 5)
tube(m, 'steel', (-2.68, -4.15, .95), (2.68, -4.15, .95), .05, 10); [tube(m, 'combine', (sx * 2.66, -3.3, 1.2), (sx * 2.66, -4.15, .95), .045, 8) for sx in (-1, 1)]; tube(m, 'dark', (0, -3.2, .8), (0, -1.6, 1.4), .35, 10); tube(m, 'combine', (1.35, 1.9, 2.5), (1.35, 1.9, 3.55), .17, 12); tube(m, 'combine', (1.35, 1.9, 3.5), (1.35, 5.2, 3.3), .15, 12); m.save('PC Combine')

# ---- container terminal
def can(m, col, x, y, z):   # 20 ft container, long side along x
    m.tbox(lambda f: ('tex', col + ('_door' if f[0] == 'x' else '_side' if f[0] == 'y' else '_roof')) , (x, y, z + H / 2), (L, W, H))
def stack(name, tiers): m = M(); [can(m, c, 0, 0, k * (H + .02)) for k, c in enumerate(tiers)]; m.save(name)
stack('PC Stack 1', ['blue']); stack('PC Stack 2', ['red', 'green']); stack('PC Stack 3', ['green', 'blue', 'red']); stack('PC Stack 4', ['blue', 'red', 'red', 'green']); stack('PC Stack 5', ['red', 'blue', 'blue']); stack('PC Stack 6', ['green', 'green', 'blue', 'red'])
m = M(); span, base, top = 19.6, 8.5, 15.2   # rubber-tyred gantry crane, spans across x
for sx in (-1, 1):
    x = sx * span / 2
    for sy in (-1, 1):
        y = sy * base / 2; tube(m, 'crane', (x, y, 1.3), (x, y * .72, top), .32, 12); m.box('crane', (x, y, 1.15), (.8, 1.8, .5)); wheel(m, x, y - .62, .55, .45, 'dark'); wheel(m, x, y + .62, .55, .45, 'dark')
    m.box('crane', (x, 0, 1.5), (.5, base, .6)); m.box('crane', (x, 0, top - .2), (.7, base * .74, .7)); tube(m, 'crane', (x, -base / 2, 2), (x, base * .3, top - 1), .1, 8)
for sy in (-1, 1): m.box('crane', (0, sy * 1.9, top + .5), (span + 1.6, .6, 1.3)); m.box('steel', (0, sy * 2.6, top + .2), (span, .7, .06)); m.box('sun', (0, sy * 2.95, top + 1.1), (span, .04, .05))
m.box('dark', (3.2, 0, top + 1.5), (3.6, 4.6, .9)); m.box('white', (3.2, 0, top + 2.4), (2.4, 2.6, 1.2)); m.box('pane', (1.0, -2.4, top - 1.6), (1.6, 1.5, 1.8)); m.box('white', (1.0, -2.4, top - .6), (1.8, 1.7, .15)); [tube(m, 'dark', (3.2 + a, b, top + 1), (3.2 + a, b, 12.4), .03, 5) for a in (-2, 2) for b in (-.8, .8)]; m.box('crane', (3.2, 0, 12.3), (6.0, 2.3, .35)); m.box('white', (-span / 2 - .6, 0, 3.0), (1.0, 3.4, 2.2)); m.save('PC Gantry crane')

# ---- timber
def logs(m, n, tiers, r_, L2, seed):
    r = random.Random(seed)
    for t in range(tiers):
        for k in range(n - t):
            q = r_ * r.uniform(.86, 1.05); x = (k - (n - t - 1) / 2) * r_ * 2.02; z = r_ + t * r_ * 1.76; l = L2 * r.uniform(.95, 1.03); m.cyl('bark', (x, 0, z), q, l, 'Y', 14); [m.cyl('cutend', (x, s_ * (l / 2 + .005), z), q * .9, .02, 'Y', 14) for s_ in (-1, 1)]
m = M(); logs(m, 9, 5, .27, 6, 1); [m.box('steel', (sx * 2.75, sy * 2, 1.2), (.12, .12, 2.4)) for sx in (-1, 1) for sy in (-1, 1)]; m.save('PC Logs')
m = M(); logs(m, 6, 4, .34, 5, 2); m.save('PC Logs 2')
def lumber(m, x, y, z, w, d, h, r):
    n = int(h / .17)
    for k in range(n): m.box('lum', (x, y, z + .09 + k * .17), (w * r.uniform(.98, 1), d, .13)); [m.box('wood', (x, y + q * d, z + .165 + k * .17), (w, .07, .035)) for q in (-.35, 0, .35)] if k % 2 else None
    [m.box('dark', (x, y + q * d, z + h / 2), (w + .03, .05, h)) for q in (-.22, .22)]
m = M(); r = random.Random(3); [lumber(m, x, 0, z, 1.25, 4.2, 1.15, r) for x in (-1.4, 0, 1.4) for z in (.12, 1.42)]; [m.box('wood', (0, y, .06), (4.1, .12, .12)) for y in (-1.5, 1.5)]; m.save('PC Lumber')
m = M(); grid(m, 'saw', [[(rr * math.cos(a) * (1 + .08 * math.sin(3 * a) + .03 * math.sin(7 * a + 2)), rr * math.sin(a) * (1 + .04 * math.sin(5 * a)), 2.35 * (1 - min(1, rr / 3.12)) ** 1.25 * (1 + .05 * math.sin(5 * a + rr * 2)) * (1 - .25 * math.exp(-(rr / .5) ** 2)) + .05 * math.sin(4 * rr + 9 * a) * min(1, rr) * max(0, 1 - rr / 3) - (.06 if rr > 3 else 0)) for a in [2 * math.pi * (q % 56) / 56 for q in range(57)]] for rr in [.02 + 3.1 * j / 22 for j in range(23)]]); m.save('PC Sawdust')
m = M(); w, d = 14, 9   # saw shed: open sides, long conveyor with logs going in and planks coming out
for x in (-7, -3.5, 0, 3.5, 7): [m.box('steel', (x, sy * d / 2, 2.4), (.2, .2, 4.8)) for sy in (-1, 1)]
roofT = [m.box('gsheet', (0, sy * d / 4 * 1.02, 5.35), (w + 1, d / 2 + .7, .1), 0, R(-sy * 13)) for sy in (-1, 1)]; m.box('concrete', (0, 0, .03), (w, d, .12)); m.box('sheet', (4.5, 2.8, 1.5), (4.4, 2.8, 2.9)); m.box('steel', (-.5, -1, .8), (13, 1.1, .18)); [m.box('dark', (-6 + k * 1.6, -1, .4), (.12, 1.0, .75)) for k in range(8)]; [m.cyl('bark', (-4.6, -1 + q * .5, 1.15), .25, 4.4, 'X', 14) for q in (-.5, .5)]; m.box('signorange', (.4, -1, 1.7), (1.5, 1.9, 1.7)); lumber(m, 5.0, -1, .9, 3.4, .9, .5, r); m.save('PC Saw shed')

def words(m, text, c, x, y, z, size, side=-1):   # raised lettering facing -Y (side -1) or +Y
    cu = bpy.data.curves.new('w', 'FONT'); cu.body = text; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .05; cu.resolution_u = 2; cu.offset = .012 * size; ob = bpy.data.objects.new('w', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); oldv, oldf = set(m.bm.verts), set(m.bm.faces); m.bm.from_mesh(me); m.bm.verts.ensure_lookup_table(); m.bm.faces.ensure_lookup_table()
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation((x, y, z)) @ (Matrix.Rotation(math.pi, 4, 'Z') if side > 0 else Matrix()) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=[v for v in m.bm.verts if v not in oldv]); i = m.mi(c)   # freed slots are reused: new points are not always the last ones
    for f in [f for f in m.bm.faces if f not in oldf]: f.material_index = i
    bpy.data.objects.remove(ob)
# ---- retail park: big-box units that stand side by side, front -Y; shopfront glass, fascia with a coloured sign, canopy, roof plant
def unit(name, w, d, h, sign, text, seed):
    m = M(); r = random.Random(seed); m.box('seam', (0, 0, h / 2), (w, d, h)); m.box('store', (0, -d / 2 + .1, h / 2 + .3), (w, .5, h + .6)); m.box('fascia', (0, 0, h + .12), (w + .1, d + .1, .3)); gw = w * .62
    m.box('glassw', (0, -d / 2 - .18, 1.75), (gw, .12, 3.3)); [m.box('white', (-gw / 2 + gw * k / 8, -d / 2 - .26, 1.75), (.08, .08, 3.3)) for k in range(9)]; m.box('white', (0, -d / 2 - .26, 2.5), (gw, .08, .08)); m.box('dark', (0, -d / 2 - .3, 1.25), (2.6, .06, 2.4)); [m.box('pane', (sx * .65, -d / 2 - .34, 1.25), (1.15, .05, 2.2)) for sx in (-1, 1)]
    m.box(sign, (0, -d / 2 - .3, h - 1.0), (w * .5, .35, 1.9)); words(m, text, 'white', 0, -d / 2 - .52, h - 1.0, 1.45 if len(text) < 9 else 1.2)
    m.box('fascia', (0, -d / 2 - 1.3, 3.75), (gw + 1.2, 2.5, .22)); [m.cyl('steel', (sx * (gw / 2 + .2), -d / 2 - 2.3, 1.85), .09, 3.7, 'Z', 12) for sx in (-1, -.34, .34, 1)]
    for k in range(3): x_, y_ = r.uniform(-w * .32, w * .32), r.uniform(-d * .2, d * .3); m.box('white2', (x_, y_, h + .95), (2.4, 1.7, 1.3)); m.cyl('dark', (x_, y_, h + 1.63), .55, .06, 'Z', 18)
    [m.box('kerb', (x_, d * .25 * s_, h + .35), (1.4, 1.4, .3)) for x_ in (-w * .4, w * .4) for s_ in (-1, 1)]; [m.box('steel', (sx * w * .33, d / 2 + .05, 1.7), (3.2, .12, 3.3)) for sx in (-1, 1)]; m.save(name)
unit('PC Store red', 26, 20, 8.0, 'signred', 'HOMEFIELD', 1); unit('PC Store blue', 32, 22, 9.0, 'signblue', 'MEGAMART', 2); unit('PC Store green', 20, 18, 7.2, 'signgreen', 'FRESHLY', 3); unit('PC Store orange', 20, 18, 7.2, 'signorange', 'SPORTIX', 4)
m = M(); [m.box('steel', (sx * 1.15, 0, 4), (.22, .22, 8)) for sx in (-1, 1)]; m.box('concrete', (0, 0, .15), (3.2, 1.2, .4)); [(m.box(c, (0, 0, z), (3.6, .36, 1.35)), [words(m, t, 'white', 0, q * .2, z, .56, q) for q in (-1, 1)]) for c, z, t in (('signred', 7.5, 'HOMEFIELD'), ('signblue', 6.05, 'MEGAMART'), ('signgreen', 4.6, 'FRESHLY'), ('signorange', 3.15, 'SPORTIX'))]; m.save('PC Totem')
m = M(); [m.box('steel', (sx * 1.2, y, 1.1), (.06, .06, 2.2)) for sx in (-1, 1) for y in (-2.2, 2.2)]; m.box('white2', (0, 0, 2.25), (2.7, 5, .07)); [m.box('signred', (sx * 1.36, 0, 2.2), (.05, 5, .22)) for sx in (-1, 1)]; [m.box('steel', (sx * 1.2, 0, .6), (.04, 4.6, .05)) for sx in (-1, 1)]
for k in range(9): m.box('steel', (0, -1.9 + k * .42, .72), (.62, .5, .42)); m.box('signred', (0, -1.9 + k * .42 - .24, .98), (.62, .05, .05))
m.save('PC Trolley bay')

# ---- squares: a darker paving for bands and frames, tree pits with grates
for c_, x_, y_ in (('clay', 5492, 724), ('clay2', 5824, 32), ('clay3', 5708, 876)): pin(c_, x_, y_)
def bricks(k):   # clay pavers in running bond, half a millimetre of shadow between them
    m = M(); slab(m, 'clayj', k, k, .052); r = random.Random(k); n = int(k / .25)
    for j in range(n):
        x = -k / 2 - (.25 if j % 2 else 0); y = -k / 2 + j * .25
        while x < k / 2 - .01: x0, x1 = max(x, -k / 2), min(x + .5, k / 2); quad(m, ('clay', 'clay2', 'clay3', 'clay')[r.randrange(4)], [(x0 + .012, y + .012, .06), (x1 - .012, y + .012, .06), (x1 - .012, y + .238, .06), (x0 + .012, y + .238, .06)]); x += .5
    nm = 'PC Brick' + ('' if k == 4 else ' %d' % k); m.save(nm); m = M(); slab(m, 'clay', k, k); m.save(nm + ' far')
PAL.update({'clay': (.56, .29, .19), 'clay2': (.5, .25, .17), 'clay3': (.62, .35, .24), 'clayj': (.3, .2, .15)})
for k in (4, 2, 1): bricks(k)
for k in (4, 2, 1): m = M(); slab(m, 'band', k, k); m.save('PC Band' + ('' if k == 4 else ' %d' % k))
m = M(); slab(m, 'band', 2, 2, .09); m.box('dark', (0, 0, .095), (1.7, 1.7, .02)); m.box('mulch', (0, 0, .11), (.9, .9, .02)); [m.box('steel', (-.8 + k * .2, 0, .109), (.05, 1.6, .012)) for k in range(9)]; m.save('PC Tree pit')

# ---- campsite
def tent(name, c):
    m = M(); w, d, h = 2.6, 3.6, 1.75; n = 10
    grid(m, c, [[(math.sin(t) * w / 2 * (1 - .18 * abs(q)), q * d / 2, h * math.cos(t) ** .8 * (1 - .22 * q * q) if abs(t) < 1.57 else 0) for t in [R(-90 + 180 * k / n) for k in range(n + 1)]] for q in (-1, -.6, -.2, .2, .6, 1)])
    for q in (-1, 1): f = m.bm.faces.new([m.bm.verts.new((math.sin(t) * w / 2 * .82, q * d / 2, h * max(0, math.cos(t)) ** .8 * .78)) for t in [R(-90 + 180 * k / n) for k in range(n + 1)]]); f.material_index = m.mi(c)
    quad(m, 'dark', [(-.42, -d / 2 - .02, .03), (.42, -d / 2 - .02, .03), (.12, -d / 2 - .02, 1.12), (-.12, -d / 2 - .02, 1.12)]); m.box('dark', (0, -d / 2 - .7, .03), (1.5, 1.2, .03)); [tube(m, 'steel', (sx * w * .42, sy * d * .5, .55), (sx * w * .66, sy * d * .62, 0), .012, 5) for sx in (-1, 1) for sy in (-1, 1)]; m.save(name)
tent('PC Tent orange', 'signorange'); tent('PC Tent blue', 'signblue'); tent('PC Tent green', 'pitch2')
m = M()   # touring caravan with awning
secs = [[(x, y, z) for x, z in ((-1.1, .5), (-1.12, 1.3), (-1.05, zt - .12), (-.85, zt), (.85, zt), (1.05, zt - .12), (1.12, 1.3), (1.1, .5))] for y, zt in ((-2.6, 1.9), (-2.3, 2.45), (-1.5, 2.6), (1.6, 2.6), (2.3, 2.45), (2.6, 2.0))]; loft(m, 'hull', secs)
m.box('trim', (0, 0, 1.02), (2.27, 4.7, .16)); [m.box('pane', (sx * 1.1, y, 1.72), (.08, 1.1, .62)) for sx in (-1, 1) for y in (-1.3, 1.2)]; m.box('white', (1.13, -.05, 1.35), (.05, .7, 1.75)); m.box('pane', (0, -2.55, 1.6), (1.5, .16, .5)); [m.cyl('rubber', (sx * .98, .1, .33), .33, .2, 'X', 20) for sx in (-1, 1)]; tube(m, 'dark', (0, -2.5, .5), (0, -3.7, .45), .05, 8); m.cyl('rubber', (0, -3.4, .2), .16, .1, 'X', 14)
m.box('canvas', (2.2, 0, 2.25), (2.2, 3.4, .05)); [m.cyl('steel', (3.2, y, 1.12), .025, 2.25, 'Z', 6) for y in (-1.6, 1.6)]; m.save('PC Caravan')
m = M(); r = random.Random(2)   # fire pit with log seats
for k in range(11): a = 6.283 * k / 11; sph(m, 'rock', (.62 * math.cos(a), .62 * math.sin(a), .1), .17, .8, 1)
for k in range(5): a = 6.283 * k / 5; tube(m, 'bark', (.35 * math.cos(a), .35 * math.sin(a), .05), (.05 * math.cos(a), .05 * math.sin(a), .5), .05, 7)
for a in (0, 1.57, 3.14, 4.71): x, y = 1.75 * math.cos(a), 1.75 * math.sin(a); tube(m, 'bark', (x - .75 * math.sin(a), y + .75 * math.cos(a), .2), (x + .75 * math.sin(a), y - .75 * math.cos(a), .2), .2, 12)
fire(m, 0, 0, .1, .75, ('signorange', 'sun'), 3); m.save('PC Campfire')

# ---- golf
m = M(); r = random.Random(4); rim = [(math.cos(a) * 6.3 * (1 + .1 * math.sin(2 * a + 1) + .05 * math.sin(3 * a)), math.sin(a) * 5.4 * (1 + .1 * math.sin(2 * a + 1) + .05 * math.sin(3 * a))) for a in [6.2832 * k / 40 for k in range(40)]]
for c, k, z in (('green2', 1.12, .05), ('green2', 1, .07)): f = m.bm.faces.new([m.bm.verts.new((x * k, y * k, z)) for x, y in rim]); f.material_index = m.mi(c)
grid(m, 'green2', [[(x * k, y * k, z) for x, y in rim + rim[:1]] for k, z in ((1.12, .05), (1.15, .0), (1.27, -1.0))]); m.cyl('dark', (1.5, .8, .075), .06, .01, 'Z', 12); m.cyl('white', (1.5, .8, 1.2), .02, 2.3, 'Z', 6); quad(m, 'signred', [(1.5, .8, 2.3), (2.2, .82, 2.1), (1.5, .8, 1.85)]); quad(m, 'signred', [(1.5, .79, 1.85), (2.2, .81, 2.1), (1.5, .79, 2.3)]); m.save('PC Green')
m = M(); m.box('green2', (0, 0, .05), (4, 6, .2)); grid(m, 'green2', [[(x * k + math.copysign(e, x), y * k + math.copysign(e, y), z) for x, y in ((-2, -3), (2, -3), (2, 3), (-2, 3), (-2, -3))] for k, e, z in ((1, 0, .13), (1, .25, .02), (1, .9, -.9))]); [m.cyl('white', (sx * 1.3, 1.5, .19), .07, .09, 'Z', 10) for sx in (-1, 1)]; m.box('wood', (2.35, -1, .5), (.12, .12, 1.0)); m.box('white', (2.35, -1, .95), (.1, .5, .35)); m.save('PC Tee')
m = M()   # golf buggy
[wheel(m, sx * .52, y, .23, .16, 'white', 14) for sx in (-1, 1) for y in (-.8, .75)]; m.box('dark', (0, 0, .3), (1.0, 2.1, .1)); loft(m, 'white', [[(-.55, y, .3), (-.55, y, z), (.55, y, z), (.55, y, .3)] for y, z in ((-1.2, .5), (-1.05, .75), (-.55, .85))]); m.box('cream', (0, .15, .62), (1.05, .5, .16)); m.box('cream', (0, .42, .9), (1.05, .1, .5)); m.box('white', (0, .85, .5), (1.05, .7, .4)); [tube(m, 'dark', (sx * .5, y, .7), (sx * .5, y * .8, 1.8), .02, 6) for sx in (-1, 1) for y in (-.7, .9)]; m.box('white', (0, .05, 1.83), (1.2, 1.8, .06)); [m.cyl('signblue' if sx > 0 else 'signred', (sx * .25, 1.05, .95), .13, .8, 'Z', 12) for sx in (-1, 1)]; m.save('PC Golf buggy')

# ---- a field from far away: a few flat boxes in its colours. The game draws them always, just under the top of the real plants, which are only drawn near the camera
for S in (8, 4, 2):
    e = '' if S == 8 else ' %d' % S
    def far(name, base, stripes, z):
        m = M(); m.box(base, (0, 0, z / 2 - .1), (S, S, z + .2)); n = S
        for k in range(n):
            if stripes: m.box(stripes[k % len(stripes)], (-S / 2 + k + .5, 0, z + .02), (.6, S, .06))
        m.save(name + e + ' far')
    far('PC Wheat', 'ear', None, .42); far('PC Corn', 'green2', ('green1',), .04); far('PC Canola', 'green2', ('canola',), .44); far('PC Cabbage', 'tilled', ('green1',), .04); far('PC Vines', 'dirt', ('green1', 'dirt'), .04); far('PC Rice', 'paddy', ('green1', 'rice1'), .02)

for q in ('u', 'v', 'uv'):
    BUND[0] = q; crop(8, 'PC Rice ' + q, rice, .4, 'dirt', .09); m = M(); m.box('paddy', (0, 0, -.09), (8, 8, .22))
    for k in range(8): m.box(('green1', 'rice1')[k % 2], (-3.5 + k, 0, .04), (.6, 8, .06))
    m.save('PC Rice ' + q + ' far')
BUND[0] = ''

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places3.py')).read())
