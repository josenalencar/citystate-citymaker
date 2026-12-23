# shore.py -- a boatyard (boats ashore on stands, travel lift, rack shed), a beach house with toilets and showers, a golf clubhouse and a row of driving-range bays.
# Front -Y, pivot at base centre. Boats are our own ones from boats.py, lifted out of the water.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
M.split = True   # no texture is stretched over a face larger than itself
_b = open(os.path.join(_d, 'boats.py')).read(); exec(_b[:_b.index('for fn in (sailboat')])
_p = open(os.path.join(_d, 'places2.py')).read(); _i = _p.index('def window('); exec(_p[_i:_p.index('m = M(); w, d, h = 7.4', _i)])
_save = M.save
def grab(fn, far=False):   # build a boat without writing it
    got = []; M.save = lambda s, name, far=False: got.append(s); FAR[0] = far; fn(far); M.save = _save; FAR[0] = False; return got[0]
def add(m, b, T):   # copy one model into another
    mats = [m.mi(c) for c in b.mats]; new = {v: m.bm.verts.new(T @ v.co) for v in b.bm.verts}
    for f in b.bm.faces:
        try: g = m.bm.faces.new([new[v] for v in f.verts])
        except ValueError: continue
        g.material_index = mats[f.material_index]; g.smooth = f.smooth
def T_(x, y, z, rz=0): return Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(R(rz), 4, 'Z')
def stand(m, sx, x, y, z):   # screw stand: pad against the hull, tripod below
    tube(m, 'steel', (sx * x, y, .05), (sx * (x - .22), y, z), .045, 8); m.box('signred', (sx * (x - .26), y, z + .02), (.1, .34, .3), 0); [tube(m, 'signblue', (sx * x, y, .75), (sx * x + a, y + b, .03), .03, 6) for a, b in ((.38 * sx, 0), (-.2 * sx, .34), (-.2 * sx, -.34))]
sail, motor, yac = grab(sailboat), grab(motorboat), grab(yacht)
def ashore(b, name, lift, half, ys, keel):
    m = M(); add(m, b, T_(0, 0, lift)); [stand(m, sx, half, y, lift - .02) for sx in (-1, 1) for y in ys]; [m.box('wood', (0, y, .15), (1.3, .3, .3)) for y in (-keel * .8, 0, keel * .8)]
    if keel > 1.2 and lift > 1.6: loft(m, 'antifoul', [[(x * t, y0 + (y1 - y0) * k, z) for x, k in ((0, 0), (.13, .3), (.13, .7), (0, 1), (-.13, .7), (-.13, .3), (0, 0))] for z, t, y0, y1 in ((.32, 1.3, -.95, .95), (.55, .9, -.95, .85), (lift - .3, 1, -1.35, .9))]); m.box('antifoul', (0, 3.3, lift - .75), (.09, .5, 1.1))
    else: [m.box('wood', (0, y, .45), (.35, .3, .4)) for y in (-keel * .8, 0, keel * .8)]
    if name == 'PC Boat ashore': [m.box('steel', (.95 + s * .2, 4.75, 1.45), (.05, .05, 2.9), 0, R(6)) for s in (-1, 1)]; [m.box('steel', (.95, 4.88 - q * .03, .3 + q * .32), (.42, .05, .04)) for q in range(9)]
    m.save(name)
ashore(sail, 'PC Boat ashore', 1.95, 1.35, (-1.9, .3, 2.6), 1.5); ashore(yac, 'PC Boat ashore 2', 1.25, 1.75, (-2.9, -.4, 2.2, 4.4), 3.2)
m = M(); add(m, motor, T_(0, 0, .98)); [m.box('steel', (sx * .55, .3, .5), (.09, 5.2, .12)) for sx in (-1, 1)]; [m.box('wood', (sx * .55, .5, .62), (.16, 3.8, .12)) for sx in (-1, 1)]; [tube(m, 'steel', (sx * .55, -2.3, .5), (0, -4.0, .5), .05, 8) for sx in (-1, 1)]; [m.box('steel', (0, y, .46), (1.9, .1, .1)) for y in (.6, 1.4, -1.6)]
[wheel(m, sx * 1.0, y, .32, .2) for sx in (-1, 1) for y in (.62, 1.36)]; [m.box('signred', (sx * 1.0, 1, .72), (.26, 1.6, .05)) for sx in (-1, 1)]; m.cyl('steel', (0, -3.6, .25), .05, .5, 'Z', 8); m.cyl('rubber', (0, -3.6, .1), .1, .07, 'X', 14); m.save('PC Boat trailer')
# travel lift: a steel portal on four tyres carrying a yacht in two slings; open at the front so that masts pass
m = M(); w, d, h = 6.4, 8.6, 7.4
for sx in (-1, 1):
    [rb(m, 'signblue', (sx * w / 2, y, h / 2 + .5), (.5, .5, h - .6), .05) for y in (-d / 2, d / 2)]; rb(m, 'signblue', (sx * w / 2, 0, 1.05), (.55, d + 1.2, .6), .05); rb(m, 'signblue', (sx * w / 2, 0, h + .1), (.5, d + .6, .6), .05); tube(m, 'signblue', (sx * w / 2, -d / 2, 5.2), (sx * w / 2, -d / 2 + 2, h), .11, 10); tube(m, 'signblue', (sx * w / 2, d / 2, 5.2), (sx * w / 2, d / 2 - 2, h), .11, 10)
    for y in (-d / 2, d / 2): [m.cyl('rubber', (sx * w / 2 + dx, y, .68), .68, .36, 'X', 28) for dx in (-.42, .42)]; [m.cyl('sun', (sx * w / 2 + dx, y, .68), .3, .38, 'X', 20) for dx in (-.42, .42)]
    for y in (-2.3, 2.3): m.box('steel', (sx * w / 2, y, h - .45), (.6, .9, .5)); m.cyl('dark', (sx * w / 2 - sx * .55, y, h - .5), .26, .3, 'X', 18); [tube(m, 'dark', (sx * (w / 2 - .6), y + e, h - .5), (sx * 1.95, y + e, 4.2), .022, 6) for e in (-.12, .12)]; m.box('dark', (sx * 1.86, y, 3.4), (.05, .3, 1.8)); m.box('dark', (sx * .95, y, 2.12), (1.95, .3, .06), 0) 
rb(m, 'signblue', (0, d / 2, h + .1), (w + .5, .6, .7), .05); rb(m, 'gel', (w / 2 + .75, d / 2 - 1.7, 2.1), (.9, 1.5, 1.5), .08); m.box('pane', (w / 2 + .75, d / 2 - 2.47, 2.4), (.7, .04, .7)); m.box('white', (0, d / 2 - .33, h + .1), (3.4, .03, .42)); rb(m, 'steel', (-w / 2 - .6, 1.6, 1.9), (.7, 2.0, 1.1), .06); [m.box('dark', (-w / 2 - .96, .9 + k * .3, 1.9), (.03, .16, .8)) for k in range(6)]; add(m, yac, T_(0, .2, 2.75)); m.save('PC Travel lift')
# rack shed: three storeys of motor boats behind an open front
fb = grab(motorboat, True); m = M(); w, d, h = 27, 13, 10.2; m.box('concrete', (0, -1.5, .06), (w + .6, d + 3.4, .16)); [m.box('seam', (s * w / 2, .3, h / 2), (.2, d - .6, h)) for s in (-1, 1)]; m.box('seam', (0, d / 2, h / 2), (w, .2, h)); rise = 1.7; sl = math.hypot(d / 2 + .5, rise * 1.08)
for s in (-1, 1): m.box('gsheet', (0, s * (d / 4 + .25), h + rise / 2 + .05), (w + 1, sl, .16), 0, R(-s * math.degrees(math.atan2(rise, d / 2)))); f = m.bm.faces.new([m.bm.verts.new(v) for v in ((s * w / 2, -d / 2, h), (s * w / 2, d / 2, h), (s * w / 2, 0, h + rise))]); f.material_index = m.mi('seam')
[m.box('pane', (-w / 2 + 3 + k * 4.2, s * d * .27, h + rise * .46 + .24), (1.2, d * .26, .06), 0, R(-s * math.degrees(math.atan2(rise, d / 2)))) for s in (-1, 1) for k in range(6)]; m.box('seam', (0, -d / 2 + .1, h - .45), (w, .2, 1.5)); m.box('signblue', (0, -d / 2 - .72, h - .1), (9.5, .12, 1.3)); m.box('steel', (0, -d / 2 - .7, h + .58), (9.6, .18, .06)); words(m, 'DRY STACK', 'white', 0, -d / 2 - .82, h - .1, .95); r = random.Random(97)
for k in range(8): x = -w / 2 + .3 + k * (w - .6) / 7; [m.box('signblue', (x, y, h / 2 - .2), (.2, .2, h - .5)) for y in (-d / 2 + .5, -.2)]
for j in range(3):
    z = .35 + j * 3.0; [m.box('sun', (0, y, z), (w - .6, .14, .2)) for y in (-d / 2 + .5, -.2)]
    for k in range(7):
        x = -w / 2 + .3 + (k + .5) * (w - .6) / 7; [m.box('wood', (x + e, -3.2, z + .16), (.16, 6.2, .12)) for e in (-.55, .55)]
        if r.random() < .84: add(m, fb, T_(x, -3.1, z + .58, 0))
m.save('PC Boat shed')
# beach house: toilets and changing rooms in boards, showers outside, deck with benches under a sail
m = M(); r = random.Random(98); w, d, h = 11, 5.4, 3.0; m.box('lum', (0, -1.1, .22), (w + 2.6, d + 4.6, .16)); [m.box('wood', (x, y, .07), (.2, .2, .3)) for x in (-6, -3, 0, 3, 6) for y in (-5.6 + 2.3, 0, 3)]; gw = 1.9
for sx in (-1, 1): m.box('clad', (sx * (gw / 2 + (w - gw) / 4), .6, .3 + h / 2), ((w - gw) / 2, d - 1, h)); m.box('white', (sx * (gw / 2 + .03 + (w - gw) / 4), .6, .3 + h), ((w - gw) / 2 + .1, d - .9, .14))
rise = 1.25; L2 = math.hypot(d / 2 + .7, rise * 1.2)
for s in (-1, 1): m.box('sheet', (0, .6 + s * (d / 4 + .1), h + .95), (w + 1.6, L2, .12), 0, R(-s * math.degrees(math.atan2(rise, d / 2 + .1)))); [quad(m, 'white', [(s * (w / 2 - .02), .6 - d / 2 + .5, h + .3), (s * (w / 2 - .02), .6 + d / 2 - .5, h + .3), (s * (w / 2 - .02), .6, h + .3 + rise)])]
m.box('sheet', (0, .6, h + .36 + rise), (w + 1.6, .5, .1)); f_ = .6 - (d - 1) / 2
for sx in (-1, 1):
    for k in range(3): x = sx * (1.7 + k * 1.35); m.box('signblue' if sx < 0 else 'teal', (x, f_ - .04, 1.35), (.95, .1, 2.05)); m.box('white', (x, f_ - .02, 1.4), (1.12, .07, 2.22)); m.box('white', (x, f_ - .1, 1.75), (.24, .03, .24))
    [m.box('pane', (sx * (1.7 + k * 1.35), .6 + (d - 1) / 2 + .03, 2.75), (.8, .06, .4)) for k in range(3)]
for k in range(3): x = 6.1; y = -2.6 + k * 1.3; tube(m, 'steel', (x, y, .3), (x, y, 2.5), .045, 10); tube(m, 'steel', (x, y, 2.5), (x - .4, y, 2.5), .035, 8); m.cyl('steel', (x - .4, y, 2.43), .13, .08, 'Z', 16); m.box('concrete', (x - .3, y, .33), (1.0, 1.0, .05))
for x in (-3.2, 0): m.box('wood', (x, -3.0, .74), (2.0, .45, .08)); [m.box('steel', (x + a, -3.0, .52), (.07, .4, .42)) for a in (-.8, .8)]
for sx in (-1, 1): X = sx * 6.6; [m.box('white', (X, y, .82), (.09, .09, 1.05)) for y in (-3.2, -1.8, -.4, 1.0, 2.3)] if sx < 0 else None
m.box('white', (-6.6, -.45, 1.34), (.12, 5.6, .08)); m.box('white', (-6.6, -.45, .86), (.06, 5.6, .06)); [m.box('lum', (0, -3.6 - .3 * k, .12 - .0 * k), (3, .3, .1)) for k in range(1)]; m.save('PC Beach house')
# golf clubhouse: long low house with cross gables, a veranda round the front and stone chimneys
def gab(m, cx, cy, w, d, h, rise, wall, roof, axis='X', over=.6):   # a gabled block, ridge along the axis
    m.box(wall, (cx, cy, h / 2), (w, d, h)); W, D = (w, d) if axis == 'X' else (d, w); a = math.degrees(math.atan2(rise, D / 2)); L2 = math.hypot(D / 2, rise) * (1 + over / (D / 2))
    for s in (-1, 1):
        k = (D / 2 + over) / 2; z = h + rise - rise * k / (D / 2) + .1
        if axis == 'X': m.box(roof, (cx, cy + s * k, z), (W + over * 2, L2, .18), 0, R(-s * a)); quad(m, wall, [(cx + s * W / 2, cy - D / 2, h), (cx + s * W / 2, cy + D / 2, h), (cx + s * W / 2, cy, h + rise)])
        else: v = bmesh.ops.create_cube(m.bm, size=1)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector((cx + s * k, cy, z))) @ Matrix.Rotation(R(s * a), 4, 'Y') @ Matrix.Diagonal((L2, W + over * 2, .18, 1)), verts=v); i = m.mi(roof); [setattr(f, 'material_index', i) for f in {f for q in v for f in q.link_faces}]; quad(m, wall, [(cx - D / 2, cy + s * W / 2, h), (cx + D / 2, cy + s * W / 2, h), (cx, cy + s * W / 2, h + rise)])
m = M(); m.box('stone', (0, -1.6, -.04), (34, 17, .2)); gab(m, 0, 1.5, 30, 9, 3.9, 3.0, 'stucco3', 'roof'); gab(m, -9, .4, 8, 12.4, 4.3, 3.0, 'stucco3', 'roof', 'Y'); gab(m, 9.5, .4, 7, 12.4, 4.3, 2.7, 'stucco3', 'roof', 'Y')
for cx, ww in ((-9, 6.4), (9.5, 5.4)): glass(m, cx, -5.84, .3, ww, 3.2, 4, 'white'); m.box('ashlar', (cx, -5.86, .5), (ww + 1.5, .12, .55)); window(m, cx, -5.8, 5.4, 1.1, 1.0, 'y', -1)
glass(m, 0, -3.05, .3, 9.4, 2.9, 6, 'white'); m.box('roof', (.35, -4.5, 3.55), (11.6, 3.4, .14), 0, R(12)); [m.box('white', (x, -5.75, 1.7), (.2, .2, 3.0)) for x in (-4.6, -1.6, 1.4, 4.4)]; [m.box('ashlar', (x, -5.75, .55), (.5, .5, .75)) for x in (-4.6, -1.6, 1.4, 4.4)]
for x in (-13, -5.2 + 1, 0, 4.2, 13.5): window(m, x, 6.0, 2.2, 1.4, 1.5, 'y', 1)
for s in (-1, 1): [window(m, s * 15, y, 2.2, 1.4, 1.5, 'x', s) for y in (0, 3.4)]
for x in (-3.4, 4.6): m.box('ashlar', (x, 3.6, 5.2), (1.2, 1.2, 5.6)); m.box('stone', (x, 3.6, 8.05), (1.45, 1.45, .2)); [m.cyl('terracotta', (x + e, 3.6, 8.35), .16, .5, 'Z', 14) for e in (-.3, .3)]
for x in (-4.3, -1.4, 1.5, 4.4): table(m, x, -7.8, 1.0, 1.0); [chair(m, x + a, -7.8, -math.copysign(math.pi / 2, a), 'white') for a in (-.85, .85)]; umbrella(m, x, -7.8, 'signgreen', 1.35, 2.5)
[bush(m, x, -6.7, .5, seed=k) for k, x in enumerate((-13.6, -12.6, -5.5, 5.9, 13.2, 14.2))]; m.box('signgreen', (0, -5.95, 3.02), (4.6, .08, .5)); words(m, 'GOLF CLUB', 'white', 0, -6.0, 3.02, .4); m.save('PC Golf club')
# driving range: covered bays, each with a mat, a ball bucket and a divider
m = M(); n = 10; w = n * 2.6; m.box('concrete', (0, 0, .1), (w + .6, 5.4, .2)); m.box('clad', (0, 2.6, 1.6), (w, .16, 3.0)); [m.box('clad', (s * w / 2, .6, 1.6), (.16, 4.0, 3.0)) for s in (-1, 1)]; m.box('seam', (0, -.2, 3.42), (w + 1.2, 6.6, .18), 0, R(-6)); m.box('lum', (0, -.2, 3.3), (w + .8, 6.2, .06), 0, R(-6)); r = random.Random(99)
for k in range(n + 1): x = -w / 2 + k * 2.6; m.box('wood', (x, -2.3, 1.85), (.16, .16, 3.4)); 0 < k < n and m.box('white', (x, .3, .65), (.05, 2.6, .9))
for k in range(n):
    x = -w / 2 + (k + .5) * 2.6; m.box('signgreen', (x, -1.2, .225), (1.6, 1.6, .05)); m.box('dark', (x + .62, -1.2, .235), (.26, 1.5, .05)); m.cyl('signred' if k % 3 else 'sun', (x - 1.0, -.7, .36), .15, .3, 'Z', 16); m.box('white', (x, -2.55, 3.35), (.5, .05, .32)); 
    if r.random() < .5: m.box('wood', (x, 1.7, .6), (1.4, .4, .07)); [m.box('steel', (x + a, 1.7, .4), (.06, .35, .38)) for a in (-.55, .55)]
    if r.random() < .45: m.cyl('signblue' if k % 2 else 'dark', (x + .8, 1.0, .75), .15, .95, 'Z', 14); [tube(m, 'steel', (x + .8 + e, 1.0, 1.2), (x + .8 + e * 1.4, 1.02, 1.5), .014, 5) for e in (-.07, 0, .07)]
m.save('PC Range')
