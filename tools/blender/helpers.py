# plant, bed and furniture helpers, from our Curb Appeal mod
# Run: Blender -b --factory-startup -P props.py -- OUTDIR PROP_0_ALBEDO.png
import os, math
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
PAL.update({'leaf': (0.20, 0.34, 0.12), 'hedge': (0.11, 0.24, 0.09), 'lawn': (0.30, 0.42, 0.16), 'water': (0.18, 0.52, 0.66),
            'pink': (0.80, 0.36, 0.52), 'terracotta': (0.62, 0.30, 0.17), 'cream': (0.86, 0.81, 0.70), 'stone': (0.70, 0.67, 0.61),
            'mulch': (0.24, 0.15, 0.09), 'brick': (0.48, 0.22, 0.14), 'canvas': (0.90, 0.88, 0.82), 'soil': (0.20, 0.14, 0.09),
            'gravel': (0.55, 0.52, 0.47), 'flame': (0.95, 0.55, 0.10), 'sky': (0.40, 0.62, 0.80), 'iron': (0.16, 0.17, 0.18), 'roof': (0.55, 0.25, 0.15)})
# atlas sprites (pixel boxes in the 8192 px Prop_0 atlas, alpha-cut) and tileable surfaces
REG.update({'pinkfl': (6148, 7184, 6400, 7384, 0), 'roses': (6404, 7180, 6656, 7396, 0), 'bluefl': (6156, 7412, 6364, 7676, 0),
            'whitefl': (6380, 7420, 6656, 7680, 0), 'yellowfl': (6440, 7676, 6652, 8012, 0), 'reeds': (6656, 7680, 7172, 8180, 0),
            'grass': (6156, 7804, 6544, 8180, 0), 'leafy1': (7700, 7180, 8180, 7632, 0), 'leafy2': (7188, 7680, 7680, 8180, 0),
            'vine': (7224, 7168, 7648, 7628, 0), 'peony': (7776, 7692, 7928, 7832, 0), 'purple': (7764, 7860, 7916, 8000, 0),
            'orange': (7764, 8040, 7920, 8180, 0), 'picket': (1024, 7172, 2048, 8190, 0),
            'soil': (164, 6884, 436, 7056, 0), 'hedge': (4108, 7180, 6132, 8180, 0), 'water': (5132, 6156, 6132, 7156, 0),
            'pavers': (3084, 5132, 4084, 6132, 0), 'planks': (2078, 18, 3052, 1002, 0), 'tiles': (5132, 12, 6132, 1012, 0)})
# flat colour -> atlas texture, with the metres one copy of the texture covers
TEXMAP = {'wood': ('planks', 1.6), 'stone': ('pavers', 2.2), 'water': ('water', 3.0), 'hedge': ('hedge', 1.4), 'leaf': ('hedge', 1.4),
          'mulch': ('soil', 0.9), 'soil': ('soil', 0.9), 'roof': ('tiles', 2.5)}
FLOWERS = ('pinkfl', 'roses', 'bluefl', 'whitefl', 'yellowfl', 'peony', 'purple', 'orange')
GREENS = ('leafy1', 'leafy2')
BLOOMS = ('peony', 'purple', 'orange')

def split_big(s):   # cut textured faces larger than one copy of their texture, along world axes
    for c in list(s.mats):
        if c not in TEXMAP: continue
        size = TEXMAP[c][1] * .98; mi_ = s.mats.index(c)
        for ax in range(3):
            fs = [f for f in s.bm.faces if f.material_index == mi_]
            if not fs: break
            lo = min(v.co[ax] for f in fs for v in f.verts); hi = max(v.co[ax] for f in fs for v in f.verts); n = int((hi - lo) / size); no = [0, 0, 0]; no[ax] = 1
            for k in range(1, n + 1):
                p = [0, 0, 0]; p[ax] = lo + k * size
                big = [f for f in s.bm.faces if f.material_index == mi_ and min(v.co[ax] for v in f.verts) < p[ax] - .01 and max(v.co[ax] for v in f.verts) > p[ax] + .01 and max(v.co[ax] for v in f.verts) - min(v.co[ax] for v in f.verts) > size]
                if big: bmesh.ops.bisect_plane(s.bm, geom=big + list({e for f in big for e in f.edges}) + list({v for f in big for v in f.verts}), plane_co=p, plane_no=no)
SPLIT = set()
def POST(s):   # box-project textured colours onto their atlas region (called by M.save)
    if getattr(s, 'split', False): split_big(s)
    bm = s.bm; uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap'); bm.normal_update(); rnd = random.Random(len(bm.faces))
    for f in bm.faces:
        c = s.mats[f.material_index]
        if c not in TEXMAP: continue
        reg, size = TEXMAP[c]; n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        pr = [(v.co.x, v.co.y) if ax == 2 else (v.co.y, v.co.z) if ax == 0 else (v.co.x, v.co.z) for v in f.verts]
        mu, mv = min(p[0] for p in pr), min(p[1] for p in pr); su, sv = max(p[0] for p in pr) - mu, max(p[1] for p in pr) - mv; span = max(su, sv, 1e-4)
        k = 1 / size if span <= size else 1 / span; ou, ov = rnd.random() * (1 - su * k), rnd.random() * (1 - sv * k)
        for l, p in zip(f.loops, pr): l[uvl].uv = reg_uv(reg, ou + (p[0] - mu) * k, ov + (p[1] - mv) * k)
        f.material_index = s.mi('tex')

def card(m, reg, p0, ex, ey, flip=False):
    # double-sided alpha quad: bottom edge centred on p0, half-width vector ex, full-height vector ey
    bm = m.bm; uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap'); cl = bm.faces.layers.int.get('card') or bm.faces.layers.int.new('card')
    p0, ex, ey = Vector(p0), Vector(ex), Vector(ey); nrm = ex.cross(ey).normalized() * 0.003; ti = m.mi('tex')
    cs = [p0 - ex, p0 + ex, p0 + ex + ey, p0 - ex + ey]; st = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if flip: st = [(a, 1 - b) for a, b in st]
    for side in (1, -1):
        vs = [bm.verts.new(c + nrm * side) for c in cs]; idx = [0, 1, 2, 3] if side == 1 else [3, 2, 1, 0]
        f = bm.faces.new([vs[i] for i in idx]); f.material_index = ti; f[cl] = 1
        for l, i in zip(f.loops, idx): l[uvl].uv = reg_uv(reg, *st[i])
def clump(m, reg, x, y, z, size, n=3, tilt=40, rot=0.0, flip=False):
    # n cards leaning outward around (x, y): reads as a plant from the city camera above and from the side
    t = math.radians(tilt)
    for k in range(n):
        a = rot + 2 * math.pi * k / n; d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        card(m, reg, (x - d.x * size * 0.15, y - d.y * size * 0.15, z), side * size / 2, d * size * math.cos(t) + Vector((0, 0, size * math.sin(t))), flip)
def tuft(m, reg, x, y, z, w, h, n=2, rot=0.0, flip=False):
    # upright crossed cards (grasses, tall plants)
    for k in range(n):
        a = rot + math.pi * k / n; card(m, reg, (x, y, z), (math.cos(a) * w / 2, math.sin(a) * w / 2, 0), (0, 0, h), flip)
def plants(m, x, y, w, d, z=0.0, seed=0, n=10, regs=FLOWERS, green=True, size=(0.32, 0.5)):
    # a planted bed: leafy ground cover with flower clumps over it
    rnd = random.Random(seed)
    if green:
        for k in range(max(2, n // 2)):
            clump(m, rnd.choice(GREENS), x + (rnd.random() - 0.5) * w, y + (rnd.random() - 0.5) * d, z, size[1] * 1.1, 3, 22, rnd.random() * 6)
    for k in range(n):
        s_ = size[0] + rnd.random() * (size[1] - size[0]); reg = regs[k % len(regs)] if len(regs) < 4 else rnd.choice(regs)
        if reg in BLOOMS: s_ *= 0.45   # one big bloom per sprite: keep it flower-sized
        clump(m, reg, x + (rnd.random() - 0.5) * w, y + (rnd.random() - 0.5) * d, z + 0.03, s_, 3, 35 + rnd.random() * 20, rnd.random() * 6)

def sph(m, c, ctr, r, zs=1.0, sub=1):
    res = bmesh.ops.create_icosphere(m.bm, subdivisions=sub, radius=r); vs = res['verts']
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector(ctr)) @ Matrix.Diagonal((1, 1, zs, 1)), verts=vs); i = m.mi(c)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def bush(m, x, y, r, c='leaf', z=0.0, seed=0):
    # hedge-textured mound with leaf sprites over it, so the outline is leafy, not a faceted ball
    sph(m, c, (x, y, z + r * 0.75), r, 0.8, 2); rnd = random.Random(seed + int(x * 100) + int(y * 37))
    for k in range(3):
        a = rnd.random() * 6.28; clump(m, rnd.choice(GREENS), x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.3, z + r * 0.9, r * 1.5, 3, 25, rnd.random() * 6)
def flowers(m, x, y, w, d, z=0.0, seed=0, n=10, cols=FLOWERS): plants(m, x, y, w, d, z, seed, n, cols)
def bed(m, x, y, w, d, edge='stone'):
    m.box(edge, (x, y, 0.06), (w, d, 0.12)); m.box('mulch', (x, y, 0.08), (w - 0.16, d - 0.16, 0.13))
def pot(m, x, y, r=0.3, h=0.55, plant='leaf', c='terracotta', seed=0):
    m.cyl(c, (x, y, h / 2), r, h, 'Z', 14); m.cyl('soil', (x, y, h - 0.02), r * 0.85, 0.04, 'Z', 14)
    if plant == 'pink' or plant in FLOWERS: plants(m, x, y, r, r, h, seed, 4, (plant,) if plant in FLOWERS else ('pinkfl', 'peony'), True, (0.25, 0.35))
    elif plant == 'grass': tuft(m, 'grass', x, y, h, r * 2.4, r * 3.2, 3, seed)
    else: bush(m, x, y, r * 1.05, plant, h - 0.12, seed)
def chair(m, x, y, rz, c='white', h=0.45, back=0.5, seat=0.46, leg=0.035):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    hs = seat / 2 - 0.03
    m.box(c, P(0, 0, h), (seat, seat, 0.04), rz); m.box(c, P(0, hs + 0.01, h + back / 2), (seat, 0.03, back), rz)
    for dx in (-hs, hs):
        for dy in (-hs, hs): m.box(c, P(dx, dy, h / 2), (leg, leg, h), rz)
def rocker(m, x, y, rz, c='wood'):
    # rocking chair: slatted seat and tall back on two curved runners
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    for dx in (-0.25, 0.25):
        for k in range(6):   # runner: arc of 6 segments
            a0, a1 = math.radians(-40 + k * 13.3), math.radians(-40 + (k + 1) * 13.3); Rr = 1.1
            y0, z0 = Rr * math.sin(a0), Rr - Rr * math.cos(a0); y1, z1 = Rr * math.sin(a1), Rr - Rr * math.cos(a1)
            m.box(c, P(dx, (y0 + y1) / 2, (z0 + z1) / 2 + 0.03), (0.04, math.hypot(y1 - y0, z1 - z0) + 0.01, 0.05), rz, math.atan2(z1 - z0, y1 - y0))
        for dy in (-0.22, 0.2): m.box(c, P(dx, dy, 0.28), (0.04, 0.04, 0.44), rz)
        m.box(c, P(dx, -0.02, 0.62), (0.05, 0.5, 0.04), rz)                     # arm
    for k in range(5): m.box(c, P(0, -0.22 + k * 0.1, 0.46), (0.54, 0.07, 0.03), rz)  # seat slats
    for k in range(5): m.box(c, P(-0.2 + k * 0.1, 0.27, 0.85), (0.06, 0.03, 0.75), rz, math.radians(-12))  # back spindles
    m.box(c, P(0, 0.33, 1.22), (0.56, 0.05, 0.08), rz, math.radians(-12))
def adirondack(m, x, y, rz, c):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    m.box(c, P(0, 0, 0.35), (0.7, 0.75, 0.06), rz, math.radians(-8)); m.box(c, P(0, 0.42, 0.7), (0.7, 0.08, 0.8), rz, math.radians(20))
    for dx in (-0.38, 0.38): m.box(c, P(dx, -0.05, 0.58), (0.12, 0.85, 0.04), rz); m.box(c, P(dx, -0.35, 0.29), (0.06, 0.06, 0.58), rz)
def lounger(m, x, y, rz, c='white', pad='cream'):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    m.box(c, P(0, 0, 0.3), (0.7, 1.95, 0.06), rz); m.box(pad, P(0, -0.15, 0.36), (0.64, 1.4, 0.07), rz)
    m.box(c, P(0, 0.75, 0.6), (0.7, 0.6, 0.06), rz, math.radians(45)); m.box(pad, P(0, 0.72, 0.64), (0.62, 0.5, 0.06), rz, math.radians(45))
    for dx in (-0.3, 0.3):
        for dy in (-0.85, 0.85): m.box(c, P(dx, dy, 0.15), (0.05, 0.05, 0.3), rz)
def umbrella(m, x, y, c='canvas', r=1.3, h=2.4):
    m.cyl('dark', (x, y, h / 2), 0.03, h, 'Z', 6); m.cyl('dark', (x, y, 0.05), 0.25, 0.1, 'Z', 10)
    res = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=8, radius1=r, radius2=0.05, depth=0.45); vs = res['verts']
    bmesh.ops.translate(m.bm, vec=Vector((x, y, h - 0.1)), verts=vs); i = m.mi(c)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def table(m, x, y, w, d, c='wood', h=0.75, legs='dark'):
    m.box(c, (x, y, h), (w, d, 0.05))
    for sx in (-1, 1):
        for sy in (-1, 1): m.box(legs, (x + sx * (w / 2 - 0.08), y + sy * (d / 2 - 0.08), h / 2), (0.05, 0.05, h))
def grill(m, x, y, rz=0.0):
    m.box('dark', (x, y, 0.45), (1.1, 0.55, 0.9), rz); m.box('steel', (x, y, 1.0), (1.0, 0.5, 0.2), rz); m.box('steel', (x, y + 0.2, 1.2), (1.0, 0.1, 0.35), rz)
def pavers(m, w, d, c='stone', z=0.0): m.box(c, (0, 0, z + 0.04), (w, d, 0.08))
def fence(m, x0, y0, x1, y1, c='white', h=1.0, gap=0.16):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / gap)); rz = math.atan2(y1 - y0, x1 - x0)
    for k in range(n + 1):
        t = k / n; m.box(c, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2), (0.08, 0.025, h), rz)
    for z in (0.3, h - 0.2): m.box(c, ((x0 + x1) / 2, (y0 + y1) / 2, z), (math.hypot(x1 - x0, y1 - y0), 0.04, 0.08), rz)
def picket(m, x0, x1, y, h=1.0):
    # the atlas's weathered picket fence, alpha-cut, in 1.2 m panels with posts
    n = max(1, round((x1 - x0) / 1.2)); w = (x1 - x0) / n
    for k in range(n):
        cx = x0 + w * (k + 0.5); card(m, 'picket', (cx, y, 0), (w / 2, 0, 0), (0, 0, h))
    for k in range(n + 1): m.box('wood', (x0 + w * k, y, h * 0.5), (0.09, 0.09, h * 1.02))

