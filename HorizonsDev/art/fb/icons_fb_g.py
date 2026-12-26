"""FutureBuildings icons, work list g: buildings of orbital cities, second part (35 icons)."""
import math
import numpy as np
import cv2
from paint import *
import paint as _P
import paint_light as L2
import kit as K
import kit_extra as X
import kit_people as KP
from icons_r9_port import ghost, stars_in
from icons_r9_guard import lumpy, sph, rock, clip_draw, flare
from icons_r9_science import beam, edge
from icons_r3_oh import T, local, lpoly, lell, glint

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ================================================================================================= helpers
def sprite(cv, fn, ang=0.0, at=(0.5, 0.5), k=1.0, piv=(0.5, 0.5), flip=False, a=1.0):
    """Draw fn(canvas) on an empty sheet, turn it by ang (counter-clockwise) about piv, scale it by k and lay it down at `at`.
    The light still comes from the upper left of the picture."""
    t = math.radians(ang)
    ca, sa = math.cos(t), math.sin(t)
    lx, ly = cv.LIGHT
    L = (lx * ca - ly * sa, lx * sa + ly * ca)
    if flip:
        L = (-L[0], L[1])
    seed = int(cv.rng.integers(1 << 30))
    out = []
    for v in (0.0, 1.0):                             # on black and on white: the difference is what shows through
        c = Canvas(seed)
        c.img[...] = v
        c.LIGHT = L
        fn(c)
        out.append(np.clip(c.img, 0, 1).astype(np.float32))
    A = np.clip(1 - (out[1] - out[0]), 0, 1).astype(np.float32)
    f = -1.0 if flip else 1.0
    m = np.float32([[k * ca * f, k * sa, 0], [-k * sa * f, k * ca, 0]])
    px, py = piv[0] * U, piv[1] * U
    m[0, 2] = at[0] * U - (m[0, 0] * px + m[0, 1] * py)
    m[1, 2] = at[1] * U - (m[1, 0] * px + m[1, 1] * py)
    B, A = [cv2.warpAffine(q, m, (_P.W, _P.H), flags=cv2.INTER_LINEAR) for q in (out[0], A)]
    cv.img = (cv.img * (1 - A * a) + B * a).astype(np.float32)


def sector(cx, cy, r0, r1, a0, a1):
    """Piece of a ring between the angles a0 and a1 (degrees, clockwise from +x)."""
    n = max(6, int(abs(a1 - a0) / 3))
    A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return poly([(cx + r1 * math.cos(t), cy + r1 * math.sin(t)) for t in A] + [(cx + r0 * math.cos(t), cy + r0 * math.sin(t)) for t in A[::-1]])


def pol(cx, cy, r, a):
    a = math.radians(a)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def ramp(t, stops):
    """Colours along t: stops = [(t, colour)] in rising order -> H x W x 3."""
    xs = [q[0] for q in stops]
    cs = np.array([C(q[1]) for q in stops])
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)


def relief(m, R, soft=0.006):
    """Normals (nx, ny, nz) of a body that rises from the outline of m like a tube of the radius R."""
    d, _ = L2.distance(np.ascontiguousarray(m, np.float32))
    q = np.clip(d / (R * U), 0, 1)
    h = L2.gauss((R * U * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1))).astype(np.float32), soft * U)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3, scale=0.125)
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    n = 1 / np.sqrt(1 + gx * gx + gy * gy)
    return -gx * n, -gy * n, n


CHROME = [(-1.0, '#a8c8ea'), (-0.62, '#4a6f9e'), (-0.22, '#0c1628'), (-0.02, '#060a14'), (0.05, '#dfeeff'), (0.30, '#7fb4ee'), (0.62, '#e9f5ff'), (1.0, '#ffffff')]


def chrome(cv, m, R, env=CHROME, wave=None, shadow=0.3, outline=0.6, soft=0.006, a=1.0):
    """Polished liquid metal: the shape m mirrors a bright sky and a dark floor."""
    nx, ny, nz = relief(m, R, soft)
    if wave is not None:
        nx, ny = nx + wave[0], ny + wave[1]
        q = 1 / np.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx * q, ny * q, nz * q
    up = -2 * nz * ny - 0.18 * nx
    col = ramp(up, env)
    if shadow or outline:
        cv.shape(m, '#101826', bevel=0, shadow=shadow, outline=outline, ow=0.010, grad=0)
    cv.over(col, m * a)
    sp = np.clip(nx * -0.42 + ny * -0.56 + nz * 0.72, 0, 1) ** 40
    cv.add('#ffffff', sp.astype(np.float32) * m * 0.9)


def acro(P, s, o=(0.5, 0.5)):
    """Joints in body heights round the waist -> joints for KP.fig in the picture."""
    q = lambda p: (o[0] + p[0] * s, o[1] + p[1] * s)
    out = {}
    for k_, v in P.items():
        if k_ in ('dir', 'l1d', 'l2d'):
            out[k_] = v
        elif k_ in ('h', 'n', 'p', 'a1s', 'a2s'):
            out[k_] = q(v)
        else:
            out[k_] = [q(p) for p in v]
    return out


def toon_head(c, x, y, r, skin, hair, style='short', mood='laugh', d=0.0, ow=0.006):
    """A round, friendly head from the front; d = turned a little (-1 .. 1)."""
    Q = lambda pts: [(x + a * r, y + b * r) for a, b in pts]
    dk = '#2c1512'
    if style == 'long':
        c.shape(KP.curve_m(Q([(0, -1.25), (-0.8, -1.0), (-1.2, -0.3), (-1.28, 0.6), (-1.0, 1.35), (0, 1.1), (1.0, 1.35), (1.28, 0.6), (1.2, -0.3), (0.8, -1.0)])), hair, bevel=r * 0.35,
                gloss=0.3, shadow=0.1, outline=0.5, ow=ow)
    if style == 'afro':
        c.shape(union(*[ell(x + a * r, y + b * r, 0.62 * r) for a, b in ((-0.8, -0.35), (-0.55, -0.85), (0, -1.05), (0.55, -0.85), (0.8, -0.35))]), hair, bevel=r * 0.35, gloss=0.2, shadow=0.1, outline=0.5, ow=ow)
    if style == 'buns':
        for g in (-1, 1):
            c.shape(ell(x + g * 0.78 * r, y - 0.92 * r, 0.42 * r), hair, bevel=r * 0.25, gloss=0.35, shadow=0, outline=0.5, ow=ow)
    for g in (-1, 1):
        c.shape(ell(x + g * 0.95 * r, y + 0.12 * r, 0.17 * r, 0.25 * r), darken(skin, 0.06), bevel=0.08 * r, gloss=0.1, shadow=0, outline=0.45, ow=ow)
    hm = KP.curve_m(Q([(0, -1.05), (-0.62, -0.88), (-0.95, -0.3), (-0.90, 0.32), (-0.55, 0.86), (0, 1.04), (0.55, 0.86), (0.90, 0.32), (0.95, -0.3), (0.62, -0.88)]))
    c.shape(hm, skin, bevel=0.5 * r, gloss=0.18, shadow=0.12, outline=0.5, ow=ow)
    fx = x + 0.18 * d * r
    warm = np.clip(C(skin) * np.float32([1.08, 0.66, 0.58]), 0, 1)
    c.over(warm, blur(union(*[ell(fx + g * 0.52 * r, y + 0.30 * r, 0.20 * r, 0.15 * r) for g in (-1, 1)]), 0.10 * r) * hm * 0.55)
    w = max(0.0075, 0.13 * r)
    if mood == 'laugh':                              # eyes closed with joy, mouth wide open
        for g in (-1, 1):
            c.over(dk, arc(fx + g * 0.38 * r, y + 0.02 * r, 0.19 * r, 0.20 * r, 200, 340, w) * 0.95)
        m = KP.curve_m([(fx + a * r, y + b * r) for a, b in ((-0.42, 0.33), (0, 0.38), (0.42, 0.33), (0.34, 0.62), (0, 0.80), (-0.34, 0.62))])
        c.over('#7c1a1e', m)
        c.over('#ffffff', m * (YN < y + 0.50 * r) * 0.95)
        c.over('#e2686a', ell(fx, y + 0.76 * r, 0.20 * r, 0.12 * r) * m)
    else:
        for g in (-1, 1):
            c.over('#1c1210', ell(fx + g * 0.36 * r, y + 0.03 * r, max(0.006, 0.11 * r), max(0.007, 0.14 * r)))
        if mood == 'smile':
            c.over(dk, arc(fx, y + 0.34 * r, 0.32 * r, 0.24 * r, 20, 160, w) * 0.9)
        else:
            c.over(dk, line([(fx - 0.2 * r, y + 0.52 * r), (fx + 0.2 * r, y + 0.52 * r)], w * 0.9) * 0.8)
    if style != 'bald':
        fr = KP.curve_m(Q([(-1.04, 0.10), (-1.02, -0.55), (-0.55, -1.10), (0.05, -1.22), (0.60, -1.08), (1.02, -0.52), (1.04, 0.10), (0.84, -0.28), (0.52, -0.52), (0.10, -0.42), (-0.30, -0.62), (-0.62, -0.42), (-0.84, -0.20)]))
        c.shape(fr, hair, bevel=0.22 * r, gloss=0.35, shadow=0.05, outline=0.4, ow=ow * 0.8)
    return hm


def lit_ball(cv, x, y, r, col, spec=0.6, amb=0.16, sh=0.2, ol=0.55, ow=0.008):
    cv.shape(ell(x, y, r), sph(col, x, y, r, (-0.55, -0.62), amb, spec, 18), bevel=0, shadow=sh, outline=ol, grad=0, ow=ow)


# ================================================================================================= batch 1
@reg
def fb8_freefall_concourse():
    """four laughing people tumble round a floating drink in a round, padded, lantern-lit hall"""
    cv = Canvas(7325)
    cx, cy = 0.5, 0.5
    cv.fill(rgrad(cx, cy, 0.60, '#e07ac0', '#4a1a6e', 0.85))
    for r0, r1, n, off, c0, c1 in ((0.50, 0.80, 16, 0, '#74308e', '#5a2474'), (0.350, 0.49, 16, 11.25, '#9a44aa', '#84389a')):       # padded wall, looking along the axis
        for i in range(n):
            a0 = off + i * 360.0 / n
            cv.shape(sector(cx, cy, r0 + 0.004, r1 - 0.004, a0 + 0.7, a0 + 360.0 / n - 0.7), c0 if i % 2 else c1, bevel=0.035, gloss=0.35, shadow=0, outline=0.45, ow=0.006)
    cv.glow(ell(cx, cy, 0.14), '#ffe0a0', 0.12, 0.55)
    cord = ring(cx, cy, 0.352, 0.352, 0.011)
    cv.over('#ffe29a', cord)

    def lantern(x, y, r, col, ang):
        def f(c):
            for q in (-1, 1):
                c.shape(rrect(0.5 - 0.40 * r, 0.5 + q * 0.90 * r - 0.15 * r, 0.5 + 0.40 * r, 0.5 + q * 0.90 * r + 0.15 * r, 0.05 * r), '#4a2016', bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.006)
            m = ell(0.5, 0.5, r * 1.08, r * 0.90)
            c.shape(m, rgrad(0.5, 0.5, r * 1.12, lighten(col, 0.62), col, 1.1), bevel=0.012, gloss=0.15, shadow=0.15, outline=0.6, ow=0.007, grad=0)
            for t in (-0.52, -0.18, 0.18, 0.52):
                c.mul(line([(0.5 - r * 1.1, 0.5 + t * r), (0.5 + r * 1.1, 0.5 + t * r)], 0.007) * m, 0.34)
            c.over('#ffd86a', line([(0.5, 0.5 + 1.05 * r), (0.5, 0.5 + 1.5 * r)], 0.015))
        cv.glow(ell(x, y, r), col, 0.05, 0.6)
        sprite(cv, f, ang, (x, y))
    lantern(0.500, 0.150, 0.074, '#ff3a22', 0)
    lantern(0.148, 0.500, 0.072, '#ffb400', -14)
    lantern(0.852, 0.500, 0.072, '#22b04a', 14)
    lantern(0.500, 0.858, 0.072, '#1f8cf0', 180)

    def guest(at, ang, P, top, legc, skin, hair, style, s=0.45, flip=False, d=0.0):
        def f(c):
            J = acro(P, s)
            KP.fig(c, J, s, top, legc=legc, skin=skin, feet='#fff4e0', head=False, tw=0.25, aw=0.092, lw=0.118, bk=0.12)
            toon_head(c, J['h'][0], J['h'][1], 0.135 * s, skin, hair, style, 'laugh', d)
        sprite(cv, f, ang, at, flip=flip)
    star_ = {'h': (0, -0.38), 'n': (0, -0.23), 'p': (0, 0.07), 'a1s': (0.09, -0.19), 'a2s': (-0.09, -0.19), 'a1': [(0.25, -0.22), (0.38, -0.10)], 'a2': [(-0.25, -0.16), (-0.36, -0.30)],
             'l1': [(0.17, 0.22), (0.24, 0.43)], 'l2': [(-0.15, 0.25), (-0.19, 0.46)], 'l2d': -1}
    sit = {'h': (0.0, -0.38), 'n': (0, -0.23), 'p': (0.0, 0.08), 'a1s': (0.09, -0.19), 'a2s': (-0.09, -0.19), 'a1': [(0.26, -0.24), (0.33, -0.40)], 'a2': [(-0.24, -0.10), (-0.36, 0.02)],
           'l1': [(0.24, 0.10), (0.18, 0.34)], 'l2': [(-0.20, 0.17), (-0.06, 0.36)], 'l2d': -1}
    dive = {'h': (0.0, -0.37), 'n': (0, -0.22), 'p': (0.0, 0.10), 'a1s': (0.09, -0.18), 'a2s': (-0.09, -0.18), 'a1': [(0.23, -0.30), (0.17, -0.50)], 'a2': [(-0.24, -0.12), (-0.36, -0.22)],
            'l1': [(0.10, 0.30), (0.07, 0.52)], 'l2': [(-0.17, 0.25), (-0.05, 0.43)], 'l2d': -1}
    kick = {'h': (0.0, -0.38), 'n': (0, -0.22), 'p': (0.02, 0.08), 'a1s': (0.09, -0.18), 'a2s': (-0.09, -0.18), 'a1': [(0.25, -0.12), (0.36, -0.22)], 'a2': [(-0.23, -0.24), (-0.30, -0.42)],
            'l1': [(0.24, 0.10), (0.36, 0.28)], 'l2': [(0.00, 0.31), (0.10, 0.50)]}
    guest((0.275, 0.268), -141, star_, '#ffd21e', '#f0602a', '#e8b88e', '#7a3a1a', 'short')
    guest((0.735, 0.272), 137, sit, '#ff4478', '#8ad83a', '#8a5434', '#2a1712', 'afro')
    guest((0.268, 0.735), -44, kick, '#18c0cc', '#f6f0ff', '#d89a70', '#2a1a14', 'buns')
    guest((0.738, 0.738), 45, dive, '#a4ea3a', '#3a62e8', '#f0c8a4', '#e0902a', 'long')
    # --- the drink that floats free, with a straw
    x, y = 0.500, 0.500
    cv.glow(ell(x, y, 0.055), '#ffb040', 0.05, 0.8)
    cv.shape(line([(x + 0.005, y + 0.01), (x + 0.032, y - 0.115)], 0.018), '#ffffff', bevel=0.006, gloss=0.4, shadow=0.1, outline=0.5, ow=0.006)
    cv.over('#e8304a', line([(x + 0.0220, y - 0.069), (x + 0.0255, y - 0.085)], 0.018, round_caps=False))
    cv.shape(lumpy(x, y, 0.056, 5, k=0.07), rgrad(x - 0.02, y - 0.02, 0.080, '#ffd45a', '#f0661a', 1.2), bevel=0.025, gloss=0.9, shadow=0.2, outline=0.6, ow=0.007)
    cv.over('#ffffff', ell(x - 0.022, y - 0.022, 0.014, 0.010) * 0.9)
    for a, b, r in ((-0.075, 0.050, 0.013), (0.075, 0.040, 0.012), (0.010, 0.085, 0.015)):
        cv.shape(ell(x + a, y + b, r), '#ff9a2a', bevel=r * 0.6, gloss=0.9, shadow=0.1, outline=0.5, ow=0.005)
    return fin(cv, 'steel')


def brass_u(u):
    """Polished brass across a round body: u = -1 (left edge) .. 1 (right edge)."""
    return ramp(u, [(-1.0, '#8a5612'), (-0.80, '#c98a22'), (-0.46, '#fff2b4'), (-0.22, '#f6c44a'), (0.22, '#b8741a'), (0.62, '#5e3208'), (0.84, '#7a4610'), (1.0, '#d89a3a')])


@reg
def fb8_geosync_exchange():
    """the trading bell in the round window; behind it the full Earth, to which three thin beams reach down"""
    cv = Canvas(7326)
    wx, wy, wr = 0.5, 0.515, 0.405
    cv.fill(vgrad('#33415e', '#141b2e'))
    for x in (0.10, 0.90):
        cv.shape(rrect(x - 0.12, -0.05, x + 0.12, 1.05, 0.02), '#28344e', bevel=0.02, gloss=0.3, shadow=0.2, outline=0.4)
    win = ell(wx, wy, wr)

    def view():
        K.space(cv, '#0c1c4c', neb='#1c3f9a', nstars=70)
        earth(cv, 0.5, 0.655, 0.300, 141, light=(-0.28, -0.42))
        cv.add('#6ab8ff', ell(0.5, 0.655, 0.300) * 0.10)
    clip_draw(cv, win, view)
    cv.mul(win * np.clip(1 - blur(win, 0.03), 0, 1) * 2.0, 0.6)
    cv.shape(ring(wx, wy, wr + 0.012, wr + 0.012, 0.058), agrad('#f4cf74', '#8a5616', 60), bevel=0.024, gloss=0.8, shadow=0.4, outline=0.6)
    for i in range(12):
        p = pol(wx, wy, wr + 0.012, 15 + i * 30)
        cv.shape(ell(p[0], p[1], 0.012), '#ffe9a8', bevel=0.006, gloss=0.8, shadow=0.1, outline=0.5, ow=0.005)
    # --- beams from the bell down to three trading cities
    for p, x, y in (((0.440, 0.560), 0.292, 0.725), ((0.500, 0.590), 0.500, 0.868), ((0.560, 0.560), 0.708, 0.725)):
        beam(cv, [p, (x, y)], '#ffd04a', 0.015, glow=0.024)
        cv.glow(ell(x, y, 0.020), '#ffe08a', 0.032, 1.3)
        cv.shape(star(x, y, 0.034, 8, 0.45, 0.2), '#fff6d0', bevel=0, shadow=0, outline=0.3, ow=0.006, grad=0)
    for g in (0, 180):                                                        # it rings
        for r in (0.232, 0.276):
            q = arc(0.5, 0.470, r, r, g - 19, g + 19, 0.0135)
            cv.glow(q, '#ffc84a', 0.012, 0.6)
            cv.over('#ffe9a8', q * 0.95)
    # --- the bell
    H, top = 0.40, 0.150
    prof = [(0.0, 0.10), (0.03, 0.155), (0.10, 0.195), (0.25, 0.215), (0.45, 0.238), (0.62, 0.275), (0.76, 0.335), (0.87, 0.405), (0.93, 0.432), (0.975, 0.430), (1.0, 0.405)]
    hw = np.interp((YN - top) / H, [q[0] for q in prof], [q[1] for q in prof]) * H
    body = poly([(0.5 - w * H, top + t * H) for t, w in prof] + [(0.5 + w * H, top + t * H) for t, w in prof[::-1]])
    body = union(body, ell(0.5, top + 0.02 * H, 0.13 * H, 0.05 * H))
    cv.shape(union(rect(0.33, 0.055, 0.67, 0.105), rect(0.478, 0.09, 0.522, top + 0.02)), '#6e4a34', bevel=0.014, gloss=0.5, shadow=0.35, outline=0.6)       # headstock
    cv.shape(ell(0.5, top + 1.00 * H, 0.043, 0.046), '#6a3c10', bevel=0.02, gloss=0.8, shadow=0.2, outline=0.6)                         # clapper
    cv.shape(body, brass_u((XN - 0.5) / hw), bevel=0.016, gloss=0.35, shadow=0.45, outline=0.75, grad=0.10)
    for t, w in ((0.14, 0.014), (0.205, 0.008), (0.70, 0.010), (0.905, 0.012)):
        a = float(np.interp(t, [q[0] for q in prof], [q[1] for q in prof])) * H
        g = arc(0.5, top + t * H - 0.10 * a, a, 0.16 * a, 5, 175, w)
        cv.mul(g * body, 0.55)
        cv.add('#fff0b0', shift(g, 0, 0.009) * body * 0.45)
    cv.add('#ffffff', blur(KP.tube([(0.445, 0.225), (0.432, 0.33), (0.402, 0.44)], [0.006, 0.016, 0.008]), 0.004) * 0.85)
    cv.shape(ring(0.5, 0.125, 0.030, 0.034, 0.018), '#e8b24a', bevel=0.007, gloss=0.8, shadow=0.2, outline=0.5)
    return fin(cv, 'steel')


@reg
def fb8_habitat_ring():
    """a white wheel in space; a brand-new yellow bay slides into the gap of its rim, pushed by two little tugs"""
    cv = Canvas(7327)
    K.space(cv, '#0a0f22', neb='#1b2c66', nstars=80)
    cx, cy, r0, r1, am, hg = 0.440, 0.560, 0.232, 0.345, -42.0, 25.0
    cv.glow(ell(cx, cy, 0.33), '#3f62c8', 0.10, 0.28)
    for i in range(5):                                                        # spokes; the first one waits in the gap
        a = am + 72 * i
        cv.shape(line([pol(cx, cy, 0.04, a), pol(cx, cy, 0.245 if i else 0.262, a)], 0.036), '#a9b4c2', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    a0, a1 = am + hg, am + 360 - hg
    cv.shape(sector(cx, cy, r0, r1, a0, a1), '#f4f6f8', bevel=0.048, gloss=0.75, shadow=0.45, outline=0.7)
    n = 9
    for i in range(1, n):
        a = a0 + (a1 - a0) * i / n
        cv.mul(line([pol(cx, cy, r0 + 0.004, a), pol(cx, cy, r1 - 0.004, a)], 0.009, round_caps=False), 0.42)
    for i in range(n):                                                        # lit windows
        for t in (0.30, 0.70):
            p = pol(cx, cy, 0.5 * (r0 + r1), a0 + (a1 - a0) * (i + t) / n)
            cv.over('#22314a', ell(p[0], p[1], 0.018))
            cv.over('#ffcf62', ell(p[0], p[1], 0.013))
    for a in (a0, a1):                                                        # open ends of the rim
        cv.over('#1a2436', line([pol(cx, cy, r0 + 0.014, a), pol(cx, cy, r1 - 0.014, a)], 0.017, round_caps=False))
    lit_ball(cv, cx, cy, 0.082, '#e8edf3')
    cv.shape(ell(cx, cy, 0.040), '#33415a', bevel=0.012, depth=-1, gloss=0.3, shadow=0, outline=0.5)
    cv.over('#ffcf62', ell(cx, cy, 0.018))
    # --- the new bay
    ox, oy = pol(0, 0, 0.092, am)
    for a in (am - hg + 2.5, am + hg - 2.5):                                  # its path, a dashed line at both ends
        for t in (0.012, 0.045, 0.078):
            p = pol(cx, cy, r1 + 0.003, a)
            q = pol(0, 0, t, am)
            q2 = pol(0, 0, t + 0.017, am)
            cv.over('#ffffff', line([(p[0] + q[0], p[1] + q[1]), (p[0] + q2[0], p[1] + q2[1])], 0.012) * 0.0)
    bay = sector(cx + ox, cy + oy, r0, r1, am - hg + 2.5, am + hg - 2.5)
    cv.glow(bay, '#ffc21e', 0.035, 0.45)
    cv.shape(bay, agrad('#ffe25a', '#f0a000', 60), bevel=0.046, gloss=0.85, shadow=0.4, outline=0.75)
    for t in (-0.5, 0.0, 0.5):
        p = pol(cx + ox, cy + oy, 0.5 * (r0 + r1), am + t * hg)
        cv.over('#6a4200', ell(p[0], p[1], 0.018))
        cv.over('#fffbe0', ell(p[0], p[1], 0.013))
    for t in (-0.60, 0.60):                                                   # tugs push it home
        a = am + t * hg
        p, q = pol(cx + ox, cy + oy, r1 + 0.006, a), pol(cx + ox, cy + oy, r1 + 0.052, a)
        flare(cv, q[0], q[1], a, 0.10, 0.018, '#4aa8ff')
        cv.shape(line([p, q], 0.040, round_caps=False), '#dfe6ee', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.65)
    return fin(cv, 'steel')


@reg
def fb8_outbound_quay():
    """a long pier with two rows of lamps; from its end a slender ship points at a small, far Saturn; two people wave"""
    cv = Canvas(7328)
    K.space(cv, '#13245e', neb='#2a55c0', nstars=80, neb2='#5a2f8a')
    vx, vy, h = 0.400, 0.375, 0.93
    g = lambda X_, Z_: (vx + X_ / Z_, vy + h / Z_)
    XL, XR, Z0, Z1 = -0.52, 0.47, 1.35, 6.6
    K.planet(cv, 0.830, 0.165, 0.050, 'saturn', tilt=-20)
    cv.glow(ell(0.835, 0.165, 0.05), '#ffd98a', 0.05, 0.35)
    # --- pier: shadow side, deck with planks
    e0, e1 = g(XR, Z0), g(XR, Z1)
    cv.shape(poly([e0, e1, (e1[0], e1[1] + 0.02), (e0[0], e0[1] + 0.12)]), '#1a2440', bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
    deck = poly([g(XL, Z0), e0, e1, g(XL, Z1)])
    cv.shape(deck, vgrad('#8d7684', '#4e4058', vy + 0.1, 1.0), bevel=0.010, gloss=0.2, shadow=0.3, outline=0.6)
    Z = Z0
    while Z < Z1:
        cv.mul(line([g(XL, Z), g(XR, Z)], max(0.004, 0.018 / Z)), 0.45)
        Z *= 1.125
    for X_ in (XL, XR):
        cv.over('#d8c4cc', line([g(X_, Z0), g(X_, Z1)], 0.011) * 0.85)
    Zs = (1.62, 2.12, 2.85, 3.95, 5.6)
    for q in Zs:                                                              # light on the planks
        for X_ in (XL, XR):
            x, y = g(X_, q)
            cv.add('#ffb45a', blur(ell(x + (0.12 if X_ == XL else -0.12) / q, y, 0.24 / q, 0.10 / q), 0.06 / q) * deck * 0.85)
    # --- the ship on its cradle at the end
    cv.shape(ell(0.432, 0.522, 0.100, 0.030), '#a4a9bc', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    a0 = math.atan2(0.272, 0.330)
    ca, sa = math.cos(a0), math.sin(a0)
    ax = lambda t, q: (0.430 + 0.415 * t * ca + q * sa, 0.500 - 0.415 * t * sa + q * ca)      # along the ship, across it
    flare(cv, *ax(-0.02, 0), 180 - math.degrees(a0), 0.10, 0.022, '#58b8ff', strength=0.8)
    for q in (-1, 1):
        cv.shape(poly([ax(0.27, q * 0.024), ax(0.04, q * 0.078), ax(-0.06, q * 0.074), ax(0.02, q * 0.014)]), '#d2483a', bevel=0.010, gloss=0.4, shadow=0.2, outline=0.65)
    hull = KP.tube([ax(0.0, 0), ax(0.16, 0), ax(0.45, 0), ax(0.75, 0), ax(1.0, 0)], [0.050, 0.074, 0.076, 0.046, 0.005])
    cv.shape(hull, '#f6f8fb', bevel=0.028, gloss=0.8, shadow=0.35, outline=0.7)
    cv.over('#d2483a', KP.tube([ax(0.64, 0), ax(0.70, 0)], [0.066, 0.056], 0) * hull * 0.95)
    for t in (0.20, 0.31, 0.42, 0.53):
        cv.over('#20407a', ell(*ax(t, 0.002), 0.0125))
    # --- lamps, far ones first
    for q in Zs[::-1]:
        for X_ in (XL, XR):
            x, y = g(X_, q)
            H_ = 0.50 / q
            cv.shape(line([(x, y), (x, y - H_)], max(0.009, 0.026 / q)), '#39415c', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.5, ow=0.006)
            r = max(0.012, 0.062 / q)
            cv.glow(ell(x, y - H_, r), '#ffb040', 0.05 / q + 0.012, 0.95)
            cv.over(rgrad(x, y - H_, r, '#fffbe6', '#ffc85a', 1.4), ell(x, y - H_, r))
    # --- two who stay behind
    bx, by = 0.290, 0.905
    KP.street(cv, bx, by, 0.265, '#c23b3b', hat='hair', hairc='#3a2014', skin='#d8a078')
    KP.street(cv, bx + 0.118, by, 0.185, '#e8b42e', hat='hair', hairc='#1e1410', skin='#a87048')
    cv.shape(ell(bx + 0.074, by - 0.302, 0.014, 0.017), '#d8a078', bevel=0.005, shadow=0, outline=0.5, ow=0.005)
    cv.shape(KP.tube([(bx + 0.032, by - 0.180), (bx + 0.074, by - 0.225), (bx + 0.072, by - 0.290)], [0.027, 0.023, 0.018]), '#c23b3b', bevel=0.008, gloss=0.15, shadow=0.1, outline=0.5, ow=0.006)
    return fin(cv, 'steel')


@reg
def fb8_magnetic_berth():
    """a ship hangs in three superconducting hoops, the field winds round it like a spring"""
    cv = Canvas(7329)
    cv.fill(rgrad(0.5, 0.5, 0.72, '#1c55c8', '#02040c', 0.75))
    n = noise(cv.rng, 5, 3)
    cv.mul((n - 0.4).clip(0, 1), 0.6)
    K.stars(cv, 36)
    A = 13.0
    f = T(0.5, 0.505, A)
    us = (-0.255, 0.0, 0.255)
    rx, ry = 0.072, 0.300

    def hoop(u, a0, a1, w):
        return line([f(u + rx * math.cos(math.radians(t)), ry * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 30)], w)

    def spring(front):
        L, cur, N = [], [], 420
        for i in range(N + 1):
            u = -0.47 + 0.94 * i / N
            ph = 2 * math.pi * (u + 0.47) / 0.94 * 6.0
            R_ = 0.175 + 0.105 * abs(u / 0.47) ** 2.4
            if (math.cos(ph) > -0.05) == front:
                cur.append(f(u + 0.036 * math.cos(ph), R_ * math.sin(ph)))
            elif cur:
                L.append(cur)
                cur = []
        if cur:
            L.append(cur)
        return union(*[line(q, 0.0135) for q in L if len(q) > 2])
    for u in us:                                                              # far halves
        cv.shape(hoop(u, -90, 90, 0.052), '#2c4674', bevel=0.018, gloss=0.3, shadow=0, outline=0.6)
        cv.over('#3f8cff', hoop(u, -90, 90, 0.011) * 0.8)
    b = spring(False)
    cv.glow(b, '#1f7aff', 0.018, 0.8)
    cv.over('#3f9aff', b * 0.95)
    # --- the ship
    eng = lpoly(f, [(-0.330, -0.030), (-0.385, -0.058), (-0.385, 0.058), (-0.330, 0.030)])
    cv.shape(eng, '#56606e', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.7)
    for q in (-1, 1):
        cv.shape(lpoly(f, [(-0.20, q * 0.05), (-0.30, q * 0.140), (-0.355, q * 0.140), (-0.325, q * 0.04)]), '#e0602a', bevel=0.010, gloss=0.5, shadow=0.2, outline=0.65)
    hull = KP.curve_m([f(-0.340, -0.056), f(-0.20, -0.086), f(0.05, -0.088), f(0.20, -0.068), f(0.31, -0.031), f(0.360, 0.0), f(0.31, 0.031), f(0.20, 0.068), f(0.05, 0.088), f(-0.20, 0.086), f(-0.340, 0.056)])
    cv.shape(hull, '#f3f6fa', bevel=0.05, gloss=0.9, shadow=0.35, outline=0.75)
    lu, lv = local(0.5, 0.505, A)
    cv.over('#e0602a', hull * smooth(-0.150, -0.144, lu) * smooth(-0.106, -0.112, lu) * 0.95)
    cv.shape(KP.curve_m([f(0.175, -0.044), f(0.255, -0.028), f(0.285, -0.004), f(0.22, 0.004), f(0.17, -0.004)]), '#16294a', bevel=0.010, gloss=0.9, shadow=0, outline=0.4)
    for u in (-0.055, 0.02, 0.095):
        cv.shape(lell(f, u, 0.0, 0.023, 0.023), '#1d355c', bevel=0.008, gloss=0.9, shadow=0, outline=0.45, ow=0.006)
    # --- near halves
    b = spring(True)
    cv.glow(b, '#38a0ff', 0.022, 1.0)
    cv.over('#b4e8ff', b)
    for u in us:
        cv.shape(hoop(u, 90, 270, 0.056), '#9fb4d0', bevel=0.022, gloss=0.8, shadow=0.35, outline=0.7)
        q = hoop(u, 90, 270, 0.013)
        cv.glow(q, '#4ab4ff', 0.022, 0.9)
        cv.over('#dff6ff', q)
    return fin(cv, 'steel')


@reg
def fb8_debris_sentinel():
    """the Earth inside a fine shell of glowing sensors; one flashes red where a splinter strikes"""
    cv = Canvas(7330)
    K.space(cv, '#081330', neb='#123a6a', nstars=40)
    cx, cy, r, R_ = 0.460, 0.555, 0.262, 0.372
    hx, hy = pol(cx, cy, R_ * 0.95, -46)
    N, pts = 140, []
    for i in range(N):                                                        # even points on a sphere
        z = 1 - 2 * (i + 0.5) / N
        a = i * 2.399963
        q = math.sqrt(1 - z * z)
        X_, Y_, Z_ = q * math.cos(a), z, q * math.sin(a)
        t = 0.42                                                              # tip it a little towards us
        Y_, Z_ = Y_ * math.cos(t) - Z_ * math.sin(t), Y_ * math.sin(t) + Z_ * math.cos(t)
        pts.append((cx + R_ * X_, cy + R_ * Y_, Z_, (X_, Y_, Z_)))

    def net(front):
        m, d = [Z()], [Z()]
        for i, p in enumerate(pts):
            if (p[2] > 0) != front:
                continue
            near = sorted((j for j in range(N) if j != i and (pts[j][2] > 0) == front), key=lambda j: sum((a - b) ** 2 for a, b in zip(pts[j][3], p[3])))[:3]
            for j in near:
                if j > i or i not in near:
                    m.append(line([p[:2], pts[j][:2]], 0.0055))
            d.append(ell(p[0], p[1], 0.0130 if front else 0.0085))
        return union(*m), union(*d)
    cv.glow(ring(cx, cy, R_, R_, 0.012), '#2affa0', 0.03, 0.45)
    m, d = net(False)
    cv.add('#1f8a6a', m * 0.45)
    cv.add('#38c890', d * 0.75)
    earth(cv, cx, cy, r, 105)
    m, d = net(True)
    cv.add('#2fe0a0', m * 0.40)
    cv.glow(d, '#28ff9a', 0.012, 0.8)
    cv.over('#d8ffe8', d)
    # --- the hit
    sx, sy = 0.945, 0.055
    q = lambda t, o=0.0: (hx + (sx - hx) * t + o * 0.70, hy + (sy - hy) * t + o * 0.72)
    cv.add('#ff3a1a', blur(KP.tube([q(0), q(0.5), q(1.0)], [0.075, 0.045, 0.012]), 0.008) * 0.8)                                    # the splinter's track burns out behind it
    cv.add('#ffd8a0', KP.tube([q(0), q(0.5), q(0.95)], [0.030, 0.017, 0.004]))
    cv.glow(ell(hx, hy, 0.05), '#ff2a1a', 0.06, 1.3)
    cv.over('#ff3b22', star(hx, hy, 0.118, 9, 0.42, 0.25))
    cv.over('#ffd24a', star(hx, hy, 0.074, 9, 0.45, 0.6))
    cv.over('#ffffff', ell(hx, hy, 0.028))
    for a, L, s in ((-100, 0.165, 0.019), (6, 0.160, 0.017), (-72, 0.205, 0.013), (-14, 0.215, 0.012)):                              # bits that fly off
        p = pol(hx, hy, L, a)
        cv.shape(regpoly(p[0], p[1], s, 4, a * 0.03), '#d2d8e0', bevel=0.006, gloss=0.7, shadow=0, outline=0.7, ow=0.007)
    return fin(cv, 'steel')


def lattice_m(p0, p1, w0, w1, n, t):
    """Tapering lattice girder from p0 (width w0) to p1 (width w1): two rails, rungs and zig-zag."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    q = lambda s, g: (p0[0] + dx * s + nx * g * 0.5 * (w0 + (w1 - w0) * s), p0[1] + dy * s + ny * g * 0.5 * (w0 + (w1 - w0) * s))
    ms = [line([q(0, -1), q(1, -1)], t * 1.15), line([q(0, 1), q(1, 1)], t * 1.15)]
    for i in range(n):
        g = -1 if i % 2 else 1
        ms.append(line([q(i / n, g), q((i + 1) / n, -g)], t * 0.85))
        ms.append(line([q((i + 1) / n, -1), q((i + 1) / n, 1)], t * 0.85))
    return union(*ms)


@reg
def fb8_truss_yard():
    """a white lattice tree grows out of a cable drum; three little green crawlers build it"""
    cv = Canvas(7331)
    cv.fill(rgrad(0.5, 0.42, 0.78, '#154a44', '#020607', 0.9))
    K.stars(cv, 60)
    wh = '#f6f9fb'
    J = {'a': (0.500, 0.790), 'b': (0.495, 0.540), 'c': (0.505, 0.365), 'l1': (0.290, 0.430), 'l2': (0.165, 0.265), 'l3': (0.135, 0.500), 'r1': (0.710, 0.405), 'r2': (0.865, 0.480), 'r3': (0.840, 0.215),
         't1': (0.385, 0.175), 't2': (0.610, 0.150)}

    def leaf(x, y, a, L):
        t = math.radians(a)
        dx, dy = math.cos(t), -math.sin(t)
        m = KP.curve_m([(x, y), (x + L * (0.35 * dx - 0.30 * dy), y + L * (0.35 * dy + 0.30 * dx)), (x + L * (0.75 * dx - 0.16 * dy), y + L * (0.75 * dy + 0.16 * dx)), (x + L * dx, y + L * dy),
                        (x + L * (0.75 * dx + 0.16 * dy), y + L * (0.75 * dy - 0.16 * dx)), (x + L * (0.35 * dx + 0.30 * dy), y + L * (0.35 * dy - 0.30 * dx))])
        cv.glow(m, '#38ff7a', 0.018, 0.45)
        cv.shape(m, agrad('#b0ff8a', '#1b9c3a', 60), bevel=0.012, gloss=0.6, shadow=0.2, outline=0.65)
        cv.mul(line([(x, y), (x + L * 0.85 * dx, y + L * 0.85 * dy)], 0.007) * m, 0.4)
    G = [('c', 't1', 0.046, 0.016, 5), ('c', 't2', 0.046, 0.016, 5), ('l1', 'l2', 0.042, 0.016, 4), ('l1', 'l3', 0.036, 0.016, 4), ('r1', 'r2', 0.036, 0.016, 4), ('r1', 'r3', 0.042, 0.016, 5),
         ('b', 'l1', 0.056, 0.044, 4), ('b', 'r1', 0.056, 0.044, 4), ('b', 'c', 0.070, 0.052, 3), ('a', 'b', 0.110, 0.074, 4)]
    for g in (-1, 1):                                                         # the cables that feed the trunk
        cv.shape(KP.tube([(0.500 + g * 0.150, 0.830), (0.500 + g * 0.115, 0.775), (0.500 + g * 0.060, 0.765), (0.500 + g * 0.052, 0.700)], [0.017] * 4, 0.25), '#cfd9e0', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6, ow=0.008)
    for a, b, w0, w1, n in G:
        cv.shape(lattice_m(J[a], J[b], w0, w1, n, 0.0135), wh, bevel=0.005, gloss=0.4, shadow=0.35, outline=0.6, ow=0.008)
    for k_ in ('b', 'c', 'l1', 'r1'):
        lit_ball(cv, J[k_][0], J[k_][1], 0.026, '#eef3f6', sh=0.2)
    for k_, a in (('l2', 128), ('l3', 200), ('r2', -26), ('r3', 55), ('t1', 118), ('t2', 60)):                                      # growing tips: a pair of green leaves each
        leaf(*J[k_], a + 34, 0.092)
        leaf(*J[k_], a - 30, 0.092)
    # --- the cable drum
    y0, y1 = 0.785, 0.935
    ym = 0.5 * (y0 + y1)
    cv.shape(ell(0.715, ym, 0.040, 0.094), '#1d6a3c', bevel=0.014, gloss=0.4, shadow=0.35, outline=0.65)
    wd = rect(0.290, y0 + 0.014, 0.715, y1 - 0.014)
    cv.shape(wd, ramp(np.abs((YN - y0 - 0.045) / 0.10), [(0, '#ffffff'), (1.0, '#7f8c9a')]), bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
    for i in range(1, 15):
        x = 0.290 + 0.425 * i / 15
        cv.mul(line([(x, y0 + 0.014), (x + 0.010, y1 - 0.014)], 0.008) * wd, 0.42)
    cv.shape(ell(0.290, ym, 0.046, 0.096), agrad('#4ad07a', '#157038', 60), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.7)
    cv.shape(ell(0.290, ym, 0.017, 0.034), '#0b2a18', bevel=0.008, depth=-1, gloss=0.3, shadow=0, outline=0.5)

    def bot(x, y, ang, s, flip=False):
        def f(c):
            for u in (-0.80, -0.28, 0.28, 0.80):                              # legs grip the girder below it
                c.shape(KP.tube([(0.5 + 0.55 * u * s, 0.5 + 0.1 * s), (0.5 + 1.15 * u * s, 0.5 + 0.55 * s), (0.5 + 0.95 * u * s, 0.5 + 1.05 * s)], [0.018, 0.015, 0.012]), '#dfe7ea', bevel=0.005, gloss=0.4, shadow=0, outline=0.65, ow=0.007)
            c.shape(KP.curve_m([(0.5 - 1.0 * s, 0.5 + 0.22 * s), (0.5 - 0.80 * s, 0.5 - 0.62 * s), (0.5, 0.5 - 0.95 * s), (0.5 + 0.80 * s, 0.5 - 0.62 * s), (0.5 + 1.0 * s, 0.5 + 0.22 * s), (0.5, 0.5 + 0.45 * s)]),
                    agrad('#a4f07a', '#1d9a3a', 60), bevel=0.022, gloss=0.8, shadow=0.25, outline=0.75)
            for u in (0.10, 0.66):
                c.shape(ell(0.5 + u * s, 0.5 - 0.20 * s, 0.28 * s, 0.32 * s), '#ffffff', bevel=0.005, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
                c.over('#0c1a12', ell(0.5 + (u + 0.08) * s, 0.5 - 0.20 * s, 0.14 * s, 0.18 * s))
        sprite(cv, f, ang, (x, y), flip=flip)
    bot(0.610, 0.660, -92, 0.062, flip=True)
    bot(0.285, 0.300, -52, 0.056, flip=True)
    bot(0.718, 0.268, 53, 0.056)
    return fin(cv, 'steel')


@reg
def fb8_radiator_farm():
    """a hot pipe carries rows of tall fins: cherry red at the pipe, black at the tips; the Sun stands edge-on"""
    cv = Canvas(7332)
    cv.fill(vgrad('#26305a', '#0c1022'))
    K.stars(cv, 60)
    sx, sy = 0.845, 0.160
    cv.glow(ell(sx, sy, 0.05), '#ffb868', 0.12, 1.0)
    K.rays(cv, sx, sy, '#ffe0a8', n=14, strength=0.45, length=0.55)
    cv.over(rgrad(sx, sy, 0.055, '#ffffff', '#ffe08a', 1.6), ell(sx, sy, 0.052))
    y_ = lambda x: 0.640 - 0.115 * x                                           # the pipe
    n = 9
    x, w = -0.03, 0.128
    fins = []
    for i in range(n):
        fins.append((x, w))
        x += w * 1.02
        w *= 0.93
    hot = [(0.0, '#ffe08a'), (0.08, '#ff7a2a'), (0.24, '#e0201c'), (0.50, '#7c0c12'), (0.78, '#240507'), (1.0, '#090304')]
    for i in range(n - 1, -1, -1):
        x, w = fins[i]
        k_ = w / 0.128
        L = 0.455 * k_
        xa, xb, sk = x, x + w * 0.66, 0.050 * k_
        for g in (-1, 1):
            ya, yb = y_(xa), y_(xb)
            m = poly([(xa, ya), (xb, yb), (xb + sk * -g, yb + g * L), (xa + sk * -g, ya + g * L)])
            d = np.clip(g * (YN - y_(XN)) / L, 0, 1)
            cv.shape(m, ramp(d, hot), bevel=0.010, gloss=0.25, shadow=0.35, outline=0.8, grad=0)
            rim = line([(xb, yb), (xb + sk * -g, yb + g * L)], 0.0115)        # the edge towards the Sun
            tip = line([(xa + sk * -g, ya + g * L), (xb + sk * -g, yb + g * L)], 0.0085)
            cv.over('#ffd9a0', rim * (0.95 if g < 0 else 0.55))
            cv.over('#c8603a', tip * (0.9 if g < 0 else 0.6))
            for q in (0.33, 0.66):
                xm = xa + (xb - xa) * q
                cv.mul(line([(xm, y_(xm)), (xm + sk * -g, y_(xm) + g * L)], 0.006) * m, 0.45)
    pipe = KP.tube([(-0.10, y_(-0.10)), (1.10, y_(1.10))], [0.125, 0.060])
    cv.glow(pipe, '#ff5a1a', 0.05, 0.75)
    v = (YN - y_(XN)) / np.interp(XN, [-0.1, 1.1], [0.0625, 0.030])
    cv.shape(pipe, ramp(v, [(-1.0, '#c8401a'), (-0.45, '#fff6d0'), (0.05, '#ffc04a'), (0.6, '#e2561a'), (1.0, '#8a1c0c')]), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.75, grad=0)
    for x, w in fins:                                                         # clamps
        xm = x + w * 0.33
        t = float(np.interp(xm, [-0.1, 1.1], [0.078, 0.040]))
        cv.shape(poly([(xm - 0.15 * w, y_(xm) - t), (xm + 0.15 * w, y_(xm) - t), (xm + 0.15 * w, y_(xm) + t), (xm - 0.15 * w, y_(xm) + t)]), '#5a5f70', bevel=0.010, gloss=0.6, shadow=0.25, outline=0.65)
    return fin(cv, 'steel')


@reg
def fb8_morphic_refit_bay():
    """a ship of liquid chrome in the middle of changing: the needle bow is done, the stern is still a rippling drop"""
    cv = Canvas(7333)
    cv.fill(rgrad(0.55, 0.36, 0.80, '#4a92e0', '#0a1c44', 0.9))
    for x in (0.09, 0.295, 0.50, 0.705, 0.91):                                # lamps in the back wall
        m = rrect(x - 0.040, 0.075, x + 0.040, 0.50, 0.03)
        cv.shape(m, '#2a62ae', bevel=0.012, depth=-1, gloss=0.2, shadow=0, outline=0.4)
        cv.glow(rrect(x - 0.012, 0.115, x + 0.012, 0.46, 0.012), '#8cd0ff', 0.025, 0.6)
        cv.over('#bfe6ff', rrect(x - 0.011, 0.115, x + 0.011, 0.46, 0.011))
    cv.shape(rect(-0.3, 0.690, 1.3, 1.05), vgrad('#24589e', '#081636', 0.69, 1.0), bevel=0.006, gloss=0.2, shadow=0, outline=0.4)
    CH = [(-1.0, '#ffffff'), (-0.70, '#d8ecff'), (-0.36, '#7fb0e4'), (-0.10, '#27508e'), (0.02, '#081226'), (0.10, '#0c1c3a'), (0.16, '#f4fbff'), (0.38, '#b4d6f6'), (0.70, '#5a86bc'), (0.92, '#9cc8f4'), (1.0, '#e8f6ff')]
    # --- the pool of matrix it has come out of
    px, py, pa, pb = 0.335, 0.868, 0.265, 0.062
    r_ = np.hypot((XN - px) / pa, (YN - py) / pb)
    cv.shape(ell(px, py, pa, pb), ramp(np.sin(r_ * 15.0) * 0.8, CH), bevel=0.012, gloss=0.5, shadow=0.3, outline=0.7)
    # --- the ship in its own frame: u forward, v across
    ang, ox, oy = 21.0, 0.455, 0.465
    f = T(ox, oy, ang)
    lu, lv = local(ox, oy, ang)
    prof = [(-0.330, 0.0), (-0.322, 0.062), (-0.295, 0.120), (-0.245, 0.166), (-0.180, 0.186), (-0.110, 0.180), (-0.03, 0.153), (0.08, 0.113), (0.20, 0.076), (0.32, 0.043), (0.42, 0.018), (0.485, 0.0)]
    us = np.linspace(-0.330, 0.485, 120)
    rad = np.interp(us, [q[0] for q in prof], [q[1] for q in prof])
    rad = np.convolve(np.pad(rad, 4, 'edge'), np.ones(9) / 9, 'valid')
    rad[0] = rad[-1] = 0.0
    wt = lambda u: np.clip((0.06 - u) / 0.30, 0, 1)                           # how liquid it still is
    hull = poly([f(u, -r) for u, r in zip(us, rad)] + [f(u, r) for u, r in zip(us[::-1], rad[::-1])])
    for g in (-1, 1):                                                         # crisp swept wings, done already
        w = lpoly(f, [(0.190, g * 0.060), (0.000, g * 0.300), (-0.085, g * 0.305), (-0.020, g * 0.110)])
        cv.shape(w, agrad('#ffffff', '#5f86b4', 60) if g < 0 else agrad('#b8d0ec', '#24406e', 60), bevel=0.012, gloss=0.9, shadow=0.3, outline=0.75)
        cv.over('#ffb020', lpoly(f, [(0.000, g * 0.300), (-0.085, g * 0.305), (-0.078, g * 0.272), (0.024, g * 0.268)]) * w * 0.95)
    # a thread still runs from the belly to the pool
    dx, dy = f(-0.205, 0.120)
    th = KP.tube([(dx, dy), (dx + 0.004, dy + 0.105), (dx + 0.002, dy + 0.170), (dx - 0.002, 0.862)], [0.120, 0.044, 0.028, 0.075])
    cv.shape(th, ramp((XN - dx) / 0.030, CH), bevel=0.012, gloss=0.6, shadow=0.25, outline=0.7)
    R = np.interp(lu, us, rad)
    t = lv / np.maximum(R, 2e-3)
    w = wt(lu)
    wave = w * 0.46 * np.sin(2 * np.pi * (lu + 0.050 * t * t) / 0.098) * (1 - 0.45 * np.clip(np.abs(t), 0, 1))
    m = np.clip((blur(union(hull, th * (YN < dy + 0.10)), 0.008) - 0.40) * 6, 0, 1) * (lu < -0.10)
    m = np.clip(union(m.astype(np.float32), hull), 0, 1).astype(np.float32)
    cv.mul(blur(shift(m, 0.0, 0.33) * (YN > 0.70), 0.03), 0.35)
    cv.shape(m, ramp(np.clip(t + wave, -1, 1), CH), bevel=0.030, gloss=0.6, shadow=0.4, outline=0.8, grad=0)
    p = f(-0.215, -0.105)
    cv.over('#ffffff', blur(rot(ell(p[0], p[1], 0.050, 0.016), ang + 30, p[0], p[1]), 0.004) * 0.95)                                 # the wet highlight of the drop
    cv.shape(KP.curve_m([f(0.235, -0.052), f(0.315, -0.033), f(0.355, -0.012), f(0.275, -0.006), f(0.205, -0.020)]), '#ff9a1a', bevel=0.012, gloss=0.9, shadow=0, outline=0.65)
    for x, y, r in ((0.095, 0.505, 0.022), (0.118, 0.425, 0.014), (0.480, 0.795, 0.017), (0.532, 0.750, 0.011)):                     # loose drops
        cv.shape(ell(x, y, r, r * 1.1), ramp((YN - y) / (r * 1.1), CH), bevel=r * 0.5, gloss=0.7, shadow=0.2, outline=0.7, ow=0.007)
    return fin(cv, 'steel')


@reg
def fb8_neo_reclamation_dock():
    """a caught asteroid in a three-fingered clamp, three bins below it: ice, metal, rock"""
    cv = Canvas(7334)
    K.space(cv, '#0a1636', neb='#17408a', nstars=60)
    K.limb(cv, 'earth', y=0.545, r=0.95, cx=0.42)
    steel, st2 = '#c2ccd8', '#7f8c9c'

    def claw(pts, w, col):
        cv.shape(KP.tube(pts, w, bend=0.10), col, bevel=0.018, gloss=0.7, shadow=0.4, outline=0.7)
        for p in pts[1:-1]:
            cv.shape(ell(p[0], p[1], 0.024), '#f0a02a', bevel=0.010, gloss=0.6, shadow=0.1, outline=0.6)
    cv.shape(rect(0.470, -0.02, 0.530, 0.12), st2, bevel=0.018, gloss=0.5, shadow=0.3, outline=0.6)
    claw([(0.455, 0.120), (0.225, 0.200), (0.205, 0.390), (0.315, 0.500)], [0.062, 0.058, 0.050, 0.016], steel)
    claw([(0.545, 0.120), (0.775, 0.200), (0.795, 0.390), (0.685, 0.500)], [0.062, 0.058, 0.050, 0.016], steel)
    rm = rock(cv, 0.500, 0.350, 0.225, 21, '#b8aa9a', k=0.15, craters=0, sh=0.35, amb=0.34)
    n = noise(cv.rng, 12, 3)
    cv.mul((n - 0.45).clip(0, 1) * rm, 0.9)
    for x, y, r in ((0.41, 0.27, 0.042), (0.60, 0.42, 0.050), (0.43, 0.45, 0.032), (0.565, 0.225, 0.024), (0.345, 0.375, 0.022)):
        cv.shape(ell(x, y, r, r * 0.86), '#8d8074', bevel=r * 0.6, depth=-1.1, gloss=0, shadow=0, outline=0.15, ow=0.005)
    cv.add('#58a4ff', np.clip(rm - shift(rm, -0.008, -0.034), 0, 1) * 0.70)                                                        # Earthlight from below
    claw([(0.500, 0.105), (0.520, 0.205), (0.545, 0.330), (0.520, 0.440)], [0.070, 0.054, 0.044, 0.014], '#d6dfe9')
    cv.shape(rrect(0.405, 0.070, 0.595, 0.150, 0.03), '#98a5b5', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.7)
    # --- deck and bins
    cv.shape(rect(-0.3, 0.885, 1.3, 1.05), vgrad('#5b6878', '#28313e', 0.885, 1.0), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    B = 0.905

    def heap(kind, x):
        if kind == 'ice':
            for a, b, r in ((-0.062, 0.70, 0.052), (0.058, 0.70, 0.050), (0.0, 0.655, 0.056)):
                m = regpoly(x + a, b, r, 4, 0.55 + a * 8)
                cv.shape(m, agrad('#ffffff', '#6cc4f0', 50), bevel=0.014, gloss=0.9, shadow=0.2, outline=0.55)
                cv.add('#ffffff', regpoly(x + a - 0.006, b - 0.008, r * 0.5, 4, 0.55 + a * 8) * 0.35)
        elif kind == 'metal':
            for a, b in ((-0.055, 0.722), (0.055, 0.722), (0.0, 0.672)):
                cv.shape(poly([(x + a - 0.056, b + 0.026), (x + a - 0.036, b - 0.026), (x + a + 0.036, b - 0.026), (x + a + 0.056, b + 0.026)]), agrad('#ffeaa0', '#b8741c', 55), bevel=0.012, gloss=0.9, shadow=0.25, outline=0.6)
        else:
            for i, (a, b, Q) in enumerate(((-0.060, 0.712, ((-1.0, 0.7), (-0.9, -0.3), (-0.3, -0.9), (0.5, -0.7), (1.0, 0.1), (0.8, 0.8))), (0.062, 0.710, ((-1.0, 0.6), (-0.7, -0.5), (0.1, -1.0), (0.8, -0.6), (1.0, 0.5), (0.4, 0.9))),
                                            (0.002, 0.678, ((-1.0, 0.4), (-0.8, -0.6), (0.0, -1.0), (0.9, -0.5), (0.9, 0.5), (0.0, 0.9))))):
                k_ = 0.054
                P = [(x + a + u * k_, b + v * k_ * 0.86) for u, v in Q]
                cv.shape(poly(P), ('#b9b6b0', '#a5a29c', '#d0cdc6')[i], bevel=0.016, gloss=0.12, shadow=0.35, outline=0.75)
                c = (x + a + 0.10 * k_, b + 0.05 * k_)
                cv.add('#ffffff', poly([P[1], P[2], P[3], c]) * 0.16)                                                          # broken faces: one in the light,
                cv.mul(poly([P[3], P[4], P[5], c]), 0.34)                                                                      # one in the shade
    for x, kind, col in ((0.205, 'ice', '#4d8fc4'), (0.500, 'metal', '#c4602a'), (0.795, 'rock', '#4f9a52')):
        cv.over('#141a24', poly([(x - 0.122, 0.700), (x + 0.122, 0.700), (x + 0.112, 0.78), (x - 0.112, 0.78)]))
        heap(kind, x)
        box = poly([(x - 0.130, 0.735), (x + 0.130, 0.735), (x + 0.108, B), (x - 0.108, B)])
        cv.shape(box, col, bevel=0.016, gloss=0.5, shadow=0.4, outline=0.7)
        cv.shape(rrect(x - 0.140, 0.722, x + 0.140, 0.758, 0.010), lighten(col, 0.25), bevel=0.010, gloss=0.6, shadow=0.25, outline=0.6)
        for q in (-0.05, 0.05):
            cv.mul(rect(x + q - 0.005, 0.765, x + q + 0.005, B - 0.012), 0.4)
    return fin(cv, 'steel')


def earth(cv, x, y, r, seed=126, light=(-0.45, -0.50), **kw):
    """An Earth with a chosen face (the seed decides where land and clouds lie)."""
    keep = cv.rng
    cv.rng = np.random.default_rng(seed)
    m = K.planet(cv, x, y, r, 'earth', light=light, **kw)
    cv.rng = keep
    return m


@reg
def fb8_hydroponic_rings():
    """three nested turning drums seen end-on: wheat outside, carrots in the middle, green algae round the axis"""
    cv = Canvas(7335)
    cx, cy = 0.5, 0.5
    cv.fill(rgrad(0.5, 0.5, 0.75, '#3a4a60', '#0c1118'))
    P = lambda r, a: pol(cx, cy, r, a)
    # --- outer drum: steel wall, a strip of earth, a field of wheat whose ears point to the axis
    cv.shape(ell(cx, cy, 0.450), agrad('#eef3f8', '#667484', 60), bevel=0.018, gloss=0.8, shadow=0.45, outline=0.7)
    cv.over('#5a3416', ell(cx, cy, 0.420))
    cv.over(rgrad(cx, cy, 0.405, '#fff0a0', '#e89a1c', 1.6), ell(cx, cy, 0.402))
    n = 18
    st, ea, gr = [], [], []
    for i in range(n):
        a = i * 360.0 / n + 4
        st.append(line([P(0.408, a - 2.5), P(0.372, a - 0.8), P(0.350, a)], 0.012))
        st.append(KP.tube([P(0.402, a - 3), P(0.380, a + 4.2), P(0.352, a + 8.6)], [0.013, 0.014, 0.004]))
        ea.append(KP.curve_m([P(0.376, a - 1.0), P(0.362, a - 4.6), P(0.330, a - 5.2), P(0.300, a - 2.6), P(0.281, a + 0.8), P(0.300, a + 3.8), P(0.330, a + 5.4), P(0.362, a + 3.6)]))
        for r in (0.366, 0.346, 0.326, 0.306):
            gr.append(line([P(r - 0.010, a - 4.8), P(r, a), P(r - 0.010, a + 4.8)], 0.0065))
    cv.shape(union(*st), '#8fae2a', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.5, ow=0.007)
    em = union(*ea)
    cv.shape(em, '#ffc81e', bevel=0.014, gloss=0.4, shadow=0.35, outline=0.75, ow=0.009)
    cv.mul(union(*gr) * em, 0.45)
    # --- middle drum: carrots in a cut through the soil
    cv.shape(ell(cx, cy, 0.276), agrad('#eef3f7', '#66727f', 60), bevel=0.012, gloss=0.8, shadow=0.45, outline=0.7)
    cv.over(rgrad(cx, cy, 0.258, '#7a4a28', '#3a1f10', 1.0), ell(cx, cy, 0.258))
    sp = noise(cv.rng, 30, 2)
    cv.mul((sp - 0.5).clip(0, 1) * ell(cx, cy, 0.258), 0.9)
    tf, ca, li = [], [], []
    n = 9
    for i in range(n):
        a = i * 360.0 / n + 10
        for da in (-13, 0, 13):
            tf.append(KP.tube([P(0.174, a), P(0.150, a + 0.7 * da), P(0.128, a + 1.5 * da)], [0.014, 0.020, 0.006]))
        ca.append(KP.curve_m([P(0.163, a - 5), P(0.170, a - 11.5), P(0.190, a - 10.0), P(0.222, a - 4.6), P(0.255, a), P(0.222, a + 4.6), P(0.190, a + 10.0), P(0.170, a + 11.5), P(0.163, a + 5)]))
        for r, b in ((0.186, -1), (0.204, 1), (0.220, -1)):
            li.append(line([P(r, a + b * 8), P(r, a + b * 1.5)], 0.007))
    cv.shape(union(*tf), '#5fd044', bevel=0.005, gloss=0.3, shadow=0.2, outline=0.5, ow=0.006)
    cm = union(*ca)
    cv.shape(cm, '#ff7612', bevel=0.016, gloss=0.6, shadow=0.35, outline=0.70, ow=0.009)
    cv.mul(union(*li) * cm, 0.35)
    # --- inner drum: a glass of algae round the light pipe
    cv.shape(ell(cx, cy, 0.128), agrad('#eef3f7', '#66727f', 60), bevel=0.012, gloss=0.8, shadow=0.45, outline=0.7)
    cv.shape(ell(cx, cy, 0.106), rgrad(cx, cy, 0.108, '#c8ff6a', '#128a2c', 1.1), bevel=0.018, depth=-0.6, gloss=0.3, shadow=0, outline=0.5, grad=0)
    for r, a, q in ((0.074, 20, 0.013), (0.080, 75, 0.009), (0.070, 130, 0.014), (0.082, 175, 0.010), (0.072, 235, 0.012), (0.080, 290, 0.010), (0.076, 335, 0.009)):
        x, y = P(r, a)
        cv.over('#0f7a28', ell(x, y, q * 1.15) * 0.6)
        cv.add('#e8ffb0', ell(x - q * 0.2, y - q * 0.25, q * 0.6) * 0.75)
    cv.glow(ell(cx, cy, 0.030), '#fff6c0', 0.03, 1.2)
    cv.shape(ell(cx, cy, 0.032), '#ffffff', bevel=0.010, gloss=0.5, shadow=0.1, outline=0.45, ow=0.007)
    return fin(cv, 'steel')


def onlooker(cv, x, base, s, d=1, arm=0, arm2=0, rim='#ffc24a', col='#070403', dx=0.0, dy=-0.006, **kw):
    """A visitor as a dark shape with an edge of light."""
    m = KP.mask_fig(x, base, s, d, arm, arm2, **kw)[0]
    cv.over(col, np.clip(blur(m, 0.0015) * 1.2, 0, 1))
    e = np.clip(m - shift(m, -dx, -dy), 0, 1)
    cv.over(rim, np.clip(e * 1.5, 0, 1) * 0.95)
    return m


@reg
def fb8_ascension_gallery():
    """dark hall, tall window: outside the Sun, wrapped in a fine golden swarm; a family looks on"""
    cv = Canvas(7336)
    cv.fill(vgrad('#17110c', '#0a0604'))
    sx, sy, sr, R_ = 0.5, 0.335, 0.112, 0.205
    win = union(rect(0.130, 0.36, 0.870, 0.830), ell(0.5, 0.36, 0.370, 0.295))

    def sky():
        cv.fill(rgrad(sx, sy, 0.60, '#d8821c', '#1a0c06', 0.60))
        stars_in(cv, win, 40)
        cv.glow(ell(sx, sy, R_), '#ffa82a', 0.09, 0.75)
        N, back, front, out = 430, [], [], []
        for i in range(N):                                                    # sails on a sphere, each one turned to the Sun
            z = 1 - 2 * (i + 0.5) / N
            a = i * 2.399963
            q = math.sqrt(1 - z * z)
            X_, Y_, Z_ = q * math.cos(a), z, q * math.sin(a)
            c_, s_ = math.cos(0.5), math.sin(0.5)
            X_, Y_ = X_ * c_ - Y_ * s_, X_ * s_ + Y_ * c_
            x, y = sx + R_ * X_, sy + R_ * Y_
            e = 0.0105
            k_ = max(0.30, abs(Z_))
            m = rot(ell(x, y, e * k_, e), -math.degrees(math.atan2(Y_, X_)), x, y)
            (front if Z_ > 0 else back).append(m)
        for i in range(150):                                                  # stragglers on their way in
            a, r = 2 * math.pi * cv.rng.random(), R_ * (1.10 + 0.55 * cv.rng.random() ** 1.6)
            out.append(ell(sx + r * math.cos(a), sy + 0.92 * r * math.sin(a), 0.0040 + 0.0030 * cv.rng.random()))
        cv.over('#ffd870', union(*back) * 0.95)
        disc = ell(sx, sy, sr)
        cv.glow(disc, '#fff0a8', 0.05, 1.0)
        cv.over(rgrad(sx, sy, sr, '#ffffff', '#ffe27a', 1.8), disc)
        fm = union(*front)
        cv.over(rgrad(sx, sy, R_, '#8a4208', '#ffb42a', 1.6), fm * 0.96)
        om = union(*out)
        cv.glow(om, '#ffb030', 0.007, 0.7)
        cv.over('#ffe9a0', om)
    clip_draw(cv, win, sky)
    e = np.clip(blur(win, 0.012) - win, 0, 1)
    cv.over('#6a4716', np.clip(e * 3.2, 0, 1))
    for x in (0.255, 0.745):                                                  # slim bars
        cv.over('#1a100a', rect(x - 0.0085, 0.05, x + 0.0085, 0.83) * win)
        cv.over('#e0982e', rect(x - 0.0085, 0.05, x - 0.0030, 0.83) * win * 0.75)
    # --- floor: the window lies on it as light
    cv.over(vgrad('#3a220c', '#120a05', 0.83, 1.0), rect(-0.3, 0.830, 1.3, 1.05))
    cv.add('#ffb030', blur(poly([(0.14, 0.835), (0.86, 0.835), (1.00, 1.02), (0.00, 1.02)]), 0.012) * np.clip(1.1 - (YN - 0.83) / 0.20, 0, 1) * 0.50)
    cv.over('#d8902a', rect(0.130, 0.826, 0.870, 0.836) * 0.9)
    # --- visitors
    onlooker(cv, 0.690, 0.935, 0.440, -1, arm=20, arm2=8)
    onlooker(cv, 0.555, 0.935, 0.405, 1, arm=28, arm2=(30, 40))
    onlooker(cv, 0.420, 0.935, 0.265, 1, arm=142, arm2=-20)
    onlooker(cv, 0.240, 0.935, 0.415, 1, arm=(26, 70), arm2=10, lean=0.4)
    cv.over('#070403', line([(0.316, 0.735), (0.322, 0.935)], 0.014))
    return fin(cv, 'steel')


@reg
def fb9_cislunar_timing_net():
    """a clock of light round the Earth: satellites for the hours, the Moon at the tip of the hand"""
    cv = Canvas(7337)
    cx, cy, R_ = 0.5, 0.5, 0.372
    cv.fill(rgrad(cx, cy, 0.74, '#2c62d0', '#060e34', 0.75))
    K.stars(cv, 46)
    cv.over('#0b1c58', ell(cx, cy, R_ - 0.01) * 0.55)                         # the dial
    q = ring(cx, cy, R_, R_, 0.014)
    cv.glow(q, '#8cc8ff', 0.028, 0.9)
    cv.over('#f4faff', q)
    tk = union(*[line([pol(cx, cy, R_ - 0.028, i * 6), pol(cx, cy, R_ - 0.046, i * 6)], 0.007) for i in range(60) if i % 5])
    cv.over('#9ccbff', tk * 0.75)
    earth(cv, cx, cy, 0.152, 141, light=(-0.35, -0.42))
    # --- hands: the short one is plain light, the long one carries the Moon
    P = lambda r, a: pol(cx, cy, r, a)

    def hand(a, r0, r1, w):
        n = a + 90
        o = lambda r, g: (P(r, a)[0] + math.cos(math.radians(n)) * g, P(r, a)[1] + math.sin(math.radians(n)) * g)
        m = poly([o(r0, -w), o(r1, -w * 0.35), o(r1, w * 0.35), o(r0, w)])
        cv.glow(m, '#9ad0ff', 0.022, 0.9)
        cv.shape(m, '#ffffff', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6, ow=0.008)
    hand(-146, 0.0, 0.228, 0.026)
    hand(-45, 0.0, 0.215, 0.026)
    lit_ball(cv, cx, cy, 0.036, '#ffd24a')
    mx, my = P(0.262, -45)
    cv.glow(ell(mx, my, 0.074), '#cfe4ff', 0.04, 0.8)
    K.planet(cv, mx, my, 0.078, 'moon', light=(-0.35, -0.42))
    q = ell(mx, my, 0.078)[..., None]
    cv.img = (cv.img * (1 - q) + np.clip(cv.img * 1.35 + 0.16, 0, 1) * q).astype(np.float32)
    # --- the satellites
    for i in range(12):
        a = i * 30 - 90
        k_ = 1.70 if i % 3 == 0 else 1.34
        f = T(*P(R_, a), -a)                                                  # u outward, v along the ring
        wm = union(*[lpoly(f, [(-0.0155 * k_, g * 0.020 * k_), (0.0155 * k_, g * 0.020 * k_), (0.0155 * k_, g * 0.055 * k_), (-0.0155 * k_, g * 0.055 * k_)]) for g in (-1, 1)])
        cv.shape(wm, '#3f9cff' if i % 3 else '#ffc23a', bevel=0.005, gloss=0.8, shadow=0.35, outline=0.75, ow=0.009)
        cv.over('#ffffff', union(*[lpoly(f, [(-0.0155 * k_, g * 0.036 * k_), (0.0155 * k_, g * 0.036 * k_), (0.0155 * k_, g * 0.040 * k_), (-0.0155 * k_, g * 0.040 * k_)]) for g in (-1, 1)]) * 0.6)
        cv.shape(lell(f, 0, 0, 0.0215 * k_, 0.0195 * k_), '#ffffff', bevel=0.010, gloss=0.8, shadow=0.2, outline=0.75, ow=0.008)
    return fin(cv, 'steel')


@reg
def fb9_aerobraking_corridor():
    """a blunt freight shell skips along the thin blue rim of the air in a sheath of pink and orange fire"""
    cv = Canvas(7338)
    K.space(cv, '#070b22', neb='#1a2a6a', nstars=70)
    ex, er, ey = 0.36, 1.25, 0.655
    K.limb(cv, 'earth', y=ey, r=er, cx=ex)
    d = np.hypot(XN - ex, YN - ey - er) - er                                  # height above the ground: thin shells of air
    cv.over('#0a3f9e', smooth(0.004, -0.004, d) * np.clip(0.34 - d * 0.9, 0, 0.58).astype(np.float32))
    cv.add('#2a7aff', np.clip(np.exp(-np.clip(d, 0, 9) / 0.050) * (d > -0.002), 0, 1).astype(np.float32) * 0.75)
    cv.add('#c8f4ff', np.exp(-((d - 0.004) / 0.010) ** 2).astype(np.float32) * 0.95)
    # --- the bounce: where it came from
    gy = lambda x: ey + er - math.sqrt(er * er - (x - ex) ** 2)
    pts = []
    for i in range(80):
        x = 1.04 - 0.60 * i / 79.0
        pts.append((x, gy(x) - 0.030 - 0.30 * abs(math.sin((x - 0.845) * 4.6)) ** 0.9))
    A = 196.0
    cxs, cys = 0.385, 0.430
    f = T(cxs, cys, A)
    u, v = local(cxs, cys, A)
    # --- fire: a bow shock that wraps the shell and streams back
    s = 0.200 - u
    Rs = 0.455 * np.clip(s, 1e-4, None) ** 0.42
    q = np.abs(v) / Rs
    n = noise(cv.rng, 9, 3)
    t1 = np.interp((v / Rs).ravel(), np.linspace(-1.3, 1.3, 60), 0.55 + 0.75 * cv.rng.random(60)).reshape(v.shape)
    front = (s > 0).astype(np.float32)
    fire = np.exp(-((q - 0.80) / 0.26) ** 2) * np.exp(-s / 0.50) * 1.05 + np.exp(-(q / 0.62) ** 2) * np.exp(-s / 0.36) * 0.95
    fire = np.clip(1.85 * fire * (0.70 + 0.5 * n) * np.where(s > 0.10, t1, 1.0), 0, 1) * smooth(1.30, 0.92, q) * front
    col = ramp(s, [(0.0, '#ffffff'), (0.045, '#fff2b0'), (0.12, '#ffb02e'), (0.24, '#ff6a2e'), (0.40, '#ff3f7a'), (0.62, '#e83ac8'), (0.95, '#6a2ae0')])
    cv.add('#ff6a4a', blur(fire.astype(np.float32), 0.035) * 0.55)
    cv.over(col, np.clip(blur(fire.astype(np.float32), 0.004), 0, 1) * 0.96)
    # --- the shell: ceramic cone, scorched blunt shield
    body = lpoly(f, [(0.075, -0.150), (-0.150, -0.068), (-0.180, -0.050), (-0.180, 0.050), (-0.150, 0.068), (0.075, 0.150)])
    cv.shape(body, '#eef1f4', bevel=0.05, gloss=0.6, shadow=0.3, outline=0.75)
    cv.over('#e86a1a', lpoly(f, [(-0.055, -0.1025), (-0.090, -0.0900), (-0.090, 0.0900), (-0.055, 0.1025)]) * body * 0.95)
    cv.mul(lpoly(f, [(0.078, -0.150), (0.020, -0.130), (0.020, 0.130), (0.078, 0.150)]) * body, 0.35)
    for g in (-0.055, 0.055):
        cv.mul(line([f(0.07, g * 1.5), f(-0.17, g * 0.6)], 0.008) * body, 0.35)
    for g in (-1, 0, 1):
        cv.over('#23303e', lell(f, -0.018, g * 0.052, 0.017, 0.015))
    sh = KP.curve_m([f(0.070, -0.158), f(0.105, -0.120), f(0.128, -0.060), f(0.135, 0.0), f(0.128, 0.060), f(0.105, 0.120), f(0.070, 0.158), f(0.078, 0.080), f(0.082, 0.0), f(0.078, -0.080)])
    cv.shape(sh, ramp(u, [(0.07, '#5a1f14'), (0.105, '#ff7a24'), (0.135, '#fff0b0')]), bevel=0.012, gloss=0.3, shadow=0.1, outline=0.6)
    bow = np.exp(-((q - 0.93) / 0.10) ** 2) * np.exp(-s / 0.075) * front
    cv.add('#fff2c8', np.clip(bow, 0, 1).astype(np.float32))
    return fin(cv, 'steel')


def cottage(c, s, wall, roof, door='#7a4426'):
    """A little gabled house of the width s; the middle of its ground line is the middle of the sheet."""
    x, y = 0.5, 0.5
    c.shape(rect(x + 0.16 * s, y - 1.18 * s, x + 0.30 * s, y - 0.72 * s), '#b0604a', bevel=0.008, gloss=0.1, shadow=0.1, outline=0.6)
    c.shape(poly([(x - 0.42 * s, y), (x - 0.42 * s, y - 0.56 * s), (x, y - 1.02 * s), (x + 0.42 * s, y - 0.56 * s), (x + 0.42 * s, y)]), wall, bevel=0.012, gloss=0.15, shadow=0.3, outline=0.65)
    c.shape(poly([(x - 0.56 * s, y - 0.50 * s), (x, y - 1.16 * s), (x + 0.56 * s, y - 0.50 * s), (x + 0.44 * s, y - 0.42 * s), (x, y - 0.92 * s), (x - 0.44 * s, y - 0.42 * s)]), roof, bevel=0.012, gloss=0.35, shadow=0.25, outline=0.65)
    c.shape(rect(x - 0.27 * s, y - 0.36 * s, x - 0.05 * s, y), door, bevel=0.006, gloss=0.2, shadow=0, outline=0.55, ow=0.007)
    c.shape(rect(x + 0.07 * s, y - 0.36 * s, x + 0.29 * s, y - 0.15 * s), '#7fd0f4', bevel=0.005, gloss=0.6, shadow=0, outline=0.6, ow=0.007)


@reg
def fb9_freefall_torus_habitat():
    """inside the wheel: street and cottages climb up on both sides; a ball flies from hand to hand in a strange curve"""
    cv = Canvas(7339)
    cx, cy, Rf, Rn = 0.5, 0.345, 0.455, 0.545
    cv.fill(rgrad(cx, cy, 0.62, '#fffbe0', '#7cc4f2', 0.9))
    rr = np.hypot(XN - cx, YN - cy)
    cv.over('#5a6a7c', smooth(Rn - 0.004, Rn + 0.004, rr))                    # hull of the wheel outside the ground
    cv.shape(ring(cx, cy, Rn + 0.035, Rn + 0.035, 0.050), '#c9d2dc', bevel=0.018, gloss=0.7, shadow=0, outline=0.6)
    g = noise(cv.rng, 20, 3)
    gm = np.clip(smooth(Rf - 0.004, Rf + 0.004, rr) - smooth(Rn - 0.004, Rn + 0.004, rr), 0, 1)
    cv.over(np.clip(ramp(rr, [(Rf, '#a4dc6a'), (Rn, '#4f9f3a')]) * (0.86 + 0.28 * g[..., None]), 0, 1).astype(np.float32), gm)
    st = ring(cx, cy, 0.497, 0.497, 0.036)                                    # the street
    cv.over('#efe2c4', st)
    cv.over('#a08c6a', union(*[arc(cx, cy, 0.497, 0.497, a, a + 3.4, 0.008) for a in range(-20, 204, 8)]) * 0.75)
    # --- the lamp of the hub, spokes of light
    cv.glow(ell(cx, cy - 0.03, 0.09), '#fff2b0', 0.12, 0.9)
    K.rays(cv, cx, cy - 0.03, '#fff6d0', n=12, strength=0.35, length=0.42)
    cv.shape(ell(cx, cy - 0.03, 0.092), '#dfe8f0', bevel=0.014, gloss=0.6, shadow=0.15, outline=0.45)
    cv.over(rgrad(cx, cy - 0.03, 0.075, '#ffffff', '#ffe06a', 1.4), ell(cx, cy - 0.03, 0.072))
    # --- cottages and trees stand on the curve
    at = lambda a, r=Rf: (cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a)))

    def tree(a, s, r=Rf + 0.012):
        def f(c):
            c.shape(rect(0.5 - 0.07 * s, 0.5 - 0.5 * s, 0.5 + 0.07 * s, 0.5), '#8a5a34', bevel=0.005, gloss=0.1, shadow=0.1, outline=0.5, ow=0.007)
            c.shape(union(ell(0.5, 0.5 - 0.85 * s, 0.34 * s), ell(0.5 - 0.24 * s, 0.5 - 0.62 * s, 0.25 * s), ell(0.5 + 0.25 * s, 0.5 - 0.64 * s, 0.26 * s)), agrad('#7ad04a', '#237a34', 60), bevel=0.02, gloss=0.2, shadow=0.2, outline=0.55)
        sprite(cv, f, a, at(a, r))
    for a, s in ((-37, 0.125), (25, 0.130), (74, 0.135), (-73, 0.10)):
        tree(a, s)
    for a, s, w, r in ((-55, 0.165, '#fff2d8', '#e0522e'), (-90, 0.155, '#ffe08a', '#3f7fc4'), (99, 0.165, '#fdf6ea', '#2f9a8a'), (-18, 0.165, '#ffe9a0', '#d8602e')):
        sprite(cv, lambda c: cottage(c, s, w, r), a, at(a, Rf + 0.014))
    # --- thrower and catcher
    s = 0.285

    def thrower(c):
        J = acro({'h': (0.02, -0.40), 'n': (0.0, -0.27), 'p': (0, 0.03), 'a1': [(0.17, -0.34), (0.23, -0.50)], 'a2': [(-0.15, -0.14), (-0.24, -0.02)],
                  'l1': [(0.11, 0.25), (0.13, 0.47)], 'l2': [(-0.09, 0.25), (-0.18, 0.45)]}, s)
        KP.fig(c, J, s, '#e8342e', legc='#2f5fc0', skin='#e0a47a', feet='#ffffff', tw=0.24, aw=0.085, lw=0.11, head=False)
        toon_head(c, *J['h'], 0.112 * s, '#e0a47a', '#5a2e16', 'short', 'laugh', 0.6)
    sprite(cv, thrower, 2, at(4, 0.535 - 0.47 * s))
    s2 = 0.205

    def catcher(c):
        J = acro({'h': (0.0, -0.36), 'n': (0.0, -0.22), 'p': (0, 0.06), 'a1': [(0.17, -0.28), (0.20, -0.46)], 'a2': [(-0.17, -0.28), (-0.22, -0.45)], 'l1': [(0.09, 0.27), (0.11, 0.48)], 'l2': [(-0.09, 0.27), (-0.12, 0.48)], 'l2d': -1}, s2)
        KP.fig(c, J, s2, '#ffc21e', legc='#8a3ac0', skin='#8a5434', feet='#ffffff', tw=0.26, aw=0.095, lw=0.125, head=False)
        toon_head(c, *J['h'], 0.150 * s2, '#8a5434', '#1e120e', 'buns', 'laugh', -0.5)
    a2 = 50
    sprite(cv, catcher, a2, at(a2, 0.535 - 0.48 * s2))
    # --- the ball and its curve
    B = [(0.604, 0.560), (0.616, 0.488), (0.644, 0.425), (0.690, 0.385), (0.750, 0.385), (0.800, 0.440)]
    for i, p in enumerate(B[:-2]):
        cv.over('#ffffff', ell(p[0], p[1], 0.0105 + 0.0015 * i))
        cv.over('#d8302a', ell(p[0], p[1], 0.0065 + 0.0015 * i))
    x, y = B[-2]
    cv.shape(ell(x, y, 0.041), '#ff3a2a', bevel=0.02, gloss=0.8, shadow=0.25, outline=0.65)
    cv.over('#ffffff', arc(x - 0.004, y - 0.036, 0.034, 0.034, 40, 140, 0.011) * ell(x, y, 0.035))
    return fin(cv, 'steel')


@reg
def fb9_power_beaming_relay():
    """a square panel of many tiles pours a broad soft beam on a building site in the dark: there it is day"""
    cv = Canvas(7340)
    K.space(cv, '#0c1230', neb='#22306a', nstars=60)
    hz = 0.690
    gr = noise(cv.rng, 18, 3)
    gm = smooth(-0.006, 0.006, YN - hz - 0.020 * np.sin(XN * 7.0 + 0.6))
    cv.over(np.clip(vgrad('#3c4464', '#12141f', hz, 1.0) * (0.75 + 0.5 * gr[..., None]), 0, 1).astype(np.float32), gm)
    # --- still in the dark: a silo and a hut on the left
    for m in (union(rect(0.105, 0.600, 0.185, 0.800), ell(0.145, 0.600, 0.040, 0.036)), poly([(0.205, 0.815), (0.205, 0.735), (0.262, 0.690), (0.319, 0.735), (0.319, 0.815)])):
        cv.shape(m, '#333c5c', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.6)
    for x, y in ((0.133, 0.655), (0.248, 0.752)):
        cv.over('#5a6aa0', rect(x, y, x + 0.026, y + 0.026) * 0.8)
    # --- the beam: soft light with a clear edge
    px, py, pa, pb = 0.660, 0.830, 0.285, 0.110
    A_, B_, C_, D_ = (0.105, 0.150), (0.425, 0.080), (0.510, 0.355), (0.165, 0.455)
    bm = poly([B_, C_, (px + pa, py), (px + 0.10, py + pb * 0.92), (px - 0.10, py + pb * 0.92), (px - pa, py), D_])
    mid = ((B_[0] + D_[0]) / 2, (B_[1] + D_[1]) / 2)
    t = np.clip(((XN - mid[0]) * (px - mid[0]) + (YN - mid[1]) * (py - mid[1])) / ((px - mid[0]) ** 2 + (py - mid[1]) ** 2), 0, 1)
    cv.over(ramp(t, [(0, '#ffe88a'), (0.45, '#f2b22a'), (1.0, '#d8861c')]), blur(bm, 0.009) * (0.88 - 0.26 * t))
    cv.add('#fff0a0', blur(poly([(0.37, 0.15), (0.43, 0.32), (px + 0.14, py), (px - 0.14, py), (0.24, 0.38)]), 0.030) * (0.55 - 0.30 * t))
    # --- the pool of light
    pool = ell(px, py, pa, pb)
    cv.over(np.clip(rgrad(px, py, 0.30, '#fff6c0', '#f0b83a', 1.2) * (0.86 + 0.28 * gr[..., None]), 0, 1).astype(np.float32), blur(pool, 0.008) * gm)
    # --- the site: crane and half-built dome, brightly lit
    y0, dx, da, dh = 0.850, 0.560, 0.135, 0.165
    dome_ = ell(dx, y0, da, dh) * (YN < y0)
    cv.over('#8a4e12', dome_ * 0.75)
    cv.shape(dome_ * (XN < dx - 0.02) * (YN > y0 - 0.118), '#ffffff', bevel=0.02, gloss=0.4, shadow=0.1, outline=0.5)              # finished shell plates
    ribs = union(arc(dx, y0, da, dh, 180, 360, 0.018), *[arc(dx, y0, da * q, dh, 180, 360, 0.013) for q in (0.34, 0.72)], *[line([(dx - da * math.sqrt(1 - q * q), y0 - dh * q), (dx + da * math.sqrt(1 - q * q), y0 - dh * q)], 0.013) for q in (0.36, 0.70)])
    cv.shape(ribs, '#e8461e', bevel=0.005, gloss=0.5, shadow=0.2, outline=0.6, ow=0.008)
    red = '#e8461e'
    cv.shape(lattice_m((0.820, 0.865), (0.820, 0.520), 0.052, 0.046, 6, 0.0135), red, bevel=0.005, gloss=0.5, shadow=0.3, outline=0.7, ow=0.009)
    cv.shape(union(lattice_m((0.925, 0.505), (0.585, 0.505), 0.040, 0.016, 6, 0.0125), line([(0.820, 0.440), (0.650, 0.497)], 0.011), line([(0.820, 0.440), (0.905, 0.492)], 0.011), line([(0.820, 0.520), (0.820, 0.438)], 0.018)), red, bevel=0.005, gloss=0.5, shadow=0.3, outline=0.7, ow=0.009)
    cv.over('#3a1a10', line([(0.655, 0.510), (0.655, 0.600)], 0.009))
    cv.shape(rect(0.612, 0.592, 0.698, 0.630), '#ffffff', bevel=0.008, gloss=0.5, shadow=0.25, outline=0.7)
    KP.street(cv, 0.735, 0.920, 0.185, '#2f7fd8', hat='cap', hatc='#ffffff', skin='#c88a60')
    # --- the panel
    lerp = lambda a, b, k_: (a[0] + (b[0] - a[0]) * k_, a[1] + (b[1] - a[1]) * k_)
    G = lambda u, v: lerp(lerp(A_, B_, u), lerp(D_, C_, u), v)
    cv.shape(line([(0.02, 0.03), (0.20, 0.20)], 0.040), '#8a94a6', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(poly([G(-0.05, -0.05), G(1.05, -0.05), G(1.05, 1.05), G(-0.05, 1.05)]), '#c2cad6', bevel=0.014, gloss=0.7, shadow=0.5, outline=0.75)
    n = 5
    for i in range(n):
        for j in range(n):
            e = 0.012
            m = poly([G(i / n + e, j / n + e), G((i + 1) / n - e, j / n + e), G((i + 1) / n - e, (j + 1) / n - e), G(i / n + e, (j + 1) / n - e)])
            k_ = 0.5 + 0.5 * math.sin(i * 1.7 + j * 2.3)
            cv.shape(m, mix('#ffb41e', '#fff08a', 0.25 + 0.6 * k_), bevel=0.010, gloss=0.7, shadow=0, outline=0.55, ow=0.006)
    return fin(cv, 'steel')


@reg
def fb9_emissions_exchange():
    """auction room: soot, waste water and waste heat stand on three pedestals; the hammer comes down"""
    cv = Canvas(7341)
    cv.fill(vgrad('#2f8a5a', '#0f3f2a'))
    fo = 0.5 + 0.5 * np.sin(XN * 44 + 0.8 * np.sin(XN * 9))                   # curtain
    cv.mul(fo.astype(np.float32) * (YN < 0.70), 0.50)
    cv.add('#8affc0', (np.clip(np.cos(XN * 44 + 0.8 * np.sin(XN * 9) + 1.1), 0, 1) ** 3 * (YN < 0.70)).astype(np.float32) * 0.16)
    cv.glow(ell(0.5, 0.30, 0.36, 0.20), '#d8ffb0', 0.10, 0.40)
    cv.shape(rect(-0.3, 0.690, 1.3, 1.05), vgrad('#a5673a', '#4e2914', 0.69, 1.0), bevel=0.010, gloss=0.4, shadow=0.35, outline=0.5)
    for y in (0.735, 0.80, 0.885):
        cv.mul(rect(-0.3, y, 1.3, y + 0.007), 0.35)
    for x in (0.205, 0.500, 0.795):                                           # pedestals
        cv.shape(rect(x - 0.075, 0.500, x + 0.075, 0.745), hgrad('#ffffff', '#a49c8c', x - 0.08, x + 0.08), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.65)
        for q in (-0.035, 0.0, 0.035):
            cv.mul(rect(x + q - 0.005, 0.530, x + q + 0.005, 0.715), 0.25)
        cv.shape(rrect(x - 0.105, 0.462, x + 0.105, 0.508, 0.010), '#f6f1e4', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.65)
        cv.shape(rrect(x - 0.100, 0.725, x + 0.100, 0.768, 0.010), '#e4dccb', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.65)
    # soot
    lit_ball(cv, 0.205, 0.360, 0.105, '#2c2c34', spec=0.95, amb=0.35, sh=0.4, ol=0.8)
    cv.add('#8aa0b8', arc(0.205, 0.360, 0.088, 0.088, 20, 110, 0.012, soft=2) * 0.45)
    # water
    d = KP.curve_m([(0.500, 0.185), (0.528, 0.245), (0.575, 0.315), (0.592, 0.378), (0.562, 0.440), (0.500, 0.463), (0.438, 0.440), (0.408, 0.378), (0.425, 0.315), (0.472, 0.245)])
    cv.glow(d, '#3aa0ff', 0.03, 0.4)
    cv.shape(d, agrad('#8fdcff', '#0f56c8', 65), bevel=0.05, gloss=0.9, shadow=0.35, outline=0.7)
    cv.add('#ffffff', KP.tube([(0.455, 0.335), (0.445, 0.380), (0.462, 0.415)], [0.010, 0.020, 0.010]) * 0.85)
    # heat
    x = 0.795
    cv.glow(ell(x, 0.35, 0.09, 0.11), '#ff8a1a', 0.06, 0.9)
    for pts, c in ((((0, 0.0), (0.075, -0.015), (0.105, -0.085), (0.075, -0.155), (0.055, -0.120), (0.045, -0.215), (-0.010, -0.285), (-0.015, -0.190), (-0.050, -0.150), (-0.068, -0.185), (-0.105, -0.095), (-0.075, -0.015)), agrad('#ffb02a', '#e8380e', 75)),
                   (((0, -0.004), (0.050, -0.020), (0.066, -0.075), (0.040, -0.115), (0.010, -0.185), (-0.012, -0.120), (-0.052, -0.095), (-0.060, -0.050), (-0.045, -0.015)), '#ffd23a'),
                   (((0, -0.008), (0.028, -0.025), (0.030, -0.060), (0.004, -0.105), (-0.020, -0.060), (-0.026, -0.025)), '#fffbe0')):
        cv.shape(KP.curve_m([(x + a, 0.464 + b) for a, b in pts]), c, bevel=0.018, gloss=0.2, shadow=0.1 if isinstance(c, np.ndarray) else 0, outline=0.55 if isinstance(c, np.ndarray) else 0)
    # --- the hammer over its block
    cv.shape(ell(0.375, 0.905, 0.170, 0.048), '#5a2c14', bevel=0.014, gloss=0.6, shadow=0.45, outline=0.7)
    cv.shape(ell(0.375, 0.885, 0.150, 0.036), '#8e4c24', bevel=0.010, gloss=0.6, shadow=0, outline=0.55)

    def gavel(c):
        w1, w2 = '#a55a28', '#6a3012'
        c.shape(KP.tube([(0.50, 0.50), (0.68, 0.50), (0.90, 0.50), (0.985, 0.50)], [0.034, 0.040, 0.052, 0.044]), w1, bevel=0.018, gloss=0.8, shadow=0.3, outline=0.7)
        c.shape(rrect(0.425, 0.355, 0.575, 0.645, 0.022), ramp((XN - 0.5) / 0.075, [(-1, '#7a3c18'), (-0.45, '#e09a5a'), (0.1, '#a55a28'), (1, '#4e220c')]), bevel=0.018, gloss=0.7, shadow=0.4, outline=0.75)
        for y in (0.405, 0.595):
            c.shape(rect(0.418, y - 0.014, 0.582, y + 0.014), '#ffd25a', bevel=0.008, gloss=0.9, shadow=0.1, outline=0.6)
        for y in (0.348, 0.652):
            c.shape(rrect(0.405, y - 0.022, 0.595, y + 0.022, 0.015), w2, bevel=0.010, gloss=0.6, shadow=0.1, outline=0.7)
    sprite(cv, gavel, 24, (0.405, 0.715), k=0.92)
    return fin(cv, 'steel')


@reg
def fb9_autonomous_station_crew():
    """a round-headed robot with a tool belt changes a big air filter in a corridor and hums"""
    cv = Canvas(7342)
    cv.fill(vgrad('#c4ccd4', '#8d98a4'))
    vx, vy = 0.30, 0.42                                                       # corridor: panels run to the left into the distance
    cv.shape(poly([(-0.1, 0.78), (1.1, 0.835), (1.1, 1.05), (-0.1, 1.05)]), vgrad('#7a8591', '#4a535e', 0.78, 1.0), bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    for x, w in ((0.02, 0.20), (0.24, 0.24), (0.50, 0.60)):
        cv.shape(rrect(x + 0.008, 0.125, x + w - 0.008, 0.775 + 0.05 * x, 0.02), '#d6dde3', bevel=0.014, gloss=0.35, shadow=0.15, outline=0.45)
    cv.shape(rect(-0.1, -0.02, 1.1, 0.115), '#a9b4be', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.45)
    lm = rrect(0.10, 0.060, 0.62, 0.092, 0.012)
    cv.glow(lm, '#ffffff', 0.05, 0.6)
    cv.over('#ffffff', lm)
    # --- the open shaft in the wall, its grille leans below
    cv.shape(rrect(0.625, 0.165, 0.955, 0.600, 0.02), '#8b97a3', bevel=0.016, gloss=0.5, shadow=0.2, outline=0.6)
    cv.shape(rect(0.655, 0.195, 0.955, 0.570), rgrad(0.80, 0.40, 0.26, '#07090c', '#2a323c'), bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.6)
    for y in (0.285, 0.375, 0.465):
        cv.over('#48545f', rect(0.665, y, 0.955, y + 0.014) * 0.8)
    # --- the robot
    wh, gy = '#f2f5f8', '#9aa6b2'
    for x in (0.265, 0.405):                                                  # legs
        cv.shape(KP.tube([(x, 0.735), (x + 0.004, 0.865)], [0.064, 0.058]), gy, bevel=0.016, gloss=0.5, shadow=0.3, outline=0.65)
        cv.shape(KP.curve_m([(x - 0.055, 0.918), (x - 0.050, 0.868), (x + 0.010, 0.850), (x + 0.075, 0.872), (x + 0.088, 0.918)]), '#6e7a86', bevel=0.016, gloss=0.5, shadow=0.35, outline=0.65)
    cv.shape(KP.tube([(0.440, 0.500), (0.540, 0.440), (0.665, 0.355)], [0.064, 0.056, 0.050]), darken(gy, 0.12), bevel=0.016, gloss=0.5, shadow=0.25, outline=0.65)       # far arm
    body = KP.curve_m([(0.205, 0.475), (0.265, 0.425), (0.340, 0.415), (0.415, 0.428), (0.470, 0.480), (0.488, 0.600), (0.462, 0.725), (0.400, 0.775), (0.335, 0.785), (0.268, 0.775), (0.208, 0.722), (0.185, 0.600)])
    cv.shape(body, agrad('#ffffff', '#b4c0cc', 60), bevel=0.06, gloss=0.6, shadow=0.45, outline=0.7)
    belt = body * smooth(0.615, 0.621, YN - 0.09 * (1 - ((XN - 0.336) / 0.155) ** 2) * 0.35) * smooth(0.695, 0.689, YN - 0.09 * (1 - ((XN - 0.336) / 0.155) ** 2) * 0.35)
    cv.shape(np.ascontiguousarray(belt, np.float32), '#ff8516', bevel=0.012, gloss=0.4, shadow=0.15, outline=0.6)
    for x, y, w, h in ((0.215, 0.655, 0.060, 0.082), (0.395, 0.655, 0.062, 0.082)):
        cv.shape(rrect(x, y, x + w, y + h, 0.012), '#e06a08', bevel=0.010, gloss=0.3, shadow=0.25, outline=0.65)
    cv.shape(union(line([(0.318, 0.735), (0.318, 0.610)], 0.018), ell(0.318, 0.600, 0.024)), '#dfe6ec', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.65, ow=0.008)            # spanner in the belt
    cv.over('#5a6672', poly([(0.308, 0.565), (0.328, 0.565), (0.324, 0.600), (0.312, 0.600)]))
    cv.shape(KP.tube([(0.360, 0.735), (0.360, 0.625)], [0.026, 0.020]), '#4a5562', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6, ow=0.008)
    cv.shape(rect(0.318, 0.375, 0.362, 0.430), gy, bevel=0.012, gloss=0.5, shadow=0.1, outline=0.6)                                         # neck
    cv.shape(line([(0.340, 0.135), (0.340, 0.085)], 0.014), gy, bevel=0.005, gloss=0.5, shadow=0, outline=0.6, ow=0.008)
    cv.glow(ell(0.340, 0.080, 0.018), '#5adcff', 0.02, 0.6)
    cv.shape(ell(0.340, 0.080, 0.019), '#5adcff', bevel=0.008, gloss=0.8, shadow=0, outline=0.6, ow=0.008)
    hd = ell(0.340, 0.262, 0.142, 0.134)
    for g in (-1, 1):
        cv.shape(ell(0.340 + g * 0.140, 0.268, 0.024, 0.042), gy, bevel=0.012, gloss=0.5, shadow=0.1, outline=0.6)
    cv.shape(hd, agrad('#ffffff', '#b4c0cc', 60), bevel=0.09, gloss=0.8, shadow=0.35, outline=0.7)
    fc = KP.curve_m([(0.262, 0.262), (0.280, 0.205), (0.360, 0.192), (0.435, 0.208), (0.458, 0.265), (0.432, 0.325), (0.360, 0.342), (0.285, 0.326)])
    cv.shape(fc, '#13202e', bevel=0.012, depth=-0.6, gloss=0.5, shadow=0, outline=0.4)
    for x in (0.320, 0.402):
        e = arc(x, 0.268, 0.021, 0.026, 185, 355, 0.017)
        cv.glow(e, '#4ae0ff', 0.014, 0.8)
        cv.over('#c4f8ff', e)
    e = arc(0.361, 0.287, 0.030, 0.022, 25, 155, 0.012)
    cv.glow(e, '#4ae0ff', 0.010, 0.6)
    cv.over('#a0f0ff', e)

    # --- the filter, half in its shaft
    def filt(c):
        c.shape(rrect(0.355, 0.325, 0.645, 0.675, 0.014), '#aeb9c4', bevel=0.014, gloss=0.6, shadow=0.45, outline=0.7)
        m = rect(0.380, 0.352, 0.620, 0.648)
        t = ((XN - 0.380) / 0.240 * 8) % 1.0
        c.over(ramp(t, [(0, '#8fa0b0'), (0.12, '#ffffff'), (0.55, '#dfe8f0'), (0.90, '#7f90a2'), (1.0, '#6c7c8c')]), m)
        c.over('#aeb9c4', rect(0.380, 0.490, 0.620, 0.510))
        c.mul(rect(0.380, 0.510, 0.620, 0.518), 0.3)
    sprite(cv, filt, 7, (0.690, 0.455))
    # hands in front of it
    cv.shape(KP.tube([(0.222, 0.510), (0.290, 0.625), (0.440, 0.625), (0.545, 0.585)], [0.070, 0.062, 0.056, 0.050]), gy, bevel=0.018, gloss=0.6, shadow=0.4, outline=0.7)
    for x, y in ((0.555, 0.580), (0.575, 0.315)):
        for a, b in ((0.030, -0.026), (0.040, 0.000), (0.030, 0.026)):
            cv.shape(KP.tube([(x, y), (x + a * 1.35, y + b * 1.2)], [0.030, 0.022]), '#5f6b78', bevel=0.007, gloss=0.5, shadow=0.2, outline=0.65, ow=0.008)
        cv.shape(ell(x - 0.004, y, 0.030), '#76838f', bevel=0.012, gloss=0.6, shadow=0.1, outline=0.65)
    return fin(cv, 'steel')


@reg
def fb9_cycler_berth():
    """a large ship with a spinning ring on its endless figure of eight round the blue Earth and red Mars"""
    cv = Canvas(7343)
    K.space(cv, '#0a0a24', neb='#3a1f70', nstars=80)
    A, ox, oy, a_, b_ = 9.0, 0.5, 0.515, 0.425, 0.212
    f = T(ox, oy, A)
    N = 200
    P = [f(a_ * math.sin(2 * math.pi * i / N), b_ * math.sin(4 * math.pi * i / N)) for i in range(N + 1)]
    pm = line(P, 0.022)
    lu, lv = local(ox, oy, A)
    col = ramp(lu, [(-0.42, '#3aa4ff'), (-0.06, '#d8ecff'), (0.06, '#ffe4c0'), (0.42, '#ff6a2a')])
    e, m = f(-0.262, 0.0), f(0.272, 0.0)
    earth(cv, e[0], e[1], 0.122, 118, light=(-0.35, -0.42))
    K.planet(cv, m[0], m[1], 0.096, 'mars', light=(-0.35, -0.42))
    cv.add(col, blur(pm, 0.018) * 0.95)
    cv.over(np.clip(col * 0.62 + 0.38, 0, 1), pm)
    # --- the ship on the crossing, it climbs towards the upper right
    k = 0.80
    g0 = T(0.512, 0.498, 52)
    g = lambda u, v: g0(u * k, v * k)
    sh = lambda pts, c, bv=0.012, gl=0.6, sd=0.35: cv.shape(lpoly(g, pts), c, bevel=bv, gloss=gl, shadow=sd, outline=0.75)
    p = g(-0.270, 0)
    flare(cv, p[0], p[1], 180 - 52, 0.12, 0.028, '#7ab8ff', strength=0.9)
    sh([(-0.205, -0.034), (-0.280, -0.060), (-0.280, 0.060), (-0.205, 0.034)], '#6a7686')

    def halo(a0, a1, w):
        return line([g(0.045 + 0.060 * math.cos(math.radians(t)), 0.200 * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 40)], w)
    cv.shape(halo(-90, 90, 0.046), '#8d99aa', bevel=0.016, gloss=0.3, shadow=0.1, outline=0.7)                                        # far half of the ring
    sh([(-0.215, -0.040), (0.180, -0.040), (0.180, 0.040), (-0.215, 0.040)], '#dfe5ec', 0.02)
    for q in (-0.170, -0.100):
        for s_ in (-1, 1):
            cv.shape(lell(g, q, s_ * 0.058, 0.030, 0.028), '#ffb42a', bevel=0.014, gloss=0.8, shadow=0.25, outline=0.7)
    cv.shape(union(line([g(0.045, 0), g(0.045, -0.198)], 0.018), line([g(0.045, 0), g(0.045, 0.198)], 0.018)), '#b9c4d0', bevel=0.007, gloss=0.6, shadow=0.2, outline=0.65)
    cv.shape(KP.curve_m([g(0.165, -0.050), g(0.225, -0.048), g(0.280, -0.022), g(0.296, 0.0), g(0.280, 0.022), g(0.225, 0.048), g(0.165, 0.050)]), '#ffffff', bevel=0.022, gloss=0.8, shadow=0.3, outline=0.75)
    p = g(0.245, 0.0)
    cv.over('#1c3a66', ell(p[0], p[1], 0.015))
    cv.shape(halo(90, 270, 0.054), '#ffffff', bevel=0.022, gloss=0.9, shadow=0.45, outline=0.8)
    for t in np.linspace(108, 252, 7):
        q = g(0.045 + 0.060 * math.cos(math.radians(t)), 0.200 * math.sin(math.radians(t)))
        cv.over('#2a3a56', ell(q[0], q[1], 0.0130))
        cv.over('#ffd25a', ell(q[0], q[1], 0.0096))
    return fin(cv, 'steel')


@reg
def fb9_concord_directorate():
    """the round table from above, people in every colour round it, a white dove laid into the wood"""
    cv = Canvas(7344)
    cx, cy, R_ = 0.5, 0.5, 0.268
    cv.fill(rgrad(cx, cy, 0.75, '#fdf3e2', '#cdb9a4', 1.0))
    P = lambda r, a: pol(cx, cy, r, a)
    cv.mul(union(*[ring(cx, cy, r, r, 0.006) for r in (0.44, 0.56, 0.68)], *[line([P(0.30, a), P(0.80, a)], 0.006) for a in range(0, 360, 15)]), 0.14)
    cv.over('#a8dcd0', ring(cx, cy, 0.300, 0.300, 0.075) * 0.55)              # a round rug
    F = [('#ff7a6a', '#3a2016', '#e8b890'), ('#ffc94a', '#1e1410', '#8a5434'), ('#7ad08a', '#c8803a', '#f0c8a8'), ('#5ab8f0', '#d8d4cc', '#e0ac84'), ('#b48af0', '#2a1a14', '#c08a60'), ('#ff9ac8', '#6a3a1c', '#f0c8a8'),
         ('#ff9f4a', '#141010', '#6a4028'), ('#4ad0c4', '#8a4a20', '#e8b890')]
    n = len(F)
    # table
    cv.mul(blur(shift(ell(cx, cy, R_), 0.012, 0.022), 0.018), 0.45)
    seats = [i * 360.0 / n + 22.5 for i in range(n)]
    for (coat, hair, skin), a in zip(F, seats):                               # chairs and shoulders under the edge of the table
        x, y = P(0.362, a)

        def f(c, coat=coat, skin=skin, hair=hair):                            # sits at the lower edge, looks up
            c.shape(rrect(0.5 - 0.070, 0.5 + 0.015, 0.5 + 0.070, 0.5 + 0.072, 0.025), '#a5714a', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
            c.shape(KP.curve_m([(0.5 - 0.098, 0.5 + 0.018), (0.5 - 0.085, 0.5 - 0.030), (0.5, 0.5 - 0.042), (0.5 + 0.085, 0.5 - 0.030), (0.5 + 0.098, 0.5 + 0.018), (0.5 + 0.060, 0.5 + 0.045), (0.5, 0.5 + 0.052), (0.5 - 0.060, 0.5 + 0.045)]), coat, bevel=0.030, gloss=0.25, shadow=0.35, outline=0.65)
        sprite(cv, f, -a + 90, (x, y))
    rg = noise(cv.rng, 7, 3)
    wood = ramp(((np.hypot(XN - cx + 0.3, (YN - cy) * 3.0) * 16 + rg * 3.0) % 1.0), [(0, '#a8683a'), (0.5, '#bd7a46'), (0.9, '#8f5228'), (1.0, '#a8683a')])
    cv.shape(ell(cx, cy, R_), '#6e3a1a', bevel=0.014, gloss=0.6, shadow=0.35, outline=0.75)
    cv.shape(ell(cx, cy, R_ - 0.022), wood, bevel=0.008, gloss=0.35, shadow=0, outline=0.45)
    # --- the dove
    s = 1.12
    q = lambda pts: [(cx + 0.012 + x * s, cy + 0.042 + y * s) for x, y in pts]
    iv = '#fffdf4'
    far = KP.curve_m(q([(-0.055, -0.020), (-0.095, -0.080), (-0.098, -0.150), (-0.062, -0.200), (-0.040, -0.145), (-0.015, -0.085), (-0.010, -0.030)]))
    cv.shape(far, '#dfe6ea', bevel=0.012, gloss=0.2, shadow=0.15, outline=0.65)
    bd = KP.curve_m(q([(-0.152, -0.014), (-0.140, -0.044), (-0.108, -0.056), (-0.072, -0.040), (-0.030, -0.014), (0.040, 0.000), (0.110, 0.012), (0.185, 0.008), (0.205, 0.036), (0.190, 0.066), (0.110, 0.060), (0.050, 0.082), (-0.020, 0.092), (-0.085, 0.070), (-0.128, 0.026)]))
    cv.shape(bd, iv, bevel=0.028, gloss=0.25, shadow=0.2, outline=0.7)
    wing = KP.curve_m(q([(-0.055, 0.016), (-0.050, -0.055), (-0.010, -0.130), (0.060, -0.185), (0.125, -0.205), (0.115, -0.165), (0.140, -0.145), (0.112, -0.115), (0.125, -0.090), (0.092, -0.065), (0.092, -0.035), (0.050, 0.010), (0.000, 0.036)]))
    cv.shape(wing, iv, bevel=0.020, gloss=0.25, shadow=0.3, outline=0.7)
    for a, b in (((0.000, -0.020), (0.090, -0.150)), ((0.022, -0.010), (0.100, -0.105)), ((0.036, 0.002), (0.082, -0.058))):
        cv.over('#9fb4c2', line(q([a, b]), 0.008) * wing * 0.8)
    cv.shape(poly(q([(-0.146, -0.038), (-0.188, -0.018), (-0.146, -0.008)])), '#f0a030', bevel=0.006, gloss=0.4, shadow=0, outline=0.55, ow=0.007)
    cv.over('#2a2a30', ell(*q([(-0.118, -0.030)])[0], 0.0085))
    tw = q([(-0.186, -0.014), (-0.196, 0.020), (-0.186, 0.055)])
    cv.over('#3a8a3a', line(tw, 0.009))
    for a, b, an in ((-0.205, 0.012, 200), (-0.176, 0.026, 330), (-0.202, 0.044, 215), (-0.176, 0.056, 320)):
        x, y = q([(a, b)])[0]
        cv.shape(rot(ell(x, y, 0.020, 0.009), an, x, y), '#4fb04a', bevel=0.005, gloss=0.3, shadow=0, outline=0.55, ow=0.006)
    # --- heads, arms and hands above the table
    for i, ((coat, hair, skin), a) in enumerate(zip(F, seats)):
        x, y = P(0.362, a)

        def f(c, coat=coat, skin=skin, hair=hair, i=i):
            for g in (-1, 1):
                c.shape(ell(0.5 + g * 0.040, 0.5 - 0.108, 0.0165), skin, bevel=0.008, gloss=0.2, shadow=0.2, outline=0.55, ow=0.007)
                c.shape(KP.tube([(0.5 + g * 0.082, 0.5 - 0.004), (0.5 + g * 0.078, 0.5 - 0.058), (0.5 + g * 0.046, 0.5 - 0.096)], [0.040, 0.036, 0.030]), coat, bevel=0.012, gloss=0.2, shadow=0.25, outline=0.6)
            c.shape(ell(0.5, 0.5 - 0.022, 0.048, 0.052), hair, bevel=0.028, gloss=0.5, shadow=0.35, outline=0.65)
            if i in (1, 5):                                                    # a knot of hair, a bald crown, a cap
                c.shape(ell(0.5, 0.5 + 0.018, 0.024), lighten(hair, 0.12), bevel=0.012, gloss=0.5, shadow=0.2, outline=0.55)
            if i == 3:
                c.shape(ell(0.5, 0.5 - 0.024, 0.030, 0.032), skin, bevel=0.016, gloss=0.5, shadow=0, outline=0.4)
            if i == 6:
                c.shape(ell(0.5, 0.5 - 0.022, 0.040, 0.044), '#ffffff', bevel=0.020, gloss=0.4, shadow=0.1, outline=0.55)
        sprite(cv, f, -a + 90, (x, y))
    return fin(cv, 'steel')


def pained(c, x, y, r, skin, hair, style='short', d=0.0):
    """toon_head with the eyes squeezed shut and the teeth clenched."""
    hm = toon_head(c, x, y, r, skin, hair, style, 'none', d)
    fx = x + 0.18 * d * r
    c.over(skin, ell(fx, y + 0.03 * r, 0.62 * r, 0.24 * r) * hm)                                                                  # wipe the open eyes away
    c.over(skin, ell(fx, y + 0.52 * r, 0.36 * r, 0.14 * r) * hm)
    dk, w = '#2c1512', max(0.008, 0.15 * r)
    for g in (-1, 1):                                                         # > <
        c.over(dk, line([(fx + g * 0.60 * r, y - 0.16 * r), (fx + g * 0.24 * r, y + 0.04 * r), (fx + g * 0.60 * r, y + 0.20 * r)], w))
        c.over(dk, line([(fx + g * 0.62 * r, y - 0.42 * r), (fx + g * 0.20 * r, y - 0.24 * r)], w * 0.9) * 0.85)
    m = rrect(fx - 0.38 * r, y + 0.42 * r, fx + 0.38 * r, y + 0.74 * r, 0.12 * r)
    c.over(dk, m)
    c.over('#ffffff', rrect(fx - 0.31 * r, y + 0.48 * r, fx + 0.31 * r, y + 0.68 * r, 0.08 * r))
    for q in (-0.12, 0.12):
        c.over(dk, line([(fx + q * r, y + 0.46 * r), (fx + q * r, y + 0.70 * r)], 0.05 * r) * 0.8)
    return hm


@reg
def fb9_picoscale_lab():
    """a nucleus of red and blue balls hangs in the crossing of four thin laser beams"""
    cv = Canvas(7345)
    cv.fill(rgrad(0.5, 0.5, 0.74, '#3c1250', '#04030a', 0.75))
    cx, cy = 0.5, 0.5
    ru, cy_ = '#ff2448', '#22dcff'
    B = [(-135, cy_), (-45, ru), (45, cy_), (135, ru)]
    for r in (0.245, 0.315, 0.385):                                           # soft interference rings round the focus
        cv.add('#8a4ad8', ring(cx, cy, r, r, 0.012, soft=3) * 0.22)
    for a, c in B:
        p = pol(cx, cy, 0.50, a)
        beam(cv, [p, (cx, cy)], c, 0.020, glow=0.034)
        cv.add(c, blur(poly([pol(cx, cy, 0.42, a - 3.6), pol(cx, cy, 0.42, a + 3.6), (cx, cy)]), 0.010) * 0.6)
    cv.glow(ell(cx, cy, 0.175), '#ffb0ff', 0.07, 0.8)
    # --- the nucleus
    N, R_, r, P = 24, 0.140, 0.072, []
    for i in range(N):
        z = 1 - 2 * (i + 0.5) / N
        a = i * 2.399963 + 0.5
        q = math.sqrt(1 - z * z)
        j = 1.0 + 0.10 * (cv.rng.random() - 0.5)
        P.append((q * math.cos(a) * j, z * j, q * math.sin(a) * j, i))
    for x, y, z, i in sorted(P, key=lambda p: p[2]):
        if z < -0.45:
            continue
        col = '#ff2f3e' if (i * 7 // 3) % 2 else '#2f74ff'
        k_ = 0.5 + 0.5 * z
        lit_ball(cv, cx + R_ * x, cy + R_ * y, r * (0.93 + 0.09 * z), darken(col, 0.30 * (1 - k_)), spec=0.85, amb=0.26, sh=0.30, ol=0.75, ow=0.010)
    for a, c in B:                                                            # laser light on the outer balls
        p = pol(cx, cy, 0.185, a)
        cv.add(c, blur(ell(p[0], p[1], 0.030), 0.014) * 0.9)
        cv.add('#ffffff', blur(ell(p[0], p[1], 0.014), 0.006) * 0.8)
    # --- the four lens barrels
    for a, c in B:
        p = pol(cx, cy, 0.485, a)
        f = T(p[0], p[1], -(a + 180))
        cv.shape(lpoly(f, [(-0.20, -0.082), (0.010, -0.082), (0.010, 0.082), (-0.20, 0.082)]), '#8b98aa', bevel=0.028, gloss=0.8, shadow=0.45, outline=0.75)
        cv.shape(lpoly(f, [(0.004, -0.070), (0.072, -0.042), (0.072, 0.042), (0.004, 0.070)]), '#dfe6ee', bevel=0.020, gloss=0.9, shadow=0.3, outline=0.7)
        cv.shape(lpoly(f, [(-0.010, -0.090), (0.014, -0.090), (0.014, 0.090), (-0.010, 0.090)]), '#e8b04a', bevel=0.010, gloss=0.9, shadow=0.2, outline=0.65)
        q = lell(f, 0.076, 0.0, 0.016, 0.034)
        cv.glow(q, c, 0.02, 0.9)
        cv.over(lighten(c, 0.65), q)
    return fin(cv, 'steel')


def frosty_tank(cv, x, hw, y0, y1, stops, liq, lv):
    """A tall cryogenic tank with a sight glass and a cap of frost."""
    m = rrect(x - hw, y0, x + hw, y1, hw * 0.92)
    cv.glow(m, liq, 0.055, 0.7)
    cv.shape(m, ramp((XN - x) / hw, stops), bevel=0.016, gloss=0.35, shadow=0.4, outline=0.75, grad=0.12)
    g = rrect(x - 0.036, y0 + 0.235, x + 0.036, y1 - 0.165, 0.036)
    cv.shape(rrect(x - 0.050, y0 + 0.221, x + 0.050, y1 - 0.151, 0.050), '#d5dee6', bevel=0.010, gloss=0.8, shadow=0.2, outline=0.6)
    cv.over('#06121c', g)
    q = g * (YN > lv)
    cv.glow(q, liq, 0.022, 0.9)
    cv.over(vgrad(lighten(liq, 0.70), liq, lv, y1 - 0.165), q)
    for i in range(4):
        cv.add('#ffffff', ell(x + 0.016 * (-1) ** i, lv + 0.045 + 0.050 * i, 0.0075) * q * 0.7)
    cv.add('#ffffff', line([(x - 0.022, y0 + 0.265), (x - 0.022, y1 - 0.200)], 0.009) * 0.40)
    for y in (y0 + 0.180, y1 - 0.115):
        cv.shape(rrect(x - hw - 0.010, y - 0.016, x + hw + 0.010, y + 0.016, 0.008), '#c4ced8', bevel=0.010, gloss=0.8, shadow=0.3, outline=0.65)
    n = noise(cv.rng, 11, 4)                                                  # frost: thick on the dome, thin down the sides
    d = (YN - y0) / 0.150 + 0.55 * (1 - ((XN - x) / hw) ** 2)
    fr = smooth(0.42, 0.52, n * 0.9 + 1.10 - d) * m
    cv.shape(fr, '#ffffff', bevel=0.007, gloss=0.3, shadow=0.15, outline=0.35, ow=0.007, grad=0)
    lo = smooth(0.50, 0.60, n * 0.9 + 0.30 - (y1 - YN) / 0.10) * m
    cv.shape(lo, '#e4f4ff', bevel=0.010, gloss=0.3, shadow=0.1, outline=0.3, ow=0.006)


@reg
def fb11_fusion_tender_dock():
    """a small tanker drinks between two frosty tanks, one blue, one green; thin vapour"""
    cv = Canvas(7346)
    K.space(cv, '#050914', neb='#0e2a3a', nstars=70)
    cv.add('#1a5cff', blur(ell(0.12, 0.50, 0.24, 0.42), 0.10) * 0.45)
    cv.add('#18d060', blur(ell(0.88, 0.50, 0.24, 0.42), 0.10) * 0.38)
    # gantry behind
    for y in (0.205, 0.840):
        cv.shape(lattice_m((0.18, y), (0.82, y), 0.052, 0.052, 9, 0.012), '#8b97a6', bevel=0.005, gloss=0.4, shadow=0.2, outline=0.6, ow=0.008)
    frosty_tank(cv, 0.210, 0.122, 0.110, 0.900, [(-1, '#5aa8f4'), (-0.45, '#d4ecff'), (0.05, '#4a94ec'), (1, '#123c8a')], '#2a8cff', 0.430)
    frosty_tank(cv, 0.790, 0.122, 0.110, 0.900, [(-1, '#6ad87a'), (-0.45, '#d8ffd8'), (0.05, '#3cb858'), (1, '#0c5a2a')], '#2aff6a', 0.530)
    # --- the tanker: pointed cab, fat white tank, engine and fins
    x = 0.5
    cv.shape(poly([(x - 0.034, 0.735), (x + 0.034, 0.735), (x + 0.062, 0.808), (x - 0.062, 0.808)]), '#5a6676', bevel=0.014, gloss=0.6, shadow=0.3, outline=0.75)
    for g in (-1, 1):
        cv.shape(poly([(x + g * 0.070, 0.665), (x + g * 0.134, 0.765), (x + g * 0.134, 0.800), (x + g * 0.060, 0.745)]), '#e8501a', bevel=0.010, gloss=0.6, shadow=0.3, outline=0.75)
    cv.shape(rrect(x - 0.096, 0.455, x + 0.096, 0.750, 0.045), hgrad('#ffffff', '#a4b0be', x - 0.09, x + 0.09), bevel=0.028, gloss=0.6, shadow=0.45, outline=0.8)
    bd = rrect(x - 0.092, 0.455, x + 0.092, 0.750, 0.043)
    for y in (0.520, 0.690):
        cv.over('#ff7a1a', rect(x - 0.096, y - 0.011, x + 0.096, y + 0.011) * bd)
    cv.shape(ell(x, 0.605, 0.050), '#24303e', bevel=0.010, gloss=0.5, shadow=0.1, outline=0.6)                                      # it drinks blue and green
    cv.over('#4aa4ff', ell(x, 0.605, 0.038) * (XN < x - 0.004))
    cv.over('#4ae07a', ell(x, 0.605, 0.038) * (XN > x + 0.004))
    cab = KP.curve_m([(x - 0.088, 0.470), (x - 0.084, 0.395), (x - 0.056, 0.310), (x - 0.018, 0.248), (x, 0.236), (x + 0.018, 0.248), (x + 0.056, 0.310), (x + 0.084, 0.395), (x + 0.088, 0.470), (x, 0.482)])
    cv.shape(cab, '#ff8a22', bevel=0.032, gloss=0.8, shadow=0.35, outline=0.8)
    for g in (-1, 1):
        cv.shape(poly([(x + g * 0.007, 0.345), (x + g * 0.036, 0.353), (x + g * 0.056, 0.410), (x + g * 0.007, 0.410)]), '#16294a', bevel=0.007, gloss=0.9, shadow=0, outline=0.6, ow=0.007)
        cv.add('#a8dcff', line([(x + g * 0.030 - 0.010, 0.366), (x + g * 0.030 - 0.012, 0.390)], 0.009) * 0.75)
    # --- hoses hang between the valves of the tanks and the ship
    for g in (-1, 1):
        cv.shape(KP.tube([(x + g * 0.150, 0.555), (x + g * 0.152, 0.640), (x + g * 0.132, 0.676), (x + g * 0.112, 0.640), (x + g * 0.108, 0.585)], [0.024] * 5, 0.25), '#ffc83a', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.8)
        cv.shape(rrect(x + g * 0.152 - 0.020, 0.505, x + g * 0.152 + 0.020, 0.560, 0.008), '#dfe6ec', bevel=0.010, gloss=0.8, shadow=0.25, outline=0.75)
        cv.shape(rrect(x + g * 0.104 - 0.018, 0.548, x + g * 0.104 + 0.018, 0.592, 0.008), '#dfe6ec', bevel=0.010, gloss=0.8, shadow=0.25, outline=0.75)
    # --- vapour from the couplings
    for g in (-1, 1):
        K.puff(cv, x + g * 0.150, 0.480, s=0.044, n=5, col='#ffffff', drift=(-g * 0.004, -0.054), a=0.85)
        K.puff(cv, x + g * 0.150, 0.705, s=0.030, n=4, col='#ffffff', drift=(g * 0.002, 0.036), a=0.65)
    return fin(cv, 'steel')


@reg
def fb11_low_albedo_hull_shop():
    """a robot arm sprays a white ship black: the half that is done has vanished among the stars"""
    cv = Canvas(7347)
    K.space(cv, '#0c1a48', neb='#2a55b0', nstars=170, neb2='#4a3090')
    back = cv.img.copy()
    A = 12.0
    ox, oy = 0.50, 0.595
    f = T(ox, oy, A)
    lu, lv_ = local(ox, oy, A)
    parts = []

    def part(m, col, bv=0.014, gl=0.6, sd=0.3):
        cv.shape(m, col, bevel=bv, gloss=gl, shadow=sd, outline=0.75)
        parts.append(m)
    part(lpoly(f, [(-0.395, -0.060), (-0.460, -0.092), (-0.460, 0.092), (-0.395, 0.060)]), '#6a7686')
    part(lpoly(f, [(-0.160, -0.100), (-0.340, -0.300), (-0.430, -0.300), (-0.385, -0.080)]), '#ffffff')                            # tail fin
    part(lpoly(f, [(0.180, 0.085), (-0.110, 0.300), (-0.240, 0.300), (-0.160, 0.080)]), '#cfd8e4')                                 # wing
    hull = KP.curve_m([f(-0.410, -0.070), f(-0.30, -0.122), f(-0.05, -0.145), f(0.18, -0.126), f(0.33, -0.076), f(0.425, -0.012), f(0.440, 0.018), f(0.40, 0.054), f(0.25, 0.102), f(0.0, 0.128), f(-0.28, 0.112), f(-0.410, 0.070)])
    part(hull, '#ffffff', 0.060, 0.8, 0.4)
    cv.over('#e23a2e', hull * smooth(0.062, 0.068, lv_ + 0.05 * lu) * smooth(0.094, 0.088, lv_ + 0.05 * lu) * 0.95)
    cv.shape(KP.curve_m([f(0.225, -0.092), f(0.315, -0.064), f(0.365, -0.028), f(0.290, -0.020), f(0.205, -0.038)]), '#1c3a66', bevel=0.012, gloss=0.9, shadow=0, outline=0.6)
    for u in (0.075, 0.140, 0.205):
        cv.shape(lell(f, u, 0.004, 0.0225, 0.0225), '#24476e', bevel=0.008, gloss=0.9, shadow=0, outline=0.55, ow=0.007)
    # --- the paint: glossy black at the wet edge, then nothing but sky
    n = noise(cv.rng, 9, 3)
    edge_ = 0.000 + 0.060 * (n - 0.5) + 0.030 * np.sin(lv_ * 42)
    done = smooth(0.006, -0.006, lu - edge_)
    ship = np.clip(union(*parts), 0, 1)
    wet = np.clip(1 - (edge_ - lu) / 0.19, 0, 1) ** 0.9
    pm = (ship * done)[..., None]
    blk = np.clip(cv.img * 0.07 + C('#07080d') * 0.8, 0, 1)
    fill_ = back * (1 - wet[..., None]) + blk * wet[..., None]
    cv.img = (cv.img * (1 - pm) + fill_ * pm).astype(np.float32)
    rim = np.clip(ship - blur(ship, 0.004), 0, 1) * done
    cv.add('#7aa4ec', np.clip(rim * 2.8, 0, 1) * 0.58)
    cv.add('#c8dcff', blur(KP.tube([f(-0.17, -0.090), f(-0.09, -0.102), f(-0.035, -0.104)], [0.006, 0.020, 0.014]), 0.004) * hull * 0.7)     # shine on the wet paint
    for u, v, r in ((0.050, -0.040, 0.013), (0.062, 0.050, 0.009), (0.045, 0.024, 0.008)):                                          # splashes
        cv.over('#07080d', lell(f, u, v, r, r))
    # --- the spray: a grey-blue fan in the vacuum, a black cloud on the white hull
    nz = (0.560, 0.318)
    a0, a1 = f(-0.045, -0.125), f(0.080, -0.110)
    cone = poly([(nz[0] - 0.010, nz[1]), (nz[0] + 0.010, nz[1]), a1, a0])
    sp = 0.72 + 0.56 * noise(cv.rng, 60, 2)
    cv.over('#9fb4dc', np.clip(blur(cone, 0.006) * (1 - hull) * sp * 0.62, 0, 1).astype(np.float32))
    cv.over('#07080d', blur(lell(f, 0.020, -0.098, 0.066, 0.034), 0.014) * hull * 0.95)
    # --- the arm
    P = [(0.930, 0.075), (0.790, 0.235), (0.655, 0.115), (0.558, 0.225)]
    or_, dk = '#ff9a1e', '#39424e'
    for a, b, w0, w1 in ((P[0], P[1], 0.086, 0.070), (P[1], P[2], 0.070, 0.056), (P[2], P[3], 0.056, 0.046)):
        cv.shape(KP.tube([a, b], [w0, w1]), or_, bevel=0.018, gloss=0.6, shadow=0.45, outline=0.75)
    for p, r in ((P[1], 0.048), (P[2], 0.040), (P[3], 0.032)):
        cv.shape(ell(p[0], p[1], r), dk, bevel=0.014, gloss=0.6, shadow=0.25, outline=0.7)
        cv.shape(ell(p[0], p[1], r * 0.45), '#d8dee6', bevel=0.008, gloss=0.8, shadow=0, outline=0.6)
    cv.shape(poly([(nz[0] - 0.040, nz[1] - 0.064), (nz[0] + 0.040, nz[1] - 0.064), (nz[0] + 0.018, nz[1] + 0.008), (nz[0] - 0.018, nz[1] + 0.008)]), '#e4e9ee', bevel=0.012, gloss=0.8, shadow=0.35, outline=0.75)
    return fin(cv, 'steel')


@reg
def fb11_neurometrics_suite():
    """a crew member in a cap of electrodes; four coloured brain waves run off behind"""
    cv = Canvas(7348)
    cv.fill(rgrad(0.62, 0.45, 0.85, '#24407a', '#060a18', 0.9))
    for i in range(1, 9):                                                     # faint grid of the recorder
        cv.add('#4a7ad8', rect(-0.3, i / 9 - 0.002, 1.3, i / 9 + 0.002) * 0.22)
        cv.add('#4a7ad8', rect(i / 9 - 0.002, -0.3, i / 9 + 0.002, 1.3) * 0.22)
    # --- the waves: each electrode has its own rhythm
    L = [('#ff4a4a', 0.205, 0.560, 0.250, lambda x: 0.050 * math.sin(x * 26)),
         ('#ffd02a', 0.365, 0.470, 0.340, lambda x: 0.055 * math.sin(x * 74) * (0.35 + 0.65 * abs(math.sin(x * 9)))),
         ('#3ae87a', 0.545, 0.455, 0.440, lambda x: 0.070 * math.exp(-((x * 5.2) % 1.0 - 0.5) ** 2 * 160) - 0.030 * math.exp(-((x * 5.2) % 1.0 - 0.68) ** 2 * 160)),
         ('#3ab8ff', 0.735, 0.480, 0.540, lambda x: 0.034 * math.sin(x * 40) + 0.024 * math.sin(x * 93))]
    for col, y, xe, ye, fn in L:
        pts = [(x, y - fn(x)) for x in np.linspace(-0.05, 0.36, 150)]
        x0, y0 = pts[-1]
        for t in np.linspace(0, 1, 16)[1:]:
            s_ = t * t * (3 - 2 * t)
            pts.append((x0 + (xe - x0) * t, y0 + (ye - y0) * s_))
        m = line(pts, 0.017)
        cv.glow(m, col, 0.022, 1.0)
        cv.over(lighten(col, 0.35), m)
    # --- the head, in profile to the right
    skin = '#c98a62'
    O = [(0.500, 1.02), (0.505, 0.860), (0.470, 0.760), (0.430, 0.640), (0.420, 0.500), (0.440, 0.350), (0.515, 0.225), (0.630, 0.170), (0.745, 0.190), (0.825, 0.270), (0.852, 0.365), (0.846, 0.420)]
    face_ = [(0.852, 0.365), (0.846, 0.410), (0.858, 0.440), (0.892, 0.505), (0.902, 0.530), (0.884, 0.548), (0.860, 0.553), (0.866, 0.575), (0.880, 0.596), (0.866, 0.612), (0.878, 0.632), (0.868, 0.655), (0.852, 0.662), (0.856, 0.690), (0.846, 0.730), (0.808, 0.752),
             (0.745, 0.748), (0.715, 0.765), (0.712, 0.840), (0.735, 1.02)]
    body = KP.curve_m([(0.30, 1.06), (0.36, 0.925), (0.500, 0.860), (0.600, 0.900), (0.730, 0.870), (0.860, 0.935), (0.930, 1.06)])
    hm = KP.curve_m(O[:-2] + face_, n=5)
    cv.shape(hm, skin, bevel=0.085, gloss=0.18, shadow=0.45, outline=0.7)
    cv.shape(body, '#f0f4f8', bevel=0.030, gloss=0.3, shadow=0.35, outline=0.65)
    cv.over('#ff8a1a', KP.tube([(0.470, 0.905), (0.600, 0.945), (0.750, 0.905)], [0.030, 0.036, 0.030]) * body)
    warm = np.clip(C(skin) * np.float32([1.10, 0.68, 0.60]), 0, 1)
    cv.over(warm, blur(ell(0.775, 0.590, 0.040, 0.034), 0.020) * hm * 0.30)
    cv.mul(blur(ell(0.830, 0.440, 0.050, 0.028), 0.014) * hm, 0.32)           # socket
    cv.over('#fbf6ee', KP.curve_m([(0.796, 0.466), (0.820, 0.447), (0.848, 0.455), (0.846, 0.476), (0.818, 0.481)]) * hm)
    cv.over('#23405e', ell(0.8365, 0.4635, 0.0125, 0.0155) * hm)
    cv.over('#0c0a10', ell(0.8385, 0.4635, 0.0065, 0.0085) * hm)
    cv.over('#2c1512', KP.tube([(0.790, 0.462), (0.818, 0.442), (0.852, 0.449)], [0.006, 0.012, 0.008]) * hm)
    cv.over('#2c1814', KP.tube([(0.782, 0.418), (0.820, 0.398), (0.853, 0.408)], [0.010, 0.020, 0.010]) * hm)
    cv.over('#4a1812', KP.tube([(0.806, 0.606), (0.838, 0.611), (0.872, 0.610)], [0.006, 0.012, 0.010]) * hm * 0.95)
    cv.mul(KP.tube([(0.862, 0.536), (0.850, 0.522), (0.858, 0.508)], [0.006, 0.010, 0.006]) * hm, 0.45)
    ear = KP.curve_m([(0.612, 0.470), (0.640, 0.445), (0.668, 0.465), (0.662, 0.520), (0.640, 0.565), (0.618, 0.550)])
    cv.shape(ear, lighten(skin, 0.05), bevel=0.016, gloss=0.15, shadow=0.25, outline=0.6)
    cv.mul(arc(0.642, 0.505, 0.014, 0.028, 150, 400, 0.008), 0.4)
    # --- the cap
    cap = KP.curve_m([(0.842, 0.372), (0.780, 0.372), (0.700, 0.392), (0.672, 0.432), (0.610, 0.440), (0.590, 0.520), (0.560, 0.610), (0.480, 0.655), (0.428, 0.645), (0.405, 0.500), (0.426, 0.335), (0.506, 0.203), (0.630, 0.146), (0.757, 0.168), (0.840, 0.255), (0.868, 0.362)])
    cv.shape(cap, '#eef3fa', bevel=0.050, gloss=0.5, shadow=0.3, outline=0.75)
    cv.shape(KP.tube([(0.640, 0.440), (0.650, 0.600), (0.735, 0.752)], [0.020, 0.020, 0.018], 0.2), '#dbe3ec', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55, ow=0.007)     # chin strap
    E = [('#ff4a4a', 0.560, 0.250), ('#ffd02a', 0.470, 0.340), ('#3ae87a', 0.455, 0.440), ('#3ab8ff', 0.480, 0.540), ('#ff4a4a', 0.690, 0.215), ('#ffd02a', 0.620, 0.340), ('#3ae87a', 0.785, 0.300), ('#3ab8ff', 0.548, 0.455)]
    for a, b in ((4, 0), (6, 4), (5, 1), (7, 3)):
        cv.over('#7a8798', line([E[a][1:], E[b][1:]], 0.0085) * 0.9)
    for col, x, y in E:
        cv.shape(ell(x, y, 0.033), '#4a5668', bevel=0.010, gloss=0.6, shadow=0.25, outline=0.7)
        cv.glow(ell(x, y, 0.018), col, 0.016, 0.7)
        cv.shape(ell(x, y, 0.021), col, bevel=0.010, gloss=0.8, shadow=0, outline=0.4, ow=0.005)
    return fin(cv, 'steel')


@reg
def fb11_freefall_physiology_clinic():
    """somebody runs along the wall on a treadmill, elastic straps hold them down; a big white thigh bone on the display"""
    cv = Canvas(7349)
    cv.fill(vgrad('#cfe8f8', '#7fb2d8'))
    for x in (0.36, 0.62, 0.88):                                              # wall panels
        cv.mul(rect(x - 0.004, -0.1, x + 0.004, 1.1), 0.22)
        cv.add('#ffffff', rect(x + 0.004, -0.1, x + 0.010, 1.1) * 0.30)
    cv.mul(rect(-0.1, 0.480, 1.1, 0.488), 0.22)
    # --- the display
    x0, y0, x1, y1 = 0.315, 0.085, 0.925, 0.425
    cv.shape(rrect(x0, y0, x1, y1, 0.030), '#eef4f8', bevel=0.016, gloss=0.6, shadow=0.45, outline=0.7)
    sc = rrect(x0 + 0.026, y0 + 0.026, x1 - 0.026, y1 - 0.026, 0.016)
    cv.shape(sc, rgrad(0.62, 0.25, 0.36, '#2a86e8', '#0a2c6e', 1.0), bevel=0.008, depth=-0.8, gloss=0.2, shadow=0, outline=0.5)
    for i in range(1, 8):
        cv.add('#7ac4ff', rect(x0 + i * 0.077, y0, x0 + i * 0.077 + 0.004, y1) * sc * 0.28)
    for i in range(1, 5):
        cv.add('#7ac4ff', rect(x0, y0 + i * 0.070, x1, y0 + i * 0.070 + 0.004) * sc * 0.28)
    b = T(0.620, 0.255, 9)
    k_ = 1.0
    bone = union(KP.tube([b(-0.165, 0.004), b(-0.05, -0.008), b(0.08, -0.004), b(0.175, 0.006)], [0.066, 0.050, 0.052, 0.080], 0.1),
                 lell(b, -0.235, -0.066, 0.043, 0.043), KP.tube([b(-0.232, -0.060), b(-0.160, 0.000)], [0.050, 0.064]), lell(b, -0.196, 0.030, 0.042, 0.040),
                 lell(b, 0.212, -0.036, 0.050, 0.042), lell(b, 0.212, 0.044, 0.050, 0.042))
    cv.glow(bone, '#a8e0ff', 0.03, 0.8)
    cv.shape(bone, '#ffffff', bevel=0.026, gloss=0.4, shadow=0.35, outline=0.7)
    # --- the treadmill stands on the wall
    cv.shape(rrect(-0.06, 0.330, 0.200, 0.950, 0.030), '#dfe8ef', bevel=0.016, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.140, 0.395, 0.222, 0.905, 0.040), '#303a48', bevel=0.014, gloss=0.4, shadow=0.3, outline=0.7)
    for y in (0.435, 0.865):
        cv.shape(ell(0.181, y, 0.031), '#aeb9c6', bevel=0.012, gloss=0.8, shadow=0, outline=0.6)
    for i in range(6):
        cv.add('#8a9ab0', rect(0.207, 0.485 + i * 0.062, 0.222, 0.503 + i * 0.062) * 0.8)
    s = 0.56
    wx, wy = 0.468, 0.665                                                     # the waist

    def runner(c):
        J = acro({'h': (0.045, -0.385), 'n': (0.02, -0.245), 'p': (0, 0.04), 'a1s': (0.0, -0.205), 'a2s': (0.03, -0.205), 'a1': [(-0.155, -0.080), (-0.050, 0.040)], 'a2': [(0.165, -0.105), (0.225, -0.265)],
                  'l1': [(0.190, 0.150), (0.105, 0.330)], 'l2': [(-0.060, 0.265), (-0.200, 0.430)]}, s)
        KP.fig(c, J, s, '#ff7a1e', legc='#24467e', skin='#e0a47a', feet='#ffffff', tw=0.24, aw=0.082, lw=0.108, head=False,
               before=lambda: c.shape(KP.tube([(J['n'][0], J['n'][1] + 0.02), (J['h'][0], J['h'][1] + 0.03)], [0.045, 0.042]), '#d0946a', bevel=0.010, gloss=0.1, shadow=0, outline=0.5))
        c.shape(KP.tube([(0.5 - 0.066, 0.5 - 0.006), (0.5 + 0.066, 0.5 + 0.010)], [0.040, 0.040]), '#ffd21e', bevel=0.010, gloss=0.4, shadow=0.2, outline=0.65)        # harness belt
        toon_head(c, *J['h'], 0.112 * s, '#e0a47a', '#7a3a1a', 'short', 'laugh', 0.8)
        c.shape(KP.tube([(J['h'][0] - 0.060, J['h'][1] - 0.028), (J['h'][0], J['h'][1] - 0.042), (J['h'][0] + 0.062, J['h'][1] - 0.026)], [0.016, 0.020, 0.016]), '#ffffff', bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5, ow=0.006)

    def strap(ye):                                                            # stretched elastic: thin in the middle, with a zigzag of threads
        p0, p1 = (wx - 0.010, wy + (0.050 if ye > wy else -0.050)), (0.205, ye)
        cv.shape(KP.tube([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], [0.030, 0.021, 0.030], 0), '#e82a5a', bevel=0.007, gloss=0.4, shadow=0.35, outline=0.7)
        cv.shape(ell(p1[0], p1[1], 0.024), '#f4f7fa', bevel=0.009, gloss=0.7, shadow=0.2, outline=0.65)
    strap(0.400)
    strap(0.930)
    sprite(cv, runner, -90, (wx, wy), flip=True)
    return fin(cv, 'steel')


@reg
def fb11_lunar_transfer_terminal():
    """a busy docking tower with three different ships before a very large, bright Moon"""
    cv = Canvas(7350)
    K.space(cv, '#070b1a', neb='#1a2c58', nstars=60)
    cv.glow(ell(0.53, 0.50, 0.42), '#dfe8ff', 0.05, 0.8)
    K.planet(cv, 0.53, 0.50, 0.425, 'moon', light=(-0.30, -0.35))
    m = ell(0.53, 0.50, 0.425)[..., None]
    cv.img = (cv.img * (1 - m) + np.clip((cv.img - 0.30) * 1.25 + 0.66, 0, 1) * np.float32([0.98, 0.985, 1.0]) * m).astype(np.float32)          # full Moon: bright, the craters stay
    x = 0.500
    stl, dks = '#4a5a74', '#323e54'

    def red(px, py, r=0.017):
        cv.glow(ell(px, py, r), '#ff2a1a', 0.030, 1.2)
        cv.shape(ell(px, py, r * 1.15), '#ff3422', bevel=0.006, gloss=0.8, shadow=0.1, outline=0.6, ow=0.006)
        cv.over('#ffe0d8', ell(px - r * 0.3, py - r * 0.35, r * 0.40))
    # --- arms
    for y, x1 in ((0.300, 0.800), (0.440, 0.215), (0.735, 0.800)):
        cv.shape(lattice_m((x, y), (x1, y), 0.050, 0.040, 5, 0.014), dks, bevel=0.005, gloss=0.5, shadow=0.3, outline=0.7, ow=0.008)
    # --- the tower
    cv.shape(line([(x, 0.130), (x, 0.060)], 0.016), dks, bevel=0.005, gloss=0.4, shadow=0.1, outline=0.6)
    for y0, y1, hw in ((0.800, 1.050, 0.075), (0.600, 0.800, 0.062), (0.500, 0.600, 0.080), (0.360, 0.500, 0.060), (0.230, 0.360, 0.078), (0.125, 0.230, 0.052)):
        cv.shape(rrect(x - hw, y0 + 0.003, x + hw, y1 - 0.003, 0.018), hgrad(lighten(stl, 0.40), darken(stl, 0.40), x - hw, x + hw), bevel=0.014, gloss=0.6, shadow=0.35, outline=0.8)
    for y, n in ((0.278, 3), (0.316, 3), (0.545, 3), (0.660, 2), (0.705, 2), (0.860, 3), (0.430, 2)):
        for i in range(n):
            q = x + (i - (n - 1) / 2) * 0.042
            cv.over('#ffe07a', rrect(q - 0.0135, y - 0.0115, q + 0.0135, y + 0.0115, 0.003))
    # --- ship one: a round lander on its legs
    sx, sy, r = 0.205, 0.430, 0.112
    for g in (-1, 1):
        cv.shape(KP.tube([(sx + g * 0.050, sy + 0.080), (sx + g * 0.098, sy + 0.175)], [0.022, 0.018], 0), '#6a788e', bevel=0.006, gloss=0.7, shadow=0.25, outline=0.75)
        cv.shape(ell(sx + g * 0.102, sy + 0.185, 0.034, 0.013), '#8a98ae', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.75)
    cv.shape(poly([(sx - 0.034, sy + 0.098), (sx + 0.034, sy + 0.098), (sx + 0.056, sy + 0.150), (sx - 0.056, sy + 0.150)]), '#4a5668', bevel=0.010, gloss=0.6, shadow=0.25, outline=0.75)
    cv.shape(line([(sx, sy - 0.110), (sx, sy - 0.175)], 0.013), dks, bevel=0.004, gloss=0.4, shadow=0.1, outline=0.6)
    lit_ball(cv, sx, sy, r, '#f28a1c', spec=0.8, amb=0.32, sh=0.40, ol=0.85, ow=0.010)
    b = ell(sx, sy, r)
    cv.over('#fff4e0', b * smooth(-0.030, -0.024, YN - sy - 0.030 * np.sqrt(np.clip(1 - ((XN - sx) / r) ** 2, 0, 1)) + 0.016) * smooth(0.036, 0.030, YN - sy - 0.030 * np.sqrt(np.clip(1 - ((XN - sx) / r) ** 2, 0, 1)) + 0.016) * 0.92)
    for q in (-0.066, 0.0, 0.066):
        y = sy - 0.010 + 0.030 * math.sqrt(1 - (q / r) ** 2)
        cv.shape(ell(sx + q, y, 0.021 if q == 0 else 0.017, 0.021), '#16305a', bevel=0.007, gloss=0.9, shadow=0, outline=0.6, ow=0.006)
    # --- ship two: a winged ferry
    sx, sy = 0.790, 0.330
    for g in (-1, 1):
        cv.shape(poly([(sx + g * 0.030, sy - 0.060), (sx + g * 0.130, sy + 0.115), (sx + g * 0.130, sy + 0.158), (sx + g * 0.030, sy + 0.128)]), '#d2281e', bevel=0.010, gloss=0.6, shadow=0.35, outline=0.8)
    cv.shape(poly([(sx - 0.030, sy + 0.150), (sx + 0.030, sy + 0.150), (sx + 0.042, sy + 0.195), (sx - 0.042, sy + 0.195)]), '#4a5668', bevel=0.010, gloss=0.6, shadow=0.25, outline=0.75)
    cv.shape(KP.curve_m([(sx, sy - 0.235), (sx + 0.030, sy - 0.175), (sx + 0.050, sy - 0.080), (sx + 0.052, sy + 0.060), (sx + 0.042, sy + 0.155), (sx, sy + 0.165), (sx - 0.042, sy + 0.155), (sx - 0.052, sy + 0.060), (sx - 0.050, sy - 0.080), (sx - 0.030, sy - 0.175)]),
             '#2f6fc8', bevel=0.030, gloss=0.8, shadow=0.35, outline=0.85)
    cv.shape(KP.curve_m([(sx - 0.030, sy - 0.115), (sx, sy - 0.155), (sx + 0.030, sy - 0.115), (sx, sy - 0.100)]), '#ffe9a8', bevel=0.008, gloss=0.9, shadow=0, outline=0.6)
    for q in (-0.035, 0.020, 0.075):
        cv.over('#ffffff', ell(sx, sy + q, 0.0140))
    # --- ship three: a freighter with coloured boxes, it lies along its arm
    sx, sy = 0.795, 0.750
    cv.shape(rect(sx - 0.115, sy - 0.012, sx + 0.120, sy + 0.012), dks, bevel=0.006, gloss=0.4, shadow=0.3, outline=0.7)
    for i, c in enumerate(('#2f7fd8', '#f0b81e', '#2f9a5a')):
        for g in (-1, 1):
            cv.shape(rect(sx - 0.105 + i * 0.064, sy + (0.010 if g > 0 else -0.076), sx - 0.045 + i * 0.064, sy + (0.076 if g > 0 else -0.010)), c if g < 0 else ('#d8462a', '#1f9a9a', '#7a42b8')[i], bevel=0.009, gloss=0.4, shadow=0.25, outline=0.8)
    cv.shape(KP.curve_m([(sx + 0.086, sy - 0.052), (sx + 0.120, sy - 0.038), (sx + 0.137, sy), (sx + 0.120, sy + 0.038), (sx + 0.086, sy + 0.052)]), '#e8edf4', bevel=0.014, gloss=0.7, shadow=0.3, outline=0.8)
    cv.over('#1c3a66', ell(sx + 0.114, sy - 0.006, 0.010, 0.016))
    red(x, 0.058, 0.019)
    red(0.375, 0.440, 0.014)
    red(0.665, 0.300, 0.014)
    red(0.625, 0.735, 0.014)
    red(x - 0.082, 0.545, 0.014)
    red(x + 0.082, 0.545, 0.014)
    return fin(cv, 'steel')


@reg
def fb11_thermogradient_hull_skin():
    """a round hull: the sun side glows, the night side is ice; sparks jump over the dark seam between them"""
    cv = Canvas(7351)
    K.space(cv, '#060b20', neb='#12306a', nstars=70)
    cv.over('#ff7a1a', (np.clip(1 - np.hypot((XN + 0.02) / 0.50, (YN - 0.36) / 0.62), 0, 1) ** 1.2).astype(np.float32) * 0.9)
    cv.glow(ell(-0.02, 0.36, 0.09), '#fff0b0', 0.08, 1.2)
    cx, cy, R_ = 0.500, 0.535, 0.362
    steel = '#c4ccd6'
    # --- a small ship at the lock: this is a hull and no planet
    f = T(cx, cy, 58)
    cv.shape(lpoly(f, [(R_ - 0.03, -0.040), (R_ + 0.045, -0.040), (R_ + 0.045, 0.040), (R_ - 0.03, 0.040)]), '#8d98a8', bevel=0.014, gloss=0.7, shadow=0.3, outline=0.75)
    cv.shape(KP.curve_m([f(R_ + 0.035, -0.060), f(R_ + 0.085, -0.066), f(R_ + 0.130, -0.034), f(R_ + 0.142, 0.0), f(R_ + 0.130, 0.034), f(R_ + 0.085, 0.066), f(R_ + 0.035, 0.060)]), '#f4f7fa', bevel=0.022, gloss=0.8, shadow=0.35, outline=0.8)
    cv.over('#1c3a66', lell(f, R_ + 0.098, 0.0, 0.014, 0.026))
    f = T(cx, cy, 128)                                                        # aerials on the warm side
    cv.shape(line([f(R_ - 0.01, 0.0), f(R_ + 0.085, 0.0)], 0.014), steel, bevel=0.004, gloss=0.6, shadow=0.2, outline=0.7)
    cv.shape(ell(*f(R_ + 0.092, 0.0), 0.020), '#ff4a2a', bevel=0.008, gloss=0.8, shadow=0.1, outline=0.7)
    disc = ell(cx, cy, R_)
    nx, ny = (XN - cx) / R_, (YN - cy) / R_
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    L = np.float32([-0.86, -0.24, 0.02])
    L = L / np.linalg.norm(L)
    d = nx * L[0] + ny * L[1] + nz * L[2]
    n = noise(cv.rng, 7, 3)
    col = ramp(d + 0.05 * (n - 0.5), [(-1.0, '#f4fdff'), (-0.72, '#a4e2ff'), (-0.36, '#2f92f4'), (-0.12, '#0f3a9c'), (-0.035, '#0a0c2a'), (0.035, '#2a0808'), (0.11, '#c42a08'), (0.30, '#ff7212'), (0.60, '#ffb42a'), (0.90, '#fff2b0'), (1.0, '#fffbe0')])
    cv.shape(disc, col, bevel=0.0, gloss=0, shadow=0.45, outline=0.8, grad=0)
    cv.mul(disc * (np.clip((1 - nz) ** 2.6, 0, 1) * np.clip(1.1 - 1.1 * d, 0.25, 1)).astype(np.float32), 0.42)
    # --- plates: parallels and meridians round a leaning axis
    ax = np.array([math.cos(math.radians(74)) * 0.93, -math.sin(math.radians(74)) * 0.93, 0.37])
    ax /= np.linalg.norm(ax)
    e1 = np.cross(ax, [0, 0, 1.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)

    def path(fn, ts, w):
        out, cur = [], []
        for t in ts:
            p = fn(t)
            if p[2] > 0.02:
                cur.append((cx + R_ * p[0], cy + R_ * p[1]))
            else:
                if len(cur) > 1:
                    out.append(cur)
                cur = []
        if len(cur) > 1:
            out.append(cur)
        return [line(q, w) for q in out]
    S = []
    for la in (-56, -30, -8, 18, 44):
        t0 = math.radians(la)
        S += path(lambda t: math.sin(t0) * ax + math.cos(t0) * (math.cos(t) * e1 + math.sin(t) * e2), np.linspace(0, 2 * math.pi, 90), 0.0085)
    for lo in range(0, 180, 30):
        t0 = math.radians(lo + 6)
        S += path(lambda t: math.sin(t) * ax + math.cos(t) * (math.cos(t0) * e1 + math.sin(t0) * e2), np.linspace(0, 2 * math.pi, 120), 0.0085)
    sm = union(*S) * disc
    cv.mul(sm, 0.46)
    cv.add('#ffffff', shift(sm, 0.006, 0.008) * disc * 0.16)
    for lo in range(-90, 270, 30):                                            # a row of lit portholes between two parallels
        t, t0 = math.radians(lo + 21), math.radians(5)
        p = math.sin(t0) * ax + math.cos(t0) * (math.cos(t) * e1 + math.sin(t) * e2)
        if p[2] > 0.30:
            x, y = cx + R_ * p[0], cy + R_ * p[1]
            k_ = 0.45 + 0.55 * p[2]
            cv.shape(ell(x, y, 0.033 * k_, 0.033), steel, bevel=0.010, gloss=0.8, shadow=0.25, outline=0.75, ow=0.008)
            cv.shape(ell(x, y, 0.021 * k_, 0.021), '#fff2b4', bevel=0.006, depth=-0.5, gloss=0.6, shadow=0, outline=0.6, ow=0.006)
    for x, y, r in ((0.788, 0.690, 0.046), (0.720, 0.800, 0.034), (0.834, 0.560, 0.030)):                                           # frost glitters
        glint(cv, x, y, r)
    # --- sparks over the seam
    g1 = np.cross(L, [0, 0, 1.0])
    g1 /= np.linalg.norm(g1)
    g2 = np.cross(L, g1)
    if g2[2] < 0:
        g2 = -g2
    dx, dy = -L[0], -L[1]
    q = math.hypot(dx, dy)
    dx, dy = dx / q, dy / q
    for i, a in enumerate((30, 78, 134)):                                     # lightning: thick in the middle, thin where it strikes, one side branch
        p = math.cos(math.radians(a)) * g1 + math.sin(math.radians(a)) * g2
        x, y = cx + R_ * p[0], cy + R_ * p[1]
        w_, h_ = (0.150, 0.170, 0.150)[i], (0.085, -0.095, 0.085)[i]
        at = lambda u, v: (x + u * dx * w_ - v * dy * h_, y + u * dy * w_ + v * dx * h_)
        V = [(-1.0, 0.55), (-0.42, 0.05), (-0.16, 0.62), (0.22, -0.62), (0.44, 0.02), (1.0, -0.60)]
        P = [at(u, v) for u, v in V]
        ms = [KP.tube([P[j], P[j + 1]], [w0, w1], 0) for j, (w0, w1) in enumerate(((0.005, 0.017), (0.017, 0.024), (0.024, 0.024), (0.024, 0.017), (0.017, 0.005)))]
        ms.append(KP.tube([P[2], at(-0.52, 1.10)], [0.014, 0.004], 0))
        ms.append(KP.tube([P[3], at(0.56, -1.15)], [0.014, 0.004], 0))
        m = union(*ms)
        cv.glow(m, '#ffd23a', 0.034, 1.3)
        cv.glow(m, '#8af0ff', 0.014, 0.9)
        cv.shape(m, '#ffffff', bevel=0, shadow=0, outline=0.35, ow=0.006, grad=0)
        for q in (P[0], P[-1]):
            cv.glow(ell(q[0], q[1], 0.014), '#ffffff', 0.020, 1.2)
            cv.over('#ffffff', star(q[0], q[1], 0.026, 6, 0.35, 0.3))
    return fin(cv, 'steel')


@reg
def fb11_hull_resonance_deterrent():
    """a round emitter in the wall sends heavy waves down the corridor; an intruder kneels and holds the ears"""
    cv = Canvas(7352)
    cv.fill('#1c0508')
    vx, vy = 0.60, 0.375                                                      # corridor: frames that shrink to the far end
    for i, k_ in enumerate((1.0, 0.68, 0.46, 0.31, 0.21)):
        q = lambda x, y: (vx + (x - vx) * k_, vy + (y - vy) * k_)
        a, b, c, d = q(-0.10, -0.10), q(1.10, -0.10), q(1.10, 0.90), q(-0.10, 0.90)
        t = i / 4.0
        cv.shape(poly([a, b, c, d]), mix('#5e1216', '#e8402a', t * 0.9), bevel=0.018 * k_ + 0.004, depth=-1, gloss=0.2, shadow=0, outline=0.6)
    e = [(vx + (x - vx) * 0.21, vy + (y - vy) * 0.21) for x, y in ((-0.10, -0.10), (1.10, -0.10), (1.10, 0.90), (-0.10, 0.90))]
    cv.glow(poly(e), '#ff6a3a', 0.05, 0.7)
    cv.over('#ffb07a', poly(e))
    # floor
    fl = poly([(-0.10, 1.05), (1.10, 1.05), (vx + 0.50 * 0.21, vy + 0.525 * 0.21), (vx - 0.70 * 0.21, vy + 0.525 * 0.21)])
    cv.shape(fl, vgrad('#c8402e', '#3a0c10', vy + 0.10, 1.0), bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
    for u in (-0.4, -0.1, 0.2, 0.5, 0.8, 1.1, 1.4):
        cv.mul(line([(vx, vy), (vx + (u - vx) * 1.5, vy + 1.05)], 0.008) * fl, 0.35)
    for k_ in (0.33, 0.50, 0.75):
        cv.mul(rect(-0.1, vy + 0.70 * k_, 1.1, vy + 0.70 * k_ + 0.009) * fl, 0.35)
    # --- the emitter on the left wall
    ex, ey = 0.205, 0.400
    cv.shape(ell(ex, ey, 0.128, 0.262), '#8a929e', bevel=0.022, gloss=0.8, shadow=0.45, outline=0.75)
    for a in range(0, 360, 45):
        p = (ex + 0.113 * math.cos(math.radians(a + 22)), ey + 0.234 * math.sin(math.radians(a + 22)))
        cv.shape(ell(p[0], p[1], 0.010, 0.014), '#d8dee4', bevel=0.005, gloss=0.8, shadow=0, outline=0.55, ow=0.005)
    cv.shape(ell(ex + 0.006, ey, 0.098, 0.205), '#2c0a0e', bevel=0.030, depth=-1.2, gloss=0.2, shadow=0, outline=0.65)
    for q, c in ((0.78, '#7a1a1e'), (0.54, '#c02a24')):
        cv.shape(ring(ex + 0.010, ey, 0.098 * q, 0.205 * q, 0.017), c, bevel=0.006, gloss=0.4, shadow=0.1, outline=0.5, ow=0.007)
    cv.glow(ell(ex + 0.016, ey, 0.030, 0.062), '#ff5a2a', 0.05, 1.2)
    cv.shape(ell(ex + 0.016, ey, 0.032, 0.066), '#ffd07a', bevel=0.016, gloss=0.8, shadow=0, outline=0.5)
    # --- the waves
    for i, r in enumerate((0.170, 0.262, 0.360, 0.462)):
        w = 0.040 - 0.004 * i
        m = line([(ex + 0.02 + 0.95 * r * math.cos(math.radians(a)), ey + 1.10 * r * math.sin(math.radians(a))) for a in np.linspace(-50, 50, 40)], w)
        cv.glow(m, '#ff2a1a', 0.030, 0.85)
        cv.over(mix('#ffd8a0', '#ff5a34', i / 3.0), m * (0.96 - 0.10 * i))
    # --- the intruder
    s = 0.72

    def poor(c):
        J = acro({'h': (0.0, -0.335), 'n': (0.0, -0.205), 'p': (0.0, 0.080), 'a1s': (0.092, -0.165), 'a2s': (-0.092, -0.165), 'a1': [(0.235, -0.215), (0.112, -0.335)], 'a2': [(-0.235, -0.215), (-0.112, -0.335)],
                  'l1': [(0.140, 0.230), (0.235, 0.262)], 'l2': [(-0.140, 0.230), (-0.235, 0.262)], 'l2d': -1}, s)
        nk = KP.tube([(0.5, J['n'][1] + 0.02), (0.5, J['h'][1] + 0.04)], [0.066, 0.062])
        KP.fig(c, J, s, '#3a4a6e', legc='#26324e', skin='#e8b48c', feet='#15181f', glove='#ffc21e', tw=0.27, aw=0.088, lw=0.118, head=False,
               before=lambda: c.shape(nk, '#d09a72', bevel=0.012, gloss=0.1, shadow=0, outline=0.5),
               mid=lambda: (pained(c, J['h'][0], J['h'][1], 0.130 * s, '#e8b48c', '#1c1410', 'short', -0.6),
                            c.shape(KP.tube([(0.5 - 0.070, 0.5 + 0.030), (0.5 + 0.070, 0.5 + 0.030)], [0.030, 0.030]), '#ffc21e', bevel=0.008, gloss=0.4, shadow=0.15, outline=0.6)))
    cv.mul(blur(ell(0.700, 0.918, 0.200, 0.030), 0.016), 0.5)
    sprite(cv, poor, -7, (0.695, 0.722))
    for x, y, a in ((0.880, 0.400, 35), (0.905, 0.500, 0), (0.545, 0.375, 150)):                                                    # stars before the eyes
        cv.glow(star(x, y, 0.030, 5, 0.45, a * 0.02), '#ffe04a', 0.012, 0.7)
        cv.shape(star(x, y, 0.032, 5, 0.45, a * 0.02), '#ffe04a', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.65, ow=0.007)
    # the crowbar has fallen
    cv.shape(KP.tube([(0.330, 0.905), (0.440, 0.885), (0.520, 0.872), (0.538, 0.846)], [0.022, 0.022, 0.022, 0.018], 0.1), '#aab4c0', bevel=0.007, gloss=0.8, shadow=0.4, outline=0.7)
    return fin(cv, 'steel')


@reg
def fb11_tissue_printery():
    """a fine nozzle builds a red human heart layer by layer in mid-air; what is still missing stands there as light"""
    cv = Canvas(7353)
    cv.fill(rgrad(0.5, 0.55, 0.78, '#1f8a8e', '#03181c', 0.85))
    for i in range(1, 12):                                                    # chamber wall: fine ribs
        cv.mul(rect(-0.1, i / 12 - 0.003, 1.1, i / 12 + 0.003), 0.18)
    cv.add('#4affea', blur(ell(0.5, 0.915, 0.30, 0.035), 0.02) * 0.35)
    # --- the vessels that are still to come, as a drawing of light
    yc = 0.395                                                                # so far it is printed
    aorta = KP.tube([(0.520, 0.500), (0.505, 0.380), (0.530, 0.275), (0.610, 0.240), (0.680, 0.290), (0.690, 0.385)], [0.120, 0.112, 0.104, 0.098, 0.090, 0.084], 0.3)
    cava = KP.tube([(0.390, 0.520), (0.385, 0.400), (0.385, 0.240)], [0.084, 0.078, 0.076], 0.1)
    pulm = KP.tube([(0.610, 0.520), (0.600, 0.430), (0.560, 0.350)], [0.110, 0.104, 0.100], 0.2)
    up = (YN < yc)
    for m in (cava, aorta):
        g = np.clip(m - blur(m, 0.006), 0, 1) * 2.4 * up
        g = np.clip(g, 0, 1).astype(np.float32)
        cv.add('#1ad8c8', m * up * 0.16)
        cv.glow(g, '#4affea', 0.012, 0.8)
        cv.over('#c0fff6', g)
    red, dred = '#e0242c', '#8c0f1a'
    # --- the heart
    H = [(0.345, 0.480), (0.300, 0.560), (0.300, 0.665), (0.350, 0.760), (0.435, 0.840), (0.545, 0.905), (0.625, 0.915), (0.690, 0.860), (0.735, 0.760), (0.750, 0.650), (0.735, 0.550), (0.690, 0.480), (0.610, 0.455), (0.520, 0.470), (0.430, 0.450)]
    for m, c in ((cava * (YN >= yc), '#4a6fd8'), (aorta * (YN >= yc), '#f0525a')):
        cv.shape(np.ascontiguousarray(m, np.float32), c, bevel=0.030, gloss=0.6, shadow=0.35, outline=0.75)
    hm = KP.curve_m(H)
    cv.shape(hm, rgrad(0.45, 0.58, 0.36, '#ff5a52', '#b5141e', 1.1), bevel=0.080, gloss=0.75, shadow=0.45, outline=0.8)
    ra = KP.curve_m([(0.345, 0.480), (0.302, 0.555), (0.312, 0.640), (0.372, 0.660), (0.430, 0.600), (0.440, 0.510), (0.405, 0.458)])
    cv.shape(ra, '#d8343c', bevel=0.034, gloss=0.6, shadow=0.2, outline=0.55)
    cv.shape(np.ascontiguousarray(pulm * (YN >= yc), np.float32), '#5a7ae0', bevel=0.030, gloss=0.6, shadow=0.3, outline=0.75)
    for x, w, c in ((0.385, 0.078, '#22357e'), (0.506, 0.112, '#6a0c16'), (0.583, 0.098, '#263a88')):                               # open cut ends
        cv.shape(ell(x, yc, w / 2, 0.0135), c, bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.7, ow=0.008)
    # coronary vessels
    for pts, w, c in (([(0.600, 0.490), (0.590, 0.600), (0.605, 0.720), (0.630, 0.830)], [0.026, 0.024, 0.018, 0.008], '#ffc24a'), ([(0.592, 0.610), (0.530, 0.690), (0.500, 0.780)], [0.018, 0.015, 0.006], '#ffc24a'),
                      ([(0.604, 0.690), (0.670, 0.740), (0.690, 0.800)], [0.016, 0.013, 0.006], '#ffc24a'), ([(0.440, 0.590), (0.420, 0.680), (0.450, 0.770)], [0.020, 0.018, 0.007], '#5a7ae0')):
        cv.shape(KP.tube(pts, w, 0.2) * hm, c, bevel=0.006, gloss=0.6, shadow=0.2, outline=0.55, ow=0.007)
    # the layers
    al = np.clip(union(hm, aorta * (YN >= yc), cava * (YN >= yc), pulm * (YN >= yc)), 0, 1)
    ly = [line([(x, y + 0.016 * math.sin(math.pi * (x - 0.28) / 0.50)) for x in np.linspace(0.28, 0.78, 24)], 0.0085) for y in np.arange(0.432, 0.92, 0.046)]
    lm = union(*ly) * al
    cv.mul(lm, 0.42)
    cv.add('#ffb0a0', shift(lm, 0, 0.010) * al * 0.22)
    # --- the printing head on its rail
    cv.shape(rect(-0.1, 0.088, 1.1, 0.132), '#7f8d9a', bevel=0.012, gloss=0.7, shadow=0.4, outline=0.7)
    nx = 0.506
    cv.shape(rrect(nx - 0.105, 0.055, nx + 0.105, 0.172, 0.022), '#eef3f6', bevel=0.020, gloss=0.7, shadow=0.45, outline=0.75)
    cv.shape(rrect(nx - 0.052, 0.075, nx + 0.052, 0.150, 0.014), '#c8121e', bevel=0.012, gloss=0.9, shadow=0, outline=0.6)
    cv.add('#ffffff', rect(nx - 0.036, 0.085, nx - 0.020, 0.140) * 0.45)
    cv.shape(poly([(nx - 0.044, 0.170), (nx + 0.044, 0.170), (nx + 0.018, 0.240), (nx - 0.018, 0.240)]), '#aeb9c4', bevel=0.012, gloss=0.8, shadow=0.35, outline=0.7)
    cv.shape(KP.tube([(nx, 0.235), (nx, 0.372)], [0.020, 0.011], 0), '#eef3f6', bevel=0.005, gloss=0.8, shadow=0.2, outline=0.7, ow=0.008)
    cv.glow(ell(nx, 0.385, 0.014), '#ff5a4a', 0.030, 1.3)
    cv.over('#ffe0d8', ell(nx, 0.383, 0.012, 0.014))
    return fin(cv, 'steel')


@reg
def fb11_departure_gate():
    """travellers with their bags at a round gate; above it a red and a golden planet, outside the white ship waits"""
    cv = Canvas(7354)
    cv.fill(vgrad('#33489a', '#121a44'))
    for i in range(5):                                                        # wall panels
        x = 0.02 + 0.24 * i
        cv.mul(rect(x - 0.004, -0.1, x + 0.004, 0.80), 0.30)
        cv.add('#8aa4ff', rect(x + 0.004, -0.1, x + 0.010, 0.80) * 0.16)
    gx, gy, gr = 0.5, 0.505, 0.262
    fl = rect(-0.3, 0.775, 1.3, 1.05)
    cv.shape(fl, vgrad('#4a62b8', '#10183e', 0.775, 1.0), bevel=0.006, gloss=0.2, shadow=0, outline=0.4)

    def view():
        cv.fill(vgrad('#24409a', '#ffb87a', 0.22, 0.80))
        cv.over('#8fb4ff', blur(rect(-0.1, 0.48, 1.1, 0.60), 0.05) * 0.45)
        K.stars(cv, 26)
        cv.over('#182250', rect(-0.1, 0.700, 1.1, 1.0))                       # the pad
        for g in (-1, 1):                                                     # its towers
            cv.shape(lattice_m((gx + g * 0.165, 0.720), (gx + g * 0.165, 0.385), 0.034, 0.028, 7, 0.010), '#2a3868', bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=0.006)
        # the stack: a tall ship between two boosters
        for g in (-1, 1):
            cv.shape(KP.curve_m([(gx + g * 0.085, 0.425), (gx + g * 0.085 + 0.032, 0.480), (gx + g * 0.085 + 0.034, 0.705), (gx + g * 0.085 - 0.034, 0.705), (gx + g * 0.085 - 0.032, 0.480)]), '#e8662a', bevel=0.016, gloss=0.6, shadow=0.3, outline=0.7)
        cv.shape(KP.curve_m([(gx, 0.268), (gx + 0.030, 0.325), (gx + 0.056, 0.410), (gx + 0.058, 0.560), (gx + 0.054, 0.712), (gx - 0.054, 0.712), (gx - 0.058, 0.560), (gx - 0.056, 0.410), (gx - 0.030, 0.325)]), '#ffffff', bevel=0.030, gloss=0.7, shadow=0.35, outline=0.75)
        cv.shape(ell(gx, 0.400, 0.021), '#1c3a70', bevel=0.008, gloss=0.9, shadow=0, outline=0.55)
        cv.over('#e8662a', rect(gx - 0.055, 0.520, gx + 0.055, 0.545))
    clip_draw(cv, ell(gx, gy, gr), view)
    # the ring of the gate
    cv.shape(ring(gx, gy, gr + 0.022, gr + 0.022, 0.056), '#eef2fa', bevel=0.022, gloss=0.8, shadow=0.45, outline=0.75)
    for a in range(0, 360, 30):
        p = pol(gx, gy, gr + 0.022, a + 15)
        cv.glow(ell(p[0], p[1], 0.012), '#ffb02a', 0.014, 0.8)
        cv.over('#ffd87a', ell(p[0], p[1], 0.0125))
    cv.add('#ffc890', blur(poly([(0.33, 0.790), (0.67, 0.790), (0.86, 1.02), (0.14, 1.02)]), 0.015) * np.clip(1.15 - (YN - 0.78) / 0.24, 0, 1) * 0.42)
    # --- the two signs
    for x, body in ((0.215, 'mars'), (0.785, 'venus')):
        cv.shape(line([(x, 0.0), (x, 0.100)], 0.014), '#8d9ac8', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
        cv.shape(ell(x, 0.178, 0.104), '#eef2fa', bevel=0.014, gloss=0.7, shadow=0.45, outline=0.75)
        cv.over('#0c1230', ell(x, 0.178, 0.088))
        d = ell(x, 0.178, 0.076)
        if body == 'mars':                                                    # the red one: dark seas and a white cap
            lit_ball(cv, x, 0.178, 0.076, '#ff6236', spec=0.45, amb=0.62, sh=0, ol=0.6)
            cv.mul(KP.curve_m([(x - 0.090, 0.176), (x - 0.040, 0.168), (x - 0.006, 0.186), (x + 0.036, 0.176), (x + 0.090, 0.190), (x + 0.090, 0.214), (x + 0.030, 0.206), (x + 0.004, 0.226), (x - 0.028, 0.204), (x - 0.090, 0.206)]) * d, 0.30)
            cv.over('#fff4ea', ell(x + 0.004, 0.108, 0.030, 0.013) * d * 0.95)
        else:                                                                 # the golden one: bands of cloud
            lit_ball(cv, x, 0.178, 0.076, '#ffc62e', spec=0.45, amb=0.64, sh=0, ol=0.6)
            for q, w in ((-0.034, 0.012), (0.002, 0.016), (0.036, 0.012)):
                cv.over('#fff0b8', KP.tube([(x - 0.08, 0.186 + q), (x, 0.172 + q), (x + 0.08, 0.180 + q)], [w * 0.6, w, w * 0.6]) * d * 0.75)
    # --- the travellers, seen from behind
    def case(x, y, w, h, col):
        cv.shape(line([(x - w * 0.22, y - h), (x - w * 0.22, y - h - 0.030), (x + w * 0.22, y - h - 0.030), (x + w * 0.22, y - h)], 0.014), '#d8dee8', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.65, ow=0.007)
        cv.shape(rrect(x - w / 2, y - h, x + w / 2, y, 0.016), col, bevel=0.014, gloss=0.5, shadow=0.4, outline=0.75)
        for q in (-0.2, 0.2):
            cv.mul(rect(x + q * w - 0.004, y - h + 0.012, x + q * w + 0.004, y - 0.012), 0.35)
    KP.street(cv, 0.290, 0.935, 0.400, '#ff8a2a', hat='hair', hairc='#4a2414', skin='#d89a70')
    KP.street(cv, 0.715, 0.935, 0.420, '#2fae8a', hat='hair', hairc='#141012', skin='#8a5434')
    KP.street(cv, 0.560, 0.940, 0.255, '#ffd23a', hat='hair', hairc='#2a1610', skin='#a8704a')
    cv.shape(KP.tube([(0.586, 0.776), (0.616, 0.752), (0.644, 0.722)], [0.025, 0.021, 0.018]), '#ffd23a', bevel=0.007, gloss=0.15, shadow=0.15, outline=0.6, ow=0.007)      # hand in hand
    case(0.185, 0.930, 0.115, 0.135, '#e23a4a')
    case(0.432, 0.945, 0.095, 0.100, '#4a86f0')
    case(0.840, 0.930, 0.105, 0.120, '#8a4ac8')
    return fin(cv, 'steel')


@reg
def fb11_containerless_processing_bay():
    """a clear glass drop floats between two silver horns, held by nothing but sound"""
    cv = Canvas(7355)
    cx, cy = 0.5, 0.5
    cv.fill(rgrad(cx, cy, 0.62, '#1fb4b0', '#022830', 0.85))
    st = 0.5 + 0.5 * np.cos((YN - cy) * 2 * math.pi / 0.072)                  # the standing wave
    cv.add('#7affee', (st * np.exp(-((XN - cx) / 0.24) ** 2) * (np.abs(YN - cy) < 0.27)).astype(np.float32) * 0.14)

    def horn(sgn):
        Y = lambda y: cy + sgn * y
        prof = [(0.250, 0.250), (0.268, 0.222), (0.300, 0.152), (0.342, 0.098), (0.390, 0.070), (0.44, 0.060), (0.60, 0.060)]
        pts = [(cx - w, Y(y)) for y, w in prof] + [(cx + w, Y(y)) for y, w in prof[::-1]]
        m = poly(pts)
        ys = [q[0] for q in prof]
        hw = np.interp(np.abs(YN - cy), ys, [q[1] for q in prof])
        t = (XN - cx) / hw
        SIL = [(-1.0, '#5e727e'), (-0.72, '#f4fbff'), (-0.45, '#ffffff'), (-0.12, '#8ea2ae'), (0.18, '#2e424e'), (0.42, '#c0d2da'), (0.62, '#f0fafc'), (0.85, '#4e626e'), (1.0, '#1c2e38')]
        cv.shape(m, ramp(t, SIL), bevel=0.010, gloss=0.3, shadow=0.45, outline=0.85, grad=0)
        if sgn > 0:                                                           # we look a little down into the lower one
            cv.shape(ell(cx, Y(0.250), 0.254, 0.050), '#f4fbff', bevel=0.010, gloss=0.9, shadow=0.1, outline=0.8)
            cv.shape(ell(cx, Y(0.251), 0.224, 0.037), rgrad(cx, Y(0.262), 0.22, '#04181e', '#4a6a76', 1.4), bevel=0.012, depth=-1, gloss=0.2, shadow=0, outline=0.5)
        else:
            cv.shape(KP.curve_m([(cx - 0.256, Y(0.258)), (cx - 0.16, Y(0.226)), (cx, Y(0.213)), (cx + 0.16, Y(0.226)), (cx + 0.256, Y(0.258)), (cx + 0.16, Y(0.252)), (cx, Y(0.243)), (cx - 0.16, Y(0.252))]), '#f4fbff', bevel=0.010, gloss=0.9, shadow=0.15, outline=0.8)
        for y in (0.398, 0.432):
            cv.shape(rrect(cx - 0.086, min(Y(y - 0.013), Y(y + 0.013)), cx + 0.086, max(Y(y - 0.013), Y(y + 0.013)), 0.006), '#ffb83a', bevel=0.007, gloss=0.9, shadow=0.2, outline=0.75)
    horn(-1)
    horn(1)
    # --- the drop: a lens that turns the room upside down
    rx, ry = 0.158, 0.138
    d = ell(cx, cy, rx, ry)
    u, v = (XN - cx) / rx, (YN - cy) / ry
    r2 = np.clip(u * u + v * v, 0, 1)
    cv.glow(d, '#bffff6', 0.040, 0.55)
    cv.shape(d, '#022a34', bevel=0, shadow=0.3, outline=0.85, grad=0, ow=0.010)
    cv.over(ramp(-v * (0.50 + 0.50 * r2) + 0.22 * u, [(-1.0, '#023a48'), (-0.45, '#0c8a96'), (-0.05, '#8afcf0'), (0.12, '#ffffff'), (0.26, '#d8fffa'), (0.42, '#1a9aa4'), (1.0, '#02303c')]), d * 0.97)
    cv.mul(d * np.clip((r2 - 0.62) / 0.38, 0, 1).astype(np.float32) ** 1.4, 0.72)
    cv.add('#ffffff', arc(cx, cy, rx * 0.80, ry * 0.80, 8, 84, 0.030, soft=2) * 0.95)                                               # light gathered on the far side
    cv.add('#ffd070', arc(cx, cy, rx * 0.60, ry * 0.60, 22, 72, 0.017, soft=2) * 0.75)
    w = rot(rrect(cx - 0.096, cy - 0.088, cx - 0.022, cy - 0.040, 0.012), 22, cx - 0.058, cy - 0.062)
    cv.over('#ffffff', w)
    cv.over('#ffffff', ell(cx - 0.108, cy - 0.004, 0.012, 0.017) * 0.95)
    cv.add('#d8fffa', np.clip(d - blur(d, 0.005), 0, 1) * 1.3)
    # --- sound
    for sgn in (-1, 1):
        for i, r in enumerate((0.166, 0.198, 0.230)):
            a = 90 * sgn
            q = arc(cx, cy + sgn * 0.006, r * 1.04, r * 0.93, a - 40 + 4 * i, a + 40 - 4 * i, 0.0145)
            cv.glow(q, '#c8fff8', 0.012, 0.9)
            cv.over('#ffffff', q * (1.0 - 0.12 * i))
    return fin(cv, 'steel')


def tug(cv, x, y, ang, s, col='#ff8a1e'):
    """A stubby space tug: big round nose ahead (screen angle ang, counter-clockwise), wide engine ring behind."""
    f = T(x, y, ang)
    g = lambda u, v: f(u * s, v * s)
    P = lambda pts: poly([g(u, v) for u, v in pts])
    cv.shape(P([(-0.62, -0.30), (-0.95, -0.46), (-0.95, 0.46), (-0.62, 0.30)]), '#4a5466', bevel=0.014, gloss=0.7, shadow=0.35, outline=0.8)
    cv.shape(P([(-0.92, -0.46), (-1.02, -0.46), (-1.02, 0.46), (-0.92, 0.46)]), '#aeb9c6', bevel=0.007, gloss=0.8, shadow=0.1, outline=0.65)
    for q in (-1, 1):                                                         # fenders
        cv.shape(KP.tube([g(-0.55, q * 0.50), g(0.10, q * 0.56)], [0.24 * s, 0.24 * s]), '#3a4452', bevel=0.010, gloss=0.5, shadow=0.3, outline=0.75)
    cv.shape(KP.curve_m([g(-0.66, -0.36), g(-0.40, -0.52), g(0.15, -0.52), g(0.40, -0.40), g(0.40, 0.40), g(0.15, 0.52), g(-0.40, 0.52), g(-0.66, 0.36)]), col, bevel=0.022, gloss=0.6, shadow=0.35, outline=0.8)
    cv.over('#2a2f3a', P([(-0.44, -0.52), (-0.28, -0.52), (-0.28, 0.52), (-0.44, 0.52)]) * 0.9)
    n = g(0.46, 0.0)
    lit_ball(cv, n[0], n[1], 0.50 * s, '#fffaf0', spec=0.8, amb=0.62, sh=0.25, ol=0.8)
    c = g(-0.02, 0.0)
    cv.shape(ell(c[0], c[1], 0.20 * s), '#1c3a66', bevel=0.010, gloss=0.9, shadow=0.15, outline=0.75)
    cv.add('#a8dcff', ell(c[0] - 0.06 * s, c[1] - 0.07 * s, 0.06 * s) * 0.9)


@reg
def fb11_pulse_tug_depot():
    """stubby tugs lie nose-in round their depot; one rides away on a ring-shaped shock wave"""
    cv = Canvas(7356)
    K.space(cv, '#100c1c', neb='#5a2814', nstars=80)
    cx, cy, R_, s = 0.410, 0.590, 0.118, 0.140
    A = 45
    f = T(cx, cy, A)
    # --- the depot from above
    for a in (135, 225, 315, 45):                                             # berths
        t = T(cx, cy, a)
        cv.shape(lpoly(t, [(R_ - 0.02, -0.050), (R_ + 0.035, -0.066), (R_ + 0.035, 0.066), (R_ - 0.02, 0.050)]), '#8a97a8', bevel=0.010, gloss=0.6, shadow=0.3, outline=0.75)
    cv.shape(ell(cx, cy, R_), agrad('#dce4ee', '#5a687c', 60), bevel=0.022, gloss=0.7, shadow=0.5, outline=0.8)
    for i in range(12):
        x, y = pol(cx, cy, R_ * 0.80, i * 30 + 15)
        cv.glow(ell(x, y, 0.008), '#ffb02a', 0.010, 0.6)
        cv.over('#ffb83a', ell(x, y, 0.0100))
    cv.shape(ell(cx, cy, R_ * 0.60), '#2c3646', bevel=0.012, depth=-1, gloss=0.3, shadow=0, outline=0.6)
    cv.shape(ell(cx, cy, R_ * 0.42), agrad('#dfe6ee', '#8a97a8', 60), bevel=0.016, gloss=0.8, shadow=0.35, outline=0.75)
    # --- those at rest, nose-in
    for a in (135, 225, 315):
        t = T(cx, cy, a)
        tug(cv, *t(R_ + 0.90 * s, 0), a + 180, s)
    # --- the shock wave of the one that leaves: an old wide ring, a fresh narrow one
    for u, rv, w, a in ((0.225, 0.190, 0.020, 0.80), (0.345, 0.135, 0.036, 1.0)):
        for a0, a1, dim in ((-90, 90, 0.80), (90, 270, 1.0)):
            m = line([f(u + 0.30 * rv * math.cos(math.radians(t)), rv * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 40)], w)
            cv.glow(m, '#ff5a0a', 0.040, 1.1 * a * dim)
            cv.over(mix('#ff7a1a', '#fff4c0', 0.25 + 0.60 * (a - 0.8) * 5), m * dim)
    p, q = f(0.250, 0), f(0.440, 0)
    cv.add('#ff9a3a', blur(KP.tube([p, q], [0.020, 0.075]), 0.014) * 0.8)
    cv.glow(ell(q[0], q[1], 0.034), '#fff0b0', 0.05, 1.3)
    tug(cv, *f(0.555, 0), A, 0.142)
    return fin(cv, 'steel')


@reg
def fb11_ontology_registry():
    """a card cabinet with an open drawer; out of it grows a little tree that bears a circle, a square and a triangle"""
    cv = Canvas(7357)
    cv.fill(vgrad('#6a3e20', '#2a150a'))
    # shelves with books in the half-dark
    for y0, y1 in ((0.03, 0.215), (0.245, 0.435)):
        cv.over('#1e0f07', rect(-0.1, y0, 1.1, y1))
        x = -0.02
        while x < 1.02:
            w = 0.024 + 0.022 * cv.rng.random()
            h = (y1 - y0) * (0.70 + 0.25 * cv.rng.random())
            c = ('#7a2a1e', '#2f4a3a', '#7a5a22', '#33406a', '#5a2a4a', '#6a4a2a')[int(cv.rng.integers(6))]
            cv.shape(rect(x + 0.002, y1 - h, x + w - 0.002, y1), darken(c, 0.25), bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
            x += w
        cv.shape(rect(-0.1, y1, 1.1, y1 + 0.026), '#7a4a26', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    cv.glow(ell(0.5, 0.27, 0.30, 0.16), '#ffd890', 0.12, 0.75)
    # --- the cabinet
    x0, x1, y0, y1 = 0.115, 0.885, 0.500, 0.935
    wd = lambda a, b: vgrad(a, b, y0, y1)
    cv.shape(rrect(x0, y0, x1, y1, 0.012), wd('#a8672f', '#6e3c18'), bevel=0.018, gloss=0.4, shadow=0.5, outline=0.75)
    cv.shape(rrect(x0 - 0.028, y0 - 0.028, x1 + 0.028, y0 + 0.014, 0.010), '#c88444', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.75)

    def front(xa, ya, xb, yb, col='#c07a3c', kb=1.0):
        cv.shape(rrect(xa, ya, xb, yb, 0.010), col, bevel=0.013, gloss=0.45, shadow=0.3, outline=0.75)
        xm, w = (xa + xb) / 2, (xb - xa)
        cv.shape(rrect(xm - 0.26 * w, ya + 0.16 * (yb - ya), xm + 0.26 * w, ya + 0.48 * (yb - ya), 0.005), '#e8b84a', bevel=0.006, gloss=0.8, shadow=0.15, outline=0.65, ow=0.007)
        cv.over('#fff6dc', rect(xm - 0.21 * w, ya + 0.22 * (yb - ya), xm + 0.21 * w, ya + 0.42 * (yb - ya)))
        cv.shape(ell(xm, ya + 0.72 * (yb - ya), 0.0175 * kb), '#f0c04a', bevel=0.008, gloss=0.9, shadow=0.25, outline=0.7)
    cw, rh = (x1 - x0 - 0.04) / 3, (y1 - y0 - 0.050) / 3
    for r in range(3):
        for c in range(3):
            xa, ya = x0 + 0.02 + c * cw, y0 + 0.026 + r * rh
            if not (r == 0 and c == 1):
                front(xa + 0.006, ya + 0.005, xa + cw - 0.006, ya + rh - 0.005)
    # --- the open drawer comes towards us
    xa, xb = x0 + 0.02 + cw, x0 + 0.02 + 2 * cw
    cv.over('#1a0c05', rect(xa + 0.006, y0 + 0.030, xb - 0.006, y0 + 0.150))
    cv.shape(poly([(xa + 0.012, 0.560), (xb - 0.012, 0.560), (xb + 0.030, 0.660), (xa - 0.030, 0.660)]), '#5a3014', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.65)
    n = 6
    for i in range(n):                                                        # cards
        t = i / (n - 1.0)
        y = 0.560 + 0.070 * t
        hw = 0.105 + 0.026 * t
        cv.shape(rect(0.5 - hw, y - 0.052 - 0.006 * math.sin(i * 2.1), 0.5 + hw, y + 0.03), mix('#e8d4a4', '#fffaec', t), bevel=0.004, gloss=0.1, shadow=0.2, outline=0.55, ow=0.006)
        tx = 0.5 - hw * 0.75 + (i * 0.37 % 1.0) * hw * 1.25
        cv.shape(rrect(tx - 0.020, y - 0.070 - 0.006 * math.sin(i * 2.1), tx + 0.020, y - 0.046, 0.005), ('#e23a34', '#2f7fe0', '#ffc21e')[i % 3], bevel=0.004, gloss=0.3, shadow=0.1, outline=0.6, ow=0.006)
    front(xa - 0.036, 0.622, xb + 0.036, 0.782, '#d8924a', 1.35)
    # --- the tree
    bark = '#9a6230'
    T_ = [([(0.500, 0.545), (0.497, 0.470), (0.503, 0.400), (0.500, 0.300)], [0.044, 0.034, 0.028, 0.018]), ([(0.500, 0.450), (0.420, 0.385), (0.320, 0.360), (0.255, 0.300)], [0.030, 0.024, 0.020, 0.014]),
          ([(0.502, 0.430), (0.585, 0.380), (0.685, 0.360), (0.745, 0.300)], [0.028, 0.024, 0.020, 0.014])]
    tm = union(*[KP.tube(p, w, 0.25) for p, w in T_])
    cv.shape(tm, bark, bevel=0.012, gloss=0.3, shadow=0.45, outline=0.8)
    for x, y, a in ((0.405, 0.352, 120), (0.355, 0.398, 240), (0.590, 0.346, 60), (0.650, 0.398, 300), (0.468, 0.355, 140), (0.535, 0.350, 40), (0.455, 0.452, 215), (0.548, 0.445, 330)):
        cx, cy = x + 0.026 * math.cos(math.radians(a)), y - 0.026 * math.sin(math.radians(a))
        cv.shape(rot(ell(cx, cy, 0.034, 0.016), a, cx, cy), '#6ac83a', bevel=0.009, gloss=0.4, shadow=0.25, outline=0.7, ow=0.008)
    cv.shape(ell(0.225, 0.215, 0.094), '#f03a30', bevel=0.034, gloss=0.7, shadow=0.45, outline=0.8)
    cv.shape(rrect(0.415, 0.100, 0.585, 0.270, 0.012), '#2f86f4', bevel=0.030, gloss=0.7, shadow=0.45, outline=0.8)
    cv.shape(poly([(0.775, 0.095), (0.885, 0.290), (0.665, 0.290)]), '#ffc81e', bevel=0.030, gloss=0.7, shadow=0.45, outline=0.8)
    return fin(cv, 'steel')


@reg
def fb11_mass_driver_catcher():
    """a wide funnel of cables with glowing brake coils swallows a stream of grey slugs thrown from the Moon"""
    cv = Canvas(7358)
    K.space(cv, '#070b1e', neb='#16306a', nstars=80)
    K.planet(cv, 0.175, 0.170, 0.128, 'moon', light=(-0.40, -0.45))
    m = ell(0.175, 0.170, 0.128)[..., None]
    cv.img = (cv.img * (1 - m) + np.clip(cv.img * 1.35 + 0.10, 0, 1) * m).astype(np.float32)
    A = -42.0
    mx, my = 0.545, 0.525
    f = T(mx, my, A)
    k_, L_ = 0.34, 0.330
    R = lambda u: 0.072 + 0.258 * max(0.0, 1 - u / L_) ** 1.5
    pt = lambda u, ph: f(u + k_ * R(u) * math.cos(ph), R(u) * math.sin(ph))

    def net(far):
        rng = np.linspace(-math.pi / 2, math.pi / 2, 24) if far else np.linspace(math.pi / 2, 3 * math.pi / 2, 24)
        rings = [line([pt(u, p) for p in rng], w) for u, w in ((0.0, 0.022), (0.070, 0.0110), (0.145, 0.0110), (0.230, 0.0110))]
        wires = [line([pt(u, p) for u in np.linspace(0, L_, 26)], 0.0115) for p in [math.pi * (i + 0.5) / 5 + (-math.pi / 2 if far else math.pi / 2) for i in range(5)]]
        return union(*rings), union(*wires)

    def coil(u, far):
        rng = np.linspace(-math.pi / 2, math.pi / 2, 24) if far else np.linspace(math.pi / 2, 3 * math.pi / 2, 24)
        r = 0.104
        P = [f(u + k_ * r * math.cos(p), r * math.sin(p)) for p in rng]
        m, q = line(P, 0.046), line(P, 0.018)
        cv.shape(m, '#1c3f8c' if far else '#3f7fe8', bevel=0.016, gloss=0.8, shadow=0.1 if far else 0.35, outline=0.8)
        cv.glow(q, '#2a9aff', 0.028, 0.7 if far else 1.2)
        cv.over('#5ab4ff' if far else '#dff4ff', q)
    a, b = net(True)
    cv.shape(union(a, b), '#5a6c8a', bevel=0.003, gloss=0.3, shadow=0, outline=0.55, ow=0.006)
    cv.shape(lpoly(f, [(0.30, -0.052), (0.80, -0.052), (0.80, 0.052), (0.30, 0.052)]), '#4a566a', bevel=0.022, gloss=0.6, shadow=0.3, outline=0.7)
    for u in (0.485, 0.415, 0.345):
        coil(u, True)
    # --- the slugs: small and far first, the nearest is already in the net
    d0, d1 = (0.225, 0.224), f(0.250, 0.0)
    ang = math.degrees(math.atan2(-(d1[1] - d0[1]), d1[0] - d0[0]))

    def slug(t, s):
        x, y = d0[0] + (d1[0] - d0[0]) * t, d0[1] + (d1[1] - d0[1]) * t
        g = T(x, y, ang)
        cv.add('#8ab4ff', blur(KP.tube([g(-0.9 * s, 0), g(-3.6 * s, 0)], [1.5 * s, 0.2 * s]), 0.005) * 0.75)
        cv.shape(KP.tube([g(-0.62 * s, 0), g(0.62 * s, 0)], [1.6 * s, 1.6 * s]), '#c6cad2', bevel=0.55 * s, gloss=0.6, shadow=0.35, outline=0.85, ow=0.009)
        for u in ((-0.42, 0.42) if s > 0.030 else (0.0,)):
            cv.over('#5a6270', lpoly(g, [((u - 0.13) * s, -0.78 * s), ((u + 0.13) * s, -0.78 * s), ((u + 0.13) * s, 0.78 * s), ((u - 0.13) * s, 0.78 * s)]) * 0.85)
    slug(0.94, 0.050)
    a, b = net(False)
    cv.shape(b, '#c8d4e4', bevel=0.004, gloss=0.5, shadow=0.15, outline=0.7, ow=0.007)
    cv.shape(a, '#f4f8fe', bevel=0.005, gloss=0.6, shadow=0.2, outline=0.75, ow=0.008)
    for u in (0.345, 0.415, 0.485):
        coil(u, False)
    for p in (math.pi / 2, 3 * math.pi / 2, 0.0):                             # thrusters that hold the mouth open
        x, y = pt(0.0, p)
        cv.shape(rrect(x - 0.026, y - 0.026, x + 0.026, y + 0.026, 0.008), '#ff9a2a', bevel=0.010, gloss=0.6, shadow=0.3, outline=0.75)
    for t, s in ((0.11, 0.024), (0.30, 0.036), (0.56, 0.050)):
        slug(t, s)
    return fin(cv, 'steel')


@reg
def fb11_printed_circuit_loft():
    """a clear web comes over a far roller, runs under the printing bar and rolls on towards us full of copper circuits; stars shine through"""
    cv = Canvas(7359)
    K.space(cv, '#0a0f2a', neb='#2450b0', nstars=150, neb2='#5a2a7a')
    A = 7.0
    f = T(0.5, 0.465, A)
    lu, lv = local(0.5, 0.465, A)
    CHR = [(-1.0, '#2a3648'), (-0.78, '#c8d4e2'), (-0.45, '#ffffff'), (-0.10, '#9aaabe'), (0.35, '#445268'), (0.72, '#7a8aa0'), (1.0, '#1c2636')]

    def quad(a, b, c, d):
        """Unit square (a = along the web, w = across) -> screen, in true perspective."""
        H = cv2.getPerspectiveTransform(np.float32([[0, 0], [0, 1], [1, 1], [1, 0]]), np.float32([f(*a), f(*b), f(*c), f(*d)]))

        def q(s_, w):
            v = H @ np.array([s_, w, 1.0])
            return v[0] / v[2], v[1] / v[2]
        return q

    def film(q, a0=0.0, a1=1.0, tint=0.16):
        m = poly([q(a0, 0), q(a0, 1), q(a1, 1), q(a1, 0)])
        cv.over('#bfe0ff', m * tint)
        for w0, w1, k_ in ((0.10, 0.22, 0.16), (0.27, 0.31, 0.12)):           # sheen
            cv.add('#ffffff', blur(poly([q(a0, w0 + 0.25), q(a0, w1 + 0.25), q(a1, w1), q(a1, w0)]), 0.006) * m * k_)
        for w in (0, 1):
            cv.over('#eef6ff', line([q(a0, w), q(a1, w)], 0.0115) * 0.95)

    def roller(vc, r, hw):
        cv.shape(lpoly(f, [(-hw, vc - r), (hw, vc - r), (hw, vc + r), (-hw, vc + r)]), ramp((lv - vc) / r, CHR), bevel=0.004, gloss=0.2, shadow=0.45, outline=0.8, grad=0)

    def flange(u, vc, r, w):
        cv.shape(lpoly(f, [(u - w, vc - r), (u + w, vc - r), (u + w, vc + r), (u - w, vc + r)]), ramp((lv - vc) / r, [(-1.0, '#1c4a9a'), (-0.5, '#7ab8ff'), (0.1, '#2f78dc'), (1.0, '#0f2f6e')]), bevel=0.010, gloss=0.5, shadow=0.35, outline=0.8, grad=0)
    # --- far away: the clear web comes out of the dark
    far = quad((-0.120, -0.560), (0.120, -0.560), (0.215, -0.318), (-0.215, -0.318))
    film(far, tint=0.20)
    v1, r1, v2, r2 = -0.285, 0.044, 0.318, 0.094
    roller(v1, r1, 0.262)
    for g in (-1, 1):
        cv.shape(lpoly(f, [(g * 0.262, v1 - 0.018), (g * 0.42, v1 - 0.018), (g * 0.42, v1 + 0.018), (g * 0.262, v1 + 0.018)]), '#6a788c', bevel=0.008, gloss=0.6, shadow=0.25, outline=0.7)
        flange(g * 0.262, v1, r1 * 1.40, 0.016)
    cv.over('#bfe0ff', lpoly(f, [(-0.215, v1 - r1), (0.215, v1 - r1), (0.222, v1 + r1), (-0.222, v1 + r1)]) * 0.18)
    # --- the run towards us
    ha, hb, va, vb = 0.222, 0.372, v1 + r1 * 0.7, v2 - r2 * 0.80
    q = quad((-ha, va), (ha, va), (hb, vb), (-hb, vb))
    film(q)
    hw = lambda s_: 0.5 * math.dist(q(s_, 0), q(s_, 1))
    a0 = 0.27                                                                 # from here on it is printed
    L, F = [], []

    def trace(pts, k_=0.052):
        pts = [(s_, w) for s_, w in pts]
        L.append(KP.tube([q(*p) for p in pts], [k_ * hw(p[0]) for p in pts], 0))
    n = 2
    for i in range(n):
        s_ = lambda t: a0 + (1.0 - a0) * ((i + t) / n) ** 0.90
        trace([(s_(t), w) for t, w in ((0, .10), (.28, .10), (.42, .24), (.70, .24), (.84, .10), (1, .10))])
        trace([(s_(t), w) for t, w in ((0, .90), (.18, .90), (.32, .76), (.62, .76), (.76, .90), (1, .90))])
        trace([(s_(t), .50) for t in (0, .30)])
        trace([(s_(t), .50) for t in (.68, 1)])
        F.append(poly([q(s_(.28), .39), q(s_(.28), .61), q(s_(.70), .61), q(s_(.70), .39)]))
        for t in (.36, .49, .62):                                             # legs of the chip
            trace([(s_(t), .32), (s_(t), .68)], 0.040)
        for t, w in ((.10, .31), (.10, .69), (.88, .31), (.88, .69)):
            p = q(s_(t), w)
            k_ = 0.070 * hw(s_(t))
            F.append(ell(p[0], p[1], k_, k_ * 0.86))
    cu = '#ff8630'
    m = union(*L, *F)
    cv.shape(m, cu, bevel=0.006, gloss=0.9, shadow=0.25, outline=0.8, ow=0.009)
    cv.add('#ffe0b0', shift(m, -0.002, -0.006) * m * 0.20)
    for i in range(n):                                                        # the dark chip on its copper bed
        s_ = lambda t: a0 + (1.0 - a0) * ((i + t) / n) ** 0.90
        cv.shape(poly([q(s_(.35), .43), q(s_(.35), .57), q(s_(.63), .57), q(s_(.63), .43)]), '#1c2a44', bevel=0.007, gloss=0.8, shadow=0.1, outline=0.6)
    # --- the big roller in front, the web lies round it
    cv.shape(union(*[lpoly(f, [(g * 0.40, v2 - 0.034), (g * 0.62, v2 - 0.034), (g * 0.62, v2 + 0.034), (g * 0.40, v2 + 0.034)]) for g in (-1, 1)]), '#6a788c', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.75)
    roller(v2, r2, 0.402)
    w_ = lpoly(f, [(-0.380, v2 - r2), (0.380, v2 - r2), (0.380, v2 + r2), (-0.380, v2 + r2)])
    cv.over('#bfe0ff', w_ * 0.16)
    P = [line([f(-0.380 + 0.760 * w, v2 - r2), f(-0.380 + 0.760 * w, v2 + r2)], 0.0190, round_caps=False) for w in (.10, .50, .90)]
    P += [poly([f(u - 0.060, v2 - 0.052), f(u + 0.060, v2 - 0.052), f(u + 0.060, v2 + 0.030), f(u - 0.060, v2 + 0.030)]) for u in (-0.152, 0.152)]
    P += [line([f(-0.304, v2 - 0.012), f(0.304, v2 - 0.012)], 0.0170)]
    m = union(*P) * w_
    cv.shape(m, cu, bevel=0.006, gloss=0.9, shadow=0.25, outline=0.8, ow=0.009)
    cv.mul(w_ * np.clip((lv - v2) / r2, 0, 1).astype(np.float32) ** 1.3, 0.62)                                                   # it turns away below
    cv.add('#ffffff', w_ * np.exp(-(((lv - v2) / r2 + 0.45) / 0.16) ** 2).astype(np.float32) * 0.28)
    for g in (-1, 1):
        cv.over('#eef6ff', line([f(g * 0.380, v2 - r2), f(g * 0.380, v2 + r2)], 0.0115) * 0.9)
        flange(g * 0.408, v2, r2 * 1.22, 0.021)
    # --- the printing bar
    vb_ = -0.130
    gl = line([f(-0.262, vb_ + 0.070), f(0.262, vb_ + 0.070)], 0.020)
    for i in range(6):
        u = -0.215 + 0.086 * i
        cv.add('#ff9a2a', blur(lpoly(f, [(u - 0.010, vb_ + 0.020), (u + 0.010, vb_ + 0.020), (u + 0.034, vb_ + 0.070), (u - 0.034, vb_ + 0.070)]), 0.004) * 0.85)
    cv.glow(gl, '#ffb02a', 0.030, 1.3)
    cv.over('#fff4c0', gl)
    for g in (-1, 1):
        cv.shape(lpoly(f, [(g * 0.302, vb_ - 0.030), (g * 0.350, vb_ - 0.030), (g * 0.366, vb_ + 0.110), (g * 0.316, vb_ + 0.110)]), '#8a98ac', bevel=0.010, gloss=0.6, shadow=0.35, outline=0.75)
    for i in range(6):
        u = -0.215 + 0.086 * i
        cv.shape(lpoly(f, [(u - 0.020, vb_ + 0.010), (u + 0.020, vb_ + 0.010), (u + 0.008, vb_ + 0.042), (u - 0.008, vb_ + 0.042)]), '#ffc83a', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.75, ow=0.007)
    cv.shape(lpoly(f, [(-0.360, vb_ - 0.046), (0.360, vb_ - 0.046), (0.360, vb_ + 0.016), (-0.360, vb_ + 0.016)]), '#eef3f8', bevel=0.016, gloss=0.7, shadow=0.45, outline=0.8)
    for g in (-1, 1):
        for i in range(2):
            u = g * (0.285 + 0.036 * i)
            cv.over('#ff9a1e', lpoly(f, [(u - 0.008, vb_ - 0.036), (u + 0.010, vb_ - 0.036), (u + 0.002, vb_ + 0.006), (u - 0.016, vb_ + 0.006)]) * 0.95)
    return fin(cv, 'steel')
