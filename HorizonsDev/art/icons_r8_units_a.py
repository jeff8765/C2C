"""Horizons round 8 "Crescendo", painter units_a: 42 unit buttons, Prehistoric to Atomic (batches MA, MB, MC).

Every scene is a unit icon (64 px, jade frame): ONE figure or craft in its setting, its era readable from dress,
weapon or hull.  Render with   python icons_r8_units_a.py [ids]   (two worker processes; sheets out/r8_units_a_icon_N.png).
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

HERE = os.path.dirname(os.path.abspath(__file__))
XL, XR = XMIN - 0.06, XMAX + 0.06
SKIN = '#d6a070'
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ====================================================================== drawing helpers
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


def bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def bez3(p0, p1, p2, p3, n=24):
    out = []
    for t in np.linspace(0, 1, n):
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def taper(pts, w0, w1, soft=0.6):
    """Stroke along a polyline whose width runs from w0 at the start to w1 at the end (round joints)."""
    im, d = _P._new()
    n = len(pts)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = L[-1] or 1.0
    Wd = [w0 + (w1 - w0) * L[i] / tot for i in range(n)]
    P = _P._p(pts)
    for i in range(n):
        r = Wd[i] * U / 2.0
        x, y = P[i]
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        if i:
            (xa, ya), (xb, yb) = P[i - 1], P[i]
            dx, dy = xb - xa, yb - ya
            l = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / l, dx / l
            ra = Wd[i - 1] * U / 2.0
            d.polygon([(xa + nx * ra, ya + ny * ra), (xb + nx * r, yb + ny * r), (xb - nx * r, yb - ny * r),
                       (xa - nx * ra, ya - ny * ra)], fill=255)
    return _P._arr(im, soft)


def D(cv, m, col, bevel=0.006, gloss=0.2, **kw):
    """Detail sitting ON another shape: no shadow, no outline unless asked."""
    kw.setdefault('shadow', 0)
    kw.setdefault('outline', 0)
    cv.shape(m, col, bevel=bevel, gloss=gloss, **kw)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.3):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def limb(cv, pts, w, col, sh=0.15, gloss=0.15, ol=0.5):
    cv.shape(line(pts, w), col, bevel=max(0.004, w * 0.3), gloss=gloss, shadow=sh, outline=ol, ow=0.006,
             sh_off=(0.006, 0.01), sh_blur=0.012)


def hand(cv, x, y, r, col, ol=0.45):
    cv.shape(ell(x, y, r), col, bevel=r * 0.5, gloss=0.2, shadow=0.1, outline=ol, ow=0.005)


def lightpool(cv, x, y, r, col, a=0.35):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** 2 * a)


def texture(cv, amt=0.15, scale=7):
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def ground(cv, y, col, tex=0.25, scale=14):
    g = vgrad(lighten(col, 0.12), darken(col, 0.38), y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1), band(y, 1.06, 1.0))


def ground(cv, y, col, tex=0.25, scale=14):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, lighten(col, 0.14), darken(col, 0.38), tex, scale)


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


def torso_m(n, p, wn, wp):
    dx, dy = p[0] - n[0], p[1] - n[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    q = poly([(n[0] + px * wn / 2, n[1] + py * wn / 2), (p[0] + px * wp / 2, p[1] + py * wp / 2),
              (p[0] - px * wp / 2, p[1] - py * wp / 2), (n[0] - px * wn / 2, n[1] - py * wn / 2)])
    caps = union(ell(n[0], n[1], wn / 2, wn * 0.32), ell(p[0], p[1], wp / 2, wp * 0.3))
    deg = math.degrees(math.atan2(dx, dy))
    if abs(deg) > 4:
        caps = union(rot(ell(n[0], n[1], wn / 2, wn * 0.32), deg, n[0], n[1]), rot(ell(p[0], p[1], wp / 2, wp * 0.3), deg, p[0], p[1]))
    return union(q, caps)


def fig(cv, P, s, top, legc=None, armc=None, skin=SKIN, feet='#2a2018', bk=0.25, mid=None, hands=True, tw=0.2,
        head=True, glove=None, aw=0.068, lw=0.09, before=None, ol=0.5):
    """Stylised jointed figure of height ~s.  P: 'h' head centre, 'n' neck, 'p' pelvis, 'a1'/'a2' [elbow, hand] of the
    near / far arm (optional 'a1s'/'a2s' shoulder points), 'l1'/'l2' [knee, foot] of the near / far leg, 'dir' facing.
    Order: far arm, far leg, before(), torso, near leg, head, mid(), near arm."""
    legc = legc if legc is not None else darken(top, 0.3)
    armc = armc if armc is not None else top
    glove = glove or skin
    aw, lw = s * aw, s * lw
    n, p = P['n'], P['p']
    d = P.get('dir', 1)
    shp = (n[0], n[1] + s * 0.04)

    def arm(key, dk):
        pts = [P.get(key + 's', shp)] + list(P[key])
        limb(cv, pts, aw, darken(armc, dk), ol=ol)
        if hands:
            hx, hy = pts[-1]
            cv.shape(ell(hx, hy, aw * 0.62), darken(glove, dk * 0.5), bevel=aw * 0.3, shadow=0.1, outline=ol * 0.9, ow=0.005)

    def leg(key, dk):
        pts = [p] + list(P[key])
        limb(cv, pts, lw, darken(legc, dk), ol=ol)
        if feet:
            fx, fy = pts[-1]
            dd = P.get(key + 'd', d)
            cv.shape(ell(fx + dd * lw * 0.35, fy - lw * 0.1, lw * 0.75, lw * 0.42), darken(feet, dk * 0.5), bevel=lw * 0.2,
                     shadow=0.15, outline=ol * 0.9, ow=0.005)

    if 'a2' in P:
        arm('a2', bk)
    if 'l2' in P:
        leg('l2', bk)
    if before is not None:
        before()
    cv.shape(torso_m(n, p, s * tw, s * tw * 0.8), top, bevel=s * tw * 0.3, gloss=0.2, shadow=0.2, outline=ol, ow=0.006)
    if 'l1' in P:
        leg('l1', 0.0)
    if head:
        hx, hy = P['h']
        cv.shape(ell(hx, hy, s * 0.072, s * 0.082), skin, bevel=s * 0.04, gloss=0.2, shadow=0.15, outline=ol, ow=0.006)
    if mid is not None:
        mid()
    if 'a1' in P:
        arm('a1', 0.0)


from kit_people import fig                  # noqa: E402,F401,F811  (December 2026: better figures with the same joints and arguments; the older one above stays as reference)


def pz(cx, base, s, d=1, **J):
    """Pose in body units: x forward (along d) and y UP, both in units of the figure height s, feet at (cx, base)."""
    def tr(q):
        return (cx + d * q[0] * s, base - q[1] * s)
    P = {'dir': d}
    for k, v in J.items():
        if isinstance(v, tuple):
            P[k] = tr(v)
        else:
            P[k] = [tr(q) for q in v]
    return P, tr


def grass(cv, y0, y1, col, n=26, h=0.04, w=0.006, x0=None, x1=None):
    x0 = XMIN if x0 is None else x0
    x1 = XMAX if x1 is None else x1
    segs = []
    for _ in range(int(n * (x1 - x0))):
        x, y = x0 + (x1 - x0) * cv.rng.random(), y0 + (y1 - y0) * cv.rng.random()
        hh = h * (0.6 + 0.8 * cv.rng.random())
        segs += [((x, y), (x - hh * 0.3, y - hh)), ((x, y), (x + hh * 0.25, y - hh * 0.85)), ((x, y), (x, y - hh * 1.1))]
    cv.shape(lines(segs, w), col, bevel=0, shadow=0.1, outline=0.25, ow=0.004, grad=0.3)


def wheat_field(cv, y0, y1, n, h, col, ear=0.018, w=0.005, x0=None, x1=None, lean=0.25):
    rng = cv.rng
    x0 = XMIN if x0 is None else x0
    x1 = XMAX if x1 is None else x1
    st, ears, awns = [], [], []
    for _ in range(int(n * (x1 - x0))):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        hh = h * (0.7 + 0.5 * rng.random())
        lx = (rng.random() - 0.35) * lean * hh
        tx, ty = x + lx, y - hh
        st.append(((x, y), (tx, ty)))
        ears.append((tx + lx * 0.15, ty - ear * 0.8, ear * 0.36, ear))
        awns.append(((tx, ty - ear), (tx + lx * 0.4 + ear * 0.2, ty - ear * 2.9)))
        awns.append(((tx, ty - ear), (tx + lx * 0.4 - ear * 0.25, ty - ear * 2.7)))
    cv.shape(lines(st, w), darken(col, 0.18), bevel=0, shadow=0.1, outline=0.25, ow=0.004, grad=0.2)
    cv.over(lighten(col, 0.35), lines(awns, max(0.002, w * 0.45)) * 0.7)
    cv.shape(ells(ears), col, bevel=0.006, gloss=0.45, shadow=0.15, outline=0.35, ow=0.004)


def wheel(cv, cx, cy, r, col='#6a4020', spokes=10, tyre=None, hub=None, rimw=None, sh=0.3, ol=0.55, sw=None):
    rimw = rimw or r * 0.17
    sw = sw or r * 0.09
    sp = lines([((cx, cy), (cx + (r - rimw * 0.6) * math.cos(a), cy + (r - rimw * 0.6) * math.sin(a)))
                for a in np.linspace(0, 2 * math.pi, spokes, endpoint=False) + 0.2], sw)
    cv.shape(sp, darken(col, 0.08), bevel=0.003, shadow=sh * 0.5, outline=ol * 0.8, ow=0.005, gloss=0.3)
    cv.shape(ring(cx, cy, r - rimw / 2, r - rimw / 2, rimw), col, bevel=rimw * 0.4, gloss=0.3, shadow=sh, outline=ol)
    if tyre:
        D(cv, ring(cx, cy, r - rimw * 0.18, r - rimw * 0.18, rimw * 0.36), tyre, gloss=0.5)
    cv.shape(ell(cx, cy, r * 0.2), hub or darken(col, 0.2), bevel=r * 0.1, gloss=0.4, shadow=0.1, outline=ol)


def disc_wheel(cv, cx, cy, r, col='#7a5030', sh=0.3):
    cv.shape(ell(cx, cy, r), col, bevel=r * 0.25, gloss=0.2, shadow=sh, outline=0.55)
    D(cv, ring(cx, cy, r * 0.92, r * 0.92, r * 0.1), darken(col, 0.3))
    cv.mul(lines([((cx - r * 0.9, cy - r * 0.3), (cx + r * 0.9, cy - r * 0.3)), ((cx - r * 0.9, cy + r * 0.3), (cx + r * 0.9, cy + r * 0.3))], 0.004)
           * ell(cx, cy, r), 0.35)
    cv.shape(ell(cx, cy, r * 0.22), darken(col, 0.25), bevel=r * 0.1, gloss=0.4, shadow=0.1, outline=0.5)


def puffs(cv, pts, col='#d8d4cc', a=0.8, soft=3.0):
    m = ells([(x, y, r, r * 0.85) for (x, y, r) in pts], soft=soft)
    cv.over(col, m * a)
    cv.add('#ffffff', blur(shift(m, -0.01, -0.012), 0.01) * m * 0.18)
    return m


def fire_jet(cv, p0, p1, w0, w1, n=16, core=0.65):
    """A long tongue of fire from p0 (nozzle, narrow) to p1 (wide, ragged end)."""
    rng = cv.rng
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    lay = []
    for t in np.linspace(0, 1, n):
        w = w0 + (w1 - w0) * t ** 0.8
        j = (rng.random() - 0.5) * w * 0.6 * t
        lay.append((p0[0] + dx * t + nx * j, p0[1] + dy * t + ny * j, w))
    tongues = []
    for (x, y, w) in lay[n // 3:]:
        for _ in range(2):
            a = rng.random() * 2 * math.pi
            tongues.append((x + math.cos(a) * w * 0.55, y + math.sin(a) * w * 0.5 - w * 0.2, w * 0.22, w * 0.3))
    outer = union(ells([(x, y, w * 0.55, w * 0.5) for x, y, w in lay], soft=2.0), ells(tongues, soft=2.5))
    midm = ells([(x, y, w * 0.38, w * 0.34) for x, y, w in lay[:int(n * 0.92)]], soft=2.0)
    corem = ells([(x, y, w * 0.2, w * 0.17) for x, y, w in lay[:int(n * core)]], soft=2.0)
    cv.glow(outer, '#ff7a20', 0.07, 0.9)
    cv.over('#c8381a', outer * 0.92)
    cv.over('#ff8a22', midm * 0.95)
    cv.over('#ffd84a', corem)
    cv.add('#ffffff', blur(corem, 0.008) * 0.55)
    return outer


def rigging(cv, segs, col='#2a2420', w=0.004, a=0.75):
    cv.over(col, lines(segs, w) * a)


# ====================================================================== animals
HLEGS = {
    # front near, front far, rear near, rear far: [top, joint, hoof] in horse units (a forward, b up)
    'stand': ([(0.24, 0.56), (0.25, 0.30), (0.26, 0.03)], [(0.15, 0.56), (0.14, 0.30), (0.12, 0.03)],
              [(-0.22, 0.58), (-0.30, 0.31), (-0.26, 0.03)], [(-0.31, 0.58), (-0.38, 0.31), (-0.35, 0.03)]),
    'walk': ([(0.24, 0.56), (0.34, 0.34), (0.31, 0.13)], [(0.15, 0.56), (0.11, 0.30), (0.05, 0.03)],
             [(-0.22, 0.58), (-0.33, 0.30), (-0.40, 0.04)], [(-0.31, 0.58), (-0.30, 0.31), (-0.22, 0.03)]),
    'trot': ([(0.24, 0.56), (0.39, 0.40), (0.35, 0.20)], [(0.15, 0.56), (0.10, 0.30), (0.02, 0.04)],
             [(-0.22, 0.58), (-0.35, 0.33), (-0.44, 0.08)], [(-0.30, 0.58), (-0.22, 0.36), (-0.15, 0.16)]),
    'gallop': ([(0.24, 0.58), (0.44, 0.48), (0.62, 0.40)], [(0.17, 0.58), (0.32, 0.42), (0.24, 0.28)],
               [(-0.22, 0.60), (-0.44, 0.48), (-0.64, 0.42)], [(-0.30, 0.60), (-0.20, 0.36), (-0.08, 0.06)]),
    'pull': ([(0.24, 0.56), (0.36, 0.34), (0.40, 0.10)], [(0.15, 0.56), (0.10, 0.30), (0.02, 0.03)],
             [(-0.22, 0.58), (-0.36, 0.30), (-0.46, 0.03)], [(-0.31, 0.58), (-0.28, 0.32), (-0.20, 0.06)]),
}
HHEAD = {
    'high': dict(neck=[(0.24, 0.72), (0.36, 0.88), (0.44, 1.00)], poll=(0.47, 1.00), muz=[(0.48, 0.99), (0.63, 0.87)],
                 ear=[(0.42, 1.05), (0.43, 1.15), (0.47, 1.06)], eye=(0.50, 1.01), nos=(0.615, 0.895), mouth=(0.60, 0.87),
                 mane=[(0.43, 1.05), (0.36, 0.95), (0.26, 0.82)]),
    'fwd': dict(neck=[(0.24, 0.72), (0.40, 0.85), (0.52, 0.93)], poll=(0.55, 0.93), muz=[(0.56, 0.92), (0.71, 0.82)],
                ear=[(0.50, 0.98), (0.50, 1.08), (0.55, 0.99)], eye=(0.58, 0.945), nos=(0.70, 0.84), mouth=(0.68, 0.81),
                mane=[(0.51, 0.98), (0.40, 0.91), (0.26, 0.83)]),
    'low': dict(neck=[(0.24, 0.72), (0.40, 0.74), (0.50, 0.68)], poll=(0.53, 0.68), muz=[(0.54, 0.66), (0.63, 0.52)],
                ear=[(0.49, 0.72), (0.47, 0.81), (0.53, 0.73)], eye=(0.555, 0.67), nos=(0.625, 0.545), mouth=(0.61, 0.53),
                mane=[(0.49, 0.73), (0.40, 0.80), (0.26, 0.83)]),
}
HTAIL = {
    'hang': ((-0.40, 0.78), (-0.53, 0.80), (-0.55, 0.60), (-0.50, 0.40)),
    'flow': ((-0.40, 0.78), (-0.58, 0.86), (-0.70, 0.80), (-0.82, 0.70)),
    'swish': ((-0.40, 0.78), (-0.56, 0.82), (-0.62, 0.62), (-0.68, 0.48)),
}


def horse(cv, cx, base, u, d=1, col='#8a5a34', shade=None, mane=None, hoof='#2a2420', legs='stand', head='high',
          kind='horse', legk=1.0, tail='hang', bridle='#2a1a10', star=False, socks=None, outline=0.55, shaggy=False):
    """Horse (or mule / pony) in side view; (cx, base) = under the belly at hoof level, u = body length, d = facing."""
    shade = shade if shade is not None else darken(col, 0.42)
    mane = mane if mane is not None else darken(col, 0.62)
    dy = (1.0 - legk) * 0.56

    def Q(a, b):
        return (cx + d * a * u, base - (b - dy) * u)

    def QS(pts):
        return [Q(a, b) for a, b in pts]

    def QL(pts):
        return [(cx + d * a * u, base - b * legk * u) for a, b in pts]
    H = HHEAD[head]
    FN, FF, RN, RF = HLEGS[legs] if isinstance(legs, str) else legs

    def leg(pts, c, hind):
        P = QL(pts)
        cv.shape(taper(P, (0.135 if hind else 0.10) * u, 0.055 * u), c, bevel=0.012, gloss=0.25, shadow=0.15,
                 outline=outline, ow=0.006, sh_off=(0.006, 0.01), sh_blur=0.012)
        hx, hy = P[-1]
        if shaggy:
            D(cv, ell(hx, hy - 0.03 * u, 0.05 * u, 0.045 * u), lighten(mane, 0.15), outline=0.3)
        elif socks is not None:
            D(cv, taper([P[-2], P[-1]], 0.05 * u, 0.06 * u) * band(hy - 0.1 * u, 2), socks)
        cv.shape(ell(hx + d * 0.012 * u, hy - 0.006, 0.042 * u, 0.026 * u), hoof, bevel=0.004, shadow=0.1, outline=outline * 0.8, ow=0.005)
    far = darken(col, 0.38)
    leg(FF, far, False)
    leg(RF, far, True)
    t0, t1, t2, t3 = HTAIL[tail]
    if kind == 'mule':
        tm = taper(bez3(Q(*t0), Q(*t1), Q(*t2), Q(*t3), n=14), 0.035 * u, 0.02 * u)
        tm = union(tm, ell(*Q(*t3), 0.04 * u, 0.06 * u))
    else:
        tm = taper(bez3(Q(*t0), Q(*t1), Q(*t2), Q(*t3), n=16), 0.10 * u, 0.045 * u)
    cv.shape(tm, mane, bevel=0.012, gloss=0.3, shadow=0.25, outline=outline)
    body = union(ell(*Q(0.20, 0.66), 0.22 * u, 0.17 * u), ell(*Q(-0.22, 0.68), 0.21 * u, 0.18 * u), ell(*Q(0.0, 0.64), 0.30 * u, 0.15 * u))
    neck = taper(QS(H['neck']), 0.26 * u, 0.13 * u)
    hw = 1.12 if kind == 'mule' else 1.0
    headm = union(ell(*Q(*H['poll']), 0.09 * u * hw, 0.08 * u * hw), taper(QS(H['muz']), 0.14 * u * hw, 0.10 * u * hw))
    e0, e1, e2 = H['ear']
    if kind == 'mule':
        e1 = (e0[0] + (e1[0] - e0[0]) * 2.2, e0[1] + (e1[1] - e0[1]) * 2.2)
        e2 = (e2[0] + 0.02, e2[1])
    ears = poly(QS([e0, e1, e2]))
    top = base - (1.15 - dy) * u
    coat = vgrad(lighten(col, 0.08), shade, top, base - (0.45 - dy) * u)
    cv.shape(union(body, neck, headm, ears), coat, bevel=0.03, gloss=0.35, shadow=0.35, outline=outline)
    if kind == 'mule':
        cv.shape(taper(QS(H['mane']), 0.035 * u, 0.05 * u), mane, bevel=0.006, gloss=0.2, shadow=0, outline=0.3)
        D(cv, taper(QS([H['muz'][1], ((H['muz'][0][0] + H['muz'][1][0]) / 2, (H['muz'][0][1] + H['muz'][1][1]) / 2)]), 0.10 * u, 0.06 * u),
          lighten(col, 0.35))
    else:
        mw = 0.11 if shaggy else 0.07
        cv.shape(taper(QS(H['mane']), mw * u, (mw + 0.03) * u), mane, bevel=0.01, gloss=0.3, shadow=0.1, outline=0.4)
        if shaggy:
            cv.shape(ell(*Q(H['poll'][0] + 0.03, H['poll'][1] - 0.01), 0.05 * u, 0.04 * u), mane, bevel=0.008, gloss=0.2, shadow=0, outline=0.3)
    for pts in (FN, RN):
        leg(pts, col if pts is FN else lighten(col, 0.02), pts is RN)
    D(cv, ell(*Q(*H['eye']), 0.022 * u), '#140c08', outline=0.3)
    D(cv, ell(*Q(*H['nos']), 0.016 * u), darken(col, 0.6))
    if star:
        D(cv, ell(*Q(H['poll'][0] + 0.06, H['poll'][1] - 0.02), 0.02 * u), '#f4f0e8')
    if bridle:
        px, py = H['poll']
        mx, my = H['mouth']
        D(cv, union(line(QS([(px - 0.02, py + 0.02), (mx, my)]), 0.012 * u * 1.4), line(QS([(px - 0.03, py + 0.03), (px + 0.03, py - 0.08)]), 0.012 * u * 1.4),
                    line(QS([(mx - 0.06, my + 0.04), (mx + 0.02, my + 0.03)]), 0.012 * u * 1.4)), bridle, outline=0.2)
    return dict(Q=Q, back=Q(-0.02, 0.83), withers=Q(0.16, 0.85), mouth=Q(*H['mouth']), chest=Q(0.38, 0.72),
                rump=Q(-0.40, 0.78), poll=Q(*H['poll']), belly=Q(0.0, 0.50))


def camel(cv, cx, base, u, d=1, col='#c89a5c', legs='stand', outline=0.55):
    """Dromedary in side view; u = body length unit, (cx, base) under the belly at foot level."""
    def Q(a, b):
        return (cx + d * a * u, base - b * u)

    def QS(pts):
        return [Q(a, b) for a, b in pts]
    shade = darken(col, 0.4)
    if legs == 'walk':
        FN, FF = [(0.24, 0.66), (0.33, 0.38), (0.36, 0.03)], [(0.16, 0.66), (0.10, 0.36), (0.03, 0.03)]
        RN, RF = [(-0.22, 0.70), (-0.17, 0.40), (-0.13, 0.03)], [(-0.30, 0.70), (-0.35, 0.40), (-0.43, 0.05)]
    else:
        FN, FF = [(0.24, 0.66), (0.27, 0.36), (0.27, 0.03)], [(0.15, 0.66), (0.13, 0.36), (0.10, 0.03)]
        RN, RF = [(-0.22, 0.70), (-0.19, 0.40), (-0.25, 0.03)], [(-0.31, 0.70), (-0.31, 0.40), (-0.36, 0.03)]

    def leg(pts, c, hind):
        P = QS(pts)
        cv.shape(taper(P, (0.11 if hind else 0.08) * u, 0.045 * u), c, bevel=0.01, gloss=0.2, shadow=0.15, outline=outline, ow=0.006,
                 sh_off=(0.006, 0.01), sh_blur=0.012)
        fx, fy = P[-1]
        cv.shape(ell(fx + d * 0.015 * u, fy - 0.01 * u, 0.055 * u, 0.025 * u), darken(c, 0.25), bevel=0.004, shadow=0.1, outline=outline * 0.8)
    far = darken(col, 0.35)
    leg(FF, far, False)
    leg(RF, far, True)
    cv.shape(union(taper(QS([(-0.40, 0.86), (-0.45, 0.74), (-0.45, 0.58)]), 0.035 * u, 0.02 * u), ell(*Q(-0.45, 0.56), 0.025 * u, 0.05 * u)),
             darken(col, 0.3), bevel=0.004, shadow=0.15, outline=outline)
    body = union(ell(*Q(-0.02, 0.80), 0.34 * u, 0.15 * u), ell(*Q(0.22, 0.79), 0.15 * u, 0.14 * u), ell(*Q(-0.25, 0.82), 0.15 * u, 0.14 * u),
                 ell(*Q(-0.05, 0.90), 0.20 * u, 0.18 * u))
    neck = taper(bez3(Q(0.26, 0.86), Q(0.42, 0.72), Q(0.56, 0.80), Q(0.59, 1.04), n=18), 0.17 * u, 0.085 * u)
    headm = union(ell(*Q(0.62, 1.06), 0.075 * u, 0.06 * u), taper(QS([(0.62, 1.06), (0.77, 1.01)]), 0.10 * u, 0.065 * u))
    ear = poly(QS([(0.575, 1.09), (0.58, 1.15), (0.61, 1.10)]))
    coat = vgrad(lighten(col, 0.12), shade, base - 1.12 * u, base - 0.62 * u)
    cv.shape(union(body, neck, headm, ear), coat, bevel=0.03, gloss=0.3, shadow=0.35, outline=outline)
    D(cv, taper(QS([(0.30, 0.72), (0.46, 0.70)]), 0.05 * u, 0.03 * u), darken(col, 0.15))
    for pts in (FN, RN):
        leg(pts, col, pts is RN)
    D(cv, ell(*Q(0.635, 1.08), 0.016 * u), '#140c08', outline=0.3)
    D(cv, line(QS([(0.72, 0.99), (0.77, 0.995)]), 0.01 * u), darken(col, 0.5))
    return dict(Q=Q, hump=Q(-0.05, 1.08), seat=Q(-0.02, 1.02), mouth=Q(0.76, 1.0), neck=Q(0.30, 0.90))


def elephant(cv, cx, base, u, d=1, col='#8c8a8e', outline=0.55):
    """Asian elephant in side view; u = body length unit."""
    def Q(a, b):
        return (cx + d * a * u, base - b * u)

    def QS(pts):
        return [Q(a, b) for a, b in pts]
    far = darken(col, 0.3)
    for a in (0.18, -0.30):
        cv.shape(taper(QS([(a, 0.50), (a, 0.25), (a + 0.01, 0.02)]), 0.15 * u, 0.13 * u), far, bevel=0.02, gloss=0.1, shadow=0.2, outline=outline)
    cv.shape(union(taper(QS([(-0.44, 0.72), (-0.49, 0.56), (-0.48, 0.40)]), 0.03 * u, 0.02 * u), ell(*Q(-0.48, 0.38), 0.025 * u, 0.04 * u)),
             darken(col, 0.3), bevel=0.004, shadow=0.15, outline=outline)
    body = union(ell(*Q(-0.04, 0.60), 0.42 * u, 0.27 * u), ell(*Q(-0.10, 0.74), 0.31 * u, 0.16 * u))
    headm = union(ell(*Q(0.36, 0.70), 0.17 * u, 0.20 * u), ell(*Q(0.38, 0.84), 0.12 * u, 0.10 * u))
    trunk = taper(bez3(Q(0.48, 0.66), Q(0.60, 0.48), Q(0.54, 0.24), Q(0.63, 0.06), n=20), 0.14 * u, 0.05 * u)
    coat = vgrad(lighten(col, 0.1), darken(col, 0.38), base - 0.95 * u, base - 0.35 * u)
    cv.shape(union(body, headm, trunk), coat, bevel=0.035, gloss=0.25, shadow=0.35, outline=outline)
    cv.mul(lines([(Q(0.53 + 0.01 * k, 0.50 - 0.07 * k), Q(0.62 + 0.0 * k, 0.48 - 0.07 * k)) for k in range(5)], 0.004) * trunk, 0.35)
    for a in (0.30, -0.20):
        cv.shape(taper(QS([(a, 0.50), (a, 0.25), (a + 0.01, 0.02)]), 0.16 * u, 0.14 * u), col, bevel=0.02, gloss=0.15, shadow=0.2, outline=outline)
        for k in (-1, 0, 1):
            D(cv, ell(*Q(a + 0.04 * k + 0.01, 0.025), 0.018 * u, 0.012 * u), '#e8e2d4')
    earm = union(ell(*Q(0.25, 0.70), 0.10 * u, 0.15 * u), ell(*Q(0.22, 0.60), 0.07 * u, 0.09 * u))
    cv.shape(earm, darken(col, 0.12), bevel=0.02, gloss=0.15, shadow=0.25, outline=0.45)
    cv.shape(taper(bez(Q(0.46, 0.52), Q(0.55, 0.42), Q(0.64, 0.45), 10), 0.04 * u, 0.014 * u), '#f6f0e0', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.45)
    D(cv, ell(*Q(0.43, 0.76), 0.016 * u), '#140c08', outline=0.3)
    return dict(Q=Q, back=Q(-0.10, 0.90), neck=Q(0.24, 0.86))


def leopard(cv, cx, base, u, d=1, col='#e0a840', belly='#f6e6c0', outline=0.55):
    """Leopard crouched to spring, snarling; (cx, base) under the belly, u = body length unit."""
    def Q(a, b):
        return (cx + d * a * u, base - b * u)

    def QS(pts):
        return [Q(a, b) for a, b in pts]
    far = darken(col, 0.3)
    for pts, w in (([(0.20, 0.26), (0.30, 0.08), (0.40, 0.02)], 0.075), ([(-0.26, 0.26), (-0.14, 0.08), (-0.02, 0.02)], 0.09)):
        cv.shape(taper(QS(pts), w * u, 0.05 * u), far, bevel=0.01, gloss=0.2, shadow=0.15, outline=outline)
    tailm = taper(bez3(Q(-0.36, 0.34), Q(-0.62, 0.34), Q(-0.66, 0.06), Q(-0.84, 0.18), n=18), 0.065 * u, 0.045 * u)
    body = union(ell(*Q(-0.02, 0.28), 0.34 * u, 0.12 * u), ell(*Q(0.24, 0.30), 0.13 * u, 0.14 * u), ell(*Q(-0.26, 0.31), 0.14 * u, 0.13 * u))
    neck = taper(QS([(0.26, 0.34), (0.42, 0.36)]), 0.17 * u, 0.13 * u)
    headm = union(ell(*Q(0.46, 0.37), 0.105 * u, 0.095 * u), ell(*Q(0.555, 0.335), 0.065 * u, 0.055 * u))
    ears = union(ell(*Q(0.40, 0.455), 0.035 * u), ell(*Q(0.47, 0.465), 0.03 * u))
    allm = union(tailm, body, neck, headm, ears)
    coat = vgrad(lighten(col, 0.12), darken(col, 0.3), base - 0.5 * u, base)
    cv.shape(allm, coat, bevel=0.025, gloss=0.3, shadow=0.35, outline=outline)
    cv.over(belly, body * np.clip((YN - (base - 0.24 * u)) / (0.08 * u), 0, 1) * 0.7)
    # rosettes
    rng = cv.rng
    spots = []
    rs = []
    for _ in range(90):
        a = -0.84 + 1.44 * rng.random()
        b = 0.05 + 0.48 * rng.random()
        x, y = Q(a, b)
        px, py = int(round(X0 + x * U)), int(round(y * U))
        if 0 <= px < W and 0 <= py < H and allm[py, px] > 0.8 and y < base - 0.17 * u:
            r = (0.016 + 0.01 * rng.random()) * u / 0.42
            if a > 0.38 or a < -0.40:
                spots.append((x, y, r * 0.55, r * 0.55))
            else:
                rs.append((x, y, r, r * 0.85))
    cv.over('#2a1608', ells(spots) * allm * 0.85)
    rm = sub(ells(rs), ells([(x, y, rx * 0.5, ry * 0.5) for x, y, rx, ry in rs]))
    cv.over('#2a1608', rm * allm * 0.8)
    for pts, w in (([(0.28, 0.26), (0.38, 0.08), (0.50, 0.02)], 0.08), ([(-0.22, 0.27), (-0.08, 0.10), (0.04, 0.02)], 0.10)):
        cv.shape(taper(QS(pts), w * u, 0.055 * u), col, bevel=0.012, gloss=0.25, shadow=0.15, outline=outline)
    # face: snarl
    D(cv, poly(QS([(0.53, 0.30), (0.61, 0.315), (0.60, 0.27), (0.52, 0.27)])), '#3a0e0a', outline=0.4)
    D(cv, poly(QS([(0.55, 0.305), (0.565, 0.27), (0.575, 0.305)])), '#f8f4ec')
    D(cv, ell(*Q(0.495, 0.40), 0.02 * u, 0.014 * u), '#d8e040', outline=0.5)
    D(cv, ell(*Q(0.50, 0.40), 0.008 * u), '#140c08')
    D(cv, ell(*Q(0.61, 0.345), 0.016 * u, 0.012 * u), '#4a2420')
    return dict(Q=Q)


# ====================================================================== MA: Prehistoric to Classical
def sickle(cv, hx, hy, r, d=1, bone='#efe2c0', flint='#5c5852', big=True):
    """Natufian-style curved bone sickle held at (hx, hy): blade arcs forward and up, flint teeth on the inner edge."""
    cx, cy = hx + d * r * 0.95, hy - r * 0.2
    pts = []
    for a in np.linspace(195, 368, 22):
        aa = math.radians(a if d > 0 else 180 - a)
        pts.append((cx + r * math.cos(aa), cy + r * math.sin(aa)))
    thin(cv, line([(hx, hy + r * 0.25), (hx, hy - r * 0.25)], r * 0.32), '#7a4a26', sh=0.15)
    cv.shape(taper(pts, r * 0.34, r * 0.14), bone, bevel=r * 0.1, gloss=0.5, shadow=0.3, outline=0.6)
    teeth = []
    for a in np.linspace(215, 345, 7):
        aa = math.radians(a if d > 0 else 180 - a)
        ri = r * 0.84
        ux, uy = math.cos(aa), math.sin(aa)
        tx, ty = cx + ri * ux, cy + ri * uy
        px, py = -uy, ux
        teeth.append([(tx + px * r * 0.09, ty + py * r * 0.09), (tx - ux * r * 0.2, ty - uy * r * 0.2), (tx - px * r * 0.09, ty - py * r * 0.09)])
    cv.shape(polys(teeth), flint, bevel=0.004, gloss=0.8, shadow=0.1, outline=0.4, ow=0.004)


@reg
def hz_wild_harvesters():
    cv = Canvas(8801)
    sky2(cv, '#6f98c4', '#f8dc9a', '#fff4d8', horizon=0.54, clouds=0.25, sun=(0.86, 0.22, 0.05, '#fff2b8'))
    K.hills(cv, 0.53, '#a89a70', 0.02)
    slope = poly([(XL, 0.50), (0.30, 0.55), (0.70, 0.61), (XR, 0.63), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.over(vgrad('#dcb456', '#8a6020', 0.50, 1.0), slope)
    wheat_field(cv, 0.58, 0.84, 150, 0.08, '#e6c058', ear=0.013, w=0.004)
    skin, hide, woven = '#ae7246', '#86542e', '#c8a46a'
    # second forager, farther off on the right, bent to cut low
    P2, T2 = pz(0.84, 0.80, 0.40, -1, h=(0.30, 0.64), n=(0.20, 0.60), p=(0.0, 0.44),
                l1=[(0.04, 0.22), (0.06, 0.0)], l2=[(-0.06, 0.22), (-0.06, 0.0)],
                a1=[(0.30, 0.42), (0.38, 0.26)], a2=[(0.26, 0.44), (0.30, 0.30)])

    def mid2():
        cv.shape(union(ell(P2['h'][0], P2['h'][1] - 0.012, 0.03, 0.022), ell(P2['h'][0] + 0.02, P2['h'][1], 0.018, 0.03)), '#2a1a10', bevel=0.008,
                 shadow=0, outline=0.4)
    fig(cv, P2, 0.40, woven, legc=skin, skin=skin, feet='#5a3a20', mid=mid2, bk=0.3)
    sickle(cv, P2['a1'][1][0], P2['a1'][1][1], 0.035, d=-1)
    # the stalks gathered in the main forager's far hand
    gx, gy = 0.585, 0.545
    st, er = [], []
    for i in range(7):
        bx = gx - 0.05 + i * 0.016
        tx, ty = gx - 0.045 + i * 0.015, 0.395 + 0.012 * abs(i - 3)
        st.append(((bx, 0.88), (gx + (i - 3) * 0.003, gy), (tx, ty)))
        er.append((tx, ty - 0.012, 0.007, 0.02))
    cv.shape(lines(st, 0.005), '#c89a3a', bevel=0, shadow=0.1, outline=0.3, ow=0.004)
    cv.shape(ells(er), '#f0c860', bevel=0.006, gloss=0.5, shadow=0.15, outline=0.4, ow=0.004)
    cv.over('#fbe6a0', lines([((x, y - 0.03), (x + 0.006, y - 0.07)) for (x, y, a, b) in er], 0.003) * 0.8)
    # the main forager, sickle raised against the sky
    P, T = pz(0.40, 0.90, 0.66, 1, h=(0.07, 0.90), n=(0.03, 0.78), p=(-0.02, 0.44),
              l1=[(0.07, 0.22), (0.10, 0.0)], l2=[(-0.08, 0.22), (-0.10, 0.0)],
              a1=[(0.16, 0.86), (0.28, 0.99)], a2=[(0.16, 0.62), (0.28, 0.54)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx - 0.01, hy - 0.025, 0.05, 0.035) * band(0, hy - 0.01), ell(hx - 0.045, hy + 0.01, 0.025, 0.05)), '#2a1a10',
                 bevel=0.01, shadow=0, outline=0.4)
        D(cv, line([(hx + 0.035, hy - 0.03), (hx - 0.045, hy - 0.035)], 0.012), '#c84a2a', outline=0.3)
        # hide tunic hem with a ragged fringe and a woven belt
        hem = poly([(0.335, 0.555), (0.445, 0.555), (0.465, 0.70), (0.45, 0.68), (0.435, 0.715), (0.415, 0.69), (0.395, 0.72), (0.375, 0.69),
                    (0.355, 0.715), (0.34, 0.685), (0.32, 0.70)])
        cv.shape(hem, hide, bevel=0.012, gloss=0.15, shadow=0.2, outline=0.45)
        D(cv, line([(0.335, 0.56), (0.45, 0.555)], 0.016), woven, outline=0.3)
    fig(cv, P, 0.66, hide, legc=skin, armc=skin, skin=skin, feet='#5a3a20', mid=mid)
    hx, hy = P['a1'][1]
    sickle(cv, hx, hy, 0.085, d=1)
    hand(cv, hx, hy, 0.025, skin)
    # front stalks, then a stone mortar with its pestle in the foreground
    wheat_field(cv, 0.84, 1.03, 60, 0.17, '#f0c858', ear=0.022, w=0.006)
    cv.mul(blur(ell(0.17, 0.92, 0.10, 0.02), 0.012), 0.4)
    mort = union(poly([(0.075, 0.80), (0.265, 0.80), (0.245, 0.885), (0.21, 0.925), (0.13, 0.925), (0.095, 0.885)]), ell(0.17, 0.80, 0.095, 0.03))
    cv.shape(mort, vgrad('#a8a296', '#6a665c', 0.78, 0.93), bevel=0.02, gloss=0.2, shadow=0.35)
    D(cv, ell(0.17, 0.80, 0.072, 0.02), '#3e3a32', depth=-1)
    D(cv, ells([(0.15, 0.80, 0.02, 0.008), (0.18, 0.805, 0.025, 0.008)]), '#e8c060')
    cv.shape(line([(0.19, 0.80), (0.26, 0.66)], 0.028), '#8a8478', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.5)
    return fin(cv, 'jade')


@reg
def hz_trailblazer():
    cv = Canvas(8802)
    rng = cv.rng
    cv.fill(vgrad('#4e7e44', '#c6dca2', 0.0, 0.62))
    for x in (0.12, 0.34, 0.50):
        cv.add('#fff6c8', blur(poly([(x - 0.02, -0.05), (x + 0.03, -0.05), (x + 0.17, 0.70), (x + 0.07, 0.70)]), 0.02) * 0.2)
    for _ in range(int(16 * (XMAX - XMIN))):
        x = randx(rng)
        w = 0.01 + 0.018 * rng.random()
        cv.over(mix('#5a6e4a', '#a6b88e', 0.3 + 0.5 * rng.random()), rect(x - w / 2, -0.05, x + w / 2, 0.62) * 0.75)
    for x, w in ((0.07, 0.05), (0.27, 0.032), (0.48, 0.04)):
        cv.shape(rect(x - w / 2, -0.05, x + w / 2, 0.64), '#4a3a28', bevel=0.012, shadow=0.2, gloss=0.1, outline=0.4)
    can = ells([(x, 0.02 + 0.06 * rng.random(), 0.12, 0.08) for x in np.arange(XMIN - 0.05, XMAX + 0.1, 0.11)])
    cv.shape(can, vgrad('#2a5a26', '#3e7a34', 0.0, 0.14), bevel=0.03, gloss=0.1, shadow=0.3, outline=0.3)
    ground(cv, 0.60, '#4a5a26', tex=0.35)
    left = bez((0.18, 1.06), (0.46, 0.80), (0.47, 0.60), 14)
    right = bez((0.50, 0.60), (0.58, 0.80), (0.70, 1.06), 14)
    trail = poly(left + right)
    cv.over(vgrad('#b8a070', '#d8c08c', 0.6, 1.0), trail * 0.9)
    for (x, y, s) in ((0.10, 0.80, 0.07), (0.16, 0.95, 0.09), (0.60, 0.70, 0.05)):
        fr = lines([((x, y), (x + s * math.cos(a), y - s * math.sin(a))) for a in np.linspace(0.3, 2.8, 7)], 0.01)
        cv.shape(fr, '#5a9a3a', bevel=0.003, shadow=0.15, outline=0.3, ow=0.004)
    # the marked tree
    trunk = poly([(0.665, -0.05), (0.905, -0.05), (0.90, 0.86), (0.96, 0.96), (0.62, 0.96), (0.67, 0.86)])
    cv.shape(trunk, hgrad('#7a5838', '#3e2a1a', 0.66, 0.92), bevel=0.04, gloss=0.15, shadow=0.35)
    cv.mul(lines([((x + 0.01 * math.sin(k), -0.05), (x, 0.92)) for k, x in enumerate(np.arange(0.70, 0.90, 0.03))], 0.006) * trunk, 0.35)
    blaze = rrect(0.672, 0.35, 0.765, 0.55, 0.025)
    cv.glow(blaze, '#fff2c0', 0.03, 0.5)
    cv.shape(blaze, vgrad('#fbf0cc', '#e6cc90', 0.35, 0.55), bevel=0.012, depth=-0.8, gloss=0.3, shadow=0, outline=0.45)
    D(cv, lines([((0.69, 0.37 + k * 0.035), (0.75, 0.375 + k * 0.035)) for k in range(5)], 0.004), '#d0b070')
    chips = polys([[(x - 0.012, y - 0.006), (x + 0.012, y - 0.01), (x + 0.012, y + 0.006), (x - 0.012, y + 0.008)]
                   for (x, y) in ((0.61, 0.33), (0.58, 0.40), (0.63, 0.27), (0.60, 0.45))])
    cv.shape(chips, '#f4e4b4', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.4, ow=0.004)
    # the trailblazer: spear in the far hand, bundle on his back, stone axe striking the blaze
    skin = '#a86e44'
    thin(cv, line([(0.255, 0.07), (0.27, 0.95)], 0.016), '#8a6038', sh=0.25)
    cv.shape(poly([(0.24, 0.08), (0.254, 0.0), (0.27, 0.08), (0.255, 0.11)]), '#7a7670', bevel=0.008, gloss=0.6, shadow=0.15)
    P, T = pz(0.37, 0.94, 0.70, 1, h=(0.05, 0.90), n=(0.02, 0.78), p=(-0.02, 0.44),
              l1=[(0.12, 0.23), (0.18, 0.0)], l2=[(-0.08, 0.22), (-0.15, 0.0)],
              a1=[(0.18, 0.72), (0.30, 0.66)], a2=[(-0.10, 0.62), (-0.155, 0.50)])

    def before():
        roll = rot(rrect(0.24, 0.36, 0.40, 0.44, 0.04), 60, 0.32, 0.40)
        cv.shape(roll, '#9a7448', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.5)
        D(cv, rot(lines([((0.29, 0.355), (0.29, 0.445)), ((0.35, 0.355), (0.35, 0.445))], 0.008), 60, 0.32, 0.40), '#4a3020', outline=0.2)

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx - 0.01, hy - 0.03, 0.055, 0.035), ell(hx - 0.04, hy, 0.03, 0.045)), '#2a1a10', bevel=0.012, shadow=0, outline=0.4)
        lc = poly([(0.315, 0.585), (0.42, 0.585), (0.44, 0.70), (0.40, 0.68), (0.37, 0.72), (0.34, 0.68), (0.30, 0.70)])
        cv.shape(lc, '#6a4428', bevel=0.012, gloss=0.15, shadow=0.2, outline=0.45)
    fig(cv, P, 0.70, skin, legc=skin, skin=skin, feet='#4a3020', mid=mid, before=before)
    hx, hy = P['a1'][1]
    thin(cv, line([(hx - 0.035, hy + 0.03), (hx + 0.07, hy - 0.05)], 0.018), '#7a5230', sh=0.25)
    ax, ay = hx + 0.075, hy - 0.055
    am = rot(poly([(ax - 0.015, ay - 0.05), (ax + 0.03, ay - 0.035), (ax + 0.035, ay + 0.035), (ax - 0.015, ay + 0.05), (ax - 0.025, ay)]), 35, ax, ay)
    cv.shape(am, '#8a8880', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.55)
    D(cv, rot(lines([((ax - 0.02, ay - 0.012), (ax + 0.01, ay - 0.012)), ((ax - 0.02, ay + 0.012), (ax + 0.01, ay + 0.012))], 0.007), 35, ax, ay),
      '#c8a060')
    hand(cv, hx, hy, 0.025, skin)
    return fin(cv, 'jade')


@reg
def hz_medjay():
    cv = Canvas(8803)
    sky2(cv, '#2456a8', '#a8d0e8', horizon=0.62, clouds=0.12)
    cliff = poly([(0.20, 1.06), (0.23, 0.54), (0.19, 0.42), (0.27, 0.26), (0.25, 0.12), (0.34, -0.05), (XR, -0.05), (XR, 1.06)], soft=1.2)
    cv.shape(cliff, vgrad('#dca85c', '#9a6832', 0.0, 0.9), bevel=0.03, gloss=0.1, shadow=0.3)
    cv.mul(lines([((0.2, y), (XR, y + 0.03)) for y in np.arange(0.06, 0.8, 0.085)], 0.006) * cliff, 0.22)
    cv.mul(polys([[(0.80, -0.05), (0.96, -0.05), (0.93, 0.78), (0.83, 0.80)], [(0.27, 0.26), (0.36, 0.30), (0.33, 0.62), (0.23, 0.54)]]) * cliff, 0.42)
    for (x0, y0, x1, y1) in ((0.40, 0.10, 0.47, 0.21), (0.60, 0.20, 0.69, 0.33), (0.86, 0.36, 0.91, 0.47)):
        cv.shape(rect(x0, y0, x1, y1), '#1e120a', bevel=0.012, depth=-1.2, shadow=0, gloss=0, outline=0.4)
        D(cv, rect(x0 - 0.012, y0 - 0.022, x1 + 0.012, y0), '#e8bc78', outline=0.3)
    ground(cv, 0.82, '#d6ac68', tex=0.3)
    for (x, y, r) in ((0.10, 0.88, 0.06), (0.86, 0.90, 0.05), (0.20, 0.97, 0.04), (0.74, 0.97, 0.035)):
        cv.shape(ell(x, y, r, r * 0.6), '#a8804c', bevel=0.02, gloss=0.2, shadow=0.35)
    skin, linen, leather = '#5a3220', '#f6f2e6', '#8a3a1c'
    # bow held at the side in the far hand (behind the figure)
    bow = taper(bez((0.655, 0.25), (0.765, 0.56), (0.655, 0.87), 20), 0.022, 0.022)
    thin(cv, line([(0.655, 0.25), (0.655, 0.87)], 0.004), '#efe6cc', sh=0, ol=0.2)
    cv.shape(bow, '#4a2a12', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.55)
    for y in (0.25, 0.87):
        D(cv, ell(0.655, y, 0.01), '#c89040')
    P, T = pz(0.50, 0.93, 0.74, -1, h=(0.02, 0.90), n=(0.0, 0.78), p=(0.0, 0.44),
              l1=[(0.05, 0.22), (0.08, 0.0)], l2=[(-0.05, 0.22), (-0.08, 0.0)],
              a1=[(0.12, 0.62), (0.22, 0.52)], a2=[(-0.15, 0.62), (-0.265, 0.50)])

    def mid():
        hx, hy = P['h']
        cv.shape(ell(hx, hy - 0.012, 0.056, 0.05) * band(0, hy - 0.005), '#1a100a', bevel=0.01, shadow=0, outline=0.4)
        D(cv, line([(hx - 0.055, hy - 0.016), (hx + 0.055, hy - 0.02)], 0.012), linen, outline=0.3)
        cv.shape(rot(ell(hx + 0.05, hy - 0.075, 0.012, 0.045), -20, hx + 0.05, hy - 0.075), '#f4f0e4', bevel=0.006, shadow=0, outline=0.4)
        kilt = poly([(0.435, 0.565), (0.565, 0.565), (0.595, 0.775), (0.405, 0.775)])
        cv.shape(kilt, linen, bevel=0.016, gloss=0.3, shadow=0.25, outline=0.5)
        D(cv, poly([(0.47, 0.58), (0.51, 0.58), (0.52, 0.77), (0.44, 0.77)]), '#e6e0d0')
        cv.mul(lines([((0.43 + 0.028 * k, 0.60), (0.415 + 0.034 * k, 0.77)) for k in range(6)], 0.004) * kilt, 0.25)
        D(cv, rect(0.43, 0.555, 0.57, 0.58), leather, outline=0.3)
        D(cv, line([(0.455, 0.385), (0.55, 0.555)], 0.02), leather, outline=0.35)
        # the long staff, gripped by the near hand
        thin(cv, line([(0.335, 0.08), (0.345, 0.93)], 0.016), '#8a6a3a', sh=0.25)
        D(cv, ell(0.336, 0.08, 0.014), '#c89040', outline=0.3)
    fig(cv, P, 0.74, skin, legc=skin, skin=skin, feet='#6a4a2a', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_tomb_robbers():
    cv = Canvas(8804)
    cv.fill('#120a06')
    bx0, by0, bx1, by1 = 0.50, 0.22, 0.86, 0.68
    floor = poly([(XL, 1.06), (XR, 1.06), (bx1, by1), (bx0, by1)])
    lwall = poly([(XL, -0.06), (bx0, by0), (bx0, by1), (XL, 1.06)])
    rwall = poly([(XR, -0.06), (bx1, by0), (bx1, by1), (XR, 1.06)])
    ceil = poly([(XL, -0.06), (XR, -0.06), (bx1, by0), (bx0, by0)])
    cv.over(vgrad('#3a2818', '#5e4228', by1, 1.0), floor)
    cv.over(hgrad('#24180e', '#4a3422', 0.0, bx0), lwall)
    cv.over(hgrad('#5e4632', '#3a2a1c', bx1, 1.0), rwall)
    cv.over('#20160e', ceil)
    back = rect(bx0, by0, bx1, by1)
    cv.over('#5a4432', back)
    vp = (0.68, 0.45)
    cs = []
    for t in (0.25, 0.5, 0.75):
        yl = by0 + (by1 - by0) * t
        cs.append(((XL, vp[1] + (yl - vp[1]) * 3.2), (bx0, yl)))
        cs.append(((XR, vp[1] + (yl - vp[1]) * 3.2), (bx1, yl)))
    cv.mul(lines(cs, 0.005) * union(lwall, rwall), 0.4)
    cv.mul(lines([((bx0, y), (bx1, y)) for y in np.arange(by0 + 0.09, by1, 0.09)], 0.005) * back, 0.35)
    texture(cv, 0.25, 8)
    # the sealed doorway, broken open
    blk = rect(0.58, 0.31, 0.78, by1)
    cv.shape(blk, '#8a7456', bevel=0.012, gloss=0.1, shadow=0.3, outline=0.4)
    for (x, y) in ((0.61, 0.35), (0.75, 0.36), (0.75, 0.60)):
        D(cv, ell(x, y, 0.016, 0.011), '#5a4630', depth=-1)
    hole = poly([(0.615, 0.43), (0.65, 0.37), (0.71, 0.385), (0.745, 0.47), (0.735, by1), (0.62, by1), (0.60, 0.52)])
    cv.shape(hole, '#0a0604', bevel=0.012, depth=-1.2, shadow=0, gloss=0, outline=0.5)
    cv.add('#f0b040', ells([(0.66, 0.64, 0.02, 0.01), (0.69, 0.655, 0.015, 0.008), (0.705, 0.62, 0.01, 0.012)]) * 0.6)
    rub = polys([[(0.55, 0.74), (0.60, 0.72), (0.62, 0.76), (0.56, 0.78)], [(0.74, 0.73), (0.80, 0.72), (0.81, 0.77), (0.75, 0.78)],
                 [(0.65, 0.75), (0.69, 0.745), (0.70, 0.77), (0.66, 0.775)]])
    cv.shape(rub, '#8a7456', bevel=0.01, gloss=0.1, shadow=0.35, outline=0.4)
    # the oil lamp on the floor
    lightpool(cv, 0.86, 0.72, 0.7, '#ff9a3a', 0.5)
    cv.shape(union(ell(0.86, 0.865, 0.06, 0.025), poly([(0.86, 0.85), (0.93, 0.845), (0.935, 0.86), (0.88, 0.875)])), '#a8603a', bevel=0.012,
             gloss=0.3, shadow=0.35, outline=0.5)
    K.flame(cv, 0.93, 0.845, 0.075)
    skin, kilt = '#3e2616', '#9a8a68'
    gold = '#f2c444'

    def robber(cx, sgn, reach):
        P, T = pz(cx, 0.93, 0.62, -1, h=(0.04, 0.90), n=(0.0, 0.78), p=(-0.02, 0.44),
                  l1=[(0.10, 0.22), (0.17, 0.0)], l2=[(-0.08, 0.22), (-0.17, 0.02)],
                  a1=[(reach * 0.55, 0.60), (reach, 0.52)], a2=[(reach * 0.5, 0.61), (reach * 0.95, 0.53)])

        def mid():
            hx, hy = P['h']
            cv.shape(ell(hx, hy - 0.012, 0.048, 0.042) * band(0, hy - 0.004), '#120a06', bevel=0.008, shadow=0, outline=0.4)
            k = poly([(P['p'][0] - 0.055, P['p'][1] - 0.04), (P['p'][0] + 0.055, P['p'][1] - 0.04), (P['p'][0] + 0.07, P['p'][1] + 0.10),
                      (P['p'][0] - 0.07, P['p'][1] + 0.10)])
            cv.shape(k, kilt, bevel=0.012, gloss=0.2, shadow=0.2, outline=0.45)
        fig(cv, P, 0.62, skin, legc=skin, skin=skin, feet=None, mid=mid, bk=0.2)
        return P['a1'][1]
    h1 = robber(0.20, 1, -0.18)
    h2 = robber(0.66, 1, 0.18)
    # carrying poles and the gilded chest between the two men
    for dy_ in (0.0, 0.012):
        thin(cv, line([(0.26, 0.60 + dy_), (0.60, 0.60 + dy_)], 0.014), '#6a4422', sh=0.3)
    chest = rect(0.34, 0.47, 0.52, 0.595)
    cv.glow(chest, '#ffb040', 0.04, 0.4)
    cv.shape(chest, vgrad('#ffe27a', '#b07a1c', 0.47, 0.6), bevel=0.014, gloss=0.8, shadow=0.4, outline=0.55)
    lid = poly([(0.33, 0.475), (0.53, 0.475), (0.515, 0.435), (0.355, 0.435)])
    cv.shape(lid, vgrad('#fff0a0', '#c89028', 0.43, 0.48), bevel=0.01, gloss=0.8, shadow=0.2, outline=0.5)
    D(cv, rect(0.355, 0.495, 0.505, 0.575), '#d89a2c', depth=-0.8)
    D(cv, ell(0.43, 0.535, 0.02), '#2a5ab0', gloss=0.8)
    for (x, y) in (h1, h2):
        hand(cv, x, y, 0.026, skin)
    return fin(cv, 'jade')


@reg
def hz_elephant_archers():
    cv = Canvas(8805)
    sky2(cv, '#b8865a', '#f6dca4', '#fbe8c0', horizon=0.76, clouds=0.3)
    for x in (0.06, 0.90, 0.32, 0.70):
        K.puff(cv, x, 0.74, 0.08, n=4, col='#e8cc98', drift=(0.04, -0.02), a=0.55)
    ground(cv, 0.77, '#c09a5c', tex=0.25)
    grey = '#8e8a8c'
    cv.mul(blur(ell(0.50, 0.92, 0.36, 0.03), 0.015), 0.4)
    E = elephant(cv, 0.53, 0.925, 0.62, d=-1, col=grey)
    Q = E['Q']
    # caparison: red cloth with a saffron border and bronze bells
    capm = poly([Q(0.20, 0.86), Q(-0.32, 0.86), Q(-0.36, 0.52), Q(0.18, 0.50)]) * union(ell(*Q(-0.04, 0.60), 0.43 * 0.62, 0.28 * 0.62),
                                                                                    ell(*Q(-0.10, 0.74), 0.32 * 0.62, 0.17 * 0.62))
    cv.shape(capm, '#b42a1e', bevel=0.012, gloss=0.25, shadow=0.15, outline=0.45)
    bd = sub(capm, shift(capm, 0, -0.022))
    D(cv, bd, '#f2a830', gloss=0.5)
    D(cv, ells([(Q(a, 0.70)[0], Q(a, 0.70)[1], 0.012, 0.012) for a in np.arange(-0.28, 0.16, 0.08)]) * capm, '#f2c040', gloss=0.6)
    bells = [(Q(a, 0.50)[0], Q(a, 0.50)[1] + 0.012) for a in np.arange(-0.30, 0.18, 0.08)]
    cv.shape(ells([(x, y, 0.012, 0.016) for x, y in bells]), '#d8a040', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.45, ow=0.004)
    # platform rail on the back with three archers drawing their bows
    rail = union(line([Q(0.12, 0.98), Q(-0.32, 0.98)], 0.014), lines([(Q(a, 0.88), Q(a, 0.98)) for a in (0.12, -0.02, -0.17, -0.32)], 0.012))
    for i, a in enumerate((0.08, -0.08, -0.24)):
        bx, by = Q(a, 1.01)
        s = 0.21
        cv.shape(union(ell(bx, by - s * 0.42, s * 0.11, s * 0.12), torso_m((bx, by - s * 0.30), (bx + 0.004, by), s * 0.24, s * 0.2)),
                 ['#e8e0c8', '#3a6aa8', '#e8b030'][i], bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
        cv.shape(ell(bx, by - s * 0.44, s * 0.08, s * 0.085), '#a8683c', bevel=0.006, shadow=0, outline=0.4)
        cv.shape(ell(bx, by - s * 0.50, s * 0.10, s * 0.06) * band(0, by - s * 0.47), '#f4f0e4', bevel=0.004, shadow=0, outline=0.4)
        fx = bx - 0.075
        cv.shape(taper(bez((fx + 0.012, by - s * 0.80), (fx - 0.03, by - s * 0.30), (fx + 0.012, by + s * 0.20), 12), 0.008, 0.008), '#4a2a12',
                 bevel=0.003, gloss=0.4, shadow=0.15, outline=0.5, ow=0.004)
        thin(cv, lines([((fx + 0.012, by - s * 0.80), (bx + 0.005, by - s * 0.32)), ((fx + 0.012, by + s * 0.20), (bx + 0.005, by - s * 0.32))], 0.003),
             '#f0e8d0', sh=0, ol=0.15)
        limb(cv, [(bx, by - s * 0.30), (fx - 0.005, by - s * 0.30)], 0.014, '#a8683c', ol=0.45)
    cv.shape(rail, '#6a3a1a', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    # mahout on the neck with a goad
    mx, my = Q(0.24, 0.92)
    cv.shape(union(ell(mx, my - 0.105, 0.028, 0.03), torso_m((mx, my - 0.075), (mx + 0.01, my), 0.05, 0.045)), '#a8683c', bevel=0.008, gloss=0.2,
             shadow=0.2, outline=0.5)
    cv.shape(ell(mx, my - 0.125, 0.034, 0.022) * band(0, my - 0.115), '#f2a830', bevel=0.006, shadow=0, outline=0.4)
    thin(cv, line([(mx - 0.01, my - 0.05), (mx - 0.10, my - 0.10)], 0.009), '#4a3020')
    cv.shape(taper(bez((mx - 0.10, my - 0.10), (mx - 0.125, my - 0.13), (mx - 0.105, my - 0.135), 6), 0.008, 0.005), '#c8c4bc', bevel=0.002,
             shadow=0, outline=0.4)
    return fin(cv, 'jade')


@reg
def hz_covered_ram():
    cv = Canvas(8806)
    sky2(cv, '#7a9cc4', '#f2dcae', horizon=0.80, clouds=0.25)
    ground(cv, 0.80, '#b08850', tex=0.25)
    # mud-brick city wall with stepped merlons
    wallm = rect(XL, 0.20, 0.30, 0.88)
    cv.shape(wallm, hgrad('#c88450', '#9a5a30', 0.0, 0.3), bevel=0.02, gloss=0.1, shadow=0.4)
    mer = polys([[(x, 0.205), (x, 0.17), (x + 0.015, 0.17), (x + 0.015, 0.14), (x + 0.045, 0.14), (x + 0.045, 0.17), (x + 0.06, 0.17), (x + 0.06, 0.205)]
                 for x in np.arange(XL, 0.29, 0.085)])
    cv.shape(mer, '#c08048', bevel=0.01, gloss=0.1, shadow=0.3)
    br = []
    for j, y in enumerate(np.arange(0.24, 0.88, 0.04)):
        br.append(((XL, y), (0.30, y)))
        for x in np.arange(XL + (j % 2) * 0.035, 0.30, 0.07):
            br.append(((x, y), (x, y + 0.04)))
    cv.mul(lines(br, 0.004) * wallm, 0.3)
    cr = lines([((0.30, 0.62), (0.24, 0.55), (0.21, 0.48)), ((0.30, 0.62), (0.22, 0.66), (0.17, 0.72)), ((0.30, 0.62), (0.25, 0.60))], 0.008)
    cv.mul(cr * wallm, 0.7)
    cv.shape(polys([[(0.30, 0.72), (0.34, 0.71), (0.345, 0.745), (0.31, 0.75)], [(0.33, 0.80), (0.37, 0.79), (0.375, 0.82), (0.335, 0.825)]]),
             '#b87444', bevel=0.006, gloss=0.1, shadow=0.35, outline=0.45)
    # the ram: beam with an iron blade striking the wall
    thin(cv, line([(0.44, 0.645), (0.31, 0.62)], 0.05), '#6a4426', sh=0.35)
    cv.shape(poly([(0.335, 0.59), (0.29, 0.62), (0.335, 0.65)]), '#5a5e66', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.55)
    D(cv, lines([((0.36, 0.60), (0.355, 0.645)), ((0.40, 0.61), (0.395, 0.655))], 0.008), '#3a3a40')
    # engine body: hide-covered frame with an arched roof
    hull = union(rect(0.39, 0.54, 0.93, 0.82), ell(0.66, 0.545, 0.27, 0.075) * band(0, 0.546))
    cv.shape(hull, vgrad('#b88a52', '#7a5430', 0.47, 0.82), bevel=0.02, gloss=0.15, shadow=0.4)
    wv = union(lines([((x, 0.47), (x + 0.05, 0.82)) for x in np.arange(0.36, 0.95, 0.05)], 0.005),
               lines([((x + 0.05, 0.47), (x, 0.82)) for x in np.arange(0.36, 0.95, 0.05)], 0.005))
    cv.mul(wv * hull, 0.22)
    D(cv, rects([(0.39, 0.70, 0.93, 0.715), (0.39, 0.60, 0.93, 0.612)]) * hull, '#5a3a1e')
    # front turret with an archer
    tur = union(rect(0.39, 0.30, 0.53, 0.56), ell(0.46, 0.305, 0.07, 0.045) * band(0, 0.31))
    cv.shape(tur, vgrad('#c89a60', '#8a6034', 0.26, 0.56), bevel=0.02, gloss=0.2, shadow=0.35)
    cv.mul(wv * tur, 0.22)
    win = rect(0.405, 0.36, 0.455, 0.40)
    cv.shape(win, '#1e140c', bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.4)
    cv.shape(ell(0.43, 0.355, 0.022, 0.025), '#a06a40', bevel=0.008, shadow=0.15, outline=0.45)
    cv.shape(ell(0.43, 0.338, 0.026, 0.016) * band(0, 0.345), '#7a7a80', bevel=0.006, gloss=0.6, shadow=0, outline=0.45)
    cv.shape(taper(bez((0.385, 0.29), (0.35, 0.37), (0.385, 0.45), 10), 0.009, 0.009), '#4a2a12', bevel=0.003, gloss=0.4, shadow=0.15, outline=0.5)
    thin(cv, line([(0.385, 0.29), (0.385, 0.45)], 0.003), '#f0e8d0', sh=0, ol=0.1)
    # six wheels, three on the near side
    for x in (0.47, 0.66, 0.85):
        wheel(cv, x, 0.83, 0.07, col='#5a3a1e', spokes=6, hub='#3a2410')
    return fin(cv, 'jade')


@reg
def hz_dromedarius():
    cv = Canvas(8807)
    sky2(cv, '#86b6e0', '#f8ecc8', horizon=0.66, clouds=0.12, sun=(0.18, 0.12, 0.05, '#fffbe8'))
    # fort wall and tower behind the dunes
    cv.shape(rect(0.52, 0.52, XR, 0.68), '#d8bc8c', bevel=0.01, gloss=0.1, shadow=0.25, outline=0.4)
    cv.shape(rects([(x, 0.495, x + 0.03, 0.525) for x in np.arange(0.53, XR, 0.055)]), '#d8bc8c', bevel=0.006, shadow=0.2, outline=0.35)
    cv.shape(rect(0.80, 0.40, 0.92, 0.68), '#e0c696', bevel=0.012, gloss=0.1, shadow=0.25, outline=0.4)
    cv.shape(rects([(x, 0.375, x + 0.025, 0.405) for x in (0.80, 0.847, 0.895)]), '#e0c696', bevel=0.006, shadow=0.2, outline=0.35)
    D(cv, rect(0.845, 0.46, 0.875, 0.50), '#3a2a1a', depth=-1)
    K.hills(cv, 0.64, '#e8c48c', 0.03)
    K.hills(cv, 0.76, '#dcb070', 0.035)
    ground(cv, 0.88, '#d4a462', tex=0.2)
    cv.mul(blur(ell(0.50, 0.93, 0.26, 0.025), 0.015), 0.4)
    C = camel(cv, 0.53, 0.94, 0.50, d=-1, col='#c89658', legs='walk')
    sx, sy = C['seat']
    # saddle cloth
    cv.shape(poly([(sx - 0.10, sy - 0.02), (sx + 0.10, sy - 0.02), (sx + 0.09, sy + 0.10), (sx - 0.09, sy + 0.10)]), '#a8281e', bevel=0.012, gloss=0.25,
             shadow=0.2, outline=0.45)
    D(cv, rect(sx - 0.09, sy + 0.08, sx + 0.09, sy + 0.095), '#e8c050')
    # the rider: mail shirt, helmet, long lance
    mail = '#8a9098'
    P, T = pz(sx + 0.005, sy + 0.12, 0.40, -1, h=(0.03, 0.92), n=(0.0, 0.80), p=(0.0, 0.44),
              l1=[(0.16, 0.30), (0.12, 0.02)], a1=[(0.14, 0.60), (0.26, 0.66)], a2=[(-0.12, 0.62), (-0.08, 0.50)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.012, 0.036, 0.032) * band(0, hy - 0.004), poly([(hx + 0.03, hy - 0.01), (hx + 0.045, hy + 0.03), (hx + 0.025, hy + 0.03)])),
                 '#a0a8b0', bevel=0.008, gloss=0.7, shadow=0, outline=0.45)
        D(cv, line([(hx - 0.01, hy - 0.044), (hx + 0.012, hy - 0.048)], 0.012), '#b82a1e', outline=0.3)
        cv.shape(poly([(P['p'][0] - 0.04, P['p'][1] - 0.02), (P['p'][0] + 0.04, P['p'][1] - 0.02), (P['p'][0] + 0.05, P['p'][1] + 0.05),
                       (P['p'][0] - 0.05, P['p'][1] + 0.05)]), '#b02a1e', bevel=0.008, gloss=0.2, shadow=0.15, outline=0.45)
    lx, ly = P['a1'][1]
    thin(cv, line([(lx + 0.10, ly + 0.10), (0.08, 0.06)], 0.012), '#7a5a34', sh=0.25)
    cv.shape(poly([(0.075, 0.03), (0.098, 0.095), (0.075, 0.105), (0.06, 0.07)]), '#c8ccd2', bevel=0.006, gloss=0.8, shadow=0.15, outline=0.45)
    fig(cv, P, 0.40, mail, legc='#6a5a48', armc=mail, skin='#c88a5a', feet='#3a2a1a', mid=mid)
    torso = torso_m(P['n'], P['p'], 0.08, 0.064)
    cv.mul(np.clip((noise(cv.rng, 70, 1) - 0.5) * 3, 0, 1) * torso, 0.3)
    return fin(cv, 'jade')


@reg
def hz_horse_transport():
    cv = Canvas(8808)
    sky2(cv, '#4a92dc', '#e6f2f8', horizon=0.54, clouds=0.3)
    K.sea(cv, '#2a7ab8', 0.54, waves=0.5)
    beach = poly([(XL, 0.66), (0.04, 0.68), (0.20, 0.76), (0.34, 0.90), (0.40, 1.06), (XL, 1.06)], soft=1.5)
    cv.over(vgrad('#f0dca8', '#c8a870', 0.66, 1.0), beach)
    cv.add('#ffffff', blur(sub(beach, shift(beach, -0.012, 0.01)), 0.006) * 0.7)
    hullc = '#6a4428'
    # mast and square sail
    cv.shape(rect(0.648, 0.08, 0.662, 0.60), '#4a3020', bevel=0.004, shadow=0.2)
    sail = poly([(0.49, 0.12), (0.82, 0.12), (0.84, 0.42), (0.655, 0.45), (0.47, 0.42)])
    cv.shape(sail, vgrad('#fbf8f0', '#d8d2c4', 0.1, 0.45), bevel=0.02, depth=0.8, gloss=0.1, shadow=0.3)
    cv.mul(lines([((x, 0.12), (x - 0.01, 0.43)) for x in np.arange(0.53, 0.82, 0.055)], 0.004) * sail, 0.15)
    thin(cv, line([(0.47, 0.115), (0.84, 0.115)], 0.016), '#5a3c22')
    rigging(cv, [((0.655, 0.08), (0.36, 0.52)), ((0.655, 0.08), (0.93, 0.50))])
    # broad hull: stern on the beach at left, bow with ram at right
    hull = poly(bez((0.33, 0.44), (0.36, 0.60), (0.46, 0.62), 10) + [(0.86, 0.61), (0.93, 0.58), (0.95, 0.66), (0.90, 0.69)]
                + bez((0.88, 0.70), (0.60, 0.74), (0.40, 0.70), 10) + [(0.35, 0.62)])
    cv.shape(hull, vgrad('#8a5c36', '#4a2e1a', 0.56, 0.72), bevel=0.02, gloss=0.3, shadow=0.35)
    D(cv, poly([(0.36, 0.585), (0.88, 0.585), (0.88, 0.605), (0.38, 0.615)]) * hull, '#c8a050')
    D(cv, ell(0.89, 0.625, 0.016, 0.012), '#f4f0e4', outline=0.4)
    D(cv, ell(0.893, 0.625, 0.007), '#1a1410')
    oars = lines([((x, 0.64), (x + 0.04, 0.76)) for x in np.arange(0.48, 0.88, 0.045)], 0.008)
    cv.shape(oars, '#8a6040', bevel=0.003, shadow=0.15, outline=0.4, ow=0.004)
    cv.shape(taper(bez((0.335, 0.445), (0.30, 0.38), (0.34, 0.35), 8), 0.025, 0.012), hullc, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    # ramp from the sand up to the stern
    ramp = poly([(0.20, 0.94), (0.28, 0.955), (0.41, 0.625), (0.365, 0.61)])
    cv.shape(ramp, '#a87a48', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(lines([((0.22 + k * 0.032, 0.90 - k * 0.07), (0.28 + k * 0.032, 0.91 - k * 0.07)) for k in range(5)], 0.004) * ramp, 0.4)
    # the horse at the foot of the ramp, led by a handler pulling from the stern
    Hh = horse(cv, 0.17, 0.95, 0.34, d=1, col='#9a5a2c', legs='walk', head='high', tail='swish', star=True)
    mx, my = Hh['mouth']
    P, T = pz(0.47, 0.605, 0.30, -1, h=(0.0, 0.90), n=(-0.02, 0.78), p=(-0.06, 0.44),
              l1=[(0.06, 0.22), (0.10, 0.0)], l2=[(-0.10, 0.22), (-0.14, 0.0)],
              a1=[(0.12, 0.62), (0.24, 0.56)], a2=[(0.10, 0.64), (0.22, 0.60)])

    def mid():
        hx, hy = P['h']
        cv.shape(ell(hx, hy - 0.01, 0.026, 0.022) * band(0, hy - 0.004), '#3a2414', bevel=0.006, shadow=0, outline=0.4)
    fig(cv, P, 0.30, '#f2ece0', legc='#c88a5a', skin='#c88a5a', feet='#5a3a20', mid=mid)
    hx, hy = P['a1'][1]
    thin(cv, line(bez((hx, hy), ((hx + mx) / 2, max(hy, my) + 0.02), (mx, my), 8), 0.007), '#3a2416', sh=0.1, ol=0.3)
    return fin(cv, 'jade')


@reg
def hz_corvus_galley():
    cv = Canvas(8809)
    sky2(cv, '#3a6aa8', '#c8dcec', horizon=0.56, clouds=0.45)
    K.sea(cv, '#1c4c8a', 0.56, waves=0.6)
    # the enemy ship on the right, lower and darker
    en = poly([(0.70, 0.66), (XR, 0.64), (XR, 0.78), (0.76, 0.76)])
    cv.shape(en, '#2e3a2a', bevel=0.016, gloss=0.2, shadow=0.35)
    D(cv, rect(0.70, 0.655, XR, 0.672) * en, '#8a8a5a')
    cv.shape(taper(bez((0.71, 0.665), (0.68, 0.62), (0.70, 0.58), 8), 0.02, 0.01), '#2e3a2a', bevel=0.005, shadow=0.2, outline=0.5)
    cv.shape(lines([((x, 0.72), (x - 0.03, 0.82)) for x in np.arange(0.78, 0.98, 0.04)], 0.007), '#6a5a3a', bevel=0.003, shadow=0.1, outline=0.35)
    # Roman galley
    red, bronze = '#b02a20', '#d89a3a'
    hull = poly(bez((0.05, 0.46), (0.08, 0.60), (0.18, 0.61), 10) + [(0.62, 0.60), (0.68, 0.57), (0.70, 0.66), (0.66, 0.70)]
                + bez((0.62, 0.71), (0.30, 0.73), (0.10, 0.66), 10))
    cv.shape(hull, vgrad('#6a4426', '#3a2414', 0.55, 0.73), bevel=0.02, gloss=0.3, shadow=0.35)
    D(cv, poly([(0.08, 0.585), (0.66, 0.578), (0.67, 0.60), (0.10, 0.61)]) * hull, red)
    D(cv, rect(0.05, 0.63, 0.70, 0.64) * hull, bronze)
    cv.shape(poly([(0.66, 0.665), (0.76, 0.69), (0.66, 0.705)]), bronze, bevel=0.008, gloss=0.8, shadow=0.25, outline=0.5)
    cv.shape(taper(bez((0.055, 0.465), (0.02, 0.36), (0.07, 0.33), 10), 0.03, 0.012), '#6a4426', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    for k, y in enumerate((0.655, 0.69)):
        cv.shape(lines([((x, y), (x + 0.03, y + 0.14 - k * 0.02)) for x in np.arange(0.12, 0.62, 0.04)], 0.007), '#9a7048', bevel=0.003,
                 shadow=0.12, outline=0.35, ow=0.004)
    # soldiers' shields along the rail
    for x in np.arange(0.16, 0.56, 0.06):
        cv.shape(rrect(x - 0.02, 0.53, x + 0.02, 0.595, 0.008), red, bevel=0.006, gloss=0.4, shadow=0.2, outline=0.45)
        D(cv, ell(x, 0.562, 0.008), bronze, gloss=0.8)
        cv.shape(ell(x, 0.515, 0.014, 0.012) * band(0, 0.52), '#b8bcc4', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    # the corvus: pole, pulley rope and the boarding bridge dropping onto the enemy deck
    cv.shape(rect(0.555, 0.10, 0.575, 0.60), '#5a3a20', bevel=0.006, gloss=0.3, shadow=0.3)
    D(cv, ell(0.565, 0.10, 0.016), bronze, gloss=0.8, outline=0.4)
    br = poly([(0.58, 0.44), (0.86, 0.61), (0.85, 0.635), (0.575, 0.47)])
    rails = union(line([(0.585, 0.41), (0.86, 0.585)], 0.008), lines([((0.60 + k * 0.05, 0.425 + k * 0.03), (0.60 + k * 0.05, 0.455 + k * 0.03)) for k in range(6)], 0.006))
    rigging(cv, [((0.565, 0.10), (0.855, 0.585)), ((0.565, 0.10), (0.72, 0.52))], w=0.005, a=0.8)
    cv.shape(br, '#a8784a', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(rails, '#7a5432', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    cv.shape(poly([(0.84, 0.615), (0.875, 0.62), (0.865, 0.70)]), '#4a4e56', bevel=0.006, gloss=0.8, shadow=0.25, outline=0.55)
    cv.add('#ffffff', blur(ells([(0.76, 0.76, 0.05, 0.012), (0.70, 0.73, 0.04, 0.01)]), 0.008) * 0.6)
    return fin(cv, 'jade')


@reg
def hz_road_builders():
    cv = Canvas(8810)
    sky2(cv, '#3a80d0', '#dcecf8', horizon=0.46, clouds=0.3)
    K.hills(cv, 0.45, '#8aa0a0', 0.02)
    ground(cv, 0.47, '#a8b060', tex=0.2)
    vpx, vpy = 0.58, 0.465
    road = poly([(-0.10, 1.06), (1.04, 1.06), (vpx + 0.012, vpy), (vpx - 0.012, vpy)])
    n = noise(cv.rng, 40, 2)
    cv.over(np.clip(vgrad('#bab09a', '#d8ccb0', vpy, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), road)
    # paving laid on the far part and the left half of the near part
    def rx(t, y):
        f = (y - vpy) / (1.06 - vpy)
        return vpx + (-0.10 - vpx) * f * (1 - t) + (1.04 - vpx) * f * t
    stones = []
    rng = cv.rng
    y = vpy + 0.004
    j = 0
    while y < 1.06:
        f = (y - vpy) / (1.06 - vpy)
        hgt = 0.006 + 0.11 * f * f + 0.02 * f
        nst = 5
        tmax = 1.0 if y < 0.66 else 0.52
        for i in range(nst):
            t0, t1 = (i + 0.06 + (j % 2) * 0.4) / nst, (i + 0.94 + (j % 2) * 0.4) / nst
            if t0 > tmax:
                continue
            t1 = min(t1, 1.0)
            ya, yb = y + hgt * 0.06, y + hgt * 0.92
            pts = [(rx(t0, ya), ya), (rx(t1, ya), ya), (rx(t1, yb), yb), (rx(t0, yb), yb)]
            stones.append(pts)
        y += hgt
        j += 1
    sm = polys(stones) * road
    cv.shape(sm, vgrad('#8c8c92', '#6a6a72', vpy, 1.0), bevel=0.012, gloss=0.3, shadow=0.3, outline=0.35, ow=0.004)
    cv.over('#ffffff', sm * np.clip((noise(cv.rng, 18, 2) - 0.6) * 2, 0, 1) * 0.2)
    kerb = union(line([(-0.10, 1.03), (vpx - 0.012, vpy)], 0.014), line([(1.04, 1.03), (vpx + 0.012, vpy)], 0.014))
    cv.shape(kerb, '#a8a49a', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.35)
    # a carrier with a stone on his shoulder, small, farther up the road
    P2, T2 = pz(0.40, 0.66, 0.24, 1, h=(0.02, 0.90), n=(0.0, 0.78), p=(0.0, 0.44), l1=[(0.08, 0.22), (0.12, 0.0)], l2=[(-0.06, 0.22), (-0.10, 0.0)],
                a1=[(0.10, 0.90), (0.02, 1.02)], a2=[(-0.08, 0.92), (-0.02, 1.02)])
    fig(cv, P2, 0.24, '#d8c8a0', legc='#b8784a', skin='#b8784a', feet='#4a3020')
    cv.shape(rrect(P2['h'][0] - 0.04, P2['h'][1] - 0.075, P2['h'][0] + 0.04, P2['h'][1] - 0.035, 0.008), '#8a8a90', bevel=0.008, gloss=0.3,
             shadow=0.25, outline=0.5)
    # the rammer
    tun = '#b04a2a'
    tx = 0.47
    P, T = pz(0.64, 0.97, 0.66, -1, h=(0.10, 0.88), n=(0.06, 0.76), p=(-0.02, 0.44),
              l1=[(0.10, 0.22), (0.14, 0.0)], l2=[(-0.10, 0.20), (-0.14, 0.0)],
              a1=[(0.14, 0.62), (0.255, 0.70)], a2=[(0.13, 0.64), (0.255, 0.76)])

    def before():
        post = rrect(tx - 0.03, 0.40, tx + 0.03, 0.93, 0.01)
        cv.shape(post, '#9a6a3a', bevel=0.014, gloss=0.4, shadow=0.35)
        cv.shape(rect(tx - 0.08, 0.47, tx + 0.08, 0.49), '#7a5028', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.5)
        D(cv, rect(tx - 0.03, 0.89, tx + 0.03, 0.93), '#5a5a60')

    def mid():
        hx, hy = P['h']
        cv.shape(ell(hx, hy - 0.012, 0.048, 0.04) * band(0, hy - 0.004), '#2a1a10', bevel=0.008, shadow=0, outline=0.4)
        D(cv, line([(0.58, 0.68), (0.66, 0.67)], 0.018), '#5a3420', outline=0.3)
    fig(cv, P, 0.66, tun, legc='#c08050', skin='#c08050', feet='#4a3020', mid=mid, before=before)
    cv.add('#ffffff', blur(ells([(tx - 0.06, 0.94, 0.03, 0.01), (tx + 0.06, 0.935, 0.03, 0.01)]), 0.008) * 0.5)
    return fin(cv, 'jade')


@reg
def hz_bematist():
    cv = Canvas(8811)
    sky2(cv, '#4a8ad8', '#e8eef0', horizon=0.62, clouds=0.25)
    K.mountains(cv, 0.62, '#7a80a8', n=4, height=0.24, snow=True)
    K.hills(cv, 0.63, '#a89a7a', 0.015)
    ground(cv, 0.64, '#d0a868', tex=0.25)
    road = poly([(-0.10, 1.06), (0.80, 1.06), (0.67, 0.64), (0.63, 0.64)])
    cv.over(vgrad('#e2c48c', '#e8cc98', 0.64, 1.0), road * 0.9)
    cv.mul(lines([((0.25 + 0.06 * k, 1.0 - 0.07 * k), (0.29 + 0.06 * k, 1.0 - 0.07 * k)) for k in range(4)], 0.008) * road, 0.25)
    K.puff(cv, 0.16, 0.92, 0.05, n=3, col='#e8d4a8', drift=(-0.04, -0.01), a=0.6)
    skin, tunic = '#c88a5a', '#f2ece0'
    P, T = pz(0.42, 0.94, 0.76, 1, h=(0.05, 0.90), n=(0.02, 0.78), p=(-0.01, 0.44),
              l1=[(0.14, 0.24), (0.24, 0.0)], l2=[(-0.10, 0.22), (-0.22, 0.03)],
              a1=[(0.12, 0.60), (0.24, 0.54)], a2=[(-0.10, 0.62), (-0.16, 0.50)])

    def before():
        cl = poly([(0.40, 0.36), (0.43, 0.36), (0.36, 0.64), (0.30, 0.60)])
        cv.shape(cl, '#b8442a', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.45)

    def mid():
        hx, hy = P['h']
        tun = poly([(0.37, 0.53), (0.48, 0.53), (0.52, 0.71), (0.35, 0.71)])
        cv.shape(tun, tunic, bevel=0.014, gloss=0.25, shadow=0.2, outline=0.45)
        cv.mul(lines([((0.38 + 0.03 * k, 0.56), (0.37 + 0.035 * k, 0.70)) for k in range(5)], 0.004) * tun, 0.2)
        D(cv, rect(0.36, 0.555, 0.49, 0.575), '#8a5a2a', outline=0.3)
        # wax tablet hanging at the belt
        cv.shape(rrect(0.335, 0.575, 0.385, 0.645, 0.006), '#8a5a2a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.45)
        D(cv, rect(0.343, 0.585, 0.377, 0.635), '#3a3020')
        thin(cv, line([(0.37, 0.57), (0.39, 0.66)], 0.006), '#c8c0a8', sh=0, ol=0.3)
        # broad sun hat
        cv.shape(union(ell(hx - 0.005, hy - 0.035, 0.11, 0.022), ell(hx - 0.005, hy - 0.045, 0.045, 0.04) * band(0, hy - 0.04)), '#d8b878',
                 bevel=0.01, gloss=0.3, shadow=0.2, outline=0.5)
        D(cv, rect(hx - 0.045, hy - 0.05, hx + 0.035, hy - 0.04), '#8a5a2a')
        # sandal straps
        D(cv, lines([((0.58, 0.88), (0.62, 0.89)), ((0.585, 0.85), (0.615, 0.86))], 0.006), '#6a4020')
    fig(cv, P, 0.76, tunic, legc=skin, armc=skin, skin=skin, feet='#7a4a24', mid=mid, before=before)
    # the knotted cord counted through the fingers
    hx, hy = P['a1'][1]
    cord = bez3((hx, hy), (hx + 0.06, hy + 0.10), (hx + 0.02, hy + 0.18), (hx + 0.07, hy + 0.26), n=20)
    thin(cv, line(cord, 0.008), '#e8d8b0', sh=0.15, ol=0.45)
    cv.shape(ells([(x, y, 0.012, 0.012) for (x, y) in cord[3::4]]), '#c8a868', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.5, ow=0.004)
    hand(cv, hx, hy, 0.025, skin)
    return fin(cv, 'jade')


@reg
def hz_venator():
    cv = Canvas(8812)
    sky2(cv, '#d09a5a', '#f6e2b0', '#fff0d0', horizon=0.62, clouds=0.25)
    K.hills(cv, 0.60, '#b8905a', 0.03)
    ground(cv, 0.70, '#b89058', tex=0.3)
    for (x, y, s) in ((0.10, 0.70, 0.06), (0.90, 0.66, 0.05), (0.52, 0.72, 0.04)):
        cv.shape(union(ell(x, y, s, s * 0.7), ell(x + s * 0.6, y + s * 0.2, s * 0.6, s * 0.5)), '#6a7a3a', bevel=0.02, gloss=0.1, shadow=0.3)
    rock = poly([(0.52, 0.96), (0.56, 0.70), (0.66, 0.60), (0.84, 0.58), (0.96, 0.66), (1.0, 0.96)], soft=1.2)
    cv.shape(rock, vgrad('#c8a874', '#7a6040', 0.58, 0.96), bevel=0.04, gloss=0.15, shadow=0.4)
    cv.mul(lines([((0.62, 0.70), (0.70, 0.84)), ((0.80, 0.66), (0.86, 0.80)), ((0.90, 0.72), (0.95, 0.90))], 0.007) * rock, 0.35)
    leopard(cv, 0.76, 0.61, 0.42, d=-1)
    # the hunter: spear levelled, net over the far arm
    olive, skin = '#7a7a3e', '#c48452'
    P, T = pz(0.30, 0.95, 0.72, 1, h=(0.06, 0.88), n=(0.02, 0.76), p=(-0.04, 0.42),
              l1=[(0.14, 0.22), (0.24, 0.0)], l2=[(-0.12, 0.20), (-0.22, 0.02)],
              a1=[(0.10, 0.54), (0.22, 0.56)], a2=[(0.18, 0.66), (0.34, 0.66)])

    def before():
        net = poly([(0.40, 0.40), (0.56, 0.42), (0.55, 0.64), (0.48, 0.72), (0.42, 0.62)])
        cv.shape(net, '#c8b088', bevel=0.012, gloss=0.1, shadow=0.3, outline=0.45)
        cv.mul(union(lines([((0.38 + 0.03 * k, 0.40), (0.34 + 0.03 * k, 0.74)) for k in range(8)], 0.004),
                     lines([((0.38, 0.42 + 0.04 * k), (0.58, 0.40 + 0.04 * k)) for k in range(9)], 0.004)) * net, 0.5)

    def mid():
        hx, hy = P['h']
        cv.shape(ell(hx - 0.005, hy - 0.012, 0.05, 0.042) * band(0, hy - 0.004), '#2a1a10', bevel=0.008, shadow=0, outline=0.4)
        tun = poly([(0.25, 0.53), (0.35, 0.53), (0.39, 0.70), (0.22, 0.70)])
        cv.shape(tun, olive, bevel=0.012, gloss=0.2, shadow=0.2, outline=0.45)
        D(cv, rect(0.24, 0.55, 0.37, 0.57), '#4a3a1e', outline=0.3)
        D(cv, lines([((0.42 + 0.01 * k, 0.80 + 0.03 * k), (0.45 + 0.01 * k, 0.79 + 0.03 * k)) for k in range(4)]
                    + [((0.20 - 0.012 * k, 0.80 + 0.03 * k), (0.23 - 0.012 * k, 0.80 + 0.03 * k)) for k in range(4)], 0.01), '#e8dcc0')
        thin(cv, line([(0.16, 0.66), (0.64, 0.50)], 0.016), '#7a5430', sh=0.3)
        cv.shape(poly([(0.635, 0.485), (0.70, 0.475), (0.645, 0.52)]), '#c8ccd2', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)
    fig(cv, P, 0.72, olive, legc=skin, armc=skin, skin=skin, feet='#5a3a20', mid=mid, before=before)
    return fin(cv, 'jade')


@reg
def hz_flame_engine():
    cv = Canvas(8813)
    sky2(cv, '#3a3048', '#d88a58', '#e8a070', horizon=0.74, clouds=0.3)
    puffs(cv, [(0.12, 0.18, 0.10), (0.26, 0.10, 0.12), (0.06, 0.32, 0.08), (0.40, 0.06, 0.10)], col='#5a4a48', a=0.75)
    ground(cv, 0.80, '#6a5038', tex=0.3)
    # timber palisade, catching fire
    logs = polys([[(x - 0.028, 0.86), (x - 0.028, 0.30 + 0.03 * math.sin(x * 40)), (x, 0.25 + 0.03 * math.sin(x * 40)),
                   (x + 0.028, 0.30 + 0.03 * math.sin(x * 40)), (x + 0.028, 0.86)] for x in np.arange(XL, 0.25, 0.06)])
    cv.shape(logs, hgrad('#8a6a44', '#5a4028', 0.0, 0.25), bevel=0.012, gloss=0.15, shadow=0.35)
    cv.mul(lines([((x + 0.028, 0.30), (x + 0.028, 0.86)) for x in np.arange(XL, 0.25, 0.06)], 0.006) * logs, 0.4)
    D(cv, rect(XL, 0.62, 0.25, 0.64) * logs, '#4a3020')
    # cart, wheels and the iron-banded beam
    cv.shape(rect(0.30, 0.70, 0.80, 0.75), '#6a4a2a', bevel=0.008, gloss=0.2, shadow=0.35)
    for x in (0.38, 0.72):
        disc_wheel(cv, x, 0.80, 0.07, col='#6a4626')
    for x in (0.40, 0.70):
        cv.shape(rect(x - 0.012, 0.58, x + 0.012, 0.71), '#5a3a20', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.45)
    beam = poly([(0.27, 0.535), (0.80, 0.56), (0.80, 0.625), (0.27, 0.585)])
    cv.shape(beam, vgrad('#9a7048', '#5a3a1e', 0.53, 0.63), bevel=0.016, gloss=0.3, shadow=0.35)
    for x in np.arange(0.32, 0.79, 0.08):
        y0 = 0.535 + (x - 0.27) / 0.53 * 0.025
        D(cv, rect(x - 0.01, y0 - 0.004, x + 0.01, y0 + 0.054), '#3a3a40', gloss=0.6, outline=0.3)
    # cauldron of coals at the head of the beam and the jet of fire
    cv.shape(ell(0.27, 0.56, 0.04, 0.05), '#3a3a40', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.55)
    fire_jet(cv, (0.25, 0.555), (-0.02, 0.40), 0.04, 0.22)
    for x in (0.06, 0.18):
        K.flame(cv, x, 0.34, 0.14)
    # bellows at the back, worked by a soldier
    bel = poly([(0.76, 0.53), (0.86, 0.43), (0.88, 0.47), (0.86, 0.62), (0.78, 0.62)])
    cv.shape(bel, '#8a5a3a', bevel=0.02, gloss=0.3, shadow=0.35)
    cv.mul(lines([((0.79 + 0.02 * k, 0.50 - 0.02 * k), (0.80 + 0.02 * k, 0.62)) for k in range(4)], 0.005) * bel, 0.35)
    cv.shape(line([(0.77, 0.52), (0.88, 0.42)], 0.016), '#5a3a1e', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(line([(0.77, 0.625), (0.88, 0.625)], 0.016), '#5a3a1e', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    P, T = pz(0.86, 0.90, 0.50, -1, h=(-0.02, 0.88), n=(0.0, 0.76), p=(0.04, 0.42),
              l1=[(0.06, 0.22), (0.04, 0.0)], l2=[(-0.06, 0.20), (-0.08, 0.0)],
              a1=[(0.10, 0.80), (0.08, 0.95)], a2=[(0.08, 0.82), (0.05, 0.96)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.012, 0.04, 0.036) * band(0, hy - 0.004), ell(hx + 0.002, hy - 0.05, 0.012, 0.022)), '#b0884a', bevel=0.008,
                 gloss=0.6, shadow=0, outline=0.45)
    fig(cv, P, 0.50, '#a8402a', legc='#c08050', armc='#c08050', skin='#c08050', feet='#3a2a1a', mid=mid)
    lightpool(cv, 0.15, 0.45, 0.6, '#ff8a30', 0.45)
    return fin(cv, 'jade')


@reg
def hz_cretan_archers():
    cv = Canvas(8814)
    sky2(cv, '#3a88d8', '#e0f0f8', horizon=0.58, clouds=0.25)
    K.sea(cv, '#2a78c0', 0.58, waves=0.5)
    for (x0, x1, y, h, c) in ((XL, 0.32, 0.60, 0.14, '#8a9a6a'), (0.60, XR, 0.60, 0.10, '#7a8a5e')):
        isl = poly([(x0, y + 0.01), (x0 + (x1 - x0) * 0.3, y - h), (x0 + (x1 - x0) * 0.6, y - h * 0.7), (x1, y + 0.01)], soft=1.5)
        cv.shape(isl, vgrad(c, darken(c, 0.3), y - h, y), bevel=0.02, gloss=0.1, shadow=0.15, outline=0.3)
    fg = poly([(XL, 0.84), (0.20, 0.80), (0.50, 0.82), (0.80, 0.86), (XR, 0.84), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.shape(fg, vgrad('#c8b890', '#7a6a4a', 0.8, 1.0), bevel=0.03, gloss=0.1, shadow=0.3)
    for (x, y) in ((0.08, 0.86), (0.86, 0.90)):
        cv.shape(union(ell(x, y, 0.05, 0.03), ell(x + 0.04, y - 0.01, 0.035, 0.025)), '#6a7a3a', bevel=0.012, shadow=0.2)
    tunic, skin = '#f4f0e6', '#c8865a'
    P, T = pz(0.38, 0.93, 0.76, 1, h=(0.03, 0.89), n=(0.0, 0.77), p=(-0.03, 0.43),
              l1=[(0.12, 0.22), (0.20, 0.0)], l2=[(-0.12, 0.21), (-0.20, 0.0)],
              a1=[(-0.16, 0.80), (0.06, 0.84)], a2=[(0.20, 0.79), (0.40, 0.79)])
    bx, by = P['a2'][1]
    sx, sy = P['a1'][1]
    # the recurved bow at full draw, string to the cheek
    top = (bx - 0.02, by - 0.28)
    bot = (bx - 0.02, by + 0.28)
    bowpts = [top] + bez((bx - 0.06, by - 0.24), (bx + 0.04, by - 0.16), (bx, by), 8) + bez((bx, by), (bx + 0.04, by + 0.16), (bx - 0.06, by + 0.24), 8) + [bot]
    thin(cv, lines([(top, (sx, sy)), (bot, (sx, sy))], 0.004), '#f6eedc', sh=0, ol=0.25)
    cv.shape(taper(bowpts, 0.014, 0.014), '#5a3416', bevel=0.005, gloss=0.5, shadow=0.3, outline=0.55)
    thin(cv, line([(sx - 0.02, sy + 0.002), (bx + 0.09, by)], 0.006), '#e8dcc0', sh=0.15, ol=0.4)
    cv.shape(poly([(bx + 0.09, by - 0.012), (bx + 0.12, by), (bx + 0.09, by + 0.012)]), '#9aa0a8', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)

    def before():
        q = rot(rrect(0.27, 0.48, 0.31, 0.68, 0.012), -25, 0.29, 0.58)
        cv.shape(q, '#8a3a1c', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.5)
        cv.shape(polys([[(0.30 + 0.012 * k, 0.47 - 0.004 * k), (0.31 + 0.012 * k, 0.43 - 0.004 * k), (0.32 + 0.012 * k, 0.47 - 0.004 * k)]
                        for k in range(3)]), '#f0e8d8', bevel=0.003, shadow=0.1, outline=0.4, ow=0.004)

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.022, 0.05, 0.036) * band(0, hy - 0.012), ell(hx - 0.04, hy - 0.005, 0.02, 0.03)), '#8a6a3a', bevel=0.008,
                 gloss=0.3, shadow=0, outline=0.45)
        tun = poly([(0.32, 0.55), (0.43, 0.55), (0.46, 0.71), (0.29, 0.71)])
        cv.shape(tun, tunic, bevel=0.014, gloss=0.25, shadow=0.2, outline=0.45)
        cv.mul(lines([((0.33 + 0.03 * k, 0.57), (0.32 + 0.035 * k, 0.70)) for k in range(5)], 0.004) * tun, 0.2)
        D(cv, rect(0.31, 0.565, 0.44, 0.585), '#8a3a1c', outline=0.3)
    fig(cv, P, 0.76, tunic, legc=skin, armc=skin, skin=skin, feet='#6a4020', mid=mid, before=before)
    hand(cv, bx, by, 0.026, skin)
    return fin(cv, 'jade')


# ====================================================================== MB: Medieval to the eighteenth century
def willow(cv, x, base, s, col='#8ab84a', trunk='#5a4a34'):
    thin(cv, line([(x, base), (x - s * 0.04, base - s * 0.55)], s * 0.08), trunk, sh=0.15)
    crown = ells([(x - s * 0.12, base - s * 0.66, s * 0.24, s * 0.17), (x + s * 0.12, base - s * 0.68, s * 0.24, s * 0.16),
                  (x, base - s * 0.80, s * 0.22, s * 0.16)])
    hang = lines([((x + k * s * 0.06, base - s * 0.62), (x + k * s * 0.075, base - s * (0.06 + 0.22 * abs(k) / 5.0))) for k in range(-5, 6)], s * 0.06)
    m = union(crown, hang)
    cv.shape(m, vgrad(lighten(col, 0.18), darken(col, 0.3), base - s, base), bevel=0.012, gloss=0.15, shadow=0.25, outline=0.35)
    cv.mul(lines([((x + k * s * 0.035, base - s * 0.75), (x + k * s * 0.04, base - s * 0.1)) for k in range(-9, 10)], 0.004) * m, 0.25)


def streaks(cv, y0, y1, a=0.35, freq=140):
    n = noise(cv.rng, 30, 2)
    st = ndi.gaussian_filter((np.sin(YN * freq + n * 6) > 0.85).astype(np.float32), (0.6 * U / 384, 6 * U / 384))
    cv.add('#ffffff', st * band(y0, y1) * a)


@reg
def hz_grain_barge():
    cv = Canvas(8815)
    sky2(cv, '#78acd6', '#eef4e6', horizon=0.50, clouds=0.3)
    K.hills(cv, 0.48, '#8aa08a', 0.012)
    cv.over(vgrad('#a4ccd2', '#3a6a78', 0.53, 1.0), band(0.53, 1.06))
    cv.shape(poly([(XL, 0.46), (XR, 0.46), (XR, 0.54), (XL, 0.55)]), vgrad('#7a9c50', '#4a6a30', 0.46, 0.55), bevel=0.006, gloss=0.1, shadow=0.15,
             outline=0.3)
    for (x, s) in ((0.04, 0.36), (0.28, 0.30), (0.52, 0.27), (0.78, 0.33), (1.0, 0.30)):
        willow(cv, x, 0.535, s)
    cv.over('#4a7a50', blur(band(0.555, 0.64), 0.02) * 0.35)
    streaks(cv, 0.58, 1.06)
    # mast and matting sail with battens
    cv.shape(rect(0.395, 0.10, 0.41, 0.64), '#4a3420', bevel=0.004, shadow=0.2)
    sail = poly([(0.22, 0.15), (0.56, 0.13), (0.58, 0.50), (0.24, 0.52)])
    cv.shape(sail, vgrad('#dcbc7c', '#a88850', 0.13, 0.52), bevel=0.016, depth=0.8, gloss=0.1, shadow=0.3)
    cv.mul(lines([((0.22, y), (0.58, y - 0.008)) for y in np.arange(0.20, 0.50, 0.055)], 0.007) * sail, 0.45)
    cv.mul(lines([((x, 0.13), (x + 0.01, 0.52)) for x in np.arange(0.27, 0.56, 0.05)], 0.003) * sail, 0.2)
    rigging(cv, [((0.40, 0.10), (0.10, 0.62)), ((0.40, 0.10), (0.72, 0.62))])
    # grain sacks piled in the broad flat hull
    sacks = [(x, 0.605, 0.042, 0.036) for x in np.arange(0.16, 0.66, 0.07)] + [(x, 0.56, 0.04, 0.034) for x in np.arange(0.20, 0.62, 0.07)]
    cv.shape(ells(sacks), vgrad('#ecd8a8', '#b89a68', 0.52, 0.64), bevel=0.014, gloss=0.25, shadow=0.3, outline=0.45)
    hull = poly([(0.06, 0.615), (0.92, 0.615), (0.87, 0.735), (0.12, 0.735)])
    cv.shape(hull, vgrad('#9a6a40', '#4a3020', 0.61, 0.74), bevel=0.016, gloss=0.25, shadow=0.35)
    D(cv, rect(0.06, 0.615, 0.92, 0.635) * hull, '#b8865a')
    cv.mul(lines([((0.08, y), (0.90, y)) for y in (0.66, 0.70)], 0.004) * hull, 0.35)
    cv.over('#3a2a1c', blur(poly([(0.12, 0.74), (0.87, 0.74), (0.84, 0.80), (0.15, 0.80)]), 0.01) * 0.3)
    # boatman at the stern leaning on his pole
    P, T = pz(0.80, 0.62, 0.40, -1, h=(0.10, 0.88), n=(0.06, 0.76), p=(-0.02, 0.44),
              l1=[(0.10, 0.22), (0.12, 0.0)], l2=[(-0.10, 0.22), (-0.16, 0.0)],
              a1=[(0.04, 0.60), (0.115, 0.55)], a2=[(-0.02, 0.56), (0.03, 0.41)])

    def mid():
        hx, hy = P['h']
        cv.shape(poly([(hx - 0.075, hy - 0.002), (hx, hy - 0.062), (hx + 0.075, hy - 0.002)]), '#e2c070', bevel=0.012, gloss=0.3, shadow=0.2,
                 outline=0.5)
        thin(cv, line([(0.69, 0.28), (0.96, 0.80)], 0.012), '#a8844a', sh=0.25)
    fig(cv, P, 0.40, '#4e6a96', legc='#3a3a4a', armc='#4e6a96', skin='#c8905c', feet='#3a2a1a', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_hobelars():
    cv = Canvas(8816)
    sky2(cv, '#7e8aa2', '#dcdcd2', '#eeeee8', horizon=0.58, clouds=0.55)
    K.hills(cv, 0.55, '#7a7a92', 0.03)
    tw = rect(0.74, 0.28, 0.88, 0.60)
    cv.shape(tw, vgrad('#aaa69c', '#6a665e', 0.28, 0.60), bevel=0.012, gloss=0.1, shadow=0.3, outline=0.45)
    cv.shape(rects([(x, 0.25, x + 0.025, 0.285) for x in (0.74, 0.7875, 0.835, 0.855)]), '#a29e94', bevel=0.005, shadow=0.2, outline=0.4)
    cv.mul(lines([((0.74, y), (0.88, y)) for y in np.arange(0.32, 0.60, 0.04)], 0.004) * tw, 0.3)
    D(cv, rects([(0.80, 0.34, 0.815, 0.38), (0.77, 0.45, 0.785, 0.49)]), '#2a2a2e')
    K.hills(cv, 0.61, '#7a5a62', 0.025)
    ground(cv, 0.66, '#7a5a62', tex=0.4)
    cv.over('#a06a9a', np.clip((noise(cv.rng, 30, 2) - 0.55) * 4, 0, 1) * band(0.62, 1.06) * 0.45)
    track = poly(bez((0.30, 1.06), (0.40, 0.80), (0.12, 0.66), 12) + bez((0.18, 0.66), (0.52, 0.80), (0.58, 1.06), 12))
    cv.over('#b8a07a', track * 0.7)
    cv.mul(blur(ell(0.50, 0.93, 0.24, 0.025), 0.015), 0.4)
    Hh = horse(cv, 0.50, 0.92, 0.48, d=-1, col='#7a4a26', mane='#2e1c10', legs='trot', head='high', legk=0.80, shaggy=True, tail='swish')
    bx, by = Hh['back']
    cv.shape(poly([(bx - 0.07, by - 0.015), (bx + 0.07, by - 0.015), (bx + 0.06, by + 0.05), (bx - 0.06, by + 0.05)]), '#5a3a20', bevel=0.01,
             gloss=0.3, shadow=0.2, outline=0.45)
    jack = '#d8c49a'
    P, T = pz(bx, by + 0.01, 0.42, -1, p=(0.0, 0.0), n=(0.03, 0.36), h=(0.05, 0.48),
              l1=[(0.15, -0.10), (0.10, -0.32)], a1=[(0.02, 0.17), (0.095, 0.20)], a2=[(0.10, 0.22), (0.20, 0.18)])

    def mid():
        hx, hy = P['h']
        tor = torso_m(P['n'], P['p'], 0.42 * 0.2, 0.42 * 0.16)
        cv.mul(lines([((x, P['n'][1]), (x, P['p'][1] + 0.02)) for x in np.arange(P['p'][0] - 0.05, P['p'][0] + 0.06, 0.018)], 0.004) * tor, 0.3)
        cv.shape(union(ell(hx, hy - 0.016, 0.075, 0.016), ell(hx, hy - 0.02, 0.036, 0.034) * band(0, hy - 0.016)), '#9aa4ae', bevel=0.008, gloss=0.7,
                 shadow=0.15, outline=0.5)
        lx, ly = P['a1'][1]
        thin(cv, line([(lx + 0.14, ly + 0.19), (lx - 0.27, ly - 0.36)], 0.012), '#8a6a3e', sh=0.25)
        cv.shape(poly([(lx - 0.262, ly - 0.35), (lx - 0.30, ly - 0.42), (lx - 0.248, ly - 0.36)]), '#c8ccd2', bevel=0.004, gloss=0.8, shadow=0.1,
                 outline=0.45)
        mx, my = Hh['mouth']
        rx_, ry_ = P['a2'][1]
        thin(cv, line([(rx_, ry_), (mx, my)], 0.005), '#2a1a10', sh=0, ol=0.2)
    fig(cv, P, 0.42, jack, legc='#5a4a3a', armc=jack, skin='#d8a078', feet='#3a2a1a', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_siege_miners():
    cv = Canvas(8817)
    sky2(cv, '#5a7aa8', '#c8d4dc', horizon=0.36, clouds=0.3)
    wallm = rect(0.18, 0.10, XR, 0.44)
    cv.shape(wallm, vgrad('#bab6ac', '#7a766e', 0.10, 0.44), bevel=0.02, gloss=0.1, shadow=0.35)
    cv.shape(rects([(x, 0.065, x + 0.06, 0.11) for x in np.arange(0.18, XR, 0.10)]), '#b4b0a6', bevel=0.008, gloss=0.1, shadow=0.25)
    ms = []
    for j, y in enumerate(np.arange(0.14, 0.44, 0.045)):
        ms.append(((0.18, y), (XR, y)))
        for x in np.arange(0.18 + (j % 2) * 0.05, XR, 0.10):
            ms.append(((x, y), (x, y + 0.045)))
    cv.mul(lines(ms, 0.005) * wallm, 0.35)
    earth = band(0.36, 1.06)
    n = noise(cv.rng, 12, 3)
    cv.over(np.clip(vgrad('#7a5634', '#3a2616', 0.36, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), earth)
    cv.shape(rect(0.16, 0.36, XR, 0.46), vgrad('#8a867e', '#5a564e', 0.36, 0.46), bevel=0.012, gloss=0.1, shadow=0.3)
    cv.mul(lines([((x, 0.36), (x, 0.46)) for x in np.arange(0.26, XR, 0.12)] + [((0.16, 0.41), (XR, 0.41))], 0.005) * rect(0.16, 0.36, XR, 0.46), 0.4)
    cv.shape(rect(XL, 0.345, 0.17, 0.37), '#5a8a3a', bevel=0.004, shadow=0.15, outline=0.3)
    cv.shape(ells([(0.08 + 0.83 * cv.rng.random(), 0.92 + 0.1 * cv.rng.random(), 0.02, 0.012) for _ in range(6)]), '#6a5a48', bevel=0.006, shadow=0.2, outline=0.3)
    # the gallery, its timber props and cap beam
    tun = rrect(XL, 0.50, 0.89, 0.90, 0.05)
    cv.shape(tun, '#1c120a', bevel=0.025, depth=-1.2, shadow=0, gloss=0, outline=0.5)
    dd = np.sqrt((XN - 0.53) ** 2 + (YN - 0.62) ** 2)
    cv.add('#ff9a3a', np.clip(1 - dd / 0.55, 0, 1) ** 2 * 0.75 * tun)
    cv.shape(rect(XL, 0.49, 0.87, 0.535), '#7a5432', bevel=0.01, gloss=0.25, shadow=0.35, outline=0.5)
    for x in (0.18, 0.86):
        cv.shape(rect(x - 0.022, 0.53, x + 0.022, 0.90), '#8a6038', bevel=0.01, gloss=0.25, shadow=0.35, outline=0.5)
    # brushwood bundles stacked against the props
    for (x, y) in ((0.07, 0.865), (0.07, 0.79), (0.30, 0.87), (0.07, 0.715)):
        bm = ell(x, y, 0.07, 0.035)
        cv.shape(bm, '#a8844a', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.5)
        cv.mul(lines([((x - 0.07, y + k * 0.01), (x + 0.07, y + k * 0.012)) for k in (-2, -1, 0, 1, 2)], 0.004) * bm, 0.4)
        D(cv, rects([(x - 0.035, y - 0.035, x - 0.025, y + 0.035), (x + 0.025, y - 0.035, x + 0.035, y + 0.035)]) * bm, '#5a3a1a')
    skin = '#c08a5a'
    # miner with the pick at the face
    M, T = pz(0.64, 0.89, 0.48, 1, h=(0.16, 0.66), n=(0.11, 0.57), p=(-0.03, 0.32),
              l1=[(0.14, 0.24), (0.16, 0.0)], l2=[(-0.02, 0.03), (-0.22, 0.02)],
              a1=[(0.24, 0.50), (0.33, 0.56)], a2=[(0.20, 0.52), (0.27, 0.60)])

    def mmid():
        hx, hy = M['h']
        cv.shape(ell(hx, hy - 0.014, 0.04, 0.03) * band(0, hy - 0.006), '#5a3a2a', bevel=0.006, shadow=0, outline=0.4)
        hx2, hy2 = M['a1'][1]
        thin(cv, line([(hx2 - 0.03, hy2 + 0.02), (hx2 + 0.07, hy2 - 0.02)], 0.014), '#8a6038', sh=0.25)
        cv.shape(taper(bez((hx2 + 0.065, hy2 - 0.10), (hx2 + 0.085, hy2 - 0.02), (hx2 + 0.07, hy2 + 0.06), 10), 0.012, 0.012), '#5a5e66', bevel=0.004,
                 gloss=0.7, shadow=0.2, outline=0.5)
    fig(cv, M, 0.48, '#6a6a7a', legc='#4a4038', skin=skin, feet='#2a1a10', mid=mmid)
    # miner with the torch
    Tm, T2 = pz(0.38, 0.89, 0.46, 1, h=(0.10, 0.70), n=(0.06, 0.60), p=(-0.02, 0.34),
                l1=[(0.10, 0.18), (0.12, 0.0)], l2=[(-0.08, 0.17), (-0.10, 0.0)],
                a1=[(0.14, 0.48), (0.22, 0.42)], a2=[(0.16, 0.60), (0.27, 0.62)])

    def tmid():
        hx, hy = Tm['h']
        cv.shape(ell(hx, hy - 0.014, 0.04, 0.03) * band(0, hy - 0.006), '#7a2a1e', bevel=0.006, shadow=0, outline=0.4)
    fig(cv, Tm, 0.46, '#8a6a42', legc='#4a4038', skin=skin, feet='#2a1a10', mid=tmid)
    fx, fy = Tm['a2'][1]
    thin(cv, line([(fx - 0.005, fy + 0.03), (fx + 0.015, fy - 0.03)], 0.014), '#5a3a1e', sh=0.2)
    K.flame(cv, fx + 0.017, fy - 0.025, 0.08)
    hand(cv, fx, fy, 0.02, skin)
    return fin(cv, 'jade')


@reg
def hz_assarters():
    cv = Canvas(8818)
    sky2(cv, '#86b0d6', '#f8e6bc', '#fff6e0', horizon=0.52, clouds=0.25, sun=(0.08, 0.26, 0.05, '#fff0c0'))
    for x in np.arange(XMIN + 0.02, XMAX, 0.13):
        cv.shape(rect(x - 0.022, 0.30, x + 0.022, 0.56), '#4a3826', bevel=0.008, gloss=0.1, shadow=0.2, outline=0.4)
    crowns = ells([(x + 0.03 * math.sin(i * 1.7), 0.22 + 0.06 * math.cos(i * 2.3), 0.11, 0.10) for i, x in enumerate(np.arange(XMIN - 0.04, XMAX + 0.08, 0.085))])
    cv.shape(crowns, vgrad('#4a7a34', '#24401c', 0.10, 0.36), bevel=0.03, gloss=0.1, shadow=0.3, outline=0.35)
    cv.mul(np.clip((noise(cv.rng, 18, 2) - 0.5) * 2, 0, 1) * crowns, 0.3)
    cv.add('#fff4c8', blur(polys([[(0.02, 0.28), (0.08, 0.26), (0.40, 0.62), (0.30, 0.64)], [(0.14, 0.30), (0.18, 0.29), (0.56, 0.62), (0.48, 0.63)]]), 0.02) * 0.3)
    ground(cv, 0.54, '#7a9a44', tex=0.3)
    strip = poly([(0.50, 0.555), (XR, 0.555), (XR, 1.06), (0.84, 1.06)])
    cv.over(vgrad('#8a6038', '#5a3a20', 0.55, 1.0), strip)
    cv.mul(lines([((0.52 + 0.06 * k, 0.56), (0.86 + 0.12 * k, 1.06)) for k in range(9)], 0.006) * strip, 0.4)
    # a second assarter felling at the edge of the wood
    P2, T2 = pz(0.15, 0.60, 0.24, 1, h=(0.04, 0.90), n=(0.02, 0.78), p=(0.0, 0.44), l1=[(0.08, 0.22), (0.12, 0.0)], l2=[(-0.06, 0.22), (-0.10, 0.0)],
                a1=[(0.10, 0.94), (0.0, 1.06)], a2=[(0.06, 0.96), (-0.02, 1.06)])
    fig(cv, P2, 0.24, '#7a8a5a', legc='#5a4a3a', skin='#c08a5a', feet='#3a2a1a')
    ax, ay = P2['a1'][1]
    thin(cv, line([(ax, ay), (ax - 0.04, ay - 0.04)], 0.008), '#7a5430', sh=0.15)
    D(cv, ell(ax - 0.045, ay - 0.045, 0.015, 0.01), '#9aa0a8', outline=0.4)
    # the stump: dug round, roots spread wide
    cv.over('#4a2e1a', blur(ell(0.36, 0.86, 0.27, 0.075), 0.01) * 0.85)
    for pts, w in (([(0.36, 0.84), (0.22, 0.88), (0.10, 0.91)], 0.05), ([(0.36, 0.84), (0.50, 0.89), (0.60, 0.93)], 0.05),
                   ([(0.34, 0.86), (0.28, 0.93), (0.22, 0.97)], 0.04), ([(0.38, 0.86), (0.46, 0.93), (0.48, 0.98)], 0.04),
                   ([(0.35, 0.82), (0.24, 0.80), (0.14, 0.82)], 0.035)):
        cv.shape(taper(pts, w, 0.014), '#7a5434', bevel=0.012, gloss=0.25, shadow=0.35, outline=0.5)
    stump = poly([(0.285, 0.86), (0.30, 0.70), (0.42, 0.70), (0.435, 0.86)])
    cv.shape(stump, hgrad('#8a6440', '#4a3420', 0.28, 0.44), bevel=0.02, gloss=0.2, shadow=0.35)
    cv.mul(lines([((x, 0.71), (x + 0.005, 0.86)) for x in np.arange(0.31, 0.43, 0.025)], 0.004) * stump, 0.35)
    cv.shape(ell(0.36, 0.70, 0.062, 0.02), '#e8cc94', bevel=0.006, gloss=0.3, shadow=0, outline=0.45)
    D(cv, union(ring(0.36, 0.70, 0.03, 0.01, 0.004), ring(0.36, 0.70, 0.045, 0.015, 0.004)), '#b8945a')
    # the assarter with his mattock raised
    hood, tun, skin = '#6a5a3a', '#a8603a', '#c88a5a'
    P, T = pz(0.66, 0.95, 0.66, -1, h=(0.04, 0.90), n=(0.02, 0.78), p=(-0.02, 0.44),
              l1=[(0.10, 0.22), (0.16, 0.0)], l2=[(-0.10, 0.22), (-0.16, 0.0)],
              a1=[(0.0, 0.97), (-0.06, 1.07)], a2=[(-0.04, 0.97), (-0.09, 1.05)])
    hx_, hy_ = P['a1'][1]
    thin(cv, line([(hx_ - 0.02, hy_ + 0.02), (hx_ + 0.10, hy_ - 0.095)], 0.016), '#8a6038', sh=0.25)
    mh = poly([(hx_ + 0.055, hy_ - 0.15), (hx_ + 0.075, hy_ - 0.135), (hx_ + 0.155, hy_ - 0.04), (hx_ + 0.12, hy_ - 0.035)])
    cv.shape(mh, '#6a6e76', bevel=0.008, gloss=0.7, shadow=0.25, outline=0.55)

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.006, 0.06, 0.062), poly([(hx - 0.07, hy + 0.04), (hx + 0.07, hy + 0.04), (hx + 0.09, hy + 0.10), (hx - 0.09, hy + 0.10)]),
                       taper([(hx + 0.04, hy - 0.04), (hx + 0.10, hy + 0.02), (hx + 0.12, hy + 0.10)], 0.03, 0.014)), hood, bevel=0.014, gloss=0.2, shadow=0.2,
                 outline=0.5)
        cv.shape(ell(hx - 0.012, hy + 0.006, 0.04, 0.045), skin, bevel=0.015, gloss=0.2, shadow=0, outline=0.4)
        D(cv, rect(P['p'][0] - 0.07, P['p'][1] - 0.04, P['p'][0] + 0.07, P['p'][1] - 0.02), '#4a3a24')
    fig(cv, P, 0.66, tun, legc='#5a4a3a', skin=skin, feet='#3a2a1a', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_pontoon_train():
    cv = Canvas(8819)
    sky2(cv, '#5a9ad8', '#e8f2ee', horizon=0.40, clouds=0.3)
    K.hills(cv, 0.38, '#6a9a5a', 0.02)
    cv.shape(band(0.38, 0.445), vgrad('#7aa85a', '#4a7a3a', 0.38, 0.45), bevel=0.004, gloss=0.1, shadow=0.15, outline=0.25)
    riv = band(0.445, 0.62)
    cv.over(vgrad('#8ac0dc', '#3a7aa8', 0.445, 0.62), riv)
    streaks(cv, 0.45, 0.62)
    # the half-built bridge of boats reaching out from the far bank
    boats = [(0.60, 0.465, 0.09), (0.62, 0.505, 0.11), (0.645, 0.55, 0.13), (0.675, 0.60, 0.15)]
    for (x, y, w) in boats:
        cv.shape(poly([(x - w / 2, y - w * 0.10), (x + w / 2, y - w * 0.10), (x + w * 0.42, y + w * 0.08), (x - w * 0.42, y + w * 0.08)]), '#5a3a22',
                 bevel=0.006, gloss=0.2, shadow=0.25, outline=0.45)
    deck = poly([(0.59, 0.445), (0.61, 0.445), (0.675, 0.565), (0.62, 0.565)])
    cv.shape(deck, '#d0a86e', bevel=0.006, gloss=0.2, shadow=0.25, outline=0.45)
    cv.mul(lines([((0.59 + 0.004 * k, 0.455 + 0.022 * k), (0.61 + 0.012 * k, 0.455 + 0.022 * k)) for k in range(5)], 0.003) * deck, 0.4)
    ground(cv, 0.61, '#7aa84a', tex=0.25)
    # the team: far horse, then near horse
    horse(cv, 0.33, 0.87, 0.30, d=-1, col='#3e2a1c', legs='pull', head='fwd', tail='hang')
    Hn = horse(cv, 0.30, 0.91, 0.32, d=-1, col='#8a5a30', legs='walk', head='fwd', tail='hang', socks='#f2ece0')
    Q = Hn['Q']
    thin(cv, lines([(Q(0.30, 0.72), (0.47, 0.76)), (Q(0.26, 0.66), (0.47, 0.775))], 0.006), '#3a2a1a', sh=0.1, ol=0.3)
    cv.shape(ring(*Q(0.27, 0.80), 0.045, 0.06, 0.02), '#5a3a1e', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.45)
    # wagon bed with the boat carried upside down
    cv.shape(rect(0.45, 0.735, 0.92, 0.79), '#7a5432', bevel=0.01, gloss=0.25, shadow=0.35)
    boat = poly([(0.39, 0.745), (0.96, 0.745), (0.90, 0.635), (0.46, 0.635)])
    cv.shape(boat, vgrad('#6a4a30', '#3a2818', 0.63, 0.75), bevel=0.016, gloss=0.3, shadow=0.35)
    cv.mul(lines([((0.40, y), (0.95, y)) for y in (0.67, 0.70, 0.725)], 0.004) * boat, 0.35)
    D(cv, rect(0.39, 0.735, 0.96, 0.75) * boat, '#9a7048')
    wheel(cv, 0.53, 0.855, 0.065, col='#6a4424', spokes=10, tyre='#2a2a2e')
    wheel(cv, 0.82, 0.84, 0.085, col='#6a4424', spokes=12, tyre='#2a2a2e')
    # a soldier in a tricorne walking alongside
    S, T = pz(0.62, 0.985, 0.40, -1, h=(0.04, 0.90), n=(0.02, 0.78), p=(0.0, 0.44),
              l1=[(0.12, 0.22), (0.18, 0.0)], l2=[(-0.08, 0.22), (-0.16, 0.02)],
              a1=[(0.06, 0.60), (0.12, 0.46)], a2=[(-0.08, 0.60), (-0.12, 0.47)])

    def smid():
        hx, hy = S['h']
        cv.shape(poly([(hx - 0.06, hy - 0.02), (hx - 0.035, hy - 0.055), (hx, hy - 0.04), (hx + 0.035, hy - 0.055), (hx + 0.06, hy - 0.02), (hx, hy - 0.005)]),
                 '#1e1e24', bevel=0.008, gloss=0.3, shadow=0.15, outline=0.5)
        cv.shape(poly([(S['p'][0] - 0.04, S['p'][1] - 0.02), (S['p'][0] + 0.05, S['p'][1] - 0.02), (S['p'][0] + 0.07, S['p'][1] + 0.08),
                       (S['p'][0] - 0.06, S['p'][1] + 0.08)]), '#34467a', bevel=0.01, gloss=0.2, shadow=0.15, outline=0.45)
    fig(cv, S, 0.40, '#34467a', legc='#e8e2d0', skin='#d8a078', feet='#1e1e24', mid=smid)
    return fin(cv, 'jade')


@reg
def hz_barber_surgeon():
    cv = Canvas(8820)
    cv.fill(vgrad('#6a4c30', '#2a1c12', 0.0, 1.0))
    wall = poly([(XL, 0.20), (0.50, 0.03), (XR, 0.20), (XR, 0.80), (XL, 0.80)])
    cv.over(vgrad('#d8b888', '#9a7a50', 0.03, 0.80), wall)
    cv.mul(lines([((0.50, 0.03), (x, 0.80)) for x in np.arange(XL, XR + 0.1, 0.16)], 0.006) * wall, 0.25)
    cv.mul(lines([((XL, 0.20), (0.50, 0.03)), ((0.50, 0.03), (XR, 0.20))], 0.012), 0.4)
    thin(cv, line([(0.50, 0.03), (0.50, 0.10)], 0.006), '#3a2a1a', sh=0, ol=0.3)
    lightpool(cv, 0.50, 0.18, 0.75, '#ffb050', 0.5)
    lan = rrect(0.47, 0.10, 0.53, 0.19, 0.008)
    cv.glow(lan, '#ffd070', 0.05, 0.9)
    cv.shape(lan, '#f8d880', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.55)
    D(cv, lines([((0.50, 0.10), (0.50, 0.19)), ((0.47, 0.145), (0.53, 0.145))], 0.006), '#4a3420')
    cv.shape(poly([(0.465, 0.105), (0.50, 0.08), (0.535, 0.105)]), '#4a3420', bevel=0.004, shadow=0, outline=0.4)
    cv.over('#24180e', band(0.80, 1.06))
    # the wounded soldier, seated, holding out his arm
    S = dict(dir=-1, h=(0.765, 0.31), n=(0.77, 0.38), p=(0.785, 0.64),
             a2=[(0.73, 0.52), (0.69, 0.60)], a1=[(0.69, 0.48), (0.575, 0.48)],
             l1=[(0.66, 0.66), (0.66, 0.82)], l2=[(0.68, 0.68), (0.70, 0.82)])

    def smid():
        hx, hy = S['h']
        D(cv, ell(hx + 0.005, hy + 0.035, 0.04, 0.03) * band(hy + 0.02, 1), '#4a2a18')
        brim = poly(bez((hx - 0.10, hy - 0.08), (hx, hy - 0.01), (hx + 0.10, hy - 0.08), 12) + bez((hx + 0.09, hy - 0.06), (hx, hy - 0.035), (hx - 0.09, hy - 0.06), 12))
        cv.shape(union(brim, ell(hx, hy - 0.04, 0.05, 0.045) * band(0, hy - 0.04)), '#b8c0c8', bevel=0.008, gloss=0.8, shadow=0.15, outline=0.5)
        cv.shape(taper(bez((hx - 0.045, hy - 0.06), (hx, hy - 0.13), (hx + 0.045, hy - 0.06), 10), 0.014, 0.014), '#a8b0b8', bevel=0.004, gloss=0.8,
                 shadow=0, outline=0.45)
    fig(cv, S, 0.62, '#b0402a', legc='#e0b860', skin='#d8a07a', feet='#3a2a1a', mid=smid)
    band_ = taper([(0.665, 0.48), (0.585, 0.48)], 0.052, 0.046)
    cv.shape(band_, '#f4f2ec', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.5)
    cv.mul(lines([((0.60 + 0.018 * k, 0.455), (0.61 + 0.018 * k, 0.505)) for k in range(4)], 0.004) * band_, 0.35)
    # the barber-surgeon in doublet and apron
    G = dict(dir=1, h=(0.30, 0.27), n=(0.30, 0.34), p=(0.29, 0.62),
             a2=[(0.40, 0.43), (0.52, 0.445)], a1=[(0.38, 0.53), (0.50, 0.50)],
             l1=[(0.31, 0.74), (0.32, 0.86)], l2=[(0.26, 0.74), (0.25, 0.86)])

    def gmid():
        hx, hy = G['h']
        cv.shape(poly([(0.235, 0.42), (0.355, 0.42), (0.38, 0.80), (0.215, 0.80)]), '#ece8dc', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.45)
        D(cv, ell(0.30, 0.355, 0.05, 0.015), '#f4f2ec', outline=0.3)
        D(cv, ell(hx + 0.008, hy + 0.04, 0.035, 0.03) * band(hy + 0.025, 1), '#5a3a22')
        cv.shape(union(ell(hx - 0.004, hy - 0.04, 0.065, 0.02), ell(hx - 0.004, hy - 0.05, 0.045, 0.025) * band(0, hy - 0.04)), '#16161c', bevel=0.008,
                 gloss=0.3, shadow=0.15, outline=0.5)
    fig(cv, G, 0.64, '#262630', legc='#262630', skin='#e2b08a', feet='#141414', mid=gmid)
    cv.shape(ell(0.515, 0.50, 0.022, 0.026), '#f4f2ec', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.5)
    # table: brass basin, razor, small saw
    cv.shape(rect(XL, 0.79, XR, 0.835), '#7a5230', bevel=0.01, gloss=0.3, shadow=0.4)
    cv.shape(rect(XL, 0.835, XR, 1.06), vgrad('#5a3a20', '#2a1a10', 0.835, 1.0), bevel=0.01, gloss=0.1, shadow=0)
    basin = sub(ell(0.19, 0.785, 0.13, 0.042), ell(0.19, 0.74, 0.035, 0.03))
    cv.shape(basin, '#e0a840', bevel=0.014, gloss=0.8, shadow=0.35, outline=0.55)
    D(cv, ell(0.19, 0.787, 0.075, 0.02), '#b8822a', depth=-1, gloss=0.4)
    cv.shape(rot(rrect(0.41, 0.795, 0.48, 0.81, 0.006), 8, 0.445, 0.80), '#3a2418', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.45)
    cv.shape(rot(poly([(0.48, 0.79), (0.55, 0.785), (0.555, 0.80), (0.48, 0.805)]), 8, 0.445, 0.80), '#e2e6ea', bevel=0.004, gloss=0.9, shadow=0.2,
             outline=0.45)
    cv.shape(taper(bez((0.66, 0.80), (0.74, 0.70), (0.84, 0.80), 12), 0.012, 0.012), '#7a4a26', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.45)
    cv.shape(rect(0.66, 0.795, 0.84, 0.806), '#d8dce0', bevel=0.003, gloss=0.8, shadow=0.2, outline=0.4)
    return fin(cv, 'jade')


@reg
def hz_mule_train():
    cv = Canvas(8821)
    sky2(cv, '#4a86d0', '#e6eef0', horizon=0.42, clouds=0.2)
    K.mountains(cv, 0.44, '#6a84b8', n=4, height=0.28, snow=True)
    slope = poly([(XL, 0.58), (0.30, 0.48), (0.70, 0.36), (XR, 0.32), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.shape(slope, vgrad('#c8a06a', '#8a6638', 0.32, 1.0), bevel=0.03, gloss=0.1, shadow=0.3)
    cv.mul(np.clip((noise(cv.rng, 16, 3) - 0.5) * 2, 0, 1) * slope, 0.3)
    for (x, y, r) in ((0.30, 0.56, 0.04), (0.88, 0.44, 0.035), (0.10, 0.70, 0.03), (0.62, 0.92, 0.05)):
        cv.shape(ell(x, y, r, r * 0.65), '#9a8a74', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.4)
    for (x, y) in ((0.42, 0.50), (0.94, 0.40), (0.20, 0.62)):
        cv.shape(ells([(x, y, 0.03, 0.018), (x + 0.025, y - 0.008, 0.022, 0.016)]), '#6a7040', bevel=0.008, shadow=0.25, outline=0.35)
    path = poly([(XL, 0.90), (XR, 0.44), (XR, 0.53), (XL, 1.04)])
    cv.over(vgrad('#e2c690', '#c8a470', 0.44, 1.0), path * 0.85)

    def mule(cx, base, u, col):
        Hm = horse(cv, cx, base, u, d=-1, col=col, kind='mule', legs='walk', head='high', tail='hang', bridle='#3a2416')
        Q = Hm['Q']
        bun = poly([Q(0.14, 0.90), Q(-0.24, 0.90), Q(-0.26, 0.60), Q(0.16, 0.60)])
        cv.shape(bun, vgrad('#9a6a3a', '#5a3a1e', Q(0, 0.9)[1], Q(0, 0.6)[1]), bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
        D(cv, lines([(Q(0.06, 0.90), Q(0.06, 0.60)), (Q(-0.14, 0.90), Q(-0.14, 0.60))], 0.012 * u / 0.3), '#3a2414')
        cv.shape(ell(*Q(-0.05, 0.96), 0.20 * u, 0.065 * u), '#d8c8a0', bevel=0.01, gloss=0.2, shadow=0.25, outline=0.45)
        cv.shape(lines([(Q(0.02, 0.86), Q(0.10, 1.00)), (Q(0.10, 0.86), Q(0.02, 1.00)), (Q(-0.18, 0.86), Q(-0.10, 1.00)),
                        (Q(-0.10, 0.86), Q(-0.18, 1.00))], 0.012 * u / 0.3), '#6a4422', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
        return Hm
    mule(0.88, 0.60, 0.16, '#5a4a3c')
    mule(0.72, 0.69, 0.22, '#7a6050')
    H1 = mule(0.52, 0.81, 0.32, '#6a5444')
    # the muleteer leading the string
    P, T = pz(0.17, 0.95, 0.48, -1, h=(0.04, 0.90), n=(0.01, 0.78), p=(-0.01, 0.44),
              l1=[(0.12, 0.22), (0.20, 0.0)], l2=[(-0.08, 0.22), (-0.18, 0.02)],
              a1=[(0.06, 0.58), (0.10, 0.44)], a2=[(-0.10, 0.60), (-0.20, 0.52)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.028, 0.10, 0.02), ell(hx, hy - 0.04, 0.045, 0.04) * band(0, hy - 0.03)), '#4a3a28', bevel=0.01, gloss=0.3,
                 shadow=0.2, outline=0.5)
        pon = poly([(P['n'][0] - 0.10, P['n'][1] + 0.05), (P['n'][0] + 0.10, P['n'][1] + 0.05), (P['n'][0] + 0.12, P['p'][1] + 0.01),
                    (P['n'][0] - 0.12, P['p'][1] + 0.01), (P['n'][0], P['n'][1] - 0.01)])
        cv.shape(pon, '#c8442a', bevel=0.014, gloss=0.2, shadow=0.25, outline=0.5)
        cv.over('#f0c050', rects([(P['n'][0] - 0.13, y, P['n'][0] + 0.13, y + 0.012) for y in np.arange(P['n'][1] + 0.06, P['p'][1], 0.04)]) * pon * 0.9)
    fig(cv, P, 0.48, '#c8442a', legc='#3a3a44', skin='#c88a5a', feet='#3a2a1a', mid=mid)
    hx, hy = P['a2'][1]
    mx, my = H1['mouth']
    thin(cv, line(bez((hx, hy), ((hx + mx) / 2, max(hy, my) + 0.03), (mx, my), 8), 0.006), '#3a2416', sh=0.1, ol=0.3)
    return fin(cv, 'jade')


@reg
def hz_herring_buss():
    cv = Canvas(8822)
    sky2(cv, '#5e6c7c', '#c6cacc', '#dfe2e4', horizon=0.52, clouds=0.6)
    K.sea(cv, '#46606e', 0.52, waves=0.6)
    cv.shape(lines([((0.12, 0.16), (0.15, 0.14), (0.18, 0.16)), ((0.80, 0.10), (0.825, 0.085), (0.85, 0.10))], 0.008), '#f4f4f0', bevel=0, shadow=0,
             outline=0.4, ow=0.004)
    tan = '#9c4a28'
    for (x, top) in ((0.25, 0.22), (0.46, 0.10), (0.75, 0.24)):
        cv.shape(rect(x - 0.008, top, x + 0.008, 0.60), '#4a3420', bevel=0.004, shadow=0.2)
    for (x0, y0, x1, y1) in ((0.15, 0.26, 0.35, 0.46), (0.34, 0.14, 0.58, 0.44), (0.68, 0.28, 0.82, 0.46)):
        sm = poly([(x0, y0), (x1, y0), (x1 + 0.015, (y0 + y1) / 2), (x1, y1), (x0, y1), (x0 - 0.01, (y0 + y1) / 2)])
        cv.shape(sm, vgrad(lighten(tan, 0.15), darken(tan, 0.25), y0, y1), bevel=0.016, depth=0.8, gloss=0.1, shadow=0.3)
        thin(cv, line([(x0 - 0.01, y0), (x1 + 0.01, y0)], 0.012), '#4a3420', sh=0.15)
    rigging(cv, [((0.46, 0.10), (0.08, 0.53)), ((0.46, 0.10), (0.88, 0.50)), ((0.25, 0.22), (0.06, 0.53))])
    # barrels on the after deck and the crew at the rail (behind the bulwark)
    for x in (0.66, 0.73, 0.80):
        cv.shape(rrect(x - 0.03, 0.47, x + 0.03, 0.56, 0.012), '#a8783e', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
        D(cv, rects([(x - 0.03, 0.485, x + 0.03, 0.493), (x - 0.03, 0.535, x + 0.03, 0.543)]), '#4a4a50')
    crew = [(0.30, '#6a6050', '#b83a2a'), (0.41, '#4e5a6a', '#d8c8a0'), (0.52, '#7a5a3a', '#b83a2a')]
    for (x, c, cap) in crew:
        cv.shape(torso_m((x + 0.02, 0.47), (x - 0.01, 0.58), 0.07, 0.06), c, bevel=0.02, gloss=0.2, shadow=0.25, outline=0.5)
        cv.shape(ell(x + 0.035, 0.445, 0.024, 0.027), '#d8a078', bevel=0.012, gloss=0.2, shadow=0.15, outline=0.5)
        cv.shape(ell(x + 0.035, 0.428, 0.026, 0.016) * band(0, 0.438), cap, bevel=0.006, gloss=0.3, shadow=0, outline=0.45)
    hull = poly(bez((0.06, 0.52), (0.07, 0.68), (0.20, 0.71), 10) + [(0.80, 0.71), (0.88, 0.66), (0.895, 0.50), (0.70, 0.555), (0.48, 0.575), (0.25, 0.565)])
    cv.shape(hull, vgrad('#5a4030', '#2a1e16', 0.52, 0.72), bevel=0.02, gloss=0.25, shadow=0.35)
    D(cv, poly([(0.065, 0.53), (0.25, 0.575), (0.48, 0.585), (0.70, 0.565), (0.89, 0.51), (0.89, 0.53), (0.70, 0.585), (0.48, 0.605), (0.25, 0.595),
                (0.07, 0.55)]) * hull, '#a86a34')
    # the drift net hauled over the side, full of silver herring
    net = poly([(0.24, 0.575), (0.58, 0.585), (0.64, 0.86), (0.20, 0.86)])
    cv.over('#8a7a5a', net * 0.55)
    mesh = union(lines([((0.24 + 0.03 * k, 0.575), (0.20 + 0.04 * k, 0.86)) for k in range(12)], 0.004),
                 lines([((0.20, 0.60 + 0.03 * k), (0.64, 0.60 + 0.03 * k)) for k in range(9)], 0.004))
    cv.over('#2a2420', mesh * net * 0.7)
    rng = cv.rng
    fish = [(0.24 + 0.36 * rng.random(), 0.60 + 0.24 * rng.random()) for _ in range(26)]
    fm = union(*[rot(ell(x, y, 0.022, 0.008), 20 - 40 * rng.random(), x, y) for (x, y) in fish])
    cv.shape(fm * net, vgrad('#f4f8fa', '#9ab0bc', 0.6, 0.86), bevel=0.004, gloss=0.9, shadow=0.15, outline=0.35, ow=0.004)
    cv.over('#46606e', net * band(0.70, 1.06) * 0.45)
    for (x, c) in ((0.30, '#d8a078'), (0.41, '#d8a078'), (0.52, '#d8a078')):
        limb(cv, [(x + 0.01, 0.49), (x - 0.01, 0.56), (x + 0.005, 0.60)], 0.02, c)
    return fin(cv, 'jade')


@reg
def hz_horse_artillery():
    cv = Canvas(8823)
    sky2(cv, '#8a96a6', '#ecdcb8', '#f4ecdc', horizon=0.62, clouds=0.35)
    puffs(cv, [(0.08, 0.58, 0.06), (0.18, 0.55, 0.08), (0.78, 0.57, 0.07), (0.92, 0.54, 0.09), (0.60, 0.59, 0.05)], col='#d8d4cc', a=0.7)
    K.hills(cv, 0.62, '#9a9070', 0.01)
    ground(cv, 0.64, '#b89c68', tex=0.3)
    puffs(cv, [(0.08, 0.88, 0.07), (0.20, 0.84, 0.08), (0.34, 0.90, 0.06), (0.50, 0.92, 0.05)], col='#dccca4', a=0.6)
    # the light gun, towed muzzle-back behind the limber
    thin(cv, line([(0.20, 0.79), (0.40, 0.83)], 0.035), '#4a4a3a', sh=0.3)
    cv.shape(taper([(0.23, 0.71), (0.02, 0.645)], 0.05, 0.032), vgrad('#e6b058', '#9a6a24', 0.62, 0.74), bevel=0.012, gloss=0.8, shadow=0.35, outline=0.55)
    D(cv, ell(0.025, 0.646, 0.012, 0.018), '#2a2018')
    wheel(cv, 0.21, 0.80, 0.10, col='#5a4a32', spokes=12, tyre='#2a2a2e')
    cv.shape(rect(0.33, 0.66, 0.49, 0.75), '#5a5a40', bevel=0.012, gloss=0.3, shadow=0.35)
    D(cv, rect(0.33, 0.66, 0.49, 0.675), '#7a7a5a')
    wheel(cv, 0.41, 0.82, 0.085, col='#5a4a32', spokes=12, tyre='#2a2a2e')
    thin(cv, line([(0.48, 0.74), (0.58, 0.73)], 0.014), '#4a3a28', sh=0.2)
    # the team at the gallop, gunner riding the near horse
    horse(cv, 0.71, 0.86, 0.32, d=1, col='#3a2a1e', legs='gallop', head='fwd', tail='flow')
    Hn = horse(cv, 0.66, 0.90, 0.34, d=1, col='#8a5028', legs='gallop', head='fwd', tail='flow')
    bx, by = Hn['back']
    cv.shape(ell(bx, by + 0.012, 0.06, 0.02), '#2a3a6a', bevel=0.008, gloss=0.3, shadow=0.15, outline=0.4)
    coat = '#2a4a8a'
    P, T = pz(bx, by + 0.01, 0.38, 1, p=(0.0, 0.0), n=(0.10, 0.34), h=(0.15, 0.46),
              l1=[(0.14, -0.10), (0.06, -0.30)], a1=[(0.20, 0.20), (0.32, 0.20)], a2=[(0.18, 0.22), (0.30, 0.22)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.016, 0.034, 0.03) * band(0, hy - 0.006), rect(hx - 0.01, hy - 0.012, hx + 0.04, hy - 0.004)), '#16161c',
                 bevel=0.008, gloss=0.5, shadow=0.1, outline=0.5)
        cv.shape(taper(bez((hx + 0.03, hy - 0.035), (hx - 0.01, hy - 0.07), (hx - 0.045, hy - 0.03), 10), 0.022, 0.012), '#2a2a2e', bevel=0.006,
                 gloss=0.3, shadow=0, outline=0.45)
        cv.shape(rot(ell(hx - 0.03, hy - 0.06, 0.01, 0.035), 20, hx - 0.03, hy - 0.06), '#e8e4dc', bevel=0.004, shadow=0, outline=0.4)
        D(cv, rot(ell(hx - 0.032, hy - 0.08, 0.008, 0.016), 20, hx - 0.03, hy - 0.06), '#c02a2a')
        D(cv, line([P['n'], (P['n'][0] - 0.03, P['n'][1] + 0.10)], 0.012), '#e8c050')
    fig(cv, P, 0.38, coat, legc='#ece8dc', armc=coat, skin='#e0a880', feet='#16161c', mid=mid)
    mx, my = Hn['mouth']
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (mx, my)], 0.005), '#2a1a10', sh=0, ol=0.2)
    return fin(cv, 'jade')


@reg
def hz_navvies():
    cv = Canvas(8824)
    sky2(cv, '#7e8690', '#c6c6c2', '#dcdcd8', horizon=0.30, clouds=0.5)
    far = poly([(0.20, 0.27), (0.86, 0.24), (0.70, 0.56), (0.62, 0.92), (0.40, 0.92), (0.32, 0.58)])
    cv.over(vgrad('#8a5a32', '#6a4024', 0.24, 0.92), far)
    cv.over(vgrad('#7a5a3c', '#4a3422', 0.88, 1.06), band(0.88, 1.06))
    cv.add('#c8ccd0', ell(0.50, 0.95, 0.10, 0.02, soft=2.0) * 0.4)
    for m in (poly([(XL, 0.26), (0.20, 0.27), (0.32, 0.58), (0.40, 0.96), (XL, 1.06)], soft=1.2),
              poly([(XR, 0.22), (0.86, 0.24), (0.70, 0.56), (0.62, 0.96), (XR, 1.06)], soft=1.2)):
        cv.shape(m, vgrad('#c87e44', '#8a5028', 0.22, 1.0), bevel=0.03, gloss=0.15, shadow=0.35)
        cv.mul(lines([((XL, y), (XR, y - 0.03)) for y in np.arange(0.36, 1.0, 0.07)], 0.012) * m, 0.18)
    cv.shape(union(line([(XL, 0.255), (0.20, 0.265)], 0.02), line([(0.86, 0.235), (XR, 0.215)], 0.02)), '#5a7a3a', bevel=0.004, shadow=0.15, outline=0.35)
    # the barrow run: a plank laid up the bank, the navvy pushing a loaded barrow up it
    pl = taper([(0.06, 0.96), (1.10, 0.45)], 0.04, 0.034)
    cv.shape(pl, '#c8a060', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.55)
    cv.shape(poly([(0.555, 0.60), (0.735, 0.555), (0.775, 0.475), (0.565, 0.515)]), '#5a3a1e', bevel=0.012, gloss=0.35, shadow=0.4, outline=0.6)
    cv.shape(union(ell(0.665, 0.50, 0.085, 0.035), ell(0.70, 0.485, 0.045, 0.03)), vgrad('#e09858', '#a85a2a', 0.46, 0.54), bevel=0.014, gloss=0.2,
             shadow=0.15, outline=0.5)
    wheel(cv, 0.745, 0.575, 0.042, col='#4a2e18', spokes=6, sh=0.3, ol=0.6)
    thin(cv, lines([((0.505, 0.615), (0.58, 0.585)), ((0.575, 0.60), (0.58, 0.64))], 0.012), '#5a3a1e', sh=0.25, ol=0.55)
    shirt, wc, tr, skin = '#efeae0', '#6a4a2a', '#4a4a52', '#d8a078'
    P = dict(dir=1, h=(0.475, 0.405), n=(0.45, 0.465), p=(0.385, 0.635),
             l2=[(0.355, 0.73), (0.335, 0.83)], l1=[(0.44, 0.69), (0.445, 0.775)],
             a2=[(0.465, 0.555), (0.50, 0.60)], a1=[(0.475, 0.545), (0.51, 0.61)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.025, 0.05, 0.012), ell(hx, hy - 0.035, 0.03, 0.025) * band(0, hy - 0.025)), '#2a2a2e', bevel=0.006, gloss=0.3,
                 shadow=0.1, outline=0.5)
        cv.shape(torso_m(P['n'], P['p'], 0.10, 0.08) * band(P['n'][1] + 0.01, P['p'][1] - 0.01), wc, bevel=0.012, gloss=0.2, shadow=0, outline=0.4)
    fig(cv, P, 0.50, shirt, legc=tr, armc=shirt, skin=skin, feet='#2a2018', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_sappers():
    cv = Canvas(8825)
    sky2(cv, '#8a98aa', '#e2dccc', horizon=0.26, clouds=0.4)
    ground(cv, 0.24, '#8a8a54', tex=0.3)
    pts = []
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        r = 1.0 if i % 2 == 0 else 0.62
        pts.append((0.50 + 0.36 * r * math.cos(a), 0.25 + 0.085 * r * math.sin(a)))
    top = poly(pts)
    face = poly([(x, y + 0.035) for x, y in pts])
    cv.shape(union(face, top), '#a8a08a', bevel=0.01, gloss=0.1, shadow=0.3, outline=0.45)
    cv.shape(top, vgrad('#8a9a62', '#6a7a4a', 0.16, 0.34), bevel=0.012, gloss=0.1, shadow=0, outline=0.4)
    D(cv, poly([(0.50 + (x - 0.50) * 0.55, 0.25 + (y - 0.25) * 0.55) for x, y in pts]), '#7a7458', depth=-1)
    cv.shape(rects([(0.44, 0.22, 0.48, 0.25), (0.52, 0.215, 0.57, 0.25)]), '#b8b0a0', bevel=0.004, shadow=0.15, outline=0.35)
    for k in (0, 2, 10, 4):
        x, y = pts[k]
        puffs(cv, [(x, y - 0.02, 0.035), (x + 0.03, y - 0.05, 0.045), (x + 0.07, y - 0.07, 0.05)], col='#ecebe6', a=0.75)
    zz = [(0.46, 0.66), (0.64, 0.56), (0.44, 0.47), (0.58, 0.41), (0.50, 0.37)]
    cv.shape(taper([(x, y - 0.02) for x, y in zz], 0.05, 0.016), '#b89a62', bevel=0.006, gloss=0.1, shadow=0.15, outline=0.35)
    cv.shape(taper(zz, 0.045, 0.014), '#3a2a1a', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.35)
    cv.over(vgrad('#7a5a34', '#4a3420', 0.74, 1.0), band(0.74, 1.06))
    # gabions: wicker baskets filled with earth
    for x in (0.12, 0.25, 0.38, 0.51):
        gm = rrect(x - 0.06, 0.60, x + 0.06, 0.78, 0.02)
        cv.shape(gm, vgrad('#d8b47a', '#9a7a48', 0.60, 0.78), bevel=0.02, gloss=0.2, shadow=0.35, outline=0.5)
        cv.mul(union(lines([((x - 0.06 + 0.02 * k, 0.60), (x - 0.06 + 0.02 * k, 0.78)) for k in range(1, 6)], 0.004),
                     lines([((x - 0.06, 0.62 + 0.025 * k), (x + 0.06, 0.62 + 0.025 * k)) for k in range(7)], 0.006)) * gm, 0.35)
        cv.shape(ell(x, 0.605, 0.058, 0.018), '#6a4a2a', bevel=0.006, gloss=0.1, shadow=0, outline=0.4)
    # the sapper with his shovel
    coat, skin = '#2c3a6a', '#d8a078'
    P, T = pz(0.76, 0.97, 0.66, -1, h=(0.08, 0.88), n=(0.05, 0.76), p=(-0.02, 0.42),
              l1=[(0.10, 0.22), (0.14, 0.0)], l2=[(-0.10, 0.22), (-0.14, 0.0)],
              a1=[(0.14, 0.56), (0.18, 0.44)], a2=[(0.10, 0.66), (0.10, 0.56)])
    hx_, hy_ = P['a1'][1]
    thin(cv, line([(P['a2'][1][0] + 0.01, P['a2'][1][1] - 0.04), (hx_ - 0.07, hy_ + 0.16)], 0.014), '#8a6038', sh=0.25)
    cv.shape(rot(rrect(hx_ - 0.10, hy_ + 0.15, hx_ - 0.04, hy_ + 0.23, 0.01), -20, hx_ - 0.07, hy_ + 0.19), '#8a8e96', bevel=0.006, gloss=0.6, shadow=0.3,
             outline=0.5)

    def mid():
        hx, hy = P['h']
        cv.shape(poly([(hx - 0.075, hy - 0.025), (hx - 0.045, hy - 0.07), (hx, hy - 0.05), (hx + 0.045, hy - 0.07), (hx + 0.075, hy - 0.025),
                       (hx, hy - 0.008)]), '#16161c', bevel=0.01, gloss=0.3, shadow=0.15, outline=0.5)
        sk = poly([(P['p'][0] - 0.07, P['p'][1] - 0.03), (P['p'][0] + 0.07, P['p'][1] - 0.03), (P['p'][0] + 0.10, P['p'][1] + 0.14),
                   (P['p'][0] - 0.10, P['p'][1] + 0.14)])
        cv.shape(sk, coat, bevel=0.012, gloss=0.2, shadow=0.2, outline=0.45)
        D(cv, rect(P['p'][0] - 0.10, P['p'][1] + 0.12, P['p'][0] + 0.10, P['p'][1] + 0.14) * sk, '#b02a2a')
        D(cv, line([P['n'], (P['n'][0] + 0.01, P['p'][1] - 0.03)], 0.03), '#e8dcc0')
    fig(cv, P, 0.66, coat, legc='#e8dcc0', skin=skin, feet='#16161c', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_conestoga_wagon():
    cv = Canvas(8826)
    sky2(cv, '#3a86d8', '#e4f0f8', horizon=0.62, clouds=0.3)
    K.hills(cv, 0.58, '#6aa04a', 0.03)
    cv.over('#d8c060', polys([[(0.0, 0.62), (0.22, 0.60), (0.30, 0.66), (0.04, 0.68)], [(0.70, 0.60), (0.96, 0.59), (1.0, 0.64), (0.74, 0.66)]]) * 0.7)
    ground(cv, 0.64, '#6a9a44', tex=0.25)
    cv.over(vgrad('#e2d0a4', '#c8b080', 0.80, 0.94), band(0.80, 0.94))
    for x in (0.06, 0.94):
        K.tree(cv, x, 0.66, 0.18, 'round', leaf='#3e7a34')
    # the team: two heavy black horses with bells on the hames
    horse(cv, 0.35, 0.86, 0.32, d=-1, col='#26222a', mane='#141216', legs='pull', head='fwd', tail='hang')
    Hn = horse(cv, 0.31, 0.90, 0.34, d=-1, col='#2e282e', mane='#141216', legs='walk', head='fwd', tail='hang', socks='#e8e4dc')
    Q = Hn['Q']
    cv.shape(ring(*Q(0.27, 0.80), 0.05, 0.065, 0.022), '#7a4a26', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.45)
    bells = [Q(0.27 + 0.10 * math.cos(math.radians(a)), 0.98 + 0.10 * math.sin(math.radians(a))) for a in (20, 55, 90, 125, 160)]
    cv.shape(line([Q(0.37, 0.98)] + [Q(0.27 + 0.10 * math.cos(math.radians(a)), 0.98 + 0.12 * math.sin(math.radians(a))) for a in range(0, 181, 20)], 0.008),
             '#3a2a1a', bevel=0.003, shadow=0.1, outline=0.4)
    cv.shape(ells([(x, y - 0.012, 0.012, 0.012) for x, y in bells]), '#f2c440', bevel=0.006, gloss=0.9, shadow=0.2, outline=0.45, ow=0.004)
    thin(cv, lines([(Q(0.30, 0.72), (0.49, 0.66)), (Q(0.26, 0.66), (0.49, 0.675))], 0.006), '#3a2a1a', sh=0.1, ol=0.3)
    # the wagon: blue boat-shaped bed, red running gear, white bonnet on hoops
    bed = poly(bez((0.48, 0.575), (0.68, 0.66), (0.89, 0.565), 12) + bez((0.885, 0.665), (0.69, 0.76), (0.50, 0.68), 12))
    cover = poly(bez((0.49, 0.585), (0.39, 0.45), (0.49, 0.33), 10) + bez((0.49, 0.33), (0.69, 0.22), (0.89, 0.32), 12)
                 + bez((0.89, 0.32), (0.98, 0.45), (0.88, 0.575), 10) + bez((0.88, 0.575), (0.68, 0.64), (0.49, 0.585), 10))
    cv.shape(cover, vgrad('#fbf8f0', '#cfc8b8', 0.24, 0.62), bevel=0.03, gloss=0.3, shadow=0.35)
    cv.mul(lines([bez((x, 0.60 - 0.02 * math.sin((x - 0.46) * 7)), (x + (x - 0.69) * 0.25, 0.42), (x, 0.26 + 1.6 * (x - 0.69) ** 2), 8)
                  for x in np.arange(0.53, 0.88, 0.07)], 0.005) * cover, 0.25)
    cv.shape(ell(0.455, 0.46, 0.035, 0.09) * cover, '#3a3026', bevel=0.01, depth=-1, shadow=0, gloss=0, outline=0.4)
    cv.shape(bed, vgrad('#3a6ac0', '#1e3a7a', 0.57, 0.75), bevel=0.016, gloss=0.35, shadow=0.35)
    cv.mul(lines([bez((0.48, y), (0.68, y + 0.08), (0.89, y - 0.01), 10) for y in (0.61, 0.645)], 0.004) * bed, 0.4)
    wheel(cv, 0.565, 0.81, 0.075, col='#b03424', spokes=12, tyre='#2a2a2e')
    wheel(cv, 0.80, 0.79, 0.10, col='#b03424', spokes=14, tyre='#2a2a2e')
    return fin(cv, 'jade')


def sqsail(x0, y0, x1, y1, b=0.012):
    my, mx = (y0 + y1) / 2, (x0 + x1) / 2
    pts = ([(x0, y0), (x1, y0)] + bez((x1, y0), (x1 + b, my), (x1 - 0.005, y1), 6)[1:] + bez((x1 - 0.005, y1), (mx, y1 + b * 1.5), (x0 + 0.005, y1), 8)[1:]
           + bez((x0 + 0.005, y1), (x0 - b, my), (x0, y0), 6)[1:])
    return poly(pts)


@reg
def hz_packet_ship():
    cv = Canvas(8827)
    sky2(cv, '#4a5464', '#c8ccd0', '#dfe2e6', horizon=0.60, clouds=0.55)
    lightpool(cv, 0.84, 0.16, 0.45, '#fff4d0', 0.75)
    cv.add('#fff6d8', blur(polys([[(0.80, 0.12), (0.86, 0.12), (0.98, 0.62), (0.86, 0.62)], [(0.70, 0.14), (0.74, 0.14), (0.66, 0.60), (0.58, 0.60)]]), 0.02) * 0.25)
    K.sea(cv, '#4e5e66', 0.60, waves=0.8)
    cv.add('#ffffff', np.clip((noise(cv.rng, 26, 2) - 0.66) * 4, 0, 1) * band(0.62, 1.06) * 0.6)
    sailc = vgrad('#fbf6ea', '#d4cab4', 0.08, 0.6)
    for (x, top) in ((0.32, 0.10), (0.52, 0.06), (0.71, 0.16)):
        cv.shape(rect(x - 0.007, top, x + 0.007, 0.62), '#3a2a1e', bevel=0.004, shadow=0.2)
    cv.shape(poly([(0.32, 0.16), (0.05, 0.49), (0.22, 0.51)]), sailc, bevel=0.012, depth=0.8, gloss=0.1, shadow=0.3)
    cv.shape(poly([(0.71, 0.40), (0.86, 0.42), (0.88, 0.57), (0.71, 0.57)]), sailc, bevel=0.014, depth=0.8, gloss=0.1, shadow=0.3)
    sails = [(0.63, 0.30, 0.79, 0.42), (0.65, 0.20, 0.77, 0.29), (0.40, 0.42, 0.64, 0.57), (0.42, 0.25, 0.62, 0.41), (0.45, 0.12, 0.59, 0.24),
             (0.21, 0.43, 0.43, 0.57), (0.23, 0.27, 0.41, 0.42), (0.25, 0.15, 0.39, 0.26)]
    for (x0, y0, x1, y1) in sails:
        cv.shape(sqsail(x0, y0, x1, y1), sailc, bevel=0.016, depth=0.8, gloss=0.1, shadow=0.3)
        thin(cv, line([(x0 - 0.012, y0), (x1 + 0.012, y0)], 0.01), '#3a2a1e', sh=0.1)
    cv.shape(ell(0.32, 0.345, 0.046, 0.044), '#121216', bevel=0.012, gloss=0.3, shadow=0, outline=0.3)
    rigging(cv, [((0.32, 0.10), (0.04, 0.47)), ((0.52, 0.06), (0.32, 0.10)), ((0.71, 0.16), (0.52, 0.06)), ((0.71, 0.16), (0.88, 0.58))])
    hull = poly(bez((0.13, 0.555), (0.16, 0.68), (0.26, 0.71), 10) + [(0.80, 0.71), (0.87, 0.66), (0.885, 0.57), (0.60, 0.605), (0.30, 0.60)])
    cv.shape(hull, vgrad('#2e2e36', '#121216', 0.55, 0.72), bevel=0.02, gloss=0.35, shadow=0.35)
    D(cv, poly([(0.14, 0.585), (0.30, 0.625), (0.60, 0.63), (0.88, 0.595), (0.88, 0.615), (0.60, 0.65), (0.30, 0.645), (0.15, 0.605)]) * hull, '#ece6d6')
    D(cv, rects([(x, 0.628, x + 0.02, 0.645) for x in np.arange(0.24, 0.84, 0.05)]) * hull, '#16161c')
    thin(cv, line([(0.14, 0.565), (0.03, 0.49)], 0.012), '#3a2a1e')
    for x in (0.76, 0.80):
        cv.shape(union(ell(x, 0.575, 0.012, 0.014), rect(x - 0.008, 0.535, x + 0.008, 0.565)), '#1e1e24', bevel=0.004, gloss=0.3, shadow=0.1, outline=0.35)
    cv.shape(ells([(0.50, 0.595, 0.025, 0.014), (0.55, 0.598, 0.022, 0.013)]), '#9a9488', bevel=0.006, gloss=0.2, shadow=0.15, outline=0.4)
    cv.over('#ffffff', blur(poly([(0.10, 0.70), (0.18, 0.67), (0.26, 0.72), (0.08, 0.74)]), 0.012) * 0.7)
    return fin(cv, 'jade')


def yard_furled(cv, x, y, w, col='#ece2c8', yc='#3a2a1a'):
    thin(cv, line([(x - w / 2, y), (x + w / 2, y)], 0.008), yc, sh=0.1, ol=0.3)
    cv.shape(rrect(x - w * 0.42, y - 0.002, x + w * 0.42, y + 0.016, 0.008), col, bevel=0.006, gloss=0.3, shadow=0.15, outline=0.35)


@reg
def hz_survey_barque():
    cv = Canvas(8828)
    sky2(cv, '#2a96e0', '#e6f8f8', horizon=0.48, clouds=0.25)
    cv.shape(poly([(0.56, 0.485), (0.70, 0.43), (0.84, 0.42), (XR, 0.45), (XR, 0.49)], soft=1.5), '#3a8a5a', bevel=0.01, gloss=0.1, shadow=0.15, outline=0.3)
    cv.over(vgrad('#38c8c8', '#0e7a8a', 0.48, 1.0), band(0.48, 1.06))
    streaks(cv, 0.50, 1.06, a=0.3)
    beach = poly([(XL, 0.53), (0.16, 0.54), (0.26, 0.60), (0.12, 0.80), (XL, 0.86)], soft=1.5)
    cv.over('#7ae0d8', blur(beach, 0.02) * 0.6)
    cv.shape(beach, vgrad('#f6e8c0', '#d8c08a', 0.53, 0.86), bevel=0.015, gloss=0.1, shadow=0.15, outline=0.3)
    for (x, b, s) in ((0.03, 0.62, 0.30), (0.13, 0.57, 0.24), (-0.03, 0.72, 0.28), (0.20, 0.585, 0.18)):
        K.tree(cv, x, b, s, 'palm', leaf='#2a7a3a', trunk='#7a5a34')
    # the barque at anchor, sails furled
    hullc = '#4a3020'
    for (x, top) in ((0.48, 0.16), (0.64, 0.08), (0.80, 0.12)):
        cv.shape(rect(x - 0.007, top, x + 0.007, 0.52), '#3a2a1a', bevel=0.004, shadow=0.2)
    for (x, ys, w) in ((0.48, (0.24, 0.34), 0.14), (0.64, (0.16, 0.28, 0.40), 0.20), (0.80, (0.20, 0.30, 0.41), 0.18)):
        for y in ys:
            yard_furled(cv, x, y, w * (1.0 - 0.15 * ys.index(y)))
    rigging(cv, [((0.48, 0.16), (0.40, 0.50)), ((0.64, 0.08), (0.52, 0.50)), ((0.64, 0.08), (0.76, 0.50)), ((0.80, 0.12), (0.97, 0.43)),
                 ((0.80, 0.12), (0.68, 0.50))], w=0.004, a=0.6)
    hull = poly([(0.38, 0.44), (0.50, 0.48), (0.86, 0.48), (0.93, 0.47), (0.91, 0.55), (0.84, 0.60), (0.44, 0.60), (0.40, 0.52)])
    cv.shape(hull, vgrad('#6a4a30', '#2a1a10', 0.44, 0.60), bevel=0.018, gloss=0.3, shadow=0.35)
    D(cv, poly([(0.385, 0.465), (0.50, 0.50), (0.86, 0.50), (0.925, 0.49), (0.92, 0.51), (0.86, 0.52), (0.50, 0.52), (0.39, 0.485)]) * hull, '#c8a050')
    D(cv, rects([(0.395, 0.455, 0.405, 0.47), (0.41, 0.46, 0.42, 0.475)]), '#f0e0a0')
    thin(cv, line([(0.92, 0.475), (0.99, 0.41)], 0.01), '#3a2a1a')
    thin(cv, line([(0.89, 0.53), (0.94, 0.63)], 0.005), '#2a2018', sh=0, ol=0.2)
    cv.over('#0a5a68', blur(poly([(0.44, 0.60), (0.84, 0.60), (0.82, 0.66), (0.46, 0.66)]), 0.012) * 0.45)
    cv.glow(ell(0.43, 0.435, 0.008), '#fff4b0', 0.03, 1.0)
    cv.add('#ffffff', star(0.43, 0.435, 0.03, n=4, inner=0.2) * 0.9)
    # the boat pulling for the beach
    cv.add('#ffffff', blur(poly([(0.42, 0.775), (0.62, 0.79), (0.62, 0.80), (0.42, 0.785)]), 0.008) * 0.5)
    cv.shape(lines([((x, 0.765), (x - 0.04, 0.81)) for x in (0.27, 0.31, 0.35)] + [((x, 0.765), (x + 0.04, 0.80)) for x in (0.24,)], 0.006), '#c8a060',
             bevel=0.002, shadow=0.1, outline=0.35, ow=0.004)
    for (x, c, hat) in ((0.26, '#f2ece0', None), (0.30, '#f2ece0', None), (0.34, '#f2ece0', None), (0.385, '#22346a', '#16161c'), (0.415, '#22346a', '#16161c')):
        cv.shape(torso_m((x, 0.735), (x, 0.765), 0.026, 0.022), c, bevel=0.006, gloss=0.2, shadow=0.15, outline=0.45)
        cv.shape(ell(x, 0.722, 0.011, 0.012), '#e0a880', bevel=0.004, shadow=0, outline=0.4)
        if hat:
            cv.shape(ell(x, 0.712, 0.02, 0.007), hat, bevel=0.003, shadow=0, outline=0.4)
    boat = poly([(0.20, 0.76), (0.45, 0.76), (0.43, 0.79), (0.24, 0.795)])
    cv.shape(boat, vgrad('#8a5a34', '#4a2e1a', 0.76, 0.80), bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    D(cv, rect(0.20, 0.76, 0.45, 0.767) * boat, '#e8d8b0')
    return fin(cv, 'jade')


# ====================================================================== MC: Industrial to Atomic
def rhino_lying(cv, cx, base, u, d=1, col='#a6a29a', outline=0.55):
    """White rhinoceros lying asleep, head resting on the ground."""
    def Q(a, b):
        return (cx + d * a * u, base - b * u)

    def QS(pts):
        return [Q(a, b) for a, b in pts]
    cv.mul(blur(ell(*Q(0.05, 0.01), 0.66 * u, 0.06 * u), 0.015), 0.4)
    coat = vgrad(lighten(col, 0.12), darken(col, 0.38), base - 0.62 * u, base)
    body = union(ell(*Q(-0.05, 0.28), 0.42 * u, 0.25 * u), ell(*Q(0.22, 0.34), 0.20 * u, 0.24 * u), ell(*Q(-0.32, 0.26), 0.16 * u, 0.22 * u),
                 ell(*Q(-0.32, 0.10), 0.17 * u, 0.09 * u))
    neck = taper(QS([(0.30, 0.30), (0.46, 0.20)]), 0.30 * u, 0.22 * u)
    headm = union(ell(*Q(0.52, 0.16), 0.15 * u, 0.11 * u), taper(QS([(0.50, 0.13), (0.70, 0.08)]), 0.17 * u, 0.15 * u))
    cv.shape(union(body, neck, headm), coat, bevel=0.035, gloss=0.25, shadow=0.3, outline=outline)
    cv.mul(union(arc(*Q(0.10, 0.30), 0.05 * u, 0.20 * u, 300, 420, 0.006), arc(*Q(-0.22, 0.28), 0.05 * u, 0.18 * u, 300, 420, 0.006)), 0.3)
    cv.shape(ell(*Q(0.30, 0.06), 0.15 * u, 0.06 * u), darken(col, 0.06), bevel=0.02, gloss=0.2, shadow=0.15, outline=0.45)
    cv.shape(taper(bez(Q(0.665, 0.15), Q(0.71, 0.30), Q(0.66, 0.44), 10), 0.08 * u, 0.012 * u), '#8a8276', bevel=0.012, gloss=0.4, shadow=0.25, outline=0.5)
    cv.shape(taper(bez(Q(0.56, 0.21), Q(0.585, 0.27), Q(0.565, 0.32), 8), 0.055 * u, 0.012 * u), '#8a8276', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.45)
    for a in (0.40, 0.44):
        cv.shape(rot(ell(*Q(a, 0.30), 0.022 * u, 0.05 * u), -20 * d, *Q(a, 0.30)), darken(col, 0.1), bevel=0.006, gloss=0.2, shadow=0.1, outline=0.45)
    D(cv, line(QS([(0.52, 0.19), (0.555, 0.185)]), 0.008 * u / 0.4), '#2a2420')
    return dict(Q=Q)


def sled_dog(cv, cx, base, s, d=1, col='#dfe2e4', back='#585c64', outline=0.5):
    def Q(a, b):
        return (cx + d * a * s, base - b * s)

    def QS(pts):
        return [Q(a, b) for a, b in pts]
    far = darken(col, 0.35)
    for pts in ([(0.16, 0.44), (0.24, 0.24), (0.20, 0.02)], [(-0.24, 0.46), (-0.20, 0.24), (-0.28, 0.02)]):
        cv.shape(taper(QS(pts), 0.13 * s, 0.09 * s), far, bevel=0.008, gloss=0.2, shadow=0.15, outline=outline)
    body = union(ell(*Q(0.0, 0.50), 0.33 * s, 0.17 * s), ell(*Q(0.18, 0.53), 0.16 * s, 0.18 * s))
    neck = taper(QS([(0.22, 0.58), (0.36, 0.70)]), 0.22 * s, 0.16 * s)
    headm = union(ell(*Q(0.40, 0.72), 0.12 * s, 0.10 * s), taper(QS([(0.42, 0.71), (0.58, 0.66)]), 0.11 * s, 0.07 * s))
    ears = union(poly(QS([(0.33, 0.78), (0.35, 0.90), (0.41, 0.80)])), poly(QS([(0.39, 0.79), (0.42, 0.90), (0.46, 0.79)])))
    tail = taper(bez(Q(-0.28, 0.58), Q(-0.46, 0.80), Q(-0.26, 0.80), 10), 0.12 * s, 0.08 * s)
    m = union(body, neck, headm, ears, tail)
    cv.shape(m, vgrad(lighten(col, 0.05), darken(col, 0.2), base - 0.9 * s, base - 0.33 * s), bevel=0.012, gloss=0.25, shadow=0.35, outline=outline)
    cv.over(back, m * np.clip((base - 0.56 * s - YN) / (0.05 * s), 0, 1) * 0.9)
    D(cv, union(ell(*Q(0.50, 0.68), 0.08 * s, 0.04 * s), ell(*Q(0.40, 0.67), 0.05 * s, 0.03 * s)), col)
    for pts in ([(0.20, 0.44), (0.32, 0.24), (0.38, 0.02)], [(-0.20, 0.46), (-0.30, 0.24), (-0.40, 0.03)]):
        cv.shape(taper(QS(pts), 0.14 * s, 0.09 * s), col, bevel=0.008, gloss=0.2, shadow=0.15, outline=outline)
    D(cv, taper(QS([(0.26, 0.66), (0.21, 0.38)]), 0.07 * s, 0.07 * s), '#c03028', outline=0.3)
    D(cv, ell(*Q(0.58, 0.665), 0.03 * s), '#141414')
    D(cv, ell(*Q(0.44, 0.75), 0.02 * s), '#141414')
    return Q(0.0, 0.62)


@reg
def hz_motor_war_car():
    cv = Canvas(8829)
    sky2(cv, '#8aa4c2', '#ece6d6', horizon=0.62, clouds=0.4)
    K.hills(cv, 0.60, '#7a9a6a', 0.02)
    cv.shape(ells([(x, 0.62, 0.05, 0.025) for x in np.arange(XMIN, XMAX + 0.05, 0.08)]), '#4a6a3a', bevel=0.008, shadow=0.2, outline=0.3)
    ground(cv, 0.64, '#8aa05a', tex=0.2)
    cv.over(vgrad('#e6dcc0', '#cdbf9c', 0.76, 0.92), band(0.76, 0.92))
    cv.mul(lines([((XL, 0.82), (XR, 0.82)), ((XL, 0.88), (XR, 0.88))], 0.006), 0.15)
    cv.mul(blur(ell(0.50, 0.86, 0.42, 0.03), 0.015), 0.4)
    steel = '#7c838a'
    for (x, d) in ((0.32, -1), (0.68, 1)):
        thin(cv, line([(x + d * 0.05, 0.395), (x + d * 0.17, 0.385)], 0.016), '#2a2c30')
        cv.shape(rect(x - 0.06, 0.33, x + 0.06, 0.47), vgrad('#9aa0a6', '#5a6066', 0.33, 0.47), bevel=0.016, gloss=0.5, shadow=0.3)
        cv.shape(ell(x, 0.335, 0.06, 0.02) * band(0, 0.34), '#8a9096', bevel=0.008, gloss=0.5, shadow=0, outline=0.45)
        D(cv, rect(x - 0.04, 0.38, x + 0.04, 0.392), '#2a2c30')
    hull = poly([(0.05, 0.60), (0.16, 0.45), (0.84, 0.45), (0.95, 0.58), (0.86, 0.72), (0.14, 0.72)])
    cv.shape(hull, vgrad('#9aa0a6', '#4e545a', 0.45, 0.72), bevel=0.02, gloss=0.45, shadow=0.35)
    seams = [((x, 0.45), (x, 0.72)) for x in (0.30, 0.50, 0.70)] + [((0.10, 0.585), (0.90, 0.585))]
    cv.mul(lines(seams, 0.005) * hull, 0.35)
    riv = [(x, y, 0.006, 0.006) for x in np.arange(0.18, 0.84, 0.04) for y in (0.465, 0.575, 0.60)]
    D(cv, ells(riv) * hull, '#c8ccd0', gloss=0.8)
    D(cv, rects([(0.20, 0.50, 0.26, 0.515), (0.40, 0.50, 0.46, 0.515), (0.56, 0.50, 0.62, 0.515), (0.74, 0.50, 0.80, 0.515)]), '#1e2024')
    for x in (0.24, 0.76):
        cv.shape(arc(x, 0.77, 0.11, 0.10, 190, 350, 0.022), '#3a3e44', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.45)
        wheel(cv, x, 0.785, 0.09, col='#9a7a50', spokes=12, tyre='#141414', hub='#4a4a50', rimw=0.024)
    return fin(cv, 'jade')


@reg
def hz_rifled_field_gun():
    cv = Canvas(8830)
    sky2(cv, '#86a6c8', '#ece6d2', horizon=0.64, clouds=0.35)
    K.hills(cv, 0.62, '#7a8a6a', 0.02)
    cv.shape(ells([(x, 0.62, 0.06, 0.035) for x in np.arange(XMIN + 0.3, XMAX, 0.11)]), '#4e6040', bevel=0.01, shadow=0.2, outline=0.3)
    ground(cv, 0.66, '#8a8a52', tex=0.25)
    cv.mul(blur(ell(0.48, 0.91, 0.40, 0.03), 0.015), 0.4)
    wood, gm = '#7a5230', '#383c44'
    cv.shape(taper([(0.50, 0.70), (0.30, 0.80), (0.10, 0.89)], 0.07, 0.04), vgrad('#8a6038', '#4a3018', 0.66, 0.92), bevel=0.012, gloss=0.3, shadow=0.35)
    D(cv, lines([((0.24, 0.80), (0.24, 0.86)), ((0.36, 0.75), (0.36, 0.80))], 0.008), '#2a2a2e')
    cv.shape(poly([(0.07, 0.86), (0.11, 0.85), (0.12, 0.94), (0.08, 0.95)]), '#3a3a40', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.45)
    barrel = taper([(0.40, 0.565), (0.93, 0.455)], 0.07, 0.036)
    cv.shape(barrel, vgrad('#6a7078', '#24282e', 0.44, 0.60), bevel=0.016, gloss=0.7, shadow=0.35)
    D(cv, taper([(0.43, 0.56), (0.55, 0.535)], 0.084, 0.078) * 1.0, '#454a52', gloss=0.6, outline=0.35)
    D(cv, ell(0.905, 0.461, 0.01, 0.018), '#14161a')
    cv.shape(rect(0.42, 0.58, 0.58, 0.66), wood, bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(ell(0.395, 0.567, 0.014, 0.034), '#101214', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.5)
    wheel(cv, 0.50, 0.73, 0.175, col='#8a6038', spokes=12, tyre='#2a2c30', hub='#4a4e56', rimw=0.03, sw=0.012)
    # gunner in a spiked helmet sliding the long pointed shell into the breech
    blue, skin = '#1e2c56', '#e0a880'
    P, T = pz(0.22, 0.93, 0.62, 1, h=(0.14, 0.86), n=(0.10, 0.75), p=(-0.02, 0.42),
              l1=[(0.14, 0.22), (0.20, 0.0)], l2=[(-0.08, 0.20), (-0.14, 0.0)],
              a1=[(0.07, 0.56), (0.161, 0.532)], a2=[(0.0, 0.60), (0.056, 0.532)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.022, 0.048, 0.04) * band(0, hy - 0.012), rect(hx - 0.05, hy - 0.02, hx + 0.055, hy - 0.008)), '#16161c', bevel=0.01,
                 gloss=0.6, shadow=0.1, outline=0.5)
        cv.shape(poly([(hx - 0.01, hy - 0.06), (hx, hy - 0.11), (hx + 0.01, hy - 0.06)]), '#e0b040', bevel=0.004, gloss=0.8, shadow=0, outline=0.45)
        D(cv, ell(hx + 0.035, hy - 0.035, 0.012, 0.014), '#e0b040', gloss=0.8)
        D(cv, ell(hx + 0.03, hy + 0.035, 0.025, 0.01), '#4a2a18')
        D(cv, rect(P['n'][0] - 0.03, P['n'][1] - 0.005, P['n'][0] + 0.03, P['n'][1] + 0.02), '#b82a2a')
    fig(cv, P, 0.62, blue, legc='#16161c', skin=skin, feet='#101012', mid=mid)
    # the long pointed shell, half inside the open breech, held from below by both hands
    shell = rrect(0.215, 0.548, 0.36, 0.594, 0.01)
    cv.shape(shell, vgrad('#f2d07a', '#a87a30', 0.548, 0.594), bevel=0.014, gloss=0.8, shadow=0.35, outline=0.6)
    D(cv, rects([(0.245, 0.548, 0.258, 0.594), (0.33, 0.548, 0.342, 0.594)]), '#c8602a', outline=0.3)
    cv.shape(poly([(0.355, 0.552), (0.40, 0.571), (0.355, 0.590)]), '#a8aeb6', bevel=0.006, gloss=0.8, shadow=0.15, outline=0.55)
    for (x, y) in ((0.255, 0.60), (0.32, 0.60)):
        hand(cv, x, y, 0.024, skin)
    return fin(cv, 'jade')


@reg
def hz_flame_pioneers():
    cv = Canvas(8831)
    sky2(cv, '#5e6264', '#b4ac9c', '#c8c2b4', horizon=0.42, clouds=0.5)
    ground(cv, 0.42, '#6a5a44', tex=0.35)
    for (x, y, r) in ((0.30, 0.50, 0.05), (0.70, 0.46, 0.04), (0.88, 0.55, 0.06)):
        D(cv, ell(x, y, r, r * 0.3), '#3a3024', depth=-1)
    cv.shape(lines([((x, 0.43), (x + 0.005, 0.40)) for x in np.arange(0.40, 1.0, 0.07)] + [((0.40, 0.415), (1.0, 0.41))], 0.005), '#2a2420', bevel=0,
             shadow=0, outline=0.2)
    cv.shape(poly([(0.40, 0.54), (XR, 0.50), (XR, 0.58), (0.42, 0.61)]), '#2a2018', bevel=0.012, depth=-1, shadow=0, gloss=0, outline=0.4)
    fire_jet(cv, (0.46, 0.505), (1.02, 0.24), 0.03, 0.20)
    lightpool(cv, 0.55, 0.45, 0.5, '#ff9a40', 0.35)
    grey, skin = '#7a7e6a', '#d8a078'

    def helm(hx, hy, d=1):
        cv.shape(union(ell(hx, hy - 0.02, 0.05, 0.042) * band(0, hy - 0.006), poly([(hx - d * 0.05, hy - 0.01), (hx - d * 0.065, hy + 0.025),
                                                                                   (hx - d * 0.02, hy + 0.01)])), '#5a6250', bevel=0.012, gloss=0.4,
                 shadow=0.15, outline=0.5)
    # the tank carrier, crouching
    A, T = pz(0.17, 0.80, 0.50, 1, h=(0.10, 0.80), n=(0.06, 0.70), p=(-0.04, 0.40),
              l1=[(0.12, 0.22), (0.14, 0.0)], l2=[(-0.06, 0.16), (-0.12, 0.0)],
              a1=[(0.14, 0.52), (0.22, 0.48)], a2=[(0.12, 0.54), (0.20, 0.52)])

    def amid():
        helm(*A['h'])
    fig(cv, A, 0.50, grey, legc='#5a5e4e', skin=skin, feet='#2a2420', mid=amid)
    cv.shape(ell(0.11, 0.53, 0.085, 0.085), vgrad('#7a8070', '#3a3e34', 0.45, 0.62), bevel=0.03, gloss=0.6, shadow=0.35, outline=0.55)
    D(cv, ring(0.11, 0.53, 0.06, 0.06, 0.008), '#4a4e44')
    D(cv, ell(0.11, 0.53, 0.015), '#2a2c26', gloss=0.6)
    # the hose and the man with the nozzle
    thin(cv, line(bez((0.16, 0.57), (0.28, 0.72), (0.40, 0.53), 14), 0.016), '#1e1e1e', sh=0.2)
    B, T2 = pz(0.36, 0.84, 0.52, 1, h=(0.10, 0.82), n=(0.06, 0.71), p=(-0.03, 0.40),
               l1=[(0.14, 0.22), (0.16, 0.0)], l2=[(-0.08, 0.18), (-0.14, 0.0)],
               a1=[(0.10, 0.52), (0.18, 0.62)], a2=[(0.14, 0.56), (0.20, 0.64)])

    def bmid():
        helm(*B['h'])
        thin(cv, line([(0.43, 0.53), (0.475, 0.505)], 0.016), '#3a3a3e', sh=0.2)
    fig(cv, B, 0.52, grey, legc='#5a5e4e', skin=skin, feet='#2a2420', mid=bmid)
    # the parapet in front of them
    par = poly([(XL, 0.70), (0.20, 0.68), (0.44, 0.70), (0.56, 0.74), (0.60, 1.06), (XL, 1.06)], soft=1.5)
    cv.shape(par, vgrad('#7a6448', '#3a2c1e', 0.68, 1.0), bevel=0.03, gloss=0.1, shadow=0.4)
    cv.shape(ells([(x, 0.70 + 0.01 * math.sin(x * 20), 0.05, 0.02) for x in np.arange(0.0, 0.52, 0.09)]), '#9a8a68', bevel=0.01, gloss=0.2, shadow=0.25,
             outline=0.45)
    return fin(cv, 'jade')


@reg
def hz_market_hunters():
    cv = Canvas(8832)
    sky2(cv, '#9cbcd4', '#f4ecd8', horizon=0.56, clouds=0.25)
    ground(cv, 0.56, '#c8a868', tex=0.3)
    cv.shape(line([(XL, 0.565), (XR, 0.565)], 0.01), '#7a6a52', bevel=0, shadow=0, outline=0.3)
    # the train on the horizon, trailing smoke
    puffs(cv, [(0.56, 0.42, 0.035), (0.48, 0.40, 0.045), (0.38, 0.39, 0.055), (0.26, 0.40, 0.06), (0.14, 0.42, 0.06)], col='#6a6660', a=0.6)
    cv.shape(rect(0.70, 0.50, 0.92, 0.555), '#7a3a2a', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.45)
    cv.shape(rect(0.58, 0.505, 0.68, 0.545), '#2a2a2e', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.45)
    cv.shape(rect(0.65, 0.48, 0.70, 0.555), '#3a3a40', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.45)
    cv.shape(poly([(0.585, 0.505), (0.575, 0.46), (0.605, 0.46), (0.598, 0.505)]), '#2a2a2e', bevel=0.004, gloss=0.4, shadow=0.1, outline=0.45)
    cv.shape(poly([(0.56, 0.555), (0.585, 0.53), (0.585, 0.555)]), '#8a2a20', bevel=0.003, shadow=0, outline=0.4)
    D(cv, ells([(x, 0.556, 0.011, 0.011) for x in (0.60, 0.63, 0.67, 0.73, 0.79, 0.85, 0.89)]), '#141414')
    puffs(cv, [(0.59, 0.445, 0.02), (0.57, 0.43, 0.028)], col='#7a7670', a=0.7)
    # stacked hides
    for k in range(6):
        y = 0.82 - k * 0.026
        cv.shape(rrect(0.60 + 0.012 * (k % 2), y - 0.03, 0.95 - 0.01 * (k % 3), y, 0.012), ['#7a5032', '#8a6040', '#6a4228'][k % 3], bevel=0.008, gloss=0.2,
                 shadow=0.25, outline=0.45)
    # crossed shooting sticks and the heavy rifle
    thin(cv, lines([((0.17, 0.92), (0.26, 0.62)), ((0.29, 0.92), (0.20, 0.62))], 0.012), '#6a4a2a')
    coat, skin = '#6a5038', '#d8a078'
    P, T = pz(0.48, 0.93, 0.62, -1, h=(0.10, 0.80), n=(0.06, 0.70), p=(-0.02, 0.36),
              l1=[(0.16, 0.24), (0.20, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
              a1=[(0.14, 0.54), (0.26, 0.58)], a2=[(0.04, 0.56), (0.10, 0.64)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.026, 0.11, 0.022), ell(hx, hy - 0.04, 0.05, 0.045) * band(0, hy - 0.028)), '#3a2a1c', bevel=0.012, gloss=0.3,
                 shadow=0.2, outline=0.5)
        D(cv, ell(hx - 0.01, hy + 0.03, 0.04, 0.03) * band(hy + 0.015, 1), '#5a3a22')
        sk = poly([(P['p'][0] - 0.07, P['p'][1] - 0.04), (P['p'][0] + 0.07, P['p'][1] - 0.04), (P['p'][0] + 0.12, P['p'][1] + 0.16),
                   (P['p'][0] - 0.04, P['p'][1] + 0.18)])
        cv.shape(sk, coat, bevel=0.014, gloss=0.2, shadow=0.2, outline=0.45)
        cv.shape(union(line([(0.42, 0.565), (0.30, 0.595)], 0.035), line([(0.30, 0.595), (0.04, 0.635)], 0.016)), '#5a3a20', bevel=0.008, gloss=0.4,
                 shadow=0.3, outline=0.5)
        thin(cv, line([(0.30, 0.588), (0.04, 0.628)], 0.01), '#2e3034', sh=0.1)
    fig(cv, P, 0.62, coat, legc='#4a3a28', skin=skin, feet='#2a1a10', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_wildlife_capture_team():
    cv = Canvas(8833)
    sky2(cv, '#5a9ad8', '#f4e8c8', horizon=0.56, clouds=0.25)
    K.hills(cv, 0.54, '#9aa08a', 0.015)
    thin(cv, line([(0.14, 0.58), (0.15, 0.40)], 0.016), '#4a3a28', sh=0.15)
    cv.shape(union(ell(0.15, 0.37, 0.16, 0.04), ell(0.10, 0.39, 0.08, 0.03)), '#4a6a34', bevel=0.012, gloss=0.1, shadow=0.25, outline=0.4)
    ground(cv, 0.56, '#c8a858', tex=0.3)
    grass(cv, 0.60, 1.0, '#d8b860', n=14, h=0.03)
    # the truck with the crate, a ranger on the bed steadying it
    kh = '#8a8a5a'
    cv.shape(rect(0.50, 0.44, 0.60, 0.53), kh, bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.58, 0.34, 0.68, 0.53), kh, bevel=0.01, gloss=0.3, shadow=0.3)
    D(cv, rect(0.595, 0.36, 0.665, 0.42), '#2a3440', gloss=0.6)
    cv.shape(rect(0.66, 0.47, 0.96, 0.53), darken(kh, 0.1), bevel=0.008, gloss=0.3, shadow=0.3)
    for x in (0.57, 0.86):
        wheel(cv, x, 0.56, 0.045, col='#4a4a40', spokes=6, tyre='#141414', hub='#7a7a6a')
    crate = rect(0.71, 0.26, 0.93, 0.475)
    cv.shape(crate, vgrad('#d8b47a', '#9a7a48', 0.26, 0.48), bevel=0.012, gloss=0.2, shadow=0.35)
    D(cv, union(rects([(0.71, 0.30, 0.93, 0.315), (0.71, 0.42, 0.93, 0.435)]), lines([((0.71, 0.30), (0.93, 0.435))], 0.012)) * crate, '#8a6a3a')
    R2, T2 = pz(0.665, 0.475, 0.30, 1, h=(0.06, 0.90), n=(0.03, 0.78), p=(-0.01, 0.44), l1=[(0.06, 0.22), (0.08, 0.0)], l2=[(-0.06, 0.22), (-0.08, 0.0)],
                a1=[(0.16, 0.70), (0.20, 0.82)], a2=[(0.14, 0.62), (0.18, 0.66)])

    def r2mid():
        hx, hy = R2['h']
        cv.shape(union(ell(hx, hy - 0.016, 0.05, 0.012), ell(hx, hy - 0.022, 0.026, 0.02) * band(0, hy - 0.016)), '#7a6a40', bevel=0.004, shadow=0, outline=0.45)
    fig(cv, R2, 0.30, '#b8a878', legc='#9a8a5a', skin='#a8683c', feet='#3a2a1a', mid=r2mid)
    # the sleeping rhino with the dart in its shoulder
    Rq = rhino_lying(cv, 0.42, 0.88, 0.50, d=-1)['Q']
    dx, dy = Rq(0.20, 0.42)
    thin(cv, line([(dx, dy), (dx + 0.02, dy - 0.05)], 0.008), '#c8ccd2', sh=0.15)
    cv.shape(poly([(dx + 0.015, dy - 0.045), (dx + 0.045, dy - 0.10), (dx + 0.035, dy - 0.04)]), '#d8282a', bevel=0.004, gloss=0.4, shadow=0.1, outline=0.45)
    cv.shape(poly([(dx + 0.02, dy - 0.05), (dx - 0.005, dy - 0.10), (dx + 0.03, dy - 0.045)]), '#f0c030', bevel=0.004, gloss=0.4, shadow=0.1, outline=0.45)
    # the ranger kneeling beside it, a hand on its back
    P, T = pz(0.78, 0.95, 0.56, -1, h=(0.08, 0.80), n=(0.05, 0.70), p=(-0.02, 0.38),
              l1=[(0.14, 0.24), (0.16, 0.0)], l2=[(-0.04, 0.02), (-0.24, 0.02)],
              a1=[(0.14, 0.52), (0.24, 0.50)], a2=[(0.10, 0.54), (0.20, 0.44)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.025, 0.08, 0.016), ell(hx, hy - 0.035, 0.04, 0.03) * band(0, hy - 0.025)), '#7a6a40', bevel=0.008, gloss=0.2,
                 shadow=0.15, outline=0.5)
    fig(cv, P, 0.56, '#b8a878', legc='#a89a6a', skin='#8a5a3a', feet='#4a3420', mid=mid)
    return fin(cv, 'jade')


@reg
def hz_polar_party():
    cv = Canvas(8834)
    sky2(cv, '#7eb0dc', '#eef6fb', horizon=0.40, clouds=0.15)
    K.hills(cv, 0.39, '#cfe0ec', 0.02)
    cv.over(vgrad('#f4f9fc', '#b8d0e2', 0.40, 1.0), band(0.40, 1.06))
    cv.mul(lines([((x, 0.50 + 0.1 * k), (x + 0.2, 0.48 + 0.1 * k)) for k in range(5) for x in np.arange(XMIN + 0.05 * k, XMAX, 0.32)], 0.006), 0.07)
    # the sledge, far up the diagonal, with its pennant
    cv.shape(union(line([(0.76, 0.50), (0.93, 0.48)], 0.008), arc(0.765, 0.485, 0.012, 0.015, 90, 270, 0.008)), '#6a4a2a', bevel=0.003, shadow=0.15,
             outline=0.4)
    cv.shape(rrect(0.78, 0.445, 0.92, 0.49, 0.008), '#8a6a4a', bevel=0.008, gloss=0.2, shadow=0.25, outline=0.45)
    thin(cv, line([(0.90, 0.45), (0.90, 0.33)], 0.006), '#3a2a1a', sh=0.1)
    cv.shape(poly([(0.90, 0.33), (0.955, 0.35), (0.90, 0.37)]), '#c8302a', bevel=0.004, gloss=0.3, shadow=0.1, outline=0.4)
    # the dog team in a long diagonal, gangline to the sledge
    dogs = [(0.50 + 0.27 * t, 0.90 - 0.36 * t, 0.27 * (1 - 0.45 * t)) for t in np.linspace(0, 1, 4)]
    gl = [(x, b - 0.60 * s) for (x, b, s) in dogs] + [(0.77, 0.49)]
    thin(cv, line(gl, 0.008), '#2a1e14', sh=0.15, ol=0.3)
    for i, (x, b, s) in enumerate(dogs[::-1]):
        sled_dog(cv, x, b, s, d=-1, col=['#c8ccd2', '#e4e6e8', '#b8bcc4', '#dcdee2'][i], back=['#4a4e56', '#6a5a4a', '#3e4248', '#5a5e66'][i])
    # the explorer on skis, leading
    fur, skin = '#7a5434', '#e0a880'
    P, T = pz(0.24, 0.92, 0.62, -1, h=(0.06, 0.88), n=(0.03, 0.76), p=(-0.02, 0.42),
              l1=[(0.10, 0.21), (0.14, 0.0)], l2=[(-0.08, 0.20), (-0.16, 0.0)],
              a1=[(0.10, 0.56), (0.14, 0.42)], a2=[(-0.10, 0.56), (-0.18, 0.46)])
    for (fx, fy) in (P['l2'][1], P['l1'][1]):
        cv.shape(union(rrect(fx - 0.15, fy + 0.006, fx + 0.14, fy + 0.02, 0.006), taper([(fx - 0.15, fy + 0.013), (fx - 0.18, fy - 0.01)], 0.014, 0.01)),
                 '#8a5a34', bevel=0.004, gloss=0.4, shadow=0.25, outline=0.5)
    for (hx, hy), (gx, gy) in ((P['a2'][1], (0.42, 0.93)), (P['a1'][1], (0.30, 0.94))):
        thin(cv, line([(hx, hy), (gx, gy)], 0.008), '#4a4a50', sh=0.15)

    def mid():
        hx, hy = P['h']
        cv.shape(ell(hx + 0.008, hy - 0.004, 0.068, 0.07), '#e8dcc4', bevel=0.02, gloss=0.2, shadow=0.15, outline=0.5)
        cv.shape(ell(hx - 0.004, hy + 0.004, 0.038, 0.042), skin, bevel=0.012, gloss=0.2, shadow=0, outline=0.4)
        sk = poly([(P['p'][0] - 0.07, P['p'][1] - 0.04), (P['p'][0] + 0.07, P['p'][1] - 0.04), (P['p'][0] + 0.08, P['p'][1] + 0.08),
                   (P['p'][0] - 0.08, P['p'][1] + 0.08)])
        cv.shape(sk, fur, bevel=0.012, gloss=0.2, shadow=0.2, outline=0.45)
        D(cv, rect(P['p'][0] - 0.08, P['p'][1] + 0.06, P['p'][0] + 0.08, P['p'][1] + 0.08) * sk, '#e8dcc4')
    fig(cv, P, 0.62, fur, legc='#4a3a2a', skin=skin, feet='#3a2a1a', mid=mid, glove='#3a2a1a')
    return fin(cv, 'jade')


@reg
def hz_long_range_patrol():
    cv = Canvas(8835)
    sky2(cv, '#bcd2e2', '#faf0d8', '#ffffff', horizon=0.52, clouds=0.1, sun=(0.86, 0.12, 0.05, '#fffbe8'))
    K.hills(cv, 0.50, '#e8cc94', 0.03)
    K.hills(cv, 0.58, '#e0bc80', 0.04)
    ground(cv, 0.66, '#dab474', tex=0.2)
    cv.mul(lines([((XL, y), (XR, y - 0.02)) for y in np.arange(0.70, 1.0, 0.05)], 0.006), 0.1)
    cv.mul(blur(ell(0.50, 0.79, 0.44, 0.03), 0.015), 0.4)
    sand, green = '#cdb88a', '#7a8a5a'
    # navigator standing in the back, holding out the sun compass
    P, T = pz(0.62, 0.62, 0.50, -1, h=(0.04, 0.88), n=(0.02, 0.76), p=(0.0, 0.42),
              l1=[(0.04, 0.22), (0.06, 0.0)], l2=[(-0.04, 0.22), (-0.06, 0.0)],
              a1=[(0.14, 0.62), (0.26, 0.58)], a2=[(0.12, 0.60), (0.24, 0.55)])

    def mid():
        hx, hy = P['h']
        cv.shape(union(ell(hx, hy - 0.01, 0.05, 0.05), poly([(hx - 0.02, hy), (hx - 0.06, hy + 0.06), (hx + 0.04, hy + 0.05)])), '#e2d6b4', bevel=0.012,
                 gloss=0.2, shadow=0.15, outline=0.5)
        cv.shape(ell(hx - 0.01, hy + 0.008, 0.032, 0.035), '#c88a5a', bevel=0.01, gloss=0.2, shadow=0, outline=0.4)
        D(cv, rect(hx - 0.045, hy - 0.04, hx + 0.045, hy - 0.03), '#3a3a3a')
    fig(cv, P, 0.50, '#c8b48a', legc='#a8946a', skin='#c88a5a', feet='#5a4a3a', mid=mid)
    cx_, cy_ = P['a1'][1]
    cv.shape(ell(cx_ - 0.04, cy_ - 0.005, 0.05, 0.018), '#e0b048', bevel=0.008, gloss=0.9, shadow=0.25, outline=0.5)
    D(cv, ring(cx_ - 0.04, cy_ - 0.005, 0.038, 0.012, 0.004), '#8a6a24')
    thin(cv, line([(cx_ - 0.04, cy_ - 0.005), (cx_ - 0.04, cy_ - 0.055)], 0.005), '#5a4a2a', sh=0, ol=0.3)
    cv.glow(ell(cx_ - 0.06, cy_ - 0.01, 0.01), '#fff6c0', 0.03, 1.0)
    hand(cv, cx_, cy_, 0.02, '#c88a5a')
    # machine gun on its post at the back
    thin(cv, line([(0.84, 0.50), (0.84, 0.40)], 0.014), '#4a4a44', sh=0.2)
    cv.shape(rot(rrect(0.80, 0.37, 0.89, 0.40, 0.008), 30, 0.845, 0.385), '#3a3c38', bevel=0.006, gloss=0.5, shadow=0.25, outline=0.5)
    thin(cv, line([(0.86, 0.37), (0.91, 0.27)], 0.01), '#2a2c28', sh=0.2)
    # fuel cans stacked above the bed side
    for k in range(8):
        x = 0.46 + 0.055 * k
        cm = rect(x, 0.42, x + 0.05, 0.505)
        cv.shape(cm, sand if k % 2 else green, bevel=0.008, gloss=0.3, shadow=0.25, outline=0.45)
        D(cv, lines([((x + 0.008, 0.43), (x + 0.042, 0.495)), ((x + 0.042, 0.43), (x + 0.008, 0.495))], 0.004) * cm, darken(sand, 0.25))
    camo = np.clip((noise(cv.rng, 10, 2) - 0.55) * 6, 0, 1)
    body = union(rect(0.44, 0.50, 0.92, 0.66), poly([(0.08, 0.53), (0.34, 0.50), (0.34, 0.66), (0.07, 0.66)]))
    cv.shape(body, vgrad('#dcc89a', '#9a8862', 0.50, 0.66), bevel=0.014, gloss=0.3, shadow=0.35)
    cv.over(green, camo * body * 0.8)
    cv.shape(rects([(0.48, 0.57, 0.88, 0.60)]), '#b8bcc0', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.45)
    D(cv, ells([(x, 0.585, 0.008, 0.006) for x in np.arange(0.50, 0.88, 0.03)]), '#5a5e62')
    cv.shape(rect(0.065, 0.51, 0.10, 0.66), '#2a2a26', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.45)
    D(cv, lines([((0.073 + 0.007 * k, 0.52), (0.073 + 0.007 * k, 0.65)) for k in range(4)], 0.003), '#6a6a60')
    cv.shape(rect(0.33, 0.46, 0.40, 0.58), '#5a4a3a', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.45)
    cv.shape(rot(ring(0.30, 0.47, 0.03, 0.012, 0.007), -20, 0.30, 0.47), '#1e1e1e', bevel=0.003, shadow=0.1, outline=0.3)
    for x in (0.20, 0.76):
        cv.shape(arc(x, 0.70, 0.10, 0.09, 190, 350, 0.02), darken(sand, 0.2), bevel=0.004, gloss=0.3, shadow=0.2, outline=0.45)
        wheel(cv, x, 0.71, 0.085, col='#9a8a62', spokes=6, tyre='#1e1e1e', hub='#5a5a50', rimw=0.03)
    return fin(cv, 'jade')


@reg
def hz_detective_squad():
    cv = Canvas(8836)
    cv.fill(vgrad('#c8d2d8', '#7e8890', 0.0, 0.84))
    for x in (0.16, 0.50, 0.84):
        cv.glow(rect(x - 0.12, 0.075, x + 0.12, 0.09), '#ffffff', 0.03, 0.6)
        cv.shape(rect(x - 0.12, 0.075, x + 0.12, 0.09), '#f8fcff', bevel=0.004, gloss=0.5, shadow=0, outline=0.3)
    for i, x in enumerate(np.arange(XMIN - 0.02, XMAX, 0.25)):
        cab = rect(x + 0.01, 0.12, x + 0.23, 0.84)
        cv.shape(cab, vgrad('#d6dadd', '#9aa2a8', 0.12, 0.84), bevel=0.01, gloss=0.3, shadow=0.3, outline=0.45)
        cv.shape(rect(x + 0.03, 0.15, x + 0.21, 0.42), '#26303a', bevel=0.006, depth=-1, shadow=0, gloss=0.2, outline=0.4)
        for (rx_, ry_) in ((x + 0.12, 0.215), (x + 0.12, 0.35)):
            cv.shape(ell(rx_, ry_, 0.055), '#8a929a', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.5)
            D(cv, ell(rx_, ry_, 0.04), '#4a5058')
            D(cv, ell(rx_, ry_, 0.015), '#c8ccd0', gloss=0.6)
            cv.add('#ffffff', arc(rx_, ry_, 0.03, 0.03, 200 + 40 * i, 260 + 40 * i, 0.006) * 0.5)
        D(cv, rect(x + 0.03, 0.45, x + 0.21, 0.48), '#3a4048')
        D(cv, ells([(x + 0.05 + 0.03 * k, 0.465, 0.006, 0.006) for k in range(5)]), '#e8e8d0')
        D(cv, ell(x + 0.17, 0.465, 0.007), '#e83030')
        D(cv, rects([(x + 0.05, 0.52, x + 0.09, 0.78), (x + 0.15, 0.52, x + 0.19, 0.78)]), '#3a424a', depth=-1)
    cv.over(vgrad('#8a929a', '#5a626a', 0.84, 1.0), band(0.84, 1.06))
    raincoat, navy = '#b8a67c', '#232a3e'

    def hat(hx, hy, col):
        cv.shape(union(ell(hx, hy - 0.035, 0.085, 0.016), poly([(hx - 0.05, hy - 0.035), (hx - 0.04, hy - 0.09), (hx, hy - 0.08), (hx + 0.04, hy - 0.09),
                                                               (hx + 0.05, hy - 0.035)])), col, bevel=0.01, gloss=0.3, shadow=0.15, outline=0.5)
        D(cv, rect(hx - 0.05, hy - 0.05, hx + 0.05, hy - 0.038), '#141418')
        cv.mul(ell(hx, hy - 0.01, 0.05, 0.025), 0.35)

    def coat_skirt(P, col):
        px, py = P['p']
        cv.shape(poly([(px - 0.08, py - 0.04), (px + 0.08, py - 0.04), (px + 0.11, py + 0.22), (px - 0.11, py + 0.22)]), col, bevel=0.014, gloss=0.2,
                 shadow=0.2, outline=0.45)
        D(cv, line([(px, py - 0.04), (px + 0.01, py + 0.22)], 0.005), darken(col, 0.3))
    # right detective with the red file
    B, T2 = pz(0.70, 1.04, 0.78, -1, h=(0.02, 0.88), n=(0.0, 0.77), p=(0.0, 0.42), l1=[(0.03, 0.22), (0.04, 0.0)], l2=[(-0.03, 0.22), (-0.04, 0.0)],
               a1=[(0.10, 0.56), (0.17, 0.60)], a2=[(-0.06, 0.58), (-0.08, 0.44)])

    def bmid():
        coat_skirt(B, '#6e7278')
        hat(*B['h'], col=navy)
        cv.shape(rot(rrect(0.53, 0.50, 0.64, 0.58, 0.006), 10, 0.585, 0.54), '#c0282a', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.5)
    fig(cv, B, 0.78, '#6e7278', legc=navy, skin='#d8a888', feet='#141418', mid=bmid, tw=0.24)
    # left detective reading the teleprinter printout
    A, T = pz(0.32, 1.04, 0.82, 1, h=(0.04, 0.88), n=(0.02, 0.77), p=(0.0, 0.42), l1=[(0.03, 0.22), (0.04, 0.0)], l2=[(-0.03, 0.22), (-0.04, 0.0)],
              a1=[(0.10, 0.56), (0.20, 0.62)], a2=[(0.14, 0.58), (0.24, 0.64)])

    def amid():
        coat_skirt(A, raincoat)
        hat(*A['h'], col='#3a3c42')
        pm = poly([(0.47, 0.50), (0.535, 0.505), (0.55, 0.86), (0.485, 0.86)])
        cv.shape(pm, '#f6f6f0', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.45)
        cv.mul(lines([((0.49, y), (0.53, y + 0.002)) for y in np.arange(0.53, 0.85, 0.022)], 0.003) * pm, 0.35)
        D(cv, ells([(0.476 + (y - 0.5) * 0.04, y, 0.003, 0.003) for y in np.arange(0.515, 0.86, 0.03)]), '#a8acb0')
    fig(cv, A, 0.82, raincoat, legc=navy, skin='#e0b090', feet='#141418', mid=amid, tw=0.24)
    return fin(cv, 'jade')


@reg
def hz_motor_torpedo_boat():
    cv = Canvas(8837)
    sky2(cv, '#6e8aa0', '#d4dee4', horizon=0.40, clouds=0.4)
    K.sea(cv, '#2a6a64', 0.40, waves=0.8)
    cv.add('#ffffff', np.clip((noise(cv.rng, 26, 2) - 0.68) * 4, 0, 1) * band(0.42, 1.06) * 0.5)
    A = -8.0

    def R(m):
        return rot(m, A, 0.50, 0.56)
    wake = R(poly([(0.72, 0.58), (XR + 0.1, 0.52), (XR + 0.1, 0.74), (0.74, 0.66)]))
    cv.over('#eef4f4', blur(wake, 0.02) * 0.75)
    cv.add('#ffffff', np.clip((noise(cv.rng, 40, 2) - 0.5) * 3, 0, 1) * wake * 0.4)
    hull = R(poly([(0.06, 0.53), (0.20, 0.50), (0.86, 0.50), (0.88, 0.55), (0.84, 0.61), (0.22, 0.61)]))
    cv.shape(hull, vgrad('#a0aab2', '#4a545c', 0.42, 0.68), bevel=0.016, gloss=0.4, shadow=0.35)
    D(cv, R(poly([(0.06, 0.53), (0.20, 0.50), (0.86, 0.50), (0.86, 0.515), (0.20, 0.515), (0.07, 0.54)])), '#c8d0d6')
    cv.shape(R(rect(0.60, 0.41, 0.74, 0.505)), '#8a949c', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.5)
    D(cv, R(rect(0.615, 0.43, 0.725, 0.455)), '#1e262c', gloss=0.6)
    thin(cv, R(line([(0.68, 0.41), (0.68, 0.29)], 0.008)), '#4a545c', sh=0.15)
    cv.shape(R(rrect(0.32, 0.45, 0.57, 0.50, 0.02)), '#2a3034', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.55)
    D(cv, R(ell(0.322, 0.475, 0.01, 0.022)), '#0a0c0e')
    bow = R(polys([[(0.06, 0.56), (0.18, 0.60), (0.30, 0.62), (0.16, 0.66), (0.02, 0.62)], [(0.08, 0.53), (0.02, 0.46), (0.10, 0.50)]]))
    cv.over('#ffffff', blur(bow, 0.012) * 0.9)
    # the torpedo just out of its tube, diving into the sea beside the bow
    tor = rot(union(rrect(0.10, 0.575, 0.32, 0.615, 0.02), ell(0.10, 0.595, 0.02, 0.02)), 14, 0.21, 0.595)
    cv.shape(tor, vgrad('#4a5a52', '#141c18', 0.55, 0.64), bevel=0.014, gloss=0.8, shadow=0.35, outline=0.6)
    cv.shape(rot(lines([((0.325, 0.575), (0.325, 0.615)), ((0.31, 0.595), (0.34, 0.595))], 0.008), 14, 0.21, 0.595), '#c8a050', bevel=0.003, gloss=0.6,
             shadow=0, outline=0.4)
    cv.over('#ffffff', blur(ells([(0.09, 0.64, 0.05, 0.02), (0.06, 0.61, 0.02, 0.03), (0.12, 0.62, 0.02, 0.025)]), 0.008) * 0.95)
    return fin(cv, 'jade')


@reg
def hz_tramp_steamer():
    cv = Canvas(8838)
    sky2(cv, '#5e666e', '#bcc0c2', '#d0d2d2', horizon=0.56, clouds=0.6)
    K.sea(cv, '#46545c', 0.56, waves=0.7)
    puffs(cv, [(0.58, 0.16, 0.045), (0.64, 0.12, 0.06), (0.73, 0.10, 0.07), (0.84, 0.08, 0.08), (0.96, 0.07, 0.09), (1.08, 0.06, 0.09)], col='#3a3a3c', a=0.85)
    for (x, top) in ((0.26, 0.14), (0.77, 0.16)):
        cv.shape(rect(x - 0.008, top, x + 0.008, 0.52), '#2a2a2e', bevel=0.004, shadow=0.2)
        thin(cv, lines([((x, 0.48), (x + 0.10, 0.30)), ((x, 0.48), (x - 0.10, 0.30))], 0.007), '#3a3a40', sh=0.15)
    rigging(cv, [((0.26, 0.14), (0.07, 0.48)), ((0.26, 0.14), (0.50, 0.42)), ((0.77, 0.16), (0.60, 0.42)), ((0.77, 0.16), (0.92, 0.50))])
    cv.shape(rect(0.44, 0.42, 0.64, 0.55), '#d8ccb0', bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.46, 0.36, 0.60, 0.42), '#e2d8c0', bevel=0.008, gloss=0.3, shadow=0.25)
    D(cv, rects([(0.47 + 0.03 * k, 0.375, 0.49 + 0.03 * k, 0.395) for k in range(4)]), '#2a2a30')
    D(cv, rects([(0.46 + 0.04 * k, 0.45, 0.48 + 0.04 * k, 0.47) for k in range(4)]), '#3a3a40')
    fun = poly([(0.525, 0.43), (0.535, 0.18), (0.585, 0.18), (0.595, 0.43)])
    cv.shape(fun, hgrad('#3a3a40', '#141418', 0.52, 0.60), bevel=0.012, gloss=0.4, shadow=0.3)
    hull = poly([(0.07, 0.47), (0.20, 0.50), (0.21, 0.535), (0.80, 0.535), (0.81, 0.50), (0.92, 0.49), (0.90, 0.60), (0.86, 0.645), (0.14, 0.645),
                 (0.10, 0.58)])
    cv.shape(hull, vgrad('#2a2a30', '#101014', 0.47, 0.65), bevel=0.018, gloss=0.3, shadow=0.35)
    rng = cv.rng
    rust = lines([((x, 0.54 + 0.01 * rng.random()), (x + 0.004, 0.58 + 0.05 * rng.random())) for x in np.arange(0.16, 0.86, 0.035)], 0.006, soft=1.4)
    cv.over('#a0522a', rust * hull * 0.7)
    D(cv, rect(0.12, 0.632, 0.88, 0.645) * hull, '#8a2a20')
    cv.add('#ffffff', blur(poly([(0.05, 0.62), (0.12, 0.60), (0.16, 0.65), (0.04, 0.66)]), 0.01) * 0.5)
    return fin(cv, 'jade')


@reg
def hz_survey_ship():
    cv = Canvas(8839)
    sky2(cv, '#3a7ad0', '#dcecf8', horizon=0.56, clouds=0.2)
    cv.over(vgrad('#2a5aa0', '#0e2a62', 0.56, 1.0), band(0.56, 1.06))
    streaks(cv, 0.58, 1.06, a=0.22, freq=120)
    for (x, top) in ((0.26, 0.12), (0.46, 0.07), (0.66, 0.12)):
        cv.shape(rect(x - 0.007, top, x + 0.007, 0.50), '#2a2420', bevel=0.004, shadow=0.2)
    for (x, ys, w) in ((0.26, (0.20, 0.30, 0.40), 0.16), (0.46, (0.15, 0.27, 0.39), 0.20), (0.66, (0.21, 0.31, 0.41), 0.15)):
        for k, y in enumerate(ys):
            yard_furled(cv, x, y, w * (1.0 - 0.15 * k))
    rigging(cv, [((0.26, 0.12), (0.08, 0.48)), ((0.46, 0.07), (0.30, 0.48)), ((0.66, 0.12), (0.92, 0.46)), ((0.66, 0.12), (0.52, 0.48))], w=0.004, a=0.6)
    cv.shape(rect(0.535, 0.30, 0.585, 0.50), '#d8b860', bevel=0.01, gloss=0.4, shadow=0.3)
    D(cv, rect(0.535, 0.30, 0.585, 0.325), '#1e1e22')
    puffs(cv, [(0.57, 0.27, 0.02), (0.60, 0.24, 0.025)], col='#c8ccd0', a=0.5)
    hull = poly([(0.08, 0.46), (0.18, 0.49), (0.82, 0.49), (0.92, 0.46), (0.90, 0.55), (0.84, 0.61), (0.14, 0.61), (0.10, 0.54)])
    cv.shape(hull, vgrad('#2e2e36', '#101014', 0.46, 0.62), bevel=0.018, gloss=0.35, shadow=0.35)
    D(cv, poly([(0.09, 0.505), (0.91, 0.505), (0.905, 0.535), (0.095, 0.535)]) * hull, '#ece8dc')
    D(cv, rects([(x, 0.51, x + 0.018, 0.53) for x in np.arange(0.14, 0.86, 0.05)]) * hull, '#16161c')
    thin(cv, line([(0.91, 0.47), (0.99, 0.40)], 0.01), '#2a2420')
    # sounding platform, brass sounding machine and the line going down into the deep
    cv.shape(rect(0.70, 0.475, 0.80, 0.49), '#8a6a44', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.45)
    cv.shape(ell(0.73, 0.465, 0.02, 0.016), '#e0b048', bevel=0.008, gloss=0.9, shadow=0.2, outline=0.5)
    cv.glow(ell(0.725, 0.46, 0.006), '#fff6c0', 0.02, 0.9)
    thin(cv, line([(0.79, 0.48), (0.80, 0.61)], 0.005), '#f4f2ea', sh=0, ol=0.25)
    cv.over('#e8f0f8', line([(0.80, 0.61), (0.81, 0.95)], 0.005) * vgrad('#ffffff', '#000000', 0.61, 0.95)[..., 0] * 0.8)
    cv.over('#0e2a62', blur(poly([(0.14, 0.61), (0.84, 0.61), (0.82, 0.68), (0.16, 0.68)]), 0.012) * 0.35)
    return fin(cv, 'jade')


@reg
def hz_mounted_rifles():
    cv = Canvas(8840)
    sky2(cv, '#5e9ad6', '#f2e8d0', horizon=0.60, clouds=0.25)
    cv.shape(polys([[(XL, 0.61), (0.08, 0.53), (0.24, 0.53), (0.32, 0.61)], [(0.62, 0.61), (0.70, 0.55), (0.86, 0.55), (0.94, 0.61)]]), '#a88a62', bevel=0.01,
             gloss=0.1, shadow=0.15, outline=0.3)
    ground(cv, 0.60, '#c8a85c', tex=0.3)
    grass(cv, 0.64, 1.0, '#d8b860', n=16, h=0.035)
    cv.mul(blur(ell(0.60, 0.89, 0.24, 0.025), 0.015), 0.4)
    Hh = horse(cv, 0.60, 0.88, 0.44, d=-1, col='#7a4a2a', legs='stand', head='high', tail='hang')
    bx, by = Hh['back']
    cv.shape(poly([(bx - 0.07, by - 0.015), (bx + 0.07, by - 0.015), (bx + 0.07, by + 0.06), (bx - 0.07, by + 0.06)]), '#5a3a20', bevel=0.01, gloss=0.3,
             shadow=0.2, outline=0.45)
    khaki, skin = '#a8986a', '#d8a078'

    def slouch(hx, hy, d):
        cv.shape(union(ell(hx - d * 0.02, hy - 0.03, 0.075, 0.014), ell(hx, hy - 0.045, 0.04, 0.035) * band(0, hy - 0.03),
                       poly([(hx + d * 0.02, hy - 0.03), (hx + d * 0.05, hy - 0.095), (hx + d * 0.065, hy - 0.09), (hx + d * 0.05, hy - 0.03)])), '#8a7a52',
                 bevel=0.008, gloss=0.25, shadow=0.15, outline=0.5)
        D(cv, rect(hx - 0.04, hy - 0.045, hx + 0.04, hy - 0.034), '#4a3a24')
    R, T = pz(bx, by + 0.01, 0.40, -1, p=(0.0, 0.0), n=(0.0, 0.36), h=(0.02, 0.48),
              l1=[(0.15, -0.10), (0.10, -0.32)], a1=[(0.10, 0.18), (0.16, 0.28)], a2=[(0.10, 0.20), (0.20, 0.16)])

    def rmid():
        slouch(*R['h'], d=-1)
        rx_, ry_ = R['a1'][1]
        cv.shape(union(line([(rx_ + 0.012, ry_ + 0.07), (rx_, ry_ - 0.03)], 0.022), line([(rx_, ry_ - 0.03), (rx_ - 0.012, ry_ - 0.17)], 0.011)), '#5a3a20',
                 bevel=0.005, gloss=0.4, shadow=0.25, outline=0.5)
        D(cv, line([(R['n'][0] - 0.02, R['n'][1] + 0.01), (R['p'][0] + 0.03, R['p'][1] - 0.02)], 0.014), '#6a4a24')
    fig(cv, R, 0.40, khaki, legc='#8a7a52', skin=skin, feet='#4a3020', mid=rmid)
    # the dismounted man kneeling to fire beside the horse
    K2, T2 = pz(0.22, 0.95, 0.56, -1, h=(0.10, 0.80), n=(0.06, 0.70), p=(-0.02, 0.36),
                l1=[(0.16, 0.24), (0.20, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                a1=[(0.12, 0.62), (0.20, 0.70)], a2=[(0.20, 0.56), (0.34, 0.66)])

    def kmid():
        slouch(*K2['h'], d=-1)
        cv.shape(union(line([(0.235, 0.555), (0.18, 0.57)], 0.03), line([(0.18, 0.57), (0.04, 0.58)], 0.012)), '#5a3a20', bevel=0.006, gloss=0.4,
                 shadow=0.3, outline=0.5)
    fig(cv, K2, 0.56, khaki, legc='#8a7a52', skin=skin, feet='#4a3020', mid=kmid)
    return fin(cv, 'jade')


@reg
def hz_trench_sniper():
    cv = Canvas(8841)
    sky2(cv, '#7a8088', '#c4c0b4', horizon=0.34, clouds=0.5)
    cv.over('#6a5a46', band(0.30, 0.40))
    cv.shape(lines([((x, 0.33), (x + 0.004, 0.27)) for x in np.arange(0.06, 1.0, 0.09)], 0.005), '#3a3028', bevel=0, shadow=0, outline=0.2)
    # sandbag parapet
    rng = cv.rng
    for j, y in enumerate(np.arange(0.34, 0.68, 0.068)):
        for x in np.arange(XMIN - 0.06 + (j % 2) * 0.08, XMAX + 0.1, 0.16):
            cv.shape(rrect(x, y, x + 0.155, y + 0.066, 0.025), mix('#d0bc90', '#a8946a', rng.random()), bevel=0.02, gloss=0.2, shadow=0.3, outline=0.45)
    plate = rect(0.10, 0.39, 0.34, 0.58)
    cv.shape(plate, vgrad('#5a5e64', '#2e3236', 0.39, 0.58), bevel=0.012, gloss=0.5, shadow=0.4, outline=0.55)
    D(cv, ells([(x, y, 0.007, 0.007) for x in (0.12, 0.32) for y in (0.41, 0.56)]), '#8a8e94', gloss=0.8)
    cv.shape(rect(0.19, 0.455, 0.25, 0.495), '#0a0a0c', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.4)
    cv.over(vgrad('#6a6458', '#3a362e', 0.68, 1.0), band(0.68, 1.06))
    cv.shape(rects([(x, 0.90, x + 0.10, 0.93) for x in np.arange(0.0, 1.0, 0.12)]), '#7a6a50', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.35)
    # the sniper lying along the parapet, eye to the telescopic sight
    khaki, skin = '#8a7a52', '#d8a078'
    cv.shape(taper([(0.86, 0.66), (0.58, 0.55)], 0.13, 0.11), khaki, bevel=0.03, gloss=0.2, shadow=0.35)
    limb(cv, [(0.90, 0.70), (0.98, 0.74)], 0.06, '#6a5e40')
    limb(cv, [(0.60, 0.56), (0.50, 0.60), (0.40, 0.52)], 0.05, khaki)
    cv.shape(union(line([(0.62, 0.53), (0.52, 0.50)], 0.035), line([(0.52, 0.50), (0.23, 0.475)], 0.014)), '#5a3a20', bevel=0.006, gloss=0.4, shadow=0.3,
             outline=0.5)
    cv.shape(taper([(0.42, 0.45), (0.58, 0.465)], 0.022, 0.02), '#1e2024', bevel=0.006, gloss=0.7, shadow=0.3, outline=0.55)
    cv.shape(union(ell(0.42, 0.45, 0.012, 0.018), ell(0.58, 0.465, 0.01, 0.014)), '#2a2c30', bevel=0.004, gloss=0.8, shadow=0.1, outline=0.5)
    D(cv, lines([((0.47, 0.44), (0.47, 0.46)), ((0.53, 0.445), (0.53, 0.47))], 0.006), '#c89a40')
    cv.shape(ell(0.625, 0.47, 0.045, 0.05), skin, bevel=0.02, gloss=0.2, shadow=0.2, outline=0.5)
    cv.shape(union(ell(0.64, 0.445, 0.085, 0.022), ell(0.64, 0.43, 0.05, 0.035) * band(0, 0.445)), '#5a6248', bevel=0.012, gloss=0.4, shadow=0.2, outline=0.5)
    hand(cv, 0.40, 0.515, 0.022, skin)
    return fin(cv, 'jade')


@reg
def hz_francs_tireurs():
    cv = Canvas(8842)
    sky2(cv, '#7a9ac2', '#f0dcc0', horizon=0.54, clouds=0.35)
    K.hills(cv, 0.52, '#8a9a7a', 0.02)
    K.bridge(cv, 0.44, XR + 0.05, deck=0.36, base=0.56, n=5, col='#c8bca8', thick=0.04)
    cv.shape(line([(0.43, 0.345), (XR + 0.05, 0.345)], 0.008), '#4a4a4e', bevel=0, shadow=0, outline=0.3)
    for i, x in enumerate(np.arange(XMIN - 0.04, 0.42, 0.07)):
        cv.shape(rect(x - 0.012, 0.30, x + 0.012, 0.60), '#4a3626', bevel=0.006, gloss=0.1, shadow=0.2, outline=0.35)
    tm = ells([(x + 0.02 * math.sin(i * 2.1), 0.22 + 0.08 * math.cos(i * 1.3), 0.09, 0.10) for i, x in enumerate(np.arange(XMIN - 0.05, 0.44, 0.065))])
    cv.shape(tm, vgrad('#e08a32', '#8a3a18', 0.10, 0.40), bevel=0.03, gloss=0.15, shadow=0.3, outline=0.35)
    n = noise(cv.rng, 14, 2)
    cv.over('#e8c040', np.clip((n - 0.55) * 4, 0, 1) * tm * 0.7)
    cv.over('#6a7a3a', np.clip((0.40 - n) * 4, 0, 1) * tm * 0.6)
    ground(cv, 0.56, '#8a7a48', tex=0.3)
    navy, brown, skin = '#2a3552', '#6a4a30', '#d8a078'

    def beret(hx, hy):
        cv.shape(union(ell(hx, hy - 0.035, 0.06, 0.024), ell(hx + 0.005, hy - 0.06, 0.008, 0.008)), '#1a2034', bevel=0.01, gloss=0.3, shadow=0.15,
                 outline=0.5)
    # the rifleman aiming over the wall
    A, T = pz(0.30, 0.86, 0.60, 1, h=(0.14, 0.78), n=(0.10, 0.68), p=(-0.02, 0.38),
              l1=[(0.14, 0.22), (0.16, 0.0)], l2=[(-0.06, 0.16), (-0.12, 0.0)],
              a1=[(0.16, 0.50), (0.28, 0.58)], a2=[(0.26, 0.56), (0.42, 0.60)])

    def amid():
        beret(*A['h'])
        D(cv, ell(A['n'][0] - 0.005, A['n'][1] + 0.06, 0.03, 0.016), '#f4f2ec', outline=0.3)
        cv.shape(union(line([(0.345, 0.50), (0.42, 0.485)], 0.03), line([(0.42, 0.485), (0.66, 0.47)], 0.012)), '#5a3a20', bevel=0.006, gloss=0.4,
                 shadow=0.3, outline=0.5)
    fig(cv, A, 0.60, navy, legc='#3a3a44', skin=skin, feet='#2a2018', mid=amid)
    # the second, kneeling and watching, rifle upright
    B, T2 = pz(0.70, 0.88, 0.56, 1, h=(0.06, 0.80), n=(0.03, 0.70), p=(-0.02, 0.36),
               l1=[(0.14, 0.24), (0.16, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
               a1=[(0.12, 0.52), (0.18, 0.62)], a2=[(0.10, 0.54), (0.16, 0.44)])

    def bmid():
        beret(*B['h'])
        D(cv, ell(B['n'][0] + 0.005, B['n'][1] + 0.06, 0.03, 0.016), '#f4f2ec', outline=0.3)
        rx_, ry_ = B['a1'][1]
        cv.shape(union(line([(rx_ - 0.005, ry_ + 0.12), (rx_, ry_ + 0.02)], 0.024), line([(rx_, ry_ + 0.02), (rx_ + 0.012, ry_ - 0.22)], 0.011)), '#5a3a20',
                 bevel=0.005, gloss=0.4, shadow=0.25, outline=0.5)
    fig(cv, B, 0.56, brown, legc='#3a3a44', skin=skin, feet='#2a2018', mid=bmid)
    # dry-stone wall in front of them
    wall = poly([(XL, 0.64), (XR, 0.62), (XR, 0.86), (XL, 0.88)])
    cv.shape(wall, vgrad('#a8a49a', '#6a665e', 0.62, 0.88), bevel=0.02, gloss=0.15, shadow=0.4)
    rng = cv.rng
    st = []
    for j, y in enumerate(np.arange(0.65, 0.87, 0.055)):
        for x in np.arange(XMIN - 0.05 + (j % 2) * 0.05, XMAX + 0.05, 0.10):
            st.append((x + 0.05, y + 0.026, 0.045 + 0.008 * rng.random(), 0.024))
    cv.shape(ells(st) * wall, vgrad('#bcb8ae', '#8a867c', 0.62, 0.88), bevel=0.012, gloss=0.2, shadow=0.2, outline=0.4)
    ground(cv, 0.90, '#7a6a3e', tex=0.3)
    cv.shape(ells([(0.1 + 0.8 * rng.random(), 0.93 + 0.05 * rng.random(), 0.015, 0.008) for _ in range(10)]), '#d8782a', bevel=0.003, shadow=0.1, outline=0.3)
    return fin(cv, 'jade')


# ==== END OF SCENES


MA_IDS = ['hz_wild_harvesters', 'hz_trailblazer', 'hz_medjay', 'hz_tomb_robbers', 'hz_elephant_archers', 'hz_covered_ram', 'hz_dromedarius',
          'hz_horse_transport', 'hz_corvus_galley', 'hz_road_builders', 'hz_bematist', 'hz_venator', 'hz_flame_engine', 'hz_cretan_archers']
MB_IDS = ['hz_grain_barge', 'hz_hobelars', 'hz_siege_miners', 'hz_assarters', 'hz_pontoon_train', 'hz_barber_surgeon', 'hz_mule_train',
          'hz_herring_buss', 'hz_horse_artillery', 'hz_navvies', 'hz_sappers', 'hz_conestoga_wagon', 'hz_packet_ship', 'hz_survey_barque']
MC_IDS = ['hz_motor_war_car', 'hz_rifled_field_gun', 'hz_flame_pioneers', 'hz_market_hunters', 'hz_wildlife_capture_team', 'hz_polar_party',
          'hz_long_range_patrol', 'hz_detective_squad', 'hz_motor_torpedo_boat', 'hz_tramp_steamer', 'hz_survey_ship', 'hz_mounted_rifles',
          'hz_trench_sniper', 'hz_francs_tireurs']


def make_sheets(outdir, tag='icon'):
    """Contact sheets of at most 14 icons: each cell shows the 192 px preview, the true 64 px button and a 32 px copy."""
    from PIL import Image, ImageDraw
    outs = []
    for n, ids in enumerate((MA_IDS, MB_IDS, MC_IDS), 1):
        ids = [k for k in ids if os.path.exists(os.path.join(outdir, 'png', k + '.png'))]
        if not ids:
            continue
        cols = 5
        rows = int(math.ceil(len(ids) / float(cols)))
        cw, ch = 204, 290
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
        dr = ImageDraw.Draw(sh)
        for i, k in enumerate(ids):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            big = Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB')
            sh.paste(big, (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 72, y + 230))
            dr.text((x, y + 266), k[3:30], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r8_units_a_%s_%d.png' % (tag, n))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    import sheet
    from multiprocessing import Pool
    outdir = os.path.join(HERE, 'out')
    keys = [k for k in sys.argv[1:] if k in ICONS] or list(ICONS.keys())
    with Pool(min(2, len(keys))) as pool:
        res = pool.map(sheet._work, [('icons_r8_units_a', k, outdir) for k in keys], chunksize=1)
    errs = [(k, e) for k, e in res if e]
    for k, e in errs:
        print('ERROR in', k, '\n', e)
    print('mode %s: ok %d, errors %d' % (_P.MODE, len(res) - len(errs), len(errs)))
    for p in make_sheets(outdir):
        print(p)
    print('DONE')
