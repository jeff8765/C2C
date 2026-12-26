"""FutureBuildings icons, work list h: 41 buildings of the orbital cities, third part."""
import math
import cv2
import numpy as np
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP
from icons_r9_port import ghost
from icons_r9_guard import rock, flare, dots, lines, glint, clip_draw

ICONS = {}
tube, smooth = KP.tube, KP.curve_m


def reg(f):
    ICONS[f.__name__] = f
    return f


# ================================================================================================= tools of this list
def F(cx, cy, ang=0.0, s=1.0, d=1):
    """local frame -> picture: u to the right (d = -1: to the left), v down, in units of s, turned by ang degrees counter-clockwise"""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + s * (d * u * ca + v * sa), cy + s * (-d * u * sa + v * ca))


def P(f, pts):
    return [f(u, v) for u, v in pts]


def S(cv, m, col, b=0.02, g=0.35, sh=0.3, ol=0.55, **k):
    cv.shape(m, col, bevel=b, gloss=g, shadow=sh, outline=ol, **k)


def D(cv, m, col, b=0.008, g=0.3, ol=0.4, **k):
    """a detail that lies on another piece: no cast shadow"""
    cv.shape(m, col, bevel=b, gloss=g, shadow=0, outline=ol, **k)


def turned(cv, fn, deg, cx=0.5, cy=0.5, s=1.0, to=None, flip=False):
    """What fn(canvas) paints upright, turned by deg (counter-clockwise) about (cx, cy), scaled by s, mirrored if flip, moved to `to`.
    The light stays at the upper left."""
    to = to or (cx, cy)
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    st = cv.rng.bit_generator.state
    m = -1.0 if flip else 1.0
    out = []
    for bg in (0.0, 1.0):
        c = Canvas(0)
        c.rng.bit_generator.state = st
        c.img[...] = bg
        lx, ly = Canvas.LIGHT
        c.LIGHT = (m * (lx * ca - ly * sa), lx * sa + ly * ca)
        fn(c)
        out.append(c.img.astype(np.float32).copy())
    A, B = out[0], out[1] - out[0]
    x0, y0, x1, y1 = X0 + cx * U, cy * U, X0 + to[0] * U, to[1] * U
    M = np.float32([[s * m * ca, s * sa, x1 - s * (m * x0 * ca + y0 * sa)], [-s * m * sa, s * ca, y1 - s * (-m * x0 * sa + y0 * ca)]])
    fl = cv2.INTER_AREA if s < 0.7 else cv2.INTER_LINEAR
    A = cv2.warpAffine(A, M, (W, H), flags=fl, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    B = cv2.warpAffine(B, M, (W, H), flags=fl, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1))
    cv.img = np.clip(A + B * cv.img, 0, 1).astype(np.float32)


def hsv(h, s, v):
    h = (np.asarray(h) % 1.0) * 6
    f = lambda n: v * (1 - s * np.clip(np.minimum((n + h) % 6, 4 - (n + h) % 6), 0, 1))
    return np.clip(np.stack([f(5.0), f(3.0), f(1.0)], -1), 0, 1).astype(np.float32)


def ball(cx, cy, r, amb=0.25, k=0.95, l=(-0.50, -0.58, 0.64)):
    """coordinates on a ball and its light: dx, dy, dz, light (H x W x 1)"""
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    n = math.sqrt(l[0] ** 2 + l[1] ** 2 + l[2] ** 2)
    lam = np.clip((dx * l[0] + dy * l[1] + dz * l[2]) / n, 0, 1)
    return dx, dy, dz, (amb + k * lam)[..., None].astype(np.float32)


def grains(cv, x, y, r, col, amb=0.42, l=(-0.45, -0.62, 0.64), a=1.0):
    """many small lit balls, drawn in the given order; col: one colour or n x 3"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.broadcast_to(np.asarray(r, float), x.shape)
    col = np.broadcast_to(np.asarray(C(col) if isinstance(col, str) else col, float), (len(x), 3))
    im = cv._own()
    for i in range(len(x)):
        px, py, pr = X0 + x[i] * U, y[i] * U, r[i] * U
        x0, x1, y0, y1 = int(max(0, px - pr - 1)), int(min(W, px + pr + 2)), int(max(0, py - pr - 1)), int(min(H, py + pr + 2))
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = (np.arange(x0, x1) - px) / pr, (np.arange(y0, y1) - py) / pr
        d2 = gx[None, :] ** 2 + gy[:, None] ** 2
        cov = np.clip((1 - np.sqrt(d2)) * pr + 0.5, 0, 1) * a
        lam = np.clip(gx[None, :] * l[0] + gy[:, None] * l[1] + np.sqrt(np.clip(1 - d2, 0, 1)) * l[2], 0, 1)
        c = np.clip(col[i][None, None, :] * (amb + (1.12 - amb) * lam)[..., None] + 0.35 * (lam ** 14)[..., None], 0, 1)
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - cov[..., None]) + c * cov[..., None]


def eye(cv, hx, hy, s, d, skin, k=1.0):
    """eye, brow and mouth for a head of KP.fig that is too small for the kit's own face"""
    if 0.072 * s * k * U * KP.SCALE >= 6.5:
        return
    s = s * k
    q = lambda x, y: (hx + d * x * s, hy + y * s)
    dark = C(skin) * np.float32([0.22, 0.15, 0.14])
    cv.over(dark, ell(*q(0.045, -0.004), 0.0095 * s, 0.0115 * s) * 0.92)
    cv.over(dark, tube([q(0.026, -0.024), q(0.044, -0.030), q(0.061, -0.022)], [0.004 * s, 0.008 * s, 0.004 * s]) * 0.7)
    cv.over(C(skin) * np.float32([0.62, 0.34, 0.32]), tube([q(0.044, 0.047), q(0.067, 0.045)], [0.007 * s, 0.006 * s]) * 0.75)


def hand(cv, f, s, col, spread=1.0, curl=0.0, g=0.3, sh=0.25, wrist=True):
    """an open hand seen from its back: the wrist at (0, 0) of the frame f, fingers up, the thumb at +u; s = length of the hand"""
    w = lambda *q: [k * s for k in q]
    fing = [((0.175, -0.42), (0.265, -0.86), 0.135), ((0.060, -0.46), (0.085, -0.98), 0.140), (((-0.060, -0.45)), (-0.085, -0.93), 0.134), ((-0.170, -0.39), (-0.245, -0.74), 0.118)]
    S(cv, tube(P(f, [(0.10, -0.10), (0.30, -0.24), (0.42 + 0.02 * spread, -0.50)]), w(0.24, 0.165, 0.115)), col, b=0.05 * s, g=g, sh=sh)
    for (a, b, q) in fing:
        m = ((a[0] + b[0]) / 2 + 0.02 * curl, (a[1] + b[1]) / 2)
        b = (a[0] + (b[0] - a[0]) * spread, b[1] + 0.22 * curl)
        S(cv, tube(P(f, [a, m, b]), w(q * 1.05, q, q * 0.78)), col, b=0.05 * s, g=g, sh=sh)
    pal = smooth(P(f, [(-0.16, 0.06), (-0.235, -0.16), (-0.245, -0.38), (-0.17, -0.47), (0.0, -0.50), (0.17, -0.48), (0.245, -0.36), (0.225, -0.14), (0.155, 0.06)]))
    S(cv, pal, col, b=0.07 * s, g=g, sh=0.10, ol=0.28)
    for (a, b, q) in fing:                                                   # knuckles
        cv.add('#ffffff', blur(ell(*f(a[0], a[1] + 0.01), 0.035 * s, 0.028 * s), 0.018 * s) * 0.18)


# ------------------------------------------------------------------------------------------------- 1
@reg
def fb11_membrane_habitat_weave():
    """an inflated module of woven cloth, a corner folded back over its layers, a tear closing with amber gel"""
    cv = Canvas(7360)
    K.space(cv, '#12305a', neb='#2f7f9c', nstars=45)
    cx, cy, tilt = 0.500, 0.530, 17.0
    t = math.radians(tilt)
    ca, sa = math.cos(t), math.sin(t)
    lu, lv = (XN - cx) * ca - (YN - cy) * sa, (XN - cx) * sa + (YN - cy) * ca
    f = F(cx, cy, tilt)
    L, R0, R1 = 0.335, 0.165, 0.292
    e = np.clip(np.abs(lu) / L, 0, 0.9995)
    Ru = R0 + (R1 - R0) * (1 - e ** 2.8) ** 0.55                             # half width of the cushion along its axis
    bar = lambda k: (np.clip((Ru * k - np.abs(lv)) * U / 1.4 + 0.5, 0, 1) * np.clip((L - np.abs(lu)) * U / 1.4 + 0.5, 0, 1)).astype(np.float32)
    # --- steel ends: collars, and the neck to the station on the left
    S(cv, tube(P(f, [(-0.75, 0.0), (-0.34, 0.0)]), [0.21, 0.21]), '#8fa2b4', b=0.05, g=0.7)
    for u, w, c in ((-0.415, 0.40, '#4f6072'), (-0.355, 0.36, '#b4c3d0'), (0.355, 0.36, '#b4c3d0'), (0.400, 0.29, '#4f6072')):
        S(cv, tube(P(f, [(u, -w / 2 + 0.028), (u, w / 2 - 0.028)]), [0.056, 0.056]), c, b=0.020, g=0.8, sh=0.3)
    # --- the corner at the upper right is cut: layers from the inside out
    na = math.radians(-47)
    nx, ny = math.cos(na), math.sin(na)
    X0_, Y0_ = lu - 0.015, lv + 0.035
    al = -X0_ * ny + Y0_ * nx
    d = X0_ * nx + Y0_ * ny + 0.62 * al ** 2
    cut = lambda q: np.clip((q - d) * U / 1.4 + 0.5, 0, 1).astype(np.float32)
    d0 = 0.105
    for q, k, c, g in ((0.9, 0.87, '#1fa79d', 0.7), (d0 + 0.140, 0.915, '#e6edf3', 0.9), (d0 + 0.092, 0.950, '#f7981a', 0.8), (d0 + 0.040, 0.98, '#93452a', 0.2)):
        S(cv, bar(k) * cut(q), c, b=0.020, g=g, sh=0.45)
    # --- the woven cloth
    s_ = np.clip(lv / Ru, -1, 1)
    slope = -np.sign(lu) * (R1 - R0) * 0.55 * 2.8 * e ** 1.8 / L * (1 - e ** 2.8) ** -0.45
    slope = np.clip(slope, -3, 3)
    c_ = 1 / np.sqrt(1 + slope ** 2)
    n1, n2, n3 = -slope * c_, s_ * c_, np.sqrt(np.clip(1 - s_ ** 2, 0, 1)) * c_
    lx, ly, lz = -0.50, -0.62, 0.60
    lam = np.clip((n1 * (lx * ca - ly * sa) + n2 * (lx * sa + ly * ca) + n3 * lz), 0, 1)
    fu, fv = lu / 0.068 + 40.5, np.arcsin(s_) / 0.245 + 40.2
    iu, iv = np.floor(fu), np.floor(fv)
    fu, fv = fu - iu, fv - iv
    top = (iu + iv) % 2 == 0
    pu, pv = np.sin(np.pi * fu), np.sin(np.pi * fv)
    w = np.where(top, np.clip(pv * 1.9, 0, 1) ** 0.6 * (0.50 + 0.50 * pu), np.clip(pu * 1.9, 0, 1) ** 0.6 * (0.50 + 0.50 * pv))
    col = np.where(top[..., None], C('#fff6df'), C('#f0d8a4')) * (0.40 + 0.60 * w)[..., None] * (0.44 + 0.76 * lam)[..., None]
    S(cv, bar(1.0) * cut(d0), np.clip(col, 0, 1).astype(np.float32), b=0.014, g=0.05, sh=0.45, ol=0.6, grad=0)
    # --- the flap that is folded back: its lining, the soft roll of the fold, a seam
    G = lambda a, b: f(0.015 + nx * (d0 - b - 0.62 * a * a) - ny * a, -0.035 + ny * (d0 - b - 0.62 * a * a) + nx * a)
    h0, h1 = -0.252, 0.288
    flap = smooth(P(G, [(h0, 0.0), (-0.15, -0.010), (0.0, -0.012), (0.17, -0.010), (h1, 0.0), (0.220, 0.082), (0.07, 0.140), (-0.06, 0.142), (-0.180, 0.082)]))
    S(cv, flap, agrad('#ffcf92', '#cf7a3c', 60), b=0.030, g=0.25, sh=0.55)
    seam = [(-0.180, 0.050), (-0.10, 0.092), (-0.01, 0.113), (0.08, 0.106), (0.16, 0.078), (0.225, 0.040)]
    for a, b in zip(seam[:-1], seam[1:]):
        for k in (0.10, 0.60):
            cv.mul(tube(P(G, [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), (a[0] + (b[0] - a[0]) * (k + 0.25), a[1] + (b[1] - a[1]) * (k + 0.25))]), [0.010, 0.010]), 0.55)
    S(cv, tube(P(G, [(h0, 0.002), (-0.16, -0.004), (-0.05, -0.006), (0.07, -0.006), (0.18, -0.004), (h1, 0.002)]), [0.018, 0.044, 0.056, 0.056, 0.044, 0.018]), '#fff0d0', b=0.022, g=0.3, sh=0.25)
    for u in (-0.262, -0.176, -0.090):
        x, y = f(u, -0.040 - 0.10 * (u + 0.176) ** 2)
        S(cv, ell(x, y, 0.036), '#aebccb', b=0.012, g=0.9, sh=0.35)
        m = ell(x, y, 0.0225)
        cv.glow(m, '#ffb030', 0.014, 0.5)
        cv.over(rgrad(x - 0.006, y - 0.006, 0.030, '#fff4c0', '#ffa41e'), m)
    # --- the tear in the cloth and the gel that closes it
    q = F(0.470, 0.700, 62, 0.88)
    cv.mul(blur(poly(P(q, [(-0.15, 0.0), (0.0, -0.09), (0.15, 0.0), (0.0, 0.09)])), 0.025), 0.40)
    rip = poly(P(q, [(-0.150, 0.012), (-0.090, -0.022), (-0.055, -0.014), (-0.020, -0.048), (0.030, -0.030), (0.065, -0.044), (0.105, -0.012), (0.165, -0.020), (0.110, 0.014), (0.070, 0.040), (0.025, 0.026), (-0.015, 0.048), (-0.060, 0.022), (-0.100, 0.030)]))
    S(cv, rip, '#2a120a', b=0.006, g=0.0, sh=0, ol=0.7)
    gel = smooth(P(q, [(-0.098, 0.004), (-0.062, -0.030), (-0.020, -0.052), (0.026, -0.040), (0.060, -0.050), (0.092, -0.016), (0.088, 0.016), (0.060, 0.044), (0.024, 0.038), (-0.004, 0.074), (-0.026, 0.056), (-0.056, 0.034), (-0.090, 0.026)]))
    cv.glow(gel, '#ff9a10', 0.035, 0.8)
    S(cv, gel, rgrad(0.455, 0.680, 0.130, '#ffe884', '#e67600'), b=0.030, g=1.0, sh=0.25)
    for a, b, w in (((-0.052, -0.012), 0.022, 0.009), ((0.030, -0.018), 0.018, 0.008)):
        x, y = q(*a)
        cv.over('#fffae6', rot(ell(x, y, b, w), 20, x, y) * 0.95)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 2
@reg
def fb11_vacuum_lithography_hall():
    """an iridescent wafer under a cone of violet light from a lens, open to the stars"""
    cv = Canvas(7361)
    cv.fill(vgrad('#04030a', '#2a1552', 0.0, 0.85))
    K.stars(cv, 60, region=lambda x, y: y < 0.55)
    cx, cy, rx, ry = 0.50, 0.695, 0.400, 0.195
    S(cv, union(ell(cx, cy + 0.085, rx + 0.035, ry + 0.022), rect(cx - rx - 0.035, cy, cx + rx + 0.035, cy + 0.085), ell(cx, cy, rx + 0.035, ry + 0.022)), hgrad('#767c9c', '#1b1b30', 0.1, 0.9), b=0.02, g=0.5)
    D(cv, ell(cx, cy, rx + 0.035, ry + 0.022), '#3b3d58', b=0.010, g=0.4)
    u, v = (XN - cx) / rx, (YN - cy) / ry
    rho, th = np.hypot(u, v), np.arctan2(v, u)
    hue = 0.66 + 0.36 * u + 0.30 * v + 0.13 * np.sin(3.0 * rho + th * 1.0)
    val = 0.70 + 0.30 * np.cos(th - 0.75) ** 2
    wafer = hsv(hue, 0.74, val)
    g = np.minimum(np.abs(u / 0.2 - np.round(u / 0.2)) * 0.2 * rx, np.abs(v / 0.2 - np.round(v / 0.2)) * 0.2 * ry * 1.6)
    S(cv, ell(cx, cy, rx, ry), wafer, b=0.008, g=0.2, sh=0.3, grad=0)
    cv.over('#160a2c', np.clip((0.0042 - g) * U + 0.5, 0, 1) * (rho < 0.955) * 0.62)
    shine = np.clip(np.cos(th * 1.0 + 2.35) ** 24, 0, 1) * np.clip(1 - rho, 0, 1) ** 0.3 * ell(cx, cy, rx, ry)
    cv.add('#ffffff', shine * 0.60)
    # --- the light: a cone down to one bright field
    fx, fy = 0.50, 0.690
    cone = poly([(0.352, 0.330), (0.648, 0.330), (fx + 0.030, fy), (fx - 0.030, fy)])
    cv.glow(cone, '#7a2cff', 0.05, 0.8)
    k = np.clip(1 - np.abs(XN - 0.5) / np.maximum(0.148 - (YN - 0.330) * 0.328, 0.02), 0, 1)
    cv.add('#a45cff', cone * (0.45 + 0.55 * k))
    cv.add('#f0dcff', cone * k ** 2 * 0.75)
    foc = poly([(fx - 0.040, fy - 0.0195), (fx + 0.040, fy - 0.0195), (fx + 0.040, fy + 0.0195), (fx - 0.040, fy + 0.0195)])
    cv.glow(foc, '#b070ff', 0.05, 1.5)
    cv.over('#ffffff', foc)
    # --- the lens column
    st = hgrad('#c2c8dc', '#3a3d58', 0.26, 0.74)
    S(cv, rect(0.325, -0.06, 0.675, 0.095), st, b=0.02, g=0.7)
    S(cv, poly([(0.285, 0.085), (0.715, 0.085), (0.715, 0.175), (0.285, 0.175)]), st, b=0.018, g=0.7)
    D(cv, rect(0.285, 0.115, 0.715, 0.140), '#d8a23a', b=0.006, g=0.8)
    S(cv, poly([(0.310, 0.170), (0.690, 0.170), (0.660, 0.300), (0.340, 0.300)]), st, b=0.018, g=0.7)
    S(cv, ell(0.5, 0.303, 0.170, 0.056), '#6b3ac8', b=0.016, g=1.0, sh=0.2)
    cv.glow(ell(0.5, 0.315, 0.13, 0.03), '#c890ff', 0.03, 1.0)
    cv.over('#efe2ff', ell(0.5, 0.318, 0.125, 0.026) * 0.85)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 3
def pod(cv, x, y, r, d=1, col='#f2f4f4', hair='#3a2416', skin='#d8a078', suit='#d2582a', tool=None):
    """a work pod for one: a ball with a bubble window, the worker in it, two thin arms with claws"""
    f = F(x, y, 0, r, d)
    for v0, e, h in ((0.30, (1.18, 0.05), (1.62, 0.30)), (0.62, (1.12, 0.95), (1.58, 0.72))):
        S(cv, tube(P(f, [(0.55, v0), e, h]), [r * 0.24, r * 0.20, r * 0.16]), '#6a7580', b=r * 0.06, g=0.6, sh=0.25)
        S(cv, ell(*f(*e), r * 0.15), '#e0a020', b=r * 0.06, g=0.6, sh=0.1)
        for q in (-0.20, 0.20):
            S(cv, tube(P(f, [h, (h[0] + 0.20, h[1] + q), (h[0] + 0.38, h[1] + q * 0.4)]), [r * 0.13, r * 0.11, r * 0.07]), '#39424c', b=r * 0.04, g=0.5, sh=0.1)
    S(cv, smooth(P(f, [(-0.70, -0.55), (-1.22, -0.42), (-1.30, 0.0), (-1.22, 0.42), (-0.70, 0.55)])), '#54606c', b=r * 0.12, g=0.5)
    S(cv, ell(x, y, r), col, b=r * 0.35, g=0.7, sh=0.4)
    D(cv, ell(x, y, r) * rot(rect(x - 2 * r, y + 0.52 * r, x + 2 * r, y + 0.72 * r), 0), '#e0a020', b=r * 0.05, g=0.3)
    wx, wy = f(0.22, -0.16)
    win = ell(wx, wy, r * 0.66, r * 0.62)
    S(cv, ell(wx, wy, r * 0.76, r * 0.72), '#4a5562', b=r * 0.08, g=0.7, sh=0.1)
    cv.over('#16324a', win)

    def inside():
        s = r * 0.42 / 0.078
        hx, hy = f(0.22, -0.22)
        S(cv, smooth(P(f, [(-0.55, 0.9), (-0.42, 0.30), (0.0, 0.10), (0.45, 0.14), (0.80, 0.42), (0.9, 0.9)])), suit, b=r * 0.12, g=0.2, sh=0)
        KP.head(cv, hx, hy, s, d, skin)
        KP.hair(cv, hx, hy, s, d, hair)
        eye(cv, hx, hy, s, d, skin)
    clip_draw(cv, win, inside)
    cv.add('#cfeaff', arc(wx, wy, r * 0.54, r * 0.50, 195, 275, r * 0.10, soft=1.5) * 0.65)


@reg
def fb11_fitting_out_basin():
    """a bare hull in yellow light: open panels, a thick bundle of cables goes in, two workers in pods"""
    cv = Canvas(7362)
    cv.fill(rgrad(0.60, 0.14, 1.0, '#fff0b4', '#a05c14', 0.75))
    for q in (0.92, 0.66, 0.46, 0.31):                                       # the ribs of the basin
        S(cv, ring(0.60, 0.14, q, q * 0.92, 0.075 * q), mix('#e0a23c', '#7e4a12', q), b=0.012, g=0.2, sh=0.25, ol=0.4)
    cv.glow(ell(0.60, 0.14, 0.11), '#fff6d4', 0.08, 1.0)
    hull = smooth([(-0.15, 0.475), (0.25, 0.445), (0.55, 0.455), (0.78, 0.520), (0.925, 0.665), (0.80, 0.815), (0.55, 0.895), (0.2, 0.93), (-0.15, 0.93)])
    S(cv, hull, vgrad('#a9c0d2', '#465a6c', 0.44, 0.93), b=0.10, g=0.55, sh=0.4)
    for x in (0.095, 0.655, 0.775):                                          # joints of the plates
        cv.mul(arc(x - 0.08, 0.69, 0.10, 0.30, -80, 80, 0.012) * hull, 0.50)
    cv.mul(line([(0.64, 0.640), (0.90, 0.655)], 0.010) * hull, 0.40)
    # --- the open bay, its door swung up
    S(cv, poly([(0.185, 0.490), (0.605, 0.490), (0.660, 0.375), (0.235, 0.375)]), '#cfdce6', b=0.012, g=0.4, sh=0.4)
    for x in (0.30, 0.42, 0.54):
        cv.mul(line([(x, 0.485), (x + 0.050, 0.382)], 0.012), 0.35)
    S(cv, rrect(0.165, 0.480, 0.625, 0.835, 0.04), '#dfe8ee', b=0.012, g=0.6, sh=0.2)
    bay = rrect(0.190, 0.505, 0.600, 0.810, 0.028)
    cv.over(rgrad(0.40, 0.70, 0.34, '#7a3f16', '#170d0a'), bay)
    for x in (0.235, 0.555):
        S(cv, rect(x - 0.014, 0.505, x + 0.014, 0.810) * bay, '#8d6a3c', b=0.008, g=0.3, sh=0.2)
    S(cv, rect(0.19, 0.735, 0.60, 0.768) * bay, '#8d6a3c', b=0.008, g=0.3, sh=0.2)
    # --- the bundle: five cables as thick as a leg, strapped together, and two bright pipes
    for i, c in enumerate(('#dc3526', '#f6f0e0', '#2a6fdc', '#2fae52', '#f47c12')):
        ex, ey = 0.275 + 0.064 * i, 0.700 + (0.030 if i % 2 else 0.0)
        S(cv, tube([(-0.03 + 0.068 * i, -0.08), (0.020 + 0.068 * i, 0.16), (0.155 + 0.060 * i, 0.345 + 0.016 * i), (0.245 + 0.062 * i, 0.500), (ex, ey)], [0.064] * 5, bend=0.24), c, b=0.022, g=0.6, sh=0.35)
        S(cv, ell(ex, ey + 0.006, 0.037, 0.028), '#d8b64a', b=0.010, g=0.8, sh=0.2)
    S(cv, tube([(-0.015, 0.205), (0.150, 0.190), (0.325, 0.150)], [0.036, 0.036, 0.036]), '#3a2b22', b=0.012, g=0.3, sh=0.3)
    pod(cv, 0.800, 0.300, 0.108, -1, tool=True)
    pod(cv, 0.150, 0.800, 0.118, 1, hair='#1a1410', skin='#9a6844', suit='#2f7f6a')
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 4
@reg
def fb11_freefall_trauma_ward():
    """a patient floats in a clear bubble of gel; the surgeon's gloved hands reach in"""
    cv = Canvas(7363)
    cv.fill(rgrad(0.50, 0.36, 0.85, '#f2fff4', '#74b89a', 0.9))
    for x in (0.02, 0.98):                                                   # soft panels of the ward
        cv.over('#4f9a80', rrect(x - 0.13, -0.1, x + 0.13, 1.1, 0.03) * 0.35)
    S(cv, ell(0.5, -0.02, 0.27, 0.085), '#ffffff', b=0.02, g=0.5, sh=0.15)   # lamp
    cv.glow(ell(0.5, 0.0, 0.24, 0.07), '#ffffff', 0.08, 0.7)
    cx, cy, r = 0.50, 0.420, 0.335
    disc = ell(cx, cy, r, soft=1.2)
    dx, dy, dz, _ = ball(cx, cy, r)
    cv.mul(blur(ell(cx + 0.02, cy + 0.04, r), 0.03), 0.28)
    cv.over(np.clip(C('#e8fff2') * (1 - (1 - dz) ** 2)[..., None] + C('#2f9f86') * ((1 - dz) ** 2)[..., None], 0, 1).astype(np.float32), disc * (0.42 + 0.5 * (1 - dz) ** 1.5))
    skin = '#e0a67e'

    def patient(c):
        s = 0.62
        q = lambda x, y: (0.5 + x * s, 0.5 + y * s)
        pose = {'h': q(0.015, -0.405), 'n': q(0.0, -0.300), 'p': q(0.015, 0.040), 'a2': [q(0.15, -0.17), q(0.29, -0.27)], 'a1': [q(0.13, -0.09), q(0.30, -0.08)],
                'l2': [q(0.125, 0.225), q(0.085, 0.425)], 'l1': [q(0.075, 0.255), q(-0.005, 0.440)], 'dir': 1}
        KP.fig(c, pose, s, '#4a8fd0', legc='#4a8fd0', armc=skin, skin=skin, feet=skin, tw=0.21)
        hx, hy = pose['h']
        KP.hair(c, hx, hy, s, 1, '#5a3218')
        S(c, tube([(hx - 0.045, hy - 0.022), (hx + 0.005, hy - 0.036), (hx + 0.046, hy - 0.026)], [0.020, 0.022, 0.018]), '#ffffff', b=0.006, g=0.1, sh=0, ol=0.4)
        e = lambda x, y: (hx + x * s, hy + y * s)
        c.over('#4a2418', tube([e(0.034, 0.004), e(0.046, 0.009), e(0.058, 0.004)], [0.004, 0.006, 0.004]) * 0.9)              # the eye is closed
        c.over('#a04a3c', tube([e(0.044, 0.047), e(0.067, 0.045)], [0.0045, 0.004]) * 0.8)
        for a, b in (((0.052, 0.335), (0.016, 0.415)),):                     # a bandaged shin
            S(c, tube([q(*a), q(*b)], [0.056, 0.048]), '#ffffff', b=0.014, g=0.1, sh=0, ol=0.5)
    turned(cv, patient, 97, to=(0.495, 0.425))
    # --- the gel in front of the patient: rim, glints, small bubbles
    cv.over('#d8fff0', disc * np.clip(1 - dz, 0, 1) ** 1.6 * 0.42)
    cv.over('#1f8a72', np.clip(1 - np.abs(np.hypot(dx, dy) - 0.985) / 0.022, 0, 1).astype(np.float32) * 0.75)
    cv.add('#ffffff', arc(cx, cy, r * 0.84, r * 0.84, 198, 262, 0.030, soft=2.5) * 0.85)
    cv.add('#ffffff', arc(cx, cy, r * 0.88, r * 0.88, 20, 72, 0.016, soft=2.5) * 0.55)
    for x, y, q in ((0.70, 0.225, 0.016), (0.735, 0.275, 0.010), (0.315, 0.575, 0.012), (0.665, 0.185, 0.008)):
        cv.over('#ffffff', ring(x, y, q, q, 0.006) * 0.8)
    # --- the hands
    glove, sleeve = '#2b86d8', '#3f9c80'
    for d, px, py, ang in ((1, 0.245, 0.800, -30), (-1, 0.755, 0.800, 30)):
        f = F(px, py, ang, 0.300, d)
        S(cv, tube(P(f, [(0.0, 1.30), (0.0, 0.60), (0.0, 0.20)]), [0.21, 0.19, 0.165]), sleeve, b=0.05, g=0.15)
        hand(cv, f, 0.300, glove, g=0.55)
        S(cv, tube(P(f, [(-0.20, 0.13), (0.20, 0.13)]), [0.050, 0.050]), lighten(glove, 0.25), b=0.014, g=0.5, sh=0.15)
        x, y = f(0.0, -0.10)
        cv.add('#ffffff', rot(arc(x, y, 0.098, 0.030, 185, 355, 0.012, soft=1.5), ang, x, y) * 0.75)          # where the glove goes through the skin of the bubble
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 5
@reg
def fb11_exosuit_fitting_bay():
    """a hard suit in a ring frame, the fitter with the tape measures its big glove"""
    cv = Canvas(7364)
    cv.fill(rgrad(0.42, 0.34, 0.95, '#f0c07a', '#5a3216', 0.85))
    for x in np.arange(-0.02, 1.1, 0.155):                                   # boards of the workshop wall
        cv.mul(rect(x, -0.1, x + 0.009, 0.90), 0.40)
    cv.over(vgrad('#7a4a26', '#3a2212', 0.86, 1.0), rect(-0.2, 0.865, 1.2, 1.1))
    S(cv, rect(0.70, 0.235, 1.2, 0.262), '#5a3418', b=0.008, sh=0.4)         # a shelf with two spare helmets
    for x in (0.775, 0.895):
        S(cv, ell(x, 0.185, 0.050, 0.052), '#e9edf0', b=0.02, g=0.8, sh=0.3)
        D(cv, ell(x + 0.004, 0.190, 0.034, 0.030), '#d98f1e', b=0.012, g=0.9)
    cx = 0.385
    S(cv, ring(cx, 0.480, 0.315, 0.400, 0.050), vgrad('#aebccb', '#56667a', 0.08, 0.9), b=0.018, g=0.8, sh=0.4)
    for a in (-150, -30, 150, 30):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        S(cv, tube([(cx + 0.315 * c, 0.48 + 0.400 * s_), (cx + 0.18 * c, 0.48 + 0.25 * s_)], [0.040, 0.030]), '#5f7086', b=0.012, g=0.6)
        S(cv, ell(cx + 0.315 * c, 0.48 + 0.400 * s_, 0.034), '#e0a020', b=0.014, g=0.7, sh=0.2)
    wh, jt = '#f4f3ee', '#8c98a6'
    S(cv, rrect(cx - 0.135, 0.255, cx + 0.135, 0.60, 0.04), '#77848f', b=0.02, g=0.4)                 # life support pack
    for g in (-1, 1):                                                        # legs: ball joints and hard shells
        S(cv, tube([(cx + g * 0.072, 0.625), (cx + g * 0.092, 0.735)], [0.140, 0.128]), wh, b=0.04, g=0.5)
        S(cv, tube([(cx + g * 0.100, 0.800), (cx + g * 0.106, 0.890)], [0.118, 0.112]), wh, b=0.04, g=0.5)
        S(cv, rrect(cx + g * 0.097 - 0.068, 0.752, cx + g * 0.097 + 0.068, 0.796, 0.02), jt, b=0.014, g=0.8, sh=0.2)
        S(cv, smooth([(cx + g * 0.108 - 0.072, 0.960), (cx + g * 0.108 - 0.070, 0.905), (cx + g * 0.108, 0.880), (cx + g * 0.108 + 0.070, 0.905), (cx + g * 0.108 + 0.072, 0.960)]), '#5b6672', b=0.02, g=0.5)
    # left arm hangs, right arm is held out to the fitter
    S(cv, tube([(cx - 0.165, 0.385), (cx - 0.215, 0.480)], [0.112, 0.104]), wh, b=0.035, g=0.5)
    S(cv, tube([(cx - 0.228, 0.555), (cx - 0.225, 0.640)], [0.100, 0.092]), wh, b=0.035, g=0.5)
    S(cv, ell(cx - 0.224, 0.518, 0.052, 0.040), jt, b=0.016, g=0.8, sh=0.2)
    S(cv, smooth([(cx - 0.262, 0.690), (cx - 0.185, 0.690), (cx - 0.172, 0.745), (cx - 0.205, 0.795), (cx - 0.258, 0.785), (cx - 0.276, 0.735)]), '#e08a22', b=0.022, g=0.4)
    S(cv, tube([(cx + 0.165, 0.385), (cx + 0.215, 0.455)], [0.112, 0.104]), wh, b=0.035, g=0.5)
    S(cv, smooth([(cx - 0.140, 0.315), (cx, 0.300), (cx + 0.140, 0.315), (cx + 0.172, 0.420), (cx + 0.142, 0.545), (cx + 0.112, 0.625), (cx, 0.640), (cx - 0.112, 0.625), (cx - 0.142, 0.545), (cx - 0.172, 0.420)]), wh, b=0.07, g=0.6)
    S(cv, rrect(cx - 0.118, 0.605, cx + 0.118, 0.645, 0.018), jt, b=0.014, g=0.8, sh=0.2)
    D(cv, rrect(cx - 0.072, 0.425, cx + 0.072, 0.520, 0.014), '#3a4652', b=0.012, g=0.5)
    for x, c in ((-0.042, '#ff5a3c'), (0.0, '#ffd040'), (0.042, '#52e08a')):
        D(cv, ell(cx + x, 0.472, 0.014), c, b=0.006, g=0.8)
    S(cv, ell(cx, 0.302, 0.110, 0.034), jt, b=0.012, g=0.9, sh=0.2)
    S(cv, ell(cx, 0.198, 0.118, 0.116), wh, b=0.05, g=0.9)
    S(cv, ell(cx, 0.208, 0.090, 0.078), agrad('#ffd27a', '#7a3a08', 60), b=0.03, g=1.0, sh=0, ol=0.7)
    cv.add('#ffffff', arc(cx, 0.208, 0.064, 0.052, 200, 262, 0.016, soft=1.5) * 0.85)
    S(cv, ell(cx + 0.238, 0.505, 0.056, 0.050), jt, b=0.018, g=0.8, sh=0.2)
    S(cv, tube([(cx + 0.265, 0.520), (cx + 0.325, 0.520)], [0.098, 0.090]), wh, b=0.03, g=0.5)
    # --- the fitter
    s = 0.70
    x, b, sk = 0.850, 0.955, '#e2b08a'
    pose = {'h': (x - 0.030, b - 0.895 * s), 'n': (x - 0.008, b - 0.775 * s), 'p': (x + 0.012, b - 0.445 * s), 'a2': [(x - 0.065, b - 0.585 * s), (x - 0.085, 0.455)],
            'a1': [(x - 0.040, b - 0.535 * s), (x - 0.115, 0.600)], 'l1': [(x - 0.005, b - 0.235 * s), (x - 0.012, b - 0.022 * s)], 'l2': [(x + 0.040, b - 0.235 * s), (x + 0.052, b - 0.022 * s)], 'dir': -1}

    def glove_():                                                            # the suit's big glove lies between the fitter's hands
        c, dk = '#e08a22', '#a85a10'
        S(cv, tube([(cx + 0.350, 0.480), (cx + 0.350, 0.560)], [0.044, 0.044]), '#5f7086', b=0.014, g=0.7)
        for i, (ya, yb) in enumerate(((0.480, 0.462), (0.507, 0.500), (0.534, 0.538), (0.558, 0.572))):
            S(cv, tube([(cx + 0.400, ya), (cx + 0.478 - 0.008 * abs(i - 1), yb)], [0.034, 0.030]), c, b=0.012, g=0.4, sh=0.2)
        S(cv, smooth([(cx + 0.358, 0.472), (cx + 0.410, 0.462), (cx + 0.430, 0.515), (cx + 0.410, 0.572), (cx + 0.358, 0.566)]), c, b=0.024, g=0.4, sh=0.2)
    glove_()
    KP.fig(cv, pose, s, '#7c2434', legc='#3a3a48', armc='#f3ead8', skin=sk, feet='#241a14')
    hx, hy = pose['h']
    KP.hair(cv, hx, hy, s, -1, '#e8e4dc')
    eye(cv, hx, hy, s, -1, sk)
    cv.over('#2a2a30', ring(hx - 0.045 * s, hy - 0.004 * s, 0.017 * s, 0.017 * s, 0.006) * 0.9)
    tape = '#ffd21f'
    S(cv, tube([(x + 0.030, 0.425), (x - 0.028, 0.455), (x - 0.034, 0.640)], [0.020, 0.022, 0.022]), tape, b=0.006, g=0.3, sh=0.25)
    S(cv, tube([(cx + 0.352, 0.448), (cx + 0.330, 0.515), (cx + 0.352, 0.590)], [0.022, 0.024, 0.022]), tape, b=0.006, g=0.3, sh=0.25)
    S(cv, tube([(cx + 0.352, 0.590), (cx + 0.362, 0.660), (cx + 0.335, 0.735)], [0.022, 0.022, 0.020]), tape, b=0.006, g=0.3, sh=0.25)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 6
@reg
def fb11_utility_fog_commons():
    """one cloud of fine grains that is an armchair, a table and a tree"""
    cv = Canvas(7365)
    cv.fill(rgrad(0.5, 0.50, 0.85, '#6468bc', '#15163a', 0.9))
    rng = cv.rng
    fl = 0.815
    cv.over(vgrad('#4c50a0', '#1c1d4a', fl - 0.02, 1.0), blur(rect(-0.2, fl - 0.010, 1.2, 1.2), 0.004))
    back = tube([(0.130, 0.420), (0.140, 0.520), (0.158, 0.690)], [0.115, 0.120, 0.130])
    seat = union(rrect(0.140, 0.600, 0.390, 0.735, 0.040), back)
    arm = union(tube([(0.205, 0.560), (0.365, 0.560)], [0.085, 0.092]), rrect(0.325, 0.560, 0.410, 0.735, 0.030))
    feet = union(rect(0.130, 0.725, 0.165, fl), rect(0.365, 0.725, 0.400, fl))
    top = ell(0.560, 0.560, 0.125, 0.034)
    leg = union(tube([(0.560, 0.575), (0.560, 0.700), (0.560, 0.790)], [0.055, 0.040, 0.060]), ell(0.560, 0.795, 0.078, 0.024))
    cup = union(rrect(0.532, 0.478, 0.592, 0.548, 0.014), sub(ell(0.598, 0.508, 0.026), ell(0.598, 0.508, 0.012)))
    trunk = union(tube([(0.815, fl), (0.812, 0.68), (0.818, 0.54)], [0.085, 0.060, 0.052]), tube([(0.812, 0.67), (0.745, 0.560)], [0.036, 0.026]), tube([(0.812, 0.63), (0.880, 0.545)], [0.036, 0.026]))
    crown = union(ell(0.812, 0.300, 0.112, 0.105), ell(0.728, 0.410, 0.092, 0.092), ell(0.884, 0.405, 0.080, 0.092), ell(0.808, 0.445, 0.118, 0.098))
    parts = [(trunk, '#e8b47c'), (crown, '#8fe07c'), (feet, '#d86a90'), (seat, '#ff8fb2'), (arm, '#ffa6c2'), (leg, '#d8dcf4'), (top, '#ffffff'), (cup, '#ffd860')]
    things = union(*[m for m, _ in parts])
    for x, w in ((0.270, 0.175), (0.560, 0.110), (0.815, 0.095)):            # soft shadows on the floor
        cv.mul(blur(ell(x + 0.012, fl + 0.016, w, 0.026), 0.012), 0.60)
    # --- the cloud: it hangs above and runs down into all three
    puffs = union(ell(0.075, 0.135, 0.140, 0.092), ell(0.265, 0.095, 0.150, 0.092), ell(0.450, 0.150, 0.140, 0.092), ell(0.620, 0.080, 0.135, 0.080), ell(0.83, 0.050, 0.14, 0.06))
    fall = union(tube([(0.115, 0.17), (0.150, 0.27), (0.128, 0.42)], [0.150, 0.075, 0.100]), tube([(0.47, 0.18), (0.545, 0.32), (0.560, 0.49)], [0.170, 0.080, 0.050]), tube([(0.72, 0.07), (0.800, 0.13), (0.815, 0.24)], [0.120, 0.080, 0.110]))
    mist = np.clip(blur(union(puffs, fall), 0.012), 0, 1) * (1 - things)
    dy = np.clip((0.20 - YN) / 0.20, 0, 1)
    cv.over(np.clip(C('#a9a8e6') * (0.75 + 0.35 * dy)[..., None], 0, 1).astype(np.float32), mist * 0.80)
    st = 0.0235
    near = blur(things, 0.030)

    def lay(m, col, jit=0.0022, r=0.0148, amb=0.45, dens=None):
        """fill the mask with lit grains"""
        X_, Y_, C_ = [], [], []
        for j in range(int(1.08 / (st * 0.866))):
            for i in range(int(1.1 / st)):
                x, y = -0.03 + (i + 0.5 * (j % 2)) * st + rng.normal(0, jit), -0.03 + j * st * 0.866 + rng.normal(0, jit)
                px, py = int(round(x * U)), int(round(y * U))
                if 0 <= px < W and 0 <= py < H and m[py, px] > 0.5 and (dens is None or rng.random() < dens[py, px]):
                    X_.append(x); Y_.append(y); C_.append(np.clip(C(col) * (0.94 + 0.10 * rng.random()), 0, 1))
        grains(cv, X_, Y_, r, np.array(C_), amb=amb)
    lay(blur(union(puffs, fall), 0.008) * (1 - things), '#f4f2ff', jit=0.0035, amb=0.55, dens=np.clip(0.35 + 0.9 * blur(union(puffs, fall), 0.02), 0, 1))
    for m, c in parts:                                                       # each piece: a dark ground, the grains, light and shade of the whole
        cv.over(darken(c, 0.45), m)
        lay(m, c)
        e = blur(m, 0.016)
        cv.mul(np.clip(e - shift(e, -0.020, -0.024), 0, 1) * m, 0.85)
        cv.add('#ffffff', np.clip(e - shift(e, 0.016, 0.020), 0, 1) * m * 0.30)
    X_, Y_, R_ = [], [], []
    for _ in range(520):                                                     # a few that have not decided yet
        x, y = rng.random(), rng.random()
        px, py = int(x * (U - 1)), int(y * (U - 1))
        if things[py, px] < 0.3 and rng.random() < 0.9 * near[py, px]:
            X_.append(x); Y_.append(y); R_.append(0.0060 + 0.0045 * rng.random())
    grains(cv, X_, Y_, R_, '#eceaff', amb=0.6)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 7
@reg
def fb11_station_mech_bay():
    """a heavy walking machine with a padded ram for an arm, its pilot beside the big foot"""
    cv = Canvas(7366)
    cv.fill(vgrad('#4b5140', '#22251c', 0.0, 0.9))
    for x in (0.045, 0.150, 0.850, 0.955):                                   # ribs of the hangar
        S(cv, rect(x - 0.022, -0.05, x + 0.022, 0.86), '#5d6450', b=0.010, g=0.2)
    door = poly([(0.185, 0.88), (0.185, 0.16), (0.275, 0.065), (0.725, 0.065), (0.815, 0.16), (0.815, 0.88)])
    S(cv, np.clip(blur(door, 0.012) * 3, 0, 1), '#33372a', b=0.010, g=0.3)
    cv.over(vgrad('#fff2b8', '#dba63a', 0.05, 0.88), door)
    for x in (0.275, 0.50, 0.725):
        cv.mul(rect(x - 0.004, 0.06, x + 0.004, 0.88), 0.25)
    cv.over(vgrad('#8d7a45', '#3b3421', 0.84, 1.0), rect(-0.2, 0.845, 1.2, 1.1))
    cv.over('#ffe08a', poly([(0.20, 0.845), (0.80, 0.845), (0.90, 1.02), (0.10, 1.02)]) * 0.30)
    ol, dk, ye = '#87913f', '#2f3428', '#ffc91f'
    f = F(0.405, 0.555, 0, 1.0)
    for x in (-0.155, 0.155):                                                # exhausts behind the shoulders
        S(cv, tube(P(f, [(x, -0.28), (x * 1.18, -0.425)]), [0.056, 0.050]), dk, b=0.018, g=0.6)
    # --- legs
    for g in (-1, 1):
        S(cv, tube(P(f, [(g * 0.095, -0.02), (g * 0.180, 0.105)]), [0.120, 0.108]), ol, b=0.035, g=0.35)
        S(cv, smooth(P(f, [(g * 0.120, 0.120), (g * 0.180, 0.095), (g * 0.240, 0.120), (g * 0.232, 0.215), (g * 0.205, 0.285), (g * 0.140, 0.285), (g * 0.122, 0.215)])), ol, b=0.035, g=0.35)
        S(cv, ell(*f(g * 0.182, 0.112), 0.050), dk, b=0.018, g=0.7)
        D(cv, ell(*f(g * 0.182, 0.112), 0.024), ye, b=0.010, g=0.6)
        S(cv, smooth(P(f, [(g * 0.170 - 0.112, 0.372), (g * 0.170 - 0.100, 0.312), (g * 0.170 - 0.050, 0.272), (g * 0.170 + 0.050, 0.272), (g * 0.170 + 0.100, 0.312), (g * 0.170 + 0.112, 0.372)])), dk, b=0.030, g=0.5)
        for q in (-0.066, 0.0, 0.066):
            S(cv, rrect(*f(g * 0.170 + q - 0.026, 0.322), *f(g * 0.170 + q + 0.026, 0.376), 0.012), ye if q else '#e9a50e', b=0.012, g=0.4, sh=0.1)
    S(cv, rrect(*f(-0.115, -0.095), *f(0.115, 0.015), 0.03), dk, b=0.02, g=0.5)
    # --- left arm: a grab
    S(cv, tube(P(f, [(-0.255, -0.245), (-0.300, -0.105)]), [0.090, 0.078]), dk, b=0.028, g=0.5)
    S(cv, tube(P(f, [(-0.302, -0.095), (-0.285, 0.045)]), [0.105, 0.092]), ol, b=0.032, g=0.35)
    for a, b, c in (((-0.312, 0.055), (-0.345, 0.115), (-0.312, 0.165)), ((-0.262, 0.055), (-0.220, 0.110), (-0.250, 0.165)), ((-0.287, 0.060), (-0.285, 0.120), (-0.283, 0.172))):
        S(cv, tube(P(f, [a, b, c]), [0.040, 0.036, 0.022]), dk, b=0.013, g=0.6, sh=0.2)
    # --- the body
    S(cv, smooth(P(f, [(-0.190, -0.360), (0.0, -0.395), (0.190, -0.360), (0.232, -0.215), (0.160, -0.058), (0.0, -0.040), (-0.160, -0.058), (-0.232, -0.215)])), ol, b=0.07, g=0.4, sh=0.45)
    S(cv, poly(P(f, [(-0.128, -0.330), (0.128, -0.330), (0.155, -0.222), (-0.155, -0.222)])), dk, b=0.012, g=0.5, sh=0.15)
    gl = poly(P(f, [(-0.108, -0.314), (0.108, -0.314), (0.131, -0.238), (-0.131, -0.238)]))
    D(cv, gl, vgrad('#fff3a8', '#f09a10', 0.24, 0.32), b=0.012, g=0.9)
    cv.glow(gl, '#ffc840', 0.025, 0.4)
    cv.add('#ffffff', poly(P(f, [(-0.085, -0.310), (-0.030, -0.310), (-0.065, -0.242), (-0.120, -0.242)])) * 0.55)
    m = rrect(*f(-0.120, -0.172), *f(0.120, -0.108), 0.014)
    D(cv, m, dk, b=0.010, g=0.4)
    for q in np.arange(-0.13, 0.14, 0.062):
        cv.over(ye, poly(P(f, [(q, -0.108), (q + 0.030, -0.108), (q + 0.060, -0.172), (q + 0.030, -0.172)])) * m * 0.95)
    for g in (-1, 1):
        S(cv, ell(*f(g * 0.262, -0.275), 0.094, 0.082), ol, b=0.045, g=0.45, sh=0.4)
        D(cv, ell(*f(g * 0.262, -0.275), 0.094, 0.082) * rect(0, 0.555 - 0.262, 1, 0.555 - 0.232), ye, b=0.006, g=0.3)
    # --- right arm: the blunt weapon, a padded ram as big as an armchair
    S(cv, tube(P(f, [(0.275, -0.205), (0.320, -0.115)]), [0.092, 0.092]), dk, b=0.028, g=0.6)
    S(cv, tube(P(f, [(0.318, -0.120), (0.338, 0.030)]), [0.128, 0.118]), ol, b=0.040, g=0.4)
    for q in (0.030, 0.062, 0.094):                                          # the spring behind it
        S(cv, tube(P(f, [(0.283 + q * 0.12, q + 0.004), (0.400 + q * 0.12, q - 0.010)]), [0.024, 0.024]), '#c4ccd0', b=0.010, g=0.9, sh=0.2)
    S(cv, smooth(P(f, [(0.262, 0.125), (0.352, 0.092), (0.448, 0.115), (0.462, 0.185), (0.430, 0.248), (0.352, 0.268), (0.282, 0.250), (0.250, 0.190)])), '#d83c22', b=0.050, g=0.6)
    cv.mul(tube(P(f, [(0.262, 0.168), (0.352, 0.186), (0.456, 0.160)]), [0.007, 0.010, 0.007]), 0.45)
    cv.mul(tube(P(f, [(0.352, 0.100), (0.360, 0.186), (0.352, 0.262)]), [0.007, 0.010, 0.007]), 0.45)
    # --- the pilot
    s, x, b = 0.330, 0.905, 0.945
    pose = {'h': (x - 0.006, b - 0.895 * s), 'n': (x, b - 0.775 * s), 'p': (x, b - 0.445 * s), 'a2': [(x + 0.030, b - 0.60 * s), (x + 0.005, b - 0.47 * s)], 'a1': [(x - 0.034, b - 0.60 * s), (x - 0.060, b - 0.72 * s)],
            'l1': [(x - 0.022, b - 0.235 * s), (x - 0.026, b - 0.025 * s)], 'l2': [(x + 0.020, b - 0.235 * s), (x + 0.028, b - 0.025 * s)], 'dir': -1}
    KP.fig(cv, pose, s, '#f08a1a', legc='#e07a12', skin='#d9a27a', feet='#22201a', tw=0.24, aw=0.085, lw=0.11)
    KP.hair(cv, *pose['h'], s, -1, '#2a1a12')
    eye(cv, *pose['h'], s, -1, '#d9a27a')
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 8
@reg
def fb11_seed_loft():
    """five trays, each a day further than the last, under a clock whose hand is only a blur"""
    cv = Canvas(7367)
    cv.fill(rgrad(0.36, 0.30, 1.0, '#ffffff', '#a8d8b0', 0.9))
    for y in (0.13, 0.36, 0.59):                                             # white tiles
        cv.mul(rect(-0.1, y, 1.1, y + 0.007), 0.13)
    for x in np.arange(0.02, 1.1, 0.24):
        cv.mul(rect(x, -0.1, x + 0.007, 0.80), 0.13)
    # --- the clock
    cx, cy, r = 0.330, 0.320, 0.218
    S(cv, ell(cx, cy, r), '#8fa0ac', b=0.030, g=0.9, sh=0.4)
    D(cv, ell(cx, cy, r * 0.845), '#ffffff', b=0.010, g=0.2)
    dx, dy = XN - cx, YN - cy
    a = (np.degrees(np.arctan2(dy, dx)) + 38) % 360.0                        # the hand stands at -38 degrees; it came from behind
    back = (360.0 - a) / 300.0
    fan = np.clip(1 - back, 0, 1) ** 1.25 * np.clip((r * 0.74 - np.hypot(dx, dy)) * U / 2 + 0.5, 0, 1)
    cv.over('#1f9a58', (fan * 0.88).astype(np.float32))
    for h in range(12):
        q = math.radians(30 * h)
        cv.over('#24343c', line([(cx + r * 0.66 * math.cos(q), cy + r * 0.66 * math.sin(q)), (cx + r * 0.785 * math.cos(q), cy + r * 0.785 * math.sin(q))], 0.018 if h % 3 == 0 else 0.011))
    q = math.radians(-38)
    S(cv, tube([(cx - 0.030 * math.cos(q), cy - 0.030 * math.sin(q)), (cx + r * 0.72 * math.cos(q), cy + r * 0.72 * math.sin(q))], [0.024, 0.014]), '#12502e', b=0.005, g=0.4, sh=0.2)
    S(cv, ell(cx, cy, 0.026), '#e8542a', b=0.010, g=0.7, sh=0.2)
    cv.add('#ffffff', arc(cx, cy, r * 0.76, r * 0.76, 195, 250, 0.014, soft=2) * 0.5)
    # --- shelf, trays, seedlings
    S(cv, rect(-0.2, 0.868, 1.2, 0.905), '#9fb0b4', b=0.010, g=0.6)
    cv.over(vgrad('#6fae86', '#3f7a58', 0.905, 1.0), rect(-0.2, 0.905, 1.2, 1.1))
    g1, g2 = '#4cc23a', '#2a8f34'

    def leaf(x0, y0, x1, y1, w, c):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        s_ = 1 if nx * (x1 - x0) >= 0 else 1
        m = smooth([(x0, y0), (x0 + (x1 - x0) * 0.35 + nx * w * 0.55, y0 + (y1 - y0) * 0.35 + ny * w * 0.55), (x0 + (x1 - x0) * 0.72 + nx * w * 0.34, y0 + (y1 - y0) * 0.72 + ny * w * 0.34), (x1, y1 + 0.004),
                    (x0 + (x1 - x0) * 0.72 - nx * w * 0.34, y0 + (y1 - y0) * 0.72 - ny * w * 0.34), (x0 + (x1 - x0) * 0.35 - nx * w * 0.55, y0 + (y1 - y0) * 0.35 - ny * w * 0.55)])
        S(cv, m, c, b=0.010, g=0.5, sh=0.15, ol=0.5)
    hs = (0.035, 0.105, 0.210, 0.330, 0.470)
    for i, h in enumerate(hs):
        x = 0.150 + 0.1755 * i
        y = 0.775
        if i:
            for ox, k, lean in ((-0.034, 0.80, -0.020), (0.036, 0.86, 0.020), (0.0, 1.0, 0.004)):
                n = (0, 1, 2, 3, 4)[i]
                hh = h * k
                w = 0.014 + 0.003 * i
                tip = (x + ox + lean * (0.5 + 0.35 * i), y - hh)
                S(cv, tube([(x + ox, y + 0.01), (x + ox + lean * 0.3, y - hh * 0.5), tip], [w, w * 0.9, w * 0.7]), g2, b=0.006, g=0.4, sh=0.15, ol=0.5)
                for j in range(n):
                    t = (j + 0.8) / (n + 0.35)
                    px, py = x + ox + lean * t * (0.3 + 0.35 * i), y - hh * t
                    for d in ((-1, 1) if n < 3 else (1 if (j + (ox > 0)) % 2 else -1,)):
                        L = 0.040 + 0.012 * i
                        leaf(px, py, px + d * L, py - L * (0.65 + 0.25 * j), 0.024 + 0.003 * i, g1)
                if i == 4:                                                   # ripe ears
                    tx, ty = tip
                    for j in range(5):
                        for d in (-1, 1):
                            S(cv, rot(ell(tx + d * 0.013, ty - 0.020 * j, 0.009, 0.016), -28 * d, tx + d * 0.013, ty - 0.020 * j), '#ffc83a', b=0.006, g=0.5, sh=0.1, ol=0.5)
                    S(cv, ell(tx, ty - 0.108, 0.008, 0.018), '#ffc83a', b=0.006, g=0.5, sh=0.1, ol=0.5)
                else:
                    for d in (-1, 1):
                        L = 0.030 + 0.012 * i
                        leaf(tip[0], tip[1] + 0.004, tip[0] + d * L, tip[1] - L * 0.72, 0.024 + 0.003 * i, lighten(g1, 0.12))
        S(cv, poly([(x - 0.080, 0.768), (x + 0.080, 0.768), (x + 0.070, 0.868), (x - 0.070, 0.868)]), '#ffffff', b=0.014, g=0.4, sh=0.35)
        S(cv, ell(x, 0.770, 0.077, 0.016), '#4a2c18', b=0.006, g=0.1, sh=0, ol=0.5)
        if not i:                                                            # the first tray: seeds just opening
            for ox in (-0.036, 0.0, 0.036):
                S(cv, tube([(x + ox, 0.772), (x + ox, 0.748), (x + ox + 0.012, 0.736)], [0.010, 0.010, 0.012]), g1, b=0.004, g=0.4, sh=0.1)
        else:
            cv.over(g2, ell(x - 0.034, 0.768, 0.008, 0.005))
        S(cv, rrect(x - 0.086, 0.774, x + 0.086, 0.795, 0.008), '#e8f2ea', b=0.008, g=0.5, sh=0.15)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 9
@reg
def fb11_freeflyer_droid_hangar():
    """a round little droid leaves the honeycomb where the others sleep"""
    cv = Canvas(7368)
    cv.fill(vgrad('#2a3038', '#0b0d11'))
    R_ = 0.158
    cells = [(0.128 + 0.2737 * i + (0.1368 if j % 2 else 0) - 0.0, 0.150 + 0.237 * j) for j in range(4) for i in range(-1, 4)]
    for x, y in cells:
        S(cv, regpoly(x, y, R_ * 0.985, 6, math.pi / 6), '#dfe5ea', b=0.014, g=0.5, sh=0.2)
        D(cv, regpoly(x, y, R_ * 0.800, 6, math.pi / 6), rgrad(x, y + 0.05, 0.17, '#39424d', '#0b0d10'), b=0.012, g=0.0, depth=-1.0)
    empty = (4, 1)
    for k, (x, y) in enumerate(cells):
        if 0.42 < x < 0.95 and y > 0.35:                                     # the open cradles behind the flyer glow
            cv.glow(ell(x, y, 0.05), '#ff9a30', 0.05, 0.22)
            S(cv, arc(x, y + 0.012, 0.086, 0.080, 25, 155, 0.030), '#e07a1a', b=0.010, g=0.5, sh=0.3)
            continue
        r = 0.092
        S(cv, rrect(x - 0.060, y + 0.060, x + 0.060, y + 0.108, 0.012), '#e07a1a', b=0.010, g=0.4, sh=0.2)
        S(cv, ell(x, y + 0.004, r), '#cfd6dc', b=0.045, g=0.5, sh=0.4)
        D(cv, ell(x, y + 0.004, r * 0.72, r * 0.46), '#15191f', b=0.014, g=0.8)
        for q in (-0.030, 0.030):                                            # closed eyes
            cv.over('#8fd8ff', arc(x + q, y - 0.002, 0.018, 0.014, 15, 165, 0.0105) * 0.85)
    cv.mul(rect(-0.2, -0.2, 1.2, 1.2) * np.clip(np.hypot(XN - 0.45, YN - 0.45) * 0.55, 0, 0.5).astype(np.float32), 0.8)
    # --- the one that is awake
    x, y, r = 0.600, 0.560, 0.232
    cv.mul(blur(ell(x - 0.035, y + 0.055, r), 0.04), 0.65)
    for px, py, ang, L in ((0.440, 0.725, 128, 0.330), (0.575, 0.795, 104, 0.260)):                          # orange jets
        q = F(px, py, -ang)
        flame = lambda k, l: smooth(P(q, [(-0.01, -0.030 * k), (0.25 * L * l, -0.050 * k), (0.58 * L * l, -0.030 * k), (L * l, 0.0), (0.58 * L * l, 0.030 * k), (0.25 * L * l, 0.050 * k), (-0.01, 0.030 * k)]))
        cv.glow(flame(1.0, 1.0), '#ff6a10', 0.040, 1.0)
        cv.over('#ff6a10', blur(flame(1.0, 1.0), 0.004))
        cv.over('#ffc02a', blur(flame(0.66, 0.78), 0.004))
        cv.over('#fffbe0', blur(flame(0.36, 0.52), 0.004))
    for px, py, ang in ((0.440, 0.722, -38), (0.575, 0.795, -14)):
        S(cv, rot(poly([(px - 0.035, py - 0.05), (px + 0.035, py - 0.05), (px + 0.050, py + 0.028), (px - 0.050, py + 0.028)]), ang, px, py), '#4c5560', b=0.012, g=0.7)
    # far arm, body, face, near arm
    for pts, w in (([(0.445, 0.470), (0.330, 0.395), (0.290, 0.265)], (0.062, 0.050, 0.044)), ([(0.790, 0.570), (0.880, 0.545), (0.865, 0.405)], (0.062, 0.050, 0.044))):
        S(cv, tube(pts, w), '#3a424c', b=0.016, g=0.7)
        S(cv, ell(*pts[1], 0.036), '#ff8a1e', b=0.014, g=0.7, sh=0.2)
        hx, hy = pts[2]
        for g in (-1, 1):
            S(cv, tube([(hx, hy), (hx + g * 0.046, hy - 0.038), (hx + g * 0.030, hy - 0.094)], [0.034, 0.030, 0.020]), '#eef2f5', b=0.010, g=0.6, sh=0.2)
    S(cv, ell(x, y, r), '#f7f9fa', b=0.10, g=0.9, sh=0.3)
    cv.mul(arc(x, y - 0.03, r * 0.93, r * 0.62, 20, 160, 0.010) * ell(x, y, r), 0.40)
    D(cv, ell(x, y, r) * rect(0, y + 0.125, 1, y + 0.160), '#ff8a1e', b=0.008, g=0.3)
    D(cv, smooth([(x - 0.172, y - 0.075), (x - 0.090, y - 0.128), (x + 0.045, y - 0.130), (x + 0.150, y - 0.085), (x + 0.172, y + 0.000), (x + 0.120, y + 0.062), (x - 0.010, y + 0.082), (x - 0.140, y + 0.052), (x - 0.186, y - 0.012)]), '#0d1015', b=0.022, g=1.0, ol=0.6)
    for q, k in ((-0.080, 1.0), (0.062, 1.0)):
        e = ell(x + q, y - 0.026, 0.040, 0.046)
        cv.glow(e, '#4fc8ff', 0.022, 0.8)
        cv.over(rgrad(x + q, y - 0.026, 0.05, '#e8fbff', '#3fb8f4'), e)
        cv.over('#0b2a3a', ell(x + q + 0.010, y - 0.034, 0.018, 0.022))
        cv.over('#ffffff', ell(x + q - 0.006, y - 0.046, 0.009))
    S(cv, tube([(x + 0.015, y - r + 0.01), (x + 0.030, y - r - 0.065)], [0.016, 0.012]), '#4c5560', b=0.005, g=0.6)
    S(cv, ell(x + 0.032, y - r - 0.075, 0.022), '#ff8a1e', b=0.010, g=0.8, sh=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 10
def chessman(cv, x, y, h, col, kind='pawn'):
    """a chess piece that stands at (x, y)"""
    q = lambda u, v: (x + u * h, y - v * h)
    k = {'pawn': 1.15, 'rook': 1.0, 'king': 0.82, 'knight': 0.95}[kind]
    S(cv, ell(x, y - 0.03 * h, 0.27 * h * k, 0.10 * h * k), col, b=0.010, g=0.7, sh=0.4)
    if kind == 'pawn':
        S(cv, smooth([q(-0.22, 0.04), q(-0.10, 0.28), q(-0.09, 0.52), q(0.09, 0.52), q(0.10, 0.28), q(0.22, 0.04)]), col, b=0.012, g=0.7, sh=0.1)
        S(cv, ell(*q(0, 0.55), 0.17 * h, 0.05 * h), col, b=0.006, g=0.7, sh=0.1)
        S(cv, ell(*q(0, 0.76), 0.19 * h), col, b=0.016, g=0.9, sh=0.1)
    elif kind == 'rook':
        S(cv, poly([q(-0.20, 0.04), q(-0.14, 0.62), q(-0.22, 0.70), q(-0.22, 0.98), q(-0.10, 0.98), q(-0.10, 0.86), q(-0.045, 0.86), q(-0.045, 0.98), q(0.045, 0.98), q(0.045, 0.86), q(0.10, 0.86), q(0.10, 0.98),
                       q(0.22, 0.98), q(0.22, 0.70), q(0.14, 0.62), q(0.20, 0.04)]), col, b=0.012, g=0.7, sh=0.1)
    elif kind == 'knight':
        S(cv, smooth([q(-0.20, 0.04), q(-0.17, 0.36), q(-0.20, 0.66), q(-0.06, 0.94), q(0.02, 1.04), q(0.05, 0.92), q(0.18, 0.80), q(0.30, 0.62), q(0.24, 0.52), q(0.08, 0.58), q(0.14, 0.32), q(0.20, 0.04)]), col, b=0.014, g=0.7, sh=0.1)
    else:
        S(cv, smooth([q(-0.18, 0.04), q(-0.09, 0.25), q(-0.075, 0.52), q(-0.17, 0.76), q(0.17, 0.76), q(0.075, 0.52), q(0.09, 0.25), q(0.18, 0.04)]), col, b=0.012, g=0.7, sh=0.1)
        S(cv, ell(*q(0, 0.78), 0.17 * h, 0.05 * h), col, b=0.006, g=0.7, sh=0.1)
        S(cv, union(line([q(0, 0.80), q(0, 1.10)], 0.075 * h), line([q(-0.10, 0.98), q(0.10, 0.98)], 0.075 * h)), col, b=0.005, g=0.7, sh=0.1)


def android(cv, hx, hy, s, d, col, eyec):
    """the head of an android nearly in profile: a face plate with a seam, an ear disc, a lit eye"""
    q = lambda x, y: (hx + d * x * s, hy + y * s)
    m = KP.head_m(hx, hy, s, d)
    S(cv, m, col, b=0.036 * s, g=0.9, sh=0.2, ow=0.007)
    skull = m * np.clip((-(d * (XN - hx) + 0.012 * s + 0.20 * (YN - hy))) * U / 1.5 + 0.5, 0, 1).astype(np.float32)
    D(cv, skull, darken(col, 0.42), b=0.016 * s, g=0.8, ol=0.5, ow=0.004)
    cv.mul(tube([q(0.006, 0.040), q(0.040, 0.032), q(0.066, 0.040)], [0.006 * s] * 3) * m, 0.5)
    S(cv, ell(*q(-0.020, 0.008), 0.024 * s), lighten(col, 0.1), b=0.008 * s, g=0.9, sh=0.1, ow=0.004)
    cv.over(eyec, ell(*q(-0.020, 0.008), 0.010 * s))
    cv.over('#141519', ell(*q(0.046, -0.006), 0.020 * s, 0.016 * s))
    e = ell(*q(0.050, -0.006), 0.0115 * s, 0.0110 * s)
    cv.glow(e, eyec, 0.020 * s, 0.9)
    cv.over(lighten(eyec, 0.45), e)
    cv.over('#22242a', tube([q(0.046, 0.049), q(0.068, 0.047)], [0.007 * s, 0.006 * s]) * 0.85)


@reg
def fb11_android_crew_hall():
    """two androids off duty over a game of chess, charging cables at their necks, bunks behind"""
    cv = Canvas(7369)
    cv.fill(vgrad('#4a3020', '#22140e'))
    for x0, x1 in ((-0.10, 0.385), (0.615, 1.10)):                           # bunks: two tiers on either side
        for y0, y1, bl in ((0.085, 0.335, '#8a4a34'), (0.395, 0.645, '#3f5f6e')):
            S(cv, rrect(x0, y0, x1, y1, 0.030), '#8a6240', b=0.014, g=0.3)
            m = rrect(x0 + 0.022, y0 + 0.022, x1 - 0.022, y1 - 0.022, 0.022)
            cv.over(vgrad('#1d120c', '#57381f', y0, y1), m)
            S(cv, rrect(x0 + 0.022, y1 - 0.080, x1 - 0.022, y1 - 0.022, 0.012) * m, bl, b=0.016, g=0.1, sh=0)
            px = x0 + 0.085 if x0 > 0 else x1 - 0.085
            S(cv, rrect(px - 0.055, y1 - 0.115, px + 0.055, y1 - 0.066, 0.018) * m, '#e8dcc4', b=0.014, g=0.1, sh=0.1)
    S(cv, union(rect(0.425, -0.1, 0.442, 0.70), rect(0.558, -0.1, 0.575, 0.70), *[rect(0.43, y, 0.57, y + 0.016) for y in (0.26, 0.38, 0.50)]), '#a07648', b=0.006, g=0.5, sh=0.3)      # ladder
    # --- the lamp over the table
    cone = poly([(0.40, 0.125), (0.60, 0.125), (1.00, 0.95), (0.0, 0.95)])
    cv.add('#ffb860', blur(cone, 0.03) * np.clip(1.05 - YN * 0.75, 0, 1) * 0.34)
    S(cv, line([(0.5, -0.1), (0.5, 0.05)], 0.012), '#241812', b=0.004)
    S(cv, poly([(0.455, 0.040), (0.545, 0.040), (0.625, 0.130), (0.375, 0.130)]), '#c8542a', b=0.016, g=0.6, sh=0.4)
    cv.glow(ell(0.5, 0.136, 0.105, 0.020), '#ffd890', 0.04, 1.0)
    cv.over('#fff4d4', ell(0.5, 0.133, 0.105, 0.016))
    # --- cables from the wall to the necks
    for d in (1, -1):
        g = F(0.5, 0.0, 0, 1.0, d)
        c = '#ff9a2c' if d > 0 else '#4fd0e8'
        S(cv, tube(P(g, [(-0.52, 0.215), (-0.415, 0.225), (-0.385, 0.330), (-0.405, 0.420), (-0.345, 0.470), (-0.290, 0.440)]), [0.030] * 6, bend=0.25), c, b=0.010, g=0.6, sh=0.4)
    # --- the players
    s = 1.02
    for d, x, coat, skin, ec in ((1, 0.235, '#5f7f9a', '#d4dbe0', '#ffb838'), (-1, 0.765, '#b0603a', '#c8a878', '#5fe0ff')):
        g = F(x, 0.0, 0, 1.0, d)
        hd = g(0.030, 0.330)
        for q in (0.405, 0.430, 0.455):                                      # neck of rings
            S(cv, tube([g(-0.045, q), g(0.030, q + 0.006)], [0.030, 0.030]), '#3b3f46', b=0.010, g=0.8, sh=0.1)
        if d > 0:
            pose = {'h': hd, 'n': g(-0.010, 0.470), 'p': g(-0.055, 0.800), 'a2': [g(0.130, 0.690), g(0.235, 0.700)], 'a1': [g(0.085, 0.690), g(0.215, 0.610)], 'dir': d}
        else:
            pose = {'h': hd, 'n': g(-0.010, 0.470), 'p': g(-0.055, 0.800), 'a2': [g(0.130, 0.690), g(0.245, 0.715)], 'a1': [g(0.110, 0.715), g(0.092, 0.455)], 'dir': d}
        KP.fig(cv, pose, s, coat, skin=skin, head=False, tw=0.215, aw=0.074)
        android(cv, hd[0], hd[1], s, d, skin, ec)
        px, py = g(-0.062, 0.430)
        S(cv, ell(px, py, 0.022), '#ff9a2c' if d > 0 else '#4fd0e8', b=0.008, g=0.8, sh=0.2)
    # --- table and board
    S(cv, poly([(-0.2, 0.735), (1.2, 0.735), (1.3, 1.1), (-0.3, 1.1)]), vgrad('#a86a38', '#5e3418', 0.735, 1.0), b=0.012, g=0.4, sh=0.45)
    bx = lambda u, v: (0.5 + (u - 0.5) * (0.46 + 0.26 * v), 0.755 + 0.170 * v)
    S(cv, poly([bx(-0.05, -0.08), bx(1.05, -0.08), bx(1.05, 1.08), bx(-0.05, 1.08)]), '#3a2012', b=0.008, g=0.5, sh=0.4)
    for i in range(6):
        for j in range(4):
            cv.over('#f6e2b4' if (i + j) % 2 else '#6e3a1c', poly([bx(i / 6., j / 4.), bx((i + 1) / 6., j / 4.), bx((i + 1) / 6., (j + 1) / 4.), bx(i / 6., (j + 1) / 4.)]))
    iv, eb = '#fff2d2', '#2a2430'
    for u, v, h, c, k in ((0.25, 0.12, 0.125, iv, 'rook'), (0.75, 0.12, 0.165, eb, 'king'), (0.415, 0.38, 0.115, iv, 'pawn'), (0.92, 0.62, 0.120, eb, 'pawn'), (0.08, 0.62, 0.185, iv, 'king'), (0.585, 0.88, 0.160, eb, 'knight')):
        chessman(cv, *bx(u, v), h, c, k)
    chessman(cv, 0.478, 0.655, 0.125, iv, 'pawn')                            # the piece in the hand
    aw = 0.074 * s
    hx, hy = 0.450, 0.606
    for a, b in (((hx + 0.016, hy - 0.010), (hx + 0.040, hy - 0.022)), ((hx + 0.018, hy + 0.012), (hx + 0.040, hy + 0.008))):
        S(cv, tube([a, b], [0.022, 0.018]), '#d4dbe0', b=0.007, g=0.6, sh=0.1)
    cv.mul(rect(-0.2, -0.2, 1.2, 1.2) * np.clip(np.abs(XN - 0.5) * 1.5 - 0.40, 0, 1).astype(np.float32), 0.8)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 11
@reg
def fb11_orbital_genome_vault():
    """a cold round chamber: the spiral stair of shelves is a double helix, circuits run in the floor"""
    cv = Canvas(7370)
    cv.fill(hgrad('#0c2440', '#0c2440'))
    w = np.sqrt(np.clip(1 - ((XN - 0.5) / 0.62) ** 2, 0, 1))                 # the round wall, bright in the middle
    cv.fill(np.clip(C('#0a1c36') + (C('#5fb2dc') - C('#0a1c36')) * (w ** 2.2)[..., None] * (0.80 - 0.35 * YN)[..., None], 0, 1).astype(np.float32))
    for a in np.arange(-80, 81, 16):                                         # panels
        x = 0.5 + 0.58 * math.sin(math.radians(a))
        cv.mul(rect(x - 0.004, -0.1, x + 0.004, 0.86), 0.35)
    for y in (0.22, 0.47, 0.70):
        cv.mul(arc(0.5, y - 0.50, 1.05, 0.53, 40, 140, 0.007), 0.30)
    S(cv, ell(0.5, -0.02, 0.33, 0.085), '#cfeeff', b=0.02, g=0.6, sh=0)
    cv.glow(ell(0.5, 0.0, 0.26, 0.06), '#dff6ff', 0.07, 0.9)
    # --- the floor and its circuits
    fx, fy, rx, ry = 0.5, 0.845, 0.50, 0.150
    cv.over(vgrad('#0d3050', '#061222', 0.70, 1.0), union(ell(fx, fy, rx, ry), rect(-0.2, fy, 1.2, 1.2)))
    cv.over('#a8e8ff', (np.clip(1 - np.abs(np.hypot((XN - fx) / rx, (YN - fy) / ry) - 1) / 0.03, 0, 1) * (YN < fy)).astype(np.float32) * 0.7)
    q = lambda r, a: (fx + rx * r * math.cos(math.radians(a)), fy + ry * r * math.sin(math.radians(a)))
    segs, nod = [], []
    for k, a in enumerate(range(8, 368, 24)):
        r1, a2, r2 = 0.55 + 0.12 * (k % 2), a + (11 if k % 3 else -11), 0.90 - 0.10 * (k % 3 == 1)
        segs.append([q(0.34, a), q(r1, a)] + [q(r1, a + (a2 - a) * t / 4.0) for t in range(1, 5)] + [q(r2, a2)])
        nod.append(q(r2, a2) + (0.013,))
    lm = union(*[line(s_, 0.011) for s_ in segs])
    cv.glow(lm, '#28b8ff', 0.018, 0.9)
    cv.over('#8feaff', union(lm, dots(nod)))
    # --- the stair
    cx, y0, y1, R_, tn = 0.5, 0.835, 0.075, 0.245, 1.45
    pt = lambda t, s_: (cx + R_ * math.sin(2 * math.pi * tn * t + s_ * math.pi + 0.55), y0 + (y1 - y0) * t + 0.050 * math.cos(2 * math.pi * tn * t + s_ * math.pi + 0.55), math.cos(2 * math.pi * tn * t + s_ * math.pi + 0.55))
    S(cv, ell(cx, 0.850, 0.275, 0.072), '#d8f0fc', b=0.016, g=0.6, sh=0.4)
    D(cv, ell(cx, 0.846, 0.235, 0.056), '#4f9cc4', b=0.010, g=0.4)

    def strand(front):
        n = 60
        for s_ in (0, 1):
            run = []
            for i in range(n + 1):
                x, y, z = pt(i / float(n), s_)
                if (z >= 0) == front:
                    run.append((x, y, z))
                if ((z >= 0) != front or i == n) and len(run) > 1:
                    c = ('#ffffff', '#7fdcff')[s_] if front else ('#b4d2e6', '#56b2dc')[s_]
                    S(cv, tube([(a, b) for a, b, _ in run], [0.030 + 0.010 * c_ for _, _, c_ in run]), c, b=0.012, g=0.8, sh=0.35 if front else 0.15)
                    run = []
                elif (z >= 0) != front:
                    run = []
    strand(False)
    N = 13
    for i in range(N):
        t = (i + 0.5) / N
        (xa, ya, za), (xb, yb, zb) = pt(t, 0), pt(t, 1)
        S(cv, tube([(xa, ya), (xb, yb)], [0.034, 0.034]), '#b9e2f6', b=0.010, g=0.6, sh=0.40)
        L = abs(xb - xa)
        if L > 0.17:                                                         # jars on the shelf
            for k in range(1, int(L / 0.062)):
                u = k / float(int(L / 0.062))
                x, y = xa + (xb - xa) * u, ya + (yb - ya) * u - 0.026
                c = ('#ffb03a', '#8affb0', '#ffffff', '#ff7a9a')[(i * 3 + k) % 4]
                S(cv, rrect(x - 0.012, y - 0.022, x + 0.012, y + 0.014, 0.006), c, b=0.008, g=0.9, sh=0.15, ol=0.6)
    strand(True)
    cv.over('#e6f8ff', np.clip((YN - 0.80) / 0.35, 0, 1) * noise(cv.rng, 4, 3) * 0.30)                   # cold mist
    # --- the archivist in a warm coat
    KP.street(cv, 0.150, 0.915, 0.300, '#f07a1e', hat='hood', hatc='#f07a1e', skin='#d8a078')
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 12
@reg
def fb11_inertial_handling_grid():
    """a dock worker moves a huge container with one finger over a floor of blue lines"""
    cv = Canvas(7371)
    vx, vy = 0.36, 0.44
    cv.fill(vgrad('#51606e', '#2a343e', 0.0, 0.62))
    for x in np.arange(-0.02, 1.2, 0.150):                                   # wall of the hall
        S(cv, rect(x, -0.1, x + 0.022, 0.64), '#68798a', b=0.008, g=0.3, sh=0.25)
    cv.over(vgrad('#26313b', '#10161c', 0.62, 1.0), rect(-0.2, 0.62, 1.2, 1.2))
    cv.over('#0a0e12', rect(-0.2, 0.612, 1.2, 0.630) * 0.6)
    ls = Z()
    for k in range(-9, 14):
        ls = union(ls, poly([(vx + k * 0.062 - 0.003, 0.625), (vx + k * 0.062 + 0.003, 0.625), (vx + k * 0.215 + 0.011, 1.02), (vx + k * 0.215 - 0.011, 1.02)]))
    for y, w in ((0.655, 0.006), (0.700, 0.009), (0.770, 0.013), (0.880, 0.018)):
        ls = union(ls, rect(-0.2, y - w / 2, 1.2, y + w / 2))
    near = np.exp(-(((XN - 0.68) / 0.36) ** 2 + ((YN - 0.80) / 0.20) ** 2)).astype(np.float32)
    cv.glow(ls * (0.25 + near), '#1c8cff', 0.022, 1.2)
    cv.over('#49b4ff', ls * (0.45 + 0.55 * near))
    cv.over('#e4f6ff', ls * near ** 1.5 * 0.9)
    cv.add('#2f9cff', near * 0.50)
    # --- the container, a little tilted: it hangs in the air

    def box(c):
        fr = poly([(0.300, 0.165), (1.12, 0.165), (1.12, 0.640), (0.300, 0.640)])
        side = poly([(0.300, 0.165), (0.300, 0.640), (0.215, 0.580), (0.215, 0.200)])
        S(c, union(fr, side), '#7a2410', b=0.01, g=0.1, sh=0.5)
        D(c, side, '#a83a18', b=0.010, g=0.2)
        D(c, fr, vgrad('#f4642c', '#c23c14', 0.165, 0.640), b=0.012, g=0.3)
        for x in np.arange(0.362, 1.1, 0.076):
            S(c, rrect(x, 0.222, x + 0.040, 0.585, 0.008), '#e2511f', b=0.012, g=0.4, sh=0.25, ol=0.45)
        for y0, y1 in ((0.165, 0.212), (0.595, 0.640)):
            S(c, rect(0.300, y0, 1.12, y1), '#d8481a', b=0.010, g=0.4, sh=0.2)
        for x, y in ((0.300, 0.165), (0.300, 0.595)):
            S(c, rrect(x, y, x + 0.052, y + 0.045, 0.006), '#f2c230', b=0.010, g=0.6, sh=0.2)
            c.over('#3a1a08', ell(x + 0.026, y + 0.0225, 0.012))
        c.over('#8cd0ff', rect(0.215, 0.622, 1.12, 0.645) * union(fr, side) * 0.85)          # blue light from below
        c.add('#3aa0ff', union(fr, side) * np.clip((YN - 0.44) / 0.20, 0, 1) ** 2 * 0.40)
    turned(cv, box, 5.5, cx=0.30, cy=0.55, to=(0.385, 0.500))
    # --- the worker and the finger
    s, x, b, sk = 0.560, 0.190, 0.985, '#d8a078'
    hx, hy = x + 0.012, b - 0.905 * s
    tip = (0.352, 0.540)
    pose = {'h': (hx, hy), 'n': (x, b - 0.785 * s), 'p': (x - 0.008, b - 0.445 * s), 'a2': [(x - 0.050, b - 0.60 * s), (x - 0.060, b - 0.45 * s)], 'a1': [(x + 0.062, b - 0.665 * s), (x + 0.118, b - 0.755 * s)],
            'l1': [(x + 0.014, b - 0.235 * s), (x + 0.030, b - 0.025 * s)], 'l2': [(x - 0.040, b - 0.235 * s), (x - 0.062, b - 0.025 * s)], 'dir': 1}
    KP.fig(cv, pose, s, '#ffc21f', legc='#2f4a72', armc='#2f4a72', skin=sk, feet='#1c1a1a', tw=0.215, aw=0.078)
    for q in (0.0, 0.055):
        cv.over('#f4f6f8', tube([(x - 0.058, b - (0.640 - q * 1.5) * s), (x + 0.056, b - (0.640 - q * 1.5) * s)], [0.012, 0.012]) * 0.9)
    KP.hair(cv, hx, hy, s, 1, '#3a2014')
    eye(cv, hx, hy, s, 1, sk)
    S(cv, union(ell(hx - 0.004, hy - 0.040, 0.050, 0.036) * band(-1, hy - 0.024), rrect(hx - 0.055, hy - 0.032, hx + 0.070, hy - 0.020, 0.005)), '#f4f6f8', b=0.014, g=0.7, sh=0.2)        # helmet
    hd = pose['a1'][1]
    S(cv, tube([(hd[0] + 0.010, hd[1] - 0.004), tip], [0.024, 0.016]), sk, b=0.007, g=0.2, sh=0.2)
    for r in (0.030, 0.056):
        cv.add('#d8f2ff', arc(tip[0] + 0.004, tip[1] - 0.002, r, r, -80, 60, 0.010, soft=1.2) * 0.9)
    glint(cv, tip[0] + 0.004, tip[1] - 0.002, 0.036, '#ffffff')
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 13
def chrome(cv, m, w, sh=0.35, ol=0.6, tint=None):
    """polished chrome: the piece mirrors a bright sky, a dark horizon and a warm floor; w = half width of the piece"""
    import paint_light as L2
    d, _ = L2.distance(np.ascontiguousarray(np.asarray(m, np.float32)))
    t = np.clip(d / (w * U), 0, 1)
    h = L2.gauss((np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * w * U).astype(np.float32), 1.3)
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3, scale=0.125), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    q = (gy * 0.92 + gx * 0.40) / np.sqrt(1 + gx * gx + gy * gy)
    xs = [-1.0, -0.62, -0.30, -0.08, 0.02, 0.10, 0.34, 0.60, 0.80, 1.0]
    cs = np.array([C(c) for c in ('#5a4a44', '#c4a898', '#8a8a92', '#262c36', '#39434f', '#a4c0d0', '#ffffff', '#e4f3fb', '#8fb6ca', '#5f8196')])
    col = np.stack([np.interp(q, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)
    if tint is not None:
        col = np.clip(col * (0.45 + 0.75 * C(tint)), 0, 1)
    cv.shape(m, col, bevel=0, shadow=sh, outline=ol, grad=0)


@reg
def fb11_refit_salon():
    """a customer in a barber's chair admires a new chrome arm before a mirror with a ring of bulbs"""
    cv = Canvas(7372)
    cv.fill(vgrad('#bdf0dc', '#7ccfb4', 0.0, 0.80))
    for x in np.arange(0.0, 1.1, 0.125):                                     # tiles
        cv.mul(rect(x, -0.1, x + 0.006, 0.80), 0.12)
    for y in (0.14, 0.265, 0.39, 0.515, 0.64):
        cv.mul(rect(-0.1, y, 1.1, y + 0.006), 0.12)
    S(cv, rect(-0.2, 0.735, 1.2, 0.790), '#f5f2e6', b=0.010, g=0.4, sh=0.2)
    fl = lambda u, v: (0.5 + (u - 0.5) * (1.0 + 1.0 * v), 0.790 + 0.235 * v)      # a chequered floor
    cv.over('#f6f4ea', rect(-0.2, 0.790, 1.2, 1.2))
    for i in range(-4, 14):
        for j in range(3):
            if (i + j) % 2:
                cv.over('#1f6f62', poly([fl(i / 9.0, j / 3.0), fl((i + 1) / 9.0, j / 3.0), fl((i + 1) / 9.0, (j + 1) / 3.0), fl(i / 9.0, (j + 1) / 3.0)]))
    # --- the mirror and its bulbs
    mx, my, mr = 0.640, 0.355, 0.235
    S(cv, ell(mx, my, mr + 0.090), '#e8584a', b=0.020, g=0.7, sh=0.4)
    chrome(cv, ring(mx, my, mr + 0.012, mr + 0.012, 0.030), 0.015, sh=0.2)
    cv.over(agrad('#e8fbff', '#5fa6c4', 55), ell(mx, my, mr))
    for a, b in ((0.10, 0.09), (0.235, 0.03)):
        cv.add('#ffffff', poly([(mx - 0.20 + a, my + 0.24), (mx - 0.20 + a + b, my + 0.24), (mx + 0.10 + a + b, my - 0.26), (mx + 0.10 + a, my - 0.26)]) * ell(mx, my, mr) * 0.45)
    for k in range(12):
        a = math.radians(30 * k + 15)
        x, y = mx + (mr + 0.052) * math.cos(a), my + (mr + 0.052) * math.sin(a)
        cv.glow(ell(x, y, 0.026), '#ffd060', 0.028, 0.8)
        S(cv, ell(x, y, 0.029), '#fff3b8', b=0.012, g=0.9, sh=0.15, ol=0.5)
    # --- the chair
    chrome(cv, rrect(0.300, 0.800, 0.350, 0.930, 0.012), 0.022)
    chrome(cv, ell(0.325, 0.935, 0.150, 0.030), 0.016)
    red = '#e23c36'
    S(cv, tube([(0.115, 0.425), (0.135, 0.590), (0.175, 0.760)], [0.105, 0.120, 0.120]), red, b=0.035, g=0.7)
    S(cv, ell(0.105, 0.335, 0.052, 0.062), red, b=0.028, g=0.7)
    for y in (0.50, 0.58, 0.66):
        cv.mul(line([(0.070, y + 0.005), (0.185, y - 0.015)], 0.008), 0.40)
    # --- the customer
    s, sk = 0.880, '#b97a50'
    pose = {'h': (0.262, 0.262), 'n': (0.236, 0.372), 'p': (0.235, 0.700), 'a2': [(0.330, 0.555), (0.440, 0.610)], 'l2': [(0.470, 0.712), (0.505, 0.890)], 'l1': [(0.485, 0.735), (0.555, 0.905)], 'dir': 1}

    def seat():
        S(cv, rrect(0.130, 0.735, 0.485, 0.815, 0.034), red, b=0.026, g=0.7)
        chrome(cv, tube([(0.140, 0.822), (0.480, 0.822)], [0.022, 0.022]), 0.011)
    KP.fig(cv, pose, s, '#fff6e4', legc='#2c4a86', skin=sk, feet='#3a1c14', before=seat, tw=0.205)
    hx, hy = pose['h']
    KP.hair(cv, hx, hy, s, 1, '#1c1210')
    S(cv, smooth([(hx - 0.075, hy - 0.030), (hx - 0.070, hy - 0.095), (hx - 0.010, hy - 0.128), (hx + 0.060, hy - 0.112), (hx + 0.078, hy - 0.066), (hx + 0.030, hy - 0.062), (hx - 0.020, hy - 0.052)]), '#1c1210', b=0.020, g=0.6, sh=0)       # a quiff
    # --- the new arm
    sh_, el, wr = (0.250, 0.430), (0.420, 0.545), (0.520, 0.375)
    chrome(cv, tube([sh_, ((sh_[0] + el[0]) / 2, (sh_[1] + el[1]) / 2 - 0.002), el], [0.090, 0.098, 0.074]), 0.045)
    chrome(cv, tube([el, ((el[0] + wr[0]) / 2 + 0.005, (el[1] + wr[1]) / 2), wr], [0.074, 0.088, 0.060]), 0.040)
    for p_, r_, c in ((sh_, 0.062, '#ffb23a'), (el, 0.046, '#ffb23a'), (wr, 0.034, '#ffb23a')):
        chrome(cv, ell(*p_, r_), r_)
        S(cv, ell(*p_, r_ * 0.42), c, b=0.010, g=0.9, sh=0.1)
    f = F(wr[0], wr[1], -14, 0.170)
    for a, b, w in (((-0.17, -0.40), (-0.24, -0.78), 0.130), ((-0.05, -0.46), (-0.06, -0.96), 0.138), ((0.075, -0.45), (0.13, -0.92), 0.135), ((0.19, -0.36), (0.31, -0.70), 0.125), ((-0.16, -0.12), (-0.40, -0.42), 0.140)):
        m = ((a[0] + b[0]) / 2 - 0.02, (a[1] + b[1]) / 2)
        chrome(cv, tube(P(f, [a, m, b]), [w * 0.170 * 1.25, w * 0.170 * 1.15, w * 0.170 * 0.9]), 0.010, sh=0.2)
    chrome(cv, smooth(P(f, [(-0.13, 0.04), (-0.22, -0.16), (-0.22, -0.40), (0.0, -0.50), (0.24, -0.40), (0.23, -0.14), (0.13, 0.04)])), 0.030, sh=0.2)
    glint(cv, 0.548, 0.240, 0.060, '#ffffff')
    glint(cv, 0.330, 0.462, 0.040, '#ffffff', 0.8)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 14
@reg
def fb11_exobiochemistry_greenhouse():
    """three bell jars with plants that never grew on Earth: orange, acid yellow, ice blue"""
    cv = Canvas(7373)
    cv.fill(rgrad(0.5, 0.42, 0.85, '#2f6a50', '#081c16', 0.9))
    for x in (0.16, 0.50, 0.84):                                             # the panes of a greenhouse, night behind
        cv.over('#5fa88a', union(rect(x - 0.145, 0.16, x + 0.145, 0.62), ell(x, 0.16, 0.145, 0.13)) * 0.16)
    S(cv, rect(-0.2, 0.765, 1.2, 1.2), vgrad('#2c7a58', '#0c2c20', 0.765, 1.0), b=0.014, g=0.5, sh=0.4)
    cv.over('#7fd8ac', rect(-0.2, 0.768, 1.2, 0.781) * 0.55)
    jars = ((0.205, 0.815, 0.138, 0.470, '#ff7a1c'), (0.795, 0.815, 0.138, 0.470, '#6fd4ff'), (0.500, 0.880, 0.172, 0.660, '#e4f21c'))
    for n, (x, y, w, h, c) in enumerate(jars):
        cv.mul(blur(ell(x + 0.02, y + 0.022, w * 1.18, 0.030), 0.016), 0.6)
        S(cv, ell(x, y, w * 1.16, w * 0.30), '#b98a3a', b=0.016, g=0.8, sh=0.35)                          # brass foot
        D(cv, ell(x, y - 0.014, w * 1.02, w * 0.235), '#1a2a22', b=0.008, g=0.3)
        jar = union(ell(x, y - h + w, w, w * 1.02), rect(x - w, y - h + w, x + w, y - 0.012), ell(x, y - 0.012, w, w * 0.20))
        cv.over('#d8fff0', jar * 0.10)
        cv.glow(ell(x, y - h * 0.45, w * 0.55, h * 0.30), c, 0.06, 0.55)
        S(cv, ell(x, y - 0.026, w * 0.74, w * 0.17), '#3a2a22', b=0.012, g=0.2, sh=0.2)
        b = y - 0.030
        if n == 0:                                                           # orange: a coral of fat tubes with open mouths
            for (x1, y1, x2, y2, q) in ((-0.030, -0.10, -0.076, -0.215, 0.044), (0.034, -0.09, 0.078, -0.180, 0.042), (0.000, -0.15, 0.008, -0.330, 0.056)):
                S(cv, tube([(x + x1 * 0.3, b), (x + x1, b + y1), (x + x2, b + y2)], [q * 0.75, q * 0.85, q * 1.25]), agrad('#ff9a3c', '#d8440c', 60), b=0.018, g=0.7, sh=0.3)
                S(cv, ell(x + x2, b + y2 - 0.004, q * 0.80, q * 0.40), '#ffd08a', b=0.008, g=0.6, sh=0.1)
                cv.over('#7a1c04', ell(x + x2, b + y2 - 0.004, q * 0.50, q * 0.22))
        elif n == 1:                                                         # ice blue: a rosette of crystals, facets light and dark
            for a, L, w in ((90, 0.355, 0.050), (116, 0.265, 0.044), (64, 0.265, 0.044), (142, 0.190, 0.040), (38, 0.190, 0.040), (102, 0.170, 0.040), (77, 0.150, 0.038)):
                q = math.radians(a)
                c_, s_ = math.cos(q) * 0.80, -math.sin(q)
                nx, ny = -s_, c_
                p0, p1, m_ = (x + 0.012 * c_, b + 0.008), (x + L * c_, b + L * s_), (x + L * 0.62 * c_, b + L * 0.62 * s_)
                S(cv, poly([p0, (m_[0] - nx * w * 0.55, m_[1] - ny * w * 0.55), p1, (m_[0] + nx * w * 0.55, m_[1] + ny * w * 0.55)]), '#5fc4f6', b=0.005, g=0.9, sh=0.3, ol=0.6)
                cv.over('#e6faff', poly([p0, (m_[0] - abs(nx) * w * 0.50, m_[1] - ny * w * 0.50 * (1 if nx > 0 else -1)), p1, (m_[0] - abs(nx) * w * 0.05, m_[1])]) * 0.92)
                cv.glow(ell(*p1, 0.008), '#bff0ff', 0.014, 0.8)
        else:                                                                # acid yellow: a ball on a stalk with drops on tentacles
            S(cv, tube([(x, b), (x - 0.018, b - 0.150), (x + 0.004, b - 0.290)], [0.046, 0.034, 0.040]), '#8fb414', b=0.014, g=0.5, sh=0.3)
            for g in (-1, 1):
                S(cv, smooth([(x, b - 0.010), (x + g * 0.050, b - 0.070), (x + g * 0.110, b - 0.095), (x + g * 0.130, b - 0.060), (x + g * 0.070, b - 0.020)]), '#a4c81a', b=0.012, g=0.5, sh=0.2)
            for a in range(-20, 201, 22):
                q = math.radians(a)
                r0, r1 = 0.060, 0.128 if a % 44 else 0.108
                p0, p1 = (x + r0 * math.cos(q), b - 0.345 - r0 * math.sin(q)), (x + r1 * math.cos(q), b - 0.345 - r1 * math.sin(q))
                S(cv, tube([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 0.006), p1], [0.016, 0.012, 0.010]), '#c4dc18', b=0.005, g=0.5, sh=0.15)
                S(cv, ell(*p1, 0.0165), '#fff23a', b=0.008, g=1.0, sh=0.1)
            S(cv, ell(x, b - 0.345, 0.076), rgrad(x - 0.02, b - 0.365, 0.11, '#fdff8a', '#b8cc00'), b=0.034, g=0.8, sh=0.2)
            for px, py in ((-0.026, -0.01), (0.020, 0.022), (0.028, -0.030), (-0.008, 0.036)):
                cv.over('#6e8a00', ell(x + px, b - 0.345 + py, 0.010, 0.009) * 0.8)
        # glass: rim, long lights, knob
        e = np.clip(jar - blur(jar, 0.012) * 0.0, 0, 1)
        rim = np.clip(jar - np.clip(blur(jar, 0.010) * 2 - 1, 0, 1), 0, 1)
        cv.over('#eafff6', rim * 0.85)
        cv.add('#ffffff', blur(tube([(x - w * 0.72, y - h + w * 1.05), (x - w * 0.74, y - h * 0.50), (x - w * 0.74, y - h * 0.16)], [w * 0.13, w * 0.13, w * 0.13]), 0.006) * 0.42)
        cv.add('#ffffff', (tube([(x + w * 0.76, y - h + w * 1.2), (x + w * 0.78, y - h * 0.32)], [w * 0.05, w * 0.05])) * 0.40)
        cv.add('#ffffff', rot(ell(x - w * 0.32, y - h + w * 0.42, w * 0.24, w * 0.09, soft=1.5), 32, x - w * 0.32, y - h + w * 0.42) * 0.8)
        S(cv, ell(x, y - h - 0.024, 0.024 + 0.03 * w), '#dffcf2', b=0.012, g=1.0, sh=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 15
def pill(cv, x, y, L, w, ang, c1='#ffd23c', c2='#fff0b0', sh=0.25):
    """a two-coloured capsule"""
    f = F(x, y, ang)
    S(cv, tube(P(f, [(-L / 2 + w / 2, 0), (L / 2 - w / 2, 0)]), [w, w]), c1, b=w * 0.45, g=1.0, sh=sh, ow=0.008)
    m = tube(P(f, [(0, 0), (L / 2 - w / 2, 0)]), [w, w]) * poly(P(f, [(0, -w), (L, -w), (L, w), (0, w)]))
    D(cv, m, c2, b=w * 0.45, g=1.0, ol=0.2)


@reg
def fb12_nutraceutical_vatworks():
    """a glass drum turns like a carousel, sheets of pink tissue in it; golden capsules drop into a dish"""
    cv = Canvas(7374)
    cv.fill(rgrad(0.5, 0.40, 0.85, '#a8467a', '#2c0c22', 0.9))
    cx, rx, ry, y0, y1 = 0.5, 0.335, 0.080, 0.215, 0.585
    gold = hgrad('#ffe08a', '#a8660e', 0.14, 0.90)
    S(cv, rect(-0.2, 0.905, 1.2, 1.2), vgrad('#7a2a4e', '#3a1024', 0.9, 1.0), b=0.010, g=0.3, sh=0.2)
    S(cv, union(ell(cx, y1 + 0.060, rx + 0.035, ry + 0.010), rect(cx - rx - 0.035, y1, cx + rx + 0.035, y1 + 0.060), ell(cx, y1, rx + 0.035, ry + 0.010)), gold, b=0.018, g=0.8, sh=0.5)
    D(cv, ell(cx, y1, rx, ry), '#4a1430', b=0.010, g=0.3)
    body = union(ell(cx, y0, rx, ry), rect(cx - rx, y0, cx + rx, y1), ell(cx, y1, rx, ry))
    cv.over('#ffd0e4', body * 0.16)
    # --- the sheets, far ones first
    n = 9
    items = sorted([(math.sin(math.radians(20 + 360.0 / n * k)), math.cos(math.radians(20 + 360.0 / n * k)), k) for k in range(n)])
    for s_, c_, k in items:
        pts = []
        for i in range(9):                                                   # upper edge from the axis to the rim
            u = 0.10 + 0.82 * i / 8.0
            pts.append((cx + rx * u * c_, y0 + 0.030 + ry * u * s_ + 0.010 * math.sin(5 * u + k)))
        for i in range(9):                                                   # outer edge, a little wavy
            v = i / 8.0
            u = 0.92 + 0.035 * math.sin(9 * v + 1.7 * k)
            pts.append((cx + rx * u * c_, y0 + 0.030 + (y1 - y0 - 0.050) * v + ry * u * s_))
        for i in range(9):
            u = 0.92 - 0.82 * i / 8.0
            pts.append((cx + rx * u * c_, y1 - 0.020 + ry * u * s_ + 0.012 * math.sin(8 * u + 2 * k)))
        z = 0.5 + 0.5 * s_
        c1, c2 = mix('#a83c68', '#ffa8c4', z), mix('#7c2450', '#f0628e', z)
        m = poly(pts)
        S(cv, m, hgrad(c1, c2, cx - rx * 0.9, cx + rx * 0.9) if c_ > 0 else hgrad(c2, c1, cx - rx * 0.9, cx + rx * 0.9), b=0.014, g=0.35, sh=0.35, ol=0.5)
        if abs(c_) > 0.35:                                                   # fine vessels
            for v in (0.28, 0.55, 0.80):
                y = y0 + 0.03 + (y1 - y0 - 0.05) * v
                cv.over('#c82a58', tube([(cx + rx * 0.14 * c_, y + ry * 0.1 * s_), (cx + rx * 0.50 * c_, y - 0.016 + ry * 0.5 * s_), (cx + rx * 0.86 * c_, y + 0.006 + ry * 0.86 * s_)], [0.012, 0.009, 0.004]) * m * 0.75)
    S(cv, rect(cx - 0.020, y0 - 0.02, cx + 0.020, y1 + 0.010), hgrad('#fff0b0', '#b87414', cx - 0.02, cx + 0.02), b=0.014, g=0.9, sh=0.3)
    # --- glass
    cv.add('#ffe8f2', np.clip(body - blur(body, 0.020), 0, 1) * 0.9)
    cv.add('#ffffff', rect(cx - rx * 0.86, y0 + 0.055, cx - rx * 0.74, y1 + 0.020, soft=2) * 0.50)
    cv.add('#ffffff', rect(cx - rx * 0.70, y0 + 0.065, cx - rx * 0.665, y1 + 0.030, soft=2) * 0.32)
    cv.add('#ffffff', rect(cx + rx * 0.84, y0 + 0.050, cx + rx * 0.90, y1 + 0.012, soft=2) * 0.34)
    # --- the roof of the carousel
    S(cv, smooth([(cx - rx - 0.030, y0 - 0.005), (cx - rx * 0.75, y0 - 0.070), (cx - 0.12, y0 - 0.112), (cx, y0 - 0.118), (cx + 0.12, y0 - 0.112), (cx + rx * 0.75, y0 - 0.070), (cx + rx + 0.030, y0 - 0.005),
                  (cx + rx * 0.7, y0 + 0.052), (cx, y0 + 0.078), (cx - rx * 0.7, y0 + 0.052)]), gold, b=0.030, g=0.9, sh=0.4)
    for k in range(11):
        a = math.radians(180 - 18 * k)
        x, y = cx + (rx + 0.022) * math.cos(a), y0 + (ry + 0.002) * math.sin(a)
        S(cv, ell(x, y + 0.018, 0.034, 0.030), '#ff7aa8' if k % 2 else '#fff0c8', b=0.012, g=0.6, sh=0.2)
    S(cv, ell(cx, y0 - 0.128, 0.030), '#ff7aa8', b=0.014, g=1.0, sh=0.2)
    # --- the spout, the capsules, the dish
    S(cv, poly([(cx - 0.080, y1 + 0.110), (cx + 0.080, y1 + 0.110), (cx + 0.040, y1 + 0.175), (cx - 0.040, y1 + 0.175)]), gold, b=0.016, g=0.8, sh=0.4)
    for x, y, a in ((0.500, 0.795, 80), ):
        pill(cv, x, y, 0.074, 0.036, a)
    S(cv, ell(cx, 0.925, 0.215, 0.050), '#ffffff', b=0.016, g=0.8, sh=0.45)
    D(cv, ell(cx, 0.916, 0.185, 0.036), '#e8c8d8', b=0.012, g=0.3, depth=-0.8)
    for x, y, a in ((0.375, 0.908, 12), (0.625, 0.910, -14), (0.440, 0.892, -30), (0.565, 0.893, 24), (0.500, 0.902, 4), (0.480, 0.868, 38), (0.530, 0.866, -20)):
        pill(cv, x, y, 0.082, 0.038, a)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 16
@reg
def fb12_pressure_hull_works():
    """steel balls with thick portholes are joined like pearls; the string rises from the sea to the stars"""
    cv = Canvas(7375)
    cv.fill(vgrad('#020409', '#14515a', 0.0, 0.70))
    K.stars(cv, 90, region=lambda x, y: y < 0.62)
    K.sea(cv, '#1c9480', horizon=0.700, glint='#a8ffe8', waves=0.6)
    cv.over('#8ff0d8', rect(-0.2, 0.694, 1.2, 0.704) * 0.35)

    def hull(x, y, r, lit):
        S(cv, ell(x, y, r), agrad('#dbe6ea', '#3f5660', 55), b=r * 0.55, g=1.0, sh=0.45)
        cv.mul(arc(x, y - r * 0.10, r * 0.97, r * 0.36, 12, 168, 0.007) * ell(x, y, r), 0.35)
        wx, wy, w = x - r * 0.06, y + r * 0.02, r * 0.56
        S(cv, ell(wx, wy, w), '#93a8b2', b=w * 0.22, g=1.0, sh=0.35)         # thick rim, bolts, a wall of glass
        for k in range(8):
            a = math.radians(45 * k + 22)
            cv.over('#22323a', ell(wx + w * 0.82 * math.cos(a), wy + w * 0.82 * math.sin(a), r * 0.050))
        D(cv, ell(wx, wy, w * 0.66), '#10232a', b=w * 0.16, g=0.5, depth=-1.0)
        g = ell(wx + w * 0.03, wy + w * 0.03, w * 0.50)
        cv.glow(g, lit, r * 0.22, 0.6)
        cv.over(rgrad(wx - w * 0.1, wy - w * 0.12, w * 0.7, lighten(lit, 0.65), lit), g)
        cv.add('#ffffff', arc(wx, wy, w * 0.36, w * 0.36, 190, 260, r * 0.06, soft=1.2) * 0.8)
    pts = [(0.150, 0.800, 0.128), (0.325, 0.640, 0.140), (0.535, 0.475, 0.153)]
    last = (0.790, 0.265, 0.165)

    def joint(a, b, u, w, c):
        dx, dy = b[0] - a[0], b[1] - a[1]
        q = math.hypot(dx, dy)
        x, y = a[0] + dx * u, a[1] + dy * u
        nx, ny = -dy / q, dx / q
        S(cv, tube([(x - nx * w, y - ny * w), (x + nx * w, y + ny * w)], [0.052, 0.052]), c, b=0.018, g=0.9, sh=0.35)
    # crane
    S(cv, line([(last[0], -0.1), (last[0], last[1] - last[2] - 0.050)], 0.014), '#e8c23a', b=0.005, g=0.5)
    S(cv, ring(last[0], last[1] - last[2] - 0.022, 0.030, 0.030, 0.017), '#e8c23a', b=0.007, g=0.8, sh=0.3)
    S(cv, rrect(last[0] - 0.045, last[1] - last[2] - 0.010, last[0] + 0.045, last[1] - last[2] + 0.030, 0.012), '#5f7882', b=0.012, g=0.7)
    for i, (x, y, r) in enumerate(pts):
        if i:
            joint(pts[i - 1], pts[i], 0.49, 0.068, '#b08a3a')
    joint(pts[2], last, 0.47, 0.080, '#b08a3a')
    joint(pts[2], last, 0.585, 0.080, '#d8b052')
    hull(*last, '#ffd25a')
    for q in pts[::-1]:
        hull(*q, '#3fe8bc')
    # the lowest ball lies in the water
    wm = smooth([(-0.05, 0.835), (0.06, 0.822), (0.15, 0.838), (0.25, 0.826), (0.36, 0.842), (0.36, 0.99), (-0.05, 0.99)]) * ell(0.150, 0.800, 0.133)
    cv.over(vgrad('#2fae96', '#0c4a48', 0.82, 0.95), wm * 0.82)
    cv.over('#d8fff4', tube([(0.010, 0.842), (0.080, 0.826), (0.155, 0.838), (0.240, 0.826), (0.310, 0.838)], [0.006, 0.015, 0.012, 0.015, 0.006]) * 0.9)
    # the weld between the last two
    x, y = 0.672, 0.362
    cv.glow(ell(x, y, 0.030), '#ffb040', 0.05, 1.4)
    for k in range(13):
        a = math.radians(28 * k + 6)
        L = 0.045 + 0.055 * ((k * 5) % 7) / 6.0
        cv.over('#ffe9a8', line([(x + 0.018 * math.cos(a), y + 0.018 * math.sin(a)), (x + L * math.cos(a), y + L * math.sin(a))], 0.0085) * 0.95)
    cv.over('#ffffff', ell(x, y, 0.020))
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 17
@reg
def fb12_station_cognition_cluster():
    """a brain of black blocks, violet light in the joints, floating in the shadow"""
    cv = Canvas(7376)
    cv.fill(rgrad(0.50, 0.42, 0.72, '#8a62dc', '#0b0618', 0.80))
    K.stars(cv, 40)
    big = smooth([(0.095, 0.475), (0.100, 0.345), (0.170, 0.225), (0.300, 0.145), (0.460, 0.110), (0.620, 0.125), (0.765, 0.190), (0.865, 0.300), (0.905, 0.430), (0.880, 0.540), (0.800, 0.600),
                  (0.660, 0.610), (0.560, 0.640), (0.430, 0.690), (0.290, 0.690), (0.235, 0.620), (0.150, 0.580)])
    small = rot(ell(0.745, 0.690, 0.140, 0.092), -8, 0.745, 0.690)
    stem = tube([(0.585, 0.640), (0.560, 0.780), (0.525, 0.900)], [0.120, 0.095, 0.070])
    rng = KP._rng(cv, 4)

    def blocks(m, cx, cy, kx, ky, dr, dl, gap, warp=0.0):
        """the region m cut into rows of blocks along arcs round (cx, cy): (mask of the blocks, tone per pixel)"""
        x, y = (XN - cx) / kx, (YN - cy) / ky
        rho, th = np.hypot(x, y), np.arctan2(y, x)
        ir = np.floor(rho / dr).astype(int)
        fr = rho / dr - ir
        dist = np.minimum(fr, 1 - fr) * dr
        tone = Z()
        for r in range(int(ir.max()) + 1):
            sel = ir == r
            if not sel.any():
                continue
            rr = (r + 0.5) * dr
            cuts, a = [], -math.pi - rng.random() * dl / rr
            while a < math.pi + 1:
                cuts.append(a)
                a += dl / rr * (0.75 + 0.85 * rng.random())
            cuts = np.array(cuts)
            k = np.clip(np.searchsorted(cuts, th[sel]) - 1, 0, len(cuts) - 2)
            dc = np.minimum(np.abs(th[sel] - cuts[k]), np.abs(cuts[k + 1] - th[sel])) * rho[sel]
            dist[sel] = np.minimum(dist[sel], dc)
            tone[sel] = rng.random(len(cuts))[k]
        b = np.clip((dist - gap / 2) * U / 1.2 + 0.5, 0, 1).astype(np.float32)
        inner = np.clip(blur(m, 0.006) * 3 - 2, 0, 1)
        return b * inner, tone
    cv.mul(blur(shift(union(big, small, stem), 0.03, 0.05), 0.04), 0.7)
    for m, a in ((stem, (0.55, 0.20, 1.0, 1.0, 0.070, 0.30, 0.012)), (small, (0.62, 0.60, 1.0, 0.75, 0.050, 0.095, 0.011)), (big, (0.485, 0.800, 0.94, 1.0, 0.0935, 0.125, 0.0135))):
        cv.mul(blur(m, 0.012), 0.75)
        cv.glow(m, '#8a30ff', 0.030, 0.55)
        cv.over(rgrad(0.46, 0.40, 0.55, '#f2dcff', '#8a2cff', 0.8), m)
        b, tone = blocks(m, *a)
        form = np.clip(1.25 - 0.95 * np.hypot((XN - 0.36) / 0.62, (YN - 0.24) / 0.60), 0.30, 1.2)[..., None]                 # the whole brain is round
        cb = (C('#1c1830')[None, None] * (1 - tone[..., None]) + C('#574b86')[None, None] * tone[..., None]) * form
        cv.shape(b, np.clip(cb, 0, 1).astype(np.float32), bevel=0.018, gloss=1.0, shadow=0, outline=0.0, grad=0.1)
        cv.add('#a050ff', np.clip(blur(m * (1 - b), 0.012) * 1.1, 0, 1) * 0.55)
    # blocks on their way
    for x, y, q, a in ((0.105, 0.735, 0.034, 20), (0.185, 0.815, 0.024, -15), (0.845, 0.830, 0.030, 12), (0.925, 0.170, 0.026, 30)):
        m = rot(rrect(x - q, y - q * 0.8, x + q, y + q * 0.8, 0.006), a, x, y)
        cv.glow(m, '#8a30ff', 0.020, 0.9)
        S(cv, m, '#2a2440', b=0.012, g=0.9, sh=0, ol=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 18
def hand_parts(f, s, spread=1.0, curl=0.0):
    """the pieces of hand(): thumb, four fingers, palm"""
    w = lambda *q: [k * s for k in q]
    fing = [((0.175, -0.42), (0.265, -0.86), 0.135), ((0.060, -0.46), (0.085, -0.98), 0.140), ((-0.060, -0.45), (-0.085, -0.93), 0.134), ((-0.170, -0.39), (-0.245, -0.74), 0.118)]
    out = [tube(P(f, [(0.10, -0.10), (0.30, -0.24), (0.42 + 0.02 * spread, -0.50)]), w(0.24, 0.165, 0.115))]
    for a, b, q in fing:
        b = (a[0] + (b[0] - a[0]) * spread, b[1] + 0.22 * curl)
        out.append(tube(P(f, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b]), w(q * 1.05, q, q * 0.78)))
    out.append(smooth(P(f, [(-0.16, 0.06), (-0.235, -0.16), (-0.245, -0.38), (-0.17, -0.47), (0.0, -0.50), (0.17, -0.48), (0.245, -0.36), (0.225, -0.14), (0.155, 0.06)])))
    return out


@reg
def fb12_claytronic_hull_swarm():
    """grey grains flow together to a hand that covers a hole in the hull, under an orange alarm lamp"""
    cv = Canvas(7377)
    cv.fill(rgrad(0.14, 0.10, 1.15, '#ff9a34', '#2a1008', 0.62))
    rng = cv.rng
    for x in (0.335, 0.965):                                                 # plates and ribs of the wall
        S(cv, rect(x - 0.026, -0.1, x + 0.026, 1.1), rgrad(0.14, 0.10, 1.15, '#ffa850', '#3a180c', 0.6), b=0.014, g=0.3, sh=0.4)
    for y in (0.055, 0.700):
        cv.mul(rect(-0.1, y, 1.1, y + 0.012), 0.5)
        for x in np.arange(0.05, 1.0, 0.085):
            cv.mul(ell(x, y + 0.036, 0.008), 0.4)
    # --- the hole
    hx, hy = 0.665, 0.335
    a_ = [(math.radians(18 * k), 0.205 * (1.0 + 0.16 * ((k * 7) % 5 - 2) / 2.0)) for k in range(20)]
    hole = poly([(hx + r * math.cos(a), hy + r * 0.98 * math.sin(a)) for a, r in a_])
    S(cv, poly([(hx + r * (1.22 + 0.16 * (k % 2)) * math.cos(a), hy + r * (1.20 + 0.16 * (k % 2)) * math.sin(a)) for k, (a, r) in enumerate(a_)]), '#c4743a', b=0.018, g=0.6, sh=0.35)
    cv.over(vgrad('#02030a', '#0c1636', 0.1, 0.6), hole)
    K_ = cv.img.copy()
    K.stars(cv, 260)
    cv.img = (K_ * (1 - hole[..., None]) + cv.img * hole[..., None]).astype(np.float32)
    cv.over('#160904', np.clip(blur(hole, 0.006) * 2, 0, 1) * (1 - hole) * 0.9)
    for k in range(15):                                                      # the air on its way out
        a = math.radians(360.0 / 15 * k + 9)
        r0, r1 = 0.30 + 0.05 * (k % 3), 0.42 + 0.06 * (k % 2)
        cv.add('#ffe2b8', tube([(hx + r0 * math.cos(a), hy + r0 * math.sin(a)), (hx + r1 * math.cos(a + 0.10), hy + r1 * math.sin(a + 0.10))], [0.004, 0.012]) * 0.42)
    # --- the lamp
    K.rays(cv, 0.150, 0.125, '#ffb050', 10, 0.55, 0.75)
    S(cv, rrect(0.075, 0.155, 0.225, 0.200, 0.012), '#4a3a34', b=0.012, g=0.4)
    S(cv, union(ell(0.150, 0.120, 0.058, 0.062), rect(0.092, 0.120, 0.208, 0.160)), '#ff7a10', b=0.026, g=1.0, sh=0.2)
    cv.glow(ell(0.150, 0.120, 0.045), '#ffc060', 0.06, 1.2)
    cv.over('#fff0c0', ell(0.146, 0.118, 0.024, 0.028))
    # --- the hand of grains: lit as one body
    f = F(0.330, 0.820, -34, 0.760, 1)
    parts = hand_parts(f, 0.760, spread=1.15)
    m = union(*parts)
    lit = Canvas(1)
    lit.fill('#a9b0b8')
    for p_ in parts:
        S(lit, p_, '#b4bbc4', b=0.045, g=0.35, sh=0.5, ol=0.8)
    L = blur(lum_(lit.img), 0.004)
    fore = tube([(0.02, 1.10), (0.14, 0.985), (0.330, 0.820)], [0.34, 0.24, 0.18])
    cv.mul(blur(shift(m, 0.022, 0.034), 0.018), 0.60)
    st = 0.0205
    X_, Y_, R_, C_ = [], [], [], []
    dust = blur(m, 0.035)
    for _ in range(1500):                                                    # loose grains drawn in from all sides
        x, y = rng.random(), rng.random()
        px, py = int(x * (U - 1)), int(y * (U - 1))
        if rng.random() < 0.75 * dust[py, px] + 0.9 * fore[py, px] + 0.10 * (x < 0.55) * (y > 0.45):
            X_.append(x); Y_.append(y); R_.append(0.0060 + 0.0045 * rng.random()); C_.append(C('#8d949c') * (0.75 + 0.35 * rng.random()))
    grains(cv, X_, Y_, R_, np.array(C_), amb=0.35)
    X_, Y_, R_, C_ = [], [], [], []
    for j in range(int(1.06 / (st * 0.866))):
        for i in range(int(1.06 / st)):
            x, y = -0.02 + (i + 0.5 * (j % 2)) * st + rng.normal(0, 0.0028), -0.02 + j * st * 0.866 + rng.normal(0, 0.0028)
            px, py = int(round(x * U)), int(round(y * U))
            if not (0 <= px < W and 0 <= py < H):
                continue
            if m[py, px] > 0.5:
                X_.append(x); Y_.append(y); R_.append(0.0133); C_.append(np.clip(C('#ccd4dc') * (0.12 + 1.05 * L[py, px]) * (0.92 + 0.12 * rng.random()), 0, 1))
            elif fore[py, px] > 0.5 and rng.random() < 0.80:
                X_.append(x); Y_.append(y); R_.append(0.0125); C_.append(C('#a9b0b8') * (0.72 + 0.25 * rng.random()))
    grains(cv, X_, Y_, R_, np.array(C_), amb=0.40)
    e = blur(m, 0.012)
    cv.add('#ff8a2a', np.clip(e - shift(e, 0.014, 0.018), 0, 1) * m * 0.75)                                # alarm light on its edges
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 19
def lum_(a):
    return (a[..., 0] * 0.30 + a[..., 1] * 0.59 + a[..., 2] * 0.11).astype(np.float32)


@reg
def fb12_high_orbit_quarantine():
    """a lonely module with yellow and black bands, a wide gap to the station, one tiny shuttle on its way"""
    cv = Canvas(7378)
    cv.fill(vgrad('#030306', '#0c0a10', 0.0, 0.8))
    K.stars(cv, 70)
    # --- the night side of a planet with the first light along its edge
    d = np.hypot(XN - 0.62, (YN - 2.02)) - 1.16
    edge_ = np.exp(-((XN - 0.80) / 0.50) ** 2)
    cv.add('#ff9a1c', np.clip(np.exp(-np.abs(d) / 0.045) * edge_ * 0.75 * (d > -0.01), 0, 1).astype(np.float32))
    cv.over('#0b0705', np.clip(-d * U / 1.5 + 0.5, 0, 1).astype(np.float32))
    cv.add('#ffd23c', np.clip(1 - np.abs(d) / 0.010, 0, 1).astype(np.float32) * edge_.astype(np.float32) * 1.0)
    cv.add('#ff7a10', (np.clip(1 + d / 0.09, 0, 1) ** 2 * (d < 0) * edge_ * 0.35).astype(np.float32))
    # --- the station, only its near corner in the picture
    f = F(0.02, 0.715, 24)
    S(cv, tube(P(f, [(-0.3, 0.0), (0.155, 0.0)]), [0.260, 0.260]), '#8b939e', b=0.07, g=0.4, sh=0.3)
    S(cv, tube(P(f, [(0.145, -0.098), (0.145, 0.098)]), [0.050, 0.050]), '#565e69', b=0.016, g=0.6)
    for u in (-0.02, 0.040, 0.100):
        for v in (-0.060, -0.005, 0.050):
            m = rot(rrect(*(np.array(f(u, v)) - (0.018, 0.013)), *(np.array(f(u, v)) + (0.018, 0.013)), 0.005), 24, *f(u, v))
            cv.glow(m, '#ffb03a', 0.010, 0.6)
            cv.over('#ffe08a', m)
    S(cv, tube(P(f, [(0.175, 0.0), (0.225, 0.0)]), [0.090, 0.090]), '#a9b2bd', b=0.024, g=0.6)
    # --- the module
    mx, my, a = 0.655, 0.330, -14
    g = F(mx, my, a)
    for s_ in (-1, 1):                                                       # its own power
        S(cv, tube(P(g, [(0.0, 0.0), (0.0, s_ * 0.185)]), [0.022, 0.022]), '#aab2ba', b=0.008, g=0.6)
        S(cv, poly(P(g, [(-0.072, s_ * 0.165), (0.072, s_ * 0.165), (0.072, s_ * 0.262), (-0.072, s_ * 0.262)])), '#2f58b8', b=0.008, g=0.9)
        for q in (-0.024, 0.024):
            cv.over('#bcd2ff', line(P(g, [(q, s_ * 0.168), (q, s_ * 0.260)]), 0.006) * 0.7)
    body = poly(P(g, [(-0.175, -0.115), (0.175, -0.115), (0.175, 0.115), (-0.175, 0.115)]))
    caps = union(tube(P(g, [(-0.155, -0.050), (-0.155, 0.050)]), [0.130, 0.130]), tube(P(g, [(0.155, -0.050), (0.155, 0.050)]), [0.130, 0.130]))
    S(cv, caps, '#c9ced4', b=0.04, g=0.8, sh=0.4)
    S(cv, tube(P(g, [(0.205, -0.022), (0.205, 0.022)]), [0.060, 0.060]), '#4a5058', b=0.016, g=0.6)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    lu, lv = (XN - mx) * ca - (YN - my) * sa, (XN - mx) * sa + (YN - my) * ca
    lit = np.clip(0.30 + 0.95 * np.sqrt(np.clip(1 - ((lv + 0.035) / 0.155) ** 2, 0, 1)), 0, 1.15)[..., None]
    st = (np.floor((lu + lv * 0.75) / 0.043) % 2 == 0)[..., None]
    col = np.where(st, C('#ffcf14'), C('#17140e')) * lit
    S(cv, body, np.clip(col, 0, 1).astype(np.float32), b=0.012, g=0.5, sh=0.35, grad=0)
    mid = poly(P(g, [(-0.085, -0.115), (0.085, -0.115), (0.085, 0.115), (-0.085, 0.115)]))
    S(cv, mid, np.clip(C('#f0f2f2') * lit, 0, 1).astype(np.float32), b=0.008, g=0.4, sh=0.2, grad=0)
    S(cv, ell(mx, my, 0.066), '#59626c', b=0.018, g=0.9, sh=0.2)
    w = ell(mx, my, 0.049)
    cv.glow(w, '#ffc23a', 0.03, 0.6)
    cv.over('#ffe28a', w)

    def guest():                                                             # someone looks out towards the station
        s = 0.42
        cv.over('#2a4a5a', smooth([(mx - 0.050, my + 0.070), (mx - 0.034, my + 0.030), (mx + 0.004, my + 0.018), (mx + 0.040, my + 0.032), (mx + 0.056, my + 0.070)]))
        KP.head(cv, mx + 0.002, my - 0.006, s, -1, '#b87a50')
        KP.hair(cv, mx + 0.002, my - 0.006, s, -1, '#1c1210')
    clip_draw(cv, w, guest)
    x, y = g(0.0, -0.128)
    cv.glow(ell(*g(-0.150, -0.135), 0.014), '#ff3020', 0.035, 1.3)
    S(cv, ell(*g(-0.150, -0.135), 0.018), '#ff4a34', b=0.008, g=1.0, sh=0)
    # --- the shuttle and the way it takes
    p0, p1 = f(0.245, 0.0), g(-0.225, 0.0)
    for k in range(9):
        u = (k + 0.5) / 9.0
        if abs(u - 0.46) < 0.13:
            continue
        cv.over('#ffd23c', ell(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0.0062) * 0.85)
    ang = math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]))
    x, y = p0[0] + (p1[0] - p0[0]) * 0.50, p0[1] + (p1[1] - p0[1]) * 0.50
    h = F(x, y, ang, 1.40)
    fl_ = smooth(P(h, [(-0.030, -0.011), (-0.052, -0.013), (-0.084, 0.0), (-0.052, 0.013), (-0.030, 0.011)]))
    cv.glow(fl_, '#ff8a20', 0.022, 1.2)
    cv.over('#ffb040', blur(fl_, 0.003))
    S(cv, smooth(P(h, [(-0.034, -0.017), (0.012, -0.018), (0.044, 0.0), (0.012, 0.018), (-0.034, 0.017)])), '#ffffff', b=0.010, g=0.7, sh=0)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 20
@reg
def fb12_transmutation_assay_ring():
    """a thin ring of magnets round a habitat; two beams meet in a flash, and a ball of gold is there"""
    cv = Canvas(7379)
    K.space(cv, '#0a0c18', neb='#3a2a12', nstars=70)
    cx, cy, rx, ry, tl = 0.500, 0.395, 0.415, 0.225, -9
    t = math.radians(tl)
    pt = lambda a, k=1.0: (cx + rx * k * math.cos(a) * math.cos(t) + ry * k * math.sin(a) * math.sin(t), cy - rx * k * math.cos(a) * math.sin(t) + ry * k * math.sin(a) * math.cos(t))

    def magnet(a, z):
        x, y = pt(a)
        x2, y2 = pt(a + 0.02)
        ang = math.degrees(math.atan2(-(y2 - y), x2 - x))
        k = 0.95 + 0.50 * z                                                  # nearer ones are larger
        f = F(x, y, ang, k)
        S(cv, poly(P(f, [(-0.020, -0.034), (0.020, -0.034), (0.020, 0.034), (-0.020, 0.034)])), mix('#5a6472', '#f2f5f8', 0.25 + 0.75 * z), b=0.010, g=0.6, sh=0.25)
        D(cv, poly(P(f, [(-0.008, -0.036), (0.008, -0.036), (0.008, 0.036), (-0.008, 0.036)])), mix('#6a4a14', '#ffc63a', 0.25 + 0.75 * z), b=0.005, g=0.7)
    hit = math.radians(98)
    n = 24
    A = [2 * math.pi * k / n for k in range(n)]
    ringl = lambda a0, a1, w: tube([pt(a0 + (a1 - a0) * i / 40.0) for i in range(41)], [w] * 41)
    back = ringl(math.pi, 2 * math.pi, 0.012)
    S(cv, back, '#7a8494', b=0.004, g=0.6, sh=0, ol=0.5)
    for a in A:
        if math.sin(a) < -0.02:
            magnet(a, 0.5 + 0.5 * math.sin(a))
    # --- the habitat inside: a drum with lit decks, two caps, a mast
    S(cv, rect(cx - 0.007, cy - 0.190, cx + 0.007, cy - 0.06), '#c4ccd4', b=0.003, g=0.6)
    S(cv, ell(cx, cy - 0.195, 0.014), '#ffc63a', b=0.006, g=0.9)
    hab = rrect(cx - 0.165, cy - 0.095, cx + 0.165, cy + 0.085, 0.055)
    S(cv, hab, vgrad('#ffffff', '#8492a4', cy - 0.10, cy + 0.09), b=0.050, g=0.8, sh=0.4)
    for y in (cy - 0.036, cy + 0.028):
        for i in range(7):
            x = cx - 0.114 + 0.038 * i
            m = rrect(x - 0.0125, y - 0.012, x + 0.0125, y + 0.012, 0.004)
            cv.over('#ffc64a', m)
            cv.glow(m, '#ffb030', 0.008, 0.4)
    S(cv, tube([(cx - 0.172, cy - 0.055), (cx - 0.172, cy + 0.045)], [0.034, 0.034]), '#5f6b7a', b=0.012, g=0.7, sh=0.2)
    S(cv, tube([(cx + 0.172, cy - 0.055), (cx + 0.172, cy + 0.045)], [0.034, 0.034]), '#5f6b7a', b=0.012, g=0.7, sh=0.2)
    # --- the near half, its beams
    S(cv, ringl(0.0, math.pi, 0.015), '#c2cad4', b=0.005, g=0.7, sh=0.35, ol=0.5)
    for a in A:
        if math.sin(a) >= -0.02 and abs(a - hit) > 0.16:
            magnet(a, 0.5 + 0.5 * math.sin(a))
    for a0, c in ((math.radians(10), '#ffd23c'), (math.radians(184), '#9fd8ff')):
        m = ringl(a0, hit, 0.017)
        w = np.clip(1 - np.hypot(XN - pt(hit)[0], YN - pt(hit)[1]) / 0.62, 0, 1).astype(np.float32)
        cv.glow(m * w, c, 0.024, 1.5)
        cv.over(lighten(c, 0.55), m * np.clip(w * 1.6, 0, 1))
    # --- flash and gold
    x, y = pt(hit)
    cv.glow(ell(x, y, 0.06), '#ffe9b0', 0.09, 1.3)
    K.rays(cv, x, y, '#fff0c4', 9, 0.75, 0.42)
    bx, by, r = x + 0.012, y + 0.176, 0.088
    for q, w, a0 in ((0.190, 0.026, 0), (0.110, 0.018, 45)):
        for a in (0, 90):
            u = math.radians(a + a0)
            cv.add('#ffffff', tube([(x - q * math.cos(u), y - q * math.sin(u)), (x, y), (x + q * math.cos(u), y + q * math.sin(u))], [0.002, w, 0.002]) * 0.9)
    cv.over('#ffffff', ell(x, y, 0.036))
    S(cv, ell(bx, by, r), rgrad(bx - 0.028, by - 0.036, 0.15, '#fff3a8', '#c07708', 0.9), b=0.050, g=1.0, sh=0.4)
    cv.add('#fff8d8', arc(bx, by, r * 0.80, r * 0.80, 25, 110, 0.012, soft=2) * 0.45)
    cv.over('#ffffff', rot(ell(bx - 0.028, by - 0.040, 0.024, 0.014), 38, bx - 0.028, by - 0.040) * 0.95)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 21
@reg
def fb12_closed_biosphere_deck():
    """a cut through living soil on a thin steel deck: mushrooms, roots, a worm, a beetle; the stars right underneath"""
    cv = Canvas(7380)
    cv.fill(vgrad('#d9f2c4', '#8fcf6a', 0.0, 0.32))
    rng = cv.rng
    # --- soil
    top = 0.330 + 0.014 * np.sin(XN * 9.0 + 0.6) + 0.008 * np.sin(XN * 21)
    soil = (np.clip((YN - top) * U / 1.5 + 0.5, 0, 1) * (YN < 0.80)).astype(np.float32)
    n1, n2 = noise(rng, 9, 3), noise(rng, 26, 2)
    k = np.clip((YN - 0.33) / 0.46, 0, 1)
    c = (C('#5a3418') * (1 - k[..., None]) + C('#9a6232') * k[..., None]) * (0.70 + 0.42 * n1 + 0.28 * n2)[..., None]
    cv.over(np.clip(c, 0, 1).astype(np.float32), soil)
    for x, y, r, sd in ((0.90, 0.700, 0.050, 3), (0.105, 0.690, 0.038, 9), (0.585, 0.735, 0.030, 5), (0.955, 0.480, 0.030, 8)):
        rock(cv, x, y, r, sd, '#b0a08c', sx=1.25, craters=0, amb=0.4)
    # --- grass and herbs behind
    for i in range(34):
        x = -0.02 + 0.0315 * i + rng.normal(0, 0.006)
        h = 0.060 + 0.055 * rng.random()
        b = rng.normal(0, 0.020)
        yb = 0.345 + 0.014 * math.sin(x * 9.0 + 0.6)
        S(cv, tube([(x, yb), (x + b * 0.4, yb - h * 0.6), (x + b, yb - h)], [0.016, 0.013, 0.003]), ('#3f9a34', '#5fbf3c', '#2f7f36')[i % 3], b=0.005, g=0.3, sh=0.1, ol=0.45)
    # --- a plant with its root: a tap root, thin side roots
    rx_ = 0.815
    for s_, y, L in ((-1, 0.405, 0.165), (1, 0.430, 0.130), (-1, 0.490, 0.140), (1, 0.525, 0.120), (-1, 0.575, 0.105), (1, 0.620, 0.080), (-1, 0.660, 0.060)):
        S(cv, tube([(rx_, y), (rx_ + s_ * L * 0.45, y + 0.018), (rx_ + s_ * L * 0.80, y + 0.060), (rx_ + s_ * L, y + 0.100)], [0.022, 0.016, 0.011, 0.004]), '#f3dca6', b=0.007, g=0.2, sh=0.35)
        S(cv, tube([(rx_ + s_ * L * 0.45, y + 0.018), (rx_ + s_ * L * 0.62, y - 0.010), (rx_ + s_ * L * 0.86, y - 0.006)], [0.011, 0.009, 0.004]), '#f3dca6', b=0.004, g=0.2, sh=0.25)
    S(cv, tube([(rx_ - 0.004, 0.330), (rx_, 0.42), (rx_ - 0.006, 0.55), (rx_ + 0.008, 0.66), (rx_, 0.770)], [0.066, 0.056, 0.036, 0.020, 0.005]), '#f6e0ae', b=0.018, g=0.3, sh=0.45)
    S(cv, tube([(rx_ - 0.004, 0.345), (rx_ + 0.006, 0.25), (rx_ - 0.004, 0.140)], [0.026, 0.020, 0.014]), '#3f9a34', b=0.008, g=0.4, sh=0.2)
    for s_, y, L in ((-1, 0.265, 0.110), (1, 0.240, 0.115), (-1, 0.185, 0.090), (1, 0.165, 0.085)):
        x0_, x1_ = rx_, rx_ + s_ * L
        S(cv, smooth([(x0_, y), (x0_ + s_ * L * 0.30, y - 0.052), (x0_ + s_ * L * 0.72, y - 0.058), (x1_, y - 0.024), (x0_ + s_ * L * 0.68, y - 0.002), (x0_ + s_ * L * 0.30, y + 0.006)]), '#58c040', b=0.012, g=0.5, sh=0.25)
        cv.mul(tube([(x0_, y - 0.002), (x0_ + s_ * L * 0.5, y - 0.030), (x1_, y - 0.024)], [0.006, 0.006, 0.003]), 0.35)
    S(cv, smooth([(rx_ - 0.004, 0.150), (rx_ - 0.030, 0.115), (rx_ - 0.004, 0.070), (rx_ + 0.024, 0.115)]), '#7ad85a', b=0.010, g=0.5, sh=0.2)
    # --- threads of the fungus under the mushrooms
    for p_ in ([(0.27, 0.36), (0.21, 0.43), (0.12, 0.47), (0.07, 0.56)], [(0.27, 0.36), (0.29, 0.45), (0.23, 0.53), (0.25, 0.60)], [(0.28, 0.36), (0.36, 0.42), (0.44, 0.43), (0.50, 0.40)], [(0.21, 0.43), (0.17, 0.52)], [(0.36, 0.42), (0.39, 0.49)]):
        cv.over('#fff4dc', tube(p_, [0.012] + [0.009] * (len(p_) - 2) + [0.004]) * 0.85)
    # --- mushrooms
    for x, b, h, r, cc in ((0.375, 0.345, 0.115, 0.075, '#e2432c'), (0.240, 0.350, 0.200, 0.125, '#e2432c')):
        S(cv, smooth([(x - r * 0.24, b), (x - r * 0.17, b - h * 0.5), (x - r * 0.18, b - h), (x + r * 0.18, b - h), (x + r * 0.17, b - h * 0.5), (x + r * 0.28, b)]), '#fff2d8', b=0.016, g=0.3)
        S(cv, ell(x, b - h + 0.004, r * 0.80, r * 0.20), '#e8cfa4', b=0.008, g=0.1, sh=0.2)
        S(cv, smooth([(x - r, b - h + 0.004), (x - r * 0.88, b - h - r * 0.45), (x - r * 0.42, b - h - r * 0.86), (x + r * 0.05, b - h - r * 0.95), (x + r * 0.50, b - h - r * 0.82), (x + r * 0.90, b - h - r * 0.42), (x + r, b - h + 0.004), (x, b - h + r * 0.12)]), cc, b=0.030, g=0.8)
        for u, v, q in ((-0.50, -0.34, 0.15), (0.02, -0.62, 0.17), (0.52, -0.36, 0.14), (0.10, -0.20, 0.11), (-0.22, -0.10, 0.09)):
            cv.over('#fff8ea', ell(x + u * r, b - h + v * r, q * r, q * r * 0.82))
    # --- the earthworm in its tunnel
    w_ = [(0.135, 0.660), (0.215, 0.605), (0.300, 0.640), (0.365, 0.705), (0.455, 0.690), (0.500, 0.610), (0.465, 0.540)]
    cv.mul(blur(tube(w_, [0.088] * 7), 0.008), 0.62)
    worm = tube(w_, [0.034, 0.056, 0.062, 0.062, 0.062, 0.056, 0.036], bend=0.25)
    S(cv, worm, '#f0909a', b=0.024, g=0.9, sh=0.35)
    S(cv, tube([(0.345, 0.685), (0.390, 0.708)], [0.066, 0.066]), '#ffb4a8', b=0.024, g=0.8, sh=0, ol=0.35)       # its saddle
    Pw = np.array(w_)
    for i in range(len(Pw) - 1):
        for u in (0.15, 0.40, 0.65, 0.90):
            x, y = Pw[i] + (Pw[i + 1] - Pw[i]) * u
            dx, dy = Pw[i + 1] - Pw[i]
            q = math.hypot(dx, dy)
            cv.mul(line([(x - dy / q * 0.03, y + dx / q * 0.03), (x + dy / q * 0.03, y - dx / q * 0.03)], 0.006) * worm, 0.30)
    # --- the beetle climbs on the soil
    bx, by = 0.545, 0.292
    for u in (-0.050, 0.0, 0.052):
        S(cv, tube([(bx + u, by + 0.010), (bx + u * 1.25 + 0.012, by + 0.028), (bx + u * 1.35 + 0.020, by + 0.055)], [0.014, 0.012, 0.009]), '#15110d', b=0.004, g=0.4, sh=0.2)
    S(cv, ell(bx + 0.080, by + 0.002, 0.036, 0.034), '#1c1712', b=0.014, g=0.9)
    S(cv, tube([(bx + 0.104, by - 0.012), (bx + 0.140, by - 0.045), (bx + 0.158, by - 0.040)], [0.010, 0.008, 0.010]), '#15110d', b=0.003, g=0.4, sh=0.1)
    S(cv, smooth([(bx - 0.098, by + 0.022), (bx - 0.092, by - 0.030), (bx - 0.040, by - 0.068), (bx + 0.030, by - 0.062), (bx + 0.064, by - 0.022), (bx + 0.062, by + 0.024), (bx - 0.02, by + 0.032)]), agrad('#3fe0a0', '#0c4a6a', 60), b=0.030, g=1.0)
    cv.mul(tube([(bx - 0.094, by - 0.008), (bx - 0.02, by - 0.026), (bx + 0.062, by - 0.010)], [0.005, 0.008, 0.005]), 0.6)
    cv.over('#fff6d0', ell(bx + 0.092, by - 0.006, 0.008))
    # --- the deck, and below it nothing
    cv.over(vgrad('#04060f', '#0a1230', 0.86, 1.0), rect(-0.2, 0.840, 1.2, 1.2))
    for x, y, q in ((0.12, 0.905, 0.008), (0.235, 0.935, 0.006), (0.36, 0.898, 0.009), (0.475, 0.930, 0.006), (0.60, 0.905, 0.008), (0.715, 0.938, 0.007), (0.80, 0.900, 0.006), (0.895, 0.925, 0.009), (0.30, 0.915, 0.005), (0.66, 0.89, 0.005)):
        cv.over('#ffffff', ell(x, y, q, soft=1.0))
    S(cv, rect(-0.2, 0.788, 1.2, 0.852), vgrad('#dfe7ee', '#66788a', 0.788, 0.852), b=0.012, g=0.8, sh=0.4)
    for x in np.arange(0.085, 1.0, 0.105):
        S(cv, ell(x, 0.819, 0.0135), '#8fa0b0', b=0.006, g=0.9, sh=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 22
@reg
def fb12_low_g_physiology_institute():
    """three bodies in one drawn circle and square: raised under heavy, normal and faint gravity"""
    cv = Canvas(7381)
    K.parchment(cv, '#f0dfae')
    ink = '#5a3418'
    cx, cy, r_ = 0.5, 0.505, 0.402
    cv.over(ink, ring(cx, cy, r_, r_, 0.014) * 0.85)
    q = 0.356
    cv.over(ink, sub(rect(cx - q - 0.007, 0.907 - 2 * q - 0.007, cx + q + 0.007, 0.914), rect(cx - q + 0.007, 0.907 - 2 * q + 0.007, cx + q - 0.007, 0.900)) * 0.85)
    for k in range(1, 10):                                                   # a scale along the sides
        y = 0.907 - 2 * q * k / 10.0
        for s_ in (-1, 1):
            cv.over(ink, line([(cx + s_ * q, y), (cx + s_ * (q - (0.050 if k % 5 == 0 else 0.028)), y)], 0.008) * 0.75)

    def body(x, base, h, hr, sw, hw, aw, lw, skin, hair, dark, leg=0.475):
        """a person from the front: height, head radius, half widths of shoulders and hips, widths of arm and leg"""
        hy = base - h + hr * 1.18
        ny, py = hy + hr * (1.50 if h > 0.5 else 1.22), base - leg * h
        al = 0.40 * h
        S(cv, tube([(x, hy + hr * 0.4), (x, ny + 0.4 * hr)], [min(hr * 1.1, sw * 1.05), min(hr * 1.35, sw * 1.3)]), darken(skin, 0.14), b=0.012, g=0.1, sh=0, ow=0.008)
        for s_ in (-1, 1):
            a = [(x + s_ * sw * 0.90, ny + aw * 0.45), (x + s_ * (sw + 0.30 * aw + 0.055 * h), ny + 0.50 * al), (x + s_ * (sw + 0.40 * aw + 0.105 * h), ny + 0.96 * al)]
            S(cv, tube(a + [(a[2][0] + s_ * 0.012, a[2][1] + aw * 0.72)], [aw * 1.22, aw, aw * 0.76, aw * 0.62]), skin, b=aw * 0.4, g=0.2, sh=0.25, ow=0.008)
            l_ = [(x + s_ * hw * 0.52, py - 0.01), (x + s_ * hw * 0.66, base - 0.255 * h), (x + s_ * hw * 0.70, base - 0.17 * h), (x + s_ * hw * 0.74, base - 0.030)]
            S(cv, tube(l_, [lw * 1.25, lw * 0.90, lw * 0.96, lw * 0.62]), skin, b=lw * 0.4, g=0.2, sh=0.25, ow=0.008)
            S(cv, tube([(l_[3][0], base - 0.016), (l_[3][0] + s_ * lw * 0.55, base - 0.012)], [lw * 0.62, lw * 0.50]), skin, b=lw * 0.2, g=0.1, sh=0.2, ow=0.008)
        c = [(x - hr * 0.55, ny - 0.010), (x - sw * 0.85, ny + 0.006), (x - sw * 1.03, ny + 0.045), (x - sw * 0.98, ny + 0.16 * h), (x - (0.45 * sw + 0.45 * hw), ny + 0.25 * h), (x - hw * 1.02, py - 0.035), (x - hw * 0.90, py + 0.012)]
        S(cv, smooth(c + [(x, py + 0.022)] + [(2 * x - u, v) for u, v in c[::-1]]), skin, b=sw * 0.5, g=0.22, sh=0.15, ow=0.008)
        up, dn = 0.085 * h + 0.004, 0.115 * h
        t_ = [(x - hw * 1.05, py - up), (x - hw * 1.14, py + 0.02), (x - hw * 1.10, py + dn), (x - hw * 0.14, py + dn + 0.003), (x, py + 0.045 * h)]
        S(cv, smooth(t_ + [(2 * x - u, v) for u, v in t_[:-1][::-1]], 3), dark, b=0.012, g=0.25, sh=0.1, ow=0.008)
        cv.mul(tube([(x - sw * 0.62, ny + 0.115 * h), (x - sw * 0.2, ny + 0.135 * h), (x, ny + 0.12 * h), (x + sw * 0.2, ny + 0.135 * h), (x + sw * 0.62, ny + 0.115 * h)], [0.004, 0.009, 0.006, 0.009, 0.004]), 0.34)
        cv.mul(line([(x, ny + 0.03), (x, py - 0.07)], 0.007), 0.26)
        m, ears, hm = KP.back_head_m(x, hy, hr)
        D(cv, ears, darken(skin, 0.08), b=0.005, g=0.1)
        S(cv, m, skin, b=hr * 0.5, g=0.2, sh=0.15, ow=0.008)
        fr = smooth([(x + u * hr, hy + v * hr) for u, v in ((-1.05, 0.10), (-1.02, -0.55), (-0.54, -1.08), (0, -1.22), (0.54, -1.08), (1.02, -0.55), (1.05, 0.10), (0.84, -0.26), (0.58, -0.50), (-0.28, -0.62), (-0.60, -0.44), (-0.84, -0.22))])
        D(cv, fr, hair, b=hr * 0.25, g=0.35)
        dk = C(skin) * np.float32([0.20, 0.13, 0.12])                        # eyes, brows, nose, a small smile
        for s_ in (-1, 1):
            cv.over(dk, ell(x + s_ * 0.36 * hr, hy + 0.08 * hr, 0.125 * hr, 0.150 * hr))
            cv.over(dk, tube([(x + s_ * 0.18 * hr, hy - 0.20 * hr), (x + s_ * 0.38 * hr, hy - 0.27 * hr), (x + s_ * 0.58 * hr, hy - 0.17 * hr)], [0.05 * hr, 0.10 * hr, 0.05 * hr]) * 0.8)
        cv.over(dk, tube([(x + 0.02 * hr, hy + 0.12 * hr), (x + 0.11 * hr, hy + 0.36 * hr), (x - 0.04 * hr, hy + 0.39 * hr)], [0.04 * hr, 0.07 * hr, 0.05 * hr]) * 0.45)
        cv.over(C(skin) * np.float32([0.60, 0.28, 0.26]), tube([(x - 0.27 * hr, hy + 0.58 * hr), (x, hy + 0.68 * hr), (x + 0.27 * hr, hy + 0.58 * hr)], [0.05 * hr, 0.10 * hr, 0.05 * hr]) * 0.9)
    body(0.500, 0.905, 0.798, 0.046, 0.066, 0.050, 0.033, 0.042, '#f0c8a0', '#a8581e', '#2c5a9c')
    body(0.262, 0.905, 0.450, 0.052, 0.112, 0.092, 0.060, 0.082, '#b87848', '#1c120c', '#2c5a9c', leg=0.385)
    body(0.742, 0.905, 0.600, 0.050, 0.080, 0.062, 0.041, 0.056, '#d89e70', '#3a2214', '#2c5a9c')
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 23
@reg
def fb12_storm_shelter_core():
    """a great blue coil turns the storm from the Sun aside, a small lit core sits safe in its middle"""
    cv = Canvas(7382)
    cv.fill(rgrad(-0.05, 0.5, 1.15, '#7a2408', '#050409', 0.55))
    K.stars(cv, 45, region=lambda x, y: x > 0.4)
    cx, cy, a_ = 0.575, 0.500, 0.262
    cv.glow(ell(-0.10, 0.5, 0.16, 0.34), '#ffb040', 0.09, 1.1)
    cv.over('#ffe9a0', ell(-0.175, 0.5, 0.250, 0.44, soft=3))

    def stream(p0):
        """a streamline of a flow past a round body: psi = y (1 - a^2 / r^2)"""
        pts = []
        for x in np.linspace(-0.12, 1.12, 90):
            dx = x - cx
            lo, hi = 0.0, 1.5
            for _ in range(30):
                y = 0.5 * (lo + hi)
                v = y * (1 - a_ * a_ / (dx * dx + y * y + 1e-9))
                lo, hi = (y, hi) if v < abs(p0) else (lo, y)
            pts.append((float(x), cy + math.copysign(y, p0)))
        return pts
    for k, p0 in enumerate((0.012, 0.075, 0.150, 0.240, 0.345, 0.460)):
        for s_ in (-1, 1):
            pts = stream(s_ * p0)
            w = 0.017 - 0.0012 * k
            m = line(pts, w)
            c = ('#ff8a1c', '#ff6a10', '#ffa02a', '#ff7410', '#ff9420', '#ff6a10')[k]
            cv.glow(m, c, 0.020, 0.9)
            cv.over(c, m)
            cv.over('#ffe08a', line(pts, w * 0.42) * np.clip(1.25 - XN, 0, 1))
            for i in range(8 + 4 * ((k + (s_ > 0)) % 3), 90, 16):            # protons, each with its tail
                if 0.03 < pts[i][0] < 0.99:
                    q = pts[i - 5:i + 1]
                    cv.glow(ell(*pts[i], 0.010), '#ffd060', 0.014, 0.9)
                    cv.over('#fff8dc', tube(q, list(np.linspace(0.003, 0.026, len(q)))))
    # --- the coil: far side, core, near side
    cv.mul(blur(ell(cx, cy, 0.235), 0.02), 0.85)
    cv.glow(ring(cx, cy, 0.200, 0.200, 0.05), '#2a8cff', 0.055, 1.0)
    R_, r_ = 0.174, 0.066
    dx, dy = XN - cx, YN - cy
    rho, th = np.hypot(dx, dy), np.arctan2(dy, dx)
    q = np.clip((rho - R_) / r_, -1, 1)
    nz = np.sqrt(1 - q * q)
    lam = np.clip((q * np.cos(th) * -0.50 + q * np.sin(th) * -0.62 + nz * 0.60), 0, 1)
    fr = (26 * th / (2 * math.pi) + 0.30 * q) % 1.0                          # windings, a little askew
    gr = np.clip(np.sin(np.pi * fr) * 1.7, 0, 1) ** 0.7
    col = (C('#0a2c80') * (1 - gr[..., None]) + C('#4f9cff') * gr[..., None]) * (0.24 + 1.10 * lam)[..., None] + (0.65 * lam ** 16 * gr)[..., None]
    S(cv, ring(cx, cy, R_, R_, 2 * r_), np.clip(col, 0, 1).astype(np.float32), b=0.0, g=0, sh=0.5, ol=0.8, grad=0)
    core = ell(cx, cy, 0.082)
    cv.glow(core, '#ffd87a', 0.045, 0.9)
    S(cv, core, '#f4f6f8', b=0.035, g=0.8, sh=0.2)
    for y in (-0.032, 0.0, 0.032):
        for x in ((-0.026, 0.026) if y else (-0.044, 0.0, 0.044)):
            m = rrect(cx + x - 0.013, cy + y - 0.010, cx + x + 0.013, cy + y + 0.010, 0.004)
            cv.over('#ffb62a', m)
            cv.glow(m, '#ffc040', 0.010, 0.5)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 24
def dart(cv, x, y, L, ang, col='#c9d2dc', light='#57b8ff', sh=0.35, g=0.6):
    """a dart-shaped drone seen from above, its nose along ang"""
    f = F(x, y, ang, L)
    k = L / 0.45
    S(cv, poly(P(f, [(0.50, 0.0), (0.14, -0.060), (-0.20, -0.295), (-0.40, -0.330), (-0.345, -0.10), (-0.345, 0.10), (-0.40, 0.330), (-0.20, 0.295), (0.14, 0.060)])), col, b=0.018 * k, g=g, sh=sh)
    for s_ in (-1, 1):                                                       # hinge lines and wing-tip fins
        cv.mul(line(P(f, [(-0.215, s_ * 0.075), (-0.290, s_ * 0.290)]), 0.007 * k + 0.002), 0.45)
        S(cv, poly(P(f, [(-0.16, s_ * 0.292), (-0.46, s_ * 0.350), (-0.46, s_ * 0.318), (-0.24, s_ * 0.272)])), darken(col, 0.35), b=0.006 * k, g=g, sh=0.1)
    S(cv, smooth(P(f, [(0.500, 0.0), (0.26, -0.044), (-0.08, -0.078), (-0.40, -0.068), (-0.44, 0.0), (-0.40, 0.068), (-0.08, 0.078), (0.26, 0.044)])), lighten(col, 0.22), b=0.026 * k, g=g, sh=0.2)
    e = ell(*f(0.215, 0.0), 0.036 * L)
    cv.glow(e, light, 0.03 * L, 0.9)
    cv.over(lighten(light, 0.35), e)
    return f


@reg
def fb12_drone_wing_hangars():
    """dart-shaped drones asleep in a dark rack; one has dropped out, its engine is lit"""
    cv = Canvas(7383)
    cv.fill(vgrad('#1a222c', '#05070a', 0.0, 1.0))
    xs, ys = (0.130, 0.377, 0.624, 0.871), (0.185, 0.505, 0.825)
    gone = (1, 1)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            m = rrect(x - 0.112, y - 0.148, x + 0.112, y + 0.148, 0.018)
            cv.over(rgrad(x, y - 0.10, 0.27, '#36475a', '#0a0e14'), m)
            S(cv, tube([(x, y - 0.150), (x, y - 0.098)], [0.040, 0.030]), '#5d6b7a', b=0.010, g=0.6, sh=0.3)      # the clamp
            if (i, j) == gone:
                cv.glow(ell(x, y, 0.07), '#2f8cff', 0.06, 0.8)
                continue
            dart(cv, x, y + 0.012, 0.250, -90, '#76869a', '#ff5a3c', sh=0.5, g=0.4)
    for x in (0.0065, 0.2535, 0.5005, 0.7475, 0.9945):                       # posts and shelves of the rack
        S(cv, rect(x - 0.012, -0.1, x + 0.012, 1.1), '#48566a', b=0.008, g=0.5, sh=0.4)
    for y in (0.025, 0.345, 0.665, 0.985):
        S(cv, rect(-0.1, y - 0.013, 1.1, y + 0.013), '#566579', b=0.008, g=0.5, sh=0.4)
        for x in xs:
            cv.over('#ffb638', rect(x - 0.030, y - 0.004, x + 0.030, y + 0.004) * 0.9)
    # --- the one that falls out
    cv.mul(blur(poly([(0.33, 0.52), (0.95, 0.86), (0.90, 1.0), (0.30, 0.90)]), 0.06), 0.55)
    x, y, L, a = 0.600, 0.640, 0.620, -36
    f = F(x, y, a, L)
    tail = f(-0.42, 0.0)
    back = F(tail[0], tail[1], a + 180, 1.0)
    cv.glow(ell(*tail, 0.07), '#2f8cff', 0.10, 1.3)
    plume = poly(P(back, [(0.0, -0.040), (0.10, -0.062), (0.40, -0.010), (0.40, 0.010), (0.10, 0.062), (0.0, 0.040)]), soft=2)
    cv.glow(plume, '#1f7cff', 0.045, 1.4)
    cv.add('#3f9cff', blur(plume, 0.010))
    cv.add('#e4f6ff', blur(poly(P(back, [(0.0, -0.026), (0.07, -0.036), (0.24, 0.0), (0.07, 0.036), (0.0, 0.026)])), 0.006))
    dart(cv, x, y, L, a, '#dfe6ee', '#4fb4ff', sh=0.6, g=0.9)
    S(cv, tube(P(f, [(-0.445, -0.040), (-0.445, 0.040)]), [0.040, 0.040]), '#39434f', b=0.012, g=0.8, sh=0.2)
    cv.glow(ell(*f(-0.465, 0.0), 0.030), '#8fd4ff', 0.025, 1.4)
    cv.over('#f2fbff', rot(ell(*f(-0.462, 0.0), 0.012, 0.030), a, *f(-0.462, 0.0)))
    for q in (-0.17, 0.17):                                                  # its markings
        cv.over('#ffb638', poly(P(f, [(-0.09, q - 0.022), (-0.02, q * 0.80 - 0.022), (-0.02, q * 0.80 + 0.022), (-0.09, q + 0.022)])) * 0.95)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 25
@reg
def fb12_somatic_adaptation_clinic():
    """half of the spacer behind an x-ray screen: changed bones, a glowing inner ear; the other half is anybody"""
    cv = Canvas(7384)
    K.interior(cv, '#0c1622', '#2f4a62', 0.30, 0.35)
    for x in (0.10, 0.27):                                                   # lockers in the dark
        S(cv, rect(x - 0.080, 0.02, x + 0.080, 1.1), '#22364a', b=0.010, g=0.2, sh=0.2)
    hx, hy, hr = 0.445, 0.330, 0.178
    bx, yy, s, w = 0.445, 0.735, 0.300, 0.375
    KP.bust(cv, bx, yy, s, w, hx, hy, hr, '#e8762a', '#d99c72', '#3a2014', kind='hair', front=True, mood=1)
    m = KP.shoulders_m(bx, yy, s, w)
    S(cv, tube([(bx - 0.125, yy - 0.070), (bx, yy + 0.004), (bx + 0.125, yy - 0.070)], [0.050, 0.056, 0.050]), '#f4f4f0', b=0.018, g=0.5, sh=0.2)        # collar ring of the suit
    cv.over('#ffd23c', rect(bx - 0.31, yy + 0.085, bx - 0.13, yy + 0.115) * m)
    S(cv, ell(bx - 0.215, yy + 0.165, 0.034), '#2f6fc0', b=0.012, g=0.6, sh=0.2)
    # --- the screen
    x0, y0, x1, y1 = 0.462, 0.095, 0.905, 0.905
    S(cv, rrect(x0 - 0.026, y0 - 0.028, x1 + 0.028, y1 + 0.028, 0.030), '#cdd8e2', b=0.016, g=0.9, sh=0.6)
    scr = rrect(x0, y0, x1, y1, 0.014)

    def xray():
        cv.fill(vgrad('#04142a', '#020a18'))
        for q in np.arange(0.0, 1.0, 0.075):
            cv.add('#1c62a8', (rect(-0.1, q, 1.1, q + 0.004) + rect(q, -0.1, q + 0.004, 1.1)) * 0.30)
        hm, ears, hair_ = KP.back_head_m(hx, hy, hr)
        neck = tube([(hx, hy + hr * 0.55), (bx, yy)], [hr * 1.05, hr * 1.5])
        flesh = union(hm, ears, hair_, neck, m)
        cv.over('#14508c', blur(flesh, 0.006) * 0.75)                        # flesh: a blue shade with a bright edge
        cv.add('#4fb0ff', np.clip(flesh - blur(flesh, 0.020), 0, 1) * 1.1)
        bone, q = '#d8f0ff', lambda u, v: (hx + u * hr, hy + v * hr)
        B = lambda k, c=bone, b=0.014: S(cv, k, c, b=b, g=0.5, sh=0.25, ol=0.35)
        # spine, shoulder girdle, ribs
        for k in range(5):
            y = hy + hr * 1.12 + 0.043 * k
            B(rrect(hx - 0.040, y, hx + 0.040, y + 0.030, 0.010), b=0.010)
        for k in range(5):
            y = yy + 0.020 + 0.058 * k
            B(tube([(bx + 0.010, y - 0.010), (bx + 0.120, y - 0.022 + 0.004 * k), (bx + 0.215 + 0.008 * k, y + 0.030), (bx + 0.225 + 0.008 * k, y + 0.075)], [0.026, 0.028, 0.026, 0.018]), '#b4dcf8', b=0.009)
        B(rect(bx - 0.030, yy - 0.005, bx + 0.030, 1.1))
        B(tube([(bx + 0.020, yy - 0.040), (bx + 0.150, yy - 0.062), (bx + 0.300, yy - 0.022)], [0.034, 0.028, 0.034]))
        B(ell(bx + 0.318, yy + 0.022, 0.046))
        B(tube([(bx + 0.325, yy + 0.030), (bx + 0.345, yy + 0.300)], [0.052, 0.046]))
        for k in range(6):                                                   # rebuilt bone: bands of brighter lattice
            y = yy + 0.075 + 0.036 * k
            cv.over('#3ff0ff', tube([(bx + 0.310 + 0.0026 * k, y), (bx + 0.352 + 0.0026 * k, y + 0.014)], [0.010, 0.010]) * 0.9)
        # the skull
        B(smooth(P(lambda u, v: q(u, v), [(0, -1.0), (0.50, -0.92), (0.80, -0.55), (0.84, -0.12), (0.74, 0.20), (0.66, 0.42), (0.36, 0.56), (0, 0.58), (-0.36, 0.56), (-0.74, 0.20), (-0.84, -0.12), (-0.80, -0.55), (-0.50, -0.92)])), b=0.040)
        B(smooth(P(lambda u, v: q(u, v), [(0.78, 0.18), (0.70, 0.62), (0.40, 0.98), (0, 1.06), (-0.40, 0.98), (-0.70, 0.62), (-0.60, 0.50), (-0.30, 0.76), (0, 0.80), (0.30, 0.76), (0.62, 0.46)])), b=0.018)
        cv.over('#031222', smooth(P(lambda u, v: q(u, v), [(0.12, -0.10), (0.34, -0.22), (0.58, -0.14), (0.62, 0.08), (0.42, 0.22), (0.18, 0.14)])))
        cv.over('#031222', smooth(P(lambda u, v: q(u, v), [(0.0, 0.12), (0.12, 0.36), (0.0, 0.42), (-0.12, 0.36)])))
        for k in range(4):                                                   # teeth
            for v in (0.60, 0.73):
                B(rrect(*q(0.02 + 0.115 * k, v - 0.055), *q(0.115 + 0.115 * k, v + 0.055), 0.006), '#f2fbff', b=0.004)
        cv.over('#5fa8d8', tube([q(0.50, -0.86), q(0.42, -0.60), q(0.62, -0.42)], [0.006, 0.008, 0.005]) * 0.7)
        # the inner ear: a snail and three hoops of gold light
        ex, ey = q(0.60, 0.235)
        sp = [(ex + (0.010 + 0.0062 * a) * math.cos(a), ey + 0.012 + (0.010 + 0.0062 * a) * math.sin(a)) for a in np.arange(0, 7.6, 0.35)]
        lo = union(line(sp, 0.0135), rot(ring(ex + 0.016, ey - 0.062, 0.017, 0.036, 0.0115), -12, ex + 0.016, ey - 0.062), rot(ring(ex + 0.048, ey - 0.040, 0.034, 0.017, 0.0115), 38, ex + 0.048, ey - 0.040))
        cv.glow(ell(ex + 0.010, ey - 0.010, 0.060), '#ff9a10', 0.040, 1.0)
        cv.mul(blur(lo, 0.008), 0.6)
        cv.glow(lo, '#ffb020', 0.018, 1.0)
        cv.over('#fff0a0', lo)
    clip_draw(cv, scr, xray)
    cv.add('#bfe4ff', poly([(x0 + 0.30, y0), (x0 + 0.36, y0), (x0 + 0.12, y1), (x0 + 0.06, y1)]) * scr * 0.07)
    cv.glow(scr, '#1f7cd0', 0.035, 0.30)
    for y in (0.30, 0.70):                                                   # handles
        S(cv, rrect(x1 + 0.010, y - 0.050, x1 + 0.036, y + 0.050, 0.010), '#39495a', b=0.010, g=0.7, sh=0.3)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 26
@reg
def fb12_interceptor_screen():
    """three interceptors on bright tails climb from behind the Moon towards a dark tumbling rock"""
    cv = Canvas(7385)
    K.space(cv, '#0a1026', neb='#27406e', nstars=70)
    mx, my, r = 0.255, 0.985, 0.520
    cv.glow(ell(0.76, 0.24, 0.16), '#4a6ea8', 0.10, 0.55)
    # --- the target
    ax, ay, ar = 0.755, 0.245, 0.150
    pts = [(1.02, 0.02), (0.90, 0.46), (0.50, 0.86), (0.10, 0.98), (-0.42, 0.84), (-0.80, 0.52), (-1.08, 0.10), (-0.90, -0.36), (-0.52, -0.62), (-0.18, -0.96), (0.34, -0.88), (0.66, -0.58), (0.96, -0.40)]
    m = smooth([(ax + u * ar * 1.12, ay + v * ar) for u, v in pts], 4)
    dx, dy, dz, lam = ball(ax, ay, ar * 1.2, 0.10, 1.0)
    n = noise(cv.rng, 13, 3)
    S(cv, m, np.clip(C('#8a7a6c') * lam * (0.62 + 0.76 * n[..., None]), 0, 1).astype(np.float32), b=0.035, g=0.15, sh=0, ol=0.8, grad=0)
    for u, v, q in ((-0.42, -0.10, 0.26), (0.18, -0.46, 0.18), (0.26, 0.26, 0.24), (-0.22, 0.52, 0.15), (0.66, -0.10, 0.14)):
        x, y = ax + u * ar, ay + v * ar
        c = ell(x, y, q * ar * 1.1, q * ar * 0.95, soft=1.0)
        cv.mul(c, 0.52)
        cv.add('#ffffff', np.clip(shift(c, 0.006, 0.008) - c, 0, 1) * 0.26)
    cv.add('#cfe0ff', np.clip(m - shift(m, 0.012, 0.014), 0, 1) * 0.50)
    for a0, a1 in ((200, 262), (20, 82)):                                    # it tumbles
        q = ar * 1.42
        cv.over('#cfd8ea', arc(ax, ay, q * 1.08, q, a0, a1, 0.011) * 0.80)
        a = math.radians(a1)
        ex, ey = ax + q * 1.08 * math.cos(a), ay + q * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        cv.over('#cfd8ea', poly([(ex + tx * 0.036, ey + ty * 0.036), (ex - ty * 0.021, ey + tx * 0.021), (ex + ty * 0.021, ey - tx * 0.021)]) * 0.85)
    # --- tails and interceptors (their beginning is hidden by the Moon)
    ships = (((0.050, 0.62), (0.115, 0.400), (0.330, 0.215), 0.96), ((0.330, 0.62), (0.420, 0.480), (0.560, 0.400), 1.10), ((0.560, 0.86), (0.680, 0.690), (0.765, 0.560), 1.00))
    for p0, p1, p2, k in ships:
        q = [((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * p1[1] + u * u * p2[1]) for u in np.linspace(0, 1, 26)]
        w = np.linspace(0.085, 0.026, 26)
        T = tube(q, list(w))
        cv.glow(T, '#7fb4ff', 0.040, 0.75)
        cv.over('#dce9ff', blur(T, 0.006) * np.clip(0.35 + 0.65 * (1 - np.hypot(XN - p2[0], YN - p2[1]) / 0.50), 0, 1).astype(np.float32))
        cv.over('#ffffff', tube(q, list(w * 0.42)))
    for p0, p1, p2, k in ships:
        ang = math.degrees(math.atan2(-(p2[1] - p1[1]), p2[0] - p1[0]))
        f = F(p2[0], p2[1], ang, 0.150 * k)
        for s_ in (-1, 1):
            S(cv, poly(P(f, [(0.02, s_ * 0.10), (-0.18, s_ * 0.36), (-0.34, s_ * 0.36), (-0.22, s_ * 0.10)])), '#e0402c', b=0.006, g=0.5, sh=0.2)
        S(cv, smooth(P(f, [(0.78, 0.0), (0.50, -0.115), (0.10, -0.160), (-0.26, -0.140), (-0.26, 0.140), (0.10, 0.160), (0.50, 0.115)])), '#f4f7fa', b=0.014, g=0.9, sh=0.3)
        S(cv, poly(P(f, [(0.80, 0.0), (0.54, -0.105), (0.50, 0.0), (0.54, 0.105)])), '#e0402c', b=0.006, g=0.7, sh=0, ol=0.4)
        S(cv, poly(P(f, [(-0.24, -0.12), (-0.38, -0.17), (-0.38, 0.17), (-0.24, 0.12)])), '#48525e', b=0.006, g=0.7, sh=0.1)
        cv.glow(ell(*f(-0.42, 0.0), 0.016), '#ffffff', 0.020, 1.3)
    K.planet(cv, mx, my, r, 'moon', light=(-0.35, -0.75))
    cv.add('#ffffff', np.clip(1 - np.abs(np.hypot(XN - mx, YN - my) - r + 0.006) / 0.010, 0, 1).astype(np.float32) * 0.45)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 27
@reg
def fb12_beam_director_array():
    """a field of round mirrors, each throws its ray, all of them meet in one white point"""
    cv = Canvas(7386)
    cv.fill(rgrad(0.10, 1.05, 1.15, '#7a4708', '#050407', 0.55))
    K.stars(cv, 90, region=lambda x, y: y < 0.62)
    tx, ty = 0.615, 0.175
    rows = ((0.505, 0.054, (0.120, 0.265, 0.410, 0.555, 0.700, 0.845)), (0.645, 0.078, (0.105, 0.300, 0.495, 0.690, 0.885)), (0.835, 0.112, (0.170, 0.445, 0.720)))
    # rays first: from every mirror a cone that ends in the point
    for y, r, xs in rows:
        for x in xs:
            q = math.hypot(tx - x, ty - y)
            nx, ny = -(ty - y) / q, (tx - x) / q
            w = r * 0.62
            m = poly([(x - nx * w, y - ny * w), (tx, ty), (x + nx * w, y + ny * w)], soft=1.0)
            cv.glow(m, '#ff9a1c', 0.014, 0.35)
            cv.add('#ffb93c', m * (0.42 + 0.25 * np.clip(1 - np.hypot(XN - tx, YN - ty) / 0.5, 0, 1)).astype(np.float32))
            cv.add('#fff0c0', poly([(x - nx * w * 0.30, y - ny * w * 0.30), (tx, ty), (x + nx * w * 0.30, y + ny * w * 0.30)], soft=1.0) * 0.50)
    for y, r, xs in rows:
        for x in xs:
            lean = math.degrees(math.atan2(tx - x, y - ty)) * -0.45
            S(cv, tube([(x, y + r * 0.30), (x + 0.006, y + r * 0.95)], [r * 0.20, r * 0.26]), '#5a636e', b=r * 0.08, g=0.6, sh=0.3)
            S(cv, tube([(x - r * 0.42, y + r * 1.02), (x + r * 0.46, y + r * 1.02)], [r * 0.20, r * 0.20]), '#5a636e', b=r * 0.08, g=0.6, sh=0.3)
            e = lambda k, dy=0.0: rot(ell(x, y + dy, r * k, r * 0.58 * k), lean, x, y)
            S(cv, e(1.0, r * 0.07), '#8a94a0', b=r * 0.12, g=0.9, sh=0.45)
            S(cv, e(0.98), '#e8b040', b=r * 0.10, g=1.0, sh=0)
            ux = ((XN - x) * 0.7 + (YN - y) * 1.2) / r
            c = np.stack([np.interp(ux, [-1.0, -0.35, -0.05, 0.25, 1.0], [C(k)[i] for k in ('#fffbe8', '#ffe48a', '#ffc23a', '#c8780e', '#6a3a08')]) for i in range(3)], -1).astype(np.float32)
            D(cv, e(0.84), c, b=r * 0.06, g=0.6, depth=-0.6)
            cv.add('#ffffff', rot(ell(x - r * 0.30, y - r * 0.16, r * 0.26, r * 0.12, soft=1.5), lean + 12, x - r * 0.30, y - r * 0.16) * 0.8)
    cv.glow(ell(tx, ty, 0.035), '#ffd060', 0.085, 1.5)
    K.rays(cv, tx, ty, '#fff4d0', 8, 0.9, 0.30)
    for q, w, a0 in ((0.150, 0.022, 0), (0.085, 0.016, 45)):
        for a in (0, 90):
            u = math.radians(a + a0)
            cv.add('#ffffff', tube([(tx - q * math.cos(u), ty - q * math.sin(u)), (tx, ty), (tx + q * math.cos(u), ty + q * math.sin(u))], [0.002, w, 0.002]))
    cv.over('#ffffff', ell(tx, ty, 0.032))
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 28
@reg
def fb12_antimatter_depot():
    """twelve glass bottles in ranks, a violet spark floats in each, a red lamp keeps watch"""
    cv = Canvas(7387)
    cv.fill(rgrad(0.50, 0.42, 0.85, '#241640', '#050308', 0.85))
    for x in np.arange(0.06, 1.0, 0.176):                                    # ribs of the vault
        S(cv, rect(x - 0.010, -0.1, x + 0.010, 0.50), '#2c2440', b=0.006, g=0.3, sh=0.3)
    cv.over(vgrad('#1c1430', '#07050d', 0.44, 1.0), rect(-0.2, 0.445, 1.2, 1.2))
    def bottle(x, y, h):
        w = h * 0.250
        cv.mul(blur(ell(x, y + 0.004, w * 1.25, w * 0.34), 0.012), 0.6)
        cv.add('#8a4cff', blur(ell(x, y + 0.012, w * 1.3, w * 0.36), 0.014) * 0.45)
        steel = hgrad('#e6e4f2', '#575270', x - w, x + w)
        S(cv, union(ell(x, y - h * 0.030, w, w * 0.24), rect(x - w, y - h * 0.135, x + w, y - h * 0.030)), steel, b=h * 0.030, g=0.8, sh=0.4)
        g = union(ell(x, y - h * 0.150, w * 0.90, w * 0.22), rect(x - w * 0.90, y - h * 0.80, x + w * 0.90, y - h * 0.150), ell(x, y - h * 0.80, w * 0.90, w * 0.22))
        cv.over('#2a1a4e', g * 0.90)
        sx, sy = x, y - h * 0.475
        cv.add('#a050ff', g * np.exp(-((XN - sx) ** 2 + (YN - sy) ** 2) / (0.30 * h) ** 2).astype(np.float32) * 0.90)
        for v in (0.275, 0.675):                                             # the rings that hold the spark
            S(cv, ring(x, y - h * v, w * 0.66, w * 0.17, h * 0.026), '#e8b850', b=h * 0.010, g=0.9, sh=0.1, ol=0.5)
        q = h * 0.150
        for a, k in ((0, 1.0), (90, 1.0), (45, 0.55), (135, 0.55)):
            u = math.radians(a)
            cv.add('#ecd6ff', tube([(sx - q * k * math.cos(u), sy - q * k * math.sin(u)), (sx, sy), (sx + q * k * math.cos(u), sy + q * k * math.sin(u))], [0.002, h * 0.055, 0.002]))
        cv.over('#ffffff', ell(sx, sy, h * 0.036))
        rim = np.clip(g - np.clip(blur(g, 0.006) * 2 - 1, 0, 1), 0, 1)
        cv.add('#c8b0ff', rim * 0.75)
        cv.add('#ffffff', rect(x - w * 0.72, y - h * 0.77, x - w * 0.52, y - h * 0.20, soft=1.5) * 0.45)
        S(cv, union(ell(x, y - h * 0.80, w, w * 0.25), rect(x - w, y - h * 0.90, x + w, y - h * 0.80), ell(x, y - h * 0.90, w, w * 0.25)), steel, b=h * 0.030, g=0.8, sh=0.25)
        S(cv, rrect(x - w * 0.36, y - h * 1.01, x + w * 0.36, y - h * 0.90, h * 0.02), '#6c6684', b=h * 0.025, g=0.8, sh=0.15)
    for y, h, sp, off in ((0.515, 0.245, 0.165, 0.0), (0.690, 0.300, 0.190, 0.0), (0.925, 0.375, 0.218, 0.0)):
        for i in range(4):
            bottle(0.5 + (i - 1.5) * sp, y, h)
        cv.mul(rect(-0.2, -0.2, 1.2, 1.2), 0.17 if y < 0.9 else 0.0)
    # --- the lamp
    lx, ly = 0.5, 0.150
    cv.glow(ell(lx, ly, 0.07), '#ff2a18', 0.13, 1.1)
    for s_ in (-1, 1):
        cv.add('#ff3a20', blur(poly([(lx, ly - 0.010), (lx + s_ * 0.50, ly - 0.085), (lx + s_ * 0.50, ly + 0.100), (lx, ly + 0.020)]), 0.012) * np.clip(1 - np.abs(XN - lx) / 0.46, 0, 1).astype(np.float32) * 0.55)
    S(cv, rrect(lx - 0.078, 0.050, lx + 0.078, 0.092, 0.010), '#6a6478', b=0.010, g=0.6, sh=0.3)
    S(cv, union(ell(lx, ly, 0.056, 0.058), rect(lx - 0.056, 0.088, lx + 0.056, ly)), rgrad(lx - 0.012, ly - 0.005, 0.075, '#ffd0b0', '#e01408'), b=0.022, g=1.0, sh=0.3)
    cv.over('#fff2e0', rot(ell(lx - 0.018, ly - 0.010, 0.012, 0.024), 12, lx - 0.018, ly - 0.010) * 0.9)
    cv.glow(ell(lx, ly, 0.030), '#ff5030', 0.050, 0.8)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 29
def torus_cast(cam, look, fov, R, r, roll=0.0, steps=110):
    """look at a ring round the y axis: mask, hit points, normals, and the projection of single points"""
    c, l = np.array(cam, float), np.array(look, float)
    w = l - c
    w /= np.linalg.norm(w)
    u = np.cross(w, (0.0, 1.0, 0.0))
    u /= np.linalg.norm(u)
    v = np.cross(u, w)
    a = math.radians(roll)
    u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    k = 2 * math.tan(math.radians(fov / 2))
    d = w[None, None] + u[None, None] * ((XN - 0.5) * k)[..., None] + v[None, None] * ((0.5 - YN) * k)[..., None]
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    t, near = np.zeros(XN.shape), np.full(XN.shape, 9.0)
    for _ in range(steps):
        p = c + d * t[..., None]
        q = np.hypot(np.hypot(p[..., 0], p[..., 2]) - R, p[..., 1]) - r
        near = np.minimum(near, np.abs(q) / np.maximum(t, 0.05))
        t = np.minimum(t + q, 12.0)
    m = np.clip(1.3 - near / (k / U), 0, 1).astype(np.float32)
    p = c + d * t[..., None]
    rh = np.maximum(np.hypot(p[..., 0], p[..., 2]), 1e-6)
    n = np.stack([p[..., 0] / rh * (rh - R), p[..., 1], p[..., 2] / rh * (rh - R)], -1) / r

    def proj(q):
        q = np.array(q, float) - c
        z = q @ w
        return 0.5 + (q @ u) / z / k, 0.5 - (q @ v) / z / k, z, 1.0 / (z * k)
    return m, p, n, proj, (u, v, w)


def shuttle(cv, x, y, L, ang, col='#f4f7fa', stripe='#e0402c', flame=1.0):
    """a small ship from the side, nose along ang, with a flame behind it"""
    f = F(x, y, ang, L, -1 if 90 < (ang % 360) < 270 else 1)
    up = F(x, y, ang if f(1, 0)[0] >= x else ang, L)
    f = F(x, y, ang, L) if math.cos(math.radians(ang)) >= 0 else F(x, y, ang + 180, L, -1)
    if flame:
        fl = lambda k, l: smooth(P(f, [(-0.46, -0.085 * k), (-0.46 - 0.30 * l * flame, -0.105 * k), (-0.46 - 0.95 * l * flame, 0.0), (-0.46 - 0.30 * l * flame, 0.105 * k), (-0.46, 0.085 * k)]))
        cv.glow(fl(1.0, 1.0), '#ff8a20', 0.35 * L, 1.0)
        cv.over('#ff9a2a', blur(fl(1.0, 1.0), 0.03 * L))
        cv.over('#fff4c8', blur(fl(0.55, 0.60), 0.02 * L))
    S(cv, poly(P(f, [(-0.28, 0.02), (-0.52, 0.27), (-0.36, 0.27), (0.12, 0.08)])), stripe, b=0.04 * L, g=0.5, sh=0.2)
    S(cv, poly(P(f, [(-0.26, -0.10), (-0.50, -0.34), (-0.36, -0.34), (0.00, -0.13)])), stripe, b=0.04 * L, g=0.5, sh=0.2)
    S(cv, smooth(P(f, [(0.56, 0.045), (0.36, -0.080), (0.05, -0.155), (-0.36, -0.140), (-0.46, -0.085), (-0.46, 0.085), (-0.36, 0.130), (0.10, 0.130), (0.44, 0.100)])), col, b=0.09 * L, g=0.7, sh=0.3)
    cv.over('#173048', smooth(P(f, [(0.36, -0.045), (0.20, -0.095), (0.12, -0.035), (0.26, 0.000)])))
    for u in (-0.24, -0.12, 0.0):
        cv.over('#ffc84a', ell(*f(u, -0.020), 0.034 * L))
    return f


@reg
def fb12_arcology_torus():
    """a ring two kilometres across from close by: gardens and city lights under its glass, a ship passes the hub"""
    cv = Canvas(7388)
    K.space(cv, '#060912', neb='#2a2440', nstars=80)
    R, r = 1.0, 0.235
    m, p, n, proj, (u, v, w) = torus_cast((0.02, 0.93, -1.00), (0.0, -0.075, 0.015), 74, R, r, roll=-17)
    rng = KP._rng(cv, 5)
    th = np.arctan2(p[..., 2], p[..., 0]) / (2 * math.pi) + 0.5
    rho = np.hypot(p[..., 0], p[..., 2]) - R
    ph = np.degrees(np.arctan2(p[..., 1], -rho))                             # 0 = towards the hub, 90 = the upper side
    L_ = -0.52 * u + 0.62 * v - 0.58 * w
    lam = np.clip(n @ L_, 0, 1)
    NR = 40
    fs = (th * NR) % 1.0
    is_ = np.floor(th * NR).astype(int) % NR
    half = 66.0
    glass = np.clip((half - np.abs(ph)) / 2.0 + 0.5, 0, 1)
    band = np.clip(np.floor((ph + half) / (2 * half / 3)), 0, 2).astype(int)
    kind = rng.random((NR, 3))[is_, band]
    soft = noise(rng, 24, 2)
    c = np.where((kind < 0.50)[..., None], C('#3fa344') * (0.62 + 0.8 * soft[..., None]), np.where((kind < 0.62)[..., None], C('#2a86c8'), C('#6a4420')))
    # lamps: one in every little cell, or none
    cu, cw = th * NR * 6, (ph + 90) / 9.0
    iu, iw = np.floor(cu).astype(int) % (NR * 6), np.clip(np.floor(cw), 0, 39).astype(int)
    on = rng.random((NR * 6, 40))[iu, iw]
    dot_ = np.exp(-(((cu % 1.0) - 0.5) / 0.34) ** 2 - (((cw % 1.0) - 0.5) / 0.34) ** 2)
    lamp = dot_ * np.where(kind < 0.50, on > 0.86, np.where(kind < 0.62, on > 0.93, on > 0.30)) * glass
    c = c * (0.70 + 0.30 * np.cos(np.radians(ph)))[..., None] + C('#ffcf6a') * (lamp * 1.25)[..., None]
    rib = np.clip((0.085 - np.minimum(fs, 1 - fs)) * 30, 0, 1)
    mul_ = np.clip((3.2 - np.minimum(np.abs(np.abs(ph) - half / 3), np.abs(np.abs(ph) - half))) / 1.2, 0, 1)
    fr = np.maximum(rib, mul_)[..., None]
    c = c * (1 - 0.85 * fr) + C('#fff0cc') * (0.45 + 0.6 * lam)[..., None] * 0.85 * fr
    # hull plates with rows of small windows
    seam = np.clip((0.04 - np.minimum(fs, 1 - fs)) * 40, 0, 1) + np.clip((1.0 - np.abs((ph + 7.5) % 22 - 11)) / 0.8, 0, 1)
    h = C('#b6c0ce') * (0.10 + 1.02 * lam ** 0.9)[..., None] * (1 - 0.35 * np.clip(seam, 0, 1))[..., None]
    win = dot_ * (np.abs(np.abs(ph) - 95) < 9) * (on > 0.45)
    h = h * (1 - win[..., None]) + C('#ffc860') * win[..., None] * 1.1
    col = h * (1 - glass[..., None]) + c * glass[..., None]
    cv.over(np.clip(col, 0, 1).astype(np.float32), m)
    warm = (glass * m * (0.35 + 0.65 * (kind > 0.62))).astype(np.float32)
    cv.add('#ff9a30', blur(warm, 0.020) * 0.22)
    # --- hub and spokes
    for k in range(6):
        a = math.radians(60 * k + 12)
        q = [(q_ * math.cos(a), 0.0, q_ * math.sin(a)) for q_ in (0.05, 0.45, R - r * 0.98)]
        pr = [proj(e) for e in q]
        pr = [e for e in pr if e[2] > 0.25]
        S(cv, tube([(e[0], e[1]) for e in pr], [0.044 * e[3] for e in pr]), '#c4cedb', b=0.008, g=0.6, sh=0.35)
    a0, a1 = proj((0, -0.20, 0)), proj((0, 0.27, 0))
    S(cv, tube([a0[:2], a1[:2]], [0.085 * a0[3], 0.085 * a1[3]]), '#8f9bab', b=0.014, g=0.6, sh=0.3)
    x, y, z, k = proj((0, 0.03, 0))
    S(cv, ell(x, y, 0.135 * k, 0.110 * k), '#e6ecf3', b=0.045, g=0.8, sh=0.4)
    for q in range(-3, 4):
        e = ell(x + q * 0.032 * k, y + 0.012 * k + abs(q) * -0.0035 * k, 0.0125 * k)
        cv.over('#ffb93c', e)
        cv.glow(e, '#ffb030', 0.010, 0.4)
    # --- the ship
    shuttle(cv, 0.660, 0.690, 0.185, 156)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 30
from icons_r3_oh import cyl_cast, ptex, axis_pt, sunline


@reg
def fb12_interior_geosculpture():
    """inside a drum: a snowy mountain, and a river that runs up the wall and overhead"""
    cv = Canvas(7389)
    g = cyl_cast(cam=(0.0, -0.60), f=0.46, vx=0.545, vy=0.385, L=9.0)
    phi, z = g['phi'], g['z']
    rng = KP._rng(cv, 12)
    n1, n2 = ptex(rng, g, 24, 30, 2.4, 1.0), ptex(rng, g, 110, 110, 11.0, 0.8)
    pw, zw = phi + 9 * (n1 - 0.5), np.log(np.maximum(z, 0.12)) + 0.14 * (n1 - 0.5)
    cu, cw = (pw + 180) / 18.0, zw / 0.30 + 20
    iu, iw = np.floor(cu).astype(int) % 20, np.floor(cw).astype(int) % 40
    pal = np.stack([C(c) for c in ('#6cb83e', '#94cc44', '#55a43a', '#d6cc50', '#82c04c', '#4a963a', '#e8c85a')])
    col = pal[rng.integers(0, 7, (20, 40))[iu, iw]] * (0.84 + 0.32 * n2)[..., None]
    e = np.minimum(np.minimum(cu % 1, 1 - cu % 1) * 18 * math.pi / 180, np.minimum(cw % 1, 1 - cw % 1) * 0.30 * z)   # hedges between the fields
    hedge = np.clip((0.018 - e) / 0.012, 0, 1)[..., None]
    col = col * (1 - 0.8 * hedge) + C('#2c6a30') * 0.8 * hedge
    wood = np.clip((n1 - 0.60) * 14, 0, 1)[..., None]
    col = col * (1 - wood) + C('#2f7a3a') * (0.62 + 0.75 * n2)[..., None] * wood
    # --- the river winds round the drum
    pr = 100 * (z - 1.32) + 9 * np.sin(2.6 * z)
    d = np.abs((phi - pr + 180) % 360 - 180) * math.pi / 180 / 1.95
    bank = np.clip((0.150 + 0.030 * (n2 - 0.5) - d) * 45, 0, 1)[..., None]
    wat = np.clip((0.122 + 0.030 * (n2 - 0.5) - d) * 45, 0, 1)[..., None]
    col = col * (1 - bank) + C('#f0e0a8') * bank
    rip = np.clip(np.sin(d * 95 + 5.0 * n1 + 9 * z) * 1.6 - 0.9, 0, 1)[..., None] * 0.55
    wc = C('#2f96ec') * (1 - d[..., None] * 2.0) + C('#0c4aa0') * d[..., None] * 2.0
    col = col * (1 - wat) + (wc * (1 - rip) + C('#dff6ff') * rip) * wat
    # --- air between
    h = (0.86 * (1 - np.exp(-np.maximum(g['dist'] - 0.6, 0) / 3.6)))[..., None]
    col = col * (1 - h) + C('#d6eefb') * h
    col = col * (1 - g['cap'][..., None]) + C('#f4fbff') * g['cap'][..., None]
    cv.fill(np.clip(col * (1.04 - 0.22 * np.hypot(XN - 0.5, YN - 0.42))[..., None], 0, 1).astype(np.float32))
    # --- trees and small houses that hang from the wall and point to the axis
    for a, zz, q in ((118, 1.95, 0.13), (106, 2.10, 0.12), (62, 1.90, 0.12), (150, 1.75, 0.13), (165, 1.85, 0.12), (30, 2.45, 0.11), (128, 2.6, 0.10), (178, 1.55, 0.12), (192, 1.45, 0.13), (50, 2.6, 0.10), (-22, 1.0, 0.11), (-12, 1.95, 0.11)):
        t = math.radians(a)
        p0, p1 = axis_pt(g, zz, math.cos(t), math.sin(t)), axis_pt(g, zz, math.cos(t) * (1 - q * 1.35), math.sin(t) * (1 - q * 1.35))
        S(cv, tube([p0, p1], [q * 0.95 * 0.46 / zz, 0.002]), '#2f7c3a', b=0.005, g=0.2, sh=0.2, ol=0.45)
    for a, zz in ((136, 1.80), (141, 1.95), (76, 2.05), (182, 1.72)):
        t = math.radians(a)
        s_ = 0.075
        q = lambda du, k: axis_pt(g, zz, math.cos(t) * (1 - k) - math.sin(t) * du, math.sin(t) * (1 - k) + math.cos(t) * du)
        S(cv, poly([q(-s_, 0), q(-s_, 0.09), q(s_, 0.09), q(s_, 0)]), '#fff6e2', b=0.003, g=0.2, sh=0.2, ol=0.5)
        S(cv, poly([q(-s_ * 1.2, 0.085), q(0, 0.17), q(s_ * 1.2, 0.085)]), '#d8452e', b=0.003, g=0.2, sh=0.1, ol=0.5)
    sunline(cv, g, w=0.026)
    cv.glow(ell(g['vx'], g['vy'], 0.030), '#fff2c0', 0.05, 0.9)
    # --- the mountain
    X_ = 0.265
    ridge = [(X_, 0.115), (X_ + 0.022, 0.200), (X_ - 0.010, 0.290), (X_ + 0.030, 0.390), (X_ + 0.004, 0.500), (X_ + 0.045, 0.620), (X_ + 0.030, 0.720)]
    left = [(X_, 0.115), (X_ - 0.045, 0.200), (X_ - 0.075, 0.225), (X_ - 0.118, 0.335), (X_ - 0.160, 0.375), (X_ - 0.215, 0.500), (X_ - 0.300, 0.590), (X_ - 0.42, 0.730)]
    right = [(X_, 0.115), (X_ + 0.040, 0.185), (X_ + 0.062, 0.245), (X_ + 0.105, 0.300), (X_ + 0.150, 0.415), (X_ + 0.185, 0.440), (X_ + 0.245, 0.560), (X_ + 0.330, 0.690), (X_ + 0.35, 0.730)]
    body = poly(left + right[::-1])
    rn = noise(cv.rng, 14, 3)
    cv.mul(blur(shift(body, 0.02, 0.01), 0.02) * (1 - body), 0.25)
    S(cv, body, np.clip(C('#c8b4a0') * (0.72 + 0.50 * rn)[..., None], 0, 1).astype(np.float32), b=0.012, g=0.05, sh=0.0, ol=0.5)
    shade = poly(ridge + right[::-1])
    cv.over(np.clip(C('#6b7391') * (0.75 + 0.45 * rn)[..., None], 0, 1).astype(np.float32), shade * 0.95)
    for a, b_, c_ in (((X_ - 0.078, 0.225), (X_ - 0.060, 0.40), (X_ - 0.105, 0.60)), ((X_ - 0.160, 0.375), (X_ - 0.150, 0.50), (X_ - 0.215, 0.66))):             # shaded gullies on the lit side
        cv.over('#8a8296', poly([a, (b_[0] + 0.030, b_[1]), (c_[0] + 0.055, c_[1]), c_, b_]) * 0.75)
    for a, b_, c_ in (((X_ + 0.105, 0.300), (X_ + 0.085, 0.44), (X_ + 0.140, 0.62)), ((X_ + 0.185, 0.440), (X_ + 0.190, 0.55), (X_ + 0.250, 0.68))):
        cv.over('#a8a2ac', poly([a, (b_[0] + 0.028, b_[1]), (c_[0] + 0.045, c_[1]), c_, b_]) * 0.75)
    snow = poly([(X_, 0.115)] + left[1:5] + [(X_ - 0.150, 0.420), (X_ - 0.118, 0.385), (X_ - 0.098, 0.455), (X_ - 0.070, 0.370), (X_ - 0.040, 0.480), (X_ - 0.012, 0.395), (X_ + 0.020, 0.520), (X_ + 0.045, 0.400), (X_ + 0.080, 0.470), (X_ + 0.105, 0.375), (X_ + 0.142, 0.425)] + right[1:5][::-1]) * body
    cv.over('#ffffff', snow)
    cv.over('#a9c2ea', snow * shade * 0.95)
    cv.over('#cfe0f8', snow * poly([(X_ - 0.075, 0.225), (X_ - 0.045, 0.31), (X_ - 0.050, 0.42), (X_ - 0.080, 0.42), (X_ - 0.085, 0.31)]) * 0.9)
    # foothills, woods
    S(cv, smooth([(-0.10, 0.655), (0.05, 0.610), (0.16, 0.640), (0.27, 0.605), (0.38, 0.645), (0.50, 0.620), (0.63, 0.700), (0.60, 0.745), (0.30, 0.775), (-0.10, 0.80)]), '#4c9a40', b=0.030, g=0.1, sh=0.2)
    for x, b_, s_ in ((0.055, 0.690, 0.135), (0.140, 0.705, 0.115), (0.235, 0.690, 0.125), (0.325, 0.715, 0.120), (0.420, 0.690, 0.110), (0.500, 0.720, 0.100)):
        K.tree(cv, x, b_, s_, 'pine', leaf='#2f7a3c')
    # a chalet on the near bank, big firs in front
    x, y = 0.185, 0.905
    S(cv, rect(x - 0.075, y - 0.090, x + 0.075, y), '#c88a4a', b=0.010, g=0.2, sh=0.4)
    S(cv, poly([(x - 0.110, y - 0.082), (x, y - 0.185), (x + 0.110, y - 0.082)]), '#d8452e', b=0.012, g=0.3, sh=0.3)
    for q in (-0.035, 0.035):
        cv.over('#fff0a8', rect(x + q - 0.017, y - 0.066, x + q + 0.017, y - 0.028))
    K.tree(cv, 0.060, 0.955, 0.270, 'pine', leaf='#2a7038')
    K.tree(cv, 0.320, 0.965, 0.190, 'pine', leaf='#2f7a3c')
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 31
def icosphere(n=1, ax=0.0, ay=0.0, az=0.0):
    """a ball of triangles: corners (x right, y down, z to the viewer) and faces"""
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    v = [np.array(q, float) / math.sqrt(1 + t * t) for q in v]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, g = {}, []

        def md(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                q = v[a] + v[b]
                v.append(q / np.linalg.norm(q))
                mid[k] = len(v) - 1
            return mid[k]
        for a, b, c in f:
            x, y, z = md(a, b), md(b, c), md(c, a)
            g += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = g
    V = np.array(v)
    for a, i, j in ((ax, 1, 2), (ay, 0, 2), (az, 0, 1)):
        a = math.radians(a)
        q = V.copy()
        V[:, i], V[:, j] = q[:, i] * math.cos(a) - q[:, j] * math.sin(a), q[:, i] * math.sin(a) + q[:, j] * math.cos(a)
    return V, f


def cloud(cv, x, y, s, a=1.0):
    """a small round-bellied cloud"""
    m = union(ell(x - 0.55 * s, y, 0.42 * s, 0.30 * s), ell(x - 0.10 * s, y - 0.18 * s, 0.46 * s, 0.42 * s), ell(x + 0.42 * s, y - 0.04 * s, 0.44 * s, 0.32 * s), rrect(x - 0.9 * s, y - 0.02 * s, x + 0.82 * s, y + 0.28 * s, 0.14 * s))
    cv.shape(m * a, vgrad('#ffffff', '#c2d8ee', y - 0.5 * s, y + 0.35 * s), bevel=0.22 * s, gloss=0.1, shadow=0.25, outline=0.25)


@reg
def fb12_paraterraformed_shell():
    """a clear shell of facets, held out by the air in it; inside, a turning drum of fields among clouds"""
    cv = Canvas(7390)
    K.space(cv, '#080d1c', neb='#1c3a66', nstars=70)
    cx, cy, r, tl = 0.500, 0.500, 0.388, 13.0
    f = F(cx, cy, tl)
    disc = ell(cx, cy, r)
    cv.glow(disc, '#3fa8ff', 0.045, 0.9)
    S(cv, tube(P(f, [(-0.62, 0.0), (0.62, 0.0)]), [0.105, 0.105]), '#8b97a8', b=0.030, g=0.7, sh=0.3)
    for u in (-0.440, 0.440):
        S(cv, tube(P(f, [(u, -0.085), (u, 0.085)]), [0.058, 0.058]), '#c9d2dd', b=0.018, g=0.8, sh=0.3)
    cv.over(rgrad(cx - 0.10, cy - 0.14, 0.56, '#e2f7ff', '#3a98ea', 0.9), disc)
    V, T = icosphere(1, ax=14, ay=9, az=11)
    pt = lambda i: (cx + r * V[i][0], cy + r * V[i][1])
    edges = {}
    for t in T:
        zz = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
        zz = zz / np.linalg.norm(zz)
        if zz @ V[t[0]] < 0:
            zz = -zz
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = (min(t[a], t[b]), max(t[a], t[b]))
            edges[k] = max(edges.get(k, -1), zz[2])
    back = union(*[line([pt(a), pt(b)], 0.008) for (a, b), q in edges.items() if q <= 0.02])
    cv.over('#ffffff', back * disc * 0.20)
    cloud(cv, 0.330, 0.255, 0.095, 0.95)
    # --- the drum with its fields
    R_, H_ = 0.212, 0.268
    a = math.radians(tl)
    lu, lv = (XN - cx) * math.cos(a) - (YN - cy) * math.sin(a), (XN - cx) * math.sin(a) + (YN - cy) * math.cos(a)
    e = np.clip(lu / H_, -1, 1)
    bow = 0.045 * np.sqrt(np.clip(1 - (lv / R_) ** 2, 0, 1))                 # both ends are round, seen a little from the right
    m = (np.clip((R_ - np.abs(lv)) * U / 1.4 + 0.5, 0, 1) * np.clip((lu + H_ + bow) * U / 1.4 + 0.5, 0, 1) * np.clip((H_ - lu + bow) * U / 1.4 + 0.5, 0, 1)).astype(np.float32)
    phi = np.degrees(np.arcsin(np.clip(lv / R_, -1, 1)))
    s_ = lu + bow
    rng = KP._rng(cv, 21)
    n1 = noise(rng, 9, 2)
    cu, cw = (s_ + 0.020 * (n1 - 0.5)) / 0.0850 + 20, (phi + 8 * (n1 - 0.5)) / 30.0 + 10.5
    pal = np.stack([C(c) for c in ('#5fae3c', '#92ca40', '#e2c84a', '#3f8f3a', '#b98a48', '#7cbc48')])
    c = pal[rng.integers(0, 6, (40, 24))[np.floor(cu).astype(int) % 40, np.floor(cw).astype(int) % 24]]
    furrow = 0.90 + 0.12 * np.sin(s_ * 260)
    lake = np.clip(1.4 - np.hypot((s_ - 0.075) / 0.072, (phi - 14) / 24.0) + 0.3 * (n1 - 0.5), 0, 1) ** 0.3 * (np.hypot((s_ - 0.075) / 0.072, (phi - 14) / 24.0) < 1.05 + 0.3 * (n1 - 0.5))
    hd = np.minimum(np.minimum(cu % 1, 1 - cu % 1) * 0.085, np.minimum(cw % 1, 1 - cw % 1) * 0.10) < 0.0055
    c = c * furrow[..., None]
    c = np.where(hd[..., None], C('#2c6430'), c)
    c = c * (1 - lake[..., None]) + C('#2f8fe6') * lake[..., None]
    lit = np.clip(0.34 + 0.95 * np.cos(np.radians(phi + 38)), 0.12, 1.25)
    S(cv, m, np.clip(c * lit[..., None], 0, 1).astype(np.float32), b=0.0, g=0.0, sh=0.35, ol=0.7, grad=0)
    cap = rot(ell(*f(H_ + 0.002, 0.0), 0.046, R_), tl, *f(H_ + 0.002, 0.0))
    S(cv, cap, '#cdd7e2', b=0.012, g=0.8, sh=0.2)
    D(cv, rot(ell(*f(H_ + 0.002, 0.0), 0.030, R_ * 0.70), tl, *f(H_ + 0.002, 0.0)), '#66758a', b=0.008, g=0.4, depth=-0.7)
    for q in (-0.085, 0.0, 0.085):
        cv.over('#ffc64a', ell(*f(H_ + 0.004, q), 0.011, 0.016))
    S(cv, tube(P(f, [(H_ + 0.01, 0.0), (0.42, 0.0)]), [0.060, 0.060]), '#aab6c4', b=0.018, g=0.8, sh=0.3)
    S(cv, tube(P(f, [(-0.42, 0.0), (-H_ - 0.03, 0.0)]), [0.060, 0.060]), '#aab6c4', b=0.018, g=0.8, sh=0.2)
    for u, k in ((-0.215, 1.0), (-0.165, 0.8), (-0.045, 0.9), (0.130, 1.0), (0.180, 0.75)):                  # trees stand up from the drum
        S(cv, tube(P(f, [(u, -R_ + 0.006), (u, -R_ - 0.075 * k)]), [0.052 * k, 0.003]), '#2f7f3a', b=0.010, g=0.2, sh=0.2)
    for u in (-0.105, 0.045):
        S(cv, poly(P(f, [(u - 0.026, -R_ + 0.008), (u - 0.026, -R_ - 0.030), (u + 0.026, -R_ - 0.030), (u + 0.026, -R_ + 0.008)])), '#fff4de', b=0.006, g=0.2, sh=0.2)
        S(cv, poly(P(f, [(u - 0.036, -R_ - 0.027), (u, -R_ - 0.062), (u + 0.036, -R_ - 0.027)])), '#d8452e', b=0.006, g=0.2, sh=0.1)
    cloud(cv, 0.640, 0.245, 0.100)
    cloud(cv, 0.355, 0.560, 0.088, 0.96)
    cloud(cv, 0.560, 0.775, 0.105)
    # --- the shell
    H = np.array((-0.42, -0.55, 0.72))
    H = H / np.linalg.norm(H)
    rr = KP._rng(cv, 3)
    for t in T:
        nn = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
        nn = nn / np.linalg.norm(nn)
        if nn @ V[t[0]] < 0:
            nn = -nn
        if nn[2] <= 0.02:
            continue
        q = 0.025 + 0.075 * rr.random() + 0.52 * max(0.0, float(nn @ H)) ** 16 + 0.16 * (1 - nn[2]) ** 2
        cv.add('#eaf8ff', poly([pt(i) for i in t]) * min(q, 0.62))
    front = union(*[line([pt(a), pt(b)], 0.0100) for (a, b), q in edges.items() if q > 0.02])
    cv.mul(blur(shift(front, 0.004, 0.006), 0.004) * disc, 0.35)
    cv.over('#eef8ff', front * 0.86)
    for i in range(len(V)):
        if V[i][2] > 0.0:
            S(cv, ell(*pt(i), 0.0115), '#ffffff', b=0.004, g=0.8, sh=0.10, ol=0.35)
    cv.over('#dff2ff', ring(cx, cy, r, r, 0.012) * 0.9)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 32
@reg
def fb12_terraforming_exchange():
    """on the dealer's desk a red planet turns blue; white, blue and black tanks drip on it"""
    cv = Canvas(7391)
    cv.fill(rgrad(0.5, 0.42, 0.85, '#7a4526', '#1e0e07', 0.9))
    for x in (0.145, 0.500, 0.855):                                          # panelled wall
        S(cv, rrect(x - 0.158, -0.05, x + 0.158, 0.780, 0.012), rgrad(0.5, 0.42, 0.8, '#7e4a28', '#26120a', 0.9), b=0.016, g=0.25, sh=0.25)
    grain = noise(cv.rng, 5, 3)
    wood = np.clip((C('#8a4e28') * (0.70 + 0.5 * (0.5 + 0.5 * np.sin(YN * 230 + 9 * grain)))[..., None]), 0, 1).astype(np.float32)
    S(cv, rect(-0.2, 0.832, 1.2, 1.2), wood, b=0.012, g=0.4, sh=0.4)
    brass = '#e2b04a'
    # --- cradle and foot
    cx, cy, r = 0.500, 0.628, 0.232
    S(cv, ell(cx, 0.930, 0.140, 0.032), brass, b=0.014, g=0.9, sh=0.5)
    S(cv, tube([(cx, 0.930), (cx, 0.885)], [0.085, 0.045]), brass, b=0.016, g=0.9, sh=0.2)
    S(cv, arc(cx, cy, r + 0.022, r + 0.022, -8, 188, 0.026), brass, b=0.010, g=0.9, sh=0.4)
    # --- the planet
    dx, dy, dz, lam = ball(cx, cy, r, 0.16, 1.02)
    rng = cv.rng
    n1, n2, n3 = noise(rng, 5, 3), noise(rng, 11, 3), noise(rng, 7, 3)
    red = C('#d8562a') * (0.66 + 0.62 * n2)[..., None]
    red = red * (1 - np.clip((n1 - 0.55) * 5, 0, 0.6)[..., None]) + C('#7a2410') * np.clip((n1 - 0.55) * 5, 0, 0.6)[..., None]
    blue = np.broadcast_to(C('#1f7fe0'), red.shape).copy()
    land = np.clip((n3 - 0.53) * 16, 0, 1)[..., None]
    blue = blue * (1 - land) + C('#4fae3c') * (0.8 + 0.4 * n2)[..., None] * land
    side = dx * 0.95 - dy * 0.30 + 0.75 * (n1 - 0.5) + 0.06
    k = np.clip(side * 16 + 0.5, 0, 1)[..., None]
    shore = np.exp(-(side / 0.055) ** 2)[..., None]
    col = red * (1 - k) + blue * k
    col = col * (1 - 0.75 * shore) + C('#dff8ff') * 0.75 * shore
    cl = (np.clip((noise(rng, 6, 3) - 0.56) * 9, 0, 1) * np.clip(side * 4, 0, 1))[..., None]
    col = col * (1 - 0.85 * cl) + 0.85 * cl
    disc = ell(cx, cy, r)
    cv.glow(disc * (XN > cx - 0.02), '#4fb0ff', 0.040, 0.7)
    S(cv, disc, np.clip(col * lam, 0, 1).astype(np.float32), b=0.0, g=0.0, sh=0.5, ol=0.6, grad=0)
    for u, v, q in ((-0.58, -0.10, 0.17), (-0.34, 0.42, 0.14), (-0.30, -0.36, 0.11), (-0.72, 0.28, 0.09)):
        x, y = cx + u * r, cy + v * r
        c = rot(ell(x, y, q * r * 0.85, q * r), 0, x, y)
        cv.mul(c, 0.42)
        cv.add('#ffb080', np.clip(shift(c, 0.006, 0.008) - c, 0, 1) * disc * 0.40)
    cv.add('#ffffff', rot(ell(cx - 0.085, cy - 0.105, 0.060, 0.030, soft=2.5), 38, cx - 0.085, cy - 0.105) * 0.35)
    # --- three tanks on a brass rail
    S(cv, rect(0.055, 0.070, 0.945, 0.098), brass, b=0.010, g=0.9, sh=0.4)
    tanks = ((0.190, '#ffffff', '#b9c8d6', (0.330, 0.455)), (0.500, '#2f8cff', '#0c3f9c', (0.500, 0.350)), (0.810, '#2c2d36', '#050508', (0.672, 0.455)))
    for x, c1, c2, (tx, ty) in tanks:
        d = 1 if tx > x else -1
        if abs(tx - x) > 0.01:
            S(cv, tube([(x, 0.300), (x, 0.375), (x + d * 0.030, 0.405), (tx - d * 0.025, 0.405), (tx, 0.420), (tx, ty - 0.010)], [0.030] * 6), brass, b=0.010, g=0.9, sh=0.4)
        else:
            S(cv, tube([(x, 0.300), (x, ty)], [0.030, 0.030]), brass, b=0.010, g=0.9, sh=0.4)
        g = rrect(x - 0.092, 0.105, x + 0.092, 0.300, 0.030)
        S(cv, g, hgrad(c1, c2, x - 0.06, x + 0.12), b=0.030, g=1.0, sh=0.45)
        cv.add('#ffffff', rrect(x - 0.066, 0.135, x - 0.044, 0.268, 0.010) * (0.75 if x > 0.3 else 0.0))
        cv.over('#ffffff', rrect(x - 0.066, 0.135, x - 0.044, 0.268, 0.010) * (0.0 if x > 0.3 else 0.9))
        for y in (0.112, 0.290):
            S(cv, rrect(x - 0.100, y - 0.018, x + 0.100, y + 0.018, 0.010), brass, b=0.009, g=0.9, sh=0.25)
        hy = 0.340
        S(cv, tube([(x - 0.040, hy), (x + 0.040, hy)], [0.022, 0.022]), '#d8342a', b=0.008, g=0.8, sh=0.3)    # the tap
        S(cv, ell(tx, ty, 0.022, 0.014), brass, b=0.006, g=0.8, sh=0.2)
    for x, y, c, s_ in ((0.330, 0.500, '#ffffff', 1.0), (0.500, 0.392, '#5fb0ff', 1.15), (0.672, 0.500, '#15161c', 1.0)):
        q = F(x, y, 0, 0.030 * s_)
        S(cv, smooth(P(q, [(0.0, -1.15), (0.38, -0.25), (0.58, 0.28), (0.36, 0.76), (0.0, 0.90), (-0.36, 0.76), (-0.58, 0.28), (-0.38, -0.25)])), c, b=0.010, g=1.0, sh=0.3)
    # --- business: a sealed contract, a column of coins
    S(cv, poly([(0.075, 0.895), (0.265, 0.880), (0.305, 0.955), (0.100, 0.972)]), '#f6ead0', b=0.004, g=0.1, sh=0.4)
    for q in (0.012, 0.030, 0.048):
        cv.over('#8a7a66', line([(0.110 + q * 0.3, 0.899 + q), (0.225 + q * 0.4, 0.890 + q)], 0.007) * 0.8)
    S(cv, ell(0.262, 0.932, 0.028, 0.021), '#d8281e', b=0.010, g=0.8, sh=0.3)
    for i in range(5):
        S(cv, ell(0.800 + 0.004 * (i % 2), 0.945 - 0.021 * i, 0.066, 0.022), '#f6c23a', b=0.008, g=0.9, sh=0.3)
    S(cv, ell(0.900, 0.952, 0.050, 0.017), '#f6c23a', b=0.008, g=0.9, sh=0.3)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 33
def cratered(cx, cy, r, craters, light=(-0.62, -0.50, 0.60), base='#cfccc6', rng=None, k=1.0, maria=0.35):
    """a ball with real craters (list of x, y on the disc in radii, size): lit colour"""
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    Hh = np.zeros(XN.shape)
    for u, v, a in craters:
        w = math.sqrt(max(0.0, 1 - u * u - v * v))
        q = np.arccos(np.clip(dx * u + dy * v + dz * w, -1, 1)) / a
        Hh += a * ((np.minimum(q, 1) ** 2 - 1) * 0.55 + 0.30 * np.exp(-((q - 1) / 0.24) ** 2) + (0.22 * np.exp(-(q / 0.20) ** 2) if a > 0.07 else 0))
    if rng is not None:
        Hh += 0.010 * noise(rng, 16, 4)
    gy, gx = np.gradient(blur(Hh.astype(np.float32), 0.0015).astype(np.float64))
    gx, gy = gx * r * U * k, gy * r * U * k
    n = np.stack([dx - gx, dy - gy, np.maximum(dz, 0.05)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array(light, float)
    lam = np.clip(n @ (l / np.linalg.norm(l)), 0, 1)
    c = C(base) * (0.05 + 1.08 * lam)[..., None]
    if rng is not None:
        c = c * (1 - maria * np.clip((noise(rng, 4, 3) - 0.50) * 5, 0, 1))[..., None] * (0.90 + 0.2 * noise(rng, 40, 2))[..., None]
    return np.clip(c, 0, 1).astype(np.float32)


@reg
def fb12_selenian_atmosphere_watch():
    """the edge of the Moon under a hair of blue air; a small satellite lays a fan of light through it"""
    cv = Canvas(7392)
    K.space(cv, '#05070e', neb='#141c34', nstars=70)
    cx, cy, r = 0.300, 1.260, 0.800
    rng = KP._rng(cv, 8)
    cr = [(0.30, -0.74, 0.115), (-0.16, -0.72, 0.085), (0.06, -0.60, 0.060), (0.62, -0.60, 0.070), (0.44, -0.50, 0.050), (-0.02, -0.86, 0.060), (0.50, -0.80, 0.045), (0.16, -0.90, 0.045), (0.76, -0.48, 0.060), (-0.30, -0.56, 0.055), (0.24, -0.50, 0.040)]
    for _ in range(46):
        a, q = rng.random() * math.pi - math.pi, 0.40 + 0.59 * rng.random()
        cr.append((q * math.cos(a), q * math.sin(a), 0.012 + 0.020 * rng.random() ** 2))
    col = cratered(cx, cy, r, cr, light=(-0.70, -0.34, 0.62), base='#dcdad4', rng=rng)
    disc = ell(cx, cy, r)
    d = np.hypot(XN - cx, YN - cy) - r
    # --- the air: a glow, the thin blue line, wisps that get away
    side = np.clip(1.15 - 0.55 * np.abs(XN - 0.42), 0.3, 1.0)
    cv.add('#2f7cff', (np.exp(-np.maximum(d, 0) / 0.034) * 0.65 * side).astype(np.float32))
    for x0, s_, L in ((0.155, -0.55, 0.115), (0.690, 0.65, 0.120), (0.820, 0.55, 0.125), (0.920, 0.75, 0.090), (0.055, -0.45, 0.090)):
        y0 = cy - math.sqrt(max(0, r * r - (x0 - cx) ** 2)) - 0.010
        nx, ny = (x0 - cx) / r, (y0 - cy) / r
        p_ = [(x0, y0), (x0 + nx * L * 0.40 + s_ * 0.012, y0 + ny * L * 0.40), (x0 + nx * L * 0.70 + s_ * 0.040, y0 + ny * L * 0.70), (x0 + nx * L * 0.86 + s_ * 0.080, y0 + ny * L * 0.80)]
        cv.add('#5fa8ff', blur(tube(p_, [0.022, 0.016, 0.011, 0.003]), 0.004) * 0.75)
    cv.over(col, disc)
    cv.over('#6fc4ff', np.clip(1 - np.abs(d - 0.0075) / 0.0095, 0, 1).astype(np.float32) * side.astype(np.float32))
    cv.add('#dff4ff', np.clip(1 - np.abs(d - 0.0030) / 0.0050, 0, 1).astype(np.float32) * 0.8)
    # --- the fan
    sx, sy = 0.655, 0.235
    lim = lambda x: (x, cy - math.sqrt(r * r - (x - cx) ** 2))
    a, b = lim(0.235), lim(0.640)
    pts = [lim(x) for x in np.linspace(a[0], b[0], 14)]
    fan = poly([(sx, sy)] + pts)
    q = np.hypot(XN - sx, YN - sy)
    cv.add('#54d8ff', fan * np.clip(0.62 - 0.55 * q, 0.16, 1).astype(np.float32))
    for i, x in enumerate(np.linspace(a[0] + 0.004, b[0] - 0.004, 7)):
        e = lim(x)
        cv.add(('#ff8a8a', '#ffc46a', '#fff48a', '#9dffb0', '#8fe6ff', '#9ab4ff', '#d8a8ff')[i], line([(sx, sy), e], 0.010) * 0.80)
        cv.glow(ell(e[0], e[1] - 0.004, 0.010), '#ffffff', 0.012, 0.9)
    seg = np.clip(1 - np.abs(d - 0.006) / 0.011, 0, 1).astype(np.float32) * (XN > a[0]) * (XN < b[0])
    cv.over('#ffffff', seg * 0.95)
    # --- the satellite
    def sat():
        f = F(sx + 0.028, sy - 0.050, 28)
        for s_ in (-1, 1):
            S(cv, tube(P(f, [(0, 0), (s_ * 0.14, 0)]), [0.020, 0.020]), '#a9b4c0', b=0.006, g=0.6)
            S(cv, poly(P(f, [(s_ * 0.105, -0.066), (s_ * 0.265, -0.066), (s_ * 0.265, 0.066), (s_ * 0.105, 0.066)])), '#2c56c4', b=0.010, g=0.9, sh=0.2)
            for u in (0.145, 0.185, 0.225):
                cv.over('#a9c4ff', line(P(f, [(s_ * u, -0.062), (s_ * u, 0.062)]), 0.0065) * 0.8)
            cv.over('#a9c4ff', line(P(f, [(s_ * 0.108, 0), (s_ * 0.262, 0)]), 0.0065) * 0.8)
        S(cv, poly(P(f, [(-0.066, -0.070), (0.066, -0.070), (0.066, 0.062), (-0.066, 0.062)])), '#eab23c', b=0.016, g=0.9, sh=0.3)
        cv.over('#fff0b8', poly(P(f, [(-0.052, -0.056), (-0.006, -0.056), (-0.052, 0.000)])) * 0.6)
        S(cv, tube(P(f, [(0.0, -0.066), (0.0, -0.120)]), [0.014, 0.014]), '#a9b4c0', b=0.005, g=0.6)
        S(cv, rot(ell(*f(0.0, -0.128), 0.058, 0.022), 28, *f(0.0, -0.128)), '#f2f5f8', b=0.010, g=0.7)
        S(cv, tube(P(f, [(-0.030, 0.062), (-0.050, 0.092)]), [0.060, 0.076]), '#39424e', b=0.014, g=0.8, sh=0.2)
        x, y = f(-0.056, 0.100)
        cv.glow(ell(x, y, 0.020), '#bff4ff', 0.025, 1.4)
        cv.over('#ffffff', rot(ell(x, y, 0.034, 0.014), 28, x, y))
    sat()
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 34
BIRD = dict(back='#12a4ac', wing='#0b7490', belly='#ffb02a', head='#e8432c', bar='#fff2b0', beak='#2c2622', leg='#e8642a')


def bird_eye(cv, f, u, v, s):
    cv.over('#ffffff', ell(*f(u, v), 0.062 * s))
    cv.over('#14110f', ell(*f(u + 0.008, v), 0.040 * s))
    cv.over('#ffffff', ell(*f(u - 0.006, v - 0.016), 0.013 * s))


def bird(cv, x, y, s, kind, d=1, ang=0.0):
    """one bird in four shapes, always the same colours"""
    f = F(x, y, ang, s, d)
    B = BIRD
    q = lambda *a: [k * s for k in a]
    if kind == 'round':
        S(cv, tube(P(f, [(-0.40, 0.06), (-0.64, 0.00)]), q(0.16, 0.12)), B['wing'], b=0.03 * s, g=0.4, sh=0.3)
        for u in (0.02, 0.16):
            S(cv, tube(P(f, [(u, 0.40), (u + 0.05, 0.55), (u + 0.15, 0.56)]), q(0.050, 0.042, 0.030)), B['leg'], b=0.01 * s, g=0.3, sh=0.2)
        m = ell(*f(0, 0), 0.50 * s, 0.48 * s)
        S(cv, m, B['back'], b=0.16 * s, g=0.5, sh=0.4)
        D(cv, smooth(P(f, [(0.46, -0.10), (0.12, -0.02), (-0.02, 0.18), (-0.06, 0.40), (0.14, 0.52), (0.40, 0.36), (0.56, 0.10)])) * m, B['belly'], b=0.08 * s, g=0.3, ol=0.2)
        D(cv, smooth(P(f, [(0.02, -0.52), (0.10, -0.24), (0.30, -0.12), (0.54, -0.12), (0.52, -0.36), (0.30, -0.52)])) * m, B['head'], b=0.06 * s, g=0.4, ol=0.2)
        S(cv, poly(P(f, [(0.44, -0.24), (0.62, -0.16), (0.45, -0.10)])), B['beak'], b=0.02 * s, g=0.6, sh=0.2)
        S(cv, smooth(P(f, [(-0.06, -0.14), (-0.30, -0.10), (-0.52, 0.10), (-0.40, 0.22), (-0.16, 0.18), (0.02, 0.02)])), B['wing'], b=0.05 * s, g=0.4, sh=0.3)
        cv.over(B['bar'], tube(P(f, [(-0.38, 0.12), (-0.18, 0.08), (-0.02, -0.04)]), q(0.03, 0.055, 0.03)))
        bird_eye(cv, f, 0.29, -0.28, s)
    elif kind == 'legs':
        for u, w in ((-0.06, -0.10), (0.05, 0.10)):
            S(cv, tube(P(f, [(u, 0.02), (u + w * 0.6 + 0.02, 0.36), (u + w * 0.4 - 0.04, 0.72)]), q(0.060, 0.050, 0.040)), B['leg'], b=0.012 * s, g=0.4, sh=0.3)
            S(cv, tube(P(f, [(u + w * 0.4 - 0.05, 0.72), (u + w * 0.4 + 0.12, 0.76)]), q(0.042, 0.022)), B['leg'], b=0.010 * s, g=0.4, sh=0.2)
        S(cv, smooth(P(f, [(-0.18, -0.10), (-0.50, -0.02), (-0.46, 0.08), (-0.16, 0.10)])), B['wing'], b=0.03 * s, g=0.4, sh=0.3)
        m = smooth(P(f, [(0.28, -0.16), (0.16, -0.24), (-0.06, -0.24), (-0.28, -0.12), (-0.26, 0.06), (-0.02, 0.15), (0.20, 0.08), (0.30, -0.04)]))
        S(cv, tube(P(f, [(0.18, -0.10), (0.33, -0.28), (0.29, -0.50), (0.36, -0.66)]), q(0.17, 0.115, 0.095, 0.10)), B['back'], b=0.03 * s, g=0.4, sh=0.3)
        S(cv, m, B['back'], b=0.09 * s, g=0.5, sh=0.35)
        D(cv, smooth(P(f, [(0.32, -0.12), (0.12, -0.02), (-0.14, 0.02), (-0.20, 0.10), (-0.02, 0.18), (0.24, 0.12)])) * m, B['belly'], b=0.04 * s, g=0.3, ol=0.2)
        S(cv, tube(P(f, [(0.44, -0.69), (0.74, -0.62)]), q(0.075, 0.018)), B['beak'], b=0.015 * s, g=0.6, sh=0.2)
        S(cv, ell(*f(0.36, -0.70), 0.130 * s, 0.112 * s), B['head'], b=0.05 * s, g=0.5, sh=0.25)
        S(cv, smooth(P(f, [(0.10, -0.19), (-0.14, -0.20), (-0.42, -0.02), (-0.20, 0.04), (0.04, -0.02)])), B['wing'], b=0.04 * s, g=0.4, sh=0.3)
        cv.over(B['bar'], tube(P(f, [(-0.26, -0.02), (-0.08, -0.05), (0.04, -0.12)]), q(0.03, 0.05, 0.03)))
        bird_eye(cv, f, 0.375, -0.725, s * 0.85)
    elif kind == 'bill':
        S(cv, smooth(P(f, [(-0.12, -0.10), (-0.20, -0.44), (-0.44, -0.74), (-0.50, -0.46), (-0.42, -0.16), (-0.26, 0.02)])), B['wing'], b=0.05 * s, g=0.4, sh=0.3)      # far wing up
        S(cv, smooth(P(f, [(-0.34, 0.06), (-0.70, 0.18), (-0.74, 0.32), (-0.52, 0.30), (-0.28, 0.22)])), B['wing'], b=0.03 * s, g=0.4, sh=0.3)
        S(cv, tube(P(f, [(0.22, -0.20), (0.50, -0.20), (0.76, -0.06), (0.92, 0.20)]), q(0.095, 0.075, 0.050, 0.020)), B['beak'], b=0.02 * s, g=0.7, sh=0.3)
        m = smooth(P(f, [(0.16, -0.10), (0.02, -0.16), (-0.20, -0.10), (-0.42, 0.08), (-0.36, 0.26), (-0.10, 0.30), (0.12, 0.18), (0.22, 0.02)]))
        S(cv, m, B['back'], b=0.09 * s, g=0.5, sh=0.35)
        D(cv, smooth(P(f, [(0.24, -0.06), (0.04, 0.02), (-0.16, 0.16), (-0.26, 0.32), (0.02, 0.34), (0.24, 0.18)])) * m, B['belly'], b=0.04 * s, g=0.3, ol=0.2)
        S(cv, ell(*f(0.17, -0.22), 0.170 * s, 0.155 * s), B['head'], b=0.06 * s, g=0.5, sh=0.25)
        S(cv, smooth(P(f, [(0.00, -0.04), (0.04, -0.36), (-0.10, -0.78), (-0.24, -0.56), (-0.28, -0.24), (-0.20, 0.04)])), B['wing'], b=0.05 * s, g=0.4, sh=0.35)
        cv.over(B['bar'], tube(P(f, [(-0.12, -0.60), (-0.10, -0.36), (-0.08, -0.10)]), q(0.025, 0.055, 0.03)))
        bird_eye(cv, f, 0.21, -0.25, s * 0.95)
    else:
        for p_, e in ((((-0.02, -0.12), (-0.36, 0.02), (-0.56, 0.32), (-0.44, 0.66), (-0.12, 0.76)), 0.0), (((0.0, -0.06), (-0.22, 0.12), (-0.28, 0.36), (-0.08, 0.56), (0.18, 0.50)), 0.0)):
            S(cv, tube(P(f, p_), q(0.075, 0.062, 0.055, 0.048, 0.040)), B['wing'], b=0.015 * s, g=0.5, sh=0.35)
            S(cv, ell(*f(*p_[-1]), 0.105 * s, 0.085 * s), B['belly'], b=0.03 * s, g=0.5, sh=0.3)
            cv.over(B['head'], ell(*f(*p_[-1]), 0.050 * s, 0.040 * s))
        m = smooth(P(f, [(0.34, -0.34), (0.16, -0.38), (-0.08, -0.26), (-0.16, -0.10), (0.00, 0.02), (0.22, -0.02), (0.38, -0.16)]))
        S(cv, m, B['back'], b=0.08 * s, g=0.5, sh=0.35)
        D(cv, smooth(P(f, [(0.42, -0.26), (0.22, -0.18), (0.04, -0.06), (0.02, 0.05), (0.24, 0.02), (0.42, -0.12)])) * m, B['belly'], b=0.04 * s, g=0.3, ol=0.2)
        S(cv, poly(P(f, [(0.50, -0.50), (0.68, -0.41), (0.50, -0.36)])), B['beak'], b=0.02 * s, g=0.6, sh=0.2)
        S(cv, ell(*f(0.37, -0.42), 0.165 * s, 0.150 * s), B['head'], b=0.06 * s, g=0.5, sh=0.25)
        S(cv, smooth(P(f, [(0.20, -0.30), (-0.06, -0.34), (-0.40, -0.48), (-0.44, -0.30), (-0.18, -0.10), (0.10, -0.10)])), B['wing'], b=0.05 * s, g=0.4, sh=0.35)
        cv.over(B['bar'], tube(P(f, [(-0.30, -0.33), (-0.10, -0.24), (0.10, -0.20)]), q(0.025, 0.055, 0.03)))
        bird_eye(cv, f, 0.41, -0.45, s * 0.95)
    return f


@reg
def fb12_speciation_gardens():
    """four floating bubbles of glass, the same bird in each, and yet four different birds"""
    cv = Canvas(7393)
    cv.fill(agrad('#c4ecff', '#5fc48a', -60))
    for x, y, a, L, c in ((0.03, 0.10, -30, 0.46, '#3f9f5a'), (0.50, 0.02, -88, 0.40, '#58b468'), (0.99, 0.06, 210, 0.44, '#3f9f5a'), (0.00, 0.60, 12, 0.46, '#4aaa60'), (1.00, 0.58, 172, 0.44, '#4aaa60'),
                          (0.06, 1.00, 52, 0.46, '#358f4e'), (0.50, 1.02, 92, 0.52, '#3f9f5a'), (0.96, 1.00, 130, 0.46, '#358f4e'), (0.30, 1.02, 70, 0.30, '#4aaa60'), (0.72, 1.02, 112, 0.30, '#4aaa60')):    # leaves behind
        f = F(x, y, a, L)
        cv.over(c, blur(smooth(P(f, [(0.0, 0.0), (0.30, -0.16), (0.68, -0.13), (1.0, 0.0), (0.68, 0.13), (0.30, 0.16)])), 0.004) * 0.85)
        cv.over(lighten(c, 0.25), blur(tube(P(f, [(0.0, 0.0), (0.9, 0.0)]), [0.014, 0.004]), 0.003) * 0.8)
    for x, y, r, kind, d, s, ox, oy, a in ((0.272, 0.278, 0.196, 'round', 1, 0.225, -0.004, 0.000, 6), (0.728, 0.290, 0.204, 'legs', -1, 0.232, 0.012, 0.004, 0),
                                           (0.280, 0.728, 0.204, 'bill', 1, 0.232, -0.012, 0.030, 4), (0.734, 0.738, 0.196, 'tail', -1, 0.262, 0.004, -0.022, 0)):
        b = ell(x, y, r)
        cv.mul(blur(ell(x + 0.014, y + 0.024, r), 0.016) * (1 - b), 0.38)
        cv.over(rgrad(x - r * 0.25, y - r * 0.35, r * 1.5, '#ffffff', '#8fd8f6', 0.9), b * 0.92)
        fl = []
        for k in range(5):                                                   # its own small garden, always a different one
            u = -0.62 + 0.31 * k
            h = 0.20 + 0.16 * ((k * 3 + int(10 * x)) % 4) / 3.0
            fl.append(tube([(x + u * r, y + r * 0.98), (x + (u + 0.06) * r, y + r * (0.98 - h * 1.3)), (x + (u + 0.02) * r, y + r * (0.98 - 2.0 * h))], [0.030, 0.022, 0.003]))
        S(cv, union(*fl) * b, '#4fae4a', b=0.006, g=0.2, sh=0.1, ol=0.35)
        if kind == 'bill':                                                   # the flower that made the bill
            fx, fy = x + 0.62 * r, y + 0.66 * r
            S(cv, tube([(fx + 0.024, fy + 0.050), (fx, fy)], [0.012, 0.030]), '#4fae4a', b=0.005, g=0.2, sh=0.1)
            for q in range(5):
                t = math.radians(72 * q - 90)
                S(cv, ell(fx + 0.018 * math.cos(t), fy + 0.018 * math.sin(t), 0.017), '#ff6fb0', b=0.006, g=0.4, sh=0.1, ol=0.4)
            cv.over('#fff2a0', ell(fx, fy, 0.011))
        bird(cv, x + ox, y + oy, s, kind, d, a)
        cv.add('#ffffff', np.clip(b - blur(b, 0.016), 0, 1) * 0.9)
        cv.over('#ffffff', ring(x, y, r - 0.003, r - 0.003, 0.009) * 0.75)
        cv.over('#2a7a9a', ring(x, y, r + 0.003, r + 0.003, 0.006) * 0.55)
        cv.add('#ffffff', arc(x, y, r * 0.82, r * 0.82, 200, 252, 0.022, soft=1.5) * 0.85)
        cv.add('#ffffff', arc(x, y, r * 0.84, r * 0.84, 30, 58, 0.012, soft=1.5) * 0.60)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 35
@reg
def fb12_mass_catcher_net():
    """a slow wheel of ropes and baskets: a rock drops into one, the opposite one lets a crate go"""
    cv = Canvas(7394)
    K.space(cv, '#070a14', neb='#26304c', nstars=70)
    cx, cy, R_ = 0.500, 0.520, 0.318
    silver = '#e4eaf1'
    A = [math.radians(60 * k + 4) for k in range(6)]
    pt = lambda a, q: (cx + q * math.cos(a), cy - q * math.sin(a))
    # --- the net between the tethers, sagging a little
    net = []
    for q in (0.105, 0.170, 0.235, 0.298):
        for k in range(6):
            a, b = A[k], A[k] + math.radians(60)
            net.append(tube([pt(a, q), pt((a + b) / 2, q * 0.800), pt(b, q)], [0.0095] * 3))
    nm = union(*net)
    cv.glow(nm, '#6f8fc8', 0.012, 0.35)
    S(cv, nm, '#aeb9c8', b=0.003, g=0.6, sh=0.15, ol=0.35)
    for a in A:
        S(cv, tube([pt(a, 0.0), pt(a, R_)], [0.020, 0.016]), silver, b=0.006, g=0.8, sh=0.25)
    # --- streaks: the rock comes down on the left, the crate goes up on the right
    lx, ly = pt(A[3], R_)
    rx, ry = pt(A[0], R_)
    for x, y0, y1, w, c, up in ((lx, ly - 0.075, -0.06, 0.085, '#ff8a2c', 0), (rx, ry - 0.010, 0.245, 0.090, '#7fc4ff', 1)):
        m = poly([(x - w / 2, y0), (x + w / 2, y0), (x + w * 0.10, y1), (x - w * 0.10, y1)]) if not up else rect(x - w / 2, y1, x + w / 2, y0)
        fade = np.clip((YN - min(y0, y1)) / max(1e-3, abs(y1 - y0)), 0, 1).astype(np.float32)
        cv.add(c, blur(m, 0.006) * (0.75 * fade if not up else 0.55 * (1 - fade) + 0.08))
        for q in (-0.30, 0.0, 0.30):
            cv.add('#ffffff', blur(rect(x + q * w - 0.004, min(y0, y1), x + q * w + 0.004, max(y0, y1)), 0.002) * (fade if not up else 1 - fade) * 0.50)

    def basket(x, y, q, load=None):
        """an open net basket on a steel hoop"""
        S(cv, ell(x, y, q, q * 0.30), '#2a3240', b=0.008, g=0.2, sh=0.2)
        if load:
            load()
        bowl = smooth([(x - q, y), (x - q * 0.86, y + q * 0.62), (x - q * 0.42, y + q * 1.05), (x, y + q * 1.14), (x + q * 0.42, y + q * 1.05), (x + q * 0.86, y + q * 0.62), (x + q, y), (x + q * 0.6, y + q * 0.21), (x, y + q * 0.30), (x - q * 0.6, y + q * 0.21)])
        cv.over('#3c4658', bowl * 0.80)
        mesh = []
        for u in (-0.60, -0.20, 0.20, 0.60):
            mesh.append(tube([(x + u * q * 1.25, y + q * 0.10), (x + u * q * 1.0, y + q * 0.66), (x + u * q * 0.45, y + q * 1.12)], [0.0095] * 3))
        for v, w in ((0.46, 0.93), (0.80, 0.70)):
            mesh.append(tube([(x - q * w, y + q * v * 0.92), (x, y + q * (v + 0.18)), (x + q * w, y + q * v * 0.92)], [0.0095] * 3))
        S(cv, union(*mesh) * bowl, silver, b=0.003, g=0.7, sh=0.1, ol=0.3)
        S(cv, arc(x, y, q, q * 0.30, -4, 184, 0.020), silver, b=0.007, g=1.0, sh=0.3)
        S(cv, arc(x, y, q, q * 0.30, 184, 356, 0.013), '#b4bfcc', b=0.004, g=1.0, sh=0.0)
    for k in (1, 2, 4, 5):
        x, y = pt(A[k], R_)

        def ore(x=x, y=y, k=k):
            rock(cv, x - 0.014, y - 0.014, 0.036, 20 + k, '#a08a74', sx=1.1, craters=0, amb=0.35)
            rock(cv, x + 0.024, y - 0.004, 0.026, 40 + k, '#8a7a6c', sx=1.1, craters=0, amb=0.35)
        basket(x, y, 0.068, ore if k in (1, 4) else None)
    # --- the hub
    S(cv, ell(cx, cy, 0.075), '#cdd6e0', b=0.030, g=0.9, sh=0.4)
    S(cv, ell(cx, cy, 0.042), '#4a5668', b=0.012, g=0.8, sh=0.2)
    for k in range(6):
        e = ell(*pt(A[k] + math.radians(30), 0.058), 0.0095)
        cv.over('#ffcf5a', e)
        cv.glow(e, '#ffb830', 0.008, 0.6)
    cv.over('#8fe0ff', ell(cx, cy, 0.020))
    # --- the rock and the crate
    basket(lx, ly, 0.094)
    rock(cv, lx + 0.002, ly - 0.090, 0.066, 7, '#b58a66', sx=1.1, craters=3, amb=0.35)
    cv.add('#ff7a20', np.clip(shift(ell(lx, ly - 0.090, 0.070), 0, 0.012) - ell(lx, ly - 0.090, 0.066), 0, 1) * 0.5)
    basket(rx, ry, 0.094)
    f = F(rx + 0.004, 0.175, 9, 0.140)
    S(cv, poly(P(f, [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)])), '#d8dee6', b=0.014, g=0.7, sh=0.4)
    for a, b in (((-0.5, -0.5), (0.5, 0.5)), ((-0.5, 0.5), (0.5, -0.5))):
        S(cv, tube(P(f, [a, b]), [0.022, 0.022]), '#97a3b2', b=0.006, g=0.7, sh=0.1)
    for a, b in (((-0.44, -0.5), (-0.44, 0.5)), ((0.44, -0.5), (0.44, 0.5)), ((-0.5, -0.44), (0.5, -0.44)), ((-0.5, 0.44), (0.5, 0.44))):
        S(cv, tube(P(f, [a, b]), [0.020, 0.020]), '#7e8b9c', b=0.006, g=0.7, sh=0.1)
    cv.over('#ffb52a', ell(*f(0, 0), 0.022))
    # --- it turns
    for a0, a1 in ((-74, -46), (106, 134)):
        q = 0.405
        P_ = [pt(math.radians(a), q) for a in np.linspace(a0, a1, 12)]
        cv.over('#dfe8f4', tube(P_, list(np.linspace(0.004, 0.015, 12))) * 0.75)
        e, d_ = P_[-1], math.radians(a1 + 90)
        ux, uy = math.cos(d_), -math.sin(d_)
        cv.over('#dfe8f4', poly([(e[0] + ux * 0.040, e[1] + uy * 0.040), (e[0] - uy * 0.024, e[1] + ux * 0.024), (e[0] + uy * 0.024, e[1] - ux * 0.024)]) * 0.85)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 36
def layer(cv, fn):
    """what fn(canvas) paints, as colour (premultiplied) and cover"""
    st = cv.rng.bit_generator.state
    out = []
    for bg in (0.0, 1.0):
        c = Canvas(0)
        c.rng.bit_generator.state = st
        c.img[...] = bg
        fn(c)
        out.append(c.img.astype(np.float32).copy())
    return out[0], np.clip(1 - lum_(out[1] - out[0]), 0, 1)


def gothic(x, w, spring, base):
    """a pointed arch, open to the floor"""
    p = [(x - w / 2, base), (x - w / 2, spring)]
    p += [(x + w / 2 - w * math.cos(math.radians(a)), spring - w * math.sin(math.radians(a))) for a in range(6, 61, 6)]
    p += [(x - w / 2 + w * math.cos(math.radians(a)), spring - w * math.sin(math.radians(a))) for a in range(54, 0, -6)]
    return poly(p + [(x + w / 2, spring), (x + w / 2, base)])


@reg
def fb12_ascension_cloister():
    """under the arches of a blue night someone kneels, and from the shoulders up turns into fine gold light"""
    cv = Canvas(7395)
    cv.fill(vgrad('#050a24', '#1b3a86', 0.0, 0.85))
    K.stars(cv, 110)
    K.planet(cv, 0.905, 0.300, 0.105, 'earth', light=(-0.75, -0.35))
    # --- the arcade
    arches = [gothic(x, 0.375, 0.430, 0.815) for x in (0.040, 0.490, 0.940)]
    wall = sub(rect(-0.2, -0.2, 1.2, 0.815), union(*arches))
    stone = noise(cv.rng, 12, 3)
    S(cv, wall, np.clip(C('#5b7cc4') * (0.62 + 0.35 * stone)[..., None] * (1.05 - 0.45 * YN)[..., None], 0, 1).astype(np.float32), b=0.020, g=0.15, sh=0.45, ol=0.6)
    for x in (0.040, 0.490, 0.940):                                          # mouldings
        o = sub(gothic(x, 0.440, 0.430, 0.815), gothic(x, 0.395, 0.430, 0.815)) * wall
        S(cv, o, '#7f9fe0', b=0.007, g=0.2, sh=0.25, ol=0.4)
    for x in (0.265, 0.715):
        S(cv, tube([(x, 0.800), (x, 0.440)], [0.052, 0.046]), hgrad('#b4cbff', '#2c4690', x - 0.026, x + 0.026), b=0.014, g=0.3, sh=0.4)
        S(cv, rrect(x - 0.048, 0.405, x + 0.048, 0.445, 0.008), '#9db8f2', b=0.010, g=0.3, sh=0.3)
        S(cv, rrect(x - 0.042, 0.785, x + 0.042, 0.822, 0.008), '#8aa6e4', b=0.010, g=0.3, sh=0.3)
    # --- the floor
    S(cv, rect(-0.2, 0.815, 1.2, 1.2), vgrad('#3a5aa8', '#14245a', 0.815, 1.0), b=0.006, g=0.2, sh=0.2)
    for u in np.linspace(-1.6, 1.6, 13):
        cv.mul(line([(0.5 + 0.46 * u, 0.815), (0.5 + 1.05 * u, 1.05)], 0.006), 0.35)
    for y in (0.850, 0.905, 0.985):
        cv.mul(rect(-0.2, y - 0.003, 1.2, y + 0.003), 0.35)
    # --- the light above
    beam = poly([(0.280, 0.66), (0.140, -0.05), (0.640, -0.05), (0.540, 0.66)], soft=6)
    cv.add('#ffa82a', blur(beam, 0.040) * np.clip(0.52 - 0.35 * np.abs(YN - 0.25), 0, 1).astype(np.float32) * 0.55)
    cv.add('#ffb93a', blur(ell(0.42, 0.915, 0.32, 0.045), 0.030) * 0.45)

    def figure(c):
        robe, dk, skin = '#8c6ad8', '#5c3f9c', '#f2c096'
        S(c, smooth([(0.350, 0.640), (0.322, 0.740), (0.235, 0.835), (0.120, 0.905), (0.300, 0.928), (0.500, 0.928), (0.655, 0.915), (0.672, 0.850), (0.612, 0.765), (0.580, 0.660), (0.470, 0.610)]), robe, b=0.050, g=0.25, sh=0.45)
        for p_ in ([(0.420, 0.690), (0.360, 0.800), (0.230, 0.900)], [(0.480, 0.690), (0.450, 0.800), (0.400, 0.910)], [(0.540, 0.700), (0.552, 0.800), (0.540, 0.910)]):
            c.mul(blur(tube(p_, [0.008, 0.022, 0.030]), 0.005), 0.50)
        S(c, smooth([(0.470, 0.440), (0.400, 0.470), (0.348, 0.560), (0.338, 0.680), (0.400, 0.742), (0.520, 0.742), (0.596, 0.700), (0.594, 0.600), (0.572, 0.500)]), robe, b=0.050, g=0.25, sh=0.25)
        KP.head(c, 0.528, 0.390, 1.30, 1, skin)
        S(c, smooth([(0.572, 0.286), (0.505, 0.258), (0.425, 0.284), (0.380, 0.360), (0.372, 0.450), (0.408, 0.528), (0.500, 0.556), (0.590, 0.530), (0.578, 0.500), (0.524, 0.478), (0.500, 0.415), (0.512, 0.345), (0.572, 0.316)]), robe, b=0.036, g=0.25, sh=0.40)
        # hands laid together, the wide sleeve
        S(c, smooth([(0.632, 0.618), (0.644, 0.545), (0.676, 0.470), (0.702, 0.428), (0.716, 0.442), (0.708, 0.510), (0.696, 0.580), (0.676, 0.630)]), skin, b=0.014, g=0.25, sh=0.3)
        c.mul(tube([(0.662, 0.600), (0.684, 0.530), (0.708, 0.440)], [0.005, 0.007, 0.004]), 0.45)
        S(c, tube([(0.646, 0.592), (0.664, 0.545)], [0.030, 0.020]), skin, b=0.009, g=0.2, sh=0.2)
        S(c, smooth([(0.560, 0.585), (0.655, 0.580), (0.690, 0.625), (0.676, 0.715), (0.610, 0.790), (0.530, 0.750)]), dk, b=0.018, g=0.1, sh=0.3)
        S(c, tube([(0.440, 0.575), (0.505, 0.690), (0.636, 0.622)], [0.120, 0.140, 0.095]), robe, b=0.036, g=0.25, sh=0.35)
    A, al = layer(cv, figure)
    q = (XN - 0.335) * -0.888 + (YN - 0.700) * -0.459 - 0.046                # beyond this line the body turns into light
    n = noise(cv.rng, 30, 2)
    keep = np.clip(np.maximum((-(q + 0.055 * (n - 0.5))) * 60 + 0.5, (YN - 0.655 + 0.05 * (n - 0.5)) * 40), 0, 1).astype(np.float32)
    gone = al * (1 - keep)
    cv.glow(gone, '#ffb52e', 0.050, 1.0)
    cv.over('#e08a14', gone * np.clip(1.0 - q / 0.20, 0.25, 1).astype(np.float32))
    k = (al * keep)[..., None]
    cv.img = np.clip(cv.img * (1 - k) + A * keep[..., None], 0, 1).astype(np.float32)
    hot = np.exp(-np.maximum(-q, 0) / 0.030).astype(np.float32)              # the edge glows into the cloth
    cv.add('#ffb030', al * keep * hot * 0.75)
    cv.add('#ffc860', np.clip(al - shift(al, 0.004, 0.014), 0, 1) * keep * np.clip(1.3 - (YN - 0.30) / 0.5, 0, 1).astype(np.float32) * 0.7)
    rng = cv.rng
    X_, Y_, Rr, Co = [], [], [], []
    st = 0.0125
    for j in range(int(1.0 / (st * 0.866))):
        for i in range(int(1.0 / st)):
            x, y = (i + 0.5 * (j % 2)) * st + rng.normal(0, 0.0020), j * st * 0.866 + rng.normal(0, 0.0020)
            px, py = int(round(x * U)), int(round(y * U))
            if 0 <= px < W and 0 <= py < H and gone[py, px] > 0.5:
                d = float(q[py, px])
                if rng.random() < 1.05 - d / 0.14:
                    X_.append(x - 0.45 * max(0, d)); Y_.append(y - 0.70 * max(0, d)); Rr.append(0.0082 - 0.012 * max(0.0, d)); Co.append(np.clip(C('#ffc83c') * (0.95 + d) + 1.6 * d, 0, 1))
    grains(cv, X_, Y_, Rr, np.array(Co), amb=0.72)
    X_, Y_, Rr = [], [], []
    ys, xs = np.nonzero((gone > 0.5) & (q > 0.005))
    for _ in range(900):                                                     # what is already on its way
        i = int(rng.integers(0, len(xs)))
        u = rng.random() ** 1.25
        x, y = xs[i] / U, ys[i] / U
        y2 = y - 0.62 * u
        x2 = x - 0.050 * u ** 0.6 + 0.070 * math.sin(9.0 * u + 0.4) * u ** 0.7 + rng.normal(0, 0.014 + 0.050 * u)
        X_.append(x2); Y_.append(y2); Rr.append((0.0100 - 0.0050 * u) * (0.65 + 0.6 * rng.random()))
    gm = Canvas(0)
    gm.img[...] = 0
    grains(gm, X_, Y_, Rr, '#ffffff', amb=1.0)
    g_ = np.clip(lum_(gm.img), 0, 1)
    cv.glow(g_, '#ffb020', 0.016, 1.1)
    cv.over('#fff2b8', g_)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 37
@reg
def fb12_planetary_works_secretariat():
    """an official with a pointer before the great timetable; on the desk three worlds under scaffolding"""
    cv = Canvas(7396)
    cv.fill(vgrad('#8fa9ba', '#5f7888', 0.0, 0.8))
    # --- the board with its bars
    S(cv, rrect(0.285, 0.055, 0.985, 0.665, 0.012), '#5a4634', b=0.012, g=0.4, sh=0.4)
    D(cv, rect(0.305, 0.078, 0.965, 0.645), '#fbf6e8', b=0.006, g=0.1)
    for k in range(9):
        cv.over('#b8c4c8', rect(0.360 + 0.070 * k - 0.0025, 0.078, 0.360 + 0.070 * k + 0.0025, 0.645) * 0.8)
    bars = ((0.345, 0.560, '#e0402c'), (0.600, 0.930, '#2f7fd6'), (0.420, 0.760, '#f4a41e'), (0.330, 0.480, '#3aa655'), (0.530, 0.880, '#8a4fc4'), (0.700, 0.945, '#1fb0a8'), (0.390, 0.640, '#f0d02a'), (0.560, 0.820, '#e8609a'))
    for k, (x0, x1, c) in enumerate(bars):
        y = 0.118 + 0.0665 * k
        S(cv, rrect(x0, y - 0.023, x1, y + 0.023, 0.012), c, b=0.010, g=0.5, sh=0.25, ol=0.45)
    S(cv, rect(0.6675, 0.070, 0.6795, 0.652), '#c81e1e', b=0.003, g=0.3, sh=0.2)                          # today
    # --- the desk, the official behind it
    b, s = 1.045, 0.930
    P_ = {'h': (0.168, b - 0.895 * s), 'n': (0.150, b - 0.775 * s), 'p': (0.140, b - 0.445 * s), 'a1': [(0.255, 0.470), (0.380, 0.390)], 'a2': [(0.225, 0.560), (0.330, 0.640)], 'dir': 1}
    K_ = '#2c3f66'
    S(cv, smooth([(0.050, 0.600), (0.030, 0.760), (0.020, 0.950), (0.280, 0.950), (0.262, 0.760), (0.232, 0.600)]), '#22325a', b=0.030, g=0.2, sh=0.3)
    KP.fig(cv, P_, s, K_, skin='#a86a44', tw=0.225, aw=0.080)
    S(cv, poly([(0.176, 0.350), (0.236, 0.372), (0.224, 0.455), (0.196, 0.420)]), '#ffffff', b=0.006, g=0.2, sh=0.1, ol=0.4)
    S(cv, poly([(0.205, 0.372), (0.222, 0.376), (0.226, 0.480), (0.212, 0.500), (0.200, 0.476)]), '#d8342a', b=0.004, g=0.3, sh=0.1, ol=0.4)
    KP.hair(cv, P_['h'][0], P_['h'][1], s, 1, '#e6e2da')
    S(cv, ell(P_['h'][0] - 0.078, P_['h'][1] - 0.050, 0.036), '#e6e2da', b=0.014, g=0.3, sh=0.2)          # a bun
    S(cv, tube([(0.355, 0.412), (0.725, 0.262)], [0.017, 0.011]), '#7a4a24', b=0.004, g=0.6, sh=0.4)       # the pointer
    S(cv, ell(0.728, 0.261, 0.017), '#e8281e', b=0.007, g=0.8, sh=0.3)
    S(cv, tube([(0.358, 0.420), (0.398, 0.378)], [0.050, 0.038]), '#a86a44', b=0.012, g=0.2, sh=0.2)
    S(cv, rect(-0.2, 0.845, 1.2, 1.2), '#8a5230', b=0.014, g=0.4, sh=0.45)
    cv.over('#c88a58', rect(-0.2, 0.848, 1.2, 0.862) * 0.8)
    # --- three worlds being rebuilt
    for x, body, fl in ((0.372, 'mars', '#3aa655'), (0.604, 'earth', '#e0402c'), (0.836, 'jupiter', '#2f7fd6')):
        y, r = 0.728, 0.098
        S(cv, tube([(x, y + r * 0.9), (x, y + r + 0.034)], [0.030, 0.052]), '#d8a83c', b=0.010, g=0.9, sh=0.3)
        S(cv, ell(x, y + r + 0.040, 0.066, 0.017), '#d8a83c', b=0.008, g=0.9, sh=0.4)
        cv.mul(blur(ell(x + 0.012, y + 0.016, r), 0.012), 0.35)
        K.planet(cv, x, y, r, body, ring=False)
        cv.over('#1a1612', ring(x, y, r, r, 0.006) * 0.6)
        x0, x1, top = x + 0.022, x + 0.106, y - r - 0.034                    # a tower of poles and planks climbs its right side
        for v in (-0.80, 0.00, 0.80):
            S(cv, rect(x0 - 0.012, y + v * r - 0.0085, x1 + 0.012, y + v * r + 0.0085), '#f0952c', b=0.004, g=0.3, sh=0.35, ol=0.6)
        for q in (x0, x1):
            S(cv, line([(q, y + r + 0.036), (q, top)], 0.0135), '#fff6dc', b=0.004, g=0.5, sh=0.35, ol=0.6)
        S(cv, poly([(x0 - 0.004, top + 0.006), (x0 - 0.052, top - 0.014), (x0 - 0.004, top - 0.034)]), fl, b=0.004, g=0.3, sh=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 38
@reg
def fb12_interferometry_baseline():
    """two telescopes at the two edges, one red line between them, and between stripes of light a sharp Venus"""
    cv = Canvas(7397)
    cv.fill('#030208')
    K.stars(cv, 45)
    vx, vy, vr = 0.500, 0.375, 0.170
    A, B = (0.130, 0.780), (0.870, 0.780)
    # --- stripes: lines of equal difference of the two ways
    dif = np.hypot(XN - A[0], YN - A[1]) - np.hypot(XN - B[0], YN - B[1])
    fr = np.clip(0.5 + 0.75 * np.cos(2 * math.pi * dif / 0.0865), 0, 1)
    env = np.exp(-(((XN - vx) / 0.40) ** 4 + ((YN - vy) / 0.335) ** 4))
    cv.add(vgrad('#ffcf30', '#ff7a14', 0.10, 0.72), (fr * env * 0.95).astype(np.float32))
    cv.mul(np.clip(1.6 - np.hypot(XN - vx, YN - vy) / (vr * 1.02), 0, 1).astype(np.float32), 0.92)
    # --- Venus
    dx, dy, dz, lam = ball(vx, vy, vr, 0.22, 0.98)
    rng = cv.rng
    n1, n2 = noise(rng, 4, 3), noise(rng, 11, 3)
    band = np.sin(9.0 * dy + 4.2 * np.abs(dx) ** 1.4 + 3.2 * (n1 - 0.5))      # the clouds of Venus trail off in a sideways Y
    t = (0.5 + 0.5 * band)[..., None]
    col = C('#fff2c4') * t + C('#e0902c') * (1 - t)
    col = col * (0.84 + 0.30 * n2)[..., None]
    disc = ell(vx, vy, vr)
    S(cv, disc, np.clip(col * lam, 0, 1).astype(np.float32), b=0.0, g=0, sh=0, ol=0.5, grad=0)
    cv.add('#fff4d0', np.clip(disc - shift(disc, 0.010, 0.012), 0, 1) * 0.7)
    # --- the light of Venus on its way to both, the red line that ties them
    for q, d in ((A, 1), (B, -1)):
        for w in (-0.42, 0.42):
            p0 = (vx + d * -0.72 * vr + w * 0.10, vy + 0.72 * vr + w * 0.06 * d)
            cv.add('#ffe08a', line([p0, (q[0] + d * 0.070 + w * 0.055, q[1] - 0.085 + w * 0.055 * d)], 0.0085) * 0.75)
    K.planet(cv, 0.020, 1.120, 0.225, 'earth', light=(0.2, -0.9))
    K.planet(cv, 0.985, 1.060, 0.135, 'moon', light=(-0.3, -0.9))
    beam = line([(A[0], A[1] + 0.020), (B[0], B[1] + 0.020)], 0.017)
    cv.glow(beam, '#ff1408', 0.034, 1.6)
    cv.over('#ff2a1a', beam)
    cv.over('#ffd8c8', line([(A[0], A[1] + 0.020), (B[0], B[1] + 0.020)], 0.0065))

    def scope(x, y, d):
        f = F(x, y, 0, 1.0, d)                                               # d = 1: the left one looks up to the right
        g = F(x, y, 46 * d, 1.0, d)
        for s_ in (-1, 1):                                                   # solar wings
            S(cv, poly(P(f, [(-0.030 + s_ * 0.0, 0.055), (0.035, 0.055), (0.035, 0.150), (-0.030, 0.150)])), '#2a56c8', b=0.008, g=0.9, sh=0.2) if s_ > 0 else None
        cv.over('#b4ccff', line(P(f, [(0.0025, 0.058), (0.0025, 0.148)]), 0.006) * 0.8)
        cv.over('#b4ccff', line(P(f, [(-0.028, 0.102), (0.033, 0.102)]), 0.006) * 0.8)
        S(cv, poly(P(g, [(-0.105, -0.050), (0.085, -0.050), (0.085, 0.050), (-0.105, 0.050)])), '#dfe6ee', b=0.030, g=0.8, sh=0.4)
        S(cv, tube(P(g, [(-0.040, -0.042), (-0.040, 0.042)]), [0.026, 0.026]), '#d8a02c', b=0.008, g=0.8, sh=0.15)
        S(cv, tube(P(g, [(-0.108, -0.034), (-0.108, 0.034)]), [0.034, 0.034]), '#5a6676', b=0.012, g=0.8, sh=0.2)
        m = rot(ell(*g(0.086, 0.0), 0.024, 0.056), 46 * d, *g(0.086, 0.0))
        S(cv, m, '#8a96a6', b=0.010, g=0.9, sh=0.2)
        m2 = rot(ell(*g(0.088, 0.0), 0.017, 0.042), 46 * d, *g(0.088, 0.0))
        cv.over('#ffe49a', m2)
        cv.glow(m2, '#ffc030', 0.016, 0.8)
        S(cv, ell(*f(0.040, 0.020), 0.030), '#39434f', b=0.012, g=0.8, sh=0.2)                             # the laser head
        cv.glow(ell(*f(0.052, 0.020), 0.012), '#ff2010', 0.024, 1.4)
        cv.over('#fff0e8', ell(*f(0.052, 0.020), 0.013))
    scope(A[0], A[1], 1)
    scope(B[0], B[1], -1)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 39
@reg
def fb12_star_lift_terminal():
    """a tongue of the Sun runs into a funnel of magnets; behind it the tanks fill up"""
    cv = Canvas(7398)
    cv.fill(rgrad(-0.05, 0.62, 1.05, '#6a1c06', '#05050c', 0.55))
    K.stars(cv, 60, region=lambda x, y: x > 0.45)
    sx, sy, r = -0.115, 0.690, 0.420
    d = np.hypot(XN - sx, YN - sy)
    cv.add('#ff7a14', (np.exp(-np.maximum(d - r, 0) / 0.070) * 0.85).astype(np.float32))
    n = noise(cv.rng, 22, 3)
    n0 = noise(cv.rng, 7, 3)
    q = np.clip(1 - d / r, 0, 1)
    col = C('#ff8a14') * (1 - q ** 0.45)[..., None] + C('#fff0a0') * (q ** 0.45)[..., None]
    col = col * (0.70 + 0.62 * n)[..., None] * (1 - 0.35 * np.clip((n0 - 0.60) * 6, 0, 1))[..., None]
    cv.over(np.clip(col, 0, 1).astype(np.float32), ell(sx, sy, r))
    cv.add('#fff2b0', np.clip(1 - np.abs(d - r + 0.004) / 0.012, 0, 1).astype(np.float32) * 0.7)
    for a0, L, da in ((-80, 0.085, 0.13), (14, 0.075, 0.12)):                 # small prominences
        g_ = lambda k, h: (sx + (r + h) * math.cos(math.radians(a0) + k * da), sy + (r + h) * math.sin(math.radians(a0) + k * da))
        m = line(through([g_(-1.0, -0.01), g_(-1.05, L * 0.5), g_(-0.55, L * 0.95), g_(0.0, L * 1.08), g_(0.55, L * 0.95), g_(1.05, L * 0.5), g_(1.0, -0.01)], 8), 0.018)
        cv.glow(m, '#ff5a10', 0.020, 1.0)
        cv.over('#ffb040', m)
    # --- the funnel: mouth to the Sun, coils of blue light round the cone
    mx, my, ry, rx, nx_ = 0.520, 0.455, 0.262, 0.088, 0.770
    cone = poly([(mx, my - ry), (nx_, my - 0.062), (nx_, my + 0.062), (mx, my + ry)])
    # tanks behind it
    pipe = '#aeb9c6'
    for ty in (0.190, 0.500, 0.800):
        S(cv, tube([(nx_ + 0.010, my), (nx_ + 0.050, my), (nx_ + 0.050, ty), (0.880, ty)], [0.034] * 4), pipe, b=0.012, g=0.8, sh=0.35)
    for ty, c in ((0.190, '#ffb43a'), (0.800, '#7fe0ff'), (0.500, '#ffb43a')):
        S(cv, ell(0.912, ty, 0.132), agrad('#ffffff', '#8795a6', 55), b=0.055, g=1.0, sh=0.45)
        D(cv, ell(0.912, ty, 0.132) * rect(0, ty - 0.020, 1.2, ty + 0.020), c, b=0.008, g=0.6)
        S(cv, rrect(0.880, ty - 0.150, 0.945, ty - 0.122, 0.008), '#5f6b7a', b=0.008, g=0.7, sh=0.2)
    S(cv, cone, vgrad('#eef3f8', '#4d5a6a', my - ry, my + ry), b=0.030, g=0.8, sh=0.5)
    for k in range(5):
        u = 0.10 + 0.20 * k
        x, h = mx + (nx_ - mx) * u, ry + (0.062 - ry) * u
        m = arc(x, my, rx * h / ry, h, -90, 90, 0.030 - 0.010 * u)
        cv.glow(m, '#2f8cff', 0.018, 0.9)
        S(cv, m, '#6fc2ff', b=0.010, g=1.0, sh=0.35, ol=0.5)
    S(cv, tube([(nx_ - 0.004, my - 0.052), (nx_ - 0.004, my + 0.052)], [0.044, 0.044]), '#5f6b7a', b=0.014, g=0.8, sh=0.2)
    S(cv, ell(mx, my, rx, ry), '#f4f8fb', b=0.014, g=1.0, sh=0.4)
    inner = ell(mx, my, rx * 0.80, ry * 0.92)
    cv.over(hgrad('#1a1008', '#ff9a2a', mx - rx, mx + rx), inner)
    # --- the tongue
    base = [(0.140, 0.560), (0.225, 0.375), (0.325, 0.262), (0.425, 0.310), (mx - 0.005, my - 0.020), (mx + 0.075, my + 0.060)]
    into = union((XN < mx - 0.010).astype(np.float32) * (1 - inner), inner)  # behind the far lip it is gone
    fl = lambda k: tube(base, [0.330 * k, 0.190 * k, 0.150 * k, 0.155 * k, 0.150 * k, 0.130 * k])
    cv.glow(fl(0.9) * into, '#ff6a10', 0.050, 0.9)
    for c_, k_ in (('#ff5a0c', 1.0), ('#ff9418', 0.74), ('#ffcf4a', 0.46), ('#fff6cc', 0.22)):
        cv.over(c_, blur(fl(k_), 0.006) * into)
    for o, w in ((-0.066, 0.012), (-0.040, 0.010), (0.040, 0.010), (0.068, 0.012)):                       # threads along the field
        th_ = [(x + o * (0.75 if i < 4 else 0.25), y + o * (0.95 if i > 1 else 0.4)) for i, (x, y) in enumerate(base)]
        cv.over('#ffe9a0', tube(th_, [w, w * 1.2, w, w, w, w * 0.6]) * into * 0.80)
    cv.add('#ff8a20', inner * np.exp(-((XN - mx) ** 2 + (YN - my) ** 2) / 0.030).astype(np.float32) * 0.45)
    for x, y, q in ((0.255, 0.215, 0.012), (0.345, 0.165, 0.009), (0.420, 0.205, 0.010), (0.300, 0.430, 0.010), (0.400, 0.425, 0.012)):
        cv.glow(ell(x, y, q), '#ff8a20', 0.014, 0.9)
        cv.over('#ffe49a', ell(x, y, q))
    # the near lip of the mouth lies in front of the stream
    cv.over('#f8fcff', arc(mx, my, rx * 0.90, ry * 0.96, 95, 262, 0.0105) * 0.0)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 40
def through(pts, n=16):
    """a smooth path through the points"""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, n, endpoint=False)]
    return np.array(out + [p[-2]])


def chain(cv, pts, L, w, col='#b4bcc8'):
    """links along a curve, one from the front, one from the edge"""
    Q = through(pts)
    seg = np.hypot(*np.diff(Q, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = int(s[-1] / (L * 0.74))
    items = []
    for k in range(n + 1):
        u = k * L * 0.74
        x, y = np.interp(u, s, Q[:, 0]), np.interp(u, s, Q[:, 1])
        x2, y2 = np.interp(min(u + 0.01, s[-1]), s, Q[:, 0]), np.interp(min(u + 0.01, s[-1]), s, Q[:, 1])
        x1, y1 = np.interp(max(u - 0.01, 0), s, Q[:, 0]), np.interp(max(u - 0.01, 0), s, Q[:, 1])
        items.append((k, x, y, math.degrees(math.atan2(-(y2 - y1), x2 - x1))))
    for odd in (1, 0):
        for k, x, y, a in items:
            if k % 2 != odd:
                continue
            f = F(x, y, a)
            if k % 2:
                S(cv, tube(P(f, [(-L * 0.42, 0), (L * 0.42, 0)]), [w * 1.15, w * 1.15]), darken(col, 0.15), b=w * 0.4, g=0.9, sh=0.35)
            else:
                m = sub(tube(P(f, [(-L * 0.27, 0), (L * 0.27, 0)]), [L * 0.66, L * 0.66]), tube(P(f, [(-L * 0.24, 0), (L * 0.24, 0)]), [L * 0.66 - 2 * w, L * 0.66 - 2 * w]))
                S(cv, m, col, b=w * 0.4, g=0.9, sh=0.40)


@reg
def fb12_jovian_bonded_warehouse():
    """rows of round tanks striped like Jupiter, chained up behind a heavy brass padlock"""
    cv = Canvas(7399)
    cv.fill(rgrad(0.5, 0.25, 0.95, '#5a3a24', '#080506', 0.8))
    K.stars(cv, 35, region=lambda x, y: y < 0.20)
    S(cv, rect(-0.2, 0.345, 1.2, 1.2), vgrad('#6b5140', '#22160f', 0.345, 0.95), b=0.006, g=0.2, sh=0.0)
    cv.over('#ffc070', rect(-0.2, 0.345, 1.2, 0.352) * 0.5)
    bands = [(-1.02, -0.80, '#b98a68'), (-0.72, -0.56, '#a8623a'), (-0.42, -0.14, '#c4703c'), (0.10, 0.36, '#b8602e'), (0.50, 0.62, '#cf9a6c'), (0.72, 1.02, '#a87452')]

    def tank(x, y, r, seed):
        gy = y + 1.42 * r                                                    # the ground it stands on
        cv.mul(blur(ell(x + 0.10 * r, gy, 1.15 * r, 0.20 * r), 0.05 * r), 0.65)
        leg = lambda u, y0, c, q: S(cv, tube([(x + u * r, y0), (x + u * r, gy)], [0.125 * r, 0.125 * r]), c, b=0.04 * r, g=0.8, sh=q)
        for u in (-0.55, 0.55):
            leg(u, y + 0.5 * r, '#6a7584', 0.2)
        rng = KP._rng(cv, seed)
        dx, dy, dz, lam = ball(x, y, r, 0.16, 1.05)
        n, n2 = noise(rng, 10, 3), noise(rng, 30, 2)
        lon = np.arctan2(dx, np.maximum(dz, 0.02))
        yy = dy + 0.10 * dx * dx + 0.085 * (n - 0.5) + 0.020 * np.sin(9 * lon + 6 * n)
        col = np.broadcast_to(C('#ffe6c0'), XN.shape + (3,)).copy()
        for a, b, c in bands:
            t = np.clip(np.minimum(yy - a, b - yy) / 0.035 + 0.5, 0, 1)[..., None]
            col = col * (1 - t) + C(c) * t
        col = col * (0.90 + 0.22 * n2)[..., None]
        sp = np.hypot((lon - 0.42) / 0.30, (yy - 0.235) / 0.135)
        k = np.clip((1 - sp) * 6, 0, 1)[..., None]
        col = col * (1 - k) + C('#d8401e') * k
        k = (np.clip(1 - np.abs(sp - 1.05) / 0.22, 0, 1) * 0.8)[..., None]
        col = col * (1 - k) + C('#fff2dc') * k
        S(cv, ell(x, y, r), np.clip(col * lam, 0, 1).astype(np.float32), b=0.0, g=0, sh=0.55, ol=0.7, grad=0)
        cv.add('#fff4e0', rot(ell(x - 0.36 * r, y - 0.44 * r, 0.20 * r, 0.11 * r, soft=2), 38, x - 0.36 * r, y - 0.44 * r) * 0.55)
        S(cv, arc(x, y + 0.02 * r, 1.02 * r, 0.15 * r, 0, 180, 0.070 * r), '#dfe6ee', b=0.02 * r, g=0.8, sh=0.30)     # girdle
        leg(-1.00, y, '#e2e8ef', 0.35)
        leg(1.00, y, '#b4bfcc', 0.35)
        S(cv, rrect(x - 0.30 * r, y - 1.09 * r, x + 0.30 * r, y - 0.96 * r, 0.03 * r), '#dfe6ee', b=0.03 * r, g=0.7, sh=0.25)
        for u in (-0.25, 0.25):
            S(cv, line([(x + u * r, y - 1.05 * r), (x + u * r, y - 1.24 * r)], 0.05 * r), '#dfe6ee', b=0.01 * r, g=0.5, sh=0.1)
        S(cv, line([(x - 0.28 * r, y - 1.23 * r), (x + 0.28 * r, y - 1.23 * r)], 0.055 * r), '#dfe6ee', b=0.01 * r, g=0.5, sh=0.1)
    for x in (0.105, 0.365, 0.625, 0.885):
        tank(x, 0.205, 0.115, int(x * 100))
    cv.mul(rect(-0.2, -0.2, 1.2, 1.2), 0.20)
    for x in (0.155, 0.500, 0.845):
        tank(x, 0.480, 0.158, 7 + int(x * 100))
    # --- chain and lock
    lx, ly = 0.500, 0.735
    chain(cv, [(-0.06, 0.615), (0.10, 0.690), (0.26, 0.715), (0.40, 0.655)], 0.095, 0.021)
    chain(cv, [(1.06, 0.615), (0.90, 0.690), (0.74, 0.715), (0.60, 0.655)], 0.095, 0.021)
    S(cv, tube([(lx - 0.098, ly - 0.02), (lx - 0.098, ly - 0.150), (lx - 0.060, ly - 0.232), (lx, ly - 0.258), (lx + 0.060, ly - 0.232), (lx + 0.098, ly - 0.150), (lx + 0.098, ly - 0.02)], [0.054] * 7), '#d6dde6', b=0.020, g=1.0, sh=0.55)
    body = smooth([(lx - 0.170, ly - 0.040), (lx - 0.120, ly - 0.062), (lx, ly - 0.066), (lx + 0.120, ly - 0.062), (lx + 0.170, ly - 0.040), (lx + 0.178, ly + 0.060), (lx + 0.150, ly + 0.150), (lx + 0.070, ly + 0.186), (lx, ly + 0.194), (lx - 0.070, ly + 0.186), (lx - 0.150, ly + 0.150), (lx - 0.178, ly + 0.060)])
    S(cv, body, agrad('#ffe28a', '#a86a0c', 55), b=0.040, g=1.0, sh=0.65)
    D(cv, sub(ell(lx, ly + 0.060, 0.118, 0.098), ell(lx, ly + 0.060, 0.104, 0.085)), '#8a5408', b=0.006, g=0.5, depth=-0.8)
    for u, v in ((-0.132, -0.026), (0.132, -0.026), (-0.118, 0.142), (0.118, 0.142)):
        S(cv, ell(lx + u, ly + v, 0.0135), '#fff0b0', b=0.006, g=0.9, sh=0.3)
    S(cv, ell(lx, ly + 0.058, 0.066, 0.070), '#e8b83c', b=0.012, g=0.9, sh=0.3)
    S(cv, union(ell(lx, ly + 0.040, 0.026), poly([(lx - 0.013, ly + 0.045), (lx + 0.013, ly + 0.045), (lx + 0.024, ly + 0.108), (lx - 0.024, ly + 0.108)])), '#160d04', b=0.006, g=0.1, sh=0, ol=0.5)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- 41
def pencil_hand(cv, x, y, s, skin='#d99a6c', sleeve='#e9eef4', coat='#2f4a86', pencil='#ffc21e', ang=0.0):
    """a right hand with a pencil; its point is at (x, y), the arm comes from the lower right; s = size"""
    f = F(x, y, ang, s)
    w = lambda *q: [k * s for k in q]
    S(cv, tube(P(f, [(0.70, 0.30), (1.45, 0.86)]), w(0.40, 0.56)), coat, b=0.09 * s, g=0.2, sh=0.45)
    S(cv, tube(P(f, [(0.60, 0.225), (0.74, 0.33)]), w(0.33, 0.35)), sleeve, b=0.05 * s, g=0.2, sh=0.25)
    for p_, q in (([(0.50, 0.30), (0.30, 0.345), (0.20, 0.265)], (0.135, 0.125, 0.105)), ([(0.48, 0.22), (0.24, 0.245), (0.135, 0.165)], (0.145, 0.135, 0.110)), ([(0.46, 0.12), (0.22, 0.135), (0.085, 0.040)], (0.150, 0.140, 0.110))):
        S(cv, tube(P(f, p_), w(*q)), skin, b=0.05 * s, g=0.25, sh=0.35, ol=0.65)
    S(cv, smooth(P(f, [(0.36, -0.06), (0.54, -0.10), (0.70, 0.06), (0.74, 0.26), (0.62, 0.37), (0.46, 0.34), (0.36, 0.20)])), skin, b=0.08 * s, g=0.25, sh=0.25, ol=0.5)
    # the pencil
    e = lambda t, k=0.0: (0.560 * t + 0.80 * k, -0.830 * t + 0.56 * k)
    S(cv, poly(P(f, [e(0.12, -0.045), e(1.02, -0.045), e(1.02, 0.045), e(0.12, 0.045)])), pencil, b=0.025 * s, g=0.6, sh=0.4)
    cv.mul(poly(P(f, [e(0.14, 0.014), e(1.0, 0.014), e(1.0, 0.045), e(0.14, 0.045)])), 0.25)
    S(cv, poly(P(f, [e(1.00, -0.047), e(1.07, -0.047), e(1.07, 0.047), e(1.00, 0.047)])), '#dfe6ee', b=0.012 * s, g=0.8, sh=0.1)
    S(cv, tube(P(f, [e(1.06), e(1.13)]), w(0.094, 0.094)), '#f07a8a', b=0.03 * s, g=0.3, sh=0.2)
    S(cv, poly(P(f, [e(0.0), e(0.14, -0.045), e(0.14, 0.045)])), '#f2d8a8', b=0.010 * s, g=0.2, sh=0.2)
    cv.over('#1a1614', poly(P(f, [e(-0.005), e(0.052, -0.017), e(0.052, 0.017)])))
    # thumb below, forefinger above
    S(cv, tube(P(f, [(0.58, 0.05), (0.38, 0.035), (0.215, -0.075)]), w(0.185, 0.155, 0.120)), skin, b=0.06 * s, g=0.25, sh=0.35, ol=0.65)
    cv.over(lighten(skin, 0.45), rot(ell(*f(0.225, -0.085), 0.030 * s, 0.022 * s), 35, *f(0.225, -0.085)) * 0.7)
    S(cv, tube(P(f, [(0.56, -0.06), (0.44, -0.275), (0.225, -0.215)]), w(0.170, 0.150, 0.110)), skin, b=0.06 * s, g=0.25, sh=0.35, ol=0.65)
    cv.over(lighten(skin, 0.45), rot(ell(*f(0.235, -0.240), 0.030 * s, 0.018 * s), -12, *f(0.235, -0.240)) * 0.7)
    return f


@reg
def fb12_ephemeris_observatory():
    """the golden sun of a brass orrery has moved from its old place; a pencil draws the orbit anew"""
    cv = Canvas(7400)
    cv.fill(rgrad(0.45, 0.40, 0.85, '#25479c', '#070e28', 0.85))
    K.stars(cv, 60)
    ox, oy, k = 0.430, 0.440, 0.56
    brass = '#e6b24a'
    # --- foot and column
    S(cv, ell(ox, 0.930, 0.205, 0.045), brass, b=0.016, g=0.9, sh=0.5)
    S(cv, ell(ox, 0.900, 0.140, 0.032), brass, b=0.014, g=0.9, sh=0.3)
    S(cv, tube([(ox, 0.900), (ox, 0.800), (ox, 0.720), (ox, 0.460)], [0.100, 0.045, 0.060, 0.036]), brass, b=0.014, g=1.0, sh=0.4)
    S(cv, ell(ox, 0.735, 0.046), brass, b=0.018, g=1.0, sh=0.2)
    # --- rings: far halves, sun, near halves
    rs = (0.158, 0.262, 0.372)
    pt = lambda r, a: (ox + r * math.cos(math.radians(a)), oy + r * k * math.sin(math.radians(a)))
    def half(a0, a1, sh):
        for r in rs:
            S(cv, arc(ox, oy, r, r * k, a0, a1, 0.0165), brass, b=0.006, g=0.9, sh=sh, ol=0.55)
    half(180, 360, 0.25)
    K.planet(cv, *pt(rs[2], 236), 0.046, 'jupiter')
    K.planet(cv, *pt(rs[1], 312), 0.032, 'mars')
    # the old place of the sun
    for a in range(0, 360, 24):
        u = math.radians(a)
        cv.over('#ffffff', ell(ox - 0.034 + 0.084 * math.cos(u), oy + 0.012 + 0.084 * math.sin(u), 0.0098))
    x, y, r = ox + 0.098, oy - 0.072, 0.088
    cv.glow(ell(x, y, r), '#ffb020', 0.075, 1.1)
    for a in range(0, 360, 30):                                              # a sun with rays, as clockmakers cut it
        u = math.radians(a + 8)
        q = 0.142 if a % 60 else 0.158
        S(cv, poly([(x + r * 0.9 * math.cos(u - 0.16), y + r * 0.9 * math.sin(u - 0.16)), (x + q * math.cos(u), y + q * math.sin(u)), (x + r * 0.9 * math.cos(u + 0.16), y + r * 0.9 * math.sin(u + 0.16))]), '#ffc63a', b=0.005, g=0.9, sh=0.2, ol=0.5)
    S(cv, ell(x, y, r), rgrad(x - 0.028, y - 0.034, 0.150, '#fff6b8', '#f09a10', 0.9), b=0.040, g=1.0, sh=0.35)
    half(0, 180, 0.40)
    K.planet(cv, *pt(rs[0], 62), 0.028, 'venus')
    K.planet(cv, *pt(rs[1], 152), 0.038, 'earth')
    K.planet(cv, *pt(rs[2], 118), 0.044, 'saturn')
    # --- the corrected orbit, just being drawn
    tip = (0.640, 0.700)
    new = [(0.085, 0.300), (0.070, 0.430), (0.115, 0.570), (0.230, 0.675), (0.390, 0.728), (0.530, 0.728), tip]
    m = tube(new, [0.004, 0.013, 0.017, 0.019, 0.019, 0.019, 0.016])
    cv.glow(m, '#8fd0ff', 0.016, 0.9)
    cv.over('#ffffff', m)
    pencil_hand(cv, tip[0], tip[1], 0.345)
    return fin(cv, 'steel')


# === END ===
