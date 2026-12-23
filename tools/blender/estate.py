# estate.py -- clipped parterre, topiary, long pool and pergola for formal gardens; bird hide, lookout tower and visitor centre for reserves; market stalls and food trucks;
# barrier, ticket machine and chargers for car parks; transformer cabin for wind farms. Front -Y, pivot at base centre.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
M.split = True   # no texture is stretched over a face larger than itself
_p = open(os.path.join(_d, 'places2.py')).read(); _i = _p.index('def window('); exec(_p[_i:_p.index('m = M(); w, d, h = 7.4', _i)])
PAL.update({'pondw': (.07, .17, .17), 'fruitg': (.36, .52, .24), 'fruito': (.78, .42, .16)})
_clump = clump
def clump(m, reg, x, y, z, size, *a): _clump(m, reg, x, y, z, size * (.42 if reg in BLOOMS else 1), *a)   # one bloom per sprite: keep it flower-sized
def turned(m, c, x, y, prof, seg=20, smooth=True):   # a shape turned on a lathe: prof = [(radius, z), ...]
    R0 = [[m.bm.verts.new((x + r_ * math.cos(6.28319 * i / seg), y + r_ * math.sin(6.28319 * i / seg), z)) for i in range(seg)] for r_, z in prof]
    for a, b in zip(R0, R0[1:]):
        for i in range(seg): f = m.bm.faces.new([a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]]); f.material_index = m.mi(c); f.smooth = smooth
    f = m.bm.faces.new(R0[-1]); f.material_index = m.mi(c)
def ball(m, c, x, y, z, r_, sub=2):
    vs = bmesh.ops.create_icosphere(m.bm, subdivisions=sub, radius=r_)['verts']; bmesh.ops.translate(m.bm, vec=Vector((x, y, z)), verts=vs); q = m.mi(c); [(setattr(f, 'material_index', q), setattr(f, 'smooth', True)) for f in {f for v in vs for f in v.link_faces}]
def cone(m, x, y, r_=.55, h=1.9, z=0): turned(m, 'hedge', x, y, seg=40, prof=[(r_ * .84, z)] + [(max(.02, r_ * (1 - t) ** .8 * min(1, .86 + t * 2.2) * (1 + .012 * math.sin(t * 40))), z + .04 + t * (h - .04)) for t in [k / 18 for k in range(19)]])
def arc_hedge(m, x, y, r_, a0, a1, w=.42, h=.5, n=12):
    for k in range(n):
        a, b = R(a0 + (a1 - a0) * k / n), R(a0 + (a1 - a0) * (k + 1) / n); P = [(x + q * math.cos(t), y + q * math.sin(t)) for q, t in ((r_ - w / 2, a), (r_ + w / 2, a), (r_ + w / 2, b), (r_ - w / 2, b))]
        quad(m, 'hedge', [(px, py, h) for px, py in P]); quad(m, 'hedge', [(*P[1], 0), (*P[2], 0), (*P[2], h), (*P[1], h)]); quad(m, 'hedge', [(*P[3], 0), (*P[0], 0), (*P[0], h), (*P[3], h)])
        if k == 0: quad(m, 'hedge', [(*P[0], 0), (*P[1], 0), (*P[1], h), (*P[0], h)])
        if k == n - 1: quad(m, 'hedge', [(*P[2], 0), (*P[3], 0), (*P[3], h), (*P[2], h)])
def gable(m, c, w, d, z, r_, t=.14, x0=0, y0=0, over=.5):   # pitched roof, ridge along X, with its two gable ends closed by the caller
    a = math.atan2(r_, d / 2); L = (d / 2 + over) / math.cos(a)
    for s in (-1, 1): m.box(c, (x0, y0 + s * (d / 2 + over) / 2, z + r_ - (d / 2 + over) / 2 * math.tan(a)), (w + 2 * over, L, t), 0, -s * a)
    m.box('steel', (x0, y0, z + r_ + t * .6), (w + 2 * over, .3, .08))

# parterre: a clipped square with a ring and a cross, flowers in every compartment, cones at the corners, an urn in the middle. 9 x 9 m
for name, pal in (('PC Parterre', ('roses', 'whitefl')), ('PC Parterre 2', ('bluefl', 'yellowfl'))):
    m = M(); s = 4.2; m.box('gravel', (0, 0, -.1), (9, 9, .26)); m.box('mulch', (0, 0, .03), (2 * s, 2 * s, .1))
    for e in (-1, 1): m.box('hedge', (0, e * s, .28), (2 * s + .44, .44, .56)); m.box('hedge', (e * s, 0, .28), (.44, 2 * s - .44, .56))
    arc_hedge(m, 0, 0, 1.75, 0, 360, .4, .5, 32)
    for a in range(0, 360, 90): c_, s_ = math.cos(R(a)), math.sin(R(a)); m.box('hedge', (c_ * 2.97, s_ * 2.97, .24), (2.05, .4, .48), R(a))
    for a in (45, 135, 225, 315): arc_hedge(m, s * math.copysign(1, math.cos(R(a))), s * math.copysign(1, math.sin(R(a))), 1.7, a + 135 + 5, a + 225 - 5, .34, .42, 8)
    for i, a in enumerate((45, 135, 225, 315)):
        cx, cy = math.copysign(2.35, math.cos(R(a))), math.copysign(2.35, math.sin(R(a))); plants(m, cx, cy, 2.1, 2.1, .08, 30 + i, 44, (pal[i % 2],), False, (.42, .58)); qx, qy = math.copysign(3.45, cx), math.copysign(3.45, cy); plants(m, qx, qy, 1.0, 1.0, .08, 60 + i, 13, (pal[(i + 1) % 2],), False, (.36, .48)); cone(m, math.copysign(s, cx), math.copysign(s, cy), .5, 1.75)
    for a in range(0, 360, 60): plants(m, 1.05 * math.cos(R(a)), 1.05 * math.sin(R(a)), .7, .7, .08, 80 + a, 8, (pal[1],), False, (.34, .46))
    turned(m, 'ashlar', 0, 0, [(.42, .05), (.42, .22), (.3, .28), (.22, .5), (.2, .8), (.3, .86), (.16, .95), (.2, 1.02), (.46, 1.28), (.54, 1.5), (.58, 1.54), (.5, 1.56)], 24); plants(m, 0, 0, .7, .7, 1.5, 7, 7, (pal[0],), True, (.4, .55)); m.save(name)
# topiary: a tall spiral-like tier, a cone and balls on clipped bases
m = M(); m.box('hedge', (0, 0, .3), (1.3, 1.3, .6)); turned(m, 'wood', 0, 0, [(.07, .5), (.07, 2.5)], 12); [turned(m, 'hedge', 0, 0, [(max(.02, q * math.sin(math.pi * t / 14)), z - q * .86 * math.cos(math.pi * t / 14)) for t in range(15)], 36) for q, z in ((.66, 1.12), (.5, 1.95), (.35, 2.6))]; m.save('PC Topiary')
m = M(); cone(m, 0, 0, .85, 3.3); m.save('PC Topiary cone')
# long pool with stone rim, water lilies, a jet at each end. 20 x 6 m
m = M(); w, d = 19, 5; m.box('ashlar', (0, 0, -.08), (w + 1.4, d + 1.4, .22)); [m.box('ashlar', (0, s * d / 2, .2), (w + .5, .5, .42)) for s in (-1, 1)]; [m.box('ashlar', (s * w / 2, 0, .2), (.5, d, .42)) for s in (-1, 1)]; m.box('pondw', (0, 0, .15), (w - .4, d - .4, .1)); r = random.Random(5)
for k in range(46):
    x, y = r.choice((-1, 1)) * r.uniform(1.2, 6.2), r.uniform(-1.9, 1.9); rr = r.uniform(.14, .27); m.cyl('leaf', (x, y, .212), rr, .012, 'Z', 14)
    if k % 6 == 0:
        for a in range(0, 360, 45): tube(m, 'white' if k % 12 else 'pink', (x, y, .22), (x + .11 * math.cos(R(a)), y + .11 * math.sin(R(a)), .33), .028, 5)
for x in (-7.9, 0, 7.9):
    turned(m, 'ashlar', x, 0, [(.5, .1), (.5, .3), (.2, .36), (.16, .62), (.5, .8), (.56, .86)], 20)
    for a in range(0, 360, 30):
        pts = [(x + (.05 + .36 * t) * math.cos(R(a)), (.05 + .36 * t) * math.sin(R(a)), .86 + 1.5 * t * (1 - t) * 1.6 + .1 * (1 - t)) for t in (0, .25, .5, .75, 1)]; [tube(m, 'white', p, q, .012, 5) for p, q in zip(pts, pts[1:])]
for x in (-w / 2, w / 2):
    for y in (-d / 2, d / 2): turned(m, 'terracotta', x, y, [(.2, .41), (.26, .5), (.34, .85), (.38, .9)], 18); ball(m, 'hedge', x, y, 1.2, .42, 2)
m.save('PC Long pool')
# pergola with climbing plants over two benches. 12 x 3.6 m
m = M(); L_ = 12; m.box('pavers' if 'pavers' in PAL else 'stone', (0, 0, -.04), (L_ + .6, 3.6, .2)); r = random.Random(9)
for i in range(5):
    x = -L_ / 2 + .4 + i * (L_ - .8) / 4
    for s in (-1, 1): m.box('ashlar', (x, s * 1.4, .35), (.5, .5, .66)); m.box('white', (x, s * 1.4, 1.65), (.24, .24, 2.0)); m.box('white', (x, s * 1.4, 2.62), (.34, .34, .08))
for s in (-1, 1): m.box('white', (0, s * 1.4, 2.75), (L_ + .3, .12, .22))
for k in range(21): m.box('white', (-L_ / 2 + .1 + k * (L_ - .2) / 20, 0, 2.93), (.09, 3.7, .18))
for i in range(5):
    x = -L_ / 2 + .4 + i * (L_ - .8) / 4
    for s in (-1, 1):
        for k in range(5): clump(m, 'vine' if k % 2 else 'leafy1', x + r.uniform(-.1, .1), s * 1.4 + r.uniform(-.1, .1), .8 + k * .45, .75, 3, 30, r.random() * 6)
for k in range(44): clump(m, r.choice(('vine', 'leafy1', 'leafy2', 'purple' if k % 3 else 'whitefl')), r.uniform(-5.8, 5.8), r.uniform(-1.6, 1.6), 3.05 + r.uniform(-.05, .15), r.uniform(.8, 1.2), 3, 60, r.random() * 6)
for x in (-2.8, 2.8): m.box('wood', (x, 1.0, .46), (1.9, .46, .06)); m.box('wood', (x, 1.24, .78), (1.9, .05, .36)); [m.box('iron', (x + e * .8, 1.02, .24), (.06, .44, .42)) for e in (-1, 1)]
m.save('PC Pergola')

# bird hide: timber cabin on short posts, viewing slots to the front, ramp behind. 6 x 4 m
m = M(); w, d, z, h = 6, 3, .5, 2.3; [m.cyl('wood', (x, y, .15), .11, .9, 'Z', 12) for x in (-2.7, 0, 2.7) for y in (-1.3, 1.3)]; m.box('wood', (0, 0, z), (w + .3, d + .3, .14)); fy = -d / 2
m.box('clad', (0, fy, z + .55), (w, .12, 1.0)); m.box('clad', (0, fy, z + 1.9), (w, .12, .85)); [m.box('clad', (x, fy, z + 1.25), (.34, .12, .5)) for x in (-2.83, -.94, .94, 2.83)]; m.box('dark', (0, fy + .35, z + 1.25), (w - .2, .05, .6)); m.box('wood', (0, fy - .12, z + 1.02), (w, .3, .06))
for x in (-1.88, 0, 1.88): m.box('clad', (x, fy - .22, z + 1.62), (1.45, .05, .42), 0, R(-62))
[m.box('clad', (s * w / 2, 0, z + h / 2), (.12, d, h)) for s in (-1, 1)]; m.box('clad', (-.8, d / 2, z + h / 2), (w - 1.6, .12, h)); m.box('clad', (2.85, d / 2, z + h / 2), (.3, .12, h)); m.box('dark', (2.2, d / 2 - .1, z + 1.05), (1.1, .06, 2.1)); m.box('seam', (0, .05, z + h + .22), (w + .9, d + 1.1, .12), 0, R(-7)); [quad(m, 'clad', [(s * (w / 2 + o), -d / 2, z + h - .05), (s * (w / 2 + o), d / 2, z + h - .05), (s * (w / 2 + o), d / 2, z + h + .0), (s * (w / 2 + o), -d / 2, z + h + .36)][::s * k]) for s in (-1, 1) for o, k in ((.05, 1), (-.05, -1))]; m.box('clad', (0, -d / 2, z + h + .17), (w, .12, .36))
for k in range(4): m.box('wood', (2.2, d / 2 + .55 + k * .7, z - .02 - k * .13), (1.4, .72, .1), 0, R(-10.5))
for s in (-1, 1): tube(m, 'wood', (2.2 + s * .68, d / 2 + .3, z + 1.0), (2.2 + s * .68, d / 2 + 3.0, .95), .045, 8); [tube(m, 'wood', (2.2 + s * .68, y, .02), (2.2 + s * .68, y, zz), .05, 8) for y, zz in ((d / 2 + .3, z + 1.0), (d / 2 + 1.6, 1.22), (d / 2 + 3.0, .95))]
m.save('PC Bird hide')
# lookout tower: braced timber frame, three flights, roofed deck. 5.4 x 5.4, 11.6 m high
m = M(); s0, s1, H = 2.4, 1.75, 8.4; at = lambda e, f, z: (e * (s0 + (s1 - s0) * z / H), f * (s0 + (s1 - s0) * z / H), z); lv = [.1, 2.9, 5.7, H]
for e in (-1, 1):
    for f in (-1, 1): m.box('ashlar', (e * s0, f * s0, .1), (.7, .7, .4)); tube(m, 'wood', at(e, f, 0), at(e, f, H), .17, 12); tube(m, 'wood', at(e, f, H), (e * s1, f * s1, H + 2.5), .12, 10)
for a, b in zip(lv, lv[1:]):
    for f in (-1, 1): tube(m, 'wood', at(-1, f, a), at(1, f, b), .07, 8); tube(m, 'wood', at(1, f, a), at(-1, f, b), .07, 8); tube(m, 'wood', at(f, -1, a), at(f, 1, b), .07, 8)
    for f in (-1, 1): tube(m, 'wood', at(-1, f, b), at(1, f, b), .1, 8); tube(m, 'wood', at(f, -1, b), at(f, 1, b), .1, 8)
for i, (a, b) in enumerate(zip(lv, lv[1:])):
    sg = -1 if i % 2 else 1; y = .55 * sg; n = 14
    for k in range(n): t = (k + .5) / n; m.box('wood', (sg * (-1.25 + 2.5 * t), y, a + (b - a) * (k + 1) / n), (.3, .95, .05))
    for e in (-1, 1): tube(m, 'lum', (sg * -1.35, y + e * .5, a), (sg * 1.25, y + e * .5, b), .06, 8); tube(m, 'lum', (sg * -1.35, y + e * .5, a + 1), (sg * 1.25, y + e * .5, b + 1), .035, 8); [tube(m, 'lum', (sg * (-1.35 + 2.6 * t), y + e * .5, a + (b - a) * t), (sg * (-1.35 + 2.6 * t), y + e * .5, a + (b - a) * t + 1), .025, 6) for t in (0, .33, .66, 1)]
    if i < 2: m.box('wood', (sg * 1.6, 0, b), (.8, 2.6, .09))
D = 2.55; [m.box('wood', p, q) for p, q in (((0, -1.45, H + .1), (2 * D, 2.2, .12)), ((0, 1.75, H + .1), (2 * D, 1.6, .12)), ((-1.95, .3, H + .1), (1.2, 1.3, .12)), ((1.9, .3, H + .1), (1.3, 1.3, .12)))]
for e in (-1, 1):
    for z in (.4, .7, 1.1): m.box('lum', (0, e * D, H + .15 + z), (2 * D, .06, .1)); m.box('lum', (e * D, 0, H + .15 + z), (.06, 2 * D, .1))
    [m.box('lum', (e * D, -D + k * D / 2, H + .72), (.1, .1, 1.2)) for k in range(5)]; [m.box('lum', (-D + k * D / 2, e * D, H + .72), (.1, .1, 1.2)) for k in range(5)]
top = H + 2.5; q = 2.85
for k in range(4): a = math.pi / 4 + k * math.pi / 2; b = a + math.pi / 2; P = [(q * 1.414 * math.cos(t), q * 1.414 * math.sin(t), top) for t in (a, b)]; quad(m, 'seam', [P[0], P[1], (0, 0, top + 1.3)]); quad(m, 'lum', [P[1], P[0], (0, 0, top + .02)])
m.save('PC Lookout')
# visitor centre: two offset pitched wings in timber with a glazed gable, terrace, sign, bikes. 20 x 13 m
m = M(); m.box('stone', (0, -.8, -.04), (20, 13.4, .2)); w, d, h = 11, 7, 3.2; x0, y0 = -3.6, 1.6; m.box('clad', (x0, y0, h / 2 + .06), (w, d, h)); m.box('ashlar', (x0, y0, .35), (w + .1, d + .1, .6)); gable(m, 'seam', w, d, h, 2.3, .16, x0, y0, .7)
for s in (-1, 1): quad(m, 'clad', [(x0 + s * w / 2, y0 - d / 2, h), (x0 + s * w / 2, y0 + d / 2, h), (x0 + s * w / 2, y0, h + 2.3)][::s])
glass(m, x0 - 1.2, y0 - d / 2, .3, 7.6, 2.6, 6, 'char'); [window(m, x0 + k * 3, y0 + d / 2 + .02, 1.7, 1.3, 1.1, 1) if False else m.box('pane', (x0 + k * 3, y0 + d / 2 + .02, 1.9), (1.5, .08, 1.1)) for k in (-1, 0, 1)]
w2, d2, h2 = 6, 9.4, 3.6; x1, y1 = 5.0, .2; m.box('clad', (x1, y1, h2 / 2 + .06), (w2, d2, h2)); m.box('ashlar', (x1, y1, .35), (w2 + .1, d2 + .1, .6)); a = math.atan2(2.6, w2 / 2); L_ = (w2 / 2 + .7) / math.cos(a)
for s in (-1, 1): T_ = (x1 + s * (w2 / 2 + .7) / 2, y1 - .3, h2 + 2.6 - (w2 / 2 + .7) / 2 * math.tan(a)); V_ = [(x1, h2 + 2.6 + .1), (x1 + s * (w2 / 2 + .7), h2 + 2.6 + .1 - (w2 / 2 + .7) * math.tan(a))]; ya, yb = y1 - d2 / 2 - 1.5, y1 + d2 / 2 + .6; f0 = [(V_[0][0], ya, V_[0][1]), (V_[1][0], ya, V_[1][1]), (V_[1][0], yb, V_[1][1]), (V_[0][0], yb, V_[0][1])]; quad(m, 'seam', f0[::s]); quad(m, 'lum', [(x, y, z - .16) for x, y, z in f0][::-s]); quad(m, 'lum', [(V_[0][0], ya, V_[0][1]), (V_[0][0], ya, V_[0][1] - .2), (V_[1][0], ya, V_[1][1] - .2), (V_[1][0], ya, V_[1][1])][::s])
m.box('steel', (x1, y1 - .45, h2 + 2.72), (.3, d2 + 2.1, .08)); yf = y1 - d2 / 2
for e in (-1, 1): quad(m, 'pane' if e < 0 else 'clad', [(x1 - w2 / 2 + .2, y1 + e * (d2 / 2 + .02), h2 - .1), (x1 + w2 / 2 - .2, y1 + e * (d2 / 2 + .02), h2 - .1), (x1, y1 + e * (d2 / 2 + .02), h2 + 2.35)][::-e])
glass(m, x1, yf, .3, 5.2, 3.0, 4, 'char'); [tube(m, 'wood', (x1 + s * 2.9, yf - 1.2, 0), (x1 + s * 2.9, yf - 1.2, h2 + .02), .13, 12) for s in (-1, 1)]; m.box('wood', (x1, yf - 1.2, h2 + .05), (6.2, .2, .24)); m.box('signgreen', (x1, yf - 1.34, h2 + .16), (5.3, .08, .62)); words(m, 'VISITOR CENTRE', 'white', x1, yf - 1.42, h2 + .16, .46)
for x in (-7.2, -4.4, -1.6): m.box('wood', (x, -4.4, .74), (1.7, .72, .06)); [m.box('wood', (x, -4.4 + s * .68, .45), (1.7, .28, .05)) for s in (-1, 1)]; [m.box('dark', (x + e * .6, -4.4, .4), (.06, 1.3, .06)) for e in (-1, 1)]; [m.box('dark', (x + e * .6, -4.4 + s * .4, .36), (.06, .06, .72)) for e in (-1, 1) for s in (-1, 1)]
m.box('wood', (-9.2, -6.6, 1.0), (.12, .12, 2.0)); m.box('wood', (-7.6, -6.6, 1.0), (.12, .12, 2.0)); m.box('signgreen', (-8.4, -6.62, 1.35), (1.5, .06, 1.0)); [m.box('white', (-8.4, -6.66, 1.65 - k * .2), (1.1 - k * .15, .02, .06)) for k in range(4)]; m.box('seam', (-8.4, -6.6, 2.08), (2.1, .5, .07)); [bush(m, x, y, .5, 'hedge', 0, 3) for x, y in ((9.4, -5.4), (9.4, -4), (.8, -5.6))]; m.save('PC Visitor centre')

# market stalls: steel frame, striped pitched canopy, sloping counter with crates. 3.4 x 3 m
def fruit(m, x, y, z, w, d, c, r):
    m.box('lum', (x, y, z), (w, d, .05)); [m.box('lum', (x, y + e * d / 2, z + .08), (w, .025, .18)) for e in (-1, 1)]; [m.box('lum', (x + e * w / 2, y, z + .08), (.025, d, .18)) for e in (-1, 1)]
    for a in range(4):
        for b in range(3): ball(m, c, x - w * .36 + a * w * .24, y - d * .3 + b * d * .3, z + .1 + r.uniform(0, .03), .07, 2)
for name, c1, seed, goods in (('PC Stall red', 'signred', 1, 0), ('PC Stall green', 'signgreen', 2, 0), ('PC Stall blue', 'signblue', 3, 1), ('PC Stall yellow', 'sun', 4, 2)):
    m = M(); r = random.Random(seed); w, d = 3.2, 2.4; [tube(m, 'steel', (sx * w / 2, sy * d / 2, 0), (sx * w / 2, sy * d / 2, 2.2), .03, 8) for sx in (-1, 1) for sy in (-1, 1)]; [tube(m, 'steel', (sx * w / 2, 0, 2.2), (sx * w / 2, 0, 2.85), .03, 8) for sx in (-1, 1)]; n = 10
    for k in range(n):
        xa, xb = -w / 2 - .15 + k * (w + .3) / n, -w / 2 - .15 + (k + 1) * (w + .3) / n; c = c1 if k % 2 else 'white'
        for s in (-1, 1): F = [(xa, s * (d / 2 + .3), 2.14), (xb, s * (d / 2 + .3), 2.14), (xb, 0, 2.9), (xa, 0, 2.9)]; quad(m, c, F[::-s]); quad(m, c, [(x, y, z - .02) for x, y, z in F][::s]); E_ = [(xa, s * (d / 2 + .3), 1.9), (xb, s * (d / 2 + .3), 1.9), (xb, s * (d / 2 + .3), 2.14), (xa, s * (d / 2 + .3), 2.14)]; quad(m, c, E_[::-s]); quad(m, c, [(x, y - s * .02, z) for x, y, z in E_][::s])
    for s in (-1, 1): quad(m, 'white', [(s * (w / 2 + .15), -d / 2 - .3, 2.14), (s * (w / 2 + .15), d / 2 + .3, 2.14), (s * (w / 2 + .15), 0, 2.9)][::s]); quad(m, 'white', [(s * (w / 2 + .13), -d / 2 - .3, 2.14), (s * (w / 2 + .13), d / 2 + .3, 2.14), (s * (w / 2 + .13), 0, 2.9)][::-s])
    m.box(c1, (0, -d / 2 + .1, .42), (w - .1, .04, .8)); [m.box(c1, (s * (w / 2 - .06), -d / 2 + .62, .42), (.04, 1.0, .8)) for s in (-1, 1)]; m.box('wood', (0, -d / 2 + .6, .85), (w, 1.15, .06))
    if goods == 0:
        for i in range(5):
            for j in range(2): fruit(m, -1.24 + i * .62, -d / 2 + .32 + j * .5, .93 + j * .14, .56, .44, r.choice(('signred', 'fruito', 'fruitg', 'sun', 'fruitg')), r)
        [m.box('lum', (x, .75, .2 + k * .36), (.6, .44, .34)) for x, n_ in ((-1.1, 2), (-.4, 1), (1.1, 2)) for k in range(n_)]
    elif goods == 1:   # bread, cheese and jars under glass
        m.box('white', (0, -d / 2 + .75, 1.0), (w - .3, .6, .24)); quad(m, 'pane', [(-w / 2 + .15, -d / 2 + .3, .9), (w / 2 - .15, -d / 2 + .3, .9), (w / 2 - .15, -d / 2 + .5, 1.3), (-w / 2 + .15, -d / 2 + .5, 1.3)]); m.box('steel', (0, -d / 2 + .72, 1.31), (w - .3, .5, .03))
        for k in range(12): m.cyl(('sun', 'cream', 'fruito')[k % 3], (-1.3 + k * .235, -d / 2 + .75, 1.39), .09, .13, 'Z', 14)
    else:   # flowers in buckets
        for i in range(6):
            for j, (y, z) in enumerate(((-d / 2 - .1, 0), (-d / 2 + .3, .88), (-d / 2 + .8, .88))): x = -1.3 + i * .52; turned(m, ('steel', 'signblue', 'white')[(i + j) % 3], x, y, [(.11, z), (.15, z + .29), (.165, z + .3), (.165, z + .32), (.14, z + .32), (.135, z + .27)], 28); clump(m, FLOWERS[(i * 3 + j) % len(FLOWERS)], x, y, z + .42, .5, 3, 25, r.random() * 6)
    m.box('dark', (1.15, -d / 2 - .33, 1.62), (.55, .03, .4)); [m.box('white', (1.15, -d / 2 - .35, 1.72 - k * .1), (.38 - .08 * k, .01, .035)) for k in range(3)]; m.save(name)
# food trucks: rounded step van with a serving hatch, awning and menu. 6.4 x 2.4 m, hatch to the front
for name, c1, c2, text in (('PC Food truck', 'aqua', 'sun', 'TACOS'), ('PC Food truck 2', 'signred', 'cream', 'BURGERS'), ('PC Food truck 3', 'cream', 'signgreen', 'COFFEE')):
    m = M(); L_, W, z0, z1 = 5.0, 2.2, .45, 2.95; sec = lambda x, w, zt, r_=.22: [(x, -w / 2, z0), (x, w / 2, z0), (x, w / 2, zt - r_), (x, w / 2 - r_ * .3, zt - r_ * .3), (x, w / 2 - r_, zt), (x, -w / 2 + r_, zt), (x, -w / 2 + r_ * .3, zt - r_ * .3), (x, -w / 2, zt - r_)]
    loft(m, c1, [sec(-2.1, W, z1), sec(3.0, W, z1)]); loft(m, c1, [sec(-3.25, W * .93, 1.45), sec(-3.1, W * .96, 1.6), sec(-2.75, W * .98, 1.72), sec(-2.1, W, 2.62)]); m.box(c2, (.45, 0, .82), (5.12, W + .03, .3)); m.box('dark', (0, 0, .42), (6.0, W - .3, .2))
    quad(m, 'pane', [(-2.72, -W * .43, 1.8), (-2.14, -W * .43, 2.52), (-2.14, W * .43, 2.52), (-2.72, W * .43, 1.8)]); [quad(m, 'pane', [(-2.05, s * (W / 2 + .012), 1.65), (-1.35, s * (W / 2 + .012), 1.65), (-1.35, s * (W / 2 + .012), 2.45), (-2.05, s * (W / 2 + .012), 2.45)][::-s]) for s in (-1, 1)]
    for x in (-2.35, 1.9): [(m.cyl('dark', (x, s * (W / 2 - .14), .4), .4, .26, 'Y', 28), m.cyl('steel', (x, s * (W / 2 + .0), .4), .25, .03, 'Y', 28), m.cyl('grey', (x, s * (W / 2 + .012), .4), .2, .03, 'Y', 28), [m.cyl('dark', (x + .145 * math.cos(6.2832 * q / 8), s * (W / 2 + .016), .4 + .145 * math.sin(6.2832 * q / 8)), .034, .03, 'Y', 12) for q in range(8)], m.cyl('steel', (x, s * (W / 2 + .03), .4), .075, .05, 'Y', 16)) for s in (-1, 1)]
    y = -W / 2; m.box('dark', (.9, y - .005, 1.85), (2.9, .04, 1.05)); m.box('steel', (.9, y - .2, 1.32), (3.0, .42, .05)); m.box('lum', (.9, y + .25, 1.75), (2.7, .04, .6)) if False else None
    [m.box(('white', c2)[k % 2], (-.42 + k * .33, y - .55, 2.45), (.33, 1.15, .04), 0, R(14)) for k in range(9)]; [tube(m, 'steel', (.9 + s * 1.4, y - .02, 1.5), (.9 + s * 1.4, y - 1.05, 2.3), .018, 6) for s in (-1, 1)]; words(m, text, 'white' if c1 != 'cream' else 'signgreen', .9, y - .03, 2.72, .3) if False else words(m, text, 'white' if c2 != 'cream' and c2 != 'sun' else 'dark', .9, y - .03, .82, .24)
    m.box('dark', (2.75, y - .02, 1.9), (.4, .03, .8)); [m.box('white', (2.75, y - .04, 2.15 - k * .14), (.28 - .03 * (k % 3), .01, .04)) for k in range(5)]; m.box('steel', (1.8, .1, 3.05), (.7, .6, .28)); m.cyl('steel', (.4, .3, 3.12), .16, .42, 'Z', 14); m.box('white', (-.6, 0, 3.0), (.9, .9, .14)); [m.box('sun', (-3.26, s * .75, .95), (.05, .28, .18)) for s in (-1, 1)]; m.box('steel', (-3.33, 0, .55), (.12, 2.1, .18)); m.box('dark', (-3.27, 0, 1.0), (.05, 1.0, .3)); m.box('steel', (3.05, 0, .5), (.12, 2.1, .16)); [m.box('red', (3.02, s * .95, 1.0), (.04, .14, .3)) for s in (-1, 1)]; m.save(name)
# round planter with a seat edge and a small tree's room of flowers. d 4.4 m
m = M(); turned(m, 'ashlar', 0, 0, [(1.7, 0), (1.7, .42), (1.35, .44)], 72, False); turned(m, 'wood', 0, 0, [(2.05, .4), (2.1, .43), (2.1, .48), (1.62, .49)], 72, False); turned(m, 'ashlar', 0, 0, [(1.6, .42), (1.6, .78), (1.4, .8)], 72, False); m.cyl('mulch', (0, 0, .79), 1.38, .05, 'Z', 64); r = random.Random(3)
for k in range(26): a, q = r.random() * 6.28, 1.2 * math.sqrt(r.random()); clump(m, r.choice(('purple', 'whitefl', 'leafy1', 'pinkfl', 'leafy2')), q * math.cos(a), q * math.sin(a), .95 + r.uniform(0, .15) + (1.2 - q) * .3, r.uniform(.5, .75), 3, 30, r.random() * 6)
bush(m, 0, 0, .62, 'hedge', .8, 2); m.save('PC Planter')

# car park: barrier with ticket machine on a kerbed island; chargers
m = M(); m.box('kerb', (0, 0, .06), (.9, 4.6, .22)); rb(m, 'char', (0, -1.6, .22), (.5, .46, .12), .02)
for s in (-1, 1): rb(m, 'dark', (s * .2, -1.6, 1.28), (.05, .3, .26), .015); m.box('pane', (s * .228, -1.62, 1.31), (.01, .2, .14)); m.box('steel', (s * .19, -1.6, 1.04), (.05, .22, .07)); m.box('dark', (s * .2, -1.6, 1.04), (.05, .16, .02)); m.cyl('signgreen', (s * .2, -1.52, .92), .03, .04, 'X', 14); m.box('white', (s * .19, -1.66, .9), (.03, .1, .1)); m.box('signblue', (s * .19, -1.6, .62), (.02, .3, .22))
rb(m, 'sun', (0, -1.6, .82), (.38, .4, 1.14), .06); rb(m, 'char', (0, -1.62, 1.44), (.56, .54, .09), .04); rb(m, 'char', (0, .4, .22), (.5, .5, .12), .02); rb(m, 'signred', (0, .4, .7), (.38, .42, .98), .06); rb(m, 'char', (0, .4, 1.22), (.42, .46, .08), .03); m.box('dark', (0, .185, .62), (.24, .01, .5)); m.box('steel', (.09, .18, .66), (.02, .02, .1)); m.box('white', (0, .183, 1.04), (.26, .01, .09)); m.cyl('steel', (.22, .4, 1.0), .1, .14, 'X', 24); m.cyl('dark', (.3, .4, 1.0), .05, .03, 'X', 16)
for k in range(6): q = .3 + k * .42; tube(m, 'white' if k % 2 else 'signred', (.24 + (q - .21) * .14, .4, 1.0 + (q - .21) * .99), (.24 + (q + .21) * .14, .4, 1.0 + (q + .21) * .99), .05, 8)   # the arm stands open: cars drive through
m.cyl('sun', (0, 2.1, .5), .08, .72, 'Z', 20); m.cyl('white', (0, 2.1, .72), .083, .1, 'Z', 20); rb(m, 'signblue', (0, -2.15, 2.4), (.8, .06, .8), .02); m.box('white', (0, -2.125, 2.4), (.84, .03, .84)); m.cyl('steel', (0, -2.1, 1.2), .04, 2.4, 'Z', 10); words(m, 'P', 'white', 0, -2.2, 2.4, .6); m.save('PC Barrier')
m = M(); m.box('kerb', (0, 0, .05), (2.2, .7, .16))
for s in (-1, 1):   # a post with a rounded cabinet, a screen under a hood, a light band, and a cable that hangs in a loop from its holster
    x = s * .7; rb(m, 'char', (x, 0, .18), (.52, .4, .12), .02); rb(m, 'white', (x, 0, .98), (.44, .32, 1.56), .07); rb(m, 'signgreen', (x, 0, 1.8), (.45, .33, .14), .06); rb(m, 'dark', (x, -.15, 1.36), (.34, .05, .44), .02); m.box('pane', (x, -.178, 1.42), (.26, .01, .2)); [m.box('white', (x - .07 + k * .07, -.178, 1.24), (.04, .01, .04)) for k in range(3)]; m.box('signgreen', (x, -.163, .98), (.3, .01, .035)); [m.box('grey', (x, -.162, .4 + k * .045), (.26, .01, .018)) for k in range(6)]
    rb(m, 'dark', (x + .24, -.02, 1.12), (.1, .16, .24), .03); rb(m, 'dark', (x + .3, -.1, 1.12), (.09, .16, .1), .03); hose(m, 'rubber', (x + .3, -.17, 1.1), (x + .2, -.12, .62), .42, .02, 18, (.1, -.1, 0))
for s in (-1, 1): m.cyl('sun', (s * 1.02, -.24, .42), .055, .62, 'Z', 16)
m.save('PC Charger')

# wind farm: the transformer cabin with its steps and sign
m = M(); m.box('kerb', (0, 0, 0), (4.6, 3.8, .24)); m.box('cream', (0, .2, 1.35), (3.4, 2.4, 2.5)); m.box('gsheet', (0, .2, 2.68), (3.8, 2.8, .16)); [m.box('signgreen', (x, -1.02, 1.15), (.9, .05, 1.95)) for x in (-1.0, 0)]; [m.box('dark', (1.1, -1.02, .7 + k * .12), (.9, .04, .06)) for k in range(12)]; m.box('sun', (-1.0, -1.06, 1.55), (.26, .02, .26)); m.box('sun', (0, -1.06, 1.55), (.26, .02, .26)); [m.box('kerb', (-.5, -1.25 - k * .28, .2 - k * .08), (2.2, .3, .16)) for k in range(2)]; [m.box('dark', (s * 1.72, .2, 1.0 + k * .13), (.04, 1.2, .06)) for s in (-1, 1) for k in range(9)]; m.save('PC Transformer')
