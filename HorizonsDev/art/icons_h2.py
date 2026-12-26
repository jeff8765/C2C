"""Horizons batch HC: Classical and Medieval wonders and buildings (26 scenes).

Scene id = building type in lower case without the leading 'building_'.
World Wonders finish with fin(cv, 'gold', 'gold'); ordinary buildings with fin(cv, 'bronze').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from paint import *
import kit as K
import kit_extra as X
import kit_scenery as KS


# ====================================================================== helpers
def sky2(cv, top, bottom, cloud='#ffffff', horizon=0.76, clouds=0.35, sun=None):
    """K.sky with free colours (no ground)."""
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cloud, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))
    if sun:
        sx, sy, sr, sc = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add(sc, np.clip(1 - d / (sr * 4.5), 0, 1) ** 2 * 0.75)
        cv.over(lighten(sc, 0.55), ell(sx, sy, sr, soft=1.5))


def sky2(cv, top, bottom, cloud='#ffffff', horizon=0.76, clouds=0.35, sun=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, cl=cloud, horizon=horizon, clouds=clouds, sun=sun)


def tex(cv, col, amt=0.2, scale=14, octaves=3):
    """Colour field: `col` mottled by smooth noise (stone, sand, parchment, plaster)."""
    n = noise(cv.rng, scale, octaves)
    return np.clip(full3(col) * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def streaked(cv, col, amt=0.3, fine=26, coarse=3):
    """Colour field with vertical weathering streaks (cliffs, rock faces)."""
    st = noise(cv.rng, fine, 2)[H // 3, :][None, :]
    low = noise(cv.rng, coarse, 2)
    f = 1 - amt / 2 + amt * (0.6 * st + 0.4 * low)
    return np.clip(full3(col) * f[..., None], 0, 1)


def _soft(im, soft):
    a = np.asarray(im, np.float32) / 255.0
    return ndi.gaussian_filter(a, soft * U / 384.0) if soft else a


def strokes(segs, w, soft=0.6):
    """One mask holding many straight segments [((x0, y0), (x1, y1)), ...] of width w."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    ww = max(1, int(round(w * U)))
    for (a, b) in segs:
        d.line([(X0 + a[0] * U, a[1] * U), (X0 + b[0] * U, b[1] * U)], fill=255, width=ww)
    return _soft(im, soft)


def dots(pts, r, soft=0.6):
    """One mask holding many discs of radius r."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for (x, y) in pts:
        d.ellipse([X0 + (x - r) * U, (y - r) * U, X0 + (x + r) * U, (y + r) * U], fill=255)
    return _soft(im, soft)


def ells(lst, soft=0.6):
    """One mask holding many ellipses (x, y, rx, ry)."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for (x, y, rx, ry) in lst:
        d.ellipse([X0 + (x - rx) * U, (y - ry) * U, X0 + (x + rx) * U, (y + ry) * U], fill=255)
    return _soft(im, soft)


def polys(lst, soft=0.6):
    """One mask holding many polygons."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for pts in lst:
        d.polygon([(X0 + x * U, y * U) for x, y in pts], fill=255)
    return _soft(im, soft)


def capsules(segs, w, soft=0.6):
    """One mask holding many round-capped segments (sausages, logs, knots on a line)."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    ww = max(1, int(round(w * U)))
    r = w * U / 2.0
    for (a, b) in segs:
        A = (X0 + a[0] * U, a[1] * U)
        B = (X0 + b[0] * U, b[1] * U)
        d.line([A, B], fill=255, width=ww)
        for (x, y) in (A, B):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return _soft(im, soft)


def walk(pts, step):
    """Points at equal arc-length spacing along a polyline."""
    out = [tuple(pts[0])]
    acc = 0.0
    for (a, b) in zip(pts[:-1], pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        while seg > 1e-9 and acc + seg >= step:
            t = (step - acc) / seg
            a = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            out.append(a)
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            acc = 0.0
        acc += seg
    return out


def boxes(lst, soft=0.6):
    """One mask holding many axis-aligned rectangles (x0, y0, x1, y1)."""
    return polys([[(a, b), (c, b), (c, d), (a, d)] for (a, b, c, d) in lst], soft)


def taper(p0, p1, w0, w1, soft=0.6):
    """Tapered bar from p0 (width w0) to p1 (width w1)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    return poly([(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
                 (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)], soft)


def aim(m, x0, y0, x1, y1):
    """Rotate a mask drawn along +x from (x0, y0) so that it points at (x1, y1)."""
    return rot(m, -math.degrees(math.atan2(y1 - y0, x1 - x0)), x0, y0)


def rpt(p, deg, cx, cy):
    """Rotate a point the same way rot() rotates a mask (positive = counter-clockwise on screen)."""
    a = math.radians(deg)
    dx, dy = p[0] - cx, p[1] - cy
    return (cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a))


def smooth(pts, n=6):
    """Catmull-Rom interpolation of a polyline -> a denser, rounded list of points."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def script(cv, x0, y0, x1, y1, rows, col='#3a2a1c', a=0.7, w=0.008, clip=None, slope=0.0, draw=True):
    """Rows of broken strokes that read as handwriting (never real text). draw=False only returns the mask."""
    segs = []
    for r in range(rows):
        y = y0 + (y1 - y0) * (r + 0.5) / rows
        x = x0
        end = x1 - (x1 - x0) * (0.35 * cv.rng.random() if r == rows - 1 else 0.06 * cv.rng.random())
        while x < end - 0.012:
            L = (x1 - x0) * (0.10 + 0.16 * cv.rng.random())
            xe = min(end, x + L)
            segs.append(((x, y + slope * (x - x0)), (xe, y + slope * (xe - x0))))
            x = xe + (x1 - x0) * 0.035
    m = strokes(segs, w)
    if clip is not None:
        m = m * clip
    if draw:
        cv.over(col, m * a)
    return m


def openbook(cv, cx, cy, s, cover='#6a3a22', paper='#f3e9cf', edge='#cdbd96'):
    """Open book seen from the front; returns pg(sgn, u, v) mapping page coordinates (u from the gutter, v down) to the canvas."""
    cv.shape(poly([(cx - s * 0.52, cy - s * 0.26), (cx, cy - s * 0.2), (cx + s * 0.52, cy - s * 0.26), (cx + s * 0.52, cy + s * 0.27), (cx, cy + s * 0.34),
                   (cx - s * 0.52, cy + s * 0.27)]), cover, bevel=0.014, shadow=0.55, sh_off=(0.016, 0.026), sh_blur=0.03)
    cv.shape(poly([(cx - s * 0.485, cy - s * 0.27), (cx, cy - s * 0.205), (cx + s * 0.485, cy - s * 0.27), (cx + s * 0.485, cy + s * 0.245), (cx, cy + s * 0.31),
                   (cx - s * 0.485, cy + s * 0.245)]), edge, bevel=0.008, shadow=0, outline=0.3)

    def pg(sgn, u, v):
        ya = (cy - s * 0.225) + (-s * 0.065) * u
        yb = (cy + s * 0.285) + (-s * 0.06) * u
        return (cx + sgn * s * 0.47 * u, ya + (yb - ya) * v)

    for sgn in (-1, 1):
        cv.shape(poly([pg(sgn, 0, 0), pg(sgn, 1, 0), pg(sgn, 1, 1), pg(sgn, 0, 1)]), paper, bevel=0.02, depth=0.8, shadow=0.15, gloss=0.1)
    return pg


def masonry(x0, y0, x1, y1, dy, dx, w=0.005):
    """Mask of running-bond joints over a rectangle."""
    segs = []
    r = 0
    y = y0
    while y < y1 - 1e-6:
        segs.append(((x0, y), (x1, y)))
        x = x0 + (dx / 2 if r % 2 else 0)
        while x < x1:
            segs.append(((x, y), (x, min(y1, y + dy))))
            x += dx
        y += dy
        r += 1
    return strokes(segs, w)


GLYPHS = [
    [((0.5, 0), (0, 1)), ((0.5, 0), (1, 1))],                                   # lambda
    [((0, 0), (1, 0)), ((0.5, 0), (0.5, 1))],                                   # tau
    [((0, 1), (0, 0)), ((0, 0), (1, 1)), ((1, 1), (1, 0))],                     # nu
    [((0, 0), (1, 1)), ((1, 0), (0, 1))],                                       # chi
    [((0, 1), (0, 0)), ((0, 0), (1, 0)), ((1, 0), (1, 1))],                     # pi
    [((0.5, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (0.5, 0))],                 # delta
    [((1, 0), (0, 0)), ((0, 0), (0, 1)), ((0, 1), (1, 1)), ((0, 0.5), (0.7, 0.5))],   # epsilon
    [((1, 0), (0, 0)), ((0, 0), (0.55, 0.5)), ((0.55, 0.5), (0, 1)), ((0, 1), (1, 1))],  # sigma
    [((0, 0), (0, 1)), ((1, 0), (0, 0.5)), ((0, 0.5), (1, 1))],                 # kappa
    [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 0.5), (1, 0.5))],                 # eta
]


def glyph_segs(rng, x, y, w, h):
    """Stroke segments of a random letter-like mark in the box (x, y, w, h)."""
    g = GLYPHS[int(rng.integers(0, len(GLYPHS)))]
    return [((x + a[0] * w, y + a[1] * h), (x + b[0] * w, y + b[1] * h)) for a, b in g]


def hanzi_segs(rng, x, y, w, h):
    """Stroke segments of an abstract brush-character-like mark in the box (x, y, w, h)."""
    s = []
    for k in range(2 + int(rng.integers(0, 2))):
        yy = y + h * (0.12 + 0.76 * rng.random())
        s.append(((x + w * 0.12 * rng.random(), yy), (x + w * (0.88 + 0.12 * rng.random()), yy)))
    xx = x + w * (0.3 + 0.4 * rng.random())
    s.append(((xx, y), (xx, y + h)))
    if rng.random() < 0.6:
        s.append(((x + w * 0.5, y + h * 0.4), (x + w * (0.05 if rng.random() < 0.5 else 0.95), y + h)))
    return s


def person(cv, cx, base, s, robe='#3a4a7a', skin='#e0b890', hat=None, shadow=0.25):
    """Small robed standing figure of height s."""
    body = poly([(cx - s * 0.17, base - s * 0.75), (cx + s * 0.17, base - s * 0.75), (cx + s * 0.25, base), (cx - s * 0.25, base)])
    cv.shape(body, robe, bevel=s * 0.09, shadow=shadow, sh_off=(0.006, 0.008), sh_blur=0.008, ow=0.006, outline=0.5)
    cv.shape(ell(cx, base - s * 0.86, s * 0.12, s * 0.13), skin, bevel=s * 0.06, shadow=0, ow=0.005, outline=0.45)
    if hat:
        cv.shape(union(ell(cx, base - s * 0.93, s * 0.13, s * 0.07), rect(cx - s * 0.2, base - s * 0.93, cx + s * 0.2, base - s * 0.9)),
                 hat, bevel=s * 0.03, shadow=0, ow=0.005, outline=0.4)


def courier(cv, cx, base, s, d=1, horse='#4a2c1a', tunic='#2f4f9a', cape='#b3261e', legs='#e6dcc0', cap='#e6c24a'):
    """Galloping horse with a rider; s = overall height, d = +1 facing right / -1 facing left."""
    def P(u, v):
        return (cx + d * u * s, base - v * s)

    def L(pts, w):
        return line([P(u, v) for u, v in pts], w * s)

    def G(pts):
        return poly([P(u, v) for u, v in pts])

    def E(u, v, ru, rv):
        x, y = P(u, v)
        return ell(x, y, ru * s, rv * s)

    k = s / 0.4
    cv.mul(blur(ell(cx, base + 0.01 * s, 0.55 * s, 0.04 * s), 0.012), 0.45)
    cv.shape(G([(0.12, 1.00), (-0.10, 1.03), (-0.46, 0.93), (-0.54, 0.76), (-0.30, 0.82), (-0.04, 0.78)]), cape,
             bevel=0.014 * k, shadow=0.2, ow=0.008)
    far = union(L([(0.20, 0.44), (0.37, 0.30), (0.50, 0.19)], 0.05), L([(-0.22, 0.44), (-0.39, 0.29), (-0.55, 0.20)], 0.05))
    cv.shape(far, darken(horse, 0.4), bevel=0.006, shadow=0, outline=0.5, ow=0.006)
    body = union(E(0.17, 0.54, 0.16, 0.15), E(-0.18, 0.55, 0.17, 0.15), G([(-0.2, 0.69), (0.2, 0.68), (0.2, 0.40), (-0.2, 0.41)]),
                 G([(0.13, 0.66), (0.30, 0.46), (0.49, 0.80), (0.38, 0.93)]),
                 G([(0.36, 0.93), (0.44, 0.97), (0.67, 0.78), (0.64, 0.69), (0.54, 0.72), (0.44, 0.80)]),
                 G([(0.37, 0.94), (0.385, 1.04), (0.43, 0.96)]),
                 L([(0.24, 0.46), (0.44, 0.40), (0.63, 0.34)], 0.055), L([(-0.26, 0.48), (-0.46, 0.40), (-0.65, 0.36)], 0.055))
    cv.shape(body, horse, bevel=0.03 * k, depth=1.2, gloss=0.3, shadow=0.2, ow=0.008)
    hair = union(L([(-0.33, 0.63), (-0.50, 0.69), (-0.70, 0.60)], 0.065), G([(0.12, 0.70), (0.34, 0.95), (0.29, 0.97), (0.07, 0.74)]))
    cv.shape(hair, '#1c120c', bevel=0.008 * k, shadow=0, outline=0.3, ow=0.006)
    cv.shape(L([(0.02, 0.68), (0.09, 0.43)], 0.07), legs, bevel=0.01 * k, shadow=0, ow=0.006)
    cv.shape(G([(-0.07, 0.68), (0.09, 0.68), (0.23, 0.98), (0.06, 1.03)]), tunic, bevel=0.016 * k, shadow=0.15, ow=0.008)
    cv.shape(L([(0.15, 0.94), (0.33, 0.82)], 0.055), lighten(tunic, 0.12), bevel=0.008 * k, shadow=0, ow=0.006)
    cv.shape(E(0.21, 1.085, 0.068, 0.072), '#c98a5a', bevel=0.012 * k, shadow=0, ow=0.006)
    cv.shape(G([(0.125, 1.10), (0.20, 1.20), (0.29, 1.11), (0.21, 1.085)]), cap, bevel=0.008 * k, shadow=0, ow=0.006)


def croof_mask(cx, ye, w, h, rw=0.5, up=0.3):
    """Chinese roof seen from the front: sagging eave line with upturned corners, concave slopes, flat ridge."""
    pts = []
    n = 10
    for i in range(n + 1):
        t = -1 + 2 * i / n
        pts.append((cx + t * w / 2, ye - (abs(t) ** 2.5) * h * up))
    yt = ye - h * up
    for i in range(1, n + 1):
        s = i / n
        pts.append((cx + w / 2 - (w / 2 - w * rw / 2) * s, yt - (h - h * up) * s ** 1.7))
    for i in range(n, 0, -1):
        s = i / n
        pts.append((cx - w / 2 + (w / 2 - w * rw / 2) * s, yt - (h - h * up) * s ** 1.7))
    return poly(pts)


def croof(cv, cx, ye, w, h, col='#3f4a58', ridge=None, rw=0.5, up=0.3, tiles=True, shadow=0.35):
    m = croof_mask(cx, ye, w, h, rw, up)
    cv.shape(m, col, bevel=min(0.02, h * 0.3), depth=1.2, gloss=0.3, shadow=shadow)
    if tiles:
        segs = []
        n = max(6, int(w / 0.03))
        for i in range(1, n):
            t = -1 + 2 * i / n
            segs.append(((cx + t * w * rw / 2, ye - h), (cx + t * w / 2 * 0.96, ye)))
        cv.mul(strokes(segs, 0.004) * m, 0.28)
    rc = ridge if ridge is not None else darken(col, 0.25)
    cv.shape(rrect(cx - w * rw / 2 - 0.012, ye - h - 0.012, cx + w * rw / 2 + 0.012, ye - h + 0.012, 0.01), rc, bevel=0.008, shadow=0, gloss=0.4)
    return m


def willow(cv, cx, base, s, leaf='#86b04a', trunk='#5a4030'):
    cv.shape(line([(cx, base), (cx - s * 0.04, base - s * 0.4), (cx + s * 0.02, base - s * 0.74)], s * 0.075), trunk, bevel=0.006, shadow=0.15)
    m = ell(cx, base - s * 0.78, s * 0.38, s * 0.2)
    segs = []
    for i in range(8):
        t = -1 + 2 * i / 7
        x = cx + t * s * 0.36
        L = s * (0.56 - 0.2 * abs(t)) * (0.8 + 0.35 * cv.rng.random())
        m = union(m, ell(x, base - s * 0.76 + L * 0.5, s * 0.07, L * 0.5))
        segs.append(((x, base - s * 0.8), (x + s * 0.01, base - s * 0.76 + L)))
    cv.shape(m, leaf, bevel=0.02, shadow=0.2)
    cv.mul(strokes(segs, 0.006) * m, 0.2)


def stonepine(cv, cx, base, s, leaf='#2f6a3a'):
    cv.shape(line([(cx, base), (cx + s * 0.03, base - s * 0.5), (cx - s * 0.01, base - s * 0.76)], s * 0.055), '#6a4a34', bevel=0.006, shadow=0.15)
    m = union(ell(cx, base - s * 0.85, s * 0.36, s * 0.14), ell(cx - s * 0.18, base - s * 0.79, s * 0.2, s * 0.1), ell(cx + s * 0.2, base - s * 0.8, s * 0.2, s * 0.1))
    cv.shape(m, leaf, bevel=0.03, depth=1.2, shadow=0.2)


def cypress(cv, cx, base, s, leaf='#274f33'):
    cv.shape(rect(cx - s * 0.02, base - s * 0.12, cx + s * 0.02, base), '#5a4030', bevel=0.004, shadow=0.1)
    m = poly([(cx - s * 0.1, base - s * 0.1), (cx - s * 0.12, base - s * 0.45), (cx - s * 0.06, base - s * 0.82), (cx, base - s),
              (cx + s * 0.06, base - s * 0.82), (cx + s * 0.12, base - s * 0.45), (cx + s * 0.1, base - s * 0.1)], soft=1.5)
    cv.shape(m, leaf, bevel=s * 0.07, depth=1.2, shadow=0.2)


def bush(cv, cx, base, s, leaf='#3a7a3a'):
    m = union(ell(cx, base - s * 0.45, s * 0.5, s * 0.45), ell(cx - s * 0.45, base - s * 0.25, s * 0.35, s * 0.28), ell(cx + s * 0.45, base - s * 0.28, s * 0.38, s * 0.3))
    cv.shape(m * band(-1, base + 0.004), leaf, bevel=0.03, depth=1.1, shadow=0.2)


def seal(cv, cx, cy, r, col='#b3261e', emblem=True):
    """Wax seal: blobby disc with a pressed centre."""
    m = ell(cx, cy, r * 0.92)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        m = union(m, ell(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a), r * 0.3))
    cv.shape(m, col, bevel=r * 0.45, depth=1.3, gloss=0.6, shadow=0.4)
    cv.shape(ell(cx, cy, r * 0.62), darken(col, 0.1), bevel=r * 0.18, depth=-0.9, gloss=0.25, shadow=0, outline=0.3, ow=0.006)
    if emblem:
        e = union(rect(cx - r * 0.07, cy - r * 0.4, cx + r * 0.07, cy + r * 0.4), rect(cx - r * 0.4, cy - r * 0.07, cx + r * 0.4, cy + r * 0.07),
                  ring(cx, cy, r * 0.3, r * 0.3, r * 0.08))
        cv.shape(e, lighten(col, 0.18), bevel=r * 0.05, gloss=0.5, shadow=0, outline=0.25, ow=0.005)


def quill(cv, x0, y0, x1, y1, w=0.08, col='#f4f0e4'):
    """Feather pen from the nib (x0, y0) to the feather tip (x1, y1)."""
    L = math.hypot(x1 - x0, y1 - y0)
    vane = poly([(x0 + L * 0.24, y0), (x0 + L * 0.42, y0 - w * 0.5), (x0 + L * 0.8, y0 - w * 0.46), (x0 + L, y0 - w * 0.06),
                 (x0 + L * 0.92, y0 + w * 0.32), (x0 + L * 0.55, y0 + w * 0.44), (x0 + L * 0.32, y0 + w * 0.22)], soft=1.2)
    shaft = taper((x0, y0), (x0 + L * 0.97, y0 - w * 0.02), 0.012, 0.006)
    nib = poly([(x0, y0), (x0 + L * 0.08, y0 - 0.008), (x0 + L * 0.08, y0 + 0.008)])
    cv.shape(aim(vane, x0, y0, x1, y1), col, bevel=w * 0.22, depth=0.9, gloss=0.2, shadow=0.3)
    barbs = strokes([((x0 + L * (0.3 + 0.07 * i), y0), (x0 + L * (0.36 + 0.07 * i), y0 - w * 0.42)) for i in range(9)] +
                    [((x0 + L * (0.34 + 0.07 * i), y0), (x0 + L * (0.4 + 0.07 * i), y0 + w * 0.36)) for i in range(8)], 0.004)
    cv.mul(aim(barbs * vane, x0, y0, x1, y1), 0.22)
    cv.shape(aim(shaft, x0, y0, x1, y1), '#d9cfb4', bevel=0.004, shadow=0, outline=0.3, ow=0.005)
    cv.shape(aim(nib, x0, y0, x1, y1), '#3a2a1c', bevel=0, shadow=0, outline=0)


def rollscroll(cv, xa, ya, xb, thick, col='#dcc48c'):
    """A rolled-up scroll lying horizontally from xa to xb with its top edge at ya."""
    cv.shape(rrect(xa, ya, xb, ya + thick, thick * 0.4), col, bevel=thick * 0.45, depth=1.5, gloss=0.25, shadow=0.45)
    cv.shape(ell(xb - thick * 0.12, ya + thick / 2, thick * 0.2, thick * 0.46), darken(col, 0.28), bevel=0.006, shadow=0, outline=0.4, ow=0.006)
    cv.over(lighten(col, 0.1), ring(xb - thick * 0.12, ya + thick / 2, thick * 0.09, thick * 0.22, 0.006) * 0.8)


# ====================================================================== CLASSICAL WONDERS
def hz_euclids_elements():
    cv = Canvas(2101)
    K.interior(cv, '#10222c', '#3f7482', cy=0.52)
    x0, x1, y0, y1 = 0.15, 0.85, 0.27, 0.855
    if WIDE:
        # wax tablet with stylus, left; rolled scrolls and an oil lamp, right
        cv.shape(rot(rrect(-0.215, 0.36, -0.035, 0.66, 0.012), 8, -0.125, 0.51), '#6a4426', bevel=0.014, shadow=0.5)
        wax = rot(rect(-0.195, 0.385, -0.055, 0.635), 8, -0.125, 0.51)
        cv.shape(wax, '#2f3a2c', bevel=0.01, depth=-0.8, shadow=0, gloss=0.1, outline=0.4)
        scr = strokes([((-0.17, 0.60), (-0.08, 0.60)), ((-0.17, 0.60), (-0.125, 0.47)), ((-0.125, 0.47), (-0.08, 0.60)),
                       ((-0.18, 0.43), (-0.07, 0.43)), ((-0.18, 0.41), (-0.11, 0.41))], 0.006)
        cv.over('#c9d2b0', rot(scr, 8, -0.125, 0.51) * 0.7)
        cv.shape(taper((-0.16, 0.80), (0.02, 0.72), 0.016, 0.006), '#c9a14a', bevel=0.006, gloss=0.6, shadow=0.4)
        rollscroll(cv, 1.00, 0.34, 1.21, 0.07)
        rollscroll(cv, 0.98, 0.43, 1.19, 0.075, '#e2cc98')
        rollscroll(cv, 1.02, 0.25, 1.20, 0.065, '#d2b87c')
        cv.shape(union(ell(1.09, 0.74, 0.085, 0.045), poly([(1.15, 0.72), (1.21, 0.705), (1.215, 0.735), (1.15, 0.765)])), '#b5673c',
                 bevel=0.03, depth=1.3, gloss=0.4, shadow=0.5)
        cv.shape(ring(1.0, 0.735, 0.022, 0.022, 0.012), '#b5673c', bevel=0.005, shadow=0.3)
        cv.shape(ell(1.09, 0.73, 0.03, 0.014), '#3a2218', bevel=0.004, depth=-1, shadow=0, gloss=0)
        K.flame(cv, 1.21, 0.715, 0.11)
    # papyrus sheet
    fib = 0.5 + 0.5 * np.sin(YN * 240 + noise(cv.rng, 5, 2) * 9)
    pap = np.clip(tex(cv, '#ead7a6', 0.16, 9) * (0.94 + 0.08 * fib[..., None]), 0, 1)
    sheet = rect(x0, y0, x1, y1)
    cv.shape(sheet, pap, bevel=0.01, shadow=0.5, sh_off=(0.016, 0.026), sh_blur=0.03)
    cv.mul(blur(union(rect(x0, y0, x0 + 0.06, y1), rect(x1 - 0.06, y0, x1, y1)), 0.02) * sheet, 0.28)
    # the diagram: a triangle inscribed in a circle
    ink = '#6b2418'
    dx, dy, R = 0.455, 0.535, 0.19
    tri = [(dx + R * math.cos(math.radians(a)), dy + R * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    cv.over(ink, union(ring(dx, dy, R, R, 0.017), line(tri + [tri[0]], 0.017)) * 0.92)
    cv.over(ink, strokes([((dx, dy), p) for p in tri], 0.007) * 0.6)
    cv.over(ink, ell(dx, dy, 0.013) * 0.95)
    script(cv, 0.705, 0.36, 0.80, 0.70, 7, col=ink, a=0.55, w=0.007)
    # the two rolls
    for xr in (x0, x1):
        for yk in (y0 - 0.05, y1 + 0.05):
            cv.shape(union(rect(xr - 0.012, min(yk, yk + 0.0) - 0.012, xr + 0.012, yk + 0.012), ell(xr, yk + (0.012 if yk > 0.5 else -0.012), 0.02)),
                     '#7a4a2a', bevel=0.01, shadow=0.3, gloss=0.4)
        cv.shape(rrect(xr - 0.05, y0 - 0.035, xr + 0.05, y1 + 0.035, 0.03), '#dcc48c', bevel=0.05, depth=1.5, gloss=0.3, shadow=0.5)
        cv.mul(strokes([((xr - 0.05, y0 - 0.012), (xr + 0.05, y0 - 0.012)), ((xr - 0.05, y1 + 0.012), (xr + 0.05, y1 + 0.012))], 0.006), 0.3)
    # straightedge
    rul = rot(rrect(0.205, 0.765, 0.795, 0.818, 0.006), 2.5, 0.5, 0.79)
    cv.shape(rul, '#c9995c', bevel=0.012, gloss=0.35, shadow=0.45)
    ticks = strokes([((0.225 + 0.0285 * i, 0.765), (0.225 + 0.0285 * i, 0.783 if i % 5 else 0.795)) for i in range(20)], 0.005)
    cv.mul(rot(ticks, 2.5, 0.5, 0.79) * rul, 0.5)
    # compass standing on the centre and on the circle
    hx, hy = 0.55, 0.20
    bronze = '#dba640'
    for tip in ((dx, dy), (dx + R, dy)):
        mid = (hx + (tip[0] - hx) * 0.72, hy + (tip[1] - hy) * 0.72)
        cv.shape(taper((hx, hy), mid, 0.04, 0.026), bronze, bevel=0.012, depth=1.3, gloss=0.7, shadow=0.45)
        cv.shape(taper(mid, tip, 0.02, 0.002), '#d5dde4', bevel=0.006, gloss=0.8, shadow=0.35, ow=0.007)
    cv.shape(rrect(hx - 0.014, hy - 0.095, hx + 0.014, hy - 0.02, 0.01), bronze, bevel=0.01, gloss=0.7, shadow=0.35)
    cv.shape(ell(hx, hy, 0.04), lighten(bronze, 0.12), bevel=0.02, depth=1.4, gloss=0.8, shadow=0.35)
    cv.shape(ell(hx, hy, 0.013), '#7a5a1c', bevel=0.005, shadow=0, gloss=0.3)
    return fin(cv, 'gold', 'gold')


def hz_spartan_scytale():
    cv = Canvas(2102)
    K.interior(cv, '#14170e', '#56603c', cy=0.44)
    sx, sy, sr = 0.5, 0.445, 0.335
    if WIDE:
        # crossed spears behind the shield, a bronze helmet to the right
        for d in (-1, 1):
            a, b = (sx - d * 0.74, 0.97), (sx + d * 0.62, 0.05)
            cv.shape(line([a, b], 0.02), '#7a5230', bevel=0.007, shadow=0.4)
            tipm = poly([(0, -0.028), (0.11, 0), (0, 0.028), (-0.03, 0)])
            tipm = aim(shift(tipm, b[0], b[1]), b[0], b[1], b[0] + (b[0] - a[0]), b[1] + (b[1] - a[1]))
            cv.shape(tipm, '#c9d2da', bevel=0.012, gloss=0.8, shadow=0.35)
        hx, hy = 1.07, 0.70
        cv.shape(arc(hx - 0.01, hy - 0.10, 0.13, 0.13, 185, 345, 0.05), '#a8261e', bevel=0.02, shadow=0.4)
        helm = union(ell(hx, hy - 0.02, 0.105, 0.115), poly([(hx - 0.105, hy - 0.02), (hx + 0.105, hy - 0.02), (hx + 0.085, hy + 0.17), (hx + 0.02, hy + 0.19),
                                                              (hx + 0.02, hy + 0.06), (hx - 0.02, hy + 0.06), (hx - 0.02, hy + 0.19), (hx - 0.085, hy + 0.17)]))
        cv.shape(helm, '#d9a441', bevel=0.04, depth=1.4, gloss=0.7, shadow=0.5)
        cv.shape(union(ell(hx - 0.05, hy + 0.02, 0.03, 0.016), ell(hx + 0.05, hy + 0.02, 0.03, 0.016)), '#1a1208', bevel=0.004, depth=-1, shadow=0, gloss=0)
    # hoplite shield: bronze rim, crimson face, the lambda of Lakedaimon
    cv.shape(ell(sx, sy, sr), agrad('#f0c268', '#8a5a20', 55), bevel=0.03, depth=1.4, gloss=0.6, shadow=0.55, sh_off=(0.016, 0.028), sh_blur=0.03)
    cv.shape(ell(sx, sy, sr * 0.87), rgrad(sx - 0.1, sy - 0.13, sr * 1.25, '#d63a30', '#7e1612'), bevel=sr * 0.45, depth=0.6, gloss=0.2, shadow=0, outline=0.45, grad=0)
    lam = union(poly([(sx - 0.036, sy - 0.215), (sx + 0.036, sy - 0.215), (sx - 0.112, sy + 0.185), (sx - 0.186, sy + 0.185)]),
                poly([(sx - 0.036, sy - 0.215), (sx + 0.036, sy - 0.215), (sx + 0.186, sy + 0.185), (sx + 0.112, sy + 0.185)]))
    cv.shape(lam, '#f2cc66', bevel=0.016, depth=1.3, gloss=0.7, shadow=0.4, sh_off=(0.008, 0.012), sh_blur=0.01)
    # the scytale: wooden baton with a leather strip wound round it, drawn level and then tilted
    bx, by, ang = 0.5, 0.775, 9
    ya, yb = by - 0.052, by + 0.052
    body = rrect(0.105, ya, 0.895, yb, 0.03)
    quads, segs = [], []
    n = 8
    pitch = 0.62 / n
    for i in range(n):
        xa = 0.19 + i * pitch
        quads.append([(xa, yb + 0.006), (xa + pitch * 0.9, yb + 0.006), (xa + pitch * 0.9 + 0.03, ya - 0.006), (xa + 0.03, ya - 0.006)])
        for (yy, hh) in ((ya + 0.012, 0.034), (ya + 0.058, 0.034)):
            off = 0.03 * (yb - (yy + hh / 2)) / (yb - ya)
            segs += glyph_segs(cv.rng, xa + off + 0.02, yy, 0.03, hh)
    strip = polys(quads)
    marks = strokes(segs, 0.007)
    tail = line([(0.21, by + 0.03), (0.178, by + 0.085), (0.205, by + 0.118), (0.255, by + 0.105)], 0.03)
    R_ = lambda m: rot(m, ang, bx, by)
    cv.shape(R_(tail), '#cdb684', bevel=0.008, shadow=0.35, ow=0.007)
    cv.shape(R_(body), '#8a5a34', bevel=0.05, depth=1.5, gloss=0.35, shadow=0.55, sh_off=(0.014, 0.024), sh_blur=0.025)
    sm = R_(strip)
    cv.shape(sm, '#ead9ae', bevel=0.012, shadow=0, outline=0.6, ow=0.006, gloss=0.15)
    cv.mul(R_(rect(0.1, by + 0.012, 0.9, yb + 0.02, 6.0)) * sm, 0.38)
    cv.add('#ffffff', R_(rect(0.1, ya + 0.012, 0.9, ya + 0.03, 4.0)) * sm * 0.18)
    cv.over('#3a2216', R_(marks) * sm * 0.9)
    for xe in (0.105, 0.895):
        cv.shape(R_(ell(xe, by, 0.012, 0.045)), '#6a4426', bevel=0.006, shadow=0, outline=0.3, ow=0.005)
    return fin(cv, 'gold', 'gold')


def hz_helepolis():
    cv = Canvas(2103)
    sky2(cv, '#3c2e48', '#f29a52', '#2a2026', horizon=0.82, clouds=0.5)
    g = np.clip(1 - np.hypot((XN - 0.12) / 0.8, (YN - 0.80) / 0.36), 0, 1) ** 1.5
    cv.add('#ff7a2c', g * 0.55)
    K.puff(cv, 0.10, 0.50, 0.11, n=5, col='#3a3030', drift=(0.035, -0.075), a=0.7)
    if WIDE:
        K.puff(cv, -0.16, 0.46, 0.09, n=5, col='#3a3030', drift=(0.03, -0.07), a=0.6)
        K.puff(cv, 1.12, 0.52, 0.08, n=4, col='#4a3c38', drift=(0.03, -0.06), a=0.5)
    K.land(cv, '#7a6444', 0.82, haze_col='#f0b070', haze=0.35)
    # the city wall in the background
    wc = '#c9b089'
    wx0, wx1 = XMIN - 0.05, XMAX + 0.05
    K.wall(cv, wx0, wx1, 0.84, 0.25, wc, n=int(round((wx1 - wx0) / 0.085)))
    cv.mul(masonry(wx0, 0.60, wx1, 0.84, 0.04, 0.075, 0.004), 0.16)
    for tx in ([0.16] + ([-0.14, 1.08] if WIDE else [])):
        K.tower(cv, tx, 0.84, 0.37, 0.14, lighten(wc, 0.05), roof='crenel', windows=1)
    # the Helepolis: tapering nine-storey tower clad in iron plates
    cx, top, base = 0.585, 0.20, 0.80
    hb, ht = 0.19, 0.115
    iron, iron_d = '#5b6874', '#333c46'
    def hw(y):
        return ht + (hb - ht) * (y - top) / (base - top)
    side = poly([(cx + ht, top), (cx + ht + 0.045, top + 0.022), (cx + hb + 0.07, base), (cx + hb, base)])
    front = poly([(cx - hb, base), (cx - ht, top), (cx + ht, top), (cx + hb, base)])
    # wheels behind the hull skirt
    for wxx, wr, dark in ((cx + hb + 0.04, 0.058, 0.3), (cx - 0.135, 0.074, 0), (cx, 0.074, 0), (cx + 0.135, 0.074, 0)):
        wy = 0.925 - wr
        cv.shape(ell(wxx, wy, wr), darken('#a06c3c', dark), bevel=0.016, shadow=0.4, gloss=0.2)
        cv.shape(ring(wxx, wy, wr * 0.93, wr * 0.93, wr * 0.16), '#2a2a2e', bevel=0.004, shadow=0, outline=0, gloss=0.4)
        cv.mul(strokes([((wxx - wr * 0.8, wy), (wxx + wr * 0.8, wy)), ((wxx, wy - wr * 0.8), (wxx, wy + wr * 0.8))], 0.008), 0.45)
        cv.shape(ell(wxx, wy, wr * 0.24), '#3a3a40', bevel=0.008, shadow=0, gloss=0.5)
    cv.shape(side, iron_d, bevel=0.012, shadow=0.4)
    cv.shape(front, vgrad(lighten(iron, 0.12), darken(iron, 0.12), top, base), bevel=0.016, depth=1.2, gloss=0.35, shadow=0.4)
    ns = 6
    segs, rv, ports, flaps = [], [], [], []
    for i in range(ns + 1):
        y = top + (base - top) * i / ns
        if 0 < i < ns:
            segs.append(((cx - hw(y), y), (cx + hw(y), y)))
            segs.append(((cx + hw(y), y), (cx + hw(y) + 0.045 + 0.025 * i / ns, y + 0.02)))
        if i < ns:
            y2 = y + (base - top) / ns
            ym = (y + y2) / 2
            w_ = hw(ym)
            for k in (-1, 0, 1):
                xs = cx + k * w_ * 0.66 + (w_ * 0.33 if i % 2 else 0) * (1 if k < 1 else -2)
                segs.append(((xs, y), (xs, y2)))
            for k in range(7):
                rv.append((cx - w_ * 0.92 + k * w_ * 1.84 / 6, y + 0.012))
            for k in ((-0.5, 0.5) if i < ns - 1 else (-0.62, 0.62)):
                px, pw, ph = cx + k * w_, 0.024 + 0.004 * i, 0.042
                ports.append((px - pw, ym - ph * 0.3, px + pw, ym + ph * 0.7))
                flaps.append([(px - pw - 0.004, ym - ph * 0.3), (px + pw + 0.004, ym - ph * 0.3), (px + pw + 0.01, ym - ph * 0.72), (px - pw - 0.01, ym - ph * 0.72)])
    cv.mul(strokes(segs, 0.006) * union(front, side), 0.42)
    cv.add('#dfe8f0', dots(rv, 0.0045) * front * 0.5)
    cv.shape(boxes(ports), '#14100e', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.4, ow=0.005)
    cv.shape(polys(flaps), lighten(iron, 0.3), bevel=0.005, shadow=0.3, sh_off=(0.004, 0.008), sh_blur=0.006, ow=0.005, gloss=0.5)
    # ram door at the foot, fighting platform on top
    cv.shape(union(rect(cx - 0.045, base - 0.075, cx + 0.045, base), ell(cx, base - 0.075, 0.045)), '#1a1412', bevel=0.006, depth=-1, shadow=0, gloss=0)
    cv.shape(rect(cx - hb - 0.02, base - 0.012, cx + hb + 0.02, base + 0.03), '#6a4a2c', bevel=0.01, shadow=0.3)
    cv.shape(rect(cx - ht - 0.03, top - 0.03, cx + ht + 0.035, top + 0.012), lighten(iron, 0.1), bevel=0.01, shadow=0.3, gloss=0.4)
    cv.shape(boxes([(cx - ht - 0.03 + 0.068 * i, top - 0.075, cx - ht - 0.03 + 0.068 * i + 0.042, top - 0.025) for i in range(5)]),
             lighten(iron, 0.1), bevel=0.008, shadow=0.2, gloss=0.4)
    cv.shape(rect(cx - 0.004, top - 0.17, cx + 0.004, top - 0.07), '#2a2420', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(cx, top - 0.17), (cx + 0.085, top - 0.15), (cx + 0.05, top - 0.13), (cx + 0.085, top - 0.105), (cx, top - 0.105)]), '#b02a22', bevel=0.006, shadow=0.2)
    if WIDE:
        for (px, pb, ps, col) in ((0.93, 0.93, 0.11, '#7a2c24'), (1.0, 0.96, 0.12, '#5a4a3a'), (1.16, 0.92, 0.10, '#7a2c24'), (-0.06, 0.95, 0.12, '#5a4a3a'), (0.02, 0.92, 0.10, '#7a2c24')):
            person(cv, px, pb, ps, robe=col, hat='#c9a14a')
            cv.shape(line([(px + ps * 0.3, pb - ps * 0.2), (px + ps * 0.36, pb - ps * 1.5)], 0.007), '#2a2420', bevel=0, shadow=0, outline=0)
    return fin(cv, 'gold', 'gold')


def hz_examination_hall():
    cv = Canvas(2104)
    K.sky(cv, 'dawn', horizon=0.52, clouds=0.3)
    K.hills(cv, 0.47, '#77809f', 0.035)
    K.land(cv, '#cfba92', 0.52, haze_col='#f7c8a0', haze=0.3, rough=0.15)
    cx = 0.5
    jade, red = '#2a7560', '#b2322a'
    for (tx, ts) in ((0.10, 0.24), (0.90, 0.22), (0.21, 0.17), (0.80, 0.18)) + (((-0.14, 0.26), (-0.03, 0.2), (1.04, 0.2), (1.15, 0.25)) if WIDE else ()):
        K.tree(cv, tx, 0.56, ts, 'pine', leaf='#2f5f4a')
    # compound wall
    cv.shape(rect(XMIN - 0.05, 0.515, XMAX + 0.05, 0.60), '#8f3028', bevel=0.008, shadow=0.25)
    cv.shape(rect(XMIN - 0.05, 0.498, XMAX + 0.05, 0.522), '#56606a', bevel=0.008, shadow=0.15)
    # gate tower: brick podium with a red gate, two-eaved pavilion above
    cv.shape(rect(cx - 0.245, 0.455, cx + 0.245, 0.60), '#a39a8e', bevel=0.014)
    cv.mul(masonry(cx - 0.245, 0.47, cx + 0.245, 0.60, 0.022, 0.05, 0.004) * rect(cx - 0.245, 0.455, cx + 0.245, 0.60), 0.18)
    cv.shape(rect(cx - 0.26, 0.44, cx + 0.26, 0.467), '#c9c0b0', bevel=0.008, shadow=0.2)
    gate = union(rect(cx - 0.058, 0.525, cx + 0.058, 0.60), ell(cx, 0.525, 0.058))
    cv.shape(gate, '#d6291c', bevel=0.008, depth=-0.7, shadow=0, outline=0.75, gloss=0.2)
    cv.mul(rect(cx - 0.003, 0.47, cx + 0.003, 0.60) * gate, 0.5)
    cv.add('#ffd86a', dots([(cx + sx * (0.018 + 0.02 * i), 0.535 + 0.02 * j) for sx in (-1, 1) for i in range(2) for j in range(3)], 0.005) * gate * 0.9)
    cv.shape(rect(cx - 0.19, 0.36, cx + 0.19, 0.445), red, bevel=0.01, shadow=0.2)
    cv.mul(boxes([(cx - 0.165 + 0.066 * i, 0.385, cx - 0.165 + 0.066 * i + 0.034, 0.43) for i in range(6)]), 0.55)
    croof(cv, cx, 0.385, 0.62, 0.095, jade, ridge='#e6c24a')
    cv.shape(rect(cx - 0.125, 0.245, cx + 0.125, 0.30), red, bevel=0.008, shadow=0.15)
    cv.mul(boxes([(cx - 0.1 + 0.058 * i, 0.258, cx - 0.1 + 0.058 * i + 0.03, 0.29) for i in range(4)]), 0.55)
    croof(cv, cx, 0.268, 0.46, 0.105, jade, ridge='#e6c24a')
    cv.shape(union(ell(cx, 0.148, 0.016), rect(cx - 0.006, 0.15, cx + 0.006, 0.17)), '#f1cc5a', bevel=0.008, gloss=0.8, shadow=0)
    # paved avenue and the long rows of examination cells
    cv.flat(poly([(cx - 0.058, 0.60), (cx + 0.058, 0.60), (cx + 0.125, 1.01), (cx - 0.125, 1.01)], soft=1.5), '#e6d7b4', 0.7)
    ys = [0.622, 0.698, 0.786, 0.884]
    hs = [0.058, 0.068, 0.078, 0.09]
    aw = [0.066, 0.078, 0.094, 0.112]
    for j in range(4):
        y, h, a = ys[j], hs[j], aw[j]
        rh = h * 0.42
        for (xa, xb) in ((XMIN - 0.05, cx - a), (cx + a, XMAX + 0.05)):
            cv.shape(rect(xa, y + rh * 0.6, xb, y + h), '#e6dac0', bevel=0.006, shadow=0.3, sh_off=(0.006, 0.012), sh_blur=0.01)
            step = h * 0.62
            n = int((xb - xa) / step) + 1
            doors = []
            for i in range(n):
                xd = (xb - 0.012 - i * step - h * 0.34) if xb < cx else (xa + 0.012 + i * step)
                doors.append((xd, y + rh + h * 0.1, xd + h * 0.34, y + h))
            cv.over('#2a1c16', boxes(doors) * rect(xa, y, xb, y + h) * 0.9)
            cv.shape(rect(xa - 0.008, y, xb + 0.008, y + rh), '#5d6870', bevel=0.012, depth=1.3, shadow=0.25, sh_off=(0.004, 0.008), sh_blur=0.008, gloss=0.3)
    for (px, pb, ps, col) in ((0.47, 0.80, 0.075, '#2f4a7a'), (0.535, 0.90, 0.095, '#6a2f3a'), (0.455, 0.965, 0.11, '#2f5a5a')):
        person(cv, px, pb, ps, robe=col, hat='#1c1c22')
    return fin(cv, 'gold', 'gold')


def hz_royal_road():
    cv = Canvas(2105)
    K.sky(cv, 'day', horizon=0.50, clouds=0.4, sun=(0.80, 0.16, 0.05, '#fff4c0'))
    K.mountains(cv, 0.505, '#8d7fa6', n=4, height=0.17, snow=True)
    K.land(cv, '#d8b65c', 0.50, haze_col='#f3e3c0', haze=0.55, rough=0.25)
    vx, vy = 0.665, 0.508
    L0, R0 = (0.02, 1.02), (0.76, 1.02)

    def ex(y):
        t = (1.02 - y) / (1.02 - vy)
        return L0[0] + (vx - 0.012 - L0[0]) * t, R0[0] + (vx + 0.012 - R0[0]) * t

    road = poly([L0, R0, (vx + 0.012, vy), (vx - 0.012, vy)])
    cv.shape(road, tex(cv, '#d6cbb6', 0.2, 30), bevel=0.008, shadow=0.25, outline=0.45, ow=0.008, grad=0.3)
    ys = [vy + (1.02 - vy) / (1 + 0.42 * k) for k in range(16)]
    segs = []
    for k in range(1, 16):
        a, b = ex(ys[k])
        segs.append(((a, ys[k]), (b, ys[k])))
    for k in range(15):
        fr = (0.25, 0.5, 0.75) if k % 2 else (0.125, 0.375, 0.625, 0.875)
        a0, b0 = ex(ys[k])
        a1, b1 = ex(ys[k + 1])
        for f in fr:
            segs.append(((a0 + (b0 - a0) * f, ys[k]), (a1 + (b1 - a1) * f, ys[k + 1])))
    cv.mul(strokes(segs, 0.005) * road, 0.32)
    # way station with its relay banner
    sc = '#dcb47c'
    K.tree(cv, 0.725, 0.635, 0.17, 'palm')
    if WIDE:
        cv.shape(poly([(-0.13, 0.84), (-0.122, 0.70), (-0.10, 0.685), (-0.078, 0.70), (-0.07, 0.84)]), '#b9b0a0', bevel=0.012)
        cv.mul(strokes([((-0.115, 0.73 + 0.022 * i), (-0.085, 0.73 + 0.022 * i)) for i in range(4)], 0.004), 0.4)
        K.tent(cv, 1.02, 0.66, 0.11, col='#e6dcc0')
        K.tent(cv, 1.11, 0.685, 0.13, col='#c96a4a')
        K.tree(cv, 0.965, 0.64, 0.15, 'palm')
        cv.shape(rect(-0.2, 0.522, -0.13, 0.56), sc, bevel=0.006)
        cv.shape(rect(-0.15, 0.495, -0.13, 0.525), sc, bevel=0.005, shadow=0)
        for (bx, by, bs) in ((-0.19, 0.93, 0.08), (-0.03, 0.66, 0.035), (-0.2, 0.62, 0.03), (1.08, 0.86, 0.07), (1.2, 0.95, 0.08), (1.17, 0.60, 0.03)):
            bush(cv, bx, by, bs, '#8a8a3c')
    cv.shape(rect(0.76, 0.535, 0.915, 0.635), sc, bevel=0.012)
    cv.shape(rect(0.752, 0.525, 0.923, 0.548), lighten(sc, 0.1), bevel=0.006, shadow=0.15)
    cv.shape(rect(0.855, 0.455, 0.915, 0.535), sc, bevel=0.01)
    cv.shape(boxes([(0.851 + 0.025 * i, 0.435, 0.851 + 0.025 * i + 0.016, 0.46) for i in range(3)]), sc, bevel=0.005, shadow=0)
    cv.shape(union(rect(0.79, 0.585, 0.82, 0.635), ell(0.805, 0.585, 0.015)), '#3a2618', bevel=0.004, shadow=0, gloss=0, outline=0)
    cv.over('#3a2618', boxes([(0.84, 0.57, 0.855, 0.59), (0.875, 0.57, 0.89, 0.59), (0.878, 0.485, 0.892, 0.505)]) * 0.85)
    cv.shape(rect(0.883, 0.365, 0.889, 0.44), '#3a2a20', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(0.886, 0.368), (0.815, 0.385), (0.886, 0.408)]), '#e0a82c', bevel=0.006, shadow=0.2, ow=0.006)
    for (bx, by, bs) in ((0.88, 0.80, 0.06), (0.10, 0.62, 0.035), (0.33, 0.575, 0.028), (0.93, 0.95, 0.07)):
        bush(cv, bx, by, bs, '#8a8a3c')
    # the royal courier at full gallop
    K.puff(cv, 0.105, 0.87, 0.045, n=3, col='#efe0b8', drift=(-0.03, -0.012), a=0.6)
    courier(cv, 0.40, 0.875, 0.40, d=1)
    return fin(cv, 'gold', 'gold')


def hz_pantheon():
    cv = Canvas(2106)
    K.sky(cv, 'noon', horizon=0.84, clouds=0.3)
    cx = 0.5
    K.land(cv, '#bfae8c', 0.84, haze_col='#f3d9a0', haze=0.3, rough=0.15)
    if WIDE:
        for (hx, hw_, hh, rc) in ((-0.15, 0.2, 0.19, '#b5583c'), (1.15, 0.22, 0.23, '#a85a3a')):
            cv.shape(rect(hx - hw_ / 2, 0.85 - hh, hx + hw_ / 2, 0.85), '#e6d3ac', bevel=0.012)
            cv.shape(poly([(hx - hw_ / 2 - 0.02, 0.85 - hh + 0.006), (hx, 0.85 - hh - 0.065), (hx + hw_ / 2 + 0.02, 0.85 - hh + 0.006)]), rc, bevel=0.016)
            cv.over('#4a3a30', boxes([(hx - hw_ * 0.3 + i * hw_ * 0.24, 0.85 - hh * 0.68, hx - hw_ * 0.3 + i * hw_ * 0.24 + 0.022, 0.85 - hh * 0.42) for i in range(3)]) * 0.8)
        stonepine(cv, -0.02, 0.87, 0.52)
        stonepine(cv, 1.03, 0.88, 0.6)
        cypress(cv, -0.215, 0.88, 0.36)
        cypress(cv, 0.955, 0.87, 0.3)
    # rotunda drum
    dc = '#d2bb96'
    drum = rect(cx - 0.355, 0.44, cx + 0.355, 0.845)
    cv.shape(drum, hgrad(lighten(dc, 0.14), darken(dc, 0.24), cx - 0.355, cx + 0.355), bevel=0.03, depth=1.2)
    cv.mul(masonry(cx - 0.355, 0.45, cx + 0.355, 0.845, 0.03, 0.07, 0.003) * drum, 0.10)
    for y in (0.535, 0.68):
        cv.shape(rect(cx - 0.362, y, cx + 0.362, y + 0.016), lighten(dc, 0.18), bevel=0.006, shadow=0.2, sh_off=(0.0, 0.01), sh_blur=0.006)
    cv.mul(union(*[arc(cx + k * 0.105, 0.52, 0.036, 0.04, 180, 360, 0.008) for k in (-3, -2, 2, 3)]), 0.25)
    # stepped foot of the dome, the saucer dome and its oculus
    lead = '#a9b3b5'
    for (rx, y0, y1) in ((0.35, 0.412, 0.452), (0.318, 0.385, 0.42), (0.288, 0.36, 0.392)):
        cv.shape(rrect(cx - rx, y0, cx + rx, y1, 0.012), hgrad(lighten(lead, 0.12), darken(lead, 0.22), cx - rx, cx + rx), bevel=0.012, shadow=0.2)
    dm = ell(cx, 0.368, 0.262, 0.165) * band(-1, 0.37)
    cv.shape(dm, lead, bevel=0.08, depth=1.4, gloss=0.45, shadow=0.2)
    cv.shape(ell(cx, 0.214, 0.056, 0.014), '#1c1612', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.5, ow=0.006)
    bm = poly([(cx - 0.05, 0.214), (cx + 0.05, 0.214), (cx + 0.40, -0.02), (cx + 0.19, -0.02)], soft=2.5)
    cv.add('#fff0b8', blur(bm, 0.01) * 0.55)
    cv.glow(ell(cx, 0.214, 0.045, 0.012), '#fff0b8', 0.03, 0.9)
    # portico
    mar = '#efe8da'
    cv.shape(rect(cx - 0.305, 0.83, cx + 0.305, 0.872), darken(mar, 0.1), bevel=0.01)
    cv.shape(rect(cx - 0.275, 0.80, cx + 0.275, 0.836), mar, bevel=0.01, shadow=0.2)
    cv.shape(rect(cx - 0.24, 0.555, cx + 0.24, 0.802), '#4a3e34', bevel=0.006, shadow=0.3, gloss=0)
    door = rect(cx - 0.036, 0.62, cx + 0.036, 0.802)
    cv.glow(door, '#ffd27a', 0.03, 0.7)
    cv.shape(door, vgrad('#fff0b8', '#e0a040', 0.62, 0.80), bevel=0.004, shadow=0, outline=0.4, ow=0.006, gloss=0, grad=0)
    w = 0.04
    for x in (-0.213, -0.137, -0.062, 0.062, 0.137, 0.213):
        cv.shape(rrect(cx + x - w / 2, 0.555, cx + x + w / 2, 0.802, w * 0.2), '#ddd6cb', bevel=w * 0.38, depth=1.4, shadow=0.25, sh_off=(0.012, 0.004))
    cv.shape(rect(cx - 0.262, 0.508, cx + 0.262, 0.562), mar, bevel=0.012, shadow=0.3)
    script(cv, cx - 0.2, 0.522, cx + 0.2, 0.548, 1, col='#7a5a2c', a=0.5, w=0.008)
    cv.shape(poly([(cx - 0.29, 0.512), (cx, 0.38), (cx + 0.29, 0.512)]), mar, bevel=0.03, depth=1.2, shadow=0.35)
    cv.shape(poly([(cx - 0.2, 0.492), (cx, 0.405), (cx + 0.2, 0.492)]), '#c4b292', bevel=0.012, shadow=0, outline=0.3, gloss=0.1)
    return fin(cv, 'gold', 'gold')


def hz_sigiriya():
    cv = Canvas(2107)
    K.sky(cv, 'jungle', horizon=0.74, clouds=0.45)
    K.hills(cv, 0.63, '#6aa08e', 0.03)
    K.hills(cv, 0.70, '#3f7f58', 0.03, seed_scale=5)
    cx = 0.56
    rockm = poly([(cx - 0.30, 0.82), (cx - 0.335, 0.54), (cx - 0.315, 0.32), (cx - 0.275, 0.225), (cx - 0.13, 0.195), (cx + 0.09, 0.18),
                  (cx + 0.265, 0.205), (cx + 0.325, 0.30), (cx + 0.315, 0.56), (cx + 0.345, 0.82)], soft=1.5)
    cv.shape(rockm, streaked(cv, '#c98448', 0.5), bevel=0.07, depth=1.2, gloss=0.15, shadow=0.35)
    cv.mul(blur(line(smooth([(cx - 0.33, 0.46), (cx - 0.15, 0.43), (cx + 0.05, 0.46), (cx + 0.2, 0.43), (cx + 0.33, 0.47)]), 0.03), 0.012) * rockm, 0.3)
    # summit: scrub and the palace ruins
    veg = ells([(cx - 0.25 + i * 0.062, 0.197 - 0.012 * math.sin(i * 1.7) - (0.012 if 2 < i < 7 else 0), 0.042, 0.022) for i in range(9)])
    cv.shape(veg, '#4f8f3f', bevel=0.012, shadow=0.15, ow=0.008)
    cv.shape(boxes([(cx - 0.03, 0.15, cx + 0.03, 0.178), (cx + 0.07, 0.14, cx + 0.105, 0.17), (cx - 0.12, 0.165, cx - 0.085, 0.185)]), '#eadbb8',
             bevel=0.006, shadow=0.2, ow=0.006)
    # gallery along the mirror wall and the zigzag stair up the face
    path = union(line(smooth([(cx - 0.32, 0.635), (cx - 0.18, 0.60), (cx - 0.03, 0.615)]), 0.014),
                 line([(cx, 0.61), (cx + 0.115, 0.515), (cx + 0.03, 0.43), (cx + 0.135, 0.335), (cx + 0.07, 0.255), (cx + 0.10, 0.2)], 0.011))
    cv.shape(path * rockm, '#f2dcae', bevel=0.003, shadow=0.2, sh_off=(0.003, 0.006), sh_blur=0.005, outline=0.3, ow=0.005, gloss=0)
    # jungle around the foot of the rock
    K.land(cv, '#3f7a3a', 0.80, rough=0.3)
    can = []
    x = XMIN - 0.05
    while x < XMAX + 0.05:
        can.append((x, 0.775 + 0.02 * cv.rng.random(), 0.06, 0.05 + 0.025 * cv.rng.random()))
        x += 0.075
    cv.shape(ells(can), '#2f6a38', bevel=0.03, depth=1.2, shadow=0.2)
    if WIDE:
        for (xa, xb) in ((-0.21, -0.03), (1.07, 1.23)):
            cv.shape(rect(xa - 0.012, 0.895, xb + 0.012, 0.965), '#d9c79a', bevel=0.006, shadow=0.2)
            cv.shape(rect(xa, 0.905, xb, 0.955), vgrad('#9fd8d8', '#4f9aa8', 0.905, 0.955), bevel=0.006, depth=-0.8, shadow=0, gloss=0.3, outline=0.3)
        K.tree(cv, -0.12, 0.86, 0.34, 'palm')
        K.tree(cv, 1.16, 0.88, 0.38, 'palm')
        K.tree(cv, 1.03, 0.84, 0.22)
        K.tree(cv, -0.02, 0.83, 0.2)
    # the lion terrace: stairway between two giant paws
    brick = '#c9905e'
    cv.shape(rect(cx - 0.285, 0.795, cx + 0.285, 0.885), brick, bevel=0.012, shadow=0.3)
    cv.mul(masonry(cx - 0.285, 0.805, cx + 0.285, 0.885, 0.02, 0.05, 0.004), 0.16)
    st = poly([(cx - 0.052, 0.885), (cx + 0.052, 0.885), (cx + 0.03, 0.615), (cx - 0.03, 0.615)])
    cv.shape(st, '#f0dfb8', bevel=0.006, shadow=0.25, ow=0.007)
    cv.mul(strokes([((cx - 0.06, y), (cx + 0.06, y)) for y in np.arange(0.635, 0.885, 0.022)], 0.005) * st, 0.3)
    cv.shape(union(rect(cx - 0.028, 0.60, cx + 0.028, 0.63), ell(cx, 0.60, 0.028)), '#2a1a12', bevel=0.004, depth=-1, shadow=0, gloss=0)
    pawc = '#dfa972'
    for sx in (-1, 1):
        px = cx + sx * 0.145
        cv.shape(rrect(px - 0.085, 0.655, px + 0.085, 0.80, 0.035), pawc, bevel=0.035, depth=1.3, gloss=0.2, shadow=0.4)
        for t in (-0.055, 0.0, 0.055):
            cv.shape(ell(px + t, 0.785, 0.031, 0.042), lighten(pawc, 0.06), bevel=0.016, depth=1.3, shadow=0.2, sh_off=(0.004, 0.008), sh_blur=0.006, ow=0.007)
            cv.shape(poly([(px + t - 0.015, 0.815), (px + t + 0.015, 0.815), (px + t, 0.86)]), '#f6eeda', bevel=0.006, shadow=0.2,
                     sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.005, gloss=0.5)
    cv.flat(poly([(cx - 0.052, 0.885), (cx + 0.052, 0.885), (cx + 0.10, 1.01), (cx - 0.10, 1.01)], soft=1.5), '#d9c79a', 0.85)
    K.tree(cv, 0.13, 0.90, 0.36, 'palm')
    K.tree(cv, 0.955, 0.87, 0.26, 'palm')
    bush(cv, 0.2, 1.0, 0.16, '#2a5f30')
    bush(cv, 0.9, 1.0, 0.15, '#2a5f30')
    return fin(cv, 'gold', 'gold')


def hz_tower_of_the_winds():
    cv = Canvas(2108)
    sky2(cv, '#2a78cf', '#dbeffa', '#ffffff', horizon=0.86, clouds=0.55)
    for pts in ([(0.60, 0.115), (0.76, 0.095), (0.875, 0.12), (0.905, 0.17), (0.875, 0.205), (0.84, 0.19), (0.845, 0.16)],
                [(0.07, 0.40), (0.19, 0.375), (0.285, 0.395), (0.31, 0.44), (0.285, 0.47), (0.255, 0.455), (0.26, 0.43)],
                [(0.70, 0.305), (0.80, 0.29), (0.92, 0.31)]):
        cv.over('#ffffff', line(smooth(pts), 0.013, soft=1.2) * 0.75)
    # the Acropolis in the haze
    acro = poly([(XMIN - 0.05, 0.9), (XMIN - 0.05, 0.66), (-0.05, 0.625), (0.06, 0.60), (0.27, 0.605), (0.33, 0.64), (0.40, 0.75), (0.47, 0.9)], soft=1.5)
    cv.shape(acro, '#a89a96', bevel=0.03, shadow=0.15, outline=0.3, gloss=0.1)
    cv.shape(rect(0.095, 0.545, 0.255, 0.605), '#f1e9da', bevel=0.006, shadow=0.15, outline=0.4, ow=0.006)
    cv.mul(boxes([(0.108 + 0.0236 * i, 0.562, 0.108 + 0.0236 * i + 0.011, 0.603) for i in range(6)]), 0.4)
    cv.shape(poly([(0.085, 0.552), (0.175, 0.515), (0.265, 0.552)]), '#f1e9da', bevel=0.006, shadow=0, outline=0.4, ow=0.006)
    cv.over('#dbeffa', band(0.45, 0.9, 6.0) * 0.22)
    K.land(cv, '#bda77c', 0.86, haze_col='#dbeffa', haze=0.3)
    cx, base, eave = 0.56, 0.86, 0.40
    a, b = 0.085, 0.185
    lit, mid, shd, trim = '#f8f3e8', '#e9e1d0', '#bdb3a0', '#f4eee2'
    cypress(cv, 0.895, 0.885, 0.36)
    if WIDE:
        for (hx, hy, hw_, hh) in ((-0.19, 0.87, 0.1, 0.09), (-0.085, 0.875, 0.11, 0.105), (0.03, 0.87, 0.09, 0.08)):
            cv.shape(rect(hx - hw_ / 2, hy - hh, hx + hw_ / 2, hy), '#f1ead8', bevel=0.008)
            cv.shape(poly([(hx - hw_ / 2 - 0.012, hy - hh + 0.004), (hx, hy - hh - 0.035), (hx + hw_ / 2 + 0.012, hy - hh + 0.004)]), '#b8603c', bevel=0.01)
            cv.over('#4a3a30', rect(hx - 0.012, hy - hh * 0.6, hx + 0.012, hy - hh * 0.2) * 0.8)
        K.columns(cv, 1.0, 1.22, 0.60, 0.88, n=4, col='#efe8da')
        cv.shape(rect(0.99, 0.565, 1.17, 0.605), '#efe8da', bevel=0.01)
        cv.shape(rect(0.98, 0.875, 1.24, 0.905), '#d8cfbc', bevel=0.008)
        cypress(cv, -0.03, 0.885, 0.3)
        cypress(cv, 1.235, 0.9, 0.42)
    # octagonal tower: three faces in view
    cv.shape(rect(cx - b - 0.06, base + 0.026, cx + b + 0.06, base + 0.062), '#cfc5b0', bevel=0.008)
    cv.shape(rect(cx - b - 0.03, base - 0.004, cx + b + 0.03, base + 0.03), '#ddd4c0', bevel=0.008, shadow=0.2)
    body = rect(cx - b, eave, cx + b, base)
    cv.shape(body, mid, bevel=0.012, shadow=0.4)
    cv.shape(rect(cx - b, eave, cx - a, base), lit, bevel=0.01, shadow=0, outline=0.25, ow=0.005)
    cv.shape(rect(cx + a, eave, cx + b, base), shd, bevel=0.01, shadow=0, outline=0.25, ow=0.005)
    cv.mul(masonry(cx - b, eave + 0.115, cx + b, base, 0.05, 0.5, 0.004) * body, 0.12)
    fr0, fr1 = eave + 0.012, eave + 0.105
    cv.over('#bccad4', rect(cx - b, fr0, cx + b, fr1) * 0.6)
    for (fx, fw) in ((cx - (a + b) / 2, 0.075), (cx, 0.13), (cx + (a + b) / 2, 0.075)):
        fy = (fr0 + fr1) / 2 + 0.006
        fig = union(rot(ell(fx, fy, fw * 0.42, 0.017), 14, fx, fy), ell(fx + fw * 0.36, fy - 0.026, 0.014),
                    rot(ell(fx - fw * 0.16, fy - 0.022, fw * 0.3, 0.011), -24, fx, fy))
        cv.shape(fig, '#fbf8f0', bevel=0.006, shadow=0.3, sh_off=(0.004, 0.006), sh_blur=0.005, outline=0.4, ow=0.005)
    cv.mul(strokes([((cx - b, fr1), (cx + b, fr1)), ((cx - b, fr0), (cx + b, fr0))], 0.005) * body, 0.3)
    sd = []
    for fx, fw in ((cx - (a + b) / 2, 0.035), (cx, 0.06), (cx + (a + b) / 2, 0.035)):
        for k in (-1, -0.5, 0, 0.5, 1):
            sd.append(((fx, fr1 + 0.012), (fx + k * fw, fr1 + 0.10)))
    cv.mul(strokes(sd, 0.004) * body, 0.3)
    # cornice, low pyramidal roof, Corinthian finial and the bronze Triton vane
    cv.shape(rect(cx - b - 0.022, eave - 0.024, cx + b + 0.022, eave + 0.012), trim, bevel=0.008, shadow=0.3)
    r0 = eave - 0.022
    ax, ay = cx, eave - 0.15
    roofc = '#b8ad9a'
    roofm = poly([(cx - b - 0.022, r0), (cx + b + 0.022, r0), (ax, ay)])
    cv.shape(roofm, roofc, bevel=0.012, shadow=0.3)
    cv.flat(poly([(cx - b - 0.022, r0), (cx - a, r0), (ax, ay)]) * roofm, lighten(roofc, 0.25), 0.85)
    cv.flat(poly([(cx + a, r0), (cx + b + 0.022, r0), (ax, ay)]) * roofm, darken(roofc, 0.3), 0.85)
    cv.mul(strokes([((ax, ay), (cx + t * (b + 0.022), r0)) for t in np.linspace(-1, 1, 13)], 0.004) * roofm, 0.22)
    cv.shape(rect(cx - 0.022, ay - 0.012, cx + 0.022, ay + 0.024), trim, bevel=0.008, shadow=0.2)
    vy = ay - 0.072
    vane = union(rect(cx - 0.006, vy - 0.01, cx + 0.006, ay - 0.008),
                 rect(cx - 0.10, vy - 0.008, cx + 0.09, vy + 0.008),
                 poly([(cx - 0.14, vy), (cx - 0.094, vy - 0.03), (cx - 0.094, vy + 0.03)]),
                 poly([(cx + 0.065, vy), (cx + 0.13, vy - 0.04), (cx + 0.108, vy), (cx + 0.13, vy + 0.04)]),
                 ell(cx + 0.004, vy - 0.036, 0.017, 0.03), ell(cx - 0.002, vy - 0.075, 0.015),
                 line([(cx, vy - 0.045), (cx - 0.05, vy - 0.03)], 0.011))
    cv.shape(vane, '#c9963c', bevel=0.008, gloss=0.7, shadow=0.3, ow=0.008)
    # doorway with its little porch
    cv.shape(rect(cx - 0.036, 0.69, cx + 0.036, base), '#3a2e26', bevel=0.006, depth=-1, shadow=0, gloss=0)
    for sx in (-1, 1):
        cv.shape(rrect(cx + sx * 0.062 - 0.013, 0.678, cx + sx * 0.062 + 0.013, base, 0.004), lit, bevel=0.01, depth=1.4, shadow=0.25, sh_off=(0.008, 0.004))
    cv.shape(rect(cx - 0.088, 0.655, cx + 0.088, 0.684), trim, bevel=0.006, shadow=0.2)
    cv.shape(poly([(cx - 0.097, 0.658), (cx, 0.60), (cx + 0.097, 0.658)]), trim, bevel=0.012, shadow=0.2)
    K.tree(cv, 0.27, 0.90, 0.17, leaf='#7f9a5c')
    return fin(cv, 'gold', 'gold')


def hz_dujiangyan():
    cv = Canvas(2109)
    mist = '#e8f0e6'
    cv.fill(vgrad('#6f9fb6', mist, 0.0, 0.40))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.5) * 2.2, 0, 1) * 0.4 * np.clip(1.1 - YN / 0.42, 0, 1))
    K.mountains(cv, 0.43, '#6a90a4', n=4, height=0.27, snow=False)
    cv.over(mist, blur(band(0.33, 0.47), 0.03) * 0.5)
    K.hills(cv, 0.37, '#4a8874', 0.07, seed_scale=4)
    cv.over(mist, blur(band(0.40, 0.47), 0.02) * 0.42)
    K.hills(cv, 0.44, '#2c6a4a', 0.03, seed_scale=5)
    # the Min river coming out of the mountains
    wl = smooth([(0.44, 0.445), (0.40, 0.52), (0.27, 0.64), (0.05, 0.84), (-0.17, 1.03)])
    wr = smooth([(0.56, 0.445), (0.60, 0.52), (0.73, 0.64), (0.95, 0.84), (1.17, 1.03)])
    water = poly(wl + wr[::-1], soft=1.2)
    cv.shape(water, vgrad('#b4e4da', '#128499', 0.44, 0.96), bevel=0.012, depth=-0.8, gloss=0.2, shadow=0, outline=0.5, grad=0)
    fl = Z()
    for sx in (-1, 1):
        for k in range(3):
            o = 0.03 + 0.05 * k
            pts = smooth([(0.5 + sx * 0.012 * (k + 1), 0.47), (0.5 + sx * (0.06 + o * 0.5), 0.56), (0.5 + sx * (0.16 + o), 0.70),
                          (0.5 + sx * (0.30 + o * 2.4), 0.88), (0.5 + sx * (0.42 + o * 3.2), 1.03)])
            fl = union(fl, line(pts, 0.006, soft=1.5))
    cv.add('#ffffff', fl * water * 0.35)
    for (tx, ty, ts) in ((0.115, 0.64, 0.09), (0.05, 0.735, 0.11), (0.885, 0.64, 0.09), (0.95, 0.735, 0.11)):
        K.tree(cv, tx, ty, ts, leaf='#3f8450')
    if WIDE:
        for (tx, ty, ts) in ((-0.06, 0.66, 0.12), (-0.17, 0.74, 0.15), (-0.12, 0.88, 0.17), (1.05, 0.64, 0.11), (1.21, 0.86, 0.17)):
            K.tree(cv, tx, ty, ts, leaf='#2f6f44')
        cv.shape(rect(1.06, 0.72, 1.20, 0.785), '#b2322a', bevel=0.008, shadow=0.25)
        croof(cv, 1.13, 0.735, 0.22, 0.06, '#3f4a58')
        cv.shape(rect(1.095, 0.655, 1.165, 0.69), '#b2322a', bevel=0.006, shadow=0.2)
        croof(cv, 1.13, 0.665, 0.14, 0.045, '#3f4a58')
    # the fish-mouth levee splitting the stream
    ledge_l = [(0.5, 0.505), (0.452, 0.585), (0.39, 0.74), (0.33, 0.90), (0.285, 1.03)]
    ledge_r = [(1 - x, y) for (x, y) in ledge_l]
    levee = poly(smooth(ledge_l) + smooth(ledge_r)[::-1], soft=1.0)
    cv.shape(levee, '#d3c6a2', bevel=0.014, shadow=0.4, gloss=0.2)
    g_l = [(0.5, 0.60), (0.474, 0.645), (0.428, 0.76), (0.38, 0.90), (0.34, 1.03)]
    g_r = [(1 - x, y) for (x, y) in g_l]
    cv.shape(poly(smooth(g_l) + smooth(g_r)[::-1], soft=1.0), '#63a34a', bevel=0.012, shadow=0, outline=0.3, gloss=0.1)
    # bamboo cages of cobbles armouring the nose
    segs = []
    for edge in (ledge_l, ledge_r):
        pts = walk(smooth(edge, 12), 0.033)
        for i in range(0, min(len(pts) - 1, 14), 2):
            segs.append((pts[i], pts[i + 1]))
    cv.shape(capsules(segs, 0.03), '#e2cc84', bevel=0.011, shadow=0.3, sh_off=(0.004, 0.008), sh_blur=0.006, ow=0.007, outline=0.65, gloss=0.3)
    cv.over('#ffffff', ell(0.5, 0.492, 0.045, 0.014, soft=3.0) * 0.9)
    cv.over('#ffffff', union(line(smooth([(0.482, 0.50), (0.44, 0.56), (0.405, 0.64)]), 0.01, soft=2.0),
                             line(smooth([(0.518, 0.50), (0.56, 0.56), (0.595, 0.64)]), 0.01, soft=2.0)) * 0.65)
    cv.shape(rect(0.46, 0.745, 0.54, 0.805), '#b2322a', bevel=0.006, shadow=0.25)
    croof(cv, 0.5, 0.76, 0.17, 0.052, '#3f4a58', tiles=False)
    K.tree(cv, 0.425, 0.95, 0.12, leaf='#2f7f3c')
    K.tree(cv, 0.58, 0.90, 0.10, leaf='#2f7f3c')
    return fin(cv, 'gold', 'gold')


def hz_derinkuyu():
    cv = Canvas(2110)
    K.sky(cv, 'noon', horizon=0.31, clouds=0.3)
    K.hills(cv, 0.275, '#d2b48a', 0.02, seed_scale=4)
    gy = 0.31

    def chimney(cx, h, w, door=False):
        cv.shape(poly([(cx - w / 2, gy + 0.01), (cx - w * 0.2, gy - h * 0.74), (cx + w * 0.2, gy - h * 0.74), (cx + w / 2, gy + 0.01)], soft=1.2),
                 '#ead3a8', bevel=w * 0.25, depth=1.2, shadow=0.3)
        cv.shape(poly([(cx - w * 0.36, gy - h * 0.70), (cx - w * 0.16, gy - h * 0.9), (cx, gy - h), (cx + w * 0.2, gy - h * 0.88), (cx + w * 0.36, gy - h * 0.70)], soft=1.2),
                 '#7d6a58', bevel=w * 0.18, depth=1.2, shadow=0.25)
        if door:
            cv.shape(union(rect(cx - w * 0.09, gy - h * 0.3, cx + w * 0.09, gy - h * 0.08), ell(cx, gy - h * 0.3, w * 0.09)), '#2a1a12',
                     bevel=0.003, shadow=0, gloss=0, outline=0)
        cv.over('#2a1a12', ell(cx + w * 0.05, gy - h * 0.5, w * 0.05, w * 0.06) * 0.8)

    for (x, h, w, dr) in ((0.37, 0.215, 0.115, True), (0.535, 0.16, 0.085, False), (0.71, 0.22, 0.12, False), (0.87, 0.135, 0.075, False)) + \
            (((-0.13, 0.2, 0.11, False), (0.02, 0.14, 0.08, False), (1.06, 0.19, 0.1, False), (1.19, 0.15, 0.08, False)) if WIDE else ()):
        chimney(x, h, w, dr)
    # the tuff in section
    rockc = tex(cv, '#c9a06c', 0.28, 6)
    strata = 0.5 + 0.5 * np.sin(YN * 55 + noise(cv.rng, 2, 2) * 7)
    rockc = np.clip(rockc * (0.93 + 0.1 * strata[..., None]), 0, 1)
    cv.shape(band(gy, 1.03), rockc, bevel=0.02, shadow=0.3, grad=0.25)
    cv.over('#aab46c', band(gy - 0.004, gy + 0.014, 1.0) * 0.55)
    rooms = [(0.14, 0.40, 0.36, 0.50), (0.52, 0.39, 0.70, 0.49), (0.78, 0.41, 0.92, 0.50),
             (0.10, 0.58, 0.27, 0.68), (0.36, 0.57, 0.60, 0.68), (0.74, 0.58, 0.90, 0.68),
             (0.18, 0.77, 0.44, 0.88), (0.56, 0.76, 0.86, 0.88)]
    tunnels = [[(0.37, gy - 0.03), (0.345, 0.36), (0.30, 0.42)],
               [(0.34, 0.47), (0.54, 0.46)], [(0.68, 0.46), (0.80, 0.47)],
               [(0.20, 0.48), (0.17, 0.60)], [(0.62, 0.47), (0.57, 0.59)],
               [(0.25, 0.645), (0.38, 0.645)], [(0.58, 0.645), (0.76, 0.645)],
               [(0.42, 0.66), (0.37, 0.79)], [(0.82, 0.66), (0.78, 0.78)],
               [(0.42, 0.845), (0.58, 0.845)]]
    lamps = [(0.25, 0.44), (0.61, 0.43), (0.85, 0.45), (0.185, 0.62), (0.49, 0.61), (0.82, 0.62), (0.31, 0.815), (0.72, 0.805)]
    folk = [(0.305, 0.498, 0.07, '#8a3a2a'), (0.43, 0.678, 0.075, '#3a5a8a'), (0.535, 0.678, 0.07, '#8a7a2a'), (0.655, 0.878, 0.08, '#6a3a7a'),
            (0.80, 0.498, 0.065, '#3a7a4a')]
    jars = [(0.17, 0.478), (0.205, 0.478), (0.225, 0.858), (0.26, 0.858), (0.295, 0.858), (0.79, 0.858), (0.825, 0.858), (0.575, 0.468)]
    if WIDE:
        rooms += [(-0.20, 0.42, -0.02, 0.52), (-0.16, 0.61, 0.02, 0.71), (-0.22, 0.80, 0.08, 0.91),
                  (1.00, 0.40, 1.20, 0.50), (0.98, 0.60, 1.14, 0.70), (0.96, 0.79, 1.22, 0.90)]
        tunnels += [[(-0.03, 0.48), (0.15, 0.47)], [(0.01, 0.665), (0.11, 0.645)], [(0.07, 0.855), (0.19, 0.845)], [(0.91, 0.465), (1.01, 0.465)],
                    [(0.89, 0.645), (0.99, 0.655)], [(0.85, 0.845), (0.97, 0.85)], [(-0.10, 0.51), (-0.08, 0.62)], [(1.08, 0.69), (1.10, 0.80)]]
        lamps += [(-0.11, 0.46), (-0.07, 0.65), (-0.06, 0.845), (1.10, 0.44), (1.06, 0.64), (1.09, 0.835)]
        folk += [(-0.15, 0.518, 0.07, '#3a5a8a'), (-0.02, 0.908, 0.08, '#8a3a2a'), (1.15, 0.498, 0.07, '#8a7a2a'), (1.02, 0.898, 0.075, '#3a7a4a')]
        jars += [(-0.13, 0.69), (-0.1, 0.69), (1.16, 0.878), (1.19, 0.878), (1.11, 0.68)]
    cav = Z()
    for (xa, ya, xb, yb) in rooms:
        cav = union(cav, rrect(xa, ya, xb, yb, 0.03), ell((xa + xb) / 2, ya + 0.012, (xb - xa) / 2 * 0.92, 0.03))
    for t in tunnels:
        cav = union(cav, line(t, 0.034))
    cav = union(cav, rect(0.455, gy - 0.005, 0.478, 0.585), ell(0.668, 0.64, 0.068, 0.072))
    cv.shape(cav, vgrad('#553420', '#22140c', 0.36, 0.92), bevel=0.014, depth=-1.1, gloss=0, shadow=0, outline=0.55, ow=0.01, grad=0)
    cv.shape(rect(0.44, gy - 0.035, 0.493, gy + 0.004), '#d8c8a8', bevel=0.008, shadow=0.25)
    for (x, y) in lamps:
        cv.glow(ell(x, y, 0.016), '#ffa63a', 0.05, 0.9)
    cv.over('#fff2b8', dots(lamps, 0.008))
    cv.shape(ells([(x, y, 0.014, 0.022) for (x, y) in jars]), '#c98a5a', bevel=0.008, shadow=0.2, sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.005)
    for (x, b, s, c) in folk:
        person(cv, x, b, s, robe=c, shadow=0.15)
    # the rolling millstone door
    mx, my = 0.668, 0.645
    cv.shape(ell(mx, my, 0.058), '#e0d8c8', bevel=0.02, depth=1.3, gloss=0.3, shadow=0.45)
    cv.mul(strokes([((mx + 0.02 * math.cos(a), my + 0.02 * math.sin(a)), (mx + 0.05 * math.cos(a), my + 0.05 * math.sin(a)))
                    for a in np.linspace(0, 2 * math.pi, 9)[:-1]], 0.004), 0.25)
    cv.shape(ell(mx, my, 0.014), '#2a1a12', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.4, ow=0.005)
    return fin(cv, 'gold', 'gold')


def hz_baths_of_caracalla():
    cv = Canvas(2111)
    stone, trim = '#dcc6a2', '#f1e4ca'
    cv.fill(tex(cv, stone, 0.14, 7))
    cv.img = cv.img * vgrad((0.55, 0.50, 0.48), (1.0, 1.0, 1.0), 0.0, 0.42)
    # coffers of the great vault
    cof = []
    for (r, da) in ((0.50, 13), (0.60, 11), (0.70, 9.5)):
        a = 190.0
        while a <= 350:
            cof.append((0.5 + r * math.cos(math.radians(a)), 0.40 + r * 0.8 * math.sin(math.radians(a))))
            a += da
    cv.mul(dots(cof, 0.024, soft=1.5), 0.35)
    # lunette with the three-light thermal window
    cv.shape(ell(0.5, 0.345, 0.225, 0.225) * band(-1, 0.347), trim, bevel=0.014, shadow=0.3)
    win = ell(0.5, 0.345, 0.185, 0.185) * band(-1, 0.347)
    cv.glow(win, '#fff0c0', 0.06, 0.45)
    cv.shape(win, vgrad('#8fc4ee', '#f4f0d8', 0.16, 0.35), bevel=0.008, depth=-0.8, shadow=0, gloss=0, outline=0.5, grad=0)
    cv.shape(boxes([(0.5 - 0.07, 0.16, 0.5 - 0.052, 0.347), (0.5 + 0.052, 0.16, 0.5 + 0.07, 0.347)]) * win, trim, bevel=0.006, shadow=0.2, ow=0.006)
    for (xa, xb) in ((0.40, 0.14), (0.5, 0.30), (0.6, 0.46)):
        sh = poly([(xa - 0.03, 0.34), (xa + 0.03, 0.34), (xb + 0.10, 0.98), (xb - 0.10, 0.98)], soft=3.0)
        cv.add('#fff4d0', blur(sh, 0.02) * 0.10)
    cv.shape(rect(XMIN - 0.05, 0.352, XMAX + 0.05, 0.40), trim, bevel=0.012, shadow=0.35)
    cv.mul(rect(XMIN - 0.05, 0.374, XMAX + 0.05, 0.379), 0.18)
    # arcade
    S = 0.27
    ks = list(range(-3, 4)) if WIDE else [-1, 0, 1]
    sp = 0.535
    for k in ks:
        ax = 0.5 + k * S
        hw = 0.1 if k == 0 else 0.092
        am = union(rect(ax - hw, sp, ax + hw, 0.75), ell(ax, sp, hw))
        cv.shape(am, vgrad('#3a2c24', '#8f6e4e', 0.42, 0.75), bevel=0.016, depth=-1.0, gloss=0, shadow=0, outline=0.5, grad=0)
        cv.shape(arc(ax, sp, hw + 0.012, hw + 0.012, 180, 360, 0.022), trim, bevel=0.008, shadow=0.2, ow=0.007)
        if k % 2 == 0:
            cv.shape(rect(ax - 0.036, 0.705, ax + 0.036, 0.75), trim, bevel=0.006, shadow=0.2)
            cv.shape(X.figure(ax, 0.705, 0.2, arm='up' if k == 0 else None), '#f6f1e8', bevel=0.012, gloss=0.3, shadow=0.3, ow=0.008)
        else:
            cv.over('#d9b888', union(rect(ax - 0.045, 0.60, ax + 0.045, 0.75), ell(ax, 0.60, 0.045)) * 0.55)
    for k in (range(-4, 4) if WIDE else range(-2, 2)):
        x = 0.5 + (k + 0.5) * S
        cv.shape(rrect(x - 0.026, 0.43, x + 0.026, 0.745, 0.008), '#b0604a', bevel=0.02, depth=1.5, gloss=0.5, shadow=0.35)
        cv.shape(poly([(x - 0.042, 0.40), (x + 0.042, 0.40), (x + 0.028, 0.445), (x - 0.028, 0.445)]), trim, bevel=0.008, shadow=0.2)
        cv.shape(rect(x - 0.037, 0.725, x + 0.037, 0.752), trim, bevel=0.006, shadow=0.2)
    # marble floor and the great pool
    cv.shape(band(0.75, 1.03), tex(cv, '#e9dcc4', 0.1, 10), bevel=0.01, shadow=0.3, grad=0.2)
    cv.shape(poly([(0.085, 0.795), (0.915, 0.795), (1.09, 1.04), (-0.09, 1.04)]), '#f8f0e0', bevel=0.012, shadow=0.2)
    pool = poly([(0.115, 0.815), (0.885, 0.815), (1.04, 1.04), (-0.04, 1.04)])
    cv.shape(pool, vgrad('#86e6da', '#1c8a94', 0.80, 1.0), bevel=0.014, depth=-1.0, gloss=0.2, shadow=0, outline=0.4, grad=0)
    n = noise(cv.rng, 24, 2)
    rip = (np.sin(YN * 150 + n * 6) > 0.55).astype(np.float32)
    rip = ndi.gaussian_filter(rip, (0.8 * U / 384.0, 5.0 * U / 384.0))
    cv.add('#ffffff', rip * pool * 0.16)
    for k in ks:
        ax = 0.5 + k * S * 1.12
        cv.add('#fff0d0', blur(rect(ax - 0.05, 0.83, ax + 0.05, 1.0), 0.02) * pool * 0.16)
    for (hx, hy) in ((0.42, 0.905), (0.63, 0.955)) + (((-0.02, 0.93), (1.0, 0.90)) if WIDE else ()):
        cv.shape(union(ell(hx, hy, 0.016, 0.018), ell(hx, hy + 0.024, 0.03, 0.012)), '#d9a078', bevel=0.008, shadow=0.2, sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.005)
    K.puff(cv, 0.27, 0.81, 0.075, n=4, col='#ffffff', drift=(0.012, -0.065), a=0.5)
    K.puff(cv, 0.72, 0.84, 0.065, n=4, col='#ffffff', drift=(-0.014, -0.06), a=0.45)
    if WIDE:
        K.puff(cv, -0.12, 0.84, 0.07, n=4, col='#ffffff', drift=(0.012, -0.06), a=0.45)
        K.puff(cv, 1.12, 0.82, 0.07, n=4, col='#ffffff', drift=(-0.01, -0.065), a=0.45)
    return fin(cv, 'gold', 'gold')


# ====================================================================== CLASSICAL BUILDINGS
def hz_geometers_court():
    cv = Canvas(2112)
    K.sky(cv, 'day', horizon=0.2, clouds=0.3)
    # peristyle at the back of the court
    cv.shape(rect(XMIN - 0.05, 0.19, XMAX + 0.05, 0.43), '#54402f', bevel=0.004, shadow=0, gloss=0)
    roof = rect(XMIN - 0.05, 0.105, XMAX + 0.05, 0.205)
    cv.shape(roof, '#b8603c', bevel=0.014, shadow=0.3)
    cv.mul(strokes([((x, 0.105), (x, 0.205)) for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.028)], 0.004) * roof, 0.25)
    cv.shape(rect(XMIN - 0.05, 0.195, XMAX + 0.05, 0.228), '#efe6d2', bevel=0.008, shadow=0.25)
    for i in range(-2, 8):
        x = 0.0875 + 0.165 * i
        cv.shape(rrect(x - 0.022, 0.225, x + 0.022, 0.43, 0.006), '#efe6d2', bevel=0.016, depth=1.4, shadow=0.3, sh_off=(0.012, 0.004))
    K.land(cv, '#cdb894', 0.43, rough=0.18)
    cv.shape(rect(XMIN - 0.05, 0.42, XMAX + 0.05, 0.452), '#e2d6bc', bevel=0.008, shadow=0.2)
    segs = [((0.5 + (x - 0.5) * 0.5, 0.45), (x, 1.03)) for x in np.arange(-1.0, 2.01, 0.15)]
    segs += [((XMIN - 0.05, y), (XMAX + 0.05, y)) for y in (0.50, 0.565, 0.65, 0.76, 0.90)]
    cv.mul(strokes(segs, 0.004) * band(0.452, 1.03), 0.16)
    if WIDE:
        cv.shape(rect(-0.22, 0.60, -0.02, 0.64), '#e2d6bc', bevel=0.01, shadow=0.35)
        cv.shape(boxes([(-0.2, 0.64, -0.17, 0.72), (-0.07, 0.64, -0.04, 0.72)]), '#cfc2a6', bevel=0.008, shadow=0.3)
        rollscroll(cv, -0.19, 0.555, -0.06, 0.05)
        cv.shape(poly([(1.06, 0.78), (1.18, 0.78), (1.155, 0.90), (1.085, 0.90)]), '#b5673c', bevel=0.02, shadow=0.4)
        K.tree(cv, 1.12, 0.79, 0.3, leaf='#6f8f4f')
    # gnomon and its shadow
    gx = 0.17
    cv.mul(blur(poly([(gx - 0.012, 0.512), (gx + 0.012, 0.506), (0.475, 0.672), (0.462, 0.688)]), 0.004), 0.38)
    cv.shape(rect(gx - 0.04, 0.488, gx + 0.04, 0.525), '#d8ccb4', bevel=0.008, shadow=0.3)
    cv.shape(poly([(gx - 0.014, 0.492), (gx - 0.006, 0.20), (gx + 0.006, 0.20), (gx + 0.014, 0.492)]), '#d9a441', bevel=0.008, gloss=0.7, shadow=0.3)
    cv.shape(ell(gx, 0.19, 0.02), '#e6b450', bevel=0.012, gloss=0.8, shadow=0.2)
    # the sand tray with figures drawn in it
    cv.shape(poly([(0.235, 0.52), (0.765, 0.52), (0.845, 0.81), (0.155, 0.81)]), '#7a5230', bevel=0.014, shadow=0.45, sh_off=(0.016, 0.026), sh_blur=0.03)
    sand = poly([(0.262, 0.542), (0.738, 0.542), (0.808, 0.785), (0.192, 0.785)])
    cv.shape(sand, tex(cv, '#f0dca2', 0.12, 40, 2), bevel=0.012, depth=-0.9, shadow=0, gloss=0, outline=0.4, grad=0)
    cv.mul(blur(poly([(gx - 0.012, 0.512), (gx + 0.012, 0.506), (0.475, 0.672), (0.462, 0.688)]), 0.004) * sand, 0.2)
    fig = union(line([(0.30, 0.752), (0.505, 0.752), (0.505, 0.588), (0.30, 0.752)], 0.013),
                line([(0.48, 0.752), (0.48, 0.732), (0.505, 0.732)], 0.007),
                ring(0.645, 0.668, 0.088, 0.06, 0.013), line([(0.557, 0.668), (0.733, 0.668)], 0.008),
                line([(0.645, 0.608), (0.733, 0.668)], 0.008), line([(0.645, 0.608), (0.557, 0.668)], 0.008))
    cv.mul(fig * sand, 0.5)
    cv.add('#ffffff', shift(fig, 0.004, 0.006) * sand * (1 - fig) * 0.4)
    cv.shape(taper((0.70, 0.775), (0.79, 0.60), 0.012, 0.007), '#8a5a34', bevel=0.004, shadow=0.35, ow=0.006)
    # knotted measuring rope with a peg
    rope = smooth([(0.115, 0.885), (0.26, 0.905), (0.43, 0.875), (0.60, 0.905), (0.76, 0.885)], 8)
    cv.shape(union(line(rope, 0.016), ring(0.82, 0.895, 0.055, 0.036, 0.016), ring(0.82, 0.895, 0.03, 0.018, 0.014)), '#dcc48c',
             bevel=0.006, shadow=0.35, sh_off=(0.006, 0.01), sh_blur=0.008, ow=0.007)
    cv.shape(dots(walk(rope, 0.058)[1:], 0.013), '#a8844a', bevel=0.006, shadow=0, ow=0.005, outline=0.4)
    cv.shape(poly([(0.10, 0.84), (0.13, 0.84), (0.122, 0.905), (0.108, 0.905)]), '#6a4426', bevel=0.006, shadow=0.3)
    return fin(cv, 'bronze')


def hz_cipher_office():
    cv = Canvas(2113)
    K.interior(cv, '#2a1810', '#7a4c2e', cx=0.45, cy=0.45)
    gr = 0.5 + 0.5 * np.sin(YN * 70 + noise(cv.rng, 3, 3) * 14)
    cv.img = np.clip(cv.img * (0.9 + 0.14 * gr[..., None]), 0, 1)
    if WIDE:
        # inkwell with a quill and a stack of dispatches, left; candle and a second letter, right
        rollscroll(cv, -0.22, 0.30, -0.02, 0.07)
        rollscroll(cv, -0.20, 0.385, 0.0, 0.075, '#e2cc98')
        cv.shape(rrect(-0.17, 0.66, -0.07, 0.78, 0.02), '#3a3a44', bevel=0.03, gloss=0.5, shadow=0.5)
        cv.shape(ell(-0.12, 0.665, 0.04, 0.016), '#0c0c10', bevel=0.004, depth=-1, shadow=0, gloss=0.3)
        quill(cv, -0.12, 0.665, 0.01, 0.50, w=0.075)
        l2 = rot(rect(0.98, 0.16, 1.22, 0.33), 7, 1.1, 0.245)
        cv.shape(l2, tex(cv, '#eadfbe', 0.1, 12), bevel=0.01, shadow=0.5)
        script(cv, 1.0, 0.19, 1.2, 0.31, 5, col='#3a2a1c', a=0.5, w=0.006, clip=l2, slope=-0.12)
        cv.shape(ell(1.12, 0.60, 0.075, 0.03), '#c9963c', bevel=0.012, gloss=0.6, shadow=0.5)
        cv.shape(rect(1.095, 0.42, 1.145, 0.60), '#f1e9d2', bevel=0.02, depth=1.3, shadow=0.3)
        K.flame(cv, 1.12, 0.425, 0.11)
    # sealed letter
    lx, ly, la = 0.69, 0.745, -10
    let = rot(rect(lx - 0.19, ly - 0.115, lx + 0.19, ly + 0.115), la, lx, ly)
    cv.shape(let, tex(cv, '#eadfbe', 0.1, 12), bevel=0.01, shadow=0.5, sh_off=(0.012, 0.02))
    folds = strokes([((lx - 0.19, ly - 0.115), (lx, ly + 0.01)), ((lx + 0.19, ly - 0.115), (lx, ly + 0.01)),
                     ((lx - 0.19, ly + 0.115), (lx - 0.05, ly)), ((lx + 0.19, ly + 0.115), (lx + 0.05, ly))], 0.005)
    cv.mul(rot(folds, la, lx, ly) * let, 0.3)
    seal(cv, lx, ly + 0.012, 0.064)
    # stick of sealing wax and a signet
    cv.shape(line([(0.76, 0.17), (0.895, 0.30)], 0.036), '#a8261e', bevel=0.014, gloss=0.5, shadow=0.45)
    cv.shape(ell(0.83, 0.455, 0.045), '#c9963c', bevel=0.016, gloss=0.7, shadow=0.45)
    cv.shape(ell(0.83, 0.455, 0.026), '#6a4426', bevel=0.012, gloss=0.3, shadow=0.2)
    # the cipher wheel: fixed outer ring of letters, movable inner disc
    wx, wy, wr = 0.415, 0.395, 0.275
    brass = '#d9a441'
    bg = agrad(lighten(brass, 0.2), darken(brass, 0.3), 55)
    cv.shape(ell(wx, wy, wr), bg, bevel=0.025, depth=1.3, gloss=0.6, shadow=0.55, sh_off=(0.016, 0.026), sh_blur=0.03, grad=0)
    cv.shape(ell(wx, wy, wr * 0.93), '#f0dfa8', bevel=0.012, depth=-0.6, shadow=0, gloss=0.2, outline=0.35, ow=0.006, grad=0)
    segs, gs = [], []
    for i in range(24):
        a = 2 * math.pi * i / 24
        segs.append(((wx + wr * 0.70 * math.cos(a), wy + wr * 0.70 * math.sin(a)), (wx + wr * 0.93 * math.cos(a), wy + wr * 0.93 * math.sin(a))))
        a = 2 * math.pi * (i + 0.5) / 24
        gs += glyph_segs(cv.rng, wx + wr * 0.815 * math.cos(a) - 0.011, wy + wr * 0.815 * math.sin(a) - 0.014, 0.022, 0.028)
    cv.mul(strokes(segs, 0.005), 0.45)
    cv.over('#3a2216', strokes(gs, 0.006) * 0.85)
    cv.shape(ell(wx, wy, wr * 0.70), agrad('#f4f7fa', '#8a96a4', 55), bevel=0.02, depth=1.3, gloss=0.6, shadow=0.4, sh_off=(0.006, 0.01), sh_blur=0.01, grad=0)
    cv.shape(ell(wx, wy, wr * 0.64), '#dfe6ec', bevel=0.01, depth=-0.5, shadow=0, gloss=0.2, outline=0.3, ow=0.005, grad=0)
    segs, gs = [], []
    for i in range(24):
        a = 2 * math.pi * (i + 0.3) / 24
        segs.append(((wx + wr * 0.42 * math.cos(a), wy + wr * 0.42 * math.sin(a)), (wx + wr * 0.64 * math.cos(a), wy + wr * 0.64 * math.sin(a))))
        a = 2 * math.pi * (i + 0.8) / 24
        gs += glyph_segs(cv.rng, wx + wr * 0.535 * math.cos(a) - 0.009, wy + wr * 0.535 * math.sin(a) - 0.012, 0.018, 0.024)
    cv.mul(strokes(segs, 0.005), 0.4)
    cv.over('#7a1c16', strokes(gs, 0.006) * 0.85)
    cv.shape(ell(wx, wy, wr * 0.41), bg, bevel=0.02, depth=1.3, gloss=0.6, shadow=0.35, sh_off=(0.004, 0.008), sh_blur=0.008, grad=0)
    cv.shape(ell(wx, wy, 0.032), '#7a5a1c', bevel=0.014, gloss=0.7, shadow=0.3)
    cv.shape(poly([(wx - 0.022, wy - wr - 0.016), (wx + 0.022, wy - wr - 0.016), (wx, wy - wr + 0.032)]), '#a8261e', bevel=0.008, gloss=0.5, shadow=0.3, ow=0.007)
    # dispatch scroll tied with a ribbon and sealed
    sxc, syc, sa = 0.265, 0.815, 13
    cv.shape(rot(rrect(sxc - 0.185, syc - 0.04, sxc + 0.185, syc + 0.04, 0.03), sa, sxc, syc), '#e2cf9c', bevel=0.04, depth=1.5, gloss=0.25, shadow=0.5)
    cv.shape(rot(ell(sxc + 0.176, syc, 0.014, 0.036), sa, sxc, syc), '#b89a66', bevel=0.005, shadow=0, outline=0.4, ow=0.006)
    cv.shape(rot(rect(sxc - 0.022, syc - 0.044, sxc + 0.022, syc + 0.044), sa, sxc, syc), '#a8261e', bevel=0.008, shadow=0, ow=0.006)
    px, py = rpt((sxc, syc + 0.028), sa, sxc, syc)
    seal(cv, px, py, 0.038, emblem=False)
    return fin(cv, 'bronze')


def hz_ballista_range():
    cv = Canvas(2114)
    K.sky(cv, 'day', horizon=0.34, clouds=0.4)
    K.hills(cv, 0.31, '#5f8a6a', 0.035)
    K.land(cv, '#7fa04c', 0.34, haze_col='#cfe6c0', haze=0.35, rough=0.25)
    cv.flat(poly([(0.12, 1.03), (0.66, 1.03), (0.93, 0.40), (0.60, 0.40)], soft=3.0), '#9ab85c', 0.5)
    cv.shape(ell(0.76, 0.375, 0.36, 0.05) * band(-1, 0.38), '#7a6e44', bevel=0.02, shadow=0.2)

    def target(tx, ty, r, bolt=False):
        cv.shape(union(line([(tx - r * 0.5, ty + r * 0.6), (tx - r * 0.85, ty + r * 1.9)], 0.011),
                       line([(tx + r * 0.5, ty + r * 0.6), (tx + r * 0.85, ty + r * 1.9)], 0.011)), '#6a4426', bevel=0.004, shadow=0.2, ow=0.006)
        cv.shape(ell(tx, ty, r * 0.92, r), '#ecd078', bevel=r * 0.3, depth=1.2, gloss=0.2, shadow=0.35)
        cv.shape(ring(tx, ty, r * 0.58, r * 0.63, r * 0.2), '#c0392b', bevel=0.004, shadow=0, outline=0.2, ow=0.004, gloss=0.1)
        cv.shape(ell(tx, ty, r * 0.2, r * 0.22), '#c0392b', bevel=0.004, shadow=0, outline=0.2, ow=0.004)
        if bolt:
            cv.shape(taper((tx - r * 0.1, ty + r * 0.1), (tx - r * 1.3, ty + r * 0.9), 0.01, 0.01), '#4a3020', bevel=0.003, shadow=0.25, ow=0.005)

    for (tx, ty, r, b) in ((0.585, 0.375, 0.042, False), (0.715, 0.385, 0.052, False), (0.86, 0.405, 0.062, True)) + \
            (((1.03, 0.39, 0.05, False), (1.17, 0.41, 0.058, False), (-0.12, 0.40, 0.05, False)) if WIDE else ()):
        target(tx, ty, r, b)
    if WIDE:
        # rack of spare bolts and a second engine waiting its turn
        cv.shape(boxes([(1.04, 0.74, 1.06, 0.93), (1.18, 0.74, 1.20, 0.93), (1.03, 0.80, 1.21, 0.82)]), '#6a4426', bevel=0.006, shadow=0.35)
        cv.shape(capsules([((1.075 + 0.03 * i, 0.70), (1.075 + 0.03 * i, 0.92)) for i in range(4)], 0.012), '#b89468', bevel=0.004, shadow=0.2, ow=0.005)
        cv.shape(polys([[(1.066 + 0.03 * i, 0.70), (1.084 + 0.03 * i, 0.70), (1.075 + 0.03 * i, 0.665)] for i in range(4)]), '#c9d2da', bevel=0.004, gloss=0.7, shadow=0.2)
        K.tent(cv, -0.1, 0.80, 0.22, col='#e6dcc0')
    # the ballista, drawn level and then swung to bear on the butts
    ox, oy, s, ang = 0.36, 0.735, 0.9, 32
    R_ = lambda m: rot(m, ang, ox, oy)
    wood, dwood, iron = '#9a6a3c', '#6a4426', '#4a4e58'

    def B(x0, y0, x1, y1):
        return rect(ox + x0 * s, oy + y0 * s, ox + x1 * s, oy + y1 * s)

    def Q(x, y):
        return (ox + x * s, oy + y * s)

    cv.mul(blur(R_(union(B(-0.30, 0.0, 0.26, 0.07), B(0.15, -0.2, 0.24, 0.2))), 0.02), 0.4)
    cv.shape(R_(union(line([Q(-0.10, -0.14), Q(0.10, 0.14)], 0.024), line([Q(-0.10, 0.14), Q(0.10, -0.14)], 0.024))), dwood, bevel=0.008, shadow=0.3)
    cv.shape(R_(union(taper(Q(0.193, -0.125), Q(0.04, -0.31), 0.032, 0.018), taper(Q(0.193, 0.125), Q(0.04, 0.31), 0.032, 0.018))), wood, bevel=0.01, shadow=0.35)
    cv.shape(R_(strokes([(Q(0.04, -0.31), Q(-0.17, 0.0)), (Q(0.04, 0.31), Q(-0.17, 0.0))], 0.008)), '#f2e8cc', bevel=0, shadow=0.25, outline=0.4, ow=0.005)
    cv.shape(R_(B(-0.30, -0.026, 0.26, 0.026)), wood, bevel=0.012, shadow=0.35)
    cv.shape(R_(union(B(-0.31, -0.06, -0.265, 0.06), line([Q(-0.288, -0.06), Q(-0.288, -0.105)], 0.012), line([Q(-0.288, 0.06), Q(-0.288, 0.105)], 0.012))), dwood, bevel=0.008, shadow=0.3)
    fr = R_(rrect(ox + 0.15 * s, oy - 0.205 * s, ox + 0.24 * s, oy + 0.205 * s, 0.012))
    cv.shape(fr, dwood, bevel=0.012, shadow=0.4)
    cv.shape(R_(union(B(0.146, -0.215, 0.244, -0.185), B(0.146, 0.185, 0.244, 0.215), B(0.146, -0.02, 0.244, 0.02))), iron, bevel=0.006, shadow=0.15, gloss=0.5)
    for sy in (-1, 1):
        wxx, wyy = rpt(Q(0.195, sy * 0.115), ang, ox, oy)
        cv.shape(ell(wxx, wyy, 0.038 * s), '#e6c890', bevel=0.014, gloss=0.3, shadow=0.3)
        cv.shape(ell(wxx, wyy, 0.022 * s), '#d9a441', bevel=0.008, gloss=0.7, shadow=0.2)
    cv.shape(R_(taper(Q(-0.19, 0.0), Q(0.335, 0.0), 0.013, 0.013)), '#d8b888', bevel=0.004, shadow=0.25, ow=0.005)
    cv.shape(R_(poly([Q(0.33, -0.02), Q(0.395, 0.0), Q(0.33, 0.02)])), '#c9d2da', bevel=0.006, gloss=0.8, shadow=0.25, ow=0.005)
    cv.shape(R_(poly([Q(-0.19, 0.0), Q(-0.15, -0.022), Q(-0.10, -0.022), Q(-0.12, 0.0), Q(-0.10, 0.022), Q(-0.15, 0.022)])), '#b02a22', bevel=0.004, shadow=0.2, ow=0.005)
    return fin(cv, 'bronze')


def hz_merit_roll_office():
    cv = Canvas(2115)
    cv.fill(tex(cv, '#eadcc0', 0.1, 6))
    cv.img = cv.img * rgrad(0.5, 0.36, 1.0, (1.0, 1.0, 1.0), (0.66, 0.62, 0.56))
    lac, gold = '#8f2a22', '#ecc650'
    rows = [(0.10, 0.165), (0.355, 0.145), (0.585, 0.125)]
    gm, rm = [], []
    for r, (ry, th) in enumerate(rows):
        cv.shape(rect(XMIN - 0.05, ry - 0.015, XMAX + 0.05, ry + 0.015), '#5a3a26', bevel=0.008, shadow=0.35)
        for i in range(-3, 8):
            x = 0.18 + 0.16 * i
            first = (r == 0 and i == 2)
            w = 0.064 if first else 0.052
            h = th + (0.028 if first else 0)
            y0 = ry + 0.032
            cv.shape(rect(x - 0.004, ry, x + 0.004, y0 + 0.01), '#3a2a20', bevel=0, shadow=0, outline=0)
            cv.shape(rrect(x - w, y0, x + w, y0 + h, 0.012), gold if first else lac, bevel=0.012, gloss=0.6 if first else 0.3, shadow=0.4,
                     sh_off=(0.008, 0.014), sh_blur=0.012)
            nch = 3
            ch = (h - 0.03) / nch
            for c in range(nch):
                (rm if first else gm).extend(hanzi_segs(cv.rng, x - w * 0.55, y0 + 0.015 + c * ch + ch * 0.12, w * 1.1, ch * 0.76))
    cv.over('#f2d67a', strokes(gm, 0.008) * 0.9)
    cv.over('#8f1f18', strokes(rm, 0.009) * 0.95)
    # writing desk with inkstone and brush
    cv.shape(band(0.775, 1.03), '#4a2c1c', bevel=0.012, shadow=0.45)
    cv.over('#7a4a2e', band(0.775, 0.795, 1.0) * 0.7)
    cv.shape(rrect(0.13, 0.835, 0.43, 0.935, 0.012), '#34343c', bevel=0.014, gloss=0.4, shadow=0.45)
    cv.shape(rrect(0.155, 0.85, 0.335, 0.92, 0.012), '#0a0a0e', bevel=0.012, depth=-1, gloss=0.6, shadow=0, outline=0.3)
    cv.add('#ffffff', ell(0.21, 0.868, 0.035, 0.008, soft=2.0) * 0.25)
    cv.shape(rrect(0.365, 0.85, 0.41, 0.92, 0.006), '#15151a', bevel=0.008, gloss=0.5, shadow=0.3)
    cv.shape(taper((0.53, 0.925), (0.875, 0.838), 0.024, 0.02), '#dcb660', bevel=0.008, gloss=0.5, shadow=0.4)
    cv.shape(taper((0.53, 0.925), (0.56, 0.9175), 0.028, 0.028), '#f0e6c8', bevel=0.006, shadow=0, ow=0.005)
    cv.shape(poly([(0.535, 0.908), (0.538, 0.94), (0.455, 0.945), (0.50, 0.925)]), '#16161c', bevel=0.008, shadow=0.3, ow=0.006)
    cv.shape(ell(0.80, 0.905, 0.035, 0.016), '#b2322a', bevel=0.008, shadow=0.3, gloss=0.4)
    if WIDE:
        cv.shape(rrect(1.03, 0.85, 1.17, 0.94, 0.01), '#b2322a', bevel=0.014, gloss=0.4, shadow=0.45)
        cv.shape(rrect(1.05, 0.865, 1.15, 0.925, 0.008), '#d6291c', bevel=0.008, depth=-0.8, shadow=0, gloss=0.3)
        cv.shape(rrect(0.96, 0.855, 1.0, 0.925, 0.008), '#d9cfb4', bevel=0.012, gloss=0.4, shadow=0.4)
        rollscroll(cv, -0.21, 0.86, -0.02, 0.06, '#f1e9d2')
        rollscroll(cv, -0.18, 0.80, 0.0, 0.055, '#e8dcc0')
    return fin(cv, 'bronze')


# ====================================================================== MEDIEVAL WONDERS
def hz_domesday_book():
    cv = Canvas(2116)
    cv.fill(tex(cv, '#8d8882', 0.22, 8))
    cv.img = cv.img * vgrad((0.55, 0.55, 0.60), (1.0, 1.0, 1.0), 0.0, 0.55)
    cv.mul(masonry(XMIN - 0.05, -0.02, XMAX + 0.05, 0.64, 0.088, 0.2, 0.006), 0.32)
    # round-headed window looking out on a Norman keep
    wxc = 0.665
    cv.shape(union(rect(wxc - 0.185, 0.235, wxc + 0.185, 0.50), ell(wxc, 0.235, 0.185)), '#bdb6aa', bevel=0.016, shadow=0.35)
    win = union(rect(wxc - 0.15, 0.235, wxc + 0.15, 0.468), ell(wxc, 0.235, 0.15))
    cv.shape(win, vgrad('#3f86d8', '#d6ebf8', 0.08, 0.42), bevel=0.012, depth=-1.0, shadow=0, gloss=0, outline=0.6, grad=0)
    cv.over('#ffffff', ell(wxc - 0.07, 0.19, 0.06, 0.02, soft=4.0) * win * 0.7)
    cv.shape(ell(wxc + 0.02, 0.50, 0.24, 0.12) * win, '#5f8f4a', bevel=0.02, shadow=0, outline=0.3)
    keep = '#ddd5c4'
    cv.shape(rect(wxc - 0.062, 0.275, wxc + 0.062, 0.425) * win, keep, bevel=0.01, shadow=0.2)
    cv.shape(boxes([(wxc - 0.085, 0.25, wxc - 0.048, 0.428), (wxc + 0.048, 0.25, wxc + 0.085, 0.428)]) * win, lighten(keep, 0.06), bevel=0.008, shadow=0.2)
    cv.shape(boxes([(wxc - 0.04 + 0.0245 * i, 0.262, wxc - 0.04 + 0.0245 * i + 0.014, 0.28) for i in range(4)] +
                   [(wxc + sx * 0.0665 - 0.0205 + 0.0155 * i, 0.237, wxc + sx * 0.0665 - 0.0205 + 0.0155 * i + 0.01, 0.254) for sx in (-1, 1) for i in range(3)]) * win,
             keep, bevel=0.004, shadow=0, ow=0.004)
    cv.over('#3a2e2a', boxes([(wxc - 0.03, 0.31, wxc - 0.018, 0.345), (wxc + 0.018, 0.31, wxc + 0.03, 0.345), (wxc - 0.014, 0.385, wxc + 0.014, 0.425)]) * win * 0.85)
    cv.shape(rect(wxc + 0.064, 0.175, wxc + 0.069, 0.245) * win, '#3a2a20', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(wxc + 0.069, 0.178), (wxc + 0.125, 0.19), (wxc + 0.069, 0.205)]) * win, '#c0392b', bevel=0.004, shadow=0, ow=0.004)
    cv.shape(rect(wxc - 0.205, 0.468, wxc + 0.205, 0.505), '#cfc8bc', bevel=0.01, shadow=0.35)
    cv.add('#fff4d8', blur(poly([(wxc - 0.15, 0.50), (wxc + 0.15, 0.50), (wxc + 0.02, 1.0), (wxc - 0.55, 1.0)], soft=3.0), 0.03) * 0.10)
    # desk
    cv.shape(band(0.62, 1.03), '#5a3a22', bevel=0.012, shadow=0.45)
    cv.over('#8a5c38', band(0.62, 0.64, 1.0) * 0.7)
    if WIDE:
        cv.shape(union(rect(1.085, 0.14, 1.125, 0.40), ell(1.105, 0.14, 0.02)), '#cfe6f6', bevel=0.008, depth=-1, shadow=0, gloss=0, outline=0.7)
        cv.shape(rrect(0.99, 0.70, 1.22, 0.76, 0.008), '#6a2f24', bevel=0.014, shadow=0.45)
        cv.shape(rrect(1.0, 0.645, 1.2, 0.705, 0.008), '#3f5a3a', bevel=0.014, shadow=0.35)
        cv.over('#e6d9b8', boxes([(1.21, 0.708, 1.222, 0.752), (1.19, 0.652, 1.202, 0.698)]) * 0.9)
        cv.shape(rect(-0.135, 0.36, -0.105, 0.66), '#2f2f36', bevel=0.01, gloss=0.5, shadow=0.4)
        cv.shape(ell(-0.12, 0.665, 0.06, 0.022), '#2f2f36', bevel=0.01, gloss=0.5, shadow=0.4)
        cv.shape(ell(-0.12, 0.365, 0.045, 0.016), '#2f2f36', bevel=0.008, gloss=0.5, shadow=0.2)
        cv.shape(rect(-0.14, 0.24, -0.10, 0.36), '#f1e9d2', bevel=0.016, depth=1.3, shadow=0.3)
        K.flame(cv, -0.12, 0.245, 0.12)
    # inkwell with the quill
    cv.shape(rrect(0.085, 0.655, 0.185, 0.765, 0.02), '#3a3a44', bevel=0.03, gloss=0.5, shadow=0.5)
    cv.shape(ell(0.135, 0.662, 0.04, 0.015), '#0c0c10', bevel=0.004, depth=-1, shadow=0, gloss=0.3, outline=0.4, ow=0.006)
    quill(cv, 0.135, 0.662, 0.31, 0.275, w=0.09)
    # the great ledger
    cx, cy, s = 0.545, 0.765, 0.66
    cv.shape(poly([(cx - s * 0.52, cy - s * 0.26), (cx, cy - s * 0.2), (cx + s * 0.52, cy - s * 0.26), (cx + s * 0.52, cy + s * 0.27), (cx, cy + s * 0.34),
                   (cx - s * 0.52, cy + s * 0.27)]), '#6a3a22', bevel=0.014, shadow=0.55, sh_off=(0.016, 0.026), sh_blur=0.03)
    cv.shape(poly([(cx - s * 0.485, cy - s * 0.27), (cx, cy - s * 0.205), (cx + s * 0.485, cy - s * 0.27), (cx + s * 0.485, cy + s * 0.245), (cx, cy + s * 0.31),
                   (cx - s * 0.485, cy + s * 0.245)]), '#cdbd96', bevel=0.008, shadow=0, outline=0.3)

    def pg(sgn, u, v):
        ya = (cy - s * 0.225) + (-s * 0.065) * u
        yb = (cy + s * 0.285) + (-s * 0.06) * u
        return (cx + sgn * s * 0.47 * u, ya + (yb - ya) * v)

    rules, ink, heads = [], [], []
    for sgn in (-1, 1):
        cv.shape(poly([pg(sgn, 0, 0), pg(sgn, 1, 0), pg(sgn, 1, 1), pg(sgn, 0, 1)]), '#f3e9cf', bevel=0.02, depth=0.8, shadow=0.15, gloss=0.1)
        for v in np.linspace(0.24, 0.9, 7):
            rules.append((pg(sgn, 0.10, v), pg(sgn, 0.92, v)))
            u = 0.12
            while u < 0.86:
                du = 0.10 + 0.14 * cv.rng.random()
                ink.append((pg(sgn, u, v - 0.045), pg(sgn, min(0.9, u + du), v - 0.045)))
                u += du + 0.04
        rules.append((pg(sgn, 0.10, 0.14), pg(sgn, 0.10, 0.93)))
        heads.append((pg(sgn, 0.2, 0.11), pg(sgn, 0.66, 0.11)))
    cv.over('#b02a22', strokes(rules, 0.004) * 0.6)
    cv.over('#2a1c14', strokes(ink, 0.008) * 0.75)
    cv.over('#b02a22', strokes(heads, 0.013) * 0.85)
    cv.mul(blur(rect(cx - 0.012, cy - s * 0.225, cx + 0.012, cy + s * 0.29), 0.008), 0.45)
    # the king's seal on its ribbon
    cv.shape(union(taper((0.70, 0.90), (0.83, 0.865), 0.026, 0.026), taper((0.70, 0.93), (0.84, 0.905), 0.026, 0.026)), '#a8261e', bevel=0.006, shadow=0.3, ow=0.006)
    seal(cv, 0.845, 0.885, 0.068)
    return fin(cv, 'gold', 'gold')


def hz_windmills_of_nashtifan():
    cv = Canvas(2117)
    sky2(cv, '#2f6fc0', '#ecdcb8', '#fff4dc', horizon=0.82, clouds=0.3)
    segs = []
    for i in range(int(14 * (XMAX - XMIN))):
        x = randx(cv.rng)
        y = 0.30 + 0.5 * cv.rng.random()
        L = 0.08 + 0.14 * cv.rng.random()
        segs.append(((x, y), (x + L, y - 0.008)))
    cv.add('#fff4dc', strokes(segs, 0.006, soft=2.0) * 0.22)
    K.hills(cv, 0.76, '#c9a472', 0.04)
    K.land(cv, '#cfa668', 0.865, haze_col='#ecdcb8', haze=0.3)
    adobe, adobe_d, wood = '#d3a066', '#a87645', '#c09a6a'
    P = 0.257
    xs = [0.115 + P * k for k in (range(-2, 6) if WIDE else range(0, 4))]
    top, lint, b0, b1, base, gnd = 0.245, 0.268, 0.305, 0.605, 0.63, 0.865
    Rr = 0.084
    for i in range(len(xs) - 1):
        xa, xb = xs[i] + 0.03, xs[i + 1] - 0.03
        xc = (xa + xb) / 2
        cv.shape(rect(xa, top + 0.02, xb, base + 0.01), '#553a26', bevel=0.006, shadow=0, gloss=0)
        cv.shape(boxes([(xc - Rr, y - 0.005, xc + Rr, y + 0.005) for y in (0.33, 0.42, 0.51, 0.585)]), '#3a2618', bevel=0, shadow=0, outline=0)
        cv.shape(rect(xc - 0.007, top + 0.02, xc + 0.007, base), '#3a2618', bevel=0.004, shadow=0, outline=0.3, ow=0.004)
        ph = 8 + cv.rng.random() * 44
        blades = sorted((math.sin(math.radians(ph + 60 * j)), Rr * math.cos(math.radians(ph + 60 * j))) for j in range(6))
        for (dz, bxp) in blades:
            x0b, x1b = sorted((xc + bxp * 0.28, xc + bxp))
            if x1b - x0b < 0.014:
                x0b, x1b = xc + bxp - 0.007, xc + bxp + 0.007
            m = rect(x0b, b0, x1b, b1)
            cv.shape(m, mix(darken(wood, 0.5), wood, (dz + 1) / 2), bevel=0.006, shadow=0.25 if dz > 0 else 0.1, sh_off=(0.006, 0.006), sh_blur=0.008,
                     ow=0.006, outline=0.5)
            cv.mul(strokes([((x, b0), (x, b1)) for x in np.arange(x0b + 0.012, x1b - 0.004, 0.012)] +
                           [((x0b, y), (x1b, y)) for y in (0.33, 0.42, 0.51, 0.585)], 0.003) * m, 0.3)
    cv.shape(rect(XMIN - 0.05, lint - 0.013, XMAX + 0.05, lint + 0.014), '#6a4a30', bevel=0.008, shadow=0.3)
    for x in xs:
        cv.shape(rect(x - 0.035, top, x + 0.05, base + 0.01), adobe_d, bevel=0.008, shadow=0.35)
        pier = rect(x - 0.035, top, x + 0.03, base + 0.01)
        cv.shape(pier, adobe, bevel=0.012, shadow=0)
        cv.mul(masonry(x - 0.035, top + 0.01, x + 0.03, base, 0.03, 0.07, 0.004) * pier, 0.13)
    # the mill rooms below
    cv.shape(rect(XMIN - 0.05, base, XMAX + 0.05, gnd + 0.01), adobe, bevel=0.014, shadow=0.35)
    cv.mul(masonry(XMIN - 0.05, base + 0.02, XMAX + 0.05, gnd, 0.027, 0.065, 0.004), 0.13)
    cv.shape(rect(XMIN - 0.05, base - 0.012, XMAX + 0.05, base + 0.017), lighten(adobe, 0.14), bevel=0.008, shadow=0.25)
    for i in range(len(xs) - 1):
        xc = (xs[i] + xs[i + 1]) / 2
        cv.shape(union(rect(xc - 0.032, 0.745, xc + 0.032, gnd + 0.004), ell(xc, 0.745, 0.032)), '#3a2416', bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.4)
        cv.over('#3a2416', boxes([(xc - 0.085, 0.70, xc - 0.065, 0.725), (xc + 0.065, 0.70, xc + 0.085, 0.725)]) * 0.8)
    cv.shape(ells([(0.36, 0.875, 0.03, 0.022), (0.40, 0.88, 0.03, 0.022), (0.38, 0.855, 0.03, 0.022)]), '#e6d2a0', bevel=0.012, shadow=0.3, ow=0.006)
    person(cv, 0.61, 0.925, 0.13, robe='#f0e8d8', hat='#b02a22')
    if WIDE:
        person(cv, -0.08, 0.93, 0.13, robe='#3f5f8a', hat='#f0e8d8')
        cv.shape(ells([(1.08, 0.88, 0.03, 0.022), (1.12, 0.885, 0.03, 0.022), (1.10, 0.86, 0.03, 0.022), (1.15, 0.88, 0.03, 0.022)]), '#e6d2a0', bevel=0.012, shadow=0.3, ow=0.006)
    return fin(cv, 'gold', 'gold')


def hz_book_of_optics():
    cv = Canvas(2118)
    K.interior(cv, '#120f2e', '#4d4192', cy=0.40)
    lx, ly = 0.60, 0.805
    F = (0.335, ly)
    endx = -0.03 if WIDE else F[0] - 0.12
    if WIDE:
        # the light source on the right, a screen catching the image on the left
        cv.shape(ell(1.13, 0.93, 0.07, 0.022), '#c9963c', bevel=0.012, gloss=0.6, shadow=0.5)
        cv.shape(rect(1.105, 0.83, 1.155, 0.93), '#f1e9d2', bevel=0.02, depth=1.3, shadow=0.3)
        K.flame(cv, 1.13, 0.84, 0.13)
        cv.shape(rect(-0.075, 0.675, -0.03, 0.935), '#f4f0e4', bevel=0.012, shadow=0.5)
        cv.shape(rect(-0.14, 0.925, 0.02, 0.95), '#6a4426', bevel=0.008, shadow=0.4)
    pg = openbook(cv, 0.5, 0.405, 0.80, cover='#2f5a4a', paper='#f4ecd4')
    ink, red = '#262645', '#b02a22'
    # left page: the eye and its visual rays
    ex, ey = pg(-1, 0.50, 0.40)
    er = 0.088
    eye = union(ring(ex, ey, er, er, 0.013), ring(ex + er * 0.52, ey, er * 0.3, er * 0.46, 0.009),
                arc(ex + er * 0.62, ey, er * 0.62, er * 0.62, -42, 42, 0.009),
                line([(ex - er * 0.97, ey - 0.012), (ex - er * 1.5, ey + er * 0.75)], 0.009),
                line([(ex - er * 0.9, ey + 0.03), (ex - er * 1.28, ey + er * 0.95)], 0.009),
                ring(ex, ey, er * 0.62, er * 0.62, 0.005))
    cv.over(ink, eye * 0.92)
    cv.over(red, strokes([((ex + er * 1.27, ey), pg(-1, 0.03, v)) for v in (0.16, 0.40, 0.64)], 0.008) * 0.9)

    def rows(sgn, v0, v1, n, u0=0.12, u1=0.88):
        out = []
        for v in np.linspace(v0, v1, n):
            u = u0
            while u < u1 - 0.05:
                du = 0.10 + 0.16 * cv.rng.random()
                out.append((pg(sgn, u, v), pg(sgn, min(u1, u + du), v)))
                u += du + 0.04
        return out

    cv.over(ink, strokes(rows(-1, 0.74, 0.92, 3) + rows(1, 0.74, 0.92, 3), 0.008) * 0.7)
    cv.over(red, strokes(rows(-1, 0.075, 0.075, 1, 0.3, 0.8) + rows(1, 0.075, 0.075, 1, 0.25, 0.8), 0.011) * 0.8)
    # right page: light through a pinhole throws an inverted image
    cv.over(ink, strokes([(pg(1, 0.5, 0.16), pg(1, 0.5, 0.36)), (pg(1, 0.5, 0.42), pg(1, 0.5, 0.63))], 0.013) * 0.92)
    cv.over(ink, strokes([(pg(1, 0.82, 0.25), pg(1, 0.20, 0.521)), (pg(1, 0.82, 0.53), pg(1, 0.20, 0.259))], 0.006) * 0.8)
    cv.over(red, poly([pg(1, 0.75, 0.53), pg(1, 0.89, 0.53), pg(1, 0.82, 0.25)]) * 0.92)
    cv.over(red, poly([pg(1, 0.14, 0.259), pg(1, 0.26, 0.259), pg(1, 0.20, 0.521)]) * 0.6)
    cv.mul(blur(rect(0.488, 0.225, 0.512, 0.635), 0.008), 0.45)
    # the lens bringing parallel rays to a focus
    beam = '#ffe27a'
    rays = []
    for dy in (-0.058, 0.0, 0.058):
        rays.append(((XMAX + 0.05, ly + dy), (lx, ly + dy)))
        rays.append(((lx, ly + dy), F))
        rays.append((F, (endx, ly - dy * 0.45 * (F[0] - endx) / 0.12)))
    rm = strokes(rays, 0.011, soft=1.0)
    cv.glow(rm, beam, 0.02, 0.7)
    cv.add(lighten(beam, 0.5), rm * 0.95)
    cv.glow(ell(F[0], F[1], 0.014), '#fff6c8', 0.03, 1.0)
    cv.over('#fffbe6', ell(F[0], F[1], 0.012, soft=1.2))
    cv.shape(union(rect(lx - 0.012, ly + 0.08, lx + 0.012, ly + 0.118), ell(lx, ly + 0.12, 0.058, 0.014)), '#c9963c', bevel=0.008, gloss=0.6, shadow=0.4)
    lens = inter(ell(lx - 0.075, ly, 0.105, 0.135), ell(lx + 0.075, ly, 0.105, 0.135))
    cv.shape(lens, '#bdeaf6', bevel=0.022, depth=1.4, gloss=0.9, shadow=0.35)
    cv.add('#ffffff', shift(lens, -0.008, -0.012) * lens * ell(lx - 0.012, ly - 0.03, 0.012, 0.05, soft=2.0) * 0.7)
    return fin(cv, 'gold', 'gold')


def hz_lazzaretto_vecchio():
    cv = Canvas(2119)
    hz = 0.36
    sky2(cv, '#6f7a86', '#eadcae', '#f4ecd0', horizon=hz, clouds=0.5)
    K.sea(cv, '#4f8a88', hz, glint='#f4ecd0', waves=0.45)
    # Venice on the horizon
    sk = [(0.30, 0.05, 0.02), (0.355, 0.012, 0.085), (0.39, 0.07, 0.028), (0.49, 0.04, 0.02), (0.66, 0.08, 0.024), (0.78, 0.012, 0.06), (0.82, 0.07, 0.02)]
    if WIDE:
        sk += [(-0.2, 0.09, 0.022), (-0.08, 0.012, 0.07), (-0.04, 0.08, 0.026), (0.1, 0.06, 0.018), (0.98, 0.08, 0.022), (1.08, 0.012, 0.075), (1.12, 0.1, 0.028)]
    sil = union(boxes([(x, hz - 0.004 - h, x + w, hz + 0.004) for (x, w, h) in sk]), ell(0.425, hz - 0.03, 0.022, 0.024), ell(0.70, hz - 0.024, 0.02, 0.022))
    cv.over('#7f8c98', sil * 0.7)
    # the island: brick sea wall, long ward buildings, church tower
    loop = [(0.14, 0.52), (0.22, 0.445), (0.50, 0.42), (0.80, 0.43), (0.93, 0.475), (0.955, 0.545), (0.87, 0.61), (0.55, 0.64), (0.24, 0.625), (0.14, 0.52)]
    isl = poly(smooth(loop), soft=1.0)
    cv.mul(blur(shift(isl, 0.0, 0.035), 0.016) * (1 - isl), 0.3)
    cv.shape(isl, '#b5673c', bevel=0.01, shadow=0.3)
    cv.shape(shift(isl, 0.0, -0.026) * isl, '#b3ad78', bevel=0.008, shadow=0, outline=0.35, ow=0.006)
    cv.shape(ells([(0.25, 0.53, 0.028, 0.022), (0.565, 0.60, 0.03, 0.022), (0.90, 0.52, 0.024, 0.02), (0.20, 0.50, 0.02, 0.017)]), '#3f6f44', bevel=0.012, shadow=0.25, ow=0.006)
    cv.shape(rect(0.545, 0.375, 0.582, 0.455), '#eadfc4', bevel=0.008, shadow=0.25)
    cv.shape(poly([(0.538, 0.378), (0.5635, 0.325), (0.589, 0.378)]), '#b8583a', bevel=0.008, shadow=0.15)
    wall, roofc = '#eadfc4', '#b8583a'
    for (xa, xb, ry, rh, wh) in ((0.30, 0.86, 0.447, 0.04, 0.028), (0.21, 0.52, 0.525, 0.046, 0.034), (0.60, 0.89, 0.515, 0.046, 0.033)):
        cv.shape(rect(xa, ry + rh - 0.004, xb, ry + rh + wh), wall, bevel=0.006, shadow=0.3, sh_off=(0.006, 0.01), sh_blur=0.008)
        n = int((xb - xa) / 0.03)
        cv.over('#4a3a30', boxes([(xa + 0.012 + i * (xb - xa - 0.024) / n, ry + rh + wh * 0.3, xa + 0.012 + i * (xb - xa - 0.024) / n + 0.013, ry + rh + wh)
                                  for i in range(n)]) * 0.8)
        cv.shape(rect(xa - 0.008, ry, xb + 0.008, ry + rh), roofc, bevel=0.014, depth=1.3, shadow=0.25, sh_off=(0.004, 0.008), sh_blur=0.008)
        nc = int((xb - xa) / 0.075)
        cv.shape(boxes([(xa + 0.03 + i * (xb - xa - 0.06) / max(1, nc - 1), ry - 0.02, xa + 0.03 + i * (xb - xa - 0.06) / max(1, nc - 1) + 0.016, ry + 0.012)
                        for i in range(nc)]), '#f4eedc', bevel=0.005, shadow=0.2, sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.005)
    # jetty and mooring posts
    cv.shape(poly([(0.405, 0.632), (0.455, 0.632), (0.485, 0.80), (0.415, 0.80)]), '#8a6a4a', bevel=0.006, shadow=0.3)
    cv.mul(strokes([((0.40, y), (0.49, y)) for y in np.arange(0.65, 0.80, 0.022)], 0.004) * rect(0.40, 0.632, 0.49, 0.80), 0.3)
    posts = [((0.775, 0.875), (0.792, 0.745)), ((0.80, 0.88), (0.80, 0.735)), ((0.825, 0.875), (0.808, 0.75)), ((0.10, 0.74), (0.108, 0.665)), ((0.125, 0.745), (0.117, 0.67))]
    if WIDE:
        posts += [((1.10, 0.80), (1.112, 0.70)), ((1.13, 0.805), (1.12, 0.705)), ((-0.14, 0.90), (-0.128, 0.78)), ((-0.115, 0.905), (-0.123, 0.785))]
    cv.shape(capsules(posts, 0.018), '#4a3424', bevel=0.006, shadow=0.3, ow=0.007)
    cv.over('#e6dcc0', capsules([((b[0], b[1] + 0.012), (b[0], b[1] + 0.02)) for (a, b) in posts], 0.018) * 0.85)
    # the boat flying the yellow flag of quarantine
    hull = poly([(0.185, 0.842), (0.215, 0.868), (0.565, 0.868), (0.60, 0.835), (0.585, 0.87), (0.535, 0.93), (0.255, 0.93), (0.205, 0.885)])
    cv.mul(blur(ell(0.39, 0.935, 0.2, 0.02), 0.012), 0.35)
    cv.shape(rect(0.376, 0.655, 0.388, 0.87), '#3a2a20', bevel=0.004, shadow=0.2, ow=0.006)
    cv.shape(line([(0.265, 0.755), (0.505, 0.70)], 0.024), '#efe6d0', bevel=0.008, shadow=0.25, ow=0.007)
    cv.shape(hull, '#5a3a26', bevel=0.016, shadow=0.35, gloss=0.3)
    cv.over('#c9a878', strokes([((0.215, 0.874), (0.565, 0.874))], 0.008) * hull * 0.9)
    person(cv, 0.49, 0.872, 0.10, robe='#2a2a34', hat='#1c1c22', shadow=0.1)
    cv.shape(poly([(0.382, 0.658), (0.382, 0.735), (0.235, 0.722), (0.268, 0.697), (0.235, 0.672)]), '#f6d420', bevel=0.008, gloss=0.3, shadow=0.3, ow=0.008)
    if WIDE:
        cv.shape(poly([(1.02, 0.60), (1.035, 0.615), (1.19, 0.615), (1.21, 0.598), (1.185, 0.645), (1.045, 0.645)]), '#5a3a26', bevel=0.01, shadow=0.3)
        cv.shape(poly([(1.11, 0.50), (1.17, 0.60), (1.11, 0.60)]), '#efe6d0', bevel=0.01, shadow=0.2)
        cv.shape(rect(1.104, 0.49, 1.11, 0.615), '#3a2a20', bevel=0, shadow=0, outline=0)
    return fin(cv, 'gold', 'gold')


def hz_tabula_rogeriana():
    cv = Canvas(2120)
    K.interior(cv, '#2c0c12', '#8a2c36', cy=0.5)
    cx, cy, r = 0.5, 0.5, 0.40
    if WIDE:
        # the Book of Roger, left; an astrolabe, right
        bk = rot(rrect(-0.225, 0.40, -0.035, 0.68, 0.012), -8, -0.13, 0.54)
        cv.shape(bk, '#2f5a4a', bevel=0.016, shadow=0.55, gloss=0.3)
        cv.shape(rot(union(ring(-0.13, 0.54, 0.045, 0.06, 0.008), regpoly(-0.13, 0.54, 0.028, 4)), -8, -0.13, 0.54), '#e6c24a', bevel=0.005, gloss=0.7, shadow=0, ow=0.005)
        cv.shape(rot(boxes([(-0.225, 0.40, -0.19, 0.435), (-0.07, 0.40, -0.035, 0.435), (-0.225, 0.645, -0.19, 0.68), (-0.07, 0.645, -0.035, 0.68)]), -8, -0.13, 0.54),
                 '#e6c24a', bevel=0.006, gloss=0.7, shadow=0, ow=0.005)
        ax, ay, ar = 1.10, 0.60, 0.115
        cv.shape(ring(ax, ay - ar - 0.03, 0.022, 0.022, 0.012), '#c9963c', bevel=0.005, gloss=0.6, shadow=0.4)
        cv.shape(ell(ax, ay, ar), agrad('#f0c868', '#8a5a20', 55), bevel=0.02, depth=1.3, gloss=0.6, shadow=0.55, grad=0)
        cv.shape(ell(ax, ay, ar * 0.84), '#d9a441', bevel=0.01, depth=-0.6, shadow=0, gloss=0.3, outline=0.4, ow=0.006, grad=0)
        cv.shape(union(ring(ax, ay + ar * 0.2, ar * 0.5, ar * 0.5, 0.01), ring(ax - ar * 0.1, ay - ar * 0.1, ar * 0.3, ar * 0.3, 0.008),
                       strokes([((ax - ar * 0.8, ay), (ax + ar * 0.8, ay)), ((ax, ay - ar * 0.8), (ax, ay + ar * 0.8))], 0.006)) * ell(ax, ay, ar * 0.82),
                 '#f6e2a0', bevel=0.004, gloss=0.6, shadow=0.2, sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.004)
        cv.shape(rot(rrect(ax - ar * 0.95, ay - 0.011, ax + ar * 0.95, ay + 0.011, 0.008), 32, ax, ay), '#8a5a20', bevel=0.006, gloss=0.5, shadow=0.3, ow=0.005)
        cv.shape(ell(ax, ay, 0.014), '#f6e2a0', bevel=0.006, gloss=0.8, shadow=0)
    # the silver disc
    cv.shape(ell(cx, cy, r), agrad('#f6f9fc', '#7c8794', 55), bevel=0.035, depth=1.4, gloss=0.7, shadow=0.55, sh_off=(0.016, 0.028), sh_blur=0.03, grad=0)
    cv.mul(strokes([((cx + r * 0.90 * math.cos(a), cy + r * 0.90 * math.sin(a)), (cx + r * 0.965 * math.cos(a), cy + r * 0.965 * math.sin(a)))
                    for a in np.linspace(0, 2 * math.pi, 49)[:-1]], 0.005), 0.3)
    sea = ell(cx, cy, r * 0.875)
    cv.shape(sea, rgrad(cx, cy, r, '#4a9ac0', '#1f4f7a'), bevel=0.012, depth=-0.7, gloss=0.1, shadow=0, outline=0.5, grad=0)
    clip = ell(cx, cy, r * 0.805)
    africa = [(0.10, 0.34), (0.24, 0.41), (0.34, 0.435), (0.43, 0.405), (0.52, 0.445), (0.60, 0.43), (0.67, 0.465), (0.75, 0.44), (0.90, 0.40),
              (0.95, 0.15), (0.5, 0.02), (0.05, 0.15), (0.10, 0.34)]
    europe = [(0.50, 0.565), (0.575, 0.53), (0.65, 0.55), (0.735, 0.525), (0.83, 0.56), (0.85, 0.66), (0.74, 0.80), (0.62, 0.84), (0.555, 0.74), (0.52, 0.665), (0.50, 0.565)]
    asia = [(0.08, 0.47), (0.21, 0.475), (0.315, 0.50), (0.355, 0.47), (0.40, 0.475), (0.425, 0.50), (0.455, 0.565), (0.45, 0.66), (0.49, 0.75), (0.44, 0.85),
            (0.30, 0.88), (0.16, 0.76), (0.08, 0.47)]
    land = union(poly(smooth(africa), soft=1.0), poly(smooth(europe), soft=1.0), poly(smooth(asia), soft=1.0),
                 ells([(0.565, 0.495, 0.02, 0.013), (0.645, 0.495, 0.014, 0.01), (0.30, 0.455, 0.014, 0.009), (0.475, 0.80, 0.013, 0.02)], soft=1.0)) * clip
    lc = tex(cv, '#dcc27c', 0.22, 9)
    lc = np.clip(lc * (1 - 0.25 * np.clip((noise(cv.rng, 5, 2) - 0.5) * 4, 0, 1)[..., None] * np.array([0.6, 0.0, 0.9], np.float32)), 0, 1)
    cv.shape(land, lc, bevel=0.008, depth=1.0, gloss=0.1, shadow=0.3, sh_off=(0.004, 0.007), sh_blur=0.006, ow=0.007, outline=0.6)
    # climate bands, rivers and mountains
    cv.over('#8f2a22', strokes([((cx - r, y), (cx + r, y)) for y in np.linspace(0.255, 0.745, 8)], 0.004) * clip * 0.4)
    rv = union(line(smooth([(0.50, 0.215), (0.52, 0.28), (0.495, 0.34), (0.525, 0.44)]), 0.008), line(smooth([(0.50, 0.215), (0.455, 0.19)]), 0.007),
               line(smooth([(0.50, 0.215), (0.545, 0.19)]), 0.007), line(smooth([(0.24, 0.62), (0.30, 0.56), (0.335, 0.505)]), 0.007),
               line(smooth([(0.70, 0.70), (0.66, 0.62), (0.69, 0.555)]), 0.007))
    cv.over('#2f76a8', rv * land * 0.9)
    mts = polys([[(x - 0.02, y + 0.014), (x, y - 0.018), (x + 0.02, y + 0.014)] for (x, y) in
                 ((0.44, 0.17), (0.48, 0.165), (0.52, 0.165), (0.56, 0.17), (0.70, 0.62), (0.735, 0.615), (0.20, 0.57), (0.235, 0.565), (0.33, 0.72), (0.365, 0.715),
                  (0.30, 0.27), (0.72, 0.30), (0.755, 0.305))])
    cv.shape(mts * land, '#8a4a2c', bevel=0.005, shadow=0.2, sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.004, outline=0.4)
    cv.over('#b02a22', dots([(0.62, 0.36), (0.36, 0.60), (0.64, 0.62), (0.25, 0.35), (0.40, 0.30), (0.74, 0.70), (0.28, 0.72)], 0.008) * land)
    # a pair of dividers stepping off distances
    hx, hy = 0.85, 0.845
    for tip in ((0.575, 0.60), (0.70, 0.515)):
        mid = (hx + (tip[0] - hx) * 0.7, hy + (tip[1] - hy) * 0.7)
        cv.shape(taper((hx, hy), mid, 0.034, 0.022), '#4a4e5a', bevel=0.01, depth=1.3, gloss=0.6, shadow=0.45)
        cv.shape(taper(mid, tip, 0.018, 0.002), '#e2e8ee', bevel=0.005, gloss=0.8, shadow=0.35, ow=0.007)
    cv.shape(ell(hx, hy, 0.038), '#dba640', bevel=0.02, depth=1.4, gloss=0.8, shadow=0.4)
    cv.shape(ell(hx, hy, 0.012), '#7a5a1c', bevel=0.005, shadow=0, gloss=0.3)
    return fin(cv, 'gold', 'gold')


def hz_damascus_forges():
    cv = Canvas(2121)
    K.interior(cv, '#120c0c', '#5e2c18', cx=0.52, cy=0.45)
    fx = 0.52
    if WIDE:
        # bellows and wootz ingots, left; quenching barrel and finished blades, right
        cv.shape(poly([(-0.22, 0.44), (-0.05, 0.50), (0.14, 0.535), (0.14, 0.565), (-0.05, 0.60), (-0.22, 0.66)]), '#7a4a2c', bevel=0.02, shadow=0.5)
        cv.mul(strokes([((-0.2 + 0.035 * i, 0.45 + 0.012 * i), (-0.2 + 0.035 * i, 0.65 - 0.012 * i)) for i in range(5)], 0.005), 0.35)
        cv.shape(rect(0.13, 0.54, 0.22, 0.56), '#3a3e48', bevel=0.006, gloss=0.5, shadow=0.3)
        cv.shape(rect(-0.23, 0.80, 0.02, 0.83), '#5a3a26', bevel=0.008, shadow=0.4)
        cv.shape(ells([(-0.18 + 0.065 * i, 0.785, 0.03, 0.016) for i in range(3)] + [(-0.148 + 0.065 * i, 0.758, 0.03, 0.016) for i in range(2)]), '#8f98a4',
                 bevel=0.01, gloss=0.7, shadow=0.3, ow=0.006)
        cv.shape(rrect(1.03, 0.62, 1.19, 0.90, 0.02), '#6a4426', bevel=0.03, depth=1.3, shadow=0.5)
        cv.shape(boxes([(1.025, 0.67, 1.195, 0.69), (1.025, 0.83, 1.195, 0.85)]), '#3a3e48', bevel=0.005, gloss=0.5, shadow=0.15)
        cv.shape(ell(1.11, 0.625, 0.075, 0.02), '#2f6f8a', bevel=0.006, depth=-1, shadow=0, gloss=0.5, outline=0.4)
        cv.shape(rect(0.99, 0.20, 1.23, 0.225), '#5a3a26', bevel=0.008, shadow=0.4)
        for i in range(4):
            bxx = 1.02 + 0.06 * i
            cv.shape(poly([(bxx - 0.012, 0.25), (bxx + 0.012, 0.25), (bxx + 0.01, 0.47), (bxx, 0.52), (bxx - 0.01, 0.47)]), '#b9c4d0', bevel=0.008, gloss=0.8, shadow=0.35)
            cv.shape(union(rect(bxx - 0.03, 0.24, bxx + 0.03, 0.255), rect(bxx - 0.008, 0.20, bxx + 0.008, 0.245)), '#d9a441', bevel=0.005, gloss=0.6, shadow=0.2)
    # brick furnace with its glowing mouth
    body = union(rect(fx - 0.30, 0.20, fx + 0.30, 0.67), ell(fx, 0.20, 0.30, 0.10))
    cv.shape(body, tex(cv, '#6f4636', 0.25, 10), bevel=0.02, shadow=0.45)
    cv.mul(masonry(fx - 0.30, 0.10, fx + 0.30, 0.67, 0.04, 0.085, 0.005) * body, 0.3)
    mouth = union(rect(fx - 0.155, 0.36, fx + 0.155, 0.605), ell(fx, 0.36, 0.155, 0.135))
    cv.glow(mouth, '#ff8a2c', 0.08, 0.85)
    cv.shape(mouth, rgrad(fx, 0.50, 0.27, '#fff3a8', '#d23c18'), bevel=0.014, depth=-1.0, gloss=0, shadow=0, outline=0.6, grad=0)
    K.flame(cv, fx - 0.092, 0.60, 0.17, glow=False)
    K.flame(cv, fx + 0.095, 0.60, 0.15, glow=False)
    coal = ells([(fx - 0.125 + 0.0415 * i, 0.592 + 0.006 * (i % 2), 0.028, 0.02) for i in range(7)]) * mouth
    cv.shape(coal, '#3a1810', bevel=0.008, shadow=0, outline=0.3, gloss=0)
    cv.add('#ff7a1c', dots([(fx - 0.125 + 0.0415 * i, 0.588) for i in range(7)], 0.008, soft=1.5) * 0.8)
    # the crucible of molten wootz steel
    cr = poly([(fx - 0.066, 0.435), (fx + 0.066, 0.435), (fx + 0.048, 0.565), (fx + 0.022, 0.588), (fx - 0.022, 0.588), (fx - 0.048, 0.565)], soft=1.0)
    cv.shape(cr, '#806050', bevel=0.02, depth=1.3, gloss=0.3, shadow=0.3)
    cv.glow(ell(fx, 0.435, 0.055, 0.018), '#fff0a0', 0.035, 1.0)
    cv.shape(ell(fx, 0.435, 0.058, 0.018), '#fff6c8', bevel=0.004, shadow=0, outline=0.5, ow=0.006, gloss=0, grad=0)
    cv.add('#ffd27a', dots([(fx - 0.03, 0.385), (fx + 0.025, 0.36), (fx + 0.05, 0.40), (fx - 0.055, 0.345), (fx + 0.005, 0.32)], 0.006, soft=1.2))
    # anvil
    an = union(rect(0.40, 0.765, 0.77, 0.82), poly([(0.41, 0.765), (0.41, 0.812), (0.295, 0.777)]),
               poly([(0.48, 0.82), (0.70, 0.82), (0.66, 0.89), (0.73, 0.97), (0.45, 0.97), (0.52, 0.89)]))
    cv.shape(an, '#3d414c', bevel=0.016, gloss=0.5, shadow=0.5)
    # the blade with its watered pattern, hilt to the lower left
    x0, y0, x1, y1 = 0.115, 0.875, 0.905, 0.60
    L = math.hypot(x1 - x0, y1 - y0)
    A_ = lambda m: aim(m, x0, y0, x1, y1)
    g = 0.185
    blade = poly([(x0 + g, y0 - 0.044), (x0 + L * 0.80, y0 - 0.042), (x0 + L * 0.93, y0 - 0.028), (x0 + L, y0 + 0.004), (x0 + L * 0.84, y0 + 0.036), (x0 + g, y0 + 0.044)], soft=0.8)
    bl = A_(blade)
    cv.shape(bl, vgrad('#dfe7ee', '#8a96a6', 0.55, 0.9), bevel=0.014, depth=1.3, gloss=0.8, shadow=0.5, grad=0)
    waves = []
    for k in range(6):
        yk = y0 - 0.034 + 0.0135 * k
        pts = [(x, yk + 0.007 * math.sin(x * 46 + k * 1.7) + 0.004 * math.sin(x * 103 + k)) for x in np.linspace(x0 + g + 0.01, x0 + L * 0.95, 60)]
        waves += list(zip(pts[:-1], pts[1:]))
    wm = A_(strokes(waves, 0.0045)) * bl
    cv.mul(wm, 0.38)
    cv.add('#ffffff', shift(wm, 0.003, 0.005) * bl * 0.3)
    cv.add('#ff9a3c', bl * blur(ell(fx, 0.62, 0.22, 0.14), 0.05) * 0.3)
    cv.shape(A_(rrect(x0 + 0.035, y0 - 0.024, x0 + g, y0 + 0.024, 0.01)), '#3a2218', bevel=0.012, shadow=0.4)
    cv.mul(A_(strokes([((x0 + 0.05 + 0.02 * i, y0 - 0.024), (x0 + 0.062 + 0.02 * i, y0 + 0.024)) for i in range(6)], 0.004)), 0.4)
    cv.shape(A_(rrect(x0 + g - 0.016, y0 - 0.092, x0 + g + 0.014, y0 + 0.092, 0.012)), '#dba640', bevel=0.012, gloss=0.7, shadow=0.4)
    cv.shape(A_(ell(x0 + 0.022, y0, 0.03, 0.034)), '#dba640', bevel=0.014, gloss=0.7, shadow=0.4)
    return fin(cv, 'gold', 'gold')


def hz_althing():
    cv = Canvas(2122)
    K.sky(cv, 'arctic', horizon=0.34, clouds=0.5)
    K.mountains(cv, 0.345, '#7f93ad', n=4, height=0.15, snow=True)
    K.land(cv, '#86a155', 0.34, haze_col='#e6f3fa', haze=0.4, rough=0.3)
    basalt = '#4c505a'
    # the rift: a dark cleft with a waterfall between two walls of columnar basalt
    cv.shape(rect(0.655, 0.325, 0.75, 0.585), '#1e2026', bevel=0.004, shadow=0, gloss=0, outline=0)
    cv.over('#eef6fa', poly([(0.69, 0.33), (0.712, 0.33), (0.722, 0.58), (0.682, 0.58)], soft=2.0) * 0.9)
    t1 = [(XMIN - 0.06, 0.295), (0.02, 0.285), (0.20, 0.31), (0.40, 0.30), (0.56, 0.325), (0.665, 0.31)]
    t2 = [(0.74, 0.32), (0.86, 0.30), (1.02, 0.325), (XMAX + 0.06, 0.31)]
    wall1 = poly(t1 + [(0.672, 0.585), (0.40, 0.575), (0.10, 0.60), (XMIN - 0.06, 0.625)], soft=1.0)
    wall2 = poly(t2 + [(XMAX + 0.06, 0.60), (0.95, 0.578), (0.735, 0.57)], soft=1.0)
    for wm_ in (wall1, wall2):
        cv.shape(wm_, streaked(cv, basalt, 0.5, fine=34), bevel=0.02, depth=1.2, gloss=0.15, shadow=0.35)
    cv.mul(strokes([((x, 0.27), (x + 0.004, 0.63)) for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.03)], 0.004) * union(wall1, wall2), 0.3)
    cv.shape(union(line(t1, 0.02), line(t2, 0.02)), '#7f9a4a', bevel=0.006, shadow=0.15, ow=0.007)
    K.puff(cv, 0.702, 0.58, 0.04, n=3, col='#ffffff', drift=(0.0, -0.012), a=0.6)
    rv = line(smooth([(0.70, 0.59), (0.745, 0.635), (0.84, 0.66), (0.905, 0.72), (1.02, 0.76), (XMAX + 0.06, 0.80)]), 0.036)
    cv.shape(rv, '#7fb8d8', bevel=0.008, depth=-0.8, shadow=0, gloss=0.4, outline=0.35, ow=0.007)
    if WIDE:
        for (tx, ty, ts, tc) in ((-0.14, 0.80, 0.2, '#ece4d0'), (-0.03, 0.72, 0.15, '#d9c9a8'), (1.07, 0.93, 0.2, '#ece4d0'), (1.19, 0.86, 0.17, '#d9c9a8')):
            K.tent(cv, tx, ty, ts, col=tc)
        for (x, b, s, c, hc) in ((-0.2, 0.93, 0.12, '#3a4a7a', '#c9a070'), (-0.1, 0.95, 0.125, '#8a5a3a', '#6a4a30'), (0.0, 0.90, 0.115, '#4a6a4a', '#d9c090'),
                                 (0.95, 0.80, 0.11, '#8a3a2a', '#6a4a30'), (1.02, 0.83, 0.115, '#5a4a7a', '#c9a070'), (1.16, 0.97, 0.13, '#8a7a3a', '#8a5a34')):
            person(cv, x, b, s, robe=c, skin=hc)
    # the Law Rock and the lawspeaker
    lr = poly(smooth([(0.24, 0.69), (0.275, 0.61), (0.35, 0.56), (0.45, 0.545), (0.55, 0.565), (0.615, 0.62), (0.64, 0.69), (0.44, 0.70), (0.24, 0.69)]), soft=1.2)
    cv.shape(lr, tex(cv, '#8f949c', 0.25, 12), bevel=0.035, depth=1.3, shadow=0.4)
    cv.shape(line([(0.48, 0.44), (0.527, 0.385)], 0.022), '#b3261e', bevel=0.006, shadow=0.2, ow=0.006)
    person(cv, 0.455, 0.56, 0.165, robe='#b3261e', skin='#e0b890')
    cv.shape(line(smooth([(0.25, 0.692), (0.44, 0.706), (0.63, 0.692)]), 0.022), '#7f9a4a', bevel=0.006, shadow=0, ow=0.006)
    # the assembly
    back = [(0.165, 0.745, 0.095, '#5a4a7a', '#c9a070'), (0.25, 0.757, 0.10, '#3a5a8a', '#6a4a30'), (0.345, 0.767, 0.10, '#7a5a3a', '#d9c090'),
            (0.45, 0.773, 0.105, '#4a6a4a', '#8a5a34'), (0.555, 0.769, 0.10, '#8a3a2a', '#c9a070'), (0.655, 0.759, 0.10, '#3a4a7a', '#6a4a30'),
            (0.745, 0.745, 0.095, '#8a7a3a', '#d9c090')]
    front = [(0.205, 0.855, 0.125, '#3a4a7a', '#d9c090'), (0.315, 0.875, 0.13, '#8a5a3a', '#6a4a30'), (0.435, 0.887, 0.135, '#4a6a4a', '#c9a070'),
             (0.555, 0.887, 0.135, '#8a3a2a', '#8a5a34'), (0.67, 0.873, 0.13, '#5a4a7a', '#d9c090'), (0.775, 0.853, 0.125, '#8a7a3a', '#6a4a30')]
    for (x, b, s, c, hc) in back:
        person(cv, x, b, s, robe=c, skin=hc)
    cv.shape(strokes([((x + s * 0.3, b - s * 1.45), (x + s * 0.33, b - s * 0.1)) for (x, b, s, c, hc) in (back[1], back[4], back[6])], 0.006), '#2a2420',
             bevel=0, shadow=0, outline=0)
    for (x, b, s, c, hc) in front:
        person(cv, x, b, s, robe=c, skin=hc)
    K.tent(cv, 0.085, 0.965, 0.17, col='#ece4d0')
    K.tent(cv, 0.915, 0.955, 0.17, col='#ded0b0')
    return fin(cv, 'gold', 'gold')


def hz_magna_carta():
    cv = Canvas(2123)
    K.sky(cv, 'day', horizon=0.42, clouds=0.45)
    K.hills(cv, 0.385, '#4f7f5a', 0.03, seed_scale=4)
    K.land(cv, '#6fa04a', 0.42, haze_col='#cfe6c0', haze=0.3, rough=0.3)
    rv = smooth([(XMIN - 0.06, 0.585), (-0.02, 0.56), (0.22, 0.585), (0.5, 0.555), (0.78, 0.58), (1.02, 0.55), (XMAX + 0.06, 0.575)], 8)
    cv.shape(line(rv, 0.085), vgrad('#c8e4f4', '#3f86c0', 0.50, 0.63), bevel=0.012, depth=-0.8, shadow=0, gloss=0.3, outline=0.35, grad=0)
    for (tx, ts) in ((0.06, 0.15), (0.165, 0.12), (0.855, 0.13), (0.95, 0.16)) + (((-0.2, 0.17), (-0.09, 0.13), (1.07, 0.14), (1.19, 0.17)) if WIDE else ()):
        K.tree(cv, tx, 0.535, ts, leaf='#3f7f3c')
    cv.add('#fff8c0', dots([(randx(cv.rng), 0.66 + 0.33 * cv.rng.random()) for _ in range(int(40 * (XMAX - XMIN)))], 0.005) * 0.6)
    if WIDE:
        # the king's pavilion and the barons' tents with their banners
        for (tx, ty, ts, tc, fc) in ((-0.11, 0.82, 0.24, '#d6291c', '#f1cc5a'), (1.11, 0.80, 0.22, '#2f4f9a', '#f4f0e4'), (1.21, 0.90, 0.2, '#e6dcc0', '#b3261e')):
            K.tent(cv, tx, ty, ts, col=tc)
            cv.shape(rect(tx - 0.004, ty - ts * 1.45, tx + 0.004, ty - ts * 0.95), '#3a2a20', bevel=0, shadow=0, outline=0)
            cv.shape(poly([(tx, ty - ts * 1.45), (tx + ts * 0.36, ty - ts * 1.36), (tx, ty - ts * 1.25)]), fc, bevel=0.005, shadow=0.2, ow=0.005)
    # the charter
    ang, px, py = -3.5, 0.5, 0.40
    R_ = lambda m: rot(m, ang, px, py)
    parch = '#efe3bf'
    sheet = R_(rect(0.265, 0.095, 0.735, 0.70))
    cv.shape(sheet, tex(cv, parch, 0.12, 8), bevel=0.01, shadow=0.5, sh_off=(0.02, 0.03), sh_blur=0.035)
    folds = strokes([((0.265, 0.30), (0.735, 0.30)), ((0.265, 0.50), (0.735, 0.50)), ((0.42, 0.095), (0.42, 0.70)), ((0.58, 0.095), (0.58, 0.70))], 0.006, soft=1.5)
    cv.mul(R_(folds) * sheet, 0.12)
    txt = script(cv, 0.30, 0.13, 0.70, 0.635, 25, w=0.006, draw=False)
    cv.over('#3a2a1c', R_(txt) * sheet * 0.72)
    cv.shape(R_(rect(0.298, 0.128, 0.352, 0.192)), '#2f4f9a', bevel=0.006, shadow=0, outline=0.4, ow=0.005, gloss=0.3)
    cv.shape(R_(rect(0.265, 0.655, 0.735, 0.70)), darken(parch, 0.08), bevel=0.008, shadow=0.25, sh_off=(0.0, -0.008), sh_blur=0.006, ow=0.006, outline=0.3)
    # the great seal hanging on its cords
    cv.shape(union(line(smooth([(0.50, 0.68), (0.492, 0.74), (0.508, 0.80)]), 0.014)), '#2f6a3a', bevel=0.005, shadow=0.3, ow=0.006)
    cv.shape(union(line(smooth([(0.545, 0.676), (0.552, 0.74), (0.53, 0.80)]), 0.014)), '#a8261e', bevel=0.005, shadow=0.3, ow=0.006)
    seal(cv, 0.52, 0.848, 0.098)
    return fin(cv, 'gold', 'gold')


def hz_mont_saint_michel():
    cv = Canvas(2124)
    hz = 0.745
    K.sky(cv, 'dusk', horizon=hz, clouds=0.45, sun=(0.83, 0.62, 0.055, '#ffd9a0'))
    K.sea(cv, '#b98a72', hz, glint='#ffe6c0', waves=0.35)
    n = noise(cv.rng, 3, 3)
    cv.over('#c9a47a', np.clip((n - 0.5) * 3, 0, 1) * band(hz + 0.012, 1.03, 2.0) * 0.55)
    for pts in ([(XMIN - 0.05, 0.86), (0.1, 0.84), (0.3, 0.88), (0.5, 0.93), (0.7, 1.03)], [(0.62, 0.795), (0.8, 0.80), (1.0, 0.835), (XMAX + 0.05, 0.82)]):
        cv.shape(line(smooth(pts, 8), 0.03), '#8494b4', bevel=0.006, depth=-0.8, shadow=0, gloss=0.5, outline=0.2, ow=0.006)
    cv.mul(blur(poly([(0.17, hz), (0.87, hz), (0.56, hz + 0.34), (0.49, hz + 0.34)]), 0.02), 0.33)
    cv.flat(poly([(0.502, hz + 0.008), (0.543, hz + 0.008), (0.80, 1.03), (0.60, 1.03)], soft=2.0), '#e6cfa8', 0.75)
    if WIDE:
        cv.flat(poly(smooth([(XMIN - 0.05, 0.89), (-0.12, 0.885), (-0.02, 0.92), (0.06, 1.03), (XMIN - 0.05, 1.03)]), soft=2.0), '#8f9a5c', 0.85)
        sheep = [(-0.2, 0.94), (-0.15, 0.925), (-0.11, 0.955), (-0.07, 0.935), (-0.17, 0.98), (-0.03, 0.975)]
        cv.shape(ells([(x, y, 0.024, 0.015) for (x, y) in sheep]), '#f4f0e4', bevel=0.008, shadow=0.25, sh_off=(0.004, 0.006), sh_blur=0.005, ow=0.005)
        cv.over('#2a2420', dots([(x + 0.024, y - 0.006) for (x, y) in sheep], 0.007))
        for (bx, by, a) in ((1.05, 0.90, 12), (1.17, 0.86, -9)):
            hull = rot(poly([(bx - 0.07, by - 0.02), (bx + 0.075, by - 0.02), (bx + 0.05, by + 0.02), (bx - 0.05, by + 0.02)]), a, bx, by)
            cv.shape(rot(rect(bx - 0.004, by - 0.13, bx + 0.004, by - 0.02), a, bx, by), '#3a2a20', bevel=0, shadow=0.2, outline=0.3, ow=0.004)
            cv.shape(hull, '#6a4a34', bevel=0.01, shadow=0.35)
    # the rock, wooded on its seaward side
    rock = poly(smooth([(0.14, hz + 0.012), (0.20, 0.665), (0.30, 0.565), (0.38, 0.475), (0.44, 0.415), (0.60, 0.415), (0.68, 0.505), (0.76, 0.60), (0.85, 0.68),
                        (0.90, hz + 0.012)]), soft=1.0)
    cv.shape(rock, '#56644c', bevel=0.03, depth=1.2, shadow=0.3)
    gran, slate, dark = '#dccdae', '#55607a', '#3a3040'
    # the abbey: the Merveille, the church and its spire
    cv.shape(rect(0.385, 0.36, 0.665, 0.48), gran, bevel=0.012, shadow=0.3)
    cv.mul(strokes([((x, 0.365), (x, 0.48)) for x in np.arange(0.41, 0.66, 0.036)], 0.006), 0.25)
    cv.over(dark, boxes([(x, 0.39, x + 0.011, 0.445) for x in np.arange(0.4225, 0.64, 0.036)]) * 0.8)
    cv.shape(rect(0.42, 0.285, 0.625, 0.365), lighten(gran, 0.06), bevel=0.01, shadow=0.25)
    cv.shape(poly([(0.412, 0.29), (0.44, 0.248), (0.605, 0.248), (0.633, 0.29)]), slate, bevel=0.012, shadow=0.2)
    cv.over(dark, boxes([(x, 0.305, x + 0.013, 0.35) for x in (0.445, 0.475, 0.557, 0.587)]) * 0.8)
    cv.shape(polys([[(x - 0.013, 0.252), (x, 0.20), (x + 0.013, 0.252)] for x in (0.43, 0.615)]), slate, bevel=0.006, shadow=0.2, ow=0.006)
    cv.shape(rect(0.497, 0.19, 0.548, 0.29), gran, bevel=0.01, shadow=0.25)
    cv.over(dark, boxes([(0.508, 0.215, 0.519, 0.262), (0.526, 0.215, 0.537, 0.262)]) * 0.8)
    cv.shape(poly([(0.489, 0.196), (0.5225, 0.078), (0.556, 0.196)]), slate, bevel=0.012, shadow=0.25)
    cv.glow(ell(0.5225, 0.072, 0.008), '#ffe08a', 0.02, 0.9)
    cv.shape(ell(0.5225, 0.074, 0.01), '#f1cc5a', bevel=0.004, gloss=0.8, shadow=0)
    # the village climbing the rock
    walls, roofs = [], []
    for (y, xa, xb, st) in ((0.555, 0.365, 0.70, 0.052), (0.625, 0.275, 0.79, 0.056), (0.692, 0.215, 0.85, 0.058)):
        x = xa
        while x < xb - 0.02:
            w = st * (0.8 + 0.3 * cv.rng.random())
            h = 0.04 + 0.02 * cv.rng.random()
            walls.append((x, y - h, x + w * 0.86, y))
            roofs.append([(x - 0.006, y - h + 0.004), (x + w * 0.43, y - h - 0.035), (x + w * 0.86 + 0.006, y - h + 0.004)])
            x += w
    cv.shape(boxes(walls), '#eadcc0', bevel=0.006, shadow=0.25, sh_off=(0.004, 0.008), sh_blur=0.006, ow=0.006)
    cv.shape(polys(roofs), slate, bevel=0.008, shadow=0.2, sh_off=(0.004, 0.006), sh_blur=0.005, ow=0.006)
    # ramparts
    ramp = '#cdbb96'
    cv.shape(rect(0.185, 0.692, 0.87, hz + 0.01), ramp, bevel=0.01, shadow=0.3)
    cv.shape(boxes([(x, 0.677, x + 0.018, 0.697) for x in np.arange(0.19, 0.86, 0.034)]), ramp, bevel=0.004, shadow=0, ow=0.004)
    for tx in (0.235, 0.40, 0.66, 0.815):
        K.tower(cv, tx, hz + 0.01, 0.098, 0.052, lighten(ramp, 0.06), roof='cone', roofcol=slate, windows=0)
    cv.shape(union(rect(0.505, 0.708, 0.54, hz + 0.01), ell(0.5225, 0.708, 0.0175)), '#2a2028', bevel=0.004, depth=-1, shadow=0, gloss=0)
    return fin(cv, 'gold', 'gold')


def hz_qhapaq_nan():
    cv = Canvas(2125)
    K.sky(cv, 'day', horizon=0.66, clouds=0.4)
    K.mountains(cv, 0.68, '#8f9fb6', n=3, height=0.44, snow=True)
    cv.over('#dcebf6', blur(band(0.52, 0.72), 0.03) * 0.45)
    cv.over(vgrad('#6f8a96', '#1a262c', 0.62, 1.0), band(0.66, 1.03, 2.0))
    cv.over('#a8dcec', line(smooth([(0.52, 0.70), (0.50, 0.80), (0.535, 0.90), (0.50, 1.03)]), 0.028, soft=1.5) * 0.9)
    rockc, grass = '#80756a', '#a3a85c'
    lf = poly([(XMIN - 0.06, 1.04), (XMIN - 0.06, 0.385), (0.12, 0.415), (0.30, 0.46), (0.372, 0.505), (0.36, 0.62), (0.395, 0.80), (0.37, 1.04)], soft=1.2)
    rf = poly([(XMAX + 0.06, 1.04), (XMAX + 0.06, 0.43), (0.96, 0.45), (0.82, 0.475), (0.70, 0.50), (0.655, 0.55), (0.675, 0.70), (0.64, 0.86), (0.67, 1.04)], soft=1.2)
    cv.shape(rf, streaked(cv, darken(rockc, 0.1), 0.45), bevel=0.05, depth=1.2, shadow=0.4)
    cv.shape(lf, streaked(cv, rockc, 0.45), bevel=0.05, depth=1.2, shadow=0.4)
    lg = poly([(XMIN - 0.06, 0.385), (0.12, 0.415), (0.30, 0.46), (0.372, 0.505), (0.30, 0.565), (0.18, 0.71), (0.085, 0.87), (0.02, 1.04), (XMIN - 0.06, 1.04)], soft=1.2)
    cv.shape(lg, tex(cv, grass, 0.25, 16), bevel=0.02, shadow=0.2, outline=0.35)
    rg = poly([(XMAX + 0.06, 0.43), (0.96, 0.45), (0.82, 0.475), (0.70, 0.50), (0.655, 0.55), (0.73, 0.575), (0.90, 0.60), (XMAX + 0.06, 0.66)], soft=1.2)
    cv.shape(rg, tex(cv, darken(grass, 0.08), 0.25, 16), bevel=0.02, shadow=0.2, outline=0.35)
    # the paved road with its flights of steps
    el = smooth([(-0.07, 1.04), (0.03, 0.86), (0.125, 0.70), (0.225, 0.57), (0.305, 0.492)], 8)
    er = smooth([(0.085, 1.04), (0.14, 0.88), (0.21, 0.725), (0.285, 0.60), (0.352, 0.507)], 8)
    road = poly(el + er[::-1], soft=1.0)
    cv.shape(road, tex(cv, '#d9d2c4', 0.2, 30), bevel=0.008, shadow=0.3, ow=0.008, grad=0.3)
    cv.mul(strokes(list(zip(el, er))[1:-1], 0.005) * road, 0.36)
    cv.shape(line(er, 0.014), '#9a9084', bevel=0.005, shadow=0.25, ow=0.006)
    cv.shape(line(smooth([(0.69, 0.508), (0.80, 0.505), (0.95, 0.525), (XMAX + 0.06, 0.555)]), 0.022), '#d9d2c4', bevel=0.006, shadow=0.2, ow=0.006)
    if WIDE:
        # a tambo (way house) and terraces on the far side
        cv.shape(rect(1.05, 0.455, 1.19, 0.52), '#c9bca4', bevel=0.008, shadow=0.3)
        cv.shape(poly([(1.035, 0.46), (1.12, 0.405), (1.205, 0.46)]), '#a8904a', bevel=0.012, shadow=0.2)
        cv.over('#2a2018', rect(1.105, 0.48, 1.135, 0.52) * 0.85)
        cv.mul(strokes([((0.9, 0.62 + 0.035 * i), (XMAX + 0.05, 0.66 + 0.04 * i)) for i in range(4)], 0.006), 0.25)
    # the rope bridge
    A, B = (0.34, 0.50), (0.70, 0.512)
    for (ax, ay) in (A, B):
        cv.shape(boxes([(ax - 0.042, ay - 0.08, ax - 0.008, ay + 0.012), (ax + 0.008, ay - 0.08, ax + 0.042, ay + 0.012)]), '#c2b9a8', bevel=0.008, shadow=0.3)
    ts = np.linspace(0, 1, 33)
    deck = [(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t + 0.105 * 4 * t * (1 - t)) for t in ts]
    rail = [(x, y - 0.07 + 0.022 * 4 * t * (1 - t)) for (x, y), t in zip(deck, ts)]
    straw = '#e0bc5c'
    cv.shape(union(line(rail, 0.011), strokes(list(zip(deck, rail))[1:-1:2], 0.005)), darken(straw, 0.18), bevel=0.003, shadow=0.25, sh_off=(0.004, 0.008), sh_blur=0.006,
             ow=0.005, outline=0.5)
    cv.shape(line(deck, 0.027), straw, bevel=0.008, shadow=0.35, ow=0.007)
    cv.mul(strokes([((x, y - 0.013), (x + 0.004, y + 0.013)) for (x, y) in deck[1:-1]], 0.003), 0.25)

    def llama(cx, base, s, d=1, col='#f3ecda'):
        P = lambda u, v: (cx + d * u * s, base - v * s)
        m = union(ell(*P(0, 0.55), 0.30 * s, 0.17 * s), poly([P(0.17, 0.62), P(0.30, 0.56), P(0.37, 1.02), P(0.26, 1.04)]),
                  ell(*P(0.37, 1.06), 0.10 * s, 0.065 * s), poly([P(0.28, 1.10), P(0.29, 1.23), P(0.34, 1.11)]),
                  line([P(-0.2, 0.5), P(-0.22, 0.0)], 0.06 * s), line([P(-0.08, 0.45), P(-0.08, 0.0)], 0.06 * s),
                  line([P(0.12, 0.45), P(0.12, 0.0)], 0.06 * s), line([P(0.22, 0.5), P(0.24, 0.0)], 0.06 * s), ell(*P(-0.3, 0.62), 0.05 * s, 0.07 * s))
        cv.shape(m, col, bevel=0.012, shadow=0.3, sh_off=(0.006, 0.01), sh_blur=0.008, ow=0.007)
        pack = poly([P(-0.17, 0.82), P(0.12, 0.82), P(0.14, 0.60), P(-0.19, 0.60)])
        cv.shape(pack, '#c0392b', bevel=0.008, shadow=0.15, ow=0.006)
        cv.over('#f1cc5a', strokes([(P(-0.18, 0.74), P(0.13, 0.74)), (P(-0.18, 0.67), P(0.13, 0.67))], 0.005) * pack * 0.9)

    llama(0.15, 0.835, 0.19)
    person(cv, 0.245, 0.66, 0.125, robe='#b02a22', skin='#b9825a', hat='#e6c24a')
    if WIDE:
        llama(-0.03, 0.99, 0.2, col='#b08a62')
    return fin(cv, 'gold', 'gold')


def hz_grand_canal():
    cv = Canvas(2126)
    hz = 0.46
    sky2(cv, '#8fa8b8', '#f1ead2', '#ffffff', horizon=hz, clouds=0.4)
    K.hills(cv, 0.435, '#93aaa2', 0.02)
    cv.over('#f1ead2', blur(band(0.40, 0.48), 0.015) * 0.4)
    K.sea(cv, '#5aa596', hz, glint='#ffffff', waves=0.3)
    tile = '#4a525e'

    def house(hx, hy, hw, hh):
        cv.shape(rect(hx - hw / 2, hy - hh, hx + hw / 2, hy), '#f2ede0', bevel=0.008, shadow=0.25)
        cv.over('#3a3430', boxes([(hx - hw * 0.32 + i * hw * 0.27, hy - hh * 0.62, hx - hw * 0.32 + i * hw * 0.27 + hw * 0.1, hy - hh * 0.2) for i in range(3)]) * 0.75)
        croof(cv, hx, hy - hh + 0.012, hw * 1.25, hh * 0.75, tile)

    # banks with their stone quays
    bankc = '#739c52'
    le = [(0.365, hz - 0.005), (0.30, 0.56), (0.16, 0.74), (0.02, 0.90), (-0.10, 1.04)]
    re = [(1 - x, y) for (x, y) in le]
    cv.shape(poly([(XMIN - 0.06, hz - 0.005)] + le + [(XMIN - 0.06, 1.04)], soft=1.0), bankc, bevel=0.014, shadow=0.3)
    cv.shape(poly([(XMAX + 0.06, hz - 0.005)] + re + [(XMAX + 0.06, 1.04)], soft=1.0), bankc, bevel=0.014, shadow=0.3)
    cv.shape(union(line(le, 0.022), line(re, 0.022)), '#d3ccbc', bevel=0.006, shadow=0.25, ow=0.007)
    if WIDE:
        K.pagoda(cv, 1.0, 0.47, 0.12, 4, wallc='#a85a4a', roofc=tile, th=0.05)
        house(-0.13, 0.535, 0.2, 0.09)
        house(1.15, 0.53, 0.19, 0.085)
        house(-0.02, 0.50, 0.11, 0.055)
    house(0.16, 0.51, 0.20, 0.085)
    house(0.85, 0.515, 0.19, 0.08)
    # the high-arched bridge
    bx0, bx1, crown, foot = 0.20, 0.80, 0.27, 0.535
    tp = [(bx0 + (bx1 - bx0) * t, foot - (foot - crown) * math.sin(math.pi * t) ** 0.85) for t in np.linspace(0, 1, 41)]
    bm = sub(poly(tp + [(bx1, 0.578), (bx0, 0.578)]), union(ell(0.5, 0.56, 0.17, 0.205), rect(0.33, 0.56, 0.67, 0.60)))
    cv.mul(blur(shift(bm, 0, 0.07), 0.02) * (1 - bm) * band(0.56, 1.0), 0.25)
    cv.shape(bm, tex(cv, '#d8d1c2', 0.14, 14), bevel=0.016, shadow=0.35, gloss=0.2)
    cv.shape(arc(0.5, 0.56, 0.182, 0.217, 180, 360, 0.022), '#ece6d9', bevel=0.006, shadow=0.15, ow=0.006)
    cv.mul(strokes([((0.5 + 0.17 * math.cos(a), 0.56 + 0.205 * math.sin(a)), (0.5 + 0.195 * math.cos(a), 0.56 + 0.23 * math.sin(a)))
                    for a in np.linspace(math.pi, 2 * math.pi, 19)], 0.004), 0.3)
    cv.mul(strokes([((x, y + 0.012), (x, y + 0.034)) for (x, y) in tp[2:-2:2]], 0.003) * bm, 0.2)
    cv.shape(line([(x, y - 0.004) for (x, y) in tp], 0.016), '#ece6d9', bevel=0.005, shadow=0.2, ow=0.006)
    person(cv, 0.465, 0.272, 0.065, robe='#3a5a8a', hat='#d9b25a', shadow=0.1)
    person(cv, 0.545, 0.276, 0.06, robe='#8a3a2a', shadow=0.1)

    def barge(bx, by, s, man=False):
        hull = poly([(bx - s * 0.52, by - s * 0.10), (bx - s * 0.46, by - s * 0.02), (bx + s * 0.44, by - s * 0.02), (bx + s * 0.54, by - s * 0.12), (bx + s * 0.50, by + s * 0.02),
                     (bx + s * 0.40, by + s * 0.12), (bx - s * 0.40, by + s * 0.12), (bx - s * 0.50, by + s * 0.03)])
        cv.mul(blur(ell(bx, by + s * 0.15, s * 0.5, s * 0.04), 0.012), 0.35)
        if man:
            cv.shape(line([(bx - s * 0.37, by - s * 0.2), (bx - s * 0.56, by + s * 0.26)], 0.009), '#6a4a34', bevel=0.003, shadow=0.2, ow=0.005)
            person(cv, bx - s * 0.42, by - s * 0.01, s * 0.26, robe='#3a5a8a', hat='#d9b25a', shadow=0.1)
        sacks = [(bx - s * 0.10 + i * s * 0.105 + j * s * 0.05, by - s * 0.055 - j * s * 0.07, s * 0.062, s * 0.045) for j in range(3) for i in range(5 - j)]
        cv.shape(ells(sacks), '#e0c890', bevel=0.008, shadow=0.2, sh_off=(0.003, 0.005), sh_blur=0.004, ow=0.005)
        cv.shape(ell(bx - s * 0.26, by - s * 0.02, s * 0.11, s * 0.15) * band(-1, by - s * 0.012), '#b89a5c', bevel=0.014, shadow=0.25, ow=0.007)
        cv.shape(hull, '#5a3d28', bevel=0.014, shadow=0.3, gloss=0.3)
        cv.over('#b8946a', strokes([((bx - s * 0.47, by + s * 0.005), (bx + s * 0.47, by + s * 0.005))], 0.007) * hull * 0.8)

    barge(0.5, 0.605, 0.2)
    barge(0.475, 0.845, 0.5, man=True)
    willow(cv, 0.105, 0.84, 0.44)
    willow(cv, 0.91, 0.81, 0.40)
    if WIDE:
        willow(cv, -0.16, 0.93, 0.44)
        willow(cv, 1.17, 0.91, 0.42)
    return fin(cv, 'gold', 'gold')


# ---- MORE SCENES ----

ORDER = ['hz_euclids_elements', 'hz_spartan_scytale', 'hz_helepolis', 'hz_examination_hall', 'hz_royal_road', 'hz_pantheon', 'hz_sigiriya',
         'hz_tower_of_the_winds', 'hz_dujiangyan', 'hz_derinkuyu', 'hz_baths_of_caracalla', 'hz_geometers_court', 'hz_cipher_office',
         'hz_ballista_range', 'hz_merit_roll_office', 'hz_domesday_book', 'hz_windmills_of_nashtifan', 'hz_book_of_optics',
         'hz_lazzaretto_vecchio', 'hz_tabula_rogeriana', 'hz_damascus_forges', 'hz_althing', 'hz_magna_carta', 'hz_mont_saint_michel',
         'hz_qhapaq_nan', 'hz_grand_canal']
ICONS = {k: globals()[k] for k in ORDER if k in globals()}

if __name__ == '__main__':
    from sheet import run
    run('icons_h2', 'h2', procs=6)
