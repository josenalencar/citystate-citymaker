# dirt.py OUT.png : a 4 x 4 sheet of our own generated stains: puddles, oil, tyre marks, wall and roof weathering (colour + alpha)
import sys, numpy as np; from PIL import Image
S = 512; rs = np.random.RandomState(7); A = np.zeros((4*S, 4*S, 4), np.float32); yy, xx = np.mgrid[0:S, 0:S] / (S - 1.0) * 2 - 1
def blur(a, k):  # periodic gaussian by fourier
    f = np.fft.fftfreq(S); g = np.exp(-2 * (np.pi * k) ** 2 * (f[:, None] ** 2 + f[None] ** 2)); return np.real(np.fft.ifft2(np.fft.fft2(a) * g))
def noise(k): n = blur(rs.randn(S, S), k); n -= n.mean(); return n / n.std()
def fbm(k): return (noise(k) + .5 * noise(k / 2) + .25 * noise(k / 4)) / 1.32
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def put(r, c, rgb, al):
    edge = sm(1, .93, np.maximum(abs(xx), abs(yy))) if r < 2 else 1
    A[r*S:(r+1)*S, c*S:(c+1)*S, :3] = np.broadcast_to(np.array(rgb, np.float32) if np.ndim(rgb) == 1 else rgb, (S, S, 3)); A[r*S:(r+1)*S, c*S:(c+1)*S, 3] = np.clip(al * edge, 0, 1)
for c in range(4):   # puddles: clear-cut water edge with a damp rim round it
    f = 1.0 - np.hypot(xx * (1 + .25 * (c % 2)), yy * (1.35 - .3 * (c % 2))) * 1.35 + .23 * fbm(46) + .05 * noise(12); put(0, c, (.055, .06, .062), .78 * sm(.02, .07, f) + .2 * sm(-.16, .03, f))
for c in range(4):   # oil: one soaked middle, drips round it
    f = .55 - np.hypot(xx, yy) * 1.1 + .16 * fbm(34); d = np.zeros((S, S))
    for _ in range(26): a, q, r = rs.rand() * 6.283, .25 + rs.rand() * .55, .012 + rs.rand() ** 2 * .05; d = np.maximum(d, sm(r, r * .55, np.hypot(xx - q * np.cos(a), yy - q * np.sin(a))) * (.4 + .4 * rs.rand()))
    put(1, c, (.045, .042, .038), np.maximum(.62 * sm(0, .42, f), d * .6) * (.8 + .12 * noise(5)))
def band(x, m, w): return sm(w, w * .72, abs(x - m))
worn = np.clip(.62 + .28 * fbm(26), .08, 1); tread = .82 + .18 * np.sign(np.sin(yy * np.pi * 34))
t = sum(band(xx, m, .085) for m in (-.62, -.40, .40, .62)); put(2, 0, (.012, .012, .012), t * (.35 + .65 * worn) * tread * .95)                     # lorry, twin tyres
t = sum(band(xx, m, .10) for m in (-.6, .6)) ; put(2, 1, (.014, .014, .014), t * (.3 + .7 * worn) * tread * .8)                                 # car
rad = np.hypot(xx + 1, yy + 1); fade = sm(0, .25, np.arctan2(yy + 1, xx + 1)) * sm(1.5708, 1.32, np.arctan2(yy + 1, xx + 1)); t = sum(band(rad, m, .035) for m in (1.12, 1.21, 1.62, 1.71)); put(2, 2, (.012, .012, .012), t * fade * (.35 + .65 * worn) * .92)   # quarter turn
t = np.maximum(sum(band(xx, m, .09) for m in (-.5, .5)), 0) * sm(-.95, -.3, yy) * sm(1, .7, yy); put(2, 3, (.01, .01, .01), t * np.clip(.75 + .2 * noise(7), 0, 1) * .92)   # braking
def streaks(n, lo, hi):
    a = np.zeros((S, S)); v = (yy + 1) / 2; X = np.arange(S)
    for _ in range(n):
        x, w, l, k = rs.rand() * S, 2 + rs.rand() ** 2 * 15, lo + rs.rand() * (hi - lo), .3 + rs.rand() * .7; dx = np.minimum(abs(X - x), S - abs(X - x))[None]; wob = 1 + .3 * v
        a = np.maximum(a, k * np.exp(-(dx / (w * wob)) ** 2) * sm(l, 0, v))
    return a
g = np.clip(.8 + .22 * fbm(9), 0, 1.2)
for c, (n, al) in enumerate(((46, .60), (26, .5))):   # rust running down from the eaves; first image row is the top of the wall
    s_ = streaks(n, .25, .98); e = sm(.09, 0, (yy + 1) / 2 + .02 * noise(8)) * .55; m = np.clip(.5 + .3 * noise(22), 0, 1)[..., None]; put(3, c, (np.array([.33, .15, .06]) * m + np.array([.20, .11, .065]) * (1 - m)).astype(np.float32), np.maximum(s_, e) * g * al)
h = (1 - yy) / 2; put(3, 2, (.17, .145, .115), .62 * np.clip(sm(.85, 0, h + .13 * fbm(24)) , 0, 1) ** 1.6 * g)   # splash dirt at the foot of a wall
f = fbm(52); put(3, 3, (.16, .125, .095), (.34 * sm(.1, 1.3, f) + .22 * sm(.05, .0, abs(f - .25)) ) * g * sm(1, .75, np.maximum(abs(xx), abs(yy))))   # where water stands and dries on a roof
# the puddles again, last, so the other stains keep their shapes: shallow water with a smooth outline that pales with the sky in the middle, on a wide damp patch without an edge
rs = np.random.RandomState(23)
for c in range(4):
    ax, ay = ((.95, 1.75), (1.15, 1.45), (1.0, 2.0), (1.3, 1.3))[c]; tw = .35 * (c - 1.5); u, v = xx * np.cos(tw) + yy * np.sin(tw), yy * np.cos(tw) - xx * np.sin(tw)
    f = .64 - np.sqrt((u * ax) ** 2 + (v * ay) ** 2) + .12 * noise(70) + .06 * noise(34) + .014 * noise(12); water = sm(.0, .05, f); damp = sm(-.22, .04, f + .03 * noise(16)); mid = sm(.05, .5, f)[..., None]
    col = np.array([.018, .021, .024]) * (1 - water[..., None]) + (np.array([.020, .026, .032]) * (1 - mid) + np.array([.044, .056, .067]) * mid) * water[..., None]; put(0, c, col.astype(np.float32), np.maximum(.38 * damp, .74 * water))
# colours in the file are display values
A[..., :3] = np.where(A[..., :3] <= .0031308, A[..., :3] * 12.92, 1.055 * A[..., :3] ** (1 / 2.4) - .055); Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(sys.argv[1], optimize=True)
