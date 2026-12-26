"""FutureBuildings icons, list e: institutions of the space habitats, Mercury, the asteroid belt, the Kuiper belt and deep space."""
import math
import numpy as np
import cv2
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP
from icons_r9_port import ghost, win_space

ICONS = {}
TB = KP.tube
CM = KP.curve_m


def reg(f):
    ICONS[f.__name__] = f
    return f


# =================================================================================================== helpers
def S(cv, m, col, bv=0.02, gl=0.4, sh=0.3, ol=0.5, **k):
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=sh, outline=ol, **k)


def XY(cx, cy, ang=0.0, s=1.0, flip=1):
    """local (u, v) -> picture; u runs along ang (degrees, counter-clockwise from +x), v to the right of it (down for ang 0); flip mirrors v"""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + s * (u * ca + flip * v * sa), cy + s * (-u * sa + flip * v * ca))


def L(f, pts):
    return [f(u, v) for u, v in pts]


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def quadpt(q, u, v):
    """point (u, v) of the flat quad q = [upper left, upper right, lower right, lower left]"""
    return lerp(lerp(q[0], q[1], u), lerp(q[3], q[2], u), v)


def seg(p, q, w, soft=0.6):
    return line([p, q], w, soft, round_caps=False)


def many(ms):
    out = Z()
    for m in ms:
        np.maximum(out, m, out=out)
    return out


def ray(cv, pts, col, w=0.012, core='#ffffff', k=1.0, g=None):
    """a line of light: a wide glow, a coloured body, a white core"""
    m = line(pts, w, 1.0)
    cv.glow(m, col, g or w * 1.8, 1.0 * k)
    cv.over(col, m * min(1.0, 0.85 * k))
    cv.over(core, line(pts, w * 0.45, 0.8) * min(1.0, 0.95 * k))


def spark(cv, x, y, r, col='#ffffff', k=1.0, ang=0.0, halo=None):
    """a four-pointed glint"""
    m = union(ell(x, y, r, r * 0.11, 0.8), ell(x, y, r * 0.11, r, 0.8), ell(x, y, r * 0.22))
    if ang:
        m = rot(m, ang, x, y)
    cv.glow(ell(x, y, r * 0.35), halo or col, r * 0.5, 1.1 * k)
    cv.add(col, m * k)


def layer(cv, fn):
    """what fn() paints, as (colour, alpha): painted once on black and once on white"""
    keep, st = cv.img, cv.rng.bit_generator.state
    cv.img = np.zeros_like(keep)
    fn()
    b = cv.img
    cv.rng.bit_generator.state = st
    cv.img = np.ones_like(keep)
    fn()
    w = cv.img
    cv.img = keep
    a = np.clip(1 - (w - b).mean(2), 0, 1)
    return np.clip(b / np.maximum(a, 1e-3)[..., None], 0, 1).astype(np.float32), a.astype(np.float32)


def warp(img, src, dst):
    """picture or mask: the quad src goes to the quad dst (perspective)"""
    q = lambda P: np.float32([(_P.X0 + x * U, y * U) for x, y in P])
    return cv2.warpPerspective(img, cv2.getPerspectiveTransform(q(src), q(dst)), (_P.W, _P.H), flags=cv2.INTER_LINEAR)


def turn(img, ang, cx, cy, k=1.0, dx=0.0, dy=0.0):
    """picture or mask turned counter-clockwise about (cx, cy), scaled by k and moved"""
    M = cv2.getRotationMatrix2D((_P.X0 + cx * U, cy * U), ang, k)
    M[0, 2] += dx * U
    M[1, 2] += dy * U
    return cv2.warpAffine(img, M, (_P.W, _P.H), flags=cv2.INTER_LINEAR)


def within(cv, m, fn):
    """fn() paints only inside the mask m"""
    b = cv.img.copy()
    fn()
    a = m[..., None]
    cv.img = (b * (1 - a) + cv.img * a).astype(np.float32)


def lumin(c):
    return c[..., 0] * 0.30 + c[..., 1] * 0.59 + c[..., 2] * 0.11


def of_light(cv, fn, lo='#0a4a9a', hi='#e8fbff', a=0.92, glow='#4ab8ff', gk=0.9, gs=0.022, gam=0.8, scan=0.0):
    """what fn() paints becomes a figure of light"""
    c, al = layer(cv, fn)
    t = np.clip(lumin(c) * 1.15, 0, 1)[..., None] ** gam
    q = C(lo) * (1 - t) + C(hi) * t
    core = np.clip((al - 0.35) / 0.4, 0, 1)
    cv.glow(core, glow, gs, gk)
    if scan:
        core = core * (1 - scan * (0.5 + 0.5 * np.sin(YN * 2 * math.pi / 0.026)))
    cv.over(q.astype(np.float32), (core * a).astype(np.float32))


def kid(cv, x, base, s, shirt, legs, hairc, skin='#d8a078', arms=None, feet=None, front=False, kind='hair', d=1, mood=1, shoe='#2a2430', over=(0, 0), hd=(0.0, 0.0), ol=0.5,
        sh=0.3, bunches=None, skirt=None):
    """A child of height s from behind (or from the front): big head, short legs.  arms = [left, right], each (elbow, hand) in units of s from the feet, v up;
    feet = [left, right], each (knee, foot); over: this arm lies in front of the body."""
    P = lambda u, v: (x + u * s, base - v * s)
    ow = max(0.003, 0.013 * s)
    feet = feet or [((-0.070, 0.22), (-0.072, 0.045)), ((0.070, 0.22), (0.072, 0.045))]
    arms = arms or [((-0.180, 0.55), (-0.185, 0.43)), ((0.180, 0.55), (0.185, 0.43))]
    for g, (k, f) in zip((-1, 1), feet):
        S(cv, TB([P(g * 0.062, 0.40), P(*k), P(*f)], [0.135 * s, 0.110 * s, 0.085 * s]), legs, 0.035 * s, 0.12, sh * 0.6, ol, ow=ow)
        fx, fy = P(*f)
        S(cv, ell(fx + g * 0.012 * s, fy + 0.016 * s, 0.062 * s, 0.036 * s), shoe, 0.018 * s, 0.4, sh * 0.5, ol, ow=ow)

    def arm(i):
        g = (-1, 1)[i]
        pts = [P(g * 0.108, 0.672)] + [P(*q) for q in arms[i]]
        S(cv, ell(pts[-1][0], pts[-1][1], 0.043 * s), skin, 0.018 * s, 0.2, 0.0, ol, ow=ow)
        S(cv, TB(pts, [0.100 * s, 0.088 * s, 0.070 * s]), shirt, 0.028 * s, 0.15, sh * 0.5, ol, ow=ow)
    for i in (0, 1):
        if not over[i]:
            arm(i)
    half = [(0.0, 0.745), (0.060, 0.740), (0.128, 0.700), (0.140, 0.61), (0.128, 0.50), (0.135, 0.385), (0.0, 0.365)]
    if skirt is not None:
        q = [(0.0, 0.52), (0.115, 0.50), (0.165, 0.36), (0.205, 0.235), (0.10, 0.215), (0.0, 0.225)]
        S(cv, CM([P(u, v) for u, v in q] + [P(-u, v) for u, v in reversed(q[1:-1])]), skirt, 0.03 * s, 0.15, sh * 0.5, ol, ow=ow)
    m = CM([P(u, v) for u, v in half] + [P(-u, v) for u, v in reversed(half[1:-1])])
    S(cv, m, shirt, 0.045 * s, 0.15, sh * 0.5, ol, ow=ow)
    hr = 0.122 * s
    hx, hy = P(0.0 + hd[0], 0.868 + hd[1])
    if bunches is not None:
        for g in (-1, 1):
            S(cv, TB([(hx + g * hr * 0.85, hy - hr * 0.30), (hx + g * hr * 1.55, hy + hr * 0.10), (hx + g * hr * 1.60, hy + hr * 0.85)], [hr * 0.35, hr * 0.62, hr * 0.22]), hairc, hr * 0.25, 0.3, sh * 0.4, ol, ow=ow)
            S(cv, ell(hx + g * hr * 1.05, hy - hr * 0.18, hr * 0.20), bunches, hr * 0.1, 0.4, 0, ol, ow=ow)
    KP.bust(cv, x, base - 0.725 * s, 0.30 * s, 0.13 * s, hx, hy, hr, shirt, skin, hairc, kind, None, None, None, front, sh, ol, d, mood, body=False)
    for i in (0, 1):
        if over[i]:
            arm(i)
    return hx, hy, hr


def fingers(cv, f, skin, between=None, ow=0.006, sh=0.18, thumb=True, k=1.0):
    """A hand that pinches something: f = XY(wrist, direction, size); u = 1 at the tip of the index finger, thumb towards +v.  between() paints the thing held."""
    S(cv, TB(L(f, [(-0.10, 0.0), (0.22, 0.0), (0.50, 0.02)]), [0.34 * k, 0.46 * k, 0.42 * k]), skin, 0.13 * k, 0.2, sh, 0.5, ow=ow)
    for p, w in (([(0.40, 0.19), (0.60, 0.27), (0.70, 0.36)], (0.14, 0.13, 0.10)), ([(0.45, 0.09), (0.68, 0.15), (0.82, 0.27)], (0.155, 0.145, 0.11)),
                 ([(0.48, -0.03), (0.76, -0.02), (0.93, 0.13)], (0.16, 0.15, 0.115)), ([(0.46, -0.14), (0.74, -0.17), (0.98, 0.0)], (0.16, 0.15, 0.115))):
        S(cv, TB(L(f, p), [q * k for q in w]), skin, 0.05 * k, 0.22, sh, 0.5, ow=ow)
    if between:
        between()
    if thumb:
        S(cv, TB(L(f, [(0.10, 0.12), (0.40, 0.30), (0.78, 0.17)]), [0.22 * k, 0.18 * k, 0.125 * k]), skin, 0.06 * k, 0.22, sh, 0.5, ow=ow)


def spring(cv, p0, p1, n=5, w=0.028, lw=0.013, col='#dfe8f0', dark='#5a6876'):
    """a steel coil between two points: far strands dark, near strands bright"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    nx, ny = -uy, ux
    e = 0.10 * d
    pt = lambda a, o: (p0[0] + ux * a + nx * o, p0[1] + uy * a + ny * o)
    S(cv, union(seg(p0, pt(e, 0), lw), seg(pt(d - e, 0), p1, lw)), col, lw * 0.4, 0.6, 0.2, 0.5, ow=0.005)
    q = (d - 2 * e) / n
    f, b = Z(), Z()
    N = 14
    for i in range(n * N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
        A = pt(e + q * i / N - 0.18 * q * math.cos(a0) + 0.18 * q, w * math.sin(a0))
        B = pt(e + q * (i + 1) / N - 0.18 * q * math.cos(a1) + 0.18 * q, w * math.sin(a1))
        m = line([A, B], lw)
        if math.cos((a0 + a1) / 2) < 0:
            b = np.maximum(b, m)
        else:
            f = np.maximum(f, m)
    S(cv, b, dark, lw * 0.4, 0.3, 0.15, 0.5, ow=0.005)
    S(cv, f, col, lw * 0.4, 0.8, 0.2, 0.5, ow=0.005)


def cross_m(x, y, r, w, ang=0.0):
    m = union(rect(x - w / 2, y - r, x + w / 2, y + r), rect(x - r, y - w / 2, x + r, y + w / 2))
    return rot(m, ang, x, y) if ang else m


# =================================================================================================== batch 1: habitat institutions
@reg
def fb6_viewport_media_wall():
    """a dark corridor whose whole left wall is the sea at dawn; a child touches the water"""
    cv = Canvas(7243)
    vx, vy = 0.82, 0.47
    # --- the picture of the sea, painted flat, horizon at half height
    cv.fill(vgrad('#2a55ae', '#ffa45c', 0.02, 0.47))
    cv.over('#ff6f68', np.clip(1 - abs(YN - 0.33) / 0.13, 0, 1) * 0.50)
    cv.over('#ffe08a', np.clip(1 - abs(YN - 0.49) / 0.10, 0, 1) * 0.85)
    for x, y, rx, ry in ((0.16, 0.20, 0.13, 0.035), (0.25, 0.165, 0.09, 0.04), (0.34, 0.215, 0.10, 0.026), (0.78, 0.17, 0.13, 0.034), (0.70, 0.205, 0.10, 0.024), (0.05, 0.33, 0.10, 0.018), (0.88, 0.34, 0.10, 0.018)):
        cv.over(vgrad('#ffe6c0', '#e0708a', y - ry, y + ry), blur(ell(x, y, rx, ry), 0.007) * 0.85)
    sx = 0.335
    cv.glow(ell(sx, 0.44, 0.075, 0.17), '#fff0a8', 0.05, 1.3)
    cv.over('#fffef2', ell(sx, 0.44, 0.066, 0.155))
    cv.over(vgrad('#ff9a5c', '#0c3a78', 0.50, 0.86), rect(-0.1, 0.50, 1.1, 1.1))
    n = noise(cv.rng, 20, 2)
    yy = np.clip((YN - 0.50) / 0.5, 0, 1)
    st = np.clip(np.sin(yy ** 0.55 * 50 + n * 6) * 2.2 - 1.0, 0, 1) * (YN > 0.505)
    cv.add('#8fd8ff', st * 0.28 * np.clip(yy * 2.0, 0.2, 1))
    way = np.clip(1 - abs(XN - sx) / (0.050 + 0.13 * yy), 0, 1) * (YN > 0.505)
    cv.add('#ffe9a0', np.clip(way * 1.5, 0, 1) * np.clip(0.45 + np.sin(yy ** 0.6 * 62 + n * 9) * 0.9, 0, 1) * (1.0 - 0.45 * yy))
    for x in (0.115, 0.23, 0.46, 0.72):                                       # the seams of the panels
        cv.mul(rect(x - 0.003 - 0.004 * x, 0, x + 0.003 + 0.004 * x, 1), 0.45)
    flat = cv.img
    k1 = 0.1477
    wq = [(-0.06, vy - 0.50), (vx - 0.88 * k1, vy - 0.50 * k1), (vx - 0.88 * k1, vy + 0.50 * k1), (-0.06, vy + 0.50)]
    sea = warp(flat, [(0, 0), (1, 0), (1, 1), (0, 1)], wq)
    wm = poly(wq)
    # --- the corridor
    cv.img = np.zeros_like(flat)
    cv.fill('#0c1019')
    rr = lambda q, s: (vx + q * s, vy)                                        # helper for the right wall
    xr = 0.36
    R1 = [(vx + xr * k1, vy - 0.5 * k1), (vx + xr, vy - 0.5), (vx + xr, vy + 0.5), (vx + xr * k1, vy + 0.5 * k1)]
    flo = poly([(-0.06, vy + 0.5), (vx - 0.88 * k1, vy + 0.5 * k1), (vx + xr * k1, vy + 0.5 * k1), (vx + xr, vy + 0.5), (vx + xr, 1.2), (-0.06, 1.2)])
    cei = poly([(-0.06, vy - 0.5), (vx - 0.88 * k1, vy - 0.5 * k1), (vx + xr * k1, vy - 0.5 * k1), (vx + xr, vy - 0.5), (vx + xr, -0.2), (-0.06, -0.2)])
    cv.over(vgrad('#2a3448', '#10151f', vy, 1.0), flo)
    cv.over(vgrad('#131a28', '#27314a', 0.0, vy), cei)
    cv.over(hgrad('#232c40', '#3a465e', vx, 1.0), poly(R1))
    d = (YN - vy) / 0.5                                                       # light of the wall on floor and ceiling
    off = XN - (vx - 0.88 * np.clip(d, 0.001, 9))
    cv.add('#ff9a5a', flo * np.exp(-np.clip(off, 0, 9) / (0.10 + 0.30 * np.clip(d, 0, 1))) * 0.75)
    off = XN - (vx - 0.88 * np.clip(-d, 0.001, 9))
    cv.add('#4a78c8', cei * np.exp(-np.clip(off, 0, 9) / 0.22) * 0.55)
    for q in (-0.50, -0.18, 0.14):                                            # joints of the floor and the ceiling
        cv.mul(line([(vx + q * k1, vy + 0.5 * k1), (vx + q * 1.4, vy + 0.7)], 0.006) * flo, 0.45)
        cv.mul(line([(vx + q * k1, vy - 0.5 * k1), (vx + q * 1.4, vy - 0.7)], 0.006) * cei, 0.45)
    for s in (0.24, 0.38, 0.60):
        cv.mul(rect(vx + xr * s - 0.004 * s * 2, 0, vx + xr * s + 0.004 * s * 2, 1) * poly(R1), 0.5)
    end = poly([(vx - 0.88 * k1, vy - 0.5 * k1), (vx + xr * k1, vy - 0.5 * k1), (vx + xr * k1, vy + 0.5 * k1), (vx - 0.88 * k1, vy + 0.5 * k1)])
    cv.over('#1c2434', end)
    dr = rrect(vx - 0.075, vy - 0.050, vx + 0.015, vy + 0.5 * k1, 0.012)
    cv.glow(dr, '#7fd0ff', 0.03, 0.8)
    cv.over(vgrad('#eafaff', '#8fc8e8', vy - 0.05, vy + 0.07), dr)
    cv.img = (cv.img * (1 - wm[..., None]) + sea * wm[..., None]).astype(np.float32)
    S(cv, seg(wq[0], wq[1], 0.016), '#54617a', 0.005, 0.7, 0, 0.5, ow=0.006)
    S(cv, seg(wq[3], wq[2], 0.020), '#6a7690', 0.006, 0.8, 0.2, 0.5, ow=0.006)
    S(cv, seg(wq[1], wq[2], 0.012), '#54617a', 0.004, 0.6, 0, 0.5, ow=0.006)
    # --- the child, and the rings its hand makes in the light
    hx, hy = 0.142, 0.530
    for q, a in ((0.050, 0.95), (0.092, 0.65), (0.138, 0.38)):
        cv.add('#ffffff', ring(hx - 0.004, hy, q * 0.62, q, 0.011) * wm * a)
    cv.glow(ell(hx, hy, 0.03), '#ffffff', 0.03, 0.9)
    x, b, s = 0.300, 0.905, 0.52
    u = lambda px, py: ((px - x) / s, (b - py) / s)
    kid(cv, x, b, s, '#d8342e', '#27355e', '#2c1a12', '#dca47c', arms=[(u(0.205, 0.560), u(hx + 0.008, hy)), ((0.185, 0.555), (0.200, 0.425))], bunches='#ffd050')
    tx, ty = x + 0.205 * s, b - 0.37 * s                                      # a toy rabbit hangs from the other hand
    S(cv, union(ell(tx, ty + 0.012, 0.024, 0.030), ell(tx, ty + 0.055, 0.028, 0.034), TB([(tx - 0.010, ty - 0.012), (tx - 0.016, ty - 0.050)], [0.014, 0.016]), TB([(tx + 0.010, ty - 0.012), (tx + 0.018, ty - 0.048)], [0.014, 0.016]),
                TB([(tx - 0.014, ty + 0.08), (tx - 0.020, ty + 0.108)], [0.018, 0.018]), TB([(tx + 0.014, ty + 0.08), (tx + 0.022, ty + 0.106)], [0.018, 0.018])), '#f0e6d6', 0.012, 0.15, 0.25, 0.5, ow=0.006)
    return fin(cv, 'steel')


@reg
def fb6_habitat_quantum_annex():
    """a dark cube full of cyan points, hung on eight soft springs in a black frame"""
    cv = Canvas(7244)
    cv.fill(rgrad(0.5, 0.5, 0.60, '#1597ae', '#032130', 0.75))
    cv.over('#021018', sub(rect(0, 0, 1, 1), rrect(0.02, 0.02, 0.98, 0.98, 0.02)))
    fr = sub(rect(-0.1, -0.1, 1.1, 1.1), rrect(0.125, 0.125, 0.875, 0.875, 0.075))
    a, c = 0.205, (0.5, 0.505)
    V = [(c[0] + a * math.cos(math.radians(-90 + 60 * k)), c[1] + a * math.sin(math.radians(-90 + 60 * k))) for k in range(6)]      # top, right up, right down, bottom, left down, left up
    ends = [((0.5, 0.115), V[0]), ((0.5, 0.885), V[3]), ((0.135, 0.135), V[5]), ((0.865, 0.135), V[1]), ((0.135, 0.865), V[4]), ((0.865, 0.865), V[2]),
            ((0.115, 0.505), (V[5][0], c[1])), ((0.885, 0.505), (V[1][0], c[1]))]
    for p, q in ends:
        spring(cv, p, q, 4 if abs(p[0] - q[0]) + abs(p[1] - q[1]) < 0.22 else 5, 0.032, 0.013)
    S(cv, fr, agrad('#39424f', '#0a0c11', 55), 0.022, 0.8, 0.5, 0.7)
    for p, q in ends:
        S(cv, ell(p[0], p[1], 0.026), '#8a97a6', 0.010, 0.8, 0.2, 0.6, ow=0.006)
        cv.over('#1a2028', ell(p[0], p[1], 0.009))
    # --- the cube: smoked glass, and the lattice inside
    hexm = poly(V)
    cv.mul(blur(shift(hexm, 0.012, 0.022), 0.02), 0.6)
    top, left, right = poly([V[5], V[0], V[1], c]), poly([V[5], c, V[3], V[4]]), poly([c, V[1], V[2], V[3]])
    cv.over('#0e4354', top)
    cv.over('#07222e', left)
    cv.over('#04151e', right)
    cv.add('#0fb8d8', blur(ell(c[0], c[1], 0.10), 0.05) * hexm * 0.75)
    ex, ey, ez = (0.866 * a, 0.5 * a), (-0.866 * a, 0.5 * a), (0.0, -a)
    pt = {}
    n = 3
    for i in range(n):
        for j in range(n):
            for k in range(n):
                x, y, z = [(-1 + 2 * q / (n - 1)) * 0.34 for q in (i, j, k)]
                dep = (x + y + z) / 1.02                                      # +1 = nearest corner
                s = 0.90 + 0.17 * dep
                pt[i, j, k] = (c[0] + s * (x * ex[0] + y * ey[0] + z * ez[0]) * 1.22, c[1] + s * (x * ex[1] + y * ey[1] + z * ez[1]) * 1.22, dep)
    bond = Z()
    for (i, j, k), p in pt.items():
        for q in ((i + 1, j, k), (i, j + 1, k), (i, j, k + 1)):
            if q in pt:
                bond = np.maximum(bond, line([p[:2], pt[q][:2]], 0.0075, 0.8) * (0.50 + 0.25 * p[2]))
    cv.add('#38d8f4', bond * 0.75)
    for key, (x, y, dep) in sorted(pt.items(), key=lambda q: q[1][2]):
        r = 0.0150 + 0.0060 * dep
        cv.glow(ell(x, y, r), '#18d8ff', 0.022, 0.95)
        cv.over(mix('#28c8ec', '#eaffff', 0.5 + 0.5 * dep), ell(x, y, r))
    cv.over('#ffffff', ell(c[0], c[1], 0.016))
    edge = many([line([V[q], V[(q + 1) % 6]], 0.009) for q in range(6)] + [line([c, V[q]], 0.008) for q in (1, 3, 5)])
    cv.over('#7ff0ff', edge * 0.85)
    cv.add('#d8ffff', poly([lerp(V[5], V[0], 0.10), lerp(V[5], V[0], 0.42), lerp(lerp(V[5], V[0], 0.42), c, 0.8), lerp(lerp(V[5], V[0], 0.10), c, 0.8)]) * 0.16)
    return fin(cv, 'steel')


@reg
def fb6_pressurized_trauma_ring():
    """a white wheel station with a red cross on its hub; an ambulance craft comes in"""
    cv = Canvas(7245)
    K.space(cv, '#0c2348', neb='#1d5a86', nstars=60)
    cx, cy, rx, ry = 0.555, 0.415, 0.325, 0.300
    # --- spokes, ring, windows
    for a in (45, 135, 225, 315):
        q = math.radians(a)
        e = (cx + rx * math.cos(q), cy + ry * math.sin(q))
        S(cv, seg((cx, cy), e, 0.052), '#c9d3df', 0.020, 0.6, 0.35, 0.55)
        S(cv, seg(lerp((cx, cy), e, 0.60), lerp((cx, cy), e, 0.72), 0.066), '#eef2f6', 0.014, 0.6, 0.1, 0.5, ow=0.006)
    tor = ring(cx, cy, rx, ry, 0.105)
    S(cv, tor, vgrad('#ffffff', '#c2ccd8', cy - ry, cy + ry), 0.052, 0.9, 0.45, 0.6)
    N = 22
    win = Z()
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        t = math.degrees(math.atan2(ry * math.cos(a), -rx * math.sin(a)))
        win = np.maximum(win, rot(rrect(x - 0.020, y - 0.013, x + 0.020, y + 0.013, 0.008), -t, x, y))
    cv.over('#16345c', win)
    cv.over('#ffd98a', win * (np.sin(np.arctan2(YN - cy, XN - cx) * 11 + 1.2) > -0.35) * 0.95)
    # --- hub with the cross
    S(cv, ell(cx, cy, 0.168), agrad('#ffffff', '#b4c0ce', 55), 0.030, 0.7, 0.45, 0.6)
    S(cv, ell(cx, cy, 0.138), '#fbfcfe', 0.010, 0.3, 0.12, 0.35, ow=0.007)
    S(cv, cross_m(cx, cy, 0.108, 0.076), '#e01f26', 0.014, 0.5, 0.15, 0.5, ow=0.007)
    # --- the ambulance
    f = XY(0.345, 0.772, 27, 0.405)
    for v in (-0.085, 0.085):                                                 # drive
        fl = poly(L(f, [(-0.47, v - 0.060), (-0.78, v), (-0.47, v + 0.060)]), 2.0)
        cv.glow(fl, '#38b8ff', 0.025, 1.0)
        cv.add('#dff6ff', blur(fl, 0.005))
        S(cv, poly(L(f, [(-0.40, v - 0.050), (-0.50, v - 0.072), (-0.50, v + 0.072), (-0.40, v + 0.050)])), '#58667a', 0.010, 0.6, 0.2, 0.5, ow=0.006)
    S(cv, poly(L(f, [(-0.40, -0.12), (-0.52, -0.36), (-0.34, -0.36), (-0.12, -0.12)])), '#e01f26', 0.012, 0.5, 0.3, 0.55, ow=0.008)
    hull = CM(L(f, [(-0.44, -0.165), (-0.12, -0.205), (0.18, -0.185), (0.40, -0.085), (0.52, 0.035), (0.42, 0.130), (0.10, 0.170), (-0.44, 0.155), (-0.46, 0.0)]))
    S(cv, hull, agrad('#ffffff', '#b9c5d3', 65), 0.034, 0.9, 0.45, 0.6, ow=0.009)
    cv.over('#e01f26', TB(L(f, [(-0.5, 0.075), (0.10, 0.082), (0.55, 0.050)]), [0.070 * 0.44 * 1.3] * 3) * hull)
    S(cv, CM(L(f, [(0.11, -0.140), (0.25, -0.125), (0.42, -0.030), (0.33, -0.005), (0.10, -0.015)])), agrad('#5aa8e8', '#0d2748', 60), 0.012, 0.9, 0, 0.5, ow=0.006)
    x, y = f(-0.17, -0.065)
    cv.over('#e01f26', cross_m(x, y, 0.036, 0.024, 27))
    x, y = f(-0.02, -0.235)
    S(cv, ell(x, y, 0.024), '#5ab4ff', 0.010, 0.8, 0.1, 0.5, ow=0.006)
    cv.glow(ell(x, y, 0.024), '#3aa0ff', 0.045, 1.5)
    cv.over('#eaf8ff', ell(x, y, 0.012))
    return fin(cv, 'steel')


def house(cv, x, y, s, ang=0.0, wallc='#fff4e0', roof='#c8452c', door='#5a3a24', light='#ffe08a', sh=0.25):
    """A small house whose foot stands at (x, y) and whose roof points along ang (degrees, 90 = up)."""
    f = XY(x, y, ang - 90, s)
    S(cv, poly(L(f, [(-0.36, 0.05), (-0.36, -0.42), (0.36, -0.42), (0.36, 0.05)])), wallc, 0.09 * s, 0.2, sh, 0.55, ow=0.006)
    S(cv, poly(L(f, [(-0.50, -0.36), (-0.24, -0.80), (0.24, -0.80), (0.50, -0.36)])), roof, 0.10 * s, 0.25, sh * 0.5, 0.55, ow=0.006)
    cv.over(door, poly(L(f, [(-0.08, 0.04), (-0.08, -0.24), (0.10, -0.24), (0.10, 0.04)])))
    if s > 0.06:
        cv.over(light, union(poly(L(f, [(-0.28, -0.10), (-0.28, -0.26), (-0.15, -0.26), (-0.15, -0.10)])), poly(L(f, [(0.17, -0.10), (0.17, -0.26), (0.30, -0.26), (0.30, -0.10)]))))


@reg
def fb6_intra_habitat_transit_spine():
    """down the axis of a cylinder world: the tram on its central rail, fields and houses all around"""
    import icons_r3_oh as OH
    cv = Canvas(7246)
    vx, vy, fo = 0.575, 0.405, 0.42
    cam = (0.20, 0.235)
    g = OH.cyl_cast(cam=cam, f=fo, vx=vx, vy=vy, L=5.5)
    phi, z = g['phi'], g['z']
    r2 = np.random.default_rng(77)
    pal = [C(q) for q in ('#58ac46', '#8ccf52', '#3f963f', '#d2d25a', '#f0cc58', '#6cc05c', '#a8d860', '#4aa04a')]
    ns, zr = 16, np.array([0.0, 0.62, 0.95, 1.35, 1.9, 2.6, 3.6, 5.6])
    sec = ((phi + 180.0) / 360.0 * ns)
    si = np.floor(sec).astype(int) % ns
    zi = np.clip(np.searchsorted(zr, z.ravel()).reshape(z.shape), 0, 8)
    tab = np.array([[pal[int(r2.integers(0, len(pal)))] for _ in range(9)] for _ in range(ns)], np.float32)
    col = tab[si, zi]
    fur = 0.5 + 0.5 * np.sin(sec * 2 * math.pi * 5)                           # furrows
    col = col * (0.84 + 0.20 * fur)[..., None]
    fr_ = np.minimum(sec % 1, 1 - sec % 1)
    zd = np.min([np.abs(z - q) / (0.02 + 0.03 * q) for q in zr[1:]], axis=0)
    hedge = np.clip(np.maximum(1 - fr_ / 0.055, 1 - zd), 0, 1)[..., None]
    col = col * (1 - 0.8 * hedge) + C('#2c6a30') * 0.8 * hedge
    for p0, am in ((-160.0, 9.0), (28.0, 8.0)):                               # two brooks
        w = np.abs(((phi - p0 - am * np.sin(z * 3.0 + p0) + 180) % 360) - 180)
        w = np.clip((7.0 - w) / 1.6, 0, 1)[..., None]
        col = col * (1 - w) + C('#58b8f0') * w
    lamb = 0.86 + 0.18 * np.sin(np.radians(phi + 200))
    col = col * lamb[..., None]
    col = OH.haze(np.clip(col * 1.04, 0, 1).astype(np.float32), g, '#d4f0ff', 6.5, 0.95)
    cv.fill(np.clip(col, 0, 1).astype(np.float32))
    cv.over('#f4fcff', ell(vx, vy, 0.075, 0.075, 3.0))
    cv.glow(ell(vx, vy, 0.075), '#ffffff', 0.07, 0.9)

    def P(z_, a, r=1.0):
        q = math.radians(a)
        return vx + (r * math.cos(q) - cam[0]) * fo / z_, vy - (r * math.sin(q) - cam[1]) * fo / z_
    items = [(1.75, 100), (1.75, 60), (1.7, 10), (1.6, -30), (1.65, -170), (1.55, 140), (1.05, 152), (1.12, 118), (1.08, 82), (1.02, -8), (1.05, -38), (0.98, -62), (0.98, 178), (1.0, 45)]
    roofs = ['#d8472c', '#c83a50', '#e8862c', '#4a6ad0']
    for n, (z_, a) in enumerate(items):
        x, y = P(z_, a)
        xa, ya = P(z_, a, 0.8)
        up = math.degrees(math.atan2(-(ya - y), xa - x))
        house(cv, x, y, 0.115 / z_, up, '#fffaf0', roofs[n % 4])
        ca, sa = math.cos(math.radians(up - 90)), math.sin(math.radians(up - 90))
        for q in (0.10, -0.095):                                              # trees beside it
            tx, ty = x + ca * q / z_ + 0.035 / z_ * math.cos(math.radians(up)), y - sa * q / z_ - 0.035 / z_ * math.sin(math.radians(up))
            S(cv, ell(tx, ty, 0.030 / z_), '#2f8a36', 0.012 / z_, 0.2, 0.25, 0.5, ow=0.005)
    # --- the rail along the axis
    A = lambda z_, du=0.0, dv=0.0: (vx + (du - cam[0]) * fo / z_, vy - (dv - cam[1]) * fo / z_)
    yb = -0.150
    rail = poly([A(5, -0.05, yb), A(5, 0.05, yb), A(0.16, 0.05, yb), A(0.16, -0.05, yb)])
    S(cv, poly([A(5, -0.03, yb - 0.07), A(5, 0.05, yb), A(0.16, 0.05, yb), A(0.16, 0.05, yb - 0.09), A(5, 0.03, yb - 0.07)]), '#64748a', 0.006, 0.4, 0.3, 0.5)
    S(cv, rail, '#dfe7ee', 0.010, 0.8, 0.0, 0.5)
    for z_ in (0.26, 0.21):
        cv.mul(seg(A(z_, -0.05, yb), A(z_, 0.05, yb), 0.010), 0.5)
    # --- the tram: front face at depth zf, its side runs back towards the light
    zf, zb, w, t, b = 0.42, 1.00, 0.150, 0.165, -0.135
    side = poly([A(zf, w, t), A(zb, w, t), A(zb, w, b), A(zf, w, b)])
    roof = poly([A(zf, -w, t), A(zf, w, t), A(zb, w, t), A(zb, -w, t)])
    S(cv, side, hgrad('#c02a26', '#8a1c22', A(zf, w, 0)[0], A(zb, w, 0)[0]), 0.010, 0.4, 0.4, 0.6)
    cv.over('#fff2d8', poly([A(zf, w, 0.125), A(zb, w, 0.125), A(zb, w, -0.005), A(zf, w, -0.005)]))
    for q0, q1 in ((0.455, 0.53), (0.555, 0.655), (0.685, 0.83)):
        cv.over('#274a78', poly([A(q0, w, 0.105), A(q1, w, 0.105), A(q1, w, 0.018), A(q0, w, 0.018)]))
    S(cv, roof, '#f6e6c8', 0.008, 0.5, 0.0, 0.5)
    x0, y0 = A(zf, -w, t)
    x1, y1 = A(zf, w, b)
    S(cv, rrect(x0, y0, x1, y1, 0.060), vgrad('#fff6e2', '#f0dcb8', y0, y1), 0.030, 0.6, 0.4, 0.6)
    low = rrect(x0, y0, x1, y1, 0.060) * (YN > y0 + 0.62 * (y1 - y0))
    S(cv, low, '#d8322c', 0.022, 0.7, 0, 0.4, ow=0.008)
    ws = rrect(x0 + 0.030, y0 + 0.045, x1 - 0.030, y0 + 0.56 * (y1 - y0), 0.032)
    S(cv, ws, vgrad('#4f8ec8', '#1a365c', y0 + 0.04, y0 + 0.18), 0.010, 0.4, 0, 0.6)
    xm = 0.5 * (x0 + x1)

    def crew():
        KP.bust(cv, xm - 0.055, y0 + 0.165, 0.10, 0.050, xm - 0.055, y0 + 0.118, 0.032, '#24407c', '#dca880', '#3a2416', 'cap', '#24407c', None, ell(xm - 0.055, y0 + 0.098, 0.036, 0.020) * band(-1, y0 + 0.104), True, mood=1)
        KP.bust(cv, xm + 0.055, y0 + 0.170, 0.10, 0.046, xm + 0.055, y0 + 0.128, 0.029, '#e0a030', '#9a6440', '#1c1410', 'hair', front=True, mood=1)
    within(cv, ws, crew)
    cv.add('#ffffff', poly([(x0 + 0.05, y0 + 0.04), (x0 + 0.09, y0 + 0.04), (x0 + 0.04, y0 + 0.20), (x0 + 0.0, y0 + 0.20)]) * ws * 0.30)
    for x in (x0 + 0.052, x1 - 0.052):
        yl = y0 + 0.785 * (y1 - y0)
        cv.glow(ell(x, yl, 0.022), '#fff0a8', 0.035, 1.1)
        S(cv, ell(x, yl, 0.024), '#fff8d0', 0.010, 0.8, 0, 0.6, ow=0.006)
    return fin(cv, 'steel')


@reg
def fb6_zero_g_games_arena():
    """a six-sided padded hall; two players push off opposite walls towards the white ball"""
    cv = Canvas(7247)
    cv.fill('#3a1404')
    c = (0.5, 0.475)
    R = [0.185, 0.300, 0.500, 0.90]
    H_ = lambda r, k: (c[0] + r * math.cos(math.radians(60 * k + 30)), c[1] + r * math.sin(math.radians(60 * k + 30)))
    tone = {0: '#d9681a', 1: '#e87a22', 2: '#c05512', 3: '#9c400c', 4: '#8a3608', 5: '#b04c10'}      # wall k lies between corner k and k + 1
    for k in range(6):
        for i in range(3):
            q = [H_(R[i], k), H_(R[i], k + 1), H_(R[i + 1], k + 1), H_(R[i + 1], k)]
            for j in range(2):
                e = 0.025
                p = [quadpt(q, (j + e) / 2.0, 0.045), quadpt(q, (j + 1 - e) / 2.0, 0.045), quadpt(q, (j + 1 - e) / 2.0, 0.955), quadpt(q, (j + e) / 2.0, 0.955)]
                S(cv, KP.robe_m(p), darken(tone[k], 0.10 * (2 - i)), 0.060 * R[i + 1] + 0.004, 0.40, 0.0, 0.55, ow=0.008)
                x, y = quadpt(q, (j + 0.5) / 2.0, 0.5)                        # the button of the quilt
                cv.mul(blur(ell(x, y, 0.020 * R[i + 1] + 0.004), 0.006), 0.55)
    end = regpoly(c[0], c[1], R[0], 6, math.radians(30))
    S(cv, end, rgrad(c[0], c[1], 0.19, '#2a4a8c', '#0a1330'), 0.008, 0.2, 0.0, 0.6)
    within(cv, end, lambda: K.stars(cv, 260, region=lambda x, y: abs(x - c[0]) < 0.17 and abs(y - c[1]) < 0.18))
    cv.over('#ffc850', ring(c[0], c[1], 0.145, 0.145, 0.016) * 0.95)

    def helmet(hx, hy, s, d, col, tilt=0.0):
        f = lambda u, v: (hx + d * u * s, hy + v * s)
        m = CM(L(f, [(0.070, -0.034), (0.062, -0.082), (0.010, -0.110), (-0.054, -0.096), (-0.094, -0.040), (-0.092, 0.026), (-0.052, 0.054), (-0.032, 0.020), (-0.012, -0.024), (0.032, -0.040)]))
        S(cv, m, col, 0.028 * s, 0.8, 0.12, 0.55, ow=0.006)
        cv.over('#ffffff', TB(L(f, [(0.040, -0.090), (-0.030, -0.088), (-0.080, -0.030)]), [0.014 * s, 0.024 * s, 0.016 * s]) * 0.95)
    s = 0.66
    # yellow: from the left wall, body stretched, one arm at the ball, the other thrown back
    P = dict(h=(0.375, 0.500), n=(0.325, 0.560), p=(0.205, 0.735), dir=1, a1=[(0.430, 0.600), (0.480, 0.520)], a2=[(0.225, 0.505), (0.175, 0.405)],
             l1=[(0.255, 0.885), (0.115, 0.900)], l2=[(0.075, 0.700), (0.090, 0.835)])
    KP.fig(cv, P, s, '#ffe11a', legc='#ffd000', armc='#ffe11a', skin='#d8a078', feet='#ffffff', aw=0.080, lw=0.108, tw=0.225, glove='#ffffff')
    helmet(*P['h'], s, 1, '#ffd000')
    # blue: head first from the right wall
    Q_ = dict(h=(0.655, 0.395), n=(0.700, 0.330), p=(0.815, 0.165), dir=-1, a1=[(0.605, 0.270), (0.560, 0.345)], a2=[(0.790, 0.425), (0.835, 0.520)],
              l1=[(0.880, 0.300), (0.915, 0.180)], l2=[(0.730, 0.105), (0.850, 0.080)])
    Q_ = dict(h=(0.650, 0.360), n=(0.700, 0.300), p=(0.815, 0.250), dir=-1, a1=[(0.655, 0.445), (0.580, 0.470)], a2=[(0.690, 0.195), (0.615, 0.150)],
              l1=[(0.850, 0.400), (0.930, 0.300)], l2=[(0.835, 0.115), (0.925, 0.190)])
    KP.fig(cv, Q_, s, '#2f7cf4', legc='#2566d8', armc='#2f7cf4', skin='#8a5638', feet='#ffffff', aw=0.080, lw=0.108, tw=0.225, glove='#ffffff')
    helmet(*Q_['h'], s, -1, '#1f5ce0')
    bx, by = 0.520, 0.440
    cv.glow(ell(bx, by, 0.06), '#ffffff', 0.05, 0.8)
    S(cv, ell(bx, by, 0.068), '#ffffff', 0.034, 0.7, 0.5, 0.6)
    cv.over('#6a7690', np.maximum(arc(bx - 0.066, by, 0.060, 0.085, -50, 50, 0.009), arc(bx + 0.066, by, 0.060, 0.085, 130, 230, 0.009)) * ell(bx, by, 0.063))
    return fin(cv, 'steel')


@reg
def fb6_habitat_immunity_bay():
    """a big spiky virus caught in a ring of light; vaccine and syringe stand ready"""
    cv = Canvas(7248)
    cv.fill(rgrad(0.46, 0.38, 0.80, '#a6e2f8', '#1d6fae', 0.9))
    for x in (0.10, 0.36, 0.62, 0.88):                                        # the wall of the clean room
        cv.mul(rect(x - 0.004, 0, x + 0.004, 0.80), 0.16)
    cv.mul(band(0.315, 0.323), 0.12)
    cx, cy, r = 0.475, 0.375, 0.195
    rgx, rgy, tl = 0.385, 0.105, 12

    def halo(front):
        m = rot(ring(cx, cy, rgx, rgy, 0.034), tl, cx, cy)
        h = rot(rect(-1, cy, 2, 2) if front else rect(-1, -1, 2, cy), tl, cx, cy)
        q = m * h
        cv.glow(q, '#ffffff', 0.030, 1.0)
        cv.over('#ffffff', q)
        cv.over('#58d8ff', rot(ring(cx, cy, rgx + 0.017, rgy + 0.017, 0.008), tl, cx, cy) * h * 0.8)
    halo(False)
    # --- virus: spikes behind, ball, spikes in front
    red, dk, li = '#d3202c', '#7c0d1c', '#ff7a5a'

    def spike(a, k=1.0, d0=0.94, d1=1.36):
        q = math.radians(a)
        p0, p1 = (cx + math.cos(q) * r * d0, cy + math.sin(q) * r * d0), (cx + math.cos(q) * r * d1, cy + math.sin(q) * r * d1)
        S(cv, TB([p0, p1], [0.034 * k, 0.026 * k]), '#b81c2c', 0.010, 0.4, 0.25, 0.55, ow=0.007)
        nx, ny = -math.sin(q), math.cos(q)
        w = 0.040 * k
        S(cv, TB([(p1[0] + nx * w * 0.75, p1[1] + ny * w * 0.75), (p1[0] + math.cos(q) * 0.012, p1[1] + math.sin(q) * 0.012), (p1[0] - nx * w * 0.75, p1[1] - ny * w * 0.75)], [w * 1.05, w * 1.15, w * 1.05]), li, 0.016, 0.6, 0.2, 0.55, ow=0.007)
    for i in range(12):
        spike(i * 30 + 9)
    S(cv, ell(cx, cy, r), agrad('#f0423c', dk, 60), 0.075, 0.6, 0.4, 0.6)
    for x, y, q in ((-0.105, -0.075, 1.0), (0.02, -0.125, 0.9), (0.115, -0.045, 0.95), (-0.015, 0.0, 1.15), (-0.125, 0.055, 0.95), (0.105, 0.085, 1.0), (-0.02, 0.125, 0.9)):
        S(cv, ell(cx + x, cy + y, 0.034 * q, 0.032 * q), li, 0.016, 0.7, 0.45, 0.6, ow=0.007)
        cv.over(dk, ell(cx + x, cy + y, 0.010 * q) * 0.7)
    halo(True)
    # --- table, ampoule, syringe
    S(cv, rect(-0.1, 0.845, 1.1, 1.1), vgrad('#f4fafd', '#a8c8dc', 0.845, 1.0), 0.010, 0.3, 0.2, 0.4)
    x, b = 0.205, 0.905
    S(cv, rrect(x - 0.085, b - 0.235, x + 0.085, b, 0.030), hgrad('#e8f8ff', '#8fc0dc', x - 0.085, x + 0.085), 0.020, 0.9, 0.4, 0.6)
    S(cv, rrect(x - 0.070, b - 0.135, x + 0.070, b - 0.014, 0.022), hgrad('#ffd24a', '#e08a12', x - 0.07, x + 0.07), 0.014, 0.8, 0, 0.35, ow=0.006)
    S(cv, rrect(x - 0.052, b - 0.285, x + 0.052, b - 0.215, 0.010), '#c8d2dc', 0.012, 0.8, 0.2, 0.55, ow=0.007)
    S(cv, rrect(x - 0.058, b - 0.315, x + 0.058, b - 0.262, 0.014), '#2f6fd8', 0.012, 0.7, 0.1, 0.55, ow=0.007)
    cv.add('#ffffff', rrect(x - 0.066, b - 0.215, x - 0.044, b - 0.03, 0.010) * 0.65)
    f = XY(0.640, 0.815, 28, 0.50)
    S(cv, seg(f(-0.62, 0), f(-0.30, 0), 0.011), '#e8f0f6', 0.004, 0.9, 0.3, 0.7, ow=0.006)                                 # needle, towards the virus? no: ready on the table
    S(cv, poly(L(f, [(-0.36, -0.030), (-0.28, -0.052), (-0.28, 0.052), (-0.36, 0.030)])), '#2f6fd8', 0.010, 0.7, 0.2, 0.55, ow=0.007)
    S(cv, seg(f(0.18, 0), f(0.50, 0), 0.026), '#dfe8ef', 0.010, 0.8, 0.3, 0.55, ow=0.007)
    S(cv, seg(f(0.50, -0.095), f(0.50, 0.095), 0.030), '#2f6fd8', 0.012, 0.7, 0.3, 0.55, ow=0.007)
    bar = KP.robe_m(L(f, [(-0.29, -0.085), (0.24, -0.085), (0.24, 0.085), (-0.29, 0.085)]))
    S(cv, bar, '#eaf8ff', 0.022, 0.9, 0.4, 0.6)
    S(cv, poly(L(f, [(-0.265, -0.062), (0.06, -0.062), (0.06, 0.062), (-0.265, 0.062)])), agrad('#ffd85a', '#e89018', 60), 0.014, 0.8, 0, 0.3, ow=0.005)
    S(cv, poly(L(f, [(0.055, -0.066), (0.100, -0.066), (0.100, 0.066), (0.055, 0.066)])), '#27303c', 0.006, 0.5, 0, 0.3, ow=0.005)
    S(cv, seg(f(0.245, -0.130), f(0.245, 0.130), 0.026), '#2f6fd8', 0.010, 0.7, 0.2, 0.55, ow=0.007)
    cv.add('#ffffff', seg(f(-0.27, -0.055), f(0.20, -0.055), 0.012) * 0.8)
    for u in (-0.16, -0.05, 0.16):
        cv.over('#3a5a78', seg(f(u, 0.080), f(u, 0.030), 0.008) * 0.8)
    return fin(cv, 'steel')


@reg
def fb6_interlingua_desk():
    """three marked ribbons, red, green and blue, are plaited into one white ribbon over an open dictionary"""
    cv = Canvas(7249)
    K.interior(cv, '#061a15', '#267a5e', 0.55, 0.40)
    lamp = blur(poly([(0.60, 0.16), (0.88, 0.16), (1.08, 0.86), (0.30, 0.86)]), 0.02)
    cv.add('#fff0b8', lamp * np.clip(1.15 - YN, 0, 1) * 0.40)
    S(cv, rect(-0.1, 0.800, 1.1, 1.1), vgrad('#8a5430', '#42240f', 0.80, 1.0), 0.010, 0.3, 0.2, 0.4)
    # --- dictionary
    bx, by = 0.520, 0.835
    S(cv, CM([(bx - 0.435, by - 0.055), (bx - 0.20, by - 0.095), (bx, by - 0.040), (bx + 0.20, by - 0.095), (bx + 0.435, by - 0.055), (bx + 0.425, by + 0.075), (bx, by + 0.105), (bx - 0.425, by + 0.075)]), '#8a2834', 0.014, 0.4, 0.5, 0.6)
    for g in (-1, 1):
        pg = CM([(bx, by - 0.050), (bx + g * 0.10, by - 0.125), (bx + g * 0.26, by - 0.140), (bx + g * 0.410, by - 0.088), (bx + g * 0.405, by + 0.040), (bx + g * 0.24, by + 0.000), (bx + g * 0.10, by + 0.015), (bx, by + 0.075)])
        S(cv, shift(pg, 0, 0.018), '#c8b48a', 0.006, 0.1, 0.2, 0.5, ow=0.006)
        S(cv, pg, hgrad('#fffbe8', '#e6d6ac', bx, bx + g * 0.4) if g > 0 else hgrad('#efe2bc', '#fffbe8', bx - 0.4, bx), 0.012, 0.1, 0.0, 0.5, ow=0.006)
        for q in range(5):                                                    # the columns of entries
            for a, b in ((0.055, 0.185), (0.220, 0.355)):
                y = by - 0.072 + q * 0.023
                cv.over('#7a6850', TB([(bx + g * a, y - 0.030 + 0.012 * (a > 0.2)), (bx + g * b * (1.0 if q % 2 else 0.93), y - 0.040 + 0.030 * (a > 0.2))], [0.008, 0.008]) * pg * 0.70)

    # --- a flat plait of three: each strand swings across, dives under twice as often
    y0s, w0 = (0.185, 0.355, 0.535), 0.090
    M = 90

    def path(i):
        out = []
        for t in np.linspace(0, 1, M + 1):
            x = -0.03 + 0.70 * t
            k = min(1.0, max(0.0, (t - 0.20) / 0.26))
            k = k * k * (3 - 2 * k)
            th = 2 * math.pi * 1.32 * (t - 0.335) + (math.pi / 2, math.pi * 7 / 6, -math.pi / 6)[i]
            ya = y0s[i] + 0.022 * math.sin(t * 10 + i * 2.1)
            yb = 0.345 - 0.078 * math.sin(th)
            out.append((x, ya * (1 - k) + yb * k, math.sin(2 * th) * k, k))
        return out
    cols = ('#ea342c', '#2cb84a', '#2f70f0')
    PT = [path(i) for i in range(3)]
    parts = []
    for i in range(3):
        for k in range(0, M, 5):
            p = PT[i][k:min(M + 1, k + 6)]
            parts.append((float(np.mean([q[2] for q in p])) + 0.001 * i, i, p))
    for dep, i, p in sorted(parts, key=lambda q: q[0]):
        slope = (p[-1][1] - p[0][1]) / (p[-1][0] - p[0][0])
        tn = 1.0 - 0.16 * max(-1, min(1, slope)) + 0.06 * dep
        ribbon(cv, [q[:2] for q in p], [w0 * (1 - 0.10 * q[3]) for q in p], np.clip(C(cols[i]) * tn, 0, 1), sh=0.25 if dep > 0.3 else 0.0)
    for i in range(3):                                                        # the marks of three scripts, where the ribbons still run apart
        for k in (12, 20, 28):
            x, y, _, _ = PT[i][k]
            x1, y1, _, _ = PT[i][k + 1]
            f = XY(x, y, -math.degrees(math.atan2(y1 - y, x1 - x)), 0.031)
            if i == 0:
                cv.over('#fff4dc', union(ell(*f(-0.45, 0), 0.0130), ell(*f(0.50, 0), 0.0130)))
            elif i == 1:
                cv.over('#fff4dc', line(L(f, [(-0.55, 0.62), (0.0, -0.60), (0.55, 0.62)]), 0.014))
            else:
                cv.over('#fff4dc', sub(ell(x, y, 0.025), ell(x, y, 0.0125)))
    # --- the white ribbon: out to the right, one turn, down on the page
    q = [(0.640, 0.345), (0.715, 0.330), (0.790, 0.345), (0.850, 0.385), (0.880, 0.450), (0.865, 0.520), (0.810, 0.575), (0.750, 0.620), (0.715, 0.680), (0.725, 0.745), (0.770, 0.800)]
    P = np.array(q)
    tt = np.linspace(0, len(q) - 1.001, 70)
    pt = []
    for t in tt:                                                              # smooth path through the points
        i, u = int(t), t - int(t)
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(q) - 1, i + 2)]
        c = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
        pt.append((float(c[0]), float(c[1])))
    u = tt / (len(q) - 1)
    wd = 0.128 * (0.40 + 0.60 * np.abs(np.cos((u - 0.05) * math.pi * 1.95)) ** 0.8)
    tn = 0.90 + 0.13 * np.cos((u - 0.05) * math.pi * 1.95)
    cv.glow(line(pt, 0.09), '#ffffff', 0.035, 0.35)
    for a, b in ((44, 70), (18, 46), (0, 20)):
        ribbon(cv, pt[a:b], list(wd[a:b]), '#fbfcff', sh=0.35, tone=list(tn[a:b]), edge=0.6)
    for k in range(5, 60, 7):                                                 # it is written on
        if wd[k + 2] < 0.086:
            continue
        for o in (-0.17, 0.17):
            e = []
            for j in range(k, k + 5 - (k % 2)):
                (xa, ya), (xb, yb) = pt[j - 1], pt[j + 1]
                q_ = math.hypot(xb - xa, yb - ya)
                e.append((pt[j][0] - (yb - ya) / q_ * wd[j] * o, pt[j][1] + (xb - xa) / q_ * wd[j] * o))
            cv.over('#5a6a86', line(e, 0.0115) * 0.85)
    S(cv, KP.robe_m([(0.612, 0.268), (0.668, 0.268), (0.668, 0.425), (0.612, 0.425)]), agrad('#ffe08a', '#c8861c', 60), 0.016, 0.8, 0.3, 0.6)
    # --- lamp shade
    S(cv, seg((0.735, 0.02), (0.735, 0.10), 0.022), '#d8a63a', 0.008, 0.8, 0.2, 0.5)
    S(cv, poly([(0.655, 0.085), (0.815, 0.085), (0.905, 0.185), (0.565, 0.185)]), vgrad('#3fbf84', '#0f5a3a', 0.08, 0.19), 0.018, 0.9, 0.3, 0.6)
    cv.glow(ell(0.735, 0.192, 0.15, 0.010), '#fff2b0', 0.030, 1.2)
    cv.over('#fffbe0', ell(0.735, 0.190, 0.155, 0.013))
    return fin(cv, 'steel')


@reg
def fb6_colony_ombudsman_office():
    """a hand drops a folded letter into the box; behind it somebody listens and takes notes"""
    cv = Canvas(7250)
    K.interior(cv, '#26102c', '#8a4478', 0.62, 0.30)
    cv.add('#ffd9a0', blur(poly([(0.50, -0.05), (0.80, -0.05), (1.00, 0.75), (0.28, 0.75)]), 0.05) * 0.22)
    for x in (0.10, 0.38, 0.90):
        cv.mul(rect(x - 0.005, 0, x + 0.005, 0.8), 0.25)
    # --- the official
    x = 0.655
    coat, skin = '#1f5a63', '#c98e68'
    KP.bust(cv, x, 0.505, 0.40, 0.235, x - 0.010, 0.290, 0.118, coat, skin, '#5b5660', 'hair', front=True, d=-1, mood=0)
    hx, hy, hr = x - 0.010, 0.290, 0.118
    for g in (-1, 1):                                                         # round spectacles, warm light on them
        e = (hx - 0.012 + g * 0.040, hy + 0.004)
        cv.add('#fff0c8', ell(e[0], e[1], 0.030) * 0.16)
        cv.over('#f2c65a', ring(e[0], e[1], 0.031, 0.031, 0.0085))
    cv.over('#f2c65a', line([(hx - 0.022, hy), (hx - 0.002, hy)], 0.0085))
    # notebook, pen and the two hands that hold them
    S(cv, TB([(0.885, 0.62), (0.900, 0.745), (0.790, 0.690)], [0.100, 0.095, 0.070]), darken(coat, 0.05), 0.030, 0.2, 0.3, 0.5)
    f = XY(0.725, 0.640, 12, 0.21)
    S(cv, poly(L(f, [(-0.62, -0.46), (0.62, -0.46), (0.62, 0.50), (-0.62, 0.50)])), '#7a2c3a', 0.010, 0.4, 0.45, 0.6)
    S(cv, poly(L(f, [(-0.55, -0.40), (0.55, -0.40), (0.55, 0.42), (-0.55, 0.42)])), '#fff8e2', 0.006, 0.1, 0.1, 0.4, ow=0.006)
    for v in (-0.24, -0.04, 0.16):
        cv.over('#6a5a78', seg(f(-0.42, v), f(0.10 if v > 0.1 else 0.40, v), 0.011))
    S(cv, seg(f(0.12, 0.10), f(0.60, -0.66), 0.018), '#f0b83a', 0.007, 0.7, 0.3, 0.6, ow=0.006)
    fingers(cv, XY(0.850, 0.700, 160, 0.105, flip=-1), skin, k=0.105)
    # --- the box: walnut, a brass plate with the slot, a brass ear on its front
    top = [(0.135, 0.690), (0.560, 0.690), (0.620, 0.800), (0.075, 0.800)]
    S(cv, poly([(0.075, 0.800), (0.620, 0.800), (0.605, 1.05), (0.090, 1.05)]), vgrad('#a8683a', '#5a3018', 0.80, 1.0), 0.018, 0.4, 0.5, 0.6)
    S(cv, poly(top), vgrad('#c98a50', '#a86a3a', 0.69, 0.80), 0.010, 0.4, 0.2, 0.55)
    S(cv, poly([(0.205, 0.712), (0.490, 0.712), (0.520, 0.780), (0.175, 0.780)]), agrad('#ffe48a', '#b8801c', 50), 0.010, 0.9, 0.2, 0.55, ow=0.007)
    cv.over('#160a08', poly([(0.235, 0.735), (0.460, 0.735), (0.470, 0.760), (0.225, 0.760)]))
    g = XY(0.345, 0.895, 0, 0.150)                                            # a brass ear on the front: this box listens
    S(cv, CM(L(g, [(-0.02, -0.50), (0.24, -0.46), (0.40, -0.22), (0.34, 0.04), (0.18, 0.20), (0.13, 0.42), (-0.03, 0.52), (-0.18, 0.40), (-0.24, 0.12), (-0.36, -0.10), (-0.30, -0.38)])), '#f2c24c', 0.016, 0.9, 0.3, 0.6, ow=0.007)
    cv.over('#5a3208', TB(L(g, [(-0.16, -0.10), (-0.10, -0.30), (0.10, -0.32), (0.20, -0.14), (0.10, 0.04), (0.00, 0.12)]), [0.012, 0.017, 0.017, 0.017, 0.017, 0.012]) * 0.85)
    cv.over('#5a3208', ell(*g(-0.06, 0.06), 0.014, 0.018) * 0.85)

    # --- letter and hand
    def letter():
        g = XY(0.338, 0.590, -14, 0.25)
        body = poly(L(g, [(-0.44, -0.42), (0.40, -0.42), (0.40, 0.62), (-0.44, 0.62)])) * (YN < 0.750)
        S(cv, body, agrad('#ffffff', '#e2d6c4', 60), 0.008, 0.1, 0.35, 0.55, ow=0.007)
        cv.over('#b8a894', line(L(g, [(-0.42, -0.40), (-0.02, 0.06), (0.38, -0.40)]), 0.010) * body)
        S(cv, ell(*g(-0.02, 0.05), 0.030), '#d02c2c', 0.012, 0.6, 0.2, 0.5, ow=0.006)
    sl = TB([(-0.10, 0.330), (0.05, 0.395), (0.145, 0.445)], [0.185, 0.165, 0.140])
    S(cv, sl, '#e08a2c', 0.045, 0.25, 0.4, 0.55)
    S(cv, seg((0.118, 0.500), (0.178, 0.392), 0.034), '#f6efe0', 0.012, 0.2, 0.1, 0.5, ow=0.007)
    fingers(cv, XY(0.165, 0.452, -28, 0.225), '#8a5636', letter, k=0.225)
    return fin(cv, 'steel')


@reg
def fb6_sensorium_gallery():
    """out of an empty golden frame waves of many colours flow into the head of a visitor with a crown of sensors"""
    cv = Canvas(7251)
    cv.fill(rgrad(0.36, 0.42, 0.75, '#2a2030', '#060509', 0.9))
    S(cv, rect(-0.1, 0.880, 1.1, 1.1), vgrad('#2c2030', '#0c080e', 0.88, 1.0), 0.006, 0.4, 0, 0.3)
    cv.add('#fff0d0', blur(poly([(0.16, -0.05), (0.30, -0.05), (0.52, 0.88), (0.02, 0.88)]), 0.03) * 0.10)
    q = [(0.090, 0.135), (0.375, 0.185), (0.375, 0.735), (0.090, 0.800)]
    out, inn = poly(q), poly([quadpt(q, u, v) for u, v in ((0.19, 0.105), (0.81, 0.105), (0.81, 0.895), (0.19, 0.895))])
    mid = poly([quadpt(q, u, v) for u, v in ((0.085, 0.048), (0.915, 0.048), (0.915, 0.952), (0.085, 0.952))])
    S(cv, out, agrad('#ffe08a', '#8a5410', 55), 0.022, 0.9, 0.5, 0.6)
    S(cv, mid, agrad('#c88a20', '#f8d878', 55), 0.016, 0.9, 0.2, 0.4)
    for u, v in ((0.05, 0.03), (0.95, 0.03), (0.95, 0.97), (0.05, 0.97), (0.5, 0.03), (0.5, 0.97), (0.05, 0.5), (0.95, 0.5)):
        x, y = quadpt(q, u, v)
        S(cv, ell(x, y, 0.026), '#f6cc58', 0.012, 0.9, 0.2, 0.55, ow=0.006)
    cv.over('#020204', inn)
    cv.mul(blur(sub(rect(0, 0, 1, 1), inn), 0.01) * inn, 0.5)
    # --- the visitor, in profile, looking at it
    hx, hy, s = 0.735, 0.370, 1.95
    skin = '#c98a62'
    S(cv, CM([(0.700, 0.480), (0.815, 0.455), (0.850, 0.60), (0.97, 0.665), (1.08, 0.80), (1.10, 1.10), (0.500, 1.10), (0.520, 0.86), (0.575, 0.715), (0.690, 0.640)]), '#3a3f78', 0.050, 0.25, 0.4, 0.55)
    S(cv, CM([(0.700, 0.470), (0.830, 0.440), (0.850, 0.605), (0.770, 0.690), (0.680, 0.640)]), darken(skin, 0.18), 0.030, 0.1, 0.0, 0.4)
    S(cv, CM([(0.655, 0.640), (0.760, 0.690), (0.880, 0.610), (0.930, 0.690), (0.780, 0.800), (0.620, 0.715)]), '#5058a4', 0.022, 0.25, 0.25, 0.5)
    KP.head(cv, hx, hy, s, -1, skin)
    KP.hair(cv, hx, hy, s, -1, '#251812')
    # crown: a golden band with five points, each with a coloured eye
    f = XY(hx, hy, 6, 1.0)
    band_ = CM(L(f, [(-0.140, -0.035), (-0.060, -0.060), (0.050, -0.060), (0.150, -0.030), (0.158, -0.072), (0.050, -0.108), (-0.065, -0.108), (-0.150, -0.078)]))
    gems = ((-0.128, -0.165, '#ff4a5a'), (-0.068, -0.205, '#ffb52e'), (0.004, -0.220, '#5af07a'), (0.076, -0.205, '#3ac8ff'), (0.140, -0.160, '#b06aff'))
    for u, v, col in gems:
        S(cv, poly(L(f, [(u * 0.92 - 0.024, -0.085), (u, v), (u * 0.92 + 0.024, -0.085)])), agrad('#fff0b0', '#b87a1a', 55), 0.008, 0.8, 0.2, 0.55, ow=0.006)
    S(cv, band_, agrad('#fff2b8', '#b0741a', 55), 0.014, 0.9, 0.25, 0.55, ow=0.007)
    for u, v, col in gems:
        x, y = f(u, v)
        cv.glow(ell(x, y, 0.020), col, 0.022, 1.2)
        S(cv, ell(x, y, 0.021), col, 0.009, 0.9, 0, 0.5, ow=0.005)
    # --- the waves
    cols = ('#ff3f4a', '#ff8a2a', '#ffd83a', '#4ae07a', '#2ec4ff', '#6a6aff', '#d05aff')
    tx, ty = 0.605, 0.330
    for i, col in enumerate(cols):
        o = (i - 3) / 3.0
        pts = []
        for t in np.linspace(0, 1, 46):
            x = 0.165 + (tx - 0.165) * t
            y = 0.465 * (1 - t) + ty * t + o * (0.205 * (1 - t) ** 0.8 + 0.012) + 0.040 * math.sin(t * 9.5 + i * 0.55) * (1 - t) ** 0.6
            pts.append((x, y))
        m = TB(pts, list(np.linspace(0.042, 0.014, 46)), 0.0)
        a = np.clip((XN - 0.145) / 0.05, 0, 1)
        clip_ = np.maximum(inn, (XN > quadpt(q, 0.81, 0.5)[0]).astype(np.float32)) * a
        cv.glow(m * clip_, col, 0.018, 0.85)
        cv.over(col, m * clip_ * 0.95)
        cv.add('#ffffff', TB([(x_, y_ - 0.006) for x_, y_ in pts], list(np.linspace(0.010, 0.004, 46)), 0.0) * clip_ * 0.6)
    # the near side of the frame lies over the beginning of the waves
    cv.glow(ell(tx + 0.004, ty, 0.030), '#ffffff', 0.030, 1.0)
    cv.over('#ffffff', ell(tx + 0.004, ty, 0.014))
    return fin(cv, 'steel')


def ribbon(cv, pts, w, col, sh=0.0, edge=0.75, tone=None, a=1.0):
    """A flat band of cloth along a dense path: light along its upper edge, darker below, dark contours only along the sides (so pieces join without a seam).
    w = width or one width per point; tone = one brightness per point."""
    n = len(pts)
    ws = list(w) if hasattr(w, '__len__') else [w] * n
    N = []
    for i in range(n):
        (xa, ya), (xb, yb) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        q = math.hypot(xb - xa, yb - ya) or 1e-6
        N.append((-(yb - ya) / q, (xb - xa) / q))
    off = lambda o: [(p[0] + m[0] * wi * o, p[1] + m[1] * wi * o) for p, m, wi in zip(pts, N, ws)]
    strip = lambda o0, o1: poly(off(o0) + off(o1)[::-1])
    body = strip(-0.5, 0.5)
    if sh:
        cv.mul(blur(shift(body, 0.012, 0.020), 0.014), sh)
    c = np.zeros((_P.H, _P.W, 3), np.float32) + C(col)
    if tone is not None:                                                      # brightness along the band
        num, den = Z() + 1e-6, Z() + 1e-6
        for i in range(n - 1):
            q = blur(line([pts[i], pts[i + 1]], ws[i] * 1.15, round_caps=False), 0.006)
            num += q * float(tone[i])
            den += q
        c = c * (num / den)[..., None]
    cv.over(np.clip(c, 0, 1).astype(np.float32), body * a)
    cv.add('#ffffff', blur(strip(-0.42, -0.16), 0.006) * body * 0.30 * a)
    cv.mul(blur(strip(0.18, 0.52), 0.010) * body, 0.30 * a)
    e = np.maximum(line(off(-0.5), 0.0095, round_caps=False), line(off(0.5), 0.0095, round_caps=False))
    cv.over(darken(col, 0.72), e * edge * a)
    return body


def stops(t, st):
    """colours along a parameter picture t: st = [(value, colour), ...]"""
    xs, cs = [q[0] for q in st], np.array([C(q[1]) for q in st])
    return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def outline_of(m, s=0.006):
    """a drawn line along the edge of a mask, about 2.5 s wide"""
    b = blur(m, s)
    return np.clip(4 * b * (1 - b) * 1.6 - 0.35, 0, 1)


@reg
def fb6_natural_history_annex():
    """children look up at a blue whale made of light, life-size, above a little forest"""
    cv = Canvas(7252)
    cv.fill(rgrad(0.52, 0.34, 0.80, '#0e6070', '#010a12', 0.85))
    for r in (0.60, 0.72, 0.84):                                              # the vault of the hall
        cv.add('#3ab8c8', ring(0.5, 0.86, r * 0.80, r, 0.012) * (YN < 0.86) * 0.16)
    n = 0
    c_ = lambda u: (0.080 + 0.780 * u, 0.375 + 0.080 * u - 0.250 * u * u)

    def P(u, v):
        (xa, ya), (xb, yb) = c_(u - 0.01), c_(u + 0.01)
        q = math.hypot(xb - xa, yb - ya)
        x, y = c_(u)
        return x - (yb - ya) / q * v, y + (xb - xa) / q * v
    top = [(0.0, -0.010), (0.045, -0.052), (0.12, -0.088), (0.20, -0.102), (0.33, -0.122), (0.50, -0.120), (0.64, -0.095), (0.715, -0.074), (0.752, -0.110), (0.775, -0.062), (0.86, -0.036), (0.945, -0.019)]
    tail = [(0.985, -0.034), (1.030, -0.110), (1.075, -0.112), (1.030, -0.008), (1.085, 0.078), (1.050, 0.090), (0.985, 0.026)]
    bot = [(0.94, 0.020), (0.85, 0.040), (0.70, 0.074), (0.55, 0.112), (0.40, 0.150), (0.25, 0.166), (0.12, 0.142), (0.035, 0.085), (-0.005, 0.036)]
    body = CM([P(u, v) for u, v in top + tail + bot])
    xs = np.linspace(-0.05, 1.12, 90)                                         # height across the body, for its colours
    cx_ = np.array([c_(u) for u in xs])
    v_ = YN - np.interp(XN[0], cx_[:, 0], cx_[:, 1])[None, :]

    def whale():
        S(cv, CM([P(u, v) for u, v in ((0.44, 0.070), (0.505, 0.150), (0.545, 0.180), (0.520, 0.100), (0.48, 0.050))]), '#5a7a90', 0.012, 0.3, 0, 0.6)
        S(cv, body, stops(v_, [(-0.12, '#5f8aa6'), (-0.02, '#4a7896'), (0.045, '#86b0c8'), (0.085, '#eef8ff'), (0.16, '#c8dcea')]), 0.055, 0.35, 0, 0.7)
        for k in range(6):                                                    # grooves of the throat
            a = 0.052 + 0.018 * k
            cv.over('#34566e', TB([P(0.030 + 0.012 * k, a), P(0.16, a + 0.018), P(0.300 - 0.012 * k, a + 0.022)], [0.004, 0.0085, 0.004]) * body * 0.85)
        cv.over('#1c3a50', TB([P(-0.005, 0.020), P(0.08, 0.008), P(0.150, 0.034), P(0.185, 0.050)], [0.008, 0.011, 0.011, 0.006]) * body)
        S(cv, CM([P(u, v) for u, v in ((0.275, 0.070), (0.320, 0.150), (0.395, 0.245), (0.440, 0.262), (0.430, 0.190), (0.375, 0.080), (0.320, 0.045))]), '#7aa2b8', 0.018, 0.4, 0.4, 0.7)
        x, y = P(0.195, 0.022)
        cv.over('#f4fbff', ell(x, y, 0.017, 0.013))
        cv.over('#06121c', ell(x, y, 0.010))
    of_light(cv, whale, '#0750a8', '#f2ffff', 0.95, '#22b4ff', 1.0, 0.030, 0.95, 0.12)
    r = np.random.default_rng(5)
    pts = many([ell(0.10 + 0.8 * r.random(), 0.12 + 0.42 * r.random(), 0.0035 + 0.003 * r.random()) for _ in range(34)])
    cv.add('#9ff0ff', pts * 0.8)
    # --- the round stage with its forest of light
    S(cv, union(ell(0.50, 0.815, 0.385, 0.062), rect(0.115, 0.815, 0.885, 0.860), ell(0.50, 0.860, 0.385, 0.062)), '#153a46', 0.014, 0.5, 0.4, 0.6)
    cv.over('#0c5a50', ell(0.50, 0.812, 0.365, 0.050))
    cv.glow(ell(0.50, 0.812, 0.350, 0.040), '#28e8a8', 0.030, 0.55)
    cv.over('#8fffe0', ring(0.50, 0.812, 0.372, 0.054, 0.007) * 0.9)

    def forest():
        for x, b, s, k in ((0.335, 0.800, 0.200, 'pine'), (0.655, 0.798, 0.210, 'pine'), (0.425, 0.795, 0.185, 'round'), (0.570, 0.797, 0.195, 'round'), (0.495, 0.812, 0.225, 'pine'), (0.735, 0.812, 0.150, 'round'), (0.255, 0.815, 0.150, 'round'),
                           (0.380, 0.830, 0.140, 'pine'), (0.615, 0.832, 0.140, 'pine')):
            K.tree(cv, x, b, s, k, leaf='#8ad88a', trunk='#c8b89a')
    of_light(cv, forest, '#03694c', '#d8ffd8', 0.95, '#28ffa0', 0.55, 0.018, 0.9, 0.0)

    # --- the children
    def kids():
        kid(cv, 0.205, 1.055, 0.50, '#e8432e', '#2c3a66', '#2a1a12', '#c88a62', arms=[((-0.190, 0.56), (-0.180, 0.44)), ((0.200, 0.800), (0.225, 0.985))], hd=(0.0, 0.010))
        kid(cv, 0.400, 1.070, 0.405, '#ffc22e', '#7a3a5a', '#d8924a', '#eac0a0', arms=[((-0.185, 0.56), (-0.215, 0.44)), ((0.185, 0.55), (0.185, 0.43))], bunches='#e8432e', hd=(0.0, 0.010))
        kid(cv, 0.800, 1.065, 0.530, '#5a6ad8', '#3a3a44', '#120e0c', '#8a5a3a', arms=[((-0.185, 0.56), (-0.190, 0.44)), ((0.190, 0.57), (0.180, 0.44))], hd=(-0.012, 0.012), kind='bun')
    kc, ka = layer(cv, kids)
    cv.over(kc * 0.92, ka)
    rim = np.clip(ka - shift(ka, 0.004, 0.012), 0, 1) * (ka > 0.3)
    cv.add('#58e8ff', blur(rim, 0.002) * 0.70)
    return fin(cv, 'steel')


def gold_frame(cv, x0, y0, x1, y1, w=0.034, back=('#1b3560', '#070d1c')):
    """a gilt picture frame with a dark canvas; returns the mask of the canvas"""
    S(cv, rect(x0, y0, x1, y1), agrad('#ffe08a', '#96600f', 50), w * 0.45, 0.9, 0.5, 0.6)
    S(cv, sub(rect(x0 + w * 0.30, y0 + w * 0.30, x1 - w * 0.30, y1 - w * 0.30), rect(x0 + w * 0.72, y0 + w * 0.72, x1 - w * 0.72, y1 - w * 0.72)), '#c8861e', w * 0.2, 0.8, 0.0, 0.3, ow=0.005)
    m = rect(x0 + w, y0 + w, x1 - w, y1 - w)
    cv.over(rgrad((x0 + x1) / 2, (y0 + y1) / 2, 0.24, *back), m)
    cv.mul(sub(m, blur(shift(m, 0.010, 0.012), 0.008)), 0.6)
    for x in (x0, x1):
        for y in (y0, y1):
            S(cv, ell(x + (w * 0.5 if x == x0 else -w * 0.5), y + (w * 0.5 if y == y0 else -w * 0.5), w * 0.62), '#ffd870', w * 0.3, 0.9, 0.15, 0.55, ow=0.006)
    return m


@reg
def fb6_emulated_faculty_hall():
    """three old professors made of blue light lean out of their picture frames and argue"""
    cv = Canvas(7253)
    cv.fill(vgrad('#8a5430', '#57301a'))
    n = noise(cv.rng, 5, 4)
    cv.img = np.clip(cv.img * (0.86 + 0.28 * n[..., None]), 0, 1).astype(np.float32)
    for x in (-0.12, 0.215, 0.550, 0.885):                                    # wood panels
        S(cv, rrect(x, 0.02, x + 0.300, 0.985, 0.012), vgrad('#9a6038', '#643820'), 0.014, 0.35, 0.3, 0.5)
        S(cv, rrect(x + 0.034, 0.055, x + 0.266, 0.950, 0.008), vgrad('#7e4a2a', '#53301a'), -0.010, 0.2, 0.0, 0.3)
    A = gold_frame(cv, 0.075, 0.455, 0.385, 0.925)
    B = gold_frame(cv, 0.615, 0.455, 0.925, 0.925)
    D = gold_frame(cv, 0.340, 0.070, 0.660, 0.435)
    skin, cloth = '#c8c8c8', '#5a5a5a'

    def side(x0, d, beard, y=0.0):
        """a professor in profile, leaning out of the frame towards the middle; x0 = axis of the frame"""
        f = lambda u, v: (x0 + d * u, v + y)
        t = CM(L(f, [(-0.125, 0.95), (-0.115, 0.79), (-0.060, 0.690), (0.025, 0.645), (0.110, 0.660), (0.150, 0.730), (0.135, 0.82), (0.095, 0.95)])) * (YN < 0.888)
        S(cv, t, cloth, 0.040, 0.3, 0.0, 0.6)
        S(cv, TB(L(f, [(0.065, 0.600), (0.050, 0.685)]), [0.078, 0.095]), darken(skin, 0.2), 0.02, 0.1, 0, 0.4)
        S(cv, CM(L(f, [(-0.010, 0.665), (0.060, 0.690), (0.118, 0.660), (0.130, 0.705), (0.060, 0.735), (-0.015, 0.705)])), '#d8d8d8', 0.012, 0.2, 0.1, 0.5, ow=0.007)
        hx, hy = f(0.092, 0.560)
        s = 1.10
        q = lambda u, v: (hx + d * u * s, hy + v * s)
        KP.head(cv, hx, hy, s, d, skin)
        if beard:
            S(cv, CM(L(q, [(0.030, 0.034), (0.068, 0.036), (0.078, 0.062), (0.066, 0.110), (0.030, 0.150), (-0.010, 0.128), (-0.040, 0.075), (-0.044, 0.020), (-0.022, 0.026), (0.0, 0.050)])), '#ffffff', 0.020, 0.2, 0.1, 0.55, ow=0.007)
            cv.over('#101010', ell(*q(0.060, 0.056), 0.014 * s, 0.013 * s))
            KP.hair(cv, hx, hy, s, d, '#f4f4f4')
        else:
            cv.over('#101010', ell(*q(0.060, 0.051), 0.013 * s, 0.014 * s))
            KP.hair(cv, hx, hy, s, d, '#9a9a9a')
            S(cv, ell(*q(-0.082, -0.050), 0.040 * s), '#9a9a9a', 0.018, 0.3, 0.1, 0.55, ow=0.007)
        cv.over('#ffffff', ring(*q(0.044, -0.004), 0.023 * s, 0.023 * s, 0.0075))
        cv.over('#ffffff', line([q(0.020, -0.006), q(-0.014, -0.010)], 0.0070))

    def hand_finger(p, dr, col=skin, sc=0.10):
        """a fist with the index finger out"""
        g = XY(p[0], p[1], dr, sc, flip=1 if abs(dr) < 90 else -1)
        S(cv, TB(L(g, [(0.0, 0.0), (0.45, 0.02)]), [0.052, 0.062]), col, 0.018, 0.2, 0.2, 0.6, ow=0.007)
        S(cv, TB(L(g, [(0.40, -0.18), (0.80, -0.20), (1.18, -0.20)]), [0.026, 0.024, 0.019]), col, 0.009, 0.2, 0.1, 0.6, ow=0.007)
        for k in (0.02, 0.24):
            S(cv, TB(L(g, [(0.46, k), (0.66, k + 0.03)]), [0.024, 0.022]), col, 0.008, 0.2, 0.0, 0.5, ow=0.006)

    def left():
        side(0.230, 1, True)
        S(cv, TB([(0.235, 0.735), (0.330, 0.835), (0.445, 0.770)], [0.085, 0.078, 0.056]), '#707070', 0.026, 0.3, 0.3, 0.6)
        hand_finger((0.450, 0.765), 26)

    def right():
        side(0.770, -1, False)
        S(cv, TB([(0.765, 0.735), (0.665, 0.840), (0.585, 0.865)], [0.085, 0.078, 0.056]), '#707070', 0.026, 0.3, 0.3, 0.6)
        g = XY(0.580, 0.865, 178, 0.10, flip=-1)
        S(cv, TB(L(g, [(0.0, 0.0), (0.40, 0.05), (0.60, 0.05)]), [0.050, 0.060, 0.050]), skin, 0.018, 0.2, 0.2, 0.6, ow=0.007)
        for a in (-0.30, -0.10, 0.10):                                        # open palm
            S(cv, TB(L(g, [(0.55, 0.02 + a * 0.3), (0.85, -0.02 + a), (1.10, -0.10 + a)]), [0.024, 0.022, 0.017]), skin, 0.008, 0.2, 0.0, 0.55, ow=0.006)
        S(cv, TB(L(g, [(0.20, -0.20), (0.35, -0.52)]), [0.028, 0.022]), skin, 0.009, 0.2, 0.0, 0.55, ow=0.006)

    def middle():
        hx, hy, hr = 0.5, 0.262, 0.076
        S(cv, CM([(0.360, 0.480), (0.372, 0.372), (0.430, 0.338), (0.5, 0.330), (0.570, 0.338), (0.628, 0.372), (0.640, 0.480)]) * (YN < 0.404), '#3c3c3c', 0.030, 0.3, 0.0, 0.6)
        KP.bust(cv, 0.5, 0.372, 0.25, 0.130, hx, hy, hr, '#3c3c3c', skin, '#ffffff', 'bald', front=True, mood=2, body=False)
        for g in (-1, 1):                                                     # white hair at the sides, angry brows, eyes, moustache
            S(cv, CM([(hx + g * u, hy + v) for u, v in ((0.060, -0.040), (0.094, -0.030), (0.106, 0.012), (0.080, 0.040), (0.066, 0.004))]), '#ffffff', 0.012, 0.2, 0, 0.5, ow=0.006)
            cv.over('#ffffff', ell(hx + g * 0.028, hy - 0.004, 0.0175, 0.0150))
            cv.over('#101010', ell(hx + g * 0.025, hy + 0.001, 0.0100))
            cv.over('#181818', TB([(hx + g * 0.010, hy - 0.018), (hx + g * 0.030, hy - 0.032), (hx + g * 0.052, hy - 0.030)], [0.013, 0.015, 0.009]))
            S(cv, TB([(hx + g * 0.004, hy + 0.030), (hx + g * 0.028, hy + 0.032), (hx + g * 0.048, hy + 0.046)], [0.021, 0.021, 0.009]), '#ffffff', 0.008, 0.2, 0, 0.5, ow=0.005)
        cv.over('#101010', ell(hx, hy + 0.054, 0.018, 0.013))
        S(cv, CM([(hx + u, hy + v) for u, v in ((-0.074, -0.030), (-0.066, -0.072), (0, -0.090), (0.066, -0.072), (0.074, -0.030), (0, -0.052))]), '#3a3a3a', 0.012, 0.3, 0.0, 0.5, ow=0.006)
        S(cv, poly([(hx - 0.138, hy - 0.098), (hx - 0.010, hy - 0.142), (hx + 0.138, hy - 0.104), (hx + 0.008, hy - 0.058)]), '#565656', 0.008, 0.4, 0.3, 0.65, ow=0.008)
        cv.over('#ffffff', line([(hx, hy - 0.100), (hx + 0.104, hy - 0.094), (hx + 0.112, hy - 0.030)], 0.0100))
        S(cv, TB([(hx + 0.112, hy - 0.036), (hx + 0.114, hy + 0.004)], [0.012, 0.024]), '#ffffff', 0.006, 0.2, 0.0, 0.5, ow=0.005)
        for g in (-1, 1):                                                     # the arms lean on the lower bar, both hands go up
            arm = [(0.5 + g * 0.098, 0.392), (0.5 + g * 0.182, 0.420), (0.5 + g * 0.205, 0.318)]
            S(cv, TB(arm, [0.074, 0.070, 0.050]), '#5c5c5c', 0.022, 0.3, 0.3, 0.6)
            x, y = arm[-1]
            S(cv, TB([(x, y + 0.006), (x + g * 0.004, y - 0.030)], [0.044, 0.054]), skin, 0.016, 0.2, 0.1, 0.55, ow=0.006)
            for k in range(4):
                a = (k - 1.5) * 0.0145
                S(cv, TB([(x + a, y - 0.036), (x + a * 1.5 + g * 0.004, y - 0.076 + abs(k - 1.4) * 0.007)], [0.0175, 0.0135]), skin, 0.006, 0.2, 0.0, 0.55, ow=0.005)
            S(cv, TB([(x - g * 0.018, y - 0.010), (x - g * 0.046, y - 0.036)], [0.019, 0.015]), skin, 0.007, 0.2, 0.0, 0.55, ow=0.005)
    of_light(cv, middle, '#0a44b4', '#f8feff', 0.96, '#30a0ff', 0.60, 0.020, 0.78, 0.08)
    of_light(cv, left, '#0640b0', '#f4fdff', 0.96, '#30a8ff', 0.8, 0.024, 1.0, 0.08)
    of_light(cv, right, '#1a38b0', '#f0faff', 0.96, '#4a9aff', 0.8, 0.024, 1.0, 0.08)
    return fin(cv, 'steel')


@reg
def fb6_patent_concordat_office():
    """a gear drawn on parchment, sealed with a huge red seal, before a wall of pigeonholes"""
    cv = Canvas(7254)
    cv.fill(vgrad('#7a4a2a', '#54301a'))
    r = np.random.default_rng(11)
    gw, gh = 0.205, 0.172
    for i in range(-1, 6):
        for j in range(0, 6):
            x, y = 0.02 + i * gw + 0.055, 0.02 + j * gh
            m = rect(x + 0.012, y + 0.012, x + gw - 0.012, y + gh - 0.012)
            cv.over(vgrad('#120804', '#341a0c', y, y + gh), m)
            cv.mul(sub(m, blur(shift(m, 0.012, 0.018), 0.010)), 0.5)
            if r.random() < 0.72:                                             # rolls of paper, seen on their ends
                k = int(r.integers(2, 5))
                for q in range(k):
                    a, b = x + 0.045 + (q % 3) * 0.052 + 0.012 * (q > 2), y + gh - 0.040 - 0.040 * (q > 2)
                    S(cv, ell(a, b, 0.026), ('#f0e2bc', '#e2cf9e', '#f6ecd0')[q % 3], 0.008, 0.2, 0.2, 0.6, ow=0.006)
                    cv.over('#8a7048', ring(a, b, 0.014, 0.014, 0.006))
            else:
                for q in range(3):
                    S(cv, rrect(x + 0.026, y + gh - 0.034 - 0.028 * q, x + gw - 0.030 - 0.02 * q, y + gh - 0.014 - 0.028 * q, 0.004), ('#e8d8b0', '#c83a3a', '#dccaa0')[(q + i) % 3], 0.005, 0.2, 0.15, 0.5, ow=0.005)
    for i in range(-1, 6):
        S(cv, rect(0.02 + i * gw + 0.055 - 0.011, -0.05, 0.02 + i * gw + 0.055 + 0.011, 1.05), '#96603a', 0.008, 0.4, 0.2, 0.45, ow=0.006)
    for j in range(0, 7):
        S(cv, rect(-0.1, 0.02 + j * gh - 0.011, 1.1, 0.02 + j * gh + 0.011), '#a06a40', 0.008, 0.4, 0.2, 0.45, ow=0.006)
    cv.mul(np.ones_like(XN), 0.25)
    # --- parchment
    f = XY(0.445, 0.515, 6, 1.0)
    e = [(-0.350, -0.350), (-0.12, -0.358), (0.12, -0.348), (0.345, -0.355), (0.352, -0.12), (0.345, 0.12), (0.352, 0.345), (0.11, 0.338), (-0.12, 0.350), (-0.352, 0.340), (-0.345, 0.10), (-0.354, -0.12)]
    sheet = KP.robe_m(L(f, e))
    n = noise(cv.rng, 7, 4)
    pc = np.clip(rgrad(0.40, 0.42, 0.62, '#fff6dc', '#dcc48c') * (0.90 + 0.20 * n[..., None]), 0, 1).astype(np.float32)
    S(cv, sheet, pc, 0.010, 0.1, 0.6, 0.6)
    ink = '#23407e'
    gx, gy = f(-0.040, -0.030)
    gm = K.gear(gx, gy, 0.232, 12, hole=0.0)
    cv.over('#7a9ad8', gm * 0.22)
    cv.over(ink, outline_of(gm, 0.0055))
    for q, w in ((0.150, 0.010), (0.062, 0.013)):
        cv.over(ink, ring(gx, gy, q, q, w))
    for k in range(6):
        a = math.radians(60 * k + 6)
        cv.over(ink, ring(gx + 0.106 * math.cos(a), gy + 0.106 * math.sin(a), 0.027, 0.027, 0.0090))
    for a in (6, 96):                                                         # centre lines, dash and dot
        ca, sa = math.cos(math.radians(a)), -math.sin(math.radians(a))
        for t in np.arange(-0.285, 0.285, 0.058):
            cv.over('#c0392b', seg((gx + ca * t, gy + sa * t), (gx + ca * (t + 0.034), gy + sa * (t + 0.034)), 0.0075) * 0.9)
            cv.over('#c0392b', ell(gx + ca * (t + 0.046), gy + sa * (t + 0.046), 0.0045) * 0.9)
    p, q = f(-0.270, 0.268), f(0.080, 0.268)                                  # a dimension line
    cv.over(ink, seg(p, q, 0.0085))
    for z, d in ((p, 1), (q, -1)):
        g = XY(z[0], z[1], 6, d)
        cv.over(ink, poly(L(g, [(0, 0), (0.045, -0.018), (0.045, 0.018)])))
        cv.over(ink, seg(g(0, -0.030), g(0, 0.024), 0.0080))
    # --- ribbon and seal
    sx, sy, sr = 0.735, 0.690, 0.165
    for pts, col in (([(sx - 0.01, sy + 0.04), (sx - 0.095, sy + 0.150), (sx - 0.135, sy + 0.265)], '#a81a26'), ([(sx + 0.01, sy + 0.04), (sx + 0.070, sy + 0.150), (sx + 0.125, sy + 0.250)], '#c4202c')):
        (xa, ya), (xb, yb) = pts[1], pts[2]
        q = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / q, (yb - ya) / q
        t = sub(line(pts, 0.100, round_caps=False), poly([(xb + ux * 0.02 - uy * 0.06, yb + uy * 0.02 + ux * 0.06), (xb - ux * 0.050, yb - uy * 0.050), (xb + ux * 0.02 + uy * 0.06, yb + uy * 0.02 - ux * 0.06)]))
        S(cv, t, col, 0.014, 0.5, 0.45, 0.6)
        for o in (-0.036, 0.036):
            cv.over('#ffd878', line([(a - uy * o, b + ux * o) for a, b in pts], 0.0090, round_caps=False) * t * 0.95)
    wax = CM([(sx + sr * (1 + 0.075 * math.sin(5 * a + 0.6) + 0.045 * math.sin(3 * a + 2.0)) * math.cos(a), sy + sr * (1 + 0.075 * math.sin(5 * a + 0.6) + 0.045 * math.sin(3 * a + 2.0)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)])
    S(cv, wax, agrad('#ff4a44', '#96101c', 55), 0.040, 0.9, 0.6, 0.6)
    S(cv, ell(sx, sy, sr * 0.74), '#c01c26', -0.014, 0.5, 0.0, 0.45, ow=0.007)
    S(cv, K.gear(sx, sy, sr * 0.60, 9, hole=0.0), '#e8322f', 0.014, 0.8, 0.3, 0.5, ow=0.006)
    S(cv, star(sx, sy + 0.002, sr * 0.36, 5), '#ff7a6a', 0.010, 0.8, 0.3, 0.5, ow=0.006)
    return fin(cv, 'steel')


@reg
def fb6_orbital_solarium_gardens():
    """a bench under a blossoming tree, a pond that lets go of its drops, mirrors above that send the sun down"""
    cv = Canvas(7255)
    cv.fill(stops(YN, [(0.0, '#0b1c46'), (0.17, '#1c4a80'), (0.34, '#7cc6c0'), (0.55, '#e2f6c8'), (0.70, '#fdfce0')]))
    K.stars(cv, 40, region=lambda x, y: y < 0.16)
    for x0, x1, a, b in ((0.10, 0.32, -0.04, 0.38), (0.40, 0.62, 0.30, 0.74), (0.70, 0.92, 0.66, 1.10)):      # the light they send down
        cv.add('#fff0a8', blur(poly([(x0, 0.16), (x1, 0.16), (b, 0.85), (a, 0.85)]), 0.012) * np.clip(1.25 - YN, 0, 1) * 0.42)
    # --- three mirrors on a truss
    S(cv, seg((-0.1, 0.075), (1.1, 0.075), 0.020), '#93a4b8', 0.007, 0.7, 0.2, 0.5, ow=0.006)
    for x in (0.215, 0.515, 0.815):
        S(cv, seg((x, 0.07), (x, 0.15), 0.022), '#75869a', 0.008, 0.7, 0.2, 0.5, ow=0.006)
        q = [(x - 0.105, 0.105), (x + 0.115, 0.085), (x + 0.125, 0.190), (x - 0.120, 0.215)]
        S(cv, poly(q), '#5c6c80', 0.010, 0.7, 0.35, 0.6)
        inn = poly([quadpt(q, u, v) for u, v in ((0.07, 0.13), (0.93, 0.13), (0.93, 0.87), (0.07, 0.87))])
        cv.over(agrad('#fffbe0', '#f0b040', 40), inn)
        cv.over('#ffffff', poly([quadpt(q, u, v) for u, v in ((0.16, 0.13), (0.36, 0.13), (0.24, 0.87), (0.07, 0.87))]) * 0.8)
        cv.glow(inn, '#ffe48a', 0.028, 0.55)
    # --- lawn
    n = noise(cv.rng, 12, 3)
    yl = 0.660 + 0.10 * (XN - 0.42) ** 2
    lawn = np.clip((YN - yl) / 0.006 + 0.5, 0, 1).astype(np.float32)
    cv.over(np.clip(stops(YN, [(0.66, '#a6dc5c'), (0.80, '#5fb544'), (1.0, '#2a7c38')]) * (0.88 + 0.24 * n[..., None]), 0, 1).astype(np.float32), lawn)
    for x, s in ((0.60, 0.10), (0.69, 0.13), (0.94, 0.12)):
        K.tree(cv, x, 0.675, s, 'round', leaf='#5fae4a')
    # --- the pond
    px, py, rx, ry = 0.690, 0.835, 0.255, 0.090
    S(cv, ell(px, py, rx + 0.030, ry + 0.026), '#c8c2b0', 0.014, 0.3, 0.3, 0.5)
    for k in range(20):
        a = 2 * math.pi * k / 20
        S(cv, ell(px + (rx + 0.016) * math.cos(a), py + (ry + 0.013) * math.sin(a), 0.030, 0.021), ('#d8d2c2', '#b4ae9e', '#c8c0ac')[k % 3], 0.010, 0.3, 0.1, 0.5, ow=0.006)
    w = ell(px, py, rx, ry)
    cv.over(vgrad('#bff0fa', '#1b78b8', py - ry, py + ry), w)
    cv.over('#ffffff', (ring(px - 0.03, py + 0.004, 0.105, 0.032, 0.007) + ring(px - 0.03, py + 0.004, 0.165, 0.054, 0.006)).clip(0, 1) * w * 0.65)

    def drop(x, y, r):
        d = np.hypot(XN - x, YN - y) / r
        cv.mul(blur(ell(x + r * 0.2, y + r * 0.3, r), 0.008) * 0.6, 0.25)
        cv.over(stops(d, [(0.0, '#aeeaff'), (0.55, '#4fb4ec'), (0.88, '#1a6cc0'), (1.0, '#0e4a96')]), ell(x, y, r))
        cv.add('#e8ffff', blur(ell(x + r * 0.25, y + r * 0.40, r * 0.45, r * 0.30), r * 0.14) * 0.75)
        cv.over('#ffffff', rot(ell(x - r * 0.36, y - r * 0.42, r * 0.30, r * 0.18), 35, x - r * 0.36, y - r * 0.42))
    for x, y, r_ in ((0.655, 0.735, 0.062), (0.795, 0.640, 0.072), (0.665, 0.535, 0.050), (0.800, 0.455, 0.042), (0.715, 0.385, 0.030), (0.880, 0.560, 0.030), (0.615, 0.630, 0.026), (0.845, 0.350, 0.022)):
        drop(x, y, r_)
    # --- tree: trunk, boughs, blossom
    bark = '#7a4a34'
    S(cv, TB([(0.175, 0.870), (0.190, 0.760), (0.165, 0.650), (0.205, 0.540), (0.250, 0.430)], [0.115, 0.066, 0.060, 0.056, 0.040]), bark, 0.022, 0.2, 0.3, 0.6)
    for p, wd in (([(0.185, 0.590), (0.120, 0.500), (0.085, 0.420)], [0.045, 0.034, 0.022]), ([(0.205, 0.560), (0.310, 0.490), (0.400, 0.450)], [0.045, 0.034, 0.022])):
        S(cv, TB(p, wd), bark, 0.014, 0.2, 0.2, 0.6)
    blossom(cv, [(0.075, 0.465, 0.085), (0.450, 0.455, 0.088), (0.130, 0.350, 0.105), (0.380, 0.350, 0.105), (0.250, 0.285, 0.110), (0.195, 0.430, 0.100), (0.330, 0.445, 0.098)], 8)
    for x, y in ((0.36, 0.60), (0.46, 0.66), (0.29, 0.655), (0.53, 0.585), (0.42, 0.565), (0.10, 0.63)):      # petals in the air
        cv.over('#ffb8d4', rot(ell(x, y, 0.012, 0.007), 30, x, y))
    # --- bench with a cat
    dk = '#46566a'
    for x in (0.275, 0.505):
        S(cv, TB([(x, 0.700), (x + 0.004, 0.800), (x + 0.004, 0.905)], [0.024, 0.026, 0.026]), dk, 0.010, 0.6, 0.3, 0.6)
    for y in (0.708, 0.750):
        S(cv, rrect(0.235, y, 0.545, y + 0.030, 0.010), '#d8883c', 0.010, 0.4, 0.25, 0.55, ow=0.007)
    S(cv, poly([(0.240, 0.805), (0.540, 0.805), (0.562, 0.842), (0.218, 0.842)]), '#e89a4a', 0.010, 0.4, 0.4, 0.55, ow=0.007)
    S(cv, rect(0.218, 0.842, 0.562, 0.858), '#a05a24', 0.005, 0.3, 0.2, 0.4, ow=0.006)
    cat = CM([(0.415, 0.822), (0.400, 0.785), (0.420, 0.752), (0.448, 0.742), (0.462, 0.700), (0.476, 0.722), (0.497, 0.722), (0.508, 0.700), (0.518, 0.745), (0.505, 0.778), (0.512, 0.822)])
    S(cv, cat, '#3a3440', 0.020, 0.4, 0.3, 0.55, ow=0.007)
    S(cv, TB([(0.410, 0.815), (0.380, 0.820), (0.365, 0.850), (0.372, 0.880)], [0.020, 0.018, 0.016, 0.012]), '#3a3440', 0.008, 0.3, 0.2, 0.5, ow=0.006)
    return fin(cv, 'steel')


@reg
def fb6_atomic_refit_bay():
    """an old rusty hull goes through a thin plane of light and comes out bright and new"""
    cv = Canvas(7256)
    cv.fill(rgrad(0.52, 0.50, 0.75, '#2a4a66', '#070c14', 0.85))
    for x in (-0.02, 0.23, 0.77, 1.02):                                       # ribs of the bay
        S(cv, seg((x, -0.05), (x + (x - 0.5) * 0.16, 1.05), 0.045), '#1d2c3e', 0.014, 0.4, 0.2, 0.4)
    cx, yc = 0.530, 0.500
    xs = [-0.10, 0.02, 0.15, 0.30, 0.45, 0.60, 0.72, 0.81, 0.880, 0.920, 0.940]
    hs = [0.170, 0.195, 0.212, 0.222, 0.225, 0.215, 0.190, 0.150, 0.095, 0.045, 0.0]
    hw = np.interp(XN[0], xs, hs)[None, :] + 1e-4
    hw = cv2.GaussianBlur(np.repeat(hw, 2, 0).astype(np.float32), (0, 0), 6)[:1]
    v = (YN - yc) / hw
    hull = np.clip((1 - np.abs(v)) * hw / 0.004 + 0.5, 0, 1).astype(np.float32) * (XN < 0.938)
    rxh = 0.075                                                               # half width of the cut, the ring is seen at a slant
    bow = cx - rxh * np.sqrt(np.clip(1 - v * v, 0, 1))                        # where the new hull leaves the light
    oldm, newm = hull * (XN < cx), hull * np.clip((XN - bow) / 0.004 + 0.5, 0, 1).astype(np.float32)
    # --- the old half: rust, pits, a patch, a hole, a torn fin
    n, n2 = noise(cv.rng, 9, 4), noise(cv.rng, 26, 2)
    S(cv, poly([(0.03, 0.330), (0.045, 0.165), (0.110, 0.150), (0.125, 0.200), (0.165, 0.185), (0.250, 0.300)]), '#7a3c1c', 0.014, 0.1, 0.4, 0.6)
    t = np.clip(0.55 * n + 0.45 * n2 + 0.05, 0, 1)
    rust = stops(t, [(0.25, '#4a2412'), (0.42, '#8a4218'), (0.55, '#c4682a'), (0.66, '#e29a50'), (0.8, '#8a5a3a')])
    rust = np.clip(rust * (1.18 - 0.62 * np.clip(v * 0.7 + 0.35, 0, 1))[..., None], 0, 1).astype(np.float32)
    S(cv, oldm, rust, 0.030, 0.05, 0.5, 0.6)
    for x in (0.135, 0.295):
        cv.mul(rect(x - 0.005, 0, x + 0.005, 1) * oldm, 0.6)
    S(cv, poly([(0.150, 0.375), (0.255, 0.365), (0.262, 0.465), (0.158, 0.470)]) * oldm, '#7c8478', 0.008, 0.2, 0.2, 0.55, ow=0.007)
    for x, y in ((0.165, 0.390), (0.243, 0.380), (0.248, 0.452), (0.172, 0.456)):
        cv.over('#2a2420', ell(x, y, 0.0075))
    r = np.random.default_rng(31)
    for x, y, q in ((0.085, 0.545, 0.034), (0.345, 0.590, 0.036), (0.200, 0.625, 0.026), (0.335, 0.395, 0.022), (0.090, 0.415, 0.022), (0.265, 0.545, 0.016), (0.150, 0.560, 0.014), (0.380, 0.480, 0.015), (0.050, 0.620, 0.018)):
        m = CM([(x + q * (0.8 + 0.4 * r.random()) * math.cos(a), y + q * (0.7 + 0.4 * r.random()) * math.sin(a)) for a in np.linspace(0, 6.28, 9)[:-1]])
        cv.over('#e8a868', shift(m, 0.005, 0.007) * oldm * 0.55)
        cv.over('#180a06', m * oldm)
    for x, l in ((0.10, 0.12), (0.36, 0.13), (0.215, 0.09)):                  # streaks
        cv.mul(blur(TB([(x, 0.56), (x + 0.004, 0.56 + l)], [0.022, 0.006]), 0.004) * oldm, 0.45)
    # --- the ring: far side behind the new hull, the plane of light, near side before the old hull
    R, rr, tw = 0.385, 0.128, 0.056
    ringm = ring(cx, yc, rr, R, tw)
    metal = agrad('#dfe8f0', '#4c5c70', 55)
    S(cv, ringm * (XN >= cx), metal, 0.024, 0.8, 0.4, 0.6)
    pl = ell(cx, yc, rr - tw * 0.45, R - tw * 0.45)
    cv.glow(pl, '#38d8ff', 0.045, 0.75)
    cv.over(hgrad('#58e0ff', '#c8faff', cx - rr, cx + rr), pl * 0.62)
    # --- the new half: chrome
    chrome = stops(v, [(-1.0, '#7f98b4'), (-0.80, '#e8f4ff'), (-0.55, '#ffffff'), (-0.28, '#a8c8ea'), (-0.04, '#6a90ba'), (0.03, '#14243a'), (0.16, '#42566e'), (0.42, '#a8bccf'), (0.66, '#f2f8ff'), (0.85, '#8a9eb4'), (1.0, '#2c3a4c')])
    S(cv, newm, chrome, 0.026, 0.8, 0.5, 0.65)
    for x in (0.640, 0.770):
        q = np.interp(x, xs, hs)
        m = arc(x - 0.012, yc, 0.050, q, -88, 88, 0.008) * newm
        cv.mul(m, 0.35)
    for x, q in ((0.582, 0.034), (0.690, 0.034), (0.795, 0.028)):
        S(cv, ell(x, 0.435, q * 1.35), '#dfe8f2', 0.010, 0.9, 0.2, 0.55, ow=0.006)
        S(cv, ell(x, 0.435, q), agrad('#ffe9a8', '#ff9e2e', 60), 0.008, 0.9, 0.0, 0.5, ow=0.005)
    edge = outline_of(newm, 0.007) * (XN < cx + 0.01)
    cv.glow(edge, '#7ff0ff', 0.018, 1.0)
    cv.over('#f4ffff', edge)
    S(cv, ringm * (XN < cx), metal, 0.024, 0.8, 0.5, 0.6)
    for a in range(-150, 181, 30):                                            # lamps on the ring
        x, y = cx + rr * math.cos(math.radians(a + 15)), yc + R * math.sin(math.radians(a + 15))
        if x > cx and abs(y - yc) < 0.24:
            continue
        cv.glow(ell(x, y, 0.012), '#58e8ff', 0.016, 0.8)
        cv.over('#e8ffff', ell(x, y, 0.0115))
    spark(cv, 0.822, 0.392, 0.100, '#ffffff', 1.0)
    return fin(cv, 'steel')


@reg
def fb4_mercury_thermoelectric_terraces():
    """a crater on the line between day and night: its terraces carry ribbed panels from the furnace into the frost"""
    cv = Canvas(7257)
    hz = 0.330
    n, n2 = noise(cv.rng, 7, 4), noise(cv.rng, 24, 2)
    hot = stops(np.hypot(XN - 0.215, YN - 0.175), [(0.0, '#fffdf0'), (0.15, '#ffe88a'), (0.26, '#ffae34'), (0.42, '#f06a16'), (0.70, '#a42e08')])
    cold = stops(YN, [(0.0, '#02040f'), (hz, '#102a66')])
    w = np.clip((XN - 0.47) / 0.13, 0, 1)
    cv.fill((hot * (1 - w[..., None]) + cold * w[..., None]).astype(np.float32))
    K.stars(cv, 90, region=lambda x, y: x > 0.60 and y < hz)
    cv.glow(ell(0.215, 0.175, 0.12), '#fff4b0', 0.07, 1.0)
    cv.over('#fffef4', ell(0.215, 0.175, 0.118, None, 1.4))
    ground = lambda k: np.clip((C('#f08a2c') * (1 - w[..., None]) + C('#24408c') * w[..., None]) * (k * (0.66 + 0.46 * n + 0.22 * n2))[..., None], 0, 1).astype(np.float32)
    gm = np.clip((YN - hz - 0.012 * np.sin(XN * 11) - 0.010 * np.sin(XN * 23 + 1)) / 0.005 + 0.5, 0, 1).astype(np.float32)
    cv.over(ground(1.0), gm)
    from kit_props import craters
    craters(cv, [(0.070, 0.400, 0.050, 0.012), (0.930, 0.410, 0.055, 0.013), (0.62, 0.360, 0.035, 0.007), (0.36, 0.362, 0.030, 0.006)], 0.9)
    grad_ = stops(XN, [(0.05, '#fff8b8'), (0.18, '#ffd23e'), (0.33, '#ff8a1e'), (0.445, '#f0342c'), (0.535, '#b428c8'), (0.64, '#5a48ff'), (0.80, '#2ea0ff'), (0.95, '#c4f4ff')])
    # --- from outside to inside: flank, inner walls, floor;  an ellipse = (centre y, rx, ry)
    E = [((0.655, 0.485, 0.312), (0.585, 0.415, 0.222)), ((0.585, 0.415, 0.222), (0.638, 0.318, 0.150)), ((0.641, 0.290, 0.134), (0.684, 0.205, 0.088)), ((0.687, 0.180, 0.076), (0.722, 0.110, 0.044))]
    cv.mul(blur(ell(0.515, 0.675, 0.490, 0.315), 0.020), 0.35)

    def wall(o, i, N, ribs, lit):
        """the ring between two ellipses, carrying N panels"""
        lo, hi = np.zeros_like(XN), np.ones_like(XN)
        for _ in range(12):                                                   # how far between the two each picture point lies
            s = 0.5 * (lo + hi)
            f = ((XN - 0.5) / (o[1] + (i[1] - o[1]) * s)) ** 2 + ((YN - (o[0] + (i[0] - o[0]) * s)) / (o[2] + (i[2] - o[2]) * s)) ** 2
            lo, hi = np.where(f < 1, s, lo), np.where(f < 1, hi, s)
        s = 0.5 * (lo + hi)
        ph = np.arctan2((YN - (o[0] + (i[0] - o[0]) * s)) / (o[2] + (i[2] - o[2]) * s), (XN - 0.5) / (o[1] + (i[1] - o[1]) * s))
        m = sub(ell(0.5, o[0], o[1], o[2]), ell(0.5, i[0], i[1], i[2]))
        S(cv, m, ground(0.72), 0.008, 0.0, 0.0, 0.5)
        q = (ph / (2 * math.pi) * N) % 1.0
        gap = 0.10
        pan = np.clip(np.minimum(q - gap, 1 - gap - q) / 0.03 + 0.5, 0, 1) * np.clip(np.minimum(s - 0.10, 0.90 - s) / 0.05 + 0.5, 0, 1) * m
        rib = 0.5 - 0.5 * np.cos(2 * math.pi * ribs * (q - gap) / (1 - 2 * gap))
        side = 1.0 + lit * np.sin(ph)                                         # front or back wall
        cv.mul(shift(pan.astype(np.float32), 0.006, 0.010) * m, 0.5)
        cv.over(np.clip(grad_ * ((0.48 + 0.70 * rib) * side)[..., None], 0, 1).astype(np.float32), pan.astype(np.float32))
        cv.glow((pan * rib).astype(np.float32), '#ff7a20', 0.010, 0.0)
    wall(E[0][0], E[0][1], 22, 2, -0.12)
    wall(E[1][0], E[1][1], 20, 2, -0.10)
    crest = ring(0.5, 0.585, 0.415, 0.222, 0.022)
    S(cv, crest, stops(XN, [(0.05, '#fffbe0'), (0.45, '#ffe0c0'), (0.60, '#d8d0ff'), (0.95, '#eafaff')]), 0.008, 0.8, 0.35, 0.65, ow=0.008)
    for k in (2, 3):
        (a, b) = E[k]
        S(cv, ell(0.5, a[0] - 0.003, a[1] + 0.028, a[2] + 0.016), ground(1.05), 0.006, 0.0, 0.0, 0.5, ow=0.006)
        wall(a, b, (16, 12)[k - 2], 2, -0.08)
    f = E[3][1]
    cv.over(ground(0.55), ell(0.5, *f[:1], f[1], f[2]))
    S(cv, ring(0.5, f[0], f[1], f[2], 0.012), '#dfe8f4', 0.005, 0.8, 0.0, 0.6, ow=0.006)
    # --- the power house in the middle: half gold, half ice
    cv.glow(ell(0.5, 0.716, 0.085, 0.030), '#ffffff', 0.030, 0.75)
    S(cv, ell(0.5, 0.722, 0.086, 0.033), hgrad('#ff9a2a', '#3a7af0', 0.47, 0.53), 0.012, 0.7, 0.4, 0.65)
    S(cv, union(ell(0.5, 0.708, 0.056, 0.036) * band(-1, 0.710), ell(0.5, 0.710, 0.056, 0.020)), hgrad('#fff2b0', '#d0f2ff', 0.47, 0.53), 0.014, 0.8, 0.2, 0.65)
    return fin(cv, 'violet')


@reg
def fb4_mercury_photovoltaic_barrens():
    """a rover unrolls dark blue solar carpet over bare ground under a giant sun"""
    cv = Canvas(7258)
    hz, vx = 0.430, 0.60
    sx, sy = 0.655, 0.205
    d = np.hypot(XN - sx, YN - sy)
    cv.fill(stops(d, [(0.0, '#ffffff'), (0.16, '#fff8d8'), (0.27, '#ffd878'), (0.42, '#d88a34'), (0.65, '#5a2a12'), (0.95, '#1a0c08')]))
    K.rays(cv, sx, sy, '#fff2c0', n=14, strength=0.35, length=0.8)
    cv.over('#ffffff', ell(sx, sy, 0.150, None, 1.4))
    hz_ = CM([(-0.2, hz + 0.02), (-0.05, hz - 0.030), (0.10, hz - 0.012), (0.22, hz - 0.045), (0.33, hz - 0.008), (0.46, hz + 0.004), (0.80, hz + 0.0), (0.92, hz - 0.030), (1.1, hz - 0.02), (1.2, hz + 0.05), (0.5, hz + 0.05)])
    cv.over('#7a4a2a', hz_)
    n = noise(cv.rng, 16, 3)
    g = np.clip(stops(YN, [(hz, '#f2d2a0'), (0.60, '#d8a870'), (1.0, '#a87444')]) * (0.86 + 0.28 * n[..., None]), 0, 1).astype(np.float32)
    cv.over(g, band(hz, 1.2))
    from kit_props import craters
    craters(cv, [(0.10, 0.525, 0.05, 0.011), (0.86, 0.560, 0.06, 0.014), (0.25, 0.945, 0.10, 0.028), (0.80, 0.955, 0.13, 0.034), (0.50, 0.480, 0.04, 0.007)], 0.8)
    pz = lambda y: (y - hz) / (0.9 - hz)

    def carpet(y0, y1, x1=1.3, x0=-0.4, cells=0.105):
        m = rect(x0, y0, x1, y1)
        cv.mul(blur(shift(m, 0, 0.010 * pz(y1) + 0.002), 0.006), 0.4)
        cv.over(vgrad('#3a62c8', '#13256a', y0, y1), m)
        lm = Z()
        for k in range(-16, 17):                                              # joints that run into the distance
            xa, xb = vx + k * cells * pz(y0) * 1.0, vx + k * cells * pz(y1) * 1.0
            lm = np.maximum(lm, line([(xa, y0), (xb, y1)], 0.006 * (0.4 + 0.6 * pz(y1)), round_caps=False))
        for t in (0.33, 0.68):
            lm = np.maximum(lm, rect(-0.4, y0 + (y1 - y0) * t - 0.0025, 1.4, y0 + (y1 - y0) * t + 0.0025))
        cv.over('#9ec4ff', lm * m * 0.75)
        cv.add('#ffffff', m * np.exp(-((XN - vx - 0.04) / (0.07 + 0.10 * pz(y1))) ** 2) * 0.30)
    for y0, y1 in ((0.452, 0.462), (0.480, 0.498), (0.526, 0.558), (0.600, 0.655)):
        carpet(y0, y1)
    # --- the strip that is being laid, and its roll
    yn, yf = 0.905, 0.765
    kf = (yf - hz) / (yn - hz)
    rx, ry, rr = 0.365, yn - 0.128, 0.128
    fx, fy, fr = vx + (rx - vx) * kf, hz + (ry - hz) * kf, rr * kf
    carpet(yf, yn, rx + 0.02)
    cv.mul(blur(ell(rx + 0.06, yn - 0.010, 0.15, 0.030), 0.014), 0.55)
    # --- the rover: frame, wheels, cream body, orange back, a mast with two eyes that look back at the roll
    S(cv, line([(0.560, 0.700), (0.470, 0.690), (fx + 0.01, fy)], 0.026), '#7a8694', 0.009, 0.7, 0.3, 0.6)
    for x in (0.600, 0.735, 0.870):
        S(cv, ell(x + 0.012, 0.800, 0.056), '#2a2c32', 0.014, 0.3, 0.2, 0.5)
    S(cv, poly([(fx, fy - fr), (rx, ry - rr), (rx + rr * 0.9, ry + rr * 0.45), (rx, ry + rr), (rx - rr * 0.2, ry + rr), (fx - fr * 0.7, fy - fr * 0.7)]), '#274a9c', 0.010, 0.5, 0.0, 0.5)
    side_ = np.clip(union(ell(rx, ry, rr), ell(fx, fy, fr), poly([(rx - rr * 0.70, ry - rr * 0.72), (fx - fr * 0.70, fy - fr * 0.72), (fx + fr * 0.72, fy + fr * 0.70), (rx + rr * 0.72, ry + rr * 0.70)])), 0, 1)
    S(cv, side_, agrad('#5a86e8', '#101f5c', 60), 0.030, 0.7, 0.45, 0.6)
    S(cv, ell(rx, ry, rr), '#dfe6f0', 0.008, 0.3, 0.0, 0.5, ow=0.007)
    a = np.arctan2(YN - ry, XN - rx) / (2 * math.pi)
    q = np.hypot(XN - rx, YN - ry) / rr
    turns = 0.5 + 0.5 * np.cos(2 * math.pi * (q * 4.0 - a))
    cv.over('#1c3a92', ell(rx, ry, rr * 0.965) * np.clip((turns - 0.30) * 4, 0, 1))
    S(cv, ell(rx, ry, rr * 0.26), '#f0a030', 0.012, 0.7, 0.2, 0.6, ow=0.007)
    S(cv, line([(rx, ry), (0.500, 0.745), (0.590, 0.740)], 0.030), '#9aa8b8', 0.011, 0.8, 0.35, 0.6)
    S(cv, poly([(0.545, 0.640), (0.915, 0.640), (0.935, 0.700), (0.900, 0.765), (0.560, 0.765), (0.535, 0.700)]), vgrad('#fff8e6', '#cdbb98', 0.64, 0.77), 0.022, 0.7, 0.4, 0.6)
    S(cv, poly([(0.545, 0.640), (0.660, 0.640), (0.650, 0.765), (0.560, 0.765), (0.535, 0.700)]), '#f08a28', 0.018, 0.6, 0.0, 0.5)
    S(cv, rrect(0.690, 0.660, 0.900, 0.712, 0.014), '#1d3a72', 0.010, 0.8, 0.0, 0.5, ow=0.007)
    S(cv, line([(0.745, 0.640), (0.745, 0.535)], 0.028), '#9aa8b8', 0.010, 0.8, 0.3, 0.6)
    S(cv, rrect(0.655, 0.455, 0.830, 0.548, 0.030), '#fdf4de', 0.020, 0.7, 0.4, 0.6)
    for x in (0.700, 0.778):
        S(cv, ell(x, 0.502, 0.031), '#1a2436', 0.010, 0.9, 0.1, 0.6, ow=0.006)
        cv.over('#6ad0ff', ell(x - 0.008, 0.506, 0.017))
        cv.over('#ffffff', ell(x - 0.013, 0.495, 0.008))
    for x in (0.590, 0.725, 0.860):
        S(cv, ell(x, 0.835, 0.066), '#3a3c44', 0.016, 0.4, 0.45, 0.6)
        S(cv, ell(x, 0.835, 0.036), '#d8dee6', 0.012, 0.7, 0.0, 0.55, ow=0.007)
        cv.over('#4a505c', ell(x, 0.835, 0.011))
    for x, y, q in ((0.95, 0.885, 0.030), (0.515, 0.905, 0.024)):
        cv.over('#f6dcb0', blur(ell(x, y, q * 1.5, q), 0.010) * 0.55)
    return fin(cv, 'violet')


def spiderbot(cv, x, y, s, col='#f6f4ee', look=(0.0, 0.0), arms=None, d=1, belt='#ff8a24', knee='#ff9a34'):
    """A six-legged machine seen from the front: domed body with one big lens; (x, y) = middle of the body.  arms = points where the two front legs reach."""
    P = lambda u, v: (x + u * s, y + v * s)
    steel = '#46526a'
    ow = max(0.005, 0.02 * s)
    cv.mul(blur(ell(x + 0.06 * s, y + 0.34 * s, 0.50 * s, 0.13 * s), 0.05 * s), 0.5)
    legs = [((0.20, 0.02), (0.44, -0.30), (0.56, 0.16)), ((0.20, 0.06), (0.50, -0.12), (0.66, 0.32)), ((0.14, 0.10), (0.36, 0.02), (0.42, 0.46))]
    for k, (a, b, c) in enumerate(legs):
        for g in (-1, 1):
            if arms and k == 2:
                continue
            S(cv, TB([P(g * a[0], a[1]), P(g * b[0], b[1]), P(g * c[0], c[1])], [0.075 * s, 0.075 * s, 0.040 * s]), steel, 0.022 * s, 0.7, 0.3, 0.6, ow=ow)
            S(cv, ell(*P(g * b[0], b[1]), 0.060 * s), knee, 0.02 * s, 0.7, 0.0, 0.5, ow=ow)
    S(cv, CM(L(P, [(0, -0.30), (0.17, -0.27), (0.29, -0.13), (0.31, 0.04), (0.20, 0.17), (0, 0.21), (-0.20, 0.17), (-0.31, 0.04), (-0.29, -0.13), (-0.17, -0.27)])), agrad(lighten(col, 0.25), darken(col, 0.30), 60), 0.09 * s, 0.7, 0.4, 0.6, ow=ow)
    cv.over(belt, CM(L(P, [(-0.29, -0.13), (0, -0.20), (0.29, -0.13), (0.30, -0.03), (0, -0.095), (-0.30, -0.03)])) * 0.95)
    ex, ey = P(0.05 * look[0], 0.045 + 0.03 * look[1])
    S(cv, ell(ex, ey, 0.125 * s), '#1a2030', 0.03 * s, 0.9, 0.0, 0.6, ow=ow)
    cv.over('#48d8ff', ell(ex + 0.035 * s * look[0], ey + 0.03 * s * look[1], 0.075 * s))
    cv.over('#ffffff', ell(ex - 0.035 * s, ey - 0.045 * s, 0.030 * s))
    for g in (-1, 1):
        S(cv, TB([P(g * 0.10, -0.27), P(g * 0.15, -0.42)], [0.028 * s, 0.020 * s]), steel, 0.006, 0.6, 0.0, 0.5, ow=ow)
        S(cv, ell(*P(g * 0.15, -0.43), 0.034 * s), '#ff5a3a', 0.012 * s, 0.8, 0.0, 0.5, ow=ow)
    if arms:
        for g, q in zip((-1, 1), arms):
            e = P(g * 0.36, 0.02)
            S(cv, TB([P(g * 0.15, 0.10), (0.5 * (e[0] + q[0]) + g * 0.10 * s, 0.5 * (e[1] + q[1])), q], [0.080 * s, 0.080 * s, 0.050 * s]), steel, 0.022 * s, 0.7, 0.3, 0.6, ow=ow)
            S(cv, ell(q[0], q[1], 0.045 * s), knee, 0.018 * s, 0.7, 0.1, 0.55, ow=ow)


@reg
def fb4_mercury_assembler_fields():
    """machines that build their own kind lay solar tiles: one, two, four, eight"""
    cv = Canvas(7259)
    hz = 0.175
    cv.fill('#0a0508')
    cv.glow(ell(0.790, 0.165, 0.10), '#ffb040', 0.11, 1.3)
    cv.glow(ell(0.790, 0.165, 0.09), '#fff0b0', 0.035, 1.2)
    cv.over('#ffffff', ell(0.790, 0.165, 0.092, None, 1.3))
    n = noise(cv.rng, 13, 4)
    g = np.clip(stops(YN, [(hz, '#f0b060'), (0.42, '#c8803c'), (1.0, '#8a4a22')]) * (0.80 + 0.40 * n[..., None]), 0, 1).astype(np.float32)
    gm = np.clip((YN - hz - 0.012 * np.sin(XN * 9 + 1)) / 0.005 + 0.5, 0, 1).astype(np.float32)
    cv.over(g, gm)
    from kit_props import craters
    craters(cv, [(0.14, 0.30, 0.075, 0.018), (0.30, 0.235, 0.04, 0.008), (0.92, 0.36, 0.06, 0.016), (0.08, 0.52, 0.07, 0.022), (0.70, 0.235, 0.05, 0.010)], 0.9)
    vx, vy = 0.50, -0.42                                                      # the rows run towards one far point
    rows = [(1, 0.290, 0.355, 0.100), (2, 0.400, 0.485, 0.110), (4, 0.540, 0.650, 0.115), (8, 0.715, 0.875, 0.1085)]

    def tile_(q, lift=0.0, glow=False):
        """one solar tile: aluminium rim, two by two cells, a glint"""
        m = poly(q)
        S(cv, shift(m, 0, 0.012), '#5a6c84', 0.004, 0.4, 0.35 + lift, 0.6, ow=0.007)
        S(cv, m, '#cfdcea', 0.005, 0.7, 0.0, 0.5, ow=0.006)
        for i in (0, 1):
            for j in (0, 1):
                c = poly([quadpt(q, u, v) for u, v in ((0.07 + 0.455 * i, 0.09 + 0.45 * j), (0.475 + 0.455 * i, 0.09 + 0.45 * j), (0.475 + 0.455 * i, 0.46 + 0.45 * j), (0.07 + 0.455 * i, 0.46 + 0.45 * j))])
                cv.over(agrad('#4a8cff', '#0e2c9a', 60) if not glow else '#8fd0ff', c)
        cv.add('#ffffff', poly([quadpt(q, u, v) for u, v in ((0.10, 0.10), (0.42, 0.10), (0.18, 0.90), (0.07, 0.90))]) * 0.38)

    def cell(k, i, dx=0.0, dy=0.0):
        m, y0, y1, w = rows[k]
        x0 = vx + (i - m / 2.0) * w
        s0, s1 = (y0 - vy) / (0.5 * (y0 + y1) - vy), (y1 - vy) / (0.5 * (y0 + y1) - vy)
        e = 0.05 * w
        a, b = x0 + e, x0 + w - e
        return [(vx + (a - vx) * s0 + dx, y0 + dy), (vx + (b - vx) * s0 + dx, y0 + dy), (vx + (b - vx) * s1 + dx, y1 + dy), (vx + (a - vx) * s1 + dx, y1 + dy)]
    spiderbot(cv, 0.285, 0.330, 0.170, look=(1, 0.3))
    spiderbot(cv, 0.745, 0.375, 0.170, look=(-1, 0.4))
    for k in range(4):
        for i in range(rows[k][0]):
            if (k, i) != (3, 6):
                tile_(cell(k, i))
    q = cell(3, 6)                                                            # the free place, and the tile that comes
    cv.over('#5a2c12', poly(q) * 0.65)
    spiderbot(cv, 0.150, 0.560, 0.245, look=(1, 0.8))
    q = cell(3, 6, 0.012, -0.085)
    hold = [(q[0][0] + 0.004, q[0][1] + 0.050), (q[1][0] - 0.002, q[1][1] + 0.050)]
    spiderbot(cv, 0.800, 0.620, 0.310, look=(-0.3, 1.0), arms=hold)
    tile_(q, 0.25)
    for x, y in hold:
        S(cv, ell(x, y, 0.019), '#f0a02a', 0.008, 0.7, 0.2, 0.6, ow=0.006)
    return fin(cv, 'violet')


def suitman(cv, x, base, s, col='#ece0c4', trim='#e07a28', skin='#d8a078', hairc='#e8e4dc', arms=None, feet=None, front=True, mood=1, d=0, hold=None, dust=None, glass='#8fd0ff', deco=None, visor=None):
    """Someone in a space suit, seen from the front with the face behind the glass.  arms / feet = [left, right] (elbow, hand) / (knee, foot) in units of s, v up from the feet;
    hold(i) paints what hand i carries before the glove closes round it; deco(hx, hy, hr) adds beard or hat inside the helmet."""
    P = lambda u, v: (x + u * s, base - v * s)
    ow = max(0.005, 0.012 * s)
    arms = arms or [((-0.27, 0.56), (-0.26, 0.40)), ((0.27, 0.56), (0.26, 0.40))]
    feet = feet or [((-0.100, 0.25), (-0.115, 0.055)), ((0.100, 0.25), (0.115, 0.055))]
    S(cv, rrect(P(-0.185, 0)[0], P(0, 0.84)[1], P(0.185, 0)[0], P(0, 0.46)[1], 0.05 * s), darken(col, 0.30), 0.03 * s, 0.4, 0.4, 0.6, ow=ow)
    for g, (k, f) in zip((-1, 1), feet):
        leg = TB([P(g * 0.080, 0.45), P(*k), P(*f)], [0.185 * s, 0.160 * s, 0.140 * s])
        S(cv, leg, col, 0.055 * s, 0.25, 0.3, 0.6, ow=ow)
        for t in (0.55, 0.80):                                                # soft rings of the joints
            a, b = lerp(P(*k), P(*f), t - 0.30), (0.092 * s)
            cv.mul(blur(seg((a[0] - b, a[1]), (a[0] + b, a[1]), 0.014 * s), 0.004) * leg, 0.35)
        fx, fy = P(*f)
        S(cv, CM([(fx - 0.075 * s, fy - 0.030 * s), (fx + 0.075 * s, fy - 0.030 * s), (fx + g * 0.030 * s + 0.080 * s, fy + 0.040 * s), (fx + g * 0.030 * s + 0.075 * s, fy + 0.070 * s), (fx + g * 0.030 * s - 0.075 * s, fy + 0.070 * s), (fx + g * 0.030 * s - 0.085 * s, fy + 0.040 * s)]),
          trim, 0.025 * s, 0.4, 0.3, 0.6, ow=ow)

    def arm(i):
        g = (-1, 1)[i]
        pts = [P(g * 0.150, 0.715)] + [P(*q) for q in arms[i]]
        if hold:
            hold(i, pts[-1])
        S(cv, TB(pts, [0.150 * s, 0.130 * s, 0.105 * s]), col, 0.045 * s, 0.25, 0.35, 0.6, ow=ow)
        a, b = pts[1], pts[2]
        q = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / q, (b[1] - a[1]) / q
        c = (b[0] - ux * 0.045 * s, b[1] - uy * 0.045 * s)
        S(cv, seg((c[0] - uy * 0.058 * s, c[1] + ux * 0.058 * s), (c[0] + uy * 0.058 * s, c[1] - ux * 0.058 * s), 0.036 * s), trim, 0.012 * s, 0.5, 0.0, 0.5, ow=ow)
        S(cv, ell(b[0], b[1], 0.062 * s), darken(trim, 0.35), 0.025 * s, 0.4, 0.2, 0.6, ow=ow)
        for k in (-1, 0, 1):                                                  # fingers round the thing it holds
            cv.mul(seg((b[0] - 0.030 * s, b[1] + k * 0.030 * s), (b[0] + 0.030 * s, b[1] + k * 0.030 * s), 0.008 * s), 0.35)
    tor = CM(L(P, [(0, 0.795), (0.110, 0.790), (0.185, 0.735), (0.190, 0.62), (0.165, 0.50), (0.168, 0.405), (0, 0.385), (-0.168, 0.405), (-0.165, 0.50), (-0.190, 0.62), (-0.185, 0.735), (-0.110, 0.790)]))
    S(cv, tor, col, 0.07 * s, 0.3, 0.3, 0.6, ow=ow)
    cv.over(trim, (seg(P(-0.2, 0.475), P(0.2, 0.475), 0.034 * s) * tor))
    S(cv, rrect(P(-0.090, 0)[0], P(0, 0.68)[1], P(0.090, 0)[0], P(0, 0.56)[1], 0.015 * s), '#c8d0da', 0.014 * s, 0.6, 0.2, 0.55, ow=ow)
    for k, c in ((-0.050, '#ff5a3a'), (0.0, '#ffd040'), (0.050, '#48d870')):
        cv.over(c, ell(*P(k, 0.645), 0.017 * s))
    cv.over('#4a5666', seg(P(-0.055, 0.590), P(0.055, 0.590), 0.016 * s))
    # helmet: dark inside, the head, the glass
    hx, hy, R = P(0, 0.915)[0], P(0, 0.915)[1], 0.158 * s
    S(cv, ell(hx, hy + R * 0.86, R * 0.86, R * 0.26), '#aeb8c4', 0.012 * s, 0.7, 0.2, 0.6, ow=ow)
    S(cv, ell(hx, hy, R * 1.06), agrad('#f4f8fc', '#8794a4', 55), 0.020 * s, 0.8, 0.3, 0.6, ow=ow)
    gl = ell(hx, hy + R * 0.02, R * 0.92)
    cv.over(rgrad(hx, hy - 0.2 * R, R * 1.2, visor or '#27507c', '#0a1830'), gl)
    hr = 0.092 * s

    def inside():
        KP.bust(cv, hx, hy + hr * 1.15, 0.20 * s, 0.09 * s, hx, hy + hr * 0.06, hr, darken(col, 0.4), skin, hairc, 'hair', front=True, d=d, mood=mood, body=False)
        if deco:
            deco(hx, hy + hr * 0.06, hr)
    within(cv, gl, inside)
    cv.add(glass, np.clip(np.hypot(XN - hx, YN - hy) / R - 0.55, 0, 1) * gl * 0.55)
    cv.add('#ffffff', TB([(hx - R * 0.62, hy + R * 0.18), (hx - R * 0.60, hy - R * 0.32), (hx - R * 0.22, hy - R * 0.68)], [R * 0.05, R * 0.17, R * 0.05]) * 0.85)
    if dust is not None:                                                      # the ground clings to legs and boots
        m = np.clip((YN - (base - 0.40 * s)) / (0.36 * s), 0, 1) * np.clip(1.4 - np.abs(XN - x) / (0.22 * s), 0, 1)
        n = noise(np.random.default_rng(9), 26, 2)
        cv.over(dust, (m * np.clip((n - 0.30) * 2.2, 0, 1) * 0.62 * (lumin(cv.img) > 0.12)).astype(np.float32))
    for i in (0, 1):
        arm(i)
    return hx, hy, R


@reg
def fb4_belt_prospecting_consortium():
    """an old prospector in a dusty suit plants a claim flag on an asteroid"""
    cv = Canvas(7260)
    K.space(cv, '#0a0c18', neb='#2a1a1c', nstars=70)
    import icons_r9_guard as GD
    GD.rock(cv, 0.135, 0.180, 0.070, 4, '#a07850', 0.22, sx=1.35)
    GD.rock(cv, 0.800, 0.575, 0.034, 9, '#8a6a4a', 0.22, sx=1.3)
    # --- the ochre rock
    n, n2 = noise(cv.rng, 9, 4), noise(cv.rng, 28, 2)
    edge = 0.770 + 0.62 * (XN - 0.44) ** 2 + (noise(cv.rng, 7, 2)[0:1, :] - 0.5) * 0.045
    gm = np.clip((YN - edge) / 0.005 + 0.5, 0, 1).astype(np.float32)
    col = stops(YN - edge, [(0.0, '#f2b85c'), (0.05, '#d8923c'), (0.25, '#8a4f1e')]) * (0.74 + 0.36 * n + 0.18 * n2)[..., None]
    S(cv, gm, np.clip(col, 0, 1).astype(np.float32), 0.014, 0.05, 0.0, 0.5)
    from kit_props import craters
    craters(cv, [(0.16, 0.925, 0.10, 0.030), (0.86, 0.930, 0.085, 0.026), (0.56, 0.955, 0.06, 0.018), (0.30, 0.840, 0.035, 0.009)], 1.0)
    # --- the flag
    px0, px1 = (0.735, 0.900), (0.700, 0.125)
    S(cv, seg(px0, px1, 0.024), '#e8eef4', 0.009, 0.8, 0.35, 0.6)
    q = CM([(0.703, 0.140), (0.78, 0.120), (0.85, 0.150), (0.925, 0.135), (0.930, 0.245), (0.925, 0.350), (0.85, 0.368), (0.78, 0.335), (0.712, 0.352)])
    wv = 0.5 + 0.5 * np.sin((XN - 0.70) * 40)
    S(cv, q, np.clip(C('#ff7a1e') * (0.82 + 0.30 * wv[..., None]), 0, 1).astype(np.float32), 0.012, 0.3, 0.4, 0.6)
    S(cv, poly([(0.820, 0.172), (0.872, 0.246), (0.820, 0.320), (0.768, 0.246)]), '#fff4d0', 0.010, 0.3, 0.0, 0.4, ow=0.006)
    cv.over('#ff7a1e', poly([(0.820, 0.212), (0.844, 0.246), (0.820, 0.280), (0.796, 0.246)]))
    S(cv, ell(px1[0], px1[1] - 0.008, 0.020), '#ffd24a', 0.009, 0.9, 0.1, 0.6, ow=0.006)
    cv.over('#b87a34', ell(0.735, 0.902, 0.055, 0.017))

    # --- the prospector, a pick over the shoulder
    x, b, s = 0.400, 0.890, 0.74

    def hold(i, p):
        if i == 0:
            c = (0.162, 0.160)
            g = lambda u, v: (c[0] + 0.932 * u + 0.361 * v, c[1] - 0.361 * u + 0.932 * v)
            S(cv, seg((p[0] + 0.040, p[1] + 0.103), g(0, -0.030), 0.032), '#b8743e', 0.012, 0.4, 0.35, 0.6)
            S(cv, CM([g(u, v) for u, v in ((-0.128, 0.052), (-0.085, 0.002), (-0.030, -0.022), (0.030, -0.022), (0.085, 0.002), (0.128, 0.052), (0.080, 0.032), (0.030, 0.022), (-0.030, 0.022), (-0.080, 0.032))]), agrad('#f4f8fc', '#6a7888', 60), 0.018, 0.9, 0.35, 0.65)
            S(cv, KP.robe_m([g(-0.026, -0.030), g(0.026, -0.030), g(0.026, 0.032), g(-0.026, 0.032)]), '#8a98a8', 0.010, 0.8, 0.0, 0.6, ow=0.007)

    def deco(hx, hy, hr):
        S(cv, CM([(hx + u * hr, hy + v * hr) for u, v in ((-0.88, 0.10), (-0.62, 0.42), (-0.26, 0.40), (0, 0.46), (0.26, 0.40), (0.62, 0.42), (0.88, 0.10), (0.92, 0.62), (0.62, 1.20), (0, 1.48), (-0.62, 1.20), (-0.92, 0.62))]), '#f4f0e8', hr * 0.30, 0.15, 0.0, 0.5, ow=0.006)
        cv.over('#8a3a30', ell(hx, hy + 0.66 * hr, 0.20 * hr, 0.10 * hr))
        for g in (-1, 1):
            S(cv, TB([(hx + g * 0.02 * hr, hy + 0.44 * hr), (hx + g * 0.34 * hr, hy + 0.46 * hr), (hx + g * 0.64 * hr, hy + 0.66 * hr)], [0.26 * hr, 0.24 * hr, 0.08 * hr]), '#ffffff', hr * 0.1, 0.1, 0.1, 0.5, ow=0.005)
        S(cv, CM([(hx + u * hr, hy + v * hr) for u, v in ((-1.30, -0.52), (-0.70, -0.72), (0, -0.78), (0.70, -0.72), (1.30, -0.52), (0.70, -0.42), (0, -0.46), (-0.70, -0.42))]), '#9a6030', hr * 0.12, 0.2, 0.3, 0.55, ow=0.006)
        S(cv, CM([(hx + u * hr, hy + v * hr) for u, v in ((-0.74, -0.62), (-0.62, -1.18), (-0.20, -1.36), (0.0, -1.26), (0.20, -1.36), (0.62, -1.18), (0.74, -0.62), (0, -0.52))]), '#a8683a', hr * 0.2, 0.2, 0.0, 0.55, ow=0.006)
    f = lambda px, py: ((px - x) / s, (b - py) / s)
    suitman(cv, x, b, s, '#efe4ca', '#e0702a', '#e0a884', '#f0ece4', arms=[((-0.300, 0.605), (-0.215, 0.735)), (f(0.600, 0.500), f(0.716, 0.485))], feet=[((-0.125, 0.25), (-0.165, 0.050)), ((0.105, 0.26), (0.145, 0.075))],
            hold=hold, deco=deco, dust='#d08a3c', d=1)
    return fin(cv, 'violet')


def boulder(cv, x, y, r, seed, col, tex, k=0.16, n=9, sx=1.0, sh=0.55, light=(-0.62, -0.78), ol=0.65):
    """an angular rock: facets lit from the upper left, grain from the noise picture tex; returns its mask"""
    rg = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * (rg.random() - 0.5)) / n
        q = r * (1 + k * (2 * rg.random() - 1))
        pts.append((x + q * sx * math.cos(a), y + q * math.sin(a)))
    m = KP.robe_m(pts)
    ox, oy = x - 0.16 * r + 0.10 * r * (rg.random() - 0.5), y - 0.20 * r + 0.10 * r * (rg.random() - 0.5)
    f = np.ones_like(XN)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        nx, ny = 0.5 * (p[0] + q[0]) - ox, 0.5 * (p[1] + q[1]) - oy
        d = math.hypot(nx, ny) or 1
        b = (nx * light[0] + ny * light[1]) / d
        w = poly([(ox, oy), (ox + (p[0] - ox) * 1.25, oy + (p[1] - oy) * 1.25), (ox + (q[0] - ox) * 1.25, oy + (q[1] - oy) * 1.25)], 0.9)
        f = f * (1 - w) + w * (1.0 + 0.42 * b + 0.10 * (rg.random() - 0.5))
    f = blur(f, 0.07 * r)
    c = C(col) * (f * (0.70 + 0.60 * tex))[..., None]
    S(cv, m, np.clip(c, 0, 1).astype(np.float32), 0.20 * r, 0.06, sh, ol)
    return m


def mite(cv, x, y, s, ang, grain=False, k=1.0):
    """a glowing beetle of a robot, seen from above, walking along ang"""
    f = XY(x, y, ang, s)
    cv.glow(ell(x, y, 0.40 * s), '#ff8a12', 0.34 * s, 1.15 * k)
    lg = many([line([f(u, 0.12 * g), f(u + 0.05, 0.42 * g), f(u + 0.16, 0.58 * g)], 0.075 * s) for u in (-0.26, -0.02, 0.22) for g in (-1, 1)])
    S(cv, lg, '#ffbe58', 0.02 * s, 0.5, 0.35, 0.6, ow=0.005)
    S(cv, CM(L(f, [(-0.52, 0), (-0.36, -0.26), (0.02, -0.31), (0.30, -0.20), (0.40, 0), (0.30, 0.20), (0.02, 0.31), (-0.36, 0.26)])), agrad('#ffd062', '#f07a08', 60), 0.11 * s, 0.9, 0.35, 0.65, ow=0.006)
    cv.over('#7a3204', seg(f(-0.48, 0), f(0.10, 0), 0.050 * s) * 0.9)
    for g in (-1, 1):
        cv.over('#ffffff', ell(*f(0.30, 0.115 * g), 0.066 * s))
    if grain:
        gx, gy = f(0.62, 0.0)
        S(cv, regpoly(gx, gy, 0.17 * s, 5, 0.4), '#dfe8f2', 0.04 * s, 0.9, 0.2, 0.6, ow=0.005)


@reg
def fb4_rubble_pile_swarm_miners():
    """a loose heap of boulders in space; glowing amber robots crawl through its gaps"""
    cv = Canvas(7261)
    K.space(cv, '#070812', nstars=70)
    t1, t2 = noise(cv.rng, 12, 3), noise(cv.rng, 34, 2)
    tex = 0.55 * t1 + 0.45 * t2
    pile = ell(0.50, 0.505, 0.385, 0.385, 6.0)
    cv.over('#1c0c04', pile)
    cv.add('#ff8a18', blur(ell(0.50, 0.50, 0.30), 0.06) * 0.95)
    cv.add('#ffc04a', blur(ell(0.50, 0.50, 0.17), 0.05) * 0.8)
    R = [(0.480, 0.185, 0.128, 1, '#8d7b68', 1.15), (0.232, 0.300, 0.128, 2, '#776a5e', 1.0), (0.748, 0.268, 0.138, 3, '#94826c', 1.0), (0.150, 0.560, 0.105, 4, '#8a7862', 0.95), (0.868, 0.520, 0.100, 5, '#75695f', 0.95),
         (0.245, 0.800, 0.122, 6, '#7f7060', 1.10), (0.765, 0.780, 0.128, 7, '#8b7965', 1.05), (0.505, 0.855, 0.108, 8, '#74685c', 1.15), (0.372, 0.520, 0.142, 9, '#a08c74', 1.0), (0.640, 0.525, 0.128, 10, '#988570', 1.0),
         (0.500, 0.700, 0.066, 12, '#8a7864', 1.2), (0.500, 0.352, 0.050, 13, '#85745f', 1.2)]
    for x, y, r, sd, col, sx in R:
        boulder(cv, x, y, r, sd, col, tex, 0.15, 9, sx)
    r = np.random.default_rng(3)                                              # far ones: points of light in the cracks
    gaps = [(0.350, 0.330), (0.375, 0.300), (0.330, 0.365), (0.610, 0.345), (0.630, 0.375), (0.505, 0.445), (0.510, 0.500), (0.512, 0.560), (0.250, 0.455), (0.235, 0.430), (0.255, 0.650), (0.290, 0.670), (0.325, 0.680), (0.770, 0.425),
            (0.780, 0.640), (0.740, 0.655), (0.640, 0.690), (0.385, 0.775), (0.395, 0.745), (0.625, 0.830), (0.615, 0.780), (0.420, 0.300), (0.565, 0.320), (0.860, 0.400), (0.120, 0.420), (0.885, 0.650)]
    for x, y in gaps:
        cv.glow(ell(x, y, 0.009), '#ff9a20', 0.018, 1.1)
        cv.over('#fff0b0', ell(x, y, 0.0095))
    for x, y, s, a, g in ((0.500, 0.590, 0.118, 62, True), (0.262, 0.408, 0.104, -28, False), (0.610, 0.292, 0.100, 118, True), (0.745, 0.405, 0.112, 200, False), (0.360, 0.705, 0.112, 8, True), (0.625, 0.722, 0.108, 150, False),
                          (0.300, 0.468, 0.088, 70, False), (0.780, 0.660, 0.092, 60, False), (0.175, 0.690, 0.088, -20, False), (0.402, 0.395, 0.084, 200, False), (0.690, 0.150, 0.080, 20, False), (0.900, 0.375, 0.076, -70, False)):
        mite(cv, x, y, s, a, g)
    return fin(cv, 'violet')


@reg
def fb4_belt_survey_dust():
    """a potato of an asteroid in a cloud of glittering motes; thin green lines of light run round it and draw its shape"""
    cv = Canvas(7262)
    K.space(cv, '#070c14', neb='#183238', nstars=30)
    cx, cy, tl = 0.505, 0.505, math.radians(24)
    cv.add('#2a6a5a', blur(ell(cx, cy, 0.36, 0.30), 0.09) * 0.55)
    dx, dy = XN - cx, YN - cy
    u, v = dx * math.cos(tl) - dy * math.sin(tl), dx * math.sin(tl) + dy * math.cos(tl)
    n = 0.6 * noise(cv.rng, 7, 3) + 0.4 * noise(cv.rng, 20, 2)

    def lobe(a, b, r1, r2, h):
        """height of a rounded lump of rock"""
        return h * np.sqrt(np.clip(1 - ((u - a) / r1) ** 2 - ((v - b) / r2) ** 2, 0, 1))
    z0 = np.maximum(np.maximum(lobe(-0.115, 0.015, 0.215, 0.205, 0.200), lobe(0.170, -0.010, 0.165, 0.150, 0.150)), lobe(0.040, 0.000, 0.225, 0.158, 0.160))      # two lumps and a waist: a real potato
    m = np.clip(blur((z0 > 0.004).astype(np.float32), 0.010) * 5 - 2, 0, 1)
    z0 = blur(z0.astype(np.float32), 0.014)
    z = z0 + 0.034 * (n - 0.5)
    for a, b, q in ((-0.060, 0.060, 0.082), (-0.225, -0.030, 0.034), (-0.150, -0.110, 0.030), (0.085, -0.075, 0.036), (0.215, 0.030, 0.046), (0.120, 0.085, 0.026), (-0.215, 0.090, 0.028), (0.250, -0.070, 0.024), (-0.030, -0.095, 0.018)):
        e = np.hypot(u - a, (v - b) * 1.1) / q
        z = z - 0.34 * q * np.clip(1 - e * e, 0, 1) + 0.11 * q * np.exp(-((e - 1.05) / 0.17) ** 2)
    z = blur(z.astype(np.float32), 0.0035)
    gy, gx = np.gradient(z, 1.0 / U)
    nn = np.sqrt(gx * gx + gy * gy + 1)
    lam = np.clip((gx * 0.66 + gy * 0.52 + 0.44) / (nn * 0.94), 0, 1)
    c = C('#f0f2f6') * (0.20 + 0.92 * lam * (0.78 + 0.40 * n))[..., None]
    w = dx * 0.64 - dy * 0.77
    cv.add('#4a7488', (np.exp(-(w / 0.21) ** 2) * np.clip(1.7 * n - 0.35, 0, 1)).astype(np.float32) * 0.85)
    cv.over('#04070c', blur(m, 0.006) * 0.8)
    cv.over(np.clip(c, 0, 1).astype(np.float32), m)
    # --- the scan runs over the rock from right to left: a bright line where it is now, fading ones where it has been
    val = blur(((u + 0.50 * z0) / 0.088).astype(np.float32), 0.003)
    gy, gx = np.gradient(val, 1.0 / U)
    g = np.clip(np.sqrt(gx * gx + gy * gy), 5, 400)
    now = 0.5
    done = (np.clip((val - now) / 0.10 + 0.5, 0, 1) * np.clip(1.0 - 0.13 * (val - now), 0.35, 1)).astype(np.float32)
    cv.add('#0a7a46', done * m * 0.42)
    ln = (np.clip(1.6 - np.abs((val % 1.0) - 0.5) / g / 0.0046, 0, 1) * m * (val > now + 0.5) * done).astype(np.float32)
    cv.glow(ln, '#18ff88', 0.011, 0.75)
    cv.over('#8effc4', ln * 0.95)
    hot = (np.clip(1.5 - np.abs(val - now) / g / 0.0105, 0, 1) * m).astype(np.float32)
    cv.glow(hot, '#30ff98', 0.030, 1.5)
    cv.over('#f4fff8', hot)
    out = outline_of(np.clip(blur(m, 0.016) * 7 - 0.35, 0, 1), 0.0042) * np.clip(np.sin(np.arctan2(v, u) * 15) * 4 + 2.4, 0, 1)      # and a broken line outside
    cv.glow(out.astype(np.float32), '#18ff88', 0.010, 0.6)
    cv.over('#7affb8', out.astype(np.float32) * 0.95)
    # --- the motes
    r = np.random.default_rng(17)
    small, mid = Z(), Z()
    for i in range(210):
        a, q = r.random() * 6.283, 0.34 + 0.30 * r.random()
        x, y = cx + 1.05 * q * math.cos(a), cy + 0.92 * q * math.sin(a)
        if not (0.05 < x < 0.95 and 0.05 < y < 0.95):
            continue
        if r.random() < 0.76:
            small = np.maximum(small, ell(x, y, 0.0042 + 0.002 * r.random()) * (0.45 + 0.55 * r.random()))
        else:
            mid = np.maximum(mid, ell(x, y, 0.0080 + 0.0035 * r.random()))
    cv.add('#c8dcea', small)
    cv.glow(mid, '#a8d0ff', 0.010, 0.6)
    cv.over('#f4faff', mid)
    for x, y, q, a, sq in ((0.315, 0.120, 0.026, 10, 0.75), (0.110, 0.360, 0.024, 50, 0.6), (0.420, 0.225, 0.018, 25, 0.8), (0.700, 0.800, 0.030, -20, 0.7), (0.905, 0.480, 0.024, 15, 0.8), (0.420, 0.890, 0.022, 35, 0.65), (0.880, 0.880, 0.026, 5, 0.7), (0.725, 0.120, 0.020, 40, 0.7)):
        k = regpoly(x, y, q, 6, math.radians(a))                              # farther wafers tumble along
        k = np.maximum(k * (np.abs((XN - x) * math.sin(math.radians(a)) + (YN - y) * math.cos(math.radians(a))) < q * sq), 0).astype(np.float32)
        cv.glow(k, '#8ad0ff', 0.012, 0.5)
        S(cv, k, agrad('#ffffff', '#6f86a0', 50), 0.006, 0.8, 0.2, 0.5, ow=0.005)
        cv.over('#2f74c4', ell(x, y, q * 0.42))
    chips = ((0.165, 0.190, 0.056, 20), (0.850, 0.215, 0.060, -14), (0.200, 0.850, 0.060, 40))
    for x, y, s, a in chips:                                                  # three near ones show what they are: little seeing wafers
        t = math.atan2(cy - y, cx - x)
        d = 0.15
        q0, q1 = (cx - d * math.cos(t) + 0.090 * math.sin(t), cy - d * math.sin(t) - 0.090 * math.cos(t)), (cx - d * math.cos(t) - 0.090 * math.sin(t), cy - d * math.sin(t) + 0.090 * math.cos(t))
        cv.add('#38ff9a', poly([(x, y), q0, q1], 1.2) * np.clip(1 - np.hypot(XN - x, YN - y) / 0.42, 0, 1) * 0.42)
    for x, y, s, a in chips:
        S(cv, regpoly(x, y, s, 6, math.radians(a)), agrad('#ffffff', '#7f90a4', 55), 0.010, 0.9, 0.3, 0.6, ow=0.007)
        S(cv, regpoly(x, y, s * 0.72, 6, math.radians(a)), '#2a62a8', 0.006, 0.8, 0.0, 0.4, ow=0.005)
        S(cv, ell(x, y, s * 0.36), '#0c1a20', 0.006, 0.9, 0.0, 0.5, ow=0.005)
        cv.over('#6affb0', ell(x, y, s * 0.21))
    for x, y, q in ((0.560, 0.120, 0.044), (0.885, 0.655, 0.052), (0.570, 0.880, 0.046), (0.100, 0.540, 0.040)):
        spark(cv, x, y, q, '#f0f8ff', 1.0, halo='#8ac8ff')
    return fin(cv, 'violet')


def ice_cube(cv, x, y, a, seed=0, k=1.0, al=0.92, sh=0.4):
    """a cut block of clear blue ice in isometric view; (x, y) its middle, a its edge"""
    V = [(x + a * math.cos(math.radians(-90 + 60 * i)), y + a * math.sin(math.radians(-90 + 60 * i))) for i in range(6)]
    c = (x, y)
    h = poly(V)
    if sh:
        cv.mul(blur(shift(h, 0.012, 0.022), 0.018), sh)
    top, left, right = poly([V[5], V[0], V[1], c]), poly([V[5], c, V[3], V[4]]), poly([c, V[1], V[2], V[3]])
    cv.over('#e4fbff', top * al)
    cv.over(vgrad('#8fdcff', '#3a9ae0', y - a * 0.5, y + a), left * al)
    cv.over(vgrad('#4aa6ea', '#1656a8', y - a * 0.5, y + a), right * al)
    cv.add('#c8f6ff', blur(ell(x - 0.25 * a, y + 0.10 * a, 0.42 * a, 0.36 * a), 0.16 * a) * h * 0.55)
    r = np.random.default_rng(seed)
    for _ in range(3):                                                        # cracks and bubbles inside
        p = (x + a * (r.random() - 0.5) * 1.0, y + a * (r.random() * 0.8 - 0.1))
        q = (p[0] + a * (r.random() - 0.3) * 0.5, p[1] + a * (0.10 + 0.3 * r.random()))
        w = (q[0] + a * (r.random() - 0.7) * 0.4, q[1] + a * 0.16)
        cv.add('#ffffff', line([p, q, w], 0.022 * a) * h * 0.75)
    for _ in range(8):
        cv.add('#ffffff', ell(x + a * (r.random() - 0.5) * 1.3, y + a * (r.random() - 0.25) * 0.9, 0.022 * a) * h * 0.7)
    e = many([line([V[i], V[(i + 1) % 6]], 0.050 * a) for i in range(6)] + [line([c, V[i]], 0.045 * a) for i in (1, 3, 5)])
    cv.over('#f4ffff', e * 0.95)
    cv.over('#0c3a78', outline_of(h, 0.003) * (1 - e) * 0.6)
    cv.add('#ffffff', poly([lerp(V[5], V[4], 0.12), lerp(c, V[3], 0.12), lerp(c, V[3], 0.24), lerp(V[5], V[4], 0.24)]) * 0.45)
    return V


@reg
def fb5_kuiper_ice_terminal():
    """a crane arm lowers a block of blue ice as big as a house into the hold of a freighter"""
    cv = Canvas(7263)
    K.space(cv, '#050a1c', neb='#0e2648', nstars=80)
    spark(cv, 0.845, 0.150, 0.095, '#fff8e0', 1.0, halo='#ffe8b0')
    hz = 0.735
    n = noise(cv.rng, 11, 3)
    gm = np.clip((YN - hz - 0.020 * np.sin(XN * 7.0)) / 0.005 + 0.5, 0, 1).astype(np.float32)
    cv.over(np.clip(stops(YN, [(hz, '#8fc8ec'), (0.82, '#3f78b0'), (1.0, '#163a6c')]) * (0.76 + 0.46 * n[..., None]), 0, 1).astype(np.float32), gm)
    # --- the quarry: a stepped cut in the ice
    for k, (x0, y0, x1, y1) in enumerate(((0.030, 0.850, 0.300, 0.990),)):
        cv.over('#0c2a58', poly([(x0, y0), (x1, y0 - 0.020), (x1 + 0.02, y1), (x0 - 0.06, y1 + 0.02)]))
        for q in (0, 1, 2):
            S(cv, poly([(x0 + 0.02 + 0.075 * q, y0 + 0.028 * q + 0.004), (x1 - 0.005, y0 - 0.016 + 0.028 * q), (x1 + 0.004, y0 + 0.012 + 0.028 * q), (x0 + 0.02 + 0.075 * q, y0 + 0.032 + 0.028 * q)]), ('#c8f0ff', '#8accf4', '#5aa4dc')[q], 0.005, 0.5, 0.1, 0.4, ow=0.005)
    # --- the freighter: open hold with blocks in it, a cabin with warm windows, legs
    for x in (0.420, 0.840):
        S(cv, line([(x, 0.850), (x + (x - 0.63) * 0.16, 0.955)], 0.026), '#8a98aa', 0.010, 0.7, 0.3, 0.6)
        S(cv, rrect(x + (x - 0.63) * 0.16 - 0.045, 0.945, x + (x - 0.63) * 0.16 + 0.045, 0.968, 0.010), '#5c6a7c', 0.008, 0.6, 0.4, 0.6)
    for d, x in ((-1, 0.335), (1, 0.740)):                                    # hatch wings
        S(cv, poly([(x, 0.700), (x + d * 0.075, 0.590), (x + d * 0.098, 0.602), (x + d * 0.030, 0.720)]), '#f0862a', 0.009, 0.6, 0.35, 0.6)
    cv.over('#0a1830', poly([(0.335, 0.690), (0.745, 0.690), (0.725, 0.790), (0.355, 0.790)]))
    for x, y, s in ((0.420, 0.730, 0.060), (0.655, 0.730, 0.060), (0.540, 0.742, 0.060)):
        ice_cube(cv, x, y, s, int(x * 100), sh=0.0)
    hull = CM([(0.300, 0.722), (0.420, 0.735), (0.700, 0.735), (0.780, 0.690), (0.880, 0.705), (0.930, 0.770), (0.930, 0.850), (0.860, 0.892), (0.560, 0.900), (0.330, 0.890), (0.290, 0.820)])
    S(cv, hull, agrad('#f4f8fc', '#8494a8', 65), 0.030, 0.7, 0.5, 0.65)
    cv.over('#f0862a', hull * (YN > 0.842) * (YN < 0.868) * 0.95)
    S(cv, CM([(0.800, 0.722), (0.868, 0.732), (0.904, 0.780), (0.800, 0.782)]), agrad('#fff0b0', '#ffb03a', 60), 0.009, 0.8, 0.0, 0.6, ow=0.007)
    cv.glow(CM([(0.800, 0.722), (0.868, 0.732), (0.904, 0.780), (0.800, 0.782)]), '#ffb84a', 0.02, 0.5)
    for x in (0.370, 0.460, 0.550, 0.640, 0.730):
        S(cv, ell(x, 0.800, 0.020), '#ffd98a', 0.007, 0.8, 0.0, 0.6, ow=0.006)
    # --- the crane
    S(cv, poly([(0.075, 0.880), (0.105, 0.790), (0.215, 0.790), (0.250, 0.880)]), '#5c6a7c', 0.014, 0.6, 0.5, 0.6)
    for p, w in (([(0.160, 0.800), (0.130, 0.330)], 0.074), ([(0.130, 0.320), (0.500, 0.115)], 0.064)):
        S(cv, TB(p, [w, w * 0.82]), agrad('#ffb84e', '#d8661a', 60), 0.024, 0.8, 0.45, 0.65)
        a, b = p
        for t in (0.25, 0.42, 0.59, 0.76):
            q = lerp(a, b, t)
            cv.mul(ell(q[0], q[1], 0.0135), 0.65)
    S(cv, line([(0.205, 0.690), (0.265, 0.268)], 0.018), '#dfe8f2', 0.007, 0.9, 0.3, 0.6, ow=0.007)
    for x, y, r in ((0.160, 0.795, 0.050), (0.130, 0.325, 0.056), (0.500, 0.118, 0.042)):
        S(cv, ell(x, y, r), '#4a5668', 0.018, 0.8, 0.3, 0.6)
        S(cv, ell(x, y, r * 0.42), '#c8d2de', 0.008, 0.8, 0.0, 0.5, ow=0.006)
    S(cv, line([(0.500, 0.150), (0.500, 0.215)], 0.022), '#c8d2de', 0.008, 0.8, 0.0, 0.6, ow=0.007)
    ice_cube(cv, 0.500, 0.420, 0.212, 3)
    for g in (-1, 1):                                                         # tongs
        S(cv, line([(0.500, 0.212), (0.500 + g * 0.110, 0.225), (0.500 + g * 0.200, 0.290), (0.500 + g * 0.200, 0.375)], 0.030), '#4a5668', 0.012, 0.8, 0.4, 0.65)
        S(cv, ell(0.500 + g * 0.200, 0.378, 0.024), '#ff9a3a', 0.010, 0.8, 0.2, 0.6, ow=0.006)
    # --- a man for scale, with a lamp in his raised hand
    kid(cv, 0.292, 0.958, 0.130, '#ffd23a', '#ffd23a', '#ffffff', '#ffffff', arms=[((-0.24, 0.80), (-0.30, 1.02)), ((0.22, 0.80), (0.32, 1.00))], kind='bald', ol=0.6)
    return fin(cv, 'violet')


@reg
def fb5_sunward_relay_mast():
    """a slim mast on a dark ice plain sends a thin green line to a very small, very bright sun"""
    cv = Canvas(7264)
    cv.fill(stops(YN, [(0.0, '#01040a'), (0.35, '#04141c'), (0.62, '#0a3a40'), (0.76, '#1f7a70')]))
    wx = noise(cv.rng, 4, 4)
    q = np.exp(-(((XN - 0.5) * 0.75 + (YN - 0.30)) / 0.16) ** 2)
    cv.add('#3a7a8a', q * np.clip((wx - 0.35) * 2.2, 0, 1) * 0.55)
    K.stars(cv, 130, region=lambda x, y: y < 0.70)
    hz = 0.760
    n, n2 = noise(cv.rng, 10, 3), noise(cv.rng, 30, 2)
    ridge = hz + 0.030 * (noise(cv.rng, 5, 3)[0:1, :] - 0.5) * 2
    gm = np.clip((YN - ridge) / 0.004 + 0.5, 0, 1).astype(np.float32)
    cv.over(np.clip(stops(YN, [(hz, '#3f9a92'), (0.84, '#175860'), (1.0, '#07222c')]) * (0.70 + 0.55 * n[..., None]), 0, 1).astype(np.float32), gm)
    for pts in ([(-0.1, 0.900), (0.18, 0.860), (0.36, 0.930), (0.66, 0.880), (1.1, 0.960)], [(0.40, 0.790), (0.60, 0.835), (0.80, 0.800), (1.1, 0.840)], [(0.18, 0.860), (0.10, 1.05)], [(0.66, 0.880), (0.60, 0.835)]):
        cv.over('#06181e', line(pts, 0.010) * 0.8)
        cv.add('#7affe0', shift(line(pts, 0.006), 0, 0.010) * 0.35)
    sx, sy = 0.865, 0.135

    def mast_(bx, by, h, k, tip=None, head=1.0):
        """a tapering lattice mast; k = line widths"""
        tx, ty = bx + 0.040 * h, by - h
        w0, w1 = 0.085 * h, 0.028 * h
        N = 8
        P = lambda t, g: (bx + (tx - bx) * t + g * (w0 + (w1 - w0) * t), by + (ty - by) * t)
        ms = []
        for i in range(N):
            t0, t1 = i / N, (i + 1) / N
            ms += [seg(P(t0, -1), P(t1, 1), 0.010 * k), seg(P(t0, 1), P(t1, -1), 0.010 * k), seg(P(t1, -1), P(t1, 1), 0.010 * k)]
        S(cv, many(ms), '#8fb0b4', 0.004 * k, 0.6, 0.2, 0.6, ow=0.006 * k)
        S(cv, many([line([P(0, g), P(1, g)], 0.018 * k) for g in (-1, 1)]), '#dff4f2', 0.006 * k, 0.8, 0.2, 0.65, ow=0.007 * k)
        return tx, ty
    # the chain goes on behind it, smaller and smaller
    for x, b, h, k in ((0.905, 0.778, 0.095, 0.30), (0.775, 0.785, 0.170, 0.42), (0.610, 0.805, 0.290, 0.60)):
        tx, ty = mast_(x, b, h, k)
        cv.glow(ell(tx, ty, 0.014 * k + 0.005), '#38ff8a', 0.016, 1.2)
        cv.over('#eafff2', ell(tx, ty, 0.012 * k + 0.004))
    bx, by, h = 0.235, 0.925, 0.655
    tx, ty = bx + 0.040 * h, by - h
    for g, x in ((-1, 0.015), (1, 0.485)):                                    # stays
        cv.over('#7ac0bc', line([(tx, ty + 0.10), (x, 0.905)], 0.0065) * 0.8)
    cv.mul(blur(ell(bx + 0.05, by + 0.012, 0.17, 0.022), 0.012), 0.55)
    S(cv, poly([(bx - 0.105, by + 0.020), (bx - 0.075, by - 0.035), (bx + 0.080, by - 0.035), (bx + 0.115, by + 0.020)]), '#8fa6ac', 0.012, 0.6, 0.4, 0.6)
    mast_(bx, by - 0.030, h - 0.030, 1.0)
    # hut of the keepers
    S(cv, rrect(0.330, 0.840, 0.475, 0.935, 0.018), '#dfeae8', 0.016, 0.5, 0.4, 0.6)
    S(cv, poly([(0.318, 0.848), (0.350, 0.800), (0.455, 0.800), (0.487, 0.848)]), '#e0532e', 0.012, 0.5, 0.2, 0.6)
    win = rrect(0.352, 0.862, 0.402, 0.902, 0.008)
    cv.glow(win, '#ffc04a', 0.030, 1.1)
    cv.over('#ffe9a0', win)
    cv.over('#3a4a50', rrect(0.422, 0.866, 0.454, 0.934, 0.006))
    # --- the head: a drum with a green eye that looks at the sun
    a = math.degrees(math.atan2(-(sy - ty), sx - tx))
    f = XY(tx, ty - 0.010, a, 0.30)
    lens = f(0.52, 0)
    ray(cv, [lens, (sx, sy)], '#18ff78', 0.013, '#eafff0', 1.0, 0.020)
    S(cv, line([(tx, ty + 0.055), (tx, ty)], 0.050), '#9fb8bc', 0.016, 0.7, 0.3, 0.6)
    for g in (-1, 1):                                                         # cooling fins
        S(cv, poly(L(f, [(-0.46, g * 0.16), (-0.62, g * 0.52), (-0.16, g * 0.52), (-0.10, g * 0.16)])), '#2f6a74', 0.008, 0.5, 0.3, 0.6)
    S(cv, KP.robe_m(L(f, [(-0.55, -0.20), (0.30, -0.24), (0.30, 0.24), (-0.55, 0.20)])), agrad('#f8ffff', '#7f9aa2', 70), 0.030, 0.8, 0.4, 0.65)
    S(cv, poly(L(f, [(0.24, -0.31), (0.50, -0.35), (0.50, 0.35), (0.24, 0.31)])), agrad('#ffffff', '#6f8a92', 70), 0.022, 0.9, 0.3, 0.65)
    cv.over('#1c4a50', poly(L(f, [(-0.30, -0.225), (-0.22, -0.228), (-0.22, 0.228), (-0.30, 0.225)])))
    e = CM(L(f, [(0.50 + 0.085 * math.cos(t), 0.33 * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]]))
    S(cv, e, '#0c3a2a', 0.008, 0.8, 0.0, 0.5, ow=0.006)
    cv.over('#5affa0', CM(L(f, [(0.505 + 0.055 * math.cos(t), 0.22 * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]])))
    cv.glow(ell(lens[0], lens[1], 0.034), '#2aff88', 0.040, 1.1)
    spark(cv, sx, sy, 0.120, '#ffffff', 1.0, halo='#fff0c0')
    spark(cv, sx, sy, 0.060, '#ffffff', 0.8, ang=45, halo='#fff0c0')
    cv.over('#ffffff', ell(sx, sy, 0.017))
    return fin(cv, 'violet')


def big_dish(cv, x, y, r, ang, col='#f2f6fc', panel='#2f62c8', bus='#e0a83a'):
    """a free-flying dish that looks along ang; its bowl opens towards us a little"""
    f = XY(x, y, ang, r)
    for g in (-1, 1):                                                         # wings
        q = L(f, [(-0.78, g * 0.24), (-0.50, g * 0.30), (-0.62, g * 1.02), (-0.92, g * 0.96)])
        S(cv, poly(q), panel, 0.05 * r, 0.6, 0.3, 0.6, ow=0.007)
        for t in (0.33, 0.66):
            cv.over('#9ac0ff', seg(quadpt(q, 0, t), quadpt(q, 1, t), 0.05 * r) * 0.8)
    S(cv, KP.robe_m(L(f, [(-0.98, -0.24), (-0.44, -0.24), (-0.44, 0.24), (-0.98, 0.24)])), bus, 0.10 * r, 0.7, 0.35, 0.6, ow=0.008)
    back = CM(L(f, [(0.0, -1.0), (-0.30, -0.80), (-0.50, -0.40), (-0.54, 0.0), (-0.50, 0.40), (-0.30, 0.80), (0.0, 1.0), (0.20, 0.5), (0.24, 0.0), (0.20, -0.5)]))
    S(cv, back, darken(col, 0.18), 0.22 * r, 0.6, 0.4, 0.6, ow=0.009)
    rim = CM(L(f, [(0.40 * math.cos(t), 1.0 * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]]))
    S(cv, rim, '#ffffff', 0.05 * r, 0.7, 0.0, 0.6, ow=0.008)
    inn = CM(L(f, [(0.02 + 0.33 * math.cos(t), 0.88 * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]]))
    c0 = f(-0.10, 0.10)
    cv.over(rgrad(c0[0], c0[1], 1.05 * r, '#5a6f9a', '#dfe8f6', 0.8), inn)
    p = f(0.92, 0)
    for g in (-0.82, 0.0, 0.82):
        S(cv, seg(f(0.30 * math.sqrt(1 - g * g * 0.9), g), p, 0.055 * r), '#aab8cc', 0.02 * r, 0.6, 0.15, 0.55, ow=0.005)
    S(cv, ell(p[0], p[1], 0.125 * r), '#ffcf4a', 0.05 * r, 0.9, 0.2, 0.6, ow=0.006)
    return p


@reg
def fb5_long_baseline_array():
    """three dishes at the corners of a huge triangle look together at one small, sharp, ringed planet"""
    cv = Canvas(7265)
    K.space(cv, '#1c1560', neb='#4a3ac8', nstars=90, neb2='#2a5ad0')
    c = (0.500, 0.560)
    A, B, D = (0.500, 0.200), (0.190, 0.770), (0.810, 0.770)
    pts = []
    for p in (A, B, D):
        pts.append((p, math.degrees(math.atan2(-(c[1] - p[1]), c[0] - p[0]))))
    for i in range(3):                                                        # the measured sides
        p, q = pts[i][0], pts[(i + 1) % 3][0]
        m = line([p, q], 0.010)
        cv.glow(m, '#8ac8ff', 0.014, 0.7)
        cv.over('#d8f0ff', m * 0.95)
        for t in (0.36, 0.5, 0.64):
            a = lerp(p, q, t)
            cv.over('#ffffff', ell(a[0], a[1], 0.0105 if t != 0.5 else 0.014))
    for p, a in pts:                                                          # cones of sight
        q = math.radians(a)
        nx, ny = math.sin(q), math.cos(q)
        cv.add('#a8a0ff', blur(poly([(p[0] + nx * 0.085, p[1] + ny * 0.085), (p[0] - nx * 0.085, p[1] - ny * 0.085), (c[0] - nx * 0.020, c[1] - ny * 0.020), (c[0] + nx * 0.020, c[1] + ny * 0.020)]), 0.006) * 0.30)
    cv.glow(ell(c[0], c[1], 0.09), '#ffd890', 0.060, 0.75)
    K.planet(cv, c[0], c[1], 0.078, 'saturn', tilt=-16)
    for p, a in pts:
        big_dish(cv, p[0], p[1], 0.128, a)
    return fin(cv, 'violet')


@reg
def fb5_deep_cold_foundry():
    """a frosted ingot, one end still red, floats above a black magnet; white vapour pours down"""
    cv = Canvas(7266)
    cv.fill(rgrad(0.50, 0.42, 0.72, '#2f86b8', '#041426', 0.85))
    sky = ell(0.50, 0.10, 0.34, 0.085)
    cv.over('#02040c', sky)                                                   # the roof is open to the cold sky
    within(cv, sky, lambda: K.stars(cv, 260, region=lambda x, y: y < 0.19))
    S(cv, ring(0.50, 0.10, 0.352, 0.096, 0.030), '#8aa8c0', 0.010, 0.7, 0.3, 0.5)
    S(cv, rect(-0.1, 0.900, 1.1, 1.1), vgrad('#3a6a8c', '#10283c', 0.90, 1.0), 0.006, 0.3, 0.0, 0.4)
    # --- the magnet: two black drums with a copper winding between them
    S(cv, union(ell(0.5, 0.905, 0.360, 0.085), rect(0.14, 0.815, 0.86, 0.905), ell(0.5, 0.815, 0.360, 0.085)), hgrad('#3a4250', '#07090d', 0.12, 0.80), 0.026, 0.7, 0.6, 0.7)
    S(cv, ell(0.5, 0.812, 0.350, 0.080), '#1b2029', 0.012, 0.8, 0.0, 0.4)
    S(cv, union(ell(0.5, 0.800, 0.268, 0.062), rect(0.232, 0.765, 0.768, 0.800), ell(0.5, 0.765, 0.268, 0.062)), hgrad('#f0a060', '#8a3a14', 0.23, 0.77), 0.018, 0.8, 0.3, 0.6)
    S(cv, union(ell(0.5, 0.760, 0.285, 0.066), rect(0.215, 0.722, 0.785, 0.760), ell(0.5, 0.722, 0.285, 0.066)), hgrad('#48505e', '#0a0c11', 0.22, 0.75), 0.020, 0.8, 0.3, 0.7)
    S(cv, ell(0.5, 0.720, 0.275, 0.061), '#14181f', 0.010, 0.9, 0.0, 0.4)
    cv.mul(blur(ell(0.50, 0.722, 0.20, 0.034), 0.012), 0.6)
    for k, q in enumerate((0.0, 0.055, 0.110)):                               # the field that carries it
        m = np.maximum(arc(0.5, 0.640, 0.190 + q, 0.080 + 0.35 * q, 200, 340, 0.008), 0)
    # --- the ingot
    TL, TR, BR, BL = (0.170, 0.365), (0.640, 0.435), (0.672, 0.612), (0.130, 0.525)
    tl, tr, br = (0.372, 0.292), (0.832, 0.350), (0.872, 0.512)
    front, topf, endf = poly([TL, TR, BR, BL]), poly([TL, tl, tr, TR]), poly([TR, tr, br, BR])
    whole = union(front, topf, endf)
    cv.glow(whole, '#8adcff', 0.030, 0.55)
    n = 0.5 * noise(cv.rng, 14, 3) + 0.5 * noise(cv.rng, 40, 2)
    fr = np.clip((n - 0.40) * 3.2, 0, 1)[..., None]
    red = np.clip((XN - 0.545) / 0.15, 0, 1)[..., None]                       # heat that is still inside
    cf = C('#6f9cc4') * (1 - 0.62 * fr) + C('#f0fbff') * 0.62 * fr
    ct = C('#bfe2f6') * (1 - 0.8 * fr) + C('#ffffff') * 0.8 * fr
    S(cv, front, np.clip(cf * (1 - 0.75 * red) + C('#d83a1c') * 0.75 * red, 0, 1).astype(np.float32), 0.020, 0.5, 0.35, 0.65)
    S(cv, topf, np.clip(ct * (1 - 0.35 * red) + C('#ff9a6a') * 0.35 * red, 0, 1).astype(np.float32), 0.014, 0.5, 0.0, 0.5)
    S(cv, endf, rgrad(0.762, 0.472, 0.17, '#ffe08a', '#e8361a', 0.9), 0.014, 0.4, 0.0, 0.6)
    cv.glow(endf, '#ff5a20', 0.040, 0.85)
    cv.over('#ffffff', np.maximum(line([TL, TR], 0.013), line([TL, BL], 0.010)) * 0.75)
    cv.over('#5a86ac', poly([lerp(TL, TR, 0.22), lerp(TL, TR, 0.60), lerp(BL, BR, 0.60), lerp(BL, BR, 0.22)]) * 0.0)
    st = [quadpt([TL, TR, BR, BL], u, v) for u, v in ((0.20, 0.30), (0.58, 0.30), (0.58, 0.74), (0.20, 0.74))]
    S(cv, poly(st), np.clip(cf * 0.80, 0, 1).astype(np.float32), -0.010, 0.3, 0.0, 0.4, ow=0.006)     # the founder's stamp: a snowflake
    sxy = quadpt([TL, TR, BR, BL], 0.39, 0.52)
    fl = many([line([(sxy[0] + 0.050 * math.cos(math.radians(a)) * 1.1, sxy[1] + 0.046 * math.sin(math.radians(a))), (sxy[0] - 0.050 * math.cos(math.radians(a)) * 1.1, sxy[1] - 0.046 * math.sin(math.radians(a)))], 0.011) for a in (8, 68, 128)])
    cv.over('#f4fdff', fl)
    # --- vapour: thin veils fall from the ingot, lie on the magnet, run over its edge and spread on the floor
    st_ = cv2.GaussianBlur(noise(cv.rng, 17, 3), (0, 0), sigmaX=1.2, sigmaY=17)
    st_ = np.clip((st_ - st_.min()) / (st_.max() - st_.min() + 1e-6), 0, 1)
    wv = noise(cv.rng, 9, 3)
    ye = np.interp(XN[0], [0.13, 0.672], [0.525, 0.612])[None, :]
    d = np.clip((YN - ye) / 0.12, 0, 4)
    veil = np.clip((YN - ye + 0.008) / 0.012, 0, 1) * np.exp(-d * 1.05) * np.clip((st_ - 0.26) * 2.4, 0, 1) * np.clip(np.minimum(XN - 0.145, 0.650 - XN) / 0.03, 0, 1) * (YN < 0.735)
    pool = blur(ell(0.5, 0.722, 0.262, 0.046), 0.012) * np.clip(0.55 + 0.9 * (wv - 0.35), 0, 1)
    rim = 0.735 + 0.064 * np.sqrt(np.clip(1 - ((XN - 0.5) / 0.285) ** 2, 0, 1))
    pour = np.clip((YN - rim + 0.012) / 0.02, 0, 1) * np.exp(-np.clip(YN - rim, 0, 1) / 0.055) * np.clip((st_ - 0.36) * 3.0, 0, 1) * np.clip((0.292 - np.abs(XN - 0.5)) / 0.02, 0, 1)
    fog = np.maximum(np.maximum(veil * 0.95, pool * 0.85), pour * 0.95)
    r = np.random.default_rng(12)
    bank = Z()
    for i in range(26):                                                       # the bank on the floor, puff by puff
        x = -0.04 + 1.08 * i / 25
        h_ = 0.050 + 0.055 * abs((x - 0.5) * 2) ** 1.5 + 0.022 * r.random()
        bank = np.maximum(bank, ell(x, 0.985 - 0.020 * r.random(), 0.075, h_ * 1.35, 3.5))
    lit = np.clip(0.62 + 5.0 * (blur(bank, 0.012) - blur(shift(bank, 0.012, 0.022), 0.012)) + 0.7 * (wv - 0.5), 0, 1)[..., None]
    cv.over('#f2fbff', fog.astype(np.float32))
    cv.over((C('#7fa8c8') * (1 - lit) + C('#ffffff') * lit).astype(np.float32), blur(bank, 0.004) * 0.94)
    return fin(cv, 'violet')


@reg
def fb5_cometary_volatile_refinery():
    """a big claw holds the heart of a comet; what boils off runs into four jars, each to its own"""
    cv = Canvas(7267)
    K.space(cv, '#070d22', neb='#142a58', nstars=60)
    cx, cy = 0.500, 0.300
    # --- glow and tail
    for a, L_, w, col, k in ((-30, 1.05, 0.22, '#5cc4ff', 1.0), (-20, 0.95, 0.10, '#f4fcff', 1.0), (-44, 0.85, 0.12, '#3a8cff', 1.0)):
        q = math.radians(a)
        ux, uy = math.cos(q), math.sin(q)
        m = poly([(cx - uy * 0.13, cy + ux * 0.13), (cx + uy * 0.13, cy - ux * 0.13), (cx + ux * L_ + uy * w, cy + uy * L_ - ux * w), (cx + ux * L_ - uy * w, cy + uy * L_ + ux * w)], 3.0)
        cv.add(col, blur(m, 0.022) * np.clip(1.05 - np.hypot(XN - cx, YN - cy) / L_, 0, 1) * k)
    cv.glow(ell(cx + 0.02, cy - 0.01, 0.20), '#8fdcff', 0.075, 1.25)
    # --- the third finger of the claw grips from behind
    S(cv, TB([(0.5, 0.090), (0.560, 0.200), (0.540, 0.420)], [0.056, 0.050, 0.030]), '#a85a1c', 0.018, 0.6, 0.3, 0.6)
    # --- nucleus: a dark lump, ice glows in its cracks and boils off in jets
    for a, l_, w in ((-155, 0.360, 0.050), (170, 0.350, 0.042), (-172, 0.300, 0.030), (128, 0.300, 0.040), (32, 0.330, 0.042), (-122, 0.270, 0.030)):
        q = math.radians(a)
        p, e = (cx + 0.110 * math.cos(q), cy + 0.085 * math.sin(q)), (cx + l_ * math.cos(q), cy + l_ * math.sin(q))
        cv.add('#c4f2ff', blur(TB([p, lerp(p, e, 0.5), e], [0.014, w, w * 2.2]), 0.013) * np.clip(1.45 * (1 - np.hypot(XN - cx, YN - cy) / l_), 0, 1))
    n = 0.55 * noise(cv.rng, 12, 3) + 0.45 * noise(cv.rng, 34, 2)
    m = boulder(cv, cx + 0.004, cy - 0.006, 0.158, 47, '#8c7e88', n, 0.13, 14, 1.26)
    cr = []
    for pts, w in (([(0.330, 0.290), (0.385, 0.262), (0.425, 0.292), (0.480, 0.270), (0.520, 0.300)], 0.017), ([(0.425, 0.292), (0.410, 0.345), (0.440, 0.400)], 0.013), ([(0.520, 0.300), (0.575, 0.280), (0.620, 0.310), (0.672, 0.300)], 0.016),
                   ([(0.480, 0.270), (0.500, 0.220), (0.485, 0.175)], 0.013), ([(0.575, 0.280), (0.590, 0.225)], 0.011), ([(0.520, 0.300), (0.530, 0.355), (0.565, 0.390)], 0.014)):
        cr.append(TB(pts, [w * 0.5] + [w] * (len(pts) - 2) + [w * 0.4]))
    ice = many(cr) * m
    cv.glow(ice, '#38c8ff', 0.020, 1.3)
    cv.over('#f0feff', ice)
    # --- funnel and pipes
    S(cv, poly([(0.395, 0.462), (0.605, 0.462), (0.535, 0.545), (0.465, 0.545)]), hgrad('#eef4fa', '#7a8a9e', 0.40, 0.60), 0.016, 0.8, 0.4, 0.65)
    S(cv, ell(0.5, 0.462, 0.108, 0.020), '#26303e', 0.006, 0.5, 0.0, 0.5, ow=0.007)
    J = ((0.170, '#f6fbff', '#c8d8e8'), (0.390, '#38a0ff', '#1450b8'), (0.610, '#e0a860', '#9a5c22'), (0.830, '#5ae07a', '#1c8a3e'))
    S(cv, line([(0.170, 0.640), (0.170, 0.572), (0.830, 0.572), (0.830, 0.640)], 0.034), '#c2ccd8', 0.013, 0.8, 0.4, 0.65)
    S(cv, line([(0.5, 0.540), (0.5, 0.575)], 0.044), '#d8e0ea', 0.014, 0.8, 0.0, 0.5)
    for x in (0.390, 0.610):
        S(cv, line([(x, 0.578), (x, 0.640)], 0.034), '#c2ccd8', 0.013, 0.8, 0.0, 0.55)
    # --- four jars
    S(cv, rect(-0.1, 0.905, 1.1, 1.1), vgrad('#4a5870', '#1a2232', 0.905, 1.0), 0.008, 0.4, 0.3, 0.4)
    for k, (x, c0, c1) in enumerate(J):
        w, t, b = 0.090, 0.655, 0.925
        S(cv, rrect(x - w, t, x + w, b, 0.034), hgrad('#e6f4ff', '#8fb0cc', x - w, x + w), 0.020, 0.9, 0.45, 0.65)
        lv = 0.725
        liq = rrect(x - w + 0.016, lv, x + w - 0.016, b - 0.016, 0.024)
        cv.glow(liq, c0, 0.022, 0.45)
        S(cv, liq, vgrad(c0, c1, lv, b), 0.016, 0.7, 0.0, 0.4, ow=0.006)
        cv.over(lighten(c0, 0.45), ell(x, lv + 0.004, w - 0.018, 0.013))
        if k == 0:                                                            # snow
            for a, q in ((-0.040, 0.026), (0.0, 0.034), (0.042, 0.026)):
                S(cv, ell(x + a, lv - 0.004, q, q * 0.8), '#ffffff', 0.012, 0.2, 0.0, 0.2, ow=0.005)
        elif k == 2:                                                          # tar
            cv.over('#5a2e0c', (CM([(x - 0.06, 0.80), (x - 0.01, 0.785), (x + 0.05, 0.81), (x + 0.03, 0.835), (x - 0.03, 0.83)]) + CM([(x - 0.03, 0.865), (x + 0.03, 0.855), (x + 0.06, 0.88), (x, 0.892)])).clip(0, 1) * 0.55)
        else:                                                                 # bubbles
            for a, y, q in ((-0.036, 0.800, 0.013), (0.030, 0.845, 0.016), (0.010, 0.775, 0.009), (-0.012, 0.875, 0.010)):
                cv.over('#ffffff', ring(x + a, y, q, q, 0.006) * 0.8)
        cv.add('#ffffff', rrect(x - w + 0.018, t + 0.045, x - w + 0.042, b - 0.045, 0.012) * 0.65)
        S(cv, rrect(x - w * 0.82, t - 0.022, x + w * 0.82, t + 0.026, 0.012), '#8a98ac', 0.013, 0.8, 0.3, 0.6, ow=0.008)
    # --- the claw
    st = agrad('#ffb84a', '#d0641a', 60)
    S(cv, line([(0.5, -0.05), (0.5, 0.075)], 0.080), '#7a8698', 0.026, 0.7, 0.4, 0.6)
    for g in (-1, 1):
        S(cv, TB([(0.5, 0.085), (0.5 + g * 0.150, 0.105), (0.5 + g * 0.232, 0.215)], [0.060, 0.058, 0.050]), st, 0.020, 0.8, 0.45, 0.65)
        S(cv, TB([(0.5 + g * 0.232, 0.215), (0.5 + g * 0.236, 0.330), (0.5 + g * 0.150, 0.432)], [0.050, 0.044, 0.016]), st, 0.018, 0.8, 0.45, 0.65)
        S(cv, ell(0.5 + g * 0.232, 0.215, 0.034), '#4a5668', 0.012, 0.8, 0.2, 0.6, ow=0.008)
    S(cv, ell(0.5, 0.085, 0.056), '#4a5668', 0.020, 0.8, 0.3, 0.6)
    S(cv, ell(0.5, 0.085, 0.022), '#ffe28a', 0.008, 0.9, 0.0, 0.5, ow=0.006)
    return fin(cv, 'violet')


@reg
def fb5_nitrogen_geyser_station():
    """Triton: a dark plume climbs from pink dimpled ground and bends in the wind; a mill wheel turns in it, Neptune above"""
    cv = Canvas(7268)
    hz = 0.690
    cv.fill(stops(YN, [(0.0, '#0a1450'), (0.30, '#2c3a9c'), (0.55, '#8a78c8'), (hz, '#ffc6cc')]))
    K.stars(cv, 60, region=lambda x, y: y < 0.40)
    K.planet(cv, 0.215, 0.228, 0.152, 'neptune')
    # --- ground: melon skin
    n = noise(cv.rng, 12, 3)
    ridge = hz + 0.022 * (noise(cv.rng, 6, 2)[0:1, :] - 0.5) * 2
    gm = np.clip((YN - ridge) / 0.004 + 0.5, 0, 1).astype(np.float32)
    cv.over(np.clip(stops(YN, [(hz, '#ffd4d0'), (0.80, '#eda6ac'), (1.0, '#b0607a')]) * (0.84 + 0.30 * n[..., None]), 0, 1).astype(np.float32), gm)
    from kit_props import craters
    r = np.random.default_rng(6)
    items = []
    for j, (y, sz) in enumerate(((0.722, 0.026), (0.752, 0.036), (0.795, 0.050), (0.855, 0.068), (0.935, 0.090))):
        for i in range(-1, int(1.0 / (sz * 2.3)) + 3):
            items.append((-0.02 + (i + 0.5 * (j % 2)) * sz * 2.35 + 0.02 * (r.random() - 0.5), y + 0.010 * (r.random() - 0.5), sz, sz * 0.34))
    craters(cv, items, 0.95)
    # --- plume: puff upon puff, dense and dark at the vent, thin and lit where the wind bends it
    path = [(0.335, 0.890), (0.337, 0.765), (0.330, 0.640), (0.332, 0.520), (0.358, 0.405), (0.430, 0.305), (0.550, 0.232), (0.700, 0.188), (0.865, 0.164), (1.060, 0.148)]
    wd = [0.034, 0.050, 0.066, 0.080, 0.094, 0.108, 0.120, 0.130, 0.138, 0.146]
    r = np.random.default_rng(4)
    M = 64
    for i in range(M):
        t = (1 - i / (M - 1)) * (len(path) - 1)
        k = min(len(path) - 2, int(t))
        x, y = lerp(path[k], path[k + 1], t - k)
        w = wd[k] + (wd[k + 1] - wd[k]) * (t - k)
        f = t / (len(path) - 1)                                               # 0 = vent, 1 = far down the wind
        dk = C('#2c1832') * (1 - f) + C('#5c4078') * f
        lt = C('#b8748c') * (1 - f) + C('#ffe0e6') * f
        al = 0.96 - 0.34 * f ** 2
        jj = []
        for j in range(4):
            a, q = r.random() * 6.283, w * 0.66 * math.sqrt(r.random())
            jj.append((-(0.55 * math.cos(a) + 0.83 * math.sin(a)) * q / (0.66 * w), x + q * math.cos(a), y + q * math.sin(a), w * (0.40 + 0.20 * r.random())))
        for li, px, py, rr in sorted(jj):                                     # shaded puffs first, the lit ones on the upper left side last
            li = 0.5 + 0.5 * li
            cv.over((dk * (1 - 0.35 * li) + lt * 0.35 * li).astype(np.float32), ell(px, py, rr, None, 2.0 + 3.0 * f) * al)
            q = (0.25 + 0.75 * li) * (0.55 + 0.45 * f)
            cv.over((dk * (1 - q) + lt * q).astype(np.float32), ell(px - 0.17 * rr, py - 0.24 * rr, rr * 0.68, None, 3.5 + 4.0 * f) * al * (0.35 + 0.55 * li))
    vent = ell(0.335, 0.892, 0.118, 0.035)
    S(cv, vent, '#d0808e', 0.014, 0.2, 0.3, 0.5)
    cv.over('#24121e', ell(0.335, 0.890, 0.078, 0.021))
    cv.over('#2e1a34', blur(TB([(0.335, 0.894), (0.336, 0.830), (0.336, 0.780)], [0.068, 0.080, 0.054]), 0.008) * 0.95)
    # --- the wheel: a wind engine with broad blades on a lattice tower, its vane shows where the gas blows
    wx, wy, R = 0.598, 0.530, 0.215
    S(cv, line([(wx, wy), (0.850, 0.492)], 0.022), '#8a98b8', 0.008, 0.7, 0.3, 0.6, ow=0.008)
    S(cv, CM([(0.815, 0.462), (0.925, 0.402), (0.915, 0.485), (0.925, 0.572), (0.815, 0.525)]), '#ff7a34', 0.012, 0.5, 0.35, 0.65, ow=0.009)
    lg = lambda g, t: (wx + g * (0.020 + 0.100 * t), wy + (0.905 - wy) * t)
    for t0, t1 in ((0.40, 0.66), (0.66, 0.97)):
        S(cv, many([seg(lg(-1, t0), lg(1, t1), 0.014), seg(lg(1, t0), lg(-1, t1), 0.014)]), '#7a88ac', 0.005, 0.6, 0.2, 0.6, ow=0.007)
    for g in (-1, 1):
        S(cv, line([lg(g, 0.05), lg(g, 1.0)], 0.027), '#5c6a90', 0.010, 0.7, 0.4, 0.65)
    N = 12
    for i in range(N):
        P = lambda q, da: (wx + R * q * math.cos(math.radians(360.0 / N * i + 7 + da)), wy + R * q * math.sin(math.radians(360.0 / N * i + 7 + da)))
        S(cv, poly([P(0.30, -8), P(1.0, -11), P(1.03, 5), P(0.32, 6)]), ('#fbfdff', '#ffcf45')[i % 2], 0.012, 0.6, 0.35, 0.65, ow=0.009)
    S(cv, ring(wx, wy, R * 0.68, R * 0.68, 0.013), '#8a98b8', 0.005, 0.7, 0.15, 0.6, ow=0.007)
    S(cv, ell(wx, wy, 0.050), '#ff8a2e', 0.022, 0.9, 0.35, 0.65)
    # --- the station
    S(cv, line([(0.735, 0.905), (0.800, 0.905)], 0.030), '#8a98b8', 0.010, 0.7, 0.2, 0.6, ow=0.008)
    S(cv, union(ell(0.862, 0.850, 0.082, 0.070) * band(-1, 0.852), rect(0.780, 0.848, 0.944, 0.915)), '#f2f4fa', 0.022, 0.6, 0.45, 0.65)
    for x in (0.815, 0.862, 0.909):
        cv.glow(ell(x, 0.868, 0.013), '#ffb040', 0.014, 0.8)
        cv.over('#ffe08a', ell(x, 0.868, 0.0145))
    return fin(cv, 'violet')


@reg
def fb5_long_night_habitat():
    """a dome with its own little sun on a mast: houses, a lawn, children at play; outside utter darkness"""
    cv = Canvas(7269)
    cv.fill(vgrad('#010208', '#04081a'))
    K.stars(cv, 90, region=lambda x, y: y < 0.80)
    n = noise(cv.rng, 11, 3)
    gm = np.clip((YN - 0.815) / 0.005 + 0.5, 0, 1).astype(np.float32)
    cv.over(np.clip(vgrad('#22304e', '#080c18', 0.81, 1.0) * (0.6 + 0.7 * n[..., None]), 0, 1).astype(np.float32), gm)
    cx, by, R = 0.500, 0.820, 0.415
    dome = union(ell(cx, by - 0.02, R, R * 1.42) * band(-1, by), Z())
    cv.glow(dome, '#ffb040', 0.055, 0.50)
    cv.add('#ffb858', blur(ell(cx, 0.880, 0.46, 0.050), 0.030) * 0.65)

    def inside():
        sx, sy = 0.500, 0.355
        d = np.hypot(XN - sx, YN - sy)
        cv.fill(stops(d, [(0.0, '#fffbe0'), (0.10, '#ffe98a'), (0.24, '#ffc850'), (0.42, '#f29a34'), (0.60, '#b8601e')]))
        K.rays(cv, sx, sy, '#fff6c0', n=16, strength=0.35, length=0.5)
        cv.over('#7a9a3a', np.clip((YN - 0.655 + 0.02 * np.cos(XN * 14)) / 0.006 + 0.5, 0, 1).astype(np.float32) * 0.9)
        lawn = np.clip((YN - 0.700) / 0.006 + 0.5, 0, 1).astype(np.float32)
        cv.over(np.clip(stops(YN, [(0.70, '#b8e85a'), (0.85, '#58b040')]) * (0.88 + 0.24 * n[..., None]), 0, 1).astype(np.float32), lawn)
        for x, s in ((0.120, 0.15), (0.355, 0.13), (0.655, 0.14), (0.890, 0.15)):
            K.tree(cv, x, 0.715, s, 'round', leaf='#7ab83a')
        house(cv, 0.235, 0.735, 0.185, 90, '#fff6e0', '#d8432c')
        house(cv, 0.785, 0.735, 0.195, 90, '#ffeccc', '#3f6ad0')
        S(cv, TB([(0.500, 0.790), (0.500, 0.400)], [0.030, 0.018]), '#f4e6c4', 0.009, 0.7, 0.3, 0.6)
        cv.glow(ell(sx, sy, 0.075), '#fff2a0', 0.060, 1.3)
        cv.over('#ffffff', ell(sx, sy, 0.072))
        cv.over('#ffd860', ring(sx, sy, 0.080, 0.080, 0.014))
    within(cv, dome, inside)
    # --- children
    kid(cv, 0.355, 0.832, 0.255, '#e83a30', '#2f4a9a', '#3a2214', '#e0a880', arms=[((-0.20, 0.72), (-0.30, 0.86)), ((0.21, 0.75), (0.33, 0.88))], feet=[((-0.10, 0.23), (-0.16, 0.06)), ((0.085, 0.22), (0.085, 0.045))], front=True, d=1, ol=0.6)
    kid(cv, 0.655, 0.828, 0.240, '#3a7ae8', '#f0f0f4', '#e0b050', '#f0c8a8', arms=[((-0.22, 0.66), (-0.33, 0.78)), ((0.22, 0.60), (0.29, 0.50))], feet=[((-0.085, 0.22), (-0.085, 0.045)), ((0.11, 0.25), (0.20, 0.13))], front=True, d=-1, ol=0.6, bunches='#ff5a8a')
    S(cv, ell(0.505, 0.590, 0.034), '#ff5a2a', 0.016, 0.8, 0.2, 0.6, ow=0.007)
    cv.over('#fff4e0', TB([(0.482, 0.575), (0.505, 0.590), (0.530, 0.600)], [0.008, 0.012, 0.008]))
    # --- the glass: ribs, glints, the ring at its foot
    rib = many([arc(cx, by - 0.02, R * k, R * 1.42, 180, 360, 0.0085) for k in (0.36, 0.76)] + [arc(cx, by - 0.02 - R * 1.42 * q, R * math.sqrt(1 - q * q), 0.035, 0, 180, 0.0085) for q in (0.42, 0.78)])
    cv.over('#fff0c8', rib * dome * 0.42)
    S(cv, arc(cx, by - 0.02, R, R * 1.42, 180, 360, 0.018), '#dfeaf4', 0.007, 0.9, 0.0, 0.6, ow=0.007)
    cv.add('#ffffff', TB([(0.160, 0.640), (0.180, 0.470), (0.262, 0.330)], [0.008, 0.030, 0.008]) * 0.55)
    S(cv, union(ell(cx, 0.862, R + 0.035, 0.038), rect(cx - R - 0.035, 0.828, cx + R + 0.035, 0.862), ell(cx, 0.828, R + 0.035, 0.022)) * sub(np.ones_like(XN), ell(cx, 0.818, R - 0.005, 0.022)), hgrad('#c8d4e2', '#5a6880', 0.05, 0.95), 0.014, 0.7, 0.4, 0.65)
    for x in (0.16, 0.30, 0.44, 0.58, 0.72, 0.86):
        cv.over('#ffd880', ell(x, 0.872 + 0.0 * x, 0.0125))
        cv.glow(ell(x, 0.872, 0.011), '#ffb040', 0.014, 0.7)
    return fin(cv, 'violet')


@reg
def fb5_kuiper_cryovault():
    """a tunnel cut in blue ice; amber capsules line both walls, in each a seed"""
    cv = Canvas(7270)
    vx, vy = 0.500, 0.445
    n, n2 = noise(cv.rng, 7, 4), noise(cv.rng, 22, 2)
    d = np.hypot((XN - vx) / 0.92, YN - vy)
    ice = stops(d, [(0.0, '#ffffff'), (0.06, '#dff8ff'), (0.14, '#8fdcff'), (0.30, '#3a9ae0'), (0.55, '#175fae'), (0.90, '#082a62')])
    cv.fill(np.clip(ice * (0.74 + 0.36 * n + 0.18 * n2)[..., None], 0, 1).astype(np.float32))
    # floor: a cut path; edges run to the far light
    fl = poly([(vx - 0.045, vy + 0.085), (vx + 0.045, vy + 0.085), (1.02, 1.10), (-0.02, 1.10)])
    cv.over(np.clip(vgrad('#c8f2ff', '#1c4f94', vy + 0.08, 1.0) * (0.86 + 0.28 * n[..., None]), 0, 1).astype(np.float32), fl)
    ce = poly([(vx - 0.045, vy - 0.095), (vx + 0.045, vy - 0.095), (0.90, -0.10), (0.10, -0.10)])
    cv.mul(ce, 0.35)
    for s in (1.55, 2.35, 3.55, 5.3):                                         # chisel marks: ribs of the vault
        m = ring(vx, vy, 0.092 * s, 0.118 * s, 0.010 * s)
        cv.add('#d8f6ff', shift(m, -0.002 * s, -0.003 * s) * (1 - fl) * 0.35)
        cv.mul(shift(m, 0.002 * s, 0.003 * s) * (1 - fl), 0.45)
    for pts in ([(0.30, 0.02), (0.36, 0.14), (0.33, 0.22), (0.40, 0.30)], [(0.70, 0.03), (0.63, 0.13), (0.66, 0.24)], [(0.36, 0.14), (0.44, 0.17)]):
        cv.add('#e8fbff', line(pts, 0.007) * 0.6)
    dr = union(rect(vx - 0.036, vy - 0.030, vx + 0.036, vy + 0.085), ell(vx, vy - 0.030, 0.036))
    cv.glow(dr, '#ffffff', 0.040, 1.0)
    cv.over('#ffffff', dr)

    def capsule(x, y, h, g):
        """an amber glass capsule of half height h, a dark seed with a small shoot inside"""
        w = 0.56 * h
        nn = 0.0
        cv.mul(blur(ell(x + 0.10 * h, y + 0.10 * h, w * 1.25, h * 1.12), 0.12 * h), 0.55)                              # niche in the ice
        S(cv, rrect(x - w * 1.22, y - h * 1.18, x + w * 1.22, y + h * 1.18, w * 1.05), '#0d3a78', -0.12 * h, 0.3, 0.0, 0.5, ow=max(0.004, 0.06 * h))
        cv.glow(ell(x, y, w * 0.8, h * 0.8), '#ff9a1e', 0.30 * h, 0.85)
        body = rrect(x - w, y - h, x + w, y + h, w * 0.98)
        c = stops(np.hypot((XN - x) / w, (YN - y) / h), [(0.0, '#fff6b8'), (0.45, '#ffd04a'), (0.85, '#f28a14'), (1.15, '#a84a06')])
        S(cv, body, c, 0.22 * h, 0.8, 0.0, 0.65, ow=max(0.004, 0.06 * h))
        sd = CM([(x, y - 0.20 * h), (x + 0.26 * h, y + 0.06 * h), (x + 0.22 * h, y + 0.42 * h), (x, y + 0.56 * h), (x - 0.22 * h, y + 0.42 * h), (x - 0.26 * h, y + 0.06 * h)])
        S(cv, sd, '#5a2a0e', 0.10 * h, 0.7, 0.2, 0.5, ow=max(0.003, 0.04 * h))
        cv.over('#3f8a2a', TB([(x, y - 0.16 * h), (x + 0.02 * h, y - 0.36 * h), (x + 0.16 * h, y - 0.52 * h)], [0.09 * h, 0.09 * h, 0.05 * h]))
        cv.over('#4fa834', union(rot(ell(x + 0.20 * h, y - 0.55 * h, 0.17 * h, 0.085 * h), 25, x + 0.20 * h, y - 0.55 * h), rot(ell(x - 0.10 * h, y - 0.45 * h, 0.14 * h, 0.075 * h), -25, x - 0.10 * h, y - 0.45 * h)))
        cv.add('#ffffff', TB([(x - w * 0.55, y + 0.35 * h), (x - w * 0.62, y - 0.15 * h), (x - w * 0.35, y - 0.62 * h)], [0.05 * h, 0.15 * h, 0.05 * h]) * 0.75)
        for t in (-1, 1):                                                     # steel caps
            S(cv, rrect(x - w * 0.74, y + t * h * 0.98 - 0.11 * h, x + w * 0.74, y + t * h * 0.98 + 0.11 * h, 0.06 * h), '#dfeaf4', 0.05 * h, 0.8, 0.1, 0.55, ow=max(0.003, 0.04 * h))
    for s in (1.32, 1.95, 2.95, 4.45):
        for g in (-1, 1):
            for t in (-0.80, 0.02, 0.84):
                capsule(vx + g * 0.0905 * s * (1.0 - 0.05 * abs(t)), vy + 0.080 * t * s + 0.004 * s, 0.0325 * s, g)
    cv.add('#ffa030', blur(fl, 0.01) * np.clip(np.abs(XN - vx) * 2.2, 0, 1) * 0.30)
    return fin(cv, 'violet')


def blossom(cv, cl, seed, ramp=((0.0, '#c23c78'), (0.38, '#ff7eb4'), (0.70, '#ffb4d4'), (1.0, '#fff0f6')), dabs=30):
    """a tree in flower: cl = clumps (x, y, r), painted back to front, each lit from the upper left"""
    r = np.random.default_rng(seed)
    for x, y, q in cl:
        t = np.clip(0.52 - 0.52 * ((XN - x) * 0.62 + (YN - y) * 0.86) / q, 0, 1)
        m = union(ell(x, y, q * 0.84, q * 0.78), many([ell(x + q * 0.74 * math.cos(a), y + q * 0.68 * math.sin(a), q * (0.27 + 0.09 * r.random())) for a in np.linspace(0, 6.283, 12)[:-1]]))
        S(cv, m, stops(t, list(ramp)), 0.20 * q, 0.15, 0.35, 0.35, ow=0.006)
        for i in range(dabs):
            a, d = r.random() * 6.283, math.sqrt(r.random()) * q * 0.98
            px, py = x + d * math.cos(a), y + d * math.sin(a) * 0.92
            l = 0.52 - 0.52 * ((px - x) * 0.62 + (py - y) * 0.86) / q
            s = 0.0075 + 0.0050 * r.random()
            c = ('#ffffff', '#fff2f8', '#ffd0e4')[int(r.integers(0, 3))] if l + 0.25 * (r.random() - 0.5) > 0.42 else ('#ff9cc6', '#e85c98', '#ffc0da')[int(r.integers(0, 3))]
            cv.over(c, ell(px, py, s, s * 0.85) * 0.95)


def lit(x, y, r, c0, c1, k=1.0):
    """a colour field for a round thing at (x, y): c0 on its upper left, c1 on its lower right"""
    t = np.clip(0.5 + 0.5 * k * ((XN - x) * 0.62 + (YN - y) * 0.78) / r, 0, 1)[..., None]
    return (C(c0) * (1 - t) + C(c1) * t).astype(np.float32)


def hexfab(cv, x, y, r, reach, c=(0.5, 0.505)):
    """a flying six-sided fabricator, seen from the front: frame, glowing workshop, an arm to every point in reach"""
    ow = 0.0075
    for tx, ty in reach:
        a = math.atan2(ty - y, tx - x)
        p = (x + 0.80 * r * math.cos(a), y + 0.80 * r * math.sin(a))
        mx, my = 0.5 * (p[0] + tx), 0.5 * (p[1] + ty)
        q = math.hypot(mx - c[0], my - c[1])
        e = (mx + (mx - c[0]) / q * 0.26 * r, my + (my - c[1]) / q * 0.26 * r)
        S(cv, TB([p, e, (tx, ty)], [0.24 * r, 0.21 * r, 0.13 * r]), '#a9b6d2', 0.07 * r, 0.7, 0.3, 0.6, ow=ow)
        S(cv, ell(e[0], e[1], 0.145 * r), '#ffa03a', 0.05 * r, 0.8, 0.1, 0.55, ow=0.006)
        b = math.atan2(ty - e[1], tx - e[0])
        for g in (-1, 1):                                                     # two fingers
            S(cv, TB([(tx, ty), (tx + 0.20 * r * math.cos(b + g * 1.0), ty + 0.20 * r * math.sin(b + g * 1.0)), (tx + 0.34 * r * math.cos(b + g * 0.45), ty + 0.34 * r * math.sin(b + g * 0.45))], [0.11 * r, 0.10 * r, 0.05 * r]), '#dfe6f2', 0.03 * r, 0.7, 0.1, 0.6, ow=0.005)
    q = math.hypot(x - c[0], y - c[1])
    ux, uy = (x - c[0]) / q, (y - c[1]) / q
    for g in (-0.42, 0.42):                                                   # breath of the jets that hold its place
        a, b = (x + ux * 0.86 * r - uy * g * r, y + uy * 0.86 * r + ux * g * r), (x + ux * 1.42 * r - uy * g * 1.25 * r, y + uy * 1.42 * r + ux * g * 1.25 * r)
        cv.add('#7af0ff', blur(TB([a, b], [0.15 * r, 0.30 * r]), 0.06 * r) * 0.55)
    rt = math.pi / 6
    S(cv, many([regpoly(x + 0.055 * r * k, y + 0.075 * r * k, r, 6, rt) for k in range(4)]), '#343c5a', 0.08 * r, 0.5, 0.45, 0.65, ow=ow)
    S(cv, regpoly(x, y, r, 6, rt), lit(x, y, r, '#ffffff', '#8793b4'), 0.13 * r, 0.8, 0.0, 0.6, ow=ow)
    for k in range(6):                                                        # corner bolts
        a = rt + math.pi / 3 * k
        cv.over('#4a5474', ell(x + 0.845 * r * math.cos(a), y + 0.845 * r * math.sin(a), 0.060 * r))
    S(cv, regpoly(x, y, 0.72 * r, 6, rt), '#07202a', -0.05 * r, 0.4, 0.0, 0.5, ow=0.006)
    core = regpoly(x, y, 0.62 * r, 6, rt)
    cv.glow(core, '#18e8d0', 0.22 * r, 0.9)
    cv.over(rgrad(x, y, 0.70 * r, '#d0fff8', '#0a8f94'), core)
    icube(cv, x, y + 0.07 * r, 0.31 * r, ('#ffffff', '#c4fff6', '#2f9aa0'), '#06333a', port=False, w=0.0070)      # what is being made
    cv.over('#0c3a4a', TB([(x, y - 0.62 * r), (x, y - 0.36 * r)], [0.26 * r, 0.09 * r]))                            # the print head over it


@reg
def fb7_deep_fabricator_swarm():
    """six flying fabricators ring a hull and hand one glowing part from one to the next"""
    cv = Canvas(7271)
    K.space(cv, '#160a34', neb='#5a22a8', nstars=80, neb2='#0c6a78')
    c, R = (0.500, 0.505), (0.336, 0.322)
    at = lambda a, k=1.0: (c[0] + k * R[0] * math.cos(math.radians(a)), c[1] + k * R[1] * math.sin(math.radians(a)))
    for a in range(-176, -2, 6):                                              # the way the part has come: a brightening arc
        k = ((a + 180) / 180.0) ** 1.6
        m = line([at(a), at(a + 7)], 0.012 + 0.018 * k)
        cv.add('#ff9a28', blur(m, 0.008) * k * 0.9)
        cv.add('#ffe8b0', line([at(a), at(a + 7)], 0.006 + 0.008 * k) * k * 0.8)
    # --- the hull: a fat drum, its front towards us
    f, b, r = (0.470, 0.535), (0.560, 0.440), 0.122
    q = math.hypot(b[0] - f[0], b[1] - f[1])
    nx, ny = -(b[1] - f[1]) / q * r, (b[0] - f[0]) / q * r
    body = union(ell(b[0], b[1], r), poly([(f[0] + nx, f[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (f[0] - nx, f[1] - ny)]), ell(f[0], f[1], r))
    S(cv, body, lit(0.51, 0.48, 0.19, '#9a88cc', '#2c2054'), 0.040, 0.6, 0.6, 0.65)
    for t in (0.34, 0.66, 0.98):                                              # rings of lit windows
        p = lerp(f, b, t)
        w = many([arc(p[0], p[1], r * 0.985, r * 0.985, a, a + 11, 0.0135) for a in range(-150, 70, 17)]) * body
        cv.glow(w, '#ffb040', 0.010, 0.8)
        cv.over('#ffe6a0', w)
    S(cv, ell(f[0], f[1], r), lit(f[0], f[1], r, '#efe6ff', '#7a6aa8'), 0.020, 0.7, 0.0, 0.6)
    S(cv, ring(f[0], f[1], r * 0.68, r * 0.68, 0.016), '#5a4a88', 0.006, 0.5, 0.0, 0.4, ow=0.005)
    for k in range(8):
        a = math.radians(45 * k + 22)
        cv.over('#ffdf90', ell(f[0] + r * 0.68 * math.cos(a), f[1] + r * 0.68 * math.sin(a), 0.0120))
    S(cv, ell(f[0], f[1], r * 0.40), '#2c2050', 0.012, 0.6, 0.0, 0.6, ow=0.007)
    cv.glow(ell(f[0], f[1], r * 0.24), '#38f0e0', 0.018, 0.9)
    cv.over('#c8fff6', ell(f[0], f[1], r * 0.24))
    # --- the ring of fabricators, the far ones first
    A = (-90, -30, -150, 30, 150, 90)
    for a in A:
        rr = 0.099 + 0.009 * math.sin(math.radians(a))
        x, y = at(a)
        reach = []
        for g in (-1, 1):
            hand = (a == -30 and g == 1) or (a == 30 and g == -1)
            reach.append(at(a + g * (25.0 if hand else 23.5), 1.0))
        hexfab(cv, x, y, rr, reach)
    px, py = at(0)
    g_ = K.gear(px, py, 0.066, 8, hole=0.024)
    cv.glow(g_, '#ff8a18', 0.060, 1.3)
    cv.glow(g_, '#ffe090', 0.020, 1.0)
    S(cv, g_, lit(px, py, 0.06, '#ffffff', '#ffb02e'), 0.014, 0.9, 0.0, 0.55, ow=0.006)
    return fin(cv, 'violet')


def icube(cv, x, y, a, cols=('#ffffff', '#cddaf4', '#7488bc'), line_='#22356e', port=True, w=0.0085):
    """a solid cube in isometric view, (x, y) its middle, a its edge: light from the upper left"""
    V = [(x + a * math.cos(math.radians(-90 + 60 * i)), y + a * math.sin(math.radians(-90 + 60 * i))) for i in range(6)]
    c = (x, y)
    top, left, right = [V[5], V[0], V[1], c], [V[5], c, V[3], V[4]], [c, V[1], V[2], V[3]]
    for q, col in zip((top, left, right), cols):
        cv.over(col, poly(q))
    if port:                                                                  # every face is a small machine: a frame with an eye
        for q, dk, lt in ((left, '#5a74b8', '#38e0ff'), (right, '#34477e', '#20b8e8')):
            cv.over(dk, poly([quadpt(q, u, v) for u, v in ((0.22, 0.22), (0.78, 0.22), (0.78, 0.78), (0.22, 0.78))]))
            cv.over(lt, poly([quadpt(q, u, v) for u, v in ((0.36, 0.36), (0.64, 0.36), (0.64, 0.64), (0.36, 0.64))]))
        cv.over('#dfe8fa', poly([quadpt(top, u, v) for u, v in ((0.24, 0.24), (0.76, 0.24), (0.76, 0.76), (0.24, 0.76))]))
    e = [line([V[i], V[(i + 1) % 6]], w) for i in range(6)] + [line([c, V[i]], w * 0.8) for i in (1, 3, 5)]
    cv.over(line_, many(e) * 0.85)
    cv.over('#ffffff', many([line([V[5], V[0]], w * 0.7), line([V[0], V[1]], w * 0.7)]) * 0.8)
    return V


def wcube(cv, x, y, a, col='#7ae4ff', k=1.0, w=0.0105):
    """the outline of a cube that is still to come"""
    V = [(x + a * math.cos(math.radians(-90 + 60 * i)), y + a * math.sin(math.radians(-90 + 60 * i))) for i in range(6)]
    c = (x, y)
    cv.add(col, poly(V) * 0.10 * k)
    e = many([line([V[i], V[(i + 1) % 6]], w) for i in range(6)] + [line([c, V[i]], w) for i in (1, 3, 5)])
    cv.glow(e, '#2ab0ff', 0.010, 0.6 * k)
    cv.over(col, e * k)


@reg
def fb7_deep_replicator_grid():
    """a grid of white cubes grows: the next ones are outlines, a small robot brings one"""
    cv = Canvas(7272)
    cv.fill(rgrad(0.46, 0.46, 0.75, '#1d4a9c', '#050c26', 0.85))
    a, cx, cy = 0.108, 0.445, 0.455
    P = lambda i, j, k: (cx + (i - j) * a * 0.866, cy + (i + j) * a * 0.5 - k * a)
    g = Z()
    for i in range(-6, 12):                                                   # the plan on the floor
        g = np.maximum(g, line([P(i - 0.5, -8, -0.5), P(i - 0.5, 12, -0.5)], 0.0065))
        g = np.maximum(g, line([P(-8, i - 0.5, -0.5), P(12, i - 0.5, -0.5)], 0.0065))
    cv.over('#4a9af0', g * np.clip(1.15 - np.hypot(XN - 0.5, YN - 0.55) / 0.62, 0, 1) * 0.60)
    h = [[3, 3, 2, 1], [3, 2, 1, 1], [2, 1, 1, 0], [1, 1, 0, 0]]
    cv.mul(blur(poly([P(-0.6, 3.6, -0.5), P(-0.6, -0.6, -0.5), P(3.7, -0.6, -0.5), P(3.7, 1.7, -0.5), P(1.7, 3.7, -0.5)]), 0.03), 0.5)
    wire = {(3, 2, 0): 1.0, (2, 3, 0): 1.0, (3, 3, 0): 0.60, (1, 4, 0): 0.75, (4, 1, 0): 1.0, (0, 4, 0): 0.5, (4, 0, 0): 0.6}
    jobs = [((i, j, k), None) for i in range(4) for j in range(4) for k in range(h[i][j])] + list(wire.items())
    for (i, j, k), w in sorted(jobs, key=lambda q: (q[0][0] + q[0][1], q[0][2])):
        x, y = P(i, j, k)
        if w is None:
            s = 1.0 - 0.05 * ((i * 7 + j * 3 + k * 5) % 3)
            icube(cv, x, y, a, tuple(np.clip(C(q) * s, 0, 1) for q in ('#ffffff', '#cddaf4', '#6f83ba')))
        else:
            wcube(cv, x, y, a, k=w)
    # --- the robot comes with the next one
    x, y = P(4, 1, 0)
    y -= 0.150
    cv.add('#7ae4ff', poly([(x - a * 0.80, y + 0.05), (x + a * 0.80, y + 0.05), (x + a * 0.80, y + 0.15), (x - a * 0.80, y + 0.15)]) * 0.18)
    icube(cv, x, y, a)
    bx, by = x + 0.004, y - 0.205
    for g_ in (-1, 1):                                                        # jets, arms
        S(cv, TB([(bx + g_ * 0.060, by - 0.010), (bx + g_ * 0.112, by - 0.018)], [0.026, 0.026]), '#7f8cb0', 0.010, 0.6, 0.2, 0.6, ow=0.007)
        S(cv, rrect(bx + g_ * 0.118 - 0.022, by - 0.052, bx + g_ * 0.118 + 0.022, by + 0.020, 0.012), '#dfe6f4', 0.012, 0.7, 0.3, 0.6, ow=0.007)
        fl = TB([(bx + g_ * 0.118, by + 0.022), (bx + g_ * 0.122, by + 0.078)], [0.034, 0.006])
        cv.glow(fl, '#2a90ff', 0.016, 0.9)
        cv.over('#d8f4ff', fl)
        S(cv, TB([(bx + g_ * 0.045, by + 0.035), (bx + g_ * 0.098, by + 0.110), (bx + g_ * 0.090, by + 0.185)], [0.032, 0.028, 0.026]), '#ffb44a', 0.011, 0.7, 0.3, 0.65, ow=0.007)
        S(cv, rrect(bx + g_ * 0.092 - 0.016, by + 0.170, bx + g_ * 0.092 + 0.016, by + 0.235, 0.008), '#4a587e', 0.008, 0.6, 0.2, 0.6, ow=0.006)
    S(cv, line([(bx, by - 0.060), (bx + 0.012, by - 0.105)], 0.012), '#c8d2e8', 0.004, 0.6, 0.0, 0.5, ow=0.006)
    cv.glow(ell(bx + 0.013, by - 0.108, 0.013), '#ff4a3a', 0.016, 0.8)
    cv.over('#ff6a4a', ell(bx + 0.013, by - 0.108, 0.0145))
    S(cv, ell(bx, by, 0.075, 0.068), lit(bx, by, 0.075, '#ffd070', '#e06a10'), 0.032, 0.9, 0.35, 0.65)
    S(cv, rrect(bx - 0.052, by - 0.022, bx + 0.052, by + 0.034, 0.026), '#0e1838', 0.010, 0.9, 0.0, 0.55, ow=0.006)
    for g_ in (-1, 1):
        cv.over('#7af0ff', ell(bx + g_ * 0.023, by + 0.012, 0.0125, 0.0145))
    return fin(cv, 'violet')


@reg
def fb7_deep_habitat_megaworks():
    """a city that has grown like a coral on a small rock: branch upon branch of lit modules, ships swim round it like fish"""
    cv = Canvas(7273)
    K.space(cv, '#070818', neb='#22206a', nstars=80)
    r = np.random.default_rng(7273)
    cv.glow(ell(0.50, 0.58, 0.26), '#ff7a48', 0.13, 0.55)
    n = noise(cv.rng, 12, 3)

    def limb(pts, w0, w1, t, tip=1.0):
        """one branch: pts from its root to its end, w0 / w1 = widths, t = nearness; rows of windows follow its bends"""
        P = np.array(pts, np.float64)
        m_ = len(P)
        D = []
        for i in range(m_ - 1):                                               # smooth path
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(m_ - 1, i + 2)]
            for q in np.arange(6) / 6.0:
                D.append(0.5 * ((2 * p1) + (-p0 + p2) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (-p0 + 3 * p1 - 3 * p2 + p3) * q ** 3))
        D = np.array(D + [P[-1]])
        L_ = np.concatenate([[0], np.cumsum(np.hypot(*(D[1:] - D[:-1]).T))])
        ws = w0 + (w1 - w0) * L_ / L_[-1]
        body = TB([tuple(q) for q in D[::2]] + [tuple(D[-1])], list(ws[::2]) + [w1])
        (xa, ya), (xb, yb) = D.min(0) - w0, D.max(0) + w0                     # only the part of the picture where the branch is
        sl = (slice(*np.searchsorted(YN[:, 0], (ya, yb))), slice(*np.searchsorted(XN[0], (xa, xb))))
        X, Y = XN[sl], YN[sl]
        best, S_, V_, W_ = np.full(X.shape, 9.0, np.float32), np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32), np.ones(X.shape, np.float32)
        for i in range(len(D) - 1):                                           # where along and across the branch every picture point lies
            a, b = D[i], D[i + 1]
            l_ = float(L_[i + 1] - L_[i])
            ux, uy = float((b[0] - a[0]) / l_), float((b[1] - a[1]) / l_)
            dx, dy = X - float(a[0]), Y - float(a[1])
            s = np.clip(dx * ux + dy * uy, 0, l_)
            d = np.hypot(dx - ux * s, dy - uy * s)
            k = d < best
            best[k], S_[k], V_[k], W_[k] = d[k], s[k] + float(L_[i]), (dy * ux - dx * uy)[k], float(ws[i])
        x, y = V_ / W_ + 0.5, S_
        S(cv, body, np.clip(lit(0.5, 0.55, 0.55, '#ff9a80', '#a84a6a') * ((0.40 + 0.66 * t) * (0.88 + 0.24 * n))[..., None], 0, 1).astype(np.float32), 0.30 * w1, 0.35, 0.50, 0.66, ow=0.009)
        sw = 0.062                                                            # joints between the modules
        j = Z()
        j[sl] = np.clip(1.5 - (0.5 * sw - np.abs((y / sw) % 1.0 - 0.5) * sw) / 0.0042, 0, 1)
        cv.mul(j * body, 0.50)
        nv, du = (1 if w1 < 0.050 else 2 if w1 < 0.070 else 3), sw / 2
        cu, cw = y / du, x * nv
        on = r.random((64, 4)) < 0.88
        k = on[np.clip(cu, 0, 63).astype(int), np.clip(cw, 0, 3).astype(int)]
        win = Z()
        win[sl] = np.clip((0.27 - np.abs(cu % 1 - 0.5)) / 0.08 + 0.5, 0, 1) * np.clip((0.25 - np.abs(cw % 1 - 0.5)) / 0.08 + 0.5, 0, 1) * k * (S_ > 0.02) * (S_ < L_[-1] - 0.014)
        win = win * body
        cv.glow(win, '#ff9a30', 0.008, 0.5 * t)
        cv.over('#fff0a0', win * (0.62 + 0.38 * t))
        if tip:                                                               # the youngest cell: a collar and a dome full of light
            u = D[-1] - D[-3]
            a = -math.degrees(math.atan2(u[1], u[0]))
            f = XY(float(D[-1][0]), float(D[-1][1]), a, w1)
            S(cv, KP.robe_m(L(f, [(0.02, -0.66), (0.30, -0.66), (0.30, 0.66), (0.02, 0.66)])), np.clip(C('#e8ecf8') * (0.55 + 0.45 * t), 0, 1), 0.10 * w1, 0.7, 0.3, 0.65, ow=0.007)
            dm = CM(L(f, [(0.28, -0.54), (0.62, -0.50), (0.88, -0.28), (0.96, 0.0), (0.88, 0.28), (0.62, 0.50), (0.28, 0.54)]))
            cv.glow(dm, '#ff9a20', 0.030, 1.0)
            c = f(0.50, 0.0)
            S(cv, dm, stops(np.hypot(XN - c[0], YN - c[1]) / (0.60 * w1), [(0.0, '#ffffff'), (0.45, '#fff2a0'), (1.0, '#ffb01e')]), 0.18 * w1, 0.8, 0.0, 0.62, ow=0.007)
    # --- the rock it has grown on
    import icons_r9_guard as GD
    GD.rock(cv, 0.500, 1.005, 0.200, 6, '#9a8a9a', 0.16, sx=1.45)
    # --- far branches first, then the near ones, each with its twigs
    for pts, w0, w1, t in (([(0.46, 0.62), (0.405, 0.44), (0.398, 0.300), (0.380, 0.190)], 0.066, 0.056, 0.30), ([(0.55, 0.62), (0.598, 0.46), (0.590, 0.320), (0.608, 0.195)], 0.066, 0.056, 0.28),
                           ([(0.40, 0.90), (0.26, 0.835), (0.160, 0.760)], 0.080, 0.062, 0.30), ([(0.60, 0.90), (0.75, 0.840), (0.850, 0.755)], 0.080, 0.062, 0.27),
                           ([(0.255, 0.640), (0.205, 0.565), (0.215, 0.490)], 0.044, 0.042, 0.42), ([(0.745, 0.640), (0.790, 0.560), (0.780, 0.480)], 0.044, 0.042, 0.40),
                           ([(0.37, 0.70), (0.22, 0.62), (0.140, 0.500), (0.135, 0.390)], 0.078, 0.062, 0.55), ([(0.63, 0.70), (0.79, 0.62), (0.865, 0.490), (0.868, 0.370)], 0.078, 0.062, 0.52),
                           ([(0.300, 0.500), (0.225, 0.395), (0.215, 0.285)], 0.064, 0.058, 0.70), ([(0.705, 0.500), (0.775, 0.385), (0.775, 0.265)], 0.064, 0.058, 0.66),
                           ([(0.380, 0.720), (0.405, 0.620), (0.390, 0.545)], 0.046, 0.044, 0.72), ([(0.615, 0.735), (0.595, 0.640), (0.612, 0.560)], 0.046, 0.044, 0.70),
                           ([(0.480, 0.880), (0.375, 0.715), (0.300, 0.560), (0.305, 0.410), (0.292, 0.300)], 0.112, 0.068, 0.84), ([(0.520, 0.880), (0.630, 0.715), (0.705, 0.555), (0.690, 0.405), (0.700, 0.285)], 0.112, 0.068, 0.80),
                           ([(0.500, 0.970), (0.500, 0.780), (0.482, 0.600), (0.505, 0.420), (0.497, 0.250)], 0.138, 0.078, 1.0)):
        limb(pts, w0, w1, t)
    # --- ships like small fish
    for x, y, a, s in ((0.120, 0.215, -28, 0.050), (0.190, 0.140, -22, 0.036), (0.885, 0.175, 205, 0.046), (0.115, 0.905, 20, 0.040)):
        f = XY(x, y, a, s)
        ray(cv, [f(-1.9, 0), f(-0.7, 0)], '#3aa8ff', 0.010, '#e8f8ff', 0.8, 0.010)
        S(cv, CM(L(f, [(0.85, 0.0), (0.25, -0.36), (-0.45, -0.20), (-0.85, -0.46), (-0.68, 0.0), (-0.85, 0.46), (-0.45, 0.20), (0.25, 0.36)])), '#f4f8ff', 0.008, 0.6, 0.0, 0.6, ow=0.006)
        cv.over('#2a62b0', ell(*f(0.36, -0.02), 0.17 * s))
    return fin(cv, 'violet')


def drop_of(cv, x, y, r, c0='#fff0a0', c1='#ffae1e', c2='#a84e04'):
    """a clear drop"""
    d = np.hypot(XN - x, YN - y) / r
    cv.glow(ell(x, y, r * 0.9), c1, 0.5 * r, 0.6)
    cv.over(stops(d, [(0.0, c0), (0.55, c1), (0.92, c2), (1.0, darken(c2, 0.3))]), ell(x, y, r))
    cv.add('#fff6c8', blur(ell(x + r * 0.26, y + r * 0.40, r * 0.45, r * 0.30), r * 0.14) * 0.85)
    cv.over('#ffffff', rot(ell(x - r * 0.36, y - r * 0.42, r * 0.30, r * 0.18), 35, x - r * 0.36, y - r * 0.42))


@reg
def fb9_photosynthesis_bays():
    """a leaf of thin green film, big as a field, spread in the sun; the sugar gathers in drops at its stem"""
    cv = Canvas(7274)
    K.space(cv, '#040a10', neb='#0c2a2a', nstars=80)
    sx, sy = 0.640, 0.330
    cv.glow(ell(sx, sy, 0.20), '#fff0a0', 0.12, 0.75)
    B, A_, L_ = (0.225, 0.800), 45.5, 0.930
    f = XY(B[0], B[1], A_, L_)
    ut = (0.215, 0.365, 0.515, 0.660, 0.800)
    wt = (0.195, 0.262, 0.270, 0.222, 0.138)

    def side(g):
        """the edge on one side: taut film between the tips of the spars"""
        t = [(0.0, 0.0)] + [(u, g * w) for u, w in zip(ut, wt)] + [(1.0, 0.0)]
        out = []
        for i in range(len(t) - 1):
            (a, b), (c, d) = t[i], t[i + 1]
            bow = -0.012 if 0 < i < len(t) - 2 else (0.050 if i == 0 else 0.018)
            for q in np.linspace(0, 1, 9)[:-1]:
                k = 4 * q * (1 - q) * bow
                n = math.hypot(c - a, d - b)
                out.append((a + (c - a) * q - g * (d * g - b * g) / n * k, b + (d - b) * q + g * (c - a) / n * k))
        return out + [(1.0, 0.0)]
    up, dn = side(-1), side(1)
    leaf = poly(L(f, up + dn[::-1]))
    d = np.hypot(XN - sx, YN - sy)
    n = noise(cv.rng, 9, 3)
    film = stops(d, [(0.0, '#fbffc8'), (0.10, '#dcff7a'), (0.24, '#92e63c'), (0.42, '#3cb03a'), (0.70, '#127a3c')]) * (0.90 + 0.20 * n[..., None])
    cv.glow(leaf, '#58e048', 0.030, 0.45)
    cv.over(np.clip(film, 0, 1).astype(np.float32), leaf * 0.95)
    # --- light and shade in the fields between the spars
    for g in (-1, 1):
        for i, (u, w) in enumerate(zip(ut, wt)):
            a, b = f(u - 0.150, 0.0), f(u, g * w)
            m = blur(TB([a, b], [0.050, 0.030]), 0.018)
            cv.mul(shift(m, 0.022, 0.030) * leaf, 0.34)
            cv.add('#f0ffb0', shift(m, -0.018, -0.020) * leaf * 0.20)
    vein = Z()
    for g in (-1, 1):
        for i, (u, w) in enumerate(zip(ut, wt)):
            a, b = f(u - 0.150, 0.0), f(u, g * w)
            vein = np.maximum(vein, TB([a, f(u - 0.060, g * w * 0.56), b], [0.019, 0.014, 0.010]))
            for q in (0.40, 0.70):                                            # small veins
                p = lerp(a, b, q)
                vein = np.maximum(vein, line([p, (p[0] + 0.060 * math.cos(math.radians(A_ - g * 8)), p[1] - 0.060 * math.sin(math.radians(A_ - g * 8)))], 0.0060) * 0.55 * leaf)
    cv.mul(blur(shift(vein, 0.006, 0.009), 0.004) * leaf, 0.35)
    cv.over('#f2ffd0', vein)
    cv.over('#0c5a2c', outline_of(leaf, 0.0035) * 0.75)
    cv.add('#ffffff', blur(ell(sx, sy, 0.070), 0.012) * leaf * 0.95)          # the sun stands behind it
    cv.add('#fff8b0', blur(ell(sx, sy, 0.13), 0.030) * leaf * 0.45)
    S(cv, TB([(0.120, 0.905), f(0.0, 0.0), f(0.45, 0.004), f(1.0, 0.0)], [0.036, 0.032, 0.021, 0.008]), '#e4f6c0', 0.011, 0.7, 0.35, 0.6, ow=0.008)
    for g in (-1, 1):
        for u, w in zip(ut, wt):
            S(cv, ell(*f(u, g * w), 0.0155), '#ffd24a', 0.006, 0.9, 0.2, 0.6, ow=0.006)
    # --- stem: the press and its drops
    S(cv, rot(rrect(0.085, 0.795, 0.215, 0.925, 0.035), A_ - 45, 0.15, 0.86), lit(0.15, 0.86, 0.08, '#ffffff', '#7f93a8'), 0.026, 0.8, 0.4, 0.65)
    cv.over('#e88a2a', rect(0.085, 0.872, 0.215, 0.892))
    S(cv, ell(0.150, 0.838, 0.026), '#ffe08a', 0.010, 0.9, 0.0, 0.6, ow=0.007)
    drop_of(cv, 0.330, 0.862, 0.058)
    drop_of(cv, 0.440, 0.795, 0.036)
    drop_of(cv, 0.452, 0.900, 0.024)
    # --- somebody waits with a jar

    def hold(i, p):
        if i == 0:
            m = rrect(p[0] - 0.060, p[1] - 0.045, p[0] + 0.012, p[1] + 0.050, 0.014)
            S(cv, m, '#bfe4f4', 0.012, 0.9, 0.3, 0.65, ow=0.007)
            cv.over('#ffb52e', rrect(p[0] - 0.050, p[1] - 0.004, p[0] + 0.002, p[1] + 0.040, 0.010))
    suitman(cv, 0.735, 0.930, 0.315, '#f4f2ea', '#f0812a', '#a86a44', '#1c1410', arms=[((-0.29, 0.62), (-0.44, 0.66)), ((0.29, 0.56), (0.34, 0.40))], hold=hold, d=-1)
    return fin(cv, 'violet')


def gold_mirror(cv, x, y, r, ang):
    """a round golden mirror on a free flyer, looking along ang"""
    f = XY(x, y, ang, r)
    for g in (-1, 1):
        q = L(f, [(-0.72, g * 0.22), (-0.46, g * 0.22), (-0.56, g * 1.12), (-0.86, g * 1.06)])
        S(cv, poly(q), '#3a56c0', 0.05 * r, 0.6, 0.3, 0.6, ow=0.007)
        for t in (0.35, 0.68):
            cv.over('#a8c4ff', seg(quadpt(q, 0, t), quadpt(q, 1, t), 0.055 * r) * 0.8)
    S(cv, KP.robe_m(L(f, [(-0.98, -0.30), (-0.30, -0.36), (-0.30, 0.36), (-0.98, 0.30)])), lit(x, y, r, '#dfe4f0', '#5a6484'), 0.12 * r, 0.7, 0.4, 0.65, ow=0.008)
    e = lambda a, b, o=0.0: CM(L(f, [(o + a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]]))
    S(cv, e(0.44, 1.02, -0.10), '#6a3a10', 0.08 * r, 0.5, 0.4, 0.65, ow=0.008)
    S(cv, e(0.42, 0.98), lit(x, y, r, '#fff6c0', '#c46a10'), 0.06 * r, 0.9, 0.0, 0.55, ow=0.007)
    m = e(0.34, 0.84)
    cv.over(stops((YN - y) / r * 0.8 + (XN - x) / r * 0.6, [(-1.0, '#ffe28a'), (-0.35, '#fffbe6'), (0.0, '#ffc23e'), (0.25, '#a84a0c'), (0.8, '#ffb640')]), m)
    return f(0.12, 0.0)


@reg
def fb9_long_baseline_array():
    """four golden mirrors on free flyers send their beams into one small hut; under it lies a striped picture of light"""
    cv = Canvas(7275)
    K.space(cv, '#0c0610', neb='#3a1018', nstars=80)
    hx, hy = 0.500, 0.345
    M = [(0.185, 0.175), (0.815, 0.175), (0.165, 0.500), (0.835, 0.500)]
    # --- the picture: stripes on a wide table that lies before us
    T = [(0.215, 0.640), (0.785, 0.640), (0.985, 0.935), (0.015, 0.935)]
    fan = poly([(hx - 0.030, hy + 0.09), (hx + 0.030, hy + 0.09), T[1], T[0]])
    cv.add('#ff7a28', blur(fan, 0.012) * np.clip(0.35 + 1.0 * (YN - hy - 0.08) / 0.25, 0, 1) * 0.42)
    S(cv, poly([(T[0][0] - 0.03, T[0][1] - 0.020), (T[1][0] + 0.03, T[1][1] - 0.020), (T[2][0] + 0.04, T[2][1] + 0.02), (T[3][0] - 0.04, T[3][1] + 0.02)]), '#5a5470', 0.012, 0.5, 0.4, 0.6)
    tb = poly(T)
    k = 0.485 * (0.60 + 0.90 * (YN - 0.64) / 0.295)                           # half width of the table at this height
    p = (XN - 0.5) / (k * 0.585)
    I = np.cos(math.pi * p * 4.6) ** 2 * np.exp(-(p / 0.62) ** 2) + 0.10 * np.exp(-(p / 0.8) ** 2)
    cv.over(stops(I, [(0.0, '#160408'), (0.22, '#7a1410'), (0.55, '#f0501a'), (0.80, '#ffb648'), (1.05, '#fffbe0')]), tb)
    cv.glow(tb * np.clip(I * 1.3 - 0.35, 0, 1).astype(np.float32), '#ff6a20', 0.016, 0.85)
    # --- beams
    for i, (x, y) in enumerate(M):
        ray(cv, [(x, y), (hx, hy + 0.02)], '#ff4a18', 0.020, '#ffe8a8', 1.0, 0.020)
    for i, (x, y) in enumerate(M):
        gold_mirror(cv, x, y, 0.118, math.degrees(math.atan2(-(hy + 0.02 - y), hx - x)))
    # --- the hut
    cv.glow(ell(hx, hy + 0.01, 0.09), '#ffb040', 0.050, 0.9)
    S(cv, seg((hx, hy - 0.10), (hx, hy - 0.185), 0.012), '#c8cede', 0.004, 0.6, 0.0, 0.5, ow=0.006)
    cv.over('#ff5a3a', ell(hx, hy - 0.190, 0.014))
    S(cv, rrect(hx - 0.088, hy - 0.045, hx + 0.088, hy + 0.092, 0.012), lit(hx, hy, 0.10, '#ffffff', '#a8a4c0'), 0.018, 0.5, 0.45, 0.65)
    S(cv, poly([(hx - 0.115, hy - 0.032), (hx, hy - 0.122), (hx + 0.115, hy - 0.032), (hx + 0.092, hy - 0.012), (hx, hy - 0.082), (hx - 0.092, hy - 0.012)]), '#d8402c', 0.012, 0.5, 0.35, 0.65)
    S(cv, poly([(hx - 0.092, hy - 0.016), (hx, hy - 0.086), (hx + 0.092, hy - 0.016)]), '#e8e4f4', 0.006, 0.4, 0.0, 0.0)
    cv.glow(ell(hx, hy + 0.026, 0.040), '#ffb030', 0.024, 1.0)
    S(cv, ell(hx, hy + 0.026, 0.050), '#6a5a78', 0.010, 0.7, 0.0, 0.6, ow=0.006)
    cv.over(rgrad(hx, hy + 0.026, 0.045, '#ffffff', '#ffb02e'), ell(hx, hy + 0.026, 0.037))
    return fin(cv, 'violet')


def cow(cv, x, y, s, d=1, look=True):
    """a brown and white cow; (x, y) = between its feet, s = length of the body"""
    P = lambda u, v: (x + d * u * s, y - v * s)
    ow = max(0.005, 0.02 * s)
    br, wh = '#b0683a', '#fff8ec'
    for u in (-0.34, 0.26):
        S(cv, TB([P(u + 0.06, 0.42), P(u + 0.06, 0.02)], [0.12 * s, 0.08 * s]), darken(br, 0.35), 0.03 * s, 0.1, 0.0, 0.5, ow=ow)
    bod = CM(L(P, [(-0.50, 0.70), (-0.30, 0.79), (0.10, 0.76), (0.36, 0.80), (0.46, 0.62), (0.40, 0.40), (0.05, 0.31), (-0.30, 0.34), (-0.50, 0.48)]))
    S(cv, bod, br, 0.12 * s, 0.15, 0.3, 0.6, ow=ow)
    cv.over(wh, (CM(L(P, [(-0.22, 0.82), (0.08, 0.80), (0.12, 0.55), (-0.06, 0.46), (-0.24, 0.60)])) + CM(L(P, [(0.24, 0.48), (0.44, 0.52), (0.42, 0.34), (0.18, 0.30)]))).clip(0, 1) * bod)
    for u in (-0.42, 0.34):
        S(cv, TB([P(u, 0.44), P(u, 0.02)], [0.14 * s, 0.09 * s]), br, 0.03 * s, 0.1, 0.1, 0.5, ow=ow)
        cv.over('#3a2a20', rect(min(P(u - 0.055, 0)[0], P(u + 0.055, 0)[0]), P(0, 0.07)[1], max(P(u - 0.055, 0)[0], P(u + 0.055, 0)[0]), P(0, 0.0)[1]))
    S(cv, TB([P(-0.50, 0.68), P(-0.60, 0.50), P(-0.57, 0.26)], [0.045 * s, 0.035 * s, 0.07 * s]), darken(br, 0.2), 0.01 * s, 0.1, 0.0, 0.5, ow=ow)
    S(cv, TB([P(0.36, 0.66), P(0.54, 0.86)], [0.34 * s, 0.24 * s]), br, 0.07 * s, 0.1, 0.1, 0.5, ow=ow)
    hx, hy = P(0.60, 0.98)                                                    # the head is turned to us
    for g in (-1, 1):
        S(cv, TB([(hx + g * 0.10 * s, hy - 0.12 * s), (hx + g * 0.20 * s, hy - 0.20 * s), (hx + g * 0.19 * s, hy - 0.31 * s)], [0.06 * s, 0.05 * s, 0.015 * s]), '#f4ead0', 0.02 * s, 0.3, 0.0, 0.5, ow=ow)
        S(cv, rot(ell(hx + g * 0.23 * s, hy - 0.03 * s, 0.12 * s, 0.055 * s), -g * 18, hx + g * 0.23 * s, hy - 0.03 * s), br, 0.03 * s, 0.1, 0.0, 0.5, ow=ow)
    S(cv, CM([(hx - 0.14 * s, hy - 0.14 * s), (hx + 0.14 * s, hy - 0.14 * s), (hx + 0.15 * s, hy + 0.04 * s), (hx + 0.12 * s, hy + 0.24 * s), (hx - 0.12 * s, hy + 0.24 * s), (hx - 0.15 * s, hy + 0.04 * s)]), wh, 0.05 * s, 0.1, 0.2, 0.6, ow=ow)
    cv.over(br, CM([(hx - 0.15 * s, hy - 0.15 * s), (hx - 0.03 * s, hy - 0.15 * s), (hx - 0.05 * s, hy + 0.05 * s), (hx - 0.15 * s, hy + 0.05 * s)]))
    S(cv, ell(hx, hy + 0.19 * s, 0.135 * s, 0.085 * s), '#f0a89a', 0.03 * s, 0.2, 0.0, 0.5, ow=ow)
    for g in (-1, 1):
        cv.over('#20140e', ell(hx + g * 0.075 * s, hy + 0.0 * s, 0.032 * s))
        cv.over('#6a2a24', ell(hx + g * 0.055 * s, hy + 0.19 * s, 0.022 * s))


@reg
def fb9_crew_simulation_decks():
    """a bare grid room turns into an alpine meadow; one of the crew steps across the line, a cow looks on"""
    cv = Canvas(7276)
    vx, vy = 0.500, 0.430

    def room():
        cv.fill(vgrad('#4a505c', '#2a2e38'))
        cv.over('#3a404c', poly([(vx, vy), (-0.4, -0.35), (-0.4, 1.25)]))
        cv.over('#59606e', poly([(vx, vy), (-0.4, 1.25), (1.4, 1.25)]))
        ln = Z()
        for k in range(-9, 10):
            ln = np.maximum(ln, line([(vx, vy), (vx + k * 0.22, 1.25)], 0.009))
            ln = np.maximum(ln, line([(vx, vy), (vx + k * 0.22, -0.39)], 0.009))
            ln = np.maximum(ln, line([(vx, vy), (-0.40, vy + k * 0.165)], 0.009))
        for q in (0.16, 0.24, 0.36, 0.54, 0.80):
            ln = np.maximum(ln, line([(vx - q * 1.1, vy - q), (vx - q * 1.1, vy + q), (vx + q * 1.1, vy + q)], 0.011))
            ln = np.maximum(ln, line([(vx - q * 1.1, vy - q), (vx + q * 1.1, vy - q)], 0.011))
        cv.over('#b8d4e4', ln * 0.80)

    def meadow():
        cv.fill(vgrad('#2f8ff0', '#c8ecff', 0.0, 0.50))
        for x, y, s in ((0.56, 0.17, 0.050), (0.62, 0.150, 0.062), (0.69, 0.175, 0.048)):
            cv.over('#ffffff', ell(x, y, s * 1.3, s * 0.72, 2.0) * 0.95)
        S(cv, poly([(0.28, 0.56), (0.44, 0.33), (0.52, 0.40), (0.67, 0.185), (0.79, 0.345), (0.86, 0.285), (1.05, 0.50), (1.05, 0.62), (0.28, 0.62)]), hgrad('#8fa6c8', '#5a74a4', 0.40, 0.95), 0.012, 0.1, 0.0, 0.5)
        cv.over('#ffffff', poly([(0.67, 0.185), (0.735, 0.272), (0.705, 0.300), (0.690, 0.275), (0.665, 0.310), (0.645, 0.278), (0.620, 0.300), (0.605, 0.275)]))
        cv.over('#ffffff', poly([(0.86, 0.285), (0.920, 0.350), (0.880, 0.362), (0.858, 0.345), (0.835, 0.350), (0.815, 0.325)]))
        cv.over('#dce8f8', poly([(0.44, 0.33), (0.475, 0.363), (0.440, 0.385), (0.415, 0.367)]))
        n = noise(cv.rng, 13, 3)
        g1 = np.clip((YN - 0.495 + 0.030 * np.sin(XN * 9)) / 0.005 + 0.5, 0, 1).astype(np.float32)
        cv.over(vgrad('#3f9a4a', '#5fb84a', 0.48, 0.62), g1)
        for x, s in ((0.60, 0.090), (0.645, 0.110), (0.93, 0.120), (0.885, 0.095)):
            K.tree(cv, x, 0.545, s, 'pine', leaf='#2a7a42')
        g2 = np.clip((YN - 0.575 - 0.020 * np.sin(XN * 7 + 1)) / 0.005 + 0.5, 0, 1).astype(np.float32)
        cv.over(np.clip(vgrad('#a4e04a', '#3c9a2e', 0.57, 1.0) * (0.86 + 0.28 * n[..., None]), 0, 1).astype(np.float32), g2)
        r = np.random.default_rng(5)
        for i in range(70):
            y = 0.62 + 0.33 * r.random() ** 0.8
            s = 0.006 + 0.016 * (y - 0.58)
            cv.over(('#ffffff', '#ffd82e', '#ff5a8a', '#ffffff', '#a86af0')[int(r.integers(0, 5))], ell(0.30 + 0.68 * r.random(), y, s * 1.25, s))
    room()
    A = cv.img.copy()
    meadow()
    B = cv.img.copy()
    r = np.random.default_rng(12)                                             # the line between them falls into small squares
    q = 0.047
    w = np.clip((XN - 0.445) / 0.004 + 0.5, 0, 1)
    m = w.copy()
    for j in range(23):
        for i in range(23):
            x, y = i * q, j * q
            p = (x + q / 2 - 0.445) / 0.24
            if -0.5 < p < 0.42 and r.random() < 0.5 + 0.9 * p - 0.10:
                m = np.maximum(m, rect(x, y, x + q, y + q))
            elif -0.42 < p < 0.5 and r.random() > 0.5 + 1.4 * p + 0.22:
                m = m * (1 - rect(x, y, x + q, y + q))
    cv.img = (A * (1 - m[..., None]) + B * m[..., None]).astype(np.float32)
    edge = outline_of(m.astype(np.float32), 0.0035)
    cv.over('#eafcff', edge * 0.75)
    cow(cv, 0.800, 0.735, 0.225, d=-1)
    # --- the one who steps across
    cv.mul(blur(ell(0.480, 0.918, 0.200, 0.022), 0.012), 0.5)
    s = 0.70
    P = dict(h=(0.480, 0.225), n=(0.462, 0.345), p=(0.448, 0.580), dir=1, a1=[(0.372, 0.480), (0.330, 0.600)], a2=[(0.565, 0.440), (0.665, 0.375)], l1=[(0.545, 0.700), (0.600, 0.885)], l2=[(0.405, 0.735), (0.290, 0.870)])
    KP.fig(cv, P, s, '#f0602a', '#e0521e', None, '#c88a60', '#3a3040', tw=0.255, aw=0.098, lw=0.135, head=False)
    cv.over('#ffffff', TB([(0.500, 0.390), (0.512, 0.480), (0.500, 0.570)], [0.012, 0.014, 0.012]) * 0.85)
    KP.head(cv, 0.492, 0.235, 1.18, 1, '#c88a60')
    KP.hair(cv, 0.492, 0.235, 1.18, 1, '#3a2014')
    bx, by = 0.728, 0.318                                                     # a butterfly before the hand
    for g in (-1, 1):
        S(cv, CM([(bx + g * u, by + v) for u, v in ((0.003, 0.004), (0.014, -0.034), (0.040, -0.050), (0.056, -0.030), (0.046, 0.000), (0.020, 0.010))]), '#ffe22e', 0.008, 0.3, 0.2, 0.65, ow=0.007)
        S(cv, CM([(bx + g * u, by + v) for u, v in ((0.003, 0.006), (0.024, 0.008), (0.040, 0.024), (0.034, 0.044), (0.014, 0.038))]), '#ff9a1e', 0.007, 0.3, 0.1, 0.65, ow=0.007)
    cv.over('#3a2416', TB([(bx, by - 0.024), (bx, by + 0.034)], [0.010, 0.007]))
    return fin(cv, 'violet')


def welder(cv, x, y, s, tip, col='#ff8a2a'):
    """a small free-flying welder: round body, dark visor towards its work, one arm with the arc at tip, one hand"""
    a = math.atan2(tip[1] - y, tip[0] - x)
    ux, uy = math.cos(a), math.sin(a)
    for g in (-0.36, 0.36):                                                   # jets behind it
        p, q = (x - ux * 0.42 * s - uy * g * s, y - uy * 0.42 * s + ux * g * s), (x - ux * 0.95 * s - uy * g * 1.3 * s, y - uy * 0.95 * s + ux * g * 1.3 * s)
        cv.add('#6ab0ff', blur(TB([p, q], [0.16 * s, 0.05 * s]), 0.05 * s) * 0.9)
        S(cv, TB([(x - ux * 0.20 * s - uy * g * s, y - uy * 0.20 * s + ux * g * s), p], [0.20 * s, 0.24 * s]), '#5a6680', 0.05 * s, 0.6, 0.2, 0.6, ow=0.006)
    e = (0.5 * (x + tip[0]) - uy * 0.18 * s, 0.5 * (y + tip[1]) + ux * 0.18 * s)
    S(cv, TB([(x, y), e, (tip[0] - ux * 0.05, tip[1] - uy * 0.05)], [0.18 * s, 0.17 * s, 0.11 * s]), '#c4cede', 0.05 * s, 0.7, 0.3, 0.6, ow=0.007)
    S(cv, ell(x, y, 0.46 * s), lit(x, y, 0.46 * s, '#ffffff', '#8a96b0'), 0.18 * s, 0.8, 0.4, 0.65, ow=0.008)
    cap = ell(x, y, 0.46 * s) * np.clip((-(XN - x) * ux - (YN - y) * uy - 0.16 * s) / 0.004 + 0.5, 0, 1)
    cv.over(col, cap.astype(np.float32) * 0.95)
    vx, vy = x + ux * 0.17 * s, y + uy * 0.17 * s
    S(cv, rot(ell(vx, vy, 0.165 * s, 0.28 * s), -math.degrees(a), vx, vy), '#101a34', 0.05 * s, 0.9, 0.0, 0.55, ow=0.006)
    cv.over('#8ad4ff', rot(ell(vx - 0.03 * s, vy - 0.08 * s, 0.055 * s, 0.10 * s), -math.degrees(a), vx - 0.03 * s, vy - 0.08 * s))


def arc_light(cv, x, y, r, seed):
    """the blue-white star of a welding arc, with sparks that fly off"""
    cv.glow(ell(x, y, 0.35 * r), '#2a80ff', 0.75 * r, 1.4)
    rg = np.random.default_rng(seed)
    pts, dots_ = [], []
    for i in range(12):
        a, q = rg.random() * 6.283, r * (0.75 + 0.9 * rg.random())
        pts.append(seg((x + 0.45 * q * math.cos(a), y + 0.45 * q * math.sin(a)), (x + q * math.cos(a), y + q * math.sin(a)), 0.0085))
    m = many(pts)
    cv.glow(m, '#3a90ff', 0.008, 0.9)
    cv.over('#d8efff', m)
    spark(cv, x, y, r * 1.15, '#ffffff', 1.0, ang=20, halo='#6ab8ff')
    cv.over('#ffffff', ell(x, y, 0.27 * r))


@reg
def fb9_truss_spar_swarm():
    """a long three-sided truss grows into space; three small welders work at its open end"""
    cv = Canvas(7277)
    K.space(cv, '#060818', neb='#1e2a6a', nstars=110)
    V = (0.055, 0.075)
    F = [(0.605, 0.330), (0.850, 0.735), (0.375, 0.780)]                      # the open end: top, right, left
    sc = lambda i: 1.0 / (1 + 0.40 * i)
    P = lambda i, k: (V[0] + (F[k][0] - V[0]) * sc(i), V[1] + (F[k][1] - V[1]) * sc(i))
    N = 11

    def bar(p, q, w0, w1, t, hi='#ffd23a', d=0):
        """a tapering round bar; t = nearness 0..1"""
        col = np.clip(C(hi) * (0.30 + 0.72 * t) + C('#1a1c50') * (1 - t) * 0.30, 0, 1)
        S(cv, TB([p, q], [w0, w1]), np.clip(col * (1 - d), 0, 1), 0.38 * min(w0, w1), 0.7, 0.30 * t, 0.62, ow=0.004 + 0.004 * t)
    for i in range(N - 1, -1, -1):
        a, b = sc(i + 1), sc(i)
        t = b ** 0.75
        for k, j in ((1, 2), (2, 0), (0, 1)):                                 # cross bars of the farther frame, then the diagonals
            bar(P(i + 1, k), P(i + 1, j), 0.034 * a, 0.034 * a, t * 0.92, d=0.10)
        for k, j in ((1, 2), (2, 0), (0, 1)):
            bar(P(i + 1, k), P(i, j), 0.026 * a, 0.026 * b, t * 0.95, '#f0a428', 0.08)
        for k in (1, 2, 0):
            bar(P(i + 1, k), P(i, k), 0.050 * a, 0.050 * b, t)
    for k, j in ((1, 2), (2, 0)):
        bar(P(0, k), P(0, j), 0.036, 0.036, 1.0)
    for k in range(3):                                                        # knots
        for i in range(5, -1, -1):
            x, y = P(i, k)
            S(cv, ell(x, y, 0.040 * sc(i)), '#ffe48a', 0.014 * sc(i), 0.8, 0.2 * sc(i), 0.6, ow=0.006)
    # --- the last bar of the frame is being brought
    a, b = P(0, 0), P(0, 1)
    q0, q1 = lerp(a, b, 0.05), lerp(a, b, 0.98)
    off = (0.070, -0.045)
    bar((q0[0] + 0.010, q0[1] - 0.005), (q1[0] + off[0], q1[1] + off[1]), 0.036, 0.036, 1.0, '#fff0a0')
    tips = [(P(0, 0)[0] + 0.012, P(0, 0)[1] - 0.012), (P(0, 1)[0] + 0.005, P(0, 1)[1] + 0.010), (P(0, 2)[0] - 0.005, P(0, 2)[1] + 0.012)]
    W = [(0.735, 0.180), (0.700, 0.880), (0.205, 0.850)]
    for (x, y), tp, c, sd in zip(W, tips, ('#ff7a2a', '#38b8e8', '#e8483a'), (1, 2, 3)):
        welder(cv, x, y, 0.165, tp, c)
    for tp, sd in zip(tips, (1, 2, 3)):
        arc_light(cv, tp[0], tp[1], 0.082, sd)
    return fin(cv, 'violet')


@reg
def fb9_vat_protein_ranch():
    """a marbled steak grows in a round glass tank under a ranch gate with a steer's skull"""
    cv = Canvas(7278)
    hz = 0.735
    cv.fill(stops(YN, [(0.0, '#10060e'), (0.35, '#3a1018'), (0.60, '#8a2a1c'), (hz, '#e07a34')]))
    K.stars(cv, 90, region=lambda x, y: y < 0.45)
    n = noise(cv.rng, 12, 3)
    S(cv, CM([(-0.1, hz + 0.03), (0.02, hz - 0.075), (0.10, hz - 0.080), (0.13, hz - 0.030), (0.30, hz - 0.012), (0.70, hz - 0.010), (0.84, hz - 0.045), (0.86, hz - 0.105), (0.97, hz - 0.110), (1.1, hz + 0.02), (0.5, hz + 0.06)]), '#6a2418', 0.008, 0.1, 0.0, 0.3)
    cv.over(np.clip(vgrad('#a85a30', '#4a2414', hz, 1.0) * (0.80 + 0.40 * n[..., None]), 0, 1).astype(np.float32), band(hz, 1.2))
    wood = lambda x, y, r: lit(x, y, r, '#c88a50', '#5a3018')
    for y in (0.665, 0.760):                                                  # fence
        for x0, x1 in ((-0.1, 0.20), (0.80, 1.1)):
            S(cv, seg((x0, y), (x1, y + 0.004), 0.034), '#9a6236', 0.010, 0.2, 0.3, 0.6, ow=0.007)
    for x in (0.045, 0.955):
        S(cv, rrect(x - 0.026, 0.610, x + 0.026, 0.850, 0.010), '#a86c3c', 0.012, 0.2, 0.3, 0.6, ow=0.007)
    # --- the gate
    for x in (0.150, 0.850):
        S(cv, rrect(x - 0.043, 0.150, x + 0.043, 0.905, 0.014), hgrad('#d89a5c', '#6a3a1c', x - 0.043, x + 0.043), 0.020, 0.2, 0.45, 0.65)
        for k, q in enumerate((0.30, 0.46, 0.62, 0.78)):
            cv.over('#5a3018', TB([(x - 0.018 + 0.012 * (k % 2), q), (x - 0.012 + 0.012 * (k % 2), q + 0.10)], [0.005, 0.008]) * 0.7)
    S(cv, TB([(0.055, 0.205), (0.50, 0.185), (0.945, 0.205)], [0.080, 0.086, 0.080]), vgrad('#e0a468', '#6a3a1c', 0.145, 0.245), 0.026, 0.2, 0.5, 0.65)
    for x0, x1, y in ((0.12, 0.24, 0.190), (0.27, 0.36, 0.215), (0.66, 0.78, 0.185), (0.70, 0.86, 0.218)):
        cv.over('#6a3a1c', seg((x0, y), (x1, y - 0.003), 0.008) * 0.65)
    # --- the tank
    tx, ty, R = 0.500, 0.655, 0.262
    for g in (-1, 1):                                                         # feeding hoses to the posts
        S(cv, TB([(tx + g * 0.215, ty - 0.110), (tx + g * 0.300, ty - 0.165), (tx + g * 0.350, ty - 0.075)], [0.030, 0.028, 0.028]), ('#e83a3a', '#e8c8a0')[g > 0], 0.011, 0.6, 0.35, 0.6, ow=0.007)
    cv.mul(blur(ell(tx + 0.02, 0.925, 0.28, 0.030), 0.014), 0.55)
    cv.glow(ell(tx, ty, R), '#ff4a30', 0.055, 0.85)
    S(cv, poly([(tx - 0.170, 0.940), (tx - 0.120, 0.850), (tx + 0.120, 0.850), (tx + 0.170, 0.940)]), hgrad('#ffd87a', '#8a5a1c', tx - 0.16, tx + 0.16), 0.016, 0.8, 0.4, 0.65)
    d = np.hypot(XN - tx, YN - ty) / R
    cv.over(stops(d, [(0.0, '#ffe6d2'), (0.50, '#ffc0a4'), (0.82, '#ee7a5e'), (1.0, '#a83024')]), ell(tx, ty, R))
    ca, sa = math.cos(math.radians(-24)), math.sin(math.radians(-24))
    f = lambda u, v: (tx + 0.004 + u * ca - v * sa, ty + 0.004 + u * sa + v * ca)
    out = [(-0.206, -0.040), (-0.190, -0.112), (-0.115, -0.142), (-0.020, -0.140), (0.075, -0.148), (0.160, -0.138), (0.200, -0.085), (0.190, -0.015), (0.140, 0.030), (0.095, 0.075), (0.050, 0.140), (-0.030, 0.165), (-0.115, 0.140), (-0.175, 0.075), (-0.204, 0.015)]
    st = CM(L(f, out))
    cv.mul(blur(shift(st, 0.014, 0.022), 0.012), 0.40)
    S(cv, shift(st, 0.004, 0.016), '#c8906a', 0.010, 0.2, 0.0, 0.6, ow=0.008)
    S(cv, st, lit(tx, ty, 0.20, '#fffaf0', '#f4d4b4'), 0.020, 0.4, 0.0, 0.65, ow=0.008)
    nz = noise(cv.rng, 16, 3)
    red = np.clip(lit(tx, ty, 0.20, '#f8505a', '#a01224') * (0.88 + 0.26 * nz[..., None]), 0, 1).astype(np.float32)
    lobes = (CM(L(f, [(-0.176, -0.040), (-0.160, -0.092), (-0.100, -0.112), (-0.030, -0.092), (-0.018, 0.000), (-0.006, 0.070), (0.028, 0.112), (-0.028, 0.136), (-0.100, 0.114), (-0.150, 0.060), (-0.174, 0.010)])),
             CM(L(f, [(0.034, -0.092), (0.092, -0.114), (0.148, -0.108), (0.172, -0.070), (0.160, -0.026), (0.112, 0.008), (0.066, 0.060), (0.036, 0.046), (0.028, -0.020)])))
    for m in lobes:
        S(cv, m, red, 0.012, 0.4, 0.0, 0.5, ow=0.006)
    meat = union(*lobes)
    fat = []
    for p in ([(-0.150, -0.050), (-0.110, -0.040), (-0.085, -0.066)], [(-0.110, -0.040), (-0.092, 0.000), (-0.120, 0.030)], [(-0.062, -0.070), (-0.050, -0.030)], [(-0.140, 0.040), (-0.105, 0.060), (-0.085, 0.092)], [(-0.105, 0.060), (-0.066, 0.040), (-0.046, 0.060)],
              [(-0.060, 0.010), (-0.044, 0.000)], [(-0.050, 0.096), (-0.020, 0.106)], [(0.070, -0.080), (0.096, -0.060), (0.130, -0.076)], [(0.096, -0.060), (0.086, -0.020), (0.062, 0.000)], [(0.120, -0.040), (0.140, -0.050)]):
        fat.append(TB(L(f, p), [0.006, 0.0125, 0.006] if len(p) == 3 else [0.011, 0.006]))
    cv.over('#ffe9de', many(fat) * meat)
    S(cv, union(TB(L(f, [(-0.108, -0.132), (0.002, -0.122), (0.112, -0.134)]), [0.030, 0.040, 0.030]), TB(L(f, [(0.004, -0.122), (0.008, -0.030), (0.040, 0.076)]), [0.040, 0.030, 0.015])), lit(tx, ty - 0.08, 0.14, '#ffffff', '#e4cfa4'), 0.012, 0.4, 0.15, 0.65, ow=0.008)
    r = np.random.default_rng(4)
    for i in range(16):                                                       # bubbles
        a, q, s = r.random() * 6.283, R * (0.70 + 0.22 * r.random()), 0.007 + 0.009 * r.random()
        cv.over('#ffe0d4', ring(tx + q * math.cos(a), ty + q * math.sin(a), s, s, 0.005) * 0.9)
    S(cv, ring(tx, ty, R, R, 0.018), '#ffd8c8', 0.007, 0.9, 0.0, 0.6, ow=0.007)
    cv.add('#ffffff', TB([(tx - 0.215, ty + 0.055), (tx - 0.215, ty - 0.070), (tx - 0.120, ty - 0.195)], [0.008, 0.036, 0.008]) * 0.75)
    cv.add('#ffffff', TB([(tx + 0.150, ty + 0.170), (tx + 0.205, ty + 0.100)], [0.018, 0.008]) * 0.55)
    # --- the skull on the beam
    sx, sy, s = 0.500, 0.195, 0.262
    q = lambda u, v: (sx + u * s, sy + v * s)
    for g in (-1, 1):
        S(cv, TB(L(q, [(g * 0.18, -0.16), (g * 0.58, -0.20), (g * 0.90, -0.30), (g * 1.02, -0.56)]), [0.20 * s, 0.18 * s, 0.125 * s, 0.025 * s]), lit(sx + g * 0.6 * s, sy - 0.25 * s, 0.5 * s, '#fff2d0', '#8a6a48'), 0.06 * s, 0.4, 0.45, 0.65)
    S(cv, CM(L(q, [(0, -0.32), (0.20, -0.29), (0.31, -0.12), (0.29, 0.06), (0.19, 0.22), (0.155, 0.48), (0.17, 0.62), (0.08, 0.70), (0, 0.68), (-0.08, 0.70), (-0.17, 0.62), (-0.155, 0.48), (-0.19, 0.22), (-0.29, 0.06), (-0.31, -0.12), (-0.20, -0.29)])),
      lit(sx, sy + 0.1 * s, 0.4 * s, '#ffffff', '#d0bc98'), 0.10 * s, 0.2, 0.45, 0.65)
    for g in (-1, 1):
        cv.over('#2a140e', rot(ell(*q(g * 0.175, 0.01), 0.075 * s, 0.105 * s), g * 24, *q(g * 0.175, 0.01)))
        cv.over('#4a2a1c', TB(L(q, [(g * 0.055, 0.40), (g * 0.075, 0.56)]), [0.030 * s, 0.065 * s]))
    cv.over('#b89a72', TB(L(q, [(0, -0.22), (0.01, 0.0), (0, 0.26)]), [0.010 * s, 0.035 * s, 0.010 * s]) * 0.7)
    return fin(cv, 'violet')


@reg
def fb9_hull_ecology():
    """a torn hole in a hull, stars behind it; from the left a living blue-green growth closes over it"""
    cv = Canvas(7279)
    K.space(cv, '#05070f', neb='#24409a', nstars=150)
    cx, cy = 0.500, 0.500
    r = np.random.default_rng(23)
    for x, y, q in ((0.600, 0.470, 0.045), (0.665, 0.590, 0.030), (0.545, 0.610, 0.026)):
        spark(cv, x, y, q, '#ffffff', 1.0, halo='#9ac8ff')
    N = 26
    tha = np.linspace(0, 2 * math.pi, N, endpoint=False)
    Rh = 0.312 * (1 + np.where(np.arange(N) % 2 == 0, 0.13, -0.11) * (0.55 + r.random(N)) + 0.05 * np.sin(2 * tha + 0.6))
    ta, tr = np.append(tha, 2 * math.pi), np.append(Rh, Rh[0])
    edge = lambda a, k=1.0: (cx + k * 1.06 * float(np.interp(a % (2 * math.pi), ta, tr)) * math.cos(a), cy + k * float(np.interp(a % (2 * math.pi), ta, tr)) * math.sin(a))
    hole = poly([edge(a) for a in tha])
    # --- the wall is thick: where it is still bare its layers show
    dx, dy = -0.092, -0.066
    for t, c in ((1.0, '#1e2734'), (0.84, '#8a6428'), (0.76, '#f0c060'), (0.40, '#a8772c'), (0.32, '#4a586c'), (0.14, '#eef4fa')):
        cv.over(c, np.clip(hole - shift(hole, dx * t, dy * t), 0, 1))
    n = noise(cv.rng, 11, 4)
    wall = np.clip(1 - hole, 0, 1)
    S(cv, wall, np.clip(agrad('#dfe8f2', '#5c6a80', 50) * (0.88 + 0.22 * n[..., None]), 0, 1).astype(np.float32), 0.014, 0.6, 0.0, 0.65, ow=0.009)
    for x in (0.215, 0.800):                                                  # plates and rivets
        cv.mul(rect(x - 0.005, -0.1, x + 0.005, 1.1) * wall, 0.55)
        cv.add('#ffffff', rect(x + 0.005, -0.1, x + 0.011, 1.1) * wall * 0.30)
    for y in (0.165, 0.850):
        cv.mul(rect(-0.1, y - 0.005, 1.1, y + 0.005) * wall, 0.55)
        cv.add('#ffffff', rect(-0.1, y + 0.005, 1.1, y + 0.011) * wall * 0.30)
    for x in (0.120, 0.310, 0.500, 0.690, 0.885):
        for y in (0.112, 0.895):
            S(cv, ell(x, y, 0.0165), '#eef2f8', 0.007, 0.8, 0.25, 0.6, ow=0.006)
    for y in (0.265, 0.500, 0.735):
        for x in (0.112, 0.893):
            S(cv, ell(x, y, 0.0165), '#eef2f8', 0.007, 0.8, 0.25, 0.6, ow=0.006)
    # --- the growth: a mat on the steel, a skin over the gap, arms that reach for the bare side
    G = lambda u: math.radians(72 + 246 * u)                                  # the part of the rim it holds: from below over the left side to the top
    mat = many([ell(*edge(G(u), 1.03 + 0.15 * r.random()), 0.030 + 0.028 * r.random()) for u in np.linspace(0, 1, 34)])
    S(cv, mat, np.clip(lit(0.40, 0.48, 0.40, '#1fb8a8', '#0a6a78') * (0.80 + 0.40 * n[..., None]), 0, 1).astype(np.float32), 0.018, 0.4, 0.45, 0.6)
    ox, oy = 0.630, 0.520
    front = [(ox + q * math.cos(a), oy + 1.12 * q * math.sin(a)) for a, q in ((a, 0.175 * (1 + 0.16 * math.sin(4 * a + 0.8) + 0.08 * math.sin(9 * a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False))]
    gap = CM(front)
    skin = np.clip(hole - gap - np.clip((XN - 0.700) / 0.02, 0, 1), 0, 1).astype(np.float32)
    tex = noise(cv.rng, 18, 3)
    cv.over(np.clip(rgrad(0.36, 0.42, 0.40, '#2ad8c0', '#0a5a70') * (0.80 + 0.40 * tex[..., None]), 0, 1).astype(np.float32), skin * 0.93)
    rim_ = outline_of(gap, 0.006) * hole * np.clip((0.725 - XN) / 0.03, 0, 1)
    cv.glow(rim_.astype(np.float32), '#5affe0', 0.016, 1.1)
    cv.over('#d8fff4', rim_.astype(np.float32) * 0.9)
    for k, u in enumerate(np.linspace(0.02, 0.98, 11)):                       # the arms, thick on the steel, thin at their ends
        a = G(u)
        p0 = edge(a, 1.16)
        e = front[int(round(((math.atan2(p0[1] - oy, p0[0] - ox) % (2 * math.pi)) / (2 * math.pi)) * 40)) % 40]
        w = math.atan2(oy - e[1], ox - e[0])
        q = 0.050 + 0.030 * r.random()
        p3 = (e[0] + q * math.cos(w + 0.6 * (1 if k % 2 else -1)), e[1] + q * math.sin(w + 0.6 * (1 if k % 2 else -1)))
        bend = 0.028 * (1 if k % 2 else -1)
        m1, m2 = lerp(p0, e, 0.40), lerp(p0, e, 0.78)
        nx, ny = -(e[1] - p0[1]), e[0] - p0[0]
        l_ = math.hypot(nx, ny) or 1
        pts = [p0, (m1[0] + nx / l_ * bend, m1[1] + ny / l_ * bend), (m2[0] - nx / l_ * bend * 0.6, m2[1] - ny / l_ * bend * 0.6), p3]
        c = ('#2ae0c4', '#2ac0e0', '#58e8a0')[k % 3]
        S(cv, TB(pts, [0.066, 0.050, 0.036, 0.018]), c, 0.018, 0.6, 0.45, 0.6, ow=0.007)
        for g in (-1, 1):                                                     # shoots with bright buds
            s0 = lerp(pts[1], pts[2], 0.25 + 0.5 * r.random())
            an = math.atan2(pts[2][1] - pts[1][1], pts[2][0] - pts[1][0]) + g * (0.75 + 0.35 * r.random())
            ln = 0.050 + 0.022 * r.random()
            s1 = (s0[0] + ln * math.cos(an), s0[1] + ln * math.sin(an))
            S(cv, TB([s0, s1], [0.026, 0.016]), c, 0.009, 0.6, 0.25, 0.55, ow=0.006)
            cv.glow(ell(s1[0], s1[1], 0.014), '#48ffe0', 0.012, 0.6)
            S(cv, ell(s1[0], s1[1], 0.0175), '#c8fff2', 0.008, 0.6, 0.0, 0.55, ow=0.005)
        cv.glow(ell(p3[0], p3[1], 0.018), '#48ffe0', 0.020, 1.0)
        S(cv, ell(p3[0], p3[1], 0.0225), '#f0fffa', 0.010, 0.6, 0.1, 0.55, ow=0.006)
    return fin(cv, 'violet')


def ingot(cv, x, y, w, col, h=None):
    """a cast bar, seen a little from above; (x, y) = middle of its lower edge"""
    h = h or 0.42 * w
    fr = [(x - 0.50 * w, y), (x + 0.50 * w, y), (x + 0.40 * w, y - h), (x - 0.40 * w, y - h)]
    tp = [(x - 0.40 * w, y - h), (x + 0.40 * w, y - h), (x + 0.36 * w, y - 1.42 * h), (x - 0.36 * w, y - 1.42 * h)]
    S(cv, poly(fr), lit(x, y - 0.5 * h, 0.5 * w, lighten(col, 0.10), darken(col, 0.45)), 0.10 * h, 0.8, 0.25, 0.6, ow=0.006)
    S(cv, poly(tp), lighten(col, 0.55), 0.05 * h, 0.8, 0.0, 0.5, ow=0.005)


@reg
def fb9_hull_reclamation_yard():
    """an old ship: its front still whole, behind the flat orange light only ribs; the metal lies sorted in bins"""
    cv = Canvas(7280)
    cv.fill(rgrad(0.53, 0.36, 0.72, '#6a3418', '#0c090e', 0.75))
    for x in (0.06, 0.30, 0.78, 1.00):                                        # the frame of the yard
        S(cv, seg((x, -0.05), (x, 0.74), 0.034), '#2c2028', 0.010, 0.3, 0.2, 0.45)
    for x0, x1 in ((0.06, 0.30), (0.78, 1.00)):
        for q in (0.0, 0.24, 0.48):
            S(cv, many([seg((x0, q), (x1, q + 0.24), 0.012), seg((x1, q), (x0, q + 0.24), 0.012)]), '#2c2028', 0.004, 0.3, 0.0, 0.4, ow=0.005)
    cv.over(vgrad('#3a2620', '#120c10', 0.70, 1.0), band(0.700, 1.2))
    ay = 0.355
    xs = [0.070, 0.100, 0.160, 0.240, 0.340, 0.500, 0.650, 0.780, 0.880, 0.930]
    hs = [0.000, 0.070, 0.128, 0.166, 0.190, 0.198, 0.190, 0.165, 0.128, 0.100]
    hw = cv2.GaussianBlur(np.repeat((np.interp(XN[0], xs, hs)[None, :] + 1e-4).astype(np.float32), 2, 0), (0, 0), 5)[:1]
    v = (YN - ay) / hw
    hull = np.clip((1 - np.abs(v)) * hw / 0.004 + 0.5, 0, 1).astype(np.float32) * (XN > 0.072)
    cut = 0.508
    # --- the rear: ribs, stringers, the engine still in its place
    glow_ = lambda x: 1 - min(1.0, (x - cut) / 0.44)
    back = Z()
    for x in (0.585, 0.650, 0.715, 0.780, 0.845, 0.905):
        back = np.maximum(back, arc(x, ay, 0.030, float(np.interp(x, xs, hs)), -90, 90, 0.017))
    S(cv, back, '#4a3026', 0.006, 0.3, 0.0, 0.5, ow=0.006)
    S(cv, CM([(0.880, 0.270), (0.925, 0.262), (0.965, 0.215), (0.965, 0.495), (0.925, 0.448), (0.880, 0.440)]), '#5a5058', 0.016, 0.6, 0.3, 0.6)
    S(cv, line([(cut + 0.03, ay), (0.90, ay)], 0.034), hgrad('#ffb060', '#6a4a3c', cut, 0.92), 0.012, 0.6, 0.3, 0.6)
    for k in (-0.97, 0.97, -0.52, 0.52):
        pts = [(x, ay + k * float(np.interp(x, xs, hs)) - (0.012 if abs(k) < 0.9 else 0)) for x in (cut + 0.02, 0.585, 0.650, 0.715, 0.780, 0.845, 0.905)]
        S(cv, line(pts, 0.017), hgrad('#ffb868', '#7a5644', cut, 0.92), 0.006, 0.5, 0.2, 0.6, ow=0.006)
    for x in (0.905, 0.845, 0.780, 0.715, 0.650, 0.585):                      # near halves of the ribs
        g = glow_(x)
        S(cv, arc(x, ay, 0.030, float(np.interp(x, xs, hs)), 90, 270, 0.024), np.clip(C('#ffc070') * g + C('#94684e') * (1 - g), 0, 1), 0.010, 0.6, 0.35, 0.62, ow=0.007)
    # --- the front: a tired old freighter
    front = hull * np.clip((cut - XN) / 0.004 + 0.5, 0, 1).astype(np.float32)
    n, n2 = noise(cv.rng, 8, 4), noise(cv.rng, 24, 2)
    rust = np.clip((0.6 * n + 0.4 * n2 - 0.50) * 7, 0, 1)[..., None]
    paint = (C('#7fb0a4') * (1 - rust) + C('#a85a2c') * rust) * (1.16 - 0.55 * np.clip(v * 0.7 + 0.35, 0, 1))[..., None]
    S(cv, front, np.clip(paint, 0, 1).astype(np.float32), 0.034, 0.25, 0.5, 0.65)
    cv.over('#f2e6cc', (front * np.clip((0.13 - np.abs(v - 0.30)) * hw / 0.004 + 0.5, 0, 1) * (0.92 - 0.5 * rust[..., 0])).astype(np.float32))
    for x in (0.200, 0.345):
        cv.mul(arc(x - 0.010, ay, 0.030, float(np.interp(x, xs, hs)), -90, 90, 0.008) * front, 0.5)
    S(cv, CM([(0.118, 0.312), (0.150, 0.255), (0.196, 0.222), (0.206, 0.262), (0.186, 0.312)]), '#1c2a3a', 0.010, 0.9, 0.0, 0.6, ow=0.008)
    cv.add('#9ad8f0', TB([(0.140, 0.292), (0.162, 0.260), (0.190, 0.240)], [0.006, 0.014, 0.006]) * 0.8)
    for x in (0.255, 0.330, 0.405):
        S(cv, ell(x, 0.292, 0.0285), '#c8d0d0', 0.009, 0.7, 0.2, 0.6, ow=0.007)
        cv.over('#141c28', ell(x, 0.292, 0.0185))
    S(cv, poly([(0.392, 0.395), (0.470, 0.388), (0.476, 0.470), (0.398, 0.474)]), '#b8b0a0', 0.007, 0.2, 0.2, 0.55, ow=0.007)
    for x, y in ((0.405, 0.408), (0.460, 0.402), (0.465, 0.456), (0.411, 0.461)):
        cv.over('#4a4038', ell(x, y, 0.0075))
    S(cv, seg((0.300, 0.180), (0.290, 0.100), 0.012), '#a89a8a', 0.004, 0.5, 0.0, 0.5, ow=0.006)
    cv.over('#ff9a3a', ell(0.289, 0.098, 0.0125))
    cv.add('#ff8a28', front * np.clip((XN - 0.40) / 0.108, 0, 1) ** 2 * 0.75)
    # --- the flat light and the gantry that carries it
    sh = [(0.492, 0.090), (0.566, 0.125), (0.566, 0.655), (0.492, 0.615)]
    m = poly(sh)
    cv.glow(m, '#ff6a10', 0.055, 1.1)
    cv.over(hgrad('#ffd27a', '#ff7a18', 0.492, 0.566), m * 0.70)
    for p, q, w in ((sh[0], sh[3], 0.017), (sh[1], sh[2], 0.010)):
        cv.glow(seg(p, q, w), '#ffb040', 0.012, 0.9)
        cv.over('#fff4cc', seg(p, q, w))
    S(cv, poly([(0.430, 0.050), (0.600, 0.050), (0.632, 0.088), (0.612, 0.135), (0.446, 0.100), (0.424, 0.075)]), lit(0.53, 0.09, 0.10, '#e8e4e8', '#6a6272'), 0.014, 0.7, 0.45, 0.65)
    S(cv, poly([(0.446, 0.606), (0.612, 0.646), (0.620, 0.690), (0.440, 0.690)]), lit(0.53, 0.65, 0.10, '#c8c0c4', '#544a58'), 0.012, 0.7, 0.4, 0.65)
    # --- what the ship was made of
    for x, c0, a in ((0.205, '#ffc63a', 0.0), (0.500, '#e8773a', 0.0), (0.795, '#b8d4f0', 0.0)):
        for dx, dy in ((-0.052, 0.0), (0.052, 0.0)):
            ingot(cv, x + dx, 0.822, 0.106, c0)
        ingot(cv, x, 0.776, 0.106, c0)
        S(cv, poly([(x - 0.138, 0.800), (x + 0.138, 0.800), (x + 0.118, 0.935), (x - 0.118, 0.935)]), lit(x, 0.87, 0.14, '#8e98aa', '#38404e'), 0.014, 0.6, 0.45, 0.65)
        S(cv, rrect(x - 0.146, 0.790, x + 0.146, 0.818, 0.010), '#b4bccc', 0.009, 0.7, 0.2, 0.6, ow=0.007)
        S(cv, ell(x, 0.875, 0.030), c0, 0.012, 0.8, 0.0, 0.6, ow=0.007)
    return fin(cv, 'violet')


@reg
def fb12_field_damped_cradle():
    """the bow of a huge ship sinks into a cradle shaped like a U; violet waves lie between them like cushions"""
    cv = Canvas(7281)
    K.space(cv, '#100824', neb='#5a22b0', nstars=100)
    cx = 0.500
    cyU, Ro, Ri = 0.480, 0.415, 0.318
    sy, R = 0.425, 0.228
    # --- the cradle
    S(cv, poly([(0.375, 0.820), (0.625, 0.820), (0.700, 1.05), (0.300, 1.05)]), lit(0.5, 0.92, 0.2, '#7c86a4', '#2c3148'), 0.020, 0.6, 0.4, 0.6)
    U_ = np.clip(union(ell(cx, cyU, Ro) * band(cyU, 1.2), rect(cx - Ro, 0.255, cx + Ro, cyU + 0.002)) - union(ell(cx, cyU, Ri), rect(cx - Ri, -0.1, cx + Ri, cyU)), 0, 1)
    S(cv, U_, lit(0.5, 0.55, 0.42, '#dfe4f2', '#5c6684'), 0.030, 0.7, 0.5, 0.65)
    for g in (-1, 1):                                                         # striped tips with lamps
        x0, x1 = cx + g * Ri, cx + g * Ro
        tip = rect(min(x0, x1), 0.255, max(x0, x1), 0.375) * U_
        st = (((XN * g + YN) / 0.052) % 1.0 < 0.5).astype(np.float32)
        cv.over('#ffc82a', tip)
        cv.over('#221c14', blur(st, 0.0012) * tip * 0.92)
        S(cv, rrect(min(x0, x1) - 0.012, 0.238, max(x0, x1) + 0.012, 0.268, 0.010), '#c8d0e4', 0.010, 0.7, 0.2, 0.6, ow=0.007)
        cv.glow(ell(cx + g * 0.5 * (Ri + Ro), 0.218, 0.020), '#ff5a3a', 0.022, 0.9)
        S(cv, ell(cx + g * 0.5 * (Ri + Ro), 0.222, 0.022), '#ff8a6a', 0.010, 0.8, 0.0, 0.55, ow=0.006)
    for a in (24, 57, 90, 123, 156):                                          # field coils on the inner side
        q = math.radians(a)
        x, y = cx + (Ri + 0.022) * math.cos(q), cyU + (Ri + 0.022) * math.sin(q)
        f = XY(x, y, -a, 0.10)
        m = KP.robe_m(L(f, [(-0.24, -0.46), (0.22, -0.52), (0.22, 0.52), (-0.24, 0.46)]))
        S(cv, m, '#3a2a6a', 0.012, 0.7, 0.2, 0.6, ow=0.007)
        cv.glow(TB([f(-0.10, -0.32), f(-0.10, 0.32)], [0.018, 0.018]), '#b060ff', 0.022, 1.0)
        cv.over('#f0dcff', TB([f(-0.10, -0.32), f(-0.10, 0.32)], [0.017, 0.017]))
    # --- the cushions: waves that are pressed closer the deeper the ship sinks
    th = np.arctan2(YN - 0.455, XN - cx)
    rr = np.hypot(XN - cx, YN - 0.455)
    for k, q in enumerate((0.252, 0.274, 0.297)):
        rad = q + 0.0065 * np.sin(th * 13 + k * math.pi)
        m = np.clip(1.5 - np.abs(rr - rad) / (0.0068 + 0.0016 * k), 0, 1) * np.clip((np.sin(th) + 0.24) / 0.30, 0, 1)
        m = m.astype(np.float32)
        cv.glow(m, '#8a30ff', 0.018, 1.0)
        cv.over(('#fbeaff', '#dca8ff', '#b070ff')[k], m * 0.96)
    # --- the bow, seen from the front
    S(cv, line([(cx - 0.045, 0.165), (cx - 0.055, 0.080)], 0.013), '#c8d0e0', 0.004, 0.6, 0.0, 0.5, ow=0.006)
    S(cv, line([(cx + 0.050, 0.165), (cx + 0.050, 0.105)], 0.013), '#c8d0e0', 0.004, 0.6, 0.0, 0.5, ow=0.006)
    cv.over('#ff5a4a', ell(cx - 0.055, 0.078, 0.0135))
    S(cv, CM([(cx - 0.150, 0.300), (cx - 0.138, 0.182), (cx - 0.100, 0.150), (cx + 0.100, 0.150), (cx + 0.138, 0.182), (cx + 0.150, 0.300)]), lit(cx, 0.22, 0.14, '#ffffff', '#9aa4bc'), 0.020, 0.6, 0.35, 0.65)
    hull = ell(cx, sy, R)
    S(cv, hull, lit(cx, sy, R, '#f6f8ff', '#67708e'), 0.060, 0.7, 0.45, 0.68)
    red = hull * np.clip((YN - sy - 0.070 + 0.10 * np.abs(XN - cx)) / 0.004 + 0.5, 0, 1).astype(np.float32)
    cv.over(lit(cx, sy + 0.1, 0.2, '#f0483a', '#7a1420'), red)
    cv.over('#fff4d8', hull * np.clip(1.5 - np.abs(YN - sy - 0.070 + 0.10 * np.abs(XN - cx)) / 0.0065, 0, 1).astype(np.float32))
    for a in (90, 52, 128, 18, 162):                                          # plates run together at the stem
        q = math.radians(a)
        cv.mul(TB([(cx, sy - 0.015), (cx + R * math.cos(q), sy + R * math.sin(q))], [0.004, 0.009]) * hull, 0.35)
    wn = CM([(cx - 0.122, 0.208), (cx, 0.196), (cx + 0.122, 0.208), (cx + 0.128, 0.252), (cx, 0.244), (cx - 0.128, 0.252)])
    cv.glow(wn, '#ffb040', 0.016, 0.7)
    S(cv, wn, lit(cx, 0.225, 0.12, '#fff2b8', '#ffab30'), 0.008, 0.8, 0.0, 0.6, ow=0.008)
    for x in (-0.062, 0.0, 0.062):
        cv.over('#5a6480', seg((cx + x, 0.196), (cx + x, 0.250), 0.010))
    for r_, n_, y_ in ((0.150, 7, 0.330), (0.180, 9, 0.372)):                 # rows of little windows say how big it is
        for i in range(n_):
            x = cx + (i - (n_ - 1) / 2) * 2 * r_ / (n_ - 1)
            if abs(x - cx) > 0.045:
                cv.over('#ffcf6a', rect(x - 0.0075, y_ - 0.006, x + 0.0075, y_ + 0.007))
    for g in (-1, 1):
        S(cv, ell(cx + g * 0.115, sy + 0.030, 0.026, 0.022), '#3a4058', 0.008, 0.6, 0.0, 0.6, ow=0.007)
        cv.over('#10131f', ell(cx + g * 0.115, sy + 0.033, 0.015, 0.012))
    S(cv, ell(cx, sy - 0.018, 0.042), lit(cx, sy, 0.05, '#ffffff', '#8a94b0'), 0.018, 0.9, 0.3, 0.6, ow=0.008)
    cv.glow(ell(cx, sy - 0.018, 0.018), '#c890ff', 0.020, 1.0)
    cv.over('#ffffff', ell(cx, sy - 0.018, 0.019))
    cv.add('#a850ff', hull * np.clip((YN - sy - 0.10) / 0.13, 0, 1) ** 2 * 0.60)
    return fin(cv, 'violet')


def metal_fruit(cv, x, y, r, kind, stalk=None, lean=0.0):
    """a heavy pear of polished metal hanging on stalk (a point); (x, y) = middle of its belly"""
    c = {'gold': ('#fffbe0', '#ffd040', '#7a4408', '#eea21e', '#fff0a0'), 'silver': ('#ffffff', '#d4deea', '#34404f', '#9fafbf', '#f6fbff'),
         'copper': ('#ffe8d6', '#f58e54', '#62200e', '#d0622e', '#ffbe98')}[kind]
    P = lambda u, v: (x + (u + lean * max(0.0, -v)) * r, y + v * r)
    top = P(0, -1.52)
    if stalk:
        S(cv, TB([stalk, (0.5 * (stalk[0] + top[0]), min(stalk[1], top[1]) - 0.004), (top[0], top[1] + 0.12 * r)], [0.015, 0.014, 0.013]), '#5aa83e', 0.005, 0.2, 0.2, 0.5, ow=0.006)
    m = CM(L(P, [(0, -1.45), (0.27, -1.33), (0.42, -0.98), (0.62, -0.62), (0.93, -0.22), (1.0, 0.24), (0.80, 0.70), (0.40, 0.95), (0, 1.0), (-0.40, 0.95), (-0.80, 0.70), (-1.0, 0.24), (-0.93, -0.22), (-0.62, -0.62), (-0.42, -0.98), (-0.27, -1.33)]))
    u, v = (XN - x) / r, (YN - y) / r
    w = v + 0.42 * u * u + 0.16 * u                                           # what a round mirror shows: sky, a dark far edge, the lit floor
    S(cv, m, stops(w, [(-1.5, c[1]), (-0.9, c[0]), (-0.35, c[1]), (0.18, c[3]), (0.34, c[2]), (0.60, c[3]), (0.95, c[4]), (1.30, c[3])]), 0.15 * r, 0.6, 0.45, 0.68, ow=0.008)
    cv.add('#ffffff', blur(rot(ell(x - 0.46 * r, y - 0.16 * r, 0.13 * r, 0.34 * r), -18, x - 0.46 * r, y - 0.16 * r), 0.05 * r) * 0.95)
    for g in (-1, 1):                                                         # two small leaves where it hangs
        S(cv, rot(ell(top[0] + g * 0.36 * r, top[1] + 0.02 * r, 0.40 * r, 0.17 * r), -g * 24, top[0] + g * 0.36 * r, top[1] + 0.02 * r), '#6ad04a', 0.05 * r, 0.3, 0.2, 0.6, ow=0.006)
    return m


def big_leaf(cv, x, y, l, ang, w=0.30, c0='#7ae05a', c1='#157a3c'):
    """a long pointed leaf from (x, y) along ang (degrees, up = 90), bending down at its tip"""
    f = XY(x, y, ang, l)
    g = 1 if math.cos(math.radians(ang)) >= 0 else -1
    b = lambda u: g * 0.32 * u * u
    up = [(u, b(u) - w * math.sin(math.pi * u ** 0.75) * 0.5) for u in (0.0, 0.15, 0.35, 0.55, 0.78, 1.0)]
    dn = [(u, b(u) + w * math.sin(math.pi * u ** 0.75) * 0.5) for u in (0.78, 0.55, 0.35, 0.15)]
    m = CM(L(f, up + dn))
    S(cv, m, lit(*f(0.5, b(0.5)), 0.5 * l, c0, c1), 0.012, 0.3, 0.35, 0.6, ow=0.007)
    cv.over('#c8ff9a', TB(L(f, [(0.02, 0.0), (0.35, b(0.35)), (0.92, b(0.92))]), [0.010, 0.009, 0.004]) * 0.85)
    return m


@reg
def fb12_transmuting_hydroponics():
    """tall plants in glass tanks bear heavy pears of copper, gold and silver under a ring of lamplight"""
    cv = Canvas(7282)
    cv.fill(rgrad(0.50, 0.30, 0.85, '#1c6a42', '#020f0a', 0.80))
    for y in (0.330, 0.600):                                                  # further decks behind, out of focus
        cv.over('#2f7a58', rect(-0.1, y, 1.1, y + 0.016) * 0.55)
        for i in range(15):
            x = 0.02 + 0.07 * i
            cv.over('#0d4a2c', blur(many([rot(ell(x + d, y - 0.026, 0.013, 0.036), -a, x + d, y - 0.002) for d, a in ((-0.014, -28), (0, 0), (0.014, 28))]), 0.003) * 0.8)
    lx, ly, lrx, lry = 0.500, 0.135, 0.350, 0.056
    cone = poly([(lx - lrx, ly), (lx + lrx, ly), (1.05, 0.95), (-0.05, 0.95)])
    cv.add('#f0ffc8', blur(cone, 0.02) * np.clip(1.05 - YN, 0, 1) * 0.50)
    PL = ((0.200, 0.335, 'copper'), (0.800, 0.345, 'silver'), (0.500, 0.270, 'gold'))
    S(cv, rect(-0.1, 0.905, 1.1, 1.1), vgrad('#5a7a6c', '#162a22', 0.90, 1.0), 0.008, 0.4, 0.2, 0.4)
    for x, top, kind in PL:                                                   # tanks with roots
        w = 0.112
        S(cv, rrect(x - w, 0.772, x + w, 0.932, 0.024), hgrad('#d8f8ff', '#5aa8b8', x - w, x + w), 0.016, 0.9, 0.45, 0.65)
        cv.over(vgrad('#8ae8f4', '#1f7a98', 0.800, 0.925), rrect(x - w + 0.014, 0.800, x + w - 0.014, 0.920, 0.016))
        cv.over('#f4ffe8', many([TB([(x + 0.012 * k, 0.790), (x + 0.026 * k + 0.008 * math.sin(k * 2.1), 0.850), (x + 0.032 * k, 0.900 - 0.010 * abs(k))], [0.010, 0.009, 0.004]) for k in (-2.4, -1.4, -0.4, 0.6, 1.6, 2.5)]) * 0.9)
        cv.add('#ffffff', rrect(x - w + 0.018, 0.815, x - w + 0.036, 0.905, 0.008) * 0.6)
        S(cv, rrect(x - w - 0.010, 0.758, x + w + 0.010, 0.794, 0.012), '#c4d2d0', 0.012, 0.8, 0.3, 0.6, ow=0.008)
    for x, top, kind in PL:
        h = 0.770 - top
        st = lambda t: (x + 0.014 * math.sin(t * 5.0 + x * 9), 0.770 - h * t)
        for t, a, l in ((0.16, 166, 0.165), (0.16, 14, 0.165), (0.50, 158, 0.170), (0.54, 22, 0.170)):
            big_leaf(cv, *st(t), l, a, 0.40, '#4fc04a', '#0c5a30')
        S(cv, TB([st(t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)], [0.038, 0.034, 0.030, 0.026, 0.016]), '#4fa044', 0.012, 0.3, 0.35, 0.6, ow=0.008)
        for t, a, l in ((0.84, 146, 0.150), (0.86, 34, 0.150), (1.0, 116, 0.115), (1.0, 64, 0.115)):
            big_leaf(cv, *st(t), l, a, 0.38, '#a8f060', '#1f8a3a')
        r = 0.066 if kind == 'gold' else 0.060
        for t, dx, dy, ln in ((0.66, -0.066, 0.140, 0.10), (0.60, 0.070, 0.175, -0.10), (0.34, -0.030, 0.150, 0.0)):
            p = st(t)
            metal_fruit(cv, p[0] + dx, p[1] + dy, r, kind, p, ln)
    rg = ring(lx, ly, lrx, lry, 0.030)                                        # the lamp
    S(cv, ring(lx, ly - 0.018, lrx, lry, 0.042), '#cfdcd8', 0.012, 0.7, 0.4, 0.6)
    for g in (-1, 1):
        S(cv, seg((lx + g * 0.24, -0.05), (lx + g * 0.24, ly - 0.050), 0.012), '#aebcba', 0.004, 0.6, 0.0, 0.5, ow=0.006)
    cv.glow(rg, '#eaff9a', 0.050, 1.4)
    cv.over('#ffffff', rg)
    return fin(cv, 'violet')


@reg
def fb12_atomization_reclamation_bay():
    """a crate of broken things under a white ring of light; beside it the same matter as a tidy tray of cubes"""
    cv = Canvas(7283)
    cv.fill(vgrad('#a8b2be', '#6a7480', 0.0, 0.70))
    for x in (0.02, 0.265, 0.51, 0.755, 1.0):                                 # wall plates
        cv.mul(rect(x - 0.004, -0.1, x + 0.004, 0.68), 0.35)
        cv.add('#ffffff', rect(x + 0.004, -0.1, x + 0.010, 0.68) * 0.25)
    cv.mul(rect(-0.1, 0.355, 1.1, 0.363), 0.30)
    n = noise(cv.rng, 10, 3)
    cv.over(np.clip(vgrad('#7c8692', '#3e4650', 0.66, 1.0) * (0.90 + 0.20 * n[..., None]), 0, 1).astype(np.float32), band(0.665, 1.2))
    cx, ly = 0.295, 0.170
    cv.add('#ffffff', blur(poly([(cx - 0.175, ly), (cx + 0.175, ly), (cx + 0.240, 0.70), (cx - 0.240, 0.70)]), 0.012) * np.clip(1.0 - (YN - ly) / 0.75, 0, 1) * 0.62)
    # --- the broken things
    cv.mul(blur(ell(cx + 0.02, 0.915, 0.25, 0.030), 0.014), 0.55)
    cv.over('#2a1c14', poly([(0.085, 0.600), (0.505, 0.600), (0.490, 0.68), (0.100, 0.68)]))
    # a wheel with a bite out of it
    w_ = np.clip(ring(0.402, 0.500, 0.098, 0.098, 0.030) - pie(0.402, 0.500, 0.2, 0.2, -78, -30), 0, 1) if 'pie' in globals() else ring(0.402, 0.500, 0.098, 0.098, 0.030)
    S(cv, many([seg((0.402, 0.500), (0.402 + 0.092 * math.cos(math.radians(a)), 0.500 + 0.092 * math.sin(math.radians(a))), 0.013) for a in (0, 60, 120, 180, 240)]), '#c8ccd4', 0.005, 0.6, 0.2, 0.6, ow=0.006)
    S(cv, w_, '#4a4a56', 0.012, 0.5, 0.35, 0.65)
    S(cv, ell(0.402, 0.500, 0.024), '#d84a3a', 0.010, 0.7, 0.1, 0.6, ow=0.006)
    # a teapot without its spout, cracked
    S(cv, ring(0.128, 0.520, 0.040, 0.046, 0.020), '#4a7ad8', 0.008, 0.6, 0.2, 0.6, ow=0.007)
    pot = CM([(0.145, 0.470), (0.190, 0.438), (0.240, 0.440), (0.282, 0.480), (0.290, 0.540), (0.262, 0.610), (0.170, 0.610), (0.138, 0.550)])
    S(cv, pot, lit(0.21, 0.52, 0.09, '#8ab4ff', '#2c50b0'), 0.026, 0.9, 0.35, 0.65)
    S(cv, TB([(0.168, 0.440), (0.215, 0.424), (0.262, 0.444)], [0.018, 0.024, 0.018]), '#6a9af0', 0.008, 0.8, 0.1, 0.6, ow=0.007)
    S(cv, ell(0.214, 0.402, 0.017), '#ffd24a', 0.008, 0.8, 0.1, 0.6, ow=0.006)
    cv.over('#0e1c44', line([(0.236, 0.446), (0.222, 0.486), (0.246, 0.516), (0.226, 0.556), (0.244, 0.600)], 0.0115))
    cv.over('#0e1c44', line([(0.246, 0.516), (0.278, 0.530)], 0.0095))
    # a sad little robot with one eye out on its spring
    S(cv, rrect(0.262, 0.470, 0.368, 0.600, 0.018), lit(0.315, 0.53, 0.08, '#ffb04a', '#c0561a'), 0.018, 0.7, 0.45, 0.65)
    S(cv, line([(0.312, 0.470), (0.302, 0.420)], 0.011), '#8a94a4', 0.004, 0.6, 0.0, 0.5, ow=0.006)
    S(cv, ell(0.301, 0.414, 0.014), '#ff4a3a', 0.006, 0.8, 0.0, 0.55, ow=0.006)
    S(cv, ell(0.292, 0.515, 0.023), '#ffffff', 0.007, 0.6, 0.0, 0.6, ow=0.006)
    cv.over('#1a2436', ell(0.294, 0.520, 0.0115))
    cv.over('#5a2410', ell(0.340, 0.515, 0.020))
    sp = [(0.340 + 0.0008 * i + 0.012 * math.sin(i * 1.15), 0.515 - 0.0056 * i) for i in range(19)]
    cv.over('#2a3240', line(sp, 0.0125))
    cv.over('#e8eef6', line(sp, 0.0075))
    S(cv, ell(0.358, 0.398, 0.024), '#ffffff', 0.008, 0.6, 0.2, 0.6, ow=0.006)
    cv.over('#1a2436', ell(0.364, 0.394, 0.0120))
    cv.over('#5a2410', TB([(0.290, 0.572), (0.315, 0.560), (0.342, 0.574)], [0.009, 0.010, 0.009]))
    # the crate
    S(cv, poly([(0.075, 0.600), (0.515, 0.600), (0.498, 0.910), (0.092, 0.910)]), '#8a5a30', 0.014, 0.2, 0.5, 0.6)
    for k in range(4):
        y0, y1 = 0.606 + 0.076 * k, 0.674 + 0.076 * k
        S(cv, poly([(0.080 + 0.0042 * k, y0), (0.510 - 0.0042 * k, y0), (0.507 - 0.0042 * k, y1), (0.083 + 0.0042 * k, y1)]), ('#d8a062', '#c48a4e', '#d09656', '#bc8246')[k], 0.010, 0.2, 0.2, 0.6, ow=0.007)
    for x in (0.112, 0.476):
        S(cv, seg((x + (0.295 - x) * 0.00, 0.603), (x + (0.295 - x) * 0.05, 0.908), 0.042), '#e0aa6c', 0.012, 0.2, 0.3, 0.6, ow=0.008)
        for y in (0.640, 0.716, 0.792, 0.868):
            cv.over('#5a3418', ell(x + (0.295 - x) * 0.05 * (y - 0.6) / 0.3, y, 0.0085))
    # --- the tray of nine
    tx, ty, s = 0.735, 0.665, 0.088
    P = lambda i, j: (tx + (i - j) * s * 0.866, ty + (i + j) * s * 0.5)
    c_ = (tx, ty + s + 0.012)
    q = [(c_[0], c_[1] - 0.168), (c_[0] + 0.262, c_[1] - 0.012), (c_[0], c_[1] + 0.146), (c_[0] - 0.262, c_[1] - 0.012)]
    cv.mul(blur(poly([(a + 0.010, b + 0.050) for a, b in q]), 0.018), 0.5)
    S(cv, poly([q[3], q[2], q[1], (q[1][0], q[1][1] + 0.036), (q[2][0], q[2][1] + 0.040), (q[3][0], q[3][1] + 0.036)]), hgrad('#eef2f8', '#8a94a4', 0.5, 0.96), 0.010, 0.7, 0.35, 0.6, ow=0.008)
    S(cv, poly(q), '#dfe6ee', 0.012, 0.6, 0.0, 0.6, ow=0.008)
    cols = ('#e8322e', '#ff8a1e', '#ffd42a', '#4cc83c', '#18b8a8', '#2f8cf0', '#4a4ae0', '#a83ee0', '#f05aa8')
    k = 0
    for i, j in ((0, 0), (0, 1), (1, 0), (0, 2), (1, 1), (2, 0), (1, 2), (2, 1), (2, 2)):
        x, y = P(i, j)
        c = cols[(i * 3 + j) % 9]
        icube(cv, x, y - 0.012, 0.0665, (lighten(c, 0.50), lighten(c, 0.10), darken(c, 0.38)), darken(c, 0.72), port=False, w=0.0075)
    # --- how it gets there: grains rise into the ring and rain on the tray
    r = np.random.default_rng(14)
    path = [(0.330, 0.330), (0.420, 0.205), (0.560, 0.180), (0.680, 0.270), (0.735, 0.430), (0.740, 0.540)]
    for i in range(54):
        t = (i + r.random()) / 54.0 * (len(path) - 1.001)
        a = lerp(path[int(t)], path[int(t) + 1], t - int(t))
        sp_ = 0.030 + 0.012 * abs(t - 2.5)
        x, y, z = a[0] + sp_ * (r.random() - 0.5) * 2, a[1] + sp_ * (r.random() - 0.5) * 2, 0.0075 + 0.0055 * r.random()
        c = cols[int(r.integers(0, 9))]
        g = rect(x - z, y - z, x + z, y + z)
        cv.mul(shift(g, 0.004, 0.006), 0.35)
        cv.over(c, g)
        cv.over('#ffffff', rect(x - z, y - z, x + z * 0.2, y - z * 0.3) * 0.55)
    # --- the ring
    S(cv, seg((cx, -0.05), (cx, 0.075), 0.040), '#dfe4ea', 0.014, 0.7, 0.3, 0.6)
    S(cv, ring(cx, ly - 0.014, 0.195, 0.056, 0.044), lit(cx, ly, 0.2, '#ffffff', '#8a94a2'), 0.014, 0.7, 0.4, 0.65)
    S(cv, line([(cx - 0.180, ly - 0.040), (cx, 0.070), (cx + 0.180, ly - 0.040)], 0.022), '#c4ccd6', 0.008, 0.7, 0.2, 0.6, ow=0.007)
    m = ring(cx, ly, 0.190, 0.052, 0.024)
    cv.glow(m, '#ffffff', 0.030, 1.1)
    cv.over('#ffffff', m)
    return fin(cv, 'violet')


@reg
def fb12_translation_gate():
    """two rings: somebody walks into the orange one, and their front half already comes out of the blue one"""
    cv = Canvas(7284)
    cv.fill(rgrad(0.50, 0.42, 0.78, '#3a3266', '#0a0818', 0.9))
    fl = band(0.800, 1.2)
    cv.over(vgrad('#4a4274', '#17132c', 0.80, 1.0), fl)
    for x in (-0.30, 0.02, 0.34, 0.66, 0.98, 1.30):                           # floor plates
        cv.mul(line([(0.5 + (x - 0.5) * 0.62, 0.800), (x, 1.05)], 0.006) * fl, 0.4)
    cv.mul(rect(-0.1, 0.795, 1.1, 0.803), 0.5)
    xl, xr, cy, rx, ry, w = 0.300, 0.672, 0.470, 0.128, 0.345, 0.054
    OR, BL = ('#ff8a18', '#ffe0a0', '#5a2408'), ('#1f8aff', '#c8f0ff', '#0a2458')
    for x, c in ((xl, OR), (xr, BL)):                                         # their light on floor and wall
        cv.add(c[0], blur(ell(x, 0.885, 0.23, 0.050), 0.030) * 0.65)
        cv.glow(ell(x, cy, rx, ry), c[0], 0.070, 0.65)
        S(cv, poly([(x - 0.125, 0.905), (x - 0.090, 0.812), (x + 0.090, 0.812), (x + 0.125, 0.905)]), '#3e3a56', 0.014, 0.6, 0.4, 0.6)

    def halfring(x, c, right):
        """one half of a ring: metal tyre with a band of light inside"""
        s = np.clip(((XN - x) if right else (x - XN)) / 0.003 + 0.5, 0, 1).astype(np.float32)
        S(cv, ring(x, cy, rx, ry, w) * s, lit(x, cy, 0.30, '#f4f2fa', '#5a5676'), 0.022, 0.8, 0.4, 0.65)
        g = ring(x, cy, rx - 0.026, ry - 0.026, 0.018) * s
        cv.glow(g, c[0], 0.016, 1.0)
        cv.over(c[1], g)
        for a in range(0, 360, 30):
            q = math.radians(a + 15)
            px, py = x + (rx + 0.008) * math.cos(q), cy + (ry + 0.008) * math.sin(q)
            if (px > x) == right:
                cv.over(c[0], ell(px, py, 0.0125))
                cv.over('#ffffff', ell(px - 0.002, py - 0.003, 0.0060))

    def film(x, c, sd):
        m = ell(x, cy, rx - 0.024, ry - 0.024)
        d = np.sqrt(((XN - x) / rx) ** 2 + ((YN - cy) / ry) ** 2)
        a = np.arctan2((YN - cy) / ry, (XN - x) / rx)
        s = 0.5 + 0.5 * np.sin(d * 16 - a * 2 + sd)
        cv.over(stops(np.clip(0.75 * d + 0.25 * s, 0, 1.1), [(0.0, '#ffffff'), (0.35, c[1]), (0.75, c[0]), (1.05, c[2])]), m * 0.96)

    def walker(px):
        """the traveller, centred on px, walking to the right with a case behind and a cup in front"""
        s, b = 0.62, 0.855
        q = lambda u, v: (px + u * s, b - v * s)
        S(cv, line([q(-0.305, 0.44), q(-0.415, 0.36)], 0.016), '#c8ccd8', 0.005, 0.7, 0.0, 0.6, ow=0.006)        # the case on its wheels
        f = XY(*q(-0.50, 0.02), 68, 0.30 * s)
        S(cv, KP.robe_m(L(f, [(0.10, -0.62), (1.10, -0.62), (1.10, 0.34), (0.10, 0.34)])), lit(px - 0.30, 0.76, 0.12, '#ff5a4a', '#8a1a22'), 0.018, 0.5, 0.4, 0.65)
        for u in (0.36, 0.84):
            cv.over('#ffd86a', seg(f(u, -0.60), f(u, 0.32), 0.014))
        S(cv, ell(*f(0.02, 0.10), 0.018), '#2a2434', 0.006, 0.5, 0.0, 0.5, ow=0.006)
        P = dict(h=q(0.02, 0.92), n=q(0.0, 0.790), p=q(-0.01, 0.450), dir=1, a1=[q(-0.150, 0.600), q(-0.295, 0.440)], a2=[q(0.170, 0.605), q(0.320, 0.660)], l1=[q(0.115, 0.265), q(0.205, 0.040)], l2=[q(-0.070, 0.235), q(-0.255, 0.060)])
        KP.fig(cv, P, s, '#f4f0fa', '#3c3a78', None, '#b87850', '#2a2030', tw=0.27, aw=0.100, lw=0.140, head=False)
        cv.over('#2ac8a8', TB([q(0.02, 0.765), q(0.045, 0.66), q(0.030, 0.47)], [0.016, 0.022, 0.016]))
        hx, hy = q(0.030, 0.925)
        KP.head(cv, hx, hy, 1.06, 1, '#b87850')
        KP.hair(cv, hx, hy, 1.06, 1, '#2a1812')
        S(cv, ell(hx - 0.082, hy - 0.028, 0.036), '#2a1812', 0.014, 0.3, 0.1, 0.5, ow=0.006)
        x, y = q(0.365, 0.700)                                                # a cup, still warm
        S(cv, ring(x + 0.030, y, 0.016, 0.018, 0.010), '#ffffff', 0.004, 0.5, 0.0, 0.5, ow=0.005)
        S(cv, rrect(x - 0.026, y - 0.032, x + 0.026, y + 0.030, 0.008), '#ffffff', 0.010, 0.6, 0.2, 0.6, ow=0.007)
        for k in (-1, 1):
            cv.over('#e8f4ff', TB([(x + 0.010 * k, y - 0.044), (x + 0.018 * k, y - 0.066), (x + 0.006 * k, y - 0.090)], [0.007, 0.011, 0.005]) * 0.8)
    wc, wa = layer(cv, lambda: walker(xl + 0.020))
    vc, va = layer(cv, lambda: walker(xr - 0.020))
    bow = lambda x, g: x + g * 0.030 * np.sqrt(np.clip(1 - ((YN - cy) / ry) ** 2, 0, 1))
    # --- the orange ring: far side, film, the half that is still here, near side
    halfring(xl, OR, False)
    film(xl, OR, 0.0)
    k = np.clip((xl + 0.022 - XN) / 0.004 + 0.5, 0, 1).astype(np.float32)
    cv.mul(blur(shift(wa * k, 0.014, 0.010), 0.010) * ell(xl, cy, rx - 0.024, ry - 0.024), 0.35)
    cv.over(wc, wa * k)
    e = np.clip(1.6 - np.abs(XN - xl - 0.020) / 0.006, 0, 1).astype(np.float32) * np.clip(blur(wa, 0.006) * 2, 0, 1)
    cv.glow(e, OR[0], 0.020, 1.2)
    cv.over('#fff6dc', e)
    halfring(xl, OR, True)
    # --- the blue ring: far side, film, the half that has arrived, near side
    halfring(xr, BL, True)
    film(xr, BL, 2.0)
    k = np.clip((XN - xr + 0.022) / 0.004 + 0.5, 0, 1).astype(np.float32)
    cv.mul(blur(shift(va * k, 0.014, 0.010), 0.010) * ell(xr, cy, rx - 0.024, ry - 0.024), 0.35)
    cv.over(vc, va * k)
    e = np.clip(1.6 - np.abs(XN - xr + 0.020) / 0.006, 0, 1).astype(np.float32) * np.clip(blur(va, 0.006) * 2, 0, 1)
    cv.glow(e, BL[0], 0.020, 1.2)
    cv.over('#f0fbff', e)
    halfring(xr, BL, False)
    return fin(cv, 'violet')


@reg
def fb12_singularity_containment_vault():
    """a black hole as small as a ball, with a thin bent ring of light, held between two huge magnet poles"""
    cv = Canvas(7285)
    cv.fill(rgrad(0.50, 0.50, 0.70, '#4a3616', '#070508', 0.75))
    cy = 0.500
    for a in range(0, 360, 20):                                               # the vault: a round shaft behind
        q = math.radians(a)
        cv.over('#1c140c', seg((0.5 + 0.40 * math.cos(q), cy + 0.40 * math.sin(q)), (0.5 + 0.9 * math.cos(q), cy + 0.9 * math.sin(q)), 0.016) * 0.8)
    for r_, k in ((0.40, 0.7), (0.52, 0.5)):
        S(cv, ring(0.5, cy, r_, r_, 0.026), '#3a2c1c', 0.010, 0.5, 0.2, 0.5)
    # --- field lines from pole to pole
    for h in (0.095, 0.165, 0.240, 0.320):
        for g in (-1, 1):
            pts = [(0.5 + 0.235 * u * (1 + 0.9 * h), cy + g * h * (1 - u * u * 0.62)) for u in np.linspace(-1, 1, 21)]
            m = line(pts, 0.0085)
            cv.glow(m, '#ffb030', 0.010, 0.5)
            cv.over('#ffe2a0', m * (0.85 - 1.2 * h))
    # --- the poles
    for g in (-1, 1):
        X = lambda u: 0.5 + g * u
        S(cv, rrect(min(X(0.330), X(0.62)), 0.105, max(X(0.330), X(0.62)), 0.895, 0.030), vgrad('#8a94a6', '#23262e', 0.10, 0.90), 0.036, 0.7, 0.5, 0.65)
        for k in range(8):                                                    # windings of gold wire
            y = 0.150 + 0.100 * k
            S(cv, rrect(min(X(0.345), X(0.62)), y - 0.036, max(X(0.345), X(0.62)), y + 0.036, 0.030), hgrad('#ffe28a', '#a8640e') if g < 0 else hgrad('#e8a83a', '#6a3c08'), 0.026, 0.9, 0.25, 0.6, ow=0.008)
        S(cv, poly([(X(0.350), 0.150), (X(0.300), 0.205), (X(0.178), 0.395), (X(0.158), 0.440), (X(0.158), 0.560), (X(0.178), 0.605), (X(0.300), 0.795), (X(0.350), 0.850)]), vgrad('#eef2f8', '#3c4350', 0.18, 0.84), 0.036, 0.9, 0.5, 0.68)
        S(cv, poly([(X(0.196), 0.368), (X(0.158), 0.432), (X(0.158), 0.568), (X(0.196), 0.632), (X(0.212), 0.632), (X(0.212), 0.368)]), vgrad('#ffe9a0', '#b87414', 0.36, 0.64), 0.012, 0.9, 0.0, 0.6, ow=0.007)
        f = rect(min(X(0.150), X(0.166)), 0.436, max(X(0.150), X(0.166)), 0.564)
        cv.glow(f, '#ffd070', 0.030, 1.0)
        cv.over('#fffbe8', f)
    # --- what they hold
    r = 0.074
    cv.glow(ell(0.5, cy, 0.105), '#ffb84a', 0.055, 0.95)
    d = np.hypot(XN - 0.5, (YN - cy)) / r
    halo = np.clip(1.4 - np.abs(d - 1.50) / 0.20, 0, 1) * (0.78 + 0.22 * np.clip((cy - YN) / r, -1, 1))
    disc = np.clip(1.5 - np.abs(np.hypot((XN - 0.5) / 0.150, (YN - cy - 0.006) / 0.026) - 1.0) / 0.42, 0, 1)
    cv.glow(np.maximum(halo, disc).astype(np.float32), '#ff9a20', 0.018, 1.1)
    cv.over(stops(np.abs(d - 1.50) / 0.27, [(0.0, '#ffffff'), (0.5, '#ffe9a8'), (1.0, '#ff9a28')]), halo.astype(np.float32))
    cv.over('#000000', ell(0.5, cy, r * 1.20))
    cv.over('#ffe8b0', ring(0.5, cy, r * 1.16, r * 1.16, 0.0070) * 0.9)
    behind = (YN < cy + 0.004) * (np.hypot(XN - 0.5, YN - cy) < r * 1.20)     # its far side is hidden by the ball
    dm = (disc * (1 - behind)).astype(np.float32)
    cv.over(stops(np.abs(np.hypot((XN - 0.5) / 0.150, (YN - cy - 0.006) / 0.026) - 1.0), [(0.0, '#ffffff'), (0.30, '#fff0b8'), (0.62, '#ffa030')]), dm)
    spark(cv, 0.5 - 0.150, cy + 0.004, 0.050, '#ffffff', 0.9, halo='#ffd070')
    spark(cv, 0.5 + 0.150, cy + 0.004, 0.050, '#ffffff', 0.9, halo='#ffd070')
    return fin(cv, 'violet')


@reg
def fb12_antimatter_magazine():
    """six blunt shells with glowing magenta noses stand in their rack on a lonely platform; a warning lamp turns"""
    cv = Canvas(7286)
    K.space(cv, '#0a0414', neb='#5a0e5a', nstars=120)
    city = union(rot(ring(0.170, 0.160, 0.046, 0.017, 0.0070), 14, 0.170, 0.160), ell(0.170, 0.160, 0.011))               # the city, far away
    cv.glow(city, '#ffb040', 0.012, 0.9)
    cv.over('#ffe8b0', city)
    # --- the platform
    T = [(0.200, 0.640), (0.945, 0.600), (1.000, 0.800), (0.075, 0.850)]
    cv.glow(poly([(0.12, 0.90), (0.92, 0.86), (0.80, 0.98), (0.24, 1.0)]), '#ff2ad0', 0.040, 0.25)
    S(cv, poly([T[3], T[2], (0.960, 0.905), (0.135, 0.950)]), vgrad('#5a5670', '#1c1a28', 0.80, 0.95), 0.012, 0.6, 0.3, 0.6)
    for k in range(13):                                                       # hazard stripes along the edge
        a, b = k / 13.0, (k + 0.5) / 13.0
        E0, E1 = lambda t: lerp(T[3], T[2], t), lambda t: (lerp(T[3], T[2], t)[0] + 0.010, lerp(T[3], T[2], t)[1] + 0.036)
        cv.over('#ffc82a', poly([E0(a), E0(b), E1(b), E1(a)]))
    S(cv, poly(T), lit(0.5, 0.70, 0.40, '#a49cc0', '#4a4464'), 0.012, 0.6, 0.0, 0.6)
    for t in (0.25, 0.5, 0.75):
        cv.mul(seg(lerp(T[0], T[1], t), lerp(T[3], T[2], t), 0.007), 0.4)
    # --- the lamp on its mast
    mx, my = 0.870, 0.205
    for g, k in ((1, 0.55), (-1, 0.95)):                                      # its beam
        m = poly([(mx, my - 0.010), (mx, my + 0.010), (mx + g * 0.80, my + 0.10 - 0.02 * g), (mx + g * 0.80, my - 0.13)], 2.0)
        cv.add('#ff8a28', blur(m, 0.008) * np.clip(1 - np.abs(XN - mx) / 0.62, 0, 1) ** 1.5 * k * 0.60)
    S(cv, TB([(mx + 0.008, 0.700), (mx, 0.260)], [0.034, 0.024]), '#c0bcd4', 0.010, 0.7, 0.4, 0.65)
    S(cv, rrect(mx - 0.042, 0.236, mx + 0.042, 0.268, 0.010), '#6a6684', 0.010, 0.7, 0.2, 0.6, ow=0.008)
    cv.glow(ell(mx, my, 0.036), '#ff7a18', 0.050, 1.3)
    S(cv, union(ell(mx, 0.205, 0.036, 0.040) * band(-1, 0.215), rect(mx - 0.036, 0.205, mx + 0.036, 0.238)), lit(mx, 0.205, 0.04, '#fff6c8', '#ff7a18'), 0.014, 0.9, 0.0, 0.6, ow=0.008)
    cv.over('#ffffff', ell(mx - 0.008, 0.205, 0.015))

    def shell(x, b, h, w):
        """a blunt round, standing; b = its foot, w = half its width"""
        y0 = b - h
        ns = 0.40 * h                                                         # height of the glowing nose
        cv.mul(blur(ell(x + 0.030, b + 0.010, w * 1.35, 0.026), 0.012), 0.55)
        cv.add('#ff30d8', blur(ell(x, b + 0.004, w * 1.6, 0.030), 0.018) * 0.45)
        body = union(rect(x - w, y0 + ns, x + w, b), ell(x, b, w, w * 0.26))
        S(cv, body, hgrad('#d4d0e6', '#38344c', x - w, x + w), 0.026, 0.7, 0.45, 0.68)
        cv.over(hgrad('#ffe070', '#a86a10', x - w, x + w), union(rect(x - w, b - 0.080, x + w, b - 0.048), Z()) * body)
        S(cv, union(rect(x - w * 1.10, y0 + ns + 0.004, x + w * 1.10, y0 + ns + 0.040), ell(x, y0 + ns + 0.040, w * 1.10, w * 0.26)), hgrad('#f0eefa', '#565070', x - w, x + w), 0.012, 0.8, 0.2, 0.65, ow=0.008)
        nose = union(ell(x, y0 + ns * 0.62, w * 0.96, ns * 0.62) * band(-1, y0 + ns * 0.64), rect(x - w * 0.96, y0 + ns * 0.60, x + w * 0.96, y0 + ns), ell(x, y0 + ns, w * 0.96, w * 0.22))
        cv.glow(nose, '#ff20d0', 0.034, 1.05)
        d = np.hypot((XN - x) / w, (YN - y0 - ns * 0.62) / (ns * 0.78))
        S(cv, nose, stops(d, [(0.0, '#ffffff'), (0.35, '#ffc0f4'), (0.75, '#ff3ad8'), (1.05, '#a00c8a')]), 0.018, 0.7, 0.0, 0.6, ow=0.008)
        for u in (-0.50, 0.50):                                               # the cage round it
            cv.over('#4a1a4a', TB([(x + u * w * 1.02, y0 + ns), (x + u * w * 0.98, y0 + ns * 0.45), (x + u * w * 0.45, y0 + ns * 0.06)], [0.011, 0.010, 0.008]))
        S(cv, ell(x, y0 + 0.004, w * 0.34, w * 0.18), '#d8d4ea', 0.008, 0.8, 0.0, 0.6, ow=0.006)
    # --- the rack: a rail behind, a rail in front of each row
    for (row, b, h, w, yr) in (((0.300, 0.505, 0.710), 0.700, 0.350, 0.074, 0.600), ((0.190, 0.420, 0.650), 0.825, 0.385, 0.082, 0.715)):
        S(cv, line([(row[0] - 0.110, yr - 0.040), (row[2] + 0.110, yr - 0.050)], 0.020), '#6a6488', 0.007, 0.6, 0.2, 0.6, ow=0.007)
        for x in row:
            shell(x, b, h, w)
        x0, x1 = row[0] - 0.110, row[2] + 0.112
        for x in (x0, x1):
            S(cv, seg((x, yr - 0.070), (x, b + 0.012), 0.026), '#8a84a8', 0.010, 0.7, 0.3, 0.65, ow=0.008)
        S(cv, line([(x0, yr), (x1, yr - 0.006)], 0.028), lit(0.45, yr, 0.4, '#e4e0f4', '#7a7498'), 0.010, 0.8, 0.35, 0.65, ow=0.008)
    return fin(cv, 'violet')
