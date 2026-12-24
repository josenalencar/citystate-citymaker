# props.py -- the pieces the game has no model for: farm, waterside, beach, car park, sports. Metres, Z up, front -Y, pivot at base centre.
# Every surface uses the game's own Prop_0 atlas; plants are its alpha sprites. Run: Blender -b --factory-startup -P props.py -- OUTDIR PROP_0_ALBEDO.png
import os, math
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'helpers.py')).read())
R = math.radians
REG.update({'gold': (1216, 96, 1248, 224, 0), 'gold2': (1696, 6816, 1728, 6880, 0), 'mossrock': (5140, 4110, 6130, 5000, 0), 'redwood': (3090, 20, 4080, 1004, 0), 'earth': (4110, 14, 5106, 1010, 0), 'tar': (6240, 3380, 7070, 3990, 0), 'straw': (5134, 1040, 6130, 1290, 0), 'steelsheet': (14, 1040, 1010, 1980, 0), 'greysheet': (1040, 1040, 2036, 2030, 0),
            'tileroof': (5132, 12, 6132, 1012, 0), 'panes': (7180, 520, 8180, 1010, 0), 'plaster': (5130, 4110, 6130, 4700, 0), 'lightstone': (7180, 4110, 8180, 5106, 0), 'hedge2': (4108, 7180, 6132, 8180, 0), 'canvasw': (5130, 6150, 5131, 6151, 0)})
PAL.update({'pitch': (0.40, 0.56, 0.22), 'pitch2': (0.45, 0.62, 0.26), 'ear': (0.8, 0.6, 0.25), 'ear2': (0.80, 0.68, 0.42), 'ear3': (0.88, 0.78, 0.55), 'courtblue': (0.13, 0.27, 0.42), 'courtred': (0.55, 0.22, 0.13), 'plank': (0.42, 0.28, 0.2), 'red': (0.55, 0.12, 0.08), 'hull': (0.88, 0.88, 0.86), 'trim': (0.10, 0.18, 0.38), 'tarmac': (0.17, 0.17, 0.18), 'line': (0.86, 0.86, 0.84), 'hay': (0.72, 0.56, 0.28), 'earth': (0.17, 0.11, 0.06), 'sheet': (0.6, 0.61, 0.62), 'gsheet': (0.3, 0.33, 0.37),
            'pane': (0.12, 0.17, 0.2), 'kerb': (0.6, 0.59, 0.56), 'turf': (0.2, 0.3, 0.1), 'clay': (0.62, 0.3, 0.17), 'rock': (0.5, 0.49, 0.46), 'tractor': (0.62, 0.1, 0.06), 'sun': (0.85, 0.65, 0.08), 'aqua': (0.10, 0.45, 0.55)})
TEXMAP.update({'ear': ('gold', 1.5), 'ear2': ('gold2', 1.5), 'plank': ('redwood', 2.2), 'tarmac': ('tar', 5.0), 'hay': ('straw', 3.2), 'earth': ('earth', 4.0), 'sheet': ('steelsheet', 3.0), 'gsheet': ('greysheet', 3.0), 'pane': ('panes', 2.0), 'kerb': ('lightstone', 3.0), 'turf': ('hedge2', 3.0), 'roof': ('tileroof', 3.0)})
def pin(c, x, y): UVS[c] = ((x + 8.5) / 8192, 1 - (y + 8.5) / 8192)   # an exact spot in the atlas, where the nearest-colour search finds no good green
for c_, x_, y_ in (('pitch', 1104, 2624), ('pitch2', 1056, 2928), ('green1', 1424, 2592), ('green2', 6320, 6224), ('stalk', 5936, 8000)): pin(c_, x_, y_)
def quad(m, c, pts):
    f = m.bm.faces.new([m.bm.verts.new(p) for p in pts]); f.material_index = m.mi(c); return f
def loft(m, c, secs, caps=True):   # skin through cross-sections with equal point counts (boat hulls, bonnets)
    vs = [[m.bm.verts.new(p) for p in s] for s in secs]; i = m.mi(c)
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a) - 1): f = m.bm.faces.new([a[k], a[k + 1], b[k + 1], b[k]]); f.material_index = i; f.smooth = True
    if caps:
        for s in (vs[0], vs[-1]):
            f = m.bm.faces.new(s); f.material_index = i
def tube(m, c, p, q, r, seg=10):
    a, b = Vector(p), Vector(q); d = b - a; res = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length); T = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.transform(m.bm, matrix=T, verts=res['verts']); i = m.mi(c)
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = i
def dome(m, c, x, y, z, r, h, seg=12):   # parasol: a curved canopy with a valance, not a flat cone
    prof = [(0.02, h), (r * 0.35, h * 0.86), (r * 0.7, h * 0.5), (r, 0.0), (r, -0.14)]
    cols = c if isinstance(c, tuple) else (c, c)
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            P = lambda rr, zz, a: (x + rr * math.cos(a), y + rr * math.sin(a), z + zz)
            for e in (0, 0.012): quad(m, cols[k % 2], [P(r0, z0 - e, a0), P(r1, z1 - e, a0), P(r1, z1 - e, a1), P(r0, z0 - e, a1)][::1 if e else -1])
def slab(m, c, w, d, top=0.06, skirt=0.5): m.box(c, (0, 0, top - skirt / 2), (w, d, skirt))
def wheel(m, x, y, r, w, hub='sun', seg=24):
    m.cyl('rubber', (x, y, r), r, w, 'X', seg); m.cyl(hub, (x, y, r), r * 0.55, w + 0.03, 'X', 18)
    for k in range(seg): a = 2 * math.pi * k / seg; m.box('rubber', (x, y + math.cos(a) * r, r + math.sin(a) * r), (w * 0.96, 0.05, 0.06), 0, a + math.pi / 2)

# ---- ground pieces
m = M(); slab(m, 'stone', 4, 4); m.save('PC Paving')
m = M(); slab(m, 'tarmac', 4, 4); m.save('PC Yard')
for k in (2, 1):   # edge pieces
    m = M(); slab(m, 'stone', k, k); m.save('PC Paving %d' % k); m = M(); slab(m, 'tarmac', k, k); m.save('PC Yard %d' % k)
def bay():
    m = M(); slab(m, 'tarmac', 2.6, 5); 
    for x in (-1.3, 1.3): m.box('line', (x, 0.1, 0.062), (0.05, 4.6, 0.012))
    m.box('concrete', (0, 2.0, 0.12), (1.7, 0.16, 0.13)); return m
bay().save('PC Bay')
m = M(); slab(m, 'tarmac', 2.6, 6.5); m.save('PC Aisle')
m = M(); slab(m, 'tarmac', 2.6, 5); m.save('PC Bay road')
m = M(); slab(m, 'tarmac', 5.2, 2.6)
for k in range(5): m.box('line', (-2.0 + k * 0.45, -0.9, 0.062), (0.28, 0.35, 0.012))
m.save('PC Entry')
m = M(); slab(m, 'tarmac', 2.6, 5, 0.05); m.box('kerb', (0, 0, 0.06), (2.2, 4.5, 0.24)); m.box('mulch', (0, 0, 0.1), (1.9, 4.2, 0.2)); plants(m, 0, 0, 1.6, 3.8, 0.18, 3, 12, ('grass', 'whitefl', 'purple'), True, (0.4, 0.6)); m.save('PC Island')

# ---- fields: soil with ridges and planted rows
def field(seed, ridge=0.8):
    m = M(); m.box('earth', (0, 0, -0.17), (4, 4, 0.4)); n = int(4 / ridge)
    for k in range(n): m.box('earth', (-2 + ridge * (k + .5), 0, 0.05), (ridge * 0.5, 4, 0.07))
    return m, [-2 + ridge * (k + .5) for k in range(n)], random.Random(seed)
# ---- farm
m = M(); w, d, h = 9.6, 14.6, 4.0; m.box('kerb', (0, 0, 0.1), (w + .3, d + .3, 0.4))
P4 = [(-w / 2, h), (-w * .36, h + 2.3), (0, h + 3.5), (w * .36, h + 2.3), (w / 2, h)]   # gambrel profile
for sy in (-1, 1):
    y = sy * d / 2; f = quad(m, 'plank', [(-w / 2, y, .3), (w / 2, y, .3)] + [(x, y, z) for x, z in P4[::-1]])
for sx in (-1, 1): quad(m, 'plank', [(sx * w / 2, -d / 2, .3), (sx * w / 2, d / 2, .3), (sx * w / 2, d / 2, h), (sx * w / 2, -d / 2, h)])
for (x0, z0), (x1, z1) in zip(P4, P4[1:]):
    L2 = math.hypot(x1 - x0, z1 - z0); e = 0.35 if z0 == h or z1 == h else 0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; a = math.atan2(z1 - z0, x1 - x0)
    r_ = bmesh.ops.create_cube(m.bm, size=1.0)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation((cx, 0, cz + .07)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Diagonal((L2 + .12 + e, d + .9, .12, 1)), verts=r_); i = m.mi('gsheet')
    for f in {f for v in r_ for f in v.link_faces}: f.material_index = i
def door(y, x, w_, h_, s):
    m.box('red', (x, y, .3 + h_ / 2), (w_, .1, h_))
    for dx in (-w_ / 2, 0, w_ / 2): m.box('white', (x + dx, y + s * .07, .3 + h_ / 2), (.14, .06, h_))
    for z in (.37, .3 + h_): m.box('white', (x, y + s * .07, z), (w_ + .14, .06, .14))
    for k in (-1, 1): L3 = math.hypot(w_ / 2, h_); tube(m, 'white', (x + k * w_ / 2, y + s * .08, .35), (x, y + s * .08, .25 + h_), .05, 4)
door(-d / 2 - .06, 0, 4.2, 3.3, -1); door(d / 2 + .06, 0, 3.4, 3.1, 1); m.box('dark', (0, -d / 2 - .03, h + 1.1), (1.3, .1, 1.3)); [m.box('white', (dx, -d / 2 - .09, h + 1.1), (.12, .06, 1.5)) for dx in (-.7, .7)]; [m.box('white', (0, -d / 2 - .09, h + 1.1 + dz), (1.5, .06, .12)) for dz in (-.7, .7)]
for sx in (-1, 1):
    m.box('white', (sx * (w / 2), -d / 2, 2.1), (.2, .2, 3.7)); m.box('white', (sx * (w / 2), d / 2, 2.1), (.2, .2, 3.7))
    for k in range(4): y = -d / 2 + d * (k + .5) / 4; m.box('white', (sx * (w / 2 + .02), y, 2.2), (.1, 1.25, 1.05)); m.box('pane', (sx * (w / 2 + .05), y, 2.2), (.1, 1.05, .85)); m.box('white', (sx * (w / 2 + .1), y, 2.2), (.05, .06, .9))
for y in (-3.4, 3.4): m.cyl('sheet', (0, y, h + 3.95), .42, .7, 'Z', 18); m.cyl('gsheet', (0, y, h + 4.4), .6, .12, 'Z', 18); sph(m, 'gsheet', (0, y, h + 4.45), .5, .5, 3)
m.save('PC Barn')
m = M()   # tractor
for x in (-.88, .88): wheel(m, x, 1.05, .86, .46); wheel(m, x * .86, -1.45, .46, .3)
for sx in (-1, 1): loft(m, 'tractor', [[(sx * .62 + dx, 1.05 + 1.0 * math.cos(a), .9 + 1.0 * math.sin(a)) for dx in (-.0, .5 * sx)] for a in [R(20 + 14 * k) for k in range(11)]], False)
loft(m, 'tractor', [[(-.4, y, .75), (-.42, y, hh - .18), (-.26, y, hh), (.26, y, hh), (.42, y, hh - .18), (.4, y, .75)] for y, hh in ((-2.15, 1.42), (-1.9, 1.52), (-1.0, 1.6), (-.15, 1.64))])
m.box('dark', (0, -2.17, 1.1), (.66, .05, .55)); [m.cyl('white', (x, -2.2, 1.28), .08, .05, 'Y', 14) for x in (-.22, .22)]; m.box('dark', (0, -.3, .68), (.62, 3.4, .36)); m.box('dark', (0, 1.0, .85), (1.1, 1.1, .5))
for x in (-.62, .62):
    for y in (-.1, 1.45): tube(m, 'tractor', (x, y, 1.0), (x * .92, y + (.1 if y < 0 else -.1), 2.5), .045, 8)
m.box('pane', (0, -.06, 1.95), (1.18, .03, .95), 0, R(-4)); m.box('pane', (0, 1.4, 1.95), (1.18, .03, .95), 0, R(4)); [m.box('pane', (x, .67, 1.95), (.03, 1.35, .95)) for x in (-.6, .6)]; m.box('tractor', (0, .67, 2.55), (1.45, 1.85, .12)); m.box('white', (0, .67, 2.63), (1.2, 1.6, .06))
tube(m, 'dark', (.3, -1.1, 1.55), (.3, -1.1, 2.35), .05, 12); m.box('dark', (0, 2.0, .6), (.5, .5, .1)); m.save('PC Tractor')
m = M()   # round bales, two on the ground rows and one on top
def bale(x, y, z, rz=0):
    r_ = .72; m.cyl('hay', (x, y, z + r_), r_, 1.35, 'X', 28); [m.cyl('cream', (x + dx, y, z + r_), r_ + .008, .05, 'X', 28) for dx in (-.4, 0, .4)]
for x in (-1.45, 0, 1.45):
    for y in (-.74, .74): bale(x, y, 0)
bale(-.72, 0, 1.24); bale(.74, 0, 1.24); m.save('PC Hay bales')

# ---- waterside
m = M()   # pier section: joists, separate deck boards, round piles that reach the bed
for k in range(20): m.box('wood', (0, -2 + .1 + k * .2, .74), (2.4, .185, .07))
for x in (-.95, .95): m.box('wood', (x, 0, .62), (.14, 4, .18)); m.cyl('wood', (x * 1.16, -1.2, -.9), .13, 3.9, 'Z', 14); m.cyl('white', (x * 1.16, -1.2, 1.06), .135, .06, 'Z', 14)
for x in (-1.17, 1.17): m.box('wood', (x, 0, .8), (.07, 4, .08))
m.save('PC Pier')
def deck(w, d, name, extra):
    m = M()
    for k in range(int(d / .2)): m.box('wood', (0, -d / 2 + .1 + k * .2, .74), (w, .185, .07))
    for x in (-w / 2 + .3, 0, w / 2 - .3):
        m.box('wood', (x, 0, .62), (.14, d, .18)); [m.cyl('wood', (x, y, -.9), .13, 3.2, 'Z', 14) for y in (-d / 2 + .4, d / 2 - .4)]
    extra(m, w, d); m.save(name)
def rail(m, w, d, sides):
    for x0, y0, x1, y1 in sides:
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 1.5))
        for k in range(n + 1): t = k / n; m.box('wood', (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.28), (.09, .09, 1.05))
        tube(m, 'wood', (x0, y0, 1.82), (x1, y1, 1.82), .05, 8); [tube(m, 'steel', (x0, y0, z), (x1, y1, z), .012, 6) for z in (1.05, 1.3, 1.55)]
def ex1(m, w, d):
    for x in (-2.7, 2.7): m.cyl('wood', (x, -1.7, .4), .16, 2.6, 'Z', 14); m.cyl('white', (x, -1.7, 1.72), .165, .08, 'Z', 14)
    m.box('white', (2.2, 1.2, 1.25), (.3, .3, 1.0)); m.box('trim', (2.2, 1.2, 1.8), (.36, .36, .14)); m.box('wood', (-1.6, 1.4, 1.2), (1.6, .4, .06)); [m.box('steel', (x, 1.4, .98), (.06, .36, .42)) for x in (-2.2, -1.0)]
deck(6, 4, 'PC Pier end', ex1)
def ex2(m, w, d):
    a, b = w / 2 - .08, d / 2 - .08; rail(m, w, d, [(-a, -b, a, -b), (-a, -b, -a, b), (a, -b, a, b), (-a, b, -1.3, b), (1.3, b, a, b)])
    for x in (-1.5, 1.5): m.box('wood', (x, -1.2, 1.22), (1.7, .42, .07)); m.box('wood', (x, -.98, 1.5), (1.7, .05, .3)); [m.box('steel', (x + dx, -1.2, .98), (.06, .36, .44)) for dx in (-.65, .65)]
deck(6, 5, 'PC Deck', ex2)
def hull(m, L, B, H, c='hull', stern=.82, n=14, draft=.45, trim='trim'):   # bow at -Y; sheer rises to the bow, flared sides, real curve
    S = []; T = []
    for k in range(n + 1):
        t = k / n; y = L / 2 - L * t; b = B / 2 * (stern + (1 - stern) * math.sin(min(1, t / .45) * math.pi / 2)) if t < .45 else B / 2 * max(.012, (1 - ((t - .45) / .55) ** 2.3)); top = H * (.86 + .34 * t * t); kz = -draft + (draft + H * .55) * max(0, (t - .72) / .28) ** 2
        S.append([(-b, y, top), (-b * .96, y, top * .55), (-b * .72, y, kz * .35), (0, y, kz), (b * .72, y, kz * .35), (b * .96, y, top * .55), (b, y, top)]); T.append((b, y, top))
    loft(m, c, S); 
    for s_ in (-1, 1): loft(m, trim, [[(s_ * b * 1.012, y, z + .0), (s_ * b * 1.012, y, z - .1), ] for b, y, z in T], False)
    return T
def shell(m, T, inset, drop, c):   # deck or cockpit floor that follows the hull outline
    pts = [(-max(0, b - inset), y, z - drop) for b, y, z in T] + [(max(0, b - inset), y, z - drop) for b, y, z in T[::-1]]; quad(m, c, pts[::-1])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boats.py')).read())
m = M(); m.cyl('dark', (0, 0, .04), .24, .08, 'Z', 20); m.cyl('dark', (0, 0, .3), .13, .5, 'Z', 20); m.cyl('dark', (0, 0, .6), .22, .14, 'Z', 20); sph(m, 'dark', (0, 0, .66), .2, .5, 3); m.save('PC Bollard')
def boulder(m, x, y, r_, s_, seed):
    v0 = len(m.bm.verts); res = bmesh.ops.create_icosphere(m.bm, subdivisions=3, radius=r_); q = random.Random(seed); ds = [(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(.62, .95)) for _ in range(11)]   # a ball cut by planes: worn, irregular faces
    for v in res['verts']:
        for n_, k in ds:
            e = v.co.dot(n_) - r_ * k
            if e > 0: v.co -= n_ * e * .9
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation((x, y, r_ * .28)) @ Matrix.Rotation(seed, 4, 'Z') @ Matrix.Diagonal((1.15, .95, s_, 1)), verts=res['verts']); i = m.mi('rock')
    uvl = m.bm.loops.layers.uv.get('UVMap') or m.bm.loops.layers.uv.new('UVMap'); ti = m.mi('tex')   # one continuous wrap from above, so no facet shows a seam
    for f in {f for v in res['verts'] for f in v.link_faces}:
        f.material_index = ti; f.smooth = True
        for l in f.loops: c = l.vert.co; l[uvl].uv = reg_uv('mossrock', max(0, min(1, .5 + (c.x - x + c.z * .35) / 2.4)), max(0, min(1, .5 + (c.y - y + c.z * .5) / 2.4)))
m = M(); [boulder(m, *a) for a in ((-.9, .1, .78, .75, 1), (.45, -.25, .62, .8, 2), (1.25, .35, .42, .8, 3), (-.1, .75, .36, .7, 4), (-1.45, -.7, .3, .7, 5))]; [tuft(m, 'grass', x, y, 0, .5, .5, 2, x) for x, y in ((.05, .3), (-1.5, .6), (1.0, -.6))]; m.save('PC Rocks')
m = M(); r = random.Random(4); [tuft(m, 'reeds' if k % 3 else 'grass', r.uniform(-1.35, 1.35), r.uniform(-.85, .85), -.15, .8, 1.1 + r.random() * .7, 2, r.random() * 3) for k in range(26)]; m.save('PC Reeds')

# ---- beach
def beachset(c1, c2, name):
    m = M()
    for x in (-.85, .85): lounger(m, x, -.1, 0, 'white', c1 if x > 0 else c2); m.box('white', (x, .75, .42), (.5, .3, .02))   # feet to -y, the side that looks at the water
    m.cyl('white', (0, -.35, 1.2), .028, 2.4, 'Z', 10); dome(m, (c1, 'white'), 0, -.35, 2.25, 1.35, .45, 14); m.cyl('wood', (0, .35, .42), .26, .04, 'Z', 18); m.cyl('wood', (0, .35, .2), .04, .42, 'Z', 8); m.box(c2, (-.1, -1.15, .02), (.8, .5, .02), .2); m.save(name)
beachset('red', 'sun', 'PC Beach set'); beachset('aqua', 'cream', 'PC Beach set blue'); beachset('sun', 'orange', 'PC Beach set yellow')
m = M()   # lifeguard station on stilts with a ramp
for x in (-1.0, 1.0):
    for y in (-.6, 1.2): m.cyl('white', (x, y, .8), .07, 1.6, 'Z', 10)
m.box('plank', (0, .3, 1.62), (2.5, 2.4, .1)); m.box('red', (0, .65, 2.5), (1.7, 1.5, 1.7)); m.box('white', (0, -.11, 2.75), (1.4, .06, .8)); m.box('pane', (0, -.14, 2.75), (1.2, .06, .62)); m.box('gsheet', (0, .5, 3.45), (2.3, 2.3, .1), 0, R(6)); [tube(m, 'white', (x, -.85, 1.65), (x, -.85, 2.55), .035, 8) for x in (-1.2, 0, 1.2)]; tube(m, 'white', (-1.2, -.85, 2.55), (1.2, -.85, 2.55), .035, 8)
for k in range(9): m.box('plank', (.75, -.95 - .085 * k, 1.5 - .17 * k), (.8, .2, .05))
m.cyl('orange', (-.55, -.17, 2.2), .24, .08, 'Y', 20); tube(m, 'steel', (.95, 1.3, 3.4), (.95, 1.3, 4.6), .02, 8); m.box('sun', (1.25, 1.3, 4.4), (.6, .02, .38)); m.save('PC Lifeguard')
m = M(); [tube(m, 'sun', (x, 0, 0), (x, 0, 2.5), .05, 12) for x in (-4.6, 4.6)]; [tube(m, 'white', (-4.6, 0, z), (4.6, 0, z), .018, 6) for z in (1.5, 2.43)]
for k in range(47): tube(m, 'dark', (-4.6 + .2 * k, 0, 1.5), (-4.6 + .2 * k, 0, 2.43), .005, 3)
[tube(m, 'dark', (-4.6, 0, 1.5 + .155 * k), (4.6, 0, 1.5 + .155 * k), .005, 3) for k in range(1, 6)]; m.save('PC Volleyball')
m = M()
for k, c in enumerate(('aqua', 'red', 'sun')):
    x = -2.15 + 2.15 * k; m.box('plank', (x, 0, .12), (2.0, 2.3, .1)); m.box(c, (x, .15, 1.25), (1.8, 1.9, 2.2)); quad(m, c, [(x - .9, -.8, 2.35), (x + .9, -.8, 2.35), (x, -.8, 3.1)]); quad(m, c, [(x + .9, 1.1, 2.35), (x - .9, 1.1, 2.35), (x, 1.1, 3.1)])
    for sx in (-1, 1): r_ = bmesh.ops.create_cube(m.bm, size=1.0)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation((x + sx * .5, .1, 2.76)) @ Matrix.Rotation(sx * R(39.8), 4, 'Y') @ Matrix.Diagonal((1.35, 2.3, .07, 1)), verts=r_); i = m.mi('plank'); [setattr(f, 'material_index', i) for f in {f for v in r_ for f in v.link_faces}]
    m.box('white', (x, -.82, 1.15), (.9, .05, 1.95)); [m.box(c, (x + dx, -.86, 1.15), (.12, .03, 1.8)) for dx in (-.3, 0, .3)]; [m.box('white', (x + sx * .87, -.8, 1.25), (.1, .06, 2.2)) for sx in (-1, 1)]
m.save('PC Beach huts')

# ---- sports
def ring_line(m, x, y, r_, a0=0, a1=360, seg=40, z=.075, w=.1):
    for k in range(seg):
        a, b = R(a0 + (a1 - a0) * k / seg), R(a0 + (a1 - a0) * (k + 1) / seg); quad(m, 'line', [(x + (r_ - w) * math.cos(a), y + (r_ - w) * math.sin(a), z), (x + r_ * math.cos(a), y + r_ * math.sin(a), z), (x + r_ * math.cos(b), y + r_ * math.sin(b), z), (x + (r_ - w) * math.cos(b), y + (r_ - w) * math.sin(b), z)])
def rect_line(m, x0, y0, x1, y1, z=.07, w=.1):
    for x in (x0, x1): m.box('line', (x, (y0 + y1) / 2, z), (w, abs(y1 - y0) + w, .01))
    for y in (y0, y1): m.box('line', ((x0 + x1) / 2, y, z), (abs(x1 - x0) + w, w, .01))
m = M()
for i in range(10):
    m.box('pitch2' if i % 2 else 'pitch', (-18 + 4 * i, 0, -.19), (4, 25, .5))
rect_line(m, -19.2, -11.7, 19.2, 11.7); m.box('line', (0, 0, .07), (.1, 23.4, .01)); ring_line(m, 0, 0, 3.6); m.cyl('line', (0, 0, .07), .16, .01, 'Z', 16)
for s_ in (-1, 1): rect_line(m, s_ * 19.2, -6.2, s_ * 12.6, 6.2); rect_line(m, s_ * 19.2, -3.2, s_ * 16.6, 3.2); m.cyl('line', (s_ * 14.2, 0, .07), .14, .01, 'Z', 16); ring_line(m, s_ * 14.2, 0, 3.0, 122 if s_ > 0 else -58, 238 if s_ > 0 else 58, 20)
m.save('PC Pitch')
m = M(); m.box('tarmac', (0, 0, -.19), (15, 24, .5)); m.box('courtblue', (0, 0, .062), (13, 22, .01)); rect_line(m, -6.5, -11, 6.5, 11, .072); m.box('line', (0, 0, .072), (13, .08, .01)); ring_line(m, 0, 0, 1.8)
for s_ in (-1, 1): m.box('courtred', (0, s_ * 8.4, .068), (4.4, 5.2, .01)); rect_line(m, -2.2, s_ * 5.8, 2.2, s_ * 11, .076); ring_line(m, 0, s_ * 5.8, 1.8, 0, 360, 32, .079); ring_line(m, 0, s_ * 9.8, 6.0, 0 if s_ < 0 else 180, 180 if s_ < 0 else 360, 32)
m.save('PC Court')
m = M()
for k in range(4): m.box('sheet', (0, -1.05 + .7 * k, .35 + .38 * k), (8, .68, .06)); m.box('blue', (0, -1.1 + .7 * k, .62 + .38 * k), (8, .3, .05)); m.box('steel', (0, -.75 + .7 * k, .18 + .38 * k), (8, .04, .36))
for x in (-3.9, -1.3, 1.3, 3.9): tube(m, 'steel', (x, -1.3, .1), (x, 1.3, 1.5), .04, 8); tube(m, 'steel', (x, 1.3, 0), (x, 1.3, 2.7), .04, 8)
tube(m, 'steel', (-3.9, 1.3, 2.7), (3.9, 1.3, 2.7), .04, 8); tube(m, 'steel', (-3.9, 1.3, 2.2), (3.9, 1.3, 2.2), .03, 8); m.save('PC Stand')
m = M(); W2, H2 = 2.5, 2.1
for x in (-W2, W2): tube(m, 'white', (x, -.7, 0), (x, -.7, H2), .06, 14); tube(m, 'steel', (x, -.7, H2), (x, .1, H2), .03, 8); tube(m, 'steel', (x, .1, H2), (x, .75, .05), .03, 8); tube(m, 'steel', (x, -.7, .04), (x, .75, .04), .03, 8)
tube(m, 'white', (-W2 - .06, -.7, H2), (W2 + .06, -.7, H2), .06, 14); tube(m, 'steel', (-W2, .75, .04), (W2, .75, .04), .03, 8)
for k in range(26): x = -W2 + .2 * k; tube(m, 'white', (x, .1, H2), (x, .75, .05), .007, 3)
for k in range(11): t = k / 10; tube(m, 'white', (-W2, .1 + .65 * t, H2 - 2.05 * t), (W2, .1 + .65 * t, H2 - 2.05 * t), .007, 3)
m.save('PC Goal')

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places2.py')).read())

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trucks.py')).read())

# ---- walls and stairs, retail parks: each starts from this file's helpers in its own namespace
for f_ in ('terraces.py', 'retail.py'): p_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), f_); exec(compile(open(p_).read(), p_, 'exec'), {'__file__': p_, '__name__': f_})
