# timber.py -- what a sawmill has besides log piles: long closed sheds, a sorting line on legs with its row of bins, wrapped packs of sawn timber.
# Front -Y, pivot at base centre. Nothing copied from a photograph; only the arrangement follows real mills.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
M.split = True   # no texture is stretched over a face larger than itself
def packs(m, x, y, z, w, d, h, r, wrap=False):
    n = int(h / .17)
    if wrap: m.box('white', (x, y, z + h / 2 + .03), (w, d, h)); m.box('white', (x, y, z + h + .04), (w + .02, d + .02, .03)); [m.box('steel', (x, y + q * d, z + h / 2 + .03), (w + .03, .04, h + .03)) for q in (-.3, 0, .3)]; [m.box('lum', (x, y + s * (d / 2 + .005), z + .09 + k * .17), (w * .94, .02, .12)) for s in (-1, 1) for k in range(n)]; return
    for k in range(n): m.box('lum', (x, y, z + .09 + k * .17), (w * r.uniform(.98, 1), d, .13))
    [m.box('dark', (x, y + q * d, z + h / 2), (w + .03, .05, h)) for q in (-.22, .22)]
def mill(name, w, d, wall, seed, open_end):
    r = random.Random(seed); m = M(); h = 6.2; rise = d * .16; a = math.atan2(rise, d / 2); L = math.hypot(d / 2, rise) + .9
    m.box('ashlar', (0, 0, .45), (w + .1, d + .1, .9)); cut = 7 if open_end else 0
    m.box(wall, (cut / 2, 0, h / 2), (w - cut, d, h))                                          # closed part
    for s in (-1, 1):                                                                         # gable ends, stepped finely enough to read as a slope under the roof
        x = s * (w / 2 - .06) if not (s < 0 and cut) else -w / 2 + cut + .06; f = m.bm.faces.new([m.bm.verts.new(v) for v in ((x, -d / 2, h), (x, d / 2, h), (x, 0, h + rise))]); f.material_index = m.mi(wall)
        g = m.bm.faces.new([m.bm.verts.new(v) for v in ((x - s * .1, -d / 2, h), (x - s * .1, 0, h + rise), (x - s * .1, d / 2, h))]); g.material_index = m.mi(wall)
    for s in (-1, 1):
        m.box('gsheet', (0, s * (d / 4 + .2), h + rise / 2 + .02), (w + 1.2, L, .14), 0, R(-s * math.degrees(a)))
        for k in range(int(w / 6)): x = -w / 2 + 4 + k * 6; m.box('pane', (x, s * d * .27, h + rise * .46 + .21), (1.1, d * .26, .06), 0, R(-s * math.degrees(a)))   # rooflights
        m.cyl('steel', (0, s * (d / 2 + .62), h - .12), .11, w + 1.2, 'X', 12); [m.cyl('steel', (x, s * (d / 2 + .14), h / 2), .07, h - .1, 'Z', 10) for x in (-w / 2 + cut + .5, w / 2 - .5)]
    m.box('gsheet', (0, 0, h + rise + .14), (w + 1.2, .7, .16)); [(m.cyl('steel', (x, 0, h + rise + .55), .42, .8, 'Z', 18), m.cyl('steel', (x, 0, h + rise + 1.02), .62, .16, 'Z', 18)) for x in [-w * .32, 0, w * .32]]   # turning vents
    n = max(2, int((w - cut) / 8))
    for k in range(n):
        x = -w / 2 + cut + (k + .5) * (w - cut) / n
        if k % 2 == 0: m.box('char', (x, -d / 2 - .03, 2.35), (4.3, .1, 4.7)); m.box('white2', (x, -d / 2 - .08, 2.2), (3.9, .08, 4.4)); [m.box('steel', (x, -d / 2 - .14, .5 + q * .62), (3.9, .03, .05)) for q in range(7)]; [m.box('sun', (x + t * 2.45, -d / 2 - .4, .55), (.2, .2, 1.1)) for t in (-1, 1)]
        else: m.box('white2', (x - 2, -d / 2 - .06, 1.1), (1.05, .1, 2.2)); m.box('char', (x - 2, -d / 2 - .5, 2.5), (1.6, 1.0, .08)); m.box('pane', (x + 1, -d / 2 - .05, 1.9), (2.6, .08, 1.1)); m.box('steel', (x + 1, -d / 2 - .08, 1.3), (2.8, .12, .08))
        m.box('pane', (x, d / 2 + .05, 4.2), (4.6, .08, .9)); m.box('steel', (x, d / 2 + .08, 3.72), (4.8, .1, .07))
    if cut:                                                                                     # logs go in at the open end on a chain deck
        [m.box('steel', (x, s * (d / 2 - .15), h / 2), (.28, .28, h)) for x in (-w / 2 + .2, -w / 2 + cut / 2) for s in (-1, 1)]; m.box('steel', (-w / 2 + .2, 0, h - .2), (.25, d, .4)); m.box('steel', (-w / 2 + cut / 2, -1, 1.0), (cut + 1.5, 2.6, .22)); [m.box('dark', (-w / 2 + .3 + k * 1.5, -1, .5), (.14, 2.4, .9)) for k in range(5)]; [m.cyl('bark', (-w / 2 + 2.6, -1 + (q - 1.5) * .6, 1.4), .28, 5.2, 'X', 18) for q in range(4)]; [m.cyl('cutend', (-w / 2 + 2.6 - 2.61, -1 + (q - 1.5) * .6, 1.4), .25, .02, 'X', 18) for q in range(4)]
        m.box('dark', (-w / 2 + cut - .02, -1, 2.1), (.1, 3.4, 2.6))
    m.box('sheet', (w * .18, d / 2 + 1.7, 2.1), (6, 3.2, 4.2)); m.box('gsheet', (w * .18, d / 2 + 1.75, 4.72), (6.6, 3.9, .12), 0, R(-8)); m.cyl('steel', (w * .36, d / 2 + 1.4, 4.4), .9, 6.6, 'Z', 24); m.cyl('steel', (w * .36, d / 2 + 1.4, 8.0), .5, .7, 'Z', 24); tube(m, 'steel', (w * .36, d / 2 + 1.4, 7.4), (w * .36, 1, h + rise * .9), .22, 14)   # dust house and cyclone
    m.save(name)
mill('PC Mill', 38, 16, 'seam', 91, True); mill('PC Mill 2', 26, 13, 'sheet', 92, False)
# sorting line: boards run along a roofed deck on legs and drop into bins, packs wait beneath
m = M(); r = random.Random(93); w = 26; m.box('crane', (0, 0, 3.6), (w, 2.6, .3)); [m.box('steel', (x, s * 1.2, 1.75), (.2, .2, 3.5)) for x in [-w / 2 + .3 + k * (w - .6) / 10 for k in range(11)] for s in (-1, 1)]; [m.box('crane', (0, s * 1.35, 3.95), (w, .1, .5)) for s in (-1, 1)]
for k in range(40): m.box('lum', (-w / 2 + .5 + k * .64, r.uniform(-.1, .1), 3.8), (.2, 2.1, .06))
[m.box('steel', (x, s * 1.3, 4.9), (.12, .12, 2.2)) for x in (-w / 2 + .3, -w / 4, 0, w / 4, w / 2 - .3) for s in (-1, 1)]; [m.box('gsheet', (0, s * .95, 6.15), (w + .8, 2.1, .1), 0, R(-s * 12)) for s in (-1, 1)]
for k in range(10): x = -w / 2 + 1.6 + k * (w - .6) / 10; packs(m, x, 0, .1, 1.7, 3.4, .5 + .17 * int(r.uniform(0, 6)), r)
m.box('white2', (w / 2 - 2, -2.6, 4.6), (3.2, 2.4, 2.4)); m.box('pane', (w / 2 - 2, -3.82, 4.9), (2.6, .06, 1.1)); m.box('char', (w / 2 - 2, -2.6, 5.86), (3.5, 2.7, .12)); [m.box('steel', (w / 2 - 2 + a, -3.5, 1.7), (.16, .16, 3.4)) for a in (-1.4, 1.4)]
for k in range(12): m.box('steel', (w / 2 - 4.1 - k * .27, -2.7, 3.35 - k * .28), (.28, 1.0, .06))
[tube(m, 'sun', (w / 2 - 3.9, -2.7 + s * .5, 4.4), (w / 2 - 7.3, -2.7 + s * .5, 1.0), .035, 8) for s in (-1, 1)]; m.save('PC Sorter')
m = M(); r = random.Random(94); [packs(m, x, 0, z, 1.25, 4.2, 1.15, r, True) for x in (-1.4, 0, 1.4) for z in (.12, 1.42)]; [m.box('wood', (0, y, .06), (4.1, .12, .12)) for y in (-1.5, 1.5)]; m.save('PC Lumber white')

# open saw shed: trusses, a band saw with its log carriage on rails, roller table, stacked boards, operator's cabin, dust pipe and heap. 15 x 9.7 m
m = M(); r = random.Random(44); w, d = 14, 9; m.box('kerb', (0, 0, -.04), (w + .6, d + .6, .2)); a = R(13)
for x in (-6.8, -3.4, 0, 3.4, 6.8):
    for s in (-1, 1): m.box('steel', (x, s * d / 2, 2.35), (.18, .24, 4.6)); m.box('sun', (x, s * d / 2, .6), (.22, .28, .9)); tube(m, 'steel', (x, s * (d / 2 - .1), 3.7), (x, s * (d / 2 - 1.1), 4.72), .05, 8)
    tube(m, 'steel', (x, -d / 2, 4.6), (x, d / 2, 4.6), .07, 8); [tube(m, 'steel', (x, s * d / 2, 4.62), (x, 0, 4.62 + d / 2 * math.tan(a)), .07, 8) for s in (-1, 1)]; [tube(m, 'steel', (x, y, 4.6), (x, y * .5, 4.62 + (d / 2 - abs(y) * .5) * math.tan(a)), .04, 6) for y in (-3, -1.5, 0, 1.5, 3)]
for s in (-1, 1): m.box('gsheet', (0, s * (d / 4 + .22), 4.74 + (d / 4 - .22) * math.tan(a)), (w + 1, d / 2 / math.cos(a) + .5, .1), 0, -s * a); m.box('steel', (0, s * (d / 2 + .5), 4.5), (w + 1, .16, .14)); [m.box('steel', (0, s * y, 4.66 + (d / 2 - y) * math.tan(a)), (w + .6, .08, .1)) for y in (.8, 2.2, 3.6)]
m.box('gsheet', (0, 0, 4.86 + d / 2 * math.tan(a)), (w + 1, .5, .07))
for y in (-1.95, -1.05): m.box('steel', (-3.4, y, .16), (6.6, .1, .14))                                      # carriage on rails with a log on it
m.box('signblue', (-3.6, -1.5, .42), (4.6, 1.3, .22)); [m.cyl('dark', (-3.6 + k * 1.9, -1.5 + s * .45, .28), .16, .1, 'Y', 18) for k in (-1, 1) for s in (-1, 1)]; [m.box('sun', (-3.6 + k * 1.5, -.98, .95), (.16, .2, .9)) for k in (-1, 0, 1)]; m.cyl('bark', (-3.6, -1.5, .92), .37, 4.3, 'X', 22); [m.cyl('lum', (-3.6 + s * 2.16, -1.5, .92), .33, .03, 'X', 22) for s in (-1, 1)]
[m.box('steel', (-3.9 + k * 1.7, -3.2, .5), (.14, 2.0, .16), 0, R(6)) for k in (-1, 0, 1)]; [m.box('dark', (-3.9 + k * 1.7, y, .22), (.12, .12, .44)) for k in (-1, 0, 1) for y in (-4, -2.4)]; [m.cyl('bark', (-3.9 + r.uniform(-.1, .1), -3.95 + k * .74, .95 + k * -.07), .32, 4.2, 'X', 20) for k in range(3)]; [m.cyl('lum', (-3.9 + s * 2.12, -3.95 + k * .74, .95 - k * .07), .28, .03, 'X', 20) for k in range(3) for s in (-1, 1)]
x0 = -.3; m.box('signgreen', (x0, -.55, .55), (1.1, .9, 1.0)); m.box('signgreen', (x0, -.35, 1.7), (.5, .4, 3.0))                  # band saw: two wheels, blade, guards
for z in (.95, 2.75): m.cyl('steel', (x0, -.95, z), .62, .14, 'Y', 36); m.cyl('dark', (x0, -1.03, z), .47, .02, 'Y', 32); m.cyl('steel', (x0, -1.05, z), .13, .06, 'Y', 16); [m.box('steel', (x0, -1.04, z), (.09, .02, .94), 0, 0) if k == 0 else tube(m, 'steel', (x0 - .45 * math.cos(R(60 * k)), -1.04, z - .45 * math.sin(R(60 * k))), (x0 + .45 * math.cos(R(60 * k)), -1.04, z + .45 * math.sin(R(60 * k))), .035, 6) for k in range(3)]
[m.box('steel', (x0 + s * .61, -.97, 1.85), (.02, .12, 1.8)) for s in (-1, 1)]; m.box('signgreen', (x0, -.98, 3.42), (1.5, .3, .12)); m.box('sun', (x0 - .62, -.98, 2.5), (.2, .22, .7)); m.box('dark', (x0 + .8, -.4, .5), (.5, .6, .7)); m.cyl('steel', (x0 + .8, -.4, .95), .22, .4, 'X', 20)
[m.box('steel', (3.8, y, .72), (6.2, .1, .16)) for y in (-2.0, -1.0)]; [m.cyl('steel', (.9 + k * .42, -1.5, .78), .07, .95, 'Y', 12) for k in range(15)]; [m.box('dark', (1.0 + k * 1.85, y, .34), (.12, .12, .66)) for k in range(4) for y in (-2.0, -1.0)]; [m.box('lum', (2.2 + k * .3, -1.72 + k * .2, .89 + .055 * (k % 2)), (3.4, .24, .05)) for k in range(3)]   # rollers with fresh boards
packs(m, 5.0, -3.4, .22, 3.6, 1.1, .85, r); packs(m, 1.6, -3.5, .22, 2.4, 1.1, .5, r); [m.box('wood', (x, -3.45, .13), (.12, 1.2, .14)) for x in (.8, 2.4, 3.7, 6.3)]
m.box('cream', (4.7, 2.7, 1.9), (3.2, 2.3, 2.3)); m.box('dark', (4.7, 2.7, .42), (3.3, 2.4, .7)); m.box('gsheet', (4.7, 2.7, 3.1), (3.5, 2.6, .12)); m.box('pane', (4.7, 1.53, 2.2), (2.7, .05, 1.05)); [m.box('white', (4.7 + k * .9, 1.5, 2.2), (.07, .06, 1.1)) for k in (-1.5, -.5, .5, 1.5)]; m.box('pane', (3.08, 2.7, 2.2), (.05, 1.5, 1.0)); m.box('signgreen', (6.32, 2.9, 1.8), (.05, .9, 2.0)); [m.box('steel', (6.55 + k * .26, 2.9, .68 - k * .24), (.3, 1.0, .06)) for k in range(3)]
[tube(m, 'steel', p, q, .17, 14) for p, q in (((x0, -.2, 1.1), (x0, 2.4, 1.1)), ((x0, 2.4, 1.1), (x0, 2.4, 4.0)), ((x0, 2.4, 4.0), (x0, 4.9, 4.0)))]; grid_ = [(-3.2, 2.6)]
for q, (hx, hy) in enumerate(((-3.4, 2.6),)):
    n = 28; ring = [[(hx + rr * 1.7 * math.cos(6.2832 * k / n) * (1 + .07 * math.sin(3 * 6.2832 * k / n)), hy + rr * 1.35 * math.sin(6.2832 * k / n), .06 + 1.15 * (1 - rr) ** 1.2) for k in range(n)] for rr in (1, .8, .6, .4, .2, .04)]
    for A_, B_ in zip(ring, ring[1:]):
        for k in range(n): f = quad(m, 'saw' if 'saw' in PAL or 'saw' in TEXMAP else 'lum', [A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]]); f.smooth = True
[(m.box('dark', (x, y, 4.42), (1.3, .2, .08)), m.box('white', (x, y, 4.37), (1.2, .14, .03))) for x in (-5, -1.7, 1.7, 5) for y in (-1.5,)]; m.cyl('signred', (6.65, -4.38, 1.5), .1, .5, 'Z', 14); m.save('PC Saw shed')
