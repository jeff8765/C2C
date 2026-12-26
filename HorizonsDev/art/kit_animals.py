"""kit_animals.py   large animals seen from the side, with real proportions (December 2026).

Every function takes (cv, x, base, h, d=1, ...): x = middle of the body, base = height of the ground, h = height at the shoulder (bison, musk ox: at the hump),
d = 1 looks to the right, -1 to the left.  They draw nothing from cv.rng and return the mask of the whole animal.

    horse(cv, x, base, h, d, col, mane, graze, shaggy, step)        bison(cv, x, base, h, d, dark, brown)
    muskox(cv, x, base, h, d, col, graze)                           deer(cv, x, base, h, d, col, head='high'/'low', antlers, reindeer)
    donkey(cv, x, base, h, d, col, load, step)
"""
import math
import numpy as np
from paint import *                                  # noqa: F401,F403
import kit_people as KP
import kit_scenery as KS

SCALE = KP.SCALE


def _frame(x, base, h, d):
    q = lambda u, v: (x + d * u * h, base - v * h)
    return q, lambda pts: [q(u, v) for u, v in pts]


def _leg(cv, Q, pts, w, h, col, hoof='#1e1814', ol=0.5, sh=0.12, bv=0.03, sock=None):
    """thigh or shoulder, knee, fetlock, sole; the hoof is cut from the end of the leg"""
    m = KP.tube(Q(pts), [k * h for k in w])
    cv.shape(m, col, bevel=bv * h, gloss=0.08, shadow=sh, outline=ol, ow=0.005)
    if sock is not None:
        cv.over(sock, m * KP.tube(Q(pts[-2:]), [1.5 * w[-1] * h] * 2) * 0.85)
    (x0, y0), (x1, y1) = Q(pts[-2:])
    f = KP.tube([(x0 + 0.62 * (x1 - x0), y0 + 0.62 * (y1 - y0)), (x1, y1)], [1.02 * w[-1] * h, 1.22 * w[-1] * h])
    cv.shape(f, hoof, bevel=0.012 * h, gloss=0.35, shadow=0.08, outline=ol, ow=0.004)
    return union(m, f)


def _hairs(cv, m, Q, h, col, seed, box, n, ang, L=0.09, w=0.012, a=0.55, spread=0.5):
    """short strokes of fur inside the mask m; box = (u0, v0, u1, v1), ang = direction (radians, 0 = forward, positive = down)"""
    if h * U * SCALE < 40:
        return
    r = np.random.default_rng(seed)
    u, v = r.uniform(box[0], box[2], n), r.uniform(box[1], box[3], n)
    t = ang + spread * r.normal(0, 0.6, n)
    ln = L * r.uniform(0.6, 1.3, n)
    lum = r.random(n)
    p0 = np.array(Q(list(zip(u, v))))
    p1 = np.array(Q(list(zip(u + ln * np.cos(t), v - ln * np.sin(t)))))
    at = lambda p: m[np.clip((p[:, 1] * U).astype(int), 0, H - 1), np.clip((X0 + p[:, 0] * U).astype(int), 0, W - 1)]
    ok = (at(p0) > 0.9) & (at(p1) > 0.9)
    p0, p1, lum = p0[ok], p1[ok], lum[ok]
    if not len(p0):
        return
    dv = p1 - p0
    cols = np.where((lum < 0.5)[:, None], C(darken(col, 0.38)), C(lighten(col, 0.24)))
    KS.dabs(cv, (p0[:, 0] + p1[:, 0]) / 2, (p0[:, 1] + p1[:, 1]) / 2, np.hypot(dv[:, 0], dv[:, 1]) / 2, 0.5 * w * h, np.arctan2(dv[:, 1], dv[:, 0]), cols, a)


def _eye(cv, q, u, v, h, r=0.020):
    cv.shape(ell(*q(u, v), r * h, 1.05 * r * h), '#0c0806', bevel=0.003, gloss=1.0, shadow=0, outline=0)
    cv.add('#ffffff', ell(*q(u - 0.3 * r, v + 0.4 * r), 0.34 * r * h) * 0.9)


def horse(cv, x, base, h, d=1, col='#c8b898', mane=None, graze=False, shaggy=False, step=0.0, hoof='#2a2420', socks=None, sh=0.35, ol=0.55, seed=1, ass=False):
    """A horse; shaggy = the stocky pony of the steppe in its winter coat, step 0..1 = walking, ass = a donkey (see donkey())"""
    q, Q = _frame(x, base, h, d)
    mane = mane if mane is not None else darken(col, 0.60)
    dk = darken(col, 0.30)
    fat = 1.22 if shaggy else 1.0
    cv.mul(blur(ell(x, base, 0.66 * h, 0.045 * h), 0.03 * h), 0.45 if sh else 0)
    allm = Z()
    k = 0.13 * step
    for pts, w in (([(-0.30, 0.60), (-0.40 + 0.3 * k, 0.31), (-0.36 + k, 0.10), (-0.33 + 1.2 * k, 0.0)], (0.20, 0.10, 0.062, 0.078)),
                   ([(0.26, 0.56), (0.25 - 0.5 * k, 0.29), (0.23 - k, 0.10), (0.25 - 1.3 * k, 0.0)], (0.15, 0.085, 0.060, 0.078))):
        allm = union(allm, _leg(cv, Q, pts, [w[0], w[1] * fat, w[2] * fat, w[3] * fat], h, dk, hoof, ol))
    tail = KP.tube(Q([(-0.52, 0.93), (-0.62, 0.80), (-0.65, 0.52), (-0.61, 0.20 if shaggy else 0.27)]), [0.07 * h, 0.12 * h * fat, 0.13 * h * fat, 0.03 * h])
    if ass:
        tail = union(KP.tube(Q([(-0.53, 0.92), (-0.61, 0.76), (-0.62, 0.50)]), [0.045 * h, 0.035 * h, 0.03 * h]), KP.tube(Q([(-0.62, 0.52), (-0.635, 0.38), (-0.61, 0.24)]), [0.035 * h, 0.075 * h, 0.02 * h]))
    cv.shape(tail, mane, bevel=0.035 * h, gloss=0.15, shadow=0.15, outline=ol, ow=0.005)
    if graze:
        body = [(-0.36, 1.01), (-0.50, 0.955), (-0.575, 0.82), (-0.55, 0.64), (-0.42, 0.53), (-0.20, 0.47 - 0.03 * (fat > 1)), (0.05, 0.43 - 0.04 * (fat > 1)), (0.28, 0.46), (0.45, 0.52), (0.58, 0.47),
                (0.70, 0.34), (0.86, 0.46), (0.80, 0.62), (0.62, 0.84), (0.44, 0.98), (0.28, 1.02), (0.08, 0.955), (-0.12, 0.945), (-0.26, 0.99)]
        hd = [(0.80, 0.58), (0.90, 0.53), (0.955, 0.40), (0.965, 0.18), (0.950, 0.055), (0.885, 0.025), (0.835, 0.06), (0.815, 0.16), (0.74, 0.28), (0.71, 0.42)]
        ear, eye, nos, mth = [(0.82, 0.56), (0.90, 0.66), (0.90, 0.54)], (0.885, 0.415), (0.920, 0.095), [(0.852, 0.075), (0.900, 0.072)]
        mn = [(0.84, 0.60), (0.70, 0.80), (0.48, 0.96), (0.28, 1.03)]
        fore = [(0.86, 0.57), (0.935, 0.46), (0.945, 0.33)]
    else:
        body = [(-0.36, 1.01), (-0.50, 0.955), (-0.575, 0.82), (-0.55, 0.64), (-0.42, 0.53), (-0.20, 0.47 - 0.03 * (fat > 1)), (0.05, 0.43 - 0.04 * (fat > 1)), (0.28, 0.45), (0.42, 0.52), (0.495, 0.66),
                (0.52, 0.80), (0.60, 0.96), (0.72, 1.12), (0.80, 1.26), (0.68, 1.40), (0.54, 1.32), (0.42, 1.16), (0.28, 1.03), (0.08, 0.955), (-0.12, 0.945), (-0.26, 0.99)]
        hd = [(0.62, 1.42), (0.72, 1.435), (0.82, 1.36), (0.96, 1.165), (1.005, 1.085), (0.985, 1.015), (0.915, 1.005), (0.845, 1.065), (0.755, 1.10), (0.68, 1.20)]
        ear, eye, nos, mth = [(0.61, 1.40), (0.635, 1.555), (0.70, 1.43)], (0.795, 1.295), (0.960, 1.085), [(0.930, 1.035), (0.985, 1.048)]
        mn = [(0.655, 1.445), (0.52, 1.33), (0.385, 1.15), (0.25, 1.025)]
        fore = [(0.665, 1.46), (0.755, 1.40), (0.805, 1.30)]
    if ass:                                                                                      # long ears
        u0, v0 = (ear[0][0] + ear[2][0]) / 2, (ear[0][1] + ear[2][1]) / 2
        ear = [(ear[0][0] - 0.01, ear[0][1]), (u0 - 0.10, v0 + 0.20), (u0 - 0.09, v0 + 0.33), (u0 + 0.015, v0 + 0.20), ear[2]]
    bm = KP.curve_m(Q(body), 6)
    ys = [p[1] for p in Q(body)]
    cv.shape(bm, vgrad(lighten(col, 0.10), darken(col, 0.24), min(ys), base - 0.45 * h), bevel=0.13 * h, depth=1.15, gloss=0.12, shadow=sh, outline=ol, ow=0.006)
    allm = union(allm, bm, tail)
    for pts, w, c in (([(-0.40, 0.72), (-0.475 - 0.4 * k, 0.32), (-0.455 - k, 0.10), (-0.43 - 1.1 * k, 0.0)], (0.31, 0.115, 0.066, 0.084), darken(col, 0.06)),
                      ([(0.355, 0.62), (0.365 + 0.7 * k, 0.29), (0.35 + 1.1 * k, 0.10), (0.372 + 1.4 * k, 0.0)], (0.21, 0.095, 0.064, 0.084), darken(col, 0.04))):
        allm = union(allm, _leg(cv, Q, pts, [w[0], w[1] * fat, w[2] * fat, w[3] * fat], h, c, hoof, 0.75 * ol, 0.05, 0.05, socks))
    # shoulder and haunch go over into the body without an edge
    top = KP.curve_m(Q([(-0.56, 0.80), (-0.40, 0.96), (-0.24, 0.80), (-0.26, 0.62), (-0.42, 0.56)]), 5)
    sho = KP.curve_m(Q([(0.20, 0.86), (0.34, 0.95), (0.47, 0.80), (0.45, 0.62), (0.32, 0.55), (0.22, 0.66)]), 5)
    cv.shape(blur(union(top, sho), 0.025 * h) * bm, vgrad(lighten(col, 0.08), darken(col, 0.10), base - 0.96 * h, base - 0.52 * h), bevel=0.10 * h, gloss=0.10, shadow=0, outline=0)
    KP.folds(cv, bm, [Q([(0.20, 0.96), (0.235, 0.78), (0.215, 0.58)]), Q([(-0.215, 0.92), (-0.225, 0.76), (-0.27, 0.58)]), Q([(0.52, 0.86), (0.47, 0.98), (0.38, 1.10)])], 0.05 * h, 0.24)
    hm = KP.curve_m(Q(hd), 6)
    em = lambda dx: (KP.curve_m(Q([(u + dx, v) for u, v in ear]), 4) if ass else poly(Q([(u + dx, v) for u, v in ear])))
    cv.shape(em(0.055), darken(col, 0.35), bevel=0.01 * h, shadow=0, outline=ol, ow=0.004)
    cv.shape(hm, vgrad(lighten(col, 0.10), darken(col, 0.14), min(p[1] for p in Q(hd)), max(p[1] for p in Q(hd))), bevel=0.055 * h, gloss=0.14, shadow=0.12, outline=ol, ow=0.005)
    cv.over(darken(col, 0.45) if not ass else lighten(col, 0.60), blur(KP.tube(Q([hd[4], hd[5]]), [0.10 * h, 0.09 * h]), 0.02 * h) * hm * 0.75)          # the dark muzzle
    cv.over(darken(col, 0.72), ell(*q(*nos), 0.017 * h, 0.021 * h) * 0.95)
    cv.over(darken(col, 0.70), KP.tube(Q(mth), [0.010 * h] * 2) * 0.8)
    KP.folds(cv, hm, [Q([((hd[9][0] + hd[0][0]) / 2 + 0.05, (hd[9][1] + hd[0][1]) / 2 - 0.03), ((hd[8][0] + eye[0]) / 2 + 0.02, (hd[8][1] + eye[1]) / 2 - 0.02), (hd[8][0], hd[8][1])])], 0.035 * h, 0.22)
    cv.shape(em(0.0), col, bevel=0.012 * h, gloss=0.1, shadow=0.1, outline=ol, ow=0.004)
    _eye(cv, q, eye[0], eye[1], h)
    if ass:
        mm = KP.tube(Q(mn), [0.05 * h, 0.075 * h, 0.075 * h, 0.03 * h])
        cv.over(lighten(col, 0.55), blur(KP.tube(Q([(-0.30, 0.50), (0.02, 0.455), (0.32, 0.49)]), [0.06 * h, 0.09 * h, 0.07 * h]), 0.02 * h) * bm * 0.7)
    else:
        mm = union(KP.tube(Q(mn), [0.07 * h, 0.13 * h * fat, 0.14 * h * fat, 0.05 * h]), KP.tube(Q(fore), [0.05 * h, 0.05 * h, 0.012 * h]))
    if shaggy:                                                                                   # the thick mane hangs down on this side
        n = len(mn) - 1
        mm = union(mm, *[KP.tube(Q([(mn[i][0] * (1 - t) + mn[i + 1][0] * t, mn[i][1] * (1 - t) + mn[i + 1][1] * t), (mn[i][0] * (1 - t) + mn[i + 1][0] * t + 0.05, mn[i][1] * (1 - t) + mn[i + 1][1] * t - 0.17 - 0.05 * ((i + j) % 2))]),
                                 [0.09 * h, 0.025 * h]) for i in range(n) for j, t in enumerate((0.15, 0.5, 0.85))])
    cv.shape(mm, mane, bevel=0.03 * h, gloss=0.18, shadow=0.12, outline=0.8 * ol, ow=0.004)
    allm = union(allm, hm, mm, em(0.0))
    if shaggy:
        _hairs(cv, bm, Q, h, col, seed, (-0.55, 0.40, 0.50, 0.98), 230, 1.9, 0.085, 0.010, 0.42)
    return allm


def donkey(cv, x, base, h, d=1, col='#8a7c6c', load=None, step=0.6, strap='#5a3e26', seed=1):
    """A donkey, with two bundles in the colour load tied over its back"""
    m = horse(cv, x, base, h, d, col, darken(col, 0.55), step=step, seed=seed, ass=True)
    if load is None:
        return m
    q, Q = _frame(x, base, h, d)
    pad = KP.curve_m(Q([(-0.32, 0.97), (-0.05, 1.03), (0.20, 1.02), (0.18, 0.72), (-0.06, 0.66), (-0.30, 0.72)]), 5)
    cv.shape(pad, '#a88a5a', bevel=0.03 * h, gloss=0.08, shadow=0.2, outline=0.5, ow=0.005)
    top = KP.curve_m(Q([(-0.27, 1.03), (-0.20, 1.20), (-0.04, 1.255), (0.12, 1.20), (0.17, 1.04), (0.04, 0.98), (-0.14, 0.98)]), 5)
    side = KP.curve_m(Q([(-0.29, 0.95), (-0.24, 1.06), (-0.05, 1.09), (0.13, 1.06), (0.18, 0.94), (0.16, 0.70), (0.02, 0.615), (-0.14, 0.615), (-0.28, 0.72)]), 5)
    cv.shape(top, darken(load, 0.15) if KP._one(load) else load, bevel=0.07 * h, gloss=0.15, shadow=0.15, outline=0.55, ow=0.005)
    cv.shape(side, load, bevel=0.09 * h, gloss=0.18, shadow=0.30, outline=0.55, ow=0.005)
    KP.folds(cv, side, [Q([(-0.20, 1.02), (-0.16, 0.85), (-0.20, 0.68)]), Q([(0.08, 1.02), (0.05, 0.85), (0.09, 0.68)])], 0.05 * h, 0.35)
    for u in (-0.13, 0.04):
        cv.shape(KP.tube(Q([(u, 1.235), (u - 0.005, 0.95), (u + 0.01, 0.62)]), [0.026 * h] * 3), strap, bevel=0.008 * h, gloss=0.1, shadow=0.15, outline=0.45, ow=0.004)
    return union(m, pad, top, side)


def bison(cv, x, base, h, d=1, dark='#33200f', brown='#6e4526', seed=1):
    """small hind quarters, shaggy shoulders, the head carried low"""
    q, Q = _frame(x, base, h, d)
    cv.mul(blur(ell(x + 0.02 * h, base, 0.78 * h, 0.05 * h), 0.03 * h), 0.45)
    far = darken(dark, 0.25)
    allm = Z()
    for pts in ([(-0.40, 0.50), (-0.36, 0.28), (-0.44, 0.13), (-0.41, 0.0)], [(0.20, 0.42), (0.17, 0.24), (0.18, 0.12), (0.17, 0.0)]):
        allm = union(allm, _leg(cv, Q, pts, (0.22, 0.13, 0.085, 0.10), h, far, '#120c08'))
    tl = union(KP.tube(Q([(-0.70, 0.63), (-0.83, 0.52), (-0.82, 0.32)]), [0.045 * h, 0.035 * h, 0.03 * h]), KP.tube(Q([(-0.82, 0.36), (-0.83, 0.26), (-0.80, 0.16)]), [0.04 * h, 0.075 * h, 0.02 * h]))
    cv.shape(tl, dark, bevel=0.015 * h, shadow=0.1, outline=0.5, ow=0.005)
    bm = KP.curve_m(Q([(-0.73, 0.56), (-0.66, 0.69), (-0.46, 0.75), (-0.18, 0.80), (0.08, 0.95), (0.28, 1.0), (0.48, 0.91), (0.60, 0.72), (0.60, 0.46), (0.44, 0.27), (0.10, 0.29), (-0.22, 0.35),
                       (-0.50, 0.33), (-0.70, 0.42)]), 6)
    cv.shape(bm, brown, bevel=0.15 * h, depth=1.2, gloss=0.08, shadow=0.35, outline=0.55, ow=0.007)
    _hairs(cv, bm, Q, h, brown, seed, (-0.70, 0.36, 0.10, 0.80), 120, 2.4, 0.06, 0.010, 0.35)
    for pts, w, c in (([(-0.58, 0.50), (-0.53, 0.29), (-0.62, 0.14), (-0.585, 0.0)], (0.26, 0.145, 0.095, 0.115), darken(brown, 0.25)),
                      ([(0.36, 0.42), (0.36, 0.25), (0.35, 0.12), (0.345, 0.0)], (0.26, 0.145, 0.095, 0.115), dark)):
        allm = union(allm, _leg(cv, Q, pts, w, h, c, '#120c08', 0.5, 0.15, 0.04))
    mane = KP.curve_m(Q([(-0.02, 0.90), (0.12, 0.97), (0.28, 1.015), (0.50, 0.92), (0.64, 0.74), (0.64, 0.44), (0.52, 0.17), (0.43, 0.24), (0.36, 0.13), (0.26, 0.24), (0.16, 0.20), (0.10, 0.36),
                         (0.00, 0.40), (0.02, 0.56), (-0.07, 0.66), (0.00, 0.78)]), 5)
    mc = mix(dark, brown, 0.35)
    cv.shape(mane, mc, bevel=0.09 * h, depth=1.1, gloss=0.08, shadow=0.15, outline=0.4, ow=0.006)
    KP.folds(cv, mane, [Q(p) for p in ([(0.10, 0.88), (0.04, 0.70), (0.10, 0.52)], [(0.24, 0.94), (0.18, 0.70), (0.24, 0.42)], [(0.38, 0.92), (0.33, 0.66), (0.38, 0.34)], [(0.50, 0.84), (0.46, 0.62), (0.50, 0.38)],
                                       [(0.17, 0.80), (0.12, 0.60), (0.17, 0.32)], [(0.31, 0.80), (0.27, 0.56), (0.31, 0.26)])], 0.05 * h, 0.42)
    _hairs(cv, mane, Q, h, mc, seed + 1, (-0.05, 0.22, 0.62, 0.98), 190, 1.75, 0.10, 0.013, 0.55)
    cv.shape(KP.tube(Q([(0.68, 0.36), (0.70, 0.20), (0.66, 0.06)]), [0.16 * h, 0.12 * h, 0.03 * h]), dark, bevel=0.03 * h, shadow=0.1, outline=0.45, ow=0.005)
    hm = KP.curve_m(Q([(0.52, 0.76), (0.66, 0.80), (0.79, 0.70), (0.87, 0.50), (0.90, 0.33), (0.84, 0.24), (0.74, 0.26), (0.62, 0.38), (0.53, 0.55)]), 6)
    cv.shape(hm, dark, bevel=0.08 * h, depth=1.2, gloss=0.15, shadow=0.25, outline=0.55, ow=0.006)
    wool = KP.curve_m(Q([(0.52, 0.82), (0.62, 0.89), (0.74, 0.84), (0.79, 0.71), (0.70, 0.66), (0.58, 0.68)]), 5)
    cv.shape(wool, mix(dark, brown, 0.2), bevel=0.04 * h, gloss=0.08, shadow=0.1, outline=0.4, ow=0.005)
    horn = KP.tube(Q([(0.60, 0.74), (0.55, 0.88), (0.63, 0.99)]), [0.085 * h, 0.06 * h, 0.015 * h])
    cv.shape(horn, '#e8dcc0', bevel=0.02 * h, gloss=0.5, shadow=0.15, outline=0.5, ow=0.005)
    _eye(cv, q, 0.745, 0.585, h)
    cv.over('#120a06', ell(*q(0.865, 0.345), 0.022 * h, 0.018 * h) * 0.9)
    return union(allm, tl, bm, mane, hm, wool, horn)


def muskox(cv, x, base, h, d=1, col='#4a3422', graze=False, seed=1):
    """the coat hangs almost to the ground, a pale saddle, the horns lie close to the head"""
    q, Q = _frame(x, base, h, d)
    cv.mul(blur(ell(x, base, 0.74 * h, 0.05 * h), 0.03 * h), 0.45)
    allm = Z()
    for u, c in ((-0.36, 0.30), (0.20, 0.30), (-0.50, 0.0), (0.34, 0.0)):
        allm = union(allm, _leg(cv, Q, [(u, 0.30), (u + 0.01, 0.16), (u, 0.07), (u + 0.01, 0.0)], (0.15, 0.11, 0.085, 0.105), h, darken('#d8ccb4', c), '#1e1814'))
    up = [(-0.70, 0.50), (-0.70, 0.70), (-0.58, 0.85), (-0.35, 0.905), (-0.08, 0.90), (0.16, 0.975), (0.34, 1.0), (0.52, 0.93), (0.64, 0.76), (0.66, 0.52)]
    lo = [(0.60, 0.26), (0.50, 0.13), (0.41, 0.21), (0.31, 0.10), (0.20, 0.19), (0.09, 0.09), (-0.03, 0.18), (-0.15, 0.09), (-0.26, 0.19), (-0.38, 0.11), (-0.48, 0.22), (-0.59, 0.15), (-0.66, 0.30)]
    bm = KP.curve_m(Q(up + lo), 5)
    cv.shape(bm, vgrad(lighten(col, 0.10), darken(col, 0.25), base - h, base - 0.1 * h), bevel=0.14 * h, depth=1.15, gloss=0.08, shadow=0.35, outline=0.55, ow=0.007)
    cv.over('#a58d68', blur(KP.curve_m(Q([(-0.34, 0.90), (-0.05, 0.89), (0.10, 0.93), (0.06, 0.76), (-0.12, 0.70), (-0.30, 0.76)]), 5), 0.03 * h) * bm * 0.85)
    KP.folds(cv, bm, [Q([(u, 0.62), (u - 0.03, 0.40), (u + 0.01, 0.16)]) for u in (-0.56, -0.42, -0.27, -0.12, 0.03, 0.18, 0.33, 0.47)], 0.055 * h, 0.40)
    _hairs(cv, bm, Q, h, col, seed, (-0.68, 0.18, 0.62, 0.92), 260, 1.62, 0.13, 0.012, 0.50, 0.25)
    dy = -0.20 if graze else 0.0
    H = lambda pts: Q([(u, v + dy) for u, v in pts])
    hm = KP.curve_m(H([(0.54, 0.80), (0.68, 0.83), (0.80, 0.70), (0.90, 0.50), (0.915, 0.385), (0.86, 0.315), (0.76, 0.33), (0.66, 0.42), (0.56, 0.58)]), 6)
    cv.shape(hm, darken(col, 0.22), bevel=0.08 * h, depth=1.2, gloss=0.10, shadow=0.25, outline=0.55, ow=0.006)
    cv.over('#b9a88c', blur(KP.tube(H([(0.885, 0.44), (0.865, 0.34)]), [0.09 * h, 0.09 * h]), 0.015 * h) * hm * 0.85)                                                        # the light muzzle
    cv.over('#17100a', ell(*H([(0.893, 0.405)])[0], 0.018 * h, 0.016 * h) * 0.95)
    horn = union(KP.curve_m(H([(0.56, 0.78), (0.66, 0.865), (0.76, 0.82), (0.74, 0.74), (0.64, 0.73)]), 5), KP.tube(H([(0.66, 0.77), (0.655, 0.58), (0.72, 0.475), (0.81, 0.50), (0.84, 0.59)]), [0.13 * h, 0.10 * h, 0.075 * h, 0.05 * h, 0.012 * h]))
    cv.shape(horn, '#d9caa6', bevel=0.03 * h, gloss=0.4, shadow=0.2, outline=0.55, ow=0.005)
    cv.over('#2a2018', blur(KP.tube(H([(0.80, 0.50), (0.84, 0.59)]), [0.05 * h, 0.014 * h]), 0.006 * h) * horn * 0.8)
    _eye(cv, q, 0.785, 0.625 + dy, h, 0.018)
    return union(allm, bm, hm, horn)


def deer(cv, x, base, h, d=1, col='#a8724a', head='high', antlers=True, reindeer=False, belly=None, step=0.3, sh=0.30, ol=0.5, seed=1):
    """A stag (or a hind: antlers=False); head 'low' = drinking or grazing; reindeer = stockier, pale ruff, long antlers"""
    q, Q = _frame(x, base, h, d)
    belly = belly if belly is not None else lighten(col, 0.45)
    dk = darken(col, 0.28)
    f = 1.25 if reindeer else 1.0
    cv.mul(blur(ell(x, base, 0.52 * h, 0.035 * h), 0.025 * h), 0.40)
    k = 0.12 * step
    hoof = '#2a221c'
    allm = Z()
    for pts, w in (([(-0.30, 0.72), (-0.37 + 0.4 * k, 0.41), (-0.32 + k, 0.11), (-0.30 + 1.2 * k, 0.0)], (0.17, 0.080, 0.045, 0.058)),
                   ([(0.24, 0.66), (0.22 - 0.5 * k, 0.36), (0.20 - k, 0.10), (0.215 - 1.2 * k, 0.0)], (0.12, 0.065, 0.043, 0.056))):
        allm = union(allm, _leg(cv, Q, pts, [c * f for c in w], h, dk, hoof, ol))
    cv.shape(KP.tube(Q([(-0.49, 0.93), (-0.56, 0.84), (-0.545, 0.74)]), [0.05 * h, 0.09 * h, 0.03 * h]), belly, bevel=0.02 * h, shadow=0.1, outline=ol, ow=0.004)
    if head == 'low':
        body = [(-0.42, 0.985), (-0.52, 0.89), (-0.505, 0.73), (-0.36, 0.635), (-0.10, 0.60), (0.15, 0.555), (0.34, 0.575), (0.46, 0.56), (0.60, 0.40), (0.72, 0.30), (0.80, 0.42), (0.68, 0.62), (0.52, 0.84),
                (0.36, 0.98), (0.10, 0.975), (-0.15, 0.965)]
        P0 = (0.74, 0.40)
        rt = -58.0
    else:
        body = [(-0.42, 0.985), (-0.52, 0.89), (-0.505, 0.73), (-0.36, 0.635), (-0.10, 0.60), (0.15, 0.555), (0.34, 0.585), (0.45, 0.72), (0.51, 0.88), (0.58, 1.04), (0.645, 1.22), (0.60, 1.38), (0.50, 1.34),
                (0.43, 1.17), (0.32, 1.02), (0.10, 0.975), (-0.15, 0.965)]
        P0 = (0.555, 1.355)
        rt = 0.0
    if reindeer:
        body = [(u, v if v > 0.7 or u > 0.4 else v - 0.05) for u, v in body]
    ca, sa = math.cos(math.radians(rt)), math.sin(math.radians(rt))
    R = lambda pts: Q([(P0[0] + u * ca - v * sa, P0[1] + u * sa + v * ca) for u, v in pts])                      # places on the head, from the root of the ear
    bone = '#cbb489' if not reindeer else '#b89f7c'

    def antler(shade, dx):
        if not antlers:
            return Z()
        if reindeer:
            bm = [([(0.02, 0.07), (-0.16, 0.24), (-0.22, 0.46), (-0.08, 0.66), (0.10, 0.72)], (0.055, 0.045, 0.040, 0.032, 0.012)), ([(-0.03, 0.12), (0.12, 0.20), (0.26, 0.18)], (0.036, 0.030, 0.012)),
                  ([(-0.21, 0.42), (-0.32, 0.50)], (0.030, 0.010)), ([(-0.15, 0.59), (-0.18, 0.74)], (0.030, 0.010)), ([(-0.02, 0.69), (-0.02, 0.82)], (0.028, 0.010)), ([(0.20, 0.19), (0.24, 0.27)], (0.025, 0.010))]
        else:
            bm = [([(0.02, 0.07), (-0.08, 0.22), (-0.10, 0.40), (0.00, 0.60)], (0.050, 0.040, 0.034, 0.010)), ([(-0.02, 0.12), (0.10, 0.17), (0.15, 0.28)], (0.032, 0.028, 0.009)),
                  ([(-0.095, 0.33), (0.03, 0.40), (0.07, 0.50)], (0.030, 0.026, 0.009)), ([(-0.09, 0.43), (-0.17, 0.52), (-0.17, 0.63)], (0.028, 0.024, 0.009))]
        m = union(*[KP.tube(R([(u + dx, v) for u, v in p]), [c * h for c in w]) for p, w in bm])
        cv.shape(m, shade, bevel=0.012 * h, gloss=0.3, shadow=0.10, outline=ol, ow=0.004)
        return m

    allm = union(allm, antler(darken(bone, 0.30), 0.055))
    ear2 = KP.curve_m(R([(0.05, 0.05), (0.06, 0.16), (0.13, 0.20), (0.12, 0.08)]), 4)
    cv.shape(ear2, dk, bevel=0.01 * h, shadow=0, outline=ol, ow=0.004)
    bm_ = KP.curve_m(Q(body), 6)
    cv.shape(bm_, vgrad(lighten(col, 0.08), darken(col, 0.12), min(p[1] for p in Q(body)), base - 0.55 * h), bevel=0.11 * h, depth=1.15, gloss=0.10, shadow=sh, outline=ol, ow=0.006)
    cv.over(belly, blur(KP.tube(Q([(-0.34, 0.60), (0.0, 0.555), (0.30, 0.53)]), [0.10 * h, 0.14 * h, 0.12 * h]), 0.03 * h) * bm_ * 0.75)
    if reindeer:                                                                                                 # the pale ruff
        rf = KP.tube(Q([(0.58, 1.14), (0.50, 0.90), (0.40, 0.66)]) if head != 'low' else Q([(0.66, 0.42), (0.52, 0.56), (0.38, 0.62)]), [0.13 * h, 0.22 * h, 0.12 * h])
        cv.shape(blur(rf, 0.008 * h) * bm_, '#e6dfd0', bevel=0.05 * h, gloss=0.05, shadow=0, outline=0.15, ow=0.004)
    allm = union(allm, bm_)
    for pts, w, c in (([(-0.36, 0.80), (-0.465 - 0.3 * k, 0.42), (-0.435 - k, 0.11), (-0.415 - 1.1 * k, 0.0)], (0.27, 0.090, 0.050, 0.064), darken(col, 0.05)),
                      ([(0.325, 0.70), (0.315 + 0.6 * k, 0.36), (0.305 + k, 0.10), (0.325 + 1.2 * k, 0.0)], (0.18, 0.072, 0.047, 0.062), darken(col, 0.03))):
        allm = union(allm, _leg(cv, Q, pts, [w[0], w[1] * f, w[2] * f, w[3] * f], h, c, hoof, 0.7 * ol, 0.05, 0.04))
    ha = KP.curve_m(Q([(-0.50, 0.86), (-0.36, 0.95), (-0.22, 0.82), (-0.27, 0.66), (-0.42, 0.62)]), 5)
    so = KP.curve_m(Q([(0.18, 0.86), (0.30, 0.94), (0.42, 0.80), (0.40, 0.66), (0.28, 0.60), (0.20, 0.70)]), 5)
    cv.shape(blur(union(ha, so), 0.025 * h) * bm_, vgrad(lighten(col, 0.07), darken(col, 0.08), base - 0.95 * h, base - 0.60 * h), bevel=0.08 * h, gloss=0.08, shadow=0, outline=0)
    hd = [(-0.045, 0.045), (0.05, 0.085), (0.14, 0.045), (0.255, -0.065), (0.315, -0.135), (0.300, -0.185), (0.235, -0.195), (0.14, -0.150), (0.05, -0.140), (-0.02, -0.075)]
    hm = KP.curve_m(R(hd), 6)
    cv.shape(hm, vgrad(lighten(col, 0.08), darken(col, 0.10), min(p[1] for p in R(hd)), max(p[1] for p in R(hd))), bevel=0.045 * h, gloss=0.10, shadow=0.12, outline=ol, ow=0.005)
    cv.over(belly, blur(KP.tube(R([(0.24, -0.175), (0.10, -0.140)]), [0.05 * h, 0.05 * h]), 0.012 * h) * hm * 0.7)
    cv.over('#17110d', ell(*R([(0.302, -0.150)])[0], 0.024 * h, 0.022 * h) * 0.95)
    ear = KP.curve_m(R([(-0.01, 0.045), (-0.09, 0.09), (-0.17, 0.17), (-0.07, 0.165), (0.02, 0.09)]), 5)
    cv.shape(ear, col, bevel=0.015 * h, gloss=0.08, shadow=0.10, outline=ol, ow=0.004)
    cv.over(belly, KP.tube(R([(-0.03, 0.075), (-0.12, 0.145)]), [0.022 * h, 0.012 * h]) * 0.7)
    ex, ey = (P0[0] + 0.095 * ca + 0.005 * sa, P0[1] + 0.095 * sa - 0.005 * ca)
    _eye(cv, q, ex, ey, h, 0.017)
    return union(allm, hm, ear, ear2, antler(bone, 0.0))
