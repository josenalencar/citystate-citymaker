# leisure.py -- a big playground on coloured rubber, a splash pad, a picnic shelter, a campsite pool with its bathhouse, apple bins and a farm stand, a riverside stage.
# Front -Y, pivot at base centre.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
M.split = True   # no texture is stretched over a face larger than itself
_p = open(os.path.join(_d, 'places2.py')).read(); _i = _p.index('def window('); exec(_p[_i:_p.index('m = M(); w, d, h = 7.4', _i)])
def blob(m, c, x, y, rx, ry, z0, z1, seed=0, n=48, amp=.08):   # flat island with a soft outline
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]; pts = [(x + rx * (1 + amp * sum(math.sin((k + 2) * t + ph[k]) for k in range(3)) / 1.5) * math.cos(t), y + ry * (1 + amp * sum(math.sin((k + 2) * t + ph[k]) for k in range(3)) / 1.5) * math.sin(t)) for t in [6.2832 * i / n for i in range(n)]]
    top = m.bm.faces.new([m.bm.verts.new((a, b, z1)) for a, b in pts]); top.material_index = m.mi(c)
    for i in range(n): (a, b), (e, f) = pts[i], pts[(i + 1) % n]; q = m.bm.faces.new([m.bm.verts.new(v) for v in ((a, b, z0), (e, f, z0), (e, f, z1), (a, b, z1))]); q.material_index = m.mi(c)
def slide(m, c, p, q, w=.55, n=14, wave=0):   # a curved chute with raised sides, from p (top) to q (foot)
    p, q = Vector(p), Vector(q); d = q - p; f = Vector((d.x, d.y, 0)).normalized(); s = Vector((-f.y, f.x, 0)); path = []
    for i in range(n + 1): t = i / n; z = p.z + (q.z - p.z) * (1 - (1 - t) ** 1.0 if False else (3 * t * t - 2 * t ** 3) * .55 + t * .45); path.append(Vector((p.x + d.x * t, p.y + d.y * t, z)) + s * (wave * math.sin(t * 6.2832)))
    prof = [(-w / 2 - .04, .26), (-w / 2, .02), (-w * .3, -.03), (w * .3, -.03), (w / 2, .02), (w / 2 + .04, .26)]
    for a, b in zip(path, path[1:]):
        for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
            for o in (1, -1):
                v = [a + s * x0 + Vector((0, 0, z0 - (.02 if o < 0 else 0))), b + s * x0 + Vector((0, 0, z0 - (.02 if o < 0 else 0))), b + s * x1 + Vector((0, 0, z1 - (.02 if o < 0 else 0))), a + s * x1 + Vector((0, 0, z1 - (.02 if o < 0 else 0)))]; g = m.bm.faces.new([m.bm.verts.new(k) for k in v[::o]]); g.material_index = m.mi(c); g.smooth = True
def tower(m, x, y, z, roof_, post='signblue', s=1.7):   # platform on four posts under a pyramid roof
    [m.cyl(post, (x + a * s / 2, y + b * s / 2, (z + 2.3) / 2), .07, z + 2.3, 'Z', 14) for a in (-1, 1) for b in (-1, 1)]; m.box('dark', (x, y, z), (s, s, .1)); top = z + 2.3
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; b = a + math.pi / 2; q = s * .86; f = m.bm.faces.new([m.bm.verts.new(v) for v in ((x + q * math.cos(a), y + q * math.sin(a), top), (x + q * math.cos(b), y + q * math.sin(b), top), (x, y, top + 1.05))]); f.material_index = m.mi(roof_)
    m.box(roof_, (x, y, top - .02), (s * 1.2, s * 1.2, .06))
def bars(m, c, x0, y0, x1, y1, z, h=.8, n=7):
    tube(m, c, (x0, y0, z + h), (x1, y1, z + h), .035, 8); tube(m, c, (x0, y0, z + .12), (x1, y1, z + .12), .025, 8); [tube(m, c, (x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, z + .12), (x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, z + h), .018, 6) for k in range(n + 1)]
PAL.update({'rubb': (.13, .36, .52), 'rubg': (.36, .52, .24), 'rubo': (.78, .42, .16), 'pondw': (.07, .17, .17), 'rubs': (.62, .54, .42)})
# playground, 20 x 15 m
m = M(); blob(m, 'rubb', 0, 0, 9.4, 6.9, -.2, .07, 3); blob(m, 'rubg', -5.2, 1.4, 3.6, 3.9, 0, .085, 5); blob(m, 'rubo', 5.6, -2.6, 2.7, 2.6, 0, .085, 8); blob(m, 'rubg', 6.0, 3.4, 1.9, 1.7, 0, .085, 9)
tower(m, -1.2, 1.2, 1.5, 'signred'); tower(m, 2.2, 1.6, 2.3, 'sun'); tower(m, -1.0, 4.4, 1.9, 'signgreen')
m.box('dark', (.5, 1.4, 1.9), (1.9, .95, .08), 0, 0); [bars(m, 'sun', -.35, 1.4 + s * .45, 1.35, 1.6 + s * .45, 1.9) for s in (-1, 1)]; m.box('dark', (-1.1, 2.8, 1.7), (.95, 1.7, .08)); [bars(m, 'sun', -1.1 + s * .45, 2.0, -1.1 + s * .45, 3.6, 1.7) for s in (-1, 1)]
slide(m, 'sun', (2.2, .7, 2.35), (2.6, -4.2, .22), .6, 18, .35); slide(m, 'signred', (-1.2, .3, 1.55), (-1.5, -2.9, .2)); slide(m, 'signgreen', (-1.8, 4.6, 1.95), (-5.0, 5.3, .2)); bars(m, 'signred', 3.05, .8, 3.05, 2.4, 2.3); bars(m, 'signgreen', -.2, 5.25, -1.8, 5.25, 1.9)
[tube(m, 'signblue', (3.1 + 1.2 * (1 - math.cos(R(a))) , 1.2 + e, 2.3 * math.cos(R(a)) + .05), (3.1 + 1.2 * (1 - math.cos(R(a + 15))), 1.2 + e, 2.3 * math.cos(R(a + 15)) + .05), .035, 8) for a in range(0, 90, 15) for e in (0, .7)]; [tube(m, 'signblue', (3.1 + 1.2 * (1 - math.cos(R(a))), 1.2, 2.3 * math.cos(R(a)) + .05), (3.1 + 1.2 * (1 - math.cos(R(a))), 1.9, 2.3 * math.cos(R(a)) + .05), .028, 8) for a in range(8, 90, 9)]
for y in (-1.4, 4.0): [tube(m, 'signblue', (-6.4 + 0 * s, y, 2.5), (-6.4 + s * .75, y, .05), .055, 10) for s in (-1, 1)]     # swings
tube(m, 'signblue', (-6.4, -1.4, 2.5), (-6.4, 4.0, 2.5), .06, 10)
for y in (-.4, 1.0, 2.4 + .2): [tube(m, 'steel', (-6.4, y + e, 2.48), (-6.4 + .1, y + e, .62), .012, 5) for e in (-.24, .24)]; m.box('dark', (-6.3, y, .6), (.22, .52, .05))
c = (5.6, -2.6); m.cyl('steel', (c[0], c[1], 1.7), .07, 3.4, 'Z', 14)                                                     # rope pyramid
for k in range(6):
    a, b = R(60 * k), R(60 * k + 60); A = lambda t, r=2.2: (c[0] + r * (1 - t) * math.cos(t0), c[1] + r * (1 - t) * math.sin(t0), .12 + 3.2 * t)
    t0 = a; P0 = [A(t) for t in (0, .22, .44, .66, .84, 1)]; t0 = b; P1 = [A(t) for t in (0, .22, .44, .66, .84, 1)]; tube(m, 'signred', P0[0], P0[-1], .022, 6); [tube(m, 'signred', p, q, .016, 5) for p, q in zip(P0[:-1], P1[:-1])]
m.cyl('steel', (6.0, 3.4, .3), .09, .5, 'Z', 12); m.cyl('sun', (6.0, 3.4, .42), 1.05, .07, 'Z', 32); [tube(m, 'steel', (6.0 + .9 * math.cos(R(a)), 3.4 + .9 * math.sin(R(a)), .45), (6.0 + .3 * math.cos(R(a)), 3.4 + .3 * math.sin(R(a)), 1.1), .025, 8) for a in range(0, 360, 60)]; ring_ = [tube(m, 'steel', (6.0 + .3 * math.cos(R(a)), 3.4 + .3 * math.sin(R(a)), 1.1), (6.0 + .3 * math.cos(R(a + 30)), 3.4 + .3 * math.sin(R(a + 30)), 1.1), .025, 8) for a in range(0, 360, 30)]
for x, y, k in ((-3.6, -4.2, 'signred'), (-2.6, -4.9, 'sun')): tube(m, 'steel', (x, y, .05), (x, y, .45), .06, 10); m.box(k, (x, y, .62), (.22, .75, .32)); m.box('dark', (x, y + .1, .8), (.26, .3, .06)); m.box(k, (x, y - .42, .85), (.16, .2, .3))
m.save('PC Play ground')
# splash pad: round coloured floor with a dark wet middle, arches, a tipping bucket, jets
m = M(); m.cyl('ashlar', (0, 0, -.04), 6.9, .2, 'Z', 64); m.cyl('rubs', (0, 0, -.03), 6.3, .22, 'Z', 64); blob(m, 'pondw', .3, -.2, 4.6, 4.3, 0, .095, 4); blob(m, 'rubo', -3.6, 3.0, 1.2, 1.1, 0, .105, 6); blob(m, 'rubg', 3.5, 3.2, 1.3, 1.0, 0, .105, 7)
for k, (c, R0) in enumerate((('signred', 1.7), ('sun', 1.4), ('signblue', 1.15))):
    y = -2.6 + k * 1.3; P_ = [(-1.4 + R0 * math.cos(R(a)), y, R0 * 1.45 * math.sin(R(a))) for a in range(0, 181, 12)]; [tube(m, c, p, q, .075, 10) for p, q in zip(P_, P_[1:])]
tube(m, 'signblue', (2.8, .6, .1), (2.8, .6, 3.6), .11, 14); tube(m, 'signblue', (2.8, .6, 3.6), (1.7, .6, 3.6), .08, 12); m.cyl('signred', (1.6, .6, 3.3), .42, .75, 'Z', 24); m.cyl('sun', (1.6, .6, 3.66), .46, .06, 'Z', 24)
for x, y, h in ((-3.9, -.6, 2.3), (.4, 3.6, 2.7), (3.6, -2.8, 2.1)): tube(m, 'signgreen', (x, y, .1), (x, y, h), .07, 12); [quad(m, 'sun' if k % 2 else 'signred', [(x, y, h + .02), (x + .75 * math.cos(R(k * 60)), y + .75 * math.sin(R(k * 60)), h + .2), (x + .85 * math.cos(R(k * 60 + 30)), y + .85 * math.sin(R(k * 60 + 30)), h + .12), (x + .75 * math.cos(R(k * 60 + 60)), y + .75 * math.sin(R(k * 60 + 60)), h + .2)]) for k in range(6)]
for k in range(9): a = R(k * 40 + 10); q = 2.0 + (k % 3) * .8; x, y = .3 + q * math.cos(a), -.2 + q * math.sin(a); [tube(m, 'white', (x, y, .1 + j * .22), (x, y, .32 + j * .22), .035 - .007 * j, 6) for j in range(4)]; m.cyl('steel', (x, y, .1), .09, .03, 'Z', 12)
m.save('PC Splash pad')
# picnic shelter: timber posts, hipped seam roof, six tables, a grill
m = M(); w, d, h = 12, 8, 2.8; m.box('concrete', (0, 0, -.02), (w, d, .2))
for x in (-5.4, -1.8, 1.8, 5.4):
    for s in (-1, 1): m.box('ashlar', (x, s * 3.5, .5), (.5, .5, .85)); m.box('wood', (x, s * 3.5, 1.7), (.24, .24, 2.3)); [tube(m, 'wood', (x, s * 3.5, 2.2), (x + e, s * 3.5, h), .05, 6) for e in (-.6, .6) if abs(x + e) < 5.9]
[m.box('wood', (0, s * 3.5, h + .1), (w, .2, .26)) for s in (-1, 1)]; e_ = .9; rz = 2.0
for z0, z1, c in ((h + .28, h + .28 + rz, 'signgreen'), (h + .16, h + .16 + rz, 'lum')):
    A = [(-w / 2 - e_, -d / 2 - e_), (w / 2 + e_, -d / 2 - e_), (w / 2 + e_, d / 2 + e_), (-w / 2 - e_, d / 2 + e_)]; T0, T1 = (-w / 2 + 3.2, 0, z1), (w / 2 - 3.2, 0, z1)
    for vs in ([(*A[0], z0), (*A[1], z0), T1, T0], [(*A[2], z0), (*A[3], z0), T0, T1], [(*A[1], z0), (*A[2], z0), T1], [(*A[3], z0), (*A[0], z0), T0]): f = m.bm.faces.new([m.bm.verts.new(v) for v in vs]); f.material_index = m.mi('seam' if c == 'signgreen' else c)
m.box('steel', (0, 0, h + .3 + rz), (w - 6.2, .3, .1)); [m.box('steel', (0, s * (d / 2 + e_), h + .2), (w + 2 * e_, .1, .18)) for s in (-1, 1)]; [m.box('steel', (s * (w / 2 + e_), 0, h + .2), (.1, d + 2 * e_, .18)) for s in (-1, 1)]
for x in (-3.8, 0, 3.8):
    for y in (-1.8, 1.8): m.box('lum', (x, y, .84), (2.1, .8, .07)); [m.box('lum', (x, y + s * .72, .53), (2.1, .28, .06)) for s in (-1, 1)]; [tube(m, 'dark', (x + a, y + s * .3, .8), (x + a, y + s * .72, .1), .035, 8) for a in (-.75, .75) for s in (-1, 1)]; [m.box('dark', (x + a, y, .47), (.05, 1.5, .05)) for a in (-.75, .75)]
m.save('PC Shelter')
# pool: rounded basin in a paved terrace with loungers and parasols, a children's pool, a fence and a gate
m = M(); r = random.Random(101); w, d = 24, 15; pw, pd = 13, 6.6; px, py = -2.6, 1.6; m.box('stone', (0, 0, -.03), (w, d, .22))
m.box('white', (px, py, .02), (pw + .9, pd + .9, .26)); m.box('pondw', (px, py, .04), (pw, pd, .26)); [m.box('signblue', (px, py + k * 1.6, .176), (pw - 1.2, .16, .012)) for k in (-1, 0, 1)]; m.cyl('white', (8.2, 3.6, .02), 2.75, .26, 'Z', 48); m.cyl('pondw', (8.2, 3.6, .04), 2.4, .26, 'Z', 48); m.cyl('signred', (8.2, 3.6, 1.3), .07, 2.3, 'Z', 12); m.cyl('signred', (8.2, 3.6, 2.4), .9, .12, 'Z', 28); m.cyl('white', (8.2, 3.6, 2.5), .5, .1, 'Z', 24)
for s in (-1, 1): X = px + s * (pw / 2 - .1); [tube(m, 'steel', (X + s * .5, py + e, .1), (X + s * .45, py + e, .95), .03, 8) or tube(m, 'steel', (X + s * .45, py + e, .95), (X - s * .35, py + e, .8), .03, 8) or tube(m, 'steel', (X - s * .35, py + e, .8), (X - s * .4, py + e, .1), .03, 8) for e in (-.3, .3)]
slide(m, 'signblue', (px + pw / 2 + 1.4, py - 1.2, 1.9), (px + pw / 2 - 1.2, py - 1.2, .3), .6); [m.box('steel', (px + pw / 2 + 1.5 + e, py - 1.2 + g, .95), (.06, .06, 1.9)) for e in (0, .6) for g in (-.3, .3)]; [m.box('steel', (px + pw / 2 + 2.2 + .12 * (5 - k), py - 1.2, .3 + k * .3), (.2, .6, .05)) for k in range(6)]
for k in range(8): x = -10.2 + k * 2.35; r.random(); lounger(m, x, -4.4, math.pi + r.uniform(-.1, .1), 'white', 'signblue' if k % 3 else 'cream'); k % 2 == 0 and umbrella(m, x + 1.15, -4.2, 'sun' if k % 4 else 'signred', 1.25, 2.4)
for s, L_, ax in ((-1, w, 'x'), (1, w, 'x'), (-1, d, 'y'), (1, d, 'y')):
    n = int(L_ / 1.9)
    for k in range(n + 1):
        t = -L_ / 2 + k * L_ / n; p = (t, s * (d / 2 - .1)) if ax == 'x' else (s * (w / 2 - .1), t); m.box('white', (*p, .75), (.08, .08, 1.35))
    N_ = int(L_ / .2)
    for k in range(N_):
        t = -L_ / 2 + (k + .5) * L_ / N_; gate_ = ax == 'x' and s < 0 and abs(t - 7.5) < 1.0
        if not gate_: m.box('white', (t, s * (d / 2 - .1), .75) if ax == 'x' else (s * (w / 2 - .1), t, .75), (.025, .025, 1.1))
    for z in (.2, 1.3): m.box('white', (0, s * (d / 2 - .1), z) if ax == 'x' else (s * (w / 2 - .1), 0, z), (L_, .05, .05) if ax == 'x' else (.05, L_, .05))
m.save('PC Pool')
# bathhouse of a campsite: log-coloured boards, green roof, four doors, sinks outside under the eaves
m = M(); w, d, h = 11, 6, 2.9; m.box('concrete', (0, -.7, .05), (w + 1, d + 2.6, .2)); m.box('ashlar', (0, 0, .5), (w + .1, d + .1, .9)); m.box('clad', (0, 0, h / 2 + .4), (w, d, h - .5)); rise = 1.6; L2 = math.hypot(d / 2 + .5, rise) + .5
for s in (-1, 1): m.box('seam', (0, s * (d / 4 + .38), h + rise / 2 + .02), (w + 1.4, L2, .13), 0, R(-s * math.degrees(math.atan2(rise, d / 2 + .1)))); quad(m, 'clad', [(s * w / 2, -d / 2, h + .1), (s * w / 2, d / 2, h + .1), (s * w / 2, 0, h + .1 + rise)])
m.box('steel', (0, 0, h + rise + .22), (w + 1.4, .4, .08)); m.box('seam', (0, -d / 2 - .95, h - .1), (w + 1.4, 1.8, .12), 0, R(9)); [m.box('wood', (x, -d / 2 - 1.7, 1.4), (.18, .18, 2.7)) for x in (-5.3, -1.8, 1.8, 5.3)]
for x, c in ((-4.4, 'signblue'), (-2.9, 'signblue'), (2.9, 'signgreen'), (4.4, 'signgreen')): m.box('white', (x, -d / 2 - .02, 1.25), (1.15, .08, 2.25)); m.box(c, (x, -d / 2 - .06, 1.22), (.95, .08, 2.1)); m.box('white', (x, -d / 2 - .11, 1.7), (.26, .02, .26)); m.cyl('steel', (x + .36, -d / 2 - .13, 1.15), .04, .06, 'Y', 10)
m.box('steel', (0, -d / 2 - .35, .95), (3.4, .6, .12)); [m.box('dark', (x, -d / 2 - .35, 1.012), (.6, .4, .02)) for x in (-1.1, 0, 1.1)]; [tube(m, 'steel', (x, -d / 2 - .1, 1.0), (x, -d / 2 - .25, 1.3), .02, 6) for x in (-1.1, 0, 1.1)]; m.box('pane', (0, -d / 2 - .05, 1.8), (3.2, .06, .8)); [m.box('steel', (x, -d / 2 - .35, .5), (.08, .5, .85)) for x in (-1.6, 1.6)]
[window(m, x, d / 2, 2.3, 1.3, .5, 'y', 1) for x in (-4, -1.4, 1.4, 4)]; m.cyl('steel', (2, 1, h + 1.6), .1, 1.2, 'Z', 12); m.save('PC Bathhouse')
# apple bins: wooden field bins, some stacked two or three high, the open ones heaped with fruit
def abin(m, x, y, z, rz, r, full):
    T = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(rz, 4, 'Z'); B_ = lambda c, ctr, s: m.box(c, T @ Vector(ctr), s, rz)
    for s in (-1, 1): [B_('lum', (0, s * .57, .22 + k * .16), (1.2, .035, .145)) for k in range(4)]; [B_('lum', (s * .58, 0, .22 + k * .16), (.035, 1.14, .145)) for k in range(4)]; [B_('wood', (a * .52, s * .6, .42), (.09, .04, .68)) for a in (-1, 0, 1)]
    [B_('wood', (a * .5, 0, .06), (.12, 1.18, .12)) for a in (-1, 0, 1)]; B_('dark', (0, 0, .5), (1.12, 1.1, .3))
    if full:
        for i in range(6):
            for j in range(6): a = T @ Vector((-.45 + i * .18 + r.uniform(-.03, .03), -.45 + j * .18 + r.uniform(-.03, .03), .72 + .12 * (1 - (abs(i - 2.5) + abs(j - 2.5)) / 5) + r.uniform(0, .03))); vs = bmesh.ops.create_icosphere(m.bm, subdivisions=2, radius=.105)['verts']; bmesh.ops.translate(m.bm, vec=a, verts=vs); q = m.mi(r.choice(['signred', 'signred', 'signred', 'rubo', 'rubg'])); [(setattr(f, 'material_index', q), setattr(f, 'smooth', True)) for f in {f for v in vs for f in v.link_faces}]
m = M(); r = random.Random(103)
for i, h in enumerate((3, 2, 3, 1)): [abin(m, -2.0 + i * 1.34, .75, k * .84, r.uniform(-.05, .05), r, k == h - 1) for k in range(h)]
for i, h in enumerate((1, 1, 2)): [abin(m, -1.6 + i * 1.42, -.75, k * .84, r.uniform(-.12, .12), r, k == h - 1) for k in range(h)]
m.save('PC Apple bins')
# farm stand: open-fronted boards, striped awning, sloping shelves of fruit, pumpkins, chalk sign
m = M(); r = random.Random(104); w, d, h = 7, 4, 2.7; m.box('lum', (0, 0, .06), (w + .4, d + .8, .14)); m.box('clad', (0, d / 2, h / 2 + .1), (w, .12, h)); [m.box('clad', (s * w / 2, .4, h / 2 + .1), (.12, d - .8, h)) for s in (-1, 1)]; [m.box('white', (x, -d / 2 + .1, h / 2 + .1), (.16, .16, h)) for x in (-w / 2, 0, w / 2)]; m.box('seam', (0, 0, h + .55), (w + 1, d + 1.2, .12), 0, R(-9)); m.box('white', (0, -d / 2 + .05, h + .25), (w + .2, .14, .7)); words(m, 'FRESH FRUIT', 'signred', 0, -d / 2 - .03, h + .25, .46)
for k in range(14): m.box('signred' if k % 2 else 'white', (-w / 2 + .25 + k * .5, -d / 2 - .55, h - .28), (.5, 1.3, .05), 0, R(20))
for x in (-1.75, 1.75):
    for j in range(3):
        y, z = -d / 2 + .5 + j * .5, .55 + j * .24; m.box('wood', (x, y, z), (3.1, .5, .08)); m.box('lum', (x, y - .25, z + .08), (3.1, .04, .16))
        for i in range(5):
            c = r.choice(['signred', 'rubo', 'rubg', 'sun', 'signred']); [m.box('lum', (x - 1.24 + i * .62 + e * .29, y, z + .1), (.03, .46, .14)) for e in (-1, 1)]
            for a in range(4):
                for b in range(3): vs = bmesh.ops.create_icosphere(m.bm, subdivisions=1, radius=.075)['verts']; bmesh.ops.translate(m.bm, vec=Vector((x - 1.24 + i * .62 - .19 + a * .13, y - .14 + b * .14, z + .13 + r.uniform(0, .03))), verts=vs); q = m.mi(c); [(setattr(f, 'material_index', q), setattr(f, 'smooth', True)) for f in {f for v in vs for f in v.link_faces}]
for x, y, s in ((-3.2, -2.9, .3), (-2.6, -3.0, .24), (-2.9, -2.55, .22), (3.1, -2.8, .28), (2.6, -2.95, .2)): vs = bmesh.ops.create_uvsphere(m.bm, u_segments=20, v_segments=10, radius=s)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector((x, y, s * .8 + .02))) @ Matrix.Diagonal((1, 1, .78, 1)), verts=vs); q = m.mi('rubo'); [(setattr(f, 'material_index', q), setattr(f, 'smooth', True)) for f in {f for v in vs for f in v.link_faces}]; m.cyl('wood', (x, y, s * 1.62), .03, .1, 'Z', 8)
[m.box('wood', (1.2 + e * .3, -3.0, .5), (.05, .05, 1.0)) for e in (-1, 1)]; m.box('dark', (1.2, -3.02, .62), (.62, .04, .7), 0, R(-6)); m.box('white', (1.2, -3.06, .75), (.4, .01, .05)); m.box('white', (1.2, -3.06, .6), (.3, .01, .05)); m.save('PC Farm stand')
# riverside stage: a curved shell of ribs over a raised deck, wings and lights
m = M(); w, d = 15, 9; m.box('ashlar', (0, 0, .4), (w, d, 1.0)); m.box('lum', (0, 0, .93), (w - .3, d - .3, .08)); [m.box('ashlar', (s * 5.5, -d / 2 - .3 - k * .32, .33 - k * .16), (2.2, .34, .8 - k * .32 + .02)) for s in (-1, 1) for k in range(3)]; n = 9; secs = []
for i in range(n + 1): t = i / n; y = -d / 2 + .6 + t * (d - 1.4); s_ = 1 - .42 * t ** 1.4; secs.append([(7.1 * s_ * math.cos(R(a)), y, .95 + 6.6 * s_ * math.sin(R(a))) for a in range(0, 181, 9)])
for A, B_ in zip(secs, secs[1:]):
    for (p, q), (u, v) in zip(zip(A, A[1:]), zip(B_, B_[1:])):
        for off, c, o in ((0, 'lum', 1), (.16, 'seam', -1)): g = m.bm.faces.new([m.bm.verts.new((x * (1 + off / 7), y, z + off * (z - .95) / 6)) for x, y, z in (p, q, v, u)[::o]]); g.material_index = m.mi(c); g.smooth = True
for S in (secs[0], secs[3], secs[6]): [tube(m, 'white', (p[0] * 1.02, p[1], p[2] * 1.01), (q[0] * 1.02, q[1], q[2] * 1.01), .14, 8) for p, q in zip(S, S[1:])]
f = m.bm.faces.new([m.bm.verts.new(p) for p in secs[-1]]); f.material_index = m.mi('lum'); tube(m, 'dark', (-5.4, -d / 2 + .8, 5.0), (5.4, -d / 2 + .8, 5.0), .06, 8); [(m.cyl('dark', (x, -d / 2 + .8, 4.72), .14, .34, 'Z', 14), m.cyl('sun', (x, -d / 2 + .8, 4.54), .11, .03, 'Z', 14)) for x in (-4, -2.4, -.8, .8, 2.4, 4)]; [m.box('dark', (s * 6.6, -d / 2 + .5, 1.75), (.8, .7, 1.6)) for s in (-1, 1)]; [m.cyl('steel', (s * 6.6, -d / 2 + .14, 1.45 + k * .6), .24, .03, 'Y', 20) for s in (-1, 1) for k in (0, 1)]; m.save('PC Stage')
