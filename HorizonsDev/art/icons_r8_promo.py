# -*- coding: utf-8 -*-
"""Round 8 "Crescendo" - promotion and unit-combat emblems (batches NS, NT, NV).

Every picture is an EMBLEM read at 32 pixels: one bold object on a plain round field set into a
woven ground (the house look of the mod's promotion buttons), finished with fin(cv, 'jade').

    NS  space unit combats (6, no rank marks) and six space promotion lines of five ranks:
        gold chevrons along the bottom edge mark the rank
    NT  twenty thread traditions (a small gold ribbon along the bottom edge) and five destiny
        veteran lines of three ranks (silver chevrons)
    NV  nine role lines of four ranks (gold pips nestled in the lower-right corner)

The ranks of one line are ONE emblem (same seed, same picture) with a growing number of marks.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
import kit as K

GOLD = '#f2c64a'
SILVER = '#e3e8ee'
RED = '#d8392c'
BLUE = '#21468f'          # NS field: the deep blue of the mod's own promotion buttons
VETBLUE = '#1c2f78'       # NT veteran lines: a deeper, more indigo blue (silver marks)


# ================================================================ geometry helpers
def tp(pts, cx, cy, deg=0.0, s=1.0, mx=False):
    """Local points around (0, 0) -> scaled, optionally mirrored, rotated CCW on screen by deg, moved to (cx, cy)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in pts:
        x, y = (-x if mx else x) * s, y * s
        out.append((cx + ca * x + sa * y, cy - sa * x + ca * y))
    return out


def smooth(pts, n=6, closed=True):
    """Catmull-Rom spline through the points."""
    P = list(pts)
    m = len(P)
    out = []
    idx = range(m) if closed else range(m - 1)
    for i in idx:
        if closed:
            p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        else:
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            pt = []
            for j in (0, 1):
                pt.append(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3))
            out.append(tuple(pt))
    if not closed:
        out.append(P[-1])
    return out


def spl(pts, n=6, soft=0.6):
    return poly(smooth(pts, n), soft)


def bez2(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def bez3(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def taper(pts, w0, w1=None, prof=None, soft=0.6):
    """A stroke along a polyline whose width runs from w0 to w1 (or follows prof(t))."""
    w1 = w0 if w1 is None else w1
    n = len(pts)
    L, Rr = [], []
    for i in range(n):
        t = i / float(n - 1)
        x, y = pts[i]
        xa, ya = pts[max(i - 1, 0)]
        xb, yb = pts[min(i + 1, n - 1)]
        dx, dy = xb - xa, yb - ya
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        w = (prof(t) if prof else (w0 + (w1 - w0) * t)) / 2.0
        L.append((x + nx * w, y + ny * w))
        Rr.append((x - nx * w, y - ny * w))
    return poly(L + Rr[::-1], soft)


def leafp(cx, cy, L, Wd, deg, soft=0.6):
    """Pointed leaf (vesica) of length L and width Wd, its axis at deg (CCW from +x)."""
    pts = [(L * (i / 12.0 - 0.5), -Wd / 2 * math.sin(math.pi * i / 12.0)) for i in range(13)]
    pts += [(L * (i / 12.0 - 0.5), Wd / 2 * math.sin(math.pi * i / 12.0)) for i in range(11, 0, -1)]
    return poly(tp(pts, cx, cy, deg), soft)


def axisq(p0, p1, s0, s1, t0, t1):
    """Quad in the frame of the axis p0->p1: s along the axis (0..1 of its length), t across it (normalised units)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    Ln = math.hypot(dx, dy)
    ux, uy = dx / Ln, dy / Ln
    nx, ny = -uy, ux
    pts = []
    for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1)):
        pts.append((p0[0] + ux * s * Ln + nx * t, p0[1] + uy * s * Ln + ny * t))
    return pts


def apt(p0, p1, s, t=0.0):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    Ln = math.hypot(dx, dy)
    ux, uy = dx / Ln, dy / Ln
    return (p0[0] + ux * s * Ln - uy * t, p0[1] + uy * s * Ln + ux * t)


# ================================================================ painting helpers
def emb(cv, m, col, bevel=0.016, gloss=0.45, shadow=0.45, outline=0.7, depth=1.0, ow=0.009, grad=0.18):
    """An emblem piece: bevel-lit, dark outline, drop shadow."""
    cv.shape(m, col, bevel=bevel, depth=depth, gloss=gloss, shadow=shadow, outline=outline, ow=ow, grad=grad)


def det(cv, m, col, bevel=0.006, gloss=0.3, depth=1.0, outline=0.0):
    """A detail lying on another piece (no shadow)."""
    cv.shape(m, col, bevel=bevel, depth=depth, gloss=gloss, shadow=0, outline=outline, grad=0, ow=0.006)


def cloth(cv, amt, m=None):
    """Fine woven grain, as on the mod's promotion buttons."""
    n = noise(cv.rng, 56, 2) - 0.5
    f = 1 + amt * 2 * n
    if m is None:
        cv.img = np.clip(cv.img * f[..., None], 0, 1)
    else:
        cv.img = np.clip(cv.img * (1 + (f - 1) * m)[..., None], 0, 1)


def field(cv, col, cy=0.46, r=0.395, rim=None, scene=None, tex=0.08):
    """Woven ground + the plain round field (sunk, with a thin rim). scene(cv, disc) may paint inside it."""
    cv.fill(rgrad(0.5, cy, 0.80, darken(col, 0.30), darken(col, 0.64), 1.3))
    cloth(cv, 0.16)
    disc = ell(0.5, cy, r)
    cv.mul(blur(shift(disc, 0.006, 0.012), 0.014), 0.55)
    cv.shape(disc, rgrad(0.40, cy - 0.17, 0.66, lighten(col, 0.14), darken(col, 0.10)), bevel=0.03, depth=-0.6,
             gloss=0, shadow=0, outline=0.4, grad=0)
    if scene is not None:
        scene(cv, disc)
    else:
        cloth(cv, tex, disc)
    cv.mul(blur(sub(disc, shift(disc, 0.010, 0.016)), 0.010) * disc, 0.45)
    rc = rim if rim is not None else lighten(col, 0.30)
    cv.shape(ring(0.5, cy, r, r, 0.017), rc, bevel=0.008, gloss=0.55, shadow=0, outline=0.45, ow=0.006, grad=0)
    return disc


def chevrons(cv, n, col=GOLD):
    """n small chevrons in a row along the bottom edge (rank marks)."""
    y, gap, w, h, t = 0.875, 0.118, 0.100, 0.060, 0.040
    m = Z()
    for i in range(n):
        x = 0.5 + (i - (n - 1) / 2.0) * gap
        m = union(m, line([(x - w / 2, y + h / 2), (x, y - h / 2), (x + w / 2, y + h / 2)], t, round_caps=False))
    cv.shape(m, col, bevel=0.012, gloss=0.65, shadow=0.6, outline=0.9, ow=0.008, grad=0.12)


def pips(cv, n, cy=0.46, col=GOLD):
    """n small gold pips nestled in the lower-right corner, along the rim of the round field."""
    R, step = 0.452, 11.5
    m = Z()
    for i in range(n):
        a = math.radians(45 + (i - (n - 1) / 2.0) * step)
        m = union(m, ell(0.5 + R * math.cos(a), cy + R * math.sin(a), 0.034))
    cv.shape(m, col, bevel=0.022, gloss=0.85, shadow=0.6, outline=0.9, ow=0.008, grad=0)


def ribbon(cv, col=GOLD, y=0.868):
    """The small gold ribbon of a tradition, along the bottom edge."""
    dk = darken(col, 0.38)
    tails = union(poly([(0.19, y - 0.008), (0.33, y - 0.008), (0.33, y + 0.052), (0.19, y + 0.052), (0.225, y + 0.022)]),
                  poly([(0.81, y - 0.008), (0.67, y - 0.008), (0.67, y + 0.052), (0.81, y + 0.052), (0.775, y + 0.022)]))
    cv.shape(tails, dk, bevel=0.008, gloss=0.2, shadow=0.5, outline=0.85, ow=0.008, grad=0)
    top = [(0.27 + 0.46 * i / 16.0, y - 0.036 + 0.014 * math.sin(math.pi * i / 16.0)) for i in range(17)]
    bot = [(x, yy + 0.064) for (x, yy) in top[::-1]]
    band_ = poly(top + bot)
    cv.shape(band_, col, bevel=0.012, gloss=0.6, shadow=0.45, outline=0.85, ow=0.008, grad=0.15)


def sparkle(cv, x, y, r, col='#ffffff', glowc='#ffe9a0', n=4, rotd=0.0, inner=0.22, strength=0.9):
    m = star(x, y, r, n, inner, rot=-math.pi / 2 + math.radians(rotd))
    cv.glow(ell(x, y, r * 0.5), glowc, r * 0.6, strength)
    cv.flat(m, col)


# ================================================================ NS - unit combats (field centred, no marks)
def e_hull(cv, disc):
    cy = 0.50
    cv.glow(rect(0.84, cy - 0.15, 0.88, cy + 0.15), '#7fd0ff', 0.03, 0.55)

    def bell(y, x1=0.865):
        return poly([(0.69, y - 0.030), (x1, y - 0.060), (x1 + 0.012, y), (x1, y + 0.060), (0.69, y + 0.030)])
    emb(cv, bell(cy, 0.845), vgrad('#a8b2c0', '#4e5866', cy - 0.06, cy + 0.06), bevel=0.012, grad=0)
    nose = ell(0.285, cy, 0.145, 0.158)
    body = union(nose, rect(0.285, cy - 0.158, 0.64, cy + 0.158),
                 poly([(0.62, cy - 0.158), (0.715, cy - 0.11), (0.715, cy + 0.11), (0.62, cy + 0.158)]))
    emb(cv, body, vgrad('#f6f8fb', '#7f8b9b', cy - 0.16, cy + 0.16), bevel=0.045, gloss=0.55, grad=0)
    emb(cv, union(bell(cy - 0.09), bell(cy + 0.09)), vgrad('#e6eaf0', '#6e7886', cy - 0.15, cy + 0.15), bevel=0.012, grad=0)
    # blue band, seams, nose window, portholes
    det(cv, inter(body, rect(0.43, 0, 0.47, 1)), '#3f6fd6', bevel=0.004)
    cv.mul(inter(body, union(rect(0.585, 0, 0.592, 1), rect(0.335, 0, 0.342, 1))), 0.35)
    det(cv, inter(ell(0.215, cy - 0.045, 0.06, 0.05), body), vgrad('#5d8ccc', '#13233f', cy - 0.09, cy), bevel=0.01, gloss=0.8, depth=-0.8)
    for x in (0.38, 0.52):
        det(cv, ell(x, cy - 0.06, 0.02), '#1d2c48', bevel=0.006, depth=-1)


def e_escort(cv, disc):
    cx, cy, a = 0.52, 0.49, 38
    for dy, x1 in ((-0.065, -0.42), (0.065, -0.40)):
        st = poly(tp([(-0.23, dy - 0.009), (x1, dy - 0.004), (x1, dy + 0.004), (-0.23, dy + 0.009)], cx, cy, a))
        cv.glow(st, '#9fd8ff', 0.012, 0.5)
        cv.flat(st, '#f4faff', 0.9)
    cv.glow(ell(*tp([(-0.17, 0)], cx, cy, a)[0], rx=0.04), '#7fd0ff', 0.03, 0.8)
    hullp = [(0.31, 0), (0.06, -0.05), (-0.10, -0.075), (-0.23, -0.135), (-0.165, 0), (-0.23, 0.135), (-0.10, 0.075), (0.06, 0.05)]
    hull = poly(tp(hullp, cx, cy, a))
    emb(cv, hull, agrad('#f4f7fa', '#7d8898', 90 - a + 180), bevel=0.03, gloss=0.6, grad=0)
    spine = line(tp([(-0.12, 0), (0.22, 0)], cx, cy, a), 0.024)
    det(cv, spine, '#a9b4c2', bevel=0.01, gloss=0.5)
    tx, ty = tp([(-0.03, 0)], cx, cy, a)[0]
    emb(cv, line(tp([(-0.03, 0), (0.12, 0)], cx, cy, a), 0.018), '#5e6a7a', bevel=0.006, shadow=0.3, outline=0.6)
    emb(cv, ell(tx, ty, 0.042), '#c8d0da', bevel=0.02, gloss=0.7, shadow=0.3, outline=0.6)


def e_capital(cv, disc):
    A = (0.20, 0.53)
    Lv, Wv, Hv = (0.54, -0.27), (0.11, 0.07), (0.0, 0.13)

    def P(l, w, h):
        return (A[0] + l * Lv[0] + w * Wv[0] + h * Hv[0], A[1] + l * Lv[1] + w * Wv[1] + h * Hv[1])

    def boxm(l0, l1, w0, w1, hh):
        up = lambda p: (p[0], p[1] - hh)
        t = poly([up(P(l0, w0, 0)), up(P(l1, w0, 0)), up(P(l1, w1, 0)), up(P(l0, w1, 0))])
        s = poly([up(P(l0, w1, 0)), up(P(l1, w1, 0)), P(l1, w1, 0), P(l0, w1, 0)])
        f = poly([up(P(l0, w0, 0)), up(P(l0, w1, 0)), P(l0, w1, 0), P(l0, w0, 0)])
        return t, s, f

    def paint_box(t, s, f):
        allm = union(t, s, f)
        cv.mul(blur(shift(allm, 0.01, 0.016), 0.014), 0.45)
        cv.over((0.03, 0.03, 0.05), np.clip(blur(allm, 0.005) * 2.6, 0, 1) * 0.8)
        det(cv, s, '#6f7988', bevel=0.005, gloss=0.2)
        det(cv, f, '#aab3bf', bevel=0.005, gloss=0.3)
        det(cv, t, '#d6dce4', bevel=0.005, gloss=0.4)
    tip_t, tip_b = P(-0.17, 0.5, 0), P(-0.10, 0.5, 0.85)
    top = poly([tip_t, P(0.04, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0.04, 1, 0)])
    side = poly([P(0.04, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0.04, 1, 1)])
    prow = poly([tip_t, P(0.04, 1, 0), P(0.04, 1, 1), tip_b])
    hullm = union(top, side, prow)
    ex, ey = P(1.0, 0.8, 0.55)
    cv.glow(ell(ex, ey, 0.035), '#7fd0ff', 0.04, 0.8)
    cv.mul(blur(shift(hullm, 0.014, 0.022), 0.02), 0.5)
    cv.over((0.03, 0.03, 0.05), np.clip(blur(hullm, 0.006) * 2.6, 0, 1) * 0.85)
    det(cv, side, vgrad('#8a94a3', '#4e5766', 0.30, 0.70), bevel=0.008, gloss=0.2)
    det(cv, prow, '#b0b9c5', bevel=0.008, gloss=0.3)
    det(cv, top, agrad('#dde2e9', '#9aa4b2', 0), bevel=0.008, gloss=0.4)
    cv.add('#ffffff', union(line([P(0.04, 1, 0), P(1, 1, 0)], 0.006), line([tip_t, P(0.04, 1, 0)], 0.006)) * 0.3)
    for i in range(7):
        x, y = P(0.14 + i * 0.12, 1, 0.45)
        cv.flat(ell(x, y, 0.009), '#ffe39a')
    # the bridge tower aft
    t, s, f = boxm(0.80, 0.93, 0.22, 0.78, 0.115)
    paint_box(t, s, f)
    for k in range(3):
        x, y = P(0.80, 0.33 + 0.17 * k, 0)
        cv.flat(ell(x, y - 0.075, 0.008), '#bfe8ff')
    # three heavy turrets, each raised above the one before it, long twin barrels to the bow
    ux, uy = -0.894, 0.447
    for l, rz in ((0.17, 0.0), (0.40, 0.032), (0.63, 0.064)):
        if rz > 0:
            paint_box(*boxm(l - 0.06, l + 0.06, 0.28, 0.72, rz))
        x, y = P(l, 0.5, 0)
        y -= rz
        bar = Z()
        for o in (-0.014, 0.014):
            bx, by = x + o * uy, y - o * ux
            bar = union(bar, line([(bx, by - 0.012), (bx + ux * 0.17, by + uy * 0.17 - 0.012)], 0.019))
        emb(cv, ell(x, y + 0.006, 0.066, 0.038), '#5f6877', bevel=0.008, shadow=0.35, outline=0.7)
        emb(cv, bar, '#dfe4ea', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.8)
        emb(cv, inter(ell(x, y - 0.002, 0.056, 0.046), rect(0, 0, 1, y + 0.006)), vgrad('#eef2f6', '#8a94a3', y - 0.05, y + 0.006),
            bevel=0.016, gloss=0.6, shadow=0, outline=0.7, grad=0)


def e_carrier(cv, disc):
    cy = 0.545
    hull = poly([(0.245, cy - 0.10), (0.80, cy - 0.125), (0.89, cy - 0.075), (0.89, cy + 0.07), (0.83, cy + 0.115),
                 (0.30, cy + 0.105), (0.235, cy + 0.065)])
    island = poly([(0.63, cy - 0.12), (0.65, cy - 0.20), (0.75, cy - 0.20), (0.765, cy - 0.125)])
    cv.glow(rect(0.875, cy - 0.06, 0.905, cy + 0.06), '#7fd0ff', 0.03, 0.6)
    emb(cv, island, vgrad('#c6cdd6', '#7f8998', cy - 0.20, cy - 0.12), bevel=0.012, grad=0)
    emb(cv, hull, vgrad('#d9dfe7', '#6b7584', cy - 0.125, cy + 0.11), bevel=0.035, gloss=0.5, grad=0)
    det(cv, rect(0.68, cy - 0.185, 0.735, cy - 0.16), '#9fd8ff', bevel=0.003, gloss=0.6)
    cv.mul(rect(0.50, cy + 0.03, 0.87, cy + 0.04), 0.35)
    # the open hangar mouth at the bow, lit from inside
    mouth = poly([(0.232, cy - 0.06), (0.49, cy - 0.065), (0.49, cy + 0.065), (0.232, cy + 0.052)])
    cv.over('#0b0f18', mouth)
    cv.add('#ffb050', inter(mouth, blur(rect(0.41, cy - 0.05, 0.49, cy + 0.06), 0.03)) * 0.9)
    for x in (0.27, 0.315, 0.36, 0.405, 0.45):
        cv.flat(ell(x, cy + 0.045, 0.009), '#ffe9a0')
    # two small craft leaving it
    for (x, y, ang) in ((0.165, cy - 0.005, 180), (0.225, cy - 0.175, 145)):
        tr = line(tp([(-0.04, 0), (-0.14, 0)], x, y, ang), 0.013)
        cv.flat(tr, '#dff2ff', 0.6)
        cr = poly(tp([(0.06, 0), (-0.04, -0.042), (-0.016, 0), (-0.04, 0.042)], x, y, ang))
        cv.glow(cr, '#bfe6ff', 0.012, 0.5)
        emb(cv, cr, '#f2f6fa', bevel=0.006, gloss=0.5, shadow=0.25, outline=0.6, ow=0.006)


def e_civil(cv, disc):
    cy = 0.50
    emb(cv, rect(0.42, cy - 0.022, 0.86, cy + 0.022), '#8d97a5', bevel=0.008)
    cv.glow(ell(0.885, cy, 0.03), '#7fd0ff', 0.02, 0.6)
    for x in (0.545, 0.665, 0.785):
        pod = rrect(x - 0.055, cy - 0.105, x + 0.055, cy + 0.105, 0.028)
        emb(cv, pod, vgrad('#eeeae0', '#a49e8e', cy - 0.105, cy + 0.105), bevel=0.02, gloss=0.4, grad=0)
        det(cv, inter(pod, rect(0, cy - 0.012, 1, cy + 0.012)), '#2f9a4a', bevel=0.004)
    body = union(ell(0.33, cy + 0.005, 0.20, 0.165), ell(0.36, cy + 0.04, 0.17, 0.15))
    emb(cv, body, vgrad('#ffffff', '#a9b2bd', cy - 0.17, cy + 0.19), bevel=0.05, gloss=0.5, grad=0)
    det(cv, inter(body, band(cy + 0.00, cy + 0.065)), '#2fae4e', bevel=0.012, gloss=0.4)
    det(cv, inter(ell(0.215, cy - 0.06, 0.075, 0.05), body), vgrad('#5d8ccc', '#13233f', cy - 0.11, cy - 0.01), bevel=0.01, gloss=0.8, depth=-0.8)


def e_infantry(cv, disc):
    # a small rifle crossed behind the helmet
    p0, p1 = (0.20, 0.79), (0.85, 0.20)
    gun = union(poly(axisq(p0, p1, 0.0, 0.20, -0.032, 0.048)),
                poly(axisq(p0, p1, 0.18, 0.47, -0.026, 0.030)),
                poly(axisq(p0, p1, 0.30, 0.36, 0.028, 0.085)),
                poly(axisq(p0, p1, 0.45, 1.0, -0.011, 0.011)))
    emb(cv, gun, '#3a3f48', bevel=0.01, gloss=0.5, shadow=0.45, outline=0.8)
    shell = inter(ell(0.50, 0.455, 0.215, 0.205), rect(0, 0, 1, 0.60))
    neck = rrect(0.33, 0.575, 0.67, 0.665, 0.025)
    emb(cv, neck, vgrad('#b8bec6', '#6a727e', 0.575, 0.665), bevel=0.014, grad=0)
    emb(cv, shell, vgrad('#ffffff', '#b2b8c0', 0.25, 0.60), bevel=0.05, gloss=0.6, grad=0)
    det(cv, ell(0.635, 0.47, 0.04, 0.05), '#9aa2ad', bevel=0.012, gloss=0.4)
    det(cv, inter(shell, rect(0.40, 0.24, 0.66, 0.275)), '#e0782e', bevel=0.004)
    visor = inter(ell(0.43, 0.47, 0.165, 0.125), shell)
    det(cv, visor, vgrad('#30416a', '#0a0f1c', 0.35, 0.58), bevel=0.016, gloss=0.9, depth=-0.6)
    cv.flat(arc(0.44, 0.475, 0.11, 0.085, 200, 248, 0.022), '#ffffff', 0.95)


# ================================================================ NS - space promotion lines
def e_gunnery(cv, disc):
    y = 0.432
    tx = 0.765
    base = poly([(0.12, 0.665), (0.17, 0.555), (0.47, 0.555), (0.52, 0.665)])
    emb(cv, base, vgrad('#9aa4b2', '#55606e', 0.555, 0.665), bevel=0.014, grad=0)
    emb(cv, union(rrect(0.38, y - 0.020, 0.62, y + 0.020, 0.01), rrect(0.585, y - 0.032, 0.64, y + 0.032, 0.01)),
        vgrad('#e8edf2', '#7f8a98', y - 0.03, y + 0.03), bevel=0.012, grad=0)
    dome = inter(ell(0.32, 0.56, 0.15, 0.14), rect(0, 0, 1, 0.56))
    emb(cv, dome, vgrad('#f4f7fa', '#8a95a4', 0.42, 0.56), bevel=0.04, gloss=0.6, grad=0)
    det(cv, inter(dome, rect(0.18, 0.505, 0.47, 0.515)), '#6a7584')
    beam = line([(0.64, y), (tx, y)], 0.026)
    cv.glow(beam, '#ffcf55', 0.022, 0.9)
    emb(cv, beam, '#ffe58a', bevel=0.008, gloss=0.6, shadow=0.15, outline=0.35)
    emb(cv, ring(tx, y, 0.068, 0.068, 0.030), RED, bevel=0.012, gloss=0.5, shadow=0.4, outline=0.75)
    sparkle(cv, tx, y, 0.06, '#fff6d8', '#ffcf55', 4, 45)


def e_evasion(cv, disc):
    shot = taper([(0.88, 0.585), (0.40, 0.585)], 0.006, 0.042)
    cv.glow(shot, '#ff5040', 0.025, 0.9)
    cv.shape(shot, '#ff6a50', bevel=0.008, gloss=0.5, shadow=0, outline=0.4, grad=0)
    cv.flat(ell(0.405, 0.585, 0.018), '#fff0e0')
    pts = bez3((0.13, 0.70), (0.40, 0.72), (0.50, 0.52), (0.60, 0.33), 30)
    tr = taper(pts, 0.010, 0.034)
    cv.glow(tr, '#bfe6ff', 0.02, 0.6)
    cv.shape(tr, '#ffffff', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5, grad=0)
    ang = math.degrees(math.atan2(0.19, 0.10))
    cx, cy = 0.645, 0.245
    ship = poly(tp([(0.10, 0), (-0.055, -0.06), (-0.025, 0), (-0.055, 0.06)], cx, cy, ang))
    emb(cv, ship, agrad('#ffffff', '#8592a3', 180 - ang), bevel=0.02, gloss=0.6, grad=0)


def e_point_defense(cv, disc):
    bow = inter(poly([(0.06, 0.30), (0.26, 0.31), (0.47, 0.465), (0.26, 0.62), (0.06, 0.63)]), disc)
    emb(cv, bow, vgrad('#eef2f6', '#748091', 0.30, 0.63), bevel=0.03, gloss=0.5, grad=0)
    det(cv, inter(bow, band(0.455, 0.475)), '#5a6676')
    cx, cy, r = 0.55, 0.465, 0.20
    hexo = regpoly(cx, cy, r, 6, 0)
    hexi = regpoly(cx, cy, r - 0.04, 6, 0)
    cv.over('#4aa8ff', hexo * 0.38)
    cv.glow(sub(hexo, hexi), '#7fd4ff', 0.02, 0.7)
    cells = Z()
    for k in range(3):
        a = math.radians(k * 60)
        cells = union(cells, line([(cx - (r - 0.04) * math.cos(a), cy - (r - 0.04) * math.sin(a)),
                                   (cx + (r - 0.04) * math.cos(a), cy + (r - 0.04) * math.sin(a))], 0.008))
    cv.add('#bfeaff', inter(cells, hexi) * 0.45)
    cv.shape(sub(hexo, hexi), '#9fe0ff', bevel=0.012, gloss=0.7, shadow=0.2, outline=0.55, grad=0)
    for (x0, y0, x1, y1) in ((0.885, 0.26, 0.695, 0.355), (0.89, 0.465, 0.75, 0.465), (0.885, 0.67, 0.695, 0.575)):
        s = taper([(x0, y0), (x1, y1)], 0.006, 0.030)
        cv.glow(s, '#ff4a3a', 0.02, 0.8)
        cv.shape(s, '#ff6a50', bevel=0.006, gloss=0.4, shadow=0, outline=0.35, grad=0)
        sparkle(cv, x1, y1, 0.05, '#fff2d0', '#ffb060', 4, 45, 0.25, 0.8)


def e_boarding(cv, disc):
    cx, cy = 0.50, 0.45
    outer = ell(cx, cy, 0.255)
    hole = ell(cx, cy, 0.165)
    emb(cv, sub(outer, hole), agrad('#f2f5f8', '#6c7787', 50), bevel=0.04, gloss=0.6, grad=0)
    cv.over(rgrad(cx + 0.03, cy + 0.02, 0.17, '#3a4f70', '#070b14'), hole)
    cv.mul(blur(sub(hole, shift(hole, 0.02, 0.03)), 0.01) * hole, 0.6)
    # the inner door swung open against the side
    det(cv, inter(ell(cx + 0.115, cy, 0.04, 0.135), hole), vgrad('#aab4c2', '#4c5664', cy - 0.13, cy + 0.13), bevel=0.012, gloss=0.4)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        det(cv, ell(cx + 0.21 * math.cos(a), cy + 0.21 * math.sin(a), 0.016), '#5c6778', bevel=0.008, gloss=0.6)
    # the gold grappling spike across it
    p0, p1 = (0.19, 0.76), (0.80, 0.15)
    shaft = poly(axisq(p0, p1, 0.06, 0.86, -0.017, 0.017))
    head = poly([apt(p0, p1, 1.0), apt(p0, p1, 0.80, -0.06), apt(p0, p1, 0.85, 0), apt(p0, p1, 0.80, 0.06)])
    barbs = union(poly([apt(p0, p1, 0.80, -0.06), apt(p0, p1, 0.73, -0.075), apt(p0, p1, 0.80, -0.02)]),
                  poly([apt(p0, p1, 0.80, 0.06), apt(p0, p1, 0.73, 0.075), apt(p0, p1, 0.80, 0.02)]))
    eye = sub(ell(*apt(p0, p1, 0.03), rx=0.045), ell(*apt(p0, p1, 0.03), rx=0.02))
    emb(cv, union(shaft, head, barbs, eye), agrad('#ffe48a', '#a8741c', 50), bevel=0.014, gloss=0.7, grad=0)


def e_long_patrol(cv, disc):
    cx, cy, a, b, tilt = 0.5, 0.45, 0.335, 0.150, 15
    orbit = rot(ring(cx, cy, a, b, 0.020), tilt, cx, cy)
    cv.glow(orbit, '#cfe6ff', 0.012, 0.4)
    cv.shape(orbit, '#f4f8ff', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.45, grad=0)
    c = math.sqrt(a * a - b * b)
    sx, sy = tp([(-c, 0)], cx, cy, tilt)[0]
    cv.glow(ell(sx, sy, 0.07), '#ffb040', 0.05, 0.9)
    emb(cv, ell(sx, sy, 0.072), rgrad(sx - 0.02, sy - 0.025, 0.09, '#fff2a0', '#f07a18'), bevel=0.03, gloss=0.4, shadow=0.2, outline=0.4, grad=0)
    px, py = tp([(a, 0)], cx, cy, tilt)[0]
    ship = poly(tp([(0.085, 0), (-0.055, -0.052), (-0.025, 0), (-0.055, 0.052)], px - 0.005, py - 0.01, tilt + 90))
    cv.glow(ship, '#bfe6ff', 0.02, 0.6)
    emb(cv, ship, '#ffffff', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.7)


def e_damage_control(cv, disc):
    cx, cy, a = 0.50, 0.45, -10
    plate = rot(rrect(cx - 0.27, cy - 0.17, cx + 0.27, cy + 0.17, 0.03), a, cx, cy)
    emb(cv, plate, agrad('#eef2f6', '#7a8696', 50), bevel=0.025, gloss=0.5, grad=0)
    for (dx, dy) in ((-0.225, -0.125), (0.225, -0.125), (-0.225, 0.125), (0.225, 0.125)):
        x, y = tp([(dx, dy)], cx, cy, a)[0]
        det(cv, ell(x, y, 0.017), '#8a96a6', bevel=0.008, gloss=0.7)
    seam = tp([(-0.25, 0.02), (-0.13, -0.03), (-0.04, 0.035), (0.06, -0.025), (0.15, 0.03), (0.25, -0.01)], cx, cy, a)
    sm = line(seam, 0.026)
    cv.mul(blur(sm, 0.01), 0.4)
    cv.glow(sm, '#ff9a3a', 0.025, 0.9)
    cv.flat(line(seam, 0.012), '#fff3c8')
    # the wrench across it
    p0, p1 = (0.22, 0.75), (0.73, 0.22)
    handle = poly(axisq(p0, p1, 0.08, 0.86, -0.028, 0.028))
    hx, hy = apt(p0, p1, 0.94)
    jaw = sub(ell(hx, hy, 0.088), ell(hx, hy, 0.036))
    jaw = sub(jaw, poly(axisq(p0, p1, 0.94, 1.25, -0.036, 0.036)))
    bx, by = apt(p0, p1, 0.05)
    box = sub(ell(bx, by, 0.062), ell(bx, by, 0.026))
    emb(cv, union(handle, jaw, box), agrad('#ffe48a', '#a8741c', 50), bevel=0.018, gloss=0.7, grad=0)


# ================================================================ NT - traditions
def e_arena(cv, disc):
    cx, cy, R = 0.5, 0.455, 0.29
    # laurel wreath, two branches open at the top
    stem = union(arc(cx, cy, R, R, 98, 252, 0.016), arc(cx, cy, R, R, -72, 82, 0.016))
    leaves = Z()
    for side in (-1, 1):
        for k in range(8):
            ang = 100 + k * 19 if side < 0 else 80 - k * 19
            t = math.radians(ang)
            x, y = cx + R * math.cos(t), cy + R * math.sin(t)
            # tangent direction (pointing up the branch), screen angle
            tang = -ang - 90 if side < 0 else -ang + 90
            for off in (-1, 1):
                lx, ly = x + off * 0.035 * math.cos(t), y + off * 0.035 * math.sin(t)
                leaves = union(leaves, leafp(lx, ly, 0.085, 0.036, tang + off * side * 25))
    emb(cv, union(stem, leaves), agrad('#ffe48a', '#b07a1c', 50), bevel=0.01, gloss=0.6, shadow=0.4, outline=0.65, grad=0)
    # a pair of crossed running spikes
    shoe = smooth([(-0.165, 0.040), (0.10, 0.040), (0.150, 0.030), (0.176, 0.008), (0.165, -0.012), (0.115, -0.030),
                   (0.035, -0.048), (-0.045, -0.078), (-0.085, -0.064), (-0.145, -0.082), (-0.178, -0.040), (-0.176, 0.012)], 4)
    spikes = [[(x - 0.013, 0.040), (x, 0.078), (x + 0.013, 0.040)] for x in (-0.005, 0.04, 0.085, 0.13)]
    for (mx, deg) in ((False, 33), (True, -33)):
        s = 1.18
        ox, oy = cx, cy + 0.02
        sp = union(*[poly(tp(p, ox, oy, deg, s, mx)) for p in spikes])
        emb(cv, sp, '#3a3e46', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
        sh = poly(tp(shoe, ox, oy, deg, s, mx))
        emb(cv, sh, vgrad('#ffffff', '#c3c9d2', 0.3, 0.62), bevel=0.022, gloss=0.5, outline=0.85, grad=0)
        det(cv, inter(sh, poly(tp([(-0.19, 0.022), (0.19, 0.022), (0.19, 0.06), (-0.19, 0.06)], ox, oy, deg, s, mx))), GOLD, bevel=0.006, gloss=0.6)
        laces = Z()
        for lx in (0.0, 0.035, 0.07):
            laces = union(laces, line(tp([(lx - 0.012, -0.050 + lx * 0.3), (lx + 0.012, -0.030 + lx * 0.25)], ox, oy, deg, s, mx), 0.009))
        cv.mul(inter(laces, sh), 0.55)


def e_brush(cv, disc):
    # a small folded map: three panels in a zigzag
    xs = [0.215, 0.345, 0.475, 0.605]
    tops = [0.275, 0.245, 0.275, 0.245]
    bots = [0.655, 0.685, 0.655, 0.685]
    allm = poly([(xs[0], tops[0]), (xs[1], tops[1]), (xs[2], tops[2]), (xs[3], tops[3]),
                 (xs[3], bots[3]), (xs[2], bots[2]), (xs[1], bots[1]), (xs[0], bots[0])])
    cv.mul(blur(shift(allm, 0.014, 0.022), 0.02), 0.45)
    cv.over((0.03, 0.03, 0.05), np.clip(blur(allm, 0.006) * 2.6, 0, 1) * 0.7)
    for i in range(3):
        pm = poly([(xs[i], tops[i]), (xs[i + 1], tops[i + 1]), (xs[i + 1], bots[i + 1]), (xs[i], bots[i])])
        det(cv, pm, '#f3ead0' if i % 2 == 0 else '#cfc3a0', bevel=0.006, gloss=0.2)
    land = inter(allm, union(ell(0.40, 0.47, 0.17, 0.13), ell(0.26, 0.60, 0.08, 0.06)))
    cv.over('#a9c98a', land * 0.85)
    cont = Z()
    for (rx, ry) in ((0.05, 0.035), (0.10, 0.07), (0.15, 0.11)):
        cont = union(cont, ring(0.41, 0.47, rx, ry, 0.009))
    cv.over('#8a5a2c', inter(cont, allm) * 0.85)
    cv.over('#4f8ad0', inter(line(bez2((0.215, 0.39), (0.42, 0.32), (0.605, 0.40)), 0.012), allm) * 0.9)
    for i in (1, 2):
        cv.mul(inter(line([(xs[i], tops[i]), (xs[i], bots[i])], 0.006), allm), 0.35)
    # the pencil across it, point down-left
    p0, p1 = (0.20, 0.79), (0.81, 0.20)
    body = poly(axisq(p0, p1, 0.20, 0.86, -0.036, 0.036))
    emb(cv, body, '#2f58a8', bevel=0.012, gloss=0.5, grad=0)
    det(cv, poly(axisq(p0, p1, 0.20, 0.86, -0.008, 0.008)), '#5f86d0', bevel=0.004)
    cone = poly([apt(p0, p1, 0.20, -0.036), apt(p0, p1, 0.20, 0.036), apt(p0, p1, 0.035, 0.0)])
    emb(cv, cone, '#e6c08a', bevel=0.008, shadow=0.3, outline=0.6)
    det(cv, poly([apt(p0, p1, 0.095, -0.015), apt(p0, p1, 0.095, 0.015), apt(p0, p1, 0.035, 0.0)]), '#2a2a2e')
    emb(cv, poly(axisq(p0, p1, 0.86, 0.92, -0.038, 0.038)), '#c9ced6', bevel=0.008, gloss=0.6)
    emb(cv, poly(axisq(p0, p1, 0.92, 1.0, -0.034, 0.034)), '#e88a8a', bevel=0.012, gloss=0.3)


def e_stage(cv, disc):
    cx, cy = 0.5, 0.47
    mask = union(ell(cx, cy - 0.01, 0.16, 0.175), poly([(cx - 0.13, cy + 0.06), (cx, cy + 0.22), (cx + 0.13, cy + 0.06)]))
    mask = spl([(cx, cy - 0.19), (cx + 0.12, cy - 0.17), (cx + 0.165, cy - 0.06), (cx + 0.15, cy + 0.06), (cx + 0.09, cy + 0.17),
                (cx, cy + 0.215), (cx - 0.09, cy + 0.17), (cx - 0.15, cy + 0.06), (cx - 0.165, cy - 0.06), (cx - 0.12, cy - 0.17)])
    holes = Z()
    for ex in (cx - 0.065, cx + 0.065):
        holes = union(holes, sub(ell(ex, cy - 0.035, 0.05, 0.034), ell(ex, cy - 0.012, 0.058, 0.03)))
    smile = sub(ell(cx, cy + 0.085, 0.092, 0.065), ell(cx, cy + 0.058, 0.11, 0.055))
    holes = union(holes, smile)
    emb(cv, sub(mask, holes), agrad('#fff0a0', '#b07a1c', 55), bevel=0.04, gloss=0.75, shadow=0.55, outline=0.75, grad=0)
    brows = union(arc(cx - 0.065, cy - 0.04, 0.06, 0.05, 205, 330, 0.014), arc(cx + 0.065, cy - 0.04, 0.06, 0.05, 210, 335, 0.014))
    cv.add('#fff6c8', brows * 0.5)
    cv.add('#ffffff', blur(ell(cx - 0.09, cy + 0.04, 0.035, 0.025), 0.01) * 0.25)
    cv.add('#ffffff', blur(ell(cx + 0.09, cy + 0.04, 0.035, 0.025), 0.01) * 0.15)


def sc_stage(cv, disc):
    cv.over(rgrad(0.5, 0.48, 0.34, '#6a2a1c', '#1a0608'), disc)
    for side in (-1, 1):
        def X(x):
            return 0.5 + side * (x - 0.5)
        drape = poly([(X(0.04), 0.05), (X(0.40), 0.05), (X(0.37), 0.22), (X(0.30), 0.42), (X(0.235), 0.56),
                      (X(0.27), 0.70), (X(0.33), 0.90), (X(0.04), 0.90)])
        dr = inter(drape, disc)
        cv.over(hgrad('#e0423a', '#8a1418', X(0.40), X(0.05)) if side < 0 else hgrad('#8a1418', '#e0423a', X(0.05), X(0.40)), dr)
        folds = Z()
        for k in range(4):
            folds = union(folds, line(bez2((X(0.10 + 0.075 * k), 0.06), (X(0.12 + 0.06 * k), 0.40), (X(0.215 + 0.008 * k), 0.56)), 0.012))
            folds = union(folds, line(bez2((X(0.215 + 0.008 * k), 0.58), (X(0.18 + 0.03 * k), 0.75), (X(0.10 + 0.07 * k), 0.92)), 0.012))
        cv.mul(inter(blur(folds, 0.006), dr), 0.45)
        cv.mul(blur(sub(dr, shift(dr, side * 0.012, 0)), 0.006) * dr, 0.4)
        tie = inter(rrect(X(0.20) - 0.04, 0.545, X(0.20) + 0.04, 0.575, 0.012), disc)
        cv.shape(tie, GOLD, bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5, grad=0)
    val = inter(union(band(0.0, 0.135), *[ell(0.12 + 0.095 * k, 0.135, 0.05, 0.03) for k in range(9)]), disc)
    cv.over(vgrad('#c8302a', '#7a1012', 0.06, 0.17), val)
    cv.mul(blur(sub(val, shift(val, 0, -0.012)), 0.006), 0.4)


def e_tale(cv, disc):
    cx, cy, s = 0.5, 0.47, 0.72
    cover = poly([(cx - s * 0.50, cy - s * 0.24), (cx, cy - s * 0.18), (cx + s * 0.50, cy - s * 0.24), (cx + s * 0.50, cy + s * 0.29),
                  (cx, cy + s * 0.35), (cx - s * 0.50, cy + s * 0.29)])
    emb(cv, cover, '#7a2a1e', bevel=0.014)
    for sg in (-1, 1):
        pg = poly([(cx, cy - s * 0.19), (cx + sg * s * 0.46, cy - s * 0.255), (cx + sg * s * 0.46, cy + s * 0.245), (cx, cy + s * 0.30)])
        cv.shape(pg, vgrad('#fbf3dc', '#d8c9a2', cy - 0.2, cy + 0.2), bevel=0.03, depth=0.8, shadow=0.15, gloss=0.1, outline=0.5, grad=0)
        lm = Z()
        for k in range(5):
            y = cy - s * 0.12 + k * s * 0.075
            lm = union(lm, line([(cx + sg * s * 0.08, y + s * 0.012), (cx + sg * s * 0.38, y - s * 0.03)], 0.006, round_caps=False))
        cv.mul(lm, 0.35)
    cv.mul(blur(rect(cx - 0.008, cy - s * 0.19, cx + 0.008, cy + s * 0.30), 0.006), 0.45)
    # the sword laid across the pages
    p0, p1 = (0.24, 0.71), (0.80, 0.21)
    blade = poly([apt(p0, p1, 0.27, -0.022), apt(p0, p1, 0.92, -0.016), apt(p0, p1, 1.0, 0.0), apt(p0, p1, 0.92, 0.016), apt(p0, p1, 0.27, 0.022)])
    emb(cv, blade, agrad('#ffffff', '#8a96a6', 50), bevel=0.012, gloss=0.8, grad=0)
    det(cv, poly(axisq(p0, p1, 0.29, 0.85, -0.004, 0.004)), '#9aa6b6')
    emb(cv, poly(axisq(p0, p1, 0.08, 0.25, -0.016, 0.016)), '#5a3420', bevel=0.008)
    emb(cv, poly(axisq(p0, p1, 0.23, 0.275, -0.075, 0.075)), agrad('#ffe48a', '#a8741c', 50), bevel=0.01, gloss=0.7, grad=0)
    emb(cv, ell(*apt(p0, p1, 0.06), rx=0.03), agrad('#ffe48a', '#a8741c', 50), bevel=0.015, gloss=0.7, grad=0)


def e_inn(cv, disc):
    iron = '#2a2a30'
    arm = union(rect(0.14, 0.175, 0.80, 0.198), ell(0.80, 0.187, 0.02),
                arc(0.22, 0.28, 0.08, 0.09, 270, 360, 0.016), line([(0.14, 0.175), (0.14, 0.36)], 0.02))
    emb(cv, inter(arm, disc), iron, bevel=0.006, gloss=0.5, shadow=0.4, outline=0.5)
    for x in (0.27, 0.73):
        emb(cv, line([(x, 0.195), (x, 0.29)], 0.012), '#55555e', bevel=0.004, shadow=0.3, outline=0.5)
    board = rrect(0.17, 0.285, 0.83, 0.665, 0.035)
    emb(cv, board, vgrad('#2c5e4a', '#163a2c', 0.285, 0.665), bevel=0.022, gloss=0.3, grad=0)
    det(cv, sub(rrect(0.195, 0.31, 0.805, 0.64, 0.025), rrect(0.21, 0.325, 0.79, 0.625, 0.02)), GOLD, bevel=0.004, gloss=0.6)
    g = agrad('#ffe48a', '#b07a1c', 55)
    bed = union(rrect(0.235, 0.375, 0.275, 0.585, 0.014),          # headboard
                rect(0.27, 0.47, 0.50, 0.525),                       # mattress
                rrect(0.48, 0.435, 0.515, 0.585, 0.01),              # footboard
                rect(0.24, 0.52, 0.26, 0.60), rect(0.49, 0.52, 0.51, 0.60))
    emb(cv, bed, g, bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
    det(cv, ell(0.315, 0.455, 0.038, 0.02), '#fff8e8', bevel=0.01)
    det(cv, rect(0.35, 0.448, 0.475, 0.475), '#e06a4a', bevel=0.006)
    bowl = inter(ell(0.665, 0.50, 0.10, 0.085), rect(0, 0.50, 1, 1))
    emb(cv, union(bowl, rrect(0.565, 0.49, 0.765, 0.51, 0.008), rect(0.635, 0.58, 0.695, 0.60)), g, bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
    steam = Z()
    for x in (0.625, 0.665, 0.705):
        steam = union(steam, line([(x, 0.47), (x - 0.012, 0.44), (x + 0.008, 0.405), (x - 0.006, 0.37)], 0.012))
    cv.flat(steam, '#ffffff', 0.9)


def e_lens(cv, disc):
    for (x, y, r) in ((0.30, 0.22, 0.008), (0.22, 0.40, 0.006), (0.40, 0.14, 0.006), (0.70, 0.62, 0.006), (0.80, 0.42, 0.007), (0.62, 0.74, 0.005)):
        cv.flat(ell(x, y, r), '#ffffff', 0.85)
    p0, p1 = (0.20, 0.72), (0.70, 0.235)
    brass = agrad('#ffe28a', '#9c6a18', 50)
    stand = union(line([apt(p0, p1, 0.42), (0.36, 0.78)], 0.018), line([apt(p0, p1, 0.42), (0.58, 0.78)], 0.018))
    emb(cv, stand, '#5a3a22', bevel=0.006, shadow=0.35, outline=0.6)
    emb(cv, poly(axisq(p0, p1, 0.00, 0.30, -0.026, 0.026)), brass, bevel=0.012, gloss=0.7, grad=0)
    emb(cv, poly(axisq(p0, p1, 0.27, 0.62, -0.038, 0.038)), brass, bevel=0.016, gloss=0.7, grad=0)
    emb(cv, poly(axisq(p0, p1, 0.59, 0.96, -0.052, 0.052)), brass, bevel=0.02, gloss=0.7, grad=0)
    emb(cv, poly(axisq(p0, p1, 0.92, 1.02, -0.062, 0.062)), agrad('#fff0b0', '#b07a1c', 50), bevel=0.012, gloss=0.8, grad=0)
    for s in (0.30, 0.62):
        det(cv, poly(axisq(p0, p1, s - 0.015, s + 0.015, -0.045 if s < 0.5 else -0.058, 0.045 if s < 0.5 else 0.058)), '#7a4e12')
    lx, ly = apt(p0, p1, 1.04)
    sparkle(cv, lx, ly, 0.13, '#ffffff', '#cfe6ff', 4, 0, 0.16, 1.0)
    sparkle(cv, lx, ly, 0.07, '#ffffff', '#ffffff', 4, 45, 0.25, 0.6)


def e_flask(cv, disc):
    glass = vgrad('#e8f6fc', '#a8c6d4', 0.34, 0.78)
    body = poly([(0.445, 0.36), (0.555, 0.36), (0.555, 0.50), (0.745, 0.735), (0.725, 0.775), (0.275, 0.775), (0.255, 0.735), (0.445, 0.50)])
    # the flame rising from the neck
    fl = spl([(0.50, 0.075), (0.545, 0.17), (0.585, 0.255), (0.565, 0.33), (0.50, 0.355), (0.435, 0.33), (0.415, 0.255), (0.46, 0.17)], 5)
    cv.glow(fl, '#ff8a20', 0.07, 0.9)
    cv.over(vgrad('#ffd23a', '#ff6a10', 0.08, 0.35), fl)
    inner = spl([(0.50, 0.17), (0.53, 0.24), (0.535, 0.30), (0.50, 0.335), (0.465, 0.30), (0.47, 0.24)], 5)
    cv.over('#fff2a0', blur(inner, 0.008))
    cv.add('#ffffff', blur(ell(0.50, 0.30, 0.025, 0.035), 0.01) * 0.8)
    emb(cv, body, glass, bevel=0.025, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    liq = inter(body, band(0.60, 1))
    cv.over(vgrad('#ff9a3a', '#c8401a', 0.60, 0.78), liq * 0.85)
    cv.add('#ffffff', inter(body, line([(0.33, 0.70), (0.47, 0.53)], 0.02)) * 0.45)
    emb(cv, rrect(0.425, 0.345, 0.575, 0.375, 0.01), '#f4fbff', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6)
    cv.add('#ffd080', blur(inter(body, band(0.36, 0.55)), 0.02) * 0.35)


def e_mine(cv, disc):
    blk = '#1e1e24'
    legs = union(line([(0.37, 0.70), (0.455, 0.23)], 0.028), line([(0.63, 0.70), (0.545, 0.23)], 0.028),
                 line([(0.545, 0.25), (0.80, 0.70)], 0.024))
    brace = union(line([(0.40, 0.55), (0.60, 0.55)], 0.018), line([(0.425, 0.40), (0.575, 0.40)], 0.018),
                  line([(0.40, 0.55), (0.575, 0.40)], 0.014), line([(0.60, 0.55), (0.425, 0.40)], 0.014),
                  line([(0.56, 0.36), (0.76, 0.62)], 0.012))
    top = rect(0.42, 0.215, 0.58, 0.25)
    wheel = union(ring(0.50, 0.17, 0.062, 0.062, 0.02), line([(0.44, 0.17), (0.56, 0.17)], 0.01), line([(0.50, 0.11), (0.50, 0.23)], 0.01))
    emb(cv, union(legs, brace, top, wheel), blk, bevel=0.008, gloss=0.6, shadow=0.45, outline=0.25)
    cv.flat(ell(0.50, 0.17, 0.016), '#5a5a64')
    wood = agrad('#e8c088', '#9a6a34', 50)
    steel = agrad('#f0f3f6', '#6a7584', 50)
    # shovel: blade at the upper left, grip at the lower right
    q0, q1 = (0.77, 0.74), (0.25, 0.22)
    emb(cv, poly(axisq(q0, q1, 0.05, 0.80, -0.017, 0.017)), wood, bevel=0.008, gloss=0.4, grad=0)
    emb(cv, poly(axisq(q0, q1, -0.03, 0.06, -0.05, 0.05)), '#3a2a1a', bevel=0.008)
    blade = spl([apt(q0, q1, 0.76, -0.020), apt(q0, q1, 0.80, -0.075), apt(q0, q1, 0.93, -0.085), apt(q0, q1, 1.06, -0.040),
                 apt(q0, q1, 1.10, 0.0), apt(q0, q1, 1.06, 0.040), apt(q0, q1, 0.93, 0.085), apt(q0, q1, 0.80, 0.075), apt(q0, q1, 0.76, 0.020)], 4)
    emb(cv, blade, steel, bevel=0.02, gloss=0.6, grad=0)
    # pick: head at the upper right
    p0, p1 = (0.23, 0.74), (0.72, 0.25)
    emb(cv, poly(axisq(p0, p1, 0.0, 1.0, -0.018, 0.018)), wood, bevel=0.008, gloss=0.4, grad=0)
    hx, hy = apt(p0, p1, 0.97)
    dx, dy = (p1[0] - p0[0]), (p1[1] - p0[1])
    Ln = math.hypot(dx, dy)
    ux, uy = dx / Ln, dy / Ln
    nx, ny = -uy, ux
    pts = []
    for i in range(21):
        t = -1 + 2 * i / 20.0
        pts.append((hx + nx * 0.17 * t - ux * 0.05 * t * t, hy + ny * 0.17 * t - uy * 0.05 * t * t))
    head = taper(pts, 0, prof=lambda t: 0.006 + 0.05 * math.sin(math.pi * t) ** 0.7)
    emb(cv, head, steel, bevel=0.014, gloss=0.6, grad=0)


def sc_wheel(cv, disc):
    hz = 0.255
    cv.over(vgrad('#f2ecc0', '#c8c88a', 0.06, hz), inter(disc, band(0, hz)))
    cv.over(vgrad('#6f7a30', '#3e4818', hz, 0.86), inter(disc, band(hz, 1)))
    road = inter(poly([(0.485, hz), (0.515, hz), (0.78, 0.90), (0.22, 0.90)]), disc)
    cv.over(vgrad('#d8c08a', '#b8945a', hz, 0.86), road)
    cv.mul(inter(union(line([(0.485, hz), (0.22, 0.90)], 0.008), line([(0.515, hz), (0.78, 0.90)], 0.008)), disc), 0.35)
    dash = Z()
    for (y0, y1) in ((0.27, 0.29), (0.31, 0.345), (0.375, 0.43), (0.47, 0.55), (0.60, 0.71), (0.77, 0.90)):
        w0, w1 = 0.002 + (y0 - hz) * 0.016, 0.002 + (y1 - hz) * 0.016
        dash = union(dash, poly([(0.5 - w0, y0), (0.5 + w0, y0), (0.5 + w1, y1), (0.5 - w1, y1)]))
    cv.over('#f6ecd0', inter(dash, disc) * 0.85)
    cv.add('#ffffff', blur(inter(disc, band(hz - 0.01, hz + 0.01)), 0.01) * 0.3)


def e_wheel(cv, disc):
    cx, cy, R = 0.5, 0.565, 0.205
    cv.mul(blur(ell(cx + 0.02, cy + R + 0.005, R * 0.9, 0.03), 0.015), 0.5)
    sp = Z()
    for k in range(10):
        a = math.radians(k * 36 + 9)
        sp = union(sp, line([(cx + 0.04 * math.cos(a), cy + 0.04 * math.sin(a)), (cx + (R - 0.03) * math.cos(a), cy + (R - 0.03) * math.sin(a))], 0.022))
    emb(cv, sp, '#a8743a', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    emb(cv, ring(cx, cy, R - 0.035, R - 0.035, 0.040), agrad('#d09a5a', '#7a4a1e', 50), bevel=0.016, gloss=0.4, grad=0)
    emb(cv, ring(cx, cy, R - 0.004, R - 0.004, 0.024), agrad('#9aa0a8', '#3a3e46', 50), bevel=0.01, gloss=0.6, shadow=0.2, grad=0)
    emb(cv, ell(cx, cy, 0.055), agrad('#c88a4a', '#6a3e18', 50), bevel=0.025, gloss=0.5, grad=0)
    det(cv, ell(cx, cy, 0.024), '#5a5e66', bevel=0.012, gloss=0.6)


def e_wing(cv, disc):
    cx, cy = 0.5, 0.43
    for side in (-1, 1):
        def X(x):
            return cx + side * (x - cx)
        wing = spl([(X(0.555), cy - 0.075), (X(0.66), cy - 0.115), (X(0.78), cy - 0.150), (X(0.885), cy - 0.165), (X(0.875), cy - 0.125),
                    (X(0.815), cy - 0.085), (X(0.84), cy - 0.068), (X(0.745), cy - 0.02), (X(0.765), cy - 0.002), (X(0.66), cy + 0.045),
                    (X(0.675), cy + 0.062), (X(0.575), cy + 0.085)], 4)
        emb(cv, wing, agrad('#ffffff', '#8692a2', 60 if side < 0 else 120), bevel=0.02, gloss=0.7, grad=0)
        grooves = Z()
        for (x0, y0, x1, y1) in ((0.60, -0.035, 0.82, -0.115), (0.60, 0.0, 0.76, -0.045), (0.59, 0.04, 0.69, 0.02)):
            grooves = union(grooves, line([(X(x0), cy + y0), (X(x1), cy + y1)], 0.008))
        cv.mul(inter(grooves, wing), 0.35)
    cv.mul(blur(shift(ell(cx, cy, 0.095), 0.01, 0.016), 0.012), 0.45)
    emb(cv, ell(cx, cy, 0.095), '#2a5ab8', bevel=0.02, gloss=0.6, shadow=0.3, outline=0.75)
    det(cv, ell(cx, cy, 0.064), '#ffffff', bevel=0.012, gloss=0.4)
    det(cv, ell(cx, cy, 0.034), '#2a5ab8', bevel=0.01, gloss=0.6)


def e_seal(cv, disc):
    cx, cy, a = 0.47, 0.45, 7
    sheet = rot(rect(cx - 0.21, cy - 0.25, cx + 0.21, cy + 0.27), a, cx, cy)
    emb(cv, sheet, vgrad('#fffaf0', '#e2d4b2', 0.2, 0.75), bevel=0.012, gloss=0.2, grad=0)
    for (y, h) in ((-0.25, 0.04), (0.27, 0.04)):
        rl = rot(rrect(cx - 0.235, cy + y - h, cx + 0.235, cy + y + h, h), a, cx, cy)
        emb(cv, rl, vgrad('#f6ecd4', '#bba878', cy + y - h, cy + y + h), bevel=0.03, gloss=0.4, grad=0)
    lm = Z()
    for k in range(7):
        yy = cy - 0.175 + k * 0.058
        lm = union(lm, rect(cx - 0.17, yy, cx - 0.13, yy + 0.010), rect(cx - 0.10, yy, cx + 0.10 + 0.05 * ((k * 37) % 3) / 2.0, yy + 0.010))
    cv.mul(rot(lm, a, cx, cy), 0.55)
    cv.mul(rot(rect(cx - 0.115, cy - 0.20, cx - 0.112, cy + 0.20), a, cx, cy), 0.3)
    # the red wax seal on the corner
    sx, sy = 0.665, 0.655
    blob = Z()
    for k in range(9):
        t = 2 * math.pi * k / 9
        blob = union(blob, ell(sx + 0.075 * math.cos(t), sy + 0.075 * math.sin(t), 0.038))
    blob = union(blob, ell(sx, sy, 0.085))
    emb(cv, blob, '#b8221c', bevel=0.025, gloss=0.6, shadow=0.5, outline=0.7)
    det(cv, ring(sx, sy, 0.055, 0.055, 0.012), '#8a1410', bevel=0.006, depth=-1, gloss=0.2)
    det(cv, star(sx, sy, 0.035, 6, 0.5), '#8a1410', bevel=0.006, depth=-1, gloss=0.2)


def e_shadow(cv, disc):
    env = rect(0.19, 0.38, 0.81, 0.76)
    emb(cv, env, vgrad('#f4ead2', '#cdbd96', 0.38, 0.76), bevel=0.012, gloss=0.2, grad=0)
    flap = poly([(0.19, 0.38), (0.81, 0.38), (0.50, 0.60)])
    det(cv, flap, vgrad('#e8dcc0', '#d6c69e', 0.38, 0.6), bevel=0.01, gloss=0.2)
    cv.mul(union(line([(0.19, 0.76), (0.43, 0.56)], 0.008), line([(0.81, 0.76), (0.57, 0.56)], 0.008)), 0.3)
    # the broken seal
    sx, sy = 0.50, 0.60
    crack = line([(sx - 0.02, sy - 0.08), (sx + 0.012, sy - 0.03), (sx - 0.012, sy + 0.01), (sx + 0.02, sy + 0.08)], 0.016)
    seal = sub(ell(sx, sy, 0.068), crack)
    emb(cv, shift(inter(seal, rect(0, 0, sx + 0.004, 1)), -0.012, 0.004), '#c0261e', bevel=0.02, gloss=0.6, shadow=0.45, outline=0.7)
    emb(cv, shift(inter(seal, rect(sx - 0.004, 0, 1, 1)), 0.012, -0.002), '#c0261e', bevel=0.02, gloss=0.6, shadow=0.45, outline=0.7)
    # the black half-mask over it
    mcx, mcy = 0.5, 0.33
    m = spl([(mcx - 0.30, mcy - 0.045), (mcx - 0.17, mcy - 0.085), (mcx, mcy - 0.06), (mcx + 0.17, mcy - 0.085), (mcx + 0.30, mcy - 0.045),
             (mcx + 0.27, mcy + 0.045), (mcx + 0.15, mcy + 0.09), (mcx + 0.045, mcy + 0.06), (mcx, mcy + 0.035), (mcx - 0.045, mcy + 0.06),
             (mcx - 0.15, mcy + 0.09), (mcx - 0.27, mcy + 0.045)], 5)
    eyes = union(leafp(mcx - 0.12, mcy + 0.0, 0.12, 0.055, -8), leafp(mcx + 0.12, mcy + 0.0, 0.12, 0.055, 8))
    ties = union(taper([(mcx - 0.29, mcy), (mcx - 0.36, mcy + 0.05), (mcx - 0.35, mcy + 0.13)], 0.03, 0.012),
                 taper([(mcx + 0.29, mcy), (mcx + 0.36, mcy + 0.05), (mcx + 0.35, mcy + 0.13)], 0.03, 0.012))
    emb(cv, ties, '#1a1a1e', bevel=0.006, gloss=0.5, shadow=0.4, outline=0.3)
    emb(cv, sub(m, eyes), agrad('#4a4a56', '#08080a', 60), bevel=0.03, gloss=0.9, shadow=0.55, outline=0.3, grad=0)


def sc_wall(cv, disc):
    cv.over(rgrad(0.5, 0.42, 0.4, '#9a9c96', '#6e706c'), disc)
    cloth(cv, 0.1, disc)


def e_wall(cv, disc):
    c = (0.5, 0.40)

    def scale(pts, k):
        return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for (x, y) in pts]
    P = [(0.215, 0.24), (0.785, 0.24), (0.785, 0.40), (0.5, 0.735), (0.215, 0.40)]
    curtain_y = (0.155, 0.245)
    moat = inter(union(poly(scale(P, 1.22)), band(curtain_y[0] - 0.05, curtain_y[1] + 0.035)), disc)
    cv.over('#3c5160', moat)
    cv.add('#7fa0b8', blur(sub(moat, shift(moat, 0.01, 0.015)), 0.01) * 0.3)
    curtain = inter(band(curtain_y[0], curtain_y[1]), disc)
    outer = poly(P)
    inner = poly(scale(P, 0.70))
    stone = vgrad('#efe8d6', '#b8b0a0', 0.15, 0.74)
    emb(cv, union(curtain, outer), stone, bevel=0.03, gloss=0.4, shadow=0.55, outline=0.6, grad=0)
    det(cv, inner, vgrad('#7f9a52', '#5a7438', 0.25, 0.60), bevel=0.02, depth=-1.0, gloss=0.1)
    det(cv, inter(band(0.19, 0.205), disc) * (1 - outer), '#d8d0bc', bevel=0.003)
    cv.mul(blur(inter(sub(poly(scale(P, 0.86)), poly(scale(P, 0.82))), outer), 0.003), 0.25)


def e_bell(cv, disc):
    cx = 0.5
    R = [(0.0, 0.205), (0.065, 0.21), (0.11, 0.245), (0.125, 0.33), (0.135, 0.46), (0.17, 0.57), (0.235, 0.635), (0.25, 0.665), (0.0, 0.66)]
    pts = [(cx + x, y) for (x, y) in R] + [(cx - x, y) for (x, y) in R[::-1]]
    bell = poly(smooth(pts, 4))
    emb(cv, ring(cx, 0.165, 0.04, 0.035, 0.022), agrad('#f0c070', '#7a4a18', 50), bevel=0.01, gloss=0.6, shadow=0.35)
    emb(cv, ell(cx, 0.705, 0.042), agrad('#e0a050', '#6a3a10', 50), bevel=0.02, gloss=0.6)
    emb(cv, bell, hgrad('#f6cc80', '#8a5418', 0.28, 0.78), bevel=0.05, gloss=0.65, grad=0.1)
    for y in (0.60, 0.625):
        cv.mul(inter(band(y, y + 0.008), bell), 0.35)
    cv.add('#ffffff', inter(blur(line([(0.43, 0.25), (0.40, 0.52)], 0.03), 0.012), bell) * 0.25)
    cr = union(rect(cx - 0.016, 0.375, cx + 0.016, 0.475), rect(cx - 0.05, 0.409, cx + 0.05, 0.441))
    det(cv, cr, '#ffffff', bevel=0.006, gloss=0.4, outline=0.5)


def e_altar(cv, disc):
    gold = agrad('#ffe48a', '#a8741c', 55)
    # forearm with a sleeve cuff, coming in from the lower left
    emb(cv, taper([(0.19, 0.80), (0.26, 0.73), (0.33, 0.68)], 0.14, 0.13), gold, bevel=0.03, gloss=0.5, grad=0)
    emb(cv, poly([(0.13, 0.755), (0.215, 0.675), (0.285, 0.745), (0.20, 0.825)]), agrad('#e8dcff', '#8a70b8', 50), bevel=0.02, gloss=0.4, grad=0)
    # thumb behind, raised
    emb(cv, line([(0.35, 0.66), (0.365, 0.57), (0.40, 0.515)], 0.058), gold, bevel=0.022, gloss=0.6, shadow=0.35, grad=0)
    # palm
    emb(cv, ell(0.455, 0.665, 0.155, 0.072), gold, bevel=0.03, gloss=0.6, grad=0)
    # four fingers, curling up at the tips
    for i, (y0, tip) in enumerate(((0.615, 0.80), (0.648, 0.835), (0.681, 0.825), (0.712, 0.785))):
        f = line([(0.53, y0 + 0.004), (tip - 0.06, y0 - 0.004), (tip, y0 - 0.034)], 0.050)
        emb(cv, f, gold, bevel=0.02, gloss=0.6, shadow=0.3, outline=0.75, grad=0)
    # the small white lamp with its steady flame, resting on the palm
    lamp = union(inter(ell(0.47, 0.585, 0.11, 0.05), band(0.57, 1)), ell(0.47, 0.575, 0.09, 0.03),
                 poly([(0.54, 0.565), (0.64, 0.545), (0.64, 0.57), (0.56, 0.60)]))
    emb(cv, lamp, vgrad('#ffffff', '#b8b8c8', 0.54, 0.64), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.75, grad=0)
    det(cv, ring(0.38, 0.575, 0.025, 0.025, 0.012), '#e6e6ee')
    fx, fy = 0.635, 0.51
    flame = spl([(fx, fy - 0.10), (fx + 0.03, fy - 0.03), (fx + 0.02, fy + 0.025), (fx, fy + 0.035), (fx - 0.02, fy + 0.025), (fx - 0.03, fy - 0.03)], 5)
    cv.glow(flame, '#ffc860', 0.06, 0.9)
    cv.over(vgrad('#fff8c0', '#ff9a30', fy - 0.10, fy + 0.035), flame)
    cv.over('#ffffff', blur(ell(fx, fy + 0.005, 0.01, 0.02), 0.006))


def e_beast(cv, disc):
    # the horse, behind, facing left
    horse = spl([(0.585, 0.12), (0.625, 0.205), (0.70, 0.235), (0.79, 0.34), (0.845, 0.50), (0.86, 0.66), (0.86, 0.80), (0.66, 0.80),
                 (0.64, 0.62), (0.60, 0.50), (0.555, 0.45), (0.47, 0.475), (0.38, 0.505), (0.31, 0.50), (0.275, 0.465),
                 (0.29, 0.415), (0.36, 0.33), (0.45, 0.24), (0.53, 0.19), (0.555, 0.14)], 4)
    emb(cv, horse, agrad('#9a5e34', '#4a2812', 50), bevel=0.03, gloss=0.5, grad=0)
    mane = spl([(0.62, 0.20), (0.71, 0.22), (0.80, 0.33), (0.86, 0.50), (0.87, 0.70), (0.82, 0.70), (0.79, 0.50), (0.73, 0.34), (0.66, 0.26)], 4)
    det(cv, inter(mane, horse), '#2a160a', bevel=0.01, gloss=0.3)
    det(cv, ell(0.505, 0.30, 0.022, 0.016), '#120a06', bevel=0.006, gloss=0.8)
    det(cv, ell(0.315, 0.455, 0.018, 0.012), '#2a160a', depth=-1)
    # the hound, in front, facing left
    hound = spl([(0.50, 0.50), (0.42, 0.515), (0.35, 0.545), (0.26, 0.565), (0.185, 0.59), (0.17, 0.62), (0.20, 0.645), (0.27, 0.66),
                 (0.33, 0.69), (0.40, 0.745), (0.44, 0.83), (0.62, 0.83), (0.60, 0.70), (0.57, 0.58)], 4)
    emb(cv, hound, agrad('#fbf3e2', '#b8a888', 50), bevel=0.025, gloss=0.5, grad=0)
    ear = spl([(0.48, 0.52), (0.53, 0.55), (0.54, 0.64), (0.51, 0.72), (0.47, 0.70), (0.455, 0.60)], 4)
    emb(cv, ear, agrad('#a8703a', '#5a3414', 50), bevel=0.016, gloss=0.4, shadow=0.35, outline=0.6, grad=0)
    det(cv, ell(0.175, 0.605, 0.022, 0.018), '#1a1210', bevel=0.008, gloss=0.8)
    det(cv, ell(0.37, 0.575, 0.016, 0.012), '#1a1210', bevel=0.006, gloss=0.8)
    cv.mul(line([(0.20, 0.638), (0.30, 0.655)], 0.006), 0.5)


def e_grove(cv, disc):
    gold = agrad('#ffe48a', '#a8741c', 55)
    pts = bez2((0.17, 0.545), (0.42, 0.91), (0.81, 0.52), 32)
    horn = taper(pts, 0, prof=lambda t: 0.036 + 0.095 * t ** 2.0)
    cord = line(bez2((0.25, 0.63), (0.48, 0.50), (0.70, 0.63)), 0.017)
    emb(cv, cord, '#a8302a', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    emb(cv, horn, gold, bevel=0.026, gloss=0.7, grad=0)
    bx, by = pts[-1]
    tx, ty = pts[-1][0] - pts[-3][0], pts[-1][1] - pts[-3][1]
    ang = math.degrees(math.atan2(-ty, tx))
    det(cv, leafp(bx, by, 0.14, 0.06, ang + 90), '#7a4e12', bevel=0.014, depth=-1)
    emb(cv, ell(0.163, 0.545, 0.026), gold, bevel=0.012, gloss=0.6, shadow=0.3)
    # oak leaf and acorn above it
    lcx, lcy, L, ang = 0.42, 0.34, 0.34, 28
    lp = []
    for i in range(25):
        t = i / 24.0
        w = 0.085 * math.sin(math.pi * t) ** 0.7 * (0.72 + 0.28 * math.cos(2 * math.pi * 4.0 * t))
        lp.append((L * (t - 0.5), -w))
    for i in range(23, 0, -1):
        t = i / 24.0
        w = 0.085 * math.sin(math.pi * t) ** 0.7 * (0.72 + 0.28 * math.cos(2 * math.pi * 4.0 * t + 0.6))
        lp.append((L * (t - 0.5), w))
    leaf = poly(tp(lp, lcx, lcy, ang))
    emb(cv, leaf, agrad('#a8e070', '#3f8a2a', 50), bevel=0.018, gloss=0.5, grad=0)
    vein = line(tp([(-L * 0.55, 0), (L * 0.45, 0)], lcx, lcy, ang), 0.01)
    cv.mul(inter(vein, leaf), 0.3)
    stalk = line(tp([(-L * 0.62, 0), (-L * 0.48, 0)], lcx, lcy, ang), 0.014)
    emb(cv, stalk, '#4a7a2a', bevel=0.004, shadow=0.2, outline=0.5)
    ax, ay = 0.685, 0.31
    emb(cv, ell(ax, ay + 0.035, 0.045, 0.058), agrad('#e8b860', '#8a5a1a', 50), bevel=0.025, gloss=0.6, grad=0)
    cap = inter(ell(ax, ay, 0.058, 0.045), rect(0, 0, 1, ay + 0.012))
    emb(cv, cap, '#6a4520', bevel=0.016, gloss=0.3, shadow=0.3, grad=0)
    cv.mul(inter(union(*[line([(ax - 0.06 + 0.024 * k, ay - 0.05), (ax - 0.03 + 0.024 * k, ay + 0.02)], 0.005) for k in range(5)]), cap), 0.3)
    emb(cv, line([(ax, ay - 0.04), (ax + 0.01, ay - 0.075)], 0.012), '#6a4520', bevel=0.004, shadow=0.2, outline=0.5)


def e_cloud(cv, disc):
    mast = rect(0.488, 0.27, 0.512, 0.80)
    yard = rect(0.33, 0.335, 0.67, 0.355)
    guys = union(line([(0.5, 0.29), (0.30, 0.80)], 0.007), line([(0.5, 0.29), (0.70, 0.80)], 0.007))
    cv.flat(guys, '#d8ece6', 0.7)
    emb(cv, rect(0.42, 0.78, 0.58, 0.81), '#5a6a64', bevel=0.006)
    emb(cv, union(mast, yard), vgrad('#ffffff', '#c8d0d0', 0.27, 0.8), bevel=0.008, gloss=0.5, grad=0)
    emb(cv, ell(0.5, 0.265, 0.018), '#ffffff', bevel=0.01, gloss=0.6)
    hx = 0.625
    cv.flat(line([(hx, 0.355), (hx, 0.405)], 0.008), '#e8f0f0')
    cone = poly([(hx - 0.075, 0.40), (hx + 0.075, 0.40), (hx, 0.58)])
    emb(cv, cone, agrad('#55555e', '#060608', 60), bevel=0.02, gloss=0.6, shadow=0.5, outline=0.4, grad=0)
    cloud = union(ell(0.34, 0.205, 0.12, 0.075), ell(0.50, 0.165, 0.14, 0.10), ell(0.67, 0.21, 0.12, 0.072),
                  rrect(0.24, 0.19, 0.78, 0.26, 0.035))
    emb(cv, inter(cloud, disc), vgrad('#c8ccd0', '#6c7278', 0.07, 0.26), bevel=0.04, gloss=0.35, shadow=0.4, outline=0.5, grad=0)


def sc_home(cv, disc):
    g = 0.555
    cv.over(vgrad('#ffd9a0', '#f0a050', 0.06, g), inter(disc, band(0, g)))
    cv.over(vgrad('#7a4424', '#4a2410', g, 0.86), inter(disc, band(g, 1)))
    cloth(cv, 0.08, disc)
    cv.flat(inter(disc, band(g - 0.004, g + 0.012)), '#5a7a2a')


def e_home(cv, disc):
    g = 0.555
    walls = rect(0.32, 0.345, 0.68, g)
    roof = poly([(0.265, 0.36), (0.5, 0.185), (0.735, 0.36)])
    emb(cv, rect(0.60, 0.20, 0.645, 0.30), '#8a3a26', bevel=0.006)
    emb(cv, walls, vgrad('#f4dcb0', '#c8a070', 0.345, g), bevel=0.012, gloss=0.2, grad=0)
    emb(cv, roof, agrad('#b0442a', '#5a1a10', 60), bevel=0.016, gloss=0.4, grad=0)
    win = rect(0.37, 0.39, 0.465, 0.48)
    cv.glow(win, '#ffd060', 0.03, 0.8)
    det(cv, win, '#ffe27a', bevel=0.004, gloss=0.4, depth=-0.5)
    cv.mul(union(rect(0.414, 0.39, 0.421, 0.48), rect(0.37, 0.431, 0.465, 0.438)), 0.5)
    det(cv, rect(0.53, 0.415, 0.62, g), '#5a3218', bevel=0.006, depth=-0.6)
    # the brick sewer arch under the street
    acx, acy, R = 0.5, 0.745, 0.145
    tun = inter(union(ell(acx, acy, R - 0.045), rect(acx - R + 0.045, acy, acx + R - 0.045, 0.86)), disc)
    cv.over(vgrad('#2a160c', '#0c0604', acy - R, 0.86), tun)
    cv.flat(inter(tun, band(0.80, 0.86)), '#3a6a8a', 0.8)
    archm = inter(sub(union(ell(acx, acy, R), rect(acx - R, acy, acx + R, 0.86)), union(ell(acx, acy, R - 0.045), rect(acx - R + 0.045, acy, acx + R - 0.045, 0.9))), disc)
    emb(cv, archm, agrad('#d8784a', '#8a3a1e', 50), bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6, grad=0)
    joints = Z()
    for k in range(9):
        a = math.radians(180 + k * 22.5)
        joints = union(joints, line([(acx + (R - 0.045) * math.cos(a), acy + (R - 0.045) * math.sin(a)), (acx + R * math.cos(a), acy + R * math.sin(a))], 0.006))
    cv.mul(inter(joints, archm), 0.5)


def e_mind(cv, disc):
    head = spl([(0.53, 0.125), (0.66, 0.155), (0.75, 0.255), (0.775, 0.38), (0.745, 0.50), (0.685, 0.585), (0.675, 0.69), (0.70, 0.86),
                (0.44, 0.86), (0.455, 0.70), (0.41, 0.655), (0.355, 0.64), (0.335, 0.605), (0.335, 0.57), (0.315, 0.555), (0.325, 0.535),
                (0.31, 0.515), (0.32, 0.495), (0.272, 0.468), (0.292, 0.425), (0.312, 0.385), (0.305, 0.325), (0.335, 0.24), (0.42, 0.16)], 5)
    emb(cv, head, vgrad('#ffffff', '#c8c0dc', 0.12, 0.86), bevel=0.035, gloss=0.5, grad=0)
    cv.mul(inter(blur(ell(0.66, 0.44, 0.03, 0.045), 0.01), head), 0.12)
    pts = []
    cx, cy = 0.555, 0.335
    for i in range(120):
        th = i / 119.0 * 3.4 * math.pi
        r = 0.006 + 0.0098 * th
        pts.append((cx + r * math.cos(th + 1.2), cy + r * math.sin(th + 1.2)))
    sp = line(pts, 0.022)
    cv.glow(sp, '#ffd060', 0.015, 0.5)
    emb(cv, sp, agrad('#ffe48a', '#a8741c', 50), bevel=0.008, gloss=0.7, shadow=0.3, outline=0.55, grad=0)


# ================================================================ NT - destiny veteran lines
def e_swarm(cv, disc):
    cx, cy = 0.5, 0.45
    K.rays(cv, cx, cy, '#fff2c0', 16, 0.25, 0.35)
    cv.glow(ell(cx, cy, 0.09), '#ffd860', 0.07, 1.0)
    emb(cv, ell(cx, cy, 0.085), rgrad(cx - 0.02, cy - 0.025, 0.1, '#ffffff', '#ffc030'), bevel=0.03, gloss=0.4, shadow=0.2, outline=0.4, grad=0)
    hexes = Z()
    for k in range(10):
        a = 2 * math.pi * k / 10 - math.pi / 2
        hexes = union(hexes, regpoly(cx + 0.245 * math.cos(a), cy + 0.245 * math.sin(a), 0.048, 6, a))
    emb(cv, hexes, agrad('#ffe48a', '#a8741c', 50), bevel=0.014, gloss=0.7, shadow=0.45, outline=0.7, grad=0)


def e_voyage(cv, disc):
    sx, sy = 0.29, 0.635
    ex, ey = 0.715, 0.245
    pts = bez2((sx + 0.04, sy - 0.035), (0.50, 0.54), (ex, ey), 30)
    tr = taper(pts, 0.010, 0.036)
    cv.glow(tr, '#cfe6ff', 0.016, 0.6)
    cv.shape(tr, vgrad('#ffffff', '#c8d4e2', 0.2, 0.62), bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
    dx, dy = pts[-1][0] - pts[-3][0], pts[-1][1] - pts[-3][1]
    ang = math.degrees(math.atan2(-dy, dx))
    shp = (ex + 0.012, ey - 0.010)
    ship = poly(tp([(0.085, 0), (-0.05, -0.05), (-0.022, 0), (-0.05, 0.05)], shp[0], shp[1], ang))
    cv.glow(ship, '#ffffff', 0.02, 0.6)
    emb(cv, ship, '#ffffff', bevel=0.014, gloss=0.6, shadow=0.35, outline=0.8)
    cv.glow(ell(sx, sy, 0.06), '#fff8e0', 0.08, 1.0)
    sparkle(cv, sx, sy, 0.15, '#ffffff', '#fff2c0', 4, 0, 0.14, 0.9)
    sparkle(cv, sx, sy, 0.08, '#ffffff', '#ffffff', 4, 45, 0.25, 0.5)
    cv.flat(ell(sx, sy, 0.035), '#ffffff')


def e_garden(cv, disc):
    K.planet(cv, 0.5, 0.585, 0.205, 'mars')
    cv.over((0.03, 0.03, 0.05), np.clip(ring(0.5, 0.585, 0.205, 0.205, 0.01), 0, 1) * 0.6)
    green = agrad('#a8f070', '#2f8a2a', 50)
    stem = taper(bez2((0.5, 0.39), (0.49, 0.30), (0.515, 0.20), 16), 0.03, 0.016)
    emb(cv, stem, green, bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6, grad=0)
    emb(cv, union(leafp(0.405, 0.255, 0.17, 0.085, 28), leafp(0.60, 0.215, 0.17, 0.08, -22)), green, bevel=0.02, gloss=0.5, shadow=0.4, outline=0.65, grad=0)
    cv.mul(union(line(tp([(-0.07, 0), (0.07, 0)], 0.405, 0.255, 28), 0.006), line(tp([(-0.07, 0), (0.07, 0)], 0.60, 0.215, -22), 0.006)), 0.3)


def e_concord(cv, disc):
    cx, cy, R = 0.5, 0.45, 0.255
    pl = Z()
    for k in range(9):
        a = 2 * math.pi * k / 9 - math.pi / 2
        pl = union(pl, ell(cx + R * math.cos(a), cy + R * math.sin(a), 0.036))
    emb(cv, pl, rgrad(0.45, 0.40, 0.4, '#ffffff', '#c8d4e4'), bevel=0.025, gloss=0.6, shadow=0.45, outline=0.7, grad=0)
    p0, p1 = (0.24, 0.72), (0.76, 0.20)
    blue = agrad('#d8f0ff', '#5aa8e0', 50)
    br = poly(axisq(p0, p1, 0.0, 0.92, -0.011, 0.011))
    leaves = Z()
    for k in range(6):
        s = 0.16 + k * 0.14
        for side in (-1, 1):
            x, y = apt(p0, p1, s + (0.04 if side > 0 else 0), side * 0.048)
            leaves = union(leaves, leafp(x, y, 0.12, 0.042, 45 + side * 38))
    x, y = apt(p0, p1, 0.98)
    leaves = union(leaves, leafp(x, y, 0.11, 0.04, 45))
    emb(cv, union(br, leaves), blue, bevel=0.012, gloss=0.6, shadow=0.45, outline=0.7, grad=0)
    for s, side in ((0.30, 1), (0.58, -1)):
        x, y = apt(p0, p1, s, side * 0.03)
        emb(cv, ell(x, y, 0.022, 0.028), '#ffffff', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)


def e_chronicle(cv, disc):
    # the closed book
    red = '#8a2a22'
    topc = poly([(0.20, 0.585), (0.70, 0.585), (0.80, 0.645), (0.30, 0.645)])
    pages = poly([(0.30, 0.645), (0.80, 0.645), (0.80, 0.70), (0.30, 0.70)])
    spine = poly([(0.20, 0.585), (0.30, 0.645), (0.30, 0.725), (0.20, 0.665)])
    botc = poly([(0.30, 0.70), (0.80, 0.70), (0.80, 0.725), (0.30, 0.725)])
    allb = union(topc, pages, spine, botc)
    cv.mul(blur(shift(allb, 0.014, 0.02), 0.02), 0.5)
    cv.over((0.03, 0.03, 0.05), np.clip(blur(allb, 0.006) * 2.6, 0, 1) * 0.75)
    det(cv, pages, vgrad('#fbf3dc', '#d8c9a2', 0.645, 0.70), bevel=0.006)
    cv.mul(union(*[rect(0.30, 0.655 + 0.012 * k, 0.80, 0.658 + 0.012 * k) for k in range(4)]), 0.25)
    det(cv, botc, darken(red, 0.2), bevel=0.004)
    det(cv, spine, darken(red, 0.25), bevel=0.008, gloss=0.3)
    det(cv, topc, agrad('#c04a3a', '#6a1a14', 20), bevel=0.01, gloss=0.4)
    det(cv, sub(poly([(0.25, 0.595), (0.68, 0.595), (0.74, 0.632), (0.31, 0.632)]), poly([(0.27, 0.6), (0.67, 0.6), (0.72, 0.628), (0.32, 0.628)])), GOLD, bevel=0.003)
    # the hourglass standing on it
    cx = 0.5
    gold = agrad('#ffe48a', '#a8741c', 50)
    glass = spl([(cx - 0.10, 0.18), (cx + 0.10, 0.18), (cx + 0.095, 0.27), (cx + 0.02, 0.37), (cx + 0.095, 0.47), (cx + 0.10, 0.56),
                 (cx - 0.10, 0.56), (cx - 0.095, 0.47), (cx - 0.02, 0.37), (cx - 0.095, 0.27)], 4)
    cv.over('#cfe6f4', glass * 0.45)
    sand_low = inter(glass, union(poly([(cx - 0.11, 0.56), (cx - 0.08, 0.50), (cx, 0.455), (cx + 0.08, 0.50), (cx + 0.11, 0.56)]), band(0.53, 0.56)))
    sand_up = inter(glass, union(band(0.30, 0.37), rect(0, 0, 0, 0)))
    cv.over(vgrad('#ffe080', '#d09a30', 0.30, 0.56), union(sand_low, sand_up))
    cv.flat(rect(cx - 0.006, 0.37, cx + 0.006, 0.47), '#f0c050')
    cv.over((0.03, 0.03, 0.05), np.clip(sub(blur(glass, 0.004) * 2.6, glass * 2.0), 0, 1) * 0.7)
    cv.add('#ffffff', inter(line([(cx - 0.065, 0.21), (cx - 0.06, 0.30)], 0.014), glass) * 0.6)
    cv.add('#ffffff', inter(line([(cx - 0.065, 0.45), (cx - 0.07, 0.53)], 0.014), glass) * 0.5)
    posts = union(rect(cx - 0.13, 0.17, cx - 0.11, 0.57), rect(cx + 0.11, 0.17, cx + 0.13, 0.57))
    emb(cv, posts, gold, bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
    emb(cv, union(rrect(cx - 0.155, 0.135, cx + 0.155, 0.18, 0.012), rrect(cx - 0.155, 0.555, cx + 0.155, 0.60, 0.012)), gold, bevel=0.014, gloss=0.7, grad=0)


# ================================================================ NV - role lines (scenes inside the round field)
def sc_itinerancy(cv, disc):
    hz = 0.42
    cv.over(vgrad('#eaf2f6', '#c4dbe8', 0.06, hz), inter(disc, band(0, hz)))
    cv.over(vgrad('#a8a058', '#6f7234', hz, 0.86), inter(disc, band(hz, 1)))
    hills = inter(union(ell(0.25, hz + 0.02, 0.22, 0.06), ell(0.78, hz + 0.01, 0.25, 0.05)), disc)
    cv.over('#8a9a5a', hills * 0.8)
    pts = [(0.53, hz), (0.56, 0.46), (0.47, 0.52), (0.40, 0.58), (0.52, 0.66), (0.70, 0.74), (0.62, 0.86)]
    pts = smooth(pts, 6, closed=False)
    road = inter(taper(pts, 0.012, 0.15), disc)
    cv.over(vgrad('#f0c878', '#c8903a', hz, 0.86), road)
    cv.mul(inter(sub(blur(road, 0.006), road) * 3, disc), 0.25)


def e_itinerancy(cv, disc):
    p0, p1 = (0.47, 0.80), (0.405, 0.15)
    emb(cv, poly(axisq(p0, p1, 0.0, 1.0, -0.017, 0.017)), agrad('#b07a44', '#5a3418', 50), bevel=0.01, gloss=0.4, grad=0)
    emb(cv, ell(*apt(p0, p1, 1.0), rx=0.024), '#7a4a22', bevel=0.012, gloss=0.4)
    kx, ky = apt(p0, p1, 0.88)
    emb(cv, line([(kx, ky), (kx + 0.06, ky + 0.02)], 0.012), '#7a5a3a', bevel=0.004, shadow=0.2, outline=0.5)
    sack = spl([(kx + 0.06, ky + 0.01), (kx + 0.12, ky + 0.035), (kx + 0.165, ky + 0.10), (kx + 0.15, ky + 0.165), (kx + 0.09, ky + 0.185),
                (kx + 0.035, ky + 0.16), (kx + 0.025, ky + 0.09), (kx + 0.045, ky + 0.04)], 4)
    emb(cv, sack, agrad('#f2e2c0', '#a8865a', 50), bevel=0.03, gloss=0.4, grad=0)
    det(cv, ell(kx + 0.06, ky + 0.025, 0.026, 0.016), '#9a5a2a', bevel=0.008)
    cv.mul(inter(line([(kx + 0.09, ky + 0.06), (kx + 0.10, ky + 0.16)], 0.006), sack), 0.3)


def sc_groundwork(cv, disc):
    g = 0.47
    cv.over(vgrad('#c4ccc8', '#8e9a96', 0.06, g), inter(disc, band(0, g)))
    cv.over(vgrad('#4a3220', '#24160c', g, 0.86), inter(disc, band(g, 1)))
    n = noise(cv.rng, 18, 2)
    wet = inter(disc, band(g + 0.03, 1)) * np.clip((n - 0.55) * 4, 0, 1)
    cv.add('#7a8a90', wet * 0.18)
    puddle = inter(ell(0.70, 0.76, 0.12, 0.03), disc)
    cv.over(vgrad('#8a9aa0', '#4a5a60', 0.73, 0.79), puddle * 0.85)


def e_groundwork(cv, disc):
    g = 0.47
    # the strip of green bog grass along the top of the soil
    grass = inter(band(g - 0.012, g + 0.026), disc)
    tufts = Z()
    for k in range(17):
        x = 0.11 + k * 0.049 + 0.01 * math.sin(k * 2.3)
        h = 0.04 + 0.025 * ((k * 7) % 3) / 2.0
        tufts = union(tufts, poly([(x - 0.018, g + 0.01), (x - 0.004, g - h), (x + 0.004, g - h * 0.6), (x + 0.018, g + 0.01)]))
    emb(cv, inter(union(grass, tufts), disc), agrad('#b8e868', '#3a7a2a', 70), bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6, grad=0)
    # the rope coil lying beside it
    rope = agrad('#f6e4b4', '#a8884a', 50)
    rc = (0.29, 0.645)
    for k in range(3):
        r = 0.125 - k * 0.04
        emb(cv, ring(rc[0], rc[1] - k * 0.008, r, r * 0.42, 0.026), rope, bevel=0.01, gloss=0.5,
            shadow=0.45 if k == 0 else 0.3, outline=0.85, grad=0)
    emb(cv, taper([(0.405, 0.635), (0.47, 0.70), (0.46, 0.77)], 0.026, 0.022), rope, bevel=0.01, gloss=0.5, shadow=0.35, outline=0.85, grad=0)
    # the long-handled spade driven into the earth
    p0, p1 = (0.665, 0.115), (0.575, 0.70)
    emb(cv, poly(axisq(p0, p1, 0.05, 0.74, -0.021, 0.021)), agrad('#e0b070', '#7a4e22', 50), bevel=0.008, gloss=0.4, outline=0.8, grad=0)
    grip = union(poly(axisq(p0, p1, 0.0, 0.045, -0.07, 0.07)), poly(axisq(p0, p1, 0.0, 0.08, -0.018, 0.018)))
    emb(cv, grip, '#6a4422', bevel=0.008, gloss=0.4, outline=0.8)
    blade = poly([apt(p0, p1, 0.72, -0.075), apt(p0, p1, 0.72, 0.075), apt(p0, p1, 0.97, 0.08), apt(p0, p1, 1.06, 0.0), apt(p0, p1, 0.97, -0.08)])
    emb(cv, blade, agrad('#dde3ea', '#4a525c', 50), bevel=0.016, gloss=0.7, outline=0.85, grad=0)
    det(cv, poly(axisq(p0, p1, 0.72, 0.75, -0.075, 0.075)), '#5a626c')
    # wet earth heaped over the buried tip of the blade
    heap = inter(spl([(0.46, 0.70), (0.52, 0.655), (0.58, 0.645), (0.65, 0.66), (0.70, 0.70), (0.70, 0.76), (0.46, 0.76)], 4), disc)
    emb(cv, heap, vgrad('#5a3e26', '#2a1a0e', 0.64, 0.76), bevel=0.014, gloss=0.5, shadow=0.25, outline=0.5, grad=0)


def sc_watermen(cv, disc):
    cv.over(rgrad(0.45, 0.40, 0.5, '#5ac0a8', '#1f6a62'), disc)
    n = noise(cv.rng, 10, 3)
    cv.img = np.clip(cv.img * (1 + (0.85 + 0.3 * n - 1) * disc)[..., None], 0, 1)
    rip = Z()
    for (x, y, w) in ((0.25, 0.25, 0.10), (0.72, 0.30, 0.09), (0.22, 0.62, 0.11), (0.76, 0.66, 0.10), (0.48, 0.78, 0.08), (0.62, 0.14, 0.07)):
        rip = union(rip, arc(x, y, w, w * 0.35, 200, 340, 0.008))
    cv.add('#d8fff4', inter(rip, disc) * 0.45)


def e_watermen(cv, disc):
    cx, cy, a = 0.5, 0.455, -22
    hullp = [(0, -0.32), (0.09, -0.21), (0.13, -0.03), (0.12, 0.17), (0.095, 0.30), (-0.095, 0.30), (-0.12, 0.17), (-0.13, -0.03), (-0.09, -0.21)]
    hull = poly(tp(smooth(hullp, 4), cx, cy, a))
    inner = poly(tp(smooth([(x * 0.80, y * 0.86 + 0.01) for (x, y) in hullp], 4), cx, cy, a))
    cv.mul(blur(shift(hull, 0.02, 0.03), 0.025), 0.45)
    emb(cv, hull, agrad('#c08048', '#6a3a18', 40), bevel=0.02, gloss=0.4, shadow=0, grad=0)
    det(cv, inner, vgrad('#e0a868', '#a86a34', 0.15, 0.78), bevel=0.016, depth=-0.8, gloss=0.2)
    for yy in (-0.02, 0.15):
        th = poly(tp([(-0.12, yy - 0.022), (0.12, yy - 0.022), (0.12, yy + 0.022), (-0.12, yy + 0.022)], cx, cy, a))
        det(cv, inter(th, hull), '#8a5228', bevel=0.006, gloss=0.3)
    # the coiled net in the bow
    nx_, ny_ = tp([(0, -0.17)], cx, cy, a)[0]
    net = ell(nx_, ny_, 0.055, 0.05)
    emb(cv, net, '#e8e4d8', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
    mesh = Z()
    for k in range(-3, 4):
        mesh = union(mesh, line([(nx_ + k * 0.018 - 0.06, ny_ - 0.06), (nx_ + k * 0.018 + 0.06, ny_ + 0.06)], 0.005),
                     line([(nx_ + k * 0.018 + 0.06, ny_ - 0.06), (nx_ + k * 0.018 - 0.06, ny_ + 0.06)], 0.005))
    cv.mul(inter(mesh, net), 0.35)
    det(cv, ring(nx_, ny_, 0.04, 0.036, 0.008), '#ffffff')
    # two crossed oars
    wood = agrad('#f4d8a8', '#a8784a', 50)
    for (q0, q1) in (((0.18, 0.74), (0.80, 0.20)), ((0.82, 0.74), (0.20, 0.20))):
        emb(cv, poly(axisq(q0, q1, 0.0, 0.80, -0.014, 0.014)), wood, bevel=0.006, gloss=0.4, shadow=0.45, outline=0.65, grad=0)
        bx, by = apt(q0, q1, 0.90)
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        emb(cv, leafp(bx, by, 0.20, 0.07, math.degrees(math.atan2(-dy, dx))), wood, bevel=0.014, gloss=0.4, shadow=0.45, outline=0.65, grad=0)


def sc_caravaneer(cv, disc):
    cv.over(vgrad('#0e1838', '#2a3a78', 0.06, 0.70), disc)
    for (x, y, r) in ((0.22, 0.24, 0.007), (0.36, 0.14, 0.006), (0.30, 0.38, 0.005), (0.64, 0.12, 0.006), (0.80, 0.30, 0.007), (0.16, 0.45, 0.005)):
        cv.flat(ell(x, y, r), '#ffffff', 0.85)
    cv.flat(sub(ell(0.80, 0.18, 0.045), ell(0.82, 0.165, 0.04)), '#fff2c0')
    dune = inter(union(ell(0.30, 0.86, 0.45, 0.14), ell(0.85, 0.90, 0.35, 0.16)), disc)
    cv.over(vgrad('#c88a3a', '#7a4a1a', 0.70, 0.88), dune)


def e_caravaneer(cv, disc):
    camel = spl([(0.115, 0.335), (0.17, 0.30), (0.235, 0.275), (0.255, 0.252), (0.268, 0.232), (0.282, 0.262), (0.292, 0.30),
                 (0.312, 0.38), (0.345, 0.465), (0.40, 0.50), (0.46, 0.462), (0.52, 0.34), (0.58, 0.258), (0.645, 0.235),
                 (0.71, 0.258), (0.77, 0.34), (0.82, 0.43), (0.88, 0.47), (0.94, 0.55), (0.96, 0.92), (0.45, 0.92), (0.40, 0.76),
                 (0.33, 0.645), (0.27, 0.525), (0.235, 0.435), (0.205, 0.395), (0.16, 0.39), (0.12, 0.375), (0.105, 0.355)], 4)
    camel = inter(camel, disc)
    emb(cv, camel, agrad('#f6d48e', '#a8742e', 50), bevel=0.03, gloss=0.45, grad=0)
    det(cv, ell(0.215, 0.305, 0.016, 0.012), '#2a1a0c', bevel=0.006, gloss=0.8)
    cv.mul(line([(0.11, 0.362), (0.165, 0.37)], 0.007), 0.5)
    cv.mul(inter(blur(line([(0.32, 0.40), (0.36, 0.48), (0.42, 0.52)], 0.02), 0.01), camel), 0.15)
    # the striped saddle bag hanging on its flank, below the hump
    bag = inter(spl([(0.53, 0.45), (0.64, 0.415), (0.76, 0.43), (0.815, 0.50), (0.815, 0.66), (0.77, 0.72), (0.57, 0.72), (0.525, 0.66)], 4), disc)
    emb(cv, bag, agrad('#e0463e', '#7a1414', 50), bevel=0.02, gloss=0.4, shadow=0.45, outline=0.7, grad=0)
    stripes = Z()
    for y in (0.485, 0.565, 0.645):
        stripes = union(stripes, line([(0.50, y + 0.012), (0.84, y - 0.012)], 0.026))
    det(cv, inter(stripes, bag), '#f2c64a', bevel=0.004, gloss=0.5)
    # the girth strap over the hump's shoulder
    emb(cv, inter(taper([(0.53, 0.46), (0.555, 0.38), (0.585, 0.30)], 0.03, 0.026), camel), agrad('#3a6ab8', '#1a2a5a', 50),
        bevel=0.008, gloss=0.4, shadow=0.25, outline=0.6, grad=0)


def e_triage(cv, disc):
    cx, cy, a = 0.5, 0.45, 24
    q = lambda pts: poly(tp(pts, cx, cy, a))
    for sy in (-0.135, 0.135):
        emb(cv, q([(-0.39, sy - 0.018), (0.39, sy - 0.018), (0.39, sy + 0.018), (-0.39, sy + 0.018)]), agrad('#e8dcc0', '#9a8a6a', 50),
            bevel=0.008, gloss=0.4, shadow=0.45, outline=0.65, grad=0)
        for sx in (-0.39, 0.39):
            x, y = tp([(sx, sy)], cx, cy, a)[0]
            emb(cv, ell(x, y, 0.02), '#6a5a40', bevel=0.008, shadow=0.3)
    canvas = q([(-0.26, -0.13), (0.26, -0.13), (0.26, 0.13), (-0.26, 0.13)])
    emb(cv, canvas, vgrad('#ffffff', '#c8ccc0', 0.25, 0.65), bevel=0.02, gloss=0.3, shadow=0.35, outline=0.6, grad=0)
    for sx in (-0.25, 0.25):
        det(cv, q([(sx - 0.012, -0.14), (sx + 0.012, -0.14), (sx + 0.012, 0.14), (sx - 0.012, 0.14)]), '#8a7a5a')
    cross = union(q([(-0.032, -0.10), (0.032, -0.10), (0.032, 0.10), (-0.032, 0.10)]), q([(-0.10, -0.032), (0.10, -0.032), (0.10, 0.032), (-0.10, 0.032)]))
    det(cv, cross, '#d42a22', bevel=0.008, gloss=0.4)


def e_strolling(cv, disc):
    cx, cy, R = 0.43, 0.48, 0.275
    sp = Z()
    for k in range(8):
        a = math.radians(k * 45 + 10)
        sp = union(sp, line([(cx + 0.05 * math.cos(a), cy + 0.05 * math.sin(a)), (cx + (R - 0.03) * math.cos(a), cy + (R - 0.03) * math.sin(a))], 0.026))
    emb(cv, inter(sp, disc), agrad('#ff6a50', '#9a1a12', 50), bevel=0.01, gloss=0.5, shadow=0.45, outline=0.65, grad=0)
    emb(cv, inter(ring(cx, cy, R - 0.035, R - 0.035, 0.04), disc), agrad('#ff5a40', '#8a1410', 50), bevel=0.016, gloss=0.5, grad=0)
    emb(cv, inter(ring(cx, cy, R - 0.004, R - 0.004, 0.026), disc), agrad('#ffe48a', '#a8741c', 50), bevel=0.012, gloss=0.7, shadow=0.2, grad=0)
    emb(cv, ell(cx, cy, 0.06), agrad('#ffe48a', '#a8741c', 50), bevel=0.025, gloss=0.6, grad=0)
    det(cv, ell(cx, cy, 0.024), '#4a2c1a', bevel=0.01, depth=-1)
    # the comic mask hung on the rim
    hx, hy = cx + R * math.cos(math.radians(-38)), cy + R * math.sin(math.radians(-38))
    mx, my = 0.665, 0.50
    cv.flat(line([(hx, hy), (mx - 0.02, my - 0.15)], 0.009), '#2a1a10')
    cv.flat(line([(hx, hy), (mx + 0.05, my - 0.13)], 0.009), '#2a1a10')
    mask = spl([(mx, my - 0.165), (mx + 0.11, my - 0.14), (mx + 0.135, my - 0.04), (mx + 0.115, my + 0.06), (mx + 0.06, my + 0.14),
                (mx, my + 0.165), (mx - 0.06, my + 0.14), (mx - 0.115, my + 0.06), (mx - 0.135, my - 0.04), (mx - 0.11, my - 0.14)])
    holes = Z()
    for ex in (mx - 0.05, mx + 0.05):
        holes = union(holes, sub(ell(ex, my - 0.03, 0.04, 0.028), ell(ex, my - 0.012, 0.046, 0.024)))
    mouth = sub(ell(mx, my + 0.065, 0.075, 0.055), ell(mx, my + 0.042, 0.09, 0.045))
    emb(cv, sub(mask, union(holes, mouth)), agrad('#fffaf0', '#c8bca0', 55), bevel=0.03, gloss=0.6, shadow=0.55, outline=0.75, grad=0)
    cv.over('#e84a3a', blur(union(ell(mx - 0.075, my + 0.04, 0.022, 0.016), ell(mx + 0.075, my + 0.04, 0.022, 0.016)), 0.008) * 0.7)
    cv.over('#c8302a', inter(sub(ell(mx, my + 0.07, 0.085, 0.064), ell(mx, my + 0.042, 0.095, 0.047)), sub(ell(mx, my + 0.067, 0.088, 0.066), mouth)) * 0.9)


def sc_fieldcraft(cv, disc):
    cv.over(rgrad(0.45, 0.42, 0.45, '#8a6440', '#4a3018'), disc)
    n = noise(cv.rng, 14, 3)
    cv.img = np.clip(cv.img * (1 + (0.8 + 0.4 * n - 1) * disc)[..., None], 0, 1)
    sheen = inter(disc, np.clip((noise(cv.rng, 8, 2) - 0.6) * 4, 0, 1))
    cv.add('#c8b090', sheen * 0.15)


def e_fieldcraft(cv, disc):
    mud = '#2e1c0c'

    def press(m, strength=1.0):
        cv.mul(blur(m, 0.006), 0.55 * strength)
        cv.add('#e8dcc0', blur(sub(shift(m, 0.012, 0.016), m), 0.006) * 0.45 * strength)
        cv.mul(blur(sub(m, shift(m, 0.012, 0.016)), 0.006), 0.5 * strength)
    px, py = 0.56, 0.47
    heel = spl([(px - 0.10, py + 0.08), (px - 0.06, py + 0.02), (px, py - 0.005), (px + 0.06, py + 0.02), (px + 0.10, py + 0.08),
                (px + 0.08, py + 0.15), (px, py + 0.17), (px - 0.08, py + 0.15)], 5)
    toes = union(ell(px - 0.135, py - 0.055, 0.045, 0.06), ell(px - 0.045, py - 0.14, 0.045, 0.062),
                 ell(px + 0.055, py - 0.14, 0.045, 0.062), ell(px + 0.14, py - 0.05, 0.045, 0.06))
    claws = union(ell(px - 0.16, py - 0.135, 0.014, 0.02), ell(px - 0.055, py - 0.225, 0.014, 0.02),
                  ell(px + 0.065, py - 0.225, 0.014, 0.02), ell(px + 0.17, py - 0.13, 0.014, 0.02))
    press(union(heel, toes))
    press(claws, 0.7)
    # a broken grass stem beside it
    green = agrad('#b8e070', '#4a7a2a', 60)
    emb(cv, taper([(0.235, 0.80), (0.24, 0.62), (0.25, 0.43)], 0.026, 0.016), green, bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    emb(cv, taper([(0.25, 0.43), (0.18, 0.47), (0.13, 0.56)], 0.016, 0.006), green, bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    emb(cv, taper([(0.215, 0.80), (0.16, 0.66), (0.155, 0.58)], 0.022, 0.004), green, bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    emb(cv, taper([(0.26, 0.80), (0.31, 0.70), (0.34, 0.64)], 0.02, 0.004), green, bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    emb(cv, union(ell(0.40, 0.76, 0.022, 0.016), ell(0.75, 0.70, 0.018, 0.013)), '#efe6d2', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)


def e_constabulary(cv, disc):
    brass = agrad('#ffe28a', '#9c6a18', 50)
    # the hand lantern, tilted
    lx, ly, a = 0.39, 0.47, 14
    q = lambda pts: poly(tp(pts, lx, ly, a))
    cv.glow(ell(lx, ly, 0.13), '#ffb050', 0.10, 0.6)
    handle = poly(tp(smooth([(-0.07, -0.25), (0.0, -0.33), (0.07, -0.25), (0.05, -0.245), (0.0, -0.30), (-0.05, -0.245)], 3), lx, ly, a))
    emb(cv, handle, '#4a4c54', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.75)
    body = poly(tp(smooth([(-0.11, -0.13), (0.11, -0.13), (0.12, 0.0), (0.11, 0.17), (-0.11, 0.17), (-0.12, 0.0)], 3), lx, ly, a))
    emb(cv, body, agrad('#8a8e98', '#1e2026', 20), bevel=0.04, gloss=0.7, grad=0)
    hood = q([(-0.125, -0.12), (-0.06, -0.215), (0.06, -0.215), (0.125, -0.12)])
    emb(cv, hood, agrad('#7a7e88', '#24262c', 30), bevel=0.014, gloss=0.6, shadow=0.3, outline=0.75)
    emb(cv, q([(-0.04, -0.205), (0.04, -0.205), (0.04, -0.245), (-0.04, -0.245)]), '#3a3c44', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.75)
    emb(cv, q([(-0.06, -0.24), (0.06, -0.24), (0.05, -0.265), (-0.05, -0.265)]), brass, bevel=0.006, gloss=0.6, shadow=0.2, outline=0.75)
    for yy in (-0.12, 0.165):
        det(cv, q([(-0.125, yy - 0.02), (0.125, yy - 0.02), (0.125, yy + 0.02), (-0.125, yy + 0.02)]), brass, bevel=0.008, gloss=0.6, outline=0.5)
    lc = tp([(0.0, 0.02)], lx, ly, a)[0]
    emb(cv, ell(lc[0], lc[1], 0.092), brass, bevel=0.016, gloss=0.7, shadow=0.25, outline=0.7)
    det(cv, ell(lc[0], lc[1], 0.068), rgrad(lc[0] - 0.02, lc[1] - 0.025, 0.09, '#ffe8b0', '#a85a18'), bevel=0.04, gloss=1.0)
    cv.add('#ffffff', ell(lc[0] - 0.025, lc[1] - 0.025, 0.018, 0.012) * 0.7)
    # the whistle on its short chain, crossed over it
    p0, p1 = (0.53, 0.70), (0.83, 0.37)
    chain = Z()
    for k in range(4):
        x, y = apt(p0, p1, -0.03 - 0.085 * k)
        chain = union(chain, ring(x, y, 0.022, 0.016, 0.01))
    emb(cv, chain, brass, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.7)
    ringm = sub(ell(*apt(p0, p1, 0.03), rx=0.045), ell(*apt(p0, p1, 0.03), rx=0.022))
    barrel = poly(axisq(p0, p1, 0.08, 0.80, -0.045, 0.045))
    ballc = ell(*apt(p0, p1, 0.36, 0.035), rx=0.075)
    mouthp = poly([apt(p0, p1, 0.78, -0.04), apt(p0, p1, 1.0, -0.024), apt(p0, p1, 1.0, 0.024), apt(p0, p1, 0.78, 0.04)])
    emb(cv, union(ringm, barrel, ballc, mouthp), brass, bevel=0.022, gloss=0.8, outline=0.8, grad=0)
    det(cv, poly(axisq(p0, p1, 0.60, 0.70, -0.04, 0.0)), '#3a2408', depth=-1)


def sc_wayfinding(cv, disc):
    cv.over(rgrad(0.5, 0.45, 0.45, '#2a3442', '#121820'), disc)


def e_wayfinding(cv, disc):
    rng = np.random.default_rng(77)
    pts = []
    for k in range(28):
        t = 2 * math.pi * k / 28
        r = 0.34 + 0.025 * (rng.random() - 0.5) * 2
        pts.append((0.5 + r * math.cos(t) * 1.04, 0.455 + r * math.sin(t) * 0.98))
    chart = poly(pts)
    emb(cv, chart, rgrad(0.45, 0.40, 0.42, '#fbf0d4', '#d4b884'), bevel=0.014, gloss=0.2, shadow=0.5, outline=0.6, grad=0)
    cv.mul(inter(chart, 1 - np.clip((blur(chart, 0.03) - 0.55) * 3, 0, 1)), 0.25)     # aged, darker edges
    coast = line(smooth([(0.20, 0.30), (0.30, 0.25), (0.36, 0.30), (0.33, 0.38), (0.24, 0.42), (0.20, 0.50)], 6, closed=False), 0.01)
    coast2 = line(smooth([(0.62, 0.78), (0.70, 0.70), (0.80, 0.68), (0.83, 0.60)], 6, closed=False), 0.01)
    cv.over('#3a2a1a', inter(union(coast, coast2), chart) * 0.6)
    route = smooth([(0.22, 0.66), (0.35, 0.70), (0.52, 0.66), (0.66, 0.52), (0.74, 0.36), (0.80, 0.26)], 8, closed=False)
    dots = Z()
    acc = 0.0
    last = route[0]
    for p in route[1:]:
        acc += math.hypot(p[0] - last[0], p[1] - last[1])
        last = p
        if acc >= 0.045:
            dots = union(dots, ell(p[0], p[1], 0.017))
            acc = 0.0
    det(cv, inter(dots, chart), '#d02a20', bevel=0.006, gloss=0.4, outline=0.3)
    # the compass rose
    rx, ry = 0.47, 0.44
    ink, cream = '#1a1a20', '#fff8e6'
    emb(cv, ring(rx, ry, 0.105, 0.105, 0.02), ink, bevel=0.004, shadow=0.2, outline=0.3)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        tip = (rx + 0.15 * math.cos(a), ry + 0.15 * math.sin(a))
        l1 = (rx + 0.042 * math.cos(a + 1.57), ry + 0.042 * math.sin(a + 1.57))
        l2 = (rx + 0.042 * math.cos(a - 1.57), ry + 0.042 * math.sin(a - 1.57))
        cv.mul(blur(shift(poly([tip, l1, (rx, ry), l2]), 0.01, 0.015), 0.012), 0.35)
        det(cv, poly([tip, l1, (rx, ry)]), '#8a7a62', bevel=0.004, outline=0.7)
        det(cv, poly([tip, (rx, ry), l2]), '#4a3e30', bevel=0.004, outline=0.7)
    for k in range(4):
        a = math.radians(90 * k - 90)
        tip = (rx + 0.255 * math.cos(a), ry + 0.255 * math.sin(a))
        l1 = (rx + 0.065 * math.cos(a + 1.57), ry + 0.065 * math.sin(a + 1.57))
        l2 = (rx + 0.065 * math.cos(a - 1.57), ry + 0.065 * math.sin(a - 1.57))
        cv.mul(blur(shift(poly([tip, l1, (rx, ry), l2]), 0.012, 0.018), 0.014), 0.45)
        det(cv, poly([tip, l1, (rx, ry)]), cream, bevel=0.004, outline=0.8)
        det(cv, poly([tip, (rx, ry), l2]), '#d02a20' if k == 0 else ink, bevel=0.004, outline=0.8)
    emb(cv, ell(rx, ry, 0.03), GOLD, bevel=0.012, gloss=0.7, shadow=0.3, outline=0.75)


# ================================================================ the lines and the scene registry
UCOMBAT = [
    ('hz_ucombat_space_hull', e_hull, BLUE, None),
    ('hz_ucombat_space_escort', e_escort, BLUE, None),
    ('hz_ucombat_space_capital', e_capital, BLUE, GOLD),
    ('hz_ucombat_space_carrier', e_carrier, BLUE, None),
    ('hz_ucombat_space_civil', e_civil, BLUE, None),
    ('hz_ucombat_space_infantry', e_infantry, '#9c4a34', None),
]
NS_LINES = [('gunnery', e_gunnery), ('evasion', e_evasion), ('point_defense', e_point_defense),
            ('boarding', e_boarding), ('long_patrol', e_long_patrol), ('damage_control', e_damage_control)]
TRADITIONS = [
    ('arena', e_arena, '#8e1c22', None), ('brush', e_brush, '#d2ae6c', None), ('stage', e_stage, '#4a1220', sc_stage),
    ('tale', e_tale, '#1f5030', None), ('inn', e_inn, '#6e4224', None), ('lens', e_lens, '#18265a', None),
    ('flask', e_flask, '#3a3d44', None), ('mine', e_mine, '#5e3c22', None), ('wheel', e_wheel, '#5a6428', sc_wheel),
    ('wing', e_wing, '#4a8ad0', None), ('seal', e_seal, '#cdb27a', None), ('shadow', e_shadow, '#3c3c44', None),
    ('wall', e_wall, '#76787e', sc_wall), ('bell', e_bell, '#1f3c82', None), ('altar', e_altar, '#4e2468', None),
    ('beast', e_beast, '#b88e58', None), ('grove', e_grove, '#245c2c', None), ('cloud', e_cloud, '#2f7c6c', None),
    ('home', e_home, '#c46a2a', sc_home), ('mind', e_mind, '#4e2c82', None),
]
VETERANS = [('swarm', e_swarm), ('voyage', e_voyage), ('garden', e_garden), ('concord', e_concord), ('chronicle', e_chronicle)]
NV_LINES = [
    ('itinerancy', e_itinerancy, '#8a6a32', sc_itinerancy), ('groundwork', e_groundwork, '#3e2a1a', sc_groundwork),
    ('watermen', e_watermen, '#1f6a5e', sc_watermen), ('caravaneer', e_caravaneer, '#1a2550', sc_caravaneer),
    ('triage', e_triage, '#5c6c30', None), ('strolling_players', e_strolling, '#4a2c1a', None),
    ('fieldcraft', e_fieldcraft, '#5a3e24', sc_fieldcraft), ('constabulary', e_constabulary, '#1c2a56', None),
    ('wayfinding', e_wayfinding, '#26303c', sc_wayfinding),
]


def _scene(seed, col, painter, cy=0.46, r=0.395, rim=None, scene=None, marks=None, n=0):
    def f():
        cv = Canvas(seed)
        disc = field(cv, col, cy=cy, r=r, rim=rim, scene=scene)
        painter(cv, disc)
        if marks == 'chev':
            chevrons(cv, n, GOLD)
        elif marks == 'chev_silver':
            chevrons(cv, n, SILVER)
        elif marks == 'pips':
            pips(cv, n, cy)
        elif marks == 'ribbon':
            ribbon(cv)
        return fin(cv, 'jade')
    return f


ICONS = {}
for i, (k, fn, col, rim) in enumerate(UCOMBAT):
    ICONS[k] = _scene(8100 + i, col, fn, cy=0.50, r=0.41, rim=rim)
for i, (k, fn) in enumerate(NS_LINES):
    for n in range(1, 6):
        ICONS['hz_promo_space_%s%d' % (k, n)] = _scene(8120 + i, BLUE, fn, marks='chev', n=n)
for i, (k, fn, col, sc) in enumerate(TRADITIONS):
    ICONS['hz_promo_tradition_%s' % k] = _scene(8140 + i, col, fn, rim='#e8c050', scene=sc, marks='ribbon')
for i, (k, fn) in enumerate(VETERANS):
    for n in range(1, 4):
        ICONS['hz_promo_veteran_%s%d' % (k, n)] = _scene(8170 + i, VETBLUE, fn, rim='#c8d2de', marks='chev_silver', n=n)
for i, (k, fn, col, sc) in enumerate(NV_LINES):
    for n in range(1, 5):
        ICONS['hz_promo_%s%d' % (k, n)] = _scene(8180 + i, col, fn, scene=sc, marks='pips', n=n)

# one picture per emblem (rank 1 / the single scene) - for quick review renders
BASE = [k for k in ICONS if not k[-1].isdigit() or k[-1] == '1']


if __name__ == '__main__':
    from sheet import run
    args = sys.argv[1:]
    if args == ['base']:
        sys.argv = sys.argv[:1] + BASE
    elif args == ['ranks']:
        sys.argv = sys.argv[:1] + [k for k in ICONS if k[-1].isdigit() and k[-1] != '1']
    run('icons_r8_promo', 'r8_promo_raw_' + MODE, procs=2)
