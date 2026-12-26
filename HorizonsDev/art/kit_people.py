"""People for the scene painter (December 2026): one jointed figure with tapered limbs, shoulders, neck, face, hands and shoes.

fig() has the arguments, the joints and the drawing order of the fig() that rounds 2 to 17 used, so hats, tools and weapons
that a scene draws round the joints still fit: the head keeps its centre and its size (0.072 x 0.082 of the figure's height).
statue() is the mask of a standing human figure for monuments.
"""
import math
import numpy as np
import cv2
from paint import *                                  # noqa: F401,F403
import paint_light as L2

ICON = MODE == 'icon'
SCALE = {'icon': 1 / 6.0, 'event': 0.4, 'splash': 0.5, 'portrait': 0.5}.get(MODE, 0.25)       # canvas pixels -> pixels of the finished picture
SS = 3


# ================================================================================================ masks
def _rng(cv, k=0):
    """a second source of random numbers that depends on the scene but leaves cv.rng alone"""
    s = cv.rng.bit_generator.state['state']['state']
    return np.random.default_rng((int(s) ^ (k * 7919 + 13)) & 0xffffffff)


def _tube(pts, widths, bend=0.18):
    """the window of a tube(): (x0, y0, x1, y1, mask), None if nothing of it lies in the picture"""
    P = np.array([(x, y, w) for (x, y), w in zip(pts, widths)], np.float64)
    for _ in range(2):                               # round the joints a little, keep the ends
        if len(P) < 3:
            break
        a, b = P[:-1], P[1:]
        Q = np.empty((2 * len(a), 3))
        Q[0::2], Q[1::2] = a + bend * (b - a), b - bend * (b - a)
        Q[0], Q[-1] = P[0], P[-1]
        P = Q
    x, y, r = X0 + P[:, 0] * U, P[:, 1] * U, np.maximum(0.5 * P[:, 2] * U, 0.6)
    x0, x1 = int(max(0, math.floor((x - r).min()) - 2)), int(min(W, math.ceil((x + r).max()) + 3))
    y0, y1 = int(max(0, math.floor((y - r).min()) - 2)), int(min(H, math.ceil((y + r).max()) + 3))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    im = np.zeros(((y1 - y0) * SS, (x1 - x0) * SS), np.uint8)
    X, Y, R = (x - x0 + 0.5) * SS, (y - y0 + 0.5) * SS, r * SS
    f = 16.0
    for i in range(len(X)):
        cv2.circle(im, (int(round(X[i] * f)), int(round(Y[i] * f))), int(round(R[i] * f)), 255, -1, cv2.LINE_8, 4)
        if i:
            dx, dy = X[i] - X[i - 1], Y[i] - Y[i - 1]
            q = math.hypot(dx, dy)
            if q > 1e-6:
                nx, ny = -dy / q, dx / q
                k = [(X[i - 1] + nx * R[i - 1], Y[i - 1] + ny * R[i - 1]), (X[i] + nx * R[i], Y[i] + ny * R[i]),
                     (X[i] - nx * R[i], Y[i] - ny * R[i]), (X[i - 1] - nx * R[i - 1], Y[i - 1] - ny * R[i - 1])]
                cv2.fillConvexPoly(im, np.int32(np.round(np.array(k) * f)), 255, cv2.LINE_8, 4)
    return x0, y0, x1, y1, cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0


def tube(pts, widths, bend=0.18):
    """Mask of a limb: a rounded chain through pts [(x, y), ...] with the full widths [w, ...] at these points."""
    out, q = Z(), _tube(pts, widths, bend)
    if q is not None:
        out[q[1]:q[3], q[0]:q[2]] = q[4]
    return out


def curve_m(pts, n=6, closed=True):
    """Mask of a smooth closed outline through the points."""
    P = np.array(pts, np.float64)
    m = len(P)
    out = []
    for i in range(m):
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.arange(n) / float(n):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return poly([tuple(q) for q in out])


def _near(a, b, t=0.10):
    a, b = C(a), C(b)
    return float(np.abs(a - b).max()) < t


def _one(c):
    """is this a plain colour? (scenes may hand over a picture as colour)"""
    return not (isinstance(c, np.ndarray) and c.ndim == 3)


# ================================================================================================ the head
HEAD = [(-0.004, -0.083), (0.036, -0.076), (0.060, -0.050), (0.0665, -0.020), (0.0635, -0.004), (0.074, 0.016), (0.0795, 0.024), (0.070, 0.030), (0.0675, 0.040),
        (0.068, 0.048), (0.062, 0.056), (0.060, 0.072), (0.044, 0.083), (0.016, 0.075), (-0.016, 0.052), (-0.034, 0.046), (-0.058, 0.032), (-0.073, 0.000), (-0.069, -0.040),
        (-0.042, -0.072)]


def head_m(hx, hy, s, d=1, k=1.0):
    """Mask of a head nearly in profile, looking along d; the size of the old ellipse (0.072 s x 0.082 s)."""
    return curve_m([(hx + d * x * s * k, hy + y * s * k) for x, y in HEAD])


def face(cv, hx, hy, s, d, skin, k=1.0, hair='#2a1c14', ear=True):
    """Eye, brow, ear, mouth and the shadows between them, as far as the size allows."""
    r = 0.072 * s * k * U * SCALE                    # radius of the head in finished pixels
    if r < 3.6 or not _one(skin):
        return
    q = lambda x, y: (hx + d * x * s * k, hy + y * s * k)
    u = s * k
    dark = C(skin) * np.float32([0.46, 0.33, 0.30])
    warm = np.clip(C(skin) * np.float32([1.05, 0.74, 0.66]), 0, 1)
    if r < 6.5:                                      # a few pixels: just the shadow of the eye and the ear
        cv.over(dark, blur(ell(*q(0.040, -0.004), 0.013 * u, 0.008 * u), 0.004 * u) * 0.75)
        cv.over(dark, blur(ell(*q(0.050, 0.048), 0.014 * u, 0.0035 * u), 0.003 * u) * 0.45)
        if ear:
            cv.over(dark, blur(ell(*q(-0.012, 0.006), 0.009 * u, 0.014 * u), 0.004 * u) * 0.35)
        return
    cv.over(warm, blur(ell(*q(0.036, 0.024), 0.021 * u, 0.016 * u), 0.010 * u) * 0.42)                                # cheek
    cv.over(dark, blur(ell(*q(0.044, -0.008), 0.019 * u, 0.010 * u), 0.006 * u) * 0.38)                               # eye socket
    cv.over(dark, blur(tube([q(0.058, 0.004), q(0.062, 0.022), q(0.058, 0.029)], [0.005 * u, 0.006 * u, 0.007 * u]), 0.003 * u) * 0.40)      # side of the nose
    cv.over(lighten(skin, 0.35), blur(ell(*q(0.071, 0.017), 0.0045 * u, 0.008 * u), 0.003 * u) * 0.55)
    cv.over(dark, blur(tube([q(0.010, 0.070), q(-0.018, 0.048), q(-0.022, 0.020)], [0.004 * u, 0.007 * u, 0.004 * u]), 0.005 * u) * 0.30)     # line of the jaw
    # eye
    cv.over('#f4efe6', ell(*q(0.046, -0.003), 0.0098 * u, 0.0056 * u) * 0.92)
    cv.over('#23160e', ell(*q(0.0490, -0.003), 0.0050 * u, 0.0058 * u) * 0.96)
    cv.over(dark, tube([q(0.034, -0.004), q(0.045, -0.0095), q(0.057, -0.005)], [0.0025 * u, 0.0042 * u, 0.0030 * u]) * 0.85)       # upper lid
    cv.over(mix(hair, '#1c120c', 0.3), tube([q(0.026, -0.018), q(0.044, -0.0235), q(0.060, -0.018)], [0.0030 * u, 0.0066 * u, 0.0045 * u]) * 0.85)      # brow
    # mouth
    cv.over(np.clip(C(skin) * np.float32([0.92, 0.55, 0.50]), 0, 1), blur(ell(*q(0.055, 0.0495), 0.0125 * u, 0.0062 * u), 0.0015 * u) * 0.70)
    cv.over(dark, tube([q(0.040, 0.0465), q(0.055, 0.0475), q(0.067, 0.0455)], [0.0020 * u, 0.0032 * u, 0.0026 * u]) * 0.85)
    if not ear:
        return
    e = tube([q(-0.012, -0.010), q(-0.008, 0.002), q(-0.012, 0.018)], [0.016 * u, 0.020 * u, 0.012 * u])
    cv.shape(e, mix(skin, warm, 0.35), bevel=0.005 * u, gloss=0.1, shadow=0.10, outline=0.30, ow=0.0022 * u / 0.4)
    cv.over(dark, blur(tube([q(-0.012, -0.006), q(-0.0115, 0.006)], [0.0055 * u, 0.0050 * u]), 0.0018 * u) * 0.50)


def head(cv, hx, hy, s, d=1, skin='#c8906a', ol=0.5, k=1.0, features=True):
    m = head_m(hx, hy, s, d, k)
    cv.shape(m, skin, bevel=s * 0.036 * k, gloss=0.14, shadow=0.15, outline=ol, ow=0.006)
    if features:
        face(cv, hx, hy, s, d, skin, k)
    return m


# ================================================================================================ the figure
def fig(cv, P, s, top, legc=None, armc=None, skin='#c8906a', feet='#2a2018', bk=0.25, mid=None, hands=True, tw=0.2,
        head=True, glove=None, aw=0.068, lw=0.09, before=None, ol=0.5, pre=None):
    """Jointed figure of height ~s.  P: 'h' head centre, 'n' neck, 'p' pelvis, 'a1'/'a2' [elbow, hand] of the near / far arm
    (optional 'a1s'/'a2s' shoulder points), 'l1'/'l2' [knee, foot] of the near / far leg, 'dir' facing.
    Order: pre(), far arm, far leg, before(), neck, torso, near leg, head, mid(), near arm."""
    plain = _one(top)
    legc = legc if legc is not None else darken(top, 0.3)
    armc = armc if armc is not None else top
    glove = glove if glove is not None else skin
    aw, lw = s * aw, s * lw
    n, p = P['n'], P['p']
    d = P.get('dir', 1)
    shp = (n[0], n[1] + s * 0.04)
    size = s * U * SCALE                             # height of the figure in finished pixels
    fine = size > 95                                 # folds, thumbs, soles
    dk_ = lambda c, a: darken(c, a) if a else c

    def fold(m, segs, w, a=0.30):
        """soft creases in cloth, inside the mask m"""
        f = Z()
        for q in segs:
            f = np.maximum(f, tube(q, [w * 0.4] + [w] * (len(q) - 2) + [w * 0.3]) if len(q) > 2 else tube(q, [w, w * 0.3]))
        f = blur(f, w * 0.45)
        cv.mul(f * m, a)
        cv.add('#ffffff', shift(f, 0.55 * w, 0.75 * w) * m * a * 0.20)

    def arm(key, dk):
        a, b, c = P.get(key + 's', shp), P[key][0], P[key][-1]
        pts = [a] + list(P[key])
        bare = _one(armc) and _one(skin) and _near(armc, skin)
        ends = [1.14, 0.92] + [0.80] * (len(pts) - 3) + [0.62 if bare else 0.76]
        m = tube(pts, [aw * q for q in ends])
        cv.shape(m, dk_(armc, dk), bevel=max(0.004, aw * 0.34), gloss=0.12, shadow=0.17, outline=ol, ow=0.006, sh_off=(0.006, 0.01), sh_blur=0.012)
        L = math.hypot(c[0] - b[0], c[1] - b[1]) or 1.0
        ux, uy = (c[0] - b[0]) / L, (c[1] - b[1]) / L                                  # along the forearm
        if fine and not bare:
            L1 = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            vx, vy = (b[0] - a[0]) / L1, (b[1] - a[1]) / L1
            nx, ny = -uy, ux
            w = aw * 0.13
            fold(m, [[(b[0] - nx * aw * 0.42 - ux * aw * 0.1, b[1] - ny * aw * 0.42 - uy * aw * 0.1), (b[0] + ux * aw * 0.25, b[1] + uy * aw * 0.25), (b[0] + nx * aw * 0.32 + ux * aw * 0.55, b[1] + ny * aw * 0.32 + uy * aw * 0.55)],
                     [(b[0] - nx * aw * 0.40 - vx * aw * 0.7, b[1] - ny * aw * 0.40 - vy * aw * 0.7), (b[0] + nx * aw * 0.05 - vx * aw * 0.35, b[1] + ny * aw * 0.05 - vy * aw * 0.35)],
                     [(a[0] + vx * aw * 0.7 - vy * aw * 0.40, a[1] + vy * aw * 0.7 + vx * aw * 0.40), (a[0] + vx * aw * 1.25, a[1] + vy * aw * 1.25)]], w, 0.26)
            cv.mul(tube([(c[0] - ux * aw * 0.46 - nx * aw * 0.36, c[1] - uy * aw * 0.46 - ny * aw * 0.36), (c[0] - ux * aw * 0.46 + nx * aw * 0.36, c[1] - uy * aw * 0.46 + ny * aw * 0.36)], [w * 0.9, w * 0.9]) * m, 0.32)      # cuff
        if hands:
            hx, hy = c
            g = dk_(glove, dk * 0.5)
            if size > 40:
                nx, ny = (-uy, ux) if d > 0 else (uy, -ux)                               # thumb on the upper side
                if ny > 0:
                    nx, ny = -nx, -ny
                palm = tube([(hx - ux * aw * 0.22, hy - uy * aw * 0.22), (hx + ux * aw * 0.22, hy + uy * aw * 0.22), (hx + ux * aw * 0.62, hy + uy * aw * 0.62)], [aw * 0.72, aw * 0.98, aw * 0.66])
                thumb = tube([(hx + ux * aw * 0.02 + nx * aw * 0.28, hy + uy * aw * 0.02 + ny * aw * 0.28), (hx + ux * aw * 0.46 + nx * aw * 0.52, hy + uy * aw * 0.46 + ny * aw * 0.52)], [aw * 0.40, aw * 0.27])
                cv.shape(union(palm, thumb), g, bevel=aw * 0.24, gloss=0.1, shadow=0.12, outline=ol * 0.9, ow=0.005)
                if fine:
                    for t in (-0.16, 0.12):
                        cv.mul(tube([(hx + ux * aw * 0.30 - nx * aw * t, hy + uy * aw * 0.30 - ny * aw * t), (hx + ux * aw * 0.86 - nx * aw * t * 0.8, hy + uy * aw * 0.86 - ny * aw * t * 0.8)], [aw * 0.05, aw * 0.07]) * palm, 0.40)
            else:
                cv.shape(ell(hx, hy, aw * 0.60), g, bevel=aw * 0.3, shadow=0.1, outline=ol * 0.9, ow=0.005)

    def leg(key, dk):
        k_, f_ = P[key][0], P[key][-1]
        pts = [p] + list(P[key])
        bare = _one(legc) and _one(skin) and _near(legc, skin)
        if bare and len(pts) == 3:                   # calf and ankle
            c_ = (k_[0] + 0.36 * (f_[0] - k_[0]) - d * lw * 0.10, k_[1] + 0.36 * (f_[1] - k_[1]))
            pts = [p, k_, c_, f_]
            wd = [1.22, 0.84, 0.92, 0.52]
        else:
            wd = [1.24] + [0.98] * (len(pts) - 2) + [0.78]
        m = tube(pts, [lw * q for q in wd])
        cv.shape(m, dk_(legc, dk), bevel=max(0.004, lw * 0.34), gloss=0.12, shadow=0.17, outline=ol, ow=0.006, sh_off=(0.006, 0.01), sh_blur=0.012)
        L = math.hypot(f_[0] - k_[0], f_[1] - k_[1]) or 1.0
        ux, uy = (f_[0] - k_[0]) / L, (f_[1] - k_[1]) / L
        nx, ny = -uy, ux
        if fine and not bare:
            w = lw * 0.12
            fold(m, [[(k_[0] - nx * lw * 0.42 - ux * lw * 0.15, k_[1] - ny * lw * 0.42 - uy * lw * 0.15), (k_[0] + ux * lw * 0.12, k_[1] + uy * lw * 0.12), (k_[0] + nx * lw * 0.40 - ux * lw * 0.05, k_[1] + ny * lw * 0.40 - uy * lw * 0.05)],
                     [(k_[0] - nx * lw * 0.36 + ux * lw * 0.5, k_[1] - ny * lw * 0.36 + uy * lw * 0.5), (k_[0] + nx * lw * 0.10 + ux * lw * 0.75, k_[1] + ny * lw * 0.10 + uy * lw * 0.75)],
                     [(f_[0] - nx * lw * 0.34 - ux * lw * 0.75, f_[1] - ny * lw * 0.34 - uy * lw * 0.75), (f_[0] + nx * lw * 0.05 - ux * lw * 0.55, f_[1] + ny * lw * 0.05 - uy * lw * 0.55), (f_[0] + nx * lw * 0.34 - ux * lw * 0.70, f_[1] + ny * lw * 0.34 - uy * lw * 0.70)]], w, 0.26)
        if feet is not None:
            dd = P.get(key + 'd', d)
            fx, fy = f_
            if size < 40:
                cv.shape(ell(fx + dd * lw * 0.35, fy - lw * 0.1, lw * 0.75, lw * 0.42), darken(feet, dk * 0.5), bevel=lw * 0.2, shadow=0.15, outline=ol * 0.9, ow=0.005)
            else:
                a = max(-0.6, min(0.6, math.atan2(ux * dd, max(uy, 0.05)))) * 0.35 * -1
                ca, sa = math.cos(a), math.sin(a)
                q = lambda x, y: (fx + dd * lw * (x * ca - y * sa), fy + lw * (x * sa + y * ca))
                sh = curve_m([q(-0.46, -0.46), (q(0.30, -0.50)), q(0.52, -0.20), q(0.92, -0.10), q(1.12, 0.08), q(1.10, 0.27), q(0.40, 0.30), q(-0.44, 0.30), q(-0.54, 0.02)])
                cv.shape(sh, darken(feet, dk * 0.5), bevel=lw * 0.2, gloss=0.3, shadow=0.15, outline=ol * 0.9, ow=0.005)
                if fine:
                    cv.mul(tube([q(-0.50, 0.19), q(0.40, 0.21), q(1.08, 0.18)], [lw * 0.09] * 3) * sh, 0.45)      # sole
        return m

    if 'l1' in P and 'l2' in P and abs(P['l1'][-1][1] - P['l2'][-1][1]) < 0.06 * s:                                  # it stands on something
        fx, fy = 0.5 * (P['l1'][-1][0] + P['l2'][-1][0]), max(P['l1'][-1][1], P['l2'][-1][1])
        cv.mul(blur(ell(fx + 0.03 * s, fy + 0.028 * s, 0.09 * s + 0.62 * abs(P['l1'][-1][0] - P['l2'][-1][0]), 0.020 * s), 0.014 * s), 0.34)
    if pre is not None:
        pre()
    if 'a2' in P:
        arm('a2', bk)
    if 'l2' in P:
        leg('l2', bk)
    if before is not None:
        before()
    if head:                                         # neck, in the shade of the head
        hx, hy = P['h']
        cv.shape(tube([(hx - d * s * 0.020, hy + s * 0.030), (n[0], n[1] + s * 0.030)], [s * 0.066, s * 0.074]), dk_(skin, 0.22), bevel=s * 0.022, gloss=0.05, shadow=0.0, outline=ol * 0.8, ow=0.005)
    # torso: sloping shoulders, chest, waist, hips
    wt = s * tw
    dx, dy = p[0] - n[0], p[1] - n[1]
    at = lambda t: (n[0] + dx * t, n[1] + dy * t)
    prof = [(-0.02, 0.44), (0.05, 0.80), (0.14, 1.00), (0.34, 1.02), (0.56, 0.90), (0.72, 0.84), (0.88, 0.90), (1.02, 0.86)]
    body = tube([at(t) for t, w in prof], [wt * w for t, w in prof], bend=0.25)
    cv.shape(body, top, bevel=wt * 0.34, gloss=0.12, shadow=0.2, outline=ol, ow=0.006)
    if fine:
        L = math.hypot(dx, dy) or 1.0
        ux, uy = dx / L, dy / L
        nx, ny = (uy, -ux) if d > 0 else (-uy, ux)                                          # towards the front
        g = lambda t, k: (n[0] + dx * t + nx * wt * k, n[1] + dy * t + ny * wt * k)
        fold(body, [[g(0.12, -0.18), g(0.26, -0.02), g(0.34, 0.16)], [g(0.62, -0.42), g(0.68, -0.12), g(0.66, 0.14)], [g(0.74, 0.40), g(0.80, 0.12), g(0.78, -0.16)], [g(0.92, -0.34), g(0.86, -0.06)]], wt * 0.055, 0.24)
        if head and plain:                                                                  # collar
            c = tube([g(-0.02, -0.22), g(0.045, 0.02), g(0.03, 0.27)], [wt * 0.11, wt * 0.13, wt * 0.10])
            cv.shape(c, lighten(top, 0.16), bevel=wt * 0.04, gloss=0.08, shadow=0.16, outline=ol * 0.7, ow=0.004)
    if 'l1' in P:
        leg('l1', 0.0)
    if head:
        globals()['head'](cv, P['h'][0], P['h'][1], s, d, skin, ol)
    if mid is not None:
        mid()
    if 'a1' in P:
        arm('a1', 0.0)


def palm_m(pts, aw, d=1):
    """Mask of an open hand at the end of the arm pts, whose width is aw."""
    (ex, ey), (hx, hy) = pts[-2], pts[-1]
    L = math.hypot(hx - ex, hy - ey) or 1.0
    ux, uy = (hx - ex) / L, (hy - ey) / L
    nx, ny = (-uy, ux) if d > 0 else (uy, -ux)
    if ny > 0:
        nx, ny = -nx, -ny
    return union(tube([(hx - ux * aw * 0.22, hy - uy * aw * 0.22), (hx + ux * aw * 0.22, hy + uy * aw * 0.22), (hx + ux * aw * 0.62, hy + uy * aw * 0.62)], [aw * 0.72, aw * 0.98, aw * 0.66]),
                 tube([(hx + ux * aw * 0.02 + nx * aw * 0.28, hy + uy * aw * 0.02 + ny * aw * 0.28), (hx + ux * aw * 0.46 + nx * aw * 0.52, hy + uy * aw * 0.46 + ny * aw * 0.52)], [aw * 0.40, aw * 0.27]))


def palm(cv, pts, aw, skin, d=1, gloss=0.1, shadow=0.12, outline=0.45):
    """An open hand at the end of the arm pts with the lines between the fingers; returns its mask."""
    m = palm_m(pts, aw, d)
    cv.shape(m, skin, bevel=aw * 0.24, gloss=gloss, shadow=shadow, outline=outline, ow=0.005)
    if aw * U * SCALE > 6:
        (ex, ey), (hx, hy) = pts[-2], pts[-1]
        L = math.hypot(hx - ex, hy - ey) or 1.0
        ux, uy = (hx - ex) / L, (hy - ey) / L
        nx, ny = -uy, ux
        for t in (-0.16, 0.12):
            cv.mul(tube([(hx + ux * aw * 0.30 - nx * aw * t, hy + uy * aw * 0.30 - ny * aw * t), (hx + ux * aw * 0.86 - nx * aw * t * 0.8, hy + uy * aw * 0.86 - ny * aw * t * 0.8)], [aw * 0.05, aw * 0.07]) * m, 0.38)
    return m


def shoe_m(fx, fy, lw, dd=1, ang=0.0):
    """Mask of a shoe for a leg of width lw that ends at (fx, fy); ang in degrees clockwise."""
    dd = dd if dd else 1
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    q = lambda x, y: (fx + lw * (dd * x * ca - y * sa), fy + lw * (dd * x * sa + y * ca))
    return curve_m([q(-0.46, -0.46), q(0.30, -0.50), q(0.52, -0.20), q(0.92, -0.10), q(1.12, 0.08), q(1.10, 0.27), q(0.40, 0.30), q(-0.44, 0.30), q(-0.54, 0.02)])


def limb_m(pts, w, a=1.18, b=0.96, c=0.76):
    """Mask of an arm or leg of width w that tapers."""
    return tube(pts, [w * a] + [w * b] * (len(pts) - 2) + [w * c])


def trunk_m(n, p, sw, hw):
    """Mask of a torso from the shoulders at n (width sw) to the hips at p (width hw): sloping shoulders, chest, waist, hips."""
    dx, dy = p[0] - n[0], p[1] - n[1]
    L = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    top = min(L, 1.2 * sw)                                        # crouching people keep their shoulders
    side = [(-0.13 * top, 0.15 * sw), (-0.07 * top, 0.33 * sw), (0.04 * top, 0.485 * sw), (0.20 * top, 0.49 * sw), (0.40 * L, 0.46 * sw), (0.66 * L, 0.215 * (sw + hw)), (0.90 * L, 0.50 * hw),
            (1.05 * L, 0.46 * hw)]
    return curve_m([(n[0] + ux * t + nx * w, n[1] + uy * t + ny * w) for t, w in side] + [(n[0] + ux * t - nx * w, n[1] + uy * t - ny * w) for t, w in reversed(side)])


def folds(cv, m, segs, w, a=0.28):
    """Soft creases in cloth, inside the mask m."""
    T = [q for q in (_tube(q, [w * 0.35] + [w * 0.8] * (len(q) - 2) + [w]) for q in segs) if q is not None]
    if not T:
        return
    s = 0.45 * w * U
    dx, dy = 0.55 * w * U, 0.35 * w * U
    pad = int(4 * s) + 3
    x0, y0 = max(0, min(q[0] for q in T) - pad), max(0, min(q[1] for q in T) - pad)
    x1, y1 = min(W, max(q[2] for q in T) + pad + int(dx) + 1), min(H, max(q[3] for q in T) + pad + int(dy) + 1)
    f = np.zeros((y1 - y0, x1 - x0), np.float32)
    for q in T:
        g = f[q[1] - y0:q[3] - y0, q[0] - x0:q[2] - x0]
        np.maximum(g, q[4], out=g)
    f = L2.gauss(f, s)
    mw = np.asarray(m, np.float32)[y0:y1, x0:x1] * a
    im = cv.img[y0:y1, x0:x1]
    im *= (1 - f * mw)[..., None]
    f = cv2.warpAffine(f, np.float32([[1, 0, dx], [0, 1, dy]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    im += (1 - im) * (f * mw * 0.22)[..., None]


def robe_m(pts):
    """Mask of a skirt or robe given by its corner points: the corners a little rounded."""
    P = np.array(pts, np.float64)
    for cut in (0.10, 0.25):
        A, B = P, np.roll(P, -1, 0)
        Q = np.empty((2 * len(P), 2))
        Q[0::2], Q[1::2] = A + cut * (B - A), B - cut * (B - A)
        P = Q
    return poly([tuple(q) for q in P])


def drape(cv, m, pts, a=0.26):
    """Hanging folds of a robe with the corner points pts, drawn inside the mask m."""
    P = np.array(pts, np.float64)
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    h = y1 - y0
    if h * U * SCALE < 22:
        return
    T, B = P[P[:, 1] < y0 + 0.30 * h], P[P[:, 1] > y1 - 0.30 * h]
    a0, a1, b0, b1 = T[:, 0].min(), T[:, 0].max(), B[:, 0].min(), B[:, 0].max()
    w = 0.030 * h + 0.018 * (b1 - b0)
    seed = int(abs(P[0, 0]) * 7919 + abs(P[0, 1]) * 104729)
    segs = []
    n = 5 if (b1 - b0) * U * SCALE > 34 else 3
    for k in range(n):
        f = (k + 0.5) / n + (0.10 * (((seed >> k) & 3) - 1.5) / n)
        xt, xb = a0 + (a1 - a0) * (0.5 + 0.8 * (f - 0.5)), b0 + (b1 - b0) * f
        s0 = 0.10 + 0.13 * ((seed >> (k + 3)) & 3)
        q = lambda t: (xt + (xb - xt) * t + 0.02 * h * math.sin(3.1 * t + k), y0 + h * t)
        segs.append([q(s0), q(0.5 * (s0 + 1)), q(0.97)])
    folds(cv, m, segs, w, a)


# ================================================================================================ the one-colour figure of rounds 2 to 9
ARMS = {}                                            # the place of a hand -> (points of its arm, width)
LAST = [None, None, None, None]                      # the last mask of mask_fig, the mask of its arms, the mask of its front arm, (points, width) of its back arm


def _angles(cx, base, s, d, tw, ox, a, sg):
    q = (cx + sg * d * tw * 0.78 + ox, base - s * 0.72)
    pts = [q]
    for aa, L in ([(a, 0.18), (a, 0.18)] if not isinstance(a, tuple) else [(a[0], 0.19), (a[1], 0.17)]):
        r = math.radians(aa)
        q = (q[0] + d * math.sin(r) * s * L, q[1] + math.cos(r) * s * L)
        pts.append(q)
    return pts


def mask_fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0, hr=0.085, tw=0.13, lw=0.075, aw=0.065):
    """Mask of a person facing d with the joints, sizes and arm angles of the older fig(): arm / arm2 = front / back arm angle in degrees (0 down, 90 forward,
    160 up), a tuple bends the elbow, None omits the arm.  Returns (mask, front hand, back hand, head centre, head radius)."""
    d = d if d else 1
    hr, hy = s * hr, base - s * 0.9
    tw, lw, aw = s * tw * slim, s * lw * slim, s * aw * slim
    ox = d * lean * s * 0.12
    hx = cx + d * lean * s * 0.2
    m = union(peg_m(hx, hy, hr, d), tube([(hx - d * 0.018 * s, hy + 0.04 * s), (cx + ox, base - 0.73 * s)], [0.066 * s, 0.080 * s]),
              trunk_m((cx + ox, base - 0.755 * s), (cx, base - 0.425 * s), 2.0 * tw, 1.56 * tw))
    sx, hp = stride * s, 0.05 * s * slim
    for sg in (-1, 1):
        fx, fy = cx + sg * (hp + sx), base - 0.34 * lw
        kx = cx + sg * (hp + 0.5 * sx) + d * 0.012 * s
        m = union(m, tube([(cx + sg * hp * 0.92, base - 0.45 * s), (kx, base - 0.245 * s), (0.62 * kx + 0.38 * fx - d * 0.010 * s, base - 0.165 * s), (fx, fy)], [1.36 * lw, 0.98 * lw, 1.00 * lw, 0.66 * lw]),
                  shoe_m(fx, fy, 0.90 * lw, d))
    hands, arms, front, back = {}, Z(), Z(), None
    if len(ARMS) > 4000:
        ARMS.clear()
    for a, sg in ((arm2, -1), (arm, 1)):
        if a is None:
            continue
        pts = _angles(cx, base, s, d, tw, ox, a, sg)
        q = tube(pts, [1.24 * aw, 0.98 * aw, 0.74 * aw])
        m = union(m, q, palm_m(pts, 0.98 * aw, d))
        arms = np.maximum(arms, q)
        if sg == 1:
            front = q
        else:
            back = (pts, aw)
        hands[sg] = pts[-1]
        ARMS[(round(pts[-1][0], 6), round(pts[-1][1], 6))] = (pts, aw)
    LAST[:] = [m, arms, front, back]
    return m, hands.get(1), hands.get(-1), (hx, hy), hr


def upper(m, y):
    """The part of the mask m of mask_fig above y, with the whole arms (the coat)."""
    t = m * (YN < y)
    return np.maximum(t, LAST[1]) if LAST[0] is m else t


def arm_over(cv, m, col, bv, ol=0.42):
    """The front arm of the last figure once more, over the coat, so that it stands out from the body."""
    if LAST[0] is m and LAST[2] is not None:
        cv.shape(LAST[2], col, bevel=bv, gloss=0.12, shadow=0.16, outline=ol, ow=0.005)


def far_hand(cv, m, skin):
    """The back hand of the last figure in the colour of the skin."""
    if LAST[0] is m and LAST[3] is not None:
        pts, aw = LAST[3]
        cv.shape(palm_m(pts, 0.98 * aw), darken(skin, 0.14) if _one(skin) else skin, bevel=aw * 0.24, gloss=0.08, shadow=0, outline=0.35, ow=0.005)


def far_hand_at(cv, cx, base, s, d, arm2, lean, slim, skin):
    """The same for a scene that asked for a second figure in between."""
    if arm2 is not None:
        d = d if d else 1
        aw = 0.065 * s * slim
        LAST[3] = (_angles(cx, base, s, d, 0.13 * s * slim, d * lean * s * 0.12, arm2, -1), aw)
        far_hand(cv, LAST[0], skin)


def covered(m, p):
    """Does the mask m cover the point p?"""
    x, y = int(X0 + p[0] * U), int(p[1] * U)
    return 0 <= x < W and 0 <= y < H and m[y, x] > 0.5


def peg_m(hx, hy, hr, d=1):
    """Mask of a shaped head in place of a ball with the radius hr."""
    return head_m(hx, hy, hr / 0.0785, d if d else 1)


def peg_face(cv, hx, hy, hr, d, skin, hair=None, ear=True):
    face(cv, hx, hy, hr / 0.0785, d if d else 1, skin, hair=hair if hair is not None and _one(hair) else '#2a1c14', ear=ear)


def creases(cv, m, n, p, sw, d=1):
    """Creases of a coat or shirt on a torso from n to p with shoulders of the width sw."""
    if sw * U * SCALE < 16:
        return
    dx, dy = p[0] - n[0], p[1] - n[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = (-dy / L, dx / L) if d < 0 else (dy / L, -dx / L)
    g = lambda t, k: (n[0] + dx * t + nx * sw * k, n[1] + dy * t + ny * sw * k)
    folds(cv, m, [[g(0.12, -0.20), g(0.28, -0.02), g(0.38, 0.17)], [g(0.62, -0.38), g(0.70, -0.10), g(0.68, 0.13)], [g(0.76, 0.36), g(0.84, 0.10), g(0.82, -0.15)]], sw * 0.055, 0.22)


# the cartoon heads of rounds 4 to 8: outline in head radii, u forward, v down (three-quarter view and front view)
TOON = [(0.00, -1.07), (0.42, -0.99), (0.77, -0.71), (0.94, -0.36), (0.92, -0.08), (0.96, 0.18), (0.93, 0.42), (0.86, 0.70), (0.63, 0.98), (0.26, 1.08), (-0.12, 0.97), (-0.46, 0.80), (-0.79, 0.54),
        (-0.97, 0.15), (-1.01, -0.26), (-0.84, -0.68), (-0.48, -0.97)]
_H = [(0.44, -0.98), (0.81, -0.67), (0.98, -0.22), (0.97, 0.17), (0.87, 0.54), (0.61, 0.90), (0.27, 1.08)]
TOON0 = [(0.0, -1.07)] + _H + [(0.0, 1.11)] + [(-u, v) for u, v in reversed(_H)]


def toon_m(hx, hy, hr, d=1):
    return curve_m([(hx + (d or 1) * u * hr, hy + v * hr) for u, v in (TOON if d else TOON0)])


def toon_shade(cv, oval, hm, skin, hr, d, beard=False):
    """Warm cheeks, eye sockets, the shade under the lip and along the jaw of a cartoon head; oval(u, v, ru, rv) gives an ellipse in head units."""
    if not _one(skin) or hr * U * SCALE < 5:
        return
    dark = C(skin) * np.float32([0.50, 0.36, 0.33])
    warm = np.clip(C(skin) * np.float32([1.06, 0.70, 0.62]), 0, 1)
    if d:
        ch, so, li = [(0.60, 0.30, 0.25, 0.18)], [(0.02, -0.11, 0.24, 0.20), (0.54, -0.11, 0.21, 0.19)], (0.52, 0.76, 0.20, 0.07)
        ja = [(-0.30, 0.72, 0.42, 0.16)]
    else:
        ch, so, li = [(-0.55, 0.30, 0.24, 0.17), (0.55, 0.30, 0.24, 0.17)], [(-0.34, -0.11, 0.25, 0.20), (0.34, -0.11, 0.25, 0.20)], (0.0, 0.80, 0.22, 0.07)
        ja = [(0.0, 1.02, 0.60, 0.13)]
    k = 0.09 * hr
    cv.over(warm, blur(union(*[oval(*q) for q in ch]), k) * hm * 0.34)
    cv.over(dark, blur(union(*[oval(*q) for q in so]), k * 0.8) * hm * 0.17)
    cv.over(dark, blur(union(*[oval(*q) for q in ja] + ([] if beard else [oval(*li)])), k * 0.8) * hm * 0.24)


def peg_hair(hx, hy, hr, d=1):
    return hair_m(hx, hy, hr / 0.0785, d if d else 1)


def hand_at(x, y, r):
    """Mask of a hand of the radius r at the end of an arm that mask_fig drew; a ball if there is none."""
    q = ARMS.get((round(x, 6), round(y, 6)))
    return palm_m(q[0], 1.75 * r) if q else ell(x, y, r)


def ev_person(cv, x, base, s, body, skin, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, legs=None, robe=None, robec=None, sh=0.25, ol=0.5, slim=1.0, gloss=0.2, sizes=(0.08, 0.125, 0.07, 0.06)):
    """The clothed person of the event pictures without the head: far arm, legs with shoes, coat or robe, near arm, hands.
    Returns (front hand, back hand, mask)."""
    d = d if d else 1
    m, h1, h2, (hx, hy), hr = mask_fig(x, base, s, d, arm, arm2, stride, lean, slim, *sizes)
    tw, lw, aw = s * sizes[1] * slim, s * sizes[2] * slim, s * sizes[3] * slim
    ox = d * lean * s * 0.12
    bv = max(0.004, s * 0.032)
    size = s * U * SCALE
    dark = lambda c: darken(c, 0.20)
    legc = legs if legs is not None else (darken(body, 0.12) if _one(body) else body)
    shoe = darken(legc, 0.45) if _one(legc) else '#2a2018'

    def one_arm(a, sg, far):
        if a is None:
            return
        pts = _angles(x, base, s, d, tw, ox, a, sg)
        q = tube(pts, [1.28 * aw, 1.02 * aw, 0.78 * aw])
        cv.shape(palm_m(pts, 1.06 * aw, d), dark(skin) if far and _one(skin) else skin, bevel=aw * 0.25, gloss=0.12, shadow=sh * 0.4, outline=ol, ow=0.005)
        cv.shape(q, dark(body) if far and _one(body) else body, bevel=aw * 0.36, gloss=gloss, shadow=sh * 0.7, outline=ol, ow=0.006)
        if size > 80 and _one(body):
            (ex, ey), (px, py) = pts[1], pts[2]
            L = math.hypot(px - ex, py - ey) or 1.0
            ux, uy = (px - ex) / L, (py - ey) / L
            cv.mul(tube([(px - ux * aw * 0.42 + uy * aw * 0.4, py - uy * aw * 0.42 - ux * aw * 0.4), (px - ux * aw * 0.42 - uy * aw * 0.4, py - uy * aw * 0.42 + ux * aw * 0.4)], [aw * 0.12] * 2) * q, 0.35)

    sx, hp = stride * s, 0.05 * s * slim
    if abs(stride) < 0.2:
        cv.mul(blur(ell(x + 0.03 * s, base + 0.004 * s, 0.10 * s + abs(sx), 0.018 * s), 0.014 * s), 0.30)
    one_arm(arm2, -1, True)
    for sg in (-1, 1):
        fx, fy = x + sg * (hp + sx), base - 0.34 * lw
        kx = x + sg * (hp + 0.5 * sx) + d * 0.012 * s
        c = legc if sg * d > 0 or not _one(legc) else darken(legc, 0.16)
        cv.shape(shoe_m(fx, fy, 0.94 * lw, d), shoe, bevel=lw * 0.2, gloss=0.3, shadow=sh * 0.6, outline=ol, ow=0.005)
        cv.shape(tube([(x + sg * hp * 0.92, base - 0.45 * s), (kx, base - 0.245 * s), (0.62 * kx + 0.38 * fx - d * 0.010 * s, base - 0.165 * s), (fx, fy)], [1.36 * lw, 0.98 * lw, 1.00 * lw, 0.70 * lw]), c,
                 bevel=lw * 0.36, gloss=0.12, shadow=sh * 0.6, outline=ol, ow=0.006)
    if skin is not None:
        cv.shape(tube([(hx - d * 0.018 * s, hy + 0.04 * s), (x + ox, base - 0.73 * s)], [0.062 * s, 0.076 * s]), dark(skin) if _one(skin) else skin, bevel=0.02 * s, gloss=0.05, shadow=0, outline=ol * 0.8, ow=0.005)
    tor = trunk_m((x + ox, base - 0.755 * s), (x, base - 0.425 * s), 2.0 * tw, 1.60 * tw)
    rb = None
    if robe is not None:
        w = 0.13 * s * slim
        corners = [(x - w * 0.92, base - 0.62 * s), (x + w * 0.92, base - 0.62 * s), (x + w * 1.45, base - s * robe), (x - w * 1.45, base - s * robe)]
        rb = robe_m(corners)
        if robec is None:
            tor = union(tor, rb)
        m = union(m, rb)
    if rb is not None and robec is not None:
        cv.shape(rb, robec, bevel=bv, gloss=0.15, shadow=sh * 0.6, outline=ol, ow=0.006)
        drape(cv, rb, corners)
    cv.shape(tor, body, bevel=bv * 1.1, gloss=gloss, shadow=sh, outline=ol, ow=0.007)
    if rb is not None and robec is None:
        drape(cv, tor, corners)
    elif size > 80 and rb is None:
        g = lambda t, k: (x + ox * (1 - t) + d * 2 * tw * k, base - (0.755 - 0.33 * t) * s)
        folds(cv, tor, [[g(0.14, -0.20), g(0.30, -0.02), g(0.40, 0.16)], [g(0.66, -0.36), g(0.72, -0.10), g(0.70, 0.12)], [g(0.80, 0.34), g(0.86, 0.10), g(0.84, -0.14)]], tw * 0.12, 0.24)
    one_arm(arm, 1, False)
    LAST[0] = None
    return h1, h2, m


def fist(cv, P, s, skin, key='a1'):
    """The near hand closed round a pole or a tool that was drawn after the figure."""
    (ex, ey), (hx, hy) = P[key][-2], P[key][-1]
    aw = 0.068 * s
    L = math.hypot(hx - ex, hy - ey) or 1.0
    ux, uy = (hx - ex) / L, (hy - ey) / L
    if s * U * SCALE < 40:
        cv.shape(ell(hx, hy, aw * 0.62), skin, bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)
        return
    nx, ny = -uy, ux
    m = tube([(hx - ux * aw * 0.34, hy - uy * aw * 0.34), (hx + ux * aw * 0.10, hy + uy * aw * 0.10), (hx + ux * aw * 0.36, hy + uy * aw * 0.36)], [aw * 0.74, aw * 1.10, aw * 0.96])
    cv.shape(m, skin, bevel=aw * 0.26, gloss=0.1, shadow=0.14, outline=0.45, ow=0.005)
    if s * U * SCALE > 95:                           # the fingers
        for t in (-0.22, 0.02, 0.26):
            a = (hx + ux * aw * 0.05 + nx * aw * t, hy + uy * aw * 0.05 + ny * aw * t)
            cv.mul(tube([a, (a[0] + ux * aw * 0.62, a[1] + uy * aw * 0.62)], [aw * 0.05, aw * 0.10]) * m, 0.42)


def hair_m(hx, hy, s, d=1):
    q = lambda x, y: (hx + d * x * s, hy + y * s)
    return curve_m([q(0.058, -0.046), q(0.046, -0.080), q(0.004, -0.096), q(-0.046, -0.084), q(-0.080, -0.044), q(-0.083, 0.004), q(-0.070, 0.042), q(-0.044, 0.046),
                    q(-0.036, 0.020), q(-0.026, -0.006), q(-0.008, -0.012), q(0.002, 0.004), q(0.010, -0.018), q(0.020, -0.042), q(0.042, -0.052)])


def hair(cv, hx, hy, s, d=1, col='#2a1e16'):
    """Short hair on the head of fig(): over the skull, down to the nape, with a parting and a sideburn."""
    q = lambda x, y: (hx + d * x * s, hy + y * s)
    m = hair_m(hx, hy, s, d)
    cv.shape(m, col, bevel=s * 0.026, gloss=0.22, shadow=0.10, outline=0.45, ow=0.005)
    if 0.072 * s * U * SCALE > 6:
        for a, b, c in (((0.040, -0.070), (-0.010, -0.082), (-0.060, -0.040)), ((0.030, -0.058), (-0.020, -0.062), (-0.058, -0.010)), ((0.012, -0.044), (-0.026, -0.036), (-0.052, 0.020))):
            t = tube([q(*a), q(*b), q(*c)], [s * 0.002, s * 0.006, s * 0.002])
            cv.mul(t * m, 0.35)
            cv.add(lighten(col, 0.5), shift(t, -0.004 * s, -0.007 * s) * m * 0.22)
    return m


def nape(cv, hx, hy, s, d=1, col='#2a1e16'):
    """The hair that shows below a hat: temple, sideburn and the back of the head."""
    if 0.072 * s * U * SCALE < 3.0:
        return
    q = lambda x, y: (hx + d * x * s, hy + y * s)
    m = curve_m([q(0.010, -0.050), q(-0.040, -0.062), q(-0.078, -0.040), q(-0.081, 0.004), q(-0.069, 0.040), q(-0.044, 0.046), q(-0.036, 0.020), q(-0.026, -0.006), q(-0.008, -0.012), q(0.002, 0.006),
                 q(0.010, -0.014)])
    cv.shape(m, col, bevel=s * 0.018, gloss=0.18, shadow=0.0, outline=0.35, ow=0.004)


# ================================================================================================ statues
def statue(cx, base, s, d=1):
    """Mask of a standing human figure of height s for monuments: weight on one leg, arms at the sides."""
    q = lambda x, y: (cx + d * x * s, base - y * s)
    parts = [head_m(cx + d * 0.010 * s, base - 0.918 * s, s * 0.90, d),
             tube([q(0.000, 0.88), q(-0.004, 0.79)], [0.056 * s, 0.068 * s]),
             tube([q(-0.004, 0.800), q(-0.004, 0.780), q(-0.002, 0.735), q(0.002, 0.66), q(0.006, 0.585), q(0.010, 0.51), q(0.008, 0.46)],
                  [0.090 * s, 0.215 * s, 0.250 * s, 0.225 * s, 0.168 * s, 0.186 * s, 0.180 * s], bend=0.25),
             tube([q(-0.118, 0.752), q(-0.196, 0.610), q(-0.182, 0.470), q(-0.172, 0.415)], [0.072 * s, 0.056 * s, 0.038 * s, 0.046 * s]),
             tube([q(0.112, 0.752), q(0.186, 0.630), q(0.226, 0.500), q(0.232, 0.440)], [0.072 * s, 0.056 * s, 0.038 * s, 0.046 * s]),
             tube([q(-0.044, 0.47), q(-0.060, 0.26), q(-0.062, 0.17), q(-0.062, 0.045)], [0.106 * s, 0.066 * s, 0.070 * s, 0.040 * s]),
             tube([q(0.050, 0.47), q(0.084, 0.27), q(0.086, 0.18), q(0.106, 0.045)], [0.102 * s, 0.064 * s, 0.068 * s, 0.040 * s]),
             poly([q(-0.092, 0.0), q(-0.084, 0.046), q(-0.040, 0.050), q(0.004, 0.020), q(0.006, 0.0)]),
             poly([q(0.074, 0.0), q(0.082, 0.046), q(0.126, 0.050), q(0.170, 0.020), q(0.172, 0.0)])]
    return union(*parts)


def statue_robe(cx, base, s, arm=None, robe=True):
    """Mask of a standing statue seen from the front; arm='up' raises the right arm (torch, salute), 'out' stretches it sideways."""
    q = lambda x, y: (cx + x * s, base - y * s)
    parts = [curve_m([q(0, 0.994), q(0.052, 0.976), q(0.078, 0.930), q(0.076, 0.890), q(0.060, 0.846), q(0.028, 0.812), q(0, 0.806), q(-0.028, 0.812), q(-0.060, 0.846), q(-0.076, 0.890), q(-0.078, 0.930),
                      q(-0.052, 0.976)]),
             tube([q(0, 0.86), q(0, 0.775)], [0.068 * s, 0.082 * s])]
    if robe:
        parts.append(curve_m([q(0, 0.785), q(0.070, 0.778), q(0.142, 0.752), q(0.164, 0.700), q(0.140, 0.600), q(0.122, 0.520), q(0.146, 0.400), q(0.170, 0.250), q(0.190, 0.110), q(0.208, 0.004),
                              q(0.150, 0.014), q(0.110, 0.000), q(0.060, 0.014), q(0.010, 0.000), q(-0.050, 0.014), q(-0.100, 0.000), q(-0.150, 0.014), q(-0.204, 0.004), q(-0.186, 0.110), q(-0.164, 0.250),
                              q(-0.142, 0.400), q(-0.120, 0.520), q(-0.140, 0.600), q(-0.164, 0.700), q(-0.142, 0.752), q(-0.070, 0.778)]))
    else:
        parts += [tube([q(0, 0.775), q(0, 0.735), q(0, 0.66), q(0, 0.585), q(0, 0.50), q(0, 0.45)], [0.20 * s, 0.27 * s, 0.25 * s, 0.185 * s, 0.205 * s, 0.195 * s], bend=0.25),
                  tube([q(-0.054, 0.47), q(-0.066, 0.26), q(-0.068, 0.16), q(-0.072, 0.03)], [0.108 * s, 0.068 * s, 0.070 * s, 0.044 * s]),
                  tube([q(0.054, 0.47), q(0.068, 0.26), q(0.072, 0.16), q(0.082, 0.03)], [0.108 * s, 0.068 * s, 0.070 * s, 0.044 * s]),
                  tube([q(-0.066, 0.020), q(-0.100, 0.014)], [0.044 * s, 0.032 * s]), tube([q(0.076, 0.020), q(0.112, 0.014)], [0.044 * s, 0.032 * s])]
    parts.append(tube([q(-0.128, 0.735), q(-0.205, 0.600), q(-0.196, 0.470), q(-0.190, 0.420)], [0.078 * s, 0.062 * s, 0.044 * s, 0.054 * s]))
    if arm == 'up':
        parts.append(tube([q(0.120, 0.735), q(0.215, 0.845), q(0.268, 0.965), q(0.276, 0.996)], [0.080 * s, 0.064 * s, 0.046 * s, 0.054 * s]))
    elif arm == 'out':
        parts.append(tube([q(0.120, 0.735), q(0.270, 0.730), q(0.395, 0.742), q(0.430, 0.746)], [0.080 * s, 0.062 * s, 0.044 * s, 0.054 * s]))
    else:
        parts.append(tube([q(0.128, 0.735), q(0.205, 0.600), q(0.196, 0.470), q(0.190, 0.420)], [0.078 * s, 0.062 * s, 0.044 * s, 0.054 * s]))
    return union(*parts)


# ------------------------------------------------------------------------------------------- heads and shoulders, crowds
def _both(half):
    """a symmetrical outline from its left half (top to bottom outside, then back up inside)"""
    return half + [(-x, y) for x, y in half[::-1] if x]


_FRONT = {                                               # outline: outside from the crown down the left side, inside back up to the forehead
    'wig': [(0, -1.48), (-0.55, -1.38), (-1.05, -0.95), (-1.17, -0.35), (-0.98, 0.10), (-0.86, -0.30), (-0.55, -0.66), (0, -0.76)],
    'fullwig': [(0, -1.55), (-0.62, -1.44), (-1.18, -0.95), (-1.42, 0.0), (-1.55, 1.0), (-1.45, 1.95), (-0.85, 2.05), (-0.78, 1.0), (-0.92, 0.2), (-0.82, -0.35), (-0.5, -0.68), (0, -0.78)],
    'bonnet': [(0, -1.58), (-0.70, -1.42), (-1.25, -0.90), (-1.42, -0.15), (-1.22, 0.55), (-0.78, 1.04), (-0.92, 0.35), (-0.90, -0.25), (-0.62, -0.70), (0, -0.86)],
    'coif': [(0, -1.30), (-0.52, -1.20), (-0.98, -0.80), (-1.12, -0.15), (-0.98, 0.55), (-0.50, 1.10), (-0.78, 0.42), (-0.80, -0.30), (-0.50, -0.70), (0, -0.82)],
    'veil': [(0, -1.40), (-0.58, -1.28), (-1.08, -0.85), (-1.30, -0.1), (-1.38, 0.9), (-1.28, 1.95), (-0.60, 1.95), (-0.84, 0.9), (-0.90, 0.2), (-0.80, -0.35), (-0.50, -0.72), (0, -0.84)],
    'turban': [(0, -1.74), (-0.60, -1.60), (-1.10, -1.18), (-1.27, -0.74), (-1.12, -0.42), (-0.55, -0.50), (0, -0.58)],
}
_FRONT['scarf'] = _FRONT['cloth'] = _FRONT['veil']


def cloth_front(cv, kind, hx, hy, hr, col, sh=0.25, ol=0.5):
    """Cloth or a wig round a head seen from the front (its face stays free).  Returns the mask."""
    ow = max(0.002, 0.035 * hr)
    Q = lambda pts: [(hx + x * hr, hy + y * hr) for x, y in pts]
    fine = hr * U * SCALE > 5
    if kind == 'hood':
        m = curve_m(Q(_both([(0, -1.66), (-0.60, -1.50), (-1.15, -1.02), (-1.42, -0.2), (-1.42, 0.7), (-1.18, 1.50), (-0.5, 1.66), (0, 1.62)])), 5)
        m = m * (1 - ell(hx, hy + 0.08 * hr, 0.80 * hr, 0.98 * hr))
    else:
        m = curve_m(Q(_both(_FRONT[kind])), 5)
    cv.shape(m, col, bevel=hr * 0.34, gloss=0.2, shadow=sh * 0.6, outline=ol, ow=ow)
    lite = lighten(col, 0.10) if _one(col) else col
    if kind == 'wig':
        for x, y in ((1.07, -0.02), (1.09, 0.31)):
            for g in (-1, 1):
                cv.shape(ell(hx + g * x * hr, hy + y * hr, 0.26 * hr, 0.165 * hr), lite, bevel=0.13 * hr, gloss=0.3, shadow=0.1, outline=ol, ow=ow * 0.8)
    if kind in ('bonnet', 'coif'):
        c = darken(col, 0.25) if _one(col) else col
        cv.shape(union(tube(Q([(-0.62, 0.95), (0, 1.22), (0.62, 0.95)]), [0.10 * hr, 0.13 * hr, 0.10 * hr]), poly(Q([(0, 1.2), (-0.34, 1.52), (0.0, 1.40), (0.34, 1.52)]))), c, bevel=0.05 * hr, gloss=0.2, shadow=0, outline=ol, ow=ow * 0.8)
    if fine:
        if kind == 'turban':
            folds(cv, m, [Q([(-1.2, -0.66), (-0.3, -0.92), (0.6, -1.12), (1.05, -1.18)]), Q([(-1.1, -1.02), (-0.3, -1.22), (0.55, -1.50)]), Q([(1.15, -0.62), (0.4, -0.86), (-0.1, -1.0)])], 0.13 * hr, 0.34)
        else:
            f = [[(g * 0.42, -1.18), (g * 0.98, -0.62), (g * 1.10, 0.05), (g * 1.05, 0.9)] for g in (-1, 1)]
            folds(cv, m, [Q(q) for q in f] + [Q([(0.0, -1.42), (0.04, -1.1), (0.0, -0.84)])], 0.12 * hr, 0.28)
    return m


def wig_back(cv, hx, hy, hr, col, sh=0.25, ol=0.5):
    """A powdered wig from behind: rolls at the sides, the queue with its bow."""
    ow = max(0.002, 0.035 * hr)
    Q = lambda pts: [(hx + x * hr, hy + y * hr) for x, y in pts]
    lite = lighten(col, 0.10) if _one(col) else col
    for x, y in ((1.05, 0.02), (1.07, 0.34)):
        for g in (-1, 1):
            cv.shape(ell(hx + g * x * hr, hy + y * hr, 0.26 * hr, 0.165 * hr), lite, bevel=0.13 * hr, gloss=0.3, shadow=0, outline=ol, ow=ow * 0.8)
    m = curve_m(Q(_both([(0, -1.34), (-0.56, -1.24), (-1.02, -0.82), (-1.12, -0.2), (-0.98, 0.42), (-0.52, 0.92), (0, 1.02)])), 5)
    cv.shape(m, col, bevel=hr * 0.45, gloss=0.3, shadow=sh * 0.4, outline=ol, ow=ow)
    folds(cv, m, [Q([(g * 0.12, -1.1), (g * 0.52, -0.35), (g * 0.34, 0.55)]) for g in (-1, 1)] + [Q([(0, -1.2), (0.03, -0.2), (0, 0.8)])], 0.12 * hr, 0.28)
    t = tube(Q([(0, 0.70), (0.03, 1.35), (0.0, 2.2)]), [0.40 * hr, 0.36 * hr, 0.16 * hr])
    cv.shape(t, col, bevel=0.16 * hr, gloss=0.3, shadow=0.15, outline=ol, ow=ow)
    k = union(poly(Q([(0, 0.98), (-0.42, 0.74), (-0.40, 1.22)])), poly(Q([(0, 0.98), (0.42, 0.74), (0.40, 1.22)])), ell(hx, hy + 0.98 * hr, 0.12 * hr))
    cv.shape(k, '#1c1a20', bevel=0.07 * hr, gloss=0.3, shadow=0, outline=ol, ow=ow * 0.8)
    return union(m, t)


def front_face(cv, hx, hy, hr, skin, hair='#2a1c14', d=0, mood=0, ang=0.0):
    """The features of a small face seen from the front, on a head (hr wide, 1.08 hr high) that is already there.  d = -1 / 1: turned a
    little to that side; mood: 0 calm, 1 smiling, 2 singing or calling; ang = the whole head tilted (counter-clockwise)."""
    r = hr * U * SCALE                               # radius in finished pixels
    if r < 3 or not _one(skin):
        return
    o = 0.22 * d
    q = lambda x, y: (hx + (x + o * (1 - 0.4 * abs(x))) * hr, hy + y * hr)
    e = lambda x, y, a, b: ell(*q(x, y), a * hr, b * hr)
    if ang:
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        q0 = q
        turn = lambda x, y: (hx + (x - hx) * ca + (y - hy) * sa, hy - (x - hx) * sa + (y - hy) * ca)
        q = lambda x, y: turn(*q0(x, y))

        def e(x, y, a, b):
            px, py = q0(x, y)
            return poly([turn(px + a * hr * math.cos(t), py + b * hr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]])
    dark = C(skin) * np.float32([0.44, 0.31, 0.28])
    warm = np.clip(C(skin) * np.float32([1.05, 0.72, 0.64]), 0, 1)
    if r < 6:
        cv.over(dark, blur(union(e(-0.34, 0.04, 0.17, 0.12), e(0.34, 0.04, 0.17, 0.12)), 0.05 * hr) * 0.72)
        cv.over(dark, blur(e(0, 0.52, 0.22, 0.07), 0.05 * hr) * 0.42)
        return
    cv.over(warm, blur(union(e(-0.46, 0.32, 0.22, 0.17), e(0.46, 0.32, 0.22, 0.17)), 0.13 * hr) * 0.40)
    cv.over(dark, blur(union(e(-0.34, 0.00, 0.25, 0.15), e(0.34, 0.00, 0.25, 0.15)), 0.08 * hr) * 0.34)
    cv.over(dark, blur(union(tube([q(0.10, 0.02), q(0.13, 0.22), q(0.10, 0.31)], [0.05 * hr, 0.07 * hr, 0.09 * hr]), e(0.0, 0.335, 0.13, 0.045)), 0.04 * hr) * 0.36)
    cv.over(lighten(skin, 0.4), blur(e(-0.02, 0.22, 0.05, 0.09), 0.04 * hr) * 0.5)
    cv.over(dark, blur(e(0, 0.93, 0.55, 0.12), 0.08 * hr) * 0.35)                                     # shade of the chin
    if r > 9:
        cv.over('#f4efe6', union(e(-0.34, 0.03, 0.135, 0.078), e(0.34, 0.03, 0.135, 0.078)) * 0.92)
    cv.over('#23160e', union(e(-0.34 + 0.03 * d, 0.035, 0.072, 0.085), e(0.34 + 0.03 * d, 0.035, 0.072, 0.085)) * 0.94)
    cv.over(dark, union(*[tube([q(s * 0.34 - 0.17, 0.005), q(s * 0.34, -0.055), q(s * 0.34 + 0.17, 0.005)], [0.03 * hr, 0.055 * hr, 0.03 * hr]) for s in (-1, 1)]) * 0.85)
    cv.over(mix(hair, '#1c120c', 0.3), union(*[tube([q(s * 0.34 - 0.2, -0.17), q(s * 0.34, -0.24), q(s * 0.34 + 0.2, -0.17)], [0.04 * hr, 0.075 * hr, 0.04 * hr]) for s in (-1, 1)]) * 0.8)
    if mood == 2:
        cv.over('#4a1a18', e(0, 0.56, 0.17, 0.15) * 0.95)
        cv.over('#c86a60', e(0, 0.65, 0.10, 0.045) * 0.7)
        return
    k = 0.07 if mood else 0.02
    cv.over(np.clip(C(skin) * np.float32([0.92, 0.55, 0.50]), 0, 1), blur(e(0, 0.565, 0.22, 0.075), 0.02 * hr) * 0.70)
    cv.over(dark, tube([q(-0.24, 0.535 - k), q(0, 0.555 + 0.4 * k), q(0.24, 0.535 - k)], [0.025 * hr, 0.045 * hr, 0.025 * hr]) * 0.85)


def back_head_m(hx, hy, hr):
    """(head, ears, hair that covers the back of the head)"""
    m = ell(hx, hy, hr * 0.93, hr * 1.04)
    ears = union(ell(hx - hr * 0.95, hy + hr * 0.14, hr * 0.13, hr * 0.24), ell(hx + hr * 0.95, hy + hr * 0.14, hr * 0.13, hr * 0.24))
    h = curve_m([(hx - 0.99 * hr, hy + 0.02 * hr), (hx - 0.93 * hr, hy - 0.52 * hr), (hx - 0.50 * hr, hy - 1.00 * hr), (hx, hy - 1.13 * hr), (hx + 0.50 * hr, hy - 1.00 * hr),
                 (hx + 0.93 * hr, hy - 0.52 * hr), (hx + 0.99 * hr, hy + 0.02 * hr), (hx + 0.80 * hr, hy + 0.46 * hr), (hx + 0.55 * hr, hy + 0.84 * hr), (hx, hy + 0.92 * hr),
                 (hx - 0.55 * hr, hy + 0.84 * hr), (hx - 0.80 * hr, hy + 0.46 * hr)], 5)
    return m, ears, h


def shoulders_m(x, yy, s, w):
    """The back or the chest of a sitting or standing figure, cut off below."""
    P = [(0.18, -0.21), (0.42, -0.155), (0.76, -0.085), (0.96, 0.08), (1.02, 0.36), (1.03, 0.8), (1.03, 1.3)]
    pts = [(x - u * w, yy + v * s) for u, v in reversed(P)] + [(x + u * w, yy + v * s) for u, v in P]
    top = curve_m(pts + [(x + 1.03 * w, yy + 1.5 * s), (x - 1.03 * w, yy + 1.5 * s)], 4)
    return top * (YN < yy + 1.42 * s)


def bust(cv, x, yy, s, w, hx, hy, hr, coat, skin, hairc, kind='hair', hatc=None, back=None, top=None, front=False, sh=0.25, ol=0.5, d=1, mood=0, body=True):
    """Head and shoulders from behind (or from the front, with a face).  kind: a hat or a way to wear the hair; back, top: masks of the hat."""
    ow = max(0.0025, 0.05 * hr)
    one = _one(coat)
    hatc = hatc if hatc is not None else hairc
    allm = Z()
    if kind in CLOTH:
        back = top = None
    if kind == 'long' and front:
        back = curve_m([(hx + q * hr, hy + v * hr) for q, v in _both([(0, -1.24), (-0.72, -1.05), (-1.14, -0.42), (-1.22, 0.55), (-1.12, 1.55), (-0.62, 1.85), (0, 1.75)])], 5)
    if back is not None:
        cv.shape(back, hatc, bevel=hr * 0.35, gloss=0.2, shadow=sh * 0.5, outline=ol, ow=ow)
        allm = union(allm, back)
    nk = tube([(hx, hy + hr * 0.55), (0.5 * (hx + x), yy - 0.15 * s), (x, yy - 0.02 * s)], [hr * 1.02, hr * 1.06, hr * 1.5])
    cv.shape(nk, darken(skin, 0.10) if _one(skin) else skin, bevel=hr * 0.4, gloss=0.1, shadow=0, outline=ol * 0.8, ow=ow)
    m = shoulders_m(x, yy, s, w) if body else Z()
    if body:
        cv.shape(m, coat, bevel=s * 0.12, gloss=0.18, shadow=sh, outline=ol, ow=ow)
    if body and hr * U * SCALE > 5 and one:
        dk = darken(coat, 0.45)
        if front:                                    # collar and front of the coat
            cv.over(dk, poly([(x - 0.24 * w, yy - 0.18 * s), (x + 0.24 * w, yy - 0.18 * s), (x, yy + 0.16 * s)]) * m * 0.55)
            cv.over(lighten(coat, 0.55), poly([(x - 0.15 * w, yy - 0.18 * s), (x + 0.15 * w, yy - 0.18 * s), (x, yy + 0.08 * s)]) * m * 0.7)
            folds(cv, m, [[(x, yy + 0.14 * s), (x + 0.02 * w, yy + 0.7 * s), (x, yy + 1.3 * s)]], 0.045 * s, 0.30)
        else:                                        # collar and back seam
            cv.over(dk, blur(tube([(x - 0.33 * w, yy - 0.16 * s), (x, yy - 0.075 * s), (x + 0.33 * w, yy - 0.16 * s)], [0.03 * s, 0.045 * s, 0.03 * s]), 0.006 * s) * m * 0.55)
            folds(cv, m, [[(x, yy + 0.02 * s), (x + 0.02 * w, yy + 0.6 * s), (x, yy + 1.2 * s)]], 0.035 * s, 0.26)
        folds(cv, m, [[(x - 0.70 * w, yy + 0.16 * s), (x - 0.74 * w, yy + 0.6 * s), (x - 0.70 * w, yy + 1.2 * s)], [(x + 0.70 * w, yy + 0.16 * s), (x + 0.74 * w, yy + 0.6 * s), (x + 0.70 * w, yy + 1.2 * s)]],
              0.05 * s, 0.28)
    hm, ears, hair_ = back_head_m(hx, hy, hr)
    allm = union(allm, m, nk, hm)
    if kind in ('wig', 'fullwig') and not front:
        cv.shape(hm, skin, bevel=hr * 0.5, gloss=0.18, shadow=0.10, outline=ol, ow=ow)
        return union(allm, wig_back(cv, hx, hy, hr, hatc, sh, ol))
    if kind in ('hood', 'veil', 'bonnet', 'coif', 'scarf', 'cloth') and not front:            # cloth covers all of the head
        c = hatc if kind != 'hood' or hatc is not None else coat
        cap = curve_m([(hx - 1.10 * hr, hy + 0.10 * hr), (hx - 0.98 * hr, hy - 0.68 * hr), (hx, hy - 1.24 * hr), (hx + 0.98 * hr, hy - 0.68 * hr), (hx + 1.10 * hr, hy + 0.10 * hr),
                       (hx + 0.98 * hr, hy + 0.86 * hr), (hx + 1.12 * hr, hy + 1.46 * hr), (hx, hy + 1.62 * hr), (hx - 1.12 * hr, hy + 1.46 * hr), (hx - 0.98 * hr, hy + 0.86 * hr)], 5)
        if kind in ('coif', 'bonnet'):                   # ends at the nape
            cap = curve_m([(hx + x * hr, hy + y * hr) for x, y in _both([(0, -1.26), (-0.55, -1.16), (-1.02, -0.70), (-1.13, 0.0), (-0.98, 0.58), (-0.55, 0.96), (0, 1.06)])], 5)
        cv.shape(cap, c, bevel=hr * 0.5, gloss=0.2, shadow=sh * 0.4, outline=ol, ow=ow)
        folds(cv, cap, [[(hx - 0.5 * hr, hy + 0.7 * hr), (hx, hy + 0.96 * hr), (hx + 0.5 * hr, hy + 0.7 * hr)], [(hx, hy - 1.0 * hr), (hx + 0.10 * hr, hy - 0.2 * hr), (hx, hy + 0.7 * hr)]], 0.16 * hr, 0.30)
        return union(allm, cap)
    cv.shape(ears, darken(skin, 0.06) if _one(skin) else skin, bevel=hr * 0.08, gloss=0.1, shadow=0, outline=ol * 0.8, ow=ow)
    cv.shape(hm, skin, bevel=hr * 0.5, gloss=0.18, shadow=0.10, outline=ol, ow=ow)
    if front:
        front_face(cv, hx, hy, hr, skin, hairc, d * (0.6 if hr * U * SCALE > 8 else 0), mood)
        if kind != 'bald' and kind not in ('wig', 'fullwig', 'hood', 'veil', 'coif', 'scarf', 'cloth'):                           # a parting, the forehead free
            fr = curve_m([(hx - 1.03 * hr, hy + 0.16 * hr), (hx - 1.0 * hr, hy - 0.55 * hr), (hx - 0.52 * hr, hy - 1.05 * hr), (hx, hy - 1.18 * hr), (hx + 0.52 * hr, hy - 1.05 * hr), (hx + 1.0 * hr, hy - 0.55 * hr),
                          (hx + 1.03 * hr, hy + 0.16 * hr), (hx + 0.84 * hr, hy - 0.22 * hr), (hx + 0.60 * hr, hy - 0.52 * hr), (hx - d * 0.28 * hr, hy - 0.62 * hr), (hx - 0.60 * hr, hy - 0.48 * hr), (hx - 0.84 * hr, hy - 0.20 * hr)], 5)
            cv.shape(fr, hairc, bevel=hr * 0.25, gloss=0.3, shadow=0, outline=ol * 0.7, ow=ow * 0.7)
        if kind in CLOTH:
            allm = union(allm, cloth_front(cv, kind, hx, hy, hr, hatc, sh, ol))
    elif kind == 'tonsure':
        ring_ = hair_ * (1 - ell(hx, hy - 0.62 * hr, 0.66 * hr, 0.42 * hr))
        cv.shape(ring_, hairc, bevel=hr * 0.25, gloss=0.25, shadow=0, outline=ol * 0.7, ow=ow * 0.7)
    elif kind != 'bald':
        if kind == 'long' and back is None:              # one piece with the hair that falls on the back
            hair_ = union(hair_, curve_m([(hx + x * hr, hy + y * hr) for x, y in _both([(0, -0.4), (-0.99, -0.1), (-1.06, 0.8), (-0.92, 1.7), (-0.45, 2.05), (0, 1.95)])], 4))
        cv.shape(hair_, hairc, bevel=hr * 0.45, gloss=0.35, shadow=0, outline=ol * 0.8, ow=ow * 0.8)
        if hr * U * SCALE > 5:
            folds(cv, hair_, [[(hx + 0.12 * d * hr, hy - 0.92 * hr), (hx - 0.34 * hr, hy - 0.40 * hr), (hx - 0.46 * hr, hy + 0.46 * hr)], [(hx + 0.12 * d * hr, hy - 0.92 * hr), (hx + 0.50 * hr, hy - 0.40 * hr), (hx + 0.50 * hr, hy + 0.46 * hr)]],
                  0.12 * hr, 0.26)
        if kind == 'bun':
            cv.shape(ell(hx, hy - 0.45 * hr, 0.44 * hr, 0.40 * hr), lighten(hairc, 0.05), bevel=hr * 0.25, gloss=0.35, shadow=0.15, outline=ol, ow=ow * 0.8)
    if kind == 'turban' and not front:
        t = curve_m([(hx + x * hr, hy + y * hr) for x, y in _both([(0, -1.70), (-0.60, -1.56), (-1.12, -1.10), (-1.28, -0.58), (-1.12, -0.14), (-0.55, -0.02), (0, 0.02)])], 5)
        cv.shape(t, hatc, bevel=hr * 0.4, gloss=0.15, shadow=0.15, outline=ol, ow=ow)
        folds(cv, t, [[(hx - 1.2 * hr, hy - 0.45 * hr), (hx, hy - 0.72 * hr), (hx + 1.1 * hr, hy - 1.0 * hr)], [(hx + 1.2 * hr, hy - 0.45 * hr), (hx + 0.1 * hr, hy - 0.95 * hr), (hx - 0.9 * hr, hy - 1.25 * hr)]], 0.13 * hr, 0.34)
        allm = union(allm, t)
    if top is not None and kind not in ('hair', 'long', 'bun', 'tonsure', 'bald'):
        cv.shape(top, hatc, bevel=hr * 0.3, gloss=0.3, shadow=0.12, outline=ol, ow=ow)
        allm = union(allm, top)
    return allm


# ================================================================================================ headwear, seen from the side
# Points in head radii: x towards the face, y down; the forehead lies at x = 0.85, the nose at 1.0, the crown at y = -1.06, the chin at (0.5, 1.0).
UNDER = {'top', 'boater', 'bowler', 'tricorn', 'cap', 'toque', 'basin', 'skull', 'beret', 'futou', 'feather', 'helmet', 'mortar', 'nurse', 'tall', 'headset', 'skullcap',
         'flatcap', 'felt', 'crown', 'han', 'kerchief', 'tophat', 'widehat', 'kepi', 'peak', 'peaked', 'schacht', 'brim', 'kalpak', 'fez'}
CLOTH = {'wig', 'hood', 'cloth', 'coif', 'bonnet', 'veil', 'scarf', 'turban', 'fullwig'}
_WEAR = {
    'wig': [(0.74, -0.60), (0.62, -0.98), (0.20, -1.27), (-0.36, -1.31), (-0.90, -1.02), (-1.17, -0.45), (-1.15, 0.15), (-0.94, 0.62), (-0.62, 0.72), (-0.42, 0.52), (-0.40, 0.10),
            (-0.22, -0.28), (0.18, -0.52), (0.52, -0.58)],
    'fullwig': [(0.76, -0.62), (0.56, -1.14), (0.0, -1.46), (-0.72, -1.34), (-1.28, -0.78), (-1.48, 0.1), (-1.56, 1.0), (-1.42, 1.9), (-0.8, 2.2), (-0.10, 2.0), (0.02, 1.3), (-0.22, 0.7), (-0.24, 0.05),
                (0.06, -0.42), (0.50, -0.56)],
    'hood': [(0.88, -0.70), (0.64, -1.20), (0.08, -1.50), (-0.62, -1.46), (-1.22, -1.05), (-1.50, -0.35), (-1.40, 0.55), (-1.22, 1.30), (-0.55, 1.62), (0.30, 1.52), (0.50, 1.16), (0.14, 0.88), (0.02, 0.35),
             (0.10, -0.25), (0.42, -0.62), (0.72, -0.74)],
    'coif': [(0.70, -0.66), (0.52, -1.03), (0.0, -1.24), (-0.58, -1.17), (-1.03, -0.74), (-1.13, -0.1), (-1.0, 0.46), (-0.66, 0.80), (-0.24, 0.84), (0.10, 1.02), (0.32, 1.12), (0.26, 0.92), (-0.04, 0.58),
             (-0.02, 0.02), (0.15, -0.42), (0.44, -0.58)],
    'veil': [(0.82, -0.70), (0.60, -1.13), (0.05, -1.37), (-0.6, -1.29), (-1.13, -0.82), (-1.34, 0.0), (-1.46, 0.9), (-1.62, 1.9), (-1.0, 2.2), (-0.32, 2.05), (0.10, 1.35), (0.02, 0.75), (-0.04, 0.1),
             (0.12, -0.36), (0.46, -0.60)],
    'scarf': [(0.84, -0.66), (0.62, -1.13), (0.05, -1.35), (-0.6, -1.28), (-1.12, -0.84), (-1.28, -0.05), (-1.12, 0.65), (-1.02, 1.30), (-0.35, 1.45), (0.35, 1.36), (0.46, 1.10), (0.10, 0.80), (0.0, 0.2),
              (0.12, -0.34), (0.46, -0.58)],
    'turban': [(0.93, -0.46), (1.02, -0.84), (0.74, -1.30), (0.15, -1.64), (-0.52, -1.60), (-1.12, -1.20), (-1.30, -0.62), (-1.10, -0.20), (-0.55, -0.18), (0.1, -0.38), (0.55, -0.40)],
}
_CAPE = [(0.06, -1.20), (-0.5, -1.33), (-1.12, -0.98), (-1.34, -0.3), (-1.22, 0.3), (-0.82, 0.74), (-0.34, 0.80), (-0.06, 0.35), (0.02, -0.4)]
_BRIM = [(0.02, -1.24), (0.55, -1.46), (1.06, -1.24), (1.04, -0.74), (0.58, -0.70), (0.24, -0.34), (0.10, 0.25), (0.16, 0.88), (-0.22, 0.90), (-0.30, 0.0), (-0.16, -0.7)]


def hair_tone(hx, skin):
    """A natural colour for the hair that shows under a hat: chosen by the place, dark for dark skin."""
    t = ('#2a1c14', '#3a281a', '#1c1512', '#4a3220', '#5c4630', '#77716a')
    if _one(skin) and float(C(skin) @ np.float32([0.3, 0.59, 0.11])) < 0.42:
        t = ('#17110e', '#1f1712', '#2a201a', '#3c3834')
    return t[int(abs(hx) * 7919) % len(t)]


def under(cv, hx, hy, hr, d, skin, hat, col=None, ol=0.4):
    """The hair below a hat, on a head that is there already (nothing for headwear that covers it)."""
    if hat in UNDER and d:
        cv.shape(peg_hair(hx, hy, hr, d), col if col is not None else hair_tone(hx, skin), bevel=hr * 0.3, gloss=0.3, shadow=0, outline=ol, ow=max(0.002, 0.03 * hr))


def wear(cv, kind, hx, hy, hr, d, col, ol=0.45, skin=None):
    """Cloth or a wig round a head seen from the side, on a head with its face that is there already: wig, fullwig (17th century, judges), hood, cloth, coif,
    veil, scarf, bonnet, turban.  Returns the mask."""
    d = d if d else 1
    kind = {'cloth': 'scarf'}.get(kind, kind)
    q = lambda x, y: (hx + d * x * hr, hy + y * hr)
    Q = lambda pts: [q(x, y) for x, y in pts]
    ow = max(0.002, 0.03 * hr)
    fine = hr * U * SCALE > 5
    sh = lambda m, c, b, s=0.0, g=0.2: cv.shape(m, c, bevel=hr * b, gloss=g, shadow=s, outline=ol, ow=ow)
    lite = lighten(col, 0.10) if _one(col) else col
    if kind == 'bonnet':
        a, b = curve_m(Q(_CAPE), 5), curve_m(Q(_BRIM), 5)
        sh(a, col, 0.5)
        folds(cv, a, [Q([(-0.05, -1.0), (-0.6, -0.75), (-0.95, -0.2)]), Q([(-0.05, -0.6), (-0.55, -0.3), (-0.8, 0.25)]), Q([(-0.05, -0.1), (-0.4, 0.15), (-0.55, 0.6)])], 0.14 * hr, 0.30)
        sh(b, lite, 0.16, 0.18)
        r = tube(Q([(-0.10, 0.80), (0.12, 1.12), (0.42, 1.18)]), [0.16 * hr, 0.14 * hr, 0.12 * hr])
        sh(r, darken(col, 0.25) if _one(col) else col, 0.06)
        return union(a, b)
    m = curve_m(Q(_WEAR[kind]), 5)
    if kind == 'wig':
        t = tube(Q([(-0.92, 0.45), (-1.18, 0.95), (-1.14, 1.60)]), [0.34 * hr, 0.30 * hr, 0.14 * hr])
        cv.over(darken(col, 0.12) if _one(col) else col, np.clip(2.6 * blur(peg_hair(hx, hy, hr, d), 0.05 * hr), 0, 1))
        sh(t, col, 0.14, 0.12, 0.25)
        sh(m, col, 0.34, 0.12, 0.3)
        if fine:
            folds(cv, m, [Q([(0.55, -0.74), (0.0, -0.95), (-0.6, -0.72), (-0.95, -0.2)]), Q([(0.30, -0.64), (-0.15, -0.66), (-0.62, -0.35), (-0.85, 0.2)])], 0.11 * hr, 0.26)
        for x, y, a in ((-0.30, 0.10, 0.31), (-0.38, 0.42, 0.28)):
            x, y = q(x, y)
            sh(rot(ell(x, y, a * hr, 0.155 * hr), -8 * d, x, y), lite, 0.14, 0.14, 0.35)
        k = union(poly(Q([(-1.06, 0.72), (-1.42, 0.52), (-1.40, 0.92)])), poly(Q([(-1.06, 0.72), (-0.72, 0.62), (-0.78, 0.98)])), ell(*q(-1.06, 0.74), 0.13 * hr))
        cv.shape(k, '#1c1a20', bevel=0.06 * hr, gloss=0.3, shadow=0, outline=ol, ow=ow)
        return union(m, t)
    sh(m, col, 0.42 if kind != 'fullwig' else 0.3, 0.22 if kind != 'coif' else 0.1, 0.12 if kind != 'fullwig' else 0.3)
    if not fine:
        return m
    if kind == 'fullwig':
        f = [Q([(-0.05 - 0.02 * i, y), (-0.45, y + 0.10), (-0.95, y + 0.02), (-1.35, y + 0.16)]) for i, y in enumerate((0.15, 0.50, 0.85, 1.20, 1.55, 1.88))]
        folds(cv, m, f + [Q([(0.50, -0.74), (-0.05, -1.05), (-0.75, -0.80), (-1.15, -0.2)]), Q([(0.20, -0.55), (-0.25, -0.62), (-0.75, -0.30), (-1.05, 0.05)])], 0.13 * hr, 0.32)
    elif kind == 'turban':
        folds(cv, m, [Q([(0.96, -0.70), (0.2, -0.85), (-0.55, -0.70), (-1.15, -0.45)]), Q([(0.82, -1.10), (0.1, -1.18), (-0.6, -1.02), (-1.2, -0.75)]), Q([(0.45, -1.46), (-0.05, -1.42), (-0.65, -1.32), (-1.0, -1.15)]),
                      Q([(0.60, -0.44), (0.30, -0.95), (0.35, -1.45)])], 0.13 * hr, 0.36)
    elif kind == 'coif':
        folds(cv, m, [Q([(0.05, -1.1), (-0.30, -0.5), (-0.25, 0.1), (-0.05, 0.7)]), Q([(-0.3, 0.25), (-0.65, 0.15), (-1.0, 0.05)])], 0.09 * hr, 0.26)
    else:                                                # folds round the face, then falling to the shoulders
        folds(cv, m, [Q([(0.35, -1.05), (-0.20, -0.70), (-0.30, 0.0), (-0.12, 0.75)]), Q([(0.0, -1.25), (-0.65, -0.75), (-0.75, 0.05), (-0.55, 1.0)]),
                      Q([(-0.75, -1.1), (-1.08, -0.35), (-1.05, 0.5), (-0.95, 1.2)])], 0.15 * hr, 0.32)
        if kind == 'hood':
            cv.mul(tube(Q([(0.72, -0.74), (0.42, -0.62), (0.10, -0.25), (0.02, 0.35), (0.14, 0.88), (0.48, 1.14)]), [0.10 * hr] * 6) * m, 0.30)
    return m


def wear_m(kind, hx, hy, hr, d=1):
    """(mask behind the head, mask on the head) of the cloth and wigs that wear() draws, for figures that draw the parts themselves."""
    kind = {'cloth': 'scarf'}.get(kind, kind)
    q = lambda x, y: (hx + d * x * hr, hy + y * hr)
    Q = lambda pts: [q(x, y) for x, y in pts]
    if kind == 'bonnet':
        return None, union(curve_m(Q(_CAPE), 5), curve_m(Q(_BRIM), 5))
    m = curve_m(Q(_WEAR[kind]), 5)
    if kind == 'wig':
        return tube(Q([(-0.92, 0.45), (-1.18, 0.95), (-1.14, 1.60)]), [0.34 * hr, 0.30 * hr, 0.14 * hr]), union(m, ell(*q(-0.30, 0.10), 0.31 * hr, 0.155 * hr), ell(*q(-0.38, 0.42), 0.28 * hr, 0.155 * hr))
    return None, m


def street(cv, x, base, s, col, hat='hair', hatc='#1c1a1e', skin='#e0b090', hairc=None, front=False, sh=0.25, ol=0.5, d=1):
    """A person in a long coat standing in the street, from behind (or from the front): x, base = the feet, s = the height without the hat."""
    hr = 0.086 * s
    hx, hy = x + 0.006 * s * d, base - 0.90 * s
    hairc = hairc if hairc is not None else hair_tone(x, skin)
    ow = max(0.0025, 0.004 * s / 0.2)
    dk = darken(col, 0.45) if _one(col) else col
    shoes = union(*[ell(x + g * 0.055 * s, base - 0.012 * s, 0.045 * s, 0.022 * s) for g in (-1, 1)])
    legs = union(*[tube([(x + g * 0.05 * s, base - 0.30 * s), (x + g * 0.056 * s, base - 0.03 * s)], [0.085 * s, 0.060 * s]) for g in (-1, 1)])
    cv.shape(legs, dk, bevel=0.03 * s, gloss=0.1, shadow=sh, outline=ol, ow=ow)
    cv.shape(shoes, '#1a1512', bevel=0.015 * s, gloss=0.3, shadow=0, outline=ol, ow=ow)
    for g in (-1, 1):
        a = [(x + g * 0.135 * s, base - 0.735 * s), (x + g * 0.185 * s, base - 0.56 * s), (x + g * 0.165 * s, base - 0.40 * s)]
        cv.shape(ell(a[2][0], a[2][1] + 0.012 * s, 0.026 * s, 0.032 * s), skin, bevel=0.012 * s, gloss=0.1, shadow=0, outline=ol, ow=ow)
        cv.shape(tube(a, [0.085 * s, 0.078 * s, 0.062 * s]), darken(col, 0.06) if _one(col) else col, bevel=0.03 * s, gloss=0.15, shadow=sh * 0.6, outline=ol, ow=ow)
    m = curve_m([(x + u * s, base + v * s) for u, v in _both([(0, -0.815), (-0.07, -0.80), (-0.150, -0.755), (-0.158, -0.66), (-0.128, -0.52), (-0.138, -0.38), (-0.172, -0.155), (0, -0.135)])], 5)
    cv.shape(m, col, bevel=0.045 * s, gloss=0.18, shadow=sh * 0.5, outline=ol, ow=ow)
    folds(cv, m, [[(x, base - 0.78 * s), (x + 0.004 * s, base - 0.5 * s), (x, base - 0.14 * s)]] + [[(x + g * 0.05 * s, base - 0.46 * s), (x + g * 0.075 * s, base - 0.32 * s), (x + g * 0.09 * s, base - 0.15 * s)] for g in (-1, 1)], 0.022 * s, 0.32)
    top = {'broad': lambda: union(ell(hx, hy - hr * 0.62, hr * 1.85, hr * 0.27), ell(hx, hy - hr * 0.80, hr * 0.95, hr * 0.62) * band(-1, hy - hr * 0.6)),
           'top': lambda: union(rect(hx - hr * 0.78, hy - hr * 2.2, hx + hr * 0.78, hy - hr * 0.6), ell(hx, hy - hr * 0.62, hr * 1.35, hr * 0.22)),
           'cap': lambda: ell(hx, hy - hr * 0.62, hr * 1.12, hr * 0.60) * band(-1, hy - hr * 0.34)}.get(hat)
    return union(m, bust(cv, x, base - 0.80 * s, 0.30 * s, 0.13 * s, hx, hy, hr, col, skin, hairc, hat, hatc, None, top() if top else None, front, sh, ol, d, 0, body=False))


def tonsure_m(hx, hy, hr, d):
    """A monk's ring of hair: the crown of the head stays bare."""
    return sub(peg_hair(hx, hy, hr, d), ell(hx - 0.04 * d * hr, hy - 1.16 * hr, 1.05 * hr, 0.56 * hr))


def put_on(cv, kind, top, col, hx, hy, hr, d, skin):
    """A round-8 hat (its mask is `top`) on a head that is there already: hair shows below hats; cloth and wigs get their folds and rolls."""
    if kind in CLOTH:
        wear(cv, kind, hx, hy, hr, d, col)
        return
    under(cv, hx, hy, hr, d, skin, kind)
    cv.shape(top, col, bevel=hr * 0.35, gloss=0.3, shadow=0, outline=0.45, ow=max(0.002, 0.03 * hr))


HAIRY = ('hair', 'long', 'bun', 'tonsure')


def busts(cv, xs, y, s, coats, hats, hatcs, skins, sh, ol, dim, jit, look, hat_m, hairs, hatc, front=None):
    """A row of head-and-shoulder figures: from behind if the row stands in the lower part of the picture and looks into the scene, else from
    the front.  Takes the same random numbers from cv.rng as the first version (icons_r8_threads_a.busts)."""
    rng, r2 = cv.rng, _rng(cv, 977)
    front = (y < 0.62) if front is None else front
    dk = (lambda c: darken(c, dim)) if dim else (lambda c: c)
    allm = Z()
    for x in xs:
        x += rng.uniform(-jit, jit) * s
        yy = y + rng.uniform(-jit, jit) * s * 0.5
        c = coats[int(rng.integers(len(coats)))]
        w = s * rng.uniform(0.40, 0.50)
        hr = s * rng.uniform(0.18, 0.21)
        hx, hy = x + look * hr * 0.3, yy - s * 0.42
        sk = skins[int(rng.integers(len(skins)))]
        k = hats[int(rng.integers(len(hats)))]
        b = t = None
        d, hc = 1, hairs[int(r2.integers(len(hairs)))]
        own = hc
        if k:
            hc = hatcs.get(k) if hatcs else None
            if hc is None:
                hc = hairs[int(rng.integers(5))] if k in HAIRY else hatc.get(k, c if k == 'hood' else '#2a2a2a')
            d = 1 if rng.random() < 0.5 else -1
            b, t = hat_m(hx, hy, hr, k, d) if k not in CLOTH else (None, None)
            if k in HAIRY:
                own = hc
                b = b if front and k == 'long' else None
            elif k in ('wig', 'veil', 'bonnet') and not front:
                b = None
        allm = union(allm, bust(cv, x, yy, s, w, hx, hy, hr, dk(c), dk(sk), dk(own), k or 'hair', dk(hc), b, t, front, sh, ol, d, int(r2.integers(2))))
    return allm



# ================================================================================================ people standing upright or sitting at a table, from behind or from the front
PEOPLE = ('#e2b48e', '#a8744c', '#6a4630', '#f0caa4', '#c08c62', '#d8a47a')


def lum(c):
    return float(C(c) @ np.float32([0.3, 0.59, 0.11])) if _one(c) else 0.5


def who(x, k=0):
    """(skin, colour of the hair, way to wear it) of a person in a group, chosen by the place: the same in every picture."""
    r = np.random.default_rng(int(abs(x) * 99991) * 31 + int(k) * 977 + 5)
    skin = PEOPLE[int(r.integers(len(PEOPLE)))]
    t = ('#17110e', '#1f1712', '#2a201a', '#1a1512') if lum(skin) < 0.42 else ('#2a1c14', '#3a281a', '#5c4630', '#7a5230', '#a88450', '#77716a', '#1c1512')
    return skin, t[int(r.integers(len(t)))], ('hair', 'long', 'hair', 'bun', 'hair', 'long', 'hair')[int(r.integers(7))]


def vary(c, k, a=0.08):
    """The cloth of the k-th person of a group that is dressed alike: a little lighter or darker, warmer or cooler."""
    if not _one(c):
        return c
    r = np.random.default_rng(int(k) * 7907 + 11)
    return np.clip(C(c) * (1 + r.uniform(-1.6 * a, 1.6 * a)) + np.float32(r.uniform(-a, a, 3)) * 0.35, 0, 1).astype(np.float32)


def elbow(a, b, L, out):
    """The elbow of an arm of length L from the shoulder a to the hand b (v up); out = -1 / 1: the side it points to."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    D = math.hypot(dx, dy) or 1e-6
    h = max(math.sqrt(max(0.0, (0.5 * L) ** 2 - (0.5 * D) ** 2)) if D < L else 0.0, 0.035 * L)
    nx, ny = -dy / D, dx / D
    if nx * out - 0.6 * ny < 0:
        nx, ny = -nx, -ny
    return a[0] + 0.5 * dx + nx * h, a[1] + 0.5 * dy + ny * h


class _Blind:
    """a canvas that draws nothing: stand() then only makes its masks"""
    def __getattr__(self, name):
        return lambda *a, **k: None


def stand(cv, x, base, s, coat, legs=None, skin='#e0b090', hairc=None, kind='hair', hatc=None, front=False, la=None, ra=None, robe=False, ang=0.0, helm=None,
          visor=None, pack=None, feet=(-0.062, 0.062), hr=0.078, sh=0.25, ol=0.5, shoes='#1c1714', gloves=None, gloss=0.14, belt=None, trim=None, before='',
          d=1, mood=0, ground=True):
    """An upright person seen from behind (or from the front): head with hair, jacket, trousers and shoes, or a gown (robe=True), or a pressure suit (helm = colour of
    the helmet, visor = colour of its window, None from behind, pack = colour of the pack on the back).
    x, base: between the feet; s: the height.  la, ra = the arm on the left / right side of the picture: None = hanging, (u, v) = place of the hand, ((u, v), (u, v)) =
    elbow and hand; u to the right, v up from the feet, both in body heights.  before: 'l', 'r', 'lr' = these arms lie behind the body.  feet: u (or (u, v)) of the left and
    the right foot.  ang: turned counter-clockwise about the hips (people who float).  trim: colour of a hem, a stole (gown) or of the stripes (suit).  kind: as for bust().
    Returns (mask without the head, mask of the head, left hand, right hand, (hx, hy), radius of the head)."""
    blind = cv is None
    cv = _Blind() if blind else cv
    fold = (lambda *a: None) if blind else (lambda m, segs, w, a: folds(cv, m, segs, w, a))
    size = s * U * SCALE
    fine, small = size > 95 and not blind, size < 34
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def q(u, v):
        dx, dy = u * s, (0.5 - v) * s
        return x + dx * ca + dy * sa, base - 0.5 * s - dx * sa + dy * ca

    Q = lambda pts: [q(u, v) for u, v in pts]
    suit = helm is not None
    fat = 1.16 if suit else 1.0
    ow = max(0.0022, 0.011 * s)
    plain = _one(coat)
    legs = legs if legs is not None else (coat if suit or not plain else darken(coat, 0.38))
    dkc = darken(coat, 0.42) if plain else '#26221e'
    hairc = hairc if hairc is not None else hair_tone(x, skin)
    foot = [(g,) + (tuple(f) if isinstance(f, (tuple, list)) else (f, 0.0)) for g, f in zip((-1, 1), feet)]
    if ground and not ang and not blind:
        cv.mul(blur(ell(x + 0.02 * s, base + 0.004 * s, 0.21 * s, 0.026 * s), 0.016 * s), 0.32)
    allm = Z()

    def bandm(p0, p1, w):
        return tube(Q([p0, p1]), [w * s, w * s])

    # ---- legs and shoes
    if not robe:
        lm = [tube(Q([(0.050 * g, 0.475), (0.5 * (0.052 * g + fu) + 0.010 * g, 0.5 * (0.47 + fv) + 0.02), (fu, fv + 0.045)]), [0.128 * s * fat, 0.098 * s * fat, 0.074 * s * fat]) for g, fu, fv in foot]
        boot = '#4a4e56' if suit and shoes == '#1c1714' else shoes
        sm = [tube(Q([(fu, fv + (0.050 if suit else 0.032)), (fu + 0.014 * g, fv + (0.012 if front else 0.019))]), [0.076 * s * fat, (0.080 if front else 0.068) * s * fat]) for g, fu, fv in foot]
        if small:
            cv.shape(union(*lm, *sm), legs, bevel=0.036 * s, gloss=0.1, shadow=sh, outline=ol, ow=ow)
            cv.over(boot, union(*sm) * 0.8)
        else:
            for m_ in sm:
                cv.shape(m_, boot, bevel=0.022 * s, gloss=0.35, shadow=sh * 0.5, outline=ol, ow=ow)
            for m_, (g, fu, fv) in zip(lm, foot):
                cv.shape(m_, legs, bevel=0.036 * s, gloss=0.10, shadow=sh, outline=ol, ow=ow)
                ku, kv = 0.5 * (0.052 * g + fu) + 0.010 * g, 0.5 * (0.47 + fv) + 0.02
                if suit:
                    for t in (0.28, 0.62):
                        cv.mul(bandm((ku - 0.055 + (fu - ku) * t, kv + (fv - kv) * t), (ku + 0.055 + (fu - ku) * t, kv + (fv - kv) * t), 0.010) * m_, 0.35)
                elif fine:
                    fold(m_, [Q([(ku - 0.045, kv + 0.022), (ku, kv + 0.006), (ku + 0.045, kv + 0.020)]), Q([(ku - 0.040, kv - 0.016), (ku + 0.004, kv - 0.030)]),
                                   Q([(fu - 0.034, fv + 0.105), (fu + 0.002, fv + 0.088), (fu + 0.034, fv + 0.100)]), Q([(0.055 * g, 0.42), (0.060 * g, 0.35)])], 0.013 * s, 0.30)
        allm = union(allm, *lm, *sm)
    elif front and not small:
        sm = union(*[tube(Q([(g * 0.050, 0.024), (g * 0.060, 0.004)]), [0.062 * s, 0.066 * s]) for g in (-1, 1)])
        cv.shape(sm, shoes, bevel=0.02 * s, gloss=0.35, shadow=sh * 0.5, outline=ol, ow=ow)
        allm = union(allm, sm)

    # ---- arms
    def arm(g, spec, dk):
        a = (g * 0.128 * fat, 0.752)
        if spec is None:
            e, h = (g * (0.176 + 0.02 * suit), 0.600), (g * (0.168 + 0.02 * suit), 0.436)
        elif isinstance(spec[0], (tuple, list)):
            e, h = spec[0], spec[-1]
        else:
            h, e = spec, elbow(a, spec, 0.35, g)
        L = math.hypot(h[0] - e[0], h[1] - e[1]) or 1e-6
        ux, uy = (h[0] - e[0]) / L, (h[1] - e[1]) / L
        back = 0.078 if robe else 0.026
        tip = (h[0] - back * ux, h[1] - back * uy)
        w = (0.102, 0.112, 0.138) if robe else (0.098 * fat, 0.084 * fat, 0.066 * fat)
        m_ = tube(Q([a, e, tip]), [k * s for k in w])
        gl = gloves if gloves is not None else ((dkc if suit else skin))
        hm = palm_m([q(*e), q(*h)], 0.072 * s * fat, g) if size > 40 else ell(*q(*h), 0.031 * s * fat)
        if robe:                                                  # the wrist in the wide sleeve
            hm = union(hm, tube(Q([(h[0] - 0.10 * ux, h[1] - 0.10 * uy), h]), [0.046 * s, 0.042 * s]))
        cv.shape(hm, gl, bevel=0.018 * s, gloss=0.12, shadow=sh * 0.4, outline=ol, ow=ow)
        cv.shape(m_, darken(coat, dk) if plain and dk else coat, bevel=0.036 * s, gloss=gloss, shadow=sh * 0.7, outline=ol, ow=ow)
        if fine and not suit:
            nx, ny = -uy, ux
            fold(m_, [Q([(e[0] - nx * 0.034 - ux * 0.02, e[1] - ny * 0.034 - uy * 0.02), (e[0] + ux * 0.012, e[1] + uy * 0.012), (e[0] + nx * 0.030 + ux * 0.03, e[1] + ny * 0.030 + uy * 0.03)]),
                           Q([(a[0] + 0.35 * (e[0] - a[0]) - nx * 0.03, a[1] + 0.35 * (e[1] - a[1]) - ny * 0.03), (a[0] + 0.5 * (e[0] - a[0]) + nx * 0.012, a[1] + 0.5 * (e[1] - a[1]) + ny * 0.012)])], 0.012 * s, 0.30)
            c_ = w[2] * 0.5 - 0.002
            end = (tip[0] + 0.7 * c_ * ux * robe, tip[1] + 0.7 * c_ * uy * robe)
            cv.mul(tube(Q([(end[0] - nx * c_, end[1] - ny * c_), (end[0] + nx * c_, end[1] + ny * c_)]), [(0.022 if robe else 0.007) * s] * 2) * m_, 0.45 if robe else 0.35)
        elif suit and not small:
            nx, ny = -uy, ux
            c = lambda t: (e[0] + (h[0] - e[0]) * t, e[1] + (h[1] - e[1]) * t)
            for t, col in ((0.02, dkc), (0.72, trim if trim is not None else dkc)):
                p = c(t)
                cv.over(col, bandm((p[0] - nx * 0.05, p[1] - ny * 0.05), (p[0] + nx * 0.05, p[1] + ny * 0.05), 0.016) * m_ * 0.7)
        return union(m_, hm), q(*h)

    hands = {}
    for g, spec, key in ((-1, la, 'l'), (1, ra, 'r')):
        if key in before:
            m_, hands[key] = arm(g, spec, 0.12)
            allm = union(allm, m_)

    # ---- body
    if robe:
        half = [(0, 0.822), (-0.052, 0.812), (-0.112, 0.792), (-0.150, 0.750), (-0.148, 0.66), (-0.134, 0.55), (-0.146, 0.36), (-0.176, 0.12), (-0.187, 0.024), (-0.09, 0.010), (0, 0.006)]
    elif suit:
        half = [(0, 0.830), (-0.07, 0.826), (-0.135, 0.80), (-0.170, 0.745), (-0.168, 0.64), (-0.150, 0.54), (-0.146, 0.46), (-0.140, 0.42), (0, 0.405)]
    else:
        half = [(0, 0.822), (-0.052, 0.812), (-0.112, 0.792), (-0.148, 0.752), (-0.147, 0.68), (-0.124, 0.575), (-0.121, 0.50), (-0.133, 0.432), (-0.06, 0.422), (0, 0.420)]
    m = curve_m(Q(_both(half)), 5)
    cv.shape(m, coat, bevel=0.048 * s, gloss=gloss + 0.2 * suit, shadow=sh * 0.6, outline=ol, ow=ow)
    if robe and not small:
        r = np.random.default_rng(int(abs(x) * 7919) + 3)
        segs = []
        for u in (-0.105, -0.052, 0.004, 0.058, 0.108):
            t = r.uniform(0.42, 0.62)
            segs.append(Q([(u * 0.80, t), (u * 1.05 + 0.01 * math.sin(9 * u), 0.5 * t), (u * 1.45, 0.02)]))
        fold(m, segs + [Q([(-0.10, 0.70), (-0.075, 0.60), (-0.085, 0.50)]), Q([(0.10, 0.70), (0.075, 0.60), (0.085, 0.50)])], 0.020 * s, 0.34)
        if trim is not None:                                      # a stole over both shoulders, or down the back
            st = union(*[tube(Q([(g * 0.062, 0.806), (g * 0.066, 0.62), (g * 0.070, 0.30)]), [0.040 * s, 0.044 * s, 0.050 * s]) for g in (-1, 1)]) if front else tube(Q([(-0.085, 0.800), (0, 0.735), (0.085, 0.800)]), [0.044 * s, 0.050 * s, 0.044 * s])
            cv.shape(st * m, trim, bevel=0.010 * s, gloss=0.35, shadow=0.15, outline=0.4, ow=ow * 0.7)
            cv.over(trim, tube(Q([(-0.18, 0.030), (0, 0.016), (0.18, 0.030)]), [0.022 * s] * 3) * m * 0.85)
    elif suit and not small:
        if pack is not None and not front:
            pm = robe_m(Q([(-0.105, 0.800), (0.105, 0.800), (0.112, 0.535), (-0.112, 0.535)]))
            cv.shape(pm, pack, bevel=0.030 * s, gloss=0.4, shadow=sh, outline=ol, ow=ow)
            cv.mul(union(bandm((-0.10, 0.655), (0.10, 0.655), 0.008), bandm((0, 0.655), (0, 0.55), 0.006)) * pm, 0.40)
            cv.over('#ff8a3a', ell(*q(0.062, 0.745), 0.012 * s) * 0.95)
        elif front:                                               # the panel on the chest
            pm = robe_m(Q([(-0.062, 0.700), (0.062, 0.700), (0.062, 0.610), (-0.062, 0.610)]))
            cv.shape(pm, dkc, bevel=0.012 * s, gloss=0.4, shadow=0.15, outline=ol, ow=ow * 0.8)
            cv.over('#8adfff', ell(*q(-0.028, 0.665), 0.014 * s) * 0.9)
            cv.over('#ff9a4a', ell(*q(0.026, 0.665), 0.010 * s) * 0.9)
        if trim is not None:
            cv.over(trim, bandm((-0.16, 0.565), (0.16, 0.565), 0.026) * m * 0.9)
    elif not small and not suit:
        if front:                                                 # shirt, lapels, closing line, buttons
            cv.over(lighten(coat, 0.62) if plain else '#e8e2d6', poly(Q([(-0.036, 0.825), (0.036, 0.825), (0.004, 0.672), (-0.004, 0.672)])) * m * 0.9)
            lp = union(*[poly(Q([(g * 0.036, 0.826), (g * 0.066, 0.800), (g * 0.052, 0.742), (g * 0.004, 0.664)])) for g in (-1, 1)])
            cv.shape(lp * m, darken(coat, 0.12) if plain else coat, bevel=0.008 * s, gloss=0.12, shadow=0.12, outline=0.35, ow=ow * 0.6)
            fold(m, [Q([(0.0, 0.664), (0.004, 0.55), (0.0, 0.425)])], 0.010 * s, 0.42)
            if fine:
                for v in (0.62, 0.555, 0.49):
                    cv.over(dkc, ell(*q(0.014, v), 0.0065 * s) * 0.9)
        elif plain:                                               # collar, seam of the back, vent
            cv.shape(tube(Q([(-0.050, 0.812), (0, 0.800), (0.050, 0.812)]), [0.026 * s, 0.032 * s, 0.026 * s]) * m, darken(coat, 0.14), bevel=0.008 * s, gloss=0.1, shadow=0.10, outline=0.35, ow=ow * 0.6)
            fold(m, [Q([(0, 0.778), (0.004, 0.62), (0, 0.50)])], 0.008 * s, 0.28)
            cv.mul(tube(Q([(0.002, 0.50), (0.004, 0.424)]), [0.004 * s, 0.009 * s]) * m, 0.45)
        fold(m, [Q([(-0.128, 0.70), (-0.094, 0.62), (-0.104, 0.54)]), Q([(0.128, 0.70), (0.094, 0.62), (0.104, 0.54)]), Q([(-0.118, 0.525), (-0.062, 0.512), (-0.022, 0.520)]),
                      Q([(0.022, 0.505), (0.066, 0.500), (0.118, 0.520)])], 0.014 * s, 0.28)
        if trim is not None:                                      # stripes of a safety jacket
            cv.over(trim, union(bandm((-0.16, 0.60), (0.16, 0.60), 0.024), bandm((-0.16, 0.51), (0.16, 0.51), 0.024)) * m * 0.92)
    if belt is not None:
        cv.over(belt, bandm((-0.17, 0.478), (0.17, 0.478), 0.034) * m * 0.92)
    allm = union(allm, m)

    # ---- head
    hv = 0.885 if suit else 1.0 - 1.22 * hr
    hx, hy = q(0.0, hv)
    R = (0.110 if suit else hr) * s

    def headgear():
        if suit:
            nk = bandm((-0.075, 0.800), (0.075, 0.800), 0.036)
            cv.shape(nk, dkc, bevel=0.012 * s, gloss=0.4, shadow=0, outline=ol, ow=ow)
            hm = ell(hx, hy, R, R * 1.03)
            cv.shape(hm, helm, bevel=R * 0.55, gloss=0.6, shadow=sh * 0.4, outline=ol, ow=ow)
            if visor is not None:
                vx, vy = q(0.018, hv - 0.006)
                v = ell(vx, vy, R * 0.70, R * 0.56)
                cv.shape(union(v) * hm, visor, bevel=R * 0.30, gloss=0.8, shadow=0, outline=0.55, ow=ow)
                if not small:
                    cv.over('#ffffff', blur(tube([(vx - 0.42 * R, vy - 0.10 * R), (vx - 0.26 * R, vy - 0.30 * R), (vx - 0.02 * R, vy - 0.38 * R)], [0.05 * R, 0.11 * R, 0.05 * R]), 0.03 * R) * hm * 0.75)
            elif not small:
                cv.mul(union(tube(Q([(-0.10, hv + 0.012), (0, hv - 0.006), (0.10, hv + 0.012)]), [0.007 * s] * 3), tube(Q([(0, hv + 0.11), (0, hv - 0.09)]), [0.005 * s] * 2)) * hm, 0.28)
            return union(hm, nk)
        if not ang and not blind:
            return bust(cv, x, base - 0.80 * s, 0.30 * s, 0.13 * s, hx, hy, R, coat, skin, hairc, kind, hatc, None, hat_top(kind, hx, hy, R), front, sh, ol, d, mood, body=False)
        o = lambda pts: curve_m(Q([(a * hr, hv - b * hr) for a, b in pts]), 5)
        nk = tube(Q([(0, hv - 0.55 * hr), (0, 0.79)]), [1.02 * R, 1.32 * R])
        cv.shape(nk, darken(skin, 0.10) if _one(skin) else skin, bevel=R * 0.4, gloss=0.1, shadow=0, outline=ol * 0.8, ow=ow)
        skull = o(_both([(0, -1.05), (-0.52, -0.92), (-0.90, -0.32), (-0.92, 0.22), (-0.62, 0.80), (0, 1.06)]))
        cv.shape(skull, skin, bevel=R * 0.5, gloss=0.18, shadow=0.1, outline=ol, ow=ow)
        if front and _one(skin):
            front_face(cv, hx, hy, R, skin, hairc, 0.6 * d if R * U * SCALE > 8 else 0, mood, ang)
            hm = o([(-1.03, 0.16), (-1.0, -0.55), (-0.52, -1.05), (0, -1.18), (0.52, -1.05), (1.0, -0.55), (1.03, 0.16), (0.84, -0.22), (0.60, -0.52), (-0.28 * d, -0.62), (-0.60, -0.48), (-0.84, -0.20)])
        else:
            hm = o([(-0.99, 0.02), (-0.93, -0.52), (-0.50, -1.00), (0, -1.13), (0.50, -1.00), (0.93, -0.52), (0.99, 0.02), (0.80, 0.46), (0.55, 0.84), (0, 0.92), (-0.55, 0.84), (-0.80, 0.46)])
        if kind == 'long':
            hm = union(hm, o(_both([(0, -0.4), (-0.99, -0.1), (-1.06, 0.8), (-0.92, 1.6), (-0.45, 1.9), (0, 1.85)]))) if not front else hm
        knot = ell(*q(0, hv + (1.14 if front else 0.42) * hr), 0.44 * R, 0.40 * R) if kind == 'bun' else None
        if knot is not None and front:
            cv.shape(knot, darken(hairc, 0.10), bevel=R * 0.25, gloss=0.3, shadow=0, outline=ol * 0.8, ow=ow * 0.8)
        if kind != 'bald':
            cv.shape(hm, hairc, bevel=R * 0.4, gloss=0.3, shadow=0, outline=ol * 0.8, ow=ow * 0.8)
        if knot is not None:
            if not front:
                cv.shape(knot, lighten(hairc, 0.05), bevel=R * 0.25, gloss=0.35, shadow=0.15, outline=ol, ow=ow * 0.8)
            hm = union(hm, knot)
        return union(nk, skull, hm if kind != 'bald' else Z())

    late = [key for key in 'lr' if key not in before]
    if front or not late:
        hm = headgear()
    for g, spec, key in ((-1, la, 'l'), (1, ra, 'r')):
        if key in late:
            m_, hands[key] = arm(g, spec, 0.05)
            allm = union(allm, m_)
    if not front and late:
        hm = headgear()
    return allm, hm, hands['l'], hands['r'], (hx, hy), R


def hat_top(kind, hx, hy, hr):
    """The mask of a hat on a head seen from behind or from the front (None: no such hat)."""
    if kind == 'broad':
        return union(ell(hx, hy - hr * 0.62, hr * 1.85, hr * 0.27), ell(hx, hy - hr * 0.80, hr * 0.95, hr * 0.62) * band(-1, hy - hr * 0.6))
    if kind == 'top':
        return union(rect(hx - hr * 0.78, hy - hr * 2.2, hx + hr * 0.78, hy - hr * 0.6), ell(hx, hy - hr * 0.62, hr * 1.35, hr * 0.22))
    if kind == 'cap':
        return ell(hx, hy - hr * 0.62, hr * 1.12, hr * 0.60) * band(-1, hy - hr * 0.34)
    if kind == 'hard':                                                   # a safety helmet
        return union(ell(hx, hy - hr * 0.42, hr * 1.16, hr * 0.92) * band(-1, hy - hr * 0.36), rrect(hx - hr * 1.30, hy - hr * 0.46, hx + hr * 1.30, hy - hr * 0.26, hr * 0.09))
    return None


def sit(cv, x, base, s, coat, skin='#e0b090', hairc=None, kind='hair', hatc=None, front=False, sh=0.25, ol=0.5, d=1, mood=0, cut=True, headset=None, wide=1.0):
    """Head and shoulders of somebody at a table or in the row in front: x, base = middle of the lower edge (nothing is drawn below it), s = the size of the 'seat'
    figures of round 9: the head at base - 0.70 s, the shoulders at base - 0.47 s, 0.5 s wide.  headset: colour of headphones.  Returns the mask."""
    y = int(round(base * U))
    keep = cv.img[y:].copy() if cut and 0 < y < H else None
    hx, hy, hr = x, base - 0.70 * s, 0.108 * s
    hairc = hairc if hairc is not None else hair_tone(x, skin)
    m = bust(cv, x, base - 0.467 * s, 0.555 * s, 0.25 * s * wide, hx, hy, hr, coat, skin, hairc, kind, hatc, None, hat_top(kind, hx, hy, hr), front, sh, ol, d, mood)
    if headset is not None:
        cv.shape(tube([(hx - 1.06 * hr, hy + 0.06 * hr), (hx - 0.96 * hr, hy - 0.66 * hr), (hx, hy - 1.24 * hr), (hx + 0.96 * hr, hy - 0.66 * hr), (hx + 1.06 * hr, hy + 0.06 * hr)], [0.20 * hr] * 5),
                 headset, bevel=0.06 * hr, gloss=0.4, shadow=0.1, outline=ol, ow=max(0.002, 0.03 * hr))
        cv.shape(union(ell(hx - 1.04 * hr, hy + 0.16 * hr, 0.24 * hr, 0.38 * hr), ell(hx + 1.04 * hr, hy + 0.16 * hr, 0.24 * hr, 0.38 * hr)), darken(headset, 0.25), bevel=0.10 * hr, gloss=0.4, shadow=0.1,
                 outline=ol, ow=max(0.002, 0.03 * hr))
    if keep is not None:
        cv.img = np.concatenate([np.asarray(cv.img[:y], np.float32), keep])
        m = m * (_yy_mask(y))
    return m


def behind(cv, y, fn):
    """Draw with fn() what stands behind a table, a rail or a wall whose upper edge lies at y: below it nothing changes.  Returns what fn() returns."""
    j = int(round(y * U))
    keep = cv.img[j:].copy() if 0 < j < H else None
    r = fn()
    if keep is not None:
        cv.img = np.concatenate([np.asarray(cv.img[:j], np.float32), keep])
    return r


def _yy_mask(y):
    k = np.ones((H, 1), np.float32)
    k[y:] = 0
    return k


def sit_m(x, base, s, k=0):
    """(shoulders, head) of the figure that sit() draws, as masks"""
    y = int(round(base * U))
    hx, hy, hr = x, base - 0.70 * s, 0.108 * s
    yy, S = base - 0.467 * s, 0.555 * s
    m = union(shoulders_m(x, yy, S, 0.25 * s), tube([(hx, hy + hr * 0.55), (x, yy - 0.02 * S)], [hr * 1.02, hr * 1.5]))
    hm, ears, hair_ = back_head_m(hx, hy, hr)
    kind = who(x, k)[2]
    h = union(hm, ears, hair_)
    if kind == 'long':
        h = union(h, curve_m([(hx + a * hr, hy + b * hr) for a, b in _both([(0, -0.4), (-0.99, -0.1), (-1.06, 0.8), (-0.92, 1.7), (-0.45, 2.05), (0, 1.95)])], 4))
    elif kind == 'bun':
        h = union(h, ell(hx, hy - 1.18 * hr, 0.46 * hr, 0.42 * hr))
    return (m * _yy_mask(y), h * _yy_mask(y)) if 0 < y < H else (m, h)


def stand_m(x, base, s, k=0, **kw):
    """(body, head) of the figure that stand() draws, as masks"""
    r = stand(None, x, base, s, '#000000', kind=who(x, k)[2], **kw)
    return r[0], r[1]


def chair(cv, x, base, s, coat, skin='#e0b090', hairc=None, kind='hair', hatc=None, sh=0.25, ol=0.5, d=1, robe=True, trim=None):
    """Somebody sitting on a chair, seen from the front, in a gown (robe) or in trousers; s = the height standing.  The seat lies at 0.27 s.  Returns the mask."""
    size = s * U * SCALE
    ow = max(0.0022, 0.011 * s)
    q = lambda u, v: (x + u * s, base - v * s)
    Q = lambda pts: [q(u, v) for u, v in pts]
    hairc = hairc if hairc is not None else hair_tone(x, skin)
    sm = union(*[tube(Q([(g * 0.062, 0.030), (g * 0.070, 0.008)]), [0.070 * s, 0.074 * s]) for g in (-1, 1)])
    cv.shape(sm, '#1c1714', bevel=0.02 * s, gloss=0.35, shadow=sh * 0.5, outline=ol, ow=ow)
    if robe:
        low = curve_m(Q(_both([(0, 0.390), (-0.11, 0.392), (-0.166, 0.355), (-0.176, 0.300), (-0.160, 0.215), (-0.158, 0.12), (-0.172, 0.034), (-0.08, 0.018), (0, 0.022)])), 5)
        cv.shape(low, coat, bevel=0.040 * s, gloss=0.14, shadow=sh, outline=ol, ow=ow)
        cv.over(lighten(coat, 0.35) if _one(coat) else '#ffffff', blur(union(*[ell(*q(g * 0.092, 0.345), 0.052 * s, 0.020 * s) for g in (-1, 1)]), 0.012 * s) * low * 0.45)
        folds(cv, low, [Q([(g * 0.040, 0.310), (g * 0.034, 0.17), (g * 0.044, 0.03)]) for g in (-1, 1)] + [Q([(g * 0.128, 0.300), (g * 0.112, 0.16), (g * 0.128, 0.03)]) for g in (-1, 1)] + [Q([(0.0, 0.36), (0.004, 0.28)])], 0.018 * s, 0.42)
    else:
        lg = darken(coat, 0.38) if _one(coat) else coat
        low = union(*[tube(Q([(g * 0.050, 0.330), (g * 0.088, 0.300), (g * 0.082, 0.16), (g * 0.068, 0.045)]), [0.125 * s, 0.125 * s, 0.092 * s, 0.072 * s]) for g in (-1, 1)])
        cv.shape(low, lg, bevel=0.036 * s, gloss=0.1, shadow=sh, outline=ol, ow=ow)
    m = curve_m(Q(_both([(0, 0.692), (-0.052, 0.684), (-0.112, 0.664), (-0.146, 0.622), (-0.140, 0.54), (-0.122, 0.44), (-0.128, 0.335), (0, 0.318)])), 5)
    cv.shape(m, coat, bevel=0.045 * s, gloss=0.14, shadow=sh * 0.6, outline=ol, ow=ow)
    if size > 34:
        cv.over(lighten(coat, 0.7) if _one(coat) else '#f0ece2', poly(Q([(-0.030, 0.694), (0.030, 0.694), (0.003, 0.590), (-0.003, 0.590)])) * m * 0.9)
        folds(cv, m, [Q([(0, 0.585), (0.004, 0.46), (0, 0.33)]), Q([(-0.10, 0.57), (-0.080, 0.49), (-0.095, 0.40)]), Q([(0.10, 0.57), (0.080, 0.49), (0.095, 0.40)])], 0.014 * s, 0.32)
    if trim is not None:
        cv.over(trim, tube(Q([(-0.080, 0.676), (-0.050, 0.56), (0.0, 0.50), (0.050, 0.56), (0.080, 0.676)]), [0.016 * s] * 5) * m * 0.95)
    hx, hy, R = x, base - 0.775 * s, 0.078 * s
    hm = bust(cv, x, base - 0.67 * s, 0.30 * s, 0.13 * s, hx, hy, R, coat, skin, hairc, kind, hatc, None, hat_top(kind, hx, hy, R), True, sh, ol, d, 0, body=False)
    allm = union(low, m, sm, hm)
    for g in (-1, 1):                                              # the hands on the knees
        a = Q([(g * 0.122, 0.622), (g * 0.182, 0.478), (g * 0.122, 0.384)])
        t = tube(a, [0.092 * s, 0.088 * s, 0.068 * s])
        cv.shape(t, darken(coat, 0.05) if _one(coat) else coat, bevel=0.034 * s, gloss=0.14, shadow=sh * 0.6, outline=ol, ow=ow)
        cv.shape(ell(*q(g * 0.092, 0.366), 0.036 * s, 0.026 * s), skin, bevel=0.014 * s, gloss=0.12, shadow=0.15, outline=ol, ow=ow)
        allm = union(allm, t)
    return allm


def from_behind(cv, cx, base, s, d, arm, arm2, body, legs=None, skin='#c89a74', hair='#2a1e16', ang=0.0, sh=0.25, ol=0.5, **kw):
    """The person of the older figure functions (d; arm and arm2 in degrees: 0 down, 90 towards d, 160 up, a pair bends the elbow), really seen from behind.  Hair None or
    in the colour of the skin = the hood of a clean suit.  Returns (mask, front hand, (hx, hy), radius of the head)."""
    d = d if d else 1

    def side(a, sg):
        if a is None or (not isinstance(a, tuple) and abs(a) < 26):
            return None
        e, h = _angles(cx, base, s, d, 0.13 * s, 0.0, a, sg)[1:]
        return ((e[0] - cx) / s, (base - e[1]) / s), ((h[0] - cx) / s, (base - h[1]) / s)

    f, b = side(arm, 1), side(arm2, -1)
    la, ra = (b, f) if d > 0 else (f, b)
    before = ('l' if la and la[0][0] > -0.06 else '') + ('r' if ra and ra[0][0] < 0.06 else '')
    hood = hair is None or (_one(hair) and _one(skin) and _near(hair, skin, 0.03))
    r = stand(cv, cx, base, s, body, legs=legs, skin='#d8a882' if hood else skin, hairc=None if hood else hair, kind='hood' if hood else who(float(C(body).sum()) if _one(body) else cx, 1)[2],
              hatc=body if hood else None, la=la, ra=ra, ang=ang, sh=sh, ol=ol, before=before, gloves='#5a86b8' if hood else None, **kw)
    return union(r[0], r[1]), r[3] if d > 0 else r[2], r[4], r[5]
