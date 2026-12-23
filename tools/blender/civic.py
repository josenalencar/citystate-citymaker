# civic.py -- a fenced substation for solar farms, a clubhouse for sports grounds, a wall of urn niches for cemeteries.
# Front -Y, pivot at base centre.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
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
m = M(); r = random.Random(95); w, d, h = 24, 9, 3.5; m.box('ashlar', (0, -1.5, .1), (w + 2, d + 6, .22)); m.box('brick', (0, 0, h / 2 + .15), (w, d, h)); glass(m, -3, -d / 2 - .05, .5, 13, 2.5, 8, -1) if 'glass' in globals() else m.box('pane', (-3, -d / 2 - .04, 1.75), (13, .1, 2.5))
m.box('char', (0, -1.4, h + .3), (w + 1.6, d + 4.6, .34)); m.box('membrane', (0, -1.4, h + .5), (w + 1.2, d + 4.2, .08)); [m.box('steel', (-w / 2 + .6 + k * (w - 1.2) / 6, -d / 2 - 2.8, h / 2 + .2), (.16, .16, h)) for k in range(7)]; m.box('white2', (7.4, -d / 2 - .06, 1.25), (1.8, .1, 2.2)); m.box('white2', (10, -d / 2 - .06, 1.25), (1.1, .1, 2.2))
[m.box('pane', (-w / 2 + 2 + k * 3.3, d / 2 + .04, 2.7), (1.6, .08, .6)) for k in range(7)]; [m.box('white2', (s * (w / 2 + .04), 1, 1.25), (.1, 1.1, 2.2)) for s in (-1, 1)]; words(m, 'SPORTS CLUB', 'white', 3.4, -d / 2 - 3.75, h + .3, .3)
for k in range(5): x = -9 + k * 3.4; table(m, x, -d / 2 - 1.6, 1.0, 1.0); [chair(m, x + a, -d / 2 - 1.6, 90 * a, 'white') for a in (-.85, .85)]
[m.box('steel', (4 + k * 2.6, 1.5, h + .95), (1.7, 1.3, .8)) for k in range(2)]; m.box('dark', (-w / 2 + 3, d / 2 - 1.6, h + .75), (1.2, 1.2, .5)); m.save('PC Clubhouse')
# columbarium: a stone wall of niches under a small roof, a bench and planted ends
m = M(); r = random.Random(96); m.box('stone', (0, 0, .08), (8.6, 3.0, .16)); m.box('ashlar', (0, .3, 1.4), (7.4, .9, 2.5)); m.box('stone', (0, .3, 2.75), (7.9, 1.4, .2)); m.box('ashlar', (0, .3, .25), (7.7, 1.2, .3))
for s in (-1, 1):
    y = .3 + s * .46
    for i in range(12):
        for j in range(4): x = -3.3 + i * .6; z = .62 + j * .5; m.box('marble' if 'marble' in TEXMAP else 'white', (x, y, z + .2), (.53, .05, .43)); m.box('dark', (x, y + s * .028, z + .22), (.3, .01, .03)); m.box('dark', (x, y + s * .028, z + .15), (.22, .01, .02)); r.random() < .22 and m.box('signred', (x + .18, y + s * .07, z + .1), (.07, .09, .1))
[bush(m, s * 4.0, -.2, .38, seed=k) for k, s in enumerate((-1, 1))]; m.box('wood', (0, -1.05, .5), (2.2, .4, .07)); [m.box('stone', (s * .8, -1.05, .28), (.2, .36, .4)) for s in (-1, 1)]; m.save('PC Columbarium')
