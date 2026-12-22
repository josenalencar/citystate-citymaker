# boats: real hull lines (round bilge, raked stem, transom, waterline stripe), rounded fittings, and a light " far" twin of each. Bow at -Y, water at z = 0.
PAL.update({'antifoul': (.45, .11, .09), 'gel': (.90, .91, .90), 'teak': (.55, .40, .24), 'navyc': (.10, .20, .42), 'seat': (.86, .81, .70), 'fnet': (.13, .33, .22)})
for k_, v_ in {'signred': (.62, .08, .08), 'signblue': (.06, .22, .5), 'orange': (.8, .38, .08)}.items(): PAL.setdefault(k_, v_)
FAR = [False]
def rb(m, c, ctr, size, r=.05, rz=0, rx=0, seg=2):   # box with round edges
    vs = bmesh.ops.create_cube(m.bm, size=1)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector(ctr)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((*size, 1)), verts=vs)
    es = list({e for v in vs for e in v.link_edges}); res = bmesh.ops.bevel(m.bm, geom=es, offset=min(r, min(size) * .49), segments=1 if FAR[0] else seg, profile=.5, affect='EDGES'); i = m.mi(c)
    bev = set(res['faces'])
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = i; f.smooth = f in bev
def ring(m, c, ctr, R_, r, axis='X', n=20, k=7):   # wheels, life rings, tyres
    V_ = []
    for i in range(n):
        a = 6.2832 * i / n; row = []
        for j in range(k):
            b = 6.2832 * j / k; q = R_ + r * math.cos(b); p = (r * math.sin(b), q * math.cos(a), q * math.sin(a)) if axis == 'X' else (q * math.cos(a), r * math.sin(b), q * math.sin(a)) if axis == 'Y' else (q * math.cos(a), q * math.sin(a), r * math.sin(b)); row.append(m.bm.verts.new([ctr[t] + p[t] for t in range(3)]))
        V_.append(row)
    for i in range(n):
        for j in range(k): f = m.bm.faces.new([V_[i][j], V_[(i + 1) % n][j], V_[(i + 1) % n][(j + 1) % k], V_[i][(j + 1) % k]]); f.material_index = m.mi(c); f.smooth = True
def line(m, c, pts, r, seg=6):
    for a, b in zip(pts, pts[1:]): tube(m, c, a, b, r, seg)
class Boat:
    def __init__(s, m, L, B, H, draft, c, stripe, stern=.86, rake=.7, full=2.4, n=26, sheer=.3, bottom='antifoul', flare=.5, wale='trim'):
        s.L, s.B, s.H, s.m, s.n = L, B, H, m, n; rows = [0, .3, .6, .85]; s.st = []; secs = []
        for k in range(n + 1):
            t = k / n; y = L / 2 - (L - rake) * t; e = max(0, (t - .42) / .58); b = B / 2 * (stern + (1 - stern) * math.sin(min(1, t / .42) * math.pi / 2)) if t < .42 else B / 2 * max(.004, 1 - e ** full); top = H * (1 - sheer * .35 + sheer * (max(0, t - .25) / .75) ** 2 * 1.2); kz = -draft * (1 - .8 * max(0, (t - .55) / .45) ** 2); bow = max(0, (t - .5) / .5)
            zs = [kz + (.05 - kz) * q for q in rows] + [.05, .13] + [.13 + (top - .13) * q for q in (.2, .4, .6, .8, 1)]; pts = []
            for z in zs:
                q = (z - kz) / (top - kz); w = (1 - (1 - q) ** 2.6) ** (1 / 2.6); w = w * (1 - bow * flare) + bow * flare * q ** .9; pts.append((b * w, y - rake * bow ** 1.5 * q, z))
            secs.append(pts); s.st.append((b, y - rake * bow ** 1.5, top))
        s.secs = secs; V_ = [[m.bm.verts.new((-x, y, z)) for x, y, z in p[::-1]] + [m.bm.verts.new((x, y, z)) for x, y, z in p[1:]] for p in secs]; M_ = len(secs[0]); mid = M_ - 1
        for A, B_ in zip(V_, V_[1:]):
            for j in range(len(A) - 1):
                q = abs(j + .5 - mid); col = bottom if q < 4 else stripe if q < 5 else c; f = m.bm.faces.new([A[j], A[j + 1], B_[j + 1], B_[j]]); f.material_index = m.mi(col); f.smooth = True
        f = m.bm.faces.new([m.bm.verts.new(v.co) for v in V_[0]]); f.material_index = m.mi(c)   # transom
        for sx in (-1, 1): loft(m, wale, [[(sx * (b + .015), y, z - .09), (sx * (b + .035), y, z - .05), (sx * (b + .035), y, z + .01), (sx * max(0, b - .03), y, z + .03), (sx * max(0, b - .07), y, z + .01)] for b, y, z in s.st], False)
        b, y, z = s.st[0]; rb(m, wale, (0, y, z - .02), (2 * b + .04, .07, .08), .02)
    def at(s, y):   # half beam and deck height at a place along the boat
        for (b0, y0, z0), (b1, y1, z1) in zip(s.st, s.st[1:]):
            if y0 >= y >= y1: t = (y0 - y) / max(1e-6, y0 - y1); return b0 + (b1 - b0) * t, z0 + (z1 - z0) * t
        return (s.st[0][0], s.st[0][2]) if y > 0 else (0, s.st[-1][2])
    def half(s, y, z):   # half beam of the hull skin at a height, so that nothing inside comes out through it
        def X(p):
            for (x0, y0, z0), (x1, y1, z1) in zip(p, p[1:]):
                if z0 <= z <= z1: t = (z - z0) / max(1e-6, z1 - z0); return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            return p[-1][0], p[-1][1]
        q = [X(p) for p in s.secs]
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            if y0 >= y >= y1: return x0 + (x1 - x0) * (y0 - y) / max(1e-6, y0 - y1)
        return q[0][0] if y > 0 else 0
    def ys(s, y0, y1): return [y0] + [y for _, y, _ in s.st if y0 > y > y1] + [y1]
    def deck(s, c, y0, y1, drop=.02, inset=.03, camber=.04):   # crowned deck between two places, y0 aft of y1
        loft(s.m, c, [[(q * max(0, s.at(y)[0] - inset), y, s.at(y)[1] - drop + camber * (1 - q * q)) for q in (-1, -.6, -.2, .2, .6, 1)] for y in s.ys(y0, y1)], False)
    def well(s, c, wall, y0, y1, z, inset=.12, side=None):   # sunken cockpit with its walls
        Y = s.ys(y0, y1); W = lambda y: min(max(0, s.at(y)[0] - inset), side or 99); F_ = lambda y: max(0, min(W(y), s.half(y, z) - .05)); loft(s.m, c, [[(q * F_(y), y, z) for q in (-1, 0, 1)] for y in Y], False)
        for sx in (-1, 1): loft(s.m, wall, [[(sx * F_(y), y, z), (sx * max(F_(y), min(W(y), s.half(y, (z + s.at(y)[1]) / 2) - .05)), y, (z + s.at(y)[1]) / 2), (sx * W(y), y, s.at(y)[1] - .01)] for y in Y], False); loft(s.m, wall, [[(sx * W(y), y, s.at(y)[1] - .01), (sx * max(0, s.at(y)[0] - .03), y, s.at(y)[1] - .01)] for y in Y], False)
        for y in (y0, y1): quad(s.m, wall, [(-F_(y), y, z), (F_(y), y, z), (W(y), y, s.at(y)[1]), (-W(y), y, s.at(y)[1])])
    def rail(s, c, y0, y1, h, inset=.1, step=1.1, rows=(1, .5), post=.018, close=False):   # stanchions and lines that follow the edge
        n = max(1, round((y0 - y1) / step)); Y = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
        for sx in (-1, 1):
            P_ = [(sx * max(0, s.at(y)[0] - inset), y, s.at(y)[1]) for y in Y]
            for p in P_: tube(s.m, c, p, (p[0], p[1], p[2] + h), post, 6)
            for q in rows: line(s.m, c, [(x, y, z + h * q) for x, y, z in P_], post * (.95 if q == 1 else .55), 5)
        if close: y = Y[-1]; b, z = s.at(y); [line(s.m, c, [(-max(0, b - inset), y, z + h * q), (0, y - .12, z + h * q), (max(0, b - inset), y, z + h * q)], post * .9, 5) for q in rows]
    def fenders(s, ys_, c='gel'):
        for y in ys_:
            for sx in (-1, 1): b, z = s.at(y); x = sx * (b + .12); loft(s.m, c, [[(x + r * math.cos(6.2832 * i / 10), y + r * math.sin(6.2832 * i / 10), z - .28 - h) for i in range(11)] for h, r in ((-.28, .02), (-.24, .07), (-.16, .1), (.16, .1), (.24, .07), (.28, .02))], False); tube(s.m, 'navyc', (x, y, z), (sx * (b - .05), y, z + .03), .012, 5)
def house(m, c, prof, glass=None, gz=(.42, .8), roof=None):   # deckhouse: prof = (y, half width, z base, z top); walls lean in, corners and roof are round; glass = (y from, y to)
    def sec(w, z0, z1, q0=0, off=0): h = z1 - z0; P_ = [(w, z0), (w * .94, z0 + h * .62), (w * .9, z0 + h * .84), (w * .8, z0 + h * .95), (w * .55, z0 + h), (0, z0 + h * 1.03)]; return [(-x, z) for x, z in P_] + [(x, z) for x, z in P_[-2::-1]]
    S = []; fine = []
    for a, b in zip(prof, prof[1:]):
        for t in (0, .5): fine.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(4)))
    fine.append(prof[-1]); loft(m, c, [[(x, y, z) for x, z in sec(w, z0, z1)] for y, w, z0, z1 in fine])
    if glass:
        def I(y):
            for a, b in zip(prof, prof[1:]):
                if a[0] >= y >= b[0]: t = (a[0] - y) / max(1e-6, a[0] - b[0]); return [a[k] + (b[k] - a[k]) * t for k in range(4)]
            return prof[-1]
        for y0, y1 in glass:
            for sx in (-1, 1):
                G_ = []
                for y in [y0 + (y1 - y0) * k / 6 for k in range(7)]: _, w, z0, z1 = I(y); h = z1 - z0; f_ = lambda q: w * (1 - .06 * q / .62 if q < .62 else .94 - .04 * (q - .62) / .22) + .012; G_.append([(sx * f_(q), y, z0 + h * q) for q in (gz[0], (gz[0] + gz[1]) / 2, gz[1])])
                loft(m, 'pane', G_, False)
def outboard(m, x, y, z, k=1):   # rounded cowling, leg, cavitation plate, propeller
    rb(m, 'dark', (x, y + .12 * k, z + .42 * k), (.42 * k, .62 * k, .5 * k), .14 * k, 0, 0, 4); rb(m, 'gel', (x, y + .12 * k, z + .3 * k), (.43 * k, .6 * k, .05 * k), .02); rb(m, 'dark', (x, y + .14 * k, z - .15 * k), (.2 * k, .3 * k, .8 * k), .06 * k); rb(m, 'dark', (x, y + .24 * k, z - .5 * k), (.3 * k, .5 * k, .04 * k), .015); rb(m, 'steel', (x, y - .16 * k, z + .1 * k), (.3 * k, .16 * k, .4 * k), .04 * k)
def cleats(b, ys_):
    for y in ys_:
        for sx in (-1, 1): w, z = b.at(y); tube(b.m, 'steel', (sx * (w - .1), y - .11, z + .07), (sx * (w - .1), y + .11, z + .07), .018, 6); tube(b.m, 'steel', (sx * (w - .1), y, z), (sx * (w - .1), y, z + .07), .02, 6)

def sailboat(far=False):
    m = M(); b = Boat(m, 8.8, 2.9, 1.0, .5, 'gel', 'navyc', .74, .75, 2.2, 12 if far else 26, .28); b.deck('gel', 1.0, -4.0); b.well('teak', 'gel', 3.9, 1.0, .5, .42)
    house(m, 'gel', [(1.05, .92, .95, 1.42), (.2, .95, .95, 1.5), (-1.3, .8, .96, 1.44), (-2.2, .5, 1.0, 1.2), (-2.5, .3, 1.02, 1.05)], [(.75, -1.4)], (.35, .72)); mast = (0, -.95, 1.45)
    tube(m, 'steel', mast, (0, -.95, 11.4), .065, 6 if far else 14); tube(m, 'steel', (0, -.95, 2.35), (0, 3.0, 2.3), .055, 6 if far else 12)
    loft(m, 'navyc', [[(r * math.cos(6.2832 * i / 10), y, 2.55 + r * 1.35 * math.sin(6.2832 * i / 10)) for i in range(11)] for y, r in ((-1.02, .03), (-.9, .17), (.3, .15), (1.8, .12), (2.95, .07), (3.02, .02))])   # sail stowed in its cover
    loft(m, 'gel', [[(r * math.cos(6.2832 * i / 8), -4.25 + 3.25 * t, 1.35 + 9.4 * t + r * math.sin(6.2832 * i / 8)) for i in range(9)] for t, r in ((0, .02), (.05, .075), (.5, .06), (.95, .03), (1, .01))])   # rolled headsail
    if far: m.save('PC Sailboat far'); return
    for z in (5.0, 8.1): tube(m, 'steel', (-.62, -.95, z), (.62, -.95, z), .02, 6)
    for sx in (-1, 1): line(m, 'dark', [(sx * 1.32, -.75, 1.0), (sx * .62, -.95, 5.0), (sx * .6, -.95, 8.1), (0, -.95, 11.3)], .009, 4); tube(m, 'dark', (sx * 1.3, -.55, 1.0), (0, -.95, 5.0), .009, 4)
    tube(m, 'dark', (0, 4.3, .95), (0, -.95, 11.35), .009, 4); b.rail('steel', 3.9, -3.3, .58, .08, 1.35, (1, .52), .013); b.rail('steel', -3.3, -4.2, .62, .06, .45, (1, .5), .018, True)
    for sx in (-1, 1): rb(m, 'gel', (sx * .82, 2.45, .72), (.36, 2.6, .42), .05); rb(m, 'seat', (sx * .8, 2.45, .96), (.34, 2.4, .08), .035); m.cyl('steel', (sx * 1.16, 1.6, 1.1), .07, .16, 'Z', 14); m.cyl('steel', (sx * .62, .55, 1.5), .055, .12, 'Z', 12)
    ring(m, 'steel', (0, 3.25, 1.3), .42, .018, 'Y', 28, 6); [tube(m, 'steel', (0, 3.25, 1.3), (.42 * math.cos(a), 3.25, 1.3 + .42 * math.sin(a)), .01, 5) for a in (0, 1.257, 2.513, 3.77, 5.03)]; rb(m, 'gel', (0, 3.12, .9), (.24, .2, .85), .06)
    rb(m, 'dark', (0, .62, 1.55), (.62, .72, .05), .02); rb(m, 'pane', (0, -1.75, 1.36), (.5, .5, .06), .02, 0, R(-9)); rb(m, 'teak', (0, 1.03, 1.12), (.6, .05, .62), .02); b.fenders((1.6, -.4, -1.9)); cleats(b, (4.0, -3.4)); rb(m, 'steel', (0, -4.12, 1.32), (.16, .34, .08), .03); m.save('PC Sailboat')
def motorboat(far=False):
    m = M(); b = Boat(m, 6.4, 2.45, .92, .32, 'gel', 'signred', .9, .8, 2.7, 12 if far else 26, .22, 'gel', .6, 'signred'); b.deck('gel', -.35, -3.1, .02, .03, .07); b.well('teak', 'gel', 2.45, -.35, .34, .16); b.deck('gel', 3.18, 2.45)
    arc = [(x * 1.02, -.15 - .62 * (1 - x * x) ** .6) for x in [math.sin(R(-90 + 180 * k / 14)) for k in range(15)]]; T_ = [(x * .86, y + .42, 1.52) for x, y in arc]; loft(m, 'pane', [[(x, y, .93), t] for (x, y), t in zip(arc, T_)], False); loft(m, 'pane', [[t, (x, y, .93)] for (x, y), t in zip([(x * .985, y + .02) for x, y in arc], [(x * .985, y + .02, z) for x, y, z in T_])], False); line(m, 'steel', T_, .02, 6)
    outboard(m, 0, 3.3, .72)
    for x in (-.52, .52): rb(m, 'seat', (x, .62, .72), (.58, .56, .16), .06); rb(m, 'seat', (x, .92, 1.02), (.58, .14, .58), .06, 0, R(-10)); rb(m, 'gel', (x, .62, .5), (.4, .4, .32), .05)
    rb(m, 'seat', (0, 2.1, .68), (1.9, .56, .18), .07); rb(m, 'signred', (0, 2.38, .92), (1.9, .14, .42), .06); rb(m, 'gel', (0, 2.1, .48), (1.86, .5, .26), .04)
    if far: m.save('PC Motorboat far'); return
    rb(m, 'gel', (-.52, -.18, .72), (.72, .36, .62), .09); ring(m, 'dark', (-.52, .08, 1.06), .17, .02, 'Y', 20, 6); tube(m, 'dark', (-.52, -.05, 1.0), (-.52, .08, 1.06), .025, 8); rb(m, 'gel', (.52, -.2, .68), (.72, .34, .5), .08); b.rail('steel', -.6, -3.2, .26, .1, .8, (1,), .016, True); b.fenders((1.7, -.2)); cleats(b, (2.85, -2.4))
    rb(m, 'teak', (0, 3.32, .42), (1.7, .3, .05), .02); [tube(m, 'steel', (sx * .95, 1.5, .92), (sx * .8, 1.7, 2.02), .022, 8) for sx in (-1, 1)]; line(m, 'steel', [(-.8, 1.7, 2.02), (-.6, 1.72, 2.14), (.6, 1.72, 2.14), (.8, 1.7, 2.02)], .022, 8); rb(m, 'signred', (0, 1.72, 2.2), (1.3, .22, .1), .04); m.save('PC Motorboat')
def yacht(far=False):
    m = M(); b = Boat(m, 11.6, 3.6, 1.45, .6, 'gel', 'navyc', .92, 1.3, 2.6, 12 if far else 28, .26, 'antifoul', .55); b.deck('gel', 2.4, -5.3, .02, .03, .06); b.well('teak', 'gel', 5.6, 2.4, .85, .2)
    house(m, 'gel', [(2.6, 1.4, 1.4, 2.95), (.8, 1.42, 1.42, 3.0), (-.6, 1.32, 1.45, 2.85), (-1.9, 1.05, 1.5, 2.1), (-2.9, .6, 1.55, 1.7)], [(2.2, -1.75)], (.38, .8)); [b.rail('steel', 1.8, -5.2, .62, .1, 1.15, (1, .5), .017, True)] if not far else None
    loft(m, 'pane', [[(x, -.72 - .1 * (1 - abs(x)), 2.86), (x * .93, -1.86 + .0 * x, 2.14)] for x in (-1.0, -.5, 0, .5, 1.0)], False); loft(m, 'pane', [[(x * .93, -1.88, 2.16), (x, -.74 - .1 * (1 - abs(x)), 2.88)] for x in (-1.0, -.5, 0, .5, 1.0)], False)
    rb(m, 'gel', (0, 2.0, 3.08), (2.9, 3.1, .14), .06); rb(m, 'gel', (0, .55, 3.35), (2.3, .3, .5), .1); [rb(m, 'gel', (sx * 1.33, 2.0, 3.3), (.1, 2.9, .38), .04) for sx in (-1, 1)]; rb(m, 'seat', (0, 3.1, 3.3), (2.3, .6, .32), .1); rb(m, 'seat', (-.5, 1.35, 3.42), (.6, .5, .5), .1); loft(m, 'pane', [[(x, .42, 3.58), (x * .92, .62, 3.95)] for x in (-1.1, -.4, .4, 1.1)], False); loft(m, 'pane', [[(x * .92, .63, 3.95), (x, .43, 3.58)] for x in (-1.1, -.4, .4, 1.1)], False)
    if far: m.save('PC Yacht far'); return
    for sx in (-1, 1): loft(m, 'gel', [[(sx * 1.36, 3.0 + d, 3.1), (sx * 1.3, 3.3 + d, 4.0), (sx * 1.1, 3.4 + d, 4.35)] for d in (-.25, .15)], False); loft(m, 'gel', [[(sx * 1.36, 3.0 + d, 3.1), (sx * 1.3, 3.3 + d, 4.0), (sx * 1.1, 3.4 + d, 4.35)] for d in (.15, -.25)], False)
    rb(m, 'gel', (0, 3.35, 4.38), (2.3, .46, .1), .04); rb(m, 'gel', (0, 3.35, 4.56), (.5, .5, .2), .09); tube(m, 'steel', (.8, 3.35, 4.4), (.8, 3.5, 5.6), .012, 5); tube(m, 'steel', (-.8, 3.35, 4.4), (-.8, 3.5, 5.3), .012, 5)
    rb(m, 'seat', (0, 5.2, 1.12), (2.6, .6, .5), .1); rb(m, 'teak', (0, 4.2, 1.45), (1.1, .7, .06), .025); tube(m, 'steel', (0, 4.2, .86), (0, 4.2, 1.44), .04, 10); rb(m, 'pane', (0, 2.63, 1.95), (1.7, .04, 1.5), .015); rb(m, 'seat', (0, -3.65, 1.8), (1.2, 1.5, .14), .06); rb(m, 'pane', (0, -2.55, 1.86), (.5, .4, .05), .02)
    rb(m, 'teak', (0, 5.95, .35), (3.0, .7, .08), .03); [rb(m, 'pane', (sx * 1.77, y, .98), (.05, .9, .16), .02) for sx in (-1, 1) for y in (1.6, .2)]; b.fenders((3.4, .9, -1.4)); cleats(b, (5.3, -4.2)); ring(m, 'steel', (-.5, .82, 3.62), .19, .016, 'Y', 20, 6); m.save('PC Yacht')
def fishing(far=False):
    m = M(); b = Boat(m, 8.0, 3.1, 1.3, .55, 'aqua', 'gel', .8, .75, 2.5, 12 if far else 26, .42, wale='gel'); b.well('wood', 'gel', 3.9, -2.7, .72, .1); b.deck('wood', -2.7, -3.75, .02, .05)
    rb(m, 'gel', (0, -1.05, 1.75), (1.8, 1.9, 2.1), .1); rb(m, 'aqua', (0, -1.1, 2.86), (2.15, 2.4, .13), .06); [rb(m, 'pane', (x, -2.02, 2.25), (.5, .04, .6), .015) for x in (-.56, 0, .56)]; [rb(m, 'pane', (sx * .91, y, 2.25), (.04, .62, .6), .015) for sx in (-1, 1) for y in (-1.5, -.65)]; tube(m, 'steel', (0, .5, .7), (0, .5, 4.7), .065, 6 if far else 14); tube(m, 'steel', (0, .55, 2.1), (0, 3.4, 4.0), .05, 6 if far else 12)
    if far: m.save('PC Fishing boat far'); return
    rb(m, 'teak', (.45, -.09, 1.62), (.62, .04, 1.7), .015); rb(m, 'pane', (.45, -.06, 2.15), (.36, .04, .4), .015); rb(m, 'pane', (-.45, -.08, 2.2), (.5, .04, .5), .015); m.box('aqua', (0, -1.05, 1.22), (1.82, 1.92, .1)); [tube(m, 'dark', (0, .5, 4.65), p, .01, 4) for p in ((0, 3.4, 4.0), (1.4, .9, 1.3), (-1.4, .9, 1.3), (0, -3.7, 1.75))]
    line(m, 'dark', [(0, 3.35, 3.95), (0, 3.35, 2.0)], .012, 4); m.cyl('orange', (0, 3.35, 1.95), .07, .12, 'Z', 10); rb(m, 'gel', (-.4, -1.2, 3.02), (.42, .42, .18), .07); tube(m, 'steel', (.5, -1.4, 2.9), (.5, -1.4, 4.3), .015, 5); rb(m, 'steel', (.0, -1.95, 2.98), (.22, .16, .16), .05); ring(m, 'orange', (.98, -.98, 1.62), .27, .06, 'X', 24, 8)
    for x, y, c, h in ((-.85, 2.6, 'signblue', 0), (-.85, 2.6, 'signblue', .3), (-.2, 2.75, 'orange', 0), (.95, 1.5, 'signblue', 0)):   # fish boxes, open
        rb(m, c, (x, y, .77 + h), (.62, .44, .05), .015); [rb(m, c, (x + dx, y, .88 + h), (.04, .44, .24), .012) for dx in (-.29, .29)]; [rb(m, c, (x, y + dy, .88 + h), (.62, .04, .24), .012) for dy in (-.2, .2)]
    m.cyl('steel', (0, 1.35, 1.2), .1, 1.5, 'X', 14); m.cyl('fnet', (0, 1.35, 1.2), .32, 1.1, 'X', 20); [m.cyl('steel', (x, 1.35, 1.2), .46, .04, 'X', 24) for x in (-.58, .58)]; [rb(m, 'steel', (x, 1.35, .95), (.06, .3, .55), .02) for x in (-.72, .72)]   # net drum
    for x, y, r in ((1.0, 2.55, .2), (.75, 2.9, .16), (1.05, 2.95, .14)): sph(m, 'orange', (x, y, .72 + r), r, 1, 3)
    for y in (2.4, .9, -.8, -2.2):
        for sx in (-1, 1): w, z = b.at(y); ring(m, 'dark', (sx * (w + .07), y, z - .42), .22, .075, 'X', 20, 7); tube(m, 'dark', (sx * (w + .03), y, z), (sx * (w + .07), y, z - .2), .012, 4)
    b.rail('steel', -1.9, -3.7, .5, .08, .8, (1, .5), .02, True); cleats(b, (3.5, -3.0)); rb(m, 'steel', (0, -3.35, 1.72), (.3, .4, .24), .05); m.save('PC Fishing boat')
def rowboat(far=False):
    m = M(); b = Boat(m, 3.8, 1.45, .5, .14, 'gel', 'gel', .74, .35, 2.3, 10 if far else 22, .35, 'gel', .5, 'teak'); b.well('teak', 'teak', 1.8, -1.45, .06, .05); b.deck('teak', -1.35, -1.8, .03, .04, .01); b.deck('teak', 1.86, 1.6, .06)
    for y in (-.75, .2, 1.1): w, z = b.at(y); rb(m, 'teak', (0, y, z - .13), (2 * w - .1, .26, .04), .012)
    if far: m.save('PC Rowboat far'); return
    for y in (-1.1, -.4, .55, 1.45):
        for sx in (-1, 1): w, z = b.at(y); tube(m, 'wood', (sx * (w - .07), y, z - .02), (sx * (b.half(y, .12) - .06), y, .12), .018, 5)
    for sx in (-1, 1): tube(m, 'wood', (sx * .3, -1.3, .46), (sx * .42, .85, .42), .024, 10); rb(m, 'wood', (sx * .45, 1.2, .41), (.14, .72, .025), .01, sx * R(-3)); w, z = b.at(.2); ring(m, 'steel', (sx * (w - .03), -.1, z + .07), .045, .01, 'Y', 12, 5)
    m.save('PC Rowboat')
for fn in (sailboat, motorboat, yacht, fishing, rowboat): FAR[0] = False; fn(); FAR[0] = True; fn(True)
