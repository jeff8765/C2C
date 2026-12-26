"""FutureBuildings icons, list b: future buildings on Earth and civic institutions (33 scenes)."""
import math
import numpy as np
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP
from icons_r9_port import ghost

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# =================================================================================================== helpers
def T(cx, cy, ang=0.0, s=1.0):
    """local frame -> picture: u to the right, v down, turned counter-clockwise by ang degrees, scaled by s"""
    a = math.radians(ang)
    ca, sa = math.cos(a) * s, math.sin(a) * s
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def PO(f, pts):
    return poly([f(*p) for p in pts])


def CU(f, pts, n=6):
    return KP.curve_m([f(*p) for p in pts], n)


def TB(f, pts, ws, s=1.0, bend=0.18):
    return KP.tube([f(*p) for p in pts], [w * s for w in ws], bend)


def EL(f, u, v, ru, rv=None, n=44):
    rv = ru if rv is None else rv
    return poly([f(u + ru * math.cos(2 * math.pi * i / n), v + rv * math.sin(2 * math.pi * i / n)) for i in range(n)])


def _stops(t, st):
    ts = [float(a) for a, _ in st]
    cs = np.array([C(c) for _, c in st])
    return np.stack([np.interp(t, ts, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def lg(p0, p1, *st):
    """linear gradient with stops (t, colour) from the point p0 (t = 0) to p1 (t = 1)"""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    return _stops(((XN - x0) * dx + (YN - y0) * dy) / (dx * dx + dy * dy), st)


def rg(cx, cy, r, *st):
    """radial gradient with stops (t, colour); t = 1 at the radius r"""
    return _stops(np.hypot(XN - cx, YN - cy) / r, st)


def halo(cv, x, y, r, col, a=1.0, p=2.0):
    cv.add(col, (np.clip(1 - np.hypot(XN - x, YN - y) / r, 0, 1) ** p * a).astype(np.float32))


def gshadow(cv, x, y, rx, ry, a=0.5, b=0.016):
    cv.mul(blur(ell(x, y, rx, ry), b), a)


def layer(cv, fn, m):
    """run fn() and keep what it painted only inside the mask m"""
    old = cv.img.copy()
    fn()
    a = np.clip(m, 0, 1)[..., None]
    cv.img = (old * (1 - a) + cv.img * a).astype(np.float32)


def sparks(cv, x, y, n, L, a0, a1, w=0.009, g=0.35, cols=('#fff6c8', '#ffd04a', '#ff9a2a')):
    """glowing streaks that fly from (x, y) between the screen angles a0 .. a1 (degrees clockwise from +x) and fall"""
    ms = [Z() for _ in cols]
    for i in range(n):
        a = math.radians(cv.rng.uniform(a0, a1))
        l = L * cv.rng.uniform(0.40, 1.0)
        t0 = cv.rng.uniform(0.15, 0.70)
        t1 = min(1.0, t0 + cv.rng.uniform(0.18, 0.35))
        q = [(x + math.cos(a) * l * t, y + math.sin(a) * l * t + g * l * t * t) for t in (t0, 0.5 * (t0 + t1), t1)]
        k = i % len(cols)
        ms[k] = np.maximum(ms[k], KP.tube(q, [w * 0.45, w, w * 0.7]))
    for m, c in zip(ms, cols):
        cv.glow(m, c, 0.010, 0.9)
        cv.over(c, m)


def beam(cv, p0, p1, w, col, core='#ffffff', a=1.0, w1=None):
    """a beam of light: wide soft glow, clear colour, white core"""
    w1 = w if w1 is None else w1
    m = KP.tube([p0, p1], [w, w1])
    cv.glow(m, col, 0.030, 0.85 * a)
    cv.over(col, m * 0.95 * a)
    cv.over(core, KP.tube([p0, p1], [w * 0.42, w1 * 0.42]) * a)


def tone(cv, m, amt=0.2, scale=22, octv=3):
    """uneven tone on a surface"""
    n = noise(cv.rng, scale, octv)
    cv.mul(np.clip(0.62 - n, 0, 1) * 2 * m, amt)
    cv.add('#ffffff', np.clip(n - 0.55, 0, 1) * m * amt * 0.7)


def bolt(cv, x, y, r=0.010, col='#c8d0d8'):
    cv.shape(ell(x, y, r), col, bevel=r * 0.7, gloss=0.6, shadow=0.1, outline=0.6, ow=0.005)


def profile(cv, hx, hy, hr, d, skin, hairc=None):
    """a head seen from the side"""
    s = hr / 0.0785
    m = KP.head(cv, hx, hy, s, d, skin)
    if hairc is not None:
        KP.hair(cv, hx, hy, s, d, hairc)
    return m


def front_head(cv, hx, hy, hr, skin, hairc, kind='hair', mood=1, d=1, neck=True, coat='#888888'):
    """a head with a face seen from the front"""
    if neck:
        nk = KP.tube([(hx, hy + hr * 0.5), (hx, hy + hr * 1.55)], [hr * 1.0, hr * 1.05])
        cv.shape(nk, darken(skin, 0.14), bevel=hr * 0.4, gloss=0.1, shadow=0, outline=0.4, ow=0.006)
    hm, ears, _ = KP.back_head_m(hx, hy, hr)
    if kind == 'long':
        b = KP.curve_m([(hx + q * hr, hy + v * hr) for q, v in ((0, -1.24), (-0.72, -1.05), (-1.14, -0.42), (-1.22, 0.55), (-1.08, 1.35), (-0.62, 1.55), (0, 1.45),
                                                             (0.62, 1.55), (1.08, 1.35), (1.22, 0.55), (1.14, -0.42), (0.72, -1.05))], 5)
        cv.shape(b, hairc, bevel=hr * 0.35, gloss=0.3, shadow=0.15, outline=0.5, ow=0.006)
        if neck:
            cv.shape(nk, darken(skin, 0.14), bevel=hr * 0.4, gloss=0.1, shadow=0, outline=0.3, ow=0.006)
    cv.shape(ears, darken(skin, 0.06), bevel=hr * 0.08, gloss=0.1, shadow=0, outline=0.4, ow=0.006)
    cv.shape(hm, skin, bevel=hr * 0.5, gloss=0.2, shadow=0.15, outline=0.5, ow=0.007)
    KP.front_face(cv, hx, hy, hr, skin, hairc if hairc is not None else '#4a3a2c', d * 0.6, mood)
    if hairc is not None and kind != 'bald':
        q = lambda u, v: (hx + u * hr, hy + v * hr)
        fr = KP.curve_m([q(-1.03, 0.16), q(-1.0, -0.55), q(-0.52, -1.05), q(0, -1.18), q(0.52, -1.05), q(1.0, -0.55), q(1.03, 0.16), q(0.84, -0.22), q(0.60, -0.52),
                         q(-d * 0.28, -0.62), q(-0.60, -0.48), q(-0.84, -0.20)], 5)
        cv.shape(fr, hairc, bevel=hr * 0.25, gloss=0.35, shadow=0, outline=0.35, ow=0.005)
    return hm


# =================================================================================================== 1  forge of war machines
def robot_arm(cv, S, E, Wr, tip, k=1.0, col='#ff9d1c'):
    """an industrial robot arm: shoulder, elbow, wrist, welding tip"""
    dk = '#23262c'
    cv.shape(KP.tube([S, (0.5 * (S[0] + Wr[0]), 0.5 * (S[1] + Wr[1]) - 0.02), Wr], [0.020 * k] * 3), '#15161a', bevel=0.007, gloss=0.4, shadow=0.1)
    cv.shape(KP.tube([S, E], [0.125 * k, 0.100 * k]), col, bevel=0.035 * k, gloss=0.55)
    cv.shape(KP.tube([Wr, tip], [0.050 * k, 0.018 * k]), '#aab4be', bevel=0.012, gloss=0.8)
    cv.shape(KP.tube([E, Wr], [0.092 * k, 0.058 * k]), lighten(col, 0.06), bevel=0.028 * k, gloss=0.55)
    for (x, y), r in ((S, 0.058), (E, 0.050), (Wr, 0.030)):
        cv.shape(ell(x, y, r * k), dk, bevel=0.012, gloss=0.6, shadow=0.15)
        cv.shape(ell(x, y, r * k * 0.52), '#d6dde4', bevel=0.010, gloss=0.8, shadow=0, outline=0.4)


@reg
def war_machine_forge():
    """two robot arms weld a tank whose rear is still a bare skeleton"""
    cv = Canvas(7136)
    cv.fill(rg(0.5, 0.60, 0.72, (0, '#c23a10'), (0.45, '#5a140a'), (1.0, '#0d0507')))
    for x in (0.23, 0.50, 0.77):                                             # furnace doors far behind
        m = union(rect(x - 0.075, 0.27, x + 0.075, 0.62), ell(x, 0.27, 0.075))
        cv.shape(union(rect(x - 0.095, 0.26, x + 0.095, 0.62), ell(x, 0.26, 0.095)), '#2a0f0c', bevel=0.012, shadow=0.2)
        cv.over(vgrad('#8c1e08', '#ff7a1a', 0.2, 0.62), m)
        cv.over('#2a0f0c', union(*[rect(x - 0.08, y, x + 0.08, y + 0.016) for y in (0.30, 0.38, 0.46, 0.54)]) * m)
    cv.mul(band(-0.1, 0.62), 0.45)
    cv.over(vgrad('#3a1410', '#0b0608', 0.80, 1.0), band(0.80, 1.1))
    halo(cv, 0.5, 0.86, 0.55, '#ff5a1a', 0.35)
    # --- tracks and wheels
    path = [(0.165, 0.685), (0.835, 0.685), (0.905, 0.745), (0.815, 0.875), (0.215, 0.875), (0.095, 0.745)]
    tr = KP.curve_m([(0.17, 0.672), (0.50, 0.668), (0.83, 0.672), (0.905, 0.705), (0.905, 0.775), (0.825, 0.878), (0.50, 0.890), (0.215, 0.878), (0.095, 0.775), (0.095, 0.705)], 5)
    cv.shape(tr, '#34383f', bevel=0.016, gloss=0.3, shadow=0.5)
    inn = KP.curve_m([(0.19, 0.712), (0.50, 0.708), (0.81, 0.712), (0.862, 0.735), (0.795, 0.838), (0.50, 0.848), (0.235, 0.838), (0.138, 0.735)], 5)
    cv.shape(inn, '#0c0d10', bevel=0.010, depth=-0.6, gloss=0, shadow=0, outline=0.5)
    for x in np.arange(0.14, 0.90, 0.050):                                   # links of the chain
        cv.mul(line([(x, 0.666), (x + 0.004, 0.700)], 0.009), 0.55)
        cv.mul(line([(x + 0.02, 0.856), (x + 0.02, 0.892)], 0.009), 0.55)
    for x in (0.255, 0.378, 0.500, 0.622, 0.745):
        cv.shape(ell(x, 0.800, 0.056), '#7c8792', bevel=0.016, gloss=0.6, shadow=0.25)
        cv.shape(ell(x, 0.800, 0.024), '#ff9d1c', bevel=0.010, gloss=0.6, shadow=0, outline=0.5)
    # --- hull: armour in front, bare ribs behind
    hull = [(0.075, 0.655), (0.165, 0.575), (0.80, 0.565), (0.895, 0.615), (0.880, 0.690), (0.115, 0.690)]
    hm = poly(hull)
    cv.shape(hm, '#2a1210', bevel=0.010, gloss=0, shadow=0.3)
    cv.over(lg((0.55, 0), (0.9, 0), (0, '#ff7a1a'), (1, '#8c1e08')), hm * blur(rect(0.60, 0.59, 0.87, 0.675), 0.008) * 0.85)
    ribs = union(*[line([(x, 0.572), (x + 0.008, 0.686)], 0.018) for x in (0.625, 0.690, 0.755, 0.82)], line([(0.58, 0.572), (0.80, 0.572), (0.888, 0.618)], 0.020), line([(0.58, 0.684), (0.878, 0.684)], 0.020))
    cv.shape(rrect(0.640, 0.600, 0.800, 0.672, 0.012), '#b8481a', bevel=0.012, gloss=0.5, shadow=0.2)
    for x in (0.665, 0.700, 0.735, 0.770):
        cv.shape(rect(x - 0.010, 0.588, x + 0.010, 0.640), '#ffb040', bevel=0.006, gloss=0.5, shadow=0.1)
    cv.shape(ribs * hm, '#7d8a97', bevel=0.007, gloss=0.6, shadow=0.3)
    ar = poly([(0.075, 0.655), (0.165, 0.575), (0.585, 0.568), (0.560, 0.690), (0.115, 0.690)])
    cv.shape(ar, lg((0.1, 0.56), (0.12, 0.70), (0, '#c2ccd6'), (0.35, '#8c99a6'), (1, '#4c5762')), bevel=0.016, gloss=0.6, shadow=0.2)
    for x in (0.21, 0.32, 0.43, 0.53):
        bolt(cv, x, 0.665, 0.008)
    # --- turret and gun
    cv.shape(KP.tube([(0.40, 0.505), (0.075, 0.470)], [0.050, 0.038]), '#8c99a6', bevel=0.016, gloss=0.8)
    cv.shape(KP.tube([(0.125, 0.476), (0.070, 0.470)], [0.060, 0.060]), '#6c7884', bevel=0.014, gloss=0.7, shadow=0.1)
    tu = KP.curve_m([(0.325, 0.575), (0.335, 0.500), (0.395, 0.432), (0.50, 0.418), (0.610, 0.430), (0.665, 0.500), (0.675, 0.575), (0.50, 0.582)], 5)
    cv.shape(tu, lg((0.4, 0.42), (0.5, 0.60), (0, '#d2dbe4'), (0.4, '#97a4b1'), (1, '#4f5a66')), bevel=0.030, gloss=0.7, shadow=0.35)
    cv.shape(rrect(0.455, 0.395, 0.555, 0.428, 0.012), '#6c7884', bevel=0.010, gloss=0.6, shadow=0.1)
    cv.over('#ff5a2a', rrect(0.365, 0.488, 0.435, 0.510, 0.008))
    cv.glow(rrect(0.365, 0.488, 0.435, 0.510, 0.008), '#ff4a1a', 0.012, 0.9)
    # --- the two welders
    w1, w2 = (0.315, 0.560), (0.690, 0.565)
    cv.shape(rect(-0.1, 0.052, 1.1, 0.088), '#4a4f58', bevel=0.010, gloss=0.4, shadow=0.4)
    for x in (0.255, 0.745):
        cv.shape(rrect(x - 0.075, 0.060, x + 0.075, 0.125, 0.012), '#6c7480', bevel=0.012, gloss=0.5, shadow=0.4)
    robot_arm(cv, (0.255, 0.150), (0.130, 0.295), (0.268, 0.440), (0.312, 0.548), 0.95)
    robot_arm(cv, (0.745, 0.150), (0.875, 0.300), (0.738, 0.445), (0.692, 0.553), 0.95)
    for (x, y), a, b in ((w1, 60, 215), (w2, -30, 120)):
        halo(cv, x, y, 0.20, '#bfe2ff', 0.75)
        sparks(cv, x, y, 15, 0.24, a, b, 0.012)
        cv.over('#ffffff', star(x, y, 0.055, 8, 0.32, soft=1.0))
        cv.glow(ell(x, y, 0.022), '#dff2ff', 0.022, 1.6)
    return fin(cv, 'steel')


# =================================================================================================== 2  photonic uplink
@reg
def photonic_uplink_array():
    """three laser trunks through a gap in the evening clouds up to a lattice of satellites"""
    cv = Canvas(7137)
    cv.fill(lg((0, 0), (0, 0.80), (0, '#090c2c'), (0.38, '#2a2263'), (0.68, '#8a3f7a'), (0.86, '#e2705c'), (1.0, '#ffb870')))
    K.stars(cv, 45, region=lambda x, y: y < 0.40)
    P = [(0.335, 0.212), (0.500, 0.140), (0.670, 0.212)]                      # the lattice above
    Q = [(0.165, 0.138), (0.838, 0.138)]
    net = union(*[line([a, b], 0.008) for a, b in ((P[0], P[1]), (P[1], P[2]), (P[0], P[2]), (Q[0], P[0]), (Q[1], P[2]), (Q[0], P[1]), (Q[1], P[1]))])
    cv.glow(net, '#7fd8ff', 0.012, 0.7)
    cv.over('#a8e6ff', net * 0.75)
    # --- clouds left and right of the gap
    def cloud(items, top, low):
        m = union(*[ell(x, y, a, b) for x, y, a, b in items])
        y0, y1 = min(y - b for x, y, a, b in items), max(y + b for x, y, a, b in items)
        cv.shape(m, vgrad(top, low, y0, y1), bevel=0.035, gloss=0.0, shadow=0, outline=0.25, grad=0)
    cloud([(0.02, 0.44, 0.17, 0.055), (0.16, 0.475, 0.15, 0.050), (0.10, 0.415, 0.09, 0.055), (0.24, 0.500, 0.10, 0.035)], '#5a4690', '#ff9aa0')
    cloud([(0.99, 0.42, 0.17, 0.060), (0.86, 0.465, 0.15, 0.050), (0.91, 0.395, 0.09, 0.055), (0.77, 0.495, 0.10, 0.034)], '#5a4690', '#ff9aa0')
    ends = [((0.215, 0.665), P[0], '#2fff7a'), ((0.500, 0.610), P[1], '#cfe4ff'), ((0.790, 0.665), P[2], '#ff2f55')]
    for a, b, c in ends:
        beam(cv, a, b, 0.030, c, w1=0.018)
    for x, y, a, b, c in ((0.290, 0.520, 0.07, 0.022, '#2fff7a'), (0.725, 0.520, 0.07, 0.022, '#ff2f55')):    # the beams light the rims of the clouds
        cv.add(c, blur(ell(x - 0.02 if x < 0.5 else x + 0.02, y - 0.01, a, b), 0.02) * 0.55)
    cloud([(0.06, 0.560, 0.15, 0.030), (0.20, 0.572, 0.08, 0.020)], '#a05c94', '#ffb890')
    cloud([(0.95, 0.555, 0.15, 0.030), (0.82, 0.570, 0.08, 0.020)], '#a05c94', '#ffb890')
    # --- satellites
    for i, (x, y) in enumerate(P + Q):
        s = 1.0 if i < 3 else 0.80
        f = T(x, y, (-14, 0, 14, -20, 20)[i], s)
        for g in (-1, 1):
            cv.shape(PO(f, [(g * 0.024, -0.021), (g * 0.080, -0.021), (g * 0.080, 0.021), (g * 0.024, 0.021)]), '#3f7cf0', bevel=0.006, gloss=0.7, shadow=0, outline=0.6, ow=0.007)
        cv.shape(PO(f, [(-0.022, -0.028), (0.022, -0.028), (0.022, 0.028), (-0.022, 0.028)]), '#ffd668', bevel=0.010, gloss=0.8, shadow=0, outline=0.6, ow=0.007)
    for (x, y), c in zip(P, ('#7affae', '#ffffff', '#ff8a9c')):
        cv.glow(ell(x, y + 0.026, 0.012), c, 0.018, 1.3)
    # --- ridge with the three domes
    r = KP.curve_m([(-0.2, 1.2), (-0.2, 0.80), (0.06, 0.785), (0.215, 0.770), (0.36, 0.760), (0.50, 0.715), (0.64, 0.750), (0.79, 0.775), (0.95, 0.800), (1.2, 0.82), (1.2, 1.2)], 5)
    cv.shape(r, vgrad('#3a2c5c', '#0c0a1e', 0.72, 0.98), bevel=0.02, gloss=0, shadow=0, outline=0.4)
    cv.mul(np.clip(noise(cv.rng, 16, 3) - 0.45, 0, 1) * 2 * r, 0.45)
    for x, y, k in ((0.215, 0.800, 1.0), (0.790, 0.805, 1.0), (0.500, 0.755, 1.08)):
        w = 0.112 * k
        cv.shape(rect(x - w * 0.92, y - 0.030, x + w * 0.92, y + 0.052), hgrad('#f4f2fa', '#8a86a8', x - w, x + w), bevel=0.012, gloss=0.2, shadow=0.4)
        d = ell(x, y - 0.026, w, w * 0.98) * band(-1, y - 0.024)
        cv.shape(d, lg((x - w, y - w), (x + w, y), (0, '#ffffff'), (0.5, '#dcd8ea'), (1, '#8078a0')), bevel=0.030, gloss=0.7, shadow=0.2)
        cv.shape(poly([(x - w * 0.20, y - w * 1.22), (x + w * 0.20, y - w * 1.22), (x + w * 0.25, y - 0.040), (x - w * 0.25, y - 0.040)]) * d, '#12102a', bevel=0.004, gloss=0, shadow=0, outline=0.4)
        cv.shape(rect(x - 0.018, y + 0.006, x + 0.018, y + 0.052), '#ffca70', bevel=0.004, gloss=0, shadow=0, outline=0.5)
    for a, b, c in ends:
        f = 0.13
        beam(cv, (a[0], a[1] + 0.045), (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), 0.032, c)
        cv.glow(ell(a[0], a[1] + 0.040, 0.02), c, 0.03, 1.2)
    return fin(cv, 'steel')


# =================================================================================================== 3  planetary defence
LANDS = {
    'africa': [(-17, 15), (-16, 21), (-10, 29), (-6, 35), (3, 37), (10, 37), (11, 33), (20, 31), (25, 32), (32, 31), (35, 27), (38, 19), (43, 12), (51, 12), (47, 4), (41, -2), (40, -10), (35, -19),
               (35, -24), (32, -28), (27, -34), (19, -34), (15, -27), (12, -17), (13, -8), (9, -1), (9, 4), (4, 6), (-4, 5), (-8, 4), (-13, 9)],
    'europe': [(-9, 37), (-9, 43), (-2, 43), (-4, 48), (2, 51), (8, 54), (14, 54), (21, 55), (28, 60), (30, 68), (40, 67), (50, 68), (60, 68), (60, 50), (50, 45), (40, 42), (28, 41), (23, 37), (19, 41),
               (14, 45), (16, 39), (12, 42), (8, 44), (3, 43), (0, 39), (-5, 36)],
    'scand': [(5, 59), (11, 59), (13, 56), (18, 60), (24, 66), (28, 70), (20, 70), (12, 65), (5, 62)],
    'britain': [(-5, 50), (1, 51), (0, 54), (-3, 58), (-6, 57), (-4, 54)],
    'arabia': [(35, 30), (48, 30), (56, 25), (59, 22), (52, 16), (43, 13), (39, 21)],
    'asia': [(40, 42), (60, 50), (60, 68), (80, 72), (105, 76), (120, 60), (120, 38), (120, 30), (110, 21), (106, 10), (100, 14), (95, 18), (88, 22), (80, 14), (77, 8), (73, 18), (67, 25), (57, 26), (48, 30), (36, 36)],
    'madagascar': [(44, -16), (50, -15), (47, -25), (44, -24)],
    'samerica': [(-80, 0), (-78, 8), (-72, 12), (-62, 10), (-51, 4), (-44, -2), (-35, -6), (-39, -15), (-41, -22), (-48, -27), (-54, -34), (-62, -39), (-66, -46), (-70, -53), (-74, -48), (-72, -30), (-70, -18), (-77, -12)],
    'namerica': [(-82, 9), (-88, 16), (-97, 17), (-105, 21), (-115, 31), (-124, 41), (-130, 55), (-150, 60), (-165, 65), (-155, 71), (-125, 70), (-95, 70), (-80, 64), (-78, 55), (-65, 58), (-56, 52), (-66, 45), (-75, 38), (-81, 31),
                 (-81, 25), (-84, 30), (-95, 29), (-97, 22), (-90, 20), (-83, 15)],
    'greenland': [(-45, 60), (-52, 68), (-60, 76), (-40, 83), (-20, 80), (-22, 70), (-38, 65)],
}


def globe_map(cx, cy, r, lon0, lat0, names=None):
    """(land mask, function that puts (lon, lat) on the picture -> (x, y, depth)) of a globe seen from far away"""
    a0, b0 = math.radians(lon0), math.radians(lat0)

    def pr(lon, lat):
        a, b = math.radians(lon) - a0, math.radians(lat)
        x = math.cos(b) * math.sin(a)
        y = math.cos(b0) * math.sin(b) - math.sin(b0) * math.cos(b) * math.cos(a)
        z = math.sin(b0) * math.sin(b) + math.cos(b0) * math.cos(b) * math.cos(a)
        return x, y, z
    m = Z()
    for k, pts in LANDS.items():
        if names and k not in names:
            continue
        out = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            for t in (0, 0.25, 0.5, 0.75):
                x, y, z = pr(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                if z < 0:                                                     # behind the limb: slide it to the edge
                    n = math.hypot(x, y) or 1e-6
                    x, y = x / n, y / n
                out.append((cx + r * x, cy - r * y))
        m = np.maximum(m, poly(out))
    return m * ell(cx, cy, r), lambda lon, lat: (lambda q: (cx + r * q[0], cy - r * q[1], q[2]))(pr(lon, lat))


def graticule(at, w=0.007, dlon=30, dlat=30):
    """lines of longitude and latitude on the front of a globe"""
    m = Z()
    curves = [[(lon, lat) for lat in range(-90, 91, 6)] for lon in np.arange(-180, 180, dlon)] + [[(lon, lat) for lon in range(-180, 181, 6)] for lat in np.arange(-90 + dlat, 90, dlat)]
    for c in curves:
        run = []
        for p in c + [None]:
            q = at(*p) if p is not None else (0, 0, -1)
            if q[2] > 0:
                run.append(q[:2])
            else:
                if len(run) > 1:
                    m = np.maximum(m, line(run, w))
                run = []
    return m


@reg
def planetary_defense_command():
    """the world as a blue wire globe with red tracks, two operators before it"""
    cv = Canvas(7138)
    cv.fill(rg(0.5, 0.40, 0.78, (0, '#164a8c'), (0.45, '#0a1f45'), (1.0, '#02040c')))
    for x in np.arange(0.06, 1.0, 0.11):                                     # dim wall of screens
        for y in (0.10, 0.20, 0.30, 0.40, 0.50):
            cv.over('#0a1a36', rect(x, y, x + 0.09, y + 0.078) * 0.40)
    cx, cy, r = 0.50, 0.405, 0.325
    d = ell(cx, cy, r)
    cv.glow(d, '#1f7aff', 0.05, 0.55)
    cv.over(rg(cx - 0.10, cy - 0.12, r * 1.5, (0, '#1a63c8'), (0.7, '#0b2f74'), (1, '#061a48')), d * 0.92)
    lm, at = globe_map(cx, cy, r, 18, 12)
    cv.over('#4fc4ff', lm * 0.85)
    cv.add('#bff0ff', np.clip(lm - blur(lm, 0.008), 0, 1) * 0.9)
    gr = graticule(at, 0.0075)
    cv.glow(gr, '#4fb0ff', 0.008, 0.35)
    cv.over('#8fdcff', gr * 0.62)
    cv.over('#c8f2ff', ring(cx, cy, r, r, 0.011))
    # --- red tracks that bend towards the globe
    def track(pts, tip, a):
        c = KP.tube(pts, [0.008, 0.014, 0.017, 0.017], bend=0.25)
        f = T(tip[0], tip[1], a)
        h = PO(f, [(0.050, 0), (-0.022, -0.036), (-0.008, 0), (-0.022, 0.036)])
        m = union(c, h)
        cv.glow(m, '#ff2020', 0.018, 1.0)
        cv.over('#ff4a3a', m)
        cv.over('#ffd0c0', KP.tube(pts, [0.002, 0.005, 0.007, 0.007], bend=0.25) * 0.9)
    track([(0.07, 0.36), (0.13, 0.15), (0.29, 0.10), (0.405, 0.205)], (0.420, 0.225), -52)
    track([(0.865, 0.095), (0.925, 0.270), (0.880, 0.470), (0.700, 0.500)], (0.672, 0.494), 166)
    for x, y in ((0.545, 0.330), (0.460, 0.465)):                             # what they aim at
        q = union(ring(x, y, 0.030, 0.030, 0.010), ell(x, y, 0.010))
        cv.glow(q, '#ff3020', 0.012, 0.9)
        cv.over('#ffe0c0', q)
    # --- operators and desk
    cv.shape(poly([(-0.2, 0.93), (0.30, 0.875), (0.70, 0.875), (1.2, 0.93), (1.2, 1.1), (-0.2, 1.1)]), '#0c1830', bevel=0.012, gloss=0.3, shadow=0.3)
    for i, x in enumerate(np.arange(0.36, 0.66, 0.040)):
        c = ('#ff4a3a', '#4fc4ff', '#ffd04a')[i % 3]
        cv.glow(ell(x, 0.905, 0.010), c, 0.010, 0.8)
        cv.over(c, rect(x - 0.013, 0.896, x + 0.013, 0.914))
    for x, hr, dd in ((0.215, 0.098, 1), (0.785, 0.098, -1)):
        m = KP.bust(cv, x, 0.800, 0.24, 0.165, x + 0.012 * dd, 0.655, hr, '#101b30', '#1b2436', '#070b14', kind='hair' if dd > 0 else 'bun')
        rim = np.clip(m - shift(m, -0.010 * dd, 0.012), 0, 1)
        cv.add('#5fc0ff', rim * 0.95)
        hx = x + 0.012 * dd
        cv.shape(arc(hx, 0.650, hr * 1.10, hr * 1.16, 188, 352, 0.020), '#2c3a54', bevel=0.007, gloss=0.6, shadow=0)
        for g in (-1, 1):
            cv.shape(rrect(hx + g * hr * 1.08 - 0.020, 0.630, hx + g * hr * 1.08 + 0.020, 0.695, 0.014), '#e8402c' if g == dd else '#2c3a54', bevel=0.010, gloss=0.6, shadow=0.1)
    return fin(cv, 'steel')


# =================================================================================================== 4  nano reclamation
def iso_cube(cv, x, y, s, col, gl=0.7):
    """a metal cube standing on (x, y) = its lowest corner"""
    k = s * 0.5
    a, b, c = (x, y), (x - k * 0.95, y - k * 0.46), (x + k * 0.95, y - k * 0.46)
    h = s * 0.92
    up = lambda p: (p[0], p[1] - h)
    d = (x, y - k * 0.92)
    L, Rr, Tp = poly([a, b, up(b), up(a)]), poly([a, c, up(c), up(a)]), poly([up(a), up(b), up(d), up(c)])
    cv.shape(union(L, Rr, Tp), darken(col, 0.3), bevel=0.003, gloss=0, shadow=0.35)
    cv.shape(L, col, bevel=s * 0.07, gloss=gl, shadow=0, outline=0.3, ow=0.006)
    cv.shape(Rr, darken(col, 0.38), bevel=s * 0.07, gloss=gl * 0.4, shadow=0, outline=0.3, ow=0.006)
    cv.shape(Tp, lighten(col, 0.42), bevel=s * 0.07, gloss=gl, shadow=0, outline=0.3, ow=0.006)


@reg
def nano_reclamation_yard():
    """an old bus turns into golden dust, and the dust into neat cubes of metal"""
    cv = Canvas(7139)
    cv.fill(lg((0, 0), (0, 0.72), (0, '#8f9aa0'), (0.6, '#cfc8ac'), (1, '#f0dca2')))
    n = noise(cv.rng, 4, 3)
    cv.over('#fff4cc', np.clip((n - 0.5) * 2, 0, 1) * band(-0.1, 0.62) * 0.35)
    for pts, c in (([(-0.1, 0.74), (0.02, 0.60), (0.16, 0.565), (0.30, 0.61), (0.42, 0.74)], '#9d977f'), ([(0.62, 0.74), (0.76, 0.58), (0.90, 0.55), (1.1, 0.62), (1.1, 0.74)], '#a59d82')):
        cv.shape(poly(pts), c, bevel=0.01, gloss=0, shadow=0, outline=0.2)
    cv.over(vgrad('#a89f86', '#57513f', 0.72, 1.0), band(0.72, 1.1))
    tone(cv, band(0.72, 1.1), 0.25, 18)
    gshadow(cv, 0.36, 0.825, 0.34, 0.030, 0.6)
    before = cv.img.copy()
    # --- the bus (it looks to the left)
    body = KP.curve_m([(0.085, 0.78), (0.070, 0.62), (0.082, 0.46), (0.115, 0.335), (0.185, 0.290), (0.45, 0.280), (0.76, 0.290), (0.810, 0.36), (0.815, 0.60), (0.80, 0.78), (0.45, 0.785)], 5)
    body = body * (1 - ell(0.225, 0.795, 0.092)) * (1 - ell(0.640, 0.795, 0.092))
    cv.shape(body, lg((0, 0.28), (0, 0.80), (0, '#fff3cf'), (0.45, '#f0dca8'), (0.47, '#2a9a96'), (1, '#12605e')), bevel=0.035, gloss=0.6, shadow=0.2)
    cv.over('#c8401f', body * band(0.520, 0.548))
    for x0, x1 in ((0.205, 0.300), (0.322, 0.417), (0.439, 0.534), (0.556, 0.651), (0.673, 0.768)):
        cv.shape(rrect(x0, 0.362, x1, 0.488, 0.016), lg((x0, 0.36), (x1, 0.50), (0, '#cfeef6'), (0.35, '#4d7c92'), (1, '#16303f')), bevel=0.008, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(KP.curve_m([(0.086, 0.505), (0.096, 0.405), (0.118, 0.352), (0.176, 0.352), (0.180, 0.43), (0.176, 0.505)], 5), lg((0.08, 0.35), (0.18, 0.50), (0, '#e4f8ff'), (0.4, '#5d8da2'), (1, '#16303f')),
             bevel=0.008, gloss=0.7, shadow=0, outline=0.6)
    cv.shape(ell(0.098, 0.648, 0.026, 0.032), '#fff0b0', bevel=0.012, gloss=0.9, shadow=0, outline=0.7)
    cv.shape(rrect(0.060, 0.725, 0.150, 0.758, 0.012), '#c8d0d4', bevel=0.010, gloss=0.8, shadow=0.2)
    for x, y, q in ((0.33, 0.66, 0.030), (0.45, 0.735, 0.024), (0.16, 0.60, 0.016), (0.52, 0.62, 0.02)):                                  # rust
        cv.over('#8a4a22', blur(ell(x, y, q, q * 0.7), 0.006) * body * 0.75)
    for x in (0.225, 0.640):
        cv.shape(ell(x, 0.795, 0.076), '#22211f', bevel=0.022, gloss=0.35, shadow=0.35)
        cv.shape(ell(x, 0.795, 0.038), '#c2c4bc', bevel=0.012, gloss=0.6, shadow=0, outline=0.5)
        cv.shape(ell(x, 0.795, 0.013), '#5a5c56', bevel=0.005, shadow=0)
    # --- the dissolving: cells vanish from right to left, their gold drifts away
    c = 0.0178
    nx, ny = int(1.3 / c), int(1.0 / c)
    pr = cv.rng.random((ny, nx))
    ii, jj = np.clip((YN / c).astype(int), 0, ny - 1), np.clip(((XN + 0.1) / c).astype(int), 0, nx - 1)
    edge_x = 0.455 + 0.05 * np.sin(YN * 17.0)
    left = np.clip((XN - edge_x) / 0.27, 0, 1)
    keep = blur((pr[ii, jj] > left).astype(np.float32), 0.0016)
    a = keep[..., None]
    cv.img = (before * (1 - a) + cv.img * a).astype(np.float32)
    fog = np.clip(1 - np.hypot((XN - 0.70) / 0.30, (YN - 0.44) / 0.33), 0, 1) ** 1.2 * (0.55 + 0.9 * noise(cv.rng, 7, 3))
    cv.over('#ffd86a', np.clip(fog, 0, 1).astype(np.float32) * 0.72)
    cols = ('#fff4b8', '#ffc632', '#c8821a')
    ms = [[], [], []]
    for _ in range(430):
        t = cv.rng.random() ** 0.8
        x = 0.46 + 0.46 * t + cv.rng.normal(0, 0.02)
        y0 = cv.rng.uniform(0.28, 0.80)
        y = y0 + (0.42 - y0) * 0.55 * t - 0.16 * t * cv.rng.random() + cv.rng.normal(0, 0.03) * t
        q = cv.rng.uniform(0.006, 0.0125) * (1.0 - 0.25 * t)
        if 0.05 < y < 0.86:
            ms[int(cv.rng.integers(3))].append((x, y, q))
    for k in (2, 1, 0):
        m = Z()
        for x, y, q in ms[k]:
            m = np.maximum(m, rect(x - q, y - q, x + q, y + q, 0.3))
        cv.over(cols[k], m * 0.95)
    # --- the cubes: a neat pyramid
    gshadow(cv, 0.775, 0.892, 0.17, 0.022, 0.6)
    q = 0.083
    cc = ('#b4c2ce', '#d8803e', '#ffcb3e', '#c6d2dc', '#ffcb3e', '#d8803e', '#b4c2ce')
    k = 0
    for row, xs in enumerate(((0.632, 0.724, 0.816), (0.678, 0.770), (0.724,))):
        for x in xs:
            yb = 0.888 - row * (q + 0.004)
            fr = rrect(x, yb - q, x + q, yb, 0.004)
            tp = poly([(x, yb - q), (x + q * 0.34, yb - q * 1.26), (x + q * 1.34, yb - q * 1.26), (x + q, yb - q)])
            sd = poly([(x + q, yb - q), (x + q * 1.34, yb - q * 1.26), (x + q * 1.34, yb - q * 0.26), (x + q, yb)])
            c1 = cc[k]
            k += 1
            cv.shape(union(fr, tp, sd), darken(c1, 0.35), bevel=0.003, gloss=0, shadow=0.3, outline=0.7, ow=0.008)
            cv.shape(fr, c1, bevel=0.010, gloss=0.8, shadow=0, outline=0.2, ow=0.005)
            cv.shape(tp, lighten(c1, 0.55), bevel=0.004, gloss=0.6, shadow=0, outline=0.2, ow=0.005)
            cv.shape(sd, darken(c1, 0.42), bevel=0.004, gloss=0.2, shadow=0, outline=0.2, ow=0.005)
    return fin(cv, 'steel')


# =================================================================================================== 5  orbital farm
def ball_fruit(cv, x, y, r, kind):
    gshadow(cv, x + r * 0.25, y + r * 0.92, r * 1.05, r * 0.24, 0.55)
    m = ell(x, y, r)
    dx, dy = (XN - x) / r, (YN - y) / r
    rr = np.clip(1 - dx * dx - dy * dy, 0, 1)
    if kind == 'melon':
        a = math.radians(24)
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        lon = np.arctan2(u, np.sqrt(rr) + 1e-3) / np.maximum(0.25, np.sqrt(np.clip(1 - v * v, 0, 1)) ** 0.0)
        w = 0.5 + 0.5 * np.sin(lon * 9.0 + 0.7 * np.sin(v * 9))
        s = np.clip((w - 0.42) * 6, 0, 1)[..., None].astype(np.float32)
        col = C('#a6dc58') * (1 - s) + C('#1f7a2e') * s
    elif kind == 'orange':
        col = full3('#ff9414')
        n = noise(cv.rng, 60, 1)
        col = np.clip(col * (0.90 + 0.2 * n[..., None]), 0, 1)
    else:
        col = lg((x - r, y - r), (x + r, y + r), (0, '#a45ae0'), (0.5, '#6a2a9c'), (1, '#3a1260'))
    cv.shape(m, col.astype(np.float32), bevel=r * 0.7, gloss=0.55, shadow=0.0, outline=0.6)
    if kind == 'orange':
        cv.over('#3f8a2c', star(x + r * 0.22, y - r * 0.55, r * 0.20, 5, 0.5))
        cv.over('#7a4a12', ell(x + r * 0.22, y - r * 0.55, r * 0.06))
    elif kind == 'plum':
        cv.mul(blur(arc(x + r * 0.55, y, r * 0.75, r * 1.05, 115, 245, r * 0.10), 0.006) * m, 0.55)
        cv.shape(KP.tube([(x - r * 0.05, y - r * 0.90), (x + r * 0.12, y - r * 1.35)], [r * 0.14, r * 0.10]), '#6a4a22', bevel=0.004, shadow=0.1)
    else:
        cv.shape(KP.tube([(x + r * 0.30, y - r * 0.86), (x + r * 0.38, y - r * 1.20), (x + r * 0.62, y - r * 1.26)], [r * 0.16, r * 0.11, r * 0.10]), '#5a8a2c', bevel=0.005, shadow=0.1)
    cv.over('#ffffff', blur(ell(x - r * 0.36, y - r * 0.42, r * 0.24, r * 0.15), 0.006) * 0.75)


@reg
def orbital_farm_receiving_depot():
    """a landed harvest capsule, its parachute, and three perfectly round giant fruits"""
    cv = Canvas(7140)
    K.sky(cv, 'day', None, horizon=0.60, clouds=0.5)
    cv.over(lg((0, 0.56), (0, 1.0), (0, '#b8dc6a'), (0.35, '#6fb83c'), (1, '#2f7a28')), band(0.56, 1.1))
    for k in range(-9, 10):                                                  # rows of the field run to the horizon
        cv.mul(poly([(0.5 + k * 0.045, 0.56), (0.5 + k * 0.045 + 0.012, 0.56), (0.5 + k * 0.26 + 0.07, 1.02), (0.5 + k * 0.26, 1.02)]), 0.13)
    for x, q in ((0.06, 0.09), (0.14, 0.07), (0.93, 0.08)):
        K.tree(cv, x, 0.585, q)
    # --- parachute: still full of wind, lying on its side
    ax, ay = 0.345, 0.250
    can = T(0.640, 0.330, -24)
    out = [(-0.275, 0.075), (-0.255, -0.090), (-0.160, -0.205), (0.0, -0.245), (0.160, -0.205), (0.255, -0.090), (0.275, 0.075)]
    edge_ = [(0.200, 0.045), (0.140, 0.090), (0.070, 0.055), (0.0, 0.100), (-0.070, 0.055), (-0.140, 0.090), (-0.200, 0.045)]
    lines_ = union(*[line([can(u, v), (ax, ay)], 0.0065) for u, v in ((-0.275, 0.075), (-0.140, 0.09), (0.0, 0.100), (0.140, 0.09), (0.275, 0.075))])
    cm = CU(can, out + edge_, 5)
    cv.shape(cm, '#ff7a14', bevel=0.045, gloss=0.35, shadow=0.25)
    for a, b in ((-0.66, -0.30), (0.02, 0.36), (0.70, 1.0)):                 # white gores
        g = CU(can, [(0.0, -0.245), (0.20 * a, -0.18), (0.27 * a, -0.05), (0.275 * a, 0.085), (0.275 * b, 0.085), (0.27 * b, -0.05), (0.20 * b, -0.18)], 5) * cm
        cv.over('#fff6e6', g * 0.88)
    for a in (-0.66, -0.30, 0.02, 0.36, 0.70):
        cv.mul(line([can(0.0, -0.245), can(0.19 * a, -0.18), can(0.268 * a, -0.05), can(0.275 * a, 0.085)], 0.008) * cm, 0.30)
    cv.mul(blur(CU(can, edge_ + [(-0.27, 0.02), (0.0, 0.03), (0.27, 0.02)], 5), 0.02) * cm, 0.35)
    cv.over('#f4f0e2', lines_ * (1 - cm) * 0.95)
    # --- capsule
    gshadow(cv, 0.33, 0.800, 0.27, 0.035, 0.55)
    f = T(0.315, 0.520, 7)
    cv.shape(CU(f, [(-0.235, 0.215), (-0.215, 0.275), (0.0, 0.300), (0.215, 0.275), (0.235, 0.215), (0.0, 0.200)], 5), '#4a3022', bevel=0.02, gloss=0.2, shadow=0.35)
    shell = CU(f, [(-0.245, 0.215), (-0.215, 0.080), (-0.150, -0.115), (-0.105, -0.215), (0.0, -0.245), (0.105, -0.215), (0.150, -0.115), (0.215, 0.080), (0.245, 0.215), (0.0, 0.232)], 6)
    cv.shape(shell, lg((0.10, 0.4), (0.56, 0.55), (0, '#ffffff'), (0.45, '#dfe4e8'), (1, '#8d98a4')), bevel=0.05, gloss=0.6, shadow=0.2)
    cv.over(lg((0, 0.40), (0, 0.78), (0, '#6a4a34'), (1, '#6a4a34')), shell * np.clip((noise(cv.rng, 9, 3) - 0.45) * 3, 0, 1) * np.clip((YN - 0.56) / 0.18, 0, 1) * 0.55)
    cv.shape(EL(f, 0.0, -0.225, 0.075, 0.030), '#ff7a14', bevel=0.012, gloss=0.5, shadow=0.1)
    door = CU(f, [(-0.105, 0.145), (-0.092, -0.055), (-0.045, -0.115), (0.045, -0.115), (0.092, -0.055), (0.105, 0.145), (0.0, 0.152)], 5)
    cv.shape(CU(f, [(-0.128, 0.165), (-0.112, -0.062), (-0.055, -0.138), (0.055, -0.138), (0.112, -0.062), (0.128, 0.165), (0.0, 0.172)], 5), '#a8b4be', bevel=0.012, gloss=0.6, shadow=0.1)
    cv.shape(door, lg((0.2, 0.40), (0.42, 0.68), (0, '#3a2a18'), (1, '#8a5a24')), bevel=0.010, depth=-0.8, gloss=0, shadow=0, outline=0.7)
    layer(cv, lambda: ball_fruit(cv, 0.300, 0.555, 0.074, 'orange'), door)
    cv.shape(poly([f(-0.118, 0.160), f(0.118, 0.160), (0.500, 0.800), (0.235, 0.830)]), lg((0.3, 0.68), (0.36, 0.83), (0, '#9aa6b0'), (1, '#e4eaee')), bevel=0.010, gloss=0.5, shadow=0.35)
    for t in (0.3, 0.55, 0.8):
        a, b = f(-0.118, 0.160), f(0.118, 0.160)
        cv.mul(line([(a[0] + (0.235 - a[0]) * t, a[1] + (0.830 - a[1]) * t), (b[0] + (0.500 - b[0]) * t, b[1] + (0.800 - b[1]) * t)], 0.008), 0.35)
    ball_fruit(cv, 0.640, 0.725, 0.150, 'melon')
    ball_fruit(cv, 0.455, 0.835, 0.092, 'orange')
    ball_fruit(cv, 0.850, 0.835, 0.082, 'plum')
    return fin(cv, 'steel')


# =================================================================================================== 6  megastructure yards
@reg
def megastructure_assembly_yards():
    """one rib of a structure too large for this planet, tiny cranes at its feet"""
    cv = Canvas(7141)
    cv.fill(lg((0, 0), (0, 0.78), (0, '#2a66a6'), (0.40, '#6aa6cc'), (0.75, '#c4dcd8'), (1, '#ffe0a0')))
    halo(cv, 0.86, 0.66, 0.55, '#fff0c4', 0.65)
    cv.over(vgrad('#c9b48c', '#6e5c42', 0.765, 1.0), band(0.765, 1.1))
    for x, h in ((0.05, 0.05), (0.12, 0.075), (0.18, 0.04), (0.62, 0.05), (0.70, 0.07), (0.95, 0.05)):                                  # far sheds in the haze
        cv.over('#d8c49a', rect(x - 0.04, 0.770 - h, x + 0.04, 0.772) * 0.8)
    ph = math.radians(36)
    e1, n_ = (math.cos(ph), math.sin(ph)), (-math.sin(ph), math.cos(ph))
    cx, cy, cz, R1, R0, W0 = 2.2, -3.2, 17.0, 12.6, 9.7, 2.7
    F, hz = 1.12, 0.765

    def pt(th, r, w):
        a = math.radians(th)
        q, y = r * math.cos(a), r * math.sin(a)
        X_, Y_, Z_ = cx + q * e1[0] + w * n_[0], cy + y, cz + q * e1[1] + w * n_[1]
        return 0.5 + F * X_ / Z_, hz + F * (0.6 - Y_) / Z_, Z_
    ths = [79 + i * (166 - 79) / 10.0 for i in range(11)]
    haze_ = lambda z, c: mix(c, '#dfe4d4', float(np.clip((z - 11.0) / 26.0, 0, 0.42)))

    def seg(a, b, w, col, bv=0.35, sh=0.15):
        z = 0.5 * (a[2] + b[2])
        cv.shape(KP.tube([a[:2], b[:2]], [w / a[2], w / b[2]]), haze_(z, col), bevel=w / z * bv, gloss=0.5, shadow=sh, outline=0.55, ow=0.006)
    steel, red = '#40587a', '#f0481a'
    order = sorted(range(len(ths) - 1), key=lambda i: -pt(0.5 * (ths[i] + ths[i + 1]), R1, 0)[2])
    for i in order:
        a0, a1 = ths[i], ths[i + 1]
        bk, fr = W0 / 2, -W0 / 2
        for r in (R0, R1):                                                   # far face
            seg(pt(a0, r, bk), pt(a1, r, bk), 0.36, darken(steel, 0.30))
        seg(pt(a0, R0, bk), pt(a1, R1, bk), 0.20, darken(steel, 0.30), sh=0)
        for a in (a0, a1):                                                   # cross ties
            for r in (R0, R1):
                seg(pt(a, r, bk), pt(a, r, fr), 0.24, darken(steel, 0.12))
        for a in (a0, a1):
            seg(pt(a, R0, fr), pt(a, R1, fr), 0.30, steel)
        seg(pt(a0, R1, fr), pt(a1, R0, fr), 0.24, lighten(steel, 0.10), sh=0.1) if i % 2 else seg(pt(a0, R0, fr), pt(a1, R1, fr), 0.24, lighten(steel, 0.10), sh=0.1)
    for i in order:                                                          # the near chords in signal red on top
        for r in (R0, R1):
            seg(pt(ths[i], r, -W0 / 2), pt(ths[i + 1], r, -W0 / 2), 0.52, red)
    for r in (R0, R1):                                                       # raw ends, still being welded
        for w in (-W0 / 2, W0 / 2):
            e, e2 = pt(ths[0], r, w), pt(ths[0] - 3.4, r, w)
            cv.shape(KP.tube([e[:2], e2[:2]], [0.42 / e[2], 0.34 / e2[2]]), '#ffc61e', bevel=0.006, gloss=0.5, shadow=0.1, outline=0.6, ow=0.007)
    ex, ey = pt(ths[0] - 3.0, 0.5 * (R0 + R1), -W0 / 2)[:2]
    for r, k in ((R1, 0.070), (R0, 0.055)):
        x, y = pt(ths[0] - 3.4, r, -W0 / 2)[:2]
        sparks(cv, x, y, 9, 0.15, 10, 120, 0.010, g=0.9)
        cv.glow(ell(x, y, 0.012), '#ffe9a0', 0.024, 1.3)
        cv.over('#ffffff', star(x, y, k, 4, 0.16, soft=1.0))
    cv.over('#ffe2b0', np.clip(1 - np.abs(YN - 0.765) / 0.060, 0, 1) * 0.40)
    # --- cranes, truck, people-sized things
    def crane(x, b, h, d, col='#ffb400'):
        m = union(line([(x, b), (x, b - h)], 0.016), line([(x - d * 0.35 * h, b - h * 0.92), (x + d * 0.95 * h, b - h * 0.92)], 0.014), line([(x, b - h * 1.12), (x + d * 0.80 * h, b - h * 0.93)], 0.007),
                  line([(x, b - h * 1.12), (x - d * 0.32 * h, b - h * 0.93)], 0.007), line([(x, b - h * 1.12), (x, b - h)], 0.010))
        cv.shape(m, col, bevel=0.005, gloss=0.4, shadow=0.3, outline=0.75, ow=0.008)
        cv.over('#3a3228', line([(x + d * 0.70 * h, b - h * 0.90), (x + d * 0.70 * h, b - h * 0.52)], 0.007))
        cv.shape(rect(x + d * 0.70 * h - 0.022, b - h * 0.54, x + d * 0.70 * h + 0.022, b - h * 0.42), '#e0562a', bevel=0.005, shadow=0.2)
        cv.shape(rect(x - 0.026, b - 0.020, x + 0.026, b + 0.006), '#5a4a34', bevel=0.005, shadow=0.3)
    crane(0.375, 0.850, 0.225, 1)
    crane(0.800, 0.822, 0.170, -1)
    gshadow(cv, 0.61, 0.912, 0.105, 0.012, 0.5, 0.008)
    cv.shape(rrect(0.520, 0.842, 0.650, 0.896, 0.007), '#f6f8f8', bevel=0.010, gloss=0.5, shadow=0.2)
    cv.shape(rrect(0.655, 0.854, 0.705, 0.896, 0.010), '#2f7fd0', bevel=0.010, gloss=0.6, shadow=0.2)
    cv.over('#dff4ff', rect(0.678, 0.861, 0.698, 0.875))
    for x in (0.548, 0.590, 0.682):
        cv.shape(ell(x, 0.902, 0.017), '#1a1814', bevel=0.005, shadow=0)
    return fin(cv, 'steel')


# =================================================================================================== 7  atomization sanitation
def gas_bottle(cv, x, base, w, h, col):
    """a glass bottle of glowing gas with a brass cap"""
    m = KP.curve_m([(x - w * 0.5, base - h * 0.04), (x - w * 0.5, base - h * 0.55), (x - w * 0.42, base - h * 0.70), (x - w * 0.18, base - h * 0.80), (x - w * 0.17, base - h * 0.95), (x + w * 0.17, base - h * 0.95),
                    (x + w * 0.18, base - h * 0.80), (x + w * 0.42, base - h * 0.70), (x + w * 0.5, base - h * 0.55), (x + w * 0.5, base - h * 0.04), (x + w * 0.38, base), (x - w * 0.38, base)], 4)
    cv.glow(m, col, 0.030, 0.55)
    cv.shape(m, lg((x, base - h), (x, base), (0, lighten(col, 0.45)), (0.45, col), (1, darken(col, 0.35))), bevel=0.018, gloss=0.8, shadow=0.35, outline=0.7)
    n = noise(cv.rng, 13, 3)
    cv.add('#ffffff', np.clip((n - 0.50) * 3.2, 0, 1) * m * 0.45)
    cv.over('#ffffff', rrect(x - w * 0.36, base - h * 0.60, x - w * 0.24, base - h * 0.14, w * 0.06) * 0.75)
    cv.shape(rrect(x - w * 0.23, base - h * 1.04, x + w * 0.23, base - h * 0.90, 0.008), '#e8b84a', bevel=0.008, gloss=0.8, shadow=0.2)


@reg
def atomization_sanitation_works():
    """brown sludge falls through a violet ring and arrives as five clean coloured gases"""
    cv = Canvas(7142)
    cv.fill(rg(0.5, 0.42, 0.75, (0, '#33506a'), (0.6, '#182838'), (1, '#0a121c')))
    g = 0.105
    j = Z()
    for k in range(-1, 11):
        j = np.maximum(j, np.maximum(rect(k * g + 0.02, -0.1, k * g + 0.030, 1.1), rect(-0.1, k * g + 0.02, 1.1, k * g + 0.030)))
    cv.mul(j, 0.55)
    cv.add('#a8d0f0', shift(j, 0.010, 0.010) * (1 - j) * 0.10)
    rx, ry, cy = 0.270, 0.092, 0.420
    halo(cv, 0.5, cy, 0.48, '#9a3cff', 0.75)
    # --- pipe
    cv.shape(rect(0.385, -0.05, 0.615, 0.130), hgrad('#8a97a4', '#2c343e', 0.385, 0.615), bevel=0.04, gloss=0.6, shadow=0.5)
    cv.shape(rrect(0.350, 0.105, 0.650, 0.165, 0.012), hgrad('#a8b4c0', '#39424c', 0.35, 0.65), bevel=0.016, gloss=0.6, shadow=0.4)
    for x in (0.385, 0.462, 0.538, 0.615):
        bolt(cv, x, 0.135, 0.011)
    # --- ring, far half
    bm, fm = ring(0.5, cy, rx, ry, 0.050) * band(-1, cy), ring(0.5, cy, rx, ry, 0.050) * band(cy, 2)
    cv.shape(bm, '#6a28c8', bevel=0.020, gloss=0.6, shadow=0)
    cv.add('#d8a0ff', ring(0.5, cy, rx, ry, 0.016) * band(-1, cy) * 0.9)
    disc = ell(0.5, cy, rx * 0.93, ry * 0.90)
    cv.add('#a04aff', disc * 0.55)
    # --- sludge
    for a, b, w, c in (((0.440, 0.150), (0.452, 0.440), 0.070, '#5e4022'), ((0.560, 0.150), (0.548, 0.440), 0.070, '#4e3219'), ((0.500, 0.150), (0.500, 0.446), 0.096, '#87612f')):
        wob = cv.rng.uniform(-0.010, 0.010, 5)
        q = [(a[0] + (b[0] - a[0]) * t + float(wob[k]), a[1] + (b[1] - a[1]) * t) for k, t in enumerate((0, 0.25, 0.5, 0.75, 1.0))]
        cv.shape(KP.tube(q, [w * 1.12, w * 0.90, w * 1.06, w * 0.86, w * 0.96]), c, bevel=0.022, gloss=0.75, shadow=0.25, outline=0.6)
    for x, y0, y1, w in ((0.476, 0.175, 0.30, 0.010), (0.522, 0.23, 0.36, 0.008), (0.440, 0.24, 0.33, 0.007), (0.556, 0.19, 0.28, 0.007)):
        cv.over('#e8c48a', KP.tube([(x, y0), (x + 0.004, 0.5 * (y0 + y1)), (x, y1)], [w * 0.4, w, w * 0.4]) * 0.75)
    for x, y, q in ((0.392, 0.225, 0.013), (0.612, 0.270, 0.015), (0.606, 0.200, 0.009), (0.398, 0.320, 0.010)):                         # drops beside the stream
        cv.shape(X.drop(x, y, q * 2.6), '#87612f', bevel=q * 0.7, gloss=0.8, shadow=0.15)
    cv.over('#f4e0ff', blur(ell(0.5, 0.448, 0.100, 0.026), 0.010) * 0.95)
    cv.glow(ell(0.5, 0.445, 0.09, 0.02), '#d890ff', 0.030, 1.2)
    # --- five gases
    xs = (0.150, 0.325, 0.500, 0.675, 0.850)
    cols = ('#ff4a52', '#ffb420', '#5fe048', '#2fc8ff', '#ff6ad0')
    for i in (0, 4, 1, 3, 2):
        x, c = xs[i], cols[i]
        a = 0.5 + (x - 0.5) * 0.36
        p = [(a, 0.455), (a + (x - a) * 0.30, 0.530), (x, 0.565), (x, 0.665)]
        m = KP.tube(p, [0.050, 0.046, 0.042, 0.030], bend=0.25)
        cv.glow(m, c, 0.022, 0.8)
        cv.over(lighten(c, 0.12), blur(m, 0.005) * 0.90)
        cv.add('#ffffff', blur(KP.tube(p, [0.018, 0.015, 0.013, 0.010], bend=0.25), 0.003) * 0.55)
    cv.shape(fm, lg((0.23, 0), (0.77, 0), (0, '#c080ff'), (0.4, '#8c3cf0'), (1, '#4a1a9a')), bevel=0.022, gloss=0.8, shadow=0.35)
    cv.add('#f0d0ff', ring(0.5, cy, rx, ry, 0.014) * band(cy, 2) * 0.85)
    for a in (200, 340, 25, 90, 155):
        x, y = 0.5 + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))
        cv.shape(rrect(x - 0.030, y - 0.036, x + 0.030, y + 0.036, 0.010), '#c8ccd8', bevel=0.012, gloss=0.8, shadow=0.25)
    cv.shape(rect(-0.1, 0.905, 1.1, 1.05), lg((0, 0.90), (0, 1.0), (0, '#9aa8b4'), (0.2, '#4e5a66'), (1, '#20272f')), bevel=0.012, gloss=0.4)
    for x, c in zip(xs, cols):
        gas_bottle(cv, x, 0.925, 0.138, 0.285, c)
    return fin(cv, 'steel')


# =================================================================================================== 8  disintegrator range
@reg
def disintegrator_training_range():
    """a recruit with ear muffs; the blue target falls apart into squares"""
    cv = Canvas(7143)
    cv.fill(lg((0, 0), (0, 0.80), (0, '#101a2a'), (0.7, '#22384e'), (1, '#2c4a5e')))
    vx, vy = 0.86, 0.46
    for y0 in (0.0,):
        for k in range(4):                                                   # lamps along the ceiling
            t = 0.62 ** k
            x0, x1 = vx - 1.0 * t, vx - 0.72 * t
            cv.over('#ff9a3a', poly([(x0, vy - 0.46 * t), (x1, vy - 0.46 * 0.72 * t - 0.02 * t), (x1, vy - 0.43 * 0.72 * t), (x0, vy - 0.42 * t)]))
    halo(cv, 0.10, 0.02, 0.55, '#ff8a30', 0.35)
    fl = poly([(-0.2, 1.1), (-0.2, 0.86), (0.60, 0.735), (1.2, 0.735), (1.2, 1.1)])
    cv.over(vgrad('#2f4c5c', '#0c141c', 0.73, 1.0), fl)
    for k in range(-3, 5):
        cv.over('#ff9a3a' if k in (0, 2) else '#0a1218', line([(0.78 + k * 0.05, 0.735), (0.45 + k * 0.36, 1.05)], 0.008) * fl * (0.8 if k in (0, 2) else 0.5))
    # --- the target: a figure of blue light that comes apart
    tx, tb = 0.790, 0.835
    cv.shape(ell(tx, tb + 0.008, 0.125, 0.028), '#2a3a48', bevel=0.010, gloss=0.5, shadow=0.4)
    cv.glow(ell(tx, tb, 0.095, 0.015), '#28a8ff', 0.025, 1.2)
    f = T(tx, tb, 0)
    body = union(ell(tx, 0.262, 0.056, 0.068), KP.tube([(tx, 0.30), (tx, 0.37)], [0.055, 0.07]),
                 CU(f, [(-0.028, -0.480), (-0.088, -0.462), (-0.122, -0.415), (-0.126, -0.300), (-0.112, -0.215), (-0.078, -0.205), (-0.078, -0.110), (-0.082, 0.0), (0.0, 0.004), (0.082, 0.0), (0.078, -0.110),
                        (0.078, -0.205), (0.112, -0.215), (0.126, -0.300), (0.122, -0.415), (0.088, -0.462), (0.028, -0.480)], 5))
    body = body * (1 - PO(f, [(-0.010, 0.02), (0.010, 0.02), (0.004, -0.17), (-0.004, -0.17)]))
    c = 0.030
    ii, jj = np.floor(YN / c), np.floor(XN / c)
    pr = cv.rng.random((60, 60))
    q = pr[np.clip(ii, 0, 59).astype(int), np.clip(jj, 0, 59).astype(int)]
    gone = np.clip(1.30 - 1.15 * np.hypot((XN - 0.735) / 0.135, (YN - 0.45) / 0.130), 0, 1) + 0.62 * np.clip((XN - 0.80) / 0.10, 0, 1) * np.clip((YN - 0.30) / 0.1, 0, 1)
    keep = blur((q > gone).astype(np.float32), 0.0015)
    m = body * keep
    cv.glow(m, '#1a90ff', 0.030, 0.85)
    cv.over(lg((0.68, 0), (0.90, 0), (0, '#9ceaff'), (0.5, '#4ab4ff'), (1, '#1a70dc')), m)
    for q in (0.030, 0.062):
        cv.over('#eafcff', ring(tx, 0.45, q, q, 0.010) * m * 0.9)
    cell = np.maximum(np.abs(XN / c - jj - 0.5), np.abs(YN / c - ii - 0.5))
    cv.mul((cell > 0.43).astype(np.float32) * m, 0.30)
    for _ in range(46):                                                      # falling squares
        x = tx + cv.rng.normal(0.035, 0.080)
        y = cv.rng.uniform(0.40, 0.90)
        s = cv.rng.uniform(0.009, 0.0165)
        a = cv.rng.uniform(0, 90)
        if x > 0.93 or x < 0.63:
            continue
        sq = rot(rect(x - s, y - s, x + s, y + s, 0.3), a, x, y)
        col = ('#aef0ff', '#4ab8ff', '#1a78e0', '#ffb060')[int(cv.rng.integers(4))]
        cv.glow(sq, '#2aa0ff', 0.010, 0.5)
        cv.over(col, sq)
    # --- beam
    hit = (0.728, 0.430)
    mz = (0.565, 0.452)
    beam(cv, mz, hit, 0.040, '#28e0ff', w1=0.030)
    halo(cv, hit[0], hit[1], 0.17, '#a8f4ff', 1.0)
    cv.over('#ffffff', star(hit[0], hit[1], 0.075, 9, 0.35, soft=1.2))
    # --- the recruit
    skin, vest, shirt = '#e6b28c', '#ff8a1e', '#5a6a4a'
    cv.shape(KP.tube([(0.300, 0.560), (0.400, 0.640), (0.490, 0.530)], [0.105, 0.085, 0.065]), darken(shirt, 0.25), bevel=0.025, gloss=0.15)                       # far arm
    cv.shape(KP.tube([(0.232, 0.40), (0.225, 0.50)], [0.080, 0.095]), darken(skin, 0.18), bevel=0.03, gloss=0.1, shadow=0.1)
    tor = KP.curve_m([(0.085, 1.10), (0.068, 0.80), (0.085, 0.595), (0.130, 0.490), (0.205, 0.452), (0.285, 0.468), (0.352, 0.535), (0.385, 0.66), (0.395, 0.82), (0.400, 1.10)], 6)
    cv.shape(tor, shirt, bevel=0.06, gloss=0.2, shadow=0.45)
    vm = KP.curve_m([(0.130, 1.10), (0.112, 0.80), (0.132, 0.58), (0.170, 0.470), (0.290, 0.470), (0.340, 0.57), (0.372, 0.80), (0.376, 1.10)], 6)
    cv.shape(vm * tor, vest, bevel=0.030, gloss=0.3, shadow=0.15)
    cv.over('#fff2b0', vm * tor * union(band(0.745, 0.780), rect(0.170, 0.44, 0.202, 0.76)) * 0.95)
    cv.shape(KP.tube([(0.165, 0.470), (0.228, 0.500), (0.300, 0.478)], [0.035, 0.045, 0.035]), darken(shirt, 0.15), bevel=0.014, gloss=0.2, shadow=0.2)      # collar
    # rifle
    f = T(0.350, 0.480, 4)
    cv.shape(PO(f, [(-0.165, -0.020), (-0.040, -0.035), (-0.040, 0.050), (-0.155, 0.095)]), '#39424c', bevel=0.014, gloss=0.5, shadow=0.35)                                 # stock
    cv.shape(PO(f, [(-0.010, 0.040), (0.050, 0.040), (0.030, 0.150), (-0.030, 0.150)]), '#39424c', bevel=0.012, gloss=0.4, shadow=0.3)                                       # grip
    cv.shape(CU(f, [(-0.060, -0.055), (0.060, -0.070), (0.150, -0.060), (0.160, 0.050), (0.060, 0.062), (-0.060, 0.055)], 4), '#e8edf2', bevel=0.022, gloss=0.8, shadow=0.35)
    for u in (0.160, 0.186, 0.212):
        cv.shape(PO(f, [(u - 0.010, -0.052), (u + 0.010, -0.052), (u + 0.010, 0.044), (u - 0.010, 0.044)]), '#ff8a1e', bevel=0.008, gloss=0.7, shadow=0.2)
    cv.shape(PO(f, [(0.140, -0.030), (0.225, -0.030), (0.225, 0.024), (0.140, 0.024)]), '#39424c', bevel=0.010, gloss=0.6, shadow=0)
    cv.over('#5ff0ff', PO(f, [(-0.030, -0.022), (0.110, -0.026), (0.110, 0.004), (-0.030, 0.004)]))
    cv.glow(PO(f, [(-0.030, -0.022), (0.110, -0.026), (0.110, 0.004), (-0.030, 0.004)]), '#28e0ff', 0.012, 0.8)
    cv.shape(PO(f, [(-0.020, -0.105), (0.070, -0.105), (0.070, -0.070), (-0.020, -0.066)]), '#39424c', bevel=0.010, gloss=0.7, shadow=0.1)                                     # sight
    cv.glow(EL(f, 0.232, -0.002, 0.018, 0.026), '#aef8ff', 0.020, 1.5)
    # far hand under the barrel, near arm to the grip
    cv.shape(KP.tube([(0.455, 0.535), (0.500, 0.505)], [0.060, 0.062]), darken(skin, 0.08), bevel=0.016, gloss=0.2, shadow=0.2)
    cv.shape(KP.tube([(0.150, 0.560), (0.200, 0.755), (0.335, 0.625)], [0.130, 0.108, 0.075]), shirt, bevel=0.032, gloss=0.2, shadow=0.4)
    cv.shape(KP.tube([(0.322, 0.638), (0.358, 0.585)], [0.062, 0.078]), skin, bevel=0.020, gloss=0.25, shadow=0.25)
    # head
    hx, hy, hr = 0.262, 0.312, 0.125
    profile(cv, hx, hy, hr, 1, skin, '#7a3a18')
    cv.shape(rrect(hx + 0.055, hy - 0.030, hx + 0.135, hy + 0.022, 0.018), '#ffd23a', bevel=0.012, gloss=0.95, shadow=0.1, outline=0.6)              # glasses
    cv.shape(arc(hx - 0.020, hy - 0.004, hr * 1.02, hr * 1.12, 205, 322, 0.026), '#2a2e36', bevel=0.009, gloss=0.6, shadow=0.15)                    # ear muffs
    cv.shape(ell(hx - 0.022, hy + 0.012, 0.052, 0.062), '#ff5a1a', bevel=0.022, gloss=0.7, shadow=0.3)
    cv.shape(ell(hx - 0.022, hy + 0.012, 0.024, 0.030), '#2a2e36', bevel=0.010, gloss=0.5, shadow=0, outline=0.4)
    halo(cv, 0.60, 0.44, 0.42, '#28c8ff', 0.22)
    return fin(cv, 'steel')


# =================================================================================================== people seen from the front
def mini_face(cv, hx, hy, hr, skin, hairc='#3a281a', mood=1, look=0.0, brows=True, eye='#20140c'):
    """a clear little face for small heads: white eyes, brows, nose, a smile (mood 0 calm, 1 smile, 2 laugh)"""
    q = lambda x, y: (hx + (x + look * 0.24 * (1 - 0.45 * abs(x))) * hr, hy + y * hr)
    e = lambda x, y, a, b: ell(*q(x, y), a * hr, b * hr)
    dark = C(skin) * np.float32([0.42, 0.28, 0.25])
    warm = np.clip(C(skin) * np.float32([1.06, 0.66, 0.60]), 0, 1)
    cv.over(warm, blur(union(e(-0.50, 0.34, 0.20, 0.15), e(0.50, 0.34, 0.20, 0.15)), 0.10 * hr) * 0.55)
    cv.over('#fbf6ec', union(e(-0.34, 0.02, 0.165, 0.150), e(0.34, 0.02, 0.165, 0.150)))
    cv.over(eye, union(e(-0.32 + 0.05 * look, 0.03, 0.095, 0.125), e(0.36 + 0.05 * look, 0.03, 0.095, 0.125)))
    cv.over(dark, blur(union(KP.tube([q(0.05, 0.10), q(0.10, 0.27), q(-0.03, 0.31)], [0.05 * hr, 0.08 * hr, 0.07 * hr])), 0.02 * hr) * 0.55)
    if brows:
        cv.over(mix(hairc, '#1c120c', 0.35), union(*[KP.tube([q(g * 0.54, -0.20), q(g * 0.35, -0.32), q(g * 0.15, -0.265)], [0.05 * hr, 0.10 * hr, 0.07 * hr]) for g in (-1, 1)]) * 0.9)
    if mood == 2:
        m = KP.curve_m([q(-0.30, 0.48), q(0, 0.52), q(0.30, 0.48), q(0.18, 0.74), q(0, 0.80), q(-0.18, 0.74)], 4)
        cv.over('#6a1c18', m)
        cv.over('#ffffff', m * band(-1, hy + 0.58 * hr))
    else:
        k = 0.10 if mood else 0.02
        cv.over(mix(dark, '#8a2a20', 0.35), KP.tube([q(-0.27, 0.54 - k), q(-0.12, 0.58 + 0.3 * k), q(0.10, 0.58 + 0.3 * k), q(0.27, 0.54 - k)], [0.05 * hr, 0.085 * hr, 0.085 * hr, 0.05 * hr]))


def head_f(cv, hx, hy, hr, skin, hairc=None, kind='hair', mood=1, look=0.0, part=1, face=True):
    """a head from the front with a clear face and hair: hair, long, bun, curly, bald, tail"""
    hm, ears, _ = KP.back_head_m(hx, hy, hr)
    q = lambda u, v: (hx + u * hr, hy + v * hr)
    if kind == 'long':
        cv.shape(KP.curve_m([q(*p) for p in ((0, -1.24), (-0.72, -1.08), (-1.18, -0.42), (-1.26, 0.55), (-1.12, 1.35), (-0.55, 1.45), (0, 1.35), (0.55, 1.45), (1.12, 1.35), (1.26, 0.55), (1.18, -0.42), (0.72, -1.08))], 5),
                 hairc, bevel=hr * 0.35, gloss=0.35, shadow=0.15, outline=0.5, ow=0.007)
    elif kind == 'bun':
        cv.shape(ell(hx, hy - 1.22 * hr, 0.42 * hr, 0.36 * hr), hairc, bevel=hr * 0.25, gloss=0.4, shadow=0.1, outline=0.5, ow=0.007)
    elif kind == 'curly':
        cv.shape(union(*[ell(hx + a * hr, hy + b * hr, 0.42 * hr) for a, b in ((-0.95, -0.10), (-0.95, -0.55), (-0.62, -0.95), (-0.15, -1.15), (0.35, -1.10), (0.75, -0.80), (0.98, -0.40), (0.98, 0.05))]), hairc,
                 bevel=hr * 0.20, gloss=0.25, shadow=0.1, outline=0.5, ow=0.007)
    cv.shape(ears, darken(skin, 0.06), bevel=hr * 0.08, gloss=0.1, shadow=0, outline=0.45, ow=0.006)
    cv.shape(hm, skin, bevel=hr * 0.55, gloss=0.25, shadow=0.18, outline=0.55, ow=0.008)
    if face:
        mini_face(cv, hx, hy, hr, skin, hairc if hairc is not None else '#6a5a4a', mood, look)
    if hairc is not None and kind != 'bald':
        d = part
        fr = KP.curve_m([q(-1.03, 0.10), q(-1.02, -0.55), q(-0.55, -1.06), q(0, -1.20), q(0.55, -1.06), q(1.02, -0.55), q(1.03, 0.10), q(0.88, -0.24), q(0.62, -0.50),
                         q(-d * 0.28, -0.58), q(-0.62, -0.44), q(-0.88, -0.20)], 5)
        cv.shape(fr, hairc, bevel=hr * 0.25, gloss=0.4, shadow=0, outline=0.35, ow=0.005)
    return hm


def torso_f(x, base, s, sh=0.165, wa=0.120, hi=0.130, top=0.775, bot=0.42):
    """mask of a torso seen from the front; heights are fractions of the size s above the base line"""
    q = lambda u, v: (x + u * s, base - v * s)
    h = [(0.0, top + 0.012), (-0.075, top + 0.004), (-sh * 0.86, top - 0.030), (-sh, top - 0.100), (-(sh + wa) * 0.51, top - 0.20), (-wa, bot + 0.12), (-hi, bot + 0.03), (-hi * 0.92, bot - 0.03)]
    return KP.curve_m([q(*p) for p in h] + [q(0, bot - 0.05)] + [q(-u, v) for u, v in reversed(h[1:])], 6)


def legs_f(cv, x, base, s, col, boot, gap=0.070, w=0.118, hip=0.46, bs=1.0):
    for g in (-1, 1):
        cv.shape(KP.tube([(x + g * 0.058 * s, base - hip * s), (x + g * gap * s, base - 0.25 * s), (x + g * (gap + 0.010) * s, base - 0.055 * s)], [w * 1.10 * s, w * 0.98 * s, w * 0.86 * s]), col,
                 bevel=0.035 * s, gloss=0.2, shadow=0.3, outline=0.6, ow=0.009)
        q = lambda u, v: (x + g * (gap + 0.010) * s + g * u * s * bs, base - v * s * bs)
        cv.shape(KP.curve_m([q(-0.052, 0.085), q(0.050, 0.085), q(0.058, 0.045), q(0.082, 0.020), q(0.076, -0.004), q(-0.052, -0.004), q(-0.060, 0.040)], 5), boot, bevel=0.022 * s, gloss=0.5, shadow=0.35, outline=0.6, ow=0.009)


def arm_f(cv, pts, w, col, skin=None, glove=0.0, hand=1.0):
    """a sleeve through shoulder, elbow, wrist and a round hand beyond the wrist"""
    (ex, ey), (hx, hy) = pts[-2], pts[-1]
    L = math.hypot(hx - ex, hy - ey) or 1.0
    ux, uy = (hx - ex) / L, (hy - ey) / L
    if skin is not None:
        cv.shape(KP.tube([(hx - ux * w * 0.1, hy - uy * w * 0.1), (hx + ux * w * 0.50, hy + uy * w * 0.50)], [w * 0.74 * hand, w * 0.92 * hand]), skin, bevel=w * 0.28, gloss=0.2, shadow=0.25, outline=0.55, ow=0.007)
    cv.shape(KP.tube(pts, [w * 1.12] + [w] * (len(pts) - 2) + [w * 0.86]), col, bevel=w * 0.36, gloss=0.2, shadow=0.35, outline=0.6, ow=0.009)


def helmet(cv, x, y, r, visor='#1e4a86', shell='#f4f7fa', ringc='#aab6c2', d=1):
    """a space helmet"""
    cv.shape(rrect(x - r * 0.68, y + r * 0.62, x + r * 0.68, y + r * 1.02, r * 0.14), ringc, bevel=r * 0.14, gloss=0.6, shadow=0.35, outline=0.6, ow=0.008)
    cv.shape(ell(x, y, r, r * 0.98), shell, bevel=r * 0.6, gloss=0.6, shadow=0.35, outline=0.6, ow=0.009)
    v = KP.curve_m([(x + d * r * u, y + r * w) for u, w in ((-0.46, -0.30), (0.02, -0.52), (0.55, -0.44), (0.86, -0.05), (0.76, 0.38), (0.30, 0.54), (-0.24, 0.48), (-0.52, 0.12))], 5)
    cv.shape(v, lg((x - r, y - r * 0.6), (x + r, y + r * 0.6), (0, lighten(visor, 0.55)), (0.35, visor), (0.75, darken(visor, 0.6)), (1, visor)), bevel=r * 0.22, gloss=1.0, shadow=0, outline=0.7, ow=0.007)
    cv.over('#ffffff', KP.tube([(x - d * r * 0.18, y - r * 0.26), (x + d * r * 0.18, y - r * 0.36)], [r * 0.10, r * 0.13]) * 0.9)


# =================================================================================================== 9  deep crust foundry
@reg
def deep_crust_foundry():
    """section through the ground: a wide shaft down to the mantle, a glowing thread of metal wound up into the tower"""
    cv = Canvas(7144)
    cv.fill(lg((0, 0), (0, 0.36), (0, '#7fa8c4'), (0.6, '#d8d4b4'), (1, '#ffe2a4')))
    hz = 0.345
    x0, x1 = 0.375, 0.625
    # --- layers of rock
    y = [0.345, 0.420, 0.505, 0.595, 0.680, 0.760, 0.835, 1.10]
    cols = ('#7a5a34', '#b98a4e', '#8c5a36', '#5e4a42', '#7c3a24', '#a83216', '#ff6a14')
    nn = [noise(cv.rng, 5, 2)[0] for _ in range(7)]
    for k, c in enumerate(cols):
        prof = y[k] + (((nn[k] - 0.5) * 0.050 + 0.030 * np.sin(np.linspace(0, 1, len(nn[k])) * 5.0 + 0.8)) if k else np.zeros_like(nn[k]))
        m = np.clip((YN - prof[None, :]) * _P.U + 0.5, 0, 1).astype(np.float32)
        cv.mul(shift(blur(m, 0.008), 0, -0.010) * (1 - m), 0.35)
        cv.over(vgrad(lighten(c, 0.10), darken(c, 0.18), y[k], y[k + 1]), m)
        cv.add('#ffe0b0', np.clip(1 - np.abs(YN - prof[None, :] - 0.007) / 0.006, 0, 1).astype(np.float32) * 0.22)
    tx = noise(cv.rng, 26, 2)
    ground = band(hz, 1.1)
    cv.mul(np.clip(0.55 - tx, 0, 1) * 1.8 * ground * (YN < 0.83), 0.40)
    for a, b, q in ((0.13, 0.475, 0.022), (0.27, 0.560, 0.026), (0.78, 0.470, 0.024), (0.90, 0.565, 0.020), (0.72, 0.640, 0.028), (0.16, 0.655, 0.022), (0.88, 0.700, 0.024), (0.29, 0.725, 0.020)):       # stones
        cv.shape(ell(a, b, q * 1.25, q), '#a08a6c', bevel=q * 0.6, gloss=0.2, shadow=0.25, outline=0.5)
    s_ = [(0.205 + 0.0052 * t * math.cos(t * 0.85), 0.385 + 0.0052 * t * math.sin(t * 0.85)) for t in np.linspace(1.0, 8.2, 40)]                                                                  # an ammonite
    cv.shape(line([(a, b) for a, b in s_], 0.013), '#ead9b0', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.6, ow=0.006)
    # --- mantle
    lava = np.clip((YN - 0.80 - 0.02 * np.sin(XN * 9)) / 0.05, 0, 1)
    n = noise(cv.rng, 7, 3)
    hot = lerp(C('#e03808'), C('#ffd23c'), np.clip((n - 0.38) * 2.6, 0, 1))
    cv.over(hot, lava.astype(np.float32))
    cv.add('#ff6a1a', np.clip(1 - np.abs(YN - 0.80) / 0.16, 0, 1).astype(np.float32) ** 2 * 0.55)
    # --- shaft
    sh = rect(x0, hz - 0.01, x1, 0.880)
    cv.mul(blur(rect(x0 - 0.02, hz, x1 + 0.02, 0.84), 0.016), 0.55)
    cv.over(lg((0, hz), (0, 0.88), (0, '#140c0c'), (0.45, '#3a120c'), (0.75, '#a02a0c'), (1, '#ffb02c')), sh)
    for g, xx in ((1, x0), (-1, x1)):
        cv.shape(rect(min(xx - g * 0.012, xx + g * 0.024), hz - 0.01, max(xx - g * 0.012, xx + g * 0.024), 0.835), lg((0, hz), (0, 0.84), (0, '#a4aeb8'), (0.6, '#8a6a5c'), (1, '#ff8a3a')), bevel=0.010, gloss=0.5, shadow=0.25, outline=0.7)
        for yy in (0.420, 0.505, 0.590, 0.675, 0.760):
            cv.shape(rrect(xx - 0.034, yy - 0.013, xx + 0.034, yy + 0.013, 0.006), mix('#c4ccd4', '#ff8a3a', (yy - 0.42) / 0.5), bevel=0.009, gloss=0.6, shadow=0.3, outline=0.65)
    pool = ell(0.5, 0.875, 0.200, 0.050)
    cv.glow(pool, '#ffd040', 0.045, 1.0)
    cv.over('#fff4c0', blur(pool, 0.010))
    # --- winding tower
    steel = '#3c4d62'
    twr = union(line([(0.385, 0.350), (0.462, 0.125)], 0.026), line([(0.615, 0.350), (0.538, 0.125)], 0.026), line([(0.408, 0.290), (0.592, 0.290)], 0.016), line([(0.428, 0.225), (0.572, 0.225)], 0.016),
                line([(0.402, 0.295), (0.568, 0.228)], 0.012), line([(0.598, 0.295), (0.432, 0.228)], 0.012), line([(0.430, 0.222), (0.545, 0.150)], 0.012), line([(0.570, 0.222), (0.455, 0.150)], 0.012))
    cv.shape(poly([(0.13, 0.350), (0.13, 0.268), (0.225, 0.225), (0.320, 0.268), (0.320, 0.350)]), '#a8482a', bevel=0.012, gloss=0.2, shadow=0.3)                                                 # winding house
    cv.over('#ffd070', union(rect(0.158, 0.288, 0.190, 0.318), rect(0.262, 0.288, 0.294, 0.318)))
    cv.shape(twr, steel, bevel=0.008, gloss=0.5, shadow=0.3, outline=0.7)
    thr = union(line([(0.5, 0.880), (0.5, 0.125)], 0.026), line([(0.478, 0.105), (0.745, 0.255)], 0.020))
    cv.glow(thr, '#ff8a1a', 0.028, 1.0)
    cv.over('#ffc02e', thr)
    cv.over('#fff8d8', union(line([(0.5, 0.880), (0.5, 0.125)], 0.011), line([(0.478, 0.105), (0.745, 0.255)], 0.008)))
    cv.shape(ring(0.5, 0.135, 0.056, 0.056, 0.020), '#c8d2dc', bevel=0.008, gloss=0.8, shadow=0.3)
    cv.shape(union(*[line([(0.5 - 0.05 * math.cos(a), 0.135 - 0.05 * math.sin(a)), (0.5 + 0.05 * math.cos(a), 0.135 + 0.05 * math.sin(a))], 0.009) for a in (0.4, 1.45, 2.5)]), '#8a96a4', bevel=0.003, shadow=0, outline=0.4)
    cv.shape(ell(0.5, 0.135, 0.016), '#ff9a2a', bevel=0.007, gloss=0.7, shadow=0)
    # coil of finished metal beside the tower
    cx, cy = 0.780, 0.258
    cv.shape(union(rect(cx - 0.082, cy + 0.030, cx - 0.058, 0.352), rect(cx + 0.058, cy + 0.030, cx + 0.082, 0.352)), steel, bevel=0.007, shadow=0.3)
    cv.glow(ell(cx, cy, 0.08), '#ff7a1a', 0.030, 0.8)
    cv.shape(ell(cx, cy, 0.090), '#ff9a22', bevel=0.020, gloss=0.5, shadow=0.3)
    for q in (0.078, 0.060, 0.042):
        cv.over('#fff0a8', ring(cx, cy, q, q, 0.0075))
    cv.shape(ell(cx, cy, 0.026), '#3c4d62', bevel=0.010, gloss=0.6, shadow=0.1)
    return fin(cv, 'steel')


def lerp(a, b, t):
    return (a + (b - a) * np.asarray(t, np.float32)[..., None]).astype(np.float32)


# =================================================================================================== 10  accelerated evolution
def vault(cv, x, base, w, h, tint, fn):
    """a glass vault with a brass cap: bright inside, fn() paints what lives in it"""
    q = lambda u, v: (x + u * w * 0.5, base - v * h)
    m = KP.curve_m([q(-0.94, 0.0), q(-0.96, 0.30), q(-0.96, 0.62), q(-0.82, 0.84), q(-0.45, 0.975), q(0, 1.0), q(0.45, 0.975), q(0.82, 0.84), q(0.96, 0.62), q(0.96, 0.30), q(0.94, 0.0), q(0, -0.01)], 6)
    cv.glow(m, tint, 0.030, 0.55)
    cv.shape(m, lg((x, base - h), (x, base), (0, lighten(tint, 0.72)), (0.55, lighten(tint, 0.35)), (1, darken(tint, 0.25))), bevel=0.014, gloss=0.4, shadow=0.45, outline=0.8, ow=0.010)
    layer(cv, fn, m * (1 - blur(ring(x, base - h * 0.5, w * 0.48, h * 0.6, 0.0), 0.001) * 0))
    cv.over('#ffffff', KP.tube([q(-0.66, 0.72), q(-0.72, 0.45), q(-0.70, 0.20)], [0.010, 0.018, 0.008]) * 0.75)
    cv.over('#ffffff', blur(ell(*q(-0.30, 0.90), w * 0.16, h * 0.022), 0.003) * 0.7)
    cv.shape(rrect(x - w * 0.53, base - 0.018, x + w * 0.53, base + 0.030, 0.008), '#d8a840', bevel=0.012, gloss=0.8, shadow=0.35, outline=0.65)
    cv.shape(union(rrect(x - w * 0.20, base - h * 1.045, x + w * 0.20, base - h * 0.975, 0.008), ell(x, base - h * 1.065, w * 0.09)), '#d8a840', bevel=0.010, gloss=0.8, shadow=0.2, outline=0.65)


@reg
def accelerated_evolution_garden():
    """fish, newt, lizard, bird in four vaults before a great clock"""
    cv = Canvas(7145)
    cv.fill(rg(0.5, 0.36, 0.80, (0, '#7a4ad0'), (0.45, '#33206e'), (1, '#0c0a24')))
    cx, cy, r = 0.5, 0.375, 0.300
    rm = ring(cx, cy, r, r, 0.040)
    cv.glow(rm, '#c890ff', 0.035, 0.75)
    cv.shape(rm, '#dcb8ff', bevel=0.016, gloss=0.8, shadow=0.2)
    for k in range(12):
        a = math.radians(k * 30)
        r0 = r - (0.080 if k % 3 == 0 else 0.055)
        cv.over('#f4e6ff', line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + (r - 0.030) * math.cos(a), cy + (r - 0.030) * math.sin(a))], 0.017 if k % 3 == 0 else 0.010))
    for k in range(9):                                                       # the hand races: a fan of its own traces
        a = math.radians(-58 - k * 7.5)
        cv.add('#ffe08a', PO(T(cx, cy, 58 + k * 7.5), [(0, -0.008), (0.225, -0.003), (0.225, 0.003), (0, 0.008)]) * (0.55 * (1 - k / 9.0)))
    cv.shape(PO(T(cx, cy, 58), [(-0.03, -0.012), (0.200, -0.007), (0.245, 0), (0.200, 0.007), (-0.03, 0.012)]), '#ffe08a', bevel=0.006, gloss=0.6, shadow=0.2)
    cv.shape(ell(cx, cy, 0.022), '#ffe08a', bevel=0.010, gloss=0.8, shadow=0.1)
    cv.shape(KP.curve_m([(-0.2, 1.1), (-0.2, 0.86), (0.05, 0.830), (0.27, 0.842), (0.5, 0.826), (0.73, 0.842), (0.95, 0.830), (1.2, 0.86), (1.2, 1.1)], 5), '#3f8a3c', bevel=0.03, gloss=0.1, shadow=0.4)
    n = noise(cv.rng, 34, 2)
    cv.add('#c8f06a', np.clip((n - 0.55) * 3, 0, 1) * band(0.85, 1.1) * 0.5)
    base, w, h = 0.855, 0.205, 0.455

    def fish(x):
        def go():
            f = T(x + 0.004, 0.625, 62, 0.250)
            cv.over('#1f86c8', band(0.52, 1.0) * 0.55)
            cv.over('#e8fbff', union(*[ell(x + a, b, q) for a, b, q in ((0.045, 0.505, 0.011), (0.020, 0.470, 0.008), (0.055, 0.560, 0.007))]) * 0.9)
            for p in ([(-0.27, 0.0), (-0.40, -0.13), (-0.60, -0.20), (-0.50, 0.0), (-0.60, 0.20), (-0.40, 0.13)], [(0.18, -0.12), (0.02, -0.33), (-0.20, -0.26), (-0.17, -0.07)], [(0.10, 0.12), (-0.04, 0.32), (-0.16, 0.10)]):
                cv.shape(CU(f, p, 5), '#ffb02a', bevel=0.008, gloss=0.4, shadow=0.15, outline=0.7, ow=0.008)
            b = CU(f, [(0.52, 0.01), (0.38, -0.13), (0.10, -0.205), (-0.18, -0.12), (-0.33, -0.045), (-0.33, 0.045), (-0.18, 0.12), (0.10, 0.195), (0.38, 0.13)], 6)
            cv.shape(b, '#ff7418', bevel=0.022, gloss=0.6, shadow=0.2, outline=0.7, ow=0.009)
            for u, q in ((0.18, 0.060), (-0.12, 0.050)):
                cv.over('#fff4e4', TB(f, [(u, -0.25), (u + 0.04, 0.0), (u, 0.25)], [q, q * 1.3, q], 0.25 / 0.25 * 0.35) * b)
            cv.over('#ffffff', EL(f, 0.35, -0.035, 0.060))
            cv.over('#101418', EL(f, 0.37, -0.035, 0.036))
        return go

    def newt(x, body, spot, tail_curl, y=0.625, k=1.0):
        def go():
            f = T(x, y, 0, 0.215 * k)
            for p, ws in (([(-0.03, -0.42), (-0.24, -0.46), (-0.33, -0.66)], (0.10, 0.075, 0.055)), ([(0.05, -0.40), (0.26, -0.32), (0.36, -0.46)], (0.10, 0.075, 0.055)),
                          ([(-0.04, 0.16), (-0.25, 0.10), (-0.36, 0.30)], (0.11, 0.080, 0.055)), ([(0.05, 0.14), (0.26, 0.20), (0.35, 0.02)], (0.11, 0.080, 0.055))):
                cv.shape(TB(f, p, ws, 0.215 * k), darken(body, 0.12), bevel=0.006, gloss=0.3, shadow=0.2, outline=0.7, ow=0.008)
                e = p[-1]
                for a in (-0.07, 0.0, 0.07):
                    cv.shape(TB(f, [e, (e[0] + a, e[1] + (-0.10 if e[1] < p[1][1] else 0.10))], (0.040, 0.030), 0.215 * k), darken(body, 0.12), bevel=0.003, shadow=0.1, outline=0.6, ow=0.006)
            if tail_curl:
                pts = [(0.0, 0.10), (-0.05, 0.34), (0.02, 0.56), (0.18, 0.62), (0.26, 0.50), (0.18, 0.41), (0.11, 0.48)]
                ws = (0.17, 0.12, 0.095, 0.078, 0.062, 0.050, 0.036)
            else:
                pts = [(0.0, 0.10), (0.08, 0.34), (-0.05, 0.54), (0.05, 0.76)]
                ws = (0.18, 0.13, 0.10, 0.02)
            cv.shape(TB(f, pts, ws, 0.215 * k, 0.25), body, bevel=0.010, gloss=0.4, shadow=0.2, outline=0.7, ow=0.009)
            b = CU(f, [(0.0, -0.86), (-0.115, -0.76), (-0.125, -0.62), (-0.075, -0.52), (-0.125, -0.36), (-0.150, -0.14), (-0.105, 0.10), (0.0, 0.20), (0.110, 0.10), (0.150, -0.14), (0.130, -0.36), (0.080, -0.52),
                       (0.130, -0.62), (0.115, -0.76)], 5)
            cv.shape(b, body, bevel=0.016, gloss=0.55, shadow=0.2, outline=0.7, ow=0.009)
            if tail_curl:
                cv.over(spot, TB(f, [(0.0, -0.52), (0.01, -0.15), (-0.01, 0.12), (-0.05, 0.34)], (0.02, 0.060, 0.050, 0.015), 0.215 * k) * 0.9)
            else:
                cv.over(spot, union(*[EL(f, a, b_, 0.042) for a, b_ in ((-0.055, -0.40), (0.065, -0.30), (-0.060, -0.16), (0.050, -0.05), (-0.02, 0.08), (0.05, 0.30))]))
            for g in (-1, 1):
                cv.shape(EL(f, g * 0.085, -0.695, 0.048), '#ffe88a', bevel=0.004, gloss=0.6, shadow=0, outline=0.6, ow=0.005)
                cv.over('#101418', EL(f, g * 0.090, -0.700, 0.024))
        return go

    def bird(x):
        def go():
            f = T(x, 0.625, 0, 0.235)
            cv.shape(TB(f, [(-0.55, 0.23), (0.0, 0.20), (0.55, 0.12)], (0.075, 0.065, 0.050), 0.235), '#7a4a24', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.6, ow=0.007)
            cv.shape(CU(f, [(-0.13, 0.05), (-0.30, 0.38), (-0.28, 0.66), (-0.16, 0.70), (-0.05, 0.40), (0.02, 0.12)], 5), '#3a4ad0', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.7, ow=0.008)
            b = CU(f, [(0.18, -0.62), (0.03, -0.66), (-0.11, -0.54), (-0.14, -0.34), (-0.22, -0.10), (-0.16, 0.12), (0.02, 0.20), (0.18, 0.10), (0.27, -0.12), (0.24, -0.34), (0.27, -0.48)], 6)
            cv.shape(b, '#c040e0', bevel=0.020, gloss=0.5, shadow=0.2, outline=0.7, ow=0.009)
            cv.over('#ffd23a', blur(CU(f, [(0.10, -0.32), (0.24, -0.30), (0.27, -0.12), (0.18, 0.08), (0.06, 0.10), (0.05, -0.12)], 5), 0.004) * b)
            cv.shape(CU(f, [(-0.13, -0.34), (0.02, -0.26), (0.03, -0.05), (-0.12, 0.10), (-0.22, 0.20), (-0.22, -0.08)], 5), '#3a4ad0', bevel=0.010, gloss=0.5, shadow=0.15, outline=0.6, ow=0.007)
            cv.shape(PO(f, [(0.22, -0.55), (0.44, -0.44), (0.22, -0.38)]), '#ffa01e', bevel=0.006, gloss=0.6, shadow=0.1, outline=0.7, ow=0.007)
            cv.over('#ffffff', EL(f, 0.11, -0.49, 0.060))
            cv.over('#101418', EL(f, 0.125, -0.49, 0.036))
            cv.over('#c87a1e', union(*[TB(f, [(a, 0.12), (a, 0.22)], (0.035, 0.035), 0.235) for a in (-0.02, 0.07)]))
        return go
    xs = (0.172, 0.391, 0.610, 0.829)
    vault(cv, xs[0], base, w, h, '#38b4f0', fish(xs[0]))
    vault(cv, xs[1], base, w, h, '#58d8c0', newt(xs[1], '#2a2f5a', '#ff8a1e', False))
    vault(cv, xs[2], base, w, h, '#a8e050', newt(xs[2], '#1f9a3a', '#f4f05a', True))
    vault(cv, xs[3], base, w, h, '#ffd8a0', bird(xs[3]))
    return fin(cv, 'steel')


# =================================================================================================== 11  Selene directorate
@reg
def selene_terraforming_directorate():
    """two people at the control-room window: half of the Moon is already green and blue"""
    cv = Canvas(7146)
    K.space(cv, '#0c1638', neb='#20286a', nstars=55)
    cx, cy, r = 0.500, 0.405, 0.310
    halo(cv, cx, cy, 0.52, '#7ab4ff', 0.35, 1.6)
    K.planet(cv, cx, cy, r, 'moon')
    moon = cv.img.copy()
    K.planet(cv, cx, cy, r, 'earth')
    n = noise(cv.rng, 8, 3)
    a = np.clip((cx + 0.030 + (n - 0.5) * 0.22 - XN) / 0.022, 0, 1)
    a = np.where(np.hypot(XN - cx, YN - cy) < r * 1.2, a, np.clip((cx - XN) / 0.06, 0, 1))[..., None]
    cv.img = (moon * (1 - a) + cv.img * a).astype(np.float32)
    d = ell(cx, cy, r)
    cv.add('#c0ffb0', np.clip(a[..., 0] * (1 - a[..., 0]) * 4, 0, 1).astype(np.float32) * d * 0.35)
    cv.add('#a8d8ff', np.clip(d - shift(blur(d, 0.012), 0.014, 0.014), 0, 1) * 0.7)
    # --- the window: slanted steel frame
    fr = '#7f94b4'
    hole = KP.curve_m([(0.075, 0.115), (0.50, 0.085), (0.925, 0.115), (0.945, 0.40), (0.915, 0.715), (0.50, 0.725), (0.085, 0.715), (0.055, 0.40)], 6)
    cv.add('#dcecff', poly([(0.13, 0.05), (0.21, 0.05), (0.42, 0.74), (0.30, 0.74)]) * hole * 0.07)
    cv.shape(1 - hole, lg((0, 0), (0, 1), (0, '#8ea4c4'), (0.6, '#54688a'), (1, '#28344a')), bevel=0.020, gloss=0.6, shadow=0.5)
    for x, g in ((0.275, -1), (0.725, 1)):
        cv.shape(KP.tube([(x + g * 0.012, 0.09), (x, 0.42), (x + g * 0.012, 0.73)], [0.021, 0.021, 0.021]), fr, bevel=0.009, gloss=0.6, shadow=0.35)
    # --- desk under the window
    cv.shape(poly([(-0.2, 0.735), (1.2, 0.735), (1.2, 0.80), (-0.2, 0.80)]), lg((0, 0.735), (0, 0.80), (0, '#8ea4c0'), (1, '#46566e')), bevel=0.010, gloss=0.5, shadow=0.4)
    for i, x in enumerate(np.arange(0.10, 0.95, 0.075)):
        c = ('#4affa0', '#4ac8ff', '#ffd04a', '#4affa0', '#ff6a5a')[i % 5]
        cv.glow(rect(x, 0.755, x + 0.045, 0.778), c, 0.010, 0.6)
        cv.over(c, rect(x, 0.755, x + 0.045, 0.778))
    cv.over(vgrad('#3a4c68', '#141c2c', 0.80, 1.0), band(0.80, 1.1))
    halo(cv, 0.5, 0.80, 0.42, '#6ab0e0', 0.25)
    # --- two people, seen from behind
    def rimlight(m, dx, col='#a8dcff', k=0.75):
        cv.add(col, np.clip(m - shift(m, dx, 0.010), 0, 1) * k)
    s = 0.60
    P = dict(h=(0.292, 0.468), n=(0.285, 0.545), p=(0.280, 0.725), a1=[(0.372, 0.520), (0.436, 0.425)], a2=[(0.215, 0.640), (0.250, 0.720)], l1=[(0.300, 0.85), (0.302, 0.985)], l2=[(0.258, 0.85), (0.250, 0.985)], dir=1)
    KP.fig(cv, P, s, '#e06a2a', legc='#26304a', skin='#d8a078', feet='#12141a')
    KP.hair(cv, 0.292, 0.468, s, 1, '#2a1a12')
    cv.shape(KP.tube([(0.430, 0.435), (0.452, 0.395)], [0.020, 0.014]), '#d8a078', bevel=0.006, shadow=0.1, outline=0.5)                                   # pointing finger
    KP.street(cv, 0.695, 0.965, 0.545, '#2f8f86', hat='long', hairc='#c87a34', skin='#ecc0a0')
    return fin(cv, 'steel')


# =================================================================================================== 12  Jovian volatiles
@reg
def jovian_volatiles_importer():
    """a Victorian gasometer in the amber evening, Jupiter above, a container coming down on its cables"""
    cv = Canvas(7148)
    cv.fill(lg((0, 0), (0, 0.82), (0, '#6a2a22'), (0.35, '#bf5f28'), (0.72, '#ffae4c'), (1, '#ffe6a8')))
    keep = cv.img.copy()
    K.planet(cv, 0.285, 0.285, 0.215, 'jupiter')
    j = ell(0.285, 0.285, 0.235)
    a = blur(j, 0.010)[..., None] * 0.62
    cv.img = (keep * (1 - a) + cv.img * a).astype(np.float32)
    cv.over('#ffe8c4', ell(0.285, 0.285, 0.215) * np.clip(1.05 - np.hypot(XN - 0.215, YN - 0.200) / 0.30, 0, 1) * 0.62)
    cv.over('#e88a3c', blur(ell(0.285, 0.285, 0.215), 0.004) * np.clip((YN - 0.30) / 0.30, 0, 1) * 0.35)
    K.hills(cv, 0.835, '#8a5a34', amp=0.010)
    for x, h in ((0.03, 0.06), (0.09, 0.035), (0.90, 0.055), (0.97, 0.035)):                                                   # roofs of the old town
        cv.over('#7a4a34', union(rect(x - 0.035, 0.84 - h, x + 0.035, 0.85), poly([(x - 0.045, 0.842 - h), (x, 0.80 - h), (x + 0.045, 0.842 - h)])) * 0.85)
    cv.over(vgrad('#6a4428', '#2c1a10', 0.84, 1.0), band(0.845, 1.1))
    cx, rx, ry = 0.455, 0.355, 0.062
    top, bot = 0.345, 0.850
    iron, far = '#5c2c22', '#a4683e'
    P = lambda a, y: (cx + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a)))
    angs = [k * 30 + 15 for k in range(12)]
    # back of the frame
    for y in (top, 0.515):
        cv.shape(arc(cx, y, rx, ry, 180, 360, 0.014), far, bevel=0.005, gloss=0.3, shadow=0, outline=0.45)
        cv.shape(arc(cx, y + 0.032, rx, ry, 180, 360, 0.008), far, bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    for a in angs:
        if math.sin(math.radians(a)) < 0:
            x, y = P(a, 0)
            cv.shape(rect(x - 0.008, top + y, x + 0.008, bot + y), far, bevel=0.005, gloss=0.3, shadow=0, outline=0.5)
    # the holder: a riveted iron drum, half full
    tx, t0, t1 = 0.300, 0.545, 0.840
    drum = union(rect(cx - tx, t0, cx + tx, t1), ell(cx, t1, tx, 0.055))
    g = np.clip((XN - cx + tx) / (2 * tx), 0, 1) * np.ones_like(YN)
    col = _stops(g, [(0, '#28686a'), (0.22, '#7cc0b4'), (0.42, '#4a9490'), (0.8, '#1f5052'), (1, '#173a3e')])
    cv.shape(drum, col, bevel=0.012, gloss=0.15, shadow=0.45)
    for y in (0.605, 0.690, 0.775):
        cv.over('#123236', arc(cx, y, tx, 0.055, 0, 180, 0.008) * drum * 0.75)
        cv.add('#d0fff0', arc(cx, y + 0.009, tx, 0.055, 0, 180, 0.005) * drum * 0.25)
    for k, y in enumerate((0.605, 0.690, 0.775)):
        for a in range(20 + 15 * (k % 2), 180, 30):
            x = cx + tx * math.cos(math.radians(a))
            q = 0.055 * math.sin(math.radians(a))
            cv.mul(line([(x, y + q), (x, y + q + 0.085)], 0.006) * drum, 0.35)
    dome = union(ell(cx, t0, tx, 0.055), KP.curve_m([(cx - tx, t0), (cx - tx * 0.6, t0 - 0.065), (cx, t0 - 0.088), (cx + tx * 0.6, t0 - 0.065), (cx + tx, t0), (cx, t0 + 0.03)], 6))
    cv.shape(dome, lg((cx - tx, t0 - 0.08), (cx + tx, t0 + 0.06), (0, '#c8f0e0'), (0.4, '#6cb4a8'), (1, '#2a6a68')), bevel=0.030, gloss=0.6, shadow=0.15)
    cv.shape(ell(cx, t0 - 0.080, 0.030, 0.014), '#d8a840', bevel=0.008, gloss=0.8, shadow=0.2)
    # front of the frame
    for a in angs:
        if math.sin(math.radians(a)) > 0:
            x, y = P(a, 0)
            w = 0.013
            cv.shape(rect(x - w, top + y - 0.020, x + w, bot + y + 0.012), iron, bevel=0.007, gloss=0.5, shadow=0.35, outline=0.7)
            cv.shape(union(rect(x - w * 1.9, bot + y - 0.010, x + w * 1.9, bot + y + 0.016), rect(x - w * 1.7, top + y - 0.030, x + w * 1.7, top + y - 0.012)), lighten(iron, 0.12), bevel=0.005, gloss=0.4, shadow=0.2, outline=0.6)
    for y in (top, 0.515):
        q = arc(cx, y, rx, ry, 0, 180, 0.017)
        cv.shape(q, iron, bevel=0.007, gloss=0.5, shadow=0.25, outline=0.7)
        cv.shape(arc(cx, y + 0.045, rx, ry, 0, 180, 0.010), iron, bevel=0.004, gloss=0.4, shadow=0.15, outline=0.6)
        z = [(cx + rx * math.cos(math.radians(b)), y + ry * math.sin(math.radians(b)) + (0.045 if i % 2 else 0.0)) for i, b in enumerate(range(0, 181, 10))]
        cv.over(iron, line(z, 0.007) * 0.95)
    # --- the container on its cables
    f = T(0.690, 0.215, 5)
    for u in (-0.150, 0.150):
        for v in (-0.05, 0.05):
            cv.over('#2c1814', line([f(u + v, -0.055), (f(u, 0)[0] * 0.55 + 0.690 * 0.45, -0.05)], 0.0075))
    b = CU(f, [(-0.235, 0), (-0.222, -0.050), (-0.185, -0.070), (0.0, -0.073), (0.185, -0.070), (0.222, -0.050), (0.235, 0), (0.222, 0.050), (0.185, 0.070), (0.0, 0.073), (-0.185, 0.070), (-0.222, 0.050)], 5)
    cv.shape(b, lg(f(0, -0.075), f(0, 0.075), (0, '#ffffff'), (0.35, '#e4ecf2'), (0.75, '#92a4b4'), (1, '#5a6a7a')), bevel=0.030, gloss=0.9, shadow=0.35)
    for u in (-0.150, 0.150):
        cv.shape(PO(f, [(u - 0.016, -0.076), (u + 0.016, -0.076), (u + 0.016, 0.076), (u - 0.016, 0.076)]), '#e0562a', bevel=0.010, gloss=0.6, shadow=0.1, outline=0.6)
    for u, c in ((-0.055, '#c8783c'), (0.0, '#f0d0a0'), (0.055, '#c8783c')):                                                        # the bands of Jupiter as its mark
        cv.over(c, PO(f, [(u - 0.022, -0.072), (u + 0.022, -0.072), (u + 0.022, 0.072), (u - 0.022, 0.072)]) * 0.80)
    return fin(cv, 'steel')


# =================================================================================================== 13  antimatter arsenal
@reg
def antimatter_arsenal():
    """one magenta spark floats in a glass bottle between two gold coils, behind a very thick wall"""
    cv = Canvas(7149)
    cv.fill('#3a3a40')
    r = np.hypot(XN - 0.5, YN - 0.5)
    ang = np.arctan2(YN - 0.5, XN - 0.5)
    cv.shape(rect(-0.1, -0.1, 1.1, 1.1), lg((0, 0), (1, 1), (0, '#6a6a72'), (0.5, '#3c3c44'), (1, '#1c1c22')), bevel=0, shadow=0, outline=0)
    tone(cv, np.ones_like(XN), 0.18, 20)
    # hazard ring of the opening
    hz = ell(0.5, 0.5, 0.470)
    cv.shape(ell(0.5, 0.5, 0.492), '#25252b', bevel=0.014, gloss=0.4, shadow=0.4)
    t = ang / (2 * math.pi) * 22 + r * 5.5
    q = t - np.floor(t)
    st = np.clip((np.abs(q - 0.5) - 0.25) * r * 34 + 0.5, 0, 1).astype(np.float32)[..., None]
    cv.shape(hz, (C('#ffc21a') * (1 - st) + C('#17171b') * st).astype(np.float32), bevel=0.020, gloss=0.4, shadow=0.1)
    cv.shape(ell(0.5, 0.5, 0.385), '#8a8a94', bevel=0.020, gloss=0.6, shadow=0.25)
    cv.shape(ell(0.5, 0.5, 0.352), rg(0.5, 0.5, 0.36, (0, '#4a1450'), (0.45, '#1e0a26'), (1, '#050308')), bevel=0.030, depth=-1.0, gloss=0, shadow=0, outline=0.8)
    # --- stands above and below
    for g in (-1, 1):
        y = 0.5 + g * 0.325
        cv.shape(poly([(0.40, 0.5 + g * 0.36), (0.425, 0.5 + g * 0.235), (0.575, 0.5 + g * 0.235), (0.60, 0.5 + g * 0.36)]), hgrad('#c8ccd4', '#4a4c56', 0.40, 0.60), bevel=0.018, gloss=0.7, shadow=0.4)
    # --- lines of the field
    for k in (0.055, 0.105, 0.160):
        for g in (-1, 1):
            c = [(0.5 + g * (0.040 + 0.5 * k * (1 + math.cos(math.radians(a)))), 0.5 + 0.205 * math.sin(math.radians(a)) ) for a in range(-90, 91, 10)]
            c = [(0.5 + g * (0.030 + k * (1 - ((y - 0.5) / 0.215) ** 2)), y) for y in np.linspace(0.29, 0.71, 20)]
            m = line([(float(a), float(b)) for a, b in c], 0.006)
            cv.add('#ff70e0', m * 0.40)
    # --- coils: a gold torus with its windings
    def coil(y, front):
        rx, ry, w = 0.192, 0.068, 0.058
        m = ring(0.5, y, rx, ry, w) * (band(y, 2) if front else band(-1, y))
        cv.shape(m, '#ffc02e' if front else '#a8721a', bevel=0.026, gloss=0.9 if front else 0.3, shadow=0.45 if front else 0.1, outline=0.75)
        th = np.arctan2((YN - y) / ry, (XN - 0.5) / rx)
        g_ = 0.5 + 0.5 * np.cos(th * 36)
        cv.mul((m * np.clip((g_ - 0.62) / 0.30, 0, 1)).astype(np.float32), 0.62)
        cv.add('#fff0a8', (m * np.clip((0.30 - g_) / 0.30, 0, 1) * np.clip(1 - np.abs(YN - (y + (ry if front else -ry) * np.abs(np.sin(th)) - 0.012)) / 0.030, 0, 1)).astype(np.float32) * (0.45 if front else 0.15))
    ys = (0.262, 0.738)
    for y in ys:
        coil(y, False)
    # --- bottle
    bt = KP.curve_m([(0.5 - 0.118, 0.5), (0.5 - 0.116, 0.350), (0.5 - 0.085, 0.265), (0.5, 0.240), (0.5 + 0.085, 0.265), (0.5 + 0.116, 0.350), (0.5 + 0.118, 0.5), (0.5 + 0.116, 0.650), (0.5 + 0.085, 0.735), (0.5, 0.760),
                     (0.5 - 0.085, 0.735), (0.5 - 0.116, 0.650)], 6)
    cv.over('#b8d8ff', bt * 0.10)
    edge = np.clip(bt - blur(bt, 0.020), 0, 1)
    cv.add('#cfe6ff', np.clip(edge * 1.9, 0, 1) * 0.95)
    # --- the spark
    halo(cv, 0.5, 0.5, 0.25, '#ff30d0', 0.95, 2.2)
    cv.over('#ffb0f0', star(0.5, 0.5, 0.115, 4, 0.13, soft=1.2))
    cv.over('#ffb0f0', star(0.5, 0.5, 0.070, 4, 0.20, rot=math.pi / 4, soft=1.2))
    cv.glow(ell(0.5, 0.5, 0.030), '#ff40d8', 0.030, 1.6)
    cv.over('#ffffff', ell(0.5, 0.5, 0.024))
    for y in ys:
        coil(y, True)
    cv.over('#ffffff', KP.tube([(0.418, 0.345), (0.408, 0.45), (0.412, 0.58)], [0.010, 0.019, 0.010]) * 0.85)
    cv.over('#ffffff', KP.tube([(0.586, 0.60), (0.580, 0.645)], [0.010, 0.008]) * 0.6)
    for a in range(45, 360, 90):                                                                                                         # bolts in the corners of the wall
        x, y = 0.5 + 0.580 * math.cos(math.radians(a)), 0.5 + 0.580 * math.sin(math.radians(a))
        cv.shape(K.gear(x, y, 0.036, 6, hole=0.0), '#a8aab4', bevel=0.014, gloss=0.6, shadow=0.3)
    return fin(cv, 'steel')


# =================================================================================================== 14  pathfinder probes
def probe(cv, x, y, s, ang=0.0, legs=True, fire=False):
    """a little gold-foil explorer: box, dish, two blue wings, one curious eye"""
    f = T(x, y, ang, s)
    if fire:
        for g in (-0.10, 0.10):
            m = PO(f, [(g - 0.045, 0.20), (g + 0.045, 0.20), (g, 0.62)])
            cv.glow(m, '#38b8ff', 0.030, 1.0)
            cv.over('#8ae4ff', blur(m, 0.004))
            cv.over('#ffffff', blur(PO(f, [(g - 0.022, 0.19), (g + 0.022, 0.19), (g, 0.40)]), 0.003))
    if legs:
        for a, b in ((-0.12, -0.25), (0.12, 0.25), (0.0, 0.03)):
            cv.shape(TB(f, [(a, 0.15), (b, 0.335)], (0.040, 0.030), s), '#c0cad4', bevel=0.008 * s, gloss=0.6, shadow=0.25, outline=0.6, ow=0.007)
            cv.shape(EL(f, b, 0.345, 0.052, 0.022), '#8a96a4', bevel=0.006 * s, gloss=0.5, shadow=0.2, outline=0.6, ow=0.006)
    for g in (-1, 1):
        cv.shape(PO(f, [(g * 0.16, -0.018), (g * 0.24, -0.018), (g * 0.24, 0.018), (g * 0.16, 0.018)]), '#c0cad4', bevel=0.004, shadow=0.1, outline=0.5, ow=0.006)
        w = PO(f, [(g * 0.225, -0.125), (g * 0.520, -0.155), (g * 0.520, 0.115), (g * 0.225, 0.095)])
        cv.shape(w, lg(f(g * 0.2, -0.15), f(g * 0.5, 0.12), (0, '#58a8ff'), (0.5, '#2468dc'), (1, '#143c98')), bevel=0.012 * s, gloss=0.8, shadow=0.3, outline=0.7, ow=0.009)
        cv.over('#b8dcff', union(*[line([f(g * u, -0.15), f(g * u, 0.11)], 0.010 * s) for u in (0.325, 0.425)], line([f(g * 0.225, -0.018), f(g * 0.52, -0.022)], 0.010 * s)) * w * 0.8)
    b = CU(f, [(-0.165, -0.150), (-0.10, -0.180), (0.10, -0.180), (0.165, -0.150), (0.180, 0.0), (0.160, 0.165), (0.10, 0.190), (-0.10, 0.190), (-0.160, 0.165), (-0.180, 0.0)], 5)
    cv.shape(b, lg(f(-0.17, -0.18), f(0.17, 0.19), (0, '#fff0a0'), (0.35, '#ffc432'), (0.7, '#d88a14'), (1, '#8a4c08')), bevel=0.045 * s, gloss=0.8, shadow=0.35, outline=0.75, ow=0.010)
    for a, c, d, e, k in ((-0.15, -0.10, -0.03, -0.16, 1), (0.14, -0.13, 0.06, -0.02, 0), (-0.16, 0.11, -0.05, 0.04, 0), (0.15, 0.13, 0.05, 0.17, 1)):                       # creases of the foil
        ln = line([f(a, c), f(d, e)], 0.016 * s) * b
        cv.over('#fff6c0' if k else '#9a5a0a', ln * 0.75)
    cv.shape(EL(f, 0.0, 0.015, 0.098), '#e8edf2', bevel=0.018 * s, gloss=0.6, shadow=0.15, outline=0.7, ow=0.008)
    cv.shape(EL(f, 0.0, 0.015, 0.074), '#0e1a2c', bevel=0.016 * s, gloss=0.4, shadow=0, outline=0.5, ow=0.006)
    cv.over('#38c8ff', EL(f, 0.010, 0.020, 0.040))
    cv.over('#ffffff', EL(f, -0.026, -0.018, 0.024))
    cv.shape(TB(f, [(0.0, -0.17), (0.02, -0.26)], (0.035, 0.030), s), '#c0cad4', bevel=0.005, shadow=0.1, outline=0.5, ow=0.006)
    g = T(*f(0.035, -0.315), ang - 24, s)
    cv.shape(EL(g, 0, 0.018, 0.150, 0.075), '#a8b4c0', bevel=0.012 * s, gloss=0.4, shadow=0.2, outline=0.7, ow=0.008)
    cv.shape(EL(g, 0, 0, 0.150, 0.062), '#f6f9fc', bevel=0.016 * s, depth=-0.9, gloss=0.3, shadow=0, outline=0.4, ow=0.006)
    cv.shape(TB(g, [(0, 0.0), (0, -0.075)], (0.016, 0.014), s), '#c0cad4', bevel=0.003, shadow=0, outline=0.5, ow=0.005)
    cv.shape(EL(g, 0, -0.085, 0.022), '#ff5a3a', bevel=0.006, gloss=0.8, shadow=0, outline=0.5, ow=0.005)


@reg
def pathfinder_probe_foundry():
    """a belt full of identical golden probes; the first one is already away"""
    cv = Canvas(7150)
    cv.fill(rg(0.62, 0.42, 0.85, (0, '#5a4630'), (0.5, '#2c2220'), (1, '#0b090c')))
    for k in range(5):                                                       # gates of the hall, smaller and smaller
        t = 0.62 ** k
        x0, x1, y0, y1 = 0.80 - 0.98 * t, 0.80 + 0.60 * t, 0.42 - 0.62 * t, 0.42 + 0.50 * t
        m = sub(rect(x0, y0, x1, y1), rect(x0 + 0.045 * t, y0 + 0.045 * t, x1 - 0.045 * t, y1 + 1))
        cv.shape(m, mix('#6a5a48', '#2a2220', 0.25 + 0.12 * k), bevel=0.010 * t + 0.002, gloss=0.4, shadow=0.2, outline=0.5)
        lamp = rect(0.80 - 0.32 * t, y0 + 0.050 * t, 0.80 - 0.08 * t, y0 + 0.078 * t)
        cv.glow(lamp, '#ffd890', 0.02, 0.6)
        cv.over('#fff2cc', lamp)
    # --- belt from the left foreground to the far right
    A, B, D, E = (-0.12, 0.79), (0.40, 1.12), (0.905, 0.500), (0.800, 0.474)
    blt = poly([A, B, D, E])
    cv.shape(poly([B, (B[0], 1.25), (0.905, 0.560), D]), '#1c1e24', bevel=0.006, gloss=0.2, shadow=0.4)
    cv.shape(blt, lg((0.1, 0.95), (0.87, 0.48), (0, '#4c535e'), (1, '#22262e')), bevel=0.012, gloss=0.3, shadow=0.2)
    for k in range(13):
        t = 1 - 0.80 ** k
        a = (A[0] + (E[0] - A[0]) * t, A[1] + (E[1] - A[1]) * t)
        b = (B[0] + (D[0] - B[0]) * t, B[1] + (D[1] - B[1]) * t)
        cv.mul(line([a, b], 0.012 * (1 - t) + 0.002), 0.45)
    for p, q in ((A, E), (B, D)):
        cv.shape(poly([p, q, (q[0], q[1] - 0.006), (p[0], p[1] - 0.034)]), '#ffb42e', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.6)
    for x, y, s in ((0.800, 0.430, 0.150), (0.700, 0.492, 0.225), (0.540, 0.592, 0.340)):
        gshadow(cv, x + 0.01, y + s * 0.36, s * 0.34, s * 0.07, 0.6, 0.008)
        probe(cv, x, y, s)
    gshadow(cv, 0.270, 0.905, 0.19, 0.035, 0.6)
    probe(cv, 0.262, 0.705, 0.530)
    # --- the one that leaves
    tr = KP.tube([(0.800, 0.400), (0.640, 0.390), (0.500, 0.330)], [0.010, 0.020, 0.040])
    cv.add('#58c4ff', blur(tr, 0.012) * 0.55)
    probe(cv, 0.395, 0.235, 0.330, 24, legs=False, fire=True)
    return fin(cv, 'steel')


# =================================================================================================== 15  lunar goods
@reg
def fb9_lunar_goods_terminal():
    """a turbine blade grown as one crystal stands in its open crate; the freighter's legs behind"""
    cv = Canvas(7151)
    cv.fill(lg((0, 0), (0, 0.80), (0, '#7088a4'), (0.5, '#a8bccc'), (1, '#e4ecee')))
    n = noise(cv.rng, 4, 3)
    cv.over('#f4f8fa', np.clip((n - 0.5) * 2.2, 0, 1) * band(-0.1, 0.78) * 0.5)
    cv.over(lg((0, 0.76), (0, 1.0), (0, '#a0aab0'), (1, '#4c5660')), band(0.765, 1.1))
    for k in range(-4, 5):
        cv.mul(line([(0.5 + k * 0.10, 0.765), (0.5 + k * 0.34, 1.05)], 0.006) * band(0.765, 1.1), 0.25)
    # --- the freighter
    hull = KP.curve_m([(-0.2, -0.2), (-0.2, 0.125), (0.06, 0.205), (0.28, 0.232), (0.50, 0.238), (0.72, 0.232), (0.94, 0.205), (1.2, 0.125), (1.2, -0.2)], 6)
    for g in (-1, 1):
        x = lambda u: 0.5 + g * u
        cv.shape(union(line([(x(0.235), 0.20), (x(0.370), 0.560)], 0.020), line([(x(0.420), 0.17), (x(0.375), 0.560)], 0.018)), '#5c6a7a', bevel=0.008, gloss=0.5, shadow=0.25)
        cv.shape(KP.tube([(x(0.330), 0.17), (x(0.372), 0.560)], [0.066, 0.056]), '#8494a6', bevel=0.020, gloss=0.6, shadow=0.35)
        cv.shape(KP.tube([(x(0.370), 0.540), (x(0.384), 0.750)], [0.034, 0.034]), '#eef4f8', bevel=0.012, gloss=0.9, shadow=0.3)
        gshadow(cv, x(0.385), 0.790, 0.095, 0.016, 0.5)
        cv.shape(poly([(x(0.384) - 0.040, 0.742), (x(0.384) + 0.040, 0.742), (x(0.384) + 0.088, 0.790), (x(0.384) - 0.088, 0.790)]), '#5c6a7a', bevel=0.012, gloss=0.5, shadow=0.35)
    cv.shape(hull, lg((0, 0.0), (0, 0.24), (0, '#5a6c82'), (1, '#36424f')), bevel=0.040, gloss=0.5, shadow=0.4)
    cv.over('#ffc21a', hull * band(0.120, 0.146) * 0.9)
    for u in (0.20, 0.80):
        cv.glow(ell(u, 0.185, 0.016), '#ffe6a8', 0.025, 1.0)
        cv.over('#fff6dc', ell(u, 0.185, 0.013))
    # --- crate, back and padding
    cv.shape(poly([(0.205, 0.700), (0.265, 0.632), (0.735, 0.632), (0.795, 0.700)]), '#2a3442', bevel=0.010, gloss=0, shadow=0.4)
    cv.shape(poly([(0.235, 0.705), (0.285, 0.655), (0.715, 0.655), (0.765, 0.705)]), '#5a6a80', bevel=0.014, gloss=0.1, shadow=0)
    # --- the blade
    halo(cv, 0.50, 0.38, 0.34, '#e8f4ff', 0.5, 1.6)
    bz = lambda p, n=24: [tuple(float(sum(c * q[i] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p))) for i in (0, 1)) for t in np.linspace(0, 1, n)]
    le = bz([(0.365, 0.612), (0.300, 0.440), (0.335, 0.240), (0.480, 0.092)])
    te = bz([(0.722, 0.078), (0.610, 0.230), (0.600, 0.430), (0.665, 0.612)])
    bl = poly(le + te)
    lx = np.interp(YN, [q[1] for q in le[::-1]], [q[0] for q in le[::-1]])
    rx_ = np.interp(YN, [q[1] for q in te], [q[0] for q in te])
    t = np.clip((XN - lx) / (rx_ - lx), 0, 1)
    t = np.clip(t + 0.10 * np.sin((YN - 0.10) * 7.5) * np.sin(t * math.pi), 0, 1)
    col = _stops(t, [(0, '#8fb8dc'), (0.10, '#ffffff'), (0.22, '#7cc0ee'), (0.40, '#24509c'), (0.52, '#4a3aa8'), (0.66, '#b078ec'), (0.80, '#ffd0ee'), (0.92, '#fff8e0'), (1, '#7a90b4')])
    cv.shape(bl, col, bevel=0.010, gloss=0.5, shadow=0.45, outline=0.85)
    for k in range(9):                                                       # cooling holes along the leading edge
        yy = 0.170 + k * 0.047
        cv.over('#142446', ell(float(np.interp(yy, [q[1] for q in le[::-1]], [q[0] for q in le[::-1]])) + 0.026, yy, 0.0085) * bl)
    for y0, d in ((0.23, 0.045), (0.40, 0.045), (0.54, 0.045)):
        cv.add('#ffffff', line([(0.30, y0 + d), (0.72, y0 - d)], 0.008) * bl * 0.40)
    st = lg((0.34, 0), (0.70, 0), (0, '#7c94ac'), (0.3, '#f4faff'), (1, '#5a6e86'))
    root = [(0.405, 0.630), (0.632, 0.630), (0.632, 0.650), (0.600, 0.658), (0.612, 0.676), (0.584, 0.684), (0.590, 0.720), (0.447, 0.720), (0.453, 0.684), (0.425, 0.676), (0.437, 0.658), (0.405, 0.650)]
    cv.shape(poly(root), st, bevel=0.008, gloss=0.6, shadow=0.4, outline=0.8)
    cv.shape(poly([(0.328, 0.606), (0.690, 0.606), (0.712, 0.636), (0.312, 0.636)]), st, bevel=0.010, gloss=0.8, shadow=0.35, outline=0.75)
    # --- crate, front
    fr = poly([(0.175, 0.695), (0.825, 0.695), (0.810, 0.915), (0.190, 0.915)])
    gshadow(cv, 0.52, 0.922, 0.36, 0.020, 0.6)
    cv.shape(fr, lg((0, 0.69), (0, 0.92), (0, '#e8a848'), (1, '#a8682a')), bevel=0.014, gloss=0.2, shadow=0.4)
    for y in (0.768, 0.842):
        cv.mul(line([(0.18, y), (0.82, y)], 0.008), 0.5)
        cv.add('#ffe0a0', line([(0.18, y + 0.008), (0.82, y + 0.008)], 0.004) * 0.3)
    for x0 in (0.176, 0.752):
        cv.shape(poly([(x0, 0.688), (x0 + 0.072, 0.688), (x0 + 0.070, 0.920), (x0 + 0.006, 0.920)]), '#c07c34', bevel=0.012, gloss=0.2, shadow=0.25)
        for y in (0.720, 0.888):
            bolt(cv, x0 + 0.036, y, 0.012, '#e8edf0')
    cv.shape(ell(0.5, 0.805, 0.092), '#1c3054', bevel=0.010, gloss=0.4, shadow=0.2)
    cv.shape(sub(ell(0.492, 0.805, 0.070), ell(0.528, 0.790, 0.062)), '#fff2b8', bevel=0.012, gloss=0.5, shadow=0.15)
    for x, y, q in ((0.425, 0.205, 0.050), (0.655, 0.130, 0.040)):
        cv.over('#ffffff', star(x, y, q, 4, 0.14, soft=1.0))
        cv.glow(ell(x, y, 0.010), '#e8f6ff', 0.018, 1.0)
    return fin(cv, 'steel')


# =================================================================================================== 16  colonist campus
def suit_person(cv, x, base, s, skin, hairc, kind, side, col='#ff8a1e', mood=1, look=0.0, part=1):
    """a trainee in an orange suit, helmet under the arm on the picture side `side`"""
    gshadow(cv, x + 0.02, base + 0.004, 0.20 * s, 0.028 * s, 0.55)
    legs_f(cv, x, base, s, darken(col, 0.06), '#3c4654')
    q = lambda u, v: (x + u * s, base - v * s)
    t = torso_f(x, base, s, 0.172, 0.135, 0.140)
    g = -side
    arm_f(cv, [q(g * 0.150, 0.700), q(g * 0.225, 0.570), q(g * 0.205, 0.440)], 0.098 * s, col, '#3c4654')
    cv.shape(t, col, bevel=0.055 * s, gloss=0.25, shadow=0.35, outline=0.6, ow=0.009)
    cv.shape(KP.tube([q(-0.140, 0.470), q(0.0, 0.455), q(0.140, 0.470)], [0.034 * s, 0.040 * s, 0.034 * s]), '#3c4654', bevel=0.010, gloss=0.4, shadow=0.15, outline=0.5, ow=0.007)
    cv.over('#fff0c8', union(rrect(*q(-0.115, 0.640), *q(-0.038, 0.610), 0.004), KP.tube([q(-0.02, 0.77), q(-0.015, 0.64), q(-0.010, 0.48)], [0.012 * s] * 3)))
    cv.shape(ell(*q(0.082, 0.632), 0.034 * s), '#2f7fd8', bevel=0.008, gloss=0.5, shadow=0.1, outline=0.5, ow=0.006)                                   # patch on the chest
    cv.over('#ffffff', star(*q(0.082, 0.632), 0.022 * s, 5, 0.45))
    hr = 0.112 * s
    hx, hy = q(0.0, 0.888)
    cv.shape(KP.tube([(hx, hy + hr * 0.6), (hx, hy + hr * 1.35)], [hr * 0.95, hr * 1.0]), darken(skin, 0.18), bevel=hr * 0.4, gloss=0.1, shadow=0, outline=0.4, ow=0.006)
    cv.shape(ell(x, base - 0.768 * s, 0.092 * s, 0.032 * s), '#d4dce4', bevel=0.012, gloss=0.8, shadow=0.25, outline=0.6, ow=0.008)
    cv.over(darken(skin, 0.22), ell(x, base - 0.775 * s, 0.056 * s, 0.018 * s))
    head_f(cv, hx, hy, hr, skin, hairc, kind, mood, look, part)
    helmet(cv, x + side * 0.215 * s, base - 0.545 * s, 0.112 * s, d=side)
    arm_f(cv, [q(side * 0.152, 0.700), q(side * 0.300, 0.610), q(side * 0.262, 0.470), q(side * 0.175, 0.452)], 0.092 * s, col, '#3c4654')


@reg
def fb9_colonist_training_campus():
    """two trainees with their helmets before the mock airlock; the brick school stands behind"""
    cv = Canvas(7152)
    K.sky(cv, 'day', None, horizon=0.66, clouds=0.55)
    cv.over(lg((0, 0.64), (0, 1.0), (0, '#a8d860'), (0.4, '#5fae3c'), (1, '#2f7a2c')), band(0.64, 1.1))
    # --- brick school with white windows and a bell gable
    K.tree(cv, 0.085, 0.700, 0.36)
    K.tree(cv, 0.215, 0.680, 0.24)
    br = '#d05c36'
    cv.shape(rect(0.290, 0.420, 0.700, 0.690), br, bevel=0.012, gloss=0.1, shadow=0.3)
    cv.shape(poly([(0.265, 0.427), (0.320, 0.330), (0.660, 0.330), (0.720, 0.427)]), '#54424c', bevel=0.014, gloss=0.2, shadow=0.25)
    cv.shape(union(rect(0.402, 0.235, 0.546, 0.690), poly([(0.384, 0.242), (0.474, 0.118), (0.564, 0.242)])), lighten(br, 0.08), bevel=0.014, gloss=0.1, shadow=0.35)
    cv.over('#54424c', union(line([(0.380, 0.250), (0.474, 0.120)], 0.020), line([(0.568, 0.250), (0.474, 0.120)], 0.020)))
    for j in range(12):                                                      # courses of brick
        y = 0.330 + j * 0.030
        cv.mul(rect(0.402, y, 0.546, y + 0.005), 0.22)
    cv.shape(ell(0.474, 0.262, 0.044), '#fff6e0', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.8)
    cv.over('#2a2420', union(line([(0.474, 0.262), (0.474, 0.232)], 0.010), line([(0.474, 0.262), (0.496, 0.262)], 0.010)))
    for x, y in ((0.449, 0.350), (0.449, 0.480), (0.449, 0.600)):
        cv.shape(rect(x, y, x + 0.050, y + 0.085), '#fff8ea', bevel=0.004, gloss=0.1, shadow=0.1, outline=0.4)
        cv.over('#4a86b8', rect(x + 0.008, y + 0.008, x + 0.042, y + 0.077))
    # --- the mock airlock
    cv.shape(KP.curve_m([(0.560, 0.725), (0.555, 0.50), (0.585, 0.325), (0.70, 0.250), (0.86, 0.240), (1.10, 0.27), (1.15, 0.50), (1.12, 0.725)], 6), lg((0.56, 0.24), (0.9, 0.74), (0, '#ffffff'), (0.6, '#d4dce6'), (1, '#8a98a8')), bevel=0.050,
             gloss=0.5, shadow=0.4)
    cx, cy = 0.800, 0.490
    cv.shape(ell(cx, cy, 0.190), '#ffc21a', bevel=0.012, gloss=0.4, shadow=0.25)
    ang = np.arctan2(YN - cy, XN - cx) / (2 * math.pi) * 18
    cv.over('#22242c', ell(cx, cy, 0.185) * ((ang - np.floor(ang)) > 0.5).astype(np.float32) * 0.95)
    cv.shape(ell(cx, cy, 0.152), '#9aa8b8', bevel=0.022, gloss=0.6, shadow=0.2)
    cv.shape(ell(cx, cy, 0.118), '#5c6c80', bevel=0.012, depth=-0.7, gloss=0.3, shadow=0)
    cv.over(vgrad('#c89a6a', '#d4603a', cy - 0.07, cy + 0.07), rrect(cx - 0.060, cy - 0.060, cx + 0.060, cy + 0.030, 0.03))
    cv.glow(ell(0.605, 0.385, 0.018), '#4aff7a', 0.02, 1.0)
    cv.shape(ell(0.605, 0.385, 0.018), '#7affa0', bevel=0.007, gloss=0.8, shadow=0.1)
    suit_person(cv, 0.305, 0.925, 0.760, '#8a5836', '#1c1210', 'curly', -1, mood=1, look=0.35)
    suit_person(cv, 0.640, 0.940, 0.780, '#f4caa8', '#7a2c12', 'bun', 1, mood=2, look=-0.35, part=-1)
    return fin(cv, 'steel')


# =================================================================================================== 17  orbital tourism
def flower(cv, x, y, r, col, eye='#ffd23a'):
    cv.over(col, union(*[ell(x + r * 0.58 * math.cos(a), y + r * 0.58 * math.sin(a), r * 0.46) for a in np.arange(5) * 2 * math.pi / 5 - math.pi / 2]))
    cv.over(eye, ell(x, y, r * 0.30))


@reg
def fb9_tourism_gateway():
    """sun hat, loud shirt, suitcase, space helmet: off to the Moon for a week"""
    cv = Canvas(7153)
    cv.fill(lg((0, 0), (0, 0.74), (0, '#0f8f9c'), (0.35, '#54c4b8'), (0.62, '#ffd0a0'), (0.82, '#ff9474'), (1, '#ff7a6a')))
    halo(cv, 0.80, 0.66, 0.40, '#fff0b0', 0.7)
    cv.over('#fff4d0', ell(0.845, 0.655, 0.062))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffe0c8', np.clip((n - 0.55) * 3.0, 0, 1) * band(0.05, 0.62) * np.clip((YN - 0.02) / 0.3, 0, 1) * 0.55)
    cv.over(lg((0, 0.71), (0, 1.0), (0, '#f0a08a'), (0.25, '#a87a8a'), (1, '#4a4460')), band(0.715, 1.1))
    # --- the white spaceplane on the apron
    f = T(0.690, 0.535, 7)
    gshadow(cv, 0.74, 0.765, 0.32, 0.022, 0.45)
    for u, v in ((-0.10, 0.075), (0.21, 0.050)):
        a, b = f(u, v), f(u, v)
        cv.shape(line([a, (a[0], 0.735)], 0.014), '#6a7484', bevel=0.005, shadow=0.1)
        cv.shape(ell(a[0], 0.742, 0.026), '#22242c', bevel=0.010, gloss=0.4, shadow=0.2)
    cv.shape(CU(f, [(-0.28, -0.060), (-0.30, -0.300), (-0.215, -0.300), (-0.090, -0.070)], 4), '#ff6a5a', bevel=0.012, gloss=0.5, shadow=0.2)
    fu = CU(f, [(-0.36, -0.045), (-0.28, -0.078), (0.05, -0.085), (0.22, -0.070), (0.32, -0.018), (0.355, 0.020), (0.29, 0.050), (0.10, 0.075), (-0.28, 0.070), (-0.36, 0.040)], 6)
    cv.shape(fu, lg(f(0, -0.09), f(0, 0.08), (0, '#ffffff'), (0.55, '#f0f2f6'), (1, '#a8a4bc')), bevel=0.030, gloss=0.7, shadow=0.3)
    cv.over('#22a4a8', fu * PO(f, [(-0.40, 0.016), (0.40, 0.022), (0.40, 0.042), (-0.40, 0.042)]))
    cv.shape(CU(f, [(0.195, -0.062), (0.265, -0.044), (0.305, -0.010), (0.205, -0.014)], 4), '#1c2c44', bevel=0.007, gloss=0.8, shadow=0, outline=0.6)
    for u in np.arange(-0.06, 0.17, 0.050):
        cv.over('#24385a', EL(f, float(u), -0.028, 0.0145))
    cv.shape(CU(f, [(-0.22, 0.045), (0.06, 0.045), (-0.02, 0.120), (-0.24, 0.165), (-0.30, 0.150)], 4), '#dfe2ea', bevel=0.014, gloss=0.5, shadow=0.35)
    # --- the traveller
    x, base, s = 0.375, 0.945, 0.820
    q = lambda u, v: (x + u * s, base - v * s)
    skin, sh = '#eab088', '#e81e78'
    gshadow(cv, x + 0.03, base + 0.004, 0.19, 0.022, 0.6)
    for g in (-1, 1):                                                        # shorts, shins, white socks in sandals
        cv.shape(KP.tube([q(g * 0.070, 0.30), q(g * 0.080, 0.10)], [0.082 * s, 0.062 * s]), skin, bevel=0.022, gloss=0.2, shadow=0.25, outline=0.6, ow=0.009)
        cv.shape(KP.tube([q(g * 0.080, 0.13), q(g * 0.082, 0.04)], [0.070 * s, 0.072 * s]), '#fbfaf4', bevel=0.018, gloss=0.2, shadow=0.1, outline=0.5, ow=0.007)
        cv.shape(rrect(*q(g * 0.090 - 0.058, 0.040), *q(g * 0.090 + 0.058, -0.004), 0.016), '#8a5a30', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6, ow=0.008)
        cv.shape(KP.tube([q(g * 0.066, 0.44), q(g * 0.085, 0.25)], [0.150 * s, 0.138 * s]), '#d8c088', bevel=0.030, gloss=0.2, shadow=0.3, outline=0.6, ow=0.009)
    # arm with the suitcase (left in the picture)
    cx0, cy0 = q(-0.262, 0.225)
    cv.shape(arc(cx0, cy0 - 0.092, 0.040, 0.040, 180, 360, 0.018), '#5a3418', bevel=0.006, gloss=0.5, shadow=0.15)
    case = rrect(cx0 - 0.108, cy0 - 0.090, cx0 + 0.108, cy0 + 0.095, 0.022)
    cv.shape(case, '#22a0a8', bevel=0.020, gloss=0.5, shadow=0.45)
    for d in (-0.066, 0.066):
        cv.shape(rect(cx0 + d - 0.012, cy0 - 0.092, cx0 + d + 0.012, cy0 + 0.097), '#8a5228', bevel=0.006, gloss=0.4, shadow=0.1, outline=0.5)
    cv.shape(ell(cx0, cy0 - 0.030, 0.036), '#ffe28a', bevel=0.006, gloss=0.4, shadow=0.1, outline=0.5)
    cv.over('#d86a3a', sub(ell(cx0 - 0.004, cy0 - 0.030, 0.024), ell(cx0 + 0.010, cy0 - 0.036, 0.021)))
    cv.shape(rot(rrect(cx0 - 0.036, cy0 + 0.028, cx0 + 0.036, cy0 + 0.070, 0.006), 12, cx0, cy0 + 0.05), '#ff7a5a', bevel=0.005, gloss=0.4, shadow=0.1, outline=0.5)
    arm = [q(-0.170, 0.690), q(-0.268, 0.560), q(-0.262, 0.400)]
    cv.shape(KP.tube([arm[0], arm[1], arm[2]], [0.080 * s, 0.072 * s, 0.056 * s]), skin, bevel=0.024, gloss=0.2, shadow=0.3, outline=0.6, ow=0.009)
    cv.shape(ell(arm[2][0], arm[2][1] + 0.012, 0.036, 0.034), skin, bevel=0.014, gloss=0.2, shadow=0.2, outline=0.6, ow=0.008)
    # shirt
    bd = KP.curve_m([q(0.0, 0.775), q(-0.080, 0.768), q(-0.165, 0.735), q(-0.205, 0.660), q(-0.200, 0.560), q(-0.215, 0.470), q(-0.200, 0.385), q(-0.100, 0.362), q(0.0, 0.356), q(0.100, 0.362), q(0.200, 0.385), q(0.215, 0.470),
                     q(0.200, 0.560), q(0.205, 0.660), q(0.165, 0.735), q(0.080, 0.768)], 6)
    fl = [(-0.130, 0.665, 0.040, 0), (0.020, 0.640, 0.038, 1), (0.140, 0.680, 0.036, 0), (-0.065, 0.560, 0.040, 1), (0.095, 0.550, 0.042, 2), (-0.165, 0.485, 0.036, 2), (0.010, 0.470, 0.040, 0), (0.170, 0.460, 0.036, 1), (-0.090, 0.405, 0.034, 0),
          (0.085, 0.400, 0.034, 1), (-0.020, 0.735, 0.026, 2)]
    fc = ('#fff6e8', '#ffd21e', '#2fd8c8')

    def print_on(m, items):
        for u, v, r, k in items:
            a, b = q(u, v)
            cv.over('#1f8a4a', union(KP.tube([(a - r * 1.0 * s, b + 0.010), (a, b)], [0.004, 0.018]), KP.tube([(a + r * 1.0 * s, b - 0.012), (a, b)], [0.004, 0.018])) * m)
        for u, v, r, k in items:
            a, b = q(u, v)
            rr = r * s
            cv.over(fc[k], union(*[ell(a + rr * 0.60 * math.cos(t), b + rr * 0.60 * math.sin(t), rr * 0.50) for t in np.arange(5) * 2 * math.pi / 5 - math.pi / 2 + k]) * m)
            cv.over('#e8501e' if k else '#ffb01e', ell(a, b, rr * 0.32) * m)
    cv.shape(bd, sh, bevel=0.070, gloss=0.25, shadow=0.4, outline=0.6, ow=0.009)
    print_on(bd, fl)
    cv.mul(line([q(0.0, 0.76), q(0.004, 0.36)], 0.007) * bd, 0.45)
    slv = KP.tube([q(-0.150, 0.715), q(-0.232, 0.610)], [0.118 * s, 0.128 * s])
    cv.shape(slv, sh, bevel=0.030, gloss=0.25, shadow=0.3, outline=0.6, ow=0.009)
    print_on(slv, [(-0.200, 0.660, 0.034, 1), (-0.235, 0.600, 0.026, 0)])
    # head: sun glasses, grin, straw hat
    hx, hy, hr = q(0.0, 0.885)[0], q(0.0, 0.885)[1], 0.112 * s
    cv.shape(KP.tube([(hx, hy + hr * 0.6), (hx, hy + hr * 1.40)], [hr * 1.0, hr * 1.1]), darken(skin, 0.18), bevel=hr * 0.4, gloss=0.1, shadow=0, outline=0.4, ow=0.006)
    cv.shape(union(poly([q(-0.075, 0.782), q(0.0, 0.735), q(-0.012, 0.700), q(-0.105, 0.745)]), poly([q(0.075, 0.782), q(0.0, 0.735), q(0.012, 0.700), q(0.105, 0.745)])), lighten(sh, 0.18), bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5, ow=0.007)
    head_f(cv, hx, hy, hr, skin, '#e8e0d4', 'hair', 2)
    gl = union(rrect(hx - hr * 0.72, hy - hr * 0.20, hx - hr * 0.06, hy + hr * 0.26, hr * 0.18), rrect(hx + hr * 0.06, hy - hr * 0.20, hx + hr * 0.72, hy + hr * 0.26, hr * 0.18), rect(hx - hr * 0.95, hy - hr * 0.10, hx + hr * 0.95, hy + hr * 0.02))
    cv.shape(gl, '#16181e', bevel=0.010, gloss=1.0, shadow=0.15, outline=0.6, ow=0.007)
    cv.over('#7fe4e0', union(line([(hx - hr * 0.52, hy + hr * 0.10), (hx - hr * 0.30, hy - hr * 0.08)], 0.009), line([(hx + hr * 0.24, hy + hr * 0.10), (hx + hr * 0.46, hy - hr * 0.08)], 0.009)))
    ht = T(hx, hy - hr * 0.62, -4, hr)
    cv.shape(EL(ht, 0, 0.10, 2.05, 0.42), '#f2d288', bevel=0.018, gloss=0.3, shadow=0.45, outline=0.65, ow=0.009)
    cv.shape(CU(ht, [(-0.98, 0.05), (-0.90, -0.62), (-0.42, -0.90), (0.0, -0.86), (0.42, -0.90), (0.90, -0.62), (0.98, 0.05), (0, 0.22)], 5), '#fbe2a0', bevel=0.030, gloss=0.3, shadow=0.15, outline=0.5, ow=0.007)
    cv.shape(CU(ht, [(-1.00, 0.06), (-0.965, -0.22), (0.0, -0.06), (0.965, -0.22), (1.00, 0.06), (0, 0.24)], 5), '#ff5a4a', bevel=0.010, gloss=0.3, shadow=0, outline=0.4, ow=0.006)
    # helmet under the other arm
    helmet(cv, x + 0.262 * s, base - 0.500 * s, 0.108, d=1)
    slv = KP.tube([q(0.150, 0.715), q(0.262, 0.655)], [0.118 * s, 0.128 * s])
    cv.shape(KP.tube([q(0.250, 0.665), q(0.385, 0.560), q(0.330, 0.400), q(0.235, 0.372)], [0.078 * s, 0.068 * s, 0.060 * s, 0.052 * s]), skin, bevel=0.024, gloss=0.2, shadow=0.35, outline=0.6, ow=0.009)
    cv.shape(KP.tube([q(0.250, 0.372), q(0.205, 0.378)], [0.056 * s, 0.070 * s]), skin, bevel=0.016, gloss=0.2, shadow=0.25, outline=0.6, ow=0.008)
    cv.shape(slv, sh, bevel=0.030, gloss=0.25, shadow=0.3, outline=0.6, ow=0.009)
    print_on(slv, [(0.205, 0.690, 0.034, 0), (0.262, 0.640, 0.028, 1)])
    return fin(cv, 'steel')


# =================================================================================================== 18  ore bourse
def faceted(cv, pts, inner, cols, light=(-0.55, -0.70, 0.55)):
    """a lump with flat facets: pts = outline, inner = [(x, y, height)]; cols = (dark, middle, bright)"""
    from scipy.spatial import Delaunay
    P_ = np.array([(x, y, 0.0) for x, y in pts] + list(inner), np.float64)
    tri = Delaunay(P_[:, :2]).simplices
    out = poly(pts)
    cv.shape(out, cols[1], bevel=0.004, gloss=0, shadow=0.55, outline=0.8, ow=0.012)
    L = np.array(light) / np.linalg.norm(light)
    for t in tri:
        a, b, c = P_[t]
        n = np.cross(b - a, c - a)
        if n[2] < 0:
            n = -n
        n = n / (np.linalg.norm(n) + 1e-9)
        k = float(np.clip(n @ L * 0.62 + 0.42 + cv.rng.normal(0, 0.09), 0, 1))
        col = mix(cols[0], cols[1], k * 2) if k < 0.5 else mix(cols[1], cols[2], k * 2 - 1)
        m = poly([tuple(a[:2]), tuple(b[:2]), tuple(c[:2])]) * out
        cv.over(col, m)
        cv.add('#ffffff', line([tuple(a[:2]), tuple(b[:2])], 0.004) * out * 0.22)
    return out


@reg
def fb9_ore_bourse():
    """a glittering nugget on velvet before the board of rising and falling prices"""
    cv = Canvas(7154)
    cv.fill(rg(0.5, 0.42, 0.85, (0, '#1f6a46'), (0.5, '#0f3a28'), (1, '#051510')))
    # --- the board
    cv.shape(rrect(0.060, 0.075, 0.940, 0.640, 0.020), '#b98a34', bevel=0.018, gloss=0.7, shadow=0.4)
    cv.shape(rrect(0.088, 0.103, 0.912, 0.612, 0.010), lg((0, 0.10), (0, 0.61), (0, '#0a2018'), (1, '#04100c')), bevel=0.012, depth=-0.6, gloss=0, shadow=0, outline=0.6)
    for y in (0.200, 0.300, 0.400, 0.500):
        cv.over('#2f7a58', line([(0.095, y), (0.905, y)], 0.004) * 0.55)
    bars = [(0.470, 0.560, 0), (0.400, 0.520, 1), (0.330, 0.450, 1), (0.360, 0.480, 0), (0.270, 0.420, 1), (0.300, 0.430, 0), (0.210, 0.370, 1), (0.235, 0.340, 0), (0.140, 0.290, 1)]
    top = []
    for k, (a, b, up) in enumerate(bars):
        x = 0.140 + k * 0.090
        c = '#36f08a' if up else '#ff4634'
        m = union(rect(x - 0.026, a, x + 0.026, b), line([(x, a - 0.030), (x, b + 0.030)], 0.009))
        cv.glow(m, c, 0.014, 0.55)
        cv.shape(rect(x - 0.026, a, x + 0.026, b), c, bevel=0.008, gloss=0.6, shadow=0, outline=0.4, ow=0.006)
        cv.over(c, line([(x, a - 0.030), (x, a)], 0.009) + line([(x, b), (x, b + 0.030)], 0.009))
        top.append((x, a - 0.045))
    # --- plinth with the velvet cushion
    halo(cv, 0.5, 0.60, 0.42, '#ffe9a8', 0.45)
    cv.shape(poly([(0.330, 0.800), (0.670, 0.800), (0.700, 1.05), (0.300, 1.05)]), hgrad('#f4e2b8', '#8a6c3c', 0.32, 0.68), bevel=0.022, gloss=0.3, shadow=0.5)
    for u in (0.385, 0.440, 0.500, 0.560, 0.615):
        cv.mul(line([(u, 0.850), (0.5 + (u - 0.5) * 1.10, 1.02)], 0.012), 0.28)
    cv.shape(rrect(0.270, 0.785, 0.730, 0.840, 0.012), '#ffe0a0', bevel=0.016, gloss=0.6, shadow=0.45)
    cu = KP.curve_m([(0.235, 0.775), (0.215, 0.745), (0.300, 0.715), (0.40, 0.700), (0.50, 0.716), (0.60, 0.700), (0.70, 0.715), (0.785, 0.745), (0.765, 0.775), (0.785, 0.808), (0.690, 0.812), (0.50, 0.820), (0.310, 0.812), (0.215, 0.808)], 6)
    cv.shape(cu, lg((0, 0.69), (0, 0.82), (0, '#e0405c'), (0.5, '#a01836'), (1, '#5a0a20')), bevel=0.030, gloss=0.35, shadow=0.45)
    for a, b in (((0.40, 0.735), (0.300, 0.775)), ((0.60, 0.735), (0.700, 0.775)), ((0.5, 0.75), (0.5, 0.80))):
        cv.mul(blur(line([a, b], 0.012), 0.005) * cu, 0.4)
    for g in (-1, 1):                                                        # tassels
        x = 0.5 + g * 0.283
        cv.shape(ell(x, 0.778, 0.016), '#ffd04a', bevel=0.007, gloss=0.7, shadow=0.2)
        cv.shape(poly([(x - 0.012, 0.790), (x + 0.012, 0.790), (x + 0.022, 0.862), (x - 0.022, 0.862)]), '#f0b52e', bevel=0.008, gloss=0.5, shadow=0.3)
        cv.mul(line([(x, 0.80), (x, 0.86)], 0.005), 0.4)
    # --- the nugget
    out = [(0.300, 0.655), (0.320, 0.560), (0.372, 0.500), (0.425, 0.428), (0.505, 0.408), (0.560, 0.450), (0.640, 0.465), (0.700, 0.555), (0.712, 0.645), (0.655, 0.725), (0.560, 0.748), (0.450, 0.752), (0.345, 0.725)]
    inn = [(0.400, 0.560, 0.090), (0.485, 0.500, 0.110), (0.580, 0.545, 0.105), (0.460, 0.640, 0.150), (0.555, 0.655, 0.135), (0.640, 0.625, 0.080), (0.390, 0.665, 0.095)]
    m = faceted(cv, out, inn, ('#6a3408', '#f0a41e', '#fff6bc'))
    for (x, y, s, a, c) in ((0.405, 0.448, 0.070, 18, '#7ff4ff'), (0.655, 0.500, 0.060, -24, '#7ff4ff'), (0.610, 0.440, 0.045, -6, '#d8b0ff')):                       # crystals that grow out of it
        f = T(x, y, a, s)
        cr = PO(f, [(-0.34, 0.75), (-0.36, -0.40), (0.0, -1.0), (0.36, -0.40), (0.34, 0.75)])
        cv.shape(cr, c, bevel=0.012, gloss=0.8, shadow=0.25, outline=0.7, ow=0.009)
        cv.over('#ffffff', PO(f, [(-0.34, 0.7), (-0.36, -0.40), (0.0, -1.0), (-0.06, -0.30), (-0.06, 0.7)]) * 0.45)
    for x, y, q in ((0.470, 0.520, 0.070), (0.600, 0.600, 0.045), (0.375, 0.610, 0.040), (0.405, 0.390, 0.035)):
        cv.glow(ell(x, y, 0.012), '#fff2c0', 0.020, 1.0)
        cv.over('#ffffff', star(x, y, q, 4, 0.13, soft=1.0))
    return fin(cv, 'steel')


# =================================================================================================== 19  customs house
@reg
def fb9_freight_customs_house():
    """bang: one more pod has cleared customs"""
    cv = Canvas(7155)
    cv.fill(rg(0.30, 0.25, 1.0, (0, '#ffdf9a'), (0.45, '#d08a44'), (1, '#5a2e18')))
    for x in np.arange(-0.02, 1.05, 0.155):                                  # wooden panels
        cv.mul(rect(x, 0, x + 0.012, 0.75), 0.30)
        cv.add('#fff0c8', rect(x + 0.012, 0, x + 0.018, 0.75) * 0.15)
    # --- the barrier
    cv.shape(rrect(0.070, 0.300, 0.150, 0.80, 0.012), '#5a6470', bevel=0.018, gloss=0.5, shadow=0.4)
    f = T(0.110, 0.350, 6)
    pole = PO(f, [(-0.08, -0.034), (1.10, -0.026), (1.10, 0.026), (-0.08, 0.034)])
    t = (XN - 0.110 + (YN - 0.35) * 0.5) / 0.170
    st = ((t - np.floor(t)) > 0.5).astype(np.float32)[..., None]
    cv.shape(pole, (C('#ffffff') * (1 - st) + C('#e0281e') * st).astype(np.float32), bevel=0.016, gloss=0.5, shadow=0.4)
    cv.shape(ell(0.110, 0.350, 0.030), '#ffc21a', bevel=0.012, gloss=0.7, shadow=0.2)
    # --- counter
    cv.shape(rect(-0.1, 0.795, 1.1, 1.1), lg((0, 0.79), (0, 1.0), (0, '#a8683a'), (0.15, '#7a4424'), (1, '#3a1e10')), bevel=0.012, gloss=0.4, shadow=0.4)
    gshadow(cv, 0.45, 0.855, 0.36, 0.030, 0.65)
    # --- the pod: a stubby capsule on skids
    for x in (0.230, 0.670):
        cv.shape(poly([(x - 0.060, 0.760), (x + 0.060, 0.760), (x + 0.085, 0.862), (x - 0.085, 0.862)]), '#4a5460', bevel=0.014, gloss=0.5, shadow=0.35)
    pod = KP.curve_m([(0.085, 0.665), (0.095, 0.560), (0.150, 0.510), (0.300, 0.498), (0.600, 0.498), (0.750, 0.510), (0.805, 0.560), (0.815, 0.665), (0.805, 0.770), (0.750, 0.822), (0.450, 0.832), (0.150, 0.822), (0.095, 0.770)], 6)
    cv.shape(pod, lg((0, 0.50), (0, 0.83), (0, '#ffffff'), (0.35, '#e8eef4'), (0.8, '#98a8b8'), (1, '#64748a')), bevel=0.050, gloss=0.7, shadow=0.4)
    for x in (0.205, 0.690):
        cv.shape(rrect(x - 0.020, 0.492, x + 0.020, 0.836, 0.010), '#2f6fc0', bevel=0.012, gloss=0.6, shadow=0.15, outline=0.6)
    cv.shape(ell(0.750, 0.665, 0.032), '#22364e', bevel=0.012, gloss=0.8, shadow=0, outline=0.6)
    cv.shape(ell(0.145, 0.665, 0.026, 0.040), '#22364e', bevel=0.012, gloss=0.8, shadow=0, outline=0.6)
    # --- the red seal mark
    sx, sy = 0.365, 0.672
    red = '#d8201c'
    mk = union(rot(ring(sx, sy, 0.108, 0.098, 0.020), 10, sx, sy), ring(sx, sy, 0.076, 0.069, 0.010), rot(star(sx, sy, 0.055, 5, 0.45), 10, sx, sy))
    n = noise(cv.rng, 40, 2)
    cv.over(red, mk * np.clip(1.5 - np.clip(n - 0.60, 0, 1) * 6, 0, 1))
    # --- the stamp
    x = 0.590
    base = KP.curve_m([(x - 0.135, 0.492), (x - 0.135, 0.430), (x - 0.100, 0.405), (x - 0.040, 0.392), (x + 0.040, 0.392), (x + 0.100, 0.405), (x + 0.135, 0.430), (x + 0.135, 0.492)], 4)
    cv.shape(rect(x - 0.128, 0.478, x + 0.128, 0.508), '#b01814', bevel=0.007, gloss=0.4, shadow=0.45)
    cv.shape(base, lg((x - 0.13, 0), (x + 0.13, 0), (0, '#d8904a'), (0.3, '#f0b868'), (1, '#7a3e18')), bevel=0.022, gloss=0.6, shadow=0.3)
    cv.over('#ffd890', line([(x - 0.115, 0.442), (x + 0.115, 0.442)], 0.008) * 0.6)
    neck = KP.curve_m([(x - 0.048, 0.400), (x - 0.032, 0.350), (x - 0.040, 0.290), (x + 0.040, 0.290), (x + 0.032, 0.350), (x + 0.048, 0.400)], 5)
    cv.shape(neck, hgrad('#f0b868', '#7a3e18', x - 0.05, x + 0.05), bevel=0.018, gloss=0.6, shadow=0.3)
    cv.shape(ell(x, 0.135, 0.062, 0.050), hgrad('#f8c878', '#8a4a1e', x - 0.06, x + 0.06), bevel=0.030, gloss=0.8, shadow=0.2)
    # --- the hand: a fist round the handle
    skin = '#e8ac82'
    arm = KP.tube([(1.08, -0.02), (0.895, 0.110), (0.760, 0.200)], [0.220, 0.190, 0.150])
    cv.shape(KP.tube([(0.800, 0.180), (0.690, 0.235)], [0.112, 0.150]), skin, bevel=0.035, gloss=0.2, shadow=0.35)
    cv.shape(arm, '#22406e', bevel=0.045, gloss=0.25, shadow=0.45)
    for t_ in (0.40, 0.62):
        a = (0.895 + (0.760 - 0.895) * t_, 0.110 + (0.200 - 0.110) * t_)
        nx, ny = 0.555, 0.832
        w = 0.190 - 0.040 * t_
        cv.over('#ffd04a', line([(a[0] - nx * w * 0.47, a[1] - ny * w * 0.47), (a[0] + nx * w * 0.47, a[1] + ny * w * 0.47)], 0.016, round_caps=False) * arm)
    pm = KP.curve_m([(0.705, 0.165), (0.735, 0.225), (0.715, 0.300), (0.650, 0.330), (0.580, 0.320), (0.560, 0.240), (0.590, 0.170), (0.650, 0.140)], 6)
    cv.shape(pm, skin, bevel=0.035, gloss=0.2, shadow=0.25)
    for k, (y, x0_, x1_, w) in enumerate(((0.185, 0.660, 0.522, 0.056), (0.232, 0.668, 0.506, 0.058), (0.279, 0.662, 0.514, 0.055), (0.321, 0.645, 0.532, 0.048))):
        cv.shape(KP.tube([(x0_, y - 0.004), (0.5 * (x0_ + x1_), y - 0.012), (x1_, y + 0.004)], [w, w * 1.04, w * 0.90]), lighten(skin, 0.05), bevel=0.018, gloss=0.3, shadow=0.25, outline=0.65, ow=0.010)
    cv.shape(KP.tube([(0.690, 0.175), (0.620, 0.122), (0.555, 0.128)], [0.066, 0.058, 0.046]), lighten(skin, 0.08), bevel=0.020, gloss=0.3, shadow=0.3, outline=0.65, ow=0.010)
    cv.over('#fbe0d0', rot(ell(0.548, 0.122, 0.015, 0.010), 10, 0.548, 0.122) * 0.9)
    # --- the blow
    for a, r0, r1 in ((200, 0.17, 0.235), (222, 0.17, 0.250), (-20, 0.17, 0.235), (-42, 0.17, 0.250), (180, 0.175, 0.225), (0, 0.175, 0.225)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv.over('#fffbe8', KP.tube([(x + r0 * c, 0.488 + r0 * s * 0.8), (x + r1 * c, 0.488 + r1 * s * 0.8)], [0.012, 0.020]))
    return fin(cv, 'steel')


# =================================================================================================== 20  deep space mission control
@reg
def fb9_deep_space_mission_control():
    """two hours until the answer from Saturn: feet up, a mug of tea"""
    cv = Canvas(7156)
    cv.fill(rg(0.62, 0.30, 0.95, (0, '#3a7ab4'), (0.45, '#1c4672'), (1, '#08182c')))
    for x in np.arange(-0.03, 1.1, 0.175):
        cv.mul(rect(x, 0, x + 0.008, 0.8), 0.25)
    # --- the big screen
    scr = rrect(0.360, 0.095, 0.935, 0.500, 0.014)
    cv.shape(rrect(0.335, 0.070, 0.960, 0.525, 0.022), '#8fa4b8', bevel=0.014, gloss=0.6, shadow=0.45)

    def view():
        cv.over(rg(0.65, 0.29, 0.42, (0, '#14306a'), (1, '#050a20')), scr)
        K.stars(cv, 70, region=lambda x, y: 0.36 < x < 0.93 and 0.1 < y < 0.5)
        K.planet(cv, 0.650, 0.285, 0.112, 'saturn', tilt=-16)
    layer(cv, view, scr)
    cv.glow(scr, '#3a8ae0', 0.05, 0.22)
    cv.add('#ffffff', poly([(0.40, 0.095), (0.47, 0.095), (0.40, 0.50), (0.36, 0.50), (0.36, 0.33)]) * scr * 0.08)
    sig = [(0.380 + 0.018 * k, 0.463 - (0.028 if k % 7 == 3 else 0.0) + 0.006 * math.sin(k * 2.1)) for k in range(31)]
    cv.over('#5affb0', line(sig, 0.007) * scr * 0.9)
    # --- wall clock
    cv.shape(ell(0.190, 0.190, 0.100), '#dfe8f0', bevel=0.020, gloss=0.8, shadow=0.4)
    cv.shape(ell(0.190, 0.190, 0.080), '#fffaf0', bevel=0.010, depth=-0.5, gloss=0.1, shadow=0, outline=0.5)
    for k in range(12):
        a = math.radians(k * 30)
        cv.over('#24344a', line([(0.190 + 0.060 * math.cos(a), 0.190 + 0.060 * math.sin(a)), (0.190 + 0.072 * math.cos(a), 0.190 + 0.072 * math.sin(a))], 0.009 if k % 3 == 0 else 0.005))
    cv.over('#16202e', union(KP.tube([(0.190, 0.190), (0.190, 0.134)], [0.012, 0.009]), KP.tube([(0.190, 0.190), (0.228, 0.212)], [0.015, 0.011])))
    cv.over('#e0402a', ell(0.190, 0.190, 0.012))
    cv.over(lg((0, 0.78), (0, 1.0), (0, '#24507a'), (1, '#081424')), band(0.785, 1.1))
    # --- desk
    cv.shape(poly([(0.565, 0.655), (1.1, 0.655), (1.1, 1.1), (0.640, 1.1)]), lg((0, 0.65), (0, 1.0), (0, '#3f5c7c'), (1, '#142438')), bevel=0.014, gloss=0.3, shadow=0.45)
    for x, c in ((0.720, '#ffb42e'), (0.775, '#5affb0'), (0.830, '#ff6a4a')):
        cv.glow(rect(x - 0.018, 0.735, x + 0.018, 0.765), c, 0.010, 0.6)
        cv.over(c, rrect(x - 0.018, 0.735, x + 0.018, 0.765, 0.005))
    cv.shape(rrect(0.535, 0.632, 1.1, 0.672, 0.010), '#d8e2ec', bevel=0.012, gloss=0.6, shadow=0.45)
    # --- chair
    ch = '#1c2430'
    for a in (0.205, 0.330, 0.455):
        cv.shape(KP.tube([(0.330, 0.860), (a, 0.915)], [0.026, 0.020]), '#8a98a8', bevel=0.008, gloss=0.6, shadow=0.2)
        cv.shape(ell(a, 0.925, 0.018), '#10141a', bevel=0.006, gloss=0.4, shadow=0.2)
    cv.shape(rect(0.316, 0.780, 0.344, 0.870), '#8a98a8', bevel=0.009, gloss=0.7, shadow=0.2)
    cv.shape(KP.tube([(0.130, 0.475), (0.180, 0.655), (0.262, 0.775)], [0.055, 0.075, 0.070]), ch, bevel=0.026, gloss=0.4, shadow=0.4)
    cv.shape(KP.tube([(0.250, 0.782), (0.445, 0.765)], [0.070, 0.062]), ch, bevel=0.024, gloss=0.4, shadow=0.3)
    # --- the controller leans back
    skin, shirt, tr = '#e6b48e', '#f4f6fa', '#6a5a44'
    cv.shape(KP.tube([(0.215, 0.500), (0.115, 0.430), (0.170, 0.345)], [0.085, 0.074, 0.056]), darken(shirt, 0.22), bevel=0.022, gloss=0.15, shadow=0.3)                       # far arm behind the head
    cv.shape(KP.tube([(0.350, 0.715), (0.530, 0.560), (0.735, 0.600)], [0.110, 0.090, 0.066]), darken(tr, 0.30), bevel=0.028, gloss=0.15, shadow=0.3)                              # far leg
    f = T(0.765, 0.590, 74)
    cv.shape(CU(f, [(-0.032, -0.030), (0.040, -0.030), (0.085, -0.018), (0.095, 0.010), (0.080, 0.022), (-0.032, 0.022)], 5), '#8a4a22', bevel=0.012, gloss=0.6, shadow=0.25)
    cv.shape(KP.tube([(0.225, 0.480), (0.262, 0.590), (0.335, 0.715)], [0.135, 0.158, 0.140]), shirt, bevel=0.045, gloss=0.2, shadow=0.4)
    cv.shape(KP.tube([(0.262, 0.500), (0.292, 0.575), (0.312, 0.630)], [0.026, 0.036, 0.020]), '#d8402e', bevel=0.010, gloss=0.4, shadow=0.15, outline=0.5)                        # tie
    cv.shape(KP.tube([(0.345, 0.730), (0.560, 0.605), (0.775, 0.610)], [0.118, 0.096, 0.070]), tr, bevel=0.030, gloss=0.15, shadow=0.4)                                            # near leg on the desk
    f = T(0.805, 0.600, 82)
    cv.shape(CU(f, [(-0.036, -0.034), (0.044, -0.034), (0.095, -0.020), (0.106, 0.012), (0.090, 0.026), (-0.036, 0.026)], 5), '#a85a28', bevel=0.014, gloss=0.6, shadow=0.35)
    cv.over('#2a1a10', CU(f, [(-0.036, 0.016), (0.09, 0.016), (0.104, 0.010), (0.090, 0.028), (-0.036, 0.028)], 4) * 0.85)
    cv.shape(KP.tube([(0.222, 0.455), (0.232, 0.505)], [0.070, 0.085]), darken(skin, 0.16), bevel=0.02, gloss=0.1, shadow=0.1)
    # head, a little tilted back
    hx, hy, hr = 0.232, 0.365, 0.097
    profile(cv, hx, hy, hr, 1, skin, '#5a3418')
    cv.over(skin, blur(ell(hx + 0.048, hy - 0.022, 0.026, 0.020), 0.005) * 0.85)
    cv.over('#ffffff', ell(hx + 0.052, hy - 0.020, 0.0155, 0.0135))
    cv.over('#1c1410', ell(hx + 0.056, hy - 0.021, 0.0090, 0.0115))
    cv.over('#4a2a16', KP.tube([(hx + 0.026, hy - 0.046), (hx + 0.050, hy - 0.056), (hx + 0.074, hy - 0.046)], [0.005, 0.010, 0.006]))
    cv.over('#8a3a24', KP.tube([(hx + 0.046, hy + 0.044), (hx + 0.064, hy + 0.055), (hx + 0.084, hy + 0.044)], [0.004, 0.0095, 0.005]))
    cv.shape(arc(hx - 0.016, hy, hr * 1.02, hr * 1.12, 212, 310, 0.018), '#2a3442', bevel=0.006, gloss=0.6, shadow=0.1)
    cv.shape(ell(hx - 0.018, hy + 0.010, 0.030, 0.036), '#2a3442', bevel=0.012, gloss=0.6, shadow=0.15)
    cv.shape(KP.tube([(hx - 0.010, hy + 0.036), (hx + 0.040, hy + 0.080), (hx + 0.082, hy + 0.070)], [0.010, 0.010, 0.016]), '#2a3442', bevel=0.004, shadow=0.1)
    # near arm with the mug
    cv.shape(KP.tube([(0.235, 0.535), (0.305, 0.665), (0.425, 0.560)], [0.096, 0.082, 0.060]), shirt, bevel=0.026, gloss=0.2, shadow=0.4)
    cv.shape(arc(0.502, 0.500, 0.030, 0.032, -90, 90, 0.015), '#ff8a2a', bevel=0.005, gloss=0.6, shadow=0.15)
    cv.shape(rrect(0.420, 0.448, 0.500, 0.552, 0.012), '#ff8a2a', bevel=0.018, gloss=0.7, shadow=0.35)
    cv.shape(ell(0.460, 0.450, 0.040, 0.012), '#5a2c14', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    cv.shape(KP.tube([(0.428, 0.556), (0.452, 0.510)], [0.056, 0.060]), skin, bevel=0.018, gloss=0.25, shadow=0.25)
    for x, d in ((0.446, 1), (0.476, -1)):
        cv.over('#ffffff', blur(KP.tube([(x, 0.432), (x + 0.014 * d, 0.405), (x - 0.010 * d, 0.378), (x + 0.008 * d, 0.345)], [0.012, 0.014, 0.012, 0.004]), 0.004) * 0.65)
    return fin(cv, 'steel')


# =================================================================================================== 21  outer system institute
@reg
def fb9_outer_system_institute():
    """a glass plate of the sky on the light table; under the loupe one of a thousand dots gets a red circle"""
    cv = Canvas(7157)
    cv.fill(lg((0, 0), (1, 1), (0, '#8a7a64'), (1, '#4a3e32')))
    tone(cv, np.ones_like(XN), 0.2, 12)
    cv.shape(rrect(0.050, 0.050, 0.950, 0.950, 0.030), '#c8c4b8', bevel=0.020, gloss=0.4, shadow=0.4)
    cv.shape(rrect(0.085, 0.085, 0.915, 0.915, 0.012), rg(0.5, 0.5, 0.62, (0, '#fffdf2'), (1, '#e8e0c8')), bevel=0.010, depth=-0.5, gloss=0, shadow=0, outline=0.5)
    # --- the plate
    f = T(0.5, 0.5, 7)
    a = 0.375
    pl = PO(f, [(-a, -a), (a, -a), (a, a), (-a, a)])
    cv.shape(pl, '#4a5a58', bevel=0.008, gloss=0.6, shadow=0.45)
    b = a - 0.026
    inn = PO(f, [(-b, -b), (b, -b), (b, b), (-b, b)])
    n = noise(cv.rng, 5, 3)
    cv.over(lerp(C('#f4f2e6'), C('#c4c8be'), np.clip((n - 0.42) * 1.6, 0, 1)), inn)
    lx, ly, lr = 0.455, 0.470, 0.235
    st = []
    for _ in range(85):
        u, v = cv.rng.uniform(-b + 0.03, b - 0.03, 2)
        st.append((f(float(u), float(v)), 0.0045 + 0.012 * float(cv.rng.random()) ** 3))
    m = Z()
    for (x, y), q in st:
        m = np.maximum(m, ell(x, y, q))
    cv.over('#14181c', m * inn)
    for u, v, q in ((0.24, 0.22, 0.030), (-0.27, 0.26, 0.022)):                # smudges of galaxies
        x, y = f(u, v)
        cv.over('#2a3034', blur(rot(ell(x, y, q, q * 0.45), 25, x, y), 0.006) * 0.8)
    for g in (-1, 1):                                                        # marks in the corners
        cv.over('#2a3034', union(line([f(g * 0.30, -0.335), f(g * 0.335, -0.335)], 0.007), line([f(g * 0.335, -0.335), f(g * 0.335, -0.30)], 0.007)))
    # --- the loupe: a heavy brass ring; the sky inside is enlarged
    gshadow(cv, lx + 0.030, ly + 0.045, lr * 1.12, lr * 1.10, 0.45, 0.022)
    lens = ell(lx, ly, lr * 0.86)
    cv.shape(ell(lx, ly, lr * 1.10), lg((lx - lr, ly - lr), (lx + lr, ly + lr), (0, '#fff2b0'), (0.25, '#e8b048'), (0.5, '#a86a1c'), (0.75, '#f0c868'), (1, '#7a4a10')), bevel=0.026, gloss=0.8, shadow=0.35)
    kn = Z()
    for k in range(60):                                                      # knurled rim
        t = math.radians(k * 6)
        kn = np.maximum(kn, line([(lx + lr * 1.045 * math.cos(t), ly + lr * 1.045 * math.sin(t)), (lx + lr * 1.095 * math.cos(t), ly + lr * 1.095 * math.sin(t))], 0.007))
    cv.mul(kn, 0.45)
    cv.shape(ell(lx, ly, lr * 0.93), '#6a4412', bevel=0.012, depth=-0.8, gloss=0.3, shadow=0, outline=0.6)
    cv.over(rg(lx, ly, lr, (0, '#ffffff'), (0.7, '#f4f6ee'), (1, '#c8d4d0')), lens)
    big = Z()
    for (u, v, q) in ((0.0, 0.0, 0.031), (-0.120, -0.075, 0.016), (0.110, -0.100, 0.022), (0.130, 0.060, 0.013), (-0.095, 0.105, 0.024), (0.040, 0.145, 0.014), (-0.150, 0.030, 0.011), (0.010, -0.150, 0.013), (-0.040, -0.110, 0.009),
                      (0.075, 0.095, 0.009), (-0.050, 0.060, 0.008), (0.160, -0.030, 0.009)):
        big = np.maximum(big, ell(lx + u, ly + v, q))
    cv.over('#12161a', big * lens)
    c = [(lx + (0.074 + 0.004 * math.sin(3 * t + 1)) * math.cos(t), ly + 0.004 + (0.070 + 0.004 * math.cos(2 * t)) * math.sin(t)) for t in np.linspace(-1.9, 4.75, 50)]
    cv.over('#e01c14', KP.tube(c, [0.011] + [0.0175] * 48 + [0.010]) * lens)
    cv.add('#ffffff', KP.tube([(lx - 0.165, ly - 0.020), (lx - 0.130, ly - 0.105), (lx - 0.055, ly - 0.165)], [0.010, 0.028, 0.010]) * lens * 0.9)
    cv.mul(np.clip(lens - blur(lens, 0.020), 0, 1) * lens, 0.35)
    # --- the red pencil
    P0, P1 = (0.905, 0.930), (0.640, 0.700)
    g = T(P1[0], P1[1], -40.9)
    cv.shape(PO(g, [(0.070, -0.030), (0.42, -0.030), (0.42, 0.030), (0.070, 0.030)]), lg(g(0.2, -0.03), g(0.2, 0.03), (0, '#ff6a5a'), (0.45, '#d82018'), (1, '#8a0e0a')), bevel=0.010, gloss=0.7, shadow=0.5)
    cv.shape(PO(g, [(0.072, -0.030), (0.072, 0.030), (0.018, 0.009), (0.018, -0.009)]), '#f0d0a0', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.shape(PO(g, [(0.022, -0.011), (0.022, 0.011), (-0.006, 0.0)]), '#c01410', bevel=0.004, gloss=0.4, shadow=0.1)
    return fin(cv, 'steel')


# =================================================================================================== 22  mass driver yard
@reg
def fb9_mass_driver_yard():
    """a slug of metal from the Belt comes in on the minute and lands in the trench"""
    cv = Canvas(7158)
    hz = 0.545
    cv.fill(lg((0, 0), (0, hz), (0, '#1e1c4e'), (0.45, '#6a3476'), (0.75, '#d8606a'), (1, '#ffb070')))
    K.stars(cv, 30, region=lambda x, y: y < 0.24)
    for pts, c in (([(-0.1, 0.56), (-0.1, 0.430), (0.10, 0.425), (0.135, 0.480), (0.205, 0.490), (0.24, 0.56)], '#7a3a5c'), ([(0.60, 0.56), (0.64, 0.475), (0.70, 0.468), (0.725, 0.405), (0.93, 0.398), (0.965, 0.46), (1.1, 0.47), (1.1, 0.56)], '#8a4260')):
        cv.shape(poly(pts), vgrad(lighten(c, 0.16), c, 0.40, 0.56), bevel=0.012, gloss=0, shadow=0, outline=0.3)
    cv.over(lg((0, hz), (0, 1.0), (0, '#f0986a'), (0.3, '#b8623e'), (1, '#4a2420')), band(hz, 1.1))
    tone(cv, band(hz, 1.1), 0.22, 24)
    # --- the trench
    tr = [(0.440, 0.575), (0.560, 0.575), (0.985, 1.05), (0.015, 1.05)]
    cv.shape(poly([(0.420, 0.566), (0.580, 0.566), (1.080, 1.08), (-0.080, 1.08)]), lg((0, 0.56), (0, 1.0), (0, '#d8b49a'), (1, '#8a7a78')), bevel=0.012, gloss=0.2, shadow=0.35)
    wt = poly(tr)
    cv.over(lg((0, 0.57), (0, 1.0), (0, '#ff9a6a'), (0.25, '#5a6ab0'), (1, '#10285a')), wt)
    n = noise(cv.rng, 26, 2)
    cv.add('#a8d8ff', np.clip(np.sin((np.maximum(YN - 0.55, 0) ** 0.6) * 85 + n * 5) - 0.55, 0, 1) * wt * 0.55)
    # --- the way of the slug
    a, b = (-0.03, -0.02), (0.500, 0.640)
    for w0, w1, c, k in ((0.020, 0.150, '#ff5a1a', 0.55), (0.010, 0.095, '#ff8a22', 0.85), (0.005, 0.052, '#ffd45a', 1.0)):
        m = KP.tube([a, b], [w0, w1])
        cv.add(c, blur(m, 0.008) * k)
    cv.over('#fff6d0', blur(KP.tube([(0.22, 0.29), b], [0.004, 0.034]), 0.003))
    halo(cv, 0.500, 0.640, 0.34, '#ffb050', 0.8)
    # --- the splash: a crown of water
    c0 = (0.500, 0.735)

    def jet(dx, h, w, lo, hi, curl, ball):
        """a sheet of water that rises, bends outward and ends in a drop"""
        p = [(c0[0] + dx * 0.42, c0[1] + 0.020), (c0[0] + dx * 0.62, c0[1] - h * 0.50), (c0[0] + dx * 0.86, c0[1] - h * 0.88), (c0[0] + dx * (1.0 + curl), c0[1] - h)]
        m = KP.tube(p, [w * 2.1, w * 1.05, w * 0.62, w * 0.40], bend=0.25)
        cv.shape(m, lg((0, c0[1] - h), (0, c0[1] + 0.02), (0, hi), (0.55, mix(lo, hi, 0.55)), (1, lo)), bevel=0.016, gloss=0.7, shadow=0.12, outline=0.40, ow=0.009)
        cv.shape(ell(p[-1][0] + 0.10 * dx, p[-1][1] - 0.004, ball), hi, bevel=ball * 0.6, gloss=0.8, shadow=0.1, outline=0.45, ow=0.008)
    for dx, h, w in ((-0.215, 0.255, 0.050), (0.215, 0.265, 0.050), (-0.075, 0.345, 0.052), (0.110, 0.360, 0.052)):
        jet(dx, h, w, '#5a92d8', '#d4ecff', 0.10, 0.019)
    cv.over('#ffd890', blur(ell(c0[0], c0[1] - 0.085, 0.090, 0.085), 0.020) * 0.95)
    cv.glow(ell(0.500, 0.640, 0.040), '#ff9a2a', 0.040, 1.5)
    cv.shape(ell(0.500, 0.640, 0.040), '#ffe9a0', bevel=0.016, gloss=0.6, shadow=0, outline=0.55)
    for dx, h, w in ((-0.315, 0.140, 0.052), (0.305, 0.145, 0.052), (-0.235, 0.205, 0.054), (0.232, 0.210, 0.054), (-0.130, 0.125, 0.052), (0.125, 0.130, 0.052)):
        jet(dx, h, w, '#86baf0', '#ffffff', 0.16, 0.021)
    foam = union(*[ell(c0[0] + dx, c0[1] + 0.050 + dy, q, q * 0.52) for dx, dy, q in ((-0.225, 0.0, 0.070), (-0.120, 0.016, 0.085), (0.0, 0.022, 0.095), (0.125, 0.016, 0.085), (0.235, 0.0, 0.070))])
    cv.shape(foam, lg((0, 0.72), (0, 0.84), (0, '#ffffff'), (1, '#86b4ea')), bevel=0.022, gloss=0.5, shadow=0.30, outline=0.35)
    dr = []
    for _ in range(30):
        t = math.radians(cv.rng.uniform(205, 335))
        r = cv.rng.uniform(0.33, 0.47)
        x, y = c0[0] + 0.92 * r * math.cos(t), c0[1] + r * math.sin(t)
        if 0.09 < x < 0.91:
            dr.append((x, y, cv.rng.uniform(0.006, 0.014)))
    cv.shape(union(*[ell(x, y, q) for x, y, q in dr]), '#e8f6ff', bevel=0.005, gloss=0.7, shadow=0, outline=0.45, ow=0.006)
    # --- the radar that watched it all the way
    x, y = 0.850, 0.880
    gshadow(cv, x + 0.01, y + 0.004, 0.085, 0.014, 0.5)
    cv.shape(poly([(x - 0.050, y), (x - 0.016, y - 0.115), (x + 0.016, y - 0.115), (x + 0.050, y)]), '#8a96a8', bevel=0.012, gloss=0.5, shadow=0.35)
    g = T(x - 0.008, y - 0.150, 44)
    cv.shape(EL(g, 0, 0.026, 0.104, 0.066), '#7a869a', bevel=0.016, gloss=0.4, shadow=0.35)
    cv.shape(EL(g, 0, 0, 0.104, 0.046), '#fff4e8', bevel=0.014, depth=-1.0, gloss=0.3, shadow=0, outline=0.6)
    cv.shape(TB(g, [(0, 0.01), (0, -0.075)], (0.012, 0.010)), '#e8edf4', bevel=0.003, shadow=0.1, outline=0.6)
    cv.shape(EL(g, 0, -0.082, 0.015), '#ff5a3a', bevel=0.006, gloss=0.8, shadow=0, outline=0.6)
    return fin(cv, 'steel')


# =================================================================================================== 23  fire direction center
@reg
def fb9_fire_direction_center():
    """two keys, two hands, one covered button"""
    cv = Canvas(7159)
    cv.fill(rg(0.5, 0.30, 0.85, (0, '#6a2430'), (0.5, '#33141e'), (1, '#12070c')))
    tone(cv, np.ones_like(XN), 0.18, 30)
    for y in (0.075, 0.925):
        cv.mul(line([(-0.1, y), (1.1, y)], 0.008), 0.5)
    # --- orbit lines on the panel
    cx, cy = 0.5, 0.455
    for rx, ry, w in ((0.215, 0.150, 0.0085), (0.315, 0.225, 0.0085), (0.430, 0.310, 0.0085)):
        m = ring(cx, cy, rx, ry, w)
        cv.glow(m, '#ff5a3a', 0.012, 0.6)
        cv.over('#ff9a6a', m * 0.9)
    for rx, ry, a in ((0.215, 0.150, 215), (0.315, 0.225, 285), (0.315, 0.225, 120), (0.430, 0.310, 250), (0.430, 0.310, 322), (0.430, 0.310, 75)):
        x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))
        cv.glow(ell(x, y, 0.017), '#ffc04a', 0.018, 1.0)
        cv.shape(ell(x, y, 0.017), '#ffe08a', bevel=0.007, gloss=0.8, shadow=0.1)
    # --- alarm lamp
    halo(cv, 0.5, 0.100, 0.55, '#ff2a1a', 0.55)
    cv.shape(rrect(0.425, 0.050, 0.575, 0.085, 0.008), '#4a4a54', bevel=0.010, gloss=0.5, shadow=0.3)
    cv.shape(KP.curve_m([(0.440, 0.085), (0.445, 0.125), (0.475, 0.150), (0.525, 0.150), (0.555, 0.125), (0.560, 0.085)], 5), '#ff3a24', bevel=0.018, gloss=0.9, shadow=0.2)
    cv.glow(ell(0.5, 0.110, 0.030), '#ffb090', 0.025, 1.0)
    # --- the button
    cv.shape(rrect(cx - 0.170, cy - 0.155, cx + 0.170, cy + 0.165, 0.022), '#8a8f9a', bevel=0.018, gloss=0.6, shadow=0.5)
    t = (XN + YN) / 0.075
    st = np.clip((np.abs((t - np.floor(t)) - 0.5) - 0.25) * 14 + 0.5, 0, 1).astype(np.float32)[..., None]
    cv.shape(rrect(cx - 0.148, cy - 0.133, cx + 0.148, cy + 0.143, 0.014), (C('#ffc21a') * (1 - st) + C('#1a1a20') * st).astype(np.float32), bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(ell(cx, cy + 0.005, 0.118), '#2a2a32', bevel=0.014, gloss=0.5, shadow=0.3)
    cv.shape(ell(cx, cy + 0.012, 0.096), '#7a0c0a', bevel=0.010, shadow=0.2)
    cv.shape(ell(cx, cy - 0.002, 0.094), lg((cx - 0.09, cy - 0.09), (cx + 0.09, cy + 0.09), (0, '#ff8a70'), (0.4, '#f0241a'), (1, '#9a0c08')), bevel=0.045, gloss=0.9, shadow=0.1)
    cv.glow(ell(cx, cy, 0.09), '#ff2a1a', 0.030, 0.5)
    # clear cover with its hinge
    cov = rrect(cx - 0.140, cy - 0.128, cx + 0.140, cy + 0.138, 0.030)
    cv.add('#d8ecff', cov * 0.10)
    cv.add('#e8f6ff', np.clip(cov - blur(cov, 0.010) * 0.96, 0, 1) * 1.0)
    cv.over('#ffffff', poly([(cx - 0.112, cy - 0.108), (cx - 0.045, cy - 0.108), (cx - 0.112, cy - 0.010)]) * 0.55)
    cv.over('#ffffff', poly([(cx + 0.112, cy + 0.112), (cx + 0.080, cy + 0.112), (cx + 0.112, cy + 0.065)]) * 0.40)
    cv.shape(rrect(cx - 0.085, cy - 0.150, cx + 0.085, cy - 0.118, 0.010), '#c8d0da', bevel=0.010, gloss=0.8, shadow=0.25)
    # --- keys and hands, the right side is the mirror of the left one
    skins = ('#e8b08a', '#9a6440')
    for i, g in enumerate((1, -1)):
        X_ = lambda x: x if g > 0 else 1.0 - x
        q = lambda pts: [(X_(x), y) for x, y in pts]
        sk = skins[i]
        kx, ky = 0.190, 0.400
        cv.shape(ell(X_(kx), ky, 0.092), '#9aa0ac', bevel=0.018, gloss=0.7, shadow=0.45)
        cv.shape(ell(X_(kx), ky, 0.064), '#3a3c46', bevel=0.010, depth=-0.7, gloss=0.3, shadow=0)
        for a in (200, 270, 340):
            x, y = X_(kx) + 0.077 * math.cos(math.radians(a)), ky + 0.077 * math.sin(math.radians(a))
            cv.over('#ff5a3a' if a != 270 else '#5aff8a', ell(x, y, 0.010))
        # key: a round bow, half turned
        fk = T(X_(kx), ky, -28 * g)
        cv.shape(union(ring(*fk(0.0, -0.022), 0.034, 0.034, 0.020), PO(fk, [(-0.012, 0.0), (0.012, 0.0), (0.012, 0.055), (-0.012, 0.055)])), '#ffd45a', bevel=0.008, gloss=0.8, shadow=0.35, outline=0.7)
        # sleeve and hand
        slv = KP.tube(q([(-0.070, 1.10), (0.020, 0.930), (0.095, 0.790)]), [0.250, 0.215, 0.180])
        cv.shape(slv, '#2c4a3a' if g > 0 else '#27406c', bevel=0.050, gloss=0.2, shadow=0.45)
        cv.shape(KP.tube(q([(0.045, 0.880), (0.100, 0.780)]), [0.186, 0.176]), '#ffd45a', bevel=0.016, gloss=0.5, shadow=0.1) if False else None
        cv.over('#ffd45a', KP.tube(q([(0.012, 0.855), (0.140, 0.900)]), [0.020, 0.020]) * slv)
        hand = KP.curve_m(q([(0.055, 0.790), (0.045, 0.680), (0.062, 0.580), (0.110, 0.525), (0.185, 0.540), (0.235, 0.610), (0.232, 0.700), (0.180, 0.800), (0.110, 0.830)]), 6)
        cv.shape(hand, sk, bevel=0.045, gloss=0.2, shadow=0.40)
        for a, b, c, w in (((0.052, 0.735), (0.110, 0.728), (0.170, 0.742), 0.052), ((0.045, 0.680), (0.112, 0.670), (0.178, 0.684), 0.055), ((0.052, 0.622), (0.120, 0.606), (0.186, 0.622), 0.056)):
            cv.shape(KP.tube(q([a, b, c]), [w, w * 1.05, w * 0.85]), lighten(sk, 0.04), bevel=0.018, gloss=0.25, shadow=0.22, outline=0.6, ow=0.009)
        cv.shape(KP.tube(q([(0.070, 0.575), (0.092, 0.485), (0.165, 0.430)]), [0.062, 0.060, 0.045]), lighten(sk, 0.05), bevel=0.020, gloss=0.3, shadow=0.30, outline=0.65, ow=0.009)                                # index
        cv.shape(KP.tube(q([(0.205, 0.640), (0.258, 0.540), (0.222, 0.440)]), [0.078, 0.064, 0.048]), lighten(sk, 0.08), bevel=0.022, gloss=0.3, shadow=0.30, outline=0.65, ow=0.009)                              # thumb
        cv.over(lighten(sk, 0.45), rot(ell(X_(0.224), 0.448, 0.012, 0.017), -14 * g, X_(0.224), 0.448) * 0.9)
    return fin(cv, 'steel')


# =================================================================================================== 24  pulse drive test range
@reg
def fb9_pulse_drive_test_range():
    """a small bomb below, a very good shock absorber above"""
    cv = Canvas(7160)
    cv.fill(lg((0, 0), (1, 0), (0, '#7a7672'), (0.22, '#5a5654'), (0.5, '#2c2a2c'), (0.78, '#4e4a48'), (1, '#6a6562')))
    n = noise(cv.rng, 18, 3)
    cv.mul(np.clip(0.6 - n, 0, 1) * 1.6, 0.35)
    for k, y in enumerate((0.12, 0.30, 0.48, 0.66)):                          # rings of the concrete shaft
        cv.mul(arc(0.5, y - 0.10, 0.62, 0.115, 10, 170, 0.014), 0.45)
        cv.add('#ffffff', arc(0.5, y - 0.088, 0.62, 0.115, 10, 170, 0.006) * 0.12)
    for x in (0.10, 0.20, 0.80, 0.90):
        cv.mul(line([(x, 0), (x, 0.9)], 0.008), 0.3)
    # --- the blast
    bx, by = 0.5, 0.790
    up = np.clip((YN - 0.42) / 0.40, 0, 1)
    cv.add('#ff7a1e', (up ** 1.4 * 0.75).astype(np.float32))
    halo(cv, bx, by, 0.62, '#ff9a30', 0.95, 1.5)
    halo(cv, bx, by, 0.40, '#ffd880', 1.0, 1.4)
    for k in range(22):                                                      # rays
        a = math.radians(k * 360 / 22 + cv.rng.uniform(-5, 5))
        L = cv.rng.uniform(0.22, 0.42)
        cv.add('#fff0c0', blur(KP.tube([(bx, by), (bx + L * math.cos(a), by + L * math.sin(a))], [0.060, 0.004]), 0.004) * 0.55)
    cv.over('#ffffff', blur(ell(bx, by, 0.150, 0.130), 0.018))
    # --- carriage above
    steel = lg((0.25, 0), (0.75, 0), (0, '#8a98a8'), (0.25, '#e8eef4'), (0.6, '#7a8898'), (1, '#3c4856'))
    cv.shape(rect(0.395, -0.05, 0.605, 0.10), steel, bevel=0.030, gloss=0.6, shadow=0.45)
    cap = KP.curve_m([(0.225, 0.205), (0.235, 0.125), (0.290, 0.085), (0.50, 0.078), (0.710, 0.085), (0.765, 0.125), (0.775, 0.205), (0.50, 0.222)], 5)
    # shock absorbers: far pair thin, near three thick
    py = 0.495
    for x in (0.355, 0.645):
        cv.shape(rect(x - 0.022, 0.190, x + 0.022, py - 0.03), hgrad('#5a6674', '#22282f', x - 0.022, x + 0.022), bevel=0.012, gloss=0.4, shadow=0.2)
    for x in (0.275, 0.500, 0.725):
        cv.shape(rect(x - 0.026, 0.300, x + 0.026, py), hgrad('#ffffff', '#6a7684', x - 0.030, x + 0.026), bevel=0.014, gloss=1.0, shadow=0.35)                                  # rod
        for k in range(6):                                                   # spring
            y = 0.318 + k * 0.027
            cv.shape(KP.tube([(x - 0.052, y + 0.010), (x, y + 0.004), (x + 0.052, y - 0.008)], [0.020, 0.023, 0.020]), '#ff9a24', bevel=0.009, gloss=0.7, shadow=0.25, outline=0.65, ow=0.008)
        cv.shape(rrect(x - 0.046, 0.180, x + 0.046, 0.312, 0.014), hgrad('#c0ccd8', '#3c4856', x - 0.046, x + 0.046), bevel=0.022, gloss=0.7, shadow=0.4)
        cv.over('#e0402a', rect(x - 0.046, 0.262, x + 0.046, 0.284) * 0.95)
        cv.shape(rrect(x - 0.058, py - 0.045, x + 0.058, py - 0.008, 0.010), '#7a8898', bevel=0.010, gloss=0.6, shadow=0.3)
    cv.shape(cap, steel, bevel=0.030, gloss=0.6, shadow=0.45)
    for x in (0.285, 0.365, 0.445, 0.555, 0.635, 0.715):
        bolt(cv, x, 0.150, 0.014, '#e8eef4')
    # --- pusher plate
    rx, ry, th = 0.385, 0.062, 0.062
    side = union(rect(0.5 - rx, py, 0.5 + rx, py + th), ell(0.5, py + th, rx, ry))
    cv.shape(side, lg((0, py), (0, py + th + ry), (0, '#4a4a50'), (0.35, '#8a4a28'), (0.7, '#ff9a34'), (1, '#fff2c0')), bevel=0.016, gloss=0.3, shadow=0.3)
    cv.shape(ell(0.5, py, rx, ry), lg((0.5 - rx, 0), (0.5 + rx, 0), (0, '#aab4be'), (0.3, '#f0f4f8'), (0.6, '#8a96a2'), (1, '#4a545e')), bevel=0.012, gloss=0.6, shadow=0, outline=0.65)
    for q in (0.80, 0.58):
        cv.mul(ring(0.5, py, rx * q, ry * q, 0.007), 0.35)
    for x in (0.275, 0.500, 0.725):                                          # feet of the absorbers stand on the plate
        dy = 0.030 if x == 0.5 else 0.010
        cv.shape(rrect(x - 0.062, py - 0.050 + dy, x + 0.062, py - 0.010 + dy, 0.010), hgrad('#c0ccd8', '#4a5664', x - 0.062, x + 0.062), bevel=0.012, gloss=0.7, shadow=0.35)
        cv.shape(rect(x - 0.026, py - 0.090, x + 0.026, py - 0.046 + dy), hgrad('#ffffff', '#6a7684', x - 0.030, x + 0.026), bevel=0.012, gloss=1.0, shadow=0, outline=0.4)
    cv.add('#fff0c0', blur(arc(0.5, py + th, rx, ry, 5, 175, 0.018), 0.006) * 0.9)
    sparks(cv, bx, by - 0.02, 26, 0.42, 190, 350, 0.011, g=0.10)
    return fin(cv, 'steel')


# =================================================================================================== 25  spaceport concourse
@reg
def fb9_spaceport_concourse():
    """a tower that people live in; every ninety minutes a rocket leaves by the roof"""
    cv = Canvas(7161)
    cv.fill(lg((0, 0), (0, 0.82), (0, '#141c4c'), (0.40, '#4c3f8e'), (0.72, '#e07a86'), (0.92, '#ffbc84'), (1, '#ffe0a8')))
    K.stars(cv, 40, region=lambda x, y: y < 0.35)
    # far town
    for k in range(14):
        x = -0.02 + k * 0.080
        h = 0.05 + 0.10 * float(cv.rng.random())
        if abs(x - 0.5) < 0.13:
            continue
        m = rect(x - 0.035, 0.80 - h, x + 0.035, 0.84)
        cv.shape(m, mix('#5a4a80', '#8a5a86', float(cv.rng.random())), bevel=0.006, gloss=0.1, shadow=0, outline=0.35)
        for j in range(4):
            cv.over('#ffe08a', rect(x - 0.024 + 0.016 * (j % 3), 0.80 - h + 0.014 + 0.026 * (j % 4), x - 0.016 + 0.016 * (j % 3), 0.80 - h + 0.024 + 0.026 * (j % 4)))
    # --- smoke of the start rolls round the top
    def puffs(items, top, low):
        m = union(*[ell(a, b, q, q * 0.80) for a, b, q in items])
        y0, y1 = min(b - q for a, b, q in items), max(b + q for a, b, q in items)
        cv.shape(m, vgrad(top, low, y0, y1), bevel=0.028, gloss=0.1, shadow=0.15, outline=0.25, ow=0.008)
    puffs([(0.330, 0.330, 0.046), (0.395, 0.305, 0.054), (0.605, 0.305, 0.054), (0.670, 0.330, 0.046), (0.50, 0.300, 0.060), (0.275, 0.345, 0.032), (0.725, 0.345, 0.032)], '#fff2dc', '#d890a0')
    # --- the tower
    wh = lg((0.38, 0), (0.62, 0), (0, '#f4faff'), (0.40, '#b4cce8'), (1, '#4a62a0'))
    L = [(0.300, 0.860), (0.375, 0.780), (0.418, 0.670), (0.440, 0.540), (0.452, 0.420), (0.456, 0.345)]
    tw = KP.curve_m(L + [(0.544, 0.345), (0.548, 0.420), (0.560, 0.540), (0.582, 0.670), (0.625, 0.780), (0.700, 0.860), (0.50, 0.880)], 6)
    cv.shape(tw, wh, bevel=0.030, gloss=0.5, shadow=0.35)
    core = np.clip((blur(tw, 0.012) - 0.74) * 7, 0, 1)
    for k, y in enumerate(np.arange(0.412, 0.812, 0.0445)):                   # storeys of dark glass, most windows lit
        cv.over('#1c3268', rect(0.0, float(y), 1.0, float(y) + 0.026) * core)
        for j in range(-4, 5):
            if cv.rng.random() < 0.72:
                x = 0.5 + j * 0.0315
                cv.over('#ffd45a' if (j + k) % 3 else '#fff6c8', rect(x - 0.0105, float(y) + 0.004, x + 0.0105, float(y) + 0.022) * core)
    for g in (-1, 1):                                                        # hanging gardens on both flanks
        for x, y, q in ((0.082, 0.700, 0.030), (0.062, 0.560, 0.022), (0.112, 0.785, 0.034)):
            cv.shape(rrect(0.5 + g * x - q * 1.2, y, 0.5 + g * x + q * 1.2, y + 0.016, 0.006), '#f6f4fa', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
            cv.shape(union(ell(0.5 + g * x - q * 0.5, y - q * 0.30, q * 0.62), ell(0.5 + g * x + q * 0.45, y - q * 0.36, q * 0.70)), '#4aa84a', bevel=0.010, gloss=0.1, shadow=0.15, outline=0.5)
    for g in (-1, 1):                                                        # the launch deck on its struts
        cv.shape(line([(0.5 + g * 0.046, 0.440), (0.5 + g * 0.120, 0.372)], 0.016), '#8a98b8', bevel=0.006, gloss=0.5, shadow=0.25, outline=0.7)
    cv.shape(union(ell(0.5, 0.368, 0.158, 0.026), rect(0.342, 0.350, 0.658, 0.368), ell(0.5, 0.350, 0.158, 0.026)), lg((0.34, 0), (0.66, 0), (0, '#f4faff'), (0.45, '#a8bcd8'), (1, '#4a5c8c')), bevel=0.012, gloss=0.6, shadow=0.45, outline=0.75)
    cv.shape(ell(0.5, 0.349, 0.146, 0.021), '#ffcf8a', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    for q, c in ((-0.142, '#ff4a3a'), (-0.072, '#ffe08a'), (0.0, '#ff4a3a'), (0.072, '#ffe08a'), (0.142, '#ff4a3a')):
        cv.over(c, ell(0.5 + q, 0.376 + 0.012 * (1 - (q / 0.158) ** 2), 0.0095))
    # --- the rocket
    fl = KP.curve_m([(0.468, 0.232), (0.532, 0.232), (0.545, 0.285), (0.520, 0.340), (0.50, 0.372), (0.480, 0.340), (0.455, 0.285)], 5)
    cv.glow(fl, '#ff9a2a', 0.045, 1.3)
    cv.over('#ffb42e', fl)
    cv.over('#fffbe0', KP.curve_m([(0.480, 0.232), (0.520, 0.232), (0.520, 0.275), (0.50, 0.325), (0.480, 0.275)], 5))
    for g in (-1, 1):
        cv.shape(poly([(0.5 + g * 0.028, 0.180), (0.5 + g * 0.070, 0.242), (0.5 + g * 0.028, 0.232)]), '#ff5a3a', bevel=0.008, gloss=0.5, shadow=0.1, outline=0.6)
    cv.shape(KP.curve_m([(0.462, 0.236), (0.458, 0.170), (0.470, 0.115), (0.50, 0.072), (0.530, 0.115), (0.542, 0.170), (0.538, 0.236), (0.50, 0.242)], 6), hgrad('#ffffff', '#a4a8c4', 0.46, 0.54), bevel=0.022, gloss=0.7, shadow=0.2)
    cv.shape(ell(0.5, 0.150, 0.016), '#2a6ad0', bevel=0.006, gloss=0.9, shadow=0, outline=0.6)
    puffs([(0.425, 0.336, 0.034), (0.575, 0.336, 0.034), (0.50, 0.343, 0.030)], '#fffaf0', '#e8a8ac')
    # --- the quarter at its foot: lit shops, awnings, trees
    cv.over(lg((0, 0.83), (0, 1.0), (0, '#8a5a78'), (1, '#2c1f44')), band(0.835, 1.1))
    cv.over('#ffd890', blur(ell(0.5, 0.925, 0.46, 0.040), 0.020) * 0.60)
    for x0, x1, c1, h, wc in ((0.030, 0.215, '#e0402e', 0.150, '#f0d8c0'), (0.230, 0.385, '#22a098', 0.125, '#d8c8e0'), (0.615, 0.770, '#ffb01e', 0.125, '#d8c8e0'), (0.785, 0.970, '#2f7ad8', 0.150, '#f0d8c0')):
        cv.shape(rect(x0, 0.900 - h, x1, 0.900), wc, bevel=0.010, gloss=0.2, shadow=0.35)
        inn = rect(x0 + 0.016, 0.900 - h * 0.56, x1 - 0.016, 0.900)
        cv.glow(inn, '#ffc04a', 0.018, 0.5)
        cv.shape(inn, lg((0, 0.82), (0, 0.90), (0, '#ffb030'), (1, '#fff0a8')), bevel=0.004, gloss=0, shadow=0, outline=0.6)
        cv.over('#7a3a1e', union(*[rect(x0 + (x1 - x0) * t - 0.004, 0.900 - h * 0.56, x0 + (x1 - x0) * t + 0.004, 0.900) for t in (0.36, 0.66)]))
        aw = poly([(x0 + 0.004, 0.900 - h * 0.86), (x1 - 0.004, 0.900 - h * 0.86), (x1 + 0.016, 0.900 - h * 0.44), (x0 - 0.016, 0.900 - h * 0.44)])
        cv.shape(aw, c1, bevel=0.008, gloss=0.4, shadow=0.4)
        nn = 5
        for k in range(nn):
            if k % 2:
                a, b = k / nn, (k + 1) / nn
                cv.over('#fff8ec', poly([(x0 + 0.004 + (x1 - x0 - 0.008) * a, 0.900 - h * 0.86), (x0 + 0.004 + (x1 - x0 - 0.008) * b, 0.900 - h * 0.86), (x0 - 0.016 + (x1 - x0 + 0.032) * b, 0.900 - h * 0.44),
                                         (x0 - 0.016 + (x1 - x0 + 0.032) * a, 0.900 - h * 0.44)]) * aw)
    for x, s in ((0.222, 0.110), (0.420, 0.100), (0.580, 0.100), (0.778, 0.110)):
        K.tree(cv, x, 0.925, s)
    for x, c in ((0.295, '#2c2450'), (0.330, '#7a2a4a'), (0.500, '#2c2450'), (0.535, '#2a5a6a'), (0.690, '#7a2a4a')):                                             # people in the evening
        cv.shape(union(ell(x, 0.888, 0.010), KP.tube([(x, 0.905), (x, 0.945)], [0.022, 0.018])), c, bevel=0.005, gloss=0.2, shadow=0.3, outline=0.5, ow=0.006)
    return fin(cv, 'steel')


# =================================================================================================== 26  antimatter depot
def stripes_m(x, y, w, ang=45):
    """0 / 1 picture of diagonal stripes, w = width of a pair"""
    a = math.radians(ang)
    t = ((XN - x) * math.cos(a) + (YN - y) * math.sin(a)) / w
    q = t - np.floor(t)
    return np.clip((0.25 - np.abs(q - 0.5)) * w * _P.U + 0.5, 0, 1).astype(np.float32)


@reg
def fb9_antimatter_depot():
    """very careful steps: a few nanograms in a lantern, one round door after the other behind"""
    cv = Canvas(7162)
    cv.fill(rg(0.5, 0.36, 0.30, (0, '#e8f8ff'), (0.5, '#a8d4f0'), (1, '#6aa4d0')))
    for k, (r, y, wall) in enumerate(((0.120, 0.345, '#6a9ec8'), (0.200, 0.360, '#4a80b0'), (0.315, 0.385, '#38699a'), (0.475, 0.425, '#285080'))):
        hole = ell(0.5, y, r)
        cv.shape(sub(rect(-0.3, -0.3, 1.3, 1.3), hole), lg((0, 0), (0, 1), (0, lighten(wall, 0.14)), (1, darken(wall, 0.22))), bevel=0.006, gloss=0.1, shadow=0.35, outline=0.5)
        cv.shape(sub(ell(0.5, y, r * 1.175), ell(0.5, y, r * 1.005)), lg((0.5 - r, y - r), (0.5 + r, y + r), (0, '#ffffff'), (0.45, '#c4d2e0'), (1, '#6a7c92')), bevel=0.035 * r + 0.006, gloss=0.8, shadow=0.35)
        if k > 0:
            for a in range(15, 360, 30):
                bolt(cv, 0.5 + r * 1.09 * math.cos(math.radians(a)), y + r * 1.09 * math.sin(math.radians(a)), 0.030 * r + 0.003, '#8a9cb0')
            g = -1 if k % 2 else 1                                           # the open leaf of the door
            lf = ell(0.5 + g * r * 1.02, y, r * 0.17, r * 0.90)
            cv.shape(lf, lg((0.5 + g * r * 1.2, y - r), (0.5 + g * r * 0.8, y + r), (0, '#f4f8fc'), (1, '#7a8ca4')), bevel=0.05 * r, gloss=0.7, shadow=0.4)
            cv.shape(ring(0.5 + g * r * 1.02, y, r * 0.075, r * 0.36, 0.020 * r + 0.004), '#ffc42a', bevel=0.004, gloss=0.6, shadow=0.2)
    cv.shape(poly([(0.425, 0.560), (0.575, 0.560), (0.90, 1.05), (0.10, 1.05)]), lg((0, 0.56), (0, 1), (0, '#9cc0dc'), (1, '#dcecf6')), bevel=0.008, gloss=0.3, shadow=0.25)
    # --- the technician
    x, base, s = 0.5, 1.120, 1.0
    wh, bl, skin = '#f6faff', '#2f86e0', '#dba27a'
    q = lambda u, v: (x + u * s, base - v * s)
    legs_f(cv, x, base, s, darken(wh, 0.10), '#8a9cb0', gap=0.078, w=0.140)
    t = torso_f(x, base, s, 0.182, 0.160, 0.165)
    cv.shape(t, wh, bevel=0.060, gloss=0.25, shadow=0.45, outline=0.7, ow=0.011)
    cv.over(bl, sub(t, blur(union(ell(0.5, 0.67, 0.150, 0.300), rect(0.38, 0.45, 0.62, 1.0)), 0.001)) * band(0.330, 0.475) * 0.95)
    hx, hy, hr = 0.5, 0.232, 0.108
    cv.shape(KP.curve_m([(hx, hy - hr * 1.42), (hx - hr * 0.95, hy - hr * 1.10), (hx - hr * 1.36, hy - hr * 0.15), (hx - hr * 1.20, hy + hr * 0.92), (hx - hr * 0.80, hy + hr * 1.52), (hx, hy + hr * 1.68), (hx + hr * 0.80, hy + hr * 1.52),
                         (hx + hr * 1.20, hy + hr * 0.92), (hx + hr * 1.36, hy - hr * 0.15), (hx + hr * 0.95, hy - hr * 1.10)], 6), wh, bevel=0.045, gloss=0.3, shadow=0.35, outline=0.7, ow=0.011)
    cv.shape(ell(hx, hy + hr * 0.04, hr * 1.02, hr * 1.08), '#a8c0d8', bevel=0.010, depth=-0.8, gloss=0, shadow=0, outline=0.6)
    cv.shape(ell(hx, hy + hr * 0.10, hr * 0.91, hr * 0.98), skin, bevel=hr * 0.5, gloss=0.25, shadow=0, outline=0.55, ow=0.008)
    mini_face(cv, hx, hy + hr * 0.10, hr * 0.95, skin, '#2a1a12', mood=0)
    # --- the trap
    ty = 0.612
    halo(cv, 0.5, ty, 0.36, '#8a50ff', 0.75, 1.8)
    cv.shape(arc(0.5, 0.470, 0.074, 0.068, 180, 360, 0.022), '#5a6c82', bevel=0.008, gloss=0.7, shadow=0.35)
    gl = rrect(0.398, 0.500, 0.602, 0.728, 0.018)
    cv.shape(gl, rg(0.5, ty, 0.155, (0, '#9a6aff'), (0.45, '#3a1c98'), (1, '#0e0a34')), bevel=0.018, gloss=0.4, shadow=0.45, outline=0.8)
    for g in (-1, 1):
        cv.shape(poly([(0.448, ty + g * 0.112), (0.552, ty + g * 0.112), (0.520, ty + g * 0.070), (0.480, ty + g * 0.070)]), '#ffc42a', bevel=0.010, gloss=0.8, shadow=0.1, outline=0.6)
    cv.over('#c0a0ff', star(0.5, ty, 0.092, 4, 0.14, soft=1.2))
    cv.over('#a0e0ff', star(0.5, ty, 0.058, 4, 0.20, rot=math.pi / 4, soft=1.2))
    cv.glow(ell(0.5, ty, 0.026), '#7a6aff', 0.034, 1.6)
    cv.over('#ffffff', ell(0.5, ty, 0.022))
    cv.over('#ffffff', KP.tube([(0.417, 0.525), (0.417, 0.690)], [0.012, 0.007]) * 0.75)
    for y0, y1, w in ((0.462, 0.508, 0.122), (0.722, 0.774, 0.128)):
        m = rrect(0.5 - w, y0, 0.5 + w, y1, 0.012)
        st = stripes_m(0.5, y0, 0.052)[..., None]
        cv.shape(m, hgrad('#f4f8fc', '#7a8ca4', 0.5 - w, 0.5 + w) if y0 < 0.6 else (C('#ffc42a') * (1 - st) + C('#1c1c24') * st).astype(np.float32), bevel=0.014, gloss=0.7, shadow=0.35, outline=0.75)
    # --- arms and blue gloves
    for g in (-1, 1):
        a = lambda u, v: (0.5 + g * u, v)
        cv.shape(KP.tube([a(0.330 * 0.5, 0.415), a(0.262, 0.620), a(0.185, 0.705)], [0.126, 0.112, 0.092]), wh, bevel=0.034, gloss=0.25, shadow=0.40, outline=0.7, ow=0.011)
        cv.shape(KP.tube([a(0.196, 0.694), a(0.150, 0.708)], [0.092, 0.090]), darken(bl, 0.12), bevel=0.020, gloss=0.4, shadow=0.2, outline=0.6, ow=0.008)
        for i, y in enumerate((0.652, 0.681, 0.710, 0.737)):
            cv.shape(KP.tube([a(0.158, y + 0.004), a(0.118, y - 0.002), a(0.076 + 0.006 * abs(i - 1), y + 0.004)], [0.034, 0.034, 0.029]), bl, bevel=0.012, gloss=0.5, shadow=0.25, outline=0.65, ow=0.008)
        cv.shape(KP.tube([a(0.160, 0.668), a(0.122, 0.632), a(0.076, 0.622)], [0.042, 0.037, 0.030]), lighten(bl, 0.12), bevel=0.013, gloss=0.5, shadow=0.25, outline=0.65, ow=0.008)
    cv.add('#7a50ff', blur(union(t, ell(hx, hy + 0.05, hr * 1.2)), 0.004) * np.clip(1 - np.hypot(XN - 0.5, YN - ty) / 0.45, 0, 1) * 0.25)
    return fin(cv, 'steel')


# =================================================================================================== 27  planetary engineering bureau
@reg
def fb9_planetary_engineering_bureau():
    """a planet to scale on the drawing board: shells inside shells, the last plates still hang on the crane"""
    cv = Canvas(7163)
    cv.fill(rg(0.32, 0.22, 1.05, (0, '#4a80c4'), (0.45, '#1f4684'), (1, '#0a1c44')))
    for x, y, a, k in ((0.415, 0.165, 4, 0.085), (0.905, 0.250, -5, 0.085)):                                       # sheets on the wall
        f = T(x, y, a, k)
        cv.shape(PO(f, [(-1.0, -0.85), (1.0, -0.85), (1.0, 0.85), (-1.0, 0.85)]), '#7fb0e4', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.4)
        for r in (0.30, 0.60):
            cv.over('#eaf6ff', ring(*f(0, 0), r * k, r * k, 0.007) * 0.9)
    # --- the board with the blueprint
    cv.shape(poly([(-0.10, 1.10), (0.030, 0.650), (0.970, 0.650), (1.10, 1.10)]), '#8a5a30', bevel=0.016, gloss=0.3, shadow=0.5)
    pp = poly([(-0.06, 1.10), (0.062, 0.672), (0.938, 0.672), (1.06, 1.10)])
    cv.shape(pp, lg((0, 0.67), (0, 1.0), (0, '#2a62c4'), (1, '#1a48a0')), bevel=0.004, gloss=0, shadow=0, outline=0.4)
    cx, cy, k = 0.455, 0.850, 0.36
    ln = union(*[ring(cx, cy, r, r * k, 0.0095) for r in (0.115, 0.205, 0.300, 0.390)])
    for a in range(0, 180, 30):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        ln = union(ln, line([(cx - 0.42 * c, cy - 0.42 * k * s_), (cx + 0.42 * c, cy + 0.42 * k * s_)], 0.006))
    cv.over('#d8ecff', ln * pp)
    cv.over('#ffffff', ell(cx, cy, 0.022, 0.010))
    # --- the model planet
    px, py, r = 0.530, 0.400, 0.268
    gshadow(cv, px + 0.05, 0.728, 0.250, 0.030, 0.6)
    cv.shape(poly([(px - 0.075, 0.728), (px - 0.045, 0.640), (px + 0.045, 0.640), (px + 0.075, 0.728)]), '#e0b048', bevel=0.014, gloss=0.8, shadow=0.35)
    cv.shape(ell(px, 0.728, 0.118, 0.024), '#e0b048', bevel=0.012, gloss=0.8, shadow=0.35)
    dx, dy = (XN - px) / r, (YN - py) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    tl = math.radians(20)

    def lonlat(q):
        """longitude and latitude of the front surface of a ball of the radius q (share of r)"""
        x_, y_ = dx / q, dy / q
        z_ = np.sqrt(np.clip(1 - x_ * x_ - y_ * y_, 0, 1))
        yy, zz = y_ * math.cos(tl) + z_ * math.sin(tl), -y_ * math.sin(tl) + z_ * math.cos(tl)
        return np.degrees(np.arctan2(x_ * np.ones_like(yy), zz)), np.degrees(np.arcsin(np.clip(-yy, -1, 1)))

    def done(q, tab):
        lo, la = lonlat(q)
        i = np.clip(np.floor((la + 90) / 22.5), 0, 7).astype(int)
        m = (lo < np.array(tab, np.float32)[i]).astype(np.float32) * ell(px, py, r * q)
        fr = np.minimum(np.abs((la + 90) / 22.5 - np.round((la + 90) / 22.5)) * 22.5, np.abs(lo / 22.5 - np.round(lo / 22.5)) * 22.5 * np.cos(np.radians(np.clip(la, -85, 85))))
        return m, np.clip(1 - fr / (1.4 / q), 0, 1).astype(np.float32) * m
    ball = ell(px, py, r)
    cv.shape(ball, rg(px + 0.05, py, r * 1.1, (0, '#5a3a30'), (0.5, '#1c2444'), (1, '#0a1230')), bevel=0.02, gloss=0, shadow=0.4, outline=0.7)
    # the core
    co = ell(px + 0.030, py + 0.010, r * 0.40)
    cv.glow(co, '#ff8a1e', 0.045, 1.2)
    cv.shape(co, rg(px, py - 0.02, r * 0.45, (0, '#fffbe0'), (0.4, '#ffd23c'), (1, '#ff7a14')), bevel=0.030, gloss=0.4, shadow=0, outline=0.4)
    # second shell, copper
    m, e = done(0.80, (45, 22.5, 0, -22.5, 0, -22.5, 22.5, 45))
    cv.shape(m, lg((px - r, py - r), (px + r * 0.5, py + r), (0, '#ffb878'), (0.5, '#c86a34'), (1, '#6a2c14')), bevel=0.010, gloss=0.5, shadow=0.45, outline=0.8)
    cv.mul(e, 0.45)
    # ribs of the outer shell
    gm = graticule(globe_map(px, py, r * 0.985, 0, 20)[1], 0.0105, 22.5, 22.5)
    cv.shape(gm * ball, '#c4d2e2', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.6, ow=0.006)
    cv.shape(ring(px, py, r * 0.985, r * 0.985, 0.014), '#c4d2e2', bevel=0.005, gloss=0.6, shadow=0, outline=0.6)
    # outer shell with land and sea
    m, e = done(1.0, (22.5, 0, -22.5, 0, -22.5, 0, 22.5, 0))
    lo, la = lonlat(1.0)
    n = noise(cv.rng, 4.2, 3)
    land = np.clip((n - 0.50) * 22, 0, 1)
    ice = np.clip((la - 58 + (n - 0.5) * 30) / 4, 0, 1)
    srf = lerp(C('#1f7ae0'), C('#48b0ff'), np.clip((n - 0.30) * 3, 0, 1))
    srf = srf * (1 - land[..., None]) + lerp(C('#e8d48a'), C('#38a848'), np.clip((n - 0.535) * 26, 0, 1)) * land[..., None]
    srf = srf * (1 - ice[..., None]) + C('#ffffff') * ice[..., None]
    cv.shape(m, srf.astype(np.float32), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.85)
    lit = np.clip(1.10 - 0.95 * np.hypot(dx + 0.38, dy + 0.42), 0, 1)
    cv.add('#ffffff', (m * lit ** 3 * 0.45).astype(np.float32))
    cv.mul((m * np.clip(np.hypot(dx + 0.25, dy + 0.30) - 0.62, 0, 1)).astype(np.float32), 0.85)
    cv.mul(e, 0.34)
    cv.mul(np.clip(blur(m, 0.007) - m, 0, 1) * ball, 0.55)
    cv.add('#ffffff', np.clip(m - shift(m, -0.006, 0.0), 0, 1) * 0.55)
    # --- scaffold
    ye = '#ffc02a'
    sc = union(*[rect(x - 0.0085, y0, x + 0.0085, 0.720) for x, y0 in ((0.752, 0.200), (0.842, 0.105), (0.925, 0.200))])
    for y in (0.320, 0.450, 0.580):
        sc = union(sc, line([(0.752, y + 0.128), (0.842, y)], 0.010), line([(0.925, y + 0.128), (0.842, y)], 0.010))
    sc = union(sc, line([(0.752, 0.325), (0.842, 0.205)], 0.010), line([(0.925, 0.325), (0.842, 0.205)], 0.010))
    cv.shape(sc, ye, bevel=0.005, gloss=0.6, shadow=0.35, outline=0.75, ow=0.009)
    for y in (0.320, 0.450, 0.580):
        cv.shape(rect(0.700, y - 0.009, 0.950, y + 0.012), '#b8743a', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.65, ow=0.008)
    cv.shape(union(line([(0.560, 0.118), (0.905, 0.118)], 0.018), line([(0.842, 0.072), (0.640, 0.112)], 0.009)), ye, bevel=0.006, gloss=0.6, shadow=0.3, outline=0.7, ow=0.009)
    cv.shape(rect(0.868, 0.108, 0.912, 0.160), '#4a5a72', bevel=0.010, gloss=0.4, shadow=0.3)
    cv.over('#101a30', line([(0.622, 0.122), (0.622, 0.190)], 0.008))
    f = T(0.622, 0.222, 0)
    pl = CU(f, [(-0.050, -0.030), (0.0, -0.042), (0.052, -0.026), (0.058, 0.026), (0.004, 0.016), (-0.052, 0.024)], 3)
    cv.shape(pl, '#3fae5a', bevel=0.010, gloss=0.5, shadow=0.45, outline=0.8)
    cv.over('#2f86dc', pl * (XN + (YN - 0.22) * 0.6 > 0.632).astype(np.float32) * 0.9)
    # --- desk lamp
    cv.add('#ffe2a0', blur(poly([(0.215, 0.215), (0.300, 0.150), (0.900, 0.560), (0.330, 0.720)]), 0.012) * np.clip(1 - np.hypot(XN - 0.25, YN - 0.18) / 0.75, 0, 1) * 0.42)
    red = '#f0502a'
    cv.shape(ell(0.140, 0.725, 0.072, 0.020), red, bevel=0.012, gloss=0.6, shadow=0.45)
    cv.shape(union(line([(0.140, 0.715), (0.098, 0.420)], 0.018), line([(0.098, 0.420), (0.215, 0.165)], 0.018)), '#dfe8f0', bevel=0.007, gloss=0.8, shadow=0.35, outline=0.7)
    cv.shape(ell(0.098, 0.420, 0.024), red, bevel=0.010, gloss=0.7, shadow=0.25)
    f = T(0.215, 0.160, -40)
    cv.shape(EL(f, 0.074, 0.0, 0.016, 0.076), '#fff4c8', bevel=0.004, gloss=0, shadow=0, outline=0.5)
    cv.shape(CU(f, [(-0.060, -0.020), (-0.030, -0.034), (0.030, -0.066), (0.074, -0.080), (0.080, 0.0), (0.074, 0.080), (0.030, 0.066), (-0.030, 0.034), (-0.060, 0.020)], 4), red, bevel=0.030, gloss=0.8, shadow=0.35)
    cv.over('#fffbe4', EL(f, 0.078, 0.0, 0.012, 0.064))
    cv.glow(EL(f, 0.080, 0.0, 0.012, 0.060), '#ffe08a', 0.030, 1.2)
    # --- pencil
    f = T(0.800, 0.905, 14)
    cv.shape(PO(f, [(-0.110, -0.017), (0.105, -0.017), (0.105, 0.017), (-0.110, 0.017)]), '#ffc02a', bevel=0.008, gloss=0.5, shadow=0.45)
    cv.shape(PO(f, [(-0.108, -0.017), (-0.108, 0.017), (-0.158, 0.0)]), '#f4d8a8', bevel=0.005, gloss=0.1, shadow=0.3)
    cv.over('#20242c', PO(f, [(-0.142, -0.006), (-0.142, 0.006), (-0.160, 0.0)]))
    cv.shape(PO(f, [(0.095, -0.018), (0.128, -0.018), (0.128, 0.018), (0.095, 0.018)]), '#ff7a7a', bevel=0.006, gloss=0.4, shadow=0.1)
    return fin(cv, 'steel')


# =================================================================================================== 28  consciousness backup vault
PROFILE = [(0.00, -0.50), (0.17, -0.475), (0.295, -0.385), (0.365, -0.255), (0.385, -0.135), (0.372, -0.075), (0.350, -0.030), (0.392, 0.040), (0.462, 0.112), (0.448, 0.140), (0.382, 0.152), (0.378, 0.172), (0.408, 0.202), (0.392, 0.222),
           (0.362, 0.230), (0.392, 0.246), (0.392, 0.272), (0.352, 0.296), (0.360, 0.340), (0.345, 0.392), (0.275, 0.420), (0.170, 0.390), (0.095, 0.400), (0.062, 0.470), (0.075, 0.580), (0.180, 0.660), (0.330, 0.720), (0.33, 0.90), (-0.60, 0.90),
           (-0.55, 0.74), (-0.38, 0.665), (-0.245, 0.590), (-0.225, 0.450), (-0.270, 0.310), (-0.390, 0.160), (-0.440, -0.030), (-0.415, -0.220), (-0.315, -0.390), (-0.165, -0.480)]


def dots(items, cv, col, core='#ffffff', g=0.9):
    m = Z()
    k = Z()
    for x, y, r in items:
        if 0.02 < x < 0.98 and 0.02 < y < 0.98:
            m = np.maximum(m, ell(x, y, r))
            k = np.maximum(k, ell(x, y, r * 0.50))
    cv.glow(m, col, 0.010, g)
    cv.over(col, m)
    cv.over(core, k)


@reg
def consciousness_backup_vault():
    """a person made of light blows over, grain by grain, into a cube of crystal"""
    cv = Canvas(7164)
    cv.fill(rg(0.42, 0.42, 0.90, (0, '#0c3a5c'), (0.45, '#06182c'), (1, '#010308')))
    for i, (x, y, q) in enumerate(((0.620, 0.150, 0.040), (0.735, 0.150, 0.040), (0.850, 0.150, 0.040), (0.620, 0.275, 0.040), (0.735, 0.275, 0.040), (0.850, 0.275, 0.040), (0.850, 0.400, 0.040))):       # those who are stored already
        d = 0.55
        cv.over('#2a8ab0', poly([(x - q, y - q * 0.45), (x, y - q), (x + q, y - q * 0.45), (x + q, y + q * 0.55), (x, y + q * 1.1), (x - q, y + q * 0.55)]) * 0.28)
        cv.over('#7ae0ff', union(line([(x - q, y - q * 0.45), (x, y + q * 0.10), (x + q, y - q * 0.45)], 0.005), line([(x, y + q * 0.10), (x, y + q * 1.1)], 0.005)) * 0.40)
        cv.over('#aef0ff', ell(x, y + q * 0.1, 0.009) * d)
    cv.over(lg((0, 0.86), (0, 1.0), (0, '#0e3048'), (1, '#02060c')), band(0.862, 1.1))
    f = T(0.350, 0.440, 0, 0.665)
    g_ = lambda u, v: f(-u, v)                                               # looks to the left
    out = [g_(*p) for p in PROFILE]
    m = KP.curve_m(out, 4)
    fade = np.clip((0.560 - XN) / 0.30, 0, 1)
    cv.over(lg((0.05, 0), (0.60, 0), (0, '#2a9ad8'), (0.5, '#12508a'), (1, '#0a2a4c')), m * (0.25 + 0.60 * fade))
    cv.add('#48c8ff', np.clip(m - blur(m, 0.030), 0, 1) * fade * 0.9)
    # clear line of the face
    face = [out[i % len(out)] for i in range(0, 26)]
    ln = KP.tube(face, [0.004] + [0.0135] * 24 + [0.004], 0.0)
    cv.glow(ln, '#38c8ff', 0.016, 1.1)
    cv.over('#c8f6ff', ln)
    ey = KP.tube([g_(0.215, -0.060), g_(0.265, -0.040), g_(0.315, -0.055)], [0.008, 0.014, 0.008])                              # the closed eye
    cv.over('#c8f6ff', ey)
    # the grains of the head
    items = []
    st = 0.031
    for i in range(int(0.72 / st)):
        for j in range(int(0.84 / st)):
            x = 0.04 + i * st + (st / 2 if j % 2 else 0) + float(cv.rng.uniform(-0.006, 0.006))
            y = 0.09 + j * st + float(cv.rng.uniform(-0.006, 0.006))
            xi, yi = int(np.clip((x * (_P.U - 1) + _P.X0), 0, m.shape[1] - 1)), int(np.clip(y * (_P.U - 1), 0, m.shape[0] - 1))
            if m[yi, xi] > 0.5:
                w = np.clip((x - 0.30) / 0.32, 0, 1)
                x2 = x + w * float(cv.rng.random()) ** 2 * 0.11
                y2 = y - w * float(cv.rng.random()) ** 2 * 0.08
                items.append((x2, y2, float(cv.rng.uniform(0.0060, 0.0100)) * (1 - 0.25 * w)))
    dots(items, cv, '#5ad4ff', g=0.5)
    # the stream
    P = np.array([(0.470, 0.300), (0.660, 0.120), (0.860, 0.300), (0.755, 0.560)])
    fl = []
    for i in range(150):
        t = float(cv.rng.random()) ** 0.9
        b = (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]
        sp = 0.090 * (1 - t) ** 0.8 + 0.018
        fl.append((float(b[0] + cv.rng.normal(0, sp * 0.55)), float(b[1] + cv.rng.normal(0, sp * 0.55)), float(cv.rng.uniform(0.0055, 0.0110))))
    c = [tuple(float(v) for v in ((1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3])) for t in np.linspace(0, 1, 18)]
    cv.add('#1a90e0', blur(KP.tube(c, [0.14] + [0.09] * 16 + [0.05]), 0.030) * 0.55)
    dots(fl, cv, '#7ae4ff', g=0.7)
    # the crystal cube
    x, y, q = 0.748, 0.700, 0.172
    A, B, C_, D = (x, y - q), (x + q, y - q * 0.50), (x, y), (x - q, y - q * 0.50)
    E, F, G = (x - q, y + q * 0.52), (x, y + q * 1.04), (x + q, y + q * 0.52)
    cube = poly([A, B, G, F, E, D])
    cv.shape(poly([(x - 0.150, 0.860), (x, 0.795), (x + 0.150, 0.860), (x + 0.175, 0.925), (x, 0.985), (x - 0.175, 0.925)]), '#1c3850', bevel=0.014, gloss=0.6, shadow=0.4)
    halo(cv, x, y, 0.33, '#2ab8ff', 0.75, 1.7)
    cv.shape(cube, rg(x, y, q * 1.15, (0, '#7ae8ff'), (0.45, '#1a78b4'), (1, '#0a2c50')), bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5)
    cv.add('#c8f4ff', poly([A, B, C_, D]) * 0.26)
    cv.mul(poly([C_, B, G, F]), 0.22)
    h = T(x - 0.006, y + 0.012, 0, 0.225)
    mini = CU(lambda u, v: h(-u, v), [p for p in PROFILE if p[1] < 0.62] + [], 3)
    cv.glow(mini, '#b8f6ff', 0.016, 0.9)
    cv.over('#e8fdff', mini * 0.92)
    cv.over('#a8ecff', line([(x, y - q), (x, y + 0.02 * q)], 0.004) * 0.0)
    ed = union(line([A, B, G, F, E, D, A], 0.012), line([D, C_, B], 0.010), line([C_, F], 0.010))
    cv.glow(ed, '#4ad0ff', 0.010, 0.8)
    cv.over('#e4fbff', ed)
    cv.over('#ffffff', poly([(D[0] + 0.020, D[1] + 0.028), (D[0] + 0.052, D[1] + 0.044), (D[0] + 0.052, D[1] + 0.135), (D[0] + 0.020, D[1] + 0.119)]) * 0.45)
    for a, b, r in ((A[0], A[1], 0.050), (B[0], B[1], 0.038)):
        cv.over('#ffffff', star(a, b, r, 4, 0.13, soft=1.0))
    return fin(cv, 'steel')


# =================================================================================================== 29  post-scarcity commons
def open_hand(cv, x, y, s, ang, skin, th=1, cuff=None, seam=None, arm=0.95):
    """an open hand, its palm to the viewer, fingers up; (x, y) middle of the palm, s ~ height of the hand; th = side of the thumb"""
    f0 = T(x, y, ang, s)
    f = lambda u, v: f0(u * th, v)
    pal = lighten(skin, 0.14)
    lnc = 0.5
    cv.shape(TB(f, [(0.0, arm), (0.0, 0.55), (0.0, 0.25)], (0.40, 0.36, 0.42), s), skin, bevel=0.10 * s, gloss=0.2, shadow=0.35, outline=0.65, ow=0.010)
    if cuff is not None:
        cv.shape(TB(f, [(0.0, arm + 0.35), (0.0, 0.62)], (0.66, 0.54), s), cuff, bevel=0.09 * s, gloss=0.2, shadow=0.4, outline=0.65, ow=0.010)
    cv.shape(TB(f, [(0.10, 0.26), (0.36, 0.06), (0.50, -0.20)], (0.27, 0.20, 0.140), s), pal, bevel=0.06 * s, gloss=0.25, shadow=0.30, outline=0.65, ow=0.010)
    for u0, u1, L, w in ((-0.215, -0.330, 0.47, 0.145), (-0.075, -0.115, 0.590, 0.160), (0.075, 0.085, 0.620, 0.163), (0.215, 0.275, 0.545, 0.158)):
        cv.shape(TB(f, [(u0, -0.06), (0.5 * (u0 + u1), -0.10 - L * 0.5), (u1, -0.10 - L)], (w, w * 0.98, w * 0.80), s), pal, bevel=0.05 * s, gloss=0.25, shadow=0.28, outline=0.65, ow=0.010)
        for t in (0.34, 0.64):
            a, b = u0 + (u1 - u0) * t, -0.10 - L * t
            cv.mul(TB(f, [(a - w * 0.36, b), (a + w * 0.36, b)], (0.022, 0.022), s), 0.30 * lnc * 2 if seam is None else 0.0)
            if seam is not None:
                cv.over(seam, TB(f, [(a - w * 0.50, b), (a + w * 0.50, b)], (0.040, 0.040), s) * 0.9)
    pm = CU(f, [(-0.285, -0.12), (-0.15, -0.185), (0.0, -0.200), (0.15, -0.190), (0.290, -0.12), (0.300, 0.08), (0.235, 0.32), (0.0, 0.41), (-0.225, 0.33), (-0.300, 0.10)], 5)
    cv.shape(pm, pal, bevel=0.10 * s, gloss=0.2, shadow=0.12, outline=0.40, ow=0.007)
    if seam is None:
        cv.mul(union(TB(f, [(-0.25, 0.02), (-0.08, -0.055), (0.14, -0.09)], (0.014, 0.026, 0.014), s), TB(f, [(0.255, -0.045), (0.06, 0.06), (0.03, 0.33)], (0.014, 0.028, 0.014), s)), 0.42)
    return pm


def violin(cv, f, s, col='#b8481a'):
    half = [(0.0, -0.300), (-0.105, -0.285), (-0.160, -0.205), (-0.140, -0.110), (-0.092, -0.050), (-0.098, 0.010), (-0.165, 0.065), (-0.200, 0.165), (-0.165, 0.270), (-0.075, 0.312), (0.0, 0.318)]
    body = CU(f, half + [(-u, v) for u, v in reversed(half[1:-1])], 5)
    cv.shape(TB(f, [(0, -0.66), (0, -0.20)], (0.052, 0.060), s), darken(col, 0.25), bevel=0.012, gloss=0.5, shadow=0.3, outline=0.7, ow=0.008)
    for g, v in ((-1, -0.655), (1, -0.655), (-1, -0.600), (1, -0.600)):
        cv.shape(TB(f, [(0, v), (g * 0.085, v - 0.012)], (0.030, 0.042), s), '#2a1a14', bevel=0.005, gloss=0.5, shadow=0.15, outline=0.5, ow=0.006)
    cv.shape(EL(f, 0.0, -0.710, 0.052, 0.050), darken(col, 0.15), bevel=0.012, gloss=0.6, shadow=0.2, outline=0.7, ow=0.008)
    cv.over('#4a1a0a', EL(f, 0.0, -0.710, 0.020))
    cv.shape(body, rg(*f(-0.06, 0.02), 0.34 * s, (0, '#ffb050'), (0.55, col), (1, darken(col, 0.45))), bevel=0.030, gloss=0.8, shadow=0.45, outline=0.8, ow=0.011)
    for g in (-1, 1):
        cv.over('#2a0e06', TB(f, [(g * 0.082, -0.030), (g * 0.066, 0.040), (g * 0.100, 0.110)], (0.026, 0.017, 0.026), s, 0.3))
    cv.shape(PO(f, [(-0.021, -0.64), (0.021, -0.64), (0.034, -0.060), (-0.034, -0.060)]), '#1c1412', bevel=0.007, gloss=0.6, shadow=0.25, outline=0.5, ow=0.006)
    cv.shape(CU(f, [(-0.026, 0.130), (0.026, 0.130), (0.044, 0.265), (0.0, 0.292), (-0.044, 0.265)], 3), '#1c1412', bevel=0.008, gloss=0.6, shadow=0.25, outline=0.5, ow=0.006)
    cv.shape(PO(f, [(-0.054, 0.052), (0.054, 0.052), (0.044, 0.078), (-0.044, 0.078)]), '#f4d8a0', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.6, ow=0.006)
    cv.over('#fff4d8', union(*[line([f(u * 0.6, -0.63), f(u, 0.14)], 0.0052) for u in (-0.018, -0.006, 0.006, 0.018)]) * 0.9)


@reg
def post_scarcity_commons():
    """bread, a violin, a shoe: the niche in the wall gives them away"""
    cv = Canvas(7165)
    cv.fill(lg((0, 0), (1, 1), (0, '#b8743a'), (0.5, '#8a4e24'), (1, '#4a2410')))
    for j in range(8):                                                       # blocks of the wall
        y = 0.02 + j * 0.135
        cv.mul(line([(-0.1, y), (1.1, y)], 0.010), 0.38)
        cv.add('#ffd8a0', line([(-0.1, y + 0.010), (1.1, y + 0.010)], 0.005) * 0.18)
        for i in range(6):
            x = -0.05 + i * 0.24 + (0.12 if j % 2 else 0)
            cv.mul(line([(x, y), (x, y + 0.135)], 0.010), 0.38)
    tone(cv, np.ones_like(XN), 0.22, 16)
    ar = lambda d, yb: union(ell(0.5, 0.395, 0.385 + d, 0.310 + d), rect(0.115 - d, 0.395, 0.885 + d, yb)) * band(-1, yb)
    cv.shape(ar(0.052, 0.690), lg((0.1, 0.05), (0.9, 0.7), (0, '#ffe8b8'), (0.5, '#e0a860'), (1, '#9a5c28')), bevel=0.020, gloss=0.3, shadow=0.45)
    for a in range(195, 346, 15):                                            # wedge stones
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv.mul(line([(0.5 + 0.385 * c, 0.395 + 0.310 * s_), (0.5 + 0.44 * c, 0.395 + 0.365 * s_)], 0.008), 0.42)
    inn = ar(0.0, 0.670)
    cv.shape(inn, rg(0.5, 0.36, 0.47, (0, '#fffbe0'), (0.40, '#ffe07a'), (0.75, '#ffb62e'), (1, '#e07a14')), bevel=0.030, depth=-0.9, gloss=0, shadow=0, outline=0.7)
    cv.glow(inn, '#ffb040', 0.050, 0.55)
    for a in range(8):                                                       # soft rays inside
        w = math.radians(200 + a * 20)
        cv.add('#ffffff', blur(poly([(0.5, 0.40), (0.5 + 0.55 * math.cos(w - 0.05), 0.40 + 0.55 * math.sin(w - 0.05)), (0.5 + 0.55 * math.cos(w + 0.05), 0.40 + 0.55 * math.sin(w + 0.05))]), 0.006) * inn * 0.16)
    # --- the violin in the middle
    halo(cv, 0.5, 0.36, 0.30, '#ffffff', 0.45)
    f = T(0.508, 0.455, -9, 0.505)
    violin(cv, f, 0.505)
    # --- the loaf
    f = T(0.262, 0.410, 14, 1.0)
    gl = CU(f, [(-0.118, 0.020), (-0.112, -0.038), (-0.060, -0.074), (0.010, -0.080), (0.078, -0.066), (0.118, -0.026), (0.116, 0.030), (0.070, 0.062), (0.0, 0.066), (-0.080, 0.058)], 6)
    cv.shape(gl, lg(f(0, -0.08), f(0, 0.07), (0, '#ffc060'), (0.45, '#d87a24'), (1, '#8a3e10')), bevel=0.036, gloss=0.35, shadow=0.40, outline=0.75)
    for u in (-0.064, -0.004, 0.056):
        cv.shape(CU(f, [(u - 0.026, 0.004), (u - 0.004, -0.032), (u + 0.030, -0.062), (u + 0.024, -0.030), (u + 0.002, 0.004), (u - 0.018, 0.018)], 4), '#ffe6b0', bevel=0.006, gloss=0.1, shadow=0.1, outline=0.4, ow=0.006)
    # --- the shoe
    f = T(0.752, 0.425, 10, 1.0)
    red = '#e83828'
    up = CU(f, [(0.098, -0.092), (0.034, -0.096), (0.006, -0.040), (-0.048, -0.016), (-0.108, 0.004), (-0.124, 0.036), (-0.080, 0.050), (0.040, 0.050), (0.112, 0.048), (0.110, -0.020)], 6)
    cv.shape(up, red, bevel=0.024, gloss=0.5, shadow=0.40, outline=0.75)
    cv.shape(CU(f, [(-0.126, 0.036), (-0.118, 0.008), (-0.086, 0.000), (-0.070, 0.028), (-0.074, 0.048)], 4), '#fff8ec', bevel=0.010, gloss=0.5, shadow=0, outline=0.5, ow=0.007)
    cv.shape(CU(f, [(-0.134, 0.040), (0.0, 0.046), (0.120, 0.040), (0.122, 0.070), (0.0, 0.076), (-0.126, 0.072)], 4), '#fff8ec', bevel=0.010, gloss=0.5, shadow=0.3, outline=0.7)
    cv.shape(EL(f, 0.066, -0.090, 0.034, 0.012), '#6a140e', bevel=0.005, gloss=0, shadow=0, outline=0.5, ow=0.006)
    for t in (0.0, 0.33, 0.66):
        a = (0.014 - 0.058 * t, -0.046 + 0.030 * t)
        cv.over('#fff8ec', line([f(a[0] - 0.010, a[1] - 0.014), f(a[0] + 0.030, a[1] + 0.022)], 0.011))
    cv.over('#fff8ec', TB(f, [(0.050, 0.030), (0.074, -0.012), (0.106, -0.016)], (0.016, 0.018, 0.010)))
    # --- sill and hands
    cv.shape(rrect(0.030, 0.668, 0.970, 0.728, 0.010), lg((0, 0.66), (0, 0.73), (0, '#ffe8b8'), (1, '#b87a3a')), bevel=0.014, gloss=0.3, shadow=0.5)
    open_hand(cv, 0.272, 0.812, 0.300, -8, '#e8ac80', th=-1, cuff='#2a7a8a')
    open_hand(cv, 0.728, 0.812, 0.300, 8, '#8a5634', th=1, cuff='#d8d0f0')
    cv.add('#ffc050', np.clip(1 - np.hypot(XN - 0.5, YN - 0.55) / 0.42, 0, 1) * band(0.52, 1.0) * 0.22)
    return fin(cv, 'steel')


# =================================================================================================== 30  Sol administration
@reg
def sol_administration_uplink():
    """a courthouse of the whole solar system: the sun sits in the pediment"""
    cv = Canvas(7166)
    cv.fill(lg((0, 0), (0, 1), (0, '#050b28'), (0.55, '#163070'), (1, '#3a62ac')))
    K.stars(cv, 70, region=lambda x, y: y < 0.55)
    gold = '#ffc83c'
    mb = lambda x0, x1: lg((x0, 0), (x1, 0), (0, '#fffdf4'), (0.45, '#efe4cc'), (0.8, '#b8a888'), (1, '#8a7c70'))
    # hall behind the columns
    cv.over(lg((0, 0.55), (0, 0.90), (0, '#0a1540'), (1, '#1c3478')), rect(0.090, 0.540, 0.910, 0.900))
    dr = rrect(0.436, 0.625, 0.564, 0.900, 0.010)
    cv.glow(dr, '#ffb83c', 0.040, 1.0)
    cv.over(lg((0, 0.62), (0, 0.90), (0, '#ffe08a'), (1, '#fff8dc')), dr)
    cv.over('#c87a1e', line([(0.5, 0.630), (0.5, 0.900)], 0.010))
    # steps
    for y, x0 in ((0.876, 0.070), (0.912, 0.025), (0.950, -0.05)):
        cv.shape(rect(x0, y, 1 - x0, y + 0.060), lg((0, y), (0, y + 0.042), (0, '#fffaf0'), (0.35, '#d8ccb8'), (1, '#94887c')), bevel=0.008, gloss=0.2, shadow=0.35, outline=0.6)
    # columns
    for x in (0.120, 0.250, 0.380, 0.620, 0.750, 0.880):
        sh = poly([(x - 0.036, 0.585), (x + 0.036, 0.585), (x + 0.044, 0.860), (x - 0.044, 0.860)])
        cv.shape(sh, mb(x - 0.044, x + 0.044), bevel=0.014, gloss=0.3, shadow=0.45, outline=0.7)
        for u in (-0.020, 0.000, 0.020):
            cv.mul(line([(x + u * 0.85, 0.600), (x + u, 0.850)], 0.0075), 0.40)
        cv.shape(union(rrect(x - 0.052, 0.852, x + 0.052, 0.880, 0.006)), '#e8dcc4', bevel=0.008, gloss=0.3, shadow=0.3)
        cv.shape(union(poly([(x - 0.036, 0.592), (x + 0.036, 0.592), (x + 0.056, 0.560), (x - 0.056, 0.560)])), gold, bevel=0.009, gloss=0.8, shadow=0.3)
    # entablature
    cv.shape(rect(0.062, 0.494, 0.938, 0.565), lg((0, 0.49), (0, 0.565), (0, '#fffaf0'), (0.6, '#e4d8c0'), (1, '#a89c88')), bevel=0.010, gloss=0.3, shadow=0.45)
    cv.over('#c8982a', rect(0.075, 0.540, 0.925, 0.551))
    for k in range(25):
        x = 0.086 + k * 0.0345
        cv.mul(rect(x, 0.505, x + 0.016, 0.527), 0.32)
    # pediment
    tri = poly([(0.5, 0.088), (0.985, 0.464), (0.985, 0.505), (0.015, 0.505), (0.015, 0.464)])
    cv.shape(tri, lg((0.2, 0.1), (0.8, 0.5), (0, '#fffdf6'), (0.5, '#efe2c8'), (1, '#b4a48a')), bevel=0.020, gloss=0.3, shadow=0.5)
    inn = poly([(0.5, 0.160), (0.872, 0.449), (0.128, 0.449)])
    cv.shape(inn, rg(0.5, 0.36, 0.40, (0, '#3a62d0'), (0.5, '#16308a'), (1, '#081650')), bevel=0.018, depth=-1.0, gloss=0, shadow=0, outline=0.8)
    sx, sy = 0.5, 0.356

    def relief():
        halo(cv, sx, sy, 0.26, '#ffb02a', 0.75, 1.6)
        for r in (0.112, 0.168, 0.230, 0.300):
            cv.shape(ring(sx, sy, r, r, 0.0120), gold, bevel=0.004, gloss=0.7, shadow=0.35, outline=0.5, ow=0.006)
        for a in range(0, 360, 30):                                          # rays of the sun
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            L = 0.100 if a % 60 == 0 else 0.086
            cv.over('#ffe07a', poly([(sx + 0.054 * c - 0.014 * s_, sy + 0.054 * s_ + 0.014 * c), (sx + 0.054 * c + 0.014 * s_, sy + 0.054 * s_ - 0.014 * c), (sx + L * c, sy + L * s_)]))
        cv.shape(ell(sx, sy, 0.060), rg(sx - 0.02, sy - 0.02, 0.085, (0, '#fffbe0'), (0.45, '#ffd84a'), (1, '#f09a14')), bevel=0.026, gloss=0.8, shadow=0.35)
        for r, a, q, c in ((0.112, 148, 0.017, '#ffe9c0'), (0.112, 20, 0.015, '#e8a868'), (0.168, 172, 0.023, '#48a8ff'), (0.168, -52, 0.018, '#ff6a3c'), (0.230, 24, 0.036, '#f4b878'), (0.300, 163, 0.028, '#ffe08a')):
            x, y = sx + r * math.cos(math.radians(a)), sy + r * math.sin(math.radians(a))
            cv.shape(ell(x, y, q), c, bevel=q * 0.7, gloss=0.8, shadow=0.45, outline=0.7, ow=0.007)
            if q == 0.036:
                cv.over('#a85a2a', union(*[ell(x, y, q) * band(y + d, y + d + 0.007) for d in (-0.016, 0.000, 0.014)]) * 0.75)
            if q == 0.028:
                cv.shape(rot(ring(x, y, q * 1.65, q * 0.48, 0.009), 14, x, y), '#fff0c0', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005)
    layer(cv, relief, inn)
    # the dish on the roof that talks to all of them
    cv.glow(ell(0.5, 0.090, 0.022), '#ffe08a', 0.024, 1.1)
    cv.shape(ell(0.5, 0.090, 0.025), '#ffe89a', bevel=0.010, gloss=0.9, shadow=0.1)
    return fin(cv, 'steel')


# =================================================================================================== 31  total history archive
@reg
def total_history_archive():
    """down the well of all books; somebody is still sorting"""
    cv = Canvas(7167)
    cx, cy = 0.455, 0.545
    R0, q = 0.98, 0.640
    r = np.hypot(XN - cx, YN - cy) + 1e-6
    th = np.arctan2(YN - cy, XN - cx) / (2 * math.pi) + 0.5
    k = np.log(r / R0) / math.log(q)
    kk = np.clip(np.floor(k), 0, 6).astype(int)
    f = k - np.floor(k)
    pal = np.array([C(c) for c in ('#c8402a', '#2f7488', '#eaa42e', '#5a8a3c', '#8a3a5a', '#f4dca4', '#a85a26', '#245468', '#d8702a', '#7a2a1c')])
    N = 56
    tab = cv.rng.integers(0, len(pal), (7, 2, N))
    hts = cv.rng.uniform(0.02, 0.36, (7, 2, N))
    img = np.zeros(XN.shape + (3,), np.float32) if XN.shape == YN.shape else np.zeros(np.broadcast(XN, YN).shape + (3,), np.float32)
    img[:] = C('#3a1e0e')
    off = np.array([0.0, 0.31, 0.62, 0.17, 0.48, 0.05, 0.77])[kk] / N
    u = (th + off) * N
    i = np.floor(u).astype(int) % N
    fr = u - np.floor(u)
    edge = np.minimum(fr, 1 - fr) * 2 * math.pi * r / N
    for sh_, (f0, f1) in enumerate(((0.10, 0.41), (0.46, 0.76))):
        g = (f - f0) / (f1 - f0)
        inb = (g > 0) & (g < 1)
        bk = inb & (g > hts[kk, sh_, i])
        col = pal[tab[kk, sh_, i]] * (0.80 + 0.35 * np.sin(np.clip(fr, 0, 1) * math.pi))[..., None]
        img = np.where(bk[..., None], col, img)
        lab = bk & (g > 0.62) & (g < 0.74)
        img = np.where((lab & (tab[kk, sh_, i] % 2 == 0))[..., None], C('#ffe6a0'), img)
        img = np.where((inb & (edge < 0.0022))[..., None], img * 0.35, img)
    wood = C('#d08a3c')
    for a, b, c, w in ((0.0, 0.10, '#1e0e06', 1), (0.41, 0.46, '#b87432', 1), (0.76, 0.80, '#8a5020', 1), (0.80, 0.955, '#e8a850', 1)):
        img = np.where(((f >= a) & (f < b))[..., None], C(c), img)
    up = (np.abs(((th + 0.013) * 8) - np.round((th + 0.013) * 8)) / 8 * 2 * math.pi * r < 0.008 + 0.012 * r) & (f < 0.78)                                    # uprights of the shelves
    img = np.where(up[..., None], wood * 0.9, img)
    boards = (np.abs(u * 0.5 - np.round(u * 0.5)) * 4 * math.pi * r / N < 0.0022) & (f >= 0.80) & (f < 0.955)
    img = np.where(boards[..., None], img * 0.62, img)
    img = np.where((f >= 0.955)[..., None], C('#fff0b0'), img)                # rail
    # light: from the bottom of the well, and a lamp over each gallery
    lig = 0.50 + 0.75 * np.exp(-(r / 0.34) ** 2) + 0.18 * np.clip((0.55 - YN), 0, 1)
    lig = lig * (0.62 + 0.38 * np.clip(f / 0.22, 0, 1))
    img = img * lig[..., None] * np.array([1.08, 0.98, 0.82], np.float32)
    cv.img = np.clip(img, 0, 1).astype(np.float32)
    rk = [R0 * q ** j for j in range(1, 6)]
    for j, x in enumerate(rk[:4]):                                           # relief of the galleries
        m = ring(cx, cy, x * 1.012, x * 1.012, 0.030 * x + 0.004)
        cv.shape(m, '#ffd070', bevel=0.006 * (1 - 0.15 * j), gloss=0.7, shadow=0.35, outline=0.6, ow=0.008)
        for a in range(0, 360, 15):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            cv.over('#7a4416', line([(cx + x * 1.03 * c, cy + x * 1.03 * s_), (cx + x * 1.10 * c, cy + x * 1.10 * s_)], 0.010 * x / rk[0] + 0.002) * 0.7)
    cr = rk[4]
    halo(cv, cx, cy, 0.40, '#ffc040', 0.85, 1.7)
    cv.over(rg(cx, cy, rk[3], (0, '#ffffff'), (0.55, '#fff4c0'), (1, '#ffd060')), blur(ell(cx, cy, rk[3] * 0.82), 0.012))
    cv.over('#ffb838', star(cx, cy, cr * 0.95, 8, 0.42, soft=1.0) * 0.55)
    # --- ladder and archivist, upper right: up is outward there
    f_ = T(0.728, 0.288, -33, 1.0)
    for g in (-1, 1):
        cv.shape(line([f_(g * 0.050 + 0.006, 0.212), f_(g * 0.044 + 0.006, -0.360)], 0.017), '#f4c478', bevel=0.007, gloss=0.4, shadow=0.55, outline=0.8)
    for v in np.arange(-0.330, 0.200, 0.052):
        cv.shape(line([f_(-0.044, float(v)), f_(0.056, float(v))], 0.013), '#f4c478', bevel=0.005, gloss=0.4, shadow=0.4, outline=0.75)
    s = 0.345
    g = lambda a, b: f_(a * s, b * s)
    P = dict(h=g(-0.020, -0.300), n=g(-0.010, -0.180), p=g(0.010, 0.120), a1=[g(-0.200, -0.180), g(-0.400, -0.250)], a2=[g(0.130, -0.100), g(0.110, -0.270)], l1=[g(-0.100, 0.300), g(0.005, 0.470)], l2=[g(0.120, 0.250), g(0.060, 0.360)], dir=-1)
    KP.fig(cv, P, s, '#f6f2ea', legc='#24506a', skin='#e8b08a', feet='#3a1e10')
    vest = TB(f_, [(-0.005, -0.053), (0.002, 0.026)], (0.065, 0.067))
    cv.shape(vest, '#1f9aa0', bevel=0.016, gloss=0.4, shadow=0.15, outline=0.6, ow=0.008)
    KP.hair(cv, *g(-0.020, -0.300), s, -1, '#f4f4f8')
    bk = T(*f_(-0.160, -0.100), -33 + 14, 1.0)                                # the book in the outstretched hand
    cv.shape(PO(bk, [(-0.052, -0.040), (0.030, -0.040), (0.030, 0.034), (-0.052, 0.034)]), '#e03a28', bevel=0.010, gloss=0.5, shadow=0.45, outline=0.8)
    cv.over('#fff6dc', PO(bk, [(0.020, -0.034), (0.030, -0.034), (0.030, 0.028), (0.020, 0.028)]))
    cv.over('#ffd870', PO(bk, [(-0.038, -0.016), (0.008, -0.016), (0.008, -0.004), (-0.038, -0.004)]))
    return fin(cv, 'steel')


# =================================================================================================== 32  sapientroid civic bureau
@reg
def sapientroid_civic_bureau():
    """the oath, spoken by somebody who was manufactured"""
    from icons_r9_guard import laurel
    cv = Canvas(7169)
    cv.fill(lg((0, 0), (1, 1), (0, '#fff6d8'), (0.5, '#ffe2a4'), (1, '#d89a52')))
    # wall: pilasters and a high window on the right, a blue hanging behind the android
    for x in (0.585, 0.905):
        cv.shape(rect(x - 0.026, -0.1, x + 0.026, 0.80), lg((x - 0.03, 0), (x + 0.03, 0), (0, '#fffaf0'), (0.5, '#f4dfb8'), (1, '#c09a62')), bevel=0.012, gloss=0.2, shadow=0.35)
        cv.shape(rect(x - 0.040, 0.075, x + 0.040, 0.105), '#ffd45a', bevel=0.008, gloss=0.7, shadow=0.3)
    hang = poly([(0.060, 0.045), (0.545, 0.045), (0.545, 1.02), (0.060, 1.02)])
    cv.shape(hang, '#2a58b4', bevel=0.012, gloss=0.2, shadow=0.45)
    fo = 0.5 + 0.5 * np.sin((XN - 0.06) * 2 * math.pi / 0.081)
    cv.mul((hang * fo * np.ones_like(YN)).astype(np.float32), 0.30)
    cv.add('#a8ccff', (hang * np.clip(0.30 - fo, 0, 1) * np.ones_like(YN)).astype(np.float32) * 0.45)
    cv.shape(rect(0.045, 0.060, 0.560, 0.092), '#ffd45a', bevel=0.010, gloss=0.8, shadow=0.35)
    # the wreath
    halo(cv, 0.745, 0.205, 0.20, '#ffffff', 0.55)
    laurel(cv, 0.745, 0.330, 0.150, '#e0a020', 7)
    cv.shape(star(0.745, 0.200, 0.040, 5, 0.45), '#ffc42a', bevel=0.012, gloss=0.8, shadow=0.3)
    # --- the official
    ox, oy, hr = 0.745, 0.452, 0.080
    robe = KP.curve_m([(ox, 0.545), (ox - 0.075, 0.555), (ox - 0.150, 0.605), (ox - 0.178, 0.700), (ox - 0.180, 0.82), (ox + 0.180, 0.82), (ox + 0.178, 0.700), (ox + 0.150, 0.605), (ox + 0.075, 0.555)], 6)
    cv.shape(robe, '#8a1f3a', bevel=0.050, gloss=0.2, shadow=0.45, outline=0.7)
    cv.shape(poly([(ox - 0.034, 0.548), (ox + 0.034, 0.548), (ox + 0.048, 0.655), (ox, 0.690), (ox - 0.048, 0.655)]), '#fffaf0', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.5)
    cv.mul(union(line([(ox, 0.56), (ox, 0.68)], 0.006), line([(ox - 0.018, 0.60), (ox - 0.022, 0.665)], 0.005), line([(ox + 0.018, 0.60), (ox + 0.022, 0.665)], 0.005)), 0.3)
    sk = '#c88a5c'
    cv.shape(KP.tube([(ox, oy + hr * 0.6), (ox, oy + hr * 1.35)], [hr * 0.95, hr]), darken(sk, 0.2), bevel=0.02, gloss=0.1, shadow=0, outline=0.4)
    head_f(cv, ox, oy, hr, sk, '#d8dce4', 'bun', 1, -0.35)
    for g in (-1, 1):                                                        # spectacles
        cv.over('#2a2430', ring(ox - 0.35 * 0.24 * hr + g * 0.36 * hr, oy + 0.03 * hr, 0.25 * hr, 0.24 * hr, 0.0065))
    # --- the desk with the book
    cv.shape(rrect(0.475, 0.735, 1.10, 0.782, 0.010), lg((0, 0.73), (0, 0.79), (0, '#e8a05a'), (1, '#8a4a20')), bevel=0.014, gloss=0.5, shadow=0.45)
    cv.shape(rect(0.505, 0.780, 1.10, 1.10), lg((0.5, 0), (1.0, 0), (0, '#a05a2a'), (1, '#6a3616')), bevel=0.012, gloss=0.3, shadow=0.35)
    for x0 in (0.545, 0.750):
        cv.shape(rrect(x0, 0.820, x0 + 0.165, 0.990, 0.006), '#7a4420', bevel=0.012, depth=-0.7, gloss=0.2, shadow=0, outline=0.5)
    # --- the android
    x, base, s = 0.315, 1.150, 1.0
    wh, jt, glow = '#f8fafd', '#4a5668', '#28b8ff'
    p = lambda u, v: (x + u * s, base - v * s)
    # hips and legs
    for g in (-1, 1):
        cv.shape(KP.tube([p(g * 0.066, 0.440), p(g * 0.076, 0.300), p(g * 0.080, 0.050)], [0.128, 0.114, 0.100]), lg(p(-0.16, 0.4), p(0.16, 0.2), (0, '#5a6680'), (0.5, '#343e54'), (1, '#1c2230')), bevel=0.036, gloss=0.3, shadow=0.45, outline=0.75)
    cv.shape(KP.curve_m([p(-0.128, 0.440), p(0, 0.450), p(0.128, 0.440), p(0.118, 0.345), p(0.050, 0.300), p(0, 0.262), p(-0.050, 0.300), p(-0.118, 0.345)], 5), '#39445c', bevel=0.022, gloss=0.3, shadow=0)
    # raised arm (on the left of the picture)
    cv.shape(KP.tube([p(-0.165, 0.715), p(-0.198, 0.560)], [0.092, 0.080]), wh, bevel=0.028, gloss=0.6, shadow=0.45, outline=0.75)
    cv.shape(ell(*p(-0.198, 0.555), 0.042), jt, bevel=0.016, gloss=0.6, shadow=0.3)
    cv.shape(KP.tube([p(-0.196, 0.575), p(-0.186, 0.700)], [0.074, 0.062]), wh, bevel=0.024, gloss=0.6, shadow=0.35, outline=0.75)
    open_hand(cv, x - 0.186, base - 0.800, 0.196, 4, '#eef4fa', th=1, seam='#7a90ac', arm=0.48)
    # body
    t = torso_f(x, base, s, 0.175, 0.128, 0.135)
    cv.shape(KP.tube([p(0, 0.760), p(0, 0.850)], [0.082, 0.078]), jt, bevel=0.022, gloss=0.5, shadow=0.25)
    for v in (0.795, 0.820):
        cv.over('#a8b8cc', line([p(-0.036, v), p(0.036, v)], 0.009))
    cv.shape(t, lg(p(-0.18, 0.78), p(0.18, 0.40), (0, '#ffffff'), (0.55, '#e4ecf4'), (1, '#9cacc0')), bevel=0.060, gloss=0.6, shadow=0.45, outline=0.75)
    cv.over('#8a9cb4', union(KP.tube([p(-0.150, 0.600), p(0, 0.560), p(0.150, 0.600)], [0.009] * 3), line([p(0, 0.560), p(0, 0.37)], 0.009)) * t)
    cv.shape(KP.tube([p(-0.122, 0.362), p(0, 0.350), p(0.122, 0.362)], [0.032, 0.034, 0.032]), '#1a1e28', bevel=0.010, gloss=0.5, shadow=0.30, outline=0.6)
    cv.shape(rrect(x - 0.022, base - 0.368, x + 0.022, base - 0.332, 0.006), '#ffd45a', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.6)
    cv.glow(ell(*p(0.082, 0.655), 0.017), glow, 0.018, 1.0)
    cv.shape(ell(*p(0.082, 0.655), 0.017), '#8ae4ff', bevel=0.007, gloss=0.8, shadow=0)
    # bow tie
    bx, by = p(0, 0.735)
    cv.shape(union(poly([(bx, by), (bx - 0.066, by - 0.036), (bx - 0.066, by + 0.036)]), poly([(bx, by), (bx + 0.066, by - 0.036), (bx + 0.066, by + 0.036)])), '#e8302a', bevel=0.012, gloss=0.5, shadow=0.4, outline=0.75)
    cv.shape(rrect(bx - 0.016, by - 0.018, bx + 0.016, by + 0.018, 0.006), '#ff6a5a', bevel=0.007, gloss=0.5, shadow=0.15, outline=0.6)
    # head
    hx, hy, hr = x + 0.004, 0.262, 0.115
    hq = lambda u, v: (hx + u * hr, hy + v * hr)
    for g in (-1, 1):
        cv.shape(ell(hx + g * 1.00 * hr, hy + 0.02 * hr, 0.24 * hr, 0.34 * hr), jt, bevel=0.012, gloss=0.6, shadow=0.25)
        cv.over(glow, ell(hx + g * 1.09 * hr, hy + 0.02 * hr, 0.08 * hr, 0.18 * hr))
    hd = KP.curve_m([hq(*a) for a in ((0, -1.24), (-0.62, -1.08), (-0.99, -0.52), (-0.98, 0.10), (-0.80, 0.70), (-0.42, 1.10), (0, 1.20), (0.42, 1.10), (0.80, 0.70), (0.98, 0.10), (0.99, -0.52), (0.62, -1.08))], 6)
    cv.shape(hd, lg(hq(-1, -1), hq(1, 1), (0, '#ffffff'), (0.5, '#eef4fa'), (1, '#a4b4c8')), bevel=0.055, gloss=0.8, shadow=0.35, outline=0.75)
    sm = union(KP.tube([hq(-0.86, -0.62), hq(0, -0.80), hq(0.86, -0.62)], [0.007] * 3), KP.tube([hq(-0.92, 0.30), hq(-0.58, 0.56), hq(-0.44, 1.04)], [0.007] * 3), KP.tube([hq(0.92, 0.30), hq(0.58, 0.56), hq(0.44, 1.04)], [0.007] * 3), line([hq(0, -0.80), hq(0, -1.22)], 0.007))
    cv.over('#8a9cb4', sm * hd)
    for g in (-1, 1):
        ex, ey = hq(0.06 + g * 0.37, -0.10)
        cv.shape(ell(ex, ey, 0.225 * hr, 0.225 * hr), '#122038', bevel=0.006, gloss=0.4, shadow=0, outline=0.4, ow=0.006)
        cv.glow(ell(ex + 0.05 * hr, ey, 0.13 * hr), glow, 0.012, 0.9)
        cv.over('#38c4ff', ell(ex + 0.04 * hr, ey, 0.150 * hr))
        cv.over('#ffffff', ell(ex + 0.00 * hr, ey - 0.06 * hr, 0.055 * hr))
        cv.over('#6a7c94', KP.tube([hq(0.06 + g * 0.37 - 0.24, -0.43 - 0.045 * g), hq(0.06 + g * 0.37, -0.53), hq(0.06 + g * 0.37 + 0.24, -0.43 + 0.045 * g)], [0.006, 0.012, 0.006]))
    cv.over('#a4b4c8', KP.tube([hq(0.10, 0.12), hq(0.16, 0.30), hq(0.02, 0.33)], [0.004, 0.009, 0.007]))
    cv.over('#4a5a74', KP.tube([hq(-0.28, 0.54), hq(-0.10, 0.70), hq(0.22, 0.70), hq(0.40, 0.54)], [0.007, 0.014, 0.014, 0.007]))
    # the other hand on the book
    bkx, bky = 0.575, 0.722
    cv.shape(poly([(bkx - 0.112, bky + 0.012), (bkx - 0.080, bky - 0.030), (bkx + 0.110, bky - 0.030), (bkx + 0.135, bky + 0.012), (bkx + 0.135, bky + 0.030), (bkx - 0.112, bky + 0.030)]), '#1f4a8a', bevel=0.008, gloss=0.4, shadow=0.45)
    cv.shape(poly([(bkx - 0.098, bky + 0.004), (bkx - 0.072, bky - 0.036), (bkx + 0.104, bky - 0.036), (bkx + 0.122, bky + 0.004)]), '#fffaf0', bevel=0.005, gloss=0.1, shadow=0.1, outline=0.5)
    cv.shape(KP.tube([p(0.165, 0.715), p(0.225, 0.560)], [0.092, 0.080]), wh, bevel=0.028, gloss=0.6, shadow=0.45, outline=0.75)
    cv.shape(ell(*p(0.225, 0.552), 0.042), jt, bevel=0.016, gloss=0.6, shadow=0.3)
    cv.shape(KP.tube([p(0.222, 0.540), p(0.250, 0.470)], [0.074, 0.060]), wh, bevel=0.024, gloss=0.6, shadow=0.35, outline=0.75)
    cv.shape(KP.curve_m([(0.555, 0.665), (0.600, 0.672), (0.655, 0.700), (0.652, 0.716), (0.600, 0.718), (0.548, 0.706)], 5), '#eef4fa', bevel=0.014, gloss=0.6, shadow=0.35, outline=0.75)
    cv.over('#7a90ac', union(line([(0.612, 0.690), (0.646, 0.706)], 0.005), line([(0.602, 0.702), (0.636, 0.714)], 0.005)))
    return fin(cv, 'steel')


# =================================================================================================== 33  memetic conservatory
def leaf2(cv, x0, y0, x1, y1, w, col='#48b83a'):
    """a leaf from the foot (x0, y0) to the tip, w = half width as share of the length"""
    L = math.hypot(x1 - x0, y1 - y0)
    f = T(x0, y0, math.degrees(math.atan2(-(y1 - y0), x1 - x0)), L)
    cv.shape(CU(f, [(0, 0), (0.25, -w * 0.8), (0.55, -w), (0.85, -w * 0.42), (1, 0), (0.85, w * 0.42), (0.55, w), (0.25, w * 0.8)], 5), col, bevel=0.012, gloss=0.35, shadow=0.30, outline=0.65, ow=0.009)
    cv.over(darken(col, 0.35), CU(f, [(0, 0), (0.5, 0.0), (1, 0), (0.85, w * 0.42), (0.55, w), (0.25, w * 0.8)], 5) * 0.40)
    cv.over(lighten(col, 0.55), TB(f, [(0.04, 0), (0.88, 0)], (0.05, 0.02), L) * 0.85)


def quaver(cv, x, y, s, ang, col, pair=False):
    """a note with its head at (x, y); a pair with a beam if asked"""
    f = T(x, y, ang, s)
    hd = lambda u, v: CU(f, [(u - 0.165, v + 0.035), (u - 0.110, v - 0.085), (u + 0.060, v - 0.120), (u + 0.165, v - 0.035), (u + 0.110, v + 0.085), (u - 0.060, v + 0.120)], 5)
    if pair:
        m = union(hd(0, 0), hd(0.50, -0.05), PO(f, [(0.095, -0.03), (0.160, -0.03), (0.160, -0.82), (0.095, -0.82)]), PO(f, [(0.595, -0.08), (0.660, -0.08), (0.660, -0.87), (0.595, -0.87)]),
                  PO(f, [(0.095, -0.82), (0.660, -0.87), (0.660, -0.68), (0.095, -0.63)]))
    else:
        m = union(hd(0, 0), PO(f, [(0.095, -0.03), (0.160, -0.03), (0.160, -0.86), (0.095, -0.86)]), CU(f, [(0.130, -0.86), (0.200, -0.66), (0.390, -0.50), (0.360, -0.24), (0.300, -0.44), (0.150, -0.56)], 5))
    cv.shape(m, col, bevel=0.012, gloss=0.6, shadow=0.35, outline=0.7, ow=0.010)


@reg
def memetic_conservatory():
    """songs, plays and sayings bloom in one bed; watered twice a week"""
    cv = Canvas(7170)
    cv.fill(lg((0, 0), (0, 0.80), (0, '#9adcf0'), (0.5, '#d4f4e4'), (1, '#f4ffd8')))
    halo(cv, 0.18, 0.12, 0.65, '#ffffff', 0.55)
    # greenery outside and in the back
    for x, y, r, c in ((0.05, 0.60, 0.17, '#5cb84a'), (0.22, 0.66, 0.13, '#78cc58'), (0.95, 0.60, 0.17, '#4eae48'), (0.80, 0.66, 0.13, '#70c654'), (0.50, 0.70, 0.12, '#88d464')):
        m = union(*[ell(x + r * a, y + r * b, r * 0.62) for a, b in ((-0.5, 0.0), (0.0, -0.45), (0.5, 0.0), (0.0, 0.2))])
        cv.over(vgrad(lighten(c, 0.20), darken(c, 0.12), y - r, y + r), blur(m, 0.006) * 0.85)
    # iron arches of the glass house, one behind the other
    for k, (r, w) in enumerate(((0.235, 0.012), (0.330, 0.017), (0.460, 0.026))):
        cy = 0.640
        a = union(arc(0.5, cy, r, r * 1.16, 180, 360, w), rect(0.5 - r - w / 2, cy, 0.5 - r + w / 2, 0.9), rect(0.5 + r - w / 2, cy, 0.5 + r + w / 2, 0.9))
        cv.shape(a, '#ffffff', bevel=w * 0.42, gloss=0.4, shadow=0.22, outline=0.55, ow=0.008)
    for a in range(195, 346, 25):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv.shape(line([(0.5 + 0.235 * c, 0.640 + 0.235 * 1.16 * s_), (0.5 + 0.60 * c, 0.640 + 0.60 * 1.16 * s_)], 0.012), '#ffffff', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.5, ow=0.007)
    cv.add('#ffffff', poly([(0.12, 0.0), (0.30, 0.0), (0.66, 0.80), (0.40, 0.80)]) * 0.13)
    # --- the bed
    cv.shape(KP.curve_m([(-0.1, 1.1), (-0.1, 0.83), (0.10, 0.795), (0.30, 0.812), (0.5, 0.790), (0.70, 0.812), (0.90, 0.795), (1.1, 0.83), (1.1, 1.1)], 5), lg((0, 0.79), (0, 0.95), (0, '#8a5a34'), (1, '#3c2212')), bevel=0.022, gloss=0.1, shadow=0.35)
    n = noise(cv.rng, 30, 2)
    cv.mul(np.clip(0.52 - n, 0, 1) * 2.2 * band(0.80, 0.93), 0.5)
    st = '#3a9a34'
    # --- left: the plant of songs
    cv.shape(KP.tube([(0.225, 0.840), (0.190, 0.640), (0.160, 0.420)], [0.030, 0.026, 0.020]), st, bevel=0.010, gloss=0.4, shadow=0.35, outline=0.7)
    for pts in ([(0.190, 0.660), (0.120, 0.640), (0.100, 0.600)], [(0.200, 0.690), (0.262, 0.690), (0.278, 0.650)]):
        cv.shape(KP.tube(pts, [0.020, 0.017, 0.014]), st, bevel=0.007, gloss=0.4, shadow=0.25, outline=0.7)
    leaf2(cv, 0.212, 0.775, 0.085, 0.755, 0.24)
    leaf2(cv, 0.214, 0.800, 0.345, 0.765, 0.24, '#5cc848')
    quaver(cv, 0.140, 0.395, 0.275, 6, '#7a3ae0', pair=True)
    quaver(cv, 0.100, 0.610, 0.170, -8, '#e83a9a')
    quaver(cv, 0.262, 0.655, 0.160, -4, '#2a7ae8')
    # --- right: the plant of sayings
    cv.shape(KP.tube([(0.775, 0.840), (0.795, 0.660), (0.806, 0.390)], [0.030, 0.026, 0.020]), st, bevel=0.010, gloss=0.4, shadow=0.35, outline=0.7)
    cv.shape(KP.tube([(0.795, 0.640), (0.870, 0.590), (0.880, 0.540)], [0.020, 0.017, 0.014]), st, bevel=0.007, gloss=0.4, shadow=0.25, outline=0.7)
    leaf2(cv, 0.792, 0.710, 0.680, 0.655, 0.24, '#5cc848')

    def balloon(x, y, w, h, d, col, dot):
        """a speech balloon whose tail grows out of the stem"""
        m = union(ell(x, y, w, h), KP.curve_m([(x - w * 0.42, y + h * 0.60), (x + d * w * 0.10, y + h * 1.62), (x + w * 0.42, y + h * 0.60), (x, y + h * 0.2)], 2))
        cv.shape(m, lg((x, y - h), (x, y + h * 1.3), (0, '#ffffff'), (0.6, col), (1, darken(col, 0.18))), bevel=0.022, gloss=0.5, shadow=0.40, outline=0.75, ow=0.011)
        for i in (-1, 0, 1):
            cv.shape(ell(x + i * w * 0.44, y - h * 0.02, w * 0.135), dot, bevel=0.007, gloss=0.5, shadow=0, outline=0.5, ow=0.006)
        for g in (-1, 1):
            leaf2(cv, x + d * w * 0.08, y + h * 1.66, x + g * w * 0.62, y + h * 1.02, 0.26, '#48b83a')
    balloon(0.806, 0.250, 0.120, 0.088, 0, '#fff0c0', '#ff7a2a')
    balloon(0.880, 0.505, 0.060, 0.044, 0, '#d8f0ff', '#2a7ae8')
    # --- middle: the plant of plays
    cv.shape(KP.tube([(0.500, 0.850), (0.512, 0.700), (0.500, 0.560)], [0.036, 0.032, 0.028]), st, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.7)
    leaf2(cv, 0.508, 0.770, 0.365, 0.735, 0.24, '#48b83a')
    leaf2(cv, 0.508, 0.745, 0.640, 0.700, 0.24, '#5cc848')
    fx, fy, fr = 0.502, 0.412, 0.176
    for ring_, col, L, off in ((0, '#e8285a', 1.16, 0.0), (1, '#ff6a8a', 1.02, 13.0)):
        for a in range(0, 360, 26):
            c, s_ = math.cos(math.radians(a + off)), math.sin(math.radians(a + off))
            x0, y0, x1, y1 = fx + 0.45 * fr * c, fy + 0.45 * fr * s_, fx + L * fr * c, fy + L * fr * s_
            g = T(x0, y0, math.degrees(math.atan2(-(y1 - y0), x1 - x0)), math.hypot(x1 - x0, y1 - y0))
            cv.shape(CU(g, [(0, -0.12), (0.45, -0.26), (0.85, -0.20), (1.0, 0), (0.85, 0.20), (0.45, 0.26), (0, 0.12)], 4), col, bevel=0.012, gloss=0.35, shadow=0.22, outline=0.6, ow=0.008)
    mk = lambda u, v: (fx + u * fr, fy + v * fr)
    m = KP.curve_m([mk(*p) for p in ((0, -0.66), (-0.48, -0.70), (-0.74, -0.52), (-0.72, 0.02), (-0.50, 0.52), (0, 0.80), (0.50, 0.52), (0.72, 0.02), (0.74, -0.52), (0.48, -0.70))], 6)
    cv.shape(m, lg(mk(-0.7, -0.7), mk(0.7, 0.8), (0, '#fffdf0'), (0.5, '#ffe9a8'), (1, '#e0a83c')), bevel=0.036, gloss=0.6, shadow=0.45, outline=0.8, ow=0.011)
    dk = '#3a1a2a'
    for g in (-1, 1):
        cv.over(dk, KP.curve_m([mk(g * 0.16, -0.08), mk(g * 0.32, -0.30), mk(g * 0.54, -0.10), mk(g * 0.34, -0.17)], 5))
        cv.over(mix(dk, '#e0a83c', 0.4), KP.tube([mk(g * 0.14, -0.38), mk(g * 0.34, -0.52), mk(g * 0.58, -0.40)], [0.006, 0.013, 0.006]))
        cv.over('#ff9a7a', blur(ell(*mk(g * 0.50, 0.12), 0.030, 0.022), 0.006) * 0.8)
    cv.over(dk, KP.curve_m([mk(-0.42, 0.20), mk(0, 0.32), mk(0.42, 0.20), mk(0.26, 0.52), mk(0, 0.62), mk(-0.26, 0.52)], 5))
    cv.mul(KP.tube([mk(0.02, -0.12), mk(0.09, 0.10), mk(-0.05, 0.14)], [0.006, 0.013, 0.010]), 0.40)
    # --- the watering can
    wx, wy = 0.680, 0.905
    rd = '#2f8ae0'
    gshadow(cv, wx + 0.02, wy + 0.012, 0.150, 0.018, 0.55)
    cv.shape(KP.tube([(wx - 0.070, wy - 0.045), (wx - 0.150, wy - 0.105), (wx - 0.205, wy - 0.185)], [0.044, 0.030, 0.024]), rd, bevel=0.010, gloss=0.7, shadow=0.35, outline=0.75)
    f = T(wx - 0.212, wy - 0.196, 34)
    cv.shape(CU(f, [(-0.018, 0.018), (-0.042, -0.024), (0.0, -0.040), (0.042, -0.024), (0.018, 0.018)], 4), '#ffd04a', bevel=0.009, gloss=0.8, shadow=0.3, outline=0.75)
    cv.shape(arc(wx + 0.098, wy - 0.075, 0.062, 0.062, -100, 100, 0.020), rd, bevel=0.007, gloss=0.7, shadow=0.35, outline=0.75)
    cv.shape(arc(wx + 0.005, wy - 0.140, 0.075, 0.060, 180, 360, 0.018), rd, bevel=0.007, gloss=0.7, shadow=0.3, outline=0.75)
    bd = KP.curve_m([(wx - 0.082, wy - 0.140), (wx + 0.082, wy - 0.140), (wx + 0.100, wy - 0.010), (wx + 0.092, wy + 0.010), (wx, wy + 0.020), (wx - 0.092, wy + 0.010), (wx - 0.100, wy - 0.010)], 3)
    cv.shape(bd, lg((wx - 0.1, 0), (wx + 0.1, 0), (0, '#8accff'), (0.35, '#3f9af0'), (1, '#1a4e9a')), bevel=0.018, gloss=0.8, shadow=0.45, outline=0.75)
    cv.shape(ell(wx, wy - 0.140, 0.082, 0.018), '#1a4e9a', bevel=0.007, gloss=0.3, shadow=0, outline=0.6)
    cv.over('#d8f0ff', KP.tube([(wx - 0.092, wy - 0.055), (wx, wy - 0.045), (wx + 0.092, wy - 0.055)], [0.010, 0.012, 0.010]) * 0.8)
    return fin(cv, 'steel')
