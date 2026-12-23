# monument.py -- the obelisk: stepped base, moulded pedestal with bronze plaques, shaft square to its base, pyramid cap. Front -Y, pivot at base centre.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _s = open(os.path.join(_d, 'estate.py')).read(); exec(_s[:_s.index('# wind farm: the transformer cabin')].replace('__file__', repr(os.path.join(_d, 'estate.py'))))
PAL.update({'granite': (.42, .42, .43), 'sandst': (.72, .64, .50), 'bronze': (.20, .15, .10), 'bronzel': (.42, .31, .17)})
def square(m, c, prof):   # square rings of half-width h at height z, closed on top
    R0 = [[m.bm.verts.new((sx * h, sy * h, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, z in prof]
    for a, b in zip(R0, R0[1:]):
        for i in range(4): f = m.bm.faces.new([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]]); f.material_index = m.mi(c)
    f = m.bm.faces.new(R0[-1]); f.material_index = m.mi(c)
m = M()
square(m, 'stone', [(2.2, 0), (2.2, .26), (2.14, .32)]); square(m, 'stone', [(1.8, .32), (1.8, .58), (1.74, .64)]); square(m, 'stone', [(1.42, .64), (1.42, .9), (1.36, .96)])
square(m, 'granite', [(1.22, .96), (1.22, 1.16), (1.1, 1.3), (1.0, 1.36), (1.0, 2.62), (1.06, 2.7), (1.2, 2.82), (1.2, 2.98), (1.0, 3.06)])
square(m, 'sandst', [(.86, 3.06), (.86, 3.26), (.76, 3.34), (.5, 12.9), (.02, 13.9)])
for sy in (-1, 1):
    m.box('bronzel', (0, sy * 1.005, 1.98), (1.18, .05, .84)); m.box('bronze', (0, sy * 1.03, 1.98), (1.08, .04, .74))
    words(m, '1888', 'bronzel', 0, sy * 1.035, 2.18, .2, sy); [m.box('bronzel', (0, sy * 1.055, 1.98 - k * .1), (w, .014, .03)) for k, w in enumerate((.8, .66, .74))]
for sx in (-1, 1):
    m.box('bronzel', (sx * 1.005, 0, 1.98), (.05, .72, .72)); m.cyl('bronze', (sx * 1.035, 0, 1.98), .29, .04, 'X', 28); m.cyl('bronzel', (sx * 1.05, 0, 1.98), .2, .04, 'X', 28); m.cyl('bronze', (sx * 1.065, 0, 1.98), .12, .04, 'X', 20)
# four corner posts with a sagging chain round the steps
for sx in (-1, 1):
    for sy in (-1, 1): turned(m, 'dark', sx * 2.55, sy * 2.55, [(.13, 0), (.13, .08), (.07, .12), (.06, .72), (.1, .78), (.1, .84), (.02, .94)], 12)
for a, b in (((-2.55, -2.55), (2.55, -2.55)), ((2.55, -2.55), (2.55, 2.55)), ((2.55, 2.55), (-2.55, 2.55)), ((-2.55, 2.55), (-2.55, -2.55))):
    pts = [(a[0] + (b[0] - a[0]) * t / 10, a[1] + (b[1] - a[1]) * t / 10, .74 - .3 * (1 - (t / 5 - 1) ** 2)) for t in range(11)]
    for p, q in zip(pts, pts[1:]): tube(m, 'dark', p, q, .018, 5)
m.save('PC Obelisk')
