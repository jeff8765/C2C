"""Horizons round 7 "Tapestry", batch TN - the Tally (number and computation): painter TN.

Seven technology emblems (fin(cv, 'azure')), nine buildings (bronze before the Industrial era, steel after), four
World Wonders (icon + splash, gold) and one National Wonder (icon + splash, silver).

No digits or letters anywhere: pages, tables and dials carry strokes, ticks, pips and rings that SUGGEST figures.

Render:   python icons_r7_tn.py [ids]                    -> out/r7_tn_icon_sheet.png, out/r7_tn_icon_big.png
          PAINT_MODE=splash python icons_r7_tn.py [ids]  -> out/r7_tn_splash_N.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sparkles
from icons_r4_qa import body, hd, glasses, arm_draw, rp, arcpts, ellp, spoly, sline, cr, edge_m

ICON = (MODE == 'icon')
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== helpers
def mw(a, b):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return a if ICON else b


def shp(cv, m, col, bv=0.01, gloss=0.25, sh=0.3, ol=0.5, ow=None, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow if ow is not None else mw(0.008, 0.004))


def bil(P, u, v):
    """Point (u, v) in 0..1 on the quad P = [top-left, top-right, bottom-right, bottom-left]."""
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = P
    tx, ty = ax + (bx - ax) * u, ay + (by - ay) * u
    qx, qy = dx + (cx_ - dx) * u, dy + (cy_ - dy) * u
    return (tx + (qx - tx) * v, ty + (qy - ty) * v)


def qsub(P, u0, v0, u1, v1):
    return [bil(P, u0, v0), bil(P, u1, v0), bil(P, u1, v1), bil(P, u0, v1)]


def qpoly(P, u0=0.0, v0=0.0, u1=1.0, v1=1.0, soft=0.6):
    return poly(qsub(P, u0, v0, u1, v1), soft)


def qdisc_pts(P, u, v, ru, rv=None, n=24):
    rv = ru if rv is None else rv
    return [bil(P, u + ru * math.cos(t), v + rv * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def rquad(cx, cy, w, h, ang):
    """Corners of a w x h rectangle centred at (cx, cy), turned ang degrees CLOCKWISE on screen."""
    return [rp((cx + sx * w / 2, cy + sy * h / 2), (cx, cy), ang) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def scrawl(P, rows, rng, u0=0.08, u1=0.92, v0=0.1, v1=0.9, ragged=0.3, wig=0.01, seg=(0.05, 0.16), gap=(0.03, 0.06),
           right=False):
    """Polylines that suggest lines of writing on the quad P (no letters)."""
    out = []
    for i in range(rows):
        v = v0 + (v1 - v0) * (i + 0.5) / rows
        a, b = (u0 + rng.random() * ragged, u1) if right else (u0, u1 - rng.random() * ragged)
        u = a
        while u < b - 0.02:
            L = seg[0] + rng.random() * (seg[1] - seg[0])
            ue = min(b, u + L)
            ph = rng.random() * 6
            out.append([bil(P, uu, v + wig * math.sin(uu * 70 + ph)) for uu in np.linspace(u, ue, 7)])
            u = ue + gap[0] + rng.random() * (gap[1] - gap[0])
    return out


def scrib(P, ua, ub, v, h, rng, k=None):
    """One cursive scribble from u = ua to ub around v (height h): reads as handwritten figures, has no real glyphs."""
    k = k or max(3, int((ub - ua) / max(h, 1e-3) * 1.6))
    pts = []
    for i in range(k + 1):
        t = i / float(k)
        dv = (0.5 - (i % 2)) * h * (0.55 + 0.45 * rng.random())
        pts.append((ua + (ub - ua) * t + (rng.random() - 0.5) * (ub - ua) / k * 0.4, v + dv))
    return [bil(P, u, vv) for (u, vv) in cr(pts, 4)]


def figmarks(P, cols, rows, rng, u0=0.1, u1=0.9, v0=0.1, v1=0.9, fill=0.75, gw=0.5, gh=0.55, maxn=4, ring_bias=0.0):
    """Columns of 'figures' on the quad P: one right-aligned scribble per cell, of 1..maxn figure widths."""
    out = []
    cw, ch = (u1 - u0) / cols, (v1 - v0) / rows
    for r in range(rows):
        for c in range(cols):
            if rng.random() > fill:
                continue
            n = 1 + int(rng.integers(0, maxn))
            ub = u0 + (c + 1) * cw - cw * 0.08
            ua = ub - cw * 0.84 * n / maxn
            out.append(scrib(P, ua, ub, v0 + (r + 0.5) * ch, ch * gh * 0.7, rng, k=2 * n + 1))
    return out


def woodgrain(cv, m, col, rng, scale=(3, 40), amt=0.18, ang=0.0):
    """Fill mask m with a wood colour streaked along x (rotate the grain with ang)."""
    n = noise(rng, scale[1], 3)
    n2 = ndi.gaussian_filter(n, (0.5, 18 * U / 384.0))
    g = full3(col) * (1 - amt + 2 * amt * n2[..., None])
    cv.over(np.clip(g, 0, 1), m)


def brass(c0='#f8dc80', c1='#9a6a1a', ang=60):
    return agrad(c0, c1, ang)


def die(cv, cx, cy, s, ang, nt, nl, nr, k=0.55, hgt=0.62, sh=0.45):
    """An ivory die on the table: top face pips nt, left face nl, right face nr."""
    a = math.radians(ang)
    e1 = (math.cos(a) * s / 2, math.sin(a) * s / 2 * k)
    e2 = (-math.sin(a) * s / 2, math.cos(a) * s / 2 * k)
    cs = [(cx - e1[0] - e2[0], cy - e1[1] - e2[1]), (cx + e1[0] - e2[0], cy + e1[1] - e2[1]),
          (cx + e1[0] + e2[0], cy + e1[1] + e2[1]), (cx - e1[0] + e2[0], cy - e1[1] + e2[1])]
    i = max(range(4), key=lambda j: cs[j][1])
    F = cs[i]
    nb = [cs[(i - 1) % 4], cs[(i + 1) % 4]]
    L, R_ = sorted(nb, key=lambda p: p[0])
    Hh = s * hgt
    dn = lambda p: (p[0], p[1] + Hh)
    top = [cs[0], cs[1], cs[2], cs[3]]
    left = [L, F, dn(F), dn(L)]
    right = [F, R_, dn(R_), dn(F)]
    allm = union(poly(top), poly(left), poly(right))
    cv.shape(allm, '#f4efe2', bevel=s * 0.12, gloss=0.35, shadow=sh, outline=0.6, ow=mw(0.009, 0.004), sh_off=(0.02, 0.02), sh_blur=0.025)
    cv.over('#f8f5ec', poly(top, 1.2) * 0.8)
    cv.over('#d6cdb8', poly(left, 1.2) * 0.75)
    cv.over('#aea48e', poly(right, 1.2) * 0.8)
    cv.add('#ffffff', np.clip(edge_m(allm, 3), 0, 1) * 0.15)
    pip = {1: [(.5, .5)], 2: [(.26, .26), (.74, .74)], 3: [(.26, .26), (.5, .5), (.74, .74)],
           4: [(.26, .26), (.74, .26), (.26, .74), (.74, .74)], 5: [(.26, .26), (.74, .26), (.5, .5), (.26, .74), (.74, .74)],
           6: [(.26, .24), (.74, .24), (.26, .5), (.74, .5), (.26, .76), (.74, .76)]}
    ps = []
    for (P, n) in ((top, nt), (left, nl), (right, nr)):
        for (u, v) in pip[n]:
            ps.append(qdisc_pts(P, u, v, 0.105))
    cv.over('#16120e', polys(ps, 0.8))
    return allm


def key_mask(cx, cy, s, ang):
    """A bit key, bow at the left, turned ang degrees counter-clockwise."""
    bow = sub(ell(cx - s * 0.36, cy, s * 0.15), ell(cx - s * 0.36, cy, s * 0.07))
    shaft = rect(cx - s * 0.23, cy - s * 0.032, cx + s * 0.44, cy + s * 0.032)
    bits = rects([(cx + s * 0.25, cy, cx + s * 0.31, cy + s * 0.15), (cx + s * 0.35, cy, cx + s * 0.42, cy + s * 0.11)])
    collar = rect(cx - s * 0.24, cy - s * 0.06, cx - s * 0.19, cy + s * 0.06)
    return rot(union(bow, shaft, bits, collar), ang, cx, cy)


def quill(cv, nib, tip, w=0.08, col='#f6f3ea', barb='#8a8678'):
    (x0, y0), (x1, y1) = nib, tip
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    le, ri = [], []
    for t in np.linspace(0.2, 1.0, 16):
        f = math.sin(math.pi * min(1.0, (t - 0.2) / 0.8) * 0.5 + 0.0) ** 0.6 * (1.15 - 0.5 * t)
        if t > 0.92:
            f *= (1.0 - t) / 0.08 + 0.15
        px, py = x0 + dx * t, y0 + dy * t
        le.append((px + nx * w * f, py + ny * w * f))
        ri.append((px - nx * w * 0.55 * f, py - ny * w * 0.55 * f))
    vane = poly([(x0 + dx * 0.2, y0 + dy * 0.2)] + le + ri[::-1])
    cv.shape(vane, col, bevel=w * 0.25, gloss=0.25, shadow=0.35, outline=0.5, ow=mw(0.008, 0.004))
    bl = []
    for t in np.linspace(0.3, 0.95, 9):
        px, py = x0 + dx * t, y0 + dy * t
        bl.append([(px, py), (px + nx * w * 0.9 + ux * w * 0.6, py + ny * w * 0.9 + uy * w * 0.6)])
    cv.over(barb, vane * lines(bl, mw(0.005, 0.002)) * 0.35)
    shaft = line([(x0 + dx * 0.05, y0 + dy * 0.05), (x1, y1)], w * 0.14)
    cv.shape(shaft, '#ece6d4', bevel=0.003, gloss=0.4, shadow=0, outline=0.4, ow=mw(0.005, 0.003))
    cv.shape(line([(x0, y0), (x0 + dx * 0.07, y0 + dy * 0.07)], w * 0.16), '#2a2420', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.4,
             ow=mw(0.005, 0.003))


def hourglass(cv, cx, y0, y1, w, frame='#7a4a22', glass='#d6ecf6', sand='#e6b440', fill_top=0.45, pile=0.35):
    h = y1 - y0
    pt = 0.07 * h
    ym = (y0 + y1) / 2
    ya, yb = y0 + pt, y1 - pt
    half = (yb - ya) / 2
    prof = []
    for y in np.linspace(ya, yb, 40):
        r = w * 0.40 * (abs(y - ym) / half) ** 0.55 + w * 0.045
        if abs(y - ym) > half * 0.86:
            r *= 0.94
        prof.append((y, r))
    bulb = poly([(cx - r, y) for (y, r) in prof] + [(cx + r, y) for (y, r) in prof[::-1]])
    cv.over('#000000', blur(shift(bulb, 0.015, 0.012), 0.012) * 0.3)
    cv.over(glass, bulb * 0.28)
    topsand = bulb * band(ym - half * fill_top, ym) * (YN < ym)
    cv.over(sand, topsand * 0.95)
    ph = half * pile
    pm = bulb * (YN > yb - ph * np.clip(1 - np.abs(XN - cx) / (w * 0.42), 0, 1) ** 0.8)
    cv.shape(pm, sand, bevel=0.0, gloss=0.0, shadow=0, outline=0)
    cv.over(sand, rect(cx - mw(0.004, 0.0018), ym, cx + mw(0.004, 0.0018), yb - ph * 0.6) * 0.95)
    cv.mul(pm * vmask(yb - ph, yb), 0.2)
    cv.add('#ffffff', bulb * rect(cx - w * 0.3, ya + 0.02, cx - w * 0.18, yb - 0.02, soft=3.0) * (np.abs(YN - ym) > half * 0.25) * 0.5)
    cv.over('#2a3a44', edge_m(bulb, 4) * 0.55)
    posts = rects([(cx - w * 0.5, ya - 0.005, cx - w * 0.42, yb + 0.005), (cx + w * 0.42, ya - 0.005, cx + w * 0.5, yb + 0.005)])
    shp(cv, posts, frame, bv=0.006, gloss=0.35, sh=0.3)
    for (a, b) in ((y0, ya), (yb, y1)):
        shp(cv, rrect(cx - w * 0.58, a, cx + w * 0.58, b, 0.01), frame, bv=0.012, gloss=0.4, sh=0.35)


def spectacles(cv, cx, cy, s, ang, col='#2a221c'):
    lens = union(ell(cx - s * 0.5, cy, s * 0.34, s * 0.3), ell(cx + s * 0.5, cy, s * 0.34, s * 0.3))
    fr = union(ring(cx - s * 0.5, cy, s * 0.34, s * 0.3, s * 0.07), ring(cx + s * 0.5, cy, s * 0.34, s * 0.3, s * 0.07),
               arc(cx, cy - s * 0.02, s * 0.17, s * 0.12, 200, 340, s * 0.06),
               lines([[(cx - s * 0.84, cy - s * 0.04), (cx - s * 0.98, cy + s * 0.08), (cx - s * 0.2, cy + s * 0.28)],
                      [(cx + s * 0.84, cy - s * 0.04), (cx + s * 0.98, cy + s * 0.1), (cx + s * 0.25, cy + s * 0.3)]], s * 0.05))
    lens, fr = rot(lens, ang, cx, cy), rot(fr, ang, cx, cy)
    cv.mul(blur(shift(lens, 0.012, 0.016), 0.01) * 0.0 + blur(shift(fr, 0.01, 0.014), 0.008), 0.35)
    cv.add('#cfe6ff', lens * 0.12)
    cv.add('#ffffff', lens * rot(union(ell(cx - s * 0.62, cy - s * 0.1, s * 0.1, s * 0.06), ell(cx + s * 0.38, cy - s * 0.1, s * 0.1, s * 0.06)), ang, cx, cy) * 0.7)
    shp(cv, fr, col, bv=0.004, gloss=0.6, sh=0.0, ol=0.3)


def chain(cv, p0, p1, n, s, col='#c8ced6'):
    (x0, y0), (x1, y1) = p0, p1
    ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
    ms = []
    for i in range(n):
        t = i / float(n - 1)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        ms.append(rot(ring(x, y, s * 0.62, s * (0.32 if i % 2 == 0 else 0.1), s * 0.17), ang, x, y))
    m = union(*ms)
    shp(cv, m, col, bv=0.004, gloss=0.6, sh=0.3, ol=0.55)


def slide_rule(cv, cx, cy, L, wd, ang, shift_=0.0, body='#ecc86a', slide='#f6dc90', cursor_u=0.05, tick='#1a1408'):
    """Slide rule in its own frame (u along, v across), turned ang degrees counter-clockwise."""
    sw = wd * 0.32
    hs = wd * 0.5
    stocks = union(rect(cx - L, cy - hs, cx + L, cy - sw / 2 - 0.004), rect(cx - L, cy + sw / 2 + 0.004, cx + L, cy + hs))
    sl = rect(cx - L + shift_, cy - sw / 2, cx + L + shift_, cy + sw / 2)
    R_ = lambda m: rot(m, ang, cx, cy)
    cv.shape(R_(union(stocks, rect(cx - L, cy - sw / 2, cx + L, cy + sw / 2))), body, bevel=mw(0.016, 0.006), gloss=0.35, shadow=0.4,
             outline=0.55, ow=mw(0.008, 0.004))
    cv.mul(R_(rect(cx - L, cy - sw / 2 - 0.006, cx + L, cy + sw / 2 + 0.006)), 0.35)
    cv.shape(R_(sl), slide, bevel=mw(0.008, 0.004), gloss=0.35, shadow=0.25, outline=0.5, ow=mw(0.006, 0.003))
    tk = []
    for (y_edge, sgn, off, lo, hi) in ((cy - sw / 2 - 0.004, -1, 0.0, cx - L, cx + L), (cy - sw / 2, 1, shift_, cx - L + shift_, cx + L + shift_),
                                       (cy + sw / 2, -1, shift_, cx - L + shift_, cx + L + shift_), (cy + sw / 2 + 0.004, 1, 0.0, cx - L, cx + L)):
        span = 2 * L * 0.92
        a0 = cx - L * 0.92 + off
        for i in range(1, 11):
            for sub_ in range(0, 5 if ICON else 10):
                val = i + sub_ / (5.0 if ICON else 10.0)
                if val > 10:
                    break
                x = a0 + span * math.log10(val)
                if not (lo < x < hi):
                    continue
                ln_ = (wd * 0.13 if sub_ == 0 else wd * 0.06)
                tk.append([(x, y_edge), (x, y_edge + sgn * ln_)])
    cv.over(tick, R_(lines(tk, mw(0.006, 0.0018))) * 0.85)
    cu = rect(cx + cursor_u * L * 2 - wd * 0.2, cy - hs - wd * 0.08, cx + cursor_u * L * 2 + wd * 0.2, cy + hs + wd * 0.08)
    cv.over('#e6f6ff', R_(cu) * 0.32)
    cv.over('#20303a', R_(edge_m(cu, 4)) * 0.6)
    cv.over('#c02020', R_(rect(cx + cursor_u * L * 2 - mw(0.003, 0.0012), cy - hs - wd * 0.06, cx + cursor_u * L * 2 + mw(0.003, 0.0012), cy + hs + wd * 0.06)) * 0.9)
    cv.add('#ffffff', R_(rect(cx + cursor_u * L * 2 - wd * 0.16, cy - hs - wd * 0.04, cx + cursor_u * L * 2 - wd * 0.1, cy + hs, soft=2.0)) * 0.3)


def gear_wheel(cx, cy, r, teeth=18, windows=5, hub=0.3):
    g = K.gear(cx, cy, r, teeth, 0.0)
    for i in range(windows):
        a0 = 360.0 * i / windows + 8
        g = sub(g, sub(pie(cx, cy, r * 0.6, a0, a0 + 360.0 / windows - 16), ell(cx, cy, r * hub)))
    return g


def bead_poly(x, y, rx, ry):
    return [(x - rx, y), (x - rx * 0.5, y - ry), (x + rx * 0.5, y - ry), (x + rx, y), (x + rx * 0.5, y + ry), (x - rx * 0.5, y + ry)]


# ============================================================== TECHNOLOGY EMBLEMS (azure)
@reg
def hz_tech_abacus():
    cv = Canvas(70101)
    K.parchment(cv, '#e4d0a0')
    x0, x1, y0, y1 = 0.12, 0.88, 0.14, 0.86
    t = 0.06
    xi0, xi1, yi0, yi1 = x0 + t, x1 - t, y0 + t, y1 - t
    wood = '#7e2e1a'
    fr = sub(rrect(x0, y0, x1, y1, 0.035), rect(xi0, yi0, xi1, yi1))
    cv.mul(blur(shift(rrect(x0, y0, x1, y1, 0.035), 0.02, 0.03), 0.025), 0.45)
    cv.over('#3c2014', rect(xi0, yi0, xi1, yi1) * 0.92)
    cv.mul(rect(xi0, yi0, xi1, yi0 + 0.05, soft=6) * 0.0 + vmask(yi0 + 0.06, yi0) * rect(xi0, yi0, xi1, yi1), 0.4)
    n = 5
    pitch = (xi1 - xi0) / n
    xs = [xi0 + pitch * (i + 0.5) for i in range(n)]
    bt, bb = yi0 + 0.18, yi0 + 0.215
    cv.shape(rects([(x - 0.007, yi0 - 0.01, x + 0.007, yi1 + 0.01) for x in xs]), '#c8a868', bevel=0.005, gloss=0.4, shadow=0.25, outline=0.4, ow=0.006)
    rx, ry, gp = pitch * 0.42, 0.03, 0.004
    up = [1, 0, 2, 0, 1]
    lo = [3, 5, 0, 2, 4]
    ps = []
    for i, x in enumerate(xs):
        for k in range(2):
            if k < up[i]:
                y = bt - ry - gp - k * (2 * ry + gp)
            else:
                y = yi0 + ry + gp + (k - up[i]) * (2 * ry + gp)
            ps.append(bead_poly(x, y, rx, ry))
        for k in range(5):
            if k < lo[i]:
                y = bb + ry + gp + k * (2 * ry + gp)
            else:
                y = yi1 - ry - gp - (k - lo[i]) * (2 * ry + gp)
            ps.append(bead_poly(x, y, rx, ry))
    bm = polys(ps, 1.0)
    cv.shape(bm, rgrad(0.4, 0.35, 0.8, '#fbf6e8', '#d2c4a2'), bevel=0.018, gloss=0.55, shadow=0.4, outline=0.6, ow=0.007, grad=0.1)
    cv.shape(rect(xi0 - 0.01, bt, xi1 + 0.01, bb), wood, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.55)
    cv.shape(ells([(x, (bt + bb) / 2, 0.009, 0.009) for x in xs]), '#f0c860', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    cv.shape(fr, agrad(lighten(wood, 0.12), darken(wood, 0.3), 60), bevel=0.028, gloss=0.35, shadow=0.0, outline=0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_positional_notation():
    cv = Canvas(70102)
    K.parchment(cv, '#e8d6a8')
    slab = rrect(0.13, 0.13, 0.87, 0.87, 0.06)
    tex = noise(cv.rng, 16, 4)
    col = vgrad('#e8b874', '#b07a40', 0.13, 0.87) * (0.86 + 0.26 * tex[..., None])
    cv.shape(slab, np.clip(col, 0, 1), bevel=0.04, gloss=0.12, shadow=0.45, outline=0.55)
    st = lines([[(x, 0.13 + k * 0.105 + 0.012 * math.sin(x * 11 + k * 2)) for x in np.linspace(0.13, 0.87, 24)] for k in range(1, 7)], 0.005)
    cv.mul(st * slab, 0.1)
    # the carved zero, its groove painted deep red
    rm = ring(0.5, 0.5, 0.2, 0.2, 0.09)
    cv.shape(rm, '#a82c1c', bevel=0.03, depth=-1.4, gloss=0.05, shadow=0, outline=0.4)
    cv.add('#ffd8b0', np.clip(shift(rm, 0.006, 0.008) - rm, 0, 1) * 0.5)
    # carved inscription strokes above and below
    segs = []
    rng = cv.rng
    for yy in (0.215, 0.785):
        x = 0.22
        while x < 0.76:
            L = 0.03 + 0.05 * rng.random()
            segs.append([(x, yy + (rng.random() - 0.5) * 0.01), (min(0.78, x + L), yy + (rng.random() - 0.5) * 0.01)])
            x += L + 0.035
    cm = lines(segs, 0.022)
    cv.shape(cm, '#8a5428', bevel=0.008, depth=-1.2, gloss=0.0, shadow=0, outline=0.25)
    return fin(cv, 'azure')


@reg
def hz_tech_logarithms():
    cv = Canvas(70103)
    K.parchment(cv, '#e6d4a6')
    ax = lines([[(0.15, 0.13), (0.15, 0.85), (0.88, 0.85)]], 0.009)
    cv.over('#6a4a2a', ax * 0.6)
    grid = lines([[(0.15, y), (0.88, y)] for y in (0.31, 0.49, 0.67)] + [[(x, 0.13), (x, 0.85)] for x in (0.33, 0.51, 0.69)], 0.004)
    cv.over('#8a6a44', grid * 0.25)
    k = 16.0
    pts = [(x, 0.85 - 0.66 * math.log(1 + k * (x - 0.15) / 0.73) / math.log(1 + k)) for x in np.linspace(0.155, 0.88, 70)]
    cm = line(pts, 0.032)
    cv.glow(cm, '#5a9aff', 0.02, 0.35)
    cv.shape(cm, '#2a66d8', bevel=0.012, gloss=0.55, shadow=0.3, outline=0.55)
    slide_rule(cv, 0.52, 0.66, 0.31, 0.17, 22, shift_=0.1, cursor_u=-0.12)
    return fin(cv, 'azure')


@reg
def hz_tech_probability():
    cv = Canvas(70104)
    cv.fill(rgrad(0.5, 0.4, 0.85, '#3e9058', '#0e3a1e'))
    n = noise(cv.rng, 70, 2)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    pts = [(x, 0.62 - 0.44 * math.exp(-((x - 0.5) / 0.13) ** 2 / 2)) for x in np.linspace(0.09, 0.91, 80)]
    under = poly(pts + [(0.91, 0.66), (0.09, 0.66)])
    cv.over('#f0c850', under * 0.16)
    cm = line(pts, 0.03)
    cv.glow(cm, '#ffd860', 0.025, 0.5)
    cv.shape(cm, '#f4c844', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    die(cv, 0.33, 0.585, 0.29, 22, 5, 3, 1)
    die(cv, 0.68, 0.635, 0.26, 58, 2, 6, 4)
    return fin(cv, 'azure')


@reg
def hz_tech_mechanical_computation():
    cv = Canvas(70105)
    K.interior(cv, '#151a22', '#4a5466', cx=0.45, cy=0.4)
    # punched card (corner cut), holes in rows
    cx, cy, ang = 0.4, 0.37, 9
    cw, ch = 0.66, 0.38
    card = poly([(cx - cw / 2 + 0.06, cy - ch / 2), (cx + cw / 2, cy - ch / 2), (cx + cw / 2, cy + ch / 2), (cx - cw / 2, cy + ch / 2),
                 (cx - cw / 2, cy - ch / 2 + 0.06)])
    card = rot(card, ang, cx, cy)
    cv.shape(card, vgrad('#f4e4b8', '#d8c08a', 0.15, 0.6), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.55)
    rng = cv.rng
    hs = []
    for r in range(6):
        for c in range(11):
            if rng.random() < 0.42:
                x = cx - cw / 2 + 0.07 + c * (cw - 0.12) / 10.0
                y = cy - ch / 2 + 0.06 + r * (ch - 0.11) / 5.0
                hs.append((x - 0.012, y - 0.02, x + 0.012, y + 0.02))
    holes = rot(rects(hs), ang, cx, cy)
    cv.over('#1c2028', holes * card * 0.95)
    cv.over('#b89a68', rot(lines([[(cx - cw / 2 + 0.04, cy - ch / 2 + 0.03 + r * (ch - 0.11) / 5.0 + 0.03), (cx + cw / 2 - 0.03, cy - ch / 2 + 0.03 + r * (ch - 0.11) / 5.0 + 0.03)] for r in range(6)], 0.003), ang, cx, cy) * card * 0.4)
    # brass gear over it
    gx, gy, gr = 0.63, 0.64, 0.27
    g = gear_wheel(gx, gy, gr, 18, 5, 0.32)
    cv.shape(g, brass('#fbe08a', '#9a6818', 55), bevel=0.02, gloss=0.6, shadow=0.5, outline=0.6, depth=1.2)
    tk = [[(gx + gr * 0.66 * math.cos(math.radians(a)), gy + gr * 0.66 * math.sin(math.radians(a))),
           (gx + gr * 0.76 * math.cos(math.radians(a)), gy + gr * 0.76 * math.sin(math.radians(a)))] for a in range(0, 360, 12)]
    cv.over('#5a3a08', lines(tk, 0.007) * g * 0.7)
    cv.shape(ell(gx, gy, gr * 0.17), brass('#ffe8a0', '#a87418', 55), bevel=0.012, gloss=0.7, shadow=0.3, outline=0.55)
    cv.shape(ell(gx, gy, gr * 0.06), '#2a2010', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    return fin(cv, 'azure')


@reg
def hz_tech_information_theory():
    cv = Canvas(70106)
    cv.fill(rgrad(0.5, 0.48, 0.8, '#1e3670', '#060b1e'))
    # the channel: a narrow slit
    sl = rects([(0.465, 0.1, 0.535, 0.415), (0.465, 0.585, 0.535, 0.9)])
    cv.shape(sl, vgrad('#4a5a80', '#22304e', 0.1, 0.9), bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    # analog wave on the left, narrowing into the slit
    pts = []
    for x in np.linspace(0.1, 0.5, 90):
        f = ((0.5 - x) / 0.4) ** 0.8
        y = 0.5 + 0.19 * f * (0.65 * math.sin(x * 46 + 0.4) + 0.35 * math.sin(x * 97 + 1.3))
        pts.append((x, y))
    wm = line(pts, 0.024)
    cv.glow(wm, '#3aa0ff', 0.03, 0.8)
    cv.over('#8fd0ff', wm)
    # clean square pulses on the right
    bits = [1, 0, 1, 1, 0, 1, 0]
    x0, x1 = 0.53, 0.9
    bw = (x1 - x0) / len(bits)
    hi, lo = 0.40, 0.53
    sq = [(x0, 0.5)]
    for i, b in enumerate(bits):
        y = hi if b else lo
        sq += [(x0 + i * bw, y), (x0 + (i + 1) * bw, y)]
    sm = line(sq, 0.022)
    cv.glow(sm, '#3aa0ff', 0.03, 0.8)
    cv.over('#d8f0ff', sm)
    # the bits themselves: filled and hollow white blocks
    fm, hm = [], []
    for i, b in enumerate(bits):
        x = x0 + (i + 0.5) * bw
        (fm if b else hm).append((x - 0.019, 0.69, x + 0.019, 0.75))
    if fm:
        cv.shape(rects(fm), '#f4faff', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.4)
    if hm:
        hmk = sub(rects(hm), rects([(a + 0.009, b + 0.009, c - 0.009, d - 0.009) for (a, b, c, d) in hm]))
        cv.shape(hmk, '#c8e0f8', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.35)
    return fin(cv, 'azure')


@reg
def hz_tech_public_key_cryptography():
    cv = Canvas(70107)
    cv.fill(rgrad(0.5, 0.42, 0.8, '#2c50b0', '#081238'))
    # open padlock: the shackle lifted out of the body on one side
    sk = union(line([(0.355, 0.5), (0.355, 0.27)], 0.06, round_caps=False), arc(0.5, 0.27, 0.145, 0.15, 180, 360, 0.06),
               line([(0.645, 0.27), (0.645, 0.36)], 0.06, round_caps=False))
    cv.shape(sk, agrad('#eef2f6', '#7a8696', 40), bevel=0.02, gloss=0.7, shadow=0.4, outline=0.6)
    bodym = rrect(0.25, 0.42, 0.75, 0.84, 0.06)
    cv.shape(bodym, agrad('#c8d2de', '#566272', 55), bevel=0.035, gloss=0.5, shadow=0.45, outline=0.6)
    cv.over('#8a96a6', edge_m(rrect(0.29, 0.46, 0.71, 0.8, 0.04), 3) * 0.4)
    kh = union(ell(0.5, 0.53, 0.032), poly([(0.48, 0.54), (0.52, 0.54), (0.535, 0.62), (0.465, 0.62)]))
    cv.shape(kh, '#141c2c', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.3)
    # two different keys crossing in front
    km = key_mask(0.5, 0.72, 0.56, 32)
    cv.shape(km, brass('#ffe48a', '#a8700e', 55), bevel=0.014, gloss=0.7, shadow=0.45, outline=0.6)
    ks = key_mask(0.5, 0.72, 0.52, 148)
    cv.shape(ks, agrad('#ffffff', '#8c98a8', 50), bevel=0.014, gloss=0.75, shadow=0.45, outline=0.6)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
@reg
def hz_counting_board():
    cv = Canvas(70201)
    K.interior(cv, '#2a1c14', '#6c4a30', cy=0.4)
    P = [(0.17, 0.25), (0.83, 0.25), (0.94, 0.78), (0.06, 0.78)]
    front = [(0.06, 0.78), (0.94, 0.78), (0.94, 0.85), (0.06, 0.85)]
    cv.mul(blur(shift(union(poly(P), poly(front)), 0.02, 0.03), 0.03), 0.5)
    shp(cv, poly(front), '#6a3e1e', bv=0.008, gloss=0.3, sh=0)
    top = poly(P)
    cv.shape(top, vgrad('#d8a060', '#a86a34', 0.25, 0.78), bevel=0.012, gloss=0.2, shadow=0, outline=0.55)
    woodgrain(cv, top, '#c08850', cv.rng, amt=0.1)
    # the ruled lines and the centre divider
    ls = [[bil(P, 0.05, v), bil(P, 0.95, v)] for v in (0.14, 0.32, 0.5, 0.68, 0.86)]
    ls.append([bil(P, 0.5, 0.05), bil(P, 0.5, 0.95)])
    cv.over('#3a200e', lines(ls, 0.009) * 0.85)
    xm = [[bil(P, 0.47, 0.47), bil(P, 0.53, 0.53)], [bil(P, 0.53, 0.47), bil(P, 0.47, 0.53)]]
    cv.over('#3a200e', lines(xm, 0.008) * 0.0)
    # counters: white and black pebbles on the lines
    W_ = [(0.14, 0.14), (0.22, 0.14), (0.3, 0.32), (0.18, 0.5), (0.27, 0.5), (0.36, 0.5), (0.2, 0.86), (0.62, 0.32), (0.7, 0.32),
          (0.78, 0.68), (0.66, 0.86), (0.86, 0.14)]
    B_ = [(0.41, 0.23), (0.6, 0.59), (0.82, 0.41), (0.32, 0.77), (0.72, 0.77)]
    for pts, col in ((W_, '#f6f1e6'), (B_, '#2a2420')):
        es = []
        for (u, v) in pts:
            x, y = bil(P, u, v)
            k = 0.82 + 0.3 * v
            es.append((x, y, 0.038 * k, 0.026 * k))
        cv.shape(ells(es), col, bevel=0.016, gloss=0.6, shadow=0.45, outline=0.6, sh_off=(0.01, 0.012))
    return fin(cv, 'bronze')


@reg
def hz_abacus_school():
    cv = Canvas(70202)
    cv.fill(rgrad(0.48, 0.42, 0.85, '#a04a32', '#36120a'))
    n = noise(cv.rng, 30, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    Lp = [(0.09, 0.27), (0.5, 0.22), (0.5, 0.86), (0.11, 0.82)]
    Rp = [(0.5, 0.22), (0.91, 0.27), (0.89, 0.82), (0.5, 0.86)]
    cover = poly([(0.06, 0.25), (0.5, 0.2), (0.94, 0.25), (0.92, 0.86), (0.5, 0.9), (0.08, 0.86)])
    cv.shape(cover, '#5a2414', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6)
    for P, sgn in ((Lp, -1), (Rp, 1)):
        pm = poly(P)
        cv.shape(pm, '#f4ead0', bevel=0.02, depth=0.7, gloss=0.1, shadow=0.15, outline=0.5)
        cv.mul(pm * hmask(0.5 + sgn * 0.09, 0.5) , 0.25)
    rng = cv.rng
    # left page: three columns of figures between red rules
    cv.over('#c0301e', lines([[bil(Lp, u, 0.06), bil(Lp, u, 0.94)] for u in (0.36, 0.64)] + [[bil(Lp, 0.06, 0.1), bil(Lp, 0.94, 0.1)]], 0.006) * 0.85)
    cv.over('#4a2a14', lines(figmarks(Lp, 3, 7, rng, u0=0.08, u1=0.92, v0=0.16, v1=0.92, fill=0.9, maxn=3), 0.0055) * 0.85)
    # right page: a long multiplication, right-aligned rows with a red rule under them
    rows = []
    for i, (n_, v) in enumerate(((5, 0.12), (3, 0.22), (6, 0.42), (6, 0.52), (5, 0.62), (8, 0.8))):
        cw = 0.085
        ub = 0.9 - (i - 2) * cw * (1 if 2 <= i <= 4 else 0)
        rows.append(scrib(Rp, ub - n_ * cw, ub, v + 0.03, 0.045, rng, k=2 * n_ + 1))
    cv.over('#3a2010', lines(rows, 0.006) * 0.85)
    cv.over('#c0301e', lines([[bil(Rp, 0.2, 0.33), bil(Rp, 0.92, 0.33)], [bil(Rp, 0.08, 0.74), bil(Rp, 0.92, 0.74)]], 0.008) * 0.9)
    quill(cv, bil(Rp, 0.45, 0.6), (0.9, 0.1), w=0.075)
    return fin(cv, 'bronze')


@reg
def hz_mathematical_instrument_maker():
    cv = Canvas(70203)
    cv.fill(vgrad('#5e3c22', '#24160c'))
    woodgrain(cv, band(-1, 2), '#5a3820', cv.rng, amt=0.14)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.24, 0.5, 0.76)], 0.006), 0.5)
    # the brass sector: two hinged arms opened about the joint
    px, py = 0.22, 0.17
    arms = Z()
    for a in (14, 56):
        arms = union(arms, rot(rrect(px - 0.048, py, px + 0.048, py + 0.74, 0.012), a, px, py))
    cv.shape(arms, brass('#fbe39a', '#9a6a1a', 50), bevel=0.016, gloss=0.6, shadow=0.5, outline=0.6)
    tk = []
    for a in (14, 56):
        for i in range(1, 17):
            y = py + 0.08 + i * 0.038
            tk.append([rp((px - 0.035, y), (px, py), -a), rp((px - 0.035 + (0.03 if i % 4 == 0 else 0.016), y), (px, py), -a)])
        tk.append([rp((px + 0.012, py + 0.1), (px, py), -a), rp((px + 0.012, py + 0.72), (px, py), -a)])
    cv.over('#4a3008', lines(tk, 0.006) * arms * 0.8)
    cv.shape(ell(px, py + 0.01, 0.055), brass('#ffeaa8', '#a8741a', 50), bevel=0.02, gloss=0.7, shadow=0.35, outline=0.6)
    cv.shape(ell(px, py + 0.01, 0.018), '#6a4a14', bevel=0.006, depth=-1, shadow=0, outline=0.3)
    slide_rule(cv, 0.54, 0.62, 0.36, 0.15, 32, shift_=-0.07, body='#e8c46a', slide='#f4d88a', cursor_u=0.18)
    return fin(cv, 'bronze')


@reg
def hz_computing_office():
    cv = Canvas(70204)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3c8450', '#143a20'))
    n = noise(cv.rng, 80, 2)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * n[..., None]), 0, 1)
    rng = cv.rng
    # open book of logarithm tables (top)
    B = rquad(0.4, 0.27, 0.62, 0.3, -5)
    shp(cv, poly(rquad(0.4, 0.27, 0.66, 0.34, -5)), '#24345a', bv=0.01, gloss=0.3, sh=0.45)
    Lb, Rb = qsub(B, 0.0, 0.0, 0.5, 1.0), qsub(B, 0.5, 0.0, 1.0, 1.0)
    for Q in (Lb, Rb):
        shp(cv, poly(Q), '#f6f2e6', bv=0.015, gloss=0.1, sh=0.0, depth=0.6)
        cv.over('#202a48', lines(figmarks(Q, 3, 8, rng, fill=1.0, maxn=4, gw=0.8, gh=0.5), 0.0045) * 0.8)
    cv.mul(poly(qsub(B, 0.47, 0.0, 0.53, 1.0), 3.0), 0.3)
    # sheets of figures
    S2 = rquad(0.33, 0.68, 0.38, 0.44, 9)
    shp(cv, poly(S2), '#ecebe4', bv=0.008, gloss=0.1, sh=0.4)
    cv.over('#2a3450', lines(scrawl(S2, 8, rng, wig=0.0, seg=(0.08, 0.2)), 0.0045) * 0.55)
    S1 = rquad(0.6, 0.65, 0.44, 0.5, -7)
    shp(cv, poly(S1), '#fbfaf6', bv=0.008, gloss=0.1, sh=0.45)
    cv.over('#a0a8b8', lines([[bil(S1, 0.05, v), bil(S1, 0.95, v)] for v in np.linspace(0.12, 0.92, 9)], 0.003) * 0.5)
    cv.over('#1a2240', lines(figmarks(S1, 4, 8, rng, u0=0.06, u1=0.94, v0=0.08, v1=0.92, fill=0.95, maxn=3), 0.0055) * 0.9)
    # inkwell (top right) and a pencil across a column
    cv.shape(rrect(0.73, 0.1, 0.89, 0.26, 0.03), agrad('#c8d8e0', '#5a6a78', 50), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
    cv.shape(ell(0.81, 0.18, 0.045), '#c8a040', bevel=0.012, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(ell(0.81, 0.18, 0.03), '#0c0e18', bevel=0.008, depth=-1, gloss=0.3, shadow=0, outline=0.3)
    p0, p1 = (0.36, 0.86), (0.82, 0.5)
    pen = line([p0, p1], 0.034, round_caps=False)
    cv.shape(pen, '#d8a050', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.55)
    cv.over('#b07830', line([(p0[0], p0[1] - 0.006), (p1[0], p1[1] - 0.006)], 0.008, round_caps=False) * pen * 0.6)
    dx, dy = p0[0] - p1[0], p0[1] - p1[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    tip = (p0[0] + ux * 0.07, p0[1] + uy * 0.07)
    cone = poly([(p0[0] - uy * 0.017, p0[1] + ux * 0.017), tip, (p0[0] + uy * 0.017, p0[1] - ux * 0.017)])
    cv.shape(cone, '#ecd0a0', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    cv.over('#2a2a2e', poly([(p0[0] + ux * 0.045 - uy * 0.006, p0[1] + uy * 0.045 + ux * 0.006), tip,
                             (p0[0] + ux * 0.045 + uy * 0.006, p0[1] + uy * 0.045 - ux * 0.006)]))
    return fin(cv, 'bronze')


@reg
def hz_lottery_office():
    cv = Canvas(70205)
    K.interior(cv, '#24160f', '#6e4430', cy=0.38)
    cv.over(vgrad('#3a2216', '#1a0e08', 0.82, 1.0), band(0.82, 1.1))
    fx, bx, cy, r = 0.32, 0.72, 0.43, 0.21
    # stand
    legs = lines([[(fx, cy), (fx - 0.13, 0.88)], [(fx, cy), (fx + 0.1, 0.88)], [(bx, cy), (bx - 0.08, 0.86)], [(bx, cy), (bx + 0.12, 0.86)]], 0.03)
    shp(cv, legs, '#5a3018', bv=0.008, gloss=0.3, sh=0.4)
    # the drum: an octagonal prism seen from the front-left
    octo = lambda x: [(x + r * 0.45 * math.cos(math.radians(22.5 + 45 * i)), cy + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    F, Bk = octo(fx), octo(bx)
    bodym = union(poly(Bk), poly([F[5], Bk[5], Bk[6], Bk[7], Bk[0], Bk[1], Bk[2], F[2], F[1], F[0], F[7], F[6]]))
    cv.shape(bodym, vgrad('#a04a2a', '#4a1c0c', cy - r, cy + r), bevel=0.02, gloss=0.4, shadow=0.5, outline=0.6)
    cv.over('#2a0c04', lines([[F[i], Bk[i]] for i in (6, 7, 0, 1)], 0.006) * bodym * 0.6)
    bands = rects([(x - 0.014, cy - r - 0.01, x + 0.014, cy + r + 0.01) for x in (fx + 0.13, bx - 0.06)]) * bodym
    cv.shape(bands, brass('#ffe08a', '#9a6a18', 60), bevel=0.006, gloss=0.6, shadow=0.0, outline=0.4)
    # the open door with the tickets tumbling out
    door = poly([(0.5, cy - r * 0.62), (0.6, cy - r * 0.62), (0.6, cy + r * 0.05), (0.5, cy + r * 0.05)])
    cv.shape(door, '#140804', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.4)
    flap = poly([(0.5, cy - r * 0.62), (0.6, cy - r * 0.62), (0.62, cy - r * 1.25), (0.52, cy - r * 1.22)])
    shp(cv, flap, '#b0603a', bv=0.008, gloss=0.4, sh=0.35)
    shp(cv, rect(0.495, cy - r * 0.66, 0.605, cy - r * 0.6), brass('#ffe08a', '#9a6a18', 60), bv=0.004, gloss=0.6, sh=0)
    tk = [(0.56, 0.47, 30), (0.6, 0.58, -20), (0.66, 0.7, 60), (0.58, 0.84, 10), (0.7, 0.86, -40), (0.8, 0.87, 15), (0.5, 0.88, 80)]
    tm = polys([rquad(x, y, 0.07, 0.03, a) for (x, y, a) in tk], 1.0)
    cv.shape(tm, '#f8f4ea', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(ells([(x, y, 0.011, 0.011) for (x, y, a) in tk]), '#c8281c', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    # front face with spokes, hub and crank
    fm = poly(F)
    cv.shape(fm, '#8a3a1e', bevel=0.016, gloss=0.4, shadow=0.0, outline=0.6)
    sp = lines([[(fx, cy), F[i]] for i in range(8)], 0.008)
    cv.shape(sp * fm, brass('#ffe08a', '#9a6a18', 60), bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    cv.over('#ffe08a', edge_m(fm, 5) * 0.6)
    arm = line([(fx, cy), (fx - 0.12, cy + 0.12)], 0.024)
    shp(cv, arm, brass('#ffe8a0', '#9a6a18', 60), bv=0.008, gloss=0.7, sh=0.4)
    shp(cv, ell(fx, cy, 0.035), brass('#ffe8a0', '#9a6a18', 60), bv=0.012, gloss=0.7, sh=0.2)
    shp(cv, rrect(fx - 0.17, cy + 0.1, fx - 0.09, cy + 0.15, 0.02), '#2a1a10', bv=0.01, gloss=0.6, sh=0.4)
    return fin(cv, 'bronze')


@reg
def hz_actuarys_office():
    cv = Canvas(70206)
    cv.fill(rgrad(0.45, 0.4, 0.85, '#6a4a34', '#1a100a'))
    woodgrain(cv, band(-1, 2), '#5a3c28', cv.rng, amt=0.12)
    rng = cv.rng
    Pp = rquad(0.38, 0.52, 0.56, 0.74, 4)
    shp(cv, poly(Pp), vgrad('#fbf3da', '#e6d6ae', 0.15, 0.9), bv=0.01, gloss=0.1, sh=0.5)
    # the life table: a heavy rule, four columns, ruled every few rows
    cv.over('#1a140e', lines([[bil(Pp, 0.06, 0.09), bil(Pp, 0.94, 0.09)]], 0.012) * 0.9)
    cv.over('#1a140e', lines([[bil(Pp, u, 0.12), bil(Pp, u, 0.95)] for u in (0.26, 0.5, 0.74)], 0.004) * 0.7)
    cv.over('#5a4a3a', lines([[bil(Pp, 0.06, v), bil(Pp, 0.94, v)] for v in (0.34, 0.56, 0.78)], 0.003) * 0.6)
    marks = []
    for c, (u0, u1) in enumerate(((0.07, 0.24), (0.28, 0.48), (0.52, 0.72), (0.76, 0.93))):
        for i in range(14):
            v = 0.14 + i * 0.058
            L = (u1 - u0) * (0.45 if c == 0 else 0.7 + 0.25 * rng.random())
            marks.append([bil(Pp, u1 - L, v), bil(Pp, u1, v)])
    cv.over('#20180f', lines(marks, 0.008) * 0.8)
    spectacles(cv, 0.3, 0.72, 0.15, 12)
    hourglass(cv, 0.76, 0.18, 0.86, 0.26)
    return fin(cv, 'bronze')


@reg
def hz_calculating_machine_works():
    cv = Canvas(70207)
    cv.fill(rgrad(0.5, 0.45, 0.85, '#56687c', '#141a22'))
    case = rrect(0.06, 0.26, 0.94, 0.77, 0.03)
    cv.shape(case, '#4a2814', bevel=0.02, gloss=0.4, shadow=0.55, outline=0.6)
    woodgrain(cv, case * 0.6, '#5a3018', cv.rng, amt=0.15)
    plate = rrect(0.1, 0.3, 0.9, 0.73, 0.015)
    cv.shape(plate, brass('#fbe39a', '#a87418', 40), bevel=0.012, gloss=0.6, shadow=0.2, outline=0.55)
    # setting slots with ivory knobs
    rng = cv.rng
    xs = [0.18 + i * 0.075 for i in range(7)]
    cv.shape(rects([(x - 0.011, 0.35, x + 0.011, 0.53) for x in xs]), '#1a1208', bevel=0.005, depth=-1, gloss=0, shadow=0, outline=0.3)
    kn = [(x, 0.37 + 0.14 * rng.random(), 0.021, 0.021) for x in xs]
    cv.shape(ells(kn), '#f6f0e0', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.55)
    # the black enamel carriage with its row of ivory dials
    car = rrect(0.1, 0.57, 0.9, 0.71, 0.012)
    cv.shape(car, '#1c1c22', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    ds = [(0.16 + i * 0.066, 0.64, 0.02, 0.02) for i in range(11)]
    cv.shape(ells(ds), '#efe6cc', bevel=0.007, gloss=0.5, shadow=0, outline=0.5)
    cv.over('#3a3020', ells([(x, y, 0.006, 0.006) for (x, y, a, b) in ds]) * 0.7)
    # the crank at the right end
    hx, hy = 0.8, 0.44
    shp(cv, line([(hx, hy), (0.86, 0.27)], 0.026), brass('#ffeaa8', '#9a6a18', 60), bv=0.008, gloss=0.7, sh=0.45)
    shp(cv, ell(hx, hy, 0.045), brass('#ffeaa8', '#9a6a18', 60), bv=0.016, gloss=0.7, sh=0.35)
    shp(cv, ell(0.87, 0.245, 0.036), '#1c1410', bv=0.014, gloss=0.6, sh=0.45)
    cv.shape(ells([(x, y, 0.009, 0.009) for (x, y) in ((0.13, 0.33), (0.87, 0.7), (0.13, 0.7))]), '#7a5a1a', bevel=0.003, depth=-1, shadow=0, outline=0.2)
    return fin(cv, 'steel')


@reg
def hz_signal_laboratory():
    cv = Canvas(70208)
    cv.fill(rgrad(0.5, 0.45, 0.85, '#3a4450', '#0c0f14'))
    case = rrect(0.09, 0.17, 0.91, 0.85, 0.05)
    cv.shape(case, vgrad('#646c76', '#30363e', 0.17, 0.85), bevel=0.03, gloss=0.4, shadow=0.55, outline=0.6)
    bez_ = rrect(0.14, 0.23, 0.67, 0.78, 0.05)
    cv.shape(bez_, '#16181c', bevel=0.016, depth=-1, gloss=0.2, shadow=0, outline=0.5)
    scr = rrect(0.17, 0.26, 0.64, 0.75, 0.06)
    cv.over(rgrad(0.4, 0.5, 0.35, '#0e4020', '#031208'), scr)
    gl = lines([[(x, 0.27), (x, 0.74)] for x in np.linspace(0.225, 0.585, 5)] + [[(0.18, y), (0.63, y)] for y in np.linspace(0.32, 0.69, 5)], 0.003)
    cv.add('#3aa050', gl * scr * 0.3)
    bits = [1, 0, 1, 1, 0, 0, 1]
    x0, x1 = 0.2, 0.61
    bw = (x1 - x0) / len(bits)
    hi, lo = 0.35, 0.47
    pts = [(x0, lo)]
    for i, b in enumerate(bits):
        y = hi if b else lo
        pts += [(x0 + i * bw, y), (x0 + (i + 1) * bw, y)]
    wm = line(pts, 0.016)
    cv.glow(wm * scr, '#5aff7a', 0.02, 0.9)
    cv.add('#c8ffd0', wm * scr)
    fm, hm = [], []
    for i, b in enumerate(bits):
        x = x0 + (i + 0.5) * bw
        (fm if b else hm).append((x - 0.016, 0.59, x + 0.016, 0.64))
    bm = union(rects(fm), sub(rects(hm), rects([(a + 0.007, b + 0.007, c - 0.007, d - 0.007) for (a, b, c, d) in hm])))
    cv.glow(bm, '#5aff7a', 0.012, 0.6)
    cv.add('#9affb0', bm * 0.9)
    cv.add('#ffffff', scr * ell(0.3, 0.33, 0.12, 0.05, soft=6) * 0.12)
    for y in (0.32, 0.47):
        shp(cv, ell(0.79, y, 0.05), '#22262c', bv=0.02, gloss=0.5, sh=0.4)
        cv.over('#d8dce0', line([(0.79, y), (0.81, y - 0.035)], 0.008) * 0.9)
    lm = ell(0.79, 0.66, 0.035)
    cv.glow(lm, '#ff3a2a', 0.04, 1.0)
    shp(cv, lm, '#ff4a3a', bv=0.014, gloss=0.8, sh=0.2)
    cv.shape(ells([(0.72, 0.79, 0.016, 0.016), (0.84, 0.79, 0.016, 0.016)]), '#c8ccd2', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_certificate_authority():
    cv = Canvas(70209)
    cv.fill(rgrad(0.5, 0.42, 0.85, '#2a4c96', '#08122e'))
    rng = cv.rng
    # the smaller certificate behind (upper right)
    S = rquad(0.7, 0.27, 0.34, 0.27, -8)
    shp(cv, poly(S), '#f6f8fc', bv=0.008, gloss=0.1, sh=0.45)
    cv.over('#1e3c8a', edge_m(poly(qsub(S, 0.05, 0.08, 0.95, 0.92)), 4) * 0.9)
    cv.over('#5a6a90', lines(scrawl(S, 3, rng, u0=0.14, u1=0.86, v0=0.2, v1=0.75, wig=0.0), 0.005) * 0.7)
    sx, sy = bil(S, 0.78, 0.72)
    shp(cv, ell(sx, sy, 0.045), '#c02a20', bv=0.014, gloss=0.5, sh=0.3)
    # the main certificate
    M = rquad(0.4, 0.58, 0.58, 0.6, 5)
    shp(cv, poly(M), vgrad('#ffffff', '#e2e8f2', 0.3, 0.9), bv=0.01, gloss=0.1, sh=0.5)
    cv.over('#1e3c8a', edge_m(poly(qsub(M, 0.04, 0.04, 0.96, 0.96)), 6) * 0.95)
    cv.over('#1e3c8a', edge_m(poly(qsub(M, 0.07, 0.065, 0.93, 0.935)), 3) * 0.6)
    cv.over('#1e3c8a', lines([[bil(M, 0.22, 0.17), bil(M, 0.78, 0.17)]], 0.016) * 0.9)
    cv.over('#5a6a90', lines(scrawl(M, 4, rng, u0=0.14, u1=0.86, v0=0.27, v1=0.62, wig=0.0), 0.006) * 0.75)
    # the chain from the big seal to the small one
    mx, my = bil(M, 0.76, 0.76)
    chain(cv, (mx + 0.03, my - 0.05), (sx - 0.01, sy + 0.04), 7, 0.05)
    # wax seal with ribbons and an embossed key
    rb = polys([[(mx - 0.05, my + 0.04), (mx - 0.02, my + 0.05), (mx - 0.06, my + 0.2), (mx - 0.08, my + 0.17), (mx - 0.1, my + 0.19)],
                [(mx + 0.02, my + 0.05), (mx + 0.05, my + 0.04), (mx + 0.1, my + 0.18), (mx + 0.08, my + 0.17), (mx + 0.06, my + 0.2)]])
    shp(cv, rb, '#b8241c', bv=0.008, gloss=0.4, sh=0.35)
    seal = star(mx, my, 0.115, 14, 0.86, soft=1.0)
    shp(cv, seal, rgrad(mx - 0.03, my - 0.03, 0.14, '#e8463a', '#8a140e'), bv=0.03, gloss=0.6, sh=0.5, depth=1.3)
    shp(cv, ring(mx, my, 0.075, 0.075, 0.008), '#a01810', bv=0.003, gloss=0.2, sh=0, ol=0.2, depth=-1)
    km = key_mask(mx, my, 0.15, 30)
    cv.shape(km, '#f05a4a', bevel=0.006, depth=1.2, gloss=0.5, shadow=0.0, outline=0.35)
    return fin(cv, 'steel')


# ============================================================== WONDERS
@reg
def hz_liber_abaci():
    cv = Canvas(70301)
    if ICON:
        _liber_icon(cv)
    else:
        _liber_splash(cv)
    return fin(cv, 'gold', 'gold')


def tome(cv, cx, top, w, h, rng, cover='#6a3418', page='#f4e8c8', ink='#2a1a10', red='#b8261a', thick=4, scale=1.0):
    """A thick medieval book lying open, seen from the front and a little above. Returns (left page quad, right page quad)."""
    x0, x1 = cx - w / 2, cx + w / 2
    sag_ = h * 0.08
    cv.shape(poly([(x0 - w * 0.03, top + h * 0.06), (cx, top + h * 0.02), (x1 + w * 0.03, top + h * 0.06), (x1 + w * 0.04, top + h * 1.08),
                   (cx, top + h * 1.14), (x0 - w * 0.04, top + h * 1.08)]), cover, bevel=mw(0.016, 0.008), gloss=0.35, shadow=0.55, outline=0.6)
    for k in range(thick, -1, -1):
        dy = k * h * 0.022
        for sgn in (-1, 1):
            xa, xb = (x0, cx) if sgn < 0 else (cx, x1)
            pts = ([(xa, top + h * 0.05 + dy)] + [(xa + (xb - xa) * t, top + h * 0.05 + dy - sag_ * math.sin(math.pi * t) * (1 if sgn < 0 else 1)) for t in np.linspace(0.05, 0.95, 9)] +
                   [(xb, top + h * 0.05 + dy), (xb, top + h * 1.0 + dy), (xa, top + h * 1.0 + dy)])
            m = poly(pts)
            col = page if k == 0 else darken(page, 0.08 + 0.05 * k)
            cv.shape(m, col, bevel=mw(0.016, 0.008) if k == 0 else 0.004, depth=0.6, gloss=0.1, shadow=0.0 if k else 0.15, outline=0.45 if k else 0.4,
                     ow=mw(0.006, 0.003))
    cv.mul(rect(cx - w * 0.06, top, cx + w * 0.06, top + h * 1.02) * (1 - np.clip(np.abs(XN - cx) / (w * 0.06), 0, 1)) * band(top + h * 0.0, top + h * 1.0), 0.35)
    L = [(x0 + w * 0.05, top + h * 0.1), (cx - w * 0.04, top + h * 0.1), (cx - w * 0.04, top + h * 0.95), (x0 + w * 0.05, top + h * 0.95)]
    R_ = [(cx + w * 0.04, top + h * 0.1), (x1 - w * 0.05, top + h * 0.1), (x1 - w * 0.05, top + h * 0.95), (cx + w * 0.04, top + h * 0.95)]
    return L, R_


def illuminated_initial(cv, P, u0, v0, u1, v1, red='#b8261a', gold='#f0c040'):
    m = qpoly(P, u0, v0, u1, v1)
    cv.shape(m, red, bevel=mw(0.008, 0.004), gloss=0.3, shadow=0.0, outline=0.5, ow=mw(0.006, 0.003))
    # a gold four-petalled flower in it (ornament, not a letter)
    cu, cvv = (u0 + u1) / 2, (v0 + v1) / 2
    du, dv = (u1 - u0) * 0.2, (v1 - v0) * 0.2
    pet = [qdisc_pts(P, cu + du * a, cvv + dv * b, du * 0.75, dv * 0.75, 16) for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    cv.shape(polys(pet, 0.8) * m, gold, bevel=mw(0.004, 0.002), gloss=0.6, shadow=0.0, outline=0.4, ow=mw(0.004, 0.002))
    cv.over(red, polys([qdisc_pts(P, cu, cvv, du * 0.38, dv * 0.38, 12)], 0.8) * 0.9)
    cv.over(gold, edge_m(m, 3) * 0.0 + edge_m(qpoly(P, u0 + (u1 - u0) * 0.07, v0 + (v1 - v0) * 0.07, u1 - (u1 - u0) * 0.07, v1 - (v1 - v0) * 0.07), 3) * 0.7)


def _liber_icon(cv):
    cv.fill(rgrad(0.55, 0.55, 0.85, '#7a4222', '#1c0c06'))
    K.rays(cv, 0.55, 0.55, '#ffd890', n=10, strength=0.18, length=0.8)
    rng = cv.rng
    L, R_ = tome(cv, 0.52, 0.38, 0.8, 0.44, rng)
    illuminated_initial(cv, L, 0.08, 0.1, 0.42, 0.4)
    cv.over('#2a1a10', lines(scrawl(L, 3, rng, u0=0.5, u1=0.92, v0=0.08, v1=0.42, wig=0.0, seg=(0.1, 0.3)) +
                              scrawl(L, 5, rng, u0=0.08, u1=0.92, v0=0.46, v1=0.94, wig=0.0, seg=(0.1, 0.3)), 0.007) * 0.8)
    cv.over('#2a1a10', lines(figmarks(R_, 2, 7, rng, u0=0.1, u1=0.9, v0=0.06, v1=0.94, fill=1.0, maxn=4, gw=0.9), 0.0075) * 0.85)
    cv.over('#b8261a', lines([[bil(R_, 0.5, 0.04), bil(R_, 0.5, 0.96)]], 0.005) * 0.7)


@reg
def hz_napiers_bones():
    cv = Canvas(70302)
    if ICON:
        _bones_icon(cv)
    else:
        _bones_splash(cv)
    return fin(cv, 'gold', 'gold')


def napier_rod(cv, P, rng, n=9, ivory='#f4ecd6', ink='#2a2018'):
    """One of Napier's rods on the quad P (u across, v along): squares split by diagonals, with dots for figures."""
    m = poly(P)
    cv.shape(m, vgrad(lighten(ivory, 0.1), darken(ivory, 0.12), min(p[1] for p in P), max(p[1] for p in P)), bevel=mw(0.012, 0.005),
             gloss=0.5, shadow=0.4, outline=0.6, ow=mw(0.007, 0.003))
    ls, ds = [], []
    for i in range(1, n):
        v = i / float(n)
        ls.append([bil(P, 0.0, v), bil(P, 1.0, v)])
    for i in range(1, n):
        v0, v1 = i / float(n), (i + 1) / float(n)
        ls.append([bil(P, 0.92, v0 + 0.01), bil(P, 0.08, v1 - 0.01)])
        for (u, v) in ((0.3, v0 + 0.3 / n), (0.7, v0 + 0.7 / n)):
            if rng.random() < 0.85:
                ds.append(qdisc_pts(P, u, v, 0.1, 0.18 / n, 10))
    cv.over(ink, lines(ls, mw(0.0055, 0.0018)) * m * 0.8)
    if ds:
        cv.over(ink, polys(ds, 0.8) * m * 0.75)
    cv.over(ink, polys([qdisc_pts(P, 0.5, 0.5 / n, 0.22, 0.25 / n, 12)], 0.8) * m * 0.85)
    return m


def _bones_icon(cv):
    cv.fill(rgrad(0.5, 0.45, 0.85, '#2a5a40', '#0a1e12'))
    n = noise(cv.rng, 70, 2)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * n[..., None]), 0, 1)
    rng = cv.rng
    # the box (lower right)
    cv.shape(rrect(0.55, 0.6, 0.93, 0.9, 0.02), '#6a3a1c', bevel=0.02, gloss=0.4, shadow=0.55, outline=0.6)
    cv.shape(rrect(0.59, 0.64, 0.89, 0.86, 0.01), '#2a1408', bevel=0.012, depth=-1, gloss=0.0, shadow=0, outline=0.4)
    for k in range(3):
        x = 0.62 + k * 0.09
        napier_rod(cv, [(x, 0.66), (x + 0.07, 0.66), (x + 0.07, 0.85), (x, 0.85)], rng, n=4)
    cv.mul(rect(0.59, 0.64, 0.89, 0.69, soft=3), 0.3)
    # the fanned rods
    px, py = 0.36, 1.12
    for a in (21, 9, -3, -15, -27):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        def T(u, v):
            # u across (-1..1 half width), v = distance from pivot
            return (px - sa * v + ca * u, py - ca * v - sa * u)
        hw = 0.042
        P = [T(-hw, 0.82), T(hw, 0.82), T(hw, 0.2), T(-hw, 0.2)]
        napier_rod(cv, P, rng, n=9)


@reg
def hz_pascaline():
    cv = Canvas(70303)
    if ICON:
        _pascaline_icon(cv)
    else:
        _pascaline_splash(cv)
    return fin(cv, 'gold', 'gold')


def pascaline(cv, P, depth, n=8, aspect=0.8):
    """Pascal's calculator: brass box whose top is the quad P, front face `depth` tall; windows behind, dials in front."""
    front = [P[3], P[2], (P[2][0], P[2][1] + depth), (P[3][0], P[3][1] + depth)]
    allm = union(poly(P), poly(front))
    cv.shape(allm, brass('#f2cc6a', '#7a5212', 70), bevel=mw(0.012, 0.006), gloss=0.4, shadow=0.55, outline=0.6, ow=mw(0.008, 0.004))
    cv.over(vgrad('#c89a3a', '#6a4810', P[3][1], P[3][1] + depth), poly(front) * 0.9)
    cv.over('#fff0b0', poly(qsub(P, 0.0, 0.0, 1.0, 0.04), 1.0) * 0.4)
    # raised window strip at the back with a row of windows
    strip = qpoly(P, 0.02, 0.06, 0.98, 0.3)
    cv.shape(strip, brass('#ffe08a', '#a07418', 70), bevel=mw(0.008, 0.004), gloss=0.5, shadow=0.25, outline=0.45, ow=mw(0.006, 0.003))
    ws = [qsub(P, (i + 0.32) / n, 0.11, (i + 0.68) / n, 0.25) for i in range(n)]
    cv.shape(polys(ws), '#f4ead0', bevel=mw(0.004, 0.002), depth=-1, gloss=0.1, shadow=0, outline=0.5, ow=mw(0.005, 0.0025))
    # the dials
    dm, sp, hubs = [], [], []
    Wd, Hd = P[1][0] - P[0][0], max(1e-3, P[3][1] - P[0][1])
    for i in range(n):
        u, v = (i + 0.5) / n, 0.64
        ru = 0.4 / n
        rv = min(0.3, ru * Wd / Hd * aspect)
        dm.append(qdisc_pts(P, u, v, ru, rv, 28))
        for k in range(10):
            t = 2 * math.pi * k / 10
            sp.append([bil(P, u + ru * 0.3 * math.cos(t), v + rv * 0.3 * math.sin(t)), bil(P, u + ru * 0.9 * math.cos(t), v + rv * 0.9 * math.sin(t))])
        hubs.append(qdisc_pts(P, u, v, ru * 0.25, rv * 0.25, 12))
    dmm = polys(dm)
    cv.shape(dmm, '#5a3c0c', bevel=mw(0.006, 0.003), depth=-1.0, gloss=0.1, shadow=0, outline=0.55, ow=mw(0.006, 0.003))
    cv.shape(lines(sp, mw(0.006, 0.0025)) * dmm, brass('#ffe8a0', '#b08020', 60), bevel=mw(0.003, 0.0015), gloss=0.6, shadow=0, outline=0.25,
             ow=mw(0.004, 0.002))
    cv.shape(polys(hubs), '#ffe8a0', bevel=mw(0.004, 0.002), gloss=0.7, shadow=0, outline=0.35, ow=mw(0.004, 0.002))
    stops = [[bil(P, (i + 0.5) / n + 0.3 / n, 0.84), bil(P, (i + 0.5) / n + 0.42 / n, 0.95)] for i in range(n)]
    cv.over('#3a2808', lines(stops, mw(0.007, 0.003)) * 0.85)
    return allm


def _pascaline_icon(cv):
    K.interior(cv, '#2a0a0a', '#8a2a22', cy=0.42)
    n = noise(cv.rng, 60, 2)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    P = [(0.1, 0.34), (0.9, 0.34), (0.95, 0.68), (0.05, 0.68)]
    pascaline(cv, P, 0.1)
    st = line([(0.16, 0.86), (0.76, 0.86)], 0.02)
    shp(cv, st, '#1e140c', bv=0.006, gloss=0.6, sh=0.45)
    shp(cv, line([(0.76, 0.86), (0.85, 0.86)], 0.012), '#f0c860', bv=0.004, gloss=0.7, sh=0.3)


@reg
def hz_difference_engine():
    cv = Canvas(70304)
    if ICON:
        _engine_icon(cv)
    else:
        _engine_splash(cv)
    return fin(cv, 'gold', 'gold')


def wheel_column(cv, x, y0, y1, n, rx, ry, thick, bronze=('#f6d48a', '#8a5a1a'), shaft='#5a6470', ticks=True):
    """A column of stacked figure wheels on a steel shaft (seen a little from above)."""
    shp(cv, rect(x - rx * 0.12, y0 - thick, x + rx * 0.12, y1 + thick), shaft, bv=mw(0.006, 0.002), gloss=0.5, sh=0.2)
    gap = (y1 - y0) / max(1, n - 1)
    t = (XN - (x - rx * 0.3)) / rx
    hl = np.exp(-t * t * 3.0)[..., None]
    metal = np.clip(C(bronze[1]) * (1 - hl) + C(bronze[0]) * hl, 0, 1)
    for i in range(n):
        y = y0 + i * gap
        side = union(rect(x - rx, y, x + rx, y + thick), ell(x, y + thick, rx, ry))
        top = ell(x, y, rx, ry)
        cv.shape(union(side, top), metal, bevel=mw(0.008, 0.003), gloss=0.5, shadow=0.35, outline=0.55,
                 ow=mw(0.006, 0.0025), grad=0)
        cv.over(lighten(bronze[0], 0.3), top * (0.55 if ICON else 0.3))
        cv.over(darken(bronze[1], 0.2), edge_m(top, 3) * 0.4)
        if ticks:
            tk = [[(x + rx * s_, y + thick * 0.2), (x + rx * s_, y + thick * 0.85 + ry * math.sqrt(max(0, 1 - s_ * s_)))] for s_ in np.linspace(-0.85, 0.85, 7)]
            cv.over('#3a2408', lines(tk, mw(0.004, 0.0015)) * side * (1 - top) * 0.6)


def _engine_icon(cv):
    cv.fill(vgrad('#dfe6ec', '#8a96a4'))
    cv.over(vgrad('#a8b2bc', '#6a7682', 0.82, 1.0), band(0.82, 1.1))
    x0, x1 = 0.25, 0.8
    shp(cv, rects([(x0, 0.2, x0 + 0.035, 0.84), (x1 - 0.035, 0.2, x1, 0.84)]), '#3a4450', bv=0.01, gloss=0.5, sh=0.45)
    lev = [[(x, 0.24), (x, 0.8)] for x in (0.445, 0.6)] + [[(0.445, 0.36), (0.6, 0.5)], [(0.445, 0.62), (0.6, 0.48)]]
    shp(cv, lines(lev, 0.012), '#4a5460', bv=0.004, gloss=0.5, sh=0.3)
    for x in (0.37, 0.525, 0.68):
        wheel_column(cv, x, 0.265, 0.735, 7, 0.064, 0.019, 0.024)
    shp(cv, rect(x0 - 0.03, 0.17, x1 + 0.03, 0.235), vgrad('#5a6674', '#2a323c', 0.17, 0.235), bv=0.012, gloss=0.5, sh=0.45)
    shp(cv, rect(x0 - 0.04, 0.8, x1 + 0.04, 0.87), vgrad('#5a6674', '#2a323c', 0.8, 0.87), bv=0.012, gloss=0.5, sh=0.45)
    # crank at the side
    hx, hy = x1 + 0.02, 0.52
    shp(cv, ell(hx, hy, 0.04), '#4a5460', bv=0.014, gloss=0.6, sh=0.3)
    shp(cv, line([(hx, hy), (0.88, 0.64)], 0.024), '#5a6470', bv=0.008, gloss=0.6, sh=0.35)
    shp(cv, rrect(0.86, 0.62, 0.9, 0.72, 0.015), '#2a1a10', bv=0.01, gloss=0.6, sh=0.35)


@reg
def hz_mathematical_laboratory():
    cv = Canvas(70305)
    if ICON:
        _lab_icon(cv)
    else:
        _lab_splash(cv)
    return fin(cv, 'silver', 'silver')


def valve_rack(cv, P, rows, cols, rng, steel='#8c96a0', glowc='#ff9a3a', lit=1.0):
    """A tall steel rack (front quad P) with shelves of glowing valves."""
    m = poly(P)
    cv.shape(m, vgrad(lighten(steel, 0.1), darken(steel, 0.3), min(p[1] for p in P), max(p[1] for p in P)), bevel=mw(0.012, 0.005),
             gloss=0.4, shadow=0.5, outline=0.6, ow=mw(0.008, 0.004))
    inner = qpoly(P, 0.08, 0.04, 0.92, 0.96)
    cv.over('#1a1e24', inner * 0.92)
    vs, sh = [], []
    for r in range(rows):
        v0 = 0.06 + 0.9 * r / rows
        v1 = v0 + 0.9 / rows
        sh.append(qsub(P, 0.08, v1 - 0.02, 0.92, v1))
        for c in range(cols):
            if rng.random() < 0.9:
                u = 0.14 + 0.72 * (c + 0.5) / cols
                hw_ = 0.28 / cols if ICON else 0.2 / cols
                vs.append(qsub(P, u - hw_, v0 + (v1 - v0) * (0.25 if ICON else 0.3 + 0.15 * rng.random()), u + hw_, v1 - 0.03))
    vm = polys(vs, 0.8)
    if ICON:
        cv.glow(vm, glowc, mw(0.015, 0.008), 0.8 * lit)
        cv.shape(vm, vgrad('#ffe0a0', '#c86a20', 0.0, 1.0), bevel=mw(0.004, 0.002), gloss=0.6, shadow=0, outline=0.3, ow=mw(0.004, 0.002))
        cv.add('#fff0c0', vm * 0.25 * lit)
    else:
        # dark glass envelopes with a glowing filament low inside each
        cv.shape(vm, '#4a443e', bevel=0.003, gloss=0.7, shadow=0.2, outline=0.45, ow=0.002)
        cores = []
        for q in vs:
            (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
            x, y = (ax + bx + cx_ + dx) / 4, ay + (dy - ay) * 0.62
            w_ = (bx - ax) * 0.22
            cores.append((x, y, w_, (dy - ay) * 0.22))
        cm = ells(cores, 0.8)
        cv.glow(cm, glowc, 0.012, 0.9 * lit)
        cv.add('#ffd890', cm * lit)
        cv.add('#ffffff', np.clip(vm - shift(vm, 0.004, 0.0), 0, 1) * 0.35)
    cv.shape(polys(sh), steel, bevel=mw(0.003, 0.0015), gloss=0.4, shadow=0.2, outline=0.4, ow=mw(0.004, 0.002))
    return m


def tape_reader(cv, x0, y0, x1, y1, rng, tape_to=None):
    shp(cv, rrect(x0, y0, x1, y1, 0.01), vgrad('#5a646e', '#2a3038', y0, y1), bv=mw(0.012, 0.005), gloss=0.4, sh=0.45)
    cv.over('#121418', rrect(x0 + (x1 - x0) * 0.1, y0 + (y1 - y0) * 0.15, x1 - (x1 - x0) * 0.1, y0 + (y1 - y0) * 0.45, 0.005) * 0.9)
    lamps = ells([(x0 + (x1 - x0) * (0.25 + 0.25 * k), y0 + (y1 - y0) * 0.72, (x1 - x0) * 0.04, (x1 - x0) * 0.04) for k in range(3)])
    cv.glow(lamps, '#ffcc60', mw(0.01, 0.005), 0.6)
    cv.add('#ffe8a0', lamps)


def tape(cv, pts, w, holes=True):
    m = sline(pts, w)
    cv.shape(m, '#fbfaf2', bevel=mw(0.006, 0.002), gloss=0.3, shadow=0.35, outline=0.45, ow=mw(0.005, 0.0025))
    if holes:
        P = cr(pts, 8)
        hs = []
        for i in range(2, len(P) - 2, 2):
            x, y = P[i]
            hs.append((x, y, w * 0.12, w * 0.12))
        cv.over('#4a4a50', ells(hs, 0.6) * m * 0.7)
    return m


def _lab_icon(cv):
    cv.fill(rgrad(0.4, 0.35, 0.9, '#3a4250', '#0a0c10'))
    rng = cv.rng
    cv.over(vgrad('#2a2e34', '#121418', 0.78, 1.0), band(0.78, 1.1))
    # racks along a wall that recedes to the left
    W_ = [(0.24, 0.3), (0.95, 0.08), (0.95, 0.8), (0.24, 0.62)]
    for (u0, u1) in ((0.0, 0.2), (0.24, 0.5), (0.55, 0.96)):
        P = qsub(W_, u0, 0.0, u1, 1.0)
        valve_rack(cv, P, 5, 4 if u1 - u0 > 0.3 else 3, rng)
    # paper tape reader in front with the tape spilling out
    tape(cv, [(0.36, 0.72), (0.2, 0.8), (0.14, 0.9), (0.32, 0.92), (0.5, 0.88)], 0.032)
    tape_reader(cv, 0.3, 0.66, 0.62, 0.86, rng)


# ============================================================== SPLASH HELPERS
def bod(cv, *a, **k):
    """body() with slimmer limbs for the splash figures."""
    k.setdefault('aw', 0.058)
    k.setdefault('lw', 0.08)
    return body(cv, *a, **k)


def arm2(cv, P, s, skin, cloth, sleeve=0.5, **k):
    k.setdefault('aw', 0.058)
    k.setdefault('hand_r', 0.85)
    return arm_draw(cv, P, s, skin, cloth, sleeve, **k)

def shoulders(neck, hip, s, d, sw=0.27, spread=0.3):
    """The (back, front) shoulder points body() uses for these neck / hip / scale / facing."""
    dx, dy = hip[0] - neck[0], hip[1] - neck[1]
    L = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    a = (neck[0] + ux * s * 0.04, neck[1] + uy * s * 0.04)
    d_ = d if d else 1
    k = sw * s * spread * d_
    return (a[0] + nx * k, a[1] + ny * k), (a[0] - nx * k, a[1] - ny * k)


def ashlar(cv, m, col, rng, row=0.07, blk=0.15, y0=0.0, joint='#1a1814', ja=0.4, var=0.12, jw=0.006):
    """Coursed stone blocks over mask m."""
    ri = np.floor((YN - y0) / row)
    off = (ri % 2) * blk * 0.5
    ci = np.floor((XN + off) / blk)
    h = np.sin(ri * 12.9898 + ci * 78.233) * 43758.5453
    h = h - np.floor(h)
    fy = (YN - y0) / row - ri
    fx = (XN + off) / blk - ci
    jm = ((np.minimum(fy, 1 - fy) < jw / row) | (np.minimum(fx, 1 - fx) < jw / blk)).astype(np.float32)
    jm = ndi.gaussian_filter(jm, 0.8)
    n = noise(rng, 30, 3)
    c = full3(col) * ((1 - var + 2 * var * h) * (0.88 + 0.24 * n))[..., None]
    cv.over(np.clip(c, 0, 1), m)
    cv.over(joint, m * jm * ja)
    cv.add('#ffffff', m * ndi.shift(jm, (1.2 * U / 384.0, 1.2 * U / 384.0), order=1) * (1 - jm) * 0.08)


def plaster(cv, m, top, bottom, rng, y0=0.0, y1=1.0, amt=0.12):
    n = noise(rng, 10, 4)
    c = vgrad(top, bottom, y0, y1) * (1 - amt + 2 * amt * n)[..., None]
    cv.over(np.clip(c, 0, 1), m)


def arch_win(x0, x1, top, bot, pointed=False):
    w = x1 - x0
    if not pointed:
        r = w / 2
        return union(rect(x0, top + r, x1, bot), ell((x0 + x1) / 2, top + r, r, r))
    spring = top + 0.866 * w
    cap = inter(inter(ell(x0, spring, w, w), ell(x1, spring, w, w)), band(-1, spring + 0.002))
    return union(rect(x0, spring, x1, bot), cap)


def table(cv, y_back, y_front, apron, col, rng, x0=None, x1=None, legs=()):
    x0 = XMIN - 0.05 if x0 is None else x0
    x1 = XMAX + 0.05 if x1 is None else x1
    for lx in legs:
        shp(cv, rect(lx - 0.022, y_front, lx + 0.022, 1.05), darken(col, 0.25), bv=0.008, gloss=0.3, sh=0.3)
    top = rect(x0, y_back, x1, y_front)
    cv.shape(top, vgrad(darken(col, 0.15), lighten(col, 0.08), y_back, y_front), bevel=0.004, gloss=0.2, shadow=0.35, outline=0.5, ow=0.004)
    woodgrain(cv, top, col, rng, amt=0.12)
    cv.mul(top * vmask(y_back + 0.03, y_back), 0.25)
    fr = rect(x0, y_front, x1, y_front + apron)
    cv.shape(fr, vgrad(darken(col, 0.2), darken(col, 0.45), y_front, y_front + apron), bevel=0.006, gloss=0.3, shadow=0.0, outline=0.5, ow=0.004)
    cv.add('#ffffff', rect(x0, y_front - 0.002, x1, y_front + 0.003) * 0.25)


def book_stack(cv, x, base, w, n, rng, cols=('#7a2a1e', '#2a4a3a', '#5a3a1e', '#3a2a4a', '#8a6a2a')):
    y = base
    for i in range(n):
        h = 0.022 + 0.012 * rng.random()
        dx = (rng.random() - 0.5) * 0.02
        c = cols[int(rng.integers(0, len(cols)))]
        shp(cv, rrect(x - w / 2 + dx, y - h, x + w / 2 + dx, y, 0.004), c, bv=0.005, gloss=0.3, sh=0.3, ow=0.003)
        cv.over('#f2e6c8', rect(x - w / 2 + dx + 0.004, y - h + 0.005, x + w / 2 + dx - 0.012, y - 0.004) * 0.85)
        cv.mul(lines([[(x - w / 2 + dx + 0.004, y - h + 0.005 + k * 0.004), (x + w / 2 + dx - 0.012, y - h + 0.005 + k * 0.004)] for k in range(int(h / 0.004))], 0.001), 0.15)
        y -= h


def spines(cv, x0, x1, base, rng, hmin=0.07, hmax=0.11, cols=('#7a2a1e', '#2a4a3a', '#5a3a1e', '#3a2a4a', '#8a6a2a', '#6a5a3a')):
    x = x0
    ms = []
    while x < x1:
        w = 0.016 + 0.014 * rng.random()
        h = hmin + (hmax - hmin) * rng.random()
        c = cols[int(rng.integers(0, len(cols)))]
        lean = 0 if rng.random() < 0.85 else (rng.random() - 0.5) * 16
        m = rot(rect(x, base - h, x + w, base), lean, x + w / 2, base)
        shp(cv, m, c, bv=0.005, gloss=0.35, sh=0.25, ow=0.003)
        cv.over('#e0c060', rot(rects([(x + 0.002, base - h * 0.85, x + w - 0.002, base - h * 0.82), (x + 0.002, base - h * 0.2, x + w - 0.002, base - h * 0.17)]), lean, x + w / 2, base) * 0.6)
        x += w + 0.002


def coin_scatter(cv, pts, r=0.016):
    for (x, y, c) in pts:
        col = {'g': '#f2c650', 's': '#dfe4ea', 'c': '#c8784a'}[c]
        shp(cv, ell(x, y, r, r * 0.42), col, bv=0.004, gloss=0.8, sh=0.35, ow=0.003)
        cv.add('#ffffff', ell(x - r * 0.3, y - r * 0.12, r * 0.3, r * 0.1, soft=1.0) * 0.4)


def flame_lit(cv, x, y, s, glow=0.9):
    cv.glow(ell(x, y, s * 0.5), '#ffb040', s * 4, glow * 0.5)
    cv.glow(ell(x, y, s * 0.4), '#ffd070', s * 1.5, glow)
    fm = poly([(x - s * 0.32, y + s * 0.3), (x - s * 0.3, y - s * 0.1), (x, y - s * 1.1), (x + s * 0.3, y - s * 0.1), (x + s * 0.32, y + s * 0.3)], soft=1.5)
    cv.over('#ffb030', fm)
    cv.over('#fff2c0', poly([(x - s * 0.16, y + s * 0.25), (x, y - s * 0.6), (x + s * 0.16, y + s * 0.25)], soft=1.5))


def candle(cv, x, base, h, s=0.03):
    shp(cv, ell(x, base - 0.004, s * 1.6, s * 0.45), brass('#ffe08a', '#8a5a14', 60), bv=0.006, gloss=0.7, sh=0.35)
    shp(cv, rect(x - s * 0.3, base - h * 0.35, x + s * 0.3, base - 0.006), brass('#ffe08a', '#8a5a14', 60), bv=0.004, gloss=0.7, sh=0.2)
    shp(cv, ell(x, base - h * 0.35, s * 0.8, s * 0.22), brass('#ffe08a', '#8a5a14', 60), bv=0.004, gloss=0.7, sh=0.2)
    shp(cv, rect(x - s * 0.36, base - h, x + s * 0.36, base - h * 0.36), vgrad('#fff8e8', '#e8dcc0', base - h, base - h * 0.36), bv=0.006, gloss=0.4, sh=0.2)
    cv.over('#2a2018', line([(x, base - h), (x, base - h - 0.01)], 0.003))
    flame_lit(cv, x, base - h - 0.025, 0.03)


def ruff(cv, x, y, r):
    m = ell(x, y, r, r * 0.42)
    shp(cv, m, '#f6f4ec', bv=r * 0.3, gloss=0.3, sh=0.3, ow=0.003)
    pl = [[(x + r * 0.35 * math.cos(t), y + r * 0.15 * math.sin(t)), (x + r * 0.98 * math.cos(t), y + r * 0.41 * math.sin(t))] for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
    cv.over('#8a8478', lines(pl, 0.002) * m * 0.6)


def collar(cv, x, y, w, h, d=1):
    m = poly([(x - w * 0.5, y), (x + w * 0.5, y), (x + w * 0.62 + d * w * 0.05, y + h), (x - w * 0.62 + d * w * 0.05, y + h)])
    shp(cv, m, '#f8f6f0', bv=0.004, gloss=0.3, sh=0.25, ow=0.003)
    cv.over('#b8b4a8', line([(x, y), (x + d * w * 0.05, y + h)], 0.002) * 0.7)


def rabbit_m(x, y, s, d=1):
    return union(ell(x, y, s * 0.5, s * 0.32), ell(x + d * s * 0.42, y - s * 0.22, s * 0.22, s * 0.18),
                 line([(x + d * s * 0.38, y - s * 0.36), (x + d * s * 0.3, y - s * 0.75)], s * 0.1),
                 line([(x + d * s * 0.48, y - s * 0.36), (x + d * s * 0.52, y - s * 0.74)], s * 0.1),
                 ell(x - d * s * 0.5, y - s * 0.1, s * 0.1))


# ============================================================== 1. LIBER ABACI (Pisa, 1202)
def pisa_duomo(cv, cx, base, s):
    marble = '#f6f2e8'
    stripe = '#9ea4a8'
    K.dome(cv, cx + s * 0.34, base - s * 0.56, s * 0.12, s * 0.11, col='#d8d2c4', finial=None, gloss=0.3)
    nave = poly([(cx + s * 0.1, base - s * 0.56), (cx + s * 0.8, base - s * 0.5), (cx + s * 0.8, base), (cx + s * 0.1, base)])
    shp(cv, nave, '#e6e0d2', bv=0.004, gloss=0.2, sh=0.2, ow=0.003)
    shp(cv, poly([(cx + s * 0.1, base - s * 0.56), (cx + s * 0.8, base - s * 0.5), (cx + s * 0.8, base - s * 0.46), (cx + s * 0.1, base - s * 0.52)]), '#b8644a',
        bv=0.003, gloss=0.2, sh=0.0, ow=0.003)
    cv.over(stripe, nave * ((np.floor(YN / 0.007) % 2) * 0.4))
    cv.over('#5a5e66', rects([(cx + s * (0.2 + 0.09 * i), base - s * 0.36, cx + s * (0.24 + 0.09 * i), base - s * 0.24) for i in range(7)]) * nave * 0.6)
    w = s * 0.32
    fac = poly([(cx - w, base), (cx - w, base - s * 0.36), (cx - w * 0.62, base - s * 0.48), (cx - w * 0.62, base - s * 0.62), (cx - w * 0.38, base - s * 0.62),
                (cx - w * 0.38, base - s * 0.72), (cx, base - s * 0.86), (cx + w * 0.38, base - s * 0.72), (cx + w * 0.38, base - s * 0.62),
                (cx + w * 0.62, base - s * 0.62), (cx + w * 0.62, base - s * 0.48), (cx + w, base - s * 0.36), (cx + w, base)])
    shp(cv, fac, hgrad(marble, '#d6d0c2', cx - w, cx + w), bv=0.004, gloss=0.3, sh=0.25, ow=0.003)
    cv.over(stripe, fac * ((np.floor(YN / 0.007) % 2) * 0.38) * band(base - s * 0.36, base))
    # tiers of small open arches (loggias) and the blind arcade below
    arches = []
    for (y0, y1, ww, n) in ((base - s * 0.28, base - s * 0.06, w * 0.92, 7), (base - s * 0.45, base - s * 0.38, w * 0.92, 13),
                            (base - s * 0.59, base - s * 0.52, w * 0.56, 9), (base - s * 0.71, base - s * 0.65, w * 0.34, 5)):
        for i in range(n):
            x = cx - ww + (2 * ww) * (i + 0.5) / n
            aw = ww / n * 0.55
            arches.append((x, y0, y1, aw))
    am = union(rects([(x - aw, y0 + aw, x + aw, y1) for (x, y0, y1, aw) in arches]), ells([(x, y0 + aw, aw, aw) for (x, y0, y1, aw) in arches]))
    cv.over('#565a62', am * 0.75)
    cv.over('#3a2a24', rects([(cx - s * 0.035, base - s * 0.16, cx + s * 0.035, base), (cx - w * 0.6, base - s * 0.12, cx - w * 0.5, base),
                              (cx + w * 0.5, base - s * 0.12, cx + w * 0.6, base)]) * 0.85)


def pisa_tower(cv, cx, base, w, tiers, lean=-4.5):
    """The bell tower as it stood around 1200: the ground storey and the first galleries, building halted."""
    th = w * 0.62
    h = th * (tiers + 0.4)
    body_ = rect(cx - w / 2, base - h, cx + w / 2, base)
    m = rot(body_, lean, cx, base)
    col = hgrad('#fbf8f0', '#bdb6a6', cx - w / 2, cx + w / 2)
    cv.shape(m, col, bevel=0.0, gloss=0.0, shadow=0.25, outline=0.5, ow=0.003, grad=0)
    ar, cor = [], []
    for t in range(tiers):
        y1 = base - th * 0.4 - t * th
        y0 = y1 - th
        cor.append((cx - w / 2 - 0.002, y0 - 0.003, cx + w / 2 + 0.002, y0 + 0.002))
        n = 5
        for i in range(n):
            u = -0.8 + 1.6 * (i + 0.5) / n
            x = cx + u * w / 2
            aw = w / n * 0.3 * math.sqrt(max(0.2, 1 - u * u))
            ar.append((x, y0 + th * 0.25, y1 - th * 0.08, aw))
    am = union(rects([(x - aw, y0 + aw, x + aw, y1) for (x, y0, y1, aw) in ar]), ells([(x, y0 + aw, aw, aw) for (x, y0, y1, aw) in ar]))
    cv.over('#5a5a60', rot(am, lean, cx, base) * 0.7)
    cv.shape(rot(rects(cor), lean, cx, base), '#efe8da', bevel=0.0, gloss=0.0, shadow=0.0, outline=0.4, ow=0.002)
    # the unfinished top: rough courses and a little scaffold pole
    top = base - h
    cv.over('#a8a090', rot(rect(cx - w / 2, top, cx + w / 2, top + 0.006), lean, cx, base) * 0.8)
    cv.over('#6a4a2a', rot(lines([[(cx - w * 0.3, top), (cx - w * 0.3, top - w * 0.6)], [(cx + w * 0.35, top), (cx + w * 0.35, top - w * 0.45)],
                                   [(cx - w * 0.3, top - w * 0.45), (cx + w * 0.35, top - w * 0.4)]], 0.0025), lean, cx, base) * 0.85)


def _liber_splash(cv):
    rng = cv.rng
    # the view: summer sky, hills, Pisa's cathedral and its new bell tower
    cv.fill(vgrad('#5f9fdc', '#f2e6c6', 0.06, 0.6))
    n = noise(rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.5 * vmask(0.55, 0.15))
    K.hills(cv, 0.5, '#8aa2a0', 0.02, seed_scale=3, soft=2.0)
    K.hills(cv, 0.56, '#8a9a5a', 0.015, seed_scale=4, soft=1.5)
    for x in (-0.16, -0.12, 0.2, 0.23):
        shp(cv, ell(x, 0.555, 0.009, 0.04), '#3a5a2a', bv=0.004, gloss=0.2, sh=0.0, ow=0.002)
    pisa_duomo(cv, -0.08, 0.6, 0.25)
    pisa_tower(cv, 0.175, 0.605, 0.052, 4, lean=-5.5)
    cv.over(vgrad('#c8704a', '#8a4a2a', 0.6, 0.66), band(0.6, 0.67))
    cv.over('#7a3a22', lines([[(XMIN, y), (XMAX, y)] for y in (0.615, 0.63, 0.645)], 0.002) * 0.4)
    # the study wall with the arched window
    win = arch_win(-0.2, 0.26, 0.1, 0.66)
    wall = sub(band(-1, 2), win)
    plaster(cv, wall, '#ecd6ac', '#b98a58', rng, 0.0, 0.7)
    rev = sub(win, arch_win(-0.17, 0.23, 0.13, 0.66))
    cv.shape(rev, hgrad('#fff2d4', '#c8a070', -0.2, 0.26), bevel=0.008, gloss=0.2, shadow=0.0, outline=0.45, ow=0.003)
    shp(cv, rect(-0.24, 0.645, 0.3, 0.68), '#e8d2a8', bv=0.008, gloss=0.25, sh=0.35, ow=0.003)
    # sunlight falling into the room
    beam = poly([(-0.17, 0.2), (0.23, 0.13), (1.05, 0.95), (0.4, 1.05)])
    cv.add('#fff2cc', blur(beam, 0.04) * 0.14)
    # a shelf of ledgers on the right wall
    shp(cv, rect(0.82, 0.34, 1.3, 0.36), '#6a4024', bv=0.005, gloss=0.3, sh=0.45, ow=0.003)
    spines(cv, 0.86, 1.24, 0.34, rng, 0.07, 0.11)
    shp(cv, rect(0.82, 0.16, 1.3, 0.18), '#6a4024', bv=0.005, gloss=0.3, sh=0.45, ow=0.003)
    spines(cv, 0.9, 1.1, 0.16, rng, 0.06, 0.09)
    for k in range(3):
        shp(cv, rrect(1.13 + k * 0.032, 0.1, 1.155 + k * 0.032, 0.16, 0.012), '#e8dab4', bv=0.006, gloss=0.3, sh=0.3, ow=0.003)
    # the scholar, sitting behind the table, and the apprentice
    sk = '#d8a07a'
    neck, hip, s = (0.425, 0.43), (0.41, 0.72), 0.64
    bod(cv, neck, hip, s, 1, cloth='#8a7556', skin=sk, head=(0.432, 0.37), robe=None)
    hd(cv, 0.435, 0.36, 0.064, sk, d=1, expr='calm', hair='short', hairc='#3a2414', hat='scholar', hatc='#b8281c', look=(0.6, 0.8))
    bneck, bhip, bs = (1.0, 0.5), (1.01, 0.72), 0.46
    bod(cv, bneck, bhip, bs, -1, cloth='#3e6e88', skin='#e0aa82', head=(0.995, 0.455))
    hd(cv, 0.995, 0.452, 0.043, '#e0aa82', d=-1, expr='happy', hair='tousled', hairc='#7a4a22', look=(0.6, 0.8))
    # the table and what lies on it
    table(cv, 0.665, 0.86, 0.05, '#6a4226', rng)
    book_stack(cv, -0.12, 0.79, 0.16, 4, rng)
    book_stack(cv, 0.06, 0.72, 0.12, 2, rng)
    X.scales(cv, 0.17, 0.63, 0.22, col='#d8b04a')
    coin_scatter(cv, [(0.22, 0.79, 'g'), (0.25, 0.81, 's'), (0.28, 0.78, 'g'), (0.31, 0.82, 'c'), (0.21, 0.83, 's'), (0.33, 0.795, 'g'), (0.26, 0.845, 'g'),
                      (0.3, 0.765, 's'), (0.36, 0.835, 'g')])
    for (x, base_, n_) in ((0.1, 0.83, 4), (0.13, 0.82, 2)):
        for i in range(n_):
            shp(cv, ell(x, base_ - i * 0.008, 0.017, 0.007), '#f2c650', bv=0.003, gloss=0.8, sh=0.2, ow=0.002)
    # the big book with its columns of figures
    P = [(0.465, 0.69), (0.79, 0.685), (0.83, 0.8), (0.435, 0.81)]
    shp(cv, poly([(0.455, 0.684), (0.8, 0.678), (0.845, 0.815), (0.42, 0.825)]), '#5a2a14', bv=0.006, gloss=0.3, sh=0.45, ow=0.003)
    Lp, Rp = qsub(P, 0.0, 0.0, 0.5, 1.0), qsub(P, 0.5, 0.0, 1.0, 1.0)
    for Q in (Lp, Rp):
        shp(cv, poly(Q), '#f6ecd0', bv=0.01, gloss=0.1, sh=0.0, depth=0.6, ow=0.003)
    cv.mul(poly(qsub(P, 0.46, 0.0, 0.54, 1.0), 3.0), 0.25)
    cv.over('#2a1a10', lines(scrawl(Lp, 7, rng, wig=0.0, seg=(0.1, 0.3)), 0.0022) * 0.7)
    illuminated_initial(cv, Lp, 0.08, 0.1, 0.24, 0.42)
    cv.over('#2a1a10', lines(figmarks(Rp, 3, 7, rng, fill=0.95, maxn=3, gw=0.8), 0.0026) * 0.85)
    cv.over('#b8261a', lines([[bil(Rp, 0.08, 0.86), bil(Rp, 0.92, 0.86)]], 0.003) * 0.8)
    # the rabbits drawing and the apprentice's wax tablet
    Rs = rquad(0.9, 0.745, 0.12, 0.07, -4)
    shp(cv, poly(Rs), '#f4ead0', bv=0.004, gloss=0.1, sh=0.3, ow=0.003)
    rb = union(rabbit_m(0.87, 0.735, 0.022, 1), rabbit_m(0.915, 0.738, 0.02, -1), rabbit_m(0.885, 0.765, 0.013, 1), rabbit_m(0.925, 0.766, 0.013, 1))
    cv.over('#3a2414', rb * 0.85)
    T_ = rquad(1.08, 0.75, 0.13, 0.08, 3)
    shp(cv, poly(T_), '#5a3a1e', bv=0.006, gloss=0.3, sh=0.4, ow=0.003)
    Ti = qsub(T_, 0.1, 0.14, 0.9, 0.86)
    cv.over('#4a4220', poly(Ti) * 0.95)
    cv.over('#c8b880', lines(figmarks(Ti, 3, 2, rng, fill=1.0, maxn=3, gw=0.7), 0.0022) * 0.9)
    # arms: the scholar writes with a quill, the boy copies with a stylus
    bk, fr = shoulders(neck, hip, s, 1)
    arm2(cv, [bk, (0.39, 0.6), (0.48, 0.73)], s, sk, '#8a7556', sleeve=0.85)
    arm2(cv, [fr, (0.53, 0.58), (0.66, 0.73)], s, sk, '#8a7556', sleeve=0.85)
    quill(cv, (0.655, 0.745), (0.75, 0.55), w=0.028)
    bb, bf = shoulders(bneck, bhip, bs, -1)
    arm2(cv, [bb, (1.06, 0.62), (1.1, 0.74)], bs, '#e0aa82', '#3e6e88', sleeve=0.6)
    arm2(cv, [bf, (0.97, 0.63), (1.04, 0.735)], bs, '#e0aa82', '#3e6e88', sleeve=0.6)
    shp(cv, line([(1.04, 0.735), (1.07, 0.69)], 0.004), '#c8a060', bv=0.0, gloss=0.4, sh=0.2, ow=0.002)
    # warm light on the left of the figures
    cv.add('#fff0d0', np.clip(hmask(0.9, -0.2), 0, 1) * band(0.2, 0.9) * 0.05)


# ============================================================== 2. NAPIER'S BONES (Merchiston, about 1617)
def castle_rock(cv, base, col='#2a2440'):
    rock = poly([(0.78, base), (0.84, base - 0.06), (0.9, base - 0.12), (0.98, base - 0.15), (1.08, base - 0.16), (1.14, base - 0.12),
                 (1.2, base - 0.05), (1.3, base)], soft=1.2)
    cv.over(col, rock)
    blds = rects([(0.93, base - 0.19, 1.0, base - 0.145), (0.99, base - 0.215, 1.035, base - 0.15), (1.03, base - 0.185, 1.12, base - 0.15),
                  (1.0, base - 0.24, 1.012, base - 0.2), (1.07, base - 0.205, 1.08, base - 0.18)])
    cv.over(col, union(blds, ell(1.115, base - 0.16, 0.025, 0.02) * band(-1, base - 0.15), poly([(0.995, base - 0.215), (1.017, base - 0.245), (1.04, base - 0.215)])))
    cv.add('#ffc860', ells([(0.95 + 0.025 * i, base - 0.17 + 0.008 * (i % 2), 0.002, 0.002) for i in range(6)], 1.0) * 0.8)


def globe_stand(cv, cx, cy, r, rng):
    shp(cv, poly([(cx - r * 0.5, cy + r * 1.75), (cx + r * 0.5, cy + r * 1.75), (cx + r * 0.12, cy + r * 1.1), (cx - r * 0.12, cy + r * 1.1)]), '#5a3418', bv=0.006, gloss=0.4, sh=0.4)
    disc = ell(cx, cy, r)
    tex = noise(rng, 6 / r * 0.1, 3)
    land = np.clip((tex - 0.5) * 6, 0, 1)
    col = full3('#a8946a') * (1 - land[..., None]) + C('#6a7a3a') * land[..., None]
    dx, dy = (XN - cx) / r, (YN - cy) / r
    lam = np.clip(-dx * 0.6 - dy * 0.4 + np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1)) * 0.6, 0, 1.2)
    cv.over(np.clip(col * (0.3 + 0.8 * lam)[..., None], 0, 1), disc)
    cv.over('#4a3a20', lines([[(cx + r * math.sin(t) * math.cos(a), cy - r * math.cos(t)) for t in np.linspace(0, math.pi, 12)] for a in (0.6, 1.2, 2.0)] +
                             [[(cx - r * math.sqrt(1 - q * q), cy + q * r), (cx + r * math.sqrt(1 - q * q), cy + q * r)] for q in (-0.5, 0.0, 0.5)], 0.002) * disc * 0.4)
    mer = arc(cx, cy, r * 1.12, r * 1.12, 120, 420, 0.008)
    shp(cv, mer, brass('#ffe08a', '#8a5a14', 60), bv=0.003, gloss=0.6, sh=0.3, ow=0.003)


def _bones_splash(cv):
    rng = cv.rng
    # the dusk sky and the castle rock seen through the window
    cv.fill(vgrad('#2a2a5e', '#f09a5a', 0.1, 0.52))
    cv.add('#ffd8a0', rmask(1.02, 0.5, 0.3) ** 2 * 0.4)
    castle_rock(cv, 0.52)
    cv.over('#1e1a30', band(0.5, 0.6))
    cv.add('#ffc060', ells([(0.85 + 0.03 * i + 0.01 * (i % 3), 0.515 + 0.008 * (i % 2), 0.002, 0.002) for i in range(12)], 1.0) * 0.7)
    # the stone room
    win = arch_win(0.84, 1.16, 0.12, 0.58)
    wall = sub(band(-1, 2), win)
    ashlar(cv, wall, '#6a665c', rng, row=0.075, blk=0.17, var=0.14)
    rev = sub(win, arch_win(0.865, 1.135, 0.145, 0.58))
    cv.shape(rev, hgrad('#8a8274', '#4a463e', 0.84, 1.16), bevel=0.008, gloss=0.2, shadow=0.0, outline=0.5, ow=0.003)
    mull = union(rect(0.995, 0.28, 1.005, 0.58), rect(0.865, 0.37, 1.135, 0.38))
    shp(cv, mull, '#5a564c', bv=0.004, gloss=0.2, sh=0.3, ow=0.003)
    shp(cv, rect(0.82, 0.575, 1.18, 0.61), '#7a7468', bv=0.008, gloss=0.2, sh=0.4, ow=0.003)
    # candle-lit darkness: everything dims away from the flame
    cv.mul(np.clip(1 - rmask(0.12, 0.5, 1.1) * 1.3, 0, 1) * sub(band(-1, 2), win), 0.68)
    cv.add('#ffb050', rmask(0.12, 0.48, 0.6) ** 1.5 * sub(band(-1, 2), win) * 0.35)
    # a tapestry-hung bench and a shelf at the back left
    shp(cv, rect(-0.3, 0.3, 0.3, 0.32), '#3a2414', bv=0.005, gloss=0.3, sh=0.45, ow=0.003)
    spines(cv, -0.22, 0.12, 0.3, rng, 0.06, 0.1, cols=('#5a2a1e', '#2a3a2a', '#4a3020', '#3a2a3a', '#6a5a3a'))
    # the laird, leaning over the table
    sk = '#e0ae8a'
    neck, hip, s = (0.585, 0.38), (0.63, 0.67), 0.68
    cloak = [(0.54, 0.4), (0.67, 0.39), (0.73, 0.7), (0.52, 0.72)]
    bod(cv, neck, hip, s, -1, cloth='#1e232c', skin=sk, head=(0.563, 0.305), robe=cloak, robec='#14181e')
    ruff(cv, 0.574, 0.375, 0.062)
    hd(cv, 0.563, 0.305, 0.068, sk, d=-1, expr='calm', hair='short', hairc='#4a4038', beard='long', beardc='#6a5a48', hat='scholar', hatc='#141418',
       look=(1, 1), nose=0.15)
    cv.add('#ffb050', np.clip(hmask(0.62, 0.5), 0, 1) * rect(0.48, 0.24, 0.62, 0.72) * 0.12)
    # the oak table
    table(cv, 0.66, 0.86, 0.06, '#5a3a20', rng)
    # sheets of tables on the left
    for (x, y, a) in ((-0.15, 0.74, -6), (-0.06, 0.77, 5), (0.0, 0.73, -12)):
        Q = rquad(x, y, 0.14, 0.09, a)
        shp(cv, poly(Q), '#efe4c6', bv=0.004, gloss=0.1, sh=0.35, ow=0.003)
        cv.over('#3a2a18', lines(figmarks(Q, 4, 5, rng, fill=1.0, maxn=3, gw=0.7), 0.0018) * 0.7)
    candle(cv, 0.12, 0.72, 0.13)
    # the board with the rods laid side by side, and the open box
    Bd = [(0.28, 0.68), (0.5, 0.68), (0.52, 0.8), (0.26, 0.8)]
    shp(cv, poly(Bd), '#3a2412', bv=0.006, gloss=0.3, sh=0.45, ow=0.003)
    for i in range(6):
        napier_rod(cv, qsub(Bd, 0.05 + i * 0.15, 0.06, 0.18 + i * 0.15, 0.94), rng, n=9)
    shp(cv, rrect(0.53, 0.75, 0.66, 0.84, 0.006), '#6a3a1c', bv=0.008, gloss=0.4, sh=0.4, ow=0.003)
    cv.over('#20100a', rrect(0.545, 0.76, 0.645, 0.83, 0.004) * 0.9)
    for k in range(3):
        napier_rod(cv, [(0.55 + k * 0.032, 0.765), (0.575 + k * 0.032, 0.765), (0.578 + k * 0.032, 0.825), (0.553 + k * 0.032, 0.825)], rng, n=4)
    for (x, y, a) in ((0.36, 0.835, 8), (0.46, 0.84, -4)):
        napier_rod(cv, [rp(p, (x, y), a) for p in [(x - 0.06, y - 0.012), (x - 0.06, y + 0.012), (x + 0.06, y + 0.012), (x + 0.06, y - 0.012)]], rng, n=6)
    hourglass(cv, 0.8, 0.6, 0.79, 0.075)
    globe_stand(cv, 1.06, 0.6, 0.075, rng)
    # his arms: one hand points along a diagonal of the rods, the other rests on the table
    bk, fr = shoulders(neck, hip, s, -1)
    arm2(cv, [fr, (0.5, 0.53), (0.42, 0.71)], s, sk, '#1e232c', sleeve=0.9)
    arm2(cv, [bk, (0.68, 0.55), (0.66, 0.72)], s, sk, '#1e232c', sleeve=0.9)
    cv.shape(line([(0.42, 0.71), (0.405, 0.735)], 0.008), sk, bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=0.003)
    # candle glow over the scene again (light, not paint)
    cv.add('#ffcc70', rmask(0.12, 0.6, 0.45) ** 2 * 0.25)


# ============================================================== 3. PASCALINE (Rouen, 1640s)
def checker_floor(cv, y_top, horizon, c1, c2, tile=0.22, x_c=0.5, rot45=True):
    m = band(y_top, 1.2)
    dz = np.maximum(YN - horizon, 1e-3)
    Zd = 1.0 / dz
    Xd = (XN - x_c) * Zd
    if rot45:
        a_, b_ = (Xd + Zd) / tile, (Xd - Zd) / tile
    else:
        a_, b_ = Xd / tile, Zd / tile
    par = ((np.floor(a_) + np.floor(b_)) % 2).astype(np.float32)
    par = ndi.gaussian_filter(par, 0.9)
    col = C(c1) * (1 - par)[..., None] + C(c2) * par[..., None]
    col = col * (0.7 + 0.3 * vmask(y_top, 1.0))[..., None]
    cv.over(np.clip(col, 0, 1), m)


def leaded_window(cv, x0, y0, x1, y1, rng, glass=('#dfe8e4', '#b8c8c4')):
    m = rect(x0, y0, x1, y1)
    cv.over(vgrad(glass[0], glass[1], y0, y1), m)
    cv.add('#ffffff', rmask((x0 + x1) / 2, y0 + 0.1, 0.3) * m * 0.3)
    step = 0.03
    ls = []
    for k in range(-30, 30):
        b = x0 + k * step
        ls.append([(b, y0), (b + (y1 - y0) * 0.6, y1)])
        ls.append([(b, y0), (b - (y1 - y0) * 0.6, y1)])
    cv.over('#4a4a48', lines(ls, 0.0022) * m * 0.7)
    fr = sub(rect(x0 - 0.015, y0 - 0.015, x1 + 0.015, y1 + 0.015), m)
    shp(cv, union(fr, rect((x0 + x1) / 2 - 0.007, y0, (x0 + x1) / 2 + 0.007, y1), rect(x0, (y0 + y1) * 0.5 - 0.007, x1, (y0 + y1) * 0.5 + 0.007)), '#4a3020',
        bv=0.006, gloss=0.3, sh=0.4, ow=0.003)


def ledger_pile(cv, x, base, w, n, rng):
    book_stack(cv, x, base, w, n, rng, cols=('#6a2a1a', '#3a3a2a', '#7a5a2a', '#2a2a3a', '#5a3a1e'))


def coin_bag(cv, x, base, s, col='#8a6a44'):
    m = spoly([(x - s * 0.5, base), (x - s * 0.55, base - s * 0.5), (x - s * 0.25, base - s * 0.85), (x - s * 0.12, base - s * 0.95), (x + s * 0.12, base - s * 0.95),
               (x + s * 0.25, base - s * 0.85), (x + s * 0.55, base - s * 0.5), (x + s * 0.5, base)], 5)
    shp(cv, m, col, bv=s * 0.25, gloss=0.25, sh=0.4, ow=0.003)
    top = union(ell(x, base - s * 1.02, s * 0.18, s * 0.08), poly([(x - s * 0.1, base - s * 0.98), (x - s * 0.22, base - s * 1.15), (x + s * 0.22, base - s * 1.15), (x + s * 0.1, base - s * 0.98)]))
    shp(cv, top, darken(col, 0.1), bv=s * 0.06, gloss=0.25, sh=0.2, ow=0.003)
    shp(cv, rect(x - s * 0.16, base - s * 0.98, x + s * 0.16, base - s * 0.92), '#c8a050', bv=0.002, gloss=0.4, sh=0, ow=0.002)


def _pascaline_splash(cv):
    rng = cv.rng
    # the office: plastered wall above dark panelling, a leaded window, a map and a picture
    plaster(cv, band(-1, 2), '#e2d2ae', '#b8a27a', rng, 0.0, 0.6)
    pan = band(0.5, 2)
    cv.over(vgrad('#5a3a22', '#3a2414', 0.5, 0.8), pan)
    cv.mul(lines([[(x, 0.52), (x, 0.8)] for x in np.arange(-0.25, 1.3, 0.18)], 0.004) * pan, 0.4)
    shp(cv, band(0.49, 0.51), '#6a4426', bv=0.004, gloss=0.3, sh=0.4, ow=0.003)
    leaded_window(cv, -0.22, 0.08, -0.02, 0.44, rng)
    beam = poly([(-0.22, 0.08), (-0.02, 0.08), (0.75, 0.9), (0.2, 1.0)])
    cv.add('#fff4d8', blur(beam, 0.05) * 0.12)
    # a wall map (no lettering) and a small dark painting
    Mp = rect(0.36, 0.08, 0.62, 0.3)
    shp(cv, rect(0.35, 0.07, 0.63, 0.31), '#2a1a10', bv=0.006, gloss=0.3, sh=0.45, ow=0.003)
    cv.over('#e8dab4', Mp)
    tex = noise(rng, 12, 3)
    cv.over('#b8a070', Mp * np.clip((tex - 0.5) * 6, 0, 1) * 0.8)
    cv.over('#8a6a40', Mp * edge_m(np.clip((tex - 0.5) * 6, 0, 1), 3) * 0.6)
    shp(cv, rect(0.84, 0.1, 1.0, 0.28), '#3a2410', bv=0.006, gloss=0.3, sh=0.45, ow=0.003)
    cv.over(rgrad(0.92, 0.18, 0.1, '#6a5a3a', '#2a2014'), rect(0.855, 0.115, 0.985, 0.265))
    cv.over('#c8b088', ell(0.91, 0.19, 0.025, 0.035) * 0.6)
    checker_floor(cv, 0.8, 0.36, '#ece6d8', '#262422', tile=0.22)
    # the father at his desk (behind it)
    sk = '#dca482'
    neck, hip, s = (0.24, 0.42), (0.25, 0.68), 0.64
    bod(cv, neck, hip, s, 1, cloth='#1c1c22', skin=sk, head=(0.246, 0.36))
    collar(cv, 0.247, 0.405, 0.07, 0.03, 1)
    hd(cv, 0.248, 0.352, 0.062, sk, d=1, expr='serene', hair='long', hairc='#7a7062', beard='short', beardc='#8a8070', look=(1, 0.3), nose=0.2)
    # the clerk peering over his tall desk (right)
    ck = '#e2b08c'
    cneck, chip, cs = (0.94, 0.42), (0.96, 0.66), 0.56
    bod(cv, cneck, chip, cs, -1, cloth='#4a4434', skin=ck, head=(0.925, 0.36))
    collar(cv, 0.928, 0.405, 0.06, 0.025, -1)
    hd(cv, 0.925, 0.355, 0.05, ck, d=-1, expr='stare', hair='short', hairc='#3a2a1a', look=(1, 0.3))
    glasses(cv, 0.925, 0.355, 0.05, d=-1)
    sd = poly([(0.84, 0.56), (1.1, 0.53), (1.1, 0.9), (0.86, 0.9)])
    shp(cv, sd, vgrad('#6a4428', '#3a2414', 0.53, 0.9), bv=0.008, gloss=0.3, sh=0.45, ow=0.003)
    ledger_pile(cv, 0.98, 0.545, 0.14, 3, rng)
    carm_b, carm_f = shoulders(cneck, chip, cs, -1)
    arm2(cv, [carm_f, (0.88, 0.5), (0.86, 0.555)], cs, ck, '#4a4434', sleeve=0.85)
    # the side table with wooden prototypes and loose gear wheels (far right)
    table(cv, 0.68, 0.76, 0.04, '#6a4428', rng, x0=1.08, x1=1.4, legs=(1.12,))
    for (x, w, base_) in ((1.14, 0.1, 0.71), (1.22, 0.07, 0.73)):
        bx = rect(x - w / 2, base_ - 0.045, x + w / 2, base_)
        shp(cv, bx, '#a8784a', bv=0.006, gloss=0.3, sh=0.4, ow=0.003)
        cv.over('#5a3a1e', ells([(x - w / 2 + w * (i + 0.5) / 4, base_ - 0.02, w / 10, 0.01) for i in range(4)]) * 0.8)
    for (x, y, r, c) in ((1.1, 0.75, 0.022, '#a8784a'), (1.17, 0.745, 0.016, '#c89a40'), (1.06, 0.735, 0.013, '#c89a40')):
        shp(cv, gear_wheel(x, y, r, 12, 4, 0.3), c, bv=0.003, gloss=0.5, sh=0.35, ow=0.002)
    # the desk with its ledgers and coin bags
    desk = rect(-0.3, 0.6, 0.66, 0.73)
    cv.shape(desk, vgrad('#5a3a22', '#7a5232', 0.6, 0.73), bevel=0.004, gloss=0.2, shadow=0.4, outline=0.5, ow=0.004)
    woodgrain(cv, desk, '#6a4428', rng, amt=0.12)
    front = rect(-0.3, 0.73, 0.66, 0.97)
    cv.shape(front, vgrad('#4a2e1a', '#2a180c', 0.73, 0.97), bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55, ow=0.004)
    cv.mul(sub(rects([(x, 0.77, x + 0.2, 0.93) for x in (-0.22, 0.02, 0.26)]), rects([(x + 0.012, 0.782, x + 0.188, 0.918) for x in (-0.22, 0.02, 0.26)])), 0.4)
    ledger_pile(cv, -0.16, 0.68, 0.18, 5, rng)
    ledger_pile(cv, 0.02, 0.665, 0.15, 3, rng)
    coin_bag(cv, 0.12, 0.69, 0.06)
    coin_bag(cv, 0.17, 0.7, 0.045, '#9a7a50')
    coin_scatter(cv, [(0.1, 0.705, 'g'), (0.15, 0.715, 's'), (0.2, 0.71, 'g')], 0.012)
    # the son, standing, sets the calculator on the desk
    yk = '#e8b896'
    sneck, ship_, ss = (0.69, 0.355), (0.7, 0.6), 0.62
    bod(cv, sneck, ship_, ss, -1, legs=([(0.72, 0.75), (0.73, 0.9)], [(0.68, 0.75), (0.67, 0.9)]), cloth='#4a3426', skin=yk, legc='#3a2a20', shoe='#1a1410',
         head=(0.682, 0.3), robe=[(0.64, 0.5), (0.76, 0.5), (0.77, 0.66), (0.63, 0.66)])
    collar(cv, 0.684, 0.342, 0.065, 0.028, -1)
    hd(cv, 0.68, 0.293, 0.058, yk, d=-1, expr='grin', hair='long', hairc='#5a3418', look=(0.5, 0.6), blush=0.2)
    P = [(0.33, 0.6), (0.6, 0.6), (0.62, 0.66), (0.31, 0.66)]
    pascaline(cv, P, 0.028)
    sb, sf = shoulders(sneck, ship_, ss, -1)
    arm2(cv, [sf, (0.64, 0.5), (0.6, 0.62)], ss, yk, '#4a3426', sleeve=0.88)
    arm2(cv, [sb, (0.76, 0.45), (0.78, 0.36)], ss, yk, '#4a3426', sleeve=0.88)
    shp(cv, line([(0.775, 0.37), (0.8, 0.27)], 0.006), '#2a1c10', bv=0.0, gloss=0.5, sh=0.2, ow=0.002)
    shp(cv, line([(0.8, 0.27), (0.805, 0.255)], 0.004), '#d8b050', bv=0.0, gloss=0.6, sh=0.0, ow=0.002)
    # the father's arms: one hand on his ledger, the other reaching to the new machine
    fb, ff = shoulders(neck, hip, s, 1)
    arm2(cv, [fb, (0.2, 0.55), (0.1, 0.64)], s, sk, '#1c1c22', sleeve=0.9)
    arm2(cv, [ff, (0.31, 0.53), (0.36, 0.615)], s, sk, '#1c1c22', sleeve=0.9)
    cv.add('#fff0d0', hmask(0.9, -0.2) * band(0.1, 0.95) * 0.06)


# ============================================================== 4. DIFFERENCE ENGINE (a museum gallery)
def reflect(cv, y_floor, strength=0.2, depth=0.35):
    yf = int(y_floor * (U - 1))
    n = min(int(depth * U), H - yf, yf)
    src = cv.img[yf - n:yf][::-1].copy()
    fade = (np.linspace(1, 0, n) ** 1.5)[:, None, None] * strength
    cv.img[yf:yf + n] = cv.img[yf:yf + n] * (1 - fade) + src * fade


def _engine_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#f6f8fa', '#d4dae0', 0.0, 0.66))
    cv.over(vgrad('#c2c8ce', '#e8ecef', 0.66, 1.0), band(0.66, 1.1))
    cv.over('#9aa2aa', band(0.655, 0.668))
    # ceiling lights and a faint shadow line of a picture rail
    for x in (0.0, 0.5, 1.0):
        cv.add('#ffffff', rmask(x, -0.05, 0.25) * 0.4)
    cv.over('#b8c0c8', band(0.045, 0.05) * 0.6)
    # the faint portrait on the wall
    shp(cv, rect(0.9, 0.08, 1.12, 0.38), brass('#e8c870', '#8a6a24', 60), bv=0.008, gloss=0.4, sh=0.3, ow=0.003)
    pm = rect(0.92, 0.1, 1.1, 0.36)
    cv.over(rgrad(1.01, 0.2, 0.2, '#6a6458', '#2a2620'), pm)
    pc = '#d8b090'
    shp(cv, poly([(0.94, 0.36), (0.955, 0.29), (0.99, 0.27), (1.03, 0.27), (1.065, 0.29), (1.08, 0.36)]), '#1a1a1e', bv=0.006, gloss=0.2, sh=0.0, ow=0.003)
    shp(cv, poly([(0.995, 0.27), (1.025, 0.27), (1.018, 0.32), (1.002, 0.32)]), '#f2eee4', bv=0.003, gloss=0.2, sh=0.0, ow=0.002)
    shp(cv, rect(0.997, 0.27, 1.023, 0.285), '#1a1a1e', bv=0.002, gloss=0.2, sh=0.0, ow=0.002)
    hd(cv, 1.01, 0.205, 0.045, pc, d=0, expr='serene', hair='bald', hairc='#8a7a6a', ear=True)
    cv.over('#8a7a6a', union(ellp(0.975, 0.225, 0.012, 0.03, 0), ellp(1.045, 0.225, 0.012, 0.03, 0)) * 0.9)
    cv.over('#e8ecef', pm * 0.42)
    # the machine: base frame, a forest of levers, eight columns of figure wheels, the printer at the end
    shp(cv, rects([(x - 0.012, 0.6, x + 0.012, 0.67) for x in (0.0, 0.3, 0.6, 0.86)]), '#1e2228', bv=0.005, gloss=0.4, sh=0.3, ow=0.003)
    lev = []
    for i in range(30):
        x = -0.02 + i * 0.022
        lev.append([(x, 0.25), (x + 0.012 * math.sin(i), 0.58)])
        if i % 3 == 0:
            lev.append([(x, 0.3 + 0.02 * (i % 4)), (x + 0.04, 0.45)])
    cv.shape(lines(lev, 0.0035), '#3a424c', bevel=0.0, gloss=0.3, shadow=0.15, outline=0.35, ow=0.002)
    cv.shape(rect(-0.04, 0.2, 0.64, 0.235), vgrad('#3a424c', '#1a1e24', 0.2, 0.235), bevel=0.006, gloss=0.5, shadow=0.35, outline=0.5, ow=0.003)
    for i in range(8):
        x = 0.01 + i * 0.083
        wheel_column(cv, x, 0.25, 0.552, 11, 0.03, 0.0035, 0.014, bronze=('#ffe6a8', '#7a4a14'), shaft='#6a7480')
    # carry levers between the columns: steel rods with short arms at every wheel
    arms_ = []
    for i in range(7):
        xr = 0.01 + i * 0.083 + 0.0415
        arms_.append([(xr, 0.24), (xr, 0.57)])
        for k in range(11):
            y = 0.255 + k * 0.0302
            sg = -1 if (k + i) % 2 else 1
            arms_.append([(xr, y), (xr + sg * 0.022, y + 0.006)])
    cv.shape(lines(arms_, 0.003), '#8a96a4', bevel=0.0, gloss=0.4, shadow=0.25, outline=0.4, ow=0.0015)
    cv.shape(rects([(x, 0.21, x + 0.008, 0.59) for x in (-0.035, 0.625)]), '#2a3038', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.45, ow=0.003)
    cv.shape(rect(-0.06, 0.575, 0.88, 0.61), vgrad('#3a424c', '#141820', 0.575, 0.61), bevel=0.006, gloss=0.5, shadow=0.45, outline=0.5, ow=0.003)
    # the printing and stereotyping apparatus: a low frame of rollers, a type wheel and a tray
    shp(cv, rects([(0.67, 0.4, 0.68, 0.578), (0.85, 0.44, 0.86, 0.578), (0.67, 0.4, 0.78, 0.41)]), '#2a3038', bv=0.003, gloss=0.4, sh=0.3, ow=0.002)
    shp(cv, gear_wheel(0.725, 0.47, 0.05, 20, 5, 0.28), brass('#f8dc98', '#8a5a1a', 60), bv=0.006, gloss=0.6, sh=0.35, ow=0.002)
    for (x, y, r) in ((0.8, 0.5, 0.016), (0.835, 0.5, 0.016), (0.8, 0.535, 0.012), (0.835, 0.535, 0.012)):
        shp(cv, ell(x, y, r), agrad('#e8ecf0', '#6a7480', 50), bv=0.006, gloss=0.7, sh=0.3, ow=0.002)
    shp(cv, poly([(0.69, 0.555), (0.86, 0.545), (0.87, 0.572), (0.69, 0.575)]), '#c8ccd0', bv=0.004, gloss=0.6, sh=0.3, ow=0.002)
    cv.over('#6a7078', lines([[(0.7 + k * 0.015, 0.558), (0.7 + k * 0.015, 0.571)] for k in range(11)], 0.002) * 0.6)
    shp(cv, line([(0.725, 0.47), (0.8, 0.5)], 0.006), '#4a525c', bv=0.002, gloss=0.4, sh=0.2, ow=0.002)
    # crank at the left end
    hx, hy = -0.065, 0.42
    shp(cv, ell(hx, hy, 0.022), '#2a3038', bv=0.008, gloss=0.6, sh=0.3, ow=0.003)
    shp(cv, line([(hx, hy), (-0.1, 0.47)], 0.012), '#4a525c', bv=0.004, gloss=0.6, sh=0.3, ow=0.003)
    shp(cv, rrect(-0.115, 0.46, -0.09, 0.5, 0.008), '#2a1a10', bv=0.006, gloss=0.6, sh=0.3, ow=0.003)
    reflect(cv, 0.665, 0.18, 0.3)
    # the engineer cranking it
    ek = '#d8a07a'
    eneck, ehip, es = (-0.165, 0.37), (-0.17, 0.52), 0.42
    bod(cv, eneck, ehip, es, 1, arms=([(-0.13, 0.43), (-0.1, 0.48)], [(-0.12, 0.44), (-0.098, 0.485)]),
         legs=([(-0.18, 0.59), (-0.2, 0.66)], [(-0.15, 0.59), (-0.14, 0.665)]), cloth='#2a3a5a', skin=ek, legc='#22262e', shoe='#141414',
         head=(-0.16, 0.33), sleeve=0.9)
    hd(cv, -0.158, 0.326, 0.036, ek, d=1, expr='calm', hair='short', hairc='#6a6a6a', look=(1, 0.2))
    # visitors watching (foreground right)
    vk = ['#e0b08a', '#c88a64', '#f0c8a8']
    v1n, v1h, v1s = (1.02, 0.55), (1.03, 0.76), 0.6
    bod(cv, v1n, v1h, v1s, -1, arms=([(1.07, 0.62), (1.06, 0.7)], [(1.0, 0.63), (1.02, 0.71)]), legs=([(1.04, 0.86), (1.05, 0.97)], [(1.01, 0.86), (1.0, 0.97)]),
         cloth='#8a3a3a', skin=vk[0], legc='#2a2a34', shoe='#1a1a1a', head=(1.012, 0.49), sleeve=0.85)
    hd(cv, 1.01, 0.486, 0.05, vk[0], d=-1, expr='awe', hair='bun', hairc='#5a3a22', look=(1, -0.2))
    cneck, chip, cs = (0.93, 0.7), (0.935, 0.83), 0.36
    bod(cv, cneck, chip, cs, -1, arms=([(0.95, 0.75), (0.96, 0.8)], [(0.88, 0.66), (0.84, 0.6)]), legs=([(0.945, 0.9), (0.95, 0.97)], [(0.92, 0.9), (0.915, 0.97)]),
         cloth='#e0a030', skin=vk[2], legc='#3a4a6a', shoe='#c83030', head=(0.925, 0.66), sleeve=0.6)
    hd(cv, 0.924, 0.655, 0.038, vk[2], d=-1, expr='delight', hair='tousled', hairc='#8a5a2a', look=(1, -0.5))
    v2n, v2h, v2s = (1.17, 0.53), (1.175, 0.76), 0.64
    bod(cv, v2n, v2h, v2s, -1, arms=([(1.21, 0.62), (1.19, 0.7)], [(1.14, 0.63), (1.16, 0.7)]), legs=([(1.18, 0.87), (1.19, 0.98)], [(1.16, 0.87), (1.15, 0.98)]),
         cloth='#3a5a4a', skin=vk[1], legc='#2a2a2a', shoe='#1a1a1a', head=(1.162, 0.465), sleeve=0.9)
    hd(cv, 1.16, 0.462, 0.052, vk[1], d=-1, expr='calm', hair='short', hairc='#1a1410', beard='short', beardc='#2a2018', look=(1, 0))
    cv.mul(blur(ells([(1.03, 0.975, 0.07, 0.012), (0.935, 0.975, 0.04, 0.008), (1.17, 0.985, 0.07, 0.012)]), 0.008), 0.25)


# ============================================================== 5. MATHEMATICAL LABORATORY (Cambridge, about 1949)
def tweed(cv, m, col, rng):
    n = noise(rng, 220, 1)
    cv.over(np.clip(full3(col) * (0.8 + 0.4 * n)[..., None], 0, 1), m * 0.5)


def _lab_splash(cv):
    rng = cv.rng
    # stone walls, a dark timber ceiling, a boarded floor
    ashlar(cv, band(-1, 2), '#c0b8a6', rng, row=0.09, blk=0.2, var=0.06, ja=0.25)
    cv.over(vgrad('#3a3026', '#5a4a3a', 0.0, 0.06), band(-1, 0.06))
    cv.shape(rects([(x, 0.0, x + 0.04, 0.075) for x in np.arange(-0.24, 1.3, 0.22)]), '#4a3a2a', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.5, ow=0.003)
    fl = band(0.8, 1.1)
    cv.over(vgrad('#7a5e44', '#4a3624', 0.8, 1.0), fl)
    cv.mul(lines([[(0.5 + (x - 0.5) * 0.4, 0.8), (x, 1.0)] for x in np.arange(-1.0, 2.0, 0.09)], 0.003) * fl, 0.3)
    # the tall Gothic windows with grey English daylight
    for x0 in (0.44, 0.64):
        w = arch_win(x0, x0 + 0.14, 0.1, 0.56, pointed=True)
        cv.over(vgrad('#e8eef2', '#b8c4cc', 0.1, 0.56), w)
        mul_ = union(rect(x0 + 0.066, 0.14, x0 + 0.074, 0.56), rect(x0, 0.33, x0 + 0.14, 0.338), rect(x0, 0.45, x0 + 0.14, 0.458))
        cv.over('#5a5650', mul_ * w * 0.9)
        cv.over('#7a7670', lines([[(x0 + 0.07, 0.23), (x0 + 0.03, 0.15)], [(x0 + 0.07, 0.23), (x0 + 0.11, 0.15)]], 0.004) * w * 0.8)
        rev = sub(arch_win(x0 - 0.015, x0 + 0.155, 0.08, 0.575, pointed=True), w)
        shp(cv, rev, '#d8d0be', bv=0.008, gloss=0.2, sh=0.35, ow=0.003)
        cv.add('#eef4f8', blur(poly([(x0, 0.2), (x0 + 0.14, 0.2), (x0 + 0.42, 1.0), (x0 + 0.1, 1.0)]), 0.04) * 0.12)
    # the blackboard (right)
    shp(cv, rect(0.88, 0.17, 1.28, 0.48), '#5a4028', bv=0.008, gloss=0.3, sh=0.45, ow=0.003)
    bb = rect(0.895, 0.185, 1.28, 0.465)
    cv.over(vgrad('#2a3430', '#1a2220', 0.18, 0.47), bb)
    ch = scrawl([(0.91, 0.2), (1.24, 0.2), (1.24, 0.3), (0.91, 0.3)], 3, rng, wig=0.02, seg=(0.04, 0.12))
    ch += [[(0.93 + 0.12 * t, 0.44 - 0.11 * (1 - math.exp(-4 * t))) for t in np.linspace(0, 1, 20)], [(0.93, 0.32), (0.93, 0.445), (1.06, 0.445)]]
    ch += [[(1.1 + 0.05 * math.cos(t), 0.38 + 0.04 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20)]]
    ch += scrawl([(1.1, 0.33), (1.26, 0.33), (1.26, 0.46), (1.1, 0.46)], 3, rng, wig=0.02, seg=(0.03, 0.08))
    cv.over('#e8ece8', lines(ch, 0.0035) * bb * 0.75)
    # the racks of valves along the left wall, and the mercury delay-line tanks
    W_ = [(-0.3, 0.1), (0.4, 0.14), (0.4, 0.74), (-0.3, 0.78)]
    for i in range(4):
        valve_rack(cv, qsub(W_, 0.02 + i * 0.245, 0.0, 0.235 + i * 0.245, 1.0), 6, 8, rng, lit=1.0)
    cv.add('#ffa050', rmask(0.05, 0.45, 0.6) ** 2 * 0.18)
    for (x, y) in ((-0.2, 0.79), (0.0, 0.8)):
        tk = rrect(x - 0.12, y, x + 0.12, y + 0.05, 0.02)
        shp(cv, tk, vgrad('#5a6068', '#2a2e34', y, y + 0.05), bv=0.012, gloss=0.5, sh=0.45, ow=0.003)
        cv.over('#8a9098', rects([(x - 0.11 + k * 0.045, y + 0.004, x - 0.105 + k * 0.045, y + 0.046) for k in range(6)]) * tk * 0.6)
    shp(cv, lines([[(-0.08, 0.79), (-0.08, 0.72)], [(0.02, 0.8), (0.02, 0.73)]], 0.008), '#7a8088', bv=0.003, gloss=0.5, sh=0.3, ow=0.002)
    # the tape reader on its stand and the woman feeding the tape
    shp(cv, rect(0.17, 0.66, 0.36, 0.68), '#4a3a2a', bv=0.004, gloss=0.3, sh=0.4, ow=0.003)
    shp(cv, rects([(0.19, 0.68, 0.205, 0.86), (0.33, 0.68, 0.345, 0.86)]), '#3a2e22', bv=0.004, gloss=0.3, sh=0.35, ow=0.003)
    tape_reader(cv, 0.19, 0.58, 0.33, 0.66, rng)
    wk = '#e8b898'
    wneck, whip, ws = (0.44, 0.45), (0.45, 0.65), 0.56
    bod(cv, wneck, whip, ws, -1, cloth='#5a7a8a', skin=wk, head=(0.432, 0.395), legs=([(0.46, 0.76), (0.47, 0.88)], [(0.43, 0.76), (0.43, 0.88)]),
         legc=wk, shoe='#3a2a1e', robe=[(0.4, 0.6), (0.5, 0.6), (0.52, 0.78), (0.38, 0.78)], robec='#4a4a52')
    hd(cv, 0.43, 0.392, 0.047, wk, d=-1, expr='calm', hair='bun', hairc='#5a3a1e', look=(1, 0.6))
    tape(cv, [(0.26, 0.6), (0.33, 0.55), (0.38, 0.57)], 0.012)
    tape(cv, [(0.21, 0.64), (0.15, 0.72), (0.1, 0.82), (0.16, 0.9), (0.27, 0.88), (0.24, 0.8)], 0.012)
    wb, wf = shoulders(wneck, whip, ws, -1)
    arm2(cv, [wf, (0.39, 0.53), (0.36, 0.57)], ws, wk, '#5a7a8a', sleeve=0.6)
    arm2(cv, [wb, (0.47, 0.54), (0.39, 0.58)], ws, wk, '#5a7a8a', sleeve=0.6)
    # the man in tweed reading a printout
    mk = '#dca684'
    mneck, mhip, ms = (0.66, 0.42), (0.665, 0.64), 0.6
    b = bod(cv, mneck, mhip, ms, 1, legs=([(0.67, 0.78), (0.68, 0.92)], [(0.65, 0.78), (0.645, 0.92)]), cloth='#7a6644', skin=mk, legc='#4a4640',
             shoe='#2a1a10', head=(0.665, 0.36))
    tweed(cv, b['mask'] * band(0.38, 0.66), '#8a7450', rng)
    shp(cv, poly([(0.655, 0.405), (0.675, 0.405), (0.672, 0.46), (0.658, 0.46)]), '#8a2a2a', bv=0.002, gloss=0.3, sh=0.0, ow=0.002)
    hd(cv, 0.667, 0.356, 0.05, mk, d=1, expr='puzzled', hair='short', hairc='#4a3a2a', look=(1, 0.8))
    glasses(cv, 0.667, 0.356, 0.05, d=1, kind='horn')
    # the printout: a page held up, its fan-folded tail hanging to the floor
    folds = []
    y = 0.6
    for k in range(7):
        y1_ = y + 0.045
        dx_ = 0.006 if k % 2 else -0.006
        folds.append(([(0.7 + dx_, y), (0.79 + dx_, y), (0.79 - dx_, y1_), (0.7 - dx_, y1_)], k))
        y = y1_
    for (q, k) in folds:
        shp(cv, poly(q), '#f2f0e6' if k % 2 else '#dcdad0', bv=0.002, gloss=0.1, sh=0.25, ow=0.002)
        cv.over('#4a4a50', lines(figmarks(q, 2, 2, rng, fill=1.0, maxn=4, gw=0.8), 0.0018) * 0.5)
    pp = [(0.69, 0.47), (0.8, 0.465), (0.8, 0.605), (0.7, 0.61)]
    shp(cv, poly(pp), '#fbfaf4', bv=0.004, gloss=0.1, sh=0.35, ow=0.003)
    cv.over('#3a3a40', lines(figmarks(pp, 2, 9, rng, fill=1.0, maxn=4, gw=0.8), 0.002) * 0.75)
    mb, mf = shoulders(mneck, mhip, ms, 1)
    arm2(cv, [mf, (0.69, 0.55), (0.705, 0.5)], ms, mk, '#7a6644', sleeve=0.9)
    arm2(cv, [mb, (0.73, 0.56), (0.795, 0.5)], ms, mk, '#7a6644', sleeve=0.9)
    # the students around a desk calculator (right)
    shp(cv, rect(0.9, 0.65, 1.3, 0.68), '#6a4a2c', bv=0.005, gloss=0.3, sh=0.4, ow=0.003)
    shp(cv, rect(0.9, 0.68, 1.3, 0.78), '#4a3220', bv=0.006, gloss=0.3, sh=0.3, ow=0.003)
    s1n, s1h, s1s = (1.08, 0.47), (1.09, 0.66), 0.52
    bod(cv, s1n, s1h, s1s, 0, arms=([(1.04, 0.56), (1.03, 0.64)], [(1.13, 0.56), (1.12, 0.64)]), cloth='#3a4a6a', skin='#c8906a', head=(1.08, 0.42))
    hd(cv, 1.08, 0.418, 0.045, '#c8906a', d=0, expr='awe', hair='short', hairc='#1a1410', look=(0, 1))
    calc = rrect(1.0, 0.6, 1.16, 0.66, 0.008)
    shp(cv, calc, vgrad('#4a5058', '#22262c', 0.6, 0.66), bv=0.008, gloss=0.5, sh=0.4, ow=0.003)
    cv.over('#d8d8d0', rects([(1.015 + k * 0.015, 0.608, 1.02 + k * 0.015, 0.625) for k in range(9)]) * 0.8)
    shp(cv, ell(1.165, 0.62, 0.014), '#2a2a2e', bv=0.005, gloss=0.5, sh=0.3, ow=0.002)
    shp(cv, line([(1.165, 0.62), (1.19, 0.6)], 0.006), '#8a9098', bv=0.002, gloss=0.5, sh=0.2, ow=0.002)
    s2n, s2h, s2s = (0.95, 0.47), (0.955, 0.68), 0.54
    bod(cv, s2n, s2h, s2s, 1, legs=([(0.96, 0.82), (0.96, 0.96)], [(0.94, 0.82), (0.935, 0.96)]), cloth='#6a4a4a', skin='#e8b898', legc='#3a3a40',
         shoe='#2a1a10', head=(0.952, 0.415), robe=[(0.91, 0.62), (1.0, 0.62), (1.02, 0.84), (0.9, 0.84)], robec='#3a4a3a')
    hd(cv, 0.952, 0.412, 0.046, '#e8b898', d=1, expr='hope', hair='long', hairc='#8a5a2a', look=(1, 0.5))
    nb = rquad(1.0, 0.57, 0.07, 0.05, -10)
    s2b, s2f = shoulders(s2n, s2h, s2s, 1)
    shp(cv, poly(nb), '#2a3a6a', bv=0.004, gloss=0.3, sh=0.35, ow=0.003)
    arm2(cv, [s2f, (0.99, 0.54), (1.0, 0.585)], s2s, '#e8b898', '#6a4a4a', sleeve=0.85)
    s3n, s3h, s3s = (1.21, 0.46), (1.22, 0.68), 0.56
    bod(cv, s3n, s3h, s3s, -1, arms=([(1.25, 0.55), (1.24, 0.62)], [(1.17, 0.4), (1.13, 0.3)]), legs=([(1.23, 0.82), (1.24, 0.96)], [(1.2, 0.82), (1.195, 0.96)]),
         cloth='#4a5a3a', skin='#d0a07c', legc='#3a3a40', shoe='#2a1a10', head=(1.205, 0.4), sleeve=0.85)
    hd(cv, 1.205, 0.398, 0.047, '#d0a07c', d=-1, expr='happy', hair='short', hairc='#7a5a2a', look=(1, -0.6))
    shp(cv, poly(rquad(1.245, 0.62, 0.05, 0.065, 8)), '#7a2a2a', bv=0.004, gloss=0.3, sh=0.35, ow=0.003)
    # grey daylight from the windows over everything
    cv.add('#e8eef4', rmask(0.62, 0.3, 0.8) * 0.06)


def _contact_sheets(keys, prefix, outdir):
    """Contact sheets of all requested scenes from the files on disk (used after retries)."""
    from PIL import Image, ImageDraw
    outs = []
    if MODE == 'splash':
        per = 6
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            sh = Image.new('RGB', (2 * 488 + 8, 3 * 340 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % 2) * 488, 8 + (i // 2) * 340
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[:60], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_splash_%d.png' % (prefix, si // per + 1))
            sh.save(p)
            outs.append(p)
    for o in outs:
        print(o)


if __name__ == '__main__':
    import time
    from sheet import run
    prefix = 'r7_tn_icon' if MODE == 'icon' else 'r7_tn'
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    want = [k for k in sys.argv[1:] if k in ICONS] or list(ICONS.keys())
    keys, retried = want, False
    # other painters share this machine's memory: a scene that hits a MemoryError is simply tried again
    for attempt in range(5):
        errs = run('icons_r7_tn', prefix, keys=keys, procs=int(os.environ.get('TN_PROCS', '6')))
        keys = [k for k, e in errs if 'MemoryError' in e]
        if not keys:
            break
        retried = True
        print('retrying after memory errors:', ' '.join(keys))
        time.sleep(15)
    if retried:
        _contact_sheets(want, prefix, outdir)
