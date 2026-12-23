# farms.py -- what working farms have besides a barn: long open-sided cattle barns, a row of round grain bins with an elevator, a slurry tank.
# Front -Y, pivot at base centre.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
M.split = True   # no texture is stretched over a face larger than itself
def ring_wall(m, c, r, z0, z1, n=48, ribs=0, rc='steel'):
    m.cyl(c, (0, 0, (z0 + z1) / 2), r, z1 - z0, 'Z', n)
# cattle barn: 40 m long, open sides with feed rails and curtains, ridge open for air
m = M(); L_, W = 40, 15; h = 3.9; rise = 2.5; a = math.degrees(math.atan2(rise, W / 2)); sl = math.hypot(W / 2, rise) + .8
m.box('concrete', (0, 0, .06), (W + 3.4, L_ + 1, .2)); m.box('hay', (-4.4, 0, .19), (4.2, L_ - 2, .06)); m.box('hay', (4.4, 0, .19), (4.2, L_ - 2, .06))
for k in range(9):
    y = -L_ / 2 + .4 + k * (L_ - .8) / 8; [m.box('steel', (s * W / 2, y, h / 2), (.24, .24, h)) for s in (-1, 1)]; [m.box('steel', (s * 2.1, y, h / 2 + .7), (.16, .16, h + 1.4)) for s in (-1, 1)]; [tube(m, 'steel', (s * W / 2, y, h - .1), (0, y, h + rise - .15), .1, 8) for s in (-1, 1)]
for s in (-1, 1):
    v = [(s * .45, -L_ / 2 - .7, h + rise), (s * .45, L_ / 2 + .7, h + rise), (s * (W / 2 + .9), L_ / 2 + .7, h - .32), (s * (W / 2 + .9), -L_ / 2 - .7, h - .32)]
    for dz, c in ((.12, 'gsheet'), (0, 'white2')): f = m.bm.faces.new([m.bm.verts.new((x, y, z + dz)) for x, y, z in (v if (s > 0) == (dz == 0) else v[::-1])]); f.material_index = m.mi(c)
    m.box('steel', (s * (W / 2 + .9), 0, h - .28), (.12, L_ + 1.4, .22)); m.box('concrete', (s * W / 2, 0, .55), (.2, L_, .9)); [m.box('steel', (s * W / 2, 0, 1.2 + q * .3), (.06, L_, .05)) for q in range(2)]; m.box('canvas', (s * (W / 2 + .06), 0, 3.35), (.08, L_ - .8, .75)); [m.box('steel', (s * 2.1, 0, .7 + q * .4), (.06, L_ - 1, .05)) for q in range(2)]
    [m.box('steel', (s * 6.0, -L_ / 2 + 1.6 + k * 1.25, .75), (1.9, .06, .06)) for k in range(30)]; [m.box('steel', (s * 6.0, -L_ / 2 + 1.6 + k * 1.25, 1.15), (1.9, .06, .06)) for k in range(30)]
    m.box('seam', (s * (W / 4 + 1.2), -L_ / 2 + .1, h - .25), (W / 2 - 2.4, .12, 1.0)); m.box('seam', (s * (W / 4 + 1.2), L_ / 2 - .1, h - .25), (W / 2 - 2.4, .12, 1.0))
m.box('gsheet', (0, 0, h + rise + .62), (1.7, L_ + 1.4, .1)); [m.box('steel', (s * .5, -L_ / 2 + k * 5, h + rise + .33), (.08, .08, .55)) for s in (-1, 1) for k in range(9)]
m.box('lum', (0, 0, .36), (1.6, L_ - 4, .3))
for s in (-1, 1):
    for k in range(8): y = -L_ / 2 + 2.6 + k * 5; q0, q1 = 2.2, 5.6; zf = lambda q: h + rise - (q - .45) * (rise + .32) / (W / 2 + .45) + .17; v = [(s * q0, y - .55, zf(q0)), (s * q0, y + .55, zf(q0)), (s * q1, y + .55, zf(q1)), (s * q1, y - .55, zf(q1))]; f = m.bm.faces.new([m.bm.verts.new(p) for p in (v[::-1] if s > 0 else v)]); f.material_index = m.mi('pane')
m.save('PC Long barn')
# grain bins: four round corrugated bins, their roofs, a tall leg with spouts to each
m = M(); m.box('concrete', (0, 0, .06), (33, 9.5, .22)); R_ = 3.6
def bin_(x, r, h):
    m.cyl('gsheet', (x, 0, .17 + h / 2), r, h, 'Z', 48); [m.cyl('steel', (x, 0, .17 + (k + .5) * h / 8), r + .045, .07, 'Z', 48) for k in range(8)]
    prof = [(r + .18, h + .1), (r * .55, h + r * .33), (.42, h + r * .57)]; n = 48
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; f = m.bm.faces.new([m.bm.verts.new((x + q * math.cos(t), q * math.sin(t), z)) for q, t, z in ((r0, t0, z0), (r0, t1, z0), (r1, t1, z1), (r1, t0, z1))]); f.material_index = m.mi('sheet'); f.smooth = True
    m.cyl('steel', (x, 0, h + r * .57 + .1), .5, .35, 'Z', 24)
    for k in range(16): t = 2 * math.pi * k / 16; tube(m, 'steel', (x + (r + .1) * math.cos(t), (r + .1) * math.sin(t), h + .2), (x + .5 * math.cos(t), .5 * math.sin(t), h + r * .6), .035, 6)
    m.box('white2', (x, -r - .02, 1.3), (.9, .1, 1.7)); [m.box('steel', (x + r * .72 + s * .22, -r * .72 - .12, h / 2), (.05, .05, h)) for s in (-1, 1)]; [m.box('steel', (x + r * .72, -r * .72 - .12, .5 + q * .4), (.44, .05, .04)) for q in range(int(h / .4))]
xs = [-12.2, -4.4, 3.4]; [bin_(x, R_, 7.6) for x in xs]; bin_(11.4, 2.7, 9.2)
m.box('steel', (-.5, 4.1, 8.5), (.9, .7, 17)); m.box('gsheet', (-.5, 4.1, 17.3), (1.5, 1.2, 1.3)); [m.box('steel', (-.5 + sx * .95, 4.1 + sy * .85, 8.4), (.09, .09, 16.8)) for sx in (-1, 1) for sy in (-1, 1)]; [m.box('steel', (-.5, 4.1 + sy * .85, 1.5 + q * 2), (1.9, .06, .06)) for sy in (-1, 1) for q in range(8)]
[tube(m, 'steel', (-.5, 4.0, 16.8), (x, 0, h_), .16, 12) for x, h_ in zip(xs + [11.4], (9.9, 9.9, 9.9, 11))]; m.save('PC Grain bins')
# slurry tank: a low round concrete tank with steps, rail and stirrer
m = M(); r = 7.6; n = 64
for (ra, za), (rb, zb), c in (((r, 0), (r, 2.6), 'ashlar'), ((r, 2.6), (r - .3, 2.6), 'concrete'), ((r - .3, 2.6), (r - .3, 1.7), 'concrete')):
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; f = m.bm.faces.new([m.bm.verts.new((q * math.cos(t), q * math.sin(t), z)) for q, t, z in ((ra, t0, za), (ra, t1, za), (rb, t1, zb), (rb, t0, zb))]); f.material_index = m.mi(c); f.smooth = c == 'ashlar'
m.cyl('dark', (0, 0, 1.7), r - .3, .1, 'Z', 64); [m.cyl('steel', (r * math.cos(6.283 * k / 32), r * math.sin(6.283 * k / 32), 3.1), .035, 1.0, 'Z', 8) for k in range(32)]
for z in (3.1, 3.58): [tube(m, 'steel', (r * math.cos(6.283 * k / 32), r * math.sin(6.283 * k / 32), z), (r * math.cos(6.283 * (k + 1) / 32), r * math.sin(6.283 * (k + 1) / 32), z), .03, 6) for k in range(32)]
[m.box('steel', (0, -r - .25 - k * .28, 2.45 - k * .28), (1.0, .28, .06)) for k in range(9)]; [tube(m, 'steel', (s * .5, -r - .1, 2.6), (s * .5, -r - 2.7, 0), .05, 8) for s in (-1, 1)]; tube(m, 'signred', (2, -r - 1, 2.4), (1, -r * .4, 1.8), .09, 12); m.box('signred', (2.05, -r - 1.2, 2.2), (.7, .9, .7)); [m.box('steel', (2.05 + a, -r - 1.2 + b, .95), (.08, .08, 1.9)) for a in (-.28, .28) for b in (-.36, .36)]; m.box('steel', (2.05, -r - 1.2, 1.84), (.8, 1.0, .06)); m.cyl('dark', (2.05, -r - 1.2, 2.66), .22, .3, 'Z', 16); m.save('PC Slurry tank')
