# civic.py -- a fenced substation for solar farms, a clubhouse for sports grounds, a wall of urn niches for cemeteries.
# Front -Y, pivot at base centre.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
M.split = True   # no texture is stretched over a face larger than itself
# substation: gravel pad in a mesh fence, two transformers with cooling fins and bushings, a busbar frame, a control cabin
m = M(); w, d = 20, 14; m.box('concrete', (0, 0, .05), (w, d, .16)); m.box('ashlar', (0, 0, .02), (w + .8, d + .8, .1))
for s in (-1, 1):
    for k in range(9): m.cyl('steel', (-w / 2 + k * w / 8, s * d / 2, 1.3), .045, 2.5, 'Z', 10)
    for k in range(7): m.cyl('steel', (s * w / 2, -d / 2 + k * d / 6, 1.3), .045, 2.5, 'Z', 10)
    for z in (.2, 1.3, 2.4): m.box('steel', (0, s * d / 2, z), (w, .05, .05)); m.box('steel', (s * w / 2, 0, z), (.05, d, .05))
    for k in range(80): m.box('steel', (-w / 2 + (k + .5) * w / 80, s * d / 2, 1.3), (.022, .022, 2.2))
    for k in range(56): m.box('steel', (s * w / 2, -d / 2 + (k + .5) * d / 56, 1.3), (.022, .022, 2.2))
    m.box('sun', (s * 3, -d / 2 - .04, 1.6), (.5, .03, .4))
for x in (-5.4, .6):
    m.box('concrete', (x, .4, .3), (4.4, 3.6, .5)); m.box('gsheet', (x, .4, 1.75), (2.9, 1.9, 2.4)); m.box('steel', (x, .4, 3.0), (3.1, 2.1, .14))
    for s in (-1, 1): [m.box('gsheet', (x - 1.2 + k * .22, .4 + s * 1.3, 1.7), (.06, .75, 1.9)) for k in range(12)]; m.box('steel', (x, .4 + s * 1.3, 2.7), (2.6, .5, .1))
    for k in (-1, 0, 1): [m.cyl('signred', (x + k * .85, .1, 3.2 + q * .13), .17 if q % 2 else .11, .13, 'Z', 16) for q in range(8)]; m.cyl('steel', (x + k * .85, .1, 4.35), .05, .3, 'Z', 10); tube(m, 'steel', (x + k * .85, .1, 4.5), (x + k * .85, 4.3, 6.2), .03, 8)
    m.cyl('steel', (x, 1.1, 3.55), .38, 2.3, 'X', 20)
for x in (-8.4, -2.4, 3.6): [m.box('steel', (x + a, 4.3, 3.4), (.12, .12, 6.8)) for a in (-.35, .35)]; [tube(m, 'steel', (x - .35, 4.3, .4 + q), (x + .35, 4.3, 1.4 + q), .035, 6) for q in range(6)]
for z in (6.2, 6.75): m.box('steel', (-2.4, 4.3, z), (12.6, .14, .14))
for k in range(9): x = -7.8 + k * 1.35; [m.cyl('signred', (x, 4.3, 5.4 + q * .11), .13 if q % 2 else .085, .11, 'Z', 14) for q in range(6)]; m.box('dark', (x, 4.3, 5.25), (.22, .22, .3))
m.box('white2', (7, 1.5, 1.6), (4, 7, 3.0)); m.box('char', (7, 1.5, 3.16), (4.4, 7.4, .16)); m.box('steel', (4.97, .6, 1.25), (.06, 1.2, 2.2)); m.box('dark', (4.97, 3.4, 2.1), (.06, 1.6, .7)); [m.box('steel', (4.93, 3.4, 1.82 + q * .14), (.06, 1.6, .04)) for q in range(5)]; m.box('sun', (4.93, .6, 1.7), (.04, .35, .35)); m.save('PC Substation')
# clubhouse: brick and glass, a deep roof over a terrace that looks on to the field, changing rooms behind
m = M(); r = random.Random(95); w, d, h = 24, 9, 3.6; m.box('ashlar', (0, -1.5, -.04), (w + 2, d + 6, .2)); m.box('brick', (-7, .4, h / 2 + .15), (10, d - .8, h)); m.box('brick', (9.2, .4, h / 2 + .15), (5.6, d - .8, h))        # changing rooms both sides
for x, bw in ((-7, 10), (9.2, 5.6)):
    for s in (-1, 1): m.box('stone', (x, .4 + s * (d / 2 - .5), h + .32), (bw + .2, .32, .36)); m.box('stone', (x + s * (bw / 2 - .06), .4, h + .32), (.32, d - .6, .36))
    m.box('membrane', (x, .4, h + .2), (bw - .4, d - 1.2, .1))
    n = int(bw / 2.4); [m.box('pane', (x + (k - (n - 1) / 2) * 2.3, -d / 2 + .74, 2.75), (1.5, .1, .7)) for k in range(n)]; [m.box('stone', (x + (k - (n - 1) / 2) * 2.3, -d / 2 + .72, 2.34), (1.7, .2, .1)) for k in range(n)]; [m.box('pane', (x + (k - (n - 1) / 2) * 2.3, d / 2 + .02, 2.75), (1.5, .1, .7)) for k in range(n)]
hh = 5.4; x0 = 2.2; ww = 8.6; m.box('warm', (x0, .5, hh / 2 + .15), (ww, d - .6, hh)); glass(m, x0, -d / 2 + .72, .25, ww - .7, 4.4, 5)                           # the clubroom, taller, all glass to the field
sh = [(-d / 2 - 1.5, hh + 1.35), (d / 2 + 1.0, hh + .25)]                                                                     # one deep sloping roof, high side to the field
ang = math.degrees(math.atan2(sh[0][1] - sh[1][1], sh[1][0] - sh[0][0])); L_ = math.hypot(sh[1][0] - sh[0][0], sh[0][1] - sh[1][1]); m.box('seam', (x0, (sh[0][0] + sh[1][0]) / 2, (sh[0][1] + sh[1][1]) / 2 + .1), (ww + 1.8, L_, .2), 0, R(-ang)); m.box('lum', (x0, (sh[0][0] + sh[1][0]) / 2, (sh[0][1] + sh[1][1]) / 2 - .03), (ww + 1.5, L_ - .3, .08), 0, R(-ang))
for s in (-1, 1): X = x0 + s * (ww / 2 - .1); ya, yb = -d / 2 + .8, d / 2 + .2; zq = lambda y: sh[0][1] + (sh[1][1] - sh[0][1]) * (y - sh[0][0]) / (sh[1][0] - sh[0][0]); [(lambda f: setattr(f, 'material_index', m.mi('warm')))(m.bm.faces.new([m.bm.verts.new(v) for v in vv])) for vv in ([(X + e, ya, hh), (X + e, yb, hh), (X + e, yb, zq(yb)), (X + e, ya, zq(ya))][::o] for e, o in ((.1, 1), (-.1, -1)))]
m.box('pane', (x0, -d / 2 + .8, hh + .55), (ww - .4, .1, .8)); [m.box('wood', (x0 + s * (ww / 2 + .5), -d / 2 - 1.1, hh / 2 + .6), (.22, .22, hh + 1)) for s in (-1, 1)]
for x, bw in ((-7, 9.4), (9.6, 5.6)):                                                                                       # lower terrace roofs over the tables
    m.box('char', (x, -d / 2 - 1, 3.05), (bw, 3.2, .16)); m.box('lum', (x, -d / 2 - 1, 2.94), (bw - .3, 3.0, .05)); [m.box('steel', (x + a * (bw / 2 - .3), -d / 2 - 2.4, 1.6), (.12, .12, 2.8)) for a in (-1, 0, 1)]
m.box('char', (-7, -d / 2 - 2.63, 3.3), (5.6, .08, .75)); words(m, 'SPORTS CLUB', 'white', -7, -d / 2 - 2.69, 3.3, .52)
for k in range(3): x = -10 + k * 3; table(m, x, -d / 2 - 1.1, 1.0, 1.0); [chair(m, x + a, -d / 2 - 1.1, -math.copysign(math.pi / 2, a), 'white') for a in (-.85, .85)]
for x in (0, 4.4): table(m, x, -d / 2 - 2.6, 1.0, 1.0); [chair(m, x + a, -d / 2 - 2.6, -math.copysign(math.pi / 2, a), 'white') for a in (-.85, .85)]
[m.box('sun', (-10.4 + k * 1.15, 1.2, h + .48), (.06, .06, .1)) for k in range(0)]
for i in range(4):
    for q in range(2): m.box('pv' if 'pv' in PAL else 'pane', (-10.2 + i * 1.9, -.6 + q * 2.2, h + .62), (1.75, 1.5, .06), 0, R(14)); m.box('steel', (-10.2 + i * 1.9, -.1 + q * 2.2, h + .42), (1.5, .08, .4))
[m.box('steel', (8.4 + k * 2.2, 1.5, h + .7), (1.4, 1.2, .85)) for k in range(2)]; [m.cyl('dark', (8.4 + k * 2.2, 1.5, h + 1.15), .42, .06, 'Z', 20) for k in range(2)]; [m.box('white2', (s * 12.03, 1, 1.25), (.1, 1.1, 2.2)) for s in (-1, 1)]; m.box('bench' if 'bench' in PAL else 'wood', (9.4, -d / 2 - .2, .55), (3.2, .4, .08)); [m.box('steel', (9.4 + a, -d / 2 - .2, .36), (.08, .36, .34)) for a in (-1.3, 1.3)]; m.save('PC Clubhouse')
# columbarium: a stone wall of niches under a small roof, a bench and planted ends
m = M(); r = random.Random(96); m.box('stone', (0, 0, .08), (8.6, 3.0, .16)); m.box('ashlar', (0, .3, 1.4), (7.4, .9, 2.5)); m.box('stone', (0, .3, 2.75), (7.9, 1.4, .2)); m.box('ashlar', (0, .3, .25), (7.7, 1.2, .3))
for s in (-1, 1):
    y = .3 + s * .46
    for i in range(12):
        for j in range(4): x = -3.3 + i * .6; z = .62 + j * .5; m.box('marble' if 'marble' in TEXMAP else 'white', (x, y, z + .2), (.53, .05, .43)); m.box('dark', (x, y + s * .028, z + .22), (.3, .01, .03)); m.box('dark', (x, y + s * .028, z + .15), (.22, .01, .02)); r.random() < .22 and m.box('signred', (x + .18, y + s * .07, z + .1), (.07, .09, .1))
[bush(m, s * 4.0, -.2, .38, seed=k) for k, s in enumerate((-1, 1))]; m.box('wood', (0, -1.05, .5), (2.2, .4, .07)); [m.box('stone', (s * .8, -1.05, .28), (.2, .36, .4)) for s in (-1, 1)]; m.save('PC Columbarium')
