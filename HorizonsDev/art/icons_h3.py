"""Horizons icons, batch H3: Renaissance (HR) and Industrial (HI) wonders and buildings.

One scene function per building; scene id = building type in lower case without 'building_'.
World Wonders finish with fin(cv, 'gold', 'gold'); ordinary buildings with 'bronze' (HR) / 'steel' (HI).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
import kit as K
import kit_extra as X
import kit_people as KP
import kit_scenery as KS

XL, XR = XMIN - 0.06, XMAX + 0.06      # safely beyond the picture edges


# ====================================================================== helpers
def D(cv, m, col, bevel=0.006, gloss=0.2, **kw):
    """Detail that sits ON another shape: no drop shadow, no outline unless asked for."""
    kw.setdefault('shadow', 0)
    kw.setdefault('outline', 0)
    cv.shape(m, col, bevel=bevel, gloss=gloss, **kw)


def wallfill(cv, top, bottom, y1=1.0, tex=0.18, scale=7):
    """Plain textured backdrop (interior wall)."""
    cv.fill(vgrad(top, bottom, 0.0, y1))
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - tex / 2 + tex * n[..., None]), 0, 1)


def lightpool(cv, x, y, r, col='#fff0c8', a=0.35):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** 2 * a)


def floorband(cv, y, col, edge=None, tex=0.14):
    """Full-width floor / table top from y down to the bottom."""
    g = vgrad(lighten(col, 0.14), darken(col, 0.42), y, 1.0)
    n = noise(cv.rng, 16, 2)
    g = np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1)
    m = band(y, 1.06)
    cv.mul(band(y - 0.03, y, 3.0), 0.25)
    cv.over((0.03, 0.03, 0.05), band(y - 0.006, y + 0.004) * 0.5)
    cv.over(g, m)
    if edge is not None:
        cv.shape(band(y, y + 0.024), edge, bevel=0.008, shadow=0, outline=0.3, gloss=0.3)


def groundband(cv, y, col, tex=0.25):
    """Full-width outdoor ground from y down (no dark edge line)."""
    g = vgrad(lighten(col, 0.12), darken(col, 0.38), y, 1.0)
    n = noise(cv.rng, 14, 3)
    cv.over(np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1), band(y, 1.06, 1.0))


def window(cv, cx, top, w, h, sky=('#9cc8f0', '#eaf4fb'), frame='#3a2c22', arch=True, nx=2, ny=3, t=0.018,
           glow=0.3, scene=None, bar=0.005):
    """Wall window with glazing bars. scene(mask) may paint a view inside before the bars go on."""
    x0, x1 = cx - w / 2, cx + w / 2
    if arch:
        m = union(rect(x0, top + w / 2, x1, top + h), ell(cx, top + w / 2, w / 2))
        f = union(rect(x0 - t, top + w / 2, x1 + t, top + h + t), ell(cx, top + w / 2, w / 2 + t))
    else:
        m = rect(x0, top, x1, top + h)
        f = rect(x0 - t, top - t, x1 + t, top + h + t)
    cv.shape(f, frame, bevel=0.01, shadow=0.2, outline=0.5)
    cv.shape(m, vgrad(sky[0], sky[1], top, top + h), bevel=0.014, depth=-0.9, gloss=0, shadow=0, outline=0.4, grad=0)
    if scene is not None:
        scene(m)
    bars = Z()
    for i in range(1, nx):
        x = x0 + w * i / nx
        bars = union(bars, rect(x - bar, top, x + bar, top + h))
    for j in range(1, ny):
        y = top + h * j / ny
        bars = union(bars, rect(x0, y - bar, x1, y + bar))
    cv.over(frame, bars * m * 0.9)
    if glow:
        cv.glow(m, sky[1], 0.06, glow)
    return m


def person(cx, base, s=0.2, hat=0):
    """Mask of a small cloaked figure. hat: 0 none, 1 broad-brimmed, 2 top hat, 3 cap/bonnet."""
    m = union(ell(cx, base - s * 0.86, s * 0.105),
              poly([(cx - s * 0.17, base - s * 0.72), (cx + s * 0.17, base - s * 0.72), (cx + s * 0.22, base), (cx - s * 0.22, base)]),
              ell(cx, base - s * 0.71, s * 0.17, s * 0.07))
    if hat == 1:
        m = union(m, rect(cx - s * 0.19, base - s * 0.955, cx + s * 0.19, base - s * 0.905),
                  rect(cx - s * 0.095, base - s * 1.08, cx + s * 0.095, base - s * 0.93))
    elif hat == 2:
        m = union(m, rect(cx - s * 0.15, base - s * 0.965, cx + s * 0.15, base - s * 0.925),
                  rect(cx - s * 0.09, base - s * 1.16, cx + s * 0.09, base - s * 0.94))
    elif hat == 3:
        m = union(m, ell(cx, base - s * 0.93, s * 0.13, s * 0.07))
    return m


def crowd(cv, xs, base, s, cols, hat=1, seed_hat=None):
    for i, x in enumerate(xs):
        h = hat if seed_hat is None else seed_hat[i % len(seed_hat)]
        cv.shape(person(x, base, s * (0.92 + 0.16 * ((i * 37) % 5) / 4.0), h), cols[i % len(cols)],
                 bevel=s * 0.06, shadow=0.25, outline=0.5, ow=0.008, gloss=0.1)


def crowd(cv, xs, base, s, cols, hat=1, seed_hat=None):  # December 2026: people in long coats, seen from behind (kit_people.street)
    skins = ('#e8c0a0', '#d8a884', '#e0b494', '#c89470')
    for i, x in enumerate(xs):
        h = hat if seed_hat is None else seed_hat[i % len(seed_hat)]
        c = cols[i % len(cols)]
        kind = {0: 'hair', 1: 'broad', 2: 'top', 3: 'bonnet' if i % 2 else 'cap'}[h]
        KP.street(cv, x, base, s * (0.92 + 0.16 * ((i * 37) % 5) / 4.0), c, kind, '#d8cdb8' if kind == 'bonnet' else '#1e1a1c' if h == 2 else '#3a2a20', skins[(i * 7) % 4], d=1 if i % 2 else -1)


def courses(y0, y1, n, w=0.004):
    """Horizontal joint lines (brick / stone courses) between y0 and y1 across the full width."""
    m = Z()
    for i in range(1, n):
        y = y0 + (y1 - y0) * i / n
        m = union(m, band(y - w / 2, y + w / 2, 0.4))
    return m


def printed(cv, cx, cy, w, h, ang=0, col='#f3ead2', red=True, lines=5, shadow=0.3):
    """A printed sheet: cream paper, dark text lines, optional red initial."""
    m = rot(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), ang, cx, cy)
    cv.shape(m, col, bevel=0.008, gloss=0.1, shadow=shadow)
    lm = Z()
    for k in range(lines):
        y = cy - h * 0.30 + h * 0.62 * k / max(1, lines - 1)
        xa = cx - w * 0.36 + (w * 0.28 if (red and k < 2) else 0)
        lm = union(lm, rect(xa, y - h * 0.028, cx + w * 0.36, y + h * 0.028))
    cv.mul(rot(lm, ang, cx, cy), 0.6)
    if red:
        cv.over('#b02a24', rot(rect(cx - w * 0.38, cy - h * 0.37, cx - w * 0.14, cy - h * 0.08), ang, cx, cy) * 0.95)
    return m


def barrel(cv, cx, base, s=0.2, col='#8a5a30', hoop='#3a3230'):
    m = union(rrect(cx - s * 0.36, base - s, cx + s * 0.36, base, s * 0.12), ell(cx, base - s * 0.5, s * 0.44, s * 0.52) * band(base - s, base))
    cv.shape(m, col, bevel=s * 0.2, depth=1.3, gloss=0.2)
    hm = union(band(base - s * 0.86, base - s * 0.78), band(base - s * 0.24, base - s * 0.16))
    cv.over(hoop, hm * m * 0.9)
    sm = Z()
    for k in (-0.2, 0.0, 0.2):
        sm = union(sm, rect(cx + s * k - 0.003, base - s, cx + s * k + 0.003, base))
    cv.mul(sm * m, 0.3)


def ingot(cv, cx, base, w=0.15, h=0.065, col='#cfd6de'):
    m = poly([(cx - w / 2, base), (cx - w * 0.36, base - h), (cx + w * 0.36, base - h), (cx + w / 2, base)])
    cv.shape(m, col, bevel=0.016, depth=1.3, gloss=0.7, shadow=0.3)
    cv.add('#ffffff', line([(cx - w * 0.28, base - h + 0.012), (cx + w * 0.2, base - h + 0.012)], 0.008, soft=1.2) * 0.45)


def sail(cv, x0, y0, x1, y1, belly=0.03, col='#f2e6c8', bevel=0.03, shadow=0.25):
    """Square sail between (x0, y0) and (x1, y1), bellying to the right."""
    ym = (y0 + y1) / 2
    m = poly([(x0, y0), (x1, y0), (x1 + belly, y0 + (y1 - y0) * 0.3), (x1 + belly, y0 + (y1 - y0) * 0.7), (x1, y1), (x0, y1),
              (x0 + belly * 0.55, ym)], soft=1.0)
    cv.shape(m, col, bevel=bevel, depth=0.9, gloss=0.12, shadow=shadow)
    return m


def flagp(cv, x, y, w=0.08, h=0.035, col='#c0392b', d=1):
    """Swallow-tailed pennant flying from (x, y) towards d (+1 right, -1 left)."""
    m = poly([(x, y), (x + d * w, y + h * 0.25), (x + d * w * 0.7, y + h * 0.5), (x + d * w, y + h * 0.8), (x, y + h)])
    cv.shape(m, col, bevel=0.006, shadow=0.15, outline=0.45, ow=0.007, gloss=0.2)


def canal_house(cv, cx, base, w, h, col, gable='step', trim='#efe6d2', dark='#2c3446'):
    """Narrow Dutch canal house with a stepped or bell gable."""
    x0, x1 = cx - w / 2, cx + w / 2
    top = base - h
    m = rect(x0, top, x1, base)
    if gable == 'step':
        for i in range(4):
            ww = w * (1 - 0.24 * (i + 1))
            m = union(m, rect(cx - ww / 2, top - (i + 1) * w * 0.2, cx + ww / 2, top + 0.004))
    else:
        m = union(m, ell(cx, top, w * 0.5, w * 0.55) * band(0, top + 0.004), rect(cx - w * 0.16, top - w * 0.72, cx + w * 0.16, top))
    cv.shape(m, col, bevel=0.012, shadow=0.25)
    wm = Z()
    rows = max(2, int(h / 0.085))
    for r_ in range(rows):
        y = top + 0.02 + r_ * (h - 0.03) / rows
        for k in (-0.26, 0.26) if w < 0.16 else (-0.3, 0.0, 0.3):
            wm = union(wm, rect(cx + w * k - w * 0.1, y, cx + w * k + w * 0.1, y + (h - 0.03) / rows * 0.6))
    cv.over(trim, np.clip(blur(wm, 0.004) * 2.2, 0, 1) * m * 0.9)
    cv.over(dark, wm * m * 0.95)
    cv.over(trim, rect(x0, top - 0.004, x1, top + 0.006) * m * 0.8)


def openbook(cv, cx, cy, s=0.5, cover='#6a3a1c', pages='#f2e8cf', text=(True, True)):
    """Open book seen from the front; text=(left, right) chooses which pages get text lines."""
    cv.shape(poly([(cx - s * 0.52, cy - s * 0.26), (cx, cy - s * 0.2), (cx + s * 0.52, cy - s * 0.26), (cx + s * 0.52, cy + s * 0.3),
                   (cx, cy + s * 0.36), (cx - s * 0.52, cy + s * 0.3)]), cover, bevel=0.014)
    for i, sgn in enumerate((-1, 1)):
        cv.shape(poly([(cx, cy - s * 0.2), (cx + sgn * s * 0.47, cy - s * 0.27), (cx + sgn * s * 0.47, cy + s * 0.25), (cx, cy + s * 0.31)]),
                 pages, bevel=0.02, depth=0.8, shadow=0.15, gloss=0.1)
        if text[i]:
            lm = Z()
            for k in range(5):
                y = cy - s * 0.13 + k * s * 0.085
                lm = union(lm, line([(cx + sgn * s * 0.07, y + s * 0.012), (cx + sgn * s * 0.41, y - s * 0.03)], 0.007, round_caps=False))
            cv.mul(lm, 0.5)
    cv.mul(rect(cx - 0.006, cy - s * 0.2, cx + 0.006, cy + s * 0.33), 0.4)


def steam_hull(cx, wl, L, h, bow=1, sheer=0.02):
    """Mask of a steamship hull in profile: waterline at wl, length L, freeboard h, bow towards `bow`."""
    b, s = cx + bow * L / 2, cx - bow * L / 2
    return poly([(s, wl - h * 0.92), (s + bow * L * 0.04, wl - h), (cx, wl - h + sheer), (b - bow * L * 0.06, wl - h - sheer * 0.4),
                 (b, wl - h - sheer), (b - bow * L * 0.07, wl + 0.01), (s + bow * L * 0.05, wl + 0.01)])


# ====================================================================== RENAISSANCE (HR)
def hz_gutenbergs_press():
    cv = Canvas(3101)
    wallfill(cv, '#d6c096', '#a3855a', 0.8)
    lightpool(cv, 0.95, 0.2, 0.8, '#fff0c8', 0.35)
    floorband(cv, 0.80, '#6a5038')
    if WIDE:
        for (xa, xb) in ((XL, 0.17), (0.87, XR)):
            cv.shape(line([(xa, 0.085), ((xa + xb) / 2, 0.12), (xb, 0.085)], 0.007), '#5e4a36', bevel=0, shadow=0.1, outline=0.3, ow=0.005)
        for x, r in ((-0.17, True), (-0.03, False), (1.03, True), (1.17, False)):
            printed(cv, x, 0.235, 0.115, 0.25, ang=0, red=r)
        barrel(cv, -0.13, 0.90, 0.24)
        cv.shape(rect(1.0, 0.70, 1.23, 0.735), '#7a5230', bevel=0.01)
        for x in (1.02, 1.20):
            cv.shape(rect(x - 0.012, 0.735, x + 0.012, 0.90), '#5e3a1e', bevel=0.006)
        for k in range(4):
            cv.shape(rect(1.04, 0.675 - k * 0.022, 1.19, 0.70 - k * 0.022), '#f3ead2', bevel=0.004, shadow=0.1, outline=0.4, ow=0.006)
    wd, wl, wk = '#8a5a30', '#a8743e', '#5e3a1e'
    for x in (0.31, 0.73):                                            # feet
        cv.shape(rect(x - 0.115, 0.835, x + 0.115, 0.895), wk, bevel=0.012)
    cv.shape(rect(0.355, 0.705, 0.685, 0.76), wk, bevel=0.01)          # winter beam
    cv.shape(rect(0.365, 0.64, 0.675, 0.71), '#b9b0a0', bevel=0.01)    # press stone / coffin
    cv.shape(rect(0.395, 0.605, 0.645, 0.645), '#565c6c', bevel=0.006, gloss=0.5)   # forme of type
    cv.shape(rect(0.385, 0.588, 0.655, 0.607), '#f8f1da', bevel=0, shadow=0, outline=0.35, ow=0.006)   # paper
    cv.shape(rect(0.375, 0.53, 0.665, 0.588), '#6e4626', bevel=0.012)  # platen
    for x in (0.31, 0.73):                                            # cheeks
        cv.shape(rect(x - 0.05, 0.16, x + 0.05, 0.85), wd, bevel=0.016)
    cv.shape(rect(0.355, 0.385, 0.685, 0.425), wk, bevel=0.008, shadow=0.2)   # till
    cv.shape(rect(0.22, 0.115, 0.82, 0.225), wl, bevel=0.016)          # head
    cv.shape(rect(0.20, 0.088, 0.84, 0.128), wk, bevel=0.008)          # cap
    sm = rect(0.485, 0.225, 0.555, 0.47)                               # the great screw
    cv.shape(sm, '#dcbc7c', bevel=0.02, depth=1.4, gloss=0.4)
    th = Z()
    for k in range(7):
        y = 0.238 + k * 0.033
        th = union(th, line([(0.478, y + 0.02), (0.562, y)], 0.009, round_caps=False))
    cv.mul(th * sm, 0.5)
    cv.shape(rect(0.455, 0.455, 0.585, 0.535), wk, bevel=0.01)         # hose
    cv.shape(line([(0.52, 0.492), (0.855, 0.437)], 0.028), '#2e2b2e', bevel=0.008, gloss=0.4)   # bar
    cv.shape(ell(0.865, 0.434, 0.034), '#d0aa70', bevel=0.014, gloss=0.4)
    # foreground: a printed sheet and a case of metal type
    printed(cv, 0.185, 0.80, 0.20, 0.25, ang=8)
    tc = poly([(0.635, 0.80), (0.895, 0.80), (0.92, 0.925), (0.61, 0.925)])
    cv.shape(tc, '#7a5230', bevel=0.012)
    ti = poly([(0.652, 0.813), (0.878, 0.813), (0.898, 0.912), (0.632, 0.912)])
    cv.shape(ti, '#aab0bc', bevel=0.008, depth=-0.8, gloss=0.5, shadow=0, outline=0.3)
    gm = Z()
    for k in range(1, 5):
        t = k / 5.0
        gm = union(gm, line([(0.652 + 0.226 * t, 0.813), (0.632 + 0.266 * t, 0.912)], 0.008, round_caps=False))
    for y in (0.845, 0.878):
        gm = union(gm, rect(0.62, y - 0.004, 0.91, y + 0.004))
    cv.over('#5e3a1e', gm * ti * 0.9)
    return fin(cv, 'gold', 'gold')


def hz_accademia_del_cimento():
    cv = Canvas(3102)
    wallfill(cv, '#927a5c', '#5e4a38', 0.78)

    def view(m):
        hm = poly([(-0.4, 0.64), (-0.1, 0.58), (0.2, 0.62), (0.42, 0.57), (0.62, 0.61), (0.80, 0.56), (1.1, 0.60), (1.5, 0.57), (1.5, 0.75), (-0.4, 0.75)], soft=1.2)
        cv.over(vgrad('#8fae8a', '#5f8460', 0.56, 0.72), hm * m)
        if abs(m[int(0.4 * U), int(X0 + 0.56 * U)] - 1) < 0.5:           # only the central arch frames the cathedral dome
            dx = 0.625
            cv.shape(rect(dx - 0.062, 0.60, dx + 0.062, 0.66) * m, '#efe2c8', bevel=0.008, shadow=0.15)
            cv.shape(ell(dx, 0.605, 0.066, 0.10) * band(0, 0.607) * m, '#c2603a', bevel=0.03, depth=1.3, shadow=0.15)
            cv.shape(rect(dx - 0.01, 0.475, dx + 0.01, 0.515) * m, '#f4ead4', bevel=0.004, shadow=0)
            cv.shape(ell(dx, 0.47, 0.011) * m, '#f1cc5a', bevel=0.004, shadow=0)

    for k in ((-1, 0, 1) if WIDE else (0,)):
        window(cv, 0.56 + k * 0.60, 0.115, 0.52, 0.60, sky=('#3f7fd0', '#d4e9f6'), frame='#c9b48c', arch=True, nx=1, ny=1,
               t=0.03, glow=0.2, scene=view)
    cv.shape(band(0.70, 0.735), '#d2c09a', bevel=0.01, shadow=0.25, outline=0.4)       # sill
    floorband(cv, 0.775, '#5a3420', edge='#7a4a2c')
    gl = '#d6eef6'
    red = '#c8372c'
    # long-stemmed thermometer
    x = 0.185
    cv.shape(ell(x, 0.815, 0.078, 0.024), gl, bevel=0.01, gloss=0.6)
    cv.shape(rect(x - 0.017, 0.32, x + 0.017, 0.70), gl, bevel=0.012, gloss=0.7)
    cv.shape(ell(x, 0.735, 0.068), gl, bevel=0.035, depth=1.4, gloss=0.8)
    D(cv, ell(x, 0.742, 0.046), red, bevel=0.02, gloss=0.6)
    D(cv, rect(x - 0.008, 0.47, x + 0.008, 0.70), red, bevel=0)
    cv.shape(ell(x, 0.315, 0.027), gl, bevel=0.012, gloss=0.8)
    for k in range(6):
        D(cv, ell(x + 0.019, 0.355 + k * 0.05, 0.01), '#1c2c5a' if k % 2 else '#f6f6f6', bevel=0.003, outline=0.4, ow=0.004)
    # spiral thermometer
    x = 0.47
    cv.shape(ell(x, 0.82, 0.088, 0.025), gl, bevel=0.01, gloss=0.6)
    cv.shape(rect(x - 0.013, 0.74, x + 0.013, 0.815), gl, bevel=0.008)
    cv.shape(ell(x, 0.74, 0.052, 0.046), gl, bevel=0.03, depth=1.4, gloss=0.8)
    D(cv, ell(x, 0.746, 0.034, 0.03), red, bevel=0.014, gloss=0.6)
    for k in range(8):
        t = k / 7.0
        cv.shape(ring(x, 0.672 - t * 0.40, 0.098 - 0.04 * t, 0.02, 0.018), '#e08a7c' if k < 3 else gl, bevel=0.006, gloss=0.7,
                 shadow=0.18, outline=0.55, ow=0.008)
    cv.shape(ell(x, 0.238, 0.024), gl, bevel=0.012, gloss=0.8)
    # mercury barometer on its board
    x = 0.775
    cv.shape(union(rect(x - 0.058, 0.20, x + 0.058, 0.80), ell(x, 0.20, 0.058)), '#5a3a22', bevel=0.012)
    D(cv, rect(x - 0.042, 0.24, x + 0.042, 0.47), '#eadcb4', bevel=0.004)
    tk = Z()
    for k in range(7):
        tk = union(tk, rect(x + 0.02, 0.26 + k * 0.03, x + 0.04, 0.267 + k * 0.03), rect(x - 0.04, 0.26 + k * 0.03, x - 0.02, 0.267 + k * 0.03))
    cv.mul(tk, 0.6)
    cv.shape(rect(x - 0.018, 0.19, x + 0.018, 0.78), gl, bevel=0.012, gloss=0.8, shadow=0.15)
    D(cv, rect(x - 0.009, 0.36, x + 0.009, 0.78), '#9aa6b4', bevel=0.004, gloss=0.8)
    cv.shape(ell(x, 0.815, 0.092, 0.036), '#6a4428', bevel=0.012)
    D(cv, ell(x, 0.806, 0.072, 0.021), '#c4ccd6', bevel=0.006, gloss=0.9)
    return fin(cv, 'gold', 'gold')


def hz_montgolfier_workshop():
    cv = Canvas(3103)
    K.sky(cv, 'dawn', horizon=0.9, clouds=0.4)
    K.hills(cv, 0.80, '#5f7a62', 0.02)
    groundband(cv, 0.86, '#b09c7a', 0.2)
    for sx in (-1, 1):                                                # courtyard wings
        xi = 0.5 + sx * 0.315                                         # inner end of the wing
        xo = XL if sx < 0 else XR
        cv.shape(rect(min(xi, xo), 0.665, max(xi, xo), 0.885), '#e4d6b2', bevel=0.012)
        cv.shape(poly([(xo, 0.565), (xi + sx * 0.045, 0.565), (xi - sx * 0.02, 0.672), (xo, 0.672)]), '#4a5568', bevel=0.014)
        x = xi + sx * 0.065
        while XMIN - 0.05 < x < XMAX + 0.05:
            D(cv, union(rect(x - 0.022, 0.73, x + 0.022, 0.83), ell(x, 0.73, 0.022)), '#34405c', bevel=0.004, gloss=0, outline=0.5, ow=0.006)
            x += sx * 0.095
    cv.shape(poly([(0.37, 0.885), (0.67, 0.885), (0.715, 0.935), (0.325, 0.935)]), '#8a6a44', bevel=0.01)   # launch stage
    K.puff(cv, 0.52, 0.83, 0.05, n=4, col='#d9d2c8', drift=(0.0, -0.04), a=0.6)
    bx = 0.52
    rp = union(line([(bx - 0.14, 0.67), (0.345, 0.89)], 0.006), line([(bx + 0.14, 0.67), (0.695, 0.89)], 0.006))
    cv.shape(rp, '#4a3a2c', bevel=0, shadow=0, outline=0.3, ow=0.005)
    env = union(ell(bx, 0.34, 0.27, 0.25), poly([(bx - 0.252, 0.42), (bx + 0.252, 0.42), (bx + 0.115, 0.645), (bx - 0.115, 0.645)]))
    cv.shape(env, '#2a4cae', bevel=0.11, depth=1.3, gloss=0.35, shadow=0.3)
    gold = '#f2cc56'
    gm = Z()
    for k in (0.33, 0.66):                                            # gore seams
        gm = union(gm, arc(bx, 0.34, 0.27 * k, 0.25, 180, 360, 0.005))
    cv.mul(gm * env, 0.25)
    sk = poly([(bx - 0.22, 0.525), (bx + 0.22, 0.525), (bx + 0.13, 0.65), (bx - 0.13, 0.65)]) * env
    cv.over('#b4322a', sk * 0.95)
    dm = union(arc(bx, 0.27, 0.262, 0.055, 180, 360, 0.024), arc(bx, 0.50, 0.215, 0.035, 0, 180, 0.022))
    for i in range(5):
        dm = union(dm, arc(bx - 0.20 + i * 0.10, 0.435, 0.05, 0.04, 0, 180, 0.014))
    for i in range(4):
        dm = union(dm, arc(bx - 0.105 + i * 0.07, 0.60, 0.035, 0.022, 0, 180, 0.01))
    cv.over(gold, dm * env * 0.95)
    for i in range(7):
        cv.over(gold, ell(bx - 0.18 + i * 0.06, 0.168 + 0.011 * abs(i - 3) ** 1.5, 0.013) * env)
    D(cv, star(bx, 0.345, 0.078, 12, 0.6) * env, gold, bevel=0.006, gloss=0.5, outline=0.3, ow=0.006)
    D(cv, ell(bx, 0.345, 0.04), '#ffe9a0', bevel=0.014, gloss=0.6)
    for sx in (-1, 1):
        D(cv, ell(bx + sx * 0.178, 0.35, 0.026, 0.05) * env, gold, bevel=0.006, gloss=0.4)
    cv.glow(ell(bx, 0.70, 0.07, 0.02), '#ff9a2c', 0.03, 0.8)
    gal = rrect(bx - 0.155, 0.63, bx + 0.155, 0.69, 0.012)
    cv.shape(gal, '#c0914e', bevel=0.012)
    wm = Z()
    for i in range(1, 9):
        wm = union(wm, rect(bx - 0.155 + i * 0.0345 - 0.003, 0.63, bx - 0.155 + i * 0.0345 + 0.003, 0.69))
    cv.mul(wm * gal, 0.35)
    K.flame(cv, 0.52, 0.895, 0.10)
    cs = ['#3a3a5a', '#6a2c2c', '#4a3a2a', '#2f4a3f']
    crowd(cv, [0.235, 0.30, 0.74, 0.81], 0.955, 0.12, cs, seed_hat=[1, 3, 1, 2])
    if WIDE:
        crowd(cv, [-0.2, -0.12, -0.03, 0.06, 0.15, 0.9, 0.98, 1.07, 1.16, 1.22], 0.96, 0.12, cs, seed_hat=[1, 2, 3, 1])
    return fin(cv, 'gold', 'gold')


def hz_van_eycks_studio():
    cv = Canvas(3104)
    wallfill(cv, '#5e5040', '#3a2e26', 0.84)
    lightpool(cv, 0.0, 0.42, 0.95, '#cfe0f0', 0.4)
    floorband(cv, 0.84, '#6e4c30')
    window(cv, 0.105, 0.30, 0.17, 0.44, sky=('#cfe2f2', '#f6fbfd'), frame='#3a2c22', arch=True, nx=3, ny=5, glow=0.4)
    if WIDE:
        window(cv, -0.14, 0.30, 0.17, 0.44, sky=('#cfe2f2', '#f6fbfd'), frame='#3a2c22', arch=True, nx=3, ny=5, glow=0.4)
        cv.shape(rect(1.0, 0.40, 1.24, 0.43), '#6a4a30', bevel=0.008)             # shelf of pigment jars
        for i, c in enumerate(('#c0281e', '#2f5fb0', '#e8c030', '#2f8a4a', '#f0ece0')):
            cv.shape(rrect(1.015 + i * 0.045, 0.33, 1.05 + i * 0.045, 0.40, 0.008), c, bevel=0.012, gloss=0.5)
        cv.shape(rect(1.02, 0.52, 1.20, 0.80), '#d9aa3c', bevel=0.014, gloss=0.6)  # a second panel leaning on the wall
        cv.shape(rect(1.04, 0.54, 1.18, 0.78), '#2a4a3a', bevel=0.008, depth=-0.8, shadow=0, gloss=0)
    mx, my = 0.845, 0.215                                             # convex mirror
    cv.shape(ell(mx, my, 0.088), '#3a2418', bevel=0.02)
    for k in range(10):
        a = math.radians(k * 36 + 18)
        D(cv, ell(mx + 0.07 * math.cos(a), my + 0.07 * math.sin(a), 0.014), '#c9a14a', bevel=0.005, gloss=0.6)
    cv.shape(ell(mx, my, 0.052), rgrad(mx - 0.015, my - 0.02, 0.07, '#eef6f8', '#4f7286'), bevel=0.03, depth=1.3, gloss=0.8, shadow=0,
             outline=0.5, grad=0)
    ez = union(line([(0.33, 0.93), (0.44, 0.10)], 0.028), line([(0.75, 0.93), (0.64, 0.10)], 0.028), line([(0.54, 0.10), (0.57, 0.87)], 0.022),
               rect(0.42, 0.10, 0.66, 0.135))
    cv.shape(ez, '#8a5e34', bevel=0.008, shadow=0.3)
    cv.shape(rect(0.30, 0.69, 0.78, 0.728), '#7a5230', bevel=0.01)
    cv.glow(rect(0.34, 0.20, 0.74, 0.695), '#ffe9b0', 0.05, 0.35)
    cv.shape(rect(0.34, 0.20, 0.74, 0.695), '#d9aa3c', bevel=0.014, gloss=0.7)
    pm = rect(0.372, 0.232, 0.708, 0.663)
    cv.shape(pm, vgrad('#30281f', '#1a1614', 0.23, 0.66), bevel=0.01, depth=-0.8, gloss=0, shadow=0, outline=0.4, grad=0)
    KP.bust(cv, 0.545, 0.575, 0.078, 0.142, 0.536, 0.458, 0.066, '#4a3226', '#e0b48c', '#5a3a24', kind='bald', front=True, sh=0, ol=0.4, d=-1)
    fur = KP.curve_m([(0.455, 0.560), (0.500, 0.540), (0.540, 0.592), (0.585, 0.540), (0.630, 0.562), (0.600, 0.625), (0.560, 0.690), (0.525, 0.690), (0.485, 0.625)], 5)
    D(cv, fur * pm, '#7a5638', bevel=0.014)                                    # the fur collar
    KP.folds(cv, fur * pm, [[(0.482, 0.560), (0.512, 0.600), (0.532, 0.650)], [(0.606, 0.560), (0.574, 0.602), (0.552, 0.650)]], 0.012, 0.4)
    tail = KP.curve_m([(0.606, 0.410), (0.654, 0.416), (0.668, 0.470), (0.658, 0.540), (0.618, 0.536), (0.620, 0.465)], 5)
    D(cv, tail * pm, '#a81e18', bevel=0.018, gloss=0.25, outline=0.4, ow=0.006)
    tb = KP.curve_m([(0.462, 0.452), (0.436, 0.414), (0.434, 0.360), (0.462, 0.312), (0.510, 0.280), (0.574, 0.270), (0.632, 0.294), (0.664, 0.342), (0.658, 0.402), (0.618, 0.452),
                     (0.586, 0.436), (0.536, 0.426), (0.492, 0.436)], 6)
    D(cv, tb * pm, '#c8241c', bevel=0.040, gloss=0.35, outline=0.4, ow=0.008)     # the chaperon, wound and tucked
    KP.folds(cv, tb * pm, [[(0.448, 0.424), (0.494, 0.372), (0.562, 0.344), (0.646, 0.354)], [(0.448, 0.368), (0.500, 0.318), (0.560, 0.298), (0.616, 0.306)], [(0.500, 0.426), (0.556, 0.390), (0.622, 0.390), (0.650, 0.404)],
                          [(0.520, 0.284), (0.500, 0.318), (0.504, 0.360)], [(0.596, 0.284), (0.608, 0.326), (0.596, 0.372)]], 0.020, 0.55)
    cv.shape(sub(rect(0.34, 0.20, 0.74, 0.695), rect(0.372, 0.232, 0.708, 0.663)), '#d9aa3c', bevel=0.014, gloss=0.7, shadow=0)
    # stool with palette and brush pot
    cv.shape(rect(0.80, 0.83, 0.82, 0.94), '#4a3222', bevel=0.006)
    cv.shape(rect(0.90, 0.83, 0.92, 0.94), '#4a3222', bevel=0.006)
    cv.shape(rect(0.765, 0.80, 0.945, 0.835), '#5e4028', bevel=0.01)
    bm = union(line([(0.895, 0.74), (0.875, 0.56)], 0.012), line([(0.905, 0.74), (0.915, 0.58)], 0.012), line([(0.915, 0.74), (0.945, 0.61)], 0.012))
    cv.shape(bm, '#c9a36a', bevel=0.004, shadow=0.15, outline=0.45, ow=0.007)
    for (x, y, c) in ((0.875, 0.56, '#c4281e'), (0.915, 0.58, '#2f5fb0'), (0.945, 0.61, '#f0ece0')):
        cv.shape(ell(x, y + 0.012, 0.011, 0.02), c, bevel=0.004, shadow=0, outline=0.4, ow=0.005)
    cv.shape(rrect(0.87, 0.705, 0.94, 0.80, 0.01), '#7f8ea0', bevel=0.014, gloss=0.4)
    pal = sub(ell(0.835, 0.785, 0.10, 0.05), ell(0.775, 0.795, 0.02, 0.013))
    cv.shape(pal, '#c0915a', bevel=0.012, gloss=0.2)
    for (x, y, c) in ((0.80, 0.762, '#c4281e'), (0.85, 0.755, '#2f5fb0'), (0.895, 0.775, '#e8c030'), (0.875, 0.805, '#2f8a4a'), (0.825, 0.81, '#f4f4f4')):
        D(cv, ell(x, y, 0.02, 0.013), c, bevel=0.006, gloss=0.5)
    return fin(cv, 'gold', 'gold')


def hz_mint_of_potosi():
    cv = Canvas(3105)
    K.sky(cv, 'day', ground='#a88a5c', horizon=0.70, clouds=0.3)
    K.hills(cv, 0.60, '#8a6a58', 0.05)
    px, py = 0.54, 0.125                                              # Cerro Rico
    cone = poly(KS.crest([(-0.02, 0.715), (0.22, 0.52), (0.39, 0.295), (0.455, 0.185), (px - 0.030, py + 0.014), (px + 0.03, py), (0.635, 0.215), (0.735, 0.370), (0.86, 0.55), (1.08, 0.715)], 5, rough=0.09), soft=1.0)
    cv.over(vgrad('#c4684a', '#9a5a44', 0.12, 0.70), cone)
    for (xe, c, a) in ((0.20, '#dba660', 0.6), (0.34, '#e6bc7c', 0.5), (0.49, '#cf9060', 0.5), (0.70, '#8a4434', 0.5), (0.86, '#7a3a2c', 0.4)):
        cv.over(c, blur(KP.tube([(px, py + 0.05), ((px + xe) / 2 + 0.02, 0.40), (xe, 0.70)], [0.006, 0.022, 0.040]), 0.006) * cone * a)      # spoil below the mouths of the mines
    KS.rock_face(cv, cone, 14, ribs=1.25)
    for (x, y) in ((0.485, 0.250), (0.560, 0.235), (0.600, 0.330), (0.455, 0.365), (0.530, 0.330)):
        cv.over('#2a1410', ell(x, y, 0.0075, 0.0085) * 0.85)
        cv.over('#e8c08a', ell(x, y + 0.013, 0.012, 0.004) * 0.6)
    groundband(cv, 0.70, '#b89a6a', 0.2)
    if WIDE:
        for (x, s) in ((-0.17, 0.2), (-0.05, 0.16), (1.1, 0.2), (1.2, 0.15)):
            K.hut(cv, x, 0.745, s, wallc='#e6d8ba', roofc='#b5482c')
    cv.shape(rect(0.13, 0.535, 0.87, 0.735), '#f0e6ce', bevel=0.014)   # Casa de la Moneda
    cv.shape(poly([(0.10, 0.545), (0.155, 0.465), (0.845, 0.465), (0.90, 0.545)]), '#b5482c', bevel=0.014)
    for x in (0.20, 0.29, 0.72, 0.81):
        D(cv, rect(x - 0.022, 0.60, x + 0.022, 0.67), '#4a3628', bevel=0.004, gloss=0, outline=0.4, ow=0.005)
    cv.shape(rect(0.40, 0.455, 0.62, 0.735), '#dcc8a0', bevel=0.012)
    cv.shape(poly([(0.375, 0.462), (0.51, 0.37), (0.645, 0.462)]), '#b5482c', bevel=0.014)
    D(cv, union(rect(0.468, 0.60, 0.552, 0.735), ell(0.51, 0.60, 0.042)), '#3a2418', bevel=0.006, gloss=0, outline=0.5)
    D(cv, ell(0.51, 0.505, 0.022), '#3a2418', bevel=0.004, gloss=0)
    floorband(cv, 0.865, '#4e3424', edge='#6e4a30')                    # counting table with the silver
    X.coins(cv, 0.24, 0.925, 0.25, col='#d6dce4')
    ingot(cv, 0.665, 0.935)
    ingot(cv, 0.825, 0.935)
    ingot(cv, 0.745, 0.868)
    if WIDE:
        X.coins(cv, -0.08, 0.925, 0.22, col='#d6dce4')
        ingot(cv, 1.10, 0.935)
        X.coins(cv, 1.2, 0.93, 0.16, col='#d6dce4', n=2)
    return fin(cv, 'gold', 'gold')


def hz_royal_society():
    cv = Canvas(3106)
    wallfill(cv, '#5c4232', '#35261d', 0.74)
    pm = Z()
    for x in np.arange(-0.3, 1.31, 0.2):                              # wainscot panelling
        pm = union(pm, rect(x - 0.004, 0.0, x + 0.004, 0.75))
    cv.mul(pm, 0.25)
    for k in ((-1, 0, 1) if WIDE else (0,)):
        window(cv, 0.5 + k * 0.62, 0.085, 0.30, 0.60, sky=('#a8c8e6', '#f0f5f8'), frame='#2c1e16', arch=True, nx=3, ny=5, glow=0.35)
    lightpool(cv, 0.5, 0.45, 0.7, '#dfe9f2', 0.22)
    floorband(cv, 0.745, '#1f3a30')                                   # dark green table cloth
    cv.over('#c9a14a', band(0.745, 0.757) * 0.85)
    br = '#c9a14a'
    if WIDE:
        openbook(cv, -0.09, 0.85, 0.30, cover='#5a2a22')
        gx = 1.12                                                     # celestial globe
        cv.shape(ell(gx, 0.86, 0.075, 0.02), '#5e3a1e', bevel=0.008)
        cv.shape(rect(gx - 0.012, 0.74, gx + 0.012, 0.855), br, bevel=0.006, gloss=0.6)
        cv.shape(ring(gx, 0.645, 0.108, 0.108, 0.014), br, bevel=0.006, gloss=0.6, shadow=0.2)
        cv.shape(ell(gx, 0.645, 0.095), '#3f6f9a', bevel=0.05, depth=1.4, gloss=0.6)
        cv.over(br, arc(gx, 0.645, 0.095, 0.03, 0, 180, 0.008) * 0.8)
    # Newton's prism: a beam from the window splits into a spectrum on the cloth
    X.beam(cv, 0.415, 0.42, 0.472, 0.742, col='#fff6d8', w=0.012, strength=0.8)
    apex = (0.538, 0.752)
    e0, e1 = (0.735, 0.795), (0.675, 0.878)
    rc = ['#e0352c', '#f08a2c', '#f2d83a', '#3fb85a', '#3f7fe0', '#8a4fd0']
    for i, c in enumerate(rc):
        t0, t1 = i / 6.0, (i + 1) / 6.0
        pa = (e0[0] + (e1[0] - e0[0]) * t0, e0[1] + (e1[1] - e0[1]) * t0)
        pb = (e0[0] + (e1[0] - e0[0]) * t1, e0[1] + (e1[1] - e0[1]) * t1)
        cv.over(c, poly([apex, pa, pb], soft=1.0) * 0.9)
    cv.shape(poly([(0.50, 0.69), (0.553, 0.675), (0.618, 0.785), (0.565, 0.80)]), '#a9cfe0', bevel=0.008, gloss=0.5, shadow=0.2)
    cv.shape(poly([(0.435, 0.80), (0.50, 0.69), (0.565, 0.80)]), '#e2f2f8', bevel=0.02, gloss=0.8, shadow=0.2)
    # Boyle's air pump
    lg = union(line([(0.165, 0.82), (0.235, 0.555)], 0.022), line([(0.375, 0.82), (0.305, 0.555)], 0.022), rect(0.195, 0.68, 0.345, 0.705))
    cv.shape(lg, '#7a4e2a', bevel=0.008, shadow=0.3)
    cv.shape(rect(0.243, 0.52, 0.297, 0.79), br, bevel=0.018, depth=1.4, gloss=0.6)
    ck = union(line([(0.297, 0.74), (0.385, 0.74)], 0.014), line([(0.385, 0.70), (0.385, 0.78)], 0.016))
    cv.shape(ck, '#3a3a40', bevel=0.005, shadow=0.2, outline=0.45, ow=0.007)
    cv.shape(rect(0.205, 0.50, 0.335, 0.53), br, bevel=0.008, gloss=0.6)
    cv.shape(ell(0.27, 0.395, 0.103, 0.108), '#cfe6ee', bevel=0.05, depth=1.3, gloss=0.8)
    cv.add('#ffffff', ell(0.235, 0.35, 0.03, 0.045, soft=3.0) * 0.5)
    cv.shape(rect(0.252, 0.268, 0.288, 0.295), br, bevel=0.006, gloss=0.6)
    # Newton's little reflecting telescope
    tx, ty, ta = 0.765, 0.575, 50
    cv.shape(rect(0.685, 0.75, 0.845, 0.79), '#5e3a1e', bevel=0.008)
    cv.shape(ell(0.765, 0.70, 0.055), '#8a5a30', bevel=0.03, depth=1.4, gloss=0.5)
    cv.shape(rot(rrect(tx - 0.155, ty - 0.047, tx + 0.155, ty + 0.047, 0.01), ta, tx, ty), '#a8743e', bevel=0.03, depth=1.5, gloss=0.5)
    for (a, b) in ((0.115, 0.155), (-0.155, -0.125), (-0.02, 0.01)):
        D(cv, rot(rect(tx + a, ty - 0.052, tx + b, ty + 0.052), ta, tx, ty), br, bevel=0.012, gloss=0.7, outline=0.35, ow=0.006)
    cv.shape(rot(rect(tx + 0.06, ty - 0.085, tx + 0.095, ty - 0.045), ta, tx, ty), br, bevel=0.008, gloss=0.6)
    # the mace
    gd = '#e8c050'
    cv.shape(line([(0.14, 0.905), (0.78, 0.905)], 0.022), gd, bevel=0.01, gloss=0.7)
    for (x, r) in ((0.30, 0.02), (0.52, 0.024)):
        cv.shape(ell(x, 0.905, r * 0.8, r * 1.2), gd, bevel=0.01, gloss=0.7, shadow=0.15)
    cv.shape(union(ell(0.815, 0.905, 0.05, 0.036), rect(0.85, 0.884, 0.875, 0.926)), gd, bevel=0.016, gloss=0.8)
    cv.shape(ell(0.89, 0.905, 0.016), gd, bevel=0.008, gloss=0.8, shadow=0.1)
    D(cv, rect(0.795, 0.892, 0.835, 0.918), '#a02a2a', bevel=0.006)
    return fin(cv, 'gold', 'gold')


def volume(cv, x0, x1, top, base, col, flat=False):
    """A thick calf-bound volume, standing (spine towards us) or lying flat."""
    m = rrect(x0, top, x1, base, 0.012)
    cv.shape(m, col, bevel=0.022, depth=1.2, gloss=0.25, shadow=0.25)
    gm = Z()
    w, h = x1 - x0, base - top
    for f in (0.10, 0.36, 0.62, 0.88):
        if flat:
            gm = union(gm, rect(x0 + w * f - 0.006, top, x0 + w * f + 0.006, base))
        else:
            gm = union(gm, rect(x0, top + h * f - 0.006, x1, top + h * f + 0.006))
    cv.over('#e6be5c', gm * m * 0.9)
    if flat:
        la, lb = rect(x0 + w * 0.15, top + 0.012, x0 + w * 0.31, base - 0.012), rect(x0 + w * 0.41, top + 0.012, x0 + w * 0.57, base - 0.012)
    else:
        la, lb = rect(x0 + 0.012, top + h * 0.15, x1 - 0.012, top + h * 0.31), rect(x0 + 0.012, top + h * 0.41, x1 - 0.012, top + h * 0.57)
    D(cv, la, '#a42a24', bevel=0.004)
    D(cv, lb, '#2c5a44', bevel=0.004)


def hz_encyclopedie():
    cv = Canvas(3107)
    K.interior(cv, '#1f1612', '#5a4030', cx=0.62, cy=0.38)
    floorband(cv, 0.66, '#5a3a22', edge='#7a5230')
    cols = ['#8a5a2c', '#74441f', '#9a6a34', '#6a3e1e', '#845428']
    x1, i = 0.705, 0
    while x1 > XMIN - 0.02:                                           # the row of folio volumes
        w = 0.098 + 0.012 * ((i * 7) % 3)
        h = 0.345 + 0.018 * ((i * 5) % 3)
        volume(cv, x1 - w, x1, 0.665 - h, 0.665, cols[i % 5])
        x1 -= w + 0.004
        i += 1
    if WIDE:
        for k in range(3):
            volume(cv, 0.985 + 0.01 * k, 1.235 - 0.012 * k, 0.59 - k * 0.082, 0.668 - k * 0.082, cols[(k + 2) % 5], flat=True)
        cv.shape(rrect(1.04, 0.80, 1.10, 0.87, 0.012), '#2a3040', bevel=0.016, gloss=0.5)
        cv.shape(line([(1.075, 0.80), (1.12, 0.66), (1.20, 0.52)], 0.022), '#f4f0e6', bevel=0.008, shadow=0.25, gloss=0.2)
    lightpool(cv, 0.845, 0.36, 0.55, '#ffb050', 0.4)
    bx, by, bs = 0.42, 0.735, 0.54
    openbook(cv, bx, by, bs, cover='#6a3a1c', text=(True, False))
    eg = union(K.gear(bx + 0.115, by - 0.015, 0.07, 10, 0.3), K.gear(bx + 0.20, by + 0.065, 0.042, 8, 0.3))
    eg = union(eg, line([(bx + 0.045, by + 0.105), (bx + 0.16, by + 0.11)], 0.008), rect(bx + 0.04, by + 0.05, bx + 0.068, by + 0.105))
    cv.over('#4a3a2e', eg * 0.85)
    cx = 0.845                                                        # candle
    cv.shape(ell(cx, 0.715, 0.08, 0.024), '#c9a14a', bevel=0.01, gloss=0.6)
    cv.shape(rect(cx - 0.014, 0.655, cx + 0.014, 0.715), '#c9a14a', bevel=0.008, gloss=0.6)
    cv.shape(ell(cx, 0.655, 0.042, 0.016), '#c9a14a', bevel=0.008, gloss=0.6)
    cv.shape(rect(cx - 0.024, 0.43, cx + 0.024, 0.65), '#f6eed6', bevel=0.014, depth=1.3, gloss=0.3)
    D(cv, rect(cx - 0.003, 0.41, cx + 0.003, 0.435), '#2a2020', bevel=0)
    K.flame(cv, cx, 0.425, 0.12)
    return fin(cv, 'gold', 'gold')


def hz_manila_galleon():
    cv = Canvas(3108)
    K.sky(cv, 'dusk', horizon=0.70, sun=(0.84, 0.61, 0.065, '#ffd98a'), clouds=0.4)
    if WIDE:                                                          # far volcano and headland
        KS.volcano(cv, -0.115, 0.705, 0.262, 0.66, '#6c4c80', seed=8, crater=0.045, hollow=1.55, haze=0.55, hazec='#e08a76', a=0.92)      # Mayon, the perfect cone
        K.puff(cv, -0.105, 0.436, 0.040, n=6, col='#c89aa8', drift=(0.026, -0.012), a=0.6)
        hd = poly(KS.crest([(0.98, 0.705), (1.07, 0.655), (1.16, 0.640), (1.31, 0.590), (1.42, 0.60)], 3, rough=0.18) + [(1.42, 0.71)])
        cv.over('#5a3e6e', hd * 0.88)
        KS.rock_face(cv, hd, 3, a=0.5)
    K.sea(cv, '#1f5f8a', 0.70, glint='#ffd9a0', waves=0.6)
    wood, dk = '#7a4a26', '#4e2e18'
    mm = union(rect(0.228, 0.19, 0.242, 0.52), rect(0.461, 0.078, 0.479, 0.60), rect(0.667, 0.15, 0.683, 0.57),
               line([(0.75, 0.575), (0.925, 0.455)], 0.014))
    cv.shape(mm, dk, bevel=0.005, shadow=0.15, outline=0.4, ow=0.007)
    hull = poly([(0.105, 0.495), (0.30, 0.505), (0.315, 0.585), (0.60, 0.60), (0.612, 0.555), (0.745, 0.555), (0.76, 0.59), (0.865, 0.57),
                 (0.78, 0.66), (0.735, 0.775), (0.21, 0.79), (0.145, 0.70), (0.125, 0.60)])
    cv.shape(hull, wood, bevel=0.03, depth=1.2, gloss=0.15)
    cv.over('#d9a441', line([(0.135, 0.625), (0.45, 0.66), (0.74, 0.645), (0.80, 0.615)], 0.016) * hull * 0.95)
    cv.over(dk, line([(0.15, 0.70), (0.45, 0.725), (0.745, 0.71)], 0.012) * hull * 0.8)
    D(cv, rect(0.125, 0.515, 0.295, 0.565) * hull, '#a8322a', bevel=0.006)
    for x in (0.16, 0.21, 0.26):
        D(cv, rect(x - 0.012, 0.525, x + 0.012, 0.555), '#f0c850', bevel=0.004, gloss=0.5)
    for x in np.arange(0.24, 0.70, 0.075):
        D(cv, rect(x - 0.014, 0.672, x + 0.014, 0.70), '#1c1410', bevel=0.004, gloss=0)
    cv.shape(ell(0.10, 0.475, 0.016, 0.022), '#f0c850', bevel=0.008, gloss=0.7)
    sc = '#f3e7c9'
    cv.shape(line([(0.115, 0.44), (0.315, 0.19)], 0.01), dk, bevel=0.003, shadow=0, outline=0.3, ow=0.005)
    cv.shape(poly([(0.125, 0.43), (0.305, 0.205), (0.30, 0.475)], soft=1.0), sc, bevel=0.03, depth=0.9, gloss=0.12, shadow=0.25)
    m1 = sail(cv, 0.375, 0.375, 0.565, 0.565, 0.035, sc)
    sail(cv, 0.395, 0.20, 0.545, 0.357, 0.03, sc)
    sail(cv, 0.425, 0.122, 0.515, 0.185, 0.02, sc)
    m2 = sail(cv, 0.60, 0.385, 0.75, 0.535, 0.03, sc)
    sail(cv, 0.615, 0.215, 0.735, 0.365, 0.026, sc)
    cv.shape(poly([(0.80, 0.525), (0.895, 0.465), (0.91, 0.54), (0.825, 0.59)]), sc, bevel=0.016, depth=0.9, gloss=0.1, shadow=0.2)
    red = '#b8322a'
    cv.over(red, union(rect(0.458, 0.40, 0.492, 0.545), rect(0.405, 0.452, 0.545, 0.486)) * m1 * 0.92)
    cv.over(red, union(rect(0.668, 0.405, 0.694, 0.52), rect(0.628, 0.447, 0.734, 0.473)) * m2 * 0.92)
    flagp(cv, 0.479, 0.08, 0.095, 0.036, '#c0392b')
    flagp(cv, 0.683, 0.152, 0.08, 0.034, '#e8c030')
    cv.add('#ffffff', line([(0.16, 0.782), (0.45, 0.79), (0.76, 0.778)], 0.014, soft=2.5) * 0.55)
    cv.add('#ffffff', ell(0.79, 0.775, 0.06, 0.014, soft=3.0) * 0.6)
    # quay with a chest of silver and bolts of silk
    cv.shape(poly([(0.585, 1.03), (0.62, 0.885), (XR, 0.885), (XR, 1.03)]), '#8a8478', bevel=0.014)
    cv.shape(poly([(0.685, 0.805), (0.865, 0.805), (0.885, 0.735), (0.705, 0.735)]), '#4e2e18', bevel=0.01)
    cv.shape(rect(0.685, 0.80, 0.865, 0.89), '#6a4426', bevel=0.012)
    for x in (0.705, 0.845):
        D(cv, rect(x - 0.009, 0.80, x + 0.009, 0.89), '#3a3230', bevel=0.003)
    cv.shape(ell(0.775, 0.805, 0.082, 0.026), '#e2e8ee', bevel=0.012, gloss=0.9, shadow=0)
    cv.glow(ell(0.775, 0.80, 0.06, 0.02), '#ffffff', 0.02, 0.5)
    cv.shape(rrect(0.875, 0.835, 0.955, 0.89, 0.02), '#c0284a', bevel=0.02, gloss=0.5)
    cv.shape(rrect(0.885, 0.785, 0.95, 0.838, 0.02), '#2f8a8a', bevel=0.02, gloss=0.5)
    if WIDE:
        barrel(cv, 1.06, 0.89, 0.14)
        cv.shape(rrect(1.13, 0.80, 1.24, 0.89, 0.012), '#b89a5a', bevel=0.016)
        cv.shape(rrect(1.14, 0.735, 1.22, 0.803, 0.02), '#e8c030', bevel=0.02, gloss=0.5)
    return fin(cv, 'gold', 'gold')


def hz_amsterdam_bourse():
    cv = Canvas(3109)
    K.sky(cv, 'day', horizon=0.84, clouds=0.55)
    K.sea(cv, '#3f6a70', 0.835, glint='#d8ecec', waves=0.5)
    hc = ['#b0603c', '#c9a36a', '#8a4030', '#b98a5a', '#7a4a3a', '#c2764a']
    hx = [0.035, 0.965] + ([-0.085, -0.205, 1.085, 1.205] if WIDE else [])
    for i, x in enumerate(hx):
        canal_house(cv, x, 0.815, 0.115, 0.30 + 0.04 * ((i * 3) % 3), hc[i % 6], gable='step' if i % 2 == 0 else 'bell')
    brick, stone, slate = '#a8523a', '#eadfc6', '#46546a'
    base = 0.815
    cv.shape(poly([(0.105, 0.525), (0.165, 0.415), (0.835, 0.415), (0.895, 0.525)]), slate, bevel=0.014)
    body = rect(0.13, 0.515, 0.87, base)
    cv.shape(body, brick, bevel=0.014)
    cv.mul(courses(0.515, base, 14) * body, 0.12)
    cv.over(stone, union(band(0.60, 0.615), band(0.515, 0.527)) * body * 0.95)
    for gx in (0.205, 0.795):                                         # stepped end gables
        gm = Z()
        for i in range(4):
            ww = 0.15 * (1 - 0.23 * i)
            gm = union(gm, rect(gx - ww / 2, 0.515 - (i + 1) * 0.034, gx + ww / 2, 0.52))
        cv.shape(gm, brick, bevel=0.01, shadow=0.2)
        D(cv, rect(gx - 0.016, 0.455, gx + 0.016, 0.50), '#2c3446', bevel=0.003, gloss=0, outline=0.4, ow=0.005)
    for x in (0.22, 0.36, 0.50, 0.64, 0.78):                          # the arcade
        cv.shape(union(rect(x - 0.058, 0.69, x + 0.058, base), ell(x, 0.69, 0.058)), stone, bevel=0.008, shadow=0, outline=0.35, ow=0.006)
        D(cv, union(rect(x - 0.044, 0.69, x + 0.044, base), ell(x, 0.69, 0.044)), '#2a1c18', bevel=0.01, depth=-0.8, gloss=0)
    for x in (0.305, 0.375, 0.625, 0.695):
        D(cv, rect(x - 0.02, 0.538, x + 0.02, 0.588), '#2c3446', bevel=0.003, gloss=0, outline=0.5, ow=0.006)
    cv.shape(rect(0.437, 0.275, 0.563, 0.53), brick, bevel=0.012)      # clock tower
    cv.over(stone, union(rect(0.437, 0.275, 0.452, 0.53), rect(0.548, 0.275, 0.563, 0.53)) * 0.85)
    cv.shape(rect(0.425, 0.262, 0.575, 0.288), stone, bevel=0.008)
    cv.shape(ell(0.5, 0.36, 0.047), '#f4efe0', bevel=0.012, depth=-0.6, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(ring(0.5, 0.36, 0.047, 0.047, 0.012), '#e0b84a', bevel=0.005, gloss=0.6, shadow=0, outline=0)
    cv.over('#1c1c24', union(line([(0.5, 0.36), (0.5, 0.325)], 0.008), line([(0.5, 0.36), (0.522, 0.372)], 0.008)))
    cv.shape(rect(0.455, 0.20, 0.545, 0.265), stone, bevel=0.01)
    for x in (0.478, 0.522):
        D(cv, union(rect(x - 0.011, 0.225, x + 0.011, 0.262), ell(x, 0.225, 0.011)), '#2a1c18', bevel=0.003, gloss=0)
    K.dome(cv, 0.5, 0.203, 0.058, 0.05, '#5a6a80', finial=None, gloss=0.4)
    cv.shape(rect(0.488, 0.125, 0.512, 0.158), stone, bevel=0.005, shadow=0)
    cv.shape(ell(0.5, 0.118, 0.024, 0.02), '#5a6a80', bevel=0.012, gloss=0.4, shadow=0)
    cv.shape(poly([(0.492, 0.105), (0.5, 0.068), (0.508, 0.105)]), '#5a6a80', bevel=0.004, shadow=0)
    cv.shape(ell(0.5, 0.068, 0.01), K.GOLD, bevel=0.005, gloss=0.8, shadow=0)
    cv.shape(band(0.812, 0.848), '#b8ac98', bevel=0.008, shadow=0.2, outline=0.4)     # quay
    cv.over('#a8523a', blur(rect(0.13, 0.86, 0.87, 0.98), 0.02) * 0.22)
    crowd(cv, [0.29, 0.43, 0.57, 0.71], 0.834, 0.105, ['#1f2430', '#3a2a22', '#2a3a34', '#4a2a2a'], hat=1)
    cv.shape(poly([(0.12, 0.895), (0.40, 0.895), (0.365, 0.94), (0.15, 0.94)]), '#4e3420', bevel=0.012)   # barge
    cv.shape(rrect(0.19, 0.862, 0.33, 0.90, 0.01), '#c9a36a', bevel=0.012)
    cv.shape(person(0.37, 0.90, 0.09, 1), '#2a2a34', bevel=0.005, shadow=0.15, outline=0.4, ow=0.006)
    if WIDE:
        K.bridge(cv, 1.0, XR, deck=0.80, base=0.93, n=2, col='#b8ac98', thick=0.03)
        K.tree(cv, -0.16, 0.82, 0.18)
    return fin(cv, 'gold', 'gold')


def hz_turtle_ship_yards():
    cv = Canvas(3110)
    K.sky(cv, 'noon', horizon=0.62, clouds=0.3)
    K.hills(cv, 0.50, '#7f9aa0', 0.05)
    K.hills(cv, 0.56, '#5f8a78', 0.03)
    K.sea(cv, '#2f7f86', 0.62, glint='#e8fff4', waves=0.5)
    wood, dk = '#8a5c34', '#4e3018'
    if WIDE:                                                          # the yard: a hull in frame on the beach, a rocky islet
        cv.shape(poly([(XL, 0.60), (-0.02, 0.60), (0.05, 0.66), (XL, 0.70)]), '#b89a6a', bevel=0.01, shadow=0.15)
        km = line([(-0.225, 0.655), (-0.045, 0.655)], 0.012)
        for x in (-0.20, -0.16, -0.12, -0.08):
            km = union(km, arc(x, 0.60, 0.018, 0.055, 0, 180, 0.008))
        cv.shape(km, '#c9a36a', bevel=0.004, shadow=0.2, outline=0.45, ow=0.007)
        cv.shape(poly([(1.02, 0.64), (1.08, 0.56), (1.17, 0.54), (1.25, 0.64)], soft=1.5), '#5f6a5a', bevel=0.02)
        K.tree(cv, 1.10, 0.565, 0.12, 'pine')
        K.tree(cv, 1.17, 0.55, 0.10, 'pine')
    for (mx, top, x0, x1, y0, y1) in ((0.335, 0.20, 0.235, 0.435, 0.225, 0.445), (0.565, 0.15, 0.455, 0.675, 0.175, 0.43)):
        cv.shape(rect(mx - 0.009, top, mx + 0.009, 0.50), dk, bevel=0.004, shadow=0.15, outline=0.4, ow=0.007)
        sm = rect(x0, y0, x1, y1)
        cv.shape(sm, '#dcc48e', bevel=0.012, gloss=0.1, shadow=0.25)
        bm = Z()
        for k in range(1, 5):
            y = y0 + (y1 - y0) * k / 5.0
            bm = union(bm, rect(x0, y - 0.004, x1, y + 0.004))
        cv.over('#8a6a40', bm * sm * 0.8)
        flagp(cv, mx + 0.009, top, 0.075, 0.035, '#c0392b')
    cv.shape(poly([(0.085, 0.59), (0.14, 0.59), (0.118, 0.50), (0.078, 0.455), (0.095, 0.53)]), wood, bevel=0.01)   # stern tail
    hull = poly([(0.085, 0.585), (0.80, 0.585), (0.775, 0.755), (0.135, 0.755), (0.095, 0.66)])
    cv.shape(hull, wood, bevel=0.02, depth=1.2)
    cv.mul(courses(0.585, 0.755, 5) * hull, 0.2)
    for x in np.arange(0.17, 0.75, 0.083):
        D(cv, rect(x - 0.018, 0.618, x + 0.018, 0.658), '#1c1410', bevel=0.004, gloss=0)
    rcx, rcy, rrx, rry = 0.445, 0.60, 0.365, 0.175
    roof = ell(rcx, rcy, rrx, rry) * band(0, 0.602)
    cv.shape(roof, '#3f6652', bevel=0.06, depth=1.3, gloss=0.25)
    hx = Z()
    for k in range(-8, 9):
        x = rcx + k * 0.055
        hx = union(hx, line([(x - 0.09, 0.60), (x + 0.09, 0.42)], 0.005, round_caps=False),
                   line([(x + 0.09, 0.60), (x - 0.09, 0.42)], 0.005, round_caps=False))
    cv.mul(hx * roof, 0.3)
    sp = Z()
    for i in range(11):                                               # iron spikes
        a = math.radians(200 + i * 14)
        px, py = rcx + rrx * math.cos(a), rcy + rry * math.sin(a)
        nx, ny = math.cos(a) / rrx, math.sin(a) / rry
        nl = math.hypot(nx, ny)
        nx, ny = nx / nl, ny / nl
        sp = union(sp, poly([(px + ny * 0.014 - nx * 0.01, py - nx * 0.014 - ny * 0.01), (px + nx * 0.045, py + ny * 0.045),
                             (px - ny * 0.014 - nx * 0.01, py + nx * 0.014 - ny * 0.01)]))
    for (u, v) in ((-0.22, 0.045), (-0.11, 0.075), (0.0, 0.085), (0.11, 0.075), (0.22, 0.045), (-0.165, 0.12), (-0.055, 0.135), (0.055, 0.135), (0.165, 0.12)):
        sp = union(sp, poly([(rcx + u - 0.012, rcy - v), (rcx + u, rcy - v - 0.04), (rcx + u + 0.012, rcy - v)]))
    cv.shape(sp, '#d8dce0', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.5, ow=0.006)
    g = '#5a9a50'                                                     # dragon figurehead
    cv.shape(line([(0.775, 0.59), (0.815, 0.52), (0.84, 0.475)], 0.05), g, bevel=0.016, gloss=0.3)
    head = union(ell(0.862, 0.452, 0.05, 0.036), poly([(0.86, 0.43), (0.928, 0.44), (0.93, 0.462), (0.87, 0.47)]),
                 poly([(0.85, 0.475), (0.915, 0.487), (0.91, 0.505), (0.85, 0.50)]))
    cv.shape(head, g, bevel=0.014, gloss=0.3)
    D(cv, poly([(0.875, 0.468), (0.925, 0.466), (0.912, 0.486), (0.875, 0.48)]), '#c0281e', bevel=0.003)
    cv.shape(union(line([(0.835, 0.43), (0.80, 0.385)], 0.012), line([(0.855, 0.42), (0.84, 0.375)], 0.012)), '#f0c850', bevel=0.004,
             shadow=0.1, outline=0.4, ow=0.006)
    D(cv, ell(0.872, 0.442, 0.009), '#fff6d0', bevel=0.003, outline=0.5, ow=0.004)
    om = Z()
    for x in np.arange(0.20, 0.74, 0.083):
        om = union(om, line([(x, 0.70), (x - 0.06, 0.845)], 0.012))
    cv.shape(om, '#d9b880', bevel=0.004, shadow=0.15, outline=0.45, ow=0.007)
    cv.add('#ffffff', line([(0.10, 0.765), (0.45, 0.772), (0.80, 0.762)], 0.014, soft=2.5) * 0.5)
    dock = poly([(XL, 0.875), (0.33, 0.875), (0.36, 0.905), (0.36, 1.03), (XL, 1.03)])           # slip in the foreground
    cv.shape(dock, '#a07a48', bevel=0.012)
    cv.mul(courses(0.875, 1.0, 4) * dock, 0.25)
    for (x, y) in ((0.12, 0.85), (0.195, 0.85), (0.157, 0.795)):
        cv.shape(ell(x, y, 0.038), '#c9a36a', bevel=0.014, shadow=0.2)
        D(cv, ell(x, y, 0.015), '#8a6238', bevel=0.004)
    return fin(cv, 'gold', 'gold')


def hz_leeuwenhoeks_microscopes():
    cv = Canvas(3111)
    K.interior(cv, '#14222a', '#2f505c', cx=0.6, cy=0.45)
    br, bd = '#d2a444', '#8a6420'
    fx, fy, fr = 0.64, 0.44, 0.25
    L = (0.243, 0.583)
    cv.add('#dff6ee', poly([L, (0.405, 0.302), (0.539, 0.693)], soft=1.5) * 0.2)
    if WIDE:
        for (x, y, a) in ((-0.14, 0.30, 8), (-0.04, 0.60, -10), (-0.17, 0.74, 4)):
            cv.shape(rot(rrect(x - 0.042, y - 0.075, x + 0.042, y + 0.075, 0.015), a, x, y), br, bevel=0.012, gloss=0.6)
            cv.shape(rot(ell(x, y - 0.04, 0.012), a, x, y), '#eaf8f8', bevel=0.005, gloss=0.9, shadow=0, outline=0.6, ow=0.005)
        X.flask(cv, 1.11, 0.90, 0.36, liquid='#8fd0b0')
        cv.shape(rrect(1.19, 0.70, 1.235, 0.90, 0.02), '#d6eef6', bevel=0.016, gloss=0.7)
    disc = ell(fx, fy, fr)
    cv.shape(ell(fx, fy, fr + 0.022), br, bevel=0.012, gloss=0.6)
    cv.shape(disc, rgrad(fx - 0.05, fy - 0.06, fr * 1.25, '#e4f7ee', '#86c6b4'), bevel=0.02, depth=-0.8, gloss=0, shadow=0, outline=0.5, grad=0)
    am = Z()
    for (x, y, a) in ((0.60, 0.275, 30), (0.80, 0.33, -40), (0.615, 0.615, -20), (0.815, 0.545, 15), (0.47, 0.50, 70)):
        am = union(am, rot(rrect(x - 0.036, y - 0.012, x + 0.036, y + 0.012, 0.012), a, x, y))
    for (x, y, a) in ((0.73, 0.635, 12), (0.71, 0.255, -8)):
        pts = [(x - 0.06 + 0.12 * t / 12.0, y + 0.018 * math.sin(t * 1.6)) for t in range(13)]
        am = union(am, rot(line(pts, 0.011), a, x, y))
    for k in range(4):
        am = union(am, ell(0.60 + k * 0.03, 0.555 - k * 0.012, 0.014))
    cv.over('#2f6a7a', am * disc * 0.85)
    cv.shape(rot(ell(0.70, 0.43, 0.088, 0.052), 20, 0.70, 0.43) * disc, '#e6a8b4', bevel=0.03, gloss=0.3, shadow=0.15, outline=0.5, ow=0.008)
    D(cv, ell(0.715, 0.425, 0.024, 0.017), '#a04a6a', bevel=0.006)
    cv.shape(line([(0.555, 0.44), (0.535, 0.47), (0.55, 0.50), (0.525, 0.53), (0.535, 0.565)], 0.01) * disc, '#5a8a3a', bevel=0, shadow=0,
             outline=0.4, ow=0.005)
    cv.shape(union(ell(0.555, 0.40, 0.045, 0.04) * rect(0.0, 0.40, 1.0, 1.0), poly([(0.51, 0.402), (0.60, 0.402), (0.612, 0.385), (0.498, 0.385)])) * disc,
             '#b8d05a', bevel=0.014, gloss=0.3, shadow=0.15, outline=0.5, ow=0.007)
    mx, my, ma = 0.22, 0.675, -14                                     # the little brass microscope
    R_ = lambda m: rot(m, ma, mx, my)
    cv.shape(R_(rect(mx - 0.012, my + 0.02, mx + 0.012, my + 0.235)), bd, bevel=0.006, gloss=0.5)
    cv.shape(R_(rrect(mx - 0.04, my + 0.205, mx + 0.04, my + 0.245, 0.015)), br, bevel=0.012, gloss=0.6)
    cv.shape(R_(rrect(mx - 0.095, my - 0.155, mx + 0.095, my + 0.155, 0.03)), br, bevel=0.016, depth=1.2, gloss=0.6)
    cv.shape(R_(rect(mx - 0.035, my - 0.01, mx + 0.035, my + 0.05)), bd, bevel=0.008, gloss=0.4, shadow=0.2)
    cv.shape(R_(poly([(mx - 0.009, my - 0.01), (mx + 0.009, my - 0.01), (mx, my - 0.075)])), '#5a5a64', bevel=0.003, shadow=0.1, outline=0.4, ow=0.005)
    for (dx, dy) in ((-0.07, -0.13), (0.07, -0.13), (-0.07, 0.13), (0.07, 0.13)):
        D(cv, R_(ell(mx + dx, my + dy, 0.011)), bd, bevel=0.004, gloss=0.5)
    lens = R_(ell(mx, my - 0.095, 0.022))
    cv.glow(lens, '#dff6ee', 0.02, 0.8)
    cv.shape(lens, '#eaf8f8', bevel=0.01, gloss=0.9, shadow=0, outline=0.6, ow=0.006)
    return fin(cv, 'gold', 'gold')


def hz_linnaean_garden():
    cv = Canvas(3112)
    K.sky(cv, 'day', horizon=0.47, clouds=0.4)
    for i, x in enumerate(np.arange(XMIN - 0.05, XMAX + 0.1, 0.105)):
        K.tree(cv, float(x) + 0.02 * ((i * 7) % 3), 0.475, 0.26 + 0.05 * ((i * 5) % 3), leaf=['#3f7a3c', '#4f8a44', '#356a34'][i % 3])
    groundband(cv, 0.465, '#cdbb8c', 0.12)                            # gravel walks
    och, wh = '#e2bc62', '#f6f1e2'
    cv.shape(rect(0.24, 0.335, 0.76, 0.485), och, bevel=0.012)         # the orangery
    cv.shape(rect(0.225, 0.312, 0.775, 0.342), '#6a5244', bevel=0.008)
    for x in (0.285, 0.345, 0.655, 0.715):
        D(cv, union(rect(x - 0.02, 0.385, x + 0.02, 0.47), ell(x, 0.385, 0.02)), '#3a4a5e', bevel=0.004, gloss=0.3, outline=0.45, ow=0.006)
    cv.shape(rect(0.395, 0.32, 0.605, 0.485), '#5a4a40', bevel=0.008)
    K.columns(cv, 0.40, 0.60, 0.33, 0.485, 4, wh)
    cv.shape(poly([(0.375, 0.33), (0.5, 0.245), (0.625, 0.33)]), wh, bevel=0.016)
    D(cv, poly([(0.42, 0.317), (0.5, 0.265), (0.58, 0.317)]), och, bevel=0.006, outline=0.3, ow=0.005)
    cv.shape(rect(0.39, 0.482, 0.61, 0.502), wh, bevel=0.005, shadow=0.15)
    VPy, By = 0.385, 0.955

    def PX(u, y):
        return 0.5 + u * (y - VPy) / (By - VPy)

    ys = [0.52, 0.60, 0.725, 0.905]
    greens = ['#5aa54e', '#3f8a46', '#77b85e', '#4a9658', '#6aa844', '#2f7a4a']
    flw = ['#e0483c', '#f2d23a', '#b060d0', '#f6f6f0', '#f08ab0', '#f0903a']
    umax = 3.2 if WIDE else 1.5
    k = 0
    for r in range(3):
        ya, yb = ys[r] + (0.0 if r == 0 else 0.016 + 0.004 * r), ys[r + 1]
        sc = (yb - VPy) / (By - VPy)
        u = 0.16
        while u < umax:
            for sgn in (-1, 1):
                if abs(PX(sgn * u, ya) - 0.5) > (XMAX - 0.45):
                    continue
                bed = poly([(PX(sgn * u, ya), ya), (PX(sgn * (u + 0.34), ya), ya), (PX(sgn * (u + 0.34), yb), yb), (PX(sgn * u, yb), yb)])
                cv.shape(bed, greens[k % 6], bevel=0.012, shadow=0.2, outline=0.5, ow=0.008)
                fm = Z()
                for j in range(7):
                    t, v = cv.rng.random(), cv.rng.random()
                    y = ya + (yb - ya) * (0.2 + 0.6 * v)
                    fm = union(fm, ell(PX(sgn * (u + 0.34 * (0.12 + 0.76 * t)), y), y, 0.006 + 0.009 * sc, 0.005 + 0.007 * sc))
                cv.over(flw[(k * 5 + r) % 6], fm * bed)
                xc = PX(sgn * (u + 0.17), yb)
                cv.shape(rect(xc - 0.02 * sc, yb - 0.04 * sc, xc + 0.02 * sc, yb - 0.008 * sc), '#faf6e8', bevel=0.003, shadow=0.2,
                         outline=0.55, ow=0.005)                    # plant label
                k += 1
            u += 0.40
    cv.shape(ell(0.5, 0.675, 0.078, 0.025), '#ddd2b4', bevel=0.006, shadow=0.15)
    D(cv, ell(0.5, 0.675, 0.062, 0.017), '#4f9ad0', bevel=0.006, depth=-0.8, gloss=0.5)
    for x in (0.365, 0.635):                                          # orange trees in tubs
        cv.shape(rect(x - 0.02, 0.505, x + 0.02, 0.54), wh, bevel=0.006)
        cv.shape(ell(x, 0.468, 0.042), '#2f7a3a', bevel=0.02, shadow=0.2)
        for (dx, dy) in ((-0.016, -0.01), (0.012, 0.012), (0.018, -0.018), (-0.005, 0.02)):
            D(cv, ell(x + dx, 0.468 + dy, 0.009), '#f59a2c', bevel=0.003)
    return fin(cv, 'gold', 'gold')


def palm_mask(cx, base, s):
    m = line([(cx, base), (cx + s * 0.03, base - s * 0.5), (cx, base - s * 0.8)], s * 0.06)
    tx, ty = cx, base - s * 0.8
    for a in (-165, -130, -100, -80, -50, -15, 15, 195):
        ex, ey = tx + s * 0.40 * math.cos(math.radians(a)), ty + s * 0.40 * math.sin(math.radians(a)) + s * 0.10
        mx, my = tx + s * 0.24 * math.cos(math.radians(a)), ty + s * 0.24 * math.sin(math.radians(a)) - s * 0.04
        m = union(m, line([(tx, ty), (mx, my), (ex, ey)], s * 0.07))
    return m


def hz_kew_gardens():
    cv = Canvas(3113)
    K.sky(cv, 'arctic', horizon=0.74, clouds=0.5)
    for i, x in enumerate(np.arange(XMIN - 0.05, XMAX + 0.1, 0.13)):
        K.tree(cv, float(x), 0.75, 0.34 + 0.06 * ((i * 5) % 3), leaf=['#3f7a3c', '#4f8a44', '#356a34'][i % 3])
    groundband(cv, 0.735, '#5fa04e', 0.15)
    gy = 0.745
    wing = union(rrect(0.065, 0.575, 0.935, gy + 0.06, 0.09), rrect(0.11, 0.49, 0.89, 0.66, 0.075)) * band(0, gy)
    cen_lo = ell(0.5, gy, 0.255, 0.275) * band(0, gy)
    cen_hi = ell(0.5, 0.50, 0.165, 0.25) * band(0, 0.505)
    house = union(wing, cen_lo, cen_hi)
    cv.shape(house, '#d2ecee', bevel=0.03, depth=1.2, gloss=0.5, shadow=0.3)
    pm = Z()
    for (px, s) in ((0.5, 0.42), (0.385, 0.27), (0.615, 0.28), (0.215, 0.18), (0.785, 0.18), (0.125, 0.12), (0.875, 0.12), (0.30, 0.15), (0.70, 0.15)):
        pm = union(pm, palm_mask(px, gy - 0.005, s))
    cv.over('#2f8a4a', pm * house * 0.82)
    rb = Z()
    for k in (0.25, 0.5, 0.75, 1.0):
        rb = union(rb, arc(0.5, 0.50, 0.165 * k, 0.25, 180, 360, 0.006), arc(0.5, gy, 0.255 * k, 0.275, 180, 360, 0.006))
    rb = union(rb, rect(0.497, 0.25, 0.503, gy))
    for x in np.arange(0.11, 0.90, 0.052):
        if abs(x - 0.5) > 0.265:
            rb = union(rb, rect(x - 0.003, 0.49, x + 0.003, gy))
    for y in (0.58, 0.66):
        rb = union(rb, rect(0.065, y - 0.004, 0.935, y + 0.004))
    rb = union(rb, rect(0.335, 0.498, 0.665, 0.507))
    cv.over('#ffffff', rb * house * 0.8)
    cv.add('#ffffff', ell(0.44, 0.35, 0.045, 0.085, soft=4.0) * house * 0.4)
    cv.shape(rect(0.055, gy - 0.012, 0.945, gy + 0.018), '#e6dfcc', bevel=0.006, shadow=0.15)
    D(cv, union(rect(0.478, 0.69, 0.522, gy - 0.012), ell(0.5, 0.69, 0.022)), '#6f8f90', bevel=0.004, outline=0.5, ow=0.006)
    for (x, c) in ((0.17, '#e0483c'), (0.83, '#f2d23a')) + (((-0.12, '#f2d23a'), (1.12, '#e0483c')) if WIDE else ()):
        cv.shape(ell(x, 0.80, 0.085, 0.022), '#3f8a46', bevel=0.008, shadow=0.15)
        for j in range(8):
            D(cv, ell(x - 0.06 + j * 0.017, 0.80 + 0.008 * ((j * 3) % 3 - 1), 0.009, 0.007), c, bevel=0.003)
    pond = ell(0.5, 0.885, 0.36, 0.058)
    cv.shape(ell(0.5, 0.885, 0.378, 0.07), '#ddd4b8', bevel=0.006, shadow=0.15)
    cv.shape(pond, vgrad('#8fcdf0', '#3f7fb8', 0.83, 0.95), bevel=0.01, depth=-0.8, gloss=0.3, shadow=0, outline=0.4, grad=0)
    cv.over('#eef8f8', ell(0.5, 0.86, 0.17, 0.02, soft=3.0) * pond * 0.5)
    for (x, y) in ((0.28, 0.895), (0.36, 0.915), (0.66, 0.90), (0.74, 0.885), (0.55, 0.92)):
        D(cv, ell(x, y, 0.024, 0.009), '#3f8a4a', bevel=0.004)
    D(cv, ell(0.365, 0.912, 0.008), '#f6b0c8', bevel=0.003)
    return fin(cv, 'gold', 'gold')


def pulley_block(cv, cx, cy, s):
    """A ship's wooden pulley block: shell, sheave and pin."""
    shell = rrect(cx - s * 0.36, cy - s * 0.5, cx + s * 0.36, cy + s * 0.5, s * 0.3)
    cv.shape(shell, '#d0a060', bevel=s * 0.14, depth=1.3, gloss=0.3)
    cv.mul(union(rect(cx - s * 0.36, cy - s * 0.445, cx + s * 0.36, cy - s * 0.405), rect(cx - s * 0.36, cy + s * 0.405, cx + s * 0.36, cy + s * 0.445)) * shell, 0.3)
    D(cv, rrect(cx - s * 0.2, cy - s * 0.3, cx + s * 0.2, cy + s * 0.3, s * 0.1), '#3a2414', bevel=0.006, depth=-0.8, gloss=0)
    D(cv, ell(cx, cy, s * 0.22), '#ecd292', bevel=s * 0.07, gloss=0.5, outline=0.4, ow=0.006)
    D(cv, ell(cx, cy, s * 0.06), '#4a4a50', bevel=0.004)


def hz_portsmouth_block_mills():
    cv = Canvas(3114)
    wallfill(cv, '#9a5640', '#6a3a2c', 0.72, tex=0.2)
    cv.mul(courses(0.0, 0.72, 16), 0.14)
    for x in ([0.76] + ([-0.10, 1.16] if WIDE else [])):
        window(cv, x, 0.20, 0.22, 0.40, sky=('#b8d0e6', '#f2f6f8'), frame='#e8e2d4', arch=True, nx=3, ny=5, glow=0.35)
    lightpool(cv, 0.76, 0.4, 0.6, '#fff0d0', 0.22)
    iron = '#4a5560'
    px = [0.42] + ([-0.14, 1.02] if WIDE else [])
    for x in px:                                                      # leather belts from the line shaft
        bl = union(line([(x - 0.062, 0.15), (x - 0.095, 0.50)], 0.016), line([(x + 0.062, 0.15), (x + 0.095, 0.50)], 0.016))
        cv.shape(bl, '#d2aa6a', bevel=0.004, shadow=0.2, outline=0.5, ow=0.007)
    cv.shape(band(0.134, 0.166), iron, bevel=0.008, gloss=0.5, shadow=0.25, outline=0.5)
    for x in px + [0.86]:
        cv.shape(ell(x, 0.15, 0.064), '#6a7682', bevel=0.016, gloss=0.5)
        D(cv, ell(x, 0.15, 0.02), iron, bevel=0.006)
    mi = '#35484a'
    for x0 in ([0.0] + ([-0.56, 0.60] if WIDE else [])):              # block-making engines
        cv.shape(rect(x0 + 0.20, 0.64, x0 + 0.70, 0.725), mi, bevel=0.012, gloss=0.3)
        for x in (0.235, 0.645):
            cv.shape(rect(x0 + x - 0.022, 0.36, x0 + x + 0.022, 0.65), mi, bevel=0.01, gloss=0.3)
        cv.shape(rect(x0 + 0.20, 0.335, x0 + 0.68, 0.375), mi, bevel=0.01, gloss=0.3)
        wx = x0 + 0.42
        sp = ring(wx, 0.50, 0.085, 0.085, 0.026)
        for a in range(0, 180, 45):
            sp = union(sp, rot(rect(wx - 0.085, 0.50 - 0.006, wx + 0.085, 0.50 + 0.006), a, wx, 0.50))
        cv.shape(sp, '#62747a', bevel=0.008, gloss=0.5, shadow=0.3)
        cv.shape(ell(wx, 0.50, 0.024), '#c9a14a', bevel=0.01, gloss=0.6, shadow=0)
        cv.shape(rect(x0 + 0.545, 0.375, x0 + 0.615, 0.52), '#62747a', bevel=0.008, gloss=0.4)
        cv.shape(poly([(x0 + 0.568, 0.52), (x0 + 0.592, 0.52), (x0 + 0.58, 0.59)]), '#c8d0d8', bevel=0.003, gloss=0.7, shadow=0, outline=0.4, ow=0.005)
        cv.shape(rrect(x0 + 0.535, 0.588, x0 + 0.625, 0.645, 0.012), '#d0a060', bevel=0.012, gloss=0.2)
    floorband(cv, 0.72, '#6a4a2e', edge='#8a6238')
    for k in (range(-2, 6) if WIDE else range(0, 4)):                 # the product: identical pulley blocks
        pulley_block(cv, 0.17 + 0.22 * k, 0.842, 0.19)
    return fin(cv, 'gold', 'gold')


def hz_uraniborg():
    cv = Canvas(3115)
    K.sky(cv, 'night', horizon=0.58, clouds=0.15)
    K.stars(cv, 70, region=lambda x, y: y < 0.52)
    cv.add('#cfe4ff', blur(poly([(0.775, 0.225), (0.90, 0.075), (0.955, 0.125)]), 0.012) * 0.75)    # the great comet
    cv.glow(ell(0.775, 0.225, 0.014), '#e6f2ff', 0.03, 0.9)
    cv.over('#ffffff', ell(0.775, 0.225, 0.012, soft=1.2))
    K.sea(cv, '#16345a', 0.58, glint='#bcd6ff', waves=0.35)
    K.hills(cv, 0.665, '#3f6e4c', 0.012, seed_scale=2)
    if WIDE:
        X.windmill(cv, -0.13, 0.80, 0.30, col='#cfc8b8')
        for x in (1.08, 1.17):                                        # Stjerneborg's observatory domes
            K.dome(cv, x, 0.80, 0.045, 0.05, '#5fb09c', finial=None)
            cv.shape(rect(x - 0.055, 0.795, x + 0.055, 0.815), '#b8a878', bevel=0.005)
    dia = poly([(0.5, 0.665), (0.93, 0.80), (0.5, 0.935), (0.07, 0.80)])
    cv.shape(dia, '#a89a70', bevel=0.012, shadow=0.25)
    inner = poly([(0.5, 0.685), (0.87, 0.80), (0.5, 0.915), (0.13, 0.80)])
    cv.shape(inner, '#4a8a56', bevel=0.008, depth=-0.6, shadow=0, outline=0.3, gloss=0)
    cv.over('#cdbf94', union(line([(0.13, 0.80), (0.87, 0.80)], 0.022), line([(0.5, 0.685), (0.5, 0.915)], 0.034)) * inner * 0.95)
    om = Z()
    for (u, v) in ((0.2, 0.3), (0.38, 0.3), (0.56, 0.22), (0.25, 0.58), (0.42, 0.52), (0.72, 0.16)):
        for su in (-1, 1):
            for sv in (-1, 1):
                om = union(om, ell(0.5 + su * u * 0.37, 0.80 + sv * v * 0.115, 0.017, 0.012))
    cv.over('#2a623a', om * inner * 0.95)
    brick, trim, cop = '#b0644c', '#e8dcc0', '#5fb09c'
    for sx in (-1, 1):
        x = 0.5 + sx * 0.205
        K.tower(cv, x, 0.80, 0.235, 0.115, brick, roof='onion', roofcol=cop, windows=1)
        cv.shape(rect(x - 0.07, 0.56, x + 0.07, 0.585), trim, bevel=0.006, shadow=0.15)
    cv.shape(rect(0.375, 0.50, 0.625, 0.80), brick, bevel=0.014)
    cv.over(trim, union(band(0.60, 0.612), band(0.50, 0.512), rect(0.375, 0.5, 0.39, 0.8), rect(0.61, 0.5, 0.625, 0.8)) * rect(0.375, 0.50, 0.625, 0.80) * 0.9)
    cv.shape(poly([(0.385, 0.505), (0.43, 0.435), (0.57, 0.435), (0.615, 0.505)]), brick, bevel=0.012, shadow=0.2)
    cv.shape(rect(0.42, 0.425, 0.58, 0.445), trim, bevel=0.005, shadow=0)
    wn = Z()
    for x in (0.42, 0.5, 0.58):
        wn = union(wn, rect(x - 0.017, 0.535, x + 0.017, 0.585))
    for x in (0.42, 0.58):
        wn = union(wn, rect(x - 0.017, 0.64, x + 0.017, 0.70))
    cv.glow(wn, '#ffc060', 0.02, 0.5)
    cv.over('#ffd98a', wn)
    D(cv, union(rect(0.474, 0.70, 0.526, 0.80), ell(0.5, 0.70, 0.026)), '#3a2418', bevel=0.005, gloss=0, outline=0.5, ow=0.008)
    cv.shape(rect(0.452, 0.355, 0.548, 0.44), trim, bevel=0.012)       # lantern storey
    for x in (0.478, 0.522):
        D(cv, union(rect(x - 0.012, 0.385, x + 0.012, 0.435), ell(x, 0.385, 0.012)), '#2a2233', bevel=0.003, gloss=0)
    cv.shape(union(ell(0.5, 0.325, 0.082, 0.06), poly([(0.468, 0.285), (0.5, 0.205), (0.532, 0.285)])), cop, bevel=0.03, gloss=0.6)
    cv.shape(ell(0.5, 0.205, 0.027, 0.024), cop, bevel=0.012, gloss=0.6, shadow=0)
    cv.shape(poly([(0.492, 0.185), (0.5, 0.105), (0.508, 0.185)]), K.GOLD, bevel=0.004, gloss=0.7, shadow=0)
    qx, qy, qr = 0.09, 0.70, 0.23                                      # the great brass quadrant
    q = union(sub(pie(qx, qy, qr, 0, 90), pie(qx, qy, qr - 0.04, 0, 90)), line([(qx, qy), (qx + qr - 0.012, qy)], 0.024),
              line([(qx, qy), (qx, qy + qr - 0.012)], 0.024))
    cv.shape(q, '#dfb040', bevel=0.008, gloss=0.7, shadow=0.4)
    tk = Z()
    for a in range(10, 90, 10):
        r0, r1 = qr - 0.034, qr - 0.008
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        tk = union(tk, line([(qx + r0 * ca, qy + r0 * sa), (qx + r1 * ca, qy + r1 * sa)], 0.006, round_caps=False))
    cv.mul(tk, 0.55)
    cv.shape(line([(qx, qy), (qx + qr * math.cos(math.radians(38)), qy + qr * math.sin(math.radians(38)))], 0.016), '#8a6420', bevel=0.005,
             gloss=0.5, shadow=0.2)
    cv.shape(ell(qx, qy, 0.022), '#f0cc5a', bevel=0.01, gloss=0.8, shadow=0.1)
    return fin(cv, 'gold', 'gold')


def hz_weather_glass_station():
    cv = Canvas(3116)
    K.sky(cv, 'storm', horizon=0.74, clouds=0.6)
    lightpool(cv, 0.60, 0.02, 0.6, '#ffe9b0', 0.4)
    for (x, y, s) in ((0.16, 0.22, 0.10), (0.84, 0.30, 0.075)) + (((-0.14, 0.34, 0.09), (1.12, 0.18, 0.10)) if WIDE else ()):
        K.puff(cv, x, y, s, n=5, col='#f2f3f4', drift=(0.045, -0.012), a=0.95)
    K.sea(cv, '#3a5f78', 0.74, waves=0.6)
    X.sailship(cv, 0.19, 0.80, 0.25, hull='#5e3a22', sail='#e8dcc0')
    cv.shape(band(0.85, 1.06), '#8f887a', bevel=0.012, shadow=0.2, outline=0.4)       # quay
    cv.mul(courses(0.85, 1.0, 4), 0.15)
    cv.shape(rrect(0.10, 0.80, 0.15, 0.87, 0.012), '#2c2c34', bevel=0.012, gloss=0.4)   # bollard
    wall = '#ece3cc'
    cv.shape(union(rect(0.40, 0.535, 0.86, 0.86), poly([(0.40, 0.54), (0.63, 0.355), (0.86, 0.54)])), wall, bevel=0.014)
    cv.shape(union(line([(0.365, 0.553), (0.63, 0.34)], 0.036), line([(0.63, 0.34), (0.895, 0.553)], 0.036)), '#9a4a34', bevel=0.012, shadow=0.3)
    cv.shape(ell(0.63, 0.475, 0.04), '#f8f4e8', bevel=0.006, shadow=0, outline=0.4, ow=0.006)
    D(cv, ell(0.63, 0.475, 0.027), '#34405c', bevel=0.006, depth=-0.8, gloss=0.3)
    cv.shape(rect(0.693, 0.635, 0.807, 0.86), '#f8f4e8', bevel=0.006, shadow=0, outline=0.4, ow=0.006)
    D(cv, rect(0.705, 0.647, 0.795, 0.86), '#2f5a66', bevel=0.008, gloss=0.2)
    D(cv, ell(0.78, 0.76, 0.008), '#e8c050', bevel=0.003)
    # weather vane
    cv.shape(rect(0.624, 0.125, 0.636, 0.345), '#2c2c34', bevel=0.004, shadow=0.15, outline=0.4, ow=0.006)
    vn = union(rect(0.575, 0.262, 0.685, 0.274), ell(0.575, 0.268, 0.012), ell(0.685, 0.268, 0.012))
    cv.shape(vn, '#2c2c34', bevel=0.004, shadow=0.15, outline=0.4, ow=0.006)
    ar = union(line([(0.52, 0.17), (0.74, 0.17)], 0.016), poly([(0.485, 0.17), (0.545, 0.135), (0.545, 0.205)]),
               poly([(0.715, 0.17), (0.745, 0.125), (0.795, 0.125), (0.77, 0.17), (0.795, 0.215), (0.745, 0.215)]))
    cv.shape(ar, '#e8c050', bevel=0.006, gloss=0.7, shadow=0.2)
    cv.shape(ell(0.63, 0.122, 0.016), '#e8c050', bevel=0.008, gloss=0.8, shadow=0)
    # banjo barometer on the wall
    bx = 0.52
    case = union(ell(bx, 0.735, 0.074), rect(bx - 0.027, 0.575, bx + 0.027, 0.74), poly([(bx - 0.042, 0.582), (bx, 0.548), (bx + 0.042, 0.582)]),
                 ell(bx, 0.822, 0.03))
    cv.shape(case, '#7a3e22', bevel=0.014, gloss=0.4, shadow=0.3)
    D(cv, rect(bx - 0.012, 0.60, bx + 0.012, 0.665), '#d6eef6', bevel=0.004, gloss=0.6)
    D(cv, rect(bx - 0.004, 0.625, bx + 0.004, 0.665), '#c8372c', bevel=0)
    cv.shape(ell(bx, 0.735, 0.053), '#f6f1e0', bevel=0.012, depth=-0.6, gloss=0.3, shadow=0, outline=0.6)
    cv.over('#1c1c24', line([(bx, 0.735), (bx + 0.03, 0.708)], 0.009))
    D(cv, ell(bx, 0.735, 0.009), '#c9a14a', bevel=0.003)
    return fin(cv, 'bronze')


def treeline(cv, y, col, amp=0.02, h=0.04):
    """Ragged band of distant woods along the horizon."""
    n = noise(cv.rng, 9, 2)
    prof = y + (n[0, :] - 0.5) * amp * 2
    m = ((YN >= prof[None, :]) & (YN <= y + h)).astype(np.float32)
    cv.over(col, ndi.gaussian_filter(m, 1.0))


def hz_balloon_field():
    cv = Canvas(3117)
    K.sky(cv, 'day', ground='#6fa24e', horizon=0.82, clouds=0.45)
    treeline(cv, 0.80, '#3f7440', 0.018, 0.035)
    K.tree(cv, 0.87, 0.875, 0.20)
    bx, by, rx, ry = 0.5, 0.345, 0.255, 0.265
    yj = 0.43
    hwj = rx * math.sqrt(1 - ((yj - by) / ry) ** 2)
    yn, hwn = 0.665, 0.045
    env = union(ell(bx, by, rx, ry), poly([(bx - hwj, yj), (bx + hwj, yj), (bx + hwn, yn), (bx - hwn, yn)]))
    hw = np.where(YN < yj, rx * np.sqrt(np.clip(1 - ((YN - by) / ry) ** 2, 1e-4, 1)), hwj + (hwn - hwj) * (YN - yj) / (yn - yj))
    u = np.clip((XN - bx) / np.maximum(hw, 1e-3), -1, 1)
    gi = np.floor((np.arcsin(u) / math.pi + 0.5) * 8 - 1e-6).astype(int)
    col = np.where((gi % 2 == 0)[..., None], C('#c8382c'), C('#f4e8cc')).astype(np.float32)
    rp = Z()
    for k in (-1, -0.4, 0.4, 1):
        rp = union(rp, line([(bx + k * 0.05, 0.67), (bx + k * 0.045, 0.78)], 0.006))
    for sx in (-1, 1):
        rp = union(rp, line([(bx + sx * 0.05, 0.84), (bx + sx * 0.28, 0.915)], 0.007))
    cv.shape(rp, '#5a4630', bevel=0, shadow=0.1, outline=0.3, ow=0.005)
    cv.shape(env, col, bevel=0.10, depth=1.3, gloss=0.35, shadow=0.3)
    cv.over('#2a3f7a', arc(bx, by + 0.03, rx, 0.05, 0, 180, 0.022) * env * 0.92)
    cv.shape(rect(bx - 0.052, 0.655, bx + 0.052, 0.682), '#8a6238', bevel=0.006)
    bk = rrect(bx - 0.058, 0.772, bx + 0.058, 0.85, 0.01)
    cv.shape(bk, '#b98a4a', bevel=0.014)
    wv = Z()
    for i in range(1, 6):
        wv = union(wv, rect(bx - 0.058 + i * 0.0193 - 0.003, 0.772, bx - 0.058 + i * 0.0193 + 0.003, 0.85))
    wv = union(wv, rect(bx - 0.058, 0.795, bx + 0.058, 0.801), rect(bx - 0.058, 0.822, bx + 0.058, 0.828))
    cv.mul(wv * bk, 0.3)
    for sx in (-1, 1):
        cv.shape(rect(bx + sx * 0.28 - 0.01, 0.89, bx + sx * 0.28 + 0.01, 0.935), '#6a4a2e', bevel=0.004)
    cv.shape(person(0.215, 0.935, 0.14, 3), '#3a4a6a', bevel=0.008, shadow=0.25, outline=0.5, ow=0.008)
    return fin(cv, 'bronze')


# ====================================================================== INDUSTRIAL (HI)
def profile_head(cx, cy, r):
    """Mask of a bearded head in left-facing profile (medal relief)."""
    P = [(0.05, -0.62), (-0.14, -0.58), (-0.28, -0.45), (-0.35, -0.27), (-0.37, -0.18), (-0.50, -0.02), (-0.40, 0.04), (-0.43, 0.10),
         (-0.38, 0.15), (-0.42, 0.21), (-0.40, 0.34), (-0.26, 0.47), (-0.10, 0.44), (-0.16, 0.66), (0.42, 0.66), (0.30, 0.42), (0.36, 0.20),
         (0.48, -0.08), (0.44, -0.38), (0.28, -0.56)]
    return poly([(cx + x * r, cy + y * r) for x, y in P], soft=1.2)


def hz_nobel_foundation():
    cv = Canvas(3118)
    wallfill(cv, '#2c4ea2', '#101c48', 0.8, tex=0.12)
    lightpool(cv, 0.5, 0.25, 0.8, '#9fc0ff', 0.3)
    for x in np.arange(-0.30, 1.31, 0.20):                            # colonnade of the hall
        if XMIN - 0.05 < x < XMAX + 0.05:
            cv.shape(rect(x - 0.032, 0.11, x + 0.032, 0.80), '#dfe6f4', bevel=0.02, depth=1.3, shadow=0.25)
            cv.shape(rect(x - 0.046, 0.085, x + 0.046, 0.118), '#eef2fa', bevel=0.006)
    cv.shape(band(-0.05, 0.09), '#c9d2e6', bevel=0.01, shadow=0.25, outline=0.4)
    floorband(cv, 0.80, '#27407a')
    cv.over('#e8c050', band(0.80, 0.812) * 0.9)
    if WIDE:
        for x in (-0.13, 1.13):                                       # flower urns
            cv.shape(poly([(x - 0.05, 0.80), (x + 0.05, 0.80), (x + 0.035, 0.92), (x - 0.035, 0.92)]), '#e6ebf4', bevel=0.016)
            cv.shape(union(ell(x, 0.74, 0.085, 0.06), ell(x - 0.05, 0.77, 0.05, 0.04), ell(x + 0.05, 0.77, 0.05, 0.04)), '#3f8a4a', bevel=0.03)
            for (dx, dy) in ((-0.05, -0.02), (0.0, -0.045), (0.05, -0.015), (-0.02, 0.01), (0.03, 0.012), (-0.075, 0.02), (0.075, 0.025)):
                D(cv, ell(x + dx, 0.745 + dy, 0.016), '#f6dc50', bevel=0.006)
    mx, my, R = 0.5, 0.49, 0.30
    lf = Z()
    for sgn in (-1, 1):                                               # laurel branches
        for i in range(6):
            a = 90 + sgn * (16 + i * 19)
            for tl, dr in ((-28, 0.068), (28, 0.022)):
                px, py = mx + (R + dr) * math.cos(math.radians(a)), my + (R + dr) * math.sin(math.radians(a))
                lf = union(lf, X.leaf(px, py, 0.11, ang=-(a + 90) + tl))
    cv.shape(lf, '#4f9a4a', bevel=0.012, gloss=0.3, shadow=0.3)
    cv.shape(ell(mx, my + R + 0.045, 0.032, 0.026), '#e8bc48', bevel=0.012, gloss=0.7)
    cv.shape(ell(mx, my, R), '#e8bc48', bevel=0.03, depth=1.3, gloss=0.7, shadow=0.4)
    cv.shape(ell(mx, my, R - 0.036), rgrad(mx - 0.08, my - 0.1, R * 1.2, '#f8dc7c', '#c8962c'), bevel=0.014, depth=-0.8, gloss=0.1, shadow=0,
             outline=0.35, grad=0)
    hd = profile_head(mx + 0.012, my + 0.004, R * 0.70)
    cv.shape(hd, '#f4d268', bevel=0.035, depth=1.25, gloss=0.5, shadow=0.3, outline=0.5, ow=0.008)
    cv.mul(arc(mx + 0.075, my - 0.02, 0.02, 0.03, 90, 300, 0.008) * hd, 0.3)
    cv.mul(line([(mx - 0.035, my + 0.062), (mx + 0.01, my + 0.075), (mx + 0.03, my + 0.03)], 0.007) * hd, 0.25)
    cv.add('#ffffff', ell(mx - 0.14, my - 0.17, 0.05, 0.025, soft=4.0) * 0.5)
    return fin(cv, 'gold', 'gold')


def rifle(cv, cx, base, s=0.34, lean=0):
    """A long rifle standing butt-down."""
    st = poly([(cx - s * 0.085, base), (cx + s * 0.10, base), (cx + s * 0.065, base - s * 0.20), (cx + s * 0.045, base - s * 0.62),
               (cx - s * 0.04, base - s * 0.62), (cx - s * 0.055, base - s * 0.24)])
    br = rect(cx - s * 0.025, base - s, cx + s * 0.025, base - s * 0.58)
    bd = union(rect(cx - s * 0.05, base - s * 0.50, cx + s * 0.055, base - s * 0.465), rect(cx - s * 0.04, base - s * 0.80, cx + s * 0.04, base - s * 0.77))
    if lean:
        st, br, bd = (rot(m, lean, cx, base) for m in (st, br, bd))
    cv.shape(br, '#b4bcc8', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=0.007)
    cv.shape(st, '#8a5630', bevel=0.012, gloss=0.3, shadow=0.25)
    D(cv, bd, '#c8d0d8', bevel=0.003, gloss=0.6)


def cannon(cv, cx, base, s=0.2, d=1):
    """Field gun in profile, muzzle towards d."""
    wx, wy, r = cx, base - s * 0.3, s * 0.3
    cv.shape(poly([(cx - d * s * 0.75, base - s * 0.02), (cx - d * s * 0.7, base - s * 0.1), (cx + d * s * 0.1, base - s * 0.42), (cx + d * s * 0.1, base - s * 0.3)]),
             '#5e3a1e', bevel=0.006)
    cv.shape(poly([(cx - d * s * 0.25, base - s * 0.56), (cx + d * s * 0.75, base - s * 0.66), (cx + d * s * 0.75, base - s * 0.54), (cx - d * s * 0.25, base - s * 0.36)]),
             '#3a3f48', bevel=0.012, gloss=0.5)
    wm = ring(wx, wy, r, r, s * 0.07)
    for a in range(0, 180, 30):
        wm = union(wm, rot(rect(wx - r, wy - s * 0.02, wx + r, wy + s * 0.02), a, wx, wy))
    cv.shape(wm, '#6a4a2e', bevel=0.006, shadow=0.25)
    cv.shape(ell(wx, wy, s * 0.07), '#3a3f48', bevel=0.006, shadow=0)


def hz_springfield_armory():
    cv = Canvas(3119)
    K.sky(cv, 'noon', ground='#6f9a52', horizon=0.72, clouds=0.35)
    brick, stone = '#a44e36', '#e6dcc6'
    xa, xb = (-0.14, 1.14) if WIDE else (0.07, 0.93)
    if WIDE:
        for x in (-0.22, 1.22):
            K.tree(cv, x, 0.74, 0.34)
    cv.shape(rect(xa - 0.012, 0.405, xb + 0.012, 0.44), '#4a5568', bevel=0.008)
    body = rect(xa, 0.43, xb, 0.725)
    cv.shape(body, brick, bevel=0.014)
    cv.mul(courses(0.43, 0.725, 12) * body, 0.1)
    cv.over(stone, band(0.572, 0.584) * body * 0.9)
    wm = Z()
    x = 0.63
    while x < xb - 0.03:
        for sx in (x, 1.0 - x):
            for (y0, y1) in ((0.465, 0.548), (0.605, 0.69)):
                wm = union(wm, rect(sx - 0.022, y0, sx + 0.022, y1))
        x += 0.078
    cv.over(stone, np.clip(blur(wm, 0.004) * 2.2, 0, 1) * body * 0.9)
    cv.over('#2c3446', wm * body * 0.95)
    tw = rect(0.415, 0.215, 0.585, 0.725)                             # clock tower
    cv.shape(tw, brick, bevel=0.014)
    cv.over(stone, union(rect(0.415, 0.215, 0.43, 0.725), rect(0.57, 0.215, 0.585, 0.725), rect(0.415, 0.39, 0.585, 0.402)) * 0.85)
    cv.shape(rect(0.398, 0.19, 0.602, 0.225), stone, bevel=0.008)
    for x in (0.425, 0.475, 0.525, 0.575):
        cv.shape(rect(x - 0.017, 0.162, x + 0.017, 0.195), stone, bevel=0.005, shadow=0)
    cv.shape(ell(0.5, 0.305, 0.055), '#f4efe0', bevel=0.012, depth=-0.6, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(ring(0.5, 0.305, 0.055, 0.055, 0.012), '#2c3446', bevel=0.004, shadow=0, outline=0)
    cv.over('#1c1c24', union(line([(0.5, 0.305), (0.5, 0.265)], 0.009), line([(0.5, 0.305), (0.527, 0.318)], 0.009)))
    D(cv, union(rect(0.472, 0.445, 0.528, 0.545), ell(0.5, 0.445, 0.028)), '#2c3446', bevel=0.004, gloss=0, outline=0.5, ow=0.007)
    cv.shape(union(rect(0.455, 0.63, 0.545, 0.725), ell(0.5, 0.63, 0.045)), stone, bevel=0.006, shadow=0, outline=0.4, ow=0.006)
    D(cv, union(rect(0.468, 0.635, 0.532, 0.725), ell(0.5, 0.635, 0.032)), '#3a2418', bevel=0.006, gloss=0)
    cv.shape(rect(0.496, 0.07, 0.504, 0.17), '#d8dce0', bevel=0.003, shadow=0.1, outline=0.5, ow=0.006)
    fl = rect(0.504, 0.078, 0.61, 0.142)
    cv.shape(fl, '#f4f0e8', bevel=0.004, shadow=0.15, outline=0.5, ow=0.007)
    sm = Z()
    for k in range(4):
        sm = union(sm, rect(0.504, 0.078 + k * 0.0183, 0.61, 0.078 + k * 0.0183 + 0.0092))
    cv.over('#c0392b', sm * fl * 0.95)
    cv.over('#2a3f8a', rect(0.504, 0.078, 0.55, 0.112) * fl)
    cv.over('#cdbb8c', poly([(0.47, 0.725), (0.53, 0.725), (0.62, 1.03), (0.38, 1.03)], soft=1.5) * 0.9)
    if WIDE:
        cannon(cv, -0.10, 0.90, 0.22, d=-1)
        cannon(cv, 1.10, 0.90, 0.22, d=1)
    wdk = '#5e3a1e'                                                   # rack of rifles
    for x in (0.10, 0.90):
        cv.shape(rect(x - 0.016, 0.64, x + 0.016, 0.94), wdk, bevel=0.008)
    cv.shape(rect(0.09, 0.725, 0.91, 0.75), wdk, bevel=0.008, shadow=0.2)
    for x in (0.20, 0.32, 0.44, 0.56, 0.68, 0.80):
        rifle(cv, x, 0.925, 0.36)
    cv.shape(rect(0.085, 0.905, 0.915, 0.94), wdk, bevel=0.008)
    return fin(cv, 'gold', 'gold')


def hz_sperry_gyroscope_works():
    cv = Canvas(3120)
    K.interior(cv, '#141e30', '#3a5a80', cx=0.45, cy=0.45)
    floorband(cv, 0.85, '#2a3444', edge='#4a586c')
    br, bd = '#dcae48', '#8a6420'
    if WIDE:
        wx, wy, wr = -0.10, 0.42, 0.13                                # ship's wheel on the wall
        wm = ring(wx, wy, wr, wr, 0.026)
        for a in range(0, 180, 45):
            wm = union(wm, rot(rect(wx - wr - 0.045, wy - 0.011, wx + wr + 0.045, wy + 0.011), a, wx, wy))
        cv.shape(wm, '#8a5a30', bevel=0.008, gloss=0.3, shadow=0.35)
        cv.shape(ell(wx, wy, 0.035), br, bevel=0.014, gloss=0.6)
        px, py, pr = 1.12, 0.38, 0.105                                # porthole with a sea horizon
        cv.shape(ell(px, py, pr + 0.028), br, bevel=0.012, gloss=0.6, shadow=0.35)
        pm = ell(px, py, pr)
        cv.shape(pm, vgrad('#bfe0f5', '#5fa8e0', py - pr, py), bevel=0.012, depth=-0.8, gloss=0, shadow=0, outline=0.5, grad=0)
        cv.over('#1f5f8a', pm * band(py + 0.02, 2.0))
    gx, gy, R = 0.42, 0.485, 0.262
    cv.shape(ell(gx, 0.878, 0.17, 0.034), bd, bevel=0.014, gloss=0.5)
    cv.shape(poly([(gx - 0.032, 0.875), (gx - 0.018, 0.74), (gx + 0.018, 0.74), (gx + 0.032, 0.875)]), br, bevel=0.012, gloss=0.6)
    cv.shape(ring(gx, gy, R, R, 0.034), br, bevel=0.012, gloss=0.7, shadow=0.35)
    ta = -32
    cv.shape(rot(ring(gx, gy, 0.105, R - 0.032, 0.028), ta, gx, gy), '#eac868', bevel=0.01, gloss=0.7, shadow=0.25)
    cv.shape(rot(rect(gx - 0.009, gy - (R - 0.03), gx + 0.009, gy + (R - 0.03)), ta, gx, gy), '#c8d0d8', bevel=0.005, gloss=0.7, shadow=0.2)
    cv.shape(rot(ell(gx, gy, 0.168, 0.06), ta, gx, gy), br, bevel=0.03, depth=1.4, gloss=0.8, shadow=0.3)
    cv.shape(rot(ell(gx, gy, 0.115, 0.036), ta, gx, gy), '#f0d070', bevel=0.012, depth=-0.7, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(rot(ell(gx, gy, 0.03, 0.02), ta, gx, gy), '#c8d0d8', bevel=0.01, gloss=0.8, shadow=0)
    cv.add('#ffffff', rot(arc(gx, gy, 0.14, 0.046, 190, 260, 0.01), ta, gx, gy) * 0.6)
    cv.add('#ffffff', rot(arc(gx, gy, 0.14, 0.046, 10, 70, 0.008), ta, gx, gy) * 0.4)
    sa, ca = math.sin(math.radians(-ta)), math.cos(math.radians(-ta))
    for sgn in (-1, 1):
        cv.shape(ell(gx + sgn * (R - 0.03) * sa, gy - sgn * (R - 0.03) * ca, 0.02), br, bevel=0.01, gloss=0.8, shadow=0.1)
    bx = 0.80                                                         # compass binnacle
    cv.shape(rect(bx - 0.07, 0.855, bx + 0.07, 0.89), '#5e3018', bevel=0.008)
    cv.shape(poly([(bx - 0.052, 0.86), (bx + 0.052, 0.86), (bx + 0.04, 0.60), (bx - 0.04, 0.60)]), '#8a4a26', bevel=0.02, depth=1.3, gloss=0.3)
    for sx, c in ((-1, '#b8322a'), (1, '#2f8a4a')):
        cv.shape(rect(min(bx + sx * 0.04, bx + sx * 0.075), 0.62, max(bx + sx * 0.04, bx + sx * 0.075), 0.634), bd, bevel=0.004, shadow=0)
        cv.shape(ell(bx + sx * 0.083, 0.625, 0.03), c, bevel=0.016, depth=1.4, gloss=0.7)
    cv.shape(rect(bx - 0.066, 0.572, bx + 0.066, 0.608), br, bevel=0.008, gloss=0.6)
    K.dome(cv, bx, 0.575, 0.058, 0.078, br, finial=None, gloss=0.7)
    D(cv, ell(bx, 0.54, 0.024, 0.019), '#1c2c3a', bevel=0.005, gloss=0.6, outline=0.4, ow=0.005)
    cv.shape(ell(bx, 0.492, 0.013), br, bevel=0.006, gloss=0.8, shadow=0)
    return fin(cv, 'gold', 'gold')


def hz_bateau_lavoir():
    cv = Canvas(3121)
    K.sky(cv, 'sepia', horizon=0.80, clouds=0.4)
    K.hills(cv, 0.72, '#9a8a6a', 0.03)
    if WIDE:
        X.windmill(cv, 1.13, 0.74, 0.30, col='#d8ccb0', blade='#5e3a1e')
        K.tree(cv, 1.0, 0.82, 0.28, leaf='#8a7a44')
    groundband(cv, 0.79, '#8a7a66', 0.2)
    wall = '#b9a27a'
    bld = poly([(XL, 0.47), (0.10, 0.455), (0.30, 0.47), (0.50, 0.45), (0.685, 0.475), (0.685, 0.805), (XL, 0.805)])
    cv.shape(bld, wall, bevel=0.012)
    pl = Z()
    for x in np.arange(XMIN - 0.02, 0.69, 0.045):
        pl = union(pl, rect(x - 0.003, 0.44, x + 0.003, 0.80))
    cv.mul(pl * bld, 0.2)
    for (x0, y0, x1, y1, c) in ((0.06, 0.62, 0.11, 0.80, '#8f9a7a'), (0.215, 0.48, 0.29, 0.62, '#9a8468'), (0.385, 0.64, 0.43, 0.80, '#a89a80'),
                                (-0.22, 0.50, -0.19, 0.80, '#8f9a7a')):
        cv.over(c, rect(x0, y0, x1, y1) * bld * 0.7)
    roof = poly([(XL, 0.40), (0.12, 0.375), (0.30, 0.395), (0.52, 0.365), (0.71, 0.40), (0.72, 0.485), (0.50, 0.46), (0.30, 0.48), (0.10, 0.465), (XL, 0.48)])
    cv.shape(roof, '#5a5650', bevel=0.012)
    for (xa_, xb_) in ((0.17, 0.26),) + (((-0.14, -0.05),) if WIDE else ()):
        cv.shape(poly([(xa_, 0.39), (xb_, 0.39), (xb_ + 0.01, 0.455), (xa_ - 0.01, 0.455)]), '#cfe0e6', bevel=0.006, gloss=0.6, shadow=0.1,
                 outline=0.5, ow=0.007)
    cv.shape(line([(0.415, 0.40), (0.42, 0.30), (0.445, 0.275)], 0.024), '#3a3632', bevel=0.008, shadow=0.2)
    K.puff(cv, 0.47, 0.25, 0.04, n=3, col='#d8ccb8', drift=(0.035, -0.02), a=0.6)
    wins = ((0.125, 0.545, 0.205, 0.665, True), (0.305, 0.535, 0.375, 0.64, False))
    if WIDE:
        wins += ((-0.17, 0.55, -0.10, 0.66, False), (-0.03, 0.54, 0.04, 0.65, True))
    for (x0, y0, x1, y1, lit) in wins:
        cv.shape(rect(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012), '#6a5a48', bevel=0.006, shadow=0.15)
        wmk = rect(x0, y0, x1, y1)
        if lit:
            cv.glow(wmk, '#ffc060', 0.03, 0.5)
        D(cv, wmk, '#ffd98a' if lit else '#3a4050', bevel=0.006, depth=-0.7, gloss=0)
        cv.over('#6a5a48', union(rect((x0 + x1) / 2 - 0.004, y0, (x0 + x1) / 2 + 0.004, y1), rect(x0, (y0 + y1) / 2 - 0.004, x1, (y0 + y1) / 2 + 0.004)) * 0.9)
    cv.shape(rect(0.43, 0.60, 0.51, 0.805), '#4f6a58', bevel=0.008, shadow=0.15)
    lx = 0.255                                                        # gas lamp
    cv.shape(rect(lx - 0.007, 0.515, lx + 0.007, 0.81), '#2c3430', bevel=0.004, shadow=0.2, outline=0.4, ow=0.006)
    lm = poly([(lx - 0.024, 0.465), (lx + 0.024, 0.465), (lx + 0.016, 0.518), (lx - 0.016, 0.518)])
    cv.glow(lm, '#ffd070', 0.04, 0.7)
    cv.shape(lm, '#ffe9a0', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=0.006)
    cv.shape(poly([(lx - 0.03, 0.468), (lx, 0.44), (lx + 0.03, 0.468)]), '#2c3430', bevel=0.004, shadow=0)
    # easel with a cubist canvas
    ez = union(line([(0.49, 0.955), (0.60, 0.235)], 0.026), line([(0.93, 0.955), (0.82, 0.235)], 0.026), rect(0.585, 0.225, 0.835, 0.258))
    cv.shape(ez, '#7a5230', bevel=0.008, shadow=0.3)
    cv.shape(rect(0.495, 0.80, 0.925, 0.838), '#6a4426', bevel=0.01)
    cv.shape(rect(0.525, 0.295, 0.895, 0.80), '#e8dcc0', bevel=0.012, shadow=0.35)
    planes = [('#c9a25a', [(0.54, 0.31), (0.70, 0.31), (0.62, 0.50), (0.54, 0.46)]),
              ('#7f8fa0', [(0.70, 0.31), (0.88, 0.31), (0.88, 0.47), (0.74, 0.52), (0.62, 0.50)]),
              ('#5a4030', [(0.54, 0.46), (0.62, 0.50), (0.60, 0.66), (0.54, 0.70)]),
              ('#efe2c4', [(0.62, 0.50), (0.74, 0.52), (0.76, 0.68), (0.60, 0.66)]),
              ('#b0563a', [(0.74, 0.52), (0.88, 0.47), (0.88, 0.66), (0.76, 0.68)]),
              ('#7a8050', [(0.54, 0.70), (0.60, 0.66), (0.76, 0.68), (0.70, 0.785), (0.54, 0.785)]),
              ('#4a5568', [(0.76, 0.68), (0.88, 0.66), (0.88, 0.785), (0.70, 0.785)])]
    for c, pts in planes:
        cv.shape(poly(pts), c, bevel=0.008, gloss=0.1, shadow=0, outline=0.5, ow=0.006)
    ink = '#2a2420'
    cv.over(ink, union(ring(0.685, 0.59, 0.038, 0.038, 0.012), ell(0.685, 0.59, 0.018)) * 0.9)
    sm = Z()
    for k in (-1, 0, 1):
        sm = union(sm, line([(0.655 + k * 0.014, 0.40), (0.70 + k * 0.014, 0.74)], 0.005))
    cv.over(ink, sm * 0.75)
    cv.over(ink, arc(0.69, 0.60, 0.10, 0.14, 300, 420, 0.008) * 0.8)
    cv.shape(ell(0.80, 0.40, 0.032, 0.016), '#f4f0e0', bevel=0.004, shadow=0, outline=0.6, ow=0.005)
    cv.over('#1c1814', ell(0.80, 0.40, 0.011))
    cv.over(ink, line([(0.83, 0.43), (0.80, 0.52), (0.835, 0.53)], 0.007) * 0.8)
    return fin(cv, 'gold', 'gold')


def camel(cx, base, s, d=1):
    """Mask of a dromedary in profile, head towards d."""
    m = union(ell(cx, base - s * 0.55, s * 0.30, s * 0.15), ell(cx - d * s * 0.03, base - s * 0.70, s * 0.13, s * 0.13),
              line([(cx + d * s * 0.24, base - s * 0.58), (cx + d * s * 0.36, base - s * 0.92)], s * 0.09),
              ell(cx + d * s * 0.43, base - s * 0.95, s * 0.10, s * 0.055))
    for k in (-0.22, -0.13, 0.13, 0.22):
        m = union(m, rect(cx + s * k - s * 0.028, base - s * 0.5, cx + s * k + s * 0.028, base))
    return m


def hz_suez_canal():
    cv = Canvas(3122)
    K.sky(cv, 'noon', horizon=0.42, sun=(0.80, 0.15, 0.055, '#fff1b0'), clouds=0.2)
    K.hills(cv, 0.405, '#e2bc74', 0.02, seed_scale=4)
    K.hills(cv, 0.50, '#dba95c', 0.03, seed_scale=3)
    K.hills(cv, 0.63, '#cf9a4c', 0.035, seed_scale=2)
    K.hills(cv, 0.80, '#c08a40', 0.03, seed_scale=2)
    V = (0.52, 0.415)
    bank = poly([(V[0] - 0.02, V[1]), (V[0] + 0.02, V[1]), (0.80, 1.03), (0.16, 1.03)])
    cl = poly([(V[0] - 0.012, V[1]), (V[0] + 0.012, V[1]), (0.75, 1.03), (0.21, 1.03)])
    cv.shape(bank, '#f0dca8', bevel=0.006, shadow=0.2, outline=0.3)
    cv.shape(cl, vgrad('#84d0ec', '#1f6fb4', 0.42, 1.0), bevel=0.012, depth=-0.7, gloss=0, shadow=0, outline=0.35, grad=0)
    n = noise(cv.rng, 30, 2)
    st = ndi.gaussian_filter((np.sin(YN * 160 + n * 6.0) > 0.8).astype(np.float32), (0.8 * U / 384.0, 4.0 * U / 384.0))
    cv.add('#ffffff', st * cl * 0.3)
    sx_, wl = 0.50, 0.725                                             # the steamship, bow-on
    cv.mul(ell(sx_, wl + 0.04, 0.10, 0.045, soft=4.0) * cl, 0.4)
    K.puff(cv, sx_ + 0.02, 0.265, 0.05, n=5, col='#d8d2c8', drift=(0.04, -0.03), a=0.75)
    cv.shape(rect(sx_ - 0.032, 0.295, sx_ + 0.032, 0.42), '#e2b24a', bevel=0.02, depth=1.4, gloss=0.3)
    D(cv, rect(sx_ - 0.032, 0.295, sx_ + 0.032, 0.325), '#1c2028', bevel=0.012)
    cv.shape(rect(sx_ - 0.105, 0.445, sx_ + 0.105, 0.47), '#f4f0e6', bevel=0.006)
    cv.shape(rect(sx_ - 0.075, 0.405, sx_ + 0.075, 0.515), '#f4f0e6', bevel=0.012)
    wm = Z()
    for k in range(5):
        wm = union(wm, rect(sx_ - 0.062 + k * 0.027, 0.425, sx_ - 0.062 + k * 0.027 + 0.018, 0.45))
    cv.over('#24344c', wm * 0.95)
    hull = poly([(sx_ - 0.105, 0.50), (sx_ + 0.105, 0.50), (sx_ + 0.09, 0.61), (sx_ + 0.03, wl + 0.008), (sx_ - 0.03, wl + 0.008), (sx_ - 0.09, 0.61)])
    cv.shape(hull, '#1c2028', bevel=0.03, depth=1.2, gloss=0.3)
    cv.over('#b8322a', band(wl - 0.035, wl + 0.02) * hull * 0.95)
    cv.over('#f4f0e6', rect(sx_ - 0.11, 0.50, sx_ + 0.11, 0.513) * hull * 0.9)
    for s2 in (-1, 1):
        D(cv, ell(sx_ + s2 * 0.06, 0.555, 0.012), '#9aa4b0', bevel=0.004)
        cv.add('#ffffff', ell(sx_ + s2 * 0.045, wl + 0.012, 0.045, 0.012, soft=3.0) * 0.7)
    K.tree(cv, 0.15, 0.87, 0.36, 'palm')
    cv.shape(camel(0.845, 0.93, 0.21, d=-1), '#6a4426', bevel=0.012, shadow=0.3, outline=0.5, ow=0.008)
    if WIDE:
        K.tree(cv, -0.03, 0.80, 0.26, 'palm')
        K.tent(cv, -0.16, 0.80, 0.16, col='#e8dcc0')
        cv.shape(camel(1.04, 0.90, 0.17, d=-1), '#6a4426', bevel=0.01, shadow=0.3, outline=0.5, ow=0.008)
        cv.shape(camel(1.17, 0.885, 0.15, d=-1), '#5a3a20', bevel=0.01, shadow=0.3, outline=0.5, ow=0.008)
    return fin(cv, 'gold', 'gold')


def hz_panama_canal():
    cv = Canvas(3123)
    K.sky(cv, 'jungle', horizon=0.50, clouds=0.4)
    K.hills(cv, 0.40, '#4f8a62', 0.06)
    K.hills(cv, 0.47, '#2f6e46', 0.04)
    if WIDE:
        for (x, s) in ((-0.2, 0.26), (-0.12, 0.2), (1.13, 0.22), (1.21, 0.28)):
            K.tree(cv, x, 0.47, s, 'palm')
    conc = '#cbc6b8'
    sx_ = 0.5                                                         # ship in the upper chamber, bow-on
    K.puff(cv, sx_ + 0.03, 0.095, 0.035, n=3, col='#d8d2c8', drift=(0.04, -0.012), a=0.6)
    cv.shape(rect(sx_ - 0.028, 0.105, sx_ + 0.028, 0.20), '#c8372c', bevel=0.018, depth=1.4, gloss=0.3)
    D(cv, rect(sx_ - 0.028, 0.105, sx_ + 0.028, 0.13), '#1c2028', bevel=0.01)
    cv.shape(rect(sx_ - 0.115, 0.215, sx_ + 0.115, 0.24), '#f4f0e6', bevel=0.006)
    cv.shape(rect(sx_ - 0.085, 0.185, sx_ + 0.085, 0.29), '#f4f0e6', bevel=0.012)
    wm = Z()
    for k in range(6):
        wm = union(wm, rect(sx_ - 0.072 + k * 0.025, 0.20, sx_ - 0.072 + k * 0.025 + 0.017, 0.222))
    cv.over('#24344c', wm * 0.95)
    hull = poly([(sx_ - 0.17, 0.28), (sx_ + 0.17, 0.28), (sx_ + 0.135, 0.53), (sx_ - 0.135, 0.53)])
    cv.shape(hull, '#22262e', bevel=0.03, depth=1.2, gloss=0.3)
    cv.over('#f4f0e6', band(0.28, 0.294) * hull * 0.9)
    for s2 in (-1, 1):
        D(cv, ell(sx_ + s2 * 0.105, 0.345, 0.014), '#9aa4b0', bevel=0.004)
    for sgn in (-1, 1):                                               # lock walls with towing locomotives
        xi = 0.5 + sgn * 0.235
        xo = XL if sgn < 0 else XR
        wmk = rect(min(xi, xo), 0.455, max(xi, xo), 1.03)
        cv.shape(wmk, conc, bevel=0.014)
        cv.mul(courses(0.455, 1.0, 9) * wmk, 0.1)
        xc = xi - sgn * 0.012
        cv.shape(rect(min(xc, xo), 0.44, max(xc, xo), 0.47), lighten(conc, 0.25), bevel=0.006, shadow=0.15)
        lpx = 0.5 + sgn * 0.262
        cv.shape(rect(lpx - 0.006, 0.30, lpx + 0.006, 0.44), '#e4e0d4', bevel=0.003, shadow=0.1, outline=0.45, ow=0.006)
        cv.shape(ell(lpx, 0.295, 0.016), '#fff6d0', bevel=0.006, gloss=0.7, shadow=0, outline=0.5, ow=0.005)
        mxx = 0.5 + sgn * 0.35
        cv.shape(line([(mxx - sgn * 0.07, 0.39), (0.5 + sgn * 0.15, 0.30)], 0.005), '#3a3a40', bevel=0, shadow=0, outline=0.2, ow=0.004)
        cv.shape(rect(mxx - 0.03, 0.335, mxx + 0.03, 0.375), '#b8c0c8', bevel=0.008)
        D(cv, rect(mxx - 0.02, 0.343, mxx + 0.02, 0.366), '#24344c', bevel=0.003)
        cv.shape(rrect(mxx - 0.075, 0.368, mxx + 0.075, 0.436, 0.012), '#b8c0c8', bevel=0.014, gloss=0.5)
        cv.over('#e8b030', rect(mxx - 0.073, 0.405, mxx + 0.073, 0.418) * 0.9)
        for wxx in (-0.045, 0.045):
            D(cv, ell(mxx + wxx, 0.438, 0.014), '#2c2c34', bevel=0.004)
    if WIDE:
        for x in (-0.14, 1.14):                                       # control houses
            cv.shape(rect(x - 0.07, 0.34, x + 0.07, 0.44), '#f0e8d4', bevel=0.012)
            cv.shape(poly([(x - 0.085, 0.345), (x - 0.05, 0.295), (x + 0.05, 0.295), (x + 0.085, 0.345)]), '#b5482c', bevel=0.012)
            D(cv, rect(x - 0.04, 0.37, x + 0.04, 0.405), '#34405c', bevel=0.003)
    wmask = rect(0.265, 0.86, 0.735, 1.06)                            # lower pool
    cv.over(vgrad('#4f8f88', '#1f4f4c', 0.87, 1.0), wmask)
    gate = rect(0.265, 0.50, 0.735, 0.88)
    cv.shape(gate, '#5a6a66', bevel=0.012, gloss=0.3)
    gl = Z()
    for y in np.arange(0.55, 0.87, 0.055):
        gl = union(gl, rect(0.265, y - 0.005, 0.735, y + 0.005))
    cv.add('#ffffff', gl * gate * 0.2)
    cv.mul(shift(gl, 0, 0.01) * gate, 0.25)
    cv.mul(rect(0.494, 0.50, 0.506, 0.88), 0.5)
    cv.shape(rect(0.258, 0.488, 0.742, 0.51), '#3a4644', bevel=0.004, shadow=0.15)
    hr = rect(0.265, 0.452, 0.735, 0.459)
    for x in np.arange(0.27, 0.74, 0.052):
        hr = union(hr, rect(x - 0.003, 0.455, x + 0.003, 0.49))
    cv.shape(hr, '#e4e8ec', bevel=0, shadow=0, outline=0.45, ow=0.004)
    cv.add('#ffffff', ell(0.5, 0.89, 0.06, 0.012, soft=3.0) * 0.6)
    n = noise(cv.rng, 30, 2)
    st = ndi.gaussian_filter((np.sin(YN * 170 + n * 6.0) > 0.8).astype(np.float32), (0.8 * U / 384.0, 4.0 * U / 384.0))
    cv.add('#d8fff0', st * wmask * band(0.90, 1.1) * 0.3)
    return fin(cv, 'gold', 'gold')


def cityline(cv, base, col, n=26, hmin=0.03, hmax=0.12):
    """Flat silhouette of a far city along the horizon."""
    m = Z()
    w = (XR - XL) / n
    for i in range(n):
        h = hmin + (hmax - hmin) * cv.rng.random() ** 1.5
        m = union(m, rect(XL + i * w, base - h, XL + (i + 1) * w + 0.002, base + 0.01, 0.4))
        if cv.rng.random() < 0.18:
            xc = XL + (i + 0.5) * w
            m = union(m, poly([(xc - w * 0.3, base - h), (xc, base - h - 0.06), (xc + w * 0.3, base - h)], 0.4))
    cv.over(col, m)
    return m


def hz_brooklyn_bridge():
    cv = Canvas(3124)
    K.sky(cv, 'dusk', horizon=0.80, sun=(0.17, 0.70, 0.05, '#ffd9a0'), clouds=0.45)
    cityline(cv, 0.80, '#5a4a72', n=int(26 * (XMAX - XMIN)), hmin=0.02, hmax=0.10)
    K.sea(cv, '#3f5f9a', 0.80, glint='#ffd9c0', waves=0.6)
    stone = '#b8a288'
    dy, tx, top, tw = 0.635, 0.54, 0.165, 0.17
    cm, lm = Z(), Z()
    for sgn in (-1, 1):
        xa = tx + sgn * 0.13
        xe = XL if sgn < 0 else XR

        def cy_(x):
            t = (x - xa) / (xe - xa)
            return top + (dy - 0.025 - top) * (1 - (1 - t) ** 2.0)

        cm = union(cm, line([(xa + (xe - xa) * i / 20.0, cy_(xa + (xe - xa) * i / 20.0)) for i in range(21)], 0.014))
        for k in range(1, 9):                                         # diagonal stays
            lm = union(lm, line([(xa, top + 0.01), (xa + sgn * k * 0.065, dy)], 0.005, round_caps=False))
        x = xa + sgn * 0.035
        while XMIN - 0.05 < x < XMAX + 0.05:                          # suspenders
            lm = union(lm, rect(x - 0.002, cy_(x), x + 0.002, dy))
            x += sgn * 0.035
    cv.over('#2f3848', lm * 0.8)
    cv.shape(cm, '#3a4254', bevel=0.004, shadow=0.1, outline=0.3, ow=0.006)
    cv.shape(rect(XL, dy, XR, dy + 0.042), '#5a4a44', bevel=0.008, shadow=0.25)      # deck
    cv.over('#2f3848', rect(XL, dy - 0.012, XR, dy - 0.006) * 0.8)
    body = poly([(tx - tw, 0.145), (tx + tw, 0.145), (tx + tw + 0.012, dy + 0.045), (tx + tw + 0.03, 0.87), (tx - tw - 0.03, 0.87), (tx - tw - 0.012, dy + 0.045)])
    holes = Z()
    aw, ys = 0.045, 0.40
    for ax in (tx - 0.078, tx + 0.078):                               # the twin pointed arches
        holes = union(holes, rect(ax - aw, ys, ax + aw, dy + 0.003),
                      inter(ell(ax + aw, ys, 2 * aw, 2 * aw), ell(ax - aw, ys, 2 * aw, 2 * aw)) * band(0, ys + 0.003))
    tower = sub(body, holes)
    cv.shape(tower, stone, bevel=0.02, depth=1.2)
    cv.mul(courses(0.145, 0.87, 18) * tower, 0.12)
    cv.mul(rect(tx + tw * 0.5, 0.145, tx + tw + 0.04, 0.87) * tower, 0.2)
    cv.shape(rect(tx - tw - 0.016, 0.122, tx + tw + 0.016, 0.158), lighten(stone, 0.12), bevel=0.008)
    cv.shape(rect(tx - tw - 0.02, dy + 0.045, tx + tw + 0.02, dy + 0.072), lighten(stone, 0.08), bevel=0.008, shadow=0.15)
    cv.add('#ffffff', line([(tx - tw - 0.04, 0.868), (tx + tw + 0.04, 0.868)], 0.012, soft=2.5) * 0.5)
    X.sailship(cv, 0.19, 0.935, 0.19, hull='#4e3420', sail='#f0e4cc')
    if WIDE:
        X.sailship(cv, 1.12, 0.90, 0.15, hull='#4e3420', sail='#f0e4cc')
        cv.shape(steam_hull(-0.12, 0.93, 0.2, 0.035), '#2a2a34', bevel=0.01)
        cv.shape(rect(-0.135, 0.845, -0.11, 0.90), '#b8322a', bevel=0.008)
        K.puff(cv, -0.12, 0.83, 0.03, n=3, drift=(0.03, -0.02), a=0.6)
    return fin(cv, 'gold', 'gold')


def hz_london_underground():
    cv = Canvas(3125)
    wallfill(cv, '#ece4cc', '#b8ae94', 1.0, tex=0.1)
    cx0, cy0 = 0.36, 0.56

    def E(k):
        return ell(cx0 + (k - 1) * 0.07, cy0 + (k - 1) * 0.03, 0.21 * k, 0.24 * k)

    for (k0, k1) in ((1.2, 1.34), (1.9, 2.15), (3.0, 3.4), (4.6, 5.2)):   # bands of green tile round the tube
        cv.over('#3f7a5a', sub(E(k1), E(k0)) * 0.92)
    for k in (1.55, 2.5, 3.9):
        cv.mul(ring(cx0 + (k - 1) * 0.07, cy0 + (k - 1) * 0.03, 0.21 * k, 0.24 * k, 0.006), 0.25)
    d = np.sqrt(((XN - cx0) / 0.55) ** 2 + ((YN - cy0) / 0.6) ** 2)
    cv.mul(np.clip(1 - d, 0, 1) ** 1.2, 0.5)
    cv.shape(E(1.0), '#15151b', bevel=0.03, depth=-1.0, gloss=0, shadow=0, outline=0.6)
    for (x, y) in ((0.62, 0.15), (0.90, 0.09)) + (((1.18, 0.06), (-0.12, 0.10)) if WIDE else ()):
        cv.glow(ell(x, y, 0.035, 0.014), '#fff6d0', 0.05, 0.9)
        cv.over('#fffbe8', ell(x, y, 0.03, 0.011, soft=1.2))
    cv.shape(poly([(0.53, 0.70), (XR, 0.625), (XR, 0.73), (0.53, 0.768)]), '#3f7a5a', bevel=0.008, shadow=0.15)    # dado
    red = '#d02c22'                                                   # the train
    cv.shape(poly([(0.47, 0.40), (0.535, 0.44), (0.535, 0.745), (0.47, 0.77)]), darken(red, 0.3), bevel=0.008)
    D(cv, poly([(0.482, 0.475), (0.525, 0.495), (0.525, 0.59), (0.482, 0.585)]), '#1c2430', bevel=0.003, gloss=0.3)
    front = union(ell(0.36, 0.52, 0.118, 0.145) * band(0, 0.522), rect(0.242, 0.52, 0.478, 0.765))
    cv.shape(front, red, bevel=0.03, depth=1.2, gloss=0.4)
    cv.shape(rect(0.325, 0.405, 0.395, 0.432), '#f4ecd0', bevel=0.004, shadow=0, outline=0.5, ow=0.005)
    for (xa, xb) in ((0.262, 0.332), (0.388, 0.458)):
        D(cv, rrect(xa, 0.455, xb, 0.575, 0.012), '#1c2430', bevel=0.006, depth=-0.7, gloss=0.4, outline=0.4, ow=0.005)
    D(cv, rect(0.34, 0.45, 0.38, 0.745), darken(red, 0.18), bevel=0.004, outline=0.45, ow=0.005)
    D(cv, rect(0.346, 0.462, 0.374, 0.57), '#1c2430', bevel=0.003, gloss=0.3)
    for x in (0.285, 0.435):
        cv.glow(ell(x, 0.675, 0.02), '#fff2b0', 0.035, 0.9)
        cv.shape(ell(x, 0.675, 0.02), '#fff8d8', bevel=0.008, gloss=0.8, shadow=0, outline=0.5, ow=0.005)
    cv.shape(rect(0.25, 0.74, 0.47, 0.775), '#2a2a30', bevel=0.006)
    pit = poly([(XL, 1.03), (XL, 0.80), (0.20, 0.765), (0.53, 0.765), (0.37, 1.03)])
    cv.shape(pit, '#26262c', bevel=0.008, shadow=0)
    cv.over('#aab4c0', union(line([(0.29, 0.775), (0.10, 1.03)], 0.012), line([(0.43, 0.775), (0.29, 1.03)], 0.012)) * pit * 0.9)
    plat = poly([(0.53, 0.765), (XR, 0.725), (XR, 1.03), (0.37, 1.03)])
    cv.shape(plat, '#8e8e94', bevel=0.01, shadow=0.2)
    cv.over('#f2d23a', line([(0.548, 0.78), (0.405, 1.03)], 0.014) * plat * 0.95)
    rx_, ry_ = 0.755, 0.40                                            # plain enamel station name board (no emblem)
    cv.shape(rrect(rx_ - 0.155, ry_ - 0.075, rx_ + 0.155, ry_ + 0.075, 0.012), '#1c3f94', bevel=0.008, shadow=0.3, gloss=0.3)
    cv.shape(rect(rx_ - 0.125, ry_ - 0.022, rx_ + 0.125, ry_ + 0.022), '#f6f2e4', bevel=0.004, shadow=0, outline=0.3, ow=0.005)
    crowd(cv, [0.80, 0.905] + ([1.04, 1.16] if WIDE else []), 0.995, 0.30, ['#1f2430', '#3a2a22', '#2a3040', '#402a30'], seed_hat=[2, 3])
    return fin(cv, 'gold', 'gold')


def bison(cx, base, s, d=1):
    """Mask of a bison in profile, head towards d."""
    m = union(ell(cx - d * s * 0.05, base - s * 0.40, s * 0.40, s * 0.22), ell(cx + d * s * 0.18, base - s * 0.56, s * 0.25, s * 0.23),
              ell(cx + d * s * 0.42, base - s * 0.36, s * 0.14, s * 0.17))
    for k in (-0.32, -0.2, 0.12, 0.24):
        m = union(m, rect(cx + d * s * k - s * 0.035, base - s * 0.3, cx + d * s * k + s * 0.035, base))
    return union(m, line([(cx - d * s * 0.44, base - s * 0.48), (cx - d * s * 0.5, base - s * 0.2)], s * 0.035))


def hz_yellowstone():
    cv = Canvas(3126)
    K.sky(cv, 'day', horizon=0.56, clouds=0.3)
    K.mountains(cv, 0.54, '#7a8aa4', n=4, height=0.2)
    groundband(cv, 0.535, '#d8ccb2', 0.18)
    for i, x in enumerate(np.arange(XMIN - 0.04, XMAX + 0.08, 0.085)):   # lodgepole pines
        K.tree(cv, float(x) + 0.015 * ((i * 7) % 3), 0.585 + 0.012 * ((i * 3) % 3), 0.20 + 0.04 * ((i * 5) % 3), 'pine',
               leaf=['#2f6a3c', '#3a7a44', '#285a34'][i % 3])
    gx = 0.36
    cv.shape(ell(gx, 0.655, 0.12, 0.03), '#f0ece0', bevel=0.012, shadow=0.2)
    X.geyser(cv, gx, 0.65, 0.50, col='#f4f8ff', w=0.05)
    cv.shape(bison(0.76, 0.735, 0.24), '#4a3020', bevel=0.02, gloss=0.15, shadow=0.3, outline=0.5)
    D(cv, line([(0.865, 0.625), (0.878, 0.605)], 0.01), '#e8dcc0', bevel=0.003)
    if WIDE:
        cv.shape(bison(-0.12, 0.79, 0.20), '#4a3020', bevel=0.016, gloss=0.15, shadow=0.3, outline=0.5)
        cv.shape(bison(1.19, 0.76, 0.16, d=-1), '#523624', bevel=0.014, gloss=0.15, shadow=0.3, outline=0.5)
        X.geyser(cv, 1.08, 0.67, 0.24, col='#f4f8ff', w=0.03)
    sx_, sy_ = 0.5, 0.855                                             # the prismatic spring
    rings = ((0.335, 0.088, '#b5532c'), (0.305, 0.078, '#f08a2c'), (0.27, 0.067, '#f2d23a'), (0.23, 0.055, '#5fbf6a'), (0.185, 0.043, '#3fc0c8'),
             (0.125, 0.028, '#1f5fc0'))
    cv.shape(ell(sx_, sy_, 0.335, 0.088), rings[0][2], bevel=0.01, shadow=0.15, outline=0.4)
    for (a, b, c) in rings[1:]:
        cv.over(c, ell(sx_, sy_, a, b, soft=2.5))
    cv.add('#ffffff', ell(sx_ - 0.03, sy_ - 0.01, 0.06, 0.008, soft=3.0) * 0.4)
    K.puff(cv, 0.56, 0.80, 0.045, n=3, col='#ffffff', drift=(0.03, -0.03), a=0.35)
    return fin(cv, 'gold', 'gold')


def anglerfish(cv, cx, cy, s, d=-1, col='#5a4a80'):
    body = union(ell(cx, cy, s * 0.42, s * 0.33), poly([(cx - d * s * 0.3, cy), (cx - d * s * 0.64, cy - s * 0.22), (cx - d * s * 0.64, cy + s * 0.22)]),
                 poly([(cx - d * s * 0.1, cy - s * 0.28), (cx - d * s * 0.3, cy - s * 0.48), (cx - d * s * 0.34, cy - s * 0.2)]))
    cv.shape(body, col, bevel=s * 0.14, depth=1.3, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(line([(cx + d * s * 0.12, cy - s * 0.3), (cx + d * s * 0.3, cy - s * 0.56), (cx + d * s * 0.56, cy - s * 0.44)], s * 0.035), col, bevel=0.004,
             shadow=0, outline=0.4, ow=0.006)
    D(cv, poly([(cx + d * s * 0.44, cy - s * 0.04), (cx + d * s * 0.08, cy + s * 0.05), (cx + d * s * 0.36, cy + s * 0.25)]), '#1a0c1c', bevel=0.004, gloss=0)
    tm = Z()
    for k in range(4):
        x0 = cx + d * s * (0.14 + 0.075 * k)
        y0 = cy + s * (0.035 - 0.022 * k)
        tm = union(tm, poly([(x0 - s * 0.022, y0), (x0 + s * 0.022, y0 - d * 0 * s), (x0, y0 + s * 0.075)]))
    cv.over('#f6f6ee', tm)
    cv.shape(ell(cx + d * s * 0.2, cy - s * 0.13, s * 0.06), '#f4f8e0', bevel=0.006, gloss=0.7, shadow=0, outline=0.5, ow=0.005)
    cv.over('#101018', ell(cx + d * s * 0.215, cy - s * 0.13, s * 0.028))
    lx, ly = cx + d * s * 0.58, cy - s * 0.42
    cv.glow(ell(lx, ly, s * 0.07), '#d8ff80', 0.05, 1.0)
    cv.shape(ell(lx, ly, s * 0.055), '#f6ffc8', bevel=0.008, gloss=0.9, shadow=0, outline=0.3, ow=0.005)


def jelly(cv, cx, cy, s, col='#e890d8'):
    bell = ell(cx, cy, s * 0.5, s * 0.42) * band(0, cy + 0.002)
    tm = Z()
    for k in (-0.3, -0.1, 0.1, 0.3):
        tm = union(tm, line([(cx + s * k + s * 0.05 * math.sin(i * 1.3 + k * 9), cy + s * 0.12 * i) for i in range(7)], s * 0.045))
    cv.glow(union(bell, tm), col, 0.03, 0.5)
    cv.over(lighten(col, 0.2), tm * 0.75)
    cv.shape(bell, col, bevel=s * 0.18, depth=1.3, gloss=0.6, shadow=0, outline=0.35)


def hz_challenger_expedition():
    cv = Canvas(3127)
    sy = 0.365                                                        # the sea surface
    K.sky(cv, 'arctic', horizon=sy, clouds=0.5)
    deep = np.clip((YN - sy) / (1 - sy), 0, 1)[..., None]
    g = C('#3f8fd0') * (1 - deep) ** 2 + C('#0b2f66') * 2 * deep * (1 - deep) + C('#040a1c') * deep ** 2
    cv.over(g.astype(np.float32), band(sy, 1.06, 1.0))
    p = noise(cv.rng, 9, 2)[0, :]                                      # slanting shafts of light
    idx = np.clip((XN - 0.3 * (YN - sy) - XMIN) / (XMAX - XMIN) * (W - 1), 0, W - 1).astype(int)
    sh = np.clip((p[idx] - 0.5) * 3.5, 0, 1) * np.clip(1 - (YN - sy) / 0.42, 0, 1) * (YN > sy)
    cv.add('#bfe6ff', sh * 0.3)
    for _ in range(int(16 * (XMAX - XMIN))):
        cv.add('#bfe8ff', ell(randx(cv.rng), sy + 0.12 + 0.5 * cv.rng.random(), 0.004, soft=1.0) * 0.7)
    K.hills(cv, 0.945, '#1a2438', 0.015)
    wl, hx = sy + 0.004, 0.47
    dk = '#3a2c22'
    mm = union(rect(0.306, 0.125, 0.318, wl - 0.05), rect(0.463, 0.085, 0.477, wl - 0.05), rect(0.624, 0.11, 0.636, wl - 0.05),
               line([(0.72, wl - 0.085), (0.83, wl - 0.13)], 0.01))
    for (mx_, ys_) in ((0.312, (0.18, 0.25)), (0.47, (0.14, 0.215, 0.285)), (0.63, (0.165, 0.235))):
        for j, y in enumerate(ys_):
            hwd = 0.05 + 0.014 * j
            mm = union(mm, rect(mx_ - hwd, y - 0.004, mx_ + hwd, y + 0.004))
    cv.shape(mm, dk, bevel=0.004, shadow=0.1, outline=0.4, ow=0.006)
    sail(cv, 0.42, 0.147, 0.52, 0.208, 0.012, '#f3e7c9', bevel=0.014)
    sail(cv, 0.585, 0.172, 0.675, 0.228, 0.012, '#f3e7c9', bevel=0.014)
    cv.shape(poly([(0.306, 0.185), (0.235, 0.215), (0.225, 0.285), (0.306, 0.28)]), '#f3e7c9', bevel=0.014, depth=0.9, gloss=0.1, shadow=0.2)
    K.puff(cv, 0.535, 0.20, 0.03, n=3, col='#d8d2c8', drift=(-0.035, -0.012), a=0.6)
    cv.shape(rect(0.535, wl - 0.135, 0.567, wl - 0.06), '#1c2028', bevel=0.012, gloss=0.3)
    hull = steam_hull(hx, wl, 0.52, 0.072, bow=1, sheer=0.012)
    cv.shape(hull, '#1c2028', bevel=0.016, depth=1.2, gloss=0.3)
    cv.over('#f4f0e6', band(wl - 0.05, wl - 0.036) * hull * 0.9)
    cv.add('#ffffff', band(sy - 0.004, sy + 0.007, 1.2) * 0.5)
    cv.add('#ffffff', line([(0.20, wl + 0.004), (0.74, wl + 0.004)], 0.012, soft=2.5) * 0.5)
    cv.shape(line([(0.52, wl - 0.02), (0.52, 0.80)], 0.007), '#f0e8c8', bevel=0, shadow=0, outline=0.35, ow=0.005)     # sounding line
    cv.glow(ell(0.52, 0.825, 0.02), '#bfe6ff', 0.03, 0.5)
    cv.shape(rrect(0.503, 0.795, 0.537, 0.855, 0.008), '#b4bcc8', bevel=0.012, gloss=0.6, shadow=0)
    anglerfish(cv, 0.755, 0.745, 0.25)
    jelly(cv, 0.215, 0.60, 0.16)
    if WIDE:
        jelly(cv, 1.13, 0.55, 0.14, col='#8fd0ff')
        jelly(cv, -0.14, 0.74, 0.11, col='#ffd08a')
        anglerfish(cv, -0.05, 0.50, 0.14, d=1, col='#4a6a8a')
    return fin(cv, 'gold', 'gold')


def egg(cx, cy, rx, ry, k=0.22, soft=0.8):
    """Egg-shaped sewer section, narrow end down."""
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        st, ct = math.sin(t), math.cos(t)
        pts.append((cx + rx * ct * (1 - k * max(0.0, st)), cy + ry * st))
    return poly(pts, soft)


def hz_bazalgettes_sewers():
    cv = Canvas(3128)
    gy = 0.43                                                         # street level
    K.sky(cv, 'smog', horizon=gy, clouds=0.4)
    cv.over(vgrad('#6e523a', '#3a2a20', gy, 1.0), band(gy, 1.06, 1.0))
    n = noise(cv.rng, 10, 3)
    cv.img = np.clip(cv.img * (1 - 0.3 * (YN > gy)[..., None] * (n[..., None] - 0.5)), 0, 1)
    cr, rd, sl = '#dcc89c', '#a8523a', '#46546a'                      # the pumping station above
    K.puff(cv, 0.85, 0.09, 0.04, n=4, col='#cfc6b8', drift=(0.035, -0.008), a=0.7)
    chm = poly([(0.795, gy), (0.81, 0.125), (0.85, 0.125), (0.865, gy)])
    cv.shape(chm, cr, bevel=0.012)
    cv.over(rd, union(band(0.20, 0.216), band(0.30, 0.316)) * chm * 0.9)
    cv.shape(rect(0.80, 0.105, 0.86, 0.132), rd, bevel=0.006)
    for sx in (-1, 1):
        xw = 0.5 + sx * 0.235
        cv.shape(rect(xw - 0.085, 0.315, xw + 0.085, gy), cr, bevel=0.012)
        cv.shape(poly([(xw - 0.10, 0.322), (xw - 0.06, 0.27), (xw + 0.06, 0.27), (xw + 0.10, 0.322)]), sl, bevel=0.012)
        cv.shape(union(rect(xw - 0.036, 0.365, xw + 0.036, gy - 0.012), ell(xw, 0.365, 0.036)), rd, bevel=0.004, shadow=0, outline=0.3, ow=0.005)
        D(cv, union(rect(xw - 0.024, 0.365, xw + 0.024, gy - 0.012), ell(xw, 0.365, 0.024)), '#2c3446', bevel=0.004, gloss=0.2)
    mb = rect(0.335, 0.255, 0.665, gy)
    cv.shape(mb, cr, bevel=0.014)
    cv.over(rd, union(band(0.292, 0.304), band(0.262, 0.27)) * mb * 0.9)
    cv.shape(poly([(0.32, 0.262), (0.37, 0.185), (0.63, 0.185), (0.68, 0.262)]), sl, bevel=0.014)
    for x in (0.395, 0.5, 0.605):
        cv.shape(union(rect(x - 0.036, 0.345, x + 0.036, gy - 0.012), ell(x, 0.345, 0.036)), rd, bevel=0.004, shadow=0, outline=0.3, ow=0.005)
        D(cv, union(rect(x - 0.024, 0.345, x + 0.024, gy - 0.012), ell(x, 0.345, 0.024)), '#2c3446', bevel=0.004, gloss=0.2)
    cv.shape(rect(0.455, 0.125, 0.545, 0.19), cr, bevel=0.01)
    for x in (0.478, 0.522):
        D(cv, union(rect(x - 0.011, 0.15, x + 0.011, 0.186), ell(x, 0.15, 0.011)), '#2c3446', bevel=0.003, gloss=0)
    K.dome(cv, 0.5, 0.128, 0.054, 0.046, '#5fa08c', finial=None, gloss=0.5)
    cv.shape(ell(0.5, 0.076, 0.011), K.GOLD, bevel=0.005, gloss=0.8, shadow=0)
    cv.shape(band(gy - 0.012, gy + 0.024), '#8a8478', bevel=0.006, shadow=0.2, outline=0.4)       # street
    pipes = [(0.135, 0.66, 0.055), (0.875, 0.80, 0.045)] + ([(-0.13, 0.80, 0.06), (1.13, 0.62, 0.065), (-0.02, 0.58, 0.035)] if WIDE else [])
    for (x, y, r) in pipes:                                           # lesser drains
        cv.shape(egg(x, y, r, r * 1.05), '#9a4c36', bevel=0.012, shadow=0.3)
        D(cv, egg(x, y + r * 0.03, r * 0.66, r * 0.7), '#1c1412', bevel=0.008, depth=-0.8, gloss=0)
    ex, ey = 0.5, 0.715                                               # the great egg-shaped sewer
    outer = egg(ex, ey, 0.225, 0.235)
    cv.shape(outer, '#a8523a', bevel=0.02, depth=1.2, shadow=0.35)
    jm = Z()
    for i in range(28):
        a = 2 * math.pi * i / 28
        jm = union(jm, line([(ex + 0.15 * math.cos(a), ey + 0.16 * math.sin(a)), (ex + 0.24 * math.cos(a), ey + 0.25 * math.sin(a))], 0.005,
                            round_caps=False))
    cv.mul(jm * outer, 0.3)
    inner = egg(ex, ey + 0.004, 0.18, 0.19)
    cv.shape(inner, '#9c4e38', bevel=0.02, depth=-1.0, gloss=0, shadow=0, outline=0.5)
    shades = ['#8a4632', '#74392a', '#5e2e22', '#48241a', '#341a14']
    for i, s in enumerate((0.86, 0.70, 0.55, 0.42, 0.30)):
        cv.shape(egg(ex, ey - 0.006 * i, 0.18 * s, 0.19 * s) * inner, shades[i], bevel=0.008, depth=-0.6, gloss=0, shadow=0, outline=0.45, ow=0.006)
    vp = (ex, ey - 0.03)
    water = union(poly([(ex - 0.16, ey + 0.085), (ex + 0.16, ey + 0.085), (vp[0] + 0.012, vp[1] + 0.012), (vp[0] - 0.012, vp[1] + 0.012)]),
                  band(ey + 0.085, 1.1)) * inner
    cv.over(vgrad('#7a9a86', '#3a5a52', ey - 0.02, ey + 0.2), water * 0.95)
    walk = poly([(ex + 0.06, ey + 0.10), (ex + 0.175, ey + 0.045), (vp[0] + 0.02, vp[1] + 0.006), (vp[0] + 0.012, vp[1] + 0.012)]) * inner
    cv.over('#a8a296', walk * 0.95)
    cv.glow(ell(vp[0], vp[1], 0.02), '#ffd98a', 0.035, 0.9)
    cv.over('#ffe9b0', ell(vp[0], vp[1], 0.018, soft=1.5))
    cv.add('#ffe9b0', poly([(vp[0], vp[1]), (ex - 0.03, ey + 0.17), (ex + 0.03, ey + 0.17)], soft=2.0) * water * 0.35)
    cv.shape(person(ex + 0.10, ey + 0.085, 0.105, 1) * inner, '#1c1820', bevel=0.004, shadow=0, outline=0.3, ow=0.005)
    cv.glow(ell(ex + 0.075, ey + 0.045, 0.01), '#ffd070', 0.02, 0.9)
    cv.over('#fff0b0', ell(ex + 0.075, ey + 0.045, 0.008, soft=1.0))
    return fin(cv, 'gold', 'gold')


def hz_ss_great_britain():
    cv = Canvas(3129)
    K.sky(cv, 'day', horizon=0.70, clouds=0.6)
    lightpool(cv, 0.75, 0.3, 0.7, '#fff0d0', 0.2)
    if WIDE:
        cv.shape(poly([(XL, 0.705), (XL, 0.60), (-0.16, 0.615), (-0.05, 0.705)], soft=1.5), '#6a7a5a', bevel=0.02)
        K.lighthouse(cv, -0.19, 0.61, 0.26, 0.06, beam=False)
        X.sailship(cv, 1.15, 0.715, 0.12)
    K.sea(cv, '#2f6a78', 0.70, waves=0.6)
    wl, cxh, L = 0.715, 0.5, 0.80
    blk = '#1c1e24'
    cv.shape(poly([(0.156, wl), (0.86, wl), (0.83, wl + 0.07), (0.20, wl + 0.07)]), '#a8322a', bevel=0.02, shadow=0, outline=0.3)
    px, py = 0.875, wl + 0.045                                        # the screw propeller
    pm = Z()
    for a in (0, 60, 120):
        pm = union(pm, rot(ell(px, py, 0.012, 0.045), a, px, py))
    cv.shape(rect(0.897, wl - 0.01, 0.912, wl + 0.085), blk, bevel=0.004)
    cv.shape(pm, '#e8c050', bevel=0.006, gloss=0.8, shadow=0, outline=0.4, ow=0.006)
    cv.over(vgrad('#3f7f8c', '#1f4a58', wl, 1.0), band(wl + 0.004, 1.06, 1.5) * 0.5)
    cv.glow(pm, '#ffe9a0', 0.015, 0.4)
    mx = [0.20, 0.31, 0.42, 0.60, 0.71, 0.82]                          # six masts
    mt = [0.33, 0.15, 0.24, 0.25, 0.27, 0.30]
    mm = Z()
    for x, t in zip(mx, mt):
        mm = union(mm, rect(x - 0.007, t, x + 0.007, 0.60))
        if x != 0.31:
            mm = union(mm, line([(x, t + 0.06), (x + 0.075, t + 0.03)], 0.008), line([(x, 0.553), (x + 0.085, 0.553)], 0.008))
    for y, hw_ in ((0.215, 0.075), (0.33, 0.09), (0.45, 0.10)):
        mm = union(mm, rect(0.31 - hw_, y - 0.005, 0.31 + hw_, y + 0.005))
    mm = union(mm, line([(0.115, 0.575), (0.06, 0.545)], 0.01))
    cv.shape(mm, '#5e3a1e', bevel=0.004, shadow=0.12, outline=0.45, ow=0.007)
    sc = '#f1e6cc'
    sail(cv, 0.245, 0.225, 0.375, 0.322, 0.014, sc, bevel=0.016)
    sail(cv, 0.232, 0.34, 0.388, 0.442, 0.016, sc, bevel=0.016)
    for x, t in list(zip(mx, mt))[3:]:
        cv.shape(poly([(x + 0.009, t + 0.066), (x + 0.075, t + 0.037), (x + 0.085, 0.547), (x + 0.009, 0.547)]), sc, bevel=0.016, depth=0.9,
                 gloss=0.1, shadow=0.2)
    cv.shape(poly([(0.20, 0.345), (0.075, 0.55), (0.195, 0.545)]), sc, bevel=0.014, depth=0.9, gloss=0.1, shadow=0.2)   # jib
    flagp(cv, 0.317, 0.15, 0.07, 0.03, '#2a3f8a')
    flagp(cv, 0.827, 0.30, 0.075, 0.036, '#c0392b')
    K.puff(cv, 0.525, 0.365, 0.045, n=5, col='#b8b0a8', drift=(0.05, -0.028), a=0.75)
    cv.shape(rect(0.485, 0.40, 0.535, 0.60), blk, bevel=0.016, depth=1.3, gloss=0.3)
    hull = steam_hull(cxh, wl, L, 0.125, bow=-1, sheer=0.02)
    cv.shape(hull, blk, bevel=0.02, depth=1.2, gloss=0.3)
    cv.over('#f4f0e6', band(wl - 0.088, wl - 0.054) * hull * 0.95)
    gp = Z()
    for x in np.arange(0.20, 0.86, 0.05):
        gp = union(gp, rect(x - 0.011, wl - 0.081, x + 0.011, wl - 0.061))
    cv.over(blk, gp * hull * 0.95)
    cv.over('#e8c050', union(line([(0.115, 0.587), (0.19, 0.602)], 0.012), rect(0.862, 0.612, 0.894, 0.63)) * hull * 0.9)
    cv.add('#ffffff', line([(0.13, wl + 0.008), (0.5, wl + 0.012), (0.88, wl + 0.008)], 0.014, soft=2.5) * 0.55)
    cv.add('#ffffff', ell(0.15, wl + 0.004, 0.05, 0.014, soft=3.0) * 0.6)
    return fin(cv, 'gold', 'gold')


def cyclist(cv, cx, base, s, jersey, ang=14.6, cap=None):
    """Racing cyclist in profile heading right, climbing a slope of `ang` degrees."""
    def R_(m):
        return rot(m, ang, cx, base)
    rw = s * 0.2
    skin, dark = '#e2b890', '#22242c'
    cv.shape(R_(union(ring(cx - s * 0.3, base - rw, rw, rw, s * 0.045), ring(cx + s * 0.3, base - rw, rw, rw, s * 0.045))), dark, bevel=0.004,
             shadow=0.2, outline=0.4, ow=0.006)
    bb, seat, head = (cx - s * 0.02, base - rw), (cx - s * 0.12, base - s * 0.56), (cx + s * 0.2, base - s * 0.56)
    fr = union(line([bb, seat], s * 0.035), line([seat, head], s * 0.035), line([head, bb], s * 0.035), line([seat, (cx - s * 0.3, base - rw)], s * 0.03),
               line([bb, (cx - s * 0.3, base - rw)], s * 0.03), line([head, (cx + s * 0.3, base - rw)], s * 0.035),
               line([(cx + s * 0.17, base - s * 0.63), (cx + s * 0.27, base - s * 0.6)], s * 0.035))
    cv.shape(R_(fr), '#c8d0d8', bevel=0.003, shadow=0.1, outline=0.45, ow=0.006)
    cv.shape(R_(line([(cx - s * 0.12, base - s * 0.62), (cx + s * 0.06, base - s * 0.44), (cx + s * 0.0, base - s * 0.2)], s * 0.075)), skin, bevel=0.006,
             shadow=0.1, outline=0.45, ow=0.006)
    D(cv, R_(line([(cx - s * 0.12, base - s * 0.62), (cx - s * 0.02, base - s * 0.52)], s * 0.095)), dark, bevel=0.005, outline=0.4, ow=0.005)
    cv.shape(R_(line([(cx - s * 0.1, base - s * 0.66), (cx + s * 0.16, base - s * 0.86)], s * 0.16)), jersey, bevel=0.012, gloss=0.3, shadow=0.15)
    cv.shape(R_(line([(cx + s * 0.16, base - s * 0.84), (cx + s * 0.24, base - s * 0.63)], s * 0.055)), skin, bevel=0.005, shadow=0.1, outline=0.45,
             ow=0.006)
    cv.shape(R_(ell(cx + s * 0.25, base - s * 0.95, s * 0.075)), skin, bevel=0.012, shadow=0.1, outline=0.5, ow=0.006)
    cv.shape(R_(ell(cx + s * 0.245, base - s * 0.985, s * 0.08, s * 0.045)), cap or jersey, bevel=0.006, shadow=0, outline=0.4, ow=0.005)


def hz_tour_de_france():
    cv = Canvas(3130)
    K.sky(cv, 'day', horizon=0.55, clouds=0.35)
    K.mountains(cv, 0.56, '#7f8fa8', n=3, height=0.36)
    K.hills(cv, 0.52, '#6aa052', 0.05)

    def yr(x):
        return 0.80 - 0.26 * (x - 0.2)

    for (x, s) in ((0.36, 0.16), (0.62, 0.14), (0.93, 0.13)) + (((-0.15, 0.2), (1.16, 0.12)) if WIDE else ()):
        K.tree(cv, x, yr(x) - 0.075, s, 'pine', leaf='#2f6a3c')
    cv.over(vgrad('#5a9648', '#3a6e34', 0.6, 1.0), poly([(XL, yr(XL)), (XR, yr(XR)), (XR, 1.03), (XL, 1.03)]))
    road = poly([(XL, yr(XL) - 0.055), (XR, yr(XR) - 0.055), (XR, yr(XR) + 0.055), (XL, yr(XL) + 0.055)])
    cv.shape(road, '#8f8f96', bevel=0.008, shadow=0.2, outline=0.4)
    cv.over('#f4f0e0', line([(XL, yr(XL) + 0.045), (XR, yr(XR) + 0.045)], 0.006) * 0.7)
    ang = math.degrees(math.atan(0.26))
    riders = [(0.20, '#2f6fd0', '#f4f4f4'), (0.475, '#d0342c', '#f4f4f4'), (0.75, '#f6d21a', None)]
    if WIDE:
        riders = [(-0.20, '#f08a2c', None), (-0.075, '#3fa060', '#f4f4f4')] + riders
    for (x, jc, cc) in riders:
        cyclist(cv, x, yr(x) + 0.024, 0.28, jc, ang, cc)
    cv.shape(rrect(0.115, 0.88, 0.17, 0.955, 0.02), '#f4f0e6', bevel=0.012, shadow=0.25)        # kilometre stone
    D(cv, rrect(0.115, 0.88, 0.17, 0.91, 0.02) * band(0, 0.905), '#d0342c', bevel=0.006)
    cs = ['#3a3a5a', '#6a2c2c', '#2f4a3f', '#4a3a2a', '#5a2c4a']
    cv.shape(rect(0.642, 0.76, 0.65, 0.90), '#4a3a2a', bevel=0.003, shadow=0.1, outline=0.4, ow=0.005)
    fl = rect(0.65, 0.762, 0.74, 0.815)
    cv.shape(fl, '#f4f4f0', bevel=0.004, shadow=0.15, outline=0.5, ow=0.007)
    cv.over('#2a4fb0', rect(0.65, 0.762, 0.68, 0.815) * fl)
    cv.over('#d0342c', rect(0.71, 0.762, 0.74, 0.815) * fl)
    crowd(cv, [0.50, 0.60, 0.70, 0.80, 0.90] + ([1.0, 1.09, 1.18] if WIDE else []), 0.97, 0.155, cs, seed_hat=[1, 3, 0, 2, 3])
    return fin(cv, 'gold', 'gold')


def newspaper(cv, cx, cy, w, h, ang=0):
    m = rot(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), ang, cx, cy)
    cv.shape(m, '#f1ead6', bevel=0.006, gloss=0.1, shadow=0.3)
    lm = union(rect(cx - w * 0.42, cy - h * 0.40, cx + w * 0.42, cy - h * 0.22), rect(cx - w * 0.42, cy - h * 0.10, cx - w * 0.05, cy + h * 0.38))
    for k in range(4):
        y = cy - h * 0.08 + k * h * 0.13
        lm = union(lm, rect(cx + w * 0.02, y, cx + w * 0.42, y + h * 0.055))
    cv.over('#2a2a30', rot(lm, ang, cx, cy) * 0.8)


def hz_fleet_street():
    cv = Canvas(3131)
    K.sky(cv, 'smog', horizon=0.62, clouds=0.5)
    dc = '#8a96a8'                                                    # the cathedral dome at the end of the street
    cv.shape(rect(0.385, 0.365, 0.615, 0.62), '#d8d0c0', bevel=0.012)
    K.columns(cv, 0.39, 0.61, 0.385, 0.50, 7, '#eee8dc')
    K.dome(cv, 0.5, 0.37, 0.12, 0.135, dc, finial=None, gloss=0.4, ribs=6)
    cv.shape(rect(0.482, 0.165, 0.518, 0.24), '#e8e0d0', bevel=0.008, shadow=0)
    cv.shape(ell(0.5, 0.162, 0.023, 0.02), dc, bevel=0.01, shadow=0)
    cv.shape(union(rect(0.4965, 0.09, 0.5035, 0.145), rect(0.485, 0.105, 0.515, 0.112)), K.GOLD, bevel=0.002, shadow=0, outline=0.45, ow=0.005)
    for sgn in (-1, 1):                                               # newspaper offices
        xi = 0.5 + sgn * 0.205
        xo = XL if sgn < 0 else XR
        top = 0.21 if sgn < 0 else 0.16
        f = rect(min(xi, xo), top, max(xi, xo), 0.70)
        cv.shape(f, '#6a5a52' if sgn < 0 else '#7a6658', bevel=0.012)
        cv.shape(rect(min(xi - sgn * 0.015, xo), top - 0.02, max(xi - sgn * 0.015, xo), top + 0.012), '#8a7a6e', bevel=0.006, shadow=0.15)
        wm = Z()
        x = xi + sgn * 0.05
        while XMIN - 0.05 < x < XMAX + 0.05:
            for y in np.arange(top + 0.05, 0.60, 0.085):
                wm = union(wm, rect(x - 0.022, y, x + 0.022, y + 0.05))
            x += sgn * 0.075
        cv.glow(wm * f, '#ffc060', 0.012, 0.35)
        cv.over('#ffd98a', wm * f * 0.95)
    floorband(cv, 0.885, '#4a3e36')
    iron = '#2f4a48'                                                  # the rotary press
    cv.shape(line([(0.17, 0.632), (0.395, 0.578), (0.478, 0.70), (0.56, 0.822), (0.70, 0.62)], 0.014), '#f1ead6', bevel=0, shadow=0.15, outline=0.4, ow=0.006)
    cv.shape(sub(rrect(0.29, 0.50, 0.73, 0.895, 0.03), rrect(0.335, 0.55, 0.685, 0.86, 0.02)), iron, bevel=0.014, gloss=0.3)
    cv.shape(ell(0.17, 0.745, 0.115), '#f1ead6', bevel=0.03, depth=1.2, gloss=0.2)      # the reel of newsprint
    cv.mul(union(ring(0.17, 0.745, 0.085, 0.085, 0.005), ring(0.17, 0.745, 0.055, 0.055, 0.005)), 0.2)
    cv.shape(ell(0.17, 0.745, 0.03), '#5a4636', bevel=0.01)
    cv.shape(rect(0.155, 0.84, 0.185, 0.895), iron, bevel=0.006)
    for (x, y, r, c) in ((0.405, 0.655, 0.078, '#b8c2cc'), (0.56, 0.745, 0.078, '#3a4250'), (0.505, 0.57, 0.036, '#22262e'), (0.65, 0.80, 0.032, '#b8c2cc')):
        cv.shape(ell(x, y, r), c, bevel=r * 0.5, depth=1.3, gloss=0.6, shadow=0.3)
        D(cv, ell(x, y, r * 0.22), '#d2a444', bevel=0.004, gloss=0.6)
    cv.shape(poly([(0.655, 0.545), (0.765, 0.545), (0.71, 0.665)]), '#b8c2cc', bevel=0.012, gloss=0.5)     # folder
    for k in range(4):                                                # the pile of papers
        cv.shape(rect(0.70, 0.905 - k * 0.024, 0.925, 0.93 - k * 0.024), '#efe8d2', bevel=0.004, shadow=0.1, outline=0.45, ow=0.006)
    newspaper(cv, 0.765, 0.735, 0.13, 0.11, 28)
    newspaper(cv, 0.86, 0.745, 0.13, 0.11, -18)
    newspaper(cv, 0.81, 0.815, 0.20, 0.115, -4)
    if WIDE:
        newspaper(cv, 1.03, 0.90, 0.15, 0.10, 12)
        for k in range(6):
            cv.shape(rect(1.08, 0.905 - k * 0.024, 1.24, 0.93 - k * 0.024), '#efe8d2', bevel=0.004, shadow=0.1, outline=0.45, ow=0.006)
        cv.shape(ell(-0.11, 0.79, 0.10), '#f1ead6', bevel=0.03, depth=1.2, gloss=0.2)
        cv.shape(ell(-0.11, 0.79, 0.026), '#5a4636', bevel=0.01)
    return fin(cv, 'gold', 'gold')


def hz_maudslays_workshop():
    cv = Canvas(3132)
    wallfill(cv, '#75655a', '#4a3e36', 0.9)
    for (x, w) in ([(0.69, 0.36)] + ([(-0.08, 0.26), (1.19, 0.2)] if WIDE else [])):
        window(cv, x, 0.11, w, 0.33, sky=('#b9d2e6', '#eef5f8'), frame='#3a2c22', arch=False, nx=4 if w > 0.3 else 3, ny=3, glow=0.4)
    lightpool(cv, 0.69, 0.3, 0.7, '#fff0d0', 0.25)
    floorband(cv, 0.905, '#5a4634')
    iron, brass, steel, dk = '#46525e', '#d2a444', '#c8d0d8', '#2a2f38'
    if WIDE:
        fx, fy, fr = -0.12, 0.60, 0.15                                # belt flywheel
        wm = ring(fx, fy, fr, fr, 0.03)
        for a in range(0, 180, 45):
            wm = union(wm, rot(rect(fx - fr, fy - 0.008, fx + fr, fy + 0.008), a, fx, fy))
        cv.shape(poly([(fx - 0.07, 0.905), (fx - 0.02, fy), (fx + 0.02, fy), (fx + 0.07, 0.905)]), iron, bevel=0.012)
        cv.shape(wm, '#5a6672', bevel=0.01, gloss=0.5, shadow=0.3)
        cv.shape(ell(fx, fy, 0.03), brass, bevel=0.012, gloss=0.6)
        cv.shape(poly([(1.04, 0.78), (1.22, 0.78), (1.19, 0.82), (1.16, 0.84), (1.17, 0.905), (1.07, 0.905), (1.08, 0.84), (1.04, 0.81)]), dk, bevel=0.014, gloss=0.4)   # anvil
    for x in (0.20, 0.80):                                            # legs
        cv.shape(poly([(x - 0.07, 0.905), (x - 0.028, 0.70), (x + 0.028, 0.70), (x + 0.07, 0.905)]), iron, bevel=0.012, gloss=0.3)
        D(cv, poly([(x - 0.032, 0.885), (x, 0.76), (x + 0.032, 0.885)]), dk, bevel=0.004, gloss=0)
    cv.shape(rect(0.09, 0.655, 0.91, 0.705), iron, bevel=0.012, gloss=0.4)                 # bed
    ls = rect(0.14, 0.725, 0.88, 0.754)                               # lead screw
    cv.shape(ls, brass, bevel=0.01, depth=1.3, gloss=0.6, shadow=0.2)
    th = Z()
    for x in np.arange(0.15, 0.88, 0.022):
        th = union(th, line([(x, 0.754), (x + 0.012, 0.725)], 0.006, round_caps=False))
    cv.mul(th * ls, 0.4)
    for x in (0.135, 0.885):
        cv.shape(rect(x - 0.016, 0.705, x + 0.016, 0.772), iron, bevel=0.006)
    cv.shape(rect(0.105, 0.455, 0.255, 0.66), iron, bevel=0.014, gloss=0.4)                # headstock
    cv.shape(rect(0.255, 0.54, 0.295, 0.585), steel, bevel=0.01, gloss=0.6)
    cv.shape(rect(0.29, 0.495, 0.318, 0.63), steel, bevel=0.008, gloss=0.6)
    wp = rect(0.318, 0.545, 0.735, 0.58)                              # the work: a screw being cut
    cv.shape(wp, steel, bevel=0.012, depth=1.4, gloss=0.7, shadow=0.2)
    tw_ = Z()
    for x in np.arange(0.36, 0.60, 0.017):
        tw_ = union(tw_, line([(x, 0.58), (x + 0.01, 0.545)], 0.006, round_caps=False))
    cv.mul(tw_ * wp, 0.45)
    cv.shape(rect(0.745, 0.495, 0.865, 0.66), iron, bevel=0.014, gloss=0.4)                # tailstock
    cv.shape(poly([(0.745, 0.548), (0.745, 0.578), (0.715, 0.563)]), steel, bevel=0.003, gloss=0.6, shadow=0)
    cv.shape(rect(0.865, 0.552, 0.885, 0.574), steel, bevel=0.004)
    cv.shape(ell(0.893, 0.563, 0.014, 0.055), brass, bevel=0.008, gloss=0.6)
    cv.shape(rect(0.455, 0.625, 0.625, 0.662), iron, bevel=0.008, gloss=0.4)               # slide rest
    cv.shape(rect(0.485, 0.588, 0.595, 0.63), brass, bevel=0.008, gloss=0.6)
    cv.shape(rect(0.52, 0.545, 0.56, 0.595), dk, bevel=0.006)
    cv.shape(line([(0.54, 0.645), (0.54, 0.70)], 0.012), steel, bevel=0.004, shadow=0.1, outline=0.4, ow=0.006)
    cv.shape(ell(0.54, 0.708, 0.022), dk, bevel=0.01, gloss=0.5)
    cv.shape(K.gear(0.152, 0.50, 0.082, 12, 0.22), brass, bevel=0.012, gloss=0.6, shadow=0.3)   # change wheels
    cv.shape(K.gear(0.17, 0.668, 0.058, 9, 0.25), brass, bevel=0.01, gloss=0.6, shadow=0.3)
    return fin(cv, 'gold', 'gold')


def hz_hoover_dam():
    cv = Canvas(3133)
    K.sky(cv, 'noon', horizon=0.24, clouds=0.25)
    K.hills(cv, 0.19, '#b8684a', 0.025, seed_scale=2)
    cv.over(vgrad('#4f9ad8', '#1f5fa8', 0.21, 0.38), band(0.225, 0.42, 1.0))              # the lake
    for x in (0.29, 0.37, 0.63, 0.71):                                # intake towers
        cv.shape(rect(x - 0.022, 0.20, x + 0.022, 0.37), '#ece6d4', bevel=0.014, depth=1.3, shadow=0.2)
        cv.shape(rect(x - 0.028, 0.185, x + 0.028, 0.212), '#c9c2ae', bevel=0.006, shadow=0)
        D(cv, rect(x - 0.005, 0.235, x + 0.005, 0.30), '#5a6a78', bevel=0)
    crest = [(0.5 + 0.275 * math.cos(math.radians(a)), 0.365 + 0.05 * math.sin(math.radians(a))) for a in range(180, 361, 12)]
    face = poly(crest + [(0.612, 0.905), (0.388, 0.905)])
    cv.shape(face, hgrad('#f4eedc', '#c4bba6', 0.25, 0.75), bevel=0.02, depth=1.1, gloss=0.1, shadow=0.3, grad=0.1)
    jm = Z()
    for i in range(1, 9):
        t = i / 9.0
        xt, yt = crest[int(round(t * (len(crest) - 1)))]
        jm = union(jm, line([(xt, yt + 0.01), (0.388 + 0.224 * t, 0.905)], 0.005, round_caps=False))
    for k in range(1, 6):
        jm = union(jm, arc(0.5, 0.365 + k * 0.088, 0.275 - k * 0.027, 0.05 - k * 0.006, 180, 360, 0.004))
    cv.mul(jm * face, 0.14)
    cv.mul(poly([(0.60, 0.32), (0.80, 0.37), (0.615, 0.905), (0.555, 0.905)]) * face, 0.2)
    cv.shape(arc(0.5, 0.365, 0.275, 0.05, 180, 360, 0.018), '#eee8d6', bevel=0.004, shadow=0.15, outline=0.4, ow=0.006)
    cv.shape(rect(0.405, 0.845, 0.465, 0.915), '#e6dfcc', bevel=0.008)                    # power house
    cv.shape(rect(0.535, 0.845, 0.595, 0.915), '#e6dfcc', bevel=0.008)
    cv.shape(poly([(0.455, 0.90), (0.545, 0.90), (0.61, 1.03), (0.39, 1.03)]), '#2f86a8', bevel=0.008, depth=-0.6, gloss=0.2, shadow=0, outline=0.3)
    cv.add('#ffffff', ell(0.5, 0.915, 0.035, 0.012, soft=3.0) * 0.6)
    lw = poly([(XL, 0.13), (0.06, 0.15), (0.17, 0.215), (0.235, 0.33), (0.30, 0.42), (0.395, 0.90), (0.36, 1.03), (XL, 1.03)], soft=1.2)
    rw = poly([(XR, 0.11), (0.95, 0.14), (0.84, 0.20), (0.77, 0.32), (0.70, 0.42), (0.605, 0.90), (0.64, 1.03), (XR, 1.03)], soft=1.2)
    for wm, c in ((lw, '#96482f'), (rw, '#bc6646')):                  # canyon walls
        cv.shape(wm, c, bevel=0.04, depth=1.2, gloss=0.05, shadow=0.3)
        n = noise(cv.rng, 5, 3)
        st = (np.sin(YN * 70 + n * 9) > 0.55).astype(np.float32)
        cv.mul(ndi.gaussian_filter(st, 1.2) * wm, 0.16)
    if WIDE:
        K.mast(cv, -0.14, 0.135, 0.13, beacon=None)
        K.mast(cv, 1.15, 0.115, 0.13, beacon=None)
    return fin(cv, 'gold', 'gold')


def hz_blasting_works():
    cv = Canvas(3134)
    K.sky(cv, 'day', horizon=0.60, clouds=0.45)
    treeline(cv, 0.57, '#4f7a4a', 0.02, 0.04)
    groundband(cv, 0.60, '#a89878', 0.2)
    for pts in ([(XL, 0.645), (-0.02, 0.43), (0.26, 0.43), (0.37, 0.645)], [(0.63, 0.645), (0.74, 0.45), (1.02, 0.45), (XR, 0.645)]):
        cv.shape(poly(pts, soft=1.5), '#6f8a4e', bevel=0.03, depth=1.2, shadow=0.25)         # earth blast walls
    cv.shape(rect(0.41, 0.475, 0.59, 0.645), '#a8523a', bevel=0.012)                        # magazine
    cv.shape(poly([(0.39, 0.485), (0.5, 0.405), (0.61, 0.485)]), '#46546a', bevel=0.014)
    D(cv, rect(0.47, 0.535, 0.53, 0.645), '#2a2f38', bevel=0.006, gloss=0.2, outline=0.4, ow=0.006)
    cv.shape(rect(0.797, 0.25, 0.805, 0.46), '#3a3a40', bevel=0.003, shadow=0.1, outline=0.4, ow=0.005)
    flagp(cv, 0.805, 0.25, 0.10, 0.055, '#d0281e')
    fm = union(band(0.628, 0.634), band(0.668, 0.674))                # fence
    x = XMIN - 0.03
    while x < XMAX + 0.05:
        fm = union(fm, rect(x - 0.007, 0.595, x + 0.007, 0.72))
        x += 0.115
    cv.shape(fm, '#5e4a36', bevel=0.003, shadow=0.15, outline=0.4, ow=0.006)
    bx_ = 0.25                                                        # plunger exploder
    cv.shape(line([(bx_ + 0.085, 0.63), (0.40, 0.61), (0.455, 0.70), (0.47, 0.93), (0.56, 0.955)], 0.009), '#1c1c24', bevel=0, shadow=0.15, outline=0)
    cv.shape(rect(bx_ - 0.012, 0.42, bx_ + 0.012, 0.66), '#aab4c0', bevel=0.006, gloss=0.6)
    cv.shape(rrect(bx_ - 0.09, 0.382, bx_ + 0.09, 0.43, 0.02), '#3a2a20', bevel=0.014, gloss=0.3)
    cv.shape(rrect(bx_ - 0.115, 0.645, bx_ + 0.115, 0.90, 0.012), '#9a3a2a', bevel=0.016, gloss=0.2)
    cv.shape(rect(bx_ - 0.125, 0.635, bx_ + 0.125, 0.668), '#5e3a1e', bevel=0.008)
    for sx in (-1, 1):
        cv.shape(ell(bx_ + sx * 0.085, 0.63, 0.017), '#d2a444', bevel=0.008, gloss=0.7)
    D(cv, rect(bx_ - 0.06, 0.745, bx_ + 0.06, 0.805), '#d2a444', bevel=0.004, gloss=0.5)

    def crate(x0, y0, x1, y1):
        m = rect(x0, y0, x1, y1)
        cv.shape(m, '#c09a5a', bevel=0.012, gloss=0.1)
        h = y1 - y0
        cv.mul(union(rect(x0, y0 + h * 0.3 - 0.003, x1, y0 + h * 0.3 + 0.003), rect(x0, y0 + h * 0.7 - 0.003, x1, y0 + h * 0.7 + 0.003)) * m, 0.25)
        cx_, cy_, r = (x0 + x1) / 2, (y0 + y1) / 2, h * 0.37
        cv.shape(regpoly(cx_, cy_, r, 4), '#e8501c', bevel=0.006, gloss=0.2, shadow=0, outline=0.6, ow=0.006)
        cv.over('#1c1c24', star(cx_, cy_, r * 0.5, 8, 0.45))

    crate(0.50, 0.75, 0.70, 0.91)
    crate(0.71, 0.75, 0.91, 0.91)
    crate(0.60, 0.59, 0.80, 0.75)
    return fin(cv, 'steel')


def target(cv, cx, cy, s):
    cv.shape(union(rect(cx - s * 0.36, cy + s * 0.3, cx - s * 0.28, cy + s * 0.9), rect(cx + s * 0.28, cy + s * 0.3, cx + s * 0.36, cy + s * 0.9)),
             '#6a4a2e', bevel=0.005)
    cv.shape(rect(cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.5), '#f4f0e2', bevel=0.01, shadow=0.3)
    cv.over('#1c1c24', ring(cx, cy, s * 0.38, s * 0.38, s * 0.06) * 0.95)
    cv.over('#1c1c24', ell(cx, cy, s * 0.24))
    cv.over('#f4f0e2', ell(cx, cy, s * 0.075))


def hz_small_arms_range():
    cv = Canvas(3135)
    K.sky(cv, 'day', horizon=0.52, clouds=0.4)
    treeline(cv, 0.30, '#3f6a40', 0.03, 0.12)
    treeline(cv, 0.365, '#b0925e', 0.012, 0.25)                        # sand butts
    groundband(cv, 0.585, '#6f9a52', 0.2)
    cv.shape(rect(0.356, 0.15, 0.366, 0.61), '#e4e0d4', bevel=0.003, shadow=0.15, outline=0.45, ow=0.006)
    flagp(cv, 0.366, 0.15, 0.13, 0.075, '#d0281e')
    for k in (range(-1, 4) if WIDE else range(0, 3)):
        target(cv, 0.22 + 0.28 * k, 0.455, 0.19)
    floorband(cv, 0.845, '#7a5a3a', edge='#9a7448')
    for (x, w) in ((0.36, 0.115), (0.67, 0.105)):                      # sandbags
        cv.shape(ell(x, 0.80, w, 0.048), '#c9b48a', bevel=0.03, depth=1.3, gloss=0.1)
    y0 = 0.725                                                        # the rifle on its rest
    steel, wood = '#3a4048', '#8a5630'
    cv.shape(rect(0.60, y0 + 0.008, 0.90, y0 + 0.032), steel, bevel=0.008, gloss=0.5, shadow=0.2)
    cv.shape(rect(0.872, y0 - 0.014, 0.886, y0 + 0.012), steel, bevel=0.003, shadow=0)
    cv.shape(arc(0.345, y0 + 0.055, 0.032, 0.024, 0, 180, 0.008), steel, bevel=0.003, shadow=0.1, outline=0.4, ow=0.005)
    cv.shape(rect(0.405, y0 + 0.04, 0.455, y0 + 0.095), steel, bevel=0.008, gloss=0.4)
    stock = poly([(0.10, y0 + 0.012), (0.112, y0 + 0.09), (0.19, y0 + 0.078), (0.30, y0 + 0.04), (0.36, y0 + 0.052), (0.70, y0 + 0.046),
                  (0.70, y0 + 0.004), (0.33, y0 - 0.006), (0.24, y0 - 0.014)])
    cv.shape(stock, wood, bevel=0.016, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.33, y0 - 0.028, 0.53, y0 + 0.012), steel, bevel=0.008, gloss=0.5, shadow=0.15)
    cv.shape(rect(0.365, y0 - 0.046, 0.385, y0 - 0.024), steel, bevel=0.003, shadow=0)
    for (x, a) in ((0.20, 12), (0.245, -8), (0.285, 20)):              # spent brass
        cv.shape(rot(rrect(x - 0.022, 0.892, x + 0.022, 0.908, 0.006), a, x, 0.90), '#e8c050', bevel=0.006, gloss=0.8, shadow=0.2)
    return fin(cv, 'steel')


def hz_navigation_instrument_works():
    cv = Canvas(3136)
    wallfill(cv, '#3a5a66', '#22383f', 0.72)
    lightpool(cv, 0.3, 0.2, 0.8, '#d8f0f0', 0.2)
    ch = rect(0.44, 0.12, 0.925, 0.47)                                # a pinned chart
    cv.shape(ch, '#cfe0dc', bevel=0.006, shadow=0.3)
    gm = Z()
    for x in np.arange(0.50, 0.92, 0.08):
        gm = union(gm, rect(x - 0.002, 0.12, x + 0.002, 0.47))
    for y in np.arange(0.18, 0.47, 0.08):
        gm = union(gm, rect(0.44, y - 0.002, 0.925, y + 0.002))
    cv.mul(gm * ch, 0.18)
    cv.shape(poly([(0.44, 0.29), (0.53, 0.25), (0.60, 0.31), (0.575, 0.40), (0.50, 0.47), (0.44, 0.47)], soft=1.5) * ch, '#d8c890', bevel=0.006,
             shadow=0, outline=0.4, ow=0.005)
    cv.over('#c0392b', line([(0.62, 0.43), (0.74, 0.30), (0.89, 0.19)], 0.006) * 0.85)
    cv.over('#24344c', star(0.83, 0.385, 0.045, 8, 0.4) * 0.9)
    floorband(cv, 0.70, '#7a5230', edge='#9a6e42')
    br, bd, glass = '#d8aa44', '#8a6420', '#cfe6ee'
    kx = 0.80                                                         # marine chronometer in its box
    cv.shape(poly([(kx - 0.10, 0.58), (kx + 0.10, 0.58), (kx + 0.115, 0.455), (kx - 0.085, 0.455)]), '#5e2e1a', bevel=0.01)
    D(cv, poly([(kx - 0.086, 0.57), (kx + 0.09, 0.57), (kx + 0.102, 0.468), (kx - 0.073, 0.468)]), '#2f5a44', bevel=0.004, gloss=0)
    cv.shape(rect(kx - 0.10, 0.572, kx + 0.10, 0.735), '#7a3e22', bevel=0.014, gloss=0.3)
    D(cv, rect(kx - 0.012, 0.67, kx + 0.012, 0.70), br, bevel=0.004, gloss=0.6)
    cv.shape(ell(kx, 0.565, 0.09), br, bevel=0.014, gloss=0.7, shadow=0.3)
    cv.shape(ell(kx, 0.565, 0.072), '#f6f1e0', bevel=0.012, depth=-0.6, gloss=0.3, shadow=0, outline=0.5)
    cv.over('#1c1c24', union(line([(kx, 0.565), (kx, 0.512)], 0.008), line([(kx, 0.565), (kx + 0.034, 0.585)], 0.008),
                             ring(kx, 0.602, 0.018, 0.018, 0.005)))
    px, py, r, tilt = 0.27, 0.305, 0.38, 10                           # sextant
    a0, a1 = 62, 118

    def R_(m):
        return rot(m, tilt, px, py)

    def P_(a, rr):
        return (px + rr * math.cos(math.radians(a)), py + rr * math.sin(math.radians(a)))

    fr = union(line([(px, py), P_(a0, r)], 0.022), line([(px, py), P_(a1, r)], 0.022), arc(px, py, r, r, a0, a1, 0.042),
               line([P_(a0, r * 0.55), P_(a1, r * 0.55)], 0.016))
    cv.shape(R_(fr), br, bevel=0.008, gloss=0.7, shadow=0.35)
    tk = Z()
    for a in range(a0 + 4, a1, 6):
        tk = union(tk, line([P_(a, r - 0.014), P_(a, r + 0.014)], 0.005, round_caps=False))
    cv.mul(R_(tk), 0.5)
    cv.shape(R_(line([(px, py), P_(99, r + 0.012)], 0.018)), bd, bevel=0.006, gloss=0.5, shadow=0.2)
    cv.shape(R_(rect(P_(99, r)[0] - 0.03, P_(99, r)[1] - 0.012, P_(99, r)[0] + 0.03, P_(99, r)[1] + 0.03)), br, bevel=0.008, gloss=0.7, shadow=0.15)
    cv.shape(R_(rrect(px - 0.03, py + 0.125, px + 0.17, py + 0.165, 0.008)), '#2a2f38', bevel=0.012, gloss=0.5, shadow=0.25)     # telescope
    cv.shape(R_(rect(px - 0.032, py - 0.04, px + 0.032, py + 0.022)), glass, bevel=0.006, gloss=0.8, shadow=0.2)                 # index mirror
    cv.shape(R_(rect(px - 0.125, py + 0.115, px - 0.085, py + 0.175)), glass, bevel=0.006, gloss=0.8, shadow=0.2)                # horizon glass
    cv.shape(ell(px, py, 0.02), br, bevel=0.01, gloss=0.8, shadow=0)
    cx_, cy_ = 0.565, 0.815                                           # ship's compass
    cv.shape(union(ell(cx_, cy_ + 0.055, 0.155, 0.068), rect(cx_ - 0.155, cy_, cx_ + 0.155, cy_ + 0.055)), bd, bevel=0.02, gloss=0.5)
    cv.shape(ell(cx_, cy_, 0.155, 0.068), br, bevel=0.012, gloss=0.7, shadow=0)
    cv.shape(ell(cx_, cy_, 0.13, 0.054), '#f6f1e0', bevel=0.01, depth=-0.6, gloss=0.2, shadow=0, outline=0.5)
    rose = []
    for i in range(8):
        rr = 0.118 if i % 2 == 0 else 0.042
        a = math.radians(i * 45)
        rose.append((cx_ + rr * math.sin(a), cy_ - rr * math.cos(a) * 0.42))
    cv.over('#24344c', poly(rose) * 0.95)
    cv.over('#c8281e', poly([(cx_ - 0.022, cy_ - 0.004), (cx_, cy_ - 0.118 * 0.42), (cx_ + 0.022, cy_ - 0.004)]))
    cv.shape(ell(cx_, cy_, 0.012, 0.007), br, bevel=0.004, gloss=0.8, shadow=0)
    cv.add('#ffffff', arc(cx_, cy_, 0.105, 0.042, 200, 250, 0.008) * 0.6)
    dv = union(line([(0.13, 0.80), (0.31, 0.915)], 0.01), line([(0.13, 0.80), (0.335, 0.855)], 0.01))                           # dividers
    cv.shape(dv, '#c8d0d8', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.45, ow=0.006)
    cv.shape(ell(0.13, 0.80, 0.018), br, bevel=0.008, gloss=0.7, shadow=0.1)
    return fin(cv, 'steel')


def hz_avant_garde_salon():
    cv = Canvas(3137)
    wallfill(cv, '#ece6d8', '#c8c0b0', 1.0, tex=0.08)
    lightpool(cv, 0.5, 0.0, 0.9, '#fff8e8', 0.25)
    floorband(cv, 0.86, '#5a4634')

    def hang(x0, y0, x1, y1, bg):
        cv.shape(rect(x0 - 0.014, y0 - 0.014, x1 + 0.014, y1 + 0.014), '#2a2420', bevel=0.008, shadow=0.3)
        m = rect(x0, y0, x1, y1)
        cv.shape(m, bg, bevel=0, shadow=0, outline=0, grad=0.04)
        return m

    a = hang(0.09, 0.13, 0.41, 0.58, '#f4f0e4')                        # a grid of primaries
    cv.over('#d0281e', rect(0.19, 0.13, 0.41, 0.46) * a)
    cv.over('#1f4fb0', rect(0.09, 0.46, 0.19, 0.58) * a)
    cv.over('#f2d21a', rect(0.33, 0.46, 0.41, 0.58) * a)
    cv.over('#15151b', union(rect(0.183, 0.13, 0.197, 0.58), rect(0.09, 0.453, 0.41, 0.467), rect(0.323, 0.46, 0.337, 0.58), rect(0.09, 0.263, 0.19, 0.277)) * a)
    b = hang(0.49, 0.11, 0.71, 0.37, '#27407a')                        # whirling discs
    for (rr, c) in ((0.105, '#f08a2c'), (0.08, '#f2d23a'), (0.055, '#d0342c'), (0.03, '#3fb0c8')):
        cv.over(c, ell(0.585, 0.235, rr) * b)
    for (rr, c) in ((0.07, '#3fa060'), (0.045, '#f4f0e4'), (0.02, '#15151b')):
        cv.over(c, ell(0.69, 0.345, rr) * b)
    c_ = hang(0.775, 0.17, 0.925, 0.53, '#f1ecdc')                     # floating planes
    cv.over('#15151b', rot(rect(0.80, 0.215, 0.89, 0.305), 14, 0.845, 0.26) * c_)
    cv.over('#d0281e', rot(rect(0.83, 0.345, 0.905, 0.385), -24, 0.865, 0.365) * c_)
    cv.over('#f2d21a', rot(rect(0.79, 0.43, 0.87, 0.452), 30, 0.83, 0.44) * c_)
    cv.over('#1f4fb0', ell(0.895, 0.475, 0.022) * c_)
    d_ = hang(0.49, 0.43, 0.71, 0.60, '#d9c9a0')                       # fractured still life
    for (c, pts) in (('#3f8a8a', [(0.49, 0.43), (0.60, 0.43), (0.55, 0.60), (0.49, 0.60)]), ('#8a4a2a', [(0.60, 0.43), (0.71, 0.43), (0.71, 0.52), (0.63, 0.55)]),
                     ('#15151b', [(0.55, 0.60), (0.585, 0.50), (0.63, 0.55), (0.66, 0.60)])):
        cv.over(c, poly(pts) * d_)
    for (x, s, h, c) in ((0.19, 0.44, 2, '#1c1e2a'), (0.43, 0.37, 3, '#2a2430'), (0.655, 0.42, 1, '#1c1e2a'), (0.87, 0.38, 0, '#22283a')) + \
            (((-0.12, 0.42, 3, '#22283a'), (1.13, 0.43, 2, '#2a2430')) if WIDE else ()):
        cv.shape(person(x, 1.03, s, h), c, bevel=0.02, gloss=0.08, shadow=0.3, outline=0.3)
    return fin(cv, 'steel')


# @@APPEND@@


ICONS = {k: v for k, v in list(globals().items()) if k.startswith('hz_') and callable(v)}

if __name__ == '__main__':
    from sheet import run
    run('icons_h3', 'h3', procs=6)
