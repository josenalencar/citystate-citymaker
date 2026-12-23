# retail.py -- the shops of a retail park by size: small units side by side, supermarket, giant store, a store on two floors, restaurants that stand alone.
# Front -Y, pivot at base centre. Canopies reach over the walk in front. All names are invented.
import os
_d = os.path.dirname(os.path.abspath(__file__)); _src = open(os.path.join(_d, 'props.py')).read(); exec(_src[:_src.index('# ---- ground pieces')])
_src = open(os.path.join(_d, 'places2.py')).read(); exec(_src[:_src.index('# ---- ground: dry earth yard')]); exec(_src[_src.index('def words('):_src.index('# ---- retail park')])
TEXMAP.update({'ashlar': ('lightstone', 2.4), 'clad': ('lumber', 2.2), 'sheetd': ('greysheet', 3.0)}); PAL.update({'ashlar': (.72, .69, .62), 'coping': (.80, .78, .73), 'clad': (.5, .34, .2), 'sheetd': (.3, .33, .37), 'stucco': (.84, .77, .64), 'stucco2': (.74, .56, .40), 'stucco3': (.88, .86, .81), 'rust2': (.52, .24, .16), 'char': (.17, .18, .19), 'teal': (.07, .34, .36), 'plum': (.33, .10, .24), 'mustard': (.80, .56, .10), 'membrane': (.72, .71, .68), 'warm': (.93, .80, .52)})
FR = .06
def glass(m, x, y, z0, w, h, n, frame='char', side=-1):   # a shopfront: glass with posts, a transom and a sill
    m.box('glassw', (x, y, z0 + h / 2), (w, .1, h)); f = y + side * .07
    for k in range(n + 1): m.box(frame, (x - w / 2 + w * k / n, f, z0 + h / 2), (.09, .1, h))
    m.box(frame, (x, f, z0 + h * .76), (w, .08, .08)); m.box(frame, (x, f, z0 + .1), (w, .12, .22)); m.box(frame, (x, f, z0 + h), (w + .1, .14, .12))
def glassx(m, x, y, z0, d, h, n, side, frame='char'):   # the same on a side wall
    m.box('glassw', (x, y, z0 + h / 2), (.1, d, h)); f = x + side * .07
    for k in range(n + 1): m.box(frame, (f, y - d / 2 + d * k / n, z0 + h / 2), (.1, .09, h))
    m.box(frame, (f, y, z0 + h * .76), (.08, d, .08)); m.box(frame, (f, y, z0 + .1), (.12, d, .22)); m.box(frame, (f, y, z0 + h), (.14, d + .1, .12))
def door(m, x, y, w=2.0, h=2.4, side=-1):
    m.box('char', (x, y + side * .06, h / 2 + .05), (w + .2, .12, h + .1)); [m.box('pane', (x + s * w * .25, y + side * .14, h / 2), (w * .44, .05, h - .25)) for s in (-1, 1)]; [m.box('steel', (x + s * .1, y + side * .2, 1.1), (.04, .05, .7)) for s in (-1, 1)]
def awning(m, c, x, y, z, w, out=1.7, drop=.75, stripe=None):   # sloping cloth with a hanging edge
    n = max(2, int(w / .55)) if stripe else 1
    for k in range(n):
        x0, x1 = x - w / 2 + w * k / n, x - w / 2 + w * (k + 1) / n; col = stripe if stripe and k % 2 else c
        for e in (0, .03): quad(m, col, [(x0, y, z - e), (x1, y, z - e), (x1, y - out, z - drop - e), (x0, y - out, z - drop - e)][::-1 if e == 0 else 1])
        m.box(col, ((x0 + x1) / 2, y - out, z - drop - .14), (x1 - x0, .03, .28))
def roof(m, w, d, h, r, units, x0=0, y0=0):   # flat roof behind its parapet, with cooling units, vents and a hatch
    m.box('membrane', (x0, y0, h + .02), (w - .5, d - .5, .06))
    for s in (-1, 1): m.box('coping', (x0 + s * (w / 2 - .15), y0, h + .2), (.34, d, .5)); m.box('coping', (x0, y0 + s * (d / 2 - .15), h + .2), (w, .34, .5))
    for k in range(units):
        x, y = x0 + (k - (units - 1) / 2) * (w * .74 / max(1, units)) + r.uniform(-.6, .6), y0 + r.uniform(-d * .22, d * .26); m.box('white2', (x, y, h + .78), (2.3, 1.7, 1.15)); m.box('char', (x, y - .86, h + .8), (1.7, .04, .7)); m.cyl('char', (x, y, h + 1.38), .55, .08, 'Z', 18); m.box('steel', (x, y, h + .15), (2.5, 1.9, .14))
    for k in range(units + 1): x, y = x0 + r.uniform(-w * .4, w * .4), y0 + r.uniform(-d * .36, d * .36); m.cyl('steel', (x, y, h + .4), .13, .8, 'Z', 10); m.cyl('steel', (x, y, h + .84), .2, .08, 'Z', 10)
def back(m, w, d, docks):   # service side: roller doors with bumpers, a steel door and a lamp
    for k in range(docks): x = (k - (docks - 1) / 2) * 4.6 - w * .12; m.box('white2', (x, d / 2 + .04, 1.9), (3.2, .1, 3.4)); [m.box('steel', (x, d / 2 + .1, .5 + q * .42), (3.2, .04, .05)) for q in range(8)]; [m.box('rubber', (x + s * 1.7, d / 2 + .16, .7), (.25, .3, 1.2)) for s in (-1, 1)]
    m.box('char', (w * .36, d / 2 + .05, 1.1), (1.1, .1, 2.2))

def rb(m, c, ctr, size, r=.05, rz=0, rx=0, seg=2):   # box with round edges
    vs = bmesh.ops.create_cube(m.bm, size=1)['verts']; bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector(ctr)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((*size, 1)), verts=vs)
    es = list({e for v in vs for e in v.link_edges}); res = bmesh.ops.bevel(m.bm, geom=es, offset=min(r, min(size) * .49), segments=seg, profile=.5, affect='EDGES'); i = m.mi(c)
    bev = set(res['faces'])
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = i; f.smooth = f in bev
def hose(m, c, p, q, sag=.35, r=.022, n=14, out=(0, 0, 0)):   # a cable or hose hanging between two points
    p, q, o = Vector(p), Vector(q), Vector(out); P = [p.lerp(q, k / n) + (o - Vector((0, 0, sag))) * (4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
    [tube(m, c, a, b, r, 8) for a, b in zip(P, P[1:])]
def flat(m, c, pts, z0, z1):   # a flat shape of any outline, counter-clockwise, with its edges
    f = m.bm.faces.new([m.bm.verts.new((x, y, z1)) for x, y in pts]); f.material_index = m.mi(c)
    for (a, b), (e, g) in zip(pts, pts[1:] + pts[:1]): f = m.bm.faces.new([m.bm.verts.new(v) for v in ((a, b, z0), (e, g, z0), (e, g, z1), (a, b, z1))]); f.material_index = m.mi(c)

# ---- small shops, 10 m of front each: every one has its own wall, roof line, awning and sign, as in a real strip
def shop(name, wall, sign, text, seed, h=5.4, top='flat', shade='awning', stripe=None, letters='white', w=10, d=16):
    m = M(); r = random.Random(seed); f = -d / 2; m.box('seam', (0, .1, h / 2), (w, d - .2, h)); m.box(wall, (0, f + .2, h / 2 + .4), (w, .4, h + .8)); m.box('coping', (0, f + .2, h + .86), (w + .02, .6, .14))
    for s in (-1, 1): m.box('ashlar', (s * (w / 2 - .42), f - .06, .55), (.84, .34, 1.1)); m.box(wall, (s * (w / 2 - .42), f - .02, h / 2 + .2), (.7, .22, h + .4))
    if top == 'gable': [m.box(wall, (0, f + .2, h + .9 + k * .3), (w * (.72 - k * .14), .4, .3)) for k in range(5)]; m.box('coping', (0, f + .2, h + 2.4), (1.3, .6, .12))
    if top == 'tower': m.box(wall, (0, f + 1.2, h + 1.0), (w * .58, 2.6, 2.4)); m.box('coping', (0, f + 1.2, h + 2.26), (w * .58 + .5, 3.1, .18))
    zs = h - .15 if top == 'flat' else h + .75; gw = w - 1.9; glass(m, 0, f - .02, .1, gw, 3.0, 5); door(m, gw * .2 * (-1 if seed % 2 else 1), f - .12); tw = min(gw * .9, 1.0 * len(text) * .72 + 1.2)
    if shade != 'plain': m.box(sign, (0, f - .1, zs), (tw, .16, 1.15))
    words(m, text, letters, 0, f - (.22 if shade != 'plain' else .08), zs, .9 if len(text) < 9 else .74)
    if shade == 'canopy': m.box('char', (0, f - 1.2, 3.5), (gw + .6, 2.3, .16)); m.box('clad', (0, f - 1.2, 3.4), (gw + .4, 2.1, .06)); [m.box('char', (s * gw * .48, f - 2.2, 1.75), (.12, .12, 3.5)) for s in (-1, 1)]
    else: awning(m, sign, 0, f - .05, 3.95, gw, 1.6, .7, stripe)
    for s in (-1, 1): m.box('char', (s * (w / 2 - .42), f - .22, 2.7), (.18, .2, .42)); m.box('warm', (s * (w / 2 - .42), f - .22, 2.7), (.12, .23, .26))
    roof(m, w, d - .5, h, r, 1, 0, .25); back(m, w, d, 0); b = d / 2
    m.box('ashlar', (0, b + .03, .5), (w, .1, 1.0)); [(m.cyl('steel', (s * (w / 2 - .35), b + .1, h / 2), .06, h, 'Z', 12), m.box('steel', (s * (w / 2 - .35), b + .12, h - .1), (.3, .24, .3))) for s in (-1, 1)]   # service side: plinth, downpipes, lamp, meter, a cooler, a barred window
    m.box('steel', (w * .36, b + .12, 1.05), (.06, .06, .5)); m.box('char', (w * .36, b + .5, 2.5), (1.7, .9, .08)); m.box('char', (w * .36, b + .14, 2.85), (.3, .2, .2)); m.box('warm', (w * .36, b + .2, 2.74), (.22, .14, .05)); m.box('kerb' if 'kerb' in PAL else 'ashlar', (w * .36, b + .45, .06), (1.6, .9, .14))
    m.box('pane', (0, b + .02, 2.5), (1.8, .1, .8)); [m.box('steel', (-.8 + k * .2, b + .1, 2.5), (.03, .03, .84)) for k in range(9)]; m.box('steel', (0, b + .06, 2.06), (2.0, .16, .06)); m.box('grey', (-w * .22, b + .14, 1.55), (.7, .22, .95)); m.cyl('steel', (-w * .22, b + .1, 2.9), .035, 1.8, 'Z', 8)
    rb(m, 'white2', (-w * .36, b + .3, 3.1), (1.0, .42, .8), .04); m.cyl('char', (-w * .36, b + .52, 3.1), .3, .03, 'Y', 20); [m.box('steel', (-w * .36 + s * .4, b + .28, 2.66), (.05, .5, .05)) for s in (-1, 1)]; m.save(name)
shop('PC Shop 1', 'stucco', 'teal', 'BLOOM & CO', 1, stripe='stucco3'); shop('PC Shop 2', 'rust2', 'char', 'NOODLE BAR', 2, 5.8, 'gable'); shop('PC Shop 3', 'stucco3', 'signblue', 'PHONEBOX', 3, 5.2, 'flat', 'canopy')
shop('PC Shop 4', 'clad', 'char', 'DAILY GRIND', 4, 5.6, 'tower', 'canopy', letters='warm'); shop('PC Shop 5', 'ashlar', 'plum', 'NAIL ROOM', 5, 5.4, 'flat', stripe='stucco3'); shop('PC Shop 6', 'stucco2', 'mustard', 'PIZZA DUO', 6, 5.6, 'tower', stripe='stucco3')
# ---- supermarket: long stone and render front, a tall entrance with a pitched porch, trolleys under it
def market(name, w, d, h, wall, sign, text, seed):
    m = M(); r = random.Random(seed); f = -d / 2; m.box('seam', (0, .1, h / 2), (w, d - .2, h)); m.box(wall, (0, f + .25, h / 2 + .4), (w, .5, h + .8)); m.box('coping', (0, f + .25, h + .86), (w + .1, .75, .16)); m.box('ashlar', (0, f - .02, .7), (w, .2, 1.4)); ex = -w * .14; ew = 15
    for k in range(int(w / 7)): x = -w / 2 + 3.5 + k * 7; m.box('ashlar', (x, f - .1, h / 2), (.9, .36, h)) if abs(x - ex) > ew / 2 + .5 else None
    m.box(wall, (ex, f - 1.2, h / 2 + 1.0), (ew, 3, h + 2.0)); glass(m, ex, f - 2.78, .1, ew - 3.4, 4.0, 7); door(m, ex - 2.4, f - 2.85, 2.6); door(m, ex + 2.4, f - 2.85, 2.6)
    for e in (0, .3): [quad(m, 'sheetd', p[::q]) for q in (1, -1) for p in ([(ex - ew / 2 - .8, f - 3.9, h + 1.9 + e), (ex, f - 3.9, h + 4.3 + e), (ex, f + 1.4, h + 4.3 + e), (ex - ew / 2 - .8, f + 1.4, h + 1.9 + e)], [(ex, f - 3.9, h + 4.3 + e), (ex + ew / 2 + .8, f - 3.9, h + 1.9 + e), (ex + ew / 2 + .8, f + 1.4, h + 1.9 + e), (ex, f + 1.4, h + 4.3 + e)])]
    [quad(m, 'clad', [(ex - ew / 2, y, h + 1.95), (ex + ew / 2, y, h + 1.95), (ex, y, h + 4.2)][::s]) for y, s in ((f - 2.7, 1), (f + .3, -1))]; m.box(sign, (ex, f - 2.8, h + .55), (ew - 1.6, .2, 2.1)); words(m, text, 'white', ex, f - 2.94, h + .55, 1.7)
    for t, x in (('BAKERY', 7.0), ('PHARMACY', 14.0)): words(m, t, 'char', x, f - .05, h * .72, .85)
    glass(m, w * .29, f - .06, 1.5, w * .3, 2.2, 6); awning(m, sign, w * .29, f - .05, 4.3, w * .3, 1.5, .6)
    for q in range(2):
        for k in range(8): m.box('steel', (ex + ew / 2 + 1.1 + q * .8, f - 1.0 - k * .3, .72), (.6, .4, .4)); m.box(sign, (ex + ew / 2 + 1.1 + q * .8, f - 1.18 - k * .3, .98), (.6, .05, .05))
    roof(m, w, d - .6, h, r, 5, 0, .3); back(m, w, d, 2); m.save(name)
market('PC Super', 42, 34, 7.4, 'stucco', 'signgreen', 'GREENBASKET', 11)
# ---- giant store: a plain long box with colour bands, a high entrance block with columns, a garden yard at one end
def giant(name, w, d, h, col, col2, text, seed):
    m = M(); r = random.Random(seed); f = -d / 2; m.box('seam', (0, .1, h / 2), (w, d - .2, h)); m.box('store', (0, f + .25, h / 2 + .4), (w, .5, h + .8)); m.box('coping', (0, f + .25, h + .88), (w + .1, .8, .18)); m.box('ashlar', (0, f - .03, .8), (w, .2, 1.6)); [m.box(c, (0, f - .04, z), (w, .1, t)) for c, z, t in ((col, h - .5, 1.0), (col2, h - 1.2, .22))]
    ew = 22; ex = -w * .1; m.box(col, (ex, f - 1.6, h / 2 + 1.3), (ew, 3.8, h + 2.6)); m.box('coping', (ex, f - 1.6, h + 2.7), (ew + .4, 4.2, .24)); words(m, text, 'white', ex, f - 3.56, h + .6, 2.6); m.box(col2, (ex, f - 3.52, h - 1.3), (ew - 2, .08, .2)); glass(m, ex, f - 3.52, .1, ew - 2, 5.2, 10, 'steel'); [door(m, ex + s * 6, f - 3.6, 3.0, 2.6) for s in (-1, 1)]
    m.box('char', (ex, f - 5.4, 5.7), (ew + 2, 4.2, .28)); [m.box('ashlar', (ex + (k - 1.5) * (ew / 3), f - 7.0, 2.8), (.8, .8, 5.6)) for k in range(4)]
    for k in range(5): x = ex + ew / 2 + 5 + k * 5.4; (m.box('glassw', (x, f - .1, 5.0), (3.6, .12, 1.7)), m.box('char', (x, f - .14, 5.0), (.08, .12, 1.7))) if x < w / 2 - 2 else None
    for k in range(3): x = -w / 2 + 3.2 + k * 4.4; m.box('bark', (x, f - 1.3, .3), (3.4, 1.4, .5)); plants(m, x, f - 1.3, 3.1, 1.1, .5, seed + k, 16, ('purple', 'yellowfl', 'grass'), True, (.4, .65))
    words(m, 'HOME & GARDEN', 'char', -w * .39, f - .06, h * .56, .95); roof(m, w, d - .6, h, r, 8, 0, .3); [m.box('pane', (-w / 2 + 5 + i * 7.1, -d / 2 + 5.4 + j * 6.6, h + .16), (1.2, 2.2, .2)) for i in range(int((w - 6) / 7.1) + 1) for j in range(int((d - 7) / 6.6) + 1)]; back(m, w, d, 4); m.save(name)
giant('PC Giant', 60, 44, 9.2, 'signblue', 'sun', 'MAXIMART', 21); giant('PC Giant 2', 52, 40, 8.8, 'signorange', 'char', 'BUILDERS', 22)
# ---- store on two floors
m = M(); r = random.Random(31); w, d, h = 30, 26, 10.4; f = -d / 2; m.box('stucco3', (0, .1, h / 2), (w, d - .2, h)); m.box('ashlar', (0, f + .15, h / 2 + .4), (w, .5, h + .8)); m.box('coping', (0, f + .15, h + .88), (w + .3, .9, .2)); glass(m, 0, f - .12, .1, w - 5, 4.0, 11); glass(m, 0, f - .12, 5.6, w - 5, 2.9, 11); door(m, 0, f - .2, 3.2, 2.7); m.box('char', (0, f - 1.3, 4.6), (w - 3, 2.5, .26)); m.box('clad', (0, f - 1.3, 4.45), (w - 3.3, 2.3, .06))
[m.box('stucco3', (s * (w / 2 - 1.3), f - .2, h / 2 + .4), (2.6, .7, h + .8)) for s in (-1, 1)]; words(m, 'HARPER & LANE', 'char', 0, f - .16, h - .6, 1.35); [glassx(m, s * (w / 2 + .03), -d * .2, z, d * .4, q, 5, s) for s in (-1, 1) for z, q in ((.1, 4.0), (5.6, 2.9))]; roof(m, w, d - .6, h, r, 4, 0, .3); back(m, w, d, 1); m.save('PC Store two')
# ---- restaurants that stand alone: glass on three sides, a drive-through window with its menu board, a terrace
def table(m, x, y, c):
    m.cyl('white2', (x, y, .72), .45, .05, 'Z', 16); m.cyl('steel', (x, y, .36), .04, .7, 'Z', 8); m.cyl('steel', (x, y, 1.5), .03, 2.2, 'Z', 8); dome(m, c, x, y, 2.35, 1.25, .5, 8); [m.box('clad', (x + .8 * math.cos(a), y + .8 * math.sin(a), .44), (.4, .4, .06)) for a in (.4, 1.97, 3.54, 5.11)]; [m.box('char', (x + .8 * math.cos(a), y + .8 * math.sin(a), .2), (.3, .3, .4)) for a in (.4, 1.97, 3.54, 5.11)]
def diner(name, w, d, h, wall, col, col2, text, seed, pitched=False):
    m = M(); r = random.Random(seed); f = -d / 2; m.box(wall, (0, 0, h / 2), (w, d, h)); m.box('ashlar', (0, 0, .45), (w + .16, d + .16, .9)); glass(m, 0, f - .06, .9, w - 2.4, 2.4, 6); door(m, -w * .22, f - .14, 2, 2.6); [glassx(m, s * (w / 2 + .05), -d * .16, .9, d * .5, 2.4, 4, s) for s in (-1, 1)]
    if pitched:
        z0, z1, e = h - .1, h + 3.0, .9; A = [(-w / 2 - e, f - e), (w / 2 + e, f - e), (w / 2 + e, -f + e), (-w / 2 - e, -f + e)]; k = d * .36; B = [(-w / 2 + k, 0), (w / 2 - k, 0)]
        for p in ([(*A[0], z0), (*A[1], z0), (*B[1], z1), (*B[0], z1)], [(*A[1], z0), (*A[2], z0), (*B[1], z1)], [(*A[2], z0), (*A[3], z0), (*B[0], z1), (*B[1], z1)], [(*A[3], z0), (*A[0], z0), (*B[0], z1)]): quad(m, 'sheetd', p); quad(m, 'clad', [(x, y, z - .12) for x, y, z in p][::-1])
        m.box('ashlar', (w * .28, d * .2, h + 1.6), (1.6, 1.2, 4)); m.box(col, (0, f - e - .1, h + .55), (w * .62, .16, 1.3)); words(m, text, 'warm', 0, f - e - .22, h + .55, 1.0)
    else:
        for s in (-1, 1): m.box(col, (s * (w / 2 + .1), 0, h + .15), (.5, d + .7, 1.3)); m.box(col, (0, s * (d / 2 + .1), h + .15), (w + .7, .5, 1.3)); m.box(col2, (s * (w / 2 + .14), 0, h - .42), (.5, d + .8, .16)); m.box(col2, (0, s * (d / 2 + .14), h - .42), (w + .8, .5, .16))
        roof(m, w - .4, d - .4, h, r, 2); m.box(col2, (w * .22, f - .2, h + .7), (4.6, .8, 4.0)); words(m, text.split()[0], 'white' if col2 != 'sun' else 'char', w * .22, f - .65, h + 1.6, 1.05); words(m, text.split()[-1], 'white' if col2 != 'sun' else 'char', w * .22, f - .65, h + .3, 1.05)
        m.box('pane', (w / 2 + .1, d * .3, 1.7), (.2, 1.8, 1.3)); m.box(col, (w / 2 + .9, d * .3, 2.8), (1.7, 2.6, .14)); m.box('char', (w / 2 + 1.0, d / 2 + .6, 1.4), (.16, 1.9, 1.7)); m.box('steel', (w / 2 + 1.0, d / 2 + .6, .4), (.1, .1, .8))
    for k in range(3): table(m, w * .06 + k * 2.9, f - 2.6, (col, 'white'))
    for s in (-1, 1): m.box('bark', (s * (w / 2 - .8) - (0 if s < 0 else 0), f - .75, .25), (1.5, .8, .5)); plants(m, s * (w / 2 - .8), f - .75, 1.3, .6, .5, seed + s, 7, ('whitefl', 'purple'), True, (.35, .5))
    m.box('white2', (-w * .3, d / 2 + .06, 1.1), (1.1, .1, 2.2)); m.save(name)
diner('PC Diner burger', 15, 12, 4.0, 'stucco3', 'signred', 'sun', 'BURGER JACKS', 41); diner('PC Diner grill', 17, 14, 4.2, 'clad', 'char', 'char', 'OAK & EMBER', 42, True); diner('PC Diner coffee', 12, 10, 3.9, 'stucco', 'teal', 'teal', 'COFFEE STOP', 43)
# ---- ground of the car park for people on foot: a paved walk through the bays, zebra crossings over the lanes
m = M(); slab(m, 'stone', 2.6, 5, .1); [m.box('kerb', (s * 1.22, 0, .02), (.16, 5, .22)) for s in (-1, 1)]; m.save('PC Walk bay')
m = M(); slab(m, 'tarmac', 2.6, 6.5); [m.box('line', (0, -3.0 + k * .86, .062), (2.2, .46, .012)) for k in range(8)]; m.save('PC Zebra')

# ---- what stands behind and beside real stores: walled pens for the bins, the fenced garden yard of the giant store, bays for disabled drivers, arrows in the lanes
def pen(name, bins):
    w = 1.9 * bins + .9; d = 3.0; m = M(); m.box('stone', (0, 0, -.2), (w + .5, d + .5, .54)); m.box('stucco', (0, d / 2 - .1, 1.05), (w, .2, 2.0)); [m.box('stucco', (s * (w / 2 - .1), 0, 1.05), (.2, d, 2.0)) for s in (-1, 1)]; m.box('coping', (0, d / 2 - .1, 2.1), (w + .1, .32, .1)); [m.box('coping', (s * (w / 2 - .1), 0, 2.1), (.32, d + .1, .1)) for s in (-1, 1)]
    for k in range(bins):
        x = (k - (bins - 1) / 2) * 1.9; m.box('signgreen', (x, .35, .85), (1.65, 1.35, 1.1)); m.box('signgreen', (x, .35, .28), (1.4, 1.1, .2)); [m.box('char', (x + s * .42, .3, 1.46), (.8, 1.42, .08)) for s in (-1, 1)]; [m.box('steel', (x + s * .87, .35, 1.1), (.1, 1.0, .12)) for s in (-1, 1)]; [m.cyl('rubber', (x + s * .6, .35 + t * .45, .14), .09, .08, 'X', 10) for s in (-1, 1) for t in (-1, 1)]
    for s in (-1, 1):   # gates, one side standing open
        if s < 0: m.box('steel', (-w / 2 - .02, -d / 2 - w / 4, 1.0), (.06, w / 2 - .1, 1.7)); [m.box('steel', (-w / 2 - .06, -d / 2 - w / 4, z), (.05, w / 2 - .1, .09)) for z in (.3, 1.0, 1.75)]
        else: m.box('sheetd', (w / 4, -d / 2 + .02, 1.0), (w / 2 - .1, .06, 1.7)); [m.box('steel', (w / 4, -d / 2 - .03, z), (w / 2 - .1, .05, .09)) for z in (.3, 1.0, 1.75)]
        m.cyl('sun', (s * (w / 2 + .1), -d / 2 - .25, .5), .09, 1.05, 'Z', 12)
    m.save(name)
pen('PC Bin pen', 1); pen('PC Bin pen 2', 2)
m = M(); r = random.Random(61); w, d, h = 14, 26, 4.6; f = -d / 2; m.box('stone', (0, 0, -.2), (w, d, .5))
for x0, y0, x1, y1 in ((-w / 2, f, w / 2, f), (w / 2, f, w / 2, -f), (-w / 2, -f, w / 2, -f), (-w / 2, f, -w / 2, -f)):   # tall mesh fence on a low wall
    l = math.hypot(x1 - x0, y1 - y0); n = int(l / 3.2); along = abs(x1 - x0) > 1; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; S = lambda a, b: (a, .08, b) if along else (.08, a, b)
    m.box('ashlar', (cx, cy, .45), (l, .3, .8) if along else (.3, l, .8)); [m.box('steel', (cx, cy, z), S(l, .07)) for z in (1.6, 2.6, 3.6, h)]
    for k in range(n + 1): t = k / n; m.box('char', (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2), (.18, .18, h))
    for k in range(int(l / .55)): t = (k + .5) * .55 / l; m.box('steel', (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2 + .4), (.035, .035, h - .8))
m.box('signgreen', (0, f - .1, h + .5), (w * .8, .2, 1.3)); words(m, 'GARDEN', 'white', 0, f - .24, h + .5, .95); door(m, 0, f - .1, 3, 2.6)
for k in range(9): m.box('white2', (0, 1.5 + k * 1.25, h + .06), (w - .6, .7, .06))   # shade slats over the back half
for i in range(3):
    for j in range(5):
        x, y = -4.4 + i * 4.4, f + 4.2 + j * 4.3; m.box('clad', (x, y, .62), (2.5, 2.4, .1)); [m.box('clad', (x + a * 1.1, y + b * 1.05, .35), (.1, .1, .55)) for a in (-1, 1) for b in (-1, 1)]; plants(m, x, y, 2.3, 2.2, .68, 70 + i * 5 + j, 12, (('purple', 'whitefl'), ('yellowfl', 'grass'), ('whitefl', 'yellowfl'))[(i + j) % 3], True, (.3, .55))
m.save('PC Garden yard')
m = M(); slab(m, 'tarmac', 2.6, 5); [m.box('line', (x, .1, .062), (.05, 4.6, .012)) for x in (-1.3, 1.3)]; m.box('concrete', (0, 2.0, .12), (1.7, .16, .13)); m.box('signblue', (0, .3, .066), (1.5, 1.6, .012)); m.cyl('white', (.02, .82, .078), .13, .012, 'Z', 14); m.box('white', (-.02, .5, .078), (.12, .42, .012)); m.box('white', (.16, .32, .078), (.4, .1, .012)); m.box('white', (.36, .12, .078), (.1, .36, .012))
[m.cyl('white', (-.06 + .3 * math.cos(a), .16 + .3 * math.sin(a), .078), .05, .012, 'Z', 8) for a in (2.2, 2.8, 3.4, 4.0, 4.6, 5.2)]; m.box('steel', (0, 2.35, .9), (.06, .06, 1.8)); m.box('signblue', (0, 2.31, 1.65), (.34, .04, .46)); m.save('PC Bay blue')
m = M()   # two arrows, one for each direction of a lane that runs along x
for s in (-1, 1): m.box('white', (-s * .35, s * 1.6, .066), (1.3, .16, .012)); flat(m, 'white', [(s * 1.05, s * 1.6), (s * .28, s * 1.6 + s * .4), (s * .28, s * 1.6 - s * .4)], .06, .072)
m.save('PC Arrows')
