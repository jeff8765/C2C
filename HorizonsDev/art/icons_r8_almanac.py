"""Horizons round 8 "Crescendo" - painter "almanac": batches JA (projects) and XA (the Almanac buildings).

JA  14 projects of all ages      icon + splash from ONE scene function, fin(cv, 'gold', 'gold')
XA  30 ordinary buildings        icon, fin(cv, 'bronze') before the Industrial era, fin(cv, 'steel') from it on
    10 World Wonders             icon + splash from ONE scene function, fin(cv, 'gold', 'gold')

The icon and the splash of one id tell the same subject twice: the icon as one bold object or building, the splash
as the historical scene of the author's brief. No letters or digits anywhere: writing is drawn as strokes, wedges,
ticks and dots.

Render (from HZ\\art, at most two worker processes):
    python icons_r8_almanac.py [ids]                      -> out\\r8_almanac_icon_<n>.png   (15 per sheet)
    PAINT_MODE=splash python icons_r8_almanac.py [ids]    -> out\\r8_almanac_splash_<n>.png (9 per sheet)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, rmask, hmask, vmask, rim, bez, head, fig, sitter, sky2, ribbon, sag
from icons_r7_tj import man, writing, writing_quad, wedges, engrave, bricks, tex, glint, rr, tiny, seated_upper, spline_poly
from icons_r6_outbound import starfield, milkyway, sunstar, orb, bowl, big_dish, kneel, rotf
import kit_people as KP
import kit_scenery as KS

ICON = (MODE == 'icon')
ICONS = {}
SPLASH = []


def reg(splash=False):
    def deco(f):
        ICONS[f.__name__] = f
        if splash:
            SPLASH.append(f.__name__)
        return f
    return deco


# ============================================================== helpers
SK = {'pale': '#efcfb4', 'light': '#e2b48e', 'olive': '#c99a6c', 'tan': '#b07a50', 'brown': '#8c5a38', 'dark': '#5e3a24'}


def mw(icon, other):
    """Mode-dependent value: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def P(cv, x, base, s, d, cloth, sk='olive', **kw):
    """Standing person (icons_r7_tj.man) with a named skin tone; returns man()'s dict (head, hand, hand2, body).
    man() draws no legs under a robe whose hem is above the ground (robe > 0): they are drawn here first."""
    rb = kw.get('robe')
    if rb is not None and rb > 0.02:
        tw = s * 0.12 * kw.get('wide', 1.0)
        st = kw.get('stride', 0.0)
        fx = [x - tw * 0.45 - st * s, x + tw * 0.45 + st * s]
        top = base - s * rb - s * 0.03
        bv = max(0.004, s * 0.03)
        cv.shape(lines([[(x - tw * 0.42, top), (fx[0], base - s * 0.03)], [(x + tw * 0.42, top), (fx[1], base - s * 0.03)]], s * 0.08),
                 kw.get('legc', '#3a3028'), bevel=bv, gloss=0.15, shadow=0.18, outline=kw.get('ol', 0.5), ow=0.006)
        cv.shape(ells([(f + d * s * 0.025, base - s * 0.022, s * 0.055, s * 0.026) for f in fx]), kw.get('shoe', '#22180f'),
                 bevel=bv * 0.6, gloss=0.3, shadow=0, outline=kw.get('ol', 0.5), ow=0.005)
    return man(cv, x, base, s, d, cloth, SK.get(sk, sk), **kw)


def beard(cv, h, d, col='#2a1c12', length=1.0):
    hx, hy, hr = h
    m = ell(hx + d * hr * 0.18, hy + hr * (0.30 + 0.22 * length), hr * 0.86, hr * (0.55 + 0.32 * length)) * (YN > hy + hr * 0.02)
    cv.shape(m, col, bevel=hr * 0.3, gloss=0.2, shadow=0, outline=0.45, ow=0.004)


def headwear(cv, h, d, kind, col=None):
    """Extra hats for this module: laurel, turban, gauze (Ming official), han (Han scholar), diadem, straw, flatcap,
    shawl, hood (parka hood), headscarf, beret."""
    hx, hy, hr = h
    ol, ow = 0.45, 0.004
    if kind == 'laurel':
        es = []
        for k in range(12):
            a = math.radians(188 + k * 15)
            es.append((hx + hr * 1.02 * math.cos(a), hy - hr * 0.1 + hr * 0.9 * math.sin(a), hr * 0.24, hr * 0.15))
        cv.shape(ells(es), col or '#5c8c34', bevel=hr * 0.08, gloss=0.5, shadow=0, outline=ol, ow=ow)
    elif kind == 'turban':
        m = union(ell(hx - d * hr * 0.05, hy - hr * 0.42, hr * 1.18, hr * 0.8) * band(-1, hy - hr * 0.02),
                  ell(hx - d * hr * 0.08, hy - hr * 0.95, hr * 0.85, hr * 0.5))
        cv.shape(m, col or '#f2eee2', bevel=hr * 0.3, gloss=0.3, shadow=0, outline=ol, ow=ow)
        cv.mul(lines([[(hx - hr * 1.1, hy - hr * (0.25 + 0.28 * k)), (hx + hr * 1.1, hy - hr * (0.5 + 0.28 * k))] for k in range(4)],
                     max(0.002, hr * 0.09)) * m, 0.18)
    elif kind == 'gauze':
        crown = union(rrect(hx - hr * 0.88, hy - hr * 1.4, hx + hr * 0.88, hy - hr * 0.3, hr * 0.45),
                      ell(hx, hy - hr * 0.35, hr * 1.02, hr * 0.32))
        wings = union(rr(hx - hr * 1.75, hy - hr * 0.95, hr * 1.25, hr * 0.34, 10, hr * 0.15),
                      rr(hx + hr * 1.75, hy - hr * 0.95, hr * 1.25, hr * 0.34, -10, hr * 0.15))
        cv.shape(union(crown, wings), col or '#18181c', bevel=hr * 0.15, gloss=0.4, shadow=0, outline=ol, ow=ow)
    elif kind == 'han':
        m = union(ell(hx, hy - hr * 0.55, hr * 0.98, hr * 0.58) * band(-1, hy - hr * 0.28),
                  poly([(hx - d * hr * 0.75, hy - hr * 0.62), (hx + d * hr * 0.05, hy - hr * 1.75), (hx + d * hr * 0.7, hy - hr * 1.55),
                        (hx + d * hr * 0.62, hy - hr * 0.62)]))
        cv.shape(m, col or '#141418', bevel=hr * 0.15, gloss=0.35, shadow=0, outline=ol, ow=ow)
    elif kind == 'diadem':
        b = rect(hx - hr * 1.02, hy - hr * 0.82, hx + hr * 1.02, hy - hr * 0.42)
        cv.shape(b, '#f0c040', bevel=hr * 0.12, gloss=0.6, shadow=0, outline=ol, ow=ow)
        cv.shape(lines([[(hx + sx * hr * 0.92, hy - hr * 0.42), (hx + sx * hr * 0.98, hy + hr * 0.45)] for sx in (-1, 1)], max(0.002, hr * 0.12)),
                 '#f6f0dc', bevel=0, shadow=0, outline=0.35, ow=0.003)
        cv.over('#d8283a', ells([(hx + k * hr * 0.55, hy - hr * 0.62, hr * 0.14, hr * 0.14) for k in (-1, 0, 1)]))
        cv.over('#2a8a5a', ells([(hx + k * hr * 0.55, hy - hr * 0.62, hr * 0.1, hr * 0.1) for k in (-0.5, 0.5)]))
    elif kind == 'straw':
        m = poly([(hx - hr * 2.1, hy - hr * 0.3), (hx, hy - hr * 1.55), (hx + hr * 2.1, hy - hr * 0.3), (hx, hy - hr * 0.5)])
        cv.shape(m, col or '#d8b86a', bevel=hr * 0.25, gloss=0.3, shadow=0.15, outline=ol, ow=ow)
    elif kind == 'flatcap':
        m = union(ell(hx - d * hr * 0.05, hy - hr * 0.55, hr * 1.1, hr * 0.55) * band(-1, hy - hr * 0.3),
                  ell(hx + d * hr * 0.7, hy - hr * 0.38, hr * 0.62, hr * 0.17))
        cv.shape(m, col or '#3a3632', bevel=hr * 0.2, gloss=0.2, shadow=0, outline=ol, ow=ow)
    elif kind in ('shawl', 'headscarf'):
        m = union(ell(hx - d * hr * 0.12, hy - hr * 0.2, hr * 1.22, hr * 1.18) * band(-1, hy + hr * 0.2),
                  poly([(hx - d * hr * 1.2, hy), (hx - d * hr * 1.1, hy + hr * 1.6), (hx - d * hr * 0.1, hy + hr * 1.1)]))
        cv.shape(m, col or '#6a4a5a', bevel=hr * 0.3, gloss=0.15, shadow=0, outline=ol, ow=ow)
        cv.shape(ell(hx + d * hr * 0.28, hy + hr * 0.12, hr * 0.7, hr * 0.8), SK['light'], bevel=hr * 0.35, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    elif kind == 'hood':
        m = ell(hx - d * hr * 0.1, hy - hr * 0.05, hr * 1.35, hr * 1.3)
        cv.shape(m, col or '#c8281e', bevel=hr * 0.4, gloss=0.25, shadow=0, outline=ol, ow=ow)
        cv.shape(ell(hx + d * hr * 0.25, hy + hr * 0.1, hr * 0.78, hr * 0.85), '#f2f0ea', bevel=hr * 0.3, gloss=0.1, shadow=0, outline=0.3, ow=0.003)
        cv.shape(ell(hx + d * hr * 0.35, hy + hr * 0.12, hr * 0.55, hr * 0.62), SK['light'], bevel=hr * 0.3, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    elif kind == 'beret':
        m = ell(hx - d * hr * 0.15, hy - hr * 0.62, hr * 1.12, hr * 0.48)
        cv.shape(m, col or '#2a2a3a', bevel=hr * 0.2, gloss=0.2, shadow=0, outline=ol, ow=ow)


def medal_bg(cv, f0, f1, d0, d1, cx=0.5, cy=0.5, r=0.40, rimc=None):
    """Field + recessed round disc for emblem icons. Returns the disc mask."""
    cv.fill(rgrad(0.5, 0.45, 0.85, f0, f1))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    disc = ell(cx, cy, r)
    cv.mul(blur(shift(disc, 0.012, 0.02), 0.03), 0.5)
    if rimc:
        cv.shape(ell(cx, cy, r + 0.035), agrad(lighten(rimc, 0.35), darken(rimc, 0.35), 55), bevel=0.02, gloss=0.5, shadow=0, outline=0.6, grad=0)
    cv.shape(disc, rgrad(cx - 0.08, cy - 0.1, r * 1.5, d0, d1), bevel=0.02, depth=-0.8, gloss=0, shadow=0, outline=0.5, grad=0)
    return disc


def studio(cv, c0, c1, cx=0.5, cy=0.42):
    K.interior(cv, c1, c0, cx, cy)


def cmap(t, stops):
    """Map an array 0..1 through colour stops [(t, '#rrggbb'), ...]."""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    for i in range(len(stops) - 1):
        a, ca = stops[i][0], C(stops[i][1])
        b, cb = stops[i + 1][0], C(stops[i + 1][1])
        m = (t >= a) & (t <= b)
        u = ((t - a) / max(1e-6, b - a))[..., None]
        out = np.where(m[..., None], ca * (1 - u) + cb * u, out)
    return out.astype(np.float32)


def voronoi(pts):
    best = np.full((H, W), 1e9, np.float32)
    lab = np.zeros((H, W), np.int32)
    for i, (x, y) in enumerate(pts):
        d = (XN - x) ** 2 + (YN - y) ** 2
        m = d < best
        best = np.where(m, d, best)
        lab = np.where(m, i, lab)
    return lab


def cell_edges(lab, w):
    e = np.zeros(lab.shape, np.float32)
    e[:, 1:] = np.maximum(e[:, 1:], (lab[:, 1:] != lab[:, :-1]).astype(np.float32))
    e[1:, :] = np.maximum(e[1:, :], (lab[1:, :] != lab[:-1, :]).astype(np.float32))
    k = max(1, int(round(w * U)))
    e = ndi.maximum_filter(e, size=k)
    return ndi.gaussian_filter(e, 0.6 * U / 384.0)


def jitter_grid(rng, x0, x1, y0, y1, nx, ny, j=0.35, stagger=True):
    pts = []
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for r in range(ny + 1):
        for c in range(nx + 1):
            ox = dx * 0.5 if (stagger and r % 2) else 0.0
            pts.append((x0 + c * dx + ox + (rng.random() - 0.5) * dx * j, y0 + r * dy + (rng.random() - 0.5) * dy * j))
    return pts


def persp_floor(cv, y0, vx, vy, c1, c2, a=5.0, b=5.0, y1=1.02, alpha=1.0, grout=None):
    """Chequered floor in one-point perspective from y0 down (vanishing point (vx, vy))."""
    m = band(y0, y1)
    dy = np.maximum(YN - vy, 1e-3)
    u = (XN - vx) / dy * a
    v = 1.0 / dy * b
    chk = ((np.floor(u) + np.floor(v)) % 2).astype(np.float32)
    chk = ndi.gaussian_filter(chk, 0.8 * U / 384.0)
    col = C(c1) * (1 - chk[..., None]) + C(c2) * chk[..., None]
    shade = np.clip((YN - y0) / max(1e-3, 1.0 - y0), 0, 1)[..., None]
    col = col * (0.75 + 0.35 * shade)
    cv.over(np.clip(col, 0, 1), m * alpha)
    if grout:
        fu, fv = np.abs(u - np.round(u)), np.abs(v - np.round(v))
        g = np.clip(1 - np.minimum(fu / 0.04, fv / (0.04 * b * dy + 0.02)), 0, 1)
        cv.over(grout, ndi.gaussian_filter(g, 0.6) * m * 0.5)
    return m


def lens(p0, p1, w, n=28, skew=0.0):
    """Pointed leaf / lens polygon from p0 to p1, half-width w at the middle."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    left, right = [], []
    for i in range(n + 1):
        t = i / float(n)
        f = math.sin(math.pi * t) ** 0.85 * (1 + skew * (0.5 - t))
        x, y = p0[0] + dx * t, p0[1] + dy * t
        left.append((x + nx * w * f, y + ny * w * f))
        right.append((x - nx * w * f, y - ny * w * f))
    return poly(left + right[::-1])


def warm(cv, x, y, r, col='#ffb050', a=0.4, p=2.0):
    cv.add(col, rmask(x, y, r) ** p * a)


def anchor_m(cx, cy, s, w=None):
    w = w or s * 0.07
    return union(ring(cx, cy - s * 0.42, s * 0.07, s * 0.07, w * 0.8),
                 rect(cx - w / 2, cy - s * 0.36, cx + w / 2, cy + s * 0.36),
                 rect(cx - s * 0.2, cy - s * 0.26, cx + s * 0.2, cy - s * 0.26 + w * 0.9),
                 arc(cx, cy + s * 0.04, s * 0.32, s * 0.32, 25, 155, w),
                 poly([(cx + s * 0.30, cy + s * 0.14), (cx + s * 0.40, cy + s * 0.04), (cx + s * 0.32, cy + s * 0.24)]),
                 poly([(cx - s * 0.30, cy + s * 0.14), (cx - s * 0.40, cy + s * 0.04), (cx - s * 0.32, cy + s * 0.24)]))


def camel_m(cx, base, s, d=1, sit=False):
    f = lambda u: cx + d * u * s
    if sit:
        return union(ell(f(0.0), base - s * 0.2, s * 0.32, s * 0.16), ell(f(-0.02), base - s * 0.34, s * 0.16, s * 0.12),
                     line([(f(0.24), base - s * 0.2), (f(0.36), base - s * 0.28), (f(0.42), base - s * 0.5)], s * 0.08),
                     ell(f(0.47), base - s * 0.52, s * 0.08, s * 0.045))
    return union(ell(f(0.0), base - s * 0.58, s * 0.30, s * 0.13), ell(f(-0.03), base - s * 0.70, s * 0.17, s * 0.13),
                 line([(f(0.22), base - s * 0.58), (f(0.36), base - s * 0.64), (f(0.42), base - s * 0.84)], s * 0.08),
                 ell(f(0.48), base - s * 0.86, s * 0.085, s * 0.045),
                 lines([[(f(u), base - s * 0.5), (f(u + 0.01), base - s * 0.27), (f(u - 0.01), base)] for u in (-0.21, -0.13, 0.13, 0.21)], s * 0.045),
                 line([(f(-0.29), base - s * 0.6), (f(-0.33), base - s * 0.4)], s * 0.025))


def tree_ant_m(cx, base, h, lw, n=6, wfac=0.42):
    """SKA-Low style 'Christmas tree' antenna: a mast with pairs of drooping arms, longest at the bottom."""
    segs = [[(cx, base), (cx, base - h)]]
    for k in range(n):
        y = base - h * (0.22 + 0.74 * k / max(1, n - 1))
        w = h * wfac * (1 - 0.8 * k / max(1, n - 1))
        segs += [[(cx, y), (cx - w, y + w * 0.55)], [(cx, y), (cx + w, y + w * 0.55)]]
    return lines(segs, lw)


def small_dish(cv, cx, base, s, col='#eef2f6', ped='#9aa2ae', ang=-30, lit=1.0, ol=0.5):
    """Distant dish antenna: pedestal and a tilted bowl (ellipse with a dark inner face)."""
    cv.shape(poly([(cx - s * 0.08, base), (cx - s * 0.03, base - s * 0.5), (cx + s * 0.03, base - s * 0.5), (cx + s * 0.08, base)]), ped,
             bevel=0, shadow=0.15, outline=ol, ow=0.003)
    face = rot(ell(cx, base - s * 0.62, s * 0.36, s * 0.16), ang, cx, base - s * 0.62)
    cv.shape(face, mix(darken(col, 0.6), col, lit), bevel=0, shadow=0, outline=ol, ow=0.003)
    cv.over(mix(darken(col, 0.75), darken(col, 0.3), lit), rot(ell(cx + s * 0.03, base - s * 0.6, s * 0.30, s * 0.11), ang, cx, base - s * 0.62) * 0.8)
    cv.shape(line([(cx, base - s * 0.62), (cx - s * 0.12, base - s * 0.9)], max(0.002, s * 0.02)), ped, bevel=0, shadow=0, outline=ol * 0.6, ow=0.002)


def stone_tex(cv, m, amt=0.25, scale=14):
    n = noise(cv.rng, scale, 4)
    cv.img = cv.img * (1 - m[..., None] * amt * (0.5 - n[..., None]) * 2)


def columns_of_chars(cv, keep, x0, x1, y0, y1, ncol, col, w, alpha=0.85, rows=None):
    """Vertical columns of short stroke groups (suggesting Chinese characters, never real ones)."""
    rng = cv.rng
    segs = []
    cw = (x1 - x0) / ncol
    rows = rows or max(3, int((y1 - y0) / (cw * 1.1)))
    rh = (y1 - y0) / rows
    for c in range(ncol):
        cx = x0 + cw * (c + 0.5)
        for r in range(rows):
            cy = y0 + rh * (r + 0.5)
            q = cw * 0.32
            for _ in range(3):
                k = rng.random()
                if k < 0.4:
                    yy = cy + (rng.random() - 0.5) * rh * 0.6
                    segs.append([(cx - q, yy), (cx + q, yy)])
                elif k < 0.75:
                    xx = cx + (rng.random() - 0.5) * cw * 0.4
                    segs.append([(xx, cy - rh * 0.32), (xx, cy + rh * 0.32)])
                else:
                    segs.append([(cx - q * 0.8, cy - rh * 0.25), (cx + q * 0.6, cy + rh * 0.3)])
    m = lines(segs, w, 0.5) * keep
    cv.over(col, m * alpha)
    return m


def scroll_h(cv, x0, x1, y, h, col='#f2e8d2', rodc='#6a3a20', write=None):
    """A horizontal hand-scroll held open: paper strip with rolled ends."""
    cv.shape(rect(x0, y - h / 2, x1, y + h / 2), col, bevel=0.004, shadow=0.25, outline=0.5, ow=0.004)
    for x in (x0, x1):
        cv.shape(rrect(x - h * 0.16, y - h * 0.62, x + h * 0.16, y + h * 0.62, h * 0.12), rodc, bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    if write:
        writing(cv, x0 + h * 0.3, y - h * 0.3, x1 - h * 0.3, y + h * 0.3, 3, write, max(0.0015, h * 0.06), 0.7)


def codex(cv, cx, cy, w, h, ang=0.0, cover='#7a2030', pages='#efe4c8', trim='#e8c050', jewels=True):
    """A closed codex seen at a slight slant: page edges right and below, the cover in front."""
    cv.shape(rr(cx + w * 0.06, cy + h * 0.05, w, h, ang, w * 0.06), pages, bevel=0.004, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rr(cx, cy, w, h, ang, w * 0.06), cover, bevel=max(0.003, w * 0.06), gloss=0.35, shadow=0, outline=0.55, ow=0.004)
    cv.over(trim, sub(rr(cx, cy, w * 0.84, h * 0.86, ang), rr(cx, cy, w * 0.72, h * 0.76, ang)) * 0.9)
    if jewels:
        cv.add('#ff6a6a', ell(cx, cy, w * 0.1) * 0.7)


def palm(cv, x, base, s, col='#1c1a24', trunk=None):
    """Silhouette date palm."""
    tc = trunk or col
    cv.over(tc, line([(x, base), (x + s * 0.05, base - s * 0.5), (x - s * 0.02, base - s * 0.95)], s * 0.05))
    tx, ty = x - s * 0.02, base - s * 0.95
    m = Z()
    for a in (-170, -140, -110, -80, -50, -20, 10):
        r = math.radians(a)
        ex, ey = tx + s * 0.42 * math.cos(r), ty + s * 0.42 * math.sin(r) + s * 0.22
        mx, my = tx + s * 0.25 * math.cos(r), ty + s * 0.25 * math.sin(r) - s * 0.02
        m = union(m, ribbon(bez((tx, ty), (mx, my), (ex, ey), 10), s * 0.07, s * 0.01))
    cv.over(col, m)


# ============================================================== JA - projects (icon + splash, gold)
@reg(True)
def hz_proj_astronomical_diaries():
    cv = Canvas(8101)
    if ICON:
        disc = medal_bg(cv, '#4a2c18', '#1c0e06', '#26386e', '#080c2a', cy=0.5, r=0.41, rimc='#a8743a')
        starfield(cv, 40, 0.8, mask=disc, big=0)
        moon = sub(ell(0.69, 0.29, 0.105), ell(0.735, 0.262, 0.095))
        cv.glow(moon, '#fff0c0', 0.04, 0.55)
        cv.shape(moon, '#fbf2d2', bevel=0.012, gloss=0.4, shadow=0, outline=0.35)
        cv.glow(ell(0.43, 0.25, 0.02), '#fff6d8', 0.04, 0.9)
        cv.add('#fffbe8', star(0.43, 0.25, 0.06, 4, 0.2, rot=0.0))
        tab = rrect(0.25, 0.46, 0.75, 0.85, 0.07)
        cv.shape(tab, vgrad('#dc9462', '#9a5a34', 0.46, 0.85), bevel=0.05, depth=1.2, gloss=0.3, shadow=0.6, outline=0.7, grad=0)
        face = rrect(0.29, 0.50, 0.71, 0.81, 0.04)
        wm = wedges(cv, face, 0.30, 0.70, 0.55, 0.77, 0.072, 0.03, '#5a2e16', 0.9)
        engrave(cv, wm, 0.45)
        return fin(cv, 'gold', 'gold')
    # Babylon, about 400 BC: a mud-brick roof at night
    sky2(cv, '#060920', '#2e2c60', horizon=0.62, cl='#4a4a80', clouds=0.12)
    starfield(cv, 150, 0.85, big=5)
    sunstar(cv, 0.80, 0.20, 0.0045, col='#fffaf0', glow='#ffe6b0', spikes=4, slen=0.05, sw=0.0018, halo=5, rot0=45)
    cv.glow(ell(1.02, 0.47, 0.06), '#fff0c8', 0.10, 0.5)
    orb(cv, 1.02, 0.47, 0.055, '#f2ead2', light=(0.9, -0.2, 0.35), amb=0.08)
    cv.over(vgrad('#221c38', '#151026', 0.60, 0.74), band(0.605, 0.80))
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 48)
    rv = ribbon([(x, 0.668 + 0.008 * math.sin(x * 5.0)) for x in xs], 0.018, 0.018)
    cv.over('#46548c', rv)
    cv.add('#d8dcff', rv * np.clip((noise(cv.rng, 30, 2) - 0.5) * 4, 0, 1) * 0.5)
    cv.add('#fff0c8', rv * np.clip(1 - np.abs(XN - 1.02) / 0.05, 0, 1) * 0.8)
    # the city on the horizon and the stepped temple tower
    rs = []
    x = XMIN
    while x < XMAX:
        w = 0.03 + 0.05 * cv.rng.random()
        rs.append((x, 0.607 - 0.008 - 0.02 * cv.rng.random(), x + w, 0.64))
        x += w + 0.01 * cv.rng.random()
    cv.over('#1a1530', rects(rs))
    zx, zb = 0.08, 0.612
    for i, (w, h) in enumerate(((0.36, 0.045), (0.27, 0.04), (0.19, 0.035), (0.12, 0.03), (0.06, 0.03))):
        y1 = zb - sum(hh for _, hh in ((0.36, 0.045), (0.27, 0.04), (0.19, 0.035), (0.12, 0.03), (0.06, 0.03))[:i])
        cv.over('#302a52', rect(zx - w / 2, y1 - h, zx + w / 2, y1))
        cv.over('#5a5490', rect(zx + w / 2 - 0.01, y1 - h, zx + w / 2, y1) * 0.85)
        cv.over('#4a447a', rect(zx - w / 2, y1 - h, zx + w / 2, y1 - h + 0.004) * 0.8)
    cv.over('#302a52', poly([(zx - 0.02, zb - 0.18), (zx - 0.15, zb - 0.02), (zx - 0.12, zb - 0.02)]))
    for (px, ps) in ((-0.18, 0.12), (0.34, 0.09), (0.56, 0.11), (1.16, 0.13)):
        palm(cv, px, 0.62, ps, '#16122a')
    # the roof and its stepped parapet
    cv.over(vgrad('#3a2c24', '#5a4232', 0.74, 1.0), band(0.745, 1.02))
    cren = rects([(x0, 0.682, x0 + 0.045, 0.705) for x0 in np.arange(XMIN - 0.02, XMAX, 0.09)])
    par = union(band(0.70, 0.752), cren)
    cv.shape(par, vgrad('#4e3c32', '#3a2c24', 0.68, 0.75), bevel=0.006, shadow=0.3, outline=0.5)
    bricks(cv, band(0.705, 0.752), XMIN, XMAX, 0.705, 0.752, 0.05, 0.016, '#241a14', 0.5, 0.002)
    # reed mat with stacked tablets
    mat = poly([(-0.02, 0.975), (0.03, 0.935), (0.24, 0.935), (0.22, 0.975)])
    cv.shape(mat, '#b89a58', bevel=0.004, shadow=0.3, outline=0.5)
    cv.mul(lines([[(0.0 + 0.02 * k, 0.975), (0.05 + 0.02 * k, 0.935)] for k in range(11)], 0.002) * mat, 0.3)
    for (tx, ty) in ((0.06, 0.93), (0.065, 0.905), (0.06, 0.88), (0.16, 0.93), (0.165, 0.905)):
        cv.shape(rrect(tx - 0.035, ty - 0.022, tx + 0.035, ty + 0.002, 0.008), '#b8784a', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55)
        wedges(cv, rect(tx - 0.03, ty - 0.02, tx + 0.03, ty - 0.004), tx - 0.03, tx + 0.03, ty - 0.017, ty - 0.006, 0.008, 0.004, '#5a2e16', 0.6)
    if WIDE:
        cv.shape(union(ell(1.15, 0.92, 0.045, 0.06), rect(1.13, 0.85, 1.17, 0.875)), '#8a5a3a', bevel=0.012, gloss=0.25, shadow=0.35, outline=0.55)
        cv.shape(ell(-0.16, 0.95, 0.06, 0.025), '#6a4a2a', bevel=0.006, shadow=0.3, outline=0.5)
    # the scribe who writes, by the lamp
    hand, m, hh = sitter(cv, 0.30, 0.955, 0.40, '#3e4a6e', skin=SK['tan'], d=1, arm='knee', hat='hair', hatc='#1a1410')
    beard(cv, hh, 1, '#1e1610', 1.0)
    cv.shape(line([(0.335, 0.71), (0.40, 0.755), (0.455, 0.775)], 0.026), '#3e4a6e', bevel=0.006, shadow=0.2, outline=0.5)
    cv.shape(rr(0.43, 0.815, 0.075, 0.05, 12, 0.012), '#c88a5a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(line([(0.47, 0.75), (0.44, 0.805)], 0.006), '#d8c080', bevel=0, shadow=0, outline=0.4)
    cv.shape(ell(0.458, 0.775, 0.014), SK['tan'], bevel=0.005, shadow=0, outline=0.45)
    # the oil lamp
    lx, ly = 0.53, 0.95
    cv.shape(union(ell(lx, ly, 0.035, 0.014), poly([(lx + 0.02, ly - 0.008), (lx + 0.058, ly - 0.013), (lx + 0.05, ly + 0.003)])), '#8a5432',
             bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
    K.flame(cv, lx + 0.052, ly - 0.012, 0.045)
    # the scribe who watches the Moon and the planet
    w = P(cv, 0.72, 0.955, 0.47, 1, '#6e3026', 'tan', hat='skull', hatc='#3a2a3a', hand=(0.88, 0.53), robe=0.0, sash='#c8a050', hairc='#1a1410')
    beard(cv, w['head'], 1, '#1e1610', 1.25)
    cv.over('#d8b060', lines([[(0.72 + k * 0.0075, 0.935), (0.72 + k * 0.0075, 0.957)] for k in range(-9, 10)], 0.0025))
    rim(cv, w['body'], '#b8c4ff', 1, -0.3, 0.45, 0.004)
    warm(cv, 0.58, 0.88, 0.46, '#ffa848', 0.42)
    return fin(cv, 'gold', 'gold')


def wax_tablet(cv, cx, cy, w, h, ang=0.0):
    cv.shape(rr(cx, cy, w, h, ang, w * 0.06), '#9a6a3a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55, ow=0.004)
    cv.over('#2a1e16', rr(cx, cy, w * 0.82, h * 0.78, ang))


@reg(True)
def hz_proj_julian_calendar():
    cv = Canvas(8102)
    if ICON:
        cv.fill(rgrad(0.5, 0.60, 0.85, '#b8382a', '#3a0a08'))
        K.rays(cv, 0.5, 0.84, col='#ffd870', n=18, strength=0.4, length=0.95)
        cv.add('#ffc040', rmask(0.5, 0.84, 0.62) ** 2 * 0.75)
        cv.shape(ell(0.5, 0.84, 0.36) * band(-1, 0.84), rgrad(0.5, 0.84, 0.36, '#fff6c0', '#f0a020'), bevel=0.01, gloss=0.3, shadow=0, outline=0.25, grad=0)
        cv.over(vgrad('#6a1c12', '#2a0806', 0.84, 1.0), band(0.84, 1.02))
        cv.shape(rect(0.37, 0.76, 0.63, 0.87), '#d8cebc', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.65)
        cx, cy, r = 0.5, 0.47, 0.265
        disc = ell(cx, cy, r)
        cv.shape(disc, rgrad(0.42, 0.38, 0.42, '#fdfbf4', '#bdb4a0'), bevel=0.045, depth=1.2, gloss=0.4, shadow=0.55, outline=0.7, grad=0)
        segs = [((cx + 0.06 * math.cos(a), cy + 0.06 * math.sin(a)), (cx + 0.23 * math.cos(a), cy + 0.23 * math.sin(a))) for a in [2 * math.pi * k / 12 for k in range(12)]]
        gm = union(lines(segs, 0.013), ring(cx, cy, 0.23, 0.23, 0.012), ring(cx, cy, 0.06, 0.06, 0.012))
        cv.mul(gm * disc, 0.45)
        engrave(cv, gm * disc, 0.6)
        cv.shape(poly([(cx - 0.012, cy), (cx + 0.012, cy), (cx + 0.004, cy - 0.17), (cx - 0.004, cy - 0.17)]), '#b08a3a', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.55)
        lv = []
        for sgn in (-1, 1):
            for k in range(9):
                a = math.radians(270 + sgn * (28 + k * 15))
                for off in (-0.02, 0.02):
                    R_ = r + 0.04 + off
                    px, py = cx + R_ * math.cos(a), cy + R_ * math.sin(a)
                    tx, ty = -math.sin(a) * sgn, math.cos(a) * sgn
                    lv.append(lens((px - tx * 0.028 - off * math.cos(a), py - ty * 0.028 - off * math.sin(a)), (px + tx * 0.028, py + ty * 0.028), 0.012))
        cv.shape(union(*lv), '#5a9a34', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.6)
        cv.shape(union(ell(cx - 0.03, cy - r - 0.035, 0.022, 0.016), ell(cx + 0.03, cy - r - 0.035, 0.022, 0.016)), '#c8282a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55)
        return fin(cv, 'gold', 'gold')
    # Rome, 46 BC: a colonnaded hall at sunset
    cv.fill(vgrad('#d8b47a', '#b88a52'))
    view = rect(0.60, 0.08, XMAX + 0.1, 0.80)
    cv.over(vgrad('#4a4a90', '#ffb070', 0.08, 0.62), view)
    cv.add('#ffd890', rmask(1.03, 0.56, 0.45) ** 2 * view * 0.7)
    cv.over('#fff6d0', ell(1.03, 0.56, 0.045, soft=1.5) * view)
    # roofs and temples of the Forum against the sun
    rf = Z()
    for (x0, x1, y0) in ((0.58, 0.78, 0.60), (0.74, 0.92, 0.57), (1.10, 1.30, 0.59), (0.90, 1.02, 0.63), (1.20, 1.32, 0.56)):
        rf = union(rf, poly([(x0, 0.66), (x0 + 0.01, y0 + 0.02), ((x0 + x1) / 2, y0 - 0.025), (x1 - 0.01, y0 + 0.02), (x1, 0.66)]))
    tmpl = union(poly([(0.80, 0.53), (0.88, 0.495), (0.96, 0.53)]), rect(0.805, 0.53, 0.955, 0.545), rect(0.80, 0.60, 0.96, 0.62),
                 rects([(0.81 + k * 0.022, 0.545, 0.82 + k * 0.022, 0.60) for k in range(7)]))
    cv.over('#8a4430', union(rf, band(0.64, 0.80) * view))
    cv.over('#b86a48', tmpl * 0.95)
    cv.add('#ffb070', np.clip(rf - shift(rf, -0.004, 0.003), 0, 1) * 0.6)
    cv.over('#a8462e', rects([(x0, 0.655, x0 + 0.06, 0.70) for x0 in np.arange(0.6, XMAX, 0.075)]) * view * 0.8)
    # the plastered wall with the painted chart of twelve columns
    wall = rect(XMIN - 0.1, 0.08, 0.60, 0.80)
    cv.over(vgrad('#e6d4ae', '#c8ac7c', 0.08, 0.80), wall)
    cx0, cx1, cy0, cy1 = -0.20, 0.44, 0.13, 0.58
    cv.shape(rect(cx0 - 0.015, cy0 - 0.015, cx1 + 0.015, cy1 + 0.015), '#9a2a20', bevel=0.006, shadow=0.35, outline=0.5)
    cv.over('#f2e6c6', rect(cx0, cy0, cx1, cy1))
    cw = (cx1 - cx0) / 12
    seps = lines([[(cx0 + cw * k, cy0), (cx0 + cw * k, cy1)] for k in range(1, 12)], 0.0035)
    cv.over('#a83224', seps * 0.9)
    cv.over('#a83224', rect(cx0, cy0, cx1, cy0 + 0.03) * 0.85)
    ticks, reds = [], []
    for c in range(12):
        n = 29 + (c * 7) % 3
        for r in range(n):
            y = cy0 + 0.042 + (cy1 - cy0 - 0.05) * r / 31.0
            x = cx0 + cw * 0.22
            (reds if r % 8 == 0 else ticks).append([(x, y), (x + cw * (0.35 + 0.25 * ((r * 3 + c) % 4) / 3.0), y)])
    cv.over('#2a2018', lines(ticks, 0.0022) * 0.75)
    cv.over('#b83a2a', lines(reds, 0.0026) * 0.9)
    # colonnade and coffered ceiling
    for x in (0.60, 0.84, 1.08, 1.32):
        cv.shape(rect(x - 0.032, 0.12, x + 0.032, 0.79), hgrad('#fbf6ea', '#c8bea6', x - 0.032, x + 0.032), bevel=0.012, shadow=0.35, outline=0.5)
        cv.mul(rects([(x - 0.024 + k * 0.012, 0.15, x - 0.021 + k * 0.012, 0.76) for k in range(5)]), 0.12)
        cv.shape(rect(x - 0.05, 0.10, x + 0.05, 0.13), '#efe6d2', bevel=0.006, shadow=0.2, outline=0.5)
        cv.shape(rect(x - 0.048, 0.78, x + 0.048, 0.805), '#e2d8c2', bevel=0.006, shadow=0.2, outline=0.5)
    ceil = band(-0.02, 0.10)
    cv.over(vgrad('#8a6438', '#c89a5a', 0.0, 0.10), ceil)
    cv.mul(rects([(x0, 0.02, x0 + 0.06, 0.075) for x0 in np.arange(XMIN, XMAX, 0.08)]), 0.3)
    cv.over('#f0e2c0', band(0.085, 0.10))
    persp_floor(cv, 0.80, 0.5, 0.42, '#e8dcc4', '#a8584a', a=4.0, b=4.0)
    lit = ('#ffd890', 1, -0.15, 0.6)
    # two scribes copying onto wax tablets
    for (x, cl) in ((-0.15, '#8a7a5a'), (0.06, '#6a5a7a')):
        hand, m, hh = sitter(cv, x, 0.975, 0.40, cl, skin=SK['olive'], d=-1, arm='fwd', hat='hair', hatc='#3a2a1c')
        cv.shape(rect(x - 0.06, 0.93, x + 0.05, 0.975), '#6a4a2a', bevel=0.004, shadow=0.3, outline=0.5)
        wax_tablet(cv, hand[0] - 0.01, hand[1] + 0.005, 0.07, 0.05, -15)
    # the astronomer points at the chart, Caesar listens
    a = P(cv, 0.36, 0.95, 0.50, -1, '#c8b48a', 'olive', hat='hair', hairc='#c8c4bc', hand=(0.22, 0.40), robe=0.06, legc='#8a7a5a', lit=lit)
    beard(cv, a['head'], -1, '#d8d4cc', 1.1)
    c = P(cv, 0.53, 0.965, 0.56, -1, '#f6f2e6', 'light', hat='hair', hairc='#5a4430', robe=0.0, sash='#7a2a5a', lit=lit)
    headwear(cv, c['head'], -1, 'laurel')
    cv.over('#7a2a5a', line([(0.53 - 0.09, 0.95), (0.53 + 0.09, 0.95)], 0.012) * c['body'])
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_proj_xiping_stone_classics():
    cv = Canvas(8103)
    if ICON:
        cv.fill(rgrad(0.5, 0.42, 0.85, '#dceed6', '#6a9a7e'))
        tex(cv, band(-1, 2), 6, 0.1)
        cv.shape(rect(0.28, 0.83, 0.72, 0.92), '#7a7e7c', bevel=0.012, shadow=0.5, outline=0.6)
        body = rect(0.33, 0.27, 0.67, 0.85)
        cv.shape(body, hgrad('#b4b8b6', '#80868a', 0.33, 0.67), bevel=0.02, gloss=0.2, shadow=0.55, outline=0.7, grad=0.1)
        stone_tex(cv, body, 0.25)
        cm = columns_of_chars(cv, rect(0.36, 0.31, 0.64, 0.80), 0.36, 0.64, 0.31, 0.80, 4, '#2c3032', 0.012, 0.85, rows=7)
        engrave(cv, cm, 0.4)
        cv.shape(rect(0.555, 0.73, 0.615, 0.79), '#c8402a', bevel=0.006, shadow=0, outline=0.5)
        roof = poly([(0.24, 0.29), (0.29, 0.26), (0.34, 0.205), (0.66, 0.205), (0.71, 0.26), (0.76, 0.29), (0.70, 0.285), (0.30, 0.285)])
        cv.shape(roof, '#4a4e58', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.65)
        cv.mul(lines([[(0.36 + 0.04 * k, 0.21), (0.355 + 0.042 * k, 0.28)] for k in range(8)], 0.005) * roof, 0.35)
        cv.shape(rrect(0.36, 0.175, 0.64, 0.215, 0.015), '#c8402a', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.6)
        br = line([(0.73, 0.905), (0.84, 0.47)], 0.03)
        cv.shape(br, '#d8b468', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
        cv.mul(lines([[(0.745, 0.84), (0.77, 0.84)], [(0.77, 0.73), (0.80, 0.73)], [(0.80, 0.61), (0.83, 0.61)]], 0.005), 0.4)
        cv.shape(union(ell(0.722, 0.905, 0.024, 0.03), poly([(0.70, 0.91), (0.722, 0.965), (0.744, 0.91)])), '#16161a', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # Luoyang, AD 183: the stone classics before the Imperial Academy
    sky2(cv, '#a8c8dc', '#f6ecd8', horizon=0.40, cl='#ffffff', clouds=0.25)
    cv.over('#d6c6a6', band(0.25, 0.46))
    cv.over('#a83a28', rects([(x, 0.25, x + 0.022, 0.46) for x in np.arange(XMIN - 0.05, XMAX, 0.16)]))
    roof = union(band(0.16, 0.27), Z())
    cv.shape(roof, vgrad('#5a5e68', '#3a3e48', 0.16, 0.27), bevel=0.008, shadow=0.4, outline=0.5)
    cv.mul(lines([[(x, 0.165), (x, 0.265)] for x in np.arange(XMIN, XMAX, 0.018)], 0.003), 0.25)
    cv.shape(band(0.145, 0.168), '#4a4e58', bevel=0.004, shadow=0.2, outline=0.5)
    # the long shelter over the row of stelae
    cv.over(vgrad('#c8bca0', '#b0a488', 0.46, 0.72), band(0.46, 0.73))
    for x in np.arange(-0.22, 1.30, 0.13):
        st = rect(x - 0.042, 0.50, x + 0.042, 0.715)
        cv.shape(st, hgrad('#aeb2b0', '#7c8286', x - 0.042, x + 0.042), bevel=0.006, shadow=0.35, outline=0.5)
        stone_tex(cv, st, 0.2, 30)
        columns_of_chars(cv, rect(x - 0.034, 0.515, x + 0.034, 0.70), x - 0.034, x + 0.034, 0.515, 0.70, 5, '#3a3e40', 0.0028, 0.7, rows=12)
        cv.shape(rect(x - 0.048, 0.708, x + 0.048, 0.725), '#7a7e80', bevel=0.004, shadow=0.2, outline=0.45)
    cv.shape(rects([(x - 0.011, 0.47, x + 0.011, 0.73) for x in np.arange(-0.285, 1.30, 0.26)]), '#a83a28', bevel=0.005, shadow=0.3, outline=0.5)
    sroof = poly([(XMIN - 0.1, 0.49), (XMIN - 0.1, 0.405), (XMAX + 0.1, 0.405), (XMAX + 0.1, 0.49)])
    cv.shape(sroof, vgrad('#62666e', '#40444c', 0.40, 0.49), bevel=0.008, shadow=0.45, outline=0.55)
    cv.mul(lines([[(x, 0.41), (x, 0.485)] for x in np.arange(XMIN, XMAX, 0.016)], 0.0025), 0.25)
    persp_floor(cv, 0.73, 0.5, 0.40, '#d8ccb4', '#c4b89c', a=3.0, b=3.0, grout='#9a8e76')
    # willow by the gate on the right
    gx = 1.17
    cv.shape(rects([(gx - 0.07, 0.40, gx - 0.05, 0.86), (gx + 0.05, 0.40, gx + 0.07, 0.86)]), '#a83a28', bevel=0.006, shadow=0.3, outline=0.5)
    cv.shape(poly([(gx - 0.12, 0.42), (gx - 0.09, 0.37), (gx + 0.09, 0.37), (gx + 0.12, 0.42)]), '#4a4e58', bevel=0.008, shadow=0.3, outline=0.5)
    cv.shape(line([(1.02, 0.86), (1.03, 0.6), (1.0, 0.42)], 0.03), '#5a4630', bevel=0.008, shadow=0.3, outline=0.5)
    strands = []
    for k in range(40):
        x0 = 0.86 + 0.32 * cv.rng.random()
        y0 = 0.30 + 0.12 * cv.rng.random()
        L = 0.18 + 0.3 * cv.rng.random()
        strands.append([(x0, y0), (x0 - 0.01, y0 + L * 0.5), (x0 - 0.02, y0 + L)])
    cv.over('#6a9a3a', ell(1.0, 0.36, 0.17, 0.09, soft=3.0) * 0.9)
    cv.over('#8abc4a', lines(strands, 0.005) * 0.85)
    lit = ('#fff2d0', -1, -0.3, 0.5)
    tiny(cv, 0.12, 0.76, 0.18, '#3a4a6a', SK['light'], 1, robe=True)
    tiny(cv, 0.66, 0.765, 0.18, '#6a4a30', SK['light'], -1, robe=True)
    # calligrapher writing in red on a fresh stone, left
    st = rect(-0.24, 0.48, -0.10, 0.93)
    cv.shape(st, hgrad('#c4c8c6', '#8a9094', -0.24, -0.10), bevel=0.01, shadow=0.45, outline=0.6)
    stone_tex(cv, st, 0.2, 20)
    columns_of_chars(cv, rect(-0.23, 0.51, -0.11, 0.66), -0.23, -0.11, 0.51, 0.66, 4, '#c03020', 0.004, 0.9, rows=5)
    cg = P(cv, -0.01, 0.93, 0.42, -1, '#3a4a6a', 'light', hand=(-0.095, 0.66), robe=0.0, sleeve='#4a5a7a', lit=lit)
    headwear(cv, cg['head'], -1, 'han')
    cv.shape(line([(-0.095, 0.66), (-0.11, 0.655)], 0.006), '#d8b468', bevel=0, shadow=0, outline=0.4)
    # scholars comparing their copies against the stones
    s1 = P(cv, 0.27, 0.92, 0.40, 1, '#6a3a2a', 'light', hand=(0.36, 0.66), hand2=(0.33, 0.68), robe=0.0, lit=lit)
    headwear(cv, s1['head'], 1, 'han')
    cv.shape(rr(0.355, 0.665, 0.07, 0.05, -8, 0.004), '#d8c078', bevel=0.004, shadow=0.3, outline=0.5)
    cv.mul(lines([[(0.33 + 0.008 * k, 0.645), (0.333 + 0.008 * k, 0.69)] for k in range(8)], 0.0018), 0.4)
    s2 = P(cv, 0.47, 0.935, 0.42, -1, '#2a3a5a', 'light', hand=(0.40, 0.56), robe=0.0, lit=lit)
    headwear(cv, s2['head'], -1, 'han')
    beard(cv, s2['head'], -1, '#d8d4cc', 1.2)
    s3 = P(cv, 0.62, 0.93, 0.41, -1, '#5a6a3a', 'light', hand=(0.55, 0.66), hand2=(0.69, 0.67), robe=0.0, lit=lit)
    headwear(cv, s3['head'], -1, 'han')
    scroll_h(cv, 0.555, 0.69, 0.665, 0.05, '#f6efe0', '#7a2a1a', write='#2a2a2a')
    # the carver cutting the last characters of a new stele
    st = rect(0.84, 0.48, 0.98, 0.93)
    cv.shape(st, hgrad('#c4c8c6', '#8a9094', 0.84, 0.98), bevel=0.01, shadow=0.45, outline=0.6)
    stone_tex(cv, st, 0.2, 20)
    cm = columns_of_chars(cv, rect(0.85, 0.51, 0.97, 0.80), 0.85, 0.97, 0.51, 0.80, 4, '#3a3e40', 0.004, 0.85, rows=8)
    engrave(cv, cm, 0.3)
    cr = P(cv, 0.76, 0.935, 0.40, 1, '#8a7a5a', 'tan', hand=(0.845, 0.68), hand2=(0.80, 0.52), robe=0.25, legc='#5a4a3a', hat='cloth', hatc='#5a4a3a', lit=lit)
    cv.shape(line([(0.845, 0.68), (0.865, 0.675)], 0.007), '#8a8e94', bevel=0, shadow=0, outline=0.45)
    cv.shape(union(line([(0.80, 0.52), (0.815, 0.47)], 0.008), rr(0.818, 0.462, 0.04, 0.025, -20, 0.004)), '#7a5a3a', bevel=0.004, shadow=0.2, outline=0.5)
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_proj_corpus_juris_civilis():
    cv = Canvas(8104)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#8a1a26', '#26040a'))
        tex(cv, band(-1, 2), 8, 0.12)
        pages = poly([(0.30, 0.20), (0.80, 0.17), (0.82, 0.86), (0.33, 0.90)])
        cv.shape(pages, '#f0e4c4', bevel=0.01, shadow=0.6, outline=0.7)
        cv.mul(lines([[(0.33 + 0.004 * k, 0.88 - 0.004 * k), (0.80 + 0.003 * k, 0.85 - 0.004 * k)] for k in range(0, 8, 2)], 0.003), 0.2)
        cov = poly([(0.20, 0.17), (0.74, 0.14), (0.76, 0.83), (0.22, 0.86)])
        cv.shape(cov, agrad('#7a3a96', '#3a124a', 60), bevel=0.03, gloss=0.4, shadow=0.4, outline=0.7, grad=0)
        fr = sub(poly([(0.235, 0.20), (0.71, 0.175), (0.725, 0.80), (0.255, 0.825)]), poly([(0.275, 0.24), (0.67, 0.22), (0.685, 0.76), (0.29, 0.78)]))
        cv.shape(fr, '#f0c448', bevel=0.012, gloss=0.7, shadow=0, outline=0.5)
        for (x, y, c) in ((0.255, 0.21, '#d8283a'), (0.705, 0.185, '#2a8a5a'), (0.72, 0.79, '#d8283a'), (0.27, 0.81, '#2a6ad8')):
            cv.shape(ell(x, y, 0.032), '#f0c448', bevel=0.01, gloss=0.6, shadow=0.2, outline=0.5)
            cv.shape(ell(x, y, 0.02), c, bevel=0.01, gloss=0.9, shadow=0, outline=0.4)
        cv.shape(ell(0.48, 0.50, 0.145), rgrad(0.45, 0.46, 0.18, '#ffe890', '#c08a20'), bevel=0.03, gloss=0.7, shadow=0.3, outline=0.6, grad=0)
        sc = union(rect(0.474, 0.42, 0.486, 0.59), line([(0.40, 0.44), (0.56, 0.44)], 0.014), rect(0.44, 0.58, 0.52, 0.598),
                   ell(0.41, 0.52, 0.045, 0.022) * band(0.52, 1), ell(0.55, 0.52, 0.045, 0.022) * band(0.52, 1),
                   lines([[(0.41, 0.44), (0.375, 0.52)], [(0.41, 0.44), (0.445, 0.52)], [(0.55, 0.44), (0.515, 0.52)], [(0.55, 0.44), (0.585, 0.52)]], 0.005))
        cv.shape(sc, '#9a6a14', bevel=0.004, depth=-1.0, gloss=0.2, shadow=0, outline=0.3)
        for y in (0.33, 0.66):
            cv.shape(poly([(0.72, y - 0.035), (0.86, y - 0.04), (0.86, y + 0.035), (0.72, y + 0.035)]), '#e8b838', bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6)
            cv.shape(ell(0.835, y, 0.018), '#fff0b0', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # Constantinople, AD 533: the palace hall where the jurists finished the Digest
    cv.fill(vgrad('#3a2c1e', '#1e150c'))
    for (x0, x1) in ((XMIN - 0.1, 0.20), (0.80, XMAX + 0.1)):
        cv.over(vgrad('#c8c0b0', '#a8a090', 0.04, 0.74), rect(x0, 0.04, x1, 0.74))
        for k in range(int((x1 - x0) / 0.12) + 1):
            px = x0 + 0.015 + k * 0.12
            cv.shape(rect(px, 0.40, px + 0.09, 0.70), '#4a7a6a' if k % 2 else '#7a3048', bevel=0.004, depth=-0.6, shadow=0, outline=0.4)
            stone_tex(cv, rect(px, 0.40, px + 0.09, 0.70), 0.4, 25)
    apse = union(rect(0.20, 0.30, 0.80, 0.74), ell(0.5, 0.30, 0.30, 0.27) * band(-1, 0.30))
    gold = vgrad('#f6d070', '#b07a20', 0.03, 0.74)
    tes = noise(cv.rng, 110, 1)
    cv.over(np.clip(gold * (0.82 + 0.36 * tes[..., None]), 0, 1), apse)
    cv.over('#1a3a7a', ell(0.5, 0.33, 0.13, 0.12))
    starm = Z()
    for k in range(9):
        a = 2 * math.pi * k / 9
        starm = union(starm, star(0.5 + 0.08 * math.cos(a), 0.33 + 0.075 * math.sin(a), 0.012, 8, 0.4))
    cv.over('#f6d070', union(starm, star(0.5, 0.33, 0.03, 8, 0.4)))
    cv.over('#f2eee4', ring(0.5, 0.33, 0.13, 0.12, 0.008))
    cv.over('#1a4a5a', arc(0.5, 0.30, 0.295, 0.265, 180, 360, 0.02))
    cv.add('#ffffff', arc(0.5, 0.30, 0.295, 0.265, 180, 360, 0.004) * 0.6)
    cv.over('#2a6a4a', rect(0.20, 0.52, 0.80, 0.55))
    # columns with gold basket capitals and arches
    for x in (-0.12, 0.14, 0.86, 1.12):
        cv.shape(rect(x - 0.03, 0.14, x + 0.03, 0.76), hgrad('#f2eee4', '#b4b0a4', x - 0.03, x + 0.03), bevel=0.012, shadow=0.4, outline=0.5)
        cv.add('#5a8a7a', lines([[(x - 0.02, 0.2 + 0.1 * k), (x + 0.015, 0.25 + 0.1 * k)] for k in range(6)], 0.003) * 0.25)
        cv.shape(poly([(x - 0.05, 0.10), (x + 0.05, 0.10), (x + 0.035, 0.145), (x - 0.035, 0.145)]), '#e8b840', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
    cv.over('#2a1e14', band(-0.02, 0.07))
    persp_floor(cv, 0.74, 0.5, 0.40, '#e8e0d0', '#8a7a6a', a=3.0, b=3.0)
    cv.shape(ell(0.5, 0.87, 0.16, 0.045), '#7a2a4a', bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    cv.shape(rect(0.30, 0.715, 0.70, 0.76), '#d8d0c0', bevel=0.006, shadow=0.3, outline=0.5)
    # long tables of jurists left and right
    lit = ('#ffe0a0', 0, -1, 0.4)
    for (xs_, d, t0, t1) in (((-0.20, -0.06, 0.08), 1, -0.26, 0.16), ((0.92, 1.06, 1.20), -1, 0.84, 1.27)):
        for i, x in enumerate(xs_):
            seated_upper(cv, x, 0.60, 0.40, d, ('#e8dcc0', '#5a4a7a', '#8a5a3a')[i], SK['olive'], hat='hair', hatc=('#3a2a1c', '#7a7672', '#1a1410')[i])
        cv.shape(rect(t0, 0.775, t1, 0.81), '#5a3a22', bevel=0.006, shadow=0.4, outline=0.55)
        cv.shape(rect(t0, 0.81, t1, 0.90), '#3a2414', bevel=0.004, shadow=0.3, outline=0.5)
        for k in range(7):
            sx = t0 + 0.03 + k * (t1 - t0 - 0.06) / 6
            if k % 2:
                cv.shape(rrect(sx - 0.03, 0.76, sx + 0.03, 0.78, 0.01), '#f0e4c4', bevel=0.004, shadow=0.3, outline=0.5)
            else:
                cv.shape(rect(sx - 0.022, 0.752, sx + 0.022, 0.778), ('#7a2030', '#2a4a6a', '#6a4a20')[k % 3], bevel=0.004, shadow=0.3, outline=0.5)
    # Tribonian presents the finished volume to Justinian
    t = P(cv, 0.40, 0.88, 0.50, 1, '#e8dcc0', 'olive', hat='hair', hairc='#4a3a2a', hand=(0.50, 0.56), hand2=(0.485, 0.585), robe=0.0, sash='#8a5a3a', lit=lit)
    beard(cv, t['head'], 1, '#3a2a1e', 0.9)
    codex(cv, 0.515, 0.55, 0.06, 0.08, ang=10, cover='#8a1a2a')
    j = P(cv, 0.62, 0.77, 0.52, -1, '#5a1e6e', 'olive', hat='hair', hairc='#3a2a1c', hand=(0.545, 0.53), robe=0.0, robec='#f2ecdc', lit=lit)
    cv.shape(rect(0.585, 0.43, 0.625, 0.49), '#f0c040', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(ell(0.655, 0.33, 0.012), '#f0c040', bevel=0.004, gloss=0.7, shadow=0, outline=0.4)
    headwear(cv, j['head'], -1, 'diadem')
    return fin(cv, 'gold', 'gold')


def astrolabe(cv, cx, cy, r, ol=0.6):
    """Brass planispheric astrolabe: throne and ring, limb, dark plate, pierced rete and the rule."""
    cv.shape(ring(cx, cy - r * 1.22, r * 0.13, r * 0.13, r * 0.06), '#d8a840', bevel=r * 0.03, gloss=0.6, shadow=0.3, outline=ol)
    cv.shape(poly([(cx - r * 0.22, cy - r * 0.92), (cx - r * 0.1, cy - r * 1.1), (cx + r * 0.1, cy - r * 1.1), (cx + r * 0.22, cy - r * 0.92)]),
             '#e0b448', bevel=r * 0.04, gloss=0.6, shadow=0.3, outline=ol)
    cv.shape(ell(cx, cy, r), agrad('#ffe6a0', '#9a6a1c', 55), bevel=r * 0.12, gloss=0.7, shadow=0.5, outline=ol, grad=0)
    cv.shape(ell(cx, cy, r * 0.84), '#6a4614', bevel=r * 0.05, depth=-1.0, gloss=0.1, shadow=0, outline=0.4)
    tk = lines([[(cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a)), (cx + r * 0.96 * math.cos(a), cy + r * 0.96 * math.sin(a))]
                for a in [2 * math.pi * k / 36 for k in range(36)]], max(0.002, r * 0.025))
    cv.mul(tk, 0.5)
    cv.add('#c89a40', union(arc(cx, cy + r * 0.25, r * 0.55, r * 0.42, 180, 360, max(0.002, r * 0.02)), arc(cx, cy + r * 0.45, r * 0.4, r * 0.3, 180, 360, max(0.002, r * 0.02))) * ell(cx, cy, r * 0.82) * 0.5)
    rete = union(ring(cx + r * 0.12, cy - r * 0.12, r * 0.5, r * 0.5, r * 0.09), ring(cx, cy, r * 0.82, r * 0.82, r * 0.06),
                 lines([[(cx, cy - r * 0.82), (cx, cy + r * 0.82)], [(cx - r * 0.82, cy), (cx + r * 0.82, cy)]], r * 0.06))
    for (a, L) in ((20, 0.7), (130, 0.75), (200, 0.6), (250, 0.72), (320, 0.66), (75, 0.55)):
        t = math.radians(a)
        p0 = (cx + r * 0.3 * math.cos(t), cy + r * 0.3 * math.sin(t))
        p1 = (cx + r * L * math.cos(t + 0.35), cy + r * L * math.sin(t + 0.35))
        rete = union(rete, ribbon(bez(p0, (cx + r * 0.5 * math.cos(t + 0.05), cy + r * 0.5 * math.sin(t + 0.05)), p1, 8), r * 0.09, r * 0.005))
    cv.shape(rete, '#f0c860', bevel=r * 0.03, gloss=0.6, shadow=0.35, outline=0.5, ow=max(0.003, r * 0.02))
    cv.shape(rot(rrect(cx - r * 0.95, cy - r * 0.05, cx + r * 0.95, cy + r * 0.05, r * 0.03), 28, cx, cy), '#e8bc50', bevel=r * 0.03, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(ell(cx, cy, r * 0.07), '#fff0b0', bevel=r * 0.03, gloss=0.8, shadow=0, outline=0.5)


@reg(True)
def hz_proj_measure_of_the_earth():
    cv = Canvas(8105)
    if ICON:
        cv.fill(vgrad('#3a7ac8', '#cfe6f4', 0.0, 0.64))
        K.land(cv, '#e2b870', 0.64, haze_col='#f4e8d0', haze=0.5, rough=0.4)
        cv.shape(line([(0.15, 0.76), (0.5, 0.775), (0.85, 0.76)], 0.022), '#efe0b8', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
        cv.mul(lines([[(0.17 + 0.04 * k, 0.75), (0.19 + 0.04 * k, 0.775)] for k in range(17)], 0.004) * line([(0.15, 0.76), (0.5, 0.775), (0.85, 0.76)], 0.022), 0.35)
        for x in (0.15, 0.85):
            cv.shape(poly([(x - 0.022, 0.70), (x + 0.022, 0.70), (x + 0.016, 0.84), (x, 0.875), (x - 0.016, 0.84)]), '#8a5a30', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.65)
        astrolabe(cv, 0.5, 0.44, 0.24)
        return fin(cv, 'gold', 'gold')
    # the plain of Sinjar, about AD 830, at noon
    cv.fill(vgrad('#3a7ac8', '#eef2ec', 0.0, 0.52))
    sunstar(cv, 0.06, 0.09, 0.018, col='#ffffff', glow='#fff4d0', spikes=0, halo=6)
    K.land(cv, '#e0b46a', 0.52, haze_col='#f6ecd4', haze=0.7, rough=0.35)
    cv.over('#f6ecd4', np.clip(1 - np.abs(YN - 0.525) / 0.02, 0, 1) * 0.6)
    vx, vy = 0.68, 0.52
    rope = line([(0.46, 1.03), (vx, vy)], 0.006)
    cv.mul(blur(shift(rope, 0.006, 0.004), 0.003), 0.3)
    cv.over('#f2e8cc', rope)
    for z in (1.15, 1.7, 2.6, 4.2, 7.0):
        t = 1 - 1 / z
        px, py = 0.46 + (vx - 0.46) * t, 1.03 + (vy - 1.03) * t
        h = 0.07 / z
        cv.shape(rect(px - h * 0.12, py - h, px + h * 0.12, py + h * 0.1), '#7a4a28', bevel=0, shadow=0.3, outline=0.5)
    # the other party, far away, walking the opposite way
    for (x, s) in ((-0.06, 0.05), (-0.09, 0.05), (-0.12, 0.048)):
        tiny(cv, x, 0.56, s, '#e8e0d0', SK['tan'], -1, robe=True)
    cv.shape(camel_m(-0.18, 0.565, 0.07, -1), '#a87a48', bevel=0, shadow=0.2, outline=0.4)
    cv.over('#c8b080', line([(-0.04, 0.56), (0.30, 0.545)], 0.002) * 0.7)
    # camels with water skins
    cm = camel_m(1.08, 0.86, 0.36, -1)
    cv.shape(cm, '#b88a54', bevel=0.012, gloss=0.2, shadow=0.4, outline=0.55)
    for (x, y) in ((1.03, 0.66), (1.12, 0.665)):
        cv.shape(ell(x, y, 0.028, 0.04), '#6a4426', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(camel_m(0.94, 0.80, 0.24, -1, sit=True), '#a87a48', bevel=0.01, gloss=0.2, shadow=0.35, outline=0.55)
    lit = ('#fff8e0', -1, -1, 0.45)
    # the surveyor sighting the Sun with the astrolabe
    a = P(cv, 0.30, 0.93, 0.50, -1, '#f2eee2', 'tan', hand=(0.17, 0.40), hand2=(0.21, 0.45), robe=0.0, sash='#3a6a9a', lit=lit)
    headwear(cv, a['head'], -1, 'turban')
    beard(cv, a['head'], -1, '#1e1610', 1.0)
    cv.shape(line([(0.17, 0.40), (0.165, 0.33)], 0.004), '#8a6a3a', bevel=0, shadow=0, outline=0.3)
    astrolabe(cv, 0.165, 0.30, 0.03, ol=0.5)
    # the rope man kneeling at a peg, a second further along
    kneel(cv, 0.58, 0.97, 0.36, d=-1, body='#c8a060', legs='#8a6a40', skin=SK['tan'], hair='#1a1410', arm=(70, 60))
    headwear(cv, (0.58 - 0.06 * 0.36, 0.97 - 0.75 * 0.36, 0.085 * 0.36), -1, 'turban', '#e8e0cc')
    tiny(cv, 0.62, 0.68, 0.16, '#5a7aa0', SK['tan'], 1, arm=60, robe=True)
    # the scribe with his notebook
    w = P(cv, 0.80, 0.92, 0.47, -1, '#4a6a9a', 'tan', hand=(0.72, 0.60), hand2=(0.74, 0.62), robe=0.0, sash='#e8dcc0', lit=lit)
    headwear(cv, w['head'], -1, 'turban', '#f6f2e8')
    beard(cv, w['head'], -1, '#5a5652', 1.1)
    X.book(cv, 0.725, 0.60, 0.09, cover='#6a2a1a')
    return fin(cv, 'gold', 'gold')


def patch_pages(cv, pages, x0, x1, y0, y1, nx, ny, ew, greens=0.3, ink='#1a1410', green='#9ac86a'):
    """Fish-scale register: a mosaic of field plots in black ink, some tinted rice-green, clipped to the pages."""
    pts = jitter_grid(cv.rng, x0, x1, y0, y1, nx, ny, 0.75)
    lab = voronoi(pts)
    chosen = cv.rng.choice(len(pts), max(1, int(len(pts) * greens)), replace=False)
    cv.over(green, np.isin(lab, chosen).astype(np.float32) * pages * 0.6)
    cv.over(ink, cell_edges(lab, ew) * pages * 0.9)


@reg(True)
def hz_proj_fish_scale_registers():
    cv = Canvas(8106)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.8, '#7a2a1c', '#2a0c08'))
        tex(cv, band(-1, 2), 8, 0.12)
        cover = poly([(0.06, 0.33), (0.50, 0.37), (0.94, 0.33), (0.96, 0.88), (0.50, 0.91), (0.04, 0.88)])
        cv.shape(cover, '#2a3a6a', bevel=0.012, shadow=0.6, outline=0.7)
        pages = union(poly([(0.10, 0.345), (0.50, 0.385), (0.50, 0.885), (0.08, 0.855)]), poly([(0.50, 0.385), (0.90, 0.345), (0.92, 0.855), (0.50, 0.885)]))
        cv.shape(pages, vgrad('#f8f0dc', '#e2d4b4', 0.35, 0.89), bevel=0.015, depth=0.8, gloss=0.1, shadow=0.2, outline=0.55)
        patch_pages(cv, pages, 0.05, 0.95, 0.32, 0.92, 8, 6, 0.012)
        cv.mul(np.clip(1 - np.abs(XN - 0.5) / 0.05, 0, 1) * pages, 0.35)
        cv.shape(line([(0.58, 0.93), (0.93, 0.70)], 0.028), '#d0a860', bevel=0.008, gloss=0.4, shadow=0.45, outline=0.6)
        cv.shape(union(ell(0.565, 0.94, 0.03, 0.022), poly([(0.55, 0.93), (0.51, 0.965), (0.57, 0.955)])), '#141414', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # Ming China, 1387: measuring the paddies of a river valley
    sky2(cv, '#9ec4d8', '#eef2e6', horizon=0.38, cl='#ffffff', clouds=0.3)
    K.hills(cv, 0.28, '#8aa6b4', 0.05, seed_scale=3)
    K.hills(cv, 0.35, '#6a8e74', 0.04, seed_scale=4)
    pts = []
    R_ = 11
    for j in range(R_):
        t = j / float(R_ - 1)
        y = 0.385 + 0.66 * t ** 1.6
        n = int(34 - 24 * t)
        for k in range(n + 1):
            pts.append((XMIN - 0.1 + (XMAX - XMIN + 0.2) * (k + 0.5 * cv.rng.random()) / n, y + (cv.rng.random() - 0.5) * 0.02 * (0.3 + t)))
    lab = voronoi(pts)
    cols = ['#6aa84a', '#86bc56', '#5a9a46', '#a4c870', '#9ac4c0', '#7ab06a', '#b8d488']
    pal = np.array([C(cols[int(cv.rng.integers(0, len(cols)))]) for _ in pts], np.float32)
    region = band(0.385, 1.02)
    fld = pal[lab] * (0.88 + 0.24 * noise(cv.rng, 20, 2)[..., None])
    cv.over(np.clip(fld, 0, 1), region)
    cv.over('#8a8a52', cell_edges(lab, 0.004) * region * 0.85)
    cv.over('#dce6dc', np.clip(1 - (YN - 0.385) / 0.12, 0, 1) * region * 0.45)
    rvp = bez((0.62, 0.39), (0.95, 0.47), (1.32, 0.60), 30)
    cv.over('#a8d0dc', ribbon(rvp, 0.012, 0.07))
    cv.add('#ffffff', ribbon(rvp, 0.004, 0.02) * 0.4)
    # farmhouses
    for (x, b, s) in ((-0.12, 0.45, 0.10), (0.02, 0.44, 0.08), (0.16, 0.43, 0.07), (1.05, 0.47, 0.09), (1.18, 0.48, 0.10)):
        cv.shape(rect(x - s * 0.6, b - s * 0.45, x + s * 0.6, b), '#f2eee4', bevel=0.004, shadow=0.25, outline=0.5)
        cv.shape(poly([(x - s * 0.8, b - s * 0.4), (x - s * 0.5, b - s * 0.8), (x + s * 0.5, b - s * 0.8), (x + s * 0.8, b - s * 0.4)]), '#4a4e58', bevel=0.004, shadow=0.2, outline=0.5)
        cv.over('#3a2a20', rect(x - s * 0.1, b - s * 0.3, x + s * 0.1, b))
    lit = ('#fff6dc', -1, -0.4, 0.45)
    # two officials stretch the knotted cord, a third works the counting board
    a = P(cv, 0.40, 0.74, 0.30, 1, '#8a2a24', 'light', hand=(0.47, 0.58), robe=0.0, lit=lit)
    headwear(cv, a['head'], 1, 'gauze')
    b = P(cv, 0.68, 0.72, 0.29, -1, '#2a3a6a', 'light', hand=(0.61, 0.57), robe=0.0, lit=lit)
    headwear(cv, b['head'], -1, 'gauze')
    cord = line([(0.47, 0.58), (0.54, 0.585), (0.61, 0.57)], 0.004)
    cv.shape(cord, '#e8dcb8', bevel=0, shadow=0.2, outline=0.4)
    cv.over('#5a4a30', ells([(0.47 + 0.02 * k, 0.58 + 0.002 * math.sin(k), 0.004, 0.004) for k in range(1, 7)]))
    c = P(cv, 0.83, 0.77, 0.32, -1, '#2a5a4a', 'light', hand=(0.77, 0.62), hand2=(0.80, 0.63), robe=0.0, lit=lit)
    headwear(cv, c['head'], -1, 'gauze')
    cv.shape(rr(0.775, 0.625, 0.07, 0.035, 8, 0.004), '#6a3a1e', bevel=0.004, shadow=0.3, outline=0.5)
    cv.over('#f2e6c4', lines([[(0.75 + 0.01 * k, 0.615), (0.752 + 0.01 * k, 0.635)] for k in range(5)], 0.0025))
    for (x, s, cl, d) in ((0.97, 0.30, '#5a6a8a', -1), (1.07, 0.31, '#8a6a4a', -1), (1.17, 0.27, '#6a7a5a', -1)):
        v = P(cv, x, 0.78 + s * 0.1, s, d, cl, 'tan', legc='#3a3430', robe=0.35, lit=lit)
        headwear(cv, v['head'], d, 'straw')
    # the register on a low table in the foreground
    top = poly([(XMIN - 0.05, 0.86), (0.32, 0.84), (0.34, 0.90), (XMIN - 0.05, 0.93)])
    cv.shape(union(top, rect(XMIN - 0.05, 0.90, 0.34, 1.02)), vgrad('#6a2418', '#3a120c', 0.84, 1.0), bevel=0.008, gloss=0.4, shadow=0.5, outline=0.6)
    pages = union(poly([(-0.14, 0.785), (0.03, 0.80), (0.03, 0.885), (-0.17, 0.87)]), poly([(0.03, 0.80), (0.20, 0.78), (0.22, 0.865), (0.03, 0.885)]))
    cv.shape(pages, '#f6eedc', bevel=0.006, gloss=0.1, shadow=0.4, outline=0.55)
    patch_pages(cv, pages, -0.18, 0.23, 0.77, 0.89, 10, 3, 0.0025)
    cv.shape(rect(0.24, 0.80, 0.31, 0.845), '#1e1e22', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.55)
    cv.shape(line([(0.10, 0.905), (0.27, 0.875)], 0.008), '#c8a060', bevel=0.003, shadow=0.3, outline=0.5)
    cv.shape(ell(0.095, 0.906, 0.012, 0.007), '#141414', bevel=0.003, shadow=0, outline=0.4)
    return fin(cv, 'gold', 'gold')


def dashed(pts, on=0.03, off=0.02):
    """Split a polyline into dash segments."""
    out, cur, acc, draw = [], [pts[0]], 0.0, True
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        L = math.hypot(x1 - x0, y1 - y0)
        t = 0.0
        while t < L:
            lim = on if draw else off
            step = min(lim - acc, L - t)
            t += step
            acc += step
            p = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
            if draw:
                cur.append(p)
            if acc >= lim - 1e-9:
                if draw and len(cur) > 1:
                    out.append(cur)
                draw = not draw
                acc = 0.0
                cur = [p]
    if draw and len(cur) > 1:
        out.append(cur)
    return out


@reg(True)
def hz_proj_law_of_the_sea():
    cv = Canvas(8107)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#1a3a6a', '#060e1e'))
        starfield(cv, 20, 0.5, big=0)
        gx, gy, gr = 0.48, 0.47, 0.37
        xc = gx - 0.13 + 0.05 * np.sin((YN - gy) * 9.0)
        land = np.clip((xc - XN) * U / 3.0, 0, 1)
        dist = np.clip((XN - xc) / 0.22, 0, 1)[..., None]
        col = C('#5ab4e8') * (1 - dist) + C('#1a4fa8') * dist
        col = col * (1 - land[..., None]) + C('#e2c47a') * land[..., None]
        col = col * (1 - (land * np.clip((noise(cv.rng, 12, 2) - 0.5) * 4, 0, 1))[..., None] * 0.5) + C('#6a9a3a') * (land * np.clip((noise(cv.rng, 12, 2) - 0.5) * 4, 0, 1))[..., None] * 0.5
        orb(cv, gx, gy, gr, np.clip(col, 0, 1), light=(-0.6, -0.6, 0.6), amb=0.25, atmo='#8fd0ff')
        disc = ell(gx, gy, gr - 0.01)
        for off in (0.07, 0.13, 0.19):
            pts = [(gx - 0.13 + 0.05 * math.sin((y - gy) * 9.0) + off, y) for y in np.linspace(gy - 0.40, gy + 0.40, 40)]
            cv.over('#ffffff', lines(dashed(pts, 0.04, 0.025), 0.013) * disc * 0.9)
        cv.shape(anchor_m(0.75, 0.73, 0.27), agrad('#ffe08a', '#a8701c', 55), bevel=0.012, gloss=0.7, shadow=0.6, outline=0.7)
        return fin(cv, 'gold', 'gold')
    # the open ocean, above and below the waterline
    cv.fill(vgrad('#3a86d8', '#d8ecf8', 0.0, 0.40))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.5 * (YN < 0.38))
    cv.over(vgrad('#3a8ac8', '#2a6aa8', 0.385, 0.44), band(0.385, 0.442))
    cv.add('#ffffff', band(0.385, 0.442) * np.clip((noise(cv.rng, 40, 2) - 0.55) * 4, 0, 1) * 0.5)
    under = band(0.44, 1.02)
    cv.over(vgrad('#1a8a9c', '#020c14', 0.44, 0.90), under)
    rays = Z()
    for k in range(10):
        x = XMIN + (XMAX - XMIN) * cv.rng.random()
        rays = union(rays, poly([(x - 0.02, 0.44), (x + 0.02, 0.44), (x + 0.12, 0.85), (x + 0.06, 0.85)]))
    cv.add('#7ad8e8', blur(rays, 0.02) * under * 0.12)
    # the boundary: dashed on the surface and down through the water column
    cv.over('#ffffff', lines(dashed([(XMIN - 0.05, 0.436), (XMAX + 0.05, 0.392)], 0.04, 0.03), 0.004) * 0.75)
    cv.add('#bfefff', lines(dashed([(0.72, 0.425), (0.72, 0.86)], 0.025, 0.02), 0.003) * 0.4)
    # sea floor with manganese nodules
    cv.over(vgrad('#5a564e', '#2e2a26', 0.86, 1.0), band(0.865, 1.02))
    cv.over('#7a746a', band(0.86, 0.875) * 0.6)
    nod = []
    for k in range(70):
        x = XMIN + (XMAX - XMIN) * cv.rng.random()
        y = 0.875 + 0.12 * cv.rng.random()
        r = 0.006 + 0.016 * cv.rng.random() * (y - 0.85) / 0.15
        nod.append((x, y, r, r * 0.7))
    nm = ells(nod)
    cv.shape(nm, '#141210', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.3)
    # research ship and fishing boat
    hull = poly([(0.00, 0.39), (0.52, 0.39), (0.49, 0.47), (0.04, 0.47)])
    cv.shape(hull, '#f2f4f6', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    cv.over('#c83a2a', hull * band(0.44, 1) * 0.85)
    cv.over('#1a3a6a', hull * band(0.405, 0.418))
    cv.shape(rects([(0.12, 0.31, 0.30, 0.392), (0.15, 0.26, 0.27, 0.315), (0.18, 0.22, 0.24, 0.265)]), '#f6f8fa', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    cv.over('#2a3a4a', rects([(0.135 + 0.025 * k, 0.33, 0.15 + 0.025 * k, 0.345) for k in range(7)] + [(0.16 + 0.02 * k, 0.28, 0.172 + 0.02 * k, 0.293) for k in range(5)]))
    cv.shape(lines([[(0.02, 0.39), (0.06, 0.25), (0.10, 0.39)], [(0.06, 0.25), (-0.02, 0.30)]], 0.009), '#e8742a', bevel=0.003, shadow=0.2, outline=0.5)
    cv.shape(lines([[(0.40, 0.39), (0.40, 0.24)], [(0.40, 0.25), (0.48, 0.30)]], 0.007), '#e8b820', bevel=0.003, shadow=0.2, outline=0.5)
    cv.shape(line([(0.21, 0.22), (0.21, 0.15)], 0.005), '#8a929a', bevel=0, shadow=0, outline=0.4)
    fb = poly([(0.90, 0.405), (1.12, 0.395), (1.10, 0.445), (0.93, 0.448)])
    cv.shape(fb, '#c0302a', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(rect(1.02, 0.36, 1.08, 0.40), '#f2f2f0', bevel=0.004, shadow=0.2, outline=0.5)
    cv.shape(lines([[(0.96, 0.40), (0.96, 0.29)], [(0.96, 0.30), (0.86, 0.36)], [(0.96, 0.30), (1.04, 0.33)]], 0.005), '#5a4a3a', bevel=0, shadow=0, outline=0.4)
    cv.add('#4aa0c0', blur(union(hull, fb) * band(0.44, 1), 0.01) * 0.2)
    # a deep-sea anglerfish and a survey robot over the nodules
    fx, fy = 0.20, 0.68
    fish = union(ell(fx, fy, 0.06, 0.042), poly([(fx + 0.05, fy - 0.01), (fx + 0.11, fy - 0.04), (fx + 0.11, fy + 0.035), (fx + 0.05, fy + 0.01)]))
    cv.shape(fish, '#3a3438', bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    cv.over('#140c10', poly([(fx - 0.062, fy - 0.005), (fx - 0.02, fy + 0.008), (fx - 0.058, fy + 0.028)]))
    cv.over('#e8e0d0', lines([[(fx - 0.055 + 0.01 * k, fy + 0.004), (fx - 0.052 + 0.01 * k, fy + 0.014)] for k in range(4)], 0.0025))
    cv.shape(line([(fx - 0.01, fy - 0.04), (fx - 0.04, fy - 0.08), (fx - 0.07, fy - 0.065)], 0.003), '#5a5058', bevel=0, shadow=0, outline=0.3)
    cv.glow(ell(fx - 0.07, fy - 0.062, 0.008), '#9affe8', 0.03, 1.0)
    cv.add('#e8fff8', ell(fx - 0.07, fy - 0.062, 0.006))
    ax, ay = 0.88, 0.76
    cv.add('#fff6c8', poly([(ax - 0.06, ay + 0.01), (ax - 0.14, ay + 0.12), (ax + 0.02, ay + 0.12), (ax - 0.03, ay + 0.01)]) * 0.18)
    cv.shape(union(rrect(ax - 0.09, ay - 0.022, ax + 0.06, ay + 0.022, 0.022), poly([(ax + 0.05, ay - 0.012), (ax + 0.10, ay - 0.035), (ax + 0.10, ay + 0.035), (ax + 0.05, ay + 0.012)])),
             '#f0c020', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    cv.glow(ell(ax - 0.088, ay + 0.004, 0.008), '#fff6c8', 0.03, 0.9)
    cv.add('#7ad0ff', sparkles_m(cv, 90, XMIN, 0.46, XMAX, 0.86) * 0.35)
    return fin(cv, 'gold', 'gold')


def sparkles_m(cv, n, x0, y0, x1, y1, rmin=0.0015, rmax=0.004):
    es = []
    for _ in range(n):
        r = rmin + (rmax - rmin) * cv.rng.random() ** 2
        es.append((x0 + (x1 - x0) * cv.rng.random(), y0 + (y1 - y0) * cv.rng.random(), r, r))
    return ells(es, soft=1.0)


@reg(True)
def hz_proj_montreal_protocol():
    cv = Canvas(8108)
    if ICON:
        cv.fill(vgrad('#02030a', '#070a1a'))
        starfield(cv, 50, 0.8, big=1)
        cx, cy, r = 0.5, 0.53, 0.31
        cv.glow(ring(cx, cy, r + 0.045, r + 0.045, 0.04), '#4aa8ff', 0.05, 0.9)
        cv.add('#7ac8ff', ring(cx, cy, r + 0.04, r + 0.04, 0.035) * 0.6)
        d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
        n = noise(cv.rng, 7, 3)
        th = np.arctan2(YN - cy, XN - cx)
        rad = 0.16 * (0.85 + 0.35 * n) * (1 + 0.12 * np.sin(th * 3 + 1.0))
        ant = np.clip((rad - d) * U / 3.0, 0, 1)
        ant = np.maximum(ant, poly([(cx - 0.10, cy - 0.06), (cx - 0.20, cy - 0.20), (cx - 0.17, cy - 0.22), (cx - 0.04, cy - 0.10)]))
        rimland = np.clip((n - 0.56) * 6, 0, 1) * np.clip((d - r * 0.66) / 0.05, 0, 1)
        col = vgrad('#2a6ac8', '#1a4a98', cy - r, cy + r)
        col = col * (1 - rimland[..., None]) + C('#6a9a4a') * rimland[..., None]
        col = col * (1 - ant[..., None]) + C('#f6f8fc') * ant[..., None]
        orb(cv, cx, cy, r, np.clip(col, 0, 1), light=(-0.5, -0.55, 0.7), amb=0.3)
        cv.add('#30d0a0', blur(ring(cx, cy, 0.20, 0.20, 0.05), 0.02) * 0.35)
        hole = ell(cx + 0.01, cy, 0.09, 0.085, soft=10)
        cv.over('#5a1ab0', hole * 0.45)
        cv.add('#c090ff', ring(cx + 0.01, cy, 0.09, 0.085, 0.01) * 0.45)
        return fin(cv, 'gold', 'gold')
    # an Antarctic station under the spring sky; the false-colour ozone map arches overhead
    cv.fill(vgrad('#5a86c0', '#f6e6dc', 0.0, 0.66))
    sx, sy = -0.06, 0.58
    cv.add('#fff0d8', rmask(sx, sy, 0.6) ** 2 * 0.7)
    cv.over('#ffffff', ell(sx, sy, 0.03, soft=2.0))
    dd = np.sqrt((XN - 0.5) ** 2 + (YN - 1.45) ** 2)
    bandm = np.clip(1 - np.abs(dd - 1.16) / 0.11, 0, 1) ** 1.3 * (YN < 0.67)
    tcol = cmap(np.abs(XN - 0.5) / 0.85, [(0.0, '#4a10a0'), (0.25, '#3a40d8'), (0.5, '#2a9ae0'), (0.75, '#30c890'), (1.0, '#a8e050')])
    cv.over(tcol, bandm * 0.42)
    K.land(cv, '#e8f0f8', 0.66, haze_col='#f6f2f0', haze=0.5, rough=0.12)
    cv.over('#a8c4e0', lines([[(x, 0.70 + 0.3 * (x % 0.13)), (x + 0.12, 0.71 + 0.3 * (x % 0.13))] for x in np.arange(XMIN, XMAX, 0.11)], 0.003) * 0.4)
    # huts on stilts and the radio mast
    for (x, w, h, c) in ((0.62, 0.16, 0.07, '#d8502a'), (0.84, 0.12, 0.06, '#e8a030'), (1.06, 0.18, 0.08, '#3a7a5a')):
        cv.shape(rects([(x - w / 2 + 0.01, 0.69, x - w / 2 + 0.016, 0.715), (x + w / 2 - 0.016, 0.69, x + w / 2 - 0.01, 0.715)]), '#4a4a50', bevel=0, shadow=0.2, outline=0.4)
        cv.shape(rect(x - w / 2, 0.69 - h, x + w / 2, 0.692), c, bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
        cv.over('#2a3a4a', rects([(x - w / 2 + 0.015 + k * 0.03, 0.66 - h * 0.4, x - w / 2 + 0.03 + k * 0.03, 0.675 - h * 0.4) for k in range(int(w / 0.03) - 1)]))
    cv.shape(lattice_m(0.95, 0.69, 0.42, 0.005), '#5a5e66', bevel=0, shadow=0.15, outline=0.45)
    cv.glow(ell(0.95, 0.27, 0.006), '#ff4a3a', 0.02, 0.8)
    cv.shape(line([(1.20, 0.70), (1.22, 0.45)], 0.005), '#5a5e66', bevel=0, shadow=0.15, outline=0.45)
    # the Dobson instrument and the scientist in the red parka
    bx, bb = 0.16, 0.93
    cv.shape(rects([(bx - 0.08, bb - 0.10, bx - 0.065, bb), (bx + 0.065, bb - 0.10, bx + 0.08, bb)]), '#5a4a3a', bevel=0.003, shadow=0.3, outline=0.5)
    box = rect(bx - 0.10, bb - 0.22, bx + 0.10, bb - 0.10)
    cv.shape(box, vgrad('#c88a4a', '#8a5a2a', bb - 0.22, bb - 0.10), bevel=0.008, gloss=0.4, shadow=0.45, outline=0.6)
    cv.mul(lines([[(bx - 0.10, bb - 0.18 + 0.03 * k), (bx + 0.10, bb - 0.18 + 0.03 * k)] for k in range(3)], 0.002) * box, 0.25)
    cv.shape(rr(bx - 0.04, bb - 0.27, 0.12, 0.04, 22, 0.008), '#3a3a40', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(ell(bx + 0.06, bb - 0.24, 0.022), '#2a2a2e', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    sci = P(cv, 0.36, 0.95, 0.47, -1, '#d02a20', 'light', hand=(0.255, 0.74), hand2=(0.33, 0.70), legc='#2a2a34', lit=('#fff2d8', -1, -0.2, 0.5))
    headwear(cv, sci['head'], -1, 'hood', '#d02a20')
    cv.shape(rr(0.335, 0.705, 0.05, 0.035, -10, 0.004), '#2a4a7a', bevel=0.004, shadow=0.3, outline=0.5)
    return fin(cv, 'gold', 'gold')


def lattice_m(cx, base, h, lw):
    segs = [[(cx - h * 0.04, base), (cx, base - h)], [(cx + h * 0.04, base), (cx, base - h)]]
    for k in range(9):
        y = base - h * k / 9.0
        w = h * 0.04 * (1 - k / 9.0)
        segs.append([(cx - w, y), (cx + w * 0.9, y - h / 9.0)])
    return lines(segs, lw)


@reg(True)
def hz_proj_polio_eradication():
    cv = Canvas(8109)
    if ICON:
        cv.fill(vgrad('#6ab8ec', '#dcf0fc'))
        cv.add('#ffffff', rmask(0.5, 0.45, 0.6) ** 2 * 0.4)
        sk = '#c8885a'
        palm_ = union(ell(0.37, 0.80, 0.14, 0.095), lines([[(0.27, 0.75), (0.20, 0.62)], [(0.32, 0.72), (0.285, 0.57)], [(0.38, 0.71), (0.375, 0.555)],
                                                           [(0.44, 0.73), (0.465, 0.605)]], 0.05), line([(0.48, 0.81), (0.57, 0.735)], 0.055),
                      rect(0.27, 0.84, 0.47, 1.0))
        cv.shape(palm_, sk, bevel=0.03, gloss=0.3, shadow=0.5, outline=0.6)
        cv.mul(union(arc(0.37, 0.80, 0.08, 0.04, 200, 340, 0.006), arc(0.36, 0.84, 0.07, 0.03, 200, 330, 0.005)), 0.2)
        bx, by = 0.70, 0.27
        body = union(rrect(bx - 0.065, by - 0.10, bx + 0.065, by + 0.11, 0.03), poly([(bx - 0.045, by - 0.09), (bx - 0.012, by - 0.16), (bx + 0.012, by - 0.16), (bx + 0.045, by - 0.09)]),
                     rect(bx - 0.011, by - 0.20, bx + 0.011, by - 0.15))
        liq = rect(bx - 0.06, by - 0.2, bx + 0.06, by + 0.0) * body
        cv.shape(rot(body, 143, bx, by), '#f4f8fc', bevel=0.025, gloss=0.7, shadow=0.5, outline=0.65)
        cv.over('#ff5aa8', rot(liq, 143, bx, by) * 0.75)
        cv.shape(rot(rect(bx - 0.066, by + 0.02, bx + 0.066, by + 0.07), 143, bx, by), '#3a8ad8', bevel=0.006, gloss=0.3, shadow=0, outline=0.4)
        for (x, y, r) in ((0.60, 0.46, 0.028), (0.60, 0.585, 0.032)):
            dm = X.drop(x, y, r * 2.6)
            cv.glow(dm, '#ff8ac8', 0.02, 0.6)
            cv.shape(dm, '#ff4aa0', bevel=0.012, gloss=0.9, shadow=0.3, outline=0.55)
        return fin(cv, 'gold', 'gold')
    # a village lane in the morning: two drops for every child
    cv.fill(vgrad('#7ab8e8', '#f6e8d0', 0.0, 0.42))
    vx, vy = 0.52, 0.56
    cv.over(vgrad('#d8b07a', '#b88a58', 0.56, 1.0), band(0.56, 1.02))
    for (x0, x1, top, c) in ((-0.10, 0.18, 0.30, '#d8a868'), (0.18, 0.40, 0.36, '#e2c090'), (0.62, 0.86, 0.34, '#d49a64'), (0.86, 1.10, 0.28, '#e6c898')):
        cv.shape(rect(x0, top, x1, 0.60), c, bevel=0.006, shadow=0.3, outline=0.5)
        cv.shape(rect(x0 - 0.01, top - 0.02, x1 + 0.01, top + 0.005), darken(c, 0.25), bevel=0.004, shadow=0.2, outline=0.5)
        cv.over('#4a3020', rect((x0 + x1) / 2 - 0.025, 0.50, (x0 + x1) / 2 + 0.025, 0.60))
        cv.over('#3a4a5a', rect(x0 + 0.03, 0.40, x0 + 0.07, 0.45))
    cv.mul(blur(ell(0.53, 0.612, 0.13, 0.016), 0.010), 0.35)
    tr = union(KP.tube([(0.512, 0.610), (0.506, 0.52), (0.514, 0.43), (0.512, 0.36)], [0.034, 0.024, 0.020, 0.012]), KP.tube([(0.509, 0.485), (0.480, 0.425), (0.455, 0.375)], [0.016, 0.012, 0.007]),
               KP.tube([(0.512, 0.465), (0.545, 0.41), (0.572, 0.36)], [0.016, 0.012, 0.007]))
    cv.shape(tr, '#6e5036', bevel=0.007, gloss=0.1, shadow=0.3, outline=0.5, ow=0.004)
    KS.crown(cv, [(0.512, 0.330, 0.066, 0.35), (0.440, 0.360, 0.048, 0.30), (0.585, 0.352, 0.050, 0.30), (0.470, 0.300, 0.050, 0.65), (0.552, 0.296, 0.050, 0.60), (0.510, 0.262, 0.046, 0.85), (0.620, 0.385, 0.030, 0.15),
                  (0.408, 0.392, 0.030, 0.10)], '#5f8a3e', seed=811, ragged=0.34)
    wl = rect(XMIN - 0.1, 0.12, 0.10, 0.86)
    cv.shape(wl, hgrad('#c8925a', '#e0b07a', XMIN, 0.10), bevel=0.008, shadow=0.4, outline=0.55)
    door = rect(-0.12, 0.42, 0.04, 0.86)
    cv.shape(door, '#3a6a9a', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.55)
    tally = [[(-0.09 + 0.012 * k, 0.50), (-0.088 + 0.012 * k, 0.56)] for k in range(4)] + [[(-0.10, 0.555), (-0.04, 0.505)]]
    tally += [[(-0.02 + 0.0, 0.50), (-0.018, 0.56)], [(-0.008, 0.50), (-0.006, 0.56)]]
    cv.over('#f6f6f0', lines(tally, 0.004) * 0.9)
    wr = rect(1.12, 0.14, XMAX + 0.1, 0.86)
    cv.shape(wr, hgrad('#d8a46a', '#b8844e', 1.12, XMAX), bevel=0.008, shadow=0.4, outline=0.55)
    lit = ('#fff2d0', -1, -0.3, 0.45)
    for (x, s, d) in ((0.20, 0.20, 1), (0.30, 0.18, -1), (0.98, 0.19, -1)):
        KP.stand(cv, x, 0.70, s * 0.92, {0.20: '#3a7ab0', 0.30: '#d8a03a', 0.98: '#b8483a'}[x], skin=SK['brown'], hairc='#1a1410', kind='long' if x == 0.30 else 'hair', front=x != 0.98, hr=0.092,
                 **({'ra': (0.33, 0.86)} if x == 0.20 else {'la': (-0.34, 0.80), 'ra': (0.32, 0.88)} if x == 0.30 else {'la': (-0.33, 0.62)}))
    cv.shape(ell(0.262, 0.690, 0.014), '#e07030', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.5, ow=0.004)
    sk = SK['brown']
    # the vaccinator kneels and gives the drops
    vh = (0.418, 0.548)

    def kameez():                                                     # the long shirt over the hips, the strap and the bag
        km = KP.robe_m([(0.338, 0.735), (0.420, 0.735), (0.478, 0.842), (0.330, 0.872)])
        cv.shape(km, '#e9e6dc', bevel=0.016, gloss=0.1, shadow=0.2, outline=0.5, ow=0.005)
        KP.folds(cv, km, [[(0.372, 0.755), (0.382, 0.80), (0.378, 0.855)], [(0.405, 0.755), (0.432, 0.80), (0.448, 0.835)]], 0.008, 0.34)

    KP.fig(cv, dict(h=vh, n=(0.394, 0.622), p=(0.372, 0.792), a1=[(0.462, 0.690), (0.533, 0.616)], a2=[(0.478, 0.700), (0.556, 0.650)], l1=[(0.462, 0.806), (0.452, 0.945)],
                    l2=[(0.392, 0.945), (0.292, 0.945)], dir=1), 0.53, '#f2f0e8', legc='#3e4e70', skin=sk, feet='#2e2420', mid=kameez)
    KP.wear(cv, 'scarf', vh[0], vh[1], 0.0785 * 0.53, 1, '#3f73b0')
    vial = KP.tube([(0.536, 0.602), (0.551, 0.577)], [0.026, 0.024])
    cv.shape(vial, '#f4f7fa', bevel=0.007, gloss=0.7, shadow=0.25, outline=0.55, ow=0.004)
    cv.over('#e8478f', KP.tube([(0.5385, 0.598), (0.5455, 0.586)], [0.019, 0.019]) * 0.9)
    cv.shape(KP.tube([(0.553, 0.573), (0.560, 0.561)], [0.012, 0.005]), '#dfe6ec', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=0.003)
    # the mother with the child on her arm
    mh = (0.672, 0.442)

    def skirt():
        q = [(0.640, 0.655), (0.742, 0.655), (0.790, 0.948), (0.606, 0.948)]
        sm = KP.robe_m(q)
        cv.shape(union(*[ell(x, 0.950, 0.024, 0.011) for x in (0.652, 0.722)]), '#5a3a26', bevel=0.005, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
        cv.shape(sm, vgrad('#2f9a94', '#1f6e70', 0.66, 0.95), bevel=0.028, gloss=0.15, shadow=0.35, outline=0.5, ow=0.006)
        KP.drape(cv, sm, q, 0.36)
        cv.over('#e8c050', KP.tube([(0.612, 0.930), (0.698, 0.940), (0.783, 0.930)], [0.012] * 3) * sm * 0.9)

    def child():
        ch = (0.588, 0.548)
        KP.fig(cv, dict(h=ch, n=(0.602, 0.594), p=(0.617, 0.676), a1=[(0.597, 0.645), (0.566, 0.672)], a2=[(0.628, 0.632), (0.655, 0.612)], l1=[(0.576, 0.690), (0.570, 0.752)],
                        l2=[(0.590, 0.700), (0.590, 0.757)], dir=-1), 0.30, '#f0c83c', legc='#d8583a', skin=sk, feet=None, tw=0.25, aw=0.082, lw=0.11, head=False)
        KP.head(cv, ch[0], ch[1], 0.42, -1, sk)
        KP.hair(cv, ch[0], ch[1], 0.42, -1, '#191310')

    KP.fig(cv, dict(h=mh, n=(0.688, 0.520), p=(0.694, 0.690), a1=[(0.700, 0.650), (0.622, 0.700)], a2=[(0.668, 0.600), (0.640, 0.612)], dir=-1), 0.58, '#d8662f', skin=sk, mid=child, before=skirt)
    KP.wear(cv, 'veil', mh[0], mh[1], 0.0785 * 0.58, -1, '#e6b53a')
    for (x, y) in ((0.5655, 0.5625), ):
        cv.shape(X.drop(x, y, 0.011), '#ff4aa0', bevel=0.003, gloss=0.9, shadow=0, outline=0.4)
    # the second worker keeps the tally; the cool box stands at her feet
    wh = (0.878, 0.470)

    def shirt():
        q = [(0.846, 0.690), (0.934, 0.690), (0.952, 0.815), (0.832, 0.815)]
        km = KP.robe_m(q)
        cv.shape(km, '#e9e6dc', bevel=0.018, gloss=0.1, shadow=0.2, outline=0.5, ow=0.005)
        KP.folds(cv, km, [[(0.866, 0.71), (0.862, 0.76), (0.856, 0.81)], [(0.905, 0.71), (0.912, 0.76), (0.918, 0.81)]], 0.008, 0.34)

    KP.fig(cv, dict(h=wh, n=(0.888, 0.545), p=(0.892, 0.712), a1=[(0.872, 0.660), (0.812, 0.632)], a2=[(0.846, 0.655), (0.796, 0.662)], l1=[(0.880, 0.830), (0.872, 0.945)], l2=[(0.904, 0.830), (0.912, 0.945)], dir=-1),
           0.54, '#f2f0e8', legc='#5a4470', armc='#4f8f62', skin=sk, feet='#2e2420', mid=shirt)
    KP.wear(cv, 'scarf', wh[0], wh[1], 0.0785 * 0.54, -1, '#8a4a94')
    bd = rr(0.780, 0.628, 0.070, 0.092, 12, 0.006)
    cv.shape(bd, '#a87a48', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.55, ow=0.004)
    cv.shape(rr(0.780, 0.630, 0.058, 0.076, 12, 0.003), '#faf8f0', bevel=0.002, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cv.over('#4a3a6a', rot(lines([[(0.758 + 0.010 * k, 0.612), (0.758 + 0.010 * k, 0.628)] for k in range(4)] + [[(0.754, 0.624), (0.793, 0.615)], [(0.758, 0.645), (0.800, 0.645)]], 0.0026), 12, 0.780, 0.628) * 0.9)
    cv.shape(KP.tube([(0.806, 0.612), (0.790, 0.640)], [0.008, 0.005]), '#7a35b0', bevel=0.002, gloss=0.5, shadow=0.15, outline=0.4, ow=0.003)
    cv.mul(blur(ell(1.005, 0.957, 0.062, 0.012), 0.008), 0.4)
    cv.shape(rrect(0.955, 0.868, 1.050, 0.955, 0.010), '#2f6fb8', bevel=0.010, gloss=0.4, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(rrect(0.950, 0.852, 1.055, 0.880, 0.008), '#f0f2f4', bevel=0.007, gloss=0.4, shadow=0.15, outline=0.55, ow=0.005)
    cv.shape(KP.tube([(0.966, 0.856), (0.985, 0.815), (1.020, 0.815), (1.040, 0.856)], [0.008] * 4), '#24282e', bevel=0.003, gloss=0.2, shadow=0.15, outline=0.4, ow=0.003)
    cv.over('#ffffff', union(rect(0.990, 0.908, 1.016, 0.916), rect(0.999, 0.899, 1.007, 0.925)) * 0.95)
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_proj_paris_agreement():
    cv = Canvas(8110)
    if ICON:
        disc = medal_bg(cv, '#e6f2fa', '#8ab8dc', '#d8eefc', '#7ab0dc', r=0.40)
        cv.add('#ffffff', np.clip((noise(cv.rng, 4, 3) - 0.5) * 4, 0, 1) * disc * 0.35)
        lf = lens((0.25, 0.77), (0.77, 0.23), 0.21, skew=0.3)
        cv.shape(lf, agrad('#7ad05a', '#2a7a2a', 45), bevel=0.04, gloss=0.4, shadow=0.55, outline=0.65, grad=0)
        vs = []
        for t in (0.35, 0.5, 0.65, 0.8):
            px, py = 0.25 + 0.52 * t, 0.77 - 0.54 * t
            vs += [[(px, py), (px - 0.09, py - 0.12)], [(px, py), (px + 0.12, py + 0.08)]]
        cv.mul(lines(vs, 0.006) * lf, 0.25)
        cv.shape(line([(0.25, 0.77), (0.17, 0.88)], 0.02), '#5a7a2a', bevel=0.006, shadow=0.3, outline=0.55)
        tube = line([(0.31, 0.71), (0.71, 0.29)], 0.042)
        cv.shape(tube, '#eef6fa', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.55)
        cv.shape(line([(0.31, 0.71), (0.40, 0.615)], 0.018), '#e02a2a', bevel=0.006, gloss=0.6, shadow=0, outline=0)
        cv.shape(ell(0.305, 0.715, 0.05), '#e02a2a', bevel=0.02, gloss=0.8, shadow=0.3, outline=0.6)
        cv.mul(lines([[(0.44 + 0.07 * k, 0.585 - 0.073 * k), (0.47 + 0.07 * k, 0.61 - 0.073 * k)] for k in range(4)], 0.005), 0.4)
        return fin(cv, 'gold', 'gold')
    # Paris, December 2015: the hall rises as the gavel comes down
    cv.fill(vgrad('#050c22', '#0c1838'))
    scr = rect(0.10, 0.06, 0.90, 0.44)
    cv.shape(rect(0.085, 0.05, 0.915, 0.455), '#1a1e2a', bevel=0.006, shadow=0.4, outline=0.6)
    cv.over(vgrad('#020610', '#0a1430', 0.06, 0.44), scr)
    starfield(cv, 120, 0.7, mask=scr, big=0)
    K.planet(cv, 0.5, 0.25, 0.155, 'earth', light=(-0.5, -0.5))
    cv.glow(scr, '#3a7ad8', 0.06, 0.35)
    # the stage
    cv.add('#ffe8b8', poly([(0.30, -0.05), (0.40, -0.05), (0.56, 0.56), (0.30, 0.56)]) * 0.07)
    cv.add('#ffe8b8', poly([(0.62, -0.05), (0.70, -0.05), (0.72, 0.56), (0.46, 0.56)]) * 0.07)
    cv.shape(rect(XMIN - 0.1, 0.50, XMAX + 0.1, 0.57), vgrad('#c8b89a', '#6a5a48', 0.50, 0.57), bevel=0.006, shadow=0.3, outline=0.5)
    cv.add('#fff0c8', rect(0.15, 0.455, 0.85, 0.52) * 0.15)
    for (x, arm) in ((0.30, 120), (0.38, 150), (0.62, 150), (0.70, 120)):
        tiny(cv, x, 0.505, 0.10, '#1e2230', SK['light'], 1 if x < 0.5 else -1, arm=arm, arm2=arm)
    g = P(cv, 0.50, 0.51, 0.12, 1, '#2a2e3a', 'light', hand=(0.53, 0.40))
    cv.shape(union(line([(0.53, 0.40), (0.545, 0.375)], 0.004), rr(0.548, 0.372, 0.022, 0.01, -30, 0.002)), '#8a5a2a', bevel=0, shadow=0, outline=0.4)
    cv.shape(rect(0.42, 0.47, 0.58, 0.505), '#4a3a2a', bevel=0.004, shadow=0.3, outline=0.5)
    # rows of delegates standing and applauding
    rows = 7
    cloth = ['#1e2230', '#2e3448', '#4a3a3a', '#7a2a3a', '#2a4a5a', '#5a5a64']
    skins = [SK['light'], SK['olive'], SK['brown'], SK['dark'], SK['pale']]
    for r in range(rows):
        t = r / float(rows - 1)
        yb = 0.60 + 0.40 * t ** 1.25
        s = 0.07 + 0.20 * t ** 1.4
        curve = 0.10 * (1 - 0.5 * t)
        n = int(30 - 16 * t)
        groups = [[] for _ in range(3)]
        hgroups = [[] for _ in range(2)]
        armsg = [[] for _ in range(3)]
        for k in range(n):
            x = XMIN - 0.04 + (XMAX - XMIN + 0.08) * (k + 0.5 + (cv.rng.random() - 0.5) * 0.5) / n
            y = yb + curve * ((x - 0.5) / 0.75) ** 2
            g_ = int(cv.rng.integers(0, 3))
            tw = s * 0.13
            groups[g_].append([(x - tw, y - s * 0.76), (x + tw, y - s * 0.76), (x + tw * 0.8, y - s * 0.3), (x - tw * 0.8, y - s * 0.3)])
            hgroups[int(cv.rng.integers(0, 2))].append((x, y - s * 0.89, s * 0.085, s * 0.09))
            up = cv.rng.random() < 0.5
            if up:
                armsg[g_] += [[(x - tw * 0.8, y - s * 0.72), (x - tw * 0.4, y - s * 1.02)], [(x + tw * 0.8, y - s * 0.72), (x + tw * 0.4, y - s * 1.02)]]
            else:
                armsg[g_] += [[(x - tw * 0.8, y - s * 0.72), (x - tw * 0.2, y - s * 0.60)], [(x + tw * 0.8, y - s * 0.72), (x + tw * 0.2, y - s * 0.60)]]
        for i in range(3):
            if groups[i]:
                cv.shape(union(polys(groups[i]), lines(armsg[i], s * 0.06)), cloth[(r + i * 2) % len(cloth)], bevel=max(0.003, s * 0.03), gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
        for i in range(2):
            if hgroups[i]:
                cv.shape(ells(hgroups[i]), skins[(r + i * 2) % len(skins)], bevel=max(0.003, s * 0.03), gloss=0.3, shadow=0, outline=0.45, ow=0.004)
        xs = np.linspace(XMIN - 0.1, XMAX + 0.1, 40)
        top = [(x, yb - s * 0.36 + curve * ((x - 0.5) / 0.75) ** 2) for x in xs]
        bot = [(x, yb + s * 0.02 + curve * ((x - 0.5) / 0.75) ** 2) for x in xs[::-1]]
        desk = poly(top + bot)
        cv.shape(desk, vgrad('#d8d0c4', '#8a8478', yb - s * 0.36, yb), bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
        cv.over('#3a5a9a', lines([[(x, yb - s * 0.30 + curve * ((x - 0.5) / 0.75) ** 2), (x + s * 0.12, yb - s * 0.30 + curve * ((x + s * 0.12 - 0.5) / 0.75) ** 2)]
                                  for x in np.arange(XMIN, XMAX, s * 0.6)], max(0.002, s * 0.03)) * desk * 0.6)
    cv.add('#ffcf8a', rmask(0.5, 0.40, 0.9) ** 2 * 0.15)
    return fin(cv, 'gold', 'gold')


def jellyfish(cv, cx, cy, r, glowc='#60e8ff', rimc='#ff70c0', a=1.0, tent=1.0):
    """Translucent glowing jellyfish: bell, scalloped rim, canals, tentacles and frilled oral arms."""
    bell = union(ell(cx, cy, r, r * 0.78) * band(-1, cy + r * 0.05), ells([(cx + r * u, cy + r * 0.05, r * 0.14, r * 0.1) for u in np.linspace(-0.9, 0.9, 8)]))
    ts = []
    for k in range(9):
        u = -0.85 + 1.7 * k / 8.0
        x0 = cx + r * u
        ph = cv.rng.random() * 6
        ts.append([(x0 + r * 0.12 * math.sin(ph + j * 0.8) * (j / 10.0), cy + r * 0.1 + r * 1.6 * tent * j / 10.0) for j in range(11)])
    tm = lines(ts, max(0.002, r * 0.035))
    arms = union(*[ribbon([(cx + r * o + r * 0.15 * math.sin(j * 0.9 + o * 5), cy + r * 0.1 + r * 1.1 * tent * j / 8.0) for j in range(9)], r * 0.16, r * 0.04)
                   for o in (-0.2, 0.0, 0.2)])
    cv.glow(union(bell, tm), glowc, r * 0.4, 0.55 * a)
    cv.over(lighten(glowc, 0.4), tm * 0.7 * a)
    cv.over(rimc, arms * 0.6 * a)
    cv.over('#c8f8ff', bell * 0.45 * a)
    cv.add(glowc, bell * 0.35 * a)
    cv.over(rimc, np.clip(bell - ell(cx, cy - r * 0.02, r * 0.88, r * 0.66), 0, 1) * 0.6 * a)
    cv.add('#ffffff', ell(cx - r * 0.3, cy - r * 0.45, r * 0.22, r * 0.12, soft=3.0) * 0.5 * a)
    cv.over(rimc, lines([[(cx, cy - r * 0.1), (cx + r * 0.7 * math.cos(t), cy - r * 0.1 + r * 0.6 * math.sin(t))] for t in np.linspace(math.pi * 1.1, math.pi * 1.9, 5)],
                        max(0.002, r * 0.03)) * bell * 0.5 * a)
    return bell


def jar(cv, x, base, w, h, liquid='#8ad0e0', lid='#2a3a4a'):
    body = rrect(x - w / 2, base - h, x + w / 2, base, w * 0.15)
    cv.over(liquid, rect(x - w / 2 + 0.003, base - h * 0.8, x + w / 2 - 0.003, base - 0.003) * body * 0.45)
    cv.shape(body, '#e8f4f8', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.5)
    cv.img = cv.img
    cv.shape(rect(x - w / 2 - 0.004, base - h - 0.012, x + w / 2 + 0.004, base - h + 0.004), lid, bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    return body


@reg(True)
def hz_proj_census_of_marine_life():
    cv = Canvas(8111)
    if ICON:
        cv.fill(vgrad('#06284a', '#010810'))
        cv.add('#2a6aa8', rmask(0.5, 0.25, 0.7) ** 2 * 0.4)
        cv.add('#bfeaff', sparkles_m(cv, 60, 0.05, 0.05, 0.95, 0.95) * 0.5)
        jellyfish(cv, 0.52, 0.36, 0.22, tent=0.95)
        cv.shape(line([(0.52, 0.66), (0.50, 0.72), (0.455, 0.765)], 0.008), '#e8dcc0', bevel=0, shadow=0.3, outline=0.5)
        tg = rr(0.52, 0.81, 0.24, 0.12, -10, 0.02)
        cv.shape(tg, '#f6f2e8', bevel=0.012, gloss=0.4, shadow=0.5, outline=0.65)
        cv.over('#06284a', ell(0.425, 0.79, 0.016))
        cv.over('#2a2a2a', lines([[(0.47, 0.80 - 0.01), (0.60, 0.78 - 0.01)], [(0.47, 0.835), (0.56, 0.82)]], 0.009) * 0.85)
        return fin(cv, 'gold', 'gold')
    # the laboratory deck of a research ship
    cv.fill(vgrad('#6a7a88', '#3a4652'))
    opening = rect(0.74, 0.08, XMAX + 0.1, 0.72)
    cv.over(vgrad('#a8cce8', '#e6f2f8', 0.08, 0.40), opening)
    cv.over(vgrad('#2a6a9a', '#0a2a4a', 0.40, 0.72), opening * band(0.40, 1))
    cv.add('#ffffff', opening * band(0.40, 0.72) * np.clip((noise(cv.rng, 40, 2) - 0.6) * 4, 0, 1) * 0.35)
    cv.shape(rect(0.715, 0.06, 0.755, 0.72), '#5a6672', bevel=0.008, shadow=0.4, outline=0.55)
    cv.shape(band(0.02, 0.085), '#4a5560', bevel=0.006, shadow=0.4, outline=0.55)
    # A-frame lowering the yellow robot
    cv.shape(lines([[(0.88, 0.72), (0.99, 0.15)], [(1.24, 0.72), (1.12, 0.15)], [(0.985, 0.15), (1.125, 0.15)]], 0.022), '#e8742a', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(line([(1.055, 0.16), (1.055, 0.43)], 0.004), '#2a2a2a', bevel=0, shadow=0, outline=0.3)
    rv = rect(0.99, 0.43, 1.12, 0.53)
    cv.shape(rv, '#f2c41a', bevel=0.008, gloss=0.5, shadow=0.4, outline=0.6)
    cv.mul(lines([[(0.99, 0.46), (1.12, 0.46)], [(1.03, 0.43), (1.03, 0.53)], [(1.08, 0.43), (1.08, 0.53)]], 0.004) * rv, 0.5)
    cv.shape(rects([(0.975, 0.50, 0.995, 0.54), (1.115, 0.50, 1.135, 0.54)]), '#2a2a2e', bevel=0.003, shadow=0, outline=0.5)
    for x in (1.01, 1.10):
        cv.glow(ell(x, 0.52, 0.006), '#fff6d0', 0.02, 0.9)
    # shelves of jars on the left wall and a porthole
    for y in (0.24, 0.40):
        cv.shape(rect(XMIN - 0.1, y, 0.10, y + 0.015), '#8a929a', bevel=0.004, shadow=0.35, outline=0.5)
        for k, x in enumerate(np.arange(XMIN + 0.03, 0.08, 0.05)):
            jar(cv, x, y, 0.035, 0.07, ('#8ad0e0', '#e8a07a', '#b8e0a0')[k % 3])
    cv.shape(ring(0.30, 0.25, 0.06, 0.06, 0.02), '#9aa4ae', bevel=0.008, gloss=0.5, shadow=0.35, outline=0.6)
    cv.over(vgrad('#a8cce8', '#2a6a9a', 0.19, 0.31), ell(0.30, 0.25, 0.05))
    # deck
    cv.over(vgrad('#5a6470', '#2e343c', 0.72, 1.0), band(0.72, 1.02))
    cv.add('#c8e0f0', band(0.72, 1.02) * np.clip((noise(cv.rng, 10, 3) - 0.55) * 3, 0, 1) * 0.15)
    # scientists in orange vests behind the steel table
    lit = ('#ffffff', 1, -0.4, 0.4)
    for (x, s, d, hk, hc, h1, h2) in ((0.12, 0.47, 1, 'hair', '#3a2a1c', (0.24, 0.70), (0.20, 0.71)), (0.42, 0.49, -1, 'cap', '#2a4a6a', (0.36, 0.69), (0.40, 0.70)),
                                         (0.64, 0.46, -1, 'bun', '#8a5a2a', (0.56, 0.68), (0.60, 0.70))):
        pp = P(cv, x, 0.92, s, d, '#2a3a5a', 'light', hat=hk, hatc=hc, hairc=hc, hand=h1, hand2=h2, legc='#2a2a34', lit=lit)
        vest = pp['body'] * band(0.0, 0.92 - s * 0.42)
        cv.over('#f07a1a', vest * 0.92)
        cv.over('#f0f0e0', vest * band(0.92 - s * 0.62, 0.92 - s * 0.6) * 0.9)
        for hp in (h1, h2):
            cv.shape(ell(hp[0], hp[1], s * 0.04), '#3a6ad8', bevel=0.004, gloss=0.4, shadow=0, outline=0.45)
    top = poly([(-0.10, 0.70), (0.80, 0.70), (0.86, 0.79), (-0.16, 0.79)])
    cv.shape(union(top, rect(-0.16, 0.79, 0.86, 0.815)), vgrad('#d8e0e8', '#8a949e', 0.70, 0.815), bevel=0.006, gloss=0.7, shadow=0.45, outline=0.6)
    cv.shape(rects([(-0.13, 0.81, -0.11, 1.02), (0.81, 0.81, 0.83, 1.02)]), '#7a848e', bevel=0.004, shadow=0.3, outline=0.5)
    cv.add('#ffffff', top * np.clip((noise(cv.rng, 24, 2) - 0.6) * 4, 0, 1) * 0.35)
    # the net catch and the labelled jars
    heap = ell(0.30, 0.745, 0.13, 0.03)
    cv.shape(heap, '#3a4a40', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.5)
    cv.mul(lines([[(0.17 + 0.02 * k, 0.72), (0.19 + 0.02 * k, 0.77)] for k in range(13)] + [[(0.17 + 0.02 * k, 0.77), (0.19 + 0.02 * k, 0.72)] for k in range(13)], 0.002) * heap, 0.4)
    cv.shape(union(arc(0.27, 0.735, 0.03, 0.02, 180, 330, 0.008), arc(0.36, 0.74, 0.025, 0.018, 190, 340, 0.007)), '#e04a2a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.45)
    cv.shape(ell(0.32, 0.74, 0.022, 0.009), '#c8ccd4', bevel=0.004, gloss=0.8, shadow=0.2, outline=0.45)
    for (x, kind) in ((-0.03, 'jelly'), (0.08, 'shrimp'), (0.50, 'angler'), (0.62, 'jelly2'), (0.72, 'shrimp')):
        body = jar(cv, x, 0.765, 0.07, 0.13, '#7ac8e0' if 'jelly' in kind else '#a8d8e8')
        if 'jelly' in kind:
            jellyfish(cv, x, 0.70, 0.022, a=0.9, tent=0.9, glowc='#60e8ff' if kind == 'jelly' else '#a080ff')
        elif kind == 'shrimp':
            cv.shape(arc(x, 0.715, 0.022, 0.02, 160, 380, 0.012), '#e0382a', bevel=0.004, gloss=0.5, shadow=0, outline=0.45)
        else:
            cv.shape(ell(x, 0.72, 0.022, 0.016), '#3a3036', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
            cv.glow(ell(x - 0.02, 0.695, 0.004), '#9affe8', 0.012, 1.0)
        cv.shape(rect(x - 0.025, 0.735, x + 0.025, 0.75), '#f6f2e6', bevel=0.002, shadow=0, outline=0.35)
    return fin(cv, 'gold', 'gold')


def gaia_craft(cv, cx, cy, rx, ry, body_h, n=12, ol=0.6):
    """Gaia: a round skirt of dark blue solar panels (rx, ry) with a golden foil body standing on it."""
    sk = ell(cx, cy, rx, ry)
    cv.shape(sk, vgrad('#2a3e8a', '#0e1a48', cy - ry, cy + ry), bevel=min(rx, ry) * 0.12, gloss=0.5, shadow=0, outline=ol)
    segs = [[(cx + rx * 0.3 * math.cos(a), cy + ry * 0.3 * math.sin(a)), (cx + rx * 0.97 * math.cos(a), cy + ry * 0.97 * math.sin(a))]
            for a in [2 * math.pi * k / n for k in range(n)]]
    gm = union(lines(segs, max(0.002, ry * 0.04)), ring(cx, cy, rx * 0.64, ry * 0.64, max(0.002, ry * 0.04)))
    cv.over('#b8c4dc', gm * sk * 0.7)
    cv.add('#6a8ad8', sk * np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1) * 0.2)
    bw = rx * 0.32
    bodym = union(rect(cx - bw, cy - body_h, cx + bw, cy), ell(cx, cy, bw, ry * 0.32))
    foil = hgrad('#ffe88a', '#a8701c', cx - bw, cx + bw) * (0.75 + 0.5 * noise(cv.rng, 60 / max(0.3, rx * 3), 2)[..., None])
    cv.shape(bodym, np.clip(foil, 0, 1), bevel=bw * 0.15, gloss=0.6, shadow=0.3, outline=ol)
    cv.shape(ell(cx, cy - body_h, bw, ry * 0.32), '#f6d878', bevel=bw * 0.1, gloss=0.6, shadow=0, outline=ol)
    return sk


@reg(True)
def hz_proj_gaia_star_survey():
    cv = Canvas(8112)
    if ICON:
        cv.fill(vgrad('#02030a', '#080c20'))
        starfield(cv, 90, 1.0, big=3)
        milkyway(cv, 0.5, 0.5, ang=-35, width=0.25, strength=0.15, lane=False)
        cx, cy, r = 0.52, 0.53, 0.36
        sk = ell(cx, cy, r, r * 0.92)
        cv.shape(sk, rgrad(0.42, 0.4, 0.5, '#33489a', '#0c1640'), bevel=0.02, gloss=0.5, shadow=0.5, outline=0.7, grad=0)
        segs = [[(cx + r * 0.32 * math.cos(a), cy + r * 0.92 * 0.32 * math.sin(a)), (cx + r * 0.96 * math.cos(a), cy + r * 0.92 * 0.96 * math.sin(a))]
                for a in [2 * math.pi * k / 12 for k in range(12)]]
        cv.over('#aab8d8', union(lines(segs, 0.008), ring(cx, cy, r * 0.65, r * 0.6, 0.008)) * sk * 0.8)
        cv.shape(ring(cx, cy, r, r * 0.92, 0.014), '#c8d0e0', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
        cv.shape(ell(cx, cy, 0.105), rgrad(0.49, 0.5, 0.12, '#fff0a0', '#b8801c'), bevel=0.03, gloss=0.8, shadow=0.4, outline=0.65, grad=0)
        cv.shape(ell(cx, cy, 0.05), '#f6d060', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # Gaia in deep space; the Milky Way with stars marked by circles and motion arrows
    cv.fill(vgrad('#010206', '#060814'))
    milkyway(cv, 0.5, 0.40, ang=-22, width=0.30, strength=0.25)
    starfield(cv, 130, 0.9, big=5)
    mk_r, mk_a = [], []
    for k in range(34):
        x, y = XMIN + (XMAX - XMIN) * cv.rng.random(), 0.04 + 0.62 * cv.rng.random()
        if abs(x - 0.42) < 0.36 and y > 0.42:
            continue
        a = cv.rng.random() * 2 * math.pi
        L = 0.02 + 0.03 * cv.rng.random()
        mk_r.append(ring(x, y, 0.009, 0.009, 0.002))
        ex, ey = x + L * math.cos(a), y + L * math.sin(a)
        mk_a += [[(x + 0.011 * math.cos(a), y + 0.011 * math.sin(a)), (ex, ey)],
                 [(ex, ey), (ex - 0.008 * math.cos(a - 0.5), ey - 0.008 * math.sin(a - 0.5))], [(ex, ey), (ex - 0.008 * math.cos(a + 0.5), ey - 0.008 * math.sin(a + 0.5))]]
        cv.add('#ffffff', ell(x, y, 0.003, soft=1.0))
    cv.add('#8ad8ff', union(union(*mk_r), lines(mk_a, 0.0018)) * 0.6)
    sunstar(cv, 0.73, 0.70, 0.012, col='#fffaf0', glow='#ffe0a0', spikes=4, slen=0.25, sw=0.003, halo=7, rot0=20)
    gaia_craft(cv, 0.42, 0.66, 0.34, 0.10, 0.12)
    cv.add('#fff4d8', np.clip(ell(0.42, 0.66, 0.34, 0.10) - shift(ell(0.42, 0.66, 0.34, 0.10), -0.006, -0.004), 0, 1) * 0.7)
    cv.add('#c8d8ff', arc(0.42, 0.66, 0.42, 0.14, 15, 165, 0.002) * 0.35)
    return fin(cv, 'gold', 'gold')


def bh_ring(cx, cy, r, w):
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    th = np.arctan2(YN - cy, XN - cx)
    I = np.exp(-((d - r) / w) ** 2) * (0.45 + 0.55 * (0.5 + 0.5 * np.sin(th + 0.25)))
    I = ndi.gaussian_filter(I, w * U * 0.25)
    return cmap(I / max(1e-6, I.max()), [(0.0, '#000000'), (0.22, '#3a0800'), (0.5, '#b03008'), (0.75, '#ff9020'), (0.92, '#ffe080'), (1.0, '#fff8e0')]), I


@reg(True)
def hz_proj_event_horizon_telescope():
    cv = Canvas(8113)
    if ICON:
        cv.fill('#000000')
        col, I = bh_ring(0.5, 0.5, 0.25, 0.07)
        cv.img = np.clip(col, 0, 1)
        cv.add('#ff7a20', rmask(0.5, 0.5, 0.48) * (1 - ell(0.5, 0.5, 0.2)) * 0.1)
        return fin(cv, 'gold', 'gold')
    # a high desert summit at night; threads of light run to the other dishes over the curve of the Earth
    cv.fill(vgrad('#02040e', '#14224a'))
    starfield(cv, 140, 0.9, big=4)
    col, I = bh_ring(0.5, 0.18, 0.075, 0.022)
    cv.add('#ff8a2a', rmask(0.5, 0.18, 0.25) ** 2 * 0.25)
    cv.img = 1 - (1 - cv.img) * (1 - np.clip(col, 0, 1) * np.clip(I * 3, 0, 1)[..., None])
    hor = 0.62 + 0.26 * ((XN - 0.5) / 0.9) ** 2
    ground = np.clip((YN - hor) * U / 2.0, 0, 1)
    cv.over(vgrad('#1a2030', '#0a0c14', 0.6, 1.0), ground)
    cv.add('#5a7ab8', np.clip(1 - np.abs(YN - hor) / 0.03, 0, 1) * 0.25)
    # distant sites: a snowy volcano, a desert plateau, a polar station
    cv.shape(poly([(0.82, 0.70), (0.98, 0.55), (1.02, 0.55), (1.20, 0.72)]), '#2a2e3e', bevel=0.006, shadow=0, outline=0.4)
    cv.over('#e8eef8', poly([(0.95, 0.58), (0.98, 0.55), (1.02, 0.55), (1.05, 0.58), (1.02, 0.585), (1.0, 0.57), (0.98, 0.585)]))
    cv.shape(poly([(-0.25, 0.80), (-0.20, 0.71), (-0.02, 0.705), (0.02, 0.78)]), '#3a2e2a', bevel=0.006, shadow=0, outline=0.4)
    cv.over('#dce6f4', poly([(1.10, 0.81), (1.30, 0.77), (1.30, 0.86), (1.10, 0.86)]))
    sites = [(1.0, 0.55, 0.035), (-0.12, 0.705, 0.03), (1.20, 0.785, 0.03)]
    for (x, y, s) in sites:
        small_dish(cv, x, y, s, lit=0.7)
    # the threads of light
    fx, fy = 0.30, 0.43
    th = Z()
    for (x, y, s) in sites + [(0.70, 0.66, 0.0)]:
        th = union(th, line(bez((fx, fy), ((fx + x) / 2, min(fy, y) - 0.18), (x, y - s * 0.6), 30), 0.003))
    cv.glow(th, '#ffb060', 0.01, 0.8)
    cv.add('#ffe0b0', th * 0.8)
    # the foreground summit and the great dish
    cv.shape(poly([(XMIN - 0.1, 1.02), (XMIN - 0.1, 0.84), (0.05, 0.80), (0.25, 0.78), (0.50, 0.81), (0.75, 0.86), (XMAX + 0.1, 0.92), (XMAX + 0.1, 1.02)]),
             vgrad('#2a2420', '#120e0c', 0.78, 1.0), bevel=0.01, shadow=0.3, outline=0.5)
    big_dish(cv, 0.30, 0.50, 0.17, ang=-35, base=0.80, lit=0.85)
    cv.add('#ff9a4a', rmask(0.36, 0.40, 0.25) ** 2 * 0.15)
    cv.shape(rect(0.52, 0.74, 0.62, 0.81), '#c8ccd4', bevel=0.004, shadow=0.3, outline=0.5)
    cv.add('#ffe8a0', rects([(0.535, 0.765, 0.55, 0.78), (0.565, 0.765, 0.58, 0.78), (0.595, 0.765, 0.61, 0.78)]) * 0.9)
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_proj_square_kilometre_array():
    cv = Canvas(8114)
    if ICON:
        cv.fill(vgrad('#6a98d0', '#f6d8b8', 0.0, 0.72))
        K.land(cv, '#b8542a', 0.72, haze_col='#f0c8a0', haze=0.4, rough=0.4)
        cv.shape(ells([(x, 0.73 + 0.01 * (k % 2), 0.025, 0.012) for k, x in enumerate(np.arange(0.08, 0.95, 0.09))]), '#7a8a5a', bevel=0.004, shadow=0.2, outline=0.4)
        small_dish(cv, 0.70, 0.76, 0.66, col='#f4f6f8', ped='#a8b0ba', ang=-28)
        cv.shape(ell(0.32, 0.885, 0.20, 0.035), '#6a6e74', bevel=0.004, shadow=0.3, outline=0.5)
        cv.shape(tree_ant_m(0.32, 0.88, 0.60, 0.016, n=6, wfac=0.30), agrad('#e6eaee', '#7a8088', 45), bevel=0.004, gloss=0.6, shadow=0.45, outline=0.65)
        return fin(cv, 'gold', 'gold')
    # dawn over the two deserts: tree antennas in the outback, dishes in the Karoo
    hz_ = 0.56
    cv.fill(vgrad('#0c1238', '#f2b89c', 0.0, hz_))
    milkyway(cv, 0.42, 0.16, ang=-16, width=0.24, strength=0.30, lane=True)
    starfield(cv, 120, 0.8, mask=np.clip(1 - YN / 0.42, 0, 1), big=4)
    cv.add('#ffd0a0', rmask(0.5, hz_, 0.7) ** 2 * 0.45)
    left = np.clip((0.5 - XN) / 0.06 + 0.5, 0, 1)
    gcol = C('#a84a24') * left[..., None] + C('#b49a64') * (1 - left[..., None])
    gm = band(hz_, 1.02)
    g = gcol * vgrad('#ffffff', '#6a6a6a', hz_, 1.0) * (0.85 + 0.3 * noise(cv.rng, 14, 3)[..., None])
    cv.over(np.clip(g, 0, 1), gm)
    cv.over('#f0c0a0', np.clip(1 - np.abs(YN - hz_) / 0.04, 0, 1) * 0.5)
    sc = []
    for k in range(140):
        x, y = XMIN + (XMAX - XMIN) * cv.rng.random(), hz_ + 0.01 + (1.0 - hz_) * cv.rng.random() ** 1.3
        r = 0.004 + 0.024 * (y - hz_) / (1.0 - hz_)
        sc.append((x, y, r * 1.4, r * 0.6))
    cv.over('#6a7a4a', ells(sc) * 0.8)
    # outback: clusters of small metal tree antennas, the nearest ones large
    for (cxs, base, h, n) in ((-0.12, 0.60, 0.03, 5), (0.22, 0.61, 0.035, 5), (0.04, 0.66, 0.06, 5), (0.34, 0.70, 0.08, 4), (-0.14, 0.78, 0.13, 4),
                              (0.18, 0.88, 0.19, 3), (-0.08, 1.00, 0.30, 2)):
        for k in range(n):
            x = cxs + (k - n / 2.0) * h * 0.62 + (cv.rng.random() - 0.5) * h * 0.2
            cv.shape(tree_ant_m(x, base + (k % 2) * h * 0.08, h, max(0.0016, h * 0.025), n=5, wfac=0.32), '#c8ccd2', bevel=0.002 if h > 0.1 else 0,
                     gloss=0.5, shadow=0.15, outline=0.45, ow=0.003)
    # Karoo: rows of white dishes tilted to the sky
    for (y, s, n) in ((0.60, 0.03, 9), (0.64, 0.05, 6), (0.71, 0.09, 4), (0.82, 0.15, 3), (0.97, 0.24, 2)):
        for k in range(n):
            x = 0.62 + (XMAX - 0.62) * (k + 0.5) / n + (y - 0.7) * 0.3
            small_dish(cv, x, y + s * 0.4, s * 1.6, col='#f2f4f6', ped='#a8b0ba', ang=-28)
    return fin(cv, 'gold', 'gold')


# ============================================================== XA - the Almanac (buildings and wonders)
def unit_v(p0, p1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L, -dy / L, dx / L


@reg()
def hz_splint_binder():
    cv = Canvas(8201)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#5a4028', '#1e140a'))
    tex(cv, band(-1, 2), 10, 0.15)
    a0, a1 = (0.12, 0.84), (0.68, 0.32)
    ux, uy, nx, ny = unit_v(a0, a1)
    for k in range(4):
        cv.shape(ring(0.77, 0.81, 0.115 - 0.024 * k, 0.07 - 0.015 * k, 0.02), '#d8bc84', bevel=0.006, gloss=0.3, shadow=0.4 if k == 0 else 0.1, outline=0.55)
    cv.shape(line([a0, a1], 0.17), '#eab088', bevel=0.05, gloss=0.3, shadow=0.55, outline=0.65)
    fist = ell(0.72, 0.28, 0.10, 0.085)
    cv.shape(fist, '#eab088', bevel=0.04, gloss=0.3, shadow=0.3, outline=0.65)
    cv.mul(lines([[(0.68, 0.23), (0.78, 0.26)], [(0.67, 0.28), (0.79, 0.31)]], 0.006) * fist, 0.3)
    for sg in (-1, 1):
        p0 = (a0[0] + ux * 0.05 + nx * 0.088 * sg, a0[1] + uy * 0.05 + ny * 0.088 * sg)
        p1 = (a1[0] - ux * 0.10 + nx * 0.088 * sg, a1[1] - uy * 0.10 + ny * 0.088 * sg)
        cv.shape(line([p0, p1], 0.045), '#6a3c16', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    for t in (0.2, 0.46, 0.72):
        cx_, cy_ = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
        c = union(line([(cx_ - nx * 0.12 - ux * 0.045, cy_ - ny * 0.12 - uy * 0.045), (cx_ + nx * 0.12 + ux * 0.045, cy_ + ny * 0.12 + uy * 0.045)], 0.022),
                  line([(cx_ - nx * 0.12 + ux * 0.045, cy_ - ny * 0.12 + uy * 0.045), (cx_ + nx * 0.12 - ux * 0.045, cy_ + ny * 0.12 - uy * 0.045)], 0.022))
        cv.shape(c, '#e2cc98', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    return fin(cv, 'bronze')


@reg()
def hz_birch_tar_healer():
    cv = Canvas(8202)
    cv.fill(vgrad('#9aa898', '#3a4a3c'))
    for (x, w) in ((0.12, 0.08), (0.33, 0.05), (0.86, 0.09), (0.66, 0.05)):
        tr = blur(rect(x - w / 2, -0.1, x + w / 2, 1.1), 0.008)
        cv.over('#ecebe2', tr * 0.6)
        cv.over('#2a2a2a', rects([(x - w / 2, y, x - w / 2 + w * (0.4 + 0.5 * ((y * 37) % 1)), y + 0.012) for y in np.arange(0.05, 0.9, 0.09)]) * tr * 0.45)
    bark = union(rect(0.14, 0.75, 0.86, 0.87), ell(0.14, 0.80, 0.05, 0.065), ell(0.86, 0.80, 0.05, 0.065))
    cv.shape(bark, '#f4f0e6', bevel=0.02, gloss=0.4, shadow=0.55, outline=0.65)
    cv.over('#2a2a2a', rects([(0.2 + 0.11 * k, 0.80 + 0.02 * (k % 2), 0.25 + 0.11 * k, 0.808 + 0.02 * (k % 2)) for k in range(6)]) * 0.6)
    cv.mul(union(ring(0.14, 0.80, 0.025, 0.035, 0.008), ring(0.86, 0.80, 0.025, 0.035, 0.008)), 0.35)
    pot = union(ell(0.46, 0.63, 0.19, 0.15), rect(0.33, 0.43, 0.59, 0.60), ell(0.46, 0.43, 0.15, 0.045))
    cv.shape(pot, '#a8683a', bevel=0.04, gloss=0.35, shadow=0.55, outline=0.7)
    cv.shape(ell(0.46, 0.43, 0.125, 0.032), '#0c0a08', bevel=0.012, gloss=0.9, shadow=0, outline=0.5)
    cv.shape(union(line([(0.355, 0.44), (0.35, 0.53)], 0.026), ell(0.35, 0.545, 0.018)), '#0c0a08', bevel=0.01, gloss=0.9, shadow=0, outline=0.5)
    cv.add('#ffffff', ell(0.42, 0.425, 0.04, 0.008, soft=1.5) * 0.6)
    lump = union(ell(0.77, 0.715, 0.06, 0.042), ell(0.73, 0.73, 0.035, 0.03))
    cv.shape(lump, '#1e1814', bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
    cv.add('#8a7a6a', lines([[(0.745, 0.70), (0.76, 0.715)], [(0.775, 0.695), (0.79, 0.712)]], 0.006) * 0.5)
    return fin(cv, 'bronze')


@reg()
def hz_bow_drill_tooth_healer():
    cv = Canvas(8203)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#6a4a30', '#1a120a'))
    tex(cv, band(-1, 2), 9, 0.15)
    bowp = bez((0.08, 0.64), (0.40, 0.36), (0.84, 0.54), 30)
    th = union(line([(0.10, 0.63), (0.38, 0.555)], 0.012), line([(0.42, 0.575), (0.82, 0.535)], 0.012))
    cv.shape(th, '#7a3a1a', bevel=0.004, shadow=0.35, outline=0.55)
    cv.shape(rect(0.383, 0.20, 0.417, 0.80), '#c49458', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.65)
    cv.shape(union(line([(0.375, 0.545), (0.425, 0.565)], 0.014), line([(0.375, 0.575), (0.425, 0.595)], 0.014)), '#7a3a1a', bevel=0.004, shadow=0.2, outline=0.55)
    cv.shape(poly([(0.37, 0.79), (0.43, 0.79), (0.40, 0.91)]), '#8a9098', bevel=0.012, gloss=0.6, shadow=0.4, outline=0.65)
    cv.shape(rrect(0.31, 0.13, 0.49, 0.21, 0.03), '#e2d6b8', bevel=0.02, gloss=0.4, shadow=0.45, outline=0.65)
    cv.shape(ribbon(bowp, 0.035, 0.03), '#6a4422', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.65)
    tx, ty = 0.72, 0.75
    tooth = union(ells([(tx - 0.06, ty - 0.08, 0.05, 0.045), (tx + 0.06, ty - 0.08, 0.05, 0.045), (tx, ty - 0.09, 0.05, 0.045)]), rect(tx - 0.10, ty - 0.08, tx + 0.10, ty + 0.0),
                  poly([(tx - 0.10, ty - 0.01), (tx - 0.02, ty - 0.01), (tx - 0.06, ty + 0.15)]), poly([(tx + 0.02, ty - 0.01), (tx + 0.10, ty - 0.01), (tx + 0.07, ty + 0.15)]))
    cv.shape(tooth, '#f2ead6', bevel=0.03, gloss=0.6, shadow=0.55, outline=0.65)
    cv.shape(ell(tx + 0.01, ty - 0.085, 0.017), '#2a1a10', bevel=0.008, depth=-1.2, gloss=0, shadow=0, outline=0.4)
    return fin(cv, 'bronze')


@reg()
def hz_trepanation_hut():
    cv = Canvas(8204)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#5a3a24', '#1e1208'))
    tex(cv, band(-1, 2), 10, 0.18)
    sk = ell(0.45, 0.50, 0.27, 0.33)
    cv.shape(sk, rgrad(0.38, 0.38, 0.4, '#fbf6e8', '#c8bc9e'), bevel=0.09, gloss=0.4, shadow=0.6, outline=0.7, grad=0)
    zz = lambda pts: [(x + 0.008 * math.sin(i * 2.6), y + 0.008 * math.cos(i * 2.6)) for i, (x, y) in enumerate(pts)]
    sut = lines([zz([(0.45, 0.20 + 0.025 * i) for i in range(18)]), zz([(0.21 + 0.025 * i, 0.64 - 0.06 * math.sin(math.pi * i / 19)) for i in range(20)])], 0.006)
    cv.mul(sut * sk, 0.4)
    cv.shape(ring(0.55, 0.40, 0.068, 0.068, 0.018), '#fffaf0', bevel=0.006, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(ell(0.55, 0.40, 0.055), '#1a0e08', bevel=0.02, depth=-1.2, gloss=0, shadow=0, outline=0.5)
    fl = poly([(0.70, 0.80), (0.78, 0.70), (0.90, 0.72), (0.92, 0.84), (0.80, 0.90)])
    cv.shape(fl, '#8a8e94', bevel=0.02, gloss=0.6, shadow=0.5, outline=0.65)
    cv.mul(lines([[(0.78, 0.72), (0.82, 0.86)], [(0.86, 0.72), (0.86, 0.86)]], 0.006) * fl, 0.3)
    return fin(cv, 'bronze')


@reg(True)
def hz_shanidar_cave():
    cv = Canvas(8205)
    if ICON:
        cv.fill(vgrad('#5a7ac0', '#f2c890', 0.0, 0.60))
        K.hills(cv, 0.55, '#7a8aa8', 0.05)
        cv.shape(poly([(0.0, 1.0), (0.0, 0.70), (0.30, 0.64), (0.62, 0.70), (1.0, 0.62), (1.0, 1.0)]), vgrad('#6a9a4a', '#2a4a24', 0.62, 1.0), bevel=0.02, shadow=0.3, outline=0.5)
        rock = spline_poly([(0.06, 0.78), (0.08, 0.52), (0.17, 0.36), (0.30, 0.24), (0.46, 0.20), (0.56, 0.15), (0.74, 0.20), (0.90, 0.28), (0.97, 0.52), (0.93, 0.80)])
        cv.shape(rock, vgrad('#b8ae9a', '#6a5e4e', 0.15, 0.80), bevel=0.04, gloss=0.2, shadow=0.6, outline=0.75)
        stone_tex(cv, rock, 0.5, 10)
        cv.mul(lines([[(0.10, 0.40 + 0.07 * k), (0.95, 0.30 + 0.08 * k)] for k in range(4)] + [[(0.30, 0.26), (0.27, 0.40)], [(0.76, 0.22), (0.80, 0.36)]], 0.009) * rock, 0.35)
        cv.mul(ell(0.53, 0.48, 0.36, 0.07) * rock, 0.4)
        mouth = union(ell(0.53, 0.66, 0.30, 0.20) * band(-1, 0.78), rect(0.23, 0.66, 0.83, 0.78))
        cv.shape(mouth, '#1a120c', bevel=0.03, depth=-1.2, gloss=0, shadow=0, outline=0.6)
        cv.add('#ff9a3a', blur(mouth, 0.03) * mouth * 0.5)
        K.flame(cv, 0.53, 0.77, 0.11)
        cv.shape(poly([(0.0, 1.0), (0.0, 0.80), (0.25, 0.77), (0.80, 0.78), (1.0, 0.74), (1.0, 1.0)]), vgrad('#5a8a42', '#2a4a24', 0.76, 1.0), bevel=0.015, shadow=0.3, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # the mouth of the cave above the valley at dusk, a family tending an old man by the fire
    cv.fill(vgrad('#3a3474', '#f2a070', 0.08, 0.60))
    cv.add('#ffd0a0', rmask(0.80, 0.58, 0.6) ** 2 * 0.5)
    K.hills(cv, 0.44, '#7a6a98', 0.07, seed_scale=3)
    K.hills(cv, 0.52, '#5a5684', 0.06, seed_scale=4)
    K.hills(cv, 0.60, '#3e4664', 0.04, seed_scale=5)
    rv = ribbon(bez((0.30, 0.66), (0.80, 0.60), (1.30, 0.64), 30), 0.012, 0.03)
    cv.over('#f2b890', rv * 0.8)
    cv.over(vgrad('#3a4252', '#2a2a30', 0.62, 0.80), band(0.66, 0.80) * 0.8)
    mouth = union(ell(0.68, 0.66, 0.64, 0.52) * band(-1, 0.80), rect(0.04, 0.66, XMAX + 0.2, 0.80))
    rock = sub(band(-0.1, 1.1), mouth)
    cv.shape(rock, vgrad('#8a7a68', '#3a2c22', 0.0, 0.80), bevel=0.04, gloss=0.2, shadow=0.5, outline=0.6)
    stone_tex(cv, rock, 0.35, 8)
    cv.mul(lines([[(XMIN, 0.04 + 0.04 * k), (XMAX, 0.07 + 0.03 * k)] for k in range(4)], 0.004) * rock, 0.25)
    cv.over(vgrad('#4a3426', '#22160e', 0.78, 1.0), band(0.79, 1.02))
    fx, fy = 0.58, 0.95
    cv.add('#ff9a3a', rmask(fx, fy - 0.08, 0.75) ** 2 * 0.45)
    cv.shape(ells([(fx - 0.05, fy, 0.03, 0.012), (fx + 0.05, fy + 0.002, 0.03, 0.012), (fx, fy + 0.006, 0.035, 0.012)]), '#5a4a3a', bevel=0.004, shadow=0.3, outline=0.5)
    K.flame(cv, fx, fy, 0.13)
    # sleeping place strewn with flowers
    cv.shape(ell(-0.12, 0.965, 0.13, 0.03), '#5a6a34', bevel=0.006, shadow=0.3, outline=0.5)
    fl = [(-0.22 + 0.2 * cv.rng.random(), 0.945 + 0.03 * cv.rng.random(), 0.007, 0.006) for _ in range(26)]
    cv.over('#f2d030', ells(fl[:13]))
    cv.over('#5a7ae8', ells(fl[13:]))
    lit = ('#ffb060', 1, -0.1, 0.65)
    # one brings food from behind, the old man sits by the fire, another binds his leg
    o = P(cv, 0.03, 0.975, 0.46, 1, '#8a6440', '#c08a62', hand=(0.15, 0.62), robe=0.0, hairc='#4a3424', hat='hair', lit=lit)
    cv.shape(ell(0.155, 0.615, 0.024, 0.017), '#a8442a', bevel=0.006, gloss=0.4, shadow=0, outline=0.5)
    hand, m, hh = sitter(cv, 0.20, 0.975, 0.42, '#9a7448', skin='#c08a62', d=1, arm='down', hat='hair', hatc='#e2dcd0')
    beard(cv, hh, 1, '#e2dcd0', 1.0)
    rim(cv, m, lit[0], 1, -0.1, 0.6, 0.004)
    kneel(cv, 0.46, 0.985, 0.40, d=-1, body='#7a5634', legs='#6a4a2e', skin='#c08a62', hair='#3a2a1c', arm=(35, 15), rim='#ffb060')
    cv.shape(union(line([(0.33, 0.885), (0.37, 0.90)], 0.016), line([(0.335, 0.905), (0.365, 0.88)], 0.012)), '#e8d498', bevel=0.004, shadow=0.2, outline=0.5)
    hand, m2, hh2 = sitter(cv, 0.80, 0.975, 0.30, '#7a5634', skin='#c08a62', d=-1, arm='fwd', hat='hair', hatc='#3a2a1c')
    rim(cv, m2, '#ffb060', -1, -0.1, 0.6, 0.004)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_calendar_priests_house():
    cv = Canvas(8206)
    cv.fill(vgrad('#1e2458', '#f29a5a', 0.0, 0.70))
    cv.add('#ffd8a0', rmask(0.78, 0.66, 0.5) ** 2 * 0.5)
    cm = sub(ell(0.76, 0.40, 0.075), ell(0.735, 0.375, 0.07))
    cv.glow(cm, '#fff0c0', 0.03, 0.6)
    cv.shape(cm, '#fff6d8', bevel=0.006, gloss=0.4, shadow=0, outline=0.3)
    cv.glow(ell(0.60, 0.20, 0.012), '#fff6e0', 0.03, 0.9)
    cv.add('#ffffff', star(0.60, 0.20, 0.035, 4, 0.2, rot=0.0))
    cv.over('#2a1e18', band(0.84, 1.02))
    hs = rect(0.10, 0.52, 0.66, 0.88)
    cv.shape(hs, vgrad('#d8a066', '#9a6a3e', 0.52, 0.88), bevel=0.02, gloss=0.2, shadow=0.5, outline=0.7)
    bricks(cv, hs, 0.10, 0.66, 0.52, 0.88, 0.06, 0.03, '#6a4224', 0.35, 0.003)
    cv.shape(rects([(x, 0.495, x + 0.05, 0.525) for x in np.arange(0.10, 0.62, 0.09)]), '#c89058', bevel=0.006, shadow=0.3, outline=0.6)
    cv.shape(union(rect(0.30, 0.68, 0.42, 0.88), ell(0.36, 0.68, 0.06)), '#2a1a12', bevel=0.006, shadow=0, gloss=0, outline=0.5)
    cv.shape(poly([(0.66, 0.88), (0.66, 0.70), (0.84, 0.88)]), '#b07a48', bevel=0.012, shadow=0.4, outline=0.65)
    cv.mul(lines([[(0.66 + 0.03 * k, 0.70 + 0.03 * k), (0.69 + 0.03 * k, 0.70 + 0.03 * k)] for k in range(6)], 0.005), 0.3)
    p = P(cv, 0.44, 0.52, 0.30, 1, '#f2eee2', 'tan', hand=(0.62, 0.33), robe=0.0, hat='skull', hatc='#2a2030', sash='#c8a050')
    rim(cv, p['body'], '#ffc890', 1, 0.0, 0.6, 0.006)
    return fin(cv, 'bronze')


@reg()
def hz_parapegma_stone():
    cv = Canvas(8207)
    cv.fill(rgrad(0.5, 0.42, 0.8, '#2a3a6a', '#0a1028'))
    starfield(cv, 40, 0.7, big=0)
    slab = poly([(0.30, 0.14), (0.62, 0.12), (0.66, 0.20), (0.63, 0.28), (0.72, 0.34), (0.74, 0.90), (0.30, 0.90)])
    cv.shape(slab, hgrad('#f2efe8', '#bab4a8', 0.30, 0.74), bevel=0.025, gloss=0.3, shadow=0.6, outline=0.7, grad=0.1)
    stone_tex(cv, slab, 0.2, 18)
    ys = np.arange(0.22, 0.86, 0.064)
    for y in ys:
        cv.shape(ell(0.41, y, 0.02), '#2e2e34', bevel=0.008, depth=-1.2, gloss=0, shadow=0, outline=0.4)
    for i in (1, 3, 4, 7, 9):
        if i < len(ys):
            sm = star(0.53, ys[i], 0.026, 5, 0.45)
            cv.shape(sm, '#e8c050', bevel=0.006, gloss=0.6, shadow=0, outline=0.45)
            cv.over('#5a5650', line([(0.58, ys[i]), (0.68, ys[i] - 0.004)], 0.007) * 0.6)
    py = ys[5]
    cv.shape(line([(0.41, py), (0.30, py + 0.06)], 0.032), '#9a6230', bevel=0.012, gloss=0.4, shadow=0.5, outline=0.65)
    cv.shape(ell(0.30, py + 0.06, 0.024, 0.02), '#b87a40', bevel=0.01, gloss=0.4, shadow=0, outline=0.6)
    return fin(cv, 'bronze')


@reg()
def hz_calendar_stave_carver():
    cv = Canvas(8208)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3a5a6a', '#0e1a20'))
    cx, cy, ang = 0.50, 0.50, 35
    st = rrect(cx - 0.50, cy - 0.075, cx + 0.50, cy + 0.075, 0.03)
    cv.shape(rot(st, ang, cx, cy), '#e6cc94', bevel=0.03, gloss=0.4, shadow=0.6, outline=0.7)
    marks = Z()
    nt = [[(x, cy - 0.075), (x + 0.012, cy - 0.05), (x + 0.024, cy - 0.075)] for x in np.arange(cx - 0.44, cx + 0.44, 0.04)]
    marks = union(marks, polys(nt))
    gl = []
    for k, x in enumerate(np.arange(cx - 0.30, cx + 0.32, 0.075)):
        gl.append([(x, cy - 0.03), (x, cy + 0.045)])
        if k % 3 == 0:
            gl.append([(x, cy - 0.01), (x + 0.02, cy - 0.03)])
        elif k % 3 == 1:
            gl.append([(x, cy + 0.01), (x - 0.02, cy + 0.03)])
        else:
            gl.append([(x - 0.018, cy - 0.025), (x + 0.018, cy - 0.005)])
    marks = union(marks, lines(gl, 0.011))
    sun = union(ring(cx - 0.40, cy + 0.005, 0.03, 0.03, 0.01), lines([[(cx - 0.40 + 0.035 * math.cos(a), cy + 0.005 + 0.035 * math.sin(a)), (cx - 0.40 + 0.05 * math.cos(a), cy + 0.005 + 0.05 * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.008))
    moon = sub(ell(cx + 0.40, cy + 0.005, 0.035), ell(cx + 0.415, cy - 0.005, 0.03))
    marks = rot(union(marks, sun, moon), ang, cx, cy)
    cv.mul(marks, 0.6)
    engrave(cv, marks, 0.35)
    kn = rot(union(poly([(0.60, 0.84), (0.80, 0.80), (0.60, 0.80)]), rrect(0.78, 0.785, 0.92, 0.825, 0.015)), -8, 0.75, 0.81)
    cv.shape(kn * band(-1, 0.80 + 0.0) + kn * 0, '#c0c8d0', bevel=0.006, gloss=0.7, shadow=0.4, outline=0.6)
    cv.shape(rot(rrect(0.78, 0.785, 0.92, 0.825, 0.015), -8, 0.75, 0.81), '#6a4024', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rot(poly([(0.60, 0.805), (0.79, 0.79), (0.79, 0.82)]), -8, 0.75, 0.81), '#c8d0d8', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.6)
    return fin(cv, 'bronze')


@reg()
def hz_almanac_office():
    cv = Canvas(8209)
    cv.fill(hgrad('#8a5a34', '#5a3a20', 0.0, 1.0))
    cv.img = np.clip(cv.img * (0.85 + 0.3 * noise(cv.rng, 20, 3)[..., None]), 0, 1)
    cv.mul(lines([[(x, -0.1), (x, 1.1)] for x in (0.17, 0.36, 0.55, 0.74, 0.93)], 0.008), 0.45)
    cv.shape(lines([[(0.5, 0.11), (0.32, 0.24)], [(0.5, 0.11), (0.68, 0.24)]], 0.006), '#d8c8a0', bevel=0, shadow=0.4, outline=0.5)
    cv.shape(ell(0.5, 0.105, 0.02), '#3a3a40', bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6)
    pg = rr(0.5, 0.56, 0.48, 0.66, -3, 0.01)
    cv.shape(rr(0.512, 0.565, 0.48, 0.66, -3, 0.01), '#d8ccb0', bevel=0.006, shadow=0.6, outline=0.6)
    cv.shape(pg, vgrad('#f6eed6', '#e2d4b2', 0.23, 0.89), bevel=0.012, gloss=0.1, shadow=0.2, outline=0.6)
    cv.over('#c0302a', rr(0.5, 0.275, 0.40, 0.035, -3) * 0.9)
    cx, cy, r = 0.5, 0.50, 0.125
    wh = union(ring(cx, cy, r, r, 0.012), ring(cx, cy, r * 0.48, r * 0.48, 0.01),
               lines([[(cx + r * 0.48 * math.cos(a), cy + r * 0.48 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.007))
    cv.over('#1a1410', wh * 0.95)
    cv.over('#c0302a', ell(cx, cy, r * 0.22) * 0.9)
    cv.over('#1a1410', union(sub(ell(0.345, 0.345, 0.032), ell(0.36, 0.335, 0.028)), ring(0.655, 0.345, 0.02, 0.02, 0.008),
                             lines([[(0.655 + 0.026 * math.cos(a), 0.345 + 0.026 * math.sin(a)), (0.655 + 0.04 * math.cos(a), 0.345 + 0.04 * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.006)))
    writing(cv, 0.31, 0.69, 0.69, 0.84, 4, '#2a2018', 0.009, 0.85)
    cv.over('#c0302a', rects([(0.29, 0.685 + 0.05 * k, 0.305, 0.70 + 0.05 * k) for k in range(4)]) * 0.9)
    return fin(cv, 'bronze')


def ridge_y(x):
    return 0.53 - 0.035 * math.exp(-((x - 0.5) / 0.45) ** 2)


@reg(True)
def hz_chankillo():
    cv = Canvas(8210)
    if ICON:
        cv.fill(vgrad('#3a3a8a', '#ffb070', 0.0, 0.64))
        sx, sy = 0.533, 0.50
        cv.add('#ffe0a0', rmask(sx, sy, 0.55) ** 2 * 0.75)
        K.rays(cv, sx, sy, col='#fff0c0', n=14, strength=0.3, length=0.6)
        cv.shape(ell(sx, sy, 0.075), rgrad(sx, sy, 0.08, '#fffbe8', '#ffd060'), bevel=0.01, gloss=0.3, shadow=0, outline=0.2, grad=0)
        rp = [(x, 0.66 - 0.04 * math.exp(-((x - 0.5) / 0.5) ** 2)) for x in np.linspace(-0.05, 1.05, 30)]
        cv.shape(poly(rp + [(1.05, 1.05), (-0.05, 1.05)]), vgrad('#c8905a', '#6a4426', 0.60, 1.0), bevel=0.012, shadow=0.3, outline=0.6)
        tw = []
        for i in range(13):
            x = 0.12 + i * 0.0635
            yb = 0.66 - 0.04 * math.exp(-((x - 0.5) / 0.5) ** 2)
            tw.append((x - 0.018, yb - 0.15, x + 0.018, yb + 0.01))
        cv.shape(rects(tw), '#7a5236', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.7)
        cv.add('#ffd890', rects([(a, b, a + 0.007, d) for (a, b, c, d) in tw]) * 0.45)
        cv.over('#e8b070', poly([(0.0, 0.82), (0.5, 0.78), (1.0, 0.84), (1.0, 1.0), (0.0, 1.0)]) * 0.6)
        return fin(cv, 'gold', 'gold')
    # dawn in the coastal desert of Peru: the sun breaks above the ridge between two of the thirteen towers
    cv.fill(vgrad('#2e2e78', '#ffb880', 0.0, 0.52))
    cv.add('#ffc8a0', rmask(0.535, 0.52, 0.8) ** 2 * 0.5)
    sx, sy = 0.524, 0.472
    K.rays(cv, sx, sy, col='#fff0c0', n=18, strength=0.18, length=0.9)
    cv.add('#fff0c0', rmask(sx, sy, 0.25) ** 2 * 0.8)
    cv.over('#fffbe8', ell(sx, sy, 0.03, soft=1.5))
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 60)
    rp = [(x, ridge_y(x) + 0.006 * math.sin(x * 23)) for x in xs]
    cv.shape(poly(rp + [(XMAX + 0.05, 0.70), (XMIN - 0.05, 0.70)]), vgrad('#a06a48', '#6a4430', 0.48, 0.70), bevel=0.006, shadow=0, outline=0.5)
    tw = []
    for i in range(13):
        x = 0.08 + i * 0.0683
        yb = ridge_y(x)
        tw.append((x - 0.016, yb - 0.06, x + 0.016, yb + 0.004))
    cv.shape(rects(tw), '#7a5038', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.55)
    cv.add('#ffd8a0', rects([(a, b, a + 0.004, d) for (a, b, c, d) in tw]) * 0.5)
    K.land(cv, '#d8a868', 0.60, haze_col='#f6c89a', haze=0.5, rough=0.35)
    cv.over(vgrad('#c89058', '#e0b070', 0.60, 0.70), poly(rp + [(XMAX + 0.05, 0.62), (XMIN - 0.05, 0.62)]) * band(0.0, 0.62) * 0.0)
    for k in range(5):
        y = 0.68 + 0.06 * k
        cv.over('#b88050', ribbon([(x, y + 0.012 * math.sin(x * 4 + k)) for x in np.linspace(XMIN, XMAX, 30)], 0.004, 0.004) * 0.35)
    # the observation platform and the astronomer
    plat = poly([(XMIN - 0.1, 0.80), (0.30, 0.80), (0.34, 1.02), (XMIN - 0.1, 1.02)])
    cv.shape(plat, vgrad('#b8885a', '#7a5434', 0.80, 1.0), bevel=0.01, shadow=0.45, outline=0.6)
    bricks(cv, plat * band(0.815, 1.02), XMIN, 0.34, 0.815, 1.02, 0.07, 0.04, '#5a3a24', 0.4, 0.003)
    cv.shape(band(0.79, 0.815) * rect(XMIN - 0.1, 0.0, 0.31, 1.0), '#caa070', bevel=0.004, shadow=0.2, outline=0.5)
    lit = ('#ffe0a0', 1, -0.2, 0.6)
    a = P(cv, 0.10, 0.80, 0.42, 1, '#c8402a', 'tan', hand=(0.30, 0.50), robe=0.35, legc='#8a5a3a', hat='hair', hatc='#1a1410', lit=lit)
    cv.over('#f2e6c8', a['body'] * union(band(0.56, 0.575), band(0.60, 0.615), band(0.64, 0.655)) * 0.9)
    cv.over('#2a2a6a', a['body'] * band(0.585, 0.595) * 0.8)
    cv.over('#e8b030', line([(a['head'][0] - 0.03, a['head'][1] - 0.012), (a['head'][0] + 0.03, a['head'][1] - 0.012)], 0.008))
    # farmers with digging sticks and baskets wait below
    for (x, s, d, cl, kind) in ((0.62, 0.34, -1, '#e8dcc0', 'stick'), (0.78, 0.33, -1, '#8a5a3a', 'basket'), (0.95, 0.35, -1, '#d8c8a0', 'stick'), (1.12, 0.26, -1, '#a8603a', 'basket')):
        f = P(cv, x, 0.96, s, d, cl, 'tan', robe=0.32, legc='#6a4a30', hat='hair', hatc='#1a1410', hand=(x - 0.06 * s / 0.34, 0.96 - s * 0.5), lit=lit)
        hx, hy = f['hand']
        if kind == 'stick':
            cv.shape(line([(hx + 0.02, hy - 0.12), (hx - 0.03, 0.965)], 0.008), '#6a4422', bevel=0.003, shadow=0.3, outline=0.5)
        else:
            cv.shape(union(ell(hx, hy + 0.03, 0.04 * s / 0.33, 0.035 * s / 0.33) * band(hy + 0.015, 2), rect(hx - 0.04 * s / 0.33, hy + 0.01, hx + 0.04 * s / 0.33, hy + 0.035)),
                     '#c8a050', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.55)
    return fin(cv, 'gold', 'gold')


def easter_table(cv, cx, cy, r, ink='#2a1e18', ol=0.4, w=None):
    """Bede-style circular table: concentric rings in red and blue, cut into segments, small circles at the rim."""
    w = w or max(0.003, r * 0.06)
    rings = [ring(cx, cy, r * f, r * f, w) for f in (1.0, 0.78, 0.56, 0.34)]
    cv.over('#b8302a', union(rings[0], rings[2]) * 0.9)
    cv.over('#2a4ab0', union(rings[1], rings[3]) * 0.9)
    sp = lines([[(cx + r * 0.34 * math.cos(a), cy + r * 0.34 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 19, endpoint=False)], w * 0.6)
    cv.over(ink, sp * 0.7)
    cv.over('#b8302a', union(*[ring(cx + r * 1.12 * math.cos(a), cy + r * 1.12 * math.sin(a), r * 0.1, r * 0.1, w * 0.8) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]) * 0.8)
    cv.over('#2a4ab0', ell(cx, cy, r * 0.14) * 0.8)


@reg(True)
def hz_reckoning_of_time():
    cv = Canvas(8211)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#7a7e84', '#26282c'))
        bricks(cv, band(-1, 2), 0.0, 1.0, 0.0, 1.0, 0.25, 0.12, '#1e2024', 0.4, 0.006)
        cv.shape(poly([(0.04, 0.33), (0.50, 0.37), (0.96, 0.33), (0.97, 0.88), (0.50, 0.92), (0.03, 0.88)]), '#6a1a1a', bevel=0.012, shadow=0.6, outline=0.7)
        L = poly([(0.08, 0.345), (0.50, 0.385), (0.50, 0.89), (0.06, 0.86)])
        Rp = poly([(0.50, 0.385), (0.92, 0.345), (0.94, 0.86), (0.50, 0.89)])
        cv.shape(union(L, Rp), vgrad('#f8f0da', '#e0d2ae', 0.35, 0.89), bevel=0.015, depth=0.8, gloss=0.1, shadow=0.2, outline=0.55)
        cv.mul(np.clip(1 - np.abs(XN - 0.5) / 0.05, 0, 1) * union(L, Rp), 0.35)
        writing(cv, 0.13, 0.45, 0.44, 0.80, 6, '#2a2018', 0.009, 0.85)
        cv.over('#b8302a', rect(0.12, 0.42, 0.19, 0.50))
        easter_table(cv, 0.72, 0.615, 0.145, w=0.013)
        q = lens((0.30, 0.95), (0.70, 0.22), 0.045, skew=-0.6)
        cv.shape(q, '#fbfbf6', bevel=0.012, gloss=0.5, shadow=0.55, outline=0.6)
        cv.mul(lines([[(0.30 + 0.4 * t, 0.95 - 0.73 * t), (0.30 + 0.4 * t + 0.03, 0.95 - 0.73 * t + 0.0)] for t in np.linspace(0.3, 0.9, 8)], 0.004) * q, 0.2)
        cv.shape(line([(0.30, 0.95), (0.48, 0.62)], 0.008), '#d8cca8', bevel=0, shadow=0, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # the scriptorium at Jarrow: the old monk writes the great table of Easter dates
    cv.fill(vgrad('#7a7a78', '#4a4a4c'))
    bricks(cv, band(-1, 0.80), XMIN, XMAX, 0.0, 0.80, 0.16, 0.08, '#2e2e30', 0.35, 0.004)
    stone_tex(cv, band(-1, 0.8), 0.25, 10)
    wx0, wx1, wy0, wy1 = 0.50, 0.68, 0.10, 0.58
    win = union(rect(wx0, wy0 + 0.09, wx1, wy1), ell((wx0 + wx1) / 2, wy0 + 0.09, (wx1 - wx0) / 2, 0.09) * band(-1, wy0 + 0.09))
    cv.shape(union(rect(wx0 - 0.03, wy0 + 0.09, wx1 + 0.03, wy1 + 0.03), ell((wx0 + wx1) / 2, wy0 + 0.09, (wx1 - wx0) / 2 + 0.03, 0.12) * band(-1, wy0 + 0.09)),
             '#9a9a96', bevel=0.015, depth=-1.0, gloss=0.1, shadow=0, outline=0.5)
    cv.over(vgrad('#8a96a8', '#c8ccd0', wy0, 0.40), win)
    cv.over('#4a5058', win * band(0.40, 0.43))
    cv.over(vgrad('#8a9098', '#5a626c', 0.43, wy1), win * band(0.43, 1))
    cv.add('#e8eef4', win * lines([[(wx0, 0.46 + 0.03 * k), (wx1, 0.45 + 0.03 * k)] for k in range(4)], 0.003) * 0.4)
    cv.add('#f6f6ee', ell(0.63, 0.20, 0.022) * win)
    cv.add('#c8d0dc', rmask(0.60, 0.40, 0.4) ** 2 * 0.25)
    persp_floor(cv, 0.80, 0.5, 0.40, '#8a8a84', '#6a6a66', a=2.5, b=2.5, grout='#3a3a3a')
    # the old monk at his sloping desk
    lit = ('#e8eef8', 1, -0.3, 0.45)
    mk = seated_upper(cv, 0.14, 0.42, 0.56, 1, '#1e1c22', SK['pale'], hat='hair', hatc='#d8d4cc')
    rim(cv, mk['body'], lit[0], 1, -0.3, 0.45, 0.005)
    cv.shape(rect(0.24, 0.62, 0.27, 0.92), '#5a3a22', bevel=0.004, shadow=0.3, outline=0.5)
    desk = poly([(0.22, 0.60), (0.46, 0.53), (0.49, 0.62), (0.25, 0.70)])
    cv.shape(desk, '#6a4428', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
    pg = poly([(0.25, 0.60), (0.45, 0.545), (0.47, 0.61), (0.27, 0.675)])
    cv.shape(pg, '#f4ead0', bevel=0.004, gloss=0.1, shadow=0.2, outline=0.5)
    easter_table(cv, 0.36, 0.61, 0.045, w=0.003)
    cv.shape(line(mk['hand'] and [mk['hand'], (mk['hand'][0] + 0.03, mk['hand'][1] - 0.06)] or [(0.3, 0.6), (0.32, 0.55)], 0.004), '#f6f2e8', bevel=0, shadow=0, outline=0.4)
    cv.shape(rect(0.455, 0.47, 0.47, 0.535), '#efe6cc', bevel=0.003, shadow=0.2, outline=0.5)
    K.flame(cv, 0.4625, 0.47, 0.03)
    warm(cv, 0.46, 0.46, 0.25, '#ffb050', 0.3)
    # young monks counting on their fingers
    for (x, s, h1, h2) in ((0.84, 0.50, (0.78, 0.56), (0.80, 0.58)), (1.02, 0.47, (0.96, 0.58), (0.985, 0.60)), (0.70, 0.42, (0.66, 0.66), (0.68, 0.68))):
        y = P(cv, x, 0.97, s, -1, '#24222a', 'pale', hat='hair', hatc='#7a5a3a', hand=h1, hand2=h2, robe=0.0, lit=lit)
        cv.shape(lines([[h1, (h1[0] - 0.004, h1[1] - 0.025)], [(h1[0] + 0.006, h1[1]), (h1[0] + 0.004, h1[1] - 0.022)]], 0.004), SK['pale'], bevel=0, shadow=0, outline=0.4)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_gamelan_forge():
    cv = Canvas(8212)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#4a1a10', '#140604'))
    posts = rects([(0.10, 0.20, 0.18, 0.90), (0.82, 0.20, 0.90, 0.90)])
    cv.shape(posts, '#b02a1a', bevel=0.02, gloss=0.4, shadow=0.55, outline=0.7)
    beam = union(rect(0.06, 0.14, 0.94, 0.22), ell(0.07, 0.15, 0.05, 0.05), ell(0.93, 0.15, 0.05, 0.05))
    cv.shape(beam, '#b82e1c', bevel=0.02, gloss=0.4, shadow=0.55, outline=0.7)
    cv.over('#f0c040', union(rect(0.06, 0.205, 0.94, 0.215), rect(0.06, 0.145, 0.94, 0.155), rects([(0.13, 0.24, 0.15, 0.86), (0.85, 0.24, 0.87, 0.86)])) * 0.9)
    cv.shape(union(ring(0.07, 0.15, 0.03, 0.03, 0.012), ring(0.93, 0.15, 0.03, 0.03, 0.012)), '#f0c040', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(lines([[(0.40, 0.22), (0.44, 0.33)], [(0.60, 0.22), (0.56, 0.33)]], 0.01), '#2a1a10', bevel=0, shadow=0.3, outline=0.4)
    g = ell(0.5, 0.56, 0.255)
    cv.shape(g, rgrad(0.42, 0.46, 0.34, '#f8d880', '#8a5a1c'), bevel=0.04, gloss=0.6, shadow=0.6, outline=0.7, grad=0)
    cv.mul(ring(0.5, 0.56, 0.20, 0.20, 0.012), 0.3)
    cv.add('#fff0b0', arc(0.5, 0.56, 0.16, 0.16, 200, 260, 0.01) * 0.4)
    cv.shape(ell(0.5, 0.56, 0.075), rgrad(0.47, 0.53, 0.09, '#fff2b0', '#a8701c'), bevel=0.05, depth=1.5, gloss=0.9, shadow=0.4, outline=0.6, grad=0)
    cv.shape(line([(0.30, 0.90), (0.70, 0.86)], 0.022), '#6a4024', bevel=0.006, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(ell(0.27, 0.90, 0.055, 0.045), '#8a1a1a', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.65)
    cv.mul(lines([[(0.24, 0.875), (0.30, 0.92)], [(0.25, 0.92), (0.30, 0.875)]], 0.005), 0.35)
    return fin(cv, 'bronze')


@reg()
def hz_organ_builders_workshop():
    cv = Canvas(8213)
    cv.fill(rgrad(0.5, 0.40, 0.8, '#4a3424', '#140c06'))
    for i in range(9):
        x = 0.5 + (i - 4) * 0.08
        h = 0.52 - 0.055 * abs(i - 4)
        top, foot = 0.60 - h, 0.60
        body = union(rect(x - 0.028, top, x + 0.028, foot), ell(x, top, 0.028, 0.008))
        cv.shape(body, hgrad('#f6f8fa', '#7a8490', x - 0.028, x + 0.028), bevel=0.012, gloss=0.8, shadow=0.45, outline=0.65)
        cv.shape(poly([(x - 0.028, foot - 0.005), (x + 0.028, foot - 0.005), (x + 0.008, 0.66), (x - 0.008, 0.66)]), hgrad('#e8ecf0', '#6a7480', x - 0.028, x + 0.028), bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
        cv.shape(poly([(x - 0.018, foot - 0.07), (x + 0.018, foot - 0.07), (x + 0.018, foot - 0.05), (x, foot - 0.04), (x - 0.018, foot - 0.05)]), '#2a2a30', bevel=0.003, shadow=0, gloss=0, outline=0.3)
    case = rect(0.12, 0.63, 0.88, 0.90)
    cv.shape(case, vgrad('#7a4a28', '#3a2010', 0.63, 0.90), bevel=0.02, gloss=0.4, shadow=0.55, outline=0.7)
    cv.shape(rect(0.10, 0.61, 0.90, 0.645), '#8a5a30', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    cv.over('#e8b840', union(rect(0.10, 0.638, 0.90, 0.645), arc(0.35, 0.77, 0.10, 0.05, 180, 360, 0.008), arc(0.65, 0.77, 0.10, 0.05, 180, 360, 0.008)) * 0.9)
    cv.shape(union(rect(0.22, 0.86, 0.25, 0.94), rr(0.235, 0.855, 0.10, 0.03, 0, 0.006)), '#7a7e86', bevel=0.006, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(poly([(0.66, 0.94), (0.80, 0.88), (0.82, 0.92), (0.68, 0.96)]), '#e8b840', bevel=0.01, gloss=0.7, shadow=0.45, outline=0.65)
    return fin(cv, 'bronze')


def harpsichord(cv, x0, y0, L, D, lift=0.30, case='#141418', trim='#e8c050', lid='#9ab88a', board='#e8d4a0', legs=True, ol=0.65, rng=None):
    """Wing-shaped harpsichord in a 3/4 view from the front: plan (u along the length, w across) projected to the
    picture; the lid is hinged on the spine and raised, its painted inside facing the viewer."""
    X_ = lambda u, w: x0 + L * u + D * 0.45 * w
    Y_ = lambda u, w: y0 - L * 0.06 * u + D * w
    plan = [(0, 0), (1.0, 0), (1.0, 0.16)] + [(1.0 - 0.75 * t, 0.16 + 0.84 * math.sin(t * math.pi / 2) ** 1.3) for t in np.linspace(0.05, 1.0, 14)] + [(0.0, 1.0)]
    top = [(X_(u, w), Y_(u, w)) for (u, w) in plan]
    h = D * 0.55
    if legs:
        lg = lines([[(X_(u, w), Y_(u, w) + h), (X_(u, w), Y_(u, w) + h + D * 0.9)] for (u, w) in ((0.05, 0.95), (0.6, 0.8), (0.95, 0.2), (0.05, 0.1))], max(0.003, D * 0.08))
        cv.shape(lg, case, bevel=0.003, gloss=0.4, shadow=0.3, outline=ol)
    side = union(*[poly([(x, y + h * t) for (x, y) in top]) for t in (0.0, 0.33, 0.66, 1.0)])
    cv.shape(side, case, bevel=0.006, gloss=0.5, shadow=0.45, outline=ol)
    cv.over(trim, union(*[line([(x, y + h * 0.15) for (x, y) in top[3:]], max(0.002, D * 0.03))]) * 0.85)
    lidpts = [(X_(u, 0) - D * 0.10 * w, Y_(u, 0) - D * lift * 4.0 * w) for (u, w) in plan]
    lm = poly(lidpts)
    cv.shape(lm, lid, bevel=0.006, gloss=0.2, shadow=0.35, outline=ol)
    if rng is not None:
        fl = []
        for _ in range(26):
            u, w = 0.1 + 0.8 * rng.random(), 0.15 + 0.6 * rng.random()
            if w > 0.16 + 0.84 * max(0.0, 1 - (u - 0.25) / 0.75) + 0.0 and u > 0.25:
                continue
            fl.append((X_(u, 0) - D * 0.10 * w, Y_(u, 0) - D * lift * 4.0 * w, D * 0.06, D * 0.05))
        cv.over('#d8506a', ells(fl[::2]) * lm)
        cv.over('#f0d050', ells(fl[1::2]) * lm)
        cv.over('#3a6a3a', ells([(a + D * 0.05, b + D * 0.04, c * 0.8, d * 0.5) for (a, b, c, d) in fl]) * lm * 0.7)
    edge = [(X_(u, 0) - D * 0.10 * w * 0.9, Y_(u, 0) - D * lift * 4.0 * w * 0.9) for (u, w) in plan[2:-1]]
    if len(edge) > 1:
        cv.over(trim, line(edge, max(0.003, D * 0.12)) * lm * 0.8)
        cv.over('#2a2a2a', lines(dashed(edge, D * 0.08, D * 0.05), max(0.002, D * 0.04)) * lm * 0.7)
    sb = poly([(X_(u * 0.98 + 0.01, w * 0.9 + 0.05), Y_(u * 0.98 + 0.01, w * 0.9 + 0.05)) for (u, w) in plan])
    cv.shape(sb, board, bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    cv.over('#8a6a3a', lines([[(X_(0.12, w), Y_(0.12, w)), (X_(0.95, w * 0.2), Y_(0.95, w * 0.2))] for w in np.linspace(0.1, 0.8, 7)], max(0.0015, D * 0.012)) * sb * 0.6)
    kb = poly([(X_(0, 0.05), Y_(0, 0.05)), (X_(0, 0.95), Y_(0, 0.95)), (X_(0, 0.95) - D * 0.35, Y_(0, 0.95) + D * 0.05), (X_(0, 0.05) - D * 0.35, Y_(0, 0.05) + D * 0.05)])
    cv.shape(kb, '#f4f0e4', bevel=0.003, gloss=0.4, shadow=0.3, outline=ol)
    cv.over('#141414', lines([[(X_(0, w) - D * 0.05, Y_(0, w) + D * 0.01), (X_(0, w) - D * 0.22, Y_(0, w) + D * 0.035)] for w in np.linspace(0.12, 0.88, 9)], max(0.0015, D * 0.035)) * kb)
    return lm


@reg()
def hz_harpsichord_workshop():
    cv = Canvas(8214)
    cv.fill(rgrad(0.5, 0.40, 0.8, '#e2e6d0', '#7a8a6a'))
    harpsichord(cv, 0.14, 0.58, 0.70, 0.18, lift=0.42, rng=cv.rng)
    return fin(cv, 'bronze')


@reg()
def hz_piano_manufactory():
    cv = Canvas(8215)
    cv.fill(rgrad(0.5, 0.40, 0.8, '#8a96a4', '#2a323c'))
    cv.mul(lines([[(x, -0.1), (x, 1.1)] for x in np.arange(0.0, 1.0, 0.12)], 0.006), 0.2)
    case = rect(0.18, 0.16, 0.82, 0.86)
    cv.shape(case, hgrad('#6a2c1a', '#2a0e06', 0.18, 0.82), bevel=0.025, gloss=0.6, shadow=0.6, outline=0.75)
    cv.shape(rect(0.15, 0.13, 0.85, 0.18), '#5a2414', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.65)
    cv.shape(rect(0.25, 0.22, 0.75, 0.48), '#c8a050', bevel=0.012, depth=-0.8, gloss=0.2, shadow=0, outline=0.55)
    cv.over('#6a2c1a', union(*[ring(0.5 + 0.12 * k, 0.35, 0.05, 0.08, 0.01) for k in (-1, 0, 1)]) * rect(0.25, 0.22, 0.75, 0.48) * 0.8)
    cv.shape(rect(0.14, 0.54, 0.86, 0.60), '#4a1c0e', bevel=0.012, gloss=0.6, shadow=0.4, outline=0.65)
    kb = rect(0.18, 0.60, 0.82, 0.68)
    cv.shape(kb, '#f6f0e0', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.6)
    cv.over('#8a8478', lines([[(x, 0.60), (x, 0.68)] for x in np.arange(0.18, 0.82, 0.032)], 0.003) * kb * 0.6)
    bk = []
    for i, x in enumerate(np.arange(0.18 + 0.032, 0.82, 0.032)):
        if i % 7 in (2, 6):
            continue
        bk.append((x - 0.009, 0.60, x + 0.009, 0.648))
    cv.shape(rects(bk), '#141414', bevel=0.003, gloss=0.5, shadow=0, outline=0.4)
    cv.shape(rects([(0.22, 0.68, 0.27, 0.86), (0.73, 0.68, 0.78, 0.86)]), '#3a160a', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    for sx in (-1, 1):
        x = 0.5 + sx * 0.24
        cv.shape(line([(0.5 + sx * 0.32, 0.38), (x, 0.40)], 0.012), '#e8b840', bevel=0.004, gloss=0.7, shadow=0.3, outline=0.55)
        cv.shape(ell(x, 0.40, 0.03, 0.012), '#f0c050', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.55)
        cv.shape(rect(x - 0.012, 0.30, x + 0.012, 0.395), '#f8f4e8', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.55)
        K.flame(cv, x, 0.30, 0.05)
    return fin(cv, 'steel')


def violin(cv, cx, cy, L, ang=0.0, col='#c8641e', ol=0.6, strings=True):
    """Violin from the front; L = body length, (cx, cy) = body centre, rotated ang degrees counter-clockwise."""
    Rm = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    body = union(ell(cx, cy - 0.24 * L, 0.17 * L, 0.19 * L), ell(cx, cy + 0.22 * L, 0.21 * L, 0.25 * L),
                 sub(rect(cx - 0.15 * L, cy - 0.14 * L, cx + 0.15 * L, cy + 0.08 * L),
                     union(ell(cx - 0.21 * L, cy - 0.03 * L, 0.09 * L, 0.10 * L), ell(cx + 0.21 * L, cy - 0.03 * L, 0.09 * L, 0.10 * L))))
    nk = union(rect(cx - 0.035 * L, cy - 0.92 * L, cx + 0.035 * L, cy - 0.40 * L), ell(cx, cy - 1.0 * L, 0.055 * L, 0.065 * L),
               rect(cx - 0.045 * L, cy - 0.97 * L, cx + 0.045 * L, cy - 0.86 * L))
    bw = max(0.003, 0.05 * L)
    cv.shape(Rm(nk), darken(col, 0.12), bevel=bw * 0.5, gloss=0.5, shadow=0.4, outline=ol)
    cv.shape(Rm(body), rgrad(cx - 0.06 * L, cy - 0.12 * L, 0.55 * L, lighten(col, 0.3), darken(col, 0.4)), bevel=bw, gloss=0.75, shadow=0.5, outline=ol, grad=0)
    cv.over('#1a0e06', Rm(ring(cx, cy - 1.0 * L, 0.03 * L, 0.035 * L, max(0.002, 0.015 * L))) * 0.8)
    cv.shape(Rm(rect(cx - 0.034 * L, cy - 0.90 * L, cx + 0.034 * L, cy + 0.02 * L)), '#18120e', bevel=bw * 0.3, gloss=0.4, shadow=0.2, outline=ol * 0.7)
    fh = lines([[(cx + s * 0.10 * L, cy - 0.03 * L), (cx + s * 0.125 * L, cy + 0.05 * L), (cx + s * 0.10 * L, cy + 0.13 * L)] for s in (-1, 1)], max(0.002, 0.02 * L))
    cv.over('#1a0e06', Rm(fh) * 0.9)
    cv.shape(Rm(rect(cx - 0.08 * L, cy + 0.09 * L, cx + 0.08 * L, cy + 0.12 * L)), '#e8d0a0', bevel=0, shadow=0.2, outline=ol * 0.6)
    cv.shape(Rm(poly([(cx - 0.055 * L, cy + 0.18 * L), (cx + 0.055 * L, cy + 0.18 * L), (cx + 0.03 * L, cy + 0.44 * L), (cx - 0.03 * L, cy + 0.44 * L)])), '#18120e',
             bevel=bw * 0.3, gloss=0.4, shadow=0.2, outline=ol * 0.7)
    if strings:
        cv.over('#e6e2d8', Rm(lines([[(cx + k * 0.012 * L, cy - 0.88 * L), (cx + k * 0.02 * L, cy + 0.19 * L)] for k in (-1.5, -0.5, 0.5, 1.5)], max(0.0015, 0.006 * L))) * 0.7)
    return Rm(union(body, nk))


@reg(True)
def hz_cremona_violin_makers():
    cv = Canvas(8216)
    if ICON:
        cv.fill(rgrad(0.5, 0.42, 0.8, '#8a5a2c', '#1e1006'))
        tex(cv, band(-1, 2), 8, 0.12)
        violin(cv, 0.47, 0.58, 0.40, ang=-14)
        bw = union(line([(0.16, 0.86), (0.86, 0.22)], 0.016), rect(0.13, 0.84, 0.19, 0.90) * 0)
        cv.shape(line([(0.15, 0.87), (0.87, 0.21)], 0.016), '#5a2a12', bevel=0.004, gloss=0.5, shadow=0.45, outline=0.6)
        cv.shape(line([(0.17, 0.89), (0.88, 0.235)], 0.008), '#f2ece0', bevel=0, shadow=0, outline=0.4)
        cv.shape(rr(0.16, 0.875, 0.07, 0.035, 42, 0.008), '#1a1410', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
        cv.over('#f0c040', ell(0.16, 0.875, 0.01))
        return fin(cv, 'gold', 'gold')
    # a Cremona workshop: the master holds a new violin up to the light
    cv.fill(vgrad('#c8a070', '#7a5636'))
    wx0, wx1, wy0, wy1 = 0.50, 0.78, 0.06, 0.68
    win = rect(wx0, wy0, wx1, wy1)
    cv.shape(rect(wx0 - 0.025, wy0 - 0.02, wx1 + 0.025, wy1 + 0.03), '#5a3a22', bevel=0.012, shadow=0.45, outline=0.6)
    cv.over(vgrad('#8ab4e0', '#f6e2b8', wy0, 0.55), win)
    tw = rect(0.69, 0.12, 0.745, 0.56)
    cv.shape(tw, '#b8603a', bevel=0.006, shadow=0.2, outline=0.5)
    bricks(cv, tw, 0.69, 0.745, 0.12, 0.56, 0.02, 0.012, '#7a3a20', 0.4, 0.002)
    cv.shape(union(rect(0.698, 0.07, 0.737, 0.125), poly([(0.70, 0.075), (0.7175, 0.035), (0.735, 0.075)])), '#c87048', bevel=0.004, shadow=0.2, outline=0.5)
    roofs = polys([[(x, 0.66), (x, 0.52 + 0.04 * ((k * 7) % 3)), (x + 0.03, 0.48 + 0.04 * ((k * 7) % 3)), (x + 0.07, 0.52 + 0.04 * ((k * 7) % 3)), (x + 0.07, 0.66)]
                   for k, x in enumerate(np.arange(wx0 - 0.02, wx1, 0.06))])
    cv.over('#c0583a', roofs * win)
    cv.over('#e8c8a0', rects([(x + 0.01, 0.58, x + 0.05, 0.66) for x in np.arange(wx0 - 0.02, wx1, 0.06)]) * win * 0.8)
    cv.shape(union(rect(0.635, wy0, 0.645, wy1), rect(wx0, 0.36, wx1, 0.37), rect(wx0, 0.22, wx1, 0.228), rect(wx0, 0.52, wx1, 0.528)), '#4a3020', bevel=0, shadow=0.2, outline=0.4)
    cv.add('#ffe8b0', poly([(wx0, wy0), (wx1, wy0), (0.70, 1.02), (0.10, 1.02)]) * 0.12)
    persp_floor(cv, 0.84, 0.5, 0.42, '#b86a44', '#9a5434', a=3.0, b=3.0)
    # violins hanging to dry
    cv.shape(line([(XMIN, 0.11), (0.47, 0.11)], 0.008), '#4a3020', bevel=0, shadow=0.3, outline=0.5)
    for k, x in enumerate((-0.18, -0.06, 0.06, 0.18, 0.30, 0.42)):
        cv.shape(line([(x, 0.11), (x, 0.15)], 0.003), '#e8dcc0', bevel=0, shadow=0, outline=0.3)
        violin(cv, x, 0.31, 0.12, ang=0, col=('#d0782a', '#b85a1a', '#e0903a')[k % 3], strings=False)
    # apprentices at the benches
    a1 = seated_upper(cv, -0.10, 0.52, 0.46, 1, '#5a4a3a', SK['light'], hat='hair', hatc='#3a2a1a', hand=(0.02, 0.73), hand2=(0.0, 0.75))
    cv.shape(union(ell(0.02, 0.72, 0.022), rect(0.0, 0.725, 0.03, 0.76)), '#d8a868', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(rect(XMIN - 0.05, 0.76, 0.18, 0.80), '#6a4428', bevel=0.006, shadow=0.4, outline=0.55)
    cv.shape(rects([(XMIN + 0.02, 0.80, XMIN + 0.05, 0.98), (0.13, 0.80, 0.16, 0.98)]), '#4a3020', bevel=0.004, shadow=0.3, outline=0.5)
    cv.shape(lines([[(0.06 + 0.025 * k, 0.765), (0.08 + 0.025 * k, 0.745)] for k in range(4)], 0.005), '#8a8e94', bevel=0, shadow=0.2, outline=0.4)
    a2 = seated_upper(cv, 1.06, 0.52, 0.46, -1, '#4a5a3a', SK['light'], hat='hair', hatc='#5a3a1a', hand=(0.94, 0.72), hand2=(0.97, 0.74))
    cv.shape(rect(0.86, 0.76, XMAX + 0.05, 0.80), '#6a4428', bevel=0.006, shadow=0.4, outline=0.55)
    cv.shape(rects([(0.89, 0.80, 0.92, 0.98), (1.18, 0.80, 1.21, 0.98)]), '#4a3020', bevel=0.004, shadow=0.3, outline=0.5)
    cv.shape(ell(0.92, 0.735, 0.022, 0.03), '#5a5a60', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55)
    cv.glow(ell(0.92, 0.735, 0.015), '#ff7a2a', 0.02, 0.6)
    cv.shape(arc(0.95, 0.73, 0.04, 0.025, 180, 360, 0.006), '#e0a060', bevel=0, shadow=0.2, outline=0.4)
    lit = ('#ffe8b0', 1, -0.3, 0.6)
    m = P(cv, 0.42, 0.975, 0.58, 1, '#3a3028', 'light', hat='skull', hatc='#2a2420', hand=(0.53, 0.44), hand2=(0.50, 0.47), robe=0.0, hairc='#d8d4cc', lit=lit)
    bx = m['body']
    cv.over('#f2eee4', bx * band(0.975 - 0.58 * 0.62, 1.1) * hmask(0.30, 0.36) * (1 - hmask(0.50, 0.56)) * 0.95)
    violin(cv, 0.56, 0.33, 0.12, ang=-28, col='#d4782a')
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_cristofori_pianoforte():
    cv = Canvas(8217)
    if ICON:
        cv.fill(rgrad(0.5, 0.42, 0.8, '#6a4422', '#160c04'))
        harpsichord(cv, 0.08, 0.66, 0.64, 0.15, lift=0.0, case='#d8bc84', trim='#a8844a', lid='#d8bc84', board='#ead8a8')
        cx, cy, r = 0.62, 0.31, 0.20
        cv.shape(ell(cx, cy, r + 0.025), agrad('#ffe08a', '#a8701c', 55), bevel=0.014, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
        disc = ell(cx, cy, r)
        cv.shape(disc, rgrad(cx - 0.05, cy - 0.06, 0.25, '#4a3020', '#1a0e06'), bevel=0.01, depth=-0.8, gloss=0, shadow=0, outline=0.5, grad=0)
        before = cv.img.copy()
        cv.shape(line([(cx - r, cy - 0.105), (cx + r, cy - 0.105)], 0.012), '#e8eaee', bevel=0.003, gloss=0.8, shadow=0.3, outline=0.5)
        cv.shape(line([(cx - 0.17, cy + 0.12), (cx + 0.16, cy + 0.085)], 0.03), '#f4ecd8', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
        cv.shape(line([(cx - 0.12, cy + 0.07), (cx - 0.005, cy - 0.03)], 0.02), '#c89a5a', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6)
        cv.shape(rrect(cx - 0.05, cy - 0.095, cx + 0.05, cy - 0.015, 0.02), '#d8a868', bevel=0.016, gloss=0.4, shadow=0.4, outline=0.65)
        cv.shape(rrect(cx - 0.052, cy - 0.098, cx + 0.052, cy - 0.07, 0.014), '#7a4022', bevel=0.008, gloss=0.3, shadow=0, outline=0.6)
        cv.img = before * (1 - disc[..., None]) + cv.img * disc[..., None]
        glint(cv, cx, cy - 0.105, 0.04, '#ffffff', 0.9)
        return fin(cv, 'gold', 'gold')
    # a room of the Medici palace, about 1700: Cristofori shows the hammers of his new instrument
    cv.fill(vgrad('#6a1a1a', '#3a0c0c'))
    tp = rect(-0.22, 0.06, 0.56, 0.52)
    cv.shape(rect(-0.24, 0.045, 0.58, 0.535), '#c8a040', bevel=0.008, gloss=0.5, shadow=0.45, outline=0.6)
    tn = noise(cv.rng, 18, 3)
    cv.over(np.clip(cmap(tn, [(0.0, '#2a3a1e'), (0.4, '#4a6a34'), (0.6, '#8a8a4a'), (0.8, '#6a3a24'), (1.0, '#c8a060')]), 0, 1), tp)
    cv.over('#7a2a1a', sub(tp, rect(-0.19, 0.09, 0.53, 0.49)) * 0.85)
    cv.shape(rect(0.70, 0.10, 1.06, 0.40), '#e8c050', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.6)
    cv.over(vgrad('#3a4a5a', '#5a4a2a', 0.13, 0.37), rect(0.73, 0.13, 1.03, 0.37))
    cv.over('#2a3a2a', poly([(0.73, 0.37), (0.73, 0.28), (0.85, 0.24), (0.95, 0.30), (1.03, 0.26), (1.03, 0.37)]))
    for x in (0.64, 1.14):
        cv.shape(rect(x - 0.008, 0.20, x + 0.008, 0.27), '#e8c050', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
        cv.shape(rect(x - 0.006, 0.14, x + 0.006, 0.20), '#f6f2e6', bevel=0.003, shadow=0, outline=0.4)
        K.flame(cv, x, 0.14, 0.03)
        warm(cv, x, 0.15, 0.35, '#ffb050', 0.3)
    persp_floor(cv, 0.76, 0.5, 0.40, '#c06a44', '#a85636', a=3.0, b=3.0, grout='#6a3020')
    harpsichord(cv, 0.72, 0.58, 0.42, 0.10, lift=0.0, case='#3a2a20', trim='#c8a040', lid='#3a2a20', board='#d8c090')
    # the musician at the keys, the inventor at the lid, the prince
    mu = seated_upper(cv, -0.04, 0.50, 0.44, 1, '#2a4a6a', SK['pale'], hat='long', hatc='#5a3a1e', hairc='#5a3a1e', hand=(0.09, 0.72))
    lm = harpsichord(cv, 0.08, 0.70, 0.56, 0.14, lift=0.5, case='#d8bc84', trim='#a8844a', lid='#ccae78', board='#ead8a8')
    cv.shape(rects([(0.08 + 0.56 * 0.08 + 0.14 * 0.45 * w - 0.006, 0.70 + 0.14 * w - 0.018, 0.08 + 0.56 * 0.08 + 0.14 * 0.45 * w + 0.006, 0.70 + 0.14 * w + 0.002)
                    for w in np.linspace(0.12, 0.88, 12)]), '#6a3a1e', bevel=0, shadow=0.2, outline=0.45)
    lit = ('#ffcf8a', -1, -0.2, 0.55)
    cr = P(cv, 0.52, 0.80, 0.50, -1, '#2a2420', 'light', hat='long', hatc='#4a3420', hairc='#4a3420', hand=(0.44, 0.40), robe=0.3, legc='#2a2420', lit=lit)
    pr = P(cv, 0.80, 0.97, 0.56, -1, '#8a2a3a', 'pale', hat='wig', hand=(0.62, 0.66), legc='#e8e0d0', collar='#f8f6f0', sash='#e8c050', lit=lit)
    warm(cv, 0.40, 0.55, 0.7, '#ffb060', 0.2)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_anatomy_theatre():
    cv = Canvas(8218)
    cv.fill(rgrad(0.5, 0.55, 0.7, '#3a2414', '#0e0804'))
    for k in range(6):
        rx, ry, cy = 0.43 - 0.053 * k, 0.37 - 0.047 * k, 0.50 + 0.016 * k
        rg = sub(ell(0.5, cy, rx, ry), ell(0.5, cy + 0.01, rx - 0.04, ry - 0.033))
        cv.shape(rg, ('#8a5228', '#6e3e1c')[k % 2], bevel=0.008, gloss=0.3, shadow=0.4, outline=0.55)
        cv.over('#e0b468', ring(0.5, cy + 0.008, rx - 0.04, ry - 0.033, 0.007) * 0.9)
        bal = lines([[(0.5 + (rx - 0.04) * math.cos(a), cy + 0.008 + (ry - 0.033) * math.sin(a)),
                      (0.5 + (rx - 0.025) * math.cos(a), cy + 0.008 + (ry - 0.02) * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.004)
        cv.over('#c89a58', bal * 0.6)
    cv.shape(ell(0.5, 0.60, 0.15, 0.115), '#7a6a58', bevel=0.01, depth=-0.8, gloss=0, shadow=0, outline=0.5)
    cv.shape(rr(0.5, 0.60, 0.13, 0.06, 0, 0.012), '#f6f2ea', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6)
    for (x, y) in ((0.40, 0.56), (0.60, 0.56), (0.40, 0.65), (0.60, 0.65)):
        cv.glow(ell(x, y, 0.01), '#ffc860', 0.03, 0.9)
        cv.add('#fff6d0', ell(x, y, 0.008))
    return fin(cv, 'bronze')


@reg()
def hz_anatomical_wax_workshop():
    cv = Canvas(8219)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#2a3a3a', '#0a1212'))
    cv.shape(rect(0.20, 0.83, 0.80, 0.93), '#5a3018', bevel=0.012, gloss=0.4, shadow=0.55, outline=0.7)
    cv.over('#e8b840', rect(0.20, 0.835, 0.80, 0.845))
    cv.shape(rect(0.25, 0.80, 0.75, 0.84), '#7a4422', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(rect(0.47, 0.70, 0.53, 0.80), '#2a2a2a', bevel=0.004, shadow=0.3, outline=0.5)
    cv.shape(rect(0.49, 0.36, 0.51, 0.47), '#f0d8c8', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    cv.mul(lines([[(0.49, y), (0.51, y)] for y in np.arange(0.375, 0.47, 0.016)], 0.003), 0.3)
    for (x, sg) in ((0.41, -1), (0.59, 1)):
        lu = union(ell(x, 0.57, 0.085, 0.15), ell(x + sg * 0.01, 0.65, 0.08, 0.08))
        cv.shape(lu, rgrad(x - 0.03, 0.50, 0.2, '#f6b0b8', '#c06070'), bevel=0.04, gloss=0.5, shadow=0.35, outline=0.6, grad=0)
        cv.mul(arc(x, 0.60, 0.06, 0.04, 180 if sg < 0 else 0, 300 if sg < 0 else 120, 0.004) * lu, 0.3)
    cv.shape(lines([[(0.50, 0.46), (0.44, 0.50)], [(0.50, 0.46), (0.56, 0.50)]], 0.014), '#f0d8c8', bevel=0.004, shadow=0.2, outline=0.5)
    hm = union(ell(0.515, 0.635, 0.06, 0.065), poly([(0.46, 0.65), (0.57, 0.65), (0.52, 0.74)]))
    cv.shape(hm, rgrad(0.49, 0.60, 0.12, '#e04a4a', '#7a0c18'), bevel=0.03, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
    cv.shape(arc(0.50, 0.57, 0.03, 0.035, 180, 360, 0.014), '#b81e2a', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
    cv.shape(line([(0.555, 0.60), (0.565, 0.53)], 0.012), '#3a5ab0', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
    dome = union(rect(0.26, 0.37, 0.74, 0.81), ell(0.5, 0.37, 0.24, 0.22) * band(-1, 0.37))
    cv.over('#cfe8f4', dome * 0.16)
    edge = np.clip(dome - ndi.grey_erosion(dome, size=(9, 9)), 0, 1)
    cv.add('#e8f6ff', edge * 0.55)
    cv.add('#ffffff', lens((0.31, 0.74), (0.33, 0.30), 0.012) * 0.5)
    cv.add('#ffffff', lens((0.66, 0.70), (0.67, 0.45), 0.006) * 0.35)
    cv.shape(ell(0.5, 0.135, 0.03), '#d8eef8', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.55)
    return fin(cv, 'bronze')


@reg()
def hz_dissecting_room():
    cv = Canvas(8220)
    cv.fill(vgrad('#d4d8dc', '#8a9098'))
    cv.mul(lines([[(x, 0.0), (x, 0.70)] for x in (0.12, 0.88)], 0.008), 0.25)
    sky = rect(0.30, 0.0, 0.70, 0.11)
    cv.over(vgrad('#e8f4ff', '#bcd8f0', 0.0, 0.11), sky)
    cv.over('#5a6470', union(rect(0.30, 0.10, 0.70, 0.115), rect(0.43, 0.0, 0.44, 0.11), rect(0.56, 0.0, 0.57, 0.11)))
    cv.add('#ffffff', blur(poly([(0.30, 0.11), (0.70, 0.11), (0.82, 0.70), (0.18, 0.70)]), 0.02) * 0.3)
    persp_floor(cv, 0.68, 0.5, 0.35, '#e6e8ea', '#9aa2aa', a=3.0, b=3.0)
    cv.shape(rects([(0.24, 0.66, 0.27, 0.86), (0.73, 0.66, 0.76, 0.86), (0.30, 0.66, 0.32, 0.80), (0.68, 0.66, 0.70, 0.80)]), '#7a5a34', bevel=0.004, shadow=0.35, outline=0.55)
    top = poly([(0.26, 0.55), (0.74, 0.55), (0.80, 0.64), (0.20, 0.64)])
    cv.shape(union(top, rect(0.20, 0.64, 0.80, 0.68)), vgrad('#c8a874', '#8a6a42', 0.55, 0.68), bevel=0.01, gloss=0.3, shadow=0.55, outline=0.65)
    cv.add('#ffffff', top * 0.15)
    st = poly([(0.62, 0.78), (0.92, 0.78), (0.94, 0.84), (0.60, 0.84)])
    cv.shape(rects([(0.63, 0.84, 0.645, 0.95), (0.905, 0.84, 0.92, 0.95)]), '#6a7078', bevel=0.003, shadow=0.3, outline=0.5)
    cv.shape(st, '#f6f6f2', bevel=0.006, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(lines([[(0.65, 0.81), (0.72, 0.80)], [(0.70, 0.825), (0.78, 0.815)], [(0.80, 0.80), (0.86, 0.81)], [(0.80, 0.83), (0.88, 0.825)]], 0.007),
             '#aab4c0', bevel=0, gloss=0.7, shadow=0.2, outline=0.5)
    return fin(cv, 'steel')


def muscle_man(cv, cx, base, s, ink='#1a1410', paper='#f2e8cc'):
    """Woodcut of a standing anatomical figure: black silhouette with white cut lines for the muscles."""
    m, hand = fig(cx, base, s, 1, arm=(25, -10), arm2=(10, 5), stride=0.06)
    cv.over(ink, m)
    cuts = []
    for k in range(5):
        y0 = base - s * (0.74 - 0.06 * k)
        cuts.append([(cx - s * 0.08, y0), (cx, y0 + s * 0.03), (cx + s * 0.08, y0)])
    cuts += [[(cx - s * 0.04, base - s * 0.40), (cx - s * 0.05, base - s * 0.08)], [(cx + s * 0.04, base - s * 0.40), (cx + s * 0.05, base - s * 0.08)]]
    cv.over(paper, lines(cuts, max(0.002, s * 0.012)) * m * 0.8)


@reg(True)
def hz_vesalius_fabrica():
    cv = Canvas(8221)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#7a5634', '#24160a'))
        tex(cv, band(-1, 2), 9, 0.14)
        pg = rr(0.5, 0.52, 0.56, 0.80, 2, 0.01)
        cv.shape(pg, vgrad('#faf2dc', '#e4d6b4', 0.12, 0.92), bevel=0.014, gloss=0.1, shadow=0.6, outline=0.7)
        cv.over('#1a1410', sub(rr(0.5, 0.52, 0.48, 0.70, 2), rr(0.5, 0.52, 0.46, 0.68, 2)) * 0.85)
        cv.over('#6a6a5a', polys([[(0.27, 0.70), (0.36, 0.62), (0.44, 0.68), (0.27, 0.70)], [(0.56, 0.69), (0.66, 0.60), (0.74, 0.70)]]) * 0.7)
        cv.over('#6a6a5a', line([(0.27, 0.80), (0.73, 0.80)], 0.006) * 0.7)
        muscle_man(cv, 0.5, 0.82, 0.58)
        cv.shape(union(line([(0.62, 0.08), (0.64, 0.30)], 0.024), poly([(0.628, 0.29), (0.652, 0.29), (0.64, 0.33)])), '#c8282a', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(rr(0.66, 0.79, 0.20, 0.03, 32, 0.012), '#5a3a22', bevel=0.008, gloss=0.4, shadow=0.45, outline=0.65)
        cv.shape(rot(poly([(0.42, 0.86), (0.58, 0.83), (0.58, 0.85), (0.44, 0.875)]), 32, 0.58, 0.84), '#d8e0e8', bevel=0.006, gloss=0.8, shadow=0.45, outline=0.65)
        return fin(cv, 'gold', 'gold')
    # the printing house of Oporinus in Basel, 1543
    cv.fill(vgrad('#a8987c', '#5a4c3a'))
    cv.shape(band(-0.02, 0.06), '#3a2414', bevel=0.008, shadow=0.5, outline=0.6)
    cv.shape(rects([(x - 0.02, 0.0, x + 0.02, 0.86) for x in (-0.20, 0.50, 1.20)]), '#4a3018', bevel=0.008, shadow=0.45, outline=0.6)
    wx0, wx1 = 0.80, 1.06
    win = rect(wx0, 0.14, wx1, 0.62)
    cv.shape(rect(wx0 - 0.02, 0.12, wx1 + 0.02, 0.64), '#4a3018', bevel=0.008, shadow=0.4, outline=0.55)
    cv.over(vgrad('#d0d8e0', '#98a6b4', 0.14, 0.62), win)
    cv.mul(union(*[ring(wx0 + 0.026 + 0.052 * i, 0.17 + 0.05 * j, 0.024, 0.022, 0.003) for i in range(5) for j in range(9)]) * win, 0.35)
    cv.add('#e0e8f0', blur(poly([(wx0, 0.14), (wx1, 0.14), (0.95, 1.0), (0.50, 1.0)]), 0.03) * 0.15)
    persp_floor(cv, 0.86, 0.5, 0.45, '#8a6a44', '#7a5c3a', a=2.0, b=4.0)
    # drying line with sheets and the great woodcut
    lp = sag(XMIN, 0.13, 0.72, 0.15, 0.03, 30)
    cv.shape(line(lp, 0.004), '#e8dcc0', bevel=0, shadow=0.3, outline=0.4)
    for x in (-0.20, -0.08, 0.04, 0.50, 0.62):
        y = 0.13 + 0.03 * (1 - ((x - XMIN) / (0.72 - XMIN) * 2 - 1) ** 2) + 0.005
        cv.shape(rect(x - 0.045, y, x + 0.045, y + 0.13), '#f2e8cc', bevel=0.004, shadow=0.35, outline=0.5)
        writing(cv, x - 0.035, y + 0.02, x + 0.035, y + 0.11, 6, '#2a2018', 0.003, 0.7)
    gx0, gx1, gy0 = 0.16, 0.40, 0.165
    cv.shape(rect(gx0, gy0, gx1, gy0 + 0.33), '#f4ead0', bevel=0.004, shadow=0.4, outline=0.55)
    cv.over('#6a6a5a', polys([[(gx0 + 0.01, gy0 + 0.25), (gx0 + 0.06, gy0 + 0.19), (gx0 + 0.10, gy0 + 0.24)], [(gx1 - 0.10, gy0 + 0.24), (gx1 - 0.05, gy0 + 0.18), (gx1 - 0.01, gy0 + 0.25)]]) * 0.7)
    muscle_man(cv, (gx0 + gx1) / 2, gy0 + 0.31, 0.27)
    # the wooden press
    pr = union(rects([(-0.16, 0.20, -0.12, 0.92), (0.06, 0.20, 0.10, 0.92), (-0.18, 0.20, 0.12, 0.27), (-0.16, 0.60, 0.10, 0.64)]))
    cv.shape(pr, '#5a3a20', bevel=0.01, gloss=0.3, shadow=0.5, outline=0.65)
    cv.shape(rect(-0.035, 0.27, 0.0, 0.48), '#7a5a34', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    cv.mul(lines([[(-0.035, 0.28 + 0.025 * k), (0.0, 0.29 + 0.025 * k)] for k in range(8)], 0.004), 0.35)
    cv.shape(rect(-0.10, 0.48, 0.07, 0.52), '#6a4a2a', bevel=0.006, shadow=0.3, outline=0.55)
    cv.shape(rect(-0.22, 0.66, 0.34, 0.71), '#6a4a2a', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(rect(0.14, 0.645, 0.30, 0.665), '#f2e8cc', bevel=0.003, shadow=0.2, outline=0.45)
    cv.shape(line([(-0.02, 0.38), (0.20, 0.42)], 0.012), '#4a3018', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    lit = ('#dce4ee', 1, -0.2, 0.5)
    p1 = P(cv, 0.27, 0.96, 0.50, -1, '#7a3a2a', 'light', hat='cap', hatc='#3a2a20', hand=(0.20, 0.42), hand2=(0.22, 0.45), legc='#3a3028', lit=lit)
    p2 = P(cv, 0.44, 0.965, 0.48, -1, '#4a5a3a', 'light', hat='hair', hatc='#5a3a1e', hand=(0.33, 0.63), hand2=(0.36, 0.65), legc='#3a3028', lit=lit)
    cv.shape(union(ell(0.33, 0.62, 0.03, 0.02) * band(-1, 0.62), ell(0.36, 0.64, 0.03, 0.02) * band(-1, 0.64)), '#1a1410', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5)
    # the skeleton by the window and Vesalius with a proof
    sx, sy, s = 0.95, 0.24, 0.50
    cv.shape(line([(sx, 0.16), (sx, sy)], 0.004), '#3a3028', bevel=0, shadow=0, outline=0.4)
    bone = '#f2eee0'
    sk = union(ell(sx, sy + s * 0.07, s * 0.06, s * 0.07), line([(sx, sy + s * 0.14), (sx, sy + s * 0.55)], s * 0.025),
               ell(sx, sy + s * 0.58, s * 0.09, s * 0.05), lines([[(sx - s * 0.05, sy + s * 0.6), (sx - s * 0.06, sy + s * 0.85), (sx - s * 0.07, sy + s * 1.08)],
                                                                [(sx + s * 0.05, sy + s * 0.6), (sx + s * 0.06, sy + s * 0.85), (sx + s * 0.07, sy + s * 1.08)],
                                                                [(sx - s * 0.10, sy + s * 0.18), (sx - s * 0.13, sy + s * 0.40), (sx - s * 0.12, sy + s * 0.60)],
                                                                [(sx + s * 0.10, sy + s * 0.18), (sx + s * 0.13, sy + s * 0.40), (sx + s * 0.12, sy + s * 0.60)]], s * 0.022),
               union(*[arc(sx, sy + s * (0.24 + 0.05 * k), s * (0.09 - 0.004 * k), s * 0.04, 180, 360, s * 0.012) for k in range(5)]))
    cv.shape(sk, bone, bevel=0.004, gloss=0.4, shadow=0.35, outline=0.55)
    cv.over('#2a2420', ells([(sx - s * 0.022, sy + s * 0.065, s * 0.015, s * 0.015), (sx + s * 0.022, sy + s * 0.065, s * 0.015, s * 0.015)]))
    v = P(cv, 0.74, 0.97, 0.56, 1, '#1e1c22', 'light', hat='beret' if False else 'hair', hatc='#2a1a10', hand=(0.84, 0.56), hand2=(0.82, 0.60), robe=0.0, lit=lit)
    headwear(cv, v['head'], 1, 'beret', '#1a1a1e')
    beard(cv, v['head'], 1, '#3a2414', 0.8)
    cv.shape(rr(0.845, 0.57, 0.07, 0.10, -8, 0.003), '#f4ead0', bevel=0.003, shadow=0.3, outline=0.5)
    cv.over('#1a1410', fig(0.845, 0.605, 0.06, 1)[0] * 0.8)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_akhi_lodge():
    cv = Canvas(8222)
    cv.fill(vgrad('#262a5a', '#e89a5a', 0.0, 0.74))
    cv.over(vgrad('#8a6a48', '#4a3424', 0.74, 1.0), band(0.74, 1.02))
    cube = rect(0.18, 0.46, 0.82, 0.82)
    cv.shape(cube, vgrad('#e0b47a', '#a8783e', 0.46, 0.82), bevel=0.02, gloss=0.2, shadow=0.55, outline=0.7)
    bricks(cv, cube, 0.18, 0.82, 0.46, 0.82, 0.08, 0.04, '#7a5228', 0.3, 0.003)
    cv.shape(rect(0.30, 0.40, 0.70, 0.47), '#d8a868', bevel=0.012, shadow=0.3, outline=0.6)
    dome = ell(0.5, 0.41, 0.20, 0.20) * band(-1, 0.41)
    cv.shape(dome, rgrad(0.42, 0.28, 0.3, '#f2cc90', '#a8783e'), bevel=0.06, gloss=0.3, shadow=0.4, outline=0.7, grad=0)
    dr = union(rect(0.41, 0.60, 0.59, 0.82), ell(0.5, 0.60, 0.09))
    cv.shape(dr, '#ffb850', bevel=0.012, depth=-1.0, gloss=0, shadow=0, outline=0.6)
    cv.add('#ffe8a0', ell(0.5, 0.70, 0.04, 0.06) * 0.8)
    cv.glow(dr, '#ffb850', 0.05, 0.5)
    cv.shape(line([(0.5, 0.58), (0.5, 0.64)], 0.004), '#3a2a1a', bevel=0, shadow=0, outline=0.3)
    cv.shape(ell(0.5, 0.655, 0.018, 0.012), '#c88a3a', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.glow(ell(0.5, 0.645, 0.008), '#fff2b0', 0.02, 1.0)
    ap = poly([(0.10, 0.84), (0.30, 0.84), (0.33, 0.95), (0.08, 0.95)])
    cv.shape(ap, '#7a4a26', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.65)
    cv.shape(lines([[(0.10, 0.845), (0.03, 0.80)], [(0.30, 0.845), (0.37, 0.80)]], 0.008), '#5a3418', bevel=0, shadow=0.3, outline=0.5)
    lf = ell(0.74, 0.89, 0.12, 0.055)
    cv.shape(lf, rgrad(0.70, 0.86, 0.14, '#e8b060', '#9a5a20'), bevel=0.03, gloss=0.4, shadow=0.55, outline=0.65, grad=0)
    cv.mul(lines([[(0.67, 0.875), (0.81, 0.875)], [(0.70, 0.90), (0.79, 0.90)]], 0.006) * lf, 0.35)
    return fin(cv, 'bronze')


@reg()
def hz_masterpiece_hall():
    cv = Canvas(8223)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3a0c10', '#0a0204'))
    cu = union(ell(0.50, 0.86, 0.36, 0.07), rrect(0.16, 0.80, 0.84, 0.88, 0.04))
    cv.shape(cu, rgrad(0.45, 0.82, 0.4, '#d8283a', '#6a0a14'), bevel=0.03, gloss=0.3, shadow=0.55, outline=0.7, grad=0)
    for x in (0.16, 0.84):
        cv.shape(union(ell(x, 0.84, 0.02), poly([(x - 0.02, 0.85), (x + 0.02, 0.85), (x + 0.03, 0.92), (x - 0.03, 0.92)])), '#e8b840', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    g = agrad('#fff2b0', '#a8701c', 50)
    cv.shape(union(ell(0.5, 0.80, 0.11, 0.03), poly([(0.40, 0.80), (0.60, 0.80), (0.53, 0.72), (0.47, 0.72)])), g, bevel=0.012, gloss=0.7, shadow=0.45, outline=0.65, grad=0)
    cv.shape(union(rect(0.485, 0.60, 0.515, 0.73), ell(0.5, 0.66, 0.035, 0.03)), g, bevel=0.01, gloss=0.7, shadow=0.3, outline=0.65, grad=0)
    bowl = union(ell(0.5, 0.48, 0.16, 0.13), ells([(0.5 + 0.11 * math.cos(a), 0.52 + 0.05 * math.sin(a), 0.06, 0.06) for a in np.linspace(0, math.pi, 4)]),
                 poly([(0.40, 0.56), (0.60, 0.56), (0.52, 0.62), (0.48, 0.62)]))
    cv.shape(bowl, g, bevel=0.04, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.over('#c08a20', ells([(0.5 + 0.11 * math.cos(a), 0.52 + 0.05 * math.sin(a), 0.018, 0.018) for a in np.linspace(0, math.pi, 4)]) * 0.7)
    cv.add('#fffbe0', ells([(0.5 + 0.11 * math.cos(a) - 0.008, 0.512 + 0.05 * math.sin(a), 0.007, 0.007) for a in np.linspace(0, math.pi, 4)]) * 0.8)
    lid = union(ell(0.5, 0.36, 0.165, 0.05), ell(0.5, 0.34, 0.12, 0.08) * band(-1, 0.34))
    cv.shape(lid, g, bevel=0.03, gloss=0.8, shadow=0.35, outline=0.7, grad=0)
    fl = union(*[lens((0.5, 0.25), (0.5 + 0.06 * math.cos(a), 0.25 + 0.06 * math.sin(a)), 0.02) for a in np.linspace(math.pi * 1.05, math.pi * 1.95, 5)], ell(0.5, 0.25, 0.018))
    cv.shape(union(fl, rect(0.49, 0.25, 0.51, 0.29)), g, bevel=0.008, gloss=0.8, shadow=0.3, outline=0.6, grad=0)
    cv.shape(union(ell(0.80, 0.70, 0.04, 0.02), rect(0.78, 0.62, 0.82, 0.70), ell(0.80, 0.61, 0.03, 0.025)), '#9aa4ae', bevel=0.01, gloss=0.7, shadow=0.45, outline=0.65)
    return fin(cv, 'bronze')


@reg()
def hz_journeymens_hostel():
    cv = Canvas(8224)
    cv.fill(vgrad('#efe2c4', '#c8b48e'))
    beams = rects([(-0.1, 0.10, 1.1, 0.14), (-0.1, 0.92, 1.1, 1.1), (0.04, 0.0, 0.08, 1.0), (0.92, 0.0, 0.96, 1.0)])
    beams = union(beams, lines([[(0.08, 0.14), (0.30, 0.50)], [(0.92, 0.14), (0.80, 0.34)]], 0.035))
    cv.shape(beams, '#3a2614', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6)
    door = union(rect(0.42, 0.42, 0.82, 0.92), ell(0.62, 0.42, 0.20, 0.16) * band(-1, 0.42))
    cv.shape(union(rect(0.39, 0.42, 0.85, 0.93), ell(0.62, 0.42, 0.23, 0.19) * band(-1, 0.42)), '#a89a80', bevel=0.012, shadow=0.4, outline=0.6)
    cv.shape(door, '#5a3218', bevel=0.012, gloss=0.3, shadow=0, outline=0.6)
    cv.mul(lines([[(x, 0.30), (x, 0.92)] for x in (0.52, 0.62, 0.72)], 0.006) * door, 0.35)
    cv.shape(ell(0.70, 0.66, 0.015), '#c8a040', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.5)
    cv.shape(union(line([(0.94, 0.20), (0.62, 0.20)], 0.012), line([(0.94, 0.28), (0.80, 0.20)], 0.008)), '#2a2a2a', bevel=0, shadow=0.3, outline=0.5)
    cv.shape(lines([[(0.66, 0.20), (0.66, 0.23)], [(0.74, 0.20), (0.74, 0.23)]], 0.004), '#2a2a2a', bevel=0, shadow=0.2, outline=0.4)
    cv.shape(ell(0.70, 0.29, 0.07, 0.06), agrad('#ffe08a', '#a8701c', 55), bevel=0.012, gloss=0.7, shadow=0.4, outline=0.65)
    cv.over('#7a4a10', union(ring(0.70, 0.29, 0.045, 0.038, 0.008), line([(0.66, 0.29), (0.74, 0.29)], 0.008)) * 0.7)
    stf = ribbon(bez((0.14, 0.95), (0.30, 0.62), (0.36, 0.30), 24), 0.03, 0.022)
    cv.shape(stf, '#5a3a1e', bevel=0.008, gloss=0.4, shadow=0.55, outline=0.65)
    cv.mul(lines([[(0.17 + 0.02 * k, 0.88 - 0.06 * k), (0.21 + 0.02 * k, 0.86 - 0.06 * k)] for k in range(10)], 0.005) * stf, 0.35)
    bd = union(ell(0.28, 0.50, 0.10, 0.085), poly([(0.26, 0.43), (0.33, 0.38), (0.32, 0.45)]))
    cv.shape(bd, '#3a3a4a', bevel=0.03, gloss=0.2, shadow=0.5, outline=0.65)
    cv.over('#e8e0cc', lines([[(0.20, 0.48), (0.36, 0.50)], [(0.27, 0.42), (0.28, 0.58)]], 0.006) * bd * 0.8)
    hat = union(ell(0.36, 0.31, 0.15, 0.04), rrect(0.30, 0.20, 0.42, 0.31, 0.02))
    cv.shape(hat, '#141418', bevel=0.012, gloss=0.4, shadow=0.5, outline=0.65)
    return fin(cv, 'bronze')


@reg()
def hz_mechanics_institute():
    cv = Canvas(8225)
    cv.fill(vgrad('#7a90b0', '#d8dce0'))
    stone = '#d8c4a0'
    cv.shape(rect(0.14, 0.86, 0.86, 0.93), darken(stone, 0.15), bevel=0.008, shadow=0.45, outline=0.6)
    cv.shape(rect(0.18, 0.82, 0.82, 0.87), darken(stone, 0.08), bevel=0.008, shadow=0.3, outline=0.6)
    cv.shape(rect(0.18, 0.36, 0.82, 0.82), stone, bevel=0.012, shadow=0.45, outline=0.65)
    cv.shape(union(rect(0.32, 0.44, 0.68, 0.82), ell(0.5, 0.44, 0.18, 0.06) * band(-1, 0.44)), '#2a3a4a', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.6)
    cv.shape(rect(0.35, 0.47, 0.65, 0.82), '#4a3020', bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    cv.mul(lines([[(0.5, 0.47), (0.5, 0.82)], [(0.35, 0.64), (0.65, 0.64)]], 0.006), 0.4)
    for x in (0.24, 0.76):
        cv.shape(rect(x - 0.035, 0.38, x + 0.035, 0.82), lighten(stone, 0.12), bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
        cv.mul(rects([(x - 0.02 + 0.014 * k, 0.40, x - 0.016 + 0.014 * k, 0.80) for k in range(3)]), 0.12)
    cv.shape(rect(0.14, 0.29, 0.86, 0.37), lighten(stone, 0.1), bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    ped = poly([(0.12, 0.295), (0.5, 0.12), (0.88, 0.295)])
    cv.shape(ped, stone, bevel=0.018, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(poly([(0.22, 0.28), (0.5, 0.16), (0.78, 0.28)]), darken(stone, 0.12), bevel=0.006, depth=-0.8, shadow=0, outline=0.4)
    cv.shape(K.gear(0.5, 0.235, 0.05, 10, hole=0.35), '#5a6068', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(union(ell(0.27, 0.835, 0.04, 0.02), poly([(0.30, 0.83), (0.34, 0.815), (0.32, 0.84)])), '#b8903a', bevel=0.006, gloss=0.6, shadow=0.4, outline=0.6)
    K.flame(cv, 0.335, 0.815, 0.04)
    for k, c in enumerate(('#7a2a2a', '#2a4a6a', '#3a5a2a')):
        cv.shape(rr(0.72, 0.84 - 0.025 * k, 0.12 - 0.01 * k, 0.025, 0, 0.004), c, bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg()
def hz_trade_school():
    cv = Canvas(8226)
    cv.fill(vgrad('#b0583c', '#6a2c1c'))
    bricks(cv, band(-1, 2), 0.0, 1.0, 0.0, 1.0, 0.10, 0.05, '#4a1c10', 0.45, 0.006)
    cv.shape(rect(0.12, 0.08, 0.88, 0.52), '#8a6038', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.65)
    sl = rect(0.15, 0.11, 0.85, 0.49)
    cv.shape(sl, vgrad('#3a4846', '#26302e', 0.11, 0.49), bevel=0.006, depth=-0.8, gloss=0, shadow=0, outline=0.5)
    ch = lines([[(0.20, 0.40), (0.38, 0.40), (0.38, 0.22), (0.62, 0.22), (0.62, 0.34), (0.80, 0.34)], [(0.50, 0.22), (0.50, 0.14)]], 0.012)
    cv.over('#eef0ea', (ch + ring(0.62, 0.34, 0.035, 0.035, 0.01)) * sl * 0.85)
    top = rect(0.04, 0.64, 0.96, 0.70)
    cv.shape(union(top, rect(0.06, 0.70, 0.94, 0.78)), vgrad('#c89a60', '#7a5430', 0.64, 0.78), bevel=0.01, gloss=0.3, shadow=0.55, outline=0.65)
    cv.shape(rects([(0.08, 0.78, 0.12, 0.96), (0.88, 0.78, 0.92, 0.96)]), '#5a3a20', bevel=0.006, shadow=0.4, outline=0.6)
    vm = union(rect(0.10, 0.55, 0.30, 0.645), rect(0.12, 0.52, 0.17, 0.56), rect(0.23, 0.52, 0.28, 0.56))
    cv.shape(vm, '#6a7480', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(line([(0.20, 0.60), (0.36, 0.60)], 0.012), '#9aa4ae', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.55)
    cv.shape(line([(0.36, 0.56), (0.36, 0.64)], 0.012), '#9aa4ae', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.55)
    for k in range(4):
        cv.shape(ring(0.60, 0.63 - 0.022 * k, 0.12 - 0.008 * k, 0.035, 0.016), agrad('#ffc08a', '#a8501c', 30), bevel=0.006, gloss=0.7, shadow=0.35 if k == 0 else 0.1, outline=0.6)
    ts = union(line([(0.84, 0.94), (0.74, 0.40)], 0.026), line([(0.69, 0.42), (0.81, 0.385)], 0.04))
    cv.shape(ts, '#d8b47a', bevel=0.008, gloss=0.4, shadow=0.5, outline=0.65)
    return fin(cv, 'steel')


def gothic_m(cx, base, w, h):
    ys = base - h * 0.62
    return union(rect(cx - w / 2, ys, cx + w / 2, base), inter(inter(ell(cx + w / 2, ys, w, h * 0.42), ell(cx - w / 2, ys, w, h * 0.42)), band(-1, ys + 0.002)))


def fardier(cv, x, base, s, ol=0.6):
    """Cugnot's steam carriage of 1770: a heavy wooden frame on three wheels, the copper boiler hung in front."""
    cv.shape(rect(x - s * 0.05, base - s * 0.40, x + s * 0.75, base - s * 0.32), '#6a4424', bevel=0.008, gloss=0.3, shadow=0.45, outline=ol)
    cv.shape(rect(x + s * 0.02, base - s * 0.62, x + s * 0.12, base - s * 0.40), '#4a4a50', bevel=0.008, gloss=0.6, shadow=0.3, outline=ol)
    for (wx, r) in ((x + s * 0.10, s * 0.2), (x + s * 0.68, s * 0.22)):
        cv.shape(ring(wx, base - r, r * 0.9, r * 0.9, r * 0.2), '#5a3a20', bevel=0.006, gloss=0.3, shadow=0.4, outline=ol)
        cv.shape(lines([[(wx + r * 0.85 * math.cos(a), base - r + r * 0.85 * math.sin(a)), (wx - r * 0.85 * math.cos(a), base - r - r * 0.85 * math.sin(a))] for a in np.linspace(0, math.pi, 5, endpoint=False)], r * 0.08),
                 '#6a4424', bevel=0, shadow=0, outline=ol * 0.7)
    cv.shape(ell(x - s * 0.10, base - s * 0.55, s * 0.15, s * 0.15), agrad('#ffb07a', '#8a3a14', 40), bevel=s * 0.05, gloss=0.7, shadow=0.45, outline=ol, grad=0)
    cv.shape(rect(x - s * 0.12, base - s * 0.80, x - s * 0.08, base - s * 0.68), '#3a3a40', bevel=0.004, shadow=0.2, outline=ol)


@reg(True)
def hz_arts_et_metiers():
    cv = Canvas(8227)
    if ICON:
        cv.fill(vgrad('#4a4c56', '#24262c'))
        cv.shape(gothic_m(0.5, 0.62, 0.20, 0.50), '#2a4ab0', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
        cv.over('#c83a3a', union(ell(0.5, 0.28, 0.03), rects([(0.43, 0.42, 0.47, 0.50), (0.53, 0.36, 0.57, 0.44)])) * 0.8)
        cv.over('#2a2a30', lines([[(0.5, 0.20), (0.5, 0.62)], [(0.40, 0.42), (0.60, 0.42)]], 0.008))
        piers = union(rect(0.06, 0.20, 0.16, 0.90), rect(0.84, 0.20, 0.94, 0.90))
        cv.shape(piers, hgrad('#c8c4bc', '#7a7670', 0.0, 1.0), bevel=0.02, gloss=0.3, shadow=0.5, outline=0.65)
        arch = sub(gothic_m(0.5, 0.40, 0.88, 0.62), gothic_m(0.5, 0.42, 0.70, 0.56))
        cv.shape(arch * band(-1, 0.40), '#b8b4ac', bevel=0.015, gloss=0.3, shadow=0.45, outline=0.65)
        cv.over('#8a8680', band(0.88, 1.02))
        cv.shape(line([(0.5, 0.0), (0.62, 0.64)], 0.012), '#e8e2d0', bevel=0, shadow=0.3, outline=0.6)
        cv.shape(ell(0.625, 0.68, 0.06), rgrad(0.60, 0.66, 0.07, '#fff0a0', '#a8701c'), bevel=0.025, gloss=0.8, shadow=0.5, outline=0.7, grad=0)
        cv.add('#ffe8b0', lines(dashed([(0.36 + 0.40 * t, 0.86 + 0.03 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)], 0.04, 0.025), 0.008) * 0.7)
        fardier(cv, 0.24, 0.90, 0.36)
        return fin(cv, 'gold', 'gold')
    # the old priory church of Saint-Martin-des-Champs, about 1850: a lecture among the machines
    cv.fill(vgrad('#5a5a62', '#2e2e34'))
    for k, z in enumerate((5.0, 3.4, 2.4, 1.7, 1.25)):
        w, h = 1.6 / z, 1.3 / z
        cx, base = 0.5, 0.42 + 0.50 / z
        a = sub(gothic_m(cx, base, w + 0.10 / z, h + 0.1 / z), gothic_m(cx, base + 0.01, w - 0.02 / z, h - 0.02 / z))
        cv.shape(a, mix('#6a6a70', '#c8c4bc', 1 - k / 6.0), bevel=0.01 / z * 2, gloss=0.3, shadow=0.4, outline=0.55)
        for sx in (-1, 1):
            cv.shape(rect(cx + sx * w / 2 - 0.05 / z, base - h * 0.62, cx + sx * w / 2 + 0.05 / z, base), mix('#5a5a60', '#b8b4ac', 1 - k / 6.0),
                     bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55)
    win = gothic_m(0.5, 0.40, 0.09, 0.24)
    cv.over(vgrad('#3a5ad0', '#8a3aa0', 0.16, 0.40), win)
    cv.add('#a8c0ff', win * np.clip((noise(cv.rng, 40, 1) - 0.5) * 3, 0, 1) * 0.4)
    persp_floor(cv, 0.68, 0.5, 0.40, '#a8a49c', '#8a867e', a=3.0, b=3.0, grout='#5a5650')
    cv.add('#ffcf8a', rmask(0.5, 0.60, 0.9) ** 2 * 0.18)
    # loom and model bridge in the back
    cv.shape(union(rects([(0.80, 0.46, 0.82, 0.68), (1.02, 0.46, 1.04, 0.68), (0.80, 0.46, 1.04, 0.48), (0.80, 0.58, 1.04, 0.60)]),
                   lines([[(0.83 + 0.012 * k, 0.48), (0.83 + 0.012 * k, 0.58)] for k in range(17)], 0.002)), '#6a4a2a', bevel=0, shadow=0.3, outline=0.5)
    cv.shape(rect(0.18, 0.60, 0.40, 0.62), '#5a3a20', bevel=0.004, shadow=0.3, outline=0.5)
    cv.shape(union(rect(0.20, 0.57, 0.38, 0.585), lines([[(0.20 + 0.03 * k, 0.585), (0.215 + 0.03 * k, 0.55), (0.23 + 0.03 * k, 0.585)] for k in range(6)], 0.003)),
             '#b8bcc4', bevel=0, shadow=0.2, outline=0.45)
    # the pendulum
    cv.shape(line([(0.5, -0.02), (0.57, 0.64)], 0.003), '#2a2a30', bevel=0, shadow=0, outline=0.3)
    cv.shape(ell(0.57, 0.66, 0.025), rgrad(0.56, 0.65, 0.03, '#fff0a0', '#a8701c'), bevel=0.01, gloss=0.8, shadow=0.4, outline=0.6, grad=0)
    cv.add('#ffe8b0', lines(dashed([(0.38 + 0.24 * t, 0.735 + 0.012 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)], 0.015, 0.01), 0.003) * 0.6)
    fardier(cv, -0.08, 0.86, 0.36)
    # the lecturer and his working model
    cv.shape(rect(0.62, 0.64, 0.80, 0.67), '#5a3a20', bevel=0.004, shadow=0.35, outline=0.55)
    cv.shape(union(ring(0.66, 0.59, 0.035, 0.035, 0.008), line([(0.66, 0.59), (0.75, 0.55)], 0.006), rect(0.74, 0.55, 0.76, 0.64)), '#d8a840', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(rect(0.86, 0.72, 0.96, 0.92), '#5a3a20', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.55)
    lit = ('#ffd890', -1, -0.3, 0.5)
    lc = P(cv, 0.92, 0.88, 0.40, -1, '#1e1c22', 'light', hat='hair', hatc='#3a2a1a', hand=(0.78, 0.55), robe=0.3, legc='#1e1c22', lit=lit)
    # the crowd of workers in blue smocks and craftsmen in caps
    for (x, s, cl, hk) in ((0.08, 0.34, '#3a5a9a', 'flatcap'), (0.20, 0.36, '#4a6aa8', 'flatcap'), (0.33, 0.34, '#5a4a3a', 'flatcap'), (0.44, 0.38, '#3a5a9a', 'beret'),
                           (0.56, 0.36, '#2e4a86', 'flatcap'), (0.68, 0.34, '#6a5a44', 'flatcap'), (1.06, 0.36, '#3a5a9a', 'flatcap'), (1.18, 0.34, '#4a6aa8', 'beret')):
        b = 1.02 + (x * 7 % 1) * 0.02
        w = P(cv, x, b, s, 1 if x < 0.9 else -1, cl, 'light', legc='#2a2a30', robe=0.3, lit=lit)
        headwear(cv, w['head'], 1 if x < 0.9 else -1, hk, '#2a2a30')
    return fin(cv, 'gold', 'gold')


@reg()
def hz_cooperative_store():
    cv = Canvas(8228)
    cv.fill(vgrad('#5a9ad8', '#d8ecf8', 0.0, 0.3))
    fa = rect(0.06, 0.12, 0.94, 0.94)
    cv.shape(fa, '#b45a3c', bevel=0.012, shadow=0.45, outline=0.65)
    bricks(cv, fa, 0.06, 0.94, 0.12, 0.94, 0.07, 0.035, '#6a2c18', 0.35, 0.004)
    cv.shape(rect(0.12, 0.48, 0.88, 0.94), '#2e6a3e', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.65)
    wm = rect(0.16, 0.54, 0.56, 0.86)
    cv.shape(wm, vgrad('#e8f0f0', '#a8bcc0', 0.54, 0.86), bevel=0.006, depth=-0.8, gloss=0.2, shadow=0, outline=0.55)
    for (x, c) in ((0.23, '#f2ead4'), (0.33, '#e8dcbc')):
        cv.shape(union(ell(x, 0.80, 0.05, 0.06), rect(x - 0.035, 0.72, x + 0.035, 0.80), ell(x, 0.72, 0.035, 0.015)), c, bevel=0.012, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(union(rect(0.445, 0.66, 0.455, 0.84), line([(0.40, 0.67), (0.50, 0.67)], 0.008), ell(0.40, 0.72, 0.03, 0.012) * band(0.72, 1), ell(0.50, 0.72, 0.03, 0.012) * band(0.72, 1),
                   rect(0.42, 0.835, 0.48, 0.85)), '#c8a040', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.55)
    cv.shape(rect(0.62, 0.54, 0.82, 0.94), '#244a30', bevel=0.008, gloss=0.3, shadow=0, outline=0.6)
    cv.shape(ell(0.785, 0.75, 0.012), '#c8a040', bevel=0.004, gloss=0.7, shadow=0, outline=0.4)
    aw = poly([(0.10, 0.48), (0.90, 0.48), (0.86, 0.40), (0.14, 0.40)])
    stripes = rects([(x, 0.38, x + 0.05, 0.50) for x in np.arange(0.10, 0.90, 0.10)])
    cv.shape(aw, '#f2ead4', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.65)
    cv.over('#2e8a4a', stripes * aw * 0.95)
    sk = union(ell(0.72, 0.30, 0.07, 0.07) * band(-1, 0.33), rect(0.65, 0.30, 0.79, 0.34))
    cv.shape(sk, agrad('#ffe08a', '#b07a1c', 55), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.65)
    cv.mul(lines([[(0.655, 0.25 + 0.025 * k), (0.785, 0.25 + 0.025 * k)] for k in range(4)], 0.005) * sk, 0.4)
    cv.over('#3a2a10', ell(0.72, 0.325, 0.014))
    return fin(cv, 'steel')


@reg()
def hz_cooperative_dairy():
    cv = Canvas(8229)
    K.sky(cv, 'day', ground='#5a9a3a', horizon=0.76)
    K.hills(cv, 0.70, '#6aa44a', 0.04)
    cv.over(vgrad('#6aa84a', '#3a6a2a', 0.76, 1.0), band(0.80, 1.02))
    K.puff(cv, 0.84, 0.13, 0.08, n=4, drift=(0.04, -0.03))
    cv.shape(rect(0.76, 0.16, 0.86, 0.80), '#a8482e', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65)
    bricks(cv, rect(0.76, 0.16, 0.86, 0.80), 0.76, 0.86, 0.16, 0.80, 0.04, 0.02, '#5a2010', 0.4, 0.003)
    cv.shape(rect(0.75, 0.14, 0.87, 0.18), '#8a3a24', bevel=0.006, shadow=0.3, outline=0.6)
    bd = rect(0.24, 0.46, 0.74, 0.82)
    cv.shape(bd, vgrad('#fbfbf6', '#c8ccc8', 0.46, 0.82), bevel=0.012, gloss=0.3, shadow=0.5, outline=0.65)
    cv.shape(poly([(0.20, 0.48), (0.49, 0.30), (0.78, 0.48)]), '#c0482e', bevel=0.02, gloss=0.3, shadow=0.45, outline=0.65)
    cv.mul(lines([[(0.25 + 0.04 * k, 0.47), (0.49, 0.31)] for k in range(13)], 0.004), 0.15)
    cv.shape(rect(0.42, 0.62, 0.56, 0.82), '#5a6a7a', bevel=0.006, gloss=0.3, shadow=0, outline=0.55)
    cv.shape(rects([(0.28, 0.56, 0.36, 0.64), (0.62, 0.56, 0.70, 0.64)]), '#4a6a8a', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(rect(0.06, 0.80, 0.42, 0.86), '#8a5a30', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
    for x in (0.12, 0.36):
        cv.shape(ring(x, 0.88, 0.04, 0.04, 0.014), '#4a3020', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.6)
    for x in (0.12, 0.22, 0.32):
        cv.shape(union(rect(x - 0.035, 0.70, x + 0.035, 0.80), rect(x - 0.02, 0.665, x + 0.02, 0.70), rect(x - 0.03, 0.655, x + 0.03, 0.67)),
                 hgrad('#f2f4f6', '#8a929a', x - 0.035, x + 0.035), bevel=0.01, gloss=0.8, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg()
def hz_union_hiring_hall():
    cv = Canvas(8230)
    cv.fill(vgrad('#b4c0b0', '#8a968a'))
    cv.over(vgrad('#5a6a5a', '#3a463a', 0.72, 1.0), band(0.72, 1.02))
    cv.shape(ell(0.5, 0.17, 0.10), '#2a2a2a', bevel=0.02, gloss=0.6, shadow=0.5, outline=0.65)
    cv.shape(ell(0.5, 0.17, 0.08), '#fbfbf4', bevel=0.012, gloss=0.3, shadow=0, outline=0.4)
    cv.over('#2a2a2a', lines([[(0.5 + 0.065 * math.cos(a), 0.17 + 0.065 * math.sin(a)), (0.5 + 0.075 * math.cos(a), 0.17 + 0.075 * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.008))
    cv.shape(lines([[(0.5, 0.17), (0.5, 0.115)], [(0.5, 0.17), (0.54, 0.19)]], 0.01), '#1a1a1a', bevel=0, shadow=0.2, outline=0.3)
    cv.shape(rect(0.08, 0.29, 0.92, 0.70), '#6a4a2a', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.65)
    bb = rect(0.11, 0.32, 0.89, 0.67)
    cv.shape(bb, vgrad('#2a3a32', '#1a2620', 0.32, 0.67), bevel=0.006, depth=-0.8, gloss=0, shadow=0, outline=0.5)
    gl = lines([[(0.11, 0.32 + 0.07 * k), (0.89, 0.32 + 0.07 * k)] for k in range(1, 5)] + [[(0.11 + 0.26 * k, 0.32), (0.11 + 0.26 * k, 0.67)] for k in (1, 2)], 0.005)
    cv.over('#e8eee8', gl * bb * 0.7)
    tl = []
    for c in range(3):
        for r_ in range(5):
            n = 1 + (c * 5 + r_ * 3) % 4
            for k in range(n):
                x = 0.15 + 0.26 * c + 0.035 * k
                tl.append([(x, 0.335 + 0.07 * r_), (x + 0.005, 0.38 + 0.07 * r_)])
            if (c + r_) % 3 == 0:
                tl.append([(0.14 + 0.26 * c, 0.37 + 0.07 * r_), (0.30 + 0.26 * c, 0.345 + 0.07 * r_)])
    cv.over('#f6f8f2', lines(tl, 0.008) * bb * 0.9)
    cv.shape(rect(0.10, 0.76, 0.90, 0.79), '#5a3a20', bevel=0.006, shadow=0.4, outline=0.6)
    cv.shape(ells([(0.34, 0.80, 0.014, 0.014), (0.66, 0.80, 0.014, 0.014)]), '#3a2a1a', bevel=0.004, shadow=0.3, outline=0.5)
    hk = union(rect(0.29, 0.80, 0.39, 0.83), line([(0.34, 0.83), (0.34, 0.88)], 0.014), arc(0.315, 0.88, 0.025, 0.03, -20, 180, 0.014))
    cv.shape(hk, '#9aa2aa', bevel=0.006, gloss=0.7, shadow=0.45, outline=0.65)
    cv.shape(rr(0.34, 0.815, 0.11, 0.03, 0, 0.012), '#8a5a30', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    cp = union(ell(0.66, 0.84, 0.08, 0.045) * band(-1, 0.86), ell(0.70, 0.865, 0.06, 0.016))
    cv.shape(cp, '#3a4a7a', bevel=0.015, gloss=0.3, shadow=0.5, outline=0.65)
    return fin(cv, 'steel')


def clasped_hands(cx, cy, s):
    """A handshake: two forearms rising from left and right, the hands clasped in the middle, one thumb on top."""
    la = line([(cx - s * 0.62, cy + s * 0.30), (cx - s * 0.10, cy + s * 0.02)], s * 0.26)
    ra = line([(cx + s * 0.62, cy + s * 0.30), (cx + s * 0.10, cy + s * 0.02)], s * 0.26)
    hands = ell(cx, cy - s * 0.02, s * 0.26, s * 0.17)
    thumb = ell(cx - s * 0.04, cy - s * 0.19, s * 0.13, s * 0.07)
    return union(la, ra, hands, thumb)


@reg()
def hz_fair_trade_cooperative():
    cv = Canvas(8231)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#4a5a2a', '#141c0a'))
    sack = spline_poly([(0.22, 0.30), (0.50, 0.25), (0.78, 0.30), (0.84, 0.60), (0.78, 0.90), (0.50, 0.93), (0.22, 0.90), (0.16, 0.60)])
    cv.shape(sack, vgrad('#d8b47a', '#9a7442', 0.25, 0.93), bevel=0.05, gloss=0.2, shadow=0.6, outline=0.7, grad=0)
    cv.mul(union(lines([[(x, 0.26), (x, 0.93)] for x in np.arange(0.18, 0.84, 0.03)], 0.004), lines([[(0.16, y), (0.84, y)] for y in np.arange(0.28, 0.93, 0.03)], 0.004)) * sack, 0.15)
    lip = ell(0.5, 0.29, 0.26, 0.07)
    cv.shape(lip, '#c8a46a', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.65)
    cv.shape(ell(0.5, 0.29, 0.21, 0.045), '#4a2a14', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.5)
    cv.shape(ells([(0.40 + 0.05 * k + 0.02 * (k % 2), 0.28 + 0.012 * (k % 3), 0.022, 0.014) for k in range(5)]), '#6a3a1a', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    cv.over('#3a2410', ring(0.5, 0.60, 0.16, 0.16, 0.016) * 0.85)
    cv.over('#3a2410', clasped_hands(0.5, 0.60, 0.23) * 0.85)
    cv.over('#c8a46a', lines([[(0.5 - 0.23 * 0.40, 0.60 + 0.23 * 0.07), (0.5 - 0.23 * 0.30, 0.60 + 0.23 * 0.29)],
                              [(0.5 + 0.23 * 0.40, 0.60 + 0.23 * 0.07), (0.5 + 0.23 * 0.30, 0.60 + 0.23 * 0.29)]], 0.008) * 0.9)
    for (x, y) in ((0.78, 0.88), (0.86, 0.84), (0.84, 0.92), (0.72, 0.93), (0.91, 0.90)):
        cv.shape(ell(x, y, 0.032, 0.028), rgrad(x - 0.01, y - 0.01, 0.04, '#ff6a5a', '#9a1414'), bevel=0.014, gloss=0.8, shadow=0.45, outline=0.6, grad=0)
    cv.shape(lens((0.70, 0.84), (0.86, 0.76), 0.03), '#3a8a3a', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg()
def hz_platform_cooperative():
    cv = Canvas(8232)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#cfe8d8', '#4a8a6a'))
    cv.shape(rrect(0.29, 0.08, 0.71, 0.92, 0.06), '#22262c', bevel=0.02, gloss=0.6, shadow=0.6, outline=0.7)
    scr = rrect(0.32, 0.15, 0.68, 0.84, 0.02)
    cv.shape(scr, vgrad('#4a9ae8', '#1a4a98', 0.15, 0.84), bevel=0.006, depth=-0.6, gloss=0.2, shadow=0, outline=0.4)
    cx, cy, R_ = 0.5, 0.49, 0.125
    cv.over('#ffffff', ring(cx, cy, R_, R_, 0.008) * 0.85)
    for k in range(6):
        a = -math.pi / 2 + 2 * math.pi * k / 6
        x, y = cx + R_ * math.cos(a), cy + R_ * math.sin(a)
        cv.shape(union(ell(x, y - 0.018, 0.016), ell(x, y + 0.018, 0.026, 0.02) * band(-1, y + 0.03)), '#ffffff', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.45)
    cv.shape(union(rect(cx - 0.035, cy - 0.005, cx + 0.035, cy + 0.045), poly([(cx - 0.05, cy), (cx, cy - 0.045), (cx + 0.05, cy)])), '#4ad06a', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.5)
    cv.over('#1a4a98', rect(cx - 0.01, cy + 0.02, cx + 0.01, cy + 0.045))
    cv.shape(rrect(0.44, 0.105, 0.56, 0.118, 0.006), '#3a3e46', bevel=0.003, shadow=0, outline=0.3)
    cv.add('#ffffff', poly([(0.34, 0.16), (0.46, 0.16), (0.34, 0.40)]) * 0.12)
    return fin(cv, 'steel')


def shopfront_night(cv, x0, x1, y0, y1, glow='#f0c060'):
    inner = rect(x0, y0, x1, y1)
    cv.over(vgrad(lighten(glow, 0.2), darken(glow, 0.35), y0, y1), inner)
    return inner


@reg(True)
def hz_rochdale_pioneers():
    cv = Canvas(8233)
    if ICON:
        cv.fill(vgrad('#1a1e30', '#3a3448', 0.0, 0.3))
        fa = rect(0.06, 0.10, 0.94, 0.94)
        cv.shape(fa, '#4a2a1e', bevel=0.012, shadow=0.45, outline=0.65)
        bricks(cv, fa, 0.06, 0.94, 0.10, 0.94, 0.07, 0.035, '#24120a', 0.45, 0.004)
        cv.shape(rect(0.18, 0.20, 0.82, 0.32), '#efe4c8', bevel=0.01, gloss=0.2, shadow=0.4, outline=0.65)
        cv.over('#7a4a2a', sub(rect(0.20, 0.215, 0.80, 0.305), rect(0.21, 0.225, 0.79, 0.295)) * 0.6)
        cv.shape(rect(0.14, 0.40, 0.86, 0.90), '#2a1e16', bevel=0.012, shadow=0.4, outline=0.65)
        w_ = shopfront_night(cv, 0.18, 0.56, 0.44, 0.82)
        cv.glow(w_, '#ffb850', 0.05, 0.5)
        cv.over('#3a2414', union(rect(0.18, 0.62, 0.56, 0.635), rect(0.365, 0.44, 0.375, 0.82)))
        for x in (0.25, 0.32):
            cv.shape(union(ell(x, 0.79, 0.035, 0.035), rect(x - 0.025, 0.73, x + 0.025, 0.79)), '#e8dcbc', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
        cv.shape(rect(0.42, 0.75, 0.53, 0.82), '#8a5a2a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
        cv.shape(rects([(0.44, 0.69, 0.452, 0.75), (0.47, 0.70, 0.482, 0.75), (0.50, 0.69, 0.512, 0.75)]), '#f6f0dc', bevel=0.002, shadow=0, outline=0.4)
        cv.shape(rect(0.62, 0.46, 0.80, 0.90), '#3a2414', bevel=0.008, gloss=0.3, shadow=0, outline=0.6)
        cv.over('#ffc060', rect(0.65, 0.50, 0.77, 0.62) * 0.9)
        cv.shape(union(line([(0.88, 0.36), (0.80, 0.36)], 0.008), ell(0.80, 0.40, 0.025, 0.035)), '#2a2a2a', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.5)
        cv.glow(ell(0.80, 0.40, 0.015), '#ffd070', 0.04, 0.9)
        cv.add('#fff0c0', ell(0.80, 0.40, 0.012))
        return fin(cv, 'gold', 'gold')
    # Toad Lane, Rochdale, 21 December 1844: the store opens by candlelight
    cv.fill(vgrad('#14182a', '#2a2a3a', 0.0, 0.1))
    fa = band(0.06, 0.88)
    cv.shape(fa, vgrad('#4a2a1e', '#3a2016', 0.06, 0.88), bevel=0.006, shadow=0.3, outline=0.5)
    bricks(cv, fa, XMIN, XMAX, 0.06, 0.88, 0.06, 0.03, '#1e0e08', 0.5, 0.003)
    for x in (-0.18, 0.02, 0.98, 1.16):
        cv.shape(rect(x - 0.05, 0.12, x + 0.05, 0.26), '#1a1e2a', bevel=0.004, depth=-0.6, shadow=0, outline=0.5)
    cv.over('#e8a050', rect(1.11, 0.13, 1.21, 0.25) * 0.5)
    cv.shape(rect(0.26, 0.14, 0.74, 0.24), '#e6dcc0', bevel=0.008, gloss=0.2, shadow=0.4, outline=0.6)
    cv.over('#6a4a2a', sub(rect(0.28, 0.155, 0.72, 0.225), rect(0.29, 0.165, 0.71, 0.215)) * 0.5)
    sh = shopfront_night(cv, 0.20, 0.80, 0.30, 0.86)
    cv.over('#7a4a24', rect(0.20, 0.30, 0.80, 0.50) * 0.35)
    cv.shape(rects([(0.22, 0.38, 0.78, 0.395), (0.22, 0.47, 0.78, 0.485)]), '#5a3418', bevel=0.003, shadow=0.3, outline=0.45)
    for k, x in enumerate(np.arange(0.24, 0.77, 0.05)):
        cv.shape(rect(x, 0.33 + 0.01 * (k % 2), x + 0.03, 0.38), ('#c8a060', '#8a5a2a', '#e8dcc0')[k % 3], bevel=0.003, shadow=0.2, outline=0.4)
        cv.shape(rect(x + 0.005, 0.425, x + 0.035, 0.47), ('#6a8a9a', '#c8a060', '#8a3a2a')[k % 3], bevel=0.003, shadow=0.2, outline=0.4)
    lit = ('#ffd890', 0, -1, 0.5)
    for (x, cl, hk, hc) in ((0.30, '#4a4a5a', 'flatcap', '#2a2a2a'), (0.42, '#6a3a3a', 'shawl', '#5a3a4a'), (0.55, '#3a4a3a', 'flatcap', '#3a3028'), (0.68, '#5a4a3a', 'shawl', '#3a3a5a')):
        pp = seated_upper(cv, x, 0.53, 0.44, 1 if x < 0.5 else -1, cl, SK['pale'], hat='hair', hatc='#3a2a1a')
        headwear(cv, pp['head'], 1 if x < 0.5 else -1, hk, hc)
    cv.shape(rect(0.22, 0.70, 0.78, 0.86), vgrad('#7a4a24', '#4a2a14', 0.70, 0.86), bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6)
    for (x, c) in ((0.28, '#efe6cc'), (0.36, '#e2d4b0')):
        cv.shape(union(ell(x, 0.68, 0.04, 0.045), rect(x - 0.03, 0.62, x + 0.03, 0.68), ell(x, 0.62, 0.03, 0.01)), c, bevel=0.01, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(union(rect(0.47, 0.64, 0.53, 0.70), ell(0.5, 0.64, 0.03, 0.01)), '#c8a060', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.55)
    cv.over('#f2e6a0', ell(0.5, 0.64, 0.024, 0.007))
    cv.shape(poly([(0.60, 0.70), (0.66, 0.70), (0.63, 0.58)]), '#fbfaf4', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55)
    cv.over('#2a4aa0', poly([(0.60, 0.70), (0.66, 0.70), (0.655, 0.675), (0.605, 0.675)]))
    for x in (0.72, 0.25):
        cv.shape(rect(x - 0.006, 0.60, x + 0.006, 0.70), '#f6f0dc', bevel=0.003, shadow=0.2, outline=0.4)
        K.flame(cv, x, 0.60, 0.035)
    cv.glow(sh, '#ffb850', 0.08, 0.35)
    for (x0, x1) in ((0.10, 0.20), (0.80, 0.90)):
        cv.shape(rect(x0, 0.30, x1, 0.86), '#2e3a34', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
        cv.mul(lines([[(x, 0.31), (x, 0.85)] for x in np.linspace(x0 + 0.02, x1 - 0.02, 3)], 0.004), 0.35)
    # wet cobbles and the neighbours peering in
    st = band(0.86, 1.02)
    cv.over(vgrad('#2a2a30', '#14141a', 0.86, 1.0), st)
    cob = ells([(XMIN + (XMAX - XMIN) * cv.rng.random(), 0.87 + 0.13 * cv.rng.random(), 0.02, 0.008) for _ in range(160)])
    cv.add('#5a5a6a', cob * st * 0.35)
    cv.add('#ffb850', blur(rect(0.24, 0.86, 0.76, 1.02), 0.02) * st * np.clip((noise(cv.rng, 30, 2) - 0.4) * 2, 0, 1) * 0.35)
    for (x, s, d, cl, hk) in ((-0.02, 0.46, 1, '#3a3440', 'shawl'), (-0.16, 0.42, 1, '#2a2a30', 'flatcap'), (1.04, 0.48, -1, '#34302a', 'flatcap')):
        nb = P(cv, x, 0.99, s, d, cl, 'pale', legc='#1e1e22', robe=0.0 if hk == 'shawl' else None, lit=('#ffb850', d, -0.2, 0.6))
        headwear(cv, nb['head'], d, hk, '#4a3a4a' if hk == 'shawl' else '#1e1e22')
    cv.add('#8a90a8', lines([[(x, y), (x - 0.01, y + 0.04)] for x, y in zip(XMIN + (XMAX - XMIN) * cv.rng.random(140), cv.rng.random(140))], 0.0015) * 0.25)
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_maison_du_peuple():
    cv = Canvas(8234)
    if ICON:
        cv.fill(vgrad('#2a1e5a', '#c86a9a', 0.0, 0.9))
        yk = lambda y0: (lambda x: y0 - 0.05 * (1 - ((x - 0.5) / 0.45) ** 2))
        for (y0, y1, lit_) in ((0.24, 0.40, True), (0.42, 0.58, False), (0.60, 0.76, True), (0.78, 0.94, False)):
            pts_t = [(x, yk(y0)(x)) for x in np.linspace(0.06, 0.94, 30)]
            pts_b = [(x, yk(y1)(x)) for x in np.linspace(0.94, 0.06, 30)]
            pm = poly(pts_t + pts_b)
            cv.over(vgrad('#ffe0a0', '#e8a050', y0 - 0.05, y1) if lit_ else vgrad('#6a7ab0', '#3a3a70', y0 - 0.05, y1), pm)
            cv.add('#ffffff', pm * 0.08)
        for x in np.linspace(0.06, 0.94, 10):
            cv.shape(line([(x, 0.19 - 0.05 * (1 - ((x - 0.5) / 0.45) ** 2)), (x, 0.95)], 0.014), '#f6f6f2', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.5)
        for y0 in (0.22, 0.41, 0.59, 0.77):
            cv.shape(line([(x, yk(y0)(x)) for x in np.linspace(0.04, 0.96, 30)], 0.018), '#fbfbf6', bevel=0.004, gloss=0.5, shadow=0.35, outline=0.55)
        cv.shape(line([(x, yk(0.16)(x)) for x in np.linspace(0.06, 0.94, 30)], 0.05), '#d02a2a', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
        return fin(cv, 'gold', 'gold')
    # Brussels, about 1900: the curving iron-and-glass front of the House of the People in the evening
    cv.fill(vgrad('#1e1648', '#c86a98', 0.0, 0.85))
    for (x0, x1) in ((XMIN - 0.1, 0.0), (1.0, XMAX + 0.1)):
        cv.shape(rect(x0, 0.20, x1, 0.88), '#7a3a2a', bevel=0.006, shadow=0.3, outline=0.5)
        cv.over('#ffc870', rects([(x, y, x + 0.035, y + 0.05) for x in np.arange(x0 + 0.03, x1 - 0.03, 0.07) for y in (0.28, 0.42, 0.56, 0.70)]) * 0.8)
    yk = lambda y0, x: y0 - 0.05 * (1 - ((x - 0.5) / 0.52) ** 2)
    for (y0, y1, c0, c1) in ((0.18, 0.36, '#fff0b8', '#ffc060'), (0.38, 0.54, '#8a90c8', '#4a4a88'), (0.56, 0.70, '#ffd890', '#e8a050'), (0.72, 0.88, '#ffe0a0', '#d88a40')):
        pm = poly([(x, yk(y0, x)) for x in np.linspace(0.0, 1.0, 40)] + [(x, yk(y1, x)) for x in np.linspace(1.0, 0.0, 40)])
        cv.over(vgrad(c0, c1, y0 - 0.05, y1), pm)
    cv.glow(poly([(x, yk(0.18, x)) for x in np.linspace(0.0, 1.0, 40)] + [(x, yk(0.36, x)) for x in np.linspace(1.0, 0.0, 40)]), '#ffd890', 0.05, 0.4)
    for x in np.linspace(0.0, 1.0, 18):
        cv.shape(line([(x, yk(0.14, x)), (x, 0.88)], 0.006), '#f6f6f2', bevel=0.002, gloss=0.5, shadow=0.25, outline=0.45)
    for y0 in (0.17, 0.37, 0.55, 0.71):
        cv.shape(line([(x, yk(y0, x)) for x in np.linspace(-0.01, 1.01, 40)], 0.012), '#fbfbf6', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.5)
        cv.over('#e8e8e2', lines([[(x, yk(y0, x) + 0.008), (x + 0.02, yk(y0, x + 0.02) + 0.03), (x + 0.04, yk(y0, x + 0.04) + 0.008)] for x in np.arange(0.0, 0.98, 0.04)], 0.0025) * 0.7)
    cv.shape(line([(x, yk(0.12, x)) for x in np.linspace(0.0, 1.0, 40)], 0.035), '#d02a2a', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.55)
    cv.shape(line([(x, yk(0.09, x)) for x in np.linspace(-0.01, 1.01, 40)], 0.02), '#e8e8e2', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    for x in (0.16, 0.38, 0.62, 0.84):
        y = yk(0.37, x)
        cv.shape(poly([(x - 0.025, y), (x + 0.025, y), (x + 0.025, y + 0.15), (x, y + 0.13), (x - 0.025, y + 0.15)]), '#d42a2a', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.55)
    st = band(0.88, 1.02)
    cv.over(vgrad('#4a3a5a', '#1e1828', 0.88, 1.0), st)
    cv.add('#ffc870', blur(rect(0.0, 0.88, 1.0, 1.02), 0.02) * st * 0.25)
    rng = cv.rng
    for k in range(18):
        x = XMIN + 0.05 + (XMAX - XMIN - 0.1) * rng.random()
        b = 0.90 + 0.10 * rng.random()
        s = (0.12 + 0.12 * (b - 0.9) / 0.1) * (0.6 if rng.random() < 0.25 else 1.0)
        d = 1 if x < 0.5 else -1
        cl = ('#2a2a34', '#3a2a2a', '#2a3440', '#4a3a2a')[k % 4]
        tiny(cv, x, b, s, cl, SK['pale'], d, arm=20, robe=(k % 3 == 0), hat='broad' if k % 5 == 0 else None, hatc='#1e1e22')
    return fin(cv, 'gold', 'gold')


@reg()
def hz_venture_capital_firm():
    cv = Canvas(8235)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3a5a48', '#121e18'))
    cv.shape(poly([(0.16, 0.56), (0.84, 0.56), (0.80, 0.26), (0.20, 0.26)]), '#6a3a1e', bevel=0.02, gloss=0.3, shadow=0.5, outline=0.7)
    cv.shape(poly([(0.21, 0.53), (0.79, 0.53), (0.76, 0.30), (0.24, 0.30)]), '#3a1e0e', bevel=0.01, depth=-0.8, gloss=0, shadow=0, outline=0.5)
    coins = ells([(0.30 + 0.06 * k + 0.01 * (k % 2), 0.56 - 0.025 * abs(k - 3) - 0.02 * (k % 2), 0.05, 0.022) for k in range(7)] +
                 [(0.38 + 0.06 * k, 0.51 - 0.02 * abs(k - 2), 0.05, 0.022) for k in range(5)])
    cv.shape(coins, agrad('#fff0a0', '#b07a1c', 50), bevel=0.012, gloss=0.8, shadow=0.35, outline=0.6)
    cv.shape(ribbon(bez((0.5, 0.50), (0.48, 0.36), (0.52, 0.22), 16), 0.018, 0.012), '#4a9a3a', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(union(lens((0.51, 0.25), (0.66, 0.17), 0.04), lens((0.51, 0.27), (0.37, 0.20), 0.035)), agrad('#8ae06a', '#2a7a2a', 45), bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6)
    box = rect(0.14, 0.56, 0.86, 0.90)
    cv.shape(box, vgrad('#9a5a2c', '#5a2e14', 0.56, 0.90), bevel=0.025, gloss=0.4, shadow=0.6, outline=0.7)
    cv.mul(lines([[(0.16, 0.60), (0.84, 0.60)], [(0.16, 0.86), (0.84, 0.86)]], 0.004) * box, 0.35)
    for x in (0.30, 0.70):
        cv.shape(rrect(x - 0.035, 0.585, x + 0.035, 0.635, 0.008), '#e8c050', bevel=0.008, gloss=0.8, shadow=0.3, outline=0.6)
    cv.shape(sub(rrect(0.40, 0.64, 0.60, 0.72, 0.03), rrect(0.43, 0.66, 0.57, 0.70, 0.015)), '#4a2410', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg()
def hz_startup_incubator():
    cv = Canvas(8236)
    cv.fill(vgrad('#2a2a5a', '#d88a6a', 0.0, 0.62))
    fa = rect(0.04, 0.34, 0.96, 0.80)
    cv.shape(fa, '#a84a30', bevel=0.012, shadow=0.45, outline=0.65)
    bricks(cv, fa, 0.04, 0.96, 0.34, 0.80, 0.06, 0.03, '#5a2010', 0.35, 0.003)
    cv.shape(polys([[(x, 0.34), (x, 0.22), (x + 0.15, 0.34)] for x in np.arange(0.04, 0.95, 0.15)]), '#5a5e66', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
    cv.add('#bcd8ff', polys([[(x + 0.005, 0.33), (x + 0.005, 0.25), (x + 0.04, 0.28), (x + 0.04, 0.33)] for x in np.arange(0.04, 0.95, 0.15)]) * 0.4)
    cells = []
    for r_ in range(2):
        for c in range(6):
            cells.append((0.08 + 0.145 * c, 0.40 + 0.18 * r_, 0.08 + 0.145 * c + 0.12, 0.40 + 0.18 * r_ + 0.14))
    cm = rects(cells)
    cv.shape(cm, vgrad('#ffe0a0', '#e89a40', 0.40, 0.76), bevel=0.004, depth=-0.6, gloss=0.2, shadow=0, outline=0.55)
    cv.glow(cm, '#ffc060', 0.03, 0.45)
    cv.mul(lines([[(a + 0.06, b), (a + 0.06, d)] for (a, b, c, d) in cells], 0.004) * cm, 0.4)
    cv.over(vgrad('#4a4a50', '#24242a', 0.80, 1.0), band(0.80, 1.02))
    shell = sub(ell(0.5, 0.84, 0.14, 0.11), poly([(0.34, 0.80), (0.40, 0.76), (0.45, 0.80), (0.50, 0.75), (0.55, 0.80), (0.60, 0.76), (0.66, 0.80), (0.66, 0.60), (0.34, 0.60)]))
    cv.shape(shell, '#f6f2e6', bevel=0.03, gloss=0.5, shadow=0.55, outline=0.7)
    cv.shape(ribbon(bez((0.5, 0.82), (0.49, 0.74), (0.51, 0.66), 12), 0.016, 0.01), '#4a9a3a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(union(lens((0.51, 0.67), (0.62, 0.60), 0.03), lens((0.51, 0.68), (0.41, 0.62), 0.026)), agrad('#8ae06a', '#2a7a2a', 45), bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg()
def hz_garage_workshop():
    cv = Canvas(8237)
    cv.fill(vgrad('#1e2850', '#7a6a8a', 0.0, 0.7))
    cv.shape(poly([(0.04, 0.30), (0.50, 0.10), (0.96, 0.30)]), '#5a4a44', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(rect(0.06, 0.30, 0.94, 0.92), '#d8ccb4', bevel=0.012, shadow=0.45, outline=0.65)
    cv.mul(lines([[(0.06, y), (0.94, y)] for y in np.arange(0.34, 0.92, 0.04)], 0.004), 0.2)
    op = rect(0.16, 0.38, 0.84, 0.92)
    cv.shape(op, vgrad('#3a3a40', '#1a1a1e', 0.38, 0.92), bevel=0.01, depth=-0.8, gloss=0, shadow=0, outline=0.6)
    cv.shape(rect(0.14, 0.33, 0.86, 0.40), '#8a5a30', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6)
    cv.mul(lines([[(x, 0.335), (x, 0.395)] for x in np.arange(0.18, 0.86, 0.06)], 0.004), 0.35)
    cv.add('#ffe8a0', poly([(0.44, 0.42), (0.56, 0.42), (0.70, 0.72), (0.30, 0.72)]) * 0.15)
    cv.shape(union(line([(0.5, 0.40), (0.5, 0.44)], 0.004), ell(0.5, 0.45, 0.03, 0.015) * band(-1, 0.45)), '#4a4a50', bevel=0.003, shadow=0, outline=0.4)
    cv.glow(ell(0.5, 0.455, 0.012), '#fff0b0', 0.03, 0.8)
    cv.shape(rect(0.20, 0.70, 0.80, 0.75), '#9a6a3a', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(rects([(0.22, 0.75, 0.25, 0.92), (0.75, 0.75, 0.78, 0.92)]), '#6a4424', bevel=0.004, shadow=0.3, outline=0.55)
    os_ = rect(0.44, 0.56, 0.66, 0.70)
    cv.shape(os_, '#8a8e94', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.65)
    scr = rect(0.465, 0.58, 0.585, 0.68)
    cv.shape(scr, '#062a10', bevel=0.004, depth=-0.6, gloss=0, shadow=0, outline=0.5)
    wv = line([(0.47 + 0.11 * t, 0.63 - 0.03 * math.sin(t * 4 * math.pi)) for t in np.linspace(0, 1, 30)], 0.006)
    cv.glow(wv * scr, '#3aff6a', 0.012, 0.9)
    cv.add('#aaffbb', wv * scr)
    cv.glow(scr, '#3aff6a', 0.04, 0.3)
    cv.shape(ells([(0.62, 0.61, 0.012, 0.012), (0.62, 0.65, 0.012, 0.012)]), '#2a2a2e', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    cv.shape(line([(0.26, 0.69), (0.40, 0.66)], 0.012), '#2a5ab0', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(line([(0.40, 0.66), (0.43, 0.655)], 0.005), '#c8ccd2', bevel=0, gloss=0.7, shadow=0.2, outline=0.45)
    cv.shape(ring(0.30, 0.66, 0.025, 0.02, 0.006), '#8a8e94', bevel=0, shadow=0.2, outline=0.4)
    return fin(cv, 'steel')


@reg()
def hz_coworking_space():
    cv = Canvas(8238)
    cv.fill(vgrad('#efe8dc', '#c8bca8'))
    wb = rect(0.18, 0.18, 0.82, 0.46)
    cv.shape(rect(0.16, 0.16, 0.84, 0.48), '#a8acb0', bevel=0.006, shadow=0.4, outline=0.6)
    cv.shape(wb, '#fbfbf8', bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    cv.over('#e8742a', lines([[(0.24, 0.26), (0.36, 0.24), (0.44, 0.30)], [(0.50, 0.36), (0.62, 0.30)]], 0.008) * 0.85)
    cv.over('#2a6ab0', union(ring(0.68, 0.30, 0.05, 0.04, 0.007), lines([[(0.24, 0.38), (0.40, 0.38)], [(0.24, 0.42), (0.34, 0.42)]], 0.007)) * 0.85)
    for x in (0.26, 0.5, 0.74):
        cv.shape(line([(x, -0.02), (x, 0.12)], 0.004), '#3a3a3a', bevel=0, shadow=0, outline=0.3)
        lm = poly([(x - 0.07, 0.20), (x - 0.03, 0.12), (x + 0.03, 0.12), (x + 0.07, 0.20)])
        cv.shape(lm, '#f07a2a', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
        cv.add('#fff0c0', poly([(x - 0.07, 0.20), (x + 0.07, 0.20), (x + 0.16, 0.66), (x - 0.16, 0.66)]) * 0.1)
        cv.glow(ell(x, 0.205, 0.04, 0.012), '#fff0c0', 0.03, 0.8)
    top = poly([(0.10, 0.58), (0.90, 0.58), (0.98, 0.74), (0.02, 0.74)])
    cv.shape(union(top, rect(0.02, 0.74, 0.98, 0.78)), vgrad('#d8a86a', '#9a6a3a', 0.58, 0.78), bevel=0.01, gloss=0.4, shadow=0.5, outline=0.65)
    cv.shape(rects([(0.06, 0.78, 0.09, 0.96), (0.91, 0.78, 0.94, 0.96)]), '#6a4424', bevel=0.004, shadow=0.3, outline=0.55)
    for (x, y, w) in ((0.22, 0.66, 0.15), (0.50, 0.64, 0.15), (0.78, 0.66, 0.15)):
        cv.shape(poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 0.01, y - 0.11), (x - w / 2 + 0.01, y - 0.11)]), '#4a4e56', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.6)
        cv.over('#9ad0f0', poly([(x - w / 2 + 0.015, y - 0.01), (x + w / 2 - 0.015, y - 0.01), (x + w / 2 - 0.022, y - 0.10), (x - w / 2 + 0.022, y - 0.10)]) * 0.9)
        cv.shape(poly([(x - w / 2 - 0.02, y), (x + w / 2 + 0.02, y), (x + w / 2 + 0.03, y + 0.03), (x - w / 2 - 0.03, y + 0.03)]), '#c8ccd2', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55)
    for (x, y) in ((0.36, 0.70), (0.64, 0.69)):
        cv.shape(union(rect(x - 0.022, y - 0.05, x + 0.022, y), ell(x, y, 0.022, 0.008)), '#fbfbf6', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.55)
        cv.over('#5a3a1e', ell(x, y - 0.05, 0.018, 0.006))
    return fin(cv, 'steel')


@reg()
def hz_crowdfunding_platform():
    cv = Canvas(8239)
    cv.fill(rgrad(0.5, 0.35, 0.85, '#6a3aa8', '#1a0a30'))
    bx, by = 0.5, 0.25
    cv.glow(ell(bx, by, 0.12), '#fff0c0', 0.10, 0.9)
    cv.glow(ell(bx, by, 0.10), '#c080ff', 0.16, 0.5)
    bulb = union(ell(bx, by, 0.12, 0.12), poly([(bx - 0.07, by + 0.08), (bx + 0.07, by + 0.08), (bx + 0.05, by + 0.17), (bx - 0.05, by + 0.17)]))
    cv.shape(bulb, rgrad(bx - 0.03, by - 0.04, 0.16, '#ffffff', '#ffe890'), bevel=0.03, gloss=0.6, shadow=0, outline=0.5, grad=0)
    cv.shape(union(rect(bx - 0.05, by + 0.17, bx + 0.05, by + 0.22), ell(bx, by + 0.225, 0.03, 0.015)), '#a8acb4', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.55)
    cv.mul(lines([[(bx - 0.05, by + 0.185), (bx + 0.05, by + 0.18)], [(bx - 0.05, by + 0.205), (bx + 0.05, by + 0.20)]], 0.004), 0.4)
    path = [(0.5 + 0.10 * math.sin(t * 2.6 + 0.4), 0.80 - 0.40 * t) for t in np.linspace(0.05, 1.0, 9)]
    cv.shape(ells([(x, y, 0.035, 0.016) for (x, y) in path]), agrad('#fff0a0', '#b07a1c', 50), bevel=0.01, gloss=0.8, shadow=0.35, outline=0.6)
    hs, bs = [], []
    for k in range(9):
        x = 0.14 + 0.09 * k
        y = 0.90 + 0.02 * (k % 2)
        hs.append((x, y - 0.06, 0.022, 0.024))
        bs.append([(x - 0.035, y + 0.06), (x - 0.03, y - 0.03), (x + 0.03, y - 0.03), (x + 0.035, y + 0.06)])
    cv.shape(union(polys(bs), ells(hs)), '#e8d8ff', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg(True)
def hz_halle_freyssinet():
    cv = Canvas(8240)
    vx, vy = 0.5, 0.42
    if ICON:
        cv.fill(vgrad('#e8eef4', '#b8c0c8'))
        for z in (1.0, 1.4, 2.0, 2.9, 4.2, 6.0):
            w, h = 0.48 / z, 0.40 / z
            cv.shape(ring(vx, vy + 0.06 / z, w, h, 0.03 / z), '#f8f8f4', bevel=0.01 / z, gloss=0.4, shadow=0.35, outline=0.55)
        cv.add('#ffffff', poly([(vx - 0.07, 0.0), (vx + 0.07, 0.0), (vx + 0.006, vy - 0.02), (vx - 0.006, vy - 0.02)]) * 0.8)
        cv.over('#9ad0f8', poly([(vx - 0.05, 0.0), (vx + 0.05, 0.0), (vx + 0.004, vy - 0.02), (vx - 0.004, vy - 0.02)]) * 0.55)
        persp_floor(cv, 0.62, vx, vy, '#d8d4cc', '#c8c2b8', a=4.0, b=3.0)
        ds = []
        for z in (1.2, 1.7, 2.5, 3.6):
            y = vy + 0.40 / z
            for sx in (-1, 1):
                x = vx + sx * 0.22 / z
                ds.append((x - 0.06 / z, y - 0.015 / z, x + 0.06 / z, y + 0.015 / z))
        dm = rects(ds)
        cv.shape(dm, '#c89a5a', bevel=0.004, gloss=0.4, shadow=0.4, outline=0.55)
        cv.glow(dm, '#ffd890', 0.03, 0.6)
        cv.add('#fff0c0', dm * 0.3)
        return fin(cv, 'gold', 'gold')
    # inside the Halle Freyssinet: thin white vaults, skylights, desks and an old rail track
    cv.fill(vgrad('#eef2f6', '#c4ccd4', 0.0, 0.62))
    for z in (0.75, 1.0, 1.35, 1.8, 2.4, 3.2, 4.3, 5.8, 7.8):
        w, h = 0.85 / z, 0.55 / z
        cv.shape(ring(vx, vy + 0.10 / z, w, h, 0.035 / z) * band(-1, vy + 0.10 / z), '#fafaf6', bevel=0.012 / z, gloss=0.4, shadow=0.3, outline=0.45)
    for sx in (-1, 1):
        sl = poly([(vx + sx * 0.10, -0.02), (vx + sx * 0.30, -0.02), (vx + sx * 0.012, vy - 0.03), (vx + sx * 0.004, vy - 0.03)])
        cv.add('#ffffff', sl * 0.7)
        cv.over('#a8d4f8', sl * 0.35)
    cv.add('#ffffff', blur(poly([(vx - 0.3, 0.0), (vx + 0.3, 0.0), (vx + 0.6, 1.0), (vx - 0.6, 1.0)]), 0.05) * 0.12)
    persp_floor(cv, 0.60, vx, vy, '#d8d4cc', '#cdc8be', a=4.0, b=3.0)
    for sx in (-1, 1):
        for z in (1.1, 1.6, 2.4, 3.6, 5.4):
            x0 = vx + sx * 0.62 / z
            y1 = vy + 0.38 / z
            gb = rect(min(x0, x0 + sx * 0.34 / z), y1 - 0.26 / z, max(x0, x0 + sx * 0.34 / z), y1)
            cv.over('#bfe2f0', gb * 0.35)
            cv.shape(sub(gb, rect(min(x0, x0 + sx * 0.34 / z) + 0.006 / z, y1 - 0.25 / z, max(x0, x0 + sx * 0.34 / z) - 0.006 / z, y1 - 0.004 / z)), '#3a3e44', bevel=0, shadow=0, outline=0.3)
    for off in (-0.10, -0.03):
        cv.over('#6a645c', line([(vx + off * 0.2, vy + 0.02), (vx + off * 4.0, 1.02)], 0.004) * 0.9)
    cv.over('#8a7a68', lines([[(vx - 0.10 * 0.2 + (-0.10 * 3.8) * t, vy + 0.02 + 1.0 * t), (vx - 0.03 * 0.2 + (-0.03 * 3.8) * t, vy + 0.02 + 1.0 * t)] for t in (0.1, 0.2, 0.33, 0.48, 0.66, 0.88)], 0.004) * 0.6)
    rng = cv.rng
    for z in (1.15, 1.5, 2.0, 2.7, 3.7, 5.0):
        y = vy + 0.40 / z
        for sx in (-1, 1):
            for j in range(2):
                x = vx + sx * (0.10 + 0.20 * j) / z * 1.4
                cv.shape(rect(x - 0.06 / z, y - 0.012 / z, x + 0.06 / z, y + 0.006 / z), '#c89a5a', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.45)
                for k in (-1, 1):
                    hx = x + k * 0.03 / z
                    cv.shape(union(ell(hx, y - 0.045 / z, 0.011 / z), rect(hx - 0.014 / z, y - 0.034 / z, hx + 0.014 / z, y - 0.008 / z)),
                             ('#2a3a5a', '#7a3a3a', '#3a5a3a', '#e8e0d0')[int(rng.integers(0, 4))], bevel=0.002, shadow=0, outline=0.4)
                    cv.add('#bfe8ff', rect(hx - 0.008 / z, y - 0.024 / z, hx + 0.008 / z, y - 0.012 / z) * 0.7)
        cv.shape(ell(vx + 0.34 / z * (1 if z % 0.7 > 0.35 else -1), y - 0.02 / z, 0.03 / z, 0.035 / z), '#4a9a4a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.45)
    cv.add('#ffe0b0', rmask(vx, 0.85, 0.8) ** 2 * 0.15)
    return fin(cv, 'gold', 'gold')


# ============================================================== rendering
def _sheets(keys, outdir, mode, prefix='r8_almanac'):
    """Contact sheets: icons 15 per sheet (192 px preview + true 64 px), splashes 9 per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        per, cols, cw, ch = 9, 3, 488, 340
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[3:63], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_splash_%d.png' % (prefix, si // per + 1))
            sh.save(p)
            outs.append(p)
        return outs
    per, cols = 15, 5
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * 280 + 8, rows * 214 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * 280, 8 + (i // cols) * 214
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            small = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(small, (x + 198, y))
            sh.paste(small.resize((48, 48), Image.LANCZOS), (x + 206, y + 70))
            d.text((x, y + 194), k[3:33], fill=(220, 220, 220))
        p = os.path.join(outdir, '%s_icon_%d.png' % (prefix, si // per + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    # python icons_r8_almanac.py [ids] [--sheets]   (--sheets: only rebuild the contact sheets from the rendered files)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    allk = SPLASH if MODE == 'splash' else list(ICONS)
    if '--sheets' not in sys.argv:
        from sheet import run
        keys = [k for k in sys.argv[1:] if k in allk] or list(allk)
        errs = run('icons_r8_almanac', 'r8_almanac_raw', keys=keys, procs=2)
    sub_ = 'splash' if MODE == 'splash' else 'png'
    have = [k for k in allk if os.path.exists(os.path.join(out, sub_, k + '.png'))]
    for p in _sheets(have, out, MODE):
        print(p)
    print('rendered pictures on the sheets: %d of %d' % (len(have), len(allk)))
    print('RENDER_DONE')
