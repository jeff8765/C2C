"""Horizons round 7 "Tapestry" - story-event pictures (256 px, `event` mode) for batch ZB.

Eighteen true episodes of the Song, the Scales, the Purse, the Arch, the Furrow and the Forge: the letters from
Kanesh, the secret glaze, Caracalla's citizens, the qanat diggers, the Ars Nova quarrel, horse against ox, Grotius in
his book chest, Swedish plate money, the talking tinfoil, Otis cutting his rope, the guano ships, Dunlop's air tyres,
the Moondog Coronation Ball, the Long Beach schools, the dwarf-wheat convoy, Skylab's littering fine, the two pizzas
and the leaking waste line.

People are drawn with `body()` / `hd()` of icons_r4_qa (jointed figure + cartoon head) through `man()` below.

Render:   PAINT_MODE=event python icons_r7_zb.py [ids]   -> out/event/<id>.png, out/r7_zb_event_<n>.png (8 per sheet)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import icons_r4_qa as QA
from icons_r4_qa import (body, hd, arm_draw, sline, spoly, ellp, cr, arcpts, rp, steam, motion, shp, glasses,
                         drop_m, cattle, INK, EYEW)
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, thin, rim, bez, sag, sparkles, sqship, jar

ICONS = {}

# extra faces (added to the shared expression table at run time only)
QA.EXPR.update({
    'sly':   ('dot', 'angry', 'flat'),
    'rage':  ('dot', 'angry', 'shout'),
    'stern': ('lid', 'angry', 'flat'),
    'sing':  ('closed', 'up', 'shout'),
    'gasp':  ('wide', 'high', 'O'),
    'frown': ('dot', 'worry', 'frown'),
    'shoutw': ('wide', 'high', 'shout'),
})


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== small helpers
def rr(x0, y0, x1, y1, soft=0.6):
    return rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), soft)


def rrr(x0, y0, x1, y1, rad, soft=0.6):
    return rrect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), rad, soft)


def _hash(a, b):
    h = np.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return h - np.floor(h)


def bricks(cv, m, bw=0.05, bh=0.022, mort='#2a1810', a=0.45, var=0.18, ox=0.0, oy=0.0):
    """Running-bond brick texture inside mask m."""
    row = np.floor((YN - oy) / bh)
    xx = XN - ox + (row % 2) * bw * 0.5
    col = np.floor(xx / bw)
    fx = xx / bw - col
    fy = (YN - oy) / bh - row
    mx = np.clip((0.07 - np.minimum(fx, 1 - fx)) / 0.035, 0, 1)
    my = np.clip((0.12 - np.minimum(fy, 1 - fy)) / 0.06, 0, 1)
    mortar = np.maximum(mx, my)
    cv.mul(m * _hash(row, col) * var * (1 - mortar))
    cv.over(mort, m * mortar * a)


def planks(cv, m, y0, y1, n, col='#000000', a=0.25, w=0.003, vertical=False, x0=None, x1=None):
    ls = []
    for k in range(1, n):
        t = k / float(n)
        if vertical:
            x = x0 + (x1 - x0) * t
            ls.append(((x, y0), (x, y1)))
        else:
            y = y0 + (y1 - y0) * t
            ls.append(((XMIN - 0.1, y), (XMAX + 0.1, y)))
    cv.over(col, lines(ls, w) * m * a)


def cobbles(cv, y0, y1, col='#8a8680', gap='#3a3834', rng=None, x0=None, x1=None):
    """Perspective cobbles from y0 (far, small) to y1 (near, big)."""
    x0 = XMIN - 0.05 if x0 is None else x0
    x1 = XMAX + 0.05 if x1 is None else x1
    cv.over(gap, band(y0, y1 + 0.1) * hmask(x0 - 0.001, x0) * (1 - hmask(x1, x1 + 0.001)))
    es = []
    y = y0
    while y < y1 + 0.05:
        t = (y - y0) / max(1e-3, (y1 - y0))
        rx, ry = 0.012 + 0.03 * t, 0.006 + 0.014 * t
        off = rng.random() * rx * 2
        x = x0 - off
        while x < x1 + rx:
            es.append((x + (rng.random() - 0.5) * rx * 0.3, y, rx * (0.8 + 0.2 * rng.random()), ry * 0.9))
            x += rx * 2.15
        y += ry * 2.05
    m = ells(es) * band(y0, y1 + 0.1)
    cv.shape(m, col, bevel=0.006, gloss=0.35, shadow=0, outline=0.3, ow=0.004)
    cv.mul(m * np.clip(noise(rng, 40, 2) - 0.4, 0, 1), 0.4)


def wheel(cv, cx, cy, r, col='#5a3a20', spokes=10, w=None, tyre=None, tw=0.0, ry=None, hub='#3a2a1a', sh=0.3, ol=0.5):
    ry = ry or r
    w = w or r * 0.14
    if tyre:
        cv.shape(ring(cx, cy, r + tw * 0.35, ry + tw * 0.35, tw), tyre, bevel=tw * 0.5, gloss=0.5, shadow=sh, outline=ol, ow=0.005)
    sp = lines([((cx, cy), (cx + r * 0.95 * math.cos(a), cy + ry * 0.95 * math.sin(a)))
                for a in np.linspace(0, 2 * math.pi, spokes, endpoint=False)], max(0.003, w * 0.45))
    cv.shape(sp, col, bevel=0.002, gloss=0.2, shadow=0 if tyre else 0.15, outline=0.4 * ol, ow=0.004)
    cv.shape(ring(cx, cy, r, ry, w), col, bevel=w * 0.4, gloss=0.3, shadow=0 if tyre else sh, outline=ol, ow=0.005)
    cv.shape(ell(cx, cy, max(r * 0.17, 0.006), max(ry * 0.17, 0.006)), hub, bevel=0.003, gloss=0.4, shadow=0, outline=ol, ow=0.004)


def hat(cv, hx, hy, hr, kind, col='#1e1c20', d=1, bandc=None):
    """Headgear drawn on top of an hd() head: top, cap (peaked police), flat, fedora, fire, morion, maid, akubra,
    turban, coif, skull."""
    sg = 1 if d >= 0 else -1
    S = lambda m, c, b=0.25, g=0.35: cv.shape(m, c, bevel=hr * b, gloss=g, shadow=0.15, outline=0.5, ow=0.004)
    if kind == 'top':
        crown = union(rect(hx - 0.7 * hr, hy - 2.0 * hr, hx + 0.7 * hr, hy - 0.6 * hr), ell(hx, hy - 2.0 * hr, 0.7 * hr, 0.13 * hr))
        S(ell(hx, hy - 0.6 * hr, 1.28 * hr, 0.2 * hr), col, 0.1, 0.4)
        S(crown, col, 0.25, 0.5)
        cv.over(bandc or lighten(col, 0.12), crown * band(hy - 0.88 * hr, hy - 0.66 * hr) * 0.9)
    elif kind == 'cap':
        crown = union(ellp(hx - sg * 0.08 * hr, hy - 0.86 * hr, 1.15 * hr, 0.3 * hr, -sg * 5),
                      rect(hx - 0.86 * hr, hy - 0.85 * hr, hx + 0.86 * hr, hy - 0.42 * hr))
        S(crown, col, 0.2, 0.4)
        cv.over('#141418', crown * band(hy - 0.62 * hr, hy - 0.42 * hr) * 0.85)
        S(ellp(hx + sg * 0.72 * hr, hy - 0.4 * hr, 0.55 * hr, 0.13 * hr, sg * 8), '#141416', 0.08, 0.7)
        S(ell(hx + sg * 0.15 * hr, hy - 0.72 * hr, 0.16 * hr), '#e8c050', 0.08, 0.7)
    elif kind == 'flat':
        S(union(ellp(hx + sg * 0.1 * hr, hy - 0.62 * hr, 1.12 * hr, 0.45 * hr, -sg * 6) * band(-1, hy - 0.36 * hr),
                ellp(hx + sg * 0.85 * hr, hy - 0.42 * hr, 0.5 * hr, 0.13 * hr, sg * 10)), col, 0.25, 0.25)
    elif kind == 'fedora':
        S(ellp(hx, hy - 0.55 * hr, 1.55 * hr, 0.24 * hr, -sg * 4), col, 0.1, 0.3)
        crown = spoly([(hx - 0.78 * hr, hy - 0.55 * hr), (hx - 0.68 * hr, hy - 1.35 * hr), (hx, hy - 1.22 * hr),
                       (hx + 0.68 * hr, hy - 1.38 * hr), (hx + 0.78 * hr, hy - 0.55 * hr)], 4)
        S(crown, col, 0.3, 0.3)
        cv.over(bandc or darken(col, 0.45), crown * band(hy - 0.82 * hr, hy - 0.6 * hr) * 0.9)
    elif kind == 'fire':
        S(ellp(hx - sg * 0.45 * hr, hy - 0.38 * hr, 1.65 * hr, 0.22 * hr, sg * 6), col, 0.1, 0.5)
        S(ell(hx - sg * 0.05 * hr, hy - 0.6 * hr, 1.0 * hr, 0.92 * hr) * band(-1, hy - 0.4 * hr), col, 0.35, 0.6)
        S(rrect(hx + sg * 0.2 * hr - 0.3 * hr, hy - 1.25 * hr, hx + sg * 0.2 * hr + 0.3 * hr, hy - 0.62 * hr, 0.1 * hr), '#e8c050', 0.1, 0.6)
    elif kind == 'morion':
        S(poly([(hx - 1.5 * hr, hy - 1.0 * hr), (hx - 0.9 * hr, hy - 0.42 * hr), (hx + 0.9 * hr, hy - 0.42 * hr),
                (hx + 1.5 * hr, hy - 1.0 * hr), (hx + 0.9 * hr, hy - 0.6 * hr), (hx - 0.9 * hr, hy - 0.6 * hr)]), col, 0.1, 0.6)
        S(union(ell(hx, hy - 0.62 * hr, 0.92 * hr, 0.85 * hr) * band(-1, hy - 0.5 * hr),
                ellp(hx, hy - 1.32 * hr, 0.6 * hr, 0.36 * hr) * band(-1, hy - 1.2 * hr)), col, 0.35, 0.7)
    elif kind == 'maid':
        m = union(ell(hx - sg * 0.28 * hr, hy - 0.5 * hr, 0.98 * hr, 0.72 * hr) * band(-1, hy - 0.32 * hr),
                  ell(hx - sg * 0.62 * hr, hy - 0.05 * hr, 0.48 * hr, 0.62 * hr))
        S(m, '#f6f4ee', 0.3, 0.3)
        cv.over('#c8c4bc', line(arcpts(hx - sg * 0.28 * hr, hy - 0.5 * hr, 0.7 * hr, 0.5 * hr, 200, 320, 8), 0.06 * hr) * m * 0.6)
    elif kind == 'akubra':
        S(ellp(hx, hy - 0.58 * hr, 1.85 * hr, 0.28 * hr, -sg * 4), col, 0.12, 0.25)
        crown = spoly([(hx - 0.8 * hr, hy - 0.6 * hr), (hx - 0.7 * hr, hy - 1.42 * hr), (hx, hy - 1.28 * hr),
                       (hx + 0.7 * hr, hy - 1.42 * hr), (hx + 0.8 * hr, hy - 0.6 * hr)], 4)
        S(crown, col, 0.3, 0.25)
        cv.over(darken(col, 0.5), crown * band(hy - 0.85 * hr, hy - 0.65 * hr) * 0.9)
    elif kind == 'turban':
        m = union(ell(hx - sg * 0.05 * hr, hy - 0.6 * hr, 1.12 * hr, 0.72 * hr) * band(-1, hy - 0.22 * hr))
        S(m, col, 0.35, 0.2)
        cv.mul(m * lines([[(hx - 1.1 * hr, hy - 0.4 * hr), (hx + 1.1 * hr, hy - 0.95 * hr)],
                          [(hx - 1.1 * hr, hy - 0.8 * hr), (hx + 1.0 * hr, hy - 0.3 * hr)]], 0.06 * hr), 0.25)
    elif kind == 'coif':
        S(union(ell(hx - sg * 0.1 * hr, hy - 0.35 * hr, 1.12 * hr, 0.95 * hr) * band(-1, hy - 0.32 * hr),
                ell(hx - sg * 0.55 * hr, hy + 0.1 * hr, 0.6 * hr, 0.8 * hr)), col, 0.35, 0.2)
    elif kind == 'skull':
        S(ell(hx - sg * 0.05 * hr, hy - 0.55 * hr, 0.9 * hr, 0.55 * hr) * band(-1, hy - 0.5 * hr), col, 0.25, 0.4)


def man(cv, x, base, s, d=1, cloth='#8a5a3a', skin='#d8a07a', legc=None, shoe='#2a2018', arms=(None, None), legs='stand',
        robe=None, robec=None, expr='calm', hair='short', hairc='#2a1a10', beard=None, beardc='#3a2a1a', hat_=None, hatc='#2a2a30',
        cap=None, capc='#1e1c20', look=(0.0, 0.0), lean=0.0, sleeve=0.5, tilt=0.0, nose=0.0, blush=0.0, hr=0.09, sw=0.27,
        hw=0.22, sh=0.3, ol=0.5, hdd=None, neck_up=0.0):
    """Standing (or bust) figure.  Arm / leg points are (u, v) in units of s: u forward along d, v up from base.
    The shoulder sits near (+-0.04, 0.64).  legs: 'stand', 'walk', 'brace', None or explicit point lists."""
    dd = d if d else 1
    p = lambda u, v: (x + dd * u * s, base - v * s)
    hip = p(0.0, 0.37)
    neck = p(lean, 0.67 + neck_up)
    hc = p(lean * 1.2, 0.775 + neck_up)
    if legs == 'stand':
        L = ([p(-0.03, 0.19), p(-0.04, 0.0)], [p(0.03, 0.19), p(0.05, 0.0)])
    elif legs == 'walk':
        L = ([p(-0.05, 0.19), p(-0.13, 0.0)], [p(0.08, 0.2), p(0.13, 0.0)])
    elif legs == 'brace':
        L = ([p(-0.1, 0.19), p(-0.21, 0.0)], [p(0.08, 0.19), p(0.15, 0.0)])
    elif legs is None:
        L = (None, None)
    else:
        L = tuple([p(*q) for q in l] if l else None for l in legs)
    A = tuple([p(*q) for q in a] if a else None for a in arms)
    R = None
    if robe is not None:
        R = [p(-0.13, 0.46), p(0.13, 0.46), p(0.17, robe), p(-0.17, robe)]
    b = body(cv, neck, hip, s, d, arms=A, legs=L, cloth=cloth, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve, robe=R,
             robec=robec, sw=sw, hw=hw, head=hc, sh=sh, ol=ol)
    hm = hd(cv, hc[0], hc[1], hr * s, skin, d=(d if hdd is None else hdd), expr=expr, hair=hair, hairc=hairc, beard=beard,
            beardc=beardc, look=look, tilt=tilt, nose=nose, blush=blush, hat=hat_, hatc=hatc)
    if cap:
        hat(cv, hc[0], hc[1], hr * s, cap, capc, d if hdd is None else hdd)
    b['head'] = (hc[0], hc[1], hr * s)
    b['hm'] = hm
    b['p'] = p
    return b


def scarf(cv, b, col, d=1):
    """Cloth tied over nose and mouth of a man() head."""
    hx, hy, hr = b['head']
    sg = 1 if d >= 0 else -1
    m = poly([(hx - sg * 0.55 * hr, hy + 0.0 * hr), (hx + sg * 1.08 * hr, hy + 0.05 * hr), (hx + sg * 1.0 * hr, hy + 0.65 * hr),
              (hx + sg * 0.2 * hr, hy + 0.95 * hr), (hx - sg * 0.6 * hr, hy + 0.55 * hr)]) * ell(hx, hy, 1.12 * hr, 1.15 * hr)
    cv.shape(m, col, bevel=hr * 0.2, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    cv.shape(sline([(hx - sg * 0.6 * hr, hy + 0.2 * hr), (hx - sg * 1.1 * hr, hy + 0.45 * hr), (hx - sg * 1.25 * hr, hy + 0.85 * hr)], 0.18 * hr),
             col, bevel=0.003, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)


def donkey(cv, cx, base, s, d=1, col='#2a2622', load=True, bale='#ece0c0', haze=0.0, hazec='#c8a8a8'):
    f = lambda u: cx + d * u * s
    y = lambda v: base - v * s
    allm = []
    far = lines([((f(-0.24), y(0.45)), (f(-0.25), y(0.02))), ((f(0.2), y(0.45)), (f(0.22), y(0.02)))], s * 0.065)
    cv.shape(far, darken(col, 0.25), bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5, ow=0.004)
    near = lines([((f(-0.31), y(0.45)), (f(-0.33), y(0.02))), ((f(0.27), y(0.45)), (f(0.25), y(0.02)))], s * 0.07)
    tail = sline([(f(-0.36), y(0.6)), (f(-0.42), y(0.46)), (f(-0.43), y(0.3))], s * 0.035)
    bm = spoly([(f(-0.38), y(0.6)), (f(-0.12), y(0.67)), (f(0.16), y(0.65)), (f(0.3), y(0.6)), (f(0.33), y(0.46)),
                (f(0.1), y(0.38)), (f(-0.2), y(0.38)), (f(-0.4), y(0.46))], 5)
    neck = spoly([(f(0.14), y(0.6)), (f(0.3), y(0.46)), (f(0.44), y(0.72)), (f(0.4), y(0.88)), (f(0.3), y(0.82))], 5)
    head = ellp(f(0.49), y(0.73), s * 0.16, s * 0.075, d * 42)
    m = union(near, tail, bm, neck, head)
    cv.shape(m, col, bevel=s * 0.06, gloss=0.25, shadow=0.3, outline=0.55, ow=0.005)
    ears = union(ellp(f(0.37), y(0.94), s * 0.035, s * 0.11, -d * 22), ellp(f(0.42), y(0.95), s * 0.032, s * 0.1, d * 2))
    cv.shape(ears, col, bevel=s * 0.02, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    cv.over('#a49a90', ellp(f(0.57), y(0.64), s * 0.06, s * 0.05, d * 40) * head)
    cv.over('#8a8078', ellp(f(-0.02), y(0.41), s * 0.22, s * 0.04) * bm * 0.7)
    cv.over('#b0a89e', ring(f(0.45), y(0.79), s * 0.025, s * 0.025, s * 0.012))
    cv.over('#0c0a08', ell(f(0.45), y(0.79), s * 0.014))
    cv.shape(sline([(f(0.24), y(0.66)), (f(0.34), y(0.82)), (f(0.39), y(0.89))], s * 0.04), '#141210', bevel=0.002, gloss=0.1, shadow=0, outline=0.3, ow=0.003)
    if load:
        bl = rrr(f(-0.25), y(0.84), f(0.12), y(0.44), s * 0.07)
        cv.shape(bl, bale, bevel=s * 0.06, gloss=0.15, shadow=0.3, outline=0.55, ow=0.005)
        cv.mul(bl * lines([((f(-0.13), y(0.86)), (f(-0.13), y(0.43))), ((f(0.0), y(0.86)), (f(0.0), y(0.43)))], s * 0.025), 0.35)
        cv.mul(bl * np.clip((noise(cv.rng, 120, 1) - 0.4) * 2, 0, 1), 0.12)
        ing = union(rrr(f(-0.2), y(0.93), f(-0.04), y(0.85), s * 0.015), rrr(f(-0.02), y(0.93), f(0.1), y(0.85), s * 0.015))
        cv.shape(ing, '#a8aab0', bevel=s * 0.02, gloss=0.6, shadow=0.2, outline=0.5, ow=0.004)
        m = union(m, bl, ing)
    if haze:
        cv.over(hazec, union(m, ears, far) * haze)
    return m


def horse(cv, cx, base, s, d=1, col='#8a5a34', mane='#2a1a10', collar=True, sock='#f0e8dc'):
    """Draught horse leaning into its collar.  Returns the point where the traces leave the collar."""
    f = lambda u: cx + d * u * s
    y = lambda v: base - v * s
    far = union(sline([(f(-0.28), y(0.52)), (f(-0.34), y(0.3)), (f(-0.32), y(0.1)), (f(-0.38), y(0.02))], s * 0.08),
                sline([(f(0.24), y(0.5)), (f(0.28), y(0.26)), (f(0.32), y(0.02))], s * 0.075))
    cv.shape(far, darken(col, 0.25), bevel=s * 0.02, gloss=0.2, shadow=0.25, outline=0.5, ow=0.005)
    near = union(sline([(f(-0.2), y(0.5)), (f(-0.3), y(0.28)), (f(-0.4), y(0.1)), (f(-0.48), y(0.02))], s * 0.085),
                 sline([(f(0.3), y(0.5)), (f(0.38), y(0.3)), (f(0.36), y(0.14)), (f(0.44), y(0.04))], s * 0.08))
    tail = sline([(f(-0.38), y(0.66)), (f(-0.47), y(0.52)), (f(-0.47), y(0.3))], s * 0.07)
    bm = spoly([(f(-0.4), y(0.66)), (f(-0.2), y(0.75)), (f(0.08), y(0.7)), (f(0.28), y(0.76)), (f(0.38), y(0.64)),
                (f(0.35), y(0.47)), (f(0.1), y(0.44)), (f(-0.2), y(0.46)), (f(-0.42), y(0.53))], 5)
    neck = spoly([(f(0.18), y(0.74)), (f(0.34), y(0.94)), (f(0.46), y(1.0)), (f(0.53), y(0.94)), (f(0.44), y(0.72)), (f(0.38), y(0.56))], 5)
    head = spoly([(f(0.44), y(1.03)), (f(0.55), y(0.99)), (f(0.68), y(0.82)), (f(0.67), y(0.75)), (f(0.6), y(0.74)),
                  (f(0.5), y(0.86)), (f(0.42), y(0.93))], 4)
    m = union(near, bm, neck, head)
    cv.shape(tail, mane, bevel=s * 0.03, gloss=0.3, shadow=0.25, outline=0.5, ow=0.005)
    cv.shape(m, col, bevel=s * 0.07, gloss=0.3, shadow=0.3, outline=0.55, ow=0.006)
    cv.over(sock, union(*[ell(px, y(0.06), s * 0.05, s * 0.06) for px in (f(-0.46), f(0.43))]) * near)
    cv.shape(union(ellp(f(0.45), y(1.07), s * 0.025, s * 0.06, d * 15), ellp(f(0.49), y(1.06), s * 0.025, s * 0.055, d * 30)),
             col, bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    cv.shape(sline([(f(0.22), y(0.8)), (f(0.33), y(0.95)), (f(0.43), y(1.03)), (f(0.5), y(1.04))], s * 0.06), mane,
             bevel=s * 0.02, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    cv.over(lighten(col, 0.25), ellp(f(0.64), y(0.78), s * 0.04, s * 0.03, d * 40) * head * 0.6)
    cv.over('#0c0806', ell(f(0.52), y(0.92), s * 0.018))
    hitch = (f(0.32), y(0.62))
    if collar:
        cm = sline([(f(0.3), y(0.86)), (f(0.33), y(0.72)), (f(0.43), y(0.56))], s * 0.11)
        cv.shape(cm, '#5a3018', bevel=s * 0.04, gloss=0.35, shadow=0.25, outline=0.55, ow=0.005)
        cv.shape(sline([(f(0.34), y(0.9)), (f(0.37), y(0.72)), (f(0.45), y(0.58))], s * 0.025), '#d8b050', bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
        cv.shape(sline([(f(0.5), y(0.86)), (f(0.38), y(0.86))], s * 0.02), '#3a2010', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    return hitch


def plough(cv, x, base, s, d=1, wood='#7a5230', iron='#3a3a3e'):
    """Heavy wheeled plough; x = front (wheels), the body trails behind toward -d.  Returns the hitch point."""
    f = lambda u: x + d * u * s
    y = lambda v: base - v * s
    cv.shape(ellp(f(-0.5), y(0.02), s * 0.26, s * 0.04), '#4a2e1a', bevel=s * 0.03, gloss=0.2, shadow=0.1, outline=0.4)
    wheel(cv, f(0.04), y(0.17), s * 0.15, wood, 8, sh=0.2)
    beam = line([(f(0.06), y(0.22)), (f(-0.62), y(0.16))], s * 0.05)
    cv.shape(beam, wood, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(poly([(f(-0.36), y(0.18)), (f(-0.3), y(0.18)), (f(-0.36), y(-0.02)), (f(-0.4), y(-0.02))]), iron, bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(spoly([(f(-0.42), y(0.16)), (f(-0.66), y(0.18)), (f(-0.7), y(0.06)), (f(-0.5), y(0.0))], 4), iron, bevel=s * 0.03, gloss=0.6, shadow=0.25, outline=0.55)
    hm = union(line([(f(-0.6), y(0.12)), (f(-0.9), y(0.44))], s * 0.035), line([(f(-0.56), y(0.14)), (f(-0.84), y(0.48))], s * 0.035))
    cv.shape(hm, wood, bevel=0.003, gloss=0.3, shadow=0.3, outline=0.55, ow=0.005)
    wheel(cv, f(0.0), y(0.15), s * 0.15, lighten(wood, 0.1), 8, sh=0.3)
    return (f(0.08), y(0.2))


def truck(cv, cx, base, s, d=1, col='#6e6c3e', sacks='#e2d6b4', lights=True, dust=True):
    """1960s bonneted lorry loaded with sacks, side view facing d."""
    f = lambda u: cx + d * u * s
    y = lambda v: base - v * s
    if dust:
        dm = ells([(f(-0.6 - 0.12 * k), y(0.12 + 0.05 * k), s * (0.16 + 0.05 * k), s * (0.1 + 0.04 * k)) for k in range(4)], soft=2.0)
        cv.over('#d8b888', blur(dm, s * 0.06) * 0.45)
    cv.shape(rr(f(-0.52), y(0.14), f(0.5), y(0.2)), '#2a2824', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    bed = rr(f(-0.54), y(0.2), f(0.04), y(0.44))
    load = ells([(f(-0.46 + 0.11 * i + 0.05 * (j % 2)), y(0.47 + 0.09 * j), s * 0.075, s * 0.05) for j in range(3) for i in range(5 - j)])
    cv.shape(load * band(-1, y(0.42)), sacks, bevel=s * 0.03, gloss=0.2, shadow=0.2, outline=0.55, ow=0.004)
    cv.shape(bed, darken(col, 0.1), bevel=s * 0.02, gloss=0.25, shadow=0.3, outline=0.55)
    cv.mul(bed * lines([((f(-0.54), y(0.28)), (f(0.04), y(0.28))), ((f(-0.54), y(0.36)), (f(0.04), y(0.36)))], s * 0.008), 0.35)
    cab = spoly([(f(0.05), y(0.2)), (f(0.05), y(0.64)), (f(0.22), y(0.66)), (f(0.3), y(0.44)), (f(0.31), y(0.2))], 3)
    bon = union(rrr(f(0.28), y(0.44), f(0.52), y(0.2), s * 0.05), ellp(f(0.42), y(0.21), s * 0.12, s * 0.09) * band(-1, y(0.2)))
    cv.shape(bon, col, bevel=s * 0.04, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(cab, col, bevel=s * 0.04, gloss=0.4, shadow=0.3, outline=0.55)
    win = poly([(f(0.09), y(0.6)), (f(0.21), y(0.61)), (f(0.27), y(0.46)), (f(0.09), y(0.46))])
    cv.shape(win, '#c8d8d8', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(rr(f(0.5), y(0.42), f(0.53), y(0.22)), '#3a3a34', bevel=0.002, shadow=0, outline=0.4)
    for u in (-0.36, 0.36):
        wheel(cv, f(u), y(0.12), s * 0.12, '#2a2826', 6, tyre='#141414', tw=s * 0.05, hub='#8a8a80', sh=0.25)
    if lights:
        lx, ly = f(0.53), y(0.33)
        cv.glow(ell(lx, ly, s * 0.03), '#ffe8a0', s * 0.25, 0.9)
        cv.add('#fff6d0', ell(lx, ly, s * 0.025))


# ============================================================== scenes
def tablet(cv, cx, cy, w, h, ang=0.0, col='#c49a64', rows=5):
    """Clay tablet with rows of wedge marks (strokes only, no signs that could read as letters)."""
    m = rot(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) * 0.25), ang, cx, cy)
    cv.shape(m, col, bevel=min(w, h) * 0.3, gloss=0.3, shadow=0.3, outline=0.55, ow=0.004)
    wm = Z()
    for r_ in range(rows):
        yy = cy - h * 0.36 + h * 0.72 * r_ / max(1, rows - 1)
        x_ = cx - w * 0.36
        k = 0
        while x_ < cx + w * 0.36:
            L = w * (0.05 + 0.04 * ((r_ * 7 + k * 3) % 3))
            wm = union(wm, poly([(x_, yy - h * 0.035), (x_ + L, yy), (x_, yy + h * 0.035)]))
            x_ += L + w * 0.05
            k += 1
    cv.over('#5a3a1e', rot(wm, ang, cx, cy) * m * 0.85)
    return m


# -------------------------------------------------------------- 1. letters from Kanesh
@reg
def hz_zb_letters_from_kanesh():
    cv = Canvas(7101)
    cv.fill(vgrad('#1c2856', '#e89a66', 0.0, 0.6))
    cv.add('#ffcf98', rmask(0.85, 0.6, 0.55) ** 2 * 0.55)
    sparkles(cv, 22, XMIN, 0.03, XMAX, 0.22, '#ffffff', 0.0015, 0.0032, a=0.7, glow=0.2)
    moon = sub(ell(0.8, 0.13, 0.034), ell(0.815, 0.12, 0.031))
    cv.glow(moon, '#fff0c8', 0.03, 0.6)
    cv.over('#fff4dc', moon)
    K.hills(cv, 0.6, '#6a5a72', 0.02, seed_scale=3, soft=1.5)
    cv.over(vgrad('#b08860', '#6a4a30', 0.6, 1.0), band(0.6, 1.1))
    cv.mul(band(0.6, 1.1) * np.clip(noise(cv.rng, 30, 2) - 0.45, 0, 1), 0.3)
    # a far stepped temple tower behind the wall
    zig = union(*[rect(-0.05 + 0.025 * k, 0.17, 0.17 - 0.025 * k, 0.4) * band(0.2 + 0.04 * (3 - k), 1) for k in range(4)])
    cv.shape(zig, '#a08070', bevel=0.006, gloss=0.1, shadow=0.1, outline=0.3)
    cv.over('#8a7088', zig * 0.35)
    # houses peeking over the wall
    hs = rects([(0.1, 0.33, 0.18, 0.4), (0.61, 0.31, 0.69, 0.4), (0.66, 0.34, 0.74, 0.4), (-0.12, 0.32, -0.04, 0.4)])
    cv.shape(hs, '#b8906a', bevel=0.005, gloss=0.1, shadow=0.2, outline=0.4)
    # the town wall and its gate towers
    wall = union(rect(XMIN - 0.05, 0.39, 0.82, 0.62), rects([(x, 0.37, x + 0.022, 0.39) for x in np.arange(XMIN, 0.82, 0.04)]))
    cv.shape(wall, vgrad('#d4ac7c', '#a07852', 0.37, 0.62), bevel=0.01, gloss=0.15, shadow=0.3)
    bricks(cv, wall, 0.04, 0.018, '#6a4a30', 0.3, 0.12)
    for (x0, x1) in ((0.04, 0.13), (0.25, 0.36), (0.48, 0.59), (0.76, 0.84)):
        tw = union(rect(x0, 0.29, x1, 0.62), rects([(x, 0.265, x + 0.022, 0.29) for x in np.arange(x0, x1 - 0.01, 0.036)]))
        cv.shape(tw, vgrad('#dcb486', '#a87e56', 0.27, 0.62), bevel=0.012, gloss=0.2, shadow=0.35)
        bricks(cv, tw, 0.04, 0.018, '#6a4a30', 0.3, 0.12)
        cv.over('#3a2414', rect((x0 + x1) / 2 - 0.008, 0.33, (x0 + x1) / 2 + 0.008, 0.37))
    cv.add('#ffb070', band(0.29, 0.62) * hmask(0.3, 0.95) * 0.12)
    gate = union(rect(0.375, 0.47, 0.465, 0.62), ell(0.42, 0.47, 0.045, 0.05))
    cv.shape(gate, '#2a1a10', bevel=0.0, depth=-1, shadow=0, outline=0.6)
    cv.glow(ell(0.42, 0.56, 0.02), '#ffb050', 0.05, 0.8)
    cv.add('#ffcf80', ell(0.42, 0.56, 0.006))
    # road from the gate
    road = poly([(0.37, 0.62), (0.47, 0.62), (XMAX + 0.05, 0.7), (XMAX + 0.05, 0.84)])
    cv.over('#c8a274', road * 0.75)
    # the caravan arriving, led in by its driver
    man(cv, 0.49, 0.655, 0.17, d=-1, cloth='#8a3a2a', skin='#a86a44', arms=([(-0.02, 0.5), (0.0, 0.36)], [(0.14, 0.52), (0.26, 0.6)]),
        legs='walk', robe=0.12, expr='calm', hair='short', beard='full', beardc='#2a1a10', sh=0.2)
    cv.shape(line([(0.45, 0.555), (0.4, 0.66)], 0.005), '#5a3a1a', bevel=0, shadow=0, outline=0.3, ow=0.003)
    for (x, b, s) in ((0.95, 0.75, 0.23), (0.76, 0.715, 0.2), (0.59, 0.685, 0.17)):
        donkey(cv, x, b, s, d=-1, haze=0.05)
    # the ground loom in the foreground
    lx0 = 0.44
    loom = poly([(lx0 + 0.03, 0.835), (lx0 + 0.53, 0.82), (lx0 + 0.58, 0.975), (lx0 - 0.02, 0.99)])
    cv.mul(blur(shift(loom, 0.01, 0.015), 0.01), 0.35)
    cloth = poly([(lx0 + 0.0, 0.905), (lx0 + 0.55, 0.89), (lx0 + 0.58, 0.975), (lx0 - 0.02, 0.99)])
    cv.shape(cloth, '#efe4c6', bevel=0.008, gloss=0.15, shadow=0, outline=0.45)
    cv.over('#2a5a9a', cloth * band(0.925, 0.94) * 0.9)
    cv.over('#a83a2a', cloth * band(0.955, 0.965) * 0.9)
    cv.mul(cloth * np.clip(np.sin(XN * 520) * 0.5 + 0.5, 0, 1), 0.08)
    warp = lines([((lx0 + 0.03 + 0.5 * t, 0.835 - 0.015 * t), (lx0 + 0.0 + 0.55 * t, 0.905 - 0.015 * t)) for t in np.linspace(0.02, 0.98, 30)], 0.0025)
    cv.over('#f4ecd6', warp * 0.85)
    beams = union(line([(lx0 + 0.01, 0.835), (lx0 + 0.55, 0.82)], 0.012), line([(lx0 - 0.03, 0.905), (lx0 + 0.58, 0.888)], 0.01))
    cv.shape(beams, '#7a4a26', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(ells([(lx0 + 0.01, 0.836, 0.008, 0.008)]), '#5a3418', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(line([(lx0 + 0.08, 0.875), (lx0 + 0.42, 0.865)], 0.008), '#a07040', bevel=0.003, gloss=0.4, shadow=0.25, outline=0.5)
    # the weaver reading the letter
    sk = '#c08058'
    x, base, s = 0.22, 0.975, 0.56
    hip = (x, base - s * 0.13)
    neck = (x + s * 0.02, base - s * 0.5)
    hc = (x + s * 0.04, base - s * 0.6)
    cv.shape(rect(0.13, 0.93, 0.27, 0.975), '#6a4428', bevel=0.006, gloss=0.3, shadow=0.35)
    b = body(cv, neck, hip, s, 1, arms=([(0.27, 0.79), (0.325, 0.725)], [(0.245, 0.8), (0.315, 0.745)]),
             legs=([(0.36, 0.86), (0.36, 0.97)], [(0.34, 0.87), (0.34, 0.975)]), cloth='#a8402c', skin=sk, shoe='#5a3a20', sleeve=0.55,
             robe=[(0.16, 0.84), (0.26, 0.8), (0.38, 0.85), (0.39, 0.95), (0.3, 0.97), (0.16, 0.95)], head=hc, leg_front=False)
    hd(cv, hc[0], hc[1], s * 0.1, sk, d=1, expr='frown', hair='long', hairc='#1e1410', hat='headband', hatc='#d8a838', look=(1, 0.4))
    # broken clay envelope in her lap, the letter in her hands
    env = rot(rrect(0.19, 0.84, 0.27, 0.89, 0.015), -15, 0.23, 0.865)
    cv.shape(env, '#a87e4c', bevel=0.012, gloss=0.25, shadow=0.3, outline=0.55)
    cv.mul(env * lines([((0.18, 0.84 + 0.01 * k), (0.28, 0.85 + 0.01 * k)) for k in range(4)], 0.003), 0.3)
    tablet(cv, 0.335, 0.7, 0.064, 0.082, -8, '#c8a06c', 6)
    cv.shape(ell(0.32, 0.738, 0.011, 0.009), darken(sk, 0.1), bevel=0.004, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    cv.shape(ell(0.355, 0.74, 0.011, 0.009), sk, bevel=0.004, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    # her oil lamp
    lamp = union(ellp(0.1, 0.95, 0.035, 0.014), poly([(0.12, 0.945), (0.15, 0.935), (0.145, 0.955)]))
    cv.shape(lamp, '#9a6a3e', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.glow(ell(0.145, 0.92, 0.012), '#ffb050', 0.12, 0.7)
    cv.over('#fff0b0', drop_m(0.145, 0.925, 0.007, -90))
    cv.add('#ffb070', rmask(0.25, 0.8, 0.35) * 0.2)
    return fin(cv)


# -------------------------------------------------------------- 2. the secret glaze
@reg
def hz_zb_secret_glaze():
    cv = Canvas(7102)
    cv.fill(vgrad('#3a2416', '#7a5236', 0.0, 0.76))
    cv.mul(np.clip(noise(cv.rng, 12, 3) - 0.35, 0, 1), 0.25)
    # high window with daylight
    win = rect(0.14, 0.08, 0.26, 0.2)
    cv.over('#cfe2ee', win)
    cv.over('#2a1810', lines([((0.2, 0.08), (0.2, 0.2)), ((0.14, 0.14), (0.26, 0.14))], 0.008))
    cv.add('#fff0d0', blur(poly([(0.14, 0.2), (0.26, 0.2), (0.5, 0.78), (0.3, 0.8)]), 0.03) * 0.12)
    # shelf of finished jars
    cv.shape(rect(XMIN, 0.36, 0.44, 0.385), '#6a4224', bevel=0.005, gloss=0.3, shadow=0.4)
    for (x, h, c) in ((0.04, 0.1, '#2ab4ae'), (0.12, 0.13, '#1f86b4'), (0.21, 0.09, '#38c4a6'), (0.29, 0.12, '#2ab4ae'), (0.37, 0.08, '#1f6aa8')):
        jm = jar(x, 0.36, h, h * 0.75)
        cv.shape(jm, c, bevel=0.012, gloss=0.8, shadow=0.35, outline=0.55, ow=0.005)
        cv.add('#ffffff', ellp(x - h * 0.15, 0.36 - h * 0.55, h * 0.06, h * 0.14, -15) * 0.6)
    if WIDE:
        cv.shape(rect(XMIN, 0.36, 0.0, 0.385), '#6a4224', bevel=0.005)
    # floor
    cv.over(vgrad('#6a4428', '#3a2414', 0.76, 1.0), band(0.76, 1.1))
    # the kiln
    kiln = union(ell(0.86, 0.52, 0.24, 0.27) * band(-1, 0.78), rect(0.62, 0.52, 1.1, 0.78))
    cv.shape(kiln, vgrad('#b0703e', '#6a3e22', 0.25, 0.78), bevel=0.03, gloss=0.2, shadow=0.4)
    bricks(cv, kiln, 0.045, 0.022, '#4a2a16', 0.35, 0.15)
    cv.shape(rect(0.8, 0.2, 0.9, 0.28), '#8a5430', bevel=0.01, gloss=0.2, shadow=0.3)
    K.puff(cv, 0.85, 0.18, 0.05, n=4, col='#9a8a80', drift=(-0.03, -0.04), a=0.5)
    mouth = union(rect(0.72, 0.64, 0.9, 0.78), ell(0.81, 0.64, 0.09, 0.07))
    cv.shape(mouth, rgrad(0.81, 0.74, 0.12, '#fff2a0', '#d84a18'), bevel=0.0, shadow=0, outline=0.7, ow=0.008)
    K.flame(cv, 0.81, 0.78, 0.12)
    cv.glow(mouth, '#ff8a30', 0.12, 0.8)
    cv.add('#ff9a40', rmask(0.8, 0.75, 0.75) ** 1.6 * 0.4)
    # glazed jars cooling on the floor
    for (x, h, c) in ((0.56, 0.15, '#26b8b0'), (0.66, 0.11, '#1a7ab8'), (0.48, 0.09, '#40c8a8')):
        jm = jar(x, 0.9, h, h * 0.8)
        cv.shape(jm, c, bevel=0.015, gloss=0.9, shadow=0.4, outline=0.55, ow=0.005)
        rim(cv, jm, '#ffb060', 1, 0, 0.7, 0.008)
        cv.add('#ffffff', ellp(x - h * 0.15, 0.9 - h * 0.55, h * 0.06, h * 0.15, -15) * 0.7)
    steam(cv, 0.56, 0.74, 0.1, 3, 0.008, 0.25, 0.025, 1.0, '#ffe8d0')
    # the curious apprentice behind a big storage jar
    jx = 0.13
    sk2 = '#c88a5c'
    hd(cv, 0.2, 0.6, 0.05, sk2, d=1, expr='wonder', hair='short', hairc='#1e140c', look=(1, 0.3))
    big = jar(jx, 0.95, 0.34, 0.24)
    cv.shape(big, vgrad('#b06a3e', '#6a3a1e', 0.6, 0.95), bevel=0.04, gloss=0.3, shadow=0.4)
    cv.shape(ell(0.205, 0.645, 0.016, 0.012), sk2, bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    cv.shape(ell(0.235, 0.648, 0.015, 0.011), sk2, bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    # the master potter, hunched over his tablet
    sk = '#b8784c'
    cv.shape(rect(0.32, 0.86, 0.5, 0.94), '#5a3418', bevel=0.008, gloss=0.3, shadow=0.4)
    b = body(cv, (0.47, 0.645), (0.41, 0.86), 0.62, 1, arms=([(0.53, 0.75), (0.6, 0.715)], [(0.55, 0.735), (0.625, 0.67)]),
             legs=([(0.57, 0.76), (0.58, 0.93)], [(0.6, 0.77), (0.62, 0.94)]), cloth='#e2d2ae', skin=sk, legc=sk, sleeve=0.2,
             robe=[(0.36, 0.8), (0.6, 0.73), (0.64, 0.8), (0.42, 0.9)], robec='#c8b088', head=(0.5, 0.58))
    cv.mul(b['mask'] * np.clip((XN - 0.38) / 0.2, 0, 1) * band(0.6, 0.95), 0.0)
    rim(cv, b['mask'], '#ffa050', 1, 0.2, 0.6, 0.008)
    tablet(cv, 0.615, 0.705, 0.07, 0.05, -18, '#c49660', 4)
    cv.shape(line([(0.625, 0.67), (0.665, 0.6)], 0.006), '#d8c078', bevel=0.002, gloss=0.4, shadow=0.15, outline=0.5, ow=0.003)
    cv.shape(ell(0.627, 0.672, 0.014), sk, bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    hm = hd(cv, 0.505, 0.575, 0.062, sk, d=1, expr='sly', hair='bald', hairc='#1e140c', beard='full', beardc='#1e140c', look=(-1, 0), tilt=14)
    rim(cv, hm, '#ffa050', 1, 0.0, 0.5, 0.007)
    return fin(cv)


# -------------------------------------------------------------- 3. citizens all
@reg
def hz_zb_citizens_all():
    cv = Canvas(7103)
    cv.fill(vgrad('#3a88d8', '#f2e6c2', 0.0, 0.52))
    cv.add('#fff6d0', rmask(0.9, 0.06, 0.45) ** 2 * 0.9)
    cv.over('#fffbe8', ell(0.9, 0.06, 0.035))
    # ochre arcade on the right
    arc_m = rect(0.72, 0.26, XMAX + 0.05, 0.58)
    cv.shape(arc_m, vgrad('#e0a858', '#b07a3a', 0.26, 0.58), bevel=0.01, gloss=0.15, shadow=0.3)
    cv.shape(rect(0.72, 0.24, XMAX + 0.05, 0.27), '#f0d8a8', bevel=0.005, gloss=0.2, shadow=0.2)
    for x in np.arange(0.76, XMAX + 0.1, 0.09):
        cv.over('#6a4420', union(rect(x - 0.025, 0.4, x + 0.025, 0.58), ell(x, 0.4, 0.025, 0.03)))
    # the temple
    marble = '#f2ecdc'
    cv.shape(poly([(0.03, 0.17), (0.42, 0.06), (0.81, 0.17)]), marble, bevel=0.01, gloss=0.2, shadow=0.3)
    cv.mul(poly([(0.12, 0.155), (0.42, 0.085), (0.72, 0.155)]), 0.12)
    cv.shape(rect(0.02, 0.165, 0.82, 0.215), marble, bevel=0.008, gloss=0.2, shadow=0.3)
    cv.over('#c84a2a', rect(0.02, 0.19, 0.82, 0.198) * 0.6)
    cv.over('#8a96a8', rect(0.05, 0.215, 0.79, 0.47))
    cv.mul(rect(0.05, 0.215, 0.79, 0.47) * vmask(0.47, 0.215), 0.4)
    xs = np.linspace(0.09, 0.75, 7)
    for i, x in enumerate(xs):
        cv.shape(rect(x - 0.022, 0.215, x + 0.022, 0.47), hgrad('#fffaf0', '#c8bea8', x - 0.022, x + 0.024), bevel=0.012, gloss=0.3, shadow=0.35)
        cv.mul(rects([(x - 0.012 + k * 0.009, 0.23, x - 0.009 + k * 0.009, 0.46) for k in range(3)]), 0.08)
        cv.shape(rect(x - 0.032, 0.21, x + 0.032, 0.226), marble, bevel=0.004, shadow=0.2)
    for i in (1, 4):
        xa, xb = xs[i] + 0.03, xs[i + 1] - 0.03
        bn = poly([(xa, 0.225), (xb, 0.225), (xb, 0.37), ((xa + xb) / 2, 0.39), (xa, 0.37)])
        cv.shape(bn, '#6a2a7e', bevel=0.012, gloss=0.3, shadow=0.35)
        cv.over('#e8c050', bn * band(0.235, 0.245))
        cv.shape(star((xa + xb) / 2, 0.3, 0.02, 4, 0.4), '#e8c050', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    # steps
    cv.shape(rect(XMIN - 0.05, 0.47, 0.86, 0.62), vgrad('#f4eee0', '#cfc6b0', 0.47, 0.62), bevel=0.005, gloss=0.2, shadow=0.3)
    cv.mul(lines([((XMIN, y), (0.86, y)) for y in np.arange(0.495, 0.62, 0.025)], 0.004) * band(0.47, 0.62), 0.25)
    cv.over(vgrad('#d8c09a', '#b89a70', 0.62, 1.0), band(0.62, 1.1))
    # the herald with his scroll
    man(cv, 0.42, 0.5, 0.32, d=0, cloth='#f6f2e8', skin='#d4a07a', arms=([(-0.15, 0.55), (-0.17, 0.66)], [(0.15, 0.55), (0.17, 0.66)]),
        legs='stand', robe=0.02, expr='shout', hair='short', hairc='#3a2414', sleeve=0.6)
    cv.over('#6a2a7e', poly([(0.4, 0.33), (0.45, 0.33), (0.43, 0.5), (0.41, 0.5)]) * 0.85)
    sc = rect(0.37, 0.27, 0.47, 0.33)
    cv.shape(sc, '#f2e4c0', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    cv.over('#8a6a40', lines([((0.38, 0.28 + 0.009 * k), (0.46 - 0.01 * (k % 2), 0.28 + 0.009 * k)) for k in range(5)], 0.002) * 0.6)
    cv.shape(union(rrect(0.36, 0.265, 0.375, 0.335, 0.006), rrect(0.465, 0.265, 0.48, 0.335, 0.006)), '#c89a5a', bevel=0.004, gloss=0.4, shadow=0.2)
    # the tax collector's table
    cv.shape(rect(0.66, 0.68, 0.99, 0.71), '#7a4a26', bevel=0.005, gloss=0.3, shadow=0.35)
    cv.shape(rects([(0.68, 0.71, 0.7, 0.86), (0.95, 0.71, 0.97, 0.86)]), '#5a3418', bevel=0.003, shadow=0.3)
    man(cv, 0.84, 0.86, 0.4, d=-1, cloth='#f0ead8', skin='#d8a882', arms=([(0.12, 0.42), (0.2, 0.46)], [(0.14, 0.42), (0.28, 0.44)]),
        legs=None, expr='grin', hair='bald', hairc='#7a6a5a', nose=0.4, blush=0.3)
    cv.shape(rect(0.66, 0.68, 0.99, 0.71), '#7a4a26', bevel=0.005, gloss=0.3, shadow=0.0)
    # abacus
    ab = sub(rect(0.67, 0.6, 0.78, 0.68), rect(0.677, 0.607, 0.773, 0.673))
    cv.shape(ab, '#5a3418', bevel=0.003, gloss=0.3, shadow=0.3)
    cv.over('#2a1a10', lines([((0.677, y), (0.773, y)) for y in (0.62, 0.64, 0.66)], 0.002))
    bd = ells([(0.685 + 0.011 * k + (0.03 if k > 2 else 0), y, 0.0055, 0.006) for y in (0.62, 0.64, 0.66) for k in range(5)])
    cv.shape(bd, '#c84a2a', bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    # coin chests
    for (x0, y1, w) in ((0.86, 0.68, 0.11), (0.7, 0.93, 0.15)):
        ch = rect(x0, y1 - w * 0.5, x0 + w, y1)
        lid = poly([(x0, y1 - w * 0.5), (x0 + w, y1 - w * 0.5), (x0 + w * 0.95, y1 - w * 0.95), (x0 + w * 0.05, y1 - w * 0.95)])
        cv.shape(lid, '#6a3a1e', bevel=0.005, gloss=0.3, shadow=0.25)
        cv.shape(ch, '#8a5028', bevel=0.006, gloss=0.3, shadow=0.35)
        cv.over('#d8b050', ch * (band(y1 - w * 0.15, y1 - w * 0.1) + hmask(x0 + w * 0.45, x0 + w * 0.46) * (1 - hmask(x0 + w * 0.55, x0 + w * 0.56))) * 0.8)
        co = ells([(x0 + w * (0.15 + 0.14 * k), y1 - w * (0.52 + 0.06 * (k % 2)), w * 0.09, w * 0.06) for k in range(6)])
        cv.shape(co, '#f0c838', bevel=0.004, gloss=0.8, shadow=0.1, outline=0.45, ow=0.003)
    sparkles(cv, 8, 0.7, 0.8, 0.86, 0.86, '#fff6c0', 0.002, 0.005, 0.9, 0.5)
    # the crowd of many peoples, cheering
    back = [(0.03, '#3a7a4a', '#e0b088', 'short', '#c8742a', 'laugh', True), (0.12, '#d8d0b8', '#8a5a3a', 'short', '#1a1210', 'shout', False),
            (0.21, '#a8402c', '#c88a5c', 'long', '#2a1a10', 'grin', True), (0.3, '#2a5a9a', '#e8b896', 'tousled', '#d8b060', 'laugh', True),
            (0.39, '#e0a838', '#5a3420', 'short', '#140c08', 'shout', False), (0.48, '#7a4a8a', '#d8a07a', 'bun', '#3a2414', 'grin', True),
            (0.57, '#c8c0a8', '#a87050', 'short', '#2a1a10', 'laugh', False)]
    for i, (x, c, sk, hr_, hc, ex, up) in enumerate(back):
        arms = ([(-0.08, 0.8), (-0.06, 0.98)], [(0.1, 0.82), (0.12, 1.0)]) if up else ([(-0.06, 0.5), (-0.04, 0.38)], [(0.12, 0.7), (0.16, 0.86)])
        man(cv, x, 0.82, 0.3, d=1 if i % 2 else -1, cloth=c, skin=sk, arms=arms, legs=None, expr=ex, hair=hr_, hairc=hc, sh=0.25,
            beard='short' if i in (1, 4) else None, beardc=hc)
    front = [(0.06, '#5a8a3a', '#e8c0a0', 'tousled', '#b8501e', 'shout', 1, 'check'), (0.22, '#f4f0e6', '#7a4a2e', 'short', '#0e0a08', 'laugh', -1, None),
             (0.38, '#c84a6a', '#d09068', 'long', '#1e140c', 'delight', 1, 'stripe'), (0.54, '#3a4a8a', '#c8906a', 'bald', '#5a4a3a', 'laugh', -1, None)]
    for (x, c, sk, hr_, hc, ex, dd, pat) in front:
        b = man(cv, x, 1.05, 0.46, d=dd, cloth=c, skin=sk, arms=([(-0.1, 0.78), (-0.05, 0.96)], [(0.12, 0.8), (0.16, 0.98)]), legs=None,
                expr=ex, hair=hr_, hairc=hc, beard='full' if x > 0.5 else None, beardc=hc, sh=0.3)
        if pat == 'check':
            cv.over('#2a5a2a', b['mask'] * np.clip(np.sin(XN * 160) * np.sin(YN * 160) * 3, 0, 1) * band(0.7, 1.1) * 0.4)
        elif pat == 'stripe':
            cv.over('#f0d070', b['mask'] * (np.sin(XN * 140) > 0.6) * band(0.72, 1.1) * 0.6)
    return fin(cv)


# -------------------------------------------------------------- 4. water for five generations (qanat)
def shaft(cv, x, y, r, mound='#c49a64'):
    m = ell(x, y, r * 2.0, r * 0.78)
    cv.shape(m, mound, bevel=r * 0.6, gloss=0.2, shadow=0.3, outline=0.45, ow=0.004)
    cv.mul(m * np.clip(noise(cv.rng, 60, 1) - 0.4, 0, 1), 0.25)
    h = ell(x, y - r * 0.08, r * 0.82, r * 0.3)
    cv.shape(h, '#1a120a', bevel=0.0, depth=-1, shadow=0, outline=0.5, ow=0.004)
    return m


@reg
def hz_zb_five_generations():
    cv = Canvas(7104)
    cv.fill(vgrad('#5e9ed8', '#f2e2be', 0.0, 0.46))
    cv.add('#fffbe8', rmask(0.75, 0.05, 0.4) ** 2 * 0.6)
    far = poly([(XMIN - 0.05, 0.47), (XMIN, 0.36), (0.3, 0.36), (0.6, 0.4), (0.9, 0.39), (XMAX + 0.05, 0.42), (XMAX + 0.05, 0.47)])
    cv.shape(far, '#b4a0a0', bevel=0.02, gloss=0.05, shadow=0, outline=0.15)
    for (pk, col) in (([(XMIN - 0.05, 0.47), (XMIN, 0.26), (-0.1, 0.2), (0.0, 0.26), (0.12, 0.16), (0.24, 0.27), (0.36, 0.22), (0.5, 0.33), (0.62, 0.47)], '#b08a6a'),
                      ([(XMIN - 0.05, 0.48), (-0.12, 0.32), (0.04, 0.22), (0.12, 0.3), (0.22, 0.25), (0.34, 0.36), (0.44, 0.34), (0.56, 0.48)], '#9a6a44')):
        mt = poly(pk)
        cv.shape(mt, vgrad(col, '#c89a68', 0.15, 0.48), bevel=0.03, gloss=0.1, shadow=0.15, outline=0.35)
        rid = Z()
        for i in range(1, len(pk) - 1):
            if pk[i][1] < pk[i - 1][1] and pk[i][1] < pk[i + 1][1]:
                rid = union(rid, poly([pk[i], (pk[i][0] + 0.06, 0.48), (pk[i][0] + 0.01, 0.48)]))
        cv.mul(mt * blur(rid, 0.006), 0.22)
    # the dry plain
    plain = band(0.46, 1.1)
    cv.over(vgrad('#dcb882', '#b08050', 0.46, 1.0), plain)
    cv.mul(plain * np.clip(noise(cv.rng, 25, 3) - 0.45, 0, 1), 0.3)
    st = ells([(cv.rng.random() * 1.4 - 0.2, 0.5 + cv.rng.random() ** 0.7 * 0.5, 0.004 + 0.006 * cv.rng.random(), 0.003) for _ in range(50)])
    cv.shape(st * band(0.5, 1.1), '#8a6a48', bevel=0.002, gloss=0.2, shadow=0.15, outline=0.3, ow=0.002)
    # the green field at the end of the line
    fld = poly([(0.66, 0.465), (XMAX + 0.05, 0.455), (XMAX + 0.05, 1.1), (0.92, 1.1), (0.8, 0.72)])
    cv.shape(fld, vgrad('#7ab84a', '#4e9a34', 0.46, 1.0), bevel=0.01, gloss=0.1, shadow=0.2, outline=0.3)
    rows_ = lines([((0.7 + 0.02 * k, 0.47), (0.86 + 0.09 * k, 1.1)) for k in range(-2, 30)], 0.004)
    cv.mul(rows_ * fld, 0.25)
    for (x, s) in ((0.74, 0.08), (0.82, 0.09), (0.9, 0.1), (1.02, 0.1), (1.12, 0.1)):
        cv.shape(ellp(x, 0.43, s * 0.18, s * 0.6), '#3a7a3a', bevel=0.01, gloss=0.2, shadow=0.2, outline=0.4)
    # the line of shafts running down from the mountains
    for (x, y, r) in ((0.08, 0.49, 0.011), (0.14, 0.515, 0.014), (0.205, 0.55, 0.018), (0.27, 0.6, 0.023), (0.34, 0.665, 0.03)):
        shaft(cv, x, y, r)
    # the outlet: a cut bank, the tunnel mouth, water running into the field
    cut = poly([(0.55, 0.79), (0.74, 0.77), (0.8, 0.84), (0.58, 0.87)])
    cv.shape(cut, vgrad('#7a5030', '#b08050', 0.77, 0.87), bevel=0.012, gloss=0.1, shadow=0.3, outline=0.4)
    mouth = union(rect(0.6, 0.79, 0.66, 0.825), ell(0.63, 0.79, 0.03, 0.024))
    cv.shape(mouth, '#140c06', bevel=0, shadow=0, outline=0.5)
    ch = poly([(0.6, 0.83), (0.66, 0.82), (XMAX + 0.05, 0.76), (XMAX + 0.05, 0.8), (0.7, 0.875), (0.59, 0.865)])
    cv.shape(ch, vgrad('#a8e8ff', '#3a9ac8', 0.76, 0.88), bevel=0.008, gloss=0.7, shadow=0.15, outline=0.5)
    cv.add('#ffffff', ch * np.clip(np.sin((XN * 3 - YN) * 160) - 0.6, 0, 1) * 0.6)
    spill = poly([(0.61, 0.81), (0.65, 0.81), (0.67, 0.86), (0.6, 0.86)])
    cv.shape(spill, '#d8f6ff', bevel=0.005, gloss=0.9, shadow=0, outline=0.35)
    cv.glow(spill, '#ffffff', 0.02, 0.4)
    sparkles(cv, 14, 0.58, 0.82, 0.86, 0.87, '#ffffff', 0.002, 0.005, 0.9, 0.5)
    # the near shaft with its windlass and the digger climbing out
    x, y = 0.44, 0.78
    shaft(cv, x, y, 0.055)
    posts = union(line([(x - 0.1, 0.79), (x - 0.095, 0.59)], 0.014), line([(x + 0.1, 0.79), (x + 0.095, 0.59)], 0.014))
    cv.shape(posts, '#7a5230', bevel=0.004, gloss=0.3, shadow=0.3)
    cv.shape(rect(x - 0.13, 0.59, x + 0.11, 0.61), '#8a5e36', bevel=0.005, gloss=0.4, shadow=0.3)
    cv.shape(line([(x - 0.13, 0.6), (x - 0.15, 0.64), (x - 0.17, 0.64)], 0.007), '#5a3a1e', bevel=0.002, shadow=0.2)
    cv.over('#d8c090', line([(x + 0.005, 0.61), (x + 0.005, 0.78)], 0.004))
    sk = '#a86a42'
    dy = -0.01
    body(cv, (x - 0.012, 0.72 + dy), (x - 0.005, 0.8 + dy), 0.42, 1, arms=([(x - 0.035, 0.66 + dy), (x, 0.64 + dy)], [(x + 0.04, 0.68 + dy), (x + 0.008, 0.665 + dy)]),
         legs=(None, [(x + 0.07, 0.75 + dy), (x + 0.085, 0.79 + dy)]), cloth='#d8ceb4', skin=sk, legc='#6a5a46', shoe='#4a3020', sleeve=0.3, head=(x - 0.02, 0.69 + dy))
    hd(cv, x - 0.022, 0.685 + dy, 0.036, sk, d=1, expr='strain', hair='short', hairc='#1a1008', beard='short', beardc='#1a1008', hat='headband', hatc='#f0ead8')
    cv.mul(ell(x, y + 0.012, 0.06, 0.012), 0.5)
    bk = union(poly([(x + 0.12, 0.735), (x + 0.175, 0.735), (x + 0.165, 0.78), (x + 0.13, 0.78)]), ell(x + 0.147, 0.735, 0.028, 0.008))
    cv.shape(bk, '#7a4824', bevel=0.008, gloss=0.4, shadow=0.35)
    cv.over('#a07848', ell(x + 0.147, 0.735, 0.024, 0.006))
    cv.shape(arc(x + 0.147, 0.735, 0.026, 0.03, 180, 360, 0.004), '#3a2210', bevel=0, shadow=0, outline=0.3)
    # the helper at the crank
    man(cv, x - 0.27, 0.9, 0.38, d=1, cloth='#5a7a9a', skin='#b07450', legc='#e0d8c0', arms=([(0.14, 0.62), (0.24, 0.7)], [(0.16, 0.6), (0.26, 0.69)]),
        legs='brace', expr='grin', hair='short', hairc='#1a1008', beard='full', beardc='#1a1008', cap='turban', capc='#f0e8d4', lean=0.06)
    return fin(cv)


# -------------------------------------------------------------- 5. the new art and the old chant
@reg
def hz_zb_new_art():
    cv = Canvas(7105)
    cv.fill(vgrad('#2a2630', '#4a4046', 0.0, 1.0))
    cv.mul(np.clip(noise(cv.rng, 10, 3) - 0.3, 0, 1), 0.2)
    # tall lancet windows
    for (x, w) in ((0.17, 0.05), (0.5, 0.06), (0.83, 0.05)):
        wm = union(rect(x - w, 0.14, x + w, 0.44), ell(x, 0.14, w, 0.09) * band(-1, 0.14) * poly([(x - w, 0.14), (x, 0.02), (x + w, 0.14)]))
        g = np.where((np.floor(XN / 0.022) + np.floor(YN / 0.03)) % 3 == 0, 1.0, 0.0)
        cv.over('#3a5aa8', wm)
        cv.over('#c8302a', wm * g * 0.9)
        cv.over('#e8c050', wm * np.where((np.floor(XN / 0.022) + np.floor(YN / 0.03)) % 5 == 1, 1.0, 0.0) * 0.8)
        cv.over('#1a1418', wm * lines([((x - w, y), (x + w, y)) for y in np.arange(0.06, 0.44, 0.03)] + [((x, 0.0), (x, 0.44))], 0.004))
        cv.glow(wm, '#c8a0ff', 0.04, 0.35)
        cv.add('#d8c8ff', blur(poly([(x - w, 0.44), (x + w, 0.44), (x + w + 0.18, 1.0), (x - w + 0.1, 1.0)]), 0.04) * 0.08)
    # piers and ribs
    for x in (0.33, 0.67):
        p = rect(x - 0.035, 0.0, x + 0.035, 0.85)
        cv.shape(p, hgrad('#8a8480', '#4a4448', x - 0.035, x + 0.035), bevel=0.02, gloss=0.2, shadow=0.35)
        cv.mul(p * lines([((x - 0.012, 0), (x - 0.012, 0.85)), ((x + 0.012, 0), (x + 0.012, 0.85))], 0.004), 0.3)
    cv.shape(union(arc(0.5, 0.2, 0.17, 0.2, 180, 360, 0.016), arc(0.0, 0.2, 0.33, 0.2, 270, 360, 0.016), arc(1.0, 0.2, 0.33, 0.2, 180, 270, 0.016)),
             '#7a7470', bevel=0.006, gloss=0.2, shadow=0.3)
    cv.over(vgrad('#5a5050', '#2a2428', 0.82, 1.0), band(0.82, 1.1))
    cv.mul(lines([((XMIN, 0.88), (XMAX, 0.88)), ((XMIN, 0.95), (XMAX, 0.95))], 0.003) * band(0.82, 1.1), 0.3)
    # candle light
    cv.add('#ffb860', rmask(0.5, 0.5, 0.6) ** 1.5 * 0.35)
    # the lectern and the great choirbook
    cv.shape(rect(0.475, 0.6, 0.525, 0.88), '#4a2a18', bevel=0.008, gloss=0.3, shadow=0.35)
    cv.shape(rect(0.42, 0.86, 0.58, 0.9), '#3a2010', bevel=0.006, gloss=0.3, shadow=0.35)
    cv.shape(poly([(0.3, 0.62), (0.7, 0.62), (0.68, 0.58), (0.32, 0.58)]), '#5a3420', bevel=0.006, gloss=0.3, shadow=0.35)
    cover = poly([(0.3, 0.6), (0.5, 0.625), (0.7, 0.6), (0.69, 0.33), (0.5, 0.355), (0.31, 0.33)])
    cv.shape(cover, '#7a1e1e', bevel=0.008, gloss=0.4, shadow=0.45)
    for (xa, xb, s_) in ((0.32, 0.495, -1), (0.505, 0.68, 1)):
        yo = lambda xx: 0.345 + (0.012 if s_ < 0 else 0.0) + (xx - xa) / (xb - xa) * (0.012 * (1 if s_ < 0 else -1)) * -1
        pg = poly([(xa, 0.343 if s_ < 0 else 0.355), (xb, 0.355 if s_ < 0 else 0.343), (xb, 0.6 if s_ < 0 else 0.588), (xa, 0.588 if s_ < 0 else 0.6)])
        cv.shape(pg, vgrad('#f6ecd0', '#e2d0a8', 0.34, 0.6), bevel=0.01, gloss=0.15, shadow=0.0, outline=0.45)
        staff = Z()
        notes = Z()
        for k in range(4):
            y0 = 0.375 + k * 0.055
            for j in range(4):
                yy = y0 + j * 0.008
                staff = union(staff, line([(xa + 0.012, yy), (xb - 0.012, yy)], 0.0018))
            for n_ in range(7):
                nx = xa + 0.025 + n_ * (xb - xa - 0.04) / 7.0
                ny = y0 + ((n_ * 5 + k * 3) % 5) * 0.006 - 0.004
                notes = union(notes, rect(nx - 0.0055, ny - 0.0045, nx + 0.0055, ny + 0.0045))
                if (n_ + k) % 3 == 0:
                    notes = union(notes, line([(nx + 0.005, ny), (nx + 0.005, ny + 0.02)], 0.0018))
        cv.over('#c0302a', staff * pg * 0.85)
        cv.over('#141010', notes * pg)
        orn = rect(xa + 0.012, 0.36, xa + 0.032, 0.385) if s_ < 0 else Z()
        cv.shape(orn, '#2a5ab0', bevel=0.003, gloss=0.4, shadow=0, outline=0.4)
        cv.over('#e8c050', orn * ell(xa + 0.022, 0.372, 0.006) )
    cv.mul(line([(0.5, 0.355), (0.5, 0.625)], 0.006), 0.4)
    for x in (0.31, 0.69):
        cv.shape(rect(x - 0.012, 0.25, x + 0.012, 0.33), '#f4ecd8', bevel=0.005, gloss=0.4, shadow=0.3)
        cv.shape(rect(x - 0.02, 0.33, x + 0.02, 0.345), '#c8a040', bevel=0.003, gloss=0.6, shadow=0.2)
        cv.glow(ell(x, 0.225, 0.012), '#ffc060', 0.08, 0.9)
        cv.over('#fff6c0', drop_m(x, 0.235, 0.008, -90))
    # the young singers
    sk = ['#e0b090', '#d09870', '#e8c0a0', '#c88a60', '#dcae88']
    for (x, b_, s, c, ex, hr_, hc) in ((0.08, 0.9, 0.4, '#8a7a62', 'shoutw', 'tousled', '#5a3418'),
                                       (0.2, 0.86, 0.38, '#6a6a72', 'sing', 'short', '#c89048'),
                                       (0.05, 1.04, 0.5, '#9a7a58', 'shout', 'short', '#2a1a10'),
                                       (0.22, 1.04, 0.5, '#7a7066', 'shoutw', 'tousled', '#8a4a20')):
        man(cv, x, b_, s, d=1, cloth=c, skin=sk[int(x * 20) % 5], arms=([(-0.02, 0.5), (0.0, 0.38)], [(0.1, 0.5), (0.16, 0.56)]),
            legs=None, robe=0.0, expr=ex, hair=hr_, hairc=hc, look=(1, -0.3), sh=0.3)
    # the two stern elders with the sealed letter
    man(cv, 0.93, 0.98, 0.52, d=-1, cloth='#7a1a22', skin='#d8a888', arms=([(0.02, 0.5), (0.04, 0.38)], [(0.06, 0.48), (0.12, 0.52)]),
        legs=None, robe=0.0, expr='stern', hair='bald', hairc='#e8e4dc', beard='long', beardc='#ece8e0', sh=0.3)
    b = man(cv, 0.78, 0.94, 0.48, d=-1, cloth='#8a1e28', skin='#e0b496', arms=([(0.02, 0.5), (0.04, 0.38)], [(0.12, 0.8), (0.16, 0.97)]),
            legs=None, robe=0.0, expr='stern', hair='bald', hairc='#c8c4bc', cap='skull', capc='#4a0e14', sh=0.3)
    hx, hy = b['hands'][1]
    let = rot(rect(hx - 0.06, hy - 0.075, hx + 0.005, hy - 0.005), -6, hx, hy)
    cv.shape(let, '#f0e2bc', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.55)
    cv.mul(let * lines([((hx - 0.06, hy - 0.04), (hx + 0.005, hy - 0.04))], 0.003), 0.3)
    cv.shape(sline([(hx - 0.03, hy - 0.01), (hx - 0.035, hy + 0.03), (hx - 0.03, hy + 0.05)], 0.004), '#c83a2a', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
    cv.shape(ell(hx - 0.03, hy + 0.055, 0.014), '#b8221a', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(ell(hx, hy, 0.016), '#e0b496', bevel=0.006, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    return fin(cv)


# -------------------------------------------------------------- 6. horse or ox
@reg
def hz_zb_horse_or_ox():
    cv = Canvas(7106)
    cv.fill(vgrad('#9cc0dc', '#eef2ea', 0.0, 0.44))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.6, 0, 1) * 0.5 * vmask(0.4, 0.05))
    K.hills(cv, 0.42, '#8aa880', 0.02, seed_scale=3, soft=1.5)
    hedge = ells([(x, 0.435 + 0.01 * math.sin(x * 17), 0.035 + 0.01 * math.sin(x * 31), 0.03) for x in np.arange(XMIN, XMAX + 0.05, 0.035)])
    cv.shape(hedge, '#3e6e34', bevel=0.012, gloss=0.15, shadow=0.2, outline=0.4)
    for x in (0.12, 0.58, 0.95):
        cv.shape(ell(x, 0.37, 0.05, 0.06), '#3a6a30', bevel=0.02, gloss=0.15, shadow=0.2, outline=0.4)
        cv.shape(rect(x - 0.006, 0.4, x + 0.006, 0.44), '#4a3420', bevel=0.002, shadow=0, outline=0.4)
    # the open strip field
    fld = band(0.45, 1.1)
    cv.over(vgrad('#8a6a44', '#6a4a2c', 0.45, 1.0), fld)
    vx, vy = 0.5, 0.2
    for k in range(-9, 10):
        xa, xb = vx + k * 0.06, vx + (k + 1) * 0.06
        strip = poly([(xa, 0.45), (xb, 0.45), (vx + (xb - vx) * 4.0, 1.1), (vx + (xa - vx) * 4.0, 1.1)]) * fld
        if k % 3 == 0:
            cv.over('#8aa060', strip * 0.85)
        elif k % 3 == 1:
            cv.over('#5a3a22', strip * 0.5)
    fur = lines([((vx + k * 0.02, 0.45), (vx + k * 0.08, 1.1)) for k in range(-40, 41)], 0.003)
    cv.mul(fur * fld, 0.18)
    # the ox team (left) and the plough behind them
    plough(cv, 0.4, 0.635, 0.18, d=-1)
    cattle(cv, 0.3, 0.6, 0.2, d=-1, col='#7a4a2a', graze=False)
    cattle(cv, 0.27, 0.635, 0.22, d=-1, col='#a8683a', graze=False)
    cv.shape(rrect(0.13, 0.465, 0.21, 0.485, 0.006), '#6a4424', bevel=0.004, gloss=0.4, shadow=0.3)
    cv.shape(line([(0.2, 0.49), (0.4, 0.6)], 0.005), '#5a3a1e', bevel=0.002, shadow=0.2)
    # the horse (right) in its padded collar
    plough(cv, 0.6, 0.64, 0.18, d=1)
    hh = horse(cv, 0.74, 0.64, 0.22, d=1, col='#8a5432', mane='#2a1a10')
    cv.shape(line([hh, (0.62, 0.61)], 0.005), '#3a2210', bevel=0.002, shadow=0.2)
    # the old steward and the young farmer arguing
    b1 = man(cv, 0.36, 0.99, 0.44, d=1, cloth='#4a5a3a', skin='#e0b496', arms=([(-0.02, 0.48), (-0.06, 0.4)], [(0.16, 0.6), (0.26, 0.66)]),
             legs='brace', robe=0.08, robec='#3e4e30', expr='rage', hair='bald', hairc='#e8e4dc', beard='long', beardc='#ece8e0', shoe='#3a2a1a', nose=0.3)
    sx_, sy_ = b1['hands'][0]
    cv.shape(line([(sx_ + 0.004, sy_ - 0.2), (sx_ - 0.004, 0.99)], 0.008), '#6a4424', bevel=0.003, gloss=0.3, shadow=0.3)
    cv.shape(ell(sx_, sy_, 0.011), '#e0b496', bevel=0.004, gloss=0.2, shadow=0.1, outline=0.5)
    man(cv, 0.64, 0.99, 0.44, d=-1, cloth='#b86a3a', skin='#d8a07a', legc='#6a5a42', arms=([(0.12, 0.6), (0.22, 0.66)], [(-0.14, 0.66), (-0.28, 0.76)]),
        legs='brace', expr='shout', hair='tousled', hairc='#c8862e', shoe='#3a2a1a', sleeve=0.6)
    return fin(cv)


# -------------------------------------------------------------- 7. the jurist in the book chest (Loevestein, 1621)
@reg
def hz_zb_book_chest():
    cv = Canvas(7107)
    cv.fill(vgrad('#7e8a96', '#d6dad8', 0.0, 0.5))
    n = noise(cv.rng, 3, 4)
    cv.over('#eef0f0', np.clip((n - 0.5) * 2.0, 0, 1) * 0.5 * vmask(0.5, 0.0))
    cv.over('#5a6a72', np.clip((n - 0.6) * 3.0, 0, 1) * 0.25 * vmask(0.4, 0.0))
    # the far bank and the castle
    bank = band(0.47, 0.53)
    cv.shape(bank, '#6a8058', bevel=0.006, gloss=0.1, shadow=0.1, outline=0.3)
    for x in (-0.15, 0.7, 0.8, 1.18):
        cv.shape(ell(x, 0.44, 0.06, 0.06), '#4a6a42', bevel=0.02, gloss=0.1, shadow=0.15, outline=0.35)
    cast = rect(0.16, 0.25, 0.54, 0.5)
    roofs = union(poly([(0.15, 0.25), (0.25, 0.1), (0.35, 0.25)]), poly([(0.35, 0.25), (0.45, 0.1), (0.55, 0.25)]),
                  rect(0.25, 0.1, 0.45, 0.13) * poly([(0.25, 0.1), (0.45, 0.1), (0.45, 0.25), (0.25, 0.25)]))
    roofs = union(roofs, poly([(0.2, 0.25), (0.25, 0.12), (0.45, 0.12), (0.5, 0.25)]))
    cv.shape(roofs, vgrad('#5a5a66', '#3a3a44', 0.1, 0.25), bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(cast, vgrad('#b45a3c', '#8a3e28', 0.25, 0.5), bevel=0.01, gloss=0.15, shadow=0.35)
    bricks(cv, cast, 0.025, 0.012, '#5a2a1c', 0.25, 0.12)
    for (tx, h) in ((0.13, 0.22), (0.57, 0.24)):
        tw = rect(tx - 0.04, h, tx + 0.04, 0.5)
        cv.shape(tw, vgrad('#b8603e', '#8a3e28', h, 0.5), bevel=0.012, gloss=0.2, shadow=0.35)
        bricks(cv, tw, 0.025, 0.012, '#5a2a1c', 0.25, 0.12)
        cv.shape(poly([(tx - 0.048, h), (tx, h - 0.1), (tx + 0.048, h)]), '#3e3e48', bevel=0.008, gloss=0.3, shadow=0.2)
    wins = rects([(x, y, x + 0.022, y + 0.035) for x in (0.2, 0.26, 0.32, 0.38, 0.44) for y in (0.29, 0.38)] +
                 [(0.12, 0.3, 0.14, 0.33), (0.56, 0.32, 0.58, 0.35)])
    cv.shape(wins, '#2a3038', bevel=0.003, gloss=0.4, shadow=0, outline=0.4)
    cv.over('#f4f0e8', sub(wins, rects([(x + 0.004, y + 0.005, x + 0.018, y + 0.03) for x in (0.2, 0.26, 0.32, 0.38, 0.44) for y in (0.29, 0.38)])) * 0.8)
    cv.shape(rect(0.0, 0.45, 0.7, 0.5), '#7a4a32', bevel=0.006, gloss=0.1, shadow=0.2)
    # the still river
    riv = band(0.5, 1.1)
    cv.over(vgrad('#a4b0b4', '#5e6e78', 0.5, 1.0), riv)
    refl = np.flipud(cv.img[:int(0.5 * (U - 1)) + 1].copy())
    y0 = int(0.5 * (U - 1))
    hgt = min(refl.shape[0], H - y0)
    cv.img[y0:y0 + hgt] = cv.img[y0:y0 + hgt] * 0.72 + refl[:hgt] * 0.28 * np.array([0.85, 0.92, 0.95])
    cv.add('#ffffff', riv * np.clip(np.sin(YN * 700 + np.sin(XN * 40) * 2) - 0.85, 0, 1) * 0.5)
    # the boat waiting at the right
    hull = poly([(0.86, 0.8), (XMAX + 0.05, 0.8), (XMAX + 0.05, 0.87), (0.9, 0.87)])
    cv.shape(hull, '#4a3424', bevel=0.012, gloss=0.3, shadow=0.3)
    cv.over('#c8a060', hull * band(0.8, 0.81))
    cv.shape(rect(0.935, 0.36, 0.945, 0.8), '#5a3a20', bevel=0.003, gloss=0.3, shadow=0.2)
    cv.shape(rect(0.89, 0.48, 0.99, 0.51), '#e8dcc0', bevel=0.006, gloss=0.2, shadow=0.2)
    # the landing stage
    cv.shape(rects([(x, 0.8, x + 0.018, 0.98) for x in np.arange(XMIN, 0.88, 0.12)]), '#4a3420', bevel=0.004, gloss=0.2, shadow=0.3)
    deck = rect(XMIN - 0.05, 0.76, 0.88, 0.8)
    cv.shape(deck, '#9a7a54', bevel=0.006, gloss=0.25, shadow=0.4)
    cv.mul(deck * lines([((x, 0.76), (x, 0.8)) for x in np.arange(XMIN, 0.88, 0.03)], 0.003), 0.3)
    cv.shape(rect(XMIN - 0.05, 0.8, 0.88, 0.825), '#6a4a30', bevel=0.004, gloss=0.2, shadow=0.3)
    # the two soldiers and the heavy chest of books
    sk1, sk2 = '#e0a888', '#d49a78'
    s = 0.48
    man(cv, 0.1, 0.78, s, d=1, cloth='#c8a060', skin=sk1, legc='#5a4a3a', shoe='#2a1a10', arms=([(0.12, 0.5), (0.22, 0.38)], [(0.14, 0.48), (0.24, 0.36)]),
        legs='brace', expr='strain', hair='short', hairc='#5a3420', beard='short', beardc='#5a3420', cap='morion', capc='#b4b8c0', lean=-0.04, blush=0.4)
    cv.over('#a82a22', rect(0.06, 0.6, 0.15, 0.615) * 0.0)
    chest = rect(0.2, 0.53, 0.52, 0.69)
    cv.shape(chest, vgrad('#c08a50', '#7a4a26', 0.53, 0.69), bevel=0.014, gloss=0.35, shadow=0.5)
    cv.mul(chest * lines([((0.2, y), (0.52, y)) for y in (0.57, 0.61, 0.65)], 0.003), 0.25)
    lid = poly([(0.195, 0.53), (0.525, 0.53), (0.51, 0.49), (0.21, 0.49)])
    cv.shape(lid, '#9a6a38', bevel=0.01, gloss=0.4, shadow=0.2)
    irons = union(rects([(0.235, 0.49, 0.255, 0.69), (0.465, 0.49, 0.485, 0.69)]), rect(0.2, 0.6, 0.52, 0.614))
    cv.shape(irons, '#3a3a42', bevel=0.004, gloss=0.7, shadow=0.1, outline=0.45)
    cv.shape(ells([(x, y, 0.004, 0.004) for x in (0.245, 0.475) for y in (0.51, 0.55, 0.65, 0.675)]), '#8a8a90', bevel=0.002, gloss=0.8, shadow=0, outline=0.3)
    cv.shape(rrect(0.345, 0.575, 0.375, 0.6, 0.004), '#2a2a2e', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    cv.over('#d8b050', ell(0.36, 0.588, 0.004))
    cv.shape(ell(0.205, 0.6, 0.016), sk1, bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5)
    man(cv, 0.62, 0.79, s, d=1, cloth='#b89050', skin=sk2, legc='#4a4a3a', shoe='#2a1a10', arms=([(-0.12, 0.5), (-0.19, 0.39)], [(-0.1, 0.48), (-0.19, 0.38)]),
        legs='walk', expr='strain', hair='short', hairc='#2a1a10', cap='morion', capc='#aeb2ba', lean=0.08, blush=0.4)
    cv.shape(ell(0.525, 0.6, 0.016), sk2, bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5)
    motion(cv, [[(0.26, 0.71), (0.27, 0.735)], [(0.46, 0.71), (0.45, 0.735)], [(0.36, 0.71), (0.36, 0.735)]], '#ffffff', 0.004, 0.7)
    # the maid, calm as you like
    b = man(cv, 0.81, 0.79, 0.44, d=-1, cloth='#2a2a34', skin='#ecc4a8', shoe='#1a1a1e', arms=([(0.04, 0.5), (0.06, 0.38)], [(0.06, 0.5), (0.1, 0.38)]),
            legs='walk', robe=0.0, robec='#3a3a46', expr='serene', hair='bun', hairc='#7a4a20', cap='maid', blush=0.3)
    cv.shape(poly([(0.787, 0.63), (0.833, 0.63), (0.843, 0.775), (0.777, 0.775)]), '#f4f2ec', bevel=0.006, gloss=0.2, shadow=0.1, outline=0.4)
    return fin(cv)


# -------------------------------------------------------------- 8. paper for copper (Stockholm, 1660s)
def plate(cv, cx, cy, w, h, sk=0.35, col='#d07a42', top=True):
    """A copper plate of plate money in 3/4 view: top face parallelogram with five round stamps."""
    dx = w * sk
    face = poly([(cx - w / 2 + dx / 2, cy - h / 2), (cx + w / 2 + dx / 2, cy - h / 2), (cx + w / 2 - dx / 2, cy + h / 2), (cx - w / 2 - dx / 2, cy + h / 2)])
    side = poly([(cx - w / 2 - dx / 2, cy + h / 2), (cx + w / 2 - dx / 2, cy + h / 2), (cx + w / 2 - dx / 2, cy + h / 2 + 0.008),
                 (cx - w / 2 - dx / 2, cy + h / 2 + 0.008)])
    cv.shape(side, darken(col, 0.45), bevel=0.002, gloss=0.5, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(face, hgrad(lighten(col, 0.25), darken(col, 0.2), cx - w / 2, cx + w / 2), bevel=0.006, gloss=0.8, shadow=0.0, outline=0.5, ow=0.004)
    if top:
        st = Z()
        for (u, v) in ((-0.36, -0.32), (0.36, -0.32), (-0.36, 0.32), (0.36, 0.32), (0.0, 0.0)):
            st = union(st, ell(cx + u * w - v * dx, cy + v * h, w * 0.085, h * 0.2))
        cv.shape(st, darken(col, 0.2), bevel=0.003, depth=-1, gloss=0.4, shadow=0, outline=0.35, ow=0.003)
    return face


@reg
def hz_zb_paper_for_copper():
    cv = Canvas(7108)
    cv.fill(vgrad('#5a3a24', '#3a2416', 0.0, 0.74))
    cv.mul(rects([(x, 0.0, x + 0.004, 0.74) for x in np.arange(XMIN, XMAX, 0.12)]), 0.35)
    cv.shape(band(0.43, 0.45), '#6a4428', bevel=0.004, gloss=0.3, shadow=0.3)
    # the leaded window
    wm = rect(0.05, 0.08, 0.27, 0.4)
    cv.shape(sub(rect(0.035, 0.065, 0.285, 0.415), wm), '#4a2e1a', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.over(vgrad('#d8e2e8', '#a8b8c4', 0.08, 0.4), wm)
    lat = lines([((0.05 + k * 0.04, 0.08), (0.05 + k * 0.04 + 0.32, 0.4)) for k in range(-8, 8)] +
                [((0.05 + k * 0.04, 0.08), (0.05 + k * 0.04 - 0.32, 0.4)) for k in range(0, 14)], 0.003)
    cv.over('#3a3a3e', lat * wm * 0.8)
    cv.over('#4a2e1a', rects([(0.155, 0.08, 0.165, 0.4), (0.05, 0.235, 0.27, 0.245)]))
    cv.add('#e8eef0', blur(poly([(0.05, 0.4), (0.27, 0.4), (0.6, 0.9), (0.3, 0.95)]), 0.04) * 0.12)
    # shelf of ledgers (plain spines)
    cv.shape(rect(0.55, 0.28, XMAX + 0.05, 0.3), '#6a4428', bevel=0.004, gloss=0.3, shadow=0.35)
    for i, x in enumerate(np.arange(0.57, 1.0, 0.032)):
        c = ('#7a2a22', '#2a4a3a', '#8a6a3a', '#3a2a4a', '#6a3a1e')[i % 5]
        h_ = 0.1 + 0.02 * ((i * 7) % 3)
        cv.shape(rect(x, 0.28 - h_, x + 0.027, 0.28), c, bevel=0.005, gloss=0.3, shadow=0.25, outline=0.5)
        cv.over('#d8b050', rects([(x + 0.004, 0.28 - h_ + 0.015, x + 0.023, 0.28 - h_ + 0.019), (x + 0.004, 0.265, x + 0.023, 0.269)]) * 0.8)
    cv.over(vgrad('#7a5232', '#4a3020', 0.74, 1.0), band(0.74, 1.1))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.78, 0.83, 0.9, 0.98)], 0.003) * band(0.74, 1.1), 0.35)
    # the desk
    cv.shape(rect(0.52, 0.64, XMAX + 0.05, 0.92), vgrad('#5a3420', '#3a2010', 0.64, 0.92), bevel=0.01, gloss=0.2, shadow=0.4)
    cv.mul(rects([(0.56, 0.7, 0.72, 0.88), (0.76, 0.7, 0.94, 0.88)]) * 0.0 + sub(rects([(0.56, 0.7, 0.72, 0.88), (0.76, 0.7, 0.94, 0.88)]),
           rects([(0.565, 0.705, 0.715, 0.875), (0.765, 0.705, 0.935, 0.875)])), 0.4)
    # the banker behind the desk
    b = man(cv, 0.83, 0.82, 0.5, d=-1, cloth='#1e1c22', skin='#ecc4a4', arms=([(0.06, 0.4), (0.12, 0.33)], [(0.16, 0.56), (0.32, 0.58)]),
            legs=None, expr='calm', hair='long', hairc='#5a3a22', beard='short', beardc='#5a3a22', cap='top', capc='#141216', sleeve=0.85)
    cv.shape(poly([(0.79, 0.49), (0.87, 0.49), (0.86, 0.53), (0.83, 0.545), (0.8, 0.53)]), '#f6f4ee', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(rect(0.52, 0.62, XMAX + 0.05, 0.645), '#6a4028', bevel=0.004, gloss=0.4, shadow=0.35)
    # things on the desk: ink, quill, a stack of notes, a stamp
    cv.shape(ellp(0.93, 0.61, 0.025, 0.015), '#1e1e24', bevel=0.006, gloss=0.6, shadow=0.3)
    cv.shape(sline([(0.93, 0.6), (0.96, 0.52), (0.99, 0.46)], 0.008), '#f4f0e6', bevel=0.003, gloss=0.3, shadow=0.2)
    for k in range(4):
        cv.shape(rot(rect(0.85, 0.6 - 0.006 * k, 0.9, 0.62 - 0.006 * k), 4 * k, 0.875, 0.61), '#efe4c4', bevel=0.002, gloss=0.2, shadow=0.2, outline=0.4)
    # the merchant receiving the paper
    man(cv, 0.47, 0.99, 0.56, d=1, cloth='#7a4a2a', skin='#e0aa86', legc='#4a3424', shoe='#1e1610', arms=([(0.0, 0.5), (0.02, 0.36)], [(0.14, 0.62), (0.24, 0.66)]),
        legs='stand', expr='puzzled', hair='long', hairc='#2a1a10', beard='short', beardc='#2a1a10', look=(1, 0.2), sleeve=0.8)
    cv.shape(union(ell(0.465, 0.79, 0.05, 0.016), ell(0.465, 0.77, 0.03, 0.025)), '#2a1e18', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.shape(poly([(0.445, 0.605), (0.515, 0.605), (0.505, 0.64), (0.455, 0.64)]), '#f2f0e8', bevel=0.004, gloss=0.2, shadow=0.1, outline=0.45)
    # the note
    nm = rot(rect(0.58, 0.47, 0.67, 0.54), 8, 0.625, 0.505)
    cv.shape(nm, '#f2e6c4', bevel=0.004, gloss=0.2, shadow=0.4, outline=0.55)
    cv.over('#6a5a3a', rot(lines([((0.59, 0.485 + 0.008 * k), (0.62 + 0.03 * (k % 2), 0.485 + 0.008 * k)) for k in range(5)], 0.0022), 8, 0.625, 0.505) * nm * 0.6)
    cv.shape(rot(ells([(0.646, 0.52, 0.009, 0.009), (0.633, 0.524, 0.007, 0.007), (0.658, 0.512, 0.006, 0.006)]), 8, 0.625, 0.505), '#b8221a',
             bevel=0.004, gloss=0.6, shadow=0.15, outline=0.45, ow=0.003)
    cv.shape(ell(0.67, 0.505, 0.013), '#ecc4a4', bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5)
    cv.shape(ell(0.585, 0.515, 0.013), '#e0aa86', bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5)
    # the handcart loaded with plates of copper
    cv.shape(line([(0.44, 0.85), (0.56, 0.76)], 0.012), '#6a4428', bevel=0.004, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.09, 0.83, 0.47, 0.87), '#7a5030', bevel=0.006, gloss=0.3, shadow=0.4)
    for k in range(6):
        plate(cv, 0.3 + 0.006 * (k % 2), 0.805 - 0.02 * k, 0.28, 0.1, 0.22, '#e08a4c' if k % 2 else '#c8703a', top=(k == 5))
    cx_, cy_ = 0.19, 0.79
    pl = rot(rect(0.1, 0.58, 0.28, 0.79), -5, cx_, cy_)
    cv.shape(pl, agrad('#ffc088', '#8a3e14', 35), bevel=0.012, gloss=0.9, shadow=0.45, outline=0.6)
    cv.add('#fff4e0', pl * np.clip(1 - np.abs((XN + YN * 0.5) - 0.52) / 0.025, 0, 1) * 0.55)
    cv.add('#fff4e0', pl * np.clip(1 - np.abs((XN + YN * 0.5) - 0.6) / 0.012, 0, 1) * 0.35)
    pts_ = ((0.135, 0.615), (0.245, 0.615), (0.135, 0.755), (0.245, 0.755), (0.19, 0.685))
    stp = rot(union(*[ell(u, v, 0.019) for (u, v) in pts_]), -5, cx_, cy_)
    cv.shape(stp, '#a8541e', bevel=0.006, depth=-1, gloss=0.6, shadow=0, outline=0.6)
    inner = rot(union(*[union(ring(u, v, 0.012, 0.012, 0.0025), ell(u, v, 0.004)) for (u, v) in pts_]), -5, cx_, cy_)
    cv.shape(inner, '#e89a5a', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    wheel(cv, 0.15, 0.9, 0.055, '#5a3a1e', 8, sh=0.35)
    wheel(cv, 0.41, 0.9, 0.055, '#5a3a1e', 8, sh=0.35)
    return fin(cv)


# -------------------------------------------------------------- 9. the voice in the machine (1878)
@reg
def hz_zb_voice_in_the_machine():
    cv = Canvas(7109)
    cv.fill(vgrad('#24160e', '#4a3020', 0.0, 0.7))
    # tiers of the lecture hall with a dim audience
    for k, y in enumerate((0.3, 0.4, 0.5)):
        cv.shape(band(y, y + 0.025), '#5a3a24', bevel=0.004, gloss=0.3, shadow=0.3)
        hs = ells([(x + 0.03 * (k % 2), y - 0.02, 0.018, 0.022) for x in np.arange(XMIN, XMAX, 0.07)])
        sh_ = rects([(x + 0.03 * (k % 2) - 0.025, y - 0.005, x + 0.03 * (k % 2) + 0.025, y + 0.01) for x in np.arange(XMIN, XMAX, 0.07)])
        cv.shape(union(hs, sh_), mix('#1a120c', '#6a4a34', 0.25 + 0.1 * k), bevel=0.006, gloss=0.1, shadow=0.2, outline=0.3)
    # blackboard with a chalk wave
    bb = rect(0.3, 0.06, 0.7, 0.25)
    cv.shape(sub(rect(0.29, 0.05, 0.71, 0.26), bb), '#6a4428', bevel=0.005, gloss=0.3, shadow=0.3)
    cv.over('#24302a', bb)
    cv.over('#e8e8dc', line([(0.32 + 0.36 * t, 0.155 + 0.05 * math.sin(t * 28) * math.exp(-t * 2.5)) for t in np.linspace(0, 1, 80)], 0.003) * 0.8)
    cv.over('#e8e8dc', ring(0.37, 0.1, 0.02, 0.02, 0.0025) * 0.6)
    # gaslights
    for x in (0.1, 0.9):
        cv.shape(line([(x, 0.18), (x, 0.24), (x + (0.03 if x < 0.5 else -0.03), 0.24)], 0.008), '#c8a050', bevel=0.003, gloss=0.6, shadow=0.3)
        cv.glow(ell(x, 0.15, 0.02), '#ffd070', 0.12, 0.9)
        cv.shape(ellp(x, 0.15, 0.012, 0.024), '#fff4c0', bevel=0.004, gloss=0.4, shadow=0, outline=0.2)
        cv.add('#ffc870', rmask(x, 0.15, 0.5) ** 2 * 0.3)
    cv.add('#ffd090', rmask(0.5, 0.55, 0.5) ** 2 * 0.25)
    # the demonstrator (right) behind the table
    man(cv, 0.84, 0.98, 0.56, d=-1, cloth='#2a2a34', skin='#e8bc9c', arms=([(0.1, 0.48), (0.14, 0.4)], [(0.17, 0.52), (0.15, 0.71)]),
        legs=None, expr='calm', hair='short', hairc='#6a4020', beard='short', beardc='#6a4020', look=(1, 0.5))
    # the outraged academician (left)
    b = man(cv, 0.2, 0.98, 0.58, d=1, cloth='#18161c', skin='#ecc8ac', arms=([(0.02, 0.5), (0.06, 0.4)], [(0.15, 0.78), (0.28, 0.95)]),
            legs=None, expr='rage', hair='bald', hairc='#f4f2ee', beard='long', beardc='#f4f2ee', nose=0.3, blush=0.6, sleeve=0.9)
    hx, hy = b['hands'][1]
    cv.shape(line([(hx, hy), (hx + 0.035, hy - 0.01)], 0.008), '#ecc8ac', bevel=0.003, gloss=0.2, shadow=0.1, outline=0.5)
    glasses(cv, *b['head'], d=1)
    cv.shape(poly([(0.165, 0.565), (0.24, 0.565), (0.23, 0.6), (0.17, 0.6)]) * 0.0 + ell(0.2, 0.57, 0.03, 0.012) * 0.0, '#ffffff')
    motion(cv, [[(0.12, 0.3), (0.1, 0.27)], [(0.15, 0.28), (0.15, 0.25)], [(0.18, 0.29), (0.2, 0.26)]], '#ffffff', 0.004, 0.7)
    # the table with green baize
    cv.shape(rect(0.14, 0.66, 0.86, 0.69), '#2e5a3a', bevel=0.005, gloss=0.3, shadow=0.4)
    cv.shape(rect(0.15, 0.69, 0.85, 0.95), vgrad('#2a5236', '#1a3422', 0.69, 0.95), bevel=0.01, gloss=0.15, shadow=0.4)
    cv.over('#d8b050', rect(0.15, 0.7, 0.85, 0.71) * 0.7)
    # the tinfoil phonograph
    cv.shape(rect(0.33, 0.62, 0.67, 0.665), '#6a3e20', bevel=0.006, gloss=0.4, shadow=0.4)
    brass = '#d8a838'
    cv.shape(union(rect(0.355, 0.48, 0.375, 0.625), rect(0.625, 0.48, 0.645, 0.625)), brass, bevel=0.005, gloss=0.7, shadow=0.3)
    cv.shape(rect(0.3, 0.515, 0.7, 0.527), '#b8a888', bevel=0.003, gloss=0.6, shadow=0.25)
    cv.mul(lines([((x, 0.515), (x + 0.006, 0.527)) for x in np.arange(0.3, 0.38, 0.006)], 0.002), 0.4)
    cyl = rrect(0.395, 0.455, 0.605, 0.585, 0.02)
    cv.shape(cyl, vgrad('#f4f6f8', '#8a9098', 0.455, 0.585), bevel=0.03, gloss=0.8, shadow=0.35)
    cv.mul(cyl * lines([((x, 0.46), (x + 0.004, 0.58)) for x in np.arange(0.405, 0.6, 0.008)], 0.0018), 0.25)
    cv.shape(union(rect(0.39, 0.46, 0.402, 0.58), rect(0.598, 0.46, 0.61, 0.58)), brass, bevel=0.004, gloss=0.7, shadow=0, outline=0.45)
    crank = union(line([(0.7, 0.52), (0.72, 0.58)], 0.008), line([(0.72, 0.58), (0.75, 0.58)], 0.012))
    cv.shape(crank, '#3a3a3e', bevel=0.003, gloss=0.6, shadow=0.3)
    cv.shape(ell(0.758, 0.58, 0.016), '#ecc8a8', bevel=0.006, gloss=0.2, shadow=0.15, outline=0.5)
    # the mouthpiece and diaphragm
    cv.shape(line([(0.5, 0.62), (0.5, 0.6)], 0.01), brass, bevel=0.003, gloss=0.6, shadow=0.2)
    cv.shape(ell(0.5, 0.6, 0.032, 0.03), '#b8862a', bevel=0.01, gloss=0.7, shadow=0.3)
    cv.shape(ell(0.5, 0.6, 0.02, 0.019), '#e8c050', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(ell(0.5, 0.6, 0.009), '#2a1a0c', bevel=0, shadow=0, outline=0.3)
    for k in range(3):
        cv.add('#ffe8a0', arc(0.5, 0.6, 0.06 + 0.035 * k, 0.05 + 0.03 * k, 100, 170, 0.004) * (0.8 - 0.2 * k))
        cv.add('#ffe8a0', arc(0.5, 0.6, 0.06 + 0.035 * k, 0.05 + 0.03 * k, 10, 80, 0.004) * (0.8 - 0.2 * k))
    return fin(cv)


# -------------------------------------------------------------- 10. cut the rope (New York, 1854)
@reg
def hz_zb_cut_the_rope():
    cv = Canvas(7110)
    cv.fill(vgrad('#dfeaf2', '#9aa8b4', 0.0, 1.0))
    # the iron-and-glass vault
    ribs = Z()
    for rx in (0.62, 0.78, 0.95, 1.15):
        ribs = union(ribs, arc(0.5, 0.62, rx, rx * 0.85, 180, 360, 0.006))
    for a in np.linspace(185, 355, 15):
        t = math.radians(a)
        ribs = union(ribs, line([(0.5 + 0.55 * math.cos(t), 0.62 + 0.47 * math.sin(t)), (0.5 + 1.3 * math.cos(t), 0.62 + 1.1 * math.sin(t))], 0.004))
    cv.add('#ffffff', np.clip(noise(cv.rng, 6, 2) - 0.4, 0, 1) * 0.4 * vmask(0.5, 0.0))
    cv.over('#4a5662', ribs * vmask(0.6, 0.3) * 0.9)
    # side galleries
    for (x0, x1) in ((XMIN - 0.05, 0.22), (0.78, XMAX + 0.05)):
        cv.shape(rect(x0, 0.5, x1, 0.53), '#6a7682', bevel=0.004, gloss=0.3, shadow=0.3)
        cv.over('#4a5662', rect(x0, 0.43, x1, 0.5) * lines([((x, 0.43), (x, 0.5)) for x in np.arange(x0, x1, 0.02)] + [((x0, 0.435), (x1, 0.435))], 0.003))
        hs = ells([(x, 0.415, 0.012, 0.014) for x in np.arange(x0 + 0.02, x1, 0.035)])
        cv.shape(hs, '#7a6a64', bevel=0.004, gloss=0.1, shadow=0.1, outline=0.3)
        cv.shape(rects([(x0, 0.53, x0 + 0.02, 1.0)]) if x0 > 0 else Z(), '#5a6672', bevel=0.004)
    cv.over(vgrad('#a8a49c', '#7a766e', 0.84, 1.0), band(0.84, 1.1))
    # the guide rails with their teeth
    for (x, sgn) in ((0.31, 1), (0.69, -1)):
        r_ = rect(x - 0.022, 0.07, x + 0.022, 0.86)
        cv.shape(r_, hgrad('#6a5a48', '#3a3028', x - 0.022, x + 0.022), bevel=0.008, gloss=0.3, shadow=0.4)
        teeth = polys([[(x + sgn * 0.022, y), (x + sgn * 0.036, y + 0.012), (x + sgn * 0.022, y + 0.018)] for y in np.arange(0.1, 0.84, 0.018)])
        cv.shape(teeth, '#4a4a50', bevel=0.002, gloss=0.6, shadow=0.15, outline=0.45, ow=0.003)
    cv.shape(rect(0.26, 0.05, 0.84, 0.085), '#5a4a3a', bevel=0.006, gloss=0.3, shadow=0.35)
    for px in (0.5, 0.79):
        cv.shape(ell(px, 0.105, 0.025), '#3a3a40', bevel=0.008, gloss=0.6, shadow=0.3)
        cv.shape(ell(px, 0.105, 0.007), '#b8b8b0', bevel=0.002, gloss=0.6, shadow=0)
    # the rope: spring - pulley - pulley - down to the winch
    rope = lines([[(0.5, 0.27), (0.5, 0.11)], [(0.5, 0.082), (0.79, 0.082)], [(0.814, 0.105), (0.814, 0.83)]], 0.006)
    cv.shape(rope, '#c8b088', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(rect(0.79, 0.83, 0.86, 0.87), '#5a3a20', bevel=0.005, gloss=0.3, shadow=0.35)
    cv.shape(ellp(0.825, 0.82, 0.03, 0.02), '#7a5230', bevel=0.006, gloss=0.3, shadow=0.3)
    # the platform with the wagon spring
    cv.shape(arc(0.5, 0.33, 0.15, 0.06, 180, 360, 0.012), '#3a3a40', bevel=0.004, gloss=0.6, shadow=0.3)
    cv.shape(union(line([(0.35, 0.33), (0.35, 0.42)], 0.008), line([(0.65, 0.33), (0.65, 0.42)], 0.008)), '#5a4a3a', bevel=0.003, gloss=0.3, shadow=0.3)
    cv.shape(union(poly([(0.332, 0.32), (0.352, 0.31), (0.352, 0.34)]), poly([(0.668, 0.32), (0.648, 0.31), (0.648, 0.34)])), '#2a2a2e', bevel=0.002, gloss=0.6, shadow=0)
    for (x0, x1, y0) in ((0.37, 0.43, 0.37), (0.56, 0.61, 0.375)):
        cv.shape(rect(x0, y0, x1, 0.42), '#b08a58', bevel=0.006, gloss=0.25, shadow=0.3)
        cv.mul(rect(x0, y0, x1, 0.42) * lines([((x0, (y0 + 0.42) / 2), (x1, (y0 + 0.42) / 2))], 0.003), 0.3)
    b = man(cv, 0.5, 0.42, 0.26, d=1, cloth='#1e1c22', skin='#ecc4a4', legc='#3a3a40', shoe='#141414',
            arms=([(-0.06, 0.5), (-0.02, 0.38)], [(0.14, 0.82), (0.2, 1.0)]), legs='stand', expr='grin', hair='short', hairc='#3a2414',
            beard='full', beardc='#3a2414', sleeve=0.9)
    hx, hy = b['hands'][1]
    th = union(rect(hx - 0.016, hy - 0.05, hx + 0.016, hy - 0.006), ell(hx, hy - 0.006, 0.03, 0.007))
    cv.shape(th, '#141216', bevel=0.004, gloss=0.5, shadow=0.2)
    cv.shape(ell(hx, hy, 0.009), '#ecc4a4', bevel=0.003, gloss=0.2, shadow=0, outline=0.5)
    cv.shape(rect(0.33, 0.42, 0.67, 0.44), '#8a6438', bevel=0.005, gloss=0.3, shadow=0.45)
    cv.shape(rect(0.34, 0.44, 0.66, 0.455), '#5a3e22', bevel=0.004, gloss=0.2, shadow=0.3)
    # the assistant with the axe
    man(cv, 0.93, 0.98, 0.4, d=-1, cloth='#c8c0b0', skin='#d8a07a', legc='#4a4038', shoe='#1e1a16',
        arms=([(0.08, 0.84), (0.18, 0.96)], [(0.1, 0.86), (0.2, 0.98)]), legs='brace', expr='strain', hair='short', hairc='#2a1a10',
        cap='flat', capc='#5a4a3a', lean=0.04)
    ax0, ay0 = 0.93 - 0.2 * 0.4, 0.98 - 0.98 * 0.4
    cv.shape(line([(ax0 + 0.01, ay0 + 0.01), (ax0 - 0.07, ay0 + 0.1)], 0.008), '#8a6a40', bevel=0.003, gloss=0.3, shadow=0.25)
    cv.shape(poly([(ax0 - 0.065, ay0 + 0.075), (ax0 - 0.1, ay0 + 0.1), (ax0 - 0.085, ay0 + 0.13), (ax0 - 0.06, ay0 + 0.105)]), '#b8bcc4', bevel=0.003, gloss=0.8, shadow=0.2)
    motion(cv, [arcpts(ax0, ay0 + 0.03, 0.12, 0.1, 160, 200, 8), arcpts(ax0, ay0 + 0.03, 0.14, 0.12, 165, 195, 8)], '#ffffff', 0.004, 0.8)
    # the gasping crowd
    crowd = [(0.04, '#3a3040', '#e0b090', 'top', 'gasp'), (0.14, '#7a2a3a', '#ecc4a4', 'bonnet', 'gasp'), (0.25, '#2a3a4a', '#d8a07a', 'top', 'surprise'),
             (0.36, '#5a4a3a', '#e8bc9c', 'bowl', 'gasp'), (0.48, '#3a5a4a', '#ecc4a4', 'bonnet', 'awe'), (0.6, '#1e1e24', '#d49a78', 'top', 'gasp'),
             (0.72, '#6a5a7a', '#e0b090', 'bonnet', 'surprise')]
    for i, (x, c, sk, hk, ex) in enumerate(crowd):
        if hk == 'bonnet':
            bb = man(cv, x, 1.12, 0.36, d=1 if i % 2 else -1, cloth=c, skin=sk, legs=None, expr=ex, hair='long', hairc='#5a3420', look=(0, -1),
                     arms=(None, [(0.08, 0.6), (0.06, 0.8)] if i == 4 else None))
            hx_, hy_, hr_ = bb['head']
            cv.shape(union(ell(hx_, hy_ - 0.35 * hr_, 1.25 * hr_, 0.95 * hr_) * band(-1, hy_ + 0.1 * hr_)) * sub(Z() + 1, ell(hx_ + (0.15 if i % 2 else -0.15) * hr_, hy_ + 0.1 * hr_, 0.85 * hr_, 0.9 * hr_)),
                     '#e8d8b8' if i != 4 else '#c8d8e8', bevel=0.008, gloss=0.3, shadow=0.1, outline=0.5)
        else:
            man(cv, x, 1.12, 0.38, d=1 if i % 2 else -1, cloth=c, skin=sk, legs=None, expr=ex, hair='short', hairc='#3a2414', look=(0, -1),
                cap='top' if hk == 'top' else 'flat', capc='#1a181c' if hk == 'top' else '#6a5a4a', beard='short' if i == 2 else None)
    return fin(cv)


# -------------------------------------------------------------- 11. dung from the rainless islands (guano, 1840s)
@reg
def hz_zb_guano_islands():
    cv = Canvas(7111)
    cv.fill(vgrad('#727a84', '#cac8c0', 0.0, 0.56))
    n = noise(cv.rng, 3, 4)
    cv.over('#e8e6e0', np.clip((n - 0.5) * 2.0, 0, 1) * 0.45 * vmask(0.56, 0.0))
    # warehouses across the harbour
    for (x0, x1, t) in ((0.55, 0.78, 0.4), (0.78, 1.0, 0.43), (1.0, XMAX + 0.05, 0.38), (XMIN - 0.05, 0.0, 0.42)):
        cv.shape(rect(x0, t, x1, 0.56), '#8a7a70', bevel=0.006, gloss=0.1, shadow=0.15, outline=0.3)
        cv.shape(poly([(x0, t), ((x0 + x1) / 2, t - 0.05), (x1, t)]), '#5a5660', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
        cv.over('#9a9a98', rect(x0, t - 0.06, x1, 0.56) * 0.35)
    cv.over(vgrad('#6a7470', '#4a5450', 0.55, 0.68), band(0.55, 0.68))
    cv.add('#ffffff', band(0.55, 0.68) * np.clip(np.sin(YN * 600 + np.sin(XN * 30) * 2) - 0.85, 0, 1) * 0.4)
    # the guano ship, tarred black
    sqship(cv, 0.36, 0.635, 0.52, 0.0, hull='#201c1a', sail='#6e665a', sails=False, masts=3, sh=0.3)
    cv.over('#e8e2d0', rect(0.13, 0.535, 0.6, 0.545) * 0.0)
    # the quay
    quay = band(0.66, 1.1)
    cv.over(vgrad('#9a9286', '#6e675e', 0.66, 1.0), quay)
    cv.mul(quay * lines([((XMIN, y), (XMAX, y)) for y in (0.7, 0.76, 0.84, 0.94)] + [((x, 0.66), (x * 1.4 - 0.2, 1.1)) for x in np.arange(-0.3, 1.4, 0.09)], 0.003), 0.25)
    cv.shape(band(0.655, 0.675), '#5a5248', bevel=0.004, gloss=0.2, shadow=0.3)
    cv.shape(rect(0.62, 0.62, 0.65, 0.68), '#2a2624', bevel=0.004, gloss=0.4, shadow=0.3)
    # the gangplank and the first docker coming down
    cv.shape(poly([(0.53, 0.55), (0.56, 0.545), (0.66, 0.69), (0.62, 0.7)]), '#8a6a44', bevel=0.004, gloss=0.3, shadow=0.35)
    for (x, base, s, sk, c, sc) in ((0.585, 0.615, 0.26, '#c8906a', '#7a6a5a', '#a83a2a'), (0.38, 0.97, 0.5, '#d8a07a', '#5a6a7a', '#3a5a9a')):
        b = man(cv, x, base, s, d=1, cloth=c, skin=sk, legc='#4a4038', shoe='#2a2018', arms=([(-0.08, 0.76), (-0.1, 0.86)], [(0.08, 0.5), (0.16, 0.56)]),
                legs='walk', expr='strain', hair='short', hairc='#2a1a10', cap='flat', capc='#3a3430', lean=0.05, sleeve=0.7)
        hx, hy, hr = b['head']
        sack = ellp(hx - 0.11 * s, hy + 0.0 * s, 0.17 * s, 0.1 * s, -25)
        cv.shape(sack, '#e4ddc8', bevel=0.02 * s, gloss=0.15, shadow=0.3, outline=0.55)
        cv.over('#ffffff', blur(sack, 0.01) * 0.2)
        scarf(cv, b, sc, 1)
    # the heap of pale sacks and its dust
    es = []
    for j in range(4):
        for i in range(6 - j):
            es.append((0.645 + 0.052 * i + 0.026 * j, 0.8 - 0.045 * j, 0.034, 0.024))
    for k, e in enumerate(es):
        m = ellp(e[0], e[1], e[2], e[3], (k * 37) % 20 - 10)
        cv.shape(m, mix('#ece6d4', '#d8cfb6', (k * 0.37) % 1), bevel=0.012, gloss=0.15, shadow=0.35, outline=0.5)
        cv.mul(m * line([(e[0] - 0.01, e[1] - 0.005), (e[0] + 0.01, e[1] + 0.005)], 0.002), 0.3)
    dust = blur(ells([(0.72, 0.64, 0.14, 0.07), (0.6, 0.72, 0.1, 0.05), (0.84, 0.6, 0.1, 0.07)], soft=2.0), 0.04)
    cv.over('#f4f2ec', dust * np.clip(noise(cv.rng, 10, 2) * 1.4 - 0.2, 0, 1) * 0.45)
    # the farmers in smocks with their cart
    wheel(cv, 0.98, 0.84, 0.07, '#6a4a2a', 10, sh=0.35)
    cv.shape(rect(0.86, 0.72, XMAX + 0.05, 0.78), '#8a6438', bevel=0.006, gloss=0.3, shadow=0.35)
    cv.shape(ells([(0.9 + 0.05 * i, 0.71, 0.03, 0.02) for i in range(5)]), '#e4ddc8', bevel=0.01, gloss=0.1, shadow=0.2, outline=0.5)
    cv.shape(line([(0.86, 0.75), (0.76, 0.8)], 0.008), '#6a4a2a', bevel=0.003, gloss=0.3, shadow=0.3)
    man(cv, 0.86, 0.99, 0.5, d=-1, cloth='#c8ccc4', skin='#e0a882', legc='#6a5a46', shoe='#3a2a1a', arms=([(0.02, 0.48), (0.04, 0.36)], [(0.1, 0.5), (0.12, 0.38)]),
        legs='stand', robe=0.3, expr='sniff', hair='short', hairc='#8a5a2a', beard='short', beardc='#8a5a2a', cap='akubra', capc='#4a3a2a', sleeve=0.85)
    return fin(cv)


# -------------------------------------------------------------- 12. air in the tyres (Belfast, 1887)
@reg
def hz_zb_tricycle_tyres():
    cv = Canvas(7112)
    cv.fill(vgrad('#b0b8c0', '#d8dcd8', 0.0, 0.12))
    wall = rect(XMIN - 0.05, 0.1, XMAX + 0.05, 0.64)
    cv.shape(wall, vgrad('#b04a34', '#8a3626', 0.1, 0.64), bevel=0.0, gloss=0.0, shadow=0, outline=0)
    bricks(cv, wall, 0.05, 0.022, '#d8ccc0', 0.55, 0.2)
    cv.shape(band(0.08, 0.11), '#5a5a5e', bevel=0.005, gloss=0.3, shadow=0.3)
    # a sash window and a green door
    w = rect(0.1, 0.18, 0.28, 0.42)
    cv.shape(sub(rect(0.09, 0.17, 0.29, 0.44), w), '#f2eee4', bevel=0.005, gloss=0.3, shadow=0.35)
    cv.over(vgrad('#3a4a58', '#5a6a78', 0.18, 0.42), w)
    cv.over('#f2eee4', w * lines([((0.19, 0.18), (0.19, 0.42)), ((0.1, 0.3), (0.28, 0.3))], 0.008))
    cv.add('#ffffff', w * poly([(0.1, 0.18), (0.15, 0.18), (0.12, 0.3), (0.1, 0.3)]) * 0.3)
    cv.shape(rect(0.08, 0.43, 0.3, 0.455), '#d8d0c4', bevel=0.004, gloss=0.2, shadow=0.35)
    dr = rect(0.74, 0.24, 0.9, 0.64)
    cv.shape(sub(rect(0.725, 0.225, 0.915, 0.64), dr), '#e8e2d4', bevel=0.005, gloss=0.3, shadow=0.35)
    cv.shape(dr, '#2a5a3e', bevel=0.008, gloss=0.4, shadow=0.0)
    cv.mul(sub(rects([(0.755, 0.26, 0.885, 0.42), (0.755, 0.45, 0.885, 0.62)]), rects([(0.762, 0.267, 0.878, 0.413), (0.762, 0.457, 0.878, 0.613)])), 0.35)
    cv.shape(ell(0.88, 0.45, 0.008), '#d8b050', bevel=0.003, gloss=0.7, shadow=0.2)
    cv.shape(rect(XMIN - 0.05, 0.6, XMAX + 0.05, 0.64), '#6a6660', bevel=0.004, gloss=0.2, shadow=0.3)
    cobbles(cv, 0.64, 1.0, '#9a968e', '#4a4844', cv.rng)
    # the boy on his tricycle
    tyre = '#efe2bc'
    cv.mul(blur(ellp(0.42, 0.93, 0.2, 0.02), 0.01), 0.4)
    wheel(cv, 0.28, 0.835, 0.06, '#2a2a2e', 10, tyre=tyre, tw=0.024, hub='#8a8a8e', sh=0.2)
    cv.shape(union(line([(0.33, 0.85), (0.53, 0.66)], 0.012), line([(0.33, 0.85), (0.4, 0.72)], 0.01), line([(0.4, 0.72), (0.52, 0.68)], 0.01)),
             '#2a2a30', bevel=0.004, gloss=0.6, shadow=0.3)
    cv.shape(line([(0.53, 0.66), (0.555, 0.83)], 0.012), '#2a2a30', bevel=0.004, gloss=0.6, shadow=0.3)
    cv.shape(ellp(0.4, 0.705, 0.04, 0.014), '#5a3a22', bevel=0.005, gloss=0.4, shadow=0.3)
    sk = '#f0c8a8'
    man(cv, 0.4, 0.9, 0.42, d=1, cloth='#2a3a6a', skin=sk, legc=sk, shoe='#2a1e18',
        arms=([(0.18, 0.5), (0.28, 0.58)], [(0.2, 0.5), (0.3, 0.57)]), legs=([(0.28, 0.42), (0.36, 0.23)], [(0.24, 0.4), (0.4, 0.17)]),
        expr='delight', hair='short', hairc='#8a4a1a', cap='flat', capc='#6a5a48', lean=0.06, blush=0.5)
    cv.shape(rect(0.4 + 0.42 * 0.17, 0.9 - 0.42 * 0.42, 0.4 + 0.42 * 0.33, 0.9 - 0.42 * 0.36), '#3a3a40', bevel=0.003, gloss=0.3, shadow=0.1) if False else None
    cv.shape(line([(0.5, 0.645), (0.53, 0.66), (0.56, 0.64)], 0.008), '#2a2a30', bevel=0.003, gloss=0.6, shadow=0.2)
    wheel(cv, 0.555, 0.83, 0.07, '#2a2a2e', 12, tyre=tyre, tw=0.026, hub='#8a8a8e', sh=0.3)
    wheel(cv, 0.33, 0.85, 0.06, '#2a2a2e', 10, tyre=tyre, tw=0.024, hub='#8a8a8e', sh=0.3)
    motion(cv, [[(0.2, 0.76), (0.12, 0.76)], [(0.19, 0.82), (0.1, 0.82)], [(0.22, 0.7), (0.15, 0.7)]], '#ffffff', 0.005, 0.8)
    # father with the pump
    b = man(cv, 0.82, 0.99, 0.6, d=-1, cloth='#f2eee4', skin='#ecc0a0', legc='#3a3430', shoe='#1e1a16',
            arms=([(0.04, 0.48), (0.08, 0.36)], [(0.12, 0.5), (0.2, 0.42)]), legs='stand', expr='laugh', hair='short', hairc='#6a3a1a',
            beard='full', beardc='#6a3a1a', sleeve=0.9)
    vest = poly([(0.77, 0.6), (0.87, 0.6), (0.875, 0.78), (0.765, 0.78)]) * b['mask']
    cv.shape(vest, '#5a4a6a', bevel=0.01, gloss=0.3, shadow=0.0, outline=0.4)
    cv.over('#f2eee4', poly([(0.8, 0.6), (0.84, 0.6), (0.82, 0.66)]))
    cv.shape(sline([(0.79, 0.69), (0.81, 0.705), (0.835, 0.7)], 0.003), '#e8c050', bevel=0.001, gloss=0.8, shadow=0, outline=0.3, ow=0.002)
    hx, hy = b['hands'][1]
    cv.shape(rect(hx - 0.016, hy - 0.005, hx + 0.016, hy + 0.15), hgrad('#f0d070', '#a8782a', hx - 0.016, hx + 0.016), bevel=0.008, gloss=0.8, shadow=0.35)
    cv.shape(rrect(hx - 0.045, hy - 0.016, hx + 0.045, hy + 0.002, 0.006), '#7a5230', bevel=0.005, gloss=0.4, shadow=0.2)
    cv.shape(rect(hx - 0.035, hy + 0.145, hx + 0.035, hy + 0.16), '#3a3a40', bevel=0.003, gloss=0.4, shadow=0.3)
    cv.shape(sline([(hx - 0.005, hy + 0.12), (hx - 0.05, hy + 0.15), (hx - 0.1, hy + 0.12), (0.6, 0.8)], 0.005), '#3a2a20', bevel=0.002, gloss=0.4, shadow=0.2)
    cv.shape(ell(hx, hy, 0.016), '#ecc0a0', bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5)
    return fin(cv)


# -------------------------------------------------------------- 13. the ball that never finished (Cleveland, 1952)
@reg
def hz_zb_coronation_ball():
    cv = Canvas(7113)
    cv.fill(vgrad('#080a1c', '#1c1838', 0.0, 0.3))
    sparkles(cv, 15, XMIN, 0.01, XMAX, 0.06, '#ffffff', 0.0015, 0.003, a=0.6, glow=0.2)
    fac = rect(XMIN - 0.05, 0.05, XMAX + 0.05, 0.8)
    cv.over(vgrad('#3a1a18', '#7a3424', 0.05, 0.6), fac)
    bricks(cv, fac, 0.045, 0.02, '#1e0e0c', 0.5, 0.2)
    cv.shape(band(0.03, 0.06), '#5a4a48', bevel=0.004, gloss=0.2, shadow=0.3)
    for x in (0.0, 0.15, 0.85, 1.0, 1.15, -0.15):
        wm = union(rect(x - 0.035, 0.1, x + 0.035, 0.2), ell(x, 0.1, 0.035, 0.03))
        cv.shape(wm, '#141426', bevel=0.004, depth=-1, gloss=0.2, shadow=0, outline=0.5)
        cv.add('#4a5aa8', wm * vmask(0.2, 0.08) * 0.3)
    # the doors: two shut, the middle one open on the stage
    for (x0, x1) in ((0.22, 0.38), (0.62, 0.78)):
        dm = rect(x0, 0.42, x1, 0.75)
        cv.shape(dm, '#2a1e1c', bevel=0.006, gloss=0.3, shadow=0, outline=0.6)
        cv.add('#6a5a7a', rects([(x0 + 0.02, 0.45, (x0 + x1) / 2 - 0.01, 0.6), ((x0 + x1) / 2 + 0.01, 0.45, x1 - 0.02, 0.6)]) * 0.35)
    st = rect(0.41, 0.4, 0.59, 0.75)
    cv.over(vgrad('#3a1a30', '#8a3a2a', 0.4, 0.75), st)
    cv.add('#ffe0a0', st * blur(poly([(0.5, 0.4), (0.45, 0.62), (0.56, 0.62)]), 0.01) * 0.5)
    cv.over('#5a2a14', rect(0.41, 0.6, 0.59, 0.75) * 0.9)
    sax = man(cv, 0.5, 0.6, 0.19, d=1, cloth='#1a1a22', skin='#6a4028', legc='#141418', arms=([(0.12, 0.6), (0.14, 0.5)], [(0.16, 0.6), (0.18, 0.72)]),
              legs='stand', expr='sing', hair='short', hairc='#0e0a08', tilt=-15, sh=0.15)
    cv.shape(union(sline([(0.52, 0.47), (0.535, 0.5), (0.535, 0.54), (0.52, 0.565)], 0.009), ell(0.512, 0.56, 0.013, 0.01)), '#e8b838',
             bevel=0.003, gloss=0.8, shadow=0.1, outline=0.5, ow=0.003)
    cv.glow(ell(0.52, 0.53, 0.02), '#ffd870', 0.03, 0.4)
    cv.shape(sub(rect(0.4, 0.39, 0.6, 0.76), st), '#1a1210', bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    # the marquee with bulbs and neon tubes
    mq = rect(0.05, 0.22, 0.95, 0.36)
    cv.shape(union(mq, poly([(0.03, 0.36), (0.97, 0.36), (0.95, 0.4), (0.05, 0.4)])), vgrad('#2a2430', '#141018', 0.22, 0.4), bevel=0.008, gloss=0.3, shadow=0.5)
    cv.over('#ffe8b0', poly([(0.05, 0.38), (0.95, 0.38), (0.94, 0.4), (0.06, 0.4)]) * 0.8)
    bulbs = ells([(x, y, 0.006, 0.006) for x in np.arange(0.07, 0.94, 0.026) for y in (0.235, 0.345)] +
                 [(x, y, 0.006, 0.006) for x in (0.065, 0.935) for y in np.arange(0.26, 0.34, 0.024)])
    cv.glow(bulbs, '#ffd070', 0.02, 0.9)
    cv.over('#fff6d0', bulbs)
    neon_r = union(line([(0.12, 0.27), (0.88, 0.27)], 0.006), line([(0.12, 0.31), (0.3, 0.31)], 0.006), line([(0.7, 0.31), (0.88, 0.31)], 0.006))
    neon_b = union(sline([(0.34, 0.31), (0.38, 0.29), (0.42, 0.32), (0.46, 0.29), (0.5, 0.32), (0.54, 0.29), (0.58, 0.32), (0.62, 0.29), (0.66, 0.31)], 0.006),
                   star(0.21, 0.305, 0.02, 5, 0.45), star(0.79, 0.305, 0.02, 5, 0.45))
    cv.glow(neon_r, '#ff2a4a', 0.035, 1.0)
    cv.over('#ffb0c0', neon_r)
    cv.glow(neon_b, '#3a8aff', 0.035, 1.0)
    cv.over('#c0e0ff', neon_b)
    cv.add('#ff3050', vmask(0.4, 0.75) * band(0.4, 1.1) * hmask(-0.2, 0.5) * 0.12)
    cv.add('#3060ff', vmask(0.4, 0.75) * band(0.4, 1.1) * (1 - hmask(0.5, 1.2)) * 0.12)
    cv.over(vgrad('#2a2228', '#1a1418', 0.78, 1.0), band(0.79, 1.1))
    # the crowd pushing in
    skins = ['#ecc4a4', '#d8a07a', '#8a5a3a', '#e8b896', '#6a4028', '#f0c8a8']
    cl = ['#8a7050', '#4a5a6a', '#6a2a2a', '#3a4a3a', '#7a6a5a', '#2a3a5a', '#9a8a6a']
    caps = ['fedora', None, 'flat', 'fedora', None, 'fedora', 'flat']
    k = 0
    for (base, s, xs) in ((0.86, 0.26, np.arange(0.02, 1.0, 0.085)), (0.98, 0.34, np.arange(-0.02, 1.05, 0.13)), (1.13, 0.44, np.arange(0.05, 1.0, 0.2))):
        for x in xs:
            if abs(x - 0.5) < 0.12 and s < 0.3:
                k += 1
                continue
            dd = 1 if x < 0.5 else -1
            up = (k % 3 == 0)
            b = man(cv, x, base, s, d=dd, cloth=cl[k % 7], skin=skins[k % 6], legs=None, expr=('shout', 'laugh', 'shoutw', 'grin')[k % 4],
                    hair=('short', 'tousled', 'long', 'short')[k % 4], hairc=('#2a1a10', '#8a5a2a', '#1a1010', '#c8a060')[k % 4],
                    arms=(None, [(0.1, 0.82), (0.14, 1.0)] if up else None), cap=caps[k % 7], capc=('#5a4a3a', '#3a3a42', '#7a5a3a')[k % 3],
                    lean=0.06, sh=0.3)
            if up and b['hands'][1]:
                hx, hy = b['hands'][1]
                cv.shape(rot(rect(hx - 0.012 * s / 0.3, hy - 0.025 * s / 0.3, hx + 0.012 * s / 0.3, hy - 0.002), 15 * dd, hx, hy), '#f4e8c8',
                         bevel=0.002, gloss=0.2, shadow=0.15, outline=0.5)
            rim(cv, b['mask'], '#ff4060' if x < 0.5 else '#4080ff', 0, -1, 0.5, 0.006)
            k += 1
    # police and a fireman holding the line
    for (x, dd) in ((0.3, 1), (0.7, -1)):
        man(cv, x, 0.94, 0.4, d=0, cloth='#1e2a4a', skin='#e8b896', arms=([(-0.2, 0.62), (-0.34, 0.62)], [(0.2, 0.62), (0.34, 0.62)]),
            legs=None, expr='stern', hair='short', hairc='#2a1a10', cap='cap', capc='#1a2240', sleeve=0.9)
    man(cv, 0.12, 0.94, 0.4, d=1, cloth='#c8a868', skin='#d8a07a', arms=([(0.02, 0.5), (0.1, 0.5)], [(0.16, 0.58), (0.3, 0.6)]), legs=None,
        expr='shout', hair='short', hairc='#2a1a10', cap='fire', capc='#1a1a1e', sleeve=0.9)
    # tickets in the air
    for i in range(12):
        x, y = 0.08 + 0.85 * cv.rng.random(), 0.42 + 0.22 * cv.rng.random()
        if 0.4 < x < 0.6 and y < 0.62:
            continue
        cv.shape(rot(rect(x - 0.012, y - 0.007, x + 0.012, y + 0.007), cv.rng.random() * 180, x, y), ('#f4ecd0', '#f0b8c8', '#c8e0f0')[i % 3],
                 bevel=0.002, gloss=0.3, shadow=0.2, outline=0.45, ow=0.003)
    return fin(cv, vig=0.4)


# -------------------------------------------------------------- 14. after school hours (Long Beach, 1933)
def palm(cv, x, base, h, lean=0.05, col='#2a2232'):
    top = (x + lean, base - h)
    cv.shape(sline([(x, base), (x + lean * 0.3, base - h * 0.5), top], 0.014), col, bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    fr = Z()
    for a in (-170, -140, -110, -70, -40, -10, 200):
        t = math.radians(a)
        L = 0.1
        pts = [top, (top[0] + math.cos(t) * L * 0.6, top[1] + math.sin(t) * L * 0.5 - 0.02), (top[0] + math.cos(t) * L, top[1] + math.sin(t) * L * 0.4 + 0.03)]
        fr = union(fr, sline(pts, 0.012))
    cv.shape(fr, col, bevel=0.003, gloss=0.1, shadow=0, outline=0.3)


@reg
def hz_zb_after_school_hours():
    cv = Canvas(7114)
    cv.fill(vgrad('#3e3e6a', '#f0a868', 0.0, 0.62))
    cv.add('#ffd8a0', rmask(0.98, 0.58, 0.5) ** 2 * 0.7)
    palm(cv, 0.04, 0.66, 0.42, 0.04)
    palm(cv, 0.97, 0.66, 0.5, -0.05)
    palm(cv, 1.13, 0.66, 0.38, 0.03)
    palm(cv, -0.15, 0.66, 0.45, -0.03)
    cv.over(vgrad('#8a7462', '#5a4a40', 0.66, 1.0), band(0.66, 1.1))
    # the school: two storeys, its front fallen away
    bx0, bx1, top, mid, gnd = 0.1, 0.9, 0.2, 0.43, 0.66
    back = rect(bx0, top, bx1, gnd)
    cv.over(vgrad('#c8bc98', '#9a8e70', top, gnd), back)
    for (y0, y1) in ((top + 0.02, mid - 0.01), (mid + 0.02, gnd - 0.01)):
        for x in (0.3, 0.62):
            cv.shape(rect(x - 0.07, y0 + 0.03, x + 0.07, y0 + 0.1), '#2a3a32', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.5)
            cv.over('#c8d0c8', rect(x - 0.05, y0 + 0.06, x - 0.01, y0 + 0.062) * 0.5)
        dk = Z()
        for r_ in range(2):
            for x in np.arange(0.2, 0.8, 0.07):
                yb = y1 - 0.015 - r_ * 0.03
                dk = union(dk, rect(x - 0.022 - r_ * 0.004, yb - 0.025, x + 0.022 + r_ * 0.004, yb - 0.018),
                           rect(x - 0.018, yb - 0.018, x - 0.014, yb), rect(x + 0.014, yb - 0.018, x + 0.018, yb))
        cv.shape(dk, '#8a5a30', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rect(bx0, mid - 0.012, bx1, mid + 0.012), '#7a7068', bevel=0.004, gloss=0.2, shadow=0.35)
    cv.shape(poly([(0.28, mid + 0.012), (0.45, mid + 0.012), (0.36, mid + 0.06)]), '#7a7068', bevel=0.004, gloss=0.2, shadow=0.35)
    cv.add('#ffb070', back * hmask(0.3, 1.0) * 0.12)
    # surviving walls with sash windows: left end, right end, parapet
    wl = poly([(0.03, top - 0.02), (0.2, top - 0.02), (0.22, 0.32), (0.18, 0.5), (0.2, gnd), (0.03, gnd)])
    wr = poly([(0.97, top - 0.02), (0.78, top - 0.02), (0.8, 0.27), (0.76, 0.36), (0.79, 0.48), (0.76, gnd), (0.97, gnd)])
    par = poly([(0.18, top - 0.02), (0.82, top - 0.02), (0.82, top + 0.02), (0.6, top + 0.035), (0.5, top + 0.015), (0.35, top + 0.04), (0.18, top + 0.02)])
    for wm in (wl, wr, par):
        cv.shape(wm, vgrad('#b05a3a', '#7a3a26', top, gnd), bevel=0.008, gloss=0.15, shadow=0.45)
        bricks(cv, wm, 0.035, 0.016, '#e0d0c0', 0.4, 0.15)
    for (x0, x1) in ((0.06, 0.15), (0.84, 0.93)):
        for (y0, y1) in ((0.24, 0.36), (0.48, 0.6)):
            wm = rect(x0, y0, x1, y1)
            cv.shape(wm, '#2a2a3a', bevel=0.003, gloss=0.4, shadow=0, outline=0.5)
            cv.over('#f0eadc', wm * (lines([(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)), ((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2))], 0.005) + sub(wm, rect(x0 + 0.005, y0 + 0.005, x1 - 0.005, y1 - 0.005))))
            cv.add('#ffc890', wm * 0.15)
    cv.shape(band(top - 0.035, top - 0.02) * hmask(0.02, 0.03) * (1 - hmask(0.97, 0.98)), '#d8ccb8', bevel=0.003, gloss=0.2, shadow=0.3)
    # the rubble of the fallen front
    es = []
    for i in range(160):
        x = 0.16 + 0.7 * cv.rng.random()
        h = 0.11 * math.sin(math.pi * (x - 0.16) / 0.7) ** 0.7
        y = gnd + 0.11 - cv.rng.random() * (0.03 + h)
        es.append((x, y, 0.012 + 0.012 * cv.rng.random(), 0.007 + 0.006 * cv.rng.random()))
    pile = spoly([(0.12, 0.78), (0.25, 0.68), (0.45, 0.63), (0.65, 0.64), (0.82, 0.68), (0.92, 0.79)], 6)
    cv.shape(pile, '#7a4a34', bevel=0.02, gloss=0.1, shadow=0.4)
    cv.shape(polys([[(x - rx, y), (x - rx * 0.4, y - ry), (x + rx, y - ry * 0.6), (x + rx * 0.7, y + ry)] for (x, y, rx, ry) in es]) * band(0.6, 0.8),
             '#a85a3c', bevel=0.004, gloss=0.25, shadow=0.25, outline=0.5, ow=0.003)
    cv.shape(union(line([(0.3, 0.7), (0.44, 0.65)], 0.01), line([(0.56, 0.69), (0.7, 0.74)], 0.01)), '#7a6a5a', bevel=0.003, gloss=0.2, shadow=0.3)
    dust = blur(ells([(0.5, 0.62, 0.3, 0.06)], soft=2), 0.04)
    cv.over('#e8c8a0', dust * np.clip(noise(cv.rng, 8, 2) * 1.5 - 0.3, 0, 1) * 0.35)
    # townspeople, long shadows to the left
    def shadowed(x, base, s, **kw):
        sm = poly([(x - 0.03 * s / 0.4, base), (x + 0.03 * s / 0.4, base), (x - 0.45 * s, base + 0.03 * s), (x - 0.5 * s, base + 0.01 * s)])
        cv.mul(blur(sm, 0.006), 0.45)
        return man(cv, x, base, s, **kw)
    shadowed(0.18, 0.88, 0.28, d=1, cloth='#5a4a6a', skin='#e8b896', shoe='#2a1e18', legs='stand', robe=0.12, expr='frown', hair='bun', hairc='#3a2414',
             arms=([(0.02, 0.5), (0.04, 0.38)], [(0.1, 0.6), (0.06, 0.72)]))
    shadowed(0.27, 0.9, 0.3, d=1, cloth='#6a5a4a', skin='#d8a07a', legc='#3a3430', shoe='#2a1e18', legs='stand', expr='frown', hair='short', hairc='#2a1a10',
             cap='fedora', capc='#4a3a2a', arms=([(0.02, 0.5), (0.04, 0.38)], [(0.06, 0.5), (0.08, 0.38)]))
    shadowed(0.35, 0.93, 0.2, d=1, cloth='#c84a3a', skin='#ecc4a4', legc='#ecc4a4', shoe='#2a1e18', legs='stand', expr='frown', hair='short', hairc='#8a5a2a',
             arms=([(0.02, 0.5), (0.04, 0.38)], [(0.06, 0.5), (0.08, 0.38)]))
    # the engineer with his notebook
    b = shadowed(0.76, 0.99, 0.56, d=-1, cloth='#5a5a62', skin='#e8bc9c', legc='#4a4a52', shoe='#1e1a16', legs='stand', expr='frown', hair='short',
                 hairc='#3a2a1a', cap='fedora', capc='#3a3430', arms=([(0.12, 0.5), (0.2, 0.52)], [(0.14, 0.48), (0.22, 0.56)]), look=(1, 0.3))
    nb = rect(0.62, 0.65, 0.66, 0.71)
    cv.shape(nb, '#f2ecdc', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    cv.over('#6a6a6a', lines([((0.625, 0.66 + 0.008 * k), (0.655, 0.66 + 0.008 * k)) for k in range(5)], 0.002) * nb * 0.6)
    cv.shape(line([(0.645, 0.66), (0.67, 0.63)], 0.004), '#e8c050', bevel=0.001, gloss=0.4, shadow=0.1, outline=0.4)
    rim(cv, b['mask'], '#ffb070', 1, -0.3, 0.6, 0.008)
    return fin(cv)


# -------------------------------------------------------------- 15. the seed convoy (1965)
@reg
def hz_zb_seed_convoy():
    cv = Canvas(7115)
    cv.fill(vgrad('#2e3a5c', '#f0b070', 0.0, 0.5))
    cv.add('#ffd8a0', rmask(0.75, 0.5, 0.5) ** 2 * 0.5)
    # distant flashes of guns on the horizon
    for (x, r) in ((0.08, 0.04), (0.2, 0.025), (0.33, 0.035), (-0.12, 0.03)):
        cv.add('#ffd8a0', blur(ell(x, 0.49, r * 2.2, r * 1.0), 0.04) * 0.7)
        cv.add('#fff8e0', blur(ell(x, 0.495, r * 0.4, r * 0.2), 0.005) * 0.6)
    trees = ells([(x, 0.48, 0.02 + 0.01 * math.sin(x * 50), 0.018) for x in np.arange(XMIN, XMAX, 0.03)])
    cv.shape(trees * band(-1, 0.5), '#3a3a4a', bevel=0.005, gloss=0.05, shadow=0, outline=0.2)
    cv.over(vgrad('#6a5a50', '#8a6a48', 0.49, 0.62), band(0.49, 0.64))
    # the dusty road and the waiting convoy
    road = poly([(XMIN - 0.05, 0.5), (XMIN - 0.05, 0.52), (XMAX + 0.05, 0.72), (XMAX + 0.05, 0.62)])
    cv.over('#d0b080', road * 0.9)
    for (x, b, s, c) in ((0.1, 0.525, 0.1, '#6a6a40'), (0.29, 0.56, 0.14, '#7a7448'), (0.53, 0.605, 0.19, '#6e6c3e'), (0.8, 0.665, 0.26, '#7a7448')):
        truck(cv, x, b, s, d=-1, col=c)
        cv.over('#c8a888', rect(x - s * 0.6, b - s * 0.7, x + s * 0.6, b) * (0.2 - s) * 1.5)
    # the field: dark sown earth in front, a strip of short golden wheat behind
    fld = band(0.64, 1.1)
    cv.over(vgrad('#6a4a30', '#4a3020', 0.64, 1.0), fld)
    cv.mul(fld * lines([((XMIN, 0.66 + 0.04 * k + 0.002 * k * k), (XMAX, 0.64 + 0.04 * k + 0.002 * k * k)) for k in range(12)], 0.004), 0.3)
    wh = poly([(0.48, 0.66), (XMAX + 0.05, 0.64), (XMAX + 0.05, 1.1), (0.76, 1.1)])
    cv.over(vgrad('#c89a40', '#a87a28', 0.64, 1.0), wh)
    st = []
    hd_ = []
    for i in range(420):
        x = 0.45 + (XMAX + 0.05 - 0.45) * cv.rng.random()
        y = 0.65 + 0.42 * cv.rng.random() ** 1.3
        if wh[min(H - 1, int(y * (U - 1))), min(W - 1, max(0, int(x * (U - 1)) + _P.X0))] < 0.5:
            continue
        h = 0.012 + 0.05 * (y - 0.64)
        st.append(((x, y), (x + 0.003, y - h)))
        hd_.append((x + 0.003, y - h, 0.004 + 0.008 * (y - 0.64), 0.008 + 0.018 * (y - 0.64)))
    cv.over('#8a6a20', lines(st, 0.0025) * 0.8)
    cv.shape(ells(hd_), '#f0c050', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.3, ow=0.003)
    # the farmers sowing
    man(cv, 0.53, 0.8, 0.26, d=1, cloth='#f0ece0', skin='#9a6040', legc='#f0ece0', shoe='#4a3020', legs='walk', expr='calm', hair='short',
        hairc='#1a1008', cap='turban', capc='#e88a30', arms=([(0.0, 0.5), (0.04, 0.4)], [(0.16, 0.56), (0.24, 0.66)]), beard='full', beardc='#1a1008')
    b = man(cv, 0.24, 0.99, 0.56, d=1, cloth='#f4f0e6', skin='#8a5434', legc='#f4f0e6', shoe='#4a3020', legs='walk', robe=0.3, expr='calm',
            hair='short', hairc='#1a1008', beard='full', beardc='#3a2a20', cap='turban', capc='#f4f4ee',
            arms=([(0.02, 0.5), (0.1, 0.42)], [(0.18, 0.66), (0.32, 0.76)]), look=(1, 0))
    cv.shape(ellp(0.25, 0.72, 0.055, 0.045, 10), '#c8b088', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.shape(sline([(0.22, 0.68), (0.26, 0.6), (0.29, 0.56)], 0.008), '#8a7050', bevel=0.002, gloss=0.2, shadow=0.1)
    seeds = []
    for k in range(30):
        t = k / 29.0
        x = 0.43 + 0.3 * t + 0.02 * (cv.rng.random() - 0.5)
        y = 0.57 - 0.12 * math.sin(math.pi * t * 0.8) + 0.3 * t * t + 0.02 * (cv.rng.random() - 0.5)
        seeds.append((x, y, 0.004, 0.003))
    cv.shape(ells(seeds), '#f0d890', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.35, ow=0.002)
    rim(cv, b['mask'], '#ffc080', 1, -0.5, 0.5, 0.007)
    return fin(cv)


# -------------------------------------------------------------- 16. a fine for littering (Esperance, 1979)
def scrub(cv, x, y, r, col='#7a8a6a'):
    m = ells([(x + r * dx, y + r * dy, r * rr_, r * rr_ * 0.8) for (dx, dy, rr_) in ((-0.6, 0.1, 0.6), (0.0, -0.2, 0.75), (0.6, 0.1, 0.6), (0.2, 0.25, 0.5), (-0.3, 0.3, 0.5))])
    cv.shape(m, col, bevel=r * 0.5, gloss=0.15, shadow=0.35, outline=0.45)
    cv.mul(m * np.clip(noise(cv.rng, 150, 1) - 0.45, 0, 1), 0.4)


@reg
def hz_zb_littering_fine():
    cv = Canvas(7116)
    cv.fill(vgrad('#3a2e5e', '#f28a3a', 0.0, 0.56))
    cv.add('#ffd080', rmask(0.2, 0.56, 0.45) ** 2 * 0.7)
    cv.over('#fff0c0', ell(0.2, 0.555, 0.04) * band(-1, 0.555))
    cl_ = ells([(0.62, 0.2, 0.22, 0.012), (0.48, 0.24, 0.16, 0.01), (0.85, 0.27, 0.2, 0.011), (0.3, 0.33, 0.18, 0.009), (0.75, 0.38, 0.16, 0.008)], soft=2.0)
    cv.over('#f0a070', blur(cl_, 0.006) * 0.6)
    cv.add('#ffd8a0', blur(cl_, 0.004) * vmask(0.15, 0.4) * 0.3)
    cv.shape(poly([(0.55, 0.56), (0.62, 0.5), (0.86, 0.49), (0.95, 0.56)]), '#7a4a5a', bevel=0.01, gloss=0.05, shadow=0, outline=0.25)
    cv.over(vgrad('#c25a2c', '#8a3a1c', 0.55, 1.0), band(0.555, 1.1))
    cv.mul(band(0.555, 1.1) * np.clip(noise(cv.rng, 30, 3) - 0.45, 0, 1), 0.35)
    for (x, y, r) in ((0.05, 0.6, 0.02), (0.35, 0.585, 0.015), (0.62, 0.6, 0.02), (0.92, 0.62, 0.025), (1.1, 0.6, 0.02), (-0.15, 0.62, 0.025)):
        scrub(cv, x, y, r)
    # the council ute
    u, b0, s = 0.17, 0.66, 0.3
    cv.shape(rect(u - 0.5 * s, b0 - 0.2 * s, u + 0.48 * s, b0 - 0.07 * s), '#e8e4da', bevel=0.006, gloss=0.4, shadow=0.35)
    cv.shape(poly([(u + 0.0 * s, b0 - 0.2 * s), (u + 0.04 * s, b0 - 0.38 * s), (u + 0.26 * s, b0 - 0.38 * s), (u + 0.34 * s, b0 - 0.2 * s)]), '#e8e4da', bevel=0.006, gloss=0.4, shadow=0.3)
    cv.shape(poly([(u + 0.06 * s, b0 - 0.21 * s), (u + 0.08 * s, b0 - 0.34 * s), (u + 0.24 * s, b0 - 0.34 * s), (u + 0.3 * s, b0 - 0.21 * s)]), '#5a6a7a', bevel=0.003, gloss=0.6, shadow=0)
    cv.over('#2a5a3a', rect(u - 0.5 * s, b0 - 0.13 * s, u + 0.48 * s, b0 - 0.11 * s))
    for xx in (u - 0.32 * s, u + 0.3 * s):
        wheel(cv, xx, b0 - 0.06 * s, 0.065 * s, '#9a9a90', 5, tyre='#141414', tw=0.03 * s, sh=0.2)
    # the charred tank, half buried
    tk = rot(rrect(0.1, 0.62, 0.66, 0.84, 0.05), 8, 0.4, 0.73)
    cv.shape(tk, vgrad('#4a3a30', '#141010', 0.6, 0.86), bevel=0.06, gloss=0.35, shadow=0.45)
    scorch = np.clip(noise(cv.rng, 18, 3) - 0.45, 0, 1) * 2.2
    cv.over('#a8643a', tk * scorch * 0.6)
    cv.over('#0a0806', tk * np.clip(noise(cv.rng, 40, 2) - 0.5, 0, 1) * 1.5)
    cv.mul(tk * rot(lines([((x, 0.6), (x, 0.86)) for x in (0.26, 0.42, 0.56)], 0.006), 8, 0.4, 0.73), 0.5)
    cap = rot(ell(0.65, 0.73, 0.04, 0.11), 8, 0.65, 0.73)
    cv.shape(cap, '#3a2e28', bevel=0.02, gloss=0.4, shadow=0.2)
    cv.shape(rot(polys([[(0.63, 0.66), (0.66, 0.64), (0.67, 0.68)], [(0.64, 0.79), (0.68, 0.8), (0.65, 0.82)]]), 8, 0.65, 0.73), '#6a5a4a', bevel=0.003, gloss=0.6, shadow=0.2)
    cv.mul(rot(ell(0.645, 0.73, 0.016, 0.04), 8, 0.65, 0.73), 0.8)
    mound = spoly([(0.0, 0.84), (0.12, 0.76), (0.3, 0.8), (0.5, 0.79), (0.68, 0.8), (0.76, 0.85), (0.7, 0.92), (0.3, 0.93), (0.02, 0.92)], 6)
    cv.shape(mound, vgrad('#c8622e', '#8a3e1e', 0.76, 0.93), bevel=0.03, gloss=0.1, shadow=0.3)
    cv.mul(mound * np.clip(noise(cv.rng, 50, 2) - 0.4, 0, 1), 0.35)
    scrub(cv, 0.12, 0.965, 0.032)
    scrub(cv, 0.58, 0.975, 0.028, '#8a9a74')
    # the ticket already under a stone
    tkt = rot(rect(0.36, 0.62, 0.41, 0.645), 8, 0.385, 0.632)
    cv.shape(tkt, '#f4f0e0', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    cv.over('#4a6aa8', tkt * band(0.62, 0.626))
    cv.shape(ellp(0.39, 0.62, 0.018, 0.011), '#9a7a6a', bevel=0.006, gloss=0.3, shadow=0.3)
    # the shire clerk, deadpan
    b = man(cv, 0.83, 0.98, 0.6, d=-1, cloth='#e8e2cc', skin='#e0a07a', legc='#e0a07a', shoe='#3a2618', legs='stand', expr='serene',
            hair='short', hairc='#8a5a2a', cap='akubra', capc='#8a6a44', arms=([(0.1, 0.5), (0.16, 0.54)], [(0.12, 0.48), (0.2, 0.6)]),
            nose=0.3, blush=0.3, sleeve=0.35)
    cv.shape(rects([(0.785, 0.7, 0.875, 0.79)]) * band(0.7, 0.79), '#b89a68', bevel=0.008, gloss=0.2, shadow=0.0, outline=0.5)
    cv.shape(rects([(0.79, 0.9, 0.815, 0.955), (0.835, 0.9, 0.86, 0.955)]), '#f4f2ea', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.5)
    cb = rot(rect(0.67, 0.6, 0.74, 0.68), -10, 0.705, 0.64)
    cv.shape(cb, '#8a6a40', bevel=0.004, gloss=0.3, shadow=0.35)
    cv.shape(rot(rect(0.675, 0.61, 0.735, 0.675), -10, 0.705, 0.64), '#f6f2e6', bevel=0.003, gloss=0.2, shadow=0, outline=0.3)
    cv.over('#6a6a7a', rot(lines([((0.68, 0.625 + 0.009 * k), (0.73, 0.625 + 0.009 * k)) for k in range(5)], 0.002), -10, 0.705, 0.64) * 0.6)
    cv.shape(rot(rect(0.69, 0.6, 0.72, 0.61), -10, 0.705, 0.64), '#c8c8c0', bevel=0.002, gloss=0.6, shadow=0)
    cv.shape(line([(0.7, 0.63), (0.725, 0.6)], 0.004), '#2a4aa8', bevel=0.001, gloss=0.5, shadow=0.1, outline=0.4)
    rim(cv, b['mask'], '#ffc080', -1, -0.3, 0.5, 0.007)
    # a kangaroo watching from the scrub
    kx, ky = 0.97, 0.61
    kg = union(ellp(kx, ky - 0.02, 0.012, 0.022, -15), ell(kx - 0.008, ky - 0.048, 0.007, 0.006), ellp(kx - 0.01, ky - 0.058, 0.002, 0.006, -10),
               sline([(kx + 0.008, ky - 0.005), (kx + 0.03, ky + 0.004)], 0.004), ellp(kx - 0.002, ky + 0.002, 0.012, 0.003))
    cv.shape(kg, '#5a3a30', bevel=0.003, gloss=0.2, shadow=0.15, outline=0.5)
    return fin(cv)


# -------------------------------------------------------------- 17. two pizzas (2010)
@reg
def hz_zb_two_pizzas():
    cv = Canvas(7117)
    cv.fill(vgrad('#12141c', '#24222c', 0.0, 0.62))
    cv.mul(np.clip(noise(cv.rng, 8, 2) - 0.4, 0, 1), 0.2)
    # desk
    cv.over(vgrad('#6a4a30', '#3a2818', 0.6, 1.0), band(0.6, 1.1))
    cv.mul(band(0.6, 1.1) * np.clip(np.sin(YN * 90 + noise(cv.rng, 6, 2) * 8) * 0.5 + 0.5, 0, 1), 0.12)
    # the monitor and its chain of blocks
    cv.shape(rect(0.73, 0.5, 0.79, 0.6), '#2a2a30', bevel=0.006, gloss=0.4, shadow=0.35)
    cv.shape(ellp(0.76, 0.605, 0.08, 0.014), '#2a2a30', bevel=0.004, gloss=0.4, shadow=0.35)
    mon = rect(0.52, 0.12, 1.0, 0.52)
    cv.shape(mon, '#1a1a20', bevel=0.012, gloss=0.4, shadow=0.45)
    scr = rect(0.54, 0.14, 0.98, 0.5)
    cv.over(vgrad('#0a1a3a', '#0e2a50', 0.14, 0.5), scr)
    blocks = [(0.54, 0.22), (0.66, 0.29), (0.78, 0.22), (0.9, 0.29), (1.02, 0.22)]
    lk = Z()
    for i in range(len(blocks) - 1):
        (x0, y0), (x1, y1) = blocks[i], blocks[i + 1]
        lk = union(lk, line([(x0 + 0.04, y0 + 0.04), (x1 - 0.04, y1 + 0.04)], 0.005))
    cv.over('#5ad0ff', lk * scr * 0.9)
    for i, (x, y) in enumerate(blocks):
        bm = rrect(x - 0.045, y, x + 0.045, y + 0.1, 0.008)
        cv.over('#123a6a', bm * scr)
        cv.over('#7ae0ff', sub(bm, rrect(x - 0.04, y + 0.005, x + 0.04, y + 0.095, 0.006)) * scr)
        ds = Z()
        for r_ in range(5):
            xx = x - 0.034
            for c_ in range(4):
                L = 0.006 + 0.008 * (((i * 7 + r_ * 3 + c_ * 5) % 4) / 3.0)
                ds = union(ds, rect(xx, y + 0.015 + r_ * 0.016, xx + L, y + 0.021 + r_ * 0.016))
                xx += L + 0.006
        cv.over('#c8f0ff', ds * scr * 0.85)
    cv.add('#4aa0ff', blur(scr, 0.02) * 0.08)
    cv.add('#7ac8ff', scr * vmask(0.5, 0.14) * 0.06)
    cv.add('#3a7ad8', rmask(0.76, 0.4, 0.55) ** 2 * 0.3)
    # keyboard
    kb = poly([(0.56, 0.66), (0.96, 0.66), (0.99, 0.74), (0.55, 0.74)])
    cv.shape(kb, '#2a2a30', bevel=0.006, gloss=0.4, shadow=0.4)
    keys = Z()
    for r_ in range(4):
        y = 0.67 + r_ * 0.017
        for c_ in range(14):
            x = 0.565 + c_ * 0.029 - r_ * 0.003 + (y - 0.66) * -0.1
            keys = union(keys, rect(x, y, x + 0.022, y + 0.012))
    cv.shape(keys * kb, '#4a4a54', bevel=0.002, gloss=0.4, shadow=0, outline=0.3)
    cv.add('#3a7ad8', kb * 0.12)
    # desk lamp
    cv.shape(ellp(0.08, 0.61, 0.06, 0.015), '#2a2a2e', bevel=0.004, gloss=0.5, shadow=0.35)
    cv.shape(line([(0.08, 0.6), (0.04, 0.38), (0.14, 0.22)], 0.01), '#3a3a40', bevel=0.004, gloss=0.6, shadow=0.3)
    shade = poly([(0.1, 0.18), (0.2, 0.2), (0.25, 0.32), (0.13, 0.3)])
    cv.shape(shade, '#c84a2a', bevel=0.012, gloss=0.5, shadow=0.35)
    cv.add('#ffd090', blur(poly([(0.14, 0.31), (0.25, 0.32), (0.55, 0.9), (0.0, 0.95)]), 0.04) * 0.3)
    cv.glow(line([(0.14, 0.305), (0.245, 0.32)], 0.01), '#ffe0a0', 0.03, 0.9)
    # the two pizza boxes: one shut underneath, one open on top
    card = '#c8a06a'
    cv.shape(poly([(0.03, 0.78), (0.58, 0.78), (0.63, 0.9), (-0.02, 0.9)]), card, bevel=0.008, gloss=0.2, shadow=0.45)
    cv.shape(poly([(-0.02, 0.9), (0.63, 0.9), (0.63, 0.955), (-0.02, 0.955)]), darken(card, 0.25), bevel=0.004, gloss=0.2, shadow=0.0)
    cv.mul(lines([((-0.02, 0.928), (0.63, 0.928))], 0.003), 0.3)
    lid = poly([(0.09, 0.79), (0.49, 0.79), (0.47, 0.46), (0.11, 0.46)])
    cv.shape(lid, vgrad('#8a7a6a', '#b8a088', 0.46, 0.79), bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(lid * vmask(0.46, 0.8), 0.2)
    tray = poly([(0.09, 0.79), (0.49, 0.79), (0.53, 0.87), (0.05, 0.87)])
    cv.shape(tray, '#e0d0b4', bevel=0.006, gloss=0.2, shadow=0.0)
    cv.shape(poly([(0.05, 0.87), (0.53, 0.87), (0.53, 0.895), (0.05, 0.895)]), card, bevel=0.004, gloss=0.2, shadow=0.0)
    pz = ell(0.29, 0.83, 0.2, 0.038)
    cv.shape(pz, '#d89848', bevel=0.012, gloss=0.4, shadow=0.3)
    sauce = ell(0.29, 0.83, 0.175, 0.03)
    cv.over('#c8402a', sauce)
    cv.over('#f4d870', sauce * np.clip(noise(cv.rng, 60, 2) * 2.2 - 0.6, 0, 1))
    pep = ells([(0.29 + 0.15 * math.cos(a) * r_, 0.83 + 0.026 * math.sin(a) * r_, 0.016, 0.005) for (a, r_) in
                ((0.3, 0.6), (1.4, 0.7), (2.5, 0.5), (3.6, 0.75), (4.6, 0.55), (5.6, 0.7), (0.0, 0.0), (2.0, 0.95), (4.0, 0.95))])
    cv.shape(pep * sauce, '#a02418', bevel=0.003, gloss=0.6, shadow=0.1, outline=0.35, ow=0.002)
    cv.mul(pz * lines([((0.29 - 0.2 * math.cos(a), 0.83 - 0.038 * math.sin(a)), (0.29 + 0.2 * math.cos(a), 0.83 + 0.038 * math.sin(a))) for a in (0.0, 1.05, 2.1)], 0.003), 0.35)
    steam(cv, 0.29, 0.8, 0.2, 4, 0.01, 0.4, 0.06, 0.5, '#fff0e0', 0.02)
    cv.add('#ffd090', rmask(0.28, 0.8, 0.4) * 0.15)
    # the coffee mug
    mug = rrect(0.81, 0.79, 0.9, 0.9, 0.012)
    cv.shape(ring(0.905, 0.845, 0.022, 0.028, 0.009), '#f2f0ea', bevel=0.004, gloss=0.4, shadow=0.3)
    cv.shape(mug, '#f2f0ea', bevel=0.014, gloss=0.5, shadow=0.4)
    cv.shape(ellp(0.855, 0.792, 0.042, 0.009), '#3a1e10', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#5a9aff', mug * hmask(0.83, 0.9) * 0.25)
    steam(cv, 0.855, 0.78, 0.12, 2, 0.008, 0.3, 0.02, 1.5, '#e0e8ff', 0.012)
    return fin(cv, vig=0.4)


# -------------------------------------------------------------- 18. the leaking pipeline (Hanford area dry lake)
@reg
def hz_zb_leaking_pipeline():
    cv = Canvas(7118)
    cv.fill(vgrad('#1a56b0', '#b0d4f2', 0.0, 0.5))
    cv.shape(poly([(XMIN - 0.05, 0.5), (XMIN, 0.44), (0.0, 0.45), (0.15, 0.41), (0.3, 0.46), (0.45, 0.44), (0.6, 0.47), (0.8, 0.45), (XMAX + 0.05, 0.47), (XMAX + 0.05, 0.5)]),
             '#9a8aa0', bevel=0.01, gloss=0.05, shadow=0, outline=0.2)
    # the separation plant in the distance
    for (x0, x1, t) in ((0.6, 0.86, 0.43), (0.7, 0.78, 0.39), (0.88, 1.05, 0.44), (1.05, 1.2, 0.45)):
        cv.shape(rect(x0, t, x1, 0.5), '#b8b4ac', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.4)
        cv.mul(rect(x0, t, x1, 0.5) * lines([((x0, t + 0.02), (x1, t + 0.02))], 0.003), 0.3)
    cv.shape(rect(0.82, 0.3, 0.84, 0.44), '#c8c4bc', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4)
    cv.shape(rect(0.65, 0.35, 0.665, 0.44), '#c8c4bc', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4)
    cv.over('#e8e8e8', blur(ells([(0.84, 0.27, 0.03, 0.02), (0.87, 0.24, 0.04, 0.025)]), 0.01) * 0.5)
    cv.shape(ells([(0.93, 0.43, 0.025, 0.02)]) * band(-1, 0.45), '#d8d4cc', bevel=0.008, gloss=0.3, shadow=0.1, outline=0.4)
    # the white crust of the dry lake with polygon cracks
    crust = band(0.495, 1.1)
    cv.over(vgrad('#e2e0d4', '#f4f2ea', 0.5, 1.0), crust)
    pts = cv.rng.random((90, 2))
    px = pts[:, 0] * 1.8 - 0.4
    py = pts[:, 1]
    zz = np.maximum(YN - 0.49, 0.003)
    sx, sy = XN / (zz * 4.0), 1.0 / zz * 0.06
    d1 = np.full(XN.shape, 9.0, np.float32)
    d2 = np.full(XN.shape, 9.0, np.float32)
    for i in range(len(px)):
        dd = np.hypot(sx - px[i] / 0.25 * 1.0 * 0 - (px[i] * 8.0), sy - py[i] * 6.0)
        d2 = np.where(dd < d1, d1, np.minimum(d2, dd))
        d1 = np.minimum(d1, dd)
    cr_ = np.clip(1 - (d2 - d1) / 0.12, 0, 1) * crust * vmask(0.5, 0.56)
    cv.over('#b8b2a0', cr_ * 0.7)
    # the pipeline on low supports, split open
    def pip(t):
        return (XMIN - 0.05 + (1.0 - XMIN + 0.05) * t, 0.86 - 0.32 * t ** 0.85)
    for t in np.linspace(0.02, 0.98, 9):
        x, y = pip(t)
        w_ = 0.04 * (1 - 0.7 * t)
        cv.shape(union(rect(x - w_ * 0.5, y, x - w_ * 0.35, y + w_ * 1.1), rect(x + w_ * 0.35, y, x + w_ * 0.5, y + w_ * 1.1), rect(x - w_ * 0.6, y + w_ * 0.2, x + w_ * 0.6, y + w_ * 0.3)),
                 '#7a7a80', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    # the stain spreading over the crust
    sp = spoly([(0.36, 0.71), (0.5, 0.7), (0.62, 0.75), (0.6, 0.83), (0.45, 0.88), (0.3, 0.86), (0.22, 0.8), (0.28, 0.74)], 6)
    sp = sp * np.clip(noise(cv.rng, 14, 3) * 1.8 - 0.1, 0, 1)
    sp = np.clip(blur(sp, 0.01) * 1.6, 0, 1)
    cv.over('#4a3a28', sp * 0.8)
    cv.add('#a8c8e8', sp * np.clip(noise(cv.rng, 30, 2) - 0.55, 0, 1) * 1.2)
    seg1 = [pip(t) for t in np.linspace(0, 0.47, 20)]
    seg2 = [pip(t) for t in np.linspace(0.51, 1.0, 20)]
    for seg, t0 in ((seg2, 0.51), (seg1, 0.0)):
        w_ = 0.036 * (1 - 0.7 * (t0 + 0.25))
        m = line(seg, w_, round_caps=False)
        cv.shape(m, '#b8bcc2', bevel=w_ * 0.45, gloss=0.6, shadow=0.35)
        cv.mul(m * lines([((x, y - 0.02), (x, y + 0.02)) for (x, y) in seg[::5]], 0.004), 0.25)
    bx, by = pip(0.49)
    cv.shape(polys([[pip(0.47), (bx - 0.005, by - 0.018), (bx + 0.002, by - 0.005), (bx - 0.004, by + 0.01), (pip(0.47)[0] - 0.01, pip(0.47)[1] + 0.015)],
                    [pip(0.51), (bx + 0.01, by - 0.02), (bx + 0.004, by - 0.002), (bx + 0.012, by + 0.012)]]), '#8a8e94', bevel=0.003, gloss=0.5, shadow=0.2)
    cv.shape(union(*[drop_m(bx + dx, by + dy, 0.005, 90) for (dx, dy) in ((0.0, 0.03), (0.01, 0.05), (-0.01, 0.045))]), '#3a2e20', bevel=0.002, gloss=0.8, shadow=0.1, outline=0.4)
    cv.shape(sline([(bx, by + 0.005), (bx - 0.01, by + 0.03), (bx - 0.02, by + 0.06)], 0.01), '#4a3a28', bevel=0.003, gloss=0.8, shadow=0, outline=0.3)
    # the inspectors and the worker with the meter
    man(cv, 0.14, 0.99, 0.5, d=1, cloth='#e07a2a', skin='#e8b896', legc='#e07a2a', shoe='#3a2a1a', legs='stand', expr='frown', hair='short',
        hairc='#3a2a1a', hat_='hardhat', hatc='#f4f4f0', arms=([(0.04, 0.48), (0.08, 0.38)], [(0.12, 0.5), (0.2, 0.56)]), look=(1, 0.5))
    cv.shape(rot(rect(0.21, 0.66, 0.26, 0.72), -12, 0.235, 0.69), '#f2ecdc', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    man(cv, 0.88, 0.9, 0.42, d=-1, cloth='#4a6a9a', skin='#d8a07a', legc='#3a4a6a', shoe='#2a2018', legs='stand', expr='gasp', hair='short',
        hairc='#1a1008', hat_='hardhat', hatc='#f0c030', arms=([(0.04, 0.48), (0.08, 0.38)], [(0.18, 0.66), (0.36, 0.7)]), beard='short', beardc='#1a1008')
    b = man(cv, 0.74, 0.99, 0.54, d=-1, cloth='#d8d4c4', skin='#c88a62', legc='#d8d4c4', shoe='#3a2a1a', legs='brace', expr='frown', hair='short',
            hairc='#2a1a10', hat_='hardhat', hatc='#f4f4f0', arms=([(0.12, 0.5), (0.18, 0.44)], [(0.16, 0.52), (0.32, 0.46)]), lean=0.05)
    hx, hy = b['hands'][0]
    cv.shape(rrect(hx - 0.03, hy - 0.01, hx + 0.02, hy + 0.04, 0.006), '#f0c030', bevel=0.008, gloss=0.5, shadow=0.35)
    cv.shape(ell(hx - 0.005, hy + 0.012, 0.012, 0.01), '#f4f4ec', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    cv.over('#2a2a2a', line([(hx - 0.005, hy + 0.016), (hx - 0.012, hy + 0.006)], 0.002))
    fx, fy = b['hands'][1]
    cv.shape(sline([(hx - 0.02, hy + 0.035), (hx - 0.04, hy + 0.08), (fx + 0.01, fy + 0.02)], 0.004), '#2a2a2a', bevel=0.001, gloss=0.3, shadow=0.15)
    cv.shape(line([(fx, fy), (fx - 0.09, fy + 0.11)], 0.01), '#5a5a62', bevel=0.003, gloss=0.6, shadow=0.3)
    cv.shape(rrect(fx - 0.105, fy + 0.1, fx - 0.075, fy + 0.13, 0.005), '#3a3a42', bevel=0.003, gloss=0.6, shadow=0.3)
    return fin(cv)


if __name__ == '__main__':
    from sheet import run
    import paint
    from PIL import Image, ImageDraw
    errs = run('icons_r7_zb', 'r7_zb_all', procs=int(os.environ.get('ZB_PROCS', '3')))
    if paint.MODE == 'event':
        here = os.path.dirname(os.path.abspath(__file__))
        keys = [k for k in (sys.argv[1:] or list(ICONS)) if k in ICONS and os.path.exists(os.path.join(here, 'out', 'event', k + '.png'))]
        for si in range(0, len(keys), 8):
            chunk = keys[si:si + 8]
            sh = Image.new('RGB', (4 * 264 + 8, 2 * 280 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(here, 'out', 'event', k + '.png')).convert('RGB')
                x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
                sh.paste(im, (x, y))
                d.text((x, y + 260), k[:40], fill=(220, 220, 220))
            p = os.path.join(here, 'out', 'r7_zb_event_%d.png' % (si // 8 + 1))
            sh.save(p)
            print(p)
    print('ALL DONE')
