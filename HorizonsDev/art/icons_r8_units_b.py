"""Horizons round 8 "Crescendo", painter r8-art-units-b: 60 unit buttons, jade frame, icon mode only.

Batches: MD (16 late Earth units), MS (26 space units of the Fleet of Sol; the six flagships are shown as ships, never
as the people they are named for), MU (18 culture units of named peoples, in their own dress and arms).

Render (from this folder):   python icons_r8_units_b.py [id ...]
The scenes are rendered one after another in ONE process (no pool), into out/png and out/big like sheet.py does,
and reviewed on sheets out/r8_units_b_icon_<n>.png (15 icons per sheet).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_scenery as KS

XL, XR = XMIN - 0.06, XMAX + 0.06
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ====================================================================== geometry helpers
def T(pts, cx, cy, s, ang=0.0, fx=1):
    """Local points (u forward, v down) -> picture: mirror u by fx, scale s, rotate ang deg COUNTER-clockwise, move."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for (u, v) in pts:
        u = u * fx
        out.append((cx + s * (u * ca + v * sa), cy + s * (-u * sa + v * ca)))
    return out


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


def taper_pts(pts, w0, w1):
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1e-6
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2.0
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def taper(pts, w0, w1, soft=0.6):
    """Stroke whose width runs from w0 at the first point to w1 at the last."""
    return poly(taper_pts(pts, w0, w1), soft)


def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def polys(ps, soft=0.6):
    im, d = _P._new()
    for pts in ps:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def ellr(cx, cy, rx, ry, ang):
    """Ellipse rotated ang degrees counter-clockwise."""
    return poly(T([(math.cos(t) * rx, math.sin(t) * ry) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], cx, cy, 1.0, ang))


def bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ====================================================================== painting helpers
def S(cv, m, col, bv=0.01, gl=0.25, sh=0.3, ol=0.5, ow=0.008, **kw):
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=sh, outline=ol, ow=ow, **kw)


def D(cv, m, col, bevel=0.005, gloss=0.2, **kw):
    """Detail sitting ON another shape: no shadow, no outline unless asked."""
    kw.setdefault('shadow', 0)
    kw.setdefault('outline', 0)
    cv.shape(m, col, bevel=bevel, gloss=gloss, **kw)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.3):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def lamp(cv, x, y, r, col, g=0.035, st=1.0):
    cv.glow(ell(x, y, r), col, g, st)
    cv.over(lighten(col, 0.65), ell(x, y, r, soft=1.0))


def rim(cv, m, dx, dy, col, a=0.6):
    """Light the edge of m on the side opposite to (dx, dy)."""
    cv.add(col, np.clip(m - shift(m, dx, dy), 0, 1) * a)


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))
    if sun:
        sx, sy, sr, sc = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add(sc, np.clip(1 - d / (sr * 4.5), 0, 1) ** 2 * 0.75)
        cv.over(lighten(sc, 0.55), ell(sx, sy, sr, soft=1.5))


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, cl=cl, horizon=horizon, clouds=clouds, sun=sun)


def ground(cv, y, col, tex=0.25, scale=14):
    g = vgrad(lighten(col, 0.12), darken(col, 0.38), y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1), band(y, 1.06, 1.0))


def ground(cv, y, col, tex=0.25, scale=14):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, lighten(col, 0.14), darken(col, 0.38), tex, scale)


def lightpool(cv, x, y, r, col, a=0.35):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** 2 * a)


def texture(cv, amt=0.15, scale=7):
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def smoke(cv, pts, w0, w1, col='#e8e4dc', a=0.75, b=0.01):
    cv.over(col, blur(taper(pts, w0, w1), b) * a)


def puffs(cv, es, col, a=0.8, shade=0.15):
    m = ells(es, soft=2.0)
    cv.over(col, m * a)
    cv.mul(shift(m, 0.01, 0.014) * (1 - m), shade)
    return m


def plume(cv, p0, p1, w, col, core='#ffffff', a=1.0):
    """Engine exhaust: tapered glow from p0 (nozzle) to p1."""
    m = taper([p0, lerp(p0, p1, 0.3), p1], w, w * 0.08)
    cv.add(col, blur(m, w * 0.6) * a)
    cv.add(col, m * 0.8 * a)
    cv.add(core, taper([p0, lerp(p0, p1, 0.35)], w * 0.5, w * 0.05) * 0.9 * a)


def limb_(cv, pts, w, col, sh=0.15, gloss=0.15, ol=0.5):
    cv.shape(line(pts, w), col, bevel=max(0.004, w * 0.3), gloss=gloss, shadow=sh, outline=ol, ow=0.006,
             sh_off=(0.006, 0.01), sh_blur=0.012)


def torso_m(n, p, wn, wp):
    dx, dy = p[0] - n[0], p[1] - n[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    q = poly([(n[0] + px * wn / 2, n[1] + py * wn / 2), (p[0] + px * wp / 2, p[1] + py * wp / 2),
              (p[0] - px * wp / 2, p[1] - py * wp / 2), (n[0] - px * wn / 2, n[1] - py * wn / 2)])
    return union(q, ell(n[0], n[1], wn / 2, wn * 0.32), ell(p[0], p[1], wp / 2, wp * 0.3))


def fig(cv, P, s, top, legc=None, armc=None, skin='#c8906a', feet='#2a2018', bk=0.25, mid=None, hands=True, tw=0.2,
        head=True, glove=None, pre=None, aw=0.068, lw=0.09):
    """Jointed figure of height ~s.  P: 'h' head centre, 'n' neck, 'p' pelvis, 'a1'/'a2' [elbow, hand] of the near /
    far arm, 'l1'/'l2' [knee, foot] of the near / far leg, 'dir' facing (+1 right, -1 left).
    Order: pre(), far arm, far leg, torso, near leg, head, mid(), near arm."""
    legc = darken(top, 0.3) if legc is None else legc
    armc = top if armc is None else armc
    glove = skin if glove is None else glove
    aw, lw = s * aw, s * lw
    n, p = P['n'], P['p']
    d = P.get('dir', 1)
    shp = (n[0], n[1] + s * 0.04)

    def arm(key, dk):
        pts = [shp] + list(P[key])
        limb_(cv, pts, aw, darken(armc, dk))
        if hands:
            hx, hy = pts[-1]
            cv.shape(ell(hx, hy, aw * 0.62), darken(glove, dk * 0.5), bevel=aw * 0.3, shadow=0.1, outline=0.45, ow=0.005)

    def leg(key, dk):
        pts = [p] + list(P[key])
        limb_(cv, pts, lw, darken(legc, dk))
        if feet is not None:
            fx, fy = pts[-1]
            cv.shape(ell(fx + d * lw * 0.35, fy - lw * 0.1, lw * 0.75, lw * 0.42), darken(feet, dk * 0.5), bevel=lw * 0.2,
                     shadow=0.15, outline=0.45, ow=0.005)

    if pre is not None:
        pre()
    if 'a2' in P:
        arm('a2', bk)
    if 'l2' in P:
        leg('l2', bk)
    cv.shape(torso_m(n, p, s * tw, s * tw * 0.8), top, bevel=s * tw * 0.3, gloss=0.2, shadow=0.2, outline=0.5, ow=0.006)
    if 'l1' in P:
        leg('l1', 0.0)
    if head:
        hx, hy = P['h']
        cv.shape(ell(hx, hy, s * 0.072, s * 0.082), skin, bevel=s * 0.04, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)
    if mid is not None:
        mid()
    if 'a1' in P:
        arm('a1', 0.0)


from kit_people import fig                  # noqa: E402,F401,F811  (December 2026: better figures with the same joints and arguments; the older one above stays as reference)


def hull_lines(cv, m, segs, a=0.35, w=0.004):
    """Dark panel lines clipped to a hull mask."""
    cv.mul(lines(segs, w) * m, a)


def inset(pts, k):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for (x, y) in pts]


def code_lines(cv, m, x0, y0, x1, y1, step, cols, rng, w=0.007):
    """Rows of 'code' dashes (no characters) clipped to the screen mask m."""
    segs = {c: [] for c in cols}
    y = y0
    while y < y1:
        x = x0 + (0.02 if rng.random() < 0.35 else 0.0)
        while x < x1:
            L = 0.015 + 0.05 * rng.random()
            c = cols[int(rng.integers(0, len(cols)))]
            if rng.random() < 0.85:
                segs[c].append(((x, y), (min(x + L, x1), y)))
            x += L + 0.012
            if rng.random() < 0.25:
                break
        y += step
    for c, ss in segs.items():
        if ss:
            cv.over(c, lines(ss, w) * m * 0.95)


# ====================================================================== MD - late Earth units
@reg
def hz_active_protection_tank():
    cv = Canvas(8101)
    sky2(cv, '#6f9cc8', '#f4e6c6', '#ffffff', horizon=0.62, clouds=0.18)
    K.hills(cv, 0.61, '#dcb880', 0.025)
    ground(cv, 0.645, '#d4ae70', tex=0.22)
    puffs(cv, [(0.90, 0.74, 0.06, 0.04), (0.97, 0.71, 0.07, 0.05), (1.05, 0.68, 0.08, 0.05)], '#ead6aa', a=0.6)
    tan, dk = '#c6a466', '#94773e'
    # tracks and road wheels
    S(cv, rrect(0.13, 0.655, 0.86, 0.82, 0.075), '#36322c', bv=0.02, gl=0.15, sh=0.45)
    for i in range(6):
        x = 0.215 + i * 0.112
        S(cv, ell(x, 0.768, 0.043), '#5c574e', bv=0.012, gl=0.3, sh=0, ol=0.4)
        D(cv, ell(x, 0.768, 0.015), '#2a2824')
    # hull, glacis to the LEFT (the tank faces the viewer's left)
    hull = poly([(0.08, 0.605), (0.20, 0.55), (0.84, 0.555), (0.90, 0.60), (0.88, 0.665), (0.11, 0.665)])
    S(cv, hull, tan, bv=0.02, gl=0.3, sh=0.35)
    D(cv, poly([(0.08, 0.605), (0.20, 0.55), (0.25, 0.553), (0.14, 0.612)]), lighten(tan, 0.3))
    skirt = poly([(0.12, 0.655), (0.88, 0.655), (0.86, 0.735), (0.15, 0.735)])
    S(cv, skirt, dk, bv=0.012, gl=0.2, sh=0.2, ol=0.45)
    hull_lines(cv, skirt, [((0.18 + i * 0.115, 0.66), (0.18 + i * 0.115, 0.73)) for i in range(7)], 0.35)
    # gun, turret, radar panel, roof launcher
    gun = union(line([(0.31, 0.476), (0.09, 0.47)], 0.026), line([(0.17, 0.472), (0.215, 0.473)], 0.042))
    S(cv, gun, dk, bv=0.008, gl=0.45, sh=0.3)
    tur = poly([(0.27, 0.555), (0.26, 0.50), (0.33, 0.435), (0.62, 0.425), (0.70, 0.47), (0.70, 0.555)])
    S(cv, tur, tan, bv=0.022, gl=0.3, sh=0.35)
    D(cv, poly([(0.26, 0.50), (0.33, 0.435), (0.38, 0.435), (0.31, 0.50)]), lighten(tan, 0.25))
    pan = poly([(0.40, 0.462), (0.51, 0.458), (0.51, 0.53), (0.40, 0.534)])
    S(cv, pan, '#5a5a52', bv=0.006, gl=0.6, sh=0.15, ol=0.5)
    cv.add('#a8d8ff', lines([((0.40 + k * 0.022, 0.46), (0.40 + k * 0.022, 0.535)) for k in range(1, 5)]
                            + [((0.40, 0.48 + k * 0.018), (0.51, 0.48 + k * 0.018)) for k in range(3)], 0.003) * pan * 0.35)
    S(cv, rrect(0.42, 0.405, 0.48, 0.435, 0.01), dk, bv=0.008, gl=0.4, sh=0.2)
    lau = rot(rrect(0.565, 0.385, 0.65, 0.425, 0.008), 25, 0.60, 0.42)
    S(cv, lau, '#6a6658', bv=0.008, gl=0.4, sh=0.2)
    # incoming missile from the upper right and the burst that meets it
    smoke(cv, cr([(1.32, 0.02), (1.10, 0.12), (0.93, 0.235)]), 0.06, 0.016, '#f4f2ee', a=0.8)
    S(cv, taper([(0.945, 0.228), (0.875, 0.272)], 0.024, 0.016), '#3a3a38', bv=0.005, gl=0.5, sh=0, ol=0.55)
    cv.add('#ffd070', line([(0.655, 0.375), (0.80, 0.312)], 0.008) * 0.95)
    for (x, y) in ((0.70, 0.36), (0.74, 0.34), (0.77, 0.33)):
        cv.add('#ffe0a0', ell(x, y, 0.006) * 0.9)
    fl = star(0.835, 0.30, 0.085, n=9, inner=0.4)
    cv.glow(fl, '#ffa030', 0.06, 1.0)
    cv.over('#fff2b8', fl)
    cv.add('#ffffff', ell(0.835, 0.30, 0.03, soft=2.0))
    return fin(cv, 'jade')


@reg
def hz_cyber_operative():
    cv = Canvas(8102)
    cv.fill(vgrad('#05080b', '#0b1410', 0, 1))
    texture(cv, 0.25, 6)
    G, WH = '#40ff8e', '#e6fff0'
    L_ = [(0.05, 0.20), (0.29, 0.245), (0.29, 0.49), (0.05, 0.47)]
    R_ = [(0.71, 0.245), (0.95, 0.20), (0.95, 0.47), (0.71, 0.49)]
    C_ = [(0.27, 0.09), (0.73, 0.09), (0.73, 0.51), (0.27, 0.51)]
    for pts in (L_, R_, C_):
        cv.glow(poly(pts), '#20e070', 0.08, 0.5)
    for pts in (L_, R_, C_):
        S(cv, poly(pts), '#141a18', bv=0.008, gl=0.3, sh=0.3, ol=0.6)
        scr = poly(inset(pts, 0.9))
        cv.over(vgrad('#0c3a22', '#06200f', 0.1, 0.5), scr)
        cv.add('#30ff90', scr * 0.08)
        if pts is not C_:
            xs = [p[0] for p in pts]
            code_lines(cv, scr, min(xs) + 0.02, 0.25, max(xs) - 0.02, 0.47, 0.024, [G, G, WH], cv.rng, 0.007)
    # network map on the big screen
    scr = poly(inset(C_, 0.9))
    grid = union(lines([((0.29 + k * 0.05, 0.11), (0.29 + k * 0.05, 0.49)) for k in range(9)], 0.002),
                 lines([((0.29, 0.13 + k * 0.05), (0.71, 0.13 + k * 0.05)) for k in range(8)], 0.002))
    cv.add('#2aff80', grid * scr * 0.25)
    pts = [(0.34, 0.18), (0.45, 0.15), (0.58, 0.20), (0.66, 0.15), (0.38, 0.31), (0.51, 0.29), (0.64, 0.33),
           (0.33, 0.43), (0.47, 0.42), (0.60, 0.44), (0.69, 0.40)]
    links = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 2), (5, 6), (6, 3), (4, 7), (7, 8), (8, 5), (8, 9), (9, 6), (9, 10), (6, 10), (1, 5)]
    X.network(cv, pts, links, col='#7affb0', node=0.013, w=0.004)
    for i in (5, 2, 9):
        cv.glow(ell(pts[i][0], pts[i][1], 0.012), '#ffffff', 0.02, 0.9)
    # desk and stands
    S(cv, rect(0.47, 0.51, 0.53, 0.72), '#0e1412', bv=0.006, gl=0.3, sh=0.2, ol=0.5)
    cv.over(vgrad('#13201a', '#050806', 0.70, 1.0), band(0.70, 1.06))
    lightpool(cv, 0.5, 0.70, 0.55, '#22c060', 0.3)
    S(cv, rrect(0.20, 0.74, 0.80, 0.80, 0.01), '#1a2420', bv=0.006, gl=0.4, sh=0.3, ol=0.5)
    cv.add('#40ff90', lines([((0.23, 0.758 + k * 0.014), (0.77, 0.758 + k * 0.014)) for k in range(3)], 0.004) * 0.12)
    # the officer seen from behind, a dark silhouette against the screens
    body = spoly([(0.20, 1.08), (0.25, 0.82), (0.33, 0.725), (0.50, 0.70), (0.67, 0.725), (0.75, 0.82), (0.80, 1.08)], 5)
    S(cv, body, '#1a1f27', bv=0.03, gl=0.15, sh=0.3, ol=0.6)
    hull_lines(cv, body, [((0.50, 0.73), (0.50, 1.06))], 0.3, 0.005)
    S(cv, rect(0.465, 0.63, 0.535, 0.72), '#6a4630', bv=0.01, gl=0.1, sh=0, ol=0.4)
    ears = union(ell(0.424, 0.60, 0.016, 0.027), ell(0.576, 0.60, 0.016, 0.027))
    S(cv, ears, '#7a5238', bv=0.008, sh=0, ol=0.4)
    head = ell(0.50, 0.585, 0.075, 0.088)
    S(cv, head, '#22170f', bv=0.03, gl=0.25, sh=0.2, ol=0.6)
    D(cv, line([(0.40, 0.72), (0.50, 0.745), (0.60, 0.72)], 0.012), '#2c343e')
    rim(cv, union(body, head, ears), 0.0, 0.016, '#6aff9e', 0.55)
    return fin(cv, 'jade')


def camera(cv, x, y, ang=-25, s=1.0):
    S(cv, rect(x - 0.012, y - 0.07 * s, x + 0.012, y), '#4a4652', bv=0.004, sh=0.2, ol=0.4)
    body = rot(rrect(x - 0.02 * s, y - 0.024 * s, x + 0.11 * s, y + 0.024 * s, 0.012), ang, x, y)
    S(cv, body, '#d2d6dc', bv=0.012, gl=0.5, sh=0.3, ol=0.55)
    hood = rot(rrect(x - 0.03 * s, y - 0.036 * s, x + 0.125 * s, y - 0.018 * s, 0.006), ang, x, y)
    S(cv, hood, '#9aa0aa', bv=0.006, gl=0.4, sh=0.15, ol=0.5)
    lx, ly = T([(0.11 * s, 0.0)], x, y, 1.0, ang)[0]
    D(cv, ell(lx, ly, 0.018 * s), '#101218', outline=0.4)
    cv.add('#7ab0ff', ell(lx - 0.004, ly - 0.004, 0.006 * s) * 0.7)
    bx, by = T([(0.0, -0.01 * s)], x, y, 1.0, ang)[0]
    lamp(cv, bx, by, 0.007, '#ff3030', 0.02, 1.0)


@reg
def hz_deep_cover_officer():
    cv = Canvas(8103)
    sky2(cv, '#2a2650', '#f2925c', '#ffc69a', horizon=0.82, clouds=0.25)
    K.skyline(cv, base=0.88, x0=0.58, x1=XR, n=5, hmin=0.16, hmax=0.36, col='#3a2e4a', lit='#ffc880', night=True)
    wall = rect(XL, -0.02, 0.62, 0.88)
    cv.over(vgrad('#5e5a6a', '#3a3646', 0.0, 0.88), wall)
    n = noise(cv.rng, 10, 3)
    cv.img = np.clip(cv.img * (1 - wall[..., None] * 0.12 * (n[..., None] - 0.5)), 0, 1)
    hull_lines(cv, wall, [((XL, 0.40), (0.62, 0.40)), ((XL, 0.66), (0.62, 0.66)), ((0.24, 0.40), (0.24, 0.66)), ((0.46, 0.0), (0.46, 0.40))], 0.35)
    S(cv, rect(0.60, -0.02, 0.64, 0.88), '#4a4656', bv=0.01, gl=0.2, sh=0.4, ol=0.5)
    # street lamp on the right
    thin(cv, line([(0.88, 0.89), (0.88, 0.30), (0.83, 0.265)], 0.014), '#24202c')
    lamp(cv, 0.82, 0.28, 0.022, '#ffd890', 0.09, 0.9)
    cv.over(vgrad('#6a6074', '#2c2832', 0.88, 1.0), band(0.88, 1.06))
    lightpool(cv, 0.80, 0.92, 0.30, '#ffc070', 0.25)
    for (x, y) in ((0.12, 0.155), (0.30, 0.125), (0.48, 0.155)):
        camera(cv, x, y, -24)
    coat, trou, skin = '#6c6e74', '#2a2b30', '#c8946e'

    def mid():
        skirt = poly([(0.45, 0.60), (0.585, 0.60), (0.645, 0.83), (0.42, 0.83)])
        S(cv, skirt, coat, bv=0.016, gl=0.2, sh=0.2, ol=0.5)
        hull_lines(cv, skirt, [((0.52, 0.62), (0.535, 0.83))], 0.35)
        D(cv, rect(0.44, 0.585, 0.59, 0.61), darken(coat, 0.35), outline=0.3)
        collar = poly([(0.495, 0.37), (0.56, 0.355), (0.585, 0.43), (0.53, 0.44)])
        S(cv, collar, lighten(coat, 0.1), bv=0.008, gl=0.2, sh=0.1, ol=0.45)
        hair = union(ell(0.535, 0.295, 0.056, 0.036) * band(0, 0.31), ell(0.506, 0.32, 0.026, 0.04))
        S(cv, hair, '#4a4440', bv=0.01, gl=0.2, sh=0, ol=0.45)
        hm = ell(0.545, 0.33, 0.052, 0.06)
        cv.mul(hm * (XN < 0.548), 0.55)
        D(cv, ell(0.582, 0.325, 0.006), '#2a1a12')
        # passport with a glowing chip
        pp = rot(rrect(0.615, 0.545, 0.66, 0.605, 0.005), -12, 0.64, 0.575)
        S(cv, pp, '#6e1c28', bv=0.006, gl=0.4, sh=0.2, ol=0.55)
        cv.glow(ell(0.64, 0.57, 0.012), '#ffe070', 0.035, 1.0)
        D(cv, rect(0.631, 0.562, 0.649, 0.58), '#ffe27a', gloss=0.8)
    P = dict(h=(0.545, 0.33), n=(0.53, 0.40), p=(0.515, 0.62), dir=1,
             a2=[(0.565, 0.52), (0.585, 0.60)], l2=[(0.47, 0.79), (0.40, 0.935)], l1=[(0.575, 0.785), (0.625, 0.94)],
             a1=[(0.555, 0.52), (0.62, 0.575)])
    fig(cv, P, 0.72, coat, legc=trou, skin=skin, feet='#1e1a18', mid=mid, tw=0.2)
    rim(cv, union(ell(0.545, 0.33, 0.052, 0.06), torso_m(P['n'], P['p'], 0.144, 0.115)), -0.012, 0.0, '#ffc070', 0.5)
    return fin(cv, 'jade')


@reg
def hz_darknet_syndicate():
    cv = Canvas(8104)
    cv.fill(vgrad('#04060e', '#0a0e1e', 0, 1))
    texture(cv, 0.2, 6)
    # server stack on the far wall
    for (x0, x1, dim) in ((0.04, 0.24, 0.55), (0.76, 0.96, 0.55), (0.30, 0.70, 1.0)):
        rack = rect(x0, 0.05, x1, 0.62)
        S(cv, rack, darken('#1a2030', 1 - dim), bv=0.01, gl=0.2, sh=0.3, ol=0.6)
        for i in range(10):
            y = 0.07 + i * 0.054
            D(cv, rect(x0 + 0.015, y, x1 - 0.015, y + 0.042), darken('#232a3c', 1 - dim), outline=0.3)
            for j in range(int((x1 - x0) / 0.03)):
                if cv.rng.random() < 0.55:
                    c = ['#40ff80', '#ffb030', '#40a0ff', '#40ff80'][int(cv.rng.integers(0, 4))]
                    lamp(cv, x0 + 0.03 + j * 0.026, y + 0.021, 0.005, c, 0.012, 0.9 * dim)
    # table and laptops
    cv.over(vgrad('#0c1018', '#03050a', 0.62, 1.0), band(0.62, 1.06))
    BL = '#3a8cff'
    for (x0, x1, sym) in ((0.25, 0.485, 'onion'), (0.515, 0.75, 'lock')):
        sc = poly([(x0, 0.38), (x1, 0.38), (x1 - 0.008, 0.60), (x0 + 0.008, 0.60)])
        cv.glow(sc, BL, 0.08, 0.7)
        S(cv, sc, '#14182a', bv=0.006, gl=0.3, sh=0.3, ol=0.6)
        scr = poly(inset([(x0, 0.38), (x1, 0.38), (x1 - 0.008, 0.60), (x0 + 0.008, 0.60)], 0.9))
        cv.over(vgrad('#123a8a', '#0a1e52', 0.38, 0.6), scr)
        S(cv, poly([(x0 - 0.02, 0.60), (x1 + 0.02, 0.60), (x1 + 0.045, 0.665), (x0 - 0.045, 0.665)]), '#2a3040', bv=0.006, gl=0.4, sh=0.3, ol=0.5)
        cx, cy = (x0 + x1) / 2, 0.495
        if sym == 'onion':
            for k, c in ((1.0, '#bfe4ff'), (0.78, '#1a4aa8'), (0.62, '#bfe4ff'), (0.42, '#1a4aa8'), (0.26, '#bfe4ff')):
                m = union(ell(cx, cy + 0.012 * k, 0.07 * k, 0.065 * k), poly([(cx - 0.045 * k, cy - 0.03 * k), (cx, cy - 0.095 * k), (cx + 0.045 * k, cy - 0.03 * k)]))
                cv.over(c, m * 0.95)
            cv.over('#bfe4ff', line([(cx, cy - 0.095), (cx + 0.01, cy - 0.12)], 0.008) * 0.9)
        else:
            cv.over('#bfe4ff', arc(cx, cy - 0.005, 0.032, 0.045, 180, 360, 0.014) * 0.95)
            cv.over('#bfe4ff', rrect(cx - 0.05, cy - 0.005, cx + 0.05, cy + 0.07, 0.01) * 0.95)
            cv.over('#0e2a6a', union(ell(cx, cy + 0.02, 0.012), poly([(cx - 0.006, cy + 0.025), (cx + 0.006, cy + 0.025), (cx + 0.009, cy + 0.05), (cx - 0.009, cy + 0.05)])))
        lightpool(cv, cx, 0.62, 0.22, BL, 0.25)

    def hooded(cx, d):
        sh_ = spoly([(cx - 0.22, 1.08), (cx - 0.19, 0.82), (cx - 0.11, 0.73), (cx + 0.11, 0.73), (cx + 0.19, 0.82), (cx + 0.22, 1.08)], 5)
        hood = spoly([(cx - 0.085, 0.77), (cx - 0.095, 0.64), (cx - 0.055, 0.545), (cx + 0.01 * d, 0.515), (cx + 0.07, 0.565), (cx + 0.095, 0.66), (cx + 0.085, 0.77)], 5)
        S(cv, sh_, '#151622', bv=0.03, gl=0.15, sh=0.3, ol=0.6)
        S(cv, hood, '#1b1c2a', bv=0.03, gl=0.2, sh=0.25, ol=0.6)
        hull_lines(cv, hood, [((cx, 0.53), (cx + 0.004 * d, 0.77))], 0.3, 0.005)
        m = union(sh_, hood)
        rim(cv, m, -0.016 * d, 0.006, '#5aa0ff', 0.8)
        cv.add('#3a7aff', blur(m * (1 - shift(m, 0.03 * d, 0)), 0.006) * 0.25)
    hooded(0.15, 1)
    hooded(0.85, -1)
    return fin(cv, 'jade')


@reg
def hz_drone_patrol():
    cv = Canvas(8105)
    sky2(cv, '#040818', '#1a2448', '#2a3666', horizon=0.64, clouds=0.12)
    K.skyline(cv, base=0.665, x0=XL, x1=XR, n=10, hmin=0.10, hmax=0.30, col='#18203a', lit='#e8c070', night=True)
    cv.over(vgrad('#262c40', '#0a0c14', 0.665, 1.0), band(0.665, 1.06))
    lightpool(cv, 0.30, 0.22, 0.50, '#ff3040', 0.22)
    lightpool(cv, 0.70, 0.22, 0.50, '#3070ff', 0.28)
    # searchlight cone from the drone to the street
    cv.add('#e8f0ff', blur(poly([(0.485, 0.31), (0.515, 0.31), (0.66, 0.97), (0.34, 0.97)]), 0.02) * 0.14)
    # patrol car on the right
    car = spoly([(0.60, 0.88), (0.60, 0.79), (0.66, 0.755), (0.73, 0.745), (0.78, 0.68), (0.92, 0.675), (0.97, 0.735), (1.04, 0.75), (1.04, 0.88)], 3)
    S(cv, car, '#e8ecf2', bv=0.02, gl=0.5, sh=0.35)
    D(cv, rect(0.60, 0.80, 1.04, 0.83) * car, '#1e3a8a')
    D(cv, poly([(0.79, 0.69), (0.91, 0.687), (0.94, 0.74), (0.77, 0.745)]), '#1a2236', gloss=0.6)
    S(cv, rrect(0.80, 0.655, 0.92, 0.675, 0.006), '#2a2a30', bv=0.004, sh=0, ol=0.4)
    lamp(cv, 0.83, 0.663, 0.012, '#ff3040', 0.05, 1.0)
    lamp(cv, 0.89, 0.663, 0.012, '#3a7aff', 0.05, 1.0)
    for x in (0.68, 0.97):
        S(cv, ell(x, 0.88, 0.04), '#141418', bv=0.012, gl=0.3, sh=0.2, ol=0.5)
        D(cv, ell(x, 0.88, 0.016), '#8a8e96')
    uni, cap, skin2 = '#1c2a4c', '#141c34', '#a87454'

    def officer(x, skin, pointing, d):
        def mid():
            hx = x + 0.008 * d
            S(cv, union(ell(hx, 0.555, 0.05, 0.026), rect(hx - 0.04, 0.555, hx + 0.04, 0.572)), cap, bv=0.008, gl=0.4, sh=0, ol=0.5)
            S(cv, ell(hx + 0.03 * d, 0.575, 0.03, 0.008), '#0a0e1a', bv=0.004, sh=0, ol=0.4)
            D(cv, ell(hx, 0.556, 0.009), '#e8c860', gloss=0.8)
            D(cv, ell(x - 0.02 * d, 0.66, 0.01, 0.012), '#e8c860', gloss=0.8)
        if pointing:
            P = dict(h=(x + 0.008 * d, 0.59), n=(x, 0.635), p=(x, 0.78), dir=d,
                     a2=[(x - 0.04 * d, 0.71), (x - 0.03 * d, 0.77)], l2=[(x - 0.025, 0.86), (x - 0.03, 0.93)],
                     l1=[(x + 0.025, 0.86), (x + 0.03, 0.93)], a1=[(x + 0.05 * d, 0.60), (x + 0.075 * d, 0.53)])
        else:
            P = dict(h=(x + 0.008 * d, 0.59), n=(x, 0.635), p=(x, 0.78), dir=d,
                     a2=[(x - 0.04 * d, 0.71), (x - 0.035 * d, 0.77)], l2=[(x - 0.025, 0.86), (x - 0.03, 0.93)],
                     l1=[(x + 0.025, 0.86), (x + 0.03, 0.93)], a1=[(x + 0.045 * d, 0.70), (x + 0.04 * d, 0.77)])
        fig(cv, P, 0.40, uni, legc='#141c30', skin=skin, feet='#0a0a0e', mid=mid, tw=0.24)
        rim(cv, ell(x, 0.70, 0.06, 0.12), 0.01, 0.0, '#ff4050', 0.25)
    officer(0.22, '#d8a07a', True, 1)
    officer(0.42, skin2, False, -1)
    # the drone
    for (x, y) in ((0.30, 0.18), (0.70, 0.18)):
        thin(cv, line([(0.5, 0.24), (x, y)], 0.016), '#2a2c34')
    for (x, y) in ((0.34, 0.30), (0.66, 0.30)):
        thin(cv, line([(0.5, 0.26), (x, y)], 0.018), '#30323a')
    S(cv, rrect(0.42, 0.205, 0.58, 0.285, 0.03), '#3a3e48', bv=0.02, gl=0.5, sh=0.35)
    D(cv, rrect(0.44, 0.215, 0.56, 0.235, 0.008), '#5a606c', gloss=0.6)
    S(cv, ell(0.50, 0.305, 0.024), '#22242a', bv=0.01, gl=0.6, sh=0.1, ol=0.5)
    lamp(cv, 0.50, 0.31, 0.009, '#ffffff', 0.02, 0.9)
    for (x, y, r) in ((0.30, 0.17, 0.10), (0.70, 0.17, 0.10), (0.34, 0.285, 0.115), (0.66, 0.285, 0.115)):
        S(cv, rrect(x - 0.016, y - 0.008, x + 0.016, y + 0.022, 0.006), '#2a2c34', bv=0.006, sh=0.1, ol=0.45)
        disc = ell(x, y - 0.012, r, r * 0.2, soft=1.5)
        cv.over('#c8d0dc', disc * 0.28)
        cv.add('#ffffff', ell(x, y - 0.012, r, r * 0.2, soft=1.0) * (np.abs(XN - x) < 0.006) * 0.0)
        cv.over('#e8eef6', line([(x - r * 0.9, y - 0.016), (x + r * 0.9, y - 0.008)], 0.004) * 0.45)
    lamp(cv, 0.30, 0.19, 0.016, '#ff2a3a', 0.07, 1.0)
    lamp(cv, 0.70, 0.19, 0.016, '#2a7aff', 0.07, 1.0)
    return fin(cv, 'jade')


@reg
def hz_tiltrotor_medevac():
    cv = Canvas(8106)
    sky2(cv, '#86a2b8', '#ecdcbc', '#f6eedc', horizon=0.70, clouds=0.25)
    K.hills(cv, 0.68, '#4e5e36', 0.03)
    for x in (0.06, 0.16, 0.86, 0.95):
        K.tree(cv, x, 0.70, 0.13, 'round', leaf='#3e5a2e', trunk='#4a3a2a')
    ground(cv, 0.71, '#c8a46a', tex=0.25)
    grey, gd = '#8e969e', '#5c646c'
    # far rotor, behind the airframe
    fr = rot(ell(0.545, 0.285, 0.30, 0.028), -45, 0.545, 0.285)
    cv.over('#b8bcc0', blur(fr, 0.006) * 0.35)
    # tail fin and stabiliser
    S(cv, poly([(0.08, 0.44), (0.05, 0.25), (0.115, 0.25), (0.19, 0.44)]), darken(grey, 0.1), bv=0.012, gl=0.3, sh=0.3)
    S(cv, rect(0.04, 0.425, 0.22, 0.445), gd, bv=0.006, sh=0.2, ol=0.45)
    # fuselage, facing right; open rear ramp at the left
    fus = spoly([(0.10, 0.42), (0.40, 0.39), (0.70, 0.385), (0.81, 0.405), (0.875, 0.45), (0.875, 0.50), (0.83, 0.545),
                 (0.66, 0.565), (0.30, 0.565), (0.20, 0.53)], 4)
    S(cv, fus, vgrad('#a2aab2', '#6e767e', 0.39, 0.57), bv=0.03, gl=0.4, sh=0.35)
    bay = poly([(0.15, 0.455), (0.28, 0.465), (0.29, 0.56), (0.21, 0.555)])
    S(cv, bay, '#2a2a2c', bv=0.006, gl=0, sh=0, ol=0.5, depth=-1)
    lightpool(cv, 0.24, 0.53, 0.06, '#ffe0a0', 0.4)
    ramp = poly([(0.21, 0.553), (0.29, 0.558), (0.17, 0.665), (0.09, 0.65)])
    S(cv, ramp, '#7c848c', bv=0.008, gl=0.3, sh=0.3, ol=0.55)
    hull_lines(cv, ramp, [((0.25 - k * 0.025, 0.56 + k * 0.022), (0.17 - k * 0.025, 0.555 + k * 0.022)) for k in range(4)], 0.3)
    # medical cross and windows
    S(cv, rrect(0.34, 0.425, 0.42, 0.505, 0.008), '#f4f6f8', bv=0.006, gl=0.3, sh=0, ol=0.4)
    D(cv, union(rect(0.372, 0.433, 0.388, 0.497), rect(0.348, 0.457, 0.412, 0.473)), '#d42024')
    D(cv, rects([(0.46 + i * 0.045, 0.43, 0.48 + i * 0.045, 0.455) for i in range(4)]), '#2a3440', outline=0.3)
    D(cv, poly([(0.775, 0.415), (0.835, 0.425), (0.872, 0.465), (0.80, 0.465)]), '#22303e', gloss=0.7, outline=0.4)
    S(cv, spoly([(0.47, 0.545), (0.64, 0.545), (0.66, 0.585), (0.45, 0.585)], 3), gd, bv=0.012, gl=0.3, sh=0.2)
    for (x, y) in ((0.52, 0.615), (0.60, 0.615), (0.82, 0.60)):
        thin(cv, line([(x, 0.57), (x, y)], 0.01), '#3a3e44')
        S(cv, ell(x, y, 0.02), '#1c1e22', bv=0.008, sh=0.2, ol=0.5)
    # wing and the half-tilted nacelle with its rotor disc
    S(cv, rect(0.38, 0.37, 0.64, 0.395), gd, bv=0.008, gl=0.3, sh=0.25)
    nac = rot(rrect(0.45, 0.335, 0.60, 0.385, 0.022), 45, 0.51, 0.36)
    S(cv, nac, '#9aa2aa', bv=0.016, gl=0.5, sh=0.3)
    S(cv, ell(0.558, 0.30, 0.018), '#3a3e44', bv=0.008, gl=0.5, sh=0, ol=0.5)
    disc = rot(ell(0.558, 0.30, 0.32, 0.03), -45, 0.558, 0.30)
    cv.over('#dfe3e6', blur(disc, 0.004) * 0.42)
    cv.over('#f4f6f8', rot(line([(0.30, 0.30), (0.81, 0.30)], 0.006), -45, 0.558, 0.30) * 0.5)
    # dust and the stretcher team walking to the ramp
    puffs(cv, [(0.10, 0.75, 0.10, 0.035), (0.70, 0.76, 0.14, 0.035), (0.92, 0.74, 0.10, 0.03)], '#e2cc9e', a=0.55)
    suit = '#3e5a4c'

    def medic(x, d):
        def mid():
            S(cv, ell(x - 0.002 * d, 0.65, 0.032, 0.026) * band(0, 0.656), '#f2f2ee', bv=0.008, gl=0.4, sh=0, ol=0.5)
            D(cv, rect(x - 0.03, 0.72, x - 0.012, 0.735), '#f2f2ee')
            D(cv, rect(x - 0.025, 0.722, x - 0.017, 0.733), '#d42024')
        P = dict(h=(x, 0.665), n=(x, 0.705), p=(x + 0.005 * d, 0.81), dir=d,
                 a2=[(x + 0.035 * d, 0.76), (x + 0.06 * d, 0.79)], l2=[(x + 0.03 * d, 0.87), (x + 0.045 * d, 0.935)],
                 l1=[(x - 0.02 * d, 0.87), (x - 0.04 * d, 0.935)], a1=[(x + 0.03 * d, 0.765), (x + 0.06 * d, 0.795)])
        return P, mid
    PA, ma = medic(0.30, 1)
    PB, mb = medic(0.62, -1)
    fig(cv, PA, 0.32, suit, legc='#2e4438', skin='#c89068', feet='#1a1a1a', mid=ma, tw=0.26)
    S(cv, rrect(0.355, 0.775, 0.565, 0.80, 0.008), '#e87a24', bv=0.006, gl=0.4, sh=0.3, ol=0.5)
    S(cv, spoly([(0.37, 0.78), (0.42, 0.755), (0.52, 0.758), (0.55, 0.78)], 3), '#f0f2f4', bv=0.01, gl=0.3, sh=0.1, ol=0.45)
    fig(cv, PB, 0.32, suit, legc='#2e4438', skin='#8a5a3a', feet='#1a1a1a', mid=mb, tw=0.26)
    return fin(cv, 'jade')


@reg
def hz_robotic_work_crew():
    cv = Canvas(8107)
    sky2(cv, '#4a8ad0', '#dcecf6', horizon=0.58, clouds=0.3)
    K.hills(cv, 0.57, '#7a9a6a', 0.03)
    ground(cv, 0.59, '#9a7650', tex=0.3)
    bed = poly([(XL, 0.84), (0.20, 0.70), (0.60, 0.645), (XR, 0.62), (XR, 0.70), (0.62, 0.72), (0.30, 0.80), (XL, 0.98)])
    cv.over(vgrad('#cdb48a', '#a88a5e', 0.62, 0.98), bed * 0.9)
    for (x, y) in ((0.14, 0.90), (0.66, 0.70), (0.93, 0.66)):
        thin(cv, line([(x, y), (x, y - 0.07)], 0.008), '#d8c8a0')
        S(cv, poly([(x, y - 0.07), (x + 0.03, y - 0.06), (x, y - 0.05)]), '#ff6a1a', bv=0.003, gl=0.3, sh=0.1, ol=0.4)
    Y, Yd = '#f2b81a', '#b88410'
    # tracks
    S(cv, rrect(0.07, 0.66, 0.50, 0.79, 0.06), '#2c2a28', bv=0.02, gl=0.2, sh=0.4)
    hull_lines(cv, rrect(0.07, 0.66, 0.50, 0.79, 0.06), [((0.09 + i * 0.03, 0.66), (0.09 + i * 0.03, 0.79)) for i in range(14)], 0.35)
    for x in (0.12, 0.45):
        S(cv, ell(x, 0.725, 0.045), '#4a4844', bv=0.012, gl=0.3, sh=0, ol=0.4)
    # push arm, blade, spoil heap
    thin(cv, line([(0.30, 0.70), (0.55, 0.70)], 0.024), Yd)
    S(cv, spoly([(0.56, 0.80), (0.60, 0.66), (0.70, 0.64), (0.78, 0.70), (0.80, 0.80)], 4), '#8a6640', bv=0.02, gl=0.1, sh=0.3, ol=0.45)
    blade = poly(cr([(0.535, 0.55), (0.565, 0.60), (0.57, 0.70), (0.555, 0.80), (0.585, 0.80), (0.60, 0.70), (0.595, 0.60), (0.565, 0.55)], 3))
    S(cv, blade, Y, bv=0.012, gl=0.4, sh=0.35)
    D(cv, rect(0.55, 0.79, 0.59, 0.81), '#8a8a8a', gloss=0.7)
    # body: engine hood ahead, empty cab behind
    S(cv, poly([(0.26, 0.56), (0.50, 0.565), (0.52, 0.67), (0.26, 0.67)]), Y, bv=0.018, gl=0.4, sh=0.35)
    hull_lines(cv, rect(0.30, 0.58, 0.50, 0.66), [((0.32 + i * 0.03, 0.585), (0.32 + i * 0.03, 0.655)) for i in range(6)], 0.4)
    S(cv, rect(0.33, 0.49, 0.35, 0.57), '#2a2a2a', bv=0.004, sh=0.2, ol=0.45)
    cab = poly([(0.08, 0.67), (0.08, 0.44), (0.12, 0.40), (0.27, 0.40), (0.29, 0.44), (0.29, 0.67)])
    S(cv, cab, Y, bv=0.018, gl=0.4, sh=0.35)
    for (a, b) in ((0.105, 0.17), (0.19, 0.265)):
        D(cv, rect(a, 0.425, b, 0.56), vgrad('#7ab0d8', '#3a5a7a', 0.42, 0.56), gloss=0.7, outline=0.4)
    cv.add('#ffffff', line([(0.12, 0.54), (0.16, 0.44)], 0.008) * 0.45)
    # sensors: lidar dome on the cab, GNSS antenna mast on the blade
    S(cv, ell(0.185, 0.39, 0.03, 0.022), '#2a2e34', bv=0.01, gl=0.6, sh=0.15, ol=0.5)
    cv.add('#7ae0ff', ell(0.185, 0.39, 0.012, 0.006) * 0.8)
    thin(cv, line([(0.56, 0.56), (0.56, 0.34)], 0.012), '#5a5a5e')
    S(cv, union(ell(0.56, 0.33, 0.036, 0.015), rect(0.53, 0.33, 0.59, 0.345)), '#f2f4f6', bv=0.008, gl=0.6, sh=0.2, ol=0.5)
    cv.add('#ffffff', arc(0.56, 0.33, 0.06, 0.04, 200, 340, 0.004) * 0.5 + arc(0.56, 0.33, 0.09, 0.06, 210, 330, 0.004) * 0.35)
    # surveyor with the tablet
    vest, skin = '#ff7a1a', '#8a5a3c'

    def mid():
        v = torso_m((0.80, 0.555), (0.795, 0.75), 0.11, 0.095)
        S(cv, v, vest, bv=0.012, gl=0.3, sh=0.1, ol=0.45)
        D(cv, union(rect(0.75, 0.66, 0.85, 0.675), rect(0.75, 0.70, 0.85, 0.715)) * v, '#e8eef0', gloss=0.8)
        S(cv, union(ell(0.795, 0.465, 0.05, 0.035) * band(0, 0.47), ell(0.795, 0.47, 0.062, 0.012)), '#f6f6f2', bv=0.01, gl=0.6, sh=0.1, ol=0.5)
        tab = rot(rrect(0.68, 0.565, 0.77, 0.635, 0.008), -12, 0.725, 0.60)
        S(cv, tab, '#1e2228', bv=0.006, gl=0.5, sh=0.25, ol=0.55)
        scr = rot(rrect(0.69, 0.573, 0.76, 0.627, 0.004), -12, 0.725, 0.60)
        cv.over(vgrad('#2a8a6a', '#1a4a8a', 0.57, 0.63), scr)
        cv.add('#bfffd8', rot(union(arc(0.725, 0.61, 0.03, 0.012, 180, 360, 0.003), arc(0.725, 0.61, 0.018, 0.007, 180, 360, 0.003),
                                    arc(0.725, 0.61, 0.042, 0.018, 190, 350, 0.003)), -12, 0.725, 0.60) * scr * 0.9)
    P = dict(h=(0.792, 0.49), n=(0.80, 0.545), p=(0.795, 0.75), dir=-1,
             a2=[(0.75, 0.65), (0.70, 0.62)], l2=[(0.82, 0.86), (0.83, 0.965)], l1=[(0.775, 0.86), (0.765, 0.965)],
             a1=[(0.77, 0.66), (0.745, 0.60)])
    fig(cv, P, 0.50, '#3a4a6a', legc='#2a3044', skin=skin, feet='#3a2a1a', mid=mid, tw=0.24)
    return fin(cv, 'jade')


@reg
def hz_quadruped_scout():
    cv = Canvas(8108)
    sky2(cv, '#7a7468', '#cfc6b2', '#e6dece', horizon=0.72, clouds=0.35)
    left = poly([(XL, 0.74), (XL, 0.16), (0.08, 0.20), (0.13, 0.30), (0.19, 0.25), (0.24, 0.40), (0.29, 0.38), (0.32, 0.74)])
    right = poly([(0.68, 0.74), (0.70, 0.36), (0.75, 0.30), (0.80, 0.38), (0.86, 0.22), (0.93, 0.27), (XR, 0.20), (XR, 0.74)])
    for m, c in ((left, '#6e6a64'), (right, '#5e5a56')):
        S(cv, m, c, bv=0.012, gl=0.1, sh=0.2, ol=0.45)
    holes = rects([(0.0 + i * 0.09, 0.30 + j * 0.12, 0.04 + i * 0.09, 0.37 + j * 0.12) for i in range(3) for j in range(3)]
                  + [(0.72 + i * 0.09, 0.42 + j * 0.12, 0.76 + i * 0.09, 0.49 + j * 0.12) for i in range(3) for j in range(2)])
    cv.over('#1e1c1a', holes * union(left, right) * 0.9)
    puffs(cv, [(0.40, 0.42, 0.14, 0.06), (0.55, 0.38, 0.12, 0.05)], '#b8b0a2', a=0.35, shade=0.0)
    ground(cv, 0.74, '#6a645a', tex=0.35)
    # rubble
    rng = cv.rng
    for i in range(16):
        x = XL + (XR - XL) * rng.random()
        y = 0.80 + 0.17 * rng.random()
        r = 0.03 + 0.04 * rng.random()
        pts = [(x + r * math.cos(a) * (0.7 + 0.5 * rng.random()), y + r * 0.6 * math.sin(a) * (0.7 + 0.5 * rng.random()))
               for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        S(cv, poly(pts), ['#8a847a', '#7a746a', '#9a9488'][i % 3], bv=0.01, gl=0.15, sh=0.3, ol=0.45)
    thin(cv, lines([((0.08, 0.86), (0.13, 0.78)), ((0.88, 0.88), (0.95, 0.81)), ((0.86, 0.90), (0.84, 0.80))], 0.006), '#5a3a28')
    # the slab it is stepping over
    S(cv, poly([(0.66, 0.84), (0.70, 0.76), (0.80, 0.74), (0.86, 0.80), (0.84, 0.86)]), '#9c968a', bv=0.012, gl=0.15, sh=0.35, ol=0.5)
    G, Gd, J = '#c2c6cc', '#7a8088', '#2a2c30'

    def leg(pts, dk):
        c = darken(Gd, dk)
        limb_(cv, pts[:2], 0.042, c, sh=0.2)
        limb_(cv, pts[1:], 0.028, darken(J, dk * 0.5), sh=0.2)
        S(cv, ell(pts[1][0], pts[1][1], 0.024), darken(J, dk), bv=0.008, gl=0.4, sh=0, ol=0.45)
        S(cv, ell(pts[2][0], pts[2][1] - 0.006, 0.02, 0.015), '#141414', bv=0.006, gl=0.3, sh=0.1, ol=0.45)
    leg([(0.34, 0.53), (0.28, 0.66), (0.33, 0.80)], 0.3)
    leg([(0.60, 0.53), (0.55, 0.66), (0.60, 0.79)], 0.3)
    body = rrect(0.29, 0.445, 0.66, 0.555, 0.03)
    S(cv, body, G, bv=0.025, gl=0.45, sh=0.4)
    D(cv, rrect(0.33, 0.475, 0.62, 0.53, 0.012), '#9aa0a8', outline=0.35)
    D(cv, rect(0.42, 0.44, 0.52, 0.452), '#2a2c30')
    head = rrect(0.64, 0.435, 0.75, 0.535, 0.02)
    S(cv, head, '#4a4e56', bv=0.016, gl=0.5, sh=0.3)
    D(cv, rrect(0.70, 0.455, 0.745, 0.515, 0.012), '#16181c', gloss=0.7)
    leg([(0.36, 0.53), (0.29, 0.67), (0.36, 0.82)], 0.0)
    leg([(0.62, 0.53), (0.58, 0.635), (0.69, 0.70)], 0.0)
    # red scan line sweeping the rubble ahead
    lx, ly = 0.735, 0.485
    cv.add('#ff2020', blur(poly([(lx, ly - 0.004), (lx, ly + 0.004), (0.98, 0.82), (0.79, 0.86)]), 0.01) * 0.22)
    scan = line([(0.78, 0.865), (0.86, 0.835), (0.98, 0.815)], 0.007)
    cv.glow(scan, '#ff2a2a', 0.02, 1.0)
    cv.over('#ffb0a0', scan)
    lamp(cv, lx, ly, 0.012, '#ff3030', 0.03, 1.0)
    return fin(cv, 'jade')


def jet_pts(kind):
    """Top-view outlines, nose at +u."""
    if kind == 'delta':
        return [(0.60, 0.0), (0.42, 0.045), (0.20, 0.09), (-0.28, 0.46), (-0.38, 0.46), (-0.33, 0.20), (-0.42, 0.13),
                (-0.40, 0.0), (-0.42, -0.13), (-0.33, -0.20), (-0.38, -0.46), (-0.28, -0.46), (0.20, -0.09), (0.42, -0.045)]
    return [(0.5, 0.0), (-0.3, 0.3), (-0.2, 0.0), (-0.3, -0.3)]


@reg
def hz_swarm_command_fighter():
    cv = Canvas(8109)
    sky2(cv, '#16264e', '#ffa86a', '#ffd0a0', horizon=0.74, clouds=0.0, sun=(0.80, 0.71, 0.05, '#fff0c0'))
    K.rays(cv, 0.80, 0.71, '#ffe0b0', n=10, strength=0.12, length=0.7)
    for k in range(4):
        y = 0.74 + k * 0.07
        es = [(XMIN + i * 0.13 + 0.06 * k, y + 0.02 * math.sin(i * 1.7 + k), 0.10, 0.045) for i in range(14)]
        puffs(cv, es, mix('#f8c8b0', '#8a7aa8', k / 3.0 * 0.7), a=0.95, shade=0.08)
    cv.add('#ffb070', band(0.70, 0.80) * np.clip(1 - np.abs(XN - 0.8) / 0.6, 0, 1) * 0.25)
    # escort drones
    rng = cv.rng
    spots = [(0.17, 0.32, 0.07), (0.27, 0.16, 0.055), (0.16, 0.56, 0.06), (0.36, 0.66, 0.065), (0.62, 0.66, 0.06), (0.82, 0.50, 0.07),
             (0.80, 0.18, 0.055), (0.66, 0.12, 0.05), (0.88, 0.33, 0.05), (0.50, 0.75, 0.05), (0.27, 0.45, 0.045), (0.12, 0.76, 0.05)]
    for (x, y, s_) in spots:
        m = poly(T([(0.5, 0.0), (-0.35, 0.36), (-0.2, 0.0), (-0.35, -0.36)], x, y, s_, 28))
        S(cv, m, '#4a4e58', bv=0.006, gl=0.5, sh=0.25, ol=0.5)
        rim(cv, m, 0.006, -0.004, '#ffb080', 0.6)
        tx, ty = T([(-0.22, 0.0)], x, y, s_, 28)[0]
        lamp(cv, tx, ty, 0.004, '#ffa040', 0.01, 0.8)
    # the fighter, top view, nose to the upper right
    cx, cy, s_, a = 0.49, 0.42, 0.62, 28
    body = poly(T(jet_pts('delta'), cx, cy, s_, a))
    S(cv, body, vgrad('#5a5e68', '#2a2c34', 0.2, 0.7), bv=0.025, gl=0.45, sh=0.45)
    spine = poly(T([(0.58, 0.0), (0.30, 0.05), (-0.36, 0.06), (-0.36, -0.06), (0.30, -0.05)], cx, cy, s_, a))
    D(cv, spine, '#4a4e58', bevel=0.012, gloss=0.4)
    hull_lines(cv, body, [tuple(T([(0.1, 0.12), (-0.25, 0.36)], cx, cy, s_, a)), tuple(T([(0.1, -0.12), (-0.25, -0.36)], cx, cy, s_, a)),
                          tuple(T([(-0.05, 0.10), (-0.05, -0.10)], cx, cy, s_, a))], 0.3)
    can = poly(T([(0.40, 0.0), (0.30, 0.03), (0.16, 0.03), (0.12, 0.0), (0.16, -0.03), (0.30, -0.03)], cx, cy, s_, a))
    S(cv, can, '#c89040', bv=0.008, gl=0.9, sh=0.1, ol=0.5)
    for v in (0.05, -0.05):
        nx, ny = T([(-0.41, v)], cx, cy, s_, a)[0]
        lamp(cv, nx, ny, 0.012, '#ff9a40', 0.03, 0.9)
    edge = line(T([(0.60, 0.0), (0.20, 0.09), (-0.28, 0.46)], cx, cy, s_, a), 0.006)
    cv.add('#ffc090', edge * 0.6)
    cv.add('#ffc090', line(T([(0.60, 0.0), (0.20, -0.09), (-0.28, -0.46)], cx, cy, s_, a), 0.006) * 0.35)
    return fin(cv, 'jade')


@reg
def hz_boost_glide_bomber():
    cv = Canvas(8110)
    cv.fill(vgrad('#010208', '#0c1a44', 0, 0.78))
    K.stars(cv, 30, region=lambda x, y: y < 0.42)
    K.limb(cv, 'earth', y=0.76, r=1.25)
    cv.add('#6ab8ff', blur(sub(ell(0.5, 0.76 + 1.25, 1.27, 1.27), ell(0.5, 0.76 + 1.25, 1.245, 1.245)), 0.01) * 0.9)
    cx, cy, s_, a = 0.50, 0.40, 0.56, -30
    # plasma trail streaming back to the upper left
    tr = taper(T([(-0.30, 0.0), (-0.9, 0.02), (-1.6, 0.0)], cx, cy, s_, a), 0.20, 0.02)
    cv.add('#ff7a30', blur(tr, 0.03) * 0.7)
    cv.add('#ffd0a0', blur(taper(T([(-0.30, 0.0), (-1.0, 0.0)], cx, cy, s_, a), 0.08, 0.01), 0.01) * 0.6)
    wing = poly(T([(0.10, 0.10), (-0.28, 0.36), (-0.40, 0.36), (-0.34, 0.12), (-0.34, -0.12), (-0.40, -0.36), (-0.28, -0.36), (0.10, -0.10)], cx, cy, s_, a))
    wedge = poly(T([(0.62, 0.0), (0.0, 0.13), (-0.42, 0.17), (-0.46, 0.0), (-0.42, -0.17), (0.0, -0.13)], cx, cy, s_, a))
    S(cv, union(wing, wedge), vgrad('#30323a', '#0c0c10', 0.2, 0.7), bv=0.02, gl=0.5, sh=0.4)
    D(cv, poly(T([(0.62, 0.0), (0.0, 0.05), (-0.44, 0.06), (-0.44, -0.06), (0.0, -0.05)], cx, cy, s_, a)), '#2a2c34', bevel=0.01, gloss=0.5)
    # heat on the nose and the leading edges
    nose = T([(0.62, 0.0)], cx, cy, s_, a)[0]
    for side in (1, -1):
        le = line(T([(0.62, 0.0), (0.0, 0.13 * side), (0.10, 0.10 * side), (-0.28, 0.36 * side)], cx, cy, s_, a), 0.012)
        cv.glow(le, '#ff8a30', 0.02, 0.9)
        cv.over('#ffd8a8', le * 0.9)
    cv.glow(ell(nose[0], nose[1], 0.04), '#ffb060', 0.06, 1.0)
    cv.over('#fff4e0', ell(nose[0], nose[1], 0.022, soft=1.5))
    shock = arc(nose[0] + 0.02, nose[1] + 0.012, 0.10, 0.10, 100, 260, 0.008)
    cv.add('#ffc890', rot(shock, -30 - 180, nose[0], nose[1]) * 0.0)
    cv.add('#ffcf9a', blur(rot(arc(nose[0] - 0.05, nose[1] - 0.03, 0.09, 0.09, -60, 60, 0.008), 0, nose[0], nose[1]), 0.004) * 0.6)
    return fin(cv, 'jade')


@reg
def hz_suspended_animation_team():
    cv = Canvas(8111)
    K.interior(cv, '#8fb2c4', '#e8f6fa', 0.42, 0.30)
    hull_lines(cv, band(0, 0.70), [((XL, 0.12 + k * 0.12), (XR, 0.12 + k * 0.12)) for k in range(5)] + [((x, 0), (x, 0.70)) for x in np.arange(-0.2, 1.3, 0.14)], 0.08, 0.004)
    cv.over(vgrad('#c4d8e2', '#86a2b2', 0.70, 1.0), band(0.70, 1.06))
    # pump bank on the right
    S(cv, rrect(0.71, 0.14, 0.95, 0.72, 0.012), '#dfe6ea', bv=0.012, gl=0.3, sh=0.35)
    for i in range(4):
        y = 0.17 + i * 0.13
        D(cv, rrect(0.73, y, 0.93, y + 0.11, 0.008), '#c8d2d8', outline=0.35)
        D(cv, rect(0.75, y + 0.02, 0.84, y + 0.06), '#1a3a4a', gloss=0.6, outline=0.3)
        cv.add('#7affe8', rect(0.76, y + 0.035, 0.80 + 0.03 * (i % 2), y + 0.045) * 0.8)
        S(cv, ell(0.885, y + 0.055, 0.022), '#e8eef2', bv=0.008, gl=0.6, sh=0.1, ol=0.45)
        cv.over('#9ae6ff', ring(0.885, y + 0.055, 0.016, 0.016, 0.006) * 0.9)
    # stretcher
    for x in (0.16, 0.60):
        thin(cv, line([(x, 0.73), (x, 0.88)], 0.014), '#8a949c')
        S(cv, ell(x, 0.895, 0.022), '#2a2e34', bv=0.008, sh=0.2, ol=0.5)
    S(cv, rrect(0.07, 0.68, 0.70, 0.735, 0.01), '#b8c2ca', bv=0.008, gl=0.5, sh=0.35)
    # medics behind it
    scrub, cap = '#2f6fc0', '#1f5aa8'

    def medic(x, hy, lean, skin):
        tor = spoly([(x - 0.11, 0.70), (x - 0.10, hy + 0.14), (x - 0.05, hy + 0.08), (x + 0.05, hy + 0.08), (x + 0.10, hy + 0.14), (x + 0.11, 0.70)], 4)
        S(cv, tor, scrub, bv=0.025, gl=0.25, sh=0.3)
        D(cv, poly([(x - 0.03, hy + 0.08), (x, hy + 0.13), (x + 0.03, hy + 0.08)]), darken(scrub, 0.3))
        S(cv, ell(x + lean, hy, 0.055, 0.062), skin, bv=0.025, gl=0.2, sh=0.15)
        S(cv, union(ell(x + lean, hy - 0.025, 0.06, 0.04) * band(0, hy - 0.01), rect(x + lean - 0.06, hy - 0.03, x + lean + 0.06, hy - 0.012)), cap, bv=0.01, gl=0.3, sh=0, ol=0.45)
        S(cv, rrect(x + lean - 0.045, hy + 0.005, x + lean + 0.045, hy + 0.05, 0.012), '#cfe8f2', bv=0.008, gl=0.3, sh=0, ol=0.4)
        D(cv, line([(x + lean - 0.045, hy - 0.008), (x + lean + 0.045, hy - 0.008)], 0.006), '#1a1410')
        cv.over('#ffffff', blur(spoly([(x + lean + 0.05, hy + 0.04), (x + lean + 0.10, hy + 0.01), (x + lean + 0.13, hy + 0.04), (x + lean + 0.09, hy + 0.06)], 3), 0.012) * 0.45)
        return tor
    medic(0.30, 0.38, 0.0, '#e0b090')
    medic(0.53, 0.34, -0.01, '#8a5a3e')
    # tubes from the pumps to the patient
    for i, (y, ex) in enumerate(((0.24, 0.62), (0.37, 0.56), (0.50, 0.50))):
        t = sline([(0.73, y), (0.69, y + 0.06), (0.66, 0.60), (ex, 0.66)], 0.012)
        cv.glow(t, '#9af0ff', 0.015, 0.4)
        S(cv, t, '#c8f6ff', bv=0.004, gl=0.7, sh=0.15, ol=0.4)
    # patient under a frosted cooling blanket
    S(cv, ell(0.135, 0.645, 0.05, 0.042), '#d8b8a4', bv=0.02, gl=0.2, sh=0.2)
    S(cv, rrect(0.09, 0.665, 0.18, 0.69, 0.01), '#f4f8fa', bv=0.008, gl=0.3, sh=0.1, ol=0.4)
    bl = spoly([(0.17, 0.69), (0.20, 0.63), (0.34, 0.60), (0.52, 0.61), (0.66, 0.63), (0.69, 0.69)], 4)
    S(cv, bl, vgrad('#f4fcff', '#aed8ea', 0.60, 0.70), bv=0.03, gl=0.5, sh=0.3)
    hull_lines(cv, bl, [((0.25 + k * 0.09, 0.60), (0.25 + k * 0.09, 0.70)) for k in range(5)], 0.15, 0.005)
    sp = np.clip((noise(cv.rng, 50, 1) - 0.6) * 5, 0, 1)
    cv.add('#ffffff', sp * bl * 0.8)
    return fin(cv, 'jade')


@reg
def hz_planetary_guard():
    cv = Canvas(8112)
    sky2(cv, '#2e3270', '#f8b48a', '#ffd8c0', horizon=0.86, clouds=0.25, sun=(0.14, 0.80, 0.06, '#fff0c8'))
    K.rays(cv, 0.14, 0.80, '#ffe0c0', n=12, strength=0.12, length=0.9)
    rng = cv.rng
    for (layer, col, top0) in ((0, '#9a8ac0', 0.10), (1, '#6a5a94', 0.20)):
        x = XL
        while x < XR:
            w = 0.05 + 0.05 * rng.random()
            top = top0 + 0.35 * rng.random()
            m = union(rect(x, top, x + w, 0.90), poly([(x, top), (x + w / 2, top - 0.06 - 0.06 * rng.random()), (x + w, top)]))
            S(cv, m, col, bv=0.008, gl=0.3, sh=0.15, ol=0.25)
            cv.add('#ffe8c0', rect(x + w * 0.4, top + 0.02, x + w * 0.6, 0.90) * 0.08)
            lamp(cv, x + w / 2, top - 0.05, 0.004, '#fff0d0', 0.01, 0.6)
            x += w + 0.01 + 0.04 * rng.random()
        cv.over('#f8c0a0', band(0, 1.0) * 0.18)
    par = band(0.84, 1.06)
    S(cv, par, vgrad('#c8c0d8', '#7a7090', 0.84, 1.0), bv=0.012, gl=0.3, sh=0.3)
    cv.add('#7ae8ff', band(0.865, 0.872) * 0.6)
    W_, J = '#e9ecef', '#8a929c'
    # rifle behind the forearms, armour, helmet
    S(cv, union(ell(0.50, 0.40, 0.035, 0.06), rect(0.47, 0.30, 0.53, 0.40)), J, bv=0.01, gl=0.3, sh=0.2)
    tor = spoly([(0.33, 0.37), (0.67, 0.37), (0.64, 0.66), (0.57, 0.86), (0.43, 0.86), (0.36, 0.66)], 4)
    S(cv, tor, vgrad('#f4f6f8', '#c2c8d0', 0.37, 0.86), bv=0.04, gl=0.35, sh=0.35)
    D(cv, union(rect(0.40, 0.62, 0.60, 0.635), rect(0.41, 0.68, 0.59, 0.695), rect(0.42, 0.74, 0.58, 0.755)), J, outline=0.3)
    D(cv, poly([(0.43, 0.42), (0.57, 0.42), (0.55, 0.55), (0.45, 0.55)]), '#dfe3e8', bevel=0.012, gloss=0.4)
    for sx in (-1, 1):
        S(cv, ell(0.50 + sx * 0.18, 0.40, 0.075, 0.06), W_, bv=0.03, gl=0.45, sh=0.3)
        limb_(cv, [(0.50 + sx * 0.19, 0.43), (0.50 + sx * 0.20, 0.58)], 0.075, '#dde2e7')
    gun = union(line([(0.27, 0.74), (0.75, 0.30)], 0.042), line([(0.62, 0.42), (0.80, 0.255)], 0.024), rect(0.40, 0.57, 0.46, 0.66))
    S(cv, rot(rect(0.40, 0.57, 0.46, 0.66), 0, 0.43, 0.6), '#2a2e36', bv=0.006, sh=0.2)
    S(cv, gun, '#30343c', bv=0.012, gl=0.5, sh=0.35)
    D(cv, line([(0.33, 0.69), (0.62, 0.42)], 0.01), '#4a505a')
    lamp(cv, 0.555, 0.505, 0.007, '#7ae8ff', 0.015, 0.9)
    limb_(cv, [(0.31, 0.58), (0.38, 0.62)], 0.08, '#e3e7eb')
    limb_(cv, [(0.70, 0.58), (0.64, 0.46)], 0.08, '#e3e7eb')
    for (x, y) in ((0.39, 0.625), (0.635, 0.45)):
        S(cv, ell(x, y, 0.034), J, bv=0.012, gl=0.4, sh=0.2, ol=0.5)
    helm = spoly([(0.41, 0.31), (0.40, 0.21), (0.44, 0.145), (0.50, 0.13), (0.56, 0.145), (0.60, 0.21), (0.59, 0.31), (0.50, 0.335)], 4)
    S(cv, helm, W_, bv=0.035, gl=0.5, sh=0.35)
    vis = spoly([(0.42, 0.215), (0.50, 0.20), (0.58, 0.215), (0.575, 0.265), (0.50, 0.28), (0.425, 0.265)], 3)
    S(cv, vis, vgrad('#1a2a4a', '#3a2a50', 0.2, 0.28), bv=0.012, gl=0.9, sh=0, ol=0.55)
    cv.add('#ffb890', poly([(0.43, 0.22), (0.47, 0.21), (0.44, 0.26)]) * vis * 0.6)
    cv.add('#7ae8ff', line([(0.43, 0.255), (0.57, 0.24)], 0.004) * 0.6)
    rim(cv, union(helm, tor), 0.012, 0.0, '#ffc8a0', 0.35)
    return fin(cv, 'jade')


@reg
def hz_diamondoid_tank():
    cv = Canvas(8113)
    sky2(cv, '#5a7aa8', '#e4e8e0', '#ffffff', horizon=0.64, clouds=0.25)
    K.hills(cv, 0.63, '#8a9a8a', 0.012)
    ground(cv, 0.645, '#8e9a78', tex=0.18)
    # shadow and lift glow under the hovering hull
    cv.mul(ell(0.52, 0.86, 0.40, 0.04, soft=4.0), 0.45)
    cv.glow(rect(0.18, 0.74, 0.86, 0.76), '#7ae8ff', 0.03, 0.6)
    frame = poly([(0.12, 0.62), (0.22, 0.555), (0.84, 0.555), (0.91, 0.62), (0.86, 0.735), (0.18, 0.735)])
    S(cv, frame, '#1c2030', bv=0.015, gl=0.4, sh=0.4)
    rng = cv.rng
    facets = [[(0.13, 0.62), (0.22, 0.565), (0.30, 0.565), (0.27, 0.64)], [(0.30, 0.565), (0.44, 0.565), (0.40, 0.645), (0.27, 0.64)],
              [(0.44, 0.565), (0.60, 0.565), (0.57, 0.645), (0.40, 0.645)], [(0.60, 0.565), (0.76, 0.565), (0.74, 0.645), (0.57, 0.645)],
              [(0.76, 0.565), (0.835, 0.565), (0.895, 0.62), (0.74, 0.645)], [(0.14, 0.63), (0.27, 0.65), (0.29, 0.725), (0.19, 0.725)],
              [(0.27, 0.65), (0.40, 0.655), (0.42, 0.725), (0.29, 0.725)], [(0.40, 0.655), (0.57, 0.655), (0.58, 0.725), (0.42, 0.725)],
              [(0.57, 0.655), (0.74, 0.655), (0.73, 0.725), (0.58, 0.725)], [(0.74, 0.655), (0.89, 0.63), (0.85, 0.725), (0.73, 0.725)]]
    for i, f in enumerate(facets):
        t = rng.random()
        c = mix('#f2fdff', '#6abcd8', 0.15 + 0.6 * t if i < 5 else 0.45 + 0.4 * t)
        D(cv, poly(inset(f, 0.94)), c, bevel=0.006, gloss=0.9)
    cv.add('#ffffff', lines([((0.16, 0.615), (0.23, 0.57)), ((0.31, 0.57), (0.29, 0.63)), ((0.45, 0.57), (0.42, 0.64)), ((0.61, 0.57), (0.59, 0.64))], 0.005) * 0.8)
    # faceted turret and long gun, facing left
    S(cv, union(line([(0.40, 0.495), (0.08, 0.485)], 0.022), line([(0.12, 0.486), (0.08, 0.485)], 0.03)), '#2a3040', bv=0.008, gl=0.6, sh=0.3)
    tur = poly([(0.32, 0.56), (0.36, 0.47), (0.46, 0.44), (0.64, 0.44), (0.72, 0.49), (0.70, 0.56)])
    S(cv, tur, '#1c2030', bv=0.012, gl=0.4, sh=0.3)
    for (f, t) in (([(0.34, 0.555), (0.37, 0.475), (0.46, 0.45), (0.47, 0.555)], 0.2), ([(0.47, 0.45), (0.63, 0.45), (0.61, 0.50), (0.48, 0.50)], 0.05),
                   ([(0.48, 0.505), (0.61, 0.505), (0.60, 0.555), (0.47, 0.555)], 0.45), ([(0.63, 0.45), (0.71, 0.495), (0.69, 0.555), (0.61, 0.555)], 0.7)):
        D(cv, poly(inset(f, 0.92)), mix('#f2fdff', '#6abcd8', t), bevel=0.006, gloss=0.9)
    cv.add('#ffffff', line([(0.37, 0.475), (0.46, 0.45)], 0.005) * 0.9)
    for (x, y) in ((0.30, 0.59), (0.52, 0.47), (0.80, 0.60)):
        cv.add('#ffffff', star(x, y, 0.03, 4, 0.2) * 0.85)
    return fin(cv, 'jade')


@reg
def hz_self_repairing_war_robot():
    cv = Canvas(8114)
    cv.fill(vgrad('#2a2420', '#8a5a38', 0, 0.9))
    n = noise(cv.rng, 4, 4)
    cv.over('#5a504a', np.clip((n - 0.4) * 2, 0, 1) * 0.6)
    lightpool(cv, 0.80, 0.86, 0.5, '#ff7a20', 0.5)
    ground(cv, 0.86, '#3a3230', tex=0.3)
    M, Md = '#3e434c', '#24272e'
    # legs
    for (sx, dk) in ((1, 0.25), (-1, 0.0)):
        hip = (0.50 + sx * 0.08, 0.62)
        kn = (0.50 + sx * 0.13, 0.75)
        ft = (0.50 + sx * 0.11, 0.90)
        limb_(cv, [hip, kn], 0.095, darken(M, dk), sh=0.3)
        limb_(cv, [kn, ft], 0.08, darken(Md, dk), sh=0.3)
        S(cv, ell(kn[0], kn[1], 0.045), darken('#555b66', dk), bv=0.015, gl=0.5, sh=0.2)
        S(cv, rrect(ft[0] - 0.07, 0.89, ft[0] + 0.07, 0.935, 0.015), darken(Md, dk), bv=0.012, gl=0.3, sh=0.3)
    S(cv, rrect(0.39, 0.56, 0.61, 0.645, 0.02), Md, bv=0.015, gl=0.3, sh=0.3)
    # arms: weapon pod on the left arm
    limb_(cv, [(0.70, 0.30), (0.78, 0.44), (0.76, 0.58)], 0.085, darken(M, 0.15), sh=0.3)
    S(cv, rrect(0.72, 0.56, 0.81, 0.64, 0.015), Md, bv=0.012, gl=0.4, sh=0.2)
    limb_(cv, [(0.30, 0.30), (0.20, 0.44), (0.18, 0.52)], 0.085, M, sh=0.3)
    gunp = rrect(0.10, 0.50, 0.24, 0.62, 0.02)
    S(cv, gunp, Md, bv=0.015, gl=0.4, sh=0.3)
    for k in range(3):
        D(cv, ell(0.13 + k * 0.04, 0.62, 0.012), '#0a0a0c')
    # torso
    tor = poly([(0.29, 0.25), (0.71, 0.25), (0.74, 0.32), (0.66, 0.56), (0.34, 0.56), (0.26, 0.32)])
    S(cv, tor, vgrad('#555b66', '#2c3038', 0.25, 0.56), bv=0.03, gl=0.45, sh=0.4)
    D(cv, poly([(0.40, 0.30), (0.60, 0.30), (0.58, 0.45), (0.42, 0.45)]), '#4a505a', bevel=0.012, gloss=0.5, outline=0.35)
    for (x, y) in ((0.45, 0.48), (0.55, 0.48)):
        lamp(cv, x, y, 0.008, '#4ac8ff', 0.02, 0.9)
    for sx in (-1, 1):
        S(cv, ell(0.50 + sx * 0.21, 0.29, 0.085, 0.06), '#4a505a', bv=0.03, gl=0.5, sh=0.35)
    # the wound in the flank and the silver material closing it
    gash = poly([(0.29, 0.33), (0.33, 0.35), (0.31, 0.38), (0.36, 0.41), (0.33, 0.44), (0.37, 0.47), (0.33, 0.50), (0.30, 0.47), (0.31, 0.43), (0.28, 0.40), (0.30, 0.37)])
    S(cv, gash, '#140c08', bv=0.004, gl=0, sh=0, ol=0.6, depth=-1)
    cv.glow(gash, '#ff7a20', 0.015, 0.7)
    silver = union(spoly([(0.285, 0.33), (0.335, 0.345), (0.32, 0.385), (0.35, 0.41), (0.33, 0.43), (0.30, 0.41), (0.29, 0.37)], 3),
                   ell(0.335, 0.465, 0.014, 0.02), line([(0.32, 0.43), (0.315, 0.50), (0.318, 0.53)], 0.008))
    S(cv, silver, '#e4ecf4', bv=0.012, gl=1.0, sh=0.15, ol=0.45)
    cv.glow(silver, '#cfe6ff', 0.02, 0.5)
    # head with sensor lights
    S(cv, rrect(0.43, 0.16, 0.57, 0.26, 0.02), '#30343c', bv=0.016, gl=0.5, sh=0.3)
    D(cv, rrect(0.445, 0.195, 0.555, 0.225, 0.008), '#0a0a0c')
    for x in (0.47, 0.50, 0.53):
        lamp(cv, x, 0.21, 0.008, '#ff3a1a', 0.025, 1.0)
    thin(cv, line([(0.55, 0.16), (0.58, 0.10)], 0.008), '#5a5e66')
    puffs(cv, [(0.12, 0.84, 0.12, 0.05), (0.88, 0.80, 0.12, 0.05), (0.80, 0.18, 0.10, 0.06)], '#6a625a', a=0.45, shade=0)
    return fin(cv, 'jade')


@reg
def hz_directed_energy_interceptor():
    cv = Canvas(8115)
    cv.fill(vgrad('#0a0c34', '#4a7ad0', 0, 0.86))
    K.stars(cv, 18, region=lambda x, y: y < 0.3)
    puffs(cv, [(XMIN + i * 0.12, 0.90 + 0.02 * math.sin(i * 2.1), 0.10, 0.05) for i in range(16)], '#dfe8f6', a=0.95, shade=0.1)
    cv.add('#9ac0ff', band(0.80, 0.88) * 0.25)
    # distant missile and its contrail at the upper left
    smoke(cv, cr([(-0.30, 0.10), (-0.05, 0.16), (0.12, 0.23)]), 0.012, 0.035, '#e8eef8', a=0.7, b=0.006)
    S(cv, taper([(0.12, 0.23), (0.165, 0.255)], 0.014, 0.01), '#d8dce4', bv=0.004, gl=0.5, sh=0, ol=0.5)
    # the beam from the nose turret
    nx, ny = 0.355, 0.565
    bm = line([(nx, ny), (0.17, 0.257)], 0.008)
    cv.glow(bm, '#a050ff', 0.03, 1.0)
    cv.over('#f0d8ff', bm)
    cv.glow(ell(0.17, 0.257, 0.02), '#d0a0ff', 0.05, 1.0)
    cv.add('#ffffff', ell(0.17, 0.257, 0.012) * 0.9)
    # the interceptor, facing left, seen a little from above
    Sv, Sd = '#d2d8e2', '#8a94a4'
    far_w = poly([(0.60, 0.55), (0.70, 0.43), (0.76, 0.43), (0.74, 0.54)])
    S(cv, far_w, darken(Sv, 0.25), bv=0.01, gl=0.4, sh=0.2)
    S(cv, poly([(0.80, 0.53), (0.86, 0.38), (0.90, 0.38), (0.89, 0.53)]), darken(Sv, 0.15), bv=0.01, gl=0.4, sh=0.2)
    fus = spoly([(0.34, 0.57), (0.42, 0.545), (0.60, 0.525), (0.86, 0.52), (0.92, 0.535), (0.92, 0.575), (0.86, 0.59), (0.60, 0.60), (0.42, 0.59)], 3)
    S(cv, fus, vgrad('#eef2f6', Sd, 0.52, 0.60), bv=0.022, gl=0.6, sh=0.35)
    near_w = poly([(0.56, 0.58), (0.80, 0.585), (0.86, 0.72), (0.80, 0.72)])
    S(cv, near_w, Sv, bv=0.012, gl=0.6, sh=0.35)
    S(cv, poly([(0.43, 0.575), (0.50, 0.58), (0.53, 0.63), (0.49, 0.63)]), Sv, bv=0.008, gl=0.5, sh=0.25)
    D(cv, spoly([(0.43, 0.548), (0.48, 0.532), (0.55, 0.53), (0.53, 0.548)], 3), '#2a3a5a', gloss=0.9, outline=0.4)
    hull_lines(cv, fus, [((0.62, 0.53), (0.62, 0.595)), ((0.76, 0.525), (0.76, 0.59))], 0.3)
    S(cv, ell(0.37, 0.58, 0.016), '#5a6070', bv=0.006, gl=0.6, sh=0, ol=0.5)
    lamp(cv, 0.93, 0.555, 0.012, '#9ab8ff', 0.03, 0.8)
    rim(cv, union(fus, near_w), 0.0, 0.01, '#ffffff', 0.35)
    return fin(cv, 'jade')


@reg
def hz_arsenal_ship():
    cv = Canvas(8116)
    sky2(cv, '#5a8ac0', '#e4eef4', horizon=0.52, clouds=0.3)
    K.sea(cv, '#2a6a9a', 0.52, waves=0.25)
    Sn, Sf, Bn, Bf = (0.05, 0.84), (0.13, 0.72), (0.84, 0.64), (0.82, 0.575)

    def dp(t, w):
        a = lerp(Sn, Bn, t)
        b = lerp(Sf, Bf, t)
        return lerp(a, b, w)
    # wake and hull
    cv.over('#ffffff', blur(poly([(0.90, 0.68), (1.10, 0.64), (1.10, 0.70), (0.93, 0.71)]), 0.01) * 0.6)
    cv.over('#e8f4fa', blur(poly([(XL, 0.90), (0.06, 0.88), (0.06, 0.93), (XL, 0.96)]), 0.012) * 0.6)
    side = poly([Sn, Bn, (0.965, 0.585), (0.90, 0.70), (0.07, 0.93)])
    S(cv, side, vgrad('#7a8490', '#4a525c', 0.6, 0.93), bv=0.012, gl=0.3, sh=0.35)
    D(cv, poly([(0.07, 0.905), (0.91, 0.68), (0.90, 0.70), (0.07, 0.93)]), '#2a2e34')
    deck = poly([Sn, Sf, Bf, (0.965, 0.585), Bn])
    S(cv, deck, '#9aa4ae', bv=0.008, gl=0.3, sh=0.2, ol=0.45)
    # low superstructure at the stern
    S(cv, poly([dp(0.04, 0.2), dp(0.04, 0.8), dp(0.12, 0.8), dp(0.12, 0.2)]), '#8a949e', bv=0.006, gl=0.3, sh=0.2)
    S(cv, poly([(dp(0.05, 0.3)[0], dp(0.05, 0.3)[1] - 0.04), (dp(0.11, 0.3)[0], dp(0.11, 0.3)[1] - 0.04), dp(0.11, 0.3), dp(0.05, 0.3)]), '#a8b0ba', bv=0.006, gl=0.3, sh=0.25)
    # hatch grid; some open, firing
    opened = {(3, 0), (6, 1), (9, 0), (12, 1)}
    launch = []
    for i in range(14):
        for j in range(2):
            t0, t1 = 0.16 + i * 0.058, 0.16 + i * 0.058 + 0.042
            w0, w1 = 0.12 + j * 0.44, 0.12 + j * 0.44 + 0.34
            q = [dp(t0, w0), dp(t1, w0), dp(t1, w1), dp(t0, w1)]
            if (i, j) in opened:
                D(cv, poly(q), '#141618', outline=0.3)
                launch.append(dp((t0 + t1) / 2, (w0 + w1) / 2))
            else:
                D(cv, poly(q), '#7e8892', bevel=0.003, outline=0.25)
    hs = [0.36, 0.22, 0.48, 0.30]
    for k, (x, y) in enumerate(launch):
        h = hs[k]
        top = (x + 0.02 * (k % 2), y - h)
        smoke(cv, cr([(x, y), (x + 0.004, y - h * 0.5), top]), 0.05, 0.02, '#f4f4f2', a=0.85, b=0.008)
        cv.glow(ell(top[0], top[1] + 0.03, 0.012), '#ffb040', 0.025, 1.0)
        cv.over('#fff0b0', ell(top[0], top[1] + 0.028, 0.008, 0.016))
        S(cv, rrect(top[0] - 0.009, top[1] - 0.04, top[0] + 0.009, top[1] + 0.02, 0.008), '#f2f2f0', bv=0.004, gl=0.5, sh=0.1, ol=0.5)
        puffs(cv, [(x, y - 0.01, 0.04, 0.02), (x + 0.03, y, 0.03, 0.015)], '#f0f0ee', a=0.7, shade=0.05)
    return fin(cv, 'jade')


# ====================================================================== MS - the Fleet of Sol
def P1(u, v, cx, cy, s, a):
    return T([(u, v)], cx, cy, s, a)[0]


def hullm(pts, cx, cy, s, a):
    return poly(T(pts, cx, cy, s, a))


def turret(cv, x, y, r, col, bang=None, blen=0.0, bw=0.012, n=1):
    if bang is not None:
        for k in range(n):
            off = (k - (n - 1) / 2.0) * bw * 1.6
            ox, oy = -math.sin(math.radians(bang)) * off, -math.cos(math.radians(bang)) * off
            x1 = x + ox + blen * math.cos(math.radians(bang))
            y1 = y + oy - blen * math.sin(math.radians(bang))
            thin(cv, line([(x + ox, y + oy), (x1, y1)], bw), darken(col, 0.3), sh=0.15, ol=0.5)
    S(cv, ell(x, y, r), col, bv=r * 0.6, gl=0.6, sh=0.2, ol=0.5)


def arrow_craft(cv, x, y, s, a, col='#e2e6ec', glow='#5aa8ff', canopy='#1a2a4a', plume_len=0.0):
    pts = [(0.5, 0.0), (0.05, 0.12), (-0.3, 0.30), (-0.22, 0.06), (-0.3, 0.0), (-0.22, -0.06), (-0.3, -0.30), (0.05, -0.12)]
    if plume_len:
        p0 = P1(-0.28, 0.0, x, y, s, a)
        p1 = P1(-0.28 - plume_len, 0.0, x, y, s, a)
        plume(cv, p0, p1, s * 0.16, glow)
    m = hullm(pts, x, y, s, a)
    S(cv, m, col, bv=max(0.004, s * 0.06), gl=0.6, sh=0.3, ol=0.5)
    D(cv, hullm([(0.30, 0.0), (0.12, 0.05), (0.04, 0.0), (0.12, -0.05)], x, y, s, a), canopy, gloss=0.9)
    gx, gy = P1(-0.26, 0.0, x, y, s, a)
    lamp(cv, gx, gy, s * 0.06, glow, s * 0.25, 1.0)
    return m


@reg
def hz_escort_frigate():
    cv = Canvas(8201)
    K.space(cv, '#0a1030', neb='#2a3a7a', nstars=80)
    lamp(cv, 0.15, 0.17, 0.01, '#ffd8a0', 0.04, 1.0)
    # stubby cargo hull alongside, lower right
    cx2, cy2, s2, a2 = 0.70, 0.74, 0.40, 26
    plume(cv, P1(-0.36, 0, cx2, cy2, s2, a2), P1(-0.75, 0, cx2, cy2, s2, a2), 0.03, '#6ab0ff')
    cg = hullm([(0.32, 0.0), (0.26, 0.14), (-0.30, 0.14), (-0.36, 0.0), (-0.30, -0.14), (0.26, -0.14)], cx2, cy2, s2, a2)
    S(cv, cg, '#7a6a58', bv=0.015, gl=0.4, sh=0.3)
    for k in range(4):
        u = -0.24 + k * 0.13
        D(cv, hullm([(u, -0.12), (u + 0.1, -0.12), (u + 0.1, 0.12), (u, 0.12)], cx2, cy2, s2, a2), ['#c86a2a', '#3a6aa8', '#d8a83a', '#5a8a4a'][k], bevel=0.006, gloss=0.4, outline=0.3)
    # the frigate: long narrow hull, radiator wings, a ring of turret domes
    cx, cy, s, a = 0.46, 0.46, 0.80, 28
    for sd in (1, -1):
        rad = hullm([(0.02, 0.05 * sd), (-0.06, 0.34 * sd), (-0.30, 0.34 * sd), (-0.26, 0.05 * sd)], cx, cy, s, a)
        S(cv, rad, '#4a4446', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
        cv.mul(lines([tuple(T([(u, 0.06 * sd), (u - 0.04, 0.33 * sd)], cx, cy, s, a)) for u in np.arange(-0.24, 0.02, 0.045)], 0.004) * rad, 0.4)
        cv.add('#ff6a3a', rad * np.clip(1.0 - np.abs(YN - cy) * 0, 0, 1) * 0.08)
    plume(cv, P1(-0.47, 0, cx, cy, s, a), P1(-0.95, 0, cx, cy, s, a), 0.05, '#7ac0ff')
    hull = hullm([(0.52, 0.0), (0.42, 0.035), (0.10, 0.045), (-0.38, 0.05), (-0.47, 0.035), (-0.47, -0.035), (-0.38, -0.05), (0.10, -0.045), (0.42, -0.035)], cx, cy, s, a)
    S(cv, hull, '#c8ccd4', bv=0.018, gl=0.5, sh=0.4)
    D(cv, hullm([(-0.40, 0.05), (-0.50, 0.07), (-0.50, -0.07), (-0.40, -0.05)], cx, cy, s, a), '#5a5e66', bevel=0.006)
    hull_lines(cv, hull, [tuple(T([(u, -0.06), (u, 0.06)], cx, cy, s, a)) for u in (-0.2, 0.0, 0.3)], 0.3)
    col = hullm([(0.26, 0.068), (0.18, 0.068), (0.18, -0.068), (0.26, -0.068)], cx, cy, s, a)
    S(cv, col, '#9aa0aa', bv=0.008, gl=0.4, sh=0.2, ol=0.5)
    for v in (-0.075, 0.075, 0.0):
        x, y = P1(0.22, v, cx, cy, s, a)
        turret(cv, x, y, 0.022, '#e6eaf0')
    bx, by = P1(0.22, -0.075, cx, cy, s, a)
    bm = line([(bx, by), (0.15, 0.17)], 0.005)
    cv.glow(bm, '#9ad8ff', 0.015, 0.8)
    cv.over('#eaf8ff', bm * 0.9)
    D(cv, hullm([(0.48, 0.0), (0.40, 0.02), (0.33, 0.02), (0.33, -0.02), (0.40, -0.02)], cx, cy, s, a), '#2a3a5a', gloss=0.9)
    return fin(cv, 'jade')


@reg
def hz_siege_monitor():
    cv = Canvas(8202)
    K.space(cv, '#080a14', nstars=60)
    K.limb(cv, 'moon', y=0.80, r=1.1)
    # a rod falling away toward the moon
    cv.add('#c8d8ff', blur(line([(0.52, 0.47), (0.60, 0.66)], 0.012), 0.008) * 0.35)
    S(cv, line([(0.585, 0.63), (0.62, 0.72)], 0.018), '#d8dce2', bv=0.006, gl=0.8, sh=0, ol=0.55)
    # the monitor seen from below, blunt nose to the right
    belly = spoly([(0.06, 0.30), (0.13, 0.18), (0.50, 0.15), (0.84, 0.17), (0.94, 0.23), (0.95, 0.37), (0.84, 0.44), (0.50, 0.46), (0.13, 0.43), (0.06, 0.36)], 3)
    S(cv, belly, vgrad('#7a7e88', '#3e424a', 0.15, 0.46), bv=0.03, gl=0.4, sh=0.4)
    hull_lines(cv, belly, [((x, 0.14), (x, 0.47)) for x in (0.22, 0.36, 0.64, 0.78)] + [((0.06, 0.22), (0.95, 0.22)), ((0.06, 0.40), (0.95, 0.40))], 0.3, 0.005)
    D(cv, spoly([(0.84, 0.18), (0.94, 0.24), (0.95, 0.36), (0.84, 0.43), (0.88, 0.30)], 3), '#5a5e66', bevel=0.012)
    for y in (0.24, 0.30, 0.36):
        lamp(cv, 0.06, y, 0.014, '#ffa860', 0.03, 0.8)
    # the keel rack of stacked rods
    S(cv, rrect(0.16, 0.255, 0.80, 0.345, 0.012), '#24262c', bv=0.008, gl=0.3, sh=0.3)
    for k, y in enumerate((0.272, 0.30, 0.328)):
        x1 = 0.78 if k != 1 else 0.50
        S(cv, rrect(0.18, y - 0.011, x1, y + 0.011, 0.01), '#cfd4dc', bv=0.006, gl=0.8, sh=0.1, ol=0.45)
    D(cv, rects([(0.30 + k * 0.12, 0.25, 0.315 + k * 0.12, 0.35) for k in range(5)]), '#5a5e68', outline=0.3)
    D(cv, rect(0.50, 0.29, 0.78, 0.31), '#101114')
    for x in (0.35, 0.65):
        lamp(cv, x, 0.43, 0.007, '#ff4a3a', 0.02, 0.9)
    return fin(cv, 'jade')


@reg
def hz_bombardment_monitor():
    cv = Canvas(8203)
    K.surface(cv, 'mercury', horizon=0.76)
    lowsun = ell(0.80, 0.765, 0.05) * (YN < 0.765)
    cv.glow(ell(0.80, 0.76, 0.05), '#ffe8b0', 0.14, 1.0)
    cv.over('#fffaf0', lowsun)
    cv.add('#ffd890', band(0.70, 0.80) * np.clip(1 - np.abs(XN - 0.8) / 0.5, 0, 1) * 0.3)
    # nuclear pulse flash behind the plate
    cv.glow(ell(0.05, 0.38, 0.04), '#cfe0ff', 0.08, 0.9)
    cv.add('#ffffff', ell(0.05, 0.38, 0.025) * 0.8)
    # shock absorbers and the pusher plate
    for y in (0.33, 0.38, 0.43):
        S(cv, line([(0.17, y), (0.34, y)], 0.022), '#9aa0a8', bv=0.006, gl=0.8, sh=0.2)
        D(cv, rect(0.22, y - 0.014, 0.26, y + 0.014), '#5a5e66', outline=0.4)
    S(cv, ell(0.15, 0.38, 0.04, 0.21), vgrad('#c8a888', '#5a4a3a', 0.17, 0.59), bv=0.025, gl=0.6, sh=0.4)
    # armoured hull with flank turrets, facing right
    hull = spoly([(0.32, 0.29), (0.80, 0.285), (0.90, 0.33), (0.91, 0.43), (0.80, 0.475), (0.32, 0.47)], 3)
    for x in (0.46, 0.60, 0.74):
        turret(cv, x, 0.29, 0.03, '#8a8e96', bang=20, blen=0.08, bw=0.01, n=2)
        turret(cv, x, 0.47, 0.03, '#6a6e76', bang=-20, blen=0.08, bw=0.01, n=2)
    S(cv, hull, vgrad('#9aa0aa', '#4a4e56', 0.29, 0.47), bv=0.03, gl=0.45, sh=0.4)
    hull_lines(cv, hull, [((x, 0.28), (x, 0.48)) for x in (0.42, 0.56, 0.70)] + [((0.32, 0.38), (0.91, 0.38))], 0.35, 0.005)
    D(cv, rect(0.83, 0.35, 0.88, 0.37), '#ffd890', gloss=0.6)
    rim(cv, hull, -0.012, 0.0, '#ffe0a0', 0.5)
    return fin(cv, 'jade')


@reg
def hz_strike_carrier():
    cv = Canvas(8204)
    K.space(cv, '#0c0a1e', neb='#3a2a5a', nstars=80)
    G, Gd = '#7a808c', '#4a4e58'
    deck = poly([(0.22, 0.44), (0.66, 0.22), (0.96, 0.27), (0.42, 0.50)])
    side = poly([(0.42, 0.50), (0.96, 0.27), (0.96, 0.44), (0.42, 0.72)])
    bow = poly([(0.22, 0.44), (0.42, 0.50), (0.42, 0.72), (0.22, 0.63)])
    S(cv, side, vgrad(Gd, '#2a2c32', 0.27, 0.72), bv=0.015, gl=0.3, sh=0.4)
    hull_lines(cv, side, [((x, 0.0), (x, 1.0)) for x in (0.55, 0.68, 0.81)] + [((0.42, 0.60), (0.96, 0.36))], 0.35)
    for x in (0.60, 0.74, 0.88):
        lamp(cv, x, 0.44 - (x - 0.42) * 0.42 + 0.02, 0.006, '#ffd080', 0.015, 0.8)
    S(cv, deck, G, bv=0.012, gl=0.4, sh=0.2)
    cv.over('#e8a030', lines([((0.30, 0.445), (0.72, 0.255)), ((0.36, 0.47), (0.80, 0.27))], 0.005) * deck * 0.7)
    S(cv, bow, '#5a5e68', bv=0.015, gl=0.4, sh=0.3)
    bay = poly([(0.25, 0.48), (0.39, 0.525), (0.39, 0.67), (0.25, 0.61)])
    cv.glow(bay, '#ffa040', 0.04, 0.8)
    S(cv, bay, vgrad('#ffd890', '#c86a20', 0.48, 0.67), bv=0.006, gl=0.2, sh=0, ol=0.6)
    # launch rail and the interceptor sliding out
    cv.add('#ffb050', line([(0.32, 0.60), (0.04, 0.75)], 0.006) * 0.6)
    arrow_craft(cv, 0.15, 0.665, 0.17, 208, col='#d8dce4', glow='#ff9a40')
    # two more waiting on the deck
    arrow_craft(cv, 0.50, 0.36, 0.11, 208, col='#c8ccd4', glow='#ff9a40')
    arrow_craft(cv, 0.66, 0.30, 0.10, 208, col='#c8ccd4', glow='#ff9a40')
    return fin(cv, 'jade')


@reg
def hz_fleet_carrier():
    cv = Canvas(8205)
    K.space(cv, '#0a0a18', nstars=40)
    K.planet(cv, 0.62, 0.66, 0.58, 'jupiter')
    # carrier hull in silhouette, three glowing bays
    plume(cv, (0.95, 0.46), (1.20, 0.46), 0.05, '#6ab0ff')
    hull = spoly([(0.04, 0.45), (0.18, 0.39), (0.86, 0.385), (0.95, 0.42), (0.95, 0.50), (0.86, 0.535), (0.18, 0.535), (0.04, 0.49)], 3)
    S(cv, union(hull, rect(0.32, 0.345, 0.70, 0.40)), vgrad('#5a5e68', '#24262c', 0.34, 0.54), bv=0.02, gl=0.4, sh=0.45)
    hull_lines(cv, hull, [((x, 0.38), (x, 0.54)) for x in (0.30, 0.50, 0.70)], 0.3)
    bays = []
    for x in (0.22, 0.42, 0.62):
        b = rect(x, 0.455, x + 0.10, 0.51)
        cv.glow(b, '#ffb050', 0.03, 0.8)
        S(cv, b, vgrad('#fff0c0', '#e88a30', 0.455, 0.51), bv=0.004, gl=0.2, sh=0, ol=0.6)
        bays.append((x + 0.05, 0.50))
    # squadrons streaming out in formation
    for k, (bx, by) in enumerate(bays):
        for j in range(4):
            t = j + 1
            x = bx - 0.02 - t * 0.05 - k * 0.01
            y = by + 0.05 + t * 0.055 - k * 0.012 * t
            arrow_craft(cv, x, y, 0.045, 200, col='#e6e8ee', glow='#7ac8ff')
    for x in (0.10, 0.90):
        lamp(cv, x, 0.43, 0.007, '#ff4a3a' if x < 0.5 else '#4aff7a', 0.02, 0.9)
    return fin(cv, 'jade')


@reg
def hz_orbital_interceptor():
    cv = Canvas(8206)
    K.space(cv, '#04060e', nstars=70)
    ecx, ecy, er = 0.05, 1.32, 0.98
    disc = ell(ecx, ecy, er)
    cv.over(rgrad(ecx + 0.3, ecy - 0.6, er * 1.2, '#16283e', '#04080e'), disc)
    n2 = noise(cv.rng, 6, 2)
    pts_ = []
    for _ in range(260):
        x_, y_ = cv.rng.random() * 0.95, 0.38 + cv.rng.random() * 0.62
        pts_.append((x_, y_, 0.0035, 0.0035))
    cv.add('#ffd890', ells(pts_, soft=0.8) * np.clip((n2 - 0.42) * 5, 0, 1) * disc * 0.9)
    rimm = sub(ell(ecx, ecy, er + 0.012), ell(ecx, ecy, er - 0.004))
    cv.add('#5ab0ff', blur(rimm, 0.008) * 0.9)
    cv.add('#ffb070', blur(rimm, 0.01) * np.clip((XN - 0.55) / 0.4, 0, 1) * 0.9)
    # large ship in the distance
    big = hullm([(0.5, 0.0), (0.3, 0.1), (-0.5, 0.1), (-0.5, -0.1), (0.3, -0.1)], 0.80, 0.18, 0.16, -8)
    S(cv, big, '#6a6e78', bv=0.006, gl=0.4, sh=0.2, ol=0.5)
    lamp(cv, 0.73, 0.18, 0.005, '#ff5a3a', 0.015, 0.9)
    # three interceptors swinging round in tight formation
    cv.add('#7ab8ff', blur(arc(0.10, 1.10, 0.66, 0.66, 290, 318, 0.006), 0.004) * 0.35)
    for (x, y, s_) in ((0.50, 0.42, 0.22), (0.34, 0.50, 0.17), (0.56, 0.60, 0.17)):
        arrow_craft(cv, x, y, s_, 32, col='#e4e8f0', glow='#4aa0ff', plume_len=0.5)
    return fin(cv, 'jade')


@reg
def hz_torch_interceptor():
    cv = Canvas(8207)
    K.space(cv, '#100804', nstars=30)
    sx, sy = 0.15, 0.15
    cv.glow(ell(sx, sy, 0.14), '#ffb040', 0.30, 1.0)
    K.rays(cv, sx, sy, '#fff0c0', n=14, strength=0.3, length=1.0)
    cv.over(rgrad(sx, sy, 0.17, '#fffef8', '#ffd060', 1.6), ell(sx, sy, 0.17, soft=1.5))
    cv.glow(ell(sx, sy, 0.17), '#fff4d0', 0.05, 0.8)
    for (x, y, s_) in ((0.46, 0.27, 0.28), (0.64, 0.50, 0.34), (0.42, 0.73, 0.28)):
        a = -12
        plume(cv, P1(-0.46, 0, x, y, s_, a), P1(-1.7, 0, x, y, s_, a), s_ * 0.15, '#b05aff', core='#f4e0ff')
        needle = hullm([(0.62, 0.0), (0.25, 0.05), (-0.42, 0.06), (-0.46, 0.0), (-0.42, -0.06), (0.25, -0.05)], x, y, s_, a)
        fins = union(hullm([(-0.20, 0.05), (-0.42, 0.17), (-0.45, 0.05)], x, y, s_, a), hullm([(-0.20, -0.05), (-0.42, -0.17), (-0.45, -0.05)], x, y, s_, a))
        S(cv, union(needle, fins), '#3a3846', bv=0.008, gl=0.5, sh=0.3, ol=0.55)
        nose = hullm([(0.62, 0.0), (0.28, 0.048), (0.28, -0.048)], x, y, s_, a)
        D(cv, nose, '#ffc840', gloss=0.9)
        cv.glow(nose, '#ffd060', 0.015, 0.6)
        rim(cv, union(needle, fins), 0.006, 0.008, '#ffd070', 0.7)
        cx_, cy_ = P1(0.10, 0.0, x, y, s_, a)
        D(cv, ell(cx_, cy_, s_ * 0.03, s_ * 0.022), '#7ab0ff', gloss=0.9)
    return fin(cv, 'jade')


@reg
def hz_orbital_surveyor():
    cv = Canvas(8208)
    K.space(cv, '#060810', nstars=50)
    mcx, mcy, mr = 0.5, 1.58, 1.0
    disc = K.limb(cv, 'moon', y=0.58, r=1.0)
    g = Z()
    for r_ in (0.80, 0.88, 0.95):
        g = union(g, ring(mcx, mcy, r_, r_, 0.004))
    for ang in range(-60, 61, 12):
        a = math.radians(ang - 90)
        g = union(g, line([(mcx + 0.3 * math.cos(a), mcy + 0.3 * math.sin(a)), (mcx + mr * math.cos(a), mcy + mr * math.sin(a))], 0.004))
    cv.add('#6affe0', g * disc * 0.35)
    fp = poly([(0.40, 0.72), (0.60, 0.72), (0.64, 0.82), (0.36, 0.82)])
    cv.add('#6affe0', fp * 0.18)
    cv.add('#aafff0', sub(fp, poly(inset([(0.40, 0.72), (0.60, 0.72), (0.64, 0.82), (0.36, 0.82)], 0.9))) * 0.8)
    cv.add('#aaffe8', blur(poly([(0.48, 0.37), (0.52, 0.37), (0.64, 0.82), (0.36, 0.82)]), 0.02) * 0.12)
    # solar panels on struts
    for (x0, x1) in ((0.09, 0.39), (0.61, 0.91)):
        thin(cv, line([((x0 + x1) / 2, 0.27), (0.5, 0.27)], 0.01), '#9aa0a8')
        pnl = poly([(x0, 0.225), (x1, 0.215), (x1, 0.305), (x0, 0.315)])
        S(cv, pnl, '#2a4aa8', bv=0.008, gl=0.6, sh=0.3)
        cv.over('#8ab0ff', lines([((x0 + k * (x1 - x0) / 5, 0.22), (x0 + k * (x1 - x0) / 5, 0.31)) for k in range(1, 5)] + [((x0, 0.265), (x1, 0.26))], 0.003) * pnl * 0.6)
    body = regpoly(0.5, 0.27, 0.075, 6, 0.0)
    S(cv, body, vgrad('#f0d070', '#a07020', 0.20, 0.34), bv=0.02, gl=0.7, sh=0.3)
    cv.mul(lines([((0.44, 0.24), (0.56, 0.30)), ((0.45, 0.30), (0.55, 0.23))], 0.003) * body, 0.25)
    dome = ell(0.5, 0.355, 0.058, 0.05) * (YN > 0.33)
    S(cv, union(dome, rect(0.44, 0.325, 0.56, 0.34)), '#121620', bv=0.02, gl=0.9, sh=0.2, ol=0.55)
    cv.add('#ffffff', ell(0.48, 0.355, 0.016, 0.01) * 0.7)
    cv.add('#6affe0', ell(0.52, 0.37, 0.01, 0.006) * 0.8)
    thin(cv, line([(0.5, 0.20), (0.5, 0.13)], 0.006), '#c8ccd4')
    lamp(cv, 0.5, 0.13, 0.006, '#ff4a3a', 0.015, 0.9)
    return fin(cv, 'jade')


@reg
def hz_recon_probe():
    cv = Canvas(8209)
    K.space(cv, '#05060c', nstars=80)
    pcx, pcy, pr = 0.70, 0.68, 0.44
    disc = K.planet(cv, pcx, pcy, pr, 'pluto')
    cv.over('#5a2e22', blur(ell(pcx - 0.25, pcy + 0.08, 0.13, 0.22), 0.02) * disc * 0.55)
    heart = union(ell(pcx - 0.05, pcy - 0.05, 0.10, 0.09), ell(pcx + 0.10, pcy - 0.03, 0.09, 0.085),
                  poly([(pcx - 0.14, pcy - 0.03), (pcx + 0.185, pcy - 0.0), (pcx + 0.03, pcy + 0.17)]))
    cv.over('#fbf4e8', blur(heart, 0.006) * disc * 0.9)
    cv.mul(disc * np.clip(((XN - pcx) * 0.5 + (YN - pcy) * 0.6) / pr + 0.2, 0, 1), 0.7)
    # the probe: dark wedge, dish, one sensor eye
    x, y, s_, a = 0.30, 0.33, 0.40, -18
    thin(cv, line([P1(-0.20, 0.0, x, y, s_, a), P1(-0.42, 0.06, x, y, s_, a)], 0.008), '#8a8e96')
    S(cv, ell(*P1(-0.44, 0.065, x, y, s_, a), 0.016), '#5a5e66', bv=0.006, gl=0.5, sh=0.1, ol=0.5)
    w = hullm([(0.34, 0.0), (-0.18, 0.14), (-0.25, 0.0), (-0.18, -0.14)], x, y, s_, a)
    S(cv, w, vgrad('#4a4c58', '#1c1c24', 0.25, 0.42), bv=0.015, gl=0.6, sh=0.35)
    hull_lines(cv, w, [tuple(T([(0.0, -0.1), (0.0, 0.1)], x, y, s_, a))], 0.4)
    dx, dy = P1(-0.06, -0.20, x, y, s_, a)
    thin(cv, line([P1(-0.06, -0.08, x, y, s_, a), (dx, dy)], 0.007), '#9aa0a8')
    S(cv, ellr(dx, dy, 0.075, 0.03, a + 20), '#eceef2', bv=0.012, gl=0.6, sh=0.25)
    D(cv, ellr(dx, dy - 0.004, 0.05, 0.016, a + 20), '#c8ccd4')
    ex, ey = P1(0.20, 0.0, x, y, s_, a)
    lamp(cv, ex, ey, 0.016, '#ffb030', 0.05, 1.0)
    return fin(cv, 'jade')


def suited(cv, x, y, s, a, suit='#e6e8ec', plate='#5a6a4a', visor='#22324a', beam=0.0, pack='#8a8e96', jets=None, glove='#4a4e56'):
    """Space-suited figure lying along direction a (degrees, head forward)."""
    L = lambda pts: T(pts, x, y, s, a)
    P = dict(h=P1(0.42, 0.0, x, y, s, a), n=P1(0.30, 0.0, x, y, s, a), p=P1(-0.02, 0.0, x, y, s, a), dir=1,
             a1=L([(0.34, 0.13), (0.52, 0.11)]), a2=L([(0.36, -0.11), (0.54, -0.14)]),
             l1=L([(-0.24, 0.07), (-0.46, 0.05)]), l2=L([(-0.24, -0.05), (-0.44, -0.12)]))

    def pre():
        if jets:
            for v in (-0.12, -0.22):
                plume(cv, P1(0.02, v, x, y, s, a), P1(-0.20, v - 0.02, x, y, s, a), s * 0.05, jets)
        S(cv, hullm([(0.30, -0.08), (0.0, -0.08), (0.0, -0.24), (0.30, -0.24)], x, y, s, a), pack, bv=s * 0.04, gl=0.4, sh=0.3)

    def mid():
        hx, hy = P['h']
        S(cv, ell(hx, hy, s * 0.11), suit, bv=s * 0.05, gl=0.5, sh=0.2, ol=0.55)
        vx, vy = P1(0.46, 0.035, x, y, s, a)
        S(cv, ell(vx, vy, s * 0.07, s * 0.065), visor, bv=s * 0.03, gl=0.9, sh=0, ol=0.5)
        cv.add('#ffffff', ell(vx - s * 0.02, vy - s * 0.02, s * 0.02) * 0.5)
        D(cv, torso_m(P1(0.26, 0.02, x, y, s, a), P1(0.08, 0.02, x, y, s, a), s * 0.2, s * 0.17), plate, bevel=s * 0.03, gloss=0.4)
        lx, ly = P1(0.47, -0.08, x, y, s, a)
        if beam:
            ex, ey = P1(0.47 + beam, -0.08, x, y, s, a)
            cv.add('#fff6d0', blur(taper([(lx, ly), (ex, ey)], 0.01, beam * s * 0.5), 0.01) * 0.35)
        lamp(cv, lx, ly, s * 0.025, '#fff2c0', s * 0.08, 1.0)
    fig(cv, P, s, suit, legc=darken(suit, 0.08), skin=suit, feet=darken(suit, 0.35), mid=mid, pre=pre, tw=0.30, head=False,
        aw=0.09, lw=0.11, glove=glove)


@reg
def hz_boarding_marines():
    cv = Canvas(8210)
    K.space(cv, '#04060e', nstars=50)
    K.limb(cv, 'earth', y=0.88, r=1.6)
    tgt = poly([(0.74, -0.05), (XR, -0.05), (XR, 0.84), (0.84, 0.80), (0.72, 0.40)])
    S(cv, tgt, vgrad('#7a7e88', '#3a3e46', 0.0, 0.84), bv=0.02, gl=0.3, sh=0.4)
    hull_lines(cv, tgt, [((0.70, y), (XR, y)) for y in (0.16, 0.34, 0.56)] + [((0.86, 0.0), (0.88, 0.80))], 0.35, 0.005)
    lamp(cv, 0.80, 0.28, 0.008, '#ff4a3a', 0.02, 0.9)
    craft = spoly([(XL, 0.28), (0.16, 0.28), (0.27, 0.38), (0.28, 0.66), (0.17, 0.74), (XL, 0.74)], 3)
    S(cv, craft, vgrad('#6a7a5a', '#2e3628', 0.28, 0.74), bv=0.025, gl=0.4, sh=0.4)
    hatch = rect(0.16, 0.42, 0.26, 0.62)
    cv.glow(hatch, '#ffc870', 0.03, 0.6)
    S(cv, hatch, vgrad('#ffe8b0', '#b87a30', 0.42, 0.62), bv=0.005, gl=0.2, sh=0, ol=0.6)
    for (x, y, s_, beam) in ((0.38, 0.70, 0.24, 0.0), (0.54, 0.54, 0.27, 0.5), (0.39, 0.37, 0.25, 0.5)):
        suited(cv, x, y, s_, 12, suit='#dfe2e6', plate='#5a6a4a', beam=beam)
    return fin(cv, 'jade')


@reg
def hz_void_marines():
    cv = Canvas(8211)
    K.space(cv, '#020308', neb='#1a1440', nstars=60)
    hull = poly([(XL, 0.60), (0.40, 0.74), (XR, 0.90), (XR, 1.06), (XL, 1.06)])
    S(cv, hull, vgrad('#4a4e5a', '#1c1e24', 0.6, 1.0), bv=0.02, gl=0.3, sh=0.3)
    hull_lines(cv, hull, [((x, 0.6), (x + 0.1, 1.06)) for x in (0.05, 0.30, 0.55, 0.80)], 0.35, 0.005)
    for k in range(8):
        x = 0.02 + k * 0.13
        lamp(cv, x, 0.62 + x * 0.27 + 0.012, 0.005, '#ffd890', 0.012, 0.9)
    suited(cv, 0.79, 0.23, 0.17, 30, suit='#2c303a', plate='#3a4250', visor='#3ac8ff', pack='#22252c', jets='#5ab0ff', glove='#22252c')
    cv.glow(ell(0.46, 0.44, 0.22, 0.10), '#3a6aff', 0.08, 0.35)
    suited(cv, 0.46, 0.46, 0.56, 28, suit='#5a6274', plate='#8a94a8', visor='#2ac0ff', pack='#3a404c', jets='#5ab0ff', glove='#2a2e36')
    cv.glow(ell(*P1(0.46, 0.035, 0.46, 0.46, 0.56, 28), 0.03), '#3ad0ff', 0.04, 0.6)
    return fin(cv, 'jade')


@reg
def hz_repair_tender():
    cv = Canvas(8212)
    K.space(cv, '#060a14', nstars=50)
    big = poly([(0.42, -0.05), (XR, -0.05), (XR, 0.66), (0.88, 0.70), (0.52, 0.30)])
    S(cv, big, vgrad('#8a8e98', '#4a4e56', 0.0, 0.7), bv=0.02, gl=0.3, sh=0.4)
    hull_lines(cv, big, [((0.40, y), (XR, y + 0.1)) for y in (0.05, 0.20, 0.45)], 0.3, 0.005)
    hole = spoly([(0.66, 0.30), (0.72, 0.27), (0.78, 0.31), (0.77, 0.38), (0.70, 0.40), (0.65, 0.36)], 3)
    cv.mul(blur(hole, 0.03), 0.5)
    S(cv, hole, '#140e0c', bv=0.004, gl=0, sh=0, ol=0.6, depth=-1)
    # the boxy tender with its open tool bay
    tb = rrect(0.08, 0.56, 0.46, 0.86, 0.02)
    S(cv, tb, vgrad('#f0b030', '#a86a10', 0.56, 0.86), bv=0.02, gl=0.4, sh=0.4)
    bay = rect(0.12, 0.62, 0.32, 0.81)
    S(cv, bay, '#1e2026', bv=0.006, gl=0, sh=0, ol=0.5, depth=-1)
    for r_ in range(3):
        for c_ in range(5):
            x, y = 0.14 + c_ * 0.036, 0.64 + r_ * 0.058
            S(cv, rrect(x, y, x + 0.016, y + 0.045, 0.004), ['#c8ccd4', '#e86a2a', '#8a9098'][(r_ + c_) % 3], bv=0.003, gl=0.5, sh=0.1, ol=0.4)
    D(cv, rects([(0.35, 0.60 + k * 0.05, 0.43, 0.63 + k * 0.05) for k in range(5)]), '#2a2a2e', outline=0.3)
    lamp(cv, 0.10, 0.58, 0.007, '#ff4a3a', 0.02, 0.9)
    # two jointed arms holding a hull panel over the breach
    for pts in (((0.38, 0.57), (0.47, 0.42), (0.62, 0.43)), ((0.44, 0.60), (0.60, 0.58), (0.70, 0.47))):
        limb_(cv, pts[:2], 0.036, '#e8e6de', sh=0.3)
        limb_(cv, pts[1:], 0.03, '#d8d6ce', sh=0.3)
        for p in pts:
            S(cv, ell(p[0], p[1], 0.022), '#5a5e66', bv=0.008, gl=0.5, sh=0.1, ol=0.5)
    pnl = rot(rrect(0.60, 0.26, 0.82, 0.40, 0.006), -25, 0.71, 0.33)
    S(cv, pnl, '#b8bec8', bv=0.01, gl=0.5, sh=0.35)
    wx, wy = 0.645, 0.405
    for k in range(10):
        an = cv.rng.random() * 6.28
        L_ = 0.03 + 0.05 * cv.rng.random()
        cv.add('#ffe8a0', line([(wx, wy), (wx + L_ * math.cos(an), wy + L_ * math.sin(an))], 0.003) * 0.9)
    cv.glow(ell(wx, wy, 0.02), '#9ad8ff', 0.06, 1.0)
    cv.add('#ffffff', ell(wx, wy, 0.014) * 1.0)
    return fin(cv, 'jade')


@reg
def hz_fleet_repair_ship():
    cv = Canvas(8213)
    K.space(cv, '#0a0610', nstars=40)
    K.limb(cv, 'mars', y=0.86, r=1.3)
    FR = '#8a8070'

    def beam_(p0, p1, w=0.022):
        m = line([p0, p1], w)
        S(cv, m, FR, bv=0.005, gl=0.4, sh=0.25, ol=0.5)
        L_ = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = int(L_ / 0.035)
        zz = [lerp(p0, p1, k / float(n)) for k in range(n + 1)]
        cv.mul(lines([(zz[k], zz[k + 1]) for k in range(n)], 0.004) * m, 0.0)
        cv.mul(m * (np.sin((XN + YN) * 180) > 0.4), 0.35)
    beam_((0.06, 0.16), (0.94, 0.16))
    beam_((0.06, 0.72), (0.94, 0.72))
    beam_((0.50, 0.16), (0.50, 0.72), 0.016)
    # battered warship in the dock
    plume(cv, (0.86, 0.44), (0.95, 0.44), 0.02, '#ff8a40', a=0.4)
    sh_ = spoly([(0.12, 0.42), (0.22, 0.35), (0.80, 0.34), (0.88, 0.40), (0.88, 0.50), (0.80, 0.55), (0.22, 0.55), (0.12, 0.48)], 3)
    S(cv, sh_, vgrad('#7a7e86', '#3a3c42', 0.34, 0.55), bv=0.025, gl=0.35, sh=0.4)
    scorch = np.clip((noise(cv.rng, 10, 3) - 0.5) * 3, 0, 1)
    cv.mul(scorch * sh_, 0.6)
    for (hx, hy, r_) in ((0.36, 0.42, 0.035), (0.62, 0.47, 0.028)):
        hm = ell(hx, hy, r_, r_ * 0.8)
        cv.glow(hm, '#ff7a20', 0.015, 0.7)
        S(cv, hm, '#120c08', bv=0.004, gl=0, sh=0, ol=0.6, depth=-1)
    D(cv, rect(0.70, 0.36, 0.74, 0.40), '#ffd890', gloss=0.5)
    # arms from the frame
    for pts in (((0.30, 0.16), (0.27, 0.27), (0.34, 0.38)), ((0.66, 0.16), (0.70, 0.28), (0.62, 0.45)), ((0.42, 0.72), (0.40, 0.62), (0.46, 0.54))):
        limb_(cv, pts[:2], 0.022, '#e8c040', sh=0.25)
        limb_(cv, pts[1:], 0.018, '#d8b030', sh=0.25)
        for p in pts[1:]:
            S(cv, ell(p[0], p[1], 0.014), '#4a4e56', bv=0.005, gl=0.5, sh=0, ol=0.5)
        cv.add('#ffffff', ell(pts[2][0], pts[2][1], 0.01) * 0.9)
        cv.glow(ell(pts[2][0], pts[2][1], 0.01), '#9ad8ff', 0.03, 0.9)
    # spare hull sections in a rack
    for k in range(3):
        y = 0.60 + k * 0.035
        S(cv, rrect(0.64, y, 0.88, y + 0.025, 0.01), '#9aa0aa', bv=0.006, gl=0.5, sh=0.3, ol=0.5)
    thin(cv, lines([((0.66, 0.58), (0.66, 0.70)), ((0.86, 0.58), (0.86, 0.70))], 0.008), FR)
    beam_((0.06, 0.12), (0.06, 0.76), 0.02)
    beam_((0.94, 0.12), (0.94, 0.76), 0.02)
    for x in np.arange(0.12, 0.92, 0.1):
        lamp(cv, x, 0.16, 0.005, '#ffe0a0', 0.012, 0.9)
        lamp(cv, x + 0.05, 0.72, 0.005, '#ffe0a0', 0.012, 0.9)
    return fin(cv, 'jade')


@reg
def hz_rescue_tender():
    cv = Canvas(8214)
    K.space(cv, '#060812', nstars=60)
    K.planet(cv, 0.16, 0.16, 0.07, 'earth')
    # damaged habitat module, venting
    cv.over('#ffffff', blur(spoly([(0.80, 0.30), (0.86, 0.18), (0.95, 0.10), (0.99, 0.16), (0.90, 0.26)], 3), 0.02) * 0.45)
    pnl = rot(rect(0.70, 0.10, 0.92, 0.18), 35, 0.74, 0.28)
    S(cv, pnl, '#2a4aa8', bv=0.006, gl=0.5, sh=0.3)
    mod = rrect(0.56, 0.30, 0.94, 0.58, 0.05)
    S(cv, mod, vgrad('#e2e4e8', '#8a8e96', 0.30, 0.58), bv=0.04, gl=0.5, sh=0.4)
    hull_lines(cv, mod, [((x, 0.30), (x, 0.58)) for x in (0.68, 0.80)], 0.3)
    cv.mul(blur(ell(0.84, 0.36, 0.06, 0.04), 0.02) * mod, 0.6)
    S(cv, ell(0.84, 0.36, 0.025, 0.018), '#140e0c', bv=0.003, gl=0, sh=0, ol=0.5)
    S(cv, rrect(0.53, 0.38, 0.58, 0.50, 0.01), '#8a8e96', bv=0.008, gl=0.4, sh=0.2)
    lamp(cv, 0.555, 0.37, 0.006, '#ff4a3a', 0.015, 1.0)
    # two suited people waiting at the hatch
    for (x, y) in ((0.62, 0.27), (0.70, 0.265)):
        S(cv, rrect(x - 0.022, y - 0.03, x + 0.022, y + 0.03, 0.012), '#f2f2ee', bv=0.008, gl=0.4, sh=0.2, ol=0.5)
        S(cv, ell(x, y - 0.045, 0.02), '#f2f2ee', bv=0.008, gl=0.5, sh=0.1, ol=0.5)
        D(cv, ell(x - 0.006, y - 0.045, 0.011, 0.009), '#e8a030', gloss=0.9)
    # rescue tender, white with orange bands, docking collar open toward the hatch
    plume(cv, (0.10, 0.47), (-0.10, 0.48), 0.04, '#7ac0ff')
    tb = spoly([(0.10, 0.40), (0.30, 0.38), (0.42, 0.40), (0.46, 0.44), (0.46, 0.50), (0.42, 0.54), (0.30, 0.56), (0.10, 0.54)], 3)
    S(cv, tb, vgrad('#f8f8f6', '#a8acb4', 0.38, 0.56), bv=0.03, gl=0.5, sh=0.4)
    D(cv, union(rect(0.18, 0.38, 0.23, 0.56), rect(0.30, 0.38, 0.34, 0.56)) * tb, '#f07a1a', gloss=0.4)
    D(cv, rects([(0.37, 0.43, 0.40, 0.45), (0.37, 0.47, 0.40, 0.49)]), '#22324a', gloss=0.8)
    S(cv, ell(0.47, 0.47, 0.022, 0.05), '#c8ccd4', bv=0.01, gl=0.6, sh=0.2, ol=0.5)
    D(cv, ell(0.475, 0.47, 0.012, 0.032), '#2a2e36')
    cv.add('#fff0c0', blur(poly([(0.48, 0.45), (0.48, 0.49), (0.55, 0.52), (0.55, 0.42)]), 0.01) * 0.4)
    lamp(cv, 0.12, 0.40, 0.006, '#ff6a1a', 0.02, 1.0)
    return fin(cv, 'jade')


@reg
def hz_fleet_hospital_ship():
    cv = Canvas(8215)
    K.space(cv, '#060c1a', nstars=60)
    K.planet(cv, 0.84, 0.17, 0.065, 'earth')
    cx, cy, s, a = 0.50, 0.52, 0.86, 14
    plume(cv, P1(-0.50, 0, cx, cy, s, a), P1(-0.80, 0, cx, cy, s, a), 0.035, '#7ac0ff')
    rx, ry = 0.075, 0.24
    rc = P1(-0.08, 0.0, cx, cy, s, a)
    ringm = sub(ellr(rc[0], rc[1], rx, ry, a), ellr(rc[0], rc[1], rx * 0.55, ry * 0.80, a))
    back = ringm * (XN < rc[0])
    S(cv, back, '#c8ccd2', bv=0.012, gl=0.4, sh=0.2, ol=0.5)
    hull = hullm([(0.46, 0.0), (0.40, 0.05), (-0.46, 0.055), (-0.50, 0.03), (-0.50, -0.03), (-0.46, -0.055), (0.40, -0.05)], cx, cy, s, a)
    S(cv, hull, vgrad('#ffffff', '#b0b6c0', 0.4, 0.62), bv=0.02, gl=0.5, sh=0.4)
    D(cv, hullm([(0.30, 0.055), (0.30, -0.055), (0.22, -0.055), (0.22, 0.055)], cx, cy, s, a), '#d42a2a', gloss=0.4)
    D(cv, hullm([(-0.30, 0.055), (-0.30, -0.055), (-0.34, -0.055), (-0.34, 0.055)], cx, cy, s, a), '#d42a2a', gloss=0.4)
    for k in range(4):
        thin(cv, line([rc, P1(-0.08 + 0.0, 0.0, cx, cy, s, a)], 0.006), '#9aa0a8')
    for ang in (60, 120, 240, 300):
        ex, ey = rc[0] + rx * 0.8 * math.cos(math.radians(ang)), rc[1] + ry * 0.85 * math.sin(math.radians(ang))
        thin(cv, line([rc, (ex, ey)], 0.006), '#9aa0a8')
    front = ringm * (XN >= rc[0])
    S(cv, front, '#eef0f4', bv=0.014, gl=0.6, sh=0.3, ol=0.5)
    cv.over('#d42a2a', ellr(rc[0], rc[1], rx * 1.02, ry * 1.02, a) * ringm * (np.abs(YN - rc[1] + (XN - rc[0]) * 0.25) < 0.02) * 0.9)
    # red cross on a white panel, and a shuttle docking at the bow hub
    px, py = P1(0.08, 0.0, cx, cy, s, a)
    S(cv, rrect(px - 0.04, py - 0.035, px + 0.04, py + 0.035, 0.006), '#ffffff', bv=0.005, gl=0.3, sh=0, ol=0.4)
    D(cv, union(rect(px - 0.009, py - 0.028, px + 0.009, py + 0.028), rect(px - 0.03, py - 0.009, px + 0.03, py + 0.009)), '#d42a2a')
    hx, hy = P1(0.50, 0.0, cx, cy, s, a)
    thin(cv, line([(hx - 0.01, hy), (hx + 0.06, hy - 0.015)], 0.014), '#c8ccd4')
    arrow_craft(cv, hx + 0.13, hy - 0.04, 0.13, 194, col='#f4f4f2', glow='#ffd070')
    return fin(cv, 'jade')


@reg
def hz_police_cutter():
    cv = Canvas(8216)
    K.space(cv, '#04060e', nstars=50)
    # docking ring of a crowded habitat, filling the upper left
    rcx, rcy = -0.10, -0.12
    ringm = sub(ell(rcx, rcy, 0.80, 0.62), ell(rcx, rcy, 0.62, 0.46))
    S(cv, ringm, vgrad('#c8ccd4', '#6a6e78', 0.0, 0.5), bv=0.04, gl=0.5, sh=0.4)
    cv.mul(lines([((rcx, rcy), (rcx + math.cos(math.radians(t)), rcy + math.sin(math.radians(t)) * 0.78)) for t in range(0, 91, 10)], 0.005) * ringm, 0.35)
    for t in range(8, 90, 12):
        rr = math.radians(t)
        x, y = rcx + 0.81 * math.cos(rr), rcy + 0.63 * math.sin(rr)
        m = ellr(x + 0.03 * math.cos(rr), y + 0.03 * math.sin(rr), 0.045, 0.02, -t * 0.8)
        S(cv, m, ['#e8a030', '#9aa0aa', '#4a7ac0', '#e8e8e4'][t % 4], bv=0.008, gl=0.5, sh=0.3, ol=0.5)
        lamp(cv, x, y, 0.005, '#ffe0a0', 0.015, 0.9)
    # the cutter: compact, dark blue with white stripes, floodlights on the ring
    cx, cy, s, a = 0.62, 0.66, 0.46, 150
    for v in (-0.06, 0.0, 0.06):
        lx, ly = P1(0.36, v, cx, cy, s, a)
        cv.add('#fff8e0', blur(taper([(lx, ly), (lx - 0.30, ly - 0.22 + v)], 0.01, 0.12), 0.02) * 0.22)
    plume(cv, P1(-0.38, 0, cx, cy, s, a), P1(-0.60, 0, cx, cy, s, a), 0.04, '#7ac0ff')
    body = hullm([(0.38, 0.0), (0.30, 0.13), (-0.30, 0.15), (-0.38, 0.08), (-0.38, -0.08), (-0.30, -0.15), (0.30, -0.13)], cx, cy, s, a)
    S(cv, body, vgrad('#2a4a8a', '#0e1a3a', 0.55, 0.78), bv=0.02, gl=0.5, sh=0.4)
    for u in (0.05, -0.12):
        D(cv, hullm([(u, 0.15), (u - 0.05, 0.15), (u - 0.05, -0.15), (u, -0.15)], cx, cy, s, a) * body, '#f2f4f8', gloss=0.5)
    D(cv, hullm([(0.30, 0.06), (0.20, 0.07), (0.20, -0.07), (0.30, -0.06)], cx, cy, s, a), '#aac8ff', gloss=0.9)
    for v in (-0.09, -0.03, 0.03, 0.09):
        lx, ly = P1(0.35, v, cx, cy, s, a)
        lamp(cv, lx, ly, 0.008, '#fffbe8', 0.02, 1.0)
    bx, by = P1(-0.05, -0.15, cx, cy, s, a)
    lamp(cv, bx, by, 0.008, '#3a7aff', 0.03, 1.0)
    return fin(cv, 'jade')


@reg
def hz_constabulary_cutter():
    cv = Canvas(8217)
    vx, vy = 0.50, 0.40
    cv.fill(rgrad(vx, vy, 0.9, '#3a4a6a', '#0c1220'))
    # converging bay walls, light strips and docked hulls
    for sd in (-1, 1):
        wall = poly([(vx + sd * 0.06, vy - 0.05), (vx + sd * 0.80, -0.30), (vx + sd * 0.80, 1.30), (vx + sd * 0.06, vy + 0.06)])
        cv.over(vgrad('#2a3448', '#141a28', 0.0, 1.0), wall * 0.9)
        for k in range(6):
            t = 0.12 + k * 0.15
            x = vx + sd * (0.06 + t * 0.74)
            hh = 0.04 + t * 0.30
            m = ellr(x - sd * t * 0.06, vy + 0.03 + t * 0.10, 0.03 + t * 0.10, hh * 0.45, 0)
            S(cv, m, mix('#8a909a', '#5a606a', k / 5.0), bv=0.01, gl=0.4, sh=0.2, ol=0.5)
            lamp(cv, x, vy + 0.03 + t * 0.10 - hh * 0.4, 0.004 + t * 0.006, '#ffd890', 0.01, 0.8)
    for (y0, y1) in ((-0.25, -0.25), (1.25, 1.25)):
        pass
    cv.add('#9ad8ff', lines([((vx, vy), (vx + dx_, 1.2)) for dx_ in (-0.9, -0.45, 0.45, 0.9)] + [((vx, vy), (vx + dx_, -0.4)) for dx_ in (-0.9, 0.9)], 0.006) * 0.35)
    cv.glow(ell(vx, vy, 0.05), '#cfe8ff', 0.08, 0.7)
    # the cutter coming down the corridor
    cx, cy, s, a = 0.48, 0.66, 0.50, 200
    plume(cv, P1(-0.40, 0, cx, cy, s, a), P1(-0.62, 0, cx, cy, s, a), 0.04, '#7ac0ff')
    body = hullm([(0.46, 0.0), (0.30, 0.10), (-0.32, 0.13), (-0.40, 0.06), (-0.40, -0.06), (-0.32, -0.13), (0.30, -0.10)], cx, cy, s, a)
    S(cv, body, vgrad('#c8d0dc', '#1a2a5a', 0.55, 0.75), bv=0.025, gl=0.6, sh=0.45)
    D(cv, hullm([(0.46, 0.0), (0.30, 0.10), (-0.32, 0.13), (-0.32, 0.06), (0.30, 0.03)], cx, cy, s, a), '#1e2e6a', gloss=0.5)
    D(cv, hullm([(0.30, 0.04), (0.16, 0.05), (0.16, -0.05), (0.30, -0.04)], cx, cy, s, a), '#9ac0ff', gloss=0.9)
    bx, by = P1(-0.05, -0.06, cx, cy, s, a)
    S(cv, rrect(bx - 0.06, by - 0.014, bx + 0.06, by + 0.012, 0.008), '#2a2e38', bv=0.004, gl=0.4, sh=0.1, ol=0.5)
    lamp(cv, bx - 0.03, by - 0.002, 0.013, '#3a7aff', 0.06, 1.0)
    lamp(cv, bx + 0.03, by - 0.002, 0.013, '#ffffff', 0.05, 1.0)
    return fin(cv, 'jade')


@reg
def hz_belt_prospector():
    cv = Canvas(8218)
    K.space(cv, '#080608', nstars=70)
    for (x, y, r_) in ((0.84, 0.16, 0.035), (0.14, 0.22, 0.025), (0.62, 0.10, 0.02)):
        S(cv, ell(x, y, r_, r_ * 0.8), '#6a645c', bv=0.01, gl=0.2, sh=0, ol=0.4)
    rock = spoly([(-0.10, 0.70), (0.10, 0.60), (0.30, 0.64), (0.50, 0.58), (0.70, 0.62), (0.92, 0.56), (1.12, 0.66), (1.10, 1.10), (-0.10, 1.10)], 4)
    S(cv, rock, vgrad('#9a948a', '#3a3632', 0.56, 1.0), bv=0.04, gl=0.15, sh=0.3)
    n = noise(cv.rng, 12, 3)
    cv.img = np.clip(cv.img * (1 - rock[..., None] * 0.35 * (n[..., None] - 0.5)), 0, 1)
    for (x, y, r_) in ((0.16, 0.78, 0.05), (0.62, 0.86, 0.06), (0.86, 0.72, 0.04)):
        cv.mul(ell(x, y, r_, r_ * 0.4), 0.35)
        cv.add('#ffffff', sub(shift(ell(x, y, r_, r_ * 0.4), 0, 0.006), ell(x, y, r_, r_ * 0.4)) * 0.2)
    # survey beacon
    thin(cv, line([(0.82, 0.62), (0.82, 0.40)], 0.01), '#c8ccd4')
    cv.add('#7affb0', ring(0.82, 0.39, 0.05, 0.05, 0.004) * 0.5 + ring(0.82, 0.39, 0.085, 0.085, 0.003) * 0.3)
    lamp(cv, 0.82, 0.39, 0.016, '#9affc0', 0.06, 1.0)
    # the prospector on its legs, drill biting the rock
    for (x0, x1) in ((0.30, 0.24), (0.52, 0.58)):
        thin(cv, line([(x0, 0.52), (x1, 0.64)], 0.014), '#5a5e66')
        S(cv, ell(x1, 0.645, 0.025, 0.01), '#3a3e46', bv=0.004, sh=0.1, ol=0.4)
    puffs(cv, [(0.66, 0.66, 0.05, 0.025), (0.72, 0.62, 0.04, 0.02)], '#b8b0a2', a=0.6)
    limb_(cv, [(0.52, 0.46), (0.62, 0.50), (0.66, 0.62)], 0.022, '#e8a020', sh=0.3)
    S(cv, poly([(0.645, 0.60), (0.68, 0.60), (0.665, 0.68)]), '#c8ccd4', bv=0.006, gl=0.7, sh=0.2, ol=0.5)
    body = rrect(0.24, 0.34, 0.56, 0.54, 0.03)
    S(cv, body, vgrad('#d8d4c8', '#7a766c', 0.34, 0.54), bv=0.025, gl=0.4, sh=0.4)
    D(cv, rect(0.24, 0.42, 0.56, 0.45) * body, '#e8a020', gloss=0.4)
    D(cv, rrect(0.44, 0.36, 0.54, 0.41, 0.01), '#22324a', gloss=0.9, outline=0.4)
    for k in range(3):
        x = 0.27 + k * 0.045
        S(cv, rrect(x, 0.47, x + 0.035, 0.53, 0.008), '#b8bcc4', bv=0.006, gl=0.6, sh=0.15, ol=0.45)
        D(cv, rect(x, 0.47, x + 0.035, 0.485), '#e86a1a')
    thin(cv, line([(0.30, 0.34), (0.28, 0.26)], 0.008), '#9aa0a8')
    S(cv, ell(0.28, 0.25, 0.03, 0.012), '#e8eaee', bv=0.006, gl=0.6, sh=0.1, ol=0.4)
    return fin(cv, 'jade')


@reg
def hz_ice_hauler():
    cv = Canvas(8219)
    K.space(cv, '#06080e', nstars=60)
    cv.glow(ell(0.88, 0.14, 0.02), '#fff0c0', 0.08, 1.0)
    cv.add('#fffbe8', union(line([(0.80, 0.14), (0.96, 0.14)], 0.004), line([(0.88, 0.07), (0.88, 0.21)], 0.004)) * 0.8)
    cv.add('#ffffff', ell(0.88, 0.14, 0.012) * 1.0)
    cx, cy, s, a = 0.48, 0.54, 0.80, 18
    # truss spine with the drive at the back and the crew module ahead
    plume(cv, P1(-0.56, 0, cx, cy, s, a), P1(-0.95, 0, cx, cy, s, a), 0.06, '#7ab8ff')
    sp = line([P1(-0.52, 0, cx, cy, s, a), P1(0.52, 0, cx, cy, s, a)], 0.016)
    S(cv, sp, '#8a8e96', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
    eng = hullm([(-0.40, 0.08), (-0.56, 0.10), (-0.56, -0.10), (-0.40, -0.08)], cx, cy, s, a)
    S(cv, eng, '#5a5e68', bv=0.012, gl=0.4, sh=0.3)
    ice = poly(T([(-0.36, 0.0), (-0.30, 0.20), (-0.10, 0.27), (0.12, 0.24), (0.32, 0.18), (0.38, 0.02), (0.32, -0.17), (0.10, -0.24), (-0.14, -0.25), (-0.32, -0.16)], cx, cy, s, a))
    S(cv, ice, vgrad('#f2f4f2', '#a8aca8', 0.3, 0.8), bv=0.04, gl=0.4, sh=0.4)
    n = noise(cv.rng, 9, 3)
    cv.over('#8a8270', np.clip((n - 0.5) * 3, 0, 1) * ice * 0.55)
    net = Z()
    for k in range(-6, 7):
        net = union(net, line(T([(k * 0.07 - 0.3, -0.3), (k * 0.07 + 0.3, 0.3)], cx, cy, s, a), 0.005),
                    line(T([(k * 0.07 + 0.3, -0.3), (k * 0.07 - 0.3, 0.3)], cx, cy, s, a), 0.005))
    cv.over('#3a3226', net * ice * 0.8)
    mod = hullm([(0.58, 0.0), (0.54, 0.06), (0.44, 0.06), (0.44, -0.06), (0.54, -0.06)], cx, cy, s, a)
    S(cv, mod, '#e8e8e4', bv=0.012, gl=0.5, sh=0.3)
    mx, my = P1(0.54, 0.0, cx, cy, s, a)
    D(cv, ell(mx, my, 0.012), '#22324a', gloss=0.9)
    lamp(cv, *P1(0.47, -0.06, cx, cy, s, a), 0.006, '#ff4a3a', 0.015, 1.0)
    return fin(cv, 'jade')


@reg
def hz_shuttle_courier():
    cv = Canvas(8220)
    K.space(cv, '#0a0c1c', neb='#2a2a5a', nstars=70)
    K.ring_station(cv, 0.20, 0.22, 0.30, tilt=-12)
    K.cylinder_hab(cv, 0.82, 0.80, 0.34, tilt=28)
    cx, cy, s, a = 0.50, 0.50, 0.50, 32
    for v in (-0.10, 0.0, 0.10):
        p0 = P1(-0.40, v, cx, cy, s, a)
        p1 = P1(-0.95, v, cx, cy, s, a)
        cv.add('#cfe0ff', blur(line([p0, p1], 0.004), 0.004) * 0.5)
    plume(cv, P1(-0.34, 0, cx, cy, s, a), P1(-0.60, 0, cx, cy, s, a), 0.04, '#7ac0ff')
    body = hullm([(0.46, 0.0), (0.34, 0.08), (0.0, 0.10), (-0.34, 0.09), (-0.34, -0.09), (0.0, -0.10), (0.34, -0.08)], cx, cy, s, a)
    S(cv, body, vgrad('#ffffff', '#9aa2ae', 0.35, 0.65), bv=0.025, gl=0.8, sh=0.4)
    D(cv, hullm([(0.34, 0.035), (0.22, 0.05), (0.22, -0.05), (0.34, -0.035)], cx, cy, s, a), '#22324a', gloss=0.9)
    pod = hullm([(0.14, 0.10), (0.14, 0.24), (-0.26, 0.24), (-0.26, 0.10)], cx, cy, s, a)
    S(cv, pod, '#c8402a', bv=0.012, gl=0.5, sh=0.3)
    ex, ey = P1(-0.06, 0.17, cx, cy, s, a)
    env = rot(rect(ex - 0.045, ey - 0.028, ex + 0.045, ey + 0.028), a, ex, ey)
    S(cv, env, '#f6f2e8', bv=0.004, gl=0.3, sh=0, ol=0.5)
    cv.over('#8a6a4a', rot(line([(ex - 0.045, ey - 0.026), (ex, ey + 0.004), (ex + 0.045, ey - 0.026)], 0.005), a, ex, ey) * 0.9)
    cv.add('#ffffff', line(T([(0.40, -0.04), (0.10, -0.08)], cx, cy, s, a), 0.006) * 0.7)
    return fin(cv, 'jade')


@reg
def hz_flagship_gagarin():
    cv = Canvas(8221)
    K.space(cv, '#04081a', nstars=50)
    K.limb(cv, 'earth', y=0.72, r=1.2)
    cv.add('#ffb060', blur(sub(ell(0.5, 1.92, 1.215, 1.215), ell(0.5, 1.92, 1.195, 1.195)), 0.012) * np.clip((XN - 0.45) / 0.5, 0, 1) * 1.0)
    cv.glow(ell(0.95, 0.76, 0.03), '#fff0c0', 0.10, 1.0)
    cx, cy, s, a = 0.47, 0.42, 0.84, 22
    plume(cv, P1(-0.48, 0, cx, cy, s, a), P1(-1.15, 0, cx, cy, s, a), 0.07, '#8ac8ff')
    for sd in (1, -1):
        S(cv, hullm([(-0.20, 0.06 * sd), (-0.40, 0.20 * sd), (-0.46, 0.20 * sd), (-0.40, 0.06 * sd)], cx, cy, s, a), '#d8dce2', bv=0.008, gl=0.5, sh=0.3)
    hull = hullm([(0.55, 0.0), (0.38, 0.06), (0.0, 0.075), (-0.42, 0.07), (-0.48, 0.04), (-0.48, -0.04), (-0.42, -0.07), (0.0, -0.075), (0.38, -0.06)], cx, cy, s, a)
    S(cv, hull, vgrad('#ffffff', '#aeb4be', 0.3, 0.55), bv=0.022, gl=0.6, sh=0.4)
    D(cv, union(hullm([(0.40, 0.06), (0.30, 0.07), (0.30, -0.07), (0.40, -0.06)], cx, cy, s, a),
                hullm([(-0.30, 0.075), (-0.36, 0.075), (-0.36, -0.075), (-0.30, -0.075)], cx, cy, s, a)) * hull, '#c8202a', gloss=0.4)
    ex, ey = P1(0.06, 0.0, cx, cy, s, a)
    S(cv, ell(ex, ey, 0.045), '#ffffff', bv=0.01, gl=0.4, sh=0, ol=0.45)
    D(cv, star(ex, ey, 0.038, 5, 0.42), '#d0202a', bevel=0.006, gloss=0.5)
    D(cv, hullm([(0.52, 0.0), (0.44, 0.03), (0.40, 0.0), (0.44, -0.03)], cx, cy, s, a), '#22324a', gloss=0.9)
    rim(cv, hull, -0.006, 0.006, '#ffd090', 0.5)
    return fin(cv, 'jade')


@reg
def hz_flagship_goddard():
    cv = Canvas(8222)
    K.space(cv, '#0a0a1a', nstars=50)
    K.planet(cv, 0.76, 0.24, 0.13, 'saturn')
    plume(cv, (0.92, 0.52), (1.15, 0.52), 0.05, '#7ab8ff')
    # layered armour, bow to the left
    for k, (y0, y1, x0, col) in enumerate(((0.38, 0.66, 0.10, '#4a4e58'), (0.41, 0.63, 0.16, '#5e636e'), (0.44, 0.60, 0.24, '#727884'))):
        m = poly([(x0, (y0 + y1) / 2), (x0 + 0.08, y0), (0.92, y0 + 0.01), (0.92, y1 - 0.01), (x0 + 0.08, y1)])
        S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), y0, y1), bv=0.015, gl=0.45, sh=0.4)
    hull_lines(cv, rect(0.24, 0.44, 0.92, 0.60), [((x, 0.44), (x, 0.60)) for x in (0.40, 0.56, 0.72)], 0.35)
    for x in (0.42, 0.58, 0.74):
        turret(cv, x, 0.38, 0.034, '#8a909c', bang=168, blen=0.10, bw=0.011, n=2)
    S(cv, rect(0.60, 0.30, 0.70, 0.385), '#6a707c', bv=0.01, gl=0.4, sh=0.3)
    D(cv, rect(0.62, 0.315, 0.68, 0.33), '#ffd890', gloss=0.5)
    # bow emblem: a small antique rocket on its launch frame
    ex, ey = 0.20, 0.51
    S(cv, ell(ex, ey, 0.05), '#f2eee4', bv=0.01, gl=0.4, sh=0.1, ol=0.5)
    em = union(line([(ex - 0.02, ey + 0.035), (ex - 0.02, ey - 0.035)], 0.005), line([(ex + 0.02, ey + 0.035), (ex + 0.02, ey - 0.035)], 0.005),
               line([(ex - 0.02, ey + 0.035), (ex + 0.02, ey + 0.035)], 0.005), line([(ex, ey - 0.028), (ex, ey + 0.012)], 0.004),
               ell(ex, ey - 0.03, 0.009, 0.012), rect(ex - 0.008, ey + 0.012, ex + 0.008, ey + 0.026))
    cv.over('#1e2a5a', em)
    lamp(cv, 0.12, 0.52, 0.006, '#ff4a3a', 0.02, 1.0)
    return fin(cv, 'jade')


@reg
def hz_flagship_johnson():
    cv = Canvas(8223)
    K.space(cv, '#060a1e', neb='#1a2a5a', nstars=90)
    G = '#f0d890'
    orbit = union(rot(ring(0.50, 0.50, 0.40, 0.18, 0.004), 15, 0.5, 0.5), rot(ring(0.48, 0.52, 0.30, 0.12, 0.004), -8, 0.5, 0.5),
                  rot(ring(0.30, 0.30, 0.14, 0.14, 0.003), 0, 0.3, 0.3))
    cv.add(G, orbit * 0.35)
    tr = bez((0.10, 0.80), (0.40, 0.10), (0.92, 0.28), 30)
    dots = Z()
    for k in range(0, len(tr) - 1, 2):
        dots = union(dots, line([tr[k], tr[k + 1]], 0.004))
    cv.add(G, dots * 0.55)
    for (x, y) in (tr[6], tr[16], tr[26]):
        cv.add(G, ring(x, y, 0.016, 0.016, 0.004) * 0.7)
    cv.add(G, lines([((0.12 + k * 0.03, 0.92), (0.12 + k * 0.03, 0.90 - 0.012 * (k % 3 == 0))) for k in range(10)], 0.003) * 0.4)
    cv.add(G, lines([((0.66, 0.84), (0.90, 0.84)), ((0.66, 0.87), (0.84, 0.87)), ((0.66, 0.81), (0.78, 0.81))], 0.003) * 0.3)
    # the survey ship: slender hull, two big dishes, navigation lights
    cx, cy, s, a = 0.50, 0.54, 0.80, 12
    plume(cv, P1(-0.46, 0, cx, cy, s, a), P1(-0.70, 0, cx, cy, s, a), 0.03, '#7ab8ff')
    hull = hullm([(0.50, 0.0), (0.34, 0.04), (0.10, 0.05), (-0.30, 0.06), (-0.46, 0.04), (-0.46, -0.04), (-0.30, -0.06), (0.10, -0.05), (0.34, -0.04)], cx, cy, s, a)
    S(cv, hull, vgrad('#eef0f4', '#8a909c', 0.45, 0.62), bv=0.02, gl=0.55, sh=0.4)
    D(cv, hullm([(0.30, 0.05), (0.30, -0.05), (0.26, -0.05), (0.26, 0.05)], cx, cy, s, a) * hull, '#3a6ac8', gloss=0.5)
    for (u, v, r_, tilt) in ((0.0, -0.20, 0.13, 30), (-0.24, -0.16, 0.10, 40)):
        bx, by = P1(u, -0.05, cx, cy, s, a)
        dx, dy = P1(u, v, cx, cy, s, a)
        thin(cv, line([(bx, by), (dx, dy)], 0.01), '#9aa0a8')
        S(cv, ellr(dx, dy, r_, r_ * 0.38, a + tilt), '#f4f6f8', bv=0.02, gl=0.6, sh=0.35)
        D(cv, ellr(dx + 0.004, dy - 0.006, r_ * 0.75, r_ * 0.24, a + tilt), '#c8ccd4')
        fx, fy = dx - 0.02, dy - 0.05
        thin(cv, line([(dx, dy), (fx, fy)], 0.004), '#9aa0a8')
        S(cv, ell(fx, fy, 0.008), '#ffcf5a', bv=0.003, gl=0.8, sh=0, ol=0.4)
    for (u, v, c) in ((0.40, 0.04, '#40ff70'), (0.40, -0.04, '#ff3a3a'), (-0.40, 0.0, '#ffffff'), (0.10, -0.05, '#ffffff')):
        lamp(cv, *P1(u, v, cx, cy, s, a), 0.008, c, 0.03, 1.0)
    return fin(cv, 'jade')


@reg
def hz_flagship_ride():
    cv = Canvas(8224)
    K.space(cv, '#04081a', nstars=40)
    K.limb(cv, 'earth', y=0.76, r=1.0)
    cv.add('#9ad0ff', blur(sub(ell(0.5, 1.76, 1.02, 1.02), ell(0.5, 1.76, 1.0, 1.0)), 0.01) * 0.8)
    cx, cy = 0.50, 0.40
    rx, ry, tl = 0.36, 0.11, -8
    ringo = rot(sub(ell(cx, cy, rx, ry), ell(cx, cy, rx * 0.80, ry * 0.62)), tl, cx, cy)
    S(cv, ringo * (YN < cy), '#c8ccd2', bv=0.015, gl=0.4, sh=0.2, ol=0.5)
    for ang in (200, 340):
        ex, ey = T([(rx * 0.85 * math.cos(math.radians(ang)), ry * 0.75 * math.sin(math.radians(ang)))], cx, cy, 1.0, tl)[0]
        thin(cv, line([(cx, cy), (ex, ey)], 0.008), '#a8aeb8')
    # the hull, standing tall through the ring
    hull = spoly([(0.47, 0.10), (0.53, 0.10), (0.56, 0.18), (0.56, 0.66), (0.53, 0.72), (0.47, 0.72), (0.44, 0.66), (0.44, 0.18)], 3)
    plume(cv, (0.50, 0.73), (0.50, 0.90), 0.04, '#7ab8ff', a=0.6)
    S(cv, hull, hgrad('#ffffff', '#a8aeb8', 0.44, 0.56), bv=0.025, gl=0.55, sh=0.4)
    hull_lines(cv, hull, [((0.44, y), (0.56, y)) for y in (0.24, 0.52, 0.62)], 0.3)
    for ang in (30, 150):
        ex, ey = T([(rx * 0.85 * math.cos(math.radians(ang)), ry * 0.75 * math.sin(math.radians(ang)))], cx, cy, 1.0, tl)[0]
        thin(cv, line([(cx, cy), (ex, ey)], 0.008), '#c8ccd4')
    S(cv, ringo * (YN >= cy), '#f2f4f6', bv=0.016, gl=0.6, sh=0.35, ol=0.5)
    S(cv, ell(0.50, 0.27, 0.042), '#ffffff', bv=0.008, gl=0.4, sh=0, ol=0.45)
    D(cv, ell(0.50, 0.27, 0.033), '#6aa8e8', bevel=0.008, gloss=0.5)
    D(cv, union(rect(0.493, 0.25, 0.507, 0.29), rect(0.48, 0.263, 0.52, 0.277)), '#ffffff')
    # rescue shuttles coming in to the bays
    for (x, y, an) in ((0.80, 0.22, 200), (0.22, 0.64, 20)):
        arrow_craft(cv, x, y, 0.12, an, col='#f6f6f2', glow='#ffb050')
    lamp(cv, 0.50, 0.10, 0.007, '#ff4a3a', 0.02, 1.0)
    return fin(cv, 'jade')


@reg
def hz_flagship_korolev():
    cv = Canvas(8225)
    K.space(cv, '#0a0608', neb='#3a1a1a', nstars=60)
    cv.glow(ell(0.14, 0.15, 0.014), '#ff6a3a', 0.04, 1.0)
    S(cv, ell(0.14, 0.15, 0.014), '#e05a30', bv=0.006, gl=0.4, sh=0, ol=0.3)
    # colossal carrier, its flight deck running off both edges
    deck = poly([(-0.10, 0.80), (1.10, 0.30), (1.10, 0.42), (-0.10, 0.96)])
    side = poly([(-0.10, 0.96), (1.10, 0.42), (1.10, 0.56), (-0.10, 1.12)])
    S(cv, side, vgrad('#4a4e58', '#24262c', 0.42, 1.0), bv=0.015, gl=0.3, sh=0.4)
    for k in range(9):
        x = 0.02 + k * 0.115
        y = 0.96 - (x + 0.10) * 0.45 + 0.04
        b = poly([(x, y), (x + 0.07, y - 0.03), (x + 0.07, y), (x, y + 0.03)])
        cv.glow(b, '#ffb050', 0.02, 0.6)
        D(cv, b, '#ffd890', gloss=0.3, outline=0.4)
    S(cv, deck, vgrad('#8a909a', '#5a5e68', 0.3, 0.96), bv=0.012, gl=0.4, sh=0.3)
    cv.over('#e8c040', lines([((-0.10, 0.88), (1.10, 0.36))], 0.006) * deck * 0.8)
    cv.over('#f2f2ee', lines([((x, 0.88 - (x + 0.1) * 0.433), (x + 0.04, 0.88 - (x + 0.14) * 0.433)) for x in np.arange(-0.05, 1.05, 0.09)], 0.005) * deck * 0.6)
    hull_lines(cv, deck, [((x, 0.0), (x + 0.06, 1.0)) for x in np.arange(-0.05, 1.1, 0.18)], 0.25)
    S(cv, poly([(0.56, 0.47), (0.60, 0.42), (0.72, 0.37), (0.72, 0.43), (0.60, 0.50)]), '#6a707c', bv=0.01, gl=0.4, sh=0.3)
    # swarms of small craft
    rng = cv.rng
    for i in range(26):
        x = 0.12 + 0.80 * rng.random()
        y = 0.10 + 0.55 * rng.random()
        if y > 0.92 - (x + 0.1) * 0.433 - 0.06:
            continue
        s_ = 0.03 + 0.03 * rng.random()
        arrow_craft(cv, x, y, s_, 150, col='#d8dce4', glow='#ffb050')
    return fin(cv, 'jade')


@reg
def hz_flagship_tsiolkovsky():
    cv = Canvas(8226)
    K.surface(cv, 'moon', horizon=0.80, sky_body='earth', sky_pos=(0.86, 0.15, 0.055))
    # immense dark monitor, bow to the left, a forest of barrels along the spine
    for k in range(9):
        x = 0.22 + k * 0.08
        thin(cv, line([(x, 0.42), (x - 0.10, 0.22 - 0.01 * (k % 2))], 0.02), '#3a3c44', sh=0.2, ol=0.55)
        D(cv, ell(x - 0.10, 0.22 - 0.01 * (k % 2), 0.011), '#16161a')
    for k in range(5):
        x = 0.24 + k * 0.15
        S(cv, ell(x + 0.03, 0.42, 0.055, 0.04), '#3e4048', bv=0.02, gl=0.5, sh=0.3)
    hull = poly([(0.06, 0.53), (0.14, 0.42), (1.10, 0.40), (1.10, 0.70), (0.14, 0.68)])
    S(cv, hull, vgrad('#4a4c56', '#18181e', 0.40, 0.70), bv=0.025, gl=0.4, sh=0.45)
    hull_lines(cv, hull, [((x, 0.40), (x, 0.70)) for x in (0.40, 0.62, 0.84)] + [((0.14, 0.56), (1.1, 0.56))], 0.35, 0.005)
    for x in np.arange(0.30, 1.0, 0.08):
        lamp(cv, x, 0.62, 0.004, '#ffd890', 0.01, 0.8)
    # etched rocket diagram on the bow plate
    E = '#9ad8ff'
    et = union(rot(ring(0.24, 0.55, 0.075, 0.022, 0.004), 0, 0.24, 0.55), line([(0.165, 0.55), (0.145, 0.535), (0.145, 0.565), (0.165, 0.55)], 0.003),
               line([(0.315, 0.55), (0.34, 0.53)], 0.003), line([(0.315, 0.55), (0.34, 0.57)], 0.003), line([(0.19, 0.55), (0.30, 0.55)], 0.002),
               line([(0.22, 0.535), (0.22, 0.565)], 0.002), line([(0.26, 0.535), (0.26, 0.565)], 0.002))
    cv.add(E, et * 0.85)
    cv.glow(et, E, 0.01, 0.3)
    rim(cv, hull, 0.0, 0.01, '#c8d0dc', 0.3)
    return fin(cv, 'jade')


# ====================================================================== MU - culture units of named peoples
def rotl(pts, deg, pu, pv):
    """Rotate local (u right, v up) points about (pu, pv) by deg (counter-clockwise)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(pu + (u - pu) * ca - (v - pv) * sa, pv + (u - pu) * sa + (v - pv) * ca) for (u, v) in pts]


def horse(cv, cx, base, s, d=1, col='#7a4a28', mane='#2a1a10', gait='gallop', neck=0.0, far_dk=0.3, hoof='#1e1814',
          blaze=None, after_body=None):
    """Side-view horse, s = height at the withers, facing d (+1 right).  Returns the local->picture mapping."""
    f = lambda u, v: (cx + d * u * s, base - v * s)
    F = lambda pts: [f(u, v) for (u, v) in pts]
    if gait == 'gallop':
        far = [[(0.30, 0.64), (0.44, 0.46), (0.52, 0.30), (0.62, 0.26)], [(-0.34, 0.68), (-0.40, 0.44), (-0.28, 0.26), (-0.18, 0.16)]]
        near = [[(0.36, 0.64), (0.58, 0.52), (0.78, 0.42), (0.90, 0.40)], [(-0.38, 0.66), (-0.58, 0.48), (-0.80, 0.34), (-0.92, 0.30)]]
        lift = 0.06
    else:
        far = [[(0.30, 0.64), (0.31, 0.34), (0.30, 0.06), (0.33, 0.0)], [(-0.36, 0.66), (-0.30, 0.38), (-0.36, 0.06), (-0.33, 0.0)]]
        near = [[(0.38, 0.64), (0.40, 0.34), (0.40, 0.06), (0.43, 0.0)], [(-0.30, 0.66), (-0.24, 0.38), (-0.30, 0.06), (-0.27, 0.0)]]
        lift = 0.0

    def legs(L, dk):
        c = darken(col, dk)
        for pts in L:
            pts = [(u, v + lift) for (u, v) in pts]
            P = F(pts)
            limb_(cv, P[0:2], 0.13 * s, c, sh=0.2)
            limb_(cv, P[1:3], 0.075 * s, c, sh=0.2)
            limb_(cv, P[2:4], 0.065 * s, c, sh=0.15)
            S(cv, ell(P[3][0], P[3][1], 0.05 * s, 0.04 * s), darken(hoof, dk * 0.5), bv=0.01 * s, gl=0.3, sh=0.1, ol=0.45)
    legs(far, far_dk)
    if gait == 'gallop':
        tl = taper(F([(-0.48, 0.86 + lift), (-0.68, 0.88 + lift), (-0.86, 0.80 + lift), (-1.0, 0.72 + lift)]), 0.13 * s, 0.03 * s)
    else:
        tl = taper(F([(-0.48, 0.84), (-0.56, 0.70), (-0.58, 0.50), (-0.56, 0.34)]), 0.12 * s, 0.04 * s)
    S(cv, tl, mane, bv=0.02 * s, gl=0.2, sh=0.2, ol=0.5)
    pv = 0.80 + lift
    nk = rotl([(0.20, 0.86), (0.42, 0.60), (0.66, 1.02), (0.58, 1.20), (0.50, 1.22)], neck, 0.30, pv)
    hd = rotl([(0.50, 1.22), (0.62, 1.24), (0.92, 1.02), (0.92, 0.95), (0.84, 0.92), (0.64, 1.02)], neck, 0.30, pv)
    ear = rotl([(0.52, 1.20), (0.52, 1.34), (0.59, 1.22)], neck, 0.30, pv)
    nk = [(u, v + lift - 0.0) for (u, v) in nk]
    body = union(ell(*f(0.0, 0.72 + lift), 0.44 * s, 0.18 * s), ell(*f(0.32, 0.72 + lift), 0.17 * s, 0.19 * s),
                 ell(*f(-0.34, 0.75 + lift), 0.18 * s, 0.19 * s), spoly(F(nk), 3), spoly(F(hd), 3), poly(F(ear)))
    S(cv, body, col, bv=0.06 * s, gl=0.3, sh=0.3, ol=0.5)
    mn = rotl([(0.20, 0.90), (0.36, 1.06), (0.52, 1.24)], neck, 0.30, pv)
    S(cv, taper(F(mn), 0.10 * s, 0.05 * s), mane, bv=0.02 * s, gl=0.2, sh=0, ol=0.45)
    e = rotl([(0.70, 1.12)], neck, 0.30, pv)[0]
    D(cv, ell(*f(*e), 0.025 * s), '#100806')
    no = rotl([(0.89, 0.98)], neck, 0.30, pv)[0]
    D(cv, ell(*f(*no), 0.02 * s), darken(col, 0.5))
    if blaze:
        bz = rotl([(0.66, 1.16), (0.90, 0.98), (0.86, 0.96), (0.64, 1.12)], neck, 0.30, pv)
        D(cv, poly(F(bz)), blaze)
    if after_body:
        after_body(f)
    legs(near, 0.0)
    return f


def rider(cv, f, s, d, cloth, legc, skin, lean=0.0, a1=None, a2=None, mid=None, pre=None, boots='#2a1a10', tw=0.22, lift=0.06):
    """Rider seated on a horse drawn with mapping f (local u forward, v up; s = withers height)."""
    P = dict(p=f(-0.02, 0.94 + lift), n=f(0.08 + lean, 1.40 + lift), h=f(0.11 + lean * 1.3, 1.56 + lift), dir=d,
             l1=[f(0.18, 0.74 + lift), f(0.10, 0.50 + lift)])
    if a1:
        P['a1'] = [f(u, v + lift) for (u, v) in a1]
    if a2:
        P['a2'] = [f(u, v + lift) for (u, v) in a2]
    fig(cv, P, s * 1.2, cloth, legc=legc, skin=skin, feet=boots, mid=mid, pre=pre, tw=tw)
    return P


@reg
def hz_viet_minh_artillery():
    cv = Canvas(8301)
    sky2(cv, '#94aa9a', '#e2e8d8', '#ffffff', horizon=0.50, clouds=0.4)
    K.hills(cv, 0.36, '#7a9a80', 0.05)
    cv.over('#eef2e8', band(0.30, 0.52) * 0.45)
    K.hills(cv, 0.46, '#4a7a50', 0.05)
    cv.over('#e6ece0', band(0.42, 0.56) * 0.35)
    slope = poly([(XL, 0.50), (0.30, 0.46), (0.70, 0.54), (XR, 0.66), (XR, 1.06), (XL, 1.06)])
    S(cv, slope, vgrad('#3e6a3a', '#1e3a20', 0.5, 1.0), bv=0.02, gl=0.1, sh=0.2, ol=0.3)
    rng = cv.rng
    for i in range(30):
        x = XL + (XR - XL) * rng.random()
        y = 0.50 + 0.45 * rng.random()
        S(cv, ell(x, y, 0.03 + 0.03 * rng.random(), 0.02 + 0.02 * rng.random()), ['#2e5a2c', '#4a7a3a', '#3a6a34'][i % 3], bv=0.01, gl=0.15, sh=0.15, ol=0.3)
    # log-roofed casemate dug into the hill
    S(cv, poly([(0.08, 0.70), (0.14, 0.50), (0.62, 0.50), (0.68, 0.70)]), '#5a4630', bv=0.02, gl=0.1, sh=0.3)
    S(cv, rect(0.20, 0.55, 0.56, 0.69), '#120e0a', bv=0.006, gl=0, sh=0, ol=0.6, depth=-1)
    for k in range(3):
        y = 0.43 + k * 0.035
        S(cv, rrect(0.10 + k * 0.01, y, 0.66 - k * 0.01, y + 0.034, 0.016), ['#7a5a38', '#6a4a2c', '#8a6640'][k], bv=0.012, gl=0.2, sh=0.25, ol=0.5)
        for x in (0.12 + k * 0.01, 0.64 - k * 0.01):
            D(cv, ell(x, y + 0.017, 0.012, 0.015), '#c8a070', outline=0.3)
    for (x, y, r_) in ((0.16, 0.41, 0.06), (0.30, 0.39, 0.07), (0.46, 0.40, 0.07), (0.60, 0.41, 0.06), (0.38, 0.36, 0.05)):
        S(cv, ell(x, y, r_, r_ * 0.6), '#3e7a36', bv=0.015, gl=0.2, sh=0.2, ol=0.4)
        cv.over('#5a9a46', lines([((x - r_, y), (x + r_ * 0.6, y - r_ * 0.4)), ((x, y + r_ * 0.3), (x + r_, y - r_ * 0.2))], 0.006) * 0.7)
    # the howitzer barrel poking out of the opening
    S(cv, rrect(0.26, 0.58, 0.44, 0.68, 0.01), '#4a5034', bv=0.01, gl=0.3, sh=0.2)
    S(cv, union(line([(0.36, 0.62), (0.80, 0.555)], 0.034), line([(0.76, 0.56), (0.82, 0.552)], 0.048)), '#4e5638', bv=0.012, gl=0.5, sh=0.35)
    D(cv, ell(0.825, 0.552, 0.012, 0.02), '#141410')
    # two gun crew in pith helmets
    for (x, base, sz, d, sk) in ((0.66, 0.97, 0.36, 1, '#b07850'), (0.84, 0.95, 0.40, -1, '#a87048')):
        def mid(x=x, base=base, sz=sz, d=d):
            hx, hy = x + 0.01 * d, base - sz * 0.86
            S(cv, union(ell(hx, hy - sz * 0.03, sz * 0.10, sz * 0.075) * band(0, hy - sz * 0.01), ell(hx, hy - sz * 0.012, sz * 0.15, sz * 0.03)), '#a0946a', bv=0.01, gl=0.3, sh=0.1, ol=0.5)
        P = dict(h=(x + 0.01 * d, base - sz * 0.83), n=(x, base - sz * 0.74), p=(x, base - sz * 0.45), dir=d,
                 a2=[(x + 0.06 * d, base - sz * 0.58), (x + 0.10 * d, base - sz * 0.50)], l2=[(x - 0.03 * d, base - sz * 0.22), (x - 0.05 * d, base - 0.01)],
                 l1=[(x + 0.04 * d, base - sz * 0.22), (x + 0.05 * d, base - 0.01)], a1=[(x + 0.07 * d, base - sz * 0.56), (x + 0.12 * d, base - sz * 0.58)])
        fig(cv, P, sz, '#7a7a4e', legc='#6a6a42', skin=sk, feet='#2a2418', mid=mid, tw=0.24)
    S(cv, rrect(0.735, 0.70, 0.79, 0.82, 0.01), '#8a7a3a', bv=0.008, gl=0.5, sh=0.2)
    D(cv, ell(0.762, 0.70, 0.02, 0.008), '#c8a040', gloss=0.8)
    return fin(cv, 'jade')


@reg
def hz_velaikkarar():
    cv = Canvas(8302)
    sky2(cv, '#e09a5a', '#fbe4b8', '#fff2d8', horizon=0.84, clouds=0.2)
    ST, STd = '#d8a868', '#9a6a3a'
    # stepped gopuram gateway tower behind him
    for k in range(6):
        y1 = 0.84 - k * 0.11
        w = 0.34 - k * 0.04
        tier = poly([(0.5 - w, y1), (0.5 - w + 0.02, y1 - 0.11), (0.5 + w - 0.02, y1 - 0.11), (0.5 + w, y1)])
        S(cv, tier, vgrad(lighten(ST, 0.1), STd, y1 - 0.11, y1), bv=0.01, gl=0.2, sh=0.3, ol=0.45)
        cv.mul(rects([(0.5 - w + 0.04 + j * 0.06, y1 - 0.085, 0.5 - w + 0.065 + j * 0.06, y1 - 0.03) for j in range(int((2 * w - 0.06) / 0.06))]) * tier, 0.35)
        D(cv, rect(0.5 - w, y1 - 0.012, 0.5 + w, y1), '#b8382a')
    crown = union(ell(0.5, 0.17, 0.12, 0.05) * band(0, 0.17), rect(0.38, 0.16, 0.62, 0.18))
    S(cv, crown, '#c8783a', bv=0.012, gl=0.3, sh=0.3)
    for x in (0.42, 0.50, 0.58):
        S(cv, union(ell(x, 0.105, 0.012, 0.016), rect(x - 0.004, 0.08, x + 0.004, 0.105)), '#f0c040', bv=0.004, gl=0.8, sh=0.1, ol=0.4)
    S(cv, union(rect(0.38, 0.56, 0.62, 0.86), ell(0.5, 0.56, 0.12, 0.08)), '#2a1a12', bv=0.006, gl=0, sh=0, ol=0.5, depth=-1)
    ground(cv, 0.86, '#c89a60', tex=0.2)
    skin, cloth, gold = '#7a4a2c', '#f6f2e6', '#f0c040'

    def pre():
        sw = union(line([(0.31, 0.60), (0.27, 0.12)], 0.022), poly([(0.262, 0.125), (0.27, 0.085), (0.282, 0.125)]))
        cv.glow(sw, '#fff6d0', 0.02, 0.4)
        S(cv, sw, '#dfe4ea', bv=0.006, gl=0.9, sh=0.3, ol=0.55)
        S(cv, line([(0.27, 0.605), (0.35, 0.595)], 0.016), gold, bv=0.004, gl=0.8, sh=0.1, ol=0.45)

    def mid():
        v = poly([(0.41, 0.585), (0.59, 0.585), (0.62, 0.84), (0.38, 0.84)])
        S(cv, v, cloth, bv=0.016, gl=0.2, sh=0.25, ol=0.5)
        cv.mul(lines([((0.46, 0.60), (0.44, 0.84)), ((0.53, 0.60), (0.55, 0.84))], 0.004) * v, 0.2)
        D(cv, rect(0.38, 0.815, 0.62, 0.835) * v, '#c8302a')
        D(cv, rect(0.40, 0.575, 0.60, 0.60), '#c8302a', outline=0.35)
        S(cv, union(ell(0.50, 0.265, 0.05, 0.03) * band(0, 0.27), ell(0.535, 0.235, 0.025)), '#120c0a', bv=0.008, gl=0.3, sh=0, ol=0.45)
        D(cv, line([(0.475, 0.335), (0.525, 0.335)], 0.008), '#120c0a')
        D(cv, ring(0.50, 0.40, 0.05, 0.03, 0.006) * (YN > 0.40), gold, gloss=0.8)
        for x in (0.385, 0.615):
            D(cv, rect(x - 0.022, 0.445, x + 0.022, 0.46), gold, gloss=0.9, outline=0.4)
    P = dict(h=(0.50, 0.30), n=(0.50, 0.375), p=(0.50, 0.60), dir=1,
             a2=[(0.62, 0.50), (0.67, 0.56)], l2=[(0.45, 0.74), (0.44, 0.93)], l1=[(0.55, 0.74), (0.56, 0.93)],
             a1=[(0.37, 0.50), (0.31, 0.60)])
    fig(cv, P, 0.66, skin, legc=skin, skin=skin, feet='#5a3420', mid=mid, pre=pre, tw=0.27)
    # round bossed shield on the left arm
    S(cv, ell(0.71, 0.58, 0.13), '#8a2a1e', bv=0.03, gl=0.3, sh=0.4)
    D(cv, ring(0.71, 0.58, 0.105, 0.105, 0.012), gold, gloss=0.8)
    for k in range(8):
        an = k * math.pi / 4
        D(cv, ell(0.71 + 0.075 * math.cos(an), 0.58 + 0.075 * math.sin(an), 0.009), gold, gloss=0.9)
    S(cv, ell(0.71, 0.58, 0.035), gold, bv=0.015, gl=0.9, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg
def hz_makurian_archer():
    cv = Canvas(8303)
    sky2(cv, '#4a90d8', '#f2e6c6', horizon=0.58, clouds=0.15)
    K.hills(cv, 0.57, '#dcb878', 0.02)
    for x in (0.08, 0.16, 0.84, 0.93):
        K.tree(cv, x, 0.60, 0.12, 'palm', leaf='#3a7a3a', trunk='#7a5a30')
    cv.over(vgrad('#4a8ac0', '#2a5a90', 0.60, 0.70), band(0.60, 0.70))
    cv.add('#ffffff', lines([((XL + k * 0.11, 0.63 + 0.02 * (k % 3)), (XL + k * 0.11 + 0.05, 0.63 + 0.02 * (k % 3))) for k in range(16)], 0.004) * 0.6)
    ground(cv, 0.70, '#d8b07a', tex=0.2)
    MB = '#b47e52'
    wall = band(0.80, 1.06)
    S(cv, union(wall, rects([(XL + k * 0.16, 0.74, XL + k * 0.16 + 0.10, 0.81) for k in range(12)])), vgrad('#c89062', '#8a5a36', 0.74, 1.0), bv=0.012, gl=0.15, sh=0.3)
    hull_lines(cv, wall, [((XL, y), (XR, y)) for y in (0.86, 0.92, 0.98)] + [((x + 0.04 * (k % 2), 0.80 + 0.06 * (k % 3)), (x + 0.04 * (k % 2), 0.86 + 0.06 * (k % 3))) for k, x in enumerate(np.arange(-0.2, 1.3, 0.08))], 0.35, 0.004)
    skin, lin = '#5a3420', '#f4f0e4'

    def pre():
        # quiver at the hip
        q = rot(rrect(0.29, 0.52, 0.35, 0.78, 0.012), 18, 0.32, 0.65)
        S(cv, q, '#8a5a2c', bv=0.01, gl=0.3, sh=0.3)
        for k in range(3):
            S(cv, ell(0.27 + k * 0.022, 0.50 - k * 0.006, 0.01, 0.02), ['#f0ece0', '#c83a2a', '#f0ece0'][k], bv=0.004, gl=0.3, sh=0, ol=0.4)

    def mid():
        S(cv, union(ell(0.50, 0.255, 0.05, 0.032) * band(0, 0.27), ell(0.50, 0.24, 0.06, 0.03) * band(0, 0.25)), '#1a100c', bv=0.008, gl=0.3, sh=0, ol=0.45)
        D(cv, line([(0.50, 0.37), (0.50, 0.40)], 0.004), '#3a2a1a')
        D(cv, union(rect(0.495, 0.395, 0.505, 0.43), rect(0.485, 0.405, 0.515, 0.414)), '#e8c860', gloss=0.8, outline=0.4)
        D(cv, line([(0.42, 0.56), (0.58, 0.56)], 0.014), '#8a5a2c')
    P = dict(h=(0.50, 0.29), n=(0.50, 0.36), p=(0.50, 0.58), dir=1,
             a2=[(0.60, 0.40), (0.66, 0.38)], l2=[(0.45, 0.70), (0.44, 0.80)], l1=[(0.55, 0.70), (0.56, 0.80)],
             a1=[(0.36, 0.36), (0.44, 0.30)])
    fig(cv, P, 0.62, lin, legc=skin, armc=skin, skin=skin, feet='#6a4428', mid=mid, pre=pre, tw=0.26)
    # the long bow, drawn to the ear, arrow aimed at the viewer
    bow = arc(0.60, 0.38, 0.09, 0.32, 280, 440, 0.014)
    S(cv, bow, '#6a3a1a', bv=0.005, gl=0.4, sh=0.3, ol=0.55)
    tips = [(0.60 + 0.09 * math.cos(math.radians(280)), 0.38 + 0.32 * math.sin(math.radians(280))),
            (0.60 + 0.09 * math.cos(math.radians(440)), 0.38 + 0.32 * math.sin(math.radians(440)))]
    cv.over('#f4ecd8', lines([(tips[0], (0.44, 0.30)), ((0.44, 0.30), tips[1])], 0.004) * 0.9)
    S(cv, line([(0.45, 0.305), (0.665, 0.38)], 0.009), '#c8a060', bv=0.003, gl=0.4, sh=0.1, ol=0.45)
    S(cv, poly([(0.69, 0.375), (0.655, 0.36), (0.66, 0.395)]), '#c8ccd4', bv=0.004, gl=0.9, sh=0.1, ol=0.5)
    S(cv, ell(0.66, 0.38, 0.024), skin, bv=0.01, gl=0.2, sh=0.1, ol=0.45)
    S(cv, ell(0.44, 0.305, 0.022), skin, bv=0.01, gl=0.2, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg
def hz_mtepe():
    cv = Canvas(8304)
    sky2(cv, '#3a9ad8', '#eaf6f8', horizon=0.58, clouds=0.3)
    cv.over(vgrad('#f2e6c4', '#e0cc9a', 0.55, 0.60), band(0.555, 0.60))
    rng = cv.rng
    for i in range(7):
        x = XL + 0.02 + i * 0.075
        h = 0.05 + 0.05 * rng.random()
        S(cv, rect(x, 0.565 - h, x + 0.065, 0.575), '#f6f4ee', bv=0.006, gl=0.3, sh=0.2, ol=0.35)
        D(cv, rect(x + 0.025, 0.545, x + 0.04, 0.575), '#5a4a3a')
    for x in (0.02, 0.12, 0.22, 0.34) + ((-0.12,) if WIDE else ()):
        K.tree(cv, x, 0.57, 0.16, 'palm', leaf='#2a7a4a', trunk='#7a5a30')
    K.sea(cv, '#16b0b8', 0.585, waves=0.5)
    hull_c = '#c48a42'
    # mast, yard and the tall square matting sail
    S(cv, line([(0.50, 0.70), (0.49, 0.10)], 0.014), '#5a3a1e', bv=0.005, gl=0.3, sh=0.2)
    sail = poly(cr([(0.32, 0.13), (0.50, 0.12), (0.68, 0.13), (0.70, 0.36), (0.68, 0.60), (0.50, 0.62), (0.31, 0.60), (0.33, 0.36)], 3, True))
    S(cv, sail, vgrad('#efe2b8', '#cdb880', 0.12, 0.62), bv=0.025, gl=0.15, sh=0.35)
    cv.mul(union(lines([((0.31, y), (0.70, y)) for y in np.arange(0.16, 0.60, 0.028)], 0.003),
                 lines([((x, 0.12), (x, 0.62)) for x in np.arange(0.34, 0.70, 0.03)], 0.003)) * sail, 0.22)
    S(cv, line([(0.30, 0.125), (0.70, 0.125)], 0.016), '#6a4424', bv=0.005, gl=0.3, sh=0.2)
    # sewn hull with a high painted prow
    hull = poly(cr([(0.08, 0.62), (0.18, 0.69), (0.50, 0.71), (0.78, 0.68), (0.88, 0.60), (0.93, 0.47), (0.95, 0.47), (0.94, 0.58),
                    (0.86, 0.72), (0.66, 0.79), (0.36, 0.79), (0.16, 0.75), (0.07, 0.66)], 3, True))
    S(cv, hull, vgrad('#d8a050', '#8a5a26', 0.62, 0.80), bv=0.018, gl=0.3, sh=0.35)
    for k, y0 in enumerate((0.725, 0.755)):
        seam = cr([(0.12, y0 - 0.03), (0.40, y0 + 0.01), (0.70, y0 - 0.005), (0.88, y0 - 0.07)], 6)
        cv.mul(line(seam, 0.004) * hull, 0.45)
        for t in range(0, len(seam), 1):
            x, y = seam[t]
            D(cv, ell(x, y, 0.005), '#3a2414')
    pr = poly([(0.86, 0.62), (0.93, 0.48), (0.945, 0.50), (0.90, 0.64)])
    D(cv, pr, '#f2ece0')
    D(cv, polys([[(0.87, 0.615), (0.885, 0.585), (0.895, 0.62)], [(0.895, 0.56), (0.91, 0.53), (0.915, 0.57)]]), '#b8282a')
    D(cv, polys([[(0.88, 0.585), (0.895, 0.555), (0.905, 0.59)]]), '#1a1a1a')
    cv.over('#ffffff', blur(poly([(0.84, 0.74), (0.97, 0.68), (1.0, 0.74), (0.86, 0.78)]), 0.012) * 0.6)
    return fin(cv, 'jade')


@reg
def hz_kongo_shieldbearer():
    cv = Canvas(8305)
    sky2(cv, '#d8a050', '#fae6bc', '#fff2d6', horizon=0.72, clouds=0.25)
    K.hills(cv, 0.70, '#8a7a3c', 0.03)
    for (x, s_) in ((0.10, 0.18), (0.88, 0.22), (0.72, 0.12)):
        thin(cv, line([(x, 0.73), (x, 0.73 - s_ * 0.6)], 0.012), '#4a3420')
        S(cv, ell(x, 0.73 - s_ * 0.65, s_ * 0.5, s_ * 0.16), '#4a6a2a', bv=0.012, gl=0.2, sh=0.2, ol=0.4)
    ground(cv, 0.73, '#b0623a', tex=0.25)
    skin = '#5a3420'

    def pre():
        sw = union(line([(0.33, 0.20), (0.17, 0.08)], 0.026), ell(0.165, 0.075, 0.018, 0.014))
        cv.glow(sw, '#ffffff', 0.025, 0.5)
        S(cv, sw, '#e8eef4', bv=0.006, gl=0.9, sh=0.3, ol=0.55)
        S(cv, union(line([(0.33, 0.20), (0.37, 0.235)], 0.022), ell(0.375, 0.24, 0.016)), '#4a2a14', bv=0.005, gl=0.4, sh=0.1, ol=0.45)

    def mid():
        wrap = poly([(0.33, 0.56), (0.52, 0.56), (0.58, 0.75), (0.30, 0.76)])
        S(cv, wrap, '#a8301e', bv=0.016, gl=0.2, sh=0.25, ol=0.5)
        pat = union(lines([((0.31 + k * 0.045, 0.60), (0.33 + k * 0.045, 0.74)) for k in range(6)], 0.008),
                    lines([((0.31, 0.65), (0.57, 0.65)), ((0.31, 0.70), (0.57, 0.70))], 0.008))
        cv.over('#e8c070', pat * wrap * 0.8)
        cv.over('#2a1810', polys([[(0.34 + k * 0.045, 0.615), (0.355 + k * 0.045, 0.63), (0.34 + k * 0.045, 0.645), (0.325 + k * 0.045, 0.63)] for k in range(5)]) * wrap)
        cap = union(ell(0.515, 0.245, 0.05, 0.03) * band(0, 0.26), rect(0.468, 0.235, 0.562, 0.26))
        S(cv, cap, '#c8302a', bv=0.008, gl=0.4, sh=0, ol=0.45)
        for (dx, c) in ((-0.02, '#f6f2ea'), (0.0, '#1a1a1a'), (0.02, '#f6f2ea')):
            S(cv, rot(ell(0.51 + dx, 0.17, 0.011, 0.06), -dx * 600, 0.51 + dx, 0.22), c, bv=0.004, gl=0.3, sh=0, ol=0.4)
    P = dict(h=(0.515, 0.285), n=(0.49, 0.35), p=(0.43, 0.58), dir=1,
             a2=[(0.58, 0.46), (0.62, 0.50)], l2=[(0.36, 0.74), (0.24, 0.88)], l1=[(0.55, 0.73), (0.58, 0.91)],
             a1=[(0.40, 0.28), (0.35, 0.21)])
    fig(cv, P, 0.66, skin, legc=skin, skin=skin, feet='#4a2a18', mid=mid, pre=pre, tw=0.24)
    # big oval shield of woven fibre
    sh_ = ell(0.65, 0.56, 0.15, 0.25)
    S(cv, sh_, '#c8a060', bv=0.03, gl=0.25, sh=0.45)
    weave = union(lines([((0.48, y), (0.82, y + 0.06)) for y in np.arange(0.28, 0.84, 0.03)], 0.004), lines([((0.48, y + 0.06), (0.82, y)) for y in np.arange(0.28, 0.84, 0.03)], 0.004))
    cv.mul(weave * sh_, 0.25)
    zz = Z()
    for y0 in (0.42, 0.70):
        zz = union(zz, line([(0.51 + k * 0.035, y0 + (0.025 if k % 2 else 0)) for k in range(9)], 0.012))
    cv.over('#5a2a14', zz * sh_ * 0.9)
    cv.over('#5a2a14', ring(0.65, 0.56, 0.135, 0.235, 0.012) * 0.9)
    return fin(cv, 'jade')


@reg
def hz_phoenician_round_ship():
    cv = Canvas(8306)
    sky2(cv, '#3a68b0', '#dce8f0', horizon=0.60, clouds=0.35)
    coast = poly([(XL, 0.62), (XL, 0.34), (0.02, 0.36), (0.08, 0.44), (0.16, 0.48), (0.24, 0.58), (0.30, 0.62)])
    S(cv, coast, vgrad('#a08a72', '#5a4a3a', 0.34, 0.62), bv=0.015, gl=0.1, sh=0.2, ol=0.4)
    for (x, y) in ((0.0, 0.37), (0.08, 0.43), (-0.06, 0.36)):
        S(cv, poly([(x - 0.03, y + 0.02), (x, y - 0.06), (x + 0.03, y + 0.02)]), '#2e5a34', bv=0.006, gl=0.1, sh=0.1, ol=0.4)
    K.sea(cv, '#1a3a8a', 0.60, waves=0.5)
    # oars, mast and the striped sail
    thin(cv, lines([((0.30 + k * 0.10, 0.72), (0.26 + k * 0.10, 0.82)) for k in range(4)], 0.008), '#7a5a34')
    S(cv, line([(0.50, 0.70), (0.50, 0.08)], 0.016), '#5a3a1e', bv=0.005, gl=0.3, sh=0.2)
    sail = poly(cr([(0.24, 0.12), (0.50, 0.11), (0.76, 0.12), (0.79, 0.30), (0.76, 0.50), (0.50, 0.52), (0.24, 0.50), (0.21, 0.30)], 3, True))
    S(cv, sail, '#f2e8d2', bv=0.025, gl=0.15, sh=0.35)
    cv.over('#6e2470', rects([(0.21 + k * 0.064, 0.10, 0.21 + k * 0.064 + 0.032, 0.54) for k in range(9)]) * sail * 0.92)
    cv.mul(sail * np.clip(np.abs(XN - 0.50) / 0.30, 0, 1) * 0.2, 1.0)
    S(cv, line([(0.22, 0.115), (0.78, 0.115)], 0.016), '#6a4424', bv=0.005, gl=0.3, sh=0.2)
    thin(cv, lines([((0.22, 0.12), (0.12, 0.62)), ((0.78, 0.12), (0.86, 0.60))], 0.004), '#3a2a1a')
    # cargo above the gunwale: cedar logs and amphorae
    for k in range(3):
        S(cv, rrect(0.22, 0.585 - k * 0.022, 0.44, 0.607 - k * 0.022, 0.011), '#8a5a30', bv=0.006, gl=0.3, sh=0.2, ol=0.45)
        D(cv, ell(0.22, 0.596 - k * 0.022, 0.009, 0.011), '#d8a870')
    for k in range(5):
        x = 0.56 + k * 0.045
        S(cv, union(ell(x, 0.585, 0.017, 0.028), poly([(x - 0.008, 0.61), (x + 0.008, 0.61), (x, 0.635)]), rect(x - 0.006, 0.545, x + 0.006, 0.56)),
          '#c87a4a', bv=0.006, gl=0.4, sh=0.2, ol=0.45)
    # the round hull with a horse-head prow and curled stern
    hull = poly(cr([(0.10, 0.50), (0.14, 0.60), (0.30, 0.62), (0.70, 0.62), (0.84, 0.58), (0.86, 0.52), (0.88, 0.56), (0.84, 0.68),
                    (0.66, 0.78), (0.36, 0.78), (0.18, 0.70), (0.08, 0.56)], 3, True))
    S(cv, hull, vgrad('#c08a52', '#6a4422', 0.55, 0.78), bv=0.02, gl=0.3, sh=0.35)
    cv.mul(lines([((0.14, 0.66 + k * 0.03), (0.86, 0.64 + k * 0.03)) for k in range(4)], 0.004) * hull, 0.3)
    hh = poly([(0.85, 0.53), (0.86, 0.46), (0.89, 0.42), (0.93, 0.43), (0.95, 0.46), (0.91, 0.46), (0.89, 0.50), (0.88, 0.55)])
    S(cv, hh, '#a8703a', bv=0.008, gl=0.4, sh=0.3, ol=0.55)
    S(cv, poly([(0.87, 0.43), (0.875, 0.395), (0.89, 0.42)]), '#a8703a', bv=0.004, sh=0, ol=0.45)
    D(cv, ell(0.905, 0.44, 0.005), '#1a1008')
    cv.over('#ffffff', blur(poly([(0.80, 0.70), (0.97, 0.66), (1.0, 0.71), (0.84, 0.75)]), 0.012) * 0.55)
    return fin(cv, 'jade')


def bandoliers(cv, n, p, w, brass='#e0b040', strap='#4a3420'):
    """Two crossed cartridge belts over a torso from neck n to pelvis p (front view)."""
    a1 = [(n[0] - w * 0.45, n[1] + 0.01), (p[0] + w * 0.4, p[1] - 0.02)]
    a2 = [(n[0] + w * 0.45, n[1] + 0.01), (p[0] - w * 0.4, p[1] - 0.02)]
    for a in (a1, a2):
        S(cv, line(a, w * 0.22), strap, bv=0.004, gl=0.3, sh=0.15, ol=0.45)
        for k in range(1, 8):
            x, y = lerp(a[0], a[1], k / 8.0)
            D(cv, ell(x, y, w * 0.06, w * 0.08), brass, gloss=0.9)


@reg
def hz_fedayi():
    cv = Canvas(8307)
    sky2(cv, '#5e82ac', '#dce6ee', horizon=0.60, clouds=0.3)
    K.mountains(cv, 0.60, '#7a8698', n=4, height=0.42, snow=True)
    cv.over(vgrad('#a8b8c8', '#7a8a9a', 0.58, 0.80), band(0.60, 0.82) * 0.9)
    ridge = poly([(XL, 0.86), (0.10, 0.83), (0.30, 0.86), (0.50, 0.90), (0.72, 0.85), (0.92, 0.84), (XR, 0.86), (XR, 1.06), (XL, 1.06)])
    S(cv, ridge, vgrad('#6a6a70', '#34343a', 0.83, 1.0), bv=0.02, gl=0.1, sh=0.3)
    hull_lines(cv, ridge, [((0.06, 0.88), (0.14, 0.98)), ((0.60, 0.92), (0.66, 1.0)), ((0.84, 0.88), (0.80, 0.98))], 0.35, 0.006)
    for (x, base, s_, coat, sk, gun) in ((0.24, 0.85, 0.46, '#5a4436', '#c89068', 1), (0.77, 0.85, 0.46, '#4a3c32', '#b88060', -1),
                                         (0.50, 0.92, 0.58, '#3e3430', '#c08460', 1)):
        n, p = (x, base - s_ * 0.78), (x, base - s_ * 0.44)

        def pre(x=x, base=base, s_=s_, gun=gun):
            gx = x + gun * s_ * 0.17
            S(cv, union(line([(gx, base - 0.01), (gx, base - s_ * 1.08)], s_ * 0.035), line([(gx, base - 0.01), (gx, base - s_ * 0.30)], s_ * 0.07)),
              '#3a2a1c', bv=0.004, gl=0.4, sh=0.25, ol=0.5)

        def mid(x=x, base=base, s_=s_, n=n, p=p):
            bandoliers(cv, n, p, s_ * 0.24)
            hx, hy = x, base - s_ * 0.88
            cap = rrect(hx - s_ * 0.075, hy - s_ * 0.14, hx + s_ * 0.075, hy - s_ * 0.03, s_ * 0.03)
            S(cv, cap, '#2a2420', bv=0.01, gl=0.15, sh=0.1, ol=0.5)
            cv.add('#8a7a6a', np.clip((noise(cv.rng, 60, 1) - 0.55) * 4, 0, 1) * cap * 0.5)
            D(cv, line([(hx - s_ * 0.035, hy + s_ * 0.04), (hx + s_ * 0.035, hy + s_ * 0.04)], s_ * 0.018), '#2a1a12')
        P = dict(h=(x, base - s_ * 0.88), n=n, p=p, dir=1,
                 a2=[(x - s_ * 0.13, base - s_ * 0.60), (x - s_ * 0.14, base - s_ * 0.46)], l2=[(x - s_ * 0.06, base - s_ * 0.22), (x - s_ * 0.07, base - 0.01)],
                 l1=[(x + s_ * 0.06, base - s_ * 0.22), (x + s_ * 0.07, base - 0.01)], a1=[(x + gun * s_ * 0.15, base - s_ * 0.62), (x + gun * s_ * 0.17, base - s_ * 0.70)])
        if gun < 0:
            P['a1'], P['a2'] = [(x + s_ * 0.13, base - s_ * 0.60), (x + s_ * 0.14, base - s_ * 0.46)], [(x - s_ * 0.15, base - s_ * 0.62), (x - s_ * 0.17, base - s_ * 0.70)]
        fig(cv, P, s_, coat, legc=darken(coat, 0.3), skin=sk, feet='#1e1814', mid=mid, pre=pre, tw=0.27)
    return fin(cv, 'jade')


@reg
def hz_aragvian_highlander():
    cv = Canvas(8308)
    cv.fill(vgrad('#2a2026', '#8a4a32', 0, 0.75))
    gate_glow = ell(0.50, 0.42, 0.30, 0.26)
    cv.glow(gate_glow, '#ff7a20', 0.14, 0.9)
    S(cv, union(rect(0.18, 0.16, 0.82, 0.74), ell(0.50, 0.16, 0.32, 0.08)), '#5a4a42', bv=0.015, gl=0.2, sh=0.3)
    arch = union(rect(0.26, 0.30, 0.74, 0.74), ell(0.50, 0.30, 0.24, 0.14))
    S(cv, arch, vgrad('#ffe070', '#c8401a', 0.18, 0.74), bv=0.006, gl=0.2, sh=0, ol=0.6)
    for (x, s_) in ((0.32, 0.34), (0.68, 0.36), (0.50, 0.26), (0.40, 0.22), (0.60, 0.24)):
        K.flame(cv, x, 0.74, s_, glow=False)
    puffs(cv, [(0.36, 0.10, 0.10, 0.05), (0.56, 0.06, 0.12, 0.06), (0.70, 0.12, 0.08, 0.05), (0.24, 0.06, 0.10, 0.05)], '#4a4240', a=0.7, shade=0)
    for sd in (-1, 1):
        wall = poly([(0.5 + sd * 0.27, 0.12), (0.5 + sd * 0.80, -0.30), (0.5 + sd * 0.80, 1.30), (0.5 + sd * 0.27, 0.76)])
        S(cv, wall, vgrad('#4a3c36', '#1e1814', 0.0, 1.0), bv=0.01, gl=0.1, sh=0.3, ol=0.4)
        cv.mul(lines([((0.5 + sd * 0.27, 0.22 + k * 0.08), (0.5 + sd * 0.80, 0.22 + k * 0.08 + (k - 4) * 0.12)) for k in range(9)], 0.004) * wall, 0.35)
        rim(cv, wall, -sd * 0.012, 0, '#ff8a30', 0.35)
    ground(cv, 0.74, '#4a3a30', tex=0.3)
    lightpool(cv, 0.50, 0.74, 0.4, '#ff7a20', 0.35)
    ch, skin = '#1c1818', '#c8906a'

    def pre():
        S(cv, union(line([(0.24, 0.86), (0.80, 0.24)], 0.02), line([(0.24, 0.86), (0.36, 0.73)], 0.04)), '#4a2a18', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
        D(cv, line([(0.50, 0.57), (0.80, 0.24)], 0.008), '#9aa0a8', gloss=0.7)

    def mid():
        coat = poly([(0.40, 0.58), (0.60, 0.58), (0.66, 0.92), (0.34, 0.92)])
        S(cv, coat, ch, bv=0.016, gl=0.25, sh=0.2, ol=0.5)
        D(cv, poly([(0.47, 0.36), (0.53, 0.36), (0.52, 0.58), (0.48, 0.58)]), '#7a1a1a')
        for sd in (-1, 1):
            for k in range(5):
                x = 0.50 + sd * (0.045 + k * 0.016)
                S(cv, rrect(x - 0.006, 0.40 - k * 0.002, x + 0.006, 0.46 - k * 0.002, 0.004), '#d8dce2', bv=0.003, gl=0.8, sh=0, ol=0.4)
        D(cv, rect(0.40, 0.575, 0.60, 0.595), '#b8bcc4', gloss=0.8, outline=0.4)
        dg = union(poly([(0.505, 0.60), (0.495, 0.60), (0.49, 0.70), (0.50, 0.72), (0.512, 0.70)]), rect(0.488, 0.585, 0.512, 0.605))
        S(cv, dg, '#c8ccd4', bv=0.004, gl=0.9, sh=0.1, ol=0.5)
        hat = union(rrect(0.44, 0.19, 0.58, 0.27, 0.025), ell(0.51, 0.27, 0.075, 0.015))
        S(cv, hat, '#2a2626', bv=0.012, gl=0.15, sh=0.1, ol=0.5)
        cv.add('#7a7070', np.clip((noise(cv.rng, 60, 1) - 0.55) * 4, 0, 1) * hat * 0.5)
        D(cv, union(ell(0.51, 0.335, 0.03, 0.012), line([(0.48, 0.33), (0.47, 0.345)], 0.008), line([(0.54, 0.33), (0.55, 0.345)], 0.008)), '#2a1a12')
    P = dict(h=(0.51, 0.30), n=(0.50, 0.37), p=(0.50, 0.60), dir=1,
             a2=[(0.62, 0.46), (0.66, 0.40)], l2=[(0.45, 0.78), (0.44, 0.96)], l1=[(0.55, 0.78), (0.56, 0.96)],
             a1=[(0.36, 0.56), (0.32, 0.76)])
    fig(cv, P, 0.70, ch, legc='#2a2222', skin=skin, feet='#141010', mid=mid, pre=pre, tw=0.26)
    rim(cv, ell(0.50, 0.55, 0.16, 0.40), 0.0, -0.012, '#ff9a40', 0.2)
    return fin(cv, 'jade')


@reg
def hz_black_army_handgunner():
    cv = Canvas(8309)
    sky2(cv, '#4e5262', '#a8a49a', '#c8c4bc', horizon=0.72, clouds=0.45)
    K.hills(cv, 0.71, '#5a6044', 0.03)
    ground(cv, 0.74, '#6e6a40', tex=0.25)
    blk, crim, skin = '#1e1c1e', '#9a1c26', '#d8a07a'

    def pre():
        pass

    def mid():
        tor = torso_m((0.62, 0.40), (0.66, 0.62), 0.15, 0.13)
        cv.mul(lines([((0.54, y), (0.74, y)) for y in np.arange(0.42, 0.64, 0.035)], 0.004) * tor, 0.5)
        helm = union(ell(0.64, 0.255, 0.065, 0.05) * band(0, 0.27), ell(0.64, 0.27, 0.11, 0.022))
        S(cv, helm, '#8a929c', bv=0.012, gl=0.8, sh=0.15, ol=0.5)
    P = dict(h=(0.63, 0.30), n=(0.63, 0.37), p=(0.66, 0.62), dir=-1,
             a2=[(0.52, 0.42), (0.47, 0.33)], l2=[(0.74, 0.76), (0.76, 0.92)], l1=[(0.60, 0.76), (0.58, 0.92)],
             a1=[(0.62, 0.48), (0.56, 0.39)])
    fig(cv, P, 0.62, blk, legc=crim, skin=skin, feet='#1a1414', mid=mid, pre=pre, tw=0.26)
    # tall painted pavise with a black raven
    thin(cv, line([(0.30, 0.50), (0.44, 0.92)], 0.012), '#5a3a20')
    pav = union(rrect(0.14, 0.32, 0.44, 0.93, 0.03), ell(0.29, 0.33, 0.15, 0.03))
    S(cv, pav, vgrad('#b02a30', '#6a121a', 0.3, 0.93), bv=0.025, gl=0.3, sh=0.4)
    D(cv, sub(pav, rrect(0.165, 0.345, 0.415, 0.905, 0.02)), '#e8dcc0', gloss=0.4)
    D(cv, rect(0.282, 0.34, 0.298, 0.91), '#7a141c', bevel=0.004)
    bird = union(ell(0.29, 0.62, 0.06, 0.035), poly([(0.25, 0.60), (0.31, 0.52), (0.34, 0.60)]), ell(0.345, 0.595, 0.022, 0.02),
                 poly([(0.36, 0.59), (0.39, 0.60), (0.36, 0.605)]), poly([(0.23, 0.62), (0.18, 0.66), (0.24, 0.64)]))
    D(cv, bird, '#141214', gloss=0.4)
    D(cv, ring(0.395, 0.605, 0.012, 0.012, 0.005), '#e8c040', gloss=0.8)
    # the long gun resting on the pavise rim, muzzle flash and rolling smoke
    S(cv, union(line([(0.60, 0.40), (0.44, 0.315)], 0.05), line([(0.44, 0.315), (0.10, 0.29)], 0.024)), '#4a2e18', bv=0.006, gl=0.4, sh=0.35, ol=0.6)
    D(cv, line([(0.42, 0.306), (0.10, 0.283)], 0.013), '#7a7e86', gloss=0.9)
    lamp(cv, 0.565, 0.375, 0.009, '#ff8a20', 0.025, 1.0)
    puffs(cv, [(0.03, 0.25, 0.08, 0.07), (-0.05, 0.19, 0.10, 0.08), (0.10, 0.17, 0.07, 0.06), (0.00, 0.33, 0.07, 0.05), (0.16, 0.12, 0.06, 0.05)], '#f4f2ee', a=0.9, shade=0.15)
    cv.glow(ell(0.09, 0.288, 0.025), '#ffb040', 0.04, 1.0)
    cv.over('#fff4c0', star(0.08, 0.288, 0.035, 7, 0.45))
    return fin(cv, 'jade')


@reg
def hz_stradiot():
    cv = Canvas(8310)
    sky2(cv, '#c09868', '#f4e2bc', '#fff4dc', horizon=0.68, clouds=0.25)
    K.hills(cv, 0.66, '#b88e58', 0.03)
    thin(cv, line([(0.88, 0.66), (0.88, 0.50)], 0.006), '#4a3420')
    flag = poly([(0.88, 0.50), (0.96, 0.505), (0.95, 0.53), (0.96, 0.555), (0.88, 0.55)])
    S(cv, flag, '#b8202a', bv=0.004, gl=0.3, sh=0.1, ol=0.4)
    D(cv, ell(0.915, 0.527, 0.012, 0.01), '#f0c040', gloss=0.8)
    ground(cv, 0.68, '#c8a068', tex=0.25)
    puffs(cv, [(0.12, 0.86, 0.10, 0.04), (0.04, 0.82, 0.12, 0.05), (0.20, 0.90, 0.08, 0.03)], '#e2c89a', a=0.6)
    s = 0.33
    cloak_c = '#c0202a'

    def pre():
        sp = line([f_[0](-0.30, 1.62), f_[0](0.80, 2.02)], 0.012)
        S(cv, sp, '#6a4a2a', bv=0.004, gl=0.4, sh=0.25, ol=0.5)
        S(cv, poly([f_[0](0.80, 2.02), f_[0](0.70, 2.02), f_[0](0.74, 1.98)]) if False else union(ell(*f_[0](0.80, 2.02), 0.008)), '#c8ccd4', bv=0.003, sh=0, ol=0.4)
        tip = [f_[0](0.80, 2.02), f_[0](0.70, 2.03), f_[0](0.71, 1.96)]
        S(cv, poly([tip[0], (tip[0][0] - 0.04, tip[0][1] - 0.005), (tip[0][0] - 0.035, tip[0][1] + 0.022)]), '#d8dce4', bv=0.004, gl=0.9, sh=0.1, ol=0.5)
        cl = taper([f_[0](0.06, 1.44), f_[0](-0.30, 1.48), f_[0](-0.62, 1.36), f_[0](-0.86, 1.30)], 0.12, 0.22)
        S(cv, cl, cloak_c, bv=0.012, gl=0.3, sh=0.25, ol=0.5)

    def mid():
        hx, hy = f_[0](0.17, 1.64)
        S(cv, union(rrect(hx - 0.025, hy - 0.07, hx + 0.03, hy - 0.02, 0.01), ell(hx, hy - 0.02, 0.04, 0.014)), '#7a1a20', bv=0.006, gl=0.3, sh=0, ol=0.45)
        S(cv, ell(hx, hy - 0.02, 0.042, 0.016), '#6a5038', bv=0.006, gl=0.1, sh=0, ol=0.45)
        sc = line([f_[0](-0.10, 0.98), f_[0](-0.36, 0.84)], 0.014)
        S(cv, sc, '#3a2418', bv=0.004, gl=0.4, sh=0.1, ol=0.45)
    f_ = [None]

    def capture(f):
        f_[0] = f
    hf = horse(cv, 0.44, 0.90, s, d=1, col='#6a4026', mane='#1e140e', gait='gallop', neck=-14, after_body=capture)
    rider(cv, hf, s, 1, '#3a5a8a', '#6a5a40', '#c8906a', lean=0.10, mid=mid, pre=pre,
          a1=[(0.10, 1.66), (0.12, 1.82)], a2=[(0.32, 1.30), (0.40, 1.16)], boots='#2a1a10')
    return fin(cv, 'jade')


@reg
def hz_hunnic_siege_tower():
    cv = Canvas(8311)
    sky2(cv, '#5e5a64', '#cfc4b4', '#e0d8cc', horizon=0.74, clouds=0.45)
    puffs(cv, [(0.20, 0.20, 0.10, 0.06), (0.88, 0.12, 0.12, 0.07), (0.60, 0.08, 0.10, 0.05)], '#7a7270', a=0.5, shade=0)
    ground(cv, 0.76, '#8a7a5a', tex=0.3)
    # Roman city wall on the right
    wall = union(rect(0.68, 0.40, XR, 0.86), rects([(0.68 + k * 0.07, 0.36, 0.72 + k * 0.07, 0.41) for k in range(10)]))
    S(cv, wall, vgrad('#d8ccb6', '#8a7e6a', 0.36, 0.86), bv=0.012, gl=0.2, sh=0.35)
    hull_lines(cv, rect(0.68, 0.41, XR, 0.86), [((0.68, y), (XR, y)) for y in np.arange(0.46, 0.86, 0.05)], 0.3, 0.004)
    # arrow streaks
    cv.add('#fff4d0', lines([((0.70, 0.42), (0.58, 0.46)), ((0.74, 0.44), (0.64, 0.50)), ((0.12, 0.70), (0.30, 0.62)), ((0.20, 0.78), (0.40, 0.70))], 0.004) * 0.9)
    # the hide-covered tower on wheels
    tw = poly([(0.24, 0.86), (0.30, 0.10), (0.58, 0.10), (0.64, 0.86)])
    S(cv, tw, '#8a6a44', bv=0.015, gl=0.2, sh=0.4)
    rng = cv.rng
    for i in range(14):
        y0 = 0.12 + (i // 2) * 0.105
        x0 = 0.30 - (y0 - 0.10) * 0.08 + (i % 2) * 0.15
        hp = poly([(x0 + rng.random() * 0.01, y0), (x0 + 0.15, y0 + rng.random() * 0.01), (x0 + 0.155, y0 + 0.10), (x0 - 0.005, y0 + 0.10)])
        D(cv, hp * tw, ['#c8a070', '#a8804e', '#d8b88a', '#9a7448'][i % 4], bevel=0.008, gloss=0.2)
    cv.mul(lines([((0.24, 0.12 + k * 0.105), (0.66, 0.12 + k * 0.105)) for k in range(8)], 0.005) * tw, 0.45)
    cv.mul(lines([((0.445, 0.10), (0.445, 0.86))], 0.005) * tw, 0.4)
    for (x0, x1) in ((0.24, 0.30), (0.58, 0.64)):
        S(cv, line([(x0, 0.86), (x1, 0.10)], 0.018), '#5a3a20', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    S(cv, poly([(0.58, 0.12), (0.70, 0.08), (0.70, 0.11), (0.58, 0.16)]), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3)
    for x in (0.30, 0.58):
        S(cv, ell(x, 0.87, 0.05), '#4a3018', bv=0.015, gl=0.3, sh=0.3)
        D(cv, ell(x, 0.87, 0.015), '#2a1a0c')
    # pushers in fur caps and long coats
    for x in (0.16, 0.21):
        P = dict(h=(x + 0.03, 0.70), n=(x + 0.02, 0.73), p=(x - 0.02, 0.82), dir=1,
                 a1=[(x + 0.05, 0.76), (x + 0.075, 0.74)], l1=[(x + 0.0, 0.88), (x - 0.03, 0.95)], l2=[(x - 0.04, 0.88), (x - 0.07, 0.95)])
        fig(cv, P, 0.26, '#5a4430', legc='#3a2a1c', skin='#c09068', feet='#2a1a10', tw=0.3,
            mid=lambda x=x: S(cv, ell(x + 0.03, 0.682, 0.024, 0.016), '#4a3424', bv=0.004, gl=0.1, sh=0, ol=0.45))
    # horse archers riding past toward the wall
    for (x, s_) in ((0.74, 0.12), (0.88, 0.11)):
        hf = horse(cv, x, 0.97, s_, d=1, col='#5a3a24', mane='#1a100a', gait='gallop', neck=-10)
        rider(cv, hf, s_, 1, '#6a5038', '#3a2a1c', '#c09068', lean=0.06,
              a1=[(0.30, 1.50), (0.48, 1.52)], a2=[(0.30, 1.44), (0.50, 1.46)])
        bx, by = hf(0.50, 1.55)
        S(cv, arc(bx, by, 0.012, 0.035, 270, 450, 0.005), '#3a2414', bv=0.002, gl=0.3, sh=0, ol=0.4)
    return fin(cv, 'jade')


@reg
def hz_mapuche_lancer():
    cv = Canvas(8312)
    sky2(cv, '#5e98c8', '#e8f0e2', horizon=0.58, clouds=0.3)
    K.mountains(cv, 0.58, '#6a7a8c', n=3, height=0.32, snow=True)
    K.hills(cv, 0.62, '#2e6236', 0.04)
    for x in np.arange(XL + 0.03, XR, 0.09):
        y = 0.62 + 0.01 * math.sin(x * 20)
        thin(cv, line([(x, y + 0.02), (x, y - 0.05)], 0.006), '#4a3420', sh=0, ol=0.3)
        S(cv, ell(x, y - 0.06, 0.045, 0.016), '#24502a', bv=0.006, gl=0.1, sh=0.1, ol=0.35)
    ground(cv, 0.66, '#6e9244', tex=0.25)
    s = 0.33
    f_ = [None]

    def capture(f):
        f_[0] = f

    def pre():
        ln = line([f_[0](-1.05, 1.62), f_[0](1.55, 1.02)], 0.011)
        S(cv, ln, '#6a4a2a', bv=0.003, gl=0.4, sh=0.25, ol=0.5)
        tip = f_[0](1.55, 1.02)
        t2 = f_[0](1.40, 1.07)
        S(cv, poly([tip, (t2[0], t2[1] - 0.012), (t2[0], t2[1] + 0.012)]), '#d0d4dc', bv=0.003, gl=0.9, sh=0.1, ol=0.5)

    def mid():
        n, p = f_[0](0.06 + 0.08, 1.46), f_[0](-0.02, 1.0)
        pon = poly([f_[0](-0.20, 1.02), f_[0](0.30, 1.04), f_[0](0.22, 1.44), f_[0](0.0, 1.46)])
        S(cv, pon, '#26266a', bv=0.012, gl=0.2, sh=0.2, ol=0.5)
        for k, c in enumerate(('#b8302a', '#efe6d2', '#b8302a')):
            v = 1.12 + k * 0.09
            st = [f_[0](-0.16 + j * 0.06, v + 0.03 * (j % 2)) for j in range(8)]
            cv.over(c, line(st, 0.012) * pon * 0.95)
        hx, hy = f_[0](0.20, 1.62)
        S(cv, union(ell(hx + 0.006, hy - 0.012, 0.03, 0.022), ell(hx + 0.016, hy + 0.03, 0.014, 0.04)), '#141010', bv=0.006, gl=0.3, sh=0, ol=0.45)
        D(cv, line([(hx - 0.03, hy - 0.004), (hx + 0.03, hy - 0.004)], 0.008), '#c8302a')
    hf = horse(cv, 0.50, 0.92, s, d=-1, col='#7a4826', mane='#24160e', gait='gallop', neck=-12, after_body=capture, blaze='#f2ece0')
    rider(cv, hf, s, -1, '#26266a', '#5a3a26', '#a87048', lean=0.10, mid=mid, pre=pre,
          a1=[(0.22, 1.20), (0.40, 1.16)], a2=[(0.04, 1.30), (0.10, 1.40)], boots='#5a3a26')
    return fin(cv, 'jade')


@reg
def hz_cacos():
    cv = Canvas(8313)
    cv.fill(vgrad('#2e5e2c', '#0e2812', 0, 1))
    rng = cv.rng
    for layer, (c0, c1, n_) in enumerate((('#3e7a3a', '#2a5a2a', 40), ('#2e6a2e', '#1e4a20', 34), ('#4a8a3a', '#2a6a2a', 18))):
        for i in range(n_):
            x, y = XL + (XR - XL) * rng.random(), rng.random() * (0.95 if layer < 2 else 1.0)
            if layer == 2 and 0.18 < x < 0.80 and y > 0.35:
                continue
            m = ellr(x, y, 0.05 + 0.04 * rng.random(), 0.016 + 0.01 * rng.random(), rng.random() * 180)
            S(cv, m, mix(c0, c1, rng.random()), bv=0.008, gl=0.25, sh=0.15, ol=0.35)
    cv.add('#c8f0a0', blur(poly([(0.60, -0.05), (0.72, -0.05), (0.50, 1.05), (0.36, 1.05)]), 0.03) * 0.10)
    # branch and the red-bellied trogon
    S(cv, sline([(XL, 0.21), (0.40, 0.20), (0.92, 0.25)], 0.018), '#5a3e24', bv=0.005, gl=0.2, sh=0.3, ol=0.5)
    bx, by = 0.70, 0.13
    S(cv, union(line([(bx + 0.005, by + 0.06), (bx + 0.025, by + 0.20)], 0.022)), '#1e2e4a', bv=0.005, gl=0.4, sh=0.2, ol=0.5)
    cv.over('#f2f2f2', lines([((bx + 0.005 + k * 0.004, by + 0.10 + k * 0.03), (bx + 0.03 + k * 0.004, by + 0.10 + k * 0.03)) for k in range(3)], 0.005) * 0.9)
    body = ell(bx, by + 0.025, 0.032, 0.05)
    S(cv, body, '#2a8a4a', bv=0.012, gl=0.5, sh=0.25, ol=0.5)
    D(cv, ell(bx - 0.01, by + 0.02, 0.018, 0.022), '#a8b0b4')
    D(cv, ell(bx - 0.006, by + 0.052, 0.02, 0.022), '#d8202a', gloss=0.4)
    S(cv, ell(bx - 0.006, by - 0.03, 0.022), '#2a8a4a', bv=0.008, gl=0.5, sh=0.1, ol=0.5)
    D(cv, poly([(bx - 0.026, by - 0.034), (bx - 0.046, by - 0.026), (bx - 0.026, by - 0.022)]), '#e8c040')
    D(cv, ell(bx - 0.014, by - 0.034, 0.005), '#1a0e0a')
    skin, shirt = '#5a3420', '#5a7aa8'

    def pre():
        S(cv, union(line([(0.24, 0.70), (0.50, 0.58)], 0.04), line([(0.50, 0.58), (0.88, 0.44)], 0.016)), '#5a3a20', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
        D(cv, line([(0.52, 0.565), (0.88, 0.432)], 0.008), '#4a4e56', gloss=0.7)

    def mid():
        tor = torso_m((0.47, 0.50), (0.40, 0.72), 0.14, 0.12)
        D(cv, rect(0.42, 0.56, 0.47, 0.61) * tor, '#8aa8cc', bevel=0.004)
        D(cv, rect(0.40, 0.64, 0.44, 0.68) * tor, '#3e5a86', bevel=0.004)
        D(cv, line([(0.34, 0.71), (0.48, 0.70)], 0.012), '#3a2414')
        mach = taper(cr([(0.36, 0.72), (0.30, 0.80), (0.27, 0.92)]), 0.026, 0.012)
        S(cv, mach, '#b8bec6', bv=0.004, gl=0.8, sh=0.2, ol=0.5)
        S(cv, line([(0.37, 0.70), (0.36, 0.73)], 0.016), '#3a2414', bv=0.003, sh=0, ol=0.4)
        hat = union(ell(0.50, 0.425, 0.12, 0.026), ell(0.50, 0.405, 0.055, 0.04) * band(0, 0.42))
        S(cv, hat, '#dcc272', bv=0.01, gl=0.3, sh=0.25, ol=0.5)
        cv.mul(lines([((0.38, 0.425), (0.62, 0.425))], 0.004) * hat, 0.4)
    P = dict(h=(0.50, 0.46), n=(0.47, 0.51), p=(0.40, 0.72), dir=1,
             a2=[(0.58, 0.58), (0.62, 0.55)], l2=[(0.30, 0.86), (0.20, 0.90)], l1=[(0.54, 0.76), (0.53, 0.92)],
             a1=[(0.38, 0.62), (0.32, 0.68)])
    fig(cv, P, 0.56, shirt, legc='#5e5644', skin=skin, feet='#3a2a1a', mid=mid, pre=pre, tw=0.25)
    return fin(cv, 'jade')


@reg
def hz_british_legion():
    cv = Canvas(8314)
    sky2(cv, '#3a86d8', '#f6eec8', horizon=0.62, clouds=0.15, sun=(0.14, 0.14, 0.05, '#fffbe0'))
    hill = poly([(XL, 0.94), (0.30, 0.80), (0.70, 0.62), (0.86, 0.54), (XR, 0.50), (XR, 1.06), (XL, 1.06)])
    S(cv, hill, vgrad('#c8b860', '#7a7a34', 0.5, 1.0), bv=0.02, gl=0.1, sh=0.3)
    rng = cv.rng
    segs = []
    for i in range(70):
        x = XL + (XR - XL) * rng.random()
        y0 = 0.94 - (x - XL) * 0.39
        y = y0 + 0.02 + rng.random() * (1.0 - y0)
        segs += [((x, y), (x - 0.008, y - 0.03)), ((x, y), (x + 0.01, y - 0.026))]
    cv.over('#e8d880', lines(segs, 0.004) * hill * 0.6)
    # royalist cannon on the crest, smoking
    puffs(cv, [(0.70, 0.40, 0.08, 0.06), (0.62, 0.34, 0.10, 0.07), (0.76, 0.30, 0.09, 0.06), (0.54, 0.28, 0.08, 0.05)], '#f2f0ea', a=0.85, shade=0.1)
    S(cv, line([(0.86, 0.51), (0.76, 0.475)], 0.026), '#3a3a3e', bv=0.006, gl=0.6, sh=0.3, ol=0.55)
    S(cv, ell(0.86, 0.53, 0.035), '#6a4a2a', bv=0.01, gl=0.3, sh=0.3, ol=0.5)
    D(cv, ell(0.86, 0.53, 0.01), '#2a1a10')
    G, skin = '#1e3e2a', '#d8a07a'

    def pre():
        S(cv, union(line([(0.30, 0.66), (0.48, 0.55)], 0.034), line([(0.48, 0.55), (0.78, 0.38)], 0.016)), '#5a3a20', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
        D(cv, line([(0.50, 0.535), (0.78, 0.372)], 0.008), '#4a4e56', gloss=0.7)
        bay = line([(0.78, 0.375), (0.90, 0.31)], 0.01)
        cv.glow(bay, '#ffffff', 0.015, 0.6)
        S(cv, bay, '#e8eef4', bv=0.003, gl=0.9, sh=0.15, ol=0.5)

    def mid():
        n, p = (0.50, 0.40), (0.42, 0.60)
        for (a, b) in (((0.45, 0.40), (0.47, 0.60)), ((0.55, 0.41), (0.39, 0.58))):
            S(cv, line([a, b], 0.018), '#f4f2ec', bv=0.004, gl=0.3, sh=0, ol=0.4)
        D(cv, ell(0.47, 0.49, 0.012), '#d8d8d0', gloss=0.8)
        sh_ = rot(rrect(0.485, 0.24, 0.575, 0.33, 0.006), -12, 0.53, 0.30)
        S(cv, sh_, '#141414', bv=0.008, gl=0.4, sh=0.1, ol=0.5)
        S(cv, rot(ell(0.585, 0.335, 0.03, 0.008), -12, 0.56, 0.33), '#0a0a0a', bv=0.003, gl=0.5, sh=0, ol=0.4)
        S(cv, ell(0.53, 0.235, 0.012), '#2a5a3a', bv=0.004, gl=0.4, sh=0, ol=0.4)
    P = dict(h=(0.54, 0.35), n=(0.50, 0.41), p=(0.42, 0.60), dir=1,
             a2=[(0.56, 0.52), (0.62, 0.48)], l2=[(0.34, 0.72), (0.24, 0.82)], l1=[(0.52, 0.66), (0.57, 0.71)],
             a1=[(0.40, 0.56), (0.42, 0.60)])
    fig(cv, P, 0.62, G, legc='#d8d8cc', skin=skin, feet='#1a1414', mid=mid, pre=pre, tw=0.24)
    return fin(cv, 'jade')


@reg
def hz_scythian_scale_rider():
    cv = Canvas(8315)
    sky2(cv, '#4a88d0', '#f0f0e2', '#ffffff', horizon=0.70, clouds=0.35)
    ground(cv, 0.70, '#cec690', tex=0.2)
    rng = cv.rng
    segs = []
    for i in range(80):
        x, y = XL + (XR - XL) * rng.random(), 0.72 + 0.30 * rng.random()
        segs += [((x, y), (x - 0.006, y - 0.025)), ((x, y), (x + 0.008, y - 0.022))]
    cv.over('#e8e2b0', lines(segs, 0.004) * 0.6)
    puffs(cv, [(0.12, 0.88, 0.08, 0.03), (0.04, 0.85, 0.10, 0.04)], '#e8dcb0', a=0.55)
    s = 0.33
    f_ = [None]

    def capture(f):
        f_[0] = f
    GO = '#d8a030'

    def pre():
        gc = poly([f_[0](-0.30, 1.10), f_[0](-0.04, 1.14), f_[0](-0.02, 0.92), f_[0](-0.30, 0.84)])
        S(cv, gc, '#e0b040', bv=0.008, gl=0.8, sh=0.3, ol=0.55)
        D(cv, ell(*f_[0](-0.16, 1.0), 0.018, 0.014), '#a86a1a')

    def mid():
        tor = torso_m(f_[0](0.14, 1.46), f_[0](-0.02, 1.0), 0.084, 0.07)
        S(cv, tor, '#b88028', bv=0.012, gl=0.6, sh=0.15, ol=0.5)
        sc = Z()
        x0, y0 = f_[0](-0.10, 1.48)
        for r_ in range(9):
            for c_ in range(8):
                x, y = x0 + c_ * 0.016 + (0.008 if r_ % 2 else 0), y0 + r_ * 0.018
                sc = union(sc, arc(x, y, 0.008, 0.008, 0, 180, 0.003))
        cv.mul(sc * tor, 0.5)
        cv.add('#fff0b0', np.clip((noise(cv.rng, 70, 1) - 0.6) * 4, 0, 1) * tor * 0.6)
        hx, hy = f_[0](0.17, 1.66)
        S(cv, poly([(hx - 0.032, hy - 0.006), (hx - 0.004, hy - 0.075), (hx + 0.03, hy - 0.004)]), '#a8402a', bv=0.006, gl=0.3, sh=0, ol=0.45)
        D(cv, poly([(hx - 0.032, hy - 0.006), (hx - 0.03, hy + 0.04), (hx - 0.012, hy + 0.01)]), '#a8402a')
        D(cv, ell(hx + 0.006, hy + 0.035, 0.016, 0.012), '#5a3418')
        bx, by = f_[0](0.52, 1.50)
        bow = taper(cr([(bx - 0.02, by - 0.09), (bx + 0.01, by - 0.06), (bx, by), (bx + 0.01, by + 0.06), (bx - 0.02, by + 0.09)], 4), 0.008, 0.008)
        S(cv, bow, '#5a3418', bv=0.003, gl=0.4, sh=0.1, ol=0.5)
        hx2, hy2 = f_[0](0.16, 1.48)
        cv.over('#f2ecd8', lines([((bx - 0.02, by - 0.09), (hx2, hy2)), ((hx2, hy2), (bx - 0.02, by + 0.09))], 0.003) * 0.9)
        S(cv, line([(hx2, hy2), (bx + 0.05, by)], 0.006), '#c8a060', bv=0.002, gl=0.4, sh=0, ol=0.45)
    hf = horse(cv, 0.44, 0.92, s, d=1, col='#c8a070', mane='#4a3020', gait='gallop', neck=-10, after_body=capture)
    rider(cv, hf, s, 1, '#b88028', '#8a3a2a', '#d8a880', lean=0.08, mid=mid, pre=pre,
          a1=[(0.10, 1.36), (0.18, 1.44)], a2=[(0.36, 1.50), (0.52, 1.48)], boots='#5a3418')
    return fin(cv, 'jade')


def mail(cv, m, scale=110, a=0.45):
    """Chain-mail sparkle over mask m."""
    n = noise(cv.rng, scale, 1)
    cv.mul(np.clip((0.5 - n) * 4, 0, 1) * m, a)
    cv.add('#ffffff', np.clip((n - 0.62) * 4, 0, 1) * m * 0.5)


@reg
def hz_tibetan_mail_lancer():
    cv = Canvas(8316)
    sky2(cv, '#2e64b8', '#e2ecf6', horizon=0.62, clouds=0.25)
    K.mountains(cv, 0.64, '#8894a8', n=4, height=0.46, snow=True)
    ground(cv, 0.66, '#8a8664', tex=0.25)
    MG = '#9aa2ac'
    # the armoured horse behind him, facing left
    f_ = [None]

    def capture(f):
        f_[0] = f
        bd = union(ell(*f(0.0, 0.72), 0.44 * 0.30, 0.18 * 0.30), ell(*f(0.32, 0.72), 0.17 * 0.30, 0.19 * 0.30), ell(*f(-0.34, 0.75), 0.18 * 0.30, 0.19 * 0.30),
                   spoly([f(0.20, 0.86), f(0.42, 0.60), f(0.66, 1.02), f(0.58, 1.20), f(0.50, 1.22)], 3))
        cv.over(MG, bd * 0.85)
        mail(cv, bd, 120, 0.4)
        sad = poly([f(-0.22, 0.95), f(0.18, 0.95), f(0.16, 0.66), f(-0.20, 0.66)])
        S(cv, sad, '#9a1c22', bv=0.008, gl=0.3, sh=0.2, ol=0.45)
        D(cv, sub(sad, poly(inset([f(-0.22, 0.95), f(0.18, 0.95), f(0.16, 0.66), f(-0.20, 0.66)], 0.8))), '#e8b830', gloss=0.7)
    horse(cv, 0.68, 0.93, 0.30, d=-1, col='#4a3a30', mane='#1a1410', gait='stand', neck=6, after_body=capture)
    # pennant at the top of the very long lance
    fl = poly(cr([(0.27, 0.07), (0.40, 0.09), (0.50, 0.075), (0.47, 0.11), (0.40, 0.125), (0.27, 0.14)], 3))
    S(cv, fl, '#b81c24', bv=0.006, gl=0.3, sh=0.2, ol=0.5)
    D(cv, rect(0.27, 0.095, 0.38, 0.105) * fl, '#f0c040')

    def pre():
        S(cv, line([(0.27, 0.97), (0.27, 0.06)], 0.012), '#5a3a20', bv=0.003, gl=0.4, sh=0.25, ol=0.5)
        S(cv, poly([(0.27, 0.01), (0.258, 0.065), (0.282, 0.065)]), '#d0d4dc', bv=0.003, gl=0.9, sh=0.1, ol=0.5)

    def mid():
        coat = poly([(0.30, 0.58), (0.50, 0.58), (0.54, 0.86), (0.26, 0.86)])
        S(cv, coat, MG, bv=0.016, gl=0.4, sh=0.2, ol=0.5)
        mail(cv, union(coat, torso_m((0.40, 0.37), (0.40, 0.60), 0.17, 0.14)), 110, 0.45)
        tab = poly([(0.35, 0.40), (0.45, 0.40), (0.47, 0.80), (0.33, 0.80)])
        S(cv, tab, '#9a1c22', bv=0.01, gl=0.3, sh=0.1, ol=0.45)
        D(cv, sub(tab, poly([(0.36, 0.41), (0.44, 0.41), (0.455, 0.79), (0.345, 0.79)])), '#e8b830', gloss=0.7)
        D(cv, ell(0.40, 0.50, 0.022), '#e8b830', gloss=0.8)
        hood = union(ell(0.40, 0.29, 0.058, 0.066), rect(0.35, 0.29, 0.45, 0.37))
        S(cv, hood, MG, bv=0.014, gl=0.4, sh=0.1, ol=0.5)
        mail(cv, hood, 140, 0.5)
        D(cv, rrect(0.36, 0.275, 0.44, 0.297, 0.006), '#c89068')
        D(cv, union(ell(0.38, 0.286, 0.006, 0.004), ell(0.42, 0.286, 0.006, 0.004)), '#1a1008')
        S(cv, union(ell(0.40, 0.23, 0.05, 0.03) * band(0, 0.24), line([(0.40, 0.20), (0.40, 0.17)], 0.008)), '#c8a040', bv=0.006, gl=0.8, sh=0, ol=0.45)
    P = dict(h=(0.40, 0.30), n=(0.40, 0.37), p=(0.40, 0.60), dir=-1,
             a2=[(0.50, 0.50), (0.48, 0.60)], l2=[(0.43, 0.78), (0.44, 0.95)], l1=[(0.37, 0.78), (0.36, 0.95)],
             a1=[(0.30, 0.47), (0.27, 0.42)])
    fig(cv, P, 0.66, MG, legc='#7a828c', skin=MG, feet='#3a2a20', mid=mid, pre=pre, tw=0.26, glove='#7a828c', head=False)
    S(cv, ell(0.27, 0.42, 0.022), '#7a828c', bv=0.008, gl=0.4, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg
def hz_kosynierzy():
    cv = Canvas(8317)
    sky2(cv, '#86acd6', '#f2f2e8', '#ffffff', horizon=0.66, clouds=0.35)
    hill = poly([(0.40, 0.70), (0.62, 0.56), (0.80, 0.52), (0.96, 0.54), (XR, 0.58), (XR, 0.80), (0.40, 0.80)])
    S(cv, hill, vgrad('#8aa860', '#5a7a3c', 0.52, 0.80), bv=0.02, gl=0.1, sh=0.2)
    ground(cv, 0.68, '#7a8a48', tex=0.25)
    puffs(cv, [(0.88, 0.46, 0.06, 0.04), (0.80, 0.40, 0.08, 0.05), (0.92, 0.36, 0.07, 0.05)], '#f2f2ee', a=0.85, shade=0.08)
    S(cv, line([(0.86, 0.52), (0.78, 0.50)], 0.016), '#3a3a3e', bv=0.004, gl=0.6, sh=0.2, ol=0.5)
    S(cv, ell(0.87, 0.535, 0.02), '#5a3a20', bv=0.006, gl=0.3, sh=0.2, ol=0.5)
    # comrades charging up the hill
    for (x, base) in ((0.58, 0.66), (0.66, 0.63), (0.73, 0.61)):
        sz = 0.14
        thin(cv, line([(x + 0.02, base - 0.01), (x + 0.03, base - sz * 1.3)], 0.005), '#5a3a20', sh=0.1, ol=0.4)
        D(cv, poly([(x + 0.03, base - sz * 1.3), (x + 0.025, base - sz * 1.6), (x + 0.04, base - sz * 1.3)]), '#c8ccd4', outline=0.4)
        P = dict(h=(x + 0.012, base - sz * 0.86), n=(x + 0.01, base - sz * 0.76), p=(x, base - sz * 0.45), dir=1,
                 l1=[(x + 0.03, base - sz * 0.22), (x + 0.04, base)], l2=[(x - 0.02, base - sz * 0.22), (x - 0.04, base)],
                 a1=[(x + 0.02, base - sz * 0.62), (x + 0.02, base - sz * 0.80)])
        fig(cv, P, sz, '#ece6d6', legc='#6a5a40', skin='#d8a07a', feet='#2a1a10', tw=0.28)
    coat, skin = '#f0ebdc', '#d8a07a'

    def pre():
        S(cv, line([(0.32, 0.95), (0.35, 0.18)], 0.016), '#6a4a28', bv=0.004, gl=0.4, sh=0.25, ol=0.5)
        bl = poly(cr([(0.345, 0.22), (0.33, 0.14), (0.335, 0.06), (0.36, 0.05), (0.375, 0.13), (0.37, 0.22)], 3))
        cv.glow(bl, '#ffffff', 0.02, 0.4)
        S(cv, bl, '#dfe4ea', bv=0.006, gl=0.9, sh=0.25, ol=0.55)
        S(cv, rect(0.335, 0.20, 0.375, 0.235), '#4a4e56', bv=0.004, gl=0.6, sh=0.1, ol=0.45)

    def mid():
        sk = poly([(0.40, 0.58), (0.56, 0.58), (0.62, 0.80), (0.36, 0.82)])
        S(cv, sk, coat, bv=0.016, gl=0.2, sh=0.2, ol=0.5)
        D(cv, union(rect(0.40, 0.575, 0.56, 0.595), line([(0.475, 0.38), (0.48, 0.80)], 0.006)), '#b8202a')
        cap = union(poly([(0.44, 0.27), (0.43, 0.20), (0.58, 0.19), (0.57, 0.27)]), ell(0.505, 0.275, 0.07, 0.016))
        S(cv, cap, '#b8202a', bv=0.008, gl=0.3, sh=0.1, ol=0.5)
        D(cv, rect(0.435, 0.255, 0.575, 0.28), '#1e1a1a')
        S(cv, rot(ell(0.585, 0.16, 0.01, 0.045), -25, 0.585, 0.19), '#2a5a8a', bv=0.004, gl=0.4, sh=0, ol=0.4)
    P = dict(h=(0.51, 0.31), n=(0.49, 0.38), p=(0.46, 0.60), dir=1,
             a2=[(0.58, 0.48), (0.64, 0.52)], l2=[(0.38, 0.74), (0.28, 0.86)], l1=[(0.56, 0.74), (0.62, 0.90)],
             a1=[(0.40, 0.48), (0.34, 0.45)])
    fig(cv, P, 0.64, coat, legc='#7a6444', skin=skin, feet='#2a1a10', mid=mid, pre=pre, tw=0.25)
    S(cv, ell(0.34, 0.45, 0.022), skin, bv=0.008, gl=0.2, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg
def hz_iyobas_guard():
    cv = Canvas(8318)
    BR, BRd, IV, CO = '#8a5a2a', '#5a3818', '#efe4c8', '#d8483a'
    cv.fill(vgrad('#9a6a34', '#6a4420', 0, 1))
    texture(cv, 0.2, 8)
    leaf = Z()
    for r_ in range(6):
        for c_ in range(7):
            x, y = -0.02 + c_ * 0.18 + (0.09 if r_ % 2 else 0), 0.30 + r_ * 0.15
            leaf = union(leaf, ell(x - 0.022, y, 0.022, 0.011), ell(x + 0.022, y, 0.022, 0.011), ell(x, y - 0.022, 0.011, 0.022), ell(x, y + 0.022, 0.011, 0.022))
    cv.mul(leaf, 0.0)
    cv.over(BRd, sub(leaf, shift(leaf, 0.004, 0.004)) * 0.8)
    cv.add('#e8b878', sub(shift(leaf, 0.004, 0.004), leaf) * 0.4)
    # palace wall band with the ivory mask motif
    S(cv, band(0.05, 0.24), vgrad('#a87040', '#6a4422', 0.05, 0.24), bv=0.012, gl=0.3, sh=0.4)
    S(cv, ell(0.50, 0.145, 0.06, 0.075), IV, bv=0.025, gl=0.5, sh=0.3)
    D(cv, union(*[ell(0.455 + k * 0.015, 0.078, 0.008) for k in range(7)]), '#d8c8a0', gloss=0.5)
    D(cv, union(line([(0.47, 0.135), (0.49, 0.138)], 0.006), line([(0.51, 0.138), (0.53, 0.135)], 0.006)), '#3a2a1a')
    D(cv, union(line([(0.49, 0.10), (0.49, 0.12)], 0.004), line([(0.51, 0.10), (0.51, 0.12)], 0.004)), '#5a4a3a')
    D(cv, ell(0.50, 0.185, 0.014, 0.006), '#8a6a4a')
    skin = '#6a3e1e'

    def pre():
        sw = poly([(0.30, 0.58), (0.26, 0.40), (0.24, 0.30), (0.28, 0.26), (0.32, 0.30), (0.32, 0.40)])
        cv.glow(sw, '#ffe8b0', 0.02, 0.35)
        S(cv, sw, '#d8d0b8', bv=0.008, gl=0.8, sh=0.3, ol=0.55)
        S(cv, rect(0.285, 0.58, 0.315, 0.64), BRd, bv=0.004, gl=0.4, sh=0.1, ol=0.45)

    def mid():
        lc = poly([(0.40, 0.60), (0.60, 0.60), (0.64, 0.82), (0.36, 0.82)])
        S(cv, lc, '#d8a860', bv=0.014, gl=0.2, sh=0.2, ol=0.5)
        rng = cv.rng
        spots = [(0.38 + 0.26 * rng.random(), 0.62 + 0.18 * rng.random(), 0.01, 0.008) for _ in range(16)]
        cv.over('#2a1a10', ells(spots) * lc * 0.9)
        for k in range(5):
            y = 0.33 + k * 0.022
            col_ = ell(0.50, y, 0.075 - k * 0.004 + (0.02 if k == 4 else 0), 0.014)
            S(cv, col_, CO, bv=0.006, gl=0.5, sh=0.1, ol=0.5)
            cv.add('#ffb0a0', col_ * (np.sin(XN * 300) > 0.5) * 0.25)
        S(cv, union(ell(0.50, 0.235, 0.06, 0.04) * band(0, 0.25), rect(0.44, 0.235, 0.56, 0.255)), CO, bv=0.008, gl=0.5, sh=0, ol=0.5)
        cv.add('#ffb0a0', ell(0.50, 0.235, 0.06, 0.04) * (np.sin(XN * 300 + YN * 200) > 0.6) * 0.3)
    P = dict(h=(0.50, 0.28), n=(0.50, 0.36), p=(0.50, 0.62), dir=1,
             a2=[(0.62, 0.50), (0.66, 0.56)], l2=[(0.46, 0.78), (0.45, 0.95)], l1=[(0.54, 0.78), (0.55, 0.95)],
             a1=[(0.38, 0.52), (0.30, 0.60)])
    fig(cv, P, 0.66, skin, legc=skin, skin=skin, feet=BRd, mid=mid, pre=pre, tw=0.27)
    sh_ = ell(0.70, 0.60, 0.12)
    S(cv, sh_, '#a87038', bv=0.03, gl=0.6, sh=0.4)
    D(cv, ring(0.70, 0.60, 0.095, 0.095, 0.012), BRd)
    D(cv, union(*[ell(0.70 + 0.06 * math.cos(k * math.pi / 3), 0.60 + 0.06 * math.sin(k * math.pi / 3), 0.012) for k in range(6)]), CO, gloss=0.6)
    S(cv, ell(0.70, 0.60, 0.03), '#e0b060', bv=0.012, gl=0.9, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


# ====================================================================== render driver
def make_sheets(keys, prefix='r8_units_b_icon', per=15):
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.path.join(here, 'out')
    outs = []
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        cols = 5
        rows = (len(chunk) + cols - 1) // cols
        cw, ch = 204, 290
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (44, 44, 48))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            pb = os.path.join(outdir, 'big', k + '.png')
            pp = os.path.join(outdir, 'png', k + '.png')
            if os.path.exists(pb):
                sh.paste(Image.open(pb).convert('RGB'), (x, y))
            if os.path.exists(pp):
                im = Image.open(pp).convert('RGB')
                sh.paste(im, (x, y + 198))
                sh.paste(im.resize((32, 32), Image.LANCZOS), (x + 72, y + 198))
            d.text((x, y + 266), k[:32], fill=(215, 215, 215))
        p = os.path.join(outdir, '%s_%d.png' % (prefix, si // per + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    import time
    import sheet
    here = os.path.dirname(os.path.abspath(__file__))
    keys = [k for k in sys.argv[1:] if k in ICONS] or list(ICONS.keys())
    t0 = time.time()
    errs = []
    for k in keys:
        _, e = sheet._work(('icons_r8_units_b', k, os.path.join(here, 'out')))
        if e:
            errs.append(k)
            print('ERROR in', k, '\n', e)
        else:
            print('ok', k, '%.1fs' % (time.time() - t0))
        sys.stdout.flush()
    tag = os.environ.get('SHEET_TAG', '')
    if os.environ.get('SHEETS_ALL'):
        keys = list(ICONS.keys())
    for p in make_sheets([k for k in keys if k not in errs], 'r8_units_b_icon' + tag):
        print(p)
    print('DONE mode %s: ok %d, errors %d' % (MODE, len(keys) - len(errs), len(errs)))
