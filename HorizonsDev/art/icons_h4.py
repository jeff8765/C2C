"""Horizons icon batch H4: Atomic-era (HT) and Information-era (HN) wonders and buildings.

One scene function per building; scene id = building type in lower case without 'building_'.
World Wonders finish with fin(cv, 'gold', 'gold'), ordinary buildings with fin(cv, 'steel').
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

CONC = '#b4b0a4'       # weathered concrete
DARK = '#2a2e36'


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


def streaks(cv, col='#ffffff', a=0.5, ymax=0.6, scale=9):
    """Wind-drawn horizontal cloud streaks in the sky above ymax."""
    n = noise(cv.rng, scale, 2)
    st = ndi.gaussian_filter(np.clip((n - 0.55) * 3.0, 0, 1), (1.2 * U / 384.0, 16.0 * U / 384.0))
    cv.over(col, np.clip(st * 1.7, 0, 1) * a * np.clip((ymax - YN) / 0.15, 0, 1))


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    """Draw a thin structural mask (lattice, struts, cables)."""
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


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


def windows(cv, x0, x1, y0, y1, nx, ny, col='#27303f', wf=0.5, hf=0.6, a=0.9, clip=None):
    """Grid of nx x ny window rectangles inside the box."""
    gx, gy = (x1 - x0) / nx, (y1 - y0) / ny
    rs = []
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + gx * (i + 0.5), y0 + gy * (j + 0.5)
            rs.append((cx - gx * wf / 2, cy - gy * hf / 2, cx + gx * wf / 2, cy + gy * hf / 2))
    m = rects(rs, soft=0.4)
    if clip is not None:
        m = m * clip
    cv.over(col, m * a)
    return m


def airship(cv, cx, cy, L, col='#d3dae2', ang=0.0, gond=True, gloss=0.7):
    """Rigid airship seen from the side, nose to the LEFT. L = length, ang = rotation (ccw)."""
    r = L * 0.12
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    tx = cx + L * 0.5
    fins = union(poly([(tx - L * 0.21, cy - r * 0.5), (tx - L * 0.05, cy - r * 1.3), (tx + L * 0.01, cy - r * 1.3), (tx - L * 0.02, cy - r * 0.05)]),
                 poly([(tx - L * 0.21, cy + r * 0.5), (tx - L * 0.05, cy + r * 1.3), (tx + L * 0.01, cy + r * 1.3), (tx - L * 0.02, cy + r * 0.05)]))
    cv.shape(R_(fins), darken(col, 0.2), bevel=0.01, gloss=0.3, shadow=0.2)
    hull = union(ell(cx - L * 0.06, cy, L * 0.44, r),
                 poly([(cx + L * 0.05, cy - r * 0.985), (tx, cy - r * 0.08), (tx, cy + r * 0.08), (cx + L * 0.05, cy + r * 0.985)], soft=1.2))
    hm = R_(hull)
    cv.shape(hm, col, bevel=r * 0.8, depth=1.5, gloss=gloss)
    pl = union(arc(cx - L * 0.06, cy, L * 0.44, r * 0.4, 0, 360, 0.004), arc(cx - L * 0.06, cy, L * 0.44, r * 0.75, 0, 360, 0.004),
               lines([((cx + L * k, cy - r), (cx + L * k, cy + r)) for k in (-0.34, -0.2, -0.06, 0.08, 0.22)], 0.004))
    cv.mul(R_(pl) * hm, 0.2)
    cv.shape(R_(poly([(tx - L * 0.2, cy - r * 0.05), (tx + L * 0.02, cy - r * 0.1), (tx + L * 0.02, cy + r * 0.1), (tx - L * 0.2, cy + r * 0.05)])),
             lighten(col, 0.1), bevel=0.004, shadow=0, outline=0.35, ow=0.005)
    if gond:
        cv.shape(R_(rrect(cx - L * 0.31, cy + r * 0.9, cx - L * 0.17, cy + r * 1.3, r * 0.15)), darken(col, 0.5), bevel=0.008, shadow=0.15)
        cv.shape(R_(rrect(cx + L * 0.06, cy + r * 0.86, cx + L * 0.13, cy + r * 1.12, r * 0.1)), darken(col, 0.45), bevel=0.006, shadow=0.1)


def biplane_f(cv, cx, cy, s, ang=0.0, body='#b8862c', wing='#efe2b8'):
    """Biplane seen from the front quarter: two stacked wings, struts, round nose, wheels. s = wingspan."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    up, lo = cy - s * 0.17, cy + s * 0.075
    dk = darken(body, 0.5)
    cv.shape(R_(union(poly([(cx - s * 0.035, cy - s * 0.08), (cx, cy - s * 0.33), (cx + s * 0.035, cy - s * 0.08)]),
                      rect(cx - s * 0.17, cy - s * 0.125, cx + s * 0.17, cy - s * 0.09))), darken(body, 0.15), bevel=0.006, shadow=0.15)
    cv.shape(R_(rrect(cx - s * 0.45, lo - s * 0.032, cx + s * 0.45, lo + s * 0.032, s * 0.03)), darken(wing, 0.14), bevel=0.012, gloss=0.3)
    st = union(lines([((cx + s * k, up), (cx + s * k, lo)) for k in (-0.37, -0.21, 0.21, 0.37)], 0.008),
               lines([((cx - s * 0.37, up), (cx - s * 0.21, lo)), ((cx + s * 0.37, up), (cx + s * 0.21, lo)),
                      ((cx - s * 0.05, cy + s * 0.08), (cx - s * 0.12, cy + s * 0.23)), ((cx + s * 0.05, cy + s * 0.08), (cx + s * 0.12, cy + s * 0.23))], 0.006))
    thin(cv, R_(st), dk, sh=0.0, ol=0.35, ow=0.005)
    cv.shape(R_(ells([(cx - s * 0.125, cy + s * 0.235, s * 0.028, s * 0.05), (cx + s * 0.125, cy + s * 0.235, s * 0.028, s * 0.05)])), '#26262a', bevel=0.004, shadow=0.1, gloss=0.2)
    cv.shape(R_(ell(cx, cy, s * 0.09, s * 0.105)), body, bevel=s * 0.05, depth=1.4, gloss=0.5)
    cv.shape(R_(rrect(cx - s * 0.5, up - s * 0.036, cx + s * 0.5, up + s * 0.036, s * 0.035)), wing, bevel=0.014, gloss=0.4)
    cv.add('#ffffff', R_(ell(cx, cy, s * 0.2)) * 0.13)
    thin(cv, R_(line([(cx - s * 0.18, cy - s * 0.07), (cx + s * 0.18, cy + s * 0.07)], 0.009)), '#3a2c20', sh=0.0, ol=0.3, ow=0.004)
    cv.shape(R_(ell(cx, cy, s * 0.032)), '#d8dce0', bevel=0.005, shadow=0, gloss=0.7)


def sub_mask(cx, cy, L):
    """Modern submarine silhouette, bow to the LEFT; cy = hull centreline."""
    h = L * 0.075
    hull = union(rrect(cx - L * 0.5, cy - h, cx + L * 0.3, cy + h, h),
                 poly([(cx + L * 0.2, cy - h), (cx + L * 0.5, cy - h * 0.15), (cx + L * 0.5, cy + h * 0.15), (cx + L * 0.2, cy + h)], soft=1.0))
    sx = cx - L * 0.16
    sail = rrect(sx - L * 0.07, cy - h * 2.5, sx + L * 0.07, cy - h * 0.5, h * 0.4)
    tail = poly([(cx + L * 0.40, cy - h * 1.35), (cx + L * 0.47, cy - h * 1.35), (cx + L * 0.49, cy + h * 1.25), (cx + L * 0.42, cy + h * 1.25)])
    return union(hull, sail, tail)


def uboat(cv, cx, wl, L, col='#5d6871', flip=False):
    """Surfaced WW2-style submarine in side view, bow LEFT (flip: bow right). wl = waterline y."""
    h = L * 0.055
    f = -1.0 if flip else 1.0
    pts = [(-0.5, -1.3), (-0.44, -1.0), (0.40, -1.0), (0.5, -0.55), (0.5, 0.15), (-0.47, 0.15)]
    hull = poly([(cx + f * px * L, wl + py * h) for px, py in pts])
    tx = cx - f * 0.03 * L
    tower = union(rrect(tx - L * 0.075, wl - h * 3.0, tx + L * 0.075, wl - h * 0.9, h * 0.3),
                  rect(tx - L * 0.01, wl - h * 4.4, tx + L * 0.01, wl - h * 2.9),
                  rect(tx + f * L * 0.075, wl - h * 1.9, tx + f * L * 0.15, wl - h * 0.95))
    gx = tx - f * L * 0.2
    gun = union(rect(gx - L * 0.02, wl - h * 1.6, gx + L * 0.02, wl - h * 0.95), line([(gx, wl - h * 1.5), (gx - f * L * 0.085, wl - h * 1.8)], 0.008))
    cv.shape(union(hull, tower, gun), col, bevel=0.012, gloss=0.3)
    cv.over('#ffffff', ell(cx, wl + 0.006, L * 0.53, 0.012, soft=3.0) * 0.6)


def gold_bar(cv, cx, base, w, col=K.GOLD):
    h = w * 0.38
    m = poly([(cx - w * 0.5, base), (cx - w * 0.38, base - h), (cx + w * 0.38, base - h), (cx + w * 0.5, base)])
    cv.shape(m, col, bevel=0.012, gloss=0.8, shadow=0.25, sh_off=(0.006, 0.01))
    cv.add('#fff6c0', rect(cx - w * 0.30, base - h * 0.86, cx + w * 0.16, base - h * 0.70, soft=1.2) * 0.45)


def galaxy(cv, cx, cy, r, tilt=25.0, squash=0.55, arms=2, twist=6.5):
    """Soft spiral galaxy glow."""
    a = math.radians(tilt)
    dx, dy = XN - cx, YN - cy
    u = (dx * math.cos(a) + dy * math.sin(a)) / r
    v = (-dx * math.sin(a) + dy * math.cos(a)) / (r * squash)
    rr = np.sqrt(u * u + v * v)
    th = np.arctan2(v, u)
    arm = np.cos(arms * th - twist * np.log(rr + 0.08)) * 0.5 + 0.5
    disc = np.exp(-(rr * 1.7) ** 2)
    cv.add('#a8c0ff', np.clip(arm ** 2 * disc * 1.0 + disc * 0.18, 0, 1))
    cv.add('#fff0c8', np.clip(np.exp(-(rr * 5.0) ** 2) * 1.3, 0, 1))


def wright_flyer(cv, cx, cy, k, wing='#f1e8cf', frame='#5a4632'):
    """1903-style canard pusher biplane heading LEFT, seen from the near side and slightly above. k = screen units per metre."""
    def P(f, s, u):                       # forward, span (positive = far side), up -> screen
        return (cx + k * (-1.0 * f + 0.42 * s), cy + k * (0.04 * f - 0.16 * s - u))

    def quad(f0, f1, s0, s1, u):
        return poly([P(f0, s0, u), P(f0, s1, u), P(f1, s1, u), P(f1, s0, u)])

    def segs(pairs, w):
        return lines([(P(*a), P(*b)) for a, b in pairs], w)

    sk = [((2.6, s, -0.75), (-0.9, s, -0.75)) for s in (-0.7, 0.7)] + [((0.9, s, -0.75), (0.9, s, 0.0)) for s in (-0.7, 0.7)] + \
         [((-0.6, s, -0.75), (-0.6, s, 0.0)) for s in (-0.7, 0.7)] + [((2.6, s, -0.75), (1.0, s, 0.0)) for s in (-0.7, 0.7)]
    thin(cv, segs(sk, 0.006), frame, sh=0.1, ol=0.35, ow=0.005)
    cv.shape(quad(1.0, -1.0, -6.15, 6.15, 0.0), darken(wing, 0.14), bevel=0.01, gloss=0.2, shadow=0.2)
    for s in (-1.7, 1.7):
        px, py = P(-1.5, s, 0.95)
        cv.add('#ffffff', ell(px, py, k * 0.5, k * 1.25, soft=1.5) * 0.2)
        thin(cv, line([(px - k * 0.12, py - k * 1.15), (px + k * 0.12, py + k * 1.15)], 0.007), frame, sh=0.0, ol=0.3, ow=0.004)
    ex, ey = P(0.0, 0.6, 0.3)
    cv.shape(ell(ex, ey, k * 0.5, k * 0.32), '#3a3a40', bevel=0.008, shadow=0.1)
    px, py = P(0.3, -0.6, 0.22)
    cv.shape(ell(px, py, k * 0.85, k * 0.24), '#2c2826', bevel=0.008, shadow=0.1)
    st = [((f, s, 0.0), (f, s, 1.9)) for f in (0.85, -0.85) for s in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0)]
    thin(cv, segs(st, 0.006), frame, sh=0.0, ol=0.35, ow=0.005)
    can = [((1.0, s, 0.0), (3.9, s, 0.55)) for s in (-0.8, 0.8)] + [((1.0, s, 1.9), (3.9, s, 1.25)) for s in (-0.8, 0.8)] + \
          [((3.6, s, 0.55), (3.6, s, 1.25)) for s in (-0.8, 0.8)]
    thin(cv, segs(can, 0.005), frame, sh=0.0, ol=0.35, ow=0.005)
    for u in (0.55, 1.25):
        cv.shape(quad(4.1, 3.2, -1.9, 1.9, u), wing, bevel=0.006, gloss=0.2, shadow=0.12)
    bm = [((-1.0, s, 1.9), (-3.4, s, 1.75)) for s in (-0.35, 0.35)] + [((-1.0, s, 0.0), (-3.4, s, 0.35)) for s in (-0.35, 0.35)]
    thin(cv, segs(bm, 0.005), frame, sh=0.0, ol=0.35, ow=0.005)
    for s in (0.35, -0.35):
        cv.shape(poly([P(-3.0, s, 0.3), P(-3.7, s, 0.3), P(-3.7, s, 1.85), P(-3.0, s, 1.85)]), wing, bevel=0.006, gloss=0.2, shadow=0.12)
    cv.shape(quad(1.0, -1.0, -6.15, 6.15, 1.9), wing, bevel=0.01, gloss=0.3, shadow=0.25)


# ============================================================== HT : Atomic-era World Wonders
def hz_zeppelin_works():
    cv = Canvas(4101)
    K.sky(cv, 'day', horizon=0.66, clouds=0.4)
    K.mountains(cv, 0.665, '#7b90ad', n=4, height=0.15)
    K.sea(cv, '#3f86b8', 0.66, waves=0.35)
    K.land(cv, '#5f8f4a', 0.82, haze_col=None)
    X.sailship(cv, 0.19, 0.80, 0.075)
    if WIDE:
        X.sailship(cv, -0.10, 0.775, 0.09)
        K.tree(cv, -0.19, 0.90, 0.2)
    hx0, hx1, top, base = 0.69, 1.32, 0.30, 0.875
    cv.shape(rect(hx0 - 0.04, top + 0.02, hx0 + 0.05, base), '#221f1c', bevel=0.006, gloss=0)       # dark hangar mouth
    airship(cv, 0.65, 0.57, 1.10)
    cv.shape(rect(hx0, top, hx1, base), '#8f775a', bevel=0.016)
    cv.shape(poly([(hx0 - 0.05, top + 0.014), (hx0 + 0.02, top - 0.085), (hx1 - 0.04, top - 0.085), (hx1 + 0.02, top + 0.014)]), '#5c646e', bevel=0.014)
    cv.mul(rects([(hx0 + 0.07 + 0.085 * i, top + 0.03, hx0 + 0.082 + 0.085 * i, base - 0.01) for i in range(7)]), 0.3)
    windows(cv, hx0 + 0.03, hx0 + 0.03 + 0.085 * 7, top + 0.05, top + 0.13, 7, 1, col='#f6e3a0', wf=0.5, hf=0.7)
    cv.shape(rect(hx0 - 0.014, top + 0.02, hx0 + 0.02, base), '#6a563f', bevel=0.006, shadow=0.2)    # door jamb
    cv.shape(poly([(hx0 - 0.014, top + 0.03), (hx0 - 0.075, top + 0.075), (hx0 - 0.075, base + 0.02), (hx0 - 0.014, base)]), '#a58a68', bevel=0.008, shadow=0.25)   # open door leaf
    return fin(cv, 'gold', 'gold')


def hz_cradle_of_naval_aviation():
    cv = Canvas(4102)
    K.sky(cv, 'noon', horizon=0.70, sun=(0.905, 0.60, 0.05, '#fff1b0'), clouds=0.45)
    K.sea(cv, '#1f6a8f', 0.70, waves=0.5)
    deck, wl = 0.61, 0.85
    x0, x1 = -0.16, 0.80                      # stern .. bow
    hull = poly([(x0, deck + 0.10), (x1 - 0.02, deck + 0.10), (x1 + 0.035, deck + 0.085), (x1 - 0.05, wl + 0.02), (x0 + 0.03, wl + 0.02)])
    cv.shape(hull, '#6d7883', bevel=0.016)
    cv.flat(band(wl - 0.035, wl + 0.03) * hull, '#7a2f28', 0.85)
    cv.mul(lines([((x0 + 0.03 + 0.12 * i, deck + 0.14), (x0 + 0.06 + 0.12 * i, deck + 0.14)) for i in range(8)], 0.012) * hull, 0.5)   # portholes
    posts = lines([((x0 + 0.05 + 0.075 * i, deck + 0.02), (x0 + 0.05 + 0.075 * i, deck + 0.105)) for i in range(13)], 0.010)
    diag = lines([((x0 + 0.05 + 0.075 * i, deck + 0.105), (x0 + 0.125 + 0.075 * i, deck + 0.02)) for i in range(12)], 0.005)
    thin(cv, union(posts, diag), '#55606b', sh=0.1)
    cv.shape(poly([(x0 - 0.02, deck), (x1 + 0.045, deck), (x1 + 0.055, deck + 0.03), (x0 - 0.02, deck + 0.03)]), '#c9a878', bevel=0.008)
    cv.shape(rect(0.10, deck - 0.12, 0.15, deck + 0.005), '#59636e', bevel=0.012)                      # funnel aft of the plane's run
    K.puff(cv, 0.11, deck - 0.15, 0.05, n=4, col='#d9d6d0', drift=(-0.045, -0.02), a=0.6)
    cv.over('#ffffff', ell(x1 - 0.01, wl + 0.014, 0.13, 0.024, soft=4.0) * 0.85)
    cv.over('#ffffff', ell(0.25, wl + 0.024, 0.55, 0.012, soft=3.0) * 0.5)
    biplane_f(cv, 0.63, 0.36, 0.46, ang=13)
    return fin(cv, 'gold', 'gold')


def hz_keroman_submarine_base():
    cv = Canvas(4103)
    K.sky(cv, 'storm', horizon=0.72, clouds=0.55)
    K.hills(cv, 0.70, '#4a5a58', 0.02)
    K.sea(cv, '#3f6470', 0.74, waves=0.4)
    x0, x1, top, wl = -0.03, 1.03, 0.34, 0.775
    bx = [0.17, 0.39, 0.61, 0.83]
    bays = rects([(b - 0.078, 0.48, b + 0.078, wl + 0.02) for b in bx])
    body = rect(x0, top, x1, wl)
    cv.flat(bays * band(0, wl), '#0d1217', 1.0)
    cv.flat(bays * band(wl - 0.03, wl + 0.02), '#16303a', 0.9)
    for b in bx:
        cv.glow(ell(b + 0.02, 0.535, 0.012), '#ffc870', 0.03, 0.55)
    wallm = sub(body, bays)
    cv.shape(wallm, CONC, bevel=0.02)
    cv.mul(noise(cv.rng, 10, 3) * wallm, 0.22)
    cv.shape(rect(x0 - 0.025, top - 0.075, x1 + 0.025, top + 0.02), darken(CONC, 0.14), bevel=0.016)
    cv.shape(rects([(x0 + 0.01 + 0.089 * i, top - 0.115, x0 + 0.062 + 0.089 * i, top - 0.07) for i in range(12)]), darken(CONC, 0.05), bevel=0.008, shadow=0.15)
    if WIDE:
        cv.shape(rect(XMIN - 0.1, 0.43, -0.085, wl), darken(CONC, 0.08), bevel=0.02)                     # neighbouring bunker
        cv.shape(rect(XMIN - 0.1, 0.39, -0.07, 0.45), darken(CONC, 0.2), bevel=0.014)
        cv.shape(rect(1.03, 0.70, XMAX + 0.1, wl + 0.01), '#6a665e', bevel=0.012)                         # mole with a harbour crane
        thin(cv, union(lattice(1.14, 0.70, 0.26, wb=0.3, wt=0.12, n=3), line([(1.14, 0.45), (1.04, 0.40)], 0.012), line([(1.14, 0.45), (1.19, 0.48)], 0.012)), '#4a5058', sh=0.2)
    # U-boat nosing out of the second bay towards the viewer
    sm = union(poly([(0.47, 0.735), (0.25, 0.83), (0.10, 0.905), (0.125, 0.945), (0.31, 0.918), (0.50, 0.80)], soft=1.0),
               rrect(0.285, 0.69, 0.375, 0.845, 0.012), rect(0.326, 0.63, 0.336, 0.70))
    cv.over('#ffffff', blur(line([(0.10, 0.95), (0.31, 0.926), (0.50, 0.812)], 0.02), 0.006) * 0.85)
    cv.shape(sm, '#7d8a94', bevel=0.012, gloss=0.4)
    cv.mul(bays * band(0, wl) * sm, 0.45)
    return fin(cv, 'gold', 'gold')


def _hydrophone(cv, x, y, s):
    thin(cv, lines([((x, y - s * 0.55), (x - s * 0.32, y)), ((x, y - s * 0.55), (x + s * 0.32, y)), ((x, y - s * 0.55), (x, y))], 0.008), '#8f9aa6', sh=0.1)
    cv.glow(ell(x, y - s * 0.62, s * 0.2), '#7fe6ff', 0.03, 0.5)
    cv.shape(ell(x, y - s * 0.62, s * 0.24), '#c9d2dc', bevel=s * 0.14, depth=1.4, gloss=0.8)
    cv.shape(ell(x, y - s * 0.62, s * 0.08), '#7fe6ff', bevel=0.004, gloss=0.8, shadow=0, outline=0.3, ow=0.004)


def hz_sosus_network():
    cv = Canvas(4104)
    cv.fill(vgrad('#1870b0', '#030f2a', 0.0, 0.9))
    K.rays(cv, 0.42, -0.25, col='#9fe0ff', n=9, strength=0.16, length=1.25)
    cv.add('#2f8fd0', np.clip((noise(cv.rng, 4, 3) - 0.5) * 2, 0, 1) * 0.18)
    cv.shape(sub_mask(0.58, 0.31, 0.56), '#081830', bevel=0.02, gloss=0.3, shadow=0.0, outline=0.5)
    for i, r in enumerate((0.14, 0.25, 0.36, 0.47)):
        m = arc(0.5, 0.80, r, r * 0.88, 198, 342, 0.013)
        cv.glow(m, '#7fe6ff', 0.012, 0.5)
        cv.over('#c8f6ff', m * (0.9 - i * 0.16))
    K.hills(cv, 0.85, '#1d3d60', 0.025)
    K.hills(cv, 0.93, '#122a45', 0.02)
    cable = line([(XMIN - 0.05, 0.905), (0.0, 0.89), (0.24, 0.88), (0.5, 0.87), (0.76, 0.88), (1.0, 0.895), (XMAX + 0.05, 0.905)], 0.014)
    cv.shape(cable, '#e0a030', bevel=0.004, shadow=0.2, outline=0.5, ow=0.006)
    pods = [(0.24, 0.88), (0.5, 0.87), (0.76, 0.88)] + ([(-0.13, 0.90), (1.13, 0.90)] if WIDE else [])
    for x, y in pods:
        _hydrophone(cv, x, y, 0.15)
    return fin(cv, 'gold', 'gold')


def hz_bletchley_park():
    cv = Canvas(4105)
    K.sky(cv, 'day', ground='#4f8a45', horizon=0.61, clouds=0.5)
    for x, s in [(0.03, 0.30), (0.78, 0.26), (0.97, 0.34)] + ([(-0.16, 0.3), (1.16, 0.28)] if WIDE else []):
        K.tree(cv, x, 0.63, s, leaf='#2f6a3a')
    # wooden hut
    cv.shape(rect(0.70, 0.50, 0.955, 0.625), '#b3b596', bevel=0.012)
    cv.shape(poly([(0.68, 0.508), (0.72, 0.44), (0.935, 0.44), (0.975, 0.508)]), '#474c46', bevel=0.012)
    windows(cv, 0.71, 0.945, 0.535, 0.59, 4, 1, col='#27303f', wf=0.5, hf=0.9)
    # mansion
    brick, trim = '#a5523c', '#f0e2c6'
    cv.shape(rect(0.12, 0.40, 0.66, 0.625), brick, bevel=0.014)
    cv.shape(poly([(0.105, 0.408), (0.15, 0.345), (0.63, 0.345), (0.675, 0.408)]), '#595e69', bevel=0.012)
    cv.shape(rects([(0.165, 0.295, 0.19, 0.36), (0.50, 0.295, 0.525, 0.36)]), brick, bevel=0.006, shadow=0.15)
    for gx, gw, ga in ((0.25, 0.17, 0.295), (0.43, 0.14, 0.305)):
        cv.shape(poly([(gx - gw / 2 - 0.012, 0.425), (gx, ga - 0.02), (gx + gw / 2 + 0.012, 0.425)]), trim, bevel=0.008, shadow=0.2)
        cv.shape(poly([(gx - gw / 2 + 0.008, 0.425), (gx, ga + 0.012), (gx + gw / 2 - 0.008, 0.425)]), brick, bevel=0.008, shadow=0, outline=0.25)
        cv.flat(ell(gx, 0.385, 0.014), trim, 0.95)
    cv.shape(rect(0.545, 0.335, 0.635, 0.625), trim, bevel=0.012)
    K.dome(cv, 0.59, 0.34, 0.055, 0.065, '#5fae96', gloss=0.5)
    windows(cv, 0.135, 0.535, 0.445, 0.60, 6, 2, col=trim, wf=0.5, hf=0.62, a=0.95)
    windows(cv, 0.135, 0.535, 0.445, 0.60, 6, 2, col='#2c3444', wf=0.26, hf=0.4, a=0.9)
    windows(cv, 0.56, 0.62, 0.40, 0.60, 1, 3, col='#2c3444', wf=0.5, hf=0.5, a=0.9)
    cv.shape(union(rect(0.31, 0.545, 0.37, 0.625), ell(0.34, 0.545, 0.03)), trim, bevel=0.006, shadow=0.1)
    cv.flat(union(rect(0.325, 0.56, 0.355, 0.625), ell(0.34, 0.56, 0.015)), '#3b2a25', 0.95)
    # the code-breaking machine: cabinet with three banks of rotor drums
    mx0, mx1, my0, my1 = 0.15, 0.85, 0.665, 0.935
    cv.shape(rrect(mx0, my0, mx1, my1, 0.022), '#4a3a30', bevel=0.02, gloss=0.35, shadow=0.45)
    cv.shape(rrect(mx0 + 0.022, my0 + 0.022, mx1 - 0.022, my1 - 0.03, 0.01), '#1f1a19', bevel=0.012, depth=-0.8, shadow=0, gloss=0)
    for j, c in enumerate(('#d9483a', '#e8b93a', '#46a05e')):
        y = my0 + 0.068 + j * 0.072
        dm = ells([(mx0 + 0.07 + i * 0.08, y, 0.029, 0.029) for i in range(8)])
        cv.shape(dm, c, bevel=0.014, gloss=0.7, shadow=0.3, sh_off=(0.004, 0.008), sh_blur=0.006, outline=0.5, ow=0.006)
        cv.flat(ells([(mx0 + 0.07 + i * 0.08, y, 0.009, 0.009) for i in range(8)]), '#f6ecd0', 0.9)
    return fin(cv, 'gold', 'gold')


def hz_kitty_hawk():
    cv = Canvas(4106)
    sky2(cv, '#2a66b8', '#d6e6f2', '#ffffff', horizon=0.78, clouds=0.3)
    streaks(cv, '#ffffff', 0.5, ymax=0.66)
    cv.shape(poly([(0.50, 0.80), (0.74, 0.665), (0.90, 0.64), (1.08, 0.70), (1.30, 0.80)], soft=3.0), '#e6d6a4', bevel=0.05, depth=0.8, gloss=0.05, shadow=0, outline=0.15)
    K.hills(cv, 0.775, '#ead9a6', 0.03)
    K.hills(cv, 0.88, '#d9c58d', 0.025)
    gr = [(XMIN + (XMAX - XMIN) * cv.rng.random(), 0.80 + 0.17 * cv.rng.random()) for _ in range(int(16 * (XMAX - XMIN)))]
    tuft = lines([((x, y), (x + dx, y - 0.035)) for x, y in gr for dx in (-0.012, 0.0, 0.014)], 0.005)
    cv.over('#8a9a52', tuft * 0.8)
    cv.mul(ell(0.55, 0.845, 0.30, 0.022, soft=6.0), 0.3)                       # shadow on the sand
    cv.shape(line([(0.42, 0.905), (1.10, 0.885)], 0.012), '#6a4a2c', bevel=0.004, shadow=0.25, outline=0.4, ow=0.005)
    wright_flyer(cv, 0.53, 0.545, 0.088)
    return fin(cv, 'gold', 'gold')


def hz_mount_wilson():
    cv = Canvas(4107)
    K.sky(cv, 'night', horizon=0.95, clouds=0.12)
    K.stars(cv, 70, region=lambda x, y: y < 0.7)
    galaxy(cv, 0.70, 0.25, 0.23, tilt=-28)
    K.hills(cv, 0.80, '#16283a', 0.04)
    cv.shape(poly([(XMIN - 0.05, 1.02), (-0.12, 0.90), (0.10, 0.77), (0.24, 0.72), (0.66, 0.72), (0.82, 0.79), (1.10, 0.92), (XMAX + 0.05, 1.02)], soft=1.5),
             '#22382f', bevel=0.03, depth=1.0, gloss=0.05)
    pine = '#1f5a3c'
    for x, b, s in [(0.12, 0.80, 0.26), (0.76, 0.80, 0.22)] + ([(-0.14, 0.94, 0.3), (1.12, 0.96, 0.3)] if WIDE else []):
        K.tree(cv, x, b, s, 'pine', leaf=pine)
    cx, base, rw = 0.44, 0.73, 0.19
    cv.shape(rect(cx - rw, base - 0.15, cx + rw, base), '#dfe5ea', bevel=0.016)
    K.dome(cv, cx, base - 0.145, rw + 0.006, 0.205, '#f2f5f8', finial=None, gloss=0.5)
    dm = ell(cx, base - 0.145, rw + 0.006, 0.205) * band(-1, base - 0.142)
    slit = rect(cx + 0.03, base - 0.40, cx + 0.105, base - 0.145)
    cv.shape(slit * dm, '#0c1220', bevel=0.008, depth=-1.0, shadow=0, gloss=0, outline=0.4)
    cv.over('#8fa0b8', line([(cx + 0.05, base - 0.185), (cx + 0.088, base - 0.32)], 0.016) * slit * dm * 0.85)
    cv.flat(rect(cx - rw, base - 0.158, cx + rw, base - 0.136), '#a4aeba', 0.9)
    cv.shape(rect(cx - 0.11, base - 0.085, cx - 0.06, base), '#3a4352', bevel=0.004, shadow=0, gloss=0, outline=0)
    cv.glow(rect(cx - 0.02, base - 0.10, cx + 0.03, base - 0.06), '#ffd98a', 0.02, 0.5)
    cv.flat(rect(cx - 0.02, base - 0.10, cx + 0.03, base - 0.06), '#ffe9a8', 0.95)
    for x, b, s in ((0.88, 0.90, 0.34), (0.05, 0.94, 0.30), (0.70, 0.94, 0.24)):
        K.tree(cv, x, b, s, 'pine', leaf=pine)
    return fin(cv, 'gold', 'gold')


def hz_bretton_woods():
    cv = Canvas(4108)
    K.sky(cv, 'day', horizon=0.62, clouds=0.4)
    K.mountains(cv, 0.64, '#71869c', n=3, height=0.30)
    K.hills(cv, 0.615, '#3f6f4a', 0.03)
    K.land(cv, '#62a052', 0.69, haze_col=None)
    white, red = '#f4f1ea', '#c2402f'
    x0, x1, base = 0.10, 0.90, 0.71
    cv.shape(rect(x0, 0.52, x1, base), white, bevel=0.012)
    cv.shape(poly([(x0 - 0.015, 0.525), (x0 + 0.03, 0.455), (x1 - 0.03, 0.455), (x1 + 0.015, 0.525)]), red, bevel=0.014)
    windows(cv, x0 + 0.015, x1 - 0.015, 0.54, 0.655, 14, 2, col='#3d4d68', wf=0.42, hf=0.55)
    cv.flat(rect(x0, 0.662, x1, base), '#8794a6', 0.9)
    cv.over(white, lines([((x0 + 0.02 + 0.04 * i, 0.662), (x0 + 0.02 + 0.04 * i, base)) for i in range(20)], 0.008) * 0.95)
    cv.flat(rect(x0, 0.655, x1, 0.668), white, 1.0)
    for tx in (0.33, 0.67):
        cv.shape(rect(tx - 0.052, 0.40, tx + 0.052, base), white, bevel=0.014)
        cv.shape(poly([(tx - 0.068, 0.405), (tx - 0.03, 0.315), (tx + 0.03, 0.315), (tx + 0.068, 0.405)]), red, bevel=0.014)
        windows(cv, tx - 0.04, tx + 0.04, 0.43, 0.65, 2, 4, col='#3d4d68', wf=0.45, hf=0.5)
        cv.shape(rect(tx - 0.004, 0.24, tx + 0.004, 0.32), '#4a4a4a', bevel=0, shadow=0, outline=0)
        cv.shape(poly([(tx + 0.004, 0.24), (tx + 0.06, 0.256), (tx + 0.004, 0.275)]), '#2f5fb0' if tx < 0.5 else '#e0a030', bevel=0.004, shadow=0)
    if WIDE:
        for x, b, s in ((-0.17, 0.76, 0.34), (-0.05, 0.73, 0.26), (1.06, 0.73, 0.28), (1.18, 0.77, 0.36)):
            K.tree(cv, x, b, s, 'pine')
    for (gx, gy) in ((0.22, 0.935), (0.35, 0.935), (0.48, 0.935), (0.285, 0.885), (0.415, 0.885), (0.35, 0.835)):
        gold_bar(cv, gx, gy, 0.125)
    X.scales(cv, 0.76, 0.80, 0.27)
    return fin(cv, 'gold', 'gold')


def _reactor(cv, x, base, h, w, col='#aab4be'):
    body = rrect(x - w / 2, base - h, x + w / 2, base + w, w * 0.5) * band(-1, base)
    cv.shape(rect(x - 0.012, base - h - 0.035, x + 0.012, base - h + 0.02), darken(col, 0.3), bevel=0.006, shadow=0.1)
    cv.shape(body, col, bevel=w * 0.42, depth=1.5, gloss=0.6)
    cv.shape(rects([(x - w * 0.58, base - h * k - 0.011, x + w * 0.58, base - h * k + 0.011) for k in (0.24, 0.5, 0.76)]), darken(col, 0.32), bevel=0.006, shadow=0.12)
    cv.shape(rect(x - w * 0.64, base - 0.045, x + w * 0.64, base), K.SLATE, bevel=0.008, shadow=0.1)


def hz_haber_bosch_works():
    cv = Canvas(4109)
    K.sky(cv, 'smog', horizon=0.80, clouds=0.5)
    # works behind: long hall with saw-tooth roof and a chimney
    cv.shape(rect(XMIN - 0.05, 0.66, XMAX + 0.05, 0.82), '#7a6658', bevel=0.01, shadow=0, outline=0.3)
    nseg = int((XMAX - XMIN) / 0.11) + 2
    cv.shape(union(*[poly([(XMIN + 0.11 * i, 0.665), (XMIN + 0.11 * i, 0.60), (XMIN + 0.11 * (i + 1), 0.665)]) for i in range(nseg)]), '#5a5450', bevel=0.008, shadow=0, outline=0.3)
    K.puff(cv, 0.155, 0.33, 0.07, n=5, col='#e9e2d6', drift=(0.055, -0.03), a=0.7)
    cv.shape(poly([(0.115, 0.82), (0.128, 0.37), (0.172, 0.37), (0.185, 0.82)]), '#8a5644', bevel=0.014)
    cv.shape(rect(0.122, 0.36, 0.178, 0.385), '#4a4038', bevel=0.006, shadow=0)
    # pipe rack
    pipe = '#c8763c'
    cv.shape(lines([((XMIN - 0.05, 0.545), (XMAX + 0.05, 0.545)), ((XMIN - 0.05, 0.59), (XMAX + 0.05, 0.59))], 0.018), darken(pipe, 0.25), bevel=0.006, shadow=0.15)
    thin(cv, lines([((XMIN + 0.21 * i, 0.535), (XMIN + 0.21 * i, 0.80)) for i in range(9)], 0.008), '#4a4a50', sh=0.1)
    base = 0.80
    cols = ((0.33, 0.43, 0.115), (0.53, 0.60, 0.125), (0.73, 0.50, 0.115))
    for x, h, w in cols:
        _reactor(cv, x, base, h, w)
    pp = union(line([(0.33, 0.345), (0.33, 0.295), (0.43, 0.295), (0.43, 0.44), (0.47, 0.44)], 0.02),
               line([(0.53, 0.175), (0.53, 0.135), (0.635, 0.135), (0.635, 0.47), (0.675, 0.47)], 0.02),
               line([(0.73, 0.275), (0.73, 0.225), (0.85, 0.225), (0.85, 0.80)], 0.02))
    cv.shape(pp, pipe, bevel=0.008, gloss=0.5, shadow=0.2)
    cv.shape(ells([(0.43, 0.37, 0.022, 0.022), (0.635, 0.30, 0.022, 0.022), (0.85, 0.50, 0.022, 0.022)]), '#d8362c', bevel=0.008, gloss=0.6, shadow=0.1)   # valve wheels
    # wheat field in front
    K.land(cv, '#6fa83c', 0.82, haze_col=None)
    xs = [(randx(cv.rng), 0.835 + 0.16 * cv.rng.random()) for _ in range(int(70 * (XMAX - XMIN)))]
    cv.over('#b4d85e', lines([((x, y), (x + 0.004, y - 0.032)) for x, y in xs], 0.004) * 0.7)
    for x in [0.17, 0.83] + ([-0.12, 1.12] if WIDE else []):
        X.wheat(cv, x, 1.0, 0.33, col='#e2d268')
    return fin(cv, 'gold', 'gold')


def _speck(x, y, s, a=0.0):
    """Tiny aircraft silhouette (plan view) heading along angle a (degrees clockwise from +x)."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    return union(lines([(P(-s, 0), P(s, 0))], s * 0.42), lines([(P(0.1 * s, -s), P(0.1 * s, s))], s * 0.5), lines([(P(-0.9 * s, -0.4 * s), P(-0.9 * s, 0.4 * s))], s * 0.3))


def hz_chain_home():
    cv = Canvas(4110)
    K.sky(cv, 'dusk', horizon=0.74, clouds=0.3)
    K.sea(cv, '#3a4f8a', 0.74, waves=0.4)
    cliff = poly([(XMAX + 0.05, 0.63), (0.58, 0.63), (0.43, 0.67), (0.37, 0.79), (0.41, 0.90), (0.33, 1.02), (XMAX + 0.05, 1.02)])
    cv.shape(cliff, '#ebe5d4', bevel=0.03)
    cv.mul(noise(cv.rng, 9, 3) * cliff, 0.2)
    cv.shape(poly([(XMAX + 0.05, 0.61), (0.58, 0.61), (0.42, 0.665), (0.45, 0.70), (0.60, 0.665), (XMAX + 0.05, 0.665)]), '#5f8a4a', bevel=0.014, shadow=0.1)
    cv.over('#ffffff', ell(0.36, 0.985, 0.10, 0.02, soft=4.0) * 0.7)
    for i, r in enumerate((0.17, 0.27, 0.37, 0.47, 0.57)):
        m = arc(0.57, 0.34, r, r, 150, 222, 0.012)
        cv.glow(m, '#ffe9a0', 0.012, 0.45)
        cv.over('#fff3c8', m * (0.85 - 0.13 * i))
    masts = [(0.57, 0.645, 0.50), (0.735, 0.64, 0.43), (0.875, 0.635, 0.37)] + ([(1.0, 0.63, 0.32), (1.11, 0.63, 0.28)] if WIDE else [])
    for x, b, h in reversed(masts):
        m = union(lattice(x, b, h, wb=0.20, wt=0.05, n=6, lw=0.011),
                  rects([(x - h * 0.13, b - h * k - 0.006, x + h * 0.13, b - h * k + 0.006) for k in (0.42, 0.68, 0.93)]))
        thin(cv, m, '#b9c1cc', sh=0.2)
        cv.glow(ell(x, b - h, 0.012), '#ff5a4a', 0.02, 0.8)
    cv.shape(rect(0.625, 0.585, 0.705, 0.645), '#8a5a44', bevel=0.008)
    cv.shape(poly([(0.615, 0.59), (0.665, 0.55), (0.715, 0.59)]), '#4a4038', bevel=0.008, shadow=0.1)
    cv.flat(rect(0.65, 0.602, 0.68, 0.625), '#ffe9a0', 0.95)
    sp = [(0.13, 0.42, 0.024, 20), (0.215, 0.365, 0.02, 20), (0.235, 0.47, 0.018, 20)] + ([(-0.08, 0.36, 0.02, 20), (-0.16, 0.44, 0.018, 20)] if WIDE else [])
    for x, y, s, a in sp:
        cv.shape(_speck(x, y, s, a), '#1c1830', bevel=0, shadow=0, outline=0)
    return fin(cv, 'gold', 'gold')


def hz_arecibo():
    cv = Canvas(4111)
    K.sky(cv, 'jungle', horizon=0.42, clouds=0.4)
    K.hills(cv, 0.36, '#4f9a5a', 0.05, seed_scale=4)
    K.hills(cv, 0.44, '#2f7a40', 0.04, seed_scale=5)
    K.land(cv, '#2a6f3a', 0.52, haze_col=None, rough=0.5)
    cv.mul(np.clip((noise(cv.rng, 16, 2) - 0.45) * 3, 0, 1) * (YN > 0.47), 0.25)
    dcx, dcy, rx, ry = 0.5, 0.715, 0.37, 0.16
    cv.shape(ell(dcx, dcy, rx + 0.022, ry + 0.014), '#7f8a84', bevel=0.012, shadow=0.3)
    dish = ell(dcx, dcy, rx, ry)
    cv.shape(dish, vgrad('#9fabae', '#eef2f2', dcy - ry, dcy + ry), bevel=0.06, depth=-1.0, gloss=0.1, shadow=0, outline=0.3, grad=0)
    grid = union(arc(dcx, dcy + ry * 0.08, rx * 0.3, ry * 0.3, 0, 360, 0.004), arc(dcx, dcy + ry * 0.05, rx * 0.55, ry * 0.55, 0, 360, 0.004),
                 arc(dcx, dcy + ry * 0.02, rx * 0.8, ry * 0.8, 0, 360, 0.004),
                 lines([((dcx, dcy + 0.012), (dcx + rx * math.cos(a), dcy + ry * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.004))
    cv.mul(grid * dish, 0.2)
    cv.mul(ell(dcx + 0.035, dcy + 0.03, 0.09, 0.03, soft=4.0) * dish, 0.3)
    tw = [(0.655, 0.56, 0.29), (0.115, 0.73, 0.29), (0.755, 0.85, 0.31)]
    pl = [(0.605, 0.415), (0.375, 0.45), (0.53, 0.50)]                       # platform corners nearest each tower
    def tower_(x, b, h):
        cv.shape(poly([(x - 0.024, b), (x - 0.012, b - h), (x + 0.012, b - h), (x + 0.024, b)]), '#dcd8cb', bevel=0.012, gloss=0.3)
    tower_(*tw[0])
    stay = [((0.655, 0.27), (0.84, 0.50)), ((0.115, 0.44), (0.0, 0.64)), ((0.755, 0.54), (0.95, 0.80))]
    cab = [((x, b - h + 0.004), p) for (x, b, h), p in zip(tw, pl)] + [((x, b - h + 0.03), (p[0], p[1] + 0.012)) for (x, b, h), p in zip(tw, pl)]
    thin(cv, lines(cab + stay, 0.006), '#2a3038', sh=0.1, ol=0.3, ow=0.004)
    thin(cv, arc(0.50, 0.455, 0.10, 0.10, 15, 165, 0.016), '#8a949e', sh=0.15)
    cv.shape(poly(pl), '#aab4be', bevel=0.01, gloss=0.4)
    cv.shape(ell(0.557, 0.553, 0.046, 0.04), '#f4f6f6', bevel=0.02, gloss=0.6)
    thin(cv, line([(0.445, 0.54), (0.438, 0.62)], 0.008), '#8a949e', sh=0.1)
    tower_(*tw[1])
    tower_(*tw[2])
    for x, b, s in [(0.93, 1.0, 0.30)] + ([(-0.15, 1.0, 0.36), (1.17, 0.98, 0.34)] if WIDE else []):
        K.tree(cv, x, b, s, 'palm')
    return fin(cv, 'gold', 'gold')


def saturn_v(cv, cx, base, h):
    w = h * 0.125
    def seg(a, b, w0, w1):
        return poly([(cx - w0 / 2, base - h * a), (cx + w0 / 2, base - h * a), (cx + w1 / 2, base - h * b), (cx - w1 / 2, base - h * b)], soft=0.5)
    body = union(seg(0.0, 0.615, w, w), seg(0.61, 0.66, w, w * 0.66), seg(0.655, 0.80, w * 0.66, w * 0.66), seg(0.795, 0.855, w * 0.66, w * 0.40),
                 seg(0.85, 0.895, w * 0.40, w * 0.40), seg(0.89, 0.935, w * 0.40, w * 0.07))
    fins = union(poly([(cx - w * 0.5, base - h * 0.085), (cx - w * 0.95, base), (cx - w * 0.5, base)]),
                 poly([(cx + w * 0.5, base - h * 0.085), (cx + w * 0.95, base), (cx + w * 0.5, base)]))
    cv.shape(fins, '#c9ced4', bevel=0.006, shadow=0.15)
    cv.shape(rect(cx - 0.004, base - h, cx + 0.004, base - h * 0.93), '#d8dce0', bevel=0.002, shadow=0, outline=0.4, ow=0.004)
    cv.shape(body, '#f4f4f1', bevel=w * 0.36, depth=1.5, gloss=0.6)
    blk = union(band(base - h * 0.14, base - h * 0.02) * rect(cx - w * 0.2, 0, cx + w * 0.2, 1), band(base - h * 0.405, base - h * 0.375),
                band(base - h * 0.62, base - h * 0.60), band(base - h * 0.80, base - h * 0.785),
                band(base - h * 0.30, base - h * 0.215) * rect(cx - w * 0.5, 0, cx - w * 0.1, 1))
    cv.flat(blk * body, '#1b1b20', 0.88)


def hz_vehicle_assembly_building():
    cv = Canvas(4112)
    K.sky(cv, 'dawn', horizon=0.86, sun=(0.10, 0.82, 0.05, '#ffe2a8'), clouds=0.4)
    K.planet(cv, 0.375, 0.145, 0.062, 'moon')
    K.land(cv, '#465244', 0.86, haze_col='#f7b68a', haze=0.5)
    # crawlerway leading off towards the distant pad
    cv.shape(poly([(XMIN - 0.05, 0.905), (0.62, 0.885), (0.62, 0.935), (XMIN - 0.05, 0.99)]), '#b9a98c', bevel=0.006, shadow=0.1, outline=0.25)
    px = -0.12 if WIDE else 0.105
    thin(cv, union(lattice(px, 0.865, 0.11, wb=0.22, wt=0.16, n=3, lw=0.006), line([(px + 0.03, 0.865), (px + 0.03, 0.74)], 0.004)), '#8a6a6a', sh=0.0, ol=0.3, ow=0.004)
    cv.shape(poly([(px - 0.05, 0.872), (px - 0.03, 0.85), (px + 0.06, 0.85), (px + 0.08, 0.872)]), '#8f8a80', bevel=0.004, shadow=0)
    # the colossal assembly hall with its tall high-bay doors
    x0, xm, x1, top, base = 0.50, 0.745, 0.955, 0.17, 0.865
    cv.shape(rect(x1 - 0.01, 0.70, 1.10, base - 0.012), '#c4cad2', bevel=0.01)
    side = poly([(xm, top), (x1, top + 0.045), (x1, base - 0.015), (xm, base)])
    cv.shape(side, '#aeb6c0', bevel=0.012)
    cv.mul(lines([((xm + 0.035 * i, top), (xm + 0.035 * i, base)) for i in range(1, 6)], 0.004) * side, 0.15)
    front = rect(x0, top, xm, base)
    cv.shape(front, '#eef0f2', bevel=0.014)
    cv.mul(lines([((x0, top + 0.07 * i), (xm, top + 0.07 * i)) for i in range(1, 10)], 0.003) * front, 0.10)
    doors = rects([(0.535, 0.30, 0.595, base), (0.65, 0.30, 0.71, base), (0.515, 0.60, 0.615, base), (0.63, 0.60, 0.73, base)])
    cv.shape(doors, '#39424f', bevel=0.008, depth=-0.9, shadow=0, gloss=0, outline=0.35)
    cv.add('#ffd98a', rects([(0.52, 0.72, 0.61, base)], soft=3.0) * 0.4)
    cv.shape(rect(x0 - 0.008, top - 0.012, xm + 0.008, top + 0.012), '#c9d0d8', bevel=0.006, shadow=0.1)
    # crawler-transporter, mobile launcher, umbilical tower and the Moon rocket
    cx = 0.27
    cv.shape(rects([(cx - 0.135, 0.875, cx - 0.045, 0.918), (cx + 0.045, 0.875, cx + 0.135, 0.918)]), '#2f343c', bevel=0.008, gloss=0.2)
    cv.shape(rect(cx - 0.15, 0.845, cx + 0.15, 0.885), '#6f7782', bevel=0.01)
    cv.shape(rect(cx - 0.13, 0.80, cx + 0.14, 0.85), '#aab0b8', bevel=0.01)
    lx, lh = cx + 0.088, 0.50
    m = lattice(lx, 0.80, lh, wb=0.14, wt=0.12, n=8, lw=0.011)
    arms = rects([(cx + 0.02, 0.80 - lh * k - 0.007, lx, 0.80 - lh * k + 0.007) for k in (0.25, 0.45, 0.63, 0.80)])
    ty = 0.80 - lh
    crane = union(rect(lx - 0.065, ty - 0.016, lx + 0.065, ty), rect(lx - 0.005, ty - 0.05, lx + 0.005, ty),
                  line([(lx, ty - 0.05), (lx - 0.065, ty - 0.012)], 0.005), line([(lx, ty - 0.05), (lx + 0.065, ty - 0.012)], 0.005))
    thin(cv, union(m, arms, crane), '#cf4630', sh=0.2)
    saturn_v(cv, cx, 0.80, 0.465)
    if WIDE:
        K.tree(cv, 1.18, 0.93, 0.16)
        K.tree(cv, -0.21, 0.95, 0.14)
    return fin(cv, 'gold', 'gold')


def hz_homebrew_computer_club():
    cv = Canvas(4113)
    K.interior(cv, '#33271f', '#8a6a4a', cx=0.66, cy=0.30)
    # pegboard wall and hanging lamp
    dots = ells([(XMIN + 0.07 * i + 0.02, 0.06 + 0.07 * j, 0.006, 0.006) for i in range(int((XMAX - XMIN) / 0.07) + 1) for j in range(9)])
    cv.mul(dots, 0.35)
    cv.add('#ffd98a', blur(poly([(0.70, 0.13), (0.38, 0.72), (1.02, 0.72)]), 0.03) * 0.22)
    thin(cv, line([(0.70, -0.02), (0.70, 0.09)], 0.006), '#2a2420', sh=0)
    cv.shape(poly([(0.64, 0.155), (0.675, 0.085), (0.725, 0.085), (0.76, 0.155)]), '#3f6a5a', bevel=0.012, gloss=0.4)
    cv.glow(ell(0.70, 0.16, 0.03, 0.012), '#fff0b0', 0.03, 0.9)
    # bench
    cv.shape(rect(XMIN - 0.1, 0.70, XMAX + 0.1, 1.06), '#9a6a3c', bevel=0.012, shadow=0.3)
    g = ndi.gaussian_filter(noise(cv.rng, 30, 2), (0.6 * U / 384.0, 14.0 * U / 384.0))
    cv.mul(np.clip((g - 0.45) * 5, 0, 1) * band(0.71, 1.0), 0.16)
    # monitor
    cv.shape(rrect(0.10, 0.335, 0.47, 0.70, 0.03), '#d9cdb2', bevel=0.022, gloss=0.3)
    scr = rrect(0.14, 0.375, 0.43, 0.615, 0.035)
    cv.shape(scr, '#0b2216', bevel=0.014, depth=-1.0, shadow=0, gloss=0, outline=0.5)
    bars = rects([(0.17, 0.42, 0.33, 0.44), (0.17, 0.465, 0.38, 0.485), (0.17, 0.51, 0.29, 0.53), (0.17, 0.555, 0.20, 0.575)])
    cv.glow(bars, '#5aff8a', 0.012, 0.6)
    cv.over('#8affae', bars * scr * 0.95)
    cv.flat(ell(0.40, 0.66, 0.012), '#c0392b', 0.95)
    # bare circuit board propped up
    bc = (0.71, 0.52)
    R_ = lambda m: rot(m, 5, bc[0], bc[1])
    cv.shape(R_(rect(0.52, 0.38, 0.90, 0.67)), '#2f8f52', bevel=0.01, gloss=0.3, shadow=0.4)
    cv.over('#e6c85a', R_(lines([((0.55, 0.41 + 0.04 * i), (0.87, 0.41 + 0.04 * i)) for i in range(7)], 0.004)) * 0.55)
    chips = rects([(0.55 + 0.085 * i, 0.42 + 0.085 * j, 0.61 + 0.085 * i, 0.47 + 0.085 * j) for i in range(4) for j in range(2)] + [(0.56, 0.595, 0.70, 0.645)])
    cv.shape(R_(chips), '#1f2228', bevel=0.006, gloss=0.4, shadow=0.2, sh_off=(0.004, 0.006), sh_blur=0.006, outline=0.3, ow=0.005)
    cv.shape(R_(ells([(0.76, 0.615, 0.018, 0.018), (0.815, 0.615, 0.018, 0.018), (0.865, 0.60, 0.014, 0.014)])), '#3f7fd0', bevel=0.008, gloss=0.8, shadow=0.15)
    # ribbon cable and keyboard
    cv.shape(line([(0.66, 0.67), (0.64, 0.72), (0.60, 0.775)], 0.05), '#b9bec6', bevel=0.006, shadow=0.2, outline=0.4)
    kb = poly([(0.19, 0.765), (0.81, 0.765), (0.87, 0.925), (0.13, 0.925)])
    cv.shape(kb, '#c9a26a', bevel=0.014, gloss=0.3, shadow=0.4)
    keys = rects([(0.215 + 0.056 * i - 0.012 * j, 0.787 + 0.043 * j, 0.255 + 0.056 * i - 0.012 * j, 0.817 + 0.043 * j) for i in range(10 + 0) for j in range(3) if 0.215 + 0.056 * i - 0.012 * j < 0.80 + 0.012 * j])
    cv.shape(keys * kb, '#2c2a2e', bevel=0.005, gloss=0.5, shadow=0.15, sh_off=(0.003, 0.005), sh_blur=0.004, outline=0.2, ow=0.004)
    if WIDE:
        cv.shape(rrect(-0.20, 0.60, -0.04, 0.725, 0.012), '#b8402c', bevel=0.014, gloss=0.4, shadow=0.35)      # toolbox
        cv.shape(rect(-0.15, 0.575, -0.09, 0.605), '#3a3f48', bevel=0.006, shadow=0.1)
        cv.shape(rrect(1.03, 0.52, 1.21, 0.725, 0.012), '#8f9aa6', bevel=0.014, gloss=0.4, shadow=0.35)        # test instrument
        cv.shape(ell(1.085, 0.61, 0.042), '#0b2216', bevel=0.012, depth=-1.0, shadow=0, gloss=0, outline=0.5)
        cv.shape(ells([(1.165, 0.57, 0.014, 0.014), (1.165, 0.625, 0.014, 0.014), (1.165, 0.68, 0.014, 0.014)]), '#2a2e36', bevel=0.006, gloss=0.6, shadow=0.1)
    return fin(cv, 'gold', 'gold')


def hz_guide_michelin():
    cv = Canvas(4114)
    K.interior(cv, '#182024', '#4f6266', cx=0.55, cy=0.40)
    cv.shape(rect(XMIN - 0.1, 0.75, XMAX + 0.1, 1.06), '#efe9dc', bevel=0.016, shadow=0.3)
    cv.mul(np.clip((noise(cv.rng, 3, 2) - 0.5) * 2, 0, 1) * band(0.76, 1.0), 0.18)
    bx, by = 0.33, 0.53
    R_ = lambda m: rot(m, 5, bx, by)
    cv.shape(R_(rect(0.48, 0.305, 0.525, 0.775)), '#f2e8cf', bevel=0.004, shadow=0.3)
    cv.mul(R_(lines([((0.49 + 0.008 * i, 0.31), (0.49 + 0.008 * i, 0.77)) for i in range(4)], 0.003)), 0.25)
    bk = R_(rrect(0.16, 0.29, 0.495, 0.785, 0.014))
    cv.shape(bk, '#c5262c', bevel=0.014, gloss=0.4, shadow=0.4)
    cv.mul(R_(rect(0.16, 0.29, 0.20, 0.785)) * bk, 0.28)
    cv.over('#f0c85a', R_(sub(rrect(0.225, 0.325, 0.47, 0.75, 0.01), rrect(0.235, 0.335, 0.46, 0.74, 0.008))) * 0.8)
    sm = union(star(0.268, 0.52, 0.046), star(0.348, 0.46, 0.046), star(0.428, 0.52, 0.046))
    cv.shape(R_(sm), '#f8d464', bevel=0.008, gloss=0.8, shadow=0.25, sh_off=(0.004, 0.006), sh_blur=0.006, outline=0.4, ow=0.005)
    px, py = 0.655, 0.88
    cv.shape(ell(px, py, 0.275, 0.062), '#fbfaf6', bevel=0.014, gloss=0.4, shadow=0.35)
    cv.shape(ell(px, py - 0.004, 0.20, 0.038), '#dedbd2', bevel=0.008, depth=-0.8, shadow=0, gloss=0, outline=0.2)
    dome = ell(px, py - 0.014, 0.21, 0.275) * band(-1, py - 0.012)
    cv.shape(dome, '#c3ccd5', bevel=0.09, depth=1.6, gloss=0.9)
    cv.add('#ffffff', ell(px - 0.085, py - 0.17, 0.028, 0.075, soft=3.0) * dome * 0.6)
    cv.shape(rrect(px - 0.222, py - 0.034, px + 0.222, py - 0.006, 0.012), '#a7b1bb', bevel=0.008, gloss=0.6, shadow=0.15)
    cv.shape(rect(px - 0.012, py - 0.315, px + 0.012, py - 0.28), '#aab4be', bevel=0.005, shadow=0)
    cv.shape(ell(px, py - 0.325, 0.032, 0.026), '#dfe5ea', bevel=0.014, gloss=0.9, shadow=0.15)
    if WIDE:
        gx = 1.09                                                                    # wine glass
        cv.shape(rect(gx - 0.006, 0.66, gx + 0.006, 0.86), '#dfe8ee', bevel=0.004, gloss=0.8, shadow=0.15)
        cv.shape(ell(gx, 0.865, 0.06, 0.016), '#dfe8ee', bevel=0.006, gloss=0.8, shadow=0.25)
        bowl = ell(gx, 0.58, 0.075, 0.10)
        cv.shape(bowl, '#dfe8ee', bevel=0.02, gloss=0.9, shadow=0.25)
        cv.over('#8a1f2c', bowl * band(0.585, 1.0) * 0.92)
        cv.add('#ffffff', ell(gx - 0.035, 0.55, 0.012, 0.045, soft=2.0) * bowl * 0.6)
        mx = -0.12                                                                   # pepper mill
        cv.shape(rrect(mx - 0.035, 0.60, mx + 0.035, 0.84, 0.02), '#6a4a2c', bevel=0.02, gloss=0.5, shadow=0.35)
        cv.shape(ell(mx, 0.59, 0.03), '#b9c4d0', bevel=0.014, gloss=0.8, shadow=0.1)
    return fin(cv, 'gold', 'gold')


# ============================================================== HT : Atomic-era buildings
def floatplane(cv, cx, cy, s, ang=0.0, body='#e9a22e', flo='#e3e8ee', trim='#b8402c'):
    """High-wing float plane in side view, nose to the RIGHT. s = length."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    flt = poly([(cx - s * 0.44, cy + s * 0.19), (cx + s * 0.38, cy + s * 0.19), (cx + s * 0.50, cy + s * 0.15), (cx + s * 0.40, cy + s * 0.29),
                (cx - s * 0.20, cy + s * 0.29), (cx - s * 0.30, cy + s * 0.255), (cx - s * 0.46, cy + s * 0.235)])
    st = lines([((cx - s * 0.06, cy + s * 0.07), (cx - s * 0.16, cy + s * 0.2)), ((cx + s * 0.16, cy + s * 0.07), (cx + s * 0.24, cy + s * 0.2)),
                ((cx - s * 0.06, cy + s * 0.07), (cx + s * 0.24, cy + s * 0.2)),
                ((cx + s * 0.02, cy - s * 0.15), (cx + s * 0.0, cy - s * 0.07)), ((cx + s * 0.2, cy - s * 0.15), (cx + s * 0.22, cy - s * 0.07))], 0.008)
    thin(cv, R_(st), '#3a4048', sh=0.1, ol=0.4, ow=0.005)
    cv.shape(R_(flt), flo, bevel=0.014, gloss=0.5)
    tail = union(poly([(cx - s * 0.34, cy - s * 0.02), (cx - s * 0.50, cy - s * 0.22), (cx - s * 0.41, cy - s * 0.22), (cx - s * 0.24, cy - s * 0.04)]),
                 poly([(cx - s * 0.50, cy - s * 0.035), (cx - s * 0.30, cy - s * 0.045), (cx - s * 0.30, cy - s * 0.01), (cx - s * 0.52, cy - s * 0.005)]))
    cv.shape(R_(tail), trim, bevel=0.008, shadow=0.15)
    fus = poly([(cx + s * 0.40, cy - s * 0.075), (cx + s * 0.40, cy + s * 0.07), (cx + s * 0.05, cy + s * 0.09), (cx - s * 0.48, cy + s * 0.0),
                (cx - s * 0.48, cy - s * 0.035), (cx + s * 0.02, cy - s * 0.09)])
    cv.shape(R_(fus), body, bevel=s * 0.04, depth=1.4, gloss=0.5)
    cv.shape(R_(rrect(cx + s * 0.33, cy - s * 0.085, cx + s * 0.44, cy + s * 0.08, s * 0.02)), '#3a4048', bevel=0.01, gloss=0.5, shadow=0)
    cv.shape(R_(poly([(cx + s * 0.10, cy - s * 0.085), (cx + s * 0.28, cy - s * 0.08), (cx + s * 0.24, cy - s * 0.02), (cx + s * 0.12, cy - s * 0.02)])),
             '#9fd8f0', bevel=0.005, gloss=0.8, shadow=0, outline=0.5, ow=0.005)
    cv.shape(R_(rrect(cx - s * 0.12, cy - s * 0.2, cx + s * 0.32, cy - s * 0.135, s * 0.03)), lighten(body, 0.15), bevel=0.012, gloss=0.4)
    cv.add('#ffffff', R_(ell(cx + s * 0.455, cy, s * 0.02, s * 0.2)) * 0.3)
    cv.shape(R_(rect(cx + s * 0.447, cy - s * 0.17, cx + s * 0.463, cy + s * 0.17)), '#2a2a2e', bevel=0.003, shadow=0, outline=0.3, ow=0.004)


def hz_seaplane_base():
    cv = Canvas(4115)
    sky2(cv, '#1f86c8', '#d6f2ea', horizon=0.60, clouds=0.45)
    K.hills(cv, 0.585, '#3f8a5a', 0.03)
    K.sea(cv, '#27a3a8', 0.60, waves=0.45)
    cv.shape(rect(XMIN - 0.05, 0.655, 0.52, 0.80), '#9a958a', bevel=0.012)
    cv.shape(rect(XMIN - 0.05, 0.64, 0.53, 0.675), '#cdc8ba', bevel=0.008)
    hang = union(rect(0.07, 0.42, 0.43, 0.655), ell(0.25, 0.42, 0.18, 0.12))
    cv.shape(hang, '#8fa5a3', bevel=0.016)
    cv.mul(lines([((0.07 + 0.03 * i, 0.30), (0.07 + 0.03 * i, 0.655)) for i in range(13)], 0.004) * hang, 0.18)
    cv.shape(union(rect(0.14, 0.47, 0.36, 0.655), ell(0.25, 0.47, 0.11, 0.06)), '#1f2a30', bevel=0.012, depth=-1.0, shadow=0, gloss=0)
    thin(cv, union(lattice(0.50, 0.645, 0.36, wb=0.2, wt=0.1, n=4), line([(0.50, 0.285), (0.75, 0.20)], 0.012), line([(0.50, 0.285), (0.43, 0.33)], 0.012),
                   line([(0.50, 0.235), (0.75, 0.20)], 0.005), line([(0.50, 0.235), (0.43, 0.33)], 0.005), line([(0.75, 0.20), (0.75, 0.37)], 0.004)), '#4a5a6a', sh=0.2)
    cv.shape(rect(0.472, 0.262, 0.528, 0.312), '#d0622c', bevel=0.008)
    cv.shape(ell(0.75, 0.38, 0.013), '#2a2e36', bevel=0.005, shadow=0.1)
    ramp = poly([(0.34, 0.675), (0.53, 0.675), (1.06, 0.81), (0.82, 0.81)])
    cv.shape(ramp, '#a9a498', bevel=0.01, shadow=0.2)
    cv.over('#27a3a8', ramp * np.clip((XN - 0.84) / 0.2, 0, 1) * 0.6)
    floatplane(cv, 0.64, 0.572, 0.52, ang=-13)
    cv.shape(ell(0.17, 0.90, 0.028, 0.022), '#d8402c', bevel=0.012, gloss=0.6)                         # mooring buoy
    cv.over('#ffffff', ell(0.17, 0.925, 0.05, 0.008, soft=2.0) * 0.6)
    return fin(cv, 'steel')


def hz_airship_mooring_mast():
    cv = Canvas(4116)
    K.sky(cv, 'venus', horizon=0.86, clouds=0.5)
    K.hills(cv, 0.85, '#8a7a3c', 0.02)
    K.land(cv, '#6f6a3a', 0.875, haze_col='#f6dc8a', haze=0.3)
    mx, mb, mh = 0.215, 0.89, 0.50
    nose = (mx + 0.012, mb - mh - 0.015)
    L, a = 0.70, 6.0
    airship(cv, nose[0] + L / 2 * math.cos(math.radians(a)), nose[1] - L / 2 * math.sin(math.radians(a)), L, col='#ece6d6', ang=a)
    thin(cv, lines([((0.36, 0.445), (0.30, 0.885)), ((0.36, 0.445), (0.44, 0.885))], 0.004), '#5a5040', sh=0.0, ol=0.25, ow=0.004)   # mooring lines
    mast = union(lattice(mx, mb, mh, wb=0.26, wt=0.05, n=6, lw=0.012), rect(mx - 0.045, mb - mh * 0.87, mx + 0.045, mb - mh * 0.85),
                 poly([(mx - 0.022, mb - mh + 0.012), (mx + 0.012, mb - mh - 0.03), (mx + 0.03, mb - mh + 0.012)]))
    thin(cv, mast, '#47525e', sh=0.25)
    cv.glow(ell(mx - 0.004, mb - mh - 0.04, 0.012), '#ff5a4a', 0.02, 0.8)
    cv.shape(rect(mx + 0.08, mb - 0.07, mx + 0.19, mb), '#a8845a', bevel=0.01)
    cv.shape(poly([(mx + 0.07, mb - 0.065), (mx + 0.135, mb - 0.11), (mx + 0.20, mb - 0.065)]), '#5a3f30', bevel=0.01, shadow=0.1)
    thin(cv, line([(0.80, 0.89), (0.80, 0.67)], 0.008), '#47525e', sh=0.15)
    sock = poly([(0.80, 0.665), (0.80, 0.715), (0.915, 0.70), (0.915, 0.68)])
    cv.shape(sock, '#e8742c', bevel=0.008, shadow=0.15)
    cv.over('#fbf4e4', rects([(0.83, 0.66, 0.855, 0.72), (0.88, 0.66, 0.90, 0.72)]) * sock * 0.9)
    return fin(cv, 'steel')


def hz_submarine_pen():
    cv = Canvas(4117)
    K.sky(cv, 'night', horizon=0.72, clouds=0.2)
    K.stars(cv, 40, region=lambda x, y: y < 0.5)
    K.sea(cv, '#12283c', 0.74, waves=0.25)
    px0, px1, top, wl = 0.04, 0.80, 0.27, 0.80
    openm = rect(0.13, 0.40, 0.71, wl + 0.02)
    inside = openm * band(0, wl)
    cv.flat(inside, rgrad(0.42, 0.54, 0.44, '#ffe6a4', '#a45c20'), 1.0)
    cv.flat(rects([(0.13, 0.47, 0.71, 0.488), (0.20, 0.40, 0.218, 0.50), (0.62, 0.40, 0.638, 0.50), (0.40, 0.488, 0.416, 0.56)]) * inside, '#4a2c14', 0.85)
    cv.shape(sub(rect(px0, top, px1, wl), openm), darken(CONC, 0.28), bevel=0.02)
    cv.shape(rect(px0 - 0.025, top - 0.08, px1 + 0.025, top + 0.02), darken(CONC, 0.4), bevel=0.016)
    cv.glow(inside, '#ffb84a', 0.05, 0.3)
    n = noise(cv.rng, 30, 2)
    refl = rect(0.14, wl, 0.70, 1.02, soft=4.0) * np.clip(1.3 - (YN - wl) / 0.2, 0, 1)
    cv.add('#ffb84a', refl * (0.4 + 0.4 * (np.sin(YN * 170 + n * 6) > 0.1)))
    cv.shape(rect(px1 - 0.01, 0.725, XMAX + 0.05, 0.82), '#4a4c52', bevel=0.012)
    thin(cv, union(line([(0.92, 0.725), (0.92, 0.50)], 0.009), line([(0.92, 0.50), (0.87, 0.485)], 0.008)), '#3a3e46', sh=0.1)
    cv.add('#ffe9a8', blur(poly([(0.87, 0.49), (0.80, 0.73), (0.94, 0.73)]), 0.02) * 0.3)
    cv.glow(ell(0.87, 0.492, 0.014), '#fff0c0', 0.03, 0.9)
    uboat(cv, 0.46, 0.875, 0.80, col='#2f3942')
    return fin(cv, 'steel')


def hz_hydrophone_station():
    cv = Canvas(4118)
    sky2(cv, '#34486e', '#d8c2a8', '#f0dcc8', horizon=0.52, clouds=0.45)
    K.sea(cv, '#2a5a78', 0.52, waves=0.45)
    rock = poly([(XMIN - 0.05, 0.50), (0.30, 0.50), (0.44, 0.545), (0.55, 0.66), (0.50, 0.76), (XMIN - 0.05, 0.76)], soft=1.2)
    cv.shape(rock, '#6f675c', bevel=0.03)
    cv.mul(noise(cv.rng, 10, 3) * rock, 0.25)
    thin(cv, union(line([(0.41, 0.52), (0.41, 0.22)], 0.008), line([(0.37, 0.27), (0.45, 0.27)], 0.006), line([(0.385, 0.32), (0.435, 0.32)], 0.006)), '#3a4048', sh=0.15)
    K.hut(cv, 0.23, 0.515, 0.30, wallc='#94704c', roofc='#3f4448')
    cv.glow(rect(0.275, 0.42, 0.325, 0.465), '#ffd98a', 0.02, 0.5)
    cv.flat(rect(0.275, 0.42, 0.325, 0.465), '#ffe9a8', 0.95)
    cab = line([(0.355, 0.50), (0.44, 0.54), (0.53, 0.605), (0.62, 0.64), (0.75, 0.66)], 0.02)
    cv.shape(cab, '#1c1c20', bevel=0.007, gloss=0.4, shadow=0.2)
    for r in (0.045, 0.085, 0.125):
        cv.add('#ffffff', ring(0.77, 0.665, r, r * 0.3, 0.007) * 0.55)
    # listening console: oscilloscope and headphones
    cv.shape(rect(XMIN - 0.1, 0.735, XMAX + 0.1, 1.06), '#3c464f', bevel=0.014, shadow=0.35)
    sx, sy, sr = 0.33, 0.87, 0.105
    cv.shape(ell(sx, sy, sr + 0.022), '#aab4be', bevel=0.014, gloss=0.6)
    scr = ell(sx, sy, sr)
    cv.shape(scr, '#06281a', bevel=0.02, depth=-1.0, shadow=0, gloss=0, outline=0.4)
    cv.add('#2f8a5a', union(lines([((sx - sr, sy), (sx + sr, sy)), ((sx, sy - sr), (sx, sy + sr))], 0.003)) * scr * 0.5)
    pts = []
    for i in range(41):
        t = i / 40.0
        pts.append((sx - sr + 2 * sr * t, sy - 0.012 * math.sin(t * 20) - 0.075 * math.exp(-((t - 0.56) / 0.045) ** 2) + 0.03 * math.exp(-((t - 0.66) / 0.04) ** 2)))
    tm = line(pts, 0.010) * scr
    cv.glow(tm, '#5aff8a', 0.012, 0.8)
    cv.over('#d0ffe0', tm)
    cv.shape(ells([(0.50, 0.82, 0.022, 0.022), (0.50, 0.92, 0.022, 0.022)]), '#c9a14a', bevel=0.01, gloss=0.7, shadow=0.2)
    hx, hy = 0.74, 0.885
    cv.shape(arc(hx, hy, 0.115, 0.13, 195, 345, 0.024), '#22252b', bevel=0.008, gloss=0.5, shadow=0.3)
    for sgn in (-1, 1):
        ex = hx + sgn * 0.115
        cv.shape(rrect(ex - 0.04, hy - 0.055, ex + 0.04, hy + 0.075, 0.03), '#30343c', bevel=0.02, gloss=0.5, shadow=0.3)
        cv.shape(rrect(ex - sgn * 0.045 - 0.014, hy - 0.04, ex - sgn * 0.045 + 0.014, hy + 0.06, 0.012), '#8a6a4a', bevel=0.008, shadow=0.1)
    return fin(cv, 'steel')


def hz_tabulating_bureau():
    cv = Canvas(4119)
    K.interior(cv, '#2a2820', '#7c7660', cx=0.4, cy=0.35)
    cv.shape(rect(XMIN - 0.1, 0.885, XMAX + 0.1, 1.06), '#4a3a2c', bevel=0.01, shadow=0.2)
    oak = '#8f5e36'
    cv.shape(rrect(0.11, 0.12, 0.65, 0.57, 0.02), darken(oak, 0.12), bevel=0.018)
    cv.shape(rrect(0.14, 0.15, 0.62, 0.54, 0.012), '#2a2622', bevel=0.01, depth=-0.8, shadow=0, gloss=0)
    dc = [(0.205 + 0.117 * i, 0.22 + 0.125 * j) for i in range(4) for j in range(3)]
    cv.shape(ells([(x, y, 0.047, 0.047) for x, y in dc]), '#f3ecd8', bevel=0.012, gloss=0.4, shadow=0.25, sh_off=(0.004, 0.006), sh_blur=0.005, outline=0.5, ow=0.005)
    hands = []
    for x, y in dc:
        a = cv.rng.random() * 6.283
        hands.append(((x, y), (x + 0.036 * math.cos(a), y + 0.036 * math.sin(a))))
    cv.over('#2a2420', lines(hands, 0.008) * 0.95)
    cv.over('#b8402c', ells([(x, y, 0.008, 0.008) for x, y in dc]))
    cv.shape(rect(0.09, 0.57, 0.67, 0.89), oak, bevel=0.016)
    cv.shape(rects([(0.12, 0.625, 0.36, 0.86), (0.40, 0.625, 0.64, 0.86)]), darken(oak, 0.2), bevel=0.012, depth=-0.7, shadow=0, gloss=0.1, outline=0.3)
    cv.shape(rect(0.07, 0.555, 0.69, 0.595), lighten(oak, 0.14), bevel=0.01)
    cv.shape(ells([(0.24, 0.74, 0.012, 0.012), (0.52, 0.74, 0.012, 0.012)]), K.GOLD, bevel=0.006, gloss=0.8, shadow=0.1)
    # card pile on a side table and one big punched card
    cv.shape(rect(0.70, 0.84, 0.95, 0.86), darken(oak, 0.3), bevel=0.006)
    cv.shape(rects([(0.72, 0.86, 0.74, 0.89), (0.91, 0.86, 0.93, 0.89)]), darken(oak, 0.3), bevel=0.004, shadow=0)
    cv.shape(rects([(0.715, 0.835 - 0.016 * i, 0.935, 0.848 - 0.016 * i) for i in range(6)]), '#eadfbe', bevel=0.004, shadow=0.1, outline=0.5, ow=0.005)
    cc = (0.735, 0.655)
    R_ = lambda m: rot(m, 9, cc[0], cc[1])
    card = poly([(0.555, 0.59), (0.575, 0.565), (0.915, 0.565), (0.915, 0.745), (0.555, 0.745)])
    cv.shape(R_(card), '#f1e6c4', bevel=0.006, gloss=0.2, shadow=0.4)
    holes = [(0.585 + 0.027 * i, 0.59 + 0.029 * j, 0.598 + 0.027 * i, 0.61 + 0.029 * j) for i in range(12) for j in range(5) if cv.rng.random() < 0.45]
    cv.over('#2c2620', R_(rects(holes, soft=0.4)) * 0.92)
    return fin(cv, 'steel')


# ============================================================== HN : Information-era World Wonders
def hz_skunk_works():
    cv = Canvas(4120)
    K.interior(cv, '#0c1018', '#3d4b62', cx=0.5, cy=0.16)
    # hangar back wall: door panels and roof truss
    cv.mul(lines([((XMIN + 0.15 * i, 0.16), (XMIN + 0.15 * i, 0.42)) for i in range(11)], 0.006), 0.4)
    tr = lines([((XMIN - 0.05, 0.085), (XMAX + 0.05, 0.085)), ((XMIN - 0.05, 0.15), (XMAX + 0.05, 0.15))] +
               [((XMIN + 0.12 * i, 0.085), (XMIN + 0.12 * i + 0.06, 0.15)) for i in range(14)] + [((XMIN + 0.12 * i + 0.06, 0.15), (XMIN + 0.12 * (i + 1), 0.085)) for i in range(14)], 0.007)
    cv.over('#05060a', tr * 0.75)
    cv.over(vgrad('#222834', '#525a68', 0.42, 1.0), band(0.42, 1.01, 1.0))
    cv.add('#ffe9b8', blur(poly([(0.5, 0.06), (-0.05, 0.9), (1.05, 0.9)]), 0.04) * 0.26)
    cv.add('#fff0c8', ell(0.5, 0.66, 0.56, 0.22, soft=12.0) * 0.55)
    thin(cv, line([(0.5, -0.02), (0.5, 0.035)], 0.006), '#0a0c10', sh=0)
    cv.shape(poly([(0.43, 0.09), (0.47, 0.03), (0.53, 0.03), (0.57, 0.09)]), '#4a5462', bevel=0.01, gloss=0.4)
    cv.glow(ell(0.5, 0.095, 0.05, 0.014), '#fff4c8', 0.05, 1.0)
    cv.over('#fffbe8', ell(0.5, 0.095, 0.045, 0.011, soft=1.5))
    def P(x, y, z):
        return (0.5 + 0.42 * x, 0.565 + 0.11 * y - 0.34 * z)
    nose, tipL, tipR = P(0, 1.5, 0), P(-1, -1.1, 0), P(1, -1.1, 0)
    trL, trR = P(-0.45, -0.6, 0), P(0.45, -0.6, 0)
    tlL, tlR, tlC = P(-0.2, -1.4, 0), P(0.2, -1.4, 0), P(0, -1.25, 0)
    fbL, fbR = P(-0.38, -0.3, 0), P(0.38, -0.3, 0)
    cf, af, ar = P(0, 0.95, 0.12), P(0, 0.5, 0.42), P(0, -0.6, 0.38)
    csL, csR = P(-0.14, 0.62, 0.2), P(0.14, 0.62, 0.2)
    outline = poly([nose, tipL, trL, tlL, tlC, tlR, trR, tipR])
    cv.mul(blur(shift(outline, 0.0, 0.085), 0.02), 0.72)                       # shadow on the floor
    thin(cv, line([(0.5, 0.70), (0.5, 0.80)], 0.008), '#15171c', sh=0, ol=0.2)
    cv.shape(ell(0.5, 0.805, 0.014, 0.024), '#0c0d10', bevel=0.004, shadow=0.2, gloss=0.3)
    F = lambda pts, col, g=0.25: cv.shape(poly(pts), col, bevel=0.006, gloss=g, shadow=0, outline=0.5, ow=0.006)
    for sg, c in ((-1, '#4a5160'), (1, '#343a46')):
        F([P(sg * 0.08, -0.8, 0.24), P(sg * 0.14, -1.3, 0.15), P(sg * 0.46, -1.5, 0.74), P(sg * 0.40, -1.25, 0.78)], c, 0.4)
    F([nose, tipL, trL, fbL], '#454b58', 0.45)
    F([nose, tipR, trR, fbR], '#333843', 0.3)
    F([fbL, tlL, tlC, ar, af], '#30353f')
    F([fbR, tlR, tlC, ar, af], '#1a1d24')
    F([nose, fbL, af, cf], '#3b404c', 0.35)
    F([nose, fbR, af, cf], '#22262e')
    F([cf, csL, af], '#c79a3c', 0.8)
    F([cf, csR, af], '#86652a', 0.6)
    cv.add('#c8d6ee', lines([(nose, tipL), (nose, af), (af, ar), (P(-0.40, -1.25, 0.78), P(-0.08, -0.8, 0.24)), (P(0.40, -1.25, 0.78), P(0.08, -0.8, 0.24))], 0.004) * 0.45)
    return fin(cv, 'gold', 'gold')


def hz_national_ignition_facility():
    cv = Canvas(4121)
    K.interior(cv, '#090f1e', '#263a5e', cx=0.5, cy=0.5)
    # target-bay decks with railings behind the chamber
    ys = (0.235, 0.815)
    cv.over('#3a4a66', lines([((XMIN + 0.06 * i, y - 0.05), (XMIN + 0.06 * i, y)) for i in range(int((XMAX - XMIN) / 0.06) + 2) for y in ys], 0.004) * 0.7)
    cv.over('#3a4a66', lines([((XMIN - 0.1, y - 0.05), (XMAX + 0.1, y - 0.05)) for y in ys], 0.005) * 0.7)
    cv.shape(rects([(XMIN - 0.1, y, XMAX + 0.1, y + 0.016) for y in ys]), '#3f5070', bevel=0.005, shadow=0.2)
    cx, cy, r, ro = 0.5, 0.525, 0.375, 0.255
    # beam ducts feeding the chamber from all sides
    for a in (222, 248, 292, 318, 42, 68, 112, 138) + ((180, 0) if WIDE else ()):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv.shape(line([(cx + r * 0.9 * ca, cy + r * 0.9 * sa), (cx + 1.3 * ca, cy + 1.3 * sa)], 0.055, round_caps=False), '#5f7696', bevel=0.016, gloss=0.4, shadow=0.25)
    cv.shape(ell(cx, cy, r), '#93aac4', bevel=0.07, depth=1.3, gloss=0.5)
    pr = (r + ro) / 2 + 0.004
    pts = [(cx + pr * math.cos(a), cy + pr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False) + 0.2]
    cv.shape(ells([(x, y, 0.036, 0.036) for x, y in pts]), '#5d7391', bevel=0.012, gloss=0.5, shadow=0.2, sh_off=(0.004, 0.006), sh_blur=0.006, outline=0.45, ow=0.006)
    cv.shape(ells([(x, y, 0.019, 0.019) for x, y in pts]), '#1a2438', bevel=0.006, depth=-0.8, shadow=0, gloss=0.3, outline=0.2)
    # cut-away into the chamber
    hole = ell(cx, cy, ro)
    cv.shape(ell(cx, cy, ro + 0.014), '#c8d6e6', bevel=0.008, gloss=0.6, shadow=0)
    cv.shape(hole, '#070b18', bevel=0.03, depth=-1.0, shadow=0, gloss=0, outline=0.4)
    # laser beams converging on the fuel capsule
    angs = np.linspace(0, 2 * math.pi, 24, endpoint=False) + 0.13
    bm = lines([((cx + ro * 0.98 * math.cos(a), cy + ro * 0.98 * math.sin(a)), (cx, cy)) for a in angs], 0.009) * hole
    cv.glow(bm, '#4a9cff', 0.012, 0.8)
    cv.over('#bfe2ff', bm * 0.9)
    thin(cv, line([(cx + ro, cy + 0.05), (cx + 0.035, cy + 0.006)], 0.008), '#aab4be', sh=0.0, ol=0.3, ow=0.004)
    cv.glow(ell(cx, cy, 0.03), '#ffe9a0', 0.06, 1.0)
    cv.glow(ell(cx, cy, 0.02), '#ffffff', 0.025, 1.0)
    cv.shape(rrect(cx - 0.022, cy - 0.015, cx + 0.022, cy + 0.015, 0.006), '#f1cc5a', bevel=0.006, gloss=0.9, shadow=0)
    cv.over('#ffffff', star(cx, cy, 0.05, n=4, inner=0.12, rot=0.0) * 0.95)
    return fin(cv, 'gold', 'gold')


def bez(p0, p1, p2, n=14):
    """Points of a quadratic Bezier curve."""
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / float(n) for i in range(n + 1)]]


def curves(cs, w, soft=0.6):
    """One mask from many polylines."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for pts in cs:
        d.line(_P._p(pts), fill=255, width=ww, joint='curve')
    return _P._arr(im, soft)


def squash(m, cy, f):
    """Scale a mask vertically about y = cy by factor f (f < 1 flattens it)."""
    return np.clip(ndi.affine_transform(m, np.array([[1.0 / f, 0.0], [0.0, 1.0]]), offset=(cy * U * (1 - 1.0 / f), 0.0), order=1, mode='constant', cval=0.0), 0, 1)


def sheep(cv, cx, base, s, wool='#f7f4ec', face='#e9dccb'):
    """Woolly sheep in side view facing LEFT; s = body length."""
    cv.shape(rects([(cx + s * k, base - s * 0.32, cx + s * (k + 0.07), base) for k in (-0.30, -0.17, 0.13, 0.26)]), '#5a4e44', bevel=0.006, shadow=0.15)
    by = base - s * 0.52
    bumps = [(cx + s * 0.38 * math.cos(a), by + s * 0.23 * math.sin(a), s * 0.09, s * 0.09) for a in np.linspace(0, 2 * math.pi, 13, endpoint=False)]
    cv.shape(union(ell(cx, by, s * 0.40, s * 0.25), ells(bumps)), wool, bevel=s * 0.09, depth=1.3, gloss=0.15)
    cv.shape(ell(cx + s * 0.47, by - s * 0.02, s * 0.06), wool, bevel=s * 0.03, shadow=0.1)
    hx, hy = cx - s * 0.47, by - s * 0.10
    cv.shape(rot(ell(hx + s * 0.085, hy - s * 0.085, s * 0.075, s * 0.035), 25, hx + s * 0.085, hy - s * 0.085), darken(face, 0.18), bevel=0.006, shadow=0.1)
    cv.shape(rot(ell(hx, hy, s * 0.105, s * 0.15), -18, hx, hy), face, bevel=s * 0.05, gloss=0.2)
    cv.shape(ell(hx + s * 0.03, hy - s * 0.13, s * 0.10, s * 0.07), wool, bevel=s * 0.03, shadow=0.1)
    cv.flat(ell(hx - s * 0.02, hy - s * 0.03, s * 0.024), '#2a2420', 0.95)


def hz_roslin_institute():
    cv = Canvas(4122)
    sky2(cv, '#3f8fe0', '#d8f0ff', horizon=0.62, clouds=0.5)
    K.hills(cv, 0.60, '#6fae78', 0.04)
    cv.shape(rect(0.56, 0.40, 0.95, 0.62), '#eef0f0', bevel=0.012)
    cv.shape(rect(0.66, 0.31, 0.76, 0.40), '#dfe3e6', bevel=0.01)
    cv.shape(rect(0.54, 0.385, 0.97, 0.415), '#7f8a96', bevel=0.008)
    gl = rect(0.58, 0.445, 0.93, 0.505)
    cv.flat(gl, '#4f9ad0', 0.95)
    cv.mul(lines([((0.58 + 0.05 * i, 0.445), (0.58 + 0.05 * i, 0.505)) for i in range(1, 7)], 0.004) * gl, 0.4)
    cv.flat(rect(0.685, 0.335, 0.735, 0.37), '#4f9ad0', 0.9)
    hill = ell(0.40, 1.16, 1.05, 0.62)
    cv.shape(hill, '#5fae48', bevel=0.06, depth=0.8, gloss=0.05, shadow=0.0, outline=0.25)
    tg = [(randx(cv.rng), 0.62 + 0.36 * cv.rng.random()) for _ in range(int(40 * (XMAX - XMIN)))]
    cv.over('#8fd060', lines([((x, y), (x + 0.004, y - 0.025)) for x, y in tg], 0.004) * hill * 0.6)
    if WIDE:
        K.tree(cv, -0.13, 0.69, 0.26)
        K.tree(cv, 1.15, 0.78, 0.24)
    sheep(cv, 0.41, 0.81, 0.46)
    sheep(cv, 0.665, 0.915, 0.19)
    sheep(cv, 0.845, 0.915, 0.19)
    return fin(cv, 'gold', 'gold')


def hz_shanghai_maglev():
    cv = Canvas(4123)
    sky2(cv, '#1b2a66', '#f0b08a', '#ffd8c0', horizon=0.70, clouds=0.3)
    K.skyline(cv, base=0.72, x0=XMIN - 0.02, x1=XMAX + 0.02, n=int(round(9 * (XMAX - XMIN))), hmin=0.14, hmax=0.40, col='#2c3c70', night=True)
    # needle tower with spheres
    tw = '#c8a8c0'
    thin(cv, lines([((0.325, 0.72), (0.345, 0.47)), ((0.365, 0.72), (0.345, 0.47))], 0.008), tw, sh=0.1)
    cv.shape(rect(0.337, 0.20, 0.353, 0.72), tw, bevel=0.005, shadow=0.15)
    cv.shape(rect(0.342, 0.10, 0.348, 0.21), tw, bevel=0.002, shadow=0, outline=0.3, ow=0.004)
    cv.shape(ell(0.345, 0.45, 0.042), '#d86a9a', bevel=0.02, gloss=0.7)
    cv.shape(ell(0.345, 0.29, 0.027), '#d86a9a', bevel=0.014, gloss=0.7)
    K.land(cv, '#262d38', 0.80, haze_col=None)
    piers = [XMIN + 0.02 + 0.31 * i for i in range(int((XMAX - XMIN) / 0.31) + 1)]
    cv.shape(rects([(x - 0.028, 0.74, x + 0.028, 0.97) for x in piers]), '#a9a69c', bevel=0.012)
    cv.shape(rects([(x - 0.07, 0.722, x + 0.07, 0.755) for x in piers]), '#b9b6ac', bevel=0.008, shadow=0.15)
    cv.shape(rect(XMIN - 0.05, 0.672, XMAX + 0.05, 0.73), '#cfccc2', bevel=0.012)
    body = poly([(XMIN - 0.06, 0.552), (0.58, 0.552), (0.72, 0.567), (0.83, 0.612), (0.888, 0.658), (0.872, 0.676), (XMIN - 0.06, 0.676)], soft=1.0)
    cv.shape(body, '#f6f8fa', bevel=0.03, depth=1.4, gloss=0.8)
    cv.flat(poly([(XMIN - 0.06, 0.58), (0.60, 0.58), (0.655, 0.592), (0.655, 0.612), (XMIN - 0.06, 0.612)]) * body, '#1c2a44', 0.92)
    cv.shape(poly([(0.695, 0.582), (0.80, 0.618), (0.765, 0.63), (0.685, 0.603)]), '#1c2a44', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    cv.flat(band(0.634, 0.646) * body, '#e8742c', 0.9)
    cv.flat(band(0.646, 0.656) * body, '#2f6fd0', 0.9)
    st = lines([((XMIN - 0.05, y), (x1, y)) for (y, x1) in ((0.535, 0.42), (0.565, 0.24), (0.60, 0.32), (0.625, 0.20), (0.66, 0.36), (0.505, 0.26), (0.69, 0.3))], 0.007)
    cv.add('#ffffff', blur(st, 0.003) * np.clip((0.45 - XN) / 0.5, 0, 1) * 0.6)
    return fin(cv, 'gold', 'gold')


def cable_ship(cv, cx, wl, L):
    """Cable-laying ship, bow LEFT, stern sheave RIGHT; returns the sheave position."""
    hull = poly([(cx - L * 0.5, wl - L * 0.115), (cx + L * 0.5, wl - L * 0.10), (cx + L * 0.46, wl + L * 0.03), (cx - L * 0.40, wl + L * 0.03)])
    cv.shape(hull, '#1f2630', bevel=0.012, gloss=0.3)
    cv.flat(band(wl - L * 0.02, wl + L * 0.04) * hull, '#b8362c', 0.9)
    thin(cv, line([(cx - L * 0.11, wl - L * 0.3), (cx - L * 0.11, wl - L * 0.50)], 0.007), '#3a4048', sh=0.1)
    cv.shape(rect(cx - L * 0.24, wl - L * 0.23, cx + L * 0.14, wl - L * 0.10), '#f2f2ee', bevel=0.01)
    cv.shape(rect(cx - L * 0.21, wl - L * 0.33, cx - L * 0.02, wl - L * 0.225), '#f2f2ee', bevel=0.01)
    cv.flat(rect(cx - L * 0.20, wl - L * 0.31, cx - L * 0.03, wl - L * 0.275), '#27384f', 0.92)
    cv.flat(rects([(cx - L * 0.21 + L * 0.055 * i, wl - L * 0.19, cx - L * 0.18 + L * 0.055 * i, wl - L * 0.155) for i in range(6)]), '#27384f', 0.9)
    cv.shape(rect(cx + L * 0.01, wl - L * 0.37, cx + L * 0.09, wl - L * 0.225), '#e0a030', bevel=0.012)
    cv.flat(rect(cx + L * 0.01, wl - L * 0.37, cx + L * 0.09, wl - L * 0.335), '#1c1c20', 0.9)
    cv.shape(ell(cx + L * 0.27, wl - L * 0.145, L * 0.065), '#d0622c', bevel=0.012, gloss=0.5)
    sh = (cx + L * 0.53, wl - L * 0.24)
    thin(cv, lines([((cx + L * 0.36, wl - L * 0.10), (sh[0] - L * 0.02, sh[1])), ((cx + L * 0.48, wl - L * 0.10), (sh[0] - L * 0.02, sh[1]))], 0.008), '#e0a030', sh=0.1)
    return sh


def hz_tat_8():
    cv = Canvas(4124)
    K.sky(cv, 'day', horizon=0.28, clouds=0.5)
    wl = 0.275
    uw = band(wl, 1.01, 0.8)
    cv.over(vgrad('#1f86bc', '#04162e', wl, 1.0), uw)
    cv.add('#4fb0e0', np.clip((noise(cv.rng, 5, 3) - 0.5) * 2, 0, 1) * uw * 0.16)
    K.hills(cv, 0.905, '#34404f', 0.02)
    sh = cable_ship(cv, 0.53, wl, 0.50)
    cv.over('#ffffff', band(wl - 0.004, wl + 0.007) * 0.45)
    cv.over('#ffffff', ell(0.53, wl + 0.008, 0.29, 0.012, soft=3.0) * 0.6)
    path = bez(sh, (sh[0] + 0.035, 0.50), (0.875, 0.74), 10) + bez((0.875, 0.74), (0.90, 0.875), (0.99, 0.90), 6)[1:] + [(XMAX + 0.05, 0.915)]
    cab = line(path, 0.014)
    cv.shape(cab, '#0f1317', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.3)
    cv.shape(ell(sh[0], sh[1], 0.02), '#c9d0d8', bevel=0.008, gloss=0.6, shadow=0.1)
    for (x, y) in (path[4], path[8], path[12]):
        cv.glow(ell(x, y, 0.012), '#7fe6ff', 0.02, 0.9)
        cv.over('#e8fbff', ell(x, y, 0.008, soft=1.0))
    # enlarged cable cross-section
    ix, iy, ir = 0.275, 0.665, 0.19
    cv.shape(ell(ix, iy, ir + 0.016), '#dfe5ea', bevel=0.012, gloss=0.6, shadow=0.4)
    cv.shape(ell(ix, iy, ir), '#15181d', bevel=0.02, gloss=0.35, shadow=0)
    cv.shape(ells([(ix + ir * 0.73 * math.cos(a), iy + ir * 0.73 * math.sin(a), ir * 0.105, ir * 0.105) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]),
             '#b9c4d0', bevel=0.008, gloss=0.7, shadow=0, outline=0.4, ow=0.005)
    cv.shape(ell(ix, iy, ir * 0.55), '#c8763c', bevel=0.012, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(ell(ix, iy, ir * 0.42), '#ece7da', bevel=0.008, shadow=0, outline=0.3)
    core = ell(ix, iy, ir * 0.29)
    cv.shape(core, '#0e1626', bevel=0.008, depth=-1.0, shadow=0, gloss=0, outline=0.3)
    fib = ells([(ix + ir * 0.16 * math.cos(a), iy + ir * 0.16 * math.sin(a), ir * 0.05, ir * 0.05) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)] + [(ix, iy, ir * 0.05, ir * 0.05)], soft=1.0)
    cv.glow(fib, '#5ad8ff', 0.02, 1.0)
    cv.over('#f0fdff', fib)
    return fin(cv, 'gold', 'gold')


def hz_alphago_match():
    cv = Canvas(4125)
    K.interior(cv, '#080c1a', '#22305a', cx=0.55, cy=0.22)
    rg = (lambda n: range(-3, n + 2)) if WIDE else (lambda n: range(n))
    layers = [[(0.34 + 0.18 * i, 0.09) for i in rg(4)], [(0.30 + 0.15 * i, 0.20) for i in rg(5)], [(0.42 + 0.18 * i, 0.31) for i in rg(3)]]
    lm = lines([(a, b) for l0, l1 in zip(layers, layers[1:]) for a in l0 for b in l1 if abs(a[0] - b[0]) < 0.34], 0.004)
    cv.glow(lm, '#5ab0ff', 0.01, 0.35)
    cv.add('#7fc8ff', lm * 0.35)
    nodes = ells([(x, y, 0.016, 0.016) for l in layers for x, y in l])
    cv.glow(nodes, '#7fe0ff', 0.02, 0.6)
    cv.over('#c8f0ff', nodes * 0.9)
    yt, yb, wt, wb = 0.46, 0.89, 0.60, 0.92
    W = lambda t: 1.0 / ((1 - t) / wt + t / wb)

    def B(u, t):
        w = W(t)
        return (0.5 + (u - 0.5) * w, yt + (yb - yt) * (w - wt) / (wb - wt))
    board = poly([B(0, 0), B(1, 0), B(1, 1), B(0, 1)])
    cv.shape(poly([B(0, 1), B(1, 1), (B(1, 1)[0], yb + 0.05), (B(0, 1)[0], yb + 0.05)]), '#8a5a2c', bevel=0.008)
    cv.shape(board, '#dcae62', bevel=0.012, gloss=0.25, shadow=0.45)
    N = 9
    g = [(i + 0.5) / N for i in range(N)]
    grid = lines([(B(u, g[0]), B(u, g[-1])) for u in g] + [(B(g[0], t), B(g[-1], t)) for t in g], 0.004)
    cv.mul(grid * board, 0.6)
    hot = (5, 4)
    stones = [(2, 2, 0), (3, 2, 0), (6, 1, 0), (2, 5, 0), (3, 6, 0), (6, 6, 0), (7, 3, 0), (5, 4, 0),
              (5, 2, 1), (6, 2, 1), (3, 4, 1), (2, 6, 1), (5, 6, 1), (6, 5, 1), (7, 5, 1), (1, 3, 1)]
    hx, hy = B(g[hot[0]], g[hot[1]])
    cv.add('#7fd8ff', blur(line([(0.60, 0.31), (hx, hy - 0.02)], 0.012), 0.008) * 0.5)
    for i, j, wh in sorted(stones, key=lambda s: s[1]):
        x, y = B(g[i], g[j])
        r = W(g[j]) / N * 0.44
        m = ell(x, y - r * 0.18, r, r * 0.64)
        if (i, j) == hot:
            cv.glow(m, '#5ad0ff', 0.04, 1.0)
            cv.shape(m, '#16324a', bevel=r * 0.5, gloss=0.9, shadow=0.3, sh_off=(0.004, 0.008), sh_blur=0.006)
            cv.add('#9fe8ff', ring(x, y - r * 0.18, r, r * 0.64, 0.008) * 0.95)
        else:
            cv.shape(m, '#f4f2ec' if wh else '#1a1c22', bevel=r * 0.5, gloss=0.6 if wh else 0.45, shadow=0.3, sh_off=(0.004, 0.008), sh_blur=0.006)
    return fin(cv, 'gold', 'gold')


def _resample(pts, n):
    """n points evenly spaced along a closed polygon."""
    P = list(pts) + [pts[0]]
    seg = [math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(pts))]
    tot = sum(seg)
    out = []
    for k in range(n):
        d, i = tot * k / n, 0
        while i < len(seg) - 1 and d > seg[i]:
            d -= seg[i]
            i += 1
        t = d / seg[i]
        out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t))
    return out


def hz_human_connectome():
    cv = Canvas(4126)
    K.interior(cv, '#05060c', '#1a1d34', cx=0.5, cy=0.5)
    outline = [(0.125, 0.53), (0.14, 0.42), (0.20, 0.31), (0.31, 0.235), (0.46, 0.20), (0.62, 0.215), (0.76, 0.28), (0.85, 0.39), (0.875, 0.52),
               (0.83, 0.62), (0.72, 0.655), (0.60, 0.66), (0.50, 0.70), (0.38, 0.735), (0.28, 0.715), (0.255, 0.65), (0.30, 0.60), (0.22, 0.615), (0.15, 0.59)]
    brain = np.clip((blur(poly(outline), 0.018) - 0.5) * 6 + 0.5, 0, 1)
    cereb = rot(ell(0.715, 0.715, 0.13, 0.085), -12, 0.715, 0.715)
    stem = poly([(0.52, 0.62), (0.615, 0.62), (0.638, 0.865), (0.578, 0.865)], soft=1.5)
    allm = union(brain, cereb, stem)
    cv.glow(allm, '#4a5ad0', 0.035, 0.45)
    cv.flat(allm, '#0d1026', 0.94)
    cv.add('#8a9aff', allm * (1 - np.clip((blur(allm, 0.012) - 0.5) * 4 + 0.5, 0, 1)) * 0.7)

    def tract(cs, w, col, clip, glow=0.5):
        m = curves(cs, w) * clip
        cv.glow(m, col, 0.008, glow)
        cv.over(lighten(col, 0.25), m * 0.95)
    B0 = (0.60, 0.855)
    fan = []
    for k in range(15):
        a = math.radians(192 + 156 * k / 14.0)
        E = (0.50 + 0.39 * math.cos(a), 0.50 + 0.31 * math.sin(a))
        fan.append([B0] + bez((0.565, 0.66), (0.50 + 0.13 * math.cos(a), 0.55 + 0.05 * math.sin(a)), E))
    tract(fan[::2], 0.007, '#4a7aff', allm)
    tract(fan[1::2], 0.007, '#9a5aff', allm)
    assoc = [bez((0.50 - 0.36 * r, 0.54), (0.50, 0.50 - 0.62 * r), (0.50 + 0.37 * r, 0.54)) for r in (0.5, 0.68, 0.86)]
    assoc += [bez((0.27, 0.70), (0.50, 0.72), (0.85, 0.50)), bez((0.29, 0.665), (0.52, 0.655), (0.83, 0.57)), bez((0.31, 0.69), (0.21, 0.63), (0.16, 0.50))]
    assoc += [bez((0.44, 0.47 + 0.035 * i), (0.27, 0.40 + 0.05 * i), (0.135, 0.47 + 0.035 * i)) for i in range(3)]
    tract(assoc, 0.009, '#3fe070', brain)
    tract([bez((0.275, 0.705 - 0.014 * i), (0.45, 0.74 - 0.03 * i), (0.67, 0.665 - 0.03 * i)) for i in range(4)], 0.008, '#b8f04a', brain, 0.4)      # temporal lobe
    tract([bez((0.47, 0.60), (0.30, 0.625 - 0.03 * i), (0.135, 0.57 - 0.035 * i)) for i in range(4)], 0.008, '#3fe0b0', brain, 0.4)               # frontal lobe
    tract([bez((0.34, 0.51), (0.48, 0.34), (0.63, 0.51))], 0.018, '#ff4a4a', brain, 0.6)
    tract([bez((0.40 + 0.045 * i, 0.43 - 0.012 * (2 - abs(i - 2))), (0.39 + 0.05 * i, 0.33), (0.36 + 0.06 * i, 0.245)) for i in range(5)], 0.007, '#ff6a5a', brain, 0.4)
    rs = _resample(outline, 34)
    ufib = {'#ffb03a': [], '#ffe04a': [], '#ff5ac8': []}
    keys = list(ufib)
    inw = lambda p, f: (p[0] + (0.50 - p[0]) * f, p[1] + (0.47 - p[1]) * f)
    for k in range(len(rs)):
        a, b = rs[k], rs[(k + 1) % len(rs)]
        ufib[keys[k % 3]].append(bez(inw(a, 0.06), inw(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 0.26), inw(b, 0.06), 8))
    for c, cs in ufib.items():
        tract(cs, 0.007, c, brain, 0.4)
    tract([bez((0.60, 0.70 + 0.012 * i), (0.71, 0.60 + 0.045 * i), (0.845, 0.715 + 0.008 * i)) for i in range(5)], 0.007, '#4ae0e0', cereb)
    tract([[(0.545 + 0.02 * i, 0.63), (0.587 + 0.015 * i, 0.865)] for i in range(4)], 0.007, '#4a7aff', stem)
    return fin(cv, 'gold', 'gold')


def spaceplane(cv, cx, cy, s, col='#f4f6f8'):
    """Generic twin-tail rocket-plane seen from the side and slightly above, nose RIGHT; s = length."""
    acc = '#d8402c'
    cv.shape(poly([(cx + s * 0.04, cy - s * 0.05), (cx - s * 0.26, cy - s * 0.055), (cx - s * 0.44, cy - s * 0.16), (cx - s * 0.30, cy - s * 0.165)]), darken(col, 0.16), bevel=0.008, shadow=0.15)
    cv.shape(poly([(cx - s * 0.33, cy - s * 0.16), (cx - s * 0.50, cy - s * 0.36), (cx - s * 0.42, cy - s * 0.36), (cx - s * 0.26, cy - s * 0.165)]), acc, bevel=0.008, shadow=0.15)
    thin(cv, lines([((cx + s * 0.20, cy + s * 0.06), (cx + s * 0.20, cy + s * 0.15)), ((cx - s * 0.18, cy + s * 0.07), (cx - s * 0.18, cy + s * 0.15))], 0.007), '#3a4048', sh=0.1)
    cv.shape(ells([(cx + s * 0.20, cy + s * 0.16, s * 0.028, s * 0.028), (cx - s * 0.18, cy + s * 0.16, s * 0.032, s * 0.032)]), '#1c1c20', bevel=0.005, shadow=0.15, gloss=0.3)
    cv.shape(poly([(cx - s * 0.30, cy - s * 0.05), (cx - s * 0.40, cy - s * 0.075), (cx - s * 0.40, cy + s * 0.075), (cx - s * 0.30, cy + s * 0.05)]), '#3a3f48', bevel=0.008, shadow=0.1)
    fus = union(ell(cx + s * 0.12, cy, s * 0.36, s * 0.105), rect(cx - s * 0.32, cy - s * 0.085, cx + s * 0.05, cy + s * 0.085))
    cv.shape(fus, col, bevel=s * 0.06, depth=1.5, gloss=0.7)
    cv.flat(band(cy + s * 0.045, cy + s * 0.2) * fus, acc, 0.85)
    ports = [(cx + s * (0.0 + 0.085 * i), cy - s * 0.03, s * 0.024, s * 0.024) for i in range(4)] + [(cx + s * (0.04 + 0.085 * i), cy + s * 0.015, s * 0.02, s * 0.02) for i in range(3)]
    cv.over('#1f3a5c', ells(ports + [(cx + s * 0.385, cy - s * 0.02, s * 0.04, s * 0.026)]) * 0.92)
    cv.shape(poly([(cx + s * 0.10, cy + s * 0.04), (cx - s * 0.30, cy + s * 0.035), (cx - s * 0.52, cy + s * 0.17), (cx - s * 0.26, cy + s * 0.18)]), lighten(col, 0.02), bevel=0.01, gloss=0.4, shadow=0.25)
    cv.shape(poly([(cx - s * 0.40, cy + s * 0.175), (cx - s * 0.60, cy - s * 0.09), (cx - s * 0.52, cy - s * 0.10), (cx - s * 0.30, cy + s * 0.17)]), acc, bevel=0.008, shadow=0.2)


def hz_spaceport_america():
    cv = Canvas(4127)
    sky2(cv, '#2a5fb8', '#f3d9a8', '#fff2d8', horizon=0.60, clouds=0.25)
    K.mountains(cv, 0.61, '#a06a50', n=3, height=0.10, snow=False)
    K.land(cv, '#c98a52', 0.60, haze_col='#f3d9a8', haze=0.4)
    tcx, tb = 0.46, 0.672
    up = band(-1, tb + 0.003)
    cv.shape(ell(tcx, tb, 0.47, 0.185) * up, '#9a5c3c', bevel=0.06, depth=1.3, gloss=0.25)                 # low earth-coloured shell
    cv.mul(arc(tcx, tb, 0.37, 0.146, 190, 350, 0.006) * up, 0.25)
    lens = inter(ell(tcx, tb + 0.07, 0.33, 0.18), ell(tcx, tb - 0.15, 0.40, 0.165)) * up
    cv.shape(np.clip(blur(lens, 0.012) * 1.6, 0, 1) * up, '#5a3424', bevel=0.01, gloss=0.1, shadow=0, outline=0.3)   # shaded brow
    cv.shape(lens, '#4f9ad8', bevel=0.012, gloss=0.8, shadow=0, outline=0.45)
    cv.mul(lines([((tcx - 0.30 + 0.04 * i, tb - 0.13), (tcx - 0.30 + 0.04 * i, tb)) for i in range(16)], 0.004) * lens, 0.35)
    cv.add('#ffffff', ell(tcx - 0.08, tb - 0.07, 0.12, 0.018, soft=4.0) * lens * 0.4)
    cv.shape(rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.94), '#7c7f86', bevel=0.008, shadow=0.15, outline=0.3)
    cv.flat(band(0.708, 0.716), '#efe9d6', 0.6)
    cv.flat(rects([(XMIN + 0.16 * i, 0.905, XMIN + 0.16 * i + 0.09, 0.918) for i in range(int((XMAX - XMIN) / 0.16) + 1)]), '#f4f0e0', 0.85)
    cv.mul(ell(0.53, 0.905, 0.30, 0.016, soft=5.0), 0.35)
    spaceplane(cv, 0.57, 0.795, 0.60)
    return fin(cv, 'gold', 'gold')


def _printer(cv, x0, base, s, plastic='#3fa0e0', part='#ff8a2c'):
    """Open-frame (rod cube) 3D printer printing a gear; s = frame width."""
    rod = '#dfe5ec'
    dx, dy = 0.15 * s, -0.11 * s
    h = 1.02 * s
    lw = max(0.009, 0.034 * s)
    F = [(x0, base), (x0 + s, base), (x0 + s, base - h), (x0, base - h)]
    Bk = [(x + dx, y + dy) for x, y in F]
    thin(cv, lines([(Bk[i], Bk[(i + 1) % 4]) for i in range(4)], lw), darken(rod, 0.25), sh=0.15, ol=0.4, ow=0.005)
    bed = poly([(x0 + 0.05 * s, base - 0.10 * s), (x0 + 0.93 * s, base - 0.10 * s), (x0 + 1.07 * s, base - 0.20 * s), (x0 + 0.19 * s, base - 0.20 * s)])
    cv.shape(bed, '#3a3f48', bevel=0.006, gloss=0.5, shadow=0.25)
    gx, gy, gr = x0 + 0.56 * s, base - 0.17 * s, 0.25 * s
    gm = squash(K.gear(gx, gy, gr, 9, hole=0.3), gy, 0.42)
    cv.shape(shift(gm, 0, 0.044 * s), darken(part, 0.35), bevel=0.004, shadow=0.2, outline=0.4)
    cv.shape(gm, part, bevel=0.006, gloss=0.5, shadow=0, outline=0.4, ow=0.006)
    ry = base - 0.55 * s
    thin(cv, lines([((x0 + dx / 2, ry), (x0 + s + dx / 2, ry)), ((x0 + dx / 2, ry + 0.05 * s), (x0 + s + dx / 2, ry + 0.05 * s))], lw * 0.8), rod, sh=0.15, ol=0.4, ow=0.005)
    cx_ = x0 + 0.56 * s
    cv.shape(poly([(cx_ - 0.03 * s, ry + 0.10 * s), (cx_ + 0.03 * s, ry + 0.10 * s), (cx_, base - 0.24 * s)]), '#d9b85a', bevel=0.004, gloss=0.7, shadow=0.1)
    cv.shape(rrect(cx_ - 0.11 * s, ry - 0.07 * s, cx_ + 0.11 * s, ry + 0.11 * s, 0.02 * s), plastic, bevel=0.012, gloss=0.5)
    cv.glow(ell(cx_, base - 0.235 * s, 0.024 * s), '#ffb040', 0.015, 0.8)
    thin(cv, lines([(F[i], F[(i + 1) % 4]) for i in range(4)] + [(F[i], Bk[i]) for i in range(4)], lw), rod, sh=0.2, ol=0.45, ow=0.006)
    c = 0.06 * s
    cv.shape(rects([(x - c, y - c, x + c, y + c) for x, y in F + Bk]), plastic, bevel=0.006, gloss=0.5, shadow=0.15, outline=0.4, ow=0.005)
    sx, sy, sr = x0 + 0.80 * s, base - h - 0.13 * s, 0.13 * s
    thin(cv, line([(sx - sr, sy), (cx_ + 0.04 * s, ry - 0.07 * s)], 0.005), part, sh=0, ol=0.3, ow=0.004)
    cv.shape(ell(sx, sy, sr), part, bevel=0.012, gloss=0.5)
    cv.shape(ell(sx, sy, sr * 0.42), '#2a2e36', bevel=0.006, shadow=0, gloss=0.3)


def hz_reprap_project():
    cv = Canvas(4128)
    K.interior(cv, '#18202e', '#44597c', cx=0.5, cy=0.35)
    cv.shape(rect(XMIN - 0.1, 0.80, XMAX + 0.1, 1.06), '#b9a98a', bevel=0.012, shadow=0.3)
    if WIDE:
        _printer(cv, -0.20, 0.835, 0.19)
        _printer(cv, 1.02, 0.835, 0.19)
    _printer(cv, 0.685, 0.80, 0.20)
    _printer(cv, 0.085, 0.915, 0.52)
    return fin(cv, 'gold', 'gold')


def arrow(x, y, s, ang):
    """Mask of a small arrowhead at (x, y) pointing along ang (degrees clockwise from +x)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    return poly([P(s, 0), P(-s * 0.7, -s * 0.8), P(-s * 0.7, s * 0.8)])


def hz_kalundborg_symbiosis():
    cv = Canvas(4129)
    K.sky(cv, 'day', horizon=0.20, clouds=0.4)
    K.sea(cv, '#3f8ac0', 0.20, waves=0.3)
    K.hills(cv, 0.30, '#5faa4a', 0.03, seed_scale=2)
    fld = [(-0.18, 0.42, 0.10, '#8fc85a'), (0.86, 0.40, 0.08, '#e6d85a'), (0.10, 0.90, 0.09, '#e6d85a'), (0.90, 0.90, 0.08, '#8fc85a'), (1.16, 0.70, 0.12, '#e6d85a'), (-0.14, 0.76, 0.10, '#7fbf52')]
    for x, y, s, c in fld:
        cv.over(c, rot(rect(x - s, y - s * 0.4, x + s, y + s * 0.4, soft=1.5), 12, x, y) * 0.6)
    if WIDE:
        for x, y, s in ((-0.10, 0.60, 0.14), (1.10, 0.52, 0.13), (1.17, 0.92, 0.16), (-0.19, 0.95, 0.15)):
            K.tree(cv, x, y, s)
    # the closed loop: four pipes, each carrying one plant's by-product to the next
    cx, cy, rx, ry = 0.5, 0.645, 0.30, 0.20
    segs = [(270, 360, '#e04a3a'), (0, 90, '#f2c63c'), (90, 180, '#3f90e8'), (180, 270, '#eef1f4')]
    for a0, a1, c in segs:
        cv.shape(arc(cx, cy, rx, ry, a0, a1, 0.028), c, bevel=0.009, gloss=0.5, shadow=0.3)
    for a0, a1, c in segs:
        am = math.radians((a0 + a1) / 2.0)
        ax, ay = cx + rx * math.cos(am), cy + ry * math.sin(am)
        cv.shape(arrow(ax, ay, 0.036, math.degrees(math.atan2(ry * math.cos(am), -rx * math.sin(am)))), lighten(c, 0.35), bevel=0.006, shadow=0.2, outline=0.7, ow=0.006)
    K.tree(cv, 0.455, 0.715, 0.15)
    K.tree(cv, 0.555, 0.685, 0.12, leaf='#3f9a4a')
    # power station (top)
    X.cooling_tower(cv, 0.425, 0.505, 0.165)
    K.puff(cv, 0.585, 0.175, 0.04, n=3, drift=(0.03, -0.03), a=0.7)
    stack = rect(0.565, 0.20, 0.593, 0.42)
    cv.shape(stack, '#eef0f0', bevel=0.008)
    cv.flat(union(band(0.20, 0.235), band(0.28, 0.315)) * stack, '#d8402c', 0.9)
    cv.shape(rect(0.475, 0.405, 0.615, 0.505), '#b4bac2', bevel=0.012)
    windows(cv, 0.485, 0.605, 0.43, 0.48, 4, 1, col='#ffe9a0', wf=0.5, hf=0.8)
    # refinery (right): column with flare, storage spheres
    K.flame(cv, 0.83, 0.50, 0.075)
    cv.shape(rect(0.815, 0.50, 0.845, 0.70), '#c9d0d8', bevel=0.01, gloss=0.5)
    cv.mul(rects([(0.815, 0.545 + 0.045 * i, 0.845, 0.553 + 0.045 * i) for i in range(3)]), 0.3)
    K.tank(cv, 0.765, 0.735, 0.15)
    K.tank(cv, 0.875, 0.725, 0.115)
    # factory (bottom)
    cv.shape(rect(0.395, 0.80, 0.605, 0.90), '#eef0f0', bevel=0.012)
    cv.shape(union(*[poly([(0.395 + 0.07 * i, 0.805), (0.395 + 0.07 * i, 0.745), (0.465 + 0.07 * i, 0.805)]) for i in range(3)]), '#3f6fb0', bevel=0.008, shadow=0.1)
    windows(cv, 0.405, 0.595, 0.83, 0.875, 5, 1, col='#39485e', wf=0.5, hf=0.8)
    # greenhouse and fish pond (left)
    gh = poly([(0.115, 0.69), (0.115, 0.625), (0.195, 0.575), (0.275, 0.625), (0.275, 0.69)])
    cv.shape(gh, '#aee6e0', bevel=0.012, gloss=0.8)
    cv.over('#ffffff', lines([((0.155, 0.60), (0.155, 0.69)), ((0.195, 0.575), (0.195, 0.69)), ((0.235, 0.60), (0.235, 0.69)), ((0.115, 0.645), (0.275, 0.645))], 0.004) * gh * 0.8)
    cv.shape(ell(0.165, 0.745, 0.055, 0.022), '#3f8fe0', bevel=0.008, depth=-0.8, gloss=0.4, shadow=0, outline=0.5)
    return fin(cv, 'gold', 'gold')


def hz_osiris_rex():
    cv = Canvas(4130)
    K.space(cv, '#060814', neb='#2a2440', nstars=60)
    acx, acy, ar = 0.40, 1.13, 0.57
    K.planet(cv, acx, acy, ar, 'callisto', base='#4a443c')
    for _ in range(34):
        a = math.radians(205 + 130 * cv.rng.random())
        d = ar * (0.72 + 0.29 * cv.rng.random())
        x, y = acx + d * math.cos(a), acy + d * math.sin(a)
        s = 0.014 + 0.03 * cv.rng.random() ** 2
        cv.shape(regpoly(x, y, s, int(cv.rng.integers(5, 8)), rot=cv.rng.random() * 3), mix('#3a352e', '#7a7064', cv.rng.random()), bevel=s * 0.5, gloss=0.1, shadow=0.3, sh_off=(0.004, 0.006), sh_blur=0.006)
    bx, by = 0.63, 0.27
    for sgn in (-1, 1):
        pcx = bx + sgn * 0.205
        R_ = lambda m, sgn=sgn: rot(m, sgn * 14, bx, by)
        thin(cv, R_(line([(bx, by), (pcx, by)], 0.01)), '#8a949e', sh=0.1)
        pm = R_(rect(pcx - 0.095, by - 0.085, pcx + 0.095, by + 0.085))
        cv.shape(pm, '#27408f', bevel=0.01, gloss=0.6, shadow=0.3)
        gridm = union(lines([((pcx - 0.095 + 0.0475 * i, by - 0.085), (pcx - 0.095 + 0.0475 * i, by + 0.085)) for i in range(1, 4)], 0.004),
                      lines([((pcx - 0.095, by - 0.028), (pcx + 0.095, by - 0.028)), ((pcx - 0.095, by + 0.028), (pcx + 0.095, by + 0.028))], 0.004))
        cv.over('#8fb0ff', R_(gridm) * pm * 0.6)
    hx, hy = 0.475, 0.562
    arm = line([(bx - 0.02, by + 0.06), (0.55, 0.43), (hx, hy - 0.012)], 0.014)
    thin(cv, arm, '#c9d0d8', sh=0.2)
    cv.shape(ell(0.55, 0.43, 0.014), '#8a949e', bevel=0.006, gloss=0.6, shadow=0)
    cv.shape(rrect(bx - 0.07, by - 0.06, bx + 0.07, by + 0.075, 0.012), '#d9a83a', bevel=0.016, gloss=0.6)
    cv.mul(rects([(bx - 0.07, by - 0.005, bx + 0.07, by + 0.003), (bx - 0.005, by - 0.06, bx + 0.003, by + 0.075)]), 0.3)
    cv.shape(ell(bx + 0.03, by + 0.035, 0.026), '#f2f0ea', bevel=0.012, gloss=0.5, shadow=0.15)
    cv.shape(ell(bx, by - 0.082, 0.075, 0.028), '#f4f6f8', bevel=0.012, gloss=0.5)
    thin(cv, line([(bx, by - 0.085), (bx, by - 0.125)], 0.006), '#aab4be', sh=0)
    cv.add('#d8c8b0', ell(hx, hy, 0.085, 0.04, soft=7.0) * 0.4)
    for _ in range(16):
        a = math.radians(200 + 140 * cv.rng.random())
        d = 0.03 + 0.09 * cv.rng.random()
        cv.add('#f0e6d0', ell(hx + d * math.cos(a), hy + d * math.sin(a) * 0.8, 0.005, soft=1.0) * 0.9)
    cv.shape(ell(hx, hy - 0.006, 0.045, 0.016), '#e6eaee', bevel=0.008, gloss=0.7, shadow=0.2)
    if WIDE:
        K.planet(cv, 1.12, 0.22, 0.012, 'earth')
        cv.shape(regpoly(-0.12, 0.30, 0.03, 6, rot=0.4), '#5a5248', bevel=0.014, gloss=0.1)
    return fin(cv, 'gold', 'gold')


def hz_ligo():
    cv = Canvas(4131)
    sky2(cv, '#090e2e', '#4a5a9a', '#6a78b8', horizon=0.54, clouds=0.12)
    K.stars(cv, 70, region=lambda x, y: y < 0.5)
    sx, sy = 0.56, 0.21
    for i, r in enumerate((0.07, 0.14, 0.22, 0.31, 0.41, 0.52)):
        cv.add('#9fc0ff', blur(ring(sx, sy, r, r * 0.62, 0.013), 0.004) * (0.6 - 0.08 * i) * (YN < 0.54))
    pair = [(sx - 0.016, sy, 0.009, 0.009), (sx + 0.016, sy + 0.004, 0.007, 0.007)]
    cv.glow(ells(pair), '#ffffff', 0.02, 1.0)
    cv.over('#ffffff', ells(pair))
    K.land(cv, '#57523c', 0.54, haze_col='#4a5a9a', haze=0.35)
    bush = [(randx(cv.rng), 0.58 + 0.40 * cv.rng.random() ** 0.7) for _ in range(int(50 * (XMAX - XMIN)))]
    cv.mul(ells([(x, y, 0.006 + 0.03 * (y - 0.55), 0.003 + 0.012 * (y - 0.55)) for x, y in bush], soft=1.5), 0.3)
    for sgn in (-1, 1):
        S, Fp = (0.5 + sgn * 0.05, 0.79), (0.5 + sgn * 0.46, 0.553)
        side = poly([(S[0], S[1] - 0.008), Fp, (Fp[0], Fp[1] + 0.007), (S[0], S[1] + 0.058)])
        topf = poly([(S[0], S[1] - 0.058), (Fp[0], Fp[1] - 0.007), Fp, (S[0], S[1] - 0.008)])
        cv.shape(side, '#8a94a2', bevel=0.006, shadow=0.3, outline=0.4)
        cv.shape(topf, '#e3e7ec', bevel=0.006, shadow=0, outline=0.4)
        jm = lines([((S[0] + (Fp[0] - S[0]) * t, S[1] - 0.07), (S[0] + (Fp[0] - S[0]) * t, S[1] + 0.07)) for t in (0.14, 0.28, 0.44, 0.62, 0.82)], 0.005)
        cv.mul(jm * union(side, topf), 0.3)
        cv.add('#7fffd0', blur(line([(S[0], S[1] - 0.032), (Fp[0], Fp[1] - 0.003)], 0.006), 0.004) * 0.55)
        mx, my = (S[0] + Fp[0] * 1.3) / 2.3, (S[1] + Fp[1] * 1.3) / 2.3
        cv.shape(rect(mx - 0.022, my - 0.04, mx + 0.022, my + 0.012), '#e6eaee', bevel=0.008, shadow=0.2)
        cv.shape(rect(Fp[0] - 0.02, Fp[1] - 0.024, Fp[0] + 0.02, Fp[1] + 0.006), '#e6eaee', bevel=0.006, shadow=0.15)
    cv.shape(rect(0.60, 0.80, 0.735, 0.905), '#c9ced6', bevel=0.012)
    cv.shape(rect(0.355, 0.725, 0.645, 0.905), '#e6eaee', bevel=0.014)
    cv.shape(rect(0.43, 0.635, 0.57, 0.745), '#f2f4f6', bevel=0.012)
    cv.flat(rects([(0.355, 0.725, 0.645, 0.75), (0.43, 0.635, 0.57, 0.655), (0.60, 0.80, 0.735, 0.818)]), '#3f6fd0', 0.9)
    cv.flat(rects([(0.47, 0.82, 0.53, 0.905)]), '#39424e', 0.95)
    windows(cv, 0.37, 0.46, 0.79, 0.84, 2, 1, col='#ffe9a0', wf=0.55, hf=0.8)
    windows(cv, 0.54, 0.63, 0.79, 0.84, 2, 1, col='#ffe9a0', wf=0.55, hf=0.8)
    return fin(cv, 'gold', 'gold')


def scissors(cv, px, py, L, ang, opening=28.0, blade='#dfe5ea', handle='#e8452c'):
    """Scissors with the pivot at (px, py), blades pointing along ang (degrees counter-clockwise from +x)."""
    for sgn in (1, -1):
        bl = poly([(px - L * 0.04, py - sgn * L * 0.05), (px + L * 0.58, py), (px - L * 0.04, py + sgn * L * 0.03)])
        hd = union(line([(px, py), (px - L * 0.27, py + sgn * L * 0.07)], L * 0.05), ring(px - L * 0.38, py + sgn * L * 0.10, L * 0.10, L * 0.075, L * 0.045))
        r = ang + sgn * opening / 2.0
        cv.shape(rot(hd, r, px, py), handle, bevel=0.008, gloss=0.5, shadow=0.25)
        cv.shape(rot(bl, r, px, py), blade, bevel=0.008, gloss=0.8, shadow=0.25)
    cv.shape(ell(px, py, L * 0.035), '#8a949e', bevel=0.006, gloss=0.7, shadow=0)


def helix_part(x0, x1, cy, A, wl, n=48):
    p1, p2 = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        d = A * math.sin(2 * math.pi * x / wl)
        p1.append((x, cy + d))
        p2.append((x, cy - d))
    step = max(2, int(round(n / max(1.0, (x1 - x0) / wl * 6))))
    rg = [(p1[i], p2[i]) for i in range(step // 2, n, step)]
    return p1, p2, rg


def hz_crispr_toolkit():
    cv = Canvas(4132)
    K.interior(cv, '#0a2026', '#2b6c72', cx=0.5, cy=0.5)
    A, wl = 0.085, 0.30
    R_ = lambda m: rot(m, 24, 0.5, 0.5)

    def draw(x0, x1, c1, c2, rung, dy=0.0, glow=None):
        p1, p2, rg = helix_part(x0, x1, 0.5 + dy, A, wl)
        s1, s2 = R_(line(p1, 0.034)), R_(line(p2, 0.034))
        if glow:
            cv.glow(union(s1, s2), glow, 0.03, 0.8)
        cv.shape(R_(lines(rg, 0.010)), rung, bevel=0.003, shadow=0.1, outline=0.3, ow=0.005)
        cv.shape(s1, c1, bevel=0.012, gloss=0.6)
        cv.shape(s2, c2, bevel=0.012, gloss=0.6)
    draw(XMIN - 0.2, 0.37, '#a070ff', '#4ad8e8', '#e8f0f4')
    draw(0.63, XMAX + 0.2, '#a070ff', '#4ad8e8', '#e8f0f4')
    cv.add('#ffffff', R_(lines([((0.375, 0.42), (0.375, 0.58)), ((0.625, 0.42), (0.625, 0.58))], 0.006)) * 0.5)        # fresh cut ends
    draw(0.41, 0.59, '#ffd84a', '#ff9a3a', '#fff6d0', dy=-0.175, glow='#ffe07a')
    for x in (0.45, 0.55):
        cv.shape(R_(arrow(x, 0.415, 0.022, 90)), '#fff0a0', bevel=0.004, shadow=0.15, outline=0.5, ow=0.005)
    scissors(cv, 0.725, 0.665, 0.40, 113)
    return fin(cv, 'gold', 'gold')


def hz_world_wide_web():
    cv = Canvas(4133)
    K.space(cv, '#070b24', neb='#1f3a7a', nstars=40)
    gx, gy, gr = 0.43, 0.44, 0.30
    K.planet(cv, gx, gy, gr, 'earth')
    nd = [(-0.55, -0.35), (0.1, -0.62), (0.62, -0.25), (-0.2, 0.05), (0.42, 0.38), (-0.5, 0.5), (0.02, 0.72), (-0.82, 0.1), (0.3, -0.1)]
    pts = [(gx + x * gr, gy + y * gr) for x, y in nd]
    lk = [(0, 1), (1, 2), (0, 3), (3, 4), (2, 4), (3, 5), (5, 6), (4, 6), (0, 7), (7, 5), (1, 8), (8, 4), (8, 2), (3, 8)]
    cs = []
    for i, j in lk:
        mx, my = (pts[i][0] + pts[j][0]) / 2, (pts[i][1] + pts[j][1]) / 2
        cs.append(bez(pts[i], (mx + (mx - gx) * 0.45, my + (my - gy) * 0.45), pts[j], 10))
    mon = (0.64, 0.535)
    cs.append(bez(pts[4], (0.62, 0.50), mon, 8))
    lm = curves(cs, 0.008)
    cv.glow(lm, '#7fe0ff', 0.015, 0.8)
    cv.over('#d8f8ff', lm * 0.95)
    nm = ells([(x, y, 0.02, 0.02) for x, y in pts])
    cv.glow(nm, '#ffe07a', 0.025, 0.9)
    cv.shape(nm, '#fff0a8', bevel=0.01, gloss=0.8, shadow=0, outline=0.4, ow=0.005)
    # early workstation
    cv.shape(rrect(0.60, 0.815, 0.915, 0.87, 0.012), '#b9b3a4', bevel=0.012, gloss=0.3)
    cv.shape(rect(0.72, 0.775, 0.80, 0.82), '#9a9486', bevel=0.008, shadow=0.1)
    cv.shape(rrect(0.60, 0.515, 0.915, 0.785, 0.025), '#cfc8b8', bevel=0.02, gloss=0.3, shadow=0.45)
    scr = rrect(0.635, 0.55, 0.88, 0.75, 0.015)
    cv.shape(scr, '#f2f6f8', bevel=0.01, depth=-0.8, shadow=0, gloss=0, outline=0.5)
    cv.flat(rect(0.635, 0.55, 0.88, 0.583) * scr, '#8a96a8', 0.95)
    cv.flat(rects([(0.655, 0.605, 0.80, 0.622), (0.655, 0.645, 0.76, 0.662), (0.655, 0.685, 0.83, 0.702), (0.655, 0.72, 0.74, 0.735)]) * scr, '#2f5fd0', 0.95)
    cv.flat(rect(0.80, 0.635, 0.862, 0.672) * scr, '#5fb86a', 0.95)
    cv.shape(poly([(0.615, 0.885), (0.895, 0.885), (0.925, 0.928), (0.59, 0.928)]), '#c4bdac', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.mul(rects([(0.625 + 0.03 * i, 0.895, 0.647 + 0.03 * i, 0.918) for i in range(9)], soft=0.5), 0.3)
    return fin(cv, 'gold', 'gold')


# ============================================================== HN : Information-era buildings
def jet_side(cv, cx, cy, s, col='#9aa4b0', ang=0.0):
    """Sleek delta-winged jet in side view, nose RIGHT; s = length."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    cv.shape(R_(poly([(cx - s * 0.20, cy - s * 0.045), (cx - s * 0.46, cy - s * 0.23), (cx - s * 0.38, cy - s * 0.23), (cx - s * 0.08, cy - s * 0.05)])), darken(col, 0.15), bevel=0.008, shadow=0.15)
    fus = poly([(cx + s * 0.52, cy + s * 0.012), (cx + s * 0.26, cy - s * 0.05), (cx - s * 0.36, cy - s * 0.055), (cx - s * 0.5, cy - s * 0.025),
                (cx - s * 0.5, cy + s * 0.03), (cx + s * 0.22, cy + s * 0.055)], soft=1.2)
    cv.shape(R_(fus), col, bevel=s * 0.035, depth=1.4, gloss=0.6)
    cv.shape(R_(poly([(cx + s * 0.30, cy - s * 0.045), (cx + s * 0.20, cy - s * 0.085), (cx + s * 0.08, cy - s * 0.085), (cx + s * 0.02, cy - s * 0.052)])),
             '#2f4a6a', bevel=0.006, gloss=0.8, shadow=0, outline=0.4, ow=0.005)
    cv.shape(R_(poly([(cx + s * 0.12, cy + s * 0.02), (cx - s * 0.38, cy + s * 0.015), (cx - s * 0.50, cy + s * 0.10), (cx - s * 0.24, cy + s * 0.095)])), darken(col, 0.22), bevel=0.008, gloss=0.3, shadow=0.2)


def hz_radar_signature_range():
    cv = Canvas(4134)
    sky2(cv, '#4f97d8', '#f6e6c4', '#fff6e0', horizon=0.76, clouds=0.15)
    K.mountains(cv, 0.77, '#c09a72', n=3, height=0.09, snow=False)
    K.land(cv, '#dcb878', 0.77, haze_col='#f6e6c4', haze=0.4)
    cv.shape(ell(0.38, 0.89, 0.22, 0.032), '#bdb8ac', bevel=0.006, shadow=0.1)
    for r in (0.20, 0.29, 0.38, 0.47):
        m = arc(0.80, 0.685, r, r, 208, 250, 0.010)
        cv.add('#fff6c8', blur(m, 0.003) * 0.75)
    cv.shape(poly([(0.30, 0.89), (0.43, 0.89), (0.478, 0.345), (0.456, 0.34)]), '#e9edf0', bevel=0.014, gloss=0.5)
    jet_side(cv, 0.45, 0.30, 0.58, ang=-7)
    X.dish(cv, 0.80, 0.89, 0.36, ang=32)
    return fin(cv, 'steel')


def hz_plasma_physics_lab():
    cv = Canvas(4135)
    K.interior(cv, '#12101c', '#3c3458', cx=0.5, cy=0.45)
    cv.shape(rect(XMIN - 0.1, 0.845, XMAX + 0.1, 1.06), '#4a4e5a', bevel=0.012, shadow=0.3)
    cxs, cys, r = 0.5, 0.47, 0.245
    copper = '#d0803c'
    cv.shape(rects([(0.165, 0.70, 0.205, 0.85), (0.795, 0.70, 0.835, 0.85)]), '#59606c', bevel=0.008)
    cv.shape(rects([(0.19, cys - 0.014, 0.40, cys + 0.014), (0.60, cys - 0.014, 0.81, cys + 0.014)]), '#c9d0d8', bevel=0.006, gloss=0.6, shadow=0.15)
    for sgn in (-1, 1):
        cm = ring(cxs + sgn * 0.315, cys, 0.05, 0.27, 0.058)
        cv.shape(cm, copper, bevel=0.018, gloss=0.6)
        cv.mul(union(ring(cxs + sgn * 0.315, cys, 0.062, 0.282, 0.004), ring(cxs + sgn * 0.315, cys, 0.038, 0.258, 0.004)) * cm, 0.25)
    cv.shape(poly([(0.39, 0.85), (0.44, 0.70), (0.56, 0.70), (0.61, 0.85)]), '#8a94a0', bevel=0.012)
    cv.shape(rect(cxs - 0.045, cys - r - 0.06, cxs + 0.045, cys - r + 0.03), '#aab4be', bevel=0.012, gloss=0.5)
    cv.shape(rect(cxs - 0.075, cys - r - 0.08, cxs + 0.075, cys - r - 0.05), '#c9d0d8', bevel=0.008, gloss=0.5)
    cv.glow(ell(cxs, cys, 0.15, 0.12), '#ff4ad8', 0.08, 0.8)
    glass = ell(cxs, cys, r)
    cv.shape(glass, '#231a3c', bevel=0.05, depth=1.2, gloss=0.35)
    cv.add('#ff3ad0', ell(cxs, cys, 0.18, 0.14, soft=12.0) * glass * 0.95)
    cv.add('#ffd8fa', ell(cxs, cys, 0.085, 0.06, soft=6.0) * glass * 0.95)
    cv.shape(rects([(cxs - r + 0.01, cys - 0.012, cxs - 0.10, cys + 0.012), (cxs + 0.10, cys - 0.012, cxs + r - 0.01, cys + 0.012)]) * glass, '#dfe5ea', bevel=0.005, gloss=0.7, shadow=0, outline=0.3, ow=0.004)
    cv.add('#cfe8ff', ring(cxs, cys, r - 0.008, r - 0.008, 0.012) * 0.45)
    cv.add('#ffffff', rot(ell(cxs - 0.11, cys - 0.125, 0.06, 0.022, soft=3.0), 40, cxs - 0.11, cys - 0.125) * 0.6)
    cv.shape(ell(cxs, cys - r - 0.125, 0.045), '#f2efe6', bevel=0.012, gloss=0.5, outline=0.6)
    cv.over('#c0392b', line([(cxs, cys - r - 0.125), (cxs + 0.025, cys - r - 0.15)], 0.007) * 0.95)
    return fin(cv, 'steel')


def hz_coilgun_proving_ground():
    cv = Canvas(4136)
    sky2(cv, '#161a40', '#9a5a78', '#d09ab0', horizon=0.80, clouds=0.35)
    K.stars(cv, 25, region=lambda x, y: y < 0.4)
    K.hills(cv, 0.79, '#3a3040', 0.02)
    K.land(cv, '#4a4038', 0.82, haze_col=None)
    cv.shape(rect(XMIN - 0.1, 0.88, XMAX + 0.1, 1.06), '#6a6660', bevel=0.008, shadow=0.2)
    bc = (0.46, 0.55)
    R_ = lambda m: rot(m, 16, bc[0], bc[1])
    stand = union(lines([((0.255, 0.88), (0.315, 0.61)), ((0.375, 0.88), (0.315, 0.61)), ((0.545, 0.88), (0.605, 0.53)), ((0.665, 0.88), (0.605, 0.53))], 0.016),
                  lines([((0.285, 0.75), (0.345, 0.75)), ((0.575, 0.72), (0.635, 0.72))], 0.009))
    thin(cv, stand, '#59636e', sh=0.25)
    cv.shape(rect(0.07, 0.77, 0.23, 0.885), '#3f5a7a', bevel=0.012)
    cv.flat(rects([(0.085, 0.79, 0.215, 0.805), (0.085, 0.82, 0.215, 0.835)]), '#f2c63c', 0.9)
    cab = curves([bez((0.12 + 0.03 * i, 0.77), (0.14 + 0.07 * i, 0.60 - 0.02 * i), (0.21 + 0.095 * i, 0.645 - 0.027 * i), 8) for i in range(3)], 0.009)
    cv.shape(cab, '#1c1c20', bevel=0.004, shadow=0.15, outline=0.3, ow=0.005)
    cv.shape(R_(rect(0.10, 0.525, 0.78, 0.575)), '#aab4be', bevel=0.02, depth=1.4, gloss=0.6)
    coils = R_(rects([(0.17 + 0.09 * i, 0.493, 0.225 + 0.09 * i, 0.607) for i in range(7)]))
    cv.shape(coils, '#d0803c', bevel=0.014, gloss=0.6, shadow=0.2)
    cv.mul(R_(lines([((0.17 + 0.09 * i + k, 0.493), (0.17 + 0.09 * i + k, 0.607)) for i in range(7) for k in (0.018, 0.037)], 0.004)) * coils, 0.3)
    cv.shape(R_(rrect(0.06, 0.498, 0.15, 0.602, 0.012)), '#59636e', bevel=0.014, gloss=0.4)
    mzx, mzy = 0.46 + 0.32 * math.cos(math.radians(16)), 0.55 - 0.32 * math.sin(math.radians(16))
    ux, uy = math.cos(math.radians(16)), -math.sin(math.radians(16))
    cv.add('#bfe6ff', blur(line([(mzx, mzy), (mzx + ux * 0.13, mzy + uy * 0.13)], 0.012), 0.006) * 0.8)
    sp = star(mzx + ux * 0.015, mzy + uy * 0.015, 0.085, n=8, inner=0.32, rot=0.3)
    cv.glow(sp, '#7fc8ff', 0.035, 1.0)
    cv.over('#eaf6ff', sp * 0.95)
    cv.shape(rot(poly([(mzx + 0.09, mzy - 0.012), (mzx + 0.135, mzy), (mzx + 0.09, mzy + 0.012)]), 16, mzx, mzy), '#2a2e36', bevel=0.004, shadow=0, gloss=0.5)
    return fin(cv, 'steel')


def hz_life_support_demonstrator():
    cv = Canvas(4137)
    K.interior(cv, '#0f1f1c', '#30605a', cx=0.5, cy=0.4)
    cv.shape(rect(XMIN - 0.1, 0.905, XMAX + 0.1, 1.06), '#39424a', bevel=0.01, shadow=0.25)
    air, water, nutr = '#dfe5ea', '#3f90e8', '#5fd06a'
    dr = line([(0.80, 0.42), (0.895, 0.42), (0.895, 0.79), (0.82, 0.79)], 0.036)
    cv.shape(dr, air, bevel=0.012, gloss=0.5)
    cv.mul(lines([((0.877, 0.47 + 0.035 * i), (0.913, 0.47 + 0.035 * i)) for i in range(9)], 0.004) * dr, 0.25)
    cv.shape(line([(0.20, 0.42), (0.105, 0.42), (0.105, 0.81), (0.22, 0.81)], 0.03), water, bevel=0.01, gloss=0.6)
    cv.shape(line([(0.43, 0.85), (0.63, 0.85)], 0.03), nutr, bevel=0.01, gloss=0.6)
    for (x, y, a, c) in ((0.895, 0.61, 90, air), (0.53, 0.85, 180, nutr), (0.105, 0.62, 270, water)):
        cv.shape(arrow(x, y, 0.034, a), lighten(c, 0.4), bevel=0.006, shadow=0.2, outline=0.7, ow=0.006)
    cv.shape(rects([(0.30, 0.60, 0.33, 0.91), (0.67, 0.60, 0.70, 0.91)]), '#59636e', bevel=0.008)
    mx0, mx1, my0, my1 = 0.165, 0.835, 0.215, 0.625
    cap = rrect(mx0, my0, mx1, my1, 0.20)
    cv.shape(cap, '#b9c4d0', bevel=0.02, gloss=0.5)
    inner = rrect(mx0 + 0.022, my0 + 0.022, mx1 - 0.022, my1 - 0.022, 0.18)
    cv.shape(inner, '#12302a', bevel=0.02, depth=-0.8, shadow=0, gloss=0, outline=0.3)
    cv.add('#d8ffd0', ell(0.5, 0.30, 0.26, 0.05, soft=8.0) * inner * 0.35)
    cv.over('#8a949e', rects([(0.24, 0.425, 0.76, 0.437), (0.21, 0.565, 0.79, 0.577)]) * inner * 0.9)
    greens = ['#4fc05a', '#3fa84a', '#6fd06a']
    for row, (y, xs) in enumerate(((0.425, np.linspace(0.29, 0.71, 6)), (0.565, np.linspace(0.27, 0.73, 7)))):
        for k, x in enumerate(xs):
            s = 0.05 + 0.012 * ((k + row) % 2)
            pm = ells([(x, y - s * 0.9, s * 0.5, s * 0.75), (x - s * 0.5, y - s * 0.55, s * 0.45, s * 0.5), (x + s * 0.5, y - s * 0.55, s * 0.45, s * 0.5)])
            cv.shape(pm * inner, greens[(k + row) % 3], bevel=0.01, gloss=0.3, shadow=0.2, sh_off=(0.004, 0.006), sh_blur=0.006)
            if (k + row) % 3 == 0:
                cv.flat(ells([(x + s * 0.2, y - s * 0.6, 0.011, 0.011), (x - s * 0.3, y - s * 0.95, 0.010, 0.010)]) * inner, '#e8452c', 0.95)
    cv.shape(rects([(0.385, my0, 0.40, my1), (0.60, my0, 0.615, my1)]) * cap, '#b9c4d0', bevel=0.005, gloss=0.5, shadow=0.15)
    cv.add('#ffffff', rrect(mx0 + 0.07, my0 + 0.04, mx1 - 0.07, my0 + 0.085, 0.02, soft=3.0) * inner * 0.22)
    for x in (0.26, 0.385):
        tk = rrect(x - 0.052, 0.69, x + 0.052, 0.91, 0.03)
        cv.shape(tk, '#9fd0f0', bevel=0.02, gloss=0.7)
        cv.over(water, tk * band(0.76, 1.0) * 0.9)
        cv.add('#ffffff', rect(x - 0.035, 0.71, x - 0.02, 0.89, soft=2.0) * tk * 0.4)
        cv.shape(rect(x - 0.058, 0.68, x + 0.058, 0.705), '#8a949e', bevel=0.006, shadow=0.1)
    cv.shape(rrect(0.62, 0.70, 0.86, 0.91, 0.015), '#c9d0d8', bevel=0.014, gloss=0.4)
    fan = ell(0.74, 0.805, 0.075)
    cv.shape(fan, '#262a32', bevel=0.012, depth=-0.8, shadow=0, gloss=0, outline=0.5)
    cv.over('#8a949e', union(*[rot(ell(0.74, 0.77, 0.018, 0.04), 90 * i + 20, 0.74, 0.805) for i in range(4)]) * fan * 0.95)
    cv.shape(ell(0.74, 0.805, 0.016), '#dfe5ea', bevel=0.006, gloss=0.7, shadow=0)
    cv.glow(ell(0.835, 0.725, 0.008), '#5aff8a', 0.012, 0.9)
    return fin(cv, 'steel')


# @@APPEND@@

ICONS = {k: v for k, v in list(globals().items()) if k.startswith('hz_') and callable(v)}

if __name__ == '__main__':
    from sheet import run
    run('icons_h4', 'h4', procs=6)
