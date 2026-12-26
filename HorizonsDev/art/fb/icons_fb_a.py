"""FutureBuildings icons, list a: 35 future buildings on Earth."""
import math
import numpy as np
import cv2
from paint import *
import kit as K
import kit_extra as X
import kit_people as KP

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ================================================================================================= small helpers
def S(cv, m, col, bv=0.014, gl=0.3, sh=0.3, ol=0.55, ow=0.010, **k):
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=sh, outline=ol, ow=ow, **k)


def D(cv, m, col, bv=0.006, gl=0.2, ol=0.35, ow=0.006, **k):
    """a detail that lies on another piece: no cast shadow"""
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=0, outline=ol, ow=ow, **k)


def inside(cv, m, fn):
    """run fn() and keep what it painted only inside the mask m"""
    keep = cv.img.copy()
    fn()
    a = np.clip(m, 0, 1)[..., None]
    cv.img = (keep * (1 - a) + cv.img * a).astype(np.float32)


def edge(m, w=0.006):
    return np.clip(1 - np.abs(blur(m, w) - 0.5) * 2.6, 0, 1)


def rim(m, w=0.012):
    """a soft band of light along the inner edge of a mask"""
    return np.clip(m - blur(m, w), 0, 1) * 2.0 * m


def many(f, items, *a):
    out = Z()
    for q in items:
        out = np.maximum(out, f(*q, *a) if isinstance(q, tuple) else f(q, *a))
    return out


def lines(ls, w, soft=0.6):
    out = Z()
    for q in ls:
        out = np.maximum(out, line(q, w, soft))
    return out


def beam(cv, pts, col, w, glow=None, a=1.0, core=0.9):
    m = line(pts, w, soft=1.0)
    cv.glow(m, col, glow or w * 2.2, 0.8 * a)
    cv.add(col, m * a)
    cv.add(lighten(col, 0.75), line(pts, w * 0.45, soft=1.0) * core * a)
    return m


def dot(cv, x, y, r, col, g=2.0, a=1.0):
    m = ell(x, y, r, soft=1.0)
    cv.glow(m, col, r * g, 0.9 * a)
    cv.over(lighten(col, 0.55), m * a)


def bez(p0, p1, p2, n=20):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1])
            for t in [i / float(n) for i in range(n + 1)]]


def ramp(t, stops):
    """a colour picture from a scalar field: stops [(t, colour), ...]"""
    ts = [q[0] for q in stops]
    cs = np.array([C(q[1]) for q in stops])
    return np.stack([np.interp(t, ts, cs[:, i]) for i in range(3)], -1).astype(np.float32)


RAINBOW = [(0.0, '#2fd4ff'), (0.17, '#6a7bff'), (0.34, '#d45cff'), (0.50, '#ff5a9a'), (0.66, '#ffb347'), (0.82, '#7df08a'), (1.0, '#2fd4ff')]


def affine(p0, a, b):
    """(u, v) of every pixel in the frame p0 + u a + v b, and the function back"""
    det = float(a[0] * b[1] - a[1] * b[0])
    dx, dy = XN - p0[0], YN - p0[1]
    u, v = (dx * b[1] - dy * b[0]) / det, (dy * a[0] - dx * a[1]) / det
    return u, v, lambda s, t: (p0[0] + s * a[0] + t * b[0], p0[1] + s * a[1] + t * b[1])


def snow_on(cv, pts, w, col='#f6faff', sh=0.15):
    """a soft roll of snow along a line"""
    S(cv, KP.tube(pts, [w * 0.7] + [w] * (len(pts) - 2) + [w * 0.7]), col, bv=w * 0.4, gl=0.2, sh=sh, ol=0.3, ow=0.006)


def gradmap(img, m, k, dx=0.0, dy=0.0, soft=0.030):
    """the picture img seen through a thick piece of glass with the outline m (offset dx, dy, refraction k)"""
    h = blur(m, soft)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3, scale=0.125) * U
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3, scale=0.125) * U
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return cv2.remap(np.ascontiguousarray(img, np.float32), xx + (gx * k * 0.02 + dx) * U, yy + (gy * k * 0.02 + dy) * U, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ================================================================================================= 1
def _villa(cv, x, y, s):
    """a modern house of two white boxes with flat roofs, the upper one pushed out over the lower one; (x, y) = lower left corner of the front.
    Returns the middle of the roof."""
    fr, sd = '#fff8f0', '#6d78b0'
    dx, dy = 0.24 * s, -0.11 * s

    def box(x0, x1, y0, y1, o):
        S(cv, poly([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)]), sd, bv=0.004, gl=0.1, sh=0.25, ol=0.5)
        S(cv, rect(x0, y0, x1, y1), vgrad(fr, '#efd6cc', y0, y1), bv=0.004, gl=0.1, sh=0.2, ol=0.5)
        t = 0.045 * s                                                         # the roof plate, seen a little from above
        cv.mul(blur(rect(x0, y0 + t, x1, y0 + t * 2.2), 0.008), 0.35)
        D(cv, poly([(x0 - o, y0), (x0 - o + dx, y0 + dy), (x1 + o + dx, y0 + dy), (x1 + o, y0)]), '#aeb4e0', bv=0.004, ol=0.45)
        D(cv, poly([(x1 + o, y0), (x1 + o + dx, y0 + dy), (x1 + o + dx, y0 + dy + t), (x1 + o, y0 + t)]), '#8f97c8', bv=0.003, ol=0.35)
        D(cv, rect(x0 - o, y0, x1 + o, y0 + t), '#ffffff', bv=0.004, ol=0.45)

    def window(x0, y0, x1, y1, n):
        m = rect(x0, y0, x1, y1)
        cv.over('#3a2038', rect(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008) * 0.9)
        cv.over(vgrad('#ffe27a', '#ff7f12', y0, y1), m)
        for i in range(1, n):
            q = x0 + (x1 - x0) * i / n
            cv.over('#5c2f24', rect(q - 0.005, y0, q + 0.005, y1))
        cv.glow(m, '#ff9a2a', 0.032, 0.60)
    cv.mul(blur(poly([(x - 0.05 * s, y + 0.02 * s), (x + 0.66 * s, y + 0.02 * s), (x + 0.66 * s + dx, y + dy + 0.02 * s), (x + dx, y + dy)]), 0.018), 0.55)
    box(x, x + 0.60 * s, y - 0.33 * s, y, 0.03 * s)
    window(x + 0.05 * s, y - 0.245 * s, x + 0.40 * s, y - 0.01 * s, 2)
    D(cv, rect(x + 0.46 * s, y - 0.225 * s, x + 0.555 * s, y), '#c2541f', bv=0.004, ol=0.4)
    box(x - 0.09 * s, x + 0.45 * s, y - 0.70 * s, y - 0.35 * s, 0.03 * s)
    window(x - 0.045 * s, y - 0.615 * s, x + 0.405 * s, y - 0.385 * s, 3)
    return x + 0.18 * s + 0.5 * dx, y - 0.70 * s + 0.5 * dy


@reg
def smart_home_district():
    """three white houses on a green hill that talk to each other"""
    cv = Canvas(7100)
    cv.fill(ramp(YN, [(0.0, '#173a8c'), (0.16, '#4a63b4'), (0.30, '#c08aa8'), (0.42, '#ffab6a'), (0.52, '#ffd894')]))
    for x, y, a, b in ((0.78, 0.130, 0.24, 0.018), (0.93, 0.185, 0.20, 0.014), (0.62, 0.255, 0.16, 0.013), (0.90, 0.300, 0.20, 0.014)):       # thin evening clouds
        cv.over('#ffc4a0', blur(ell(x, y, a, b), 0.010) * 0.60)
    crest = 0.352 + 0.20 * np.clip(XN - 0.30, 0, 1) ** 1.5 + 0.16 * np.clip(0.30 - XN, 0, 1) + 0.008 * np.sin(XN * 11.0)
    dn = YN - crest
    m = np.clip(dn / 0.006 + 0.5, 0, 1).astype(np.float32)
    n = noise(cv.rng, 10, 3)
    g = ramp(np.clip(dn * 1.5, 0, 1), [(0, '#b4dc62'), (0.40, '#62b24e'), (1, '#23703a')]) * (0.88 + 0.24 * n[..., None])
    cv.over(np.clip(g, 0, 1).astype(np.float32), m)
    for p, w in (([(0.700, 1.040), (0.690, 0.930), (0.775, 0.830), (0.835, 0.760), (0.783, 0.665)], (0.085, 0.075, 0.056, 0.044, 0.034)), ([(0.404, 0.905), (0.440, 0.965), (0.560, 0.975), (0.690, 0.940)], (0.052, 0.066, 0.070, 0.070))):
        q = spl(p, 6)
        k = np.linspace(0, len(w) - 1, len(q))
        t = KP.tube(q, [float(np.interp(u, range(len(w)), w)) for u in k])
        cv.mul(blur(shift(t, 0.004, 0.006), 0.006), 0.30)
        cv.over(vgrad('#f4dcb8', '#d8b088', 0.66, 1.0), t)                   # the garden path from door to door
    for x, y, s in ((0.930, 0.560, 0.13), (0.078, 0.560, 0.13), (0.530, 0.475, 0.12)):
        K.tree(cv, x, y, s * 1.3, leaf='#3c8a44')
    nodes = [_villa(cv, 0.235, 0.418, 0.285), _villa(cv, 0.590, 0.665, 0.385), _villa(cv, 0.145, 0.905, 0.520)]
    for x, y, s in ((0.905, 0.930, 0.21), (0.070, 0.900, 0.15)):
        K.tree(cv, x, y, s * 1.3, leaf='#3c8a44')
    # --- the links: a mast with a light on each roof, arcs from light to light
    cy = '#25dcff'
    top = []
    for (x, y), h in zip(nodes, (0.040, 0.050, 0.055)):
        cv.over('#1c2850', rect(x - 0.007, y - h, x + 0.007, y))
        top.append((x, y - h))
    for a, b, dx, lift in ((0, 1, 0.06, 0.150), (1, 2, 0.02, 0.105), (2, 0, -0.270, 0.0)):
        p, q = top[a], top[b]
        mid = ((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 - lift)
        beam(cv, bez(p, mid, q), cy, 0.018, glow=0.022)
    for x, y in top:
        dot(cv, x, y, 0.024, cy, 1.7)
    return fin(cv, 'steel')


# ================================================================================================= 2
@reg
def fusion_thermal_grid():
    """a street in winter, cut open: the heat comes from below"""
    cv = Canvas(7101)
    cv.fill(vgrad('#0a1a44', '#4a78b4', 0.0, 0.46))
    gy = 0.475

    def house(x0, x1, top, wallc, wins):
        cx = (x0 + x1) / 2
        S(cv, rect(x0, top + 0.12, x1, gy + 0.03), wallc, bv=0.010, gl=0.1, sh=0.35)
        for wx, wy, w, h in wins:
            w_ = rect(wx, wy, wx + w, wy + h)
            cv.over('#2a1a1c', rect(wx - 0.008, wy - 0.008, wx + w + 0.008, wy + h + 0.008) * 0.8)
            cv.over(vgrad('#fff3b8', '#ffab3c', wy, wy + h), w_)
            cv.over('#7a4524', rect(wx + w / 2 - 0.004, wy, wx + w / 2 + 0.004, wy + h))
            cv.glow(w_, '#ffa63c', 0.030, 0.55)
        ov = 0.035
        roof = poly([(x0 - ov, top + 0.14), (cx, top), (x1 + ov, top + 0.14), (x1 + ov, top + 0.165), (x0 - ov, top + 0.165)])
        S(cv, roof, '#5b6a8c', bv=0.010, gl=0.1, sh=0.3)
        sn = KP.curve_m([(x0 - ov - 0.012, top + 0.150), (x0 - ov + 0.01, top + 0.105), (cx - 0.06, top + 0.005), (cx, top - 0.035), (cx + 0.06, top + 0.005), (x1 + ov - 0.01, top + 0.105),
                         (x1 + ov + 0.012, top + 0.150), (x1 - 0.02, top + 0.125), (cx + 0.05, top + 0.062), (cx, top + 0.050), (cx - 0.07, top + 0.075), (x0 + 0.03, top + 0.128)])
        S(cv, sn, vgrad('#ffffff', '#c4d8f2', top, top + 0.15), bv=0.018, gl=0.2, sh=0.15, ol=0.35)
    house(0.665, 0.905, 0.150, '#8a4a3a', [(0.725, 0.330, 0.095, 0.085)])
    house(0.100, 0.330, 0.190, '#3f5f7c', [(0.165, 0.350, 0.090, 0.080)])
    house(0.350, 0.660, 0.085, '#a35c3c', [(0.395, 0.255, 0.080, 0.075), (0.535, 0.255, 0.080, 0.075), (0.395, 0.375, 0.080, 0.075)])
    D(cv, rrect(0.535, 0.365, 0.605, 0.50, 0.01), '#5a2c1c', bv=0.006)
    for _ in range(26):                                                      # snow in the air
        x, y = 0.05 + 0.9 * cv.rng.random(), 0.06 + 0.38 * cv.rng.random()
        cv.over('#ffffff', ell(x, y, 0.006 + 0.004 * cv.rng.random(), soft=1.0) * 0.9)
    # --- the ground in section
    n = noise(cv.rng, 12, 3)
    soil = ramp((YN - gy) / 0.5 + (n - 0.5) * 0.12, [(0.0, '#7a5a42'), (0.22, '#5a3d2c'), (0.24, '#463022'), (0.6, '#33211a'), (1.0, '#1c1210')])
    cv.over(soil * (0.85 + 0.3 * n[..., None]), band(gy + 0.02, 1.02))
    for x, y, r in ((0.12, 0.60, 0.026), (0.47, 0.585, 0.020), (0.88, 0.60, 0.028), (0.30, 0.93, 0.024), (0.72, 0.945, 0.028)):
        S(cv, ell(x, y, r, r * 0.75), '#7d6a5c', bv=0.012, gl=0.15, sh=0.2, ol=0.4)
    # --- risers to the houses and the fat pipe
    py, pr = 0.755, 0.115

    def hot(m, c0, c1, vert, a, b):
        t = np.clip(((XN if vert else YN) - a) / (b - a), 0, 1)
        cv.over(ramp(t, [(0.0, c1), (0.30, '#ff9a22'), (0.48, c0), (0.60, '#ffc545'), (1.0, '#d23c08')]), m)
    for x in (0.215, 0.605, 0.790):
        S(cv, rect(x - 0.030, gy + 0.04, x + 0.030, py), '#8d97a6', bv=0.012, gl=0.5, sh=0.35)
        r_ = rect(x - 0.016, gy + 0.04, x + 0.016, py)
        hot(r_, '#fff6c8', '#ff7a14', True, x - 0.016, x + 0.016)
        cv.glow(r_, '#ff7a1a', 0.035, 0.55)
    cv.glow(band(py - pr, py + pr), '#ff5a08', 0.07, 0.55)
    S(cv, rect(-0.1, py - pr, 1.1, py + pr), '#c5ccd6', bv=0.05, gl=0.6, sh=0.4)
    for x0, x1 in ((0.095, 0.285), (0.475, 0.945)):                              # long windows in the insulation
        S(cv, rrect(x0 - 0.018, py - 0.078, x1 + 0.018, py + 0.078, 0.03), '#e9a8a0', bv=0.012, gl=0.1, sh=0, ol=0.5)
        m = rrect(x0, py - 0.056, x1, py + 0.056, 0.02)
        hot(m, '#fffbe0', '#ff7a14', False, py - 0.056, py + 0.056)
        cv.glow(m, '#ff8a20', 0.05, 0.75)
    for x in (0.300, 0.455):
        S(cv, rrect(x - 0.022, py - pr - 0.022, x + 0.022, py + pr + 0.022, 0.010), '#8d97a6', bv=0.012, gl=0.6)
    # --- the wheel
    wx, wy, r = 0.3775, 0.745, 0.118
    S(cv, union(ring(wx, wy, r, r, 0.034), *[rot(rect(wx - 0.013, wy - r, wx + 0.013, wy + r), a, wx, wy) for a in (15, 75, 135)]), '#d8201c', bv=0.014, gl=0.75, sh=0.55, ol=0.75)
    S(cv, ell(wx, wy, 0.034), '#f0564a', bv=0.014, gl=0.8, sh=0.2)
    # --- snow on the street
    e = gy + 0.012 * np.sin(XN * 17 + 1.0) + 0.010 * np.sin(XN * 41)
    sm = (np.clip((YN - e) / 0.006 + 0.5, 0, 1) * np.clip((gy + 0.055 + 0.010 * np.sin(XN * 23) - YN) / 0.006 + 0.5, 0, 1)).astype(np.float32)
    S(cv, sm, '#f4f9ff', bv=0.018, gl=0.2, sh=0.3, ol=0.3)
    return fin(cv, 'steel')


# ================================================================================================= 3
@reg
def optical_camouflage_bureau():
    """an agent, half of whom has already been bent around"""
    cv = Canvas(7102)
    cv.fill(vgrad('#33423c', '#1c2623'))
    h, w = 0.098, 0.225
    for j in range(11):
        for i in range(-1, 6):
            x, y = i * w - (j % 2) * w * 0.5 + 0.02, -0.03 + j * h
            c = mix('#86a08c', '#5c7867', float(cv.rng.random()))
            cv.shape(rrect(x + 0.007, y + 0.007, x + w - 0.007, y + h - 0.007, 0.010), c, bevel=0.010, gloss=0.12, shadow=0, outline=0, grad=0.06)
    d = np.sqrt((XN - 0.40) ** 2 + ((YN - 0.22) * 0.85) ** 2)
    cv.img = np.clip(cv.img * (0.34 + 0.86 * np.exp(-(d / 0.42) ** 2))[..., None] * np.float32([0.96, 1.02, 1.04]), 0, 1).astype(np.float32)
    bg = cv.img.copy()
    # --- the agent, whole
    parts = []

    def P(m, c, bv=0.02, gl=0.15, sh=0.25, ol=0.55):
        parts.append(m)
        S(cv, m, c, bv, gl, sh, ol)
    coat, dark = '#d3a566', '#a67a42'
    body = KP.curve_m([(0.42, 0.455), (0.335, 0.480), (0.262, 0.525), (0.235, 0.62), (0.270, 0.78), (0.215, 1.06), (0.785, 1.06), (0.730, 0.78), (0.765, 0.62), (0.738, 0.525), (0.665, 0.480), (0.58, 0.455)])
    P(body, vgrad(coat, dark, 0.45, 1.0), 0.045, 0.15, 0.45)
    for g in (-1, 1):
        P(KP.tube([(0.5 + g * 0.225, 0.565), (0.5 + g * 0.292, 0.715), (0.5 + g * 0.205, 0.855)], (0.135, 0.120, 0.095)), vgrad(coat, dark, 0.5, 0.95), 0.03, 0.15, 0.35)
    P(poly([(0.445, 0.44), (0.555, 0.44), (0.5, 0.67)]), '#e9efe9', 0.008, 0.1, 0)
    P(poly([(0.482, 0.475), (0.518, 0.475), (0.527, 0.60), (0.5, 0.655), (0.473, 0.60)]), '#7e1f2a', 0.008, 0.2, 0.1)
    for g in (-1, 1):
        P(poly([(0.5 + g * 0.065, 0.455), (0.5 + g * 0.005, 0.690), (0.5 + g * 0.150, 0.600), (0.5 + g * 0.115, 0.560), (0.5 + g * 0.160, 0.535)]), coat, 0.010, 0.15, 0.3)
    P(rect(0.262, 0.800, 0.738, 0.850) * body, '#8a5f2e', 0.010, 0.2, 0.2)
    P(rrect(0.462, 0.788, 0.538, 0.862, 0.012), '#f0cf7a', 0.010, 0.7, 0.2)
    P(KP.tube([(0.5, 0.38), (0.5, 0.47)], (0.115, 0.13)), '#c08a66', 0.02, 0.1, 0)
    face = KP.curve_m([(0.395, 0.255), (0.392, 0.33), (0.415, 0.40), (0.462, 0.452), (0.5, 0.462), (0.538, 0.452), (0.585, 0.40), (0.608, 0.33), (0.605, 0.255), (0.5, 0.235)])
    P(face, '#e3ad84', 0.03, 0.15, 0.1)
    cv.over('#a06a4c', blur(union(KP.tube([(0.512, 0.33), (0.522, 0.375), (0.505, 0.385)], (0.008, 0.012, 0.014)), ell(0.5, 0.440, 0.03, 0.008)), 0.004) * 0.6)
    cv.over('#8c3f34', KP.tube([(0.462, 0.418), (0.5, 0.423), (0.538, 0.416)], (0.006, 0.011, 0.006)))
    for g in (-1, 1):                                                        # turned-up collar
        P(poly([(0.5 + g * 0.060, 0.485), (0.5 + g * 0.105, 0.395), (0.5 + g * 0.170, 0.365), (0.5 + g * 0.185, 0.485), (0.5 + g * 0.100, 0.535)]), coat, 0.012, 0.15, 0.3)
    P(union(rrect(0.405, 0.300, 0.492, 0.348, 0.018), rrect(0.508, 0.300, 0.595, 0.348, 0.018), rect(0.46, 0.302, 0.54, 0.314)), '#14181c', 0.010, 0.9, 0.2)
    crown = KP.curve_m([(0.372, 0.262), (0.378, 0.170), (0.410, 0.098), (0.462, 0.088), (0.50, 0.108), (0.538, 0.088), (0.590, 0.098), (0.622, 0.170), (0.628, 0.262), (0.5, 0.285)])
    P(crown, vgrad('#7b5a3c', '#4e3724', 0.08, 0.27), 0.03, 0.2, 0.2)
    P(crown * band(0.196, 0.245), '#22180f', 0.006, 0.3, 0)
    P(KP.curve_m([(0.262, 0.262), (0.330, 0.240), (0.5, 0.232), (0.670, 0.240), (0.738, 0.262), (0.660, 0.292), (0.5, 0.300), (0.340, 0.292)]), vgrad('#8a6644', '#553b26', 0.23, 0.30), 0.012, 0.2, 0.4)
    # --- his right half: only bent light
    allm = union(*parts)
    cut = np.clip((XN - (0.545 - 0.09 * YN + 0.010 * np.sin(YN * 21))) / 0.004 + 0.5, 0, 1).astype(np.float32)
    solid = cv.img.copy()
    cv.img = (bg * cut[..., None] + solid * (1 - cut[..., None])).astype(np.float32)
    glass = gradmap(bg, allm, 0.80, 0.055, 0.040, 0.026)
    gm = allm * cut
    cv.over(np.clip(glass * 1.20 + np.float32([0.015, 0.055, 0.060]), 0, 1).astype(np.float32), gm)
    seams = Z()
    for q in parts:
        seams = np.maximum(seams, edge(q, 0.005) * 0.30)
    cv.add('#c9fff2', seams * gm * 0.55)
    cv.mul(np.clip(blur(gm, 0.012) - gm, 0, 1), 0.7)
    cv.add('#d8fff8', rim(allm, 0.016) * cut * 1.0)
    cv.add('#7af6ff', np.clip(1 - np.abs(cut - 0.5) * 2.0, 0, 1) * allm)
    cl = np.clip(1 - np.abs(XN - (0.545 - 0.09 * YN + 0.010 * np.sin(YN * 21))) / 0.008, 0, 1).astype(np.float32) * allm
    cv.glow(cl, '#30e8ff', 0.018, 1.1)
    cv.over('#e6ffff', cl)
    return fin(cv, 'steel')


# ================================================================================================= 4
def _droid(cv, x, y, s, col, head, up=False, eye='#8ff6ff'):
    """a stout work droid from the front; its waist is at y, it is s high from there to the top of the head"""
    mt, dk = '#8c96a4', '#262c36'
    for g in (-1, 1):                                                        # arms first, they hang behind the shoulders
        a = (x + g * 0.33 * s, y - 0.40 * s)
        if up and g < 0:
            continue
        S(cv, KP.tube([a, (x + g * 0.42 * s, y - 0.16 * s), (x + g * 0.38 * s, y + 0.10 * s)], (0.125 * s, 0.115 * s, 0.13 * s)), darken(col, 0.18), bv=0.05 * s, gl=0.4)
    S(cv, KP.tube([(x, y - 0.68 * s), (x, y - 0.48 * s)], (0.15 * s, 0.17 * s)), dk, bv=0.03 * s, gl=0.4, sh=0.1)
    body = KP.curve_m([(x - 0.23 * s, y - 0.545 * s), (x, y - 0.565 * s), (x + 0.23 * s, y - 0.545 * s), (x + 0.305 * s, y - 0.44 * s), (x + 0.275 * s, y - 0.10 * s), (x + 0.22 * s, y + 0.12 * s),
                       (x - 0.22 * s, y + 0.12 * s), (x - 0.275 * s, y - 0.10 * s), (x - 0.305 * s, y - 0.44 * s)])
    S(cv, body, vgrad(lighten(col, 0.12), darken(col, 0.15), y - 0.55 * s, y + 0.1 * s), bv=0.07 * s, gl=0.55, sh=0.4)
    D(cv, rrect(x - 0.15 * s, y - 0.40 * s, x + 0.15 * s, y - 0.17 * s, 0.03 * s), dk, bv=0.02 * s, gl=0.6, ol=0.5)
    for k, c in enumerate(('#ff6a4a', '#ffd24a', '#6af08a')):
        cv.over(c, ell(x + (k - 1) * 0.085 * s, y - 0.285 * s, 0.030 * s))
    for g in (-1, 1):
        S(cv, ell(x + g * 0.325 * s, y - 0.43 * s, 0.105 * s), mt, bv=0.04 * s, gl=0.7, sh=0.25)
    if up:                                                                   # me, me!
        a, b, c = (x - 0.325 * s, y - 0.43 * s), (x - 0.460 * s, y - 0.62 * s), (x - 0.415 * s, y - 0.90 * s)
        S(cv, KP.tube([a, b], (0.115 * s, 0.10 * s)), mt, bv=0.04 * s, gl=0.6)
        S(cv, KP.tube([b, c], (0.135 * s, 0.150 * s)), col, bv=0.05 * s, gl=0.5)
        S(cv, ell(b[0], b[1], 0.075 * s), dk, bv=0.03 * s, gl=0.6, sh=0.15)
        S(cv, union(*[KP.tube([(c[0] + q * 0.050 * s, c[1] - 0.04 * s), (c[0] + q * 0.125 * s, c[1] - 0.14 * s), (c[0] + q * 0.095 * s, c[1] - 0.265 * s)], (0.080 * s, 0.078 * s, 0.056 * s)) for q in (-1, 0, 1)]),
          mt, bv=0.03 * s, gl=0.7)
        S(cv, ell(c[0], c[1] - 0.015 * s, 0.090 * s, 0.068 * s), dk, bv=0.03 * s, gl=0.6, sh=0.1)
    hy = y - 0.80 * s
    if head == 'box':
        S(cv, line([(x + 0.10 * s, hy - 0.15 * s), (x + 0.13 * s, hy - 0.27 * s)], 0.026 * s), mt, bv=0.008 * s, sh=0.1)
        dot(cv, x + 0.13 * s, hy - 0.285 * s, 0.038 * s, '#ff5a3a', 1.6)
        S(cv, union(*[ell(x + g * 0.255 * s, hy, 0.050 * s, 0.085 * s) for g in (-1, 1)]), mt, bv=0.02 * s, gl=0.6)
        S(cv, rrect(x - 0.245 * s, hy - 0.185 * s, x + 0.245 * s, hy + 0.165 * s, 0.09 * s), vgrad(lighten(col, 0.18), col, hy - 0.18 * s, hy + 0.16 * s), bv=0.06 * s, gl=0.6, sh=0.35)
        D(cv, rrect(x - 0.19 * s, hy - 0.115 * s, x + 0.19 * s, hy + 0.105 * s, 0.07 * s), dk, bv=0.02 * s, gl=0.6, ol=0.5)
        for g in (-1, 1):
            dot(cv, x + g * 0.092 * s, hy - 0.020 * s, 0.058 * s, eye, 0.9)
        cv.over(eye, arc(x, hy + 0.030 * s, 0.055 * s, 0.040 * s, 20, 160, 0.020 * s))
    elif head == 'dome':
        S(cv, union(ell(x, hy + 0.02 * s, 0.235 * s, 0.225 * s) * band(-1, hy + 0.08 * s), rrect(x - 0.235 * s, hy + 0.02 * s, x + 0.235 * s, hy + 0.15 * s, 0.03 * s)), vgrad(lighten(col, 0.15), col, hy - 0.2 * s, hy + 0.15 * s),
          bv=0.07 * s, gl=0.7, sh=0.35)
        D(cv, rrect(x - 0.20 * s, hy - 0.065 * s, x + 0.20 * s, hy + 0.065 * s, 0.06 * s), dk, bv=0.02 * s, gl=0.7, ol=0.5)
        for g in (-1, 1):
            dot(cv, x + g * 0.085 * s, hy, 0.042 * s, eye, 0.9)
    else:                                                                    # one big lens
        S(cv, rrect(x - 0.20 * s, hy - 0.16 * s, x + 0.20 * s, hy + 0.15 * s, 0.05 * s), vgrad(lighten(col, 0.15), col, hy - 0.2 * s, hy + 0.15 * s), bv=0.05 * s, gl=0.6, sh=0.35)
        S(cv, ell(x, hy - 0.005 * s, 0.135 * s), mt, bv=0.03 * s, gl=0.7, sh=0.15)
        D(cv, ell(x, hy - 0.005 * s, 0.100 * s), dk, bv=0.03 * s, gl=0.9, ol=0.5)
        dot(cv, x, hy - 0.005 * s, 0.048 * s, eye, 0.9)


@reg
def droid_labor_exchange():
    """three droids at the hiring counter; the front one is keen"""
    cv = Canvas(7103)
    K.interior(cv, '#4a2814', '#e0a050', 0.52, 0.34)
    for x in (0.14, 0.38, 0.62, 0.86):                                       # tall hall windows
        m = union(rect(x - 0.075, 0.17, x + 0.075, 0.62), ell(x, 0.17, 0.075, 0.09))
        cv.over(vgrad('#fff0c0', '#eba94c', 0.05, 0.6), m * 0.62)
        cv.over('#6e3f1e', union(rect(x - 0.006, 0.05, x + 0.006, 0.62), rect(x - 0.075, 0.27, x + 0.075, 0.283), rect(x - 0.075, 0.44, x + 0.075, 0.453)) * m * 0.7)
    cv.over('#5e3318', band(0.62, 1.0) * 0.75)
    _droid(cv, 0.845, 0.80, 0.50, '#1fa39a', 'lens', eye='#ffe27a')
    _droid(cv, 0.645, 0.81, 0.565, '#ee7024', 'dome')
    _droid(cv, 0.400, 0.83, 0.625, '#f7c22a', 'box', up=True)
    # --- the counter with its bell
    S(cv, rect(-0.2, 0.825, 1.2, 1.05), vgrad('#8c5228', '#4c2912', 0.82, 1.0), bv=0.012, gl=0.2, sh=0.5)
    S(cv, rect(-0.2, 0.795, 1.2, 0.842), vgrad('#d9964e', '#a4642e', 0.795, 0.842), bv=0.010, gl=0.5, sh=0.3)
    bx, by = 0.755, 0.800
    S(cv, rrect(bx - 0.085, by - 0.020, bx + 0.085, by + 0.006, 0.010), '#3a2417', bv=0.008, gl=0.4)
    S(cv, ell(bx, by - 0.015, 0.072, 0.082) * band(-1, by - 0.014), '#f6cf5a', bv=0.03, gl=0.95, sh=0.2)
    S(cv, ell(bx, by - 0.102, 0.015), '#fff0a0', bv=0.006, gl=0.8, sh=0.1)
    return fin(cv, 'steel')


# ================================================================================================= 5
@reg
def dna_archive_vault():
    """the round door stands open, a double helix of light rises out of the cold"""
    cv = Canvas(7104)
    cv.fill(agrad('#5d6f86', '#1e2836', 60))
    n = noise(cv.rng, 7, 3)
    cv.img = (cv.img * (0.88 + 0.24 * n[..., None])).astype(np.float32)
    for y in (0.30, 0.70):
        cv.mul(rect(-0.1, y - 0.005, 1.1, y + 0.005), 0.45)
        cv.add('#cfe2ff', rect(-0.1, y + 0.005, 1.1, y + 0.011) * 0.12)
    cx, cy, r = 0.405, 0.52, 0.315
    S(cv, ell(cx, cy, r + 0.085), agrad('#d3dfec', '#4c5a6c', 60), bv=0.03, gl=0.6, sh=0.5, grad=0)
    D(cv, ell(cx, cy, r + 0.018), '#2a3442', bv=0.010, gl=0.3, ol=0.6)
    for k in range(12):
        a = math.radians(15 + 30 * k)
        S(cv, ell(cx + (r + 0.052) * math.cos(a), cy + (r + 0.052) * math.sin(a), 0.017), '#eef4fa', bv=0.008, gl=0.8, sh=0.2, ol=0.5, ow=0.006)
    hole = ell(cx, cy, r)
    cv.over(rgrad(cx, cy - 0.02, r * 1.1, '#2a86c8', '#071a34', 0.8), hole)

    def store():                                                             # four shelves of glass tubes
        for j, y in enumerate((0.335, 0.465, 0.595, 0.725)):
            for i in range(11):
                x = cx - 0.30 + 0.060 * i
                k = float(cv.rng.random())
                c = mix('#2f8fe0', '#aef0ff', k)
                m = rrect(x - 0.016, y - 0.074, x + 0.016, y, 0.012)
                cv.over(vgrad(lighten(c, 0.35), darken(c, 0.35), y - 0.08, y), m)
                cv.over('#e9f6ff', rect(x - 0.016, y - 0.086, x + 0.016, y - 0.070))
            cv.over('#0a1626', rect(cx - 0.4, y, cx + 0.4, y + 0.022))
            cv.add('#7ad4ff', rect(cx - 0.4, y, cx + 0.4, y + 0.007) * 0.6)
        cv.mul(np.clip(1.35 - np.abs(XN - cx) / 0.12, 0, 1), 0.75)              # the middle stays dark, the helix stands there
    inside(cv, hole, store)
    cv.mul(np.clip(hole - blur(shift(hole, 0.02, 0.03), 0.03), 0, 1), 0.8)
    # --- the door, swung out to the right
    dx, dy, a, b = 0.815, 0.535, 0.105, 0.385
    S(cv, union(rect(0.735, 0.395, 0.80, 0.445), rect(0.735, 0.625, 0.80, 0.675)), '#5e6b7c', bv=0.012, gl=0.5, sh=0.3)
    S(cv, union(ell(dx + 0.055, dy, a, b), ell(dx, dy, a, b), rect(dx, dy - b, dx + 0.055, dy + b)), hgrad('#e6eef6', '#5a687a', dx - a, dx + a + 0.06), bv=0.012, gl=0.7, sh=0.5, grad=0)
    for k in range(-3, 4):                                                   # the locking bolts on the rim
        y = dy + k * 0.095
        x = dx + 0.055 + a * math.sqrt(max(0.0, 1 - ((y - dy) / b) ** 2)) - 0.030
        S(cv, rrect(x, y - 0.018, x + 0.062, y + 0.018, 0.012), '#f4f8fb', bv=0.010, gl=0.9, sh=0.25, ol=0.5, ow=0.007)
    ex = dx - 0.004
    D(cv, ell(ex, dy, a * 0.80, b * 0.84), agrad('#8fa0b4', '#36424f', 60), bv=0.012, gl=0.4, ol=0.6)
    spokes = [line([(ex, dy), (ex + a * 0.52 * math.cos(q), dy + b * 0.46 * math.sin(q))], 0.018) for q in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    S(cv, union(sub(ell(ex, dy, a * 0.60, b * 0.52), ell(ex, dy, a * 0.36, b * 0.42)), *spokes), '#f0c65a', bv=0.008, gl=0.8, sh=0.35, ol=0.6)
    S(cv, ell(ex, dy, 0.022, 0.042), '#fbe39a', bv=0.010, gl=0.8, sh=0.1)
    # --- the helix
    cv.add('#58d0ff', blur(poly([(cx - 0.05, 0.80), (cx + 0.05, 0.80), (cx + 0.16, 0.02), (cx - 0.12, 0.02)]), 0.05) * 0.55)
    N = 72
    turns, amp = 1.75, 0.092
    q = [(i / float(N)) for i in range(N + 1)]
    ax = lambda t: (cx + 0.02 * math.sin(3 * t), 0.80 - 0.735 * t)
    st = []
    for ph in (0.0, math.pi):
        st.append([(ax(t)[0] + amp * math.sin(2 * math.pi * turns * t + ph), ax(t)[1], math.cos(2 * math.pi * turns * t + ph)) for t in q])
    for i in range(3, N - 1, 5):
        a_, b_ = st[0][i], st[1][i]
        if abs(a_[0] - b_[0]) > 0.05:
            m = line([a_[:2], b_[:2]], 0.015)
            cv.glow(m, '#6ad8ff', 0.012, 0.5)
            mx = ((a_[0] + b_[0]) / 2, a_[1])
            cv.over('#ffc24a', line([a_[:2], mx], 0.015))
            cv.over('#d8f6ff', line([mx, b_[:2]], 0.015))
    for front in (False, True):
        for s_, c in zip(st, ('#1fb8ff', '#f4fdff')):
            run = []
            for p in s_ + [None]:
                if p is not None and (p[2] > 0) == front:
                    run.append(p[:2])
                    continue
                if len(run) > 1:
                    m = line(run, 0.040 if front else 0.030)
                    cv.glow(m, '#4ad0ff', 0.025, 0.55)
                    S(cv, m, c if front else darken(c, 0.25), bv=0.014, gl=0.8, sh=0.0, ol=0.55, ow=0.008)
                run = []
    return fin(cv, 'steel')


# ================================================================================================= 6
@reg
def ion_point_defense_grid():
    """a dome turret on the roof sweeps the sky"""
    cv = Canvas(7105)
    cv.fill(vgrad('#070922', '#33306e', 0.0, 0.85))
    K.stars(cv, 45, region=lambda x, y: y < 0.55)
    for x0, x1, t in ((0.02, 0.14, 0.60), (0.13, 0.24, 0.68), (0.50, 0.60, 0.70), (0.59, 0.70, 0.62), (0.69, 0.80, 0.68), (0.79, 0.98, 0.63)):
        S(cv, rect(x0, t, x1, 0.95), '#10122c', bv=0.004, gl=0, sh=0, ol=0.3)
        for y in np.arange(t + 0.03, 0.84, 0.045):
            for x in np.arange(x0 + 0.02, x1 - 0.02, 0.032):
                if cv.rng.random() < 0.45:
                    cv.over('#ffcf7a', rect(x, y, x + 0.014, y + 0.018) * 0.75)
    ox, oy, ang = 0.265, 0.700, 45.0
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda u, v: (ox + u * ca + v * sa, oy - u * sa + v * ca)            # u along the barrels, v to their right
    mz = P(0.235, 0.0)
    shots = [((0.462, 0.312), 59.0), ((0.700, 0.500), 34.0)]                  # nose of the missile, direction of its tail
    aim = lambda p: math.degrees(math.atan2(mz[1] - p[1], p[0] - mz[0]))
    # --- the fan: a veil of light and the single beams
    a0, a1 = aim(shots[1][0]) - 11, aim(shots[0][0]) + 13
    ang_ = np.degrees(np.arctan2(mz[1] - YN, XN - mz[0]))
    veil = np.clip((ang_ - a0) / 3.0, 0, 1) * np.clip((a1 - ang_) / 3.0, 0, 1) * np.clip(1.15 - np.hypot(XN - mz[0], YN - mz[1]) / 0.95, 0, 1)
    cv.add('#5a3cff', veil.astype(np.float32) * 0.62)
    for a, L in [(aim(shots[0][0]), math.hypot(shots[0][0][0] - mz[0], shots[0][0][1] - mz[1])), (aim(shots[1][0]), math.hypot(shots[1][0][0] - mz[0], shots[1][0][1] - mz[1])),
                 (a0 + 1, 1.0), (a1 - 1, 1.0)] + [(aim(shots[1][0]) + (aim(shots[0][0]) - aim(shots[1][0])) * t, 1.0) for t in (0.25, 0.5, 0.75)]:
        q = math.radians(a)
        e = (mz[0] + L * math.cos(q), mz[1] - L * math.sin(q))
        beam(cv, [mz, e], '#8a6cff', 0.017, glow=0.024)
        beam(cv, [mz, e], '#d8ccff', 0.008, glow=0.008)
    # --- two missiles, hit on the nose
    for ((x, y), a), s, seed in zip(shots, (0.120, 0.115), (1, 5)):
        q = math.radians(a)
        bx, by = math.cos(q), -math.sin(q)                                    # towards the tail
        nx, ny = -by, bx
        B = lambda u, v: (x + bx * u + nx * v, y + by * u + ny * v)
        cv.over('#d8d4f0', blur(KP.tube([B(0.24, 0), B(0.34, 0.01), B(0.50, 0)], (0.035, 0.055, 0.075)), 0.010) * 0.55)
        for g in (-1, 1):
            S(cv, poly([B(0.150, g * 0.020), B(0.235, g * 0.070), B(0.260, g * 0.070), B(0.235, g * 0.020)]), '#e0301c', bv=0.008, gl=0.4, sh=0.15)
        S(cv, KP.tube([B(-0.02, 0), B(0.03, 0), B(0.235, 0)], (0.02, 0.058, 0.058)), '#f4f4f8', bv=0.020, gl=0.7, sh=0.25)
        S(cv, KP.tube([B(0.130, -0.024), B(0.130, 0.024)], (0.030, 0.030)), '#e0301c', bv=0.004, gl=0.3, sh=0, ol=0.2)
        S(cv, poly([B(0.150, -0.008), B(0.262, -0.008), B(0.262, 0.008), B(0.150, 0.008)]), '#a81f12', bv=0.004, gl=0.3, sh=0, ol=0.3)
        r2 = cv.rng
        pts = []
        for i in range(20):
            t = 2 * math.pi * i / 20 + r2.uniform(-0.08, 0.08)
            rr = s * (r2.uniform(0.90, 1.18) if i % 2 == 0 else r2.uniform(0.50, 0.62))
            pts.append((x + rr * math.cos(t), y + rr * math.sin(t)))
        b = poly(pts, soft=1.4)
        cv.glow(b, '#ff7a1c', 0.050, 0.90)
        cv.over(rgrad(x, y, s, '#ffb024', '#e2380c', 1.1), b)
        cv.over('#ffd84a', blur(poly([(x + (px - x) * 0.66, y + (py - y) * 0.66) for px, py in pts]), 0.004))
        cv.over('#fffbe2', blur(ell(x, y, s * 0.32), 0.008))
    # --- the roof
    S(cv, rect(-0.1, 0.875, 1.1, 1.05), vgrad('#5b6188', '#24263f', 0.87, 1.0), bv=0.010, gl=0.2, sh=0.3)
    S(cv, rect(-0.1, 0.855, 1.1, 0.892), '#8a90b8', bv=0.008, gl=0.3, sh=0.2)
    S(cv, rrect(0.675, 0.775, 0.805, 0.870, 0.012), '#6f76a0', bv=0.012, gl=0.3)
    cv.over('#2a2d4a', union(*[rect(0.692, y, 0.788, y + 0.012) for y in (0.795, 0.817, 0.839)]))
    # --- the turret
    for v in (-0.052, 0.052):
        S(cv, KP.tube([P(0.05, v), P(0.20, v)], (0.066, 0.060)), '#dfe5f0', bv=0.022, gl=0.8, sh=0.35)
        S(cv, KP.tube([P(0.180, v), P(0.222, v)], (0.080, 0.080)), '#8a93ae', bv=0.022, gl=0.7, sh=0.2)
        dot(cv, *P(0.250, v), 0.028, '#a68cff', 1.4)
    dome = ell(ox, 0.800, 0.195, 0.215) * band(-1, 0.801)
    S(cv, dome, vgrad('#ffffff', '#a4aecb', 0.58, 0.80), bv=0.06, gl=0.8, sh=0.45)
    slot = KP.tube([P(-0.02, 0.0), P(0.130, 0.0)], (0.17, 0.15)) * dome
    D(cv, slot, '#39415c', bv=0.012, gl=0.3, ol=0.6)
    for v in (-0.046, 0.046):
        S(cv, KP.tube([P(0.02, v), P(0.150, v)], (0.062, 0.062)), '#dfe5f0', bv=0.022, gl=0.8, sh=0.2)
    S(cv, rrect(ox - 0.215, 0.788, ox + 0.225, 0.868, 0.018), '#c3cbe0', bv=0.018, gl=0.6, sh=0.4)
    for x in np.arange(ox - 0.150, ox + 0.18, 0.080):
        cv.over('#7a5cff', rrect(x - 0.022, 0.817, x + 0.022, 0.839, 0.006))
        cv.add('#a89aff', rrect(x - 0.022, 0.817, x + 0.022, 0.839, 0.006) * 0.4)
    return fin(cv, 'steel')


# ================================================================================================= 7
@reg
def photonic_cooling_plant():
    """a great shimmering panel sends the heat of the town to the stars"""
    cv = Canvas(7106)
    cv.fill(ramp(YN, [(0.0, '#0b0f38'), (0.35, '#3a2468'), (0.66, '#b2506e'), (0.86, '#f8a45c')]))
    K.stars(cv, 45, region=lambda x, y: y < 0.36)
    for x, y, s in ((0.155, 0.165, 0.040), (0.880, 0.135, 0.034), (0.500, 0.100, 0.028)):
        cv.add('#fff4e0', star(x, y, s, 4, 0.20, soft=1.0))
        cv.glow(ell(x, y, 0.008), '#ffe0c0', 0.016, 0.8)
    for x0, x1, t in ((-0.05, 0.13, 0.72), (0.80, 0.90, 0.66), (0.89, 1.1, 0.60)):         # the town behind
        cv.over('#3a2044', rect(x0, t, x1, 1.0))
        for y in np.arange(t + 0.03, 0.9, 0.05):
            for x in np.arange(x0 + 0.02, x1 - 0.02, 0.04):
                if cv.rng.random() < 0.5:
                    cv.over('#ffc070', rect(x, y, x + 0.018, y + 0.022) * 0.8)
    p0, a, b = (0.100, 0.700), (0.665, 0.085), (0.150, -0.385)
    u, v, P = affine(p0, a, b)
    # --- waves of heat that leave its face
    for k in range(4):
        x0, y0 = P(0.14 + 0.24 * k, 0.86)
        pts = []
        for i in range(25):
            t = i / 24.0
            pts.append((x0 + 0.046 * math.sin(8.0 * t + k * 0.9) + 0.04 * t, y0 - 0.02 - (0.44 + 0.05 * (k % 2)) * t))
        w = [0.054 * (1 - 0.50 * i / 24.0) for i in range(25)]
        m = KP.tube(pts, w)
        fade = np.clip((YN - (y0 - 0.50)) / 0.42, 0, 1).astype(np.float32)
        cv.glow(m * fade, '#ff2c6a', 0.026, 0.70)
        cv.over(ramp((YN - (y0 - 0.43)) / 0.43, [(0.0, '#7a44ff'), (0.45, '#e83c9a'), (1.0, '#ff4c48')]), blur(m, 0.007) * fade * 0.85)
        cv.add('#ffc0b0', blur(KP.tube(pts, [q * 0.28 for q in w]), 0.005) * fade * 0.55)
    # --- the roof with the stand
    S(cv, rect(-0.1, 0.885, 1.1, 1.05), vgrad('#6e5870', '#2c2036', 0.88, 1.0), bv=0.010, gl=0.15, sh=0.3)
    S(cv, rect(-0.1, 0.865, 1.1, 0.900), '#a78cae', bv=0.008, gl=0.3, sh=0.2)
    for s_ in (0.20, 0.82):
        q1 = P(s_, 0.04)
        S(cv, rect(q1[0] - 0.026, q1[1], q1[0] + 0.026, 0.872), '#6a7292', bv=0.012, gl=0.5, sh=0.3)
        S(cv, rrect(q1[0] - 0.055, 0.852, q1[0] + 0.055, 0.880, 0.008), '#8a93b4', bv=0.008, gl=0.4, sh=0.3)
        S(cv, line([(q1[0], q1[1] + 0.02), (q1[0] + 0.14, 0.865)], 0.022), '#565e7c', bv=0.008, gl=0.4, sh=0.2)
    # --- the panel
    pan = poly([P(0, 0), P(1, 0), P(1, 1), P(0, 1)])
    A, B = P(-0.02, -0.035), P(1.02, -0.035)
    S(cv, poly([A, B, (B[0], B[1] + 0.034), (A[0], A[1] + 0.034)]), '#7a86a6', bv=0.006, gl=0.4, sh=0.4)
    S(cv, poly([A, B, P(1.02, 1.035), P(-0.02, 1.035)]), '#eef1fa', bv=0.010, gl=0.7, sh=0.45)
    t = 0.10 + 0.62 * u + 0.42 * (1 - v) + 0.035 * np.sin(u * 9 + v * 6)
    c = ramp(np.mod(t, 1.0), [(0.0, '#22d0ff'), (0.16, '#4a7cff'), (0.32, '#a44cff'), (0.48, '#ff4ab0'), (0.64, '#ff8a48'), (0.78, '#ffd84a'), (0.90, '#62ea96'), (1.0, '#22d0ff')])
    cv.over(c, pan)
    tone = Z()
    for i in range(6):
        for j in range(4):
            tone = np.maximum(tone, poly([P(i / 6.0, j / 4.0), P((i + 1) / 6.0, j / 4.0), P((i + 1) / 6.0, (j + 1) / 4.0), P(i / 6.0, (j + 1) / 4.0)]) * float(cv.rng.random()))
    cv.mul(tone * pan, 0.20)
    grid = lines([[P(i / 6.0, 0), P(i / 6.0, 1)] for i in range(1, 6)] + [[P(0, j / 4.0), P(1, j / 4.0)] for j in range(1, 4)], 0.010)
    cv.over('#241c5c', grid * pan * 0.80)
    cv.add('#ffffff', shift(grid, 0.008, 0.008) * pan * 0.25)
    for q, w, k in ((0.60, 0.085, 0.60), (0.86, 0.030, 0.40)):                   # two bands of reflected sky
        cv.add('#ffffff', blur(np.clip(1 - np.abs(u * 0.9 + v * 0.45 - q) / w, 0, 1).astype(np.float32), 0.006) * pan * k)
    # --- frost along the lower edge
    fr = np.clip((0.16 + 0.05 * np.sin(u * 21) + 0.05 * np.sin(u * 47 + 1) - v) / 0.05, 0, 1).astype(np.float32) * pan
    cv.over('#eefaff', blur(fr, 0.004) * 0.94)
    for k, L in enumerate((0.055, 0.095, 0.060, 0.120, 0.050, 0.085, 0.065, 0.110, 0.055, 0.080)):
        q = P(0.04 + 0.103 * k, -0.035)
        w = 0.013 + 0.05 * L
        S(cv, poly([(q[0] - w, q[1] + 0.016), (q[0] + w, q[1] + 0.016), (q[0] + 0.002, q[1] + 0.016 + L)]), '#e4f6ff', bv=0.007, gl=0.8, sh=0.15, ol=0.45, ow=0.007)
    S(cv, KP.tube([P(-0.02, -0.03), P(0.25, -0.045), P(0.5, -0.03), P(0.75, -0.045), P(1.02, -0.03)], (0.034, 0.046, 0.038, 0.048, 0.034)), '#f8fdff', bv=0.016, gl=0.4, sh=0.15, ol=0.35)
    return fin(cv, 'steel')


# ================================================================================================= 8
@reg
def augmentation_boutique():
    """a shop-window bust that wears its fashion in the skin"""
    cv = Canvas(7107)
    K.interior(cv, '#1c0a30', '#7a2a8c', 0.5, 0.42)
    for x in np.arange(-0.02, 1.05, 0.088):                                   # a pleated curtain
        cv.mul(blur(rect(x, 0, x + 0.030, 1.0), 0.014), 0.42)
    for m, c in ((sub(rrect(0.115, 0.115, 0.885, 1.2, 0.13), rrect(0.139, 0.139, 0.861, 1.2, 0.11)), '#ff3cc8'), (sub(rrect(0.185, 0.185, 0.815, 1.2, 0.10), rrect(0.200, 0.200, 0.800, 1.2, 0.09)), '#8a5cff')):
        cv.glow(m, c, 0.035, 0.95)
        cv.over(lighten(c, 0.45), m)
    hx, hy, s = 0.500, 0.375, 0.158
    q = lambda x, y: (hx + x * s, hy + y * s)
    skin = hgrad('#ffeef2', '#9c74cc', 0.33, 0.74)
    bust_ = KP.curve_m([(0.415, 0.60), (0.418, 0.70), (0.385, 0.755), (0.26, 0.805), (0.155, 0.875), (0.115, 1.06), (0.885, 1.06), (0.845, 0.875), (0.74, 0.805), (0.615, 0.755), (0.582, 0.70), (0.585, 0.60)])
    S(cv, bust_, hgrad('#efd2ea', '#7a54b2', 0.18, 0.85), bv=0.05, gl=0.4, sh=0.5)
    cv.mul(blur(ell(0.505, 0.655, 0.105, 0.050), 0.018) * bust_, 0.50)
    half = [(0.0, -1.46), (0.48, -1.37), (0.85, -1.05), (1.00, -0.50), (0.97, 0.00), (0.90, 0.42), (0.74, 0.88), (0.46, 1.28), (0.16, 1.47)]
    head = KP.curve_m([q(x, y) for x, y in half] + [q(-x, y) for x, y in half[::-1] if x])
    S(cv, head, skin, bv=0.06, gl=0.45, sh=0.2, ol=0.6)
    # --- the pattern: scales in all colours on cheek, jaw and neck
    zone = KP.curve_m([q(0.98, -0.35), q(0.42, 0.18), q(0.30, 0.62), q(0.42, 1.02), q(0.20, 1.40), (0.505, 0.640), (0.500, 0.700), (0.520, 0.770), (0.640, 0.860), (0.80, 0.90), (0.86, 0.80), (0.70, 0.62), q(1.2, 0.5)])
    zone = zone * np.maximum(head, bust_)
    t = np.mod((YN - 0.28) * 1.7 + (XN - 0.5) * 0.9, 1.0)
    cv.over(ramp(t, RAINBOW), blur(zone, 0.004) * 0.90)
    d = 0.052
    sc = Z()
    for j in range(16):
        y = 0.28 + j * d * 0.62
        for i in range(10):
            x = 0.48 + (i + 0.5 * (j % 2)) * d
            sc = np.maximum(sc, arc(x, y, d * 0.5, d * 0.62, 10, 170, 0.0085))
    cv.over('#3a1470', sc * zone * 0.60)
    cv.add('#ffffff', shift(sc, -0.004, -0.008) * zone * 0.50)
    cv.mul(blur(line([q(0.80, 0.75), q(0.46, 1.27), q(0.10, 1.47)], 0.03), 0.012) * bust_ * (1 - head), 0.5)
    # --- features
    shade = '#7d4a94'
    for g in (-1, 1):
        cv.over(shade, blur(ell(*q(g * 0.44, -0.23), 0.36 * s, 0.20 * s), 0.014) * 0.42)
        cv.over('#5a2c6c', KP.tube([q(g * 0.12, -0.50), q(g * 0.44, -0.66), q(g * 0.80, -0.50)], (0.008, 0.017, 0.007)) * 0.85)
    cv.over(shade, blur(union(KP.tube([q(0.13, -0.25), q(0.15, 0.20), q(0.23, 0.42)], (0.010, 0.014, 0.020)), ell(*q(0.0, 0.52), 0.15 * s, 0.035 * s)), 0.006) * 0.60)
    cv.add('#ffffff', blur(KP.tube([q(-0.03, -0.25), q(-0.03, 0.34)], (0.010, 0.018)), 0.006) * 0.45)
    lid = KP.curve_m([q(-0.72, -0.20), q(-0.45, -0.36), q(-0.17, -0.17), q(-0.42, -0.08)])       # the closed eye
    D(cv, lid, '#e07ad0', bv=0.008, gl=0.4, ol=0.2)
    cv.over('#2a0e38', KP.tube([q(-0.78, -0.20), q(-0.45, -0.045), q(-0.14, -0.16)], (0.008, 0.017, 0.008)))
    cv.over('#2a0e38', lines([[q(-0.70, -0.13), q(-0.80, 0.03)], [q(-0.52, -0.06), q(-0.57, 0.11)], [q(-0.33, -0.06), q(-0.31, 0.10)]], 0.009))
    D(cv, KP.curve_m([q(-0.36, 0.83), q(-0.13, 0.72), q(0.0, 0.76), q(0.13, 0.72), q(0.36, 0.83), q(0.0, 0.88)]), '#c81c84', bv=0.008, gl=0.4, ol=0.3)
    D(cv, KP.curve_m([q(-0.34, 0.85), q(0.0, 0.88), q(0.34, 0.85), q(0.17, 1.03), q(-0.17, 1.03)]), '#f04aa8', bv=0.010, gl=0.9, ol=0.3)
    # --- the ring of light over the other eye
    ex, ey = q(0.44, -0.20)
    cv.over('#0c1a34', ell(ex, ey, 0.060))
    for r_, w_, c in ((0.066, 0.017, '#28e4ff'), (0.034, 0.010, '#b8fbff')):
        m = ring(ex, ey, r_, r_, w_, soft=1.0)
        cv.glow(m, '#18d8ff', 0.020, 1.0)
        cv.over(lighten(c, 0.35), m)
    cv.over('#ffffff', ell(ex, ey, 0.013))
    beam(cv, [(ex + 0.066, ey), (ex + 0.105, ey + 0.004), (ex + 0.118, ey + 0.055)], '#28e4ff', 0.011)
    cv.add('#ff48d0', rim(union(head, bust_), 0.016) * np.clip((XN - 0.55) / 0.15, 0, 1) * 0.75)
    for k in range(7):                                                       # a necklace of memory beads
        a = math.radians(30 + 20 * k)
        dot(cv, 0.5 + 0.155 * math.cos(a), 0.775 + 0.085 * math.sin(a), 0.0145, '#58f0ff', 1.2)
    return fin(cv, 'steel')


# ================================================================================================= 9
@reg
def unified_field_institute():
    """four streams of light fall into one point"""
    cv = Canvas(7108)
    K.interior(cv, '#040818', '#1c3072', 0.5, 0.36)
    K.stars(cv, 34, region=lambda x, y: y < 0.72)
    cx, cy = 0.5, 0.365
    # --- the plinth: a round desk of stone on a step
    for rx, ry, y0, y1, c in ((0.400, 0.075, 0.885, 1.05, '#7480a4'), (0.265, 0.052, 0.755, 0.880, '#a2acc8')):
        m = union(rect(cx - rx, y0, cx + rx, y1), ell(cx, y1, rx, ry), ell(cx, y0, rx, ry))
        S(cv, m, hgrad(lighten(c, 0.20), darken(c, 0.55), cx - rx, cx + rx), bv=0.010, gl=0.2, sh=0.4, grad=0)
        D(cv, ell(cx, y0, rx, ry), rgrad(cx, y0, rx, '#ffffff', c, 0.8), bv=0.006, gl=0.2, ol=0.4)
    cv.mul(union(*[rect(cx + 0.265 * q - 0.007, 0.805 - 0.02 * q * q, cx + 0.265 * q + 0.007, 0.918 - 0.02 * q * q) for q in (-0.75, -0.40, 0.0, 0.40, 0.75)]), 0.38)
    cv.add('#c8d8ff', blur(poly([(cx - 0.015, cy), (cx + 0.015, cy), (cx + 0.19, 0.755), (cx - 0.19, 0.755)]), 0.016) * 0.45)
    # --- the streams: thin tail, full body, thin again where they meet
    cols = [('#ff2434', 188), ('#2f86ff', 278), ('#ffc21c', 8), ('#1fd65a', 98)]
    N = 64
    arms = []
    for c, a0 in cols:
        pts, w = [], []
        for i in range(N + 1):
            t = i / float(N)
            a = math.radians(a0 + 315 * t ** 1.10)
            r = 0.440 * (1 - t) ** 1.0 + 0.004
            pts.append((cx + 1.02 * r * math.cos(a), cy + 0.80 * r * math.sin(a)))
            w.append(0.012 + 0.098 * math.sin(math.pi * min(1.0, t * 1.02)) ** 0.8 * (1 - 0.55 * t))
        arms.append((c, pts, w))
    for c, pts, w in arms:
        cv.glow(KP.tube(pts, w), c, 0.030, 0.65)
    for c, pts, w in arms:
        m = KP.tube(pts, w)
        cv.mul(np.clip(blur(m, 0.010) - m, 0, 1), 0.65)
        cv.over(darken(c, 0.10), m * 0.95)
        cv.add(lighten(c, 0.30), blur(KP.tube(pts, [q * 0.50 for q in w]), 0.005) * 0.80)
        cv.add('#ffffff', KP.tube(pts, [q * 0.15 for q in w]) * 0.75)
    cv.add('#ffffff', np.clip(np.exp(-np.hypot(XN - cx, (YN - cy) * 1.1) / 0.060), 0, 1).astype(np.float32))
    cv.add('#ffffff', star(cx, cy, 0.200, 4, 0.10, soft=1.4) * 0.95)
    cv.add('#e8f0ff', star(cx, cy, 0.110, 4, 0.16, rot=-math.pi / 4, soft=1.4) * 0.7)
    cv.over('#ffffff', ell(cx, cy, 0.044, soft=2.0))
    return fin(cv, 'steel')


# ================================================================================================= 10
def _bio(kind, x, y, r):
    """silhouettes of living things in a cell with half size r: (solid mask, mask of the cuts)"""
    q = lambda u, v: (x + u * r, y + v * r)
    T = lambda pts, w: KP.tube([q(*p) for p in pts], [i * r for i in w])
    M = lambda pts: KP.curve_m([q(*p) for p in pts])
    e = lambda u, v, a, b=None: ell(*q(u, v), a * r, (a if b is None else b) * r)
    cut = Z()
    if kind == 'leaf':
        m = union(M([(-0.55, 0.62), (-0.66, 0.05), (-0.30, -0.52), (0.30, -0.82), (0.84, -0.90), (0.80, -0.30), (0.50, 0.28), (0.05, 0.62), (-0.35, 0.72)]), T([(-0.90, 0.95), (-0.45, 0.55)], (0.13, 0.10)))
        cut = T([(-0.48, 0.58), (0.10, 0.0), (0.62, -0.68)], (0.13, 0.10, 0.05))
        for a, b in (((-0.18, 0.28), (-0.46, -0.05)), ((0.10, 0.0), (-0.14, -0.42)), ((0.36, -0.30), (0.20, -0.66)), ((-0.18, 0.28), (0.22, 0.38)), ((0.10, 0.0), (0.50, 0.04)), ((0.36, -0.30), (0.68, -0.30))):
            cut = union(cut, T([a, b], (0.08, 0.05)))
    elif kind == 'fish':
        m = union(M([(-0.92, 0.04), (-0.55, -0.36), (-0.02, -0.48), (0.42, -0.20), (0.62, 0.0), (0.42, 0.22), (-0.02, 0.48), (-0.55, 0.42)]), poly([q(0.42, 0.0), q(0.95, -0.50), q(0.80, 0.0), q(0.95, 0.50)]),
                  poly([q(-0.25, -0.38), q(0.05, -0.78), q(0.30, -0.30)]), poly([q(-0.12, 0.36), q(0.12, 0.74), q(0.26, 0.28)]))
        cut = union(e(-0.60, -0.06, 0.085), arc(*q(-0.72, 0.03), 0.40 * r, 0.36 * r, -50, 50, 0.07 * r))
    elif kind == 'bird':
        m = union(M([(0.98, -0.44), (0.68, -0.62), (0.40, -0.78), (0.10, -0.64), (-0.08, -0.28), (-0.50, 0.08), (-1.0, 0.36), (-0.92, 0.56), (-0.36, 0.46), (0.10, 0.52), (0.50, 0.26), (0.64, -0.14), (0.70, -0.34)]),
                  T([(0.06, 0.45), (0.04, 0.80)], (0.09, 0.08)), T([(0.26, 0.42), (0.28, 0.80)], (0.09, 0.08)), T([(-0.75, 0.90), (0.0, 0.80), (0.85, 0.88)], (0.10, 0.16, 0.10)))
        cut = union(e(0.44, -0.50, 0.075), T([(0.10, -0.15), (-0.10, 0.18), (-0.55, 0.28)], (0.05, 0.10, 0.05)))
    elif kind == 'beetle':
        legs = Z()
        for g in (-1, 1):
            for a in ([(0.30, -0.18), (0.72, -0.36), (0.82, -0.66)], [(0.36, 0.15), (0.86, 0.14), (0.98, 0.36)], [(0.30, 0.45), (0.68, 0.62), (0.74, 0.96)], [(0.10, -0.66), (0.30, -0.86), (0.20, -1.0)]):
                legs = union(legs, T([(g * u, v) for u, v in a], (0.13, 0.12, 0.09)))
        m = union(legs, e(0, 0.22, 0.50, 0.68), e(0, -0.42, 0.36, 0.24), e(0, -0.66, 0.20, 0.17))
        cut = union(T([(0, -0.14), (0, 0.88)], (0.08, 0.08)), arc(*q(0, 0.02), 0.44 * r, 0.24 * r, 190, 350, 0.08 * r), e(-0.24, 0.30, 0.10), e(0.24, 0.30, 0.10))
    elif kind == 'mushroom':
        m = union(M([(-0.92, 0.10), (-0.84, -0.36), (-0.45, -0.78), (0.0, -0.88), (0.45, -0.78), (0.84, -0.36), (0.92, 0.10), (0.45, 0.20), (0, 0.22), (-0.45, 0.20)]), T([(0, 0.10), (0.03, 0.50), (-0.02, 0.88)], (0.34, 0.36, 0.52)))
        cut = union(e(-0.42, -0.32, 0.15, 0.13), e(0.12, -0.55, 0.14, 0.11), e(0.48, -0.18, 0.13, 0.11), T([(-0.24, 0.27), (0.26, 0.27)], (0.05, 0.05)))
    elif kind == 'flower':
        m = union(*[e(0.42 * math.cos(math.radians(a)), -0.28 + 0.42 * math.sin(math.radians(a)), 0.285) for a in range(-90, 270, 72)])
        m = union(m, T([(0, 0.1), (0.02, 0.98)], (0.12, 0.13)), M([(0.02, 0.85), (0.18, 0.52), (0.70, 0.42), (0.52, 0.76)]), M([(0.0, 0.92), (-0.18, 0.64), (-0.66, 0.58), (-0.48, 0.88)]))
        cut = union(e(0, -0.28, 0.20), *[T([(0.27 * math.cos(math.radians(a)), -0.28 + 0.27 * math.sin(math.radians(a))), (0.58 * math.cos(math.radians(a)), -0.28 + 0.58 * math.sin(math.radians(a)))], (0.05, 0.06)) for a in range(-54, 306, 72)])
    elif kind == 'lizard':
        m = union(T([(-0.52, -0.10), (-0.24, 0.06), (0.10, 0.12), (0.42, 0.16), (0.74, 0.08), (0.92, -0.20), (0.80, -0.52), (0.54, -0.56), (0.46, -0.36), (0.62, -0.28)], (0.30, 0.46, 0.50, 0.36, 0.24, 0.19, 0.16, 0.13, 0.11, 0.08)),
                  M([(-1.02, -0.06), (-0.86, -0.30), (-0.62, -0.46), (-0.40, -0.34), (-0.34, -0.08), (-0.52, 0.12), (-0.86, 0.12)]))
        for i in range(6):                                                   # the comb
            u = -0.44 + 0.155 * i
            v = -0.24 + 0.06 * abs(i - 2.5) + 0.04 * i * 0.5
            m = union(m, poly([q(u - 0.085, v + 0.14), q(u + 0.02, v - 0.13), q(u + 0.095, v + 0.14)]))
        for a in ([(-0.30, 0.18), (-0.58, 0.38), (-0.42, 0.66), (-0.62, 0.70)], [(-0.14, 0.22), (0.02, 0.46), (-0.12, 0.68), (-0.28, 0.74)], [(0.30, 0.22), (0.10, 0.46), (0.30, 0.68), (0.12, 0.74)], [(0.44, 0.20), (0.66, 0.42), (0.56, 0.68), (0.76, 0.72)]):
            m = union(m, T(a, (0.17, 0.15, 0.12, 0.10)))
        m = union(m, T([(-0.98, 0.84), (0.0, 0.80), (0.98, 0.86)], (0.10, 0.15, 0.10)))
        cut = union(e(-0.66, -0.18, 0.090), T([(-0.96, 0.00), (-0.70, 0.02), (-0.56, -0.02)], (0.04, 0.06, 0.05)))
    elif kind == 'shell':
        m = union(poly([q(-0.30, 0.86), q(0.30, 0.86), q(0.22, 0.60), q(-0.22, 0.60)]), poly([q(0, 0.82)] + [q(0.92 * math.cos(math.radians(a)), 0.10 + 0.86 * math.sin(math.radians(a))) for a in range(-190, 11, 10)]))
        m = union(m, *[e(0.88 * math.cos(math.radians(a)), 0.06 + 0.82 * math.sin(math.radians(a)), 0.155) for a in range(-184, 5, 23)])
        cut = union(*[T([(0.0, 0.66), (0.90 * math.cos(math.radians(a)), 0.06 + 0.84 * math.sin(math.radians(a)))], (0.03, 0.085)) for a in range(-172, 0, 23)])
    else:                                                                    # a tree
        m = union(T([(0, 0.95), (0, 0.55), (0.0, 0.05)], (0.34, 0.20, 0.16)), T([(0, 0.40), (0.36, 0.02)], (0.12, 0.09)), T([(0, 0.46), (-0.36, 0.08)], (0.12, 0.09)),
                  e(-0.48, -0.10, 0.38), e(0.48, -0.12, 0.38), e(-0.26, -0.50, 0.38), e(0.28, -0.52, 0.38), e(0, -0.20, 0.46), T([(-0.5, 0.95), (0.5, 0.95)], (0.08, 0.08)))
        cut = union(e(-0.36, 0.33, 0.06), e(0.40, 0.30, 0.06))
    return m, cut


@reg
def panspecies_gene_bank():
    """nine lit drawers, nine kinds of life"""
    cv = Canvas(7109)
    cv.fill(vgrad('#1d3a30', '#0a1712'))
    kinds = ('leaf', 'fish', 'bird', 'beetle', 'mushroom', 'flower', 'lizard', 'shell', 'tree')
    tint = ('#8df07a', '#5fe8d0', '#d8f27a', '#f2e06a', '#7af0a0', '#c4f07a', '#6af0b4', '#7ae4ec', '#9af07a')
    g, w = 0.2735, 0.1185
    for i, k in enumerate(kinds):
        x, y = 0.5 + (i % 3 - 1) * g, 0.5 + (i // 3 - 1) * g
        S(cv, rrect(x - w - 0.012, y - w - 0.012, x + w + 0.012, y + w + 0.012, 0.020), '#7f958c', bv=0.012, gl=0.6, sh=0.4, ol=0.7)
        m = rrect(x - w, y - w, x + w, y + w, 0.012)
        c = tint[i]
        cv.over(rgrad(x - 0.02, y - 0.03, w * 1.45, lighten(c, 0.72), darken(c, 0.30), 1.2), m)
        cv.mul(np.clip(m - blur(shift(m, 0.012, 0.016), 0.014), 0, 1), 0.55)
        s_, cut = _bio(k, x, y, w * 0.86)
        s_ = s_ * (1 - cut * 0.85)
        cv.over('#ffffff', blur(shift(s_, 0.006, 0.008), 0.004) * m * 0.35)
        cv.over(vgrad('#12422e', '#06140e', y - w, y + w), s_ * m)
        cv.add('#ffffff', poly([(x - w, y - w), (x - w * 0.1, y - w), (x - w, y + w * 0.35)]) * m * 0.16)
        cv.glow(m, c, 0.022, 0.22)
    return fin(cv, 'steel')


def _face_calm(cv, hx, hy, hr, skin, smile=1.0, lash='#3a2014'):
    """closed eyes, a nose and a small smile on a head that is already there (hr = half width)"""
    q = lambda u, v: (hx + u * hr, hy + v * hr)
    dark = np.clip(C(skin) * np.float32([0.55, 0.38, 0.34]), 0, 1)
    warm = np.clip(C(skin) * np.float32([1.05, 0.72, 0.64]), 0, 1)
    cv.over(warm, blur(union(ell(*q(-0.50, 0.32), 0.24 * hr, 0.17 * hr), ell(*q(0.50, 0.32), 0.24 * hr, 0.17 * hr)), 0.10 * hr) * 0.45)
    for g in (-1, 1):
        cv.over(lash, KP.tube([q(g * 0.60, 0.00), q(g * 0.38, 0.09), q(g * 0.16, 0.00)], (0.05 * hr, 0.13 * hr, 0.05 * hr)) * 0.95)
        cv.over(lash, KP.tube([q(g * 0.66, -0.24), q(g * 0.38, -0.33), q(g * 0.14, -0.24)], (0.05 * hr, 0.09 * hr, 0.05 * hr)) * 0.70)
    cv.over(dark, blur(KP.tube([q(0.05, 0.08), q(0.12, 0.30), q(-0.02, 0.36)], (0.05 * hr, 0.08 * hr, 0.09 * hr)), 0.03 * hr) * 0.50)
    cv.over('#a8473c', KP.tube([q(-0.28, 0.56), q(0, 0.56 + 0.10 * smile), q(0.28, 0.56)], (0.05 * hr, 0.13 * hr, 0.05 * hr)) * 0.90)


@reg
def homo_superior_academy():
    """a student who no longer needs the bench"""
    cv = Canvas(7110)
    cv.fill(vgrad('#f1dfb4', '#c39a58', 0.0, 0.9))
    for y in np.arange(0.075, 0.86, 0.095):                                   # blocks of the wall
        cv.mul(rect(-0.1, y, 1.1, y + 0.007), 0.22)
    niche = union(ell(0.5, 0.40, 0.340, 0.345), rect(0.16, 0.40, 0.84, 0.90))
    S(cv, union(ell(0.5, 0.40, 0.372, 0.378), rect(0.128, 0.40, 0.872, 0.90)), '#fff3d2', bv=0.014, gl=0.3, sh=0.3)
    cv.over(rgrad(0.5, 0.34, 0.56, '#e8962c', '#3a1606', 0.85), niche)
    cv.mul(np.clip(niche - blur(shift(niche, 0.015, 0.025), 0.025), 0, 1), 0.65)
    S(cv, rect(-0.1, 0.862, 1.1, 1.05), vgrad('#fff0cc', '#b88a4c', 0.862, 1.0), bv=0.010, gl=0.3, sh=0.2)
    cv.mul(blur(ell(0.5, 0.918, 0.205, 0.026), 0.010), 0.85)                   # the shadow far below shows that the student floats
    for x in (0.125, 0.875):
        K.columns(cv, x - 0.09, x + 0.09, 0.045, 0.930, 1, '#fffaf0', 0.120)
    # --- the rings of the orrery round the head
    hx, hy, hr = 0.500, 0.350, 0.080
    cv.add('#ffcf70', blur(ell(hx, hy, 0.17), 0.05) * 0.55)
    beads = ((0.125, 205, 0.016), (0.125, 330, 0.013), (0.172, 250, 0.018), (0.172, 20, 0.014), (0.219, 300, 0.020), (0.219, 172, 0.015), (0.266, 222, 0.022), (0.266, 340, 0.016))
    for r in (0.125, 0.172, 0.219, 0.266):
        m = ring(hx, hy, r, r, 0.0125)
        cv.mul(blur(shift(m, 0.004, 0.007), 0.004), 0.5)
        S(cv, m, '#ffd85e', bv=0.005, gl=0.8, sh=0.0, ol=0.35, ow=0.006)
    for r, a, s in beads:
        S(cv, ell(hx + r * math.cos(math.radians(a)), hy + r * math.sin(math.radians(a)), s * 1.15), '#fff0a8', bv=0.010, gl=0.9, sh=0.35, ol=0.6, ow=0.007)
    # --- the student
    wh = '#fffdf6'
    robe = KP.curve_m([(0.42, 0.640), (0.30, 0.645), (0.205, 0.695), (0.212, 0.762), (0.33, 0.800), (0.50, 0.808), (0.67, 0.800), (0.788, 0.762), (0.795, 0.695), (0.70, 0.645), (0.58, 0.640)])
    S(cv, robe, vgrad(wh, '#d8c8b0', 0.64, 0.81), bv=0.030, gl=0.15, sh=0.45)
    skin = '#c98d62'
    for g in (-1, 1):                                                        # crossed shins, bare feet
        S(cv, KP.tube([(0.5 + g * 0.255, 0.728), (0.5 + g * 0.08, 0.775), (0.5 - g * 0.085, 0.768)], (0.100, 0.085, 0.066)), vgrad(wh, '#dccdb6', 0.68, 0.81), bv=0.026, gl=0.15, sh=0.35)
        S(cv, KP.tube([(0.5 - g * 0.085, 0.770), (0.5 - g * 0.135, 0.757), (0.5 - g * 0.168, 0.735)], (0.050, 0.046, 0.030)), skin, bv=0.014, gl=0.15, sh=0.2)
    torso = KP.curve_m([(0.445, 0.452), (0.372, 0.480), (0.352, 0.535), (0.385, 0.620), (0.398, 0.705), (0.602, 0.705), (0.615, 0.620), (0.648, 0.535), (0.628, 0.480), (0.555, 0.452)])
    S(cv, torso, vgrad(wh, '#e4d6c0', 0.45, 0.70), bv=0.035, gl=0.15, sh=0.3)
    KP.folds(cv, torso, [[(0.45, 0.53), (0.47, 0.60), (0.46, 0.69)], [(0.55, 0.53), (0.54, 0.61), (0.555, 0.69)]], 0.016, 0.30)
    S(cv, poly([(0.392, 0.640), (0.608, 0.640), (0.606, 0.682), (0.394, 0.682)]), '#e8b03a', bv=0.010, gl=0.5, sh=0.2)
    S(cv, KP.tube([(0.5, 0.405), (0.5, 0.470)], (0.070, 0.088)), darken(skin, 0.12), bv=0.016, gl=0.1, sh=0)
    cv.over(skin, poly([(0.455, 0.462), (0.545, 0.462), (0.5, 0.540)]))
    S(cv, union(line([(0.448, 0.456), (0.5, 0.548)], 0.020), line([(0.552, 0.456), (0.5, 0.548)], 0.020)), '#e8b03a', bv=0.006, gl=0.5, sh=0.15)
    for g in (-1, 1):
        S(cv, KP.tube([(0.5 + g * 0.125, 0.510), (0.5 + g * 0.205, 0.605), (0.5 + g * 0.205, 0.682)], (0.090, 0.100, 0.115)), vgrad(wh, '#dfd0b8', 0.5, 0.69), bv=0.028, gl=0.15, sh=0.35)
        S(cv, ell(0.5 + g * 0.205, 0.705, 0.034, 0.022), skin, bv=0.012, gl=0.15, sh=0.15)
    S(cv, union(ell(hx - 0.079, hy + 0.012, 0.012, 0.021), ell(hx + 0.079, hy + 0.012, 0.012, 0.021)), darken(skin, 0.06), bv=0.006, sh=0)
    S(cv, KP.toon_m(hx, hy, hr, 0), skin, bv=0.030, gl=0.2, sh=0.2)
    _face_calm(cv, hx, hy + 0.004, hr, skin)
    S(cv, KP.curve_m([(hx - 0.086, hy + 0.012), (hx - 0.086, hy - 0.050), (hx - 0.045, hy - 0.098), (hx, hy - 0.106), (hx + 0.045, hy - 0.098), (hx + 0.086, hy - 0.050), (hx + 0.086, hy + 0.012), (hx + 0.066, hy - 0.030),
                      (hx + 0.030, hy - 0.055), (hx, hy - 0.060), (hx - 0.030, hy - 0.055), (hx - 0.066, hy - 0.030)]), '#2a1710', bv=0.014, gl=0.4, sh=0)
    S(cv, ell(hx, hy - 0.112, 0.030, 0.026), '#2a1710', bv=0.012, gl=0.4, sh=0.1)
    return fin(cv, 'steel')


@reg
def cryonic_sanctuary():
    """three glass sleepers, the middle one just within sight"""
    cv = Canvas(7111)
    cv.fill(rgrad(0.5, 0.42, 0.75, '#1c6f96', '#051226', 0.9))
    for x in (0.02, 0.345, 0.655, 0.98):                                      # ribs of the crypt
        S(cv, rect(x - 0.022, -0.02, x + 0.022, 0.9), vgrad('#2c5f80', '#0c2238', 0, 0.9), bv=0.012, gl=0.3, sh=0.3)
    cv.over(vgrad('#123a56', '#081a2c', 0.80, 1.0), band(0.80, 1.02))

    def pod(cx, top, base, w, main):
        g = rrect(cx - w / 2, top, cx + w / 2, base, w * 0.48)
        cv.glow(g, '#48dcff', 0.050, 0.55 if main else 0.32)
        S(cv, rrect(cx - w / 2 - 0.022, top - 0.022, cx + w / 2 + 0.022, base + 0.022, w * 0.54), hgrad('#eef7fc', '#6f8ba0', cx - w / 2, cx + w / 2), bv=0.018, gl=0.7, sh=0.5, grad=0)
        cv.over(rgrad(cx, (top + base) / 2 - 0.05, (base - top) * 0.62, '#2f9cc4', '#0a3a5c', 1.0) if main else vgrad('#5cc4e0', '#1a6a90', top, base), g)
        cv.mul(np.clip(g - blur(shift(g, 0.010, 0.014), 0.020), 0, 1), 0.55)
        return g
    # --- the two at the sides: only a shadow behind the frost
    for cx in (0.170, 0.830):
        g = pod(cx, 0.185, 0.815, 0.205, False)
        cv.over('#0c3a58', blur(KP.statue_robe(cx, 0.800, 0.555, robe=False), 0.012) * g * 0.75)
    # --- the one in the middle
    cx = 0.5
    g = pod(cx, 0.105, 0.870, 0.315, True)

    def sleeper():
        s, base = 0.700, 0.875
        body = KP.statue_robe(cx, base, s, robe=False)
        q = lambda x, y: (cx + x * s, base - y * s)
        suit = '#e6f4fa'
        S(cv, body * (YN > q(0, 0.80)[1]), vgrad(suit, '#7fb4cc', 0.3, 0.85), bv=0.020, gl=0.3, sh=0.35)
        cv.over('#2fb4dc', rect(q(-0.012, 0)[0], q(0, 0.70)[1], q(0.012, 0)[0], q(0, 0.46)[1]) * body * 0.8)
        for d_ in (1, -1):                                                   # arms crossed on the breast
            S(cv, KP.tube([q(-d_ * 0.150, 0.700), q(-d_ * 0.170, 0.590), q(d_ * 0.030, 0.625), q(d_ * 0.085, 0.668)], (0.082 * s, 0.076 * s, 0.062 * s, 0.054 * s)), suit, bv=0.016, gl=0.3, sh=0.35)
            S(cv, KP.tube([q(d_ * 0.085, 0.668), q(d_ * 0.125, 0.708)], (0.056 * s, 0.040 * s)), '#e2b698', bv=0.012, gl=0.1, sh=0.15)
        hx, hy = q(0, 0.892)
        hr = 0.072
        sk = '#e2b698'
        S(cv, KP.tube([(hx, hy + 0.04), (hx, hy + 0.085)], (0.060, 0.074)), darken(sk, 0.15), bv=0.016, gl=0.1, sh=0)
        S(cv, KP.toon_m(hx, hy, hr, 0), sk, bv=0.028, gl=0.2, sh=0.25)
        _face_calm(cv, hx, hy + 0.004, hr, sk, 0.5)
        S(cv, KP.curve_m([(hx - 0.078, hy + 0.020), (hx - 0.080, hy - 0.045), (hx - 0.042, hy - 0.088), (hx, hy - 0.096), (hx + 0.042, hy - 0.088), (hx + 0.080, hy - 0.045), (hx + 0.078, hy + 0.020), (hx + 0.060, hy - 0.022),
                          (hx + 0.030, hy - 0.046), (hx - 0.020, hy - 0.056), (hx - 0.058, hy - 0.026)]), '#5a3420', bv=0.014, gl=0.4, sh=0)
    inside(cv, g, sleeper)
    # --- frost and reflections on the glass
    n = noise(cv.rng, 26, 3)
    for cx, top, base, w, k in ((0.170, 0.185, 0.815, 0.205, 0.95), (0.830, 0.185, 0.815, 0.205, 0.95), (0.5, 0.105, 0.870, 0.315, 1.0)):
        g = rrect(cx - w / 2, top, cx + w / 2, base, w * 0.48)
        inn = blur(rrect(cx - w * 0.36, top + 0.045, cx + w * 0.36, base - (0.16 if k == 1.0 else 0.24), w * 0.36), 0.030)
        fr = np.clip((1 - inn) * 1.25 - 0.42 + (n - 0.5) * 0.9, 0, 1) * g
        cv.over('#e8fbff', fr.astype(np.float32) * 0.88 * k)
        cv.add('#ffffff', blur(rrect(cx - w * 0.37, top + 0.085, cx - w * 0.29, top + 0.42 * (base - top), 0.012), 0.004) * g * 0.75)
        cv.add('#d8f8ff', blur(rrect(cx + w * 0.33, top + 0.12, cx + w * 0.38, base - 0.16, 0.008), 0.004) * g * 0.45)
    S(cv, rrect(0.330, 0.850, 0.670, 0.925, 0.020), hgrad('#f2f9fd', '#7a93a6', 0.33, 0.67), bv=0.018, gl=0.6, sh=0.4, grad=0)
    for x in (0.42, 0.50, 0.58):
        dot(cv, x, 0.888, 0.012, '#4affc0', 1.5)
    for x in (0.170, 0.830):
        S(cv, rrect(x - 0.120, 0.800, x + 0.120, 0.862, 0.018), hgrad('#d4e2ec', '#6a8296', x - 0.12, x + 0.12), bv=0.016, gl=0.5, sh=0.35, grad=0)
    # --- mist on the floor
    n2 = noise(cv.rng, 7, 3)
    top_ = 0.885 + 0.045 * np.sin(XN * 11.0 + 0.6) + 0.12 * (0.5 - n2)
    mist = np.clip((YN - top_) / 0.060, 0, 1).astype(np.float32)
    cv.over(vgrad('#dcf6ff', '#8fcfe8', 0.86, 1.0), blur(mist, 0.008) * 0.86)
    return fin(cv, 'steel')


def biohazard(cx, cy, r, rot_=0.0):
    """mask of the three-horned sign, r = distance from the middle to the tips"""
    e = r / 26.0
    out, inn = Z(), Z()
    for a in (-90, 30, 150):
        q = math.radians(a + rot_)
        out = np.maximum(out, ell(cx + 11 * e * math.cos(q), cy + 11 * e * math.sin(q), 15 * e))
    for a in (-90, 30, 150):
        q = math.radians(a + rot_)
        inn = np.maximum(inn, ell(cx + 15.4 * e * math.cos(q), cy + 15.4 * e * math.sin(q), 10.6 * e))
        inn = np.maximum(inn, KP.tube([(cx + 20 * e * math.cos(q), cy + 20 * e * math.sin(q)), (cx + 30 * e * math.cos(q), cy + 30 * e * math.sin(q))], (5.0 * e, 6.5 * e)))
    m = sub(out, inn)
    m = sub(m, ell(cx, cy, 3.4 * e))
    for a in (90, 210, 330):
        q = math.radians(a + rot_)
        m = sub(m, KP.tube([(cx + 2 * e * math.cos(q), cy + 2 * e * math.sin(q)), (cx + 7.5 * e * math.cos(q), cy + 7.5 * e * math.sin(q))], (1.6 * e, 1.6 * e)))
    for a in (-90, 30, 150):                                                 # the ring between the horns
        m = np.maximum(m, ring(cx, cy, 12.6 * e, 12.6 * e, 3.6 * e) * ell(cx + 15.4 * e * math.cos(math.radians(a + rot_)), cy + 15.4 * e * math.sin(math.radians(a + rot_)), 9.0 * e))
    return m


@reg
def biocontainment_citadel():
    """nobody goes through this door in ordinary clothes"""
    cv = Canvas(7112)
    cv.fill(rgrad(0.42, 0.30, 0.80, '#6e7340', '#15180f', 0.8))
    for x in (0.10, 0.90):                                                   # armour plates of the wall
        cv.mul(rect(x - 0.004, 0, x + 0.004, 1), 0.5)
    for y in (0.16, 0.50, 0.80):
        cv.mul(rect(-0.1, y - 0.004, 1.1, y + 0.004), 0.45)
    cx, cy = 0.435, 0.480
    hexm = lambda r: regpoly(cx, cy, r, 6)
    S(cv, hexm(0.455), agrad('#a9b0a4', '#3c423a', 60), bv=0.026, gl=0.5, sh=0.6)
    band_ = sub(hexm(0.420), hexm(0.345))
    st = np.clip((np.abs(np.mod((XN + YN) / 0.105, 1.0) - 0.5) - 0.25) / 0.05 + 0.5, 0, 1).astype(np.float32)
    D(cv, band_, np.asarray(C('#f7cf1e') * st[..., None] + C('#15140e') * (1 - st[..., None]), np.float32), bv=0.012, gl=0.35, ol=0.5)
    S(cv, hexm(0.340), agrad('#747b70', '#23271f', 60), bv=0.018, gl=0.35, sh=0.4)
    seams = lines([[(cx, cy), (cx + 0.34 * math.cos(math.radians(a)), cy + 0.34 * math.sin(math.radians(a)))] for a in range(0, 360, 60)], 0.012)
    cv.mul(seams, 0.65)
    cv.add('#e8f0c0', shift(seams, 0.006, 0.008) * hexm(0.33) * 0.16)
    for a in range(30, 390, 60):
        q = math.radians(a)
        S(cv, ell(cx + 0.262 * math.cos(q), cy + 0.262 * math.sin(q), 0.016), '#b7beae', bv=0.008, gl=0.7, sh=0.3, ol=0.5, ow=0.006)
    sign = biohazard(cx, cy + 0.020, 0.248)
    cv.glow(sign, '#e8e020', 0.030, 0.35)
    S(cv, sign, vgrad('#fff04a', '#eab60a', 0.25, 0.75), bv=0.010, gl=0.4, sh=0.4, ol=0.65)
    # --- the lamp over the door
    cv.add('#f2f26a', blur(poly([(0.36, 0.055), (0.51, 0.055), (0.80, 0.85), (0.07, 0.85)]), 0.035) * 0.28)
    dot(cv, 0.435, 0.072, 0.026, '#f6ff5a', 2.2)
    cv.over(vgrad('#4a4e34', '#1b1d14', 0.86, 1.0), band(0.875, 1.02))
    cv.add('#e8e878', blur(ell(0.42, 0.93, 0.26, 0.03), 0.02) * 0.35)
    # --- the guard in a yellow suit: stop
    x, base = 0.750, 0.965
    ye, yd, rb = '#ffd21f', '#c98a08', '#23251f'
    for g in (-1, 1):
        S(cv, KP.tube([(x + g * 0.050, base - 0.28), (x + g * 0.062, base - 0.15), (x + g * 0.062, base - 0.045)], (0.110, 0.098, 0.090)), vgrad(ye, yd, base - 0.3, base), bv=0.028, gl=0.4, sh=0.4)
        S(cv, KP.tube([(x + g * 0.060, base - 0.060), (x + g * 0.064, base - 0.018), (x + g * 0.088, base - 0.014)], (0.090, 0.066, 0.052)), rb, bv=0.016, gl=0.6, sh=0.3)
    S(cv, KP.tube([(x + 0.100, base - 0.485), (x + 0.150, base - 0.370), (x + 0.120, base - 0.255)], (0.092, 0.084, 0.080)), vgrad(ye, yd, base - 0.5, base - 0.2), bv=0.026, gl=0.4, sh=0.35)
    S(cv, ell(x + 0.114, base - 0.232, 0.036, 0.038), rb, bv=0.014, gl=0.6, sh=0.2)
    suit = KP.curve_m([(x - 0.050, base - 0.560), (x - 0.120, base - 0.525), (x - 0.128, base - 0.420), (x - 0.112, base - 0.290), (x - 0.118, base - 0.215), (x + 0.118, base - 0.215), (x + 0.112, base - 0.290),
                       (x + 0.128, base - 0.420), (x + 0.120, base - 0.525), (x + 0.050, base - 0.560)])
    S(cv, suit, vgrad(ye, yd, base - 0.56, base - 0.18), bv=0.036, gl=0.45, sh=0.4)
    S(cv, rect(x - 0.120, base - 0.345, x + 0.120, base - 0.312) * suit, rb, bv=0.008, gl=0.4, sh=0.1)
    S(cv, line([(x, base - 0.54), (x, base - 0.35)], 0.012), '#a87004', bv=0.003, gl=0.2, sh=0)
    S(cv, KP.curve_m([(x - 0.108, base - 0.560), (x - 0.120, base - 0.660), (x - 0.090, base - 0.760), (x, base - 0.800), (x + 0.090, base - 0.760), (x + 0.120, base - 0.660), (x + 0.108, base - 0.560), (x, base - 0.525)]),
      vgrad('#ffe04a', '#e0a010', base - 0.80, base - 0.54), bv=0.036, gl=0.5, sh=0.4)
    vis = rrect(x - 0.082, base - 0.735, x + 0.082, base - 0.590, 0.050)
    S(cv, rrect(x - 0.094, base - 0.747, x + 0.094, base - 0.578, 0.058), rb, bv=0.010, gl=0.5, sh=0)
    cv.over('#e0a87e', vis)
    KP.front_face(cv, x, base - 0.662, 0.098, '#e0a87e', '#2a1c14', -1, 0)
    cv.over('#7ad8d0', vis * 0.20)
    cv.add('#ffffff', poly([(x - 0.075, base - 0.61), (x - 0.030, base - 0.735), (x + 0.005, base - 0.735), (x - 0.045, base - 0.60)]) * vis * 0.55)
    S(cv, union(ell(x - 0.045, base - 0.548, 0.030), ell(x + 0.045, base - 0.548, 0.030)), '#5b6058', bv=0.012, gl=0.6, sh=0.3)
    # raised hand
    S(cv, KP.tube([(x - 0.105, base - 0.480), (x - 0.205, base - 0.395), (x - 0.225, base - 0.515)], (0.092, 0.082, 0.074)), vgrad(ye, yd, base - 0.55, base - 0.33), bv=0.026, gl=0.4, sh=0.5)
    hx, hy = x - 0.228, base - 0.555
    fing = union(*[KP.tube([(hx + k * 0.017, hy - 0.010), (hx + k * 0.023, hy - 0.078 + 0.010 * abs(k))], (0.021, 0.017)) for k in (-1.5, -0.5, 0.5, 1.5)])
    S(cv, union(ell(hx, hy, 0.038, 0.040), fing, KP.tube([(hx + 0.028, hy + 0.012), (hx + 0.060, hy - 0.022)], (0.022, 0.018))), rb, bv=0.012, gl=0.7, sh=0.5, ol=0.5)
    cv.add('#f6f6a0', rim(union(ell(hx, hy, 0.038, 0.040), fing), 0.010) * 0.6)
    return fin(cv, 'steel')


@reg
def xenophysiology_institute():
    """something with six arms looks back at its visitors"""
    cv = Canvas(7113)
    K.interior(cv, '#120a24', '#50308a', 0.5, 0.46)
    for x in (0.055, 0.945):                                                 # shelves with small jars on both sides
        for y in (0.33, 0.60, 0.87):
            cv.over('#2c1c4c', rect(x - 0.12, y, x + 0.12, y + 0.022))
            for k in (-0.045, 0.045):
                cv.over(('#5af0c0', '#ff9ad0', '#9ac0ff')[int(cv.rng.integers(3))], rrect(x + k - 0.026, y - 0.10, x + k + 0.026, y, 0.012) * 0.55)
    x0, x1, top, base = 0.165, 0.835, 0.150, 0.845
    g = rrect(x0, top, x1, base, 0.05)
    cv.glow(g, '#28e0c8', 0.050, 0.55)
    cv.over(rgrad(0.5, 0.44, 0.56, '#35c8b8', '#07334c', 1.0), g)
    cv.mul(blur(union(rect(x0, top, x0 + 0.05, base), rect(x1 - 0.05, top, x1, base)), 0.02) * g, 0.45)
    # --- the creature
    arms = [([(0.42, 0.465), (0.315, 0.480), (0.245, 0.385), (0.275, 0.275), (0.330, 0.275)], (0.088, 0.070, 0.056, 0.042, 0.030)),
            ([(0.43, 0.520), (0.330, 0.600), (0.235, 0.585), (0.215, 0.500)], (0.088, 0.068, 0.052, 0.030)),
            ([(0.46, 0.560), (0.405, 0.700), (0.325, 0.770), (0.265, 0.715)], (0.088, 0.068, 0.052, 0.030))]
    both = []
    for pts, w in arms:
        both += [(pts, w), ([(1 - x, y) for x, y in pts], w)]
    both[1] = ([(0.58, 0.465), (0.690, 0.470), (0.752, 0.370), (0.758, 0.262)], (0.088, 0.070, 0.056, 0.040))       # this arm lays its hand on the glass
    body = KP.curve_m([(0.5, 0.195), (0.415, 0.215), (0.352, 0.285), (0.345, 0.375), (0.395, 0.450), (0.415, 0.530), (0.445, 0.595), (0.5, 0.615), (0.555, 0.595), (0.585, 0.530), (0.605, 0.450), (0.655, 0.375), (0.648, 0.285), (0.585, 0.215)])
    arm_m = union(*[KP.tube(p, w) for p, w in both])
    hand_ = union(*[KP.tube([(0.758, 0.262), (0.758 + 0.052 * math.cos(a), 0.262 + 0.052 * math.sin(a))], (0.030, 0.026)) for a in (-2.5, -1.9, -1.2, -0.6)])
    allm = union(arm_m, body, hand_)
    keep = cv.img.copy()
    for (p, w) in both:
        S(cv, KP.tube(p, w), '#9a62f0', bv=0.022, gl=0.9, sh=0.15, ol=0.5)
    S(cv, hand_, '#b884ff', bv=0.010, gl=0.8, sh=0.1, ol=0.4)
    S(cv, body, vgrad('#c89aff', '#7a42dc', 0.2, 0.6), bv=0.050, gl=0.9, sh=0.15, ol=0.55)
    a = (allm * 0.70 + (1 - allm))[..., None]                                 # it is a jelly: the water shines through
    cv.img = (keep * (1 - a) + cv.img * a).astype(np.float32)
    cv.add('#ecd8ff', rim(allm, 0.014) * 0.70)
    # --- organs
    for (p, w), c in zip(both, ('#ff9ae0', '#ff9ae0', '#7af4ff', '#7af4ff', '#ffd27a', '#ffd27a')):
        m = KP.tube(p, [q * 0.22 for q in w])
        cv.glow(m, c, 0.012, 0.5)
        cv.add(c, m * 0.75)
        for k in (1, 2, 3):
            if k < len(p):
                dot(cv, p[k][0], p[k][1], 0.013, c, 1.4)
    for x, y, r, c in ((0.500, 0.505, 0.044, '#ff6a2c'), (0.462, 0.440, 0.022, '#ffe45a'), (0.542, 0.438, 0.025, '#5affb0'), (0.500, 0.572, 0.020, '#ff5ac8')):
        m = blur(ell(x, y, r), 0.004)
        cv.glow(m, c, 0.026, 1.0)
        cv.over(lighten(c, 0.25), m)
        cv.over(lighten(c, 0.80), blur(ell(x - r * 0.2, y - r * 0.2, r * 0.45), 0.004))
    for r_ in (0.040, 0.066, 0.092):                                          # the folds of a large brain
        cv.add('#ff9ae8', arc(0.5, 0.292, r_ * 1.25, r_, 190, 350, 0.011) * 0.60)
    for q in (-1, 1):                                                        # its eyes
        S(cv, ell(0.5 + q * 0.066, 0.348, 0.044, 0.050), '#fffbe8', bv=0.016, gl=0.5, sh=0.15, ol=0.6)
        cv.over('#120a2a', ell(0.5 + q * 0.066 + 0.006, 0.354, 0.024, 0.030))
        cv.over('#ffffff', ell(0.5 + q * 0.066 - 0.004, 0.340, 0.011))
    for _ in range(16):
        x, y, r = 0.21 + 0.58 * cv.rng.random(), 0.19 + 0.62 * cv.rng.random(), 0.008 + 0.010 * cv.rng.random()
        cv.add('#d0fff4', ring(x, y, r, r, 0.006) * 0.6)
    # --- glass and fittings
    cv.add('#ffffff', blur(rrect(x0 + 0.030, top + 0.05, x0 + 0.062, base - 0.10, 0.012), 0.005) * 0.55)
    cv.add('#c8fff4', blur(rrect(x1 - 0.044, top + 0.05, x1 - 0.026, base - 0.06, 0.008), 0.004) * 0.40)
    cv.add('#e0fffa', edge(g, 0.006) * 0.55)
    for y0, y1, w in ((0.070, 0.165, 0.045), (0.835, 0.940, 0.045)):
        S(cv, rrect(x0 - w, y0, x1 + w, y1, 0.022), hgrad('#d6d0ea', '#544a78', x0, x1), bv=0.024, gl=0.7, sh=0.45, grad=0)
    for x in (0.38, 0.46, 0.54, 0.62):
        dot(cv, x, 0.888, 0.0135, ('#5affc0', '#5affc0', '#ffd24a', '#ff6ab0')[int((x - 0.37) / 0.08)], 1.5)
    return fin(cv, 'steel')


def _cube(cv, x, y, s, top='#ffffff', left='#c8b8f0', right='#7a5cc0', a=1.0, ol=0.5):
    """a small cube seen from a corner; (x, y) = its centre, s = edge length"""
    h, w = s * 0.5, s * 0.87
    T = poly([(x, y - 2 * h), (x + w, y - h), (x, y), (x - w, y - h)])
    L = poly([(x - w, y - h), (x, y), (x, y + 2 * h), (x - w, y + h)])
    R = poly([(x + w, y - h), (x, y), (x, y + 2 * h), (x + w, y + h)])
    al = union(T, L, R)
    cv.mul(np.clip(blur(al, 0.006), 0, 1) * a, ol)
    cv.over(top, T * a)
    cv.over(left, L * a)
    cv.over(right, R * a)


@reg
def nanomorphic_amphitheater():
    """seats of white stone that are still making up their mind"""
    cv = Canvas(7114)
    cv.fill(ramp(YN, [(0.0, '#120a34'), (0.45, '#3c1f78'), (0.85, '#7a2c8c')]))
    K.stars(cv, 40, region=lambda x, y: y < 0.4)
    bg = cv.img.copy()
    cx, cy, k = 0.455, 0.790, 0.40
    rs = (0.165, 0.232, 0.299, 0.366, 0.433, 0.500)
    hz = (0.0, 0.072, 0.144, 0.216, 0.288, 0.360)
    lit = lambda c, y0, y1: vgrad(c, mix(c, '#d06ad8', 0.35), y0, y1)
    cv.over('#2a1450', poly([(-0.2, cy + 0.02), (1.2, cy + 0.02), (1.2, 1.05), (-0.2, 1.05)]))
    top = lambda i: ell(cx, cy - hz[i], rs[i], k * rs[i]) * band(-1, cy - hz[i])
    am = Z()
    S(cv, union(top(5), rect(cx - rs[5], cy - hz[5], cx + rs[5], cy + 0.03)), '#8a78c0', bv=0.010, gl=0.1, sh=0.5)
    am = np.maximum(am, union(top(5), rect(cx - rs[5], cy - hz[5], cx + rs[5], cy + 0.03)))
    for i in range(5, 0, -1):
        D(cv, top(i), '#ffffff' if i % 2 else '#f4eeff', bv=0.005, gl=0.2, ol=0.35)
        r = rs[i - 1]
        ris = union(ell(cx, cy - hz[i], r, k * r) * band(-1, cy - hz[i] + 0.001), rect(cx - r, cy - hz[i], cx + r, cy - hz[i - 1]))
        t = np.clip((XN - cx) / r * 0.5 + 0.5, 0, 1)
        cv.over(ramp(t, [(0.0, '#6a50b4'), (0.5, '#a884dc'), (1.0, '#d49af0')]), ris)
        cv.over('#ff48c8', ris * np.clip((YN - (cy - hz[i])) / 0.10, 0, 1) * (0.55 - 0.07 * i))
    floor = union(top(0), ell(cx, cy, rs[0], 0.075))
    D(cv, floor, '#ff5ad0', bv=0.004, gl=0.1, ol=0.3)
    for i in range(1, 6):                                                    # the cut ends of the half circle
        for g in (-1, 1):
            a, b = sorted((cx + g * rs[i], cx + g * rs[i - 1]))
            S(cv, rect(a, cy - hz[i], b, cy + 0.030), vgrad('#e2d6fa', '#9478cc', cy - hz[i], cy + 0.03), bv=0.006, gl=0.2, sh=0.0, ol=0.4, ow=0.007)
    # --- the stage
    S(cv, union(ell(cx, cy + 0.045, 0.205, 0.072), rect(cx - 0.205, cy + 0.012, cx + 0.205, cy + 0.045), ell(cx, cy + 0.012, 0.205, 0.072)), '#8a1c88', bv=0.010, gl=0.3, sh=0.4)
    D(cv, ell(cx, cy + 0.012, 0.205, 0.072), rgrad(cx, cy + 0.01, 0.20, '#fff0ff', '#ff2cc4', 0.8), bv=0.005, gl=0.2, ol=0.4)
    cv.add('#ff48d0', blur(ell(cx, cy - 0.03, 0.24, 0.16), 0.05) * 0.55)
    cv.add('#ffb0f0', blur(poly([(cx - 0.010, 0.02), (cx + 0.010, 0.02), (cx + 0.135, cy + 0.01), (cx - 0.135, cy + 0.01)]), 0.010) * 0.40)
    # --- the right side dissolves
    amp = cv.img.copy()
    cell, gone = 0.0625, Z()
    fly = []
    for j in range(16):
        for i in range(16):
            x, y = 0.40 + i * cell, 0.10 + j * cell
            if x > 1.02:
                continue
            p = (x - 0.615 + 0.10 * (0.6 - y)) / 0.24 + (cv.rng.random() - 0.5) * 0.65
            if p > 0.42 and y < cy + 0.04:
                gone = np.maximum(gone, rect(x, y, x + cell, y + cell, 0.4))
                if y > cy - hz[5] - k * rs[5] * math.sqrt(max(0.0, 1 - min(1.0, ((x - cx) / rs[5]) ** 2))) - 0.02:
                    fly.append((x + cell / 2, y + cell / 2, p))
    gone = gone * band(-1, cy + 0.035)
    cv.img = (amp * (1 - gone[..., None]) + (bg * 1.0) * gone[..., None]).astype(np.float32)
    cv.over(vgrad('#7a2c8c', '#2a1450', 0.70, 0.83), gone * band(0.70, 1.0) * 0.6)
    order = [fly[int(i)] for i in cv.rng.permutation(len(fly))][:26]
    for x, y, p in sorted(order, key=lambda q: -q[2]):
        u = max(0.0, min(1.0, (p - 0.4) / 1.3))
        X_, Y_ = x + 0.020 + 0.085 * u * cv.rng.random(), y - 0.26 * u * cv.rng.random() - 0.02
        if X_ > 0.93 or Y_ < 0.09:
            continue
        s = 0.047 * (1.05 - 0.55 * u)
        near = max(0.0, 1 - math.hypot(X_ - cx, Y_ - cy) / 0.6)
        _cube(cv, X_, Y_, s, '#ffffff', mix('#c9b6f4', '#ff7ae0', near * 0.8), '#7a58c8')
    # --- a singer
    fx, fb = cx, cy + 0.020
    cv.mul(blur(ell(fx + 0.01, fb + 0.004, 0.05, 0.012), 0.008), 0.5)
    S(cv, KP.statue_robe(fx, fb, 0.235, arm='up'), '#fff4d8', bv=0.010, gl=0.2, sh=0.2, ol=0.75)
    S(cv, ell(fx, fb - 0.212, 0.0185, 0.022), '#7a3c1c', bv=0.008, gl=0.3, sh=0, ol=0.4, ow=0.006)
    return fin(cv, 'steel')


@reg
def orbital_biosphere_reserve():
    """a wood stands over the night like a rainbow"""
    from kit_scenery import crown
    cv = Canvas(7115)
    cv.fill(ramp(YN, [(0.0, '#050c2c'), (0.5, '#12306e'), (0.85, '#3a7cb4')]))
    K.stars(cv, 90, region=lambda x, y: y < 0.75)
    cx, cy, ax, ay = 0.5, 0.850, 0.405, 0.630
    ex, ey = (XN - cx) / ax, (cy - YN) / ay
    rr, ang = np.hypot(ex, ey), np.arctan2(ey, ex)
    f = lambda s: 0.070 + 0.066 * s ** 1.3                                    # half the thickness: broad overhead, narrow towards the horizon
    hw = f(np.clip(np.sin(np.clip(ang, 0.01, math.pi - 0.01)), 0, 1))
    up = np.clip((cy - YN) / 0.01, 0, 1)
    v = (rr - 1) / hw                                                        # -1 inner edge .. 1 outer edge
    px = 1.0 / (ay * U)                                                      # one pixel in units of rr
    bandm = (np.clip((1 - np.abs(v)) * hw / px * 0.6 + 0.5, 0, 1) * up).astype(np.float32)
    hull = (np.clip((1.24 - np.abs(v)) * hw / px * 0.6 + 0.5, 0, 1) * up).astype(np.float32)
    cv.glow(hull, '#5affa0', 0.060, 0.75)
    S(cv, hull, '#f2f8fc', bv=0.014, gl=0.7, sh=0.0, ol=0.6)
    n = noise(cv.rng, 11, 3)
    cv.over(ramp(np.clip(v * 0.5 + 0.5 + (n - 0.5) * 0.45, 0, 1), [(0.0, '#1f8a3c'), (0.5, '#4fce4a'), (1.0, '#a6f05a')]), bandm)
    wav = lambda a: 0.30 * np.sin(a * 6.0 + 0.9)
    riv = (np.clip((0.20 - np.abs(v - wav(ang))) / 0.06, 0, 1) * bandm).astype(np.float32)
    # --- the trees: crowns that crowd the band
    q, r2 = [], cv.rng
    for _ in range(190):
        a = math.radians(4 + 172 * r2.random())
        t = -0.96 + 1.92 * r2.random()
        if abs(t - 0.30 * math.sin(a * 6.0 + 0.9)) < 0.34:
            continue
        h = f(math.sin(a))
        r = 1 + h * t
        q.append((cx + ax * r * math.cos(a), cy - ay * r * math.sin(a), (0.15 * h + 0.004) * (0.85 + 0.5 * r2.random()), 0.3 + 0.5 * r2.random()))
    for part, c in ((q[::3], '#2f9a3c'), (q[1::3], '#55c840'), (q[2::3], '#93e04a')):
        inside(cv, blur(hull, 0.002), lambda: crown(cv, part, c, 5 + len(part), 0.25, 0.60, 0.42))
    cv.over('#2fb0ff', riv)
    cv.add('#e8faff', (np.clip((0.07 - np.abs(v - wav(ang) - 0.05)) / 0.05, 0, 1) * bandm).astype(np.float32) * 0.6)
    cv.mul((np.clip((-v - 0.50) / 0.50, 0, 1) * bandm).astype(np.float32), 0.40)
    cv.mul(np.clip((XN - 0.62) / 0.35, 0, 1).astype(np.float32) * hull, 0.32)
    # --- the town under it
    cv.add('#ffb060', np.clip(1 - np.abs(YN - 0.86) / 0.15, 0, 1).astype(np.float32) * 0.26)
    xs = [(-0.02, 0.10, 0.760), (0.88, 1.02, 0.745), (0.17, 0.25, 0.700), (0.73, 0.81, 0.690), (0.09, 0.18, 0.810), (0.80, 0.89, 0.800), (0.24, 0.34, 0.765), (0.64, 0.74, 0.755), (0.33, 0.42, 0.660), (0.56, 0.65, 0.690), (0.41, 0.48, 0.745), (0.47, 0.57, 0.590)]
    for x0, x1, t in xs:
        S(cv, rect(x0, t, x1, 1.05), vgrad('#1c3464', '#0a1430', t, 1.0), bv=0.006, gl=0.1, sh=0.3, ol=0.6)
        cv.add('#5affa0', rect(x0, t, x1, t + 0.012) * 0.55)
        for y in np.arange(t + 0.035, 0.95, 0.046):
            for x in np.arange(x0 + 0.016, x1 - 0.016, 0.029):
                if r2.random() < 0.60:
                    cv.over('#ffd27a', rect(x, y, x + 0.015, y + 0.022) * 0.95)
    S(cv, rect(0.515, 0.520, 0.525, 0.595), '#1c3464', bv=0.003, sh=0)
    dot(cv, 0.520, 0.515, 0.012, '#ff5a4a', 1.8)
    return fin(cv, 'steel')


@reg
def domed_agriplex():
    """four seasons under one roof of glass"""
    cv = Canvas(7116)
    K.sky(cv, 'day', None, 0.50, clouds=0.35)
    n = noise(cv.rng, 12, 3)
    cv.over(ramp((YN - 0.46) / 0.5, [(0, '#b9cf8a'), (0.3, '#8db262'), (1, '#4c7c3c')]) * (0.90 + 0.2 * n[..., None]), band(0.46, 1.02))
    for x0, x1, y0, y1 in ((-0.05, 1.05, 0.52, 0.54), (-0.05, 1.05, 0.90, 0.925)):
        cv.over('#e0d6b4', rect(x0, y0, x1, y1) * 0.55)
    cx, cy, rx, ry = 0.5, 0.640, 0.430, 0.235
    dom = union(ell(cx, cy, rx, 0.475) * band(-1, cy), ell(cx, cy, rx, ry))
    cv.mul(blur(ell(cx + 0.02, cy + 0.03, rx + 0.03, ry + 0.02), 0.02), 0.45)
    # --- the ring wall
    S(cv, union(ell(cx, cy + 0.045, rx + 0.022, ry + 0.012), ell(cx, cy, rx + 0.022, ry + 0.012)), hgrad('#ffffff', '#8b9cae', cx - rx, cx + rx), bv=0.014, gl=0.6, sh=0.3, grad=0)
    fl = ell(cx, cy, rx, ry)
    gx, gy = (XN - cx) / rx, (YN - cy) / ry
    th = np.mod(np.degrees(np.arctan2(gy, gx)) + 360 + 16, 360)               # the field borders are turned a little
    wedge = lambda a: (np.clip((90 - np.abs(np.mod(th - a + 180, 360) - 180) - 45) / 2.0 + 0.5, 0, 1) * fl).astype(np.float32)
    red, pink, green, gold = wedge(135), wedge(225), wedge(315), wedge(45)
    st = lambda f, k: (0.5 + 0.5 * np.sin(f * k)).astype(np.float32)
    ca, sa = math.cos(math.radians(16)), math.sin(math.radians(16))
    ux, uy = gx * ca - gy * sa, gx * sa + gy * ca                            # ground coordinates along the borders
    cv.over(ramp(st(uy, 26), [(0, '#f6a8c8'), (1, '#8ccf6a')]), pink)
    cv.over(ramp(st(ux, 30), [(0, '#1f8a34'), (1, '#7ce04a')]), green)
    cv.over(ramp(st(uy, 34), [(0, '#e09a18'), (1, '#ffd84e')]), gold)
    cv.over(ramp(st(ux, 24), [(0, '#7a4a22'), (1, '#a8b04a')]), red)

    def G(u, v):                                                             # from ground coordinates to the picture
        a, b = u * ca + v * sa, -u * sa + v * ca
        return cx + a * rx, cy + b * ry
    trees = []
    for i in range(7):
        for j in range(7):
            u, v = 0.13 + 0.145 * i, 0.16 + 0.17 * j
            if u * u + v * v > 0.86:
                continue
            trees.append((G(-u, -v), 'p'))
            trees.append((G(-u, v), 'r'))
    for (x, y), t in sorted(trees, key=lambda q: q[0][1]):
        s = 0.027 + 0.018 * (y - cy) / ry
        cv.mul(blur(ell(x + 0.008, y + s * 0.7, s, s * 0.45), 0.004), 0.45)
        S(cv, ell(x, y - s * 0.4, s, s * 0.95), '#ff9cc8' if t == 'p' else '#e02a1c', bv=s * 0.6, gl=0.35, sh=0, ol=0.45, ow=0.006)
        if t == 'p':
            cv.over('#ffe0ee', ell(x - s * 0.3, y - s * 0.75, s * 0.38) * 0.8)
        else:
            cv.over('#ff8a5a', ell(x - s * 0.3, y - s * 0.75, s * 0.30) * 0.7)
    for a in (0, 90, 180, 270):                                              # paths between the fields
        q = math.radians(a)
        p = G(0.99 * math.cos(q), 0.99 * math.sin(q))
        cv.over('#fff4d8', line([(cx, cy), p], 0.016) * fl)
    S(cv, ell(cx, cy - 0.004, 0.036, 0.022), '#ffffff', bv=0.010, gl=0.6, sh=0.3)
    S(cv, rect(cx - 0.009, cy - 0.110, cx + 0.009, cy - 0.005), '#eef4fa', bv=0.006, gl=0.6, sh=0.1)
    dot(cv, cx, cy - 0.116, 0.017, '#5ae0ff', 1.6)
    # --- the glass
    cv.over('#dff4ff', sub(dom, fl) * 0.30)
    cv.add('#ffffff', dom * np.clip((cy - YN) / 0.45, 0, 1).astype(np.float32) * 0.10)
    ribs = Z()
    for q in (0.0, 0.36, 0.70):
        ribs = np.maximum(ribs, arc(cx, cy, max(0.002, rx * q), 0.475, 180, 360, 0.0095))
    for f in (0.42, 0.74):
        h = 0.475 * f
        w = rx * math.sqrt(1 - f * f)
        ribs = np.maximum(ribs, arc(cx, cy - h, w, ry * w / rx * 0.55, 0, 180, 0.0095))
    cv.over('#ffffff', ribs * dom * 0.72)
    S(cv, sub(dom, ell(cx, cy, rx - 0.016, 0.475 - 0.016)) * band(-1, cy), '#f6fbff', bv=0.006, gl=0.6, sh=0, ol=0.5)
    cv.add('#ffffff', blur(KP.tube([(0.175, 0.50), (0.215, 0.365), (0.315, 0.262)], (0.020, 0.050, 0.024)), 0.008) * 0.75)
    cv.add('#ffffff', blur(ell(0.72, 0.36, 0.030, 0.050), 0.014) * 0.35)
    return fin(cv, 'steel')


@reg
def closed_loop_fabber():
    """scrap goes round once and comes out as new"""
    cv = Canvas(7117)
    K.interior(cv, '#141c22', '#5a7c84', 0.5, 0.48)
    for x in np.arange(-0.02, 1.05, 0.13):
        cv.mul(rect(x, 0, x + 0.008, 1), 0.30)
    cx, cy, R, w = 0.5, 0.472, 0.292, 0.232
    tor = ring(cx, cy, R, R, w)
    cv.mul(blur(shift(tor, 0.012, 0.022), 0.018) * (1 - tor), 0.55)
    cv.over(ramp((YN - 0.06) / 0.85, [(0, '#5fa4b0'), (0.45, '#2a6a70'), (0.80, '#12a05a'), (1, '#1cd070')]), tor * 0.85)
    cv.add('#28ff8a', tor * np.clip((YN - 0.52) / 0.32, 0, 1).astype(np.float32) ** 1.5 * 0.55)
    P = lambda a, r=R: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    # --- old things, left
    x, y = P(240)
    S(cv, rot(K.gear(x, y, 0.104, 9, hole=0.34), 12, x, y), '#c8642a', bv=0.018, gl=0.45, sh=0.5)
    for u, v in ((0.045, 0.040), (-0.055, 0.020), (0.010, -0.060)):
        cv.over('#6a3010', blur(ell(x + u, y + v, 0.018), 0.004) * 0.5)
    x, y = P(190)
    bt = union(rrect(x - 0.045, y - 0.030, x + 0.045, y + 0.108, 0.020), KP.curve_m([(x - 0.045, y - 0.012), (x - 0.021, y - 0.062), (x - 0.019, y - 0.112), (x + 0.019, y - 0.112), (x + 0.021, y - 0.062), (x + 0.045, y - 0.012), (x, y + 0.02)]))
    S(cv, rot(bt, 26, x, y), '#38b05c', bv=0.020, gl=0.95, sh=0.5)
    S(cv, rot(rect(x - 0.046, y + 0.012, x + 0.046, y + 0.068), 26, x, y), '#fff0c0', bv=0.004, gl=0.2, sh=0, ol=0.3)
    x, y = P(144)
    can = union(rect(x - 0.050, y - 0.064, x + 0.050, y + 0.064), ell(x, y + 0.064, 0.050, 0.018), ell(x, y - 0.064, 0.050, 0.018))
    S(cv, rot(can, -30, x, y), '#ee3a2a', bv=0.020, gl=0.8, sh=0.5)
    S(cv, rot(rect(x - 0.051, y - 0.022, x + 0.051, y + 0.016), -30, x, y), '#fff6ec', bv=0.004, gl=0.4, sh=0, ol=0.2)
    S(cv, rot(ell(x, y - 0.064, 0.050, 0.018), -30, x, y), '#e4eaf0', bv=0.004, gl=0.8, sh=0, ol=0.5)
    # --- new cubes, right
    for a, s, c in ((38, 0.066, ('#f2fff8', '#8cf4c8', '#28a474')), (-4, 0.072, ('#ffffff', '#c0eaff', '#5a9cd4')), (-47, 0.072, ('#ffffff', '#ccecff', '#6aaadc')), (-88, 0.064, ('#ffffff', '#d8f0ff', '#7cb8e4'))):
        x, y = P(a)
        cv.glow(ell(x, y, s), '#c0f0ff', 0.022, 0.55)
        _cube(cv, x, y, s, *c)
        cv.add('#ffffff', star(x - s * 0.5, y - s * 0.72, 0.040, 4, 0.18, soft=1.0))
    # --- glass of the pipe
    cv.over('#e4fff8', edge(tor, 0.0075) * 0.85)
    cv.add('#ffffff', blur(ring(cx, cy, R + w * 0.36, R + w * 0.36, 0.024) * pie(cx, cy, 0.6, 196, 292), 0.005) * 0.80)
    cv.add('#ffffff', blur(ring(cx, cy, R - w * 0.38, R - w * 0.38, 0.014) * pie(cx, cy, 0.6, 15, 105), 0.004) * 0.60)
    # --- the reactor at the bottom
    for g in (-1, 1):
        x, y = P(90 - g * 25)
        S(cv, rot(rrect(x - 0.024, y - 0.136, x + 0.024, y + 0.136, 0.012), g * 25, x, y), '#c0ccd4', bv=0.014, gl=0.7, sh=0.45)
    S(cv, rrect(cx - 0.124, cy + R - 0.118, cx + 0.124, cy + R + 0.130, 0.032), hgrad('#eef4f8', '#5c6a76', cx - 0.12, cx + 0.12), bv=0.022, gl=0.6, sh=0.5, grad=0)
    S(cv, ell(cx, cy + R, 0.090), '#12241c', bv=0.012, gl=0.3, sh=0)
    core = ell(cx, cy + R, 0.074)
    cv.over(rgrad(cx, cy + R, 0.080, '#fbfff0', '#18e060', 0.9), core)
    cv.glow(core, '#20ff70', 0.065, 1.0)
    # --- once round
    m = arc(cx, cy, 0.092, 0.092, -200, 55, 0.032)
    S(cv, union(m, rot(poly([(cx + 0.092 - 0.062, cy), (cx + 0.092 + 0.062, cy), (cx + 0.092, cy + 0.078)]), -55, cx, cy)), '#6affaa', bv=0.012, gl=0.5, sh=0.4)
    return fin(cv, 'steel')


@reg
def biosphere_restoration_agency():
    """one side of the line has already been seen to"""
    from kit_scenery import crown
    cv = Canvas(7118)
    r2 = cv.rng
    # --- the waste: cracked clay
    pts = np.array([(r2.random() * 1.3 - 0.15, r2.random() * 1.3 - 0.15) for _ in range(95)])
    d1, d2, idx = np.full((H, W), 9.0, np.float32), np.full((H, W), 9.0, np.float32), np.zeros((H, W), np.int32)
    nx, ny = (noise(r2, 9, 3) - 0.5) * 0.05, (noise(r2, 9, 3) - 0.5) * 0.05
    for i, (x, y) in enumerate(pts):
        d = np.hypot(XN + nx - x, YN + ny - y).astype(np.float32)
        nearer = d < d1
        d2 = np.where(nearer, d1, np.minimum(d2, d))
        idx = np.where(nearer, i, idx)
        d1 = np.where(nearer, d, d1)
    crack = np.clip(1 - (d2 - d1) / 0.017, 0, 1).astype(np.float32)
    tone = (0.86 + 0.28 * r2.random(len(pts)))[idx].astype(np.float32)
    n = noise(r2, 16, 3)
    cv.fill((C('#d29a5e') * (tone * (0.88 + 0.24 * n))[..., None]).astype(np.float32))
    cv.add('#fff0d0', np.clip(shift(crack, 0.007, 0.010) - crack, 0, 1) * 0.35)
    cv.over('#4a2412', crack * 0.95)
    # --- the green side
    line_ = 0.560 - 0.200 * (YN - 0.5) * 1.6 + 0.018 * np.sin(YN * 17) + 0.012 * np.sin(YN * 43 + 1)
    gm = np.clip((line_ - XN) / 0.012 + 0.5, 0, 1).astype(np.float32)
    g = ramp(np.clip(n * 1.2 - 0.1, 0, 1), [(0, '#2f9a3c'), (0.5, '#5cc24a'), (1, '#a2e05a')])
    cv.mul(np.clip(blur(gm, 0.012) - gm, 0, 1), 0.45)
    cv.over(g, gm)
    # --- a braided river
    strands = [[(0.545, -0.05), (0.46, 0.10), (0.36, 0.24), (0.30, 0.42), (0.20, 0.60), (0.16, 0.80), (0.05, 1.05)], [(0.46, 0.10), (0.44, 0.24), (0.41, 0.36), (0.33, 0.50), (0.31, 0.64), (0.20, 0.76), (0.16, 0.86)],
               [(0.36, 0.24), (0.24, 0.33), (0.18, 0.46), (0.20, 0.60)], [(0.31, 0.64), (0.33, 0.78), (0.25, 0.92), (0.20, 1.05)]]
    wd = ((0.050, 0.056, 0.052, 0.050, 0.054, 0.062, 0.070), (0.040, 0.036, 0.038, 0.040, 0.044, 0.036, 0.036), (0.034, 0.034, 0.034, 0.036), (0.038, 0.040, 0.044, 0.050))
    riv = union(*[KP.tube(p, w, 0.25) for p, w in zip(strands, wd)]) * gm
    cv.over('#e8e0a0', np.clip(blur(riv, 0.010) * 2.2, 0, 1) * gm)
    cv.over(vgrad('#5cd0ff', '#1b78dc'), riv)
    cv.add('#ffffff', union(*[KP.tube([(x - 0.006, y) for x, y in p], [q * 0.18 for q in w], 0.25) for p, w in zip(strands, wd)]) * riv * 0.75)
    # --- woods
    q = []
    keep = blur(riv, 0.016)
    for _ in range(150):
        x, y = 0.02 + 0.62 * r2.random(), r2.random()
        iy, ix = min(H - 1, int(y * U)), min(W - 1, int(x * U))
        if gm[iy, ix] > 0.95 and keep[iy, ix] < 0.10 and math.hypot(x - 0.545, y - 0.425) > 0.235:
            q.append((x, y, 0.026 + 0.016 * r2.random(), 0.3 + 0.5 * r2.random()))
    q.sort(key=lambda t: t[1])
    for part, c in ((q[::2], '#1f8a3a'), (q[1::2], '#47b03c')):
        crown(cv, part, c, 11, 0.25, 0.60, 0.35)
    # --- first shoots beyond the line
    for x, y, s in ((0.720, 0.250, 0.030), (0.640, 0.420, 0.034), (0.770, 0.560, 0.030), (0.600, 0.660, 0.036), (0.700, 0.800, 0.036), (0.560, 0.880, 0.040), (0.870, 0.700, 0.026)):
        cv.mul(blur(ell(x + 0.006, y + s * 0.5, s * 0.9, s * 0.4), 0.004), 0.40)
        for a in (-1, 1):
            S(cv, KP.tube([(x, y + s * 0.4), (x + a * s * 0.45, y - s * 0.2), (x + a * s * 1.0, y - s * 0.55)], (s * 0.25, s * 0.55, s * 0.15)), '#5cd83c', bv=0.006, gl=0.3, sh=0, ol=0.5, ow=0.006)
    # --- the drone
    dx, dy, s, t = 0.545, 0.425, 0.400, math.radians(-24)
    Q = lambda u, v: (dx + s * (u * math.cos(t) - v * math.sin(t)), dy + s * (u * math.sin(t) + v * math.cos(t)))
    rot4 = [Q(u, v) for u, v in ((-0.40, -0.34), (0.40, -0.34), (-0.40, 0.34), (0.40, 0.34))]
    shade = union(*[ell(x + 0.055, y + 0.095, 0.080) for x, y in rot4], KP.tube([(dx + 0.055, dy + 0.095), (dx + 0.056, dy + 0.096)], (0.13, 0.13)), *[line([(dx + 0.055, dy + 0.095), (x + 0.055, y + 0.095)], 0.03) for x, y in rot4])
    cv.mul(blur(shade, 0.010), 0.42)
    for _ in range(26):                                                      # the seeds
        a, l = math.radians(r2.uniform(15, 95)), r2.uniform(0.10, 0.36)
        cv.over('#5a3a10', ell(dx + l * math.cos(a) * 0.95 + 0.003, dy + l * math.sin(a) + 0.004, 0.0125) * 0.6)
        cv.over('#f4ff7a', ell(dx + l * math.cos(a) * 0.95, dy + l * math.sin(a), 0.0110))
    S(cv, lines([[Q(-0.40, -0.34), Q(0.40, 0.34)], [Q(0.40, -0.34), Q(-0.40, 0.34)]], 0.034), '#f2f4f6', bv=0.012, gl=0.6, sh=0.2)
    for x, y in rot4:
        cv.mul(ring(x, y, 0.100, 0.100, 0.020, soft=1.5), 0.45)
        cv.over('#ffffff', ell(x, y, 0.098) * 0.50)
        cv.over('#ffffff', ring(x, y, 0.096, 0.096, 0.0125))
        b = math.radians(r2.uniform(0, 180))
        cv.over('#2c3a46', union(*[KP.tube([(x, y), (x + 0.045 * math.cos(b + q), y + 0.045 * math.sin(b + q)), (x + 0.080 * math.cos(b + q + 0.16), y + 0.080 * math.sin(b + q + 0.16))], (0.014, 0.034, 0.020)) for q in (0.0, 2.094, 4.189)]))
        S(cv, ell(x, y, 0.024), '#ff7a1c', bv=0.010, gl=0.7, sh=0.1)
    hull = KP.curve_m([Q(-0.26, -0.13), Q(0.0, -0.21), Q(0.26, -0.13), Q(0.30, 0.06), Q(0.12, 0.21), Q(-0.12, 0.21), Q(-0.30, 0.06)])
    S(cv, hull, '#ffffff', bv=0.030, gl=0.6, sh=0.25)
    S(cv, KP.curve_m([Q(-0.13, -0.10), Q(0.13, -0.10), Q(0.15, 0.05), Q(0, 0.12), Q(-0.15, 0.05)]), '#22b04c', bv=0.014, gl=0.8, sh=0.1)
    return fin(cv, 'steel')


@reg
def social_harmony_bureau():
    """one clear note, and the whole square hums along"""
    cv = Canvas(7119)
    cv.fill(ramp(YN, [(0.0, '#6fc9b8'), (0.28, '#bfe8d0'), (0.52, '#ffe6c4'), (0.72, '#ffb894')]))
    for x0, x1, t, c in ((0.02, 0.13, 0.56, '#d8a49a'), (0.12, 0.22, 0.50, '#c99aa4'), (0.21, 0.31, 0.59, '#dcae9c'), (0.68, 0.78, 0.57, '#d8a49a'), (0.77, 0.88, 0.49, '#c99aa4'), (0.87, 1.0, 0.55, '#dcae9c')):
        S(cv, rect(x0, t, x1, 0.80), vgrad(lighten(c, 0.15), c, t, 0.8), bv=0.006, gl=0.1, sh=0.12, ol=0.25)
        for y in np.arange(t + 0.035, 0.74, 0.050):
            for x in np.arange(x0 + 0.018, x1 - 0.022, 0.034):
                cv.over('#fff2cc', rect(x, y, x + 0.017, y + 0.024) * 0.85)
    cv.over(vgrad('#f0cdb4', '#b98a86', 0.72, 1.0), band(0.725, 1.02))
    fx, fy = 0.5, 0.235
    for r, c, a in ((0.125, '#ffffff', 0.95), (0.200, '#ff9ab4', 0.90), (0.275, '#ffd46a', 0.85), (0.350, '#74e0b8', 0.85), (0.425, '#a99aff', 0.80), (0.500, '#ff9ab4', 0.65)):
        m = ring(fx, fy, r, r * 0.92, 0.026, soft=1.2)
        cv.mul(blur(shift(m, 0.0, 0.008), 0.008), 0.10)
        cv.over(c, m * a)
        cv.add('#ffffff', shift(ring(fx, fy, r, r * 0.92, 0.008, soft=1.2), -0.002, -0.006) * 0.40)
    # --- the fork on its stone
    S(cv, poly([(0.405, 0.80), (0.430, 0.695), (0.570, 0.695), (0.595, 0.80)]), '#e9ddd2', bv=0.014, gl=0.2, sh=0.35)
    S(cv, rrect(0.415, 0.670, 0.585, 0.706, 0.008), '#fff6ec', bv=0.010, gl=0.3, sh=0.25)
    fork = union(KP.tube([(0.418, 0.105), (0.418, 0.330), (0.424, 0.405), (0.462, 0.452), (0.5, 0.462)], (0.050, 0.048, 0.048, 0.048, 0.050), 0.25),
                 KP.tube([(0.582, 0.105), (0.582, 0.330), (0.576, 0.405), (0.538, 0.452), (0.5, 0.462)], (0.050, 0.048, 0.048, 0.048, 0.050), 0.25),
                 KP.tube([(0.5, 0.455), (0.5, 0.675)], (0.052, 0.060)))
    S(cv, fork, hgrad('#ffffff', '#7f8ea6', 0.38, 0.62), bv=0.020, gl=0.95, sh=0.45, ol=0.7, grad=0.05)
    cv.add('#ffffff', union(rect(0.402, 0.12, 0.410, 0.36), rect(0.566, 0.12, 0.574, 0.36), rect(0.484, 0.49, 0.492, 0.66)) * 0.8)
    # --- the crowd
    skins = ('#f0c6a4', '#c68a60', '#8a5636', '#e2ad84', '#6e432c', '#d89c72')
    row = [(0.075, '#3f8fd0', '#3a241a', 'hair'), (0.215, '#f0b428', '#1c1512', 'bun'), (0.355, '#d8465a', '#c97a34', 'long'), (0.645, '#38b090', '#2a1a14', 'hair'), (0.785, '#8a62c8', '#d8b060', 'bun'), (0.925, '#f07a3a', '#1c1512', 'hair')]
    for i, (x, c, hc, k) in enumerate(row):
        KP.bust(cv, x, 0.865, 0.235, 0.098, x, 0.765, 0.047, c, skins[(i * 2 + 1) % 6], hc, k)
    row = [(0.125, '#e85a78', '#f0c060', 'long'), (0.300, '#2fa8c8', '#1c1512', 'hair'), (0.480, '#ffc83a', '#5a3420', 'hair'), (0.665, '#6a7ae0', '#c8502c', 'bun'), (0.860, '#4cb85c', '#2a1a14', 'long')]
    for i, (x, c, hc, k) in enumerate(row):
        KP.bust(cv, x, 0.985, 0.31, 0.128, x, 0.860, 0.060, c, skins[i % 6], hc, k)
    return fin(cv, 'steel')


def _elder(cv, x, y, s, skin, kind):
    """a very old senator on a high marble seat; (x, y) = middle of the shoulders, s = size.  kind: 'stern' (long beard), 'lady' (long hair), 'asleep' (bald, beard)"""
    X_ = lambda u: x + u * s
    Y_ = lambda v: y + v * s
    w = 0.172
    back = union(rect(X_(-w), Y_(-0.200), X_(w), Y_(0.62)), ell(x, Y_(-0.200), w * s, 0.155 * s))
    S(cv, back, hgrad('#fffaf0', '#a8937e', X_(-w), X_(w)), bv=0.022, gl=0.35, sh=0.6, grad=0.1)
    q = w - 0.034
    D(cv, union(rect(X_(-q), Y_(-0.190), X_(q), Y_(0.62)), ell(x, Y_(-0.190), q * s, 0.124 * s)), hgrad('#6e525c', '#9c7c80', X_(-q), X_(q)), bv=0.014, gl=0.1, ol=0.5)
    S(cv, ell(x, Y_(-0.362), 0.028 * s), '#f0cb62', bv=0.012, gl=0.8, sh=0.3)
    wh, shd, pu = '#fdfaf2', '#c9bdb4', '#8a2aa4'
    hx, hy, hr = x, Y_(-0.120), 0.078 * s
    H_ = lambda u, v: (hx + u * hr, hy + v * hr)
    if kind == 'lady':                                                       # hair that falls behind the shoulders
        S(cv, KP.curve_m([H_(0, -1.40), H_(-0.80, -1.18), H_(-1.32, -0.45), H_(-1.42, 0.60), H_(-1.62, 1.90), H_(-1.25, 3.00), H_(0, 2.6), H_(1.25, 3.00), H_(1.62, 1.90), H_(1.42, 0.60), H_(1.32, -0.45), H_(0.80, -1.18)]),
          '#e9e6ea', bv=0.024, gl=0.35, sh=0.35)
    body = KP.curve_m([(X_(-0.050), Y_(-0.040)), (X_(-0.112), Y_(-0.006)), (X_(-0.146), Y_(0.080)), (X_(-0.132), Y_(0.230)), (X_(-0.150), Y_(0.400)), (X_(-0.158), Y_(0.640)),
                       (X_(0.158), Y_(0.640)), (X_(0.150), Y_(0.400)), (X_(0.132), Y_(0.230)), (X_(0.146), Y_(0.080)), (X_(0.112), Y_(-0.006)), (X_(0.050), Y_(-0.040))])
    S(cv, body, vgrad(wh, shd, Y_(0), Y_(0.6)), bv=0.032, gl=0.15, sh=0.4)
    for g in (-1, 1):                                                        # knees
        S(cv, KP.tube([(X_(g * 0.062), Y_(0.300)), (X_(g * 0.074), Y_(0.355)), (X_(g * 0.074), Y_(0.640))], (0.13 * s, 0.142 * s, 0.128 * s)), vgrad(wh, shd, Y_(0.27), Y_(0.62)), bv=0.030, gl=0.15, sh=0.3)
    for g in (-1, 1):                                                        # the broad purple hem
        S(cv, KP.tube([(X_(g * 0.056), Y_(-0.030)), (X_(g * 0.082), Y_(0.110)), (X_(g * 0.066), Y_(0.270))], (0.040 * s, 0.044 * s, 0.040 * s)), pu, bv=0.008, gl=0.25, sh=0.15, ol=0.4)
        S(cv, KP.tube([(X_(g * 0.118), Y_(0.040)), (X_(g * 0.168), Y_(0.170)), (X_(g * 0.150), Y_(0.262))], (0.096 * s, 0.096 * s, 0.076 * s)), vgrad(wh, shd, Y_(0), Y_(0.3)), bv=0.026, gl=0.15, sh=0.35)
        S(cv, KP.tube([(X_(g * 0.185), Y_(0.252)), (X_(g * 0.116), Y_(0.268))], (0.032 * s, 0.032 * s)), pu, bv=0.008, gl=0.25, sh=0, ol=0.4)
        S(cv, rrect(X_(g * 0.158 - 0.036), Y_(0.310), X_(g * 0.158 + 0.036), Y_(0.640), 0.012), hgrad('#fff6ea', '#a8937e', X_(g * 0.158 - 0.036), X_(g * 0.158 + 0.036)), bv=0.012, gl=0.3, sh=0.35)
        S(cv, KP.tube([(X_(g * 0.148), Y_(0.284)), (X_(g * 0.150), Y_(0.322))], (0.050 * s, 0.040 * s)), skin, bv=0.014, gl=0.15, sh=0.25)
    # --- the head
    S(cv, union(ell(*H_(-1.02, 0.12), 0.17 * hr, 0.30 * hr), ell(*H_(1.02, 0.12), 0.17 * hr, 0.30 * hr)), darken(skin, 0.08), bv=0.008, sh=0)
    hd = KP.toon_m(hx, hy, hr, 0)
    S(cv, hd, skin, bv=0.030, gl=0.2, sh=0.25)
    dk = np.clip(C(skin) * np.float32([0.55, 0.40, 0.36]), 0, 1)
    tb = lambda pts, wd: KP.tube([H_(*p) for p in pts], [k * hr for k in wd])
    for v in (-0.62, -0.42):                                                 # wrinkles
        if kind != 'lady':
            cv.over(dk, tb([(-0.45, v + 0.05), (0, v), (0.45, v + 0.05)], (0.03, 0.07, 0.03)) * 0.55)
    for g in (-1, 1):
        cv.over(dk, tb([(g * 0.22, 0.34), (g * 0.44, 0.52), (g * 0.46, 0.72)], (0.03, 0.07, 0.03)) * 0.50)
        cv.over(dk, blur(ell(*H_(g * 0.38, 0.06), 0.26 * hr, 0.17 * hr), 0.07 * hr) * 0.40)
        if kind == 'asleep':
            cv.over('#3a2018', tb([(g * 0.62, 0.02), (g * 0.38, 0.13), (g * 0.15, 0.02)], (0.05, 0.13, 0.05)))
        else:
            cv.over('#fff6ea', ell(*H_(g * 0.38, 0.06), 0.17 * hr, 0.11 * hr))
            cv.over('#1c1410', ell(*H_(g * 0.38 + 0.02, 0.07), 0.10 * hr, 0.12 * hr))
        S(cv, tb([(g * 0.72, -0.16 if kind != 'stern' else -0.24), (g * 0.42, -0.27), (g * 0.13, -0.14 if kind == 'stern' else -0.22)], (0.12, 0.23, 0.14)), '#f6f4f2', bv=0.006, gl=0.1, sh=0.1, ol=0.35, ow=0.005)
    S(cv, KP.curve_m([H_(-0.07, 0.02), H_(0.07, 0.02), H_(0.17, 0.34), H_(0.10, 0.44), H_(-0.10, 0.44), H_(-0.17, 0.34)]), lighten(skin, 0.06), bv=0.008, gl=0.2, sh=0.12, ol=0.3, ow=0.005)
    wb, sb = '#ffffff', '#c4c2cc'
    if kind == 'lady':
        cv.over('#b0443c', tb([(-0.28, 0.66), (0, 0.72), (0.28, 0.66)], (0.06, 0.13, 0.06)))
        S(cv, KP.curve_m([H_(0.0, -0.80), H_(-0.42, -0.62), H_(-0.86, -0.10), H_(-1.02, 0.70), H_(-1.30, 1.90), H_(-1.48, 0.60), H_(-1.30, -0.50), H_(-0.78, -1.20), H_(0, -1.36), H_(0.78, -1.20), H_(1.30, -0.50), H_(1.48, 0.60),
                          H_(1.30, 1.90), H_(1.02, 0.70), H_(0.86, -0.10), H_(0.42, -0.62)]), vgrad(wb, sb, hy - hr * 1.3, hy + hr * 2.0), bv=0.018, gl=0.35, sh=0.1, ol=0.45)
        S(cv, tb([(-0.95, -0.66), (0, -1.04), (0.95, -0.66)], (0.10, 0.17, 0.10)), '#f0cb62', bv=0.008, gl=0.7, sh=0.1, ol=0.45, ow=0.006)
        return
    L = 3.55 if kind == 'stern' else 2.55
    beard = KP.curve_m([H_(-1.02, 0.10), H_(-1.12, 0.80), H_(-1.02, 1.55), H_(-0.62, 1.55 + (L - 1.55) * 0.55), H_(-0.10, L), H_(0.12, L), H_(0.62, 1.55 + (L - 1.55) * 0.55), H_(1.02, 1.55), H_(1.12, 0.80), H_(1.02, 0.10),
                        H_(0.80, 0.36), H_(0.50, 0.58), H_(0.0, 0.56), H_(-0.50, 0.58), H_(-0.80, 0.36)])
    S(cv, beard, vgrad(wb, sb, hy, hy + L * hr), bv=0.022, gl=0.25, sh=0.55, ol=0.6)
    KP.folds(cv, beard, [[H_(u * 0.9, 0.75), H_(u * 0.75, 1.5), H_(u * 0.25, L * 0.90)] for u in (-0.8, -0.35, 0.1, 0.5, 0.9)], 0.16 * hr, 0.34)
    cv.over('#7a2e28', tb([(-0.20, 0.76), (0, 0.79), (0.20, 0.76)], (0.06, 0.13, 0.06)))
    S(cv, union(tb([(0.02, 0.56), (0.42, 0.60), (0.78, 0.92)], (0.20, 0.23, 0.07)), tb([(-0.02, 0.56), (-0.42, 0.60), (-0.78, 0.92)], (0.20, 0.23, 0.07))), wb, bv=0.007, gl=0.2, sh=0.15, ol=0.4, ow=0.005)
    if kind == 'stern':
        S(cv, KP.curve_m([H_(-1.06, 0.20), H_(-1.12, -0.45), H_(-0.62, -1.10), H_(0, -1.28), H_(0.62, -1.10), H_(1.12, -0.45), H_(1.06, 0.20), H_(0.86, -0.30), H_(0.50, -0.72), H_(0, -0.82), H_(-0.50, -0.72), H_(-0.86, -0.30)]),
          vgrad(wb, sb, hy - hr * 1.3, hy), bv=0.014, gl=0.3, sh=0.0, ol=0.45)
    else:
        for g in (-1, 1):
            S(cv, KP.curve_m([H_(g * 0.88, -0.55), H_(g * 1.22, -0.45), H_(g * 1.32, 0.05), H_(g * 1.10, 0.42), H_(g * 0.95, 0.20)]), wb, bv=0.010, gl=0.2, sh=0.0, ol=0.4)
        cv.add('#ffffff', blur(ell(*H_(-0.25, -0.72), 0.26 * hr, 0.14 * hr), 0.05 * hr) * 0.6)


@reg
def centenarian_senate():
    """median age one hundred and forty; one of them is asleep"""
    cv = Canvas(7120)
    cv.fill(rgrad(0.5, 0.34, 0.80, '#a3242a', '#250508', 0.8))
    for x in np.arange(-0.04, 1.05, 0.074):                                   # heavy curtains
        cv.mul(blur(rect(x, 0, x + 0.026, 1.0), 0.012), 0.45)
        cv.add('#ff8a70', blur(rect(x + 0.040, 0, x + 0.050, 0.9), 0.006) * 0.12)
    S(cv, rect(-0.1, 0.045, 1.1, 0.082), '#d8a63a', bv=0.010, gl=0.7, sh=0.4)
    S(cv, rect(-0.1, 0.925, 1.1, 1.05), vgrad('#6a2420', '#2a0a0a', 0.92, 1.0), bv=0.008, gl=0.3, sh=0)
    _elder(cv, 0.188, 0.560, 0.900, '#dca888', 'asleep')
    _elder(cv, 0.812, 0.560, 0.900, '#a8704c', 'lady')
    _elder(cv, 0.500, 0.500, 1.120, '#e8b896', 'stern')
    return fin(cv, 'steel')


def _athlete(cv, o, ang, s, suit, trim, skin, hair, d=1, J=None, tilt=0, k=1.42):
    """a player in flight, painted in body coordinates (x forward, y down, unit s) and turned by ang degrees (counter-clockwise) about o;
    tilt = how far the head is laid back, k = size of the head"""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    cb, sb, hk = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)), k
    Q = lambda x, y: (o[0] + s * (d * x * ca + y * sa), o[1] + s * (-d * x * sa + y * ca))
    T = lambda pts, w: KP.tube([Q(*p) for p in pts], [q * s for q in w])
    j = dict(a1=[(0.035, -0.245), (0.120, -0.440), (0.110, -0.640)], a2=[(-0.035, -0.245), (-0.190, -0.215), (-0.300, -0.345)],
             l1=[(0.020, 0.030), (0.165, 0.150), (0.075, 0.345)], l2=[(-0.020, 0.030), (-0.050, 0.240), (-0.195, 0.395)])
    j.update(J or {})
    dim = darken(suit, 0.22)

    def hand(p, e):                                                          # an open hand with fingers
        L = math.hypot(p[0] - e[0], p[1] - e[1])
        ux, uy = (p[0] - e[0]) / L, (p[1] - e[1]) / L
        m = T([p, (p[0] + ux * 0.045, p[1] + uy * 0.045)], (0.062, 0.070))
        for k in (-1.4, -0.45, 0.45, 1.4):
            b = (p[0] + ux * 0.05 - uy * 0.020 * k, p[1] + uy * 0.05 + ux * 0.020 * k)
            m = union(m, T([b, (b[0] + ux * 0.062 - uy * 0.012 * k, b[1] + uy * 0.062 + ux * 0.012 * k)], (0.026, 0.021)))
        return m
    for k, c in (('a2', dim), ('l2', dim)):
        p = j[k]
        if k == 'a2':
            S(cv, hand(p[-1], p[-2]), darken(skin, 0.12), bv=0.012, gl=0.2, sh=0.2)
            S(cv, T(p, (0.092, 0.078, 0.066)), c, bv=0.020, gl=0.45, sh=0.3)
        else:
            S(cv, T([p[-1], (p[-1][0] + (p[-1][0] - p[-2][0]) * 0.32, p[-1][1] + (p[-1][1] - p[-2][1]) * 0.32)], (0.078, 0.056)), darken(trim, 0.15), bv=0.014, gl=0.4, sh=0.25)
            S(cv, T(p, (0.125, 0.096, 0.076)), c, bv=0.026, gl=0.45, sh=0.3)
    S(cv, T([(0.012, -0.345), (0.0, -0.255)], (0.070, 0.090)), darken(skin, 0.15), bv=0.014, gl=0.1, sh=0)
    tor = T([(0.0, -0.268), (0.004, -0.215), (0.004, -0.110), (0.0, 0.020)], (0.125, 0.200, 0.182, 0.158))
    S(cv, tor, suit, bv=0.040, gl=0.5, sh=0.35)
    S(cv, T([(-0.085, -0.115), (0.0, -0.095), (0.088, -0.115)], (0.034, 0.044, 0.034)) * tor, trim, bv=0.006, gl=0.4, sh=0, ol=0.2)
    p = j['l1']
    S(cv, T([p[-1], (p[-1][0] + (p[-1][0] - p[-2][0]) * 0.32, p[-1][1] + (p[-1][1] - p[-2][1]) * 0.32)], (0.082, 0.060)), trim, bv=0.014, gl=0.4, sh=0.25)
    S(cv, T(p, (0.132, 0.100, 0.080)), suit, bv=0.028, gl=0.5, sh=0.35)
    S(cv, T([(p[1][0] - 0.02, p[1][1] - 0.02), (p[1][0] + 0.02, p[1][1] + 0.02)], (0.078, 0.078)), trim, bv=0.012, gl=0.5, sh=0, ol=0.3)
    # head
    k = hk
    hx, hy = 0.030, -0.392 - 0.05 * (hk - 1.42)
    HQ = lambda x, y: Q(hx + (x * cb + y * sb) * k, hy + (-x * sb + y * cb) * k)
    S(cv, KP.curve_m([HQ(x, y) for x, y in KP.HEAD]), skin, bv=0.024, gl=0.2, sh=0.25)
    hr = [(0.058, -0.046), (0.046, -0.080), (0.004, -0.096), (-0.046, -0.084), (-0.080, -0.044), (-0.083, 0.004), (-0.070, 0.042), (-0.044, 0.046), (-0.036, 0.020), (-0.026, -0.006), (-0.008, -0.012), (0.002, 0.004),
          (0.010, -0.018), (0.020, -0.042), (0.042, -0.052)]
    S(cv, KP.curve_m([HQ(x, y) for x, y in hr]), hair, bv=0.014, gl=0.4, sh=0, ol=0.4)
    H2 = lambda pts, w: KP.tube([HQ(*q) for q in pts], [q * s * k for q in w])
    S(cv, H2([(-0.080, -0.030), (0.000, -0.052), (0.062, -0.034)], (0.018, 0.020, 0.018)), trim, bv=0.004, gl=0.4, sh=0, ol=0.3)
    cv.over('#fff8ec', H2([(0.042, -0.004), (0.050, -0.004)], (0.018, 0.018)))
    cv.over('#1c120e', H2([(0.050, -0.004), (0.051, -0.003)], (0.012, 0.012)))
    cv.over('#7a2a24', H2([(0.038, 0.048), (0.060, 0.044)], (0.007, 0.011)))
    p = j['a1']
    S(cv, hand(p[-1], p[-2]), skin, bv=0.014, gl=0.2, sh=0.3)
    S(cv, T(p, (0.100, 0.084, 0.068)), suit, bv=0.022, gl=0.5, sh=0.4)
    S(cv, T([(p[-1][0], p[-1][1] + 0.020), (p[-1][0], p[-1][1] - 0.008)], (0.074, 0.072)), trim, bv=0.008, gl=0.4, sh=0, ol=0.3)
    return Q(p[-1][0], p[-1][1] - 0.11)


@reg
def zero_g_coliseum():
    """no up, no down, one ball"""
    cv = Canvas(7121)
    r2 = cv.rng
    cx, cy = 0.5, 0.5
    cv.fill('#0c1a48')
    rows = ((0.665, 0.655), (0.598, 0.588), (0.531, 0.521), (0.464, 0.454))
    for i, (a, b) in enumerate(rows):                                        # the stands, row under row
        S(cv, ell(cx, cy, a, b), ('#1a2f74', '#22408e')[i % 2], bv=0.010, gl=0.1, sh=0.3, ol=0.6)
        n = int(2 * math.pi * 0.5 * (a + b) / 0.056)
        for k in range(n):
            t = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            x, y = cx + (a - 0.034) * math.cos(t), cy + (b - 0.034) * math.sin(t)
            if not (0.03 < x < 0.97 and 0.03 < y < 0.97):
                continue
            c = ('#ff8a2a', '#ffd24a', '#5ac8ff', '#f4f0e8', '#ff5a4a', '#7ae0a0')[int(r2.integers(6))]
            c = mix(c, '#24408e', 0.38)                                      # the stands lie in half shade, the light is on the field
            cv.over(darken(c, 0.12), ell(x, y + 0.012, 0.022, 0.017))
            cv.over(mix(('#f0c6a4', '#c68a60', '#8a5636', '#e2ad84')[int(r2.integers(4))], '#24408e', 0.30), ell(x, y - 0.006, 0.0155))
    a, b = 0.394, 0.384
    m = ring(cx, cy, a, b, 0.026)
    cv.glow(m, '#5ac8ff', 0.030, 0.9)
    S(cv, m, '#eaf8ff', bv=0.010, gl=0.7, sh=0.2, ol=0.5)
    inn = ell(cx, cy, a - 0.012, b - 0.012)
    cv.over(rgrad(0.5, 0.5, 0.43, '#d4f2ff', '#1a48b8', 0.75), inn)
    cv.mul(np.clip(inn - blur(shift(inn, 0.006, 0.012), 0.020), 0, 1), 0.55)
    ang, d = np.arctan2(YN - cy, XN - cx), np.hypot(XN - cx, YN - cy)
    wh = np.clip(np.cos(3 * ang + 16.0 * d) * 3 - 2.0, 0, 1) * np.clip(d / 0.10 - 0.6, 0, 1) * inn         # the field turns round the ball
    cv.add('#ffffff', blur(wh.astype(np.float32), 0.004) * 0.35)
    # --- the players: one from above, one from below, the ball between their hands
    A = [(-0.010, -0.235), (0.190, -0.390), (0.165, -0.620)]
    F = [(0.030, -0.240), (-0.120, -0.120), (-0.265, -0.215)]
    legs = dict(l1=[(0.020, 0.030), (0.200, 0.080), (0.165, 0.265)], l2=[(-0.020, 0.030), (-0.040, 0.220), (-0.195, 0.290)])
    o, s = (0.226, 0.214), 0.500
    _athlete(cv, o, -125.0, s, '#ff7a14', '#ffffff', '#c68a60', '#1c1210', d=1, J=dict(a2=A, a1=F, **legs), tilt=42, k=1.62)
    _athlete(cv, (1 - o[0], 1 - o[1]), 55.0, s, '#12b8e8', '#ffe04a', '#f4cba8', '#a8401c', d=1, J=dict(a2=A, a1=F, **legs), tilt=42, k=1.62)
    ball = ell(cx, cy, 0.072)
    cv.glow(ball, '#ffc83a', 0.065, 1.2)
    S(cv, ball, rgrad(cx - 0.02, cy - 0.025, 0.09, '#fffbe0', '#ffb01c', 1.0), bv=0.030, gl=0.9, sh=0.1, ol=0.55)
    cv.over('#e07a10', union(arc(cx - 0.077, cy, 0.060, 0.080, -55, 55, 0.010), arc(cx + 0.077, cy, 0.060, 0.080, 125, 235, 0.010)) * ball * 0.8)
    return fin(cv, 'steel')


@reg
def deep_sky_survey_nexus():
    """six telescopes, one very sharp picture"""
    cv = Canvas(7122)
    K.space(cv, '#080705', neb='#4a3208', nstars=60)
    cx, cy, R = 0.5, 0.5, 0.372
    cv.add('#d8a03a', ring(cx, cy, R, R, 0.010) * 0.55)
    cv.add('#ffcf6a', np.clip(1 - np.hypot(XN - cx, YN - cy) / 0.40, 0, 1).astype(np.float32) ** 1.5 * 0.30)
    angs = [math.radians(a) for a in (-90, -30, 30, 90, 150, 210)]
    for a in angs:                                                           # the beams
        p, q = (cx + (R - 0.05) * math.cos(a), cy + (R - 0.05) * math.sin(a)), (cx + 0.195 * math.cos(a), cy + 0.195 * math.sin(a))
        beam(cv, [p, q], '#ffc23a', 0.015, glow=0.020)
    # --- the planet, sharp enough to see its weather
    r = 0.212
    disc = ell(cx, cy, r)
    nx, ny = (XN - cx) / r, (YN - cy) / r
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lam = np.clip(-0.50 * nx - 0.55 * ny + 0.62 * nz, 0, 1.1)
    cv.glow(disc, '#6ab8ff', 0.030, 0.75)
    f = noise(cv.rng, 7, 4) + 0.10 * np.sin(nx * 2.2 + 0.6) - 0.10 * np.abs(ny)
    g = noise(cv.rng, 16, 3)
    t0 = float(np.percentile(f[disc > 0.5], 63))                               # a good third of it is land
    land = np.clip((f - t0) / 0.012 + 0.5, 0, 1).astype(np.float32)
    col = ramp(np.clip((t0 - f) / 0.14, 0, 1), [(0, '#6ad4f4'), (0.22, '#2f90ee'), (1, '#1552bc')])
    col = col * (1 - land[..., None]) + ramp(g, [(0.25, '#7a4420'), (0.50, '#bc763a'), (0.75, '#e8b066')]) * land[..., None]
    ice = np.clip((np.abs(ny + 0.05 * np.sin(nx * 9)) - 0.88) / 0.02, 0, 1)
    col = col * (1 - ice[..., None]) + C('#f4faff') * ice[..., None]
    w = noise(cv.rng, 11, 3)
    w = cv2.resize(np.ascontiguousarray(w[:, :int(W * 0.42)], np.float32), (W, H), interpolation=cv2.INTER_LINEAR)       # the weather, drawn out along the wind
    t1 = float(np.percentile(w[disc > 0.5], 76))
    cl = np.clip((w - t1) / 0.045, 0, 1).astype(np.float32)
    sx, sy = cx + 0.36 * r, cy + 0.34 * r                                    # a cyclone
    cl = cl * (1 - ell(sx, sy, 0.064, 0.056, soft=4.0))
    for q in (0, 180):
        cl = union(cl, KP.tube([(sx + 0.052 * (t / 14.0) * math.cos(math.radians(q + 24 * t)), sy + 0.044 * (t / 14.0) * math.sin(math.radians(q + 24 * t))) for t in range(1, 15)], [0.018 - 0.0009 * t for t in range(14)]))
    cl = blur(cl, 0.0025) * disc
    col = col * (1 - 0.35 * np.clip(shift(cl, 0.007, 0.009) - cl, 0, 1))[..., None]
    col = col * (1 - cl[..., None]) + C('#ffffff') * cl[..., None]
    cv.over(np.clip(col * (0.16 + 1.02 * lam)[..., None], 0, 1).astype(np.float32), disc)
    cv.add('#8fd0ff', ((1 - nz) ** 2.2 * disc * np.clip(0.25 + lam, 0, 1)).astype(np.float32) * 0.75)
    # --- corner marks of the picture
    s, L = 0.222, 0.055
    br = Z()
    for gx in (-1, 1):
        for gy in (-1, 1):
            br = np.maximum(br, line([(cx + gx * s, cy + gy * (s - L)), (cx + gx * s, cy + gy * s), (cx + gx * (s - L), cy + gy * s)], 0.014))
    cv.glow(br, '#ffb020', 0.012, 0.5)
    cv.over('#ffe49a', br)
    # --- the telescopes
    for a in angs:
        ux, uy = -math.cos(a), -math.sin(a)                                   # towards the planet
        nx, ny = -uy, ux
        ox, oy = cx + R * math.cos(a), cy + R * math.sin(a)
        P = lambda u, v: (ox + ux * u + nx * v, oy + uy * u + ny * v)
        for g in (-1, 1):
            S(cv, poly([P(-0.050, g * 0.030), P(0.006, g * 0.030), P(0.006, g * 0.112), P(-0.050, g * 0.112)]), '#2f5fc8', bv=0.008, gl=0.7, sh=0.3, ol=0.6)
            cv.over('#bcd4ff', line([P(-0.022, g * 0.034), P(-0.022, g * 0.108)], 0.007) * 0.7)
        S(cv, KP.tube([P(-0.062, 0), P(-0.040, 0)], (0.050, 0.062)), '#8a8f9c', bv=0.012, gl=0.6, sh=0.3)
        S(cv, poly([P(-0.050, -0.036), P(0.052, -0.036), P(0.052, 0.036), P(-0.050, 0.036)]), '#f0c24a', bv=0.018, gl=0.85, sh=0.4)
        S(cv, poly([P(0.040, -0.046), P(0.066, -0.046), P(0.066, 0.046), P(0.040, 0.046)]), '#fff2c8', bv=0.008, gl=0.8, sh=0.2)
        cv.over('#fffbe6', line([P(0.066, -0.026), P(0.066, 0.026)], 0.014))
        cv.glow(line([P(0.068, -0.02), P(0.068, 0.02)], 0.014), '#ffd050', 0.018, 0.8)
    return fin(cv, 'steel')


def _container(cv, x, y, w, h, col, ribs=6, sh=0.3, side=0.0):
    """a freight container seen from its long side; (x, y) = lower left corner"""
    if side:
        S(cv, poly([(x + w, y - h), (x + w + side, y - h - side * 0.45), (x + w + side, y - side * 0.45), (x + w, y)]), darken(col, 0.45), bv=0.004, gl=0.1, sh=sh, ol=0.6)
        S(cv, poly([(x, y - h), (x + side, y - h - side * 0.45), (x + w + side, y - h - side * 0.45), (x + w, y - h)]), lighten(col, 0.35), bv=0.004, gl=0.2, sh=0, ol=0.6)
    m = rect(x, y - h, x + w, y)
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.15), y - h, y), bv=0.008, gl=0.3, sh=sh, ol=0.65)
    p = w / ribs
    rb = union(*[rect(x + p * (i + 0.30), y - h * 0.84, x + p * (i + 0.62), y - h * 0.16) for i in range(ribs)])
    cv.mul(rb, 0.34)
    cv.add('#ffffff', shift(rb, -p * 0.26, 0) * (1 - rb) * m * 0.20)


@reg
def orbital_logistics_exchange():
    """a harbour whose busiest quay is straight up"""
    cv = Canvas(7123)
    hz = 0.640
    cv.fill(ramp(YN, [(0.0, '#1c3f8c'), (0.22, '#5a6cb8'), (0.42, '#e08aa0'), (0.55, '#ffb070'), (0.64, '#ffe49a')]))
    for x, y, a, b in ((0.20, 0.130, 0.24, 0.016), (0.88, 0.300, 0.22, 0.016), (0.30, 0.235, 0.15, 0.012), (0.80, 0.165, 0.16, 0.012), (0.92, 0.445, 0.20, 0.013)):
        cv.over('#ffc0a8', blur(ell(x, y, a, b), 0.010) * 0.65)
    d = np.hypot(XN - 0.815, YN - 0.575)
    cv.add('#ffb040', np.clip(np.exp(-d / 0.16), 0, 1).astype(np.float32) * 0.75)
    cv.over('#fff8d0', ell(0.815, 0.575, 0.066, soft=1.2))
    K.sea(cv, '#b0605a', hz, '#ffe0a0', 0.8)
    cv.add('#ffd890', blur(rect(0.755, hz, 0.875, 0.86), 0.020) * 0.60)
    # --- the cable up into the sky
    x0 = 0.600
    cab = poly([(x0 - 0.0085, -0.02), (x0 + 0.0085, -0.02), (x0 + 0.0085, 0.80), (x0 - 0.0085, 0.80)])
    cv.glow(cab, '#ffffff', 0.020, 0.75)
    cv.over('#ffffff', cab)
    cv.over('#3a4a78', rect(x0 + 0.0045, -0.02, x0 + 0.0105, 0.80) * 0.55)
    # --- the crane
    st = '#23407c'
    legs = lines([[(0.115, 0.86), (0.135, 0.400)], [(0.330, 0.86), (0.310, 0.400)], [(0.122, 0.665), (0.323, 0.665)], [(0.125, 0.64), (0.315, 0.420)], [(0.055, 0.400), (0.515, 0.400)], [(0.225, 0.400), (0.225, 0.250)],
                  [(0.225, 0.255), (0.500, 0.395)], [(0.225, 0.255), (0.070, 0.395)]], 0.026)
    S(cv, legs, st, bv=0.008, gl=0.4, sh=0.2, ol=0.5)
    S(cv, rrect(0.395, 0.408, 0.465, 0.446, 0.006), '#ffb020', bv=0.008, gl=0.4, sh=0.2)
    cv.over('#1a2a50', lines([[(0.412, 0.44), (0.412, 0.500)], [(0.448, 0.44), (0.448, 0.500)]], 0.008))
    _container(cv, 0.355, 0.585, 0.150, 0.080, '#f2b020', 5, 0.2)
    # --- the quay
    S(cv, rect(-0.1, 0.862, 1.1, 1.05), vgrad('#a08a88', '#4a3c48', 0.86, 1.0), bv=0.010, gl=0.1, sh=0.3)
    cv.over('#ffd24a', rect(-0.1, 0.905, 1.1, 0.918) * 0.8)
    W_, H_ = 0.172, 0.092
    for i, j, c in ((0, 0, '#2a78c8'), (1, 0, '#e0562a'), (0, 1, '#2aa06a'), (1, 1, '#f2e8d8'), (0, 2, '#8a4ac0')):
        _container(cv, 0.070 + i * (W_ + 0.006), 0.888 - j * (H_ + 0.003), W_, H_, c, 6)
    for i, j, c in ((0, 0, '#f2b020'), (0, 1, '#2a78c8')):
        _container(cv, 0.765 + i * (W_ + 0.006), 0.888 - j * (H_ + 0.003), W_, H_, c, 6)
    # --- the foot of the cable
    S(cv, poly([(x0 - 0.125, 0.888), (x0 - 0.050, 0.735), (x0 + 0.050, 0.735), (x0 + 0.125, 0.888)]), hgrad('#ffffff', '#8a93ac', x0 - 0.11, x0 + 0.11), bv=0.018, gl=0.5, sh=0.4, grad=0)
    S(cv, rrect(x0 - 0.070, 0.700, x0 + 0.070, 0.745, 0.016), '#dfe6f0', bv=0.012, gl=0.6, sh=0.3)
    for x in (x0 - 0.045, x0, x0 + 0.045):
        dot(cv, x, 0.812, 0.013, '#3ae0ff', 1.4)
    # --- the red container on its way
    for y in (0.120, 0.385):
        S(cv, rrect(x0 - 0.050, y - 0.024, x0 + 0.050, y + 0.024, 0.010), '#ffc83a', bv=0.012, gl=0.6, sh=0.3)
    _container(cv, x0 - 0.150, 0.345, 0.270, 0.180, '#e81e18', 6, 0.35, 0.050)
    cv.glow(ell(x0, 0.418, 0.030, 0.012), '#5ae8ff', 0.026, 1.0)
    cv.over('#d8fbff', ell(x0, 0.416, 0.034, 0.010))
    return fin(cv, 'steel')


def spl(pts, n=8):
    """points of a smooth curve through pts"""
    P = np.array([pts[0]] + list(pts) + [pts[-1]], np.float64)
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.arange(n) / float(n):
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((float(q[0]), float(q[1])))
    out.append((float(P[-1][0]), float(P[-1][1])))
    return out


def strip(pts, ws, n=8):
    """a smooth ribbon through pts whose width runs through the list ws: (mask, points of its middle line)"""
    p = spl(pts, n)
    return KP.tube(p, [float(q) for q in np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(ws)), ws)]), p


@reg
def helioforge_receiving_station():
    """where they smelt the sun"""
    from icons_r16_st import sun
    cv = Canvas(7124)
    cv.fill(ramp(YN, [(0.0, '#2c0a12'), (0.40, '#7a260a'), (0.66, '#d8640e'), (0.80, '#5a1e0a'), (1.0, '#140808')]))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.65 + 0.60 * n[..., None]), 0, 1).astype(np.float32)
    cx, cy = 0.5, 0.700
    sx, sy, sr = cx, 0.200, 0.262
    for i, a in enumerate(range(-20, 201, 17)):                                # its rays
        q = math.radians(a)
        L = 0.105 if i % 2 else 0.070
        c, s_ = math.cos(q), -math.sin(q)
        if s_ > 0.40:
            continue
        b = (sx + (sr + 0.010) * c, sy + (sr + 0.010) * s_)
        m = poly([(b[0] - 0.030 * s_, b[1] + 0.030 * c), (b[0] + 0.030 * s_, b[1] - 0.030 * c), (b[0] + L * c, b[1] + L * s_)], soft=1.0)
        cv.glow(m, '#ff7a10', 0.016, 0.6)
        cv.over('#ffa820', m)
    for g in (-1, 1):                                                        # the two masts of the station
        x = 0.5 + g * 0.400
        S(cv, poly([(x - 0.062, 1.02), (x - 0.036, 0.480), (x + 0.036, 0.480), (x + 0.062, 1.02)]), hgrad('#4c333c', '#150b12', x - 0.05, x + 0.05), bv=0.010, gl=0.2, sh=0.3)
        S(cv, rrect(x - 0.062, 0.440, x + 0.062, 0.488, 0.010), '#6a4a50', bv=0.010, gl=0.3, sh=0.3)
        for y in (0.530, 0.580, 0.630):
            cv.over('#ffc24a', rect(x - 0.018, y, x + 0.018, y + 0.022))
        dot(cv, x, 0.425, 0.014, '#ff4a2a', 1.8)
    disc = sun(cv, sx, sy, sr, glow=0.45, core='#ffd65a', mid='#ffb52a', edge='#ff7410')
    f = noise(cv.rng, 9, 4)
    cv.over('#ff8a14', disc * np.clip((0.50 - f) / 0.30, 0, 1) * 0.42)          # slow cells on its face, no hard edges
    cv.over('#fff2a8', disc * np.clip((f - 0.54) / 0.30, 0, 1) * 0.50)
    # --- the basin
    rx, ry = 0.360, 0.085
    body = KP.curve_m([(cx - rx, cy), (cx - rx + 0.010, cy + 0.08), (cx - 0.285, cy + 0.185), (cx - 0.175, cy + 0.245), (cx + 0.175, cy + 0.245), (cx + 0.285, cy + 0.185), (cx + rx - 0.010, cy + 0.08), (cx + rx, cy), (cx, cy - 0.05)])
    S(cv, union(rect(cx - 0.215, 0.90, cx - 0.125, 1.02), rect(cx + 0.125, 0.90, cx + 0.215, 1.02)), '#2a2028', bv=0.010, gl=0.2, sh=0.3)
    S(cv, body, hgrad('#6e6674', '#17131b', cx - rx, cx + rx), bv=0.040, gl=0.45, sh=0.6)
    for k in range(-2, 3):                                                   # it is hot in there
        x = cx + 0.118 * k
        y = cy + 0.158 - 0.010 * k * k
        s_ = rrect(x - 0.034, y - 0.016, x + 0.034, y + 0.016, 0.014)
        cv.glow(s_, '#ff7a14', 0.024, 0.9)
        cv.over(vgrad('#ffe27a', '#ff8a1a', y - 0.016, y + 0.016), s_)
    S(cv, ell(cx, cy, rx + 0.030, ry + 0.024), hgrad('#8d8492', '#2b242f', cx - rx, cx + rx), bv=0.014, gl=0.6, sh=0.4)
    cv.over('#2a0a04', ell(cx, cy, rx - 0.006, ry - 0.004))
    melt = ell(cx, cy + 0.008, rx - 0.022, ry - 0.016)
    cv.over(rgrad(cx, cy, 0.34, '#fff6c0', '#ff6a0c', 0.8), melt)
    cv.glow(melt, '#ff8a1a', 0.070, 0.9)
    for q in (0.42, 0.68):
        cv.add('#fff6c0', ring(cx, cy + 0.008, rx * q, (ry - 0.01) * q, 0.010) * melt * 0.8)
    # --- the falling gold: it is drawn out of the sun like honey from a spoon
    hw = 0.046 + 0.150 * np.exp(-np.clip(YN - 0.360, 0, 1) / 0.062) + 0.022 * np.clip((YN - 0.62) / 0.08, 0, 1)
    off = 0.005 * np.sin(YN * 36)
    lat = np.abs(XN - cx - off) / hw
    st = (np.clip((1 - lat) * hw / 0.005 + 0.5, 0, 1) * band(0.300, 0.704) * np.clip((YN - 0.330) / 0.100, 0, 1)).astype(np.float32)
    cv.glow(st, '#ffa020', 0.035, 0.70)
    cv.over(ramp(lat, [(0, '#fffef2'), (0.40, '#fff3ac'), (0.72, '#ffd03a'), (1.0, '#ff8c14')]), st)
    for u in (-0.42, 0.36):
        cv.over('#ff9a18', (np.clip(1 - np.abs((XN - cx - off) / hw - u) / 0.12, 0, 1) * st * np.clip((YN - 0.47) / 0.05, 0, 1)).astype(np.float32) * 0.70)
    cv.over('#fffbe6', blur(ell(cx, cy + 0.004, 0.105, 0.028), 0.006))
    for i in range(24):                                                      # sparks, all the way round
        a = math.radians(198 + 6.0 * (i + float(cv.rng.uniform(0.2, 0.8))))
        r0 = cv.rng.uniform(0.085, 0.200)
        r1 = r0 + cv.rng.uniform(0.022, 0.050)
        s_ = line([(cx + 1.35 * r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + 1.35 * r1 * math.cos(a), cy + r1 * math.sin(a))], 0.0115)
        cv.glow(s_, '#ff9a20', 0.010, 0.8)
        cv.over('#fff0a8', s_)
    return fin(cv, 'steel')


def _net(pts, ws, n):
    """a limb as a framework: segments between its two edges, and the joints"""
    P = np.array(pts, np.float64)
    L = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    t = np.linspace(0, L[-1], n + 1)
    x, y, w = np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1]), np.interp(t, L, ws)
    dx, dy = np.gradient(x), np.gradient(y)
    q = np.hypot(dx, dy)
    nx, ny = -dy / q, dx / q
    a = [(float(x[i] + nx[i] * w[i] * 0.44), float(y[i] + ny[i] * w[i] * 0.44)) for i in range(n + 1)]
    b = [(float(x[i] - nx[i] * w[i] * 0.44), float(y[i] - ny[i] * w[i] * 0.44)) for i in range(n + 1)]
    return [[a[i], b[i]] for i in range(n + 1)] + [[a[i], b[i + 1]] if i % 2 else [b[i], a[i + 1]] for i in range(n)], a + b


@reg
def trauma_regeneration_ward():
    """the rest of the hand is due on Thursday"""
    cv = Canvas(7126)
    cv.fill(vgrad('#ffffff', '#a9cfd2', 0.0, 1.0))
    for x in (0.02, 0.26, 0.50, 0.74, 0.98):
        cv.mul(rect(x - 0.004, 0, x + 0.004, 1), 0.16)
    # --- the pulse
    S(cv, rrect(0.100, 0.066, 0.900, 0.206, 0.022), '#dbe7ea', bv=0.012, gl=0.5, sh=0.35)
    scr = rrect(0.118, 0.083, 0.882, 0.190, 0.012)
    cv.over(vgrad('#0a3a46', '#05202a', 0.08, 0.20), scr)
    pul = line([(0.10, 0.143), (0.225, 0.143), (0.255, 0.123), (0.285, 0.143), (0.325, 0.143), (0.345, 0.158), (0.375, 0.095), (0.408, 0.181), (0.430, 0.143), (0.480, 0.143), (0.515, 0.121), (0.550, 0.143), (0.610, 0.143), (0.630, 0.158),
                (0.660, 0.095), (0.693, 0.181), (0.715, 0.143), (0.90, 0.143)], 0.016) * scr
    cv.glow(pul, '#20ffb0', 0.016, 0.9)
    cv.over('#b4ffe2', pul)
    # --- stand and glass tube
    S(cv, rrect(0.150, 0.822, 0.850, 0.940, 0.024), vgrad('#ffffff', '#9fb8c0', 0.82, 0.94), bv=0.018, gl=0.4, sh=0.4)
    for i, c in enumerate(('#2fd8a0', '#2fd8a0', '#2fd8a0', '#ffb43a')):
        dot(cv, 0.395 + 0.070 * i, 0.890, 0.015, c, 1.1)
    y0, y1 = 0.242, 0.806
    tb = rect(0.09, y0, 0.91, y1)
    cv.mul(blur(shift(tb, 0.010, 0.030), 0.020) * (1 - tb), 0.35)
    cv.over(ramp((YN - y0) / (y1 - y0), [(0, '#d2fff8'), (0.06, '#48ccc8'), (0.45, '#0c7886'), (0.90, '#043e50'), (1, '#2a9ca4')]), tb)
    # --- the arm: whole as far as the knuckles, a framework of light beyond
    W_ = (0.078, 0.070, 0.056)
    fing = [([(0.592, 0.452), (0.682, 0.378), (0.752, 0.322)], W_, 3), ([(0.615, 0.506), (0.725, 0.470), (0.812, 0.446)], W_, 3), ([(0.612, 0.566), (0.722, 0.580), (0.806, 0.598)], W_, 3), ([(0.580, 0.622), (0.662, 0.680), (0.724, 0.732)], (0.070, 0.060, 0.050), 3)]
    thumb = ([(0.462, 0.480), (0.492, 0.385), (0.538, 0.310)], (0.105, 0.080, 0.060))
    palm = KP.curve_m([(0.365, 0.460), (0.450, 0.440), (0.540, 0.415), (0.615, 0.430), (0.650, 0.510), (0.640, 0.600), (0.575, 0.662), (0.470, 0.648), (0.365, 0.605)])
    arm_ = union(KP.tube([(0.05, 0.532), (0.21, 0.528), (0.33, 0.530), (0.41, 0.533)], (0.265, 0.250, 0.186, 0.150)), palm, KP.tube(*thumb), *[KP.tube(p, w) for p, w, _ in fing])
    cut = XN - (0.590 + 0.013 * np.sin(YN * 58) + 0.010 * np.sin(YN * 117 + 1.0))
    new = np.clip(cut / 0.004 + 0.5, 0, 1).astype(np.float32)
    cv.mul(blur(shift(arm_, 0.012, 0.022), 0.016), 0.40)
    S(cv, arm_ * (1 - new), vgrad('#ffcaa0', '#d8805a', 0.38, 0.68), bv=0.045, gl=0.35, sh=0, ol=0.6)
    KP.folds(cv, arm_ * (1 - new), [[(0.395, 0.475), (0.412, 0.532), (0.395, 0.590)], [(0.505, 0.450), (0.522, 0.520), (0.480, 0.625)]], 0.022, 0.32)
    g_ = arm_ * new
    cv.glow(g_, '#30ffd8', 0.035, 0.95)
    cv.over(rgrad(0.60, 0.53, 0.28, '#e8fff0', '#2ad8d0', 0.8), g_ * 0.92)
    seg = []
    for p, w, k in fing:
        seg += _net(p, w, k)[0]
    seg += [[(0.600, 0.440), (0.645, 0.505)], [(0.645, 0.505), (0.600, 0.560)], [(0.600, 0.560), (0.625, 0.620)]]
    cv.over('#067888', lines(seg, 0.0105) * g_ * 0.80)
    cv.over('#ffffff', edge(g_, 0.0060) * 0.95)
    seam = np.clip(1 - np.abs(cut) / 0.013, 0, 1).astype(np.float32) * arm_
    cv.glow(seam, '#ffe26a', 0.022, 1.0)
    cv.over('#fffbd8', seam)
    # --- the needle of light at work on the middle finger
    S(cv, poly([(0.875, 0.390), (0.875, 0.502), (0.848, 0.466), (0.848, 0.426)]), '#f4fafc', bv=0.008, gl=0.7, sh=0.2)
    cv.add('#fff2a0', star(0.832, 0.443, 0.085, 4, 0.14, soft=1.2))
    cv.glow(ell(0.832, 0.443, 0.015), '#ffe45a', 0.030, 1.2)
    for _ in range(14):
        x, y, r = cv.rng.uniform(0.20, 0.84), cv.rng.uniform(0.29, 0.77), cv.rng.uniform(0.008, 0.017)
        cv.add('#dcfffa', ring(x, y, r, r, 0.007) * (1 - arm_) * 0.60)
    # --- reflections, caps
    cv.add('#ffffff', blur(rect(0.10, y0 + 0.026, 0.90, y0 + 0.056), 0.005) * 0.55)
    cv.add('#c8fff8', blur(rect(0.10, y1 - 0.046, 0.90, y1 - 0.032), 0.004) * 0.30)
    for a, b in ((0.058, 0.165), (0.868, 0.942)):
        S(cv, rrect(a, y0 - 0.026, b, y1 + 0.026, 0.024), vgrad('#ffffff', '#8ea6b0', y0, y1), bv=0.022, gl=0.6, sh=0.4)
    S(cv, rrect(0.158, 0.372, 0.196, 0.690, 0.018), '#3f86d8', bv=0.014, gl=0.4, sh=0.3)
    return fin(cv, 'steel')


@reg
def designer_microbrewery():
    """an ale with a genome"""
    cv = Canvas(7127)
    cv.fill('#54271b')
    h, w = 0.092, 0.205
    for j in range(11):
        for i in range(-1, 6):
            x, y = i * w - (j % 2) * w * 0.5 + 0.03, -0.04 + j * h
            cv.shape(rrect(x + 0.006, y + 0.006, x + w - 0.006, y + h - 0.006, 0.010), mix('#dc7c4c', '#a44c30', float(cv.rng.random())), bevel=0.010, gloss=0.1, shadow=0, outline=0, grad=0.06)
    d = np.hypot(XN - 0.36, (YN - 0.16) * 0.9)
    cv.img = np.clip(cv.img * (0.38 + 0.85 * np.exp(-(d / 0.46) ** 2))[..., None], 0, 1).astype(np.float32)
    # --- the kettle
    kx, y0, y1, kr = 0.345, 0.385, 0.850, 0.250
    cop = lambda a, b: ramp((XN - a) / (b - a), [(0, '#8a3a18'), (0.10, '#c86a34'), (0.23, '#ffe0b4'), (0.33, '#f2a266'), (0.62, '#b8582a'), (0.88, '#6a2810'), (1, '#9c4a24')])
    copv = lambda a, b: ramp((YN - a) / (b - a), [(0, '#a04a22'), (0.25, '#ffd8a4'), (0.45, '#e08a4c'), (1, '#6a2810')])
    S(cv, KP.tube([(kx, 0.150), (0.50, 0.105), (1.06, 0.105)], (0.085, 0.080, 0.080), 0.3) * (XN > kx + 0.02), copv(0.065, 0.145), bv=0.012, gl=0.6, sh=0.45, grad=0)
    S(cv, KP.tube([(kx, 0.110), (kx, 0.26)], (0.105, 0.120)), cop(kx - 0.055, kx + 0.055), bv=0.018, gl=0.6, sh=0.4, grad=0)
    S(cv, rrect(0.590, 0.055, 0.630, 0.155, 0.010), '#f0c070', bv=0.010, gl=0.7, sh=0.3)
    dome = ell(kx, y0 + 0.010, kr, 0.195) * band(-1, y0 + 0.012)
    S(cv, dome, cop(kx - kr, kx + kr), bv=0.050, gl=0.75, sh=0.5, grad=0.10)
    S(cv, rrect(kx - 0.085, 0.190, kx + 0.085, 0.228, 0.010), '#f0c070', bv=0.010, gl=0.7, sh=0.3)
    S(cv, rrect(kx - kr, y0, kx + kr, y1 + 0.04, 0.030), cop(kx - kr, kx + kr), bv=0.022, gl=0.6, sh=0.5, grad=0.06)
    S(cv, rrect(kx - kr - 0.014, y0 - 0.020, kx + kr + 0.014, y0 + 0.022, 0.012), hgrad('#ffdc9a', '#8a4a1c', kx - kr, kx + kr), bv=0.012, gl=0.7, sh=0.35)
    for k in range(-4, 5):
        S(cv, ell(kx + 0.057 * k, y0 + 0.001, 0.0115), '#fff0c0', bv=0.006, gl=0.8, sh=0.1, ow=0.006)
    # --- the hatch: one can see the brew glow
    hx, hy = kx - 0.050, 0.625
    S(cv, ell(hx, hy, 0.135), agrad('#ffe6a8', '#8a5a1c', 60), bv=0.018, gl=0.8, sh=0.45, grad=0)
    g_ = ell(hx, hy, 0.098)
    cv.over(rgrad(hx - 0.02, hy + 0.03, 0.12, '#c8fff0', '#0a7a8c', 1.0), g_)
    cv.glow(g_, '#18e0d0', 0.035, 0.75)
    cv.mul(np.clip(g_ - blur(shift(g_, 0.010, 0.014), 0.014), 0, 1), 0.6)
    for x, y, r in ((-0.040, 0.030, 0.014), (0.020, 0.045, 0.018), (0.045, -0.005, 0.012), (-0.010, -0.015, 0.015), (0.010, -0.055, 0.011)):
        cv.add('#ffffff', ring(hx + x, hy + y, r, r, 0.008) * 0.8)
    for k in range(6):
        a = math.radians(60 * k + 30)
        S(cv, ell(hx + 0.117 * math.cos(a), hy + 0.117 * math.sin(a), 0.011), '#fff0c0', bv=0.006, gl=0.8, sh=0.15, ow=0.006)
    # --- the bar
    S(cv, rect(-0.1, 0.872, 1.1, 1.05), vgrad('#a4602c', '#4e2812', 0.87, 1.0), bv=0.010, gl=0.2, sh=0.4)
    S(cv, rect(-0.1, 0.842, 1.1, 0.888), vgrad('#e8a258', '#b06a30', 0.842, 0.888), bv=0.010, gl=0.5, sh=0.3)
    # --- the glass
    gx, gb = 0.735, 0.900
    half = [(0.090, 0.0), (0.088, -0.035), (0.076, -0.100), (0.092, -0.210), (0.126, -0.340), (0.142, -0.460), (0.138, -0.575)]

    def shape_(k, b, top):
        q = [(u * k, max(top, min(b, v))) for u, v in half]
        p = spl(q, 6)
        return poly([(gx + u, gb + v) for u, v in p] + [(gx - u, gb + v) for u, v in p[::-1]])
    gm, lm = shape_(1.0, 0.0, -0.575), shape_(0.86, -0.030, -0.500)
    cv.glow(gm, '#18f0d8', 0.075, 0.95)
    cv.mul(blur(ell(gx + 0.015, gb + 0.002, 0.115, 0.016), 0.008), 0.5)
    cv.over('#c8fff6', gm * 0.45)
    cv.over(ramp((YN - (gb - 0.50)) / 0.47, [(0, '#c8ffe6'), (0.30, '#4af2cc'), (0.70, '#12b4cc'), (1, '#1668c0')]), lm)
    cv.mul(np.clip((XN - gx - 0.02) / 0.12, 0, 1).astype(np.float32) * lm, 0.35)
    N = 13                                                                   # its bubbles rise as a double helix
    for i in range(N):
        t = i / (N - 1.0)
        y, amp, ph = gb - 0.060 - 0.385 * t, 0.044 + 0.034 * t, 2 * math.pi * 1.25 * t + 0.5
        xa, xb = gx + amp * math.sin(ph), gx - amp * math.sin(ph)
        if i % 2 == 0:
            cv.add('#ffffff', line([(xa, y), (xb, y)], 0.008) * 0.45)
        for x, z in ((xa, math.cos(ph)), (xb, -math.cos(ph))):
            cv.over('#ffffff', ell(x, y, 0.0125 + 0.0035 * z) * (0.80 + 0.20 * z))
    cv.add('#ffffff', edge(gm, 0.006) * 0.60)
    cv.add('#ffffff', blur(KP.tube([(gx - 0.108, gb - 0.42), (gx - 0.092, gb - 0.29), (gx - 0.062, gb - 0.16)], (0.018, 0.022, 0.010)), 0.004) * 0.85)
    foam = union(rrect(gx - 0.136, gb - 0.565, gx + 0.136, gb - 0.462, 0.030), *[ell(gx + u, gb + v, r, r * 0.86) for u, v, r in ((-0.098, -0.575, 0.056), (-0.035, -0.605, 0.066), (0.040, -0.598, 0.062), (0.100, -0.570, 0.054), (-0.140, -0.525, 0.030), (0.140, -0.520, 0.030))],
                 KP.tube([(gx - 0.140, gb - 0.52), (gx - 0.146, gb - 0.440), (gx - 0.140, gb - 0.375)], (0.040, 0.036, 0.042)))
    S(cv, foam, vgrad('#ffffff', '#cfeee8', gb - 0.66, gb - 0.44), bv=0.030, gl=0.3, sh=0.25, ol=0.45)
    # --- hops on the bar
    for x, y, s_ in ((0.120, 0.868, 0.052), (0.205, 0.880, 0.046)):
        for k in range(4):
            v = y - s_ * 0.95 + k * s_ * 0.44
            for u in ((0,) if k == 0 else (-0.42, 0.42)):
                S(cv, ell(x + u * s_, v, s_ * 0.48, s_ * 0.42), mix('#b8e04a', '#5a9a2a', k / 4.0), bv=0.010, gl=0.2, sh=0.1, ol=0.45, ow=0.006)
    return fin(cv, 'steel')


def _talker(cv, cx, cy, s, d, col, hairc, coat, kind):
    """head and shoulders in profile, all in one colour, talking; the origin is the middle of the skull, d = where the face looks"""
    q = lambda u, v: (cx + d * u * s, cy + v * s)
    M = lambda pts: KP.curve_m([q(*p) for p in pts])
    T = lambda pts, w: KP.tube([q(*p) for p in pts], [k * s for k in w])
    dk, lt = darken(col, 0.45), lighten(col, 0.30)
    S(cv, M([(-1.0, 1.7), (-0.95, 1.00), (-0.62, 0.80), (-0.32, 0.68), (0.12, 0.68), (0.30, 0.80), (0.46, 1.00), (0.50, 1.7)]), coat, bv=0.040, gl=0.2, sh=0.4)
    S(cv, T([(-0.12, 0.28), (-0.10, 0.55), (-0.10, 0.80)], (0.42, 0.40, 0.44)), darken(col, 0.18), bv=0.040, gl=0.2, sh=0.1)
    S(cv, T([(-0.42, 0.74), (-0.10, 0.82), (0.22, 0.72)], (0.10, 0.12, 0.10)), lighten(coat, 0.40), bv=0.014, gl=0.4, sh=0.2)
    if kind == 'bun':
        S(cv, ell(*q(-0.46, -0.36), 0.185 * s), hairc, bv=0.03, gl=0.4, sh=0.2)
    head = M([(0.05, -0.52), (0.26, -0.46), (0.375, -0.32), (0.405, -0.18), (0.378, -0.095), (0.425, -0.010), (0.505, 0.090), (0.480, 0.130), (0.400, 0.140), (0.445, 0.175), (0.440, 0.205), (0.360, 0.238),
              (0.420, 0.292), (0.408, 0.326), (0.380, 0.342), (0.402, 0.388), (0.370, 0.450), (0.285, 0.470), (0.140, 0.425), (0.00, 0.365), (-0.22, 0.360), (-0.36, 0.24), (-0.44, 0.04), (-0.45, -0.16), (-0.37, -0.37), (-0.17, -0.49)])
    S(cv, head, vgrad(lt, darken(col, 0.10), cy - 0.45 * s, cy + 0.45 * s), bv=0.050, gl=0.45, sh=0.35, ol=0.65)
    cv.over(lighten(col, 0.45), blur(ell(*q(0.215, 0.115), 0.105 * s, 0.085 * s), 0.035 * s) * 0.55)
    if kind != 'bun':                                                        # a short beard along the jaw
        S(cv, M([(-0.02, 0.10), (0.08, 0.22), (0.22, 0.330), (0.36, 0.350), (0.425, 0.405), (0.385, 0.490), (0.27, 0.518), (0.10, 0.465), (-0.06, 0.365), (-0.10, 0.20)]), hairc, bv=0.020, gl=0.25, sh=0.1, ol=0.45)
        hair_ = [(0.350, -0.375), (0.23, -0.500), (0.02, -0.565), (-0.20, -0.535), (-0.40, -0.40), (-0.49, -0.16), (-0.475, 0.07), (-0.38, 0.26), (-0.24, 0.30), (-0.20, 0.10), (-0.09, -0.02), (-0.02, 0.12), (0.03, 0.02), (0.06, -0.16), (0.16, -0.28)]
    else:
        hair_ = [(0.375, -0.340), (0.28, -0.480), (0.04, -0.570), (-0.20, -0.545), (-0.41, -0.41), (-0.50, -0.16), (-0.46, 0.09), (-0.34, 0.30), (-0.20, 0.20), (-0.16, 0.02), (-0.02, -0.11), (0.10, -0.15), (0.20, -0.27)]
    S(cv, M(hair_), hairc, bv=0.030, gl=0.45, sh=0.15, ol=0.5)
    S(cv, M([(-0.13, -0.05), (-0.06, -0.09), (0.00, -0.03), (-0.02, 0.07), (-0.07, 0.15), (-0.12, 0.08)]), lighten(col, 0.12), bv=0.012, gl=0.3, sh=0.15, ol=0.5, ow=0.007)
    if kind == 'bun':
        S(cv, ell(*q(-0.070, 0.185), 0.036 * s), '#ffd25a', bv=0.008, gl=0.9, sh=0.2, ow=0.006)
    cv.over('#fffaf0', M([(0.175, -0.040), (0.262, -0.125), (0.362, -0.072), (0.354, -0.020), (0.262, 0.012)]))     # a friendly eye
    cv.over('#1a1010', ell(*q(0.305, -0.052), 0.043 * s, 0.058 * s))
    cv.over('#ffffff', ell(*q(0.292, -0.074), 0.016 * s))
    cv.over(dk, T([(0.160, -0.050), (0.262, -0.136), (0.374, -0.078)], (0.014, 0.030, 0.018)))
    cv.over(darken(hairc, 0.1), T([(0.150, -0.215), (0.265, -0.285), (0.385, -0.250)], (0.022, 0.044, 0.026)))
    cv.over(darken(col, 0.78), M([(0.225, 0.190), (0.340, 0.214), (0.450, 0.200), (0.425, 0.268), (0.330, 0.288), (0.250, 0.240)]))        # and a mouth that speaks
    cv.over('#fff8f0', M([(0.290, 0.206), (0.360, 0.216), (0.436, 0.206), (0.420, 0.228), (0.330, 0.232)]))
    cv.over(dk, ell(*q(0.415, 0.112), 0.026 * s, 0.014 * s) * 0.8)


@reg
def universal_translation_exchange():
    """what one says in dots the other hears in wedges"""
    cv = Canvas(7128)
    cv.fill(rgrad(0.5, 0.42, 0.72, '#38a8a8', '#04181f', 0.85))
    s, yc = 0.425, 0.605
    _talker(cv, 0.182, yc, s, 1, '#ee4c30', '#7a1810', '#a02a1c', 'bun')
    _talker(cv, 0.818, yc, s, -1, '#3a8cf4', '#143a86', '#1f4fa8', 'beard')
    # --- the common word: one gold ribbon over both of them
    fan = poly([(0.488, 0.300), (0.512, 0.300), (0.600, 0.190), (0.400, 0.190)], soft=1.5)
    cv.glow(fan, '#ffc030', 0.030, 0.9)
    cv.over(vgrad('#ffd84a', '#fffbe0', 0.19, 0.30), fan * 0.95)
    bp = spl([(0.060, 0.235), (0.170, 0.135), (0.340, 0.155), (0.500, 0.185), (0.660, 0.155), (0.830, 0.135), (0.940, 0.235)], 10)
    ban = flat(bp, 0.128, 0.050)
    cv.glow(ban, '#ffb020', 0.040, 0.75)
    S(cv, ban, ramp((YN - 0.07) / 0.22, [(0, '#fff2b0'), (0.45, '#ffcf3c'), (1, '#e8940c')]), bv=0.014, gl=0.7, sh=0.5, ol=0.7)
    for k in (-1, 1):
        cv.over('#b86a08', line([(x, y + k * 0.047) for x, y in bp[3:-3]], 0.009) * ban * 0.65)
    L = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.array(bp), axis=0).T))])
    at = lambda t, p, L_: (float(np.interp(t, L_, [q[0] for q in p])), float(np.interp(t, L_, [q[1] for q in p])))
    wedge = lambda x, y, r: poly([(x - 1.15 * r, y - 0.85 * r), (x + 1.15 * r, y - 0.85 * r), (x, y + 1.15 * r)])
    for i in range(8):
        x, y = at(L[-1] * (0.135 + 0.104 * i), bp, L)
        cv.over('#c0281a' if i % 2 == 0 else '#1c54c0', ell(x, y, 0.0215) if i % 2 == 0 else wedge(x, y, 0.0215))
    # --- the two languages rise to the prism
    for d, c, k in ((1, '#ff5a34', 0), (-1, '#4a9cff', 1)):
        X_ = lambda u: 0.5 + d * (u - 0.5)
        p = spl([(X_(0.388), 0.712), (X_(0.424), 0.690), (X_(0.448), 0.625), (X_(0.428), 0.550), (X_(0.446), 0.475), (X_(0.474), 0.420)], 8)
        m = KP.tube(p, [float(q) for q in np.interp(np.linspace(0, 1, len(p)), (0, 0.25, 0.6, 1.0), (0.020, 0.056, 0.078, 0.052))])
        cv.glow(m, c, 0.022, 0.80)
        S(cv, m, c, bv=0.014, gl=0.6, sh=0.4, ol=0.65)
        L2_ = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.array(p), axis=0).T))])
        for t in np.arange(0.045, L2_[-1] - 0.035, 0.049):
            x, y = at(t, p, L2_)
            cv.over('#fff6dc', wedge(x, y, 0.0175) if k else ell(x, y, 0.0170))
    # --- the prism
    A, B, C_ = (0.500, 0.290), (0.618, 0.478), (0.382, 0.478)
    e = (0.040, -0.026)
    tri = poly([A, B, C_])
    cv.glow(tri, '#e8ffff', 0.040, 0.55)
    cv.over('#a8dcea', poly([A, B, (B[0] + e[0], B[1] + e[1]), (A[0] + e[0], A[1] + e[1])]) * 0.75)
    cv.over(vgrad('#ffffff', '#8fd8e8', 0.30, 0.48), tri * 0.55)
    cv.add('#ffe9a0', blur(poly([(0.500, 0.310), (0.545, 0.420), (0.455, 0.420)]), 0.014) * 0.9)
    cv.add('#ffffff', poly([(0.474, 0.345), (0.490, 0.345), (0.444, 0.462), (0.418, 0.462)]) * 0.45)
    ed = lines([[A, B, C_, A], [A, (A[0] + e[0], A[1] + e[1]), (B[0] + e[0], B[1] + e[1]), B]], 0.0135)
    cv.mul(np.clip(blur(ed, 0.008) - ed, 0, 1), 0.6)
    cv.over('#ffffff', ed)
    cv.add('#ffffff', star(A[0], A[1], 0.075, 4, 0.16, soft=1.2))
    return fin(cv, 'steel')


@reg
def stealth_composite_works():
    """a loom whose cloth has wings"""
    from icons_r16_st import hexgrid
    cv = Canvas(7129)
    K.interior(cv, '#160c2a', '#7a56b8', 0.5, 0.26)
    cv.over(vgrad('#8a70cc', '#ece2ff', 0.52, 0.90), band(0.515, 1.02))
    cv.mul(blur(band(0.492, 0.530), 0.012), 0.45)
    # --- the frame, back beam and warp
    warp = [0.281 + 0.0398 * i for i in range(12)]
    S(cv, rrect(0.190, 0.072, 0.810, 0.138, 0.030), vgrad('#f0e8ff', '#7a6aa8', 0.072, 0.138), bv=0.020, gl=0.5, sh=0.4)
    wm = lines([[(x, 0.130), (x, 0.420)] for x in warp], 0.0155)
    cv.mul(blur(shift(wm, 0.006, 0.010), 0.006), 0.35)
    cv.over(vgrad('#f6f0ff', '#c4a8f4', 0.13, 0.42), wm)
    for y, k in ((0.210, 0), (0.262, 1)):                                    # the two shafts that lift the threads
        S(cv, rrect(0.205, y - 0.013, 0.795, y + 0.013, 0.008), '#a89cd0', bv=0.008, gl=0.5, sh=0.4)
        cv.over('#f6f0ff', union(*[rect(x - 0.008, y - 0.02, x + 0.008, y + 0.02) for x in warp[k::2]]))
    for x in (0.165, 0.835):
        cv.mul(blur(ell(x + 0.012, 0.556, 0.062, 0.014), 0.008), 0.5)
        S(cv, rrect(x - 0.038, 0.045, x + 0.038, 0.560, 0.012), hgrad('#c2b8e4', '#4c4272', x - 0.038, x + 0.038), bv=0.014, gl=0.4, sh=0.45)
        S(cv, ell(x, 0.105, 0.030), '#f0e8ff', bv=0.012, gl=0.7, sh=0.3)
    # --- the flying wing, nose towards us, still in one piece with the cloth
    M_ = lambda p: (1.0 - p[0], p[1])
    nose, tl, el, nl, A_, C_ = (0.500, 0.946), (0.080, 0.728), (0.118, 0.636), (0.262, 0.716), (0.350, 0.756), (0.500, 0.818)
    tr, er, nr, B_ = M_(tl), M_(el), M_(nl), M_(A_)
    wing = poly([tl, el, nl, (0.262, 0.60), (0.738, 0.60), nr, er, tr, nose])
    cv.mul(blur(shift(wing, 0.006, 0.040), 0.016), 0.70)
    S(cv, wing, '#120d20', bv=0.010, gl=0.2, sh=0, ol=0.9)
    for p, c0, c1 in (([tl, el, nl, A_], '#3a3262', '#221b3c'), ([tr, er, nr, B_], '#241d3e', '#141024'), ([tl, A_, nose], '#3e4a7c', '#1f2446'), ([tr, B_, nose], '#0e0a1a', '#050409'), ([A_, C_, nose], '#5a70ac', '#2a3462'), ([B_, C_, nose], '#1e1834', '#0d0a18')):
        ys = [q[1] for q in p]
        D(cv, poly(p), vgrad(c0, c1, min(ys), max(ys)), bv=0.005, gl=0.25, ol=0.5)
    cl = poly([(0.262, 0.420), (0.738, 0.420), nr, B_, C_, A_, nl])
    S(cv, cl, ramp((YN - 0.42) / 0.42, [(0, '#3a2e5e'), (0.35, '#150f26'), (0.66, '#2a2246'), (1, '#110c1e')]), bv=0.008, gl=0.3, sh=0.25, ol=0.7)
    hx, _, cid = hexgrid(0.0415, 0.0068, 0.0, 0.5, 0.50)
    cv.over('#b49cff', hx * cl * 0.85)
    cv.add('#7ab8ff', (np.mod(cid, 5) == 0).astype(np.float32) * (1 - hx) * cl * 0.20)
    cv.add('#cfe8ff', blur(poly([(0.330, 0.420), (0.420, 0.420), (0.372, 0.700), (0.282, 0.700)]), 0.010) * cl * 0.38)           # one cold sheen across the cloth
    cv.mul(blur(poly([(0.500, 0.60), (0.738, 0.60), nr, B_, C_]), 0.010) * cl, 0.40)
    lead = line([tl, nose], 0.0170)                                          # the cold light on the leading edge
    cv.glow(lead, '#8ad0ff', 0.014, 0.6)
    cv.over('#f4fcff', lead)
    cv.over('#9a8ccc', union(line([nose, tr], 0.0095), line([el, nl], 0.0085), line([nr, er], 0.0085)) * 0.9)
    for g in (0, 1):                                                         # the edge where the cloth has become a wing
        q = [nl, A_, C_]
        cv.over(('#b8d4ff', '#7a6cb4')[g], line([M_(p) for p in q] if g else q, 0.0105))
    can = KP.curve_m([(0.500, 0.706), (0.452, 0.776), (0.464, 0.852), (0.500, 0.900), (0.536, 0.852), (0.548, 0.776)])
    cv.glow(can, '#38d8ff', 0.026, 0.9)
    D(cv, can, vgrad('#7af0ff', '#1498d8', 0.70, 0.88), bv=0.014, gl=0.95, ol=0.7)
    cv.over('#0c2a4a', union(line([(0.450, 0.786), (0.550, 0.786)], 0.010), line([(0.455, 0.844), (0.545, 0.844)], 0.010)) * can * 0.8)
    # --- the reed and the shuttle
    S(cv, rrect(0.200, 0.386, 0.800, 0.434, 0.012), vgrad('#f0e8ff', '#8475b4', 0.386, 0.434), bv=0.012, gl=0.5, sh=0.45)
    th = line([(0.262, 0.334), (0.540, 0.334)], 0.0135)
    cv.glow(th, '#38e0ff', 0.018, 0.9)
    cv.over('#c8f8ff', th)
    S(cv, KP.curve_m([(0.490, 0.334), (0.545, 0.296), (0.665, 0.296), (0.725, 0.334), (0.665, 0.368), (0.545, 0.368)]), '#38d0f4', bv=0.018, gl=0.9, sh=0.5, ol=0.65)
    return fin(cv, 'steel')


def _bolt(rng, p, q, n=6, jit=0.022):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        k = jit * math.sin(math.pi * t) ** 0.5
        out.append((p[0] + (q[0] - p[0]) * t + float(rng.uniform(-k, k)), p[1] + (q[1] - p[1]) * t + float(rng.uniform(-k, k))))
    return out


@reg
def piezoelectric_lattice_plant():
    """every step pays"""
    cv = Canvas(7130)
    cv.fill(vgrad('#0a0e2c', '#3a2a5c', 0.0, 0.55))
    for x, y, r, c in ((0.10, 0.12, 0.050, '#ffb040'), (0.20, 0.30, 0.036, '#ff8a3a'), (0.88, 0.14, 0.060, '#ffb040'), (0.80, 0.30, 0.034, '#4ad8ff'), (0.94, 0.36, 0.044, '#ff9a3a'), (0.07, 0.42, 0.040, '#4ad8ff'), (0.72, 0.16, 0.030, '#ffd070'), (0.19, 0.44, 0.024, '#ffd070'), (0.86, 0.45, 0.026, '#ffd070')):
        m = ell(x, y, r, soft=2.0)                                           # the lamps of the street, out of focus
        cv.add(c, m * 0.42)
        cv.add(c, ring(x, y, r * 0.93, r * 0.93, 0.008, soft=1.5) * 0.35)
    # --- under the pavement
    cv.over(vgrad('#0c1c38', '#040814', 0.56, 1.0), band(0.56, 1.02))
    hot = (0.560, 0.610)
    cv.add('#ffb020', np.clip(1 - np.hypot((XN - hot[0]) * 0.8, YN - hot[1]) / 0.34, 0, 1).astype(np.float32) ** 1.6 * band(0.56, 1.02) * 0.55)
    nd = {}
    for j in range(3):
        for i in range(-1, 7):
            x = 0.032 + 0.176 * i + (j % 2) * 0.088
            nd[(i, j)] = (x, 0.694 + 0.120 * j + 0.034 * math.exp(-((x - hot[0]) / 0.20) ** 2) * (1 - j / 3.0))
    ls = []
    for (i, j), p in nd.items():
        for k in ((i + 1, j), (i, j + 1), (i - 1 if j % 2 == 0 else i + 1, j + 1)):
            if k in nd:
                ls.append([p, nd[k]])
    lm = lines(ls, 0.0125)
    cv.glow(lm, '#1f8ad8', 0.012, 0.5)
    cv.over('#4aa8e0', lm)
    for (i, j), (x, y) in nd.items():
        k = math.exp(-(math.hypot((x - hot[0]) * 0.8, y - hot[1] - 0.03) / 0.13) ** 2)
        c = mix('#38c8ff', '#ffe27a', min(1.0, 1.4 * k))
        w, h = 0.047, 0.062
        m = poly([(x, y - h), (x + w, y), (x, y + h), (x - w, y)])
        cv.glow(m, c, 0.018, 0.45 + 0.5 * k)
        D(cv, m, c, bv=0.006, gl=0.4, ol=0.6)
        cv.over(lighten(c, 0.75), poly([(x, y - h), (x, y), (x - w, y)]) * 0.90)
        cv.over(darken(c, 0.40), poly([(x + w, y), (x, y + h), (x, y)]) * 0.80)
    # --- the pavement and the glass tile in it
    S(cv, union(rect(-0.1, 0.548, 0.090, 0.622), rect(0.945, 0.548, 1.1, 0.622)), '#5c5878', bv=0.010, gl=0.2, sh=0.3)
    S(cv, poly([(-0.1, 0.480), (0.175, 0.480), (0.090, 0.552), (-0.1, 0.552)]), '#8a84a8', bv=0.006, gl=0.2, sh=0.1)
    S(cv, poly([(0.880, 0.480), (1.1, 0.480), (1.1, 0.552), (0.945, 0.552)]), '#7c7698', bv=0.006, gl=0.2, sh=0.1)
    topf = poly([(0.185, 0.485), (0.870, 0.485), (0.938, 0.560), (0.098, 0.560)])
    front = rrect(0.098, 0.556, 0.938, 0.622, 0.008)
    cv.glow(union(topf, front), '#28d8ff', 0.035, 0.7)
    cv.over(vgrad('#4ad0f0', '#c0f6ff', 0.485, 0.56), topf * 0.92)
    cv.over(ramp((YN - 0.556) / 0.066, [(0, '#e8fdff'), (0.25, '#58d8f8'), (1, '#1478b8')]), front * 0.90)
    cv.over('#ffffff', line([(0.100, 0.559), (0.936, 0.559)], 0.012))
    cv.add('#ffd850', blur(ell(hot[0], 0.540, 0.300, 0.034), 0.014) * union(topf, front) * 0.95)
    # --- the boot
    cv.mul(blur(ell(0.575, 0.540, 0.290, 0.018), 0.008) * topf, 0.62)
    lea = vgrad('#e08a44', '#8a441c', 0.10, 0.49)
    boot = KP.curve_m([(0.345, -0.06), (0.352, 0.10), (0.342, 0.230), (0.306, 0.330), (0.292, 0.420), (0.306, 0.488), (0.55, 0.492), (0.800, 0.492), (0.848, 0.462), (0.842, 0.400), (0.780, 0.348), (0.690, 0.312), (0.628, 0.250), (0.605, 0.170), (0.602, 0.08), (0.604, -0.06)])
    S(cv, boot, lea, bv=0.050, gl=0.45, sh=0.5, ol=0.65)
    S(cv, union(rrect(0.284, 0.470, 0.440, 0.545, 0.010), rrect(0.420, 0.470, 0.860, 0.512, 0.010), rrect(0.545, 0.470, 0.862, 0.540, 0.012)), '#2a2430', bv=0.010, gl=0.3, sh=0.3, ol=0.6)
    cv.over('#0c0a12', union(*[rect(x, 0.522, x + 0.016, 0.546) for x in (0.325, 0.365, 0.405, 0.590, 0.635, 0.680, 0.725, 0.770, 0.815)]))
    cv.over('#f4d8a0', KP.tube([(0.300, 0.462), (0.55, 0.464), (0.845, 0.458)], (0.012, 0.012, 0.012)) * 0.9)
    toe = KP.curve_m([(0.722, 0.330), (0.700, 0.400), (0.712, 0.470), (0.83, 0.475), (0.862, 0.440), (0.842, 0.385), (0.780, 0.342)]) * boot
    D(cv, toe, vgrad('#b8622a', '#6e3414', 0.33, 0.48), bv=0.020, gl=0.6, ol=0.45)
    D(cv, KP.curve_m([(0.296, 0.345), (0.375, 0.350), (0.415, 0.420), (0.400, 0.480), (0.298, 0.480)]) * boot, vgrad('#b8622a', '#6e3414', 0.33, 0.48), bv=0.014, gl=0.4, ol=0.4)
    D(cv, KP.curve_m([(0.560, 0.150), (0.650, 0.170), (0.672, 0.262), (0.735, 0.318), (0.690, 0.352), (0.610, 0.312), (0.555, 0.230)]) * boot, '#5a2a12', bv=0.010, gl=0.2, ol=0.4)
    for k in range(4):                                                       # laces
        t = k / 3.0
        x, y = 0.562 + 0.100 * t ** 1.3, 0.185 + 0.128 * t
        l = lines([[(x - 0.012, y + 0.020), (x + 0.066, y - 0.010 + 0.012 * k)]], 0.0165)
        cv.mul(blur(shift(l, 0.002, 0.008), 0.004) * boot, 0.6)
        cv.over('#ffe9b0', l * boot)
        S(cv, ell(x - 0.016, y + 0.022, 0.0125), '#f0c860', bv=0.006, gl=0.8, sh=0.15, ow=0.006)
    jean = KP.curve_m([(0.300, -0.08), (0.288, 0.05), (0.282, 0.130), (0.380, 0.158), (0.520, 0.164), (0.652, 0.136), (0.640, 0.04), (0.640, -0.08)])
    S(cv, jean, vgrad('#3f6cc0', '#294a8c', 0.0, 0.16), bv=0.030, gl=0.15, sh=0.5)
    cv.over('#ffd890', KP.tube([(0.288, 0.108), (0.390, 0.134), (0.520, 0.139), (0.648, 0.112)], (0.007, 0.009, 0.009, 0.007)) * jean * 0.8)
    # --- the sparks
    r2 = cv.rng
    for q in ((0.205, 0.720), (0.330, 0.860), (0.480, 0.910), (0.640, 0.900), (0.785, 0.845), (0.905, 0.715), (0.560, 0.780)):
        p = _bolt(r2, (hot[0] + 0.25 * (q[0] - hot[0]), 0.612), q)
        m = KP.tube(p, [0.027 - 0.0019 * i for i in range(len(p))])
        cv.glow(m, '#ffae18', 0.026, 1.0)
        cv.over('#ffe34a', m)
        cv.over('#fffde8', line(p[:-1], 0.0085))
    for x, y, s_ in ((0.215, 0.450, 0.040), (0.905, 0.430, 0.045), (0.165, 0.515, 0.028)):
        cv.add('#ffe27a', star(x, y, s_, 4, 0.20, soft=1.0))
        cv.glow(ell(x, y, 0.010), '#ffc030', 0.018, 1.0)
    return fin(cv, 'steel')


def _back(cv, x, base, s, coat, skin, hairc, kind='hair', arms=None, rimc=None, sh=0.25):
    """a person seen from behind, s = height; arms = point lists in units of s from (x, base), None = hanging at the sides"""
    P = lambda u, v: (x + u * s, base + v * s)
    hr = 0.094 * s
    hx, hy = P(0.0, -0.895)
    S(cv, union(*[KP.tube([P(g * 0.050, -0.30), P(g * 0.056, -0.03)], (0.092 * s, 0.066 * s)) for g in (-1, 1)]), darken(coat, 0.45), bv=0.03 * s, gl=0.1, sh=sh, ow=0.007)
    S(cv, union(*[ell(*P(g * 0.060, -0.014), 0.050 * s, 0.026 * s) for g in (-1, 1)]), '#100e18', bv=0.014 * s, gl=0.3, sh=0, ow=0.007)
    allm = Z()
    for a in (arms or [[(-0.135, -0.735), (-0.188, -0.56), (-0.168, -0.40)], [(0.135, -0.735), (0.188, -0.56), (0.168, -0.40)]]):
        pts = [P(*q) for q in a]
        S(cv, ell(pts[-1][0], pts[-1][1], 0.034 * s), skin, bv=0.014 * s, gl=0.1, sh=0, ow=0.006)
        t = KP.tube(pts, (0.094 * s, 0.084 * s, 0.068 * s))
        S(cv, t, darken(coat, 0.08), bv=0.03 * s, gl=0.15, sh=sh * 0.5, ow=0.007)
        allm = union(allm, t)
    m = KP.curve_m([P(u, v) for u, v in ((0, -0.815), (-0.07, -0.80), (-0.150, -0.755), (-0.160, -0.66), (-0.130, -0.52), (-0.140, -0.38), (-0.172, -0.17), (0, -0.145), (0.172, -0.17), (0.140, -0.38), (0.130, -0.52), (0.160, -0.66),
                                           (0.150, -0.755), (0.07, -0.80))])
    S(cv, m, coat, bv=0.045 * s, gl=0.18, sh=sh * 0.4, ow=0.007)
    KP.folds(cv, m, [[P(0, -0.78), P(0.004, -0.5), P(0, -0.16)]], 0.022 * s, 0.30)
    KP.bust(cv, x, P(0, -0.80)[1], 0.30 * s, 0.13 * s, hx, hy, hr, coat, skin, hairc, kind, None, None, None, False, 0.0, 0.5, 1, 0, body=False)
    if rimc:
        allm = union(allm, m, ell(hx, hy, hr * 1.05, hr * 1.14))
        cv.add(rimc, np.clip(allm - shift(allm, -0.008, 0.007), 0, 1) * 0.70)


def _case(cv, x, base, w, h, col):
    """a travelling case, standing"""
    S(cv, arc(x, base - h, w * 0.22, h * 0.26, 180, 360, 0.016), '#1a1622', bv=0.005, gl=0.3, sh=0.1)
    m = rrect(x - w / 2, base - h, x + w / 2, base, 0.016)
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), base - h, base), bv=0.016, gl=0.4, sh=0.4)
    cv.over(darken(col, 0.55), union(*[rect(x + g * w * 0.27 - 0.009, base - h, x + g * w * 0.27 + 0.009, base) for g in (-1, 1)]) * m)
    cv.over('#ffe29a', union(*[rect(x + g * w * 0.27 - 0.009, base - h * 0.74, x + g * w * 0.27 + 0.009, base - h * 0.60) for g in (-1, 1)]))
    cv.add('#a8d0ff', np.clip(m - shift(m, -0.007, 0.007), 0, 1) * 0.5)


@reg
def lunar_embarkation_terminal():
    """thirty kilograms apiece, and one child who cannot wait"""
    cv = Canvas(7131)
    hz = 0.675
    cv.fill(ramp(YN, [(0.0, '#0a1550'), (0.35, '#1d49aa'), (0.58, '#5a9ce4'), (0.68, '#c4e2f6')]))
    K.stars(cv, 45, region=lambda x, y: y < 0.42)
    mx, my, mr = 0.675, 0.300, 0.228
    cv.add('#cfe4ff', np.clip(np.exp(-np.clip(np.hypot(XN - mx, YN - my) - mr, 0, 9) / 0.085), 0, 1).astype(np.float32) * 0.50)
    K.planet(cv, mx, my, mr, 'moon', light=(-0.35, -0.45), base='#f6f3ea')
    # --- the port outside
    cv.over(vgrad('#3a5a9c', '#22356e', hz, 0.77), band(hz, 0.80))
    for x in (0.10, 0.36, 0.48, 0.60, 0.72, 0.84):
        dot(cv, x, hz + 0.012, 0.010, '#ffd27a', 1.5)
    fx, fb = 0.232, 0.700
    for g in (-1, 1):
        cv.add('#ffe8b8', blur(poly([(fx + g * 0.150, fb), (fx + g * 0.135, fb), (fx - g * 0.03, 0.30), (fx + g * 0.09, 0.30)]), 0.012) * 0.35)
        S(cv, line([(fx + g * 0.065, 0.600), (fx + g * 0.118, fb)], 0.022), '#8d9cc0', bv=0.007, gl=0.4, sh=0.2)
        S(cv, rrect(fx + g * 0.118 - 0.028, fb - 0.010, fx + g * 0.118 + 0.028, fb + 0.010, 0.006), '#c0cbe4', bv=0.006, gl=0.4, sh=0.2)
        S(cv, poly([(fx + g * 0.075, 0.470), (fx + g * 0.140, 0.590), (fx + g * 0.135, 0.635), (fx + g * 0.070, 0.610)]), '#2f6fe0', bv=0.010, gl=0.5, sh=0.2)
    S(cv, poly([(fx - 0.034, 0.630), (fx + 0.034, 0.630), (fx + 0.050, 0.675), (fx - 0.050, 0.675)]), '#5a688c', bv=0.010, gl=0.5, sh=0.2)
    hull = KP.curve_m([(fx, 0.185), (fx - 0.056, 0.250), (fx - 0.090, 0.370), (fx - 0.094, 0.520), (fx - 0.070, 0.642), (fx + 0.070, 0.642), (fx + 0.094, 0.520), (fx + 0.090, 0.370), (fx + 0.056, 0.250)])
    S(cv, hull, hgrad('#ffffff', '#9db3dc', fx - 0.09, fx + 0.10), bv=0.035, gl=0.6, sh=0.25)
    D(cv, hull * band(-1, 0.272), '#2f6fe0', bv=0.018, gl=0.7, ol=0.4)
    D(cv, hull * band(0.555, 0.588), '#2f6fe0', bv=0.006, gl=0.5, ol=0.3)
    for y in (0.345, 0.420, 0.495):
        for g in (-1, 0, 1):
            m = ell(fx + g * 0.046, y, 0.0150, 0.0185)
            cv.over('#1f3a78', ell(fx + g * 0.046, y, 0.0205, 0.0240))
            cv.over('#ffdc82', m)
            cv.glow(m, '#ffb43a', 0.010, 0.6)
    # --- the window
    S(cv, union(rect(-0.1, -0.1, 1.1, 0.066), rect(-0.1, hz + 0.050, 1.1, hz + 0.098), *[rect(x - 0.015, -0.1, x + 0.015, hz + 0.06) for x in (0.055, 0.412, 0.945)]), '#2c3f80', bv=0.010, gl=0.4, sh=0.35)
    # --- the polished floor
    cv.over(vgrad('#6a98d8', '#141f50', hz + 0.095, 1.0), band(hz + 0.095, 1.02))
    cv.add('#fff8e4', blur(ell(mx, 0.875, 0.185, 0.080), 0.030) * band(hz + 0.095, 1.02) * 0.55)
    cv.add('#ffffff', blur(rect(fx - 0.07, hz + 0.09, fx + 0.07, 0.95), 0.020) * band(hz + 0.095, 1.02) * 0.30)
    # --- the family
    sk = '#a8705a'
    for x, w in ((0.285, 0.13), (0.475, 0.12), (0.835, 0.13), (0.645, 0.08)):
        cv.mul(blur(ell(x + 0.01, 0.948, w, 0.018), 0.010), 0.55)
    _case(cv, 0.268, 0.945, 0.190, 0.165, '#a85a34')
    _back(cv, 0.475, 0.948, 0.600, '#22315f', sk, '#17121c', 'hair', rimc='#a8d0ff')
    _back(cv, 0.835, 0.948, 0.555, '#5a2f66', sk, '#4a2418', 'long', rimc='#a8d0ff')
    _back(cv, 0.648, 0.958, 0.375, '#f0402c', '#d89a78', '#e8b04a', 'hair', arms=[[(-0.120, -0.725), (-0.175, -0.715), (-0.205, -0.680)], [(0.125, -0.735), (0.215, -0.865), (0.205, -1.030)]], rimc='#cfe4ff')
    S(cv, rrect(0.603, 0.700, 0.693, 0.820, 0.022), '#ffc83a', bv=0.018, gl=0.4, sh=0.35)                      # a school bag with everything that matters
    S(cv, rrect(0.616, 0.764, 0.680, 0.808, 0.010), '#f0a020', bv=0.008, gl=0.3, sh=0.2, ow=0.007)
    return fin(cv, 'steel')


def _shard(cv, p0, p1, w, lit, dark, k=0.42, ol=0.5, sh=0.2):
    """a crystal petal or leaf: two facets that meet in a ridge"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    x, y = p0[0] + dx * k, p0[1] + dy * k
    a, b = (x + nx * w / 2, y + ny * w / 2), (x - nx * w / 2, y - ny * w / 2)
    if -0.6 * nx - 0.8 * ny < 0:                                             # a = the side that faces the light
        a, b = b, a
    S(cv, poly([p0, a, p1, b]), dark, bv=0.004, gl=0.15, sh=sh, ol=ol, ow=0.008)
    cv.over(lit, poly([p0, a, p1]))
    cv.add('#ffffff', poly([(x, y), a, p1]) * 0.22)
    cv.over('#ffffff', line([p0, p1], 0.0065) * 0.65)


def _lily(cv, cx, cy, s):
    """a water lily of crystal; s = length of its petals"""
    tip = lambda a, k: (cx + s * k * math.cos(math.radians(a)) * 1.08, cy - s * k * math.sin(math.radians(a)) * 0.96)
    ft = lambda a, k: (cx + 0.10 * s * math.cos(math.radians(a)), cy - 0.05 * s * k)
    cv.glow(ell(cx, cy - 0.3 * s, 0.75 * s, 0.6 * s), '#9ad0ff', 0.25 * s, 0.5)
    for a, k in ((8, 0.98), (172, 0.98), (90, 1.02), (62, 1.02), (118, 1.02), (34, 1.02), (146, 1.02)):
        _shard(cv, ft(a, 1), tip(a, k), 0.40 * s, '#cfe2ff', '#6480d8')
    for a, k in ((22, 0.74), (158, 0.74), (76, 0.80), (104, 0.80), (49, 0.80), (131, 0.80)):
        _shard(cv, ft(a, 1), tip(a, k), 0.34 * s, '#f4faff', '#8aa8f0')
    h = ell(cx, cy - 0.16 * s, 0.17 * s, 0.13 * s)
    cv.glow(h, '#ffd86a', 0.10 * s, 1.0)
    cv.over('#ffe9a0', h)
    for a in (50, 70, 90, 110, 130):
        p = tip(a, 0.40)
        cv.over('#fff2c0', line([(cx, cy - 0.12 * s), p], max(0.008, 0.035 * s)))
        cv.over('#ffc83a', ell(p[0], p[1], max(0.007, 0.042 * s)))
    for a, k in ((-4, 0.66), (184, 0.66), (-36, 0.46), (216, 0.46), (-90, 0.30)):
        q = math.radians(a)
        _shard(cv, (cx, cy - 0.06 * s), (cx + s * k * math.cos(q) * 1.1, cy - s * k * math.sin(q) * 0.62), 0.38 * s, '#e4f0ff', '#7a8fe4', k=0.46)


@reg
def silicon_garden():
    """nothing here is related to its visitors"""
    from kit_scenery import free_sky, free_water
    cv = Canvas(7132)
    free_sky(cv, '#35247c', '#e2a8e4', cl='#f6dcff', horizon=0.52, clouds=0.40)
    K.hills(cv, 0.505, '#8a74c4', amp=0.05)
    free_water(cv, 0.520, '#c4a4f0', '#2a2274', glint='#ffffff', waves=0.30)
    cv.add('#e8d4ff', blur(rect(0.68, 0.53, 0.84, 0.72), 0.030) * 0.30)
    # --- the glass tree
    br = [([(0.770, 0.610), (0.758, 0.480), (0.770, 0.350)], (0.072, 0.046, 0.034)), ([(0.764, 0.440), (0.690, 0.345), (0.625, 0.300)], (0.036, 0.026, 0.016)), ([(0.768, 0.390), (0.735, 0.260), (0.708, 0.170)], (0.034, 0.024, 0.015)),
          ([(0.770, 0.370), (0.805, 0.250), (0.820, 0.135)], (0.034, 0.024, 0.015)), ([(0.764, 0.430), (0.850, 0.335), (0.895, 0.245)], (0.036, 0.026, 0.016)), ([(0.760, 0.490), (0.860, 0.430), (0.915, 0.385)], (0.032, 0.022, 0.015)),
          ([(0.760, 0.500), (0.670, 0.445), (0.600, 0.425)], (0.032, 0.022, 0.015))]
    S(cv, KP.curve_m([(0.645, 0.612), (0.700, 0.590), (0.770, 0.582), (0.840, 0.590), (0.900, 0.612), (0.770, 0.632)]), '#d8d0ff', bv=0.012, gl=0.5, sh=0.3)
    for p, w in br:
        m = KP.tube(p, w)
        cv.glow(m, '#a8d8ff', 0.014, 0.5)
        S(cv, m, '#d4e8ff', bv=0.012, gl=0.9, sh=0.2, ol=0.6)
    r2 = cv.rng
    ends = [(0.625, 0.300), (0.670, 0.330), (0.708, 0.170), (0.728, 0.235), (0.820, 0.135), (0.808, 0.215), (0.895, 0.245), (0.862, 0.310), (0.915, 0.385), (0.600, 0.425), (0.655, 0.440), (0.765, 0.290)]
    for i, (x, y) in enumerate(ends):
        a0 = r2.uniform(0, 72)
        for j in range(5):
            a = math.radians(a0 + 72 * j)
            L = 0.052 + 0.020 * r2.random()
            _shard(cv, (x, y), (x + L * math.cos(a), y + L * math.sin(a)), 0.036, ('#ffffff', '#e8f4ff', '#f4e8ff')[(i + j) % 3], ('#8ab4f4', '#a896ec')[(i + j) % 2], ol=0.35, sh=0.08)
    for x, y, s_ in ((0.640, 0.240, 0.040), (0.860, 0.180, 0.045), (0.930, 0.320, 0.032), (0.745, 0.120, 0.032)):
        cv.add('#ffffff', star(x, y, s_, 4, 0.18, soft=1.0))
    # --- mist on the water
    n = noise(cv.rng, 5, 3)
    mist = np.clip(1 - np.abs(YN - 0.600 - 0.03 * np.sin(XN * 7)) / 0.065, 0, 1).astype(np.float32)
    cv.over('#fbf0ff', blur(mist, 0.012) * np.clip(n * 1.7 - 0.35, 0, 1) * 0.75)
    # --- pads and lilies
    for x, y, a, b in ((0.150, 0.655, 0.105, 0.030), (0.835, 0.800, 0.140, 0.044), (0.385, 0.860, 0.270, 0.080), (0.105, 0.905, 0.110, 0.034)):
        cv.mul(blur(ell(x + 0.006, y + 0.020, a, b), 0.010), 0.40)
        S(cv, ell(x, y, a, b), hgrad('#b4e4f4', '#4a78c4', x - a, x + a), bv=0.010, gl=0.7, sh=0, ol=0.5)
        for k in range(5):
            q = math.radians(200 + 36 * k + 9)
            cv.add('#ffffff', line([(x, y), (x + 0.9 * a * math.cos(q), y - 0.9 * b * math.sin(q))], 0.007) * 0.35)
    _lily(cv, 0.150, 0.645, 0.110)
    _lily(cv, 0.835, 0.790, 0.150)
    _lily(cv, 0.385, 0.830, 0.330)
    return fin(cv, 'steel')


def _tongue(x, base, w, h, l):
    """one tongue of fire; l = how far its tip leans"""
    return KP.curve_m([(x - 0.50 * w, base), (x - 0.62 * w, base - 0.24 * h), (x - 0.36 * w + 0.22 * l * h, base - 0.60 * h), (x + l * h - 0.03 * w, base - h), (x + l * h + 0.03 * w, base - h), (x + 0.26 * w + 0.36 * l * h, base - 0.58 * h),
                       (x + 0.60 * w, base - 0.26 * h), (x + 0.50 * w, base)], 5)


def _flake(x, y, r, a0=0.0):
    out = []
    for k in range(3):
        q = math.radians(a0 + 60 * k)
        c, s = math.cos(q), math.sin(q)
        out.append([(x - r * c, y - r * s), (x + r * c, y + r * s)])
    return out


@reg
def cryosuppression_grid():
    """the fire was stopped in the middle of a word"""
    cv = Canvas(7133)
    cv.fill(ramp(YN, [(0.0, '#060a2a'), (0.6, '#2c2768'), (0.95, '#6a4478')]))
    K.stars(cv, 60, region=lambda x, y: x < 0.55 and y < 0.62)
    for x0, x1, t in ((-0.02, 0.09, 0.62), (0.08, 0.17, 0.70), (0.30, 0.40, 0.66), (0.39, 0.52, 0.60)):
        S(cv, rect(x0, t, x1, 1.0), '#151a40', bv=0.004, gl=0, sh=0, ol=0.3)
        for y in np.arange(t + 0.03, 0.86, 0.045):
            for x in np.arange(x0 + 0.018, x1 - 0.018, 0.030):
                if cv.rng.random() < 0.5:
                    cv.over('#ffd07a', rect(x, y, x + 0.013, y + 0.018) * 0.8)
    # --- the house that burns
    bx = 0.505
    S(cv, rect(bx, 0.115, 1.1, 1.05), hgrad('#a8606a', '#552f4c', bx, 1.0), bv=0.010, gl=0.1, sh=0.5)
    for j, y in enumerate(np.arange(0.160, 1.0, 0.052)):
        cv.mul(rect(bx, y, 1.1, y + 0.006), 0.22)
        cv.mul(union(*[rect(x, y, x + 0.006, y + 0.052) for x in np.arange(bx + 0.045 + 0.045 * (j % 2), 1.05, 0.090)]), 0.16)
    S(cv, rect(bx - 0.028, 0.080, 1.1, 0.128), '#c88a88', bv=0.010, gl=0.2, sh=0.4)
    x0, x1, y0, y1 = 0.590, 0.900, 0.325, 0.590
    S(cv, rrect(x0 - 0.030, y0 - 0.030, x1 + 0.030, y1 + 0.030, 0.008), '#f0d0b8', bv=0.010, gl=0.2, sh=0.35)
    win = rect(x0, y0, x1, y1)
    cv.over(vgrad('#c83a0c', '#ffb83a', y0, y1), win)
    for a, b, c in ((0.560, 0.690, '#26305e'), (0.770, 0.900, '#ffd27a')):       # the neighbours below have not noticed
        S(cv, rrect(a - 0.018, 0.732, b + 0.018, 0.932, 0.006), '#e0bca8', bv=0.008, gl=0.2, sh=0.3)
        cv.over(vgrad(lighten(c, 0.15), c, 0.75, 0.92), rect(a, 0.750, b, 0.914))
        cv.over('#6a4a58', union(rect((a + b) / 2 - 0.006, 0.75, (a + b) / 2 + 0.006, 0.914), rect(a, 0.826, b, 0.838)))
    # --- fire on the right, ice on the left
    tg = [(0.612, 0.140, 0.340, -0.02), (0.676, 0.160, 0.455, 0.02), (0.745, 0.175, 0.520, 0.04), (0.815, 0.165, 0.450, 0.03), (0.876, 0.140, 0.330, 0.06)]
    base = 0.600
    F = union(*[_tongue(x, base, w, h, l) for x, w, h, l in tg])
    wob = 0.738 + 0.014 * np.sin(YN * 52) + 0.009 * np.sin(YN * 111 + 1)
    hot = np.clip((XN - wob) / 0.004 + 0.5, 0, 1).astype(np.float32)
    up = (base - YN) / 0.52
    cv.glow(F * hot, '#ff5a08', 0.070, 1.0)
    cv.over(ramp(up, [(0, '#ffb42a'), (0.45, '#ff6e14'), (1, '#dc2a08')]), F * hot)
    mid = union(*[_tongue(x, base, w * 0.66, h * 0.68, l) for x, w, h, l in tg])
    cv.over(ramp(up, [(0, '#fff2a8'), (0.35, '#ffcf3a'), (0.70, '#ff9a1c')]), blur(mid, 0.004) * hot * F)
    core = union(*[_tongue(x, base, w * 0.36, h * 0.38, l) for x, w, h, l in tg])
    cv.over('#fffbe0', blur(core, 0.005) * hot * F)
    wall_f = blur(rect(0.505, 0.16, 0.700, 0.66), 0.045) * (XN > bx) * (1 - hot)          # frost on the bricks
    cv.over('#d8f4ff', np.clip(wall_f * (0.35 + 0.9 * noise(cv.rng, 16, 3)) - 0.12, 0, 1).astype(np.float32) * (1 - win))
    ice = F * (1 - hot)
    cv.glow(ice, '#4ac0ff', 0.030, 0.6)
    S(cv, ice, ramp(up, [(0, '#2f86e0'), (0.40, '#86d2ff'), (0.90, '#f2fdff')]), bv=0.034, gl=0.95, sh=0.45, ol=0.65)
    for x, w, h, l in tg[:3]:
        cv.add('#ffffff', edge(_tongue(x, base, w * 0.62, h * 0.72, l), 0.005) * ice * 0.55)
        cv.over('#ffffff', KP.tube([(x - 0.30 * w, base - 0.16 * h), (x - 0.30 * w, base - 0.36 * h), (x - 0.14 * w, base - 0.62 * h)], (0.008, 0.017, 0.006)) * ice * 0.85)
    for x, L in ((0.575, 0.085), (0.615, 0.130), (0.655, 0.095), (0.692, 0.140), (0.727, 0.070)):     # icicles under the sill
        S(cv, poly([(x - 0.020, 0.612), (x + 0.020, 0.612), (x + 0.002, 0.612 + L)]), '#d4f2ff', bv=0.008, gl=0.8, sh=0.3, ol=0.5, ow=0.007)
    S(cv, KP.tube([(0.560, 0.612), (0.650, 0.606), (0.738, 0.612)], (0.030, 0.038, 0.028)), '#f2fbff', bv=0.012, gl=0.4, sh=0.2, ol=0.4)
    # --- the cold front
    mz, a0 = (0.278, 0.668), 32.5
    ang = np.degrees(np.arctan2(mz[1] - YN, XN - mz[0]))
    dst = np.hypot(XN - mz[0], YN - mz[1])
    veil = np.clip((15.5 - np.abs(ang - a0)) / 4.0, 0, 1) * np.clip(dst / 0.02, 0, 1) * np.clip((0.560 - dst) / 0.16, 0, 1)
    st = 0.70 + 0.30 * np.sin(ang * 2.1 + 3 * noise(cv.rng, 7, 2))
    cv.over('#a4e2ff', (veil * st).astype(np.float32) * 0.62)
    cv.add('#58b4ff', blur(veil.astype(np.float32), 0.02) * 0.35)
    fl = []
    for t, u, r in ((0.13, 0.1, 0.020), (0.20, -0.5, 0.022), (0.25, 0.55, 0.026), (0.31, -0.05, 0.030), (0.37, 0.70, 0.026), (0.38, -0.65, 0.030)):
        q = math.radians(a0 + 11 * u)
        fl += _flake(mz[0] + t * math.cos(q), mz[1] - t * math.sin(q), r, 90 * u)
    fm = lines(fl, 0.0105)
    cv.glow(fm, '#ffffff', 0.010, 0.5)
    cv.over('#ffffff', fm)
    # --- the emitter on the opposite roof
    S(cv, rect(-0.1, 0.900, 0.445, 1.05), vgrad('#5a6090', '#262a50', 0.90, 1.0), bv=0.010, gl=0.2, sh=0.4)
    S(cv, rect(-0.1, 0.876, 0.460, 0.918), '#9098c4', bv=0.010, gl=0.3, sh=0.3)
    ca, sa = math.cos(math.radians(a0)), math.sin(math.radians(a0))
    P = lambda u, v: (0.185 + u * ca + v * sa, 0.730 - u * sa + v * ca)
    S(cv, poly([(0.110, 0.880), (0.150, 0.745), (0.220, 0.745), (0.260, 0.880)]), '#6a74a8', bv=0.014, gl=0.4, sh=0.4)
    S(cv, ell(0.100, 0.790, 0.066, 0.080), '#38b4f4', bv=0.030, gl=0.9, sh=0.4)
    cv.over('#e8fbff', rect(0.040, 0.784, 0.160, 0.798) * ell(0.100, 0.790, 0.066, 0.080) * 0.8)
    S(cv, KP.tube([P(-0.095, 0), P(0.040, 0)], (0.135, 0.120)), vgrad('#ffffff', '#a8b4d8', 0.64, 0.84), bv=0.040, gl=0.7, sh=0.45)
    S(cv, poly([P(0.030, -0.050), P(0.100, -0.082), P(0.100, 0.082), P(0.030, 0.050)]), '#dfe8fa', bv=0.018, gl=0.7, sh=0.3)
    for u in (-0.055, -0.010):
        cv.over('#38a8f0', KP.tube([P(u, -0.055), P(u, 0.055)], (0.018, 0.018)) * 0.9)
    lip = KP.tube([P(0.104, -0.074), P(0.104, 0.074)], (0.034, 0.034))
    cv.glow(lip, '#58d0ff', 0.030, 1.1)
    S(cv, lip, '#c8f4ff', bv=0.010, gl=0.8, sh=0)
    S(cv, ell(0.185, 0.738, 0.030), '#f4f8ff', bv=0.012, gl=0.8, sh=0.3)
    return fin(cv, 'steel')


@reg
def alchemical_conservatory():
    """a garden that grows what gold cannot buy"""
    from kit_scenery import crown
    from icons_r9_charter import leafm
    cv = Canvas(7134)
    cv.fill(ramp(YN, [(0.0, '#f2ffe4'), (0.45, '#bfeccc'), (0.90, '#5cab84')]))
    r2 = cv.rng
    for x, y, r in ((0.05, 0.62, 0.13), (0.22, 0.70, 0.10), (0.62, 0.66, 0.10), (0.78, 0.60, 0.13), (0.95, 0.64, 0.14)):     # the park outside
        cv.over('#6cba84', blur(ell(x, y, r, r * 0.9), 0.020) * 0.65)
    for a, w in ((0.10, 0.09), (0.62, 0.13), (1.02, 0.06)):                   # light through the panes
        cv.add('#ffffff', blur(poly([(a, -0.05), (a + w, -0.05), (a + w - 0.40, 0.95), (a - 0.40, 0.95)]), 0.012) * 0.28)
    cx, cy, R = 0.5, 0.470, 0.405
    iron = [arc(cx, cy, R * q, R * q, 180, 360, w) for q, w in ((0.46, 0.017), (1.0, 0.028), (1.36, 0.017))]
    iron += [line([(cx + 0.46 * R * math.cos(math.radians(a)), cy + 0.46 * R * math.sin(math.radians(a))), (cx + 1.8 * R * math.cos(math.radians(a)), cy + 1.8 * R * math.sin(math.radians(a)))], 0.015) for a in (205, 237, 270, 303, 335)]
    iron += [rect(-0.1, cy - 0.013, 1.1, cy + 0.013), rect(-0.1, 0.690, 1.1, 0.706)] + [rect(x - w / 2, cy, x + w / 2, 0.92) for x, w in ((cx - R, 0.028), (cx + R, 0.028), (cx - 0.46 * R, 0.016), (cx + 0.46 * R, 0.016))]
    im = union(*iron)
    cv.mul(blur(shift(im, 0.008, 0.012), 0.008), 0.25)
    S(cv, im, '#1c7a54', bv=0.007, gl=0.5, sh=0, ol=0.6)
    # --- floor and ferns
    S(cv, rect(-0.1, 0.895, 1.1, 1.05), vgrad('#c88a5c', '#6e3f2a', 0.89, 1.0), bv=0.008, gl=0.2, sh=0.3)
    for x in np.arange(0.0, 1.05, 0.12):
        cv.mul(poly([(x, 0.895), (x + 0.008, 0.895), (0.5 + (x - 0.5) * 1.25 + 0.010, 1.02), (0.5 + (x - 0.5) * 1.25, 1.02)]), 0.30)
    for bx, sg in ((0.075, 1), (0.945, -1)):
        for i, (a, L) in enumerate(((150, 0.18), (30, 0.18), (122, 0.27), (58, 0.27), (90, 0.31))):
            q = math.radians(a)
            m, l, r = leafm(bx, 0.915, bx + L * math.cos(q), 0.915 - L * math.sin(q), 0.062)
            S(cv, m, '#1f8a4c', bv=0.008, gl=0.3, sh=0.25, ol=0.55, ow=0.008)
            cv.over('#58cc6a', (l if sg > 0 else r) * 0.65)
    # --- the golden tree
    bark = hgrad('#d49a5c', '#5c3620', 0.30, 0.50)
    S(cv, union(KP.tube([(0.370, 0.900), (0.260, 0.925), (0.200, 0.945)], (0.085, 0.060, 0.030)), KP.tube([(0.420, 0.900), (0.500, 0.925), (0.550, 0.940)], (0.085, 0.055, 0.030))), bark, bv=0.018, gl=0.15, sh=0.35)
    for p, w in (([(0.385, 0.500), (0.300, 0.400), (0.220, 0.310)], (0.080, 0.056, 0.034)), ([(0.400, 0.490), (0.500, 0.390), (0.590, 0.300)], (0.080, 0.056, 0.034))):
        S(cv, KP.tube(p, w), bark, bv=0.016, gl=0.15, sh=0.3)
    trunk = KP.tube([(0.395, 0.935), (0.385, 0.800), (0.400, 0.640), (0.388, 0.440)], (0.215, 0.158, 0.140, 0.120))
    S(cv, trunk, bark, bv=0.035, gl=0.2, sh=0.45, ol=0.65)
    KP.folds(cv, trunk, [[(0.350, 0.90), (0.350, 0.76), (0.365, 0.58)], [(0.405, 0.92), (0.395, 0.80), (0.410, 0.68)], [(0.435, 0.86), (0.430, 0.76), (0.440, 0.70)]], 0.018, 0.40)
    cl = [(0.400, 0.150, 0.110, 0.3), (0.260, 0.185, 0.110, 0.3), (0.540, 0.180, 0.110, 0.2), (0.165, 0.290, 0.100, 0.2), (0.640, 0.285, 0.100, 0.1), (0.330, 0.270, 0.125, 0.8), (0.475, 0.265, 0.125, 0.7), (0.215, 0.375, 0.090, 0.4),
          (0.590, 0.375, 0.088, 0.35), (0.400, 0.360, 0.105, 0.9)]
    cm = crown(cv, cl, '#f6b414', 21, 0.30, 0.42, 0.45)
    lum = cv.img.mean(-1)
    cv.over(ramp(lum, [(0.05, '#8a4208'), (0.22, '#c87a0c'), (0.42, '#f4b01c'), (0.62, '#ffd84e'), (0.85, '#fff3b0')]), cm)
    for _ in range(44):                                                      # leaves of beaten gold
        x, y, rr, _z = cl[int(r2.integers(len(cl)))]
        a, d = r2.uniform(0, 6.283), rr * math.sqrt(r2.random())
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        q = r2.uniform(0.3, 2.8)
        m, l, r = leafm(px, py, px + 0.062 * math.cos(q), py + 0.062 * math.sin(q), 0.036)
        cv.mul(blur(shift(m, 0.004, 0.008), 0.004) * (1 - m), 0.35)
        cv.over('#ffe884', l)
        cv.over('#e8960c', r)
    for x, y in ((0.140, 0.560), (0.735, 0.500), (0.560, 0.905), (0.250, 0.880)):                       # and some that fell
        m, l, r = leafm(x, y, x + 0.050, y + 0.030, 0.036)
        S(cv, m, '#e8960c', bv=0.005, gl=0.4, sh=0.25, ow=0.006)
        cv.over('#ffe884', l)
    # --- the tap
    S(cv, KP.tube([(0.455, 0.545), (0.580, 0.552), (0.640, 0.565), (0.655, 0.600)], (0.040, 0.036, 0.034, 0.030)), hgrad('#f4f8fa', '#8c9aa4', 0.45, 0.66), bv=0.012, gl=0.8, sh=0.45)
    S(cv, rrect(0.445, 0.510, 0.478, 0.580, 0.010), '#c8d2d8', bv=0.010, gl=0.7, sh=0.3)
    S(cv, union(rect(0.553, 0.500, 0.569, 0.545), rrect(0.522, 0.482, 0.600, 0.508, 0.010)), '#e8503a', bv=0.008, gl=0.6, sh=0.3)
    # --- the flask
    fx, fy, fr = 0.668, 0.795, 0.128
    lq = '#18f0dc'
    S(cv, rrect(fx - 0.135, 0.918, fx + 0.135, 0.955, 0.010), '#8a5a34', bv=0.010, gl=0.3, sh=0.4)
    glass = union(ell(fx, fy, fr), rrect(fx - 0.040, 0.636, fx + 0.040, 0.72, 0.006))
    cv.glow(glass, lq, 0.075, 1.0)
    cv.over('#e4fff8', glass * 0.55)
    liq = ell(fx, fy, fr - 0.016) * band(0.752, 1.0)
    cv.over(rgrad(fx - 0.015, fy + 0.005, 0.125, '#f2fffb', '#08a4c4', 0.85), liq)
    cv.over('#c8fff6', ell(fx, 0.753, 0.103, 0.017) * 0.95)
    for x, y, r in ((0.625, 0.835, 0.012), (0.700, 0.850, 0.015), (0.675, 0.800, 0.010), (0.722, 0.805, 0.011), (0.648, 0.872, 0.010)):
        cv.add('#ffffff', ring(x, y, r, r, 0.007) * 0.8)
    cv.over('#2a7a78', edge(glass, 0.005) * 0.55)
    cv.over('#ffffff', KP.tube([(fx - 0.098, fy + 0.012), (fx - 0.090, fy - 0.045), (fx - 0.052, fy - 0.092)], (0.012, 0.024, 0.012)) * 0.9)
    cv.over('#ffffff', rect(fx - 0.027, 0.650, fx - 0.017, 0.705) * 0.8)
    S(cv, rrect(fx - 0.052, 0.626, fx + 0.052, 0.648, 0.009), '#d8f6f0', bv=0.008, gl=0.8, sh=0.2, ow=0.007)
    for y, r in ((0.668, 0.0185), (0.722, 0.0150)):                             # luminous sap
        m = union(ell(0.657, y, r), poly([(0.657 - r * 0.92, y - r * 0.3), (0.657, y - r * 2.4), (0.657 + r * 0.92, y - r * 0.3)]))
        cv.glow(m, lq, 0.030, 1.3)
        cv.over('#e0fffa', m)
    cv.glow(ell(0.656, 0.610, 0.013), lq, 0.022, 1.2)
    cv.over('#c0fff4', ell(0.656, 0.612, 0.015, 0.013))
    cv.add(lq, blur(rect(0.430, 0.60, 0.475, 0.90), 0.020) * trunk * 0.45)
    return fin(cv, 'steel')


def hexf(x, y, s):
    """a honeycomb on the coordinate fields x, y with cells of radius s: (0 on a wall .. 1 in the middle of a cell, cell number, centre of the cell)"""
    a, b = math.sqrt(3.0) * s, 3.0 * s
    ax, ay = np.round(x / a) * a, np.round(y / b) * b
    bx, by = np.round(x / a - 0.5) * a + a / 2, np.round(y / b - 0.5) * b + b / 2
    use = (x - ax) ** 2 + (y - ay) ** 2 < (x - bx) ** 2 + (y - by) ** 2
    cx, cy = np.where(use, ax, bx), np.where(use, ay, by)
    px, py = x - cx, y - cy
    nm = np.maximum(np.abs(px), np.maximum(np.abs(px * 0.5 + py * 0.8660254), np.abs(px * 0.5 - py * 0.8660254)))
    return (1 - nm / (0.8660254 * s)).astype(np.float32), (np.round(cx / a * 2) * 7919 + np.round(cy / b * 2)).astype(np.int64), cx, cy


@reg
def municipal_shield_generator():
    """it shows itself only where it is struck"""
    from kit_scenery import free_sky
    cv = Canvas(7135)
    free_sky(cv, '#231c3e', '#f08a4a', cl='#7a6488', horizon=0.80, clouds=0.85, shade='#2c2244')
    cv.over(vgrad('#3a2c40', '#141020', 0.80, 1.0), band(0.800, 1.02))
    cx, cy, rx, ry = 0.475, 0.835, 0.400, 0.620
    dome = union(ell(cx, cy, rx, ry) * band(-1, cy), ell(cx, cy, rx, 0.062))
    cv.glow(dome, '#3a90ff', 0.055, 0.75)
    cv.over(rgrad(cx, cy - 0.1, 0.62, '#2a5ab8', '#123a8c', 1.0), dome * 0.72)
    cv.add('#ffb060', blur(ell(cx, cy - 0.02, rx * 0.8, 0.13), 0.04) * dome * 0.35)
    # --- the town
    r2 = cv.rng
    for x0, x1, t, c in ((0.155, 0.225, 0.690, 0), (0.715, 0.790, 0.700, 0), (0.300, 0.375, 0.520, 0), (0.560, 0.640, 0.505, 0), (0.215, 0.310, 0.610, 1), (0.630, 0.725, 0.600, 1), (0.370, 0.440, 0.590, 1), (0.505, 0.575, 0.580, 1), (0.425, 0.522, 0.440, 2)):
        col = ('#3a4a7c', '#4a5c94', '#5a70b0')[c]
        S(cv, rect(x0, t, x1, cy + 0.02), hgrad(lighten(col, 0.18), darken(col, 0.35), x0, x1), bv=0.006, gl=0.2, sh=0.35, ol=0.6)
        cv.over(lighten(col, 0.45), rect(x0, t, x1, t + 0.011))
        for y in np.arange(t + 0.035, cy - 0.02, 0.046):
            for x in np.arange(x0 + 0.014, x1 - 0.014, 0.027):
                if r2.random() < 0.68:
                    cv.over('#ffd884', rect(x, y, x + 0.0145, y + 0.023))
    S(cv, poly([(0.455, 0.442), (0.492, 0.442), (0.480, 0.335), (0.467, 0.335)]), '#c8d6f4', bv=0.006, gl=0.5, sh=0.2)
    beam(cv, [(0.4735, 0.330), (0.4735, cy - ry + 0.012)], '#48b8ff', 0.015, glow=0.022)
    dot(cv, 0.4735, 0.325, 0.022, '#48c8ff', 1.8)
    # --- the honeycomb
    nx, ny = (XN - cx) / rx, (cy - YN) / ry
    rr = np.sqrt(np.clip(nx * nx + ny * ny, 1e-6, None))
    k = np.arcsin(np.clip(rr, 0, 1)) / rr
    u, v = nx * k, ny * k
    e, cid, hx, hy = hexf(u, v + 0.05, 0.158)
    wl = np.clip((0.17 - e) / 0.10, 0, 1) * dome
    px, py = 0.748, 0.440
    a, b = (px - cx) / rx, (cy - py) / ry
    q = math.asin(min(1.0, math.hypot(a, b))) / math.hypot(a, b)
    d = np.hypot(hx - a * q, hy - 0.05 - b * q)
    dd = np.hypot(u - a * q, v - b * q)
    lit = np.exp(-(d / 0.34) ** 2)
    hs = ((cid * 2654435761) % 997).astype(np.float32) / 997.0
    cv.add('#4a9cff', (dome * (0.03 + 0.16 * hs ** 2)).astype(np.float32))
    cv.over('#8cd0ff', (wl * (0.50 + 0.25 * np.clip(rr, 0, 1) ** 3)).astype(np.float32))
    cv.add('#fff0c0', (dome * lit * (0.30 + 0.55 * hs) * (e > 0.10)).astype(np.float32))
    cv.over('#ffffff', (wl * np.exp(-(dd / 0.55) ** 2)).astype(np.float32) * 0.95)
    for r_, w_, k_ in ((0.42, 0.045, 0.60), (0.68, 0.040, 0.35)):               # the shock runs through the shield
        cv.add('#a8e4ff', (dome * np.exp(-((dd - r_) / w_) ** 2)).astype(np.float32) * k_)
    cv.add('#6ac0ff', (np.clip((rr - 0.86) / 0.14, 0, 1) ** 2 * dome * (YN < cy)).astype(np.float32) * 0.80)
    cv.add('#ffffff', blur(KP.tube([(0.165, 0.60), (0.205, 0.44), (0.300, 0.325)], (0.012, 0.034, 0.014)), 0.006) * 0.55)
    S(cv, sub(ell(cx, cy + 0.012, rx + 0.022, 0.078), ell(cx, cy - 0.006, rx - 0.004, 0.056)) * band(cy - 0.005, 1.1), '#a8b8dc', bv=0.012, gl=0.6, sh=0.4)
    for t in (-0.72, -0.40, 0.0, 0.40, 0.72):
        dot(cv, cx + rx * t, cy + 0.012 + 0.070 * math.sqrt(1 - t * t), 0.012, '#5ad0ff', 1.5)
    # --- the shell that did not get through
    tr = [(1.02, 0.170), (0.90, 0.285), (px + 0.03, py - 0.02)]
    cv.over('#8a7088', blur(KP.tube(tr, (0.105, 0.075, 0.030)), 0.012) * 0.60)
    m = KP.tube(tr, (0.030, 0.052, 0.040))
    cv.glow(m, '#ff7a1a', 0.030, 1.0)
    cv.over('#ffc23a', blur(m, 0.003))
    cv.over('#fff6d0', KP.tube(tr, (0.010, 0.020, 0.020)))
    pts = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        s_ = 0.150 * (r2.uniform(0.85, 1.25) if i % 2 == 0 else r2.uniform(0.38, 0.50))
        pts.append((px + s_ * math.cos(t), py + s_ * math.sin(t)))
    b_ = poly(pts, soft=1.6)
    cv.glow(b_, '#ff9a2a', 0.060, 1.0)
    cv.over(rgrad(px, py, 0.16, '#fff0a0', '#ff7a14', 1.0), b_)
    cv.over('#ffffff', blur(poly([(px + (x - px) * 0.58, py + (y - py) * 0.58) for x, y in pts]), 0.004))
    cv.add('#ffffff', star(px, py, 0.235, 4, 0.07, rot=-math.pi / 4, soft=1.2) * 0.9)
    return fin(cv, 'steel')


def flat(pts, w, notch=0.0):
    """a flat band of constant width along pts, cut straight at the ends or with swallowtails of the depth notch"""
    P = np.array(pts, np.float64)
    d = np.gradient(P, axis=0)
    d = d / np.hypot(d[:, 0], d[:, 1])[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2
    a, b = [tuple(float(v) for v in q) for q in P + n], [tuple(float(v) for v in q) for q in P - n]
    if notch:
        e0, e1 = P[0] + d[0] * notch, P[-1] - d[-1] * notch
        return poly(a + [(float(e1[0]), float(e1[1]))] + b[::-1] + [(float(e0[0]), float(e0[1]))])
    return poly(a + b[::-1])
