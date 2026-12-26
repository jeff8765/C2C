"""Horizons round 7 "Tapestry", batch TR: the 17 new map resources (medallions) and the 22 buildings that use them.

Resources: K.interior backdrop + K.token medallion + the raw material itself, large; fin(cv, 'steel', vig=0.15).
Buildings: 'bronze' before the Industrial era, 'steel' from it on. The two World Wonders (Sar-i Sang lapis mines,
Chincha Islands guano works) are icon + splash from ONE scene function, fin(cv, 'gold', 'gold').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, person, blade, bez
import kit_people as KP
import kit_scenery as KS
import kit_animals as KA

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    return icon if ICON else other


def med(seed, bg, hot, disc, rim):
    cv = Canvas(seed)
    K.interior(cv, bg, hot)
    d = K.token(cv, disc, rim)
    return cv, d


def clipped(cv, mask, fn):
    old = cv.img.copy()
    fn()
    m = np.clip(mask, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m


def glint(cv, x, y, r=0.03, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.16, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.16, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def frame_at(cx, cy, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def lensm(cx, cy, L, W, ang=0.0, p=0.8, n=24):
    """Pointed oval (leaf) mask of length L along ang (deg, CCW from +x), width W."""
    f = frame_at(cx, cy, ang)
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        u = (t - 0.5) * L
        w = W / 2 * math.sin(math.pi * t) ** p
        a.append(f(u, -w))
        b.append(f(u, w))
    return poly(a + b[::-1])


def leaf_at(x, y, L, W, ang, p=0.8):
    a = math.radians(ang)
    return lensm(x + math.cos(a) * L / 2, y - math.sin(a) * L / 2, L, W, ang, p)


def heartm(cx, cy, s, ang=0.0):
    """Heart-shaped leaf, tip down (before rotation by ang, CCW)."""
    m = union(ell(cx - s * 0.24, cy - s * 0.12, s * 0.30, s * 0.28), ell(cx + s * 0.24, cy - s * 0.12, s * 0.30, s * 0.28),
              poly([(cx - s * 0.53, cy - s * 0.04), (cx + s * 0.53, cy - s * 0.04), (cx, cy + s * 0.66)]))
    return rot(m, ang, cx, cy) if ang else m


def blobm(cx, cy, rx, ry, rng, k=0.28, n=9, rot0=0.0):
    pts = []
    for i in range(n):
        a = rot0 + 2 * math.pi * i / n
        r = 1 + k * (rng.random() - 0.5) * 2
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return poly(pts)


def tex(cv, m, amt=0.25, scale=30, octaves=2):
    n = noise(cv.rng, scale, octaves)
    cv.img = np.clip(cv.img * (1 + (n - 0.5)[..., None] * 2 * amt * m[..., None]), 0, 1)


def specks(cv, m, n, r, col, a=1.0, soft=0.8):
    ys, xs = np.where(m > 0.6)
    if len(xs) == 0:
        return
    idx = cv.rng.integers(0, len(xs), n)
    es = []
    for i in idx:
        rr = r * (0.6 + 0.8 * cv.rng.random())
        es.append(((xs[i] - _P.X0) / float(U), ys[i] / float(U), rr, rr))
    cv.over(col, ells(es, soft) * m * a)


def cyl(cv, cx, base, w, h, col, top=None, er=0.30, shadow=0.3, gloss=0.3, ol=0.55):
    """Upright cylinder seen a little from above."""
    ry = w * er / 2
    body = union(rect(cx - w / 2, base - h, cx + w / 2, base), ell(cx, base, w / 2, ry))
    cv.shape(body, col, bevel=w * 0.22, shadow=shadow, gloss=gloss, grad=0, outline=ol)
    cv.mul(body * np.clip((XN - cx) / (w / 2), 0, 1), 0.3)
    cv.shape(ell(cx, base - h, w / 2, ry), top or lighten(col, 0.2), bevel=w * 0.06, shadow=0, outline=0.4, gloss=0.2)


def barrel(cv, cx, base, w, h, col='#8a6038', hoop='#3a3a40', top=None):
    ry = w * 0.15
    body = union(inter(ell(cx, base - h / 2, w * 0.62, h * 0.72), rect(cx - w / 2, base - h, cx + w / 2, base)),
                 ell(cx, base, w * 0.42, ry))
    cv.shape(body, col, bevel=w * 0.25, shadow=0.3, gloss=0.25, grad=0)
    cv.mul(body * np.clip((XN - cx) / (w / 2), 0, 1), 0.3)
    hm = union(arc(cx, base - h * 0.22, w * 0.47, ry, 0, 180, w * 0.09), arc(cx, base - h * 0.78, w * 0.47, ry, 0, 180, w * 0.09))
    cv.shape(hm * body, hoop, bevel=0.004, shadow=0, outline=0.2, gloss=0.4)
    cv.shape(ell(cx, base - h, w * 0.42, ry), top or lighten(col, 0.15), bevel=0.006, shadow=0, outline=0.45)


def sack(cv, cx, base, s, col='#c8b48a', mark=None, tie='#6a5030'):
    body = union(ell(cx, base - s * 0.36, s * 0.33, s * 0.38), rrect(cx - s * 0.31, base - s * 0.45, cx + s * 0.31, base, s * 0.12))
    neck = poly([(cx - s * 0.11, base - s * 0.70), (cx + s * 0.11, base - s * 0.70), (cx + s * 0.19, base - s * 0.86), (cx - s * 0.19, base - s * 0.86)])
    m = union(body, neck)
    cv.shape(m, col, bevel=s * 0.12, shadow=0.35, gloss=0.15)
    tex(cv, m, 0.12, 60)
    cv.shape(rect(cx - s * 0.13, base - s * 0.75, cx + s * 0.13, base - s * 0.69), tie, bevel=0.003, shadow=0, outline=0.3)
    if mark:
        bx, by = cx, base - s * 0.35
        bm = lines([((bx - s * 0.16, by - s * 0.04), (bx - s * 0.06, by + s * 0.02), (bx, by - s * 0.01),
                     (bx + s * 0.06, by + s * 0.02), (bx + s * 0.16, by - s * 0.04))], mw(max(0.012, s * 0.05), s * 0.04))
        cv.over(mark, bm * 0.85)
    return m


def basket(cv, cx, base, w, h, col='#b8904a', heap=None, heapk=0.55):
    if heap is not None:
        cv.shape(ell(cx, base - h, w * 0.46, h * heapk) * band(-1, base - h + 0.004), heap, bevel=w * 0.12, shadow=0.2, gloss=0.25)
    m = poly([(cx - w / 2, base - h), (cx + w / 2, base - h), (cx + w * 0.38, base), (cx - w * 0.38, base)])
    m = union(m, ell(cx, base, w * 0.38, h * 0.12))
    cv.shape(m, col, bevel=w * 0.1, shadow=0.3, gloss=0.15)
    wl = Z()
    for k in range(1, 4):
        y = base - h + h * k / 4
        wl = union(wl, line([(cx - w * 0.5, y), (cx + w * 0.5, y)], mw(0.008, 0.005)))
    cv.mul(wl * m, 0.35)
    cv.shape(ring(cx, base - h, w / 2, h * 0.14, mw(0.014, 0.01)) * band(-1, base - h + 0.02), lighten(col, 0.1), bevel=0.004, shadow=0, outline=0.4)
    return m


def seated(cv, cx, base, s, d=1, body='#e8e0d0', legs='#c8b89a', skin='#8a5a3a', hair='#1e1612', hand=None, hand2=None, sh=0.3):
    """Person sitting cross-legged on the floor, facing d; hands reach toward the given points."""
    hx, hy, hr = cx + d * s * 0.03, base - s * 0.64, s * 0.085
    sx, sy = cx + d * s * 0.09, base - s * 0.48
    aw = s * 0.065
    if hand2 is not None:
        p0 = (cx - d * s * 0.05, sy)
        el = ((p0[0] + hand2[0]) / 2, max(p0[1], hand2[1]) + s * 0.06)
        cv.shape(line([p0, el, hand2], aw), darken(body, 0.18), bevel=aw * 0.3, shadow=0.15, outline=0.45)
        cv.shape(ell(hand2[0], hand2[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.35)
    lap = ell(cx + d * s * 0.05, base - s * 0.075, s * 0.30, s * 0.085)
    cv.shape(lap, legs, bevel=s * 0.04, shadow=sh, gloss=0.15)
    torso = union(poly([(cx - s * 0.13, base - s * 0.12), (cx + s * 0.13, base - s * 0.12), (cx + s * 0.11, base - s * 0.52), (cx - s * 0.11, base - s * 0.52)]),
                  ell(cx, base - s * 0.50, s * 0.13, s * 0.05))
    cv.shape(torso, body, bevel=s * 0.04, shadow=0.2, gloss=0.2)
    cv.shape(rect(hx - s * 0.03, hy, hx + s * 0.03, base - s * 0.52), skin, bevel=0.003, shadow=0, outline=0.3)
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=s * 0.03, shadow=0, outline=0.45)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004, shadow=0, outline=0.3)
    if hand is not None:
        el = ((sx + hand[0]) / 2, max(sy, hand[1]) + s * 0.07)
        cv.shape(line([(sx, sy), el, hand], aw), body, bevel=aw * 0.3, shadow=0.15, outline=0.45)
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.35)


def cube(cv, cx, cy, s, col, k=(0.0, 0.18, 0.38), gloss=0.4, ol=0.5):
    """Block seen from above-left: top face, left and right faces."""
    a = s * 0.5
    T = [(cx, cy - a * 0.9), (cx + a, cy - a * 0.45), (cx, cy), (cx - a, cy - a * 0.45)]
    Lf = [(cx - a, cy - a * 0.45), (cx, cy), (cx, cy + a), (cx - a, cy + a * 0.55)]
    Rf = [(cx, cy), (cx + a, cy - a * 0.45), (cx + a, cy + a * 0.55), (cx, cy + a)]
    allm = poly(T + [Rf[2], Rf[3], Lf[3]])
    cv.shape(allm, col, bevel=0.006, shadow=0.35, outline=ol, gloss=0)
    cv.shape(poly(T), lighten(col, 0.25), bevel=s * 0.06, shadow=0, outline=0, gloss=gloss)
    cv.shape(poly(Lf), darken(col, k[1]), bevel=s * 0.05, shadow=0, outline=0, gloss=gloss * 0.5)
    cv.shape(poly(Rf), darken(col, k[2]), bevel=s * 0.05, shadow=0, outline=0, gloss=gloss * 0.3)
    return allm


def hsv_field(h, s=1.0):
    hue = h % 1.0
    r = np.clip(np.abs(hue * 6 - 3) - 1, 0, 1)
    g = np.clip(2 - np.abs(hue * 6 - 2), 0, 1)
    b = np.clip(2 - np.abs(hue * 6 - 4), 0, 1)
    rgb = np.stack([r, g, b], -1)
    return rgb * s + (1 - s)


def opal_field(rng, scale=7, base='#14203a', bright=0.95):
    h = noise(rng, scale, 3)
    h = (h - h.min()) / (h.max() - h.min() + 1e-6)
    rgb = hsv_field(h * 1.4 + 0.25, 0.9)
    patch = noise(rng, scale * 2.2, 2)
    v = np.clip((patch - 0.30) * 2.4, 0.12, 1)[..., None]
    return np.clip(C(base) * (1 - v) + rgb * v * bright, 0, 1)


def mala_field(rng, cx, cy, freq=14, warp=0.05, light='#6ad890', dark='#0b4a2a'):
    n1 = noise(rng, 4, 3) - 0.5
    n2 = noise(rng, 4, 3) - 0.5
    d = np.sqrt((XN - cx + n1 * warp * 2) ** 2 + (YN - cy + n2 * warp * 2) ** 2)
    t = (0.5 + 0.5 * np.sin(d * freq * 2 * math.pi)) ** 1.6
    return C(dark) * (1 - t[..., None]) + C(light) * t[..., None]


def smoke(cv, pts, w=0.03, col='#d8d8d8', a=0.55):
    cv.over(col, blur(line(pts, w, soft=2.0), w * 0.5) * a)


def sturgeon(cv, cx, cy, L, ang=0.0, d=-1, back='#5c6670', belly='#e6e4dc', scute='#f4f0e6'):
    """A sturgeon in profile, snout toward d (-1 = left), length L."""
    f = frame_at(cx, cy, ang)
    p = lambda u, v: f(-d * u * L, v * L)
    top = [(-0.50, 0.0), (-0.42, -0.035), (-0.30, -0.07), (-0.15, -0.112), (0.00, -0.118), (0.15, -0.09), (0.28, -0.055), (0.34, -0.04)]
    bot = [(0.34, 0.03), (0.22, 0.06), (0.05, 0.10), (-0.12, 0.10), (-0.26, 0.07), (-0.38, 0.035), (-0.46, 0.012)]
    body = poly([p(u, v) for u, v in top + bot])
    tail = poly([p(u, v) for u, v in [(0.30, -0.045), (0.44, -0.12), (0.56, -0.21), (0.53, -0.10), (0.47, 0.0), (0.50, 0.09), (0.42, 0.06), (0.30, 0.035)]])
    fins = polys([[p(u, v) for u, v in fn] for fn in (
        [(0.17, -0.08), (0.24, -0.15), (0.27, -0.065)], [(-0.22, 0.07), (-0.12, 0.17), (-0.10, 0.09)],
        [(0.09, 0.09), (0.15, 0.15), (0.18, 0.08)], [(0.22, 0.055), (0.27, 0.11), (0.29, 0.045)])])
    cv.shape(union(fins, tail), darken(back, 0.12), bevel=L * 0.02, shadow=0.3, gloss=0.2)
    cv.shape(body, back, bevel=L * 0.05, shadow=0.35, gloss=0.35, grad=0)
    bel = blur(poly([p(u, v) for u, v in [(-0.5, 0.015), (0.5, 0.015), (0.5, 0.3), (-0.5, 0.3)]]), L * 0.02)
    cv.over(belly, body * bel * 0.85)
    # scutes: dorsal row and lateral row
    tu = [u for u, v in top]
    tv = [v for u, v in top]
    es = []
    for u in np.linspace(-0.22, 0.27, 9):
        v = float(np.interp(u, tu, tv)) + 0.012
        x, y = p(u, v)
        es.append(regpoly(x, y, L * 0.024, 4, rot=math.radians(ang)))
    for u in np.linspace(-0.18, 0.30, 9):
        x, y = p(u, -0.012)
        es.append(regpoly(x, y, L * 0.016, 4, rot=math.radians(ang)))
    cv.shape(union(*es), scute, bevel=L * 0.008, shadow=0.15, outline=0.45, gloss=0.5, ow=mw(0.008, 0.005))
    # barbels, eye, gill
    bl = lines([[p(u, 0.025), p(u + 0.005, 0.075)] for u in (-0.40, -0.38, -0.36, -0.34)], mw(0.010, L * 0.008))
    cv.shape(bl, '#d8ccb0', bevel=0, shadow=0, outline=0.4, ow=0.005)
    ex, ey = p(-0.31, -0.035)
    cv.shape(ell(ex, ey, L * 0.014), '#101418', bevel=0.003, shadow=0, outline=0, gloss=0.8)
    g = lines([[p(-0.235, -0.07), p(-0.215, 0.0), p(-0.235, 0.07)]], mw(0.010, L * 0.007))
    cv.mul(g * body, 0.4)
    return body


def tallship(cv, cx, base, s, hull='#3a2a22', mast='#5a4232', furled=True, sail='#efe6d0', d=1):
    """Square-rigger at anchor (sails furled = yards only)."""
    hm = poly([(cx - s * 0.5, base - s * 0.15), (cx + s * 0.46, base - s * 0.15), (cx + d * s * 0.56, base - s * 0.20),
               (cx + s * 0.38, base), (cx - s * 0.40, base)])
    mx = [cx - s * 0.26, cx + s * 0.02, cx + s * 0.28]
    hs = [0.78, 0.95, 0.72]
    ml = lines([((x, base - s * 0.14), (x, base - s * h)) for x, h in zip(mx, hs)], mw(max(0.010, s * 0.03), s * 0.022))
    ml = union(ml, line([(cx + d * s * 0.48, base - s * 0.17), (cx + d * s * 0.74, base - s * 0.34)], mw(0.009, s * 0.018)))
    cv.shape(ml, mast, bevel=0, shadow=0.15, outline=0.35, ow=0.005)
    if furled:
        yl = []
        for x, h in zip(mx, hs):
            for k in (0.35, 0.62, 0.86):
                yy = base - s * h * k - s * 0.06
                ww = s * 0.17 * (1.1 - k * 0.5)
                yl.append(((x - ww, yy), (x + ww, yy)))
        cv.shape(lines(yl, mw(max(0.010, s * 0.03), s * 0.026)), mix(mast, sail, 0.35), bevel=0, shadow=0.1, outline=0.35, ow=0.005)
    else:
        for x, h in zip(mx, hs):
            for k0, k1 in ((0.22, 0.50), (0.52, 0.80)):
                ww = s * 0.15 * (1.1 - k0 * 0.5)
                cv.shape(rect(x - ww, base - s * h * k1, x + ww, base - s * h * k0), sail, bevel=s * 0.02, shadow=0.15, gloss=0.1)
    cv.shape(hm, hull, bevel=s * 0.04, shadow=0.25, gloss=0.25)
    cv.over(lighten(hull, 0.35), band(base - s * 0.11, base - s * 0.08) * hm * 0.8)


def donkey(cv, cx, base, s, d=1, col='#8a7c6c', load='#2b4fc8'):
    """Pack donkey (s = body length) with bundles in the colour load."""
    return KA.donkey(cv, cx, base, 0.80 * s, d, col, load)


# ============================================================== resources (medallions)
def hz_bonus_ginseng():
    cv, d = med(7101, '#101a12', '#2c4632', '#2a4429', 'gold')
    n = noise(cv.rng, 40, 2)
    cv.over('#5a8a3a', d * np.clip((n - 0.5) * 3, 0, 1) * 0.45)
    sx, sy = 0.47, 0.31
    cv.shape(line([(0.42, 0.49), (0.44, 0.40), (sx, sy)], 0.018), '#8a8a3a', bevel=0.006, shadow=0.2)
    for (lx, ly, ba) in ((0.33, 0.32, 160), (0.63, 0.30, 20)):
        cv.shape(line([(sx, sy), (lx, ly)], 0.013), '#6a8a32', bevel=0.004, shadow=0.15, outline=0.4, ow=0.006)
        for da in (-75, -38, 0, 38, 75):
            L = 0.135 if da == 0 else (0.12 if abs(da) == 38 else 0.08)
            lm = leaf_at(lx, ly, L, L * 0.44, ba + da)
            cv.shape(lm, '#4fae3c', bevel=0.016, gloss=0.35, shadow=0.25, outline=0.5)
            a = math.radians(ba + da)
            cv.mul(line([(lx, ly), (lx + math.cos(a) * L * 0.9, ly - math.sin(a) * L * 0.9)], 0.005) * lm, 0.3)
    for (bx, by) in [(0.47, 0.255), (0.43, 0.23), (0.51, 0.23), (0.45, 0.195), (0.49, 0.195), (0.47, 0.215)]:
        cv.shape(ell(bx, by, 0.025), '#dc2a2a', bevel=0.012, gloss=0.8, shadow=0.2, outline=0.5)
    root = '#eedcae'
    body = union(lensm(0.50, 0.58, 0.32, 0.135, -55, p=0.6), leaf_at(0.55, 0.65, 0.21, 0.075, -100),
                 leaf_at(0.57, 0.65, 0.19, 0.07, -30), leaf_at(0.47, 0.54, 0.15, 0.045, 205),
                 leaf_at(0.52, 0.55, 0.14, 0.045, -5), ell(0.42, 0.47, 0.035, 0.03))
    cv.shape(body, root, bevel=0.03, gloss=0.3, shadow=0.45, outline=0.55)
    f = frame_at(0.50, 0.58, -55)
    wr = lines([[f(u, -0.06), f(u + 0.01, 0.0), f(u, 0.06)] for u in (-0.10, -0.05, 0.0, 0.05, 0.10)], 0.006)
    cv.mul(wr * body, 0.25)
    cv.shape(lines([((0.52, 0.85), (0.50, 0.89)), ((0.73, 0.75), (0.78, 0.77)), ((0.36, 0.60), (0.32, 0.63))], 0.007),
             '#d8c494', bevel=0, shadow=0.1, outline=0.4, ow=0.005)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_sandalwood():
    cv, d = med(7102, '#1c0e0e', '#4a2420', '#7a1e22', 'gold')
    folds = np.sin((XN * 0.8 + YN) * 20 + noise(cv.rng, 3, 2) * 4)
    cv.add('#ff9a8a', d * np.clip(folds - 0.6, 0, 1) * 0.3)
    cv.mul(d * np.clip(-folds - 0.6, 0, 1), 0.3)
    # carved figurine on a plinth (right, behind)
    fx, fb = 0.69, 0.60
    figm = union(rect(fx - 0.075, fb - 0.04, fx + 0.075, fb), poly([(fx - 0.08, fb - 0.04), (fx + 0.08, fb - 0.04), (fx + 0.03, fb - 0.17), (fx - 0.03, fb - 0.17)]),
                 poly([(fx - 0.035, fb - 0.16), (fx + 0.035, fb - 0.16), (fx + 0.045, fb - 0.27), (fx - 0.045, fb - 0.27)]),
                 lines([((fx - 0.04, fb - 0.26), (fx - 0.085, fb - 0.20), (fx - 0.035, fb - 0.16)), ((fx + 0.04, fb - 0.26), (fx + 0.085, fb - 0.20), (fx + 0.035, fb - 0.16))], 0.024),
                 ell(fx, fb - 0.31, 0.034, 0.04), poly([(fx - 0.03, fb - 0.33), (fx - 0.02, fb - 0.40), (fx, fb - 0.43), (fx + 0.02, fb - 0.40), (fx + 0.03, fb - 0.33)]))
    cv.shape(figm, '#c88c48', bevel=0.016, gloss=0.4, shadow=0.4)
    cv.mul(lines([((fx - 0.06, fb - 0.08), (fx + 0.06, fb - 0.08)), ((fx - 0.045, fb - 0.12), (fx + 0.045, fb - 0.12)),
                   ((fx - 0.012, fb - 0.315), (fx + 0.012, fb - 0.315))], 0.006) * figm, 0.4)
    # incense stick and smoke (left, behind the log)
    cv.shape(line([(0.31, 0.58), (0.28, 0.36)], 0.014), '#5a2a1a', bevel=0, shadow=0.2, outline=0.4)
    cv.glow(ell(0.28, 0.36, 0.014), '#ff7a2a', 0.025, 1.0)
    smoke(cv, bez((0.28, 0.35), (0.18, 0.27), (0.28, 0.20)) + bez((0.28, 0.20), (0.40, 0.14), (0.32, 0.08))[1:], 0.032, '#e8e4e0', 0.85)
    # the log: bark body, split crack showing heartwood, golden end face
    lm = union(rect(0.17, 0.57, 0.66, 0.79), ell(0.17, 0.68, 0.045, 0.11))
    cv.shape(lm, '#6e5240', bevel=0.04, gloss=0.2, shadow=0.45)
    bk = lines([((0.20, 0.62 + k * 0.035), (0.62, 0.615 + k * 0.035 + (k % 2) * 0.006)) for k in range(5)], 0.006)
    cv.mul(bk * lm, 0.35)
    cv.shape(lensm(0.42, 0.60, 0.42, 0.045, 1, p=0.5), '#e8b85a', bevel=0.01, shadow=0, outline=0.5, gloss=0.4)
    cv.shape(ell(0.66, 0.68, 0.075, 0.112), '#4a3426', bevel=0.012, shadow=0, outline=0.55)
    cv.shape(ell(0.665, 0.68, 0.062, 0.096), '#ecd2a0', bevel=0.01, shadow=0, outline=0, gloss=0.2)
    cv.shape(ell(0.668, 0.68, 0.046, 0.074), '#d8963a', bevel=0.02, shadow=0, outline=0, gloss=0.4)
    cv.mul(union(ring(0.668, 0.68, 0.030, 0.050, 0.005), ring(0.668, 0.68, 0.014, 0.024, 0.005)), 0.3)
    cv.mul(line([(0.668, 0.68), (0.70, 0.60)], 0.007), 0.5)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_cinchona():
    cv, d = med(7103, '#121a20', '#34485a', '#2a3a4a', 'copper')
    # leafy sprig with pink flowers (upper left)
    cv.shape(line([(0.44, 0.44), (0.34, 0.32), (0.27, 0.22)], 0.014), '#6a3a2a', bevel=0.004, shadow=0.2)
    for (x, y, a, L) in ((0.38, 0.37, 200, 0.17), (0.36, 0.34, 95, 0.15), (0.31, 0.27, 150, 0.14)):
        lm = leaf_at(x, y, L, L * 0.55, a, p=0.7)
        cv.shape(lm, '#2f8a3c', bevel=0.02, gloss=0.7, shadow=0.3)
        r = math.radians(a)
        cv.over('#c83a3a', line([(x, y), (x + math.cos(r) * L * 0.9, y - math.sin(r) * L * 0.9)], 0.007) * lm * 0.8)
    for (x, y, a) in ((0.25, 0.20, 120), (0.29, 0.17, 80), (0.22, 0.25, 160), (0.27, 0.23, 110)):
        r = math.radians(a)
        ex, ey = x + math.cos(r) * 0.06, y - math.sin(r) * 0.06
        cv.shape(line([(x, y), (ex, ey)], 0.018), '#f08ab0', bevel=0.005, shadow=0.15, outline=0.45)
        cv.shape(star(ex, ey, 0.022, 5, 0.5), '#ffc0d8', bevel=0.004, shadow=0, outline=0.4)
    # bundle of bark quills
    f = frame_at(0.45, 0.56, 38)
    for k in (-1.5, -0.5, 0.5, 1.5):
        v = k * 0.058
        p0, p1 = f(-0.25 + abs(k) * 0.02, v), f(0.24 - abs(k) * 0.015, v)
        q = line([p0, p1], 0.060)
        cv.shape(q, '#8e4024', bevel=0.026, depth=1.5, gloss=0.25, shadow=0.35)
        tex(cv, q, 0.18, 70)
        cv.shape(ell(p1[0], p1[1], 0.030), '#c8784a', bevel=0.008, shadow=0, outline=0.5)
        cv.shape(ell(p1[0], p1[1], 0.017), '#4a1e10', bevel=0, shadow=0, outline=0)
        cv.over('#c8784a', ring(p1[0], p1[1], 0.010, 0.010, 0.005) * 0.9)
    tw = union(line([f(-0.07, -0.13), f(-0.07, 0.13)], 0.018), line([f(-0.04, -0.13), f(-0.04, 0.13)], 0.012))
    cv.shape(tw, '#d8c890', bevel=0.005, shadow=0.2, outline=0.45)
    # phial of quinine
    px, pb = 0.72, 0.82
    cv.shape(rrect(px - 0.055, pb - 0.24, px + 0.055, pb, 0.025), '#cfe6ee', bevel=0.02, shadow=0.35, gloss=0.2)
    cv.shape(rrect(px - 0.045, pb - 0.13, px + 0.045, pb - 0.01, 0.02), '#f8f8f4', bevel=0.012, shadow=0, outline=0, gloss=0.2)
    cv.add('#ffffff', rect(px - 0.038, pb - 0.22, px - 0.022, pb - 0.03) * 0.5)
    cv.shape(rrect(px - 0.04, pb - 0.29, px + 0.04, pb - 0.23, 0.01), '#b88a5a', bevel=0.01, shadow=0, outline=0.5)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_camphor():
    cv, d = med(7104, '#0e1424', '#2a3a5a', '#1c2a48', 'silver')
    for (x, y, a, L) in ((0.50, 0.74, 150, 0.36), (0.50, 0.74, 112, 0.34), (0.50, 0.74, 68, 0.34), (0.50, 0.74, 30, 0.36), (0.50, 0.74, 200, 0.24)):
        lm = leaf_at(x, y, L, L * 0.38, a, p=0.75)
        cv.shape(lm, '#4ab84a', bevel=0.022, gloss=0.75, shadow=0.35)
        r = math.radians(a)
        cv.mul(line([(x, y), (x + math.cos(r) * L * 0.92, y - math.sin(r) * L * 0.92)], 0.006) * lm, 0.35)
    cv.shape(line([(0.50, 0.74), (0.56, 0.84)], 0.016), '#5a4a2a', bevel=0.004, shadow=0.2)
    for (bx, by) in ((0.70, 0.74), (0.75, 0.70), (0.73, 0.78), (0.28, 0.76)):
        cv.shape(ell(bx, by, 0.024), '#14141a', bevel=0.012, gloss=0.9, shadow=0.25, outline=0.4)
    m = cube(cv, 0.48, 0.52, 0.34, '#e4ecf2', k=(0, 0.10, 0.22), gloss=0.6)
    cv.add('#a8d8ff', m * np.clip(noise(cv.rng, 10, 2) - 0.45, 0, 1) * 0.6)
    cv.add('#ffffff', line([(0.36, 0.40), (0.46, 0.35)], 0.01, soft=1.5) * 0.6)
    for (x, y, s) in ((0.26, 0.60, 0.07), (0.70, 0.56, 0.08), (0.64, 0.66, 0.05)):
        cv.shape(blobm(x, y, s * 0.6, s * 0.45, cv.rng, 0.3, 6), '#eef4f8', bevel=0.012, gloss=0.7, shadow=0.3)
    glint(cv, 0.40, 0.36, 0.035)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_cork_oak():
    cv, d = med(7105, '#141a10', '#3a4a2a', '#2e3a22', 'copper')
    # extruded body of the curved slab (back), then the cut end in front
    top = bez((0.13, 0.44), (0.40, 0.24), (0.72, 0.28), 16)
    bot = bez((0.17, 0.60), (0.46, 0.66), (0.80, 0.45), 16)
    und = bez((0.19, 0.70), (0.48, 0.78), (0.84, 0.54), 16)
    sil = poly(top + und[::-1])
    cv.shape(sil, '#7a746a', bevel=0.02, shadow=0.45, gloss=0.1)
    tex(cv, sil, 0.45, 45, 3)
    cr = lines([bez((0.24 + k * 0.12, 0.62), (0.27 + k * 0.12, 0.68), (0.25 + k * 0.12, 0.74), 6) for k in range(5)], 0.008)
    cv.mul(cr * sil, 0.5)
    face = poly([(x, y + 0.025) for x, y in top] + bot[::-1])
    hon = vgrad('#e8a860', '#a8602a', 0.30, 0.62)
    cv.shape(face, hon, bevel=0.035, depth=-1.0, shadow=0, outline=0.4, gloss=0.2)
    specks(cv, face, 40, 0.004, '#8a4a20', 0.5)
    cv.shape(line(top, 0.03), '#6a645a', bevel=0.008, shadow=0, outline=0.4, gloss=0.1)
    cv.shape(line(bez((0.13, 0.44), (0.15, 0.52), (0.18, 0.66), 8), 0.035), '#c8803e', bevel=0.008, shadow=0, outline=0.4)
    cv.shape(line(bez((0.12, 0.43), (0.13, 0.52), (0.16, 0.66), 8), 0.018), '#6a645a', bevel=0.004, shadow=0, outline=0.3)
    # oak sprig with acorn (upper right)
    for (x, y, a) in ((0.76, 0.30, 70), (0.76, 0.30, 20), (0.76, 0.30, 120)):
        cv.shape(leaf_at(x, y, 0.12, 0.06, a, p=0.6), '#3f6a2a', bevel=0.014, gloss=0.4, shadow=0.25)
    cv.shape(ell(0.79, 0.40, 0.035, 0.05), '#b88a3a', bevel=0.018, gloss=0.6, shadow=0.3)
    cv.shape(ell(0.79, 0.36, 0.042, 0.026) * band(-1, 0.375), '#6a5030', bevel=0.01, shadow=0, outline=0.5)
    # three cork stoppers in front
    for (x, b) in ((0.33, 0.86), (0.50, 0.88), (0.67, 0.86)):
        cyl(cv, x, b, 0.11, 0.15, '#c8945a', top='#dcb07a', er=0.36)
        specks(cv, rect(x - 0.05, b - 0.15, x + 0.05, b), 10, 0.006, '#7a5430', 0.7)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_yerba_mate():
    cv, d = med(7106, '#1c0e0a', '#4a2418', '#5a2418', 'silver')
    # holly-like sprig (bottom left, behind)
    for (x, y, a) in ((0.30, 0.78, 150), (0.30, 0.78, 100), (0.30, 0.78, 200)):
        cv.shape(leaf_at(x, y, 0.17, 0.08, a, p=0.6), '#2f7a32', bevel=0.016, gloss=0.8, shadow=0.3)
    gx, gy, gr = 0.48, 0.60, 0.20
    cv.shape(ell(gx, 0.81, 0.09, 0.03), '#c8ccd2', bevel=0.012, gloss=0.6, shadow=0.3)
    g = ell(gx, gy, gr, gr * 0.95)
    cv.shape(g, '#5a3420', bevel=0.08, depth=1.5, gloss=0.5, shadow=0.45)
    cv.mul(arc(gx, gy, gr * 0.98, gr * 0.5, 20, 160, 0.008) * g, 0.4)
    yer = ell(gx, gy - gr * 0.82, gr * 0.62, 0.075) * band(-1, gy - gr * 0.80)
    cv.shape(yer, '#7cc040', bevel=0.02, gloss=0.2, shadow=0.15)
    specks(cv, yer, 60, 0.006, '#3a7a22', 0.8)
    specks(cv, yer, 30, 0.005, '#c8f070', 0.7)
    cv.shape(ring(gx, gy - gr * 0.80, gr * 0.64, 0.035, 0.022), '#dfe4ea', bevel=0.008, gloss=0.8, shadow=0.2)
    sm = union(line([(gx + 0.05, gy - gr * 0.84), (0.66, 0.17)], 0.026), line([(0.66, 0.17), (0.71, 0.145)], 0.022))
    cv.shape(sm, '#e6eaee', bevel=0.01, gloss=0.9, shadow=0.35)
    cv.shape(ell(0.62, 0.27, 0.022, 0.012), '#b8bec6', bevel=0.004, shadow=0, outline=0.4)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_betel():
    cv, d = med(7107, '#0a1a1c', '#24484c', '#14363a', 'gold')
    hm = heartm(0.42, 0.40, 0.44, -28)
    cv.shape(hm, '#3fa03a', bevel=0.03, gloss=0.5, shadow=0.35)
    vm = union(line([(0.40, 0.30), (0.58, 0.62)], 0.009), arc(0.30, 0.46, 0.14, 0.1, 280, 360, 0.007), arc(0.52, 0.30, 0.12, 0.1, 100, 170, 0.007))
    cv.over('#a8e070', vm * hm * 0.6)
    # wrapped packet (paan) with areca slices
    pk = poly([(0.40, 0.52), (0.72, 0.54), (0.58, 0.84)])
    for (x, y) in ((0.48, 0.52), (0.56, 0.51), (0.64, 0.53)):
        cv.shape(ell(x, y, 0.045, 0.028), '#8a3a20', bevel=0.01, shadow=0.2, gloss=0.3)
        cv.over('#e0b890', union(line([(x - 0.025, y), (x + 0.02, y - 0.008)], 0.006), line([(x - 0.01, y + 0.012), (x + 0.025, y + 0.006)], 0.005)) * 0.7)
    cv.shape(pk, '#5ab83e', bevel=0.03, gloss=0.4, shadow=0.4)
    cv.mul(union(line([(0.40, 0.52), (0.62, 0.70)], 0.008), line([(0.72, 0.54), (0.58, 0.84)], 0.007)) * pk, 0.35)
    cv.shape(ell(0.77, 0.66, 0.065, 0.085), '#ec7a24', bevel=0.04, gloss=0.6, shadow=0.35)
    cv.shape(star(0.77, 0.585, 0.03, 5, 0.5), '#6a4a22', bevel=0.005, shadow=0, outline=0.4)
    bx, bb = 0.27, 0.80
    cyl(cv, bx, bb, 0.15, 0.06, '#c8962e', top='#e8c050', er=0.4)
    cv.shape(ell(bx, bb - 0.065, 0.045, 0.02), '#f0d070', bevel=0.008, gloss=0.8, shadow=0.1)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_lapis_lazuli():
    cv, d = med(7108, '#1a140c', '#4a3a24', '#8a6a44', 'gold')
    tex(cv, d, 0.3, 30, 3)
    blue = '#1f3ca8'
    ch = blobm(0.37, 0.40, 0.20, 0.15, cv.rng, 0.30, 8, 0.3)
    cv.shape(ch, blue, bevel=0.02, gloss=0.35, shadow=0.45)
    cv.shape(poly([(0.24, 0.32), (0.40, 0.27), (0.47, 0.38), (0.30, 0.42)]) * ch, '#3a5cd0', bevel=0.012, shadow=0, outline=0.25, gloss=0.3)
    cv.mul(poly([(0.40, 0.44), (0.56, 0.36), (0.58, 0.50), (0.42, 0.54)]) * ch, 0.35)
    cv.over('#f0f0f8', union(line(bez((0.22, 0.44), (0.34, 0.36), (0.50, 0.42)), 0.008), line([(0.38, 0.30), (0.44, 0.46)], 0.006)) * ch * 0.7)
    specks(cv, ch, 28, 0.007, '#f0c840', 1.0)
    cab = ell(0.62, 0.66, 0.18, 0.13)
    cv.shape(cab, '#1a36a0', bevel=0.09, depth=1.6, gloss=0.9, shadow=0.5)
    cv.over('#e8ecf8', line(bez((0.48, 0.70), (0.60, 0.62), (0.76, 0.70)), 0.007) * cab * 0.55)
    specks(cv, cab, 26, 0.007, '#f4d050', 1.0)
    glint(cv, 0.56, 0.60, 0.04)
    glint(cv, 0.30, 0.34, 0.03)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_opals():
    cv, d = med(7109, '#200c06', '#5a2a18', '#a84a26', 'silver')
    tex(cv, d, 0.25, 40, 2)
    sp = blobm(0.33, 0.68, 0.18, 0.12, cv.rng, 0.3, 8)
    cv.shape(sp, '#cc965e', bevel=0.02, gloss=0.15, shadow=0.45)
    tex(cv, sp, 0.25, 50, 3)
    seam = line(bez((0.17, 0.70), (0.32, 0.62), (0.50, 0.68)), 0.03) * sp
    cv.over(opal_field(cv.rng, 18, '#1a3050', 1.0), seam)
    op = ell(0.58, 0.46, 0.21, 0.155)
    cv.shape(op, opal_field(cv.rng, 6, '#101830'), bevel=0.10, depth=1.6, gloss=0.9, shadow=0.5)
    cv.add('#ffffff', ell(0.50, 0.38, 0.06, 0.03, soft=3.0) * 0.4)
    glint(cv, 0.49, 0.38, 0.04)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_nitre():
    cv, d = med(7110, '#0c0e14', '#2c3240', '#2c303c', 'steel')
    # sulphur lump (front left) and keg (right) drawn around the scoop
    kx, kb = 0.75, 0.78
    barrel(cv, kx, kb, 0.16, 0.21, '#2c2624', hoop='#8a8e94', top='#3a3430')
    cv.shape(ell(kx, kb - 0.21, 0.02, 0.01), '#8a8e94', bevel=0, shadow=0, outline=0.3)
    # wooden scoop with heap of needle crystals
    sx, sy = 0.46, 0.58
    cv.shape(line([(sx - 0.20, sy + 0.04), (0.14, 0.70)], 0.04), '#9a6a3a', bevel=0.012, shadow=0.3, gloss=0.3)
    heap = ell(sx, sy, 0.21, 0.17) * band(-1, sy + 0.01)
    cv.shape(heap, '#eceee8', bevel=0.05, gloss=0.3, shadow=0.3)
    nd = []
    for i in range(26):
        a = math.radians(20 + 140 * cv.rng.random())
        r0 = 0.6 + 0.4 * cv.rng.random()
        x0 = sx + math.cos(a) * 0.19 * r0
        y0 = sy - math.sin(a) * 0.15 * r0
        L = 0.03 + 0.05 * cv.rng.random()
        nd.append(((x0, y0), (x0 + math.cos(a) * L, y0 - math.sin(a) * L)))
    cv.shape(lines(nd, mw(0.012, 0.008)), '#ffffff', bevel=0.003, shadow=0.1, outline=0.35, ow=0.005, gloss=0.6)
    bowl = ell(sx, sy, 0.23, 0.12) * band(sy, 2)
    cv.shape(bowl, '#a87440', bevel=0.03, gloss=0.35, shadow=0.35)
    cv.shape(ring(sx, sy, 0.23, 0.035, 0.018), '#c89058', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(union(ell(0.30, 0.80, 0.07, 0.05), ell(0.36, 0.78, 0.05, 0.045), ell(0.26, 0.77, 0.04, 0.035)), '#e8d02a', bevel=0.02, gloss=0.5, shadow=0.35)
    glint(cv, 0.40, 0.44, 0.035)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_guano():
    cv, d = med(7111, '#0e1620', '#2c4660', '#2c5a8a', 'silver')

    def scene():
        cv.over(vgrad('#7ab4e4', '#dcecf4', 0.1, 0.56), d)
        cv.over(vgrad('#2a78b8', '#123a6a', 0.56, 0.95), d * band(0.56, 1.1))
        isl = poly([(0.16, 0.66), (0.22, 0.52), (0.30, 0.40), (0.40, 0.33), (0.50, 0.36), (0.58, 0.31), (0.68, 0.40), (0.76, 0.52), (0.84, 0.66)])
        cv.shape(isl, '#5a4434', bevel=0.02, shadow=0.2, gloss=0.1)
        crust = isl * np.clip((0.58 - YN) / 0.08 + (noise(cv.rng, 20, 2) - 0.5) * 2, 0, 1)
        cv.over(mix('#f4eed8', '#e8d890', 0.4), crust)
        specks(cv, crust, 40, 0.008, '#d8c870', 0.7)
        cv.add('#ffffff', band(0.645, 0.665) * isl * 0.5)
        bl = []
        for (x, y, s) in ((0.30, 0.20, 0.035), (0.46, 0.15, 0.04), (0.62, 0.22, 0.032), (0.72, 0.30, 0.028), (0.24, 0.30, 0.026)):
            bl.append(((x - s, y - s * 0.3), (x - s * 0.4, y - s * 0.4), (x, y), (x + s * 0.4, y - s * 0.4), (x + s, y - s * 0.3)))
        cv.shape(lines(bl, mw(0.012, 0.008)), '#2a2c34', bevel=0, shadow=0, outline=0.2, ow=0.004)
    clipped(cv, d, scene)
    cv.shape(line([(0.30, 0.90), (0.40, 0.70)], 0.022), '#8a6a44', bevel=0.006, shadow=0.3)
    cv.shape(ell(0.41, 0.69, 0.045, 0.03), '#a8acb2', bevel=0.012, gloss=0.6, shadow=0.2)
    sack(cv, 0.62, 0.92, 0.28, '#c8a870', mark='#3a2a1c')
    cv.shape(ell(0.62, 0.66, 0.06, 0.02), '#f0ead0', bevel=0.008, shadow=0, outline=0.3)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_malachite():
    cv, d = med(7112, '#140e0a', '#4a3424', '#3a2818', 'copper')
    sl = rot(rrect(0.22, 0.20, 0.74, 0.58, 0.07), 8, 0.48, 0.39)
    cv.shape(sl, mala_field(cv.rng, 0.30, 0.50, 13, 0.05), bevel=0.02, gloss=0.6, shadow=0.45)
    cv.add('#ffffff', sl * blur(line([(0.24, 0.30), (0.60, 0.22)], 0.04), 0.02) * 0.25)
    lump = union(ell(0.30, 0.72, 0.09), ell(0.40, 0.70, 0.075), ell(0.34, 0.80, 0.07), ell(0.24, 0.80, 0.06))
    cv.shape(lump, mala_field(cv.rng, 0.33, 0.74, 20, 0.02, '#4ab874', '#0a3a20'), bevel=0.04, gloss=0.4, shadow=0.45)
    ing = poly([(0.56, 0.70), (0.80, 0.70), (0.84, 0.80), (0.52, 0.80)])
    cv.shape(ing, '#d8743a', bevel=0.02, gloss=0.7, shadow=0.45)
    cv.shape(poly([(0.56, 0.70), (0.80, 0.70), (0.78, 0.735), (0.58, 0.735)]), '#f0a070', bevel=0.006, shadow=0, outline=0.3, gloss=0.6)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_alabaster():
    cv, d = med(7113, '#140e18', '#3a2c44', '#2a2034', 'gold')
    cv.glow(ell(0.50, 0.50, 0.12, 0.18), '#ffb050', 0.12, 1.0)
    cx = 0.46
    prof = [(0.17, 0.085), (0.20, 0.06), (0.27, 0.055), (0.34, 0.12), (0.44, 0.155), (0.56, 0.14), (0.66, 0.09), (0.72, 0.06), (0.76, 0.085), (0.79, 0.09)]
    vm = poly([(cx - w, y) for y, w in prof] + [(cx + w, y) for y, w in prof[::-1]])
    cv.shape(vm, rgrad(cx + 0.02, 0.48, 0.20, '#fff4dc', '#d8c4a0'), bevel=0.05, gloss=0.4, shadow=0.45)
    cv.add('#ffc870', vm * blur(ell(cx + 0.03, 0.48, 0.08, 0.14), 0.04) * 0.6)
    cv.over('#c8b08a', union(line(bez((cx - 0.10, 0.40), (cx, 0.46), (cx + 0.06, 0.62)), 0.005), line(bez((cx - 0.12, 0.52), (cx - 0.02, 0.56), (cx + 0.10, 0.50)), 0.004)) * vm * 0.45)
    blk = cube(cv, 0.72, 0.74, 0.20, '#ece8e0', k=(0, 0.12, 0.25), gloss=0.2)
    tex(cv, blk, 0.12, 50)
    cv.shape(line([(0.66, 0.50), (0.80, 0.66)], 0.016), '#b8c0c8', bevel=0.004, gloss=0.8, shadow=0.3)
    cv.shape(line([(0.62, 0.45), (0.68, 0.52)], 0.03), '#8a5a30', bevel=0.008, gloss=0.3, shadow=0.3)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_mica():
    cv, d = med(7114, '#0e1014', '#30363e', '#262a30', 'silver')
    # dark rock with glitter (bottom left)
    rk = blobm(0.27, 0.74, 0.12, 0.09, cv.rng, 0.3, 7)
    cv.shape(rk, '#34343a', bevel=0.02, gloss=0.2, shadow=0.4)
    for (x, y) in ((0.24, 0.72), (0.30, 0.76), (0.27, 0.69)):
        glint(cv, x, y, 0.02)
    # the book of mica
    # the book: a stack of thin silvery-bronze plates, each a little offset
    for i in range(9):
        dy = 0.74 - i * 0.026
        dx = (i % 3 - 1) * 0.008
        pl = poly([(0.30 + dx, dy - 0.07), (0.52 + dx, dy - 0.15), (0.74 + dx, dy - 0.07), (0.52 + dx, dy + 0.01)])
        col = mix('#7a7262', '#ece8dc', i / 8.0)
        cv.shape(pl, col, bevel=0.006, shadow=0.25 if i == 0 else 0.12, outline=0.5, gloss=0.6, ow=0.006)
    T = poly([(0.30, 0.46), (0.52, 0.38), (0.74, 0.46), (0.52, 0.54)])
    cv.add('#ffffff', T * blur(line([(0.40, 0.48), (0.62, 0.42)], 0.03), 0.02) * 0.6)
    # a peeling sheet and one held up against the light
    cv.shape(poly([(0.30, 0.45), (0.40, 0.36), (0.50, 0.34), (0.42, 0.44)]), '#e0d6bc', bevel=0.004, shadow=0.25, outline=0.45, gloss=0.8)
    cv.glow(ell(0.64, 0.24, 0.10), '#fff4d8', 0.08, 0.9)
    shp = [(0.54, 0.12), (0.82, 0.17), (0.78, 0.36), (0.50, 0.31)]
    sh = poly(shp)
    cv.over('#e8d8a8', sh * 0.55)
    cv.add('#ffffff', sh * blur(line([(0.58, 0.16), (0.70, 0.30)], 0.03), 0.02) * 0.5)
    cv.mul(lines([shp + [shp[0]]], 0.012), 0.45)
    cv.add('#ffffff', lines([(shp[0], shp[1]), (shp[0], shp[3])], 0.006) * 0.9)
    glint(cv, 0.60, 0.17, 0.045)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_oysters():
    cv, d = med(7115, '#0c140e', '#24382a', '#1e3426', 'silver')

    def weed():
        for (p0, p1, p2, col) in (((0.14, 0.80), (0.40, 0.70), (0.86, 0.82), '#5a5a24'), ((0.12, 0.40), (0.50, 0.52), (0.88, 0.34), '#4a4a20'),
                                  ((0.30, 0.90), (0.60, 0.60), (0.90, 0.62), '#6a6430')):
            cv.shape(blade(bez(p0, p1, p2), 0.05, 0.02), col, bevel=0.01, gloss=0.6, shadow=0.2)
    clipped(cv, d, weed)
    # closed shells
    for (x, y, rx, ry, a) in ((0.76, 0.34, 0.09, 0.06, 20), (0.26, 0.76, 0.10, 0.065, -15)):
        m = rot(blobm(x, y, rx, ry, cv.rng, 0.2, 9), a, x, y)
        cv.shape(m, '#7c7a72', bevel=0.02, gloss=0.2, shadow=0.4)
        cv.mul(union(ring(x - rx * 0.4, y, rx * 0.8, ry * 0.7, 0.005), ring(x - rx * 0.5, y, rx * 0.5, ry * 0.45, 0.005)) * m, 0.35)
    # upper valve standing open behind
    up = rot(blobm(0.42, 0.36, 0.19, 0.12, cv.rng, 0.15, 10), 18, 0.42, 0.36)
    cv.shape(up, '#6e6c66', bevel=0.02, gloss=0.2, shadow=0.35)
    cv.shape(rot(ell(0.43, 0.37, 0.15, 0.085), 18, 0.42, 0.36), rgrad(0.40, 0.33, 0.16, '#f6f2ff', '#a8b4c8'), bevel=0.02, depth=-0.8, shadow=0, outline=0.3, gloss=0.4)
    # lower valve with flesh
    lo = blobm(0.52, 0.61, 0.29, 0.18, cv.rng, 0.22, 18)
    cv.shape(lo, '#7c7a70', bevel=0.03, gloss=0.2, shadow=0.45)
    tex(cv, lo, 0.4, 40, 2)
    cv.mul(union(ring(0.52, 0.61, 0.25, 0.155, 0.006), ring(0.52, 0.62, 0.27, 0.17, 0.006)) * lo, 0.35)
    cv.shape(ell(0.51, 0.59, 0.20, 0.12), rgrad(0.46, 0.55, 0.22, '#fbf6ff', '#a4b8c4'), bevel=0.03, depth=-0.8, shadow=0, outline=0.4, gloss=0.5)
    cv.add('#ff9ad8', ell(0.62, 0.62, 0.06, 0.03, soft=3.0) * 0.2)
    cv.add('#80ffe0', ell(0.38, 0.56, 0.05, 0.03, soft=3.0) * 0.2)
    fl = blobm(0.50, 0.59, 0.165, 0.095, cv.rng, 0.15, 14)
    cv.shape(fl, '#cfc4a4', bevel=0.045, gloss=0.9, shadow=0.15)
    cv.over('#5a5244', ring(0.50, 0.59, 0.15, 0.084, 0.018) * fl * 0.75)
    cv.over('#8a8270', ell(0.53, 0.60, 0.05, 0.035, soft=2.0) * 0.5)
    glint(cv, 0.45, 0.55, 0.035)
    glint(cv, 0.58, 0.61, 0.02)
    return fin(cv, 'steel', vig=0.15)


def coral_branch(cv, x, y, ang, L, w, depth, rng, col):
    """Branching coral: returns list of segments [(p0, p1, w)]."""
    segs = []

    def grow(x, y, ang, L, w, k):
        a = math.radians(ang)
        ex, ey = x + math.cos(a) * L, y - math.sin(a) * L
        mx, my = (x + ex) / 2 + (rng.random() - 0.5) * L * 0.25, (y + ey) / 2
        segs.append(([(x, y), (mx, my), (ex, ey)], w))
        if k > 0:
            grow(ex, ey, ang + 22 + rng.random() * 14, L * 0.72, w * 0.74, k - 1)
            grow(ex, ey, ang - 22 - rng.random() * 14, L * 0.68, w * 0.74, k - 1)
    grow(x, y, ang, L, w, depth)
    m = Z()
    for pts, ww in segs:
        m = union(m, line(pts, ww))
    cv.shape(m, col, bevel=0.012, gloss=0.8, shadow=0.4)
    return m


def hz_bonus_red_coral():
    cv, d = med(7116, '#060c1c', '#183060', '#0e2a5e', 'gold')
    ca = np.abs(np.sin(noise(cv.rng, 6, 3) * 24))
    cv.add('#5aa8ff', d * np.clip(0.12 - ca, 0, 1) * 4)
    coral_branch(cv, 0.42, 0.80, 92, 0.18, 0.055, 3, cv.rng, '#d01c28')
    # string of beads
    pts = bez((0.56, 0.86), (0.86, 0.80), (0.78, 0.40), 14)
    cv.shape(line(pts, 0.006), '#e8dcc0', bevel=0, shadow=0.2, outline=0.3)
    for (x, y) in pts[1:]:
        cv.shape(ell(x, y, 0.030), '#c41822', bevel=0.018, gloss=0.9, shadow=0.35, outline=0.5)
    return fin(cv, 'steel', vig=0.15)


def hz_bonus_sturgeon():
    cv, d = med(7117, '#08141c', '#20405a', '#1c3448', 'cyan')
    ca = np.abs(np.sin(noise(cv.rng, 5, 3) * 20))
    cv.add('#5ab8e0', d * np.clip(0.10 - ca, 0, 1) * 3)
    sturgeon(cv, 0.49, 0.45, 0.74, ang=4, d=-1)
    cv.shape(ell(0.52, 0.79, 0.15, 0.05), '#e8ecf0', bevel=0.02, gloss=0.7, shadow=0.4)
    cav = ell(0.52, 0.775, 0.11, 0.045) * band(-1, 0.79)
    cv.shape(cav, '#18181c', bevel=0.02, gloss=0.4, shadow=0, outline=0.4)
    specks(cv, cav, 40, 0.004, '#8a96a8', 0.9)
    return fin(cv, 'steel', vig=0.15)


# ============================================================== buildings, part A
def hanok_roof(cv, x0, x1, eave, ridge, col='#3a3e46'):
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    bot = [(x, eave - 0.05 * ((x - xm) / hw) ** 4) for x in np.linspace(x0, x1, 17)]
    top = [(x1 - hw * 0.10, eave - 0.07), (xm + hw * 0.62, ridge + 0.03), (xm + hw * 0.55, ridge),
           (xm - hw * 0.55, ridge), (xm - hw * 0.62, ridge + 0.03), (x0 + hw * 0.10, eave - 0.07)]
    m = poly(bot + top)
    cv.shape(m, col, bevel=0.02, shadow=0.35, gloss=0.3)
    st = Z()
    for x in np.arange(x0 + 0.02, x1, 0.035):
        st = union(st, line([(x, ridge), (x, eave)], mw(0.008, 0.005)))
    cv.mul(st * m, 0.3)
    rg = line([(xm - hw * 0.62, ridge - 0.005), (xm - hw * 0.55, ridge), (xm + hw * 0.55, ridge), (xm + hw * 0.62, ridge - 0.005)], 0.03)
    cv.shape(rg, darken(col, 0.25), bevel=0.008, shadow=0.2, gloss=0.4)
    return m


def hz_red_ginseng_steamery():
    cv = Canvas(7201)
    K.sky(cv, 'dawn', horizon=0.62, clouds=0.25)
    K.hills(cv, 0.50, '#4a6a52', amp=0.05)
    K.land(cv, '#9a7a52', 0.64)
    cv.shape(rect(0.15, 0.34, 0.85, 0.72), '#ece4d0', bevel=0.01, shadow=0.3)
    cv.shape(rect(0.26, 0.40, 0.74, 0.72), '#24180f', bevel=0, shadow=0, outline=0.4)
    cv.glow(ell(0.50, 0.68, 0.14, 0.05), '#ff8a2c', 0.05, 0.9)
    cv.shape(rect(0.34, 0.61, 0.66, 0.72), '#8a5a3a', bevel=0.01, shadow=0.2)
    cv.shape(ell(0.50, 0.685, 0.05, 0.028) * band(-1, 0.71), '#ffb03a', bevel=0, shadow=0, outline=0.3)
    caul = union(ell(0.50, 0.555, 0.15, 0.085) * band(0.555, 1), ell(0.50, 0.555, 0.16, 0.028))
    cv.shape(caul, '#2c2c32', bevel=0.03, gloss=0.6, shadow=0.3)
    cv.shape(ell(0.50, 0.545, 0.13, 0.022), '#5a5a60', bevel=0.01, shadow=0, outline=0.4, gloss=0.5)
    for x in (0.165, 0.255, 0.745, 0.835):
        cv.shape(rect(x - 0.016, 0.34, x + 0.016, 0.73), '#5a3a24', bevel=0.008, shadow=0.2)
    hanok_roof(cv, 0.05, 0.95, 0.38, 0.17)
    K.puff(cv, 0.50, 0.50, 0.065, 5, '#f6f4f0', drift=(0.03, -0.045), a=0.7)
    # drying trays with red roots
    for (tx, ty, sd) in ((0.27, 0.83, 1), (0.73, 0.86, 2)):
        cv.shape(lines([((tx - 0.10, ty), (tx - 0.11, ty + 0.07)), ((tx + 0.10, ty), (tx + 0.11, ty + 0.07))], 0.016), '#5a4028', bevel=0.004, shadow=0.2)
        tm = ell(tx, ty, 0.17, 0.055)
        cv.shape(tm, '#cdaa5c', bevel=0.012, gloss=0.2, shadow=0.35)
        cv.mul(union(ring(tx, ty, 0.12, 0.038, 0.006), ring(tx, ty, 0.07, 0.022, 0.006)) * tm, 0.3)
        rr = np.random.default_rng(sd)
        for k in range(5):
            x = tx - 0.11 + k * 0.055
            y = ty - 0.012 + (rr.random() - 0.5) * 0.02
            cv.shape(lensm(x, y, 0.09, 0.03, 70 + rr.random() * 40, p=0.6), '#b23c24', bevel=0.01, gloss=0.5, shadow=0.25)
    return fin(cv, 'bronze')


def hz_sandalwood_carvers():
    cv = Canvas(7202)
    K.interior(cv, '#2a1a10', '#8a5a30', 0.62, 0.36)
    cv.shape(rect(XMIN, 0.06, 0.07, 0.72), '#4a2e1a', bevel=0.01)
    cv.over(vgrad('#7a5030', '#3a2414', 0.70, 1.0), band(0.70, 1.01))
    mat = ell(0.48, 0.82, 0.42, 0.09)
    cv.shape(mat, '#b89a5a', bevel=0.01, shadow=0.2, gloss=0.1)
    cv.mul(mat * (np.sin(XN * 120) > 0.6), 0.15)
    seated(cv, 0.29, 0.81, 0.56, d=1, body='#f2eee2', legs='#e2d8c4', skin='#8a5434', hair='#1a1410', hand=(0.50, 0.58), hand2=(0.47, 0.66))
    cv.shape(line([(0.50, 0.58), (0.56, 0.54)], 0.014), '#c8ccd2', bevel=0.003, shadow=0.2, outline=0.4)
    # carved box
    bc = '#c8883a'
    cv.shape(rect(0.52, 0.60, 0.80, 0.80), bc, bevel=0.015, gloss=0.3, shadow=0.45)
    cv.shape(poly([(0.52, 0.60), (0.80, 0.60), (0.84, 0.54), (0.56, 0.54)]), lighten(bc, 0.2), bevel=0.01, gloss=0.4, shadow=0)
    cv.shape(rect(0.80, 0.54, 0.84, 0.74) * poly([(0.80, 0.60), (0.84, 0.54), (0.84, 0.74), (0.80, 0.80)]), darken(bc, 0.3), bevel=0.004, shadow=0, outline=0.3)
    cv.mul(union(ring(0.66, 0.70, 0.06, 0.06, 0.008), rect(0.55, 0.63, 0.77, 0.77) - rect(0.565, 0.645, 0.755, 0.755)), 0.35)
    cv.shape(star(0.66, 0.70, 0.045, 8, 0.5), lighten(bc, 0.15), bevel=0.008, shadow=0, outline=0.35)
    cv.mul(ring(0.70, 0.57, 0.06, 0.018, 0.006), 0.3)
    # small carved elephant
    ex, eb = 0.835, 0.82
    em = union(ell(ex, eb - 0.07, 0.055, 0.04), ell(ex - 0.05, eb - 0.085, 0.03), line([(ex - 0.07, eb - 0.08), (ex - 0.085, eb - 0.03)], 0.016),
               rects([(ex - 0.045, eb - 0.05, ex - 0.03, eb), (ex + 0.025, eb - 0.05, ex + 0.04, eb)]))
    cv.shape(em, '#d4964a', bevel=0.01, gloss=0.4, shadow=0.4)
    cv.shape(ell(ex - 0.04, eb - 0.085, 0.022, 0.028), '#b87a38', bevel=0.005, shadow=0, outline=0.3)
    sv = []
    for k in range(9):
        x = 0.40 + cv.rng.random() * 0.36
        y = 0.83 + cv.rng.random() * 0.08
        sv.append(arc(x, y, 0.015, 0.01, 180, 470, mw(0.009, 0.006)))
    cv.shape(union(*sv), '#f4e2b8', bevel=0, shadow=0.15, outline=0.3, ow=0.004)
    return fin(cv, 'bronze')


def hz_attar_distillery():
    cv = Canvas(7203)
    K.sky(cv, 'dusk', horizon=0.62, clouds=0.2)
    K.land(cv, '#8a6a48', 0.60)
    xs = (0.20, 0.44, 0.68)
    for x in xs:
        cv.shape(ell(x, 0.45, 0.105, 0.095), '#c86a32', bevel=0.04, depth=1.5, gloss=0.7, shadow=0.3)
        cv.shape(ell(x, 0.355, 0.04, 0.018), '#a87048', bevel=0.008, shadow=0, outline=0.4)
    fm = rrect(XMIN - 0.05 if WIDE else 0.06, 0.49, XMAX + 0.05 if WIDE else 0.94, 0.68, 0.03)
    cv.shape(fm, '#b47a4a', bevel=0.02, gloss=0.1, shadow=0.35)
    tex(cv, fm, 0.18, 30)
    for x in xs:
        mo = union(ell(x, 0.62, 0.045, 0.035), rect(x - 0.045, 0.62, x + 0.045, 0.68))
        cv.shape(mo, '#2a1208', bevel=0, shadow=0, outline=0.4)
        cv.glow(mo, '#ff8a20', 0.03, 0.9)
        K.flame(cv, x, 0.68, 0.07, glow=False)
    # bamboo pipes to receivers in the trough
    cv.shape(rect(0.08, 0.72, 0.94, 0.82), '#8a8278', bevel=0.012, shadow=0.3)
    cv.shape(rect(0.10, 0.725, 0.92, 0.75), '#3a5a6a', bevel=0, shadow=0, outline=0.3, gloss=0.4)
    for x in xs:
        cv.shape(line([(x + 0.02, 0.37), (x + 0.09, 0.42), (x + 0.12, 0.66)], 0.018), '#ccb466', bevel=0.005, shadow=0.25, gloss=0.4)
        rx = x + 0.12
        cv.shape(union(ell(rx, 0.71, 0.045, 0.045), rect(rx - 0.012, 0.64, rx + 0.012, 0.68)), '#d07a3a', bevel=0.015, gloss=0.7, shadow=0.3)
    # baskets of rose petals
    for (bx, bb) in ((0.20, 0.93), (0.80, 0.93)):
        hm = ell(bx, bb - 0.09, 0.13 * 0.46 * 2, 0.06) * band(-1, bb - 0.085)
        basket(cv, bx, bb, 0.24, 0.09, '#b8904a', heap='#c41838')
        specks(cv, hm, 18, 0.008, '#ff6a8a', 0.9)
    if WIDE:
        K.tree(cv, -0.12, 0.62, 0.36, 'round', '#3a6a3a')
        K.tree(cv, 1.12, 0.62, 0.32, 'round', '#3a6a3a')
    return fin(cv, 'bronze')


def hz_quinine_works():
    cv = Canvas(7204)
    K.sky(cv, 'sepia', horizon=0.84, clouds=0.3)
    K.land(cv, '#7a6a50', 0.84)
    cv.shape(rect(0.77, 0.10, 0.87, 0.84), '#a84a2c', bevel=0.012, shadow=0.3)
    cv.shape(rect(0.76, 0.09, 0.88, 0.13), '#7a3420', bevel=0.006, shadow=0)
    K.puff(cv, 0.80, 0.07, 0.07, 5, '#cfc8bc', drift=(-0.06, -0.006), a=0.8)
    bm = rect(0.10, 0.42, 0.72, 0.85)
    cv.shape(bm, '#a8502e', bevel=0.012, shadow=0.35)
    br = Z()
    for k in range(18):
        y = 0.43 + k * 0.024
        br = union(br, line([(0.10, y), (0.72, y)], 0.003))
    cv.mul(br * bm, 0.3)
    cv.shape(poly([(0.06, 0.43), (0.41, 0.22), (0.76, 0.43)]), '#4a505c', bevel=0.02, shadow=0.3, gloss=0.3)
    for x in (0.17, 0.62):
        w = union(rect(x - 0.035, 0.50, x + 0.035, 0.60), ell(x, 0.50, 0.035))
        cv.shape(w, '#ffd890', bevel=0.004, shadow=0, outline=0.5, gloss=0.4)
    dm = union(rect(0.27, 0.56, 0.55, 0.85), ell(0.41, 0.56, 0.14, 0.07))
    cv.shape(dm, '#2c1a12', bevel=0, shadow=0, outline=0.5)
    cv.over('#ffb060', dm * blur(ell(0.38, 0.72, 0.1), 0.05) * 0.4)
    cyl(cv, 0.35, 0.84, 0.13, 0.12, '#c8743a', top='#5a2a14', er=0.3)
    cv.shape(rect(0.42, 0.62, 0.54, 0.635), '#6a4a30', bevel=0.003, shadow=0.2)
    for x in (0.445, 0.495):
        cv.shape(rrect(x - 0.02, 0.555, x + 0.02, 0.62, 0.008), '#cfe6ee', bevel=0.008, shadow=0.2, gloss=0.5)
        cv.shape(rect(x - 0.015, 0.585, x + 0.015, 0.615), '#ffffff', bevel=0, shadow=0, outline=0)
    for (x, b, s) in ((0.62, 0.92, 0.17), (0.76, 0.93, 0.17), (0.69, 0.80, 0.15)):
        sack(cv, x, b, s, '#b8946a')
        cv.shape(lines([((x - 0.03, b - s * 0.85), (x - 0.05, b - s * 1.1)), ((x + 0.01, b - s * 0.86), (x + 0.03, b - s * 1.12))], 0.016), '#9a4024', bevel=0.004, shadow=0.2)
    return fin(cv, 'bronze')


def cinchona_tree(cv, x, base, s, stripped=False):
    cv.shape(rect(x - s * 0.05, base - s * 0.55, x + s * 0.05, base), '#8a4024', bevel=0.006, shadow=0.2)
    if stripped:
        cv.shape(rect(x - s * 0.035, base - s * 0.40, x + s * 0.03, base - s * 0.08), '#e8c89a', bevel=0.004, shadow=0, outline=0.3)
    cr = union(ell(x, base - s * 0.70, s * 0.30, s * 0.22), ell(x - s * 0.2, base - s * 0.56, s * 0.18, s * 0.14), ell(x + s * 0.2, base - s * 0.57, s * 0.18, s * 0.14))
    cv.shape(cr, '#2f7a3a', bevel=s * 0.08, gloss=0.6, shadow=0.25)
    specks(cv, cr, max(3, int(s * 40)), s * 0.03, '#f08ab0', 0.9)


def hz_cinchona_plantation():
    cv = Canvas(7205)
    K.sky(cv, 'jungle', horizon=0.5, clouds=0.4)
    K.mountains(cv, 0.40, '#7a9a9a', n=4, height=0.18, snow=False)
    cv.over('#e8f4ec', band(0.30, 0.44) * 0.35)
    cols = ['#5f9a4a', '#6aa652', '#5a9446', '#68a44e']
    ys = [0.36, 0.46, 0.57, 0.69]
    for i, y in enumerate(ys):
        prof = y + 0.03 * np.sin(XN * 5 + i)
        m = ndi.gaussian_filter((YN >= prof).astype(np.float32), 1.0)
        cv.over(vgrad(lighten(cols[i], 0.1), darken(cols[i], 0.2), y, y + 0.12), m)
        cv.mul(m * (YN < prof + 0.012), 0.35)
        for x in np.arange(XMIN + 0.04 + 0.04 * i, XMAX, 0.11 - 0.008 * i):
            yy = y + 0.03 * math.sin(x * 5 + i) + 0.005
            cinchona_tree(cv, x, yy + 0.03, 0.10 + 0.03 * i)
        cv.over('#eef6f0', band(y + 0.06, y + 0.10) * 0.12)
        if i == 0:
            bx, bb = 0.74, y + 0.03 * math.sin(0.74 * 5) - 0.005
            cv.shape(rect(bx - 0.09, bb - 0.07, bx + 0.09, bb), '#f2eee4', bevel=0.008, shadow=0.3)
            cv.shape(poly([(bx - 0.12, bb - 0.065), (bx, bb - 0.12), (bx + 0.12, bb - 0.065)]), '#b84a30', bevel=0.01, shadow=0.2)
            cv.shape(rect(bx - 0.07, bb - 0.045, bx + 0.07, bb - 0.01), '#6a4a30', bevel=0, shadow=0, outline=0.3)
    cinchona_tree(cv, 0.22, 0.92, 0.48, stripped=True)
    cv.shape(lines([((0.215, 0.66), (0.17, 0.72)), ((0.225, 0.70), (0.27, 0.78))], 0.016), '#9a4428', bevel=0.004, shadow=0.2)
    person(cv, 0.40, 0.93, 0.36, d=-1, shirt='#f0ece0', pants='#6a5a44', skin='#9a6a44', hair='#1e1612', arm=(80, 100), arm2=(60, 80), hat=('cone', '#d8c07a'))
    basket(cv, 0.62, 0.93, 0.18, 0.09, '#b08848', heap='#9a4024', heapk=0.7)
    return fin(cv, 'bronze')


def hz_camphor_still():
    cv = Canvas(7206)
    cv.fill(vgrad('#9ab8a0', '#c8d8b8', 0, 0.5))
    n = noise(cv.rng, 8, 3)
    canopy = np.clip((0.64 - YN) * 6 + (n - 0.5) * 3, 0, 1) * (YN < 0.66)
    cv.over(vgrad('#1e3a24', '#2f5a34', 0, 0.6), canopy)
    for x in (0.06, 0.94, XMIN + 0.08, XMAX - 0.08):
        cv.shape(rect(x - 0.025, 0.10, x + 0.025, 0.66), '#3a2e24', bevel=0.008, shadow=0.2)
    K.land(cv, '#6a5a3a', 0.64)
    cv.shape(poly([(0.06, 0.36), (0.50, 0.15), (0.94, 0.36), (0.94, 0.40), (0.50, 0.20), (0.06, 0.40)]), '#7a5a34', bevel=0.012, shadow=0.35)
    cv.shape(poly([(0.10, 0.37), (0.50, 0.18), (0.90, 0.37)]), '#8a6a3c', bevel=0.012, shadow=0.2)
    cv.mul(poly([(0.10, 0.37), (0.50, 0.18), (0.90, 0.37)]) * (np.sin(XN * 90) > 0.5), 0.2)
    for x in (0.16, 0.84):
        cv.shape(line([(x, 0.36), (x + 0.01, 0.80)], 0.03), '#5a4028', bevel=0.008, shadow=0.25)
    # furnace, tub, cooling pot
    fu = ell(0.44, 0.80, 0.17, 0.17) * band(-1, 0.80)
    cv.shape(fu, '#9a5a34', bevel=0.04, gloss=0.2, shadow=0.35)
    mo = ell(0.44, 0.78, 0.05, 0.04) * band(-1, 0.80)
    cv.shape(mo, '#2a1006', bevel=0, shadow=0, outline=0.3)
    cv.glow(mo, '#ff7a20', 0.03, 1.0)
    barrel(cv, 0.44, 0.64, 0.20, 0.17, '#7a5a3a', hoop='#3a2a1a')
    cv.shape(ell(0.44, 0.47, 0.11, 0.09) * band(-1, 0.475), '#b0603a', bevel=0.03, gloss=0.4, shadow=0.3)
    cv.shape(ell(0.44, 0.38, 0.02), '#8a4a2a', bevel=0.006, shadow=0, outline=0.4)
    smoke(cv, bez((0.30, 0.72), (0.24, 0.55), (0.30, 0.40)), 0.04, '#d8d8d0', 0.5)
    smoke(cv, bez((0.58, 0.70), (0.66, 0.52), (0.60, 0.38)), 0.035, '#d8d8d0', 0.45)
    # basket of white crystals and scraper
    hm = ell(0.72, 0.775, 0.09, 0.05) * band(-1, 0.78)
    basket(cv, 0.72, 0.86, 0.20, 0.08, '#b08a4a', heap='#f4f6f8')
    specks(cv, hm, 14, 0.006, '#ffffff', 1.0)
    cv.shape(line([(0.78, 0.70), (0.88, 0.58)], 0.016), '#6a4a2a', bevel=0.004, shadow=0.2)
    # felled log in front
    lm = union(rect(XMIN if WIDE else 0.04, 0.85, 0.56, 0.95), ell(0.04, 0.90, 0.02, 0.05))
    cv.shape(lm, '#6a5a4a', bevel=0.03, gloss=0.2, shadow=0.4)
    cv.mul(lines([((0.06, 0.875), (0.54, 0.872)), ((0.06, 0.91), (0.54, 0.915))], 0.005) * lm, 0.35)
    cv.shape(ell(0.56, 0.90, 0.035, 0.052), '#e8d0a0', bevel=0.008, shadow=0, outline=0.5)
    cv.mul(ring(0.56, 0.90, 0.018, 0.028, 0.005), 0.3)
    return fin(cv, 'bronze')


# ============================================================== buildings, part B
def brickwall(cv, y0, y1, col='#8a3e2c'):
    m = band(y0, y1)
    cv.over(vgrad(lighten(col, 0.05), darken(col, 0.2), y0, y1), m)
    bl = Z()
    for k, y in enumerate(np.arange(y0, y1, 0.03)):
        bl = union(bl, band(y, y + 0.004, soft=0.4))
    cv.mul(bl * m, 0.35)
    tex(cv, m, 0.15, 50)


def hz_celluloid_works():
    cv = Canvas(7207)
    brickwall(cv, -0.01, 0.68)
    for x in (0.18, 0.82, -0.12, 1.12):
        w = union(rect(x - 0.08, 0.10, x + 0.08, 0.40), ell(x, 0.10, 0.08, 0.06))
        cv.shape(w, vgrad('#d8ecf4', '#9ab8c8', 0.05, 0.40), bevel=0.006, shadow=0, outline=0.5, gloss=0.3)
        cv.mul(union(line([(x, 0.05), (x, 0.40)], 0.008), line([(x - 0.08, 0.24), (x + 0.08, 0.24)], 0.008)) * w, 0.6)
    cv.over(vgrad('#6a6660', '#3a3834', 0.66, 1.0), band(0.66, 1.01))
    for x in (0.22, 0.78):
        cv.shape(rect(x - 0.03, 0.22, x + 0.03, 0.66), '#2f4a40', bevel=0.012, gloss=0.4, shadow=0.35)
    for y in (0.30, 0.40):
        rm = rrect(0.20, y - 0.042, 0.80, y + 0.042, 0.02)
        cv.shape(rm, vgrad('#f0f4f8', '#6a7682', y - 0.042, y + 0.042), bevel=0.012, gloss=0.8, shadow=0.35)
    cv.shape(K.gear(0.86, 0.30, 0.06, 9), '#3a5a4e', bevel=0.012, gloss=0.4)
    sh = poly([(0.26, 0.43), (0.74, 0.43), (0.88, 0.70), (0.12, 0.70)])
    cv.over('#f2e6c4', sh * 0.85)
    cv.add('#ffffff', sh * (np.sin((XN - 0.5) * 30 + YN * 8) > 0.85) * 0.25)
    cv.mul(sh * band(0.43, 0.47), 0.25)
    # bench
    cv.shape(rect(XMIN if WIDE else 0.04, 0.70, XMAX if WIDE else 0.96, 0.76), '#7a5434', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(XMIN if WIDE else 0.04, 0.76, XMAX if WIDE else 0.96, 1.01), '#4a3220', bevel=0.01, shadow=0)
    # rack of combs
    cv.shape(rect(0.10, 0.52, 0.36, 0.55), '#6a4a2a', bevel=0.004, shadow=0.25)
    for k, (x, col) in enumerate(((0.15, '#c87a2a'), (0.23, '#f0e2bc'), (0.31, '#8a4a1e'))):
        cm = rect(x - 0.035, 0.55, x + 0.035, 0.68)
        cm = sub(cm, union(*[rect(x - 0.03 + i * 0.012, 0.59, x - 0.025 + i * 0.012, 0.69) for i in range(6)]))
        cv.shape(cm, col, bevel=0.006, gloss=0.6, shadow=0.3)
    # billiard balls
    for (x, y, col) in ((0.47, 0.68, '#f4f0e4'), (0.56, 0.69, '#c81c1c'), (0.515, 0.64, '#f4f0e4')):
        cv.shape(ell(x, y, 0.045), col, bevel=0.03, depth=1.5, gloss=0.9, shadow=0.4)
    # film reel
    rx, ry = 0.76, 0.62
    cv.shape(ell(rx, ry, 0.10), '#c8ccd2', bevel=0.012, gloss=0.6, shadow=0.4)
    cv.shape(ell(rx, ry, 0.075), '#2a2420', bevel=0.01, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(union(*[ell(rx + 0.045 * math.cos(a), ry + 0.045 * math.sin(a), 0.016) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]), '#8a8e94', bevel=0.004, shadow=0, outline=0.3)
    cv.shape(ell(rx, ry, 0.016), '#c8ccd2', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(line(bez((rx + 0.07, ry + 0.05), (0.88, 0.72), (0.92, 0.74)), 0.026), '#3a2e24', bevel=0.004, shadow=0.2)
    return fin(cv, 'steel')


def hz_cork_workshop():
    cv = Canvas(7208)
    cv.fill(vgrad('#e8c27a', '#b88a4a', 0, 0.72))
    tex(cv, band(0, 0.72), 0.1, 20)
    win = rect(0.10, 0.10, 0.34, 0.38)
    cv.shape(win, vgrad('#fff6d8', '#ffe2a0', 0.1, 0.38), bevel=0.006, shadow=0, outline=0.6)
    cv.mul(union(line([(0.22, 0.10), (0.22, 0.38)], 0.012), line([(0.10, 0.24), (0.34, 0.24)], 0.012)) * win, 0.7)
    cv.add('#fff0c0', poly([(0.10, 0.38), (0.34, 0.38), (0.80, 0.86), (0.40, 0.92)]) * 0.18)
    cv.over(vgrad('#9a7448', '#6a4a2c', 0.72, 1.0), band(0.72, 1.01))
    # shelf of green bottles
    cv.shape(rect(0.48, 0.30, 0.92, 0.325), '#6a4a2a', bevel=0.004, shadow=0.3)
    for x in np.linspace(0.53, 0.87, 5):
        bm = union(rrect(x - 0.026, 0.19, x + 0.026, 0.30, 0.012), rect(x - 0.009, 0.14, x + 0.009, 0.20))
        cv.shape(bm, '#1f6a34', bevel=0.012, gloss=0.8, shadow=0.3)
        cv.shape(rect(x - 0.011, 0.13, x + 0.011, 0.15), '#c8945a', bevel=0, shadow=0, outline=0.3)
    # stacks of cork boards (left)
    for i in range(6):
        y = 0.86 - i * 0.065
        bm = rrect(0.06 + (i % 2) * 0.01, y - 0.06, 0.36 + (i % 2) * 0.01, y, 0.015)
        cv.shape(bm, '#d49a5a', bevel=0.012, gloss=0.2, shadow=0.3)
        cv.over('#6a645a', bm * band(y - 0.06, y - 0.042) * 0.9)
        specks(cv, bm, 8, 0.005, '#8a5a30', 0.6)
    # craftsman behind the bench
    hand = person(cv, 0.70, 0.98, 0.56, d=-1, shirt='#f2ece0', pants='#4a3a2c', skin='#c08a62', hair='#2a1e16', arm=(70, 100), arm2=(40, 90), hat=('helmet', '#3a3a3a'))
    cv.shape(rect(0.40, 0.62, 0.94, 0.68), '#8a6038', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(0.42, 0.68, 0.46, 0.84), '#6a4428', bevel=0.004, shadow=0.2)
    cv.shape(rect(0.88, 0.68, 0.92, 0.84), '#6a4428', bevel=0.004, shadow=0.2)
    cv.shape(rrect(0.46, 0.585, 0.66, 0.625, 0.01), '#d49a5a', bevel=0.008, shadow=0.25)
    if hand:
        cv.shape(poly([(hand[0] - 0.01, hand[1]), (hand[0] - 0.12, hand[1] + 0.02), (hand[0] - 0.12, hand[1] + 0.05), (hand[0] - 0.01, hand[1] + 0.03)]), '#dfe4ea', bevel=0.006, gloss=0.8, shadow=0.2)
    hm = ell(0.56, 0.835, 0.12, 0.06) * band(-1, 0.84)
    basket(cv, 0.56, 0.93, 0.26, 0.09, '#a87c3a', heap='#c89458')
    sm = Z()
    for k in range(9):
        x = 0.47 + (k % 5) * 0.04 + (k // 5) * 0.02
        y = 0.81 + (k // 5) * 0.025
        sm = union(sm, ell(x, y, 0.014, 0.009))
    cv.shape(sm * hm, '#e8bc80', bevel=0.003, shadow=0.15, outline=0.45)
    return fin(cv, 'bronze')


def hz_yerba_mill():
    cv = Canvas(7209)
    K.sky(cv, 'noon', horizon=0.70, clouds=0.3)
    for x in (XMIN + 0.05, 0.02, 0.98, XMAX - 0.05):
        K.tree(cv, x, 0.72, 0.30, 'round', '#2f6a30')
    K.land(cv, '#a8502a', 0.70)
    fire = band(0.66, 0.73) * rect(0.14, 0, 0.86, 1)
    cv.glow(fire, '#ff8a2a', 0.04, 0.7)
    for x in (0.26, 0.42, 0.58, 0.74):
        K.flame(cv, x, 0.73, 0.07, glow=False)
    for x in (0.10, 0.90, 0.50):
        cv.shape(line([(x, 0.30), (x, 0.80)], 0.028), '#6a4a2c', bevel=0.008, shadow=0.25)
    lat = Z()
    for k in range(9):
        x = 0.12 + k * 0.095
        lat = union(lat, line([(x, 0.44), (x - 0.03, 0.52)], 0.01))
    lat = union(lat, line([(0.10, 0.46), (0.90, 0.46)], 0.016), line([(0.10, 0.51), (0.90, 0.51)], 0.016))
    cv.shape(lat, '#7a5432', bevel=0.004, shadow=0.25)
    br = Z()
    for k in range(14):
        x = 0.14 + k * 0.053
        br = union(br, ell(x, 0.42 + (k % 2) * 0.01, 0.06, 0.04))
    br = br * band(-1, 0.46)
    cv.shape(br, '#4f9a34', bevel=0.02, gloss=0.4, shadow=0.3)
    specks(cv, br, 60, 0.006, '#8ad050', 0.8)
    specks(cv, br, 40, 0.006, '#2a6a20', 0.8)
    smoke(cv, bez((0.30, 0.64), (0.26, 0.56), (0.32, 0.50)), 0.05, '#e0dcd4', 0.45)
    smoke(cv, bez((0.66, 0.64), (0.72, 0.56), (0.66, 0.50)), 0.05, '#e0dcd4', 0.45)
    rf = poly([(0.02, 0.36), (0.50, 0.10), (0.98, 0.36)])
    cv.shape(rf, '#c09a4e', bevel=0.02, shadow=0.35, gloss=0.2)
    cv.mul(rf * (np.sin((XN - 0.5) * 70 + YN * 20) > 0.6), 0.2)
    cv.mul(rf * band(0.33, 0.36), 0.3)
    cv.shape(rect(0.50, 0.80, 0.92, 0.84), '#7a5432', bevel=0.006, shadow=0.3)
    for x in (0.53, 0.89):
        cv.shape(rect(x - 0.012, 0.84, x + 0.012, 0.92), '#5a3c22', bevel=0.004, shadow=0.2)
    sack(cv, 0.60, 0.81, 0.16, '#c0b882')
    sack(cv, 0.72, 0.81, 0.15, '#b4ae78')
    cv.shape(ell(0.84, 0.77, 0.035, 0.033), '#5a3420', bevel=0.012, gloss=0.5, shadow=0.3)
    cv.shape(ell(0.84, 0.745, 0.025, 0.008), '#7cc040', bevel=0, shadow=0, outline=0.3)
    cv.shape(line([(0.85, 0.75), (0.88, 0.69)], 0.01), '#e6eaee', bevel=0.003, gloss=0.8, shadow=0.15)
    return fin(cv, 'bronze')


def hz_betel_vine_house():
    cv = Canvas(7210)
    K.sky(cv, 'jungle', horizon=0.86, clouds=0.3)
    K.land(cv, '#5a4a30', 0.86)
    if WIDE:
        for x in (-0.15, 1.15):
            K.tree(cv, x, 0.88, 0.5, 'palm', '#3a8a3a')
    wall = rect(XMIN, 0.30, XMAX, 0.87)
    cv.shape(wall, '#c8aa6a', bevel=0.01, shadow=0.3)
    gr = Z()
    for x in np.arange(XMIN, XMAX, 0.05):
        gr = union(gr, line([(x, 0.30), (x, 0.87)], 0.005))
    for y in np.arange(0.32, 0.87, 0.05):
        gr = union(gr, line([(XMIN, y), (XMAX, y)], 0.005))
    cv.mul(gr * wall, 0.3)
    # doorway with the green interior
    dm = rect(0.16, 0.38, 0.54, 0.87)
    cv.flat(dm, vgrad('#2a5a26', '#0e2410', 0.38, 0.87))
    cv.glow(ell(0.35, 0.42, 0.15, 0.05), '#a8f080', 0.06, 0.4)
    for i, x in enumerate((0.21, 0.29, 0.37, 0.45, 0.51)):
        k = 1.0 - 0.15 * abs(x - 0.35) / 0.15
        pm = line([(x, 0.40), (x, 0.87)], 0.014) * dm
        cv.shape(pm, '#c8b878', bevel=0.003, shadow=0.1, outline=0.3)
        lm = Z()
        for j in range(7):
            y = 0.44 + j * 0.065
            sgn = 1 if (j + i) % 2 else -1
            lm = union(lm, heartm(x + sgn * 0.025, y, 0.06, sgn * 40))
        cv.shape(lm * dm, mix('#2f8a2a', '#6ad04a', k * 0.6), bevel=0.01, gloss=0.5, shadow=0.15, outline=0.35)
    cv.shape(sub(rect(0.14, 0.36, 0.56, 0.87), dm), '#8a6a3a', bevel=0.008, shadow=0.2)
    rf = rect(XMIN, 0.14, XMAX, 0.34)
    cv.shape(union(rf, poly([(XMIN, 0.34), (XMAX, 0.34), (XMAX, 0.37), (XMIN, 0.37)])), '#a88a52', bevel=0.02, shadow=0.35, gloss=0.1)
    cv.mul(rf * (np.sin(XN * 110 + noise(cv.rng, 10, 2) * 4) > 0.5), 0.2)
    # the grower with a basket of leaves on the head
    person(cv, 0.72, 0.92, 0.44, d=1, shirt='#e8e0cc', pants='#c84a2a', skin='#8a5434', hair='#1a1410', arm=(160, 170), arm2=(150, 175), stride=0.10)
    hm = ell(0.725, 0.47, 0.11, 0.06) * band(-1, 0.48)
    basket(cv, 0.725, 0.54, 0.22, 0.06, '#b8904a', heap='#4ab43a', heapk=0.9)
    lm = Z()
    for j in range(5):
        lm = union(lm, heartm(0.65 + j * 0.037, 0.45 + (j % 2) * 0.02, 0.05, (j - 2) * 25))
    cv.shape(lm, '#5ac03e', bevel=0.008, gloss=0.5, shadow=0.15, outline=0.4)
    return fin(cv, 'bronze')


def hz_ultramarine_grinder():
    cv = Canvas(7211)
    cv.fill(vgrad('#3a2c24', '#5a4434', 0, 0.24))
    cv.glow(ell(0.80, 0.10, 0.12, 0.08), '#ffe0a0', 0.06, 0.5)
    tb = band(0.22, 1.01)
    cv.over(vgrad('#9a6a40', '#6a4426', 0.22, 1.0), tb)
    cv.mul(tb * (np.sin(YN * 140 + noise(cv.rng, 4, 2) * 10) > 0.6), 0.12)
    cv.mul(band(0.22, 0.24), 0.5)
    sl = poly([(0.10, 0.42), (0.58, 0.38), (0.62, 0.74), (0.08, 0.78)])
    cv.shape(sl, '#6a4448', bevel=0.02, gloss=0.4, shadow=0.45)
    specks(cv, sl, 60, 0.004, '#9a7a78', 0.5)
    pw = union(ell(0.30, 0.60, 0.15, 0.08), ell(0.42, 0.66, 0.07, 0.035))
    cv.shape(pw, '#1f3cc8', bevel=0.03, gloss=0.2, shadow=0.15)
    specks(cv, pw, 40, 0.005, '#4a6af0', 0.8)
    mu = union(poly([(0.36, 0.56), (0.44, 0.38), (0.48, 0.38), (0.56, 0.56)]), ell(0.46, 0.56, 0.10, 0.03), ell(0.46, 0.37, 0.035, 0.03))
    cv.shape(mu, '#8a7a72', bevel=0.03, gloss=0.5, shadow=0.4)
    cv.over('#2a46d0', ell(0.46, 0.56, 0.10, 0.03) * 0.7)
    # bowl with resin dough in blue liquid
    bw = ell(0.76, 0.48, 0.15, 0.12) * band(0.47, 1)
    cv.shape(union(bw, ell(0.76, 0.47, 0.15, 0.05)), '#e8dcc4', bevel=0.03, gloss=0.5, shadow=0.45)
    cv.shape(ell(0.76, 0.47, 0.125, 0.038), '#2a4ad8', bevel=0.01, shadow=0, outline=0.4, gloss=0.6)
    cv.shape(ell(0.75, 0.46, 0.06, 0.035), '#c8a050', bevel=0.02, gloss=0.6, shadow=0.15)
    cv.over('#3a5ae0', ell(0.75, 0.48, 0.06, 0.015) * 0.6)
    for (x, y) in ((0.30, 0.87), (0.52, 0.88), (0.74, 0.85)):
        sm = ell(x, y, 0.085, 0.05)
        cv.shape(sm, '#2a2a3a', bevel=0.02, gloss=0.6, shadow=0.4)
        cv.shape(ell(x, y - 0.004, 0.065, 0.035), '#1c48ff', bevel=0.02, gloss=0.5, shadow=0, outline=0.4)
        cv.add('#7a9aff', ell(x - 0.02, y - 0.015, 0.02, 0.01, soft=2.0) * 0.6)
    return fin(cv, 'bronze')


def hz_sar_i_sang_lapis_mines():
    cv = Canvas(7212)
    cv.fill(vgrad('#4a5a8a', '#f2c48a', 0, 0.55))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffe0b8', np.clip((n - 0.55) * 2.4, 0, 1) * 0.3 * (YN < 0.5))
    K.mountains(cv, 0.52, '#8c8aa0', n=5, height=0.24, snow=True)
    cv.over('#f2c48a', band(0.30, 0.56) * 0.25)
    # the near cliff
    K.hills(cv, 0.56, '#8a7e70', amp=0.05)
    pk = [(-0.12, 0.30), (-0.04, 0.34), (0.06, 0.22), (0.14, 0.27), (0.24, 0.14), (0.32, 0.20), (0.42, 0.10), (0.52, 0.18),
          (0.60, 0.15), (0.70, 0.25), (0.78, 0.23), (0.88, 0.37), (0.96, 0.40), (1.06, 0.56), (1.16, 0.62)]
    cl = poly(KS.crest([(XMIN - 0.05, 0.40)] + pk + [(XMAX + 0.05, 0.68)], 31, rough=0.15) + [(XMAX + 0.05, 0.95), (XMIN - 0.05, 0.95)], soft=1.0)
    cv.shape(cl, agrad('#aaa39a', '#746d66', 30), bevel=0.02, gloss=0.05, shadow=0.35, grad=0.1)
    KS.rock_wall(cv, cl, '#a69e94', 31, size=mw(0.14, 0.092), tall=1.7, a=0.85, strata=0.35)
    KS.rock_face(cv, cl, 31, snow=0.170, ribs=1.35)
    noise(cv.rng, 12, 3)
    st = []
    for i, (x, y) in enumerate(pk):
        if i % 2 == 0:
            st.append(bez((x, y + 0.01), (x + 0.03, y + 0.25), (x - 0.02, 0.95), 10))
        else:
            st.append(bez((x, y + 0.01), (x - 0.04, y + 0.20), (x + 0.02, 0.70), 8))
    cv.add('#ffb070', cl * np.clip((XN - 0.4) * 1.2, 0, 1) * band(0.1, 0.6) * 0.15)
    # mine mouths blackened by fire-setting
    mouths = [(0.62, 0.31, 0.055), (0.38, 0.24, 0.032)] + ([(0.16, 0.30, 0.03), (0.90, 0.47, 0.035)] if WIDE else [])
    for (x, y, r) in mouths:
        cv.mul(blur(ell(x, y - r * 0.9, r * 1.4, r * 1.8), r * 0.6), 0.6)
        mo = union(ell(x, y, r, r * 1.1) * band(-1, y), rect(x - r, y, x + r, y + r * 0.8))
        cv.shape(mo, '#0c0a0a', bevel=0, shadow=0, outline=0.3)
        cv.shape(rect(x - r * 1.5, y + r * 0.8, x + r * 1.5, y + r * 1.2), '#8a7a66', bevel=0.004, shadow=0.2)
        rg = np.random.default_rng(int(x * 1000) + 7)                          # the blue stone in the white marble around the mouth
        for k in range(mw(3, 6)):
            a = math.radians(-35 + 250 * (k + 0.2 + 0.6 * rg.random()) / mw(3, 6) - 35)
            u0, v0 = x + 1.35 * r * math.cos(a), y - 0.2 * r - 1.35 * r * math.sin(a)
            L = r * (0.8 + 0.9 * rg.random())
            vein = KP.tube([(u0, v0), (u0 + 0.5 * L * math.cos(a + 0.5), v0 - 0.5 * L * math.sin(a + 0.5)), (u0 + L * math.cos(a), v0 - L * math.sin(a))], [0.10 * r, 0.24 * r, 0.05 * r]) * cl
            cv.over('#e9e4da', blur(vein, 0.006) * 0.55)
            cv.shape(vein, '#2a4fc0', bevel=0.004, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    # zigzag path
    path = [(0.62, 0.36), (0.28, 0.48), (0.68, 0.61), (0.30, 0.75), (0.56, 0.90)]
    seg = []
    for k, ((xa, ya), (xb, yb)) in enumerate(zip(path, path[1:])):
        w0 = mw(0.020, 0.0115) * (1 + 0.24 * k)
        seg.append(KP.tube([(xa, ya), (0.6 * xa + 0.4 * xb, 0.6 * ya + 0.4 * yb + 0.008), (xb, yb)], [w0, 1.08 * w0, 1.22 * w0]))
        seg.append(ell(xb, yb, 1.05 * w0, 0.68 * w0) if k < 3 else Z())
    pm = union(*seg)
    wl = sub(shift(pm, 0, mw(0.018, 0.012)), pm)
    cv.over('#5e564c', wl * 0.75)                                               # dry stone walls hold the path up
    cv.shape(pm, '#d3c4a4', bevel=0.004, shadow=0.2, gloss=0.06, outline=0.45)
    # donkey caravan descending
    donkey(cv, 0.58, 0.635, mw(0.16, 0.12), d=-1)
    donkey(cv, 0.44, 0.685, mw(0.16, 0.12), d=-1)
    person(cv, 0.34, 0.735, mw(0.15, 0.11), d=-1, shirt='#6a4a3a', pants='#4a3a30', skin='#b08060', hair=None, arm=40, stride=0.1, hat=('helmet', '#e8e0d0'))
    donkey(cv, 0.44, 0.47, mw(0.11, 0.09), d=-1)
    # green valley and glacial river below
    KS.free_ground(cv, 0.862, '#93b862', '#55853f', m=band(0.862, 0.93), y1=0.93)
    KS.free_water(cv, 0.912, '#74cdbf', '#2a8a80', 1.02, waves=0.62, mirror=0.25)
    if WIDE:
        for x, h in ((-0.215, 0.11), (-0.185, 0.13), (-0.150, 0.115), (-0.105, 0.135), (-0.070, 0.105), (0.985, 0.12), (0.955, 0.10)):      # poplars
            K.tree(cv, x, 0.895, h, 'poplar', '#5d8f3e')
        cx, b = 1.12, 0.885
        cv.shape(rect(cx - 0.09, b - 0.07, cx + 0.09, b), '#c8a070', bevel=0.008, shadow=0.3)
        for x in (cx - 0.09, cx + 0.09):
            cv.shape(rect(x - 0.015, b - 0.10, x + 0.015, b), '#b8905e', bevel=0.006, shadow=0.2)
        cv.shape(union(rect(cx - 0.02, b - 0.045, cx + 0.02, b), ell(cx, b - 0.045, 0.02)), '#3a2a20', bevel=0, shadow=0, outline=0.3)
    return fin(cv, 'gold', 'gold')


# ============================================================== buildings, part C
def hz_opal_cutters():
    cv = Canvas(7213)
    K.interior(cv, '#120e18', '#3a3048', 0.45, 0.30)
    hand = person(cv, 0.70, 1.12, 0.86, d=-1, shirt='#2f4a6a', pants='#4a3a2c', skin='#d8a880', hair='#2a1e16', arm=(130, 170), arm2=(60, 100))
    ox, oy = (hand[0], hand[1] - 0.05) if hand else (0.44, 0.20)
    cv.glow(ell(ox, oy, 0.05), '#a8f0ff', 0.08, 0.9)
    om = ell(ox, oy, 0.055, 0.042)
    cv.shape(om, opal_field(cv.rng, 14, '#1a3060'), bevel=0.03, depth=1.6, gloss=0.9, shadow=0.2)
    glint(cv, ox - 0.02, oy - 0.015, 0.03)
    cv.shape(ell(hand[0] if hand else ox, (hand[1] if hand else oy) + 0.005, 0.032), '#c89a74', bevel=0.006, shadow=0, outline=0.4)
    # bench and grinding wheel
    cv.shape(rect(XMIN if WIDE else 0.04, 0.74, XMAX if WIDE else 0.96, 0.80), '#6a4a30', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(XMIN if WIDE else 0.04, 0.80, XMAX if WIDE else 0.96, 1.01), '#3a2a1c', bevel=0, shadow=0)
    cv.shape(rect(0.12, 0.62, 0.40, 0.74), '#4a4e56', bevel=0.012, gloss=0.3, shadow=0.35)
    wm = ell(0.26, 0.52, 0.14)
    cv.shape(wm, '#9aa2ac', bevel=0.03, gloss=0.6, shadow=0.35)
    cv.mul(ring(0.26, 0.52, 0.10, 0.10, 0.006), 0.3)
    cv.shape(ell(0.26, 0.52, 0.03), '#4a4e56', bevel=0.008, gloss=0.5, shadow=0)
    cv.add('#c8f0ff', arc(0.26, 0.52, 0.14, 0.14, 300, 340, 0.01) * 0.6)
    # bowl of water with rough pieces
    cv.shape(ell(0.24, 0.84, 0.13, 0.05), '#a8a49c', bevel=0.012, gloss=0.4, shadow=0.35)
    cv.shape(ell(0.24, 0.835, 0.11, 0.035), '#3a6a8a', bevel=0, shadow=0, outline=0.3, gloss=0.5)
    for (x, y) in ((0.20, 0.83), (0.28, 0.84)):
        cv.shape(blobm(x, y, 0.03, 0.02, cv.rng, 0.3, 6), '#c89060', bevel=0.006, shadow=0.1, outline=0.4)
    # tray of finished stones
    tr = rrect(0.50, 0.81, 0.90, 0.92, 0.015)
    cv.shape(tr, '#141420', bevel=0.012, gloss=0.2, shadow=0.35)
    for i, x in enumerate(np.linspace(0.56, 0.84, 5)):
        y = 0.845 + (i % 2) * 0.035
        cv.shape(ell(x, y, 0.027, 0.02), opal_field(np.random.default_rng(40 + i), 30, '#14203a'), bevel=0.012, gloss=0.9, shadow=0.2)
    return fin(cv, 'bronze')


def hz_nitrary():
    cv = Canvas(7214)
    K.sky(cv, 'day', horizon=0.62, clouds=0.3)
    K.land(cv, '#b0a080', 0.62)
    cv.shape(rect(0.04, 0.30, 0.96, 0.68), '#3a2e24', bevel=0.01, shadow=0.3)
    for (x, s) in ((0.22, 1.0), (0.48, 1.0), (0.74, 1.0)):
        cv.shape(ell(x, 0.68, 0.14, 0.11) * band(-1, 0.68), '#4a3424', bevel=0.03, gloss=0.15, shadow=0.25)
        specks(cv, ell(x, 0.68, 0.13, 0.10) * band(-1, 0.68), 18, 0.006, '#6a5038', 0.8)
    for (x, d) in ((0.35, -1), (0.63, 1)):
        hand = person(cv, x, 0.70, 0.30, d=d, shirt='#d8ccb0', pants='#5a4a3a', skin='#b08060', hair='#2a1e16', arm=(110, 130), arm2=(70, 110), lean=0.3)
        if hand:
            cv.shape(line([(hand[0] - d * 0.03, hand[1] - 0.04), (hand[0] + d * 0.07, hand[1] + 0.09)], 0.012), '#6a4a2a', bevel=0, shadow=0.1, outline=0.4)
            cv.shape(rot(rect(hand[0] + d * 0.06, hand[1] + 0.08, hand[0] + d * 0.06 + 0.04, hand[1] + 0.12), d * 30, hand[0] + d * 0.08, hand[1] + 0.1), '#9aa0a8', bevel=0.004, shadow=0.1, outline=0.4)
    for x in (0.06, 0.35, 0.65, 0.94):
        cv.shape(line([(x, 0.30), (x, 0.70)], 0.025), '#6a5038', bevel=0.006, shadow=0.25)
    rf = poly([(0.0, 0.17), (1.0, 0.22), (1.0, 0.33), (0.0, 0.33)]) if not WIDE else poly([(XMIN, 0.16), (XMAX, 0.23), (XMAX, 0.33), (XMIN, 0.33)])
    cv.shape(rf, '#8a7050', bevel=0.02, shadow=0.35, gloss=0.2)
    cv.mul(rf * (np.sin(XN * 80) > 0.6), 0.2)
    # leaching tubs and boiling pan
    barrel(cv, 0.15, 0.88, 0.17, 0.17, '#8a8070', hoop='#4a4038')
    barrel(cv, 0.32, 0.92, 0.16, 0.15, '#8a8070', hoop='#4a4038')
    cv.shape(line([(0.20, 0.80), (0.27, 0.84)], 0.012), '#6a5a48', bevel=0, shadow=0.1, outline=0.4)
    fb = rect(0.54, 0.80, 0.86, 0.90)
    cv.shape(fb, '#8a8278', bevel=0.012, shadow=0.35)
    cv.glow(rect(0.60, 0.84, 0.80, 0.90), '#ff7a20', 0.03, 0.8)
    cv.shape(rect(0.62, 0.845, 0.78, 0.90), '#3a1a0a', bevel=0, shadow=0, outline=0.3)
    K.flame(cv, 0.70, 0.90, 0.06, glow=False)
    cv.shape(ell(0.70, 0.79, 0.20, 0.055), '#2c2c30', bevel=0.012, gloss=0.5, shadow=0.3)
    cm = ell(0.70, 0.785, 0.17, 0.04)
    cv.shape(cm, '#f2f2ec', bevel=0.01, gloss=0.4, shadow=0, outline=0.4)
    specks(cv, cm, 20, 0.005, '#c8ccd0', 0.8)
    K.puff(cv, 0.68, 0.74, 0.05, 4, '#ffffff', drift=(0.02, -0.04), a=0.6)
    return fin(cv, 'bronze')


def hz_guano_depot():
    cv = Canvas(7215)
    K.sky(cv, 'day', horizon=0.64, clouds=0.3)
    K.sea(cv, '#2f7ab0', 0.64, waves=0.4)
    cl = poly([(XMIN - 0.05, 0.80), (XMIN - 0.05, 0.16), (0.04, 0.14), (0.20, 0.17), (0.30, 0.24), (0.36, 0.64), (0.40, 0.80)])
    cv.shape(cl, '#6a5440', bevel=0.02, shadow=0.3)
    crust = cl * np.clip((0.42 - YN) / 0.1 + (noise(cv.rng, 14, 2) - 0.5) * 2, 0, 1)
    cv.over('#efe6c0', crust)
    tex(cv, cl, 0.2, 25)
    # ship at anchor below the chute
    tallship(cv, 0.76, 0.68, 0.32, hull='#3a2a22')
    ch = line([(0.28, 0.25), (0.70, 0.58)], 0.034)
    cv.shape(ch, '#e4d8b8', bevel=0.012, shadow=0.3, gloss=0.2)
    cv.over('#f6f0d8', blur(ell(0.70, 0.60, 0.04, 0.025), 0.01) * 0.8)
    # dock, warehouse, sacks and cart
    dk = rect(XMIN - 0.05, 0.80, XMAX + 0.05, 0.86)
    cv.shape(dk, '#8a6a48', bevel=0.008, shadow=0.35)
    cv.mul(dk * (np.sin(XN * 120) > 0.8), 0.25)
    for x in np.arange(XMIN, XMAX, 0.1):
        cv.shape(rect(x - 0.012, 0.86, x + 0.012, 0.98), '#5a4430', bevel=0.004, shadow=0.2)
    wh = rect(0.06, 0.54, 0.46, 0.80)
    cv.shape(wh, '#a07a50', bevel=0.012, shadow=0.35)
    cv.mul(wh * (np.sin(XN * 140) > 0.7), 0.25)
    cv.shape(poly([(0.03, 0.55), (0.26, 0.44), (0.49, 0.55)]), '#5a4a3e', bevel=0.012, shadow=0.3, gloss=0.2)
    cv.shape(rect(0.18, 0.62, 0.34, 0.80), '#2c2016', bevel=0, shadow=0, outline=0.4)
    for (x, b, s) in ((0.52, 0.82, 0.13), (0.62, 0.82, 0.13), (0.57, 0.72, 0.12), (0.72, 0.82, 0.12)):
        sack(cv, x, b, s, '#d8c49a', mark='#3a2a1c')
    if not WIDE or True:
        cv.shape(rect(0.76, 0.75, 0.92, 0.79), '#7a5a38', bevel=0.006, shadow=0.3)
        cv.shape(ring(0.81, 0.80, 0.035, 0.035, 0.012), '#4a3424', bevel=0.004, shadow=0.2)
        sack(cv, 0.84, 0.75, 0.09, '#d8c49a')
    return fin(cv, 'steel')


def hz_chincha_guano_works():
    cv = Canvas(7216)
    cv.fill(vgrad('#6f9cc8', '#e6ece6', 0, 0.62))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.3 * (YN < 0.6))
    for (x, w, h) in ((-0.14, 0.12, 0.08), (1.18, 0.10, 0.06), (0.96, 0.08, 0.05)):
        cv.over('#9ab0b8', ell(x, 0.62, w, h) * band(-1, 0.62) * 0.8)
    K.sea(cv, '#3a7ab0', 0.62, waves=0.35)
    isl = poly([(0.02, 0.82), (0.05, 0.70), (0.12, 0.62), (0.14, 0.52), (0.22, 0.47), (0.26, 0.38), (0.33, 0.35), (0.38, 0.26),
                (0.45, 0.24), (0.50, 0.30), (0.56, 0.31), (0.60, 0.42), (0.63, 0.47), (0.66, 0.60), (0.70, 0.66), (0.74, 0.82)])
    cv.shape(isl, '#5a3e2a', bevel=0.02, shadow=0.3)
    wav = 0.025 * np.sin(XN * 23) + 0.015 * np.sin(XN * 41 + 1.0)
    gu = isl * np.clip((0.70 - YN + wav) / 0.03, 0, 1) * np.clip((0.60 - XN + 0.5 * (YN - 0.3)) / 0.05, 0, 1)
    cv.over(vgrad('#f4ecc4', '#dccb84', 0.25, 0.72), gu)
    tex(cv, gu, 0.2, 30)
    for y in (0.37, 0.45, 0.53, 0.61):
        cut = isl * gu * np.clip(1 - np.abs(YN - y - wav * 0.6) / 0.008, 0, 1)
        cv.mul(cut, 0.55)
        cv.add('#ffffff', isl * gu * np.clip(1 - np.abs(YN - y + 0.012 - wav * 0.6) / 0.006, 0, 1) * 0.35)
    cv.mul(isl * np.clip((XN - 0.50 - 0.4 * (YN - 0.3)) / 0.08, 0, 1), 0.35)
    foam = blur(ell(0.38, 0.82, 0.40, 0.025) * (1 - band(-1, 0.80)), 0.008)
    cv.add('#ffffff', foam * 0.6)
    for (x, y) in ((0.30, 0.44), (0.38, 0.44), (0.24, 0.52), (0.46, 0.52), (0.34, 0.60), (0.52, 0.60), (0.42, 0.68), (0.28, 0.68)):
        person(cv, x, y, mw(0.07, 0.05), d=1 if x < 0.4 else -1, shirt='#3a3a44', pants='#2a2a30', skin='#8a6040', hair=None, arm=(120, 140), sh=0.1, bevel=0.002)
    ships = [(0.84, 0.70, 0.18), (0.76, 0.79, 0.24), (0.92, 0.76, 0.16), (0.70, 0.67, 0.12)]
    if WIDE:
        ships += [(1.04, 0.72, 0.18), (1.16, 0.78, 0.22), (1.12, 0.67, 0.12), (-0.04, 0.74, 0.18), (-0.16, 0.80, 0.22), (-0.12, 0.68, 0.12), (0.98, 0.84, 0.2)]
    for (x, y, s) in sorted(ships, key=lambda t: t[1]):
        tallship(cv, x, y, s)
    for (x0, y0, x1, y1) in ((0.58, 0.44, 0.74, 0.70), (0.64, 0.58, 0.80, 0.77)):
        cv.shape(line([(x0, y0), (x1, y1)], mw(0.016, 0.010)), '#efe6cc', bevel=0.004, shadow=0.25)
    bl = []
    rng = np.random.default_rng(12)
    for i in range(22 if WIDE else 12):
        x = 0.36 + rng.random() * 0.56 if not WIDE else XMIN + 0.1 + rng.random() * 1.3
        y = 0.08 + rng.random() * 0.20
        s = mw(0.022, 0.014)
        bl.append(((x - s, y - s * 0.3), (x - s * 0.4, y - s * 0.4), (x, y), (x + s * 0.4, y - s * 0.4), (x + s, y - s * 0.3)))
    cv.shape(lines(bl, mw(0.010, 0.005)), '#2a2c34', bevel=0, shadow=0, outline=0.2, ow=0.004)
    return fin(cv, 'gold', 'gold')


def hz_malachite_lapidary_works():
    cv = Canvas(7217)
    cv.fill(vgrad('#3a2a20', '#22180f', 0, 0.74))
    pn = Z()
    for x in np.arange(XMIN, XMAX, 0.16):
        pn = union(pn, rect(x + 0.02, 0.08, x + 0.14, 0.66))
    cv.shape(pn * band(0, 0.72), '#4a3628', bevel=0.012, depth=-0.6, shadow=0, outline=0.3, gloss=0.1)
    sl = rot(poly([(0.06, 0.70), (0.08, 0.26), (0.20, 0.22), (0.22, 0.70)]), -6, 0.14, 0.70)
    cv.shape(sl, mala_field(cv.rng, 0.02, 0.40, 12, 0.06), bevel=0.012, gloss=0.4, shadow=0.45)
    # bench
    cv.shape(rect(XMIN if WIDE else 0.04, 0.72, XMAX if WIDE else 0.96, 0.78), '#7a4a2a', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(XMIN if WIDE else 0.04, 0.78, XMAX if WIDE else 0.96, 1.01), '#4a2c18', bevel=0, shadow=0)
    # the great urn
    cx = 0.40
    prof = [(0.16, 0.12), (0.19, 0.10), (0.24, 0.075), (0.30, 0.12), (0.40, 0.15), (0.50, 0.135), (0.58, 0.085), (0.63, 0.045), (0.67, 0.045), (0.69, 0.095), (0.73, 0.10)]
    um = poly([(cx - w, y) for y, w in prof] + [(cx + w, y) for y, w in prof[::-1]])
    hd = union(arc(cx - 0.135, 0.29, 0.06, 0.07, 120, 300, 0.022), arc(cx + 0.135, 0.29, 0.06, 0.07, 240, 420, 0.022))
    cv.shape(hd, '#f0c040', bevel=0.008, gloss=0.8, shadow=0.35)
    cv.shape(um, mala_field(cv.rng, cx - 0.04, 0.40, 16, 0.05), bevel=0.05, depth=1.4, gloss=0.8, shadow=0.45)
    gm = union(band(0.155, 0.19) * um, band(0.29, 0.31) * um, band(0.625, 0.65) * um, band(0.69, 0.73) * um)
    cv.shape(gm, '#f0c040', bevel=0.006, gloss=0.9, shadow=0, outline=0.3)
    # the small vase being veneered and the craftsman
    vx = 0.70
    vprof = [(0.48, 0.05), (0.52, 0.04), (0.58, 0.075), (0.66, 0.07), (0.70, 0.035), (0.73, 0.06)]
    vm = poly([(vx - w, y) for y, w in vprof] + [(vx + w, y) for y, w in vprof[::-1]])
    cv.shape(vm, '#8a8278', bevel=0.02, gloss=0.3, shadow=0.4)
    cv.shape(vm * (XN < vx + 0.01), mala_field(cv.rng, vx - 0.08, 0.60, 22, 0.02), bevel=0.012, shadow=0, outline=0.3, gloss=0.6)
    cv.mul(vm * union(line([(vx - 0.08, 0.60), (vx + 0.01, 0.60)], 0.004), line([(vx - 0.03, 0.52), (vx - 0.03, 0.72)], 0.004)), 0.5)
    person(cv, 0.86, 1.02, 0.66, d=-1, shirt='#e8e0d0', pants='#3a3a44', skin='#d0a080', hair='#6a5040', arm=(80, 110), arm2=(50, 90), hat=None)
    return fin(cv, 'steel')


def hz_alabaster_workshop():
    cv = Canvas(7218)
    cv.fill(vgrad('#5a6878', '#2a323c', 0, 0.62))
    win = rect(0.08, 0.06, 0.34, 0.40)
    cv.shape(win, vgrad('#eef6ff', '#b8d0e8', 0.06, 0.40), bevel=0.006, shadow=0, outline=0.6)
    cv.mul(union(line([(0.21, 0.06), (0.21, 0.40)], 0.012), line([(0.08, 0.23), (0.34, 0.23)], 0.012)) * win, 0.7)
    cv.add('#dce8ff', poly([(0.08, 0.40), (0.34, 0.40), (0.70, 0.66), (0.30, 0.70)]) * 0.15)
    # bench
    cv.shape(poly([(XMIN if WIDE else 0.04, 0.62), (XMAX if WIDE else 0.96, 0.62), (XMAX if WIDE else 0.96, 0.80), (XMIN if WIDE else 0.04, 0.80)]), '#7a6a5a', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.shape(rect(XMIN if WIDE else 0.04, 0.80, XMAX if WIDE else 0.96, 1.01), '#4a3e34', bevel=0, shadow=0)
    # relief panel
    pm = rect(0.36, 0.20, 0.70, 0.66)
    cv.shape(pm, vgrad('#f4ecd8', '#e0d2b8', 0.2, 0.66), bevel=0.012, gloss=0.3, shadow=0.45)
    cv.mul(rect(0.38, 0.22, 0.68, 0.50) - rect(0.39, 0.23, 0.67, 0.49), 0.2)
    rel = union(ell(0.47, 0.29, 0.03), poly([(0.44, 0.32), (0.50, 0.32), (0.52, 0.48), (0.42, 0.48)]),
                ell(0.59, 0.36, 0.06, 0.04), rects([(0.56, 0.38, 0.565, 0.47), (0.62, 0.38, 0.625, 0.47)]), line([(0.62, 0.34), (0.65, 0.29)], 0.014))
    cv.flat(rect(0.39, 0.23, 0.67, 0.49), '#c8b490', 0.8)
    cv.shape(rel, '#fffaf0', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.45)
    rough = rect(0.37, 0.52, 0.69, 0.655)
    tex(cv, rough, 0.3, 60, 2)
    cv.mul(rough * (np.sin(XN * 90 + YN * 40) > 0.7), 0.12)
    # glowing lamp
    lx, lb = 0.82, 0.64
    cv.glow(ell(lx, lb - 0.10, 0.07, 0.09), '#ffb860', 0.08, 1.0)
    lm = union(poly([(lx - 0.07, lb - 0.20), (lx + 0.07, lb - 0.20), (lx + 0.05, lb), (lx - 0.05, lb)]), ell(lx, lb - 0.20, 0.07, 0.02))
    cv.shape(lm, rgrad(lx, lb - 0.10, 0.10, '#fff4d8', '#e8b878'), bevel=0.02, gloss=0.3, shadow=0.3)
    cv.add('#ffd090', lm * 0.25)
    # small carved figures and tools
    for (x, h) in ((0.24, 0.13), (0.34, 0.11), (0.44, 0.12)):
        f = union(ell(x, 0.76 - h, 0.018), poly([(x - 0.025, 0.76 - h * 0.85), (x + 0.025, 0.76 - h * 0.85), (x + 0.03, 0.76), (x - 0.03, 0.76)]))
        cv.shape(f, '#f4ecdc', bevel=0.008, gloss=0.4, shadow=0.35)
    cv.shape(line([(0.58, 0.74), (0.70, 0.71)], 0.014), '#b8c0c8', bevel=0.003, gloss=0.8, shadow=0.25)
    cv.shape(union(line([(0.60, 0.79), (0.70, 0.76)], 0.014), rot(rrect(0.69, 0.72, 0.75, 0.79, 0.01), -15, 0.72, 0.755)), '#8a5a30', bevel=0.008, shadow=0.3)
    return fin(cv, 'bronze')


# ============================================================== buildings, part D
def hz_mica_splitting_works():
    cv = Canvas(7219)
    cv.fill(vgrad('#4a3c30', '#2a2018', 0, 0.5))
    fl = poly([(0.30, 0.46), (0.70, 0.46), (XMAX + 0.3, 1.02), (XMIN - 0.3, 1.02)])
    cv.over(vgrad('#6a5a44', '#9a8460', 0.46, 1.0), fl)
    cv.shape(rect(0.30, 0.18, 0.70, 0.46), '#5a4a38', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(rect(0.36, 0.24, 0.64, 0.34), '#d8e0d0', bevel=0.004, shadow=0, outline=0.4)
    bm = lines([((XMIN - 0.2, 0.0), (0.30, 0.18)), ((XMAX + 0.2, 0.0), (0.70, 0.18)), ((XMIN - 0.3, 0.50), (0.30, 0.46)), ((XMAX + 0.3, 0.50), (0.70, 0.46))], 0.012)
    cv.shape(bm, '#2a1e14', bevel=0, shadow=0, outline=0.3)
    # hanging electric lamp and its light
    cv.shape(line([(0.50, 0.0), (0.50, 0.17)], 0.008), '#1a1410', bevel=0, shadow=0, outline=0.3)
    cv.add('#ffe8b0', poly([(0.46, 0.22), (0.54, 0.22), (0.80, 0.80), (0.20, 0.80)]) * 0.12)
    cv.glow(ell(0.50, 0.225, 0.02), '#fff0c0', 0.05, 1.0)
    cv.shape(poly([(0.47, 0.17), (0.53, 0.17), (0.58, 0.215), (0.42, 0.215)]), '#2f5a40', bevel=0.008, gloss=0.6, shadow=0.2)
    cv.shape(ell(0.50, 0.225, 0.016), '#fffbe8', bevel=0, shadow=0, outline=0)
    # rows of seated workers
    sar = ['#c8402a', '#d8a030', '#3a6aa8', '#8a3a7a', '#2f8a6a', '#c86a2a']
    row = [(0.44, 0.52, 0.12, 1), (0.56, 0.52, 0.12, -1), (0.35, 0.64, 0.20, 1), (0.65, 0.64, 0.20, -1), (0.20, 0.84, 0.34, 1), (0.80, 0.86, 0.34, -1)]
    for i, (x, b, s, d) in enumerate(row):
        hand = (x + d * s * 0.32, b - s * 0.30)
        seated(cv, x, b, s, d=d, body=sar[i], legs=darken(sar[i], 0.15), skin='#8a5434', hair='#141010', hand=hand, hand2=(x + d * s * 0.26, b - s * 0.24))
        cv.shape(rot(rect(hand[0] - s * 0.06, hand[1] - s * 0.05, hand[0] + s * 0.06, hand[1] + s * 0.02), d * 20, hand[0], hand[1]), '#e8e4d8', bevel=0.003, shadow=0, outline=0.3, gloss=0.8)
        if s > 0.15:
            glint(cv, hand[0], hand[1] - s * 0.02, mw(0.025, 0.018))
    # tray of transparent leaves in front
    tr = poly([(0.36, 0.80), (0.64, 0.80), (0.68, 0.93), (0.32, 0.93)])
    cv.shape(tr, '#6a5034', bevel=0.01, shadow=0.35, gloss=0.2)
    for k in range(5):
        x = 0.38 + k * 0.05
        y = 0.82 + (k % 2) * 0.03
        lm = rot(rect(x, y, x + 0.09, y + 0.07), (k - 2) * 8, x + 0.045, y + 0.035)
        cv.over('#f0ecdc', lm * 0.45)
        cv.add('#ffffff', np.clip(lm - shift(lm, 0.004, 0.004), 0, 1) * 0.8)
    glint(cv, 0.50, 0.84, 0.03)
    return fin(cv, 'steel')


def hz_oyster_beds():
    cv = Canvas(7220)
    K.sky(cv, 'day', horizon=0.24, clouds=0.3)
    cv.over('#6a8a5a', band(0.21, 0.25))
    wm = band(0.24, 1.01)
    cv.over(vgrad('#6ac0c8', '#2a8aa0', 0.24, 1.0), wm)
    cv.add('#c8f0e0', wm * np.clip(noise(cv.rng, 6, 3) - 0.5, 0, 1) * 0.8)
    vx, vy = 0.70, 0.22
    for k in range(-3, 6):
        ex = 0.70 + k * 0.32
        pts = []
        for t in np.linspace(0.08, 1.0, 9):
            x = vx + (ex - vx) * t
            y = vy + (1.02 - vy) * t
            pts.append((x, y, t))
        fence = line([(vx + (ex - vx) * 0.08, vy + 0.064), (ex, 1.02)], 0.004)
        cv.shape(fence * band(0.25, 1.0), '#7a5a36', bevel=0, shadow=0.15, outline=0.3)
        if k % 2 == 0:
            rk = poly([(vx + (ex - vx) * 0.1, vy + 0.08), (vx + (ex + 0.12 - vx) * 0.1, vy + 0.08), (ex + 0.12, 1.02), (ex, 1.02)])
            cv.over('#5a6a64', rk * band(0.26, 1.0) * 0.6)
            specks(cv, rk * band(0.30, 1.0), 40, 0.006, '#c8ccc4', 0.7)
        sl = []
        for (x, y, t) in pts:
            sl.append(((x, y - 0.06 * t - 0.01), (x, y + 0.005)))
        cv.shape(lines(sl, mw(max(0.008, 0.010), 0.006)) * band(0.25, 1.0), '#5a4028', bevel=0, shadow=0.2, outline=0.4, ow=0.005)
    # boat tending the racks
    bx, by = 0.56, 0.56
    cv.shape(poly([(bx - 0.14, by - 0.03), (bx + 0.15, by - 0.035), (bx + 0.11, by + 0.02), (bx - 0.11, by + 0.02)]), '#8a5a34', bevel=0.012, gloss=0.3, shadow=0.35)
    person(cv, bx + 0.03, by - 0.025, 0.16, d=-1, shirt='#e8e0cc', pants='#3a4a6a', skin='#c08a62', hair=None, arm=(120, 150), hat=('cone', '#d8c07a'))
    cv.shape(line([(bx - 0.05, by - 0.20), (bx - 0.02, by + 0.06)], 0.010), '#6a4a2a', bevel=0, shadow=0.1, outline=0.4)
    # jetty with baskets of shells
    jt = poly([(XMIN - 0.1, 0.70), (0.30, 0.66), (0.40, 1.02), (XMIN - 0.1, 1.02)])
    cv.shape(jt, '#a0784a', bevel=0.01, shadow=0.4, gloss=0.2)
    cv.mul(jt * (np.sin((XN * 2.5 + YN) * 40) > 0.75), 0.3)
    for (x, b) in ((0.12, 0.84), (0.26, 0.92)):
        hm = ell(x, b - 0.09, 0.08, 0.04) * band(-1, b - 0.088)
        basket(cv, x, b, 0.18, 0.09, '#b08848', heap='#8a8a84')
        specks(cv, hm, 14, 0.010, '#c4c4bc', 0.9)
        specks(cv, hm, 8, 0.008, '#5a5a56', 0.8)
    return fin(cv, 'bronze')


def hz_coral_carvers():
    cv = Canvas(7221)
    cv.fill(vgrad('#c8a880', '#8a6a4a', 0, 0.6))
    win = rect(0.12, 0.08, 0.88, 0.50)
    def view():
        cv.over(vgrad('#78b8e8', '#d8ecf8', 0.08, 0.32), win)
        cv.over('#7a8aa8', poly([(0.44, 0.33), (0.58, 0.20), (0.64, 0.22), (0.70, 0.19), (0.88, 0.33)]))
        cv.over(vgrad('#2a7ac0', '#1a4a8a', 0.32, 0.50), band(0.32, 0.51))
        cv.add('#ffffff', band(0.34, 0.50) * (np.sin(YN * 200 + noise(cv.rng, 20, 2) * 6) > 0.85) * 0.3)
        tallship(cv, 0.26, 0.40, 0.10, furled=False)
    clipped(cv, win, view)
    fr = sub(rect(0.10, 0.06, 0.90, 0.52), win)
    fr = union(fr, line([(0.50, 0.08), (0.50, 0.50)], 0.016))
    cv.shape(fr, '#ece4d4', bevel=0.012, gloss=0.3, shadow=0.35)
    cv.shape(poly([(XMIN if WIDE else 0.04, 0.56), (XMAX if WIDE else 0.96, 0.56), (XMAX if WIDE else 0.96, 0.70), (XMIN if WIDE else 0.04, 0.70)]), '#9a6a40', bevel=0.012, gloss=0.3, shadow=0.4)
    cv.shape(rect(XMIN if WIDE else 0.04, 0.70, XMAX if WIDE else 0.96, 1.01), '#5a3a22', bevel=0, shadow=0)
    # red coral branches lying on the bench
    coral_branch(cv, 0.10, 0.69, 30, 0.11, 0.035, 3, np.random.default_rng(5), '#d41e2a')
    # cameo in a clamp
    cx, cy = 0.52, 0.56
    cv.shape(rect(cx - 0.07, cy + 0.04, cx + 0.07, cy + 0.12), '#5a5e66', bevel=0.012, gloss=0.5, shadow=0.4)
    cv.shape(union(rect(cx - 0.085, cy - 0.06, cx - 0.06, cy + 0.06), rect(cx + 0.06, cy - 0.06, cx + 0.085, cy + 0.06)), '#7a7e86', bevel=0.008, gloss=0.6, shadow=0.3)
    cm = ell(cx, cy, 0.06, 0.075)
    cv.shape(cm, '#e0583a', bevel=0.02, gloss=0.6, shadow=0.3)
    prof = union(ell(cx + 0.003, cy - 0.01, 0.028, 0.035), poly([(cx - 0.02, cy + 0.01), (cx + 0.025, cy + 0.005), (cx + 0.035, cy + 0.06), (cx - 0.03, cy + 0.06)]),
                 ell(cx + 0.03, cy - 0.005, 0.008, 0.006))
    cv.shape(prof * cm, '#f6c8b0', bevel=0.008, gloss=0.4, shadow=0.15, outline=0.2)
    # strings of polished beads
    for (p0, p1, p2) in (((0.66, 0.62), (0.76, 0.76), (0.88, 0.60)), ((0.68, 0.66), (0.78, 0.86), (0.92, 0.66))):
        pts = bez(p0, p1, p2, 11)
        for (x, y) in pts:
            cv.shape(ell(x, y, mw(0.020, 0.016)), '#c81c26', bevel=0.012, gloss=0.9, shadow=0.3, outline=0.45)
    return fin(cv, 'bronze')


def hz_caviar_house():
    cv = Canvas(7222)
    wall = band(-0.01, 0.60)
    cv.over(vgrad('#e8f2f0', '#b8ccc8', 0, 0.6), wall)
    gl = Z()
    for x in np.arange(XMIN, XMAX, 0.08):
        gl = union(gl, line([(x, 0.0), (x, 0.60)], 0.004))
    for y in np.arange(0.04, 0.60, 0.08):
        gl = union(gl, line([(XMIN, y), (XMAX, y)], 0.004))
    cv.mul(gl * wall, 0.3)
    cv.over('#5a9a94', band(0.50, 0.53) * 0.8)
    cv.over(vgrad('#8a9a98', '#5a6664', 0.60, 1.0), band(0.60, 1.01))
    # worker behind the table at a sieve
    hand = person(cv, 0.76, 0.96, 0.62, d=-1, shirt='#f6f6f2', pants='#3a4a5a', skin='#e0b090', hair='#6a5040', arm=(70, 110), arm2=(50, 100), hat=('helmet', '#f0f0f0'))
    tb = rect(XMIN if WIDE else 0.04, 0.56, XMAX if WIDE else 0.96, 0.62)
    cv.shape(tb, '#d8dee2', bevel=0.012, gloss=0.6, shadow=0.35)
    cv.shape(rect(XMIN if WIDE else 0.04, 0.62, XMAX if WIDE else 0.96, 0.72), '#9aa4aa', bevel=0.008, shadow=0, gloss=0.4)
    sturgeon(cv, 0.34, 0.50, 0.56, ang=0, d=-1)
    sx, sy = 0.70, 0.55
    cv.shape(ell(sx, sy + 0.01, 0.10, 0.03), '#e8ecf0', bevel=0.01, gloss=0.6, shadow=0.3)
    cv.shape(ell(sx, sy - 0.01, 0.09, 0.028), '#c8b088', bevel=0.008, shadow=0.2, outline=0.5)
    cv.shape(ell(sx, sy - 0.012, 0.075, 0.02), '#1a1a1e', bevel=0.006, gloss=0.4, shadow=0, outline=0.3)
    specks(cv, ell(sx, sy - 0.012, 0.075, 0.02), 14, 0.004, '#8a96a8', 0.9)
    # keg and tins
    barrel(cv, 0.14, 0.93, 0.17, 0.20, '#8a6038', hoop='#3a3a40')
    for i, x in enumerate(np.linspace(0.34, 0.86, 5)):
        b = 0.88 + (i % 2) * 0.03
        cyl(cv, x, b, 0.10, 0.04, '#c8ccd2', top='#4a7aa8', er=0.45)
        cv.shape(ell(x, b - 0.04, 0.03, 0.012), '#8ab0d0', bevel=0, shadow=0, outline=0.3)
    return fin(cv, 'steel')


ICONS = {
    'hz_bonus_ginseng': hz_bonus_ginseng,
    'hz_bonus_sandalwood': hz_bonus_sandalwood,
    'hz_bonus_cinchona': hz_bonus_cinchona,
    'hz_bonus_camphor': hz_bonus_camphor,
    'hz_bonus_cork_oak': hz_bonus_cork_oak,
    'hz_bonus_yerba_mate': hz_bonus_yerba_mate,
    'hz_bonus_betel': hz_bonus_betel,
    'hz_bonus_lapis_lazuli': hz_bonus_lapis_lazuli,
    'hz_bonus_opals': hz_bonus_opals,
    'hz_bonus_nitre': hz_bonus_nitre,
    'hz_bonus_guano': hz_bonus_guano,
    'hz_bonus_malachite': hz_bonus_malachite,
    'hz_bonus_alabaster': hz_bonus_alabaster,
    'hz_bonus_mica': hz_bonus_mica,
    'hz_bonus_oysters': hz_bonus_oysters,
    'hz_bonus_red_coral': hz_bonus_red_coral,
    'hz_bonus_sturgeon': hz_bonus_sturgeon,
    'hz_red_ginseng_steamery': hz_red_ginseng_steamery,
    'hz_sandalwood_carvers': hz_sandalwood_carvers,
    'hz_attar_distillery': hz_attar_distillery,
    'hz_quinine_works': hz_quinine_works,
    'hz_cinchona_plantation': hz_cinchona_plantation,
    'hz_camphor_still': hz_camphor_still,
    'hz_celluloid_works': hz_celluloid_works,
    'hz_cork_workshop': hz_cork_workshop,
    'hz_yerba_mill': hz_yerba_mill,
    'hz_betel_vine_house': hz_betel_vine_house,
    'hz_ultramarine_grinder': hz_ultramarine_grinder,
    'hz_sar_i_sang_lapis_mines': hz_sar_i_sang_lapis_mines,
    'hz_opal_cutters': hz_opal_cutters,
    'hz_nitrary': hz_nitrary,
    'hz_guano_depot': hz_guano_depot,
    'hz_chincha_guano_works': hz_chincha_guano_works,
    'hz_malachite_lapidary_works': hz_malachite_lapidary_works,
    'hz_alabaster_workshop': hz_alabaster_workshop,
    'hz_mica_splitting_works': hz_mica_splitting_works,
    'hz_oyster_beds': hz_oyster_beds,
    'hz_coral_carvers': hz_coral_carvers,
    'hz_caviar_house': hz_caviar_house,
}

SPLASH = ['hz_sar_i_sang_lapis_mines', 'hz_chincha_guano_works']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = SPLASH
    run('icons_r7_tr', 'r7_tr_' + MODE, keys=keys, procs=3)
