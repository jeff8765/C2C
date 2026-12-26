"""Horizons round 2, batch FW (future wonders), painter A: 18 World / National Wonders.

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
import kit_scenery as KS
import kit_people as KP


# ============================================================== local helpers
def rects(rs, soft=0.6):
    """One mask from many rectangles [(x0, y0, x1, y1), ...]."""
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    """One mask from many polylines [((x0, y0), (x1, y1), ...), ...] of width w."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww, joint='curve')
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    """One mask from many ellipses [(cx, cy, rx, ry), ...]."""
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def polys(ps, soft=0.6):
    im, d = _P._new()
    for pts in ps:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, horizon=horizon, cl=cl, clouds=clouds)


def glowdot(cv, x, y, r, col, g=3.0, strength=0.9):
    cv.glow(ell(x, y, r), col, r * g, strength)
    cv.add(lighten(col, 0.6), ell(x, y, r, soft=1.0))


def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):
    """Mask of a person facing d (+1 right / -1 left). arm / arm2 = front / back arm angle in degrees,
    0 = hanging down, 90 = forward, 160 = raised; a tuple (upper, fore) bends the elbow; None omits it.
    Returns (mask, front hand, head centre, head radius)."""
    k = slim
    hr = s * 0.085
    hy = base - s * 0.9
    tw = s * 0.13 * k
    lw = s * 0.075 * k
    aw = s * 0.065 * k
    ox = d * lean * s * 0.12
    hx_ = cx + d * lean * s * 0.2
    m = union(ell(hx_, hy, hr),
              poly([(cx - tw + ox, base - s * 0.76), (cx + tw + ox, base - s * 0.76),
                    (cx + tw * 0.75, base - s * 0.42), (cx - tw * 0.75, base - s * 0.42)]),
              ell(cx - tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03), ell(cx + tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03),
              rect(cx - s * 0.03 + ox, base - s * 0.84, cx + s * 0.03 + ox, base - s * 0.74))
    sx = stride * s
    hx = s * 0.05 * k
    m = union(m, lines([((cx - hx, base - s * 0.45), (cx - hx - sx, base - lw * 0.4)),
                        ((cx + hx, base - s * 0.45), (cx + hx + sx, base - lw * 0.4))], lw))
    hand = None
    for a, sg in ((arm2, -1), (arm, 1)):
        if a is None:
            continue
        p = (cx + sg * d * tw * 0.78 + ox, base - s * 0.72)
        pts = [p]
        segs = [(a, 0.36)] if not isinstance(a, tuple) else [(a[0], 0.19), (a[1], 0.17)]
        for (aa, L) in segs:
            r = math.radians(aa)
            p = (p[0] + d * math.sin(r) * s * L, p[1] + math.cos(r) * s * L)
            pts.append(p)
        m = union(m, line(pts, aw))
        if sg == 1:
            hand = p
    return m, hand, (hx_, hy), hr


def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    m, h1, h2, h, hr = KP.mask_fig(cx, base, s, d, arm, arm2, stride, lean, slim)
    return m, h1, h, hr


def person(cv, cx, base, s, d=1, shirt='#4f7a3a', pants='#4a3a2c', skin='#c89a74', hair='#3a2a1c',
           arm=0, arm2=0, stride=0.0, lean=0.0, sh=0.3, hat=None, bevel=None):
    """Coloured standing person. hat: None, ('cap', col), ('cone', col), ('helmet', col). Returns front hand."""
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    bv = bevel if bevel is not None else max(0.004, s * 0.035)
    cv.shape(m, pants, bevel=bv, gloss=0.15, shadow=sh, outline=0.5)
    top = KP.upper(m, base - s * 0.43)
    cv.shape(top, shirt, bevel=bv, gloss=0.2, shadow=0, outline=0)
    KP.arm_over(cv, m, shirt, bv)
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=bv, gloss=0.2, shadow=0, outline=0.4)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.04), skin, bevel=0.003, shadow=0, outline=0.3)
        KP.far_hand(cv, m, skin)
    if hair is not None:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004, shadow=0, outline=0.3)
    if hat:
        kind, hc = hat
        if kind == 'cone':
            cv.shape(poly([(hx - hr * 2.3, hy - hr * 0.2), (hx, hy - hr * 1.9), (hx + hr * 2.3, hy - hr * 0.2)]), hc, bevel=0.006, shadow=0.15)
        elif kind == 'helmet':
            cv.shape(union(ell(hx, hy - hr * 0.2, hr * 1.1, hr) * band(-1, hy - hr * 0.1), rect(hx - hr * 1.45, hy - hr * 0.22, hx + hr * 1.45, hy - hr * 0.02)),
                     hc, bevel=0.006, shadow=0, gloss=0.5)
        else:
            cv.shape(union(ell(hx, hy - hr * 0.3, hr * 1.02, hr * 0.8) * band(-1, hy - hr * 0.2), rect(hx, hy - hr * 0.35, hx + d * hr * 1.6, hy - hr * 0.15)),
                     hc, bevel=0.005, shadow=0, gloss=0.3)
    return hand


def lattice(cx, base, h, wb=0.16, wt=0.03, n=5, lw=0.010):
    """Mask of a tapering lattice tower (legs, girts, X-bracing). wb / wt = bottom / top width as a fraction of h."""
    xb, xt = h * wb / 2, h * wt / 2
    top = base - h
    legs = [((cx - xb, base), (cx - xt, top)), ((cx + xb, base), (cx + xt, top))]
    web = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        w0, w1 = xb + (xt - xb) * t0, xb + (xt - xb) * t1
        y0, y1 = base - h * t0, base - h * t1
        web += [((cx - w1, y1), (cx + w1, y1)), ((cx - w0, y0), (cx + w1, y1)), ((cx + w0, y0), (cx - w1, y1))]
    return union(lines(legs, lw), lines(web, lw * 0.65))


def globe(cv, cx, cy, r, base, land=None, cloud='#ffffff', atmo='#6fb6ff', light=(-0.4, -0.75), scale=2.5, thr=0.52, night=0.15):
    """Large lit sphere with noise continents, cloud wisps and an atmosphere rim. Returns its mask."""
    disc = ell(cx, cy, r, soft=1.5)
    col = full3(base)
    if land is not None:
        lm = np.clip((noise(cv.rng, scale, 4) - thr) * 9, 0, 1)[..., None]
        col = col * (1 - lm) + C(land) * lm * (0.75 + 0.5 * noise(cv.rng, scale * 5, 2)[..., None])
    if cloud is not None:
        cm = np.clip((noise(cv.rng, scale * 2, 4) - 0.56) * 4, 0, 1)[..., None] * 0.8
        col = col * (1 - cm) + C(cloud) * cm
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * light[0] + dy * light[1] + dz * 0.6, 0, 1.25)
    if atmo is not None:
        cv.add(atmo, np.clip(blur(disc, 0.018), 0, 1) * 0.55)
    cv.over(np.clip(col * (night + lam)[..., None], 0, 1), disc)
    if atmo is not None:
        rim = np.clip(disc - ell(cx, cy, r - 0.012, soft=5.0), 0, 1)
        cv.add(lighten(atmo, 0.3), rim * np.clip(lam * 1.5, 0.15, 1) * 0.8)
    return disc


def bolt(rng, x0, y0, x1, y1, n=8, jit=0.04):
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + (rng.random() - 0.5) * jit, y0 + (y1 - y0) * t + (rng.random() - 0.5) * jit))
    pts.append((x1, y1))
    return pts


def blade(path, w0, w1=0.0):
    """Tapering ribbon polygon along a polyline (leaf blades, stems). Width goes w0 -> w1."""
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


def bez(p0, p1, p2, n=24):
    """Quadratic Bezier points."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def birds(cv, pts, s=0.02, col='#ffffff'):
    segs = []
    for (x, y) in pts:
        segs.append(((x - s, y - s * 0.4), (x - s * 0.4, y - s * 0.15), (x, y), (x + s * 0.4, y - s * 0.15), (x + s, y - s * 0.4)))
    m = lines(segs, max(0.004, s * 0.22))
    cv.shape(m, col, bevel=0, shadow=0.15, outline=0.3, ow=0.004)


def hexmask(cx, cy, cell, thr=0.6):
    """Honeycomb wall pattern (1 on the cell walls)."""
    k = 2 * math.pi / cell
    f = Z()
    for a in (0, 60, 120):
        r_ = math.radians(a)
        f = f + np.cos(k * ((XN - cx) * math.cos(r_) + (YN - cy) * math.sin(r_)))
    return np.clip((thr - f) * 1.5, 0, 1)


# ============================================================== 1. Destination Earth
def hz_destination_earth():
    cv = Canvas(52101)
    cv.fill(vgrad('#02050c', '#08121f', 0, 0.8))
    cv.over(vgrad('#0b1726', '#03060b', 0.80, 1.0), band(0.80, 1.02))
    # floor reflection of the hologram
    cv.add('#1f7fb0', ell(0.5, 0.86, 0.34, 0.06, soft=8.0) * 0.45)
    if WIDE:
        # rows of server cabinets on both sides of the aisle, engineers looking up
        for sgn in (-1, 1):
            for i in range(4):
                x0 = 0.5 + sgn * (0.30 + i * 0.13)
                x1 = x0 + sgn * 0.12
                a, b = min(x0, x1), max(x0, x1)
                top = 0.40 - i * 0.04
                cv.shape(rect(a, top, b, 0.84), '#121a24', bevel=0.008, gloss=0.2, shadow=0.3)
                cv.flat(rect(a + 0.01, top + 0.02, b - 0.01, 0.82), '#0a1018', 0.9)
                led = []
                for j in range(int((0.80 - top) / 0.035)):
                    for q in range(3):
                        if cv.rng.random() < 0.6:
                            lx = a + 0.02 + q * 0.03
                            ly = top + 0.04 + j * 0.035
                            led.append((lx, ly, 0.004, 0.004))
                lm = ells(led, soft=1.0)
                cv.glow(lm, '#2fa8ff', 0.008, 0.9)
                cv.add('#bfe8ff', lm)
        for (x, d, s) in ((0.04, 1, 0.24), (1.0, -1, 0.26), (1.12, -1, 0.22)):
            m, hand, (hx, hy), hr = fig(x, 0.92, s, d, arm=(150, 120) if x == 1.0 else 20, arm2=0)
            cv.shape(m, '#0d141e', bevel=0.006, shadow=0.2, outline=0.6)
            cv.add('#3fb6ff', sub(m, shift(m, -0.004 * d, 0.004)) * 0.6)
    # the rack under the hologram
    cv.shape(rrect(0.33, 0.66, 0.67, 0.93, 0.01), '#1a2330', bevel=0.012, gloss=0.3)
    cv.flat(rects([(0.35, 0.70 + j * 0.045, 0.65, 0.73 + j * 0.045) for j in range(5)]), '#0c121a', 0.95)
    led = [(0.38 + q * 0.035, 0.715 + j * 0.045, 0.006, 0.006) for j in range(5) for q in range(3)]
    lm = ells(led, soft=1.0)
    cv.glow(lm, '#2fd0ff', 0.012, 0.8)
    cv.add('#c8f4ff', lm)
    cv.shape(rrect(0.40, 0.635, 0.60, 0.67, 0.008), '#2a3646', bevel=0.008, gloss=0.5)
    cv.glow(rect(0.42, 0.635, 0.58, 0.645), '#5fe0ff', 0.02, 1.0)
    # projection cone
    cone = poly([(0.43, 0.64), (0.57, 0.64), (0.74, 0.40), (0.26, 0.40)], soft=6.0)
    cv.add('#2fb8ff', cone * vmask_(0.40, 0.64) * 0.35)
    # the globe: left half realistic, right half wireframe
    cx, cy, r = 0.5, 0.37, 0.235
    cv.glow(ell(cx, cy, r), '#2fb8ff', 0.06, 0.8)
    disc = globe(cv, cx, cy, r, '#2a6fc0', land='#5a9a4a', atmo='#7fd0ff', scale=3.0, thr=0.54, night=0.35)
    # warm-to-cool temperature tint across the real half
    cv.add('#ff9a4a', disc * np.clip(1 - np.abs(YN - cy) / (r * 0.35), 0, 1) * np.clip((cx - XN) / r, 0, 1) * 0.18)
    right = disc * np.clip((XN - cx) / 0.006 + 0.5, 0, 1)
    cv.over('#03111f', right * 0.9)
    grid = Z()
    for lon in (25, 50, 72):
        grid = union(grid, arc(cx, cy, r * math.sin(math.radians(lon)), r, -90, 90, 0.005))
    segs = []
    for lat in (-60, -35, -12, 12, 35, 60):
        y = cy - r * math.sin(math.radians(lat))
        segs.append(((cx, y), (cx + r * math.cos(math.radians(lat)), y)))
    grid = union(grid, lines(segs, 0.005), arc(cx, cy, r, r, -90, 90, 0.006))
    grid = grid * right
    cv.glow(grid, '#2fd0ff', 0.012, 0.9)
    cv.add('#aef0ff', grid)
    pts = []
    for _ in range(26):
        a = (cv.rng.random() - 0.5) * math.pi
        b = (cv.rng.random() - 0.5) * math.pi * 0.9
        pts.append((cx + r * math.cos(b) * math.cos(a) * 0.98 * abs(math.cos(a)) ** 0 * (0.1 + 0.9 * cv.rng.random()), cy + r * math.sin(b) * 0.95))
    pm = ells([(max(cx + 0.01, x), y, 0.007, 0.007) for (x, y) in pts], soft=1.0) * right
    cv.glow(pm, '#7fffe8', 0.015, 1.0)
    cv.add('#ffffff', pm)
    # bright seam where the two halves meet
    seam = rect(cx - 0.003, cy - r, cx + 0.003, cy + r) * disc
    cv.glow(seam, '#7fe8ff', 0.015, 1.0)
    cv.add('#ffffff', seam * 0.8)
    # orbit ring of the hologram
    orb = arc(cx, cy + 0.01, r * 1.25, r * 0.28, 0, 180, 0.006)
    cv.glow(orb, '#2fd0ff', 0.012, 0.9)
    cv.add('#c8f6ff', orb * 0.8)
    return fin(cv, 'gold', 'gold')


def vmask_(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


# ============================================================== 2. Bering Strait Crossing
def hz_bering_strait_crossing():
    cv = Canvas(52102)
    hz = 0.50
    cv.fill(vgrad('#7890ae', '#f4dfb4', 0.0, hz))
    n = noise(cv.rng, 4, 3)
    cv.over('#e8eef4', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * np.clip(1 - YN / hz, 0, 1))
    sx, sy = 0.30, hz - 0.035
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#ffd890', np.clip(1 - d / 0.32, 0, 1) ** 2 * 0.75)
    cv.over('#fff6dc', ell(sx, sy, 0.04, soft=1.5))
    # far snowy coast on the horizon
    K.hills(cv, hz - 0.004, '#dde6ee', amp=0.012, seed_scale=4)
    # icy sea
    cv.over(vgrad('#9fb0bc', '#46586a', hz, 1.0), band(hz, 1.02))
    st = (np.sin(np.clip((YN - hz) / (1 - hz), 0, 1) ** 0.6 * 50 + noise(cv.rng, 30, 2) * 5) > 0.75).astype(np.float32)
    st = ndi.gaussian_filter(st, (0.8 * U / 384, 5 * U / 384)) * band(hz, 1.02)
    cv.add('#ffffff', st * 0.16)
    cv.add('#ffe2a8', np.clip(1 - np.abs(XN - sx) / (0.015 + (YN - hz) * 0.3), 0, 1) * st * 1.2)
    # Diomede islands: steep, flat-topped, snow on top
    if WIDE:
        bd = poly([(0.98, hz + 0.012), (1.03, hz - 0.075), (1.20, hz - 0.085), (1.30, hz + 0.012)], soft=1.2)
        cv.shape(bd, '#707580', bevel=0.012, shadow=0.1, outline=0.3)
        cv.flat(bd * band(-1, hz - 0.065), '#eef2f6', 0.9)
    isl = poly([(0.66, 0.70), (0.72, 0.42), (0.77, 0.36), (1.06, 0.35), (1.12, 0.40), (1.16, 0.70)], soft=1.2)
    cv.shape(isl, '#585c66', bevel=0.035, gloss=0.15)
    cv.flat(poly([(0.72, 0.42), (0.77, 0.36), (1.06, 0.35), (1.12, 0.40), (1.0, 0.395), (0.88, 0.405), (0.78, 0.40)], soft=1.5), '#f4f7fa', 0.95)
    cv.mul(lines([((0.80, 0.44), (0.78, 0.62)), ((0.90, 0.43), (0.92, 0.66)), ((1.0, 0.44), (1.03, 0.64))], 0.007), 0.3)
    # ice floes (drawn after the island so they sit in front of its base)
    fl = []
    for _ in range(int(22 * (XMAX - XMIN))):
        x = randx(cv.rng)
        t = cv.rng.random() ** 1.3
        y = hz + 0.03 + t * (1 - hz)
        rx = 0.012 + 0.05 * t * (0.5 + cv.rng.random())
        fl.append((x, y, rx, rx * 0.28))
    fm = ells(fl, soft=1.0)
    cv.mul(shift(fm, 0.004, 0.006), 0.3)
    cv.shape(fm, '#eef4f8', bevel=0.004, shadow=0, outline=0.2, gloss=0.3)
    # the bridge: low deck on concrete piers, ending in a tunnel portal
    dk, dth = 0.555, 0.04
    x1 = 0.735
    xs = np.arange(x1 - 0.06, XMIN - 0.12, -0.13)
    piers = [(x - 0.022, dk + dth - 0.005, x + 0.022, 0.73) for x in xs]
    cv.mul(blur(rects([(x - 0.02, 0.73, x + 0.02, 0.80) for x in xs]), 0.008), 0.3)
    cv.shape(rects(piers), '#a8afb8', bevel=0.01, gloss=0.25, shadow=0.25)
    cv.shape(rects([(x - 0.03, 0.70, x + 0.03, 0.735) for x in xs]), '#e8eef2', bevel=0.006, shadow=0.1)
    cv.shape(rect(XMIN - 0.08, dk, x1 + 0.01, dk + dth), '#c6ccd3', bevel=0.01, gloss=0.35)
    cv.flat(rect(XMIN - 0.08, dk + dth * 0.6, x1 + 0.01, dk + dth), '#6a7280', 0.85)
    # tunnel portal
    px = x1
    cv.shape(union(rect(px - 0.005, dk - 0.085, px + 0.075, dk + dth + 0.005), ell(px + 0.035, dk - 0.085, 0.04, 0.03)), '#b8bec6', bevel=0.012)
    cv.shape(union(rect(px + 0.008, dk - 0.07, px + 0.062, dk + 0.002), ell(px + 0.035, dk - 0.07, 0.027, 0.022)), '#12161e', bevel=0.004, shadow=0, gloss=0)
    cv.add('#ffd890', ell(px + 0.035, dk - 0.04, 0.012, soft=2.0) * 0.6)
    # the train
    ta, tb, tt = 0.12 if not WIDE else -0.12, 0.66, dk - 0.065
    cars = []
    x = ta
    while x < tb - 0.13:
        cars.append((x, x + 0.12))
        x += 0.125
    cars.append((x, tb))
    for i, (a, b) in enumerate(cars):
        if i == len(cars) - 1:
            m = poly([(a, tt + 0.008), (b - 0.06, tt), (b - 0.015, tt + 0.02), (b + 0.012, dk - 0.006), (a, dk - 0.002)], soft=1.0)
        else:
            m = rrect(a, tt + 0.004, b, dk - 0.002, 0.012)
        cv.shape(m, '#eef1f4', bevel=0.012, gloss=0.6)
        cv.flat(band(tt + 0.018, tt + 0.034) * m * rect(a + 0.006, 0, b - 0.012, 1), '#22405e', 0.95)
        cv.flat(band(dk - 0.02, dk - 0.012) * m, '#c0392b', 0.95)
    cv.flat(poly([(tb - 0.05, tt + 0.006), (tb - 0.016, tt + 0.022), (tb - 0.04, tt + 0.026)]), '#22405e', 0.95)
    cv.glow(ell(tb + 0.006, dk - 0.012, 0.006), '#fff2c0', 0.015, 1.0)
    # near snowy shore in the splash
    if WIDE:
        sh_ = poly([(XMIN - 0.1, 0.55), (XMIN + 0.03, 0.555), (XMIN + 0.07, 0.64), (XMIN + 0.10, 0.80), (XMIN + 0.06, 1.02), (XMIN - 0.1, 1.02)], soft=1.5)
        cv.shape(sh_, '#e6edf2', bevel=0.03, gloss=0.2, shadow=0.2)
        cv.mul(lines([((XMIN + 0.02, 0.72), (XMIN + 0.08, 0.82)), ((XMIN, 0.88), (XMIN + 0.12, 0.94))], 0.006), 0.15)
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. RoboCup 2050
def hz_robocup_2050():
    cv = Canvas(52103)
    cv.fill(vgrad('#060a1a', '#1a2440', 0.0, 0.3))
    # stands with a soft-focus crowd
    stands = band(0.18, 0.56)
    cr = np.stack([noise(cv.rng, 22, 1), noise(cv.rng, 22, 1), noise(cv.rng, 22, 1)], -1)
    cr = np.clip((cr - 0.5) * 1.3 + 0.5, 0, 1)
    cr = ndi.gaussian_filter(cr, (2.0 * U / 384, 2.0 * U / 384, 0))
    g_ = cr.mean(axis=-1, keepdims=True)
    cr = g_ + (cr - g_) * 0.35
    cr = cr * vgrad('#4a4e62', '#a8a4a0', 0.18, 0.56)
    cv.over(cr, stands)
    heads = ells([(randx(cv.rng), 0.21 + cv.rng.random() * 0.32, 0.008, 0.009) for _ in range(int(160 * (XMAX - XMIN)))], soft=2.0)
    cv.add('#ffe8d0', heads * 0.18)
    cv.flat(band(0.175, 0.19), '#2a3048', 0.9)
    cv.mul(rects([(XMIN - 0.1, 0.26 + 0.07 * i, XMAX + 0.1, 0.268 + 0.07 * i) for i in range(4)]), 0.25)
    cv.flat(band(0.53, 0.575), '#1d2a52', 0.95)
    ads = []
    for i in range(int((XMAX - XMIN) / 0.16) + 2):
        x = XMIN + i * 0.16
        ads.append((x + 0.01, 0.538, x + 0.08, 0.567))
    cv.add('#ffffff', rects(ads) * 0.35)
    # floodlights
    for (fx, fy) in ((0.86, 0.10),) + (((-0.12, 0.08), (1.14, 0.08)) if WIDE else ()):
        cv.add('#eaf2ff', np.clip(1 - np.sqrt((XN - fx) ** 2 + (YN - fy) ** 2) / 0.45, 0, 1) ** 2 * 0.65)
        cv.shape(rrect(fx - 0.07, fy - 0.035, fx + 0.07, fy + 0.035, 0.008), '#3a4050', bevel=0.006, shadow=0)
        lm = ells([(fx - 0.045 + 0.03 * i, fy - 0.012 + 0.024 * j, 0.011, 0.009) for i in range(4) for j in range(2)], soft=1.0)
        cv.glow(lm, '#ffffff', 0.03, 1.0)
        cv.add('#ffffff', lm)
    # pitch with mowing stripes
    g = vgrad('#3fae4a', '#1f6a2c', 0.575, 1.0)
    cv.over(g, band(0.575, 1.02))
    stripes = (np.sin((XN - 0.5) * 18 / (0.6 + (YN - 0.5))) > 0).astype(np.float32)
    cv.mul(ndi.gaussian_filter(stripes, 1.0) * band(0.575, 1.02), 0.12)
    cv.add('#ffffff', arc(0.5, 0.8, 0.7, 0.13, 180, 360, 0.006) * 0.55)
    cv.add('#ffffff', band(0.62, 0.626) * 0.35)
    if WIDE:
        # a human player in red and a goal
        person(cv, -0.08, 0.86, 0.36, 1, shirt='#d03a2c', pants='#f2f2f2', skin='#b07a54', hair='#2a1c14', arm=(120, 60), arm2=(-40, -80), stride=0.18, lean=0.3)
        person(cv, 0.12, 0.70, 0.2, 1, shirt='#d03a2c', pants='#f2f2f2', skin='#e0b08a', hair='#6a4a2a', arm=60, arm2=-30, stride=0.12)
        gx = 1.16
        gm = union(rect(gx - 0.002, 0.46, gx + 0.012, 0.80), rect(gx - 0.002, 0.46, XMAX + 0.1, 0.475))
        net = lines([((gx + 0.03 * i, 0.47), (gx + 0.03 * i + 0.02, 0.8)) for i in range(5)] + [((gx, 0.47 + 0.05 * j), (XMAX + 0.1, 0.48 + 0.05 * j)) for j in range(7)], 0.003)
        cv.add('#ffffff', net * 0.35)
        cv.shape(gm, '#f4f4f4', bevel=0.004, shadow=0.2)
        # small robot team-mate
        rb = union(ell(1.0, 0.585, 0.025, 0.022), rrect(0.975, 0.61, 1.025, 0.68, 0.012), lines([((0.985, 0.68), (0.98, 0.74)), ((1.015, 0.68), (1.025, 0.74))], 0.016))
        cv.shape(rb, '#eef0f2', bevel=0.008, gloss=0.5)
        cv.add('#5fe0ff', rect(0.985, 0.582, 1.018, 0.592, soft=1.0))
    # ball
    bx, by, br = 0.765, 0.775, 0.062
    cv.mul(blur(ell(bx + 0.01, 0.885, br * 0.9, 0.018), 0.01), 0.5)
    cv.shape(ell(bx, by, br), '#f6f6f6', bevel=0.03, depth=1.4, gloss=0.6)
    pent = union(regpoly(bx + 0.005, by - 0.002, br * 0.36, 5, -math.pi / 2),
                 *[regpoly(bx + 0.005 + br * 0.9 * math.cos(a), by - 0.002 + br * 0.9 * math.sin(a), br * 0.32, 5, a) for a in [math.radians(-90 + 72 * k) for k in range(5)]])
    cv.flat(pent * ell(bx, by, br * 0.97), '#1a1a1e', 0.92)
    cv.add('#ffffff', ell(bx - br * 0.35, by - br * 0.4, br * 0.25, soft=3.0) * 0.4)
    # motion streaks behind the ball
    cv.add('#ffffff', lines([((bx - 0.1, by - 0.04), (bx - 0.18, by - 0.06)), ((bx - 0.11, by + 0.0), (bx - 0.22, by - 0.01))], 0.006, soft=2.0) * 0.4)
    # the robot, mid-kick, facing right
    W_, J = '#f2f4f6', '#5a6270'
    cv.mul(blur(ell(0.47, 0.885, 0.13, 0.02), 0.01), 0.55)
    # back arm
    cv.shape(lines([((0.40, 0.40), (0.31, 0.47), (0.27, 0.40))], 0.042), darken(W_, 0.12), bevel=0.012, gloss=0.4)
    cv.shape(ell(0.27, 0.40, 0.025), J, bevel=0.008)
    # standing leg
    cv.shape(lines([((0.445, 0.60), (0.425, 0.73), (0.435, 0.85))], 0.05), darken(W_, 0.06), bevel=0.014, gloss=0.4)
    cv.shape(rrect(0.395, 0.845, 0.50, 0.89, 0.014), '#3a4250', bevel=0.01, gloss=0.4)
    # kicking leg
    cv.shape(lines([((0.50, 0.59), (0.605, 0.655), (0.69, 0.735))], 0.052), W_, bevel=0.014, gloss=0.5)
    cv.shape(rot(rrect(0.66, 0.715, 0.745, 0.765, 0.014), -35, 0.70, 0.74), '#3a4250', bevel=0.01, gloss=0.4)
    for (x, y) in ((0.605, 0.655), (0.425, 0.73)):
        cv.shape(ell(x, y, 0.026), J, bevel=0.01, gloss=0.4, shadow=0)
    # pelvis and torso
    cv.shape(rrect(0.41, 0.55, 0.53, 0.615, 0.02), J, bevel=0.012)
    cv.shape(poly([(0.385, 0.36), (0.545, 0.37), (0.525, 0.565), (0.415, 0.565)]), W_, bevel=0.03, depth=1.3, gloss=0.6)
    cv.shape(rrect(0.43, 0.42, 0.50, 0.49, 0.012), '#2a3240', bevel=0.006, shadow=0, outline=0.3)
    cv.glow(ell(0.465, 0.455, 0.014), '#4fe0ff', 0.02, 0.9)
    cv.add('#c8f8ff', ell(0.465, 0.455, 0.012, soft=1.0))
    # head with glowing visor
    cv.shape(rect(0.45, 0.32, 0.48, 0.37), J, bevel=0.005)
    cv.shape(rrect(0.405, 0.22, 0.525, 0.33, 0.04), W_, bevel=0.03, depth=1.4, gloss=0.7)
    vis = rrect(0.445, 0.255, 0.53, 0.29, 0.015)
    cv.shape(vis, '#16202e', bevel=0.006, shadow=0, gloss=0.6)
    cv.glow(vis * band(0.26, 0.285), '#4fe0ff', 0.015, 1.0)
    cv.add('#9ff4ff', rect(0.455, 0.266, 0.52, 0.278, soft=1.0) * 0.9)
    # front arm
    cv.shape(lines([((0.53, 0.40), (0.60, 0.46), (0.645, 0.39))], 0.042), W_, bevel=0.012, gloss=0.5)
    cv.shape(ell(0.645, 0.385, 0.025), J, bevel=0.008)
    for (x, y) in ((0.40, 0.40), (0.53, 0.40)):
        cv.shape(ell(x, y, 0.03), J, bevel=0.01, gloss=0.4, shadow=0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. Mohole to the Mantle
def hz_mohole():
    cv = Canvas(52104)
    sea_y = 0.45
    cv.fill(vgrad('#26346e', '#f6c48e', 0.0, sea_y))
    sx_ = -0.12 if WIDE else 0.86
    d = np.sqrt((XN - sx_) ** 2 + (YN - sea_y) ** 2)
    cv.add('#ffd8a0', np.clip(1 - d / 0.28, 0, 1) ** 2 * 0.9)
    cv.over('#fff2d8', ell(sx_, sea_y - 0.005, 0.032) * band(-1, sea_y))
    # water column
    cv.over(vgrad('#2a6fb0', '#061a3c', sea_y, 0.64), band(sea_y, 1.02))
    cv.add('#ffffff', (np.sin(XN * 60 + noise(cv.rng, 20, 2) * 6) > 0.85).astype(np.float32) * band(sea_y, sea_y + 0.012) * 0.4)

    def layer(y, amp, col, seed_scale=3):
        prof = y + (noise(cv.rng, seed_scale, 2)[0, :] - 0.5) * amp
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
        cv.over(vgrad(lighten(col, 0.12), darken(col, 0.2), y, y + 0.1), m)
        cv.mul(sub(shift(m, 0, -0.006), m), 0.4)
        return m
    layer(0.64, 0.04, '#8a7458')
    layer(0.69, 0.03, '#b09a70')
    cr = layer(0.74, 0.03, '#4a4650')
    pm = ells([(randx(cv.rng), 0.76 + cv.rng.random() * 0.10, 0.03, 0.014) for _ in range(int(30 * (XMAX - XMIN)))], soft=1.0)
    cv.mul(sub(pm, shift(pm, -0.004, -0.004)) * cr, 0.35)
    mant = layer(0.87, 0.04, '#e0601c')
    cv.over(vgrad('#ffa030', '#a0280c', 0.87, 1.0), mant)
    cv.add('#ffb040', np.clip(1 - np.abs(YN - 0.87) / 0.06, 0, 1) * 0.55)
    cv.add('#ffe080', mant * np.clip(noise(cv.rng, 8, 3) - 0.5, 0, 1) * 1.2)
    # borehole and drill string
    cv.flat(rect(0.485, 0.64, 0.515, 0.885), '#140e0c', 0.85)
    cv.shape(rect(0.492, 0.40, 0.508, 0.88), '#d8dce2', bevel=0.005, shadow=0.2, outline=0.5, ow=0.006)
    cv.glow(ell(0.5, 0.89, 0.022), '#ffd060', 0.035, 1.0)
    cv.shape(poly([(0.482, 0.875), (0.518, 0.875), (0.5, 0.905)]), '#ffe9a0', bevel=0.004, shadow=0, gloss=0.8)
    # the drill ship
    if WIDE:
        sv = poly([(-0.20, sea_y - 0.02), (0.0, sea_y - 0.02), (-0.02, sea_y + 0.01), (-0.18, sea_y + 0.01)])
        cv.shape(sv, '#e8e4dc', bevel=0.006)
        cv.shape(rect(-0.07, sea_y - 0.05, -0.02, sea_y - 0.02), '#e8e4dc', bevel=0.004)
        cv.shape(poly([(1.02, sea_y - 0.015), (1.20, sea_y - 0.015), (1.18, sea_y + 0.01), (1.04, sea_y + 0.01)]), '#d8463a', bevel=0.006)
    hull = poly([(0.12, 0.385), (0.88, 0.385), (0.84, 0.46), (0.18, 0.46)])
    cv.shape(hull, '#f4f4f0', bevel=0.014, gloss=0.4)
    cv.flat(band(0.44, 0.46) * hull, '#2a4a7a', 0.9)
    cv.shape(rect(0.66, 0.30, 0.82, 0.39), '#ecece8', bevel=0.012, gloss=0.3)
    cv.flat(rects([(0.675 + 0.035 * i, 0.32, 0.70 + 0.035 * i, 0.34) for i in range(4)]), '#2a3a5a', 0.9)
    cv.shape(rect(0.72, 0.26, 0.78, 0.305), '#ecece8', bevel=0.008)
    cv.shape(poly([(0.14, 0.36), (0.30, 0.36), (0.28, 0.387), (0.14, 0.387)]), '#e0a030', bevel=0.006, shadow=0.1)
    der = lattice(0.5, 0.39, 0.32, wb=0.55, wt=0.10, n=6, lw=0.015)
    thin(cv, der, '#f2f2f2', sh=0.3, ol=0.6, ow=0.008)
    cv.shape(rect(0.465, 0.055, 0.535, 0.08), '#c0392b', bevel=0.006, shadow=0.1)
    cv.glow(ell(0.5, 0.05, 0.012), '#ff5a4a', 0.025, 0.9)
    cv.shape(rect(0.44, 0.36, 0.56, 0.39), '#7a8088', bevel=0.006, shadow=0.15)
    cv.over('#ffffff', ell(0.5, 0.458, 0.40, 0.01, soft=3.0) * 0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Gigaton Air Capture
def fanbox(cv, x0, y0, x1, y1, nx, ny, col='#9aa2a8', rot0=0.0):
    cv.shape(rect(x0, y0, x1, y1), col, bevel=0.012, gloss=0.25)
    gx, gy = (x1 - x0) / nx, (y1 - y0) / ny
    r = min(gx, gy) * 0.42
    holes, hubs, bl = [], [], Z()
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + gx * (i + 0.5), y0 + gy * (j + 0.5)
            holes.append((cx, cy, r, r))
            hubs.append((cx, cy, r * 0.2, r * 0.2))
            for k in range(5):
                a = rot0 + k * 72 + i * 17 + j * 29
                bl = union(bl, rot(ell(cx + r * 0.5, cy, r * 0.42, r * 0.17), a, cx, cy))
    hm = ells(holes)
    cv.shape(hm, '#22282e', bevel=r * 0.25, depth=-1.0, shadow=0, gloss=0)
    cv.shape(bl * hm, '#b8c0c6', bevel=r * 0.08, shadow=0.2, outline=0.3, gloss=0.4)
    cv.shape(ells(hubs), '#5a646c', bevel=r * 0.1, shadow=0, gloss=0.5)
    cv.add('#ffffff', sub(ells([(a, b, c + 0.006, d + 0.006) for (a, b, c, d) in holes]), hm) * 0.25)
    return holes


def hz_gigaton_air_capture():
    cv = Canvas(52105)
    sky2(cv, '#8f9aa4', '#e4e6e2', horizon=0.58, cl='#f4f4f0', clouds=0.5)
    K.mountains(cv, 0.585, '#6a7078', n=4, height=0.12)
    K.land(cv, '#6a7a4a', 0.58, haze_col='#e4e6e2', haze=0.5, rough=0.5)
    lava = np.clip((noise(cv.rng, 18, 3) - 0.55) * 4, 0, 1) * band(0.58, 1.02)
    cv.mul(lava, 0.35)
    # geothermal plant steam behind
    for (x, y, s) in ((0.86, 0.36, 0.07),) + (((-0.10, 0.34, 0.09), (0.02, 0.40, 0.06)) if WIDE else ()):
        K.puff(cv, x, y, s, n=5, col='#f6f6f2', drift=(0.02, -0.05), a=0.85)
    if WIDE:
        cv.shape(rect(-0.18, 0.47, 0.02, 0.62), '#b8b8b0', bevel=0.01)
        cv.shape(rect(-0.14, 0.42, -0.06, 0.47), '#a8a8a0', bevel=0.008)
        cv.shape(lines([((-0.18, 0.60), (0.06, 0.60), (0.12, 0.63))], 0.012), '#8a9096', bevel=0.004)
        # more collector boxes receding to the right
        for i, x in enumerate((0.95, 1.07, 1.17)):
            s = 0.75 - i * 0.15
            fanbox(cv, x, 0.60 - 0.26 * s, x + 0.11 * s / 0.75, 0.62 + 0.0 * s, 1, 2, '#9aa2a8', rot0=i * 20)
    else:
        cv.shape(rect(0.82, 0.48, 0.90, 0.60), '#b8b8b0', bevel=0.008)
    # the main collector wall
    cv.mul(blur(rect(0.16, 0.80, 0.88, 0.84), 0.02), 0.5)
    holes = fanbox(cv, 0.14, 0.26, 0.86, 0.80, 3, 2)
    cv.shape(rect(0.12, 0.235, 0.88, 0.27), '#7e868c', bevel=0.008, shadow=0.15)
    cv.shape(rects([(0.12, 0.26, 0.15, 0.82), (0.85, 0.26, 0.88, 0.82)]), '#6e767c', bevel=0.008, shadow=0.15)
    # air streaming into the fans: swirling blue lines converging on each hub
    flow = []
    for (hx, hy, r, _) in holes:
        for k in range(3):
            a0 = math.radians(150 + k * 40)
            p0 = (hx + math.cos(a0) * r * 1.9, hy + math.sin(a0) * r * 1.6)
            p1 = (hx + math.cos(a0 + 0.9) * r * 1.2, hy + math.sin(a0 + 0.9) * r * 1.1)
            flow.append(bez(p0, p1, (hx + math.cos(a0 + 1.6) * r * 0.45, hy + math.sin(a0 + 1.6) * r * 0.45), 12))
    if WIDE:
        for k in range(6):
            y = 0.30 + k * 0.08
            flow.append(bez((XMIN - 0.02, y - 0.04), (0.0, y + 0.02), (0.12, 0.33 + 0.08 * (k % 5)), 16))
    fm = lines(flow, 0.008, soft=1.0)
    cv.glow(fm, '#5fb0ff', 0.014, 0.9)
    cv.add('#d8f0ff', fm * 0.75)
    # moss on the base
    cv.flat(ell(0.5, 0.84, 0.42, 0.035, soft=3.0), '#5a6e3a', 0.7)
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. Wardenclyffe
def hz_wardenclyffe():
    cv = Canvas(52106)
    cv.fill(vgrad('#1c1440', '#c07a98', 0.0, 0.80))
    cv.add('#f0a070', np.clip(1 - np.abs(YN - 0.80) / 0.18, 0, 1) * 0.5)
    K.stars(cv, 25, region=lambda x, y: y < 0.35)
    K.land(cv, '#3e4a2a', 0.80, haze_col='#c07a98', haze=0.4)
    if WIDE:
        for (x, s) in ((-0.17, 0.2), (-0.06, 0.15), (1.09, 0.17), (1.2, 0.22)):
            K.tree(cv, x, 0.82, s, leaf='#2c3a24', trunk='#3a2a20')
    # brick laboratory with chimney
    lx0, lx1 = (0.63, 0.92) if not WIDE else (0.66, 1.08)
    cv.shape(rect(lx1 - 0.08, 0.50, lx1 - 0.04, 0.70), '#8a3c2c', bevel=0.008)
    cv.shape(rect(lx0, 0.68, lx1, 0.84), '#a04a34', bevel=0.012)
    cv.shape(poly([(lx0 - 0.015, 0.685), (lx0 + 0.04, 0.635), (lx1 - 0.04, 0.635), (lx1 + 0.015, 0.685)]), '#4a3a3c', bevel=0.01)
    nw = int((lx1 - lx0) / 0.06)
    win = rects([(lx0 + 0.025 + i * (lx1 - lx0 - 0.03) / nw, 0.72, lx0 + 0.045 + i * (lx1 - lx0 - 0.03) / nw, 0.78) for i in range(nw)])
    cv.flat(win, '#ffd890', 0.9)
    cv.glow(win, '#ffb050', 0.02, 0.5)
    # octagonal timber tower
    tw = lattice(0.42, 0.84, 0.58, wb=0.40, wt=0.17, n=7, lw=0.011)
    cv.add('#ffb070', blur(tw, 0.01) * 0.15)
    thin(cv, tw, '#9a6a3c', sh=0.25, ol=0.5)
    cv.shape(rect(0.39, 0.30, 0.45, 0.84), '#7a5030', bevel=0.006, shadow=0.1, outline=0.4)
    # mushroom dome
    dx, dy = 0.42, 0.26
    under = ell(dx, dy, 0.20, 0.035)
    cv.shape(under, '#6a3a1c', bevel=0.01, gloss=0.2)
    dm = ell(dx, dy, 0.20, 0.15) * band(-1, dy)
    cv.shape(dm, agrad('#f0b07a', '#8a4520', 40), bevel=0.06, depth=1.5, gloss=0.7)
    cv.mul(union(*[arc(dx, dy, 0.20 * k, 0.15, 180, 360, 0.004) for k in (0.35, 0.7)]) * dm, 0.25)
    cv.mul(arc(dx, dy, 0.20, 0.08, 180, 360, 0.004) * dm, 0.25)
    # electric arcs from the dome into the sky
    rng = cv.rng
    ends = [((dx - 0.19, dy - 0.01), (0.10 if not WIDE else -0.06, 0.40)), ((dx + 0.18, dy - 0.04), (0.82, 0.10)),
            ((dx + 0.06, dy - 0.14), (0.68, 0.05)), ((dx + 0.19, dy), (0.88, 0.42))]
    if WIDE:
        ends += [((dx - 0.12, dy - 0.11), (-0.18, 0.08)), ((dx + 0.16, dy - 0.08), (1.18, 0.18))]
    bm = Z()
    for (a, b) in ends:
        pts = bolt(rng, a[0], a[1], b[0], b[1], n=9, jit=0.05)
        bm = union(bm, line(pts, 0.006))
        mid = pts[len(pts) // 2]
        bm = union(bm, line(bolt(rng, mid[0], mid[1], mid[0] + (rng.random() - 0.3) * 0.12, mid[1] + (rng.random() - 0.5) * 0.12, n=4, jit=0.03), 0.004))
    cv.glow(bm, '#6fb8ff', 0.025, 1.0)
    cv.add('#eaf6ff', bm)
    cv.glow(dm, '#6fb8ff', 0.03, 0.35)
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. Quantum Internet
def hz_quantum_internet():
    cv = Canvas(52107)
    cv.fill(vgrad('#0a0614', '#180c26', 0.0, 0.70))
    # optical table
    cv.over(vgrad('#202028', '#08080c', 0.70, 1.0), band(0.70, 1.02))
    cv.flat(band(0.695, 0.712), '#3a3a46', 0.95)
    holes = []
    for j in range(5):
        y = 0.74 + j * 0.055 + j * j * 0.004
        sp = 0.05 + j * 0.008
        for i in range(int((XMAX - XMIN) / sp) + 2):
            holes.append((XMIN + i * sp + (j % 2) * sp / 2, y, 0.004 + j * 0.0008, 0.0025 + j * 0.0005))
    cv.mul(ells(holes, soft=0.8), 0.7)
    cv.add('#ffffff', shift(ells(holes, soft=0.8), 0, 0.003) * 0.08)
    if WIDE:
        # window onto the night sky: ground station dome, satellite, faint downlink
        wx0, wx1, wy0, wy1 = 0.93, 1.20, 0.06, 0.58
        win = rect(wx0, wy0, wx1, wy1)
        cv.shape(rect(wx0 - 0.015, wy0 - 0.015, wx1 + 0.015, wy1 + 0.015), '#2a2438', bevel=0.008)
        cv.over(vgrad('#05081c', '#1a2a50', wy0, wy1), win)
        for _ in range(30):
            cv.add('#ffffff', ell(wx0 + cv.rng.random() * (wx1 - wx0), wy0 + cv.rng.random() * (wy1 - wy0) * 0.7, 0.0025, soft=1.0) * win * 0.8)
        cv.flat(win * band(0.50, 1), '#0a0c14', 0.95)
        cv.shape(ell(1.07, 0.50, 0.06, 0.055) * band(-1, 0.50) * win, '#8a909c', bevel=0.012, gloss=0.4)
        cv.flat(rect(1.065, 0.445, 1.075, 0.50) * win, '#1a1c24', 0.9)
        cv.shape(rot(rect(1.12, 0.14, 1.16, 0.16), 20, 1.14, 0.15) * win, '#d8c070', bevel=0.004, shadow=0)
        cv.shape(rot(rect(1.09, 0.145, 1.19, 0.155), 20, 1.14, 0.15) * win, '#3a5aa8', bevel=0.003, shadow=0)
        bmw = line([(1.14, 0.16), (1.07, 0.45)], 0.004) * win
        cv.glow(bmw, '#9f6fff', 0.01, 0.8)
        cv.add('#e0d0ff', bmw * 0.7)
        cv.shape(rect(wx0 + 0.13, wy0, wx0 + 0.14, wy1), '#2a2438', bevel=0.004, shadow=0)
        # fibre spool on the left
        cv.shape(ell(-0.09, 0.66, 0.08, 0.035), '#3a3a44', bevel=0.008)
        cv.shape(rect(-0.17, 0.58, -0.01, 0.66), '#d0a040', bevel=0.012, gloss=0.4)
        cv.mul(rects([(-0.17, 0.59 + 0.012 * i, -0.01, 0.594 + 0.012 * i) for i in range(6)]), 0.25)
        cv.shape(ell(-0.09, 0.58, 0.08, 0.035), '#e0b050', bevel=0.008, gloss=0.4, shadow=0)
        cv.shape(ell(-0.09, 0.58, 0.02, 0.01), '#2a2a30', bevel=0.004, shadow=0, gloss=0)
    # lens mounts on the table
    mounts = [(0.22, 0.50), (0.78, 0.50)]
    for (x, y) in mounts:
        cv.shape(rect(x - 0.012, y + 0.05, x + 0.012, 0.72), '#9aa0aa', bevel=0.006, gloss=0.5)
        cv.shape(rrect(x - 0.05, 0.70, x + 0.05, 0.735, 0.008), '#5a5e68', bevel=0.008, gloss=0.4)
        cv.shape(ring(x, y, 0.065, 0.065, 0.022), '#2a2c34', bevel=0.01, gloss=0.6)
    # the red pump laser along the table into the left node (and a green one on the right)
    for (xa, xb, col) in ((XMIN - 0.05, 0.16, '#ff2a3a'), (0.84, XMAX + 0.05, '#2aff6a')):
        lm = line([(xa, 0.50), (xb, 0.50)], 0.006, soft=1.2)
        cv.glow(lm, col, 0.012, 0.9)
        cv.add(lighten(col, 0.5), lm)
    if WIDE:
        for x in (-0.12, 0.04, 0.96):
            cv.shape(rect(x - 0.006, 0.53, x + 0.006, 0.71), '#9aa0aa', bevel=0.004, gloss=0.5)
            cv.shape(ell(x, 0.50, 0.012, 0.04), '#cfe8ff', bevel=0.006, gloss=0.8, shadow=0, outline=0.5)
    # entangled beams: two intertwined waves
    xa, xb = 0.22, 0.78
    for (ph, col) in ((0.0, '#ff4ad8'), (math.pi, '#4affb0')):
        pts = []
        for i in range(81):
            t = i / 80
            x = xa + (xb - xa) * t
            env = math.sin(t * math.pi) ** 0.7
            pts.append((x, 0.50 + 0.075 * env * math.sin(t * math.pi * 4 + ph)))
        wm = line(pts, 0.007, soft=1.2)
        cv.glow(wm, col, 0.02, 1.0)
        cv.add(lighten(col, 0.55), wm)
    # the two nodes of light
    for (x, y) in mounts:
        cv.glow(ell(x, y, 0.04), '#c8a0ff', 0.06, 1.0)
        cv.add('#ffffff', ell(x, y, 0.028, soft=2.0))
        cv.add('#ffffff', lines([((x - 0.08, y), (x + 0.08, y)), ((x, y - 0.08), (x, y + 0.08))], 0.003, soft=1.5) * 0.7)
    # padlock in the middle
    lx, ly = 0.5, 0.52
    cv.glow(rrect(lx - 0.07, ly - 0.06, lx + 0.07, ly + 0.08, 0.02), '#ffd070', 0.04, 0.5)
    cv.shape(arc(lx, ly - 0.055, 0.045, 0.06, 180, 360, 0.02), '#c8ccd4', bevel=0.008, gloss=0.7)
    cv.shape(rect(lx - 0.055, ly - 0.06, lx - 0.035, ly - 0.03), '#c8ccd4', bevel=0.006, gloss=0.6, shadow=0)
    cv.shape(rect(lx + 0.035, ly - 0.06, lx + 0.055, ly - 0.03), '#c8ccd4', bevel=0.006, gloss=0.6, shadow=0)
    cv.shape(rrect(lx - 0.07, ly - 0.035, lx + 0.07, ly + 0.075, 0.016), '#f0c040', bevel=0.022, depth=1.3, gloss=0.7)
    cv.shape(union(ell(lx, ly + 0.01, 0.014), poly([(lx - 0.008, ly + 0.01), (lx + 0.008, ly + 0.01), (lx + 0.012, ly + 0.05), (lx - 0.012, ly + 0.05)])),
             '#3a2a10', bevel=0.004, shadow=0, gloss=0, outline=0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 8. Rosetta Project
def hz_rosetta_project():
    cv = Canvas(52108)
    cv.fill(vgrad('#2a1a10', '#4a3020', 0.0, 1.0))
    # glass wall of shelves behind (books and recordings)
    shelf_y = [0.08, 0.26, 0.44, 0.62]
    for y in shelf_y:
        x = XMIN
        bk = []
        cols = ['#7a3a2a', '#3a5a6a', '#8a7a4a', '#4a3a5a', '#6a6a5a', '#9a5a2a', '#2a4a3a']
        while x < XMAX:
            w = 0.018 + cv.rng.random() * 0.02
            h = 0.11 + cv.rng.random() * 0.05
            cv.flat(rect(x, y + 0.16 - h, x + w - 0.003, y + 0.16), cols[int(cv.rng.integers(0, len(cols)))], 0.85)
            x += w
        cv.shape(rect(XMIN - 0.1, y + 0.16, XMAX + 0.1, y + 0.18), '#6a4228', bevel=0.006, shadow=0.3)
    cv.over('#1a120c', band(0.0, 1.0) * 0.45)
    cv.add('#a0c0d0', hgrad('#000000', '#ffffff', XMIN, XMAX)[..., 0] * band(0.0, 0.8) * 0.04)
    # glass mullions
    cv.add('#c8e0f0', rects([(x, 0.0, x + 0.006, 0.80) for x in np.arange(XMIN + 0.1, XMAX, 0.3)]) * 0.15)
    # floor
    cv.over(vgrad('#3a2416', '#1a100a', 0.80, 1.0), band(0.80, 1.02))
    # spotlight cone
    cone = poly([(0.44, -0.02), (0.56, -0.02), (0.82, 0.90), (0.18, 0.90)], soft=8.0)
    cv.add('#ffe0a8', cone * 0.22)
    cv.add('#ffd890', ell(0.5, 0.90, 0.3, 0.05, soft=6.0) * 0.4)
    if WIDE:
        # a girl and an old woman reading together on a bench
        cv.shape(rrect(0.92, 0.80, 1.22, 0.83, 0.008), '#6a4228', bevel=0.008)
        cv.shape(rects([(0.94, 0.83, 0.96, 0.92), (1.18, 0.83, 1.2, 0.92)]), '#4a2e1c', bevel=0.004)
        person(cv, 1.12, 0.86, 0.42, -1, shirt='#6a5a7a', pants='#4a3a4a', skin='#d8b090', hair='#d8d8d8', arm=(70, 40), arm2=20)
        person(cv, 1.00, 0.88, 0.30, 1, shirt='#c86a4a', pants='#3a4a6a', skin='#b07a54', hair='#2a1a10', arm=(80, 40), arm2=10)
        X.book(cv, 1.055, 0.60, 0.11, cover='#3a5a6a')
        # a second pedestal display on the left
        cv.shape(rect(-0.14, 0.62, -0.04, 0.92), '#5a3a26', bevel=0.012)
        X.book(cv, -0.09, 0.57, 0.14, cover='#7a3a2a')
    # pedestal
    cv.shape(rect(0.37, 0.72, 0.63, 0.93), '#6a4630', bevel=0.016, gloss=0.3)
    cv.shape(rect(0.35, 0.70, 0.65, 0.735), '#8a6040', bevel=0.01, gloss=0.4)
    cv.shape(rect(0.34, 0.91, 0.66, 0.945), '#5a3a26', bevel=0.008)
    # small stand
    cv.shape(poly([(0.46, 0.70), (0.48, 0.66), (0.52, 0.66), (0.54, 0.70)]), '#3a3a40', bevel=0.006, shadow=0.2)
    # the nickel disk
    cx, cy, r = 0.5, 0.42, 0.25
    cv.mul(blur(ell(cx + 0.02, cy + 0.03, r), 0.03), 0.5)
    disc = ell(cx, cy, r)
    cv.glow(disc, '#ffe0a0', 0.04, 0.35)
    cv.shape(disc, agrad('#f4f4f2', '#6a727c', 50), bevel=0.012, depth=1.6, gloss=0.6)
    inner = ell(cx, cy, r * 0.93)
    rr = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r
    th = np.arctan2(YN - cy, XN - cx)
    # brushed-metal face: fine concentric sheen with a bright diagonal glint
    sheen = 0.5 + 0.5 * np.cos(2 * (th + 0.8))
    cv.over(np.clip(vgrad('#e8eaec', '#b8bec6', cy - r, cy + r) * (0.85 + 0.25 * sheen[..., None]), 0, 1), inner)
    # concentric bands of tiny engraved text, shrinking toward the centre
    txt = Z()
    for i, rad in enumerate(np.linspace(0.85, 0.40, 6)):
        w = 0.045 * (0.4 + rad)
        ringm = (np.abs(rr - rad) < w).astype(np.float32)
        nchar = int(110 * rad)
        chars = (np.sin(th * nchar + i) > -0.2).astype(np.float32)
        words = (np.sin(th * nchar / (6 + i % 3) + i * 1.7) > -0.75).astype(np.float32)
        txt = np.maximum(txt, ringm * chars * words)
    txt = ndi.gaussian_filter(txt, 0.5 * U / 384)
    cv.mul(txt * inner, 0.62)
    # centre: small engraved globe
    cv.shape(ell(cx, cy, r * 0.25), '#c8ccd2', bevel=0.006, depth=-1.0, shadow=0, gloss=0.3, outline=0.4)
    g = union(arc(cx, cy, r * 0.12, r * 0.23, -90, 90, 0.005), arc(cx, cy, r * 0.12, r * 0.23, 90, 270, 0.005),
              rect(cx - r * 0.23, cy - 0.002, cx + r * 0.23, cy + 0.002), rect(cx - 0.002, cy - r * 0.23, cx + 0.002, cy + r * 0.23))
    cv.mul(g, 0.55)
    cv.add('#ffffff', ell(cx - r * 0.45, cy - r * 0.5, r * 0.28, r * 0.10, soft=5.0) * 0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. 100 Days Mission
def hz_hundred_days_mission():
    cv = Canvas(52109)
    cv.fill(vgrad('#cfe2f0', '#f4e6d8', 0.0, 1.0))
    cv.add('#ffc890', rgrad(0.9, 0.95, 0.7, '#ffffff', '#000000')[..., 0] * 0.25)
    if WIDE:
        # window onto a runway at sunrise with a cargo plane
        wx0, wx1, wy0, wy1 = -0.22, 0.06, 0.10, 0.62
        cv.shape(rect(wx0 - 0.012, wy0 - 0.012, wx1 + 0.012, wy1 + 0.012), '#e8eef4', bevel=0.008)
        win = rect(wx0, wy0, wx1, wy1)
        cv.over(vgrad('#8fb0d8', '#ffc890', wy0, 0.48), win)
        cv.add('#fff0c0', ell(-0.10, 0.48, 0.03) * win)
        cv.over('#7a8a90', win * band(0.48, 1))
        cv.over('#4a5058', win * band(0.52, 0.56))
        pl = union(rrect(-0.20, 0.47, 0.00, 0.50, 0.014), poly([(-0.14, 0.485), (-0.06, 0.485), (-0.11, 0.53)]), poly([(-0.02, 0.48), (0.005, 0.44), (0.01, 0.48)]))
        cv.shape(pl * win, '#f0f2f4', bevel=0.006, gloss=0.4, shadow=0)
        cv.shape(rect(wx0 + 0.135, wy0, wx0 + 0.145, wy1), '#e8eef4', bevel=0.004, shadow=0)
        # conveyor of vials and a robot arm on the right
        cv.shape(rect(XMIN - 0.1, 0.86, XMAX + 0.1, 0.90), '#8a96a4', bevel=0.008, gloss=0.3)
        vials = []
        for i in range(30):
            x = XMIN + 0.02 + i * 0.05
            if abs(x - 0.5) > 0.36:
                vials.append(x)
        for x in vials:
            cv.shape(rrect(x - 0.012, 0.80, x + 0.012, 0.86, 0.005), '#e8f4fa', bevel=0.006, gloss=0.6, shadow=0.2)
            cv.flat(rect(x - 0.012, 0.825, x + 0.012, 0.86), '#9fd0f0', 0.7)
            cv.shape(rect(x - 0.013, 0.79, x + 0.013, 0.805), '#c8ccd2', bevel=0.003, shadow=0)
        arm_m = lines([((1.18, 0.86), (1.16, 0.62), (1.04, 0.52), (1.00, 0.70))], 0.04)
        cv.shape(rect(1.13, 0.84, 1.23, 0.88), '#5a646e', bevel=0.008)
        cv.shape(arm_m, '#f0f0ec', bevel=0.012, gloss=0.5)
        cv.shape(ells([(1.16, 0.62, 0.028, 0.028), (1.04, 0.52, 0.025, 0.025)]), '#e07a30', bevel=0.008, shadow=0)
        cv.shape(rect(0.985, 0.70, 1.015, 0.74), '#5a646e', bevel=0.004, shadow=0)
    # countdown dial
    cx, cy, R = 0.52, 0.53, 0.33
    th = (np.degrees(np.arctan2(YN - cy, XN - cx)) + 90) % 360        # 0 at top, clockwise
    ringm = ring(cx, cy, R, R, 0.05)
    seg = (np.mod(th, 360 / 25.0) > 2.2).astype(np.float32)
    cv.shape(ringm, '#ffffff', bevel=0.01, gloss=0.4, shadow=0.15, outline=0.3)
    done = ringm * seg * (th < 270).astype(np.float32)
    rest = ringm * seg * (th >= 270).astype(np.float32)
    cv.flat(done, agrad('#ffb050', '#e0602a', 30), 0.95)
    cv.flat(rest, '#b8cfe0', 0.9)
    cv.glow(done, '#ffa040', 0.02, 0.4)
    # virus particle behind
    vx, vy, vr = 0.62, 0.40, 0.13
    sp = []
    for k in range(14):
        a = 2 * math.pi * k / 14 + 0.2
        sp.append(((vx + vr * 0.9 * math.cos(a), vy + vr * 0.9 * math.sin(a)), (vx + vr * 1.32 * math.cos(a), vy + vr * 1.32 * math.sin(a))))
    knobs = ells([(b[0], b[1], 0.016, 0.016) for (a, b) in sp])
    cv.shape(union(lines(sp, 0.012), knobs), '#c8505a', bevel=0.006, gloss=0.4, shadow=0.2)
    cv.shape(ell(vx, vy, vr), rgrad(vx - 0.04, vy - 0.04, vr * 1.4, '#f09090', '#a83040'), bevel=0.04, depth=1.4, gloss=0.4)
    cv.mul(ells([(vx - 0.03, vy + 0.03, 0.022, 0.022), (vx + 0.05, vy - 0.02, 0.018, 0.018), (vx + 0.02, vy + 0.07, 0.015, 0.015)]), 0.2)
    # vaccine vial
    x0, x1, top, bot = 0.30, 0.44, 0.40, 0.78
    cv.shape(rrect(x0, top + 0.06, x1, bot, 0.02), '#eaf6fc', bevel=0.02, gloss=0.8)
    cv.flat(rrect(x0 + 0.008, top + 0.18, x1 - 0.008, bot - 0.008, 0.015), '#8fd0f0', 0.85)
    cv.flat(rect(x0 + 0.004, top + 0.22, x1 - 0.004, top + 0.32), '#ffffff', 0.95)
    cv.flat(rect(x0 + 0.004, top + 0.255, x1 - 0.004, top + 0.285), '#2a6ab0', 0.9)
    cv.add('#ffffff', rect(x0 + 0.018, top + 0.08, x0 + 0.03, bot - 0.03, soft=1.5) * 0.5)
    cv.shape(rect(x0 + 0.02, top + 0.035, x1 - 0.02, top + 0.065), '#c8ccd2', bevel=0.006, shadow=0)
    cv.shape(rrect(x0 + 0.01, top - 0.005, x1 - 0.01, top + 0.04, 0.006), '#e07a30', bevel=0.01, gloss=0.6, shadow=0.1)
    # syringe, diagonal in front
    sx, sy, ang = 0.64, 0.68, 35
    sy_m = lambda m: rot(m, ang, sx, sy)
    cv.shape(sy_m(rect(sx + 0.17, sy - 0.004, sx + 0.27, sy + 0.004)), '#d8dde4', bevel=0.002, shadow=0.2, outline=0.4, ow=0.004)
    cv.shape(sy_m(rect(sx - 0.20, sy - 0.012, sx - 0.12, sy + 0.012)), '#8a96a4', bevel=0.006, shadow=0.2)
    cv.shape(sy_m(rect(sx - 0.215, sy - 0.035, sx - 0.195, sy + 0.035)), '#5a646e', bevel=0.006, shadow=0)
    cv.shape(sy_m(rect(sx - 0.13, sy - 0.05, sx - 0.115, sy + 0.05)), '#e8eef2', bevel=0.005, shadow=0.15)
    barrel = sy_m(rrect(sx - 0.12, sy - 0.035, sx + 0.15, sy + 0.035, 0.01))
    cv.shape(barrel, '#eef8fc', bevel=0.014, gloss=0.8)
    cv.flat(sy_m(rect(sx - 0.02, sy - 0.03, sx + 0.14, sy + 0.03)) * barrel, '#8fd0f0', 0.8)
    cv.mul(sy_m(rects([(sx - 0.08 + 0.04 * i, sy - 0.035, sx - 0.075 + 0.04 * i, sy - 0.01) for i in range(6)])) * barrel, 0.45)
    cv.shape(sy_m(poly([(sx + 0.15, sy - 0.02), (sx + 0.175, sy - 0.008), (sx + 0.175, sy + 0.008), (sx + 0.15, sy + 0.02)])), '#c8ccd2', bevel=0.004, shadow=0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. The Ocean Cleanup
def hz_ocean_cleanup():
    cv = Canvas(52110)
    cv.fill(vgrad('#2a9ad0', '#0a4a8a', 0.0, 1.0))
    n = noise(cv.rng, 9, 3)
    sw = (np.sin(XN * 40 + YN * 22 + n * 8) > 0.6).astype(np.float32)
    cv.add('#ffffff', ndi.gaussian_filter(sw, 1.2 * U / 384) * 0.10)
    cv.add('#6fe8f0', np.clip(n - 0.5, 0, 1) * 0.4)
    if WIDE:
        cv.add('#fff6d8', rgrad(1.1, 0.1, 0.5, '#ffffff', '#000000')[..., 0] * 0.25)
    # U-shaped barrier towed up-right
    dvec = (math.sin(math.radians(32)), -math.cos(math.radians(32)))
    pvec = (-dvec[1], dvec[0])
    bend = (0.40, 0.72)
    a_, b_ = 0.27, 0.38
    Cc = (bend[0] + dvec[0] * b_, bend[1] + dvec[1] * b_)

    def U_(u, scale=1.0):
        return (Cc[0] + pvec[0] * u * a_ * scale - dvec[0] * b_ * (1 - u * u) * scale + dvec[0] * b_ * (scale - 1) * 0,
                Cc[1] + pvec[1] * u * a_ * scale - dvec[1] * b_ * (1 - u * u) * scale)
    pts = [U_(-1 + 2 * i / 40.0) for i in range(41)]
    inside = poly(pts)
    cv.over('#2a6a7a', blur(inside * ell(bend[0] + dvec[0] * 0.12, bend[1] + dvec[1] * 0.12, 0.22, soft=8.0), 0.02) * 0.4)
    # plastic debris collected in the bend
    cols = ['#e83a3a', '#f0c030', '#3ac060', '#ffffff', '#3a7af0', '#f07ad0', '#ff8a2a']
    for ci, col in enumerate(cols):
        es = []
        for _ in range(12):
            t = cv.rng.random() ** 0.6
            u = (cv.rng.random() - 0.5) * 1.3 * (0.3 + t)
            dist = 0.02 + t * 0.16
            x = bend[0] + dvec[0] * dist + pvec[0] * u * a_ * 0.8
            y = bend[1] + dvec[1] * dist + pvec[1] * u * a_ * 0.8
            s = 0.008 + 0.012 * cv.rng.random()
            es.append((x, y, s, s * (0.5 + cv.rng.random())))
        cv.shape(ells(es) * inside, col, bevel=0.004, shadow=0.25, outline=0.4, ow=0.004, gloss=0.4)
    # the barrier itself: orange floats with a dark skirt shadow
    bm = line(pts, 0.03)
    cv.mul(blur(shift(bm, 0.008, 0.014), 0.012), 0.5)
    cv.shape(bm, '#f07a1a', bevel=0.012, gloss=0.6)
    seams = Z()
    for i in range(1, 40, 2):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        tx, ty = x1 - x0, y1 - y0
        L = math.hypot(tx, ty)
        nx, ny = -ty / L, tx / L
        seams = union(seams, line([(pts[i][0] - nx * 0.018, pts[i][1] - ny * 0.018), (pts[i][0] + nx * 0.018, pts[i][1] + ny * 0.018)], 0.004, round_caps=False))
    cv.mul(seams * bm, 0.4)
    # tow ships at the two tips
    for u in (-1, 1):
        tx, ty = U_(u)
        sx, sy = tx + dvec[0] * 0.085, ty + dvec[1] * 0.085
        cv.shape(line([(tx, ty), (sx, sy)], 0.004), '#2a2a2a', bevel=0, shadow=0.15, outline=0.2, ow=0.003)
        ang = -math.degrees(math.atan2(dvec[0], -dvec[1]))
        wake = rot(poly([(sx - 0.012, sy + 0.03), (sx + 0.012, sy + 0.03), (sx + 0.05, sy + 0.16), (sx - 0.05, sy + 0.16)], soft=4.0), ang, sx, sy)
        cv.add('#ffffff', wake * 0.45)
        hull = rot(union(poly([(sx - 0.022, sy + 0.035), (sx - 0.022, sy - 0.02), (sx, sy - 0.05), (sx + 0.022, sy - 0.02), (sx + 0.022, sy + 0.035)])), ang, sx, sy)
        cv.shape(hull, '#f2f2f2', bevel=0.01, gloss=0.5)
        cv.shape(rot(rect(sx - 0.013, sy - 0.01, sx + 0.013, sy + 0.012), ang, sx, sy), '#2a4a7a', bevel=0.004, shadow=0)
    if WIDE:
        birds(cv, [(-0.08, 0.18), (-0.02, 0.24), (0.06, 0.15), (1.02, 0.62), (1.10, 0.55), (1.16, 0.66), (0.12, 0.88)], 0.025)
        # crane barge lifting a net of plastic on the left
        bx, by = -0.10, 0.70
        cv.shape(rrect(bx - 0.09, by - 0.04, bx + 0.09, by + 0.04, 0.01), '#e8e4dc', bevel=0.01, gloss=0.4)
        cv.shape(line([(bx - 0.04, by), (bx + 0.06, by - 0.13)], 0.01), '#f0c030', bevel=0.004)
        cv.shape(line([(bx + 0.06, by - 0.13), (bx + 0.07, by - 0.06)], 0.003), '#2a2a2a', bevel=0, shadow=0.1, outline=0.2)
        net = ell(bx + 0.07, by - 0.04, 0.03, 0.025)
        cv.shape(net, '#8a5a3a', bevel=0.008)
        for col in cols[:4]:
            cv.shape(ells([(bx + 0.07 + (cv.rng.random() - 0.5) * 0.04, by - 0.04 + (cv.rng.random() - 0.5) * 0.03, 0.007, 0.006) for _ in range(3)]) * net, col, bevel=0.003, shadow=0, outline=0.3)
    else:
        birds(cv, [(0.80, 0.82), (0.86, 0.76)], 0.03)
    return fin(cv, 'gold', 'gold')


# ============================================================== 11. Civilian Climate Corps (National)
def hz_civilian_climate_corps():
    cv = Canvas(52111)
    cv.fill(vgrad('#f0b86a', '#fbe6b0', 0.0, 0.60))
    K.rays(cv, 0.78, 0.40, '#fff4c8', n=14, strength=0.3, length=1.2)
    cv.add('#fff8e0', np.clip(1 - np.sqrt((XN - 0.78) ** 2 + (YN - 0.40) ** 2) / 0.25, 0, 1) ** 2 * 0.8)
    cv.over('#fff6d8', ell(0.78, 0.40, 0.08) * band(-1, 0.47))
    # far hills and valley
    K.hills(cv, 0.46, '#8aa060', amp=0.04, seed_scale=2)
    if WIDE:
        # wetland and a small town in the valley on the right
        cv.flat(ells([(1.02, 0.55, 0.10, 0.015), (1.14, 0.57, 0.08, 0.012)], soft=2.0), '#8fc8e0', 0.9)
        hs = []
        for i in range(7):
            x = 0.93 + i * 0.045
            h = 0.02 + 0.015 * (i % 3)
            hs.append((x, 0.52 - h, x + 0.03, 0.52))
        cv.shape(rects(hs), '#f2e6d0', bevel=0.004, shadow=0.15, outline=0.3)
        cv.shape(rect(1.05, 0.44, 1.065, 0.52), '#f2e6d0', bevel=0.004, shadow=0.1)
        cv.shape(poly([(1.045, 0.445), (1.0575, 0.41), (1.07, 0.445)]), '#a04a34', bevel=0.003, shadow=0)
    # near hillside, slope up to the left
    hill = poly([(XMIN - 0.1, 0.52), (0.1, 0.55), (0.5, 0.60), (XMAX + 0.1, 0.66), (XMAX + 0.1, 1.02), (XMIN - 0.1, 1.02)], soft=2.0)
    cv.over(vgrad('#7a6a3a', '#4a3a22', 0.52, 1.0), hill)
    # burnt stumps
    st = [(x, 0.62 + (x - XMIN) * 0.02, x + 0.012, 0.66 + (x - XMIN) * 0.02) for x in np.arange(XMIN + 0.03, XMAX, 0.17)]
    cv.shape(rects(st), '#2a2018', bevel=0.004, shadow=0.15)
    # rows of planted saplings receding along the slope
    for row, (y0, s) in enumerate(((0.60, 0.06), (0.68, 0.085))):
        for i in range(int((XMAX - XMIN) / 0.11) + 1):
            x = XMIN + 0.04 + i * 0.11 + row * 0.05
            if 0.18 < x < 0.62 and row == 1:
                continue
            y = y0 + (x - XMIN) * 0.05
            K.tree(cv, x, y, s, kind='pine' if (i + row) % 2 else 'round', leaf='#4f9a3a', trunk='#6a4a2a')
    # furrow
    cv.flat(ell(0.70, 0.875, 0.16, 0.025, soft=2.0), '#2a1e14', 0.7)
    if WIDE:
        # canvas camp with a flag at the forest edge, more crew
        for (x, s) in ((-0.17, 0.16), (-0.07, 0.13)):
            K.tent(cv, x, 0.70, s, col='#d8c8a0', dark='#4a3a28')
        cv.shape(rect(-0.215, 0.44, -0.207, 0.70), '#5a4a3a', bevel=0, shadow=0.1, outline=0.3)
        cv.shape(poly([(-0.207, 0.44), (-0.13, 0.46), (-0.207, 0.49)]), '#3f7a3a', bevel=0.004, shadow=0)
        for (x, d) in ((-0.02, 1), (1.06, -1), (1.18, -1)):
            person(cv, x, 0.88 if x < 0.5 else 0.94, 0.34, d, shirt='#3f7a3a', pants='#6a5a40', skin=['#c89a74', '#8a5a3a', '#e0b890'][int(x * 10) % 3],
                   hair='#2a1a10', arm=(140, 120), arm2=(150, 110), hat=('helmet', '#e0c040'), lean=0.2)
    # the worker with a shovel, planting a seedling
    hand = person(cv, 0.40, 0.90, 0.62, 1, shirt='#4a7a34', pants='#7a5a3a', skin='#b07850', hair='#2a1a10',
                  arm=(120, 150), arm2=(80, 110), stride=0.14, lean=0.25, hat=('helmet', '#d8b830'))
    # shovel
    hx, hy = 0.57, 0.48
    cv.shape(line([(hx - 0.02, hy - 0.05), (0.65, 0.80)], 0.016), '#a0703a', bevel=0.005, gloss=0.3)
    cv.shape(rect(hx - 0.04, hy - 0.06, hx + 0.0, hy - 0.04), '#3a2a1a', bevel=0.004, shadow=0)
    cv.shape(rot(poly([(0.625, 0.78), (0.675, 0.78), (0.68, 0.86), (0.65, 0.89), (0.62, 0.86)]), 18, 0.65, 0.82), '#8a9098', bevel=0.008, gloss=0.6)
    cv.shape(ells([(0.555, 0.445, 0.025, 0.025), (0.60, 0.53, 0.025, 0.025)]), '#b07850', bevel=0.004, shadow=0, outline=0.3)
    # the seedling
    cv.shape(rect(0.762, 0.79, 0.770, 0.875), '#5a7a2a', bevel=0.002, shadow=0.1, outline=0.3)
    for (lx, ly, a) in ((0.745, 0.79, -60), (0.79, 0.775, -120), (0.765, 0.765, -95)):
        cv.shape(X.leaf(lx, ly, 0.07, a), '#6ac040', bevel=0.008, gloss=0.4, shadow=0.15)
    cv.shape(ell(0.766, 0.88, 0.05, 0.016), '#4a3020', bevel=0.006, shadow=0.1)
    return fin(cv, 'silver', 'silver')


# ============================================================== 12. National Citizens' Assembly (National)
def topperson(cv, cx, cy, ang, s, shirt, hair, skin, hand_up=False):
    """Person seated at a round table, seen from above. ang = direction from the table centre (degrees, screen)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    x, y = cx, cy
    if WIDE:
        cv.shape(ell(x + ux * s * 0.32, y + uy * s * 0.32, s * 0.5, s * 0.5), '#5a4a3a', bevel=0.01, shadow=0.3, gloss=0.2)
    else:
        cv.shape(ell(x + ux * s * 0.36, y + uy * s * 0.36, s * 0.4, s * 0.4), '#8a7a6a', bevel=0.01, shadow=0.3, gloss=0.2)
    sh = rot(ell(x, y, s * 0.6, s * 0.32), -ang + 90, x, y)
    cv.shape(sh, shirt, bevel=s * 0.2, gloss=0.3, shadow=0.25)
    # forearms resting on the table edge (the raised arm replaces the right one)
    for sg in ((-1,) if hand_up else (-1, 1)):
        sx, sy = x + sg * px * s * 0.42, y + sg * py * s * 0.42
        ex, ey = sx - ux * s * 0.55 - sg * px * s * 0.12, sy - uy * s * 0.55 - sg * py * s * 0.12
        cv.shape(line([(sx, sy), (ex, ey)], s * 0.2), shirt, bevel=s * 0.07, shadow=0.25, gloss=0.3)
        cv.shape(ell(ex - ux * s * 0.06, ey - uy * s * 0.06, s * 0.12), skin, bevel=s * 0.05, shadow=0.2, gloss=0.3)
    if hand_up:
        sx, sy = x + px * s * 0.45, y + py * s * 0.45
        tip = (sx - ux * s * 0.15 + px * s * 0.25, sy - uy * s * 0.15 + py * s * 0.25)
        cv.shape(line([(sx, sy), tip], s * 0.2), shirt, bevel=s * 0.07, shadow=0.35, gloss=0.3)
        cv.shape(ell(tip[0], tip[1], s * 0.17), skin, bevel=s * 0.07, shadow=0.35, gloss=0.3)
        fm = Z()
        for k in (-0.5, -0.15, 0.2, 0.55):
            fa = math.atan2(tip[1] - sy, tip[0] - sx) + k
            fm = union(fm, line([tip, (tip[0] + math.cos(fa) * s * 0.24, tip[1] + math.sin(fa) * s * 0.24)], s * 0.07))
        cv.shape(fm, skin, bevel=0.003, shadow=0.2, outline=0.35, ow=0.004)
    cv.shape(ell(x - ux * s * 0.05, y - uy * s * 0.05, s * 0.25, s * 0.25), hair, bevel=s * 0.1, gloss=0.5, shadow=0.15)


def hz_citizens_assembly():
    cv = Canvas(52112)
    cv.fill(vgrad('#e8decc', '#cfc2aa', 0.0, 1.0))
    tl = (np.mod((XN - 0.5) / 0.125, 1.0) < 0.03) | (np.mod((YN - 0.5) / 0.125, 1.0) < 0.03)
    cv.mul(ndi.gaussian_filter(tl.astype(np.float32), 0.8) * 0.12)
    for k in range(-3, 6):
        x = 0.05 + k * 0.30
        cv.add('#fff6dc', poly([(x, -0.05), (x + 0.12, -0.05), (x + 0.42, 1.05), (x + 0.30, 1.05)], soft=6.0) * 0.18)
    tables = [(0.53, 0.55, 0.16, 0)] if WIDE else [(0.535, 0.565, 0.19, 0)]
    if WIDE:
        tables += [(-0.10, 0.28, 0.12, 1), (1.14, 0.30, 0.12, 2), (-0.06, 0.86, 0.12, 3), (1.12, 0.86, 0.12, 4)]
    shirts = ['#c84a3a', '#3a6ab0', '#e0b040', '#4a9a5a', '#8a4aa0', '#e07a40', '#2a8a9a', '#e88aa0', '#6a6a72']
    hairs = ['#2a1a10', '#d8d8d8', '#6a4a2a', '#1a1414', '#b8803a', '#e8e0d0', '#3a2418', '#8a5a2a']
    skins = ['#e0b890', '#8a5a3a', '#c89a74', '#5a3a26', '#f0c8a8', '#a87850']
    for (cx, cy, R, ti) in tables:
        cv.mul(blur(ell(cx + 0.015, cy + 0.025, R * 1.05), 0.03), 0.4)
        s = R * 0.78
        angs = [0, 51, 103, 154, 257, 309] if ti == 0 else [30 + 60 * k for k in range(6)]
        ups = (1, 4) if ti == 0 else (2,)
        for k, a in enumerate(angs):
            r_ = R + s * 0.5
            x, y = cx + r_ * math.cos(math.radians(a)), cy + r_ * math.sin(math.radians(a))
            topperson(cv, x, y, a, s, shirts[(k * 3 + ti * 2) % 9], hairs[(k + ti) % 8], skins[(k * 2 + ti) % 6], hand_up=k in ups)
        cv.shape(ell(cx, cy, R), rgrad(cx - R * 0.3, cy - R * 0.3, R * 1.6, '#e0b070', '#9a6a38'), bevel=0.02, gloss=0.4)
        cv.mul(ring(cx, cy, R * 0.72, R * 0.72, 0.004), 0.12)
        for a in angs:
            qx, qy = cx + R * 0.76 * math.cos(math.radians(a)), cy + R * 0.76 * math.sin(math.radians(a))
            cv.shape(rot(rect(qx - R * 0.1, qy - R * 0.075, qx + R * 0.1, qy + R * 0.075), -a, qx, qy), '#fbfaf4', bevel=0.003, shadow=0.15, outline=0.25)
        u = R * 0.3
        cv.shape(rrect(cx - u, cy - u, cx + u, cy + u, u * 0.15), '#cfe6f0', bevel=u * 0.25, gloss=0.8)
        cv.shape(rrect(cx - u * 0.62, cy - u * 0.62, cx + u * 0.62, cy + u * 0.62, u * 0.1), '#2a5a8a', bevel=u * 0.12, depth=-1, shadow=0, gloss=0.2)
        cv.shape(rect(cx - u * 0.45, cy - u * 0.08, cx + u * 0.45, cy + u * 0.08), '#101820', bevel=0.002, shadow=0, gloss=0, outline=0)
        cv.shape(rot(rect(cx - u * 0.2, cy - u * 0.38, cx + u * 0.2, cy + u * 0.02), 8, cx, cy), '#ffffff', bevel=0.003, shadow=0.15, outline=0.25)
    return fin(cv, 'silver', 'silver')


# ============================================================== 13. Sahara Forest Project
def hz_sahara_forest_project():
    cv = Canvas(52113)
    sky2(cv, '#2f80c8', '#cfeaf2', horizon=0.40, clouds=0.15)
    cv.over(vgrad('#3fd8d0', '#18a0b0', 0.385, 0.46), band(0.39, 0.46))
    cv.add('#ffffff', (np.sin(XN * 80 + noise(cv.rng, 20, 2) * 6) > 0.8).astype(np.float32) * band(0.395, 0.46) * 0.25)
    K.land(cv, '#e8b860', 0.455, haze_col='#fff0c8', haze=0.5, rough=0.25)
    cv.add('#fff4d0', np.clip(1 - np.abs(YN - 0.47) / 0.025, 0, 1) * 0.35)
    if WIDE:
        # concentrated solar: mirrors on the left focusing onto a tower
        tx, tt = -0.15, 0.18
        cv.shape(rect(tx - 0.012, tt, tx + 0.012, 0.56), '#d8d4cc', bevel=0.006, gloss=0.3)
        bm = Z()
        mir = [(-0.23, 0.62), (-0.17, 0.62), (-0.11, 0.62), (-0.05, 0.62), (0.01, 0.62), (-0.20, 0.69), (-0.12, 0.69), (-0.04, 0.69)]
        for (x, y) in mir:
            bm = union(bm, line([(x, y - 0.01), (tx, tt + 0.02)], 0.003, soft=1.5))
        cv.add('#fff8d0', bm * 0.35)
        for (x, y) in mir:
            cv.shape(rect(x - 0.003, y, x + 0.003, y + 0.03), '#7a7a80', bevel=0, shadow=0.1, outline=0.3)
            cv.shape(rot(rect(x - 0.026, y - 0.01, x + 0.026, y + 0.006), 12 if x < tx else -12, x, y), '#a8d8f0', bevel=0.004, gloss=0.9, shadow=0.2)
        cv.glow(ell(tx, tt + 0.01, 0.02), '#fff4a0', 0.05, 1.0)
        cv.shape(rrect(tx - 0.022, tt - 0.01, tx + 0.022, tt + 0.03, 0.006), '#fff6c0', bevel=0.006, gloss=0.8)
        # algae ponds and bare dunes on the right
        for (x, w) in ((1.12, 0.17), (1.27, 0.12)):
            cv.shape(ell(x, 0.465, w, 0.045) * band(-1, 0.465), '#f2c87c', bevel=0.02, gloss=0.2, shadow=0.1, outline=0.2)
        cv.shape(ells([(1.04, 0.60, 0.09, 0.022), (1.17, 0.65, 0.09, 0.025)]), '#3aa060', bevel=0.004, depth=-1, shadow=0, gloss=0.6, outline=0.3)
    # crop rows in front
    crops = []
    for j in range(3):
        y = 0.81 + j * 0.055
        for i in range(int((XMAX - XMIN) / 0.045) + 2):
            x = XMIN + i * 0.045 + (j % 2) * 0.022
            crops.append((x, y, 0.024 + j * 0.003, 0.018 + j * 0.002))
    cv.flat(rects([(XMIN - 0.1, 0.795 + j * 0.055, XMAX + 0.1, 0.81 + j * 0.055) for j in range(3)]), '#9a7a40', 0.5)
    cv.shape(ells(crops), '#3aa83a', bevel=0.012, gloss=0.3, shadow=0.25)
    # long greenhouse: glass vaults over a wet honeycomb evaporator wall
    x0, x1 = (0.10, 0.90) if not WIDE else (0.06, 0.98)
    wy0, wy1 = 0.60, 0.78
    nv = 4 if not WIDE else 5
    vw = (x1 - x0) / nv
    gl = Z()
    for i in range(nv):
        a = x0 + i * vw
        gl = union(gl, ell(a + vw / 2, wy0 + 0.005, vw / 2 + 0.002, 0.13) * band(-1, wy0 + 0.005))
    cv.shape(gl, '#d8f0ec', bevel=0.02, gloss=0.7)
    cv.flat(gl * band(wy0 - 0.07, wy0 + 0.01), '#4ab04a', 0.55)
    ribs = Z()
    for i in range(nv):
        a = x0 + i * vw
        ribs = union(ribs, arc(a + vw / 2, wy0 + 0.005, vw * 0.22, 0.13, 180, 360, 0.004), rect(a - 0.003, wy0 - 0.13, a + 0.003, wy0 + 0.01))
    cv.mul(ribs * gl, 0.3)
    cv.add('#ffffff', gl * ell(x0 + vw * 0.35, wy0 - 0.09, vw * 0.25, 0.025, soft=3.0) * 0.4)
    cv.shape(rect(x0, wy0, x1, wy1), '#a87a48', bevel=0.012, gloss=0.2)
    wallin = rect(x0 + 0.01, wy0 + 0.015, x1 - 0.01, wy1 - 0.01)
    cv.flat(wallin, '#5a3a20', 0.85)
    hm = hexmask(x0, wy0, 0.034, thr=0.9) * wallin
    cv.flat(hm, '#d8ac70', 0.95)
    cv.add('#bfe8ff', wallin * vgrad('#ffffff', '#000000', wy0, wy1)[..., 0] * 0.12)
    cv.shape(rect(x0 - 0.01, wy0 - 0.008, x1 + 0.01, wy0 + 0.015), '#c8ccd0', bevel=0.006, shadow=0.15)
    # dripping water pipe along the top of the wall
    cv.add('#9fe0ff', rects([(x0 + 0.02 + k * 0.05, wy0 + 0.015, x0 + 0.023 + k * 0.05, wy0 + 0.05) for k in range(int((x1 - x0) / 0.05))]) * 0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 14. Future Circular Collider
def hz_future_circular_collider():
    cv = Canvas(52114)
    hz = 0.22
    cv.fill(vgrad('#6a9ad0', '#dcecf4', 0.0, hz))
    K.mountains(cv, hz + 0.01, '#8a9ab8', n=6, height=0.12)
    # countryside patchwork
    g = vgrad('#8ab070', '#3f7a3a', hz, 1.0)
    cv.over(g, band(hz, 1.02))
    n1, n2 = noise(cv.rng, 7, 1), noise(cv.rng, 11, 1)
    patch = np.floor(n1 * 5) / 5.0 + np.floor(n2 * 4) / 8.0
    pal = np.stack([0.08 * np.sin(patch * 9), 0.06 * np.cos(patch * 7), 0.05 * np.sin(patch * 5)], -1)
    cv.img = np.clip(cv.img + pal * band(hz + 0.02, 1.02)[..., None] * 1.5, 0, 1)
    cv.add('#e8d890', np.clip((n2 - 0.7) * 4, 0, 1) * band(hz + 0.02, 1.02) * 0.4)
    cv.over('#cfd8b0', np.clip(1 - np.abs(YN - hz) / 0.05, 0, 1) * 0.6)
    # roads and villages
    rd = lines([((XMIN - 0.1, 0.40), (0.2, 0.46), (0.6, 0.44), (XMAX + 0.1, 0.50)), ((0.3, hz + 0.02), (0.28, 0.6), (0.36, 1.05))], 0.004)
    cv.over('#e8e0d0', rd * 0.6)
    vil = []
    for _ in range(int(14 * (XMAX - XMIN))):
        x, y = randx(cv.rng), hz + 0.05 + cv.rng.random() * 0.7
        for k in range(4):
            vil.append((x + (cv.rng.random() - 0.5) * 0.03, y + (cv.rng.random() - 0.5) * 0.015, 0.005, 0.004))
    cv.shape(ells(vil, soft=0.8), '#f0e8e0', bevel=0, shadow=0.2, outline=0.2, ow=0.004)
    # the lake, crescent-shaped
    lp = bez((0.10, 0.36), (0.40, 0.50), (0.66, 0.30), 30)
    left, right = [], []
    for i, (x, y) in enumerate(lp):
        a, b = lp[max(0, i - 1)], lp[min(30, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        w = 0.008 + 0.05 * math.sin(math.pi * i / 30) ** 0.8 * (1.2 if i < 15 else 0.8)
        left.append((x - dy / L * w, y + dx / L * w)); right.append((x + dy / L * w, y - dx / L * w))
    lake = poly(left + right[::-1], soft=1.5)
    cv.shape(lake, vgrad('#7ab8e0', '#2a6aa8', 0.32, 0.5), bevel=0.01, depth=-1.0, shadow=0, gloss=0.3, outline=0.2)
    # the ring of light
    cx, cy, rx, ry = 0.5, 0.58, 0.37 if not WIDE else 0.46, 0.20 if not WIDE else 0.22
    rm = ring(cx, cy, rx, ry, 0.012)
    cv.glow(rm, '#7fd8ff', 0.035, 1.0)
    cv.add('#ffffff', rm)
    cv.glow(ell(cx - rx * 0.7, cy - ry * 0.7, 0.01), '#ffffff', 0.03, 1.0)
    # inset: cross-section of the tunnel and beam pipe
    ix, iy, ir = 0.76, 0.78, 0.145
    cv.mul(blur(ell(ix + 0.012, iy + 0.02, ir + 0.02), 0.02), 0.5)
    cv.shape(ell(ix, iy, ir + 0.016), '#f0f4f8', bevel=0.012, gloss=0.6)
    cv.over(vgrad('#0c1a2c', '#1a2a40', iy - ir, iy + ir), ell(ix, iy, ir))
    tun = ring(ix, iy, ir * 0.78, ir * 0.78, ir * 0.16)
    cv.shape(tun * ell(ix, iy, ir), '#a8b0b8', bevel=0.008, gloss=0.3, shadow=0)
    cv.over('#e8ecf0', ell(ix, iy, ir * 0.7) * 0.9)
    cv.shape(rect(ix - ir * 0.62, iy + ir * 0.4, ix + ir * 0.62, iy + ir * 0.72) * ell(ix, iy, ir * 0.7), '#8a929c', bevel=0.004, shadow=0)
    cv.glow(rect(ix - ir * 0.2, iy - ir * 0.64, ix + ir * 0.2, iy - ir * 0.58), '#ffffff', 0.01, 1.0)
    cv.shape(rect(ix - 0.05, iy + 0.02, ix + 0.0, iy + ir * 0.42), '#5a646e', bevel=0.004, shadow=0)
    cv.shape(ell(ix - 0.025, iy - 0.005, ir * 0.3), '#1a5ad0', bevel=0.012, gloss=0.7)
    cv.shape(ell(ix - 0.025, iy - 0.005, ir * 0.1), '#c8d8f0', bevel=0.006, gloss=0.6, shadow=0)
    cv.glow(ell(ix - 0.025, iy - 0.005, ir * 0.05), '#7fd8ff', 0.015, 1.0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. Earth BioGenome Project
def hz_earth_biogenome_project():
    cv = Canvas(52115)
    # lush garden behind glass
    cv.fill(vgrad('#1f5a30', '#3a8a40', 0.0, 0.75))
    n = noise(cv.rng, 7, 3)
    cv.over('#5ab04a', np.clip((n - 0.5) * 3, 0, 1) * 0.6)
    cv.over('#16401f', np.clip((0.45 - n) * 3, 0, 1) * 0.6)
    leaves = []
    for _ in range(int(40 * (XMAX - XMIN))):
        leaves.append((randx(cv.rng), cv.rng.random() * 0.75, 0.02 + 0.04 * cv.rng.random(), 0.012 + 0.02 * cv.rng.random()))
    cv.over('#7ac85a', ells(leaves, soft=3.0) * 0.35)
    if WIDE:
        # giraffe in the garden behind the glass
        gx, gy = 1.12, 0.62
        gm = union(ell(gx, gy, 0.07, 0.04), line([(gx - 0.05, gy - 0.01), (gx - 0.09, gy - 0.22)], 0.025),
                   ell(gx - 0.105, gy - 0.23, 0.025, 0.014), lines([((gx - 0.04, gy + 0.02), (gx - 0.045, gy + 0.14)), ((gx + 0.04, gy + 0.02), (gx + 0.05, gy + 0.14))], 0.014))
        cv.shape(gm, '#d8a050', bevel=0.01, gloss=0.2, shadow=0.2)
        cv.mul(ells([(gx + 0.02 * ((i % 3) - 1), gy - 0.01 + 0.012 * (i // 3), 0.008, 0.006) for i in range(6)] +
                    [(gx - 0.065, gy - 0.07, 0.006, 0.006), (gx - 0.08, gy - 0.14, 0.006, 0.006)]) * gm, 0.4)
    # glass wall: mullions and reflection
    cv.add('#ffffff', rects([(x, 0.0, x + 0.008, 0.75) for x in np.arange(XMIN + 0.05, XMAX, 0.28)]) * 0.3)
    cv.add('#ffffff', poly([(0.62, 0.0), (0.72, 0.0), (0.52, 0.75), (0.42, 0.75)], soft=6.0) * 0.08)
    # frosty biobank floor
    cv.over(vgrad('#e8f0f4', '#a8b8c4', 0.75, 1.0), band(0.75, 1.02))
    cv.flat(band(0.745, 0.76), '#c8d4dc', 0.9)
    if WIDE:
        for (x, s) in ((-0.17, 1.0), (-0.04, 0.9), (1.04, 0.9), (1.18, 1.0)):
            w, h = 0.05 * s, 0.30 * s
            base = 0.92
            K.puff(cv, x, base - h - 0.04, 0.05, n=4, col='#f4fafc', drift=(0.015, -0.035), a=0.7)
            cv.shape(union(rect(x - w, base - h, x + w, base), ell(x, base - h, w, w * 0.4)), agrad('#f4f8fa', '#8a98a4', 20), bevel=w * 0.6, depth=1.4, gloss=0.7)
            cv.flat(band(base - h * 0.55, base - h * 0.5) * rect(x - w, 0, x + w, 1), '#3a7ab0', 0.8)
            cv.over('#ffffff', ell(x, base, w * 1.6, 0.02, soft=4.0) * 0.6)
    # the helix, with leaf / feather / fish caught in its turns
    cx, y0, y1, A = 0.5, 0.12, 0.92, 0.17
    N = 120
    ph = lambda t: t * math.pi * 3.0 + 0.6
    s1 = [(cx + A * math.sin(ph(i / N)), y0 + (y1 - y0) * i / N, math.cos(ph(i / N))) for i in range(N + 1)]
    s2 = [(cx - A * math.sin(ph(i / N)), y0 + (y1 - y0) * i / N, -math.cos(ph(i / N))) for i in range(N + 1)]

    def part(st, front):
        segs, cur = [], []
        for (x, y, z) in st:
            if (z >= 0) == front:
                cur.append((x, y))
            elif cur:
                segs.append(cur); cur = []
        if cur:
            segs.append(cur)
        return lines([s for s in segs if len(s) > 1], 0.026)
    rungs = lines([((s1[i][0], s1[i][1]), (s2[i][0], s2[i][1])) for i in range(3, N, 6)], 0.008)
    cv.glow(ell(cx, 0.52, 0.25, 0.42), '#e8fff0', 0.05, 0.25)
    cv.shape(part(s1, False), '#8a98a8', bevel=0.01, gloss=0.4, shadow=0.2)
    cv.shape(part(s2, False), '#7a9a7a', bevel=0.01, gloss=0.4, shadow=0.2)
    cv.shape(rungs, '#e8eef2', bevel=0.003, shadow=0.15, outline=0.35, ow=0.005)
    # leaf (top)
    lf = X.leaf(0.47, 0.27, 0.30, -60)
    cv.shape(lf, '#3fae3a', bevel=0.02, gloss=0.4)
    cv.mul(line([(0.39, 0.33), (0.55, 0.21)], 0.006), 0.3)
    # feather (middle)
    fpath = bez((0.60, 0.62), (0.52, 0.52), (0.38, 0.44), 20)
    fv = blade(fpath, 0.10, 0.03)
    cv.shape(fv, agrad('#e8f0ff', '#5a8ad0', 30), bevel=0.016, gloss=0.4)
    cv.mul(lines([fpath], 0.006), 0.3)
    cv.mul(lines([((p[0], p[1]), (p[0] + 0.03, p[1] - 0.035)) for p in fpath[3:18:3]] + [((p[0], p[1]), (p[0] - 0.02, p[1] + 0.035)) for p in fpath[3:18:3]], 0.003) * fv, 0.25)
    # fish (bottom)
    fx, fy = 0.50, 0.77
    fish = union(ell(fx, fy, 0.11, 0.05), poly([(fx + 0.09, fy), (fx + 0.17, fy - 0.05), (fx + 0.155, fy), (fx + 0.17, fy + 0.05)]))
    cv.shape(fish, agrad('#ffb050', '#d0502a', 70), bevel=0.02, gloss=0.6)
    cv.shape(ell(fx - 0.065, fy - 0.012, 0.011), '#ffffff', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(ell(fx - 0.063, fy - 0.012, 0.005), '#101010', bevel=0, shadow=0, outline=0)
    cv.mul(arc(fx - 0.03, fy, 0.03, 0.04, -60, 60, 0.004), 0.35)
    # front strands
    cv.shape(part(s1, True), '#e8eef4', bevel=0.012, gloss=0.7)
    cv.shape(part(s2, True), '#8ae08a', bevel=0.012, gloss=0.7)
    # frost sparkle
    sp = ells([(cx + (cv.rng.random() - 0.5) * 0.6, 0.15 + cv.rng.random() * 0.75, 0.003, 0.003) for _ in range(30)], soft=1.0)
    cv.add('#ffffff', sp * 0.9)
    return fin(cv, 'gold', 'gold')


# ============================================================== 16. Manhattan Dome
def hz_manhattan_dome():
    cv = Canvas(52116)
    hz = 0.24
    cv.fill(vgrad('#5a7ab8', '#f8c880', 0.0, hz))
    # grey rain clouds outside the dome
    for (x, y, s) in ((0.86, 0.12, 0.10), (0.10, 0.36, 0.0)) + (((-0.12, 0.10, 0.12), (1.14, 0.20, 0.11)) if WIDE else ()):
        if s:
            K.puff(cv, x, y, s, n=5, col='#8a909c', drift=(0.04, 0.0), a=0.9)
            cv.add('#c8d0dc', lines([((x + 0.02 * k - 0.04, y + 0.04), (x + 0.02 * k - 0.06, y + 0.14)) for k in range(6)], 0.003) * 0.5)
    # water: rivers and harbour
    cv.over(vgrad('#3a7ab8', '#1a3a6a', hz, 1.0), band(hz, 1.02))
    cv.add('#ffd890', (np.sin(YN * 140 + noise(cv.rng, 25, 2) * 6) > 0.8).astype(np.float32) * band(hz, 1.02) * 0.2)
    # far shores
    shores = poly([(XMIN - 0.1, hz), (XMAX + 0.1, hz), (XMAX + 0.1, hz + 0.03), (XMIN - 0.1, hz + 0.05)])
    cv.over('#6a7a5a', shores)
    for sgn in (-1, 1):
        x0 = 0.5 + sgn * 0.47
        x1 = XMAX + 0.2 if sgn > 0 else XMIN - 0.2
        sh = poly([(x0, hz + 0.03), (x1, hz + 0.03), (x1, 1.05), (x0 + sgn * 0.05, 1.05)])
        cv.over(vgrad('#8a8a6a', '#4a5040', hz, 1.0), sh)
        if WIDE:
            # aerial city blocks: rooftops between dark streets, a few parks
            gx = np.mod((XN - x0) / 0.055, 1.0)
            gy = np.mod((YN - hz) / (0.03 + (YN - hz) * 0.08), 1.0)
            street = ((gx < 0.16) | (gy < 0.2)).astype(np.float32)
            nb = noise(cv.rng, 18, 1)
            roofs = mix('#c8b090', '#e8d0a0', 0) * 0 + vgrad('#d8c0a0', '#a89070', hz, 1.0)
            roofs = roofs * (0.75 + 0.45 * nb[..., None])
            blk = sh * (1 - ndi.gaussian_filter(street, 0.8))
            cv.over(np.clip(roofs, 0, 1), blk)
            cv.over('#5a7a3a', blk * np.clip((noise(cv.rng, 10, 2) - 0.62) * 8, 0, 1))
            cv.mul(shift(blk, 0.004, 0.006) * (1 - blk) * sh, 0.35)
            cv.add('#ffd890', blk * hgrad('#ffffff', '#000000', 0.0, 1.0)[..., 0] * 0.15)
    # the island
    isl = ell(0.5, 0.80, 0.33, 0.13)
    cv.shape(isl, '#6a7a4a', bevel=0.02, gloss=0.2)
    # skyscrapers, golden-lit
    rng = cv.rng
    bld = []
    spec = [(0.21, 0.05, 0.14), (0.26, 0.06, 0.22), (0.31, 0.05, 0.30), (0.355, 0.06, 0.40), (0.41, 0.05, 0.33), (0.455, 0.07, 0.50),
            (0.52, 0.05, 0.38), (0.565, 0.06, 0.44), (0.62, 0.05, 0.30), (0.665, 0.06, 0.24), (0.72, 0.05, 0.17), (0.33, 0.05, 0.16),
            (0.50, 0.06, 0.20), (0.62, 0.06, 0.13)]
    for i, (x, w, h) in enumerate(spec):
        base = 0.80 + (0.035 if i >= 11 else 0.0)
        bld.append((x, base - h, x + w, base))
    bld.sort(key=lambda b: b[3])
    for k_, (x0, y0, x1, y1) in enumerate(bld):
        cv.shape(rect(x0, y0, x1, y1), hgrad('#ffd890', '#7a5a5a', x0, x1), bevel=0.008, gloss=0.4, shadow=0.3)
        cv.mul(rects([(x0 + 0.006, y0 + 0.012 + 0.024 * k, x1 - 0.006, y0 + 0.018 + 0.024 * k) for k in range(int((y1 - y0) / 0.024))]), 0.3)
        if y1 - y0 > 0.35:
            xm = (x0 + x1) / 2
            cv.shape(poly([(x0 + 0.008, y0 + 0.002), (xm, y0 - 0.05), (x1 - 0.008, y0 + 0.002)]), '#f4e0b0', bevel=0.006, gloss=0.6, shadow=0.15)
            cv.shape(rect(xm - 0.002, y0 - 0.09, xm + 0.002, y0 - 0.04), '#e8d8c0', bevel=0, shadow=0, outline=0.3)
    # boats on the rivers
    for (x, y) in ((0.12, 0.70), (0.90, 0.86)) + (((1.0, 0.5), (-0.02, 0.92)) if WIDE else ()):
        cv.add('#ffffff', poly([(x, y), (x + 0.07, y - 0.008), (x + 0.07, y + 0.008)], soft=3.0) * 0.5)
        cv.shape(poly([(x - 0.02, y - 0.008), (x + 0.012, y - 0.008), (x + 0.02, y), (x + 0.012, y + 0.008), (x - 0.02, y + 0.008)]), '#ffffff', bevel=0.004, shadow=0.2)
    # geodesic dome
    dcx, dcy, drx, dry = 0.5, 0.82, 0.40, 0.56
    dm = ell(dcx, dcy, drx, dry) * band(-1, dcy)
    cv.add('#ffe8b0', dm * 0.12)
    cv.add('#ffffff', ell(dcx - drx * 0.4, dcy - dry * 0.7, drx * 0.35, dry * 0.25, soft=8.0) * dm * 0.35)
    NL = 6
    rows = []
    for i in range(NL + 1):
        lat = (i / NL) * math.pi / 2 * 0.97
        nlon = 12
        row = []
        for j in range(-nlon, nlon + 1):
            lon = (j + 0.5 * (i % 2)) * math.pi / (2 * nlon)
            if abs(lon) > math.pi / 2:
                continue
            row.append((dcx + drx * math.cos(lat) * math.sin(lon), dcy - dry * math.sin(lat)))
        rows.append(row)
    segs = []
    for i, row in enumerate(rows):
        segs.append(tuple(row))
        if i < NL:
            nxt = rows[i + 1]
            for p in row:
                q = sorted(nxt, key=lambda r: abs(r[0] - p[0]))[:2]
                for qq in q:
                    segs.append((p, qq))
    gm = lines(segs, 0.004) * dm
    cv.over('#fff4d8', gm * 0.6)
    glint = ells([(dcx - 0.18, dcy - 0.36, 0.012, 0.012), (dcx + 0.08, dcy - 0.48, 0.008, 0.008)], soft=1.0)
    cv.glow(glint, '#fff0c0', 0.03, 1.0)
    rimm = sub(ell(dcx, dcy, drx + 0.006, dry + 0.006), ell(dcx, dcy, drx - 0.006, dry - 0.006)) * band(-1, dcy)
    cv.shape(rimm, '#fff0d0', bevel=0.004, shadow=0.15, outline=0.3, gloss=0.6)
    return fin(cv, 'gold', 'gold')


# ============================================================== 17. Project Cybersyn
def screen(cv, x0, y0, x1, y1, kind, rng):
    cv.shape(rrect(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, 0.02), '#e8e2d4', bevel=0.012, gloss=0.4)
    sm = rrect(x0, y0, x1, y1, 0.018)
    cv.over(vgrad('#3a1a08', '#5a2a0c', y0, y1), sm)
    cv.glow(sm, '#ff9a30', 0.02, 0.35)
    w, h = x1 - x0, y1 - y0
    if kind == 'line':
        pts = [(x0 + w * (0.08 + 0.84 * i / 8), y1 - h * (0.2 + 0.6 * rng.random())) for i in range(9)]
        m = line(pts, 0.007)
        cv.glow(m, '#ffb040', 0.01, 0.9)
        cv.add('#ffe0a0', m)
    elif kind == 'bars':
        rs = []
        for i in range(6):
            bh = h * (0.2 + 0.6 * rng.random())
            bx = x0 + w * (0.1 + 0.14 * i)
            rs.append((bx, y1 - h * 0.1 - bh, bx + w * 0.09, y1 - h * 0.1))
        m = rects(rs)
        cv.add('#ff8a2a', m * 0.9)
    else:
        # factory flow chart: boxes and arrows
        bs = [(x0 + w * 0.12, y0 + h * 0.3), (x0 + w * 0.45, y0 + h * 0.3), (x0 + w * 0.78, y0 + h * 0.3), (x0 + w * 0.45, y0 + h * 0.72)]
        m = union(rects([(x - w * 0.08, y - h * 0.1, x + w * 0.08, y + h * 0.1) for (x, y) in bs]),
                  lines([(bs[0], bs[1]), (bs[1], bs[2]), (bs[1], bs[3])], 0.004))
        cv.glow(m, '#ffd060', 0.01, 0.6)
        cv.add('#fff0c0', m * 0.85)
    cv.add('#ffffff', ell(x0 + w * 0.3, y0 + h * 0.25, w * 0.3, h * 0.2, soft=6.0) * sm * 0.12)


def swivel(cv, cx, base, s, d=1, cushion='#e07a2a'):
    """1970s white fibreglass swivel chair in profile, facing d. Returns nothing."""
    k = s
    cv.mul(blur(ell(cx, base, k * 0.28, k * 0.04), 0.012), 0.5)
    cv.shape(ell(cx, base - k * 0.02, k * 0.24, k * 0.045), '#f4f2ec', bevel=0.012, gloss=0.6)
    cv.shape(poly([(cx - k * 0.04, base - k * 0.04), (cx - k * 0.025, base - k * 0.30), (cx + k * 0.025, base - k * 0.30), (cx + k * 0.04, base - k * 0.04)]), '#e8e6e0', bevel=0.01, gloss=0.6)
    # shell: seat and high curved back
    back_x = cx - d * k * 0.22
    shell = union(poly([(cx + d * k * 0.26, base - k * 0.32), (cx + d * k * 0.28, base - k * 0.38), (back_x, base - k * 0.40), (back_x - d * k * 0.06, base - k * 0.36),
                        (back_x - d * k * 0.08, base - k * 0.30), (cx + d * k * 0.2, base - k * 0.28)]),
                  ell(back_x - d * k * 0.03, base - k * 0.66, k * 0.11, k * 0.30))
    cv.shape(shell, '#f6f4ee', bevel=k * 0.07, depth=1.4, gloss=0.7)
    cv.shape(union(rrect(min(cx + d * k * 0.24, back_x + d * k * 0.02), base - k * 0.43, max(cx + d * k * 0.24, back_x + d * k * 0.02), base - k * 0.37, k * 0.03),
                   ell(back_x + d * k * 0.03, base - k * 0.64, k * 0.06, k * 0.24)), cushion, bevel=k * 0.04, gloss=0.4, shadow=0.1)
    # armrest with a button panel
    ax0, ax1 = cx - d * k * 0.12, cx + d * k * 0.30
    arm = rrect(min(ax0, ax1), base - k * 0.53, max(ax0, ax1), base - k * 0.47, k * 0.03)
    cv.shape(union(arm, rect(cx + d * k * 0.05 - k * 0.025, base - k * 0.5, cx + d * k * 0.05 + k * 0.025, base - k * 0.38)), '#f6f4ee', bevel=k * 0.02, gloss=0.6)
    bc = ['#e83a2a', '#f0c030', '#3a9ae0', '#ffffff', '#3ac060']
    for i in range(5):
        x = cx + d * k * (0.0 + 0.055 * i)
        cv.shape(rect(x - k * 0.018, base - k * 0.545, x + k * 0.018, base - k * 0.515), bc[i], bevel=0.003, shadow=0.1, outline=0.4, ow=0.004, gloss=0.6)


def hz_project_cybersyn():
    cv = Canvas(52117)
    cv.fill(vgrad('#3a2416', '#5a3a22', 0.0, 0.60))
    # wood-panelled hexagonal wall
    cv.mul(rects([(x, 0.0, x + 0.005, 0.62) for x in np.arange(XMIN, XMAX, 0.06)]), 0.2)
    if WIDE:
        for sgn in (-1, 1):
            x = 0.5 + sgn * 0.62
            cv.mul(poly([(x, 0.0), (x + sgn * 0.02, 0.0), (x + sgn * 0.02, 0.62), (x, 0.62)]), 0.4)
        # slit window onto the Andes and the city
        wx0, wx1, wy0, wy1 = -0.22, 0.04, 0.10, 0.20
        cv.shape(rect(wx0 - 0.01, wy0 - 0.01, wx1 + 0.01, wy1 + 0.01), '#e8e2d4', bevel=0.006)
        win = rect(wx0, wy0, wx1, wy1)
        cv.over(vgrad('#8ab0d8', '#f0c890', wy0, wy1), win)
        mt = poly([(wx0, 0.185), (-0.17, 0.13), (-0.12, 0.165), (-0.06, 0.115), (0.0, 0.16), (wx1, 0.14), (wx1, wy1), (wx0, wy1)])
        cv.over('#7a8aa0', mt * win)
        cv.over('#ffffff', poly([(-0.075, 0.13), (-0.06, 0.115), (-0.045, 0.13)]) * win * 0.9)
        cv.over('#5a5a60', rects([(wx0 + 0.01 * i * 2, 0.19 - 0.005 * (i % 3), wx0 + 0.01 * i * 2 + 0.012, wy1) for i in range(13)]) * win)
        # red alarm light
        cv.glow(ell(1.12, 0.10, 0.03), '#ff2a1a', 0.08, 1.0)
        cv.shape(ell(1.12, 0.10, 0.025) * band(-1, 0.105), '#ff4a3a', bevel=0.012, gloss=0.8)
        cv.shape(rect(1.09, 0.10, 1.15, 0.115), '#3a3a3a', bevel=0.004)
        screen(cv, 0.96, 0.24, 1.20, 0.50, 'line', cv.rng)
        screen(cv, -0.20, 0.27, 0.0, 0.52, 'bars', cv.rng)
    # wall of glowing screens
    screen(cv, 0.34, 0.10, 0.60, 0.30, 'line', cv.rng)
    screen(cv, 0.66, 0.10, 0.90, 0.30, 'bars', cv.rng)
    screen(cv, 0.10, 0.36, 0.38, 0.56, 'flow', cv.rng)
    screen(cv, 0.44, 0.36, 0.66, 0.56, 'bars', cv.rng)
    screen(cv, 0.72, 0.36, 0.90, 0.56, 'line', cv.rng)
    # orange carpet floor
    cv.over(vgrad('#c86a2a', '#6a3014', 0.62, 1.0), band(0.62, 1.02))
    cv.flat(band(0.615, 0.63), '#2a1a10', 0.9)
    cv.add('#ffa040', ell(0.5, 0.64, 0.5, 0.06, soft=8.0) * 0.25)
    if WIDE:
        swivel(cv, -0.08, 0.80, 0.42, 1, cushion='#7a4a2a')
        swivel(cv, 1.10, 0.80, 0.42, -1, cushion='#7a4a2a')
    swivel(cv, 0.50, 0.95, 0.80, -1)
    return fin(cv, 'gold', 'gold')


# ============================================================== 18. C4 Rice Project
def hz_c4_rice_project():
    cv = Canvas(52118)
    cv.fill(vgrad('#a8c8b0', '#f4e8c0', 0.0, 0.40))
    cv.add('#fff0c0', np.clip(1 - np.sqrt((XN - 0.84) ** 2 + (YN - 0.28) ** 2) / 0.35, 0, 1) ** 2 * 0.7)
    cv.over('#fffae0', ell(0.84, 0.28, 0.05))
    K.hills(cv, 0.30, '#7a9a7a', amp=0.06, seed_scale=2)
    X.terraces(cv, 0.42, 1.0, n=7, col='#5aa04a', water='#a8d8d0')
    for y in (0.40, 0.56):
        cv.over('#f4f8f0', np.clip(1 - np.abs(YN - y) / 0.05, 0, 1) * np.clip(noise(cv.rng, 4, 2) * 1.4, 0, 1) * 0.6)
    cv.over('#eef4ea', band(0.0, 1.0) * 0.18)
    if WIDE:
        for (x, b, s) in ((-0.16, 0.66, 0.2), (-0.04, 0.76, 0.22), (1.04, 0.72, 0.2)):
            person(cv, x, b, s, 1 if x < 0.5 else -1, shirt='#4a6a8a', pants='#2a3a4a', skin='#c89068', hair=None, arm=(110, 150), arm2=60, lean=0.4, hat=('cone', '#e8d090'))
        gx0, gx1, gy = 1.08, 1.30, 0.56
        cv.shape(rect(gx0, gy - 0.08, gx1, gy), '#d8eef0', bevel=0.008, gloss=0.6)
        cv.shape(poly([(gx0 - 0.01, gy - 0.075), (gx0 + 0.11, gy - 0.15), (gx1 + 0.01, gy - 0.075)]), '#e8f6f8', bevel=0.01, gloss=0.8)
        cv.mul(rects([(gx0 + 0.03 * i, gy - 0.08, gx0 + 0.03 * i + 0.003, gy) for i in range(8)]), 0.25)
        cv.flat(rect(gx0 + 0.01, gy - 0.04, gx1 - 0.01, gy - 0.005), '#5aa04a', 0.5)
        person(cv, 1.15, gy + 0.002, 0.10, 1, shirt='#ffffff', pants='#ffffff', skin='#e0b890', hair='#2a1a10', arm=90)
        # a few more tall golden stalks in the paddies
        for (x, y) in ((-0.20, 0.86), (-0.08, 0.94), (1.10, 0.92), (1.20, 0.82)):
            cv.shape(blade(bez((x, y), (x + 0.01, y - 0.18), (x + 0.07, y - 0.2), 12), 0.012, 0.006), '#9aaa3a', bevel=0.004, shadow=0.15)
            cv.shape(ells([(x + 0.07 + 0.006 * (k % 2), y - 0.19 + k * 0.018, 0.009, 0.013) for k in range(5)]), '#f0c040', bevel=0.006, gloss=0.5, shadow=0.2)
    # broad leaf with a pattern of cell rings (Kranz anatomy)
    lp = bez((0.28, 1.02), (0.17, 0.70), (0.10, 0.50), 20)
    cv.shape(blade(lp, 0.10, 0.0), '#3a9a3a', bevel=0.02, gloss=0.4)
    lp2 = bez((0.30, 1.02), (0.52, 0.86), (0.88, 0.86), 20)
    lm2 = blade(lp2, 0.15, 0.0)
    cv.shape(lm2, '#3fa03a', bevel=0.02, gloss=0.4)
    es = []
    for t in range(3, 16, 2):
        x, y = lp2[t]
        w = 0.15 * (1 - t / 20) * 0.5
        for o in (-0.45, 0.0, 0.45):
            es.append((x, y + o * w, 0.012, 0.012))
    rm = ells(es)
    rin = ells([(a, b, c * 0.5, d * 0.5) for (a, b, c, d) in es])
    cv.add('#d8ffa0', sub(rm, rin) * lm2 * 0.6)
    cv.add('#7ad050', rin * lm2 * 0.3)
    # the stem arching over
    stem = bez((0.32, 1.02), (0.34, 0.28), (0.50, 0.19), 30)
    cv.shape(blade(stem, 0.032, 0.018), '#8aaa3a', bevel=0.008, gloss=0.4)
    # heavy drooping panicle: rachis, hanging branches, separate golden grains
    rach = bez((0.50, 0.19), (0.72, 0.16), (0.76, 0.64), 30)
    cv.shape(lines([rach], 0.014), '#c8a040', bevel=0.004, shadow=0.15)
    groups = [[], [], []]
    br_ = []
    for i in range(3, 30, 4):
        x, y = rach[i]
        L = 0.07 + 0.09 * (i / 30)
        br = bez((x, y), (x + 0.05, y + 0.02), (x + 0.04 + 0.02 * (i % 2), y + L), 8)
        br_.append(br)
        for k, (bx, by) in enumerate(br[2::2]):
            groups[k % 3].append((bx + 0.004, by, 0.016, 0.026))
    for i, (x, y) in enumerate(rach[2::3]):
        groups[i % 3].append((x - 0.012, y + 0.016, 0.016, 0.026))
    cv.shape(lines(br_, 0.006), '#b8903a', bevel=0, shadow=0.1, outline=0.35, ow=0.004)
    for gi, g in enumerate(groups):
        cv.shape(ells(g), agrad('#ffe890', '#c88a20', 60), bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    return fin(cv, 'gold', 'gold')


ICONS = {
    'hz_destination_earth': hz_destination_earth,
    'hz_bering_strait_crossing': hz_bering_strait_crossing,
    'hz_robocup_2050': hz_robocup_2050,
    'hz_mohole': hz_mohole,
    'hz_gigaton_air_capture': hz_gigaton_air_capture,
    'hz_wardenclyffe': hz_wardenclyffe,
    'hz_quantum_internet': hz_quantum_internet,
    'hz_rosetta_project': hz_rosetta_project,
    'hz_hundred_days_mission': hz_hundred_days_mission,
    'hz_ocean_cleanup': hz_ocean_cleanup,
    'hz_civilian_climate_corps': hz_civilian_climate_corps,
    'hz_citizens_assembly': hz_citizens_assembly,
    'hz_sahara_forest_project': hz_sahara_forest_project,
    'hz_future_circular_collider': hz_future_circular_collider,
    'hz_earth_biogenome_project': hz_earth_biogenome_project,
    'hz_manhattan_dome': hz_manhattan_dome,
    'hz_project_cybersyn': hz_project_cybersyn,
    'hz_c4_rice_project': hz_c4_rice_project,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r2_fw_a', 'r2_fw_a', procs=6)
