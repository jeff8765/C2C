"""More scene pieces: reworked dish/statue plus objects, emblems and extra structures.

Import alongside kit:   import kit as K, kit_extra as X
"""
import math
import numpy as np
from paint import *
from kit import (STONE, SAND, BRICK, WOOD, MARBLE, GRANITE, ADOBE, GOLD, JADE, SLATE, STEEL, GLASS, HULL,
                 tower, puff, flame)


def dish(cv, cx, base, s=0.4, col='#eef2f6', ang=-32):
    """Radio telescope: tilted parabolic bowl (seen partly face-on) on a pedestal with a feed horn."""
    cv.shape(poly([(cx - s * 0.17, base), (cx - s * 0.05, base - s * 0.45), (cx + s * 0.05, base - s * 0.45), (cx + s * 0.17, base)]), STEEL, bevel=0.012)
    cv.shape(rect(cx - s * 0.22, base - s * 0.04, cx + s * 0.22, base + 0.006), SLATE, bevel=0.006, shadow=0)
    px, py = cx, base - s * 0.56
    a = math.radians(ang)
    ux, uy = math.sin(-a), -math.cos(a)          # dish axis (points up-left for negative ang)
    back = rot(ell(px - ux * s * 0.10, py - uy * s * 0.10, s * 0.50, s * 0.30), ang, px, py)
    cv.shape(back, darken(col, 0.28), bevel=0.02, gloss=0.2)
    face = rot(ell(px, py, s * 0.50, s * 0.20), ang, px, py)
    cv.shape(face, col, bevel=0.02, depth=-1.1, gloss=0.3, shadow=0)
    inner = rot(ell(px, py + s * 0.02, s * 0.40, s * 0.14), ang, px, py)
    cv.mul(inner, 0.16)
    fx, fy = px + ux * s * 0.36, py + uy * s * 0.36
    ca, sa = math.cos(a), math.sin(a)
    for k in (-0.34, 0.34):
        cv.shape(line([(px + ca * s * k, py + sa * s * k), (fx, fy)], 0.007), STEEL, bevel=0.003, shadow=0, outline=0.35, ow=0.005)
    cv.shape(ell(fx, fy, 0.02), '#ffcf5a', bevel=0.008, gloss=0.8, shadow=0)


def figure(cx, base, s=0.3, arm=None, robe=True):
    """Mask of a standing statue: head, shoulders and a robe flaring to the base.
    arm='up' raises the right arm (torch / salute); arm='out' extends it sideways."""
    head = ell(cx, base - s * 0.90, s * 0.085, s * 0.095)
    neck = rect(cx - s * 0.035, base - s * 0.83, cx + s * 0.035, base - s * 0.76)
    if robe:
        body = poly([(cx - s * 0.17, base - s * 0.76), (cx + s * 0.17, base - s * 0.76), (cx + s * 0.15, base - s * 0.5),
                     (cx + s * 0.2, base), (cx - s * 0.2, base), (cx - s * 0.15, base - s * 0.5)])
    else:
        body = union(poly([(cx - s * 0.16, base - s * 0.76), (cx + s * 0.16, base - s * 0.76), (cx + s * 0.11, base - s * 0.42), (cx - s * 0.11, base - s * 0.42)]),
                     poly([(cx - s * 0.11, base - s * 0.44), (cx - s * 0.01, base - s * 0.44), (cx - s * 0.03, base), (cx - s * 0.13, base)]),
                     poly([(cx + s * 0.01, base - s * 0.44), (cx + s * 0.11, base - s * 0.44), (cx + s * 0.13, base), (cx + s * 0.03, base)]))
    m = union(head, neck, body)
    m = union(m, line([(cx - s * 0.16, base - s * 0.72), (cx - s * 0.2, base - s * 0.45)], s * 0.07))
    if arm == 'up':
        m = union(m, line([(cx + s * 0.15, base - s * 0.72), (cx + s * 0.27, base - s * 0.98)], s * 0.07))
    elif arm == 'out':
        m = union(m, line([(cx + s * 0.15, base - s * 0.72), (cx + s * 0.42, base - s * 0.74)], s * 0.07))
    else:
        m = union(m, line([(cx + s * 0.16, base - s * 0.72), (cx + s * 0.2, base - s * 0.45)], s * 0.07))
    return m


# ============================================================== OBJECTS / EMBLEMS
def book(cv, cx, cy, s=0.4, cover='#8a2c2c', pages='#f2e8cf'):
    """Open book seen from the front."""
    cv.shape(poly([(cx - s * 0.52, cy - s * 0.26), (cx, cy - s * 0.2), (cx + s * 0.52, cy - s * 0.26), (cx + s * 0.52, cy + s * 0.3), (cx, cy + s * 0.36), (cx - s * 0.52, cy + s * 0.3)]),
             cover, bevel=0.014)
    for sgn in (-1, 1):
        cv.shape(poly([(cx, cy - s * 0.2), (cx + sgn * s * 0.47, cy - s * 0.27), (cx + sgn * s * 0.47, cy + s * 0.25), (cx, cy + s * 0.31)]), pages, bevel=0.02, depth=0.8, shadow=0.15, gloss=0.1)
        lm = Z()
        for k in range(4):
            y = cy - s * 0.12 + k * s * 0.09
            lm = union(lm, line([(cx + sgn * s * 0.08, y + s * 0.012), (cx + sgn * s * 0.4, y - s * 0.03)], 0.006, round_caps=False))
        cv.mul(lm, 0.45)
    cv.mul(rect(cx - 0.006, cy - s * 0.2, cx + 0.006, cy + s * 0.33), 0.4)


def scroll(cv, cx, cy, s=0.4, col='#ecdcae'):
    cv.shape(rect(cx - s * 0.36, cy - s * 0.42, cx + s * 0.36, cy + s * 0.42), col, bevel=0.014)
    for y in (cy - s * 0.42, cy + s * 0.42):
        cv.shape(rrect(cx - s * 0.46, y - s * 0.07, cx + s * 0.46, y + s * 0.07, s * 0.07), darken(col, 0.12), bevel=s * 0.06, depth=1.4)
        for sx in (-1, 1):
            cv.shape(ell(cx + sx * s * 0.48, y, s * 0.045, s * 0.075), WOOD, bevel=0.008, shadow=0)
    lm = Z()
    for k in range(5):
        y = cy - s * 0.24 + k * s * 0.12
        lm = union(lm, rect(cx - s * 0.26, y, cx + s * (0.26 if k < 4 else 0.05), y + 0.008))
    cv.mul(lm, 0.5)


def coins(cv, cx, base, s=0.3, col=GOLD, n=3):
    for j, (ox, h) in enumerate([(-0.5, 3), (0.5, 4), (0.0, 6)][:n]):
        x = cx + ox * s
        for i in range(h):
            y = base - i * s * 0.11
            cv.shape(ell(x, y, s * 0.34, s * 0.12), col, bevel=0.012, gloss=0.7, shadow=0.2 if i == 0 else 0.1, sh_off=(0.006, 0.01))


def flask(cv, cx, base, s=0.4, liquid='#4fd0a0', glass='#d8eef6'):
    body = poly([(cx - s * 0.09, base - s * 0.9), (cx + s * 0.09, base - s * 0.9), (cx + s * 0.09, base - s * 0.55), (cx + s * 0.36, base - s * 0.04),
                 (cx + s * 0.3, base), (cx - s * 0.3, base), (cx - s * 0.36, base - s * 0.04), (cx - s * 0.09, base - s * 0.55)])
    cv.shape(body, glass, bevel=0.02, gloss=0.7)
    liq = body * band(base - s * 0.42, 2)
    cv.over(liquid, liq * 0.92)
    cv.add('#ffffff', ell(cx - s * 0.1, base - s * 0.2, s * 0.05, s * 0.1, soft=2.0) * 0.5)
    cv.shape(rect(cx - s * 0.13, base - s * 0.95, cx + s * 0.13, base - s * 0.88), lighten(glass, 0.3), bevel=0.006, shadow=0)
    for (bx, by, br) in ((0.05, 0.3, 0.03), (-0.08, 0.14, 0.022), (0.12, 0.12, 0.018)):
        cv.add('#ffffff', ring(cx + bx * s, base - by * s, br * s * 2, br * s * 2, 0.006) * 0.6)


def atom(cv, cx, cy, s=0.4, col='#7fe0ff', core='#ffcf5a'):
    for ang in (0, 60, 120):
        m = rot(ring(cx, cy, s * 0.5, s * 0.19, 0.012), ang, cx, cy)
        cv.shape(m, col, bevel=0.004, shadow=0.15, outline=0.4, ow=0.006, gloss=0.4)
    cv.glow(ell(cx, cy, s * 0.1), core, 0.04, 0.8)
    cv.shape(ell(cx, cy, s * 0.1), core, bevel=s * 0.06, gloss=0.8)
    for ang, t in ((0, 20), (60, 200), (120, 100)):
        a, tt = math.radians(ang), math.radians(t)
        x0, y0 = s * 0.5 * math.cos(tt), s * 0.19 * math.sin(tt)
        x, y = cx + x0 * math.cos(a) - y0 * math.sin(a), cy + x0 * math.sin(a) + y0 * math.cos(a)
        cv.shape(ell(x, y, s * 0.045), lighten(col, 0.5), bevel=0.01, gloss=0.8, shadow=0)


def helix(cv, cx, cy, s=0.6, c1='#ff6a5a', c2='#5ac8ff', rung='#f2f2f2', ang=-30):
    """DNA double helix."""
    n = 40
    p1, p2 = [], []
    for i in range(n + 1):
        t = i / n
        y = cy - s / 2 + s * t
        dx = s * 0.17 * math.sin(t * math.pi * 3.0)
        p1.append((cx + dx, y)); p2.append((cx - dx, y))
    rm = Z()
    for i in range(2, n, 4):
        rm = union(rm, line([p1[i], p2[i]], 0.008, round_caps=False))
    cv.shape(rot(rm, ang, cx, cy), rung, bevel=0.003, shadow=0.1, outline=0.3, ow=0.005)
    cv.shape(rot(line(p1, 0.03), ang, cx, cy), c1, bevel=0.012, gloss=0.6)
    cv.shape(rot(line(p2, 0.03), ang, cx, cy), c2, bevel=0.012, gloss=0.6)


def wheat(cv, cx, base, s=0.5, col='#e6b84a'):
    for (dx, lean) in ((-0.2, 16), (0.0, 0), (0.2, -16)):
        x = cx + dx * s
        st = rot(rect(x - 0.006, base - s * 0.9, x + 0.006, base), lean, x, base)
        cv.shape(st, darken(col, 0.2), bevel=0.003, shadow=0.1, outline=0.3, ow=0.005)
        gm = Z()
        for k in range(5):
            y = base - s * (0.5 + k * 0.1)
            for sx in (-1, 1):
                gm = union(gm, rot(ell(x + sx * s * 0.045, y, s * 0.035, s * 0.07), -sx * 28, x + sx * s * 0.045, y))
        gm = union(gm, ell(x, base - s * 1.0, s * 0.035, s * 0.07))
        cv.shape(rot(gm, lean, x, base), col, bevel=0.01, gloss=0.4, shadow=0.15)


def sailship(cv, cx, base, s=0.5, hull=WOOD, sail='#f2ead6', flag='#c0392b'):
    cv.shape(poly([(cx - s * 0.5, base - s * 0.2), (cx + s * 0.55, base - s * 0.2), (cx + s * 0.38, base), (cx - s * 0.36, base)]), hull, bevel=0.016)
    cv.shape(rect(cx - 0.008, base - s * 0.98, cx + 0.008, base - s * 0.18), darken(hull, 0.2), bevel=0.003, shadow=0)
    cv.shape(poly([(cx + 0.012, base - s * 0.92), (cx + s * 0.42, base - s * 0.3), (cx + 0.012, base - s * 0.3)]), sail, bevel=0.02, depth=0.8, gloss=0.1)
    cv.shape(poly([(cx - 0.012, base - s * 0.82), (cx - s * 0.34, base - s * 0.3), (cx - 0.012, base - s * 0.3)]), darken(sail, 0.08), bevel=0.02, depth=0.8, gloss=0.1)
    cv.shape(poly([(cx, base - s * 0.98), (cx + s * 0.14, base - s * 0.94), (cx, base - s * 0.9)]), flag, bevel=0.004, shadow=0)


def freighter(cv, cx, cy, s=0.6, ang=-18, hull=HULL, trim='#e0a030', engine='#7fe0ff'):
    """Blocky interplanetary cargo hauler with a glowing drive."""
    cv.glow(rot(ell(cx - s * 0.56, cy, s * 0.16, s * 0.06), ang, cx, cy), engine, 0.04, 0.9)
    spine = rot(rect(cx - s * 0.46, cy - s * 0.035, cx + s * 0.36, cy + s * 0.035), ang, cx, cy)
    cv.shape(spine, darken(hull, 0.3), bevel=0.008)
    for k in (-0.28, -0.08, 0.12):
        cv.shape(rot(rrect(cx + s * k, cy - s * 0.13, cx + s * (k + 0.17), cy + s * 0.13, 0.012), ang, cx, cy), trim if k == -0.08 else hull, bevel=0.016, gloss=0.5)
    cv.shape(rot(poly([(cx + s * 0.34, cy - s * 0.09), (cx + s * 0.52, cy - s * 0.03), (cx + s * 0.52, cy + s * 0.03), (cx + s * 0.34, cy + s * 0.09)]), ang, cx, cy), lighten(hull, 0.2), bevel=0.014, gloss=0.6)
    cv.shape(rot(poly([(cx - s * 0.5, cy - s * 0.1), (cx - s * 0.4, cy - s * 0.06), (cx - s * 0.4, cy + s * 0.06), (cx - s * 0.5, cy + s * 0.1)]), ang, cx, cy), SLATE, bevel=0.01)


def scales(cv, cx, cy, s=0.5, col=GOLD):
    cv.shape(rect(cx - 0.012, cy - s * 0.42, cx + 0.012, cy + s * 0.42), col, bevel=0.006)
    cv.shape(rect(cx - s * 0.2, cy + s * 0.4, cx + s * 0.2, cy + s * 0.47), col, bevel=0.008)
    cv.shape(line([(cx - s * 0.42, cy - s * 0.34), (cx + s * 0.42, cy - s * 0.34)], 0.022), col, bevel=0.008, gloss=0.6)
    cv.shape(ell(cx, cy - s * 0.42, 0.028), col, bevel=0.012, gloss=0.8, shadow=0)
    for sx in (-1, 1):
        x = cx + sx * s * 0.4
        cm = union(line([(x, cy - s * 0.33), (x - s * 0.13, cy + s * 0.02)], 0.006), line([(x, cy - s * 0.33), (x + s * 0.13, cy + s * 0.02)], 0.006))
        cv.shape(cm, darken(col, 0.2), bevel=0.002, shadow=0, outline=0.3, ow=0.004)
        cv.shape(ell(x, cy + s * 0.02, s * 0.17, s * 0.1) * band(cy + s * 0.02, 2), col, bevel=0.012, gloss=0.6)


def drop(cx, cy, s=0.3):
    """Mask of a liquid droplet."""
    return union(ell(cx, cy + s * 0.18, s * 0.32), poly([(cx - s * 0.27, cy + s * 0.02), (cx, cy - s * 0.5), (cx + s * 0.27, cy + s * 0.02)], soft=1.5))


def leaf(cx, cy, s=0.3, ang=-35):
    """Mask of a pointed leaf."""
    m = inter(ell(cx - s * 0.16, cy, s * 0.42, s * 0.42), ell(cx + s * 0.16, cy, s * 0.42, s * 0.42))
    return rot(m, ang + 90, cx, cy)


def chip(cv, cx, cy, s=0.4, col='#2f3f55', pin=GOLD, core='#7fe0ff'):
    pm = Z()
    for k in range(5):
        o = -s * 0.28 + k * s * 0.14
        pm = union(pm, rect(cx + o - 0.01, cy - s * 0.5, cx + o + 0.01, cy + s * 0.5), rect(cx - s * 0.5, cy + o - 0.01, cx + s * 0.5, cy + o + 0.01))
    cv.shape(pm, pin, bevel=0.004, shadow=0.15, outline=0.35, ow=0.005, gloss=0.6)
    cv.shape(rrect(cx - s * 0.38, cy - s * 0.38, cx + s * 0.38, cy + s * 0.38, 0.02), col, bevel=0.02, gloss=0.4)
    core_m = rrect(cx - s * 0.16, cy - s * 0.16, cx + s * 0.16, cy + s * 0.16, 0.01)
    cv.glow(core_m, core, 0.03, 0.7)
    cv.shape(core_m, core, bevel=0.01, gloss=0.8, shadow=0)


def network(cv, pts, links, col='#7fe0ff', node=0.028, w=0.008):
    """Glowing node graph: pts = [(x, y)], links = [(i, j)]."""
    lm = Z()
    for i, j in links:
        lm = union(lm, line([pts[i], pts[j]], w))
    cv.glow(lm, col, 0.015, 0.7)
    cv.over(lighten(col, 0.3), lm * 0.9)
    for (x, y) in pts:
        cv.glow(ell(x, y, node), col, 0.03, 0.8)
        cv.shape(ell(x, y, node), lighten(col, 0.55), bevel=node * 0.6, gloss=0.8, shadow=0, outline=0.4, ow=0.006)


def geyser(cv, cx, base, h=0.5, col='#e8f4ff', w=0.05):
    """Cryovolcanic / steam plume."""
    m = Z()
    for i in range(9):
        t = i / 8.0
        m = union(m, ell(cx + (cv.rng.random() - 0.5) * w * (1 + 3 * t) + t * 0.05, base - h * t, w * (0.5 + 1.6 * t), w * (0.7 + 1.2 * t), soft=4.0))
    cv.glow(m, col, 0.03, 0.5)
    cv.over(col, np.clip(m * 1.3, 0, 1) * 0.8)


def beam(cv, x0, y0, x1, y1, col='#9fe8ff', w=0.02, strength=0.9):
    m = line([(x0, y0), (x1, y1)], w, soft=1.5)
    cv.glow(m, col, w * 1.6, 0.7)
    cv.add(lighten(col, 0.6), m * strength)


def cooling_tower(cv, cx, base, s=0.3, col='#d8d4cc', steam=True):
    m = poly([(cx - s * 0.36, base), (cx - s * 0.24, base - s * 0.5), (cx - s * 0.3, base - s), (cx + s * 0.3, base - s), (cx + s * 0.24, base - s * 0.5), (cx + s * 0.36, base)], soft=1.2)
    if steam:
        puff(cv, cx, base - s * 1.08, s * 0.34, n=4, drift=(0.03, -0.05))
    cv.shape(m, col, bevel=s * 0.2, depth=1.3, gloss=0.2)
    cv.shape(ell(cx, base - s, s * 0.3, s * 0.05), darken(col, 0.45), bevel=0.004, shadow=0, gloss=0)


def windmill(cv, cx, base, s=0.5, col=STONE, blade=WOOD):
    cv.shape(poly([(cx - s * 0.18, base), (cx - s * 0.1, base - s * 0.62), (cx + s * 0.1, base - s * 0.62), (cx + s * 0.18, base)]), col, bevel=0.02)
    cv.shape(poly([(cx - s * 0.14, base - s * 0.6), (cx, base - s * 0.8), (cx + s * 0.14, base - s * 0.6)]), BRICK, bevel=0.014)
    hx, hy = cx, base - s * 0.62
    bm = Z()
    for a in (20, 110, 200, 290):
        bm = union(bm, rot(union(rect(hx - 0.006, hy - s * 0.48, hx + 0.006, hy), rect(hx, hy - s * 0.46, hx + s * 0.1, hy - s * 0.12)), a, hx, hy))
    cv.shape(bm, blade, bevel=0.006, shadow=0.25, outline=0.45, ow=0.007)
    cv.shape(ell(hx, hy, 0.02), SLATE, bevel=0.008, shadow=0)
    cv.shape(rect(cx - s * 0.05, base - s * 0.2, cx + s * 0.05, base), '#3b2a25', bevel=0.004, shadow=0, gloss=0, outline=0)


def dam(cv, x0=0.08, x1=0.92, top=0.42, base=0.88, col='#bdb7aa', water='#2f7fb0', rock='#5f574c'):
    """Concrete gravity dam between rock abutments, reservoir behind, white spillways."""
    cv.over(vgrad(lighten(water, 0.3), water, top - 0.1, top + 0.05), rect(x0, top - 0.07, x1, top + 0.03, 1.0))
    m = poly([(x0 + 0.08, top), (x1 - 0.08, top), (x1 - 0.2, base), (x0 + 0.2, base)])
    cv.shape(m, col, bevel=0.03, depth=1.2)
    rm = Z()
    for i in range(1, 7):
        x = x0 + 0.08 + (x1 - x0 - 0.16) * i / 7.0
        rm = union(rm, line([(x, top + 0.02), (0.5 + (x - 0.5) * 0.7, base - 0.01)], 0.006, round_caps=False))
    cv.mul(rm * m, 0.25)
    for x in (0.43, 0.5, 0.57):
        jet = poly([(x - 0.014, top + 0.05), (x + 0.014, top + 0.05), (x + 0.03, base + 0.03), (x - 0.03, base + 0.03)], soft=2.0)
        cv.over('#ffffff', jet * 0.92)
    cv.over('#ffffff', ell(0.5, base + 0.02, 0.2, 0.035, soft=5.0) * 0.8)
    cv.shape(rect(x0 + 0.06, top - 0.025, x1 - 0.06, top + 0.012), lighten(col, 0.12), bevel=0.008)
    cv.shape(poly([(x0 - 0.05, base + 0.1), (x0 - 0.05, top - 0.12), (x0 + 0.1, top - 0.03), (x0 + 0.24, base + 0.1)], soft=1.5), rock, bevel=0.04, depth=1.3)
    cv.shape(poly([(x1 + 0.05, base + 0.1), (x1 + 0.05, top - 0.12), (x1 - 0.1, top - 0.03), (x1 - 0.24, base + 0.1)], soft=1.5), rock, bevel=0.04, depth=1.3)


def amphitheatre(cv, cx=0.5, cy=0.62, s=0.8, col=STONE, tiers=3):
    """Colosseum-style oval with arcaded tiers."""
    rx, ry = s / 2, s * 0.2
    h = s * 0.34
    back = ell(cx, cy - h, rx, ry)
    wallm = union(rect(cx - rx, cy - h, cx + rx, cy), ell(cx, cy, rx, ry))
    cv.shape(union(wallm, back), col, bevel=0.02)
    cv.shape(ell(cx, cy - h, rx * 0.86, ry * 0.8), darken(col, 0.4), bevel=0.02, depth=-1.0, shadow=0, gloss=0)
    cv.flat(ell(cx, cy - h + ry * 0.2, rx * 0.5, ry * 0.36), '#d9b77a', 0.9)
    am = Z()
    for t in range(tiers):
        y = cy - h * 0.86 + t * h * 0.34
        n = 9
        for i in range(n):
            u = -0.84 + 1.68 * i / (n - 1)
            x = cx + rx * u
            yy = y + ry * math.sqrt(max(0, 1 - u * u))
            w = rx * 0.06 * (0.5 + 0.5 * math.sqrt(max(0.05, 1 - u * u)))
            am = union(am, rect(x - w, yy, x + w, yy + h * 0.2), ell(x, yy, w))
    cv.mul(am * wallm, 0.62)


def cathedral(cv, cx=0.5, base=0.84, s=0.7, col=STONE, roofc=SLATE, glassc='#c04a8a'):
    w = s * 0.5
    cv.shape(rect(cx - w / 2, base - s * 0.5, cx + w / 2, base), col, bevel=0.016)
    cv.shape(poly([(cx - w / 2 - 0.01, base - s * 0.49), (cx, base - s * 0.74), (cx + w / 2 + 0.01, base - s * 0.49)]), roofc, bevel=0.02)
    for sx in (-1, 1):
        tower(cv, cx + sx * w * 0.66, base, s * 0.72, s * 0.15, col, roof='spire', roofcol=roofc, windows=2)
    cv.glow(ell(cx, base - s * 0.34, s * 0.085), glassc, 0.02, 0.5)
    cv.shape(ell(cx, base - s * 0.34, s * 0.085), glassc, bevel=0.012, gloss=0.7, shadow=0, outline=0.6)
    cv.shape(union(rect(cx - s * 0.06, base - s * 0.16, cx + s * 0.06, base), ell(cx, base - s * 0.16, s * 0.06)), '#3b2a25', bevel=0.006, shadow=0, gloss=0)


def palace(cv, cx=0.5, base=0.84, w=0.8, h=0.34, col=MARBLE, roofc='#3f6f9a', flag='#c0392b'):
    cv.shape(rect(cx - w / 2, base - h * 0.62, cx + w / 2, base), col, bevel=0.014)
    cv.shape(rect(cx - w * 0.2, base - h, cx + w * 0.2, base), lighten(col, 0.05), bevel=0.014)
    cv.shape(poly([(cx - w * 0.23, base - h + 0.006), (cx, base - h * 1.34), (cx + w * 0.23, base - h + 0.006)]), roofc, bevel=0.018)
    cv.shape(rect(cx - w / 2 - 0.012, base - h * 0.66, cx + w / 2 + 0.012, base - h * 0.58), roofc, bevel=0.008, shadow=0.15)
    wm = Z()
    for i in range(8):
        x = cx - w * 0.44 + i * w * 0.126
        if abs(x - cx) > w * 0.2:
            wm = union(wm, union(rect(x - 0.016, base - h * 0.44, x + 0.016, base - h * 0.2), ell(x, base - h * 0.44, 0.016)))
    for x in (cx - w * 0.11, cx + w * 0.11):
        wm = union(wm, union(rect(x - 0.018, base - h * 0.78, x + 0.018, base - h * 0.5), ell(x, base - h * 0.78, 0.018)))
    cv.over('#34405c', wm * 0.9)
    cv.shape(union(rect(cx - 0.035, base - h * 0.34, cx + 0.035, base), ell(cx, base - h * 0.34, 0.035)), '#4a3020', bevel=0.006, shadow=0, gloss=0)
    top = base - h * 1.34
    cv.shape(rect(cx - 0.004, top - 0.1, cx + 0.004, top + 0.01), '#3a3a3a', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(cx, top - 0.1), (cx + 0.09, top - 0.07), (cx, top - 0.04)]), flag, bevel=0.006, shadow=0)


def terraces(cv, y0=0.34, y1=0.96, n=6, col='#5fae5a', water='#8fd0e8'):
    """Stepped hillside terraces (rice paddies / hanging gardens)."""
    for i in range(n):
        ya = y0 + (y1 - y0) * i / n
        prof = ya + (noise(cv.rng, 2, 2)[0, :] - 0.5) * 0.10 + (XN[0, :] - 0.5) ** 2 * 0.25
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 0.8)
        c = mix(col, water, 0.5 if i % 2 else 0.0)
        cv.mul(shift(m, 0, -0.012) * (1 - m), 0.35)
        cv.over(vgrad(lighten(c, 0.2), darken(c, 0.2), ya, ya + (y1 - y0) / n), m)


def cave(cv, cx=0.5, base=0.86, s=0.6, rock='#7a6a5a', fire=True):
    """Rock face with a dark cave mouth and an optional hearth glow."""
    cv.shape(poly([(cx - s * 0.75, base), (cx - s * 0.62, base - s * 0.55), (cx - s * 0.25, base - s * 0.95), (cx + s * 0.2, base - s * 0.9),
                   (cx + s * 0.62, base - s * 0.5), (cx + s * 0.78, base)], soft=1.5), rock, bevel=0.05, depth=1.3)
    mouth = union(ell(cx, base - s * 0.3, s * 0.3, s * 0.32), rect(cx - s * 0.3, base - s * 0.3, cx + s * 0.3, base))
    cv.shape(mouth, '#120c0a', bevel=0.02, depth=-1.2, shadow=0, gloss=0, outline=0.6)
    if fire:
        cv.add('#ff9a2c', blur(mouth, 0.02) * mouth * 0.45)
        flame(cv, cx, base - 0.01, s * 0.26)


def telescope(cv, cx, base, s=0.5, col='#c9a14a', ang=-40):
    """Refracting telescope on a tripod."""
    tm = union(line([(cx, base - s * 0.5), (cx - s * 0.22, base)], 0.014), line([(cx, base - s * 0.5), (cx + s * 0.22, base)], 0.014), line([(cx, base - s * 0.5), (cx + s * 0.02, base)], 0.012))
    cv.shape(tm, WOOD, bevel=0.005, shadow=0.2, outline=0.4, ow=0.006)
    px, py = cx, base - s * 0.55
    cv.shape(rot(rrect(px - s * 0.42, py - s * 0.07, px + s * 0.36, py + s * 0.07, 0.01), ang, px, py), col, bevel=0.03, depth=1.5, gloss=0.7)
    cv.shape(rot(rrect(px + s * 0.3, py - s * 0.095, px + s * 0.46, py + s * 0.095, 0.01), ang, px, py), lighten(col, 0.15), bevel=0.03, depth=1.5, gloss=0.7)
    cv.shape(rot(rect(px - s * 0.5, py - s * 0.045, px - s * 0.4, py + s * 0.045), ang, px, py), darken(col, 0.3), bevel=0.012)


# December 2026: the statue is drawn by kit_people.py (same arguments, same size)
from kit_people import statue_robe as figure                     # noqa: E402,F401,F811
