"""Horizons round 2, batch FW-B: 18 future-era World / National Wonders.

One scene function per wonder renders both the 64 px button (icon mode) and the 720 x 480 splash.
World Wonders finish with fin(cv, 'gold', 'gold'), National Wonders with fin(cv, 'silver', 'silver').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import icons_r2_ev as EV
import kit_scenery as KS


# ============================================================== local helpers
def rects(rs, soft=0.6):
    """One mask from many rectangles [(x0, y0, x1, y1), ...]."""
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    """One mask from many straight segments [((x0, y0), (x1, y1)), ...] of width w."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    """One mask from many ellipses [(cx, cy, rx, ry), ...]."""
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def polys(ps, soft=0.6):
    """One mask from many polygons."""
    im, d = _P._new()
    for pts in ps:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def curves(cs, w, soft=0.6):
    """One mask from many polylines."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for pts in cs:
        d.line(_P._p(pts), fill=255, width=ww, joint='curve')
    return _P._arr(im, soft)


def bez(p0, p1, p2, n=14):
    """Points of a quadratic Bezier curve."""
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / float(n) for i in range(n + 1)]]


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None, ground=None, haze=0.4):
    """K.sky with free colours."""
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))
    if sun:
        sx, sy, sr, sc = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add(sc, np.clip(1 - d / (sr * 4.5), 0, 1) ** 2 * 0.75)
        cv.over(lighten(sc, 0.55), ell(sx, sy, sr, soft=1.5))
    if ground is not None:
        K.land(cv, ground, horizon, haze_col=bottom if haze else None, haze=haze)


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None, ground=None, haze=0.4):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, cl=cl, horizon=horizon, clouds=clouds, sun=sun, ground=ground, haze=haze)


def rad(cx, cy, r, p=1.5):
    """Soft radial falloff mask 1 at the centre -> 0 at radius r."""
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1) ** p


def rays_down(cv, cx, cy, col='#fff0c0', n=8, strength=0.25, length=1.0, spread=1.0):
    """Light shafts falling from a break in the clouds (downward half only)."""
    ang = np.arctan2(YN - cy, (XN - cx) / spread)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    m = (np.cos(ang * n * 2) > 0.35).astype(np.float32)
    m = ndi.gaussian_filter(m, 3.0 * U / 384.0) * np.clip(1 - d / length, 0, 1) * np.clip((YN - cy) / 0.08, 0, 1)
    cv.add(col, m * strength)


def sphere_shade(cx, cy, r, light=(-0.55, -0.6), amb=0.2):
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lx, ly = light
    lam = np.clip(dx * lx + dy * ly + dz * 0.62, 0, 1.4)
    return amb + 1.05 * lam


def sphere(cv, cx, cy, r, col, light=(-0.55, -0.6), amb=0.2, atmo=None, rimc='#ffffff', rim=0.45):
    """Lit sphere filled with a colour or a colour array; returns the disc mask."""
    disc = ell(cx, cy, r, soft=1.0)
    if atmo is not None:
        cv.add(atmo, np.clip(blur(disc, 0.03), 0, 1) * 0.55)
    colarr = col if (isinstance(col, np.ndarray) and col.ndim == 3) else full3(col)
    cv.over(np.clip(colarr * sphere_shade(cx, cy, r, light, amb)[..., None], 0, 1), disc)
    if rim:
        lx, ly = light
        rm = np.clip(sub(disc, ell(cx - lx * 0.09 * r, cy - ly * 0.09 * r, r * 0.97, soft=3.0)), 0, 1)
        cv.add(rimc, rm * rim)
    return disc


def sphere_tex(T, cx, cy, r, sx=0.5, sy=0.8, ox=0.0, oy=0.0):
    """Sample texture array T (H x W) as if wrapped on a sphere at (cx, cy, r): returns an H x W array."""
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dyc = np.clip(dy, -0.999, 0.999)
    lat = np.arcsin(dyc)
    lon = np.arcsin(np.clip(dx / np.sqrt(1 - dyc * dyc), -1, 1))
    rows = (lat / math.pi * sy + 0.5 + oy) * (H - 1)
    cols = (lon / math.pi * sx + 0.5 + ox) * (W - 1)
    return ndi.map_coordinates(T, [rows, cols], order=1, mode='reflect').astype(np.float32)


def person(cx, base, s, stoop=0.0, skirt=False):
    """Simple standing person mask (head, body, legs); s = height. stoop > 0 bends the figure forward (right)."""
    head = ell(cx, base - s * 0.88, s * 0.11)
    if skirt:
        body = poly([(cx - s * 0.12, base - s * 0.74), (cx + s * 0.12, base - s * 0.74), (cx + s * 0.19, base - s * 0.3), (cx - s * 0.19, base - s * 0.3)])
    else:
        body = rrect(cx - s * 0.135, base - s * 0.75, cx + s * 0.135, base - s * 0.33, s * 0.07)
    legs = rects([(cx - s * 0.11, base - s * 0.38, cx - s * 0.025, base), (cx + s * 0.025, base - s * 0.38, cx + s * 0.11, base)])
    m = union(head, body, legs)
    if stoop:
        m = union(rot(union(head, body), -stoop * 22, cx, base - s * 0.36), legs)
    return m


def rpoly(cx, cy, pts, ang):
    """Polygon given in local coordinates around (cx, cy), rotated by ang degrees (ccw)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return poly([(cx + x * ca + y * sa, cy - x * sa + y * ca) for x, y in pts])


# ============================================================== 1. Enclosure Dam
def _container_ship(cv, cx, wl, L):
    """Container ship in side view, bow LEFT."""
    hull = poly([(cx - L * 0.5, wl - L * 0.07), (cx + L * 0.5, wl - L * 0.07), (cx + L * 0.47, wl + L * 0.03), (cx - L * 0.42, wl + L * 0.03)])
    cv.shape(hull, '#26364a', bevel=0.008, gloss=0.3, shadow=0.2)
    cv.flat(band(wl - L * 0.005, wl + L * 0.04) * hull, '#9a2e24', 0.9)
    cols = ['#c0442c', '#2f6fb0', '#e0a030', '#3f8a5a', '#c8c8c0', '#8a3a6a']
    rs = []
    for i in range(9):
        for j in range(2):
            x = cx - L * 0.42 + i * L * 0.075
            y = wl - L * 0.07 - (j + 1) * L * 0.045
            rs.append((x, y, i, j))
    for (x, y, i, j) in rs:
        c = cols[(i * 3 + j * 5) % len(cols)]
        cv.shape(rect(x, y, x + L * 0.07, y + L * 0.043), c, bevel=0.003, shadow=0, outline=0.3, ow=0.004, gloss=0.2)
    cv.shape(rect(cx + L * 0.30, wl - L * 0.25, cx + L * 0.40, wl - L * 0.07), '#eef0ee', bevel=0.006, shadow=0.15)
    cv.flat(rect(cx + L * 0.31, wl - L * 0.23, cx + L * 0.39, wl - L * 0.21), '#25364a', 0.9)


def hz_enclosure_dam():
    cv = Canvas(5201)
    hz, vx = 0.43, 0.84
    sky2(cv, '#1f242c', '#9aa4a8', '#b9c1c4', horizon=hz, clouds=0.45)
    n = noise(cv.rng, 4, 3)
    cv.over('#171b21', np.clip((n - 0.42) * 2.4, 0, 1) * np.clip((0.40 - YN) / 0.25, 0, 1) * 0.85)
    sx, sy = 0.60, 0.13
    cv.add('#ffe6b0', rad(sx, sy, 0.24) * 0.85)
    cv.add('#fff6dc', rad(sx, sy, 0.07) * 0.85)
    rays_down(cv, sx, sy, '#ffefc4', n=7, strength=0.22, length=0.7, spread=1.2)
    # far headland of chalk cliffs where the dam lands
    cliff = poly([(vx - 0.05, hz + 0.004), (vx + 0.02, hz - 0.04), (0.98, hz - 0.06), (XMAX + 0.1, hz - 0.055), (XMAX + 0.1, hz + 0.01)], soft=1.0)
    cv.shape(cliff, '#d2cfc0', bevel=0.012, gloss=0.05, shadow=0, outline=0.35)
    cv.flat(cliff * band(0, hz - 0.03), '#4f5f48', 0.9)

    def yt(x):
        return hz + (vx - x) * 0.30          # seaward crest edge

    def yc(x):
        return hz + (vx - x) * 0.36          # crest / face edge

    def yb(x):
        return hz + (vx - x) * 0.56          # waterline on the calm side

    XL = XMIN - 0.2
    # rough North Sea beyond the dam: dark water with rows of breaking crests
    sea = band(hz, 1.02, 1.0)
    cv.over(vgrad('#41544f', '#14201e', hz, 0.75), sea)
    nn = noise(cv.rng, 22, 2)
    seaward = poly([(XL, hz), (vx, hz), (XL, yt(XL))], soft=0.8)
    crests, foam = [], []
    for j in range(9):
        t = (j + 1) / 9.0
        y = hz + 0.008 + (yt(XL) - hz) * t ** 1.5
        sz = 0.008 + 0.05 * t ** 1.4
        x = XL + cv.rng.random() * sz * 2
        while x < vx:
            crests.append([(x - sz, y + sz * 0.15), (x - sz * 0.3, y - sz * 0.25), (x + sz * 0.4, y - sz * 0.3), (x + sz, y + sz * 0.05)])
            foam.append((x + sz * 0.1, y + sz * 0.05, sz * 0.9, sz * 0.18))
            x += sz * (2.6 + 1.6 * cv.rng.random())
    cv.mul(blur(ells([(fx, fy + fr * 0.6, fr, fr2 * 1.5) for (fx, fy, fr, fr2) in foam]), 0.004) * seaward, 0.35)
    cv.over('#eef4f2', blur(curves(crests, 0.007), 0.002) * seaward * 0.85)
    cv.over('#cfdad6', blur(ells(foam), 0.003) * seaward * 0.45)
    # calm inner sea in front of the dam, mirroring the break in the clouds
    calm = poly([(XL, yb(XL)), (vx, hz), (XMAX + 0.2, hz), (XMAX + 0.2, 1.1), (XL, 1.1)], soft=0.8)
    cv.over(vgrad('#a4b4ae', '#46595a', hz, 1.0), calm)
    cv.add('#fff0c8', np.clip(1 - np.abs(XN - sx) / 0.10, 0, 1) ** 2 * calm * 0.65 * (0.6 + 0.6 * ndi.gaussian_filter(nn, (0.5, 8))))
    rip = (np.sin(YN * 260 + nn * 4) > 0.9).astype(np.float32)
    cv.add('#ffffff', ndi.gaussian_filter(rip, (0.6 * U / 384.0, 6 * U / 384.0)) * calm * 0.08)
    # spray bursting against the seaward side
    cv.over('#f2f6f6', blur(line([(XL, yt(XL) - 0.008), (vx, hz - 0.002)], 0.014), 0.005) * 0.85)
    for x in ([-0.22, -0.06, 0.12, 0.34, 0.54, 0.68] if WIDE else [-0.06, 0.12, 0.34, 0.54, 0.68]):
        k = (vx - x) / vx
        K.puff(cv, x + 0.02 * k, yt(x) - 0.01, 0.018 + 0.04 * k, n=4, col='#f2f6f6', drift=(0.02 * k + 0.004, -0.03 * k - 0.006), a=0.8)
    # dam: crest road and inner face
    crest = poly([(XL, yt(XL)), (vx, hz - 0.002), (vx, hz + 0.002), (XL, yc(XL))], soft=0.8)
    face = poly([(XL, yc(XL)), (vx, hz + 0.001), (XL, yb(XL))], soft=0.8)
    cv.shape(face, vgrad('#8a887e', '#5a5850', hz, 1.0), bevel=0.01, shadow=0.0, gloss=0.1, outline=0.5)
    cv.shape(crest, '#eceade', bevel=0.006, shadow=0, gloss=0.2, outline=0.5)
    cv.over('#4a4a48', line([(XL, (yt(XL) + yc(XL)) / 2), (vx, hz)], 0.006) * 0.6)
    jm = lines([((x, yc(x)), (x, yb(x))) for x in [vx - (vx - XL) * 0.82 ** i for i in range(1, 22)]], 0.004)
    cv.mul(jm * face, 0.3)
    cv.flat(face * np.clip(1 - np.abs(YN - (yb(XN) - 0.004)) / 0.012, 0, 1), '#e8eeee', 0.5)
    # pump stations with sluices
    xs = ([-0.16] if WIDE else []) + [0.14, 0.44, 0.62, 0.73, 0.79]
    for x in xs:
        k = (vx - x) / vx
        w, h = 0.13 * k, 0.12 * k
        b = yc(x) + 0.004 * k
        cv.shape(rect(x - w / 2, b - h, x + w / 2, b), '#e2dfd4', bevel=0.012 * k + 0.002, gloss=0.2, shadow=0.35, outline=0.55)
        cv.flat(rect(x + w * 0.2, b - h, x + w / 2, b), '#9a978e', 0.85)
        cv.shape(rect(x - w * 0.58, b - h - 0.03 * k, x + w * 0.58, b - h + 0.004), '#3a4046', bevel=0.006 * k + 0.002, shadow=0.15, outline=0.45)
        cv.flat(rect(x - w * 0.38, b - h * 0.68, x + w * 0.12, b - h * 0.45), '#2a3a4a', 0.9)
        cv.add('#ffd890', rect(x - w * 0.34, b - h * 0.65, x - w * 0.16, b - h * 0.48) * 0.7)
        for j in (-0.3, 0.0, 0.3):
            gx = x + j * w
            cv.flat(rect(gx - w * 0.09, yc(gx) + 0.012 * k, gx + w * 0.09, yb(gx) - 0.008 * k), '#1c2426', 0.85)
            cv.over('#eef4f4', ell(gx, yb(gx) + 0.004, w * 0.14, 0.006 + 0.008 * k, soft=2.0) * 0.6)
    if WIDE:
        _container_ship(cv, 1.08, hz + 0.08, 0.30)
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. Half-Earth
def _crane(cv, cx, cy, s, col='#f4f2ea', tip='#1c1c20'):
    """Crane in flight, heading LEFT, wings raised."""
    far = poly([(cx - s * 0.02, cy - s * 0.03), (cx + s * 0.10, cy - s * 0.04), (cx + s * 0.24, cy - s * 0.30), (cx + s * 0.20, cy - s * 0.40), (cx + s * 0.06, cy - s * 0.26)])
    cv.shape(far, darken(col, 0.2), bevel=0.006, shadow=0.1, outline=0.4, ow=0.005)
    cv.flat(far * band(-1, cy - s * 0.27), tip, 0.9)
    body = rot(ell(cx + s * 0.02, cy, s * 0.19, s * 0.06), 4, cx, cy)
    neck = line([(cx - s * 0.12, cy - s * 0.01), (cx - s * 0.40, cy - s * 0.05)], s * 0.035)
    head = ell(cx - s * 0.42, cy - s * 0.055, s * 0.04, s * 0.03)
    beak = poly([(cx - s * 0.45, cy - s * 0.07), (cx - s * 0.58, cy - s * 0.045), (cx - s * 0.45, cy - s * 0.04)])
    legs = line([(cx + s * 0.16, cy + s * 0.01), (cx + s * 0.40, cy + s * 0.04)], s * 0.022)
    cv.shape(legs, '#2a2a2a', bevel=0.003, shadow=0.1, outline=0.3, ow=0.004)
    cv.shape(union(body, neck, head), col, bevel=0.01, gloss=0.4, shadow=0.15, outline=0.45, ow=0.006)
    cv.shape(beak, '#d8b040', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    cv.flat(ell(cx - s * 0.42, cy - s * 0.075, s * 0.025, s * 0.015), '#d02a20', 0.95)
    cv.flat(line([(cx - s * 0.12, cy - s * 0.01), (cx - s * 0.30, cy - s * 0.035)], s * 0.033), '#1c1c20', 0.85)
    near = poly([(cx - s * 0.08, cy + s * 0.02), (cx + s * 0.09, cy + s * 0.03), (cx + s * 0.19, cy + s * 0.28), (cx + s * 0.15, cy + s * 0.46), (cx + s * 0.06, cy + s * 0.43), (cx - s * 0.05, cy + s * 0.20)], soft=1.0)
    cv.shape(near, col, bevel=0.012, gloss=0.3, shadow=0.25, outline=0.55, ow=0.006)
    cv.flat(near * band(cy + s * 0.30, 2), tip, 0.92)
    cv.mul(lines([((cx - s * 0.04 + k * s * 0.04, cy + s * 0.05), (cx + s * 0.06 + k * s * 0.03, cy + s * 0.32)) for k in range(4)], 0.004) * near, 0.2)


def hz_half_earth():
    cv = Canvas(5202)
    sky2(cv, '#2e4c78', '#f6c278', '#ffe2b4', horizon=0.80, clouds=0.3, sun=(0.90, 0.72, 0.05, '#ffd890'))
    K.mountains(cv, 0.74, '#6a7c8a', n=5, height=0.12, snow=False)
    K.hills(cv, 0.73, '#4f6f58', 0.04)
    cx, cy, r = 0.48, 0.47, 0.30
    dx, dy = (XN - cx) / r, (YN - cy) / r
    # left half: fields + town lights;  right half: wilderness forest with a river
    ix, iy = np.floor(dx * 6.5), np.floor(dy * 6.5)
    h = ((ix * 7 + iy * 13) % 5).astype(np.int32)
    pal = np.array([C('#c9b85e'), C('#8fae4a'), C('#dcc47e'), C('#7a9c3e'), C('#b08a4a')])
    fields = pal[np.clip(h, 0, 4)]
    fx, fy = dx * 6.5 - ix, dy * 6.5 - iy
    road = ((fx < 0.09) | (fy < 0.09)).astype(np.float32)
    fields = fields * (1 - 0.45 * road[..., None]) + C('#e8d8a8') * 0.0
    nf = noise(cv.rng, 30, 2)
    forest = mix('#173f1e', '#4f9a3a', 1.0)[None, None, :] * 0 + (C('#173f1e') * (1 - nf[..., None]) + C('#58a03e') * nf[..., None])
    crowns = np.clip((noise(cv.rng, 60, 1) - 0.5) * 3, 0, 1)
    forest = forest * (0.8 + 0.35 * crowns[..., None])
    left = (XN < cx).astype(np.float32)
    col = fields * left[..., None] + forest * (1 - left[..., None])
    cv_disc = ell(cx, cy, r, soft=1.0)
    cv.add('#ffcf80', np.clip(blur(cv_disc, 0.035), 0, 1) * 0.5)
    sphere(cv, cx, cy, r, np.clip(col, 0, 1), light=(0.55, -0.55), amb=0.28, rimc='#ffe0a0', rim=0.5)
    # river across the wilderness half
    riv = curves([[(cx + r * 0.05, cy - r * 0.55), (cx + r * 0.30, cy - r * 0.30), (cx + r * 0.22, cy), (cx + r * 0.50, cy + r * 0.25), (cx + r * 0.62, cy + r * 0.62)]], 0.014)
    cv.over('#5fb0e0', riv * cv_disc * (1 - left) * 0.9)
    cv.over('#5fb0e0', ell(cx + r * 0.62, cy - r * 0.10, r * 0.12, r * 0.07) * cv_disc * 0.85)
    # town lights on the cultivated half
    pts = []
    for (tx, ty, nn_) in ((-0.55, -0.35, 9), (-0.35, 0.35, 8), (-0.75, 0.15, 5), (-0.2, -0.6, 4)):
        for _ in range(nn_):
            pts.append((cx + r * (tx + (cv.rng.random() - 0.5) * 0.18), cy + r * (ty + (cv.rng.random() - 0.5) * 0.18), 0.006, 0.006))
    lm = ells(pts, soft=1.0) * cv_disc * left
    cv.glow(lm, '#ffb040', 0.012, 0.8)
    cv.add('#fff0b0', lm)
    cv.add('#fff4d0', rect(cx - 0.004, cy - r, cx + 0.004, cy + r) * cv_disc * 0.8)
    # forested ridges in front
    K.hills(cv, 0.80, '#2f5a30', 0.035)
    for x, b, s in [(0.10, 0.86, 0.16), (0.16, 0.85, 0.12), (0.83, 0.85, 0.15), (0.90, 0.87, 0.18)] + ([(-0.16, 0.86, 0.16), (-0.08, 0.87, 0.2), (1.10, 0.86, 0.17), (1.17, 0.87, 0.14)] if WIDE else []):
        K.tree(cv, x, b, s, 'pine', leaf='#1f4a26', trunk='#3a2a1c')
    K.hills(cv, 0.90, '#1d3d22', 0.025)
    _crane(cv, 0.70, 0.25, 0.44)
    if WIDE:
        for (bx, by, bs) in ((-0.12, 0.26, 0.12), (-0.03, 0.20, 0.10), (0.05, 0.31, 0.09), (1.08, 0.18, 0.12), (1.17, 0.27, 0.10)):
            _crane(cv, bx, by, bs, col='#e8e4d8')
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. Tatlin's Tower
def hz_tatlins_tower():
    cv = Canvas(5203)
    cv.fill(vgrad('#7e1810', '#e88a52', 0.0, 0.88))
    cv.over('#f0e2c2', ell(0.72, 0.30, 0.19, soft=1.0) * 0.95)
    if WIDE:
        for (bx, ang) in ((-0.16, 0.42), (1.18, -0.38)):
            bm = poly([(bx - 0.01, 0.92), (bx + 0.01, 0.92), (bx + ang + 0.09, -0.05), (bx + ang - 0.05, -0.05)], soft=2.0)
            cv.add('#fff0c8', blur(bm, 0.01) * 0.35)
    # tower geometry: leaning axis from base B to top T
    B, T = (0.36, 0.90), (0.64, 0.11)
    L = math.hypot(T[0] - B[0], T[1] - B[1])
    ax, ay = (T[0] - B[0]) / L, (T[1] - B[1]) / L
    nx, ny = -ay, ax

    def P(t, th, k=1.0):
        r = (0.25 * (1 - t) + 0.06 * t) * k
        return (B[0] + (T[0] - B[0]) * t + nx * r * math.cos(th), B[1] + (T[1] - B[1]) * t + ny * r * math.cos(th)), math.sin(th)

    N = 160
    back, front = [], []
    for ph in (0.0, math.pi):
        for i in range(N):
            t0, t1 = i / N, (i + 1) / N
            (p0, z0), (p1, z1) = P(t0, ph + t0 * 2 * math.pi * 2.6), P(t1, ph + t1 * 2 * math.pi * 2.6)
            (back if (z0 + z1) < 0 else front).append((p0, p1, t0))
    struts_b, struts_f = [], []
    for i in range(1, 12):
        t = i / 12.0
        th = t * 2 * math.pi * 2.6
        (p0, z0), (p1, z1) = P(t, th), P(t, th + math.pi)
        (struts_f if abs(math.cos(th)) > 0.55 else struts_b).append((p0, p1))
    lw = lambda t: 0.022 * (1 - t) + 0.010 * t
    for grp in (0, 1, 2):
        segs = [(a, b) for (a, b, t) in back if int(t * 3) == grp]
        thin(cv, lines(segs, lw(grp / 3.0 + 0.15)), '#5a2216', sh=0.0, ol=0.35, ow=0.005)
    thin(cv, lines(struts_b, 0.006), '#5a2216', sh=0.0, ol=0.25, ow=0.004)
    # inclined spine girder
    s0 = (B[0] - nx * 0.21, B[1] - ny * 0.21)
    s1 = (T[0] - nx * 0.03, T[1] - ny * 0.03)
    sp = []
    for i in range(14):
        t0, t1 = i / 14.0, (i + 1) / 14.0
        a = (s0[0] + (s1[0] - s0[0]) * t0, s0[1] + (s1[1] - s0[1]) * t0)
        b = (s0[0] + (s1[0] - s0[0]) * t1 + nx * 0.03, s0[1] + (s1[1] - s0[1]) * t1 + ny * 0.03)
        sp.append((a, b))
    spine = union(line([s0, s1], 0.016), line([(s0[0] + nx * 0.03, s0[1] + ny * 0.03), (s1[0] + nx * 0.02, s1[1] + ny * 0.02)], 0.012), lines(sp, 0.006))
    thin(cv, spine, '#2a0c08', sh=0.2, ol=0.5)
    # glass volumes on the axis (upright): cube, pyramid, cylinder, half-sphere
    glass = '#b9d2da'
    q = lambda t: (B[0] + (T[0] - B[0]) * t, B[1] + (T[1] - B[1]) * t)
    x, y = q(0.17)
    cv.shape(rect(x - 0.085, y - 0.085, x + 0.085, y + 0.085), glass, bevel=0.01, gloss=0.6, shadow=0.3)
    cv.shape(poly([(x - 0.085, y - 0.085), (x - 0.05, y - 0.115), (x + 0.12, y - 0.115), (x + 0.085, y - 0.085)]), lighten(glass, 0.3), bevel=0.006, gloss=0.4, shadow=0)
    cv.shape(poly([(x + 0.085, y - 0.085), (x + 0.12, y - 0.115), (x + 0.12, y + 0.055), (x + 0.085, y + 0.085)]), darken(glass, 0.25), bevel=0.006, shadow=0)
    x, y = q(0.42)
    cv.shape(poly([(x - 0.08, y + 0.05), (x + 0.005, y - 0.09), (x + 0.08, y + 0.05)]), glass, bevel=0.01, gloss=0.6, shadow=0.3)
    cv.flat(poly([(x + 0.005, y - 0.09), (x + 0.08, y + 0.05), (x + 0.03, y + 0.05)]), darken(glass, 0.25), 0.8)
    x, y = q(0.63)
    cv.shape(union(rect(x - 0.045, y - 0.05, x + 0.045, y + 0.04), ell(x, y + 0.04, 0.045, 0.014), ell(x, y - 0.05, 0.045, 0.014)), glass, bevel=0.012, gloss=0.6, shadow=0.3)
    cv.flat(ell(x, y - 0.05, 0.045, 0.014), lighten(glass, 0.35), 0.9)
    x, y = q(0.82)
    cv.shape(ell(x, y + 0.01, 0.032) * band(-1, y + 0.012), glass, bevel=0.01, gloss=0.6, shadow=0.3)
    cv.glow(ell(q(0.42)[0], q(0.42)[1], 0.04), '#fff0c0', 0.04, 0.3)
    thin(cv, lines(struts_f, 0.007), '#2a0c08', sh=0.1, ol=0.4, ow=0.005)
    for grp in (0, 1, 2):
        segs = [(a, b) for (a, b, t) in front if int(t * 3) == grp]
        cv.shape(lines(segs, lw(grp / 3.0 + 0.15) * 1.2), '#3a120c', bevel=0.006, gloss=0.5, shadow=0.25, outline=0.6, ow=0.006)
    # mast at the top
    thin(cv, line([T, (T[0] + ax * 0.06, T[1] + ay * 0.06)], 0.008), '#2a0c08', sh=0.1)
    # city silhouette and ground
    xs = np.arange(XMIN - 0.05, XMAX + 0.05, 0.055)
    rs = [(x, 0.86 - 0.05 * cv.rng.random() - (0.04 if cv.rng.random() < 0.25 else 0), x + 0.05, 1.02) for x in xs]
    cv.shape(rects(rs), '#1c0e0c', bevel=0.004, shadow=0, gloss=0.1, outline=0.2)
    cv.over('#1c0e0c', band(0.90, 1.02))
    if WIDE:
        cv.over('#6a3a30', band(0.935, 0.965) * 0.8)
        cv.over('#f0e2c2', rects([(x, 0.885, x + 0.012, 0.895) for x in xs[::3]]) * 0.7)
        for tx in (-0.15, 1.05):
            cv.shape(rrect(tx, 0.905, tx + 0.11, 0.935, 0.006), '#c8a040', bevel=0.004, shadow=0.1, outline=0.4)
    cv.shape(poly([(B[0] - 0.24, 0.905), (B[0] + 0.14, 0.905), (B[0] + 0.12, 0.88), (B[0] - 0.22, 0.88)]), '#2a1410', bevel=0.004, shadow=0, outline=0.3)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. Planetary Weather Service
def _cumulus(cv, cx, base, s, col='#f2f5f8', under='#8a96a6'):
    m = union(ell(cx, base - s * 0.25, s * 0.55, s * 0.28), ell(cx - s * 0.3, base - s * 0.45, s * 0.3), ell(cx + s * 0.22, base - s * 0.55, s * 0.34),
              ell(cx - s * 0.02, base - s * 0.78, s * 0.32), ell(cx + s * 0.1, base - s * 1.0, s * 0.22))
    m = m * band(-1, base)
    cv.shape(m, vgrad(col, under, base - s * 1.2, base), bevel=s * 0.15, depth=1.2, gloss=0.1, shadow=0, outline=0.15)


def _ship_spray(cv, cx, wl, s):
    cv.shape(poly([(cx - s * 0.5, wl - s * 0.08), (cx + s * 0.5, wl - s * 0.08), (cx + s * 0.4, wl + s * 0.03), (cx - s * 0.45, wl + s * 0.03)]), '#eef2f4', bevel=0.006, shadow=0.15)
    cv.shape(rect(cx - s * 0.035, wl - s * 0.9, cx + s * 0.035, wl - s * 0.08), '#d8dee4', bevel=0.004, shadow=0.15)
    K.puff(cv, cx + s * 0.05, wl - s * 0.95, s * 0.22, n=5, col='#ffffff', drift=(s * 0.12, -s * 0.12), a=0.75)


def hz_planetary_weather_service():
    cv = Canvas(5204)
    sky2(cv, '#2f64a4', '#cfe0ec', '#ffffff', horizon=0.84, clouds=0.25)
    for (x, b, s) in [(0.08, 0.88, 0.32), (0.86, 0.88, 0.40)] + ([(-0.14, 0.88, 0.42), (1.12, 0.88, 0.36)] if WIDE else []):
        _cumulus(cv, x, b, s)
    cx, cy, r = 0.45, 0.52, 0.31
    # ocean, faint land, cloud bands and a hurricane
    T = noise(cv.rng, 4, 3)
    land = sphere_tex(T, cx, cy, r, 0.6, 0.9)
    lm = np.clip((land - 0.56) * 6, 0, 1)
    col = full3('#2a6cc0') * (1 - lm[..., None]) + C('#6a8a4a') * lm[..., None]
    Tc = ndi.gaussian_filter(noise(cv.rng, 7, 3), (1.0, 18.0))
    cl = sphere_tex(Tc, cx, cy, r, 0.5, 0.9, 0.1)
    cmask = np.clip((cl - 0.50) * 4.5, 0, 1)
    col = col * (1 - 0.85 * cmask[..., None]) + 0.85 * cmask[..., None]
    hx, hy, hr = cx - 0.07, cy - 0.05, 0.12
    ddx, ddy = XN - hx, YN - hy
    rr = np.sqrt(ddx * ddx + ddy * ddy) / hr
    th = np.arctan2(ddy, ddx)
    arm = (np.cos(2 * th + 5.5 * np.log(rr + 0.06)) * 0.5 + 0.5) ** 1.6
    hur = np.clip(arm * np.exp(-(rr * 1.05) ** 2) * 1.9 + np.exp(-(rr * 2.2) ** 2) * 0.9, 0, 1)
    eye = np.exp(-(rr * 9.0) ** 2)
    col = col * (1 - hur[..., None]) + hur[..., None]
    col = col * (1 - 0.8 * eye[..., None]) + C('#123a6a') * 0.8 * eye[..., None]
    sphere(cv, cx, cy, r, np.clip(col, 0, 1), atmo='#8fd0ff', amb=0.25, rimc='#bfe6ff', rim=0.5)
    # sea at the bottom
    sea = band(0.84, 1.02, 1.0)
    cv.over(vgrad('#5f8eb0', '#21405e', 0.84, 1.0), sea)
    nn = noise(cv.rng, 30, 2)
    stp = (np.sin(np.clip((YN - 0.84) / 0.16, 0, 1) ** 0.6 * 40 + nn * 5) > 0.75).astype(np.float32)
    cv.add('#ffffff', ndi.gaussian_filter(stp, (0.8 * U / 384, 5 * U / 384)) * sea * 0.3)
    # satellite + weather balloon
    K.satellite(cv, 0.80, 0.17, s=0.30, ang=-22)
    bx, by = 0.84, 0.52
    thin(cv, line([(bx, by + 0.065), (bx - 0.005, by + 0.17)], 0.004), '#5a6470', sh=0.0, ol=0.3, ow=0.004)
    cv.shape(rect(bx - 0.022, by + 0.165, bx + 0.012, by + 0.20), '#e0a030', bevel=0.006, gloss=0.4, shadow=0.2)
    cv.shape(union(ell(bx, by, 0.07, 0.075), poly([(bx - 0.03, by + 0.05), (bx + 0.03, by + 0.05), (bx, by + 0.075)])), '#f6f6f2', bevel=0.04, depth=1.4, gloss=0.6, shadow=0.25)
    if WIDE:
        _ship_spray(cv, -0.10, 0.905, 0.16)
        _ship_spray(cv, 1.10, 0.92, 0.14)
        for (px, py) in ((-0.17, 0.30), (1.05, 0.38)):
            pm = union(ell(px, py, 0.05, 0.010), poly([(px - 0.01, py), (px + 0.02, py - 0.03), (px + 0.03, py - 0.03), (px + 0.015, py)]),
                       poly([(px + 0.035, py), (px + 0.05, py - 0.02), (px + 0.055, py - 0.02), (px + 0.05, py)]))
            cv.shape(pm, '#f6f8fa', bevel=0.004, gloss=0.5, shadow=0.15, outline=0.4, ow=0.004)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Basic Income Trust (National)
def _open_hand(cv, px, py, s, skin='#e2a87e', sleeve='#4f7fb0'):
    """Palm-up open hand in side view, fingers to the RIGHT, forearm coming up from the lower LEFT."""
    dk = darken(skin, 0.18)
    arm = line([(px - s * 0.16, py + s * 0.04), (px - s * 0.42, py + s * 0.36)], s * 0.17)
    cv.shape(arm, skin, bevel=0.03, gloss=0.2, shadow=0.3)
    cuff = line([(px - s * 0.34, py + s * 0.26), (px - s * 0.62, py + s * 0.62)], s * 0.22)
    cv.shape(cuff, sleeve, bevel=0.03, gloss=0.3, shadow=0.3)
    cv.shape(line([(px - s * 0.33, py + s * 0.25), (px - s * 0.38, py + s * 0.31)], s * 0.23), lighten(sleeve, 0.25), bevel=0.012, gloss=0.4, shadow=0.15)
    # fingers (back to front), then palm, then thumb
    for k, (dy, ln) in enumerate(((-0.03, 0.30), (-0.005, 0.33), (0.02, 0.31), (0.045, 0.26))):
        y = py + s * dy
        f = line([(px + s * 0.04, y), (px + s * ln * 0.75, y + s * 0.005), (px + s * ln, y - s * 0.05)], s * 0.062)
        cv.shape(f, mix(dk, skin, k / 3.0), bevel=0.012, gloss=0.3, shadow=0.15, outline=0.45, ow=0.006)
    palm = poly([(px - s * 0.18, py - s * 0.03), (px + s * 0.10, py - s * 0.045), (px + s * 0.12, py + s * 0.06), (px - s * 0.17, py + s * 0.09)], soft=2.0)
    cv.shape(palm, skin, bevel=0.025, gloss=0.25, shadow=0.15, outline=0.45)
    cv.mul(arc(px - s * 0.02, py - s * 0.02, s * 0.10, s * 0.035, 10, 170, 0.005) * palm, 0.25)
    thumb = line([(px - s * 0.12, py - s * 0.0), (px - s * 0.11, py - s * 0.10), (px - s * 0.05, py - s * 0.16)], s * 0.07)
    cv.shape(thumb, skin, bevel=0.014, gloss=0.3, shadow=0.2, outline=0.5, ow=0.006)


def hz_basic_income_trust():
    cv = Canvas(5205)
    sky2(cv, '#5f9fda', '#f6e8c8', '#ffffff', horizon=0.64, clouds=0.3, sun=(0.84, 0.16, 0.05, '#fff2c0'))
    # sober stone buildings around the square
    stone = '#e6dcc4'
    blocks = [(-0.02, 0.44, 0.30), (0.30, 0.50, 0.70), (0.70, 0.42, 1.02)] + ([(XMIN - 0.1, 0.48, -0.02), (1.02, 0.47, XMAX + 0.1)] if WIDE else [])
    for (x0, top, x1) in blocks:
        cv.shape(rect(x0, top, x1, 0.645), stone, bevel=0.01, gloss=0.1, shadow=0.15, outline=0.3)
        n_ = max(1, int((x1 - x0) / 0.06))
        cv.over('#8fa8b8', rects([(x0 + (x1 - x0) * (i + 0.25) / n_, top + 0.04, x0 + (x1 - x0) * (i + 0.7) / n_, 0.60) for i in range(n_)]) * 0.55)
    for x, s in [(0.03, 0.30), (0.95, 0.32)] + ([(-0.17, 0.3), (1.17, 0.28)] if WIDE else []):
        K.tree(cv, x, 0.67, s, leaf='#4f9a3c')
    K.land(cv, '#d8ccb0', 0.64, haze_col=None, rough=0.12)
    pav = lines([((0.5 + (x - 0.5) * 0.4, 0.645), (x * 1.0 + (x - 0.5) * 1.2, 1.02)) for x in np.arange(XMIN - 1.0, XMAX + 1.0, 0.09)], 0.003)
    cv.mul(pav * band(0.645, 1.02), 0.15)
    cv.mul(rects([(XMIN - 0.1, y, XMAX + 0.1, y + 0.003) for y in (0.67, 0.71, 0.77, 0.85, 0.95)]), 0.12)
    # circle of people around the coin
    ccx, ccy, cr = 0.52, 0.42, 0.30
    cv.over('#fff4d0', ring(ccx, ccy, cr, cr, 0.012) * 0.55 * (1 - band(0.66, 2)))
    cols = ['#d0503a', '#3f7fc0', '#e0a030', '#4f9a5a', '#8a5ab0', '#e07a9a', '#2f8f8f', '#c0703a']
    k = 0
    for a in range(0, 360, 36):
        x, y = ccx + cr * math.cos(math.radians(a)), ccy + cr * math.sin(math.radians(a))
        if y > 0.62 or (x < 0.31 and y < 0.31):
            continue
        cv.shape(person(x, y + 0.055, 0.12, skirt=(k % 2 == 1)), cols[k % len(cols)], bevel=0.01, gloss=0.3, shadow=0.25, outline=0.5, ow=0.006)
        k += 1
    # the coin and the receiving hand
    cv.glow(ell(0.52, 0.42, 0.11), '#ffd860', 0.06, 0.8)
    cv.shape(ell(0.52, 0.42, 0.105, 0.11), '#b88a20', bevel=0.02, gloss=0.4, shadow=0.35)
    cv.shape(ell(0.51, 0.415, 0.095, 0.10), '#f2c84a', bevel=0.03, gloss=0.8, shadow=0, outline=0.3)
    cv.shape(ring(0.51, 0.415, 0.068, 0.072, 0.010), '#c89a2a', bevel=0.004, depth=-1.0, shadow=0, outline=0, gloss=0.2)
    cv.shape(star(0.51, 0.418, 0.04, 5, 0.45), '#d8a830', bevel=0.008, depth=-1.0, shadow=0, outline=0.2, gloss=0.3)
    cv.add('#ffffff', ell(0.47, 0.37, 0.03, 0.015, soft=2.0) * 0.6)
    _open_hand(cv, 0.53, 0.70, 0.78)
    if WIDE:
        # fountain on the right of the square
        fx = 1.08
        cv.shape(ell(fx, 0.80, 0.13, 0.035), '#d2c6aa', bevel=0.01, shadow=0.25)
        cv.flat(ell(fx, 0.795, 0.11, 0.025), '#7fbfe0', 0.9)
        cv.shape(rect(fx - 0.012, 0.68, fx + 0.012, 0.795), '#d2c6aa', bevel=0.006, shadow=0.1)
        X.geyser(cv, fx, 0.70, 0.10, '#e8f6ff', 0.02)
        cv.shape(person(-0.15, 0.86, 0.13), '#6a5a9a', bevel=0.01, gloss=0.3, shadow=0.25)
        cv.shape(person(-0.06, 0.86, 0.08), '#e0a030', bevel=0.01, gloss=0.3, shadow=0.25)
    return fin(cv, 'silver', 'silver')


# ============================================================== 6. Lifelong Learning Centre (National)
def hz_lifelong_learning():
    cv = Canvas(5206)
    sky2(cv, '#79acd8', '#f8e4b8', '#fff6e0', horizon=0.60, clouds=0.3, sun=(0.86, 0.15, 0.045, '#fff2c8'))
    K.hills(cv, 0.585, '#8ab866', 0.02)
    # old timber-framed farmhouse in the background
    hx, hb = 0.19, 0.62
    cv.shape(rect(hx - 0.13, hb - 0.12, hx + 0.13, hb), '#f2e6cc', bevel=0.008, shadow=0.2)
    cv.over('#5a3a24', union(rects([(hx - 0.13, hb - 0.12, hx - 0.115, hb), (hx + 0.115, hb - 0.12, hx + 0.13, hb), (hx - 0.13, hb - 0.065, hx + 0.13, hb - 0.055), (hx - 0.01, hb - 0.12, hx + 0.005, hb)]),
                             lines([((hx - 0.12, hb), (hx - 0.01, hb - 0.12)), ((hx + 0.12, hb), (hx + 0.005, hb - 0.12))], 0.008)) * 0.85)
    cv.shape(poly([(hx - 0.16, hb - 0.115), (hx, hb - 0.24), (hx + 0.16, hb - 0.115)]), '#a0482c', bevel=0.012, shadow=0.15)
    if WIDE:
        # library tower and a glass workshop
        cv.shape(rect(1.02, 0.22, 1.13, 0.62), '#c8a27a', bevel=0.012, shadow=0.2)
        cv.over('#3a5a7a', rects([(1.04, 0.26 + 0.07 * i, 1.11, 0.30 + 0.07 * i) for i in range(5)]) * 0.85)
        cv.shape(poly([(1.0, 0.225), (1.075, 0.15), (1.15, 0.225)]), '#5a6a5a', bevel=0.01)
        cv.shape(rect(-0.22, 0.48, -0.02, 0.62), '#9fd0e6', bevel=0.008, gloss=0.6, shadow=0.2)
        cv.mul(lines([((-0.22 + 0.04 * i, 0.48), (-0.22 + 0.04 * i, 0.62)) for i in range(1, 5)], 0.004), 0.4)
        cv.shape(person(-0.15, 0.61, 0.09), '#3f7fc0', bevel=0.008, shadow=0.1)
        cv.shape(rrect(-0.09, 0.565, -0.05, 0.605, 0.006), '#b0b8c0', bevel=0.006, shadow=0.1)
        for x in (-0.20, 1.20):
            K.tree(cv, x, 0.64, 0.24, leaf='#4f9a3c')
    K.land(cv, '#6fa84a', 0.60, haze_col=None, rough=0.2)
    # open book
    bx, by, bw = 0.36, 0.83, 0.56
    cover = poly([(bx - bw / 2 - 0.02, by - 0.03), (bx, by - 0.01), (bx + bw / 2 + 0.02, by - 0.03), (bx + bw / 2 + 0.03, by + 0.11), (bx, by + 0.13), (bx - bw / 2 - 0.03, by + 0.11)])
    cv.shape(cover, '#8a5a30', bevel=0.014, gloss=0.3, shadow=0.45)
    for sgn in (-1, 1):
        pg = poly([(bx, by + 0.095), (bx + sgn * bw / 2, by + 0.075), (bx + sgn * bw / 2, by - 0.04), (bx + sgn * bw * 0.25, by - 0.07), (bx, by - 0.03)], soft=1.0)
        cv.shape(pg, '#f6eedc', bevel=0.022, depth=0.8, gloss=0.15, shadow=0.15, outline=0.45)
        lm = lines([((bx + sgn * 0.05, by - 0.015 + k * 0.026), (bx + sgn * (bw / 2 - 0.04), by - 0.035 + k * 0.026)) for k in range(4)], 0.006)
        cv.mul(lm * pg, 0.35)
    cv.mul(rect(bx - 0.005, by - 0.03, bx + 0.005, by + 0.10), 0.4)
    # pages lifting off the right-hand page into a staircase
    sw, sr, x0, y0, n = 0.125, 0.125, 0.40, 0.745, 4
    pts = [(x0, y0)]
    for i in range(n):
        pts += [(x0 + sw * (i + 1), y0 - sr * i)]
        if i < n - 1:
            pts += [(x0 + sw * (i + 1), y0 - sr * (i + 1))]
    pts += [(x0 + sw * n, y0 - sr * (n - 1) + 0.07), (x0 + 0.07, y0 + 0.09)]
    stair = poly(pts, soft=0.8)
    curl = poly(bez((bx + 0.03, by - 0.03), (0.37, 0.76), (x0 + 0.01, y0)) + [(x0 + 0.06, y0 + 0.06), (bx + 0.15, by - 0.05)], soft=1.0)
    cv.shape(curl, '#fbf5e6', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.45)
    cv.shape(stair, vgrad('#fbf6ea', '#e6dac0', y0 - sr * n, y0 + 0.1), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.55)
    cv.mul(lines([((x0 - 0.1, y), (x0 + sw * n + 0.1, y)) for y in np.arange(y0 - sr * n + 0.02, y0 + 0.1, 0.0125)], 0.0035) * stair, 0.22)
    cv.add('#ffffff', rects([(x0 + sw * i, y0 - sr * i, x0 + sw * (i + 1) - 0.004, y0 - sr * i + 0.012) for i in range(n)]) * stair * 0.5)
    cv.mul(rects([(x0 + sw * (i + 1) - 0.012, y0 - sr * (i + 1), x0 + sw * (i + 1), y0 - sr * i) for i in range(n - 1)]) * stair, 0.15)
    # people of every age climbing: child, teenager, adult, elder with a stick
    who = [(0, 0.13, '#e0a030', 0.0, False), (1, 0.17, '#4f9a5a', 0.0, False), (2, 0.21, '#3f6fb0', 0.0, True), (3, 0.19, '#8a6aa8', 0.6, False)]
    for (i, s_, c, stoop, skirt) in who:
        x = x0 + sw * (i + 0.45)
        top = y0 - sr * i
        skin = ('#dca67e', '#8d5c3e', '#e6bd98', '#c98f66')[i]
        _, _, (hx_, hy_, hr_) = EV.person(cv, x, top - 0.002, s_ * (1.08 if i else 1.12), c, skin, d=1, arm=(20, 80) if i < 3 else (30, 62), arm2=-22, stride=0.075, lean=0.12 + 0.5 * stoop,
                                          legs=('#3a5a8a', '#2f3a4e', '#3a3444', '#4a4658')[i], robe=0.30 if skirt else None, hat=('hair', 'hair', 'pony', 'hair')[i], hatc=('#6a4020', '#16110e', '#7a3a1a', '#eceae6')[i], ol=0.6,
                                          slim=1.0 if i else 1.10)
        if i == 0:                                                                          # a satchel, a book, glasses
            cv.shape(rrect(x - s_ * 0.30, top - s_ * 0.80, x - s_ * 0.10, top - s_ * 0.46, 0.008), '#c8402a', bevel=0.010, gloss=0.4, shadow=0.25, outline=0.5, ow=0.006)
        if i == 1:
            cv.shape(rot(rrect(x + s_ * 0.17, top - s_ * 0.70, x + s_ * 0.36, top - s_ * 0.44, 0.004), 12, x + s_ * 0.26, top - s_ * 0.57), '#2a62b0', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5, ow=0.006)
        if i == 3:
            cv.over('#2a2420', union(ring(hx_ + hr_ * 0.52, hy_ - hr_ * 0.02, hr_ * 0.30, hr_ * 0.28, hr_ * 0.10), line([(hx_ + hr_ * 0.2, hy_ - hr_ * 0.02), (hx_ - hr_ * 0.45, hy_ - hr_ * 0.10)], hr_ * 0.09)) * 0.85)
    xs_, top = x0 + sw * 3.45, y0 - sr * 3
    thin(cv, union(line([(xs_ + 0.066, top - 0.002), (xs_ + 0.060, top - 0.098)], 0.009), arc(xs_ + 0.050, top - 0.098, 0.010, 0.010, 180, 360, 0.008)), '#5a3a24', sh=0.1, ol=0.5, ow=0.005)
    return fin(cv, 'silver', 'silver')


def hz_broadacre_city():
    cv = Canvas(5207)
    hz = 0.33
    sky2(cv, '#4f94d8', '#f2e6c4', '#ffffff', horizon=hz, clouds=0.25)
    K.hills(cv, hz - 0.005, '#9ab88a', 0.012)
    cv.over(vgrad('#a8c070', '#5f9a38', hz, 1.0), band(hz, 1.02, 1.0))
    F, Hc = 0.55, 0.30

    def P(u, d):
        return (0.5 + u * F / d, hz + Hc / d)

    cell = 0.5
    pal = ['#7fbf46', '#5f9e36', '#a6c85a', '#c9a868', '#4f8a32', '#93c050']
    us = np.arange(-14, 14) * cell
    ds = [0.32 + cell * j for j in range(0, 22)]
    plot_ps, plot_cs = [], []
    for j in range(len(ds) - 1):
        d0, d1 = ds[j], ds[j + 1]
        for i, u0 in enumerate(us):
            u1 = u0 + cell
            pts = [P(u0, d0), P(u1, d0), P(u1, d1), P(u0, d1)]
            if max(p[0] for p in pts) < XMIN - 0.1 or min(p[0] for p in pts) > XMAX + 0.1:
                continue
            h = (i * 7 + j * 11 + (i * j) % 5) % len(pal)
            plot_ps.append(pts)
            plot_cs.append(pal[h])
    for c in set(plot_cs):
        cv.over(c, polys([p for p, cc in zip(plot_ps, plot_cs) if cc == c], soft=0.4))
    # haze toward the horizon
    cv.over('#e8e6c8', np.clip(1 - (YN - hz) / 0.18, 0, 1) * band(hz, 1.02) * 0.6)
    # plot boundaries, roads every 4 cells (u) and 3 cells (d)
    gl = []
    for u in us:
        gl.append((P(u, ds[0]), P(u, ds[-1])))
    for d in ds:
        gl.append((P(us[0], d), P(us[-1] + cell, d)))
    cv.mul(lines(gl, 0.003) * band(hz, 1.02), 0.25)
    roads = []
    for u in us[::4]:
        w = 0.035
        roads.append([P(u - w, ds[0]), P(u + w, ds[0]), P(u + w, ds[-1]), P(u - w, ds[-1])])
    for d in ds[::3]:
        w = 0.035
        roads.append([P(us[0], d - w), P(us[-1], d - w), P(us[-1], d + w), P(us[0], d + w)])
    cv.over('#ead8a4', polys(roads, soft=0.5) * band(hz + 0.005, 1.02))
    # houses with deep eaves, orchard trees: collected into a few batched masks (hundreds of tiny shapes)
    walls, wins, roofs, trees, orch = [], [], [], [], []
    for j in range(len(ds) - 2, -1, -1):
        d0, d1 = ds[j], ds[j + 1]
        dm = (d0 + d1) / 2
        if dm > 6:
            continue
        for i, u0 in enumerate(us):
            uc = u0 + cell / 2
            x, y = P(uc, dm)
            if x < XMIN - 0.05 or x > XMAX + 0.05:
                continue
            k = 1.0 / dm
            h = (i * 3 + j * 5) % 4
            if h == 3:
                for (a, b) in ((-0.12, -0.08), (0.08, -0.06), (-0.04, 0.08), (0.12, 0.1)):
                    tx, ty = P(uc + a, dm + b)
                    orch.append((tx, ty - 0.012 * k, 0.026 * k, 0.026 * k))
                continue
            hw, hh = 0.13 * k * F, 0.035 * k
            yb_ = y + 0.01 * k
            walls.append((x - hw, yb_ - hh, x + hw, yb_))
            wins.append((x - hw * 0.7, yb_ - hh * 0.7, x + hw * 0.2, yb_ - hh * 0.3))
            roofs.append([(x - hw * 1.35, yb_ - hh * 0.95), (x + hw * 1.35, yb_ - hh * 0.95), (x + hw * 1.15, yb_ - hh * 1.5), (x - hw * 1.15, yb_ - hh * 1.5)])
            tx, ty = P(uc + 0.17, dm - 0.12)
            trees.append((tx, ty - 0.02 * k, 0.03 * k, 0.03 * k))
    cv.shape(ells(orch), '#3f7a2a', bevel=0.008, shadow=0.3, sh_off=(0.008, 0.006), sh_blur=0.008, outline=0.3, gloss=0.2)
    cv.shape(rects(walls), '#efe2c6', bevel=0.003, shadow=0.35, sh_off=(0.008, 0.005), sh_blur=0.008, outline=0.35, gloss=0.1)
    cv.over('#4a6a80', rects(wins, soft=0.4) * 0.8)
    cv.shape(polys(roofs), '#8a4a2a', bevel=0.004, shadow=0.3, sh_off=(0.006, 0.004), sh_blur=0.006, outline=0.35, gloss=0.2)
    cv.shape(ells(trees), '#2f6a26', bevel=0.01, shadow=0.3, sh_off=(0.008, 0.006), sh_blur=0.008, outline=0.3, gloss=0.2)
    # teardrop personal aircraft and its shadow on the fields
    cv.mul(rot(ell(0.50, 0.64, 0.11, 0.022, soft=5.0), 8, 0.5, 0.64), 0.35)
    ac_x, ac_y, L = 0.60, 0.19, 0.34
    body = union(ell(ac_x - L * 0.18, ac_y, L * 0.28, L * 0.13), poly([(ac_x - L * 0.12, ac_y - L * 0.12), (ac_x + L * 0.5, ac_y - L * 0.015), (ac_x + L * 0.5, ac_y + L * 0.015), (ac_x - L * 0.12, ac_y + L * 0.12)], soft=1.0))
    wing = poly([(ac_x - L * 0.06, ac_y + L * 0.02), (ac_x + L * 0.22, ac_y + L * 0.03), (ac_x + L * 0.30, ac_y + L * 0.12), (ac_x + L * 0.14, ac_y + L * 0.12)])
    fin_ = poly([(ac_x + L * 0.34, ac_y - L * 0.01), (ac_x + L * 0.44, ac_y - L * 0.14), (ac_x + L * 0.52, ac_y - L * 0.14), (ac_x + L * 0.48, ac_y)])
    cv.shape(rot(fin_, 6, ac_x, ac_y), '#c8402c', bevel=0.006, gloss=0.4, shadow=0.2)
    cv.shape(rot(body, 6, ac_x, ac_y), '#f2f4f6', bevel=0.03, depth=1.4, gloss=0.8, shadow=0.25)
    cv.shape(rot(ell(ac_x - L * 0.26, ac_y - L * 0.04, L * 0.12, L * 0.055), 6, ac_x, ac_y), '#3a6a9a', bevel=0.008, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(rot(wing, 6, ac_x, ac_y), '#d8dde2', bevel=0.008, gloss=0.4, shadow=0.2)
    cv.flat(rot(rect(ac_x - L * 0.40, ac_y + L * 0.04, ac_x + L * 0.40, ac_y + L * 0.065), 6, ac_x, ac_y) * rot(body, 6, ac_x, ac_y), '#c8402c', 0.85)
    if WIDE:
        for (px, py, s) in ((-0.12, 0.12, 0.12), (1.12, 0.23, 0.10)):
            pm = union(ell(px - s * 0.1, py, s * 0.3, s * 0.12), poly([(px, py - s * 0.1), (px + s * 0.5, py - s * 0.01), (px + s * 0.5, py + s * 0.01), (px, py + s * 0.1)]))
            cv.shape(pm, '#eef0f2', bevel=0.01, gloss=0.6, shadow=0.15)
    return fin(cv, 'gold', 'gold')


# ============================================================== 8. Antarctic World Park
def _penguin(cv, cx, base, h, facing=1):
    """Emperor penguin standing, facing right (facing=1) or left (-1)."""
    f = facing
    blk, wht = '#161a24', '#f6f8fa'
    body = union(ell(cx, base - h * 0.38, h * 0.22, h * 0.39), ell(cx + f * h * 0.03, base - h * 0.80, h * 0.12, h * 0.12),
                 poly([(cx - h * 0.2, base - h * 0.45), (cx + f * h * 0.15, base - h * 0.85), (cx + f * h * 0.15, base - h * 0.62), (cx + h * 0.2, base - h * 0.45)]))
    cv.mul(ell(cx + 0.06, base, h * 0.3, h * 0.04, soft=4.0), 0.3)
    cv.shape(body, blk, bevel=0.03, gloss=0.5, shadow=0.3, outline=0.5)
    belly = inter(ell(cx + f * h * 0.07, base - h * 0.36, h * 0.15, h * 0.35), body)
    cv.shape(belly, vgrad('#fff2b0', wht, base - h * 0.72, base - h * 0.45), bevel=0.02, gloss=0.3, shadow=0, outline=0.15)
    cv.flat(ell(cx + f * h * 0.10, base - h * 0.66, h * 0.07, h * 0.05) * belly, '#ffd060', 0.7)
    ear = rot(ell(cx + f * h * 0.03, base - h * 0.72, h * 0.035, h * 0.075), -f * 20, cx + f * h * 0.03, base - h * 0.72)
    cv.shape(ear, '#f2a020', bevel=0.008, gloss=0.4, shadow=0, outline=0.3, ow=0.005)
    beak = poly([(cx + f * h * 0.11, base - h * 0.83), (cx + f * h * 0.27, base - h * 0.775), (cx + f * h * 0.11, base - h * 0.785)])
    cv.shape(beak, blk, bevel=0.006, shadow=0, outline=0.4, ow=0.005)
    cv.flat(poly([(cx + f * h * 0.12, base - h * 0.795), (cx + f * h * 0.22, base - h * 0.783), (cx + f * h * 0.12, base - h * 0.788)]), '#f08a40', 0.9)
    flip = rot(ell(cx - f * h * 0.12, base - h * 0.40, h * 0.05, h * 0.2), f * 12, cx - f * h * 0.12, base - h * 0.4)
    cv.shape(flip, '#262c38', bevel=0.012, gloss=0.4, shadow=0.15, outline=0.4)
    cv.shape(ells([(cx - h * 0.05, base - h * 0.01, h * 0.06, h * 0.02), (cx + f * h * 0.08, base - h * 0.01, h * 0.06, h * 0.02)]), '#2a2a30', bevel=0.004, shadow=0)
    cv.add('#ffffff', ell(cx + f * h * 0.05, base - h * 0.84, h * 0.02, soft=1.0) * 0.6)


def hz_antarctic_world_park():
    cv = Canvas(5208)
    sky2(cv, '#2a74cc', '#e4f4fc', '#ffffff', horizon=0.56, clouds=0.12)
    K.mountains(cv, 0.565, '#b8d0e4', n=4, height=0.20, snow=True)
    sea = band(0.56, 1.02, 0.8)
    cv.over(vgrad('#1d4468', '#0f2a44', 0.56, 0.70), sea)
    cv.add('#ffffff', np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * sea * 0.12)
    # icebergs
    for (x, y, s) in [(0.10, 0.62, 0.10), (0.30, 0.595, 0.05), (0.78, 0.60, 0.06)] + ([(-0.14, 0.61, 0.12), (1.16, 0.60, 0.09)] if WIDE else []):
        m = poly([(x - s, y), (x - s * 0.7, y - s * 0.5), (x - s * 0.1, y - s * 0.75), (x + s * 0.5, y - s * 0.55), (x + s, y)], soft=1.0)
        cv.shape(m, '#e4f6ff', bevel=0.012, gloss=0.4, shadow=0, outline=0.3)
        cv.flat(poly([(x + s * 0.0, y), (x - s * 0.1, y - s * 0.75), (x + s * 0.5, y - s * 0.55), (x + s, y)]) * m, '#8cc8e8', 0.55)
        cv.over('#8fd0f0', ell(x, y + 0.006, s * 1.0, 0.008, soft=2.0) * 0.5)
    # research station on its rocky point
    rk = poly([(0.62, 0.66), (0.66, 0.60), (0.76, 0.585), (0.90, 0.59), (0.98, 0.64), (0.98, 0.68)], soft=1.0)
    cv.shape(rk, '#4a4a50', bevel=0.012, gloss=0.1, shadow=0.15)
    cv.flat(poly([(0.66, 0.60), (0.76, 0.585), (0.90, 0.59), (0.85, 0.60), (0.70, 0.61)]), '#f4f8fc', 0.9)
    cv.shape(rect(0.73, 0.535, 0.88, 0.595), '#d8302a', bevel=0.008, gloss=0.4, shadow=0.25)
    cv.shape(rect(0.72, 0.525, 0.89, 0.54), '#f2f2f2', bevel=0.004, shadow=0.1)
    cv.over('#2a3a5a', rects([(0.75 + 0.035 * i, 0.552, 0.765 + 0.035 * i, 0.567) for i in range(4)]) * 0.9)
    thin(cv, line([(0.925, 0.60), (0.925, 0.43)], 0.006), '#e8ecef', sh=0.1, ol=0.4, ow=0.004)
    cv.shape(union(*[rot(rect(0.92, 0.36, 0.93, 0.43), a, 0.925, 0.43) for a in (0, 120, 240)]), '#f4f6f8', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    thin(cv, line([(0.68, 0.605), (0.68, 0.42)], 0.006), '#c8ccd0', sh=0.1, ol=0.4, ow=0.004)
    fl = rect(0.683, 0.42, 0.76, 0.47)
    cv.shape(fl, '#f4f4f4', bevel=0.004, shadow=0.15, outline=0.45, ow=0.004)
    cv.flat(rects([(0.683, 0.42, 0.76, 0.437), (0.683, 0.453, 0.76, 0.47)]), '#d8302a', 0.95)
    # foreground ice shelf
    ice = poly([(XMIN - 0.1, 0.70), (0.2, 0.68), (0.6, 0.69), (XMAX + 0.1, 0.68), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)], soft=1.0)
    cv.shape(ice, vgrad('#ffffff', '#b8dcf0', 0.68, 1.0), bevel=0.02, gloss=0.3, shadow=0.0, outline=0.3)
    cv.add('#ffffff', np.clip((noise(cv.rng, 12, 3) - 0.5) * 2, 0, 1) * ice * 0.25)
    cv.mul(np.clip((noise(cv.rng, 8, 2) - 0.55) * 3, 0, 1) * ice * band(0.75, 1.1), 0.08)
    if WIDE:
        _penguin(cv, -0.13, 0.84, 0.20, facing=1)
        _penguin(cv, -0.03, 0.82, 0.16, facing=-1)
        for (x, y) in ((1.05, 0.80), (1.18, 0.86)):
            sm = union(ell(x, y, 0.07, 0.025), ell(x - 0.06, y - 0.012, 0.025, 0.02))
            cv.shape(sm, '#6a7480', bevel=0.012, gloss=0.4, shadow=0.25)
        # expedition ship anchored beyond the berg
        sx = -0.04
        cv.shape(poly([(sx - 0.08, 0.632), (sx + 0.09, 0.632), (sx + 0.075, 0.648), (sx - 0.07, 0.648)]), '#f4f6f8', bevel=0.004, shadow=0)
        cv.shape(rect(sx - 0.02, 0.612, sx + 0.04, 0.634), '#f4f6f8', bevel=0.003, shadow=0)
        cv.flat(rect(sx + 0.01, 0.60, sx + 0.025, 0.614), '#d8302a', 0.95)
    _penguin(cv, 0.43, 0.94, 0.64, facing=1)
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. Transaqua
def _acacia(cv, x, base, s, leaf='#4f6a2a'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, s, leaf, '#4a3220', half=0.46, top=0.74, thick=0.11)


def hz_transaqua():
    cv = Canvas(5209)
    hz = 0.46
    sky2(cv, '#3a74b8', '#f8c88a', '#fff0d4', horizon=hz, clouds=0.18, sun=(0.84, 0.37, 0.045, '#ffe0a0'))
    # distant restored lake with green shores
    cv.over(vgrad('#3f8fd0', '#2a6fb0', hz, hz + 0.05), band(hz, hz + 0.05, 1.0))
    cv.add('#ffe8b0', np.clip(1 - np.abs(XN - 0.84) / 0.06, 0, 1) * band(hz, hz + 0.05) * 0.5)
    sh = band(hz + 0.045, hz + 0.085, 1.0)
    cv.over(vgrad('#6aae4a', '#4f8a34', hz + 0.045, hz + 0.085), sh)
    cv.over('#2f6a26', np.clip((noise(cv.rng, 40, 1) - 0.5) * 3, 0, 1) * sh * 0.6)
    # dry savanna
    lm = band(hz + 0.08, 1.02, 1.0)
    cv.over(vgrad('#e8b066', '#b0582a', hz + 0.08, 1.0), lm)
    nn = noise(cv.rng, 10, 3)
    cv.img = np.clip(cv.img * (1 - 0.18 * lm[..., None] * (nn[..., None] - 0.5) * 2), 0, 1)
    cv.over('#f4d090', np.clip(1 - (YN - hz - 0.08) / 0.08, 0, 1) * lm * 0.5)
    cr = []
    for _ in range(int(30 * (XMAX - XMIN))):
        x, y = randx(cv.rng), hz + 0.2 + 0.8 * cv.rng.random() * (1 - hz - 0.2)
        cr.append(((x, y), (x + (cv.rng.random() - 0.5) * 0.08, y + (cv.rng.random() - 0.5) * 0.02)))
    cv.mul(lines(cr, 0.003) * lm, 0.25)
    # green irrigated strips along the canal
    vx, vy = 0.54, hz + 0.075

    def edge(x_bottom):
        return [(x_bottom, 1.03), (vx + (x_bottom - vx) * 0.04, vy)]

    gm = poly([(0.02, 1.03), (vx - 0.03, vy), (vx + 0.03, vy), (1.04, 1.03)], soft=1.0)
    cv.over(vgrad('#6aa83e', '#4f8a2a', vy, 1.0), gm * 0.9)
    cv.mul(lines([((x, 1.03), (vx + (x - vx) * 0.04, vy)) for x in (0.08, 0.14, 0.86, 0.94)], 0.004) * gm, 0.3)
    bank = poly([(0.14, 1.03), (vx - 0.016, vy), (vx + 0.016, vy), (0.92, 1.03)], soft=0.8)
    cv.shape(bank, vgrad('#f0dcae', '#d8bc88', vy, 1.0), bevel=0.006, shadow=0, gloss=0.2, outline=0.3)
    water = poly([(0.22, 1.03), (vx - 0.010, vy + 0.002), (vx + 0.010, vy + 0.002), (0.84, 1.03)], soft=0.8)
    cv.over(vgrad('#3f8fd8', '#1f5aa8', vy, 1.0), water)
    cv.add('#ffffff', np.clip(1 - np.abs(XN - (vx + (YN - vy) * -0.02)) / np.clip((YN - vy) * 0.25, 0.002, 1), 0, 1) * water * 0.25)
    stp = (np.sin(np.clip((YN - vy) / (1 - vy), 0, 1) ** 0.5 * 60 + nn * 4) > 0.8).astype(np.float32)
    cv.add('#cfeaff', ndi.gaussian_filter(stp, (0.6 * U / 384, 3 * U / 384)) * water * 0.35)
    # hydroelectric weir across the canal
    wy = 0.70
    t = (wy - vy) / (1.03 - vy)
    xl, xr = vx + (0.20 - vx) * t, vx + (0.86 - vx) * t
    cv.shape(rect(xl - 0.02, wy - 0.035, xr + 0.02, wy), '#d8d2c4', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.over('#3a4048', rects([(xl + (xr - xl) * (i + 0.2) / 5, wy - 0.03, xl + (xr - xl) * (i + 0.8) / 5, wy - 0.006) for i in range(5)]) * 0.7)
    cv.shape(rect(xl + 0.02, wy - 0.075, xl + 0.10, wy - 0.035), '#e8e2d4', bevel=0.006, shadow=0.2)
    cv.over('#ffffff', blur(rect(xl + 0.01, wy + 0.002, xr - 0.01, wy + 0.03), 0.008) * 0.8)
    # acacias
    for (x, b, s) in [(0.08, 0.66, 0.24), (0.92, 0.62, 0.20)] + ([(-0.12, 0.72, 0.28), (1.14, 0.70, 0.26), (1.02, 0.585, 0.12)] if WIDE else []):
        _acacia(cv, x, b, s)
    if WIDE:
        # Sahel dunes fading into haze, fishing boats and flamingos on the lake shore
        cv.over('#f6d8a8', poly([(XMIN - 0.1, hz + 0.003), (-0.15, hz - 0.03), (-0.02, hz - 0.012), (0.08, hz + 0.003)], soft=3.0) * 0.8)
        for bx in (-0.18, 1.12):
            cv.shape(poly([(bx - 0.04, hz + 0.02), (bx + 0.04, hz + 0.02), (bx + 0.03, hz + 0.03), (bx - 0.03, hz + 0.03)]), '#7a4a2a', bevel=0.003, shadow=0)
            cv.shape(poly([(bx, hz - 0.03), (bx + 0.03, hz + 0.018), (bx, hz + 0.018)]), '#f4ece0', bevel=0.003, shadow=0)
        for i in range(6):
            fx, fy = 1.02 + i * 0.035, hz + 0.075 + (i % 2) * 0.006
            cv.shape(union(ell(fx, fy - 0.03, 0.012, 0.007), line([(fx, fy - 0.025), (fx, fy)], 0.003), line([(fx - 0.008, fy - 0.032), (fx - 0.012, fy - 0.055)], 0.003)), '#f08aa0', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. Mundaneum
def hz_mundaneum():
    cv = Canvas(5210)
    sky2(cv, '#3f84cc', '#e8f2f8', '#ffffff', horizon=0.50, clouds=0.25)
    K.mountains(cv, 0.50, '#7f96b4', n=5, height=0.21, snow=True)
    cv.over(vgrad('#5aa0d8', '#2f78b8', 0.50, 0.57), band(0.495, 0.57, 1.0))
    cv.add('#ffffff', (np.sin(YN * 400 + noise(cv.rng, 20, 1) * 6) > 0.85).astype(np.float32) * band(0.50, 0.57) * 0.15)
    hill = poly([(XMIN - 0.1, 0.62), (0.05, 0.585), (0.40, 0.56), (0.75, 0.565), (1.05, 0.59), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)], soft=2.0)
    cv.shape(hill, vgrad('#8cc066', '#4f8a3a', 0.56, 1.0), bevel=0.03, gloss=0.05, shadow=0, outline=0.2)
    if WIDE:
        for x in (-0.18, -0.08, 1.10, 1.19):
            K.tree(cv, x, 0.66, 0.16, 'pine', leaf='#2f5a34')
    # white stepped spiral museum
    cx, base, w, hgt, n = 0.56, 0.68, 0.66, 0.40, 5
    white = '#f4f0e6'
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        ww = w * (1 - f0 * 0.80)
        y0, y1 = base - hgt * f0, base - hgt * f1
        m = rect(cx - ww / 2, y1, cx + ww / 2, y0 + 0.004)
        cv.shape(m, white, bevel=0.008, gloss=0.2, shadow=0.3, sh_off=(0.01, 0.012))
        cv.flat(rect(cx + ww * 0.30, y1, cx + ww / 2, y0 + 0.004) * m, '#c8c4b8', 0.75)
        th = y0 - y1
        # glass gallery band
        cv.over('#6f9ab8', rect(cx - ww / 2 + 0.01, y1 + th * 0.40, cx + ww * 0.30 - 0.004, y1 + th * 0.62) * 0.9)
        cv.add('#ffffff', rect(cx - ww / 2 + 0.01, y1 + th * 0.40, cx + ww * 0.30 - 0.004, y1 + th * 0.46) * 0.3)
        # ramp climbing across the face
        ramp = poly([(cx - ww / 2, y0 - th * 0.02), (cx - ww / 2 + 0.04, y0 - th * 0.02), (cx + ww * 0.30, y1 + th * 0.18), (cx + ww * 0.30 - 0.04, y1 + th * 0.18)])
        cv.shape(ramp * m, '#fbf8f0', bevel=0.004, shadow=0.25, sh_off=(0.0, 0.01), outline=0.3, ow=0.004, gloss=0.3)
    top = base - hgt
    cv.shape(rect(cx - 0.03, top - 0.05, cx + 0.03, top + 0.002), '#e8e4da', bevel=0.006, shadow=0.15)
    # wooden card-index drawer with a fan of index cards
    pv = (0.50, 1.18)
    for k, a in enumerate(np.linspace(-38, 38, 9)):
        m = rpoly(pv[0], pv[1], [(-0.075, -0.20), (0.075, -0.20), (0.075, -0.50), (-0.075, -0.50)], -a)
        cv.shape(m, '#fbf4e2' if k % 2 else '#f2e8d0', bevel=0.006, gloss=0.1, shadow=0.3, outline=0.45)
        tab = rpoly(pv[0], pv[1], [(-0.07 + 0.03 * (k % 4), -0.50), (-0.03 + 0.03 * (k % 4), -0.50), (-0.03 + 0.03 * (k % 4), -0.525), (-0.07 + 0.03 * (k % 4), -0.525)], -a)
        cv.shape(tab, ['#d8503a', '#3f7fc0', '#e0a030', '#4f9a5a'][k % 4], bevel=0.003, shadow=0.1, outline=0.35, ow=0.004)
        lm = union(*[rpoly(pv[0], pv[1], [(-0.055, -0.46 + 0.035 * j), (0.055, -0.46 + 0.035 * j), (0.055, -0.455 + 0.035 * j), (-0.055, -0.455 + 0.035 * j)], -a) for j in range(4)])
        cv.mul(lm * m, 0.35)
    cv.shape(rect(0.22, 0.86, 0.78, 1.02), vgrad('#b07a44', '#7a4a24', 0.86, 1.0), bevel=0.014, gloss=0.3, shadow=0.4)
    cv.mul(lines([((0.22, 0.86 + 0.03 * i), (0.78, 0.862 + 0.03 * i)) for i in range(1, 5)], 0.003) * rect(0.22, 0.86, 0.78, 1.0), 0.2)
    cv.shape(rrect(0.44, 0.905, 0.56, 0.935, 0.01), '#e0b850', bevel=0.008, gloss=0.8, shadow=0.2)
    if WIDE:
        for x0 in (-0.24, 0.84):
            cv.shape(rect(x0 + 0.0, 0.80, x0 + 0.40, 1.02), vgrad('#a06a3a', '#6a4020', 0.80, 1.0), bevel=0.012, gloss=0.2, shadow=0.35)
            for i in range(4):
                for j in range(3):
                    cx_ = x0 + 0.05 + i * 0.09
                    cy_ = 0.84 + j * 0.06
                    cv.shape(rect(cx_ - 0.035, cy_ - 0.02, cx_ + 0.035, cy_ + 0.02), '#8a5a30', bevel=0.004, depth=-0.8, shadow=0, outline=0.3, ow=0.004)
                    cv.shape(rect(cx_ - 0.01, cy_ - 0.004, cx_ + 0.01, cy_ + 0.004), '#e0b850', bevel=0.002, gloss=0.6, shadow=0, outline=0.2, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== 11. Overview Institute
def hz_overview_institute():
    cv = Canvas(5211)
    K.space(cv, '#0a1230', nstars=90)
    cv.add('#3a5aa0', rad(0.56, 0.36, 0.45, 2.0) * 0.25)
    K.planet(cv, 0.56, 0.37, 0.15, 'earth', light=(-0.75, -0.35))
    # lunar horizon
    R0 = 1.6
    mcx, mcy = 0.48, 0.72 + R0
    moon = ell(mcx, mcy, R0, soft=1.2)
    mcol = vgrad('#c8c6c0', '#6a6864', 0.70, 1.0)
    cv.over(mcol, moon)
    nn = noise(cv.rng, 10, 4)
    cv.img = np.clip(cv.img * (1 - moon[..., None] * 0.22 * (nn[..., None] - 0.5) * 2), 0, 1)
    for _ in range(int(9 * (XMAX - XMIN))):
        x = randx(cv.rng)
        y = mcy - math.sqrt(max(0.0, R0 * R0 - (x - mcx) ** 2)) + 0.03 + cv.rng.random() * 0.25
        rx = 0.02 + 0.05 * cv.rng.random() * (y - 0.68) * 4
        cm = ell(x, y, rx, rx * 0.3, soft=1.2) * moon
        cv.mul(cm, 0.3)
        cv.add('#ffffff', sub(shift(cm, 0.0, 0.006), cm) * moon * 0.25)
    cv.add('#e8eef8', sub(moon, shift(moon, 0.0, 0.01)) * 0.5)
    cv.add('#8fb8ff', np.clip(blur(sub(moon, shift(moon, 0, 0.005)), 0.02) * 2, 0, 1) * (1 - moon) * 0.35)
    if WIDE:
        # observation-lounge dome ribs and visitors gazing up from the benches
        rib = '#0c1020'
        for sgn in (-1, 1):
            x0 = 0.5 + sgn * 0.74
            cv.shape(line(bez((x0, 1.05), (0.5 + sgn * 0.70, 0.30), (0.5 + sgn * 0.48, -0.05), 16), 0.014), rib, bevel=0.006, gloss=0.5, shadow=0.3, outline=0.3)
            cv.add('#ffd8a0', line(bez((x0 - sgn * 0.004, 1.05), (0.5 + sgn * 0.70 - sgn * 0.004, 0.30), (0.5 + sgn * 0.48 - sgn * 0.004, -0.05), 16), 0.003) * 0.4)
        cv.add('#ffb860', np.clip(1 - np.abs(YN - 1.0) / 0.25, 0, 1) * np.clip((np.abs(XN - 0.5) - 0.62) / 0.1, 0, 1) * 0.35)
        for (hx, hb, hs, lean) in ((-0.17, 1.02, 0.30, -14), (-0.04, 1.03, 0.24, -8), (1.07, 1.03, 0.26, 10), (1.19, 1.02, 0.30, 16)):
            head = ell(hx, hb - hs * 0.62, hs * 0.13, hs * 0.15)
            body = ell(hx, hb - hs * 0.05, hs * 0.36, hs * 0.42) * band(-1, hb)
            sil = rot(union(head, body, rect(hx - hs * 0.06, hb - hs * 0.55, hx + hs * 0.06, hb - hs * 0.4)), lean, hx, hb)
            cv.shape(sil, '#0c0e1a', bevel=0.01, gloss=0.2, shadow=0, outline=0.3)
            cv.add('#9fc0ff', sub(sil, shift(sil, -0.004 if hx > 0.5 else 0.004, 0.006)) * 0.6)
        # launch vehicle lit on its pad far across the plain
        rx_ = 1.16
        cv.glow(rect(rx_ - 0.02, 0.60, rx_ + 0.02, 0.76), '#ffe0a0', 0.03, 0.5)
        cv.shape(rect(rx_ - 0.012, 0.60, rx_ + 0.012, 0.76), '#f0f0f0', bevel=0.006, gloss=0.6, shadow=0.1)
        cv.shape(poly([(rx_ - 0.012, 0.60), (rx_, 0.565), (rx_ + 0.012, 0.60)]), '#f0f0f0', bevel=0.004, shadow=0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. Caldera Cooling Wells
def hz_caldera_cooling_wells():
    cv = Canvas(5212)
    sky2(cv, '#3a4a8a', '#f6b48a', '#ffd8c0', horizon=0.56, clouds=0.25, sun=(0.84, 0.44, 0.04, '#ffe0a0'))
    K.mountains(cv, 0.50, '#7a6a8a', n=4, height=0.10, snow=False)
    # ground profile with the caldera
    px = [XMIN - 0.3, -0.12, 0.04, 0.17, 0.25, 0.33, 0.50, 0.67, 0.75, 0.83, 0.96, 1.12, XMAX + 0.3]
    py = [0.64, 0.56, 0.45, 0.365, 0.385, 0.49, 0.51, 0.49, 0.385, 0.365, 0.45, 0.56, 0.64]
    xr = XN[0, :]
    prof = np.interp(xr, px, py)
    prof = ndi.gaussian_filter1d(prof, 6 * U / 384.0)
    pr = lambda x: float(np.interp(x, xr, prof))
    gm = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 0.8)
    depth = np.clip(YN - prof[None, :], 0, 1)
    strata = vgrad('#7a5a3a', '#2a1c1c', 0.4, 1.0)
    cv.over(strata, gm)
    for k, c in ((0.05, '#8a6a44'), (0.12, '#5a4030'), (0.22, '#46302a'), (0.33, '#3a2626')):
        cv.over(c, np.clip(1 - np.abs(depth - k - (noise(cv.rng, 4, 1) - 0.5) * 0.03) / 0.012, 0, 1) * gm * 0.6)
    # magma chamber glow
    mx, my = 0.50, 0.90
    cv.add('#c0301a', rad(mx, my, 0.55, 1.4) * gm * 0.7)
    cham = ell(mx, my, 0.33, 0.10, soft=2.0)
    cv.shape(cham, rgrad(mx, my - 0.02, 0.33, '#ffd060', '#b02814', 1.2), bevel=0.04, depth=1.0, gloss=0.3, shadow=0, outline=0.4)
    cv.glow(cham, '#ff6a2a', 0.04, 0.6)
    # grass skin along the surface and the wells
    skin = gm * np.clip(1 - depth / 0.018, 0, 1)
    cv.over('#4f7a34', skin * 0.95)
    wells = [0.155, 0.225, 0.775, 0.845]
    for x in wells:
        y0 = pr(x)
        tip = (x + (mx - x) * 0.45, my - 0.085)
        p = line([(x, y0), (x, y0 + 0.10), tip], 0.022)
        cv.shape(p * gm, '#c8d0d8', bevel=0.005, gloss=0.6, shadow=0.15, outline=0.5, ow=0.005)
        cv.glow(ell(tip[0], tip[1], 0.015), '#ffb040', 0.02, 0.8)
    # caldera floor: hot springs
    for (x, rx) in ((0.44, 0.05), (0.58, 0.04)):
        y = pr(x) + 0.004
        cv.shape(ell(x, y, rx + 0.012, 0.016), '#e8d040', bevel=0.004, shadow=0, outline=0.3, ow=0.004)
        cv.flat(ell(x, y, rx, 0.011), '#4fd0d0', 0.95)
        X.geyser(cv, x, y - 0.01, 0.12, '#f4f8fa', 0.022)
    # pines on the slopes
    for x in [0.06, 0.10, 0.30, 0.36, 0.64, 0.70, 0.91, 0.95] + ([-0.20, -0.14, -0.04, 1.04, 1.10, 1.18] if WIDE else []):
        K.tree(cv, x, pr(x) + 0.006, 0.075 + 0.02 * ((x * 37) % 1), 'pine', leaf='#244a2a', trunk='#3a2a1c')
    # wellheads with steam plumes on the rims
    for x in wells:
        y0 = pr(x)
        K.puff(cv, x + 0.01, y0 - 0.09, 0.04, n=5, col='#f6f8fa', drift=(0.012, -0.045), a=0.85)
        cv.shape(rect(x - 0.03, y0 - 0.06, x + 0.03, y0 + 0.004), '#e8ecef', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
        cv.flat(rect(x - 0.03, y0 - 0.045, x + 0.03, y0 - 0.035), '#d8402c', 0.9)
        cv.shape(rect(x - 0.011, y0 - 0.09, x + 0.011, y0 - 0.055), '#a8b0b8', bevel=0.004, shadow=0.1, outline=0.45, ow=0.004)
    if WIDE:
        for x in (-0.06, 1.06):
            y0 = pr(x)
            cv.shape(rrect(x - 0.08, y0 - 0.06, x + 0.08, y0 + 0.01, 0.02), '#f2f4f6', bevel=0.01, gloss=0.5, shadow=0.3)
            cv.over('#3a6a8a', rect(x - 0.06, y0 - 0.04, x + 0.06, y0 - 0.025) * 0.85)
            K.puff(cv, x + 0.03, y0 - 0.10, 0.04, n=4, col='#f6f8fa', drift=(0.015, -0.04), a=0.8)
        pipes = [[(0.155, pr(0.155) - 0.01), (0.0, pr(0.0) - 0.01), (-0.06, pr(-0.06) - 0.01)], [(0.845, pr(0.845) - 0.01), (1.0, pr(1.0) - 0.01), (1.06, pr(1.06) - 0.01)],
                 [(-0.06, pr(-0.06)), (-0.2, pr(-0.2) + 0.0)], [(1.06, pr(1.06)), (1.2, pr(1.2))]]
        thin(cv, curves(pipes, 0.01), '#d8dce0', sh=0.2, ol=0.45, ow=0.005)
    return fin(cv, 'gold', 'gold')


# ============================================================== 13. Newton's Cenotaph
def _cypress(cv, x, base, h, col='#1f3a2a'):
    m = union(ell(x, base - h * 0.42, h * 0.12, h * 0.42), poly([(x - h * 0.08, base - h * 0.6), (x, base - h * 1.02), (x + h * 0.08, base - h * 0.6)], soft=1.5))
    cv.shape(m, col, bevel=h * 0.06, gloss=0.2, shadow=0.3, outline=0.4)


def hz_newtons_cenotaph():
    cv = Canvas(5213)
    sky2(cv, '#8a9cb0', '#ece6d6', '#f8f4ea', horizon=0.84, clouds=0.2, ground='#b8a888', haze=0.5)
    st = '#d8cfbc'
    # terraces: tier 0 and 1 (behind the sphere's base)
    def tier(rx, top, hh, col):
        ry = rx * 0.16
        cv.shape(union(rect(0.5 - rx, top, 0.5 + rx, top + hh), ell(0.5, top + hh, rx, ry)), darken(col, 0.12), bevel=0.01, gloss=0.1, shadow=0.35)
        cv.shape(ell(0.5, top, rx, ry), col, bevel=0.008, gloss=0.1, shadow=0, outline=0.4)
        cv.mul(lines([((0.5 + rx * math.sin(a), top + ry * math.cos(a)), (0.5 + rx * math.sin(a), top + hh + ry * math.cos(a))) for a in np.linspace(-1.35, 1.35, 13)], 0.003) *
               union(rect(0.5 - rx, top, 0.5 + rx, top + hh), ell(0.5, top + hh, rx, ry)) * (1 - ell(0.5, top, rx, ry)), 0.25)
    if WIDE:
        for x in (-0.20, -0.10, 1.10, 1.20):
            _cypress(cv, x, 0.88, 0.30)
    tier(0.47, 0.80, 0.07, '#cfc4ac')
    for x in (0.12, 0.88):
        _cypress(cv, x, 0.765, 0.20)
    tier(0.40, 0.745, 0.058, '#d6ccb6')
    # the sphere, with a cut-away showing the starry vault inside
    cx, cy, r = 0.50, 0.43, 0.30
    disc = sphere(cv, cx, cy, r, st, light=(-0.6, -0.55), amb=0.3, rimc='#ffffff', rim=0.35)
    cut = disc * np.clip((XN - 0.62) * 300, 0, 1)
    cv.over(lighten(st, 0.12), cut)
    inner = ell(cx, cy, r * 0.88, soft=1.0) * np.clip((XN - 0.625) * 300, 0, 1)
    cv.over(rgrad(cx + 0.05, cy + 0.12, 0.35, '#2a3f80', '#0a1230'), inner)
    for _ in range(26):
        a = cv.rng.random() * math.pi * 2
        d = math.sqrt(cv.rng.random()) * r * 0.85
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        cv.add('#fff6d8', ell(x, y, 0.004 + 0.003 * cv.rng.random(), soft=1.0) * inner)
    cv.shape(rect(0.665, 0.585, 0.745, 0.605) * inner, '#c8b890', bevel=0.004, shadow=0.15, outline=0.4, ow=0.004)
    cv.add('#ffe8a0', ell(0.705, 0.585, 0.05, 0.03, soft=4.0) * inner * 0.5)
    cv.mul(sub(shift(cut, 0.008, 0), cut) * disc, 0.0)
    cv.over('#8a826e', rect(0.618, 0.0, 0.626, 1.0) * disc * 0.8)
    # top tier in front of the sphere's base
    tier(0.33, 0.69, 0.058, '#ddd4c0')
    cv.mul(ell(0.5, 0.69, 0.33, 0.053) * np.clip((YN - 0.69 + 0.02) / 0.03, 0, 1) * 0, 0)
    for x, b, h in ((0.15, 0.835, 0.27), (0.22, 0.84, 0.23), (0.78, 0.84, 0.23), (0.85, 0.835, 0.27)):
        _cypress(cv, x, b, h)
    for x in (0.38, 0.45, 0.55):
        cv.shape(person(x, 0.735, 0.03), '#4a4038', bevel=0.003, shadow=0.1, outline=0.2, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== 14. Roden Crater
def hz_roden_crater():
    cv = Canvas(5214)
    hz = 0.74
    cv.fill(vgrad('#1e1238', '#e89c98', 0.0, hz))
    cv.add('#f8c0a0', np.clip(1 - np.abs(YN - hz) / 0.18, 0, 1) * 0.35)
    K.stars(cv, 25, region=lambda x, y: y < 0.30)
    # distant mesas
    mes = poly([(XMIN - 0.1, hz + 0.005), (XMIN - 0.1, hz - 0.03), (-0.1, hz - 0.035), (-0.05, hz - 0.06), (0.10, hz - 0.06), (0.14, hz - 0.02), (0.86, hz - 0.02), (0.90, hz - 0.05), (1.05, hz - 0.05), (1.10, hz - 0.025), (XMAX + 0.1, hz - 0.025), (XMAX + 0.1, hz + 0.005)], soft=1.5)
    cv.over('#8a5a78', mes * 0.85)
    # painted desert bands
    dm = band(hz, 1.02, 1.0)
    cv.over(vgrad('#d89a84', '#8a4a3a', hz, 1.0), dm)
    nn = noise(cv.rng, 6, 2)
    for k, c in enumerate(('#e8b098', '#c8705a', '#f0c0a0', '#b0604a')):
        y = hz + 0.035 + k * 0.06
        cv.over(c, np.clip(1 - np.abs(YN - y - (nn - 0.5) * 0.05) / 0.014, 0, 1) * dm * 0.4)
    # the cinder cone
    left = bez((-0.02, 0.86), (0.22, 0.80), (0.32, 0.44), 16)
    right = bez((0.68, 0.44), (0.78, 0.80), (1.02, 0.86), 16)
    cone = poly(left + right, soft=1.0)
    cv.mul(blur(shift(cone, 0.03, 0.02), 0.02), 0.3)
    cv.shape(cone, hgrad('#d0684a', '#6a2620', 0.15, 0.95), bevel=0.06, depth=0.8, gloss=0.1, shadow=0, outline=0.35)
    cv.mul(np.clip((noise(cv.rng, 18, 2) - 0.5) * 2, 0, 1) * cone, 0.12)
    # crater rim framing a perfect circle of evening sky
    ex, ey, erx, ery = 0.50, 0.445, 0.185, 0.06
    cv.shape(ell(ex, ey, erx + 0.012, ery + 0.008), '#e89a80', bevel=0.01, gloss=0.3, shadow=0, outline=0.35)
    bowl = ell(ex, ey, erx, ery)
    cv.over(vgrad('#24164a', '#6a4a9a', ey - ery, ey + ery), bowl)
    for (sx, sy) in ((0.44, 0.432), (0.55, 0.45), (0.60, 0.437), (0.40, 0.452)):
        cv.add('#fff6e0', ell(sx, sy, 0.004, soft=1.0) * bowl)
    cv.mul(sub(bowl, shift(bowl, 0.0, 0.012)), 0.4)
    # bronze-lined tunnel into the flank
    tl = poly([(0.60, 0.78), (0.555, 0.53), (0.57, 0.53), (0.635, 0.78)], soft=1.0)
    cv.shape(tl, '#c8904a', bevel=0.006, gloss=0.6, shadow=0.15, depth=-0.6, outline=0.35)
    cv.flat(poly([(0.605, 0.78), (0.56, 0.535), (0.565, 0.535), (0.625, 0.78)]), '#3a1a14', 0.6)
    cv.shape(union(rect(0.585, 0.765, 0.65, 0.80), ell(0.6175, 0.765, 0.0325)), '#d8a050', bevel=0.008, gloss=0.6, shadow=0.25, outline=0.4)
    cv.flat(union(rect(0.596, 0.77, 0.639, 0.80), ell(0.6175, 0.77, 0.0215)), '#1a0c0a', 0.95)
    if WIDE:
        for (x, b, s) in ((-0.15, hz + 0.04, 0.16), (1.16, hz + 0.03, 0.12)):
            cv.shape(poly([(x - s, b), (x - s * 0.3, b - s * 0.45), (x + s * 0.3, b - s * 0.45), (x + s, b)], soft=1.5), '#8a4a40', bevel=0.02, gloss=0.05, shadow=0, outline=0.3)
        K.stars(cv, 15, region=lambda x, y: y < 0.45 and (x < 0.0 or x > 1.0))
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. Spaceguard
def hz_spaceguard():
    cv = Canvas(5215)
    cv.fill(vgrad('#040820', '#1a3060', 0.0, 1.0))
    K.stars(cv, 70)
    # mountain top with survey telescope domes
    K.hills(cv, 0.88, '#0c1428', 0.04)
    for (x, s) in [(0.24, 0.05), (0.78, 0.04)] + ([(-0.12, 0.06), (1.10, 0.05), (1.20, 0.035)] if WIDE else []):
        y = 0.885
        cv.shape(rect(x - s, y - s * 0.7, x + s, y + 0.02), '#9aa6b4', bevel=0.006, shadow=0.2, gloss=0.3)
        cv.shape(ell(x, y - s * 0.7, s, s * 0.9) * band(-1, y - s * 0.7 + 0.002), '#d8e0e8', bevel=s * 0.3, gloss=0.6, shadow=0.1)
        cv.flat(rect(x - s * 0.15, y - s * 1.55, x + s * 0.15, y - s * 0.7) * ell(x, y - s * 0.7, s, s * 0.9), '#20283a', 0.9)
        cv.add('#ffc060', rect(x - s * 0.5, y - s * 0.4, x - s * 0.2, y - s * 0.2) * 0.8)
    # Earth inside a guardian shield
    ecx, ecy = 0.48, 0.58
    sw, top, mid, tipy = 0.27, 0.26, 0.56, 0.90
    outer = poly([(ecx - sw, top)] + [(ecx + sw, top)] + bez((ecx + sw, mid), (ecx + sw * 0.9, 0.80), (ecx, tipy), 12) + bez((ecx, tipy), (ecx - sw * 0.9, 0.80), (ecx - sw, mid), 12), soft=1.0)
    outer = union(outer, rect(ecx - sw, top, ecx + sw, mid + 0.01))
    k = 0.86
    inner = poly([(ecx - sw * k, top + 0.035), (ecx + sw * k, top + 0.035)] + bez((ecx + sw * k, mid), (ecx + sw * k * 0.9, 0.78), (ecx, tipy - 0.05), 12) + bez((ecx, tipy - 0.05), (ecx - sw * k * 0.9, 0.78), (ecx - sw * k, mid), 12), soft=1.0)
    inner = union(inner, rect(ecx - sw * k, top + 0.035, ecx + sw * k, mid + 0.01))
    cv.add('#3a6ad0', inner * 0.22)
    cv.glow(sub(outer, inner), '#9fc8ff', 0.03, 0.6)
    K.planet(cv, ecx, ecy, 0.16, 'earth', light=(-0.6, -0.5))
    cv.shape(sub(outer, inner), agrad('#f2f6fa', '#7c8a9c', 60), bevel=0.012, gloss=0.7, shadow=0.3, outline=0.5, grad=0)
    # asteroid being nudged off course
    ax_, ay_ = 0.80, 0.18
    old = curves([bez((1.05, 0.02), (0.92, 0.10), (ax_, ay_), 8) + bez((ax_, ay_), (0.70, 0.27), (0.62, 0.40), 8)], 0.006)
    dash = (np.sin((XN + YN) * 160) > 0.1).astype(np.float32)
    cv.add('#ffb040', old * dash * band(0, 0.42) * 0.45 * (XN > ax_ - 0.2))
    new = curves([bez((ax_, ay_), (0.86, 0.32), (1.02, 0.36), 10) + ([(XMAX + 0.1, 0.36)] if WIDE else [])], 0.010)
    cv.glow(new, '#ffb040', 0.015, 0.8)
    cv.add('#ffd080', new)
    ast = union(ell(ax_, ay_, 0.065, 0.055), ell(ax_ + 0.03, ay_ - 0.025, 0.04), ell(ax_ - 0.035, ay_ + 0.02, 0.035))
    cv.shape(ast, '#8a8278', bevel=0.03, depth=1.3, gloss=0.2, shadow=0.2)
    for (dx, dy, r) in ((-0.02, -0.01, 0.014), (0.025, 0.02, 0.01), (0.03, -0.035, 0.008)):
        cv.mul(ell(ax_ + dx, ay_ + dy, r) * ast, 0.35)
    # gravity-tractor spacecraft hovering beside it
    sx, sy = 0.665, 0.13
    cv.glow(ell(sx - 0.05, sy - 0.01, 0.02), '#7fe0ff', 0.03, 0.8)
    cv.shape(rect(sx - 0.10, sy - 0.012, sx - 0.035, sy + 0.012), '#2a4fb3', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.45, ow=0.004)
    cv.shape(rect(sx + 0.035, sy - 0.012, sx + 0.10, sy + 0.012), '#2a4fb3', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.45, ow=0.004)
    cv.shape(rrect(sx - 0.035, sy - 0.03, sx + 0.035, sy + 0.03, 0.008), '#e0b050', bevel=0.012, gloss=0.7, shadow=0.2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 16. Garden Earth
def _flower(cv, x, y, s, petal='#fbf2f4', centre='#f2c030'):
    for a in range(0, 360, 72):
        cx_, cy_ = x + s * 0.5 * math.cos(math.radians(a - 90)), y + s * 0.5 * math.sin(math.radians(a - 90))
        m = rot(ell(cx_, cy_, s * 0.30, s * 0.42), -(a), cx_, cy_)
        cv.shape(m, petal, bevel=s * 0.15, gloss=0.4, shadow=0.25, outline=0.45, ow=0.006)
    cv.mul(union(*[line([(x, y), (x + s * 0.55 * math.cos(math.radians(a - 90)), y + s * 0.55 * math.sin(math.radians(a - 90)))], 0.004) for a in range(0, 360, 72)]), 0.1)
    cv.shape(ell(x, y, s * 0.2), centre, bevel=s * 0.12, gloss=0.6, shadow=0.15, outline=0.45)


def hz_garden_earth():
    cv = Canvas(5216)
    cv.fill(vgrad('#0e2a5a', '#5a9ad0', 0.0, 1.0))
    K.stars(cv, 30, region=lambda x, y: y < 0.35)
    cx, cy, r = 0.57, 0.55, 0.33
    # orbital ring (back half)
    ring_m = rot(ring(cx, cy, 0.50, 0.11, 0.007), 12, cx, cy)
    backh = rot(band(-1, cy), 12, cx, cy)
    cv.over('#b8c8d8', ring_m * backh * 0.55)
    # green Earth
    T = noise(cv.rng, 4, 3)
    land = sphere_tex(T, cx, cy, r, 0.6, 0.9)
    lm = np.clip((land - 0.47) * 6, 0, 1)
    nf = sphere_tex(noise(cv.rng, 12, 2), cx, cy, r, 0.6, 0.9)
    green = C('#2f8a3a')[None, None, :] * (1 - nf[..., None]) + C('#7cc04e')[None, None, :] * nf[..., None]
    col = full3('#2a7cd0') * (1 - lm[..., None]) + green * lm[..., None]
    cl = sphere_tex(ndi.gaussian_filter(noise(cv.rng, 8, 3), (1.0, 8.0)), cx, cy, r, 0.5, 0.9)
    cm = np.clip((cl - 0.6) * 4, 0, 1)
    col = col * (1 - 0.8 * cm[..., None]) + 0.8 * cm[..., None]
    sphere(cv, cx, cy, r, np.clip(col, 0, 1), atmo='#9fe8ff', amb=0.3, rimc='#cff4ff', rim=0.55)
    # ring front half with orbital factories
    fr = 1 - backh
    cv.shape(ring_m * fr, '#e8eef4', bevel=0.003, gloss=0.6, shadow=0.15, outline=0.35, ow=0.004)
    for a in (20, 55, 95, 140, 165, 200, 300, 335):
        t = math.radians(a)
        x0, y0 = 0.50 * math.cos(t), 0.11 * math.sin(t)
        tr = math.radians(-12)
        x, y = cx + x0 * math.cos(tr) + y0 * math.sin(tr), cy - x0 * math.sin(tr) + y0 * math.cos(tr)
        front = math.sin(t) > 0
        s = 0.018 if front else 0.012
        m = union(rect(x - s, y - s * 0.6, x + s, y + s * 0.6), rect(x - s * 2.2, y - s * 0.2, x + s * 2.2, y + s * 0.2))
        if front:
            cv.shape(m, '#f2f6fa', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.45, ow=0.004)
            cv.add('#ffffff', ell(x, y, 0.012, soft=2.0) * 0.6)
        else:
            cv.over('#c8d4e0', m * (1 - ell(cx, cy, r)) * 0.7)
    # a single flower in the foreground
    stem = line(bez((0.20, 1.02), (0.16, 0.82), (0.24, 0.64), 12), 0.016)
    cv.shape(stem, '#3f8a2a', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.45)
    cv.shape(X.leaf(0.15, 0.85, 0.14, ang=-40 + 180), '#4fa83a', bevel=0.02, gloss=0.4, shadow=0.25)
    cv.shape(X.leaf(0.26, 0.80, 0.12, ang=40 - 30), '#5fb84a', bevel=0.02, gloss=0.4, shadow=0.25)
    _flower(cv, 0.24, 0.60, 0.16)
    if WIDE:
        # faint space elevator rising beyond the limb
        cv.add('#d8e6f2', line([(1.12, 1.02), (1.06, -0.02)], 0.006) * 0.5)
        cv.shape(rect(1.045, 0.20, 1.075, 0.24), '#e8eef4', bevel=0.004, shadow=0.1)
        for (x, y) in ((-0.10, 0.70), (-0.17, 0.82)):
            _flower(cv, x, y, 0.08, petal='#f8d0e0')
            cv.shape(line([(x, y + 0.04), (x + 0.01, 1.02)], 0.01), '#3f8a2a', bevel=0.004, shadow=0.2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 17. Commission for Future Generations (National)
def _hand_cup(cv, side, ball, k, skin, sleeve, old=False):
    """A hand reaching in from one side (side=-1: from the LOWER LEFT, +1: from the LOWER RIGHT) cupping a root ball (bx, by, rx, ry).
    k scales the hand (1 = adult)."""
    bx, by, rx, ry = ball
    f = -side                                   # direction towards the ball centre
    wx, wy = bx - f * rx * 1.25, by + ry * 1.05  # wrist
    cv.shape(line([(wx - f * 0.60, wy + 0.32), (wx, wy)], 0.105 * k), skin, bevel=0.03, gloss=0.2, shadow=0.4, outline=0.5)
    cv.shape(line([(wx - f * 0.60, wy + 0.32), (wx - f * 0.09 * k, wy + 0.05 * k)], 0.135 * k), sleeve, bevel=0.03, gloss=0.3, shadow=0.35, outline=0.5)
    cv.shape(line([(wx - f * 0.115 * k, wy + 0.062 * k), (wx - f * 0.09 * k, wy + 0.048 * k)], 0.14 * k), lighten(sleeve, 0.22), bevel=0.012, gloss=0.4, shadow=0.15, outline=0.45)
    # palm under the ball's lower outer quarter
    pcx, pcy = bx - f * rx * 0.88, by + ry * 0.78
    palm = rot(ell(pcx, pcy, 0.075 * k, 0.055 * k), f * 35, pcx, pcy)
    cv.shape(palm, skin, bevel=0.025, gloss=0.25, shadow=0.3, outline=0.5)
    # four fingers lying across the front of the ball, tips towards the middle
    fw = 0.04 * k if old else 0.038 * k
    for i in range(4):
        sx_, sy_ = bx - f * rx * (0.82 - 0.03 * i), by + ry * (0.98 - 0.30 * i)
        tx_, ty_ = bx - f * rx * (0.14 + 0.06 * i), by + ry * (0.72 - 0.30 * i)
        mx_, my_ = (sx_ + tx_) / 2, (sy_ + ty_) / 2 + ry * 0.12
        fm = line(bez((sx_, sy_), (mx_, my_), (tx_, ty_), 8), fw)
        cv.shape(fm, mix(skin, darken(skin, 0.1), i / 3.0), bevel=0.012, gloss=0.3, shadow=0.25, outline=0.6, ow=0.006)
        cv.add('#ffffff', ell(tx_ - f * fw * 0.1, ty_ - fw * 0.1, fw * 0.3, fw * 0.22, soft=1.0) * 0.35)
        if old:
            cv.mul(ell(mx_, my_ - ry * 0.04, fw * 0.25, fw * 0.45) * fm, 0.3)
    # thumb hooked over the top of the ball
    th = line(bez((pcx - f * 0.01, pcy - 0.03 * k), (bx - f * rx * 1.15, by - ry * 0.35), (bx - f * rx * 0.62, by - ry * 0.72), 8), 0.036 * k)
    cv.shape(th, skin, bevel=0.012, gloss=0.3, shadow=0.25, outline=0.6, ow=0.006)


def hz_future_generations():
    cv = Canvas(5217)
    wood = '#e2cfa8'
    cv.fill(vgrad('#efe2c6', '#cdb68c', 0.0, 0.7))
    # window onto restored forests and a garden city
    wx0, wx1, wy0, wy1 = 0.14, 0.86, 0.10, 0.60
    if WIDE:
        wx0, wx1 = -0.20, 1.20
    win = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#8fc4e8', '#e0f0f4', wy0, wy1), win)
    K.hills(cv, 0.44, '#6aa85a', 0.04)
    K.hills(cv, 0.50, '#3f8a44', 0.035)
    for x in np.arange(wx0 + 0.03, wx1, 0.07):
        K.tree(cv, x, 0.56 + 0.02 * ((x * 13) % 1), 0.10, 'round' if int(x * 100) % 3 else 'pine', leaf='#2f7a3a')
    # restore wall outside the window
    outside = 1 - win
    cv.over(vgrad('#efe2c6', '#cdb68c', 0.0, 0.7), outside)
    frame = sub(rect(wx0 - 0.03, wy0 - 0.03, wx1 + 0.03, wy1 + 0.03), win)
    mull = rects([(x - 0.008, wy0, x + 0.008, wy1) for x in np.arange(wx0 + (wx1 - wx0) / 3, wx1 - 0.01, (wx1 - wx0) / 3)])
    cv.shape(union(frame, mull), wood, bevel=0.012, gloss=0.3, shadow=0.3)
    cv.add('#ffffff', win * 0.08)
    # pale wood table
    cv.shape(rect(XMIN - 0.1, 0.66, XMAX + 0.1, 1.05), vgrad('#ecdcb8', '#c8a878', 0.66, 1.0), bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(lines([((XMIN - 0.1, y), (XMAX + 0.1, y + 0.005)) for y in (0.72, 0.80, 0.90)], 0.003), 0.15)
    if WIDE:
        hx, hb = 1.08, 0.86
        cv.shape(rect(hx - 0.07, hb - 0.30, hx + 0.07, hb - 0.28), '#b08a5a', bevel=0.006, shadow=0.3)
        cv.shape(rect(hx - 0.07, hb - 0.02, hx + 0.07, hb), '#b08a5a', bevel=0.006, shadow=0.3)
        glass = union(poly([(hx - 0.05, hb - 0.28), (hx + 0.05, hb - 0.28), (hx + 0.006, hb - 0.15), (hx - 0.006, hb - 0.15)]),
                      poly([(hx - 0.006, hb - 0.15), (hx + 0.006, hb - 0.15), (hx + 0.05, hb - 0.02), (hx - 0.05, hb - 0.02)]))
        cv.shape(glass, '#dff0f6', bevel=0.012, gloss=0.8, shadow=0.15, outline=0.35)
        cv.flat(poly([(hx - 0.035, hb - 0.02), (hx + 0.035, hb - 0.02), (hx, hb - 0.08)]), '#e8c070', 0.9)
        cv.flat(poly([(hx - 0.025, hb - 0.26), (hx + 0.025, hb - 0.26), (hx, hb - 0.18)]), '#e8c070', 0.9)
        thin(cv, rects([(hx - 0.065, hb - 0.28, hx - 0.055, hb - 0.02), (hx + 0.055, hb - 0.28, hx + 0.065, hb - 0.02)]), '#b08a5a', sh=0.1)
        cv.shape(rrect(-0.24, 0.74, -0.08, 0.86, 0.02), '#c87a4a', bevel=0.02, gloss=0.4, shadow=0.35)
        for a in (-50, -20, 10, 40):
            cv.shape(X.leaf(-0.16 + 0.05 * math.sin(math.radians(a)), 0.68, 0.10, ang=a + 90), '#4f9a3a', bevel=0.01, shadow=0.2)
    # sapling in its root ball, held by an old hand and a child's hand
    bx, by, brx, bry = 0.50, 0.71, 0.13, 0.105
    cv.shape(ell(bx, by, brx, bry), '#5a3a24', bevel=0.035, gloss=0.2, shadow=0.45)
    cv.mul(np.clip((noise(cv.rng, 40, 1) - 0.5) * 3, 0, 1) * ell(bx, by, brx, bry), 0.25)
    stem = line(bez((0.50, 0.62), (0.47, 0.46), (0.51, 0.24), 12), 0.016)
    cv.shape(stem, '#6a5030', bevel=0.005, gloss=0.2, shadow=0.25, outline=0.45)
    for (x, y, s, a) in ((0.49, 0.50, 0.10, 140), (0.495, 0.44, 0.11, 35), (0.50, 0.37, 0.10, 150), (0.505, 0.32, 0.10, 30), (0.51, 0.25, 0.09, 95)):
        cv.shape(X.leaf(x + 0.05 * math.cos(math.radians(a)), y - 0.035 * math.sin(math.radians(a)), s, ang=a), '#6cc24a', bevel=0.02, gloss=0.5, shadow=0.25, outline=0.5)
    _hand_cup(cv, -1, (bx, by, brx, bry), 1.0, '#c99470', '#5f6c7c', old=True)
    _hand_cup(cv, 1, (bx, by, brx, bry), 0.80, '#f6caa8', '#f0b830', old=False)
    return fin(cv, 'silver', 'silver')


# ============================================================== 18. Earth Heritage Register (National)
def _abu_simbel(cv, x0, x1, top, base, col='#d8a860'):
    face = poly([(x0, base), (x0 + 0.02, top), (x1 - 0.02, top), (x1, base)])
    cv.shape(face, col, bevel=0.012, gloss=0.15, shadow=0.35)
    w = (x1 - x0)
    dk = darken(col, 0.25)
    for i in range(4):
        cx = x0 + w * (0.14 + 0.24 * i) - (w * 0.03 if i >= 2 else -w * 0.0)
        if i >= 2:
            cx += w * 0.03 + w * 0.06
        s = (base - top) * 0.82
        fig = union(ell(cx, base - s * 0.86, s * 0.08, s * 0.10), poly([(cx - s * 0.12, base - s * 0.92), (cx + s * 0.12, base - s * 0.92), (cx + s * 0.16, base - s * 0.72), (cx - s * 0.16, base - s * 0.72)]),
                    rect(cx - s * 0.13, base - s * 0.74, cx + s * 0.13, base - s * 0.40), rect(cx - s * 0.16, base - s * 0.44, cx + s * 0.16, base - s * 0.34),
                    rects([(cx - s * 0.14, base - s * 0.36, cx - s * 0.04, base), (cx + s * 0.04, base - s * 0.36, cx + s * 0.14, base)]))
        cv.shape(fig, lighten(col, 0.08), bevel=0.008, gloss=0.2, shadow=0.35, outline=0.4, ow=0.005)
    dx = (x0 + x1) / 2
    cv.shape(rect(dx - w * 0.05, base - (base - top) * 0.42, dx + w * 0.05, base), '#2a1a12', bevel=0.004, depth=-1.0, shadow=0, gloss=0, outline=0.3)
    cv.shape(rect(x0 + 0.02, top, x1 - 0.02, top + (base - top) * 0.06), dk, bevel=0.004, shadow=0, outline=0.3, ow=0.004)


def hz_earth_heritage_register():
    cv = Canvas(5218)
    cv.fill(vgrad('#c9a466', '#7a5a34', 0.0, 1.0))
    cv.add('#fff0c8', rad(0.5, -0.1, 0.9, 1.4) * 0.35)
    blocks = []
    for j in range(12):
        y = j * 0.085
        off = 0.06 if j % 2 else 0.0
        for i in range(-4, 16):
            x = i * 0.12 + off
            blocks.append(((x, y), (x, y + 0.085)))
        blocks.append(((XMIN - 0.1, y), (XMAX + 0.1, y)))
    cv.mul(lines(blocks, 0.003), 0.18)
    # tall window onto the lake
    wx0, wx1, wy0, wy1 = 0.58, 0.92, 0.12, 0.66
    win = union(rect(wx0, wy0 + 0.08, wx1, wy1), ell((wx0 + wx1) / 2, wy0 + 0.08, (wx1 - wx0) / 2, 0.08) * band(-1, wy0 + 0.08))
    cv.over(vgrad('#8cc4ec', '#dff0f8', wy0, 0.48), win)
    cv.over(vgrad('#3f8fd0', '#2a6aa8', 0.48, wy1), win * band(0.48, 1))
    cv.add('#ffffff', win * band(0.48, 0.50) * 0.3)
    cv.shape(sub(union(rect(wx0 - 0.025, wy0 + 0.08, wx1 + 0.025, wy1 + 0.02), ell((wx0 + wx1) / 2, wy0 + 0.08, (wx1 - wx0) / 2 + 0.025, 0.105) * band(-1, wy0 + 0.08)), win),
             '#e6c890', bevel=0.012, gloss=0.3, shadow=0.35)
    _abu_simbel(cv, 0.60, 0.90, 0.44, 0.66)
    # pedestal
    cv.shape(rect(0.58, 0.66, 0.92, 0.70), '#e6d2a8', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.60, 0.70, 0.90, 0.94), '#d8c094', bevel=0.012, gloss=0.2, shadow=0.35)
    # stone plaque with the engraved circle-and-square emblem
    px0, py0, px1, py1 = 0.10, 0.32, 0.54, 0.90
    cv.shape(rrect(px0, py0, px1, py1, 0.025), '#ecdcb4', bevel=0.025, gloss=0.25, shadow=0.45)
    cv.mul(np.clip((noise(cv.rng, 20, 2) - 0.5) * 2, 0, 1) * rrect(px0, py0, px1, py1, 0.025), 0.12)
    ex, ey = (px0 + px1) / 2, 0.58
    sq = 0.115
    em = union(sub(rect(ex - sq, ey - sq - 0.03, ex + sq, ey + sq - 0.03), rect(ex - sq + 0.024, ey - sq - 0.006, ex + sq - 0.024, ey + sq - 0.054)),
               ring(ex, ey + 0.02, sq * 1.35, sq * 1.35, 0.024))
    cv.shape(em, '#a07a3a', bevel=0.01, depth=-1.2, gloss=0.1, shadow=0, outline=0.3)
    inlay = np.clip(blur(em, 0.003) * 1.6 - 0.45, 0, 1)
    cv.shape(inlay, '#e8b840', bevel=0.004, gloss=0.8, shadow=0, outline=0, grad=0.3)
    cv.add('#fff4d8', sub(shift(em, 0.004, 0.006), em) * 0.5)
    cv.mul(rects([(px0 + 0.06, py1 - 0.10 + 0.03 * i, px1 - 0.06 - 0.05 * i, py1 - 0.09 + 0.03 * i) for i in range(2)]), 0.2)
    if WIDE:
        # carved wall of sites, and a glowing world map
        for (x0, c) in ((-0.23, '#d8a860'),):
            cv.shape(rrect(x0, 0.30, x0 + 0.27, 0.62, 0.02), '#e6d2a8', bevel=0.02, gloss=0.2, shadow=0.4)
            cv.shape(poly([(x0 + 0.04, 0.56), (x0 + 0.135, 0.38), (x0 + 0.23, 0.56)]), '#c09a5a', bevel=0.008, depth=-1.0, shadow=0, outline=0.25)
            cv.shape(rrect(x0, 0.66, x0 + 0.27, 0.90, 0.02), '#e6d2a8', bevel=0.02, gloss=0.2, shadow=0.4)
            K.temple(cv, x0 + 0.135, 0.86, 0.18, 0.16, n=4, col='#c8a870', tym='#a88850')
        mx0, mx1 = 0.97, 1.24
        mp = rrect(mx0, 0.30, mx1, 0.62, 0.015)
        cv.glow(mp, '#7fd0ff', 0.03, 0.5)
        cv.shape(mp, '#1f4a7a', bevel=0.01, gloss=0.4, shadow=0.4)
        cont = ells([(mx0 + 0.07, 0.40, 0.04, 0.05), (mx0 + 0.10, 0.52, 0.025, 0.05), (mx0 + 0.16, 0.40, 0.035, 0.035), (mx0 + 0.17, 0.50, 0.03, 0.05), (mx0 + 0.22, 0.42, 0.04, 0.04)])
        cv.over('#4fa0d0', cont * mp * 0.8)
        for _ in range(16):
            x = mx0 + 0.03 + cv.rng.random() * 0.21
            y = 0.34 + cv.rng.random() * 0.24
            cv.add('#ffe080', ell(x, y, 0.005, soft=1.0) * mp)
        for (x, c) in ((1.0, '#f4f0e6'), (1.12, '#e8d8f0')):
            cv.shape(person(x, 0.95, 0.24, skirt=(x > 1.05)), c, bevel=0.012, gloss=0.3, shadow=0.3)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_enclosure_dam': hz_enclosure_dam,
    'hz_half_earth': hz_half_earth,
    'hz_tatlins_tower': hz_tatlins_tower,
    'hz_planetary_weather_service': hz_planetary_weather_service,
    'hz_basic_income_trust': hz_basic_income_trust,
    'hz_lifelong_learning': hz_lifelong_learning,
    'hz_broadacre_city': hz_broadacre_city,
    'hz_antarctic_world_park': hz_antarctic_world_park,
    'hz_transaqua': hz_transaqua,
    'hz_mundaneum': hz_mundaneum,
    'hz_overview_institute': hz_overview_institute,
    'hz_caldera_cooling_wells': hz_caldera_cooling_wells,
    'hz_newtons_cenotaph': hz_newtons_cenotaph,
    'hz_roden_crater': hz_roden_crater,
    'hz_spaceguard': hz_spaceguard,
    'hz_garden_earth': hz_garden_earth,
    'hz_future_generations': hz_future_generations,
    'hz_earth_heritage_register': hz_earth_heritage_register,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r2_fw_b', 'r2_fw_b', procs=6)
