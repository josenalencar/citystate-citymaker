# yards.py -- what a freight yard has besides trailers: a warehouse with doors on both long sides, a roofed gate with booths, fuel pumps, painted slots.
# Front -Y, pivot at base centre. All names are invented.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'retail.py')).read(); exec(_src[:_src.index('# ---- small shops')])
def crossdock(name, doors, d, text, seed):
    p = 4.3; w = doors * p + 5; h = 7.2; m = M(); r = random.Random(seed); m.box('seam', (0, 0, h / 2), (w, d, h)); m.box('ashlar', (0, 0, .6), (w + .14, d + .14, 1.2)); [m.box('signblue', (0, s * (d / 2 + .05), h - .6), (w + .1, .12, .8)) for s in (-1, 1)]; [m.box('signblue', (s * (w / 2 + .05), 0, h - .6), (.12, d + .1, .8)) for s in (-1, 1)]
    for s in (-1, 1):
        y = s * d / 2
        for k in range(doors):
            x = (k - (doors - 1) / 2) * p; m.box('white2', (x, y + s * .05, 2.75), (2.7, .12, 3.0)); [m.box('steel', (x, y + s * .12, 1.5 + q * .5), (2.7, .04, .05)) for q in range(6)]
            [m.box('rubber', (x + t * 1.6, y + s * .3, 2.8), (.5, .6, 3.4)) for t in (-1, 1)]; m.box('rubber', (x, y + s * .3, 4.6), (3.7, .6, .45)); [m.box('rubber', (x + t * .95, y + s * .2, 1.0), (.3, .3, .6)) for t in (-1, 1)]; m.box('sun', (x - 1.98, y + s * .1, 1.9), (.12, .08, .5))
        m.box('char', (0, y + s * .75, 5.5), (w - 1, 1.6, .16))
        for k in range(doors + 1): x = (k - doors / 2) * p; m.cyl('sun', (x, y + s * 1.0, .5), .1, 1.0, 'Z', 12)
    e = w / 2; m.box('white2', (e + .05, -d * .22, 1.1), (.12, 1.1, 2.2)); glassx(m, e + .05, d * .1, 1.0, d * .4, 1.4, 5, 1); m.box('char', (e + .7, -d * .22, 2.7), (1.4, 2.4, .12)); [m.box('steel', (e + .3 + k * .3, -d * .22, .1 * (4 - k)), (.3, 1.6, .2 * (4 - k))) for k in range(4)]
    words(m, text, 'white', 0, -d / 2 - .13, h - .6, .66); roof(m, w, d, h, r, 4); [m.box('pane', (-w / 2 + 4 + i * 6.2, t * d * .3, h + .16), (1.3, 2.4, .2)) for i in range(int((w - 6) / 6.2) + 1) for t in (-1, 1)]; m.save(name)
crossdock('PC Cross dock', 10, 20, 'MERIDIAN FREIGHT', 81); crossdock('PC Cross dock small', 5, 16, 'MERIDIAN FREIGHT', 82)
# gate: a flat roof over the way in and out, a booth in the middle, barriers standing open, signals
m = M(); [m.box('ashlar', (x, y, .5), (.6, .6, 1.0)) for x in (-5.4, 5.4) for y in (-2.2, 2.2)]; [m.box('steel', (x, y, 2.9), (.3, .3, 5.0)) for x in (-5.4, 5.4) for y in (-2.2, 2.2)]; m.box('stucco3', (0, 0, 5.75), (13, 6.4, .7)); m.box('signblue', (0, 0, 5.75), (13.1, 6.5, .3)); m.box('membrane', (0, 0, 6.12), (12.6, 6, .06)); m.box('char', (0, 0, 5.38), (12.4, 5.8, .05)); words(m, 'CHECK IN', 'white', 0, -3.3, 5.75, .3)
[m.box('warm', (x, 0, 5.34), (1.4, .3, .05)) for x in (-3, 3)]
for s in (-1, 1):
    m.box('stone', (s * 5.6, 0, .02), (1.5, 6, .24)); m.box('white2', (s * 5.7, .2, 1.4), (1.2, 2.4, 2.6)); glassx(m, s * 5.05, .2, 1.0, 2.0, 1.2, 2, -s); m.box('char', (s * 5.7, .2, 2.75), (1.4, 2.7, .12)); m.box('sun', (s * 5.0, -2.75, .55), (.3, .3, 1.1)); m.box('white', (s * 5.0, -2.75, 2.9), (.1, .1, 4.0)); [m.box('signred', (s * 5.0, -2.75, 1.4 + k * 1.0), (.12, .12, .4)) for k in range(4)]
m.save('PC Yard gate')
# fuel: two pumps on an island under a light roof, a tank beside them
m = M(); m.box('stone', (0, 0, .06), (8.6, 1.4, .3)); [m.box('steel', (x, 0, 2.6), (.26, .26, 5.0)) for x in (-3, 3)]; m.box('stucco3', (0, 0, 5.3), (10, 6.4, .5)); m.box('signred', (0, 0, 5.3), (10.1, 6.5, .2)); m.box('membrane', (0, 0, 5.57), (9.7, 6.1, .05)); [m.cyl('steel', (x, 1.8, 5.75), .07, .4, 'Z', 10) for x in (-3.6, 3.6)]; m.box('white2', (0, 0, 5.03), (9.6, 6.0, .04)); [rb(m, 'warm', (x, y, 5.0), (.8, .8, .06), .02) for x in (-3.2, 0, 3.2) for y in (-1.8, 1.8)]
for x in (-1.4, 1.4):   # a pump: plinth, cabinet, display head on two posts, nozzles in their holsters with hoses
    rb(m, 'char', (x, 0, .3), (1.04, .7, .2), .03); rb(m, 'white2', (x, 0, .84), (.98, .62, .92), .05); rb(m, 'char', (x, 0, 1.4), (.86, .5, .26), .03); rb(m, 'white2', (x, 0, 1.86), (1.04, .6, .72), .07); rb(m, 'signred', (x, 0, 2.3), (1.1, .66, .22), .06)
    for s in (-1, 1):
        rb(m, 'dark', (x, s * .3, 1.92), (.78, .05, .46), .02); m.box('pane', (x - .12, s * .33, 1.98), (.46, .02, .24)); [m.box('white', (x + .25, s * .33, 2.05 - k * .09), (.14, .02, .05)) for k in range(3)]; m.box('signred', (x, s * .315, .98), (.94, .02, .1)); [m.box('steel', (x - .3 + k * .1, s * .315, .6), (.05, .02, .22)) for k in range(7)]
        for k, c in enumerate(('signgreen', 'dark')):
            nx = x - .2 + k * .4; rb(m, 'dark', (nx, s * .28, 1.36), (.2, .14, .3), .03); rb(m, c, (nx, s * .38, 1.42), (.09, .12, .26), .03); tube(m, 'steel', (nx, s * .4, 1.32), (nx, s * .3, 1.16), .02, 8); hose(m, 'rubber', (nx, s * .42, 1.52), (x + (k * 2 - 1) * .54, s * .2, 2.1), .55, .022, 14, (0, s * .16, 0))
for x in (-3, 3): m.box('ashlar', (x, 0, .5), (.5, .5, .6)); rb(m, 'signred', (x, -.24, 1.5), (.2, .16, .5), .04)
[m.cyl('sun', (s * 4.6, 0, .5), .11, 1.0, 'Z', 12) for s in (-1, 1)]; m.save('PC Fuel island')
# paint on the ground: a slot for a trailer, a slot for a car
def slot(name, w, d): m = M(); [m.box('line', (s * w / 2, 0, .066), (.12, d, .012)) for s in (-1, 1)]; m.box('line', (0, d / 2, .066), (w, .12, .012)); m.save(name)
slot('PC Slot', 4.3, 13.6); slot('PC Car slot', 2.6, 5)
# asphalt for the thin strips between two paved pieces: a little lower than both
for k, n in ((4, 'PC Yard joint'), (1, 'PC Yard joint 1')): m = M(); m.box('tarmac', (0, 0, -.205), (k, 1, .5)); m.save(n)
