"""Horizons round 8 "Crescendo" - painter r8-art-world: batch WA (16 animals) and batch WC (24 native cultures).

WA: one icon per animal (`hz_<animal>`), the animal whole in its habitat, fin(cv, 'jade'). The folklore and remains
    buildings are aliases of these icons (nothing painted for them); the reskin rows are not ours.
WC: 24 culture wonders (`hz_culture_<people>`, World Wonders: fin(cv, 'gold', 'gold'); the same picture is the button of
    the culture resource and of the unit combat) and 24 culture units (fin(cv, 'jade')). Peoples are shown in their own
    dress, craft and architecture.

Every picture is original: shapes, light and colour in code. Icons only (no splash: live culture wonders have no
movie, see staging/WC/notes_WC.md decision 2).

Render (from HZ\\art):  python icons_r8_world.py [ids]        -> out/png, out/big, sheets out/r8_world_icon_N.png
                       python icons_r8_world.py --sheets     -> only rebuild the sheets from the existing pictures
At most two render processes at a time (round-8 rule).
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
import kit_people as KP

ICONS = {}
OW = 0.010          # outline width that survives the 6x reduction of an icon


def scene(fn):
    ICONS[fn.__name__] = fn
    return fn


# ============================================================== geometry helpers
def cr(pts, n=10, closed=True):
    """Catmull-Rom spline through control points -> dense point list."""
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
    """Tapered capsule chain through pts with a width per point (a single number = constant width)."""
    if not isinstance(ws, (list, tuple)):
        ws = [ws] * len(pts)
    im, d = _P._new()
    _limb_draw(d, pts, ws)
    return _P._arr(im, soft)


def limbs(items, soft=0.6):
    im, d = _P._new()
    for pts, ws in items:
        if not isinstance(ws, (list, tuple)):
            ws = [ws] * len(pts)
        _limb_draw(d, pts, ws)
    return _P._arr(im, soft)


def curve(pts, w, soft=0.6, n=8):
    """Smooth open stroke through control points."""
    return line(cr(pts, n, closed=False), w, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww, joint='curve')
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


def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def bez(p0, p1, p2, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def blade(path, w0, w1=0.0):
    """Tapering ribbon polygon along a polyline."""
    n = len(path)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1])


def mapper(x, base, s, d=1):
    """Local (u forward, v up; unit s) -> screen point."""
    return lambda u, v: (x + d * u * s, base - v * s)


def MP(M, pts):
    return [M(u, v) for (u, v) in pts]


def chain(start, angs, lens):
    """Joint chain in a v-up frame: angles from straight down, + = forward."""
    pts = [start]
    u, v = start
    for A, L in zip(angs, lens):
        r = math.radians(A)
        u += math.sin(r) * L
        v -= math.cos(r) * L
        pts.append((u, v))
    return pts


def vmask(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


def hmask(x0, x1):
    return np.clip((XN - x0) / (x1 - x0), 0, 1)


def sample(m, x, y):
    j = int(round(y * (U - 1)))
    i = int(round(X0 + x * (U - 1)))
    if 0 <= j < H and 0 <= i < W:
        return float(m[j, i])
    return 0.0


# ============================================================== paint helpers
def shp(cv, m, col, bv=0.015, gloss=0.25, sh=0.3, ol=0.55, ow=OW, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow, grad=grad)


def det(cv, m, col, ol=0.0, bv=0.0, gloss=0.0, ow=0.007):
    """Detail that sits on another shape (no shadow)."""
    cv.shape(m, col, bevel=bv, gloss=gloss, shadow=0, outline=ol, ow=ow, grad=0)


def rimlight(cv, m, col='#ffffff', dx=0.006, dy=0.008, k=0.45):
    cv.add(col, np.clip(m - shift(m, dx, dy), 0, 1) * k)


def eye(cv, x, y, r, iris=None, pupil='#100a06', hl=True):
    if iris is not None:
        cv.over('#1a120a', ell(x, y, r * 1.25, soft=0.8))
        cv.over(iris, ell(x, y, r, soft=0.8))
        cv.over(pupil, ell(x, y, r * 0.5, soft=0.8))
    else:
        cv.over(pupil, ell(x, y, r, soft=0.8))
    if hl:
        cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.35, r * 0.4, soft=0.6) * 0.9)


def bg(cv, top, bottom, y0=0.0, y1=0.8, clouds=0.0, cl='#ffffff', cs=5):
    cv.fill(vgrad(top, bottom, y0, y1))
    if clouds:
        n = noise(cv.rng, cs, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(y1, 0.01), 0, 1))


def ground(cv, y, col, col2=None, rough=0.25, haze=None, hz=0.4):
    m = band(y, 1.05, 1.0)
    g = vgrad(lighten(col, 0.10), col2 if col2 is not None else darken(col, 0.35), y, 1.0)
    n = noise(cv.rng, 14, 3)
    g = g * (1 - rough / 2 + rough * n[..., None])
    cv.over(np.clip(g, 0, 1), m)
    if haze is not None:
        cv.over(haze, np.clip(1 - np.abs(YN - y) / 0.05, 0, 1) * hz)


def ground(cv, y, col, col2=None, rough=0.25, haze=None, hz=0.4):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_ground(cv, y, lighten(col, 0.10), col2 if col2 is not None else darken(col, 0.35), rough, 14)
    if haze is not None:
        cv.over(haze, np.clip(1 - np.abs(YN - y) / 0.05, 0, 1) * hz)


def ridge(cv, pts, col, col2=None, y_bottom=1.05, ol=0.0, sh=0.0, bv=0.0, smooth=True, gloss=0.0):
    """A land mass whose top follows pts (x ascending); filled down to y_bottom, full picture width."""
    top = cr(pts, 8, closed=False) if smooth else list(pts)
    P = [(XMIN - 0.1, y_bottom), (XMIN - 0.1, top[0][1])] + top + [(XMAX + 0.1, top[-1][1]), (XMAX + 0.1, y_bottom)]
    m = poly(P, soft=0.8)
    ys = [p[1] for p in pts]
    fill = vgrad(col, col2 if col2 is not None else darken(col, 0.3), min(ys), max(ys) + 0.25)
    if bv or ol or sh:
        cv.shape(m, fill, bevel=bv, gloss=gloss, shadow=sh, outline=ol, ow=OW, grad=0)
    else:
        cv.over(fill, m)
    return m


def grass(cv, rng, x0, x1, y0, y1, n, h, col, w=0.007, lean=0.3, k=1.0):
    """n blades rooted between y0 and y1."""
    segs = []
    for _ in range(n):
        x = x0 + (x1 - x0) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        hh = h * (0.6 + 0.6 * rng.random()) * (0.6 + 0.4 * (y - y0) / max(1e-3, y1 - y0))
        dx = (rng.random() - 0.5) * 2 * lean * hh
        segs.append([(x, y), (x + dx * 0.5, y - hh * 0.6), (x + dx, y - hh)])
    m = lines(segs, w)
    cv.over(col, m * k)
    return m


def fur(cv, rng, m, n, length, ang, col, w=0.005, jitter=25, k=0.5, box=(0, 0, 1, 1)):
    """Short strokes inside mask m (hair texture). ang in degrees on screen (0 = right, 90 = down)."""
    x0, y0, x1, y1 = box
    segs = []
    tries = 0
    while len(segs) < n and tries < n * 30:
        tries += 1
        x = x0 + (x1 - x0) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        if sample(m, x, y) < 0.5:
            continue
        a = math.radians(ang + (rng.random() - 0.5) * 2 * jitter)
        L = length * (0.6 + 0.8 * rng.random())
        segs.append([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)])
    if segs:
        cv.over(col, lines(segs, w) * m * k)


def spots_in(rng, m, n, box, minsep=0.0):
    x0, y0, x1, y1 = box
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 40:
        tries += 1
        x = x0 + (x1 - x0) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        if sample(m, x, y) < 0.6:
            continue
        if minsep and any((x - a) ** 2 + (y - b) ** 2 < minsep * minsep for a, b in pts):
            continue
        pts.append((x, y))
    return pts


def puffs(cv, pts, col='#ffffff', a=0.6, soft=3.0):
    m = Z()
    for (x, y, r) in pts:
        m = union(m, ell(x, y, r, soft=soft))
    cv.over(col, m * a)


def mist(cv, y, h, col='#f0f0ea', a=0.5):
    cv.over(col, np.clip(1 - np.abs(YN - y) / h, 0, 1) ** 1.5 * a)


def sun_glow(cv, x, y, r, col, k=0.6):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** 2 * k)


# ------------------------------------------------------------ plants
def acacia(cv, x, base, s, col='#3a3a22', trunk='#3a2a20', sil=False):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, s, col, trunk, half=0.62, top=0.88, thick=0.14, sil=sil)


def spruce(cv, x, base, s, col='#24493a', trunk='#3a2a1c', snow=None, k=1.0):
    pts = [(x, base - s)]
    n = 5
    for i in range(n):
        t = (i + 1) / n
        y = base - s + s * 0.92 * t
        w = s * (0.08 + 0.24 * t)
        pts = [(x - w, y), (x - w * 0.45, y - s * 0.04)] + pts + [(x + w * 0.45, y - s * 0.04), (x + w, y)]
    m = poly(pts)
    cv.shape(rect(x - s * 0.03, base - s * 0.1, x + s * 0.03, base), trunk, bevel=0.003, shadow=0.1 * k, outline=0.3 * k, ow=0.006)
    cv.shape(m, col, bevel=s * 0.05, gloss=0.1, shadow=0.2 * k, outline=0.4 * k, ow=0.007)
    if snow:
        sm = Z()
        for i in range(n):
            t = (i + 1) / n
            y = base - s + s * 0.92 * t
            w = s * (0.08 + 0.24 * t)
            sm = union(sm, ell(x - w * 0.3, y - s * 0.05, w * 0.55, s * 0.025))
        cv.over(snow, sm * m * 0.85)
    return m


def palm(cv, x, base, s, lean=0.08, leaf='#3f8a3c', trunk='#8a6a44', k=1.0):
    tx, ty = x + lean * s, base - s
    cv.shape(curve([(x, base), (x + lean * s * 0.3, base - s * 0.5), (tx, ty)], s * 0.05), trunk, bevel=0.004,
             shadow=0.15 * k, outline=0.4 * k, ow=0.006)
    fr = []
    for a in (-170, -135, -100, -70, -40, -10, 15, 200):
        ex = tx + s * 0.42 * math.cos(math.radians(a))
        ey = ty + s * 0.42 * math.sin(math.radians(a)) + s * 0.16
        mx = tx + s * 0.25 * math.cos(math.radians(a))
        my = ty + s * 0.25 * math.sin(math.radians(a)) - s * 0.03
        fr.append(blade(bez((tx, ty), (mx, my), (ex, ey), 8), s * 0.09, s * 0.01))
    m = Z()
    for f in fr:
        m = union(m, f)
    cv.shape(m, leaf, bevel=0.006, gloss=0.1, shadow=0.15 * k, outline=0.4 * k, ow=0.006)


def banana(cv, x, base, s, leaf='#4f9a3a', stem='#6a8a3a', k=1.0):
    cv.shape(rect(x - s * 0.04, base - s * 0.55, x + s * 0.04, base), stem, bevel=0.006, shadow=0.15 * k, outline=0.4 * k, ow=0.006)
    m = Z()
    for (a, L) in ((-150, 0.55), (-115, 0.6), (-75, 0.62), (-35, 0.55), (-5, 0.45), (185, 0.45)):
        ex = x + s * L * math.cos(math.radians(a))
        ey = base - s * 0.55 + s * L * math.sin(math.radians(a)) + s * 0.12
        mx = x + s * L * 0.55 * math.cos(math.radians(a))
        my = base - s * 0.55 + s * L * 0.55 * math.sin(math.radians(a)) - s * 0.05
        m = union(m, blade(bez((x, base - s * 0.55), (mx, my), (ex, ey), 10), s * 0.16, s * 0.03))
    cv.shape(m, leaf, bevel=0.01, gloss=0.15, shadow=0.15 * k, outline=0.4 * k, ow=0.006)
    return m


def reeds(cv, rng, x0, x1, base, h, n, col='#5a7a30', head='#6a4a2a', w=0.008):
    segs = []
    heads = []
    for _ in range(n):
        x = x0 + (x1 - x0) * rng.random()
        hh = h * (0.6 + 0.4 * rng.random())
        dx = (rng.random() - 0.5) * 0.06
        segs.append([(x, base), (x + dx * 0.4, base - hh * 0.5), (x + dx, base - hh)])
        if rng.random() < 0.4:
            heads.append((x + dx, base - hh + 0.03, w * 1.1, 0.03))
    m = lines(segs, w)
    cv.shape(m, col, bevel=0, shadow=0.1, outline=0.35, ow=0.005, grad=0)
    if heads:
        cv.shape(ells(heads), head, bevel=0.004, shadow=0, outline=0.35, ow=0.005, grad=0)


def stones(cv, rng, pts, col='#8a8478', var=0.12):
    for (x, y, r) in pts:
        c = mix(col, lighten(col, 0.3) if rng.random() < 0.5 else darken(col, 0.2), rng.random() * var * 3)
        shp(cv, ell(x, y, r, r * 0.68), c, bv=r * 0.5, gloss=0.2, sh=0.3, ol=0.5)


# ============================================================== WA - ANIMALS
def rosettes(cv, rng, m, n, r, box, col='#24160c', centre=None):
    """Leopard rosettes: broken rings of 3-5 dark blobs, the centre slightly darker than the ground colour."""
    pts = spots_in(rng, m, n, box, minsep=r * 2.1)
    es = []
    cen = []
    for (x, y) in pts:
        rr = r * (0.8 + 0.4 * rng.random())
        k = int(rng.integers(3, 6))
        a0 = rng.random() * 6.28
        for j in range(k):
            a = a0 + j * 6.283 / k + rng.random() * 0.5
            es.append((x + rr * math.cos(a), y + rr * math.sin(a) * 0.85, rr * 0.42, rr * 0.34))
        cen.append((x, y, rr * 0.6, rr * 0.5))
    if centre is not None and cen:
        cv.over(centre, ells(cen) * m * 0.5)
    if es:
        cv.over(col, ells(es, soft=0.5) * m * 0.92)


@scene
def hz_leopard():
    cv = Canvas(8101)
    rng = cv.rng
    bg(cv, '#2a2050', '#f29a58', 0.0, 0.80)
    sun_glow(cv, 0.80, 0.78, 0.55, '#ffb070', 0.55)
    cv.over('#fff0c0', ell(0.80, 0.80, 0.07, soft=1.5) * band(-1, 0.80))
    ground(cv, 0.80, '#a87a3a', '#5a3a1c', rough=0.2, haze='#f0a868', hz=0.55)
    for (x, s_) in ((0.06, 0.12), (0.40, 0.07), (0.97, 0.10)):
        acacia(cv, x, 0.81, s_, trunk='#4a2a2c', sil=True)
    grass(cv, rng, XMIN, XMAX, 0.84, 1.0, 140, 0.05, '#6a4420', w=0.006, k=0.6)
    # the tree: crown across the top, trunk at the left, the main limb across the picture
    crown = ells([(-0.05, 0.10, 0.30, 0.09), (0.30, 0.07, 0.30, 0.08), (0.66, 0.09, 0.30, 0.08), (1.02, 0.12, 0.28, 0.08),
                  (0.15, 0.15, 0.22, 0.06), (0.52, 0.15, 0.22, 0.06), (0.86, 0.17, 0.2, 0.05)])
    twigs = lines([[(0.16, 0.68), (0.24, 0.40), (0.30, 0.16)], [(0.24, 0.42), (0.12, 0.18)], [(0.84, 0.60), (0.88, 0.36), (0.80, 0.16)],
                   [(0.88, 0.38), (0.98, 0.18)]], 0.022)
    shp(cv, twigs, '#3a2a22', bv=0.006, sh=0.15, ol=0.45)
    shp(cv, crown, '#3a4224', bv=0.03, sh=0.25, ol=0.45, gloss=0.1)
    fur(cv, rng, crown, 160, 0.02, 90, '#5a6a34', w=0.006, jitter=80, k=0.6, box=(XMIN, 0.0, XMAX, 0.25))
    limbm = union(blade([(-0.30, 0.745), (0.10, 0.705), (0.45, 0.665), (0.80, 0.625), (1.30, 0.565)], 0.10, 0.06),
                  limb([(0.05, 1.05), (0.07, 0.86), (0.10, 0.72)], [0.11, 0.10, 0.09]))
    shp(cv, limbm, '#5a4030', bv=0.025, sh=0.35, ol=0.6, gloss=0.15)
    fur(cv, rng, limbm, 60, 0.04, 175, '#3a2618', w=0.005, jitter=10, k=0.5, box=(XMIN, 0.5, XMAX, 1.0))
    # --- the leopard, lying along the limb, head turned to the viewer
    coat = '#dfa646'
    tail = limb([(0.215, 0.58), (0.17, 0.64), (0.15, 0.74), (0.16, 0.84), (0.195, 0.90), (0.228, 0.895)],
                [0.052, 0.046, 0.043, 0.041, 0.038, 0.03])
    hind = limb([(0.30, 0.60), (0.285, 0.70), (0.28, 0.77)], [0.075, 0.052, 0.046])
    hpaw = ell(0.287, 0.785, 0.036, 0.026)
    fore = limb([(0.62, 0.575), (0.635, 0.68), (0.632, 0.775)], [0.08, 0.052, 0.046])
    fpaw = ell(0.638, 0.792, 0.038, 0.027)
    body = blob([(0.205, 0.585), (0.23, 0.525), (0.31, 0.485), (0.43, 0.47), (0.56, 0.47), (0.655, 0.485), (0.715, 0.53),
                 (0.72, 0.585), (0.66, 0.615), (0.50, 0.625), (0.34, 0.635), (0.24, 0.63)])
    neck = blob([(0.63, 0.50), (0.69, 0.45), (0.76, 0.44), (0.80, 0.50), (0.75, 0.56), (0.66, 0.57)])
    head = blob([(0.69, 0.42), (0.72, 0.385), (0.765, 0.375), (0.81, 0.385), (0.84, 0.42), (0.835, 0.47), (0.805, 0.51),
                 (0.765, 0.525), (0.725, 0.51), (0.695, 0.47)])
    ears = ells([(0.703, 0.385, 0.028, 0.026), (0.827, 0.385, 0.028, 0.026)])
    shp(cv, tail, coat, bv=0.015, sh=0.3, ol=0.6)
    allm = union(body, hind, hpaw, fore, fpaw, neck)
    shp(cv, allm, coat, bv=0.03, sh=0.4, ol=0.6, gloss=0.3)
    cv.over('#f6e6c0', allm * blur(vmask(0.585, 0.63) * body, 0.008) * 0.75)
    shp(cv, ears, darken(coat, 0.35), bv=0.008, sh=0.1, ol=0.6)
    det(cv, ells([(0.706, 0.39, 0.014, 0.013), (0.824, 0.39, 0.014, 0.013)]), '#f2d6b0')
    shp(cv, head, coat, bv=0.025, sh=0.2, ol=0.6, gloss=0.3)
    rosettes(cv, rng, union(body, neck), 26, 0.016, (0.2, 0.46, 0.75, 0.63), centre='#b87a2a')
    rosettes(cv, rng, union(hind, fore), 6, 0.011, (0.26, 0.6, 0.66, 0.78))
    tm = spots_in(rng, tail, 9, (0.14, 0.58, 0.24, 0.9), minsep=0.03)
    cv.over('#24160c', ells([(x, y, 0.014, 0.011) for (x, y) in tm]) * tail * 0.9)
    cv.over('#24160c', tail * ell(0.22, 0.90, 0.025) * 0.95)
    hs = spots_in(rng, head, 18, (0.70, 0.38, 0.83, 0.45), minsep=0.016)
    cv.over('#24160c', ells([(x, y, 0.006, 0.006) for (x, y) in hs]) * head * 0.9)
    det(cv, ell(0.765, 0.493, 0.045, 0.032), '#f6ead2')
    cv.over('#f6ead2', ell(0.765, 0.515, 0.035, 0.02) * head * 0.9)
    eye(cv, 0.737, 0.438, 0.012, iris='#c8c43a')
    eye(cv, 0.793, 0.438, 0.012, iris='#c8c43a')
    det(cv, poly([(0.75, 0.468), (0.78, 0.468), (0.765, 0.485)]), '#6a3a2a')
    cv.over('#3a2016', lines([[(0.765, 0.485), (0.765, 0.497)], [(0.745, 0.505), (0.765, 0.497), (0.785, 0.505)]], 0.004) * 0.8)
    rimlight(cv, union(allm, head), '#ffd890', 0.006, 0.008, 0.35)
    return fin(cv, 'jade')


def felid_side(cv, x, base, s, d=1, col='#b88a58', belly='#efe0c4', tip='#2a1c14', muzzle='#f2e8d6'):
    """Big cat standing in profile (puma build): s = shoulder height."""
    M = mapper(x, base, s, d)
    far = darken(col, 0.3)
    ffore = limb(MP(M, [(0.36, 0.70), (0.34, 0.40), (0.32, 0.07)]), [0.15 * s, 0.10 * s, 0.085 * s])
    fhind = limb(MP(M, [(-0.44, 0.60), (-0.50, 0.25), (-0.42, 0.07)]), [0.13 * s, 0.09 * s, 0.08 * s])
    fpaws = ells([(M(0.36, 0.035)[0], M(0, 0.035)[1], 0.065 * s, 0.04 * s), (M(-0.38, 0.035)[0], M(0, 0.035)[1], 0.06 * s, 0.04 * s)])
    shp(cv, union(ffore, fhind, fpaws), far, bv=0.012, sh=0.3, ol=0.6)
    tailm = limb(MP(M, cr([(-0.62, 0.92), (-0.84, 0.86), (-0.98, 0.62), (-1.0, 0.36), (-0.93, 0.22), (-0.83, 0.26)], 5, closed=False)),
                 [w * s for w in np.linspace(0.11, 0.085, 26)])
    shp(cv, tailm, col, bv=0.012, sh=0.3, ol=0.6)
    cv.over(tip, tailm * ell(*M(-0.88, 0.235), 0.10 * s, 0.08 * s) * 0.95)
    body = blob(MP(M, [(0.60, 0.80), (0.56, 0.58), (0.42, 0.47), (0.10, 0.44), (-0.25, 0.46), (-0.48, 0.52), (-0.64, 0.66),
                       (-0.67, 0.86), (-0.56, 1.00), (-0.30, 0.97), (0.05, 0.95), (0.32, 1.00), (0.48, 1.02), (0.60, 0.95)]))
    neck = blob(MP(M, [(0.40, 0.98), (0.56, 1.08), (0.70, 1.13), (0.80, 1.05), (0.68, 0.86), (0.52, 0.76)]))
    nfore = limb(MP(M, [(0.47, 0.72), (0.49, 0.40), (0.50, 0.07)]), [0.16 * s, 0.10 * s, 0.085 * s])
    nhind = union(blob(MP(M, [(-0.36, 0.86), (-0.28, 0.70), (-0.36, 0.50), (-0.56, 0.40), (-0.67, 0.56), (-0.62, 0.82)])),
                  limb(MP(M, [(-0.55, 0.46), (-0.61, 0.24), (-0.53, 0.07)]), [0.12 * s, 0.085 * s, 0.08 * s]))
    npaws = ells([(M(0.54, 0.035)[0], M(0, 0.035)[1], 0.07 * s, 0.04 * s), (M(-0.49, 0.035)[0], M(0, 0.035)[1], 0.065 * s, 0.04 * s)])
    head = blob(MP(M, [(0.66, 1.14), (0.72, 1.21), (0.82, 1.22), (0.90, 1.17), (0.97, 1.10), (0.995, 1.05), (0.975, 1.00),
                       (0.90, 0.975), (0.80, 0.985), (0.70, 1.03)]))
    ear_f = ell(*M(0.70, 1.22), 0.035 * s, 0.045 * s)
    shp(cv, ear_f, far, bv=0.006, sh=0, ol=0.6)
    allm = union(body, neck, nfore, nhind, npaws)
    shp(cv, allm, col, bv=0.03, sh=0.4, ol=0.6, gloss=0.3)
    by = M(0, 0.62)[1]
    cv.over(belly, allm * body * blur(vmask(by, M(0, 0.45)[1]), 0.01) * 0.75)
    shp(cv, head, col, bv=0.02, sh=0.15, ol=0.6, gloss=0.3)
    ear_n = ell(*M(0.755, 1.235), 0.036 * s, 0.048 * s)
    shp(cv, ear_n, col, bv=0.006, sh=0.05, ol=0.6)
    cv.over(tip, ear_n * vmask(M(0, 1.24)[1], M(0, 1.30)[1]) * 0 + ear_n * ell(*M(0.77, 1.26), 0.03 * s, 0.03 * s) * 0.7)
    cv.over(muzzle, head * ell(*M(0.93, 1.015), 0.075 * s, 0.05 * s) * 0.95)
    cv.over(muzzle, neck * ell(*M(0.72, 0.98), 0.07 * s, 0.09 * s) * 0.6)
    cv.over('#4a2e1e', head * ell(*M(0.925, 1.045), 0.03 * s, 0.018 * s) * 0.6)
    cv.over('#3a2218', ell(*M(0.99, 1.06), 0.022 * s, 0.017 * s))
    eye(cv, *M(0.86, 1.115), 0.022 * s, iris='#c8a43a')
    cv.over('#3a2218', ell(*M(0.82, 1.12), 0.012 * s, 0.04 * s) * 0.3)
    rimlight(cv, union(allm, head), '#ffffff', 0.006, 0.008, 0.35)
    return allm


@scene
def hz_puma():
    cv = Canvas(8102)
    rng = cv.rng
    bg(cv, '#7fa6cc', '#e8eef0', 0.0, 0.70, clouds=0.25)
    K.mountains(cv, 0.66, '#7a8aa0', n=4, height=0.30, snow=True)
    ridge(cv, [(XMIN, 0.62), (0.2, 0.60), (0.5, 0.64), (0.8, 0.60), (XMAX, 0.63)], '#6a7a6a', '#4a5a4a')
    mist(cv, 0.64, 0.05, '#e8eef0', 0.4)
    # the ledge
    led = poly([(XMIN - 0.1, 0.80), (0.08, 0.76), (0.30, 0.745), (0.62, 0.75), (0.86, 0.76), (XMAX + 0.1, 0.78), (XMAX + 0.1, 1.1),
                (XMIN - 0.1, 1.1)])
    shp(cv, led, vgrad('#b0a898', '#5a5248', 0.74, 1.0), bv=0.03, sh=0.3, ol=0.6, gloss=0.15, grad=0)
    cracks = lines([[(0.12, 0.80), (0.18, 0.88), (0.15, 0.98)], [(0.66, 0.79), (0.70, 0.90)], [(0.40, 0.84), (0.48, 0.86), (0.52, 0.96)]], 0.006)
    cv.mul(cracks * led, 0.45)
    cv.over('#d8b85a', ells([(0.30, 0.86, 0.04, 0.012), (0.80, 0.90, 0.05, 0.014), (0.55, 0.94, 0.03, 0.01)]) * led * 0.5)
    felid_side(cv, 0.53, 0.762, 0.355, d=-1)
    return fin(cv, 'jade')


@scene
def hz_coyote():
    cv = Canvas(8103)
    rng = cv.rng
    bg(cv, '#0e1a3e', '#4a5a86', 0.0, 0.78)
    sun_glow(cv, 0.27, 0.22, 0.42, '#c8d4ff', 0.35)
    moon = ell(0.27, 0.22, 0.105)
    cv.over('#eef0e2', moon)
    cv.over('#c8c8b4', ells([(0.24, 0.19, 0.025, 0.02), (0.31, 0.25, 0.03, 0.022), (0.26, 0.27, 0.015, 0.012)]) * moon * 0.7)
    K.stars(cv, 26, region=lambda x, y: y < 0.6 and (x - 0.27) ** 2 + (y - 0.22) ** 2 > 0.04)
    ridge(cv, [(XMIN, 0.74), (0.1, 0.72), (0.4, 0.75), (0.8, 0.70), (XMAX, 0.73)], '#2a3050', '#20243a')
    rise = ridge(cv, [(XMIN, 0.92), (0.15, 0.86), (0.45, 0.81), (0.7, 0.80), (0.95, 0.84), (XMAX, 0.88)], '#6a6a4a', '#2a2a20')
    grass(cv, rng, XMIN, XMAX, 0.82, 1.0, 160, 0.05, '#9a9468', w=0.006, k=0.7)
    # the coyote, sitting, head thrown back, howling at the moon (faces left)
    coat, rust, pale = '#b4a284', '#b8743c', '#ece2cc'
    tail = limb([(0.74, 0.77), (0.80, 0.81), (0.86, 0.815), (0.91, 0.80)], [0.07, 0.085, 0.08, 0.05])
    shp(cv, tail, coat, bv=0.02, sh=0.3, ol=0.6)
    cv.over('#1a1410', tail * ell(0.905, 0.80, 0.035) * 0.95)
    farleg = limb([(0.53, 0.60), (0.535, 0.72), (0.54, 0.80)], [0.05, 0.035, 0.032])
    shp(cv, farleg, darken(rust, 0.3), bv=0.008, sh=0.2, ol=0.6)
    haunch = ell(0.665, 0.715, 0.115, 0.095)
    body = blob([(0.76, 0.79), (0.775, 0.66), (0.72, 0.55), (0.62, 0.45), (0.53, 0.40), (0.46, 0.45), (0.445, 0.57), (0.47, 0.70),
                 (0.52, 0.80)])
    hind = union(limb([(0.66, 0.74), (0.62, 0.80)], [0.07, 0.05]), ell(0.60, 0.805, 0.05, 0.02))
    fore = limb([(0.485, 0.58), (0.48, 0.70), (0.475, 0.80)], [0.055, 0.04, 0.036])
    fpaw = ell(0.465, 0.805, 0.03, 0.016)
    neck = blob([(0.46, 0.47), (0.44, 0.36), (0.43, 0.28), (0.48, 0.25), (0.53, 0.33), (0.56, 0.44), (0.52, 0.50)])
    head = blob([(0.415, 0.30), (0.40, 0.25), (0.37, 0.19), (0.345, 0.14), (0.355, 0.125), (0.39, 0.155), (0.43, 0.185),
                 (0.47, 0.22), (0.485, 0.27), (0.46, 0.31)])
    jaw = poly([(0.415, 0.29), (0.38, 0.235), (0.35, 0.185), (0.365, 0.18), (0.40, 0.22), (0.44, 0.27)])
    ears = polys([[(0.455, 0.215), (0.495, 0.165), (0.49, 0.235)], [(0.44, 0.22), (0.46, 0.17), (0.475, 0.225)]])
    shp(cv, ears, darken(rust, 0.15), bv=0.006, sh=0.1, ol=0.6)
    allm = union(haunch, body, hind, fore, fpaw, neck)
    shp(cv, allm, coat, bv=0.03, sh=0.4, ol=0.6, gloss=0.25)
    cv.over(rust, union(hind, fore, fpaw) * 0.8)
    cv.over(darken(coat, 0.3), allm * blob([(0.58, 0.47), (0.70, 0.55), (0.76, 0.66), (0.70, 0.60), (0.60, 0.53)]) * 0.5)
    cv.over(pale, allm * blob([(0.45, 0.40), (0.47, 0.48), (0.47, 0.60), (0.455, 0.56), (0.44, 0.45)]) * 0.8)
    shp(cv, union(head, jaw), coat, bv=0.015, sh=0.15, ol=0.6, gloss=0.25)
    cv.over(rust, head * blob([(0.37, 0.17), (0.40, 0.165), (0.43, 0.20), (0.40, 0.21)]) * 0.6)
    cv.over(pale, union(head, jaw) * blob([(0.37, 0.20), (0.40, 0.235), (0.43, 0.28), (0.42, 0.30), (0.39, 0.25)]) * 0.8)
    det(cv, poly([(0.365, 0.183), (0.395, 0.19), (0.38, 0.205)]), '#5a1c1c')
    cv.over('#141010', ell(0.348, 0.13, 0.012, 0.01))
    eye(cv, 0.432, 0.215, 0.009)
    rimlight(cv, union(allm, head), '#dfe6ff', 0.006, 0.006, 0.45)
    # the howl
    cv.over('#dfe6ff', union(arc(0.33, 0.12, 0.04, 0.035, 200, 280, 0.006), arc(0.33, 0.12, 0.07, 0.06, 205, 275, 0.006)) * 0.5)
    return fin(cv, 'jade')


@scene
def hz_wild_yak():
    cv = Canvas(8104)
    rng = cv.rng
    bg(cv, '#5f8fc0', '#e2eef6', 0.0, 0.62, clouds=0.25)
    K.mountains(cv, 0.58, '#8a98b0', n=4, height=0.26, snow=True)
    ground(cv, 0.58, '#7a8a5a', '#4a5a3a', rough=0.3, haze='#e2eef6', hz=0.5)
    snow = np.clip((noise(rng, 7, 3) - 0.48) * 4, 0, 1) * band(0.6, 1.1)
    cv.over('#f4f8fc', snow * 0.9)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 120, 0.04, '#5a6a3a', w=0.006, k=0.6)
    # body mass seen head-on: shoulders, the long skirt of hair to the ground
    coat = '#2a2224'
    legs = rects([(0.385, 0.80, 0.435, 0.90), (0.565, 0.80, 0.615, 0.90)])
    shp(cv, legs, '#1a1416', bv=0.008, sh=0.3, ol=0.6)
    det(cv, rects([(0.38, 0.885, 0.44, 0.905), (0.56, 0.885, 0.62, 0.905)]), '#3a3434')
    top = [(0.19, 0.86), (0.20, 0.62), (0.24, 0.46), (0.33, 0.34), (0.50, 0.30), (0.67, 0.34), (0.76, 0.46), (0.80, 0.62), (0.81, 0.86)]
    fringe = []
    n = 16
    for i in range(n + 1):
        x = 0.81 - (0.81 - 0.19) * i / n
        if 0.36 < x < 0.64:
            y = 0.80 + (0.02 if i % 2 else 0.0)
        else:
            y = 0.86 + (0.035 if i % 2 else 0.0)
        fringe.append((x, y))
    bm = poly(cr(top, 6, closed=False) + fringe)
    shp(cv, bm, vgrad('#4a3a36', coat, 0.3, 0.8), bv=0.05, sh=0.45, ol=0.65, gloss=0.2, grad=0)
    fur(cv, rng, bm, 220, 0.05, 92, '#5a4a44', w=0.006, jitter=12, k=0.6, box=(0.18, 0.3, 0.82, 0.9))
    fur(cv, rng, bm, 120, 0.04, 92, '#120c0c', w=0.006, jitter=12, k=0.5, box=(0.18, 0.4, 0.82, 0.9))
    # horns (behind the head top), pale and upswept
    for sx in (-1, 1):
        hp = [(0.5 + sx * 0.07, 0.44), (0.5 + sx * 0.16, 0.42), (0.5 + sx * 0.24, 0.37), (0.5 + sx * 0.27, 0.28), (0.5 + sx * 0.25, 0.20)]
        hm = limb(cr(hp, 6, closed=False), [0.06 - 0.05 * (i / 40.0) for i in range(41)])
        shp(cv, hm, hgrad('#efe8d8', '#9a9488', 0.5 - 0.3 * sx, 0.5 + 0.3 * sx) if sx < 0 else '#ddd6c6', bv=0.012, sh=0.3, ol=0.6, gloss=0.5)
        cv.over('#4a4440', hm * ell(0.5 + sx * 0.25, 0.20, 0.035) * 0.7)
    # the face
    face = blob([(0.43, 0.43), (0.50, 0.40), (0.57, 0.43), (0.585, 0.53), (0.57, 0.62), (0.55, 0.69), (0.50, 0.71), (0.45, 0.69),
                 (0.43, 0.62), (0.415, 0.53)])
    shp(cv, face, '#2e2628', bv=0.03, sh=0.3, ol=0.6, gloss=0.25)
    cv.over('#8a8480', face * blob([(0.45, 0.63), (0.50, 0.61), (0.55, 0.63), (0.555, 0.69), (0.50, 0.715), (0.445, 0.69)]) * 0.95)
    cv.over('#2a2022', ells([(0.477, 0.665, 0.012, 0.009), (0.523, 0.665, 0.012, 0.009)]))
    forelock = poly([(0.42, 0.44), (0.50, 0.405), (0.58, 0.44), (0.57, 0.52), (0.55, 0.47), (0.53, 0.53), (0.50, 0.475), (0.47, 0.53),
                     (0.45, 0.47), (0.43, 0.52)])
    shp(cv, forelock, '#3e3232', bv=0.01, sh=0.2, ol=0.5)
    eye(cv, 0.435, 0.545, 0.011)
    eye(cv, 0.565, 0.545, 0.011)
    rimlight(cv, union(bm, face), '#ffffff', 0.006, 0.007, 0.35)
    # breath steaming in the cold
    puffs(cv, [(0.44, 0.77, 0.04), (0.40, 0.81, 0.05), (0.35, 0.83, 0.05), (0.56, 0.77, 0.04), (0.60, 0.81, 0.05), (0.65, 0.83, 0.05)],
          '#ffffff', 0.55, soft=5.0)
    return fin(cv, 'jade')


@scene
def hz_irish_elk():
    cv = Canvas(8105)
    rng = cv.rng
    bg(cv, '#9fb0b0', '#e8ece0', 0.0, 0.74)
    ridge(cv, [(XMIN, 0.70), (0.1, 0.68), (0.45, 0.72), (0.8, 0.69), (XMAX, 0.71)], '#9aa890', '#8a9a80')
    mist(cv, 0.71, 0.06, '#f2f4ec', 0.6)
    ground(cv, 0.74, '#8a9a58', '#4a6a30', rough=0.3, haze='#eef0e6', hz=0.6)
    grass(cv, rng, XMIN, XMAX, 0.80, 1.0, 160, 0.05, '#5a7a30', w=0.006, k=0.7)
    coat, dark = '#ae7444', '#3e2a1c'
    far = darken(coat, 0.3)
    legs_far = limbs([([(0.49, 0.66), (0.48, 0.78), (0.49, 0.885)], [0.05, 0.03, 0.025]),
                      ([(0.28, 0.64), (0.29, 0.77), (0.28, 0.885)], [0.06, 0.032, 0.025])])
    shp(cv, legs_far, far, bv=0.008, sh=0.3, ol=0.6)
    body = blob([(0.17, 0.56), (0.23, 0.50), (0.38, 0.49), (0.48, 0.455), (0.56, 0.49), (0.60, 0.58), (0.58, 0.67), (0.50, 0.70),
                 (0.33, 0.705), (0.21, 0.69), (0.155, 0.63)])
    neck = blob([(0.47, 0.48), (0.54, 0.41), (0.62, 0.375), (0.68, 0.42), (0.66, 0.52), (0.60, 0.62), (0.52, 0.62)])
    head = blob([(0.60, 0.40), (0.645, 0.36), (0.70, 0.375), (0.76, 0.435), (0.79, 0.475), (0.775, 0.50), (0.72, 0.48),
                 (0.665, 0.46), (0.61, 0.45)])
    legs_near = limbs([([(0.545, 0.66), (0.565, 0.78), (0.555, 0.885)], [0.055, 0.032, 0.026]),
                       ([(0.235, 0.63), (0.205, 0.76), (0.235, 0.885)], [0.075, 0.035, 0.026])])
    tailm = limb([(0.16, 0.56), (0.145, 0.61)], [0.03, 0.024])
    allm = union(body, neck, legs_near, tailm)
    shp(cv, allm, coat, bv=0.03, sh=0.4, ol=0.6, gloss=0.25)
    cv.over('#efe0c8', allm * blob([(0.155, 0.56), (0.19, 0.53), (0.22, 0.58), (0.20, 0.65), (0.16, 0.64)]) * 0.85)
    cv.over(dark, allm * blob([(0.41, 0.49), (0.48, 0.455), (0.56, 0.49), (0.52, 0.53), (0.44, 0.53)]) * 0.9)
    cv.over(dark, allm * blade([(0.44, 0.50), (0.38, 0.58), (0.32, 0.69)], 0.04, 0.02) * 0.65)
    cv.over(dark, neck * blade([(0.60, 0.40), (0.62, 0.50), (0.60, 0.60)], 0.06, 0.05) * 0.55)
    cv.over(darken(coat, 0.4), allm * vmask(0.66, 0.71) * body * 0.4)
    det(cv, ells([(0.555, 0.888, 0.016, 0.008), (0.235, 0.888, 0.016, 0.008)]), '#1e1610')
    shp(cv, head, coat, bv=0.02, sh=0.15, ol=0.6, gloss=0.25)
    cv.over('#2a1c14', head * ell(0.785, 0.485, 0.015, 0.014))
    cv.over(lighten(coat, 0.4), head * ell(0.74, 0.475, 0.03, 0.012) * 0.5)
    shp(cv, poly([(0.625, 0.38), (0.585, 0.355), (0.60, 0.40)]), coat, bv=0.004, sh=0, ol=0.6)
    eye(cv, 0.675, 0.41, 0.009)
    # the antlers: two broad palms with upturned tines, spread wider than the animal is long
    bone = '#ece2c8'
    lpalm = [(0.64, 0.36), (0.58, 0.33), (0.47, 0.325), (0.36, 0.31), (0.25, 0.29), (0.15, 0.27), (0.10, 0.255), (0.095, 0.20),
             (0.15, 0.225), (0.16, 0.13), (0.22, 0.205), (0.255, 0.105), (0.30, 0.195), (0.345, 0.11), (0.385, 0.20),
             (0.43, 0.135), (0.455, 0.225), (0.51, 0.19), (0.52, 0.265), (0.58, 0.28), (0.645, 0.335)]
    rpalm = [(0.665, 0.355), (0.70, 0.32), (0.78, 0.29), (0.86, 0.255), (0.90, 0.235), (0.905, 0.17), (0.865, 0.205),
             (0.875, 0.115), (0.825, 0.20), (0.80, 0.125), (0.77, 0.215), (0.725, 0.18), (0.715, 0.265), (0.675, 0.30), (0.655, 0.335)]
    am = polys([lpalm, rpalm], soft=0.6)
    brow = union(limb([(0.645, 0.36), (0.69, 0.355), (0.715, 0.335)], [0.022, 0.018, 0.01]),
                 limb([(0.635, 0.36), (0.60, 0.355), (0.575, 0.37)], [0.02, 0.016, 0.01]))
    shp(cv, union(am, brow), bone, bv=0.012, sh=0.35, ol=0.6, gloss=0.35)
    cv.over('#c8b898', am * vmask(0.20, 0.34) * 0.4)
    return fin(cv, 'jade')


@scene
def hz_woolly_rhinoceros():
    cv = Canvas(8106)
    rng = cv.rng
    bg(cv, '#9aa4b2', '#e6e4dc', 0.0, 0.66, clouds=0.3, cl='#f4f4f0')
    ridge(cv, [(XMIN, 0.62), (0.0, 0.58), (0.3, 0.62), (0.7, 0.57), (1.0, 0.61), (XMAX, 0.60)], '#8a94a0', '#a8aca8')
    ground(cv, 0.64, '#b8a272', '#7a6640', rough=0.35, haze='#e6e4dc', hz=0.5)
    snow = np.clip((noise(rng, 10, 3) - 0.5) * 4, 0, 1) * band(0.64, 1.1)
    cv.over('#f6f6f2', snow * 0.8)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 140, 0.05, '#c8a85a', w=0.006, k=0.8)
    coat, top = '#6e4224', '#a06a3a'
    far = darken(coat, 0.35)
    farlegs = limbs([([(0.46, 0.66), (0.485, 0.855)], [0.085, 0.075]), ([(0.79, 0.62), (0.835, 0.855)], [0.10, 0.08])])
    shp(cv, farlegs, far, bv=0.012, sh=0.3, ol=0.6)
    body = blob([(0.30, 0.50), (0.355, 0.40), (0.44, 0.315), (0.53, 0.325), (0.65, 0.365), (0.77, 0.395), (0.85, 0.47), (0.87, 0.58),
                 (0.83, 0.68), (0.70, 0.725), (0.50, 0.735), (0.36, 0.70), (0.30, 0.62)])
    head = blob([(0.36, 0.44), (0.29, 0.49), (0.21, 0.57), (0.14, 0.655), (0.115, 0.715), (0.14, 0.755), (0.20, 0.75), (0.28, 0.70),
                 (0.37, 0.64)])
    nearlegs = limbs([([(0.39, 0.66), (0.335, 0.855)], [0.10, 0.08]), ([(0.73, 0.64), (0.70, 0.855)], [0.115, 0.085])])
    tailm = limb([(0.855, 0.52), (0.885, 0.62)], [0.02, 0.016])
    allm = union(body, nearlegs, tailm)
    shp(cv, allm, vgrad(top, coat, 0.32, 0.72), bv=0.04, sh=0.45, ol=0.6, gloss=0.2, grad=0)
    # shaggy skirt of hair under the belly and the throat (one ragged mass, not strands)
    fr = [(0.84, 0.64), (0.62, 0.68), (0.36, 0.66), (0.30, 0.60)]
    n = 22
    for i in range(n + 1):
        x = 0.30 + (0.84 - 0.30) * i / n
        fr.append((x, 0.755 + (0.025 if i % 2 else 0.0) - 0.04 * abs(x - 0.57) / 0.27))
    fringe = poly(fr)
    shp(cv, fringe, darken(coat, 0.15), bv=0.01, sh=0.2, ol=0.5)
    shp(cv, nearlegs * (1 - fringe), coat, bv=0.02, sh=0.2, ol=0.6)
    det(cv, ells([(0.335, 0.858, 0.04, 0.012), (0.70, 0.858, 0.045, 0.012)]), '#2a1c14')
    fur(cv, rng, allm, 200, 0.04, 100, '#4a2a16', w=0.006, jitter=20, k=0.6, box=(0.28, 0.3, 0.9, 0.8))
    fur(cv, rng, allm, 80, 0.035, 100, '#c08a50', w=0.005, jitter=20, k=0.5, box=(0.3, 0.3, 0.88, 0.5))
    shp(cv, head, vgrad(top, coat, 0.44, 0.76), bv=0.025, sh=0.2, ol=0.6, gloss=0.2, grad=0)
    fur(cv, rng, head, 50, 0.03, 120, '#4a2a16', w=0.005, jitter=20, k=0.5, box=(0.1, 0.42, 0.4, 0.78))
    ear = poly([(0.335, 0.455), (0.345, 0.395), (0.37, 0.45)])
    shp(cv, ear, coat, bv=0.004, sh=0, ol=0.6)
    horn = poly(cr([(0.125, 0.685), (0.112, 0.60), (0.10, 0.52), (0.095, 0.445), (0.115, 0.50), (0.15, 0.585), (0.205, 0.655)], 6))
    shp(cv, horn, vgrad('#3a3430', '#6a5a4a', 0.44, 0.7), bv=0.012, sh=0.35, ol=0.65, gloss=0.4, grad=0)
    horn2 = poly([(0.215, 0.625), (0.215, 0.565), (0.25, 0.605)])
    shp(cv, horn2, '#4a4038', bv=0.006, sh=0.2, ol=0.6, gloss=0.4)
    eye(cv, 0.255, 0.615, 0.008)
    rimlight(cv, union(allm, head), '#ffffff', 0.006, 0.008, 0.3)
    return fin(cv, 'jade')


@scene
def hz_diprotodon():
    cv = Canvas(8107)
    rng = cv.rng
    bg(cv, '#6aa0d0', '#eee6c8', 0.0, 0.68)
    ground(cv, 0.68, '#c07040', '#7a3a1e', rough=0.3, haze='#eee6c8', hz=0.4)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 120, 0.05, '#d8b85a', w=0.006, k=0.8)
    # eucalyptus: smooth pale trunks, sparse olive crowns
    for (x, b, h, lean, k) in ((0.10, 0.72, 0.62, -0.05, 0.85), (0.92, 0.74, 0.66, 0.06, 0.85), (0.70, 0.69, 0.5, 0.02, 0.6),
                               (0.30, 0.69, 0.48, -0.03, 0.6)):
        tr = union(curve([(x, b), (x + lean * 0.5, b - h * 0.5), (x + lean, b - h)], 0.035 * k + 0.008),
                   curve([(x + lean * 0.5, b - h * 0.55), (x + lean * 0.5 + 0.08, b - h * 0.85)], 0.02 * k))
        col = mix('#e8e2d6', '#9aa4a0', 1 - k)
        crown = ells([(x + lean, b - h - 0.02, 0.12 * k, 0.06 * k), (x + lean + 0.09, b - h * 0.88, 0.08 * k, 0.045 * k),
                      (x + lean - 0.09, b - h * 0.92, 0.08 * k, 0.045 * k)])
        cv.shape(crown, mix('#6a7a4a', '#a8b090', 1 - k), bevel=0.015, gloss=0.05, shadow=0.15, outline=0.4 * k, ow=0.007, grad=0.1)
        cv.shape(tr, col, bevel=0.008, gloss=0.3, shadow=0.2, outline=0.45 * k, ow=0.007)
        cv.over('#c8907a', tr * np.clip((noise(rng, 18, 2) - 0.6) * 4, 0, 1) * 0.6)
    coat = '#7a6250'
    far = darken(coat, 0.35)
    farlegs = limbs([([(0.56, 0.64), (0.545, 0.855)], [0.10, 0.09]), ([(0.37, 0.64), (0.39, 0.855)], [0.11, 0.09])])
    shp(cv, farlegs, far, bv=0.012, sh=0.3, ol=0.6)
    body = blob([(0.20, 0.58), (0.22, 0.46), (0.30, 0.395), (0.44, 0.365), (0.58, 0.38), (0.68, 0.43), (0.74, 0.52), (0.74, 0.62),
                 (0.68, 0.70), (0.50, 0.725), (0.32, 0.715), (0.22, 0.665)])
    head = blob([(0.655, 0.455), (0.74, 0.43), (0.82, 0.47), (0.88, 0.54), (0.905, 0.615), (0.885, 0.67), (0.82, 0.685), (0.74, 0.665),
                 (0.68, 0.60)])
    nearlegs = limbs([([(0.635, 0.64), (0.655, 0.855)], [0.11, 0.10]), ([(0.30, 0.64), (0.27, 0.855)], [0.12, 0.10])])
    allm = union(body, nearlegs)
    shp(cv, allm, coat, bv=0.04, sh=0.45, ol=0.6, gloss=0.2)
    cv.over(darken(coat, 0.45), allm * union(nearlegs, vmask(0.74, 0.86)) * vmask(0.70, 0.80) * 0.6)
    cv.over('#a8927a', allm * body * vmask(0.62, 0.72) * 0.5)
    det(cv, ells([(0.66, 0.86, 0.06, 0.016), (0.26, 0.86, 0.065, 0.016)]), '#3a2a20')
    fur(cv, rng, allm, 220, 0.03, 110, '#5a463a', w=0.005, jitter=25, k=0.6, box=(0.18, 0.35, 0.78, 0.86))
    fur(cv, rng, allm, 90, 0.03, 110, '#a08a74', w=0.005, jitter=25, k=0.45, box=(0.18, 0.35, 0.78, 0.55))
    shp(cv, head, coat, bv=0.03, sh=0.25, ol=0.6, gloss=0.2)
    cv.over('#b8a48e', head * blob([(0.80, 0.56), (0.88, 0.57), (0.89, 0.66), (0.82, 0.68), (0.76, 0.64)]) * 0.75)
    fur(cv, rng, head, 50, 0.025, 120, '#5a463a', w=0.005, jitter=25, k=0.5, box=(0.65, 0.43, 0.9, 0.68))
    cv.over('#241a14', ell(0.895, 0.615, 0.024, 0.026))
    ear = ell(0.715, 0.445, 0.03, 0.026)
    shp(cv, ear, darken(coat, 0.1), bv=0.006, sh=0.1, ol=0.6)
    eye(cv, 0.80, 0.53, 0.009)
    rimlight(cv, union(allm, head), '#fff6e0', 0.006, 0.008, 0.35)
    return fin(cv, 'jade')


@scene
def hz_elephant_seal():
    cv = Canvas(8108)
    rng = cv.rng
    bg(cv, '#8a96a2', '#d8dcd8', 0.0, 0.52, clouds=0.35, cl='#eef0ee')
    K.sea(cv, '#4a6a72', 0.50, waves=0.5)
    surf = Z()
    for (y, a) in ((0.60, 0.7), (0.69, 0.9), (0.77, 1.0)):
        n = noise(rng, 10, 2)
        surf = union(surf, band(y, y + 0.025, 2.0) * np.clip((n - 0.35) * 3, 0, 1) * a)
    cv.over('#f2f4f2', blur(surf, 0.004) * 0.9)
    beach = ridge(cv, [(XMIN, 0.82), (0.2, 0.80), (0.6, 0.81), (XMAX, 0.79)], '#c8b896', '#8a7a5e')
    cv.over('#a89878', np.clip((noise(rng, 20, 2) - 0.5) * 3, 0, 1) * beach * 0.4)
    col = '#7a7068'
    flipper = poly([(0.86, 0.84), (0.95, 0.80), (0.94, 0.88), (0.88, 0.89)])
    shp(cv, flipper, darken(col, 0.3), bv=0.008, sh=0.3, ol=0.6)
    body = blob([(0.90, 0.86), (0.86, 0.78), (0.74, 0.70), (0.62, 0.60), (0.55, 0.47), (0.53, 0.35), (0.50, 0.26), (0.43, 0.24),
                 (0.37, 0.30), (0.335, 0.42), (0.33, 0.56), (0.36, 0.70), (0.42, 0.81), (0.50, 0.87), (0.70, 0.89)])
    shp(cv, body, vgrad('#8a8078', '#5e544e', 0.25, 0.9), bv=0.06, sh=0.45, ol=0.65, gloss=0.3, grad=0)
    chest = body * blob([(0.34, 0.40), (0.42, 0.36), (0.47, 0.48), (0.46, 0.64), (0.40, 0.70), (0.34, 0.58)])
    cv.over('#c89a8a', chest * 0.55)
    scars = lines([[(0.36, 0.44), (0.41, 0.47)], [(0.37, 0.52), (0.43, 0.50)], [(0.35, 0.60), (0.40, 0.62)], [(0.40, 0.40), (0.44, 0.43)]], 0.006)
    cv.over('#f0d8d0', scars * chest * 0.7)
    fore = blob([(0.40, 0.66), (0.33, 0.73), (0.28, 0.76), (0.30, 0.78), (0.40, 0.75), (0.45, 0.70)])
    shp(cv, fore, darken(col, 0.15), bv=0.01, sh=0.3, ol=0.6)
    # head thrown back: open roaring mouth to the sky, the trunk-like nose hanging over it
    head = blob([(0.50, 0.26), (0.47, 0.17), (0.41, 0.13), (0.355, 0.15), (0.33, 0.21), (0.355, 0.28), (0.43, 0.30)])
    shp(cv, head, '#6e665e', bv=0.025, sh=0.2, ol=0.6, gloss=0.3)
    mouth = poly([(0.40, 0.205), (0.29, 0.155), (0.275, 0.20), (0.33, 0.25), (0.40, 0.25)])
    shp(cv, mouth, '#c85a5a', bv=0.006, sh=0.2, ol=0.65)
    cv.over('#5a1a1e', ell(0.34, 0.215, 0.03, 0.02) * mouth * 0.8)
    det(cv, ells([(0.30, 0.17, 0.008, 0.006), (0.29, 0.19, 0.008, 0.006)]), '#f4f0e6')
    lowjaw = blob([(0.40, 0.25), (0.33, 0.25), (0.28, 0.215), (0.285, 0.235), (0.34, 0.28), (0.42, 0.28)])
    shp(cv, lowjaw, '#6e665e', bv=0.008, sh=0.1, ol=0.6)
    nose = blob([(0.43, 0.15), (0.38, 0.115), (0.32, 0.11), (0.275, 0.13), (0.26, 0.16), (0.275, 0.19), (0.30, 0.18), (0.33, 0.155),
                 (0.38, 0.16)])
    shp(cv, nose, '#7a7068', bv=0.02, sh=0.3, ol=0.65, gloss=0.35)
    cv.over('#3a3230', ell(0.268, 0.172, 0.009, 0.01) * 0.9)
    eye(cv, 0.435, 0.205, 0.01)
    rimlight(cv, union(body, head, nose), '#ffffff', 0.006, 0.008, 0.35)
    puffs(cv, [(0.06, 0.80, 0.04), (0.14, 0.79, 0.03), (0.96, 0.78, 0.035)], '#ffffff', 0.4)
    return fin(cv, 'jade')


@scene
def hz_sperm_whale():
    cv = Canvas(8109)
    rng = cv.rng
    bg(cv, '#3a4658', '#9aa6b0', 0.0, 0.62, clouds=0.45, cl='#c8ced4')
    K.sea(cv, '#1e3448', 0.60, waves=0.4)
    cv.mul(band(0.6, 1.1) * vmask(0.6, 1.0), 0.25)
    # the whale breaching: a long body rising at a slant, the huge blunt head on top
    # local frame along the whale: t from the water (0) to the front of the head (1), w toward the back (+) / belly (-)
    x0, y0, x1, y1 = 0.16, 0.98, 0.78, 0.25
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = uy, -ux                       # perpendicular pointing up-left (the back)
    if nx > 0:
        nx, ny = -nx, -ny
    P = lambda t, w: (x0 + ux * L * t + nx * w, y0 + uy * L * t + ny * w)
    hw = lambda t: 0.11 + 0.065 * min(1.0, max(0.0, (t - 0.25) / 0.35))
    back = [P(t, hw(t)) for t in np.linspace(0.0, 0.92, 14)]
    front = [P(0.965, 0.17), P(0.995, 0.13), P(1.0, 0.0), P(0.99, -0.12), P(0.96, -0.165)]
    belly = [P(t, -hw(t)) for t in np.linspace(0.92, 0.0, 14)]
    wm = poly(back + front + belly)
    skin = '#555a62'
    jaw = limb([P(0.55, -0.17), P(0.72, -0.235), P(0.88, -0.29)], [0.05, 0.042, 0.03])
    mouth = poly([P(0.56, -0.165), P(0.93, -0.165), P(0.88, -0.27), P(0.72, -0.22)])
    shp(cv, jaw, '#3e4249', bv=0.01, sh=0.3, ol=0.65)
    shp(cv, wm, hgrad('#6a7078', '#40444c', 0.2, 0.8), bv=0.07, sh=0.45, ol=0.65, gloss=0.4, grad=0)
    det(cv, mouth, '#f0ece2', ol=0.5)
    cv.over('#d8d2c6', limb([P(0.60, -0.175), P(0.90, -0.205)], 0.012) * 0.8)
    wr = []
    for i in range(10):
        t = 0.12 + 0.045 * i
        wr.append([P(t, hw(t) * 0.95), P(t + 0.012, 0.0), P(t - 0.004, -hw(t) * 0.9)])
    cv.mul(lines(wr, 0.006) * wm, 0.35)
    cv.mul(lines([[P(0.62 + 0.06 * i, 0.13), P(0.64 + 0.06 * i, -0.12)] for i in range(5)], 0.004) * wm, 0.18)
    eye(cv, *P(0.60, -0.095), 0.011)
    flip = blob([P(0.44, -0.12), P(0.40, -0.21), P(0.35, -0.27), P(0.37, -0.19), P(0.40, -0.11)])
    shp(cv, flip, darken(skin, 0.15), bv=0.01, sh=0.3, ol=0.6)
    cv.over('#202226', limb([P(0.975, 0.10), P(0.955, 0.13)], 0.012) * 0.9)
    rimlight(cv, wm, '#e8eef4', 0.007, 0.008, 0.5)
    # water sheeting off and the spray
    spr = []
    for _ in range(70):
        a = rng.random() * math.pi
        r = 0.05 + 0.25 * rng.random()
        x = 0.30 + math.cos(a) * r * 1.3
        y = 0.66 - math.sin(a) * r * 0.8
        spr.append((x, y, 0.004 + 0.01 * rng.random(), 0.004 + 0.01 * rng.random()))
    cv.over('#f4f8fc', ells(spr) * 0.85)
    foam = ells([(0.12, 0.74, 0.12, 0.04), (0.30, 0.72, 0.14, 0.05), (0.48, 0.77, 0.12, 0.04), (0.04, 0.80, 0.08, 0.03),
                 (0.62, 0.80, 0.08, 0.03)], soft=2.0)
    cv.over('#eef4f8', foam * np.clip((noise(rng, 22, 2) - 0.3) * 3, 0, 1) * 0.95)
    sheet = lines([[(0.62, 0.30), (0.60, 0.40), (0.61, 0.50)], [(0.70, 0.30), (0.71, 0.40)], [(0.50, 0.50), (0.48, 0.60)]], 0.008)
    cv.add('#ffffff', sheet * 0.5)
    return fin(cv, 'jade')


@scene
def hz_common_octopus():
    cv = Canvas(8110)
    rng = cv.rng
    cv.fill(vgrad('#2a7a8a', '#0e3a4a', 0.0, 0.7))
    rays_ = Z()
    for i in range(6):
        x = 0.05 + 0.18 * i + rng.random() * 0.05
        rays_ = union(rays_, poly([(x, -0.05), (x + 0.05, -0.05), (x - 0.10, 0.75), (x - 0.18, 0.75)]))
    cv.add('#9ae0e8', blur(rays_, 0.02) * vmask(0.8, 0.0) * 0.25)
    sand = ridge(cv, [(XMIN, 0.70), (0.3, 0.68), (0.7, 0.71), (XMAX, 0.69)], '#c8b48a', '#7a6a4a')
    cv.over('#e8dcc0', np.clip((noise(rng, 26, 2) - 0.55) * 4, 0, 1) * sand * 0.5)
    rock = blob([(0.14, 0.86), (0.18, 0.62), (0.34, 0.50), (0.56, 0.47), (0.78, 0.52), (0.90, 0.66), (0.88, 0.86), (0.60, 0.92),
                 (0.30, 0.92)])
    shp(cv, rock, '#d6d0c0', bv=0.06, sh=0.45, ol=0.6, gloss=0.15)
    cv.mul(np.clip((noise(rng, 14, 3) - 0.5) * 2, 0, 1) * rock, 0.25)
    for (x, y, s_) in ((0.10, 0.72, 0.05), (0.92, 0.72, 0.06)):
        weed = lines([[(x, y), (x - 0.02, y - s_ * 2), (x + 0.01, y - s_ * 4)], [(x + 0.02, y), (x + 0.04, y - s_ * 3)]], 0.014)
        shp(cv, weed, '#3a8a5a', bv=0.003, sh=0.1, ol=0.4)
    # the octopus spread over the rock
    col = '#a8482c'
    cx, cy = 0.51, 0.55
    arms = []
    specs = [(-160, 0.30, 1), (-125, 0.30, -1), (-55, 0.30, 1), (-20, 0.31, -1), (20, 0.30, 1), (60, 0.26, -1), (115, 0.26, 1),
             (155, 0.30, -1)]
    am = Z()
    sucks = []
    for (a0, L, curl) in specs:
        pts = []
        n = 14
        for i in range(n + 1):
            t = i / n
            a = math.radians(a0 + curl * 160 * t ** 2.2)
            r = 0.04 + L * (t ** 0.9)
            pts.append((cx + r * math.cos(a) * 1.15, cy + 0.03 + r * math.sin(a) * 0.95))
        ws = [0.055 * (1 - 0.85 * (i / n)) + 0.006 for i in range(n + 1)]
        arms.append((pts, ws))
        for i in range(3, n, 2):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            Lg = math.hypot(x1 - x0, y1 - y0) or 1e-6
            nx, ny = -(y1 - y0) / Lg, (x1 - x0) / Lg
            off = ws[i] * 0.32 * curl
            sucks.append((x0 + nx * off, y0 + ny * off, ws[i] * 0.22, ws[i] * 0.22))
    am = limbs(arms)
    shp(cv, am, col, bv=0.015, sh=0.4, ol=0.6, gloss=0.3)
    cv.over('#f2d6c4', ells(sucks) * am * 0.9)
    mantle = blob([(0.43, 0.50), (0.42, 0.38), (0.46, 0.27), (0.53, 0.235), (0.60, 0.27), (0.62, 0.38), (0.60, 0.50), (0.51, 0.55)])
    shp(cv, mantle, col, bv=0.04, sh=0.35, ol=0.6, gloss=0.4)
    mott = np.clip((noise(rng, 30, 2) - 0.55) * 4, 0, 1)
    cv.over('#e8a882', union(mantle, am) * mott * 0.5)
    cv.over('#6a2414', union(mantle, am) * np.clip((noise(rng, 22, 2) - 0.6) * 4, 0, 1) * 0.4)
    for (x, look) in ((0.445, False), (0.575, True)):
        bump = ell(x, 0.505, 0.035, 0.03)
        shp(cv, bump, col, bv=0.012, sh=0.1, ol=0.55, gloss=0.4)
        if look:
            cv.over('#f0d080', ell(x, 0.505, 0.02, 0.016))
            cv.over('#120a06', rect(x - 0.016, 0.499, x + 0.016, 0.511))
        else:
            cv.over('#5a1c10', arc(x, 0.505, 0.018, 0.012, 200, 340, 0.006))
    rimlight(cv, union(mantle, am), '#ffe0d0', 0.006, 0.008, 0.35)
    return fin(cv, 'jade')


@scene
def hz_andean_condor():
    cv = Canvas(8111)
    rng = cv.rng
    bg(cv, '#2e64b0', '#c8e0f2', 0.0, 0.85, clouds=0.15)
    K.mountains(cv, 0.98, '#8a98ac', n=5, height=0.40, snow=True)
    mist(cv, 0.95, 0.12, '#e8f0f8', 0.5)
    # the condor seen from above, soaring: wings flat, fingered primaries, white panels on the upper wing
    cx, cy = 0.50, 0.44
    black = '#1a1a1e'
    wing_pts = {}
    for sx in (-1, 1):
        lead = [(cx + sx * 0.05, cy - 0.05), (cx + sx * 0.18, cy - 0.075), (cx + sx * 0.30, cy - 0.065), (cx + sx * 0.36, cy - 0.055)]
        fingers = []
        for i in range(6):
            t = i / 5.0
            bx = cx + sx * (0.36 - 0.05 * t)
            by = cy - 0.05 + 0.10 * t
            tx = bx + sx * (0.08 - 0.015 * abs(t - 0.4))
            ty = by - 0.02 + 0.035 * t
            fingers.append((bx, by, tx, ty))
        trail = [(cx + sx * 0.30, cy + 0.06), (cx + sx * 0.18, cy + 0.075), (cx + sx * 0.06, cy + 0.06)]
        wing_pts[sx] = (lead, fingers, trail)
        wing = poly(lead + [(cx + sx * 0.37, cy + 0.04)] + trail)
        fm = limbs([([(bx, by), (tx, ty)], [0.034, 0.016]) for (bx, by, tx, ty) in fingers])
        shp(cv, union(wing, fm), black, bv=0.015, sh=0.45, ol=0.6, gloss=0.3)
        panel = poly([(cx + sx * 0.07, cy + 0.0), (cx + sx * 0.29, cy + 0.0), (cx + sx * 0.30, cy + 0.055), (cx + sx * 0.18, cy + 0.07),
                      (cx + sx * 0.07, cy + 0.058)])
        shp(cv, panel, '#eef0f2', bv=0.008, sh=0, ol=0.3, gloss=0.3)
        cv.mul(lines([[(cx + sx * (0.09 + 0.03 * k), cy + 0.005), (cx + sx * (0.085 + 0.03 * k), cy + 0.06)] for k in range(7)], 0.004) * panel, 0.3)
        fur(cv, rng, wing, 30, 0.03, 90, '#3a3a44', w=0.004, jitter=10, k=0.6, box=(min(cx, cx + sx * 0.36), cy - 0.07, max(cx, cx + sx * 0.36), cy))
    body = blob([(0.50, 0.33), (0.535, 0.38), (0.54, 0.47), (0.53, 0.53), (0.50, 0.555), (0.47, 0.53), (0.46, 0.47), (0.465, 0.38)])
    tail = poly([(0.475, 0.53), (0.525, 0.53), (0.535, 0.60), (0.465, 0.60)])
    shp(cv, tail, black, bv=0.008, sh=0.3, ol=0.6)
    shp(cv, body, black, bv=0.02, sh=0.3, ol=0.6, gloss=0.3)
    ruff = ell(0.50, 0.345, 0.04, 0.026)
    shp(cv, ruff, '#f4f4f2', bv=0.012, sh=0.2, ol=0.55)
    neck = limb([(0.50, 0.34), (0.50, 0.29)], [0.024, 0.02])
    headm = blob([(0.485, 0.29), (0.50, 0.255), (0.515, 0.29), (0.505, 0.30), (0.495, 0.30)])
    shp(cv, union(neck, headm), '#8a5a52', bv=0.006, sh=0.1, ol=0.6)
    cv.over('#5a3a34', ell(0.50, 0.30, 0.012, 0.01) * 0.6)
    beak = poly([(0.493, 0.262), (0.507, 0.262), (0.50, 0.24)])
    det(cv, beak, '#e8dcc0', ol=0.4)
    return fin(cv, 'jade')


@scene
def hz_green_anaconda():
    cv = Canvas(8112)
    rng = cv.rng
    bg(cv, '#2a5a3a', '#8ab08a', 0.0, 0.45)
    ridge(cv, [(XMIN, 0.40), (0.2, 0.34), (0.5, 0.38), (0.8, 0.33), (XMAX, 0.38)], '#1e4a2a', '#2a5a30')
    for x in (0.0, 0.2, 0.45, 0.7, 0.95):
        cv.over('#173a22', ells([(x, 0.36, 0.12, 0.08), (x + 0.07, 0.31, 0.08, 0.06)]) * 0.8)
    water = band(0.46, 1.1, 1.0)
    cv.over(vgrad('#3a3a24', '#141a10', 0.46, 1.0), water)
    cv.add('#8ab08a', water * np.clip((np.sin(YN * 120 + noise(rng, 8, 2) * 6) - 0.85) * 4, 0, 1) * 0.2)
    reeds(cv, rng, XMIN, 0.18, 0.62, 0.30, 26, '#6a8a2a', '#7a5a2a', w=0.009)
    reeds(cv, rng, 0.82, XMAX, 0.60, 0.28, 24, '#6a8a2a', '#7a5a2a', w=0.009)
    # coils lying in the water: arcs of a thick body, each half sunk
    col = '#6a7430'
    wl = 0.70
    loops = [((0.60, 0.74), 0.20, 0.07), ((0.40, 0.78), 0.18, 0.065)]
    body_parts = []
    for (c, rx, ry) in loops:
        pts = [(c[0] + rx * math.cos(math.radians(a)), c[1] + ry * math.sin(math.radians(a))) for a in range(180, 361, 12)]
        body_parts.append((pts, 0.075))
    neck = cr([(0.30, 0.78), (0.24, 0.66), (0.22, 0.52), (0.28, 0.40), (0.36, 0.33)], 8, closed=False)
    body_parts.append((neck, [0.075 - 0.02 * i / (len(neck) - 1) for i in range(len(neck))]))
    tailp = cr([(0.80, 0.74), (0.86, 0.78), (0.90, 0.84)], 6, closed=False)
    body_parts.append((tailp, [0.07 - 0.04 * i / (len(tailp) - 1) for i in range(len(tailp))]))
    bm = limbs(body_parts)
    shp(cv, bm, vgrad('#7a8436', '#4a5420', 0.3, 0.85), bv=0.025, sh=0.35, ol=0.6, gloss=0.35, grad=0)
    # blotches: big round black spots along the back, small ringed ones on the flanks
    sp = spots_in(rng, bm, 26, (0.15, 0.30, 0.95, 0.86), minsep=0.045)
    cv.over('#14140c', ells([(x, y, 0.017, 0.014) for (x, y) in sp]) * bm * 0.95)
    sp2 = spots_in(rng, bm, 22, (0.15, 0.30, 0.95, 0.86), minsep=0.03)
    cv.over('#14140c', ells([(x, y, 0.009, 0.008) for (x, y) in sp2]) * bm * 0.8)
    cv.over('#d8c860', ells([(x, y, 0.004, 0.004) for (x, y) in sp2]) * bm * 0.8)
    headm = blob([(0.33, 0.35), (0.36, 0.30), (0.42, 0.28), (0.47, 0.295), (0.48, 0.32), (0.44, 0.345), (0.38, 0.36)])
    shp(cv, headm, '#6a7430', bv=0.015, sh=0.3, ol=0.6, gloss=0.4)
    cv.over('#2a2a14', headm * blade([(0.37, 0.30), (0.42, 0.305), (0.46, 0.31)], 0.012, 0.004) * 0.8)
    cv.over('#d8c890', headm * vmask(0.33, 0.36) * 0.6)
    eye(cv, 0.43, 0.30, 0.008, iris='#d8a830')
    tongue = lines([[(0.48, 0.32), (0.52, 0.325)], [(0.52, 0.325), (0.535, 0.315)], [(0.52, 0.325), (0.535, 0.335)]], 0.005)
    cv.over('#c8302c', tongue)
    rimlight(cv, union(bm, headm), '#e8f4c0', 0.006, 0.008, 0.4)
    # the water line: the lower half of each coil is under water
    under = band(wl, 1.2, 1.5) * np.clip((YN - (0.74 + 0.03 * np.sin(XN * 30))) / 0.02, 0, 1)
    cv.over('#202414', under * bm * 0.8)
    rip = Z()
    for (x, y, r) in ((0.40, 0.78, 0.2), (0.60, 0.745, 0.22), (0.27, 0.785, 0.06), (0.82, 0.76, 0.07)):
        rip = union(rip, ring(x, y + 0.005, r, r * 0.12, 0.005))
    cv.add('#c8d8a8', rip * (1 - bm) * 0.45)
    return fin(cv, 'jade')


@scene
def hz_resplendent_quetzal():
    cv = Canvas(8113)
    rng = cv.rng
    bg(cv, '#7aa898', '#dceee4', 0.0, 1.0)
    for (x, y, rx, ry, c) in ((0.05, 0.30, 0.22, 0.30, '#9ac0a8'), (0.95, 0.35, 0.22, 0.32, '#9ac0a8'), (0.25, 0.75, 0.25, 0.25, '#7aa088'),
                              (0.85, 0.80, 0.25, 0.25, '#7aa088')):
        cv.over(c, ell(x, y, rx, ry, soft=6.0) * 0.8)
    mist(cv, 0.55, 0.25, '#eef6f0', 0.45)
    # mossy branch
    br = blade([(XMIN, 0.56), (0.3, 0.535), (0.6, 0.53), (XMAX, 0.50)], 0.07, 0.05)
    shp(cv, br, '#5a4632', bv=0.02, sh=0.35, ol=0.6)
    moss = br * vmask(0.56, 0.49) * np.clip((noise(rng, 20, 2) - 0.35) * 3, 0, 1)
    cv.over('#7aa83a', moss * 0.9)
    epi = ells([(0.12, 0.505, 0.04, 0.02), (0.80, 0.48, 0.05, 0.022)])
    shp(cv, epi, '#6a9a3a', bv=0.01, sh=0.2, ol=0.45)
    # tail plumes (behind), hanging far below the branch
    green, emer = '#1e8a4a', '#3ac06a'
    plumes = []
    for (dx, sw, w) in ((0.0, 0.05, 0.034), (0.03, -0.04, 0.03)):
        p = cr([(0.47 + dx, 0.56), (0.48 + dx + sw * 0.4, 0.70), (0.46 + dx + sw, 0.82), (0.48 + dx + sw * 0.6, 0.93)], 8, closed=False)
        plumes.append((p, [w * (1 - 0.3 * i / (len(p) - 1)) for i in range(len(p))]))
    pm = limbs(plumes)
    shp(cv, pm, hgrad(emer, green, 0.42, 0.56), bv=0.012, sh=0.35, ol=0.6, gloss=0.6, grad=0)
    cv.mul(lines([p for p, w in plumes], 0.004) * pm, 0.35)
    # body: emerald back and head, crimson breast
    body = blob([(0.47, 0.30), (0.53, 0.28), (0.58, 0.33), (0.59, 0.42), (0.56, 0.51), (0.50, 0.56), (0.45, 0.54), (0.43, 0.45),
                 (0.44, 0.36)])
    shp(cv, body, green, bv=0.04, sh=0.4, ol=0.6, gloss=0.5)
    breast = body * blob([(0.53, 0.37), (0.59, 0.39), (0.585, 0.47), (0.55, 0.53), (0.49, 0.56), (0.48, 0.47)])
    cv.over('#d0202a', breast)
    cv.over('#ff5a5a', breast * ell(0.55, 0.43, 0.03, 0.04, soft=3) * 0.5)
    under = blob([(0.465, 0.52), (0.505, 0.53), (0.50, 0.60), (0.475, 0.61)])
    shp(cv, under, '#f2f2ec', bv=0.006, sh=0.1, ol=0.5)
    cv.mul(lines([[(0.47, 0.56), (0.50, 0.56)], [(0.47, 0.585), (0.50, 0.585)]], 0.005) * under, 0.6)
    wing = blob([(0.45, 0.36), (0.50, 0.34), (0.52, 0.42), (0.50, 0.52), (0.46, 0.57), (0.44, 0.48)])
    shp(cv, wing, '#127038', bv=0.015, sh=0.2, ol=0.5, gloss=0.6)
    cv.over('#2aa85a', wing * blade([(0.47, 0.36), (0.475, 0.45), (0.46, 0.55)], 0.03, 0.01) * 0.7)
    head = blob([(0.49, 0.22), (0.53, 0.195), (0.575, 0.21), (0.595, 0.25), (0.58, 0.30), (0.52, 0.31), (0.48, 0.27)])
    crest = blob([(0.48, 0.25), (0.48, 0.20), (0.52, 0.175), (0.57, 0.185), (0.585, 0.215), (0.55, 0.22)])
    shp(cv, union(head, crest), '#22a056', bv=0.02, sh=0.2, ol=0.6, gloss=0.6)
    bill = poly([(0.585, 0.245), (0.62, 0.255), (0.59, 0.27)])
    shp(cv, bill, '#f0c830', bv=0.004, sh=0, ol=0.6, gloss=0.5)
    eye(cv, 0.565, 0.24, 0.011)
    feet = lines([[(0.49, 0.54), (0.49, 0.565)], [(0.52, 0.54), (0.525, 0.565)]], 0.008)
    det(cv, feet, '#8a7a3a', ol=0.4)
    rimlight(cv, union(body, head, crest, pm), '#c8ffd8', 0.006, 0.008, 0.4)
    return fin(cv, 'jade')


@scene
def hz_dodo():
    cv = Canvas(8114)
    rng = cv.rng
    bg(cv, '#6aa8c8', '#e6f2d8', 0.0, 0.62)
    for (x, b, s_, c) in ((0.0, 0.72, 0.62, '#2a6a3a'), (0.17, 0.66, 0.44, '#3a7a40'), (0.86, 0.70, 0.58, '#2a6a3a'),
                          (1.05, 0.66, 0.5, '#3a7a40'), (0.62, 0.64, 0.34, '#4a8a4a')):
        cv.shape(rect(x - 0.02, b - s_ * 0.5, x + 0.02, b), '#4a3626', bevel=0.004, shadow=0.15, outline=0.4, ow=0.006)
        cr_ = ells([(x, b - s_ * 0.7, s_ * 0.32, s_ * 0.28), (x - s_ * 0.22, b - s_ * 0.5, s_ * 0.22, s_ * 0.18),
                    (x + s_ * 0.22, b - s_ * 0.52, s_ * 0.22, s_ * 0.18)])
        shp(cv, cr_, c, bv=0.04, sh=0.2, ol=0.45, gloss=0.1)
    palm(cv, 0.35, 0.66, 0.36, lean=-0.1, leaf='#4a8a3a')
    ground(cv, 0.66, '#7a9a4a', '#4a5a2a', rough=0.35, haze='#e6f2d8', hz=0.3)
    cv.add('#fff6c8', ell(0.5, 0.80, 0.4, 0.12, soft=8) * 0.35)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 120, 0.04, '#4a6a2a', w=0.006, k=0.6)
    # the dodo, in profile facing left
    grey = '#7a8aa0'
    legs = limbs([([(0.56, 0.74), (0.555, 0.80), (0.54, 0.86)], [0.04, 0.032, 0.03]), ([(0.64, 0.74), (0.645, 0.80), (0.64, 0.86)],
                                                                                         [0.04, 0.032, 0.03])])
    shp(cv, legs, '#e8c040', bv=0.008, sh=0.3, ol=0.6, gloss=0.3)
    toes = lines([[(0.54, 0.86), (0.50, 0.875)], [(0.545, 0.86), (0.525, 0.88)], [(0.64, 0.86), (0.60, 0.875)], [(0.645, 0.86), (0.625, 0.88)]], 0.012)
    shp(cv, toes, '#e0b838', bv=0.003, sh=0.2, ol=0.6)
    body = blob([(0.40, 0.56), (0.44, 0.47), (0.54, 0.43), (0.66, 0.45), (0.75, 0.52), (0.78, 0.62), (0.74, 0.72), (0.64, 0.78),
                 (0.52, 0.78), (0.43, 0.72), (0.39, 0.64)])
    neck = blob([(0.39, 0.56), (0.37, 0.42), (0.39, 0.33), (0.45, 0.32), (0.47, 0.42), (0.47, 0.50)])
    tuft = []
    for (a, L) in ((-60, 0.07), (-30, 0.08), (0, 0.07), (25, 0.06)):
        x0, y0 = 0.76, 0.53
        x1, y1 = x0 + L * math.cos(math.radians(a)), y0 + L * math.sin(math.radians(a)) - 0.02
        tuft.append((cr([(x0, y0), ((x0 + x1) / 2, y1 - 0.02), (x1, y1), (x1 - 0.015, y1 + 0.02)], 5, closed=False), 0.028))
    tm = limbs(tuft)
    shp(cv, tm, '#f2efe6', bv=0.008, sh=0.25, ol=0.55)
    allm = union(body, neck)
    shp(cv, allm, grey, bv=0.05, sh=0.45, ol=0.6, gloss=0.3)
    cv.over('#b8c4d0', allm * blob([(0.42, 0.62), (0.48, 0.58), (0.52, 0.70), (0.47, 0.75), (0.42, 0.70)]) * 0.5)
    fur(cv, rng, allm, 90, 0.03, 110, '#5a6a80', w=0.005, jitter=20, k=0.5, box=(0.38, 0.32, 0.78, 0.78))
    wing = blob([(0.58, 0.55), (0.66, 0.54), (0.68, 0.60), (0.63, 0.63), (0.58, 0.60)])
    shp(cv, wing, '#a8b0bc', bv=0.01, sh=0.2, ol=0.5)
    cv.over('#e8e4d8', wing * blade([(0.60, 0.58), (0.66, 0.59)], 0.02, 0.008) * 0.6)
    head = blob([(0.36, 0.33), (0.40, 0.27), (0.46, 0.27), (0.48, 0.32), (0.45, 0.37), (0.38, 0.37)])
    shp(cv, head, '#6a7a8c', bv=0.02, sh=0.2, ol=0.6, gloss=0.3)
    face = blob([(0.34, 0.31), (0.39, 0.29), (0.42, 0.33), (0.39, 0.37), (0.34, 0.36)])
    cv.over('#b8b4a0', face * head * 0.9)
    bill = blob([(0.37, 0.29), (0.30, 0.29), (0.22, 0.30), (0.17, 0.33), (0.165, 0.375), (0.19, 0.38), (0.20, 0.355), (0.24, 0.345),
                 (0.31, 0.35), (0.38, 0.36)])
    shp(cv, bill, '#d8d4a0', bv=0.015, sh=0.25, ol=0.6, gloss=0.4)
    cv.over('#4a4a3a', bill * ell(0.18, 0.35, 0.035, 0.04) * 0.8)
    cv.mul(curve([(0.36, 0.33), (0.28, 0.325), (0.21, 0.335)], 0.004) * bill, 0.5)
    det(cv, ell(0.33, 0.30, 0.009, 0.006), '#4a4a3a')
    eye(cv, 0.415, 0.30, 0.01, iris='#e8d8a0')
    rimlight(cv, union(allm, head, bill), '#ffffff', 0.006, 0.008, 0.35)
    return fin(cv, 'jade')


@scene
def hz_white_stork():
    cv = Canvas(8115)
    rng = cv.rng
    bg(cv, '#3a7ad0', '#cfe6f8', 0.0, 1.0, clouds=0.4)
    # red-tiled roof slope and a brick chimney under the nest
    roof = poly([(XMIN - 0.1, 0.84), (0.95, 0.70), (XMAX + 0.1, 0.70), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    shp(cv, roof, '#b8482c', bv=0.02, sh=0.3, ol=0.6, grad=0)
    tiles = Z()
    for k in range(-4, 12):
        y = 0.86 + k * 0.04
        tiles = union(tiles, line([(XMIN - 0.1, y + 0.11 * 0.25), (XMAX + 0.1, y - 0.14 * 1.4)], 0.006))
    cv.mul(tiles * roof, 0.35)
    tl = Z()
    for i in range(30):
        x = XMIN + i * 0.06
        tl = union(tl, line([(x, 0.70), (x - 0.06, 1.1)], 0.004))
    cv.mul(tl * roof, 0.25)
    ch = rect(0.36, 0.56, 0.62, 0.92)
    shp(cv, ch, '#a8442a', bv=0.015, sh=0.4, ol=0.6)
    bricks = Z()
    for r_ in range(9):
        y = 0.57 + r_ * 0.038
        bricks = union(bricks, line([(0.36, y), (0.62, y)], 0.005))
        off = 0.0 if r_ % 2 else 0.04
        for i in range(4):
            x = 0.38 + off + i * 0.08
            bricks = union(bricks, line([(x, y), (x, y + 0.038)], 0.005))
    cv.over('#e0c8b0', bricks * ch * 0.5)
    cap = rect(0.34, 0.54, 0.64, 0.58)
    shp(cv, cap, '#8a3a24', bv=0.01, sh=0.3, ol=0.6)
    # stick nest
    nest = blob([(0.24, 0.55), (0.30, 0.48), (0.50, 0.46), (0.70, 0.48), (0.76, 0.55), (0.66, 0.60), (0.50, 0.61), (0.34, 0.60)])
    shp(cv, nest, '#7a5a38', bv=0.025, sh=0.4, ol=0.6)
    sticks = []
    for _ in range(40):
        x = 0.26 + 0.48 * rng.random()
        y = 0.48 + 0.11 * rng.random()
        a = (rng.random() - 0.5) * 1.2
        L = 0.04 + 0.05 * rng.random()
        sticks.append([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)])
    cv.over('#4a3420', lines(sticks, 0.006) * nest * 0.7)
    cv.over('#b89a68', lines(sticks[::3], 0.005) * nest * 0.6)
    st_out = lines([[(0.24, 0.53), (0.18, 0.51)], [(0.74, 0.52), (0.82, 0.50)], [(0.30, 0.59), (0.23, 0.62)], [(0.70, 0.59), (0.78, 0.62)]], 0.007)
    shp(cv, st_out, '#6a4a2c', bv=0.002, sh=0.2, ol=0.5)
    # the stork, standing on one leg
    leg = lines([[(0.50, 0.40), (0.505, 0.48)]], 0.014)
    leg2 = lines([[(0.53, 0.40), (0.56, 0.44), (0.52, 0.46)]], 0.012)
    shp(cv, union(leg, leg2), '#d82a22', bv=0.003, sh=0.25, ol=0.6)
    body = blob([(0.40, 0.30), (0.46, 0.25), (0.56, 0.25), (0.63, 0.30), (0.66, 0.36), (0.60, 0.42), (0.50, 0.42), (0.42, 0.37)])
    neck = blob([(0.43, 0.30), (0.41, 0.22), (0.415, 0.16), (0.44, 0.14), (0.46, 0.17), (0.455, 0.24), (0.48, 0.28)])
    shp(cv, union(body, neck), '#f6f6f2', bv=0.03, sh=0.4, ol=0.6, gloss=0.3)
    cv.over('#d0d8e0', body * vmask(0.33, 0.43) * 0.5)
    wingblack = body * blob([(0.50, 0.33), (0.60, 0.30), (0.67, 0.34), (0.70, 0.40), (0.62, 0.42), (0.52, 0.40)])
    cv.over('#141418', wingblack)
    tailblack = poly([(0.62, 0.33), (0.70, 0.36), (0.71, 0.43), (0.64, 0.41)])
    shp(cv, tailblack, '#141418', bv=0.006, sh=0.2, ol=0.6)
    head = ell(0.435, 0.145, 0.03, 0.026)
    shp(cv, head, '#f6f6f2', bv=0.01, sh=0.1, ol=0.6, gloss=0.3)
    bill = poly([(0.41, 0.135), (0.30, 0.175), (0.30, 0.18), (0.415, 0.16)])
    shp(cv, bill, '#e0302a', bv=0.006, sh=0.2, ol=0.6, gloss=0.5)
    eye(cv, 0.43, 0.14, 0.006)
    rimlight(cv, union(body, neck, head), '#ffffff', 0.006, 0.008, 0.4)
    return fin(cv, 'jade')


@scene
def hz_pangolin():
    cv = Canvas(8116)
    rng = cv.rng
    bg(cv, '#3a5a3a', '#a8c088', 0.0, 0.66)
    for (x, w, c) in ((0.08, 0.07, '#2a3a24'), (0.30, 0.05, '#3a4a2c'), (0.80, 0.08, '#2a3a24'), (0.98, 0.05, '#3a4a2c')):
        shp(cv, rect(x - w / 2, -0.1, x + w / 2, 0.72), c, bv=0.01, sh=0.2, ol=0.4)
    cv.over('#4a6a3a', ells([(0.2, 0.06, 0.3, 0.12), (0.7, 0.04, 0.35, 0.12)], soft=4) * 0.8)
    sun_glow(cv, 0.55, 0.40, 0.45, '#f0f8c0', 0.35)
    ground(cv, 0.70, '#6a5030', '#3a2a18', rough=0.4, haze='#a8c088', hz=0.3)
    leaves = []
    for _ in range(90):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = 0.72 + 0.28 * rng.random()
        leaves.append((x, y, 0.018 + 0.01 * rng.random(), 0.008))
    cv.over('#a87a3a', ells(leaves) * 0.6)
    cv.over('#5a3a1a', ells(leaves[::2]) * 0.5)
    # the pangolin, upright on its hind legs, tail held out behind, facing left
    col = '#8a7a44'
    tail = cr([(0.62, 0.60), (0.74, 0.57), (0.85, 0.60), (0.91, 0.68)], 8, closed=False)
    tailm = limb(tail, [0.12 - 0.08 * i / (len(tail) - 1) for i in range(len(tail))])
    body = blob([(0.30, 0.37), (0.36, 0.31), (0.46, 0.32), (0.56, 0.40), (0.64, 0.50), (0.67, 0.61), (0.61, 0.69), (0.52, 0.69),
                 (0.44, 0.61), (0.34, 0.49), (0.29, 0.43)])
    hl = limbs([([(0.53, 0.65), (0.51, 0.75), (0.515, 0.835)], [0.065, 0.048, 0.04]), ([(0.59, 0.65), (0.61, 0.75), (0.595, 0.835)],
                                                                                           [0.065, 0.048, 0.04])])
    feet = ells([(0.50, 0.84, 0.035, 0.015), (0.58, 0.84, 0.035, 0.015)])
    shp(cv, union(hl, feet), '#c8a888', bv=0.01, sh=0.35, ol=0.6)
    sm = union(body, tailm)
    shp(cv, sm, col, bv=0.04, sh=0.45, ol=0.6, gloss=0.3)
    # overlapping scales: rows of rounded plates (a scallop pattern following the body)
    sc_es = []
    ys = np.arange(0.27, 0.85, 0.032)
    for j, y in enumerate(ys):
        for i in range(-1, 26):
            x = 0.36 + i * 0.03 + (0.015 if j % 2 else 0.0)
            if sample(sm, x, y) > 0.5:
                sc_es.append((x, y))
    edge_m = Z()
    im, d = _P._new()
    for (x, y) in sc_es:
        r = 0.018
        d.arc([_P._px(x - r), (y - r) * U, _P._px(x + r), (y + r) * U], 10, 170, fill=255, width=max(1, int(0.006 * U)))
    edge_m = _P._arr(im, 0.6)
    cv.mul(edge_m * sm, 0.55)
    hl_m = shift(edge_m, -0.003, -0.004)
    cv.add('#e8d8a0', np.clip(hl_m - edge_m, 0, 1) * sm * 0.35)
    belly = blob([(0.30, 0.43), (0.36, 0.47), (0.45, 0.58), (0.52, 0.67), (0.47, 0.67), (0.37, 0.56), (0.30, 0.47)])
    cv.over('#d8b898', belly * sm * 0.85)
    fore = limb([(0.38, 0.47), (0.34, 0.52), (0.31, 0.50)], [0.04, 0.032, 0.026])
    shp(cv, fore, '#c8a888', bv=0.006, sh=0.2, ol=0.6)
    claws = lines([[(0.31, 0.50), (0.29, 0.53)], [(0.315, 0.495), (0.30, 0.535)]], 0.006)
    det(cv, claws, '#3a2a20', ol=0.3)
    head = blob([(0.32, 0.36), (0.27, 0.345), (0.21, 0.355), (0.165, 0.385), (0.20, 0.40), (0.27, 0.42), (0.33, 0.43)])
    shp(cv, head, '#c8a888', bv=0.012, sh=0.2, ol=0.6, gloss=0.3)
    cv.over('#2a1c14', ell(0.168, 0.386, 0.008, 0.007))
    eye(cv, 0.255, 0.372, 0.007)
    rimlight(cv, union(sm, head), '#f8f0c8', 0.006, 0.008, 0.35)
    return fin(cv, 'jade')


# ============================================================== WC helpers: masonry, people, horses, camels, elephants
def brickwork(cv, m, y0, y1, dy=0.02, dx=0.045, col='#3a1a10', k=0.25, w=0.0035, x0=None, x1=None, jitter=0.0, rng=None):
    x0 = XMIN if x0 is None else x0
    x1 = XMAX if x1 is None else x1
    segs = []
    r = 0
    y = y0
    while y < y1:
        segs.append([(x0, y), (x1, y)])
        x = x0 + ((dx / 2) if r % 2 else 0.0)
        while x < x1:
            xx = x + (((rng.random() - 0.5) * jitter) if (rng is not None and jitter) else 0.0)
            segs.append([(xx, y), (xx, y + dy)])
            x += dx
        y += dy
        r += 1
    cv.over(col, lines(segs, w) * m * k)


def along(Lc, f):
    """Point at fraction f of the way along a joint chain."""
    segs = [math.hypot(Lc[i + 1][0] - Lc[i][0], Lc[i + 1][1] - Lc[i][1]) for i in range(len(Lc) - 1)]
    t = f * sum(segs)
    for i, L in enumerate(segs):
        if t <= L or i == len(segs) - 1:
            k = min(1.0, t / max(L, 1e-6))
            return (Lc[i][0] + (Lc[i + 1][0] - Lc[i][0]) * k, Lc[i][1] + (Lc[i + 1][1] - Lc[i][1]) * k)
        t -= L
    return Lc[-1]


def person(cv, x, base, s, d=1, legs=((0, 0), (0, 0)), arms=((8, 4), (-8, -4)), lean=0.0, skin='#9a6a44',
           top='#c03030', sleeve='long', legc=None, footc=None, skirt=None, hem=0.45, flare=0.04, bulk=1.0,
           hair='#1a1210', sh=0.3, ol=0.6, ground=True, hip_at=None, far=0.25, parts='LAlTaH', face=True, hr_k=1.08):
    """A person in a 3/4 side view facing d (+1 right). Local frame u forward, v up, unit s = standing height.
    legs = (front (thigh, shin), back (thigh, shin)), arms = (front (upper, fore), back (upper, fore)): degrees from
    straight down, + = forward (90 = pointing forward, 180 = straight up); an arm may be None.
    sleeve: 'long' | 'short' | 'none'. skirt: colour of a waist cloth / robe from the waist down to `hem`
    (fraction of the leg left bare: 0 = to the ankles, 0.5 = knee length). hip_at=(x, y) places the hip (riders).
    parts: L back leg, A back arm, l front leg, T torso, a front arm, H head.
    Returns a dict of screen points: h1 h2 (hands), e1 e2 (elbows), head, hr, sh1 sh2, hip, knee1 ankle1 knee2 ankle2."""
    b = bulk
    a = math.radians(lean)
    ca, sa = math.cos(a), math.sin(a)

    def R(u, v):
        return (u * ca + v * sa, -u * sa + v * ca)
    L1 = chain((0.028, 0.0), legs[0], (0.245, 0.235))
    L2 = chain((-0.025, 0.0), legs[1], (0.245, 0.235))
    sh1, sh2 = R(0.02, 0.285), R(-0.035, 0.29)
    A1 = chain(sh1, arms[0], (0.165, 0.15)) if arms[0] is not None else None
    A2 = chain(sh2, arms[1], (0.165, 0.15)) if arms[1] is not None else None
    if hip_at is not None:
        hx0, hy0 = hip_at
        M = lambda u, v: (hx0 + d * u * s, hy0 - v * s)
    else:
        low = min(L1[2][1] - 0.042, L2[2][1] - 0.042, L1[1][1] - 0.036, L2[1][1] - 0.036)
        M = lambda u, v: (x + d * u * s, base - (v - low) * s)
    lc = legc if legc is not None else skin
    fc = footc if footc is not None else (legc if legc is not None else darken(skin, 0.15))
    info = dict(M=M, s=s, d=d, skin=skin, R=R)

    def handpt(Ac):
        (u0, v0), (u1, v1) = Ac[1], Ac[2]
        Lx = math.hypot(u1 - u0, v1 - v0) or 1e-6
        return (u1 + (u1 - u0) / Lx * 0.032, v1 + (v1 - v0) / Lx * 0.032)
    if A1 is not None:
        info['h1'] = M(*handpt(A1))
        info['e1'] = M(*A1[1])
    if A2 is not None:
        info['h2'] = M(*handpt(A2))
        info['e2'] = M(*A2[1])

    def leg_mask(Lc):
        return limb(MP(M, Lc), [0.10 * b * s, 0.075 * s, 0.058 * s])

    def foot_mask(Lc):
        u1, v1 = Lc[2]
        return KP.shoe_m(*M(u1, v1 - 0.020), 0.066 * s, d)

    def draw_arm(Ac, dark):
        k = (lambda c: darken(c, far)) if dark else (lambda c: C(c))
        full = limb(MP(M, Ac), [0.072 * b * s, 0.06 * s, 0.05 * s])
        if sleeve == 'long':
            shp(cv, full, k(top), bv=0.02 * s, sh=sh * 0.5, ol=ol, gloss=0.2)
        else:
            shp(cv, full, k(skin), bv=0.02 * s, sh=sh * 0.5, ol=ol, gloss=0.2)
            if sleeve == 'short':
                shp(cv, limb(MP(M, Ac[:2]), [0.078 * b * s, 0.066 * s]), k(top), bv=0.02 * s, sh=0, ol=ol, gloss=0.2)
        shp(cv, KP.palm_m([M(*Ac[1]), M(*handpt(Ac))], 0.066 * s, d), k(skin), bv=0.012 * s, sh=0, ol=ol * 0.8, gloss=0.12)
    if 'L' in parts:
        shp(cv, leg_mask(L2), darken(lc, far), bv=0.025 * s, sh=sh * 0.5, ol=ol, gloss=0.15)
        shp(cv, foot_mask(L2), darken(fc, far), bv=0.01 * s, sh=0, ol=ol)
    if 'A' in parts and A2 is not None:
        draw_arm(A2, True)
    if 'l' in parts:
        shp(cv, leg_mask(L1), lc, bv=0.025 * s, sh=sh * 0.5, ol=ol, gloss=0.15)
        shp(cv, foot_mask(L1), fc, bv=0.01 * s, sh=0, ol=ol)
    if 'T' in parts:
        if skirt is not None:
            f = 1.0 - hem
            p1, p2 = along(L1, f), along(L2, f)
            fu = max(p1[0], p2[0]) + flare + 0.035
            bu = min(p1[0], p2[0]) - flare - 0.035
            hv = min(p1[1], p2[1])
            w1, w2 = R(-0.074 * b, 0.12), R(0.078 * b, 0.12)
            skm = poly(MP(M, [w1, w2, (fu, hv + 0.012), ((fu + bu) / 2, hv - 0.004), (bu, hv + 0.012)]))
            shp(cv, skm, skirt, bv=0.03 * s, sh=sh * 0.7, ol=ol, gloss=0.15)
            info['skirt'] = skm
        TORSO = [(-0.068 * b, -0.01), (0.072 * b, -0.01), (0.062 * b, 0.10), (0.078 * b, 0.20), (0.07 * b, 0.28), (0.035, 0.318),
                 (-0.045, 0.32), (-0.082 * b, 0.285), (-0.078 * b, 0.19), (-0.058 * b, 0.09)]
        tm = blob(MP(M, [R(u, v) for (u, v) in TORSO]))
        neck = limb(MP(M, [R(0.0, 0.28), R(0.008, 0.37)]), [0.052 * s, 0.046 * s])
        shp(cv, neck, skin, bv=0.01 * s, sh=0, ol=ol)
        shp(cv, tm, top, bv=0.035 * s, sh=sh, ol=ol, gloss=0.2)
        info['torso'] = tm
    if 'a' in parts and A1 is not None:
        draw_arm(A1, False)
    hx, hy = M(*R(0.012, 0.425))
    hr = 0.068 * s * hr_k
    if 'H' in parts:
        head = KP.peg_m(hx, hy, hr, d) if face else ell(hx, hy, hr, hr * 1.06)
        shp(cv, head, skin, bv=0.02 * s, sh=0.15, ol=ol, gloss=0.15)
        if face:
            KP.peg_face(cv, hx, hy, hr, d, skin, hair)
        if hair:
            behind = ((XN - hx) * d < -hr * 0.1).astype(np.float32)
            hm = KP.peg_hair(hx, hy, hr, d) if face else ell(hx - d * hr * 0.18, hy - hr * 0.2, hr * 1.04, hr * 0.94) * np.clip(band(-1, hy - hr * 0.25, 0.6) + behind, 0, 1)
            shp(cv, hm, hair, bv=0.01 * s, sh=0, ol=ol * 0.7, gloss=0.2)
    info.update(head=(hx, hy), hr=hr, sh1=M(*sh1), sh2=M(*sh2), hip=M(0, 0), knee1=M(*L1[1]), ankle1=M(*L1[2]),
                knee2=M(*L2[1]), ankle2=M(*L2[2]))
    return info


def hand(cv, P, which='h1'):
    """Repaint a hand over a held prop."""
    shp(cv, ell(*P[which], 0.038 * P['s']), P['skin'], bv=0.012 * P['s'], sh=0, ol=0.5, gloss=0.2)


def pole(cv, p0, p1, w, col='#7a5634', tip=None, tipc='#c8ccd0', tiplen=0.05, ol=0.55):
    shp(cv, line([p0, p1], w), col, bv=0.003, sh=0.25, ol=ol)
    if tip:
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1e-6
        ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        nx, ny = -uy, ux
        hw = w * 1.3
        pts = [(p1[0] - ux * 0.004 + nx * hw, p1[1] - uy * 0.004 + ny * hw), (p1[0] + ux * tiplen, p1[1] + uy * tiplen),
               (p1[0] - ux * 0.004 - nx * hw, p1[1] - uy * 0.004 - ny * hw)]
        shp(cv, poly(pts), tipc, bv=0.004, sh=0.2, ol=ol, gloss=0.6)


H_BODY = [(0.57, 0.80), (0.50, 0.62), (0.34, 0.53), (0.05, 0.50), (-0.20, 0.53), (-0.32, 0.47), (-0.50, 0.50),
          (-0.585, 0.72), (-0.56, 0.90), (-0.46, 1.00), (-0.27, 1.04), (-0.02, 0.97), (0.20, 1.00), (0.34, 1.07), (0.48, 1.00)]
H_NECK = [(0.25, 1.00), (0.37, 1.16), (0.49, 1.32), (0.62, 1.45), (0.69, 1.44), (0.77, 1.35), (0.85, 1.25), (0.91, 1.17),
          (0.95, 1.11), (0.945, 1.06), (0.90, 1.05), (0.86, 1.05), (0.80, 1.09), (0.72, 1.15), (0.675, 1.21), (0.635, 1.225),
          (0.615, 1.10), (0.595, 0.94), (0.54, 0.80), (0.37, 0.86)]
H_CREST = [(0.62, 1.45), (0.49, 1.32), (0.37, 1.16), (0.24, 1.02)]
HPOSE = {
    'stand': dict(nf=(0, 0, 25), ff=(-8, -4, 22), nh=(-25, 3, 25), fh=(-12, 9, 28)),
    'walk': dict(nf=(24, 12, 38), ff=(-14, -8, 18), nh=(-32, -4, 20), fh=(-6, 16, 32)),
    'gallop': dict(nf=(62, 48, 58), ff=(-28, -48, -25), nh=(-8, 40, 52), fh=(-58, -62, -48)),
}
H_ATT = dict(nf=(0.40, 0.60), ff=(0.44, 0.62), nh=(-0.34, 0.58), fh=(-0.28, 0.60))
H_LEN = dict(f=(0.30, 0.21, 0.08), h=(0.29, 0.25, 0.08))
H_W = dict(f=(0.15, 0.085, 0.072, 0.066), h=(0.18, 0.095, 0.076, 0.066))
H_TAILS = {'hang': ([(-0.53, 0.94), (-0.62, 0.82), (-0.65, 0.62), (-0.61, 0.42)], [0.07, 0.11, 0.12, 0.05]),
           'stream': ([(-0.53, 0.94), (-0.70, 0.96), (-0.88, 0.91), (-1.03, 0.95)], [0.07, 0.12, 0.12, 0.04])}


def horse(cv, x, base, s, d=1, col='#7a4a28', mane=None, pose='stand', lift=0.0, tail='hang', far=0.3, sh=0.35,
          ol=0.6, hoofc='#2a2420', socks=False):
    """Side-view horse; s = height at the withers. Returns a dict of screen points and masks."""
    P = HPOSE[pose]
    LG = {k: chain(H_ATT[k], P[k], H_LEN[k[1]]) for k in ('nf', 'ff', 'nh', 'fh')}
    low = min(LG[k][-1][1] for k in LG) - 0.035
    M0 = mapper(x, base, s, d)
    M = lambda u, v: M0(u, v - low + lift)
    mane = mane or darken(col, 0.55)

    def legm(k):
        return limb(MP(M, LG[k]), [w * s for w in H_W[k[1]]])

    def hoofm(k):
        (u0, v0), (u1, v1) = LG[k][-2], LG[k][-1]
        L = math.hypot(u1 - u0, v1 - v0) or 1e-6
        du, dv = (u1 - u0) / L, (v1 - v0) / L
        nu, nv = -dv, du
        q = [(u1 + nu * 0.036, v1 + nv * 0.036), (u1 + du * 0.065 + nu * 0.046, v1 + dv * 0.065 + nv * 0.046),
             (u1 + du * 0.065 - nu * 0.046, v1 + dv * 0.065 - nv * 0.046), (u1 - nu * 0.036, v1 - nv * 0.036)]
        return poly(MP(M, q))
    fm = union(legm('ff'), legm('fh'))
    shp(cv, fm, darken(col, far), bv=0.03 * s, sh=sh * 0.6, ol=ol, gloss=0.1)
    for k in ('ff', 'fh'):
        shp(cv, hoofm(k), darken(hoofc, 0.2), bv=0.01 * s, sh=0, ol=ol)
    tp, tw = H_TAILS[tail]
    tm = limb(MP(M, tp), [w * s for w in tw])
    shp(cv, tm, mane, bv=0.03 * s, sh=sh * 0.6, ol=ol, gloss=0.25)
    body = blob(MP(M, H_BODY))
    nk = blob(MP(M, H_NECK))
    near = union(legm('nf'), legm('nh'))
    m = union(body, nk, near)
    shp(cv, poly(MP(M, [(0.585, 1.455), (0.575, 1.60), (0.63, 1.47)])), darken(col, 0.3), bv=0.01 * s, sh=0, ol=ol)
    shp(cv, m, col, bv=0.07 * s, sh=sh, ol=ol, gloss=0.25)
    cv.mul(m * blob(MP(M, [(0.45, 0.62), (0.0, 0.56), (-0.35, 0.60), (-0.3, 0.50), (0.0, 0.47), (0.45, 0.52)])), 0.22)
    if socks:
        for k in ('nf', 'nh'):
            cv.over('#f2eee6', limb(MP(M, LG[k][2:]), [0.08 * s, 0.075 * s]) * 0.95)
    for k in ('nf', 'nh'):
        shp(cv, hoofm(k), hoofc, bv=0.01 * s, sh=0, ol=ol)
    outer = [(u - 0.055, v + 0.045) for (u, v) in H_CREST]
    mm = poly(cr(MP(M, H_CREST + outer[::-1]), 6))
    shp(cv, mm, mane, bv=0.02 * s, sh=0.1, ol=ol * 0.8, gloss=0.2)
    shp(cv, poly(MP(M, [(0.615, 1.45), (0.64, 1.61), (0.675, 1.445)])), col, bv=0.01 * s, sh=0, ol=ol)
    ex, ey = M(0.735, 1.33)
    eye(cv, ex, ey, 0.03 * s)
    cv.mul(ell(*M(0.925, 1.115), 0.024 * s, 0.018 * s), 0.6)
    rimlight(cv, m, '#ffffff', 0.005, 0.007, 0.25)
    return dict(M=M, mask=union(m, tm, mm), saddle=M(-0.03, 1.02), withers=M(0.30, 1.06), mouth=M(0.92, 1.07),
                eye=(ex, ey), poll=M(0.64, 1.47), chest=M(0.56, 0.80), nose=M(0.95, 1.09), body=body, neck=nk)


def bridle(cv, Hd, col='#3a2418', k=1.0):
    M = Hd['M']
    cv.over(col, lines([[M(0.64, 1.44), M(0.80, 1.16), M(0.92, 1.08)], [M(0.69, 1.25), M(0.86, 1.22)],
                        [M(0.88, 1.10), M(0.55, 1.05), M(0.30, 1.10)]], 0.012 * k) * 0.9)


def bactrian(cv, x, base, s, d=1, col='#9a6c42', dark='#5a3c22', bales=None, far=0.3, sh=0.35, ol=0.6, step=0.0):
    """Two-humped camel in profile; s = shoulder height. bales = (colour, cord colour) or None."""
    M = mapper(x, base, s, d)
    a = step
    farlegs = limbs([(MP(M, [(0.28, 0.62), (0.26 - a * 0.06, 0.32), (0.27 - a * 0.10, 0.03)]), [0.10 * s, 0.065 * s, 0.06 * s]),
                     (MP(M, [(-0.30, 0.66), (-0.30 + a * 0.06, 0.33), (-0.31 + a * 0.10, 0.03)]), [0.12 * s, 0.07 * s, 0.06 * s])])
    shp(cv, farlegs, darken(col, far), bv=0.02 * s, sh=sh * 0.6, ol=ol)
    nearlegs = limbs([(MP(M, [(0.36, 0.62), (0.39 + a * 0.06, 0.32), (0.38 + a * 0.10, 0.03)]), [0.10 * s, 0.065 * s, 0.06 * s]),
                      (MP(M, [(-0.38, 0.66), (-0.42 - a * 0.06, 0.33), (-0.38 - a * 0.10, 0.03)]), [0.12 * s, 0.07 * s, 0.06 * s])])
    feet = ells([(M(0.40 + a * 0.10, 0.025)[0], M(0, 0.025)[1], 0.06 * s, 0.025 * s), (M(-0.36 - a * 0.10, 0.025)[0], M(0, 0.025)[1], 0.06 * s, 0.025 * s)])
    body = blob(MP(M, [(0.48, 0.86), (0.44, 0.62), (0.20, 0.56), (-0.20, 0.56), (-0.44, 0.62), (-0.52, 0.80), (-0.48, 0.98),
                       (-0.30, 1.02), (0.25, 1.02), (0.45, 1.00)]))
    humps = union(ell(*M(0.16, 1.02), 0.15 * s, 0.25 * s), ell(*M(-0.24, 1.02), 0.16 * s, 0.25 * s)) * band(-1, M(0, 1.0)[1])
    neck = limb(MP(M, cr([(0.40, 0.90), (0.58, 0.86), (0.68, 1.02), (0.72, 1.22)], 6, closed=False)),
                [w * s for w in np.linspace(0.20, 0.11, 19)])
    head = blob(MP(M, [(0.66, 1.26), (0.72, 1.33), (0.82, 1.32), (0.92, 1.26), (0.95, 1.21), (0.90, 1.18), (0.80, 1.19), (0.70, 1.21)]))
    tail = limb(MP(M, [(-0.50, 0.92), (-0.56, 0.74)]), [0.045 * s, 0.03 * s])
    shp(cv, tail, dark, bv=0.01 * s, sh=0.2, ol=ol)
    allm = union(body, humps, neck, head, nearlegs, feet)
    shp(cv, allm, col, bv=0.06 * s, sh=sh, ol=ol, gloss=0.2)
    cv.over(dark, allm * union(ell(*M(0.16, 1.24), 0.10 * s, 0.06 * s), ell(*M(-0.24, 1.24), 0.11 * s, 0.06 * s)) * 0.9)
    cv.over(dark, allm * blade(MP(M, [(0.50, 0.80), (0.62, 0.86), (0.70, 1.0), (0.72, 1.12)]), 0.09 * s, 0.05 * s) * 0.85)
    cv.over(dark, allm * ell(*M(0.70, 1.30), 0.07 * s, 0.05 * s) * 0.7)
    shp(cv, ell(*M(0.71, 1.34), 0.025 * s, 0.035 * s), dark, bv=0.005 * s, sh=0, ol=ol)
    eye(cv, *M(0.80, 1.27), 0.022 * s)
    cv.mul(ell(*M(0.94, 1.22), 0.015 * s, 0.012 * s), 0.6)
    fur(cv, cv.rng, allm, 70, 0.03 * s / 0.3, 100, darken(col, 0.3), w=0.004, jitter=20, k=0.4,
        box=(min(M(-0.5, 0)[0], M(0.9, 0)[0]), M(0, 1.3)[1], max(M(-0.5, 0)[0], M(0.9, 0)[0]), M(0, 0.5)[1]))
    out = dict(M=M, mask=allm, nose=M(0.94, 1.22), head=M(0.80, 1.26))
    if bales:
        bc, cc = bales
        for (u0, u1) in ((-0.40, -0.06), (0.0, 0.30)):
            p0, p1 = M(u0, 1.02), M(u1, 0.70)
            bm = rrect(min(p0[0], p1[0]), p0[1], max(p0[0], p1[0]), p1[1], 0.04 * s)
            shp(cv, bm, bc, bv=0.04 * s, sh=0.3, ol=ol, gloss=0.3)
            xm = (p0[0] + p1[0]) / 2
            cv.over(cc, union(rect(xm - 0.008 * s / 0.3, p0[1], xm + 0.008 * s / 0.3, p1[1]),
                              band(p0[1] + (p1[1] - p0[1]) * 0.45, p0[1] + (p1[1] - p0[1]) * 0.55)) * bm * 0.9)
            cv.add('#ffffff', np.clip(bm - shift(bm, 0.004, 0.006), 0, 1) * 0.3)
    return out


def elephant(cv, x, base, s, d=1, col='#7c7874', far=0.3, sh=0.35, ol=0.6, tusk='#f0e8d4', step=0.0):
    """Asian elephant in profile; s = shoulder height."""
    M = mapper(x, base, s, d)
    a = step
    fl = limbs([(MP(M, [(0.30, 0.55), (0.28 - a * 0.06, 0.03)]), [0.20 * s, 0.17 * s]),
                (MP(M, [(-0.32, 0.55), (-0.30 + a * 0.06, 0.03)]), [0.21 * s, 0.17 * s])])
    shp(cv, fl, darken(col, far), bv=0.04 * s, sh=sh * 0.6, ol=ol)
    tailm = limb(MP(M, [(-0.64, 0.86), (-0.68, 0.62), (-0.68, 0.44)]), [0.035 * s, 0.025 * s, 0.03 * s])
    shp(cv, tailm, darken(col, 0.2), bv=0.008 * s, sh=0.2, ol=ol)
    body = blob(MP(M, [(0.52, 0.86), (0.56, 0.62), (0.45, 0.44), (0.10, 0.40), (-0.30, 0.42), (-0.55, 0.52), (-0.66, 0.72),
                       (-0.62, 0.92), (-0.45, 1.05), (-0.10, 1.10), (0.20, 1.07), (0.42, 1.02)]))
    head = blob(MP(M, [(0.40, 1.04), (0.52, 1.19), (0.66, 1.22), (0.78, 1.14), (0.86, 0.99), (0.87, 0.82), (0.80, 0.72),
                       (0.68, 0.70), (0.56, 0.78)]))
    tp = cr([(0.82, 0.84), (0.90, 0.60), (0.93, 0.36), (0.92, 0.16), (0.99, 0.08)], 6, closed=False)
    trunk = limb(MP(M, tp), [w * s for w in np.linspace(0.16, 0.06, len(tp))])
    nl = limbs([(MP(M, [(0.40, 0.55), (0.43 + a * 0.06, 0.03)]), [0.21 * s, 0.18 * s]),
                (MP(M, [(-0.42, 0.55), (-0.45 - a * 0.06, 0.03)]), [0.22 * s, 0.18 * s])])
    allm = union(body, head, trunk, nl)
    shp(cv, allm, col, bv=0.08 * s, sh=sh, ol=ol, gloss=0.2)
    cv.mul(allm * body * vmask(M(0, 0.55)[1], M(0, 0.40)[1]), 0.2)
    cv.mul(lines([MP(M, [(0.87, 0.40 + 0.06 * i), (0.95, 0.40 + 0.06 * i)]) for i in range(5)], 0.004) * trunk, 0.3)
    ear = blob(MP(M, [(0.50, 1.03), (0.60, 1.08), (0.665, 0.95), (0.63, 0.76), (0.55, 0.74), (0.48, 0.88)]))
    shp(cv, ear, darken(col, 0.08), bv=0.03 * s, sh=0.2, ol=ol, gloss=0.15)
    tkp = cr([(0.80, 0.76), (0.90, 0.67), (1.00, 0.66)], 6, closed=False)
    tk = limb(MP(M, tkp), [w * s for w in np.linspace(0.05, 0.022, len(tkp))])
    shp(cv, tk, tusk, bv=0.015 * s, sh=0.25, ol=ol, gloss=0.5)
    eye(cv, *M(0.72, 1.00), 0.022 * s)
    toes = ells([(M(u, 0.03)[0], M(0, 0.03)[1], 0.025 * s, 0.018 * s) for u in (0.37 + a * 0.06, 0.45 + a * 0.06, -0.48 - a * 0.06, -0.40 - a * 0.06)])
    cv.over('#e0dcd4', toes * 0.6)
    rimlight(cv, allm, '#ffffff', 0.005, 0.007, 0.25)
    return dict(M=M, mask=allm, neck=M(0.40, 1.10), back=M(-0.15, 1.10), head=head, body=body)


# ============================================================== WC - CULTURE WONDERS (World Wonders: gold frame, gold badge)
def terrace(cv, rng, y, col, amp=0.012, rice=True):
    pts = [(XMIN, y + amp), (0.15, y), (0.5, y + amp * 0.6), (0.85, y - amp * 0.4), (XMAX, y + amp)]
    m = ridge(cv, pts, col, darken(col, 0.2), bv=0.012, ol=0.4, sh=0.25)
    top = cr(pts, 8, closed=False)
    cv.add('#eef8ff', line([(px, py + 0.011) for (px, py) in top], 0.006) * 0.55)
    if rice:
        grass(cv, rng, XMIN, XMAX, y + 0.035, y + 0.09, 110, 0.025, darken(col, 0.25), w=0.005, lean=0.15, k=0.6)
    return m


@scene
def hz_culture_majapahit():
    cv = Canvas(8201)
    rng = cv.rng
    bg(cv, '#96c2e8', '#fcefd6', 0.0, 0.62, clouds=0.25, cl='#fffaf0')
    sun_glow(cv, 0.50, 0.50, 0.6, '#ffe3a6', 0.65)
    ridge(cv, [(XMIN, 0.58), (0.05, 0.53), (0.35, 0.57), (0.65, 0.52), (XMAX, 0.56)], '#8eb0a8', '#9cb8a6')
    mist(cv, 0.58, 0.05, '#f6f0e0', 0.55)
    terrace(cv, rng, 0.60, '#a8d058')
    terrace(cv, rng, 0.68, '#8cc44a')
    brick = '#b2513a'
    gate = Z()
    for side in (-1, 1):
        xi = 0.5 + side * 0.033
        xo = 0.5 + side * 0.285
        inw = -side

        def sp(off):
            a_ = xo + inw * off
            return min(a_, xi), max(a_, xi)
        lo, hi = sp(-0.03)
        shp(cv, rect(lo, 0.745, hi, 0.82), darken(brick, 0.12), bv=0.012, sh=0.4, ol=0.6)
        lo, hi = sp(-0.015)
        shp(cv, rect(lo, 0.728, hi, 0.756), lighten(brick, 0.08), bv=0.006, sh=0.2, ol=0.5)
        lo, hi = sp(0.0)
        body = rect(lo, 0.475, hi, 0.735)
        shp(cv, body, brick, bv=0.014, sh=0.35, ol=0.6)
        cv.shape(rect(lo + 0.035, 0.515, hi - 0.035, 0.695), darken(brick, 0.12), bevel=0.01, depth=-0.8, gloss=0, shadow=0,
                 outline=0.3, ow=0.006, grad=0)
        lo, hi = sp(-0.015)
        shp(cv, rect(lo, 0.448, hi, 0.48), lighten(brick, 0.1), bv=0.006, sh=0.25, ol=0.5)
        gm = union(rect(*sp(-0.03)[:1], 0.745, sp(-0.03)[1], 0.82), body)
        for i in range(5):
            off = 0.03 + i * 0.05
            y1 = 0.448 - i * 0.06
            y0 = y1 - 0.06
            lo, hi = sp(off)
            t = rect(lo, y0 + 0.012, hi, y1)
            shp(cv, t, brick if i % 2 == 0 else darken(brick, 0.06), bv=0.008, sh=0.3, ol=0.55)
            lo2, hi2 = sp(off - 0.012)
            shp(cv, rect(lo2, y0, hi2, y0 + 0.016), lighten(brick, 0.12), bv=0.004, sh=0.2, ol=0.5)
            gm = union(gm, t)
        cx0 = xi - 0.024 if side < 0 else xi
        crown = union(rect(cx0, 0.112, cx0 + 0.024, 0.15), ell(cx0 + 0.012 + side * 0.0, 0.112, 0.012, 0.012))
        shp(cv, crown, lighten(brick, 0.06), bv=0.006, sh=0.2, ol=0.55)
        gate = union(gate, gm, crown)
    brickwork(cv, gate, 0.10, 0.82, dy=0.018, dx=0.04, col='#5a2216', k=0.28, w=0.003)
    rimlight(cv, gate, '#ffd890', 0.006, 0.006, 0.35)
    cv.add('#fff0c0', rect(0.468, 0.12, 0.532, 0.80) * vmask(0.1, 0.8) * 0.25)
    terrace(cv, rng, 0.84, '#78b440')
    terrace(cv, rng, 0.92, '#5ea036')
    for i in range(5):
        st = rect(0.44 - i * 0.018, 0.80 + i * 0.03, 0.56 + i * 0.018, 0.83 + i * 0.03)
        shp(cv, st, '#c87a5a' if i % 2 == 0 else '#b86a4a', bv=0.006, sh=0.25, ol=0.5)
    return fin(cv, 'gold', 'gold')


def manuscript_marks(rng, x0, x1, y, h, n=None):
    """Rows of small angular strokes that suggest a script without forming letters."""
    segs = []
    x = x0
    while x < x1 - 0.012:
        w = 0.010 + 0.008 * rng.random()
        k = int(rng.integers(0, 3))
        if k == 0:
            segs.append([(x, y + h * 0.5), (x + w * 0.5, y - h * 0.5), (x + w, y + h * 0.5)])
        elif k == 1:
            segs.append([(x, y - h * 0.5), (x + w * 0.5, y + h * 0.5), (x + w, y - h * 0.5)])
        else:
            segs.append([(x, y), (x + w * 0.6, y - h * 0.4), (x + w, y + h * 0.3)])
        x += w + 0.006 + (0.02 if rng.random() < 0.12 else 0.0)
    return segs


@scene
def hz_culture_bugis():
    cv = Canvas(8202)
    rng = cv.rng
    bg(cv, '#3e88d0', '#d8eef8', 0.0, 0.50, clouds=0.35)
    K.sea(cv, '#2a86b4', 0.48, waves=0.45)
    shore = [(XMIN, 0.68), (0.25, 0.645), (0.6, 0.66), (XMAX, 0.625)]
    ridge(cv, shore, '#e8d4a4', '#c4a070')
    cv.over('#f8f4e8', curve([(px, py - 0.004) for (px, py) in shore], 0.008) * 0.7)
    # the shipwrights' timber, stacked end-on
    logs = [(0.11 + 0.06 * i, 0.695, 0.031) for i in range(4)] + [(0.14 + 0.06 * i, 0.642, 0.03) for i in range(3)] + \
           [(0.17 + 0.06 * i, 0.590, 0.029) for i in range(2)]
    for (lx, ly, lr) in logs:
        shp(cv, ell(lx, ly, lr), '#7a4e2e', bv=0.01, sh=0.35, ol=0.6)
        det(cv, ell(lx + 0.003, ly, lr * 0.74), '#d8b07a')
        cv.over('#9a6a3a', ring(lx + 0.003, ly, lr * 0.42, lr * 0.42, 0.004) * 0.7)
    # the ship, beached: ironwood hull, high stern, two masts with tall sails
    keel = cr([(0.27, 0.515), (0.40, 0.585), (0.58, 0.615), (0.76, 0.60), (0.86, 0.555), (0.905, 0.455)], 6, closed=False)
    deck = cr([(0.885, 0.45), (0.80, 0.50), (0.62, 0.522), (0.44, 0.518), (0.32, 0.50), (0.27, 0.515)], 6, closed=False)
    hull = poly(keel + deck)
    shp(cv, line([(0.30, 0.50), (0.13, 0.44)], 0.012), '#5a3a24', bv=0.003, sh=0.25, ol=0.55)
    for (mx, top) in ((0.47, 0.12), (0.645, 0.095)):
        shp(cv, rect(mx - 0.007, top, mx + 0.007, 0.53), '#6a4a2c', bv=0.004, sh=0.25, ol=0.55)
    sail = '#f0e6c8'
    s1 = poly([(0.478, 0.15), (0.60, 0.21), (0.615, 0.49), (0.478, 0.495)])
    s2 = poly([(0.653, 0.125), (0.79, 0.19), (0.81, 0.46), (0.653, 0.47)])
    jib = poly([(0.462, 0.15), (0.462, 0.48), (0.15, 0.445)])
    for sm_ in (jib, s1, s2):
        shp(cv, sm_, sail, bv=0.015, sh=0.3, ol=0.55, gloss=0.2)
        cv.mul(sm_ * vmask(0.15, 0.50) * hmask(0.4, 0.9), 0.12)
    seams = lines([[(0.52, 0.18), (0.53, 0.49)], [(0.565, 0.20), (0.575, 0.49)], [(0.70, 0.15), (0.71, 0.465)], [(0.75, 0.17), (0.76, 0.46)],
                   [(0.40, 0.21), (0.40, 0.47)], [(0.33, 0.28), (0.33, 0.46)]], 0.004)
    cv.mul(seams * union(s1, s2, jib), 0.3)
    cv.over('#3a2a1c', lines([[(0.47, 0.12), (0.13, 0.44)], [(0.645, 0.095), (0.905, 0.45)]], 0.0035) * 0.6)
    shp(cv, hull, vgrad('#7a5232', '#3e2616', 0.45, 0.62), bv=0.02, sh=0.45, ol=0.65, gloss=0.25, grad=0)
    stern = poly([(0.78, 0.505), (0.80, 0.43), (0.905, 0.415), (0.905, 0.455)])
    shp(cv, stern, '#6a4428', bv=0.008, sh=0.2, ol=0.6)
    cv.mul(lines([[(0.32, 0.535), (0.60, 0.565), (0.84, 0.54)], [(0.36, 0.56), (0.60, 0.59), (0.82, 0.57)]], 0.004) * hull, 0.4)
    cv.over('#e8c860', line([(0.30, 0.508), (0.60, 0.528), (0.88, 0.47)], 0.006) * hull * 0.8)
    for cxk in (0.45, 0.70):
        shp(cv, rect(cxk - 0.02, 0.60, cxk + 0.02, 0.64), '#8a6a44', bv=0.004, sh=0.3, ol=0.5)
    # a palm-leaf manuscript in the foreground: long leaves between wooden boards, bound with a cord
    shp(cv, rrect(0.12, 0.885, 0.88, 0.93, 0.01), '#5a3420', bv=0.008, sh=0.4, ol=0.6)
    for i, (yy, ang) in enumerate(((0.905, -1.5), (0.865, 1.0), (0.825, -0.5))):
        lf = rot(rrect(0.13, yy - 0.024, 0.87, yy + 0.024, 0.012), ang, 0.5, yy)
        shp(cv, lf, '#e6d4a0', bv=0.008, sh=0.35, ol=0.6, gloss=0.2)
        marks = manuscript_marks(rng, 0.17, 0.83, yy - 0.006, 0.010) + manuscript_marks(rng, 0.17, 0.83, yy + 0.010, 0.010)
        cv.over('#3a2a1c', rot(lines(marks, 0.0035), ang, 0.5, yy) * lf * 0.8)
    holes = ells([(0.34, 0.83, 0.009, 0.009), (0.66, 0.83, 0.009, 0.009)])
    cv.over('#2a1a10', holes)
    cv.over('#a8302a', lines([[(0.34, 0.83), (0.33, 0.93), (0.28, 0.96)], [(0.66, 0.83), (0.67, 0.93), (0.72, 0.96)]], 0.007) * 0.9)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_lapita():
    cv = Canvas(8203)
    rng = cv.rng
    bg(cv, '#5aa8d8', '#e8f6f2', 0.0, 0.48, clouds=0.3)
    K.sea(cv, '#2aaec0', 0.46, waves=0.35)
    cv.over('#86e6d8', band(0.50, 0.62) * vmask(0.66, 0.50) * 0.45)
    cv.add('#ffffff', line([(XMIN, 0.505), (XMAX, 0.50)], 0.006) * 0.5)
    ridge(cv, [(XMIN, 0.63), (0.3, 0.60), (0.7, 0.62), (XMAX, 0.59)], '#f2e4c0', '#cdb68c')
    palm(cv, 0.90, 0.60, 0.42, lean=0.10)
    # outrigger canoe drawn up on the sand behind the pot
    shp(cv, line([(0.60, 0.545), (0.92, 0.535)], 0.022), '#6a4a2c', bv=0.006, sh=0.25, ol=0.55)
    shp(cv, lines([[(0.66, 0.58), (0.67, 0.54)], [(0.84, 0.575), (0.85, 0.535)]], 0.01), '#7a5a3a', bv=0.003, sh=0.2, ol=0.5)
    hull = poly([(0.50, 0.555), (0.56, 0.595), (0.88, 0.595), (0.96, 0.565), (0.92, 0.56), (0.56, 0.565)])
    shp(cv, hull, '#7a4e2c', bv=0.01, sh=0.35, ol=0.6, gloss=0.2)
    # the pot: carinated, flaring rim, bands of white-filled dentate stamping with a stylised face
    clay = '#b8643c'
    potm = blob([(0.33, 0.33), (0.385, 0.36), (0.375, 0.42), (0.30, 0.50), (0.215, 0.585), (0.235, 0.69), (0.32, 0.80),
                 (0.42, 0.865), (0.58, 0.865), (0.68, 0.80), (0.765, 0.69), (0.785, 0.585), (0.70, 0.50), (0.625, 0.42),
                 (0.615, 0.36), (0.67, 0.33)])
    cv.mul(ell(0.52, 0.875, 0.30, 0.03, soft=3), 0.4)
    shp(cv, potm, hgrad(lighten(clay, 0.15), darken(clay, 0.35), 0.22, 0.78), bv=0.05, sh=0.45, ol=0.65, gloss=0.25, grad=0)
    shp(cv, ell(0.50, 0.335, 0.165, 0.028), '#3a1a10', bv=0.004, sh=0, ol=0.6)
    cv.over('#c87a50', ring(0.50, 0.335, 0.165, 0.028, 0.008) * 0.9)
    dots = []

    def dline(pts, step=0.0135):
        dense = cr(pts, 12, closed=False) if len(pts) > 2 else [pts[0], pts[1]]
        acc = 0.0
        for i in range(1, len(dense)):
            (xa, ya), (xb, yb) = dense[i - 1], dense[i]
            seg = math.hypot(xb - xa, yb - ya)
            while acc <= seg:
                t = acc / max(seg, 1e-6)
                dots.append((xa + (xb - xa) * t, ya + (yb - ya) * t, 0.0055, 0.0055))
                acc += step
            acc -= seg
    dline([(0.39, 0.385), (0.61, 0.385)])
    dline([(0.33, 0.445), (0.67, 0.445)])
    for ex in (0.40, 0.60):
        for r in (0.026, 0.045):
            dline([(ex + r * math.cos(math.radians(a)), 0.515 + r * math.sin(math.radians(a))) for a in range(190, 351, 20)])
        dots.append((ex, 0.505, 0.008, 0.008))
    dline([(0.50, 0.465), (0.50, 0.545)])
    dline([(0.47, 0.548), (0.50, 0.565), (0.53, 0.548)])
    dline([(0.24, 0.585), (0.76, 0.585)])
    zz = [(0.25 + 0.0325 * i, 0.60 if i % 2 == 0 else 0.635) for i in range(17)]
    for i in range(len(zz) - 1):
        dline([zz[i], zz[i + 1]])
    dline([(0.25, 0.65), (0.75, 0.65)])
    for cxk in (0.33, 0.45, 0.57, 0.69):
        dline([(cxk - 0.045, 0.67), (cxk - 0.03, 0.70), (cxk, 0.715), (cxk + 0.03, 0.70), (cxk + 0.045, 0.67)])
    dm = ells(dots, soft=0.5) * potm
    cv.mul(blur(dm, 0.002), 0.5)
    cv.over('#f6f0e2', dm * 0.95)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_shawnee():
    cv = Canvas(8204)
    rng = cv.rng
    bg(cv, '#7aa8d4', '#f6e8c4', 0.0, 0.62)
    for (x, y, r, c) in ((0.40, 0.36, 0.13, '#d89a3a'), (0.62, 0.30, 0.16, '#e0a830'), (0.86, 0.32, 0.18, '#b8482a'),
                         (1.10, 0.38, 0.18, '#c87a2a'), (0.20, 0.44, 0.12, '#c8602a'), (-0.12, 0.42, 0.18, '#c8602a')):
        shp(cv, rect(x - 0.015, y, x + 0.015, 0.66), '#4a3424', bv=0.004, sh=0.15, ol=0.4)
        crown = ells([(x, y, r, r * 0.8), (x - r * 0.6, y + r * 0.35, r * 0.6, r * 0.5), (x + r * 0.6, y + r * 0.3, r * 0.6, r * 0.5)])
        shp(cv, crown, c, bv=0.04, sh=0.2, ol=0.45, gloss=0.15)
        fur(cv, rng, crown, 50, 0.025, 60, lighten(c, 0.25), w=0.006, jitter=80, k=0.5, box=(x - r * 1.3, y - r, x + r * 1.3, y + r))
    ground(cv, 0.66, '#b0843a', '#6a4a22', rough=0.35)
    leaves = [(XMIN + (XMAX - XMIN) * rng.random(), 0.68 + 0.3 * rng.random(), 0.014, 0.007) for _ in range(70)]
    cv.over('#e0a038', ells(leaves) * 0.6)
    # the council house: a long frame of poles covered with bark slabs
    bark = '#7a5636'
    roof = poly([(0.11, 0.53), (0.22, 0.34), (0.78, 0.34), (0.89, 0.53)])
    walls = rect(0.15, 0.50, 0.85, 0.79)
    shp(cv, walls, bark, bv=0.012, sh=0.4, ol=0.6)
    slabs = lines([[(0.15 + 0.05 * i, 0.50), (0.15 + 0.05 * i, 0.79)] for i in range(1, 14)], 0.004)
    cv.mul(slabs * walls, 0.4)
    shp(cv, roof, '#6a4a30', bv=0.015, sh=0.35, ol=0.6, gloss=0.15)
    rows = lines([[(0.13 + 0.02 * k, 0.53 - 0.04 * k), (0.87 - 0.02 * k, 0.53 - 0.04 * k)] for k in range(1, 5)], 0.004)
    cv.mul(rows * roof, 0.45)
    cv.add('#c8a070', lines([[(0.20 + 0.06 * i, 0.36), (0.18 + 0.06 * i, 0.52)] for i in range(11)], 0.003) * roof * 0.3)
    poles = lines([[(0.15, 0.80), (0.15, 0.48)], [(0.85, 0.80), (0.85, 0.48)], [(0.22, 0.345), (0.20, 0.30)], [(0.78, 0.345), (0.80, 0.30)]], 0.012)
    shp(cv, poles, '#5a3a22', bv=0.003, sh=0.2, ol=0.5)
    shp(cv, rrect(0.45, 0.60, 0.55, 0.80, 0.01), '#1e140c', bv=0.004, sh=0, ol=0.5)
    puffs(cv, [(0.50, 0.30, 0.03), (0.52, 0.25, 0.035), (0.55, 0.20, 0.04)], '#e8e4dc', 0.5)
    # a belt of white and purple shell beads across the foreground
    belt = rot(rrect(0.10, 0.815, 0.90, 0.895, 0.008), 2.0, 0.5, 0.855)
    shp(cv, belt, '#4a2458', bv=0.01, sh=0.45, ol=0.65, gloss=0.2)
    pat = Z()
    for i in range(5):
        cxk = 0.18 + 0.16 * i
        pat = union(pat, poly([(cxk - 0.05, 0.855), (cxk, 0.825), (cxk + 0.05, 0.855), (cxk, 0.885)]))
        pat = sub(pat, poly([(cxk - 0.025, 0.855), (cxk, 0.84), (cxk + 0.025, 0.855), (cxk, 0.87)]))
    pat = union(pat, rect(0.10, 0.818, 0.90, 0.826), rect(0.10, 0.884, 0.90, 0.892))
    cv.over('#f4f0e8', rot(pat, 2.0, 0.5, 0.855) * belt * 0.95)
    cv.mul(rot(lines([[(0.10 + 0.012 * i, 0.815), (0.10 + 0.012 * i, 0.895)] for i in range(67)], 0.002), 2.0, 0.5, 0.855) * belt, 0.2)
    fringe = lines([[(0.10, 0.83 + 0.012 * k), (0.06, 0.84 + 0.02 * k)] for k in range(6)] +
                   [[(0.90, 0.81 + 0.012 * k), (0.94, 0.82 + 0.02 * k)] for k in range(6)], 0.005)
    shp(cv, fringe, '#c8b090', bv=0.002, sh=0.2, ol=0.4)
    return fin(cv, 'gold', 'gold')


def arbor(cv, rng, pts_roof, posts, interior=None, roofc='#7a6a3a', postc='#4a3020'):
    if interior is not None:
        cv.over('#1a120c', poly(interior) * 0.85)
    shp(cv, lines(posts, 0.012), postc, bv=0.003, sh=0.25, ol=0.55)
    rm = poly(pts_roof)
    shp(cv, rm, roofc, bv=0.012, sh=0.35, ol=0.6)
    xs = [p[0] for p in pts_roof]
    ys = [p[1] for p in pts_roof]
    fur(cv, rng, rm, 50, 0.025, 95, darken(roofc, 0.35), w=0.005, jitter=25, k=0.6, box=(min(xs), min(ys), max(xs), max(ys)))
    fur(cv, rng, rm, 25, 0.02, 95, lighten(roofc, 0.3), w=0.004, jitter=25, k=0.5, box=(min(xs), min(ys), max(xs), max(ys)))
    return rm


@scene
def hz_culture_muscogee():
    cv = Canvas(8205)
    rng = cv.rng
    bg(cv, '#1c2858', '#f0925a', 0.0, 0.52)
    sun_glow(cv, 0.72, 0.52, 0.5, '#ffb070', 0.45)
    ridge(cv, [(XMIN, 0.50), (0.5, 0.49), (XMAX, 0.50)], '#2e4a26', '#24381e')
    stalks = []
    for i in range(70):
        x = XMIN + (XMAX - XMIN) * i / 69 + (rng.random() - 0.5) * 0.01
        stalks.append([(x, 0.56), (x + 0.005, 0.45 - 0.03 * rng.random())])
    cv.over('#3a6a2a', lines(stalks, 0.008))
    leaves = [[(x0[0][0], 0.50 - 0.02 * rng.random()), (x0[0][0] + (rng.random() - 0.5) * 0.06, 0.47)] for x0 in stalks]
    cv.over('#5a8a3a', lines(leaves, 0.006) * 0.8)
    # the ball-game pole beyond the square, with its effigy on top
    shp(cv, line([(0.74, 0.58), (0.74, 0.13)], 0.014), '#5a3a22', bv=0.003, sh=0.2, ol=0.55)
    shp(cv, poly([(0.70, 0.12), (0.74, 0.095), (0.78, 0.12), (0.74, 0.14)]), '#d8c8a8', bv=0.006, sh=0.2, ol=0.55)
    # the square ground, lit by the fire
    sq = poly([(XMIN - 0.1, 1.05), (0.12, 0.58), (0.88, 0.58), (XMAX + 0.1, 1.05)])
    cv.over(rgrad(0.5, 0.78, 0.55, '#c8784a', '#5a3424'), sq)
    arbor(cv, rng, [(0.28, 0.50), (0.72, 0.50), (0.75, 0.56), (0.25, 0.56)],
          [[(0.29, 0.56), (0.29, 0.66)], [(0.43, 0.56), (0.43, 0.66)], [(0.57, 0.56), (0.57, 0.66)], [(0.71, 0.56), (0.71, 0.66)]],
          interior=[(0.28, 0.555), (0.72, 0.555), (0.72, 0.665), (0.28, 0.665)])
    arbor(cv, rng, [(0.06, 0.60), (0.24, 0.55), (0.28, 0.62), (0.08, 0.70)],
          [[(0.09, 0.69), (0.09, 0.84)], [(0.18, 0.66), (0.18, 0.78)], [(0.26, 0.62), (0.26, 0.73)]],
          interior=[(0.08, 0.69), (0.27, 0.615), (0.27, 0.73), (0.08, 0.85)])
    arbor(cv, rng, [(0.94, 0.60), (0.76, 0.55), (0.72, 0.62), (0.92, 0.70)],
          [[(0.91, 0.69), (0.91, 0.84)], [(0.82, 0.66), (0.82, 0.78)], [(0.74, 0.62), (0.74, 0.73)]],
          interior=[(0.92, 0.69), (0.73, 0.615), (0.73, 0.73), (0.92, 0.85)])
    cv.add('#ffb050', ell(0.5, 0.77, 0.30, 0.14, soft=10) * 0.5)
    for (x, y) in ((0.46, 0.79), (0.54, 0.79), (0.50, 0.81)):
        shp(cv, line([(x - 0.03, y), (x + 0.03, y - 0.008)], 0.012), '#3a2414', bv=0.003, sh=0.2, ol=0.5)
    K.flame(cv, 0.50, 0.80, 0.13)
    puffs(cv, [(0.52, 0.62, 0.03), (0.55, 0.56, 0.035)], '#c8b8b0', 0.35)
    arbor(cv, rng, [(0.22, 0.88), (0.78, 0.88), (0.84, 0.97), (0.16, 0.97)],
          [[(0.24, 0.96), (0.24, 1.05)], [(0.76, 0.96), (0.76, 1.05)]])
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_tlingit():
    cv = Canvas(8206)
    rng = cv.rng
    bg(cv, '#8496a0', '#d6dede', 0.0, 0.62)
    ridge(cv, [(XMIN, 0.42), (0.1, 0.30), (0.4, 0.36), (0.7, 0.27), (XMAX, 0.33)], '#5e7272', '#4c6060')
    mist(cv, 0.42, 0.08, '#dfe6e6', 0.6)
    for i in range(16):
        x = XMIN + (XMAX - XMIN) * (i + 0.5) / 16 + (rng.random() - 0.5) * 0.04
        spruce(cv, x, 0.63, 0.20 + 0.10 * rng.random(), col='#2a4440', k=0.6)
    mist(cv, 0.60, 0.05, '#e6ecec', 0.5)
    ground(cv, 0.62, '#5a6a50', '#3a4a36', rough=0.3)
    water = band(0.82, 1.1, 1.0)
    cv.over(vgrad('#8a9aa0', '#4a5a62', 0.82, 1.0), water)
    cv.add('#ffffff', water * np.clip((np.sin(YN * 140 + noise(rng, 10, 2) * 5) - 0.8) * 4, 0, 1) * 0.25)
    # the clan house: cedar planks, a low gable, the Raven crest painted on the front
    cedar = '#8e5232'
    walls = rect(0.13, 0.46, 0.73, 0.81)
    shp(cv, walls, cedar, bv=0.012, sh=0.4, ol=0.6)
    cv.mul(lines([[(0.13 + 0.04 * i, 0.46), (0.13 + 0.04 * i, 0.81)] for i in range(1, 15)], 0.003) * walls, 0.35)
    roof = poly([(0.10, 0.47), (0.43, 0.34), (0.76, 0.47), (0.76, 0.49), (0.10, 0.49)])
    shp(cv, roof, '#4a3a30', bv=0.01, sh=0.35, ol=0.6)
    blk, red = '#16120e', '#b8261e'
    fl = Z()
    for sx in (-1, 1):
        ox = 0.43 + sx * 0.10
        eyeo = rot(rrect(ox - 0.055, 0.535, ox + 0.055, 0.60, 0.03), -sx * 8, ox, 0.567)
        inner = rot(rrect(ox - 0.035, 0.548, ox + 0.035, 0.587, 0.02), -sx * 8, ox, 0.567)
        fl = union(fl, sub(eyeo, inner), ell(ox, 0.567, 0.016, 0.012))
        uform = sub(rrect(ox + sx * 0.10 - 0.035, 0.53, ox + sx * 0.10 + 0.035, 0.68, 0.03),
                    rrect(ox + sx * 0.10 - 0.018, 0.53, ox + sx * 0.10 + 0.018, 0.66, 0.02))
        cv.over(red, uform * walls * 0.95)
        cv.over(red, ell(ox, 0.567, 0.035, 0.02) * sub(Z() + 1, union(sub(eyeo, inner), ell(ox, 0.567, 0.016, 0.012))) * inner * 0.6)
    beak = poly([(0.41, 0.52), (0.45, 0.52), (0.465, 0.62), (0.43, 0.68), (0.395, 0.62)])
    fl = union(fl, sub(rrect(0.25, 0.505, 0.61, 0.70, 0.05), rrect(0.265, 0.52, 0.595, 0.685, 0.04)), beak)
    cv.over(blk, fl * walls * 0.95)
    cv.over(red, poly([(0.415, 0.60), (0.445, 0.60), (0.43, 0.66)]) * 0.9)
    shp(cv, ell(0.43, 0.755, 0.045, 0.05), '#140e0a', bv=0.006, sh=0, ol=0.5)
    # the carved pole beside the house
    px = 0.845
    shp(cv, rect(px - 0.045, 0.16, px + 0.045, 0.84), cedar, bv=0.02, sh=0.45, ol=0.6, gloss=0.2)
    for (y, kind) in ((0.25, 'raven'), (0.43, 'face'), (0.62, 'face')):
        for sx in (-1, 1):
            cv.over(blk, rrect(px + sx * 0.022 - 0.016, y - 0.012, px + sx * 0.022 + 0.016, y + 0.012, 0.01) * 0.95)
            cv.over('#e8dcc8', ell(px + sx * 0.022, y, 0.006, 0.006))
        cv.over(red, rrect(px - 0.03, y + 0.05, px + 0.03, y + 0.075, 0.01) * 0.9)
        cv.over('#2a7a78', rect(px - 0.045, y + 0.09, px + 0.045, y + 0.10) * 0.8)
    shp(cv, poly([(px + 0.04, 0.23), (px + 0.10, 0.27), (px + 0.04, 0.30)]), blk, bv=0.006, sh=0.3, ol=0.55)
    shp(cv, poly([(px - 0.05, 0.16), (px - 0.03, 0.12), (px + 0.03, 0.12), (px + 0.05, 0.16)]), blk, bv=0.006, sh=0.2, ol=0.55)
    return fin(cv, 'gold', 'gold')


def antler_palm(base_pt, tip_pt, width, n_tines=5, tine=0.04, up=(0.0, -1.0)):
    """Points of a palmate antler: a broad plate from base to tip with tines along the upper edge."""
    (bx, by), (tx, ty) = base_pt, tip_pt
    L = math.hypot(tx - bx, ty - by)
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    if nx * up[0] + ny * up[1] < 0:
        nx, ny = -nx, -ny
    lower = [(bx + ux * L * t - nx * width * 0.25 * math.sin(math.pi * t), by + uy * L * t - ny * width * 0.25 * math.sin(math.pi * t))
             for t in np.linspace(0, 1, 6)]
    upper = []
    for i in range(n_tines * 2 + 1):
        t = 1.0 - i / (n_tines * 2.0)
        wv = width * (0.35 + 0.65 * math.sin(math.pi * min(1.0, t * 1.1)))
        extra = tine if i % 2 == 0 and 0 < i < n_tines * 2 else 0.0
        upper.append((bx + ux * L * t + nx * (wv * 0.6 + extra), by + uy * L * t + ny * (wv * 0.6 + extra)))
    return lower + upper


@scene
def hz_culture_mikmaq():
    cv = Canvas(8207)
    rng = cv.rng
    bg(cv, '#7a96b0', '#dce4e8', 0.0, 0.56, clouds=0.4, cl='#eef2f4')
    K.sea(cv, '#4e5e6c', 0.52, waves=0.4)
    land = ridge(cv, [(XMIN, 0.50), (0.0, 0.47), (0.25, 0.50), (0.45, 0.56), (0.55, 0.62), (XMAX, 0.70)], '#4a5a44', '#3a4a36')
    for (x, b, s_) in ((0.36, 0.56, 0.22), (0.44, 0.58, 0.18), (0.02, 0.50, 0.24), (-0.10, 0.50, 0.26), (0.52, 0.62, 0.15)):
        spruce(cv, x, b, s_, col='#22403a')
    shore = ridge(cv, [(XMIN, 0.78), (0.3, 0.76), (0.6, 0.80), (XMAX, 0.84)], '#8a8a84', '#5a5a56', bv=0.01, ol=0.3)
    stones(cv, rng, [(0.08, 0.90, 0.07), (0.25, 0.94, 0.06), (0.62, 0.93, 0.07), (0.82, 0.95, 0.06), (0.44, 0.97, 0.05),
                     (0.95, 0.88, 0.05)], '#8e8c86')
    # the birchbark wigwam
    birch = '#ece6d6'
    poles = lines([[(0.26, 0.30), (0.36, 0.20)], [(0.44, 0.31), (0.33, 0.19)], [(0.35, 0.32), (0.35, 0.18)]], 0.01)
    shp(cv, poles, '#5a4030', bv=0.003, sh=0.2, ol=0.5)
    wig = poly(cr([(0.15, 0.79), (0.22, 0.58), (0.30, 0.40), (0.35, 0.30), (0.40, 0.40), (0.48, 0.58), (0.55, 0.79)], 6, closed=False))
    shp(cv, wig, vgrad(birch, '#c8c0ae', 0.3, 0.8), bv=0.03, sh=0.45, ol=0.65, gloss=0.2, grad=0)
    seams = lines([[(0.17, 0.72), (0.53, 0.72)], [(0.20, 0.63), (0.50, 0.63)], [(0.24, 0.54), (0.46, 0.54)], [(0.28, 0.45), (0.42, 0.45)],
                   [(0.31, 0.38), (0.39, 0.38)]], 0.008)
    cv.over('#5a4a3a', seams * wig * 0.75)
    cv.over('#7a6a5a', lines([[(0.35, 0.30), (0.22, 0.79)], [(0.35, 0.30), (0.48, 0.79)], [(0.35, 0.30), (0.30, 0.79)]], 0.004) * wig * 0.5)
    marks = [(0.18 + 0.36 * rng.random(), 0.42 + 0.35 * rng.random(), 0.012, 0.003) for _ in range(30)]
    cv.over('#3a3028', ells(marks) * wig * 0.5)
    door = poly([(0.32, 0.79), (0.33, 0.66), (0.37, 0.66), (0.39, 0.79)])
    shp(cv, door, '#2a1e16', bv=0.004, sh=0, ol=0.5)
    # the canoe drawn up on the rocks
    canoe = poly(cr([(0.50, 0.71), (0.54, 0.77), (0.62, 0.80), (0.82, 0.80), (0.91, 0.76), (0.94, 0.70), (0.90, 0.735), (0.82, 0.755),
                     (0.62, 0.755), (0.54, 0.74)], 4))
    shp(cv, canoe, vgrad('#f2ece0', '#c8bea8', 0.70, 0.80), bv=0.015, sh=0.45, ol=0.65, gloss=0.3, grad=0)
    cv.over('#3a2a1e', lines([[(0.60 + 0.06 * i, 0.755), (0.605 + 0.06 * i, 0.80)] for i in range(5)], 0.005) * canoe * 0.7)
    cv.over('#5a3a24', curve([(0.51, 0.715), (0.54, 0.742), (0.62, 0.757), (0.82, 0.757), (0.90, 0.737), (0.935, 0.705)], 0.008) * 0.9)
    shp(cv, line([(0.58, 0.83), (0.80, 0.72)], 0.01), '#8a6a44', bv=0.003, sh=0.25, ol=0.5)
    shp(cv, ell(0.565, 0.84, 0.03, 0.014), '#8a6a44', bv=0.005, sh=0.2, ol=0.5)
    # a moose antler resting on the stones
    am = poly(antler_palm((0.30, 0.89), (0.12, 0.84), 0.07, n_tines=4, tine=0.03))
    shp(cv, am, '#d8c8a6', bv=0.012, sh=0.4, ol=0.6, gloss=0.35)
    shp(cv, limb([(0.36, 0.905), (0.30, 0.89)], [0.03, 0.026]), '#b8a080', bv=0.006, sh=0.2, ol=0.6)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_tiwanaku():
    cv = Canvas(8208)
    rng = cv.rng
    bg(cv, '#1a48a8', '#a8d0ee', 0.0, 0.76)
    K.mountains(cv, 0.76, '#8a9ab8', n=4, height=0.12, snow=True)
    ground(cv, 0.76, '#d8b85a', '#a07a30', rough=0.3, haze='#c8e0f0', hz=0.4)
    grass(cv, rng, XMIN, XMAX, 0.80, 1.0, 160, 0.05, '#e8c860', w=0.006, k=0.8)
    stone = '#8e908a'
    gate = rect(0.16, 0.29, 0.84, 0.87)
    door = rect(0.415, 0.56, 0.585, 0.88)
    gm = sub(gate, door)
    cv.mul(ell(0.52, 0.875, 0.40, 0.03, soft=3), 0.45)
    shp(cv, gm, vgrad('#a8aaa2', '#727468', 0.29, 0.87), bv=0.02, sh=0.45, ol=0.65, gloss=0.2, grad=0)
    cv.mul(np.clip((noise(rng, 24, 2) - 0.5) * 2, 0, 1) * gm, 0.18)
    cv.over('#141412', door * 0.95)
    cv.mul(rect(0.415, 0.56, 0.45, 0.88) * 0, 0)
    # frieze: the staff-holding figure above the doorway, rows of small winged figures to both sides
    relief = '#a2a49a'
    fig_m = Z()
    rays_ = Z()
    for k in range(9):
        a = math.radians(-160 + 140 * k / 8.0)
        rays_ = union(rays_, line([(0.5 + 0.045 * math.cos(a), 0.37 + 0.045 * math.sin(a)), (0.5 + 0.065 * math.cos(a), 0.37 + 0.065 * math.sin(a))], 0.008))
    fig_m = union(rays_, rrect(0.465, 0.335, 0.535, 0.405, 0.01), rect(0.475, 0.405, 0.525, 0.49), rect(0.455, 0.42, 0.545, 0.445))
    staffs = union(rect(0.435, 0.36, 0.447, 0.49), rect(0.553, 0.36, 0.565, 0.49))
    shp(cv, union(fig_m, staffs), relief, bv=0.006, sh=0.3, ol=0.5, gloss=0.2)
    cv.over('#4a4a44', ells([(0.485, 0.365, 0.006, 0.006), (0.515, 0.365, 0.006, 0.006)]) * 0.9)
    cv.over('#4a4a44', rect(0.48, 0.385, 0.52, 0.39) * 0.8)
    cells = []
    for row in range(3):
        y = 0.315 + row * 0.058
        for i in range(4):
            for sx in (-1, 1):
                x = 0.5 + sx * (0.10 + 0.075 * i)
                cells.append((x, y))
    sm_ = Z()
    for (x, y) in cells:
        sm_ = union(sm_, rrect(x - 0.026, y + 0.004, x + 0.026, y + 0.05, 0.006))
    shp(cv, sm_, relief, bv=0.005, sh=0.25, ol=0.45, gloss=0.2)
    det_ = Z()
    for (x, y) in cells:
        det_ = union(det_, ell(x, y + 0.017, 0.008, 0.008), rect(x - 0.003, y + 0.026, x + 0.003, y + 0.046),
                     line([(x - 0.018, y + 0.03), (x - 0.006, y + 0.022)], 0.004), line([(x + 0.006, y + 0.022), (x + 0.018, y + 0.012)], 0.004))
    cv.over('#5a5a52', det_ * 0.85)
    fret = Z()
    for i in range(16):
        x = 0.19 + 0.04 * i
        fret = union(fret, lines([[(x, 0.52), (x, 0.505), (x + 0.02, 0.505), (x + 0.02, 0.535), (x + 0.04, 0.535), (x + 0.04, 0.52)]], 0.006))
    cv.over('#5a5a52', fret * 0.85)
    for x0 in (0.22, 0.66):
        cv.shape(rect(x0, 0.60, x0 + 0.12, 0.76), stone, bevel=0.012, depth=-0.9, gloss=0, shadow=0, outline=0.4, ow=0.007, grad=0)
        cv.shape(rect(x0 + 0.03, 0.635, x0 + 0.09, 0.725), darken(stone, 0.1), bevel=0.008, depth=-0.9, gloss=0, shadow=0,
                 outline=0.3, ow=0.006, grad=0)
    rimlight(cv, gm, '#ffffff', 0.006, 0.008, 0.35)
    return fin(cv, 'gold', 'gold')


def spiral_pts(cx, cy, r0, r1, turns, a0=0.0, n=60, sq=1.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = a0 + turns * 2 * math.pi * t
        r = r0 + (r1 - r0) * t
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * sq))
    return pts


@scene
def hz_culture_marajoara():
    cv = Canvas(8209)
    rng = cv.rng
    bg(cv, '#6aa6d0', '#eef2dc', 0.0, 0.60, clouds=0.3)
    water = band(0.58, 1.1, 1.0)
    cv.over(vgrad('#7ab0a0', '#3a7a70', 0.58, 1.0), water)
    cv.add('#ffffff', water * np.clip((np.sin(YN * 150 + noise(rng, 9, 2) * 6) - 0.8) * 4, 0, 1) * 0.25)
    for (x, y, r) in ((0.05, 0.62, 0.10), (0.92, 0.64, 0.12), (0.18, 0.70, 0.07), (1.12, 0.66, 0.1), (-0.15, 0.68, 0.08)):
        isl = ell(x, y, r, r * 0.12)
        cv.over('#5a8a3a', isl)
        grass(cv, rng, x - r, x + r, y - 0.005, y + 0.005, 30, 0.04, '#6a9a3a', w=0.005, k=0.9)
    mound = blob([(0.06, 0.95), (0.18, 0.80), (0.36, 0.73), (0.64, 0.73), (0.82, 0.80), (0.94, 0.95), (0.5, 1.05)])
    shp(cv, mound, vgrad('#7aa84a', '#4a7a2a', 0.72, 0.95), bv=0.03, sh=0.35, ol=0.5, grad=0)
    grass(cv, rng, 0.08, 0.92, 0.74, 0.96, 120, 0.035, '#3a6a24', w=0.005, k=0.7)
    # the urn: kaolin white, a modelled face on the neck, red and black spirals on the body
    urn = blob([(0.37, 0.25), (0.355, 0.29), (0.38, 0.35), (0.31, 0.44), (0.255, 0.56), (0.28, 0.68), (0.37, 0.77), (0.50, 0.80),
                (0.63, 0.77), (0.72, 0.68), (0.745, 0.56), (0.69, 0.44), (0.62, 0.35), (0.645, 0.29), (0.63, 0.25)])
    cv.mul(ell(0.52, 0.80, 0.25, 0.025, soft=3), 0.4)
    shp(cv, urn, hgrad('#fbf6ea', '#c8bea8', 0.30, 0.74), bv=0.05, sh=0.45, ol=0.65, gloss=0.25, grad=0)
    shp(cv, ell(0.50, 0.255, 0.13, 0.022), '#3a2418', bv=0.004, sh=0, ol=0.5)
    red, blk = '#b8321e', '#1a1210'
    deco = Z()
    for (cx_, cy_, sgn, col) in ((0.37, 0.58, 1, red), (0.63, 0.58, -1, red), (0.50, 0.67, 1, blk)):
        sp = spiral_pts(cx_, cy_, 0.008, 0.07, 1.6, a0=0.0 if sgn > 0 else math.pi, sq=0.8)
        m = line(sp, 0.012) * urn
        cv.over(col, m * 0.95)
        deco = union(deco, m)
    bands_ = lines([[(0.30, 0.47), (0.70, 0.47)], [(0.27, 0.75), (0.73, 0.75)]], 0.012) * urn
    cv.over(blk, bands_ * 0.9)
    cv.over(red, lines([[(0.31, 0.495), (0.69, 0.495)], [(0.30, 0.725), (0.70, 0.725)]], 0.008) * urn * 0.9)
    stepm = lines([[(0.30 + 0.05 * i, 0.535), (0.30 + 0.05 * i, 0.515), (0.325 + 0.05 * i, 0.515), (0.325 + 0.05 * i, 0.535)] for i in range(8)], 0.006)
    cv.over(blk, stepm * urn * 0.8)
    face = union(rect(0.42, 0.335, 0.58, 0.352), rect(0.492, 0.34, 0.508, 0.42), ell(0.5, 0.425, 0.022, 0.012))
    shp(cv, face, '#f8f2e4', bv=0.006, sh=0.3, ol=0.55, gloss=0.3)
    for ex in (0.455, 0.545):
        cv.over(blk, ell(ex, 0.375, 0.022, 0.009))
        cv.over('#f8f2e4', ell(ex, 0.375, 0.008, 0.004))
    cv.over(red, rect(0.475, 0.445, 0.525, 0.452) * 0.9)
    cv.over(red, lines([[(0.40, 0.31), (0.60, 0.31)]], 0.006) * urn * 0.8)
    for sx in (-1, 1):
        arm = limb([(0.5 + sx * 0.17, 0.46), (0.5 + sx * 0.15, 0.52), (0.5 + sx * 0.08, 0.53)], 0.022)
        shp(cv, arm, '#f4eee0', bv=0.006, sh=0.25, ol=0.55)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_paracas():
    cv = Canvas(8210)
    rng = cv.rng
    cv.fill(vgrad('#efe2c0', '#cdb68c', 0.0, 1.0))
    n = noise(rng, 7, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    rip = np.sin((XN * 0.4 + YN) * 70 + n * 6)
    cv.mul(np.clip((rip - 0.6) * 3, 0, 1) * 0.35, 0.4)
    # the mantle lies with its corner at the lower left; local (u, v) -> screen, turned 9 degrees
    cx0, cy0 = 0.17, 0.80
    ang = math.radians(-11.0)
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda u, v: (cx0 + u * ca + v * sa, cy0 - u * sa + v * ca)
    Q = lambda u0, v0, u1, v1: poly([T(u0, v0), T(u1, v0), T(u1, v1), T(u0, v1)])
    cloth = Q(0.0, -1.2, 1.3, 0.0)
    cv.mul(blur(shift(cloth, 0.012, 0.018), 0.012), 0.45)
    shp(cv, cloth, '#1e2a6a', bv=0.006, sh=0, ol=0.65, gloss=0.05, grad=0)
    cv.img = np.clip(cv.img * (1 - 0.12 * (cloth * np.clip(noise(rng, 30, 2) - 0.3, 0, 1))[..., None]), 0, 1)
    border = sub(cloth, Q(0.07, -1.3, 1.4, -0.07))
    cv.over('#b8261e', border * 0.95)
    cv.over('#e0b030', sub(Q(0.035, -1.3, 1.4, -0.035), Q(0.05, -1.3, 1.4, -0.05)) * cloth * 0.95)
    cv.over('#e0b030', ells([T(0.035 + 0.06 * i, -0.017) + (0.007, 0.007) for i in range(22)]) * border * 0.8)
    pal = [('#c8302a', '#e8b838', '#3a9a5a'), ('#e8b838', '#3a9a5a', '#c8302a'), ('#3a9a5a', '#c8302a', '#e8b838')]
    for row in range(4):
        for col in range(4):
            u = 0.17 + 0.19 * col
            v = -0.16 - 0.19 * row
            c1, c2, c3 = pal[(row + col) % 3]
            body = poly([T(u - 0.055, v - 0.02), T(u + 0.04, v - 0.035), T(u + 0.05, v + 0.0), T(u - 0.05, v + 0.015)])
            head = ell(*T(u + 0.07, v - 0.03), 0.025, 0.025)
            streamer = limb([T(u + 0.07, v - 0.05), T(u + 0.03, v - 0.085), T(u - 0.04, v - 0.07)], [0.014, 0.012, 0.008])
            legs_ = lines([[T(u - 0.04, v + 0.005), T(u - 0.07, v + 0.04), T(u - 0.04, v + 0.065)],
                           [T(u + 0.0, v + 0.0), T(u - 0.01, v + 0.05)]], 0.011)
            arm_ = lines([[T(u + 0.03, v - 0.01), T(u + 0.08, v + 0.03)]], 0.01)
            fan = ell(*T(u + 0.09, v + 0.045), 0.017, 0.017)
            shp(cv, union(streamer), c3, bv=0.003, sh=0.15, ol=0.4, ow=0.006)
            shp(cv, union(body, legs_, arm_), c1, bv=0.004, sh=0.15, ol=0.45, ow=0.006)
            shp(cv, union(head, fan), c2, bv=0.004, sh=0.1, ol=0.45, ow=0.006)
            cv.over('#141a3a', ell(*T(u + 0.075, v - 0.032), 0.006, 0.006))
    cv.add('#ffffff', cloth * np.clip((np.sin((XN - YN) * 260) - 0.7) * 3, 0, 1) * 0.04)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_igbo():
    cv = Canvas(8211)
    rng = cv.rng
    K.interior(cv, '#3a160c', '#9a4a2c', cx=0.5, cy=0.40)
    ground(cv, 0.80, '#8a3a1e', '#4a1a0c', rough=0.3)
    # dark wooden stand
    wood = '#3a2416'
    legs_ = lines([[(0.33, 0.78), (0.29, 0.92)], [(0.67, 0.78), (0.71, 0.92)], [(0.50, 0.79), (0.50, 0.93)]], 0.03)
    shp(cv, legs_, wood, bv=0.008, sh=0.4, ol=0.6, gloss=0.3)
    top = ell(0.5, 0.775, 0.22, 0.045)
    shp(cv, top, '#4a2e1c', bv=0.015, sh=0.4, ol=0.6, gloss=0.35)
    # the gourd-shaped bronze vessel
    vm = blob([(0.44, 0.18), (0.56, 0.18), (0.57, 0.24), (0.62, 0.30), (0.645, 0.38), (0.61, 0.44), (0.69, 0.50), (0.73, 0.60),
               (0.70, 0.70), (0.60, 0.765), (0.40, 0.765), (0.30, 0.70), (0.27, 0.60), (0.31, 0.50), (0.39, 0.44), (0.355, 0.38),
               (0.38, 0.30), (0.43, 0.24)])
    bronze = hgrad('#d8b860', '#5a4a24', 0.28, 0.74)
    shp(cv, vm, bronze, bv=0.05, sh=0.5, ol=0.65, gloss=0.6, grad=0)
    cv.over('#4a7a5a', vm * np.clip((noise(rng, 16, 3) - 0.55) * 3, 0, 1) * 0.5)
    shp(cv, ell(0.5, 0.185, 0.06, 0.016), '#2a2010', bv=0.004, sh=0, ol=0.5)
    cv.over('#e8c870', ring(0.5, 0.185, 0.06, 0.016, 0.008) * 0.9)
    # granulation: rows of raised bosses, and coiled ridges
    gr = []
    for j, y in enumerate(np.arange(0.27, 0.76, 0.024)):
        for i in range(-12, 13):
            x = 0.5 + i * 0.022 + (0.011 if j % 2 else 0.0)
            if sample(vm, x, y) > 0.7 and not (0.42 < y < 0.46):
                gr.append((x, y, 0.0065, 0.0065))
    gm = ells(gr, soft=0.5)
    cv.mul(blur(shift(gm, 0.003, 0.004), 0.002) * vm, 0.5)
    cv.add('#fff0b0', gm * 0.45)
    coils = Z()
    for (cx_, cy_, r) in ((0.40, 0.60, 0.05), (0.60, 0.60, 0.05), (0.50, 0.33, 0.04)):
        sp = spiral_pts(cx_, cy_, 0.005, r, 2.2, sq=0.9)
        coils = union(coils, line(sp, 0.009))
    cv.mul(blur(shift(coils, 0.003, 0.004), 0.002) * vm, 0.5)
    cv.over('#f0d070', coils * vm * 0.9)
    rope = Z()
    for i in range(14):
        x = 0.38 + 0.018 * i
        rope = union(rope, line([(x, 0.425), (x + 0.012, 0.455)], 0.007))
    cv.over('#f0d070', rope * 0.85)
    cv.mul(lines([[(0.37, 0.423), (0.63, 0.423)], [(0.37, 0.457), (0.63, 0.457)]], 0.005), 0.5)
    rimlight(cv, vm, '#fff4c0', 0.007, 0.008, 0.5)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_kuba():
    cv = Canvas(8212)
    rng = cv.rng
    K.interior(cv, '#2a1a10', '#7a5434', cx=0.45, cy=0.42)
    ground(cv, 0.84, '#5a3a22', '#2a1a10', rough=0.25)
    # the raffia cloth square, slightly turned
    cxc, cyc = 0.36, 0.53
    T = lambda u, v: (cxc + u * math.cos(math.radians(-6)) - v * math.sin(math.radians(-6)),
                      cyc + u * math.sin(math.radians(-6)) + v * math.cos(math.radians(-6)))
    sq = poly([T(-0.24, -0.25), T(0.24, -0.25), T(0.24, 0.25), T(-0.24, 0.25)])
    cv.mul(blur(shift(sq, 0.012, 0.018), 0.012), 0.5)
    shp(cv, sq, '#d8c49a', bv=0.008, sh=0, ol=0.65, gloss=0.05, grad=0)
    cv.img = np.clip(cv.img * (1 - 0.15 * sq[..., None] * noise(rng, 40, 2)[..., None]), 0, 1)
    pat = Z()
    rust = Z()
    for i in range(-2, 3):
        for j in range(-2, 3):
            u, v = i * 0.095, j * 0.095
            diam = poly([T(u, v - 0.045), T(u + 0.045, v), T(u, v + 0.045), T(u - 0.045, v)])
            inner = poly([T(u, v - 0.025), T(u + 0.025, v), T(u, v + 0.025), T(u - 0.025, v)])
            pat = union(pat, sub(diam, inner))
            if (i + j) % 2 == 0:
                rust = union(rust, poly([T(u, v - 0.014), T(u + 0.014, v), T(u, v + 0.014), T(u - 0.014, v)]))
    zig = lines([[T(-0.22 + 0.04 * k, -0.215 + (0.02 if k % 2 else 0)) for k in range(12)],
                 [T(-0.22 + 0.04 * k, 0.215 - (0.02 if k % 2 else 0)) for k in range(12)]], 0.008)
    cv.over('#241810', union(pat, zig) * sq * 0.92)
    cv.over('#a8401e', rust * sq * 0.95)
    edge = sub(sq, poly([T(-0.225, -0.235), T(0.225, -0.235), T(0.225, 0.235), T(-0.225, 0.235)]))
    cv.over('#3a2414', edge * 0.8)
    # the carved royal figure, seated cross-legged on its base, with the flat-crowned hat
    wood = '#4a2e1c'
    base_ = rect(0.58, 0.74, 0.90, 0.86)
    shp(cv, base_, '#3a2414', bv=0.012, sh=0.45, ol=0.65, gloss=0.3)
    cv.over('#6a4a2a', lines([[(0.60 + 0.04 * i, 0.76), (0.62 + 0.04 * i, 0.84)] for i in range(7)], 0.006) * base_ * 0.6)
    legs_ = blob([(0.60, 0.74), (0.66, 0.68), (0.74, 0.665), (0.82, 0.68), (0.88, 0.74), (0.74, 0.755)])
    torso = blob([(0.66, 0.68), (0.665, 0.56), (0.69, 0.46), (0.74, 0.44), (0.79, 0.46), (0.815, 0.56), (0.82, 0.68)])
    arms_ = limbs([([(0.675, 0.49), (0.65, 0.58), (0.68, 0.66)], 0.04), ([(0.805, 0.49), (0.83, 0.58), (0.80, 0.66)], 0.04)])
    headm = ell(0.74, 0.37, 0.07, 0.075)
    hat = poly([(0.665, 0.33), (0.67, 0.275), (0.81, 0.275), (0.815, 0.33)])
    visor = poly([(0.66, 0.285), (0.62, 0.26), (0.665, 0.25), (0.70, 0.278)])
    allm = union(legs_, torso, arms_, headm)
    shp(cv, allm, wood, bv=0.025, sh=0.45, ol=0.65, gloss=0.55)
    shp(cv, union(hat, visor), '#3a2214', bv=0.01, sh=0.25, ol=0.6, gloss=0.5)
    cv.over('#1a0e08', ells([(0.715, 0.37, 0.012, 0.006), (0.765, 0.37, 0.012, 0.006)]))
    cv.over('#1a0e08', rect(0.725, 0.41, 0.755, 0.415))
    cv.over('#c8a060', lines([[(0.67, 0.30), (0.81, 0.30)]], 0.006) * hat * 0.8)
    board = rrect(0.67, 0.705, 0.81, 0.735, 0.008)
    shp(cv, board, '#6a4428', bv=0.006, sh=0.3, ol=0.6, gloss=0.3)
    cv.over('#2a1a10', ells([(0.69 + 0.02 * i, 0.72, 0.006, 0.006) for i in range(6)]))
    rimlight(cv, allm, '#ffd8a0', 0.006, 0.008, 0.4)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_buganda():
    cv = Canvas(8213)
    rng = cv.rng
    bg(cv, '#5a9ad8', '#eaf2f0', 0.0, 0.56, clouds=0.35)
    ridge(cv, [(XMIN, 0.55), (0.2, 0.51), (0.6, 0.54), (XMAX, 0.52)], '#7a98b0', '#8aa8b8')
    lake = band(0.55, 0.72, 1.0)
    cv.over(vgrad('#5aa8e8', '#2a70c0', 0.55, 0.72), lake)
    cv.add('#ffffff', lake * np.clip((np.sin(YN * 160 + noise(rng, 9, 2) * 5) - 0.75) * 3, 0, 1) * 0.35)
    sun_glow(cv, 0.80, 0.60, 0.25, '#ffffff', 0.4)
    ridge(cv, [(XMIN, 0.70), (0.4, 0.71), (0.7, 0.69), (XMAX, 0.70)], '#d8c08a', '#b8a070')
    canoe = poly([(0.66, 0.68), (0.70, 0.70), (0.94, 0.70), (0.98, 0.675), (0.94, 0.685), (0.70, 0.685)])
    shp(cv, canoe, '#4a2e1c', bv=0.004, sh=0.3, ol=0.55)
    ground(cv, 0.73, '#6aa03a', '#3a6a22', rough=0.3)
    for (x, b, s_) in ((0.04, 0.80, 0.30), (0.96, 0.82, 0.32), (0.20, 0.76, 0.18), (0.80, 0.77, 0.18)):
        banana(cv, x, b, s_, leaf='#5aa83a')
    # the thatched dome reaching to the ground, with its arched porch
    dome = blob([(0.17, 0.82), (0.19, 0.64), (0.26, 0.47), (0.38, 0.35), (0.50, 0.32), (0.62, 0.35), (0.74, 0.47), (0.81, 0.64),
                 (0.83, 0.82)], n=12)
    cv.mul(ell(0.5, 0.83, 0.36, 0.03, soft=3), 0.4)
    shp(cv, dome, vgrad('#e8c068', '#9a6c2c', 0.32, 0.82), bv=0.07, sh=0.45, ol=0.65, gloss=0.2, grad=0)
    strands = lines([[(0.5, 0.32), (0.5 + 0.34 * math.sin(a), 0.82)] for a in np.linspace(-1.2, 1.2, 25)], 0.004)
    cv.mul(strands * dome, 0.25)
    rings = lines([[(0.5 - r, 0.32 + r * 0.55), (0.5 + r, 0.32 + r * 0.55)] for r in (0.06, 0.10)], 0.006)
    cv.mul(rings * dome, 0.3)
    fur(cv, rng, dome, 120, 0.03, 90, '#7a5420', w=0.004, jitter=15, k=0.5, box=(0.17, 0.32, 0.83, 0.82))
    porch = blob([(0.39, 0.83), (0.40, 0.66), (0.50, 0.58), (0.60, 0.66), (0.61, 0.83)])
    shp(cv, porch, vgrad('#f0cc78', '#a87a34', 0.58, 0.83), bv=0.03, sh=0.4, ol=0.6, gloss=0.2, grad=0)
    door = union(rect(0.45, 0.70, 0.55, 0.83), ell(0.50, 0.70, 0.05, 0.04))
    shp(cv, door, '#1e140c', bv=0.004, sh=0, ol=0.5)
    shp(cv, rect(0.30, 0.83, 0.70, 0.86), '#c8a878', bv=0.004, sh=0.3, ol=0.5)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_mossi():
    cv = Canvas(8214)
    rng = cv.rng
    bg(cv, '#de9656', '#f8e4ac', 0.0, 0.70)
    sun_glow(cv, 0.80, 0.60, 0.5, '#fff2c0', 0.55)
    ridge(cv, [(XMIN, 0.64), (-0.05, 0.53), (0.12, 0.53), (0.20, 0.60), (0.38, 0.50), (0.52, 0.50), (0.60, 0.60), (0.80, 0.48),
               (0.96, 0.48), (1.05, 0.58), (XMAX, 0.60)], '#b4502c', '#943a20', bv=0.02, ol=0.35, smooth=False)
    ground(cv, 0.72, '#d8aa4a', '#9a6a28', rough=0.3)
    grass(cv, rng, XMIN, XMAX, 0.74, 1.0, 150, 0.05, '#b8862e', w=0.006, k=0.7)
    Hd = horse(cv, 0.46, 0.92, 0.27, d=1, col='#d2b48c', mane='#3a2a1a', pose='stand', tail='hang')
    M = Hd['M']
    cv.over('#b8261e', lines([[M(0.64, 1.44), M(0.80, 1.16), M(0.92, 1.08)], [M(0.69, 1.25), M(0.86, 1.22)]], 0.012) * 0.95)
    tas = ells([(M(u, v)[0], M(u, v)[1] + 0.012, 0.009, 0.016) for (u, v) in ((0.62, 1.40), (0.70, 1.28), (0.78, 1.20), (0.86, 1.12))])
    shp(cv, tas, '#f0c040', bv=0.004, sh=0.2, ol=0.5)
    shp(cv, poly(MP(M, [(-0.30, 1.03), (0.18, 1.03), (0.14, 0.72), (-0.26, 0.72)])), '#b8261e', bv=0.01, sh=0.25, ol=0.55)
    cv.over('#f0c040', lines([MP(M, [(-0.29, 0.76), (0.15, 0.76)])], 0.008) * 0.9)
    sx, sy = Hd['saddle']
    robe = '#26327e'
    flow = poly([(sx - 0.02, sy - 0.12), (sx - 0.12, sy - 0.06), (sx - 0.20, sy + 0.04), (sx - 0.10, sy + 0.06), (sx - 0.01, sy + 0.02)])
    shp(cv, flow, darken(robe, 0.15), bv=0.01, sh=0.3, ol=0.6)
    P = person(cv, 0, 0, 0.40, d=1, hip_at=(sx + 0.005, sy - 0.015), legs=((58, -12), (58, -12)), arms=((35, 75), (10, 20)),
               top=robe, skirt=robe, hem=0.42, flare=0.02, sleeve='long', skin='#4a3020', hair=None, parts='AlTaH')
    hx, hy = P['head']
    hr = P['hr']
    shp(cv, union(ell(hx - 0.004, hy - hr * 0.45, hr * 1.1, hr * 0.75), ell(hx - 0.012, hy - hr * 0.95, hr * 0.7, hr * 0.5)), '#f2eee4',
        bv=0.008, sh=0.15, ol=0.55)
    pole(cv, (P['h1'][0] - 0.02, P['h1'][1] + 0.10), (P['h1'][0] + 0.03, P['h1'][1] - 0.22), 0.012, '#6a4a2a', tip=True)
    hand(cv, P)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_elamite():
    cv = Canvas(8215)
    rng = cv.rng
    bg(cv, '#8ab6da', '#f4ecd8', 0.0, 0.72)
    ground(cv, 0.72, '#d4b282', '#9a7a4a', rough=0.3, haze='#f4ecd8', hz=0.5)
    grass(cv, rng, XMIN, XMAX, 0.76, 1.0, 60, 0.03, '#a8905a', w=0.005, k=0.6)
    brick = '#c8945a'
    levels = [(0.07, 0.52, 0.93, 0.745), (0.19, 0.38, 0.81, 0.53), (0.31, 0.265, 0.69, 0.39), (0.41, 0.175, 0.59, 0.275)]
    zm = Z()
    cv.mul(ell(0.5, 0.75, 0.48, 0.03, soft=3), 0.4)
    for i, (x0, y0, x1, y1) in enumerate(levels):
        lm = rect(x0, y0, x1, y1)
        shp(cv, lm, vgrad(lighten(brick, 0.1), darken(brick, 0.12), y0, y1), bv=0.01, sh=0.4, ol=0.6, gloss=0.1, grad=0)
        cv.mul(rect(0.5 + (x1 - 0.5) * 0.25, y0, x1, y1) * lm, 0.18)
        nic = lines([[(x0 + 0.03 + k * 0.045, y0 + 0.02), (x0 + 0.03 + k * 0.045, y1 - 0.01)] for k in range(int((x1 - x0 - 0.04) / 0.045) + 1)], 0.008)
        cv.mul(nic * lm, 0.25)
        zm = union(zm, lm)
    brickwork(cv, zm, 0.175, 0.745, dy=0.016, dx=0.035, col='#6a4424', k=0.18, w=0.0028)
    stair = rect(0.455, 0.53, 0.545, 0.745)
    shp(cv, stair, '#d8aa72', bv=0.006, sh=0.3, ol=0.55)
    cv.mul(lines([[(0.455, 0.545 + 0.02 * k), (0.545, 0.545 + 0.02 * k)] for k in range(10)], 0.004) * stair, 0.4)
    shp(cv, union(rect(0.475, 0.66, 0.525, 0.745), ell(0.5, 0.66, 0.025, 0.025)), '#3a2414', bv=0.004, sh=0, ol=0.5)
    shp(cv, rect(0.47, 0.135, 0.53, 0.18), lighten(brick, 0.15), bv=0.006, sh=0.3, ol=0.55)
    # a clay tablet with signs in the foreground
    ang = -7
    tb = rot(rrect(0.53, 0.76, 0.91, 0.95, 0.03), ang, 0.72, 0.855)
    shp(cv, tb, vgrad('#dcbc8a', '#a8865a', 0.76, 0.95), bv=0.025, sh=0.5, ol=0.65, gloss=0.2, grad=0)
    sg = []
    es = []
    wd = []
    for r_ in range(3):
        y = 0.79 + r_ * 0.05
        x = 0.57
        while x < 0.88:
            k = int(rng.integers(0, 3))
            if k == 0:
                es.append((x + 0.009, y + 0.012, 0.008, 0.008))
            elif k == 1:
                wd.append([(x, y + 0.004), (x + 0.02, y + 0.004), (x + 0.01, y + 0.024)])
            else:
                wd.append([(x, y + 0.004), (x + 0.014, y + 0.012), (x, y + 0.02)])
                sg.append([(x + 0.012, y + 0.012), (x + 0.024, y + 0.012)])
            x += 0.034
    sm_ = rot(union(lines(sg, 0.005), ring_list(es), polys(wd)), ang, 0.72, 0.855) * tb
    cv.mul(sm_, 0.55)
    cv.add('#fff4dc', np.clip(shift(sm_, 0.002, 0.003) - sm_, 0, 1) * 0.5)
    return fin(cv, 'gold', 'gold')


def ring_list(es, w=0.004):
    m = Z()
    for (x, y, rx, ry) in es:
        m = union(m, ring(x, y, rx, ry, w))
    return m


@scene
def hz_culture_urartian():
    cv = Canvas(8216)
    rng = cv.rng
    bg(cv, '#5a90c8', '#e8eef0', 0.0, 0.44, clouds=0.25)
    K.mountains(cv, 0.45, '#8a98b0', n=3, height=0.15, snow=True)
    lake = band(0.44, 0.68, 1.0)
    cv.over(vgrad('#2a5ab0', '#163a80', 0.44, 0.68), lake)
    cv.add('#ffffff', lake * np.clip((np.sin(YN * 150 + noise(rng, 9, 2) * 5) - 0.8) * 4, 0, 1) * 0.25)
    top = [(0.10, 0.60), (0.15, 0.49), (0.21, 0.455), (0.27, 0.43), (0.34, 0.39), (0.42, 0.395), (0.50, 0.365), (0.58, 0.375),
           (0.66, 0.355), (0.74, 0.39), (0.80, 0.43), (0.86, 0.455), (0.92, 0.56)]
    rock = poly(cr(top, 3, closed=False) + [(0.95, 0.65), (0.96, 0.70), (0.07, 0.70), (0.08, 0.65)])
    shp(cv, rock, vgrad('#d6d0c2', '#7e7a6c', 0.36, 0.70), bv=0.02, sh=0.45, ol=0.65, gloss=0.15, grad=0)
    cliff = [[(0.12 + 0.045 * i + 0.01 * rng.random(), 0.44 + 0.04 * rng.random()), (0.11 + 0.045 * i, 0.55), (0.125 + 0.045 * i, 0.69)]
             for i in range(18)]
    cv.mul(lines(cliff, 0.007) * rock, 0.4)
    cv.mul(rock * blob([(0.55, 0.50), (0.70, 0.46), (0.88, 0.52), (0.95, 0.70), (0.60, 0.70)]), 0.25)
    cv.mul(np.clip((noise(rng, 18, 2) - 0.5) * 2, 0, 1) * rock, 0.2)
    xs = np.linspace(0.20, 0.84, 30)
    tp = cr(top, 10, closed=False)
    tx = np.array([p[0] for p in tp])
    ty = np.array([p[1] for p in tp])
    yt = np.interp(xs, tx, ty)
    wall = poly([(x, y - 0.045) for x, y in zip(xs, yt)] + [(x, y + 0.02) for x, y in zip(xs[::-1], yt[::-1])])
    cren = rects([(x - 0.008, y - 0.065, x + 0.008, y - 0.04) for x, y in zip(xs[::2], yt[::2])])
    towers = rects([(x - 0.028, np.interp(x, tx, ty) - 0.10, x + 0.028, np.interp(x, tx, ty) + 0.02) for x in (0.24, 0.40, 0.56, 0.72, 0.84)])
    tcr = rects([(x + dx - 0.008, np.interp(x, tx, ty) - 0.12, x + dx + 0.008, np.interp(x, tx, ty) - 0.095)
                 for x in (0.24, 0.40, 0.56, 0.72, 0.84) for dx in (-0.018, 0.0, 0.018)])
    shp(cv, union(wall, cren, towers, tcr), vgrad('#e2dccc', '#b0a890', 0.25, 0.45), bv=0.008, sh=0.35, ol=0.6, grad=0)
    cv.over('#3a3028', rects([(x - 0.006, np.interp(x, tx, ty) - 0.07, x + 0.006, np.interp(x, tx, ty) - 0.05) for x in (0.24, 0.40, 0.56, 0.72, 0.84)]))
    ground(cv, 0.70, '#6aa840', '#3a7a28', rough=0.3)
    for (y0, y1, c) in ((0.74, 0.80, '#8ab84a'), (0.84, 0.90, '#5a9a34'), (0.93, 1.0, '#9ac050')):
        cv.over(c, band(y0, y1) * 0.6)
    canal = poly([(XMIN - 0.1, 0.99), (0.20, 0.90), (0.90, 0.735), (XMAX + 0.1, 0.70), (XMAX + 0.1, 0.735), (0.92, 0.77), (0.22, 0.94),
                  (XMIN - 0.1, 1.04)])
    shp(cv, canal, '#b8b0a0', bv=0.008, sh=0.3, ol=0.55)
    water = poly([(XMIN - 0.1, 1.005), (0.20, 0.912), (0.90, 0.748), (XMAX + 0.1, 0.712), (XMAX + 0.1, 0.725), (0.91, 0.758),
                  (0.21, 0.928), (XMIN - 0.1, 1.025)])
    cv.over('#3a7ac8', water)
    cv.add('#ffffff', water * 0.25)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_sogdian():
    cv = Canvas(8217)
    rng = cv.rng
    bg(cv, '#2aa6b8', '#ecf4e4', 0.0, 0.62)
    mud = '#c8a070'
    wm = rect(XMIN - 0.1, 0.40, XMAX + 0.1, 0.66)
    cren = rects([(XMIN + 0.05 * i, 0.375, XMIN + 0.05 * i + 0.028, 0.405) for i in range(int((XMAX - XMIN) / 0.05) + 2)])
    shp(cv, union(wm, cren), vgrad(lighten(mud, 0.08), darken(mud, 0.15), 0.38, 0.66), bv=0.008, sh=0.3, ol=0.55, grad=0)
    for x in (0.10, 0.86):
        tw = union(rect(x - 0.07, 0.33, x + 0.07, 0.66), ell(x, 0.33, 0.07, 0.02))
        shp(cv, tw, mud, bv=0.03, sh=0.35, ol=0.6, gloss=0.15)
        cv.mul(rect(x + 0.01, 0.33, x + 0.07, 0.66) * tw, 0.15)
        cv.over('#3a2a1c', rects([(x - 0.008, 0.40, x + 0.008, 0.44)]))
    gate = union(rect(0.42, 0.50, 0.58, 0.66), ell(0.50, 0.50, 0.08, 0.06))
    shp(cv, gate, '#3a2414', bv=0.006, sh=0, ol=0.55)
    cv.over('#e8d0a0', ring(0.50, 0.50, 0.09, 0.07, 0.014) * band(-1, 0.50) * 0.9)
    brickwork(cv, union(wm, cren), 0.40, 0.66, dy=0.02, dx=0.05, col='#7a5a38', k=0.18, w=0.003)
    ground(cv, 0.66, '#e0bc7a', '#b08a4a', rough=0.3)
    Cm = bactrian(cv, 0.66, 0.90, 0.25, d=-1, bales=('#b8202a', '#f0c040'), step=0.3)
    P = person(cv, 0.27, 0.90, 0.46, d=-1, legs=((22, 4), (-16, -10)), arms=((12, 6), (-55, -35)), top='#b42230', skirt='#b42230',
               hem=0.22, flare=0.03, legc='#3a2a1c', footc='#1a1410', skin='#c8946a', hair='#2a1a10')
    hip = P['hip']
    cv.over('#f0c040', limb([(hip[0] - 0.04, hip[1] - 0.045), (hip[0] + 0.045, hip[1] - 0.045)], 0.014) * 0.95)
    hx, hy = P['head']
    hr = P['hr']
    cap = poly([(hx - hr * 1.0, hy - hr * 0.45), (hx + hr * 1.0, hy - hr * 0.45), (hx + hr * 0.35, hy - hr * 2.7), (hx - hr * 0.1, hy - hr * 2.8)])
    shp(cv, cap, '#f2ece0', bv=0.006, sh=0.2, ol=0.6)
    shp(cv, rect(hx - hr * 1.1, hy - hr * 0.7, hx + hr * 1.1, hy - hr * 0.35), '#b42230', bv=0.003, sh=0, ol=0.5)
    cv.over('#3a2414', curve([P['h2'], ((P['h2'][0] + Cm['nose'][0]) / 2, max(P['h2'][1], Cm['nose'][1]) + 0.04), Cm['nose']], 0.006) * 0.9)
    return fin(cv, 'gold', 'gold')


def junk(cv, x, base, s, d=1, hull='#2a1a14', trim='#b8261e', sail='#a8482a', eye_=True, sh=0.35, ol=0.6):
    """Chinese-style seagoing junk in profile: high stern, battened lug sails, an eye on the bow."""
    M = mapper(x, base, s, d)
    for (mu, v0, v1) in ((0.0, 0.20, 1.10), (0.38, 0.22, 0.86), (-0.42, 0.26, 0.74)):
        shp(cv, line(MP(M, [(mu, v0), (mu, v1)]), 0.02 * s / 0.4), '#4a3424', bv=0.003, sh=0.2, ol=ol)
    sails = [[(0.07, 1.05), (-0.30, 1.0), (-0.36, 0.34), (0.08, 0.34)], [(0.44, 0.82), (0.20, 0.78), (0.18, 0.36), (0.44, 0.36)],
             [(-0.37, 0.70), (-0.58, 0.66), (-0.60, 0.38), (-0.37, 0.38)]]
    allm = Z()
    for pts in sails:
        sm_ = poly(cr(MP(M, pts), 4))
        shp(cv, sm_, sail, bv=0.012, sh=0.3, ol=ol, gloss=0.15)
        u0, u1 = min(p[0] for p in pts), max(p[0] for p in pts)
        v0, v1 = min(p[1] for p in pts), max(p[1] for p in pts)
        bat = lines([MP(M, [(u0 - 0.05, v0 + (v1 - v0) * k / 6.0), (u1 + 0.05, v0 + (v1 - v0) * k / 6.0 + 0.02)]) for k in range(1, 6)], 0.008 * s / 0.4)
        cv.over('#3a1a10', bat * sm_ * 0.7)
        allm = union(allm, sm_)
    hm = poly(MP(M, [(-0.58, 0.34), (-0.52, 0.10), (-0.35, 0.02), (0.30, 0.02), (0.52, 0.10), (0.62, 0.25), (0.45, 0.22), (0.0, 0.20),
                     (-0.40, 0.25), (-0.50, 0.335)]))
    shp(cv, hm, hull, bv=0.02 * s / 0.4, sh=sh, ol=ol, gloss=0.25)
    cv.over(trim, poly(MP(M, [(-0.55, 0.30), (-0.40, 0.21), (0.0, 0.17), (0.45, 0.19), (0.58, 0.21), (0.56, 0.17), (0.0, 0.13),
                              (-0.42, 0.17), (-0.54, 0.24)])) * hm * 0.95)
    if eye_:
        ex, ey = M(0.48, 0.10)
        cv.over('#f4f0e6', ell(ex, ey, 0.03 * s, 0.025 * s))
        cv.over('#141010', ell(ex + d * 0.008 * s, ey, 0.014 * s, 0.014 * s))
    return M


@scene
def hz_culture_ryukyuan():
    cv = Canvas(8218)
    rng = cv.rng
    bg(cv, '#3a90d8', '#e6f4f6', 0.0, 0.70, clouds=0.3)
    K.sea(cv, '#18b0b8', 0.70, waves=0.4)
    junk(cv, 0.84, 0.92, 0.12, d=-1)
    ridge(cv, [(XMIN, 0.80), (0.0, 0.74), (0.2, 0.68), (0.5, 0.66), (0.72, 0.70), (0.80, 0.76), (0.86, 0.86), (0.9, 1.1)],
          '#5a9a4a', '#3a7a34', smooth=True)
    wall = poly(cr([(0.12, 0.70), (0.20, 0.62), (0.35, 0.60), (0.50, 0.61), (0.65, 0.60), (0.80, 0.62), (0.86, 0.70)], 6, closed=False) +
                [(0.86, 0.74), (0.12, 0.74)])
    shp(cv, wall, vgrad('#e6dcc4', '#b0a488', 0.60, 0.74), bv=0.012, sh=0.4, ol=0.6, grad=0)
    cv.mul(lines([[(0.12 + 0.04 * i, 0.62), (0.12 + 0.04 * i + 0.02, 0.74)] for i in range(19)], 0.003) * wall, 0.2)
    red, tile = '#b8241c', '#d27a3c'
    low = rect(0.22, 0.45, 0.78, 0.61)
    shp(cv, low, red, bv=0.01, sh=0.4, ol=0.6, gloss=0.3)
    cv.over('#e8a050', rects([(0.25 + 0.11 * i, 0.48, 0.31 + 0.11 * i, 0.58) for i in range(5)]) * 0.55)
    cv.mul(lines([[(0.25 + 0.11 * i + 0.03 * k, 0.48), (0.25 + 0.11 * i + 0.03 * k, 0.58)] for i in range(5) for k in range(3)], 0.003) * low, 0.4)
    up = rect(0.31, 0.30, 0.69, 0.40)
    shp(cv, up, red, bv=0.01, sh=0.35, ol=0.6, gloss=0.3)
    cv.over('#e8a050', rects([(0.34 + 0.08 * i, 0.32, 0.39 + 0.08 * i, 0.38) for i in range(4)]) * 0.5)
    r1 = poly([(0.12, 0.47), (0.19, 0.43), (0.26, 0.39), (0.74, 0.39), (0.81, 0.43), (0.88, 0.47), (0.80, 0.458), (0.20, 0.458)])
    shp(cv, r1, tile, bv=0.012, sh=0.4, ol=0.6, gloss=0.25)
    r2 = poly([(0.24, 0.315), (0.30, 0.27), (0.35, 0.21), (0.65, 0.21), (0.70, 0.27), (0.76, 0.315), (0.69, 0.305), (0.31, 0.305)])
    shp(cv, r2, tile, bv=0.012, sh=0.4, ol=0.6, gloss=0.25)
    cv.mul(lines([[(0.20 + 0.025 * i, 0.395), (0.18 + 0.025 * i, 0.46)] for i in range(26)], 0.003) * r1, 0.3)
    cv.mul(lines([[(0.32 + 0.022 * i, 0.215), (0.30 + 0.022 * i, 0.305)] for i in range(18)], 0.003) * r2, 0.3)
    shp(cv, rect(0.34, 0.195, 0.66, 0.215), '#a85a2a', bv=0.004, sh=0.2, ol=0.5)
    shp(cv, union(ell(0.335, 0.19, 0.016, 0.02), ell(0.665, 0.19, 0.016, 0.02)), '#f0c040', bv=0.006, sh=0.2, ol=0.5, gloss=0.5)
    kara = poly(cr([(0.38, 0.47), (0.42, 0.44), (0.46, 0.405), (0.50, 0.385), (0.54, 0.405), (0.58, 0.44), (0.62, 0.47)], 4, closed=False) +
                [(0.60, 0.475), (0.40, 0.475)])
    shp(cv, kara, tile, bv=0.01, sh=0.35, ol=0.6, gloss=0.25)
    cv.over('#f0c040', curve([(0.38, 0.47), (0.44, 0.43), (0.50, 0.39), (0.56, 0.43), (0.62, 0.47)], 0.006) * 0.9)
    stairs = rect(0.44, 0.61, 0.56, 0.72)
    shp(cv, stairs, '#d8d0bc', bv=0.006, sh=0.3, ol=0.5)
    cv.mul(lines([[(0.44, 0.625 + 0.02 * k), (0.56, 0.625 + 0.02 * k)] for k in range(5)], 0.004) * stairs, 0.4)
    for x in (0.405, 0.595):
        pm = rect(x - 0.014, 0.50, x + 0.014, 0.68)
        shp(cv, pm, '#e0b040', bv=0.008, sh=0.35, ol=0.6, gloss=0.5)
        cv.over('#3a8a5a', lines([[(x - 0.014, 0.51 + 0.03 * k), (x + 0.014, 0.535 + 0.03 * k)] for k in range(6)], 0.006) * pm * 0.85)
        shp(cv, ell(x, 0.495, 0.02, 0.016), '#e0b040', bv=0.006, sh=0.2, ol=0.5, gloss=0.5)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_tangut():
    cv = Canvas(8219)
    rng = cv.rng
    bg(cv, '#7aa0c8', '#efe2c4', 0.0, 0.46)
    K.mountains(cv, 0.42, '#8a7a6a', n=4, height=0.14, snow=False)
    ground(cv, 0.42, '#9a7448', '#6a4a2a', rough=0.35, haze='#efe2c4', hz=0.5)
    for (x, b, w, h) in ((0.40, 0.46, 0.09, 0.15), (0.62, 0.44, 0.07, 0.11), (0.84, 0.47, 0.10, 0.17), (1.08, 0.45, 0.07, 0.11)):
        cone = poly(cr([(x - w, b), (x - w * 0.55, b - h * 0.7), (x, b - h), (x + w * 0.55, b - h * 0.7), (x + w, b)], 4, closed=False))
        shp(cv, cone, vgrad('#d0a46a', '#8a6236', b - h, b), bv=0.02, sh=0.3, ol=0.5, gloss=0.1, grad=0)
        cv.mul(lines([[(x - w, b - h * f), (x + w, b - h * f)] for f in (0.2, 0.38, 0.56, 0.72)], 0.004) * cone, 0.4)
        cv.mul(rect(x + w * 0.1, b - h, x + w, b) * cone, 0.15)
    # the printed page: dense characters in vertical columns inside a printed frame
    ang = -3.0
    page = rot(rect(0.10, 0.47, 0.90, 0.95), ang, 0.5, 0.71)
    cv.mul(blur(shift(page, 0.012, 0.018), 0.012), 0.5)
    shp(cv, page, vgrad('#f6eedc', '#dccfae', 0.47, 0.95), bv=0.006, sh=0, ol=0.6, gloss=0.05, grad=0)
    frame = sub(rect(0.14, 0.50, 0.86, 0.92), rect(0.15, 0.51, 0.85, 0.91))
    cols = lines([[(0.14 + 0.06 * i, 0.50), (0.14 + 0.06 * i, 0.92)] for i in range(1, 12)], 0.0025)
    segs = []
    for i in range(12):
        x0 = 0.15 + 0.06 * i
        for j in range(9):
            y0 = 0.515 + 0.044 * j
            cx_, cy_ = x0 + 0.03, y0 + 0.02
            for _ in range(int(rng.integers(3, 6))):
                k = int(rng.integers(0, 4))
                ox, oy = (rng.random() - 0.5) * 0.024, (rng.random() - 0.5) * 0.024
                if k == 0:
                    segs.append([(cx_ - 0.014, cy_ + oy), (cx_ + 0.014, cy_ + oy)])
                elif k == 1:
                    segs.append([(cx_ + ox, cy_ - 0.016), (cx_ + ox, cy_ + 0.016)])
                elif k == 2:
                    segs.append([(cx_ + ox - 0.008, cy_ - 0.012), (cx_ + ox + 0.008, cy_ + 0.012)])
                else:
                    segs.append([(cx_ + ox + 0.008, cy_ - 0.012), (cx_ + ox - 0.008, cy_ + 0.012)])
    ink = union(frame, cols, lines(segs, 0.0045))
    cv.over('#1a1410', rot(ink, ang, 0.5, 0.71) * page * 0.9)
    cv.over('#b02a1e', rot(rect(0.74, 0.78, 0.82, 0.86), ang, 0.5, 0.71) * 0.75)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_vijayanagara():
    cv = Canvas(8220)
    rng = cv.rng
    bg(cv, '#3a86d0', '#e8f2f4', 0.0, 0.66, clouds=0.25)
    # temple tower behind on the right
    gop = Z()
    for i in range(6):
        w = 0.085 - i * 0.011
        gop = union(gop, rect(0.79 - w, 0.52 - i * 0.06, 0.79 + w, 0.585 - i * 0.06))
    gop = union(gop, ell(0.79, 0.18, 0.03, 0.025))
    shp(cv, gop, vgrad('#e0a050', '#a8682c', 0.16, 0.6), bv=0.006, sh=0.3, ol=0.55, grad=0)
    stones(cv, rng, [(0.05, 0.62, 0.10), (0.17, 0.60, 0.07), (0.95, 0.64, 0.09)], '#b89a8a')
    ground(cv, 0.68, '#b8a078', '#7a6448', rough=0.3)
    gr = '#cdb2a2'
    body = rect(0.07, 0.56, 0.93, 0.80)
    shp(cv, body, vgrad('#dcc4b4', '#a88e7e', 0.56, 0.80), bv=0.012, sh=0.45, ol=0.6, grad=0)
    shp(cv, rect(0.06, 0.545, 0.94, 0.57), '#e2ccbc', bv=0.005, sh=0.25, ol=0.5)
    xs = [0.13, 0.25, 0.37, 0.50, 0.63, 0.75, 0.87]
    for i, x in enumerate(xs):
        arch_ = union(rect(x - 0.035, 0.66, x + 0.035, 0.80), ell(x, 0.66, 0.035, 0.035))
        shp(cv, arch_, '#2a1e18', bv=0.004, sh=0, ol=0.5)
        cv.over('#e6d2c2', ring(x, 0.66, 0.042, 0.042, 0.008) * band(-1, 0.66) * 0.8)
        if i == 3:
            continue
        if i % 2 == 0:
            dm = ell(x, 0.545, 0.05, 0.06) * band(-1, 0.545)
            shp(cv, dm, gr, bv=0.02, sh=0.3, ol=0.55, gloss=0.25)
            cv.mul(arc(x, 0.545, 0.025, 0.06, 180, 360, 0.004) * dm, 0.35)
        else:
            st = union(rect(x - 0.045, 0.51, x + 0.045, 0.545), rect(x - 0.032, 0.48, x + 0.032, 0.51), rect(x - 0.018, 0.455, x + 0.018, 0.48))
            shp(cv, st, gr, bv=0.006, sh=0.3, ol=0.55)
        shp(cv, ell(x, 0.475 if i % 2 == 0 else 0.445, 0.008, 0.012), '#e0b860', bv=0.003, sh=0, ol=0.4)
    tw = union(rect(0.43, 0.38, 0.57, 0.56), rect(0.45, 0.33, 0.55, 0.38))
    shp(cv, tw, vgrad('#e2ccbc', '#b8a090', 0.33, 0.56), bv=0.008, sh=0.35, ol=0.6, grad=0)
    shp(cv, ell(0.50, 0.33, 0.05, 0.05) * band(-1, 0.33), gr, bv=0.015, sh=0.25, ol=0.55, gloss=0.25)
    cv.over('#2a1e18', rects([(0.465, 0.40, 0.485, 0.45), (0.515, 0.40, 0.535, 0.45)]))
    stones(cv, rng, [(0.02, 0.88, 0.12), (0.18, 0.93, 0.08), (0.84, 0.92, 0.10), (0.98, 0.86, 0.11), (0.64, 0.97, 0.06)], '#c0a090')
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_ahom():
    cv = Canvas(8221)
    rng = cv.rng
    bg(cv, '#6a9ad0', '#eef2ea', 0.0, 0.50, clouds=0.3)
    ridge(cv, [(XMIN, 0.49), (0.2, 0.46), (0.6, 0.48), (XMAX, 0.45)], '#8aa8b8', '#9ab4bc')
    river = band(0.49, 0.60, 1.0)
    cv.over(vgrad('#d8e2e8', '#9ab0bc', 0.49, 0.60), river)
    cv.add('#ffffff', river * np.clip((np.sin(YN * 200 + noise(rng, 9, 2) * 5) - 0.8) * 4, 0, 1) * 0.35)
    for (x, y, s_) in ((0.80, 0.545, 0.10), (0.30, 0.565, 0.07)):
        shp(cv, poly([(x - s_, y), (x - s_ * 0.7, y + s_ * 0.18), (x + s_ * 0.7, y + s_ * 0.18), (x + s_, y)]), '#3a2a1c', bv=0.003, sh=0.2, ol=0.5)
        shp(cv, poly([(x - s_ * 0.3, y), (x - s_ * 0.2, y - s_ * 0.3), (x + s_ * 0.3, y - s_ * 0.3), (x + s_ * 0.4, y)]), '#c8a868',
            bv=0.003, sh=0, ol=0.4)
    ground(cv, 0.60, '#7ab840', '#4a8a2a', rough=0.25)
    for k in range(6):
        y = 0.64 + k * 0.065
        cv.add('#e8f4ff', line([(XMIN, y), (XMAX, y + 0.01)], 0.006) * 0.35)
    grass(cv, rng, XMIN, XMAX, 0.62, 1.0, 220, 0.03, '#3a7a24', w=0.005, lean=0.15, k=0.6)
    mound = ell(0.50, 0.80, 0.33, 0.30) * band(-1, 0.80)
    shp(cv, mound, vgrad('#7ab04a', '#3e7a2a', 0.50, 0.80), bv=0.08, sh=0.45, ol=0.6, gloss=0.15, grad=0)
    fur(cv, rng, mound, 120, 0.02, 80, '#2e6a22', w=0.004, jitter=30, k=0.5, box=(0.17, 0.5, 0.83, 0.8))
    base_ = union(rect(0.15, 0.76, 0.85, 0.83), poly([(0.15, 0.76), (0.20, 0.735), (0.80, 0.735), (0.85, 0.76)]))
    shp(cv, base_, '#9a5a3a', bv=0.008, sh=0.35, ol=0.6)
    cv.mul(lines([[(0.15 + 0.05 * i, 0.76), (0.15 + 0.05 * i, 0.83)] for i in range(15)], 0.004) * base_, 0.3)
    sh_ = rect(0.455, 0.42, 0.545, 0.51)
    shp(cv, sh_, '#b06a44', bv=0.006, sh=0.35, ol=0.6)
    shp(cv, poly(cr([(0.43, 0.43), (0.46, 0.40), (0.50, 0.37), (0.54, 0.40), (0.57, 0.43)], 4, closed=False) + [(0.56, 0.435), (0.44, 0.435)]),
        '#7a4a2c', bv=0.006, sh=0.3, ol=0.6)
    shp(cv, union(rect(0.488, 0.46, 0.512, 0.51), ell(0.5, 0.46, 0.012, 0.012)), '#2a1a10', bv=0.002, sh=0, ol=0.4)
    shp(cv, rect(0.43, 0.505, 0.57, 0.52), '#c8a080', bv=0.004, sh=0.3, ol=0.5)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_nuragic():
    cv = Canvas(8222)
    rng = cv.rng
    bg(cv, '#1a52b8', '#9ccaf0', 0.0, 0.74)
    sun_glow(cv, 0.85, 0.15, 0.3, '#fff6d0', 0.45)
    ridge(cv, [(XMIN, 0.82), (0.0, 0.76), (0.25, 0.72), (0.5, 0.70), (0.75, 0.73), (1.0, 0.77), (XMAX, 0.82)], '#8a9a50', '#5a6a30')
    stone = '#b8a888'
    tower = poly([(0.29, 0.80), (0.345, 0.27), (0.655, 0.27), (0.71, 0.80)])
    top_r = []
    for i in range(13):
        x = 0.345 + 0.31 * i / 12
        top_r.append((x, 0.27 - (0.015 if i % 3 == 1 else 0.0) + (0.012 if i % 4 == 2 else 0.0)))
    tower = union(tower, poly(top_r + [(0.655, 0.30), (0.345, 0.30)]))
    cv.mul(ell(0.52, 0.80, 0.30, 0.03, soft=3), 0.4)
    shp(cv, tower, hgrad('#e0d0ac', '#8a7a5a', 0.30, 0.72), bv=0.03, sh=0.45, ol=0.65, gloss=0.15, grad=0)
    blocks = []
    rows = np.arange(0.285, 0.80, 0.042)
    for j, y in enumerate(rows):
        w = 0.31 + (y - 0.27) / 0.53 * 0.11
        x = 0.5 - w
        while x < 0.5 + w:
            bw = 0.05 + 0.03 * rng.random()
            blocks.append((x + bw / 2, y + 0.021, bw / 2 - 0.004, 0.017))
            x += bw
    bm = ells(blocks, soft=0.8) * tower
    cv.mul(np.clip(tower - bm, 0, 1), 0.45)
    cv.add('#fff4dc', np.clip(bm - shift(bm, 0.003, 0.004), 0, 1) * tower * 0.3)
    door = poly([(0.465, 0.80), (0.47, 0.70), (0.53, 0.70), (0.535, 0.80)])
    shp(cv, door, '#1e1a14', bv=0.004, sh=0, ol=0.5)
    shp(cv, rect(0.45, 0.68, 0.55, 0.705), '#c8b898', bv=0.005, sh=0.3, ol=0.55)
    cv.over('#1e1a14', rect(0.494, 0.45, 0.506, 0.50))
    for (x, y, r) in ((0.08, 0.86, 0.10), (0.22, 0.90, 0.08), (0.80, 0.88, 0.10), (0.95, 0.84, 0.09), (0.50, 0.95, 0.07), (0.66, 0.93, 0.06),
                      (0.36, 0.94, 0.06), (0.15, 0.80, 0.06), (0.87, 0.79, 0.06)):
        bush = ells([(x, y, r, r * 0.6), (x - r * 0.5, y + r * 0.1, r * 0.6, r * 0.45), (x + r * 0.5, y + r * 0.1, r * 0.6, r * 0.45)])
        shp(cv, bush, '#3e6a2a', bv=0.025, sh=0.35, ol=0.5, gloss=0.15)
        fur(cv, rng, bush, 25, 0.015, 90, '#5a8a3a', w=0.004, jitter=80, k=0.5, box=(x - r * 1.2, y - r, x + r * 1.2, y + r * 0.6))
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_mycenaean():
    cv = Canvas(8223)
    rng = cv.rng
    bg(cv, '#3a86d0', '#e6f0f2', 0.0, 0.60, clouds=0.25)
    ridge(cv, [(XMIN, 0.56), (0.1, 0.48), (0.4, 0.54), (0.8, 0.46), (XMAX, 0.52)], '#a09a70', '#8a8458')
    for (x, b, s_) in ((0.06, 0.58, 0.20), (0.94, 0.56, 0.22), (1.10, 0.58, 0.18)):
        shp(cv, curve([(x, b), (x - 0.02, b - s_ * 0.4), (x + 0.01, b - s_ * 0.6)], 0.022), '#5a4a38', bv=0.004, sh=0.2, ol=0.5)
        crown = ells([(x, b - s_ * 0.75, s_ * 0.45, s_ * 0.25), (x - s_ * 0.3, b - s_ * 0.6, s_ * 0.3, s_ * 0.18),
                      (x + s_ * 0.3, b - s_ * 0.6, s_ * 0.3, s_ * 0.18)])
        shp(cv, crown, '#7a8a5a', bv=0.02, sh=0.25, ol=0.45)
        fur(cv, rng, crown, 40, 0.02, 0, '#a8b088', w=0.004, jitter=60, k=0.6, box=(x - s_ * 0.6, b - s_, x + s_ * 0.6, b - s_ * 0.4))
    lime = '#d8c08a'
    wl = poly([(XMIN - 0.1, 0.40), (0.36, 0.40), (0.36, 0.88), (XMIN - 0.1, 0.88)])
    wr = poly([(0.64, 0.38), (XMAX + 0.1, 0.38), (XMAX + 0.1, 0.88), (0.64, 0.88)])
    walls = union(wl, wr)
    shp(cv, walls, vgrad('#e2cc98', '#a88e5c', 0.38, 0.88), bv=0.01, sh=0.4, ol=0.6, grad=0)
    joints = []
    for j, y in enumerate((0.40, 0.49, 0.585, 0.68, 0.78, 0.88)):
        joints.append([(XMIN - 0.1, y + (0.01 if j % 2 else -0.005)), (XMAX + 0.1, y - (0.008 if j % 2 else 0.0))])
        x = XMIN + (0.06 if j % 2 else 0.0)
        while x < XMAX:
            joints.append([(x, y), (x + 0.02 * (rng.random() - 0.5), y + 0.095)])
            x += 0.14 + 0.06 * rng.random()
    cv.over('#5a4a30', lines(joints, 0.006) * walls * 0.7)
    jambs = union(rect(0.36, 0.53, 0.43, 0.88), rect(0.57, 0.53, 0.64, 0.88))
    shp(cv, jambs, '#d8c08a', bv=0.012, sh=0.4, ol=0.6)
    cv.over('#1e1812', rect(0.43, 0.56, 0.57, 0.88) * 0.95)
    lintel = rect(0.33, 0.50, 0.67, 0.565)
    shp(cv, lintel, '#e2ca94', bv=0.012, sh=0.45, ol=0.65, gloss=0.2)
    tri = poly([(0.355, 0.50), (0.50, 0.24), (0.645, 0.50)])
    shp(cv, tri, '#c8b080', bv=0.01, sh=0.35, ol=0.6)
    col = poly([(0.488, 0.34), (0.512, 0.34), (0.507, 0.465), (0.493, 0.465)])
    alt = rect(0.465, 0.465, 0.535, 0.495)
    shp(cv, union(col, alt, rect(0.478, 0.325, 0.522, 0.345)), '#e8d4a4', bv=0.004, sh=0.3, ol=0.5)
    for sx in (-1, 1):
        lion = blob([(0.5 + sx * 0.038, 0.49), (0.5 + sx * 0.05, 0.42), (0.5 + sx * 0.055, 0.36), (0.5 + sx * 0.07, 0.33),
                     (0.5 + sx * 0.10, 0.34), (0.5 + sx * 0.115, 0.40), (0.5 + sx * 0.125, 0.47), (0.5 + sx * 0.13, 0.495)])
        legs_ = lines([[(0.5 + sx * 0.06, 0.37), (0.5 + sx * 0.03, 0.40)], [(0.5 + sx * 0.11, 0.48), (0.5 + sx * 0.115, 0.495)]], 0.014)
        head = ell(0.5 + sx * 0.075, 0.315, 0.022, 0.022)
        shp(cv, union(lion, legs_, head), '#e8d4a4', bv=0.012, sh=0.35, ol=0.55, gloss=0.2)
        cv.mul(arc(0.5 + sx * 0.09, 0.42, 0.02, 0.04, 90 - sx * 60, 270 - sx * 60, 0.004) * lion, 0.35)
    return fin(cv, 'gold', 'gold')


@scene
def hz_culture_frisian():
    cv = Canvas(8224)
    rng = cv.rng
    bg(cv, '#6a7a8a', '#d8dcd8', 0.0, 0.58, clouds=0.5, cl='#eef0ee')
    ground(cv, 0.58, '#8a9a6a', '#5a6a44', rough=0.3, haze='#d8dcd8', hz=0.6)
    creek = poly(cr([(XMIN - 0.1, 0.80), (0.10, 0.78), (0.30, 0.82), (0.55, 0.86), (0.80, 0.84), (XMAX + 0.1, 0.80)], 6, closed=False) +
                 cr([(XMAX + 0.1, 0.92), (0.80, 0.95), (0.55, 0.98), (0.30, 0.94), (0.10, 0.90), (XMIN - 0.1, 0.92)], 6, closed=False))
    cv.over(vgrad('#9aa8b0', '#5a6a78', 0.78, 0.98), creek)
    cv.add('#ffffff', creek * np.clip((np.sin(YN * 180 + noise(rng, 9, 2) * 5) - 0.8) * 4, 0, 1) * 0.3)
    grass(cv, rng, XMIN, XMAX, 0.60, 0.80, 120, 0.025, '#5a7040', w=0.005, k=0.6)
    terp = blob([(0.06, 0.78), (0.16, 0.66), (0.30, 0.57), (0.50, 0.545), (0.70, 0.57), (0.84, 0.66), (0.94, 0.78), (0.5, 0.80)])
    shp(cv, terp, vgrad('#7ab048', '#4a7a2e', 0.54, 0.78), bv=0.05, sh=0.4, ol=0.55, gloss=0.15, grad=0)
    brick = '#a8462e'
    for (x0, x1, base_, h) in ((0.18, 0.36, 0.63, 0.06), (0.66, 0.84, 0.63, 0.06), (0.28, 0.42, 0.575, 0.05)):
        shp(cv, rect(x0, base_ - h, x1, base_), brick, bv=0.006, sh=0.35, ol=0.55)
        shp(cv, poly([(x0 - 0.015, base_ - h + 0.005), (x0 + 0.03, base_ - h - 0.055), (x1 - 0.03, base_ - h - 0.055), (x1 + 0.015, base_ - h + 0.005)]),
            '#8a7a4a', bv=0.01, sh=0.3, ol=0.55)
        cv.over('#2a1a10', rects([(x0 + 0.03, base_ - h * 0.65, x0 + 0.045, base_ - h * 0.2), (x1 - 0.05, base_ - h * 0.65, x1 - 0.035, base_ - h * 0.2)]))
    nave = rect(0.44, 0.44, 0.66, 0.565)
    shp(cv, nave, brick, bv=0.008, sh=0.4, ol=0.6)
    shp(cv, poly([(0.43, 0.445), (0.55, 0.38), (0.67, 0.445)]), '#4a4a50', bv=0.008, sh=0.3, ol=0.6)
    tw = rect(0.48, 0.30, 0.57, 0.565)
    shp(cv, tw, brick, bv=0.01, sh=0.4, ol=0.6)
    shp(cv, poly([(0.475, 0.305), (0.525, 0.24), (0.575, 0.305)]), '#4a4a50', bv=0.006, sh=0.3, ol=0.6)
    cv.over('#2a1a10', union(rect(0.515, 0.34, 0.535, 0.38), ell(0.525, 0.34, 0.01, 0.01), rect(0.58, 0.48, 0.60, 0.52), rect(0.62, 0.48, 0.64, 0.52)))
    brickwork(cv, union(nave, tw), 0.30, 0.57, dy=0.015, dx=0.03, col='#5a2216', k=0.2, w=0.0025)
    # a trading ship on the tidal creek
    sx, sb = 0.22, 0.90
    hull = poly(cr([(sx - 0.14, 0.855), (sx - 0.10, 0.895), (sx + 0.10, 0.895), (sx + 0.15, 0.85)], 4, closed=False) +
                [(sx + 0.10, 0.865), (sx - 0.10, 0.865)])
    shp(cv, line([(sx, 0.87), (sx, 0.66)], 0.01), '#4a3424', bv=0.003, sh=0.2, ol=0.5)
    sail = poly([(sx - 0.07, 0.68), (sx + 0.07, 0.68), (sx + 0.075, 0.83), (sx - 0.075, 0.83)])
    shp(cv, sail, '#e8dcc0', bv=0.01, sh=0.3, ol=0.55)
    cv.over('#a8462e', rects([(sx - 0.075, 0.73, sx + 0.075, 0.75), (sx - 0.075, 0.78, sx + 0.075, 0.80)]) * sail * 0.8)
    shp(cv, hull, '#5a3a24', bv=0.008, sh=0.35, ol=0.6)
    cv.mul(lines([[(sx - 0.12, 0.875), (sx + 0.12, 0.875)]], 0.004) * hull, 0.4)
    return fin(cv, 'gold', 'gold')


# ============================================================== WC - CULTURE UNITS (jade frame)
def stripes_in(cv, m, col, period, ang, w=0.4, k=0.9, phase=0.0):
    a = math.radians(ang)
    t = (XN * math.cos(a) + YN * math.sin(a)) / period + phase
    fr = np.abs((t % 1.0) - 0.5) * 2.0
    cv.over(col, np.clip((w - fr) / 0.15 + 0.5, 0, 1) * (fr < w + 0.2) * m * k)


@scene
def hz_bhayangkara_guard():
    cv = Canvas(8301)
    rng = cv.rng
    bg(cv, '#8ab8e0', '#f4ead6', 0.0, 0.74)
    ground(cv, 0.78, '#c0a07a', '#8a6a4a', rough=0.25)
    brick = '#b2513a'
    for side in (-1, 1):
        xi, xo = 0.5 + side * 0.17, 0.5 + side * 0.50
        lo, hi = min(xi, xo), max(xi, xo)
        gm = rect(lo, 0.48, hi, 0.80)
        for i in range(4):
            off = 0.02 + i * 0.06
            a_ = xo - side * off
            gm = union(gm, rect(min(a_, xi), 0.48 - (i + 1) * 0.07, max(a_, xi), 0.49 - i * 0.07))
        shp(cv, gm, brick, bv=0.012, sh=0.4, ol=0.6)
        brickwork(cv, gm, 0.18, 0.80, dy=0.02, dx=0.045, col='#5a2216', k=0.25, w=0.003)
    P = person(cv, 0.50, 0.94, 0.76, d=1, legs=((5, 0), (-5, 0)), arms=((18, 85), (-6, -2)), top='#22305e', sleeve='long',
               skirt='#6a3a1e', hem=0.18, flare=0.035, skin='#a8724a', hair=None, footc='#a8724a')
    sk = P['skirt']
    stripes_in(cv, sk, '#e8d2a0', 0.05, -50, w=0.22, k=0.85)
    stripes_in(cv, sk, '#1e2448', 0.05, -50, w=0.10, k=0.9, phase=0.5)
    hip = P['hip']
    shp(cv, rect(hip[0] - 0.07, hip[1] - 0.10, hip[0] + 0.075, hip[1] - 0.065), '#c89a2a', bv=0.004, sh=0.2, ol=0.5)
    kris = limb([(hip[0] - 0.05, hip[1] - 0.09), (hip[0] - 0.09, hip[1] - 0.16)], [0.016, 0.022])
    shp(cv, kris, '#7a4a24', bv=0.004, sh=0.2, ol=0.55)
    shp(cv, ell(hip[0] - 0.035, hip[1] - 0.075, 0.022, 0.012), '#d8a838', bv=0.004, sh=0.1, ol=0.5, gloss=0.6)
    hx, hy = P['head']
    hr = P['hr']
    shp(cv, union(ell(hx - 0.006, hy - hr * 0.35, hr * 1.12, hr * 0.8) * band(-1, hy - hr * 0.05), ell(hx - hr * 0.9, hy - hr * 0.1, hr * 0.45, hr * 0.4)),
        '#3a2a1e', bv=0.008, sh=0.15, ol=0.6)
    cv.over('#d8a838', line([(hx - hr, hy - hr * 0.45), (hx + hr, hy - hr * 0.45)], 0.006) * 0.9)
    h1 = P['h1']
    pole(cv, (h1[0], 0.93), (h1[0], 0.14), 0.014, '#6a4a2a', tip=True, tipc='#d8dce0', tiplen=0.08)
    hand(cv, P)
    shp(cv, ell(h1[0], 0.22, 0.016, 0.01), '#b8261e', bv=0.003, sh=0, ol=0.4)
    return fin(cv, 'jade')


@scene
def hz_padewakang():
    cv = Canvas(8302)
    rng = cv.rng
    bg(cv, '#3a9ad8', '#e0f4f4', 0.0, 0.60, clouds=0.35)
    K.sea(cv, '#16b2b6', 0.58, waves=0.5)
    # tripod mast and the big tilted mat sail
    mast = lines([[(0.40, 0.70), (0.50, 0.13)], [(0.56, 0.71), (0.50, 0.13)], [(0.48, 0.71), (0.50, 0.13)]], 0.012)
    shp(cv, mast, '#5a3a24', bv=0.003, sh=0.25, ol=0.55)
    sail = poly([(0.16, 0.36), (0.58, 0.12), (0.80, 0.48), (0.30, 0.66)])
    shp(cv, sail, vgrad('#b8804a', '#7a4e2a', 0.12, 0.66), bv=0.015, sh=0.35, ol=0.6, gloss=0.1, grad=0)
    grid = lines([[(0.16 + (0.58 - 0.16) * t, 0.36 + (0.12 - 0.36) * t), (0.30 + (0.80 - 0.30) * t, 0.66 + (0.48 - 0.66) * t)] for t in np.linspace(0.1, 0.9, 9)] +
                 [[(0.16 + (0.30 - 0.16) * t, 0.36 + (0.66 - 0.36) * t), (0.58 + (0.80 - 0.58) * t, 0.12 + (0.48 - 0.12) * t)] for t in np.linspace(0.1, 0.9, 7)], 0.004)
    cv.mul(grid * sail, 0.35)
    cv.add('#e8c890', np.clip(noise(rng, 50, 1) - 0.6, 0, 1) * sail * 0.5)
    spars = lines([[(0.13, 0.375), (0.61, 0.10)], [(0.27, 0.68), (0.83, 0.46)]], 0.013)
    shp(cv, spars, '#5a3a24', bv=0.003, sh=0.25, ol=0.55)
    # broad hull with a high stern
    hull = poly(cr([(0.10, 0.66), (0.18, 0.74), (0.40, 0.785), (0.66, 0.785), (0.82, 0.745), (0.91, 0.58)], 6, closed=False) +
                [(0.86, 0.60), (0.74, 0.665), (0.40, 0.685), (0.18, 0.665)])
    shp(cv, hull, vgrad('#7a4e2c', '#3a2414', 0.58, 0.79), bv=0.02, sh=0.45, ol=0.65, gloss=0.25, grad=0)
    cv.mul(lines([[(0.16, 0.70), (0.40, 0.725), (0.70, 0.72), (0.86, 0.66)], [(0.20, 0.735), (0.40, 0.755), (0.68, 0.755), (0.84, 0.70)]], 0.004) * hull, 0.45)
    house = rect(0.68, 0.57, 0.86, 0.645)
    shp(cv, house, '#a8784a', bv=0.006, sh=0.3, ol=0.55)
    shp(cv, poly([(0.66, 0.575), (0.77, 0.535), (0.88, 0.575)]), '#6a4a2c', bv=0.006, sh=0.3, ol=0.55)
    shp(cv, line([(0.86, 0.62), (0.90, 0.78)], 0.014), '#4a2e1a', bv=0.003, sh=0.2, ol=0.5)
    puffs(cv, [(0.12, 0.73, 0.03), (0.20, 0.78, 0.035), (0.35, 0.80, 0.03), (0.60, 0.80, 0.03), (0.80, 0.78, 0.03)], '#ffffff', 0.55, soft=2.5)
    return fin(cv, 'jade')


@scene
def hz_lapita_canoe():
    cv = Canvas(8303)
    rng = cv.rng
    bg(cv, '#1e5ab0', '#bcdcf0', 0.0, 0.58, clouds=0.3)
    K.sea(cv, '#123c8a', 0.57, waves=0.45)
    isl = ell(0.10, 0.575, 0.10, 0.025) * band(-1, 0.575)
    cv.over('#3a6a4a', isl)
    for x in (0.06, 0.12):
        cv.over('#2a4a34', curve([(x, 0.57), (x + 0.005, 0.54), (x + 0.01, 0.52)], 0.006))
        cv.over('#2a4a34', ells([(x + 0.01, 0.52, 0.02, 0.008)]))
    # the crab-claw sail between two spars rising from the deck
    ax, ay = 0.53, 0.70
    t1, t2 = (0.20, 0.15), (0.86, 0.20)
    claw = [(ax, ay), t1, (0.27, 0.22), (0.40, 0.32), (0.55, 0.36), (0.70, 0.31), (0.80, 0.26), t2]
    sail = poly(cr(claw, 6, closed=True))
    shp(cv, sail, vgrad('#e2c48a', '#b08a52', 0.15, 0.70), bv=0.015, sh=0.35, ol=0.6, gloss=0.1, grad=0)
    cv.mul(lines([[(ax, ay), (0.20 + 0.66 * t, 0.18 + 0.12 * math.sin(math.pi * t))] for t in np.linspace(0.12, 0.88, 8)], 0.004) * sail, 0.3)
    shp(cv, lines([[(ax, ay), t1], [(ax, ay), t2]], 0.014), '#5a3a22', bv=0.003, sh=0.25, ol=0.55)
    # twin hulls joined by a deck with the voyagers, a pig and baskets
    back = poly([(0.14, 0.685), (0.20, 0.715), (0.80, 0.715), (0.88, 0.68), (0.84, 0.695), (0.18, 0.695)])
    shp(cv, back, '#5a3a22', bv=0.006, sh=0.3, ol=0.55)
    deck = poly([(0.18, 0.70), (0.84, 0.70), (0.86, 0.745), (0.16, 0.745)])
    shp(cv, deck, '#a87a48', bv=0.006, sh=0.3, ol=0.55)
    cv.mul(lines([[(0.20 + 0.04 * i, 0.70), (0.19 + 0.04 * i, 0.745)] for i in range(17)], 0.003) * deck, 0.35)
    for (x, top, robe) in ((0.30, '#c86a3a', None), (0.70, '#e0c080', None)):
        person(cv, x, 0.715, 0.17, d=1 if x < 0.5 else -1, legs=((60, -60), (60, -60)), arms=((60, 30), (30, 10)), top=top,
               skin='#8a5a3a', sleeve='none', hair='#1a1210', sh=0.2)
    pig = blob([(0.40, 0.70), (0.41, 0.675), (0.45, 0.668), (0.49, 0.675), (0.505, 0.69), (0.50, 0.705), (0.42, 0.708)])
    shp(cv, pig, '#7a5a4a', bv=0.006, sh=0.2, ol=0.55)
    shp(cv, lines([[(0.42, 0.70), (0.42, 0.712)], [(0.48, 0.70), (0.48, 0.712)]], 0.008), '#6a4a3a', bv=0.002, sh=0, ol=0.45)
    shp(cv, poly([(0.495, 0.672), (0.51, 0.664), (0.505, 0.68)]), '#6a4a3a', bv=0.002, sh=0, ol=0.45)
    for x in (0.56, 0.60):
        bk = rrect(x - 0.018, 0.675, x + 0.018, 0.705, 0.008)
        shp(cv, bk, '#c8a060', bv=0.004, sh=0.2, ol=0.55)
        cv.mul(lines([[(x - 0.018, 0.69), (x + 0.018, 0.69)]], 0.003) * bk, 0.4)
    front = poly(cr([(0.09, 0.735), (0.16, 0.79), (0.84, 0.79), (0.93, 0.725)], 6, closed=False) + [(0.86, 0.755), (0.16, 0.755)])
    shp(cv, front, vgrad('#7a5232', '#3e2614', 0.73, 0.79), bv=0.012, sh=0.4, ol=0.65, gloss=0.25, grad=0)
    cv.over('#e8d8b0', lines([[(0.16 + 0.06 * i, 0.765), (0.19 + 0.06 * i, 0.765)] for i in range(12)], 0.004) * front * 0.6)
    puffs(cv, [(0.08, 0.80, 0.03), (0.92, 0.79, 0.03), (0.30, 0.82, 0.03), (0.70, 0.82, 0.03)], '#ffffff', 0.5, soft=2.5)
    return fin(cv, 'jade')


@scene
def hz_shawnee_riflemen():
    cv = Canvas(8304)
    rng = cv.rng
    bg(cv, '#9ab8d0', '#f2e4c0', 0.0, 0.70)
    for (x, y, r, c) in ((0.10, 0.22, 0.22, '#d8962e'), (0.45, 0.16, 0.20, '#c8642a'), (0.85, 0.24, 0.24, '#e0b038'),
                         (0.30, 0.40, 0.16, '#b8482a'), (0.70, 0.42, 0.16, '#d0802a')):
        shp(cv, rect(x - 0.02, y, x + 0.02, 0.80), '#4a3424', bv=0.004, sh=0.15, ol=0.4)
        crown = ells([(x, y, r, r * 0.75), (x - r * 0.6, y + r * 0.3, r * 0.6, r * 0.45), (x + r * 0.6, y + r * 0.3, r * 0.6, r * 0.45)])
        shp(cv, crown, c, bv=0.04, sh=0.2, ol=0.4, gloss=0.1)
        fur(cv, rng, crown, 40, 0.025, 60, lighten(c, 0.25), w=0.006, jitter=80, k=0.5, box=(x - r * 1.3, y - r, x + r * 1.3, y + r))
    cv.over('#f2e8d0', band(-1, 0.80) * 0.35)
    ground(cv, 0.74, '#a8803a', '#5a4020', rough=0.35)
    P = person(cv, 0.60, 0.93, 0.74, d=-1, legs=((88, 0), (-8, -95)), arms=((72, 92), (48, 118)), lean=8, top='#b8302a',
               sleeve='long', legc='#6a4428', footc='#5a3a22', skin='#a8704a', hair='#1a1210')
    tm = P['torso']
    cv.over('#f4ead8', ells([(x, y, 0.006, 0.006) for (x, y) in spots_in(rng, tm, 40, (0.40, 0.40, 0.75, 0.75), minsep=0.02)]) * tm * 0.9)
    hx, hy = P['head']
    hr = P['hr']
    shp(cv, union(ell(hx + 0.004, hy - hr * 0.4, hr * 1.2, hr * 0.75), ell(hx + 0.004, hy - hr * 0.85, hr * 0.95, hr * 0.5)), '#2a5a9a',
        bv=0.008, sh=0.15, ol=0.6)
    cv.over('#e8c040', line([(hx - hr * 1.1, hy - hr * 0.5), (hx + hr * 1.1, hy - hr * 0.5)], 0.006) * 0.9)
    for (dx, ang) in ((0.01, -10), (0.02, 8)):
        fe = rot(ell(hx + dx, hy - hr * 1.8, hr * 0.22, hr * 0.9), ang, hx + dx, hy - hr * 1.2)
        shp(cv, fe, '#f2ece0', bv=0.004, sh=0.15, ol=0.55)
        cv.over('#2a2420', fe * vmask(hy - hr * 2.3, hy - hr * 2.7) * 0.9)
    h1, h2 = P['h1'], P['h2']
    L = math.hypot(h1[0] - h2[0], h1[1] - h2[1])
    ux, uy = (h1[0] - h2[0]) / L, (h1[1] - h2[1]) / L
    stock = limb([(h2[0] + ux * 0.05, h2[1] + uy * 0.05 + 0.01), (h2[0] - ux * 0.06, h2[1] - uy * 0.06 + 0.03)], [0.022, 0.034])
    barrel = line([(h2[0], h2[1]), (h1[0] + ux * 0.28, h1[1] + uy * 0.28)], 0.012)
    shp(cv, union(stock, line([(h2[0], h2[1] + 0.008), (h1[0] + ux * 0.10, h1[1] + uy * 0.10 + 0.006)], 0.018)), '#6a3e20', bv=0.004, sh=0.25, ol=0.6)
    shp(cv, barrel, '#5a5e64', bv=0.003, sh=0.2, ol=0.6, gloss=0.6)
    hand(cv, P, 'h1')
    hand(cv, P, 'h2')
    log = blade([(XMIN - 0.1, 0.87), (0.3, 0.86), (0.7, 0.855), (XMAX + 0.1, 0.87)], 0.17, 0.15)
    shp(cv, log, vgrad('#7a5a3a', '#3a2818', 0.77, 0.95), bv=0.05, sh=0.45, ol=0.65, gloss=0.15, grad=0)
    cv.mul(lines([[(x, 0.80), (x + 0.07, 0.93)] for x in np.arange(XMIN, XMAX, 0.07)], 0.004) * log, 0.35)
    shp(cv, limb([(0.20, 0.80), (0.16, 0.74), (0.12, 0.70)], [0.03, 0.02, 0.014]), '#5a4028', bv=0.004, sh=0.3, ol=0.55)
    cv.over('#d89a3a', ells([(0.20, 0.79, 0.015, 0.008), (0.85, 0.80, 0.016, 0.008), (0.65, 0.795, 0.014, 0.007)]) * 0.9)
    return fin(cv, 'jade')


@scene
def hz_stickball_players():
    cv = Canvas(8305)
    rng = cv.rng
    bg(cv, '#5a9ad8', '#e4f0f4', 0.0, 0.62, clouds=0.35)
    ridge(cv, [(XMIN, 0.60), (0.3, 0.58), (0.7, 0.60), (XMAX, 0.58)], '#5a8a4a', '#4a7a3a')
    crowd = []
    cols_ = ['#b8402a', '#e0c070', '#2a4a8a', '#f0ece0', '#6a3a2a', '#3a7a5a']
    for i in range(30):
        x = XMIN + (XMAX - XMIN) * i / 29 + (rng.random() - 0.5) * 0.02
        y = 0.645 + (rng.random() - 0.5) * 0.01
        c = cols_[int(rng.integers(0, len(cols_)))]
        cv.over(c, ell(x, y, 0.017, 0.028))
        cv.over('#7a4a30', ell(x, y - 0.035, 0.011, 0.012))
    ground(cv, 0.66, '#6aa83a', '#3a7a24', rough=0.3)
    grass(cv, rng, XMIN, XMAX, 0.72, 1.0, 140, 0.03, '#4a8a2a', w=0.005, k=0.6)
    ball = (0.50, 0.14)
    cv.mul(ell(0.36, 0.93, 0.08, 0.016, soft=3), 0.35)
    cv.mul(ell(0.66, 0.93, 0.08, 0.016, soft=3), 0.35)
    for (x, d, hipy, seed_c) in ((0.35, 1, 0.50, '#2a1a10'), (0.66, -1, 0.48, '#1a1210')):
        P = person(cv, 0, 0, 0.50, d=d, hip_at=(x, hipy), legs=((70, -75), (-30, -95)), arms=((150, 170), (135, 160)), lean=-6,
                   top='#9a6440', sleeve='none', skirt='#e8e0c8', hem=0.72, flare=0.02, skin='#9a6440', hair=seed_c, footc='#6a4a30')
        tm = P['torso']
        stripes_in(cv, tm, '#c82a1e', 0.04, 90, w=0.18, k=0.9)
        for hk in ('h1', 'h2'):
            hxk, hyk = P[hk]
            ex = ball[0] + (hxk - ball[0]) * 0.35
            ey = ball[1] + (hyk - ball[1]) * 0.35
            stick = line([(hxk, hyk + 0.02), (ex, ey)], 0.01)
            shp(cv, stick, '#8a6038', bv=0.002, sh=0.2, ol=0.55)
            cv.over('#3a2414', ring(ex, ey, 0.018, 0.018, 0.006) * 0.95)
            hand(cv, P, hk)
    shp(cv, ell(ball[0], ball[1], 0.022), '#7a4a26', bv=0.01, sh=0.3, ol=0.6, gloss=0.5)
    cv.over('#c89a6a', line([(ball[0] - 0.015, ball[1]), (ball[0] + 0.015, ball[1])], 0.003) * 0.7)
    return fin(cv, 'jade')


@scene
def hz_tlingit_armored_warriors():
    cv = Canvas(8306)
    rng = cv.rng
    bg(cv, '#7a8c94', '#d0d8d8', 0.0, 0.70)
    for i in range(12):
        x = XMIN + (XMAX - XMIN) * (i + 0.5) / 12 + (rng.random() - 0.5) * 0.05
        spruce(cv, x, 0.74, 0.34 + 0.2 * rng.random(), col='#3a4e48', k=0.5)
    mist(cv, 0.62, 0.12, '#dfe6e6', 0.55)
    ground(cv, 0.80, '#5a6248', '#3a4232', rough=0.3)
    wood = '#9a7a52'
    P = person(cv, 0.47, 0.95, 0.78, d=1, legs=((10, 0), (-10, 0)), arms=((130, 165), (-15, -5)), top=wood, sleeve='long',
               skirt='#c8a878', hem=0.45, flare=0.03, legc='#c8a878', footc='#6a5038', skin='#b07a52', hair='#1a1210', bulk=1.2,
               parts='LAlTa')
    tm = P['torso']
    stripes_in(cv, tm, '#5a4228', 0.022, 0, w=0.16, k=0.8)
    for k in range(4):
        y = P['hip'][1] - 0.05 - k * 0.05
        cv.over('#2a1a10', line([(P['hip'][0] - 0.12, y), (P['hip'][0] + 0.12, y)], 0.006) * tm * 0.9)
    hx, hy = P['head']
    hr = P['hr']
    collar = rrect(hx - hr * 1.5, hy - hr * 0.1, hx + hr * 1.5, hy + hr * 2.0, hr * 0.5)
    shp(cv, collar, '#a8845a', bv=0.012, sh=0.35, ol=0.6, gloss=0.2)
    cv.over('#16120e', union(ell(hx - hr * 0.6, hy + hr * 0.9, hr * 0.45, hr * 0.3), ell(hx + hr * 0.6, hy + hr * 0.9, hr * 0.45, hr * 0.3)) * collar * 0.9)
    cv.over('#b8261e', rect(hx - hr * 1.3, hy + hr * 1.55, hx + hr * 1.3, hy + hr * 1.75) * collar * 0.9)
    helm = ell(hx, hy - hr * 0.6, hr * 1.5, hr * 1.45)
    shp(cv, helm, '#b08a5a', bv=0.015, sh=0.3, ol=0.65, gloss=0.3)
    cv.over('#16120e', union(rot(ell(hx - hr * 0.6, hy - hr * 0.75, hr * 0.42, hr * 0.22), 15, hx - hr * 0.6, hy - hr * 0.75),
                             rot(ell(hx + hr * 0.6, hy - hr * 0.75, hr * 0.42, hr * 0.22), -15, hx + hr * 0.6, hy - hr * 0.75)))
    cv.over('#16120e', union(line([(hx - hr * 1.1, hy - hr * 1.15), (hx - hr * 0.2, hy - hr * 0.95)], 0.012),
                             line([(hx + hr * 1.1, hy - hr * 1.15), (hx + hr * 0.2, hy - hr * 0.95)], 0.012)))
    cv.over('#b8261e', poly([(hx - hr * 0.7, hy + hr * 0.05), (hx + hr * 0.7, hy + hr * 0.05), (hx + hr * 0.4, hy + hr * 0.3), (hx - hr * 0.4, hy + hr * 0.3)]))
    shp(cv, poly([(hx - hr * 0.15, hy - hr * 0.6), (hx + hr * 0.15, hy - hr * 0.6), (hx + hr * 0.25, hy - hr * 0.15), (hx - hr * 0.25, hy - hr * 0.15)]),
        '#c09a6a', bv=0.004, sh=0.2, ol=0.5)
    cv.over('#2a7a78', arc(hx, hy - hr * 0.6, hr * 1.3, hr * 1.25, 200, 340, 0.008) * 0.8)
    h1 = P['h1']
    club = limb([(h1[0] - 0.02, h1[1] + 0.05), (h1[0] + 0.03, h1[1] - 0.12), (h1[0] + 0.05, h1[1] - 0.17)], [0.02, 0.04, 0.05])
    shp(cv, club, '#5a3a24', bv=0.008, sh=0.3, ol=0.6, gloss=0.3)
    cv.over('#16120e', ell(h1[0] + 0.04, h1[1] - 0.15, 0.01, 0.006))
    hand(cv, P)
    return fin(cv, 'jade')


@scene
def hz_mikmaq_moose_hunters():
    cv = Canvas(8307)
    rng = cv.rng
    bg(cv, '#9aaccc', '#e8eef4', 0.0, 0.66, clouds=0.3)
    for i in range(10):
        x = XMIN + (XMAX - XMIN) * (i + 0.5) / 10 + (rng.random() - 0.5) * 0.05
        spruce(cv, x, 0.70, 0.30 + 0.18 * rng.random(), col='#2e5048', snow='#f4f8fc', k=0.6)
    for (x, b, s_) in ((0.08, 0.86, 0.62), (0.92, 0.84, 0.58)):
        spruce(cv, x, b, s_, col='#24443c', snow='#f4f8fc')
    snow = band(0.68, 1.1, 1.0)
    cv.over(vgrad('#eef4fa', '#c8d6e8', 0.68, 1.0), snow)
    cv.mul(np.clip((noise(rng, 6, 3) - 0.5) * 2, 0, 1) * snow, 0.1)
    tracks = []
    for i in range(5):
        x, y = 0.66 + i * 0.065, 0.92 - i * 0.045
        for sx in (-1, 1):
            tracks.append((x + sx * 0.007, y, 0.006, 0.013))
    cv.mul(ells(tracks), 0.35)
    for sx, ang in ((0.45, -8), (0.52, 4)):
        pass
    P = person(cv, 0.44, 0.86, 0.60, d=1, legs=((24, 2), (-24, -18)), arms=((25, 35), (-20, -10)), top='#8a5a34', sleeve='long',
               skirt='#8a5a34', hem=0.55, flare=0.03, legc='#6a4428', footc='#4a3020', skin='#b07a52', hair='#1a1210')
    tm = P['torso']
    cv.over('#e0c8a0', lines([[(P['hip'][0] - 0.10, P['hip'][1] + 0.01 + 0.015 * k), (P['hip'][0] + 0.10, P['hip'][1] + 0.01 + 0.015 * k)] for k in range(1)], 0.008) * P['skirt'] * 0.8)
    a1, a2 = P['ankle1'], P['ankle2']
    for (ax_, ay_, rot_) in ((a2[0], a2[1] + 0.02, -6), (a1[0], a1[1] + 0.02, 4)):
        shoe = rot(ell(ax_ + 0.02, ay_, 0.095, 0.028), rot_, ax_, ay_)
        shp(cv, shoe, '#c8a070', bv=0.006, sh=0.3, ol=0.6)
        cv.over('#5a3a22', rot(lines([[(ax_ - 0.06 + 0.02 * k, ay_ - 0.02), (ax_ - 0.04 + 0.02 * k, ay_ + 0.02)] for k in range(7)], 0.003), rot_, ax_, ay_) * shoe * 0.6)
        cv.over('#5a3a22', ring(ax_ + 0.02, ay_, 0.08, 0.02, 0.004) * shoe * 0.5)
    hx, hy = P['head']
    hr = P['hr']
    shp(cv, union(ell(hx - 0.002, hy - hr * 0.5, hr * 1.1, hr * 0.7), poly([(hx - hr * 0.8, hy - hr * 0.8), (hx - hr * 0.1, hy - hr * 2.0), (hx + hr * 0.6, hy - hr * 0.9)])),
        '#3a3a5a', bv=0.006, sh=0.15, ol=0.6)
    sh2 = P['sh2']
    bow = curve([(sh2[0] - 0.08, sh2[1] - 0.16), (sh2[0] - 0.02, sh2[1] + 0.02), (sh2[0] + 0.10, sh2[1] + 0.20)], 0.012)
    shp(cv, bow, '#6a4428', bv=0.003, sh=0.25, ol=0.55)
    cv.over('#e8e0d0', line([(sh2[0] - 0.08, sh2[1] - 0.16), (sh2[0] + 0.10, sh2[1] + 0.20)], 0.003) * 0.8)
    return fin(cv, 'jade')


@scene
def hz_raised_field_farmers():
    cv = Canvas(8308)
    rng = cv.rng
    bg(cv, '#2a62b8', '#cfe2f2', 0.0, 0.56)
    K.mountains(cv, 0.56, '#7a8aa8', n=3, height=0.30, snow=True)
    ground(cv, 0.55, '#7a6a48', '#5a4a30', rough=0.3, haze='#cfe2f2', hz=0.5)
    vx, vy = 0.62, 0.50
    for i in range(-7, 9):
        x0 = 0.5 + i * 0.14
        a_ = (vx + (x0 - vx) * 0.0, vy)
        wpoly = poly([(vx + (x0 - 0.035 - vx) * 0.08, 0.555), (vx + (x0 + 0.035 - vx) * 0.08, 0.555), (x0 + 0.035, 1.05), (x0 - 0.035, 1.05)])
        cv.over(vgrad('#c8dcec', '#7a9ab8', 0.55, 1.0), wpoly)
        cv.add('#ffffff', wpoly * 0.15)
    leaves = []
    for j in range(40):
        t = 0.05 + 0.95 * rng.random()
        i = int(rng.integers(-6, 8))
        x0 = 0.5 + (i + 0.5) * 0.14
        y = 0.555 + (1.05 - 0.555) * t
        x = vx + (x0 - vx) * (0.08 + 0.92 * t)
        r = 0.006 + 0.022 * t
        leaves.append((x, y, r, r * 0.7))
    lm = ells(leaves)
    shp(cv, lm, '#4a8a34', bv=0.006, sh=0.25, ol=0.45, gloss=0.2)
    person(cv, 0.80, 0.70, 0.30, d=-1, legs=((30, 0), (-20, -5)), arms=((80, 70), (60, 50)), lean=35, top='#2a6a8a', sleeve='long',
           skirt='#2a6a8a', hem=0.6, legc='#3a2a20', skin='#9a6440', hair='#1a1210')
    P = person(cv, 0.40, 0.95, 0.66, d=1, legs=((30, 5), (-18, -8)), arms=((60, 40), (85, 60)), lean=22, top='#b82a24', sleeve='long',
               skirt='#b82a24', hem=0.62, flare=0.05, bulk=1.25, legc='#2a2420', footc='#3a2a1e', skin='#9a6440', hair=None)
    sk = P['skirt']
    stripes_in(cv, union(sk, P['torso']), '#f0c040', 0.06, 0, w=0.08, k=0.85)
    hx, hy = P['head']
    hr = P['hr']
    cap = union(ell(hx - 0.004, hy - hr * 0.35, hr * 1.12, hr * 0.85) * band(-1, hy + hr * 0.1), poly([(hx - hr, hy - hr * 0.5), (hx - hr * 0.2, hy - hr * 2.0), (hx + hr * 0.6, hy - hr * 0.8)]),
                ell(hx - hr * 0.95, hy + hr * 0.45, hr * 0.28, hr * 0.5))
    shp(cv, cap, '#e8d8b0', bv=0.006, sh=0.15, ol=0.6)
    stripes_in(cv, cap, '#c82a24', 0.025, 90, w=0.2, k=0.8)
    h1, h2 = P['h1'], P['h2']
    shaft_top = (h2[0] - 0.08, h2[1] - 0.14)
    blade_pt = (h1[0] + 0.10, 0.97)
    shp(cv, line([shaft_top, blade_pt], 0.014), '#7a5634', bv=0.003, sh=0.25, ol=0.55)
    shp(cv, poly([(blade_pt[0] - 0.01, blade_pt[1] - 0.06), (blade_pt[0] + 0.02, blade_pt[1] - 0.05), (blade_pt[0] + 0.025, blade_pt[1]),
                  (blade_pt[0] - 0.005, blade_pt[1] + 0.005)]), '#8a8a84', bv=0.004, sh=0.2, ol=0.55, gloss=0.4)
    hand(cv, P, 'h1')
    hand(cv, P, 'h2')
    return fin(cv, 'jade')


@scene
def hz_marajoara_potters():
    cv = Canvas(8309)
    rng = cv.rng
    bg(cv, '#7ab0d8', '#eef0dc', 0.0, 0.62)
    cv.over('#3a7a6a', band(0.56, 0.64) * 0.7)
    roof = poly([(XMIN - 0.1, 0.0), (XMAX + 0.1, 0.0), (XMAX + 0.1, 0.12), (0.5, 0.20), (XMIN - 0.1, 0.12)])
    shp(cv, roof, '#b8904a', bv=0.02, sh=0.45, ol=0.6)
    fur(cv, rng, roof, 120, 0.04, 100, '#7a5a2a', w=0.005, jitter=15, k=0.6, box=(XMIN, 0.0, XMAX, 0.2))
    shp(cv, lines([[(0.06, 0.12), (0.06, 0.64)], [(0.94, 0.12), (0.94, 0.64)]], 0.02), '#6a4a2a', bv=0.004, sh=0.25, ol=0.5)
    ground(cv, 0.62, '#b8885a', '#7a5434', rough=0.3)
    mat = poly([(0.06, 0.92), (0.14, 0.76), (0.62, 0.76), (0.64, 0.92)])
    shp(cv, mat, '#d8c08a', bv=0.006, sh=0.3, ol=0.55)
    cv.mul(lines([[(0.08 + 0.04 * i, 0.92), (0.14 + 0.035 * i, 0.76)] for i in range(14)], 0.004) * mat, 0.3)
    for (x, y, r) in ((0.15, 0.87, 0.045), (0.27, 0.885, 0.04)):
        bw = ell(x, y, r, r * 0.55) * band(y - 0.005, 1.0)
        shp(cv, union(bw, ell(x, y, r, r * 0.25)), '#f2ece0', bv=0.008, sh=0.3, ol=0.6)
        cv.over('#b8321e', line([(x - r * 0.9, y + r * 0.15), (x + r * 0.9, y + r * 0.15)], 0.006) * bw * 0.9)
        cv.over('#3a2418', ell(x, y, r * 0.85, r * 0.18))
    # the urn being painted
    urn = blob([(0.60, 0.36), (0.59, 0.40), (0.61, 0.44), (0.55, 0.52), (0.53, 0.64), (0.56, 0.75), (0.66, 0.82), (0.76, 0.82),
                (0.86, 0.75), (0.89, 0.64), (0.87, 0.52), (0.81, 0.44), (0.83, 0.40), (0.82, 0.36)])
    shp(cv, urn, hgrad('#fbf6ea', '#c8bea8', 0.54, 0.89), bv=0.04, sh=0.45, ol=0.65, gloss=0.25, grad=0)
    shp(cv, ell(0.71, 0.365, 0.105, 0.02), '#3a2418', bv=0.003, sh=0, ol=0.5)
    sp = spiral_pts(0.73, 0.64, 0.006, 0.06, 1.5, sq=0.85)
    cv.over('#b8321e', line(sp, 0.011) * urn)
    cv.over('#1a1210', lines([[(0.56, 0.54), (0.86, 0.54)], [(0.56, 0.76), (0.86, 0.76)]], 0.01) * urn * 0.9)
    face = union(rect(0.65, 0.43, 0.77, 0.443), rect(0.704, 0.435, 0.716, 0.49))
    shp(cv, face, '#f8f2e4', bv=0.004, sh=0.25, ol=0.5)
    cv.over('#1a1210', ells([(0.67, 0.46, 0.016, 0.007), (0.75, 0.46, 0.016, 0.007)]))
    P = person(cv, 0.33, 0.86, 0.52, d=1, legs=((92, -88), (88, -92)), arms=((70, 100), (35, 60)), lean=12, top='#8a5a3a',
               sleeve='none', skirt='#f0e8d8', hem=0.75, flare=0.02, skin='#8a5a3a', hair='#141010')
    stripes_in(cv, P['torso'], '#b8321e', 0.045, 90, w=0.15, k=0.85)
    hx, hy = P['head']
    cv.over('#141010', limb([(hx - 0.02, hy - 0.01), (hx - 0.04, hy + 0.08)], [0.03, 0.02]) * 0.95)
    h1 = P['h1']
    brush_tip = (0.585, 0.60)
    shp(cv, line([h1, brush_tip], 0.008), '#6a4a2a', bv=0.002, sh=0.2, ol=0.5)
    cv.over('#b8321e', ell(brush_tip[0], brush_tip[1], 0.008, 0.008))
    hand(cv, P)
    cv.over('#e8e0c8', ells([(P['sh1'][0] + 0.01 * k, P['sh1'][1] + 0.01, 0.006, 0.006) for k in range(-3, 3)]) * 0.9)
    return fin(cv, 'jade')


@scene
def hz_paracas_healers():
    cv = Canvas(8310)
    rng = cv.rng
    bg(cv, '#8ab0d0', '#f4ead2', 0.0, 0.60)
    ridge(cv, [(XMIN, 0.58), (0.0, 0.48), (0.25, 0.54), (0.55, 0.44), (0.85, 0.52), (XMAX, 0.50)], '#d0a870', '#b8905a', bv=0.01, ol=0.3)
    ground(cv, 0.62, '#e2c896', '#b8966a', rough=0.3)
    mat = poly([(0.04, 0.90), (0.12, 0.70), (0.90, 0.70), (0.96, 0.90)])
    shp(cv, mat, '#c8b070', bv=0.006, sh=0.35, ol=0.55)
    cv.mul(lines([[(0.12 + 0.03 * i, 0.70), (0.06 + 0.032 * i, 0.90)] for i in range(28)], 0.004) * mat, 0.3)
    # the patient, lying under a striped blanket
    blanket = blob([(0.30, 0.78), (0.34, 0.72), (0.60, 0.70), (0.84, 0.72), (0.88, 0.78), (0.84, 0.83), (0.40, 0.84), (0.31, 0.82)])
    shp(cv, blanket, '#2a3a7a', bv=0.02, sh=0.4, ol=0.6, gloss=0.2)
    stripes_in(cv, blanket, '#c8a040', 0.06, 0, w=0.12, k=0.85)
    stripes_in(cv, blanket, '#b8321e', 0.06, 0, w=0.06, k=0.85, phase=0.5)
    headm = ell(0.25, 0.77, 0.045, 0.04)
    shp(cv, headm, '#9a6440', bv=0.01, sh=0.3, ol=0.6)
    shp(cv, ell(0.22, 0.76, 0.035, 0.04), '#141010', bv=0.004, sh=0, ol=0.5)
    cv.over('#2a1a10', ell(0.27, 0.755, 0.005, 0.004))
    # the healer, kneeling at the patient's head
    P = person(cv, 0.40, 0.70, 0.50, d=-1, legs=((92, -88), (85, -95)), arms=((60, 25), (45, 10)), lean=18, top='#26326e',
               sleeve='long', skirt='#26326e', hem=0.3, flare=0.04, bulk=1.2, skin='#9a6440', hair='#141010')
    stripes_in(cv, union(P['torso'], P['skirt']), '#c8a040', 0.09, 0, w=0.06, k=0.8)
    hand(cv, P, 'h1')
    cloth = rot(rrect(0.58, 0.86, 0.90, 0.95, 0.008), -4, 0.74, 0.905)
    shp(cv, cloth, '#efe4c8', bv=0.006, sh=0.35, ol=0.55)
    herbs = lines([[(0.62, 0.91), (0.74, 0.885)], [(0.62, 0.915), (0.74, 0.905)], [(0.63, 0.92), (0.75, 0.925)]], 0.012)
    shp(cv, herbs, '#4a8a3a', bv=0.003, sh=0.2, ol=0.5)
    shp(cv, ells([(0.75, 0.885, 0.02, 0.01), (0.755, 0.905, 0.02, 0.01), (0.76, 0.925, 0.018, 0.009)]), '#6aaa4a', bv=0.004, sh=0, ol=0.45)
    cv.over('#c8a040', rect(0.645, 0.895, 0.655, 0.93) * 0.9)
    blade_ = poly([(0.80, 0.915), (0.86, 0.895), (0.875, 0.905), (0.82, 0.93)])
    shp(cv, blade_, '#141418', bv=0.004, sh=0.2, ol=0.5, gloss=0.8)
    return fin(cv, 'jade')


@scene
def hz_igbo_ukwu_bronzecasters():
    cv = Canvas(8311)
    rng = cv.rng
    K.interior(cv, '#2a120a', '#7a3a1e', cx=0.30, cy=0.55)
    ground(cv, 0.72, '#9a4424', '#4a1a0c', rough=0.3)
    cv.add('#ff9040', ell(0.27, 0.66, 0.30, 0.25, soft=10) * 0.4)
    # furnace with its goatskin bellows
    for (x, y) in ((0.10, 0.70), (0.17, 0.72)):
        bag = blob([(x - 0.05, y), (x - 0.04, y - 0.07), (x, y - 0.09), (x + 0.04, y - 0.07), (x + 0.05, y), (x, y + 0.02)])
        shp(cv, bag, '#8a6a4a', bv=0.02, sh=0.35, ol=0.6)
        shp(cv, line([(x, y - 0.09), (x - 0.01, y - 0.17)], 0.012), '#5a3a22', bv=0.003, sh=0.2, ol=0.5)
    shp(cv, line([(0.18, 0.72), (0.25, 0.75)], 0.016), '#6a3a22', bv=0.003, sh=0.2, ol=0.5)
    furn = ell(0.31, 0.78, 0.11, 0.12) * band(-1, 0.78)
    shp(cv, furn, '#8a3c22', bv=0.03, sh=0.4, ol=0.6)
    mouth = ell(0.31, 0.74, 0.045, 0.035)
    cv.over('#ffb040', mouth)
    cv.add('#fff0a0', ell(0.31, 0.745, 0.025, 0.018) * 0.9)
    cv.glow(mouth, '#ff8a2a', 0.06, 0.8)
    K.flame(cv, 0.31, 0.665, 0.07, glow=True)
    # mould fragments
    for (x, y, a0) in ((0.55, 0.86, 0), (0.70, 0.88, 40), (0.47, 0.90, 70)):
        fr = rot(poly([(x - 0.04, y), (x - 0.02, y - 0.03), (x + 0.03, y - 0.025), (x + 0.04, y + 0.01)]), a0, x, y)
        shp(cv, fr, '#b06a44', bv=0.008, sh=0.35, ol=0.55)
    P = person(cv, 0.66, 0.86, 0.62, d=-1, legs=((95, -30), (60, -110)), arms=((115, 60), (105, 50)), lean=10, top='#5a3a26',
               sleeve='none', skirt='#e8dcc0', hem=0.62, flare=0.03, skin='#5a3a26', hair='#141010')
    h1, h2 = P['h1'], P['h2']
    vx, vy = (h1[0] + h2[0]) / 2 - 0.01, (h1[1] + h2[1]) / 2 - 0.03
    ves = blob([(vx - 0.04, vy - 0.07), (vx + 0.04, vy - 0.07), (vx + 0.045, vy - 0.03), (vx + 0.07, vy + 0.01), (vx + 0.05, vy + 0.06),
                (vx - 0.05, vy + 0.06), (vx - 0.07, vy + 0.01), (vx - 0.045, vy - 0.03)])
    shp(cv, ves, hgrad('#f0c870', '#8a5a24', vx - 0.07, vx + 0.07), bv=0.025, sh=0.4, ol=0.6, gloss=0.7, grad=0)
    cv.add('#fff0c0', ves * ell(vx - 0.02, vy - 0.02, 0.025, 0.03, soft=3) * 0.5)
    hand(cv, P, 'h1')
    hand(cv, P, 'h2')
    rimlight(cv, P['torso'], '#ffb060', -0.006, 0.0, 0.5)
    return fin(cv, 'jade')


@scene
def hz_kuba_mask_dancers():
    cv = Canvas(8312)
    rng = cv.rng
    bg(cv, '#d8a860', '#f4e0b0', 0.0, 0.66)
    for i in range(14):
        x = XMIN + (XMAX - XMIN) * (i + 0.5) / 14 + (rng.random() - 0.5) * 0.03
        h = 0.20 + 0.06 * rng.random()
        cv.over('#4a3020', union(ell(x, 0.70 - h, 0.022, 0.024), rrect(x - 0.035, 0.72 - h + 0.02, x + 0.035, 0.80, 0.02)) * 0.85)
    ground(cv, 0.74, '#b8885a', '#7a5434', rough=0.3)
    P = person(cv, 0.50, 0.95, 0.70, d=1, legs=((60, -30), (-8, 0)), arms=((110, 150), (-110, -70)), lean=-4, top='#7a5a3a',
               sleeve='short', skirt='#c8a070', hem=0.5, flare=0.08, bulk=1.15, legc='#4a3020', footc='#3a2414', skin='#4a3020',
               hair=None, parts='LAlTa')
    sk = P['skirt']
    pat = Z()
    hip = P['hip']
    for i in range(-3, 4):
        for j in range(3):
            x, y = hip[0] + i * 0.035, hip[1] + 0.04 + j * 0.045
            pat = union(pat, poly([(x, y - 0.015), (x + 0.015, y), (x, y + 0.015), (x - 0.015, y)]))
    cv.over('#2a1a10', pat * sk * 0.85)
    cv.over('#a8401e', stripes_mask(sk, 0.05, 0) * 0.6)
    tm = P['torso']
    cv.over('#f2ece0', lines([[(P['sh2'][0], P['sh2'][1]), (hip[0] + 0.05, hip[1] - 0.02)]], 0.014) * tm * 0.9)
    hx, hy = P['head']
    hr = P['hr']
    helm = ell(hx, hy - hr * 0.2, hr * 1.5, hr * 1.55)
    shp(cv, helm, '#6a4428', bv=0.015, sh=0.3, ol=0.65, gloss=0.2)
    trunk = limb(cr([(hx - hr * 0.2, hy - hr * 1.5), (hx + hr * 0.6, hy - hr * 2.6), (hx + hr * 1.8, hy - hr * 2.7), (hx + hr * 2.4, hy - hr * 2.1)], 5, closed=False),
                 [w for w in np.linspace(hr * 1.0, hr * 0.5, 16)])
    shp(cv, trunk, '#6a4428', bv=0.012, sh=0.3, ol=0.65, gloss=0.2)
    beads = union(helm, trunk)
    stripes_in(cv, beads, '#2a6ac8', hr * 0.9, 90, w=0.3, k=0.9)
    cw = spots_in(rng, beads, 30, (hx - hr * 1.6, hy - hr * 2.9, hx + hr * 2.6, hy + hr * 1.4), minsep=hr * 0.35)
    cv.over('#f6f2e8', ells([(x, y, hr * 0.16, hr * 0.11) for (x, y) in cw]) * beads)
    face = ell(hx + hr * 0.2, hy, hr * 0.9, hr * 0.85)
    shp(cv, face, '#8a5a34', bv=0.01, sh=0.1, ol=0.5)
    cv.over('#f6f2e8', union(ell(hx - hr * 0.1, hy - hr * 0.15, hr * 0.28, hr * 0.12), ell(hx + hr * 0.5, hy - hr * 0.15, hr * 0.28, hr * 0.12)))
    cv.over('#141010', union(rect(hx - hr * 0.3, hy - hr * 0.17, hx + hr * 0.1, hy - hr * 0.13), rect(hx + hr * 0.3, hy - hr * 0.17, hx + hr * 0.7, hy - hr * 0.13)))
    cv.over('#f6f2e8', rect(hx + hr * 0.05, hy + hr * 0.35, hx + hr * 0.4, hy + hr * 0.55))
    return fin(cv, 'jade')


def stripes_mask(m, period, ang, w=0.3):
    a = math.radians(ang)
    t = (XN * math.cos(a) + YN * math.sin(a)) / period
    fr = np.abs((t % 1.0) - 0.5) * 2.0
    return np.clip((w - fr) / 0.15 + 0.5, 0, 1) * m


@scene
def hz_buganda_war_canoe():
    cv = Canvas(8313)
    rng = cv.rng
    bg(cv, '#4a92d8', '#e4f2f4', 0.0, 0.50, clouds=0.3)
    ridge(cv, [(XMIN, 0.50), (0.2, 0.47), (0.6, 0.49), (XMAX, 0.46)], '#6a9a6a', '#7aa87a')
    lake = band(0.50, 1.1, 1.0)
    cv.over(vgrad('#5aa4e0', '#1e5aa8', 0.50, 1.0), lake)
    cv.add('#ffffff', lake * np.clip((np.sin(YN * 120 + noise(rng, 7, 2) * 5) - 0.85) * 4, 0, 1) * 0.3)
    paddles = []
    rowers = []
    for row, (yb, k) in enumerate(((0.635, 0.75), (0.665, 1.0))):
        for i in range(8):
            x = 0.20 + i * 0.07 + row * 0.02
            rowers.append((x, yb, k))
            paddles.append((x, yb, k))
    for (x, yb, k) in rowers:
        if k < 1.0:
            cv.over(darken('#5a3a24', 0.35), union(ell(x, yb - 0.075, 0.016, 0.018), rrect(x - 0.022, yb - 0.06, x + 0.022, yb + 0.01, 0.01)))
    for (x, yb, k) in paddles:
        if k < 1.0:
            cv.over('#3a2414', line([(x + 0.01, yb - 0.05), (x - 0.04, yb + 0.12)], 0.007) * 0.8)
    hull = poly(cr([(0.05, 0.63), (0.12, 0.69), (0.50, 0.72), (0.80, 0.70), (0.88, 0.62)], 6, closed=False) + [(0.82, 0.655), (0.50, 0.675), (0.12, 0.655)])
    prow = poly(cr([(0.80, 0.70), (0.86, 0.64), (0.90, 0.52), (0.89, 0.42), (0.93, 0.40), (0.94, 0.52), (0.90, 0.66), (0.84, 0.72)], 4, closed=False))
    for (x, yb, k) in rowers:
        if k >= 1.0:
            shp(cv, union(ell(x, yb - 0.075, 0.017, 0.019), rrect(x - 0.024, yb - 0.06, x + 0.024, yb + 0.01, 0.01)), '#5a3a24', bv=0.006,
                sh=0.25, ol=0.55)
    shp(cv, union(hull, prow), vgrad('#6a4428', '#2e1a0e', 0.40, 0.72), bv=0.012, sh=0.4, ol=0.65, gloss=0.25, grad=0)
    cv.over('#c8a060', curve([(0.06, 0.635), (0.30, 0.66), (0.60, 0.665), (0.82, 0.655)], 0.006) * 0.8)
    for (x, yb, k) in paddles:
        if k >= 1.0:
            shp(cv, line([(x + 0.012, yb - 0.04), (x - 0.045, yb + 0.12)], 0.009), '#7a5234', bv=0.002, sh=0.2, ol=0.5)
            shp(cv, ell(x - 0.045, yb + 0.125, 0.012, 0.022), '#7a5234', bv=0.003, sh=0, ol=0.5)
            puffs(cv, [(x - 0.05, yb + 0.15, 0.02)], '#ffffff', 0.6, soft=2.0)
    horns = lines([[(0.91, 0.42), (0.87, 0.34), (0.85, 0.27)], [(0.93, 0.41), (0.96, 0.33), (0.95, 0.26)]], 0.012)
    shp(cv, horns, '#3a2a1e', bv=0.003, sh=0.25, ol=0.55)
    cv.over('#f4f0e6', line([(0.05, 0.75), (0.85, 0.75)], 0.008) * 0.5)
    return fin(cv, 'jade')


def rider(cv, Hd, s, top, skin, d=1, arms=((60, 40), (30, 20)), skirt=None, hem=0.4, hair=None, lean=0.0, sleeve='long'):
    sx, sy = Hd['saddle']
    return person(cv, 0, 0, s, d=d, hip_at=(sx + d * 0.005, sy - 0.012), legs=((58, -12), (58, -12)), arms=arms, top=top,
                  skirt=skirt if skirt is not None else top, hem=hem, flare=0.02, sleeve=sleeve, skin=skin, hair=hair, parts='AlTaH',
                  lean=lean)


@scene
def hz_mossi_cavalry():
    cv = Canvas(8314)
    rng = cv.rng
    bg(cv, '#e8b070', '#f8e6b4', 0.0, 0.66)
    ground(cv, 0.66, '#d8b05a', '#a87a34', rough=0.35)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 120, 0.04, '#b88a3a', w=0.005, k=0.7)
    puffs(cv, [(0.92, 0.66, 0.10), (0.80, 0.58, 0.12), (0.98, 0.54, 0.10), (0.70, 0.70, 0.08)], '#c86a3a', 0.55, soft=6.0)
    H2 = horse(cv, 0.78, 0.74, 0.17, d=-1, col='#5a3a24', pose='gallop', tail='stream', lift=0.02)
    R2 = rider(cv, H2, 0.24, '#2a3488', '#4a3020', d=-1, arms=((100, 130), (40, 60)), lean=10)
    pole(cv, (R2['h1'][0] + 0.03, R2['h1'][1] + 0.06), (R2['h1'][0] - 0.06, R2['h1'][1] - 0.18), 0.008, '#6a4a2a', tip=True, tiplen=0.035)
    puffs(cv, [(0.80, 0.78, 0.07), (0.70, 0.74, 0.06)], '#c87a4a', 0.45, soft=6.0)
    H = horse(cv, 0.47, 0.93, 0.30, d=-1, col='#8a5a34', pose='gallop', tail='stream', lift=0.03)
    M = H['M']
    cv.over('#b8261e', lines([[M(0.64, 1.44), M(0.80, 1.16), M(0.92, 1.08)], [M(0.30, 1.05), M(0.56, 0.80)]], 0.012) * 0.9)
    shp(cv, poly(MP(M, [(-0.32, 1.03), (0.16, 1.03), (0.12, 0.74), (-0.28, 0.74)])), '#e8c040', bv=0.008, sh=0.25, ol=0.55)
    R = rider(cv, H, 0.42, '#24307e', '#4a3020', d=-1, arms=((110, 140), (35, 50)), lean=12)
    sx_, sy_ = H['saddle']
    flow = poly([(sx_ + 0.02, sy_ - 0.14), (sx_ + 0.14, sy_ - 0.10), (sx_ + 0.22, sy_ - 0.02), (sx_ + 0.10, sy_ + 0.02)])
    shp(cv, flow, '#1c2668', bv=0.008, sh=0.3, ol=0.55)
    hx, hy = R['head']
    hr = R['hr']
    shp(cv, union(ell(hx, hy - hr * 0.4, hr * 1.15, hr * 0.8), limb([(hx + hr * 0.8, hy - hr * 0.2), (hx + hr * 2.2, hy + hr * 0.3)], [hr * 0.6, hr * 0.3])),
        '#3a46a0', bv=0.006, sh=0.15, ol=0.6)
    h1 = R['h1']
    pole(cv, (h1[0] + 0.06, h1[1] + 0.10), (h1[0] - 0.10, h1[1] - 0.26), 0.012, '#6a4a2a', tip=True, tiplen=0.05)
    hand(cv, R)
    return fin(cv, 'jade')


@scene
def hz_elamite_archers():
    cv = Canvas(8315)
    rng = cv.rng
    bg(cv, '#9ac0d8', '#f2ead0', 0.0, 0.66)
    water = band(0.66, 1.1, 1.0)
    cv.over(vgrad('#7aa0a8', '#3a6a70', 0.66, 1.0), water)
    reeds(cv, rng, XMIN, XMAX, 0.70, 0.40, 60, '#8a9a4a', '#a87a3a', w=0.008)
    ground(cv, 0.84, '#b89a6a', '#7a6040', rough=0.3)
    reeds(cv, rng, 0.78, XMAX, 0.92, 0.45, 14, '#7a8a3a', '#9a6a2a', w=0.01)
    P = person(cv, 0.40, 0.95, 0.70, d=1, legs=((14, 0), (-14, 0)), arms=((88, 92), (92, -100)), top='#22347a', sleeve='long',
               skirt='#22347a', hem=0.08, flare=0.05, skin='#a8784e', hair='#1a1210', footc='#4a3020')
    pat = union(P['torso'], P['skirt'])
    dots = spots_in(rng, pat, 40, (0.2, 0.3, 0.7, 0.95), minsep=0.03)
    cv.over('#d8a040', ells([(x, y, 0.008, 0.008) for (x, y) in dots]) * pat * 0.95)
    cv.over('#d8a040', lines([[(P['hip'][0] - 0.12, P['ankle1'][1] - 0.03), (P['hip'][0] + 0.15, P['ankle1'][1] - 0.03)]], 0.012) * pat * 0.9)
    hx, hy = P['head']
    hr = P['hr']
    cv.over('#d8a040', rect(hx - hr * 1.05, hy - hr * 0.55, hx + hr * 1.0, hy - hr * 0.3) * ell(hx, hy, hr * 1.1, hr * 1.1))
    shp(cv, limb([(hx - hr * 0.9, hy - hr * 0.1), (hx - hr * 1.2, hy + hr * 1.2)], [hr * 0.7, hr * 0.5]), '#1a1210', bv=0.004, sh=0, ol=0.5)
    sh2 = P['sh2']
    quiver = rot(rrect(sh2[0] - 0.13, sh2[1] - 0.03, sh2[0] - 0.08, sh2[1] + 0.22, 0.01), -25, sh2[0] - 0.1, sh2[1] + 0.1)
    shp(cv, quiver, '#a8742e', bv=0.006, sh=0.3, ol=0.55)
    h1, h2 = P['h1'], P['h2']
    bx = h1[0]
    bow = curve([(bx - 0.03, h1[1] - 0.22), (bx + 0.035, h1[1] - 0.14), (bx + 0.005, h1[1] - 0.06), (bx, h1[1]), (bx + 0.005, h1[1] + 0.06),
                 (bx + 0.035, h1[1] + 0.14), (bx - 0.03, h1[1] + 0.22)], 0.013)
    shp(cv, bow, '#6a3a1e', bv=0.003, sh=0.25, ol=0.55)
    cv.over('#efe6d0', lines([[(bx - 0.03, h1[1] - 0.22), h2, (bx - 0.03, h1[1] + 0.22)]], 0.003) * 0.9)
    shp(cv, line([(h2[0] - 0.02, h2[1]), (bx + 0.06, h1[1])], 0.006), '#c8a060', bv=0.001, sh=0.1, ol=0.45)
    shp(cv, poly([(bx + 0.06, h1[1] - 0.008), (bx + 0.085, h1[1]), (bx + 0.06, h1[1] + 0.008)]), '#b08a4a', bv=0.002, sh=0, ol=0.45)
    hand(cv, P, 'h1')
    hand(cv, P, 'h2')
    return fin(cv, 'jade')


@scene
def hz_urartian_horsemen():
    cv = Canvas(8316)
    rng = cv.rng
    bg(cv, '#5a86c0', '#e2ecf2', 0.0, 0.66, clouds=0.25)
    K.mountains(cv, 0.66, '#5a7aa8', n=4, height=0.30, snow=True)
    ground(cv, 0.66, '#9a9a5a', '#6a6a3a', rough=0.35, haze='#e2ecf2', hz=0.4)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 120, 0.04, '#7a7a3a', w=0.005, k=0.7)
    H = horse(cv, 0.50, 0.93, 0.33, d=1, col='#8a4a24', mane='#1a100a', pose='walk', tail='hang', socks=False)
    M = H['M']
    cv.over('#c8902a', lines([[M(0.62, 1.44), M(0.80, 1.16), M(0.92, 1.08)], [M(0.30, 1.05), M(0.56, 0.86)], [M(-0.30, 0.98), M(-0.52, 0.84)]], 0.012) * 0.95)
    discs = [M(0.44, 0.92), M(0.50, 0.86), M(0.36, 0.98)]
    for (dx_, dy_) in discs:
        shp(cv, ell(dx_, dy_, 0.022), '#e0b040', bv=0.008, sh=0.25, ol=0.55, gloss=0.7)
    shp(cv, poly(MP(M, [(-0.30, 1.03), (0.14, 1.03), (0.10, 0.80), (-0.26, 0.80)])), '#6a2a1e', bv=0.008, sh=0.25, ol=0.55)
    R = rider(cv, H, 0.44, '#7a3a24', '#b8845a', d=1, arms=((150, 175), (30, 40)), skirt='#c8a060', hem=0.45)
    hx, hy = R['head']
    hr = R['hr']
    helm = poly([(hx - hr * 1.15, hy - hr * 0.1), (hx + hr * 1.15, hy - hr * 0.1), (hx + hr * 0.5, hy - hr * 1.5), (hx, hy - hr * 1.9),
                 (hx - hr * 0.5, hy - hr * 1.5)])
    shp(cv, helm, '#d8a840', bv=0.01, sh=0.2, ol=0.6, gloss=0.7)
    crest = blob([(hx - hr * 0.2, hy - hr * 1.85), (hx - hr * 0.8, hy - hr * 2.4), (hx - hr * 2.0, hy - hr * 2.1), (hx - hr * 1.6, hy - hr * 1.5),
                  (hx - hr * 0.6, hy - hr * 1.5)])
    shp(cv, crest, '#b8261e', bv=0.006, sh=0.2, ol=0.6)
    h1 = R['h1']
    pole(cv, (h1[0] - 0.02, h1[1] + 0.25), (h1[0] + 0.03, h1[1] - 0.25), 0.012, '#6a4a2a', tip=True, tipc='#d8a840', tiplen=0.06)
    hand(cv, R)
    return fin(cv, 'jade')


@scene
def hz_sogdian_caravan():
    cv = Canvas(8317)
    rng = cv.rng
    bg(cv, '#5ab8c8', '#f2ecd6', 0.0, 0.54)
    for (pts, c) in (([(XMIN, 0.56), (0.1, 0.50), (0.35, 0.55), (0.6, 0.47), (0.85, 0.53), (XMAX, 0.50)], '#e2b870'),
                     ([(XMIN, 0.70), (0.15, 0.62), (0.45, 0.68), (0.75, 0.60), (XMAX, 0.66)], '#d8a85a'),
                     ([(XMIN, 0.86), (0.2, 0.80), (0.55, 0.84), (0.85, 0.78), (XMAX, 0.82)], '#e6b868')):
        m = ridge(cv, pts, c, darken(c, 0.25))
        cv.add('#fff4d8', curve([(x, y + 0.004) for (x, y) in pts], 0.006) * 0.5)
    for (x, b, s_, kk) in ((0.10, 0.60, 0.10, 0.5), (0.27, 0.71, 0.15, 0.3)):
        bactrian(cv, x, b, s_, d=1, col=mix('#9a6c42', '#e2b870', kk), dark=mix('#5a3c22', '#d8a85a', kk), bales=('#b8202a', '#f0c040'), ol=0.4, sh=0.2)
    Cm = bactrian(cv, 0.50, 0.90, 0.25, d=1, bales=('#b8202a', '#f0c040'), step=0.3)
    P = person(cv, 0.84, 0.92, 0.38, d=1, legs=((22, 4), (-16, -10)), arms=((14, 6), (-60, -40)), top='#7a3a2a', skirt='#7a3a2a',
               hem=0.25, legc='#3a2a1c', footc='#1a1410', skin='#c8946a', hair='#2a1a10')
    hip = P['hip']
    cv.over('#f0c040', limb([(hip[0] - 0.035, hip[1] - 0.035), (hip[0] + 0.035, hip[1] - 0.035)], 0.012) * 0.95)
    hx, hy = P['head']
    hr = P['hr']
    shp(cv, poly([(hx - hr, hy - hr * 0.45), (hx + hr, hy - hr * 0.45), (hx + hr * 0.2, hy - hr * 2.4)]), '#f2ece0', bv=0.004, sh=0.15, ol=0.6)
    cv.over('#3a2414', curve([P['h2'], ((P['h2'][0] + Cm['nose'][0]) / 2, max(P['h2'][1], Cm['nose'][1]) + 0.05), Cm['nose']], 0.005) * 0.9)
    return fin(cv, 'jade')


@scene
def hz_ryukyuan_trade_ship():
    cv = Canvas(8318)
    rng = cv.rng
    bg(cv, '#3a92d8', '#e6f4f6', 0.0, 0.50, clouds=0.3)
    hill = ridge(cv, [(XMIN, 0.50), (0.0, 0.40), (0.15, 0.37), (0.30, 0.42), (0.40, 0.52)], '#5a9a4a', '#3a7a34')
    shp(cv, rect(0.04, 0.32, 0.24, 0.38), '#d8ccb0', bv=0.004, sh=0.25, ol=0.5)
    shp(cv, rect(0.07, 0.27, 0.21, 0.32), '#b8241c', bv=0.004, sh=0.25, ol=0.5)
    shp(cv, poly([(0.04, 0.275), (0.08, 0.245), (0.20, 0.245), (0.24, 0.275)]), '#d27a3c', bv=0.004, sh=0.2, ol=0.5)
    K.sea(cv, '#16aeb6', 0.50, waves=0.5)
    shp(cv, rect(XMIN - 0.1, 0.50, 0.30, 0.54), '#c8bca0', bv=0.004, sh=0.25, ol=0.5)
    junk(cv, 0.50, 0.84, 0.56, d=1)
    puffs(cv, [(0.20, 0.86, 0.04), (0.35, 0.88, 0.035), (0.70, 0.88, 0.035), (0.86, 0.84, 0.035)], '#ffffff', 0.55, soft=2.5)
    return fin(cv, 'jade')


def lamellar(cv, m, col='#7a8088', lace='#a8261e', row=0.022, k=0.9):
    cv.over(col, m * k)
    rows_ = lines([[(XMIN, y), (XMAX, y)] for y in np.arange(0.0, 1.0, row)], 0.004)
    cv.mul(rows_ * m, 0.45)
    cols_ = Z()
    for j, y in enumerate(np.arange(0.0, 1.0, row)):
        off = 0.0 if j % 2 else row * 0.5
        cols_ = union(cols_, lines([[(x + off, y), (x + off, y + row)] for x in np.arange(XMIN, XMAX, row * 0.9)], 0.003))
    cv.mul(cols_ * m, 0.3)
    cv.over(lace, lines([[(XMIN, y + row * 0.5), (XMAX, y + row * 0.5)] for y in np.arange(0.0, 1.0, row * 3)], 0.004) * m * 0.7)
    cv.add('#ffffff', np.clip(m - shift(m, 0.004, 0.005), 0, 1) * 0.3)


@scene
def hz_tangut_iron_cavalry():
    cv = Canvas(8319)
    rng = cv.rng
    bg(cv, '#7aa0c8', '#ecdcc0', 0.0, 0.62)
    K.mountains(cv, 0.62, '#7a6a5e', n=5, height=0.24, snow=True)
    ground(cv, 0.62, '#9a7448', '#6a4a2a', rough=0.35, haze='#ecdcc0', hz=0.4)
    grass(cv, rng, XMIN, XMAX, 0.70, 1.0, 100, 0.03, '#7a5a34', w=0.005, k=0.6)
    puffs(cv, [(0.12, 0.84, 0.06), (0.06, 0.78, 0.05)], '#c8a878', 0.4, soft=5.0)
    H = horse(cv, 0.47, 0.92, 0.31, d=1, col='#5a4a40', pose='gallop', tail='stream', lift=0.03)
    M = H['M']
    bard = union(H['body'], H['neck']) * (1 - blob(MP(M, [(0.62, 1.47), (0.97, 1.12), (0.92, 1.03), (0.70, 1.12), (0.60, 1.30)])))
    bard = bard * (1 - band(M(0, 0.55)[1], 2.0))
    lamellar(cv, bard, '#7c838c', '#b02a1e', row=0.024)
    chan = blob(MP(M, [(0.64, 1.46), (0.92, 1.15), (0.88, 1.10), (0.70, 1.22), (0.62, 1.36)]))
    shp(cv, chan, '#8a929a', bv=0.006, sh=0.1, ol=0.55, gloss=0.6)
    R = rider(cv, H, 0.43, '#7c838c', '#c09068', d=1, arms=((75, 95), (40, 20)), lean=14, skirt='#7c838c', hem=0.45)
    lamellar(cv, union(R['torso'], R['skirt']), '#7c838c', '#b02a1e', row=0.018)
    hx, hy = R['head']
    hr = R['hr']
    helm = union(ell(hx, hy - hr * 0.3, hr * 1.15, hr * 1.0) * band(-1, hy + hr * 0.1), rect(hx - hr * 1.15, hy - hr * 0.3, hx - hr * 0.6, hy + hr * 0.9))
    shp(cv, helm, '#8a929a', bv=0.008, sh=0.2, ol=0.6, gloss=0.7)
    shp(cv, ell(hx, hy - hr * 1.3, hr * 0.25, hr * 0.35), '#b02a1e', bv=0.004, sh=0, ol=0.5)
    h1 = R['h1']
    pole(cv, (h1[0] - 0.20, h1[1] - 0.03), (h1[0] + 0.40, h1[1] + 0.08), 0.012, '#5a3a22', tip=True, tiplen=0.06)
    cv.over('#b02a1e', poly([(h1[0] + 0.30, h1[1] + 0.065), (h1[0] + 0.36, h1[1] + 0.08), (h1[0] + 0.30, h1[1] + 0.10)]) * 0.9)
    hand(cv, R)
    return fin(cv, 'jade')


@scene
def hz_vijayanagara_war_elephant():
    cv = Canvas(8320)
    rng = cv.rng
    bg(cv, '#5a96d0', '#eef0e4', 0.0, 0.66, clouds=0.25)
    stones(cv, rng, [(0.02, 0.58, 0.14), (0.20, 0.62, 0.08), (0.98, 0.56, 0.15), (0.84, 0.64, 0.08)], '#c0a090')
    ground(cv, 0.68, '#b89a72', '#7a6448', rough=0.3)
    E = elephant(cv, 0.47, 0.90, 0.36, d=1, step=0.4)
    M = E['M']
    cloth = poly(MP(M, [(-0.48, 1.06), (0.40, 1.04), (0.42, 0.62), (0.0, 0.58), (-0.46, 0.64)]))
    shp(cv, cloth, '#b01e2a', bv=0.02, sh=0.3, ol=0.6, gloss=0.2)
    border = sub(cloth, poly(MP(M, [(-0.42, 1.0), (0.34, 0.98), (0.36, 0.70), (0.0, 0.66), (-0.40, 0.72)])))
    cv.over('#e0b040', border * 0.95)
    cv.over('#e0b040', ells([(M(u, 0.60)[0], M(u, 0.60)[1] + 0.01, 0.008, 0.012) for u in np.linspace(-0.44, 0.40, 14)]) * 0.9)
    head_pl = blob(MP(M, [(0.56, 1.16), (0.72, 1.16), (0.84, 1.0), (0.86, 0.82), (0.80, 0.80), (0.70, 0.98), (0.58, 1.06)]))
    shp(cv, head_pl, '#d8a838', bv=0.012, sh=0.2, ol=0.6, gloss=0.7)
    cv.over('#b01e2a', ells([(M(0.74, 1.04)[0], M(0.74, 1.04)[1], 0.012, 0.012), (M(0.80, 0.92)[0], M(0.80, 0.92)[1], 0.01, 0.01)]))
    mx, my = E['neck']
    Pm = person(cv, 0, 0, 0.26, d=1, hip_at=(mx, my - 0.01), legs=((60, -20), (60, -20)), arms=((60, 30), (40, 20)), top='#f2ece0',
                skirt='#f2ece0', hem=0.5, skin='#7a4a2e', hair=None, parts='AlTaH')
    hx, hy = Pm['head']
    shp(cv, ell(hx, hy - Pm['hr'] * 0.5, Pm['hr'] * 1.15, Pm['hr'] * 0.75), '#d8a838', bv=0.004, sh=0.1, ol=0.5)
    bx, by = E['back']
    Pl = person(cv, 0, 0, 0.30, d=1, hip_at=(bx, by - 0.01), legs=((60, -20), (60, -20)), arms=((120, 140), (40, 20)), top='#b01e2a',
                skirt='#e0b040', hem=0.5, skin='#7a4a2e', hair=None, parts='AlTaH')
    hx, hy = Pl['head']
    shp(cv, union(ell(hx, hy - Pl['hr'] * 0.4, Pl['hr'] * 1.15, Pl['hr'] * 0.8), ell(hx, hy - Pl['hr'] * 1.0, Pl['hr'] * 0.5, Pl['hr'] * 0.5)), '#f2ece0',
        bv=0.004, sh=0.1, ol=0.5)
    h1 = Pl['h1']
    pole(cv, (h1[0] - 0.08, h1[1] + 0.12), (h1[0] + 0.14, h1[1] - 0.22), 0.01, '#6a4a2a', tip=True, tiplen=0.05)
    hand(cv, Pl)
    stones(cv, rng, [(0.06, 0.92, 0.10), (0.94, 0.94, 0.09)], '#c8a898')
    return fin(cv, 'jade')


@scene
def hz_ahom_paiks():
    cv = Canvas(8321)
    rng = cv.rng
    bg(cv, '#7aa6d6', '#eef2ea', 0.0, 0.52, clouds=0.3)
    river = band(0.50, 0.60, 1.0)
    cv.over(vgrad('#d0dce4', '#98aab6', 0.50, 0.60), river)
    cv.add('#ffffff', river * np.clip((np.sin(YN * 200 + noise(rng, 9, 2) * 5) - 0.8) * 4, 0, 1) * 0.3)
    ground(cv, 0.60, '#7ab840', '#4a8a2a', rough=0.25)
    grass(cv, rng, XMIN, XMAX, 0.62, 0.80, 200, 0.03, '#3a7a24', w=0.005, lean=0.15, k=0.6)
    emb = ridge(cv, [(XMIN, 0.82), (0.3, 0.80), (0.7, 0.81), (XMAX, 0.79)], '#a8805a', '#6a4a30', bv=0.012, ol=0.4, sh=0.3)
    for (x, base_, s_, k) in ((0.68, 0.84, 0.54, 0.3), (0.38, 0.92, 0.66, 0.0)):
        P = person(cv, x, base_, s_, d=1, legs=((14, 0), (-12, -4)), arms=((150, 175), (60, 80)), top='#f2efe6', sleeve='long',
                   skirt='#f2efe6', hem=0.35, flare=0.04, skin='#a8784a', hair='#141010', footc='#a8784a')
        hx, hy = P['head']
        hr = P['hr']
        shp(cv, ell(hx - 0.003, hy - hr * 0.45, hr * 1.15, hr * 0.75), '#f2efe6', bv=0.004, sh=0.15, ol=0.55)
        h1 = P['h1']
        sword = limb([(h1[0], h1[1]), (h1[0] + 0.02, h1[1] - 0.19 * s_ / 0.6)], [0.016 * s_ / 0.6, 0.008])
        shp(cv, sword, '#d0d4d8', bv=0.003, sh=0.2, ol=0.55, gloss=0.7)
        hand(cv, P)
        h2 = P['h2']
        shield = ell(h2[0] + 0.01, h2[1] - 0.01, 0.075 * s_ / 0.6)
        shp(cv, shield, '#7a3a1e', bv=0.02, sh=0.35, ol=0.6, gloss=0.4)
        cv.over('#c89a3a', ring(h2[0] + 0.01, h2[1] - 0.01, 0.055 * s_ / 0.6, 0.055 * s_ / 0.6, 0.006) * 0.9)
        shp(cv, ell(h2[0] + 0.01, h2[1] - 0.01, 0.015 * s_ / 0.6), '#d8b04a', bv=0.005, sh=0, ol=0.5, gloss=0.7)
        if k:
            cv.over('#eef2ea', union(P['torso'], P['skirt'], shield) * k * 0.4)
    return fin(cv, 'jade')


@scene
def hz_nuragic_archers():
    cv = Canvas(8322)
    rng = cv.rng
    bg(cv, '#1e56b8', '#a8d0f0', 0.0, 0.72)
    ridge(cv, [(XMIN, 0.78), (0.2, 0.74), (0.5, 0.72), (0.8, 0.75), (XMAX, 0.78)], '#8a9a50', '#5a6a30')
    tower = poly([(0.66, 0.76), (0.70, 0.34), (0.90, 0.34), (0.94, 0.76)])
    shp(cv, tower, hgrad('#d8c8a6', '#8a7a5a', 0.66, 0.94), bv=0.02, sh=0.4, ol=0.6, grad=0)
    cv.mul(lines([[(0.64, y), (0.96, y)] for y in np.arange(0.37, 0.76, 0.035)], 0.004) * tower, 0.4)
    cv.over('#1e1a14', poly([(0.785, 0.76), (0.79, 0.69), (0.81, 0.69), (0.815, 0.76)]))
    for (x, y, r) in ((0.10, 0.86, 0.09), (0.30, 0.90, 0.07), (0.90, 0.86, 0.08), (0.62, 0.93, 0.06)):
        bush = ells([(x, y, r, r * 0.6), (x - r * 0.5, y + r * 0.1, r * 0.6, r * 0.45), (x + r * 0.5, y + r * 0.1, r * 0.6, r * 0.45)])
        shp(cv, bush, '#3e6a2a', bv=0.02, sh=0.3, ol=0.5)
    bz = '#7a6a3a'
    P = person(cv, 0.42, 0.95, 0.80, d=1, legs=((4, 0), (-4, 0)), arms=((25, 95), (-10, -5)), top=bz, sleeve='long', skirt='#8a7a44',
               hem=0.55, flare=0.02, skin='#6a6a3a', legc='#5a5a2e', footc='#4a4a26', hair=None, bulk=0.9)
    allm = union(P['torso'], P['skirt'])
    cv.add('#d8d8a0', np.clip(allm - shift(allm, 0.005, 0.006), 0, 1) * 0.5)
    cv.over('#4a7a6a', allm * np.clip((noise(rng, 20, 2) - 0.5) * 3, 0, 1) * 0.4)
    hx, hy = P['head']
    hr = P['hr']
    cap = ell(hx, hy - hr * 0.45, hr * 1.1, hr * 0.75) * band(-1, hy - hr * 0.1)
    horns = limbs([(cr([(hx - hr * 0.6, hy - hr * 0.8), (hx - hr * 1.8, hy - hr * 1.6), (hx - hr * 2.0, hy - hr * 3.2)], 5, closed=False), [hr * 0.35] * 11),
                   (cr([(hx + hr * 0.6, hy - hr * 0.8), (hx + hr * 1.8, hy - hr * 1.6), (hx + hr * 2.0, hy - hr * 3.2)], 5, closed=False), [hr * 0.35] * 11)])
    shp(cv, union(cap, horns), '#8a7a3a', bv=0.006, sh=0.25, ol=0.6, gloss=0.7)
    sh2 = P['sh2']
    quiver = rot(rrect(sh2[0] - 0.09, sh2[1] - 0.05, sh2[0] - 0.04, sh2[1] + 0.22, 0.01), -18, sh2[0] - 0.06, sh2[1] + 0.08)
    shp(cv, quiver, '#6a5a2e', bv=0.006, sh=0.3, ol=0.55, gloss=0.5)
    h1 = P['h1']
    bow = curve([(h1[0] + 0.01, h1[1] - 0.30), (h1[0] + 0.05, h1[1] - 0.15), (h1[0] + 0.03, h1[1]), (h1[0] + 0.05, h1[1] + 0.15),
                 (h1[0] + 0.01, h1[1] + 0.30)], 0.014)
    shp(cv, bow, '#6a5a2a', bv=0.003, sh=0.25, ol=0.6, gloss=0.6)
    cv.over('#e8e0c8', line([(h1[0] + 0.01, h1[1] - 0.30), (h1[0] + 0.01, h1[1] + 0.30)], 0.003) * 0.8)
    hand(cv, P)
    rimlight(cv, union(allm, cap, horns), '#f0f0b0', 0.005, 0.006, 0.4)
    return fin(cv, 'jade')


@scene
def hz_mycenaean_chariot():
    cv = Canvas(8323)
    rng = cv.rng
    bg(cv, '#7aaad8', '#f2e6c8', 0.0, 0.64)
    ridge(cv, [(XMIN, 0.62), (0.2, 0.56), (0.5, 0.60), (0.8, 0.55), (XMAX, 0.60)], '#a89a70', '#9a8a60')
    ground(cv, 0.64, '#d4ac64', '#9a7a3a', rough=0.35)
    puffs(cv, [(0.10, 0.84, 0.06), (0.04, 0.78, 0.05)], '#e8d0a0', 0.5, soft=5.0)
    horse(cv, 0.66, 0.86, 0.21, d=1, col='#6a3218', pose='gallop', tail='stream', lift=0.04)
    H = horse(cv, 0.62, 0.92, 0.23, d=1, col='#a8562a', pose='gallop', tail='stream', lift=0.03)
    M = H['M']
    # the car: a light box over a four-spoked wheel, the pole running to the yoke
    wx, wy, wr = 0.30, 0.83, 0.085
    shp(cv, line([(0.34, 0.72), M(0.45, 1.02)], 0.01), '#7a5232', bv=0.003, sh=0.2, ol=0.55)
    car = poly([(0.22, 0.73), (0.38, 0.73), (0.40, 0.60), (0.36, 0.60), (0.34, 0.69), (0.22, 0.69)])
    Pd = person(cv, 0, 0, 0.36, d=1, hip_at=(0.31, 0.665), legs=((10, 0), (-10, 0)), arms=((80, 90), (70, 80)), top='#e8dcc0', sleeve='short',
                skin='#c08a5e', hair='#2a1a10', parts='ATaH')
    Pw = person(cv, 0, 0, 0.38, d=1, hip_at=(0.25, 0.655), legs=((10, 0), (-10, 0)), arms=((150, 170), (40, 30)), top='#c8902a', sleeve='short',
                skin='#c08a5e', hair='#2a1a10', parts='ATaH')
    hx, hy = Pw['head']
    hr = Pw['hr']
    helm = poly(cr([(hx - hr * 1.1, hy - hr * 0.1), (hx - hr * 0.9, hy - hr * 1.0), (hx, hy - hr * 1.9), (hx + hr * 0.9, hy - hr * 1.0), (hx + hr * 1.1, hy - hr * 0.1)], 5, closed=False))
    shp(cv, helm, '#efe6d0', bv=0.006, sh=0.2, ol=0.6)
    cv.mul(lines([[(hx - hr * 1.2, hy - hr * f), (hx + hr * 1.2, hy - hr * f)] for f in (0.4, 0.8, 1.2)], 0.004) * helm, 0.5)
    stripes_in(cv, Pw['torso'], '#8a5a1a', 0.02, 90, w=0.15, k=0.7)
    h1 = Pw['h1']
    pole(cv, (h1[0] - 0.04, h1[1] + 0.20), (h1[0] + 0.06, h1[1] - 0.20), 0.01, '#6a4a2a', tip=True, tipc='#d8a040', tiplen=0.05)
    hand(cv, Pw)
    cv.over('#3a2414', lines([[Pd['h1'], M(0.80, 1.12)], [Pd['h2'], M(0.78, 1.10)]], 0.004) * 0.9)
    shp(cv, car, '#c8a060', bv=0.006, sh=0.3, ol=0.6)
    cv.over('#7a5232', sub(car, poly([(0.235, 0.715), (0.365, 0.715), (0.38, 0.625), (0.37, 0.625), (0.35, 0.70), (0.235, 0.70)])) * 0.6)
    wheel = ring(wx, wy, wr, wr, 0.018)
    spokes = lines([[(wx - wr, wy), (wx + wr, wy)], [(wx, wy - wr), (wx, wy + wr)]], 0.01)
    shp(cv, union(wheel, spokes, ell(wx, wy, 0.018)), '#6a4428', bv=0.004, sh=0.35, ol=0.6)
    return fin(cv, 'jade')


@scene
def hz_terp_builders():
    cv = Canvas(8324)
    rng = cv.rng
    bg(cv, '#6a7888', '#d6dad6', 0.0, 0.62, clouds=0.5, cl='#eef0ee')
    marsh = band(0.60, 1.1, 1.0)
    cv.over(vgrad('#9aa8ae', '#6a7a80', 0.60, 1.0), marsh)
    for (y, x0, x1) in ((0.64, XMIN, 0.4), (0.70, 0.5, XMAX), (0.78, XMIN, 0.2), (0.86, 0.7, XMAX)):
        cv.over('#6a8a4a', rect(x0, y, x1, y + 0.025) * 0.85)
    mound = blob([(0.02, 1.05), (0.10, 0.88), (0.30, 0.70), (0.55, 0.52), (0.80, 0.44), (1.05, 0.44), (1.10, 1.05)])
    shp(cv, mound, vgrad('#8a6a44', '#5a4026', 0.44, 1.0), bv=0.03, sh=0.4, ol=0.55, grad=0)
    cv.over('#5a8a3a', mound * vmask(0.66, 0.44) * 0.8)
    cv.over('#4a7a30', rects([(0.70 + 0.05 * i, 0.47 - 0.004 * i, 0.74 + 0.05 * i, 0.50) for i in range(6)]) * mound * 0.7)
    lh = rect(0.66, 0.34, 0.97, 0.46)
    shp(cv, lh, '#8a6a4a', bv=0.008, sh=0.35, ol=0.6)
    shp(cv, poly([(0.62, 0.35), (0.70, 0.24), (0.94, 0.24), (1.01, 0.35)]), '#a8925a', bv=0.012, sh=0.35, ol=0.6)
    cv.over('#2a1a10', rect(0.74, 0.38, 0.78, 0.46))
    for (x, base_, s_, load, lean) in ((0.30, 0.86, 0.52, 'sod', 18), (0.58, 0.66, 0.42, 'basket', 22)):
        P = person(cv, x, base_, s_, d=1, legs=((38, 0), (-20, -10)), arms=((150, 150), (160, 165)) if load == 'sod' else ((40, 100), (20, 60)),
                   lean=lean, top='#6a5a4a', sleeve='long', skirt='#8a7a5a', hem=0.55, legc='#4a3a2a', footc='#3a2a1a', skin='#e0b094',
                   hair='#7a5a3a')
        hx, hy = P['head']
        hr = P['hr']
        if load == 'sod':
            sod = rrect(hx - 0.07, hy - hr * 2.4, hx + 0.08, hy - hr * 1.1, 0.01)
            shp(cv, sod, '#6a4a2c', bv=0.008, sh=0.3, ol=0.6)
            cv.over('#5a9a3a', rect(hx - 0.07, hy - hr * 2.4, hx + 0.08, hy - hr * 2.0) * sod)
            hand(cv, P, 'h1')
            hand(cv, P, 'h2')
        else:
            sh2 = P['sh2']
            bk = poly([(sh2[0] - 0.09, sh2[1] - 0.02), (sh2[0] - 0.01, sh2[1] - 0.04), (sh2[0] - 0.02, sh2[1] + 0.12), (sh2[0] - 0.08, sh2[1] + 0.13)])
            shp(cv, bk, '#b89a5a', bv=0.006, sh=0.3, ol=0.6)
            cv.mul(lines([[(sh2[0] - 0.09, sh2[1] + 0.02 + 0.03 * k), (sh2[0] - 0.01, sh2[1] + 0.01 + 0.03 * k)] for k in range(4)], 0.004) * bk, 0.4)
            shp(cv, ell(sh2[0] - 0.05, sh2[1] - 0.03, 0.045, 0.018), '#9a6a44', bv=0.006, sh=0.1, ol=0.5)
    return fin(cv, 'jade')


# ============================================================== render + contact sheets
SHEET_PER = 15


def make_sheets(keys, outdir, name='icon', label_all=True):
    from PIL import Image, ImageDraw
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    outs = []
    cols = 5
    cw, chh = 208, 292
    for si in range(0, len(ok), SHEET_PER):
        chunk = ok[si:si + SHEET_PER]
        rows = math.ceil(len(chunk) / cols)
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            big = Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB')
            sh.paste(big, (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 72, y + 230))
            sh.paste(sm.resize((128, 128), Image.NEAREST).resize((64, 64), Image.NEAREST), (x + 112, y + 198))
            d.text((x, y + 266), k[:32], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r8_world_%s_%d.png' % (name, si // SHEET_PER + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = [k for k in args if k in ICONS] or list(ICONS.keys())
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(min(procs, len(keys))) as p:
            res = p.map(_work, [('icons_r8_world', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('rendered %d, errors %d' % (sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    for p in make_sheets(list(ICONS.keys()), out):
        print(p)
    if args:
        from PIL import Image
        for p in make_sheets(keys, out, name='fix'):
            print(p)
    print('DONE')
