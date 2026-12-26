"""Horizons round 4 "Curiosities" - batch QZ, famous animals: 14 random-event pictures (256 px, `event` mode) and
4 memorial-building icons (64 px, `icon` mode, bronze frame).

The animals are the stars, so most of this module is a small zoo of parametric animals drawn in a local frame
(u forward, v up, unit = s, facing d = +1 right / -1 left): a posable horse (stand, tap, gallop, rear, stall),
goose, small bird, wolf, Akita, emu, bear, cat, sheep / duck / rooster heads, tardigrade and a woodcut rhinoceros.
Outlines are Catmull-Rom curves through a few control points (`cr`), limbs are tapered capsule chains (`limb`).

Render:  PAINT_MODE=event python build_art.py render <event ids>
         PAINT_MODE=icon  python build_art.py render <memorial ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import (rects, lines, ells, polys, hmask, vmask, rmask, thin, rim, bez, ribbon, sparkles,
                         fig, head, person, sitter)
import icons_r2_ev as _R2EV
import kit_people as KP


def person(*a, **k):                                 # noqa: F811  (the scenes below paint their own faces)
    return _R2EV.person(*a, face=False, **k)


def head(*a, **k):                                   # noqa: F811
    return _R2EV.head(*a, face=False, **k)


ICONS = {}


# ============================================================== geometry helpers
def cr(pts, n=10, closed=True):
    """Catmull-Rom spline through the control points -> dense point list (closed loop by default)."""
    P = list(pts)
    m = len(P)
    out = []
    for i in (range(m) if closed else range(m - 1)):
        if closed:
            p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        else:
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(tuple(P[-1]))
    return out


def blob(pts, soft=0.6, n=10):
    """Smooth closed shape through control points."""
    return poly(cr(pts, n), soft)


def blobs(ps, soft=0.6, n=10):
    return polys([cr(p, n) for p in ps], soft)


def _limb_draw(d, pts, ws):
    for (x, y), w in zip(pts, ws):
        r = w / 2.0
        d.ellipse([_P._px(x - r), (y - r) * U, _P._px(x + r), (y + r) * U], fill=255)
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0) or 1e-6
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        r0, r1 = ws[i] / 2.0, ws[i + 1] / 2.0
        d.polygon(_P._p([(x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1),
                         (x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0)]), fill=255)


def limb(pts, ws, soft=0.6):
    """Tapered capsule chain through pts with a width per point."""
    im, d = _P._new()
    _limb_draw(d, pts, ws)
    return _P._arr(im, soft)


def limbs(items, soft=0.6):
    """Several tapered chains [(pts, widths), ...] in one mask."""
    im, d = _P._new()
    for pts, ws in items:
        _limb_draw(d, pts, ws)
    return _P._arr(im, soft)


def curve(pts, w, soft=0.6, n=8):
    """Smooth open stroke through control points."""
    return line(cr(pts, n, closed=False), w, soft)


def edge(m, w=0.006):
    """Inner contour band of a mask (for ink outlines)."""
    k = max(1, int(round(w * U)))
    er = ndi.minimum_filter(m, size=2 * k + 1)
    return np.clip(m - er, 0, 1)


def engrave(m, shade, period, ang=30):
    """Hatching inside mask m whose lines thicken where `shade` (0..1, scalar or array) is high: an engraving tone."""
    a = math.radians(ang)
    t = (XN * math.cos(a) + YN * math.sin(a)) / max(period, 1e-4)
    fr = np.abs((t % 1.0) - 0.5) * 2.0          # 0 on a line's centre, 1 half-way between lines
    return np.clip((shade - fr) / 0.12 + 0.5, 0, 1) * (np.asarray(shade) > 0.02) * m


def dot(cv, x, y, r, col='#120c08', hl=True):
    """Eye: dark dot with a small catch-light."""
    cv.over(col, ell(x, y, r, soft=0.8))
    if hl:
        cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.35, r * 0.38, soft=0.6) * 0.9)


def shade_low(cv, m, y0, y1, k=0.35):
    """Darken the lower part of a shape (belly shadow)."""
    cv.mul(m * vmask(y0, y1), k)


def ground_shadow(cv, cx, cy, rx, ry, k=0.35):
    cv.mul(ell(cx, cy, rx, ry, soft=3.0), k)


def mapper(cx, base, s, d=1, ang=0.0, piv=(0.0, 0.0), du=0.0, dv=0.0):
    """Local (u forward, v up; unit s) -> screen, rotated by ang degrees (+ = nose up) about piv, then shifted."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)

    def M(u, v):
        uu = piv[0] + (u - piv[0]) * ca - (v - piv[1]) * sa + du
        vv = piv[1] + (u - piv[0]) * sa + (v - piv[1]) * ca + dv
        return (cx + d * uu * s, base - vv * s)
    return M


def MP(M, pts):
    return [M(u, v) for (u, v) in pts]


def rotl(pts, ang, pu, pv):
    """Rotate local points by ang degrees (+ = counter-clockwise in the u-right / v-up frame) about (pu, pv)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(pu + (u - pu) * ca - (v - pv) * sa, pv + (u - pu) * sa + (v - pv) * ca) for (u, v) in pts]


def chain(start, angs, lens):
    """Joint chain in a local frame: angles from straight down, + = forward."""
    pts = [start]
    u, v = start
    for A, Ln in zip(angs, lens):
        r = math.radians(A)
        u += math.sin(r) * Ln
        v -= math.cos(r) * Ln
        pts.append((u, v))
    return pts


# ============================================================== HORSE
# local frame: ground v = 0, withers ~1.05, nose ~1.1 at u ~0.95, tail root at u ~ -0.53
H_BODY = [(0.57, 0.80), (0.50, 0.62), (0.34, 0.53), (0.05, 0.50), (-0.20, 0.53), (-0.32, 0.47), (-0.50, 0.50),
          (-0.585, 0.72), (-0.56, 0.90), (-0.46, 1.00), (-0.27, 1.04), (-0.02, 0.97), (0.20, 1.00), (0.34, 1.07), (0.48, 1.00)]
H_NECK = [(0.25, 1.00), (0.37, 1.16), (0.49, 1.32), (0.62, 1.45), (0.69, 1.44), (0.77, 1.35), (0.85, 1.25), (0.91, 1.17),
          (0.95, 1.11), (0.945, 1.06), (0.90, 1.05), (0.86, 1.05), (0.80, 1.09), (0.72, 1.15), (0.675, 1.21), (0.635, 1.225),
          (0.615, 1.10), (0.595, 0.94), (0.54, 0.80), (0.37, 0.86)]
H_CREST = [(0.62, 1.45), (0.49, 1.32), (0.37, 1.16), (0.24, 1.02)]
H_NPIV = (0.42, 0.95)
HPOSE = {
    'stand':  dict(nf=(0, 0, 25), ff=(-8, -4, 22), nh=(-25, 3, 25), fh=(-12, 9, 28)),
    'tap':    dict(nf=(72, -4, 22), ff=(-6, -2, 24), nh=(-25, 3, 25), fh=(-12, 9, 28)),
    'gallop': dict(nf=(62, 48, 58), ff=(-28, -48, -25), nh=(-8, 40, 52), fh=(-58, -62, -48)),
    'fly':    dict(nf=(78, 92, 98), ff=(60, 80, 88), nh=(-72, -96, -102), fh=(-56, -82, -92)),
    'rear':   dict(nf=(58, -48, -30), ff=(42, -62, -42), nh=(-78, -28, -12), fh=(-64, -16, 0)),
}
H_ATT = dict(nf=(0.40, 0.60), ff=(0.44, 0.62), nh=(-0.34, 0.58), fh=(-0.28, 0.60))
H_LEN = dict(f=(0.30, 0.21, 0.08), h=(0.29, 0.25, 0.08))
H_W = dict(f=(0.15, 0.085, 0.072, 0.066), h=(0.18, 0.095, 0.076, 0.066))


def horse(cv, cx, base, s, d=1, col='#8a4a24', mane=None, pose='stand', legs=None, neck=0.0, ang=0.0, lift=0.0,
          ground=True, tail='hang', ears='up', blaze=None, socks=(), sh=0.3, gloss=0.25, far=0.32, hoofc='#2a2420',
          bevel=None, ol=0.55, mouth=False, eye=True, lit=None, flow=0.0, parts=('far', 'tail', 'body', 'near')):
    """Side-view horse. s = height at the withers. Returns a dict of screen points and the silhouette mask."""
    P = dict(HPOSE[pose])
    if legs:
        P.update(legs)
    mane = mane or darken(col, 0.45)
    neckpts = rotl(H_NECK, neck, *H_NPIV)
    crest = rotl(H_CREST, neck, *H_NPIV)
    head_k = rotl([(0.735, 1.33), (0.925, 1.115), (0.62, 1.45), (0.95, 1.08), (0.905, 1.055), (0.70, 1.18),
                   (0.60, 1.47), (0.67, 1.45)], neck, *H_NPIV)
    legs_l = {}
    for k in ('nf', 'ff', 'nh', 'fh'):
        kind = k[1]
        legs_l[k] = chain(H_ATT[k], P[k], H_LEN[kind])
    # hooves (local quads) and grounding
    hooves = {}
    lows = []
    for k, pts in legs_l.items():
        (u0, v0), (u1, v1) = pts[-2], pts[-1]
        L = math.hypot(u1 - u0, v1 - v0) or 1e-6
        du_, dv_ = (u1 - u0) / L, (v1 - v0) / L
        nu, nv = -dv_, du_
        a0, a1 = 0.034, 0.044
        q = [(u1 + nu * a0, v1 + nv * a0), (u1 + du_ * 0.06 + nu * a1, v1 + dv_ * 0.06 + nv * a1),
             (u1 + du_ * 0.06 - nu * a1, v1 + dv_ * 0.06 - nv * a1), (u1 - nu * a0, v1 - nv * a0)]
        hooves[k] = q
    piv = (-0.40, 0.0)
    rot_ = lambda pts: rotl(pts, ang, *piv)
    if ground:
        lo = min(v for k in ('nf', 'ff', 'nh', 'fh') for (u, v) in rot_(hooves[k]))
        dv = -lo + lift
    else:
        dv = lift
    M = mapper(cx, base, s, d, ang, piv, 0.0, dv)
    body = blob(MP(M, H_BODY))
    nk = blob(MP(M, neckpts))
    # mane strip along the crest (+ flowing locks)
    cpts = crest
    outer, inner = [], []
    for i, (u, v) in enumerate(cpts):
        j0, j1 = cpts[max(i - 1, 0)], cpts[min(i + 1, len(cpts) - 1)]
        tu, tv = j1[0] - j0[0], j1[1] - j0[1]
        L = math.hypot(tu, tv) or 1e-6
        nu, nv = tv / L, -tu / L       # outward (up / back) normal of the crest for a forward-facing horse
        w = 0.055 + 0.02 * i / 3.0
        outer.append((u - nu * w * 0.9 - flow * 0.08 * i / 3.0, v - nv * w * 0.9 + flow * 0.02))
        inner.append((u + nu * 0.035, v + nv * 0.035))
    mane_m = poly(cr(MP(M, outer + inner[::-1]), 6))
    locks = Z()
    if flow:
        ls = []
        for i in range(4):
            t = (i + 0.35) / 4.0
            u = cpts[0][0] + (cpts[-1][0] - cpts[0][0]) * t
            v = cpts[0][1] + (cpts[-1][1] - cpts[0][1]) * t - 0.02
            wv = 0.025 * (1 if i % 2 else -1)
            pts = cr([(u, v), (u - 0.09 * flow, v + 0.03 * flow + wv), (u - 0.18 * flow, v + 0.01 * flow - wv),
                      (u - 0.24 * flow, v + 0.03 * flow)], 5, closed=False)
            ws = [s * (0.11 - 0.095 * (j / (len(pts) - 1)) ** 0.8) for j in range(len(pts))]
            ls.append((MP(M, pts), ws))
        locks = limbs(ls)
    fl = MP(M, rotl([(0.635, 1.47), (0.70, 1.40), (0.735, 1.37), (0.70, 1.44)], neck, *H_NPIV))
    forelock = poly(cr(fl, 6))
    # ears
    ear_far = poly(MP(M, rotl([(0.585, 1.455), (0.575, 1.60), (0.63, 1.47)], neck, *H_NPIV)))
    if ears == 'back':
        ear_near = poly(MP(M, rotl([(0.60, 1.46), (0.50, 1.55), (0.66, 1.46)], neck, *H_NPIV)))
    else:
        ear_near = poly(MP(M, rotl([(0.615, 1.45), (0.64, 1.61), (0.675, 1.445)], neck, *H_NPIV)))
    # tail
    tails = {'hang': ([(-0.53, 0.94), (-0.62, 0.82), (-0.65, 0.62), (-0.61, 0.42)], [0.07, 0.11, 0.12, 0.05]),
             'stream': ([(-0.53, 0.94), (-0.70, 0.96), (-0.88, 0.91), (-1.03, 0.95)], [0.07, 0.12, 0.12, 0.04]),
             'up': ([(-0.53, 0.95), (-0.68, 1.06), (-0.82, 1.00), (-0.90, 0.80)], [0.07, 0.12, 0.12, 0.05]),
             'swish': ([(-0.53, 0.94), (-0.66, 0.86), (-0.70, 0.66), (-0.78, 0.48)], [0.07, 0.11, 0.12, 0.05])}
    tp, tw = tails[tail] if isinstance(tail, str) else tail
    tail_m = limb(MP(M, tp), [w * s for w in tw])
    # legs
    def legmask(k):
        kind = k[1]
        return limb(MP(M, legs_l[k]), [w * s for w in H_W[kind]])
    out = dict(M=M)
    if 'far' in parts:
        fm = union(legmask('ff'), legmask('fh'))
        cv.shape(fm, darken(col, far), bevel=bevel or s * 0.03, gloss=gloss * 0.5, shadow=sh * 0.6, outline=ol)
        for k in ('ff', 'fh'):
            cv.shape(poly(MP(M, hooves[k])), darken(hoofc, 0.2), bevel=s * 0.012, gloss=0.2, shadow=0, outline=ol)
    cv.shape(ear_far, darken(col, 0.3), bevel=s * 0.015, gloss=0.1, shadow=0, outline=ol)
    if 'tail' in parts:
        cv.shape(tail_m, mane, bevel=s * 0.03, gloss=0.25, shadow=sh * 0.6, outline=ol)
        cv.mul(lines([(MP(M, tp)[i], MP(M, tp)[i + 1]) for i in range(len(tp) - 1)], 0.004) * tail_m, 0.25)
    near = union(legmask('nf'), legmask('nh'))
    m = union(body, nk, near)
    cv.shape(m, col, bevel=bevel or s * 0.07, gloss=gloss, shadow=sh, outline=ol)
    # soft modelling: belly / underside shade, shoulder and hip shading
    cv.mul(m * blob(MP(M, [(0.45, 0.62), (0.0, 0.56), (-0.35, 0.60), (-0.3, 0.50), (0.0, 0.47), (0.45, 0.52)]), 2.0), 0.22)
    cv.mul(curve(MP(M, [(0.30, 0.98), (0.40, 0.84), (0.42, 0.66)]), 0.012 * s, 2.0) * m, 0.18)
    cv.mul(curve(MP(M, [(-0.20, 1.0), (-0.30, 0.82), (-0.30, 0.64)]), 0.012 * s, 2.0) * m, 0.16)
    for k in ('nf', 'nh'):
        cv.shape(poly(MP(M, hooves[k])), hoofc, bevel=s * 0.012, gloss=0.3, shadow=0, outline=ol)
    for k in socks:
        sp = MP(M, legs_l[k][1:])
        cv.shape(inter(limb(sp, [w * s * 0.98 for w in H_W[k[1]][1:]]), limb(MP(M, legs_l[k][2:]), [0.09 * s, 0.09 * s])),
                 '#f2eee6', bevel=s * 0.02, gloss=0.2, shadow=0, outline=0)
    cv.shape(union(mane_m, locks, forelock), mane, bevel=s * 0.025, gloss=0.3, shadow=0.15, outline=ol * 0.8)
    cv.mul(lines([(M(*crest[i]), M(*crest[i + 1])) for i in range(len(crest) - 1)], 0.004) * mane_m, 0.2)
    cv.shape(ear_near, col, bevel=s * 0.015, gloss=0.2, shadow=0.1, outline=ol)
    cv.mul(poly(MP(M, rotl([(0.63, 1.47), (0.642, 1.575), (0.66, 1.47)], neck, *H_NPIV)), 0.8), 0.45)
    if blaze:
        bz = blob(MP(M, rotl([(0.70, 1.40), (0.76, 1.37), (0.90, 1.17), (0.93, 1.12), (0.90, 1.13), (0.72, 1.34)], neck, *H_NPIV)), 0.8)
        cv.over(blaze, bz * nk * 0.95)
    ex, ey = M(*head_k[0])
    if eye:
        dot(cv, ex, ey, 0.028 * s)
        cv.mul(arc(ex, ey, 0.04 * s, 0.035 * s, 200, 340, 0.008 * s), 0.3)
    nx_, ny_ = M(*head_k[1])
    cv.mul(ell(nx_, ny_, 0.022 * s, 0.016 * s, soft=0.8), 0.6)
    mx_, my_ = M(*head_k[4])
    if mouth:
        cv.mul(line([M(*head_k[3]), M(head_k[4][0] - 0.06, head_k[4][1] - 0.01)], 0.008 * s), 0.6)
    if lit is not None:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.008)
    out.update(mask=union(m, mane_m, tail_m), eye=(ex, ey), nose=M(*head_k[3]), nostril=(nx_, ny_), mouth=(mx_, my_),
               poll=M(*head_k[2]), jaw=M(*head_k[5]), withers=M(0.30, 1.05), back=M(0.0, 0.98), rump=M(-0.40, 1.02),
               chest=M(0.55, 0.80), belly=M(0.0, 0.52), girth=M(0.25, 0.53), tailroot=M(-0.53, 0.94),
               hoof={k: M(*legs_l[k][-1]) for k in legs_l}, knee={k: M(*legs_l[k][1]) for k in legs_l}, body=body, neckm=nk)
    return out


# ============================================================== GOOSE
def goose(cv, cx, base, s, d=1, pose='honk', col='#f7f5ef', bill='#f08a24', wings=1.0, neck=0.0, open_=True,
          sh=0.3, ol=0.5, lit=None, far_wing=True, wing_ang=0.0, shade='#b8c0cc'):
    """White farmyard goose, side view. s = body length. pose: honk (neck stretched up-forward), alert, low (hissing).
    wings: 0 folded .. 1 spread up and back. Returns dict with the silhouette mask and the bill tip."""
    M = mapper(cx, base, s, d)
    body = [(0.40, 0.56), (0.33, 0.38), (0.10, 0.27), (-0.22, 0.30), (-0.45, 0.40), (-0.62, 0.60), (-0.44, 0.63),
            (-0.12, 0.72), (0.18, 0.74), (0.34, 0.70)]
    necks = {'honk': [(0.26, 0.62), (0.38, 0.86), (0.47, 1.10), (0.52, 1.27)],
             'alert': [(0.26, 0.62), (0.36, 0.86), (0.35, 1.08), (0.41, 1.22)],
             'low': [(0.30, 0.60), (0.52, 0.66), (0.72, 0.64), (0.86, 0.66)]}
    npts = rotl(necks[pose], neck, 0.26, 0.62)
    hx, hy = npts[-1]
    hdir = {'honk': 28, 'alert': 8, 'low': 4}[pose] + neck
    hr = math.radians(hdir)
    ux, uy = math.cos(hr), math.sin(hr)
    nx_, ny_ = -uy, ux
    # far wing first
    def wing(sc, du_, dv_, ang):
        w = [(0.16, 0.70), (0.10, 0.92), (0.00, 1.10), (-0.20, 1.24), (-0.42, 1.32), (-0.50, 1.22), (-0.44, 1.12),
             (-0.54, 1.04), (-0.44, 0.96), (-0.50, 0.86), (-0.32, 0.80), (-0.16, 0.72)]
        w = [(0.10 + (u - 0.10) * sc + du_, 0.70 + (v - 0.70) * sc + dv_) for (u, v) in w]
        return rotl(w, ang, 0.10 + du_, 0.70 + dv_)
    if wings > 0 and far_wing:
        fw = blob(MP(M, wing(wings * 0.92, 0.10, 0.03, wing_ang - 14)))
        cv.shape(fw, mix(col, shade, 0.55), bevel=s * 0.04, gloss=0.15, shadow=sh * 0.5, outline=ol)
    # legs + webbed feet
    lg = limbs([(MP(M, [(0.04, 0.30), (0.06, 0.03)]), [0.06 * s, 0.045 * s]),
                (MP(M, [(-0.08, 0.30), (-0.10, 0.03)]), [0.06 * s, 0.045 * s])])
    ft = polys([MP(M, [(0.0, 0.0), (0.20, 0.0), (0.06, 0.06)]), MP(M, [(-0.15, 0.0), (0.05, 0.0), (-0.08, 0.06)])])
    cv.shape(union(lg, ft), bill, bevel=s * 0.015, gloss=0.3, shadow=sh * 0.6, outline=ol)
    # body + neck + head
    nm = limb(MP(M, cr(npts, 6, closed=False)), [s * w for w in np.linspace(0.20, 0.11, len(cr(npts, 6, closed=False)))])
    hm = ell(*M(hx + ux * 0.02, hy + uy * 0.02), 0.095 * s, 0.075 * s)
    m = union(blob(MP(M, body)), nm, hm)
    cv.shape(m, col, bevel=s * 0.07, gloss=0.3, shadow=sh, outline=ol)
    cv.over(shade, m * blob(MP(M, [(0.30, 0.40), (0.0, 0.29), (-0.40, 0.40), (-0.30, 0.34), (0.05, 0.27)]), 3.0) * 0.5)
    # bill (open or closed)
    bx, by = hx + ux * 0.085, hy + uy * 0.085
    def mand(a_off, L, th):
        r = math.radians(hdir + a_off)
        vx, vy = math.cos(r), math.sin(r)
        px, py = -vy, vx
        return [(bx + px * th, by + py * th), (bx + vx * L + px * th * 0.25, by + vy * L + py * th * 0.25),
                (bx + vx * L * 1.02, by + vy * L * 1.02), (bx - px * th * 0.2, by - py * th * 0.2)]
    if open_:
        up = mand(14, 0.15, 0.06)
        lo = [(u, v) for (u, v) in mand(-26, 0.13, -0.045)]
        cv.shape(poly(MP(M, [(bx, by), up[1], lo[1]])), '#7a1c1c', bevel=0, shadow=0, outline=ol)
        cv.shape(union(poly(MP(M, up)), poly(MP(M, lo))), bill, bevel=s * 0.015, gloss=0.4, shadow=0.1, outline=ol)
        tip = M(*up[2])
    else:
        bm = mand(-6, 0.13, 0.07)
        cv.shape(poly(MP(M, bm)), bill, bevel=s * 0.015, gloss=0.4, shadow=0.1, outline=ol)
        tip = M(*bm[2])
    ex, ey = M(hx + ux * 0.03 + nx_ * 0.025, hy + uy * 0.03 + ny_ * 0.025)
    dot(cv, ex, ey, 0.022 * s, '#16202c')
    # near wing: spread or folded
    if wings > 0:
        nw = blob(MP(M, wing(wings, 0.0, 0.0, wing_ang)))
        cv.shape(nw, col, bevel=s * 0.05, gloss=0.3, shadow=sh * 0.7, outline=ol)
        fe = []
        for i in range(5):
            t = i / 4.0
            p0 = wing(wings, 0, 0, wing_ang)[3 + 0]
            a_ = (-0.05 - 0.4 * t, 1.18 - 0.36 * t)
            b_ = (-0.32 - 0.16 * t, 1.26 - 0.40 * t)
            fe.append(rotl([((0.10 + (a_[0] - 0.10) * wings), 0.70 + (a_[1] - 0.70) * wings),
                            ((0.10 + (b_[0] - 0.10) * wings), 0.70 + (b_[1] - 0.70) * wings)], wing_ang, 0.10, 0.70))
        cv.mul(lines([MP(M, f) for f in fe], 0.006 * s) * nw, 0.22)
        cv.over(shade, nw * blob(MP(M, rotl([(0.10 + (u - 0.10) * wings, 0.70 + (v - 0.70) * wings) for (u, v) in
                                             [(-0.30, 1.30), (-0.50, 1.22), (-0.50, 0.90), (-0.30, 0.86), (-0.20, 1.10)]], wing_ang, 0.10, 0.70)), 2.0) * 0.45)
        m = union(m, nw)
    else:
        fw_ = blob(MP(M, [(0.22, 0.62), (0.0, 0.66), (-0.40, 0.62), (-0.60, 0.58), (-0.42, 0.48), (-0.10, 0.44), (0.16, 0.50)]))
        cv.shape(fw_, mix(col, shade, 0.25), bevel=s * 0.035, gloss=0.2, shadow=0.15, outline=ol * 0.7)
        cv.mul(lines([MP(M, [(-0.1 - 0.1 * i, 0.60), (-0.28 - 0.1 * i, 0.50)]) for i in range(3)], 0.005 * s) * fw_, 0.2)
    if lit is not None:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.007)
    return dict(mask=m, tip=tip, head=M(hx, hy))


# ============================================================== SMALL BIRD (honeyguide)
def songbird(cv, cx, base, s, d=1, back='#7a5a3c', chest='#efe4cc', beak='#3a3028', open_=True, sh=0.25, ol=0.5,
             lit=None, tilt=0.0):
    """Perched small bird, side view; feet at (cx, base). s = bird length."""
    M = mapper(cx, base, s, d, tilt, (0.0, 0.0))
    body = [(0.30, 0.50), (0.27, 0.32), (0.12, 0.19), (-0.12, 0.18), (-0.28, 0.28), (-0.30, 0.42), (-0.12, 0.54),
            (0.10, 0.62), (0.24, 0.62)]
    tail = [(-0.20, 0.42), (-0.48, 0.30), (-0.66, 0.20), (-0.68, 0.12), (-0.50, 0.14), (-0.20, 0.26)]
    cv.shape(lines([MP(M, [(0.04, 0.20), (0.06, 0.0), (0.14, -0.01)]), MP(M, [(-0.06, 0.20), (-0.06, 0.0), (0.02, -0.01)])],
                   0.025 * s), '#4a3a30', bevel=0, shadow=0.1, outline=ol * 0.6)
    tm = blob(MP(M, tail))
    cv.shape(tm, darken(back, 0.15), bevel=s * 0.03, gloss=0.15, shadow=sh * 0.5, outline=ol)
    hm = ell(*M(0.30, 0.66), 0.16 * s, 0.15 * s)
    m = union(blob(MP(M, body)), hm)
    cv.shape(m, back, bevel=s * 0.08, gloss=0.3, shadow=sh, outline=ol)
    ch = blob(MP(M, [(0.33, 0.62), (0.30, 0.48), (0.27, 0.32), (0.12, 0.19), (-0.02, 0.24), (0.06, 0.40), (0.20, 0.56)]), 1.2)
    cv.over(chest, ch * m * 0.95)
    cv.shape(ch * m, chest, bevel=s * 0.05, gloss=0.25, shadow=0, outline=0)
    wg = blob(MP(M, [(0.18, 0.56), (-0.02, 0.58), (-0.26, 0.46), (-0.44, 0.33), (-0.22, 0.30), (0.04, 0.36), (0.14, 0.44)]))
    cv.shape(wg, darken(back, 0.18), bevel=s * 0.03, gloss=0.2, shadow=0.1, outline=ol * 0.7)
    cv.over(lighten(back, 0.35), lines([MP(M, [(0.10 - 0.1 * i, 0.50 - 0.02 * i), (-0.16 - 0.08 * i, 0.38 - 0.03 * i)]) for i in range(3)], 0.006 * s) * wg * 0.6)
    if open_:
        up = [(0.42, 0.73), (0.64, 0.70), (0.43, 0.66)]
        lo = [(0.42, 0.63), (0.60, 0.55), (0.41, 0.58)]
        cv.shape(poly(MP(M, [(0.42, 0.68), (0.62, 0.69), (0.58, 0.56)])), '#c0404a', bevel=0, shadow=0, outline=ol)
        cv.shape(union(poly(MP(M, up)), poly(MP(M, lo))), beak, bevel=s * 0.01, gloss=0.3, shadow=0, outline=ol)
    else:
        cv.shape(poly(MP(M, [(0.42, 0.70), (0.62, 0.66), (0.42, 0.62)])), beak, bevel=s * 0.01, gloss=0.3, shadow=0, outline=ol)
    ex, ey = M(0.35, 0.70)
    dot(cv, ex, ey, 0.04 * s)
    if lit is not None:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.006)
    return dict(mask=union(m, tm), eye=(ex, ey))


# ============================================================== WOLF (lying, head on paws)
def wolf_lying(cv, cx, base, s, d=1, col='#8e8a84', pale='#ddd6ca', saddle='#55504a', eye='#e8b040', sh=0.3, ol=0.5,
               lit=None):
    """Young wolf lying flat with its chin on its front paws, ears up, watching. s = shoulder height (standing)."""
    M0 = mapper(cx, base, s, d)
    hk = 1.22

    def M(u, v):
        # the head group (u > 0.5) is drawn larger: scale about the paws
        if u > 0.5:
            return M0(0.56 + (u - 0.56) * hk, 0.04 + (v - 0.04) * hk)
        return M0(u, v)
    tp = cr([(-0.62, 0.26), (-0.84, 0.19), (-1.04, 0.11), (-1.17, 0.09)], 5, closed=False)
    tail = limb(MP(M, tp), [s * w for w in np.linspace(0.15, 0.13, len(tp))])
    cv.shape(tail, col, bevel=s * 0.05, gloss=0.15, shadow=sh * 0.6, outline=ol)
    cv.over(saddle, tail * blob(MP(M, [(-1.0, 0.2), (-1.3, 0.2), (-1.3, 0.0), (-1.0, 0.0)])) * 0.85)
    cv.mul(lines([MP(M, [(-0.75 - 0.08 * i, 0.22 - 0.03 * i), (-0.85 - 0.08 * i, 0.16 - 0.03 * i)]) for i in range(4)], 0.005 * s) * tail, 0.25)
    farleg = limb(MP(M, [(0.20, 0.10), (0.58, 0.04)]), [0.12 * s, 0.08 * s])
    cv.shape(farleg, darken(col, 0.3), bevel=s * 0.03, gloss=0.1, shadow=sh * 0.5, outline=ol)
    body = blob(MP(M, [(0.34, 0.42), (0.10, 0.50), (-0.20, 0.52), (-0.50, 0.48), (-0.70, 0.34), (-0.66, 0.12),
                       (-0.45, 0.03), (0.0, 0.03), (0.30, 0.06), (0.42, 0.22)]))
    thigh = blob(MP(M, [(-0.26, 0.36), (-0.50, 0.42), (-0.68, 0.24), (-0.55, 0.03), (-0.20, 0.02), (-0.14, 0.16)]))
    hp = ell(*M(-0.14, 0.035), 0.10 * s, 0.04 * s)
    ruff = blob(MP(M, [(0.30, 0.46), (0.56, 0.42), (0.68, 0.16), (0.42, 0.05), (0.22, 0.14)]))
    fleg = limb(MP(M, [(0.26, 0.13), (0.68, 0.05)]), [0.15 * s, 0.09 * s])
    paws = union(ell(*M(0.73, 0.045), 0.09 * s, 0.047 * s), ell(*M(0.63, 0.04), 0.08 * s, 0.04 * s))
    skull = ell(*M(0.66, 0.26), 0.16 * s, 0.14 * s)
    muz = blob(MP(M, [(0.70, 0.32), (0.86, 0.26), (0.98, 0.19), (0.98, 0.12), (0.80, 0.095), (0.62, 0.12)]))
    e1 = [(0.50, 0.33), (0.545, 0.495), (0.655, 0.375)]
    e2 = [(0.625, 0.385), (0.70, 0.515), (0.785, 0.36)]
    ears = polys([MP(M, e1), MP(M, e2)])
    m = union(body, thigh, ruff, fleg, paws, skull, muz, hp)
    cv.shape(ears, col, bevel=s * 0.02, gloss=0.2, shadow=sh * 0.5, outline=ol)
    cv.mul(polys([MP(M, [(0.535, 0.37), (0.555, 0.455), (0.625, 0.385)]), MP(M, [(0.655, 0.395), (0.70, 0.475), (0.755, 0.375)])]), 0.5)
    cv.shape(m, col, bevel=s * 0.07, gloss=0.25, shadow=sh, outline=ol)
    cv.over(saddle, blob(MP(M, [(0.24, 0.46), (-0.20, 0.53), (-0.58, 0.46), (-0.42, 0.40), (-0.10, 0.43), (0.20, 0.40)]), 3.0) * m * 0.75)
    cv.over(pale, blob(MP(M, [(0.76, 0.10), (0.98, 0.12), (0.92, 0.19), (0.72, 0.19), (0.60, 0.13)]), 1.5) * m * 0.9)
    cv.over(pale, blob(MP(M, [(0.62, 0.30), (0.70, 0.24), (0.64, 0.17), (0.56, 0.22)]), 1.5) * m * 0.6)
    cv.over(pale, blob(MP(M, [(0.40, 0.08), (0.20, 0.10), (-0.30, 0.05), (0.0, 0.03)]), 3.0) * m * 0.6)
    cv.over(pale, union(paws, hp) * 0.7)
    cv.shape(curve(MP(M, [(0.28, 0.13), (0.30, 0.28), (0.42, 0.38)]), 0.007 * s, 1.5) * m, darken(col, 0.3), bevel=0, shadow=0, outline=0)
    cv.mul(curve(MP(M, [(0.66, 0.15), (0.80, 0.125), (0.96, 0.14)]), 0.008 * s, 0.8), 0.45)
    nx_, ny_ = M(0.965, 0.165)
    cv.shape(ell(nx_, ny_, 0.034 * s, 0.026 * s), '#1a1614', bevel=s * 0.01, gloss=0.5, shadow=0, outline=0)
    ex, ey = M(0.755, 0.275)
    cv.shape(ell(ex, ey, 0.04 * s, 0.026 * s), eye, bevel=0, gloss=0, shadow=0, outline=0.6, ow=0.004)
    cv.over('#100c08', ell(ex + d * 0.01 * s, ey, 0.016 * s, 0.02 * s, soft=0.6))
    cv.add('#ffffff', ell(ex - d * 0.004 * s, ey - 0.009 * s, 0.007 * s, soft=0.5) * 0.9)
    cv.mul(curve(MP(M, [(0.70, 0.31), (0.75, 0.315), (0.80, 0.30)]), 0.009 * s, 0.8), 0.5)
    if lit is not None:
        rim(cv, union(m, ears), lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.008)
    return dict(mask=m, eye=(ex, ey), nose=(nx_, ny_), paw=M(0.72, 0.04))


# ============================================================== AKITA (sitting)
def akita(cv, cx, base, s, d=1, col='#e6cfa4', white='#f8f2e4', sh=0.3, ol=0.5, lit=None, look=0.0, metal=False,
          gloss=0.25):
    """Sitting Akita in side view with pricked ears and the tail curled over the back. s = height to the crown.
    look tilts the head up (+) or down (-) in degrees. metal=True paints it as one bronze tone (statue)."""
    M = mapper(cx, base, s, d)
    hp = lambda pts: rotl(pts, look, 0.10, 0.74)
    tpts = cr([(-0.29, 0.47), (-0.35, 0.59), (-0.29, 0.71), (-0.17, 0.72), (-0.12, 0.64), (-0.18, 0.585)], 5, closed=False)
    tail = union(limb(MP(M, tpts), [s * w for w in np.linspace(0.14, 0.085, len(tpts))]), ell(*M(-0.225, 0.635), 0.07 * s, 0.06 * s))
    farleg = limb(MP(M, [(0.08, 0.42), (0.10, 0.03)]), [0.10 * s, 0.08 * s])
    cv.shape(farleg, darken(col, 0.25), bevel=s * 0.03, gloss=gloss * 0.5, shadow=sh * 0.5, outline=ol)
    haunch = blob(MP(M, [(-0.05, 0.42), (-0.30, 0.44), (-0.42, 0.24), (-0.36, 0.04), (-0.05, 0.02), (0.06, 0.18)]))
    torso = blob(MP(M, [(0.25, 0.66), (0.23, 0.44), (0.14, 0.26), (-0.10, 0.22), (-0.30, 0.38), (-0.20, 0.62), (0.02, 0.76)]))
    fleg = limb(MP(M, [(0.16, 0.44), (0.18, 0.04)]), [0.13 * s, 0.09 * s])
    paws = union(ell(*M(0.22, 0.035), 0.075 * s, 0.037 * s), ell(*M(0.02, 0.03), 0.11 * s, 0.032 * s))
    neckm = blob(MP(M, [(0.02, 0.82), (0.26, 0.80), (0.27, 0.56), (0.0, 0.55)]))
    skull = ell(*M(*hp([(0.15, 0.87)])[0]), 0.155 * s, 0.135 * s)
    muz = blob(MP(M, hp([(0.24, 0.92), (0.36, 0.88), (0.43, 0.84), (0.43, 0.77), (0.30, 0.75), (0.20, 0.76)])))
    ears = polys([MP(M, hp([(0.03, 0.93), (0.05, 1.10), (0.15, 0.98)])), MP(M, hp([(0.12, 0.98), (0.19, 1.12), (0.25, 0.96)]))])
    m = union(haunch, torso, fleg, paws, neckm, skull, muz)
    if metal:
        allm = union(m, tail, ears)
        cv.shape(allm, col, bevel=s * 0.07, gloss=0.55, shadow=sh, outline=ol)
        cv.mul(curve(MP(M, [(-0.05, 0.42), (-0.10, 0.25), (-0.02, 0.10)]), 0.012 * s, 1.5) * m, 0.3)
        cv.mul(curve(MP(M, [(-0.30, 0.52), (-0.24, 0.64), (-0.14, 0.68)]), 0.012 * s, 1.5) * allm, 0.3)
    else:
        cv.shape(tail, col, bevel=s * 0.04, gloss=gloss, shadow=sh * 0.5, outline=ol)
        cv.shape(ears, col, bevel=s * 0.02, gloss=gloss, shadow=0.1, outline=ol)
        cv.shape(m, col, bevel=s * 0.07, gloss=gloss, shadow=sh, outline=ol)
        cv.shape(tail * sub(np.ones_like(tail), m), col, bevel=s * 0.04, gloss=gloss, shadow=0, outline=ol)
        cv.over(white, blob(MP(M, hp([(0.43, 0.80), (0.42, 0.76), (0.28, 0.74), (0.16, 0.76), (0.22, 0.84), (0.34, 0.85)])), 1.5) * m * 0.95)
        cv.over(white, blob(MP(M, [(0.27, 0.66), (0.25, 0.46), (0.18, 0.40), (0.13, 0.56), (0.20, 0.72)]), 2.0) * m * 0.9)
        cv.over(white, union(paws, limb(MP(M, [(0.18, 0.2), (0.18, 0.04)]), [0.1 * s, 0.09 * s])) * m * 0.75)
        cv.mul(curve(MP(M, [(-0.05, 0.42), (-0.10, 0.25), (-0.02, 0.10)]), 0.01 * s, 1.5) * m, 0.18)
        cv.mul(polys([MP(M, hp([(0.06, 0.95), (0.07, 1.05), (0.13, 0.98)])), MP(M, hp([(0.15, 0.99), (0.19, 1.07), (0.23, 0.97)]))]), 0.3)
    nx_, ny_ = M(*hp([(0.425, 0.815)])[0])
    cv.shape(ell(nx_, ny_, 0.03 * s, 0.025 * s), '#1c1612', bevel=s * 0.01, gloss=0.5, shadow=0, outline=0)
    ex, ey = M(*hp([(0.24, 0.885)])[0])
    if metal:
        cv.mul(ell(ex, ey, 0.025 * s, 0.017 * s, soft=0.8), 0.5)
    else:
        cv.over('#1a120c', ell(ex, ey, 0.026 * s, 0.02 * s, soft=0.7))
        cv.add('#ffffff', ell(ex - 0.006 * s, ey - 0.006 * s, 0.007 * s, soft=0.5) * 0.9)
    cv.mul(curve(MP(M, hp([(0.43, 0.77), (0.36, 0.765), (0.32, 0.78)])), 0.008 * s, 0.8), 0.5)
    if lit is not None:
        rim(cv, union(m, tail, ears), lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.008)
    return dict(mask=union(m, tail, ears), eye=(ex, ey), nose=(nx_, ny_), paw=M(0.22, 0.03))


# ============================================================== EMU
def emu(cv, cx, base, s, d=1, pose='run', col='#5c4834', tip='#9a8264', skin='#8fa2bc', legc='#6e6862', sh=0.3, ol=0.5,
        look_back=False, lid=0.0, lean=None, kick=1.0, lit=None):
    """Emu, side view. s = height of the head when standing. pose: run | stand.  look_back turns the neck back over the
    shoulder (the head then faces -d); lid 0..1 lowers the eyelid (bored look)."""
    lean = (14 if pose == 'run' else 4) if lean is None else lean
    M = mapper(cx, base, s, d, -lean, (0.0, 0.46))
    Mg = mapper(cx, base, s, d)
    # legs (ground frame): (hip, ankle, foot)
    if pose == 'run':
        lg = [((0.06, 0.48), (0.22, 0.30), (0.32, 0.05)), ((0.0, 0.48), (-0.20 * kick, 0.30), (-0.38 * kick, 0.18 + 0.06 * kick))]
    else:
        lg = [((0.05, 0.48), (-0.02, 0.25), (0.05, 0.02)), ((-0.04, 0.48), (-0.10, 0.25), (-0.06, 0.02))]
    for i, (hp_, ak, ft) in enumerate(lg[::-1]):
        c = legc if i == 1 else darken(legc, 0.3)
        lm = limb(MP(Mg, [hp_, ak, ft]), [0.07 * s, 0.05 * s, 0.045 * s])
        a = math.atan2(ft[1] - ak[1], ft[0] - ak[0])
        toes = lines([(Mg(*ft), Mg(ft[0] + 0.10 * math.cos(a + 1.2 * dd), ft[1] + 0.10 * math.sin(a + 1.2 * dd))) for dd in (-0.9, 0, 0.9)]
                     if pose == 'run' else [(Mg(*ft), Mg(ft[0] + 0.11 * k, ft[1] - 0.01)) for k in (0.6, 1.0, 1.2)], 0.03 * s)
        cv.shape(union(lm, toes), c, bevel=s * 0.015, gloss=0.2, shadow=sh * 0.5, outline=ol)
    body = blob(MP(M, [(0.32, 0.64), (0.22, 0.78), (0.0, 0.82), (-0.25, 0.78), (-0.42, 0.64), (-0.40, 0.48), (-0.22, 0.42),
                       (0.05, 0.44), (0.26, 0.52)]))
    if s > 0.2:
        shag = polys([MP(M, [(u - 0.06, 0.47 + 0.03 * math.sin(u * 30)), (u + 0.0, 0.37 + 0.02 * math.cos(u * 23)), (u + 0.06, 0.47)])
                      for u in np.arange(-0.38, 0.22, 0.09)])
    else:
        shag = blob(MP(M, [(0.2, 0.5), (-0.1, 0.40), (-0.38, 0.46), (-0.1, 0.48)]))
    thighs = ell(*M(0.02, 0.50), 0.11 * s, 0.10 * s)
    # neck + head
    if look_back:
        npts = [(0.20, 0.70), (0.30, 0.88), (0.24, 1.02), (0.10, 1.06)]
        hd = -1
    elif pose == 'run' and s <= 0.2:
        npts = [(0.22, 0.70), (0.34, 0.92), (0.42, 1.06), (0.49, 1.10)]
        hd = 1
    elif pose == 'run':
        npts = [(0.22, 0.70), (0.40, 0.86), (0.50, 0.98), (0.56, 1.02)]
        hd = 1
    else:
        npts = [(0.20, 0.70), (0.30, 0.88), (0.30, 1.04), (0.32, 1.10)]
        hd = 1
    nc = cr(npts, 6, closed=False)
    nw = 1.0 if s > 0.2 else 1.5
    neckm = limb(MP(M, nc), [s * w * nw for w in np.linspace(0.11, 0.065, len(nc))])
    hx, hy = npts[-1]
    headm = ell(*M(hx, hy), 0.065 * s, 0.055 * s)
    beak = poly(MP(M, [(hx + hd * 0.03, hy + 0.03), (hx + hd * 0.15, hy - 0.005), (hx + hd * 0.14, hy - 0.02), (hx + hd * 0.03, hy - 0.03)]))
    feathers = union(body, shag, thighs)
    cv.shape(feathers, col, bevel=s * 0.05, gloss=0.15, shadow=sh, outline=ol)
    n = noise(cv.rng, 40, 2)
    cv.over(tip, feathers * np.clip((n - 0.45) * 3, 0, 1) * 0.55)
    cv.mul(lines([MP(M, [(u, 0.74 - 0.02 * abs(u)), (u - 0.07, 0.50)]) for u in np.arange(-0.30, 0.22, 0.10)], 0.006 * s) * feathers, 0.18)
    cv.shape(union(neckm, headm), skin, bevel=s * 0.03, gloss=0.3, shadow=sh * 0.5, outline=ol)
    if s > 0.2:
        cv.over(col, limb(MP(M, nc[:len(nc) // 2]), [s * 0.12] * (len(nc) // 2)) * 0.85)
    cv.mul(lines([MP(M, [(npts[1][0] - 0.02, npts[1][1] + 0.0), (npts[1][0] + 0.01, npts[1][1] - 0.04)]),
                  MP(M, [(npts[2][0], npts[2][1]), (npts[2][0] + 0.02, npts[2][1] - 0.04)])], 0.005 * s), 0.25)
    cv.over(darken(col, 0.3), ell(*M(hx - hd * 0.01, hy + 0.035), 0.06 * s, 0.03 * s) * headm * 0.8)
    cv.shape(beak, '#2c2824', bevel=s * 0.01, gloss=0.3, shadow=0, outline=ol)
    ex, ey = M(hx + hd * 0.02, hy + 0.012)
    r = 0.026 * s
    cv.over('#f4ecd8', ell(ex, ey, r * 1.15, soft=0.7))
    cv.over('#b8542a', ell(ex + hd * d * r * 0.25, ey, r * 0.8, soft=0.6))
    cv.over('#100c08', ell(ex + hd * d * r * 0.3, ey, r * 0.38, soft=0.6))
    if lid > 0:
        cv.over(skin, ell(ex, ey, r * 1.25) * band(-1, ey - r * 1.2 + 2 * r * 1.2 * lid))
        cv.over('#1c1814', line([(ex - r * 1.25, ey - r * 1.2 + 2.4 * r * lid), (ex + r * 1.25, ey - r * 1.2 + 2.4 * r * lid)], 0.006 * s))
    if lit is not None:
        rim(cv, feathers, lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.007)
    return dict(mask=union(feathers, neckm, headm), head=M(hx, hy), eye=(ex, ey))


# ============================================================== BEAR (upright, carrying a crate)
def bear_with_crate(cv, cx, base, s, col='#7a4e2c', muzzle='#c8a070', crate='#a8743c', sh=0.3, ol=0.55, lit=None, tilt=-6,
                    step=0.05):
    """Big brown bear standing on its hind legs, seen from the front, hugging a long ammunition crate. s = height."""
    M = mapper(cx, base, s, 1)
    feet = union(ell(*M(-0.15, 0.03 + step), 0.12 * s, 0.05 * s), ell(*M(0.15, 0.03), 0.12 * s, 0.05 * s))
    legs = union(ell(*M(-0.14, 0.11 + step), 0.11 * s, 0.12 * s), ell(*M(0.14, 0.11), 0.11 * s, 0.12 * s))
    body = blob(MP(M, [(0.0, 0.80), (0.22, 0.72), (0.30, 0.46), (0.24, 0.17), (0.0, 0.10), (-0.24, 0.17), (-0.30, 0.46),
                       (-0.22, 0.72)]))
    ears = union(ell(*M(-0.125, 0.955), 0.06 * s), ell(*M(0.125, 0.955), 0.06 * s))
    headm = ell(*M(0.0, 0.83), 0.17 * s, 0.145 * s)
    m = union(feet, legs, body, ears, headm)
    cv.shape(m, col, bevel=s * 0.07, gloss=0.2, shadow=sh, outline=ol)
    n = noise(cv.rng, 30, 2)
    cv.over(lighten(col, 0.25), m * np.clip((n - 0.5) * 3, 0, 1) * 0.35)
    cv.over(darken(col, 0.4), union(ell(*M(-0.125, 0.955), 0.03 * s), ell(*M(0.125, 0.955), 0.03 * s)) * 0.8)
    cv.over(lighten(col, 0.15), blob(MP(M, [(0.0, 0.66), (0.16, 0.56), (0.18, 0.30), (0.0, 0.22), (-0.18, 0.30), (-0.16, 0.56)]), 3.0) * body * 0.5)
    # face
    cv.shape(ell(*M(0.0, 0.77), 0.085 * s, 0.065 * s), muzzle, bevel=s * 0.03, gloss=0.3, shadow=0.1, outline=ol * 0.6)
    cv.shape(ell(*M(0.0, 0.80), 0.035 * s, 0.025 * s), '#1a1410', bevel=s * 0.012, gloss=0.6, shadow=0, outline=0)
    cv.over('#2a1810', arc(*M(0.0, 0.745), 0.04 * s, 0.025 * s, 20, 160, 0.008 * s))
    cv.over('#c84a48', ell(*M(0.0, 0.725), 0.02 * s, 0.012 * s, soft=0.6) * 0.9)
    for sx in (-1, 1):
        dot(cv, *M(sx * 0.065, 0.865), 0.017 * s)
    # crate across the chest, then the arms over it
    cxp, cyp = M(0.04, 0.47)
    cm = rot(rrect(cxp - 0.52 * s, cyp - 0.075 * s, cxp + 0.52 * s, cyp + 0.075 * s, 0.01 * s), tilt, cxp, cyp)
    cv.shape(cm, crate, bevel=s * 0.02, gloss=0.25, shadow=0.35, outline=ol)
    bands = Z()
    for k in (-0.40, -0.12, 0.16, 0.42):
        bands = union(bands, rect(cxp + k * s - 0.012 * s, cyp - 0.08 * s, cxp + k * s + 0.012 * s, cyp + 0.08 * s))
    cv.mul(rot(bands, tilt, cxp, cyp) * cm, 0.35)
    cv.mul(rot(rect(cxp - 0.52 * s, cyp - 0.004 * s, cxp + 0.52 * s, cyp + 0.004 * s), tilt, cxp, cyp) * cm, 0.25)
    for k in (-0.52, 0.52):
        hx_ = cxp + k * s * math.cos(math.radians(tilt))
        hy_ = cyp - k * s * math.sin(math.radians(tilt))
        cv.shape(ell(hx_, hy_, 0.018 * s, 0.04 * s), darken(crate, 0.4), bevel=0.004, shadow=0, outline=ol * 0.6)
    arms = limbs([(MP(M, [(-0.22, 0.68), (-0.30, 0.56), (-0.20, 0.49)]), [0.13 * s, 0.12 * s, 0.11 * s]),
                  (MP(M, [(0.22, 0.68), (0.31, 0.58), (0.24, 0.45)]), [0.13 * s, 0.12 * s, 0.11 * s])])
    cv.shape(arms, col, bevel=s * 0.04, gloss=0.2, shadow=0.25, outline=ol)
    for (u, v) in ((-0.19, 0.49), (0.24, 0.44)):
        cv.shape(ell(*M(u, v), 0.06 * s, 0.045 * s), darken(col, 0.1), bevel=s * 0.02, gloss=0.2, shadow=0.1, outline=ol)
        cv.mul(lines([(M(u - 0.03 + 0.03 * i, v - 0.02), M(u - 0.03 + 0.03 * i, v + 0.02)) for i in range(3)], 0.005 * s), 0.35)
    if lit is not None:
        rim(cv, union(m, arms), lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.008)
    return dict(mask=union(m, arms, cm), head=M(0.0, 0.83))


# ============================================================== CAT (sitting, front view)
def cat_front(cv, cx, base, s, col='#e38c3e', stripe='#b8601e', white='#f6e8d4', sash='#c8302c', sash2='#f0c850', eye='#9cc040',
              sh=0.3, ol=0.55, lit=None, lid=0.45):
    """Big ginger cat sitting upright, seen from the front, with a ceremonial sash. s = height to the ear tips."""
    M = mapper(cx, base, s, 1)
    stub = limb(MP(M, [(0.22, 0.10), (0.33, 0.13)]), [0.08 * s, 0.075 * s])
    cv.shape(stub, col, bevel=s * 0.02, gloss=0.2, shadow=0.2, outline=ol)
    body = blob(MP(M, [(0.0, 0.62), (0.18, 0.56), (0.27, 0.32), (0.26, 0.08), (0.10, 0.0), (-0.10, 0.0), (-0.26, 0.08),
                       (-0.27, 0.32), (-0.18, 0.56)]))
    haun = union(ell(*M(-0.20, 0.12), 0.10 * s, 0.12 * s), ell(*M(0.20, 0.12), 0.10 * s, 0.12 * s))
    headm = ell(*M(0.0, 0.69), 0.215 * s, 0.17 * s)
    ears = polys([MP(M, [(-0.19, 0.74), (-0.15, 0.98), (-0.04, 0.84)]), MP(M, [(0.19, 0.74), (0.15, 0.98), (0.04, 0.84)])])
    m = union(body, haun, headm, ears)
    cv.shape(m, col, bevel=s * 0.06, gloss=0.2, shadow=sh, outline=ol)
    cv.over('#e8a0a0', polys([MP(M, [(-0.16, 0.79), (-0.145, 0.92), (-0.08, 0.83)]), MP(M, [(0.16, 0.79), (0.145, 0.92), (0.08, 0.83)])]) * 0.7)
    st = []
    for k in (-0.05, 0.0, 0.05):
        st.append(MP(M, [(k, 0.84), (k * 1.3, 0.77)]))
    for sx in (-1, 1):
        for i in range(3):
            st.append(MP(M, [(sx * 0.27, 0.40 - i * 0.09), (sx * 0.17, 0.42 - i * 0.09)]))
        st.append(MP(M, [(sx * 0.21, 0.70), (sx * 0.14, 0.69)]))
    cv.over(stripe, lines(st, 0.022 * s) * m * 0.8)
    cv.over(white, blob(MP(M, [(0.0, 0.50), (0.11, 0.42), (0.10, 0.12), (0.0, 0.06), (-0.10, 0.12), (-0.11, 0.42)]), 2.0) * m * 0.9)
    legs = limbs([(MP(M, [(-0.07, 0.36), (-0.07, 0.04)]), [0.09 * s, 0.08 * s]), (MP(M, [(0.07, 0.36), (0.07, 0.04)]), [0.09 * s, 0.08 * s])])
    cv.shape(legs, col, bevel=s * 0.03, gloss=0.2, shadow=0.15, outline=ol * 0.8)
    cv.over(white, union(ell(*M(-0.075, 0.03), 0.06 * s, 0.035 * s), ell(*M(0.075, 0.03), 0.06 * s, 0.035 * s)))
    cv.over(white, blob(MP(M, [(0.0, 0.66), (0.09, 0.62), (0.07, 0.56), (0.0, 0.55), (-0.07, 0.56), (-0.09, 0.62)]), 1.5) * 0.95)
    # sash over the shoulder
    sm = ribbon([M(-0.20, 0.56), M(-0.02, 0.38), M(0.20, 0.17)], 0.07 * s, 0.075 * s)
    cv.shape(sm * m, sash, bevel=s * 0.015, gloss=0.4, shadow=0.15, outline=ol * 0.7)
    cv.over(sash2, sub(sm, ribbon([M(-0.20, 0.56), M(-0.02, 0.38), M(0.20, 0.17)], 0.045 * s, 0.05 * s)) * m * 0.9)
    cv.shape(ell(*M(0.14, 0.23), 0.035 * s), sash2, bevel=s * 0.012, gloss=0.6, shadow=0.1, outline=ol * 0.6)
    # face: calm half-closed eyes, pink nose, whiskers
    for sx in (-1, 1):
        ex, ey = M(sx * 0.085, 0.71)
        cv.shape(ell(ex, ey, 0.045 * s, 0.032 * s), eye, bevel=0, gloss=0, shadow=0, outline=0.7, ow=0.004)
        cv.over('#140c06', ell(ex, ey, 0.010 * s, 0.028 * s, soft=0.6))
        cv.over(col, ell(ex, ey, 0.05 * s, 0.036 * s) * band(-1, ey - 0.032 * s + 0.064 * s * lid))
        cv.over('#3a2010', line([(ex - 0.046 * s, ey - 0.032 * s + 0.064 * s * lid), (ex + 0.046 * s, ey - 0.032 * s + 0.064 * s * lid)], 0.008 * s))
    cv.shape(poly(MP(M, [(-0.03, 0.645), (0.03, 0.645), (0.0, 0.615)])), '#d87a80', bevel=0.003, gloss=0.4, shadow=0, outline=0.4)
    cv.over('#5a3020', union(arc(*M(-0.022, 0.605), 0.022 * s, 0.015 * s, 0, 160, 0.006 * s), arc(*M(0.022, 0.605), 0.022 * s, 0.015 * s, 20, 180, 0.006 * s)))
    wh = []
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            wh.append([M(sx * 0.07, 0.62 + 0.01 * k), M(sx * 0.30, 0.64 + 0.04 * k)])
    cv.over('#fffaf0', lines(wh, 0.004 * s) * 0.85)
    if lit is not None:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3] if len(lit) > 3 else 0.5, 0.008)
    return dict(mask=m, head=M(0.0, 0.69))


# ============================================================== FARMYARD HEADS (balloon passengers)
def sheep_head(cv, x, y, s, wool='#f4efe2', face='#2a2420', sh=0.25, ol=0.55):
    """Front view: a woolly crown with a dark face and sideways ears. (x, y) = centre of the face, s = head width."""
    puffs = ells([(x + s * u, y + s * v, s * r, s * r) for (u, v, r) in
                  ((-0.32, -0.30, 0.22), (0.0, -0.42, 0.25), (0.32, -0.30, 0.22), (-0.42, 0.0, 0.2), (0.42, 0.0, 0.2),
                   (-0.18, -0.12, 0.2), (0.18, -0.12, 0.2))])
    cv.shape(puffs, wool, bevel=s * 0.1, gloss=0.3, shadow=sh, outline=ol)
    ears = polys([[(x - s * 0.22, y - s * 0.06), (x - s * 0.62, y + s * 0.02), (x - s * 0.24, y + s * 0.10)],
                  [(x + s * 0.22, y - s * 0.06), (x + s * 0.62, y + s * 0.02), (x + s * 0.24, y + s * 0.10)]])
    cv.shape(ears, face, bevel=s * 0.04, gloss=0.2, shadow=0.1, outline=ol)
    fm = blob([(x, y - s * 0.16), (x + s * 0.2, y - s * 0.02), (x + s * 0.15, y + s * 0.3), (x, y + s * 0.4),
               (x - s * 0.15, y + s * 0.3), (x - s * 0.2, y - s * 0.02)])
    cv.shape(fm, face, bevel=s * 0.08, gloss=0.25, shadow=0.15, outline=ol)
    cv.shape(ells([(x - s * 0.1, y - s * 0.16, s * 0.13, s * 0.11), (x + s * 0.1, y - s * 0.16, s * 0.13, s * 0.11),
                   (x, y - s * 0.22, s * 0.14, s * 0.1)]), wool, bevel=s * 0.06, gloss=0.3, shadow=0.15, outline=ol * 0.8)
    for sx in (-1, 1):
        cv.over('#f4ecd8', ell(x + sx * s * 0.09, y + s * 0.04, s * 0.05, s * 0.045, soft=0.6))
        cv.over('#0c0806', ell(x + sx * s * 0.085, y + s * 0.05, s * 0.025, s * 0.03, soft=0.6))
    cv.over('#5a4a44', union(ell(x - s * 0.05, y + s * 0.3, s * 0.025, s * 0.018), ell(x + s * 0.05, y + s * 0.3, s * 0.025, s * 0.018)))


def duck_head(cv, x, y, s, d=1, head='#2f7a4a', bill='#f2c040', ring='#f6f4ee', breast='#7a4a34', sh=0.25, ol=0.55):
    """Mallard drake head and neck in side view; (x, y) = head centre, s = head height."""
    cv.shape(blob([(x - d * s * 0.3, y + s * 0.3), (x + d * s * 0.25, y + s * 0.35), (x + d * s * 0.32, y + s * 0.9),
                   (x - d * s * 0.42, y + s * 0.9)]), breast, bevel=s * 0.12, gloss=0.25, shadow=sh, outline=ol)
    cv.shape(rect(x - s * 0.3, y + s * 0.30, x + s * 0.26, y + s * 0.4), ring, bevel=s * 0.04, gloss=0.3, shadow=0, outline=ol * 0.6)
    hm = union(ell(x, y, s * 0.42, s * 0.36), ell(x - d * s * 0.04, y + s * 0.2, s * 0.26, s * 0.2))
    cv.shape(hm, head, bevel=s * 0.14, gloss=0.6, shadow=0.2, outline=ol)
    bm = blob([(x + d * s * 0.3, y - s * 0.06), (x + d * s * 0.62, y - s * 0.02), (x + d * s * 0.82, y + s * 0.08),
               (x + d * s * 0.78, y + s * 0.18), (x + d * s * 0.32, y + s * 0.16)])
    cv.shape(bm, bill, bevel=s * 0.06, gloss=0.4, shadow=0.1, outline=ol)
    cv.mul(line([(x + d * s * 0.34, y + s * 0.08), (x + d * s * 0.78, y + s * 0.12)], s * 0.02), 0.4)
    dot(cv, x + d * s * 0.12, y - s * 0.08, s * 0.07)


def rooster_head(cv, x, y, s, d=1, comb='#d8282a', beak='#f0b030', hackle='#e08a2a', body='#7a2a1c', sh=0.25, ol=0.55):
    """Rooster head with comb, wattles and a ruff of golden hackles; (x, y) = head centre, s = head height."""
    hk = blob([(x - d * s * 0.35, y + s * 0.0), (x + d * s * 0.3, y + s * 0.2), (x + d * s * 0.4, y + s * 0.95),
               (x - d * s * 0.55, y + s * 0.95), (x - d * s * 0.5, y + s * 0.4)])
    cv.shape(hk, body, bevel=s * 0.12, gloss=0.3, shadow=sh, outline=ol)
    hl = polys([[(x + d * s * k, y + s * 0.15), (x + d * s * (k - 0.12), y + s * 0.85), (x + d * s * (k + 0.1), y + s * 0.4)]
                for k in (-0.38, -0.22, -0.06, 0.1, 0.24)])
    cv.shape(union(hl, ell(x - d * s * 0.05, y + s * 0.25, s * 0.38, s * 0.3)), hackle, bevel=s * 0.06, gloss=0.35, shadow=0.15, outline=ol * 0.8)
    cm = union(*[ell(x + d * s * k, y - s * 0.38 - s * 0.1 * (1 - abs(k) * 2.5), s * 0.11, s * 0.16) for k in (-0.24, -0.08, 0.08, 0.22)])
    cm = union(cm, rect(x - s * 0.3, y - s * 0.42, x + s * 0.3, y - s * 0.25))
    cv.shape(cm, comb, bevel=s * 0.05, gloss=0.4, shadow=0.15, outline=ol)
    hm = ell(x, y, s * 0.32, s * 0.3)
    cv.shape(hm, hackle, bevel=s * 0.1, gloss=0.3, shadow=0.15, outline=ol)
    cv.shape(union(ell(x + d * s * 0.2, y + s * 0.36, s * 0.09, s * 0.16), ell(x + d * s * 0.32, y + s * 0.3, s * 0.08, s * 0.13)),
             comb, bevel=s * 0.04, gloss=0.4, shadow=0.1, outline=ol)
    cv.shape(poly([(x + d * s * 0.26, y - s * 0.05), (x + d * s * 0.6, y + s * 0.06), (x + d * s * 0.26, y + s * 0.15)]), beak,
             bevel=s * 0.03, gloss=0.4, shadow=0.1, outline=ol)
    cv.over('#e84a3a', ell(x + d * s * 0.08, y - s * 0.02, s * 0.11, s * 0.1) * 0.6)
    dot(cv, x + d * s * 0.1, y - s * 0.04, s * 0.06)


# ============================================================== TARDIGRADE
def tardigrade(cv, cx, cy, s, d=1, col='#e6a898', inner='#b8686a', sh=0.25, ol=0.45, ang=0.0):
    """A plump eight-legged water bear in side view, translucent; (cx, cy) = body centre, s = body length."""
    M = mapper(cx, cy, s, d, ang, (0.0, 0.0))
    leg_u = [-0.34, -0.12, 0.10, 0.30]

    def legset(du, dv, L, w, splay):
        out, tips = [], []
        for i, u in enumerate(leg_u):
            if i == 0:      # the last pair sits at the hind end and points backwards
                a, b = (u + du - 0.08, -0.06 + dv), (u + du - 0.21 + splay * 0.5, -0.16 + dv)
            else:
                sp = 0.04 * (i - 1.5) + splay
                a, b = (u + du, -0.12 + dv), (u + du + sp, -0.12 + dv - L)
            out.append((MP(M, [a, b]), [w * s, w * 0.85 * s]))
            tips.append(b)
        return out, tips

    def claws(tips, dv):
        cl = []
        for (u, v) in tips:
            for k in (-1.0, 0.0, 1.0):
                p0 = (u + k * 0.025, v - 0.02)
                cl.append(MP(M, cr([p0, (u + k * 0.035 + 0.01, v - 0.075), (u + k * 0.035 + 0.05, v - 0.09)], 3, closed=False)))
        return lines(cl, 0.012 * s)
    lf, tf = legset(0.10, 0.04, 0.13, 0.10, -0.07)
    cv.shape(limbs(lf), darken(col, 0.2), bevel=s * 0.03, gloss=0.3, shadow=sh * 0.4, outline=ol)
    cv.over('#4a2a2a', claws(tf, 0.03) * 0.8)
    body = blob(MP(M, [(0.46, 0.02), (0.42, 0.12), (0.28, 0.20), (0.04, 0.24), (-0.22, 0.24), (-0.44, 0.19), (-0.55, 0.05),
                       (-0.50, -0.09), (-0.30, -0.16), (0.0, -0.17), (0.26, -0.15), (0.42, -0.08)]))
    tube = limb(MP(M, [(0.40, 0.0), (0.58, -0.035)]), [0.13 * s, 0.075 * s])
    ln, tn = legset(0.0, 0.0, 0.13, 0.12, 0.05)
    nl = limbs(ln)
    m = union(body, nl, tube)
    cv.shape(m, col, bevel=s * 0.09, gloss=0.55, shadow=sh, outline=ol)
    cv.over(inner, blob(MP(M, [(0.30, 0.05), (0.0, 0.11), (-0.34, 0.07), (-0.38, -0.05), (0.0, -0.08), (0.30, -0.05)]), 4.0) * body * 0.45)
    cv.over('#8a9a5a', blob(MP(M, [(0.12, 0.04), (-0.12, 0.07), (-0.24, 0.0), (-0.10, -0.05), (0.10, -0.03)]), 3.0) * body * 0.35)
    for u in (-0.32, -0.12, 0.08, 0.27):
        cv.mul(curve(MP(M, [(u + 0.04, 0.23), (u - 0.015, 0.05), (u + 0.035, -0.15)]), 0.016 * s, 1.2) * body, 0.3)
    cv.add('#ffffff', blob(MP(M, [(0.30, 0.17), (0.0, 0.22), (-0.30, 0.17), (-0.28, 0.13), (0.0, 0.17), (0.28, 0.12)]), 2.0) * body * 0.5)
    cv.add('#fff4f0', edge(body, 0.012) * 0.3)
    cv.over('#1c1010', claws(tn, 0.0) * 0.95)
    tx, ty = M(0.585, -0.036)
    cv.shape(ring(tx, ty, 0.026 * s, 0.038 * s, 0.014 * s), darken(col, 0.22), bevel=0.006 * s, gloss=0.4, shadow=0, outline=ol)
    for (u, v) in ((0.40, 0.10), (0.37, 0.115)):
        cv.over('#3a1c1c', ell(*M(u, v), 0.01 * s, soft=0.6))
    cv.over('#7a4a4a', ell(*M(0.33, 0.02), 0.05 * s, 0.035 * s, soft=1.0) * 0.5)
    return dict(mask=m)


# ============================================================== WOODCUT RHINOCEROS (black ink on cream paper)
def rhino_woodcut(cv, cx, base, s, d=-1, ink='#17120d', w=0.009, clip=None):
    """Fantastic armoured rhinoceros in the manner of a bold woodcut: riveted plates, scaly legs, a twisted little horn
    on the shoulders. Drawn as ink lines only (the paper shows through). s = body height, base = ground line."""
    M = mapper(cx, base, s, d)
    body = blob(MP(M, [(0.56, 0.46), (0.42, 0.22), (0.10, 0.16), (-0.30, 0.17), (-0.58, 0.30), (-0.66, 0.56), (-0.48, 0.78),
                       (-0.10, 0.86), (0.30, 0.90), (0.52, 0.84)]))
    headm = blob(MP(M, [(0.46, 0.84), (0.66, 0.74), (0.86, 0.54), (0.97, 0.38), (0.92, 0.28), (0.74, 0.30), (0.56, 0.40)]))
    horn = poly(cr(MP(M, [(0.86, 0.47), (0.94, 0.66), (1.02, 0.86), (0.99, 0.66), (0.95, 0.45)]), 6))
    hornlet = poly(MP(M, [(0.34, 0.89), (0.47, 1.04), (0.43, 0.88)]))
    ear = blob(MP(M, [(0.50, 0.82), (0.47, 0.96), (0.56, 0.86)]), n=6)
    legs = limbs([(MP(M, [(0.36, 0.26), (0.38, 0.0)]), [0.20 * s, 0.17 * s]), (MP(M, [(-0.38, 0.28), (-0.40, 0.0)]), [0.22 * s, 0.17 * s])])
    flegs = limbs([(MP(M, [(0.20, 0.24), (0.24, 0.02)]), [0.17 * s, 0.15 * s]), (MP(M, [(-0.20, 0.26), (-0.18, 0.02)]), [0.18 * s, 0.15 * s])])
    tail = curve(MP(M, [(-0.64, 0.56), (-0.72, 0.46), (-0.70, 0.34)]), 0.02 * s)
    allm = union(body, headm, horn, hornlet, ear, legs, flegs, tail)
    if clip is not None:
        allm = allm * clip
    L = Z()
    for m_ in (body, headm, horn, hornlet, ear, legs, flegs):
        L = union(L, edge(m_, w))
    L = union(L, tail)
    # plate seams (double lines) with rivets
    seams = [[(0.24, 0.92), (0.18, 0.60), (0.24, 0.20)], [(-0.30, 0.86), (-0.36, 0.56), (-0.28, 0.18)],
             [(0.50, 0.86), (0.44, 0.62), (0.50, 0.42)]]
    riv = []
    for sm in seams:
        L = union(L, curve(MP(M, sm), w * 1.3), curve(MP(M, [(u + 0.045, v) for (u, v) in sm]), w * 0.8))
        for t in np.linspace(0.12, 0.88, 6):
            pts = cr(sm, 8, closed=False)
            p = pts[int(t * (len(pts) - 1))]
            riv.append((M(p[0] + 0.022, p[1])[0], M(p[0] + 0.022, p[1])[1], 0.012 * s, 0.012 * s))
    # lower border of the armour: a scalloped hem along the belly
    hem = [(u, 0.30 + 0.04 * math.cos(u * 18)) for u in np.linspace(-0.55, 0.50, 18)]
    L = union(L, line(MP(M, hem), w * 1.2))
    for (u, v) in hem[1:-1:2]:
        riv.append((M(u, v + 0.04)[0], M(u, v + 0.04)[1], 0.01 * s, 0.01 * s))
    # scales on the legs and the hindquarters; wrinkles on the neck
    sc = []
    for (lu, top) in ((0.37, 0.26), (-0.39, 0.28), (0.22, 0.24), (-0.19, 0.26)):
        for v in np.arange(0.04, top, 0.055):
            for k in (-0.05, 0.0, 0.05):
                sc.append((M(lu + k + 0.02 * ((int(v * 100) // 5) % 2), v)[0], M(lu + k, v)[1], 0.018 * s, 0.014 * s))
    scm = sub(ells(sc), ells([(x, y - 0.006 * s, rx * 0.7, ry * 0.6) for (x, y, rx, ry) in sc]))
    L = union(L, scm * union(legs, flegs))
    L = union(L, lines([MP(M, [(0.52 + 0.04 * k, 0.80 - 0.05 * k), (0.62 + 0.04 * k, 0.70 - 0.07 * k)]) for k in range(4)], w * 0.8) * headm)
    # engraved hatching: line width follows the shading (dark underneath and away from the light)
    gx, gy = M(0.0, 0.0)
    top_y, bot_y = M(0.0, 0.9)[1], M(0.0, 0.15)[1]
    vm = vmask(top_y, bot_y)
    shade = 0.55 * np.clip((vm - 0.5) / 0.5, 0, 1) ** 1.2
    L = union(L, engrave(body, shade, s * 0.06, 75))
    L = union(L, engrave(headm, 0.45 * np.clip((vm - 0.55) / 0.45, 0, 1), s * 0.06, 60))
    L = union(L, engrave(flegs, 0.55, s * 0.055, 10), engrave(horn, 0.3, s * 0.045, 60))
    L = union(L, engrave(legs, 0.3 * vmask(bot_y, gy), s * 0.06, 10))
    # ground line with a little hatched shadow
    L = union(L, line([M(-0.85, 0.0), M(0.9, 0.0)], w), engrave(rect(min(M(-0.7, 0)[0], M(0.6, 0)[0]), gy, max(M(-0.7, 0)[0], M(0.6, 0)[0]), gy + 0.05 * s), 0.5, s * 0.06, 0) * (1 - union(legs, flegs)))
    # dappled spots on the shoulder plate, eye, nostril, horn rings
    spots = ells([(M(u, v)[0], M(u, v)[1], 0.014 * s, 0.014 * s) for u in (0.0, 0.08, -0.08, 0.04, -0.04, -0.14, 0.12)
                  for v in ((0.62, 0.72, 0.52)[int(abs(u * 100)) % 3],)])
    L = union(L, spots * body)
    L = union(L, ells(riv))
    L = union(L, lines([MP(M, [(0.88 + 0.03 * k, 0.52 + 0.08 * k), (0.95 + 0.025 * k, 0.50 + 0.08 * k)]) for k in range(3)], w * 0.8) * horn)
    L = union(L, curve(MP(M, [(0.38, 0.91), (0.42, 0.97), (0.40, 1.0)]), w * 0.7) * hornlet)
    ex, ey = M(0.70, 0.60)
    L = union(L, ell(ex, ey, 0.024 * s, 0.018 * s), ell(*M(0.92, 0.35), 0.016 * s, 0.01 * s))
    if clip is not None:
        L = L * clip
    cv.over(ink, np.clip(L, 0, 1) * 0.95)
    return allm


# ============================================================== people extras
SKIN = ('#e8b890', '#c88a60', '#a06a44', '#d8a07a', '#7a4a30', '#f0c8a0')


def hat(cv, kind, hx, hy, hr, col, d=1, ol=0.45):
    """Headwear drawn over a peg head (centre hx, hy, radius hr)."""
    if kind in ('wig', 'bonnet') and d:
        return KP.wear(cv, kind, hx, hy, hr, d, col, ol)
    if kind == 'wide':
        m = union(ell(hx, hy - hr * 0.55, hr * 1.9, hr * 0.3), ell(hx, hy - hr * 0.95, hr * 0.95, hr * 0.62) * band(-1, hy - hr * 0.55))
    elif kind == 'slouch':
        m = union(ell(hx, hy - hr * 0.5, hr * 1.75, hr * 0.26), ell(hx, hy - hr * 0.95, hr * 0.92, hr * 0.6) * band(-1, hy - hr * 0.5),
                  poly([(hx - d * hr * 1.75, hy - hr * 0.5), (hx - d * hr * 1.45, hy - hr * 1.45), (hx - d * hr * 0.7, hy - hr * 0.6)]))
    elif kind == 'beret':
        m = union(ell(hx - d * hr * 0.25, hy - hr * 0.7, hr * 1.3, hr * 0.5), ell(hx, hy - hr * 0.45, hr * 1.0, hr * 0.25))
    elif kind == 'peak':
        m = union(rect(hx - hr * 0.95, hy - hr * 1.25, hx + hr * 0.95, hy - hr * 0.45), ell(hx, hy - hr * 1.25, hr * 1.1, hr * 0.32),
                  ell(hx + d * hr * 0.95, hy - hr * 0.45, hr * 0.65, hr * 0.16))
    elif kind == 'skull':
        m = ell(hx, hy - hr * 0.42, hr * 1.1, hr * 0.78) * band(-1, hy - hr * 0.22)
    elif kind == 'wig':
        m = union(ell(hx - d * hr * 0.12, hy - hr * 0.38, hr * 1.12, hr * 0.85) * band(-1, hy + hr * 0.05),
                  ell(hx - d * hr * 0.85, hy + hr * 0.15, hr * 0.38, hr * 0.42), ell(hx - d * hr * 0.75, hy + hr * 0.75, hr * 0.32, hr * 0.38),
                  ell(hx + d * hr * 0.55, hy + hr * 0.1, hr * 0.3, hr * 0.32))
    elif kind == 'crown':
        pts = [(hx - hr * 1.0, hy - hr * 0.45)]
        for i in range(5):
            x = hx - hr * 1.0 + hr * 0.5 * i
            pts += [(x + hr * 0.25, hy - hr * 1.35), (x + hr * 0.5, hy - hr * 0.95)]
        pts += [(hx + hr * 1.0, hy - hr * 0.45)]
        m = poly(pts[:-2] + [(hx + hr * 1.0, hy - hr * 1.0), (hx + hr * 1.0, hy - hr * 0.45)])
    elif kind == 'laurel':
        m = Z()
        for i in range(7):
            a = math.radians(200 + 20 * i)
            m = union(m, ell(hx + hr * 1.0 * math.cos(a), hy - hr * 0.1 + hr * 0.95 * math.sin(a), hr * 0.3, hr * 0.18))
    elif kind == 'helmet':
        m = union(ell(hx, hy - hr * 0.5, hr * 1.12, hr * 0.95) * band(-1, hy - hr * 0.1), ell(hx, hy - hr * 0.15, hr * 1.25, hr * 0.18),
                  poly([(hx - d * hr * 0.9, hy - hr * 1.1), (hx - d * hr * 0.2, hy - hr * 1.75), (hx + d * hr * 0.6, hy - hr * 1.45), (hx + d * hr * 0.3, hy - hr * 1.15)]))
    elif kind == 'top':
        m = union(rect(hx - hr * 0.8, hy - hr * 2.0, hx + hr * 0.8, hy - hr * 0.5), ell(hx, hy - hr * 0.5, hr * 1.4, hr * 0.22))
    elif kind == 'bonnet':
        m = union(ell(hx - d * hr * 0.15, hy - hr * 0.25, hr * 1.35, hr * 1.15) * band(-1, hy + hr * 0.3), ell(hx + d * hr * 0.3, hy - hr * 0.9, hr * 0.9, hr * 0.5))
    else:
        return
    cv.shape(m, col, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=ol, ow=0.004)
    return m


def beard(cv, hx, hy, hr, d=1, col='#f2f0ea', long_=1.0, ol=0.4):
    m = blob([(hx - d * hr * 0.75, hy + hr * 0.05), (hx + d * hr * 0.95, hy + hr * 0.1), (hx + d * hr * 0.55, hy + hr * (0.8 + 0.6 * long_)),
              (hx + d * hr * 0.05, hy + hr * (1.1 + 0.8 * long_)), (hx - d * hr * 0.45, hy + hr * (0.7 + 0.4 * long_))])
    cv.shape(m, col, bevel=hr * 0.3, gloss=0.2, shadow=0.1, outline=ol, ow=0.004)
    return m


def face(cv, hx, hy, hr, d=1, mood='plain', col='#2a1a12'):
    """Tiny features on a peg head: eye dot plus a mood mark (frown, open = shout / gape, smile)."""
    ex, ey = hx + d * hr * 0.45, hy - hr * 0.08
    if mood in ('laugh', 'grin'):
        cv.over(col, arc(ex, ey + hr * 0.06, hr * 0.16, hr * 0.12, 200, 340, hr * 0.12))
    else:
        cv.over(col, ell(ex, ey, hr * 0.13, hr * 0.16, soft=0.6))
    if mood == 'grin':
        cv.over('#fff8f0', pie(hx + d * hr * 0.5, hy + hr * 0.28, hr * 0.32, 0, 180))
        cv.over(col, arc(hx + d * hr * 0.5, hy + hr * 0.28, hr * 0.32, hr * 0.32, 0, 180, hr * 0.08))
    if mood == 'frown':
        cv.over(col, line([(ex - d * hr * 0.3, ey - hr * 0.42), (ex + d * hr * 0.25, ey - hr * 0.25)], hr * 0.16))
        cv.over(col, line([(hx + d * hr * 0.35, hy + hr * 0.55), (hx + d * hr * 0.8, hy + hr * 0.45)], hr * 0.12))
    elif mood == 'open':
        cv.over('#5a1a14', ell(hx + d * hr * 0.6, hy + hr * 0.45, hr * 0.2, hr * 0.26, soft=0.6))
    elif mood == 'smile':
        cv.over(col, arc(hx + d * hr * 0.55, hy + hr * 0.25, hr * 0.28, hr * 0.22, 20, 160, hr * 0.12))
    elif mood == 'laugh':
        cv.over('#5a1a14', pie(hx + d * hr * 0.5, hy + hr * 0.22, hr * 0.4, 0, 180))
        cv.over('#e86a6a', ell(hx + d * hr * 0.5, hy + hr * 0.48, hr * 0.18, hr * 0.08, soft=0.6))


def mini_crowd(cv, xs, base, s, cols, rng, up=0.7, skin=SKIN, sh=0.15, ol=0.45, jit=0.012, hats=None):
    """A row of small people, most with arms raised (cheering), drawn in a few union passes."""
    groups = {}
    heads = []
    for i, x in enumerate(xs):
        x = x + (rng.random() - 0.5) * jit
        b = base + (rng.random() - 0.5) * s * 0.12
        dd = 1 if rng.random() < 0.5 else -1
        a1 = 140 + 40 * rng.random() if rng.random() < up else 10 + 20 * rng.random()
        a2 = 140 + 40 * rng.random() if rng.random() < up else 10 + 20 * rng.random()
        m, hand = fig(x, b, s, dd, a1, a2)
        c = cols[i % len(cols)]
        groups[c] = union(groups[c], m) if c in groups else m
        heads.append((x, b - s * 0.9, s * 0.085, s * 0.09, skin[int(rng.integers(0, len(skin)))]))
    for c, m in groups.items():
        cv.shape(m, c, bevel=max(0.003, s * 0.03), gloss=0.2, shadow=sh, outline=ol, ow=0.004)
    byskin = {}
    for (x, y, rx, ry, sk) in heads:
        byskin.setdefault(sk, []).append((x, y, rx, ry))
    for sk, es in byskin.items():
        cv.shape(ells(es), sk, bevel=s * 0.03, gloss=0.25, shadow=0, outline=ol, ow=0.004)
    if hats:
        for i, (x, y, rx, ry, sk) in enumerate(heads):
            k, c = hats[i % len(hats)]
            if k:
                hat(cv, k, x, y, rx, c, ol=ol)
    return heads


def bone(cv, x, y, L, ang=0.0, col='#efe6d0', ol=0.5):
    a = math.radians(ang)
    ux, uy = math.cos(a) * L / 2, math.sin(a) * L / 2
    r = L * 0.13
    m = union(line([(x - ux, y - uy), (x + ux, y + uy)], L * 0.14),
              ell(x - ux - uy * 0.35, y - uy + ux * 0.35, r), ell(x - ux + uy * 0.35, y - uy - ux * 0.35, r),
              ell(x + ux - uy * 0.35, y + uy + ux * 0.35, r), ell(x + ux + uy * 0.35, y + uy - ux * 0.35, r))
    cv.shape(m, col, bevel=L * 0.06, gloss=0.35, shadow=0.2, outline=ol, ow=0.004)
    return m


# ==== SCENES BELOW ====
# ============================================================== 1. The wolf at the fire (Prehistoric)
def hz_qz_wolf_at_the_fire():
    cv = Canvas(4101)
    cv.fill(vgrad('#04081a', '#1c2c5e', 0.0, 0.58))
    K.stars(cv, 70, region=lambda x, y: y < 0.5)
    cv.glow(ell(0.80, 0.15, 0.04), '#9fb8ff', 0.06, 0.6)
    cv.over('#eef2ff', sub(ell(0.80, 0.15, 0.042, soft=1.2), ell(0.826, 0.135, 0.038, soft=1.2)))
    K.mountains(cv, 0.52, '#3a4c84', n=4, height=0.30, snow=True, jitter=0.6)
    cv.over('#1c2a5a', band(0.2, 0.6) * vmask(0.2, 0.55) * 0.35)
    K.hills(cv, 0.53, '#22346a', 0.03, seed_scale=3, soft=1.5)
    K.hills(cv, 0.57, '#2e4278', 0.02, seed_scale=5, soft=1.5)
    cv.over(vgrad('#5c74ae', '#26325e', 0.58, 1.0), band(0.6, 1.1, 2.0))
    n = noise(cv.rng, 18, 2)
    cv.add('#c8d8ff', band(0.6, 1.1) * np.clip((n - 0.6) * 3, 0, 1) * 0.15)
    fx, fy = 0.25, 0.83
    # hide tent with a smoke hole, behind the hearth
    K.tent(cv, 0.12, 0.70, 0.40, col='#8a6038', dark='#120804')
    cv.shape(lines([((0.10, 0.32), (0.14, 0.26)), ((0.14, 0.32), (0.10, 0.26))], 0.01), '#5a3a20', bevel=0, shadow=0, outline=0.4)
    # darkness away from the fire, warm light near it
    L = rmask(fx, fy - 0.08, 0.78)
    cv.mul(np.clip(1 - L * 1.3, 0, 1), 0.4)
    cv.add('#ff8a30', L ** 2 * 0.55)
    # the old man with the spear, frowning across the fire
    hand, m, (hx, hy, hr) = person(cv, 0.095, 0.86, 0.36, '#6a4426', skin='#a87050', d=1, arm=(35, 125), arm2=12, robe=0.12,
                                   robec='#5a3a20', hat='hood', hatc='#d8ccb8')
    beard(cv, hx + 0.012, hy + 0.004, hr * 0.85, 1, '#ece8e0', 0.8)
    face(cv, hx + 0.008, hy, hr * 0.8, 1, 'frown')
    thin(cv, line([(hand[0] + 0.004, 0.89), (hand[0] - 0.004, 0.36)], 0.012), '#6a4a2a', sh=0.2, ol=0.5)
    cv.shape(poly([(hand[0] - 0.02, 0.37), (hand[0] - 0.006, 0.29), (hand[0] + 0.012, 0.37)]), '#c8c4bc', bevel=0.006, shadow=0, outline=0.5)
    rim(cv, m, '#ffa040', 1, -0.2, 0.8, 0.008)
    # hearth
    st = [(fx + 0.12 * math.cos(a), fy + 0.03 * math.sin(a), 0.024, 0.016) for a in np.linspace(0, 6.283, 11)[:-1]]
    cv.shape(ells(st), '#5a4a40', bevel=0.01, gloss=0.2, shadow=0.2)
    cv.add('#ff9a40', ells(st) * 0.45)
    cv.shape(lines([((fx - 0.09, fy + 0.012), (fx + 0.08, fy - 0.03)), ((fx + 0.09, fy + 0.012), (fx - 0.07, fy - 0.03))], 0.022),
             '#3a2414', bevel=0.006, shadow=0, outline=0.4)
    cv.glow(ell(fx, fy - 0.1, 0.08), '#ff9030', 0.12, 0.5)
    K.flame(cv, fx, fy, 0.27, glow=False)
    cv.add('#ffe0a0', ell(fx, fy - 0.07, 0.05, 0.08, soft=4.0) * 0.5)
    sparkles(cv, 30, fx - 0.1, fy - 0.5, fx + 0.12, fy - 0.26, '#ffc060', 0.002, 0.005, a=1.0, glow=0.6)
    # the child crouching, holding out a bone
    hand, m, (hx, hy, hr) = sitter(cv, 0.38, 0.93, 0.27, '#7a5232', '#b07a50', d=1, arm='fwd', hat='hair', hatc='#2a1a10')
    rim(cv, m, '#ffa040', -1, -0.3, 0.9, 0.009)
    face(cv, hx, hy, hr, 1, 'smile')
    bone(cv, hand[0] + 0.03, hand[1] - 0.008, 0.07, -12)
    # the young wolf at the edge of the light, chin on its paws, watching
    w = wolf_lying(cv, 0.78, 0.93, 0.22, d=-1, col='#9a9690', pale='#e2dcd2', saddle='#56524e', lit=('#ffa050', -1, -0.4, 0.8))
    cv.mul(w['mask'] * hmask(0.68, 0.95), 0.4)
    cv.add('#ff9a50', w['mask'] * hmask(0.72, 0.52) * 0.3)
    cv.glow(ell(w['eye'][0], w['eye'][1], 0.007), '#ffd070', 0.012, 0.6)
    return fin(cv)


ICONS['hz_qz_wolf_at_the_fire'] = hz_qz_wolf_at_the_fire


# ============================================================== 2. The honeyguide (Prehistoric)
def hz_qz_honeyguide():
    cv = Canvas(4102)
    cv.fill(vgrad('#eeb058', '#fbe6b4', 0.0, 0.62))
    cv.add('#fff4c8', rmask(0.86, 0.10, 0.6) ** 2 * 0.8)
    for (x, s_) in ((0.46, 0.09), (0.60, 0.06), (0.98, 0.08), (0.36, 0.05)):
        cv.shape(union(rect(x - 0.006, 0.61 - s_ * 0.8, x + 0.006, 0.62), ell(x, 0.61 - s_ * 0.85, s_ * 0.9, s_ * 0.22)),
                 '#9a8a50', bevel=0.004, shadow=0, outline=0.2)
    cv.over(vgrad('#dcb456', '#8a6a28', 0.60, 1.0), band(0.61, 1.1, 1.5))
    gr = lines([((x, 0.98), (x + 0.02 * math.sin(x * 40), 0.90 - 0.03 * abs(math.sin(x * 23)))) for x in np.arange(-0.02, 1.02, 0.018)], 0.006)
    cv.shape(gr, '#c8a040', bevel=0, shadow=0.1, outline=0.25)
    # the old tree with the bees' nest in its hollow
    trunk = blob([(-0.10, 1.05), (0.34, 1.05), (0.28, 0.86), (0.25, 0.55), (0.27, 0.20), (0.32, -0.05), (-0.06, -0.05), (-0.01, 0.40), (-0.05, 0.80)])
    cv.shape(trunk, '#8c7664', bevel=0.06, gloss=0.15, shadow=0.35)
    cv.mul(lines([((x, 1.0), (x + 0.02 * math.sin(x * 30), 0.6), (x - 0.01, 0.0)) for x in np.arange(0.0, 0.30, 0.045)], 0.006) * trunk, 0.25)
    cv.add('#ffd890', trunk * hmask(0.12, 0.32) * 0.18)
    hx_, hy_ = 0.18, 0.44
    cv.shape(ell(hx_, hy_, 0.06, 0.09), '#24160a', bevel=0.02, depth=-1.0, shadow=0, gloss=0, outline=0.6)
    for k in range(3):
        cv.shape(ell(hx_ - 0.025 + k * 0.025, hy_ - 0.01 + 0.01 * k, 0.014, 0.05), '#e8a830', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.5)
    bees = [(hx_ + 0.07 * math.cos(a) + 0.02 * math.sin(a * 3), hy_ - 0.02 + 0.08 * math.sin(a)) for a in np.linspace(0.3, 5.9, 9)]
    for (bx, by) in bees:
        cv.shape(ell(bx, by, 0.008, 0.006), '#f0c030', bevel=0.003, shadow=0, outline=0.6, ow=0.004)
        cv.add('#ffffff', ell(bx - 0.004, by - 0.008, 0.007, 0.004) * 0.6)
    # the low branch and its leaves
    br = limb([(0.24, 0.30), (0.45, 0.25), (0.70, 0.25), (0.98, 0.20)], [0.06, 0.045, 0.035, 0.02])
    cv.shape(br, '#7a6452', bevel=0.012, gloss=0.15, shadow=0.35)
    # canopy of the tree over the top of the picture
    can = Z()
    for (x, y, r) in ((0.30, 0.0, 0.16), (0.48, -0.02, 0.13), (0.64, 0.03, 0.12), (0.82, -0.01, 0.14), (0.98, 0.04, 0.12), (0.12, 0.02, 0.14)):
        can = union(can, ell(x, y, r, r * 0.8))
    cv.shape(can, '#4f7a2e', bevel=0.04, gloss=0.2, shadow=0.35)
    cv.over('#7aa848', can * np.clip((noise(cv.rng, 20, 2) - 0.5) * 3, 0, 1) * 0.6)
    lv = Z()
    for (x, y, a) in ((0.86, 0.15, -30), (0.94, 0.23, 20), (0.52, 0.19, -50), (0.57, 0.29, 40), (0.99, 0.13, -10), (0.40, 0.20, -60),
                      (0.75, 0.12, -80), (0.64, 0.14, 60)):
        lv = union(lv, X.leaf(x, y, 0.075, a))
    cv.shape(lv, '#6a9a3a', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.5)
    # smoke from the grass bundle
    K.puff(cv, 0.24, 0.40, 0.05, n=6, col='#ece6da', drift=(0.035, -0.05), a=0.75)
    # hunter 1: smoking out the bees
    hand, m, (hx, hy, hr) = person(cv, 0.355, 0.94, 0.46, '#b0582a', skin='#6a4028', d=-1, arm=157, arm2=20, robe=0.28, legs='#6a4028')
    hat(cv, 'skull', hx, hy, hr, '#1c1410')
    cv.shape(union(lines([((hand[0] + 0.02, hand[1] + 0.03), (hand[0] - 0.03, hand[1] - 0.05)),
                          ((hand[0] + 0.03, hand[1] + 0.02), (hand[0] - 0.015, hand[1] - 0.06))], 0.012)), '#d8b850', bevel=0.004, shadow=0.1, outline=0.45)
    cv.add('#ff9a30', ell(hand[0] - 0.03, hand[1] - 0.06, 0.012) * 0.8)
    rim(cv, m, '#fff0b0', 1, -0.6, 0.6, 0.007)
    # hunter 2: holding up the dripping comb, looking at the bird
    hand, m, (hx, hy, hr) = person(cv, 0.54, 0.95, 0.42, '#c89a3a', skin='#5a3420', d=1, arm=(70, 150), arm2=15, robe=0.3, legs='#5a3420')
    hat(cv, 'skull', hx, hy, hr, '#1c1410')
    face(cv, hx, hy, hr, 1, 'smile')
    cx_, cy_ = hand[0] + 0.03, hand[1] - 0.02
    comb = blob([(cx_ - 0.05, cy_ - 0.03), (cx_ + 0.04, cy_ - 0.045), (cx_ + 0.055, cy_ + 0.03), (cx_ - 0.04, cy_ + 0.045)])
    cv.shape(comb, '#f0b830', bevel=0.012, gloss=0.6, shadow=0.25, outline=0.5)
    hexes = ells([(cx_ - 0.03 + 0.02 * i + 0.01 * (j % 2), cy_ - 0.02 + 0.018 * j, 0.006, 0.006) for i in range(4) for j in range(3)])
    cv.mul(hexes * comb, 0.3)
    for (dx, L_) in ((-0.03, 0.05), (0.0, 0.08), (0.03, 0.04)):
        cv.shape(union(line([(cx_ + dx, cy_ + 0.03), (cx_ + dx, cy_ + 0.03 + L_)], 0.008), ell(cx_ + dx, cy_ + 0.03 + L_, 0.008)), '#f4b828',
                 bevel=0.004, gloss=0.7, shadow=0, outline=0.4)
    rim(cv, m, '#fff0b0', 1, -0.6, 0.6, 0.007)
    # the flat stone with the bird's share
    cv.shape(blob([(0.70, 0.90), (0.76, 0.85), (0.92, 0.85), (0.96, 0.90), (0.92, 0.93), (0.74, 0.93)]), '#9a9488', bevel=0.02, gloss=0.2, shadow=0.35)
    cv.shape(blob([(0.79, 0.855), (0.86, 0.84), (0.88, 0.865), (0.80, 0.875)]), '#f0b830', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
    # the honeyguide on the branch, chattering down at them
    songbird(cv, 0.71, 0.25, 0.28, d=-1, back='#7a5a3c', chest='#f2e8d2', open_=True, tilt=-18, lit=('#fff2c0', 1, -0.7, 0.5))
    chat = union(arc(0.47, 0.13, 0.03, 0.03, 135, 215, 0.008), arc(0.47, 0.13, 0.05, 0.05, 140, 210, 0.008),
                 arc(0.47, 0.13, 0.07, 0.07, 145, 205, 0.008))
    cv.shape(chat, '#fff8e0', bevel=0.002, gloss=0.2, shadow=0.15, outline=0.5, ow=0.004)
    return fin(cv)


ICONS['hz_qz_honeyguide'] = hz_qz_honeyguide


# ============================================================== 3. The riderless mare (Ancient, Olympia)
def hz_qz_riderless_mare():
    cv = Canvas(4103)
    K.sky(cv, 'day', horizon=0.5, clouds=0.25, sun=(0.14, 0.12, 0.045, '#fff6d0'))
    K.hills(cv, 0.40, '#98b4c4', 0.03, seed_scale=3, soft=1.5)
    # grassy banks packed with a cheering crowd
    K.hills(cv, 0.43, '#78a848', 0.012, seed_scale=4, soft=1.2)
    rng = cv.rng
    cols = ('#c8463a', '#e8d8b4', '#4a78b8', '#d8a03a', '#7a4a8a', '#f2f0ea', '#3a8a6a')
    mini_crowd(cv, list(np.arange(-0.02, 1.04, 0.032)), 0.50, 0.085, cols, rng, up=0.75)
    cv.over(vgrad('#8ab850', '#6a9a3a', 0.5, 0.6), band(0.505, 0.60, 1.0))
    mini_crowd(cv, list(np.arange(0.0, 1.04, 0.045)), 0.585, 0.11, cols[::-1], rng, up=0.8)
    # the dusty track with ruts curving round the post
    cv.over(vgrad('#ead09a', '#c09a62', 0.60, 1.0), band(0.6, 1.1, 1.5))
    ruts = Z()
    for k in range(3):
        ruts = union(ruts, arc(0.86, 0.70, 0.75 + 0.1 * k, 0.12 + 0.07 * k, 100, 260, 0.006))
    cv.mul(ruts * band(0.6, 1.1), 0.18)
    # the turning post, and the rider sitting in the dust far behind it
    cv.shape(union(rect(0.865, 0.40, 0.915, 0.70), ell(0.89, 0.40, 0.025, 0.008)), vgrad('#f2eee4', '#b8b0a0', 0.4, 0.7), bevel=0.012, gloss=0.3, shadow=0.35)
    cv.shape(poly([(0.86, 0.405), (0.89, 0.31), (0.92, 0.405)]), '#e8e2d4', bevel=0.012, gloss=0.3, shadow=0.2)
    cv.shape(rect(0.85, 0.68, 0.93, 0.72), '#c8c0b0', bevel=0.008, shadow=0.3)
    K.puff(cv, 0.80, 0.80, 0.035, n=4, col='#e8d4a8', drift=(0.02, -0.01), a=0.7)
    hand, m, (hx, hy, hr) = sitter(cv, 0.79, 0.815, 0.14, '#e6dcc8', '#c88a60', d=-1, arm='up', hat='hair', hatc='#3a2a1a')
    face(cv, hx, hy, hr, -1, 'open')
    # the judges at the finishing table, gaping
    for (x, arm) in ((0.085, 20), (0.165, 150), (0.245, 60)):
        hand, m, (hx, hy, hr) = person(cv, x, 0.66, 0.19, '#f6f4ee', skin='#c8906a', d=1, arm=arm, arm2=10, robe=0.0, hat='hair', hatc='#5a4a3a')
        hat(cv, 'laurel', hx, hy, hr, '#5a8a3a')
        face(cv, hx, hy, hr, 1, 'open')
    cv.shape(rect(0.03, 0.60, 0.30, 0.68), '#efe8d8', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.03, 0.60, 0.30, 0.615), '#7a2a2a', bevel=0.004, shadow=0, outline=0.3)
    # the mare: chestnut, ears pricked, reins flying loose
    for (x, y, s_) in ((0.80, 0.90, 0.06), (0.88, 0.86, 0.05), (0.72, 0.93, 0.05)):
        K.puff(cv, x, y, s_, n=5, col='#ead8b0', drift=(0.03, -0.012), a=0.8)
    hz = horse(cv, 0.53, 0.94, 0.28, d=-1, col='#a85820', mane='#5e2c10', pose='gallop', tail='stream', flow=1.0, lift=0.05,
               blaze='#f6efe2', socks=('nh',), lit=('#fff2d0', -1, -0.8, 0.45))
    mx, my = hz['mouth']
    wx, wy = hz['withers']
    ex, ey = hz['eye']
    cv.shape(union(line([(ex + 0.012, ey - 0.03), (mx + 0.012, my - 0.004)], 0.008), line([(ex + 0.03, ey + 0.005), (mx + 0.004, my + 0.004)], 0.007)),
             '#4a2814', bevel=0.002, shadow=0, outline=0.4, ow=0.004)
    rein = curve([(mx + 0.005, my), (mx + 0.07, my + 0.035), (wx - 0.04, wy + 0.04), (wx + 0.04, wy - 0.05), (wx + 0.13, wy - 0.10),
                  (wx + 0.20, wy - 0.06)], 0.009)
    cv.shape(rein, '#4a2814', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.45, ow=0.005)
    return fin(cv)


ICONS['hz_qz_riderless_mare'] = hz_qz_riderless_mare


# ============================================================== 4. The sacred geese (Ancient / Classical, the Capitol)
def hz_qz_sacred_geese():
    cv = Canvas(4104)
    cv.fill(vgrad('#050920', '#26396e', 0.0, 0.6))
    K.stars(cv, 60, region=lambda x, y: y < 0.45)
    mx_, my_ = 0.79, 0.15
    cv.add('#7f9fe0', rmask(mx_, my_, 0.5) ** 2 * 0.5)
    cv.glow(ell(mx_, my_, 0.07), '#b8ccff', 0.06, 0.7)
    cv.shape(ell(mx_, my_, 0.068), '#f2f4ff', bevel=0.03, gloss=0.3, shadow=0, outline=0)
    cv.mul(union(ell(mx_ - 0.02, my_ - 0.015, 0.016), ell(mx_ + 0.022, my_ + 0.02, 0.012), ell(mx_ + 0.01, my_ - 0.03, 0.009)), 0.12)
    # the dark country far below the rock
    K.hills(cv, 0.50, '#18244a', 0.02, seed_scale=4, soft=1.5)
    cv.over('#121a38', band(0.53, 1.1, 1.0))
    sparkles(cv, 12, 0.35, 0.53, 1.0, 0.58, '#ffb860', 0.002, 0.003, a=0.8, glow=0.3)
    # corner of the little temple (moonlit)
    stc = '#b8c4dc'
    cv.shape(rect(-0.1, 0.60, 0.33, 0.68), darken(stc, 0.2), bevel=0.01, shadow=0.3)
    cv.shape(rect(-0.1, 0.57, 0.31, 0.61), darken(stc, 0.1), bevel=0.01, shadow=0.3)
    K.columns(cv, -0.12, 0.30, 0.29, 0.575, n=3, col=stc)
    cv.shape(rect(-0.12, 0.23, 0.32, 0.30), stc, bevel=0.012, shadow=0.3)
    cv.shape(poly([(-0.14, 0.235), (0.34, 0.235), (-0.14, 0.06)]), lighten(stc, 0.05), bevel=0.02, shadow=0.3)
    # parapet along the edge of the rock
    wall = rect(0.30, 0.565, 1.1, 0.70)
    cv.shape(wall, vgrad('#8c9ac0', '#4a5478', 0.565, 0.70), bevel=0.012, gloss=0.2, shadow=0.3)
    cv.mul(union(*[rect(x, 0.565, x + 0.004, 0.70) for x in np.arange(0.36, 1.0, 0.1)], rect(0.30, 0.628, 1.1, 0.632)) * wall, 0.35)
    cv.add('#d8e4ff', rect(0.30, 0.565, 1.1, 0.575) * 0.4)
    # ladder poking over the edge and a startled raider
    cv.shape(union(rect(0.865, 0.47, 0.878, 0.57), rect(0.935, 0.47, 0.948, 0.57), rect(0.865, 0.50, 0.948, 0.51)), '#6a4a30', bevel=0.004, shadow=0.2, outline=0.5)
    rx_, ry_, rr = 0.80, 0.545, 0.038
    cv.shape(ell(rx_, ry_, rr, rr * 1.05), '#d8a882', bevel=rr * 0.4, gloss=0.2, shadow=0.2, outline=0.5)
    hat(cv, 'helmet', rx_, ry_, rr, '#9aa0a8', d=-1)
    for sx in (-1, 1):
        cv.over('#ffffff', ell(rx_ + sx * rr * 0.38, ry_ + rr * 0.05, rr * 0.28, rr * 0.34, soft=0.6))
        cv.over('#100c08', ell(rx_ + sx * rr * 0.38 - rr * 0.1, ry_ + rr * 0.08, rr * 0.12, soft=0.6))
    cv.shape(union(ell(rx_ - 0.06, 0.568, 0.022, 0.012), ell(rx_ + 0.05, 0.568, 0.022, 0.012)), '#d8a882', bevel=0.006, shadow=0.1, outline=0.5)
    cv.shape(rect(0.30, 0.57, 1.1, 0.70) * band(0.578, 0.70), vgrad('#8c9ac0', '#4a5478', 0.565, 0.70), bevel=0.0, shadow=0, outline=0)
    cv.mul(union(*[rect(x, 0.578, x + 0.004, 0.70) for x in np.arange(0.36, 1.0, 0.1)], rect(0.30, 0.628, 1.1, 0.632)), 0.35)
    # terrace paving
    cv.over(vgrad('#56628a', '#262c48', 0.68, 1.0), band(0.69, 1.1, 1.0))
    cv.mul(lines([((x, 0.69), (0.5 + (x - 0.5) * 1.8, 1.0)) for x in np.arange(-0.2, 1.2, 0.12)], 0.004) * band(0.69, 1.1), 0.3)
    # the five geese honking with their wings spread, glowing in the moonlight
    lit = ('#dfe8ff', 1, -0.6, 0.55)
    for (x, b, s_, d, wa) in ((0.33, 0.73, 0.15, 1, 8), (0.60, 0.715, 0.15, 1, -4), (0.46, 0.80, 0.19, 1, 0), (0.72, 0.86, 0.21, 1, 6),
                              (0.47, 0.95, 0.23, -1, -6)):
        g = goose(cv, x, b, s_, d, pose='honk', col='#f6f6f2', shade='#9eaccc', wings=1.0, wing_ang=wa, lit=lit, sh=0.35)
        cv.glow(g['mask'], '#c8d8ff', 0.02, 0.18)
    # the sleepy sentry scrambling out of his blanket
    hand, m, (hx, hy, hr) = sitter(cv, 0.16, 0.95, 0.34, '#b8503e', '#c8906a', d=1, arm='up', hat=None)
    hat(cv, 'helmet', hx, hy, hr, '#d4a040', d=1)
    face(cv, hx, hy, hr, 1, 'open')
    bl = blob([(0.03, 0.99), (0.05, 0.915), (0.20, 0.90), (0.34, 0.92), (0.35, 1.0)])
    cv.shape(bl, '#8a6a3a', bevel=0.02, gloss=0.15, shadow=0.3)
    cv.over('#c89a50', lines([((0.06 + 0.06 * i, 0.91), (0.04 + 0.06 * i, 1.0)) for i in range(5)], 0.012) * bl * 0.8)
    rim(cv, m, '#c8d8ff', 1, -0.6, 0.5, 0.007)
    return fin(cv)


ICONS['hz_qz_sacred_geese'] = hz_qz_sacred_geese


def cast_shadow(m, yb, k=0.16, L=2.0):
    """Shadow of mask m (standing on the ground line yb) thrown flat across the ground away from a low sun on the left:
    each height h above the ground lands L*h to the right and k*h below the ground line."""
    rb = yb * (U - 1)
    mat = np.array([[-1.0 / k, 0.0], [-L / k, 1.0]])
    off = np.array([rb * (1 + 1.0 / k), L / k * rb])
    sh = ndi.affine_transform(m, mat, offset=off, order=1, mode='constant', cval=0.0)
    return np.clip(sh, 0, 1) * (YN > yb)


def folded_arms(cv, x, base, s, col, d=1, ol=0.5):
    m = rrect(x - s * 0.15, base - s * 0.66, x + s * 0.15, base - s * 0.56, s * 0.04)
    cv.shape(m, col, bevel=s * 0.03, gloss=0.2, shadow=0.2, outline=ol, ow=0.005)
    cv.mul(line([(x + d * s * 0.02, base - s * 0.655), (x - d * s * 0.04, base - s * 0.565)], s * 0.012), 0.35)
    return m


# ============================================================== 5. Bucephalus (Classical)
def hz_qz_bucephalus():
    cv = Canvas(4105)
    cv.fill(vgrad('#5a78b4', '#f6c88c', 0.0, 0.58))
    cv.over('#ffe8c0', np.clip((noise(cv.rng, 5, 3) - 0.55) * 2.4, 0, 1) * 0.3 * band(-0.1, 0.5))
    cv.add('#ffe0a0', rmask(0.12, 0.30, 0.7) ** 2 * 0.7)
    cv.glow(ell(0.12, 0.30, 0.05), '#fff0c0', 0.07, 1.0)
    cv.over('#fffbe8', ell(0.12, 0.30, 0.048, soft=1.5))
    # stable block at the back
    cv.shape(rect(0.40, 0.36, 1.1, 0.60), vgrad('#ecd8b4', '#c8ac80', 0.36, 0.6), bevel=0.012, gloss=0.2, shadow=0.3)
    cv.shape(poly([(0.37, 0.37), (0.48, 0.28), (1.15, 0.28), (1.15, 0.37)]), '#b85a3a', bevel=0.012, gloss=0.25, shadow=0.3)
    cv.mul(lines([((x, 0.285), (x - 0.03, 0.37)) for x in np.arange(0.50, 1.1, 0.04)], 0.004), 0.25)
    for x in (0.56, 0.74, 0.92):
        cv.shape(union(rect(x - 0.045, 0.45, x + 0.045, 0.60), ell(x, 0.45, 0.045)), '#3a2a1e', bevel=0.008, depth=-1, shadow=0, gloss=0, outline=0.5)
    cv.shape(rect(0.40, 0.40, 0.43, 0.60), '#d8c09a', bevel=0.006, shadow=0.2)
    # rail fence at the left
    cv.shape(rects([(-0.1, 0.50, 0.40, 0.515), (-0.1, 0.545, 0.40, 0.56)] + [(x, 0.48, x + 0.015, 0.60) for x in (0.02, 0.14, 0.26, 0.38)]),
             '#9a7448', bevel=0.004, gloss=0.2, shadow=0.25)
    cv.over(vgrad('#eccb92', '#b88c50', 0.58, 1.0), band(0.585, 1.1, 1.5))
    # the king in the stable doorway, arms folded, watching
    kx, kb, ks = 0.74, 0.62, 0.25
    hand, m, (hx, hy, hr) = person(cv, kx, kb, ks, '#6a2a8a', skin='#d09870', d=-1, arm=None, arm2=None, robe=0.0, robec='#5a2078',
                                   hat='hair', hatc='#5a4030')
    folded_arms(cv, kx, kb, ks, '#7a3a9a', d=-1)
    beard(cv, hx - 0.004, hy + 0.004, hr * 0.9, -1, '#8a6040', 0.7)
    hat(cv, 'crown', hx, hy, hr, '#f0c848', d=-1)
    face(cv, hx, hy, hr * 0.9, -1, 'plain')
    cv.shape(rect(kx - ks * 0.16, kb - ks * 0.76, kx + ks * 0.16, kb - ks * 0.72), '#e8c050', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    rim(cv, m, '#fff4d0', -1, -0.4, 0.5, 0.006)
    # the horse (first on a scratch canvas, for its long shadow)
    pose = dict(cx=0.40, base=0.80, s=0.29, d=-1, col='#22201e', mane='#0c0a0a', pose='rear', ang=44, neck=-34, tail='swish', ears='back')
    tmp = Canvas(1)
    th = horse(tmp, **pose)
    nx_, ny_ = th['withers']
    cv.mul(blur(cast_shadow(th['mask'], 0.795, 0.30, 0.85), 0.003), 0.72)
    K.puff(cv, 0.40, 0.81, 0.04, n=4, col='#efd8a8', drift=(0.03, -0.012), a=0.6)

    def groom(x, b, s_):
        hand, m, (hx, hy, hr) = person(cv, x, b, s_, '#c89a6a', skin='#b07850', d=-1, arm=(75, 95), arm2=60, stride=0.35, lean=-0.7, robe=0.4,
                                       robec='#a87a4a', hat='hair', hatc='#3a2a1a', legs='#b07850')
        face(cv, hx, hy, hr, -1, 'open')
        cv.shape(curve([hand, ((hand[0] + nx_) / 2, max(hand[1], ny_) + 0.02), (nx_ + 0.01, ny_ + 0.02)], 0.005), '#d8c098', bevel=0.002, shadow=0.1, outline=0.4, ow=0.004)
        rim(cv, m, '#fff4d0', -1, -0.4, 0.5, 0.006)
    groom(0.62, 0.70, 0.19)
    hz = horse(cv, lit=('#fff0c0', -1, -0.5, 0.6), gloss=0.4, **pose)
    # the second groom backing away, clear of the shadow
    groom(0.89, 0.775, 0.25)
    # the boy at the bridle, turning the head toward the sun
    hand, m, (hx, hy, hr) = person(cv, 0.17, 0.93, 0.31, '#f2ece0', skin='#e0a878', d=1, arm=150, arm2=35, robe=0.42, robec='#f2ece0',
                                   hat='hair', hatc='#d8a040', legs='#e0a878')
    cv.shape(rect(0.17 - 0.31 * 0.19, 0.93 - 0.31 * 0.45, 0.17 + 0.31 * 0.19, 0.93 - 0.31 * 0.42), '#b8463a', bevel=0.003, shadow=0, outline=0.3)
    face(cv, hx, hy, hr, 1, 'smile')
    mx, my = hz['mouth']
    cv.shape(curve([hand, ((hand[0] + mx) / 2, (hand[1] + my) / 2 + 0.02), (mx, my)], 0.007), '#4a2814', bevel=0.002, shadow=0.15, outline=0.45, ow=0.004)
    rim(cv, m, '#fff4d0', -1, -0.4, 0.6, 0.007)
    return fin(cv)


ICONS['hz_qz_bucephalus'] = hz_qz_bucephalus


# ============================================================== 6. Incitatus (Classical, Rome)
def marble(cv, m, base, vein, rng, scale=6, a=0.35):
    cv.shape(m, base, bevel=0.01, gloss=0.3, shadow=0.25)
    n = noise(rng, scale, 4)
    v = np.clip(1 - np.abs(np.sin((n * 9 + XN * 3 + YN * 2) * math.pi)) * 8, 0, 1)
    cv.over(vein, v * m * a)


def hz_qz_incitatus():
    cv = Canvas(4106)
    rng = cv.rng
    cv.fill(vgrad('#f4ece6', '#dcc8c0', 0, 0.72))
    marble(cv, band(-0.1, 0.72), '#f2e6e0', '#c8a4a4', rng, 5, 0.3)
    # the archway with three senators staring in
    ar = union(rect(0.62, 0.30, 0.94, 0.70), ell(0.78, 0.30, 0.16, 0.16))
    cv.shape(ar, vgrad('#6a5a6a', '#3a3040', 0.14, 0.7), bevel=0.02, depth=-1.0, shadow=0, gloss=0, outline=0.5)
    cv.over('#d8c8b8', rect(0.70, 0.30, 0.86, 0.58) * ar * 0.25)
    cv.over('#8a7a7a', band(0.60, 0.72) * ar * 0.6)
    for (x, arm, s_) in ((0.68, 150, 0.21), (0.78, 20, 0.22), (0.88, 95, 0.21)):
        hand, m, (hx, hy, hr) = person(cv, x, 0.66, s_, '#f6f4ec', skin='#d0a07a', d=-1, arm=arm, arm2=10, robe=0.0, hat='hair', hatc='#4a3a2a')
        cv.over('#7a2a6a', line([(x - s_ * 0.12, 0.66 - s_ * 0.75), (x + s_ * 0.1, 0.66 - s_ * 0.05)], s_ * 0.06) * m)
        face(cv, hx, hy, hr, -1, 'open')
    cv.shape(sub(union(rect(0.58, 0.12, 0.98, 0.72)), ar), '#ecdcd4', bevel=0.012, gloss=0.3, shadow=0.3)
    cv.shape(ring(0.78, 0.30, 0.17, 0.17, 0.025) * band(-1, 0.30), '#e8b8b4', bevel=0.01, gloss=0.4, shadow=0.15)
    # rose-marble stall partition and gilded columns
    marble(cv, rect(0.04, 0.26, 0.60, 0.70), '#e6b4b0', '#b87a7a', rng, 7, 0.4)
    cv.shape(rect(0.03, 0.24, 0.61, 0.28), '#f0c850', bevel=0.008, gloss=0.6, shadow=0.25)
    for x in (0.06, 0.585):
        cv.shape(rect(x - 0.03, 0.27, x + 0.03, 0.72), '#f6f0ea', bevel=0.015, gloss=0.4, shadow=0.3)
        cv.shape(rect(x - 0.04, 0.26, x + 0.04, 0.30), '#f0c850', bevel=0.006, gloss=0.6, shadow=0.1)
    # checkered marble floor
    fl = band(0.70, 1.1)
    cv.over(vgrad('#f2ece6', '#c8b8b0', 0.70, 1.0), fl)
    xs_ = (XN - 0.5) / np.maximum(YN - 0.45, 0.05)
    chk = ((np.floor(xs_ * 3.0) + np.floor((YN - 0.70) * 14)) % 2 == 0).astype(np.float32)
    cv.over('#c87a7a', chk * fl * band(0.70, 1.1) * 0.45)
    # the ivory manger
    mg = union(rect(0.05, 0.56, 0.26, 0.70), ell(0.155, 0.56, 0.11, 0.02))
    cv.shape(mg, vgrad('#fbf4e2', '#d8c8a4', 0.55, 0.7), bevel=0.014, gloss=0.5, shadow=0.35)
    cv.mul(union(*[union(rect(x - 0.012, 0.61, x + 0.012, 0.68), ell(x, 0.61, 0.012)) for x in (0.085, 0.13, 0.18, 0.225)]), 0.2)
    cv.shape(ell(0.155, 0.558, 0.095, 0.016), '#d8b45a', bevel=0.004, gloss=0.3, shadow=0, outline=0.4)
    # Incitatus: sleek dark brown, purple blanket, jewelled collar, eating
    hz = horse(cv, 0.47, 0.86, 0.30, d=-1, col='#4a2a1a', mane='#1e1008', pose='stand', neck=-30, tail='hang', gloss=0.45,
               lit=('#fff4e8', -1, -0.6, 0.35))
    M = hz['M']
    bl = blob(MP(M, [(0.30, 1.04), (0.0, 1.00), (-0.40, 1.04), (-0.50, 0.70), (-0.10, 0.62), (0.30, 0.66)]))
    bl = bl * union(hz['body'], blob(MP(M, [(0.31, 1.1), (-0.5, 1.1), (-0.52, 0.66), (0.31, 0.66)])))
    cv.shape(bl, '#6a2a8a', bevel=0.02, gloss=0.4, shadow=0.25, outline=0.5)
    cv.shape(sub(bl, shift(bl, 0, -0.012)) * band(0.0, 2.0), '#f0c850', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    fr_ = lines([(M(u, 0.66 + 0.04 * (u + 0.5) ** 2 * 0.0), M(u, 0.62)) for u in np.arange(-0.48, 0.30, 0.04)], 0.004)
    cv.shape(fr_ * band(0.0, 2.0), '#f0c850', bevel=0, shadow=0, outline=0.3)
    cpts = MP(M, rotl([(0.43, 1.25), (0.52, 1.16), (0.615, 1.07)], -30, *H_NPIV))
    collar = curve(cpts, 0.030)
    cv.shape(collar, '#f0c850', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.5)
    for i, p in enumerate(cr(cpts, 3, closed=False)[1:-1]):
        cv.shape(ell(p[0], p[1], 0.012), ('#d82a3a', '#2ab05a')[i % 2], bevel=0.006, gloss=0.9, shadow=0, outline=0.5)
    # two servants bowing with a silver dish of oats
    for (x, b, s_, lean) in ((0.73, 0.96, 0.36, 1.6), (0.88, 0.94, 0.33, 1.3)):
        hand, m, (hx, hy, hr) = person(cv, x, b, s_, '#d8c8a0', skin='#c8906a', d=-1, arm=(80, 95), arm2=(60, 90), lean=lean, robe=0.4,
                                       robec='#c8b890', hat='hair', hatc='#2a1a10', legs='#c8906a')
        if x < 0.8:
            dx, dy = hand
            cv.shape(ell(dx - 0.01, dy - 0.005, 0.07, 0.018), '#dfe6ee', bevel=0.008, gloss=0.8, shadow=0.25, outline=0.5)
            cv.shape(ell(dx - 0.01, dy - 0.016, 0.05, 0.016) * band(-1, dy - 0.01), '#e0c070', bevel=0.006, gloss=0.3, shadow=0, outline=0.4)
    return fin(cv)


ICONS['hz_qz_incitatus'] = hz_qz_incitatus


# ============================================================== 7. The armored rhinoceros (Renaissance print shop)
def hz_qz_durer_rhinoceros():
    cv = Canvas(4107)
    cv.fill(vgrad('#82603e', '#4a3424', 0.0, 0.76))
    n = noise(cv.rng, 10, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    # window with warm light on the left
    cv.shape(rect(0.03, 0.10, 0.22, 0.44), '#3a2818', bevel=0.012, depth=-1, shadow=0, outline=0.5)
    cv.shape(rect(0.045, 0.115, 0.205, 0.425), vgrad('#fff2c8', '#f0c878', 0.1, 0.45), bevel=0.0, shadow=0, outline=0)
    cv.over('#5a3a22', union(rect(0.12, 0.115, 0.13, 0.425), rect(0.045, 0.26, 0.205, 0.27)))
    cv.add('#ffd890', poly([(0.05, 0.12), (0.21, 0.12), (0.62, 0.95), (0.18, 0.95)], soft=8.0) * 0.18)
    # beam and drying line of fresh prints
    cv.shape(rect(-0.1, 0.0, 1.1, 0.065), '#4a3020', bevel=0.012, shadow=0.35)
    cv.shape(curve([(0.24, 0.10), (0.60, 0.13), (1.0, 0.10)], 0.005), '#d8c8a8', bevel=0, shadow=0.15, outline=0.3)
    for (x, w, h) in ((0.30, 0.09, 0.12), (0.44, 0.08, 0.11), (0.57, 0.09, 0.12)):
        y = 0.11 + 0.02 * (1 - ((x - 0.6) / 0.4) ** 2)
        cv.shape(rect(x - w / 2, y, x + w / 2, y + h), '#efe4c8', bevel=0.006, gloss=0.1, shadow=0.3, outline=0.4)
        cv.over('#3a3028', lines([((x - w * 0.3, y + h * (0.3 + 0.15 * k)), (x + w * 0.3, y + h * (0.32 + 0.15 * k))) for k in range(4)], 0.004) * 0.35)
    # the printing press at the back right
    wd = '#6a4428'
    cv.shape(rects([(0.69, 0.12, 0.73, 0.80), (0.93, 0.12, 0.97, 0.80), (0.66, 0.14, 1.0, 0.20), (0.66, 0.56, 1.0, 0.61)]), wd, bevel=0.012, gloss=0.25, shadow=0.35)
    cv.shape(rect(0.82, 0.20, 0.84, 0.36), '#8a8070', bevel=0.006, gloss=0.5, shadow=0.2)
    cv.shape(line([(0.74, 0.27), (0.97, 0.25)], 0.012), '#8a6a48', bevel=0.004, shadow=0.2)
    cv.shape(rect(0.74, 0.36, 0.92, 0.40), wd, bevel=0.008, shadow=0.25)
    # floor
    cv.over(vgrad('#6a4a30', '#3a2818', 0.76, 1.0), band(0.77, 1.1, 1.0))
    cv.mul(lines([((x, 0.77), (0.5 + (x - 0.5) * 1.6, 1.0)) for x in np.arange(-0.2, 1.2, 0.1)], 0.004) * band(0.77, 1.1), 0.25)
    # the great print, held up
    px0, py0, px1, py1 = 0.27, 0.22, 0.81, 0.62
    paper = poly([(px0, py0 + 0.01), (px1, py0), (px1 + 0.005, py1), (px0 - 0.004, py1 + 0.008)])
    cv.shape(paper, '#f1e7cc', bevel=0.01, gloss=0.15, shadow=0.45, outline=0.5)
    cv.add('#fff4d0', paper * hmask(0.8, 0.3) * 0.15)
    bord = sub(rect(px0 + 0.02, py0 + 0.025, px1 - 0.02, py1 - 0.02), rect(px0 + 0.028, py0 + 0.033, px1 - 0.028, py1 - 0.028))
    cv.over('#17120d', bord * 0.9)
    rhino_woodcut(cv, 0.555, 0.56, 0.235, d=-1, w=0.0065, clip=rect(px0 + 0.03, py0 + 0.035, px1 - 0.03, py1 - 0.03))
    # the proud engraver in his black cap
    hand, m, (hx, hy, hr) = person(cv, 0.12, 0.99, 0.62, '#22202a', skin='#e0b088', d=1, arm=148, arm2=108, robe=0.0, robec='#22202a')
    hat(cv, 'skull', hx, hy, hr, '#0e0c10')
    face(cv, hx, hy, hr, 1, 'smile')
    cv.shape(rect(0.12 - 0.62 * 0.13, 0.99 - 0.62 * 0.76, 0.12 + 0.62 * 0.13, 0.99 - 0.62 * 0.70), '#f2ece0', bevel=0.004, gloss=0.3, shadow=0, outline=0.4)
    rim(cv, m, '#ffd890', -1, -0.3, 0.5, 0.008)
    # the doubtful apprentice with his scrap of a sketch
    hand, m, (hx, hy, hr) = person(cv, 0.88, 0.99, 0.47, '#7a5a3e', skin='#e8b890', d=-1, arm=(40, 125), arm2=10, robe=0.0, hat='hair', hatc='#c8903a')
    cv.shape(poly([(0.88 - 0.47 * 0.12, 0.99 - 0.47 * 0.66), (0.88 + 0.47 * 0.12, 0.99 - 0.47 * 0.66), (0.88 + 0.47 * 0.16, 0.99 - 0.47 * 0.25),
                   (0.88 - 0.47 * 0.16, 0.99 - 0.47 * 0.25)]), '#e8dcc0', bevel=0.008, gloss=0.15, shadow=0.1, outline=0.4)
    face(cv, hx, hy, hr, -1, 'frown')
    sx, sy = hand[0] - 0.02, hand[1] - 0.03
    scrap = poly([(sx - 0.035, sy - 0.02), (sx + 0.03, sy - 0.026), (sx + 0.034, sy + 0.022), (sx - 0.03, sy + 0.026)])
    cv.shape(scrap, '#ece0c0', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.5)
    cv.over('#3a3028', curve([(sx - 0.02, sy + 0.01), (sx - 0.005, sy - 0.012), (sx + 0.012, sy + 0.004), (sx + 0.022, sy - 0.006)], 0.004) * 0.9)
    return fin(cv)


ICONS['hz_qz_durer_rhinoceros'] = hz_qz_durer_rhinoceros


# ============================================================== 8. The first passengers (Versailles, 1783)
def hz_qz_balloon_passengers():
    cv = Canvas(4108)
    rng = cv.rng
    cv.fill(vgrad('#8cc0ec', '#f2ead8', 0.0, 0.62))
    n = noise(rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.5 * band(-0.1, 0.5))
    # the palace front with a balcony for the king and queen
    cv.shape(rect(-0.1, 0.49, 1.1, 0.82), vgrad('#f4ead8', '#d8c8a8', 0.49, 0.82), bevel=0.01, gloss=0.2, shadow=0.3)
    cv.shape(poly([(-0.12, 0.50), (-0.05, 0.43), (1.15, 0.43), (1.15, 0.50)]), '#6a7c96', bevel=0.012, gloss=0.3, shadow=0.25)
    wm = Z()
    for x in np.arange(-0.04, 1.06, 0.075):
        for y in (0.53, 0.66):
            wm = union(wm, union(rect(x - 0.018, y, x + 0.018, y + 0.08), ell(x, y, 0.018, 0.012)))
    cv.over('#6a86a8', wm * 0.85)
    cv.shape(rect(0.07, 0.585, 0.33, 0.605), '#e8dcc4', bevel=0.006, gloss=0.3, shadow=0.3)
    for (x, c, k) in ((0.16, '#4a5aa0', 'crown'), (0.235, '#e8a0b8', 'crown')):
        hand, m, (hx, hy, hr) = person(cv, x, 0.59, 0.13, c, skin='#f0c8a0', d=1, arm=150 if x < 0.2 else 20, arm2=10, robe=0.0)
        hat(cv, 'wig', hx, hy, hr, '#f6f4f0')
        hat(cv, k, hx, hy - hr * 0.5, hr * 0.8, '#f0c848')
    cv.shape(rects([(0.07, 0.605, 0.33, 0.615)] + [(x, 0.615, x + 0.008, 0.645) for x in np.arange(0.08, 0.33, 0.025)] + [(0.07, 0.645, 0.33, 0.652)]),
             '#efe4cc', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.4)
    cv.over(vgrad('#e8dcc0', '#c8b48c', 0.82, 1.0), band(0.82, 1.1, 1.0))
    # wooden launch platform, smoke drifting from the fire under the neck
    cv.shape(rect(0.34, 0.80, 0.78, 0.845), '#9a6a40', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.shape(rects([(0.36, 0.845, 0.38, 0.92), (0.74, 0.845, 0.76, 0.92), (0.55, 0.845, 0.57, 0.92)]), '#7a5030', bevel=0.004, shadow=0.3)
    for (x, y, s_) in ((0.50, 0.78, 0.05), (0.62, 0.77, 0.05), (0.42, 0.76, 0.06), (0.30, 0.72, 0.06), (0.74, 0.74, 0.05)):
        K.puff(cv, x, y, s_, n=5, col='#d8d4d0', drift=(-0.035, -0.02), a=0.7)
    # the balloon: blue and gold
    cx = 0.55
    env = blob([(cx, -0.05), (cx + 0.18, 0.02), (cx + 0.245, 0.17), (cx + 0.21, 0.31), (cx + 0.12, 0.43), (cx + 0.065, 0.49),
                (cx - 0.065, 0.49), (cx - 0.12, 0.43), (cx - 0.21, 0.31), (cx - 0.245, 0.17), (cx - 0.18, 0.02)])
    cv.shape(env, '#3a6cc0', bevel=0.09, depth=1.4, gloss=0.45, shadow=0.35)
    gores = Z()
    for k in (-0.6, -0.25, 0.1, 0.45):
        gores = union(gores, curve([(cx + k * 0.06, -0.05), (cx + k * 0.24, 0.17), (cx + k * 0.06, 0.49)], 0.004))
    cv.mul(gores * env, 0.3)
    gold = '#f0c850'
    bands = union(arc(cx, 0.05, 0.22, 0.05, 15, 165, 0.016), arc(cx, 0.24, 0.235, 0.05, 15, 165, 0.016), arc(cx, 0.385, 0.16, 0.04, 15, 165, 0.014))
    cv.shape(bands * env, gold, bevel=0.005, gloss=0.6, shadow=0.1, outline=0.4)
    for (x, y, r) in ((cx - 0.13, 0.17, 0.028), (cx, 0.19, 0.034), (cx + 0.13, 0.17, 0.028), (cx - 0.06, 0.33, 0.022), (cx + 0.06, 0.33, 0.022)):
        cv.shape(union(K.star(x, y, r, 8, 0.6), ell(x, y, r * 0.55)) * env, gold, bevel=0.006, gloss=0.6, shadow=0.1, outline=0.4)
    for x in np.linspace(cx - 0.17, cx + 0.17, 9):
        cv.shape(ell(x, 0.115 + 0.012 * math.cos((x - cx) * 9), 0.012) * env, gold, bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(poly([(cx - 0.065, 0.485), (cx + 0.065, 0.485), (cx + 0.05, 0.53), (cx - 0.05, 0.53)]), gold, bevel=0.008, gloss=0.5, shadow=0.2)
    # the cage-basket and its three passengers peering over the edge
    ropes = lines([((cx - 0.05, 0.53), (cx - 0.20, 0.64)), ((cx + 0.05, 0.53), (cx + 0.20, 0.64)), ((cx, 0.53), (cx, 0.60))], 0.006)
    cv.shape(ropes, '#8a7050', bevel=0, shadow=0.15, outline=0.35)
    sheep_head(cv, cx - 0.125, 0.60, 0.145)
    duck_head(cv, cx + 0.01, 0.588, 0.08, d=1)
    rooster_head(cv, cx + 0.14, 0.585, 0.085, d=1)
    bk = rrect(cx - 0.22, 0.635, cx + 0.22, 0.77, 0.025)
    cv.shape(bk, '#c8985a', bevel=0.016, gloss=0.3, shadow=0.35)
    weave = union(*[rect(cx - 0.22, y, cx + 0.22, y + 0.005) for y in np.arange(0.655, 0.765, 0.022)],
                  *[rect(x, 0.635, x + 0.005, 0.77) for x in np.arange(cx - 0.21, cx + 0.22, 0.036)])
    cv.mul(weave * bk, 0.3)
    cv.shape(rrect(cx - 0.23, 0.625, cx + 0.23, 0.65, 0.012), '#a87a44', bevel=0.007, gloss=0.3, shadow=0.15)
    # courtiers in powdered wigs; one waves his hat
    cols = ('#e8a0b8', '#a8c8e8', '#f0dca0', '#b8e0c0', '#d8b0e8', '#f4f0e8')
    hats = [('wig', '#f6f4f0')]
    for (xs, b, s_) in ((list(np.arange(0.0, 0.32, 0.06)), 0.995, 0.25), (list(np.arange(0.82, 1.04, 0.06)), 0.99, 0.25)):
        mini_crowd(cv, xs, b, s_, cols, rng, up=0.3, hats=hats)
    hand, m, (hx, hy, hr) = person(cv, 0.29, 1.02, 0.30, '#5a8ac8', skin='#f0c8a0', d=1, arm=165, arm2=20, robe=0.0)
    hat(cv, 'wig', hx, hy, hr, '#f6f4f0')
    face(cv, hx, hy, hr, 1, 'open')
    cv.shape(poly([(hand[0] - 0.035, hand[1] - 0.005), (hand[0], hand[1] - 0.035), (hand[0] + 0.035, hand[1] - 0.005), (hand[0], hand[1] - 0.015)]),
             '#2a2430', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.45)
    return fin(cv)


ICONS['hz_qz_balloon_passengers'] = hz_qz_balloon_passengers


def parasol(cv, x, y, r, col, d=1):
    m = ell(x, y, r, r * 0.45) * band(-1, y)
    cv.shape(m, col, bevel=r * 0.3, gloss=0.4, shadow=0.15, outline=0.45, ow=0.004)
    cv.mul(lines([((x, y - r * 0.45), (x + r * k, y)) for k in (-0.6, 0.0, 0.6)], 0.003) * m, 0.3)
    cv.shape(line([(x, y - r * 0.5), (x, y + r * 0.9)], 0.005), '#3a2a20', bevel=0, shadow=0, outline=0.3)


# ============================================================== 9. Clever Hans (Berlin courtyard, about 1904)
def hz_qz_clever_hans():
    cv = Canvas(4109)
    rng = cv.rng
    cv.fill(vgrad('#c8a476', '#f0dcb0', 0.0, 0.3))
    cv.shape(rect(-0.1, 0.08, 1.1, 0.64), vgrad('#dcbc8c', '#b8946a', 0.08, 0.64), bevel=0.01, gloss=0.15, shadow=0.3)
    cv.shape(rect(-0.1, 0.07, 1.1, 0.10), '#c8a070', bevel=0.006, shadow=0.2)
    wm = Z()
    for x in np.arange(0.02, 1.04, 0.12):
        for y in (0.14, 0.30):
            wm = union(wm, rect(x - 0.03, y, x + 0.03, y + 0.11))
    cv.shape(wm, '#5a4a3c', bevel=0.006, depth=-1, shadow=0, gloss=0.2, outline=0.5)
    cv.add('#fff0d0', wm * vmask(0.14, 0.42) * 0.12)
    cv.over('#e8d0a8', union(*[rect(x - 0.036, y + 0.11, x + 0.036, y + 0.125) for x in np.arange(0.02, 1.04, 0.12) for y in (0.14, 0.30)]) * 0.9)
    # cobbles
    cv.over(vgrad('#c8a478', '#8a6a48', 0.62, 1.0), band(0.63, 1.1, 1.0))
    cb = ells([(x + 0.02 * ((int(y * 100) // 4) % 2), y, 0.022 * (0.6 + y), 0.008 * (0.6 + y)) for y in np.arange(0.66, 1.0, 0.035)
               for x in np.arange(-0.02, 1.04, 0.05 * (0.6 + 0.66))])
    cv.mul(sub(band(0.63, 1.1), cb), 0.12)
    # the crowd: bowler hats and parasols
    cols = ('#3a3236', '#5a4a40', '#6a5048', '#4a4440', '#7a5a50', '#e8dcc8')
    hats = [('bowler', '#2a2224'), ('bonnet', '#e8d8c0'), ('bowler', '#3a2c26'), ('top', '#1e1a1c'), ('bonnet', '#c8a8a0')]
    heads = mini_crowd(cv, list(np.arange(0.02, 1.0, 0.065)), 0.70, 0.22, cols, rng, up=0.05, hats=[(None, None)] * 1)
    for i, (x, y, rx, ry, sk) in enumerate(heads):
        k, c = hats[i % len(hats)]
        if k == 'bowler':
            head(cv, x, y, rx, sk, 1, 'bowler', c)
        else:
            hat(cv, k, x, y, rx, c)
    for (x, c) in ((0.13, '#f2e8e0'), (0.46, '#e8c8c8'), (0.86, '#f0e0c0')):
        parasol(cv, x, 0.47, 0.065, c)
    # Hans, a grey horse with a white mane, tapping out the answer
    hz = horse(cv, 0.33, 0.90, 0.31, d=1, col='#b4b2ac', mane='#f6f4ee', pose='tap', neck=-6, tail='hang', gloss=0.35,
               lit=('#fff2d8', -1, -0.6, 0.4))
    hx_, hy_ = hz['hoof']['nf']
    cv.shape(union(arc(hx_ + 0.005, hy_ + 0.06, 0.03, 0.012, 200, 340, 0.006), arc(hx_ + 0.005, hy_ + 0.075, 0.05, 0.016, 205, 335, 0.006)),
             '#f8f0e0', bevel=0.002, shadow=0.1, outline=0.45, ow=0.004)
    # the old schoolmaster with his little blackboard of dots
    hand, m, (hx, hy, hr) = person(cv, 0.75, 0.94, 0.46, '#1e1c20', skin='#e0b090', d=-1, arm=(60, 120), arm2=15, robe=0.18, robec='#1e1c20')
    beard(cv, hx - 0.004, hy + 0.004, hr * 0.95, -1, '#f4f2ee', 1.3)
    hat(cv, 'wide', hx, hy, hr, '#2a2420', d=-1)
    face(cv, hx, hy, hr * 0.9, -1, 'plain')
    bx, by = hand[0] - 0.03, hand[1] - 0.045
    board = rect(bx - 0.065, by - 0.045, bx + 0.065, by + 0.045)
    cv.shape(board, '#2a3a30', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(sub(rect(bx - 0.07, by - 0.05, bx + 0.07, by + 0.05), rect(bx - 0.06, by - 0.04, bx + 0.06, by + 0.04)), '#a07848', bevel=0.004, shadow=0, outline=0.5)
    dots = ells([(bx - 0.04 + 0.02 * i, by - 0.015 + 0.03 * j, 0.0065, 0.0065) for i in range(5) for j in range(2) if i + j * 5 < 7])
    cv.over('#f4f0e6', dots)
    # the young man watching the schoolmaster's face, notebook out
    hand, m, (hx, hy, hr) = person(cv, 0.93, 1.0, 0.44, '#6a7488', skin='#f0c8a0', d=-1, arm=(50, 110), arm2=(40, 120), robe=None)
    head(cv, hx, hy, hr, '#f0c8a0', -1, 'cap', '#4a4a52')
    cv.shape(rect(hand[0] - 0.035, hand[1] - 0.035, hand[0] + 0.01, hand[1] + 0.02), '#f6f2e8', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.5)
    face(cv, hx, hy, hr, -1, 'plain')
    cv.add('#fff6e0', rmask(0.4, 0.3, 0.9) * 0.08)
    return fin(cv)


ICONS['hz_qz_clever_hans'] = hz_qz_clever_hans


# ============================================================== 10. Hachiko (a Tokyo station, the 1920s)
def hz_qz_hachiko():
    cv = Canvas(4110)
    cv.fill(vgrad('#1e2a58', '#e89a72', 0.0, 0.62))
    K.stars(cv, 15, region=lambda x, y: y < 0.2)
    # station building: wooden walls, lit windows, a big tiled roof with curved eaves
    cv.shape(rect(-0.1, 0.30, 1.1, 0.70), vgrad('#8a5a3a', '#5a3a26', 0.3, 0.7), bevel=0.01, gloss=0.15, shadow=0.3)
    cv.mul(union(*[rect(x, 0.30, x + 0.006, 0.70) for x in np.arange(-0.05, 1.1, 0.06)]), 0.25)
    for x in (0.10, 0.62, 0.86):
        cv.shape(rect(x - 0.06, 0.38, x + 0.06, 0.52), '#ffd890', bevel=0.006, gloss=0.4, shadow=0, outline=0.55)
        cv.over('#6a4428', union(rect(x - 0.003, 0.38, x + 0.003, 0.52), rect(x - 0.06, 0.448, x + 0.06, 0.454), rect(x - 0.03, 0.38, x - 0.025, 0.52),
                                 rect(x + 0.025, 0.38, x + 0.03, 0.52)))
        cv.glow(rect(x - 0.06, 0.38, x + 0.06, 0.52), '#ffc070', 0.04, 0.35)
    roof = poly([(-0.15, 0.33), (-0.05, 0.27), (0.08, 0.17), (0.92, 0.17), (1.05, 0.27), (1.15, 0.33), (1.15, 0.36), (-0.15, 0.36)])
    cv.shape(roof, vgrad('#4a5468', '#2a3040', 0.17, 0.36), bevel=0.016, gloss=0.3, shadow=0.4)
    cv.mul(union(*[line([(x, 0.18), (x + (x - 0.5) * 0.25, 0.35)], 0.004) for x in np.arange(0.1, 0.92, 0.035)]) * roof, 0.35)
    cv.shape(rect(-0.15, 0.345, 1.15, 0.365), '#2a2e3a', bevel=0.006, gloss=0.3, shadow=0.3)
    # the platform beyond the gate (right): the direction the dog is looking
    cv.shape(rect(0.56, 0.50, 1.1, 0.70), vgrad('#3a2a22', '#1e1612', 0.5, 0.7), bevel=0.008, depth=-1, shadow=0, gloss=0, outline=0.4)
    cv.add('#ffc890', rect(0.56, 0.50, 1.1, 0.70) * hmask(0.56, 1.0) * 0.25)
    # hanging lamp
    lx, ly = 0.42, 0.43
    cv.shape(line([(lx, 0.365), (lx, ly - 0.03)], 0.004), '#2a2420', bevel=0, shadow=0, outline=0.3)
    cv.glow(ell(lx, ly, 0.03), '#ffcc70', 0.10, 0.9)
    cv.shape(rrect(lx - 0.022, ly - 0.03, lx + 0.022, ly + 0.03, 0.01), '#fff0c0', bevel=0.008, gloss=0.6, shadow=0, outline=0.5)
    # forecourt
    cv.over(vgrad('#6a6470', '#3a3640', 0.70, 1.0), band(0.70, 1.1, 1.0))
    cv.add('#ffb870', rmask(0.40, 0.84, 0.45) ** 1.5 * 0.35)
    cv.mul(lines([((x, 0.70), (0.5 + (x - 0.5) * 2.0, 1.0)) for x in np.arange(-0.3, 1.3, 0.15)], 0.004) * band(0.70, 1.1), 0.2)
    # the wooden ticket gate
    gt = rects([(0.50, 0.56, 0.53, 0.86), (0.66, 0.56, 0.69, 0.86), (0.48, 0.60, 0.71, 0.63), (0.48, 0.70, 0.71, 0.72)])
    cv.shape(gt, '#9a6a42', bevel=0.006, gloss=0.3, shadow=0.35)
    # commuters hurrying past (blurred by their haste)
    for (x, b, s_, c, h) in ((0.86, 0.83, 0.34, '#3a3a48', 'bowler'), (0.97, 0.86, 0.36, '#5a4a3e', 'cap'), (0.76, 0.78, 0.26, '#4a4038', 'bowler')):
        hand, m, (hx, hy, hr) = person(cv, x, b, s_, c, skin='#e0b490', d=-1, arm=40, arm2=-30, stride=0.4, lean=0.5, robe=0.2, robec=c,
                                       hat=h, hatc='#22202a')
        cv.add('#ffb870', sub(m, shift(m, -0.006, 0)) * 0.4)
    cv.over('#c8b0a0', lines([((0.72, 0.62 + 0.04 * k), (0.80, 0.62 + 0.04 * k)) for k in range(4)], 0.003) * 0.4)
    # a street seller's little food cart: wooden counter, blank cloth curtain, paper lantern, a steaming pot
    cv.shape(rects([(0.015, 0.49, 0.03, 0.80), (0.215, 0.49, 0.23, 0.80)]), '#6a4428', bevel=0.004, gloss=0.2, shadow=0.3)
    cv.shape(poly([(-0.02, 0.50), (0.03, 0.455), (0.22, 0.455), (0.27, 0.50)]), '#3a2c24', bevel=0.01, gloss=0.3, shadow=0.35)
    nr = union(*[rect(x, 0.50, x + 0.044, 0.56) for x in np.arange(0.02, 0.23, 0.05)])
    cv.shape(nr, '#2c4a7a', bevel=0.005, gloss=0.2, shadow=0.2, outline=0.45)
    cv.shape(rect(0.0, 0.64, 0.25, 0.80), vgrad('#a8743c', '#6a4424', 0.64, 0.8), bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(-0.01, 0.625, 0.26, 0.645), '#c08a4a', bevel=0.005, gloss=0.4, shadow=0.25)
    cv.shape(ell(0.05, 0.815, 0.042), '#3a2a1e', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.shape(union(rect(0.15, 0.585, 0.21, 0.625), ell(0.18, 0.585, 0.03, 0.008)), '#5a5a62', bevel=0.006, gloss=0.5, shadow=0.2)
    K.puff(cv, 0.18, 0.56, 0.018, n=4, col='#f2ece4', drift=(0.008, -0.025), a=0.6)
    lnx, lny = 0.095, 0.535
    cv.shape(line([(lnx, 0.50), (lnx, lny - 0.025)], 0.003), '#2a2420', bevel=0, shadow=0, outline=0.3)
    cv.glow(ell(lnx, lny, 0.02), '#ff8040', 0.05, 0.7)
    cv.shape(ell(lnx, lny, 0.02, 0.026), '#e0402a', bevel=0.008, gloss=0.5, shadow=0.1, outline=0.5)
    cv.over('#2a1a14', union(rect(lnx - 0.017, lny - 0.027, lnx + 0.017, lny - 0.021), rect(lnx - 0.017, lny + 0.021, lnx + 0.017, lny + 0.027)))
    # the street seller setting down a bowl for him: indigo coat, white apron and headband
    sx, sb, ss = 0.10, 0.95, 0.42
    hand, m, (hx, hy, hr) = person(cv, sx, sb, ss, '#2a3a64', skin='#e0b490', d=1, arm=(60, 20), arm2=20, lean=1.3, robe=None, legs='#222a44',
                                   hat='hair', hatc='#1e1814')
    cv.shape(m * band(sb - ss * 0.56, sb - ss * 0.14), '#efe6d2', bevel=0.006, gloss=0.2, shadow=0, outline=0.35)
    hb = ell(hx, hy, hr * 1.08, hr * 1.1) * band(hy - hr * 0.98, hy - hr * 0.66)
    cv.shape(union(hb, ell(hx - hr * 1.02, hy - hr * 0.86, hr * 0.26, hr * 0.2), ell(hx - hr * 1.25, hy - hr * 0.62, hr * 0.2, hr * 0.26)),
             '#f6f2ea', bevel=hr * 0.15, gloss=0.3, shadow=0, outline=0.45, ow=0.004)
    face(cv, hx, hy, hr, 1, 'smile')
    # Hachiko, waiting
    a = akita(cv, 0.44, 0.93, 0.40, d=1, col='#ecd4a8', white='#faf4e8', look=8, lit=('#ffd8a0', -1, -0.4, 0.5))
    cv.add('#ffc080', a['mask'] * hmask(0.6, 0.3) * 0.12)
    bwx, bwy = 0.255, 0.955
    cv.shape(union(ell(bwx, bwy, 0.055, 0.016), rect(bwx - 0.055, bwy - 0.03, bwx + 0.055, bwy) * ell(bwx, bwy - 0.012, 0.055, 0.04)),
             '#b8402a', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.55)
    cv.shape(ell(bwx, bwy - 0.03, 0.048, 0.011), '#f4eee0', bevel=0.004, gloss=0.3, shadow=0, outline=0.35)
    cv.add('#ffd8a0', ell(bwx - 0.02, bwy - 0.012, 0.012, 0.008) * 0.5)
    return fin(cv)


ICONS['hz_qz_hachiko'] = hz_qz_hachiko


def truck(cv, cx, base, s, d=1, col='#6a7048', tilt=0.0, crew=None, ol=0.5, door=None):
    """1930s-40s open lorry in side view, cab toward d. s = length. crew = list of (u, hat colour) heads in the bed.
    door = callable(cv, x, y, r) that paints an emblem on the cab door. Returns the mapper."""
    M = mapper(cx, base, s, d, tilt, (0.0, 0.0))
    wheels = [(-0.30, 0.11), (0.34, 0.11)]
    if crew:
        for (u, hc) in crew:
            hx, hy = M(u, 0.52)
            r = 0.055 * s
            cv.shape(rect(hx - r * 1.1, hy, hx + r * 1.1, M(u, 0.30)[1]), '#b8a070', bevel=r * 0.4, gloss=0.2, shadow=0.1, outline=ol)
            cv.shape(ell(hx, hy, r, r * 1.05), '#d8a078', bevel=r * 0.4, gloss=0.2, shadow=0, outline=ol)
            hat(cv, 'slouch', hx, hy, r, hc, d=d)
    bed = poly(MP(M, [(-0.52, 0.20), (0.08, 0.20), (0.08, 0.40), (-0.52, 0.40)]))
    cab = blob(MP(M, [(0.08, 0.20), (0.08, 0.58), (0.28, 0.58), (0.32, 0.42), (0.50, 0.38), (0.53, 0.28), (0.52, 0.20)]), n=4)
    cv.shape(union(bed, cab), col, bevel=0.012 * s / 0.3, gloss=0.3, shadow=0.3, outline=ol)
    cv.mul(lines([MP(M, [(-0.52, 0.30 + 0.0), (0.08, 0.30)])], 0.004) * bed, 0.3)
    cv.shape(poly(MP(M, [(0.12, 0.54), (0.26, 0.54), (0.29, 0.43), (0.12, 0.43)])), '#a8c8d8', bevel=0.004, gloss=0.6, shadow=0, outline=ol)
    if door is not None:
        x, y = M(0.18, 0.31)
        door(cv, x, y, 0.07 * s)
    for (u, v) in wheels:
        x, y = M(u, v)
        cv.shape(ell(x, y, 0.11 * s), '#22201c', bevel=0.03 * s, gloss=0.2, shadow=0.3, outline=ol)
        cv.shape(ell(x, y, 0.05 * s), '#8a8a7a', bevel=0.012 * s, gloss=0.4, shadow=0, outline=ol * 0.6)
    return M


# ============================================================== 11. The Great Emu War (1932)
def hz_qz_emu_war():
    cv = Canvas(4111)
    rng = cv.rng
    cv.fill(vgrad('#1a58b8', '#c4e2f6', 0.0, 0.56))
    for (x, y, s_) in ((0.18, 0.16, 0.08), (0.62, 0.10, 0.10), (0.90, 0.24, 0.06)):
        cl = union(ell(x, y, s_ * 1.3, s_ * 0.5), ell(x - s_ * 0.6, y + s_ * 0.1, s_ * 0.7, s_ * 0.4), ell(x + s_ * 0.5, y - s_ * 0.2, s_ * 0.6, s_ * 0.5))
        cv.shape(cl, '#ffffff', bevel=s_ * 0.3, gloss=0.2, shadow=0, outline=0.15)
    cv.shape(union(*[ell(x, 0.565, 0.06 + 0.03 * math.sin(x * 9), 0.02) for x in np.arange(-0.05, 1.1, 0.07)]), '#6a7a4a', bevel=0.006, shadow=0, outline=0.3)
    cv.over(vgrad('#f2d070', '#c8962e', 0.56, 1.0), band(0.565, 1.1, 1.0))
    n = noise(rng, 30, 2)
    cv.mul(band(0.565, 1.1) * np.clip((n - 0.5) * 2, 0, 1) * 0.25, 1.0)
    cv.mul(lines([((x, 0.565), (0.5 + (x - 0.5) * 3.0, 1.0)) for x in np.arange(-0.4, 1.4, 0.05)], 0.004) * band(0.57, 1.1), 0.15)
    # the lorry far behind, bouncing helplessly, dust trailing
    K.puff(cv, 0.08, 0.585, 0.04, n=5, col='#e8d0a0', drift=(-0.02, -0.01), a=0.75)
    tm = truck(cv, 0.20, 0.60, 0.16, d=1, tilt=10, crew=[(-0.38, '#6a5a3a'), (-0.12, '#5a4a30')])
    gx, gy = tm(-0.25, 0.55)
    cv.shape(union(line([(gx, gy), tm(0.02, 0.78)], 0.007), line([(gx, gy), (gx - 0.01, gy + 0.03)], 0.004)), '#2a2a2a', bevel=0.002, shadow=0, outline=0.4)
    # dozens of emus scattering in every direction
    spots = [(0.595, 0.40, -1), (0.598, 0.60, 1), (0.60, 0.80, 1), (0.605, 0.93, 1), (0.615, 0.50, -1), (0.62, 0.28, 1), (0.64, 0.70, 1),
             (0.655, 0.10, -1), (0.67, 0.42, 1), (0.71, 0.24, -1), (0.73, 0.55, 1), (0.79, 0.10, -1), (0.82, 0.38, 1)]
    for (y, x, d) in spots:
        s_ = 0.055 + 0.11 * (y - 0.595) / 0.23
        K.puff(cv, x - d * s_ * 0.45, y - 0.004, s_ * 0.2, n=3, col='#f6e2a8', drift=(-d * 0.012, -0.004), a=0.65)
        emu(cv, x, y, s_, d=d, pose='run', lean=10 + 12 * rng.random(), kick=0.8 + 0.4 * rng.random(), sh=0.2, col='#64503a',
            tip='#a89070', skin='#a8b8cc')
    # the one that stopped to look back, thoroughly unimpressed
    emu(cv, 0.77, 0.99, 0.58, d=1, pose='stand', look_back=True, lid=0.55, col='#5e4a36', lit=('#fff4d0', -1, -0.7, 0.45))
    wh = Z()
    for x in np.arange(0.0, 1.02, 0.03):
        h = 0.06 + 0.04 * abs(math.sin(x * 37))
        wh = union(wh, line([(x, 1.0), (x + 0.01 * math.sin(x * 21), 0.98 - h)], 0.006), ell(x + 0.01 * math.sin(x * 21), 0.975 - h, 0.008, 0.02))
    cv.shape(wh, '#e8bc50', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.35)
    return fin(cv)


ICONS['hz_qz_emu_war'] = hz_qz_emu_war


# ============================================================== 12. Wojtek (an army camp, 1944)
def bear_emblem(cv, x, y, r):
    cv.shape(ell(x, y, r), '#efe4c8', bevel=r * 0.2, gloss=0.3, shadow=0.1, outline=0.6)
    b = union(ell(x, y + r * 0.2, r * 0.32, r * 0.45), ell(x + r * 0.05, y - r * 0.38, r * 0.22), ell(x - r * 0.12, y - r * 0.56, r * 0.08),
              ell(x + r * 0.2, y - r * 0.55, r * 0.08), rect(x - r * 0.28, y + r * 0.5, x - r * 0.1, y + r * 0.78),
              rect(x + r * 0.1, y + r * 0.5, x + r * 0.28, y + r * 0.78))
    cv.over('#5a3a20', b)
    sh_ = rot(union(rrect(x - r * 0.12, y - r * 0.6, x + r * 0.12, y + r * 0.05, r * 0.1), ell(x, y - r * 0.6, r * 0.12, r * 0.18)), -35, x + r * 0.3, y)
    cv.over('#8a2a1a', shift(sh_, r * 0.3, -r * 0.05))


def hz_qz_wojtek():
    cv = Canvas(4112)
    rng = cv.rng
    cv.fill(vgrad('#86b6e0', '#f8e8c4', 0.0, 0.58))
    K.hills(cv, 0.50, '#b8a87a', 0.035, seed_scale=3, soft=1.5)
    for (x, h) in ((0.06, 0.20), (0.11, 0.15), (0.94, 0.18)):
        cv.shape(ell(x, 0.56 - h / 2, 0.025, h / 2), '#3a5a30', bevel=0.012, gloss=0.2, shadow=0.2)
    # olive tents
    for (x, w, h, b) in ((0.24, 0.30, 0.15, 0.60), (0.62, 0.26, 0.13, 0.57)):
        cv.shape(poly([(x - w / 2, b), (x - w * 0.3, b - h), (x + w * 0.3, b - h), (x + w / 2, b)]), '#6e7444', bevel=0.012, gloss=0.2, shadow=0.3)
        cv.shape(poly([(x - w * 0.3, b - h), (x - w * 0.36, b - h * 0.6), (x - w / 2, b), (x - w * 0.42, b)]), '#5a6036', bevel=0.006, shadow=0, outline=0.4)
        cv.shape(poly([(x - w * 0.06, b), (x, b - h * 0.65), (x + w * 0.06, b)]), '#2a2c1c', bevel=0, shadow=0, outline=0.3)
    cv.over(vgrad('#e6cc94', '#b89860', 0.58, 1.0), band(0.59, 1.1, 1.0))
    cv.mul(blob([(0.30, 0.94), (0.46, 0.91), (0.64, 0.93), (0.60, 0.97), (0.34, 0.97)]), 0.3)
    # the lorry with the company's emblem on its door
    truck(cv, 0.87, 0.74, 0.36, d=-1, col='#6a7044', door=bear_emblem)
    # the laughing soldiers
    hand, m, (hx, hy, hr) = person(cv, 0.13, 0.99, 0.50, '#c8b07a', skin='#e8b890', d=1, arm=(80, 110), arm2=(40, 150), robe=None, legs='#a89060')
    hat(cv, 'beret', hx, hy, hr, '#3a3a30', d=1)
    face(cv, hx, hy, hr, 1, 'laugh')
    hand, m, (hx, hy, hr) = person(cv, 0.75, 0.92, 0.42, '#c8b07a', skin='#d8a070', d=-1, arm=(70, 130), arm2=(70, 130), robe=None, legs='#a89060')
    hat(cv, 'beret', hx, hy, hr, '#4a3a2a', d=-1)
    face(cv, hx, hy, hr, -1, 'laugh')
    # Wojtek, cheerfully carrying the shells
    bear_with_crate(cv, 0.44, 0.95, 0.60, col='#7a4c2a', muzzle='#c8a070', crate='#b07a40', lit=('#fff0c8', -1, -0.6, 0.45))
    return fin(cv)


ICONS['hz_qz_wojtek'] = hz_qz_wojtek


# ============================================================== 13. Mayor Stubbs (a mountain town, the 2000s)
def plaid(cv, m, base, dark, light, p=0.03, w=0.008):
    cv.over(base, m)
    g = union(*[rect(x, -0.1, x + w, 1.1) for x in np.arange(-0.2, 1.2, p)])
    h = union(*[rect(-0.3, y, 1.3, y + w) for y in np.arange(0.0, 1.0, p)])
    cv.over(dark, union(g, h) * m * 0.55)
    cv.over(light, inter(g, h) * m * 0.5)


def hz_qz_mayor_stubbs():
    cv = Canvas(4113)
    rng = cv.rng
    cv.fill(vgrad('#b07a44', '#6a4426', 0.0, 0.72))
    cv.mul(union(*[rect(x, 0.0, x + 0.005, 0.72) for x in np.arange(0.0, 1.0, 0.07)]), 0.3)
    # window on the snowy peaks
    wx0, wy0, wx1, wy1 = 0.05, 0.08, 0.40, 0.42
    win = rect(wx0, wy0, wx1, wy1)
    sub_ = Canvas(7)
    sub_.fill(vgrad('#7a9cc8', '#dce8f4', wy0, wy1))
    K.mountains(sub_, wy1 - 0.06, '#8aa0c0', n=3, height=0.20, snow=True, jitter=0.4)
    sub_.over('#f4f8fc', band(wy1 - 0.07, 1.1))
    sparkles(sub_, 40, wx0, wy0, wx1, wy1, '#ffffff', 0.002, 0.005, a=0.9, glow=0.2)
    cv.img = cv.img * (1 - win[..., None]) + sub_.img * win[..., None]
    cv.shape(sub(rect(wx0 - 0.015, wy0 - 0.015, wx1 + 0.015, wy1 + 0.015), win), '#5a3a20', bevel=0.008, gloss=0.3, shadow=0.3)
    cv.shape(union(rect((wx0 + wx1) / 2 - 0.006, wy0, (wx0 + wx1) / 2 + 0.006, wy1), rect(wx0, (wy0 + wy1) / 2 - 0.006, wx1, (wy0 + wy1) / 2 + 0.006)),
             '#5a3a20', bevel=0.004, shadow=0.15)
    cv.shape(rect(wx0 - 0.03, wy1 + 0.012, wx1 + 0.03, wy1 + 0.035), '#7a5030', bevel=0.006, gloss=0.3, shadow=0.3)
    # shelves of goods
    for y in (0.20, 0.36, 0.52):
        cv.shape(rect(0.43, y, 0.62, y + 0.015), '#5a3a20', bevel=0.004, shadow=0.3)
        for i, x in enumerate(np.arange(0.445, 0.61, 0.032)):
            c = ('#c8402a', '#e8c040', '#4a8ac8', '#5aa050', '#e8e0d0')[(i + int(y * 10)) % 5]
            h = 0.06 + 0.02 * ((i * 7 + int(y * 100)) % 3)
            cv.shape(rrect(x, y - h, x + 0.024, y, 0.004), c, bevel=0.004, gloss=0.4, shadow=0.15, outline=0.45, ow=0.004)
    # the door, open on the snow, with tourists squeezing through
    dx0, dx1, dy0, dy1 = 0.66, 0.95, 0.10, 0.72
    cv.shape(rect(dx0, dy0, dx1, dy1), vgrad('#c8dcf0', '#f4f8fc', dy0, dy1), bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.5)
    sparkles(cv, 25, dx0, dy0, dx1, dy1, '#ffffff', 0.002, 0.005, a=0.9, glow=0.2)
    cv.shape(sub(rect(dx0 - 0.02, dy0 - 0.02, dx1 + 0.02, dy1), rect(dx0, dy0, dx1, dy1 + 0.1)), '#5a3a20', bevel=0.008, gloss=0.3, shadow=0.3)
    for (x, b, s_, c, k) in ((0.76, 0.80, 0.40, '#d8402a', 'beanie'), (0.88, 0.82, 0.42, '#3a7ac0', 'beanie'), (0.70, 0.86, 0.38, '#5aa050', None)):
        hand, m, (hx, hy, hr) = person(cv, x, b, s_, c, skin='#f0c8a0', d=-1, arm=(70, 140), arm2=(60, 140), robe=None)
        if k:
            cv.shape(ell(hx, hy - hr * 0.5, hr * 1.05, hr * 0.75) * band(-1, hy - hr * 0.2), lighten(c, 0.3), bevel=hr * 0.3, gloss=0.2, shadow=0, outline=0.45)
            cv.shape(ell(hx, hy - hr * 1.25, hr * 0.3), '#f4f0e8', bevel=hr * 0.2, shadow=0, outline=0.4)
        cx_, cy_ = hx - hr * 1.3, hy + hr * 0.1
        cv.shape(rrect(cx_ - hr * 0.8, cy_ - hr * 0.55, cx_ + hr * 0.6, cy_ + hr * 0.55, hr * 0.15), '#22222a', bevel=hr * 0.2, gloss=0.5, shadow=0.2, outline=0.5)
        cv.shape(ell(cx_ - hr * 0.8, cy_, hr * 0.3), '#606a7a', bevel=hr * 0.1, gloss=0.8, shadow=0, outline=0.4)
    cv.glow(ell(0.62, 0.53, 0.02), '#ffffff', 0.05, 0.9)
    cv.add('#ffffff', K.star(0.62, 0.53, 0.05, 4, 0.2) * 0.9)
    # the shopkeeper, grinning, leaning on the counter
    sx, sb, ss = 0.17, 1.08, 0.62
    hand, m, (hx, hy, hr) = person(cv, sx, sb, ss, '#b8382a', skin='#e8b890', d=1, arm=(100, 60), arm2=(100, 50), lean=0.4, robe=None,
                                   hat='hair', hatc='#eeeae4')
    plaid(cv, m * band(hy + hr * 1.6, 0.705), '#b8382a', '#2a1a1a', '#f0d0a0', 0.028, 0.007)
    cv.shape(union(ell(hx + hr * 0.55, hy + hr * 0.45, hr * 0.5, hr * 0.18)), '#f2f0ea', bevel=hr * 0.1, gloss=0.2, shadow=0, outline=0.4)
    face(cv, hx, hy, hr, 1, 'grin')
    # the counter
    ct = rect(-0.1, 0.70, 1.1, 1.1)
    cv.shape(ct, vgrad('#9a6236', '#5a3418', 0.70, 1.0), bevel=0.012, gloss=0.3, shadow=0.4)
    cv.shape(rect(-0.1, 0.68, 1.1, 0.72), '#b87a44', bevel=0.008, gloss=0.4, shadow=0.35)
    cv.mul(union(*[rect(x, 0.72, x + 0.005, 1.0) for x in np.arange(0.0, 1.0, 0.1)]) * ct, 0.3)
    arm_ = rrect(0.10, 0.655, 0.26, 0.695, 0.015)
    cv.shape(arm_, '#b8382a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    plaid(cv, arm_, '#b8382a', '#2a1a1a', '#f0d0a0', 0.028, 0.007)
    cv.shape(ell(0.275, 0.678, 0.035, 0.022), '#e8b890', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.45)
    # His Honour, on the counter
    cat_front(cv, 0.48, 0.705, 0.40, lit=('#ffe0b0', -1, -0.6, 0.35))
    return fin(cv)


ICONS['hz_qz_mayor_stubbs'] = hz_qz_mayor_stubbs


# ============================================================== 14. Water bears on the Moon (2019)
def hz_qz_moon_tardigrades():
    cv = Canvas(4114)
    rng = cv.rng
    cv.fill(vgrad('#010206', '#0a0c18', 0.0, 0.58))
    K.stars(cv, 70, region=lambda x, y: y < 0.55)
    K.planet(cv, 0.84, 0.22, 0.075, 'earth')
    cv.over(vgrad('#9a9a96', '#4a4a48', 0.58, 1.0), band(0.585, 1.1, 1.0))
    n = noise(rng, 20, 3)
    cv.img = np.clip(cv.img * (1 - 0.2 * band(0.58, 1.1)[..., None] * (n[..., None] - 0.5)), 0, 1)
    for (x, y, r) in ((0.78, 0.66, 0.06), (0.95, 0.74, 0.05), (0.62, 0.95, 0.09), (0.55, 0.64, 0.04)):
        cm = ell(x, y, r, r * 0.3)
        cv.mul(cm, 0.35)
        cv.add('#ffffff', sub(shift(cm, 0.0, 0.006), cm) * 0.3)
    # the crumpled lander and the shiny disc in the dust
    lx, ly = 0.74, 0.82
    cv.mul(ell(lx + 0.03, ly + 0.03, 0.12, 0.025, soft=3.0), 0.5)
    legs = lines([((lx - 0.06, ly), (lx - 0.11, ly + 0.04)), ((lx + 0.05, ly), (lx + 0.12, ly - 0.02)), ((lx, ly + 0.01), (lx + 0.02, ly + 0.05))], 0.008)
    cv.shape(legs, '#c8c8cc', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5)
    body = poly([(lx - 0.07, ly + 0.01), (lx - 0.05, ly - 0.05), (lx - 0.01, ly - 0.07), (lx + 0.03, ly - 0.04), (lx + 0.07, ly - 0.05),
                 (lx + 0.08, ly), (lx + 0.03, ly + 0.025), (lx - 0.03, ly + 0.02)])
    cv.shape(body, '#d8a838', bevel=0.012, gloss=0.7, shadow=0.3, outline=0.55)
    cv.mul(lines([((lx - 0.05, ly - 0.03), (lx + 0.02, ly)), ((lx, ly - 0.06), (lx + 0.05, ly - 0.01)), ((lx - 0.06, ly + 0.0), (lx - 0.02, ly - 0.05))], 0.004) * body, 0.35)
    cv.shape(rot(rect(lx + 0.06, ly - 0.10, lx + 0.15, ly - 0.06), 25, lx + 0.06, ly - 0.08), '#2a3a6a', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.5)
    cv.shape(ell(lx - 0.02, ly - 0.075, 0.018, 0.01), '#e8e8ea', bevel=0.004, gloss=0.6, shadow=0.1, outline=0.4)
    dx, dy = 0.88, 0.89
    cv.shape(ell(dx, dy, 0.045, 0.016), '#e8eef4', bevel=0.008, gloss=0.9, shadow=0.35, outline=0.5)
    cv.add('#ffffff', ell(dx - 0.015, dy - 0.005, 0.012, 0.004) * 0.9)
    cv.mul(ring(dx, dy, 0.03, 0.01, 0.003), 0.25)
    # the magnifying view: one water bear among the grains of moon dust
    mcx, mcy, mr = 0.34, 0.47, 0.29
    lens = ell(mcx, mcy, mr)
    zoom_ = poly([(mcx + mr * 0.62, mcy + mr * 0.78), (0.66, 0.86), (mcx + mr * 0.95, mcy + mr * 0.3)])
    cv.over('#c8e0ff', zoom_ * 0.12)
    cv.shape(sub(line([(mcx + mr * 0.62, mcy + mr * 0.78), (0.66, 0.86)], 0.004), lens), '#c8d8f0', bevel=0, shadow=0, outline=0.2)
    cv.shape(sub(line([(mcx + mr * 0.95, mcy + mr * 0.3), (0.66, 0.86)], 0.004), lens), '#c8d8f0', bevel=0, shadow=0, outline=0.2)
    cv.shape(ring(0.66, 0.86, 0.018, 0.012, 0.004), '#c8d8f0', bevel=0, shadow=0, outline=0.3)
    inner = Canvas(9)
    inner.fill(rgrad(mcx - 0.06, mcy - 0.08, mr * 1.3, '#4a5a74', '#141c2c'))
    gr = []
    for i in range(14):
        a = rng.random() * 6.283
        r_ = mr * (0.35 + 0.6 * rng.random())
        gr.append((mcx + r_ * math.cos(a), mcy + r_ * math.sin(a), 0.012 + 0.03 * rng.random()))
    for (x, y, r_) in gr:
        g = blob([(x + r_ * math.cos(t) * (0.8 + 0.4 * rng.random()), y + r_ * math.sin(t) * (0.8 + 0.4 * rng.random())) for t in np.linspace(0, 6.0, 7)], n=4)
        inner.shape(g, '#8a8a8a', bevel=r_ * 0.4, gloss=0.3, shadow=0.3, outline=0.5)
    tardigrade(inner, mcx + 0.0, mcy - 0.01, 0.40, d=1, col='#f0d4c0', inner='#c88a86', ang=24)
    sparkles(inner, 20, mcx - mr, mcy - mr, mcx + mr, mcy + mr, '#c8d8ff', 0.002, 0.004, a=0.6, glow=0.2)
    cv.img = cv.img * (1 - lens[..., None]) + inner.img * lens[..., None]
    cv.add('#ffffff', ell(mcx - mr * 0.45, mcy - mr * 0.5, mr * 0.35, mr * 0.18, soft=6.0) * lens * 0.18)
    cv.shape(ring(mcx, mcy, mr + 0.012, mr + 0.012, 0.03), agrad('#e8ecf2', '#6a7480', 55), bevel=0.012, depth=1.3, gloss=0.6, shadow=0.4, grad=0)
    return fin(cv)


ICONS['hz_qz_moon_tardigrades'] = hz_qz_moon_tardigrades


# ============================================================== MEMORIAL BUILDINGS (64 px icons, bronze frame)
BRONZE = '#b07a3c'


def laurel(cv, cx, cy, r, col='#4f9a3a', w=None):
    lv = Z()
    for side in (-1, 1):
        for i in range(6):
            a = math.radians(100 + 26 * i) if side < 0 else math.radians(80 - 26 * i)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            lv = union(lv, X.leaf(x, y, r * 0.55, -math.degrees(a) + (90 if side < 0 else -90)))
    cv.shape(lv, col, bevel=r * 0.15, gloss=0.35, shadow=0.25, outline=0.45, ow=0.006)
    cv.shape(ell(cx, cy + r * 1.0, r * 0.22, r * 0.14), '#c8382a', bevel=r * 0.08, gloss=0.4, shadow=0.1, outline=0.4, ow=0.005)


def hz_riderless_mare_statue():
    cv = Canvas(4201)
    cv.fill(vgrad('#2e6cc4', '#bfe0f5', 0.0, 1.0))
    cv.over('#ffffff', np.clip((noise(cv.rng, 4, 3) - 0.6) * 2.4, 0, 1) * 0.35)
    # pale stone pedestal with a laurel wreath
    cv.shape(rect(0.16, 0.87, 0.84, 0.95), '#d8d0c0', bevel=0.012, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.22, 0.67, 0.78, 0.88), vgrad('#f6f2e8', '#cfc6b4', 0.67, 0.88), bevel=0.016, gloss=0.3, shadow=0.35)
    cv.shape(rect(0.17, 0.63, 0.83, 0.685), '#efe8da', bevel=0.012, gloss=0.3, shadow=0.3)
    laurel(cv, 0.50, 0.77, 0.06)
    # the bronze mare, galloping with no rider, saddle cloth empty
    hz = horse(cv, 0.47, 0.64, 0.245, d=1, col=BRONZE, mane='#8a5a2a', pose='gallop', tail='stream', flow=1.0, gloss=0.7,
               hoofc='#6a4420', far=0.25, lit=('#fff0c8', -1, -0.8, 0.5), ol=0.6)
    M = hz['M']
    cloth = blob(MP(M, [(0.22, 1.04), (-0.02, 0.99), (-0.24, 1.03), (-0.26, 0.74), (0.0, 0.70), (0.22, 0.74)]))
    cv.shape(cloth, '#7a3a2a', bevel=0.012, gloss=0.5, shadow=0.2, outline=0.55)
    cv.shape(sub(cloth, shift(cloth, 0, -0.012)) * vmask(0.3, 0.5), '#f0c850', bevel=0.003, gloss=0.6, shadow=0, outline=0)
    return fin(cv, 'bronze')


ICONS['hz_riderless_mare_statue'] = hz_riderless_mare_statue


def hz_sacred_goose_pen():
    cv = Canvas(4202)
    K.sky(cv, 'day', horizon=0.80, clouds=0.25)
    cv.over(vgrad('#8ab860', '#5a8a3a', 0.80, 1.0), band(0.79, 1.1, 1.0))
    # corner of the white temple
    cv.shape(rect(0.04, 0.68, 0.50, 0.75), '#e8e4da', bevel=0.012, shadow=0.3)
    K.columns(cv, 0.04, 0.46, 0.30, 0.685, n=3, col='#f6f4ee')
    cv.shape(rect(0.03, 0.24, 0.48, 0.31), '#f2efe6', bevel=0.012, shadow=0.3)
    cv.shape(poly([(0.01, 0.245), (0.50, 0.245), (0.01, 0.10)]), '#f8f6f0', bevel=0.02, shadow=0.3)
    # the little pen with its red tiled roof
    cv.shape(rect(0.42, 0.52, 0.93, 0.84), vgrad('#d8ccb4', '#a8987c', 0.52, 0.84), bevel=0.014, gloss=0.2, shadow=0.35)
    cv.mul(union(*[rect(0.42, y, 0.93, y + 0.006) for y in (0.60, 0.68, 0.76)]) * rect(0.42, 0.52, 0.93, 0.84), 0.3)
    roof = poly([(0.38, 0.54), (0.48, 0.40), (0.92, 0.40), (0.97, 0.54)])
    cv.shape(roof, '#c8442c', bevel=0.02, gloss=0.4, shadow=0.35)
    cv.mul(union(*[line([(x, 0.40), (x - 0.03, 0.54)], 0.008) for x in np.arange(0.50, 0.95, 0.06)]) * roof, 0.3)
    cv.shape(rect(0.54, 0.62, 0.80, 0.84), '#4a3426', bevel=0.008, depth=-1, shadow=0, gloss=0, outline=0.5)
    # two geese in the pen, the third in front honking
    goose(cv, 0.73, 0.84, 0.22, d=-1, pose='alert', wings=0, open_=False, sh=0.3)
    goose(cv, 0.61, 0.86, 0.22, d=1, pose='alert', wings=0, open_=False, sh=0.3)
    goose(cv, 0.40, 0.93, 0.34, d=1, pose='honk', wings=0, open_=True, neck=8, sh=0.35, lit=('#ffffff', -1, -0.7, 0.4))
    # a bowl of grain by the gate
    cv.shape(union(ell(0.84, 0.90, 0.07, 0.022), rect(0.77, 0.86, 0.91, 0.90) * ell(0.84, 0.88, 0.07, 0.045)), '#b8763a', bevel=0.012, gloss=0.4, shadow=0.35)
    cv.shape(ell(0.84, 0.862, 0.06, 0.016), '#f0d070', bevel=0.006, gloss=0.3, shadow=0, outline=0.4)
    return fin(cv, 'bronze')


ICONS['hz_sacred_goose_pen'] = hz_sacred_goose_pen


def hz_marble_stall():
    cv = Canvas(4203)
    rng = cv.rng
    cv.fill(vgrad('#f4eae4', '#d8c4bc', 0, 1))
    # the warm, straw-lit stall behind the arch
    cv.shape(union(rect(0.18, 0.30, 0.82, 0.92), ell(0.50, 0.30, 0.32, 0.22)), vgrad('#e0b878', '#9a7044', 0.1, 0.9), bevel=0.02, depth=-1,
             shadow=0, gloss=0, outline=0.5)
    # Incitatus looking out over the half door
    hz = horse(cv, 0.70, 1.08, 0.48, d=-1, col='#3e2416', mane='#160a04', pose='stand', neck=14, tail='hang', gloss=0.5, ol=0.6,
               parts=('body', 'near'), lit=('#fff2e8', -1, -0.6, 0.5))
    M = hz['M']
    bl = blob(MP(M, [(0.45, 1.08), (0.20, 1.04), (-0.10, 1.00), (-0.10, 0.72), (0.30, 0.66), (0.52, 0.80)]))
    cv.shape(bl * hz['mask'], '#6a2a8a', bevel=0.02, gloss=0.5, shadow=0.15, outline=0.5)
    cpts = MP(M, rotl([(0.43, 1.25), (0.52, 1.16), (0.615, 1.07)], 14, *H_NPIV))
    cv.shape(curve(cpts, 0.05), '#f0c850', bevel=0.012, gloss=0.8, shadow=0.2, outline=0.55)
    for i, p in enumerate(cr(cpts, 2, closed=False)[1:-1]):
        cv.shape(ell(p[0], p[1], 0.022), ('#d82a3a', '#2ab05a')[i % 2], bevel=0.01, gloss=0.9, shadow=0, outline=0.55)
    # rose-marble frame and gilded arch, drawn over the horse so it stays inside the stall
    fr = sub(union(rect(0.06, 0.18, 0.94, 0.95), ell(0.50, 0.24, 0.44, 0.25)), union(rect(0.18, 0.30, 0.82, 0.96), ell(0.50, 0.30, 0.32, 0.22)))
    fr = union(fr, sub(band(-0.1, 1.1), union(rect(0.06, 0.18, 0.94, 0.95), ell(0.50, 0.24, 0.44, 0.25))))
    cv.img = cv.img * (1 - fr[..., None])
    bgc = Canvas(4203)
    bgc.fill(vgrad('#f4eae4', '#d8c4bc', 0, 1))
    marble(bgc, band(-0.1, 1.1), '#f2e8e2', '#c8a4a4', bgc.rng, 4, 0.3)
    outer = sub(band(-0.1, 1.1), union(rect(0.06, 0.18, 0.94, 0.95), ell(0.50, 0.24, 0.44, 0.25)))
    cv.img = cv.img + bgc.img * outer[..., None]
    marble(cv, sub(fr, outer), '#e8b4b0', '#b87a7a', rng, 6, 0.4)
    cv.shape(sub(ell(0.50, 0.30, 0.345, 0.245), ell(0.50, 0.30, 0.31, 0.205)) * band(-1, 0.30), '#f0c850', bevel=0.008, gloss=0.6, shadow=0.1)
    # the half door of white marble with gold trim, and the ivory manger
    door = rect(0.18, 0.66, 0.82, 0.92)
    marble(cv, door, '#f6f2ee', '#c8b0b0', rng, 5, 0.3)
    cv.shape(rect(0.16, 0.64, 0.84, 0.68), '#f0c850', bevel=0.008, gloss=0.7, shadow=0.3)
    cv.shape(sub(rect(0.25, 0.72, 0.75, 0.88), rect(0.27, 0.74, 0.73, 0.86)), '#e0b450', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    return fin(cv, 'bronze')


ICONS['hz_marble_stall'] = hz_marble_stall


def hz_hachiko_statue():
    cv = Canvas(4204)
    cv.fill(vgrad('#f0a060', '#ffe0b0', 0.0, 0.75))
    cv.add('#fff0d0', rmask(0.70, 0.30, 0.6) ** 2 * 0.5)
    # station entrance behind: a warm lit doorway
    cv.shape(rect(0.58, 0.12, 0.98, 0.80), '#8a5a3a', bevel=0.01, shadow=0.2)
    cv.shape(rect(0.66, 0.24, 0.90, 0.80), '#ffd890', bevel=0.006, depth=-1, shadow=0, gloss=0.2, outline=0.4)
    cv.over(vgrad('#c8a080', '#8a6a58', 0.75, 1.0), band(0.76, 1.1, 1.0))
    # blurred legs and shoes of passing travellers
    leg = Z()
    for (x, h) in ((0.12, 0.30), (0.20, 0.32), (0.74, 0.30), (0.82, 0.28), (0.90, 0.31)):
        leg = union(leg, rect(x - 0.025, 0.80 - h, x + 0.025, 0.80), ell(x + 0.02, 0.80, 0.04, 0.018))
    cv.over('#4a3a40', blur(leg, 0.012) * 0.75)
    cv.over('#4a3a40', blur(shift(leg, 0.04, 0.0), 0.02) * 0.35)
    # low granite plinth with fresh flowers
    cv.shape(rect(0.18, 0.72, 0.82, 0.90), vgrad('#a8a8ac', '#6a6a70', 0.72, 0.9), bevel=0.016, gloss=0.3, shadow=0.4)
    cv.shape(rect(0.16, 0.70, 0.84, 0.745), '#b8b8bc', bevel=0.01, gloss=0.4, shadow=0.25)
    # the bronze Akita, sitting and waiting
    akita(cv, 0.47, 0.705, 0.52, d=1, col=BRONZE, metal=True, look=6, lit=('#fff0c8', 1, -0.6, 0.5), sh=0.4)
    for (x, c) in ((0.24, '#e83a3a'), (0.30, '#f4f0e8'), (0.70, '#f0c830'), (0.76, '#e85aa0')):
        cv.shape(line([(x, 0.90), (x + 0.015, 0.84)], 0.008), '#3a7a2a', bevel=0, shadow=0.1, outline=0.4)
        cv.shape(ell(x + 0.016, 0.835, 0.026), c, bevel=0.01, gloss=0.4, shadow=0.15, outline=0.5)
    return fin(cv, 'bronze')


ICONS['hz_hachiko_statue'] = hz_hachiko_statue
