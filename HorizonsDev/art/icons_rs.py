"""Horizons icon batch RS: space-age trade goods (14 resources) and the buildings that make, ship and use them (32).

Resources: medallion = K.interior + K.token + one emblem, fin(cv, 'steel', vig=0.15).
Buildings by place: Earth / Luna / cislunar 'steel', Mars-Venus-Titan-giants 'copper', deep space / Sun 'violet'.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from paint import *
import kit as K
import kit_extra as X

ICONS = {}
ICE = '#d8f2ff'
CHROME = '#e8eef6'
DARKHULL = '#3a4250'


# ============================================================== local helpers
def med(seed, bg, hot, disc, rim):
    """Resource medallion backdrop; draw the emblem afterwards."""
    cv = Canvas(seed)
    K.interior(cv, bg, hot)
    K.token(cv, disc, rim)
    return cv


def glint(cv, x, y, r=0.02, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.14, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.14, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def field(cv, m, col='#b48cff', core='#f4ecff', a=0.85, size=0.014):
    """Glowing line work (field lines, beams, fibres)."""
    cv.glow(m, col, size, 0.9)
    cv.add(core, m * a)


def wisp(cv, pts, w=0.02, col='#ffffff', a=0.55):
    cv.over(col, blur(line(pts, w, soft=2.0), w * 0.6) * a)


def cube(cv, cx, cy, s, col, shadow=0.3, outline=0.5, gloss=0.3):
    """Isometric block; (cx, cy) is the near top corner. Returns (all, top, left, right) masks."""
    top = poly([(cx, cy - s * 0.28), (cx + s * 0.5, cy), (cx, cy + s * 0.28), (cx - s * 0.5, cy)])
    left = poly([(cx - s * 0.5, cy), (cx, cy + s * 0.28), (cx, cy + s * 0.86), (cx - s * 0.5, cy + s * 0.58)])
    right = poly([(cx, cy + s * 0.28), (cx + s * 0.5, cy), (cx + s * 0.5, cy + s * 0.58), (cx, cy + s * 0.86)])
    allm = union(top, left, right)
    cv.shape(allm, col, bevel=0.006, shadow=shadow, outline=outline, gloss=0)
    cv.shape(top, lighten(col, 0.18), bevel=s * 0.06, shadow=0, outline=0.25, ow=0.005, gloss=gloss)
    cv.shape(left, col, bevel=s * 0.06, shadow=0, outline=0.25, ow=0.005, gloss=gloss * 0.5)
    cv.shape(right, darken(col, 0.28), bevel=s * 0.06, shadow=0, outline=0.25, ow=0.005, gloss=gloss * 0.3)
    return allm, top, left, right


def brick(cv, x0, y0, w, h, d, col, gloss=0.6):
    """Box seen from the front-right: front face, top face and right side."""
    front = rect(x0, y0, x0 + w, y0 + h)
    top = poly([(x0, y0), (x0 + d, y0 - d * 0.6), (x0 + w + d, y0 - d * 0.6), (x0 + w, y0)])
    side = poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.6), (x0 + w + d, y0 + h - d * 0.6), (x0 + w, y0 + h)])
    cv.shape(union(front, top, side), col, bevel=0.004, shadow=0.3, outline=0.5, gloss=0)
    cv.shape(front, col, bevel=0.014, shadow=0, outline=0.2, ow=0.005, gloss=gloss)
    cv.shape(top, lighten(col, 0.22), bevel=0.008, shadow=0, outline=0.2, ow=0.005, gloss=gloss)
    cv.shape(side, darken(col, 0.32), bevel=0.008, shadow=0, outline=0.2, ow=0.005, gloss=gloss * 0.4)
    return union(front, top, side)


def diamond(cx, cy, s):
    """Mask of a raindrop-shaped rough diamond (point up)."""
    return poly([(cx, cy - s * 0.62), (cx + s * 0.22, cy - s * 0.18), (cx + s * 0.34, cy + s * 0.12), (cx + s * 0.24, cy + s * 0.34),
                 (cx, cy + s * 0.42), (cx - s * 0.24, cy + s * 0.34), (cx - s * 0.34, cy + s * 0.12), (cx - s * 0.22, cy - s * 0.18)])


def gem(cv, cx, cy, s, col='#dff6ff', hot=None):
    m = diamond(cx, cy, s)
    if hot:
        cv.glow(m, hot, s * 0.25, 0.8)
    cv.shape(m, col, bevel=s * 0.12, depth=1.6, gloss=0.9)
    fm = union(line([(cx, cy - s * 0.62), (cx - s * 0.08, cy + s * 0.08), (cx, cy + s * 0.42)], 0.005),
               line([(cx - s * 0.34, cy + s * 0.12), (cx - s * 0.08, cy + s * 0.08), (cx + s * 0.34, cy + s * 0.12)], 0.005),
               line([(cx + s * 0.22, cy - s * 0.18), (cx + s * 0.1, cy + s * 0.1)], 0.004))
    cv.mul(fm * m, 0.3)
    cv.add('#ffffff', poly([(cx - s * 0.05, cy - s * 0.45), (cx - s * 0.2, cy - s * 0.12), (cx - s * 0.1, cy - s * 0.1)]) * 0.6)
    return m


def lattice(cv, x0, x1, y0, y1, col='#9aa4b0', n=6, w=0.007, vertical=True):
    """Box truss: two rails with zig-zag bracing."""
    m = Z()
    if vertical:
        m = union(line([(x0, y0), (x0, y1)], w * 1.4), line([(x1, y0), (x1, y1)], w * 1.4))
        for i in range(n):
            a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            m = union(m, line([(x0, a), (x1, b)], w), line([(x0, b), (x1, b)], w))
    else:
        m = union(line([(x0, y0), (x1, y0)], w * 1.4), line([(x0, y1), (x1, y1)], w * 1.4))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            m = union(m, line([(a, y0), (b, y1)], w), line([(b, y0), (b, y1)], w))
    cv.shape(m, col, bevel=0.003, shadow=0.25, outline=0.45, ow=0.006)
    return m


# ============================================================== resources
def hz_water_ice():
    cv = med(4101, '#0e1c2a', '#2f5a7a', '#1e4c6e', 'cyan')
    allm, top, left, right = cube(cv, 0.5, 0.40, 0.44, '#bfe6fb', gloss=0.6)
    cv.add('#5fc0ff', blur(allm, 0.04) * allm * 0.25)
    for i in range(16):
        x, y = 0.5 + (cv.rng.random() - 0.5) * 0.36, 0.40 + cv.rng.random() * 0.34
        cv.over('#5a5650', ell(x, y, 0.006 + 0.008 * cv.rng.random()) * allm * 0.75)
    cv.add('#ffffff', line([(0.30, 0.42), (0.49, 0.53)], 0.008) * 0.5)
    for (x, y, d) in ((0.27, 0.36, -1), (0.73, 0.38, 1), (0.30, 0.66, -1)):
        wisp(cv, [(x, y), (x + d * 0.05, y - 0.06), (x + d * 0.02, y - 0.13), (x + d * 0.07, y - 0.18)], 0.018, '#eaf8ff', 0.5)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_water_ice'] = hz_water_ice


def hz_deuterium():
    cv = med(4102, '#160e24', '#4a2f7a', '#3a2468', 'violet')
    body = rrect(0.37, 0.22, 0.63, 0.80, 0.11)
    cv.shape(body, hgrad('#f2f4f8', '#7c8698', 0.37, 0.63), bevel=0.06, depth=1.5, gloss=0.6, grad=0)
    for y in (0.30, 0.71):
        cv.shape(rect(0.37, y, 0.63, y + 0.03) * body, '#5a6274', bevel=0.008, shadow=0, outline=0.3, ow=0.005)
    cv.shape(rect(0.46, 0.17, 0.54, 0.235), '#8a92a4', bevel=0.008, shadow=0.2)
    win = rrect(0.44, 0.36, 0.56, 0.50, 0.03)
    cv.glow(win, '#c9a6ff', 0.04, 0.9)
    cv.shape(win, '#e6d6ff', bevel=0.012, depth=-1.0, gloss=0.8, shadow=0)
    cv.add('#ffffff', ell(0.5, 0.43, 0.025, soft=2.0) * 0.8)
    orb = rot(ring(0.5, 0.605, 0.085, 0.032, 0.007), -18, 0.5, 0.605)
    cv.shape(orb, '#6a3fc0', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    cv.shape(ell(0.478, 0.605, 0.026), '#e8503a', bevel=0.014, gloss=0.8, shadow=0.15)
    cv.shape(ell(0.522, 0.605, 0.026), '#9aa0b0', bevel=0.014, gloss=0.8, shadow=0.15)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_deuterium'] = hz_deuterium


def hz_sintered_regolith():
    cv = med(4103, '#1a1714', '#4a4038', '#4a3c32', 'steel')
    col = '#6a6c76'
    brick(cv, 0.22, 0.57, 0.26, 0.14, 0.06, col, gloss=0.9)
    brick(cv, 0.49, 0.57, 0.26, 0.14, 0.06, col, gloss=0.9)
    seam = union(line([(0.485, 0.575), (0.485, 0.705)], 0.008), line([(0.22, 0.567), (0.75, 0.567)], 0.008))
    brick(cv, 0.34, 0.425, 0.26, 0.14, 0.06, col, gloss=0.9)
    field(cv, seam * (1 - rect(0.34, 0.40, 0.60, 0.562)), '#ff7a1c', '#ffe0a0', 1.0, 0.03)
    for (x, y) in ((0.37, 0.45), (0.25, 0.595), (0.52, 0.595)):
        cv.add('#ffffff', line([(x, y), (x + 0.09, y)], 0.007) * 0.6)
    cv.add('#ff9a4a', blur(seam, 0.04) * 0.4)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_sintered_regolith'] = hz_sintered_regolith


def hz_microgravity_alloys():
    cv = med(4104, '#06080e', '#252c3c', '#0e121c', 'silver')
    K.stars(cv, 30, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.33 ** 2)
    top = poly([(0.33, 0.43), (0.67, 0.43), (0.71, 0.51), (0.29, 0.51)])
    front = poly([(0.29, 0.51), (0.71, 0.51), (0.77, 0.64), (0.23, 0.64)])
    cv.shape(union(top, front), '#c8d0dc', bevel=0.006, shadow=0.35, outline=0.55, gloss=0)
    cv.shape(top, hgrad('#ffffff', '#c6d2e2', 0.3, 0.7), bevel=0.01, shadow=0, outline=0.2, ow=0.005, gloss=0.9, grad=0)
    cv.shape(front, hgrad('#aab6c8', '#eef4fc', 0.23, 0.77), bevel=0.014, shadow=0, outline=0.2, ow=0.005, gloss=0.8, grad=0)
    sheen = Z()
    for k in range(7):
        x = 0.28 + k * 0.075
        sheen = union(sheen, line([(x, 0.64), (x + 0.06, 0.43)], 0.004))
    cv.add('#ffffff', sheen * union(top, front) * 0.35)
    cv.flat(band(0.555, 0.575) * front, '#ffffff', 0.55)
    for (x, y, r) in ((0.27, 0.33, 0.032), (0.70, 0.30, 0.024), (0.64, 0.75, 0.02), (0.37, 0.75, 0.026), (0.52, 0.29, 0.014)):
        cv.shape(ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.4, '#ffffff', '#6a7688'), bevel=r * 0.6, gloss=0.9, shadow=0.2, grad=0)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_microgravity_alloys'] = hz_microgravity_alloys


def hz_zblan_fiber():
    cv = med(4105, '#061614', '#1f4a44', '#0d3436', 'jade')
    cx, cy = 0.47, 0.47
    cv.shape(ell(cx, cy, 0.25), '#5a6a74', bevel=0.03, depth=1.4, gloss=0.5)
    wind = sub(ell(cx, cy, 0.215), ell(cx, cy, 0.085))
    cv.over('#0a3a3a', wind)
    rm = Z()
    for k in range(9):
        rm = union(rm, ring(cx, cy, 0.095 + k * 0.014, 0.095 + k * 0.014, 0.004))
    field(cv, rm * wind, '#3fffd0', '#c8fff0', 0.75, 0.01)
    cv.shape(ell(cx, cy, 0.075), '#8a9aa6', bevel=0.02, gloss=0.6, shadow=0.2)
    for a in (0, 120, 240):
        cv.shape(ell(cx + 0.042 * math.cos(math.radians(a - 90)), cy + 0.042 * math.sin(math.radians(a - 90)), 0.014), '#2a343c', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    tail = line([(cx + 0.205, cy + 0.06), (0.71, 0.60), (0.71, 0.70), (0.65, 0.76)], 0.011)
    field(cv, tail, '#3fffd0', '#e8fff8', 1.0, 0.02)
    cv.glow(ell(0.65, 0.76, 0.03), '#3fffd0', 0.05, 1.0)
    glint(cv, 0.65, 0.76, 0.08, '#e8fff8')
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_zblan_fiber'] = hz_zblan_fiber


def hz_orbital_biologics():
    cv = med(4106, '#1a0810', '#5a2436', '#5a1830', 'silver')
    for i, x in enumerate((0.37, 0.50, 0.63)):
        body = rrect(x - 0.045, 0.42, x + 0.045, 0.76, 0.04)
        cv.shape(body, '#d8eef6', bevel=0.02, gloss=0.7, shadow=0.3)
        cv.over('#bfe8f0', body * band(0.52, 1) * 0.6)
        if i == 1:
            cv.shape(regpoly(x, 0.63, 0.032, 6, 0.3), '#9fd8ff', bevel=0.012, gloss=0.9, shadow=0, outline=0.4, ow=0.005)
        else:
            for (dx, dy, r) in ((-0.012, 0.60, 0.014), (0.014, 0.66, 0.016), (-0.008, 0.70, 0.012)):
                cv.shape(ell(x + dx, dy, r), '#9ae07a', bevel=0.008, gloss=0.7, shadow=0, outline=0.3, ow=0.004)
        cv.add('#ffffff', rect(x - 0.03, 0.46, x - 0.018, 0.70, soft=1.5) * 0.5)
        cv.shape(rrect(x - 0.05, 0.385, x + 0.05, 0.44, 0.01), '#e8eef4', bevel=0.012, gloss=0.6, shadow=0.15)
    cv.shape(union(rect(0.485, 0.205, 0.515, 0.315), rect(0.445, 0.245, 0.555, 0.275)), '#ffffff', bevel=0.008, gloss=0.4, shadow=0.25)
    orb = rot(ring(0.5, 0.26, 0.10, 0.034, 0.008), -16, 0.5, 0.26)
    cv.shape(orb * (1 - rect(0.47, 0.20, 0.53, 0.26)), '#7fd0ff', bevel=0.003, shadow=0, outline=0.35, ow=0.004)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_orbital_biologics'] = hz_orbital_biologics


def hz_lightsail_film():
    cv = med(4107, '#0a0c18', '#2a2f4a', '#0e1a34', 'gold')
    film = poly([(0.29, 0.33), (0.71, 0.33), (0.73, 0.52), (0.77, 0.70), (0.66, 0.74), (0.52, 0.71), (0.38, 0.75), (0.24, 0.71), (0.27, 0.52)], soft=1.0)
    rip = 0.5 + 0.5 * np.sin(XN * 34 + np.sin(YN * 9) * 2.0)
    g = np.clip(C('#ffd862')[None, None, :] * (0.5 + 0.75 * rip[..., None]), 0, 1)
    cv.shape(film, '#e8b84a', bevel=0.006, shadow=0.35, outline=0.5, gloss=0)
    cv.over(g, film * 0.95)
    cv.add('#fff6d0', film * ell(0.40, 0.46, 0.14, 0.2, soft=6.0) * 0.6)
    cv.shape(rrect(0.24, 0.255, 0.76, 0.345, 0.045), hgrad('#9aa6b6', '#5a6474', 0.24, 0.76), bevel=0.04, depth=1.5, gloss=0.7)
    for x in (0.235, 0.765):
        cv.shape(ell(x, 0.30, 0.022, 0.05), '#4a5262', bevel=0.012, gloss=0.5, shadow=0)
    glint(cv, 0.62, 0.44, 0.06, '#fff4c0')
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_lightsail_film'] = hz_lightsail_film


def hz_tholin_polymers():
    cv = med(4108, '#1e0e06', '#6a3a1a', '#6a3410', 'copper')
    jar = rrect(0.33, 0.30, 0.67, 0.78, 0.05)
    cv.shape(jar, '#dfeaea', bevel=0.03, gloss=0.4, shadow=0.35)
    goo = jar * union(band(0.52, 1), ell(0.42, 0.53, 0.07, 0.04), ell(0.58, 0.52, 0.06, 0.035))
    cv.over(vgrad('#a8501c', '#4a1c08', 0.5, 0.78), goo * 0.95)
    for (x, y, r) in ((0.40, 0.60, 0.022), (0.55, 0.64, 0.025), (0.47, 0.70, 0.02), (0.60, 0.72, 0.018), (0.43, 0.75, 0.016)):
        cv.shape(ell(x, y, r, r * 0.8), '#d0742c', bevel=0.01, gloss=0.8, shadow=0.15, outline=0.3, ow=0.004)
    cv.add('#ffffff', rect(0.36, 0.34, 0.385, 0.74, soft=1.5) * 0.45)
    cv.shape(rrect(0.31, 0.25, 0.69, 0.32, 0.015), '#7a8088', bevel=0.016, gloss=0.6, shadow=0.2)
    cv.shape(rect(0.33, 0.275, 0.67, 0.285), '#4a5058', bevel=0, shadow=0, outline=0)
    for (x, y, r) in ((0.27, 0.80, 0.022), (0.73, 0.79, 0.018)):
        cv.shape(ell(x, y, r, r * 0.8), '#c0602a', bevel=0.01, gloss=0.8, shadow=0.2)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_tholin_polymers'] = hz_tholin_polymers


def hz_deep_diamond():
    cv = med(4109, '#08102a', '#26408a', '#1d3a8a', 'gold')
    disc = ell(0.5, 0.5, 0.40)
    n = noise(cv.rng, 4, 3)
    bands = 0.5 + 0.5 * np.sin(YN * 40 + n * 6.0)
    cv.over('#6f9cf0', disc * bands * 0.35)
    cv.mul(disc * (1 - bands) * 0.3, 1.0)
    gem(cv, 0.33, 0.62, 0.20, '#d8ecff', '#ff8a4a')
    gem(cv, 0.68, 0.60, 0.18, '#d8ecff', '#ff8a4a')
    gem(cv, 0.50, 0.50, 0.36, '#eef8ff', '#ffa060')
    glint(cv, 0.44, 0.33, 0.05)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_deep_diamond'] = hz_deep_diamond


def hz_cryogenic_nitrogen():
    cv = med(4110, '#0c1824', '#3a6080', '#5a8cb4', 'silver')
    cv.shape(ell(0.5, 0.74, 0.27, 0.06), '#e6f6ff', bevel=0.02, gloss=0.6, shadow=0.2)
    body = union(rrect(0.36, 0.40, 0.64, 0.76, 0.06), rect(0.44, 0.28, 0.56, 0.42))
    cv.shape(body, hgrad('#dfe6ee', '#3a4658', 0.36, 0.64), bevel=0.04, depth=1.4, gloss=0.7, grad=0)
    cv.shape(sub(ell(0.5, 0.40, 0.17, 0.05), ell(0.5, 0.40, 0.14, 0.035)) * band(0, 0.40), '#3a4658', bevel=0.006, shadow=0.15)
    cv.flat(band(0.52, 0.56) * body, '#2a3442', 0.7)
    cv.add('#ffffff', noise(cv.rng, 30, 2) * body * band(0.62, 0.76) * 0.45)
    cv.shape(ell(0.5, 0.28, 0.06, 0.018), '#7fd8ff', bevel=0.006, shadow=0, outline=0.4)
    fog = union(ell(0.47, 0.23, 0.07, 0.045, soft=4), ell(0.57, 0.24, 0.06, 0.04, soft=4),
                poly([(0.55, 0.26), (0.63, 0.30), (0.67, 0.42), (0.69, 0.58), (0.73, 0.72), (0.63, 0.74), (0.61, 0.44)], soft=5),
                poly([(0.45, 0.26), (0.39, 0.32), (0.33, 0.46), (0.29, 0.66), (0.27, 0.74), (0.37, 0.75), (0.38, 0.46)], soft=5),
                ell(0.71, 0.74, 0.10, 0.04, soft=4), ell(0.29, 0.75, 0.10, 0.04, soft=4))
    cv.add('#7fd8ff', blur(fog, 0.04) * 0.4)
    cv.over('#f0faff', blur(fog, 0.012) * 0.8)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_cryogenic_nitrogen'] = hz_cryogenic_nitrogen


def hz_rt_superconductors():
    cv = med(4111, '#20344a', '#8ab8e0', '#4f94d0', 'steel')
    disc = ell(0.5, 0.5, 0.40)
    cv.over('#cfe6f8', disc * band(0.22, 0.42) * 0.25)
    brick(cv, 0.29, 0.62, 0.36, 0.10, 0.07, '#8a909c', gloss=0.5)
    cv.over('#c83a2a', rect(0.29, 0.62, 0.47, 0.72) * 0.85)
    fl = Z()
    for k in range(3):
        rx, ry = 0.13 + k * 0.05, 0.10 + k * 0.045
        fl = union(fl, arc(0.505, 0.60, rx, ry, 192, 348, 0.006))
    field(cv, fl, '#ffffff', '#ffffff', 0.7, 0.008)
    cv.mul(blur(ell(0.505, 0.60, 0.11, 0.02), 0.01), 0.45)
    cv.shape(ell(0.505, 0.455, 0.12, 0.04), '#22242c', bevel=0.004, shadow=0, outline=0.5)
    cv.shape(rect(0.385, 0.42, 0.625, 0.455), '#1a1c22', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(ell(0.505, 0.42, 0.12, 0.04), '#3c3e48', bevel=0.02, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_rt_superconductors'] = hz_rt_superconductors


def hz_cultured_meat():
    cv = med(4112, '#0c1a14', '#2f5a44', '#24443a', 'jade')
    X.flask(cv, 0.66, 0.56, 0.34, liquid='#f08a9a')
    cv.shape(ell(0.45, 0.66, 0.24, 0.085), '#e2f2f4', bevel=0.012, gloss=0.6, shadow=0.35)
    cv.shape(ell(0.45, 0.655, 0.21, 0.068), '#c8e2e6', bevel=0.01, depth=-1, shadow=0, outline=0.3)
    steak = poly([(0.30, 0.60), (0.36, 0.52), (0.48, 0.49), (0.58, 0.52), (0.61, 0.59), (0.55, 0.67), (0.42, 0.69), (0.32, 0.66)], soft=1.5)
    cv.shape(steak, '#c43a3a', bevel=0.03, depth=1.3, gloss=0.4, shadow=0.3)
    fat = union(line([(0.35, 0.58), (0.42, 0.55), (0.50, 0.58), (0.56, 0.55)], 0.008), line([(0.38, 0.64), (0.46, 0.61), (0.53, 0.64)], 0.006),
                line([(0.44, 0.53), (0.47, 0.57)], 0.005), line([(0.31, 0.62), (0.33, 0.66), (0.41, 0.685), (0.53, 0.67), (0.59, 0.61)], 0.012))
    cv.over('#f6dcd0', fat * steak * 0.85)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_cultured_meat'] = hz_cultured_meat


def hz_qubit_arrays():
    cv = med(4113, '#080c1e', '#22305a', '#141a3a', 'cyan')
    for (y, w) in ((0.215, 0.20), (0.305, 0.15)):
        cv.shape(ell(0.5, y, w, 0.03), hgrad('#ffe48a', '#a8741c', 0.5 - w, 0.5 + w), bevel=0.016, gloss=0.8, shadow=0.25, grad=0)
    rods = Z()
    for x in (0.39, 0.5, 0.61):
        rods = union(rods, rect(x - 0.008, 0.22, x + 0.008, 0.40))
    cv.shape(rods, '#d6a840', bevel=0.005, shadow=0.2, outline=0.4, ow=0.005)
    cv.shape(rrect(0.31, 0.40, 0.69, 0.78, 0.02), '#1e2838', bevel=0.02, gloss=0.4)
    tr = Z()
    for i in range(4):
        v = 0.36 + i * 0.093 + 0.0
        tr = union(tr, rect(v - 0.004, 0.43, v + 0.004, 0.75), rect(0.34, 0.46 + i * 0.093 - 0.004, 0.66, 0.46 + i * 0.093 + 0.004))
    cv.over('#e8b84a', tr * 0.85)
    for i in range(4):
        for j in range(4):
            x, y = 0.36 + i * 0.093, 0.46 + j * 0.093
            cv.glow(ell(x, y, 0.015), '#7fe6ff', 0.02, 0.9)
            cv.shape(ell(x, y, 0.016), '#d8fbff', bevel=0.008, gloss=0.9, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_qubit_arrays'] = hz_qubit_arrays


def hz_solar_plasma():
    cv = med(4114, '#1a0602', '#6a2408', '#4a1406', 'copper')
    disc = ell(0.5, 0.5, 0.40)
    sun = ell(0.5, 1.25, 0.55)
    cv.add('#ff9a2c', blur(sun, 0.06) * disc * 0.8)
    cv.over(rgrad(0.5, 0.75, 0.5, '#fff0a0', '#ff7a1c'), sun * disc)
    n = noise(cv.rng, 18, 2)
    cv.mul(sun * disc * np.clip((n - 0.5) * 2, 0, 1), 0.3)
    fl = Z()
    for k in (0.04, 0.08, 0.115):
        fl = union(fl, arc(0.5, 0.42, 0.16, k, 180, 360, 0.005), arc(0.5, 0.42, 0.16, k, 0, 180, 0.005))
    field(cv, fl, '#ffb060', '#ffe0b0', 0.6, 0.01)
    cv.glow(ell(0.5, 0.42, 0.08, 0.06), '#ffb040', 0.06, 1.0)
    cv.over('#fff6e0', ell(0.5, 0.42, 0.06, 0.045, soft=4))
    cv.add('#ffffff', ell(0.5, 0.42, 0.035, 0.025, soft=3))
    for x in (0.32, 0.68):
        cv.shape(rrect(x - 0.035, 0.27, x + 0.035, 0.57, 0.03), hgrad('#f0a878', '#8a4520', x - 0.035, x + 0.035), bevel=0.02, gloss=0.7, grad=0)
        cv.shape(rect(x - 0.04, 0.40, x + 0.04, 0.44), '#3a3434', bevel=0.006, shadow=0, outline=0.3)
    return fin(cv, 'steel', vig=0.15)


ICONS['hz_solar_plasma'] = hz_solar_plasma


# ============================================================== building helpers
def truck(cv, x, y, s, body='#e0a030', load=None):
    """Small surface hauler (x = centre, y = ground)."""
    cv.shape(rrect(x - s * 0.5, y - s * 0.32, x + s * 0.5, y - s * 0.1, s * 0.05), body, bevel=0.008, gloss=0.5, shadow=0.3)
    cv.shape(rrect(x + s * 0.22, y - s * 0.5, x + s * 0.5, y - s * 0.3, s * 0.05), lighten(body, 0.15), bevel=0.006, gloss=0.5, shadow=0)
    cv.over('#7fd0ff', rect(x + s * 0.3, y - s * 0.45, x + s * 0.44, y - s * 0.36) * 0.8)
    for dx in (-0.32, 0.0, 0.32):
        cv.shape(ell(x + dx * s, y - s * 0.08, s * 0.1), '#2a2a30', bevel=0.004, shadow=0, outline=0.4, ow=0.004)
    if load:
        cube(cv, x - s * 0.14, y - s * 0.62, s * 0.5, load, shadow=0.15, outline=0.4)


def vtank(cv, cx, base, w, h, col='#c8d0dc', glass=None):
    """Upright cylindrical tank with domed top; glass=(colour) adds a sight-glass window."""
    body = union(rect(cx - w / 2, base - h + w * 0.3, cx + w / 2, base), ell(cx, base - h + w * 0.3, w / 2, w * 0.3))
    cv.shape(body, hgrad(lighten(col, 0.3), darken(col, 0.35), cx - w / 2, cx + w / 2), bevel=w * 0.25, depth=1.4, gloss=0.7, grad=0)
    for k in (0.3, 0.7):
        cv.mul(rect(cx - w / 2, base - h * k, cx + w / 2, base - h * k + 0.006) * body, 0.3)
    if glass:
        g = rrect(cx - w * 0.14, base - h * 0.62, cx + w * 0.14, base - h * 0.22, w * 0.1)
        cv.shape(g, glass, bevel=0.008, depth=-1.0, gloss=0.8, shadow=0, outline=0.5, ow=0.006)
    return body


def hall(cv, wall_top, wall_bot, floor_near, floor_far, horizon=0.60, vx=0.5, lights=None):
    """Interior: back wall above `horizon`, perspective floor below with joints converging on (vx, horizon - 0.25)."""
    cv.fill(vgrad(wall_top, wall_bot, 0.0, horizon))
    cv.over(vgrad(floor_far, floor_near, horizon, 1.0), band(horizon, 1.01))
    jm = Z()
    for k in range(-6, 7):
        jm = union(jm, line([(vx + k * 0.035, horizon), (vx + k * 0.30, 1.05)], 0.003))
    for k in range(4):
        y = horizon + (1 - horizon) * (k + 1) ** 1.6 / 4 ** 1.6
        jm = union(jm, rect(XMIN, y, XMAX, y + 0.003))
    cv.mul(jm * band(horizon, 1.01), 0.18)
    cv.mul(rect(XMIN, horizon - 0.004, XMAX, horizon + 0.006), 0.35)
    if lights:
        for x in np.arange(XMIN + 0.08, XMAX, 0.24):
            m = rect(x - 0.06, 0.06, x + 0.06, 0.085)
            cv.glow(m, lights, 0.03, 0.6)
            cv.over(lighten(lights, 0.6), m)


def cryostat(cv, cx, top, s, col='#f1c45a'):
    """Dilution-refrigerator 'chandelier': stacked gold plates on rods narrowing downwards."""
    rods = Z()
    for dx in (-0.6, 0.0, 0.6):
        rods = union(rods, rect(cx + dx * s * 0.28 - 0.004, top, cx + dx * s * 0.28 + 0.004, top + s * 0.95))
    cv.shape(rods, darken(col, 0.15), bevel=0.003, shadow=0.2, outline=0.4, ow=0.005)
    for i, (y, w) in enumerate(((0.0, 0.5), (0.26, 0.42), (0.5, 0.34), (0.72, 0.26))):
        cv.shape(ell(cx, top + s * y, s * w, s * 0.07), hgrad(lighten(col, 0.4), darken(col, 0.35), cx - s * w, cx + s * w),
                 bevel=0.01, gloss=0.8, shadow=0.2, grad=0)
    cv.shape(poly([(cx - s * 0.1, top + s * 0.95), (cx + s * 0.1, top + s * 0.95), (cx, top + s * 1.1)]), darken(col, 0.1), bevel=0.006, shadow=0.15)


def shuttle(cv, cx, cy, s, col='#eef2f6', trim='#2a3442', ang=0):
    """Winged spaceplane seen from the side, nose to the right."""
    fus = union(rrect(cx - s * 0.5, cy - s * 0.09, cx + s * 0.3, cy + s * 0.07, s * 0.06),
                poly([(cx + s * 0.28, cy - s * 0.09), (cx + s * 0.5, cy + s * 0.01), (cx + s * 0.28, cy + s * 0.07)]))
    wing = poly([(cx - s * 0.42, cy + s * 0.05), (cx + s * 0.08, cy + s * 0.05), (cx - s * 0.3, cy + s * 0.16), (cx - s * 0.48, cy + s * 0.16)])
    fin_ = poly([(cx - s * 0.48, cy - s * 0.07), (cx - s * 0.36, cy - s * 0.07), (cx - s * 0.46, cy - s * 0.28), (cx - s * 0.52, cy - s * 0.28)])
    for m, c in ((fin_, col), (fus, col), (wing, darken(col, 0.15))):
        cv.shape(rot(m, ang, cx, cy), c, bevel=s * 0.04, gloss=0.6)
    cv.flat(rot(fus * band(cy + s * 0.02, 2), ang, cx, cy), trim, 0.85)
    cv.over('#2a3a50', rot(poly([(cx + s * 0.3, cy - s * 0.07), (cx + s * 0.4, cy - s * 0.03), (cx + s * 0.3, cy - s * 0.02)]), ang, cx, cy) * 0.9)


def ground_port(cv, preset, horizon=0.66, ground='#8a8c8e', tower=True, sun=None):
    """Earth spaceport backdrop: sky, concrete apron, distant launch tower."""
    K.sky(cv, preset, ground=ground, horizon=horizon, sun=sun, clouds=0.25)
    if tower:
        lattice(cv, 0.86, 0.92, horizon - 0.40, horizon + 0.01, '#c8452c', n=7, w=0.005)
        cv.shape(rect(0.82, horizon - 0.42, 0.96, horizon - 0.40), '#c8452c', bevel=0.004, shadow=0.1)
    jm = Z()
    for k in range(-5, 6):
        jm = union(jm, line([(0.5 + k * 0.06, horizon), (0.5 + k * 0.4, 1.05)], 0.003))
    cv.mul(jm * band(horizon, 1.01), 0.15)


def robot(cv, x, y, s, col='#e8a030'):
    """Wheeled cargo robot with a lifting arm (x = centre, y = ground)."""
    cv.shape(rrect(x - s * 0.4, y - s * 0.32, x + s * 0.4, y - s * 0.08, s * 0.06), col, bevel=0.01, gloss=0.5)
    cv.shape(line([(x - s * 0.2, y - s * 0.3), (x - s * 0.1, y - s * 0.7), (x + s * 0.25, y - s * 0.78)], s * 0.08), '#c8d0dc', bevel=0.006, shadow=0.2)
    cv.shape(ell(x - s * 0.1, y - s * 0.7, s * 0.07), '#4a5262', bevel=0.006, shadow=0)
    for dx in (-0.25, 0.25):
        cv.shape(ell(x + dx * s, y - s * 0.07, s * 0.1), '#2a2a30', bevel=0.004, shadow=0.1, outline=0.4, ow=0.004)
    cv.add('#7fe6ff', ell(x + s * 0.28, y - s * 0.22, s * 0.04, soft=1.2))


# ============================================================== production buildings
def hz_polar_ice_mine():
    cv = Canvas(4201)
    cv.fill(vgrad('#010208', '#070a1a', 0, 0.42)); K.stars(cv, 60, region=lambda x, y: y < 0.38)
    K.planet(cv, 0.78, 0.17, 0.07, 'earth')
    rim = poly([(XMIN, 0.50), (XMIN, 0.40), (0.06, 0.37), (0.22, 0.395), (0.40, 0.35), (0.58, 0.38), (0.76, 0.355), (0.94, 0.39), (XMAX, 0.38), (XMAX, 0.50)], soft=1.0)
    cv.shape(rim, vgrad('#f4f0e2', '#8a8678', 0.35, 0.47), bevel=0.02, shadow=0, outline=0.4, gloss=0.3)
    cv.over(vgrad('#262a36', '#08090f', 0.44, 1.0), band(0.445, 1.01))
    cv.add('#fff2c8', blur(poly([(0.70, 0.38), (0.40, 0.94), (0.98, 0.94)]), 0.03) * 0.35)
    cv.add('#fff2c8', blur(poly([(0.78, 0.38), (0.60, 0.94), (1.1, 0.80)]), 0.03) * 0.2)
    cv.add('#fff2c8', ell(0.70, 0.86, 0.28, 0.08, soft=8) * 0.45)
    K.dome_hab(cv, 0.30, 0.72, 0.38, inner='#c86a2c')
    cv.glow(ell(0.30, 0.66, 0.15, 0.07), '#ff9a4a', 0.04, 0.4)
    K.mast(cv, 0.74, 0.80, 0.44, beacon='#fff4c0')
    for x in (0.70, 0.78):
        cv.glow(ell(x, 0.38, 0.016), '#fff4c0', 0.03, 1.0)
    truck(cv, 0.86, 0.66, 0.11, load=ICE)
    truck(cv, 0.58, 0.92, 0.19, load=ICE)
    return fin(cv, 'steel')


ICONS['hz_polar_ice_mine'] = hz_polar_ice_mine


def hz_icy_moon_ice_quarry():
    cv = Canvas(4202)
    K.surface(cv, 'europa', 0.52, sky_body='jupiter', sky_pos=(0.64, 0.20, 0.25))
    pit = poly([(XMIN, 0.66), (0.30, 0.64), (0.62, 0.66), (XMAX, 0.63), (XMAX, 1.01), (XMIN, 1.01)])
    cv.shape(pit, vgrad('#b8c6cc', '#7a8a92', 0.64, 1.0), bevel=0.01, depth=-1.0, shadow=0, outline=0.4)
    cv.mul(blur(rect(XMIN, 0.645, XMAX, 0.70), 0.01), 0.35)
    for (x, y, s, c) in ((0.62, 0.70, 0.17, '#eef6f8'), (0.80, 0.74, 0.15, '#e6dcc8'), (0.70, 0.82, 0.16, '#f4f8fa')):
        cube(cv, x, y, s, c, gloss=0.5)
    cv.shape(rrect(0.10, 0.70, 0.46, 0.82, 0.02), '#3a3a40', bevel=0.014, gloss=0.2)
    cv.shape(rrect(0.13, 0.58, 0.42, 0.72, 0.02), '#e8a02c', bevel=0.02, gloss=0.5)
    cv.over('#2a3a50', rect(0.32, 0.61, 0.39, 0.66) * 0.9)
    cv.shape(line([(0.20, 0.60), (0.24, 0.42), (0.40, 0.50)], 0.03), '#d08a1c', bevel=0.012, gloss=0.4)
    saw = K.gear(0.42, 0.62, 0.11, 16, hole=0.25)
    cv.shape(saw, hgrad('#f0f4f8', '#7a8494', 0.31, 0.53), bevel=0.012, gloss=0.8, grad=0)
    cv.over('#ffffff', blur(ell(0.50, 0.70, 0.06, 0.03), 0.02) * 0.7)
    return fin(cv, 'copper')


ICONS['hz_icy_moon_ice_quarry'] = hz_icy_moon_ice_quarry


def hz_deuterium_fractionator():
    cv = Canvas(4203)
    K.surface(cv, 'saturn', 0.70)
    n = noise(cv.rng, 3, 2)
    cv.over('#a87a3c', np.clip((np.sin(YN * 30 + n * 4) - 0.2) * 2, 0, 1) * band(0, 0.72, 4) * 0.35)
    cv.over('#fff2d0', np.clip((np.sin(YN * 22 + n * 5 + 1.5) - 0.5) * 3, 0, 1) * band(0, 0.72, 4) * 0.3)
    for (x, y, r) in ((0.20, 0.22, 0.13), (0.80, 0.22, 0.13)):
        cv.shape(line([(x, y + r * 0.9), (0.5 + (x - 0.5) * 0.7, 0.62)], 0.006), '#5a6070', bevel=0.002, shadow=0, outline=0.3, ow=0.004)
        cv.shape(ell(x, y, r, r * 0.95), rgrad(x - r * 0.4, y - r * 0.4, r * 1.6, '#fff8ea', '#c8b490'), bevel=r * 0.5, depth=1.4, gloss=0.6, grad=0)
        cv.mul(union(arc(x, y, r * 0.5, r * 0.95, 0, 360, 0.004), rect(x - 0.002, y - r, x + 0.002, y + r)) * ell(x, y, r), 0.2)
    hoses = union(line([(0.36, 0.66), (0.34, 0.80), (0.40, 0.95)], 0.012), line([(0.62, 0.66), (0.66, 0.82), (0.60, 0.98)], 0.012))
    cv.shape(hoses, '#4a4e58', bevel=0.004, shadow=0.15, outline=0.4, ow=0.005)
    for (x, h, c) in ((0.38, 0.34, '#c8d0dc'), (0.47, 0.44, '#e0e6ee'), (0.56, 0.38, '#c8d0dc'), (0.64, 0.26, '#b8c0cc')):
        vtank(cv, x, 0.63, 0.07, h, c)
        cv.add('#ffe6a0', ell(x, 0.63 - h + 0.03, 0.01, soft=1.2))
    cv.shape(poly([(0.24, 0.62), (0.76, 0.62), (0.70, 0.69), (0.30, 0.69)]), '#6a7080', bevel=0.012, gloss=0.4)
    for i in range(6):
        cv.add('#ffd88a', ell(0.33 + i * 0.068, 0.655, 0.008, soft=1.0))
    cv.add('#c9a6ff', blur(ell(0.47, 0.20, 0.03), 0.02) * 0.6)
    return fin(cv, 'copper')


ICONS['hz_deuterium_fractionator'] = hz_deuterium_fractionator


def hz_regolith_kilns():
    cv = Canvas(4204)
    K.surface(cv, 'moon', 0.50, sky_body='earth', sky_pos=(0.80, 0.18, 0.085))
    for (x0, x1, y0, y1, n) in ((0.30, 0.94, 0.40, 0.52, 6), (0.06, 0.78, 0.50, 0.66, 6)):
        shed = union(rect(x0, (y0 + y1) / 2, x1, y1), ell((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2) * band(0, (y0 + y1) / 2))
        cv.shape(shed, '#a8a49a', bevel=0.03, depth=1.3, gloss=0.3)
        rib = Z()
        for i in range(1, 12):
            x = x0 + (x1 - x0) * i / 12
            rib = union(rib, rect(x - 0.002, y0, x + 0.002, y1))
        cv.mul(rib * shed, 0.2)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            p = rrect(x - 0.025, y1 - 0.06, x + 0.025, y1 - 0.025, 0.006)
            cv.glow(p, '#ff7a1c', 0.025, 0.9)
            cv.shape(p, '#ffb050', bevel=0.006, shadow=0, outline=0.4, ow=0.005, gloss=0.6)
    for (x, y) in ((0.62, 0.86), (0.76, 0.86), (0.69, 0.785)):
        brick(cv, x, y, 0.12, 0.07, 0.04, '#55565e')
    cv.shape(rect(0.60, 0.93, 0.92, 0.95), '#8a6a3a', bevel=0.004, shadow=0.2)
    robot(cv, 0.34, 0.92, 0.22)
    return fin(cv, 'steel')


ICONS['hz_regolith_kilns'] = hz_regolith_kilns


def hz_microgravity_foundry():
    cv = Canvas(4205)
    K.space(cv, '#060a1c', neb='#20305a'); K.limb(cv, 'earth', 0.80, 1.0)
    cx, cy, ang = 0.5, 0.44, -12
    body = rot(rrect(0.10, 0.32, 0.90, 0.56, 0.08), ang, cx, cy)
    cv.shape(body, hgrad('#f0f4f8', '#9aa4b0', 0.1, 0.9), bevel=0.06, depth=1.5, gloss=0.5, grad=0)
    for x in (0.22, 0.78):
        cv.shape(rot(rect(x - 0.025, 0.29, x + 0.025, 0.59), ang, cx, cy), '#6a7484', bevel=0.012, gloss=0.4, shadow=0.15)
    bay = rot(rrect(0.32, 0.35, 0.68, 0.53, 0.02), ang, cx, cy)
    cv.shape(bay, '#1a1210', bevel=0.012, depth=-1.2, shadow=0, gloss=0)
    cv.add('#ff6a1c', blur(bay, 0.03) * bay * 0.5)
    for (x, y, r) in ((0.40, 0.47, 0.035), (0.52, 0.43, 0.045), (0.62, 0.40, 0.03), (0.47, 0.37, 0.02), (0.74, 0.29, 0.022), (0.30, 0.26, 0.018)):
        cv.glow(ell(x, y, r), '#ff8a2c', 0.03, 0.9)
        cv.shape(ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.3, '#fff6c0', '#ff7a1c'), bevel=r * 0.5, gloss=0.9, shadow=0, outline=0.3, ow=0.004, grad=0)
    cv.shape(rot(rect(0.92, 0.42, 1.02, 0.46), ang, cx, cy), '#9aa4b0', bevel=0.006)
    cv.shape(rot(rect(XMIN, 0.42, 0.10, 0.46), ang, cx, cy), '#9aa4b0', bevel=0.006)
    return fin(cv, 'steel')


ICONS['hz_microgravity_foundry'] = hz_microgravity_foundry


def hz_zblan_drawing_tower():
    cv = Canvas(4206)
    K.space(cv, '#04081a', neb='#1a3a5a'); K.planet(cv, 0.82, 0.70, 0.12, 'moon')
    cv.shape(rrect(XMIN, 0.80, XMAX, 0.90, 0.04), hgrad('#d6dde6', '#8a94a0', 0, 1), bevel=0.04, depth=1.4, gloss=0.5)
    for x in (0.16, 0.84):
        cv.shape(rect(x - 0.02, 0.79, x + 0.02, 0.91), '#5a6474', bevel=0.008, shadow=0)
    lattice(cv, 0.40, 0.60, 0.20, 0.80, '#aab4c0', n=8)
    cv.shape(rrect(0.35, 0.12, 0.65, 0.22, 0.02), '#5a6474', bevel=0.02, gloss=0.4)
    pre = rrect(0.465, 0.17, 0.535, 0.30, 0.03)
    cv.glow(pre, '#ff8a2c', 0.05, 1.0)
    cv.shape(pre, vgrad('#fff0b0', '#ff6a1c', 0.17, 0.30), bevel=0.02, gloss=0.6, shadow=0, grad=0)
    cv.shape(rect(0.42, 0.20, 0.58, 0.225), '#3a404c', bevel=0.004, shadow=0, outline=0.3)
    fib = line([(0.5, 0.30), (0.5, 0.64)], 0.006)
    field(cv, fib, '#3fe8ff', '#eaffff', 1.0, 0.016)
    cv.shape(ell(0.5, 0.70, 0.08), '#5a6a74', bevel=0.02, gloss=0.5)
    cv.over('#3fe8ff', sub(ell(0.5, 0.70, 0.065), ell(0.5, 0.70, 0.03)) * 0.85)
    cv.shape(ell(0.5, 0.70, 0.025), '#9aa6b0', bevel=0.008, shadow=0)
    glint(cv, 0.5, 0.31, 0.04, '#fff4c0')
    return fin(cv, 'steel')


ICONS['hz_zblan_drawing_tower'] = hz_zblan_drawing_tower


def hz_bioreactor_module():
    cv = Canvas(4207)
    K.space(cv, '#070a1a', neb='#2a3a5a'); K.planet(cv, 0.24, 0.24, 0.16, 'moon')
    cv.shape(rect(0.80, 0.16, 0.86, 0.44), '#5a6474', bevel=0.006, shadow=0.2)
    cv.shape(rect(0.72, 0.10, 0.94, 0.30), '#2a4fb3', bevel=0.008, gloss=0.6)
    cv.over('#7fa8ff', union(*[rect(0.72 + k * 0.055, 0.10, 0.72 + k * 0.055 + 0.003, 0.30) for k in range(1, 4)]) * 0.5)
    cv.shape(ell(0.83, 0.57, 0.12), '#c8d0dc', bevel=0.05, depth=1.5, gloss=0.6)
    cv.shape(ring(0.83, 0.57, 0.07, 0.07, 0.012), '#6a7484', bevel=0.004, shadow=0, outline=0.3)
    mod = rrect(0.06, 0.45, 0.76, 0.69, 0.09)
    cv.shape(mod, vgrad('#ffffff', '#a8b2c0', 0.45, 0.69), bevel=0.09, depth=1.6, gloss=0.6, grad=0)
    for x in (0.18, 0.64):
        cv.mul(rect(x, 0.45, x + 0.008, 0.69) * mod, 0.25)
    for i in range(5):
        x = 0.24 + i * 0.09
        w = ell(x, 0.56, 0.032)
        cv.glow(w, '#6aff7a', 0.03, 0.7)
        cv.shape(w, rgrad(x - 0.01, 0.55, 0.04, '#d8ffb0', '#2a9a3a'), bevel=0.01, depth=-1.0, gloss=0.8, shadow=0, outline=0.6, ow=0.006, grad=0)
    return fin(cv, 'steel')


ICONS['hz_bioreactor_module'] = hz_bioreactor_module


def hz_lightsail_film_works():
    cv = Canvas(4208)
    K.space(cv, '#080616', neb='#3a2a10')
    cv.add('#fff0c0', ell(0.06, 0.06, 0.25, soft=30) * 0.5)
    sheet = poly([(0.30, 0.42), (0.30, 0.60), (XMAX + 0.1, 0.96), (XMAX + 0.1, 0.06)], soft=1.0)
    rip = 0.5 + 0.5 * np.sin((XN - 0.3) * 16 + np.sin(YN * 10) * 1.5)
    g = np.clip(C('#e8c060')[None, None, :] * (0.75 + 0.45 * rip[..., None]), 0, 1)
    cv.shape(sheet, '#d8b050', bevel=0.004, shadow=0.3, outline=0.45, gloss=0)
    cv.over(g, sheet * 0.95)
    cv.add('#fff6d8', sheet * ell(0.25, 0.10, 0.5, 0.3, soft=20) * 0.5)
    cv.shape(rrect(0.10, 0.36, 0.34, 0.66, 0.03), hgrad('#d6dde6', '#7a8494', 0.1, 0.34), bevel=0.03, gloss=0.5)
    cv.shape(rrect(0.27, 0.40, 0.35, 0.62, 0.03), '#4a5262', bevel=0.02, gloss=0.7, shadow=0.1)
    cv.shape(rect(0.06, 0.48, 0.10, 0.54), '#9aa4b0', bevel=0.006)
    for i in range(3):
        cv.add('#ffd88a', ell(0.16 + i * 0.05, 0.42, 0.01, soft=1.0))
    for (x, y) in ((0.62, 0.22), (0.84, 0.13), (0.66, 0.79), (0.88, 0.88)):
        cv.shape(rrect(x - 0.03, y - 0.02, x + 0.03, y + 0.02, 0.01), '#e8eef4', bevel=0.012, gloss=0.6, shadow=0.3)
        cv.glow(ell(x - 0.04, y, 0.012), '#7fe0ff', 0.02, 1.0)
    return fin(cv, 'steel')


ICONS['hz_lightsail_film_works'] = hz_lightsail_film_works


def hz_tholin_dune_harvester():
    cv = Canvas(4209)
    K.sky(cv, 'titan', horizon=0.52, clouds=0.4)
    K.hills(cv, 0.50, '#7a4418', 0.04, 3, soft=1.5)
    K.hills(cv, 0.62, '#5a3010', 0.05, 4, soft=1.5)
    K.hills(cv, 0.76, '#6a3a14', 0.04, 5, soft=1.5)
    for i, (x, y, s) in enumerate(((0.92, 0.60, 0.10), (0.80, 0.64, 0.12), (0.66, 0.69, 0.14))):
        cv.shape(rrect(x - s * 0.5, y - s * 0.45, x + s * 0.5, y, s * 0.06), '#8a8e96', bevel=0.01, gloss=0.4)
        cv.over('#3a1c08', ell(x, y - s * 0.45, s * 0.42, s * 0.1) * 0.9)
        cv.shape(rect(x - s * 0.5, y, x + s * 0.5, y + s * 0.14), '#2a2a2e', bevel=0.004, shadow=0.2)
    cv.shape(rrect(0.24, 0.66, 0.58, 0.84, 0.02), '#e0902c', bevel=0.02, gloss=0.5)
    cv.shape(rrect(0.40, 0.58, 0.54, 0.68, 0.015), '#f0a83c', bevel=0.012, gloss=0.5)
    cv.over('#2a3a50', rect(0.43, 0.60, 0.51, 0.65) * 0.9)
    cv.add('#ffe8a0', ell(0.50, 0.61, 0.015, soft=1.5))
    tr = rrect(0.22, 0.82, 0.60, 0.92, 0.05)
    cv.shape(tr, '#2a2a30', bevel=0.02, gloss=0.2)
    cv.mul(union(*[rect(0.24 + k * 0.03, 0.82, 0.25 + k * 0.03, 0.92) for k in range(12)]) * tr, 0.4)
    cv.shape(line([(0.30, 0.72), (0.18, 0.74)], 0.03), '#b06a1c', bevel=0.01)
    wheel = K.gear(0.16, 0.76, 0.12, 8, hole=0.4)
    cv.shape(wheel, '#c8ccd4', bevel=0.012, gloss=0.6)
    cv.over('#4a2410', ell(0.16, 0.86, 0.12, 0.04, soft=3) * 0.8)
    return fin(cv, 'copper')


ICONS['hz_tholin_dune_harvester'] = hz_tholin_dune_harvester


def hz_nitrogen_condensery():
    cv = Canvas(4210)
    K.sky(cv, 'titan', horizon=0.62, clouds=0.35)
    K.hills(cv, 0.58, '#7a4a1c', 0.03, 3, soft=2)
    cv.over(vgrad('#1a1208', '#3a2a14', 0.62, 0.78), band(0.62, 0.78))
    cv.add('#e89a2c', band(0.63, 0.65, 2.0) * 0.25)
    cv.over(vgrad('#6a5a48', '#3a2c1e', 0.76, 1.0), poly([(XMIN, 0.80), (0.2, 0.76), (0.6, 0.77), (XMAX, 0.74), (XMAX, 1.01), (XMIN, 1.01)]))
    X.cooling_tower(cv, 0.30, 0.82, 0.42, col='#e6f0f6', steam=True)
    X.cooling_tower(cv, 0.52, 0.80, 0.32, col='#dce8f0', steam=True)
    for (x, y, s) in ((0.74, 0.86, 0.22), (0.88, 0.80, 0.16)):
        K.tank(cv, x, y, s, col='#e8f2f8', stripe='#7fb8e0')
    cv.over('#eef6ff', blur(rect(0.10, 0.80, 0.98, 0.83), 0.01) * 0.6)
    return fin(cv, 'copper')


ICONS['hz_nitrogen_condensery'] = hz_nitrogen_condensery


def hz_diamond_rain_dredge():
    cv = Canvas(4211)
    cv.fill(vgrad('#0a1440', '#2a50b0', 0.0, 1.0))
    for i, y in enumerate((0.36, 0.52, 0.70, 0.86)):
        prof = y + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * 0.08
        m = blur((YN >= prof[None, :]).astype(np.float32), 0.008)
        cv.over(mix('#8fb0ff', '#0a1a6a', i * 0.28), m * 0.8)
        cv.add('#cfe0ff', m * (1 - shift(m, 0, 0.03)) * 0.25)
    teth = line([(0.5, 0.26), (0.5, 0.60)], 0.008)
    cv.shape(teth, '#d8dee6', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    fun = poly([(0.30, 0.62), (0.70, 0.62), (0.53, 0.84), (0.47, 0.84)])
    cv.glow(fun, '#7fe6ff', 0.05, 0.9)
    cv.shape(fun, vgrad('#e8eef4', '#5a6474', 0.62, 0.84), bevel=0.02, gloss=0.5, grad=0)
    net = Z()
    for k in range(7):
        x = 0.33 + k * 0.057
        net = union(net, line([(x, 0.62), (0.5 + (x - 0.5) * 0.15, 0.84)], 0.004))
    for y in (0.68, 0.74, 0.80):
        net = union(net, rect(0, y, 1, y + 0.004))
    cv.mul(net * fun, 0.45)
    cv.shape(ring(0.5, 0.62, 0.20, 0.04, 0.012), '#7fe6ff', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
    cv.over('#1a2a5a', ell(0.5, 0.62, 0.19, 0.032) * 0.8)
    for (x, y, s) in ((0.44, 0.60, 0.06), (0.53, 0.59, 0.07), (0.60, 0.61, 0.05)):
        gem(cv, x, y, s, '#f0fbff')
    glint(cv, 0.53, 0.55, 0.04)
    glint(cv, 0.42, 0.88, 0.03); glint(cv, 0.70, 0.46, 0.025)
    hull = poly([(0.18, 0.18), (0.32, 0.10), (0.68, 0.10), (0.82, 0.18), (0.70, 0.27), (0.30, 0.27)])
    cv.shape(hull, hgrad('#8a8070', '#3a3530', 0.18, 0.82), bevel=0.03, depth=1.4, gloss=0.4, grad=0)
    cv.mul(union(rect(0.36, 0.10, 0.38, 0.27), rect(0.62, 0.10, 0.64, 0.27), rect(0.18, 0.18, 0.82, 0.19)) * hull, 0.35)
    for x in (0.27, 0.73):
        cv.glow(ell(x, 0.28, 0.02), '#ff9a4a', 0.03, 0.9)
    return fin(cv, 'copper')


ICONS['hz_diamond_rain_dredge'] = hz_diamond_rain_dredge


def hz_coronal_plasma_siphon():
    cv = Canvas(4212)
    K.space(cv, '#12060a', neb='#5a1a10', nstars=30)
    sun = ell(0.5, 1.62, 1.0)
    cv.add('#ff7a1c', blur(sun, 0.08) * 0.9)
    cv.over(vgrad('#fff4b0', '#ff8a1c', 0.62, 1.0), sun)
    n = noise(cv.rng, 20, 2)
    cv.mul(sun * np.clip((n - 0.45) * 2, 0, 1), 0.35)
    for (x, s) in ((0.16, 0.12), (0.84, 0.10)):
        cv.add('#ff9a3c', blur(arc(x, 0.70, s, s * 0.9, 180, 360, 0.02), 0.01) * 0.8)
    back = arc(0.5, 0.46, 0.34, 0.08, 180, 360, 0.02)
    cv.shape(back, '#6a4a40', bevel=0.006, shadow=0, outline=0.4)
    for a in range(0, 360, 45):
        x, y = 0.5 + 0.34 * math.cos(math.radians(a)), 0.46 + 0.08 * math.sin(math.radians(a))
        if math.sin(math.radians(a)) < 0:
            cv.shape(rrect(x - 0.03, y - 0.05, x + 0.03, y + 0.05, 0.015), hgrad('#f0a878', '#8a4520', x - 0.03, x + 0.03), bevel=0.015, gloss=0.6, grad=0)
    stream = poly([(0.44, 0.70), (0.47, 0.45), (0.46, 0.24), (0.54, 0.24), (0.53, 0.45), (0.56, 0.70)], soft=3.0)
    cv.glow(stream, '#ffb040', 0.05, 1.0)
    cv.over('#fff6d0', blur(stream, 0.01) * 0.9)
    cv.add('#c9a6ff', blur(ell(0.5, 0.46, 0.30, 0.06), 0.02) * 0.3)
    cv.shape(arc(0.5, 0.46, 0.34, 0.08, 0, 180, 0.02), '#8a6a5a', bevel=0.006, shadow=0, outline=0.4)
    for a in range(0, 360, 45):
        x, y = 0.5 + 0.34 * math.cos(math.radians(a)), 0.46 + 0.08 * math.sin(math.radians(a))
        if math.sin(math.radians(a)) >= 0:
            cv.shape(rrect(x - 0.035, y - 0.06, x + 0.035, y + 0.06, 0.015), hgrad('#f0a878', '#8a4520', x - 0.035, x + 0.035), bevel=0.016, gloss=0.6, grad=0)
    cv.shape(union(ell(0.5, 0.17, 0.14, 0.07), rect(0.44, 0.17, 0.56, 0.25)), hgrad('#e8eef4', '#6a7484', 0.36, 0.64), bevel=0.03, gloss=0.6, grad=0)
    cv.glow(ell(0.5, 0.25, 0.04, 0.02), '#ffe0a0', 0.03, 1.0)
    return fin(cv, 'violet')


ICONS['hz_coronal_plasma_siphon'] = hz_coronal_plasma_siphon


# ============================================================== Earth plants (interiors)
def hz_superconductor_works():
    cv = Canvas(4213)
    hall(cv, '#c8d2de', '#e8eef4', '#9aa4b0', '#d6dde6', horizon=0.62, lights='#ffffff')
    tape = rect(XMIN, 0.455, XMAX, 0.49)
    cv.shape(tape, vgrad('#4a4e5a', '#0a0a10', 0.455, 0.49), bevel=0.006, gloss=0.9, shadow=0.3, grad=0)
    cv.add('#ffffff', rect(XMIN, 0.46, XMAX, 0.466) * 0.4)
    for x0 in (0.12, 0.56):
        brick(cv, x0, 0.36, 0.26, 0.24, 0.06, '#5a7aa0', gloss=0.4)
        cv.over('#bfe6ff', rrect(x0 + 0.04, 0.40, x0 + 0.22, 0.45, 0.01) * 0.8)
        cv.glow(rect(x0 + 0.04, 0.455, x0 + 0.22, 0.49), '#a8c8ff', 0.02, 0.6)
    cv.shape(rect(0.42, 0.80, 0.58, 0.95), '#3a4250', bevel=0.012, gloss=0.4)
    cv.shape(rrect(0.36, 0.76, 0.64, 0.81, 0.01), '#8a94a4', bevel=0.012, gloss=0.6)
    cv.mul(blur(ell(0.5, 0.775, 0.08, 0.012), 0.008), 0.5)
    fl = union(arc(0.5, 0.78, 0.12, 0.10, 200, 340, 0.004), arc(0.5, 0.78, 0.17, 0.15, 205, 335, 0.004))
    field(cv, fl, '#7fd0ff', '#e8f8ff', 0.6, 0.008)
    cv.shape(ell(0.5, 0.68, 0.09, 0.03), '#1e2028', bevel=0.004, shadow=0, outline=0.5)
    cv.shape(rect(0.41, 0.655, 0.59, 0.68), '#16181e', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(ell(0.5, 0.655, 0.09, 0.03), '#3c3e48', bevel=0.016, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'steel')


ICONS['hz_superconductor_works'] = hz_superconductor_works


def hz_cultured_meat_vats():
    cv = Canvas(4214)
    hall(cv, '#d8e8e6', '#f4faf8', '#a8c4c0', '#dceae8', horizon=0.78, lights='#ffffff')
    tiles = Z()
    for k in range(1, 9):
        tiles = union(tiles, rect(XMIN, k * 0.09, XMAX, k * 0.09 + 0.003))
    cv.mul(tiles * band(0, 0.78), 0.06)
    cv.shape(rect(0.10, 0.17, 0.86, 0.20), '#9aa4b0', bevel=0.008, shadow=0.25)
    for (x, w, h) in ((0.20, 0.17, 0.62), (0.44, 0.19, 0.66), (0.68, 0.17, 0.62)):
        cv.shape(rect(x - 0.008, 0.18, x + 0.008, 0.86 - h), '#8a94a0', bevel=0.004, shadow=0.15)
        vtank(cv, x, 0.86, w, h, '#c8d0da', glass='#f08a9a')
        cv.add('#ffd0d8', ell(x, 0.86 - h * 0.42, w * 0.08, h * 0.1, soft=3) * 0.5)
    m = X.figure(0.86, 0.95, 0.36)
    cv.shape(m, '#f8fafc', bevel=0.02, gloss=0.3)
    cv.shape(ell(0.86, 0.95 - 0.36 * 0.9, 0.036), '#e0b090', bevel=0.012, shadow=0)
    cv.shape(ell(0.86, 0.95 - 0.36 * 0.95, 0.04, 0.022) * band(0, 0.95 - 0.36 * 0.93), '#7fc8e8', bevel=0.008, shadow=0)
    return fin(cv, 'steel')


ICONS['hz_cultured_meat_vats'] = hz_cultured_meat_vats


def hz_qubit_fab():
    cv = Canvas(4215)
    hall(cv, '#6a3a12', '#d8903a', '#a8682a', '#e0a050', horizon=0.56, lights='#ffd080')
    for i, x in enumerate((0.14, 0.34, 0.54, 0.74, 0.94)):
        cv.shape(rect(x - 0.06, 0.08, x + 0.06, 0.13), '#5a3a1a', bevel=0.006, shadow=0.2)
        cryostat(cv, x, 0.13, 0.26, '#f6cc5a')
    arm = line([(0.30, 0.92), (0.38, 0.66), (0.58, 0.60)], 0.05)
    cv.shape(rrect(0.20, 0.88, 0.40, 0.97, 0.02), '#e8eaee', bevel=0.02, gloss=0.5)
    cv.shape(arm, '#f2f4f6', bevel=0.02, gloss=0.6)
    for (x, y) in ((0.38, 0.66), (0.30, 0.90)):
        cv.shape(ell(x, y, 0.035), '#5a6474', bevel=0.012, gloss=0.5, shadow=0)
    cv.shape(rect(0.56, 0.585, 0.66, 0.615), '#5a6474', bevel=0.006, shadow=0.1)
    w = ell(0.74, 0.62, 0.14, 0.05)
    cv.shape(w, agrad('#c8e0ff', '#7a5ac8', 20), bevel=0.01, gloss=0.9, grad=0)
    g = Z()
    for k in range(-4, 5):
        g = union(g, rect(0.74 + k * 0.03 - 0.002, 0.56, 0.74 + k * 0.03 + 0.002, 0.68), rect(0.58, 0.62 + k * 0.012 - 0.0015, 0.90, 0.62 + k * 0.012 + 0.0015))
    cv.mul(g * w, 0.3)
    cv.add('#ffffff', ell(0.70, 0.605, 0.05, 0.012, soft=2) * 0.6)
    return fin(cv, 'steel')


ICONS['hz_qubit_fab'] = hz_qubit_fab


def hz_quantum_data_centre():
    cv = Canvas(4216)
    hall(cv, '#040814', '#0e1c40', '#0a1230', '#1a2c5a', horizon=0.50, lights='#7fb8ff')
    cv.add('#3f7fff', ell(0.5, 0.45, 0.3, 0.2, soft=20) * 0.3)
    for side in (-1, 1):
        for i in reversed(range(5)):
            t = 0.36 + 0.16 * (4 - i)
            x = 0.5 + side * (0.07 + 0.30 * t)
            w, h, base = 0.15 * t, 0.62 * t, 0.50 + 0.36 * t
            m = rrect(x - w / 2, base - h, x + w / 2, base, w * 0.4)
            cv.shape(m, vgrad('#f0f4fc', '#6a7a98', base - h, base), bevel=w * 0.3, gloss=0.6, grad=0)
            cv.mul(rect(x - w / 2, base - h * 0.62, x + w / 2, base - h * 0.60) * m, 0.4)
            for j in range(3):
                c = ['#7fe6ff', '#6aff9a', '#ffd060'][(i + j) % 3]
                cv.glow(ell(x, base - h * (0.28 + 0.12 * j), 0.006 * t + 0.003), c, 0.01, 0.8)
                cv.add(c, ell(x, base - h * (0.28 + 0.12 * j), 0.008 * t + 0.003, soft=1.0))
    cv.glow(rect(0.30, 0.74, 0.70, 0.80), '#5fb0ff', 0.04, 0.6)
    cv.shape(poly([(0.28, 0.80), (0.72, 0.80), (0.78, 0.94), (0.22, 0.94)]), '#2a3450', bevel=0.016, gloss=0.4)
    for x0 in (0.33, 0.45, 0.57):
        sc = rect(x0, 0.70, x0 + 0.10, 0.78)
        cv.shape(sc, '#7fd8ff', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.6, ow=0.006)
        cv.mul(union(*[rect(x0 + 0.01, 0.715 + k * 0.018, x0 + 0.08 - k * 0.01, 0.722 + k * 0.018) for k in range(3)]), 0.35)
    return fin(cv, 'steel')


ICONS['hz_quantum_data_centre'] = hz_quantum_data_centre


def hz_photonic_backbone():
    cv = Canvas(4217)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#1a1a3a', '#05050e'))
    pm = Z()
    for k in range(-3, 4):
        pm = union(pm, rect(0.5 + k * 0.16 - 0.002, 0, 0.5 + k * 0.16 + 0.002, 1), rect(XMIN, 0.5 + k * 0.16 - 0.002, XMAX, 0.5 + k * 0.16 + 0.002))
    cv.add('#3a3a6a', pm * 0.4)
    cols = ['#3fe8ff', '#ff5ad0', '#7aff6a', '#ffd23a', '#9a7aff']
    for i in range(20):
        a = 2 * math.pi * i / 20 + 0.12
        ex, ey = 0.5 + 0.9 * math.cos(a), 0.5 + 0.9 * math.sin(a)
        mx, my = 0.5 + 0.45 * math.cos(a + 0.18), 0.5 + 0.45 * math.sin(a + 0.18)
        cab = line([(ex, ey), (mx, my), (0.5 + 0.12 * math.cos(a), 0.5 + 0.12 * math.sin(a))], 0.006)
        field(cv, cab, cols[i % 5], lighten(cols[i % 5], 0.6), 0.85, 0.01)
    cv.shape(ring(0.5, 0.5, 0.15, 0.15, 0.05), hgrad('#e8eef4', '#5a6474', 0.35, 0.65), bevel=0.02, gloss=0.7, grad=0)
    cv.glow(ell(0.5, 0.5, 0.11), '#bff4ff', 0.08, 1.0)
    cv.over(rgrad(0.5, 0.5, 0.11, '#ffffff', '#5fe0ff'), ell(0.5, 0.5, 0.11))
    for a in range(0, 360, 45):
        cv.shape(ell(0.5 + 0.15 * math.cos(math.radians(a)), 0.5 + 0.15 * math.sin(math.radians(a)), 0.016), '#3a4250', bevel=0.006, shadow=0)
    return fin(cv, 'steel')


ICONS['hz_photonic_backbone'] = hz_photonic_backbone


def hz_biologics_clinic():
    cv = Canvas(4218)
    hall(cv, '#d6eef0', '#f8fcfc', '#b8d4d8', '#e8f4f4', horizon=0.66, lights='#ffffff')
    cv.shape(rect(0.58, 0.14, 0.92, 0.44), '#eef6f8', bevel=0.012, gloss=0.2, shadow=0.2)
    cv.shape(rect(0.60, 0.31, 0.90, 0.33), '#9aa8b0', bevel=0.004, shadow=0.1)
    for i in range(5):
        x = 0.635 + i * 0.058
        v = rrect(x - 0.016, 0.22, x + 0.016, 0.31, 0.012)
        cv.shape(v, '#e8f8ff', bevel=0.008, gloss=0.8, shadow=0.15, outline=0.4, ow=0.005)
        cv.shape(regpoly(x, 0.28, 0.009, 6), '#7fd8ff', bevel=0.004, shadow=0, outline=0)
    cv.shape(union(rect(0.745, 0.355, 0.765, 0.425), rect(0.72, 0.38, 0.79, 0.40)), '#d83a3a', bevel=0.004, shadow=0.1)
    cv.shape(rot(ring(0.755, 0.39, 0.06, 0.02, 0.005), -15, 0.755, 0.39), '#4a8ac8', bevel=0.002, shadow=0, outline=0)
    cv.shape(rrect(0.10, 0.74, 0.70, 0.84, 0.03), '#c8d4dc', bevel=0.02, gloss=0.4)
    cv.shape(rect(0.30, 0.84, 0.50, 0.94), '#8a98a4', bevel=0.01)
    cv.shape(rrect(0.10, 0.66, 0.70, 0.76, 0.05), '#ffffff', bevel=0.03, gloss=0.5, shadow=0.15)
    can = ell(0.40, 0.70, 0.30, 0.14) * band(0, 0.70)
    cv.shape(rrect(0.14, 0.62, 0.24, 0.68, 0.025), '#e8eef4', bevel=0.01, shadow=0.15)
    cv.add('#5fd8ff', can * 0.4)
    cv.glow(can, '#7fe8ff', 0.03, 0.4)
    cv.shape(sub(ell(0.40, 0.70, 0.30, 0.14), ell(0.40, 0.70, 0.285, 0.13)) * band(0, 0.70), '#d8f4ff', bevel=0.004, shadow=0, outline=0.45, ow=0.006, gloss=0.6)
    cv.add('#ffffff', arc(0.37, 0.70, 0.22, 0.10, 200, 250, 0.008) * 0.8)
    cv.add('#6affc0', rect(0.14, 0.78, 0.20, 0.80) * 0.8)
    return fin(cv, 'steel')


ICONS['hz_biologics_clinic'] = hz_biologics_clinic


# ============================================================== Earth spaceport terminals
def ingot(cv, x, y, s, col='#dfe6f0'):
    """Small trapezoid metal bar; (x, y) = bottom centre."""
    top = poly([(x - s * 0.36, y - s * 0.34), (x + s * 0.36, y - s * 0.34), (x + s * 0.42, y - s * 0.22), (x - s * 0.42, y - s * 0.22)])
    front = poly([(x - s * 0.42, y - s * 0.22), (x + s * 0.42, y - s * 0.22), (x + s * 0.5, y), (x - s * 0.5, y)])
    cv.shape(union(top, front), col, bevel=0.004, shadow=0.3, outline=0.5, ow=0.006, gloss=0)
    cv.shape(top, '#ffffff', bevel=0.006, shadow=0, outline=0.2, ow=0.004, gloss=0.8)
    cv.shape(front, hgrad(darken(col, 0.25), lighten(col, 0.3), x - s * 0.5, x + s * 0.5), bevel=0.008, shadow=0, outline=0.2, ow=0.004, gloss=0.7, grad=0)


def hz_alloy_downport():
    cv = Canvas(4219)
    ground_port(cv, 'day', horizon=0.60)
    cap = union(poly([(0.06, 0.70), (0.19, 0.30), (0.37, 0.30), (0.50, 0.70)]), ell(0.28, 0.30, 0.09, 0.035))
    cv.shape(cap, hgrad('#f0ece4', '#6a6458', 0.06, 0.5), bevel=0.04, depth=1.4, gloss=0.5, grad=0)
    cv.over('#2a221c', cap * np.clip((YN - 0.50) / 0.2, 0, 1) * 0.75)
    cv.shape(rrect(0.04, 0.68, 0.52, 0.75, 0.035), '#4a3a2c', bevel=0.02, gloss=0.3)
    cv.shape(rrect(0.21, 0.40, 0.35, 0.60, 0.02), '#1e2228', bevel=0.008, depth=-1, shadow=0)
    cv.add('#ffe8a0', rect(0.22, 0.42, 0.34, 0.59, soft=3) * 0.4)
    ingot(cv, 0.28, 0.585, 0.08)
    belt = poly([(0.34, 0.80), (0.98, 0.80), (0.98, 0.86), (0.30, 0.86)])
    cv.shape(belt, '#3a3e48', bevel=0.012, gloss=0.3)
    cv.shape(rect(0.30, 0.86, 0.98, 0.90), '#c8a030', bevel=0.006, shadow=0.2)
    for x in (0.38, 0.56, 0.74, 0.92):
        cv.shape(ell(x, 0.92, 0.025), '#2a2a30', bevel=0.006, shadow=0, outline=0.4)
    for (x, s) in ((0.48, 0.15), (0.66, 0.15), (0.84, 0.15)):
        ingot(cv, x, 0.815, s)
        glint(cv, x - s * 0.15, 0.815 - s * 0.3, 0.035)
    return fin(cv, 'steel')


ICONS['hz_alloy_downport'] = hz_alloy_downport


def spoolend(cv, x, y, r, glowc='#3fd8ff'):
    """Cable drum seen end-on with a glowing fibre core."""
    cv.shape(ell(x, y, r), '#a87a4a', bevel=r * 0.3, gloss=0.4, shadow=0.3)
    cv.shape(ell(x, y, r * 0.72), '#3a3a44', bevel=r * 0.15, depth=-1, shadow=0, outline=0.3)
    cv.glow(ell(x, y, r * 0.3), glowc, r * 0.6, 0.9)
    cv.shape(ell(x, y, r * 0.28), lighten(glowc, 0.5), bevel=r * 0.15, gloss=0.8, shadow=0, outline=0.3, ow=0.004)


def hz_fiber_receiving_depot():
    cv = Canvas(4220)
    ground_port(cv, 'dusk', horizon=0.64, ground='#6a6466', tower=False)
    cv.shape(rect(0.04, 0.24, 0.70, 0.74), '#8a96a4', bevel=0.016, gloss=0.2)
    cv.shape(poly([(0.0, 0.26), (0.37, 0.14), (0.74, 0.26)]), '#5a6474', bevel=0.016)
    cv.mul(union(*[rect(0.04 + k * 0.055, 0.24, 0.045 + k * 0.055, 0.74) for k in range(13)]) * rect(0.04, 0.24, 0.70, 0.74), 0.15)
    door = rect(0.12, 0.38, 0.62, 0.74)
    cv.shape(door, vgrad('#2a2a36', '#4a4a5a', 0.38, 0.74), bevel=0.01, depth=-1, shadow=0)
    cv.add('#3fd8ff', blur(door, 0.03) * door * 0.15)
    for (x, y, r) in ((0.21, 0.66, 0.075), (0.37, 0.66, 0.075), (0.53, 0.66, 0.075), (0.29, 0.52, 0.075), (0.45, 0.52, 0.075)):
        spoolend(cv, x, y, r)
    spoolend(cv, 0.68, 0.84, 0.09)
    shuttle(cv, 0.78, 0.66, 0.36)
    cv.mul(blur(ell(0.76, 0.74, 0.18, 0.02), 0.01), 0.4)
    return fin(cv, 'steel')


ICONS['hz_fiber_receiving_depot'] = hz_fiber_receiving_depot


def crate(cv, x, y, s, col='#e8f2f8', mark='#d83a3a'):
    """Insulated medical crate (front-right box) with a red cross; (x, y) = front-bottom-left."""
    brick(cv, x, y - s * 0.7, s, s * 0.7, s * 0.3, col, gloss=0.4)
    cx, cy = x + s * 0.5, y - s * 0.35
    cv.shape(union(rect(cx - s * 0.06, cy - s * 0.2, cx + s * 0.06, cy + s * 0.2), rect(cx - s * 0.2, cy - s * 0.06, cx + s * 0.2, cy + s * 0.06)), mark,
             bevel=0.004, shadow=0, outline=0.2, ow=0.004)


def hz_biologics_terminal():
    cv = Canvas(4221)
    ground_port(cv, 'night', horizon=0.62, ground='#3a4048', tower=True)
    K.stars(cv, 30, region=lambda x, y: y < 0.3)
    cv.shape(rect(XMIN, 0.20, XMAX, 0.64), '#5a6474', bevel=0.012)
    cv.shape(rect(XMIN, 0.18, XMAX, 0.22), '#3a4250', bevel=0.006)
    for x in (0.02, 0.36, 0.70):
        bay = rect(x, 0.30, x + 0.28, 0.64)
        cv.shape(bay, vgrad('#e8f8ff', '#8ac8e8', 0.30, 0.64), bevel=0.008, depth=-1, shadow=0)
        cv.add('#bfeaff', blur(bay, 0.04) * 0.4)
        cv.over('#ffffff', rect(x + 0.02, 0.30, x + 0.26, 0.34) * 0.5)
    cv.add('#bfeaff', blur(poly([(0.36, 0.64), (0.64, 0.64), (0.80, 1.0), (0.20, 1.0)]), 0.04) * 0.25)
    crate(cv, 0.08, 0.56, 0.13)
    crate(cv, 0.73, 0.57, 0.12)
    cv.shape(rrect(0.24, 0.84, 0.70, 0.92, 0.02), '#e8a030', bevel=0.012, gloss=0.5)
    for x in (0.30, 0.47, 0.64):
        cv.shape(ell(x, 0.925, 0.03), '#2a2a30', bevel=0.006, shadow=0.1, outline=0.4)
    crate(cv, 0.28, 0.84, 0.17)
    crate(cv, 0.47, 0.84, 0.17)
    crate(cv, 0.37, 0.72, 0.15)
    for (x, y) in ((0.34, 0.66), (0.60, 0.70), (0.44, 0.58)):
        glint(cv, x, y, 0.025, '#e8f8ff')
    return fin(cv, 'steel')


ICONS['hz_biologics_terminal'] = hz_biologics_terminal


def hz_deuterium_terminal():
    cv = Canvas(4222)
    ground_port(cv, 'dawn', horizon=0.68, ground='#8a8478', tower=False, sun=(0.82, 0.62, 0.06, '#ffe0b0'))
    hose = union(line([(0.24, 0.84), (0.42, 0.90), (0.62, 0.86)], 0.022), line([(0.40, 0.70), (0.52, 0.80), (0.64, 0.80)], 0.018))
    K.tank(cv, 0.40, 0.72, 0.24, col='#e8ecf2', stripe='#8a5ad8')
    K.tank(cv, 0.18, 0.86, 0.32, col='#eef2f6', stripe='#8a5ad8')
    cv.shape(hose, '#2a2e36', bevel=0.008, gloss=0.4, shadow=0.3)
    x = 0.74
    for sx in (-1, 1):
        cv.shape(poly([(x + sx * 0.05, 0.62), (x + sx * 0.14, 0.88), (x + sx * 0.06, 0.88)]), '#5a6474', bevel=0.01)
    body = union(rect(x - 0.075, 0.24, x + 0.075, 0.86), ell(x, 0.24, 0.075, 0.13) * band(0, 0.24))
    cv.shape(body, hgrad('#ffffff', '#8a94a4', x - 0.075, x + 0.075), bevel=0.04, depth=1.5, gloss=0.6, grad=0)
    cv.flat(band(0.44, 0.52) * body, '#7a4ad0', 0.9)
    cv.flat(band(0.70, 0.74) * body, '#7a4ad0', 0.9)
    cv.shape(ell(x, 0.32, 0.022), '#7fc8e8', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
    cv.shape(poly([(x - 0.06, 0.86), (x + 0.06, 0.86), (x + 0.08, 0.92), (x - 0.08, 0.92)]), '#3a4250', bevel=0.008)
    return fin(cv, 'steel')


ICONS['hz_deuterium_terminal'] = hz_deuterium_terminal


def hz_plasma_receiving_station():
    cv = Canvas(4223)
    K.sky(cv, 'storm', ground='#4a4a4e', horizon=0.70, clouds=0.5)
    vault = poly([(0.08, 0.96), (0.16, 0.66), (0.84, 0.66), (0.92, 0.96)])
    cv.shape(vault, '#8a8a84', bevel=0.03, gloss=0.2)
    cv.mul(union(rect(0.30, 0.66, 0.31, 0.96), rect(0.69, 0.66, 0.70, 0.96)) * vault, 0.3)
    pit = ell(0.5, 0.70, 0.18, 0.045)
    cv.shape(pit, '#1a1210', bevel=0.01, depth=-1, shadow=0)
    cv.add('#ff9a3c', blur(pit, 0.03) * 0.8)
    cv.shape(rect(0.28, 0.64, 0.33, 0.70), '#c8a030', bevel=0.006, shadow=0.15)
    cv.shape(rect(0.67, 0.64, 0.72, 0.70), '#c8a030', bevel=0.006, shadow=0.15)
    cab = line([(0.5, 0.20), (0.5, 0.42)], 0.006)
    cv.shape(cab, '#b8c0cc', bevel=0.002, shadow=0, outline=0.4, ow=0.004)
    bot = rrect(0.43, 0.41, 0.57, 0.60, 0.04)
    cv.glow(bot, '#ffb040', 0.06, 0.9)
    cv.shape(bot, '#5a5a64', bevel=0.02, gloss=0.5)
    cv.over(rgrad(0.5, 0.505, 0.05, '#ffffff', '#ff8a1c'), rrect(0.455, 0.45, 0.545, 0.56, 0.03))
    for y in (0.44, 0.57):
        cv.shape(rect(0.42, y - 0.012, 0.58, y + 0.012), '#3a3e48', bevel=0.004, shadow=0)
    hull = union(ell(0.5, 0.15, 0.40, 0.075), poly([(0.06, 0.15), (0.94, 0.15), (0.80, 0.22), (0.20, 0.22)]))
    cv.shape(hull, vgrad('#c8ccd4', '#4a4e58', 0.07, 0.22), bevel=0.03, depth=1.4, gloss=0.5, grad=0)
    cv.mul(union(rect(0.30, 0.08, 0.31, 0.22), rect(0.69, 0.08, 0.70, 0.22)) * hull, 0.3)
    for x in (0.22, 0.78):
        cv.glow(ell(x, 0.23, 0.05, 0.02), '#7fe0ff', 0.04, 1.0)
        cv.shape(ell(x, 0.215, 0.035, 0.014), '#2a2e36', bevel=0.004, shadow=0)
    cv.shape(rect(0.44, 0.18, 0.56, 0.23), '#2a2e36', bevel=0.006, shadow=0)
    return fin(cv, 'steel')


ICONS['hz_plasma_receiving_station'] = hz_plasma_receiving_station


def hz_diamond_exchange():
    cv = Canvas(4224)
    hall(cv, '#3a2a1e', '#8a6a48', '#6a5038', '#c8a878', horizon=0.68)
    for x in (0.18, 0.50, 0.82):
        win = union(rect(x - 0.09, 0.20, x + 0.09, 0.60), ell(x, 0.20, 0.09))
        cv.shape(win, vgrad('#1a3a7a', '#f0a868', 0.10, 0.60), bevel=0.01, depth=-1, shadow=0, outline=0.6)
    cv.shape(poly([(0.47, 0.60), (0.50, 0.30), (0.53, 0.60)]), '#2a2a34', bevel=0, shadow=0, outline=0)
    for x in (0.02, 0.34, 0.66, 0.98):
        cv.shape(rect(x - 0.035, 0.10, x + 0.035, 0.70), '#e8dcc0', bevel=0.02, gloss=0.3)
    for (x0, x1) in ((0.08, 0.30), (0.70, 0.92)):
        b = rect(x0, 0.26, x1, 0.42)
        cv.add('#3fe8ff', b * 0.25)
        cv.add('#3fe8ff', sub(b, rect(x0 + 0.008, 0.268, x1 - 0.008, 0.412)) * 0.8)
        for k in range(4):
            h = 0.03 + 0.025 * ((k * 7 + int(x0 * 10)) % 4)
            cv.add('#bff8ff', rect(x0 + 0.03 + k * 0.045, 0.40 - h, x0 + 0.055 + k * 0.045, 0.40) * 0.8)
    cv.shape(rect(0.34, 0.76, 0.66, 0.96), '#5a3a28', bevel=0.016, gloss=0.3)
    case = rect(0.33, 0.48, 0.67, 0.77)
    cv.add('#cfefff', case * 0.18)
    cv.shape(sub(case, rect(0.34, 0.49, 0.66, 0.76)), '#e8d08a', bevel=0.004, shadow=0.1, gloss=0.6)
    gem(cv, 0.50, 0.64, 0.24, '#eef8ff')
    glint(cv, 0.45, 0.52, 0.04)
    return fin(cv, 'steel')


ICONS['hz_diamond_exchange'] = hz_diamond_exchange


def hz_lossless_power_grid():
    cv = Canvas(4225)
    K.sky(cv, 'night', ground='#141a2a', horizon=0.80, clouds=0.15); K.stars(cv, 30, region=lambda x, y: y < 0.4)
    hs = K.skyline(cv, base=0.80, x0=0.04, x1=0.96, n=7, hmin=0.20, hmax=0.52, col='#3a4a6a', night=True)
    xs = np.linspace(0.04, 0.96, 8)
    pts = [((xs[i] + xs[i + 1]) / 2, 0.80 - hs[i] + 0.02) for i in range(7)]
    cm = Z()
    for i in range(6):
        (a, b), (c, d) = pts[i], pts[i + 1]
        cm = union(cm, line([(a, b), ((a + c) / 2, max(b, d) + 0.05), (c, d)], 0.005))
    field(cv, cm, '#3fe8ff', '#e8ffff', 0.95, 0.014)
    tube = rect(XMIN, 0.80, 0.64, 0.94)
    cv.shape(tube, vgrad('#5a6474', '#1e2228', 0.80, 0.94), bevel=0.03, gloss=0.5, grad=0)
    cx, cy = 0.70, 0.79
    cv.shape(ell(cx, cy, 0.17), '#2a2e36', bevel=0.02, gloss=0.4)
    cv.shape(ell(cx, cy, 0.14), '#e8a030', bevel=0.01, shadow=0, outline=0.4)
    cv.shape(ell(cx, cy, 0.11), '#9fd8ff', bevel=0.01, shadow=0, outline=0.4, gloss=0.6)
    cv.glow(ell(cx, cy, 0.075), '#3fe8ff', 0.04, 0.9)
    cv.shape(ell(cx, cy, 0.075), '#1a1c24', bevel=0.006, shadow=0, outline=0.4)
    for a in range(0, 360, 30):
        cv.shape(ell(cx + 0.05 * math.cos(math.radians(a)), cy + 0.05 * math.sin(math.radians(a)), 0.014), '#c8f4ff', bevel=0.004, gloss=0.8, shadow=0, outline=0)
    cv.shape(ell(cx, cy, 0.02), '#5a6474', bevel=0.006, shadow=0)
    return fin(cv, 'steel')


ICONS['hz_lossless_power_grid'] = hz_lossless_power_grid


# ============================================================== users and colonies
def hz_venus_ice_dock():
    cv = Canvas(4226)
    K.surface(cv, 'venus', 0.60)
    cv.shape(ell(0.5, 0.80, 0.40, 0.10), rgrad(0.4, 0.76, 0.4, '#fff8e8', '#c8b088'), bevel=0.05, depth=1.4, gloss=0.5, grad=0)
    deck = poly([(0.04, 0.66), (0.96, 0.66), (0.90, 0.73), (0.10, 0.73)])
    cv.shape(deck, '#8a8e96', bevel=0.012, gloss=0.4)
    K.dome_hab(cv, 0.24, 0.66, 0.30, inner='#4f9a4a')
    cv.shape(rect(0.42, 0.50, 0.50, 0.66), '#c8ccd4', bevel=0.012, gloss=0.4)
    for (x, y, s) in ((0.62, 0.60, 0.09), (0.73, 0.60, 0.09), (0.84, 0.62, 0.08), (0.68, 0.53, 0.08)):
        cube(cv, x, y, s, '#f4faff', shadow=0.2)
    cv.shape(line([(0.66, 0.30), (0.66, 0.40)], 0.005), '#5a6070', bevel=0.002, shadow=0, outline=0.3, ow=0.004)
    cube(cv, 0.66, 0.42, 0.08, '#f4faff', shadow=0.15)
    X.freighter(cv, 0.58, 0.22, 0.70, ang=-6, trim='#c8702c', engine='#ffd080')
    return fin(cv, 'copper')


ICONS['hz_venus_ice_dock'] = hz_venus_ice_dock


def hz_ice_hydroponics_reservoir():
    cv = Canvas(4227)
    K.space(cv, '#080818', neb='#2a1a4a', nstars=60)
    dome = ell(0.5, 0.92, 0.52, 0.80) * band(0, 0.92)
    cv.over(vgrad('#1a3a2a', '#0e2018', 0.1, 0.92), dome * 0.92)
    for side in (-1, 1):
        for k in range(4):
            x0 = 0.5 + side * 0.20
            x1 = 0.5 + side * (0.44 - k * 0.04)
            y = 0.84 - k * 0.15
            a, b = min(x0, x1), max(x0, x1)
            cv.shape(rect(a, y - 0.012, b, y), '#9aa4b0', bevel=0.004, shadow=0.2)
            cv.shape(rect(a + 0.01, y - 0.06, b - 0.01, y - 0.012), vgrad('#8aff6a', '#2a8a3a', y - 0.06, y), bevel=0.012, gloss=0.4, shadow=0.1, grad=0)
            cv.add('#e08aff', rect(a, y - 0.15 + 0.065, b, y - 0.15 + 0.075) * 0.5)
    tank = rrect(0.38, 0.44, 0.62, 0.92, 0.03)
    cv.shape(tank, '#cfeaf5', bevel=0.02, gloss=0.6)
    water = tank * band(0.54, 1)
    cv.over(vgrad('#7fd8ff', '#1a6ab8', 0.54, 0.92), water * 0.9)
    cv.add('#ffffff', (np.sin(XN * 60 + YN * 20) > 0.85) * water * 0.2)
    cv.add('#ffffff', rect(0.40, 0.46, 0.415, 0.90, soft=1.5) * 0.5)
    for (x, y, s) in ((0.45, 0.37, 0.11), (0.56, 0.38, 0.10), (0.51, 0.30, 0.09)):
        cube(cv, x, y, s, '#eef8ff', shadow=0.2)
    for x in (0.46, 0.53):
        cv.over('#bfeaff', blur(line([(x, 0.48), (x, 0.56)], 0.006), 0.004) * 0.8)
    cv.shape(sub(ell(0.5, 0.92, 0.53, 0.81), ell(0.5, 0.92, 0.51, 0.79)) * band(0, 0.92), '#c8e6f4', bevel=0.006, gloss=0.6, shadow=0)
    cv.add('#ffffff', arc(0.5, 0.92, 0.45, 0.72, 215, 250, 0.012) * 0.4)
    cv.shape(rect(XMIN, 0.92, XMAX, 1.0), '#5a6474', bevel=0.01)
    return fin(cv, 'violet')


ICONS['hz_ice_hydroponics_reservoir'] = hz_ice_hydroponics_reservoir


def hz_regolith_print_yard():
    cv = Canvas(4228)
    K.surface(cv, 'moon', 0.58, sky_body='earth', sky_pos=(0.22, 0.18, 0.09))
    K.dome(cv, 0.86, 0.66, 0.10, 0.08, '#a8a49a', finial=None, gloss=0.2)
    d = ell(0.5, 0.88, 0.28, 0.32) * band(0.64, 0.885)
    cv.shape(d, '#a8a498', bevel=0.04, depth=1.4, gloss=0.2)
    lay = Z()
    for k in range(13):
        lay = union(lay, rect(0, 0.645 + k * 0.018, 1, 0.647 + k * 0.018))
    cv.mul(lay * d, 0.3)
    cv.shape(ell(0.5, 0.643, 0.20, 0.03), '#5a5650', bevel=0.004, depth=-1, shadow=0)
    gold = '#e8a02c'
    for x in (0.12, 0.88):
        cv.shape(rect(x - 0.025, 0.22, x + 0.025, 0.90), gold, bevel=0.012, gloss=0.4)
        cv.shape(rect(x - 0.05, 0.88, x + 0.05, 0.93), '#3a3a40', bevel=0.008)
    cv.shape(rect(0.08, 0.20, 0.92, 0.26), gold, bevel=0.014, gloss=0.4)
    cv.shape(rrect(0.42, 0.25, 0.58, 0.36, 0.015), '#5a6474', bevel=0.012, gloss=0.5)
    cv.shape(rect(0.485, 0.36, 0.515, 0.56), '#8a94a0', bevel=0.006)
    cv.shape(poly([(0.48, 0.56), (0.52, 0.56), (0.505, 0.62), (0.495, 0.62)]), '#3a3e48', bevel=0.004)
    cv.shape(line([(0.5, 0.62), (0.5, 0.645)], 0.012), '#8a867c', bevel=0.004, shadow=0, outline=0.3)
    cv.glow(ell(0.5, 0.645, 0.02), '#ffd080', 0.02, 0.6)
    return fin(cv, 'steel')


ICONS['hz_regolith_print_yard'] = hz_regolith_print_yard


def hz_tholin_bioplastics_plant():
    cv = Canvas(4229)
    K.sky(cv, 'titan', ground='#5a3a1c', horizon=0.62, clouds=0.4)
    K.dome(cv, 0.26, 0.56, 0.18, 0.16, '#d8d0c0', finial=None, gloss=0.4)
    cv.shape(rect(0.06, 0.56, 0.46, 0.66), '#a8a090', bevel=0.012)
    vtank(cv, 0.56, 0.62, 0.10, 0.30, '#c8a070')
    cv.shape(poly([(0.44, 0.60), (0.80, 0.60), (0.80, 0.72), (0.44, 0.72)]), '#6a7080', bevel=0.016, gloss=0.4)
    cv.shape(poly([(0.48, 0.34), (0.64, 0.34), (0.60, 0.44), (0.52, 0.44)]), '#8a4a1c', bevel=0.012)
    cv.over('#5a2a0c', ell(0.56, 0.345, 0.075, 0.015) * 0.9)
    cols = ['#e83a3a', '#f0c030', '#3ac85a', '#3a8ae8', '#c84ae8']
    for i, c in enumerate(cols):
        y0 = 0.725 + i * 0.012
        sh = poly([(0.46 + i * 0.06, 0.72), (0.52 + i * 0.06, 0.72), (0.46 + i * 0.09, 0.98), (0.36 + i * 0.09, 0.98)])
        cv.shape(sh, c, bevel=0.012, gloss=0.6, shadow=0.25)
    for j in range(16):
        x, y = 0.10 + cv.rng.random() * 0.24, 0.82 + cv.rng.random() * 0.12
        cv.shape(ell(x, y, 0.016), cols[j % 5], bevel=0.008, gloss=0.8, shadow=0.15, outline=0.35, ow=0.004)
    cv.add('#ffe8a0', ell(0.62, 0.66, 0.012, soft=1.2)); cv.add('#7aff6a', ell(0.70, 0.66, 0.012, soft=1.2))
    return fin(cv, 'copper')


ICONS['hz_tholin_bioplastics_plant'] = hz_tholin_bioplastics_plant


def hz_diamond_anvil_lab():
    cv = Canvas(4230)
    cv.fill(vgrad('#c8905a', '#f1dcc0', 0, 1))
    n = noise(cv.rng, 3, 2)
    bands = 0.5 + 0.5 * np.sin(YN * 26 + n * 5)
    cv.over('#a8683c', bands * 0.45)
    win = sub(rect(XMIN, 0, XMAX, 1), rrect(0.08, 0.08, 0.92, 0.70, 0.08))
    cv.shape(win, '#3a3e48', bevel=0.02, gloss=0.3, shadow=0.4)
    cv.shape(rect(XMIN, 0.70, XMAX, 1.0), vgrad('#5a6070', '#2a2e36', 0.70, 1.0), bevel=0.01)
    cv.shape(rect(0.28, 0.18, 0.72, 0.30), '#8a94a4', bevel=0.02, gloss=0.5)
    cv.shape(rect(0.28, 0.74, 0.72, 0.86), '#8a94a4', bevel=0.02, gloss=0.5)
    for (x, y) in ((0.30, 0.30), (0.70, 0.30)):
        cv.shape(rect(x - 0.015, 0.30, x + 0.015, 0.74), '#6a7484', bevel=0.008)
    top = poly([(0.40, 0.30), (0.60, 0.30), (0.53, 0.47), (0.47, 0.47)])
    bot = poly([(0.40, 0.74), (0.60, 0.74), (0.53, 0.57), (0.47, 0.57)])
    for m in (top, bot):
        cv.shape(m, '#e8f8ff', bevel=0.03, depth=1.6, gloss=0.9)
    cv.add('#ffffff', poly([(0.43, 0.31), (0.47, 0.31), (0.485, 0.45)]) * 0.5)
    cv.glow(ell(0.5, 0.52, 0.04, 0.03), '#ff8a2c', 0.06, 1.0)
    cv.over('#fff4d0', ell(0.5, 0.52, 0.035, 0.035, soft=2))
    cv.add('#ffffff', ell(0.5, 0.52, 0.02, soft=2))
    lens = ell(0.76, 0.62, 0.11)
    cv.add('#cfefff', lens * 0.15)
    cv.shape(sub(ell(0.76, 0.62, 0.12), lens), '#d8a040', bevel=0.01, gloss=0.6)
    cv.shape(line([(0.84, 0.71), (0.92, 0.82)], 0.025), '#3a3e48', bevel=0.008)
    cv.add('#ffffff', arc(0.76, 0.62, 0.08, 0.08, 200, 250, 0.008) * 0.6)
    return fin(cv, 'copper')


ICONS['hz_diamond_anvil_lab'] = hz_diamond_anvil_lab


def hz_plasma_forge():
    cv = Canvas(4231)
    K.space(cv, '#0a0618', neb='#3a1a5a', nstars=50)
    gird = rot(rect(XMIN, 0.70, XMAX, 0.80), -10, 0.5, 0.75)
    cv.shape(gird, vgrad('#9aa4b0', '#4a5262', 0.66, 0.84), bevel=0.02, gloss=0.4, grad=0)
    holes = Z()
    for k in range(9):
        x = -0.1 + k * 0.15
        holes = union(holes, regpoly(x, 0.75, 0.025, 3, k * math.pi))
    cv.mul(rot(holes, -10, 0.5, 0.75) * gird, 0.55)
    cv.shape(rot(rect(XMIN, 0.84, XMAX, 0.90), -10, 0.5, 0.75), '#6a7484', bevel=0.012)
    hot = ell(0.60, 0.74, 0.06, 0.03)
    cv.glow(hot, '#ff8a2c', 0.06, 1.0)
    jet = poly([(0.30, 0.34), (0.36, 0.30), (0.62, 0.72), (0.58, 0.75)], soft=3)
    cv.glow(jet, '#c9a6ff', 0.04, 1.0)
    cv.over('#ffffff', blur(jet, 0.006) * 0.95)
    for i in range(14):
        a = math.radians(-160 + cv.rng.random() * 120)
        L = 0.08 + cv.rng.random() * 0.14
        x1, y1 = 0.60 + L * math.cos(a), 0.73 + L * math.sin(a)
        cv.add('#ffd080', line([(0.60 + 0.03 * math.cos(a), 0.73 + 0.03 * math.sin(a)), (x1, y1)], 0.004, soft=1) * 0.9)
    body = rot(rrect(0.08, 0.14, 0.40, 0.30, 0.04), -34, 0.24, 0.22)
    cv.shape(body, hgrad('#e0e6ee', '#6a7484', 0.08, 0.4), bevel=0.04, gloss=0.6, grad=0)
    for k in (0.15, 0.24, 0.33):
        cv.shape(rot(rect(k - 0.018, 0.12, k + 0.018, 0.32), -34, 0.24, 0.22), '#b06a2c', bevel=0.01, gloss=0.6, shadow=0.1)
    cv.glow(ell(0.33, 0.33, 0.03), '#e0c8ff', 0.03, 1.0)
    return fin(cv, 'violet')


ICONS['hz_plasma_forge'] = hz_plasma_forge


def hz_lightsail_courier_port():
    cv = Canvas(4232)
    K.space(cv, '#060a1e', neb='#1a2a5a'); K.limb(cv, 'earth', 0.90, 1.1)
    for (a, c) in ((-40, '#ff4a4a'), (20, '#6aff7a'), (150, '#ff4a4a'), (200, '#6aff7a')):
        x1, y1 = 0.5 + 1.0 * math.cos(math.radians(a)), 0.48 + 1.0 * math.sin(math.radians(a))
        field(cv, line([(0.5, 0.48), (x1, y1)], 0.005), c, lighten(c, 0.5), 0.85, 0.012)
    K.ring_station(cv, 0.5, 0.48, 0.34, tilt=-8)
    for (x, y, s, unf) in ((0.20, 0.20, 0.17, 1.0), (0.82, 0.22, 0.15, 0.6), (0.18, 0.74, 0.14, 0.4), (0.82, 0.72, 0.16, 1.0)):
        cv.shape(line([(x, y), (0.5 + (x - 0.5) * 0.5, 0.48 + (y - 0.48) * 0.5)], 0.004), '#8a94a0', bevel=0.002, shadow=0, outline=0.3, ow=0.004)
        r = s * unf
        sail = regpoly(x, y, s, 4, 0) if unf >= 1 else poly([(x, y - s), (x + r, y), (x, y + s * 0.3), (x - r * 0.3, y)])
        cv.shape(sail, agrad('#fff8e0', '#c89a40', 35), bevel=0.01, gloss=0.9, shadow=0.2, grad=0)
        cv.add('#ffffff', sail * ell(x - s * 0.3, y - s * 0.3, s * 0.5, soft=6) * 0.5)
        cv.mul(union(line([(x - s, y), (x + s, y)], 0.003), line([(x, y - s), (x, y + s)], 0.003)) * sail, 0.3)
        cv.shape(ell(x, y, 0.018), '#5a6474', bevel=0.008, gloss=0.5, shadow=0)
    return fin(cv, 'steel')


ICONS['hz_lightsail_courier_port'] = hz_lightsail_courier_port


if __name__ == '__main__':
    from sheet import run
    run('icons_rs', 'rs', procs=6)
