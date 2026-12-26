"""Horizons round 7 "Tapestry", batch TQ - the thread "the Keel" (ships and the sea): painter TQ.

6 technology emblems   fin(cv, 'azure')            (parchment before the Industrial era, a studio field after it)
8 ordinary buildings   fin(cv, 'bronze') / 'steel'  (Canoe House .. Ropewalk bronze; Oceanography and Containerization steel)
4 World Wonders        icon + splash, fin(cv, 'gold', 'gold')
1 National Wonder      icon + splash, fin(cv, 'silver', 'silver')   (Trinity House, the thread's capstone)

Render:   python icons_r7_tq.py                         (all 64 px icons -> out/r7_tq_sheet.png, out/r7_tq_big.png)
          PAINT_MODE=splash python icons_r7_tq.py <ids>  (720 x 480 splashes -> out/r7_tq_splash_N.png)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, person, bez, blade
import kit_scenery as KS

ICON = (MODE == 'icon')
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


def mw(icon, other):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return icon if ICON else other


# ============================================================== geometry helpers
def cr(pts, n=6, closed=False):
    """Catmull-Rom spline through the points."""
    P = list(pts)
    if len(P) < 3:
        return P
    P = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0]] + P + [P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-2])
    return out


def spoly(pts, n=6, soft=0.6):
    return poly(cr(pts, n, True), soft)


def sline(pts, w, n=6, soft=0.6):
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def ellp(cx, cy, rx, ry=None, ang=0.0, n=40, soft=0.6):
    """Ellipse rotated ang degrees clockwise on screen."""
    ry = rx if ry is None else ry
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
        dx, dy = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return poly(pts, soft)


def tf(cx, base, s, d=1, tilt=0.0):
    """Local frame: u along the object (d = +1 faces right), v up; tilt in degrees (positive = nose up)."""
    a = math.radians(tilt)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + d * (u * ca - v * sa) * s, base - (v * ca + u * sa) * s)


def rect2(p, q, soft=0.6):
    """Rectangle from two corner points in any order."""
    return rect(min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]), soft)


def TT(T, pts):
    return [T(u, v) for (u, v) in pts]


def shp(cv, m, col, bv=0.01, gloss=0.2, sh=0.25, ol=0.5, ow=0.006, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow)


def det(cv, m, col, bv=0.004, gloss=0.2, ol=0.0):
    cv.shape(m, col, bevel=bv, gloss=gloss, shadow=0, outline=ol, ow=0.005)


def tex(cv, m, scale=20, amt=0.18, oct=3):
    n = noise(cv.rng, scale, oct)
    cv.img = np.clip(cv.img * (1 + (n[..., None] - 0.5) * 2 * amt * m[..., None]), 0, 1)


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35, ns=5):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, ns, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35, ns=5):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, horizon=horizon, cl=cl, clouds=clouds, ns=ns)


def field(cv, inner, outer, cx=0.5, cy=0.42, r=0.85, grain=0.12):
    """Calm graded backdrop for emblems."""
    cv.fill(rgrad(cx, cy, r, inner, outer, 1.2))
    n = noise(cv.rng, 7, 3)
    cv.img = np.clip(cv.img * (1 - grain / 2 + grain * n[..., None]), 0, 1)


def water(cv, y0, top, bottom, y1=1.0, glint='#ffffff', waves=0.35, mask=None, freq=46):
    m = band(y0, 1.05, 0.8) if mask is None else mask
    cv.over(vgrad(top, bottom, y0, y1), m)
    n = noise(cv.rng, 30, 2)
    yy = np.clip((YN - y0) / max(1e-3, 1 - y0), 0, 1)
    st = (np.sin((yy ** 0.6) * freq + n * 5.0) > 0.72).astype(np.float32)
    st = ndi.gaussian_filter(st, (0.8 * U / 384.0, 5.0 * U / 384.0))
    cv.add(glint, st * m * waves * 0.5)
    return m


def water(cv, y0, top, bottom, y1=1.0, glint='#ffffff', waves=0.35, mask=None, freq=46):  # noqa: F811  (December 2026: the older one above stays as reference)
    noise(cv.rng, 30, 2)
    return KS.free_water(cv, y0, top, bottom, max(y1, 1.0), glint, waves, band(y0, 1.05, 0.8) if mask is None else mask)


def glowdot(cv, x, y, r, col, g=3.0, strength=0.9):
    cv.glow(ell(x, y, r), col, r * g, strength)
    cv.add(lighten(col, 0.6), ell(x, y, r, soft=1.0))


# ============================================================== ships
def rigger(cv, cx, wl, s, d=1, hull='#4a2c18', sail='#f4efe2', masts=((0.27, 0.92), (0.0, 1.0), (-0.26, 0.80)),
           castles=False, cross=None, lateen_mizzen=False, spanker=True, jibs=True, pennant='#b8302a',
           rig='#2a1a10', sh=0.3, wale='#c9a24a', ports=True, tilt=0.0, sails_on=True, sailshade=0.10):
    """Square-rigged ship, side view, bow toward d. wl = waterline y, s = length of the hull."""
    T = tf(cx, wl, s, d, tilt)
    lw = lambda w: max(w * s, mw(0.012, 0.0035))
    spar = darken(hull, 0.15)
    # bowsprit
    cv.shape(line([T(0.42, 0.17), T(0.74, 0.33)], lw(0.022)), spar, bevel=0.004, shadow=0.2, outline=0.5)
    mtops = []
    for (u, hgt) in masts:
        mtops.append((u, hgt))
    # stays (behind)
    if not ICON:
        st = Z()
        for (u, hgt) in masts:
            st = union(st, line([T(u, hgt), T(-0.47 if u < 0 else 0.73, 0.3 if u < 0 else 0.33)], 0.0016 * s / 0.3 + 0.0012, soft=0.8))
        cv.over(rig, st * 0.55)
    # masts
    mm = Z()
    for (u, hgt) in masts:
        mm = union(mm, line([T(u, 0.12), T(u, hgt + 0.03)], lw(0.016)))
    cv.shape(mm, spar, bevel=0.003, shadow=0.15, outline=0.45, ow=0.004)
    # jibs
    fu, fh = masts[0]
    if jibs and sails_on:
        jm = union(poly(TT(T, [(fu + 0.03, 0.80 * fh), (0.70, 0.33), (fu + 0.18, 0.30)])),
                   poly(TT(T, [(fu + 0.04, 0.62 * fh), (0.56, 0.27), (fu + 0.12, 0.26)])))
        cv.shape(jm, darken(sail, 0.05), bevel=mw(0.01, 0.006) * s / 0.5, gloss=0.1, shadow=0.15, outline=0.45, ow=0.004)
    # spanker / lateen mizzen
    mu, mh = masts[-1]
    if sails_on and lateen_mizzen:
        ym = line([T(mu + 0.13, 0.30), T(mu - 0.22, 0.98 * mh)], lw(0.012))
        sm = poly(cr(TT(T, [(mu + 0.12, 0.31), (mu - 0.05, 0.62 * mh), (mu - 0.21, 0.95 * mh), (mu - 0.15, 0.55 * mh), (mu - 0.12, 0.33)]), 4, True))
        cv.shape(sm, darken(sail, 0.04), bevel=mw(0.01, 0.006) * s / 0.5, gloss=0.1, shadow=0.15, outline=0.45, ow=0.004)
        cv.shape(ym, spar, bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    elif sails_on and spanker:
        sm = poly(TT(T, [(mu - 0.01, 0.26), (mu - 0.01, 0.66 * mh), (mu - 0.22, 0.74 * mh), (mu - 0.30, 0.27)]))
        cv.shape(sm, darken(sail, 0.05), bevel=mw(0.01, 0.006) * s / 0.5, gloss=0.1, shadow=0.15, outline=0.45, ow=0.004)
    # square sails
    if sails_on:
        for i, (u, hgt) in enumerate(masts):
            if lateen_mizzen and i == len(masts) - 1:
                continue
            tiers = [(0.24, 0.24 + (hgt - 0.24) * 0.42, 0.32), (0.27 + (hgt - 0.24) * 0.42, 0.27 + (hgt - 0.24) * 0.74, 0.26),
                     (0.30 + (hgt - 0.24) * 0.74, hgt - 0.02, 0.19)]
            if castles:
                tiers = tiers[:2]
                tiers[0] = (0.30, tiers[0][1], 0.36)
            for (v0, v1, wd) in tiers:
                wd *= hgt
                bel = (v1 - v0) * 0.16
                pts = [(u - wd / 2, v1), (u + wd / 2, v1), (u + wd * 0.48, v0), (u + wd * 0.15, v0 - bel), (u - wd * 0.15, v0 - bel), (u - wd * 0.48, v0)]
                smk = poly(cr(TT(T, pts), 4, True))
                cv.shape(smk, sail, bevel=mw(0.016, 0.010) * s / 0.5, depth=0.9, gloss=0.12, shadow=0.18, outline=0.5, ow=0.004)
                # belly shading toward the leech
                cv.mul(smk * np.clip(((XN - T(u, v0)[0]) * d) / max(wd * s, 1e-3) + 0.1, 0, 1), sailshade)
                if cross is not None and (v1 - v0) > 0.1:
                    cxm, cym = T(u, (v0 + v1) / 2 - bel * 0.4)
                    a = wd * s * 0.17
                    cm = union(poly([(cxm - a * 0.35, cym - a), (cxm + a * 0.35, cym - a), (cxm + a * 0.15, cym), (cxm - a * 0.15, cym)]),
                               poly([(cxm - a * 0.35, cym + a), (cxm + a * 0.35, cym + a), (cxm + a * 0.15, cym), (cxm - a * 0.15, cym)]),
                               poly([(cxm - a, cym - a * 0.35), (cxm - a, cym + a * 0.35), (cxm, cym + a * 0.15), (cxm, cym - a * 0.15)]),
                               poly([(cxm + a, cym - a * 0.35), (cxm + a, cym + a * 0.35), (cxm, cym + a * 0.15), (cxm, cym - a * 0.15)]))
                    cv.over(cross, cm * smk * 0.92)
                yd = line([T(u - wd * 0.56, v1 + 0.005), T(u + wd * 0.56, v1 + 0.005)], lw(0.012))
                cv.shape(yd, spar, bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # pennant
    if pennant:
        mu2, mh2 = masts[1] if len(masts) > 1 else masts[0]
        pm = poly(TT(T, [(mu2, mh2 + 0.03), (mu2 - 0.16, mh2 + 0.0), (mu2, mh2 - 0.02)]))
        cv.shape(pm, pennant, bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # hull
    if castles:
        hp = [(-0.50, 0.44), (-0.49, 0.30), (-0.46, 0.10), (-0.38, -0.03), (0.30, -0.03), (0.42, 0.06), (0.50, 0.24), (0.54, 0.35),
              (0.46, 0.35), (0.33, 0.30), (0.31, 0.21), (-0.20, 0.19), (-0.24, 0.36), (-0.36, 0.40)]
    else:
        hp = [(-0.47, 0.24), (-0.48, 0.15), (-0.44, 0.04), (-0.36, -0.03), (0.30, -0.03), (0.43, 0.06), (0.52, 0.19), (0.44, 0.18),
              (0.10, 0.145), (-0.20, 0.16), (-0.34, 0.19)]
    hm = poly(TT(T, hp))
    cv.shape(hm, hull, bevel=mw(0.02, 0.012) * s / 0.5, gloss=0.25, shadow=sh, outline=0.55)
    if wale:
        wm = line(TT(T, [(-0.47, 0.11), (-0.1, 0.075), (0.3, 0.08), (0.48, 0.13)]), max(0.02 * s, mw(0.012, 0.004)))
        cv.over(wale, wm * hm * 0.85)
    if ports and not castles:
        pm = Z()
        n = 7
        for k in range(n):
            u = -0.32 + 0.66 * k / (n - 1)
            pu, pv = T(u, 0.115 - 0.02 * (1 - abs(u) * 2))
            r = max(0.012 * s, mw(0.009, 0.003))
            pm = union(pm, rect(pu - r, pv - r, pu + r, pv + r))
        cv.over('#1a120c', pm * hm * 0.9)
    if castles:
        # castle rails and windows
        cv.mul(poly(TT(T, [(-0.48, 0.42), (-0.24, 0.35), (-0.24, 0.31), (-0.48, 0.38)])), 0.25)
        cv.mul(poly(TT(T, [(0.34, 0.29), (0.53, 0.33), (0.53, 0.30), (0.35, 0.26)])), 0.25)
    return T


def roman_ship(cv, cx, wl, s, d=1, hull='#7a4a2a', sail='#efe2c4', brail='#b89a70', sh=0.3, tilt=0.0):
    """Roman-Egyptian merchantman (corbita): one big square sail, a small artemon, a goose-neck sternpost."""
    T = tf(cx, wl, s, d, tilt)
    lw = lambda w: max(w * s, mw(0.012, 0.0035))
    spar = darken(hull, 0.25)
    # artemon
    cv.shape(line([T(0.36, 0.12), T(0.58, 0.50)], lw(0.02)), spar, bevel=0.003, shadow=0.15, outline=0.45, ow=0.004)
    am = poly(cr(TT(T, [(0.43, 0.47), (0.62, 0.52), (0.60, 0.33), (0.52, 0.31), (0.44, 0.30)]), 4, True))
    cv.shape(am, sail, bevel=mw(0.012, 0.007) * s / 0.5, gloss=0.1, shadow=0.15, outline=0.5, ow=0.004)
    # mast + main sail
    cv.shape(line([T(0.0, 0.1), T(0.0, 0.98)], lw(0.024)), spar, bevel=0.003, shadow=0.15, outline=0.45, ow=0.004)
    pts = [(-0.31, 0.90), (0.0, 0.92), (0.31, 0.90), (0.30, 0.34), (0.12, 0.28), (-0.12, 0.28), (-0.30, 0.34)]
    smk = poly(cr(TT(T, pts), 4, True))
    cv.shape(smk, sail, bevel=mw(0.02, 0.012) * s / 0.5, depth=0.9, gloss=0.12, shadow=0.2, outline=0.5, ow=0.004)
    if s > 0.2 or not ICON:
        bm = Z()
        for k in (-0.2, -0.07, 0.07, 0.2):
            bm = union(bm, line([T(k, 0.9), T(k, 0.3)], max(0.006 * s, mw(0.006, 0.0015))))
        cv.over(brail, bm * smk * 0.6)
    cv.mul(smk * np.clip(((XN - T(0, 0.5)[0]) * d) / (0.3 * s) + 0.2, 0, 1), 0.10)
    yd = line(cr(TT(T, [(-0.36, 0.88), (0.0, 0.925), (0.36, 0.88)]), 4), lw(0.016))
    cv.shape(yd, spar, bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # steering oar
    cv.shape(union(line([T(-0.36, 0.22), T(-0.44, -0.04)], lw(0.016)), ellp(*T(-0.445, -0.03), 0.018 * s + 0.003, 0.05 * s, ang=-15 * d)),
             spar, bevel=0.003, shadow=0.15, outline=0.45, ow=0.004)
    # hull with goose-neck stern
    hp = [(-0.50, 0.36), (-0.53, 0.30), (-0.47, 0.16), (-0.38, 0.02), (-0.28, -0.03), (0.28, -0.03), (0.42, 0.05), (0.50, 0.20),
          (0.46, 0.20), (0.36, 0.15), (0.0, 0.14), (-0.36, 0.17), (-0.44, 0.26), (-0.46, 0.34)]
    hm = poly(cr(TT(T, hp), 3, True))
    cv.shape(hm, hull, bevel=mw(0.02, 0.012) * s / 0.5, gloss=0.25, shadow=sh, outline=0.55)
    cv.over(lighten(hull, 0.3), line(TT(T, [(-0.40, 0.14), (0.0, 0.10), (0.44, 0.14)]), max(0.014 * s, mw(0.01, 0.003))) * hm * 0.8)
    hx, hy = T(-0.505, 0.37)
    cv.shape(ellp(hx, hy, 0.035 * s, 0.022 * s, ang=-20 * d), darken(hull, 0.1), bevel=0.003, shadow=0, outline=0.45, ow=0.004)
    return T


def steam_yacht(cv, cx, wl, s, d=1, smoke=True):
    """Small steam research yacht of about 1900: white hull, clipper bow, one buff funnel, two raked masts."""
    T = tf(cx, wl, s, d)
    lw = lambda w: max(w * s, mw(0.012, 0.003))
    spar = '#5a4030'
    if smoke:
        sx, sy = T(0.0, 0.46)
        K.puff(cv, sx, sy, s * 0.12, 4, '#d8d4cc', drift=(-d * s * 0.12, -s * 0.06), a=0.55)
    mm = union(line([T(0.28, 0.1), T(0.32, 0.78)], lw(0.014)), line([T(-0.28, 0.1), T(-0.25, 0.70)], lw(0.014)),
               line([T(0.48, 0.15), T(0.68, 0.24)], lw(0.012)))
    cv.shape(mm, spar, bevel=0.002, shadow=0.15, outline=0.45, ow=0.003)
    if not ICON:
        cv.over('#3a3a3a', lines([TT(T, [(0.32, 0.78), (0.68, 0.24)]), TT(T, [(0.32, 0.78), (-0.25, 0.70)]), TT(T, [(-0.25, 0.70), (-0.48, 0.14)])], 0.0016, soft=0.8) * 0.6)
    cv.shape(rect2(T(-0.035, 0.17), T(0.035, 0.46)),
             '#d9a95a', bevel=mw(0.008, 0.004), gloss=0.4, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#1a1a1a', rect2(T(-0.035, 0.46), T(0.035, 0.42)))
    dh = poly(TT(T, [(-0.24, 0.12), (0.18, 0.12), (0.18, 0.21), (-0.24, 0.21)]))
    cv.shape(dh, '#b07a48', bevel=mw(0.006, 0.003), gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    hp = [(-0.50, 0.15), (-0.49, 0.08), (-0.42, 0.0), (0.34, -0.02), (0.44, 0.05), (0.52, 0.14), (0.56, 0.19), (0.46, 0.16), (0.0, 0.13), (-0.40, 0.14)]
    hm = poly(cr(TT(T, hp), 3, True))
    cv.shape(hm, '#f4f2ec', bevel=mw(0.014, 0.008) * s / 0.4, gloss=0.35, shadow=0.3, outline=0.55)
    cv.over('#1c1c22', poly(TT(T, [(-0.46, 0.035), (0.40, 0.025), (0.40, -0.03), (-0.46, -0.03)])) * hm)
    cv.over('#c9a24a', line(TT(T, [(-0.48, 0.125), (0.0, 0.11), (0.5, 0.155)]), max(0.008 * s, mw(0.008, 0.0025))) * hm * 0.9)
    return T


# ============================================================== port hardware
CPAL = ['#c8382a', '#2a62b0', '#e0a92a', '#8a949e', '#2f8a4a', '#e06a2a', '#3a4a6a', '#9a2a3a', '#d8d8d0']


def cbox(cv, x0, y0, x1, y1, col, sh=0.25, ol=0.5, ribs=True, ow=None):
    """One container seen from its long side."""
    m = rect(x0, y0, x1, y1, soft=0.6)
    cv.shape(m, col, bevel=min(mw(0.008, 0.004), (y1 - y0) * 0.25), gloss=0.15, shadow=sh, outline=ol, ow=ow or mw(0.006, 0.003))
    if ribs:
        n = max(3, int((x1 - x0) / mw(0.03, 0.010)))
        xs = np.linspace(x0, x1, n + 1)[1:-1]
        rm = rects([(x - (x1 - x0) / n * 0.18, y0 + (y1 - y0) * 0.1, x + (x1 - x0) / n * 0.18, y1 - (y1 - y0) * 0.1) for x in xs], soft=0.6)
        cv.mul(rm * m, 0.18)
    return m


def stack(cv, x0, x1, base, tiers, cw, ch, rng, pal=None, gap=None, jag=True, sh=0.25):
    """Rows of containers from x0 to x1 standing on base, up to `tiers` high."""
    pal = pal or CPAL
    gap = gap if gap is not None else mw(0.008, 0.003)
    x = x0
    while x < x1 - cw * 0.3:
        h = tiers if not jag else int(rng.integers(max(1, tiers - 1), tiers + 1))
        for t in range(h):
            col = pal[int(rng.integers(0, len(pal)))]
            cbox(cv, x, base - (t + 1) * ch + gap / 2, min(x + cw, x1) - gap, base - t * ch - gap / 2, col, sh=sh)
        x += cw


def sts_crane(cv, T, sc, col='#2f6fc4', legh=0.62, gauge=0.32, outreach=0.80, backreach=0.45, apex=1.05,
              trolley=-0.45, load=None, load_v=0.25, load_w=0.26, house='#e8e8e2', sh=0.3, load_h=0.065):
    """Ship-to-shore gantry crane, side view. T(u, v) maps the crane frame (u toward the water < 0, v up) to the picture."""
    W = lambda w: max(w * sc, mw(0.011, 0.0028))
    dk = darken(col, 0.3)
    bv = 0.0
    # stays behind the boom
    st = union(line([T(gauge * 0.5, apex), T(-outreach * 0.97, legh + 0.04)], W(0.010)),
               line([T(gauge * 0.5, apex), T(-outreach * 0.45, legh + 0.04)], W(0.010)),
               line([T(gauge * 0.5, apex), T(gauge + backreach * 0.92, legh + 0.04)], W(0.010)))
    cv.shape(st, dk, bevel=0.0, shadow=0.15 * sh, outline=0.35, ow=0.003)
    # A-frame
    af = union(line([T(-0.02, legh), T(gauge * 0.5, apex)], W(0.028)), line([T(gauge + 0.02, legh), T(gauge * 0.5, apex)], W(0.028)))
    cv.shape(af, col, bevel=W(0.012), gloss=0.3, shadow=0.2 * sh, outline=0.5, ow=0.004)
    # legs + portal
    legs = union(line([T(0, 0.0), T(0, legh + 0.02)], W(0.042)), line([T(gauge, 0.0), T(gauge, legh + 0.02)], W(0.042)),
                 line([T(0, legh * 0.40), T(gauge, legh * 0.40)], W(0.030)),
                 line([T(0, legh * 0.40), T(gauge, legh * 0.95)], W(0.016)), line([T(gauge, legh * 0.40), T(0, legh * 0.95)], W(0.016)))
    cv.shape(legs, col, bevel=W(0.014), gloss=0.3, shadow=sh, outline=0.5, ow=0.004)
    # bogies
    bg = union(rect2(T(-0.06, 0.04), T(0.06, 0.0)), rect2(T(gauge - 0.06, 0.04), T(gauge + 0.06, 0.0)))
    cv.shape(bg, '#3a3a40', bevel=0.003, shadow=0.2, outline=0.5, ow=0.003)
    # boom
    bm = poly(TT(T, [(-outreach, legh + 0.06), (gauge + backreach, legh + 0.06), (gauge + backreach, legh + 0.0), (-outreach * 0.8, legh - 0.005), (-outreach, legh + 0.02)]))
    cv.shape(bm, col, bevel=W(0.012), gloss=0.35, shadow=0.25 * sh, outline=0.55, ow=0.004)
    # machinery house on the backreach
    hm = poly(TT(T, [(gauge + 0.04, legh + 0.06), (gauge + backreach - 0.02, legh + 0.06), (gauge + backreach - 0.02, legh + 0.15), (gauge + 0.04, legh + 0.15)]))
    cv.shape(hm, house, bevel=W(0.01), gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)
    # trolley, cab, cables, load
    tu = trolley
    tm = poly(TT(T, [(tu - 0.05, legh + 0.0), (tu + 0.05, legh + 0.0), (tu + 0.05, legh - 0.06), (tu - 0.05, legh - 0.06)]))
    cv.shape(tm, '#e8e8e2', bevel=W(0.006), gloss=0.3, shadow=0.1, outline=0.5, ow=0.003)
    if load is not None:
        cb = union(line([T(tu - 0.03, legh - 0.05), T(tu - load_w * 0.35, load_v + load_h + 0.01)], W(0.008)),
                   line([T(tu + 0.03, legh - 0.05), T(tu + load_w * 0.35, load_v + load_h + 0.01)], W(0.008)))
        cv.over('#202024', cb * 0.85)
        sx0, sy0 = T(tu - load_w * 0.5, load_v + load_h + 0.02)
        sx1, sy1 = T(tu + load_w * 0.5, load_v + load_h)
        cv.shape(rect(min(sx0, sx1), sy0, max(sx0, sx1), sy1), '#e0b030', bevel=0.003, shadow=0.15, outline=0.5, ow=0.003)
        lx0, ly0 = T(tu - load_w * 0.5, load_v + load_h)
        lx1, ly1 = T(tu + load_w * 0.5, load_v)
        cbox(cv, min(lx0, lx1), ly0, max(lx0, lx1), ly1, load, sh=0.3)


def camel(cv, cx, base, s, d=1, col='#b98a50', load=None, stride=0.0):
    T = tf(cx, base, s, d)
    dk = darken(col, 0.25)
    w = s * 0.055
    legs = lines([TT(T, [(-0.22 - stride, 0.0), (-0.20, 0.25), (-0.20, 0.46)]), TT(T, [(0.17 + stride, 0.0), (0.16, 0.25), (0.15, 0.46)])], w)
    cv.shape(legs, dk, bevel=0.003, shadow=0.25, outline=0.5, ow=0.004)
    neck = sline(TT(T, [(0.20, 0.56), (0.34, 0.52), (0.42, 0.62), (0.45, 0.78)]), s * 0.085)
    head = ellp(*T(0.50, 0.80), s * 0.085, s * 0.04, ang=-12 * d)
    body = union(ellp(*T(-0.02, 0.56), s * 0.27, s * 0.12), ellp(*T(-0.04, 0.68), s * 0.13, s * 0.10), neck, head,
                 sline(TT(T, [(-0.28, 0.58), (-0.33, 0.48), (-0.32, 0.40)]), s * 0.025))
    legs2 = lines([TT(T, [(-0.12 + stride, 0.0), (-0.13, 0.25), (-0.12, 0.46)]), TT(T, [(0.24 - stride, 0.0), (0.24, 0.25), (0.21, 0.46)])], w)
    cv.shape(union(body, legs2), col, bevel=max(0.004, s * 0.04), gloss=0.2, shadow=0.25, outline=0.5, ow=0.004)
    if load:
        for (u, c) in ((-0.20, load[0]), (0.12, load[1 % len(load)])):
            cv.shape(ellp(*T(u, 0.60), s * 0.09, s * 0.075), c, bevel=max(0.003, s * 0.03), gloss=0.15, shadow=0.15, outline=0.5, ow=0.004)
        cv.shape(rect2(T(-0.24, 0.73), T(0.16, 0.69)), '#9a3a2a', bevel=0.002, shadow=0, outline=0.4, ow=0.003)


def porter(cv, cx, base, s, d=1, shirt='#f0e6d0', skin='#8a5a3a', sack='#d8c8a0', stride=0.25):
    person(cv, cx, base, s, d, shirt=shirt, pants=skin, skin=skin, hair='#1a1410', arm=(150, 20), arm2=15, stride=stride, sh=0.25)
    cv.shape(ellp(cx + d * s * 0.05, base - s * 0.96, s * 0.15, s * 0.08, ang=-10 * d), sack, bevel=max(0.003, s * 0.04), gloss=0.15, shadow=0.2, outline=0.5, ow=0.004)


# ============================================================== TECHNOLOGIES (emblems, azure)
@reg
def hz_tech_outrigger_canoes():
    cv = Canvas(7101)
    K.parchment(cv, '#e8d6a6')
    # turquoise sea below a soft wavy line
    sea = poly([(XMIN - 0.1, 0.70)] + [(x, 0.68 + 0.012 * math.sin(x * 19)) for x in np.linspace(XMIN, XMAX, 40)] + [(XMAX + 0.1, 0.70), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)], soft=1.2)
    water(cv, 0.68, '#5ad0c8', '#1a8a9a', glint='#e8fff8', waves=0.45, mask=sea)
    # crab-claw sail (behind the near gunwale)
    sail_pts = [(0.53, 0.66), (0.34, 0.42), (0.19, 0.14), (0.33, 0.20), (0.49, 0.27), (0.66, 0.22), (0.83, 0.12), (0.74, 0.40)]
    sm = poly(cr(sail_pts, 5, True))
    shp(cv, sm, '#ecc85a', bv=0.03, gloss=0.15, sh=0.3, ol=0.6, ow=0.012)
    hatch = ((np.sin((XN + YN) * 70) > 0.55) | (np.sin((XN - YN) * 70) > 0.55)).astype(np.float32)
    cv.mul(blur(hatch, 0.002) * sm, 0.10)
    cv.mul(sm * np.clip((XN - 0.45) * 2.0, 0, 1), 0.16)
    spars = union(sline([(0.53, 0.67), (0.35, 0.43), (0.18, 0.13)], 0.022), sline([(0.53, 0.67), (0.73, 0.41), (0.84, 0.11)], 0.022))
    shp(cv, spars, '#7a4a24', bv=0.008, gloss=0.35, sh=0.2, ol=0.6, ow=0.008)
    # booms to the float (drawn first, the hull covers their inboard ends)
    booms = lines([[(0.34, 0.66), (0.36, 0.86)], [(0.66, 0.71), (0.68, 0.89)]], 0.024)
    shp(cv, booms, '#9a6a3a', bv=0.008, gloss=0.3, sh=0.25, ol=0.6, ow=0.008)
    # float
    fm = poly(cr([(0.24, 0.855), (0.50, 0.865), (0.80, 0.885), (0.86, 0.893), (0.80, 0.905), (0.50, 0.893), (0.26, 0.875)], 4, True))
    shp(cv, fm, '#efe2c2', bv=0.014, gloss=0.35, sh=0.3, ol=0.6, ow=0.009)
    struts = lines([[(0.36, 0.84), (0.36, 0.875)], [(0.68, 0.866), (0.68, 0.897)]], 0.016)
    shp(cv, struts, '#7a4a24', bv=0.004, sh=0.1, ol=0.5, ow=0.006)
    # hull: slim dugout in three-quarter view, bow to the right and nearer
    hm = poly(cr([(0.10, 0.55), (0.20, 0.62), (0.45, 0.665), (0.75, 0.70), (0.92, 0.66), (0.86, 0.73), (0.70, 0.775), (0.42, 0.75), (0.20, 0.68)], 5, True))
    shp(cv, hm, '#8a5428', bv=0.03, gloss=0.35, sh=0.35, ol=0.65, ow=0.012)
    inner = poly(cr([(0.16, 0.6), (0.45, 0.668), (0.80, 0.70), (0.45, 0.685), (0.20, 0.625)], 4, True))
    cv.over('#3a200e', inner * 0.85)
    cv.over('#c08a50', line(cr([(0.12, 0.575), (0.45, 0.67), (0.88, 0.675)], 4), 0.008) * hm * 0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_monsoon_sailing():
    cv = Canvas(7102)
    field(cv, '#1e4f9a', '#0a1d48', 0.42, 0.5, 0.9, 0.10)
    n = noise(cv.rng, 18, 2)
    cv.add('#3a78c8', np.clip((np.sin(YN * 90 + n * 6) - 0.75) * 3, 0, 1) * 0.18)
    # green coast on the right
    cm = spoly([(0.78, -0.05), (0.84, 0.18), (0.76, 0.36), (0.80, 0.50), (0.74, 0.66), (0.82, 0.84), (0.80, 1.05), (1.4, 1.05), (1.4, -0.05)], 5)
    cv.shape(dilate_soft(cm, 0.018), '#e8d090', bevel=0.0, shadow=0.3, outline=0.0)
    shp(cv, cm, '#3f9a4a', bv=0.03, gloss=0.2, sh=0.0, ol=0.5, ow=0.008)
    tex(cv, cm, 16, 0.18)
    # the wind arrow: a tapering white sweep from the lower left toward the coast
    path = bez((0.04, 0.80), (0.30, 0.30), (0.66, 0.46), 30)
    am = blade(path, 0.03, 0.10)
    hx, hy = path[-1]
    head = poly([(hx - 0.04, hy - 0.115), (hx + 0.12, hy + 0.035), (hx - 0.05, hy + 0.115)])
    arrow = union(am, head)
    cv.glow(arrow, '#bfe0ff', 0.02, 0.35)
    shp(cv, arrow, '#f6f8fc', bv=0.025, gloss=0.4, sh=0.35, ol=0.45, ow=0.01)
    # the ship riding on the wind
    roman_ship(cv, 0.40, 0.475, 0.36, d=1, hull='#6a3c1c', sail='#f0d48a', brail='#a07a40', sh=0.35)
    return fin(cv, 'azure')


def dilate_soft(m, r):
    return np.clip(ndi.grey_dilation(m, size=(max(1, int(r * U)), max(1, int(r * U)))), 0, 1)


@reg
def hz_tech_lateen_sail():
    cv = Canvas(7103)
    field(cv, '#8fbbe6', '#2a5a9a', 0.45, 0.38, 0.85, 0.10)
    water(cv, 0.86, '#2a5a8a', '#123a6a', waves=0.3)
    # mast (behind the sail)
    shp(cv, line([(0.57, 0.88), (0.54, 0.36)], 0.026), '#4a2a14', bv=0.008, gloss=0.35, sh=0.25, ol=0.6, ow=0.008)
    # the sail, filled with wind: tack forward-low (right), peak aft-high (left), clew aft-low
    pts = [(0.86, 0.70), (0.52, 0.42), (0.13, 0.11), (0.10, 0.36), (0.16, 0.60), (0.26, 0.79), (0.56, 0.80)]
    sm = poly(cr(pts, 6, True))
    shp(cv, sm, '#f4ead2', bv=0.05, gloss=0.18, sh=0.35, ol=0.6, ow=0.012, depth=1.1)
    # belly shading + seams
    cv.mul(sm * np.clip(1 - np.sqrt((XN - 0.36) ** 2 + (YN - 0.52) ** 2) / 0.32, 0, 1), 0.12)
    sem = lines([cr([(0.20 + k, 0.22 + k * 0.6), (0.22 + k * 1.1, 0.50), (0.30 + k * 1.2, 0.78)], 4) for k in (0.06, 0.16, 0.27, 0.40)], 0.006)
    cv.mul(sem * sm, 0.16)
    # yard: long slanting spar along the top edge
    shp(cv, line([(0.90, 0.73), (0.10, 0.085)], 0.03), '#4a2a14', bv=0.01, gloss=0.4, sh=0.3, ol=0.6, ow=0.009)
    # hull of the dhow
    hm = poly(cr([(0.10, 0.84), (0.22, 0.80), (0.70, 0.80), (0.94, 0.74), (0.86, 0.87), (0.70, 0.93), (0.26, 0.93), (0.14, 0.89)], 4, True))
    shp(cv, hm, '#6a3a1a', bv=0.02, gloss=0.3, sh=0.3, ol=0.6, ow=0.01)
    cv.over('#c9a050', line([(0.16, 0.835), (0.70, 0.83), (0.90, 0.77)], 0.008) * hm * 0.8)
    return fin(cv, 'azure')


@reg
def hz_tech_full_rigged_ships():
    cv = Canvas(7104)
    K.parchment(cv, '#efdca2')
    cv.add('#fff4c8', np.clip(1 - np.sqrt((XN - 0.5) ** 2 + (YN - 0.4) ** 2) / 0.45, 0, 1) * 0.3)
    water(cv, 0.83, '#5a6a6a', '#2a3434', glint='#f0e0b0', waves=0.35)
    rigger(cv, 0.47, 0.86, 0.72, d=1, hull='#3a2214', sail='#f8f4ea', masts=((0.25, 0.92), (-0.02, 1.0), (-0.28, 0.82)),
           pennant='#8a2a1a', wale='#a8823a', sh=0.35, sailshade=0.12)
    return fin(cv, 'azure')


@reg
def hz_tech_oceanography():
    cv = Canvas(7105)
    K.interior(cv, '#1a2333', '#3d4f6c', 0.5, 0.4)
    # the column of sea
    top = [(0.22, 0.30)] + [(x, 0.30 + 0.018 * math.sin((x - 0.22) * 26)) for x in np.linspace(0.22, 0.78, 16)] + [(0.78, 0.30)]
    colm = union(poly(top + [(0.78, 0.86), (0.22, 0.86)]), rrect(0.22, 0.6, 0.78, 0.93, 0.05))
    shp(cv, colm, vgrad('#2a74c0', '#06122e', 0.28, 0.93), bv=0.03, gloss=0.25, sh=0.4, ol=0.6, ow=0.01)
    # light shafts and bubbles inside
    cv.add('#7fc0ff', colm * np.clip(1 - (YN - 0.3) / 0.35, 0, 1) * 0.18 * (np.sin(XN * 40) > 0.3))
    cv.over('#e8f6ff', sline(top[1:-1], 0.016) * 0.9)
    # sounding line
    shp(cv, line([(0.5, 0.04), (0.5, 0.60)], 0.014), '#efe6d0', bv=0.003, sh=0.25, ol=0.5, ow=0.005)
    # the curling current
    cpts = cr([(0.08, 0.53), (0.26, 0.50), (0.40, 0.44), (0.44, 0.36), (0.37, 0.33), (0.31, 0.38), (0.36, 0.47), (0.56, 0.51), (0.74, 0.49)], 6)
    cm = line(cpts, 0.032)
    ex, ey = cpts[-1]
    cm = union(cm, poly([(ex - 0.02, ey - 0.07), (ex + 0.13, ey - 0.005), (ex - 0.015, ey + 0.065)]))
    shp(cv, cm, '#f6fbff', bv=0.012, gloss=0.4, sh=0.35, ol=0.5, ow=0.008)
    # brass sounding lead (tapered, with eye)
    shp(cv, ring(0.5, 0.585, 0.022, 0.022, 0.012), '#c89a3a', bv=0.004, gloss=0.5, sh=0.2, ol=0.5, ow=0.005)
    lm = poly(cr([(0.465, 0.61), (0.535, 0.61), (0.56, 0.80), (0.555, 0.83), (0.445, 0.83), (0.44, 0.80)], 3, True))
    shp(cv, lm, hgrad('#ffe08a', '#9a6a1a', 0.44, 0.56), bv=0.025, gloss=0.6, sh=0.4, ol=0.6, ow=0.009)
    cv.add('#fff6d0', rect(0.468, 0.63, 0.478, 0.80) * 0.5)
    return fin(cv, 'azure')


@reg
def hz_tech_containerization():
    cv = Canvas(7106)
    K.interior(cv, '#262b33', '#6a7480', 0.5, 0.45)
    # cables from the hook block to the spreader corners
    hb = (0.50, 0.10)
    sp = [(0.13, 0.42), (0.62, 0.50), (0.87, 0.425), (0.38, 0.355)]
    cab = lines([[hb, (0.20, 0.395)], [hb, (0.62, 0.465)], [hb, (0.82, 0.40)], [hb, (0.40, 0.345)]], 0.011)
    shp(cv, cab, '#e8ecf0', bv=0.002, sh=0.25, ol=0.5, ow=0.005)
    shp(cv, rrect(0.45, 0.05, 0.55, 0.13, 0.015), '#8a949e', bv=0.012, gloss=0.5, sh=0.3, ol=0.6, ow=0.008)
    # the container: long side front-left, door end right
    front = poly([(0.10, 0.45), (0.62, 0.53), (0.62, 0.84), (0.10, 0.75)])
    end = poly([(0.62, 0.53), (0.89, 0.455), (0.89, 0.745), (0.62, 0.84)])
    topf = poly([(0.10, 0.45), (0.37, 0.385), (0.89, 0.455), (0.62, 0.53)])
    shp(cv, union(front, end, topf), '#e8781e', bv=0.0, gloss=0.0, sh=0.45, ol=0.7, ow=0.012)
    cv.over(vgrad('#f39a3a', '#c85a10', 0.45, 0.84), front)
    cv.over(vgrad('#d06614', '#9a420a', 0.45, 0.84), end)
    cv.over('#ffb060', topf)
    # ribs on the long side
    rb = Z()
    for k in range(1, 12):
        t = k / 12.0
        x = 0.10 + 0.52 * t
        y0 = 0.45 + 0.08 * t
        rb = union(rb, line([(x, y0 + 0.015), (x, y0 + 0.285)], 0.010, soft=0.8))
    cv.mul(rb * front, 0.30)
    cv.add('#ffffff', shift(rb, -0.008, 0) * front * (1 - rb) * 0.12)
    # door end: two doors with locking bars
    cv.over('#7a3408', line([(0.755, 0.495), (0.755, 0.79)], 0.008) * end * 0.8)
    bars = lines([[(x, 0.50 + (0.89 - x) * 0.2), (x, 0.79 - (x - 0.62) * 0.15)] for x in (0.67, 0.72, 0.79, 0.84)], 0.007)
    cv.over('#e8e0d8', bars * end * 0.85)
    # corner castings
    cc = rects([(x - 0.022, y - 0.02, x + 0.022, y + 0.02) for (x, y) in [(0.115, 0.462), (0.115, 0.735), (0.605, 0.54), (0.605, 0.82), (0.875, 0.468), (0.875, 0.73)]])
    shp(cv, cc, '#5a2a0a', bv=0.004, gloss=0.3, sh=0.0, ol=0.4, ow=0.005)
    # spreader frame sitting on the roof
    spm = sub(poly(sp), poly([(0.20, 0.42), (0.62, 0.485), (0.80, 0.425), (0.39, 0.37)]))
    shp(cv, spm, '#9aa4ae', bv=0.008, gloss=0.5, sh=0.3, ol=0.6, ow=0.008)
    cv.over('#f0c030', lines([[(0.13, 0.42), (0.20, 0.42)], [(0.87, 0.425), (0.80, 0.425)]], 0.012) * 0.9)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
@reg
def hz_canoe_house():
    cv = Canvas(7201)
    K.sky(cv, 'day', horizon=0.62, clouds=0.3)
    water(cv, 0.60, '#5ccfd0', '#1a8aa8', glint='#ffffff', waves=0.4)
    sand = poly([(XMIN - 0.1, 0.74)] + [(x, 0.72 + 0.02 * math.sin(x * 7 + 1)) for x in np.linspace(XMIN, XMAX, 30)] + [(XMAX + 0.1, 0.74), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)], soft=1.2)
    cv.over(vgrad('#fbf4de', '#e0d0a8', 0.72, 1.0), sand)
    tex(cv, sand, 30, 0.08)
    # palm at the left edge
    K.tree(cv, 0.13, 0.80, 0.40, 'palm', leaf='#3a8a3c', trunk='#8a6a4a')
    # dark interior of the shed
    cv.over('#2a1a0e', rect(0.18, 0.50, 0.84, 0.83) * 0.92)
    # canoe inside, bow poking out to the right
    hm = poly(cr([(0.26, 0.74), (0.60, 0.76), (0.86, 0.75), (0.94, 0.68), (0.92, 0.76), (0.84, 0.82), (0.50, 0.835), (0.28, 0.80)], 4, True))
    shp(cv, hm, '#9a5a2a', bv=0.02, gloss=0.35, sh=0.35, ol=0.6, ow=0.01)
    cv.over('#d8a868', line([(0.30, 0.76), (0.86, 0.765), (0.93, 0.70)], 0.008) * hm * 0.7)
    # outrigger float in front
    shp(cv, line([(0.40, 0.86), (0.84, 0.865)], 0.026), '#efe2c2', bv=0.008, gloss=0.3, sh=0.3, ol=0.6, ow=0.008)
    shp(cv, lines([[(0.52, 0.80), (0.52, 0.86)], [(0.74, 0.80), (0.74, 0.86)]], 0.014), '#7a4a24', bv=0.003, sh=0.1, ol=0.5, ow=0.005)
    # posts
    posts = rects([(x - 0.016, 0.50, x + 0.016, 0.84) for x in (0.20, 0.38, 0.62, 0.82)])
    shp(cv, posts, '#7a4a28', bv=0.008, gloss=0.25, sh=0.3, ol=0.6, ow=0.008)
    # steep thatched roof, long eave line
    rm = poly([(0.10, 0.54), (0.30, 0.18), (0.70, 0.18), (0.92, 0.54)])
    rm = union(rm, poly([(0.08, 0.53), (0.94, 0.53), (0.92, 0.57), (0.10, 0.57)]))
    shp(cv, rm, '#d8b25a', bv=0.03, gloss=0.15, sh=0.4, ol=0.6, ow=0.012)
    st = (np.sin(XN * 140 + noise(cv.rng, 20, 2) * 6) > 0.2).astype(np.float32)
    cv.mul(blur(st, 0.002) * rm * np.clip((YN - 0.2) * 3, 0, 1), 0.18)
    cv.over('#8a6a2a', line([(0.29, 0.185), (0.71, 0.185)], 0.02) * 0.9)
    cv.mul(band(0.30, 0.31) * rm, 0.25)
    cv.mul(band(0.43, 0.44) * rm, 0.25)
    return fin(cv, 'bronze')


@reg
def hz_spice_emporium():
    cv = Canvas(7202)
    K.sky(cv, 'noon', horizon=0.56, clouds=0.25)
    water(cv, 0.56, '#3a8ac0', '#1a4a80', waves=0.4)
    # quay
    qm = poly([(XMIN - 0.1, 0.70), (0.30, 0.66), (XMAX + 0.1, 0.66), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    shp(cv, qm, vgrad('#d8b880', '#a07a48', 0.66, 1.0), bv=0.01, gloss=0.1, sh=0.3, ol=0.4)
    tex(cv, qm, 22, 0.12)
    # small sailing ship moored beyond, left
    X.sailship(cv, 0.18, 0.64, 0.30, hull='#5a3a22', sail='#efe2c4', flag='#b8302a')
    # warehouse
    wm = rect(0.36, 0.34, 0.92, 0.68)
    shp(cv, wm, '#d89a48', bv=0.012, gloss=0.15, sh=0.35, ol=0.55)
    tex(cv, wm, 18, 0.12)
    shp(cv, rect(0.34, 0.31, 0.94, 0.355), '#b8783a', bv=0.008, gloss=0.2, sh=0.2, ol=0.55)
    doors = Z()
    for x in (0.45, 0.64, 0.83):
        doors = union(doors, union(rect(x - 0.055, 0.50, x + 0.055, 0.68), ell(x, 0.50, 0.055)))
    cv.shape(doors, '#2a1a10', bevel=0.01, depth=-1.0, gloss=0.0, shadow=0.0, outline=0.4)
    cv.shape(rects([(0.40, 0.385, 0.48, 0.43), (0.60, 0.385, 0.68, 0.43), (0.79, 0.385, 0.87, 0.43)]), '#3a2414', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    # awning
    aw = poly([(0.38, 0.47), (0.90, 0.47), (0.93, 0.52), (0.35, 0.52)])
    shp(cv, aw, '#b8302a', bv=0.006, gloss=0.2, sh=0.3, ol=0.5)
    cv.over('#f2e2c0', rects([(x, 0.47, x + 0.035, 0.52) for x in np.arange(0.38, 0.9, 0.07)]) * aw * 0.85)
    # open sacks in front
    for (x, fill, sackc, s) in ((0.24, '#c83a1e', '#d8c49a', 0.20), (0.76, '#e8b81e', '#cdb88a', 0.20), (0.50, '#1c1a18', '#d2be92', 0.23)):
        b = 0.95
        sk = poly(cr([(x - s * 0.52, b), (x - s * 0.58, b - s * 0.35), (x - s * 0.5, b - s * 0.62), (x + s * 0.5, b - s * 0.62), (x + s * 0.58, b - s * 0.35), (x + s * 0.52, b)], 4, True))
        shp(cv, sk, sackc, bv=0.03, gloss=0.15, sh=0.4, ol=0.6, ow=0.01)
        mound = union(ell(x, b - s * 0.62, s * 0.50, s * 0.15), ell(x, b - s * 0.68, s * 0.34, s * 0.16))
        shp(cv, mound, fill, bv=0.02, gloss=0.3, sh=0.1, ol=0.55, ow=0.008)
        grain = (noise(cv.rng, 120, 1) > 0.6).astype(np.float32)
        cv.mul(blur(grain, 0.001) * mound, 0.25)
        cv.add('#ffffff', blur(grain, 0.001) * mound * 0.12)
        shp(cv, ring(x, b - s * 0.60, s * 0.52, s * 0.13, 0.022), lighten(sackc, 0.1), bv=0.006, gloss=0.2, sh=0.0, ol=0.45, ow=0.006)
    return fin(cv, 'bronze')


def kneeler(cv, x, floor, s, d=1, shirt='#f2ece0', trousers='#3a4a6a', skin='#c8946a', hair='#3a2a1c'):
    """A sailmaker kneeling on the floor, bent forward, sewing; d = +1 faces left."""
    T = tf(x, floor, s, d)
    leg = union(sline(TT(T, [(0.30, 0.03), (0.08, 0.035), (0.02, 0.06)]), s * 0.11), sline(TT(T, [(0.02, 0.07), (0.12, 0.24), (0.20, 0.30)]), s * 0.13))
    shp(cv, leg, trousers, bv=max(0.003, s * 0.04), gloss=0.15, sh=0.3, ol=0.55, ow=0.005)
    torso = sline(TT(T, [(0.20, 0.30), (0.10, 0.46), (-0.04, 0.55)]), s * 0.17)
    shp(cv, torso, shirt, bv=max(0.003, s * 0.05), gloss=0.2, sh=0.2, ol=0.55, ow=0.005)
    arm = sline(TT(T, [(-0.02, 0.53), (-0.14, 0.36), (-0.24, 0.14)]), s * 0.075)
    shp(cv, arm, shirt, bv=max(0.003, s * 0.03), gloss=0.2, sh=0.15, ol=0.55, ow=0.005)
    hx, hy = T(-0.25, 0.12)
    shp(cv, ell(hx, hy, s * 0.04), skin, bv=0.003, sh=0.1, ol=0.45, ow=0.004)
    hx2, hy2 = T(-0.12, 0.63)
    shp(cv, ell(hx2, hy2, s * 0.085), skin, bv=max(0.003, s * 0.04), gloss=0.2, sh=0.15, ol=0.55, ow=0.005)
    det(cv, ell(hx2 + d * s * 0.03, hy2 - s * 0.04, s * 0.075, s * 0.05) * band(-1, hy2 - s * 0.005), hair, bv=0.003)
    return T


@reg
def hz_sail_loft():
    cv = Canvas(7203)
    vx, vy = 0.5, 0.40
    cv.fill(vgrad('#6a4420', '#3a2410', 0.0, 1.0))
    # back gable wall with a bright window
    back = poly([(0.40, 0.48), (0.40, 0.36), (0.5, 0.29), (0.60, 0.36), (0.60, 0.48)])
    cv.over('#8a5a2a', back)
    cv.over('#fff2c8', rect(0.475, 0.36, 0.525, 0.43))
    cv.glow(rect(0.475, 0.36, 0.525, 0.43), '#ffe8a0', 0.04, 0.5)
    # roof planes, rafters converging
    lroof = poly([(XMIN - 0.1, -0.05), (0.40, 0.36), (0.5, 0.29), (0.5, -0.1)])
    rroof = poly([(XMAX + 0.1, -0.05), (0.60, 0.36), (0.5, 0.29), (0.5, -0.1)])
    cv.over(vgrad('#a8743a', '#6a4220', 0.0, 0.4), lroof)
    cv.over(vgrad('#8a5a2a', '#5a3818', 0.0, 0.4), rroof)
    raft = Z()
    for t in np.linspace(0.0, 1.0, 7):
        z = 0.3 + t * 2.2
        k = 1.0 / z
        raft = union(raft, line([(0.5 - 0.62 * k * 1.6, 0.40 - 0.62 * k * 1.15 + 0.05), (0.5, 0.40 - 0.6 * k * 1.7)], mw(0.022, 0.008) * k * 1.6))
        raft = union(raft, line([(0.5 + 0.62 * k * 1.6, 0.40 - 0.62 * k * 1.15 + 0.05), (0.5, 0.40 - 0.6 * k * 1.7)], mw(0.022, 0.008) * k * 1.6))
    cv.shape(raft * (YN < 0.48), '#5a3414', bevel=0.004, shadow=0.25, outline=0.4, ow=0.004)
    # dormer windows in the left roof plane: bright slanting squares
    for (x0, y0, w, h) in ((0.04, 0.10, 0.12, 0.14), (0.22, 0.22, 0.08, 0.09), (0.33, 0.30, 0.045, 0.05)) + (((-0.20, -0.02, 0.16, 0.18),) if WIDE else ()):
        wm = poly([(x0, y0), (x0 + w, y0 + h * 0.45), (x0 + w, y0 + h * 1.25), (x0, y0 + h)])
        shp(cv, wm, '#fff4cc', bv=0.004, gloss=0.3, sh=0.0, ol=0.6, ow=0.006)
        cv.glow(wm, '#ffe090', 0.05, 0.5)
        cv.add('#ffe8b0', poly([(x0, y0 + h), (x0 + w, y0 + h * 1.25), (x0 + w * 2.6 + 0.2, 0.95), (x0 + w * 0.8 + 0.1, 0.95)]) * 0.10)
    # walls at the sides (kneewalls)
    cv.over('#5a3818', poly([(XMIN - 0.1, 0.56), (0.40, 0.48), (0.40, 0.50), (XMIN - 0.1, 0.62)]))
    cv.over('#4a2c12', poly([(XMAX + 0.1, 0.56), (0.60, 0.48), (0.60, 0.50), (XMAX + 0.1, 0.62)]))
    # floor boards
    fl = poly([(XMIN - 0.1, 0.62), (0.40, 0.50), (0.60, 0.50), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    cv.over(vgrad('#b07a40', '#d8a868', 0.5, 1.0), fl)
    bl = Z()
    for xb in np.linspace(-1.6, 2.6, 26):
        bl = union(bl, line([(0.5 + (xb - 0.5) * 0.1, 0.50), (xb, 1.05)], mw(0.006, 0.0025)))
    cv.mul(bl * fl, 0.25)
    # the great sail spread on the floor
    corners = [(0.04, 0.93), (0.30, 0.57), (0.60, 0.59), (0.80, 0.95)]
    sm = poly(cr(corners + [(0.42, 0.97)], 4, True))
    sm = poly(corners)
    shp(cv, sm, vgrad('#efe2c4', '#fbf4e2', 0.57, 0.95), bv=0.006, gloss=0.1, sh=0.4, ol=0.5, ow=0.008)
    se = Z()
    for t in np.linspace(0.1, 0.9, 8):
        se = union(se, line([(0.30 + 0.30 * t, 0.57 + 0.02 * t), (0.04 + 0.76 * t, 0.93 + 0.02 * t)], mw(0.008, 0.0025)))
    cv.mul(se * sm, 0.16)
    # bolt-rope round the edge and brass cringles at the corners
    br = lines([corners + [corners[0]]], mw(0.014, 0.006))
    shp(cv, br, '#8a6a3a', bv=0.003, gloss=0.3, sh=0.1, ol=0.45, ow=0.004)
    shp(cv, union(*[ring(x, y, 0.02, 0.014, 0.010) for (x, y) in corners]), '#d8b050', bv=0.003, gloss=0.6, sh=0.1, ol=0.5, ow=0.004)
    # a sailmaker kneeling on the sail, sewing along a seam
    kneeler(cv, 0.66, 0.86, 0.52, d=1, shirt='#3a5a8a', trousers='#5a4030', skin='#d09a70', hair='#4a2e18')
    cv.over('#f8f2e4', line([(0.47, 0.81), (0.50, 0.785), (0.53, 0.80)], mw(0.007, 0.002)) * 0.9)
    # a palm and spare twine on the floor
    shp(cv, ell(0.88, 0.80, 0.045, 0.022), '#c8a060', bv=0.006, gloss=0.3, sh=0.3, ol=0.5)
    shp(cv, ring(0.88, 0.79, 0.03, 0.014, 0.012), '#e8dcc0', bv=0.003, gloss=0.3, sh=0.1, ol=0.45)
    return fin(cv, 'bronze')


@reg
def hz_ropewalk():
    cv = Canvas(7204)
    K.sky(cv, 'storm', horizon=0.62, clouds=0.4)
    cv.img = np.clip(cv.img * 1.12 + 0.04, 0, 1)
    K.land(cv, '#6a7a4a', horizon=0.60, haze_col='#aab2bc', haze=0.5)
    vx, vy = 0.96, 0.53
    # long low shed receding to the right
    near_x, near_top, near_bot, roof_top = 0.04, 0.34, 0.70, 0.26
    k = lambda y: (y - vy)
    wall = poly([(near_x, near_top), (vx - 0.02, vy - 0.035), (vx - 0.02, vy + 0.03), (near_x, near_bot)])
    roof = poly([(near_x - 0.03, roof_top), (vx - 0.02, vy - 0.06), (vx - 0.02, vy - 0.035), (near_x - 0.02, near_top + 0.012)])
    shp(cv, roof, '#4f5764', bv=0.01, gloss=0.25, sh=0.3, ol=0.6, ow=0.01)
    shp(cv, wall, '#b2563a', bv=0.006, gloss=0.1, sh=0.4, ol=0.6, ow=0.01)
    # bricks: courses converging
    cb = Z()
    for t in np.linspace(0.08, 0.92, 10):
        cb = union(cb, line([(near_x, near_top + (near_bot - near_top) * t), (vx, vy - 0.035 + 0.065 * t)], mw(0.004, 0.0015)))
    cv.mul(cb * wall, 0.22)
    # windows getting smaller into the distance
    wm = Z()
    x = near_x + 0.07
    sc = 1.0
    while x < vx - 0.06:
        f = (vx - x) / (vx - near_x)
        top = vy - 0.035 + (near_top - vy + 0.035) * f
        bot = vy + 0.03 + (near_bot - vy - 0.03) * f
        h = bot - top
        ww = 0.05 * f + 0.004
        wm = union(wm, rect(x, top + h * 0.30, x + ww, top + h * 0.62))
        x += 0.11 * f + 0.022
    cv.shape(wm, '#2a2a34', bevel=0.003, depth=-1, shadow=0, outline=0.4, ow=0.004)
    cv.add('#c0c8d8', shift(wm, 0.004, -0.004) * wm * 0.15)
    # near end gable
    gm = poly([(near_x - 0.08, near_bot + 0.01), (near_x - 0.08, near_top), (near_x - 0.03, roof_top - 0.03), (near_x, near_top), (near_x, near_bot)])
    shp(cv, gm, '#9a4630', bv=0.006, gloss=0.1, sh=0.3, ol=0.6, ow=0.008)
    if WIDE:
        K.tree(cv, -0.16, 0.66, 0.22, 'round', leaf='#4a6a3a')
    # the coil of tarred rope in front
    cx, cy, rx, ry = 0.63, 0.80, 0.27, 0.105
    coil = Z()
    for kk in (2, 1, 0):
        yk = cy + kk * 0.032
        m = ring(cx, yk, rx, ry, 0.05)
        shp(cv, m * band(yk - 0.02, 2), '#4a2e1a', bv=0.02, gloss=0.3, sh=0.4 if kk == 2 else 0.15, ol=0.6, ow=0.008)
        coil = union(coil, m * band(yk - 0.02, 2))
    for r in (1.0, 0.78, 0.56, 0.34):
        m = ring(cx, cy, rx * r, ry * r, 0.05 * (0.6 + 0.4 * r))
        shp(cv, m, '#5a3a22', bv=0.02, gloss=0.35, sh=0.2, ol=0.6, ow=0.008)
        coil = union(coil, m)
    shp(cv, ell(cx, cy, rx * 0.16, ry * 0.16), '#2a180c', bv=0.004, depth=-1, sh=0, ol=0.4)
    tw = (np.sin((XN * 1.0 + YN * 1.6) * 260) > 0.35).astype(np.float32)
    cv.mul(blur(tw, 0.0015) * coil, 0.28)
    cv.add('#d8a878', blur(tw, 0.0015) * coil * np.clip(0.6 - (YN - cy) * 4, 0, 1) * 0.08)
    # free end of the rope trailing to the left
    tail = sline([(cx - rx * 0.98, cy + 0.02), (0.20, 0.90), (0.06, 0.93)], 0.04)
    shp(cv, tail, '#4a2e1a', bv=0.014, gloss=0.3, sh=0.35, ol=0.6, ow=0.008)
    cv.mul(blur(tw, 0.0015) * tail, 0.25)
    return fin(cv, 'bronze')


@reg
def hz_fisheries_laboratory():
    cv = Canvas(7205)
    K.sky(cv, 'day', horizon=0.52, clouds=0.3)
    water(cv, 0.52, '#3a8ad0', '#1a4a8a', waves=0.45)
    # quay in front of the lab
    qm = band(0.62, 1.05, 0.8)
    cv.over(vgrad('#9a9a98', '#6a6a6a', 0.62, 1.0), qm)
    tex(cv, qm, 25, 0.10)
    # brick lab building
    bm = rect(0.30, 0.20, 0.94, 0.64)
    shp(cv, bm, '#b0503a', bv=0.012, gloss=0.12, sh=0.35, ol=0.6)
    br = Z()
    for y in np.arange(0.22, 0.64, mw(0.025, 0.012)):
        br = union(br, band(y, y + mw(0.004, 0.002)))
    cv.mul(br * bm, 0.18)
    shp(cv, poly([(0.27, 0.205), (0.62, 0.08), (0.97, 0.205)]), '#5a4a48', bv=0.012, gloss=0.25, sh=0.3, ol=0.6)
    shp(cv, rect(0.27, 0.19, 0.97, 0.215), '#e8e2d6', bv=0.005, gloss=0.3, sh=0.2, ol=0.5)
    # the big window, arched, with glazing bars
    win = union(rect(0.42, 0.33, 0.82, 0.60), ell(0.62, 0.33, 0.20, 0.08) * band(0.24, 0.335))
    shp(cv, win, vgrad('#bfe6f6', '#4a8ab0', 0.25, 0.60), bv=0.006, depth=-1.0, gloss=0.4, sh=0.0, ol=0.6)
    gb = union(rects([(x - 0.004, 0.25, x + 0.004, 0.60) for x in (0.52, 0.62, 0.72)]), rects([(0.42, y - 0.004, 0.82, y + 0.004) for y in (0.40, 0.50)]))
    cv.over('#f2eee6', gb * win * 0.9)
    cv.add('#ffffff', poly([(0.44, 0.58), (0.50, 0.30), (0.55, 0.30), (0.49, 0.58)]) * win * 0.25)
    shp(cv, rect(0.40, 0.595, 0.84, 0.625), '#e8e2d6', bv=0.005, gloss=0.3, sh=0.2, ol=0.5)
    # measuring board with tick strokes
    bd = poly([(0.03, 0.73), (0.97, 0.73), (0.99, 0.93), (0.01, 0.93)])
    shp(cv, bd, vgrad('#f0d8a0', '#c89a58', 0.73, 0.93), bv=0.008, gloss=0.25, sh=0.45, ol=0.6, ow=0.01)
    tk = rects([(x - 0.003, 0.885 if i % 5 else 0.865, x + 0.003, 0.925) for i, x in enumerate(np.linspace(0.06, 0.94, 23))])
    cv.over('#3a2a1a', tk * 0.85)
    shp(cv, rect(0.91, 0.70, 0.97, 0.93), '#8a6a3a', bv=0.006, gloss=0.3, sh=0.3, ol=0.6)
    # the cod
    body = poly(cr([(0.90, 0.80), (0.84, 0.735), (0.66, 0.705), (0.42, 0.71), (0.24, 0.755), (0.16, 0.785), (0.24, 0.81), (0.44, 0.86), (0.66, 0.865), (0.84, 0.845)], 5, True))
    tail = poly(cr([(0.18, 0.785), (0.07, 0.72), (0.05, 0.785), (0.07, 0.86), (0.18, 0.80)], 3, True))
    fins = union(poly([(0.66, 0.71), (0.70, 0.665), (0.75, 0.665), (0.76, 0.72)]), poly([(0.47, 0.71), (0.53, 0.66), (0.60, 0.665), (0.61, 0.71)]),
                 poly([(0.28, 0.745), (0.32, 0.705), (0.40, 0.71), (0.41, 0.725)]), poly([(0.40, 0.855), (0.48, 0.90), (0.56, 0.895), (0.58, 0.86)]),
                 poly([(0.26, 0.815), (0.30, 0.85), (0.36, 0.85), (0.38, 0.835)]))
    shp(cv, union(tail, fins), '#8a9478', bv=0.008, gloss=0.3, sh=0.35, ol=0.6, ow=0.008)
    shp(cv, body, vgrad('#9aa486', '#f2f4f2', 0.71, 0.86), bv=0.04, gloss=0.55, sh=0.45, ol=0.65, ow=0.01)
    sp = (noise(cv.rng, 70, 1) > 0.62).astype(np.float32)
    cv.mul(blur(sp, 0.0015) * body * np.clip((0.80 - YN) * 8, 0, 1), 0.30)
    cv.over('#f6f8f6', line(cr([(0.84, 0.77), (0.66, 0.775), (0.42, 0.79), (0.22, 0.79)], 4), mw(0.008, 0.004)) * body * 0.8)
    cv.mul(arc(0.80, 0.79, 0.04, 0.06, 280, 440, mw(0.008, 0.004)) * body, 0.4)
    det(cv, ell(0.855, 0.765, 0.014), '#f6f2e0', bv=0.002)
    det(cv, ell(0.857, 0.765, 0.007), '#141414', bv=0.0)
    cv.over('#6a7458', line([(0.875, 0.83), (0.87, 0.865)], mw(0.008, 0.003)) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_tide_gauge_station():
    cv = Canvas(7206)
    K.sky(cv, 'day', horizon=0.64, clouds=0.45)
    water(cv, 0.64, '#5fb8a8', '#1f6a6a', glint='#f0fff8', waves=0.45)
    # harbour wall of granite blocks
    wl = poly([(XMIN - 0.1, 0.56), (0.60, 0.56), (0.62, 0.98), (XMIN - 0.1, 0.98)])
    shp(cv, wl, '#9a9690', bv=0.012, gloss=0.15, sh=0.35, ol=0.6)
    bl = Z()
    for i, y in enumerate(np.arange(0.60, 0.98, 0.065)):
        bl = union(bl, band(y, y + mw(0.008, 0.003)))
        for x in np.arange(XMIN + (0.06 if i % 2 else 0.0), 0.62, 0.13):
            bl = union(bl, rect(x, y, x + mw(0.008, 0.003), y + 0.065))
    cv.mul(bl * wl, 0.3)
    cv.mul(wl * band(0.88, 1.0) * np.clip((YN - 0.88) * 10, 0, 1), 0.35)
    cv.add('#3f8a6a', wl * band(0.86, 0.98) * 0.25)
    # the white stone hut
    hm = rect(0.14, 0.34, 0.48, 0.565)
    shp(cv, hm, '#f2efe8', bv=0.014, gloss=0.2, sh=0.35, ol=0.6)
    shp(cv, poly([(0.11, 0.35), (0.31, 0.20), (0.51, 0.35)]), '#4a5566', bv=0.014, gloss=0.3, sh=0.3, ol=0.6)
    shp(cv, rect(0.20, 0.42, 0.28, 0.565), '#2a4a6a', bv=0.005, gloss=0.3, sh=0.0, ol=0.5)
    shp(cv, rect(0.35, 0.40, 0.43, 0.47), '#bfe0f0', bv=0.004, depth=-1, gloss=0.4, sh=0.0, ol=0.5)
    shp(cv, rect(0.36, 0.215, 0.40, 0.27), '#d8d4cc', bv=0.004, sh=0.2, ol=0.5)
    # the tide pole, graduated
    px, w = 0.75, 0.042
    pm = rect(px - w, 0.10, px + w, 0.99)
    shp(cv, pm, '#f8f8f4', bv=0.012, gloss=0.4, sh=0.4, ol=0.65, ow=0.01)
    gr = Z()
    for i, y in enumerate(np.arange(0.13, 0.99, 0.06)):
        gr = union(gr, rect(px - w, y, px + (w if i % 2 == 0 else 0.0), y + 0.03))
    cv.over('#141414', gr * pm * 0.92)
    shp(cv, rect(px - w - 0.012, 0.085, px + w + 0.012, 0.11), '#c03a2a', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
    # water around the pole
    cv.over('#3f9a8c', poly([(px - 0.12, 0.66), (px + 0.12, 0.66), (px + 0.12, 0.99), (px - 0.12, 0.99)]) * pm * np.clip((YN - 0.66) * 12, 0, 1) * 0.7)
    cv.add('#ffffff', ring(px, 0.665, 0.07, 0.012, 0.008) * 0.6)
    if WIDE:
        K.tree(cv, -0.12, 0.56, 0.2, 'pine')
    return fin(cv, 'steel')


@reg
def hz_container_terminal():
    cv = Canvas(7207)
    sky2(cv, '#3a4a8a', '#f2a060', 0.72, cl='#ffd0a0', clouds=0.3)
    cv.add('#fff0c0', np.clip(1 - np.sqrt((XN - 0.78) ** 2 + (YN - 0.62) ** 2) / 0.25, 0, 1) ** 2 * 0.6)
    water(cv, 0.72, '#3a5a8a', '#14284a', glint='#ffd0a0', waves=0.4)
    # ship hull at the left, under the boom
    hm = poly([(XMIN - 0.1, 0.70), (0.40, 0.70), (0.38, 0.84), (XMIN - 0.1, 0.84)])
    shp(cv, hm, '#2a3444', bv=0.008, gloss=0.2, sh=0.3, ol=0.6)
    cv.over('#a8302a', band(0.80, 0.84) * hm * 0.9)
    rng = np.random.default_rng(31)
    stack(cv, XMIN - 0.05 if WIDE else 0.0, 0.36, 0.70, 2, 0.12, 0.055, rng, pal=['#2a62b0', '#8a949e', '#e0a92a', '#2f8a4a'])
    # quay
    qm = rect(0.40, 0.84, XMAX + 0.1, 1.05)
    cv.over(vgrad('#8a8a86', '#5a5a5a', 0.84, 1.0), qm)
    cv.over('#e0c030', rect(0.40, 0.835, XMAX + 0.1, 0.845) * 0.9)
    stack(cv, 0.56, 0.95 if not WIDE else XMAX + 0.05, 0.86, 3, 0.13, 0.058, rng, pal=['#e0a92a', '#8a949e', '#2a62b0', '#2f8a4a', '#d8d8d0'])
    # the crane, lifting a red container
    T = tf(0.47, 0.86, 0.60, 1)
    sts_crane(cv, T, 0.60, col='#2a6ad0', legh=0.62, gauge=0.34, outreach=0.72, backreach=0.36, apex=1.12,
              trolley=-0.40, load='#d8281e', load_v=0.52, load_w=0.40, load_h=0.13)
    return fin(cv, 'steel')


@reg
def hz_inland_dry_port():
    cv = Canvas(7208)
    K.sky(cv, 'day', horizon=0.50, clouds=0.35)
    K.hills(cv, 0.48, '#7aa05a', 0.03)
    fm = band(0.52, 1.05)
    cv.over(vgrad('#8ab85a', '#5a8a3a', 0.52, 0.8), fm)
    rows = (np.sin(YN * 260) > 0.4).astype(np.float32)
    cv.mul(rows * band(0.53, 0.66) * 0.5, 0.25)
    cv.over('#d8c060', band(0.555, 0.60) * np.clip(np.sin(XN * 9) * 2, 0, 1) * 0.6)
    # yard surface
    ym = band(0.70, 1.05)
    cv.over(vgrad('#a8a49a', '#7a766e', 0.70, 1.0), ym)
    tex(cv, ym, 25, 0.08)
    # track
    cv.over('#5a4a3a', band(0.86, 0.885))
    cv.over('#d0d0d4', band(0.857, 0.863) * 0.9)
    # train of flat wagons with containers
    rng = np.random.default_rng(57)
    x = XMIN - 0.05 if WIDE else -0.06
    pal = ['#c8382a', '#2a62b0', '#2f8a4a', '#e0a92a', '#c8382a', '#2a62b0']
    i = 0
    while x < (XMAX + 0.05 if WIDE else 1.06):
        shp(cv, rect(x + 0.01, 0.81, x + 0.25, 0.835), '#3a3a40', bv=0.004, gloss=0.2, sh=0.3, ol=0.6)
        wh = ells([(x + xx, 0.852, 0.017, 0.017) for xx in (0.04, 0.075, 0.185, 0.22)])
        shp(cv, wh, '#2a2a2e', bv=0.004, gloss=0.4, sh=0.2, ol=0.6)
        cbox(cv, x + 0.02, 0.715, x + 0.245, 0.81, pal[i % len(pal)], sh=0.25)
        x += 0.26
        i += 1
    # the yellow straddle crane over the train (end frame: two legs, a top girder)
    yc = '#f0b81e'
    legs = rects([(0.25, 0.30, 0.295, 0.90), (0.69, 0.30, 0.735, 0.90)])
    girder = union(rect(0.22, 0.24, 0.765, 0.31), poly([(0.25, 0.31), (0.33, 0.31), (0.25, 0.39)]), poly([(0.735, 0.31), (0.655, 0.31), (0.735, 0.39)]))
    shp(cv, union(legs, girder), yc, bv=0.012, gloss=0.35, sh=0.35, ol=0.6)
    cv.mul(rects([(0.30 + k * 0.06, 0.255, 0.33 + k * 0.06, 0.295) for k in range(7)]), 0.2)
    shp(cv, rect(0.64, 0.33, 0.70, 0.40), '#e8eef2', bv=0.004, gloss=0.4, sh=0.2, ol=0.5)
    cv.over('#3a5a7a', rect(0.648, 0.34, 0.692, 0.37) * 0.9)
    wh = ells([(x, 0.915, 0.03, 0.03) for x in (0.272, 0.712)])
    shp(cv, wh, '#222226', bv=0.006, gloss=0.4, sh=0.3, ol=0.6)
    # spreader and a lifted container
    cv.over('#202024', lines([[(0.40, 0.31), (0.40, 0.44)], [(0.60, 0.31), (0.60, 0.44)]], mw(0.01, 0.003)) * 0.9)
    shp(cv, rect(0.36, 0.44, 0.64, 0.46), '#c89a20', bv=0.003, sh=0.15, ol=0.5)
    cbox(cv, 0.37, 0.46, 0.63, 0.56, '#2a62b0', sh=0.35)
    return fin(cv, 'steel')


# ============================================================== WONDERS
def coral_house(cv, x, base, w, h, col='#ece2cc', roof=True, door=True, win=1):
    m = rect(x - w / 2, base - h, x + w / 2, base)
    shp(cv, m, col, bv=mw(0.01, 0.005), gloss=0.15, sh=0.3, ol=0.55, ow=mw(0.008, 0.004))
    tex(cv, m, 40, 0.06, 2)
    if roof:
        det(cv, rect(x - w / 2 - 0.004, base - h - 0.012, x + w / 2 + 0.004, base - h + 0.004), lighten(col, 0.3), bv=0.003)
    if door and w > 0.05:
        det(cv, rect(x - w * 0.12, base - h * 0.45, x + w * 0.12, base), '#3a2a1a', bv=0.0)
    for k in range(win):
        wx = x - w * 0.3 + (w * 0.6) * (k / max(1, win - 1) if win > 1 else 0.5)
        det(cv, rect(wx - w * 0.06, base - h * 0.8, wx + w * 0.06, base - h * 0.62), '#3a2a1a', bv=0.0)


def pylon_temple(cv, cx, base, w, h, col='#e8d098'):
    """A small Egyptian temple seen from the front: pylon gateway (two battered towers, a gate) with cavetto cornices."""
    tw = w * 0.36
    dk = darken(col, 0.18)
    hall = rect(cx - w * 0.3, base - h * 0.62, cx + w * 0.3, base - h * 0.2)
    shp(cv, hall, dk, bv=mw(0.008, 0.004), gloss=0.1, sh=0.25, ol=0.5)
    for sgn in (-1, 1):
        x_out = cx + sgn * w / 2
        x_in = cx + sgn * (w / 2 - tw)
        t = poly([(x_out, base), (x_out - sgn * w * 0.05, base - h), (x_in, base - h), (x_in, base)])
        shp(cv, t, col, bv=mw(0.012, 0.006), gloss=0.2, sh=0.35, ol=0.6)
        cor = poly([(x_out - sgn * w * 0.07, base - h - h * 0.07), (x_in - sgn * 0.004, base - h - h * 0.07), (x_in, base - h + 0.004), (x_out - sgn * w * 0.05, base - h + 0.004)])
        shp(cv, cor, lighten(col, 0.25), bv=mw(0.006, 0.003), gloss=0.3, sh=0.15, ol=0.5)
        cv.over(darken(col, 0.3), line([(x_out - sgn * w * 0.035, base - h * 0.8), (x_in - sgn * 0.01 * w, base - h * 0.8)], mw(0.008, 0.003)) * 0.5)
    gate = rect(cx - (w / 2 - tw), base - h * 0.72, cx + (w / 2 - tw), base)
    shp(cv, gate, col, bv=mw(0.008, 0.004), gloss=0.2, sh=0.3, ol=0.55)
    shp(cv, rect(cx - (w / 2 - tw) - 0.005, base - h * 0.80, cx + (w / 2 - tw) + 0.005, base - h * 0.71), lighten(col, 0.25), bv=mw(0.005, 0.003), gloss=0.3, sh=0.1, ol=0.5)
    shp(cv, rect(cx - (w / 2 - tw) * 0.55, base - h * 0.55, cx + (w / 2 - tw) * 0.55, base), '#2a1a10', bv=0.0, sh=0.0, ol=0.3)


@reg
def hz_berenike():
    cv = Canvas(7301)
    K.sky(cv, 'day', horizon=0.56, sun=(1.10 if WIDE else 0.84, 0.14, 0.05, '#fff6d8'), clouds=0.12)
    cv.add('#fff0d0', band(0.3, 0.6) * np.clip((YN - 0.3) / 0.26, 0, 1) * 0.25)
    K.mountains(cv, 0.52, '#c88a74', n=7, height=0.13, snow=False, jitter=0.9)
    cv.over('#f0d0b8', band(0.30, 0.53) * 0.25)
    K.mountains(cv, 0.54, '#a8503a', n=3, height=0.15, snow=False, jitter=1.2)
    cv.add('#f0c8a0', band(0.35, 0.54) * 0.18)
    K.land(cv, '#e8c88a', horizon=0.53, haze_col='#f6e0b8', haze=0.4, rough=0.2)
    # the shallow turquoise bay at the left
    bay = spoly([(XMIN - 0.2, 0.56), (0.10, 0.56), (0.34, 0.60), (0.46, 0.70), (0.42, 0.84), (0.30, 0.96), (0.20, 1.1), (XMIN - 0.2, 1.1)], 5)
    cv.over('#fbf0d0', dilate_soft(bay, 0.03) * 0.9)
    water(cv, 0.56, '#7ae0d8', '#1a90b0', glint='#ffffff', waves=0.5, mask=bay, freq=60)
    cv.add('#c8fff0', bay * np.clip(1 - ndi.distance_transform_edt(bay > 0.5) / (0.06 * U), 0, 1) * 0.35)
    # houses of coral stone, back to front
    rng = np.random.default_rng(73)
    houses = [(0.46, 0.60, 0.07, 0.07), (0.84, 0.60, 0.09, 0.08), (0.93, 0.62, 0.07, 0.06), (0.52, 0.66, 0.09, 0.08), (0.88, 0.70, 0.10, 0.09)]
    if WIDE:
        houses += [(1.02, 0.60, 0.08, 0.07), (1.12, 0.62, 0.09, 0.08), (1.20, 0.60, 0.07, 0.06), (1.05, 0.69, 0.10, 0.08), (1.18, 0.71, 0.08, 0.07)]
    for (x, b, w, h) in sorted(houses, key=lambda t: t[1]):
        if b < 0.65:
            coral_house(cv, x, b, w, h, col=mix('#ece2cc', '#d8c8a8', rng.random()), win=1)
    # the temple in the middle
    shp(cv, rect(0.53, 0.69, 0.85, 0.72), '#d8bc84', bv=0.004, gloss=0.2, sh=0.3, ol=0.5)
    pylon_temple(cv, 0.69, 0.69, 0.30, 0.25, col='#ecd49c')
    for (x, b, w, h) in sorted(houses, key=lambda t: t[1]):
        if b >= 0.65:
            coral_house(cv, x, b, w, h, col=mix('#ece2cc', '#d8c8a8', rng.random()), win=2)
    # palms
    K.tree(cv, 0.43, 0.76, 0.22, 'palm', leaf='#3f8a3c', trunk='#8a6a4a')
    if WIDE:
        K.tree(cv, 0.98, 0.78, 0.20, 'palm', leaf='#3f8a3c', trunk='#8a6a4a')
    # merchant ship at anchor in the bay
    roman_ship(cv, 0.21, 0.82, 0.36, d=1, hull='#6a3c1c', sail='#f2e6c8')
    cv.over('#ffffff', ring(0.21, 0.83, 0.17, 0.015, mw(0.008, 0.003)) * band(0.83, 0.9) * 0.4)
    if WIDE:
        roman_ship(cv, -0.12, 0.66, 0.16, d=-1, hull='#5a3a22', sail='#efe2c4')
        # porters with pepper sacks walking to the camel caravan
        for i, x in enumerate((1.04, 1.16)):
            camel(cv, x, 0.90 + i * 0.012, 0.22, d=1, col=['#c09060', '#a87848'][i], load=('#d8c8a0', '#c8b088'), stride=0.04 * (i - 0.5))
        for i, x in enumerate((0.70, 0.79, 0.88)):
            porter(cv, x, 0.97 - i * 0.004, 0.15, d=1, shirt=['#f0e6d0', '#d8c8a0', '#f4ecdc'][i], skin=['#8a5a3a', '#7a4a2a', '#9a6a44'][i])
    return fin(cv, 'gold', 'gold')


def scaffold(cv, x0, x1, base, top, nx, ny, col='#8a6a44'):
    xs = np.linspace(x0, x1, nx)
    ys = np.linspace(base, top, ny)
    w = mw(0.010, 0.004)
    m = lines([[(x, base), (x, top)] for x in xs] + [[(x0, y), (x1, y)] for y in ys[1:]], w)
    m = union(m, lines([[(xs[i], ys[j]), (xs[i + 1], ys[j + 1])] for i in range(nx - 1) for j in range(ny - 1) if (i + j) % 2 == 0], w * 0.7))
    cv.shape(m, col, bevel=0.0, shadow=0.15, outline=0.4, ow=0.003)
    return m


def ribs_skeleton(cv, cx, base, s, col='#b08458'):
    """A hull in frame: keel, stem, sternpost and ribs."""
    T = tf(cx, base, s, 1)
    w = max(0.012 * s, mw(0.009, 0.003))
    m = line(TT(T, [(-0.46, 0.20), (-0.40, 0.0), (0.32, 0.0), (0.50, 0.28)]), w * 1.6)
    for u in np.linspace(-0.36, 0.36, 11):
        m = union(m, line(TT(T, [(u, 0.0), (u - 0.02, 0.10), (u, 0.22 + 0.06 * abs(u))]), w))
    cv.shape(m, col, bevel=0.002, shadow=0.25, outline=0.5, ow=0.003)


@reg
def hz_ribeira_das_naus():
    cv = Canvas(7302)
    sky2(cv, '#5a6aa8', '#f6c27a', 0.56, cl='#ffd8a8', clouds=0.3)
    cv.add('#ffe0a0', np.clip(1 - np.sqrt((XN - (1.15 if WIDE else 0.95)) ** 2 + (YN - 0.50) ** 2) / 0.45, 0, 1) ** 2 * 0.6)
    # far bank of the Tagus
    K.hills(cv, 0.50, '#9a7a8a', 0.02, seed_scale=2)
    # the river along the left
    rv = poly([(XMIN - 0.1, 0.53), (XMAX + 0.1, 0.53), (XMAX + 0.1, 0.56), (0.6, 0.57), (0.2, 0.62), (-0.05, 0.75), (XMIN - 0.1, 0.95)])
    water(cv, 0.53, '#e8b880', '#4a6a90', glint='#fff0c0', waves=0.45, mask=rv)
    # yard ground
    gm = poly([(XMAX + 0.1, 0.555), (0.6, 0.565), (0.2, 0.61), (-0.05, 0.74), (XMIN - 0.1, 0.96), (XMIN - 0.1, 1.05), (XMAX + 0.1, 1.05)])
    cv.over(vgrad('#a8a090', '#5a5248', 0.55, 1.0), gm)
    tex(cv, gm, 20, 0.12)
    # Manueline palace in the distance, along the bank, with its tower
    pal = '#efe0c4'
    x0p = 0.60
    shp(cv, rect(x0p, 0.47, XMAX + 0.1, 0.565), pal, bv=mw(0.006, 0.003), gloss=0.1, sh=0.2, ol=0.45)
    ar = Z()
    for x in np.arange(x0p + 0.02, XMAX + 0.1, mw(0.05, 0.03)):
        ar = union(ar, union(rect(x, 0.52, x + mw(0.022, 0.014), 0.565), ell(x + mw(0.011, 0.007), 0.52, mw(0.011, 0.007))))
    cv.mul(ar * band(0.50, 0.57), 0.45)
    cv.mul(rects([(x, 0.485, x + 0.012, 0.50) for x in np.arange(x0p + 0.025, XMAX + 0.1, mw(0.05, 0.03))]), 0.4)
    det(cv, rect(x0p, 0.46, XMAX + 0.1, 0.475), '#a85a3a', bv=0.002)
    if WIDE:
        shp(cv, rect(1.06, 0.33, 1.17, 0.565), pal, bv=0.004, gloss=0.15, sh=0.25, ol=0.5)
        shp(cv, union(poly([(1.05, 0.335), (1.115, 0.25), (1.18, 0.335)]), ell(1.115, 0.27, 0.035)), '#5a8a7a', bv=0.004, gloss=0.4, sh=0.2, ol=0.5)
        cv.mul(rects([(1.08, 0.37, 1.10, 0.42), (1.13, 0.37, 1.15, 0.42), (1.08, 0.45, 1.10, 0.50), (1.13, 0.45, 1.15, 0.50)]), 0.5)
        # timber sheds and a second ship in frame
        shp(cv, poly([(0.86, 0.62), (0.90, 0.55), (1.25, 0.55), (1.30, 0.62)]), '#8a4a2a', bv=0.004, gloss=0.1, sh=0.25, ol=0.5)
        shp(cv, rect(0.88, 0.62, 1.28, 0.66), '#6a4a2a', bv=0.004, sh=0.2, ol=0.5)
        ribs_skeleton(cv, 1.05, 0.74, 0.34)
        rigger(cv, -0.08, 0.655, 0.30, d=1, hull='#5a3420', sail='#f8f2e2', masts=((0.25, 0.92), (0.0, 1.0), (-0.24, 0.72)),
               castles=True, cross='#c0281e', lateen_mizzen=True, jibs=False, pennant='#c0281e', ports=False, wale='#c9a24a')
    # slipway sloping down into the river
    sw = poly([(0.02, 0.86), (0.94, 0.77), (0.97, 0.80), (0.05, 0.92)])
    shp(cv, sw, '#7a5432', bv=0.006, gloss=0.15, sh=0.35, ol=0.55)
    cv.mul(lines([[(x, 0.86 - (x - 0.02) * 0.098), (x + 0.03, 0.92 - (x - 0.02) * 0.098)] for x in np.arange(0.06, 0.94, 0.08)], mw(0.008, 0.003)) * sw, 0.3)
    # shores (props) and blocks under the hull
    T = tf(0.50, 0.77, 0.80, 1, tilt=5.5)
    props = lines([[T(u, -0.10), T(u + 0.06 * (1 if u > 0 else -1), 0.10)] for u in (-0.38, -0.2, 0.0, 0.2, 0.36)], mw(0.012, 0.004))
    shp(cv, props, '#6a4a2a', bv=0.002, sh=0.2, ol=0.5, ow=0.004)
    # the carrack on the stocks: hull only, a stump of the mainmast
    rigger(cv, 0.50, 0.77, 0.80, d=1, hull='#8a5432', sail='#f4efe2', masts=((0.0, 0.56),), castles=True, sails_on=False,
           jibs=False, pennant=None, ports=False, wale='#f0c860', tilt=5.5, sh=0.45)
    hullm = poly(TT(T, [(-0.50, 0.44), (-0.46, 0.10), (-0.38, -0.03), (0.30, -0.03), (0.50, 0.24), (0.54, 0.35), (0.33, 0.30), (-0.20, 0.19), (-0.24, 0.36)]))
    cv.add('#ffc070', hullm * np.clip((XN - 0.3) * 1.5, 0, 1) * 0.18)
    cv.mul(lines([TT(T, [(-0.44, v), (0.42, v + 0.02)]) for v in (0.05, 0.10, 0.15)], mw(0.006, 0.0025)) * hullm, 0.25)
    # unplanked frames near the bow
    fr = lines([[T(u, 0.18), T(u, 0.28)] for u in np.linspace(0.18, 0.32, 4)], mw(0.010, 0.004))
    cv.over('#e8c890', fr * 0.9)
    cv.mul(poly(TT(T, [(0.16, 0.19), (0.34, 0.215), (0.34, 0.29), (0.16, 0.20)])), 0.4)
    # scaffolding round the high stern
    sx0, sy0 = T(-0.56, -0.08)
    sx1, sy1 = T(-0.22, 0.52)
    scaffold(cv, sx0, sx1, sy0, sy1, 4, 5)
    # carpenters
    for (x, b, sh_, d) in ((0.70, 0.95, '#c84a2a', -1), (0.82, 0.93, '#3a5a8a', 1)):
        person(cv, x, b, 0.13, d, shirt=sh_, pants='#4a3a2c', skin='#c8946a', hair='#2a1a10', arm=(120, 60), arm2=20, sh=0.25)
    if WIDE:
        for (x, b, sh_, d) in ((-0.04, 0.99, '#e8d8b8', 1), (0.95, 0.90, '#7a3a2a', -1), (1.15, 0.92, '#3a6a4a', -1)):
            person(cv, x, b, 0.13, d, shirt=sh_, pants='#4a3a2c', skin='#c8946a', hair='#2a1a10', arm=(110, 50), arm2=20, sh=0.25)
        shp(cv, rects([(0.92 + k * 0.012, 0.95 - k * 0.012, 1.22 - k * 0.02, 0.97 - k * 0.012) for k in range(3)]), '#c89a5a', bv=0.003, gloss=0.2, sh=0.3, ol=0.5)
    return fin(cv, 'gold', 'gold')


@reg
def hz_oceanographic_museum_monaco():
    cv = Canvas(7303)
    K.sky(cv, 'day', horizon=0.70, clouds=0.18)
    cv.add('#fff8e0', np.clip(1 - np.sqrt((XN - 0.2) ** 2 + (YN - 0.0) ** 2) / 0.7, 0, 1) * 0.25)
    water(cv, 0.72, '#2a68b8', '#0a2a60', waves=0.4)
    # the Rock: a sheer cliff
    rock = poly(cr([(XMIN - 0.1 if WIDE else 0.0, 0.60), (0.08, 0.56), (0.30, 0.55), (0.70, 0.55), (0.92, 0.56), (XMAX + 0.1 if WIDE else 1.0, 0.62),
                    (XMAX + 0.1 if WIDE else 1.0, 0.86), (0.88, 0.84), (0.70, 0.86), (0.40, 0.85), (0.12, 0.86), (XMIN - 0.1 if WIDE else 0.0, 0.87)], 3, True))
    xl, xr = (XMIN - 0.1, XMAX + 0.1) if WIDE else (-0.02, 1.02)
    rock = poly(KS.crest([(xl, 0.592), (0.02, 0.586), (0.10, 0.556), (0.90, 0.556), (0.98, 0.586), (xr, 0.592), (xr, 0.868), (0.86, 0.846), (0.66, 0.872), (0.46, 0.850), (0.22, 0.874), (0.06, 0.852), (xl, 0.872)], 5, rough=0.09), soft=1.0)
    shp(cv, rock, vgrad('#c0ab88', '#7a6a56', 0.55, 0.87), bv=0.02, gloss=0.1, sh=0.35, ol=0.5)
    KS.rock_wall(cv, rock, '#b8a282', 5, size=mw(0.13, 0.078), tall=1.75, strata=0.35, turf='#7f9152')
    noise(cv.rng, 6, 3), noise(cv.rng, 10, 4), noise(cv.rng, 4, 2)
    KS.rock_face(cv, rock, 5, a=0.55, ribs=1.1)
    cv.mul(rock * KS.step(0.74, 0.87, YN), 0.30)
    cv.over('#4a4438', rock * KS.step(0.845, 0.862, YN + 0.010 * noise(np.random.default_rng(73031), 20, 2)) * 0.6)      # wet foot
    if WIDE:
        # the rest of the Rock: pines and old houses at the sides
        for x in (-0.18, -0.08, 1.10, 1.20):
            K.tree(cv, x, 0.60, 0.13, 'round', leaf='#3f6a3a')
        for (x, w, h) in ((-0.22, 0.08, 0.07), (1.02, 0.08, 0.08), (1.14, 0.10, 0.06)):
            coral_house(cv, x, 0.60, w, h, col='#f0d8b0', win=1)
    # museum: wings and taller centre on a plinth rising from the cliff
    wc = '#f6f2ea'
    sub_ = poly([(0.12, 0.47), (0.88, 0.47), (0.88, 0.590), (0.83, 0.625), (0.70, 0.640), (0.30, 0.640), (0.17, 0.625), (0.12, 0.590)])      # the walls that carry it down the cliff
    shp(cv, sub_, vgrad('#ece4d4', '#c9bca4', 0.47, 0.64), bv=0.008, gloss=0.12, sh=0.4, ol=0.55)
    ar = Z()
    for x in np.linspace(0.185, 0.815, mw(6, 10)):
        ar = union(ar, rect(x - 0.017, 0.535, x + 0.017, 0.600), ell(x, 0.535, 0.017, 0.020))
    shp(cv, ar, vgrad('#5a5348', '#85796a', 0.52, 0.60), bv=0.003, depth=-1, gloss=0.05, sh=0, ol=0.4)
    cv.mul(rect(0.12, 0.488, 0.88, 0.494), 0.25)
    shp(cv, rect(0.14, 0.31, 0.86, 0.48), wc, bv=0.010, gloss=0.2, sh=0.35, ol=0.55)
    shp(cv, rect(0.34, 0.22, 0.66, 0.48), wc, bv=0.010, gloss=0.2, sh=0.35, ol=0.55)
    # tall arched windows
    aw = Z()
    for x in (0.19, 0.25, 0.75, 0.81):
        aw = union(aw, union(rect(x - 0.018, 0.37, x + 0.018, 0.46), ell(x, 0.37, 0.018)))
    for x in (0.40, 0.50, 0.60):
        aw = union(aw, union(rect(x - 0.03, 0.31, x + 0.03, 0.46), ell(x, 0.31, 0.03)))
    shp(cv, aw, '#3a4a5a', bv=0.003, depth=-1, gloss=0.3, sh=0.0, ol=0.4)
    cv.add('#9ac0e0', aw * band(0.27, 0.36) * 0.25)
    # columns between the centre windows
    cv.shape(rects([(x - 0.008, 0.28, x + 0.008, 0.47) for x in (0.355, 0.45, 0.55, 0.645)]), '#ffffff', bevel=0.004, shadow=0.15, outline=0.3, ow=0.004)
    # frieze band and balustrade
    fz = union(rect(0.14, 0.30, 0.86, 0.325), rect(0.34, 0.205, 0.66, 0.232))
    shp(cv, fz, '#e2d8c4', bv=0.004, gloss=0.2, sh=0.15, ol=0.45)
    cv.mul(rects([(x, 0.307, x + 0.012, 0.318) for x in np.arange(0.16, 0.85, 0.03)]) * fz, 0.3)
    cv.mul(rects([(x, 0.212, x + 0.012, 0.225) for x in np.arange(0.36, 0.65, 0.03)]) * fz, 0.3)
    # the green dome
    shp(cv, rect(0.43, 0.17, 0.57, 0.21), wc, bv=0.006, gloss=0.2, sh=0.2, ol=0.5)
    K.dome(cv, 0.5, 0.175, 0.075, 0.075, '#3a6a52', finial='#d8c070', ribs=4)
    # the sea foot of the cliff
    fo = np.clip(blur(rock, 0.010) - rock, 0, 1) * KS.step(0.835, 0.850, YN)
    cv.over('#f2f7f8', np.clip(fo * 3.2, 0, 1) * KS.step(0.36, 0.62, noise(cv.rng, 30, 2)) * 0.85)
    # Prince Albert's steam yacht at anchor
    steam_yacht(cv, 0.30 if not WIDE else 1.02, 0.925, 0.24 if not WIDE else 0.30, d=-1)
    return fin(cv, 'gold', 'gold')


@reg
def hz_port_of_rotterdam():
    cv = Canvas(7304)
    hz = 0.52
    sky2(cv, '#5a7898', '#c8d4dc', hz, cl='#e8eef2', clouds=0.45, ns=4)
    # far flat horizon: wind turbines and refinery towers
    rng = np.random.default_rng(91)
    for x in np.arange(XMIN + 0.04, XMAX, 0.17 if ICON else 0.11):
        if -0.06 < x < 0.80:
            continue
        hh = 0.07 + 0.02 * rng.random()
        cv.over('#e8ecf0', line([(x, hz), (x, hz - hh)], mw(0.007, 0.0025)))
        a0 = rng.random() * 120
        for k in range(3):
            a = math.radians(a0 + 120 * k)
            cv.over('#eef2f4', line([(x, hz - hh), (x + 0.03 * math.cos(a), hz - hh + 0.03 * math.sin(a))], mw(0.006, 0.002)))
    for x in ((0.84, 0.88, 0.93) if not WIDE else (0.84, 0.88, 0.93, 1.02, 1.07, 1.16, -0.22, -0.17, -0.11)):
        hh = 0.03 + 0.04 * rng.random()
        cv.over('#7a8490', rect(x - 0.009, hz - hh, x + 0.009, hz + 0.002))
    cv.over('#8a96a0', band(hz - 0.005, hz + 0.004))
    vx, vy, hcam, kk = 0.40, hz, 0.14, 1.25
    P = lambda xw, yw, z: (vx + xw * kk / z, vy + (hcam - yw) * kk / z)
    # water between ship and quay, and beyond
    water(cv, hz, '#6a8098', '#2a3a50', waves=0.3)
    # quay surface on the right
    qz0, qz1 = 0.3, 60.0
    quay = poly([P(0.12, 0.0, qz1), P(6.0, 0.0, qz1), P(6.0, 0.0, qz0), P(0.12, 0.0, qz0)])
    cv.over(vgrad('#a0a29e', '#7a7c78', hz, 1.0), quay)
    cv.over('#e0c030', line([P(0.13, 0.0, qz1), P(0.13, 0.0, qz0)], mw(0.008, 0.003)) * 0.7)
    # lane markings on the quay
    dash = [[P(xw, 0.0, z), P(xw, 0.0, z * 1.25)] for xw in (0.36, 0.50) for z in (0.4 * 1.6 ** k for k in range(9))]
    cv.over('#f2f2ee', lines(dash, mw(0.006, 0.0025)) * quay * 0.6)
    pal = ['#c8382a', '#2a62b0', '#8a949e', '#e0a92a', '#2f8a4a', '#9a2a3a']
    # the ship along the quay: hull side and container walls, bays receding
    sx = -0.06
    sz0, sz1 = 2.0, 40.0
    hull = poly([P(sx, -0.02, sz0), P(sx, 0.16, sz0), P(sx, 0.16, sz1), P(sx, -0.02, sz1)])
    cv.over('#20283a', hull)
    cv.over('#a8302a', poly([P(sx, -0.02, sz0), P(sx, 0.02, sz0), P(sx, 0.02, sz1), P(sx, -0.02, sz1)]))
    cv.over('#e8e8e8', line([P(sx, 0.155, sz0), P(sx, 0.155, sz1)], mw(0.006, 0.002)) * 0.6)
    z = sz0 + 0.15
    groups = {}
    while z < 22:
        nt = int(rng.integers(3, 6))
        for t in range(nt):
            col = pal[int(rng.integers(0, len(pal)))]
            groups.setdefault(col, []).append([P(sx - 0.01, 0.17 + t * 0.06 + 0.003, z), P(sx - 0.01, 0.17 + (t + 1) * 0.06 - 0.003, z),
                                               P(sx - 0.01, 0.17 + (t + 1) * 0.06 - 0.003, z + 0.62), P(sx - 0.01, 0.17 + t * 0.06 + 0.003, z + 0.62)])
        z += 0.66
    for col, qs in groups.items():
        cv.shape(polys(qs), col, bevel=0.0, shadow=0, outline=0.55, ow=mw(0.005, 0.002))
    # the stern end of the ship facing us, with its container stack
    endm = poly([P(sx, -0.02, sz0), P(-0.62, -0.02, sz0), P(-0.66, 0.16, sz0), P(sx, 0.16, sz0)])
    shp(cv, endm, '#2a3448', bv=0.006, gloss=0.2, sh=0.3, ol=0.6)
    for t in range(5):
        for j, xw in enumerate(np.linspace(-0.62, -0.08, 5)[:-1]):
            col = pal[int(rng.integers(0, len(pal)))]
            a = P(xw, 0.17 + t * 0.06, sz0 + 0.1)
            b = P(xw + 0.135, 0.17 + (t + 1) * 0.06, sz0 + 0.1)
            cbox(cv, a[0], b[1], b[0] - mw(0.004, 0.0015), a[1] - mw(0.003, 0.001), col, sh=0.1, ribs=False)
    # cranes in a row along the quay edge and the container stacks behind them, drawn far to near
    cranes = (16.0, 10.5, 7.0, 4.7, 3.1) if WIDE else (10.5, 7.0, 4.7, 3.1)
    segs = []
    for z in np.arange(1.1, 22.0, 0.78):
        nt = int(rng.integers(2, 4))
        segs.append((z, [pal[int(rng.integers(0, len(pal)))] for t in range(nt)]))
    bounds = [99.0] + list(cranes) + [0.0]
    for bi in range(len(bounds) - 1):
        zf, zn = bounds[bi], bounds[bi + 1]
        groups = {}
        for (z, cols) in segs:
            if zn <= z < zf:
                for t, col in enumerate(cols):
                    groups.setdefault(col, []).append([P(0.58, t * 0.065 + 0.003, z), P(0.58, (t + 1) * 0.065 - 0.003, z),
                                                       P(0.58, (t + 1) * 0.065 - 0.003, z + 0.72), P(0.58, t * 0.065 + 0.003, z + 0.72)])
        for col, qs in groups.items():
            cv.shape(polys(qs), col, bevel=0.0, shadow=0, outline=0.5, ow=mw(0.005, 0.002))
        if bi < len(cranes):
            z = cranes[bi]
            T = lambda u, v, z=z: P(0.20 + u, v, z)
            tr = -0.45 + 0.1 * math.sin(z)
            sts_crane(cv, T, kk / z, col='#2a62c0', legh=0.62, gauge=0.32, outreach=0.86, backreach=0.40, apex=1.08,
                      trolley=tr, load=pal[int(z * 7) % len(pal)] if z < 8 else None, load_v=0.55, load_w=0.24, sh=0.3)
            if z < 8:
                # a driverless carrier waiting between the legs
                a = P(0.27, 0.05, z - 0.3)
                b = P(0.45, 0.0, z - 0.3)
                shp(cv, rect(a[0], a[1], b[0], b[1]), '#e0b030', bv=0.003, gloss=0.3, sh=0.2, ol=0.55)
    # the nearest carrier, with a box, crossing the quay
    a = P(0.24, 0.05, 1.8)
    b = P(0.50, 0.0, 1.8)
    shp(cv, rect(a[0], a[1], b[0], b[1]), '#e0b030', bv=0.004, gloss=0.3, sh=0.3, ol=0.55)
    c0 = P(0.25, 0.115, 1.8)
    cbox(cv, c0[0], c0[1], b[0] - 0.005, a[1], '#2a62b0', sh=0.25)
    if WIDE:
        # a harbour tug in the foreground water
        T = tf(-0.06, 0.86, 0.30, 1)
        hm = poly(cr(TT(T, [(-0.48, 0.16), (-0.46, 0.02), (0.30, -0.02), (0.46, 0.08), (0.52, 0.22), (0.40, 0.18), (-0.40, 0.17)]), 3, True))
        shp(cv, poly(TT(T, [(-0.20, 0.17), (0.18, 0.17), (0.16, 0.42), (-0.12, 0.42)])), '#f2f2ee', bv=0.006, gloss=0.3, sh=0.3, ol=0.55)
        cv.over('#2a3a4a', rects([(x, T(0, 0.36)[1], x + 0.025, T(0, 0.30)[1]) for x in np.arange(T(-0.10, 0)[0], T(0.12, 0)[0], 0.035)]) * 0.85)
        shp(cv, poly(TT(T, [(-0.32, 0.17), (-0.24, 0.17), (-0.24, 0.40), (-0.32, 0.40)])), '#e0b030', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
        shp(cv, hm, '#c8302a', bv=0.012, gloss=0.35, sh=0.35, ol=0.6)
        cv.over('#1a1a1e', poly(TT(T, [(-0.46, 0.05), (0.38, 0.03), (0.40, -0.03), (-0.46, -0.03)])) * hm)
        cv.add('#ffffff', ring(-0.06, 0.865, 0.17, 0.012, 0.006) * band(0.865, 0.9) * 0.4)
    return fin(cv, 'gold', 'gold')


def anchor_m(cx, cy, s, ang):
    """Mask of an anchor (ring, stock, shank, curved arms with flukes), rotated ang degrees counter-clockwise."""
    w = s * 0.07
    m = union(ring(cx, cy - s * 0.44, s * 0.06, s * 0.06, w * 0.7),
              line([(cx, cy - s * 0.38), (cx, cy + s * 0.40)], w),
              line([(cx - s * 0.22, cy - s * 0.30), (cx + s * 0.22, cy - s * 0.30)], w * 0.9),
              arc(cx, cy + s * 0.08, s * 0.32, s * 0.32, 25, 155, w))
    for sg in (-1, 1):
        fx, fy = cx + sg * s * 0.29, cy + s * 0.215
        m = union(m, poly([(fx - sg * s * 0.02, fy + s * 0.06), (fx + sg * s * 0.06, fy - s * 0.12), (fx + sg * s * 0.10, fy + s * 0.02)]))
    return rot(m, ang, cx, cy)


def georgian(cv, x0, x1, base, top, col='#ece4d0'):
    """Trinity House, Tower Hill (1796): pale stone front, tall windows, a pediment over the centre, steps."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    shp(cv, rect(x0, top, x1, base), col, bv=0.008, gloss=0.15, sh=0.4, ol=0.55)
    tex(cv, rect(x0, top, x1, base), 30, 0.05, 2)
    shp(cv, rect(x0 - 0.01, base - (base - top) * 0.40, x1 + 0.01, base - (base - top) * 0.37), lighten(col, 0.2), bv=0.003, gloss=0.2, sh=0.15, ol=0.4)
    shp(cv, rect(x0 - 0.012, top - 0.012, x1 + 0.012, top + 0.012), lighten(col, 0.2), bv=0.004, gloss=0.2, sh=0.2, ol=0.45)
    cv.mul(rect(x0, base - (base - top) * 0.37, x1, base) * (np.sin(YN * 260) > 0.6), 0.12)
    # windows: ground floor arched, upper floor tall
    wm = Z()
    for k in range(7):
        x = x0 + w * (0.08 + 0.84 * k / 6.0)
        if k == 3:
            continue
        wm = union(wm, rect(x - w * 0.028, top + (base - top) * 0.12, x + w * 0.028, top + (base - top) * 0.50))
        wm = union(wm, union(rect(x - w * 0.026, base - (base - top) * 0.30, x + w * 0.026, base - (base - top) * 0.06), ell(x, base - (base - top) * 0.30, w * 0.026)))
    shp(cv, wm, '#2a3444', bv=0.003, depth=-1, gloss=0.3, sh=0.0, ol=0.4)
    cv.add('#f0c070', wm * 0.18)
    # central pilasters, door and pediment with the arms
    cv.shape(rects([(cx + d * w * 0.085 - 0.008, top + 0.01, cx + d * w * 0.085 + 0.008, base - (base - top) * 0.40) for d in (-1, 1)] +
                   [(cx + d * w * 0.03 - 0.008, top + 0.01, cx + d * w * 0.03 + 0.008, base - (base - top) * 0.40) for d in (-1, 1)]),
             lighten(col, 0.25), bevel=0.004, shadow=0.15, outline=0.35, ow=0.004)
    shp(cv, union(rect(cx - w * 0.04, base - (base - top) * 0.28, cx + w * 0.04, base), ell(cx, base - (base - top) * 0.28, w * 0.04)), '#2a2420', bv=0.003, depth=-1, sh=0.0, ol=0.4)
    ped = poly([(cx - w * 0.13, top - 0.01), (cx, top - (base - top) * 0.22), (cx + w * 0.13, top - 0.01)])
    shp(cv, ped, lighten(col, 0.15), bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
    sh_ = poly(cr([(cx - 0.03, top - 0.07), (cx + 0.03, top - 0.07), (cx + 0.028, top - 0.035), (cx, top - 0.018), (cx - 0.028, top - 0.035)], 3, True))
    shp(cv, sh_, '#f2f2ee', bv=0.003, gloss=0.3, sh=0.1, ol=0.5)
    cv.over('#b8282a', union(rect(cx - 0.004, top - 0.07, cx + 0.004, top - 0.02), rect(cx - 0.03, top - 0.05, cx + 0.03, top - 0.042)) * sh_ * 0.9)
    # steps
    for k in range(3):
        shp(cv, rect(cx - w * 0.16 - k * 0.025, base + k * 0.02, cx + w * 0.16 + k * 0.025, base + (k + 1) * 0.02), '#d8d0bc', bv=0.003, gloss=0.2, sh=0.25, ol=0.45)


@reg
def hz_trinity_house():
    cv = Canvas(7305)
    hz = 0.62 if not WIDE else 0.60
    sky2(cv, '#262a52', '#e89a6a', hz, cl='#f0b890', clouds=0.35)
    K.stars(cv, 12, region=lambda x, y: y < 0.2)
    water(cv, hz, '#6a7484', '#2a3240', glint='#f0c8a0', waves=0.35)
    lx = 0.50 if not WIDE else 0.98
    # headland
    hd = spoly([(lx - 0.30, 0.95), (lx - 0.22, 0.74), (lx - 0.10, 0.70), (lx + 0.12, 0.69), (lx + 0.26, 0.76), (lx + 0.36, 0.95), (lx, 1.05)], 4)
    shp(cv, hd, '#4a4038', bv=0.02, gloss=0.15, sh=0.3, ol=0.6)
    tex(cv, hd, 18, 0.2)
    cv.add('#e89a6a', hd * np.clip((0.75 - YN) * 6, 0, 1) * 0.25)
    # the beam over the grey sea
    top = 0.15 if not WIDE else 0.22
    beam = poly([(lx + 0.02, top + 0.05), (lx + 1.2, top - 0.22), (lx + 1.2, top + 0.26)]) if not WIDE else \
        poly([(lx - 0.02, top + 0.05), (lx - 0.9, top - 0.12), (lx - 0.9, top + 0.22)])
    cv.add('#fff3c0', blur(beam, 0.015) * np.clip(1 - np.abs(XN - lx) / 1.2, 0, 1) * 0.5)
    # the white tower
    tb = 0.72 if not WIDE else 0.70
    tw = 0.14 if not WIDE else 0.10
    body = poly([(lx - tw / 2, tb), (lx - tw * 0.3, top + 0.12), (lx + tw * 0.3, top + 0.12), (lx + tw / 2, tb)])
    shp(cv, body, '#f6f4ee', bv=tw * 0.3, gloss=0.3, sh=0.35, ol=0.6, depth=1.3)
    cv.mul(body * np.clip((XN - lx) / (tw * 0.5), 0, 1), 0.3)
    shp(cv, rect(lx - tw * 0.45, top + 0.10, lx + tw * 0.45, top + 0.13), '#1c1e24', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
    shp(cv, rect(lx - tw * 0.26, top + 0.035, lx + tw * 0.26, top + 0.105), '#ffe98a', bv=0.006, gloss=0.8, sh=0.0, ol=0.5)
    cv.glow(ell(lx, top + 0.07, tw * 0.3), '#fff3b0', 0.05, 0.95)
    shp(cv, union(ell(lx, top + 0.035, tw * 0.28, tw * 0.2) * band(-1, top + 0.036), line([(lx, top - 0.01), (lx, top - 0.04)], 0.008)), '#1c1e24', bv=0.005, gloss=0.4, sh=0.2, ol=0.5)
    shp(cv, rect(lx - tw * 0.12, tb - 0.10, lx + tw * 0.12, tb - 0.02), '#2a2a30', bv=0.003, depth=-1, sh=0.0, ol=0.4)
    if not WIDE:
        # guild shield with crossed anchors at its foot
        sm = poly(cr([(0.31, 0.62), (0.69, 0.62), (0.68, 0.78), (0.62, 0.88), (0.50, 0.94), (0.38, 0.88), (0.32, 0.78)], 3, True))
        shp(cv, dilate_soft(sm, 0.025), '#d8a83a', bv=0.012, gloss=0.6, sh=0.45, ol=0.6, ow=0.01)
        shp(cv, sm, vgrad('#2a4a8a', '#142a5a', 0.62, 0.94), bv=0.015, gloss=0.3, sh=0.0, ol=0.5, depth=-0.6)
        anc = union(anchor_m(0.50, 0.77, 0.25, 32), anchor_m(0.50, 0.77, 0.25, -32))
        shp(cv, anc, '#f2c84a', bv=0.008, gloss=0.6, sh=0.3, ol=0.55, ow=0.007)
    else:
        # a soft halo makes the lighthouse a vision beyond the house
        cv.add('#ffe0b0', np.clip(1 - np.sqrt((XN - lx) ** 2 + (YN - 0.45) ** 2) / 0.45, 0, 1) ** 2 * 0.15)
        # the house on Tower Hill in front
        cv.over(vgrad('#6a6458', '#3a362e', 0.80, 1.0), rect(XMIN - 0.1, 0.80, 0.75, 1.05))
        cv.over(vgrad('#6a6458', '#3a362e', 0.80, 1.0), poly([(0.75, 0.80), (0.95, 1.05), (0.75, 1.05)]))
        georgian(cv, -0.16, 0.66, 0.80, 0.30)
        for i, x in enumerate((0.10, 0.16, 0.36, 0.42, 0.47)):
            b = 0.88 - (0.0 if i % 2 else 0.01)
            hand = person(cv, x, b + 0.04, 0.17, 1 if x < 0.25 else -1, shirt=['#1e2430', '#2a2a2e', '#1a2a3a', '#2e2620', '#202430'][i], pants='#4a4a50',
                          skin='#e0b896', hair='#d8d4cc' if i % 2 else '#4a3a2a', arm=(30, 10) if i != 3 else (100, 60), arm2=5, sh=0.3,
                          hat=('cap', '#141418') if x < 0.25 else None)
    return fin(cv, 'silver', 'silver')


if __name__ == '__main__':
    from sheet import run
    run('icons_r7_tq', 'r7_tq', procs=int(os.environ.get('TQ_PROCS', '6')), cols=5)
