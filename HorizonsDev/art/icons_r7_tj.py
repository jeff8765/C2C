"""Horizons round 7 "Tapestry" - batch TJ, the thread "the Scales" (law and rights).

  9 technology emblems   fin(cv, 'azure')            hz_tech_*
 12 buildings            fin(cv, 'bronze' / 'steel')  (era of the prerequisite technology; the orbital court 'steel')
  6 wonders              icon + splash from ONE scene function, World fin(cv, 'gold', 'gold'),
                         National (The Inns of Court) fin(cv, 'silver', 'silver')

Documents, tablets and charters carry strokes that suggest writing - never letters or digits.

Render:   python icons_r7_tj.py [ids]                       -> 64 px icons, out/r7_tj_icon_<n>.png (15 per sheet)
          PAINT_MODE=splash python icons_r7_tj.py [ids]     -> 720x480 splashes, out/r7_tj_splash_<n>.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, rmask, rim, bez, head, fig
import kit_people as KP

ICON = (MODE == 'icon')
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent value: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def tex(cv, m, scale=10, amt=0.18, cut=0.35):
    """Darken a mask region with smooth noise (stone, wood, leather)."""
    n = noise(cv.rng, scale, 3)
    cv.mul(m * np.clip(n - cut, 0, 1), amt)


def colwhere(cond, a, b):
    return np.where(cond[..., None], C(a), C(b)).astype(np.float32)


def quad_map(q, u, v):
    """Point (u, v) of the unit square mapped into the quad q = (top-left, top-right, bottom-right, bottom-left)."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = q
    tx, ty = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    bx, by = x3 + (x2 - x3) * u, y3 + (y2 - y3) * u
    return (tx + (bx - tx) * v, ty + (by - ty) * v)


def writing_quad(cv, q, rows, col, w, alpha=0.8, u0=0.08, u1=0.92, v0=0.12, v1=0.88, seg=(0.08, 0.26), gap=0.05,
                 wig=0.010, mask=None):
    """Rows of handwriting-like strokes (never letters) laid into the quad q. Returns the stroke mask."""
    segs = []
    for r in range(rows):
        v = v0 + (v1 - v0) * r / max(1, rows - 1)
        u = u0 + cv.rng.random() * 0.03
        uend = u1 - (0.25 + 0.2 * cv.rng.random() if r == rows - 1 and rows > 2 else 0.0)
        while u < uend - 0.03:
            L = seg[0] + (seg[1] - seg[0]) * cv.rng.random()
            ue = min(uend, u + L)
            n = max(2, int((ue - u) / 0.025))
            ph = cv.rng.random() * 6
            segs.append([quad_map(q, u + (ue - u) * i / n, v + wig * math.sin(i * 2.3 + ph)) for i in range(n + 1)])
            u = ue + gap * (0.6 + 0.8 * cv.rng.random())
    m = lines(segs, w, 0.5)
    if mask is not None:
        m = m * mask
    cv.over(col, m * alpha)
    return m


def writing(cv, x0, y0, x1, y1, rows, col, w, alpha=0.8, **kw):
    return writing_quad(cv, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), rows, col, w, alpha, u0=0.0, u1=1.0, v0=0.0, v1=1.0, **kw)


def wedges(cv, keep, x0, x1, y0, y1, step, sz, col, alpha=0.85):
    """Rows of cuneiform-like wedge marks (heads and tails), clipped to the mask keep. Returns the mark mask."""
    ps, ls_ = [], []
    y = y0
    while y <= y1 + 1e-6:
        x = x0 + cv.rng.random() * sz
        while x < x1 - sz * 1.5:
            k = cv.rng.random()
            if k < 0.55:
                ps.append([(x, y - sz * 0.45), (x + sz * 0.75, y), (x, y + sz * 0.45)])
                ls_.append([(x + sz * 0.5, y), (x + sz * 1.6, y)])
                x += sz * 2.0
            elif k < 0.85:
                ps.append([(x - sz * 0.42, y - sz * 0.62), (x + sz * 0.42, y - sz * 0.62), (x, y + sz * 0.05)])
                ls_.append([(x, y - sz * 0.3), (x, y + sz * 0.62)])
                x += sz * 1.1
            else:
                x += sz * 1.4
        y += step
    wm = union(polys(ps, 0.4), lines(ls_, max(0.003, sz * 0.22), 0.4)) * keep
    cv.over(col, wm * alpha)
    return wm


def engrave(cv, m, a=0.5):
    """Bright lower-right lip under incised marks (light from the top-left)."""
    cv.add('#ffffff', np.clip(shift(m, 0.003, 0.004) - m, 0, 1) * a)


def bricks(cv, m, x0, x1, y0, y1, bw, bh, col, alpha=0.5, w=0.003):
    segs = []
    y, row = y0, 0
    while y < y1:
        segs.append([(x0, y), (x1, y)])
        x = x0 + (bw / 2 if row % 2 else 0.0)
        while x < x1:
            segs.append([(x, y), (x, min(y1, y + bh))])
            x += bw
        y += bh
        row += 1
    cv.over(col, lines(segs, w, 0.4) * m * alpha)


def glint(cv, x, y, r, col='#ffffff', a=1.0):
    cv.add(col, star(x, y, r, 4, 0.16, rot=0.0) * a)
    cv.add(col, ell(x, y, r * 0.22, soft=1.0) * a)


def rr(cx, cy, w, h, ang, rad=0.0):
    """Rotated (rounded) rectangle centred on (cx, cy); ang degrees counter-clockwise."""
    m = rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, rad) if rad else rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return rot(m, ang, cx, cy) if ang else m


def circuit(cv, region, rng, n, x0, x1, y0, y1, col, w=0.008, dot=0.012, step=0.05, glow=0.5, alpha=0.95):
    """Random right-angle / 45-degree circuit traces with solder pads, clipped to region."""
    segs, pads = [], []
    for _ in range(n):
        x = x0 + (x1 - x0) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        x, y = round(x / step) * step, round(y / step) * step
        pts = [(x, y)]
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        d = dirs[int(rng.integers(0, 4))]
        for _k in range(int(rng.integers(2, 5))):
            L = step * int(rng.integers(1, 4))
            if rng.random() < 0.35:
                dd = (d[0] + (d[1] if d[1] else 0), d[1] + (d[0] if d[0] else 0))
                dd = (max(-1, min(1, dd[0])), max(-1, min(1, dd[1])))
                x, y = x + dd[0] * L * 0.7, y + dd[1] * L * 0.7
            else:
                x, y = x + d[0] * L, y + d[1] * L
            pts.append((x, y))
            if rng.random() < 0.5:
                d = (d[1], d[0]) if rng.random() < 0.5 else (-d[1], -d[0])
        segs.append(pts)
        pads.append(pts[-1])
        if rng.random() < 0.5:
            pads.append(pts[0])
    tm = lines(segs, w, 0.5)
    pm = ells([(px, py, dot, dot) for (px, py) in pads], 0.5)
    m = union(tm, pm) * region
    cv.glow(m, col, 0.012, glow)
    cv.over(lighten(col, 0.25), m * alpha)
    cv.mul(ells([(px, py, dot * 0.45, dot * 0.45) for (px, py) in pads], 0.5) * region, 0.6)
    return m


# ---------------------------------------------------------------- people
def man(cv, x, base, s, d=1, cloth='#7a5a3a', skin='#c8906a', hat=None, hatc='#2a2018', hand=None, hand2=None,
        robe=None, robec=None, legc='#3a3028', collar=None, sh=0.3, ol=0.5, wide=1.0, stride=0.0, shoe='#22180f',
        sleeve=None, sash=None, hairc='#2a1a10', lit=None):
    """Standing person of height s facing d (+1 right / -1 left). hand / hand2: target point of the front / back
    hand (None = hanging). robe: None = legs in legc; a number = robe whose hem sits that fraction of s above the
    feet (0 = full length), in cloth (or robec). collar: colour of a wide falling collar. hat: any head() hat of
    icons_r2_ev or one of khepresh, hittite, wig, long, kepi, broad, skull, coif, curls. Returns dict."""
    tw = s * 0.12 * wide
    sy = base - s * 0.755
    wy = base - s * 0.45
    hx, hy, hr = x + d * s * 0.008, base - s * 0.885, s * 0.08
    aw = s * 0.062
    slv = sleeve or cloth
    bv = max(0.004, s * 0.03)

    def arm_pts(hp, front):
        sg = 1 if front else -1
        p0 = (x + sg * d * tw * 0.70, sy + s * 0.035)
        if hp is None:
            hp = (x + sg * d * tw * 1.05, base - s * 0.42)
        mx, my = (p0[0] + hp[0]) / 2, (p0[1] + hp[1]) / 2
        dist = math.hypot(hp[0] - p0[0], hp[1] - p0[1])
        my += max(0.0, s * 0.34 - dist) * 0.55 + s * 0.012
        return [p0, (mx, my), hp]

    out = dict(head=(hx, hy, hr))
    # back arm
    pa = arm_pts(hand2, False)
    cv.shape(KP.limb_m(pa, aw, 1.20, 1.0, 0.80), darken(slv, 0.2), bevel=bv, gloss=0.15, shadow=sh * 0.5, outline=ol, ow=0.006)
    cv.shape(KP.palm_m(pa, aw * 1.08, d), darken(skin, 0.15), bevel=bv * 0.6, shadow=0, outline=ol, ow=0.005)
    out['hand2'] = pa[-1]
    # legs
    if robe is None:
        fx = [x - tw * 0.45 - stride * s, x + tw * 0.45 + stride * s]
        lm = union(*[KP.tube([(x + g * tw * 0.42, wy), (0.5 * (x + g * tw * 0.42 + f) + d * s * 0.012, base - s * 0.235), (f, base - s * 0.03)], [s * 0.100, s * 0.076, s * 0.056]) for g, f in zip((-1, 1), fx)])
        cv.shape(lm, legc, bevel=bv, gloss=0.15, shadow=sh * 0.6, outline=ol, ow=0.006)
        fm = union(*[KP.shoe_m(f, base - s * 0.024, s * 0.070, d) for f in fx])
        cv.shape(fm, shoe, bevel=bv * 0.6, gloss=0.3, shadow=0, outline=ol, ow=0.005)
    # body
    tor = KP.trunk_m((x, sy + s * 0.005), (x, wy + s * 0.02), 2.0 * tw, 1.70 * tw)
    rb = None
    if robe is not None:
        corners = [(x - tw * 0.88, wy - s * 0.03), (x + tw * 0.88, wy - s * 0.03), (x + tw * 1.34, base - s * robe), (x - tw * 1.34, base - s * robe)]
        rb = KP.robe_m(corners)
        if robec is None:
            tor = union(tor, rb)
    cv.shape(tor, cloth, bevel=bv * 1.3, gloss=0.2, shadow=sh, outline=ol, ow=0.007)
    if rb is not None and robec is not None:
        cv.shape(rb, robec, bevel=bv * 1.3, gloss=0.18, shadow=sh * 0.4, outline=ol, ow=0.007)
    if rb is not None:
        KP.drape(cv, rb, corners)
    if sash:
        cv.over(sash, line([(x - d * tw * 0.8, sy + s * 0.01), (x + d * tw * 0.75, wy + s * 0.02)], s * 0.05) * tor * 0.95)
    out['body'] = tor if rb is None else union(tor, rb)
    # neck
    cv.shape(KP.tube([(hx - d * s * 0.006, hy + hr * 0.6), (hx - d * s * 0.008, sy - s * 0.006)], [s * 0.056, s * 0.066]), skin, bevel=bv * 0.5, shadow=0, outline=ol, ow=0.005)
    if collar:
        cm = union(ell(x + d * s * 0.01, sy + s * 0.012, tw * 0.95, s * 0.042), poly([(x - tw * 0.6, sy), (x + tw * 0.6, sy), (x, sy + s * 0.09)]))
        cv.shape(cm, collar, bevel=bv * 0.6, gloss=0.3, shadow=0.15, outline=ol, ow=0.005)
    # front arm
    pf = arm_pts(hand, True)
    cv.shape(KP.limb_m(pf, aw, 1.20, 1.0, 0.80), slv, bevel=bv, gloss=0.2, shadow=sh * 0.5, outline=ol, ow=0.006)
    cv.shape(KP.palm_m(pf, aw * 1.08, d), skin, bevel=bv * 0.6, shadow=0, outline=ol, ow=0.005)
    out['hand'] = pf[-1]
    # head and hat
    hat_head(cv, hx, hy, hr, skin, d, hat, hatc, hairc, ol)
    if lit is not None:
        rim(cv, union(out['body'], ell(hx, hy, hr)), lit[0], lit[1], lit[2], lit[3], mw(0.008, 0.005))
    return out


def U_(hx, hy, hr, d):
    return lambda pts: [(hx + u * d * hr, hy + v * hr) for (u, v) in pts]


def hat_head(cv, hx, hy, hr, skin, d, hat, hatc, hairc='#2a1a10', ol=0.5):
    T = U_(hx, hy, hr, d)
    bv = hr * 0.3
    if hat == 'wig' and not d:            # judge's full-bottomed wig
        back = union(ell(hx - d * hr * 0.15, hy + hr * 0.15, hr * 1.32, hr * 1.25), ell(hx - d * hr * 0.25, hy + hr * 1.2, hr * 1.2, hr * 0.95))
        cv.shape(back, '#f0ece2', bevel=bv, gloss=0.3, shadow=0.15, outline=ol, ow=0.005)
    if hat == 'long':                     # long 17th-century hair falling to the shoulders
        back = union(ell(hx - d * hr * 0.25, hy + hr * 0.2, hr * 1.12, hr * 1.1), ell(hx - d * hr * 0.3, hy + hr * 1.0, hr * 0.85, hr * 0.8))
        cv.shape(back, hairc, bevel=bv, gloss=0.25, shadow=0, outline=ol, ow=0.005)
    if hat == 'coif' and not d:           # hooded head-cloth behind the head
        cv.shape(ell(hx - d * hr * 0.2, hy + hr * 0.2, hr * 1.3, hr * 1.35), hatc, bevel=bv, gloss=0.15, shadow=0, outline=ol, ow=0.005)
    base_hat = hat if hat in ('hood', 'cloth', 'hair', 'bun', 'pony', 'cap', 'bowler', 'helmet', 'tricorn', 'mortar',
                              'nurse', 'tall', 'headset') else None
    if hat in ('long', 'curls', 'broad'):
        base_hat, hatc2 = 'hair', hairc
    else:
        hatc2 = hairc if hat == 'hair' or hat == 'bun' else hatc
    head(cv, hx, hy, hr, skin, d, base_hat, hatc2)
    if hat in ('kepi', 'skull', 'hittite'):
        KP.under(cv, hx, hy, hr, d, skin, 'cap', hairc)
    if hat in ('wig', 'coif') and d:
        KP.wear(cv, 'fullwig' if hat == 'wig' else 'coif', hx, hy, hr, d, '#f2eee4' if hat == 'wig' else hatc)
    elif hat == 'wig':
        top = union(ell(hx - d * hr * 0.08, hy - hr * 0.5, hr * 1.12, hr * 0.68) * band(-1, hy - hr * 0.2),
                    ell(hx - d * hr * 0.75, hy + hr * 0.05, hr * 0.42, hr * 0.75))
        cv.shape(top, '#f6f2ea', bevel=bv, gloss=0.3, shadow=0, outline=ol, ow=0.005)
        cv.mul(lines([[(hx - d * hr * 0.9, hy + hr * (0.0 + 0.5 * k)), (hx - d * hr * 0.4, hy + hr * (0.05 + 0.5 * k))] for k in range(4)], hr * 0.12) *
               union(top, ell(hx - d * hr * 0.25, hy + hr * 1.2, hr * 1.2, hr * 0.95)), 0.25)
    elif hat == 'khepresh':               # Egyptian blue war crown with gold discs and the uraeus
        m = spline_poly(T([(0.9, -0.2), (0.75, -0.95), (0.35, -1.75), (-0.35, -2.15), (-1.05, -1.9), (-1.35, -1.15),
                           (-1.3, -0.3), (-1.0, 0.45), (-0.62, 0.3), (-0.55, -0.3)]))
        cv.shape(m, '#2b4cc4', bevel=hr * 0.45, gloss=0.5, shadow=0.15, outline=ol, ow=0.005)
        dots = []
        for (u, v) in ((0.2, -1.4), (-0.3, -1.65), (-0.8, -1.45), (0.35, -0.85), (-0.2, -1.05), (-0.75, -0.9), (-0.9, -0.3), (0.1, -0.45)):
            px, py = T([(u, v)])[0]
            dots.append((px, py, hr * 0.12, hr * 0.12))
        cv.over('#f4d050', ells(dots, 0.5) * m * 0.9)
        cv.shape(line(T([(0.9, -0.15), (0.6, -0.15)]), hr * 0.18), '#e8b830', bevel=hr * 0.06, shadow=0, outline=ol, ow=0.004)
        ux, uy = T([(0.95, -0.35)])[0]
        cv.shape(union(ell(ux, uy, hr * 0.16, hr * 0.24), line(T([(0.95, -0.35), (1.08, -0.62)]), hr * 0.14)), '#f2c43a',
                 bevel=hr * 0.08, gloss=0.6, shadow=0, outline=ol, ow=0.004)
    elif hat == 'hittite':                # tall pointed cap
        m = poly(T([(0.95, -0.2), (0.6, -1.0), (0.2, -2.2), (-0.15, -3.0), (-0.45, -2.6), (-0.9, -1.3), (-1.05, -0.2)]))
        cv.shape(m, hatc, bevel=hr * 0.4, gloss=0.4, shadow=0.15, outline=ol, ow=0.005)
        cv.over(lighten(hatc, 0.35), poly(T([(0.95, -0.2), (0.85, -0.5), (-1.0, -0.55), (-1.05, -0.2)])) * 0.9)
        cv.over('#f2c43a', line(T([(0.9, -0.35), (-1.0, -0.38)]), hr * 0.14) * 0.95)
    elif hat == 'kepi':                   # 19th-century military cap
        m = poly(T([(0.85, -0.3), (0.72, -1.2), (-0.8, -1.32), (-0.92, -0.3)]))
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.3, shadow=0, outline=ol, ow=0.004)
        cv.shape(ellp_(T([(1.05, -0.32)])[0], hr * 0.42, hr * 0.12), '#141414', bevel=hr * 0.06, shadow=0, outline=ol, ow=0.004)
        cv.over('#e0b040', line(T([(0.85, -0.45), (-0.9, -0.45)]), hr * 0.13) * m)
    elif hat == 'broad':                  # wide-brimmed black hat of the 1640s
        cr_ = poly(T([(0.7, -0.5), (0.6, -1.35), (-0.7, -1.45), (-0.8, -0.5)]))
        bx, by = T([(0.0, -0.52)])[0]
        cv.shape(union(cr_, ell(bx, by, hr * 1.75, hr * 0.32)), hatc, bevel=hr * 0.25, gloss=0.3, shadow=0.1, outline=ol, ow=0.004)
    elif hat == 'skull':
        cv.shape(ell(hx - d * hr * 0.05, hy - hr * 0.45, hr * 1.02, hr * 0.62) * band(-1, hy - hr * 0.25), hatc, bevel=hr * 0.2, gloss=0.3,
                 shadow=0, outline=ol, ow=0.004)
    elif hat == 'curls':
        cv.shape(ell(hx - d * hr * 0.15, hy - hr * 0.5, hr * 1.05, hr * 0.62) * band(-1, hy - hr * 0.1), hairc, bevel=hr * 0.2, gloss=0.3,
                 shadow=0, outline=ol, ow=0.004)


def ellp_(c, rx, ry):
    return ell(c[0], c[1], rx, ry)


def cr_pts(pts, n=6):
    """Closed Catmull-Rom spline through the points."""
    P = list(pts)
    P = [P[-1]] + P + [P[0], P[1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


def spline_poly(pts, n=6, soft=0.6):
    return poly(cr_pts(pts, n), soft)


def tiny(cv, x, base, s, col, skin='#c8906a', d=1, arm=0, arm2=0, robe=False, hat=None, hatc=None, a=1.0, ol=0.45):
    """Small figure (crowds, distant people): one mask in col, a head with hair or a hat."""
    m, hand = fig(x, base, s, d, arm, arm2)
    if robe:
        m = union(m, poly([(x - s * 0.12, base - s * 0.6), (x + s * 0.12, base - s * 0.6), (x + s * 0.17, base), (x - s * 0.17, base)]))
    cv.shape(m * a, col, bevel=max(0.003, s * 0.03), gloss=0.15, shadow=0.2 * a, outline=ol * a, ow=0.005)
    hx, hy, hr = x, base - s * 0.9, s * 0.080
    cv.shape(KP.peg_m(hx, hy, hr, d) * a, skin, bevel=0.35 * hr, gloss=0.1, shadow=0, outline=0.6 * ol * a, ow=0.003)
    if a > 0.9:
        KP.peg_face(cv, hx, hy, hr, d, skin)
    if hat == 'wig':
        cv.shape(KP.wear_m('wig', hx, hy, hr, d) * a, '#f0ece2', bevel=0.3 * hr, gloss=0.2, shadow=0, outline=0.4 * a, ow=0.003)
        return m, hand
    cv.shape(KP.peg_hair(hx, hy, hr, d) * a, KP.hair_tone(x, skin), bevel=0.3 * hr, gloss=0.25, shadow=0, outline=0.4 * a, ow=0.003)
    if hat:
        hc = hatc or col
        if hat == 'broad':
            cv.shape(union(ell(x, base - s * 0.955, s * 0.14, s * 0.026), rrect(x - s * 0.062, base - s * 1.05, x + s * 0.062, base - s * 0.95, s * 0.02)) * a, hc, bevel=0.2 * hr, gloss=0.2, shadow=0, outline=0.4 * a, ow=0.003)
        else:
            cv.shape(ell(x, base - s * 0.955, s * 0.080, s * 0.045) * a, hc, bevel=0.2 * hr, gloss=0.2, shadow=0, outline=0.4 * a, ow=0.003)
    return m, hand


def seated_upper(cv, x, ytop, s, d, cloth, skin, hat=None, hatc='#222', collar=None, hand=None, hand2=None, sh=0.3, hairc='#2a1a10'):
    """Upper body of a person seated behind a bench or table: s = height a standing figure would have."""
    return man(cv, x, ytop + s * 0.885 + s * 0.0, s, d, cloth, skin, hat, hatc, hand, hand2, robe=0.3, collar=collar, sh=sh,
               hairc=hairc)


# ============================================================== TECHNOLOGIES (fin azure)
@reg
def hz_tech_treaties():
    cv = Canvas(7301)
    K.parchment(cv, '#203c7c')
    cv.add('#7a9ae8', rmask(0.5, 0.45, 0.62) ** 2 * 0.35)
    tab = rrect(0.21, 0.08, 0.79, 0.92, 0.075)
    cv.shape(tab, agrad('#fbfcfe', '#7c8898', 62), bevel=0.04, gloss=0.65, shadow=0.6, outline=0.75, grad=0)
    face = rrect(0.25, 0.12, 0.75, 0.88, 0.05)
    cv.shape(face, agrad('#eef1f6', '#9aa6b6', 62), bevel=0.012, depth=-0.8, gloss=0.2, shadow=0, outline=0.25, grad=0)
    keep = sub(face, ell(0.5, 0.5, 0.185))
    wm = wedges(cv, keep, 0.275, 0.73, 0.165, 0.855, 0.062, 0.024, '#3c4656', 0.9)
    engrave(cv, wm, 0.55)
    # the round seal in the centre
    cv.mul(blur(shift(ell(0.5, 0.5, 0.16), 0.01, 0.014), 0.012), 0.45)
    cv.shape(ell(0.5, 0.5, 0.16), rgrad(0.45, 0.44, 0.22, '#fff0a8', '#c08a22'), bevel=0.035, gloss=0.7, shadow=0, outline=0.7, grad=0)
    cv.shape(ring(0.5, 0.5, 0.125, 0.125, 0.012), '#a8761c', bevel=0.006, depth=-1, shadow=0, outline=0)
    beads = ells([(0.5 + 0.142 * math.cos(2 * math.pi * i / 22), 0.5 + 0.142 * math.sin(2 * math.pi * i / 22), 0.008, 0.008) for i in range(22)])
    cv.shape(beads, '#f8e080', bevel=0.004, shadow=0, outline=0.35, ow=0.004)
    # winged sun disc
    wing = union(poly([(0.5, 0.47), (0.385, 0.43), (0.395, 0.475), (0.41, 0.50), (0.5, 0.515)]),
                 poly([(0.5, 0.47), (0.615, 0.43), (0.605, 0.475), (0.59, 0.50), (0.5, 0.515)]))
    cv.shape(wing, '#e8b432', bevel=0.008, gloss=0.6, shadow=0.25, outline=0.5, ow=0.006)
    cv.mul(lines([[(0.40 + 0.02 * k, 0.445 + 0.006 * k), (0.47, 0.49)] for k in range(3)] +
                 [[(0.60 - 0.02 * k, 0.445 + 0.006 * k), (0.53, 0.49)] for k in range(3)], 0.004) * wing, 0.4)
    cv.shape(ell(0.5, 0.475, 0.032), '#ffe9a0', bevel=0.012, gloss=0.8, shadow=0.2, outline=0.55, ow=0.006)
    cv.shape(poly([(0.48, 0.52), (0.52, 0.52), (0.53, 0.585), (0.47, 0.585)]), '#d8a028', bevel=0.006, shadow=0.15, outline=0.5, ow=0.005)
    glint(cv, 0.33, 0.17, 0.05, '#ffffff', 0.8)
    return fin(cv, 'azure')


@reg
def hz_tech_citizenship():
    cv = Canvas(7302)
    K.parchment(cv, '#8a2c20')
    cv.add('#ff9a6a', rmask(0.5, 0.5, 0.6) ** 2 * 0.25)
    sx, top, bot = 0.5, 0.25, 0.86
    left = ((0.11, 0.13), (sx, top), (sx, bot), (0.12, 0.76))
    right = ((sx, top), (0.89, 0.13), (0.88, 0.76), (sx, bot))
    n = noise(cv.rng, 9, 3)
    bronze = np.clip(C('#c07c3a') * (0.85 + 0.3 * n[..., None]), 0, 1)
    pat = np.clip((noise(cv.rng, 7, 3) - 0.5) * 3.0, 0, 1)
    bronze = bronze * (1 - 0.65 * pat[..., None]) + C('#4f8a6a') * (0.65 * pat[..., None])
    for q, dk in ((left, 0.0), (right, 0.12)):
        edge = poly([(p[0], p[1] + 0.035) for p in q])
        cv.shape(edge, '#5a3416', bevel=0.006, shadow=0.55, outline=0.6)
        m = poly(list(q))
        cv.shape(m, np.clip(bronze * (1 - dk), 0, 1), bevel=0.022, gloss=0.45, shadow=0, outline=0.7, grad=0.1)
        qq = (q[0], q[1], q[2], q[3])
        wm = writing_quad(cv, qq, 8, '#3a2210', 0.008, 0.85, u0=0.12, u1=0.88, v0=0.13, v1=0.86, seg=(0.10, 0.3), gap=0.05, wig=0.006)
        engrave(cv, wm, 0.35)
    # the wire rings that hold the two plates together
    for y in (0.40, 0.66):
        cv.shape(ring(sx, y, 0.042, 0.055, 0.016), '#e8b060', bevel=0.007, gloss=0.8, shadow=0.35, outline=0.65, ow=0.006)
        cv.shape(ell(sx - 0.015, y, 0.012), '#2a1608', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    glint(cv, 0.25, 0.22, 0.045, '#fff4d8', 0.7)
    return fin(cv, 'azure')


@reg
def hz_tech_common_law():
    cv = Canvas(7303)
    K.parchment(cv, '#4c6a4a')
    cv.add('#c8e0b0', rmask(0.48, 0.42, 0.6) ** 2 * 0.25)
    A = 9
    # the roll
    body = rr(0.47, 0.32, 0.66, 0.19, A, 0.03)
    shade = vgrad('#fff6dc', '#b49660', 0.20, 0.44)
    cv.shape(body, shade, bevel=0.045, gloss=0.3, shadow=0.55, outline=0.7, grad=0)
    cx, cy = 0.47 + 0.33 * math.cos(math.radians(A)), 0.32 - 0.33 * math.sin(math.radians(A))
    endm = rot(ell(cx, cy, 0.045, 0.095), A, cx, cy)
    cv.shape(endm, '#f0dfb2', bevel=0.012, shadow=0, outline=0.55)
    sp = Z()
    for k, r in enumerate((0.07, 0.048, 0.026)):
        sp = union(sp, rot(ring(cx - 0.004, cy, r * 0.45, r, 0.007), A, cx, cy))
    cv.over('#7a5a2a', sp * endm * 0.75)
    # tying cord
    cord = rr(0.44, 0.335, 0.035, 0.205, A, 0.01)
    cv.shape(cord, '#5a3418', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.55)
    cv.shape(ell(0.445, 0.43, 0.03, 0.022), '#6a3e1c', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.55)
    # parchment tag down to the seal
    tag = poly([(0.425, 0.43), (0.47, 0.43), (0.535, 0.66), (0.48, 0.67)])
    cv.shape(tag, '#e8d8ac', bevel=0.008, gloss=0.15, shadow=0.35, outline=0.55)
    # the great red wax seal, irregular rim
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        r = 0.165 * (1 + 0.05 * math.sin(a * 5 + 1.0) + 0.03 * cv.rng.random())
        pts.append((0.52 + r * math.cos(a), 0.745 + r * math.sin(a)))
    seal = poly(pts)
    cv.shape(seal, rgrad(0.47, 0.70, 0.22, '#e8463a', '#7a0c0e'), bevel=0.04, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    cv.shape(ring(0.52, 0.745, 0.11, 0.11, 0.014), '#8a1414', bevel=0.008, depth=-1, shadow=0, outline=0)
    # impressed shield in the centre
    sh_ = poly([(0.47, 0.69), (0.57, 0.69), (0.57, 0.75), (0.52, 0.81), (0.47, 0.75)])
    cv.shape(sh_, '#c82a26', bevel=0.012, depth=-1.0, gloss=0.4, shadow=0, outline=0.45, ow=0.006)
    cv.shape(union(rect(0.513, 0.70, 0.527, 0.79), rect(0.48, 0.725, 0.56, 0.739)), '#a01818', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    cv.add('#ffd0c0', ell(0.46, 0.68, 0.035, 0.02, soft=2) * 0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_law_of_nations():
    cv = Canvas(7304)
    K.parchment(cv, '#4a2e1a')
    cv.add('#c89060', rmask(0.5, 0.42, 0.55) ** 2 * 0.3)
    gx, gy, gr = 0.5, 0.42, 0.265
    # turned wooden stand
    cv.shape(ell(0.5, 0.87, 0.2, 0.05), '#5a3418', bevel=0.02, gloss=0.4, shadow=0.5, outline=0.6)
    cv.shape(rect(0.30, 0.83, 0.70, 0.87), '#6a4020', bevel=0.012, gloss=0.4, shadow=0, outline=0.55)
    cv.shape(ell(0.5, 0.83, 0.2, 0.045), '#8a5a2c', bevel=0.018, gloss=0.4, shadow=0, outline=0.55)
    stem = poly([(0.47, 0.66), (0.53, 0.66), (0.545, 0.74), (0.53, 0.80), (0.56, 0.83), (0.44, 0.83), (0.47, 0.80), (0.455, 0.74)])
    cv.shape(stem, hgrad('#a06a34', '#5a3418', 0.44, 0.56), bevel=0.015, gloss=0.5, shadow=0.3, outline=0.6, grad=0)
    # the globe
    disc = ell(gx, gy, gr)
    n = noise(cv.rng, 4.5, 4)
    landm = np.clip((n - 0.53) * 9, 0, 1)
    col = colwhere(np.zeros_like(n, bool), '#000000', '#a8d2e8') * (1 - landm[..., None]) + C('#d8a848') * landm[..., None]
    dx, dy = (XN - gx) / gr, (YN - gy) / gr
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    shade = 0.35 + 0.85 * np.clip(-0.5 * dx - 0.55 * dy + 0.65 * dz, 0, 1.2)
    cv.mul(blur(shift(disc, 0.015, 0.02), 0.02), 0.5)
    cv.over(np.clip(col * shade[..., None], 0, 1), disc)
    grat = Z()
    for k in (-0.6, -0.3, 0.0, 0.3, 0.6):
        grat = union(grat, line([(gx - gr * math.sqrt(1 - k * k), gy + gr * k), (gx + gr * math.sqrt(1 - k * k), gy + gr * k)], 0.004))
    for k in (0.35, 0.75):
        grat = union(grat, ring(gx, gy, gr * k, gr, 0.004))
    grat = union(grat, line([(gx, gy - gr), (gx, gy + gr)], 0.004))
    cv.over('#5a4a30', grat * disc * 0.5)
    cv.over('#000000', np.clip(disc - ell(gx, gy, gr - 0.012), 0, 1) * 0.5)
    cv.add('#ffffff', ell(gx - 0.09, gy - 0.1, 0.06, 0.04, soft=4) * disc * 0.45)
    # brass meridian ring
    mer = rot(sub(ell(gx, gy, gr + 0.035), ell(gx, gy, gr + 0.012)), -20, gx, gy)
    mer = mer * (1 - rot(rect(gx - 0.5, gy - 0.02, gx - gr * 0.6, gy + 0.02), -20, gx, gy))
    cv.shape(mer, '#e0b040', bevel=0.008, gloss=0.7, shadow=0.35, outline=0.6, ow=0.006)
    # the quill lying across
    p0, p1 = (0.17, 0.88), (0.88, 0.10)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    nx, ny = -uy, ux

    def Q(t, w):
        return (p0[0] + ux * L * t + nx * w, p0[1] + uy * L * t + ny * w)
    vane = poly([Q(0.22, 0.0), Q(0.32, 0.05), Q(0.55, 0.075), Q(0.85, 0.06), Q(1.0, 0.0), Q(0.85, -0.035), Q(0.55, -0.05), Q(0.32, -0.035)])
    cv.shape(vane, vgrad('#ffffff', '#c8ccd4', 0.1, 0.8), bevel=0.02, gloss=0.4, shadow=0.55, outline=0.65, grad=0)
    barbs = lines([[Q(t, 0.0), Q(t + 0.07, 0.07 * (1 - abs(t - 0.6)))] for t in np.linspace(0.3, 0.9, 10)] +
                  [[Q(t, 0.0), Q(t + 0.06, -0.045 * (1 - abs(t - 0.6)))] for t in np.linspace(0.3, 0.9, 10)], 0.004)
    cv.mul(barbs * vane, 0.22)
    cv.shape(line([Q(0.04, 0), Q(0.98, 0)], 0.011), '#f6f0e0', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5, ow=0.005)
    cv.shape(poly([Q(0.0, 0.0), Q(0.06, 0.012), Q(0.08, -0.01)]), '#2a2018', bevel=0.003, shadow=0.2, outline=0.4)
    return fin(cv, 'azure')


@reg
def hz_tech_humanitarian_law():
    cv = Canvas(7305)
    K.interior(cv, '#25303e', '#7c8c9e', 0.55, 0.40)
    n = noise(cv.rng, 3.5, 4)
    cv.over('#a8b4c2', np.clip((n - 0.5) * 2.2, 0, 1) * 0.45)
    cv.over('#48505c', np.clip((noise(cv.rng, 4, 3) - 0.55) * 2.5, 0, 1) * np.clip((YN - 0.55) * 2, 0, 1) * 0.5)
    # the staff
    cv.shape(rect(0.255, 0.12, 0.295, 0.95), hgrad('#b08050', '#6a4626', 0.255, 0.295), bevel=0.012, gloss=0.4, shadow=0.5, outline=0.65, grad=0)
    cv.shape(ell(0.275, 0.11, 0.032), '#c89a5a', bevel=0.014, gloss=0.6, shadow=0.3, outline=0.6)
    # the rippling white cloth
    xs = np.linspace(0.295, 0.86, 30)
    topc = [(x, 0.15 + 0.025 * math.sin((x - 0.295) * 15) + 0.05 * (x - 0.295)) for x in xs]
    botc = [(x, 0.55 + 0.03 * math.sin((x - 0.295) * 15 + 0.6) + 0.07 * (x - 0.295)) for x in xs[::-1]]
    rightc = [(0.86 + 0.012 * math.sin(t * 9), topc[-1][1] + (botc[0][1] - topc[-1][1]) * t) for t in np.linspace(0, 1, 8)]
    flag = poly(topc + rightc + botc)
    rip = 0.80 + 0.22 * np.sin((XN - 0.295) * 15 + 1.1) + 0.06 * (YN - 0.35)
    col = np.clip(C('#f6f6f2') * rip[..., None], 0, 1)
    cv.shape(flag, col, bevel=0.03, gloss=0.35, shadow=0.55, outline=0.65, grad=0.12)
    cv.add('#ffffff', flag * np.clip(np.sin((XN - 0.295) * 15 + 2.2) - 0.6, 0, 1) * 0.6)
    # lashings
    for y in (0.17, 0.53):
        cv.shape(rect(0.25, y - 0.012, 0.30, y + 0.012), '#8a6a4a', bevel=0.004, shadow=0, outline=0.5, ow=0.005)
    return fin(cv, 'azure')


@reg
def hz_tech_human_rights():
    cv = Canvas(7306)
    cv.fill(vgrad('#2f7ed2', '#bfe4fa', 0.0, 1.0))
    cv.add('#ffffff', rmask(0.5, 0.46, 0.62) ** 1.6 * 0.85)
    K.rays(cv, 0.5, 0.46, col='#ffffff', n=12, strength=0.22, length=0.75)
    cx, cy, r = 0.5, 0.50, 0.24
    # broken shackle: open ring sprung at the top right
    ringm = arc(cx, cy, r, r, -25, 268, 0.085)
    iron = rgrad(0.40, 0.38, 0.5, '#7a8494', '#22262e')
    cv.shape(ringm, iron, bevel=0.035, gloss=0.6, shadow=0.55, outline=0.75, grad=0)
    # eye at the upper end, bent tab at the right end
    ex, ey = cx + r * math.cos(math.radians(268)), cy + r * math.sin(math.radians(268))
    eye = sub(ell(ex - 0.02, ey - 0.005, 0.06), ell(ex - 0.02, ey - 0.005, 0.024))
    cv.shape(eye, iron, bevel=0.02, gloss=0.6, shadow=0.4, outline=0.75, grad=0)
    tx, ty = cx + r * math.cos(math.radians(-25)), cy + r * math.sin(math.radians(-25))
    tab = rr(tx + 0.06, ty - 0.07, 0.07, 0.13, -35, 0.02)
    cv.shape(sub(tab, ell(tx + 0.07, ty - 0.09, 0.02)), iron, bevel=0.02, gloss=0.6, shadow=0.4, outline=0.75, grad=0)
    # hinge knuckle at the lower left
    hxp, hyp = cx + r * math.cos(math.radians(140)), cy + r * math.sin(math.radians(140))
    cv.shape(rr(hxp, hyp, 0.075, 0.12, -50, 0.03), '#4a5260', bevel=0.025, gloss=0.6, shadow=0.3, outline=0.75)
    cv.shape(ell(hxp, hyp, 0.02), '#9aa4b2', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
    # snapped link dangling from the hinge
    lk = rot(sub(ell(hxp - 0.07, hyp + 0.14, 0.05, 0.085), ell(hxp - 0.07, hyp + 0.14, 0.022, 0.055)), -20, hxp - 0.07, hyp + 0.14)
    lk = sub(lk, rr(hxp - 0.11, hyp + 0.20, 0.04, 0.05, -20))
    cv.shape(lk, iron, bevel=0.018, gloss=0.6, shadow=0.45, outline=0.75, grad=0)
    # sparks of the break
    for (sx_, sy_, rr_) in ((0.69, 0.18, 0.04), (0.78, 0.27, 0.028), (0.60, 0.14, 0.022)):
        glint(cv, sx_, sy_, rr_, '#ffffff', 0.95)
    return fin(cv, 'azure')


@reg
def hz_tech_digital_rights():
    cv = Canvas(7307)
    K.interior(cv, '#010307', '#0a1c2a', 0.5, 0.55)
    CY = '#3fe6ff'
    # shackle
    sh_ = union(arc(0.5, 0.40, 0.165, 0.20, 180, 360, 0.05), rect(0.31, 0.395, 0.36, 0.49), rect(0.64, 0.395, 0.69, 0.49))
    cv.glow(sh_, CY, 0.05, 0.9)
    cv.shape(sh_, vgrad('#ffffff', '#8af4ff', 0.18, 0.5), bevel=0.02, gloss=0.6, shadow=0, outline=0.4, grad=0)
    # body: dark with a glowing outline and circuit traces
    bodym = rrect(0.19, 0.47, 0.81, 0.89, 0.06)
    cv.shape(bodym, '#04121c', bevel=0.02, gloss=0.2, shadow=0.5, outline=0.6)
    edge = sub(bodym, rrect(0.21, 0.49, 0.79, 0.87, 0.045))
    cv.glow(edge, CY, 0.03, 0.9)
    cv.over('#c8fbff', edge)
    inner = rrect(0.23, 0.51, 0.77, 0.85, 0.04)
    keyhole = union(ell(0.5, 0.63, 0.045), poly([(0.475, 0.645), (0.525, 0.645), (0.545, 0.77), (0.455, 0.77)]))
    region = sub(inner, blur(ell(0.5, 0.68, 0.10, 0.13), 0.004))
    circuit(cv, region, cv.rng, 22, 0.22, 0.78, 0.52, 0.84, CY, w=0.008, dot=0.014, step=0.045, glow=0.55)
    cv.glow(keyhole, CY, 0.04, 1.0)
    cv.over('#e8feff', keyhole)
    cv.over('#7ff0ff', sub(keyhole, shift(keyhole, -0.006, -0.008)) * 0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_space_law():
    cv = Canvas(7308)
    K.space(cv, '#04050c', nstars=45)
    K.planet(cv, 0.60, 0.42, 0.34, 'moon', light=(-0.3, -0.4))
    mx, my = 0.43, 0.47
    A = 28
    a = math.radians(A)
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = math.sin(a), math.cos(a)
    # handle running down-right, perpendicular to the head
    h0 = (mx + nx * 0.06, my + ny * 0.06)
    h1 = (mx + nx * 0.52, my + ny * 0.52)
    hm = line([h0, h1], 0.055)
    cv.shape(hm, '#6a3c1c', bevel=0.02, gloss=0.5, shadow=0.4, outline=0.75)
    cv.shape(ell(h1[0], h1[1], 0.04), '#5a3018', bevel=0.015, gloss=0.5, shadow=0, outline=0.75)
    # head: a turned cylinder
    headm = rr(mx, my, 0.46, 0.17, A, 0.03)
    wood = agrad('#a86a34', '#3e200e', 70)
    cv.shape(headm, wood, bevel=0.05, gloss=0.55, shadow=0.55, outline=0.8, grad=0)
    for t in (-0.15, 0.15):
        bm = rr(mx + ux * t, my + uy * t, 0.022, 0.175, A)
        cv.shape(bm * headm, '#2e1608', bevel=0.006, depth=-1, shadow=0, outline=0)
    for t in (-0.23, 0.23):
        cv.shape(rr(mx + ux * t, my + uy * t, 0.035, 0.19, A, 0.012), '#8a5228', bevel=0.012, gloss=0.6, shadow=0.15, outline=0.7)
    rim(cv, headm, '#e8e8e0', 0.5, -0.8, 0.7, 0.008)
    rim(cv, hm, '#e8e8e0', 0.5, -0.8, 0.5, 0.006)
    return fin(cv, 'azure')


@reg
def hz_tech_synthetic_personhood():
    cv = Canvas(7309)
    K.interior(cv, '#0c0418', '#3e1a6a', 0.48, 0.42)
    pts = [(0.32, 0.92), (0.31, 0.74), (0.22, 0.62), (0.18, 0.44), (0.22, 0.28), (0.34, 0.16), (0.50, 0.12), (0.64, 0.16),
           (0.73, 0.27), (0.75, 0.38), (0.81, 0.47), (0.76, 0.50), (0.78, 0.555), (0.745, 0.58), (0.765, 0.625), (0.72, 0.665),
           (0.65, 0.68), (0.63, 0.76), (0.64, 0.92)]
    headm = poly(cr_pts(pts, 5))
    cv.over('#5a3a9a', headm * 0.35)
    region = sub(headm, blur(ell(0.47, 0.37, 0.19, 0.17), 0.004))
    circuit(cv, region, cv.rng, 16, 0.22, 0.72, 0.48, 0.9, '#8fd8ff', w=0.007, dot=0.012, step=0.045, glow=0.4, alpha=0.8)
    edge = np.clip(headm - np.clip(ndi.grey_erosion(headm, size=(int(U * 0.022), int(U * 0.022))), 0, 1), 0, 1)
    cv.glow(edge, '#7fd0ff', 0.03, 0.9)
    cv.over('#e0f6ff', edge)
    # eye glint
    cv.glow(ell(0.67, 0.40, 0.015), '#bff0ff', 0.02, 1.0)
    cv.over('#ffffff', ell(0.67, 0.40, 0.012))
    # the golden scales where the mind would be
    cv.add('#ffcf5a', rmask(0.46, 0.37, 0.26) ** 2 * 0.6)
    X.scales(cv, 0.46, 0.38, 0.34, '#f2c43a')
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
@reg
def hz_treaty_archive():
    cv = Canvas(7311)
    cv.fill(vgrad('#8a5a36', '#5a3820', 0.0, 1.0))
    wallm = rect(XMIN - 0.1, -0.1, XMAX + 0.1, 0.80)
    bricks(cv, wallm, XMIN - 0.1, XMAX + 0.1, 0.02, 0.80, 0.16, 0.06, '#4a2a16', 0.6, 0.004)
    tex(cv, wallm, 14, 0.25)
    # corner: the side wall in shadow
    cv.mul(poly([(-0.3, -0.1), (0.13, 0.06), (0.13, 0.80), (-0.3, 0.98)]), 0.45)
    # lamp light
    cv.add('#ffb050', rmask(0.80, 0.70, 0.75) ** 1.6 * 0.6)
    # shelves with tablets
    for (sy, seed) in ((0.40, 1), (0.64, 2)):
        # cushion-shaped tablets standing face-out, leaning and overlapping like a fanned row
        x = 0.16
        tabs = []
        while x < 0.90:
            w = 0.095 + 0.02 * cv.rng.random()
            h = 0.115 + 0.03 * cv.rng.random()
            ang = -6 + (cv.rng.random() - 0.5) * 8
            col = ['#c89058', '#b07a48', '#d8a870', '#a86c40', '#c49a68'][int(cv.rng.integers(0, 5))]
            tabs.append((x + w / 2, sy - h / 2 - 0.004, w, h, ang, col))
            x += w * 0.62
        for (tx, ty, w, h, ang, col) in tabs:
            m = rr(tx, ty, w, h, ang, 0.03)
            cv.shape(m, rgrad(tx - w * 0.2, ty - h * 0.25, w * 0.9, lighten(col, 0.2), darken(col, 0.25)), bevel=0.022, gloss=0.25,
                     shadow=0.45, outline=0.6, ow=0.006, grad=0)
            inner = rr(tx, ty, w * 0.78, h * 0.74, ang, 0.01)
            wm = wedges(cv, inner, tx - w * 0.4, tx + w * 0.4, ty - h * 0.33, ty + h * 0.36, 0.022, 0.011, darken(col, 0.55), 0.75)
            engrave(cv, wm, 0.25)
        cv.shape(rect(0.10, sy, 0.97, sy + 0.035), '#7a4a22', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
    for px in (0.12, 0.95):
        cv.shape(rect(px - 0.018, 0.12, px + 0.018, 0.80), '#6a3e1c', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.6)
    # bench with clay envelope, stylus and lamp
    cv.shape(rect(XMIN - 0.1, 0.80, XMAX + 0.1, 1.05), vgrad('#7a4a24', '#3a2210', 0.80, 1.0), bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6, grad=0)
    cv.shape(rect(XMIN - 0.1, 0.795, XMAX + 0.1, 0.83), '#9a6232', bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    env = rrect(0.20, 0.71, 0.46, 0.815, 0.035)
    cv.shape(env, '#c48a50', bevel=0.025, gloss=0.3, shadow=0.5, outline=0.65)
    cv.over('#7a4a26', ells([(0.27, 0.755, 0.025, 0.016), (0.35, 0.765, 0.025, 0.016)]) * env * 0.6)
    wedges(cv, sub(env, ells([(0.27, 0.755, 0.03, 0.02), (0.35, 0.765, 0.03, 0.02)])), 0.22, 0.44, 0.74, 0.80, 0.025, 0.014, '#6a3a18', 0.6)
    cv.shape(line([(0.50, 0.805), (0.68, 0.755)], 0.016), '#d8c890', bevel=0.005, gloss=0.4, shadow=0.35, outline=0.6, ow=0.006)
    lamp = union(ell(0.80, 0.785, 0.085, 0.03), poly([(0.72, 0.785), (0.88, 0.785), (0.84, 0.81), (0.76, 0.81)]))
    cv.shape(lamp, '#b8743c', bevel=0.015, gloss=0.4, shadow=0.45, outline=0.6)
    K.flame(cv, 0.87, 0.775, 0.10)
    return fin(cv, 'bronze')


@reg
def hz_citizen_registry():
    cv = Canvas(7312)
    cv.fill(vgrad('#b8382c', '#8a2018', 0.0, 0.75))
    tex(cv, band(-0.1, 0.75), 8, 0.18)
    cv.over('#4a1410', band(0.62, 0.80))
    cv.over('#e8d8a8', band(0.615, 0.63))
    cv.over(vgrad('#c8b088', '#7a6448', 0.80, 1.0), band(0.80, 1.05))
    # scroll rack on the wall
    rx0, rx1, ry0, ry1 = 0.12, 0.88, 0.09, 0.36
    cv.shape(rect(rx0, ry0, rx1, ry1), '#5a3418', bevel=0.012, gloss=0.25, shadow=0.5, outline=0.65)
    nc, nr = 5, 2
    cw, ch = (rx1 - rx0) / nc, (ry1 - ry0) / nr
    ends = []
    for r_ in range(nr):
        for c_ in range(nc):
            x0, y0 = rx0 + c_ * cw, ry0 + r_ * ch
            cv.shape(rect(x0 + 0.012, y0 + 0.012, x0 + cw - 0.012, y0 + ch - 0.012), '#2a160a', bevel=0.006, depth=-1, shadow=0, outline=0.3)
            for k in range(3):
                ends.append((x0 + cw * (0.27 + 0.23 * k), y0 + ch * (0.62 - 0.12 * (k % 2)), cw * 0.13, cw * 0.13))
    em = ells(ends)
    cv.shape(em, '#ecdcae', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5, ow=0.005)
    cv.mul(ells([(x, y, r * 0.35, r * 0.35) for (x, y, r, _) in ends]), 0.5)
    # the clerk, seated behind the table, writing
    man(cv, 0.70, 0.98, 0.56, d=-1, cloth='#e4dcc4', skin='#c8906a', hat='curls', hairc='#2a1a10', hand=(0.55, 0.615), hand2=(0.62, 0.64), robe=0.0)
    cv.shape(rect(0.36, 0.615, 0.94, 0.655), '#8a5a2c', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(rect(0.38, 0.655, 0.92, 0.86), '#6a4020', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.6)
    tabm = rot(rect(0.44, 0.585, 0.58, 0.625), 4, 0.51, 0.60)
    cv.shape(tabm, '#9a6a34', bevel=0.006, shadow=0.3, outline=0.55, ow=0.006)
    cv.shape(rot(rect(0.452, 0.592, 0.568, 0.618), 4, 0.51, 0.60), '#3a2c1a', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    cv.shape(line([(0.545, 0.61), (0.585, 0.55)], 0.009), '#d8c8a0', bevel=0.003, shadow=0, outline=0.5, ow=0.005)
    # the citizen in a white toga
    o = man(cv, 0.22, 0.97, 0.70, d=1, cloth='#f4f0e4', skin='#d0a07a', hat='hair', hairc='#3a2414', robe=0.03, hand=(0.34, 0.62),
            sash='#dcd4c0')
    cv.mul(lines([[(0.17, 0.48), (0.25, 0.92)], [(0.21, 0.47), (0.29, 0.90)]], 0.005) * o['body'], 0.2)
    return fin(cv, 'bronze')


@reg
def hz_assize_court():
    cv = Canvas(7313)
    K.sky(cv, 'day', horizon=0.86, clouds=0.35)
    ST = '#e6dcc6'
    # steps
    for i, (y0, w) in enumerate(((0.80, 0.86), (0.765, 0.80), (0.73, 0.74))):
        cv.shape(rect(0.5 - w / 2, y0, 0.5 + w / 2, y0 + 0.04 if i else 0.88), darken(ST, 0.05 * (2 - i)), bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    # wall behind the portico with a door
    cv.shape(rect(0.17, 0.36, 0.83, 0.73), darken(ST, 0.22), bevel=0.01, gloss=0.1, shadow=0.3, outline=0.5)
    cv.shape(union(rect(0.44, 0.50, 0.56, 0.73), ell(0.5, 0.50, 0.06)), '#3a2a20', bevel=0.006, depth=-1, shadow=0, outline=0.4)
    for x in (0.27, 0.73):
        cv.shape(rect(x - 0.035, 0.48, x + 0.035, 0.62), '#4a5468', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    # four columns
    for x in (0.25, 0.41, 0.59, 0.75):
        cv.shape(rect(x - 0.035, 0.38, x + 0.035, 0.73), hgrad(lighten(ST, 0.4), darken(ST, 0.2), x - 0.035, x + 0.035), bevel=0.014, gloss=0.3, shadow=0.35, outline=0.5, grad=0)
        cv.shape(rect(x - 0.05, 0.365, x + 0.05, 0.39), ST, bevel=0.006, shadow=0.15, outline=0.5)
        cv.shape(rect(x - 0.048, 0.715, x + 0.048, 0.735), ST, bevel=0.006, shadow=0.1, outline=0.5)
    # entablature and pediment with a plain shield
    cv.shape(rect(0.14, 0.315, 0.86, 0.37), lighten(ST, 0.1), bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(poly([(0.12, 0.32), (0.5, 0.15), (0.88, 0.32)]), lighten(ST, 0.15), bevel=0.02, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(poly([(0.21, 0.305), (0.5, 0.18), (0.79, 0.305)]), darken(ST, 0.12), bevel=0.008, depth=-1, shadow=0, outline=0.3)
    shd = poly([(0.46, 0.215), (0.54, 0.215), (0.54, 0.255), (0.5, 0.295), (0.46, 0.255)])
    cv.shape(shd, lighten(ST, 0.2), bevel=0.01, gloss=0.4, shadow=0.3, outline=0.55)
    # the judge in scarlet arriving, and the trumpeter
    man(cv, 0.36, 0.97, 0.36, d=1, cloth='#c41e1e', skin='#e0b090', hat='wig', robe=0.0, hand=(0.42, 0.80), collar='#f4f2ea')
    o = man(cv, 0.66, 0.97, 0.36, d=-1, cloth='#1e2a5a', skin='#d8a882', legc='#e8e0cc', hat='tricorn', hatc='#1a1a20',
            hand=(0.56, 0.71), hand2=(0.62, 0.79), sleeve='#1e2a5a')
    tr = line([(0.63, 0.72), (0.53, 0.66), (0.47, 0.62)], 0.012)
    cv.shape(tr, '#f2c84a', bevel=0.004, gloss=0.7, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(poly([(0.47, 0.62), (0.44, 0.585), (0.455, 0.64)]), '#f2c84a', bevel=0.004, gloss=0.7, shadow=0.2, outline=0.5)
    cv.shape(poly([(0.505, 0.645), (0.575, 0.685), (0.565, 0.745), (0.53, 0.73), (0.50, 0.70)]), '#c41e1e', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
    return fin(cv, 'bronze')


@reg
def hz_coroners_office():
    cv = Canvas(7314)
    K.sky(cv, 'storm', horizon=0.88, clouds=0.3)
    cv.add('#d8d0b0', band(0.3, 0.9) * 0.25)
    # timber-framed house
    PL = '#ece0c2'
    BM = '#3a2414'
    cv.shape(rect(0.30, 0.42, 1.05 if not WIDE else XMAX + 0.1, 0.86), PL, bevel=0.008, gloss=0.1, shadow=0.4, outline=0.55)
    cv.shape(rect(0.26, 0.16, 1.05 if not WIDE else XMAX + 0.1, 0.42), lighten(PL, 0.05), bevel=0.008, gloss=0.1, shadow=0.45, outline=0.55)
    cv.shape(poly([(0.22, 0.17), (0.62, -0.06), (1.1, 0.17)]), '#5a4a42', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.6)
    beams = []
    for x in (0.30, 0.44, 0.58, 0.72, 0.86, 1.0):
        beams.append([(x, 0.42), (x, 0.86)])
        beams.append([(x - 0.04, 0.17), (x - 0.04, 0.42)])
    for y in (0.17, 0.42, 0.44, 0.64, 0.86):
        beams.append([(0.26 if y < 0.43 else 0.30, y), (1.2, y)])
    for x in (0.30, 0.58):
        beams.append([(x, 0.64), (x + 0.14, 0.44)])
        beams.append([(x + 0.14, 0.64), (x, 0.44)])
    bm = lines(beams, 0.022)
    cv.shape(bm, BM, bevel=0.006, gloss=0.2, shadow=0.25, outline=0.4, ow=0.005)
    for (x0, y0) in ((0.30, 0.22), (0.58, 0.22), (0.86, 0.22)):
        w = rect(x0 + 0.03, y0, x0 + 0.10, y0 + 0.14)
        cv.shape(w, '#2a3440', bevel=0.004, depth=-1, shadow=0, outline=0.4)
        cv.over('#6a7a88', lines([[(x0 + 0.03, y0 + 0.07), (x0 + 0.10, y0 + 0.07)], [(x0 + 0.065, y0), (x0 + 0.065, y0 + 0.14)]], 0.004) * 0.8)
    cv.shape(rect(0.75, 0.62, 0.85, 0.86), '#4a2a16', bevel=0.006, depth=-1, shadow=0, outline=0.5)
    # cobbled street
    cv.shape(rect(XMIN - 0.1, 0.86, XMAX + 0.1, 1.05), vgrad('#7a6a58', '#4a3e32', 0.86, 1.0), bevel=0.006, shadow=0, outline=0.4, grad=0)
    cv.over('#3a3028', ells([(randx(cv.rng), 0.88 + 0.12 * cv.rng.random(), 0.02, 0.008) for _ in range(40)]) * 0.35)
    # jurors behind
    for (x, c, hat, hc) in ((0.66, '#7a5a3a', 'cap', '#4a3a2a'), (0.79, '#8a4a2a', 'hood', '#5a4a30'), (0.92, '#6a6a4a', 'hair', '#3a2a1a')):
        man(cv, x, 0.93, 0.40, d=-1, cloth=c, skin='#d8a882', hat=hat, hatc=hc, hairc=hc, robe=0.12, legc='#4a3a2a')
    # the coroner in his green hooded cloak with the long roll
    o = man(cv, 0.33, 0.97, 0.64, d=1, cloth='#26452c', skin='#d8a882', hat='hood', hatc='#1e3a24', robe=0.0, hand=(0.50, 0.55),
            hand2=(0.44, 0.58))
    roll = poly([(0.47, 0.55), (0.585, 0.55), (0.60, 0.93), (0.48, 0.93)])
    cv.shape(roll, vgrad('#f6ecd0', '#d8c49a', 0.55, 0.93), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6, grad=0)
    writing_quad(cv, ((0.49, 0.58), (0.575, 0.58), (0.585, 0.90), (0.495, 0.90)), 9, '#4a3420', 0.006, 0.75, seg=(0.2, 0.5), gap=0.08)
    cv.shape(rr(0.53, 0.545, 0.15, 0.04, 0, 0.02), '#e8d8b0', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.6)
    cv.shape(ell(0.50, 0.555, 0.025), '#d8a882', bevel=0.008, shadow=0, outline=0.5)
    return fin(cv, 'bronze')


@reg
def hz_consular_office():
    cv = Canvas(7315)
    K.sky(cv, 'noon', horizon=0.62, clouds=0.25)
    K.sea(cv, '#2a7ab0', 0.62)
    X.sailship(cv, 0.84, 0.66, 0.30, sail='#f6f0e0', flag='#2a6ab8')
    SS = '#dcb47a'
    house = rect(0.18, 0.12, 0.58, 0.82)
    cv.shape(house, SS, bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6)
    bricks(cv, house, 0.18, 0.58, 0.12, 0.82, 0.10, 0.05, '#a8804a', 0.45, 0.004)
    cv.shape(poly([(0.15, 0.13), (0.38, 0.03), (0.61, 0.13)]), '#b8583a', bevel=0.015, gloss=0.25, shadow=0.3, outline=0.6)
    for x in (0.27, 0.49):
        w = union(rect(x - 0.035, 0.24, x + 0.035, 0.36), ell(x, 0.24, 0.035))
        cv.shape(w, '#2a3a4a', bevel=0.004, depth=-1, shadow=0, outline=0.45)
        cv.shape(rect(x - 0.045, 0.36, x + 0.045, 0.375), lighten(SS, 0.2), bevel=0.004, shadow=0.15, outline=0.45)
    door = union(rect(0.32, 0.60, 0.44, 0.82), ell(0.38, 0.60, 0.06))
    cv.shape(union(rect(0.30, 0.59, 0.46, 0.82), ell(0.38, 0.59, 0.08)), lighten(SS, 0.25), bevel=0.01, shadow=0.2, outline=0.5)
    cv.shape(door, '#4a2c18', bevel=0.006, depth=-1, shadow=0, outline=0.45)
    # flag pole projecting over the door with a plain coloured flag
    cv.shape(line([(0.45, 0.50), (0.66, 0.34)], 0.012), '#6a4a2a', bevel=0.004, shadow=0.3, outline=0.5, ow=0.005)
    fl = poly([(0.65, 0.345), (0.60, 0.38), (0.63, 0.47), (0.665, 0.53), (0.70, 0.49), (0.70, 0.42)])
    cv.shape(fl, '#2a6ab8', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
    # quay
    cv.shape(rect(XMIN - 0.1, 0.80, XMAX + 0.1, 1.05), vgrad('#c8a87a', '#7a6448', 0.80, 1.0), bevel=0.008, gloss=0.1, shadow=0.3, outline=0.5, grad=0)
    cv.over('#6a5438', lines([[(XMIN, 0.84), (XMAX, 0.84)]] + [[(x, 0.80), (x, 0.84)] for x in np.arange(XMIN, XMAX, 0.12)], 0.004) * 0.5)
    # bales and barrels
    for (x, y) in ((0.10, 0.80), (0.155, 0.78)):
        cv.shape(rrect(x - 0.05, y - 0.08, x + 0.05, y, 0.012), '#d8c08a', bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
        cv.over('#7a5a30', union(rect(x - 0.05, y - 0.045, x + 0.05, y - 0.037), rect(x - 0.004, y - 0.08, x + 0.004, y)) * 0.7)
    for x in (0.08, 0.16):
        cv.shape(rrect(x - 0.04, 0.86, x + 0.04, 0.97, 0.03), '#8a5428', bevel=0.02, gloss=0.4, shadow=0.45, outline=0.6)
        cv.over('#3a2a1a', union(rect(x - 0.04, 0.885, x + 0.04, 0.895), rect(x - 0.04, 0.935, x + 0.04, 0.945)) * 0.8)
    # consul in a dark cloak greets the captain
    man(cv, 0.48, 0.97, 0.38, d=1, cloth='#2a2430', skin='#d8a882', hat='broad', hatc='#1a161c', robe=0.04, hand=(0.585, 0.73))
    man(cv, 0.71, 0.97, 0.38, d=-1, cloth='#2a4a7a', skin='#c8906a', legc='#e8e0cc', hat='tricorn', hatc='#1a1a20', hand=(0.605, 0.73))
    return fin(cv, 'bronze')


@reg
def hz_prize_court():
    cv = Canvas(7316)
    cv.fill(vgrad('#8a9aaa', '#dfe2e2', 0.0, 0.76))
    n = noise(cv.rng, 4, 3)
    cv.over('#f2f2ee', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * (YN < 0.7))
    K.sea(cv, '#6a7884', 0.78, waves=0.35)
    # the ship, three masts, sails furled
    hull = poly([(0.46, 0.66), (0.98, 0.62), (1.02, 0.56), (1.0, 0.70), (0.94, 0.80), (0.52, 0.80)])
    for x, top in ((0.60, 0.14), (0.75, 0.10), (0.88, 0.17)):
        cv.shape(rect(x - 0.009, top, x + 0.009, 0.66), '#3a2414', bevel=0.004, shadow=0.25, outline=0.5, ow=0.005)
        for k, yy in enumerate((top + 0.06, top + 0.24)):
            ww = 0.10 - 0.025 * k if k == 0 else 0.13
            cv.shape(rr(x, yy, ww * 1.4, 0.03, 0, 0.012), '#ece2c4', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55, ow=0.006)
            cv.shape(rect(x - ww * 0.75, yy - 0.004, x + ww * 0.75, yy + 0.004), '#3a2414', bevel=0, shadow=0, outline=0.3)
    rig = lines([[(0.60, 0.14), (0.47, 0.64)], [(0.75, 0.10), (0.60, 0.14)], [(0.75, 0.10), (0.88, 0.17)], [(0.88, 0.17), (0.99, 0.58)],
                 [(0.60, 0.20), (0.75, 0.16)]], 0.004)
    cv.over('#2a2018', rig * 0.8)
    cv.shape(hull, vgrad('#5a3a22', '#2a1a0e', 0.6, 0.8), bevel=0.02, gloss=0.3, shadow=0.4, outline=0.65, grad=0)
    cv.over('#d8a840', poly([(0.47, 0.675), (0.99, 0.635), (0.99, 0.65), (0.47, 0.69)]) * hull)
    cv.over('#1a120a', ells([(0.58 + 0.08 * k, 0.72, 0.012, 0.012) for k in range(5)]) * 0.8)
    # quay and the brick court building with a stepped gable
    cv.shape(rect(XMIN - 0.1, 0.80, 0.50, 1.05), vgrad('#9a9088', '#5a5450', 0.80, 1.0), bevel=0.01, gloss=0.1, shadow=0.35, outline=0.55, grad=0)
    gable = [(0.05, 0.86), (0.05, 0.36), (0.09, 0.36), (0.09, 0.29), (0.13, 0.29), (0.13, 0.22), (0.17, 0.22), (0.17, 0.15), (0.29, 0.15),
             (0.29, 0.22), (0.33, 0.22), (0.33, 0.29), (0.37, 0.29), (0.37, 0.36), (0.41, 0.36), (0.41, 0.86)]
    if WIDE:
        gable = [(XMIN - 0.1, 0.86), (XMIN - 0.1, 0.40), (0.05, 0.40)] + gable[1:]
    gm = poly(gable)
    cv.shape(gm, '#a8402c', bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6)
    bricks(cv, gm, XMIN - 0.1, 0.41, 0.15, 0.86, 0.05, 0.022, '#6a2416', 0.35, 0.003)
    cv.over('#f0ece0', union(*[rect(0.05, y, 0.41, y + 0.012) for y in (0.36, 0.56)]) * gm * 0.9)
    for (x0, y0) in ((0.10, 0.40), (0.30, 0.40), (0.20, 0.25)):
        cv.shape(rect(x0, y0, x0 + 0.07, y0 + 0.12), '#f0ece0', bevel=0.004, shadow=0.2, outline=0.5)
        cv.shape(rect(x0 + 0.01, y0 + 0.01, x0 + 0.06, y0 + 0.11), '#3a4a58', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.shape(union(rect(0.17, 0.60, 0.29, 0.86), ell(0.23, 0.60, 0.06)), '#f0ece0', bevel=0.006, shadow=0.2, outline=0.5)
    cv.shape(union(rect(0.185, 0.615, 0.275, 0.86), ell(0.23, 0.615, 0.045)), '#3a2010', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    # gangway, guard and an official with a ledger
    cv.shape(line([(0.44, 0.83), (0.56, 0.665)], 0.016), '#7a5a34', bevel=0.004, shadow=0.35, outline=0.55, ow=0.005)
    o = man(cv, 0.44, 0.96, 0.26, d=1, cloth='#8a2a20', skin='#d8a882', legc='#3a3028', hat='helmet', hatc='#a8b0b8', hand=(0.49, 0.80))
    cv.shape(line([(0.49, 0.62), (0.49, 0.94)], 0.008), '#4a3420', bevel=0.003, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(poly([(0.49, 0.60), (0.515, 0.635), (0.49, 0.665), (0.475, 0.635)]), '#c8ccd2', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    o = man(cv, 0.33, 0.96, 0.26, d=-1, cloth='#1a1a1e', skin='#d8a882', legc='#1a1a1e', collar='#f4f2ea', hat='broad', hatc='#141416',
            hand=(0.29, 0.83))
    cv.shape(rr(0.285, 0.825, 0.05, 0.035, -10, 0.004), '#c8a060', bevel=0.004, shadow=0.3, outline=0.55)
    return fin(cv, 'bronze')


@reg
def hz_judge_advocates_office():
    cv = Canvas(7317)
    K.sky(cv, 'dusk', horizon=0.84, clouds=0.3)
    K.land(cv, '#6a6a3a', 0.84)
    KH = '#c8b07a'
    # canvas wall tent, flaps tied open
    roof = poly([(0.02, 0.42), (0.5, 0.12), (0.98, 0.42)])
    cv.shape(rect(0.07, 0.40, 0.93, 0.88), KH, bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6)
    cv.shape(roof, lighten(KH, 0.1), bevel=0.02, gloss=0.2, shadow=0.3, outline=0.6)
    cv.mul(lines([[(0.5, 0.12), (x, 0.42)] for x in (0.2, 0.35, 0.65, 0.8)], 0.004) * roof, 0.2)
    inside = poly([(0.17, 0.88), (0.21, 0.42), (0.79, 0.42), (0.83, 0.88)])
    cv.shape(inside, vgrad('#4a3a24', '#2a2014', 0.42, 0.88), bevel=0.006, depth=-1, shadow=0, outline=0.4, grad=0)
    for sg in (-1, 1):
        flap = poly([(0.5 + sg * 0.29, 0.42), (0.5 + sg * 0.36, 0.40), (0.5 + sg * 0.43, 0.88), (0.5 + sg * 0.33, 0.88)])
        cv.shape(flap, darken(KH, 0.08), bevel=0.01, gloss=0.15, shadow=0.35, outline=0.55)
    cv.add('#ffcf6a', rmask(0.5, 0.40, 0.4) ** 2 * inside * 0.55)
    cv.shape(line([(0.5, 0.42), (0.5, 0.46)], 0.004), '#222222', bevel=0, shadow=0, outline=0)
    cv.glow(ell(0.5, 0.475, 0.02), '#ffc050', 0.04, 0.9)
    cv.shape(rrect(0.488, 0.455, 0.512, 0.495, 0.006), '#ffe090', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    # three officers seated behind the table
    for (x, d) in ((0.32, 1), (0.50, 1), (0.68, -1)):
        o = seated_upper(cv, x, 0.42, 0.42, d, '#24346a', '#d8a882', hat='kepi', hatc='#20305e')
        sy_ = 0.42 + 0.42 * (0.885 - 0.755)
        cv.shape(ells([(x - 0.045, sy_ + 0.008, 0.024, 0.01), (x + 0.045, sy_ + 0.008, 0.024, 0.01)]), '#e8c050', bevel=0.004, gloss=0.6,
                 shadow=0, outline=0.45, ow=0.004)
        cv.over('#f0d060', ells([(x + d * 0.005, sy_ + 0.04 + 0.025 * k, 0.005, 0.005) for k in range(3)]))
    # table with the dark blue cloth
    cv.shape(rect(0.17, 0.62, 0.83, 0.65), '#2a3060', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
    cl = rect(0.18, 0.645, 0.82, 0.84)
    cv.shape(cl, vgrad('#22306a', '#141c40', 0.64, 0.84), bevel=0.01, gloss=0.2, shadow=0.2, outline=0.6, grad=0)
    cv.over('#e0b040', ells([(0.19 + 0.032 * k, 0.84, 0.01, 0.014) for k in range(21)]) * 0.9)
    cv.shape(rr(0.40, 0.615, 0.09, 0.03, 6, 0.004), '#f4f0e4', bevel=0.004, shadow=0.25, outline=0.5)
    cv.shape(rr(0.58, 0.617, 0.08, 0.028, -8, 0.004), '#f4f0e4', bevel=0.004, shadow=0.25, outline=0.5)
    # the advocate standing with his papers
    o = man(cv, 0.86, 0.97, 0.52, d=-1, cloth='#24346a', skin='#d8a882', legc='#7f95c0', hat='kepi', hatc='#20305e', hand=(0.74, 0.60))
    cv.shape(rr(0.725, 0.585, 0.05, 0.07, 12, 0.004), '#f6f2e6', bevel=0.004, shadow=0.35, outline=0.55)
    cv.over('#e8c050', ells([(0.84, 0.66 + 0.04 * k, 0.006, 0.006) for k in range(3)]))
    return fin(cv, 'steel')


@reg
def hz_legal_aid_office():
    cv = Canvas(7318)
    cv.fill(vgrad('#2a3050', '#7a6a7a', 0.0, 0.9))
    # brick facade
    fac = rect(XMIN - 0.1, 0.06, XMAX + 0.1, 0.90)
    cv.over('#7a3e30', fac)
    bricks(cv, fac, XMIN - 0.1, XMAX + 0.1, 0.06, 0.90, 0.07, 0.03, '#4a2218', 0.45, 0.003)
    tex(cv, fac, 10, 0.2)
    # plain sign board and the shop window with the warm interior
    cv.shape(rect(0.06, 0.08, 0.64, 0.18), '#2e4a3a', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    cv.over('#d8c890', rect(0.09, 0.115, 0.61, 0.125) * 0.5)
    win = rect(0.08, 0.24, 0.62, 0.78)
    cv.shape(rect(0.06, 0.22, 0.64, 0.80), '#3a2a20', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65)
    cv.over(vgrad('#cfe2c0', '#a8c49a', 0.24, 0.78), win)
    cv.add('#ffd890', rmask(0.36, 0.48, 0.42) ** 1.4 * win * 0.7)
    # desk lamp, lawyer, client
    keep = cv.img.copy()
    man(cv, 0.26, 0.94, 0.50, d=1, cloth='#5a5a62', skin='#e0b090', hat='hair', hairc='#5a3a1c', hand=(0.36, 0.615), hand2=(0.33, 0.64),
        collar='#f4f4f0')
    man(cv, 0.51, 0.95, 0.50, d=-1, cloth='#3a5a8a', skin='#c8906a', hat='cap', hatc='#4a4a40', hand=(0.43, 0.625), hand2=(0.47, 0.645))
    cv.shape(rect(0.08, 0.64, 0.62, 0.68), '#8a5a2c', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55)
    cv.shape(rect(0.10, 0.68, 0.60, 0.78), '#6a4220', bevel=0.008, gloss=0.2, shadow=0, outline=0.5)
    for (x, y, a) in ((0.32, 0.635, 8), (0.39, 0.64, -6)):
        cv.shape(rr(x, y, 0.07, 0.022, a, 0.003), '#f8f6ee', bevel=0.003, shadow=0.25, outline=0.5)
    cv.shape(line([(0.105, 0.64), (0.115, 0.55), (0.135, 0.52)], 0.008), '#2a4a3a', bevel=0.003, shadow=0, outline=0.5)
    cv.shape(poly([(0.11, 0.505), (0.16, 0.505), (0.175, 0.545), (0.095, 0.545)]), '#2e6a4a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55)
    cv.glow(rect(0.10, 0.545, 0.17, 0.57), '#ffe0a0', 0.04, 0.8)
    cv.img = keep * (1 - win[..., None]) + cv.img * win[..., None]
    cv.add('#ffffff', win * rect(0.08, 0.24, 0.62, 0.30, soft=6) * 0.15)
    # the open door, light spilling onto the pavement
    cv.shape(rect(0.68, 0.30, 0.92, 0.90), '#3a2a20', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.65)
    dm = rect(0.70, 0.32, 0.90, 0.90)
    cv.over(vgrad('#fff0c0', '#e8b870', 0.32, 0.9), dm)
    cv.shape(poly([(0.70, 0.32), (0.76, 0.35), (0.76, 0.86), (0.70, 0.90)]), '#5a3a22', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(rect(0.66, 0.26, 0.94, 0.31), '#2e4a3a', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55)
    cv.shape(rect(XMIN - 0.1, 0.90, XMAX + 0.1, 1.05), '#5a5a62', bevel=0.006, shadow=0, outline=0.4)
    cv.add('#ffcf80', poly([(0.70, 0.90), (0.90, 0.90), (1.0, 1.02), (0.66, 1.02)], soft=4) * 0.5)
    cv.add('#ffcf80', poly([(0.08, 0.90), (0.62, 0.90), (0.66, 1.02), (0.04, 1.02)], soft=4) * 0.25)
    return fin(cv, 'steel')


@reg
def hz_data_protection_office():
    cv = Canvas(7319)
    cv.fill(vgrad('#c8d8e8', '#7a8ca0', 0.0, 1.0))
    # window wall behind
    cv.over('#e8f2fa', rect(XMIN - 0.1, 0.06, XMAX + 0.1, 0.56) * 0.6)
    cv.over('#8a9cb0', lines([[(x, 0.06), (x, 0.56)] for x in np.arange(XMIN, XMAX + 0.2, 0.2)] + [[(XMIN - 0.1, 0.31), (XMAX + 0.1, 0.31)]], 0.012))
    cv.over('#6a7c90', band(0.56, 0.60))
    # monitor
    cv.shape(rect(0.62, 0.55, 0.68, 0.64), '#5a6474', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(rr(0.65, 0.645, 0.18, 0.025, 0, 0.01), '#6a7484', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(rrect(0.36, 0.13, 0.94, 0.57, 0.02), '#1e2630', bevel=0.014, gloss=0.4, shadow=0.55, outline=0.7)
    scr = rect(0.385, 0.155, 0.915, 0.545)
    cv.over(vgrad('#0e2c4a', '#081a30', 0.15, 0.55), scr)
    rows = []
    for r_ in range(9):
        y = 0.18 + r_ * 0.04
        for (c0, c1) in ((0.40, 0.47), (0.49, 0.58)):
            rows.append((c0, y, c0 + (c1 - c0) * (0.5 + 0.5 * cv.rng.random()), y + 0.016))
    cv.over('#5ab8e8', rects(rows) * 0.85)
    cv.over('#c8ecff', rects([(0.40, 0.18, 0.58, 0.196)]) * 0.9)
    shd = poly([(0.66, 0.20), (0.86, 0.20), (0.86, 0.33), (0.76, 0.51), (0.66, 0.33)])
    cv.glow(shd, '#3fd0ff', 0.04, 0.9)
    cv.shape(shd, vgrad('#bff4ff', '#2aa8e8', 0.2, 0.5), bevel=0.02, gloss=0.6, shadow=0, outline=0.4, grad=0)
    cv.shape(poly([(0.69, 0.23), (0.83, 0.23), (0.83, 0.32), (0.76, 0.46), (0.69, 0.32)]), '#1a6ab0', bevel=0.012, depth=-1, gloss=0.3, shadow=0, outline=0.3)
    cv.add('#ffffff', scr * rect(0.385, 0.155, 0.6, 0.545, soft=8) * 0.06)
    # glass desk
    desk = poly([(XMIN - 0.1, 0.64), (XMAX + 0.1, 0.64), (XMAX + 0.1, 0.70), (XMIN - 0.1, 0.70)])
    cv.over('#d8f0fa', desk * 0.45)
    cv.add('#ffffff', band(0.638, 0.648) * 0.6)
    cv.shape(rect(0.30, 0.70, 0.32, 1.02), '#a8b4c0', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(rect(0.86, 0.70, 0.88, 1.02), '#a8b4c0', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    # the inspector in a suit with a printout
    o = man(cv, 0.21, 1.02, 0.74, d=1, cloth='#2a323e', skin='#d8a882', hat='hair', hairc='#2a1e16', legc='#2a323e', hand=(0.37, 0.70),
            hand2=(0.33, 0.73), collar=None)
    tx_ = 0.21 + 0.74 * 0.008
    cv.over('#f4f6f8', poly([(tx_ - 0.04, 0.462), (tx_ + 0.04, 0.462), (tx_, 0.54)]))
    cv.over('#2a5a9a', poly([(tx_ - 0.008, 0.468), (tx_ + 0.008, 0.468), (tx_ + 0.012, 0.56), (tx_, 0.585), (tx_ - 0.012, 0.56)]))
    pr = rr(0.39, 0.66, 0.12, 0.16, -14, 0.004)
    cv.shape(pr, '#fafcfe', bevel=0.006, gloss=0.2, shadow=0.45, outline=0.6)
    cv.over('#6a7a8a', rot(lines([[(0.345, 0.60 + 0.02 * k), (0.435 - 0.03 * (k % 3 == 2), 0.60 + 0.02 * k)] for k in range(6)], 0.005), -14, 0.39, 0.66) * pr * 0.8)
    return fin(cv, 'steel')


@reg
def hz_launch_licensing_office():
    cv = Canvas(7320)
    cv.fill(vgrad('#d8dce2', '#9aa2ac', 0.0, 1.0))
    # the big window
    win = rect(0.07, 0.07, 0.93, 0.60)
    cv.over(vgrad('#3a7ad0', '#bfe0f6', 0.07, 0.52), win)
    cv.over('#ffffff', np.clip((noise(cv.rng, 5, 3) - 0.55) * 2.4, 0, 1) * win * band(0.07, 0.4) * 0.4)
    cv.over(vgrad('#c8b890', '#8a8060', 0.50, 0.60), win * band(0.50, 0.62))
    # gantry and rocket on the pad
    tw_ = rect(0.63, 0.13, 0.69, 0.55)
    cv.shape(tw_, '#c84a2a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    cv.mul(lines([[(0.63, 0.13 + k * 0.06), (0.69, 0.19 + k * 0.06)] for k in range(7)], 0.004) * tw_, 0.45)
    cv.shape(rect(0.56, 0.22, 0.63, 0.235), '#c84a2a', bevel=0.003, shadow=0.1, outline=0.4)
    K.rocket(cv, 0.52, 0.52, 0.42, col='#f6f6f2', trim='#d84a2a')
    cv.shape(rect(0.40, 0.515, 0.74, 0.55), '#7a7a74', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5)
    # window frame and mullions
    fr = sub(rect(0.05, 0.05, 0.95, 0.62), win)
    fr = union(fr, rect(0.345, 0.07, 0.36, 0.60), rect(0.64, 0.07, 0.655, 0.60) * 0)
    cv.shape(union(fr, rect(0.343, 0.07, 0.357, 0.60)), '#6a7480', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    cv.add('#ffffff', poly([(0.12, 0.07), (0.20, 0.07), (0.10, 0.45), (0.07, 0.45)], soft=3) * 0.18)
    # desk top in perspective
    desk = poly([(XMIN - 0.1, 0.66), (XMAX + 0.1, 0.66), (XMAX + 0.3, 1.05), (XMIN - 0.3, 1.05)])
    cv.shape(desk, vgrad('#a8743c', '#6a4220', 0.66, 1.0), bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6, grad=0)
    cv.mul(lines([[(XMIN, 0.70 + 0.07 * k), (XMAX, 0.70 + 0.07 * k)] for k in range(5)], 0.003) * desk, 0.15)
    # the licence with its stamp
    q = ((0.17, 0.69), (0.60, 0.67), (0.66, 0.95), (0.13, 0.97))
    doc = poly(list(q))
    cv.shape(doc, '#f8f2e0', bevel=0.008, gloss=0.15, shadow=0.5, outline=0.6)
    writing_quad(cv, q, 6, '#4a4a58', 0.007, 0.75, u0=0.1, u1=0.9, v0=0.15, v1=0.80, seg=(0.15, 0.4), gap=0.06)
    st = ring(0.50, 0.85, 0.075, 0.06, 0.016)
    cv.over('#e0502a', union(st, ell(0.50, 0.85, 0.035, 0.028)) * 0.85)
    # the rubber stamp
    cv.shape(rrect(0.70, 0.86, 0.84, 0.90, 0.01), '#2a2a2e', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(rect(0.75, 0.76, 0.79, 0.865), '#8a5a2c', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.6)
    cv.shape(ell(0.77, 0.75, 0.045), '#c84a2a', bevel=0.02, gloss=0.6, shadow=0.2, outline=0.6)
    return fin(cv, 'steel')


@reg
def hz_orbital_arbitration_court():
    cv = Canvas(7321)
    cv.fill(vgrad('#e8eef4', '#a8b4c4', 0.0, 1.0))
    # curved panel seams
    seams = []
    for k in range(-6, 7):
        x = 0.5 + k * 0.12
        seams.append([(x + 0.02 * k, 0.0), (x, 0.5), (x + 0.03 * k, 1.0)])
    cv.over('#8a96a8', lines(seams, 0.004) * 0.5)
    cv.add('#ffe0b0', rmask(0.5, 0.62, 0.7) ** 1.5 * 0.4)
    # the round window on space
    wx, wy, wr = 0.5, 0.33, 0.27
    wm = ell(wx, wy, wr)
    cv.over(vgrad('#020410', '#0a1638', wy - wr, wy + wr), wm)
    for _ in range(int(40)):
        x, y = wx + (cv.rng.random() - 0.5) * 2 * wr, wy + (cv.rng.random() - 0.5) * 2 * wr
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * cv.rng.random(), soft=1.0) * wm * (0.5 + 0.5 * cv.rng.random()))
    pl = ell(wx + 0.12, wy + wr + 0.38, 0.55)
    cv.over(vgrad('#6ab8ff', '#1a4aa8', wy + 0.08, wy + wr), pl * wm)
    cv.over('#f0f8ff', np.clip((noise(cv.rng, 9, 3) - 0.55) * 3, 0, 1) * pl * wm * 0.6)
    cv.add('#9fd8ff', np.clip(ell(wx + 0.12, wy + wr + 0.38, 0.565) - pl, 0, 1) * wm * 0.9)
    cv.shape(ring(wx, wy, wr + 0.012, wr + 0.012, 0.035), '#c8d0da', bevel=0.016, gloss=0.6, shadow=0.45, outline=0.6)
    # the curved bench and the three arbiters
    for (x, y) in ((0.30, 0.44), (0.5, 0.42), (0.70, 0.44)):
        man(cv, x, y + 0.40 * 0.885, 0.40, d=1 if x < 0.5 else (-1 if x > 0.5 else 1), cloth='#2a3e7a', skin='#d0a07a' if x != 0.5 else '#8a5a3a',
            hat='hair' if x != 0.70 else 'bun', hairc='#2a1e16' if x != 0.30 else '#b8b0a8', robe=0.3, collar='#f0f4f8')
    bench = poly([(0.10, 0.60)] + [(0.10 + 0.8 * t, 0.60 - 0.07 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)] +
                 [(0.90, 0.70)] + [(0.90 - 0.8 * t, 0.70 - 0.05 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)])
    cv.shape(bench, vgrad('#f4f0e8', '#c8bca8', 0.53, 0.70), bevel=0.015, gloss=0.4, shadow=0.45, outline=0.6, grad=0)
    cv.over('#c89a5a', bench * band(0.0, 0.625) * 0.55)
    # the two parties at a low table, backs to us
    cv.shape(rect(0.30, 0.86, 0.70, 0.90), '#d8d0c0', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    for (x, c) in ((0.16, '#4a5a6a'), (0.84, '#7a4a3a')):
        b = union(ell(x, 0.78, 0.065), poly([(x - 0.14, 1.05), (x - 0.12, 0.90), (x - 0.06, 0.85), (x + 0.06, 0.85), (x + 0.12, 0.90), (x + 0.14, 1.05)]))
        cv.shape(b, c, bevel=0.02, gloss=0.2, shadow=0.4, outline=0.6)
        cv.over('#2a1e16', ell(x, 0.765, 0.06, 0.05) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_personhood_tribunal():
    cv = Canvas(7322)
    cv.fill(vgrad('#efe4cc', '#c8b48e', 0.0, 0.6))
    # wood panelling lower walls
    pan = band(0.50, 0.92)
    cv.over(vgrad('#8a5a32', '#5a3418', 0.5, 0.92), pan)
    cv.over('#3a2010', lines([[(x, 0.52), (x, 0.90)] for x in np.arange(XMIN, XMAX + 0.1, 0.1)], 0.004) * pan * 0.5)
    # tall window and its light
    cv.shape(union(rect(0.07, 0.10, 0.21, 0.52), ell(0.14, 0.10, 0.07)), '#fff8e0', bevel=0.006, shadow=0.3, outline=0.55)
    cv.over('#a8946a', lines([[(0.14, 0.04), (0.14, 0.52)], [(0.07, 0.30), (0.21, 0.30)]], 0.008))
    cv.add('#fff0c0', poly([(0.07, 0.15), (0.21, 0.10), (0.62, 0.92), (0.18, 0.95)], soft=8) * 0.35)
    # floor
    cv.over(vgrad('#8a6a4a', '#5a4430', 0.9, 1.0), band(0.90, 1.05))
    # raised bench with three judges
    for (x, sk, hr_) in ((0.58, '#e0b090', '#7a7470'), (0.73, '#8a5a3a', '#1a1410'), (0.88, '#d0a07a', '#c8c0b8')):
        man(cv, x, 0.31 + 0.36 * 0.885, 0.36, d=-1, cloth='#18161c', skin=sk, hat='hair' if x != 0.73 else 'bun', hairc=hr_, robe=0.3,
            collar='#f4f2ee')
    cv.shape(rect(0.47, 0.42, 1.05 if not WIDE else XMAX + 0.1, 0.46), '#9a6a3a', bevel=0.01, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(rect(0.49, 0.46, 1.05 if not WIDE else XMAX + 0.1, 0.80), vgrad('#7a4a24', '#4a2a12', 0.46, 0.8), bevel=0.012, gloss=0.25, shadow=0.3, outline=0.6, grad=0)
    cv.over('#3a1e0c', union(rect(0.53, 0.50, 0.67, 0.74), rect(0.72, 0.50, 0.86, 0.74), rect(0.91, 0.50, 1.05, 0.74)) * 0.4)
    # the robot at the witness stand
    RX = 0.30
    W_ = '#eef0f2'
    legs = lines([[(RX - 0.025, 0.66), (RX - 0.03, 0.90)], [(RX + 0.025, 0.66), (RX + 0.03, 0.90)]], 0.035)
    cv.shape(legs, '#c8ccd2', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    tor = poly([(RX - 0.07, 0.33), (RX + 0.07, 0.33), (RX + 0.05, 0.50), (RX + 0.035, 0.62), (RX - 0.035, 0.62), (RX - 0.05, 0.50)])
    cv.shape(line([(RX - 0.065, 0.35), (RX - 0.08, 0.47), (RX - 0.07, 0.58)], 0.028), '#c8ccd2', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(tor, vgrad('#ffffff', '#b8bec8', 0.33, 0.62), bevel=0.025, gloss=0.7, shadow=0.4, outline=0.65, grad=0)
    cv.over('#8a94a2', lines([[(RX - 0.05, 0.45), (RX + 0.05, 0.45)], [(RX, 0.34), (RX, 0.60)]], 0.004) * tor * 0.7)
    cv.glow(ell(RX, 0.395, 0.014), '#7fd8ff', 0.02, 0.8)
    cv.shape(rect(RX - 0.012, 0.28, RX + 0.012, 0.335), '#a8b0ba', bevel=0.005, gloss=0.5, shadow=0, outline=0.5)
    hm = ell(RX + 0.005, 0.235, 0.05, 0.062)
    cv.shape(hm, vgrad('#ffffff', '#c8ced6', 0.17, 0.30), bevel=0.025, gloss=0.8, shadow=0.3, outline=0.65, grad=0)
    face = ell(RX + 0.025, 0.24, 0.032, 0.04) * hm
    cv.shape(face, '#2a3440', bevel=0.008, gloss=0.6, shadow=0, outline=0.3)
    cv.glow(ells([(RX + 0.02, 0.232, 0.006, 0.006), (RX + 0.045, 0.232, 0.006, 0.006)]), '#8fe8ff', 0.012, 1.0)
    cv.over('#cff6ff', ells([(RX + 0.02, 0.232, 0.0055, 0.0055), (RX + 0.045, 0.232, 0.0055, 0.0055)]))
    cv.over('#8fe8ff', arc(RX + 0.033, 0.248, 0.014, 0.008, 20, 160, 0.004) * 0.9)
    # witness stand
    cv.shape(rect(0.16, 0.58, 0.46, 0.92), vgrad('#9a6232', '#5a3418', 0.58, 0.92), bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65, grad=0)
    cv.shape(rect(0.15, 0.565, 0.47, 0.595), '#b07a42', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.6)
    cv.over('#4a2a12', rect(0.19, 0.63, 0.43, 0.88) * 0.25)
    # the robot's hand resting on the rail
    cv.shape(line([(RX + 0.065, 0.35), (RX + 0.10, 0.47), (RX + 0.10, 0.565)], 0.028), '#d8dce2', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(ell(RX + 0.10, 0.57, 0.02, 0.014), '#e8ecf0', bevel=0.006, gloss=0.6, shadow=0, outline=0.55)
    return fin(cv, 'steel')


# ============================================================== WONDERS (icon + splash)
def egypt_column(cv, x, base, top, w, lit=1.0):
    """Painted papyrus-bundle column with coloured bands and an open lotus capital."""
    sh = hgrad(lighten('#e8cc90', 0.2), darken('#e8cc90', 0.3), x - w / 2, x + w / 2)
    body = poly([(x - w * 0.42, base), (x - w / 2, base - (base - top) * 0.12), (x - w * 0.46, top + w * 0.6), (x + w * 0.46, top + w * 0.6),
                 (x + w / 2, base - (base - top) * 0.12), (x + w * 0.42, base)])
    cv.shape(body, sh, bevel=w * 0.25, gloss=0.3, shadow=0.35, outline=0.55, grad=0)
    bands = []
    for k, c in enumerate(('#2a5ac8', '#c8302a', '#2a5ac8', '#e8b030')):
        y = top + w * 0.9 + k * w * 0.18
        cv.over(c, rect(x - w / 2, y, x + w / 2, y + w * 0.09) * body * 0.9)
    for k in range(3):
        y = base - (base - top) * (0.35 + 0.2 * k)
        cv.over('#2a5ac8' if k % 2 == 0 else '#c8302a', rect(x - w / 2, y, x + w / 2, y + w * 0.08) * body * 0.85)
    cap = poly([(x - w * 0.46, top + w * 0.65), (x - w * 0.85, top), (x + w * 0.85, top), (x + w * 0.46, top + w * 0.65)])
    cv.shape(cap, '#e0c080', bevel=w * 0.2, gloss=0.3, shadow=0.25, outline=0.55)
    cv.over('#3a8a5a', lines([[(x + w * 0.2 * k, top + w * 0.62), (x + w * 0.3 * k, top + 0.01)] for k in (-2, -1, 0, 1, 2)], w * 0.08) * cap * 0.8)
    cv.shape(rect(x - w * 0.6, top - w * 0.25, x + w * 0.6, top + 0.003), '#d8b878', bevel=w * 0.1, shadow=0.2, outline=0.5)


def scribe_sit(cv, x, base, s, d, cloth, skin, hat, hatc, tablet='#f2e6c0'):
    """Seated scribe, knees up, writing board on the lap."""
    m = union(poly([(x - s * 0.12, base - s * 0.62), (x + s * 0.12, base - s * 0.62), (x + s * 0.15, base - s * 0.2), (x - s * 0.15, base - s * 0.2)]),
              ell(x, base - s * 0.14, s * 0.18, s * 0.13),
              line([(x + d * s * 0.05, base - s * 0.2), (x + d * s * 0.33, base - s * 0.24), (x + d * s * 0.38, base - s * 0.02)], s * 0.13))
    cv.shape(m, cloth, bevel=max(0.004, s * 0.03), gloss=0.2, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(rr(x + d * s * 0.27, base - s * 0.33, s * 0.26, s * 0.05, -d * 15, 0.004), tablet, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(line([(x + d * s * 0.08, base - s * 0.56), (x + d * s * 0.18, base - s * 0.42), (x + d * s * 0.28, base - s * 0.36)], s * 0.06), skin,
             bevel=0.004, shadow=0.2, outline=0.5, ow=0.005)
    hx, hy, hr = x + d * s * 0.03, base - s * 0.76, s * 0.085
    cv.shape(rect(hx - s * 0.025, hy, hx + s * 0.025, base - s * 0.6), skin, bevel=0.004, shadow=0, outline=0.5)
    hat_head(cv, hx, hy, hr, skin, d, hat, hatc, hatc)


@reg
def hz_treaty_of_kadesh():
    cv = Canvas(7331)
    # temple hall: painted back wall, a sunlit doorway
    cv.fill(vgrad('#c8a468', '#8a6a40', 0.0, 0.80))
    wall = band(-0.1, 0.80)
    tex(cv, wall, 10, 0.18)
    reg_ = []
    for y in (0.16, 0.20):
        reg_.append(rect(XMIN - 0.1, y, XMAX + 0.1, y + 0.012))
    cv.over('#2a5ac8', union(*reg_) * 0.6)
    cv.over('#c8302a', rect(XMIN - 0.1, 0.18, XMAX + 0.1, 0.192) * 0.6)
    # faint painted figures on the wall (a procession frieze)
    fr = Z()
    for k, x in enumerate(np.arange(XMIN + 0.04, XMAX, 0.09)):
        if 0.30 < x < 0.70:
            continue
        m, _ = fig(x, 0.42, 0.18, 1 if x < 0.5 else -1, arm=90 if k % 2 else 20)
        fr = union(fr, m)
    cv.over('#6a3e20', fr * 0.35)
    door = rect(0.39, 0.06, 0.61, 0.80)
    cv.shape(rect(0.36, 0.03, 0.64, 0.80), '#b89458', bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
    cv.over(vgrad('#fff8e0', '#ffd890', 0.06, 0.8), door)
    cv.over('#e8c070', door * band(0.62, 0.80) * 0.4)
    cv.add('#fff0c0', poly([(0.39, 0.80), (0.61, 0.80), (0.82, 1.02), (0.18, 1.02)], soft=6) * 0.55)
    cv.glow(door, '#ffe8a0', 0.06, 0.6)
    # floor
    cv.over(vgrad('#c8a870', '#7a5e3a', 0.80, 1.0), band(0.80, 1.05))
    cv.add('#fff0c0', poly([(0.39, 0.80), (0.61, 0.80), (0.82, 1.02), (0.18, 1.02)], soft=6) * 0.35)
    # columns
    cols = [0.10, 0.90] if not WIDE else [-0.17, 0.10, 0.90, 1.17]
    for x in cols:
        egypt_column(cv, x, 0.86, 0.12 if abs(x - 0.5) < 0.5 else 0.08, 0.13)
    # scribes of both courts (splash: more of them)
    if WIDE:
        for (x, d, c, hat, hc) in ((-0.06, 1, '#f2ecdc', 'hair', '#1a1210'), (0.02, 1, '#f2ecdc', 'hair', '#1a1210'),
                                   (0.98, -1, '#7a3a2a', 'skull', '#3a2a20'), (1.07, -1, '#8a4a2a', 'skull', '#3a2a20')):
            scribe_sit(cv, x, 0.95, 0.26, d, c, '#a8683c' if d > 0 else '#c89068', hat, hc, '#f2e6c0' if d > 0 else '#c89058')
    # the two kings
    PS = '#a8683c'
    o1 = man(cv, 0.31, 0.985, 0.68, d=1, cloth='#f4efe0', skin=PS, hat='khepresh', hatc='#2b4cc4', robe=0.04, hand=(0.495, 0.565),
             hand2=(0.24, 0.66), sleeve=PS, robec='#f4efe0')
    cv.shape(ell(0.312, 0.505, 0.075, 0.035) * band(0.48, 2), '#f2c43a', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
    cv.over('#2a5ac8', arc(0.312, 0.49, 0.06, 0.03, 20, 160, 0.008) * 0.9)
    cv.shape(rect(0.245, 0.67, 0.375, 0.69), '#e8b830', bevel=0.004, gloss=0.6, shadow=0.1, outline=0.4)
    cv.shape(poly([(0.29, 0.69), (0.33, 0.69), (0.34, 0.86), (0.28, 0.86)]), '#e8b830', bevel=0.004, gloss=0.5, shadow=0.1, outline=0.4)
    o2 = man(cv, 0.69, 0.985, 0.68, d=-1, cloth='#9a2a26', skin='#d0a07a', hat='hittite', hatc='#3a2a5a', robe=0.0, hand=(0.505, 0.565),
             hand2=(0.76, 0.66))
    cv.over('#f2c43a', ells([(0.69 + 0.11 * t - 0.055, 0.975, 0.006, 0.01) for t in np.linspace(0, 1, 9)]) * 0.9)
    cv.over('#5a1414', lines([[(0.64, 0.52), (0.74, 0.72)]], 0.02) * o2['body'] * 0.6)
    cv.shape(ell(0.50, 0.565, 0.03, 0.024), '#b8783c', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.55)
    # the low table with the silver tablet
    cv.shape(rect(0.36, 0.72, 0.64, 0.75), '#6a3e1c', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(union(rect(0.38, 0.75, 0.40, 0.86), rect(0.60, 0.75, 0.62, 0.86)), '#5a3418', bevel=0.004, shadow=0.3, outline=0.55)
    tb = poly([(0.42, 0.665), (0.58, 0.665), (0.60, 0.725), (0.40, 0.725)])
    cv.shape(tb, agrad('#ffffff', '#8a96a6', 60), bevel=0.01, gloss=0.8, shadow=0.45, outline=0.65, grad=0)
    wedges(cv, tb, 0.42, 0.58, 0.68, 0.715, 0.014, 0.008, '#4a5462', 0.7)
    cv.shape(ell(0.50, 0.695, 0.018, 0.012), '#f2c43a', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    glint(cv, 0.565, 0.67, mw(0.045, 0.03), '#ffffff', 0.95)
    return fin(cv, 'gold', 'gold')


@reg
def hz_twelve_tables():
    cv = Canvas(7332)
    cv.fill(vgrad('#5a8cc8', '#f8d8a8', 0.0, 0.24))
    n = noise(cv.rng, 5, 3)
    cv.over('#fff2dc', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * band(-1, 0.2))
    sx_ = 0.86 if not WIDE else -0.12
    cv.add('#ffd890', rmask(sx_, 0.10, 0.25) ** 2 * 0.7)
    cv.over('#fff6dc', ell(sx_, 0.10, 0.035, soft=1.5))
    if WIDE:
        # an early temple with wide eaves on the hill beyond the wall
        for x in (1.02, 1.08, 1.14, 1.20):
            cv.shape(rect(x - 0.012, 0.085, x + 0.012, 0.19), '#e8d8b8', bevel=0.006, shadow=0.2, outline=0.5)
        cv.shape(rect(0.98, 0.075, 1.24, 0.09), '#c8a878', bevel=0.004, shadow=0.2, outline=0.5)
        cv.shape(poly([(0.96, 0.08), (1.11, 0.02), (1.26, 0.08)]), '#b8603a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    ST = '#d8c09a'
    wall = rect(XMIN - 0.1, 0.19, XMAX + 0.1, 0.72)
    cv.shape(wall, vgrad(lighten(ST, 0.1), darken(ST, 0.15), 0.19, 0.72), bevel=0.01, gloss=0.1, shadow=0.35, outline=0.55, grad=0)
    bricks(cv, wall, XMIN - 0.1, XMAX + 0.1, 0.19, 0.72, 0.18, 0.075, '#9a8460', 0.5, 0.004)
    tex(cv, wall, 9, 0.2)
    cv.shape(rect(XMIN - 0.1, 0.175, XMAX + 0.1, 0.205), lighten(ST, 0.15), bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    # warm morning light raking the wall
    cv.add('#ffd8a0', wall * hgrad('#000000', '#ffffff', 0.0, 1.0)[..., 0] * 0.22)
    # twelve bronze tablets in two rows of six
    tw, th, gap = 0.108, 0.145, 0.022
    x0 = 0.5 - (6 * tw + 5 * gap) / 2
    for r_ in range(2):
        for c_ in range(6):
            x, y = x0 + c_ * (tw + gap), 0.29 + r_ * (th + 0.03)
            m = rect(x, y, x + tw, y + th)
            cv.shape(m, agrad('#f0c070', '#8a5420', 55), bevel=0.01, gloss=0.6, shadow=0.45, outline=0.65, grad=0)
            wm = writing(cv, x + 0.014, y + 0.022, x + tw - 0.014, y + th - 0.022, 6, '#4a2a10', mw(0.0075, 0.005), 0.8, seg=(0.02, 0.05),
                         gap=0.008, wig=0.0015)
            engrave(cv, wm, 0.3)
            cv.over('#5a3410', ells([(x + 0.01, y + 0.01, 0.005, 0.005), (x + tw - 0.01, y + 0.01, 0.005, 0.005),
                                     (x + 0.01, y + th - 0.01, 0.005, 0.005), (x + tw - 0.01, y + th - 0.01, 0.005, 0.005)]) * 0.8)
            if (r_ + c_) % 3 == 0:
                glint(cv, x + tw * 0.25, y + th * 0.2, mw(0.022, 0.016), '#fff4d0', 0.7)
    # paving
    cv.over(vgrad('#c8b08a', '#8a7454', 0.72, 1.0), band(0.72, 1.05))
    cv.over('#7a6448', lines([[(XMIN, y), (XMAX, y)] for y in (0.78, 0.86, 0.95)], 0.004) * 0.5)
    # citizens reading; father pointing the tablets out to his son
    if WIDE:
        # the speakers' platform at the left with a speaker on it; more readers at the right
        cv.shape(rect(-0.27, 0.76, -0.02, 0.92), vgrad('#d8c4a0', '#9a8462', 0.76, 0.92), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6, grad=0)
        cv.shape(rect(-0.28, 0.745, -0.01, 0.77), '#e0ceaa', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.55)
        for i in range(3):
            cv.shape(rect(-0.02, 0.80 + 0.04 * i, 0.02 + 0.03 * i, 0.84 + 0.04 * i), '#c8b48e', bevel=0.005, shadow=0.2, outline=0.5)
        man(cv, -0.15, 0.75, 0.36, d=1, cloth='#ece4d0', skin='#c8906a', hat='hair', hairc='#8a8078', robe=0.04, hand=(-0.06, 0.45),
            sash='#dcd4c0')
        for (x, d, c) in ((1.08, -1, '#e8e0cc'), (1.18, -1, '#d8ccb0')):
            man(cv, x, 0.97, 0.40, d=d, cloth=c, skin='#c8906a', hat='hair', hairc='#2a1a10', robe=0.04, hand=(x + d * 0.08, 0.66))
    man(cv, 0.74, 0.975, 0.42, d=-1, cloth='#e8e0cc', skin='#d0a07a', hat='hair', hairc='#5a4a3a', robe=0.04, hand2=(0.79, 0.74))
    man(cv, 0.86, 0.975, 0.40, d=-1, cloth='#d8ccb0', skin='#b88058', hat='hair', hairc='#1a1210', robe=0.05, hand=(0.80, 0.70))
    o = man(cv, 0.42, 0.985, 0.48, d=-1, cloth='#f4f0e4', skin='#c8906a', hat='hair', hairc='#2a1a10', robe=0.03, hand=(0.30, 0.56),
            sash='#e0d8c4')
    man(cv, 0.27, 0.985, 0.25, d=1, cloth='#e8dcc0', skin='#d8a882', hat='curls', hairc='#4a2a14', robe=0.2, hand=(0.30, 0.86))
    return fin(cv, 'gold', 'gold')


def _persp(vx, vy, k):
    return lambda X_, Y_, z: (vx + X_ * k / z, vy + Y_ * k / z)


@reg
def hz_westminster_hall():
    cv = Canvas(7333)
    vx, vy, k = 0.5, 0.47, 0.40
    P = _persp(vx, vy, k)
    ZN, ZF = mw(0.62, 0.40), 7.0
    FL, EV, RG = 1.0, -0.62, -1.55
    # roof (dark oak) and walls (grey stone) and floor
    cv.fill('#1e120a')
    roofL = poly([P(-1, EV, ZN), P(0, RG, ZN), P(0, RG, ZF), P(-1, EV, ZF)])
    roofR = poly([P(1, EV, ZN), P(0, RG, ZN), P(0, RG, ZF), P(1, EV, ZF)])
    cv.over(vgrad('#2a1a10', '#4a3020', 0.0, vy), union(roofL, roofR))
    wallL = poly([P(-1, FL, ZN), P(-1, EV, ZN), P(-1, EV, ZF), P(-1, FL, ZF)])
    wallR = poly([P(1, FL, ZN), P(1, EV, ZN), P(1, EV, ZF), P(1, FL, ZF)])
    depth = np.clip((np.abs(XN - vx) - 0.0) / 0.6, 0, 1)
    cv.over(np.clip(C('#a8a090') * (0.55 + 0.35 * (1 - depth))[..., None], 0, 1), union(wallL, wallR))
    floor = poly([P(-1, FL, ZN), P(1, FL, ZN), P(1, FL, ZF), P(-1, FL, ZF)])
    cv.over(vgrad('#8a8070', '#5a5448', vy, 1.0), floor)
    # stone courses on the walls, flagstones on the floor
    cl = []
    for Y_ in np.linspace(EV, FL, 9)[1:-1]:
        for sg in (-1, 1):
            cl.append([P(sg, Y_, ZN), P(sg, Y_, ZF)])
    for z in np.arange(ZN + 0.3, ZF, 0.6):
        cl.append([P(-1, FL, z), P(1, FL, z)])
    for X_ in np.linspace(-1, 1, 9):
        cl.append([P(X_, FL, ZN), P(X_, FL, ZF)])
    cv.mul(lines(cl, 0.003) * union(wallL, wallR, floor), 0.25)
    # end wall and the great window
    endw = poly([P(-1, FL, ZF), P(-1, EV, ZF), P(0, RG, ZF), P(1, EV, ZF), P(1, FL, ZF)])
    cv.over('#9a9282', endw)
    wpts = [P(-0.55, 0.05, ZF)] + [P(-0.55 * math.cos(t), -0.35 - 0.95 * math.sin(t) ** 0.8, ZF) for t in np.linspace(0, math.pi, 16)] + [P(0.55, 0.05, ZF)]
    winm = poly(wpts)
    cv.glow(winm, '#fff4d8', 0.12, 0.9)
    cv.over('#fffaf0', winm)
    tr_ = []
    for X_ in (-0.33, -0.11, 0.11, 0.33):
        tr_.append([P(X_, 0.05, ZF), P(X_, -0.9, ZF)])
    for Y_ in (-0.2, -0.5):
        tr_.append([P(-0.55, Y_, ZF), P(0.55, Y_, ZF)])
    cv.over('#8a8478', lines(tr_, 0.004) * winm * 0.9)
    # daylight down the hall
    cv.add('#fff0d0', poly([P(-0.5, FL, ZF), P(0.5, FL, ZF), P(0.9, FL, ZN), P(-0.9, FL, ZN)], soft=10) * 0.25)
    cv.add('#fff0d0', rmask(vx, vy - 0.03, 0.45) ** 2 * 0.3)
    # clerestory windows along the walls
    wins = []
    for z in np.arange(ZN + 0.5, ZF, 0.8):
        for sg in (-1, 1):
            wins.append([P(sg, -0.15, z), P(sg, -0.15, z + 0.25), P(sg, -0.45, z + 0.25), P(sg, -0.45, z)])
    cv.over('#f0ead8', polys(wins) * 0.75)
    # the courts along the left wall: partitions, scarlet judges, black-gowned lawyers
    for (z0, z1) in ((1.0, 1.7), (2.1, 2.8), (3.2, 3.9)):
        if z0 < ZN:
            continue
        zm = (z0 + z1) / 2
        s_ = 0.62 * k / zm
        for (jx, d) in ((-0.88, 1), (-0.72, 1)):
            x, b = P(jx, 0.55, zm)
            KP.stand(cv, x, b, s_, '#b8201e', robe=True, front=True, skin='#e0b090' if jx < -0.8 else '#d0a07c', kind='fullwig', hatc='#ece7da', trim='#f2ede2', d=1)
        cv.shape(polys([[P(-1, 0.55, z0), P(-0.55, 0.55, z0), P(-0.55, FL, z0), P(-1, FL, z0)]]), '#6a3e1c', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
        cv.shape(polys([[P(-0.55, 0.55, z0), P(-0.55, 0.55, z1), P(-0.55, FL, z1), P(-0.55, FL, z0)]]), '#4a2a12', bevel=0.003, gloss=0.2, shadow=0, outline=0.45)
        for lx in (-0.42, -0.30):
            x, b = P(lx, FL, zm - 0.2)
            KP.stand(cv, x, b, 0.75 * k / (zm - 0.2), '#22222a', robe=True, skin='#d8a882', kind='wig', hatc='#e4ded0', la=((-0.21, 0.60), (-0.20, 0.72)) if lx < -0.35 else None)
    # crowd of petitioners on the floor
    crowd = []
    for i in range(mw(14, 26)):
        X_ = -0.2 + 1.1 * cv.rng.random()
        z = ZN + 0.5 + (ZF - ZN - 1.5) * cv.rng.random() ** 1.3
        crowd.append((z, X_))
    for (z, X_) in sorted(crowd, reverse=True):
        x, b = P(X_, FL, z)
        c = ['#3a3028', '#5a3a2a', '#2a2a32', '#6a5a3a', '#141418', '#4a2a2a'][int(cv.rng.integers(0, 6))]
        broad = cv.rng.random() < 0.4
        sk, hc, wear = KP.who(X_, int(10 * z))
        KP.street(cv, x, b, 0.74 * k / z, KP.vary(c, int(100 * z), 0.06), hat='broad' if broad else 'long' if wear != 'hair' else 'hair', hatc='#1c1a18' if broad else None, skin=sk if KP.lum(sk) > 0.5 else '#d8a882',
                  hairc=hc if KP.lum(sk) > 0.5 else None, front=int(abs(X_) * 1000) % 3 == 0, d=1 if X_ < 0.3 else -1)
    # the hammerbeam trusses, far to near
    for z in sorted(np.arange(ZN + 0.25, ZF - 0.1, 0.55), reverse=True):
        w = 0.07 * k / z
        segs = []
        for sg in (-1, 1):
            segs += [[P(sg * 1.0, -0.05, z), P(sg * 1.0, EV, z)],
                     [P(sg * 1.0, EV, z), P(sg * 0.68, EV, z)],
                     [P(sg * 0.68, EV, z), P(sg * 0.68, EV - 0.33, z)],
                     [P(sg * 1.0, EV, z), P(0, RG, z)]]
            segs.append([P(sg * 1.0, -0.05, z), P(sg * 0.93, -0.38, z), P(sg * 0.80, EV + 0.02, z), P(sg * 0.68, EV + 0.01, z)])
            segs.append([P(sg * 0.68, EV - 0.33, z), P(sg * 0.55, EV - 0.62, z), P(sg * 0.30, RG + 0.38, z), P(0, RG + 0.33, z)])
        segs.append([P(-0.35, RG + 0.38, z), P(0.35, RG + 0.38, z)])
        tm = lines(segs, w)
        lum = 0.35 + 0.65 * min(1.0, z / ZF * 1.3)
        cv.shape(tm, mix('#3a2412', '#7a5a3a', 1 - lum + 0.3), bevel=w * 0.4, gloss=0.25, shadow=0.35, outline=0.6, ow=0.006)
        # carved angels on the hammer-beam ends
        for sg in (-1, 1):
            ax, ay = P(sg * 0.68, EV + 0.06, z)
            r = 0.05 * k / z
            ang = union(ell(ax, ay + r * 0.8, r * 0.45, r * 0.9), ell(ax, ay - r * 0.1, r * 0.4),
                        poly([(ax, ay + r * 0.2), (ax - sg * r * 1.6, ay - r * 0.6), (ax - sg * r * 1.2, ay + r * 1.1)]))
            cv.shape(ang, '#c8a060', bevel=r * 0.3, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    return fin(cv, 'gold', 'gold')


def panelling(cv, x0, x1, y0, y1, pw, ph, base='#3a2414'):
    m = rect(x0, y0, x1, y1)
    cv.over(base, m)
    pr = []
    for x in np.arange(x0, x1, pw):
        for y in np.arange(y0, y1 - ph * 0.5, ph):
            pr.append((x + pw * 0.14, y + ph * 0.12, x + pw * 0.86, y + ph * 0.88))
    pm = rects(pr)
    cv.shape(pm * m, lighten(base, 0.12), bevel=0.012, depth=-1.0, gloss=0.25, shadow=0, outline=0.35)
    inner = rects([(a + pw * 0.1, b + ph * 0.1, c - pw * 0.1, d - ph * 0.1) for (a, b, c, d) in pr])
    cv.shape(inner * m, darken(base, 0.1), bevel=0.01, gloss=0.3, shadow=0, outline=0.25)


@reg
def hz_munster_hall_of_peace():
    cv = Canvas(7334)
    panelling(cv, XMIN - 0.1, XMAX + 0.1, -0.1, 0.80, 0.15, 0.22, '#3e2614')
    cv.shape(rect(XMIN - 0.1, -0.05, XMAX + 0.1, 0.05), '#2a180c', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.5)
    # window light falling across from the left
    if WIDE:
        cv.shape(rect(-0.24, 0.08, -0.08, 0.46), '#fff6dc', bevel=0.006, shadow=0.3, outline=0.55)
        cv.over('#8a7a5a', lines([[(-0.16, 0.08), (-0.16, 0.46)], [(-0.24, 0.27), (-0.08, 0.27)]] +
                                 [[(-0.24 + 0.032 * i, 0.08), (-0.24 + 0.032 * i + 0.1, 0.46)] for i in range(-3, 6)], 0.003) * rect(-0.24, 0.08, -0.08, 0.46) * 0.5)
    cv.add('#ffe8b0', poly([(XMIN - 0.1, 0.0), (0.25, 0.0), (1.1, 0.95), (0.2, 1.0)], soft=12) * 0.3)
    # chandelier
    cv.shape(line([(0.5, 0.0), (0.5, 0.12)], 0.006), '#c8a050', bevel=0, shadow=0, outline=0.3)
    cv.shape(union(ell(0.5, 0.14, 0.02, 0.03), arc(0.5, 0.13, 0.09, 0.04, 0, 180, 0.008)), '#d8b060', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    for x in (0.41, 0.59, 0.5):
        cv.glow(ell(x, 0.115 if x != 0.5 else 0.10, 0.008), '#ffd880', 0.02, 0.9)
    # two groups of envoys raising their right hands
    G1 = [(0.27, 0.62, 'broad', '#c8906a', '#2a1a10'), (0.39, 0.66, 'long', '#d8a882', '#5a3a1a'), (0.15, 0.58, 'long', '#e0b090', '#3a2414')]
    G2 = [(0.63, 0.66, 'long', '#d0a07a', '#7a5a3a'), (0.75, 0.62, 'broad', '#c8906a', '#1a1210'), (0.87, 0.58, 'long', '#e0b090', '#2a1a10')]
    if WIDE:
        G1 = [(-0.05, 0.56, 'broad', '#d8a882', '#3a2414'), (0.04, 0.56, 'long', '#c8906a', '#1a1210')] + G1
        G2 = G2 + [(0.97, 0.56, 'long', '#d8a882', '#5a3a1a'), (1.07, 0.56, 'broad', '#c8906a', '#2a1a10'), (1.17, 0.54, 'long', '#e0b090', '#3a2414')]
    order = sorted(G1 + G2, key=lambda t: t[1])
    for (x, s_, hat, sk, hc) in order:
        d = 1 if x < 0.5 else -1
        hy = 0.985 - s_ * 0.885
        raise_ = (x + d * s_ * 0.16, hy - s_ * 0.06)
        man(cv, x, 0.985, s_, d=d, cloth='#16141a', skin=sk, hat=hat, hatc='#101012', hairc=hc, robe=0.08, collar='#f6f4ee', hand=raise_,
            hand2=(x + d * s_ * 0.12, 0.985 - s_ * 0.38))
    # the long table with its red cloth, documents and seals
    cv.shape(rect(XMIN - 0.1, 0.705, XMAX + 0.1, 0.74), '#b0222a', bevel=0.01, gloss=0.3, shadow=0.5, outline=0.6)
    cl = rect(XMIN - 0.1, 0.735, XMAX + 0.1, 1.05)
    cv.shape(cl, vgrad('#a81e24', '#5a0c10', 0.735, 1.0), bevel=0.01, gloss=0.2, shadow=0.1, outline=0.5, grad=0)
    cv.mul(lines([[(x, 0.75), (x + 0.01, 1.05)] for x in np.arange(XMIN, XMAX, 0.07)], 0.01) * cl, 0.18)
    q = ((0.40, 0.675), (0.60, 0.675), (0.63, 0.725), (0.37, 0.725))
    cv.shape(poly(list(q)), '#f6f0dc', bevel=0.006, gloss=0.2, shadow=0.45, outline=0.6)
    writing_quad(cv, q, 4, '#4a3a2a', mw(0.006, 0.004), 0.7, seg=(0.15, 0.4), gap=0.05)
    for (x, y) in ((0.46, 0.745), (0.54, 0.745)):
        cv.shape(line([(x, 0.725), (x, y + 0.02)], 0.008), '#e8d8b0', bevel=0.003, shadow=0.2, outline=0.5)
        cv.shape(ell(x, y + 0.035, 0.022), '#c41e1e', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    for (x, a) in ((0.20, 8), (0.80, -6)):
        cv.shape(rr(x, 0.70, 0.12, 0.04, a, 0.004), '#efe6cc', bevel=0.005, gloss=0.2, shadow=0.4, outline=0.55)
    cv.shape(rr(0.29, 0.69, 0.035, 0.05, 0, 0.004), '#2a2a2a', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.55)
    cv.shape(line([(0.295, 0.67), (0.31, 0.60)], 0.005), '#f4f4f0', bevel=0, shadow=0.2, outline=0.4)
    return fin(cv, 'gold', 'gold')


def tudor_tower(cv, cx, top, base, w, col='#a8483a', stone='#e8dcc4'):
    m = rect(cx - w / 2, top, cx + w / 2, base)
    cv.shape(m, hgrad(lighten(col, 0.12), darken(col, 0.3), cx - w / 2, cx + w / 2), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6, grad=0)
    # diaper pattern of dark headers
    dm = []
    for i, y in enumerate(np.arange(top + 0.04, base - 0.04, 0.05)):
        for x in np.arange(cx - w / 2 + (0.025 if i % 2 else 0.0), cx + w / 2, 0.05):
            dm.append([(x, y - 0.018), (x + 0.012, y), (x, y + 0.018), (x - 0.012, y)])
    cv.mul(polys(dm) * m, 0.25)
    n = 3
    tw = w / n
    cren = rects([(cx - w / 2 + tw * i + tw * 0.15, top - 0.03, cx - w / 2 + tw * i + tw * 0.85, top + 0.004) for i in range(n)])
    cv.shape(cren, col, bevel=0.006, shadow=0.15, outline=0.55)
    cv.shape(rect(cx - w / 2 - 0.008, top, cx + w / 2 + 0.008, top + 0.018), stone, bevel=0.005, shadow=0.15, outline=0.5)
    for y in np.arange(top + 0.08, base - 0.12, 0.15):
        cv.shape(rect(cx - w * 0.16, y, cx + w * 0.16, y + 0.07), '#2a3440', bevel=0.004, depth=-1, shadow=0, outline=0.4)
        cv.shape(rect(cx - w * 0.2, y + 0.07, cx + w * 0.2, y + 0.08), stone, bevel=0.003, shadow=0.15, outline=0.4)


@reg
def hz_inns_of_court():
    cv = Canvas(7335)
    K.sky(cv, 'day', horizon=0.80, clouds=0.5)
    cv.over('#d8dce4', band(0.0, 0.8) * 0.3)
    # the dome beyond
    dx = 0.90 if not WIDE else 1.02
    cv.shape(rect(dx - 0.07, 0.40, dx + 0.07, 0.56), '#b8bcc4', bevel=0.008, shadow=0.2, outline=0.5)
    cv.shape(ell(dx, 0.40, 0.075, 0.08) * band(-1, 0.40), '#9aa2ac', bevel=0.02, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(rect(dx - 0.01, 0.27, dx + 0.01, 0.33), '#c8ccd4', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(ell(dx, 0.265, 0.012), '#e0c060', bevel=0.004, shadow=0, outline=0.4)
    if WIDE:
        # the great hall with tall mullioned windows
        cv.shape(rect(0.86, 0.36, 1.32, 0.80), '#a8483a', bevel=0.012, gloss=0.15, shadow=0.4, outline=0.6)
        cv.shape(poly([(0.84, 0.37), (1.0, 0.24), (1.34, 0.24), (1.34, 0.37)]), '#5a5450', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.6)
        for x in (0.92, 1.04, 1.16, 1.28):
            cv.shape(union(rect(x - 0.03, 0.44, x + 0.03, 0.70), ell(x, 0.44, 0.03)), '#e8dcc4', bevel=0.005, shadow=0.2, outline=0.5)
            cv.shape(union(rect(x - 0.022, 0.45, x + 0.022, 0.69), ell(x, 0.45, 0.022)), '#3a4a58', bevel=0.003, depth=-1, shadow=0, outline=0.3)
            cv.over('#e8dcc4', lines([[(x, 0.43), (x, 0.69)], [(x - 0.022, 0.56), (x + 0.022, 0.56)]], 0.005))
    # gatehouse: two towers and the gate between
    BR = '#a8483a'
    STN = '#e8dcc4'
    gx = 0.55
    cv.shape(rect(gx - 0.13, 0.36, gx + 0.13, 0.82), hgrad(lighten(BR, 0.08), darken(BR, 0.2), gx - 0.13, gx + 0.13), bevel=0.012, gloss=0.15, shadow=0.4, outline=0.6, grad=0)
    cren = rects([(gx - 0.13 + 0.052 * i + 0.008, 0.33, gx - 0.13 + 0.052 * i + 0.044, 0.364) for i in range(5)])
    cv.shape(cren, BR, bevel=0.005, shadow=0.15, outline=0.55)
    cv.shape(rect(gx - 0.075, 0.42, gx + 0.075, 0.55), STN, bevel=0.006, shadow=0.25, outline=0.55)
    for x in (gx - 0.05, gx, gx + 0.05):
        cv.shape(rect(x - 0.019, 0.43, x + 0.019, 0.54), '#33404c', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.over(STN, rect(gx - 0.075, 0.48, gx + 0.075, 0.488) * 0.95)
    arch_ = union(rect(gx - 0.065, 0.65, gx + 0.065, 0.82), ell(gx, 0.65, 0.065, 0.05) * band(-1, 0.651))
    cv.shape(union(rect(gx - 0.08, 0.62, gx + 0.08, 0.82), ell(gx, 0.64, 0.08, 0.06)), STN, bevel=0.008, shadow=0.2, outline=0.55)
    cv.shape(arch_, vgrad('#6a3e1c', '#3a2010', 0.6, 0.82), bevel=0.006, gloss=0.2, shadow=0, outline=0.5, grad=0)
    cv.over('#2a160a', union(rect(gx - 0.003, 0.60, gx + 0.003, 0.82), *[rect(gx - 0.065, y, gx + 0.065, y + 0.004) for y in (0.69, 0.75)]) * arch_ * 0.6)
    for x in (gx - 0.19, gx + 0.19):
        tudor_tower(cv, x, 0.27, 0.82, 0.13, BR, STN)
    # lawn, plane tree, gowned barristers and a student
    cv.over(vgrad('#6aa84a', '#3a6a2a', 0.82, 1.0), band(0.82, 1.05))
    cv.over('#d8d0b8', poly([(gx - 0.06, 0.82), (gx + 0.06, 0.82), (gx + 0.14, 1.02), (gx - 0.14, 1.02)]) * 0.9)
    K.tree(cv, 0.16 if not WIDE else 0.10, 0.88, 0.40, leaf='#4a8a3a', trunk='#8a7a6a')
    if WIDE:
        K.tree(cv, -0.14, 0.86, 0.42, leaf='#3f7a34', trunk='#8a7a6a')
        man(cv, 1.12, 0.97, 0.26, d=-1, cloth='#141418', skin='#d8a882', hat='hair', hairc='#3a2414', robe=0.0, collar='#f4f4f0')
    man(cv, 0.40, 0.975, 0.28, d=1, cloth='#141418', skin='#d8a882', hat='hair', hairc='#c8c0b0', robe=0.0, collar='#f4f4f0',
        hand=(0.46, 0.86))
    man(cv, 0.78, 0.975, 0.27, d=-1, cloth='#2a2a30', skin='#c8906a', hat='hair', hairc='#2a1a10', robe=0.0, collar='#f4f4f0')
    cv.shape(rr(0.735, 0.865, 0.035, 0.045, 10, 0.004), '#7a2a20', bevel=0.004, shadow=0.3, outline=0.5)
    return fin(cv, 'silver', 'silver')


@reg
def hz_peace_palace():
    cv = Canvas(7336)
    K.sky(cv, 'day', horizon=0.80, clouds=0.45)
    cv.over('#e8eef4', band(0.3, 0.8) * 0.25)
    BR = '#b0503c'
    STN = '#e6dcc8'
    RF = '#5a6270'
    x0, x1 = (0.30, 0.95) if not WIDE else (0.20, 1.12)
    # trees behind the wings (splash)
    if WIDE:
        for x in (-0.20, -0.08, 1.20):
            K.tree(cv, x, 0.82, 0.38, leaf='#3f7a3a', trunk='#5a4a3a')
    # main block
    body = rect(x0, 0.44, x1, 0.80)
    cv.shape(body, hgrad(lighten(BR, 0.08), darken(BR, 0.12), x0, x1), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6, grad=0)
    cv.over(STN, union(rect(x0, 0.56, x1, 0.575), rect(x0, 0.70, x1, 0.715), rect(x0, 0.44, x1, 0.46)) * 0.95)
    win = []
    for x in np.arange(x0 + 0.04, x1 - 0.03, 0.06):
        win += [(x, 0.48, x + 0.03, 0.55), (x, 0.60, x + 0.03, 0.69)]
    cv.shape(rects(win), '#3a4654', bevel=0.003, depth=-1, shadow=0, outline=0.35)
    cv.over(STN, rects([(a - 0.004, b - 0.008, c + 0.004, b) for (a, b, c, d) in win]) * 0.9)
    # arcade at the entrance
    ax = (x0 + x1) / 2 + 0.03
    cv.shape(rect(ax - 0.13, 0.66, ax + 0.13, 0.80), STN, bevel=0.008, shadow=0.3, outline=0.55)
    arcs = union(*[union(rect(ax - 0.11 + 0.055 * i, 0.70, ax - 0.07 + 0.055 * i, 0.80), ell(ax - 0.09 + 0.055 * i, 0.70, 0.02)) for i in range(5)])
    cv.shape(arcs, '#2a3038', bevel=0.004, depth=-1, shadow=0, outline=0.35)
    # steep slate roof with dormers
    roof = poly([(x0 - 0.01, 0.445), (x0 + 0.06, 0.30), (x1 - 0.06, 0.30), (x1 + 0.01, 0.445)])
    cv.shape(roof, vgrad('#7a8290', '#4a5260', 0.3, 0.45), bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6, grad=0)
    for x in np.arange(x0 + 0.10, x1 - 0.08, 0.10):
        cv.shape(rect(x - 0.018, 0.34, x + 0.018, 0.41), STN, bevel=0.004, shadow=0.2, outline=0.5)
        cv.shape(poly([(x - 0.026, 0.345), (x, 0.31), (x + 0.026, 0.345)]), RF, bevel=0.004, shadow=0, outline=0.5)
        cv.shape(rect(x - 0.01, 0.355, x + 0.01, 0.40), '#3a4654', bevel=0.002, depth=-1, shadow=0, outline=0.3)
    # smaller tower at the right corner
    tx2 = x1 - 0.05
    cv.shape(rect(tx2 - 0.045, 0.24, tx2 + 0.045, 0.80), BR, bevel=0.01, gloss=0.15, shadow=0.4, outline=0.6)
    cv.over(STN, union(rect(tx2 - 0.045, 0.40, tx2 + 0.045, 0.415), rect(tx2 - 0.045, 0.56, tx2 + 0.045, 0.575)) * 0.95)
    cv.shape(poly([(tx2 - 0.055, 0.245), (tx2, 0.14), (tx2 + 0.055, 0.245)]), RF, bevel=0.01, gloss=0.3, shadow=0.2, outline=0.6)
    cv.shape(rect(tx2 - 0.012, 0.29, tx2 + 0.012, 0.36), '#3a4654', bevel=0.002, depth=-1, shadow=0, outline=0.3)
    # the tall clock tower at the left corner
    tx = x0 + 0.04
    tw_ = 0.115
    cv.shape(rect(tx - tw_ / 2, 0.20, tx + tw_ / 2, 0.80), hgrad(lighten(BR, 0.12), darken(BR, 0.25), tx - tw_ / 2, tx + tw_ / 2), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6, grad=0)
    cv.over(STN, union(*[rect(tx - tw_ / 2, y, tx + tw_ / 2, y + 0.014) for y in (0.36, 0.50, 0.64)]) * 0.95)
    for y in (0.40, 0.54, 0.67):
        cv.shape(rect(tx - 0.015, y, tx + 0.015, y + 0.07), '#3a4654', bevel=0.003, depth=-1, shadow=0, outline=0.35)
    cv.shape(rect(tx - tw_ / 2 - 0.012, 0.19, tx + tw_ / 2 + 0.012, 0.215), STN, bevel=0.006, shadow=0.25, outline=0.55)
    cv.shape(ell(tx, 0.28, 0.042), '#f4f0e4', bevel=0.012, gloss=0.4, shadow=0.2, outline=0.65)
    ticks = lines([[(tx + 0.033 * math.cos(a), 0.28 + 0.033 * math.sin(a)), (tx + 0.04 * math.cos(a), 0.28 + 0.04 * math.sin(a))]
                   for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.004)
    cv.over('#2a2a2a', ticks * 0.8)
    cv.over('#1a1a1a', lines([[(tx, 0.28), (tx, 0.252)], [(tx, 0.28), (tx + 0.02, 0.29)]], mw(0.007, 0.005)))
    # belfry and spire
    cv.shape(rect(tx - 0.04, 0.13, tx + 0.04, 0.19), BR, bevel=0.008, gloss=0.15, shadow=0.3, outline=0.55)
    cv.shape(rects([(tx - 0.03, 0.14, tx - 0.008, 0.18), (tx + 0.008, 0.14, tx + 0.03, 0.18)]), '#2a3038', bevel=0.002, depth=-1, shadow=0, outline=0.3)
    cv.shape(poly([(tx - 0.05, 0.135), (tx, 0.035 if not ICON else 0.055), (tx + 0.05, 0.135)]), RF, bevel=0.01, gloss=0.3, shadow=0.2, outline=0.6)
    cv.shape(rect(tx - 0.003, 0.0 if WIDE else 0.04, tx + 0.003, 0.07), '#e0c060', bevel=0, shadow=0, outline=0.3)
    # lawn, fountain (splash), wrought-iron fence and gates
    cv.over(vgrad('#6aa84a', '#3a6a2a', 0.80, 1.0), band(0.80, 1.05))
    cv.over('#d8d0b8', poly([(ax - 0.05, 0.80), (ax + 0.05, 0.80), (ax + 0.12, 1.02), (ax - 0.12, 1.02)]) * 0.9)
    if WIDE:
        cv.shape(ell(-0.05, 0.90, 0.12, 0.03), '#b8bcc0', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.55)
        cv.shape(ell(-0.05, 0.895, 0.10, 0.022), '#6aa8d0', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
        cv.over('#e8f6ff', ells([(-0.05 + 0.01 * k, 0.86 - 0.02 * abs(k), 0.006, 0.02) for k in range(-3, 4)]) * 0.8)
        for (x, c, h) in ((1.02, '#2a2a30', 'bowler'), (1.08, '#6a2a3a', 'hair')):
            man(cv, x, 0.96, 0.17, d=-1, cloth=c, skin='#d8a882', hat=h, hatc='#1a1a1e', hairc='#3a2414', robe=0.0)
    fence = []
    for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.022):
        if abs(x - ax) < 0.09:
            continue
        fence.append([(x, 0.86), (x, 0.95)])
    fence += [[(XMIN - 0.1, 0.875), (ax - 0.09, 0.875)], [(ax + 0.09, 0.875), (XMAX + 0.1, 0.875)],
              [(XMIN - 0.1, 0.94), (ax - 0.09, 0.94)], [(ax + 0.09, 0.94), (XMAX + 0.1, 0.94)]]
    fm = lines(fence, mw(0.007, 0.005))
    cv.shape(fm, '#1a1c20', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.4, ow=0.004)
    cv.over('#e0b840', ells([(x, 0.858, 0.004, 0.006) for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.022) if abs(x - ax) >= 0.09]) * 0.9)
    gate = union(*[sub(ell(ax + sg * 0.045, 0.84, 0.042, 0.06) * band(-1, 0.84), ell(ax + sg * 0.045, 0.84, 0.032, 0.05)) for sg in (-1, 1)],
                 lines([[(ax + sg * 0.045 + o, 0.84), (ax + sg * 0.045 + o, 0.96)] for sg in (-1, 1) for o in (-0.03, -0.01, 0.01, 0.03)] +
                       [[(ax - 0.09, 0.90), (ax + 0.09, 0.90)], [(ax - 0.09, 0.96), (ax + 0.09, 0.96)]], mw(0.007, 0.005)),
                 rects([(ax - 0.10, 0.80, ax - 0.085, 0.97), (ax + 0.085, 0.80, ax + 0.10, 0.97)]))
    cv.shape(gate, '#1a1c20', bevel=0.004, gloss=0.5, shadow=0.35, outline=0.45, ow=0.004)
    cv.over('#e0b840', ells([(ax - 0.0925, 0.795, 0.012, 0.012), (ax + 0.0925, 0.795, 0.012, 0.012), (ax - 0.045, 0.775, 0.008, 0.008),
                             (ax + 0.045, 0.775, 0.008, 0.008)]))
    return fin(cv, 'gold', 'gold')


# ============================================================== render
TECH = [k for k in ICONS if k.startswith('hz_tech_')]
WONDERS = ['hz_treaty_of_kadesh', 'hz_twelve_tables', 'hz_westminster_hall', 'hz_munster_hall_of_peace', 'hz_inns_of_court', 'hz_peace_palace']


def _icon_sheets(keys, outdir, prefix='r7_tj_icon', per=15, cols=5):
    """Contact sheets of the 192 px previews (and the true 64 px icons beside them), at most `per` per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * 280 + 8, rows * 214 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * 280, 8 + (i // cols) * 214
            big = Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB')
            sh.paste(big, (x, y))
            small = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(small, (x + 198, y))
            sh.paste(small.resize((48, 48), Image.LANCZOS), (x + 206, y + 70))
            d.text((x, y + 194), k[3:33], fill=(220, 220, 220))
        p = os.path.join(outdir, '%s_%d.png' % (prefix, si // per + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from sheet import run
    keys = [k for k in sys.argv[1:] if k in ICONS] or None
    if MODE == 'splash':
        keys = [k for k in (keys or WONDERS) if k in WONDERS]
    errs = run('icons_r7_tj', 'r7_tj', keys=keys, procs=3 if MODE == 'splash' else 6)
    if MODE == 'icon':
        ok = [k for k in (keys or list(ICONS)) if k not in dict(errs)]
        for p in _icon_sheets(ok, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')):
            print(p)
    print('RENDER_DONE')
