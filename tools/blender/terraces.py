# terraces.py -- walls, stairs and edges between the levels of a paved place on a slope.
# Local frame: the wall line is y = 0, the low level lies in front of it (-Y, z = 0), the high level behind it (z = RISE).
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'props.py')).read(); exec(_src[:_src.index('# ---- ground pieces')])
TEXMAP.update({'ashlar': ('lightstone', 2.4)}); PAL.update({'pondw': (.07, .17, .17), 'ashlar': (0.72, 0.69, 0.62), 'coping': (0.74, 0.72, 0.67), 'foam': (.62, .72, .74), 'iron2': (0.13, 0.14, 0.15), 'oak': (0.50, 0.33, 0.18), 'lampw': (0.95, 0.88, 0.70)})
RISE = 1.5; BACK = .5
def wall(m, w, x=0, lip=.16):   # a retaining wall with a plinth, a face set back in panels and a coping stone
    m.box('ashlar', (x, .22, RISE / 2 - .4), (w, .44, RISE + .8)); m.box('ashlar', (x, .18, .06), (w, .56, .52)); m.box('coping', (x, .2, RISE + lip / 2 - .02), (w, .6, lip))
    if w > 3: m.box('ashlar', (x, -.03, RISE / 2 + .1), (.5, .16, RISE - .24)); m.box('coping', (x, -.04, RISE + lip / 2 - .02), (.64, .34, lip + .02))   # a broad pier in the middle of a long piece
def rail(m, x0, x1, y, z, h=.95):   # light iron railing with a wooden hand rail
    L = x1 - x0; n = max(1, round(L / 2))
    for k in range(n + 1): m.box('iron2', (x0 + L * k / n, y, z + h / 2), (.05, .05, h))
    m.box('iron2', ((x0 + x1) / 2, y, z + .12), (L, .03, .03)); m.box('oak', ((x0 + x1) / 2, y, z + h), (L + .06, .09, .06)); q = max(1, round(L / .16))
    for k in range(1, q): m.box('iron2', (x0 + L * k / q, y, z + h / 2 + .04), (.016, .016, h - .16))
def steps(m, w, n=10, run=.36, c='coping', y1=.42):   # n risers up to the high level, the top one flush with it
    r = RISE / n
    for k in range(n):
        y0 = y1 - (n - k) * run; m.box('ashlar', (0, (y0 + y1) / 2 + .02, (k + 1) * r - .02 - (k + 1) * r / 2 - .15), (w, y1 - y0 + .02, (k + 1) * r + .3 - .04)); m.box(c, (0, y0 + run / 2 - .015, (k + 1) * r - .02), (w, run + .03, .05))
    return y1 - n * run
def cheek(m, x, y0, y1=.44, w=.5):   # the flank of a stair: two stepped blocks with bowls of flowers
    ym = (y0 + y1) / 2; m.box('ashlar', (x, (ym + y1) / 2, RISE / 2 - .1), (w, y1 - ym, RISE + .7)); m.box('coping', (x, (ym + y1) / 2, RISE + .3), (w + .1, y1 - ym + .1, .1))
    m.box('ashlar', (x, (y0 + ym) / 2, .2), (w, ym - y0, 1.3)); m.box('coping', (x, (y0 + ym) / 2 - .02, .88), (w + .1, ym - y0 + .06, .1))
def bowl(m, x, y, z, r=.36, seed=0):
    m.cyl('coping', (x, y, z + .06), r * .55, .12, 'Z', 14); m.cyl('ashlar', (x, y, z + .24), r, .26, 'Z', 18); m.cyl('soil', (x, y, z + .375), r * .86, .02, 'Z', 16); plants(m, x, y, r * 1.1, r * 1.1, z + .38, seed, 9, ('peony', 'purple', 'whitefl'), True, (.34, .5))

m = M(); wall(m, 4); m.save('PC Wall'); m = M(); wall(m, 2); m.save('PC Wall 2'); m = M(); wall(m, 1); rail(m, -.5, .5, .22, RISE + .12); m.save('PC Wall 1')
m = M(); wall(m, 4); rail(m, -2, 2, .22, RISE + .12); m.save('PC Wall rail'); m = M(); wall(m, 2); rail(m, -1, 1, .22, RISE + .12); m.save('PC Wall rail 2')
# a green wall: a flower bed at the foot, more on top, and leaves hanging over the coping
for nm, sd, rg in (('PC Wall green', 3, ('whitefl', 'purple', 'grass')), ('PC Wall green 2', 8, ('peony', 'yellowfl', 'grass'))):
    m = M(); wall(m, 4); m.box('ashlar', (0, -.62, .1), (4, 1.0, .72)); m.box('coping', (0, -1.08, .47), (4, .16, .08)); m.box('soil', (0, -.54, .47), (4, .96, .04)); plants(m, 0, -.55, 3.7, .7, .48, sd, 26, rg, True, (.42, .72))
    m.box('ashlar', (0, .86, RISE + .1), (4, .78, .5)); m.box('coping', (0, 1.22, RISE + .37), (4, .14, .06)); m.box('soil', (0, .8, RISE + .36), (4, .66, .03)); plants(m, 0, .78, 3.7, .45, RISE + .37, sd + 1, 22, rg, True, (.4, .66)); rnd = random.Random(sd)
    for k in range(13): x = -1.85 + k * .31; card(m, 'vine', (x, -.09 - rnd.random() * .05, RISE + .16), (.2, 0, 0), (0, -.04, -.45 - rnd.random() * .6))
    rail(m, -2, 2, 1.36, RISE); m.save(nm)
# stairs, 6 m and 4 m wide between flanks, with a rail in the middle of the wide one
for nm, w in (('PC Stairs', 6), ('PC Stairs 4', 4)):
    m = M(); iw = w - 1.0; y0 = steps(m, iw)
    for s in (-1, 1): cheek(m, s * (w / 2 - .25), y0); bowl(m, s * (w / 2 - .25), (y0 + (y0 + .44) / 2) / 2, .93, .3, 5 + s)
    if w > 5:
        for t in (0, .5, 1): yy = .2 + (y0 - .2) * t; zz = RISE * (1 - t) + .02 * t; m.box('iron2', (0, yy, zz + .45), (.05, .05, .95))
        tube(m, 'oak', (0, .2, RISE + .92), (0, y0, .94), .04, 8)
    m.save(nm)
# seat steps: three deep tiers to sit on, timber on stone, with green pockets
m = M(); d = 1.15
for k in range(3):
    z = (k + 1) * RISE / 3; y1 = .44; y0 = y1 - (3 - k) * d; m.box('ashlar', (0, (y0 + y1) / 2, z / 2 - .22), (8, y1 - y0, z + .36)); m.box('coping', (0, y0 + d / 2 - .02, z - .03), (8, d + .04, .06))
    for x in ((-2.2, 1.6), (.8, -2.6), (-1.4, 2.4))[k]:
        for q in range(4): m.box('oak', (x, y0 + .1 + q * .125, z + .035), (2.2, .105, .05))
for x, y, z, s in ((3.3, -.9, .98, 2), (-3.4, .0 - .35, 1.48, 5), (-3.5, -2.3, .48, 7)): m.box('ashlar', (x, y, z + .16), (1.0, .8, .4)); m.box('soil', (x, y, z + .37), (.86, .66, .02)); plants(m, x, y, .7, .5, z + .37, s, 10, ('grass', 'purple', 'whitefl'), True, (.4, .7))
m.save('PC Seat steps')
# water stairs: a cascade between two stone flanks into a shallow basin
m = M(); W_ = 3.2; n = 5; rd = .62
for k in range(n):
    z = (k + 1) * RISE / n; y1 = .5; y0 = y1 - (n - k) * rd; m.box('ashlar', (0, (y0 + y1) / 2, z / 2 - .24), (W_, y1 - y0, z + .3)); m.box('pondw', (0, y0 + rd / 2, z - .05), (W_ - .1, rd - .03, .06)); m.box('pondw', (0, y0 - .02, z - RISE / n / 2 - .03), (W_ - .3, .03, RISE / n))
yb = .5 - n * rd
PAL.update({'fall1': (.10, .19, .20), 'fall2': (.14, .235, .245), 'fall3': (.20, .30, .31), 'fall4': (.36, .45, .46)})
rw = random.Random(17)
for k in range(n):   # the water falls as one smooth sheet: the tone changes only from top to bottom, soft waves across catch the light, a thin line of foam lies at the foot
    z = (k + 1) * RISE / n; y0 = .5 - (n - k) * rd; hf = RISE / n if k else RISE / n - .2; C = 40; ph = rw.uniform(0, 6)
    rows = [(0, .03, 'fall2'), (.0, -.03, None), (.10, -.055, None), (.35, -.075, None), (.68, -.088, None), (.9, -.1, None), (1, -.12, None)]; tone = ['fall3', 'fall2', 'fall1', 'fall1', 'fall2', 'fall3']
    def at(c, r):
        x = -1.5 + 3 * c / C; d, y, _ = rows[r]; amp = .013 * min(1, d * 3); return (x, y0 + y + amp * (math.sin(x * 9 + ph) + .6 * math.sin(x * 21 + ph * 2)), z - .005 - hf * d)
    for r in range(len(rows) - 1):
        for c in range(C): quad(m, tone[r], [at(c, r), at(c, r + 1), at(c + 1, r + 1), at(c + 1, r)])
    zf = z - RISE / n - .01 if k else .212
    for q in range(46): sph(m, 'fall4' if q % 5 == 0 else 'fall3', (-1.46 + 2.92 * q / 45 + rw.uniform(-.02, .02), y0 - .125 - rw.random() ** 2 * .05, zf), rw.uniform(.022, .042), .3)
for s in (-1, 1): m.box('ashlar', (s * (W_ / 2 + .2), (yb + .5) / 2, RISE / 2), (.4, .5 - yb, RISE + .8)); m.box('coping', (s * (W_ / 2 + .2), (yb + .5) / 2, RISE + .44), (.5, .6 - yb, .1))
m.box('ashlar', (0, yb - 1.1, -.18), (W_ + 1.6, 2.2, .64)); m.box('coping', (0, yb - 1.1, .16), (W_ + 1.7, 2.3, .07)); m.box('pondw', (0, yb - 1.05, .19), (W_ + 1.0, 1.7, .04)); m.save('PC Cascade')
# end pillar with a lantern
m = M(); m.box('ashlar', (0, .22, .75), (.8, .8, 2.6)); m.box('coping', (0, .22, 2.1), (.96, .96, .14)); m.box('iron2', (0, .22, 2.24), (.34, .34, .14)); m.box('lampw', (0, .22, 2.46), (.26, .26, .32))
for sx in (-1, 1):
    for sy in (-1, 1): m.box('iron2', (sx * .15, .22 + sy * .15, 2.46), (.03, .03, .34))
m.box('iron2', (0, .22, 2.66), (.4, .4, .07)); m.save('PC Pillar')
