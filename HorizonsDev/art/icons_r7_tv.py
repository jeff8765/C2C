"""Round 7 "Tapestry" - batch TV: 29 civic buttons (fin(cv, 'copper')), one bold symbol per civic."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from paint import *
import kit as K
import kit_extra as X


# ------------------------------------------------------------------ helpers
def lines(segs, w, soft=0.6):
    m = Z()
    for s in segs:
        m = union(m, line(list(s), w, soft))
    return m


def rmask(cx, cy, r):
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    return np.clip(1 - d / r, 0, 1)


def ellr(cx, cy, rx, ry, ang=0.0):
    """Ellipse rotated ang degrees counter-clockwise."""
    m = ell(cx, cy, rx, ry)
    return rot(m, ang, cx, cy) if ang else m


def tex(cv, m, scale=10, amt=0.18):
    """Darken a mask region with smooth noise (leather, stone, wood grain)."""
    n = noise(cv.rng, scale, 3)
    cv.mul(m * np.clip(n - 0.35, 0, 1), amt)


def colwhere(cond, a, b):
    return np.where(cond[..., None], C(a), C(b)).astype(np.float32)


def scribble_rows(cv, m, x0, x1, y0, y1, step, w, col, alpha=0.85, wig=0.006, seg=(0.04, 0.12)):
    """Rows of 'handwriting' / script strokes, clipped to mask m."""
    out = Z()
    y = y0
    while y <= y1:
        x = x0 + cv.rng.random() * 0.02
        while x < x1:
            L = seg[0] + (seg[1] - seg[0]) * cv.rng.random()
            xe = min(x1, x + L)
            n = max(3, int((xe - x) / 0.012))
            pts = [(x + (xe - x) * i / n, y + wig * math.sin(i * 2.1 + cv.rng.random())) for i in range(n + 1)]
            out = union(out, line(pts, w, 0.5))
            x = xe + 0.015 + 0.015 * cv.rng.random()
        y += step
    cv.over(col, out * m * alpha)


def finger(p0, p1, w):
    return line([p0, p1], w)


# ------------------------------------------------------------------ GOVERNMENT
def hz_civic_oligarchy():
    cv = Canvas(7101)
    K.interior(cv, '#081028', '#26407e', 0.42, 0.40)
    # back cover and page block (book stands slightly turned, thickness to the right / below)
    cv.shape(rrect(0.20, 0.16, 0.76, 0.89, 0.025), '#4a0c12', bevel=0.015, shadow=0.5)
    pages = poly([(0.62, 0.115), (0.72, 0.17), (0.72, 0.86), (0.20, 0.86), (0.15, 0.82)])
    cv.shape(pages, '#efe2bc', bevel=0.01, shadow=0, outline=0.4, gloss=0.1)
    pl = Z()
    for i in range(6):
        x = 0.645 + i * 0.012
        pl = union(pl, line([(x, 0.13 + i * 0.008), (x, 0.84)], 0.003))
    cv.mul(pl * pages, 0.3)
    # front cover: dark red leather
    cov = rrect(0.12, 0.11, 0.64, 0.83, 0.025)
    cv.shape(cov, '#8c1822', bevel=0.02, gloss=0.3, shadow=0.3)
    tex(cv, cov, 14, 0.25)
    # gold leaf: border, spine, corners
    G = '#f0c040'
    brd = sub(rrect(0.16, 0.15, 0.60, 0.79, 0.015), rrect(0.185, 0.175, 0.575, 0.765, 0.012))
    cv.shape(brd, G, bevel=0.006, gloss=0.6, shadow=0.2, outline=0.3, ow=0.006)
    cv.shape(rrect(0.11, 0.11, 0.165, 0.83, 0.02), G, bevel=0.012, gloss=0.6, shadow=0.2, outline=0.5)
    for y in (0.24, 0.40, 0.56, 0.72):
        cv.shape(rect(0.105, y - 0.012, 0.17, y + 0.012), '#d49a24', bevel=0.006, shadow=0, outline=0.4, ow=0.006)
    for (x, y, dx, dy) in ((0.64, 0.11, -1, 1), (0.64, 0.83, -1, -1)):
        cv.shape(poly([(x, y), (x + dx * 0.10, y), (x, y + dy * 0.10)]), G, bevel=0.008, gloss=0.6, shadow=0, outline=0.45)
    # small coat of arms on the cover
    sx, sy, sw = 0.36, 0.30, 0.085
    sh = poly([(sx - sw, sy - 0.08), (sx + sw, sy - 0.08), (sx + sw, sy + 0.01), (sx + sw * 0.55, sy + 0.07), (sx, sy + 0.10),
               (sx - sw * 0.55, sy + 0.07), (sx - sw, sy + 0.01)])
    cv.shape(sh, G, bevel=0.012, gloss=0.6, shadow=0.3, outline=0.5)
    inner = poly([(sx - sw + 0.018, sy - 0.062), (sx + sw - 0.018, sy - 0.062), (sx + sw - 0.018, sy + 0.005), (sx + sw * 0.45, sy + 0.055),
                  (sx, sy + 0.08), (sx - sw * 0.45, sy + 0.055), (sx - sw + 0.018, sy + 0.005)])
    cv.shape(inner, '#1d3a8a', bevel=0.006, shadow=0, outline=0.3)
    cv.shape(inter(line([(sx - sw, sy - 0.08), (sx + sw, sy + 0.08)], 0.03), inner), G, bevel=0.005, shadow=0, outline=0.3, ow=0.005)
    # heavy clasp strap and padlock
    cv.shape(rrect(0.46, 0.45, 0.76, 0.53, 0.015), '#d8a22c', bevel=0.014, gloss=0.6, shadow=0.4)
    for x in (0.50, 0.56):
        cv.shape(ell(x, 0.49, 0.013), '#fff0b0', bevel=0.006, shadow=0, outline=0.4, ow=0.005)
    shk = arc(0.75, 0.53, 0.075, 0.10, 180, 360, 0.04)
    cv.shape(shk, '#c8ccd2', bevel=0.016, gloss=0.7, shadow=0.4, outline=0.6)
    body = rrect(0.62, 0.52, 0.88, 0.80, 0.04)
    cv.shape(body, '#e4b03a', bevel=0.03, gloss=0.6, shadow=0.5, outline=0.7)
    kh = union(ell(0.75, 0.62, 0.028), poly([(0.735, 0.63), (0.765, 0.63), (0.775, 0.72), (0.725, 0.72)]))
    cv.shape(kh, '#20140a', bevel=0.008, depth=-1, shadow=0, outline=0, gloss=0)
    return fin(cv, 'copper')


def hz_civic_merchant_republic():
    cv = Canvas(7102)
    cv.fill(vgrad('#2f7f86', '#cfe8d6', 0.0, 0.66))
    n = noise(cv.rng, 5, 3)
    cv.over('#f2fff6', np.clip((n - 0.55) * 2.4, 0, 1) * 0.3 * (YN < 0.66))
    # gold coin shining as the sun
    cv.add('#ffd860', rmask(0.79, 0.19, 0.30) ** 2 * 0.8)
    cv.shape(ell(0.79, 0.19, 0.075), '#f4c235', bevel=0.02, gloss=0.7, shadow=0, outline=0.5)
    cv.shape(ring(0.79, 0.19, 0.05, 0.05, 0.01), '#c8901c', bevel=0, shadow=0, outline=0)
    cv.shape(ell(0.79, 0.19, 0.02), '#c8901c', bevel=0, shadow=0, outline=0)
    K.sea(cv, '#1d7a68', 0.66)
    # round-hulled cog
    hull = union(inter(ell(0.5, 0.50, 0.38, 0.28), band(0.60, 1)),
                 poly([(0.12, 0.54), (0.26, 0.56), (0.26, 0.64), (0.14, 0.64)]),
                 poly([(0.74, 0.56), (0.89, 0.53), (0.86, 0.64), (0.74, 0.64)]))
    cv.shape(hull, '#9a6232', bevel=0.02, gloss=0.25, shadow=0.3)
    pl = lines([[(0.13, 0.66), (0.87, 0.66)], [(0.17, 0.71), (0.83, 0.71)], [(0.25, 0.755), (0.75, 0.755)]], 0.006)
    cv.mul(pl * hull, 0.45)
    cv.shape(rect(0.12, 0.535, 0.27, 0.555), '#6a3e1c', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(rect(0.73, 0.515, 0.89, 0.535), '#6a3e1c', bevel=0.004, shadow=0, outline=0.4)
    # cargo bales
    for x, c in ((0.33, '#d8c08a'), (0.41, '#c8a46a'), (0.60, '#d8c08a'), (0.67, '#bfa070')):
        b = rrect(x - 0.035, 0.555, x + 0.035, 0.61, 0.01)
        cv.shape(b, c, bevel=0.01, shadow=0.2, outline=0.5, ow=0.008)
        cv.over('#6a4a2a', inter(union(line([(x, 0.555), (x, 0.61)], 0.006), line([(x - 0.035, 0.582), (x + 0.035, 0.582)], 0.006)), b) * 0.8)
    # mast, yard and striped square sail
    cv.shape(rect(0.488, 0.10, 0.512, 0.60), '#6a4220', bevel=0.006, shadow=0.2)
    cv.shape(rrect(0.25, 0.135, 0.75, 0.16, 0.01), '#6a4220', bevel=0.006, shadow=0.2)
    sail = poly([(0.27, 0.155), (0.73, 0.155), (0.76, 0.33), (0.73, 0.52), (0.27, 0.52), (0.24, 0.33)])
    k = np.floor((XN - 0.24) / 0.0866).astype(int)
    col = colwhere(k % 2 == 0, '#c8302a', '#f4ecd8')
    col = col * (0.82 + 0.28 * np.clip(1 - np.abs(XN - 0.47) / 0.3, 0, 1))[..., None]
    cv.shape(sail, np.clip(col, 0, 1), bevel=0.04, depth=0.6, gloss=0.2, shadow=0.35, grad=0.1)
    cv.shape(rect(0.488, 0.10, 0.512, 0.155), '#6a4220', bevel=0.006, shadow=0, outline=0.4)
    if WIDE:
        cv.shape(poly([(XMIN, 0.66), (XMIN + 0.12, 0.64), (XMIN + 0.2, 0.66)]), '#3f6a5a', bevel=0.01, shadow=0)
    return fin(cv, 'copper')


def hz_civic_constitutional_monarchy():
    cv = Canvas(7103)
    K.interior(cv, '#081e12', '#2c6a42', 0.5, 0.42)
    # rolled charter lying across
    body = rrect(0.13, 0.52, 0.87, 0.70, 0.02)
    shade = vgrad('#fbf0d0', '#b89c64', 0.52, 0.70)
    cv.shape(body, shade, bevel=0.03, gloss=0.3, shadow=0.45, grad=0)
    for ex in (0.135, 0.865):
        e = ell(ex, 0.61, 0.04, 0.09)
        cv.shape(e, '#e8d4a4', bevel=0.012, shadow=0, outline=0.5)
        cv.over('#8a6a3a', union(ring(ex, 0.61, 0.024, 0.055, 0.007), ring(ex, 0.61, 0.010, 0.025, 0.006)) * 0.7)
    # red ribbon round the middle, tails and the seal
    cv.shape(rect(0.45, 0.515, 0.55, 0.705), '#b8141e', bevel=0.012, gloss=0.4, shadow=0.15)
    cv.shape(lines([[(0.49, 0.70), (0.44, 0.80)], [(0.51, 0.70), (0.56, 0.78)]], 0.035), '#a8121a', bevel=0.01, shadow=0.2)
    cv.shape(ell(0.5, 0.82, 0.07), '#c0242a', bevel=0.025, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(ring(0.5, 0.82, 0.045, 0.045, 0.012), '#8a1218', bevel=0.006, depth=-1, shadow=0, outline=0)
    # crown resting on the scroll
    cv.shape(ell(0.5, 0.40, 0.17, 0.12), '#a01828', bevel=0.04, gloss=0.3, shadow=0.2)
    pts = [(0.29, 0.535), (0.29, 0.40), (0.33, 0.44), (0.38, 0.30), (0.43, 0.42), (0.5, 0.24), (0.57, 0.42), (0.62, 0.30), (0.67, 0.44),
           (0.71, 0.40), (0.71, 0.535)]
    crown = poly(pts)
    cv.shape(crown, '#f2c13a', bevel=0.025, gloss=0.7, shadow=0.5, outline=0.6)
    cv.shape(rrect(0.28, 0.46, 0.72, 0.535, 0.012), '#e0a828', bevel=0.016, gloss=0.6, shadow=0.2, outline=0.5)
    for (x, y) in ((0.38, 0.29), (0.5, 0.23), (0.62, 0.29), (0.29, 0.39), (0.71, 0.39)):
        cv.shape(ell(x, y, 0.024), '#fff6e0', bevel=0.01, gloss=0.8, shadow=0, outline=0.5, ow=0.006)
    for x, c in ((0.36, '#2a5ad8'), (0.5, '#d8202a'), (0.64, '#20a050')):
        cv.shape(ellr(x, 0.4975, 0.026, 0.02), c, bevel=0.01, gloss=0.9, shadow=0, outline=0.5, ow=0.006)
    return fin(cv, 'copper')


def hz_civic_liquid_democracy():
    cv = Canvas(7104)
    K.interior(cv, '#040a18', '#16284a', 0.5, 0.42)
    # forking stream
    trunk = line([(0.5, 0.40), (0.5, 0.56)], 0.10)
    br = union(line([(0.5, 0.54), (0.40, 0.62), (0.30, 0.70), (0.21, 0.80)], 0.055),
               line([(0.5, 0.56), (0.5, 0.70), (0.5, 0.84)], 0.055),
               line([(0.5, 0.54), (0.60, 0.62), (0.70, 0.70), (0.79, 0.80)], 0.055))
    st = union(trunk, br, ell(0.5, 0.57, 0.07, 0.05))
    cv.glow(st, '#1a7aff', 0.04, 0.7)
    cv.shape(st, vgrad('#7fd2ff', '#1e7ae8', 0.4, 0.86), bevel=0.025, gloss=0.8, shadow=0.2, outline=0.5)
    cv.add('#ffffff', inter(line([(0.47, 0.44), (0.47, 0.56), (0.39, 0.63)], 0.012), st) * 0.6)
    for (x, y) in ((0.21, 0.80), (0.5, 0.85), (0.79, 0.80)):
        cv.glow(ell(x, y, 0.04), '#7fe8ff', 0.05, 1.0)
        cv.shape(ell(x, y, 0.038), '#d8fbff', bevel=0.015, gloss=0.9, shadow=0, outline=0.3)
    # ballot slip, its lower edge dissolving into the water
    slip = union(rect(0.29, 0.10, 0.71, 0.38),
                 ell(0.33, 0.38, 0.04, 0.03), ell(0.42, 0.39, 0.05, 0.035), ell(0.58, 0.39, 0.05, 0.035), ell(0.67, 0.38, 0.04, 0.03),
                 ell(0.5, 0.40, 0.07, 0.05))
    slip = rot(slip, 4, 0.5, 0.25)
    cv.shape(slip, vgrad('#f6f8fc', '#5ab4ff', 0.30, 0.44), bevel=0.012, gloss=0.3, shadow=0.4, grad=0)
    for (x, y, r) in ((0.36, 0.45, 0.014), (0.63, 0.46, 0.012), (0.44, 0.47, 0.01)):
        cv.shape(ell(x, y, r), '#7fd2ff', bevel=0.006, gloss=0.8, shadow=0, outline=0.4, ow=0.005)
    cv.shape(rot(sub(rect(0.36, 0.15, 0.48, 0.27), rect(0.375, 0.165, 0.465, 0.255)), 4, 0.5, 0.25), '#3a4a6a', bevel=0, shadow=0, outline=0)
    tick = rot(line([(0.37, 0.21), (0.42, 0.26), (0.56, 0.12)], 0.035), 4, 0.5, 0.25)
    cv.shape(tick, '#1a3a9a', bevel=0.008, shadow=0, outline=0.3, ow=0.005)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ RULE
def hz_civic_satrapies():
    cv = Canvas(7105)
    cv.fill(vgrad('#0e2266', '#3a68c0', 0.0, 0.62))
    K.hills(cv, 0.60, '#b0915a', 0.02)
    K.land(cv, '#d8b878', 0.64, haze_col='#e8d6a8', haze=0.5)
    road = poly([(0.497, 0.64), (0.503, 0.64), (0.72, 1.02), (0.28, 1.02)])
    cv.shape(road, vgrad('#e8dcc0', '#f8f0dc', 0.64, 1.0), bevel=0, shadow=0, outline=0.35, grad=0)
    cv.over('#b89a68', lines([[(0.5, 0.68), (0.5, 0.72)], [(0.5, 0.76), (0.5, 0.82)], [(0.5, 0.87), (0.5, 0.95)]], 0.008) * 0.8)
    # the King's Eye
    cy = 0.32
    cv.add('#ffcf5a', rmask(0.5, cy, 0.42) ** 2 * 0.45)
    def almond(h, w):
        d = (w * w / 4 - (h / 2) ** 2) / h
        R = h / 2 + d
        return inter(ell(0.5, cy + d, R), ell(0.5, cy - d, R))
    outer = union(almond(0.30, 0.74), line([(0.14, cy), (0.10, cy + 0.03)], 0.03), line([(0.86, cy), (0.91, cy + 0.07)], 0.03))
    cv.shape(outer, '#f2c040', bevel=0.02, gloss=0.7, shadow=0.45, outline=0.6)
    white = almond(0.21, 0.62)
    cv.shape(white, '#f6eedc', bevel=0.02, gloss=0.2, shadow=0, outline=0.4)
    iris = inter(ell(0.5, cy, 0.105), white)
    cv.shape(iris, rgrad(0.47, cy - 0.03, 0.12, '#4a88e8', '#123a90'), bevel=0.02, gloss=0.3, shadow=0, outline=0.4)
    cv.shape(inter(ell(0.5, cy, 0.045), white), '#05070e', bevel=0, shadow=0, outline=0)
    cv.add('#ffffff', ell(0.475, cy - 0.03, 0.018, soft=1.0) * 0.9)
    cv.shape(arc(0.5, cy + 0.12, 0.36, 0.26, 205, 335, 0.03), '#f2c040', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.5)
    if WIDE:
        K.hills(cv, 0.63, '#c8a870', 0.015)
    return fin(cv, 'copper')


def hz_civic_subsidiarity():
    cv = Canvas(7106)
    cv.fill(vgrad('#5f7a98', '#c4d0dc', 0.0, 0.86))
    # the large plain ministry, in shadow
    mb = rect(0.10, 0.10, 0.90, 0.88)
    cv.shape(mb, '#7a8492', bevel=0.012, gloss=0.1, shadow=0.3)
    cv.shape(rect(0.08, 0.10, 0.92, 0.135), '#8a94a2', bevel=0.008, shadow=0.2)
    wm = Z()
    for r in range(8):
        for c in range(9):
            x = 0.135 + c * 0.085
            y = 0.17 + r * 0.085
            wm = union(wm, rect(x, y, x + 0.04, y + 0.045, soft=0.5))
    cv.over('#3a4252', wm * mb * 0.9)
    cv.mul(mb * hgrad('#000000', '#ffffff', 0.1, 0.9)[..., 0], 0.25)
    # small bright town hall in front
    cv.add('#ffcf70', rmask(0.5, 0.62, 0.45) ** 2 * 0.35)
    cv.shape(rect(0.28, 0.54, 0.72, 0.88), '#f4c64e', bevel=0.014, gloss=0.3, shadow=0.55)
    cv.shape(poly([(0.25, 0.555), (0.5, 0.42), (0.75, 0.555)]), '#c8402c', bevel=0.014, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.42, 0.26, 0.58, 0.50), '#f8d060', bevel=0.012, gloss=0.3, shadow=0.35)
    cv.shape(poly([(0.40, 0.27), (0.5, 0.13), (0.60, 0.27)]), '#c8402c', bevel=0.012, gloss=0.3, shadow=0.2)
    cv.shape(ell(0.5, 0.355, 0.05), '#fbf6ea', bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    cv.over('#2a2420', lines([[(0.5, 0.355), (0.5, 0.322)], [(0.5, 0.355), (0.526, 0.365)]], 0.008))
    for x in (0.34, 0.66):
        cv.shape(rrect(x - 0.03, 0.61, x + 0.03, 0.70, 0.02), '#ffe9a0', bevel=0.006, shadow=0, outline=0.55, gloss=0.4)
    door = union(rect(0.45, 0.72, 0.55, 0.88), ell(0.5, 0.72, 0.05))
    cv.shape(door, '#ffe6a0', bevel=0, shadow=0, outline=0.6)
    cv.add('#fff4c8', door * 0.6)
    cv.shape(poly([(0.55, 0.70), (0.585, 0.73), (0.585, 0.90), (0.55, 0.88)]), '#7a3a1c', bevel=0.004, shadow=0, outline=0.5)
    cv.over('#5a4a3e', band(0.88, 1.01))
    cv.over('#f8e0a0', poly([(0.45, 0.88), (0.55, 0.88), (0.62, 1.0), (0.38, 1.0)]) * 0.55)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ POWER
def hz_civic_council_of_elders():
    cv = Canvas(7107)
    K.interior(cv, '#120804', '#36200f', 0.5, 0.45)
    cv.add('#ff6a14', rmask(0.5, 1.08, 0.75) ** 1.6 * 0.85)
    for i in range(14):
        x, y = 0.12 + 0.76 * cv.rng.random(), 0.45 + 0.45 * cv.rng.random()
        cv.add('#ffb050', ell(x, y, 0.006, soft=1.0) * 0.8)
    SK = '#9a6640'
    # forearm and the back of the hand, left of the staff
    cv.shape(line([(0.08, 1.04), (0.36, 0.72)], 0.17), '#8a5a36', bevel=0.04, gloss=0.15, shadow=0.35)
    cv.shape(ell(0.42, 0.63, 0.10, 0.10), SK, bevel=0.04, gloss=0.15, shadow=0.2)
    # the staff, carved with rings
    st = rect(0.485, 0.24, 0.555, 0.97)
    cv.shape(st, hgrad('#b07a40', '#6a4220', 0.485, 0.555), bevel=0.014, gloss=0.35, shadow=0.45, grad=0)
    for y in (0.32, 0.37, 0.42, 0.84, 0.89):
        r = rect(0.478, y - 0.012, 0.562, y + 0.012)
        cv.shape(r, '#7a4a22', bevel=0.008, gloss=0.4, shadow=0, outline=0.45, ow=0.006)
    # feathers at the tip
    fm = Z()
    for a in (-38, -18, 0, 18, 38):
        t = math.radians(a)
        cx, cy = 0.52 + 0.10 * math.sin(t), 0.24 - 0.10 * math.cos(t)
        fm = union(fm, ellr(cx, cy, 0.03, 0.10, -a))
    cv.shape(fm, '#f6f2e8', bevel=0.018, gloss=0.3, shadow=0.35, outline=0.55)
    for a in (-38, -18, 0, 18, 38):
        t = math.radians(a)
        cv.over('#9a9488', line([(0.52, 0.24), (0.52 + 0.17 * math.sin(t), 0.24 - 0.17 * math.cos(t))], 0.006) * fm * 0.8)
    cv.shape(rect(0.475, 0.225, 0.565, 0.27), '#b8282a', bevel=0.008, shadow=0, outline=0.5)
    # fingers wrapped round the front of the staff, thumb over them
    for i, y in enumerate((0.555, 0.61, 0.665, 0.715)):
        f = finger((0.44, y), (0.585 - 0.008 * i, y + 0.005), 0.056 - 0.004 * i)
        cv.shape(f, SK, bevel=0.022, gloss=0.2, shadow=0.3, outline=0.6)
        cv.over('#4a2a14', arc(0.535, y, 0.012, 0.02, -60, 60, 0.005) * 0.8)
    cv.shape(line([(0.38, 0.58), (0.47, 0.525), (0.555, 0.515)], 0.05), '#a46e46', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.6)
    cv.over('#4a2a14', lines([[(0.30, 0.74), (0.36, 0.71)], [(0.29, 0.79), (0.34, 0.77)], [(0.38, 0.66), (0.42, 0.68)]], 0.006) * 0.6)
    return fin(cv, 'copper')


def hz_civic_mandate_of_heaven():
    cv = Canvas(7108)
    K.interior(cv, '#2e0406', '#861818', 0.5, 0.30)
    K.rays(cv, 0.5, -0.05, col='#ffcf6a', n=9, strength=0.18, length=1.0)
    beam = np.clip(1 - np.abs(XN - 0.5) / (0.055 + 0.03 * YN), 0, 1) ** 1.2
    cv.add('#ffd76a', beam * 0.9)
    cx, cy = 0.5, 0.59
    disc = sub(ell(cx, cy, 0.31), ell(cx, cy, 0.09))
    n = noise(cv.rng, 7, 4)
    jade = np.clip(C('#7cc496') * (0.82 + 0.4 * n[..., None]), 0, 1)
    cv.shape(disc, jade, bevel=0.035, gloss=0.55, shadow=0.55, outline=0.6)
    # carved grain pattern
    dots = Z()
    for rr, k in ((0.15, 12), (0.20, 16), (0.25, 20)):
        for i in range(k):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / k
            dots = union(dots, ell(cx + rr * math.cos(a), cy + rr * math.sin(a), 0.011, soft=0.8))
    cv.mul(dots * disc, 0.28)
    cv.add('#d8ffe0', dots * disc * 0.15)
    cv.shape(ring(cx, cy, 0.29, 0.29, 0.008), '#4a8a62', bevel=0, shadow=0, outline=0)
    cv.shape(ring(cx, cy, 0.11, 0.11, 0.008), '#4a8a62', bevel=0, shadow=0, outline=0)
    # light falling on the rim and pouring through the hole
    cv.add('#ffe08a', disc * beam * np.clip((cy - YN) / 0.3, 0, 1)[...] * 0.5)
    hole = ell(cx, cy, 0.09)
    cv.add('#fff2b0', hole * np.clip(beam * 1.3, 0, 1))
    cv.glow(ell(cx, cy, 0.05), '#fff0a0', 0.05, 0.8)
    return fin(cv, 'copper')


def hz_civic_rule_of_law():
    cv = Canvas(7109)
    K.interior(cv, '#34363a', '#80827f', 0.5, 0.38)
    jm = lines([[(XMIN, y), (XMAX, y)] for y in (0.30, 0.55, 0.80)], 0.005)
    cv.mul(jm, 0.25)
    sheet = rrect(0.09, 0.11, 0.91, 0.63, 0.012)
    cv.shape(sheet, '#f0e2bc', bevel=0.012, gloss=0.15, shadow=0.5)
    tex(cv, sheet, 9, 0.15)
    scribble_rows(cv, rect(0.13, 0.14, 0.87, 0.55), 0.13, 0.86, 0.16, 0.53, 0.034, 0.008, '#5a3e22', 0.75, 0.003, (0.03, 0.09))
    cv.shape(rect(0.09, 0.575, 0.91, 0.63), '#e0cfa2', bevel=0.008, gloss=0.2, shadow=0.15, outline=0.45)
    xs = (0.18, 0.34, 0.50, 0.66, 0.82)
    cols = ('#c42a26', '#2f8a3e', '#c42a26', '#2f8a3e', '#c42a26')
    rib = ('#e0c050', '#c42a26', '#2f8a3e', '#c42a26', '#e0c050')
    for x, c, rc in zip(xs, cols, rib):
        cv.shape(lines([[(x - 0.012, 0.60), (x - 0.02, 0.73)], [(x + 0.012, 0.60), (x + 0.02, 0.73)]], 0.014), rc, bevel=0.004, shadow=0.2, outline=0.5, ow=0.006)
    for x, c in zip(xs, cols):
        cv.shape(ell(x, 0.775, 0.072, 0.075), c, bevel=0.026, gloss=0.5, shadow=0.45, outline=0.65)
        cv.shape(ring(x, 0.775, 0.045, 0.045, 0.01), darken(c, 0.35), bevel=0.005, depth=-1, shadow=0, outline=0)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ MILITARY
def hz_civic_warrior_caste():
    cv = Canvas(7110)
    K.interior(cv, '#0e0a08', '#3a2a1a', 0.5, 0.46)
    # horsehair crest (crescent)
    crest = inter(sub(ell(0.55, 0.50, 0.36, 0.40), ell(0.55, 0.53, 0.25, 0.26)), band(-1, 0.52))
    crest = inter(crest, rect(0.16, 0.0, 0.93, 1.0))
    ang = np.arctan2(YN - 0.50, XN - 0.55)
    hair = (np.sin(ang * 70 + noise(cv.rng, 20, 2) * 6) * 0.5 + 0.5)
    cv.shape(crest, '#cc2018', bevel=0.03, gloss=0.25, shadow=0.45, outline=0.6)
    cv.mul(crest * hair, 0.28)
    cv.add('#ff8a6a', crest * np.clip(-ang / math.pi - 0.55, 0, 1) * hair * 0.25)
    # bronze helmet, facing left, cheek guard and flared neck guard
    bowl = union(ell(0.55, 0.53, 0.25, 0.25),
                 poly([(0.30, 0.50), (0.29, 0.80), (0.40, 0.88), (0.50, 0.80), (0.58, 0.72), (0.70, 0.76), (0.86, 0.84), (0.80, 0.52)]))
    br = rgrad(0.42, 0.40, 0.55, '#f2c070', '#8a5420')
    cv.shape(bowl, br, bevel=0.04, gloss=0.8, shadow=0.55, outline=0.7, grad=0)
    cv.shape(arc(0.55, 0.53, 0.235, 0.235, 200, 340, 0.02), '#a86a2a', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
    eye = poly([(0.28, 0.53), (0.36, 0.50), (0.47, 0.52), (0.44, 0.57), (0.36, 0.58), (0.28, 0.57)])
    gap = poly([(0.29, 0.56), (0.36, 0.57), (0.345, 0.88), (0.29, 0.86)])
    cv.shape(union(eye, gap), '#0c0806', bevel=0.01, depth=-1, shadow=0, outline=0.3, gloss=0)
    cv.shape(poly([(0.355, 0.50), (0.385, 0.50), (0.38, 0.62), (0.36, 0.62)]), '#c88a3a', bevel=0.006, shadow=0, outline=0.5, gloss=0.6)
    cv.over('#6a3a12', arc(0.40, 0.48, 0.10, 0.04, 190, 330, 0.008) * 0.8)
    cv.shape(rect(0.53, 0.25, 0.58, 0.29), '#a86a2a', bevel=0.006, shadow=0, outline=0.5)
    return fin(cv, 'copper')


def cyl_front(cx, cy, rx, ry):
    """y of the front (lower) rim curve of an ellipse at each x."""
    t = np.clip((XN - cx) / rx, -1, 1)
    return cy + ry * np.sqrt(1 - t * t)


def hz_civic_standing_army():
    cv = Canvas(7111)
    K.interior(cv, '#8a7040', '#ead6a2', 0.5, 0.42)
    cx, rx, ry, top, bot = 0.5, 0.31, 0.085, 0.50, 0.80
    inside = np.abs(XN - cx) < rx
    body = union(rect(cx - rx, top, cx + rx, bot), ell(cx, bot, rx, ry))
    shade = 0.55 + 0.65 * np.clip(1 - ((XN - (cx - 0.08)) / rx) ** 2, 0, 1)
    blue = np.clip(C('#2848a8') * shade[..., None], 0, 1)
    cv.shape(body, blue, bevel=0.02, gloss=0.3, shadow=0.5, grad=0)
    fy = lambda y: cyl_front(cx, y, rx, ry)

    def hoop(y0, y1):
        m = ((YN >= fy(y0) - 0.001) & (YN <= fy(y1)) & inside).astype(np.float32)
        return blur(m, 0.002)
    red = np.clip(C('#c8282a') * shade[..., None], 0, 1)
    h1 = union(hoop(top, top + 0.06), sub(ell(cx, top, rx, ry), ell(cx, top, rx - 0.025, ry - 0.016)))
    cv.shape(h1, red, bevel=0.012, gloss=0.5, shadow=0.15, outline=0.5, grad=0)
    cv.shape(hoop(bot - 0.06, bot), red, bevel=0.012, gloss=0.5, shadow=0.15, outline=0.5, grad=0)
    pts = []
    for i in range(10):
        x = cx - rx + 0.03 + i * (2 * rx - 0.06) / 9
        t = max(-1.0, min(1.0, (x - cx) / rx))
        off = ry * math.sqrt(1 - t * t)
        pts.append((x, (top + 0.065 if i % 2 == 0 else bot - 0.065) + off))
    cv.shape(line(pts, 0.016), '#f4f0e6', bevel=0.006, gloss=0.4, shadow=0.25, outline=0.45, ow=0.006)
    cv.shape(ell(cx, top, rx - 0.025, ry - 0.016), '#f2ead6', bevel=0.01, gloss=0.2, shadow=0, outline=0.3)
    # crossed drumsticks
    for (p0, p1) in (((0.20, 0.20), (0.66, 0.52)), ((0.80, 0.20), (0.34, 0.52))):
        cv.shape(line([p0, p1], 0.032), '#e2c48c', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.6)
        cv.shape(ell(p1[0], p1[1], 0.028, 0.024), '#f2dcaa', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    return fin(cv, 'copper')


def bayonet(cv, x, tip, socket, col='#a8b2bc', w=0.024, barrel='#3a302a', dark=0.0):
    cv.shape(rect(x - w * 0.7, socket + 0.06, x + w * 0.7, 1.05), darken(barrel, dark), bevel=0.006, shadow=0.25, outline=0.5)
    cv.shape(rect(x - w * 0.6, socket, x + w * 0.6, socket + 0.07), darken('#8a929a', dark), bevel=0.006, shadow=0.1, outline=0.5)
    cv.shape(poly([(x - w * 0.5, socket + 0.01), (x, tip), (x + w * 0.5, socket + 0.01)]), darken(col, dark), bevel=0.006, gloss=0.7,
             shadow=0.15, outline=0.55, ow=0.008)


def hz_civic_mass_mobilization():
    cv = Canvas(7112)
    cv.fill(vgrad('#7f98c4', '#f8dcaa', 0.0, 0.92))
    cv.add('#fff0c0', rmask(0.5, 0.95, 0.6) ** 2 * 0.6)
    for x, tip, d in ((0.15, 0.46, 0.35), (0.85, 0.46, 0.35), (0.27, 0.40, 0.2), (0.73, 0.40, 0.2)):
        bayonet(cv, x, tip, tip + 0.22, w=0.022, dark=d)
    bayonet(cv, 0.5, 0.28, 0.64, col='#d8e0e8', w=0.03)
    # Phrygian cap hung on the point
    cap = union(ell(0.52, 0.30, 0.15, 0.13),
                poly([(0.36, 0.43), (0.37, 0.30), (0.44, 0.18), (0.58, 0.17), (0.67, 0.30), (0.67, 0.43)]),
                ellr(0.40, 0.18, 0.10, 0.065, 15), ell(0.30, 0.235, 0.055, 0.05))
    cv.shape(cap, '#cc2018', bevel=0.06, depth=1.3, gloss=0.3, shadow=0.5, outline=0.6)
    cv.over('#7a0c0a', union(arc(0.47, 0.24, 0.09, 0.07, 120, 230, 0.012), arc(0.58, 0.33, 0.06, 0.08, 150, 250, 0.01)) * 0.6)
    cv.shape(rrect(0.355, 0.39, 0.675, 0.45, 0.02), '#a8140f', bevel=0.016, gloss=0.3, shadow=0.15, outline=0.6)
    co = (0.60, 0.355)
    cv.shape(ell(co[0], co[1], 0.05), '#f4f2ec', bevel=0.015, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(ell(co[0], co[1], 0.032), '#2a4aa8', bevel=0.01, gloss=0.5, shadow=0, outline=0.4)
    cv.shape(ell(co[0], co[1], 0.013), '#f4f2ec', bevel=0.005, shadow=0, outline=0.3)
    return fin(cv, 'copper')



# ------------------------------------------------------------------ RELIGION
def wheat_ear(cv, p0, p1, col='#f0c040'):
    """Single ear of wheat on a stalk from p0 (bottom) to p1 (tip)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    ang = math.degrees(math.atan2(-dy, dx))          # CCW screen angle of the stalk
    cv.shape(line([p0, (p0[0] + dx * 0.62, p0[1] + dy * 0.62)], 0.018), '#c8962a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, ow=0.007)
    km = Z()
    aw = []
    for i in range(7):
        t = 0.56 + i * 0.062
        bx, by = p0[0] + dx * t, p0[1] + dy * t
        for s in (-1, 1):
            kx, ky = bx + nx * s * 0.024, by + ny * s * 0.024
            km = union(km, ellr(kx, ky, 0.03, 0.017, ang + s * 25))
            aw.append([(kx, ky), (kx + ux * 0.10 + nx * s * 0.035, ky + uy * 0.10 + ny * s * 0.035)])
    tx, ty = p1
    km = union(km, ellr(tx - ux * 0.01, ty - uy * 0.01, 0.028, 0.016, ang))
    cv.over('#e8c060', lines(aw, 0.005) * 0.75)
    cv.shape(km, col, bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55, ow=0.008)


def hz_civic_mystery_cults():
    cv = Canvas(7113)
    K.interior(cv, '#0c0418', '#3a1a5c', 0.5, 0.45)
    K.stars(cv, 22, region=lambda x, y: y < 0.5)
    cv.add('#ff9030', rmask(0.66, 0.22, 0.55) ** 2 * 0.55)
    # torch handle
    cv.shape(line([(0.22, 0.92), (0.61, 0.33)], 0.05), '#6a4222', bevel=0.014, gloss=0.3, shadow=0.45, outline=0.6)
    wheat_ear(cv, (0.80, 0.92), (0.30, 0.20))
    for t in (0.55, 0.75):
        x, y = 0.22 + (0.61 - 0.22) * t, 0.92 + (0.33 - 0.92) * t
        cv.shape(rot(rect(x - 0.035, y - 0.012, x + 0.035, y + 0.012), 56, x, y), '#a07a3a', bevel=0.006, shadow=0, outline=0.5)
    head = rot(rrect(0.585, 0.24, 0.665, 0.34, 0.02), -34, 0.625, 0.29)
    cv.shape(head, '#4a2e18', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.6)
    K.flame(cv, 0.645, 0.27, 0.26)
    return fin(cv, 'copper')


def hz_civic_monastic_orders():
    cv = Canvas(7114)
    cv.fill(vgrad('#9a9890', '#6a6862', 0.0, 1.0))
    n = noise(cv.rng, 12, 3)
    cv.img = np.clip(cv.img * (0.88 + 0.22 * n[..., None]), 0, 1)
    jm = Z()
    for r in range(12):
        y = r * 0.09
        jm = union(jm, line([(XMIN, y), (XMAX, y)], 0.005))
        for k in range(16):
            x = XMIN + k * 0.16 + (0.08 if r % 2 else 0)
            jm = union(jm, line([(x, y), (x, y + 0.09)], 0.005))
    cv.mul(jm, 0.3)
    opening = union(rect(0.20, 0.40, 0.80, 1.02), ell(0.5, 0.40, 0.30, 0.28))
    vous = sub(union(rect(0.14, 0.40, 0.86, 1.02), ell(0.5, 0.40, 0.36, 0.34)), opening)
    cv.shape(inter(vous, band(-1, 0.42)), '#b4b2a8', bevel=0.02, gloss=0.2, shadow=0, outline=0.4)
    for a in range(200, 345, 24):
        t = math.radians(a)
        cv.mul(line([(0.5 + 0.30 * math.cos(t), 0.40 + 0.28 * math.sin(t)), (0.5 + 0.36 * math.cos(t), 0.40 + 0.34 * math.sin(t))], 0.006), 0.35)
    garth = vgrad('#cfe0e4', '#4f7a42', 0.14, 0.60)
    cv.over(garth, opening)
    cv.over('#3f6a36', opening * band(0.56, 1.02))
    cv.mul(opening * vgrad('#000000', '#ffffff', 0.12, 0.5)[..., 0], 0.15)
    cv.shape(sub(rect(0.14, 0.40, 0.86, 1.02), union(rect(0.20, 0.38, 0.80, 1.02))), '#b4b2a8', bevel=0.02, gloss=0.2, shadow=0, outline=0.4)
    # open book
    cv.shape(poly([(0.10, 0.63), (0.50, 0.66), (0.90, 0.63), (0.92, 0.91), (0.50, 0.94), (0.08, 0.91)]), '#7a2a1c', bevel=0.012, shadow=0.5)
    lp = poly([(0.12, 0.61), (0.30, 0.575), (0.49, 0.62), (0.49, 0.90), (0.30, 0.86), (0.12, 0.89)])
    rp = poly([(0.51, 0.62), (0.70, 0.575), (0.88, 0.61), (0.88, 0.89), (0.70, 0.86), (0.51, 0.90)])
    cv.shape(lp, hgrad('#f6ecd0', '#d8c8a0', 0.12, 0.49), bevel=0.012, gloss=0.2, shadow=0.2, outline=0.5, grad=0)
    cv.shape(rp, hgrad('#d8c8a0', '#f6ecd0', 0.51, 0.88), bevel=0.012, gloss=0.2, shadow=0.2, outline=0.5, grad=0)
    scribble_rows(cv, lp * rect(0.32, 0.6, 0.47, 0.72) + lp * rect(0.15, 0.73, 0.47, 0.86), 0.16, 0.46, 0.63, 0.85, 0.032, 0.007, '#4a3a2a', 0.75, 0.002, (0.04, 0.1))
    scribble_rows(cv, rp * rect(0.53, 0.6, 0.86, 0.87), 0.54, 0.85, 0.63, 0.85, 0.032, 0.007, '#4a3a2a', 0.75, 0.002, (0.04, 0.1))
    # illuminated initial: red block, gold frame and knot
    cv.shape(rect(0.16, 0.61, 0.30, 0.74), '#f0c040', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(rect(0.175, 0.625, 0.285, 0.725), '#c42024', bevel=0.006, shadow=0, outline=0.3)
    qf = union(*[ell(0.23 + dx, 0.675 + dy, 0.019) for dx, dy in ((0.024, 0), (-0.024, 0), (0, 0.024), (0, -0.024))])
    cv.shape(qf, '#f6d060', bevel=0.006, gloss=0.7, shadow=0, outline=0.4, ow=0.004)
    cv.shape(ell(0.23, 0.675, 0.011), '#2a6ad0', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    # goose quill across the right page
    vane = ellr(0.73, 0.70, 0.13, 0.03, 40)
    cv.shape(vane, '#fbfaf4', bevel=0.014, gloss=0.4, shadow=0.45, outline=0.6)
    cv.over('#9a9488', line([(0.62, 0.80), (0.83, 0.61)], 0.005) * 0.8)
    cv.shape(line([(0.56, 0.86), (0.63, 0.795)], 0.01), '#d8c8a0', bevel=0.003, shadow=0.2, outline=0.5, ow=0.005)
    return fin(cv, 'copper')


def hz_civic_religious_toleration():
    cv = Canvas(7115)
    K.interior(cv, '#120a04', '#4a2e16', 0.5, 0.35)
    cv.add('#ffb050', rmask(0.5, 0.28, 0.6) ** 2 * 0.4)
    B = '#d8a840'
    cv.shape(arc(0.5, 0.56, 0.26, 0.13, 0, 180, 0.034), B, bevel=0.012, gloss=0.7, shadow=0.45, outline=0.6)
    cv.shape(rect(0.483, 0.54, 0.517, 0.86), B, bevel=0.01, gloss=0.7, shadow=0.45, outline=0.6)
    for y, r in ((0.70, 0.035), (0.80, 0.03)):
        cv.shape(ell(0.5, y, r, 0.018), B, bevel=0.01, gloss=0.7, shadow=0.3, outline=0.6)
    cv.shape(poly([(0.44, 0.84), (0.56, 0.84), (0.66, 0.90), (0.34, 0.90)]), B, bevel=0.012, gloss=0.7, shadow=0.5, outline=0.6)
    for x, c in ((0.24, '#d42a24'), (0.5, '#f6f2e6'), (0.76, '#2a5ae0')):
        cv.shape(rrect(x - 0.06, 0.53, x + 0.06, 0.575, 0.01), B, bevel=0.01, gloss=0.7, shadow=0.3, outline=0.6)
        cv.shape(rect(x - 0.042, 0.29, x + 0.042, 0.535), hgrad(lighten(c, 0.25), darken(c, 0.3), x - 0.042, x + 0.042), bevel=0.012, gloss=0.4,
                 shadow=0.35, outline=0.6, grad=0)
        cv.over(lighten(c, 0.4), ell(x, 0.292, 0.042, 0.012) * 0.9)
        cv.over('#1a1a1a', line([(x, 0.295), (x, 0.27)], 0.006))
        K.flame(cv, x, 0.285, 0.13)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ SOCIETY
def hz_civic_citizen_body():
    cv = Canvas(7116)
    cv.fill(rgrad(0.5, 0.42, 0.8, '#d0663a', '#8a341a'))
    n = noise(cv.rng, 8, 3)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * n[..., None]), 0, 1)
    # Greek key frieze along the bottom (black band, red meander)
    cv.over('#1a0e0a', band(0.82, 1.01))
    pts = []
    u, y0, y1 = 0.12, 0.835, 0.905
    x = XMIN - 0.05
    while x < XMAX + 0.1:
        pts += [(x, y1), (x, y0), (x + 0.08, y0), (x + 0.08, 0.885), (x + 0.04, 0.885), (x + 0.04, 0.86)]
        cv.over('#d0663a', line(pts, 0.012, round_caps=False))
        pts = [(x + 0.04, 0.86), (x + 0.04, 0.885)]
        pts = [(x + 0.04, y1), (x + u, y1)]
        cv.over('#d0663a', line(pts, 0.012, round_caps=False))
        pts = []
        x += u
    # bronze urn
    U_ = rgrad(0.44, 0.56, 0.3, '#f0b060', '#7a4418')
    cv.shape(union(ring(0.28, 0.58, 0.05, 0.06, 0.022), ring(0.72, 0.58, 0.05, 0.06, 0.022)), '#a86a2a', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    urn = union(ell(0.5, 0.63, 0.21, 0.16), poly([(0.40, 0.42), (0.60, 0.42), (0.58, 0.50), (0.66, 0.53), (0.34, 0.53), (0.42, 0.50)]),
                poly([(0.42, 0.76), (0.58, 0.76), (0.62, 0.81), (0.38, 0.81)]))
    cv.shape(urn, U_, bevel=0.035, gloss=0.8, shadow=0.55, outline=0.7, grad=0)
    cv.shape(ell(0.5, 0.42, 0.115, 0.035), '#c88a40', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    cv.shape(ell(0.5, 0.42, 0.08, 0.02), '#1a0c06', bevel=0, shadow=0, outline=0)
    cv.over('#5a2a10', arc(0.5, 0.60, 0.20, 0.06, 20, 160, 0.008) * 0.7)
    # hand from the top right letting a pebble fall
    SK = '#e6aa7c'
    cv.shape(line([(1.02, 0.04), (0.74, 0.17)], 0.14), '#d89a6a', bevel=0.035, gloss=0.2, shadow=0.4)
    cv.shape(ellr(0.64, 0.20, 0.09, 0.065, 25), SK, bevel=0.03, gloss=0.2, shadow=0.35)
    for (a, b, w) in (((0.60, 0.16), (0.49, 0.17), 0.04), ((0.58, 0.20), (0.48, 0.235), 0.04), ((0.60, 0.24), (0.53, 0.29), 0.038),
                      ((0.64, 0.26), (0.60, 0.315), 0.034)):
        cv.shape(line([a, b], w), SK, bevel=0.016, gloss=0.2, shadow=0.3, outline=0.6)
    cv.shape(ell(0.47, 0.33, 0.034, 0.028), '#f8f6f0', bevel=0.014, gloss=0.6, shadow=0.4, outline=0.65)
    return fin(cv, 'copper')


def heater(x0, x1, y0, ymid, ytip):
    cx = (x0 + x1) / 2
    pts = [(x0, y0), (x1, y0), (x1, ymid)]
    for i in range(1, 13):
        t = i / 12.0
        pts.append((x1 + (cx - x1) * t ** 1.4, ymid + (ytip - ymid) * math.sin(t * math.pi / 2)))
    pts += [(cx, ytip)]
    for i in range(12, 0, -1):
        t = i / 12.0
        pts.append((x0 + (cx - x0) * t ** 1.4, ymid + (ytip - ymid) * math.sin(t * math.pi / 2)))
    pts.append((x0, ymid))
    return poly(pts)


def hz_civic_estates():
    cv = Canvas(7117)
    K.interior(cv, '#14141c', '#46465a', 0.5, 0.42)
    outer = heater(0.17, 0.83, 0.10, 0.50, 0.91)
    cv.shape(outer, '#f0c040', bevel=0.03, gloss=0.7, shadow=0.55, outline=0.7)
    inner = heater(0.21, 0.79, 0.135, 0.50, 0.855)
    top = YN < 0.49
    col = np.where((top & (XN < 0.5))[..., None], C('#6a2a90'), np.where(top[..., None], C('#c8242a'), C('#2a8a3a')))
    cv.shape(inner, col.astype(np.float32), bevel=0.012, gloss=0.25, shadow=0, outline=0.4, grad=0.1)
    cv.shape(inter(union(rect(0.488, 0.12, 0.512, 0.50), rect(0.18, 0.478, 0.82, 0.502)), outer), '#f0c040', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    # mitre
    mi = poly([(0.27, 0.43), (0.27, 0.30), (0.34, 0.18), (0.355, 0.22), (0.36, 0.18), (0.43, 0.30), (0.43, 0.43)])
    cv.shape(mi, '#f8f6ee', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(inter(union(rect(0.343, 0.18, 0.367, 0.43), rect(0.27, 0.38, 0.43, 0.405)), mi), '#f0c040', bevel=0.004, shadow=0, outline=0.3)
    # upright sword
    cv.shape(poly([(0.635, 0.36), (0.635, 0.20), (0.65, 0.165), (0.665, 0.20), (0.665, 0.36)]), '#e8eef4', bevel=0.008, gloss=0.8, shadow=0.35, outline=0.6)
    cv.shape(rrect(0.585, 0.355, 0.715, 0.38, 0.01), '#f0c040', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(rect(0.64, 0.38, 0.66, 0.43), '#5a3a1c', bevel=0.004, shadow=0.2, outline=0.6)
    cv.shape(ell(0.65, 0.44, 0.017), '#f0c040', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
    # plough
    PL = '#8a5428'
    # wheeled plough: wheel in front (left), beam, mouldboard and share below, two handles rising right
    cv.shape(line([(0.66, 0.66), (0.76, 0.555)], 0.026), PL, bevel=0.008, gloss=0.3, shadow=0.4, outline=0.7)
    cv.shape(poly([(0.42, 0.655), (0.60, 0.655), (0.66, 0.70), (0.58, 0.745), (0.36, 0.745)]), '#d0d4d8', bevel=0.012, gloss=0.8, shadow=0.4, outline=0.7)
    cv.shape(union(line([(0.30, 0.625), (0.68, 0.645)], 0.036), line([(0.60, 0.65), (0.71, 0.55)], 0.03)), PL, bevel=0.012, gloss=0.35,
             shadow=0.4, outline=0.7)
    cv.shape(ring(0.31, 0.66, 0.06, 0.06, 0.022), PL, bevel=0.008, gloss=0.35, shadow=0.4, outline=0.7)
    cv.shape(union(line([(0.25, 0.66), (0.37, 0.66)], 0.012), line([(0.31, 0.60), (0.31, 0.72)], 0.012), ell(0.31, 0.66, 0.016)), PL, bevel=0.004,
             shadow=0, outline=0.6, ow=0.006)
    return fin(cv, 'copper')


def hz_civic_open_society():
    cv = Canvas(7118)
    cv.fill(vgrad('#3c4554', '#262c36', 0.0, 1.0))
    n = noise(cv.rng, 10, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * n[..., None]), 0, 1)
    jm = Z()
    for r in range(13):
        y = r * 0.075
        jm = union(jm, line([(XMIN, y), (XMAX, y)], 0.006))
        for k in range(20):
            x = XMIN + k * 0.13 + (0.065 if r % 2 else 0)
            jm = union(jm, line([(x, y), (x, y + 0.075)], 0.006))
    cv.mul(jm, 0.4)
    cv.over('#1c2028', band(0.86, 1.01))
    door = rect(0.35, 0.18, 0.63, 0.86)
    view = vgrad('#6ab4ec', '#eaf6fc', 0.18, 0.58)
    cv.over(view, door)
    cv.over(vgrad('#8ac06a', '#4a8a3a', 0.58, 0.86), door * band(0.58, 1))
    road = poly([(0.488, 0.58), (0.502, 0.58), (0.60, 0.86), (0.40, 0.86)])
    cv.over('#f2e4b8', road)
    cv.add('#fff4c8', rmask(0.49, 0.58, 0.18) ** 2 * door * 0.8)
    cv.add('#ffe8a8', poly([(0.35, 0.86), (0.63, 0.86), (0.82, 1.02), (0.16, 1.02)]) * 0.45)
    cv.add('#ffe8a8', blur(door, 0.03) * (1 - door) * 0.5)
    cv.shape(sub(rect(0.33, 0.16, 0.65, 0.86), door), '#58606e', bevel=0.012, gloss=0.3, shadow=0, outline=0.6)
    leaf = poly([(0.65, 0.17), (0.82, 0.10), (0.82, 0.95), (0.65, 0.86)])
    cv.shape(leaf, hgrad('#4a3020', '#6a4630', 0.65, 0.82), bevel=0.012, gloss=0.2, shadow=0.4, outline=0.65, grad=0)
    cv.mul(lines([[(0.70, 0.16), (0.70, 0.88)], [(0.76, 0.13), (0.76, 0.91)]], 0.005) * leaf, 0.4)
    cv.shape(inter(lines([[(0.65, 0.30), (0.82, 0.26)], [(0.65, 0.72), (0.82, 0.76)]], 0.022), leaf), '#2a2a2e', bevel=0.005, shadow=0, outline=0.3)
    # bird flying out through the doorway
    bx, by, s = 0.47, 0.34, 0.11
    bird = union(line([(bx - s, by - s * 0.45), (bx - s * 0.45, by - s * 0.05), (bx, by + s * 0.12)], 0.022),
                 line([(bx + s, by - s * 0.5), (bx + s * 0.45, by - s * 0.05), (bx, by + s * 0.12)], 0.022),
                 ell(bx, by + s * 0.1, 0.022, 0.03))
    cv.shape(bird, '#1e2430', bevel=0.006, shadow=0, outline=0.2)
    return fin(cv, 'copper')


def hz_civic_network_society():
    cv = Canvas(7119)
    cv.fill(vgrad('#030718', '#0a1838', 0.0, 1.0))
    K.stars(cv, 25)
    gl = ell(0.5, 1.55, 0.95)
    cv.over('#0e2a58', gl)
    cv.add('#3a8aff', np.clip(blur(sub(ell(0.5, 1.55, 0.96), ell(0.5, 1.55, 0.93)), 0.01) * 1.5, 0, 1) * 0.6)
    for k in (-0.5, -0.25, 0.0, 0.25, 0.5):
        cv.add('#2a5aaa', inter(arc(0.5, 1.55, 0.95 * abs(math.sin(k * 2.2)) + 0.001, 0.95, 180, 360, 0.004), gl) * 0.35)
    P = [(0.18, 0.22), (0.45, 0.15), (0.79, 0.21), (0.30, 0.47), (0.64, 0.38), (0.86, 0.55), (0.15, 0.68), (0.47, 0.71), (0.77, 0.80)]
    S = [0.034, 0.026, 0.044, 0.05, 0.03, 0.026, 0.03, 0.038, 0.03]
    L = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 4), (2, 5), (3, 4), (3, 6), (4, 5), (4, 7), (3, 7), (6, 7), (7, 8), (5, 8), (1, 3), (0, 6)]
    lm = lines([[P[a], P[b]] for a, b in L], 0.009)
    cv.glow(lm, '#2ad8ff', 0.015, 0.8)
    cv.over('#8ae8ff', lm)
    for (x, y), r in zip(P, S):
        cv.glow(ell(x, y, r), '#40e0ff', r * 1.2, 1.0)
        cv.shape(ell(x, y, r * 0.75), '#e8fcff', bevel=r * 0.3, gloss=0.9, shadow=0, outline=0.3, ow=0.006)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ JUSTICE
def hz_civic_blood_feud():
    cv = Canvas(7120)
    K.sky(cv, 'storm', ground='#6a4a2e', horizon=0.66, clouds=0.45, haze=0.3)
    cracks = lines([[(0.10, 0.86), (0.22, 0.88), (0.30, 0.94)], [(0.70, 0.90), (0.80, 0.86), (0.92, 0.88)], [(0.55, 0.82), (0.62, 0.84)]], 0.006)
    cv.mul(cracks, 0.4)
    # shadow of the dagger on the earth
    cv.mul(blur(poly([(0.46, 0.83), (0.54, 0.83), (0.90, 0.74), (0.88, 0.71)]), 0.01), 0.35)
    cv.shape(ell(0.5, 0.83, 0.09, 0.022), '#4a3220', bevel=0.006, shadow=0, outline=0.3)
    cv.shape(ell(0.5, 0.83, 0.045, 0.01), '#1a120a', bevel=0, shadow=0, outline=0)
    BR = '#c8903e'
    blade = poly([(0.44, 0.44), (0.56, 0.44), (0.53, 0.83), (0.47, 0.83)])
    cv.shape(blade, hgrad('#f4cc84', '#8a5a22', 0.44, 0.56), bevel=0.016, gloss=0.7, shadow=0.4, outline=0.7, grad=0)
    cv.over('#7a4a18', line([(0.5, 0.45), (0.5, 0.82)], 0.008) * 0.8)
    cv.shape(rect(0.465, 0.17, 0.535, 0.42), '#5a3a1e', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.65)
    cv.shape(rrect(0.31, 0.40, 0.69, 0.465, 0.03), BR, bevel=0.018, gloss=0.7, shadow=0.45, outline=0.7)
    cv.shape(ell(0.5, 0.145, 0.08, 0.055), BR, bevel=0.022, gloss=0.8, shadow=0.35, outline=0.7)
    # blood-red cord wound round the hilt, knotted, trailing on the ground
    RD = '#c8141c'
    for y in (0.215, 0.265, 0.315, 0.365):
        cv.shape(line([(0.455, y + 0.016), (0.545, y - 0.016)], 0.028), RD, bevel=0.009, gloss=0.4, shadow=0.15, outline=0.65, ow=0.007)
    trail = line([(0.55, 0.29), (0.63, 0.36), (0.68, 0.50), (0.70, 0.64), (0.73, 0.78), (0.81, 0.85), (0.92, 0.84)], 0.03)
    cv.shape(trail, RD, bevel=0.01, gloss=0.4, shadow=0.4, outline=0.65)
    cv.shape(line([(0.55, 0.29), (0.60, 0.40), (0.61, 0.52)], 0.026), '#a00e16', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.65)
    cv.shape(ell(0.55, 0.29, 0.04, 0.034), RD, bevel=0.012, gloss=0.5, shadow=0.3, outline=0.65)
    return fin(cv, 'copper')


def hz_civic_trial_by_ordeal():
    cv = Canvas(7121)
    K.interior(cv, '#0a1220', '#28384e', 0.48, 0.55)
    jm = lines([[(XMIN, y), (XMAX, y)] for y in (0.22, 0.42)], 0.005)
    cv.mul(jm, 0.25)
    SK = '#d49a6a'
    # forearm and palm-up hand coming from the lower right
    cv.shape(line([(1.04, 0.98), (0.74, 0.79)], 0.17), '#c48a5c', bevel=0.04, gloss=0.2, shadow=0.45)
    cv.shape(ellr(0.585, 0.71, 0.18, 0.085, 6), SK, bevel=0.04, gloss=0.25, shadow=0.4)
    for (a, b, w) in (((0.46, 0.655), (0.22, 0.615), 0.05), ((0.45, 0.69), (0.19, 0.665), 0.052), ((0.45, 0.725), (0.20, 0.715), 0.05),
                      ((0.47, 0.76), (0.27, 0.765), 0.045)):
        cv.shape(line([a, b], w), SK, bevel=0.018, gloss=0.25, shadow=0.3, outline=0.6)
    cv.shape(line([(0.64, 0.66), (0.55, 0.585), (0.50, 0.575)], 0.055), '#c88e60', bevel=0.02, gloss=0.25, shadow=0.3, outline=0.6)
    # red-hot bar
    bar = rot(rrect(0.24, 0.545, 0.72, 0.625, 0.03), 3, 0.48, 0.585)
    cv.glow(bar, '#ff6a10', 0.08, 1.0)
    cv.add('#ff8a30', rmask(0.48, 0.60, 0.45) ** 2 * 0.5)
    cv.shape(bar, vgrad('#fff8d8', '#ff7a18', 0.55, 0.63), bevel=0.02, gloss=0.6, shadow=0.2, outline=0.35, grad=0)
    cv.add('#ffffff', rot(rrect(0.30, 0.565, 0.66, 0.585, 0.01), 3, 0.48, 0.585) * 0.6)
    # thin smoke
    for (x0, dx) in ((0.36, -0.06), (0.52, 0.03), (0.64, 0.07)):
        pts = [(x0 + dx * t + 0.025 * math.sin(t * 7), 0.53 - 0.36 * t) for t in np.linspace(0, 1, 14)]
        cv.over('#a8b0bc', blur(line(pts, 0.016), 0.008) * 0.45)
    return fin(cv, 'copper')


def hz_civic_written_codes():
    cv = Canvas(7122)
    K.interior(cv, '#a07840', '#f0d49c', 0.5, 0.36)
    cv.over('#b48a50', band(0.87, 1.01) * 0.7)
    cv.shape(rrect(0.24, 0.83, 0.76, 0.91, 0.01), '#5a5450', bevel=0.012, gloss=0.3, shadow=0.5)
    st = union(rect(0.31, 0.25, 0.69, 0.85), ell(0.5, 0.25, 0.19, 0.14))
    cv.shape(st, hgrad('#2a2a30', '#0c0c10', 0.31, 0.69), bevel=0.03, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    inner = union(rect(0.345, 0.27, 0.655, 0.82), ell(0.5, 0.27, 0.155, 0.11))
    out = Z()
    y = 0.19
    while y < 0.81:
        x = 0.35 + 0.01 * cv.rng.random()
        while x < 0.65:
            L = 0.008 + 0.014 * cv.rng.random()
            out = union(out, poly([(x, y - 0.007), (x + L, y), (x, y + 0.007)], 0.5))
            x += L + 0.006 + 0.006 * cv.rng.random()
        y += 0.027
    cv.over('#c8c2b0', out * inner * 0.8)
    cv.add('#ffffff', blur(rect(0.345, 0.22, 0.37, 0.80), 0.012) * st * 0.18)
    return fin(cv, 'copper')


def hz_civic_jury_trial():
    cv = Canvas(7123)
    K.interior(cv, '#22301f', '#6a865c', 0.5, 0.30)
    cv.mul(lines([[(x, 0.0), (x, 1.0)] for x in (0.2, 0.4, 0.6, 0.8)], 0.006), 0.2)
    back = [0.21 + i * 0.116 for i in range(6)]
    front = [0.16 + i * 0.136 for i in range(6)]
    WD = '#8a5a2c'
    for x in back:
        cv.shape(union(ell(x, 0.22, 0.042), inter(ell(x, 0.36, 0.06, 0.07), band(0.29, 1))), '#3e4a3c', bevel=0.012, gloss=0.15, shadow=0.3, outline=0.7)
    # back of the front bench: a light wooden band the front-row heads stand out against
    cv.shape(rect(0.05, 0.355, 0.95, 0.47), '#b88a52', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.mul(lines([[(0.05, 0.41), (0.95, 0.41)]], 0.006), 0.3)
    for x in front:
        cv.shape(union(ell(x, 0.47, 0.05), inter(ell(x, 0.625, 0.07, 0.08), band(0.54, 1))), '#161c18', bevel=0.012, gloss=0.15, shadow=0.45, outline=0.7)
    panel = rect(0.05, 0.665, 0.95, 1.0)
    cv.shape(panel, '#6a4220', bevel=0.01, gloss=0.2, shadow=0.4)
    for i in range(9):
        x = 0.11 + i * 0.098
        cv.shape(rrect(x - 0.02, 0.71, x + 0.02, 0.92, 0.01), '#9a6a38', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(rrect(0.05, 0.635, 0.95, 0.69, 0.012), WD, bevel=0.016, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(rect(0.05, 0.915, 0.95, 0.95), WD, bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    return fin(cv, 'copper')


def hz_civic_inquisitorial_courts():
    cv = Canvas(7124)
    K.interior(cv, '#26040a', '#6c1820', 0.42, 0.42)
    pg = rot(rect(0.12, 0.10, 0.76, 0.86), 7, 0.44, 0.48)
    cv.shape(pg, '#f0e4c2', bevel=0.01, gloss=0.1, shadow=0.55, outline=0.5)
    tex(cv, pg, 9, 0.12)
    cx, cy, r = 0.41, 0.41, 0.185
    lens = ell(cx, cy, r)
    small = Z()
    yy = 0.14
    while yy < 0.84:
        x = 0.15
        while x < 0.74:
            L = 0.03 + 0.07 * cv.rng.random()
            n = max(3, int(L / 0.01))
            small = union(small, line([(x + L * i / n, yy + 0.006 * math.sin(i * 2.3 + x * 40)) for i in range(n + 1)], 0.0065, 0.5))
            x += L + 0.02
        yy += 0.03
    small = rot(small, 7, 0.44, 0.48)
    cv.over('#3a2a1e', small * pg * (1 - lens) * 0.75)
    # inside the lens: enlarged, sharp strokes
    big = Z()
    for k, yy in enumerate((0.30, 0.37, 0.44, 0.51)):
        x = 0.23 + 0.03 * (k % 2)
        while x < 0.60:
            L = 0.07 + 0.08 * cv.rng.random()
            n = max(4, int(L / 0.012))
            big = union(big, line([(x + L * i / n, yy + 0.014 * math.sin(i * 1.9 + k)) for i in range(n + 1)], 0.016, 0.5))
            x += L + 0.04
    cv.over('#fbf4e0', lens * 0.6)
    cv.over('#1a120c', rot(big, 7, cx, cy) * lens * 0.95)
    cv.add('#cfe6ff', lens * vgrad('#ffffff', '#000000', cy - r, cy + r)[..., 0] * 0.18)
    cv.add('#ffffff', arc(cx, cy, r * 0.75, r * 0.75, 200, 250, 0.018) * 0.7)
    # handle and the hand in a black sleeve
    cv.shape(line([(cx + r * 0.72, cy + r * 0.72), (0.70, 0.70)], 0.045), '#2a1a12', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(ring(cx, cy, r, r, 0.04), '#e0a83e', bevel=0.016, gloss=0.8, shadow=0.5, outline=0.7)
    cv.shape(line([(1.05, 1.05), (0.82, 0.82)], 0.20), '#141418', bevel=0.03, gloss=0.25, shadow=0.5, outline=0.6)
    cv.shape(rot(rect(0.74, 0.73, 0.86, 0.77), 45, 0.80, 0.75), '#e8e4dc', bevel=0.008, shadow=0, outline=0.5)
    cv.shape(ellr(0.725, 0.725, 0.07, 0.055, 45), '#d8a07a', bevel=0.025, gloss=0.25, shadow=0.35, outline=0.6)
    cv.over('#7a4a30', lines([[(0.685, 0.74), (0.72, 0.705)], [(0.70, 0.755), (0.735, 0.72)], [(0.715, 0.77), (0.75, 0.735)]], 0.006) * 0.7)
    return fin(cv, 'copper')


def hz_civic_penal_colonies():
    cv = Canvas(7125)
    K.sky(cv, 'day', horizon=0.52, clouds=0.3)
    K.sea(cv, '#1f6ab0', 0.52)
    beach = (YN > 0.64 + 0.03 * np.sin(XN * 7.0)).astype(np.float32)
    beach = blur(beach, 0.003)
    cv.over(vgrad('#efdca0', '#d8b874', 0.62, 1.0), beach)
    foam = np.clip(1 - np.abs(YN - (0.64 + 0.03 * np.sin(XN * 7.0))) / 0.008, 0, 1)
    cv.over('#ffffff', foam * 0.8)
    # three-masted ship far out
    sx, sy = 0.72, 0.505
    cv.shape(poly([(sx - 0.075, sy), (sx + 0.08, sy), (sx + 0.06, sy + 0.022), (sx - 0.06, sy + 0.022)]), '#3a2a20', bevel=0, shadow=0, outline=0.3)
    for i, dx in enumerate((-0.045, 0.0, 0.045)):
        h = 0.10 if i == 1 else 0.085
        cv.over('#3a2a20', line([(sx + dx, sy), (sx + dx, sy - h)], 0.005))
        cv.shape(rect(sx + dx - 0.02, sy - h + 0.012, sx + dx + 0.02, sy - 0.015), '#f4f0e4', bevel=0, shadow=0, outline=0.35, ow=0.006)
    # chain from ball to open shackle
    links = []
    for i in range(7):
        x = 0.40 + i * 0.048
        y = 0.80 + 0.015 * math.sin(i * 1.2)
        links.append((x, y, i % 2))
    for x, y, k in links:
        cv.mul(blur(shift(ell(x, y, 0.03, 0.02), 0.01, 0.015), 0.01), 0.3)
    for x, y, k in links:
        if k == 0:
            cv.shape(ring(x, y, 0.028, 0.019, 0.012), '#3a3c42', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=0.006)
        else:
            cv.shape(rrect(x - 0.03, y - 0.008, x + 0.03, y + 0.008, 0.008), '#4a4c52', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=0.006)
    cv.mul(blur(shift(ell(0.28, 0.76, 0.13), 0.04, 0.05), 0.02), 0.45)
    cv.shape(ell(0.28, 0.74, 0.13), rgrad(0.23, 0.69, 0.16, '#6a6e78', '#141518'), bevel=0.05, gloss=0.6, shadow=0, outline=0.7, grad=0)
    cv.shape(ring(0.395, 0.79, 0.025, 0.02, 0.012), '#3a3c42', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=0.006)
    cv.mul(blur(shift(ell(0.78, 0.82, 0.09, 0.06), 0.02, 0.03), 0.015), 0.35)
    cv.shape(arc(0.78, 0.80, 0.085, 0.055, 150, 400, 0.03), '#2e3036', bevel=0.012, gloss=0.6, shadow=0, outline=0.7)
    cv.shape(ell(0.71, 0.775, 0.02), '#4a4c52', bevel=0.008, gloss=0.6, shadow=0, outline=0.6)
    return fin(cv, 'copper')


def hz_civic_penitentiaries():
    cv = Canvas(7126)
    cv.fill(vgrad('#56606e', '#3a424e', 0.0, 1.0))
    for r in range(12):
        y0 = r * 0.085
        off = 0.0 if r % 2 else 0.09
        x = XMIN - off
        while x < XMAX:
            w = 0.18
            c = mix('#6a7482', '#4e5664', cv.rng.random())
            cv.shape(rect(x + 0.006, y0 + 0.006, x + w - 0.006, y0 + 0.085 - 0.006), c, bevel=0.01, gloss=0.15, shadow=0, outline=0.4, grad=0)
            x += w
    cv.over('#202630', band(0.885, 1.01))
    cv.shape(rect(0.22, 0.10, 0.78, 0.89), '#2a2f38', bevel=0.012, shadow=0.5, outline=0.6)
    door = rect(0.25, 0.13, 0.75, 0.885)
    cv.shape(door, hgrad('#6a7684', '#3e4652', 0.25, 0.75), bevel=0.02, gloss=0.4, shadow=0.3, outline=0.6, grad=0)
    for y in (0.46, 0.72):
        cv.shape(rect(0.25, y - 0.025, 0.75, y + 0.025), '#4e5866', bevel=0.01, gloss=0.4, shadow=0.25, outline=0.5)
    rv = Z()
    for y in (0.46, 0.72):
        for i in range(8):
            rv = union(rv, ell(0.28 + i * 0.063, y, 0.011))
    for i in range(10):
        y = 0.16 + i * 0.078
        rv = union(rv, ell(0.275, y, 0.01), ell(0.725, y, 0.01))
    cv.shape(rv, '#8a96a4', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.4, ow=0.005)
    cv.shape(rect(0.37, 0.20, 0.63, 0.36), '#05070a', bevel=0.008, depth=-1, shadow=0, outline=0.5)
    cv.add('#3a5a8a', rect(0.37, 0.20, 0.63, 0.36) * 0.15)
    for x in (0.415, 0.47, 0.53, 0.585):
        cv.shape(rect(x - 0.012, 0.20, x + 0.012, 0.36), '#7a8694', bevel=0.006, gloss=0.7, shadow=0.3, outline=0.5)
    cv.shape(rrect(0.57, 0.53, 0.71, 0.67, 0.015), '#3a424c', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    kh = union(ell(0.64, 0.575, 0.024), poly([(0.628, 0.58), (0.652, 0.58), (0.662, 0.635), (0.618, 0.635)]))
    cv.shape(kh, '#020304', bevel=0, shadow=0, outline=0)
    cv.add('#a8c8ff', door * 0.06)
    line_l = rect(0.25, 0.884, 0.75, 0.895)
    cv.glow(line_l, '#ffcf40', 0.02, 0.9)
    cv.over('#ffe070', line_l)
    return fin(cv, 'copper')


def gate_leaf(x_post, x_far, top_post, top_far, base_post, base_far, n=5):
    segs = []
    for i in range(n + 1):
        t = i / float(n)
        x = x_post + (x_far - x_post) * t
        segs.append([(x, top_post + (top_far - top_post) * t), (x, base_post + (base_far - base_post) * t)])
    segs.append([(x_post, top_post + 0.03), (x_far, top_far + 0.03)])
    segs.append([(x_post, base_post - 0.05), (x_far, base_far - 0.05)])
    segs.append([(x_post, (top_post + base_post) / 2), (x_far, (top_far + base_far) / 2)])
    return segs


def hz_civic_rehabilitative_justice():
    cv = Canvas(7127)
    K.sky(cv, 'dawn', ground='#6aa04a', horizon=0.70, sun=(0.5, 0.50, 0.07, '#fff0b0'), clouds=0.25)
    K.rays(cv, 0.5, 0.50, col='#fff0c0', n=10, strength=0.25)
    cv.over('#e8d090', poly([(0.47, 0.70), (0.53, 0.70), (0.66, 1.02), (0.34, 1.02)]) * 0.6)
    # posts and two open leaves of iron bars
    for x in (0.27, 0.73):
        cv.shape(rect(x - 0.03, 0.22, x + 0.03, 0.86), '#4a4e56', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.65)
        cv.shape(ell(x, 0.21, 0.035), '#4a4e56', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.65)
    L = lines(gate_leaf(0.24, 0.09, 0.27, 0.18, 0.84, 0.93), 0.016)
    R = lines(gate_leaf(0.76, 0.91, 0.27, 0.18, 0.84, 0.93), 0.016)
    for m in (L, R):
        cv.shape(m, '#3a3e46', bevel=0.006, gloss=0.6, shadow=0.4, outline=0.6, ow=0.006)
    tips = Z()
    for i in range(6):
        t = i / 5.0
        for (xp, xf) in ((0.24, 0.09), (0.76, 0.91)):
            x = xp + (xf - xp) * t
            y = 0.27 + (0.18 - 0.27) * t
            tips = union(tips, poly([(x - 0.012, y + 0.005), (x, y - 0.03), (x + 0.012, y + 0.005)]))
    cv.shape(tips, '#3a3e46', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.6, ow=0.005)
    # sapling growing in the gateway
    cv.shape(ell(0.5, 0.86, 0.08, 0.02), '#5a3e24', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(union(line([(0.5, 0.86), (0.505, 0.62), (0.49, 0.42)], 0.022), line([(0.502, 0.64), (0.58, 0.54)], 0.013),
                   line([(0.497, 0.70), (0.42, 0.61)], 0.012)), '#7a5230', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6)
    lv = Z()
    for (x, y, a) in ((0.49, 0.38, 0), (0.44, 0.44, 50), (0.55, 0.45, -45), (0.61, 0.52, -30), (0.39, 0.58, 40), (0.58, 0.60, -60),
                      (0.43, 0.66, 70)):
        lv = union(lv, X.leaf(x, y, 0.11, a - 90))
    cv.shape(lv, '#62c840', bevel=0.014, gloss=0.5, shadow=0.35, outline=0.6)
    return fin(cv, 'copper')


def hz_civic_predictive_policing():
    cv = Canvas(7128)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#0c1a36', '#040814'))
    xs = [0.10, 0.24, 0.35, 0.47, 0.57, 0.72, 0.83, 0.92]
    ys = [0.10, 0.22, 0.33, 0.38, 0.52, 0.63, 0.78, 0.92]
    xs = [0.10, 0.22, 0.36, 0.47, 0.57, 0.71, 0.82, 0.93]
    ys = [0.10, 0.21, 0.31, 0.38, 0.52, 0.64, 0.77, 0.92]
    blocks = Z()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            blocks = union(blocks, rect(xs[i] + 0.012, ys[j] + 0.012, xs[i + 1] - 0.012, ys[j + 1] - 0.012))
    cv.over('#0f2244', blocks * 0.9)
    st = lines([[(x, 0.06), (x, 0.96)] for x in xs] + [[(0.06, y), (0.96, y)] for y in ys] + [[(0.06, 0.94), (0.94, 0.06)]], 0.007)
    cv.glow(st, '#1a6aff', 0.012, 0.6)
    cv.over('#3aa0ff', st * 0.9)
    hot = rect(0.57 + 0.012, 0.38 + 0.012, 0.71 - 0.012, 0.52 - 0.012)
    cv.glow(hot, '#ff2020', 0.05, 1.0)
    cv.shape(hot, '#ff3a2a', bevel=0.012, gloss=0.5, shadow=0, outline=0.3)
    cx, cy, r = 0.64, 0.45, 0.17
    rg = ring(cx, cy, r, r, 0.012)
    ticks = lines([[(cx - r - 0.05, cy), (cx - r + 0.04, cy)], [(cx + r - 0.04, cy), (cx + r + 0.05, cy)],
                   [(cx, cy - r - 0.05), (cx, cy - r + 0.04)], [(cx, cy + r - 0.04), (cx, cy + r + 0.05)]], 0.012)
    cv.glow(union(rg, ticks), '#7fd8ff', 0.015, 0.8)
    cv.over('#b8ecff', union(rg, ticks))
    return fin(cv, 'copper')


def hz_civic_synthetic_jurists():
    cv = Canvas(7129)
    K.interior(cv, '#9aa4ae', '#f4f6f8', 0.5, 0.42)
    STL = hgrad('#e8eef4', '#7a8694', 0.2, 0.8)
    cv.shape(poly([(0.32, 0.88), (0.68, 0.88), (0.60, 0.80), (0.40, 0.80)]), '#7a8694', bevel=0.012, gloss=0.7, shadow=0.45, outline=0.7)
    cv.shape(rect(0.48, 0.28, 0.52, 0.81), STL, bevel=0.01, gloss=0.8, shadow=0.4, outline=0.7, grad=0)
    cv.shape(rrect(0.12, 0.26, 0.88, 0.30, 0.015), '#c4ced8', bevel=0.012, gloss=0.8, shadow=0.45, outline=0.7)
    for px in (0.22, 0.78):
        cv.over('#4a5462', lines([[(px, 0.29), (px - 0.10, 0.58)], [(px, 0.29), (px + 0.10, 0.58)]], 0.008))
        cv.shape(ell(px, 0.285, 0.016), '#c4ced8', bevel=0.006, gloss=0.8, shadow=0, outline=0.6)
        pan = inter(ell(px, 0.575, 0.12, 0.075), band(0.575, 1))
        cv.shape(union(pan, rect(px - 0.12, 0.565, px + 0.12, 0.585)), hgrad('#f0f4f8', '#6a7684', px - 0.12, px + 0.12), bevel=0.016, gloss=0.9,
                 shadow=0.45, outline=0.7, grad=0)
    cv.glow(ell(0.5, 0.28, 0.06), '#2a9aff', 0.07, 1.0)
    cv.shape(ell(0.5, 0.28, 0.058), rgrad(0.485, 0.265, 0.07, '#e8fbff', '#1a7ae0'), bevel=0.02, gloss=0.9, shadow=0, outline=0.6, grad=0)
    return fin(cv, 'copper')


ICONS = {k: v for k, v in list(globals().items()) if k.startswith('hz_civic_') and callable(v)}

if __name__ == '__main__':
    from sheet import run
    run('icons_r7_tv', 'r7_tv', procs=8, cols=10)
