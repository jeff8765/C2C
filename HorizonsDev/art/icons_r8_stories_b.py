"""Horizons round 8 "Crescendo" - story-event pictures (256 px, `event` mode) for batches ZF and ZG.

Thirty-three true episodes from statecraft, intelligence, fortification, disaster and rescue, philosophy, animals,
gardens, weather, the home and the mind, each told as one moment with people in it: the king and the boatman on the
wall of Uruk, the philosopher in the sun, the fire at Nicomedia, the blank tablet, the cipher letter sent back, the
thirty days on the island, the envoy at Chengde, the empty star fortress, the Thursday debates, the wireless call in
the fog, the ice rule on the Moon, the cipher broken in an hour, the paintings in the slate mine, the comet at short
notice, the microbes under the Martian ice; the giraffe in the procession, the prince's paradise, the poet who
remembered every seat, the rain gauge, the last herd of milu, the oaks for the fleet, the two glass cylinders, the
privy that washes itself, the York Retreat, Puffing Billy, the talking cure, the cloned foal, the secretary and the
program, the translator that woke up fluent, the balloon that did not fly, the mushroom tower, the memory wires and
the swamp tortoises.

Real people in these stories are drawn as generic figures - never a likeness. Disaster and the mind are painted
quietly: no bodies, no spectacle. People come from `person()` (icons_r7_za) and `body()` / `hd()` (icons_r4_qa);
horses from icons_r4_qz.

Render:   PAINT_MODE=event python icons_r8_stories_b.py [ids]   -> out/event/<id>.png, sheets out/r8_stories_b_event_<n>.png
          (two worker processes; `python icons_r8_stories_b.py sheets` only rebuilds the sheets)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sag, sparkles, sqship, ribbon
from icons_r4_qa import (rp, arcpts, ellp, cr, spoly, sline, partial, motion, drop_m, steam, body, hd, glasses,
                         arm_draw, edge_m, EXPR, INK, EYEW)
from icons_r7_za import SK, person, cap, collar, hand, scribble, tint, candle, flamelet
from icons_r7_zb import bricks, cobbles, wheel, hat
from icons_r4_qz import horse as qz_horse

EXPR.setdefault('stern', ('lid', 'angry', 'flat'))
EXPR.setdefault('gasp', ('wide', 'high', 'O'))
EXPR.setdefault('sad', ('closed', 'worry', 'frown'))
EXPR.setdefault('intent', ('dot', 'angry', 'flat'))
EXPR.setdefault('talk', ('dot', None, 'o'))

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== helpers
def S(cv, m, col, bv=0.01, g=0.25, sh=0.3, ol=0.5, ow=0.006, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=g, shadow=sh, outline=ol, ow=ow)


def back_head(cv, x, y, r, skin, hairc, kind='short'):
    """A head seen from behind (drawn over a person()'s head to turn it away)."""
    hm = ellp(x, y, r * 1.02, r * 1.08)
    S(cv, hm, skin, r * 0.5, 0.2, 0.0, 0.5, 0.005)
    for sx in (-1, 1):
        S(cv, ellp(x + sx * r * 0.98, y + r * 0.15, r * 0.17, r * 0.27), skin, r * 0.1, 0.2, 0, 0.45, 0.004)
    if kind == 'bald':
        m = ellp(x, y + r * 0.42, r * 1.0, r * 0.5) * band(y + r * 0.05, 2)
    elif kind == 'long':
        m = union(ellp(x, y - r * 0.06, r * 1.08, r * 1.04), rect(x - r * 1.02, y, x + r * 1.02, y + r * 1.8))
    elif kind == 'bun':
        m = union(ellp(x, y - r * 0.1, r * 1.06, r * 1.0) * band(-1, y + r * 0.6), ell(x, y + r * 0.42, r * 0.46, r * 0.4))
    else:
        m = ellp(x, y - r * 0.1, r * 1.06, r * 1.0) * band(-1, y + r * 0.66)
    S(cv, m, hairc, r * 0.3, 0.3, 0, 0.5, 0.004)
    return hm


def seated(cv, x, seat, s, d=1, lean=0.02, arms='lap', knee=0.2, legs=True, **kw):
    """person() sitting on a seat whose top is at y = seat (feet on the floor 0.3 s lower)."""
    base = seat + 0.3 * s
    hip = (x, seat)
    neck = (x + d * lean * s, seat - 0.34 * s)
    lg = ([(knee - 0.03, -0.31), (knee - 0.02, 0.0)], [(knee, -0.3), (knee + 0.02, 0.0)]) if legs else None
    if arms == 'lap':
        arms = ([(0.07, -0.43), (0.16, -0.34)], [(0.1, -0.43), (0.2, -0.35)])
    return person(cv, x, base, s, d, arms=arms, legs=lg, hip=hip, neck=neck, **kw)


def kneel(cv, x, base, s, d=1, arms='down', bow=0.0, **kw):
    """person() kneeling on the back knee, the front knee raised; bow > 0 bends the back forward."""
    hip = (x - d * 0.03 * s, base - 0.27 * s)
    neck = (x + d * (0.01 + bow) * s, base - (0.6 - bow * 0.6) * s)
    lg = ([(-0.08, -0.03), (-0.3, -0.02)], [(0.15, -0.25), (0.16, 0.0)])
    return person(cv, x, base, s, d, arms=arms, legs=lg, hip=hip, neck=neck, **kw)


def palms(cv, items, trunk='#6a4a2a', leaf='#3a6a2a', ol=0.4, sh=0.15, haze=0.0, hazec='#ffffff'):
    """Date palms: items = (x, base, height, lean)."""
    tm, lm = Z(), Z()
    for (x, base, h, lean) in items:
        top = (x + lean, base - h)
        tm = union(tm, sline([(x, base), (x + lean * 0.35, base - h * 0.5), top], max(0.004, h * 0.07)))
        for a in (-168, -140, -108, -76, -44, -14, 196):
            t = math.radians(a)
            L = h * 0.55
            pts = [top, (top[0] + math.cos(t) * L * 0.55, top[1] + math.sin(t) * L * 0.45 - h * 0.08),
                   (top[0] + math.cos(t) * L, top[1] + math.sin(t) * L * 0.35 + h * 0.18)]
            lm = union(lm, sline(pts, max(0.004, h * 0.085)))
    S(cv, tm, trunk, 0.003, 0.1, sh, ol, 0.004)
    S(cv, lm, leaf, 0.004, 0.15, sh, ol, 0.004)
    if haze:
        cv.over(hazec, union(tm, lm) * haze)
    return union(tm, lm)


def crowd(cv, pts, s, rng, cloths, skins=None, hairs=('#2a1a10', '#4a2a14', '#1a1410', '#6a4020', '#8a8278'), haze=0.0,
          hazec='#ffffff', ol=0.45, sh=0.2):
    """Heads and shoulders of a crowd; pts = (x, y_head).  One shape() per colour."""
    skins = skins or [SK['fair'], SK['olive'], SK['tan'], SK['brown']]
    groups, hg, sg = {}, {}, {}
    allm = Z()
    for (x, y) in pts:
        c = cloths[int(rng.integers(0, len(cloths)))]
        k = skins[int(rng.integers(0, len(skins)))]
        h = hairs[int(rng.integers(0, len(hairs)))]
        groups.setdefault(c, []).append(union(ellp(x, y + s * 0.62, s * 0.42, s * 0.3), rect(x - s * 0.42, y + s * 0.62, x + s * 0.42, y + s * 1.4)))
        sg.setdefault(k, []).append(ell(x, y, s * 0.24, s * 0.27))
        hg.setdefault(h, []).append(ellp(x, y - s * 0.09, s * 0.255, s * 0.2) * band(-1, y - s * 0.02))
    for c, ms in groups.items():
        m = union(*ms)
        S(cv, m, c, s * 0.15, 0.2, sh, ol, 0.004)
        allm = union(allm, m)
    for c, ms in sg.items():
        m = union(*ms)
        S(cv, m, c, s * 0.12, 0.25, 0.1, ol, 0.004)
        allm = union(allm, m)
    for c, ms in hg.items():
        S(cv, union(*ms), c, s * 0.06, 0.3, 0, ol * 0.8, 0.003)
    if haze:
        cv.over(hazec, allm * haze)
    return allm


def sil(cv, pts, s, col, rimc=None, rl=(1, -0.3)):
    """Distant standing figures as one silhouette; pts = (x, base)."""
    m = union(*[K.figure(x, b, s) for (x, b) in pts])
    cv.over(col, m)
    if rimc:
        rim(cv, m, rimc, rl[0], rl[1], 0.7, 0.004)
    return m


def gem_glints(cv, pts, r=0.006, col='#fff6d0'):
    m = union(*[star(x, y, r * 2.2, 4, 0.25) for (x, y) in pts])
    cv.glow(m, col, 0.008, 0.6)
    cv.add(col, m)


def lamp_glow(cv, x, y, r, col='#ffb860', a=0.5):
    cv.add(col, rmask(x, y, r) ** 2 * a)


def stroke_rows(cv, x0, y0, x1, y1, rows, col='#2a2018', w=0.0035, a=0.85, rng=None, caps=False):
    """Rows of short block marks (cipher groups, capitals) - never letters."""
    rng = rng or np.random.default_rng(3)
    rs = []
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + 0.5) / rows
        x = x0
        while x < x1:
            L = (x1 - x0) * (0.04 + 0.05 * rng.random()) if caps else (x1 - x0) * 0.035
            rs.append((x, y - w * (1.2 if caps else 0.8), min(x + L, x1), y + w * (1.2 if caps else 0.8)))
            x += L + (x1 - x0) * (0.03 if caps else 0.025) + ((x1 - x0) * 0.05 if rng.random() < 0.25 else 0)
    cv.over(col, rects(rs) * a)


# ============================================================== ZF 1. WALK THE WALL
@reg
def hz_zf_walk_the_wall():
    cv = Canvas(8101)
    cv.fill(vgrad('#3c3060', '#f4a252', 0.0, 0.46))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffc890', np.clip((n - 0.55) * 2.6, 0, 1) * 0.45 * vmask(0.44, 0.05))
    cv.add('#ffd890', rmask(0.76, 0.4, 0.55) ** 2 * 0.85)
    cv.over('#fff4cc', ell(0.76, 0.4, 0.045, soft=1.5))
    # the plain, the river and the palm groves
    cv.over(vgrad('#c8985a', '#9a7a3e', 0.44, 0.58), band(0.44, 0.62))
    riv = poly([(XMIN - 0.1, 0.475), (0.25, 0.462), (0.55, 0.476), (0.85, 0.458), (XMAX + 0.1, 0.464), (XMAX + 0.1, 0.48),
                (0.85, 0.472), (0.55, 0.492), (0.25, 0.478), (XMIN - 0.1, 0.495)])
    cv.over('#ffd28a', riv * 0.95)
    cv.add('#ffffff', riv * hmask(0.55, 0.76) * (1 - hmask(0.76, 0.95)) * 0.6)
    items = []
    for i in range(26):
        x = XMIN + (XMAX - XMIN) * (i + 0.5) / 26 + (cv.rng.random() - 0.5) * 0.03
        items.append((x, 0.452 + (i % 3) * 0.012, 0.05 + 0.02 * cv.rng.random(), (cv.rng.random() - 0.5) * 0.02))
    palms(cv, items, '#5a3a2a', '#3a5a2a', ol=0.25, sh=0.0, haze=0.35, hazec='#f0a868')
    # the outer parapet with stepped merlons
    BR = '#b97a48'
    par = rect(XMIN - 0.1, 0.555, XMAX + 0.1, 0.665)
    mer = union(*[poly([(x - 0.035, 0.556), (x - 0.035, 0.535), (x - 0.024, 0.535), (x - 0.024, 0.515), (x - 0.012, 0.515), (x - 0.012, 0.497),
                        (x + 0.012, 0.497), (x + 0.012, 0.515), (x + 0.024, 0.515), (x + 0.024, 0.535), (x + 0.035, 0.535), (x + 0.035, 0.556)])
                  for x in np.arange(XMIN + 0.03, XMAX, 0.1)])
    pm = union(par, mer)
    S(cv, pm, vgrad('#c88a54', '#9a6036', 0.5, 0.665), 0.006, 0.2, 0.3, 0.5)
    bricks(cv, pm, bw=0.05, bh=0.02, mort='#5a3418', a=0.35, var=0.12)
    cv.add('#ffd080', np.clip(sub(pm, shift(pm, -0.006, 0.006)), 0, 1) * 0.6)
    # the tower at the left with its doorway
    tw = union(rect(XMIN - 0.1, 0.2, 0.2, 0.7),
               *[poly([(x - 0.04, 0.201), (x - 0.04, 0.178), (x - 0.026, 0.178), (x - 0.026, 0.155), (x + 0.026, 0.155), (x + 0.026, 0.178),
                       (x + 0.04, 0.178), (x + 0.04, 0.201)]) for x in (-0.02, 0.1)])
    S(cv, tw, vgrad('#a86a3e', '#7a4a2a', 0.15, 0.7), 0.008, 0.2, 0.35, 0.55)
    bricks(cv, tw, bw=0.05, bh=0.02, mort='#4a2a14', a=0.35, var=0.12)
    cv.add('#ffb060', tw * hmask(0.12, 0.2) * 0.25)
    door = union(rect(0.07, 0.5, 0.155, 0.7), ell(0.1125, 0.5, 0.0425, 0.04))
    S(cv, door, '#2a1a10', 0.008, 0.1, 0, 0.5, depth=-1)
    # the wall walk: fired-brick pavement in perspective
    fl = band(0.66, 1.1)
    cv.over(vgrad('#d8a46a', '#a4703e', 0.66, 1.0), fl)
    vp = (0.5, 0.2)
    hl = [((XMIN - 0.1, y), (XMAX + 0.1, y)) for y in [0.66 + 0.34 * (k / 9.0) ** 1.5 for k in range(1, 10)]]
    vl = [((vp[0] + (x - vp[0]) * 0.46 / 0.8, 0.66), (x, 1.1)) for x in np.arange(-1.6, 2.6, 0.16)]
    cv.over('#6a3e1e', lines(hl + vl, 0.004) * fl * 0.45)
    cv.mul(fl * vmask(0.66, 0.7) * (1 - vmask(0.7, 0.74)), 0.25)
    # long evening shadows of the two walkers
    for (x, b) in ((0.37, 0.86), (0.65, 0.875)):
        cv.mul(blur(ellp(x - 0.15, b - 0.005, 0.17, 0.022, -4), 0.008), 0.35)
    # the boatman's punt pole, then the two men
    S(cv, line([(0.755, 0.2), (0.735, 0.88)], 0.011), '#8a6a3a', 0.003, 0.3, 0.2, 0.5)
    sk = SK['olive']
    kg = person(cv, 0.37, 0.86, 0.62, d=1, cloth='#f0e2c0', skin=sk, arms=([(-0.1, -0.5), (-0.09, -0.38)], [(0.15, -0.52), (0.27, -0.4)]),
                legs='stand', robe='long', shoe='#6a4a2a', expr='calm', hair='bun', hairc='#1e140c', beard='full', beardc='#3a2414',
                look=(0.8, 0.9))
    rm = kg['mask'] * band(0.6, 0.86)
    cv.mul(rm * lines([((0.2, y), (0.55, y + 0.006)) for y in np.arange(0.62, 0.86, 0.035)], 0.004), 0.25)
    cv.over('#d8a840', rm * lines([((x, 0.835), (x, 0.858)) for x in np.arange(0.27, 0.48, 0.008)], 0.003) * 0.8)
    hx, hy = kg['head']
    hr = kg['hr']
    S(cv, line(arcpts(hx, hy - 0.05 * hr, hr * 1.02, hr * 0.42, 195, 345, 10), hr * 0.2), '#f0c040', hr * 0.08, 0.6, 0, 0.5, 0.004)
    bt = person(cv, 0.655, 0.875, 0.6, d=-1, cloth='#7a5a3a', skin=SK['tan'], arms=([(-0.11, -0.53), (-0.135, -0.65)], [(0.1, -0.52), (0.13, -0.6)]),
                legs='stand', robe='tunic', legc=SK['tan'], shoe='#4a3020', expr='awe', hair='bald', hairc='#dcd8d0', beard='full',
                beardc='#ece8e0', look=(0.8, 0.9))
    hand(cv, 0.742, 0.47, 0.016, SK['tan'])
    for b_ in (kg, bt):
        rim(cv, union(b_['mask'], b_['hm']), '#ffd890', 1, -0.2, 0.7, 0.006)
    cv.add('#ff9a40', vmask(0.3, 1.0) * 0.06)
    return fin(cv)


# ============================================================== ZF 2. OUT OF MY SUNLIGHT
@reg
def hz_zf_out_of_my_sunlight():
    cv = Canvas(8102)
    cv.fill(vgrad('#2e78d0', '#cfe6f8', 0.0, 0.3))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.58) * 2.6, 0, 1) * 0.5 * vmask(0.3, 0.0))
    # the stoa behind the square
    cv.shape(band(0.14, 0.205), '#efe8d8', bevel=0.006, gloss=0.25, shadow=0.3)
    cv.over('#c0503a', band(0.165, 0.18) * 0.9)
    cv.over('#2a5a9a', band(0.18, 0.19) * 0.8)
    cv.over(vgrad('#8c98a8', '#b8b4a4', 0.2, 0.47), band(0.205, 0.47))
    for x in np.arange(XMIN + 0.02, XMAX, 0.115):
        S(cv, rect(x - 0.018, 0.205, x + 0.018, 0.47), hgrad('#fffaf0', '#c8bea8', x - 0.018, x + 0.02), 0.01, 0.3, 0.35, 0.5)
        S(cv, rect(x - 0.027, 0.2, x + 0.027, 0.215), '#f6f0e4', 0.004, 0.2, 0.2, 0.5)
    S(cv, band(0.465, 0.505), '#e8dcc4', 0.006, 0.2, 0.3, 0.5)
    # pavement
    pv = band(0.5, 1.1)
    cv.over(vgrad('#f2dcae', '#c8a676', 0.5, 1.0), pv)
    jl = [((XMIN, y), (XMAX, y)) for y in (0.55, 0.62, 0.71, 0.83)] + [((0.5 + (k - 7) * 0.07, 0.5), (0.5 + (k - 7) * 0.22, 1.05)) for k in range(15)]
    cv.mul(lines(jl, 0.003) * pv, 0.12)
    # courtiers behind the king (right)
    for (x, b, s, c, e) in ((0.93, 0.8, 0.44, '#3a6aa8', 'stare'), (0.84, 0.79, 0.42, '#3a8a5a', 'gasp')):
        person(cv, x, b, s, d=-1, cloth=c, skin=SK['fair'], arms='down', legs='stand', robe='long', shoe='#6a4a2a', expr=e, hair='short',
               hairc='#3a2414', beard='short' if e == 'stare' else None, beardc='#3a2414')
    S(cv, line([(0.965, 0.33), (0.955, 0.8)], 0.007), '#8a6a40', 0.002, 0.3, 0.2, 0.5)
    S(cv, poly([(0.958, 0.29), (0.972, 0.335), (0.958, 0.345), (0.952, 0.335)]), '#c8c8c0', 0.003, 0.6, 0.1, 0.5)
    # the big jar lying on its side, straw in its mouth
    cv.mul(blur(ellp(0.22, 0.79, 0.19, 0.03), 0.01), 0.35)
    jm = union(ellp(0.2, 0.66, 0.17, 0.125, -3), ellp(0.055, 0.665, 0.045, 0.065))
    S(cv, jm, rgrad(0.16, 0.6, 0.22, '#e08a52', '#a4502a'), 0.04, 0.3, 0.35, 0.55)
    for x in (0.12, 0.21, 0.29):
        cv.over('#6a2e14', arc(x, 0.66, 0.02, 0.118, 280, 440, 0.006) * jm * 0.7)
    lip = ring(0.37, 0.652, 0.03, 0.08, 0.015)
    cv.over('#2a120a', ellp(0.372, 0.652, 0.026, 0.074))
    cv.over('#e8c860', ellp(0.377, 0.695, 0.022, 0.028) * ellp(0.372, 0.652, 0.026, 0.074))
    S(cv, lip, '#c8703e', 0.006, 0.35, 0.1, 0.5, 0.005)
    S(cv, lines([((0.36, 0.71), (0.42, 0.74)), ((0.37, 0.72), (0.41, 0.76)), ((0.355, 0.715), (0.385, 0.765))], 0.004), '#e8c860', 0.002, 0.3, 0.1, 0.4, 0.003)
    # staff and bag
    S(cv, line([(0.06, 0.88), (0.36, 0.93)], 0.008), '#7a5a32', 0.003, 0.3, 0.3, 0.5)
    S(cv, spoly([(0.13, 0.84), (0.2, 0.83), (0.22, 0.88), (0.17, 0.91), (0.11, 0.9)], 4), '#9a7a4e', 0.012, 0.2, 0.3, 0.5)
    # the philosopher leaning back on the jar: one hand shades his eyes, the other waves the king away
    sk = SK['fair']
    ph = body(cv, (0.445, 0.71), (0.48, 0.86), 0.64, d=1, arms=([(0.515, 0.665), (0.478, 0.612)], [(0.55, 0.75), (0.61, 0.69)]),
              legs=([(0.58, 0.82), (0.67, 0.89)], [(0.57, 0.77), (0.63, 0.885)]), cloth='#8a7a5e', skin=sk, legc=sk, shoe=None, sleeve=0.3,
              head=(0.44, 0.645), robe=[(0.41, 0.76), (0.53, 0.76), (0.6, 0.87), (0.43, 0.9)])
    cm = ph['mask']
    cv.over('#6a5a42', cm * rects([(0.45, 0.78, 0.48, 0.81), (0.51, 0.84, 0.54, 0.87)]) * 0.9)
    cv.mul(cm * lines([((0.47, 0.87), (0.49, 0.9)), ((0.53, 0.86), (0.52, 0.895)), ((0.57, 0.855), (0.585, 0.885))], 0.004), 0.35)
    hd(cv, 0.442, 0.645, 0.05, sk, d=1, expr='annoyed', hair='bald', hairc='#c8c4bc', beard='full', beardc='#e0dcd4', tilt=-8)
    hand(cv, 0.478, 0.61, 0.018, sk, ang=-20)
    fg = union(*[ellp(0.61 + 0.017 * math.cos(math.radians(a)), 0.69 + 0.017 * math.sin(math.radians(a)), 0.012, 0.0045, a) for a in (-150, -110, -70, -30)])
    S(cv, fg, sk, 0.003, 0.2, 0, 0.45, 0.003)
    motion(cv, [arcpts(0.62, 0.69, 0.04, 0.04, -70, 10, 6), arcpts(0.62, 0.69, 0.055, 0.055, -60, 0, 6)], '#ffffff', 0.004, 0.8)
    # the young king, his long shadow falling across the philosopher
    cv.mul(blur(poly([(0.69, 0.935), (0.775, 0.93), (0.58, 0.68), (0.49, 0.6), (0.43, 0.63), (0.52, 0.74)]), 0.008), 0.3)
    ksk = SK['fair']
    S(cv, spoly([(0.74, 0.5), (0.79, 0.52), (0.82, 0.68), (0.84, 0.86), (0.78, 0.88), (0.75, 0.7)], 5), '#5a2478', 0.02, 0.3, 0.3, 0.55)
    kg = person(cv, 0.73, 0.93, 0.66, d=-1, cloth='#f4f0e6', skin=ksk, arms=([(-0.12, -0.5), (-0.1, -0.38)], [(0.14, -0.56), (0.25, -0.52)]),
                legs='stand', robe='tunic', legc=ksk, shoe='#8a5a2a', expr='puzzled', hair='tousled', hairc='#c08a36', look=(0.6, 0.6))
    cl = spoly([(0.79, 0.49), (0.69, 0.5), (0.665, 0.58), (0.7, 0.6), (0.76, 0.56), (0.8, 0.53)], 4)
    S(cv, cl, '#6a2a8a', 0.012, 0.35, 0.2, 0.55)
    S(cv, ell(0.705, 0.555, 0.009), '#f0c040', 0.004, 0.6, 0, 0.5, 0.003)
    hx, hy = kg['head']
    hr = kg['hr']
    S(cv, line(arcpts(hx, hy - 0.1 * hr, hr * 1.04, hr * 0.45, 195, 345, 10), hr * 0.22), '#f4c838', hr * 0.08, 0.7, 0, 0.5, 0.004)
    S(cv, sline([(hx + 0.95 * hr, hy - 0.25 * hr), (hx + 1.5 * hr, hy + 0.3 * hr), (hx + 1.7 * hr, hy + 0.9 * hr)], hr * 0.14), '#f4c838', 0.003, 0.5, 0, 0.5, 0.003)
    gem_glints(cv, [(hx - 0.4 * hr, hy - 0.62 * hr)], 0.005)
    return fin(cv)


# ============================================================== ZF 3. NICOMEDIA FIRE
@reg
def hz_zf_nicomedia_fire():
    cv = Canvas(8103)
    cv.fill(vgrad('#070a1e', '#33203a', 0.0, 0.62))
    K.stars(cv, 25, region=lambda x, y: y < 0.25 and x < 0.45)
    cv.add('#ff6a20', rmask(0.72, 0.52, 0.75) ** 1.6 * 0.75)
    # smoke columns lit from below
    sm = np.clip((noise(cv.rng, 6, 3) - 0.35) * 1.8, 0, 1) * blur(poly([(0.42, 0.45), (0.98, 0.45), (1.1, 0.0), (0.5, 0.0)]), 0.06)
    cv.over('#3a2a2a', sm * 0.8)
    cv.add('#ff8a3a', sm * vmask(0.15, 0.45) * 0.35)
    # the burning town: tiled roofs and a colonnaded hall
    for (x0, x1, top, ridge) in ((0.38, 0.55, 0.47, 0.41), (0.9, 1.1, 0.46, 0.4), (0.5, 0.64, 0.5, 0.45)):
        hm = rect(x0, top, x1, 0.66)
        S(cv, hm, '#6a4a3e', 0.006, 0.2, 0.3, 0.5)
        rf = poly([(x0 - 0.01, top), ((x0 + x1) / 2, ridge), (x1 + 0.01, top)])
        S(cv, rf, '#8a3a24', 0.006, 0.3, 0.2, 0.5)
        cv.mul(rf * lines([((x, ridge), (x, top)) for x in np.arange(x0, x1, 0.012)], 0.003), 0.3)
        cv.add('#ffcf70', hm * rects([(x, top + 0.04, x + 0.015, top + 0.07) for x in np.arange(x0 + 0.02, x1 - 0.02, 0.04)]) * 0.8)
    hall = rect(0.62, 0.36, 0.92, 0.66)
    cv.over('#2a1a1a', hall)
    for x in np.arange(0.635, 0.92, 0.04):
        S(cv, rect(x - 0.011, 0.38, x + 0.011, 0.64), hgrad('#f0e0d0', '#b89a88', x - 0.011, x + 0.012), 0.006, 0.3, 0.2, 0.5)
    S(cv, rect(0.61, 0.345, 0.93, 0.385), '#e8d8c8', 0.005, 0.3, 0.2, 0.5)
    S(cv, poly([(0.6, 0.348), (0.77, 0.29), (0.94, 0.348)]), '#8a3a24', 0.006, 0.3, 0.2, 0.5)
    cv.add('#ff9a40', hall * vmask(0.66, 0.36) * 0.35)
    for (x, b, s) in ((0.45, 0.43, 0.12), (0.72, 0.3, 0.16), (0.84, 0.32, 0.12), (0.97, 0.42, 0.13), (0.57, 0.47, 0.09), (0.66, 0.31, 0.1)):
        K.flame(cv, x, b, s)
    sparkles(cv, 30, 0.4, 0.05, 1.0, 0.4, '#ffd070', 0.002, 0.005, a=0.9, glow=0.6)
    # the citizens who stand and watch, beyond the parapet
    sil(cv, [(x, 0.7) for x in (0.47, 0.52, 0.56, 0.62, 0.67, 0.71, 0.77, 0.82, 0.88)], 0.17, '#1a1016', '#ff9a50', (0.3, -1))
    # the loggia: parapet, floor, column
    S(cv, rect(XMIN - 0.1, 0.645, XMAX + 0.1, 0.71), '#d8c8b8', 0.006, 0.3, 0.35, 0.5)
    cv.add('#ff8a40', rect(XMIN - 0.1, 0.645, XMAX + 0.1, 0.71) * hmask(0.3, 0.9) * 0.25)
    cv.over(vgrad('#3a2a2a', '#1a1214', 0.71, 1.0), band(0.71, 1.1))
    S(cv, rect(XMIN - 0.1, 0.0, 0.11, 1.05), hgrad('#4a3a36', '#7a6050', XMIN, 0.11), 0.012, 0.25, 0.35, 0.5)
    # bronze lampstand with its lamp
    S(cv, union(line([(0.47, 0.95), (0.47, 0.62)], 0.009), poly([(0.43, 0.96), (0.51, 0.96), (0.47, 0.92)]), ellp(0.47, 0.615, 0.03, 0.008)), '#a8783a', 0.004, 0.6, 0.3, 0.5)
    S(cv, ellp(0.475, 0.6, 0.03, 0.012), '#c08a42', 0.005, 0.6, 0.1, 0.5)
    flamelet(cv, 0.502, 0.592, 0.022, 0.9)
    lamp_glow(cv, 0.5, 0.6, 0.35, '#ffc070', 0.45)
    # the governor in his toga, writing on a wax tablet
    sk = SK['fair']
    S(cv, rect(0.2, 0.79, 0.36, 0.83), '#5a3a22', 0.004, 0.25, 0.3, 0.5)
    S(cv, rects([(0.21, 0.83, 0.225, 0.95), (0.335, 0.83, 0.35, 0.95)]), '#4a2e1a', 0.003, 0.2, 0.3, 0.5)
    g = seated(cv, 0.27, 0.79, 0.62, d=1, lean=0.04, arms=([(0.09, -0.44), (0.17, -0.38)], [(0.14, -0.47), (0.25, -0.43)]),
               cloth='#f2ece0', skin=sk, legc=sk, shoe='#6a4a2a', robe=[(-0.1, -0.42), (0.12, -0.42), (0.3, -0.3), (0.28, -0.1), (0.04, -0.12), (-0.12, -0.3)],
               expr='intent', hair='short', hairc='#5a5048', look=(0.8, 1.0))
    cv.mul(g['mask'] * lines([((0.24, 0.62), (0.36, 0.8)), ((0.26, 0.6), (0.4, 0.74)), ((0.22, 0.7), (0.3, 0.84))], 0.004), 0.22)
    cv.over('#7a2a6a', g['mask'] * line([(0.285, 0.6), (0.29, 0.77)], 0.008) * 0.8)
    tb = rot(rect(0.33, 0.645, 0.415, 0.705), -12, 0.37, 0.675)
    S(cv, tb, '#9a6a3a', 0.006, 0.3, 0.3, 0.5)
    cv.over('#3a2414', rot(rect(0.338, 0.652, 0.407, 0.698), -12, 0.37, 0.675))
    cv.over('#c8a070', rot(lines([((0.345, y), (0.398, y)) for y in (0.664, 0.676, 0.688)], 0.0025), -12, 0.37, 0.675) * 0.7)
    hand(cv, 0.345, 0.7, 0.015, sk)
    S(cv, line([(0.425, 0.64), (0.4, 0.668)], 0.004), '#c8a050', 0.002, 0.5, 0.1, 0.5, 0.003)
    hand(cv, 0.425, 0.65, 0.015, sk)
    rim(cv, union(g['mask'], g['hm']), '#ffc070', 1, -0.3, 0.6, 0.006)
    # the single leather bucket
    bk = poly([(0.12, 0.86), (0.19, 0.86), (0.18, 0.95), (0.13, 0.95)])
    S(cv, bk, '#7a4a24', 0.01, 0.3, 0.35, 0.55)
    S(cv, arc(0.155, 0.86, 0.035, 0.04, 180, 360, 0.005), '#3a2414', 0.002, 0.3, 0.1, 0.5)
    S(cv, ellp(0.155, 0.86, 0.035, 0.008), '#4a2a14', 0.003, 0.2, 0, 0.5)
    return fin(cv)


# ============================================================== ZF 4. THE BLANK TABLET
@reg
def hz_zf_blank_tablet():
    cv = Canvas(8104)
    cv.fill(vgrad('#c8b898', '#a89878', 0.0, 0.8))
    hl = [((XMIN, y), (XMAX, y)) for y in np.arange(0.06, 0.8, 0.075)]
    vl = []
    for i, y in enumerate(np.arange(0.06, 0.8, 0.075)):
        vl += [((x, y), (x, y + 0.075)) for x in np.arange(XMIN + (0.07 if i % 2 else 0.0), XMAX, 0.14)]
    cv.mul(lines(hl + vl, 0.004), 0.25)
    cv.add('#fff0d0', lines(hl, 0.002) * 0.1)
    # doorway to the bright courtyard
    dm = rect(0.08, 0.2, 0.24, 0.8)
    cv.over(vgrad('#f6e8c0', '#e0c890', 0.2, 0.8), dm)
    cv.over('#b8c890', dm * band(0.62, 0.8) * 0.7)
    S(cv, sub(rect(0.06, 0.17, 0.26, 0.8), dm), '#8a7a60', 0.01, 0.25, 0.3, 0.5)
    cv.add('#fff0c0', blur(poly([(0.08, 0.8), (0.24, 0.8), (0.5, 1.02), (0.12, 1.02)]), 0.02) * 0.3)
    # stone floor
    fl = band(0.8, 1.1)
    cv.over(vgrad('#b0a080', '#8a7a5e', 0.8, 1.0), fl)
    cv.mul(lines([((XMIN, 0.86), (XMAX, 0.86)), ((XMIN, 0.94), (XMAX, 0.94))] + [((0.5 + k * 0.1, 0.8), (0.5 + k * 0.2, 1.05)) for k in range(-7, 8)], 0.003) * fl, 0.2)
    # the elders in Spartan red
    e2 = person(cv, 0.9, 0.86, 0.6, d=-1, cloth='#9a241c', skin=SK['olive'], arms='fold', legs='stand', robe='long', shoe='#4a3020',
                expr='stare', hair='long', hairc='#a8a49c', beard='long', beardc='#c8c4bc', look=(1, 0.3))
    e1 = person(cv, 0.73, 0.92, 0.66, d=-1, cloth='#b02a22', skin=SK['tan'], arms=([(-0.1, -0.5), (-0.09, -0.38)], [(0.1, -0.56), (0.07, -0.72)]),
                legs='stand', robe='long', shoe='#4a3020', expr='puzzled', hair='long', hairc='#6a6058', beard='full', beardc='#8a8278',
                look=(1, 0.4))
    hx, hy = e1['head']
    hand(cv, hx - 0.05, hy + 0.055, 0.016, SK['tan'])
    # the young woman scraping away the wax
    sk = SK['fair']
    w = person(cv, 0.33, 0.95, 0.7, d=1, cloth='#dccca4', skin=sk, arms=([(0.02, -0.46), (0.12, -0.5)], [(0.17, -0.5), (0.32, -0.58)]),
               legs='stand', robe='long', shoe='#6a4a2a', expr='calm', hair='bun', hairc='#2a1a10', look=(1, 0.7))
    cv.over('#8a5a2a', w['mask'] * band(0.655, 0.67) * hmask(0.28, 0.29) * (1 - hmask(0.4, 0.41)))
    cv.mul(w['mask'] * lines([((x, 0.7), (x + 0.01, 0.95)) for x in (0.3, 0.34, 0.38)], 0.004), 0.15)
    # the folding tablet: left leaf still waxed, right leaf scraped to the cut wood
    L = poly([(0.395, 0.505), (0.505, 0.49), (0.51, 0.65), (0.4, 0.665)])
    R_ = poly([(0.505, 0.49), (0.62, 0.48), (0.625, 0.64), (0.51, 0.65)])
    S(cv, union(L, R_), '#c8a06a', 0.008, 0.3, 0.35, 0.55)
    cv.over('#e0a838', poly([(0.405, 0.515), (0.497, 0.502), (0.502, 0.64), (0.41, 0.653)]))
    cv.add('#fff0b0', poly([(0.405, 0.515), (0.497, 0.502), (0.45, 0.6), (0.41, 0.6)]) * 0.25)
    inner = poly([(0.513, 0.5), (0.612, 0.491), (0.617, 0.63), (0.518, 0.638)])
    cv.over('#efd8a8', inner)
    cv.over('#e0a838', inner * band(0.47, 0.53))
    rng = np.random.default_rng(84)
    segs = []
    for i, y in enumerate(np.arange(0.545, 0.63, 0.016)):
        x = 0.522
        while x < 0.605:
            L_ = 0.008 + 0.014 * rng.random()
            segs.append(((x, y), (min(x + L_, 0.608), y - 0.001)))
            x += L_ + 0.006
    cv.over('#5a3414', lines(segs, 0.0035) * 0.9)
    S(cv, line([(0.506, 0.49), (0.511, 0.65)], 0.004), '#8a6a3a', 0.002, 0.3, 0, 0.5)
    for (x, y, r) in ((0.6, 0.67, 0.008), (0.57, 0.7, 0.007), (0.63, 0.72, 0.006), (0.55, 0.9, 0.008), (0.62, 0.93, 0.007)):
        S(cv, arc(x, y, r, r * 0.8, 160, 520, r * 0.5), '#f0b840', 0.002, 0.4, 0.1, 0.4, 0.003)
    S(cv, line([(0.645, 0.5), (0.585, 0.56)], 0.006), '#c8903a', 0.002, 0.7, 0.2, 0.5, 0.003)
    hand(cv, 0.638, 0.51, 0.017, sk)
    hand(cv, 0.41, 0.6, 0.017, sk)
    return fin(cv)


# ============================================================== ZF 5. THE LETTER SENT BACK
@reg
def hz_zf_letter_sent_back():
    cv = Canvas(8105)
    cv.fill(rgrad(0.5, 0.58, 0.85, '#d8ae74', '#3e2a18'))
    cv.mul(lines([((0.45, -0.1), (x, 1.05)) for x in np.arange(-0.7, 1.8, 0.17)], 0.004), 0.22)
    cv.add('#fff0c8', lines([((0.45, -0.1), (x + 0.007, 1.05)) for x in np.arange(-0.7, 1.8, 0.17)], 0.002) * 0.08)
    S(cv, rect(0.09, -0.05, 0.12, 0.95), hgrad('#7a5a32', '#4a3018', 0.09, 0.12), 0.005, 0.3, 0.35, 0.5)
    cv.over(vgrad('#3a2a1a', '#22160c', 0.86, 1.0), band(0.86, 1.1))
    # the door of the tent: dawn outside, the besieged town on its hill
    op = poly([(0.66, 0.88), (0.675, 0.32), (0.75, 0.17), (0.88, 0.17), (0.95, 0.32), (0.965, 0.88)])
    cv.over(vgrad('#4a5a8a', '#f2b090', 0.17, 0.58), op)
    cv.add('#ffe0b0', op * rmask(0.86, 0.58, 0.25) * 0.6)
    hill = op * poly([(0.6, 0.62), (0.72, 0.52), (0.82, 0.47), (0.92, 0.5), (1.0, 0.56), (1.0, 0.9), (0.6, 0.9)])
    cv.over('#5a6680', hill)
    town = op * union(rect(0.74, 0.42, 0.93, 0.5), *[rect(x - 0.012, 0.39, x + 0.012, 0.5) for x in (0.745, 0.8, 0.86, 0.925)],
                      poly([(0.82, 0.4), (0.835, 0.33), (0.85, 0.4)]))
    S(cv, town, '#8a98b0', 0.004, 0.2, 0.15, 0.4)
    cv.mul(town * rects([(x, 0.386, x + 0.006, 0.393) for x in np.arange(0.735, 0.94, 0.012)]), 0.5)
    cv.over('#3e4a44', op * band(0.62, 0.9))
    for (pts) in ([(0.63, 0.92), (0.665, 0.4), (0.75, 0.15), (0.66, 0.2), (0.58, 0.42), (0.54, 0.92)],
                  [(0.975, 0.92), (0.965, 0.4), (0.88, 0.15), (0.97, 0.2), (1.04, 0.42), (1.06, 0.92)]):
        fm = spoly(pts, 4)
        S(cv, fm, vgrad('#b88c5a', '#6e4c2c', 0.15, 0.92), 0.02, 0.2, 0.35, 0.5)
        cv.mul(fm * lines([((pts[0][0] - 0.02, 0.92), (pts[2][0], 0.18)), ((pts[0][0] - 0.05, 0.92), (pts[2][0] - 0.02, 0.2))], 0.004), 0.3)
    # the general waiting in the doorway
    gn = person(cv, 0.81, 0.93, 0.66, d=-1, cloth='#8a94a4', skin=SK['fair'], arms='hips', legs='stand', legc='#c8a878', shoe='#3a2618',
                robe='coat', robec='#6a4a2a', expr='stern', hair='long', hairc='#6a4a2a', beard='short', beardc='#5a3a1e',
                hat='broad', hatc='#2a2420', hat_trim='#c8a040')
    gm_ = gn['mask']
    cv.over('#3a2618', gm_ * band(0.84, 0.95) * hmask(0.74, 0.75) * (1 - hmask(0.88, 0.89)))
    cv.over('#b8282a', gm_ * line([(0.85, 0.5), (0.77, 0.66)], 0.022) * 0.9)
    cv.add('#ffffff', gm_ * band(0.48, 0.62) * hmask(0.78, 0.82) * (1 - hmask(0.82, 0.86)) * 0.25)
    hx, hy = gn['head']
    hr = gn['hr']
    S(cv, sline([(hx - 0.2 * hr, hy - 1.3 * hr), (hx + 0.9 * hr, hy - 1.7 * hr), (hx + 1.7 * hr, hy - 1.2 * hr)], hr * 0.35), '#f4f0e6', hr * 0.1, 0.3, 0.1, 0.5, 0.004)
    rim(cv, union(gm_, gn['hm']), '#c8d8ff', 1, -0.3, 0.6, 0.006)
    rim(cv, union(gm_, gn['hm']), '#ffc070', -1, 0.0, 0.35, 0.005)
    # the drum
    dr = union(rect(0.585, 0.86, 0.695, 0.95), ellp(0.64, 0.95, 0.055, 0.014))
    S(cv, dr, '#c8b080', 0.01, 0.3, 0.35, 0.5)
    cv.over('#a82a22', dr * (band(0.86, 0.875) + band(0.935, 0.96)))
    cv.mul(dr * lines([((0.59 + 0.02 * k, 0.875), (0.6 + 0.02 * k + 0.01, 0.935)) for k in range(6)] + [((0.6 + 0.02 * k, 0.935), (0.59 + 0.02 * k + 0.01, 0.875)) for k in range(6)], 0.003), 0.4)
    S(cv, ellp(0.64, 0.86, 0.055, 0.014), '#efe4c8', 0.004, 0.3, 0, 0.5)
    # the table top, the young man bent over the cipher, the table front
    top = poly([(0.35, 0.6), (0.66, 0.6), (0.69, 0.69), (0.33, 0.69)])
    S(cv, top, '#7a5230', 0.006, 0.3, 0.35, 0.5)
    S(cv, rect(0.17, 0.72, 0.34, 0.745), '#5a3a20', 0.004, 0.25, 0.3, 0.5)
    S(cv, rects([(0.18, 0.745, 0.195, 0.9), (0.315, 0.745, 0.33, 0.9)]), '#4a2e18', 0.003, 0.2, 0.3, 0.5)
    sk = SK['fair']
    ym = seated(cv, 0.25, 0.72, 0.62, d=1, lean=0.12, arms=([(0.1, -0.42), (0.21, -0.42)], [(0.16, -0.45), (0.3, -0.43)]),
                cloth='#1e1c24', skin=sk, legc='#2a2830', shoe='#1a1410', sleeve=0.85, coll='bands', expr='intent', hair='long',
                hairc='#4a2a14', look=(0.8, 1.0))
    pp = poly([(0.38, 0.605), (0.6, 0.6), (0.615, 0.675), (0.37, 0.685)])
    S(cv, pp, '#f2e8d0', 0.004, 0.2, 0.2, 0.45)
    rng = np.random.default_rng(55)
    for i in range(4):
        y = 0.615 + i * 0.016
        rs = [(x, y - 0.0025, x + 0.006, y + 0.0025) for x in np.arange(0.39, 0.6, 0.0105) if rng.random() < 0.85]
        cv.over('#1e1a18', rects(rs) * 0.9)
        if i < 3:
            cv.over('#a03a24', lines([((x, y + 0.008), (x + 0.02, y + 0.008)) for x in np.arange(0.39, 0.6 - 0.12 * (i == 2), 0.026)], 0.003) * 0.85)
    hand(cv, 0.38, 0.65, 0.015, sk)
    S(cv, sline([(0.437, 0.655), (0.455, 0.6), (0.475, 0.57)], 0.004), '#f4f0e8', 0.002, 0.3, 0.15, 0.45, 0.003)
    hand(cv, 0.437, 0.652, 0.015, sk)
    S(cv, poly([(0.33, 0.69), (0.69, 0.69), (0.69, 0.725), (0.33, 0.725)]), '#5a3a20', 0.004, 0.25, 0.25, 0.5)
    S(cv, rects([(0.345, 0.72, 0.36, 0.92), (0.66, 0.72, 0.675, 0.92)]), '#4a2e18', 0.003, 0.2, 0.3, 0.5)
    candle(cv, 0.635, 0.64, 0.085, 0.013)
    lamp_glow(cv, 0.635, 0.55, 0.45, '#ffb860', 0.45)
    rim(cv, union(ym['mask'], ym['hm']), '#ffc070', 1, -0.4, 0.5, 0.006)
    return fin(cv)


# ============================================================== ZF 6. THIRTY DAYS ON THE ISLAND
@reg
def hz_zf_thirty_days():
    cv = Canvas(8106)
    cv.fill(vgrad('#2a76c8', '#c4e2f2', 0.0, 0.44))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.6) * 2.6, 0, 1) * 0.5 * vmask(0.4, 0.0))
    mt = poly([(XMIN - 0.1, 0.42), (0.0, 0.22), (0.12, 0.15), (0.24, 0.18), (0.38, 0.1), (0.52, 0.16), (0.66, 0.26), (0.8, 0.33),
               (0.95, 0.41), (XMAX + 0.1, 0.44), (XMAX + 0.1, 0.5), (XMIN - 0.1, 0.5)])
    S(cv, mt, vgrad('#b8ae9a', '#8a8270', 0.1, 0.46), 0.02, 0.1, 0.0, 0.35)
    cv.mul(mt * np.clip((noise(cv.rng, 18, 2) - 0.45) * 2, 0, 1), 0.25)
    cv.over('#6a7a4a', mt * np.clip((noise(cv.rng, 40, 1) - 0.7) * 5, 0, 1) * 0.6)
    cv.mul(poly([(0.38, 0.1), (0.52, 0.16), (0.66, 0.26), (0.8, 0.33), (0.95, 0.41), (0.6, 0.46), (0.45, 0.3)]), 0.18)
    K.sea(cv, '#1ea8b0', horizon=0.47, waves=0.6)
    # the walled town of pale stone with its roofs
    rng = np.random.default_rng(66)
    for (yb, x0) in ((0.375, 0.02), (0.41, 0.0), (0.445, 0.03)):
        wl, rf = Z(), Z()
        for x in np.arange(x0, 0.6, 0.043):
            h = 0.026 + 0.012 * rng.random()
            wl = union(wl, rect(x, yb - h, x + 0.04, yb))
            rf = union(rf, poly([(x - 0.004, yb - h), (x + 0.02, yb - h - 0.016), (x + 0.044, yb - h)]))
        S(cv, wl, '#efe6d2', 0.004, 0.2, 0.2, 0.4)
        cv.mul(wl * rects([(x + 0.012, yb - 0.018, x + 0.02, yb - 0.008) for x in np.arange(x0, 0.6, 0.043)]), 0.45)
        S(cv, rf, '#c8643a', 0.004, 0.25, 0.15, 0.4)
    S(cv, union(rect(0.325, 0.24, 0.35, 0.37), poly([(0.32, 0.24), (0.3375, 0.2), (0.355, 0.24)])), '#e8dcc4', 0.004, 0.25, 0.2, 0.45)
    S(cv, union(rect(0.05, 0.26, 0.13, 0.42), ellp(0.09, 0.26, 0.04, 0.012)), hgrad('#f2ead8', '#c0b49c', 0.05, 0.13), 0.01, 0.25, 0.25, 0.5)
    S(cv, rects([(x, 0.24, x + 0.009, 0.258) for x in np.arange(0.054, 0.125, 0.017)]), '#e8e0cc', 0.002, 0.2, 0, 0.4)
    wall = union(poly([(XMIN - 0.1, 0.44), (0.64, 0.455), (0.64, 0.485), (XMIN - 0.1, 0.475)]),
                 *[union(rect(x - 0.022, 0.43, x + 0.022, 0.49), ellp(x, 0.43, 0.022, 0.006)) for x in (0.16, 0.38, 0.6)])
    S(cv, wall, hgrad('#f4ecda', '#d0c4aa', 0.0, 0.64), 0.006, 0.25, 0.25, 0.5)
    # the islet with the waiting huts
    isl = spoly([(0.56, 0.605), (0.6, 0.56), (0.7, 0.535), (0.85, 0.54), (0.95, 0.56), (0.99, 0.605)], 5)
    S(cv, isl, vgrad('#e2dac4', '#a8a088', 0.53, 0.61), 0.02, 0.2, 0.2, 0.5)
    cv.over('#7a8a4a', isl * np.clip((noise(cv.rng, 30, 1) - 0.62) * 4, 0, 1) * 0.7)
    for (x, y) in ((0.65, 0.555), (0.745, 0.545), (0.88, 0.552)):
        S(cv, rect(x - 0.03, y - 0.03, x + 0.03, y), '#e6dcc6', 0.004, 0.2, 0.25, 0.5)
        S(cv, poly([(x - 0.034, y - 0.03), (x, y - 0.05), (x + 0.034, y - 0.03)]), '#b8a890', 0.004, 0.2, 0.15, 0.5)
        cv.over('#3a2a20', rect(x - 0.007, y - 0.018, x + 0.007, y))
    crowd(cv, [(0.7, 0.54), (0.715, 0.545), (0.81, 0.538), (0.825, 0.542)], 0.022, np.random.default_rng(6),
          ['#8a5a3a', '#4a5a7a', '#a8423a'])
    # the merchant ship riding at anchor
    sqship(cv, 0.79, 0.71, 0.25, sails=False, masts=2, hull='#5a3a22', sail='#e6dcc4')
    S(cv, line([(0.935, 0.66), (0.975, 0.73)], 0.003), '#3a2a1a', 0.001, 0.2, 0.1, 0.4, 0.003)
    cv.add('#ffffff', lines([((0.62, 0.725), (0.96, 0.725)), ((0.66, 0.735), (0.92, 0.735))], 0.003) * 0.5)
    # the health officers in their boat, keeping their distance
    for (x, d_) in ((0.2, 1), (0.31, 1)):
        seated(cv, x, 0.84, 0.3, d=d_, lean=0.06, arms=([(0.12, -0.45), (0.22, -0.45)], [(0.14, -0.46), (0.25, -0.46)]), legs=False,
               cloth='#e8e0cc', skin=SK['tan'], expr='calm', hair='short', hairc='#2a1a10', hat='flatcap' if x < 0.25 else None, hatc='#5a4a3a')
    S(cv, lines([((0.24, 0.78), (0.12, 0.93)), ((0.35, 0.78), (0.26, 0.94))], 0.007), '#9a7a4a', 0.002, 0.3, 0.2, 0.5)
    S(cv, sline([(0.47, 0.645), (0.56, 0.6), (0.62, 0.57)], 0.005), '#8a6a3a', 0.002, 0.3, 0.2, 0.5, 0.003)
    S(cv, rot(rect(0.605, 0.545, 0.64, 0.57), 12, 0.62, 0.56), '#f4ecd8', 0.003, 0.2, 0.2, 0.45)
    of = person(cv, 0.42, 0.85, 0.42, d=1, cloth='#a82a2a', skin=SK['fair'], arms=([(0.06, -0.62), (0.08, -0.78)], [(0.14, -0.52), (0.22, -0.56)]),
                legs=None, robe='long', expr='stern', hair='short', hairc='#3a2a1a', beard='short', beardc='#3a2a1a', hat='beret', hatc='#1e1a1e')
    hull = poly([(0.08, 0.815), (0.53, 0.815), (0.49, 0.885), (0.13, 0.885)])
    S(cv, hull, vgrad('#8a5a34', '#5a3a20', 0.815, 0.885), 0.01, 0.3, 0.3, 0.55)
    cv.over('#e8d8b0', hull * band(0.815, 0.826) * 0.9)
    cv.add('#ffffff', lines([((0.06, 0.9), (0.56, 0.9)), ((0.1, 0.915), (0.5, 0.915))], 0.003) * 0.45)
    return fin(cv)


# ============================================================== ZF 7. THE ENVOY WHO COULD NOT STAY
def orrery(cv, cx, cy, r):
    S(cv, union(rect(cx - r * 0.12, cy, cx + r * 0.12, cy + r * 0.9), ellp(cx, cy + r * 0.95, r * 0.55, r * 0.14)), '#b8862e', r * 0.08, 0.6, 0.3, 0.5)
    for (rx, ry, a) in ((r, r * 0.34, 0), (r * 0.72, r * 0.25, 0), (r * 0.9, r * 0.9, 0)):
        S(cv, ring(cx, cy - r * 0.1, rx, ry, max(0.004, r * 0.05)), '#d8a840', 0.002, 0.7, 0.15, 0.45, 0.003)
    S(cv, ell(cx, cy - r * 0.1, r * 0.2), '#f4c030', r * 0.1, 0.8, 0.1, 0.5)
    for (u, v, c, k) in ((-1.0, 0.0, '#5a8ad8', 0.11), (0.72, 0.1, '#c84a2a', 0.09), (0.3, -0.33, '#efe8d8', 0.08), (-0.55, 0.22, '#8ab86a', 0.07)):
        S(cv, ell(cx + u * r, cy - r * 0.1 + v * r, r * k), c, r * 0.05, 0.6, 0.1, 0.5, 0.003)


@reg
def hz_zf_envoy_refused():
    cv = Canvas(8107)
    cv.fill(vgrad('#f2ca4a', '#c89428', 0.0, 0.68))
    cv.mul(band(0.0, 0.68) * (np.sin(XN * 2 * math.pi / 0.09) * 0.5 + 0.5), 0.1)
    val = union(band(-0.1, 0.09), ells([(x, 0.09, 0.046, 0.03) for x in np.arange(XMIN, XMAX + 0.05, 0.092)]))
    S(cv, val, '#b8281e', 0.008, 0.3, 0.35, 0.5)
    cv.over('#f0c040', band(0.065, 0.077) * 0.9)
    cv.over('#5a1e14', band(0.66, 1.1))
    cp = poly([(XMIN - 0.2, 1.05), (XMAX + 0.2, 1.05), (0.84, 0.68), (0.16, 0.68)])
    cv.over('#a82a28', cp)
    inner = poly([(0.04, 0.99), (0.96, 0.99), (0.78, 0.71), (0.22, 0.71)])
    cv.over('#2a3a7a', cp * (1 - inner) * 0.95)
    cv.over('#e8b840', edge_m(inner, 5) * 0.9)
    cv.over('#d8a030', inner * ells([(0.5, 0.84, 0.09, 0.05)]) * 0.5)
    for x in (0.085, 0.915):
        S(cv, rect(x - 0.03, 0.08, x + 0.03, 0.72), hgrad('#c83a28', '#7a1a12', x - 0.03, x + 0.03), 0.012, 0.35, 0.35, 0.55)
        cv.over('#f0c040', rect(x - 0.03, 0.08, x + 0.03, 0.72) * (band(0.12, 0.14) + band(0.68, 0.7)) * 0.9)
    # the dais, the screen and the throne
    S(cv, rect(0.6, 0.16, 0.9, 0.52), '#8a1e16', 0.01, 0.3, 0.35, 0.55)
    cv.over('#f0c040', edge_m(rect(0.61, 0.17, 0.89, 0.51), 5) * 0.9)
    cv.over('#c8902a', rect(0.6, 0.16, 0.9, 0.52) * np.clip(np.sin(XN * 90) * np.sin(YN * 90) - 0.6, 0, 1) * 0.6)
    for (x0, x1, y0, y1) in ((0.54, 0.98, 0.6, 0.68), (0.58, 0.94, 0.54, 0.6)):
        m = rect(x0, y0, x1, y1)
        S(cv, m, '#a8281e', 0.006, 0.3, 0.35, 0.55)
        cv.over('#f0c040', m * band(y0, y0 + 0.008) * 0.9)
    S(cv, rect(0.67, 0.3, 0.85, 0.47), '#c8302a', 0.01, 0.4, 0.3, 0.55)
    cv.over('#f0c040', edge_m(rect(0.67, 0.3, 0.85, 0.47), 5) * 0.9)
    S(cv, rects([(0.655, 0.42, 0.685, 0.54), (0.835, 0.42, 0.865, 0.54)]), '#c8302a', 0.006, 0.4, 0.3, 0.55)
    em = seated(cv, 0.76, 0.48, 0.34, d=-1, lean=0.0, arms=([(0.06, -0.43), (0.14, -0.36)], [(0.08, -0.43), (0.16, -0.37)]),
                cloth='#f4c430', skin=SK['fair'], shoe='#1e1a1a', robe=[(-0.1, -0.42), (0.12, -0.42), (0.28, -0.3), (0.26, 0.0), (-0.1, 0.0)],
                expr='calm', hair='short', hairc='#3a3430', beard='short', beardc='#e8e4dc', hat='conical', hatc='#c8302a')
    cv.over('#1e2a5a', em['mask'] * band(0.37, 0.39) * 0.9)
    # the gifts and the servants who carry them
    S(cv, union(line([(0.24, 0.66), (0.29, 0.5)], 0.006), line([(0.34, 0.66), (0.29, 0.5)], 0.006), line([(0.29, 0.66), (0.29, 0.5)], 0.006)), '#5a3a20', 0.002, 0.3, 0.3, 0.5)
    S(cv, rot(union(rect(0.2, 0.455, 0.4, 0.485), rect(0.18, 0.45, 0.205, 0.49)), 22, 0.29, 0.47), hgrad('#f0cc6a', '#a87a2a', 0.2, 0.4), 0.008, 0.7, 0.3, 0.55)
    s2 = person(cv, 0.4, 0.8, 0.5, d=1, cloth='#2a4a8a', skin=SK['fair'], arms=([(0.08, -0.5), (0.16, -0.58)], [(0.16, -0.52), (0.24, -0.58)]),
                legs='stand', robe='long', shoe='#1e1a1a', expr='calm', hair='short', hairc='#1e1a1a', hat='skull', hatc='#1e1e24')
    ck = rrect(0.47, 0.42, 0.55, 0.53, 0.01)
    S(cv, ck, '#2a1e16', 0.008, 0.4, 0.3, 0.55)
    cv.over('#f0c040', edge_m(ck, 4) * 0.9)
    S(cv, ell(0.51, 0.465, 0.026), '#f6f2e6', 0.006, 0.4, 0, 0.5, 0.003)
    cv.over('#1e1a1a', lines([((0.51, 0.465), (0.51, 0.445)), ((0.51, 0.465), (0.525, 0.47))], 0.003))
    hand(cv, 0.48, 0.51, 0.014, SK['fair'])
    hand(cv, 0.52, 0.51, 0.014, SK['fair'])
    s1 = person(cv, 0.17, 0.95, 0.64, d=1, cloth='#2e4e94', skin=SK['fair'], arms=([(0.06, -0.56), (0.13, -0.66)], [(0.16, -0.56), (0.23, -0.66)]),
                legs='stand', robe='long', shoe='#1e1a1a', expr='calm', hair='short', hairc='#1e1a1a', hat='skull', hatc='#1e1e24', look=(0.6, -0.5))
    orrery(cv, 0.28, 0.43, 0.075)
    # the envoy on one knee
    ev = kneel(cv, 0.53, 0.87, 0.6, d=1, arms=([(-0.06, -0.42), (-0.03, -0.32)], [(0.1, -0.44), (0.16, -0.3)]), cloth='#2a2444', skin=SK['pale'],
               legc='#f2eee6', shoe='#1a1618', robe=[(-0.12, -0.38), (0.1, -0.38), (0.1, -0.2), (-0.16, -0.12)], coll='jabot',
               expr='calm', hair='short', hairc='#e4e0d8', look=(1, -0.3))
    tri = poly(cr([(0.475, 0.7), (0.5, 0.67), (0.53, 0.69), (0.55, 0.67), (0.56, 0.72), (0.515, 0.735)], 3, True))
    S(cv, tri, '#1a1618', 0.004, 0.3, 0.2, 0.5)
    S(cv, line([(0.49, 0.67), (0.4, 0.74)], 0.004), '#d8d8d0', 0.002, 0.7, 0.2, 0.5, 0.003)
    return fin(cv)


# ============================================================== ZF 8. THE STAR NOBODY WANTED
@reg
def hz_zf_empty_star():
    cv = Canvas(8108)
    cv.fill(vgrad('#9ec4e0', '#dce8e0', 0.0, 0.11))
    rng = cv.rng
    cv.over(vgrad('#9ac070', '#5a9a40', 0.1, 1.0), band(0.1, 1.1))
    cols = ['#a4c878', '#7aa850', '#c4cc78', '#6a9a48', '#d0c486', '#8ab460']
    for i in range(46):
        cx_, cy_ = XMIN + rng.random() * (XMAX - XMIN), 0.11 + rng.random() * 0.92
        w_, h_ = 0.08 + rng.random() * 0.14, (0.03 + rng.random() * 0.05) * (0.4 + cy_)
        m = rot(rect(cx_ - w_ / 2, cy_ - h_ / 2, cx_ + w_ / 2, cy_ + h_ / 2), rng.random() * 30 - 15, cx_, cy_)
        cv.over(cols[i % len(cols)], m * 0.75)
    cv.mul(lines([((XMIN, y), (XMAX, y + 0.02)) for y in np.arange(0.15, 1.0, 0.09)], 0.003), 0.15)
    cv.over('#e8f0f4', vmask(0.26, 0.09) * 0.55)
    CX, CY, KY = 0.5, 0.6, 0.6
    P = lambda u, v: (CX + u, CY + v * KY)

    def starp(R, r):
        return [P((R if k % 2 == 0 else r) * math.cos(math.radians(-90 + 20 * k)), (R if k % 2 == 0 else r) * math.sin(math.radians(-90 + 20 * k)))
                for k in range(18)]

    def circ(rad, n=72):
        return [P(rad * math.cos(2 * math.pi * k / n), rad * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]

    # roads to the three gates, the moat, the ramparts
    for k in (1, 7, 13):
        a = math.radians(-90 + 20 * k)
        cv.over('#e4d6ae', line([P(0.3 * math.cos(a), 0.3 * math.sin(a)), P(0.9 * math.cos(a), 0.9 * math.sin(a))], 0.012) * 0.9)
    moat = poly(starp(0.445, 0.35))
    S(cv, moat, vgrad('#5a9aa8', '#3a7a8a', 0.3, 0.9), 0.012, 0.6, 0.2, 0.45, depth=-1)
    ram = poly(starp(0.4, 0.31))
    cv.mul(blur(shift(ram, 0.012, 0.016), 0.01) * moat, 0.35)
    S(cv, ram, '#a8b878', 0.02, 0.2, 0.0, 0.5)
    cv.over('#ece4cc', edge_m(ram, 7) * 0.95)
    inner = poly(starp(0.35, 0.272))
    S(cv, inner, '#a8c87c', 0.012, 0.1, 0.0, 0.3, depth=-1)
    for k in (1, 7, 13):
        a = math.radians(-90 + 20 * k)
        gx, gy = P(0.3 * math.cos(a), 0.3 * math.sin(a))
        S(cv, rect(gx - 0.02, gy - 0.016, gx + 0.02, gy + 0.008), '#f0e8d4', 0.004, 0.3, 0.3, 0.5)
        cv.over('#e4d6ae', line([P(0.31 * math.cos(a), 0.31 * math.sin(a)), P(0.46 * math.cos(a), 0.46 * math.sin(a))], 0.012))
    # streets: rings and spokes
    st = union(*[line(circ(r_), 0.006) for r_ in (0.12, 0.215)])
    st = union(st, *[line([P(0.075 * math.cos(math.radians(-90 + 20 * k)), 0.075 * math.sin(math.radians(-90 + 20 * k))),
                           P(0.3 * math.cos(math.radians(-90 + 20 * k)), 0.3 * math.sin(math.radians(-90 + 20 * k)))], 0.006) for k in range(1, 18, 2)])
    cv.over('#eadcb6', st * inner)
    # plots: most of them empty, a few houses
    pl, hs, rf = Z(), Z(), Z()
    for rad in (0.165, 0.26):
        for k in range(36):
            a = math.radians(-90 + 10 * k + 5)
            if k % 2 == 0 and rad > 0.2:
                continue
            x, y = P(rad * math.cos(a), rad * math.sin(a))
            m = rect(x - 0.014, y - 0.009, x + 0.014, y + 0.009)
            if rng.random() < 0.18:
                hs = union(hs, rect(x - 0.012, y - 0.008, x + 0.012, y + 0.008))
                rf = union(rf, rect(x - 0.012, y - 0.014, x + 0.012, y - 0.002))
            else:
                pl = union(pl, m)
    cv.over('#c6dca2', pl * inner * 0.9)
    cv.over('#7a9a58', edge_m(pl, 3) * inner * 0.7)
    S(cv, hs, '#efe6d0', 0.003, 0.2, 0.35, 0.45, 0.004)
    S(cv, rf, '#c0503a', 0.003, 0.3, 0.1, 0.45, 0.004)
    # the six-sided square with the drilling soldiers
    hx_ = poly([P(0.078 * math.cos(math.radians(60 * k)), 0.078 * math.sin(math.radians(60 * k))) for k in range(6)])
    S(cv, hx_, '#ece0bc', 0.006, 0.2, 0.2, 0.45, depth=-1)
    S(cv, ellp(CX, CY, 0.012, 0.008), '#c8c0a8', 0.003, 0.4, 0.2, 0.5)
    coats, heads, pikes = Z(), Z(), Z()
    for i in range(6):
        for j in range(4):
            x, y = CX - 0.06 + i * 0.016 + (0.006 if j % 2 else 0), CY - 0.008 + j * 0.012
            coats = union(coats, ellp(x, y, 0.0045, 0.0055))
            heads = union(heads, ell(x, y - 0.007, 0.0028))
            pikes = union(pikes, line([(x + 0.004, y + 0.002), (x + 0.006, y - 0.026)], 0.0022))
    cv.over('#5a4a30', pikes * 0.9)
    S(cv, coats, '#2a3a8a', 0.002, 0.3, 0.3, 0.45, 0.003)
    S(cv, heads, SK['fair'], 0.002, 0.3, 0.1, 0.4, 0.003)
    S(cv, union(ellp(CX + 0.05, CY - 0.002, 0.005, 0.006), ell(CX + 0.05, CY - 0.0095, 0.003)), '#b82a22', 0.002, 0.3, 0.3, 0.45, 0.003)
    # a cart on the road from the gate
    a = math.radians(-90 + 20 * 7)
    x, y = P(0.6 * math.cos(a), 0.6 * math.sin(a))
    S(cv, rect(x - 0.014, y - 0.01, x + 0.014, y + 0.004), '#8a6a3a', 0.003, 0.3, 0.3, 0.45)
    S(cv, ellp(x + 0.03, y - 0.002, 0.012, 0.006), '#5a3a22', 0.003, 0.3, 0.3, 0.45)
    return fin(cv)


# ============================================================== ZF 9. THE THURSDAY DEBATES
@reg
def hz_zf_thursday_debates():
    cv = Canvas(8109)
    cv.fill(vgrad('#8a3622', '#4a1a10', 0.0, 0.7))
    cv.mul(np.clip((noise(cv.rng, 30, 2) - 0.5) * 2, 0, 1), 0.15)
    # three pointed arches open on the night
    for x in (0.18, 0.5, 0.82):
        op = spoly([(x - 0.1, 0.6), (x - 0.1, 0.3), (x - 0.075, 0.21), (x, 0.14), (x + 0.075, 0.21), (x + 0.1, 0.3), (x + 0.1, 0.6)], 3)
        cv.over(vgrad('#0a1030', '#1e2a5a', 0.14, 0.6), op)
        cv.add('#ffffff', op * ells([(x + 0.07 * (k % 3 - 1) + 0.013 * k, 0.2 + 0.05 * (k % 4), 0.0025, 0.0025) for k in range(9)], 1.0) * 0.8)
        fr = sub(spoly([(x - 0.12, 0.6), (x - 0.12, 0.29), (x - 0.09, 0.19), (x, 0.11), (x + 0.09, 0.19), (x + 0.12, 0.29), (x + 0.12, 0.6)], 3), op)
        S(cv, fr, '#b8543a', 0.008, 0.3, 0.3, 0.5)
    for x in (0.34, 0.66):
        S(cv, rect(x - 0.03, 0.08, x + 0.03, 0.62), hgrad('#c8603e', '#8a3a24', x - 0.03, x + 0.03), 0.01, 0.3, 0.35, 0.5)
        S(cv, poly([(x - 0.06, 0.1), (x + 0.06, 0.1), (x + 0.035, 0.14), (x - 0.035, 0.14)]), '#c8603e', 0.006, 0.3, 0.3, 0.5)
    S(cv, band(-0.1, 0.08), '#9a4228', 0.01, 0.3, 0.4, 0.5)
    cv.over('#e8b048', band(0.06, 0.07) * 0.6)
    # hanging lamps
    for (x, y) in ((0.12, 0.2), (0.34, 0.24), (0.5, 0.17), (0.66, 0.24), (0.88, 0.2)):
        cv.over('#2a1a10', line([(x, 0.07), (x, y)], 0.003) * 0.8)
        S(cv, union(ellp(x, y + 0.012, 0.022, 0.012) * band(y + 0.008, 2), ellp(x, y + 0.008, 0.022, 0.005)), '#e0a838', 0.004, 0.6, 0.1, 0.5)
        flamelet(cv, x, y + 0.006, 0.014, 0.7)
        lamp_glow(cv, x, y + 0.05, 0.3, '#ffb050', 0.3)
    # floor and carpet
    cv.over('#3a140c', band(0.62, 1.1))
    cp = poly([(XMIN - 0.1, 1.05), (XMAX + 0.1, 1.05), (0.88, 0.64), (0.12, 0.64)])
    cv.over('#7a1e22', cp)
    inn = poly([(0.0, 1.0), (1.0, 1.0), (0.8, 0.67), (0.2, 0.67)])
    cv.over('#1e3a6a', cp * (1 - inn))
    cv.over('#e8b048', edge_m(inn, 5) * 0.9)
    cv.over('#c89a3a', inn * np.clip(np.sin(XN * 70) * np.sin(YN * 55) - 0.55, 0, 1) * 0.6)
    # the emperor in white on his low platform
    S(cv, rect(0.38, 0.55, 0.62, 0.62), '#f2ece2', 0.008, 0.3, 0.35, 0.5)
    S(cv, ellp(0.5, 0.55, 0.1, 0.02), '#d8a040', 0.006, 0.3, 0.1, 0.5)
    sk = SK['tan']
    em = body(cv, (0.5, 0.415), (0.5, 0.52), 0.34, d=0, arms=([(0.45, 0.48), (0.46, 0.53)], [(0.555, 0.47), (0.575, 0.43)]),
              legs=(None, None), cloth='#f6f2ea', skin=sk, head=(0.5, 0.375), robe=[(0.42, 0.5), (0.58, 0.5), (0.61, 0.56), (0.39, 0.56)])
    hd(cv, 0.5, 0.375, 0.033, sk, d=0, expr='calm', hair='short', hairc='#1e140c', look=(0, 0.4))
    hat(cv, 0.5, 0.375, 0.033, 'turban', '#f4f0e6')
    gem_glints(cv, [(0.5, 0.35)], 0.004)
    lamp_glow(cv, 0.5, 0.45, 0.2, '#fff0c0', 0.25)
    # the scholars, arguing with raised hands
    m1 = person(cv, 0.13, 0.95, 0.6, d=1, cloth='#2a5a42', skin=SK['olive'], arms=([(-0.1, -0.5), (-0.08, -0.38)], [(0.13, -0.66), (0.19, -0.84)]),
                legs='stand', robe='long', shoe='#3a2a1a', expr='shout', hair='short', hairc='#2a2420', beard='full', beardc='#8a8278')
    hat(cv, m1['head'][0], m1['head'][1], m1['hr'], 'turban', '#f4f0e6', 1)
    br = person(cv, 0.31, 0.92, 0.5, d=1, cloth='#b4774a', skin='#b4774a', arms=([(0.08, -0.5), (0.18, -0.48)], [(0.15, -0.62), (0.2, -0.76)]),
                legs=None, robe=[(-0.13, -0.42), (0.13, -0.42), (0.3, -0.12), (0.26, 0.02), (-0.2, 0.02), (-0.16, -0.2)], robec='#f2ece0',
                hip=(0.31, 0.83), neck=(0.32, 0.6), expr='talk', hair='topknot', hairc='#1e140c')
    cv.over('#f4f0e6', br['mask'] * line([(0.285, 0.62), (0.345, 0.79)], 0.004) * 0.9)
    S(cv, poly([(0.27, 0.62), (0.31, 0.6), (0.29, 0.8), (0.25, 0.79)]), '#e8902a', 0.008, 0.3, 0.2, 0.5)
    jm = person(cv, 0.68, 0.95, 0.58, d=-1, cloth='#f4f2ec', skin=SK['fair'], arms=([(-0.06, -0.5), (0.04, -0.45)], [(0.08, -0.5), (0.03, -0.45)]),
                legs='stand', robe='long', shoe='#d8d0c0', expr='calm', hair='bald', hairc='#3a2a20', look=(1, 0))
    hx, hy = jm['head']
    hr = jm['hr']
    S(cv, rect(hx - 1.0 * hr, hy + 0.15 * hr, hx - 0.05 * hr, hy + 0.75 * hr), '#ffffff', 0.003, 0.2, 0.1, 0.45, 0.003)
    j2 = person(cv, 0.93, 0.93, 0.56, d=-1, cloth='#1a1a20', skin=SK['pale'], arms='fold', legs='stand', robe='long', shoe='#1a1410',
                expr='intent', hair='short', hairc='#4a3020', beard='full', beardc='#4a3020', hat='skull', hatc='#121216')
    j1 = person(cv, 0.81, 0.97, 0.6, d=-1, cloth='#1e1e26', skin=SK['pale'], arms=([(-0.1, -0.5), (-0.08, -0.38)], [(0.12, -0.66), (0.15, -0.86)]),
                legs='stand', robe='long', shoe='#1a1410', expr='talk', hair='short', hairc='#2a1a10', beard='full', beardc='#2a1a10',
                hat='skull', hatc='#121216')
    for b_ in (m1, br, jm, j1, j2):
        rim(cv, union(b_['mask'], b_['hm']), '#ffc870', -0.3, -1, 0.45, 0.006)
    return fin(cv)


# ============================================================== ZF 10. CALLING ALL STATIONS
@reg
def hz_zf_calling_all_stations():
    cv = Canvas(8110)
    cv.fill(vgrad('#8e989c', '#c4c8c4', 0.0, 0.6))
    cv.over('#e8ecea', np.clip((noise(cv.rng, 4, 3) - 0.45) * 2, 0, 1) * 0.5)
    cv.over(vgrad('#6a7674', '#3e4a4a', 0.58, 1.0), band(0.58, 1.1))
    cv.add('#c8d0cc', lines([((XMIN, y), (XMAX, y + 0.004)) for y in np.arange(0.6, 1.0, 0.03)], 0.003) * 0.25)
    # the listing liner in the fog, its boats going down
    piv = (0.66, 0.56)
    R_ = lambda m: rot(m, -11, piv[0], piv[1])
    hull = R_(poly([(0.36, 0.5), (0.99, 0.5), (0.96, 0.585), (0.42, 0.585)]))
    sup = R_(union(rect(0.46, 0.43, 0.9, 0.5), rect(0.52, 0.39, 0.82, 0.43)))
    fun = R_(union(rect(0.58, 0.28, 0.62, 0.39), rect(0.7, 0.28, 0.74, 0.39)))
    S(cv, R_(lines([((0.44, 0.5), (0.47, 0.2)), ((0.9, 0.5), (0.88, 0.22))], 0.004)), '#3a3a3a', 0.001, 0.2, 0, 0.3)
    S(cv, hull, '#16161a', 0.01, 0.4, 0.2, 0.5)
    cv.over('#a8302a', hull * R_(band(0.57, 0.6)) * 0.8)
    S(cv, sup, '#ece8e0', 0.006, 0.3, 0.15, 0.45)
    cv.mul(sup * R_(rects([(x, 0.445, x + 0.012, 0.46) for x in np.arange(0.48, 0.88, 0.025)])), 0.5)
    S(cv, fun, '#d8a050', 0.006, 0.3, 0.1, 0.45)
    cv.over('#1a1a1a', fun * R_(band(0.27, 0.3)))
    boats = Z()
    for (x, y) in ((0.5, 0.6), (0.62, 0.635), (0.76, 0.665)):
        cv.over('#4a4a48', lines([((x - 0.02, y - 0.09), (x - 0.02, y)), ((x + 0.03, y - 0.1), (x + 0.03, y))], 0.002) * 0.8)
        boats = union(boats, poly([(x - 0.04, y), (x + 0.05, y), (x + 0.035, y + 0.022), (x - 0.03, y + 0.022)]))
    S(cv, boats, '#f2f0ea', 0.005, 0.3, 0.2, 0.45)
    crowd(cv, [(0.48, 0.592), (0.505, 0.594), (0.6, 0.627), (0.63, 0.628), (0.75, 0.657), (0.78, 0.66)], 0.016, np.random.default_rng(10),
          ['#3a3a44', '#6a4a3a', '#8a2a2a'], ol=0.3, sh=0.0)
    cv.over('#c8ccc8', union(hull, sup, fun, boats) * 0.3)
    # the cabin wall, torn open to the fog
    hole = poly([(0.3, 0.05), (0.38, 0.1), (0.44, 0.04), (0.55, 0.08), (0.63, 0.03), (0.75, 0.07), (0.86, 0.02), (0.97, 0.06), (0.99, 0.2),
                 (0.95, 0.32), (1.0, 0.45), (0.96, 0.58), (0.99, 0.66), (0.88, 0.69), (0.78, 0.65), (0.66, 0.7), (0.55, 0.66), (0.44, 0.7),
                 (0.36, 0.62), (0.4, 0.5), (0.33, 0.4), (0.37, 0.28), (0.31, 0.18)], 1.0)
    wall = sub(rect(XMIN - 0.1, -0.1, XMAX + 0.1, 1.1), hole)
    cv.over(vgrad('#7a5434', '#4a301c', 0.0, 1.0), wall)
    cv.mul(wall * lines([((x, -0.1), (x, 1.1)) for x in np.arange(0.0, 1.1, 0.09)] + [((XMIN, 0.38), (XMAX, 0.38))], 0.005), 0.35)
    cv.over('#e8c890', edge_m(hole, 7) * 0.85)
    cv.mul(blur(sub(shift(hole, -0.012, -0.012), hole), 0.006) * wall, 0.4)
    # the lamp
    S(cv, union(rect(0.11, 0.26, 0.15, 0.29), ellp(0.13, 0.33, 0.035, 0.045)), '#c8a050', 0.006, 0.6, 0.3, 0.5)
    cv.add('#fff0c0', ellp(0.13, 0.33, 0.028, 0.038) * 0.8)
    lamp_glow(cv, 0.13, 0.36, 0.45, '#ffc070', 0.45)
    # the desk with the set: key, spark gap, tuning coil
    S(cv, rect(XMIN - 0.1, 0.72, XMAX + 0.1, 0.78), '#6a4428', 0.008, 0.3, 0.35, 0.5)
    cv.over(vgrad('#4a2e1a', '#2a1a0e', 0.78, 1.0), band(0.78, 1.1))
    S(cv, rect(0.8, 0.5, 0.96, 0.72), '#2a2420', 0.008, 0.3, 0.35, 0.5)
    S(cv, rect(0.83, 0.54, 0.93, 0.66), '#c8783a', 0.01, 0.4, 0.1, 0.5)
    cv.mul(rect(0.83, 0.54, 0.93, 0.66) * lines([((0.83, y), (0.93, y)) for y in np.arange(0.545, 0.66, 0.008)], 0.003), 0.35)
    S(cv, rects([(0.66, 0.6, 0.67, 0.72), (0.73, 0.6, 0.74, 0.72)]), '#1e1a18', 0.002, 0.3, 0.2, 0.5)
    S(cv, union(ell(0.682, 0.6, 0.012), ell(0.718, 0.6, 0.012)), '#e0b040', 0.005, 0.7, 0.1, 0.5)
    spk = line([(0.692, 0.598), (0.698, 0.604), (0.702, 0.594), (0.708, 0.602)], 0.004)
    cv.glow(spk, '#b8d8ff', 0.02, 1.0)
    cv.add('#ffffff', spk)
    S(cv, rect(0.47, 0.71, 0.6, 0.735), '#1e1a18', 0.004, 0.3, 0.3, 0.5)
    S(cv, line([(0.49, 0.705), (0.585, 0.695)], 0.007), '#d8a840', 0.002, 0.7, 0.2, 0.5)
    S(cv, ell(0.585, 0.69, 0.011, 0.008), '#1e1a18', 0.004, 0.5, 0.1, 0.5)
    # the young operator, headphones on, hand on the key
    sk = SK['fair']
    op_ = seated(cv, 0.27, 0.8, 0.66, d=1, lean=0.06, arms=([(0.12, -0.38), (0.24, -0.4)], [(0.17, -0.42), (0.33, -0.41)]),
                 cloth='#1e2a44', skin=sk, legc='#1e2a44', shoe='#141010', sleeve=0.85, expr='intent', hair='short', hairc='#4a2a14',
                 hat='police', hatc='#1e2a44', look=(1, 0.5))
    cv.over('#e0b040', op_['mask'] * ells([(0.3, y, 0.005, 0.005) for y in (0.6, 0.64, 0.68)]) * 0.9)
    hx, hy = op_['head']
    hr = op_['hr']
    S(cv, arc(hx, hy, hr * 1.12, hr * 1.12, 200, 340, hr * 0.15), '#2a2a2a', 0.002, 0.4, 0.1, 0.5)
    S(cv, ellp(hx - 0.32 * hr, hy + 0.1 * hr, hr * 0.26, hr * 0.36), '#2a2a2a', hr * 0.15, 0.4, 0.1, 0.5)
    rim(cv, union(op_['mask'], op_['hm']), '#ffc070', -1, -0.4, 0.5, 0.006)
    return fin(cv)


# ============================================================== ZF 11. THE RULE FROM THE ALPS
def rover(cv, x, base, s, d=1, col='#e8e4dc', lit=True):
    f = lambda u: x + d * u * s
    y = lambda v: base - v * s
    S(cv, union(rect(min(f(-0.5), f(0.35)), y(0.42), max(f(-0.5), f(0.35)), y(0.15)), rect(min(f(0.1), f(0.45)), y(0.62), max(f(0.1), f(0.45)), y(0.4))), col, s * 0.05, 0.3, 0.3, 0.5)
    cv.over('#3a4a5a', rect(min(f(0.2), f(0.42)), y(0.58), max(f(0.2), f(0.42)), y(0.45)) * 0.9)
    S(cv, line([(f(-0.3), y(0.42)), (f(-0.55), y(0.75)), (f(-0.8), y(0.3))], s * 0.06), '#d8a030', s * 0.02, 0.3, 0.2, 0.5)
    for u in (-0.35, 0.22):
        wheel(cv, f(u), y(0.13), s * 0.13, '#3a3a3a', 6, tyre='#1a1a1a', tw=s * 0.05, hub='#8a8a80', sh=0.2)
    if lit:
        cv.over('#fff4d0', blur(poly([(f(0.45), y(0.32)), (f(1.4), y(0.15)), (f(1.4), y(0.5))]), 0.02) * 0.18)
        cv.add('#fff6d8', ell(f(0.46), y(0.32), s * 0.04))


@reg
def hz_zf_alpine_rule():
    cv = Canvas(8111)
    cv.fill(vgrad('#020308', '#0c1020', 0.0, 0.42))
    K.stars(cv, 60, region=lambda x, y: y < 0.4)
    K.planet(cv, 0.3, 0.33, 0.035, 'earth', light=(-1, 0.1))
    cv.add('#fff6e0', rmask(0.0, 0.42, 0.5) ** 2 * 0.8)
    cv.over('#ffffff', ell(0.03, 0.42, 0.03, soft=2.0))
    gm = band(0.42, 1.1)
    cv.over(vgrad('#a8a8a4', '#6a6a68', 0.42, 0.62), gm)
    cv.mul(gm * np.clip((noise(cv.rng, 20, 2) - 0.45) * 2, 0, 1), 0.2)
    cr_ = ellp(0.76, 0.49, 0.32, 0.07)
    cv.over('#050506', cr_)
    cv.add('#d8d8d0', np.clip(sub(cr_, shift(cr_, 0.01, 0.006)), 0, 1) * hmask(0.6, 0.9) * 0.6)
    cv.mul(blur(poly([(0.14, 0.52), (0.6, 0.47), (0.62, 0.5), (0.2, 0.56)]), 0.01), 0.4)
    K.dome_hab(cv, 0.15, 0.53, 0.2)
    K.dome_hab(cv, 0.33, 0.51, 0.12)
    rover(cv, 0.52, 0.52, 0.11, d=1)
    rover(cv, 0.93, 0.53, 0.09, d=-1)
    # the common hall and its big window
    S(cv, rect(XMIN - 0.1, 0.57, XMAX + 0.1, 1.1), vgrad('#d8dce0', '#9aa0a8', 0.57, 1.0), 0.01, 0.3, 0.4, 0.5)
    cv.mul(rect(XMIN - 0.1, 0.57, XMAX + 0.1, 1.1) * lines([((x, 0.57), (x, 1.1)) for x in np.arange(0.0, 1.0, 0.11)], 0.003), 0.2)
    win = rrect(0.08, 0.61, 0.92, 0.95, 0.04)
    cv.over(vgrad('#f4cf98', '#b8865a', 0.61, 0.95), win)
    cv.add('#fff4d8', win * rmask(0.5, 0.64, 0.4) * 0.5)
    S(cv, rect(0.3, 0.63, 0.7, 0.645), '#f6f0e0', 0.004, 0.3, 0.2, 0.4)
    sk = [SK['fair'], SK['brown'], SK['olive']]
    for (x, c, e, hcol, k) in ((0.32, '#e07a2a', 'calm', '#2a1a10', 0), (0.5, '#3a6aa8', 'intent', '#1e140c', 1), (0.68, '#6a7a5a', 'happy', '#8a5a2a', 2)):
        seated(cv, x, 0.84, 0.36, d=1 if x < 0.5 else -1, lean=0.04, legs=False, arms=([(0.1, -0.44), (0.2, -0.42)], [(0.12, -0.45), (0.22, -0.43)]),
               cloth=c, skin=sk[k], expr=e, hair='short' if k != 2 else 'bun', hairc=hcol, look=(0.5, 0.8))
    S(cv, rect(0.12, 0.84, 0.88, 0.875), '#e8e4dc', 0.005, 0.3, 0.3, 0.5)
    S(cv, poly([(0.44, 0.82), (0.56, 0.82), (0.57, 0.845), (0.43, 0.845)]), '#fbf8f0', 0.003, 0.2, 0.2, 0.45)
    stroke_rows(cv, 0.45, 0.823, 0.55, 0.838, 2, '#5a5048', 0.0015, 0.7)
    S(cv, ell(0.24, 0.825, 0.03, 0.022) * band(-1, 0.842), '#f2f2ee', 0.008, 0.5, 0.2, 0.5)
    S(cv, ellp(0.245, 0.822, 0.018, 0.012), '#c89a30', 0.004, 0.7, 0, 0.4)
    for (x, c) in ((0.2, '#3a8a7a'), (0.8, '#a83a3a')):
        b_ = seated(cv, x, 0.93, 0.4, d=1, legs=False, arms=([(0.08, -0.44), (0.12, -0.38)], [(0.1, -0.44), (0.14, -0.38)]), cloth=c, skin=SK['fair'])
        back_head(cv, b_['head'][0], b_['head'][1], b_['hr'], SK['fair'], '#3a2414' if x < 0.5 else '#c8a060')
    S(cv, sub(rrect(0.06, 0.59, 0.94, 0.97, 0.05), win), '#6a7078', 0.01, 0.5, 0.3, 0.55)
    cv.add('#ffffff', win * lines([((0.2, 0.61), (0.08, 0.8)), ((0.26, 0.61), (0.12, 0.85))], 0.012) * 0.08)
    return fin(cv)


# ============================================================== ZF 12. BROKEN IN AN HOUR
@reg
def hz_zf_broken_in_an_hour():
    cv = Canvas(8112)
    cv.fill(vgrad('#1c222c', '#0c1016', 0.0, 1.0))
    cv.add('#c8dcff', rmask(0.38, 0.0, 0.7) ** 2 * 0.25)
    bd = rect(0.08, 0.08, 0.66, 0.46)
    S(cv, sub(rect(0.07, 0.07, 0.67, 0.47), bd), '#b8c0c8', 0.004, 0.6, 0.3, 0.5)
    cv.over(vgrad('#eef2f6', '#c8d0d8', 0.08, 0.46), bd)
    # an elliptic curve with its loop, an isogeny graph, arrows
    rts = sorted(r.real for r in np.roots([1, 0, -2, 0.5]))
    bx, by, sc = 0.25, 0.27, 0.065
    def pts(x0, x1, sgn):
        xs = np.linspace(x0, x1, 40)
        return [(bx + x * sc, by - sgn * math.sqrt(max(0.0, x ** 3 - 2 * x + 0.5)) * sc * 0.85) for x in xs]
    loop = pts(rts[0], rts[1], 1) + pts(rts[1], rts[0], -1)[1:]
    br = pts(2.15, rts[2], 1) + pts(rts[2], 2.15, -1)[1:]
    cm = union(line(loop + [loop[0]], 0.005), line(br, 0.005))
    cv.over('#2a5ac8', cm)
    cv.over('#5a6a7a', lines([((0.11, by), (0.43, by)), ((bx, 0.11), (bx, 0.43))], 0.003) * 0.7)
    nodes = [(0.5, 0.16), (0.58, 0.2), (0.62, 0.3), (0.54, 0.37), (0.47, 0.3), (0.55, 0.27)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (2, 5), (4, 5), (3, 5)]
    cv.over('#c83a3a', lines([(nodes[a], nodes[b]) for (a, b) in edges], 0.004))
    cv.over('#c83a3a', ells([(x, y, 0.011, 0.011) for (x, y) in nodes]))
    cv.over('#1e2228', union(line([(0.33, 0.22), (0.44, 0.24)], 0.004), poly([(0.44, 0.226), (0.465, 0.243), (0.44, 0.255)])))
    scribble(cv, 0.12, 0.38, 0.4, 0.44, 2, '#2a3038', 0.003, 0.7, np.random.default_rng(12))
    # the framed certificate
    S(cv, rect(0.74, 0.12, 0.92, 0.32), '#3a2a1a', 0.006, 0.4, 0.35, 0.5)
    cv.over('#f2ead2', rect(0.755, 0.135, 0.905, 0.305))
    stroke_rows(cv, 0.77, 0.15, 0.89, 0.25, 4, '#6a5a4a', 0.002, 0.8)
    S(cv, ell(0.85, 0.275, 0.016), '#c8a030', 0.005, 0.6, 0.1, 0.45)
    # the table, the laptop, the cups
    S(cv, poly([(XMIN - 0.1, 0.64), (XMAX + 0.1, 0.64), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)]), vgrad('#4a525c', '#22282e', 0.64, 1.0), 0.008, 0.3, 0.4, 0.5)
    S(cv, poly([(0.14, 0.72), (0.42, 0.7), (0.5, 0.8), (0.2, 0.83)]), '#8a929c', 0.006, 0.5, 0.35, 0.5)
    cv.mul(poly([(0.17, 0.735), (0.41, 0.716), (0.46, 0.775), (0.21, 0.795)]) * np.clip(np.sin(XN * 260) * np.sin(YN * 260) + 0.2, 0, 1), 0.25)
    scr = poly([(0.15, 0.47), (0.41, 0.46), (0.42, 0.7), (0.14, 0.72)])
    S(cv, scr, '#2a2e34', 0.006, 0.5, 0.3, 0.55)
    inn = poly([(0.165, 0.485), (0.395, 0.476), (0.405, 0.685), (0.155, 0.7)])
    cv.over('#0e1a18', inn)
    cv.over('#5aff8a', poly([(0.18, 0.54), (0.38, 0.533), (0.381, 0.553), (0.181, 0.56)]))
    cv.over('#2a8a4a', edge_m(poly([(0.178, 0.537), (0.383, 0.53), (0.384, 0.556), (0.179, 0.563)]), 3) * 0.8)
    stroke_rows(cv, 0.18, 0.585, 0.38, 0.6, 1, '#5aff8a', 0.003, 0.95, np.random.default_rng(7), caps=True)
    stroke_rows(cv, 0.18, 0.62, 0.33, 0.67, 3, '#3a8a5a', 0.0018, 0.7, np.random.default_rng(8))
    cv.glow(inn, '#9affc0', 0.06, 0.25)
    for (x, y) in ((0.55, 0.76), (0.62, 0.84)):
        S(cv, union(rect(x - 0.025, y - 0.05, x + 0.025, y), ellp(x, y, 0.025, 0.008)), '#f2f2f0', 0.008, 0.5, 0.35, 0.5)
        S(cv, ring(x + 0.03, y - 0.025, 0.012, 0.016, 0.005), '#f2f2f0', 0.002, 0.4, 0.1, 0.45)
        cv.over('#3a2414', ellp(x, y - 0.05, 0.021, 0.006))
    # the two mathematicians: one stares at the screen, one grins
    m2 = person(cv, 0.86, 0.98, 0.64, d=-1, cloth='#3a6a5a', skin=SK['olive'], arms='fold', legs=None, expr='grin', hair='short', hairc='#1e140c',
                beard='short', beardc='#1e140c', look=(1, 0.3))
    m1 = seated(cv, 0.66, 0.74, 0.62, d=-1, lean=0.08, legs=False, arms=([(0.1, -0.45), (0.18, -0.38)], [(0.14, -0.48), (0.2, -0.6)]),
                cloth='#7a3a5a', skin=SK['fair'], expr='awe', hair='tousled', hairc='#c89a5a', look=(1, 0.4))
    glasses(cv, m1['head'][0], m1['head'][1], m1['hr'], d=-1)
    for b_ in (m1, m2):
        rim(cv, union(b_['mask'], b_['hm']), '#b8ffd8', -1, 0.0, 0.35, 0.006)
    cv.add('#9ab8d8', rmask(0.35, 0.6, 0.6) ** 2 * 0.12)
    return fin(cv)


# ============================================================== ZF 13. NOT ONE PICTURE SHALL LEAVE
@reg
def hz_zf_not_one_picture():
    cv = Canvas(8113)
    cv.fill(vgrad('#262c36', '#101318', 0.0, 1.0))
    a = math.radians(-18)
    uu = (XN * math.cos(a) + YN * math.sin(a))
    cv.mul(np.clip(np.sin(uu * 70 + noise(cv.rng, 8, 2) * 6) * 0.5 + 0.5, 0, 1) * 0.25)
    cv.add('#7a8aa0', np.clip(np.sin(uu * 140) - 0.85, 0, 1) * 0.5)
    roof = poly([(XMIN - 0.1, -0.1), (XMAX + 0.1, -0.1), (XMAX + 0.1, 0.16), (0.85, 0.1), (0.7, 0.13), (0.55, 0.07), (0.4, 0.11), (0.25, 0.06), (0.1, 0.12), (XMIN - 0.1, 0.18)])
    cv.over('#07080a', roof)
    cab = [(0.04, 0.12), (0.22, 0.24), (0.55, 0.15), (0.86, 0.24), (1.0, 0.14)]
    for i in range(len(cab) - 1):
        cv.over('#05060a', line(sag(cab[i][0], cab[i][1], cab[i + 1][0], cab[i + 1][1], 0.03), 0.003) * 0.9)
    for (x, y) in ((0.22, 0.26), (0.55, 0.17), (0.86, 0.26)):
        cv.over('#05060a', line([(x, y - 0.02), (x, y)], 0.003))
        S(cv, ell(x, y + 0.012, 0.012, 0.014), '#fff4c8', 0.005, 0.8, 0, 0.4)
        lamp_glow(cv, x, y + 0.1, 0.42, '#ffcf80', 0.45)
    # the brick bungalow inside the cave
    wl = rect(0.08, 0.42, 0.46, 0.68)
    S(cv, wl, '#a8583a', 0.008, 0.25, 0.4, 0.55)
    bricks(cv, wl, bw=0.04, bh=0.016, mort='#5a2e1e', a=0.35, var=0.12)
    S(cv, poly([(0.05, 0.43), (0.27, 0.3), (0.49, 0.43)]), '#3a3a44', 0.008, 0.3, 0.3, 0.55)
    cv.mul(poly([(0.05, 0.43), (0.27, 0.3), (0.49, 0.43)]) * lines([((0.05, y), (0.49, y)) for y in np.arange(0.33, 0.43, 0.02)], 0.003), 0.3)
    for (x0, x1) in ((0.11, 0.18), (0.36, 0.43)):
        S(cv, rect(x0, 0.48, x1, 0.56), '#ffd890', 0.004, 0.3, 0, 0.5, depth=-1)
        cv.over('#e8e0d0', lines([(((x0 + x1) / 2, 0.48), ((x0 + x1) / 2, 0.56)), ((x0, 0.52), (x1, 0.52))], 0.004))
        cv.glow(rect(x0, 0.48, x1, 0.56), '#ffc870', 0.03, 0.4)
    door = rect(0.235, 0.5, 0.305, 0.68)
    cv.over('#ffd890', door)
    cv.glow(door, '#ffc870', 0.04, 0.4)
    # floor and the narrow track to the door
    fl = band(0.68, 1.1)
    cv.over(vgrad('#3a3e46', '#1c1e22', 0.68, 1.0), fl)
    cv.mul(fl * np.clip((noise(cv.rng, 30, 2) - 0.4) * 2, 0, 1), 0.3)
    sl = [((0.27 - 0.02 - (y - 0.68) * 0.35, y), (0.27 + 0.02 + (y - 0.68) * 0.75, y)) for y in [0.69 + 0.33 * (k / 8.0) ** 1.4 for k in range(9)]]
    S(cv, lines(sl, 0.008), '#4a3a2a', 0.002, 0.2, 0.2, 0.45)
    rails = union(line([(0.258, 0.68), (0.14, 1.05)], 0.007), line([(0.288, 0.68), (0.57, 1.05)], 0.007))
    S(cv, rails, '#9aa0a8', 0.002, 0.7, 0.3, 0.5)
    # the giant crate on its trolley and the two men moving it
    sk = SK['fair']
    w1 = person(cv, 0.17, 0.97, 0.58, d=1, cloth='#4a5a7a', skin=sk, arms=([(0.12, -0.55), (0.22, -0.6)], [(0.16, -0.5), (0.26, -0.55)]), legs='walk',
                legc='#4a5a7a', shoe='#1e1a16', lean=0.1, expr='strain', hair='short', hairc='#3a2414', hat='flatcap', hatc='#3a3a3e')
    S(cv, rect(0.3, 0.83, 0.6, 0.86), '#5a4a3a', 0.004, 0.3, 0.35, 0.5)
    for x in (0.34, 0.56):
        wheel(cv, x, 0.875, 0.022, '#3a3a3a', 6, hub='#8a8a80', sh=0.3)
    cr_ = rot(rect(0.31, 0.38, 0.59, 0.83), -2, 0.45, 0.83)
    S(cv, cr_, vgrad('#c8a06a', '#9a7444', 0.38, 0.83), 0.008, 0.3, 0.4, 0.55)
    cv.mul(cr_ * lines([((x, 0.35), (x - 0.01, 0.86)) for x in np.arange(0.35, 0.59, 0.045)], 0.003), 0.3)
    S(cv, rot(union(rect(0.31, 0.4, 0.59, 0.425), rect(0.31, 0.79, 0.59, 0.815), line([(0.33, 0.43), (0.57, 0.79)], 0.02)), -2, 0.45, 0.83), '#a87a48', 0.004, 0.3, 0.2, 0.5)
    cv.over('#2a2420', rot(union(poly([(0.44, 0.5), (0.47, 0.46), (0.5, 0.5)]), rect(0.462, 0.5, 0.478, 0.56)), -2, 0.45, 0.83) * 0.8)
    w2 = person(cv, 0.66, 0.97, 0.58, d=-1, cloth='#5a6a5a', skin=SK['olive'], arms=([(0.1, -0.6), (0.16, -0.72)], [(0.12, -0.55), (0.2, -0.62)]),
                legs='stand', legc='#5a6a5a', shoe='#1e1a16', expr='intent', hair='short', hairc='#1e140c', hat='flatcap', hatc='#2a2a30',
                look=(0.5, -0.6))
    for b_ in (w1, w2):
        rim(cv, union(b_['mask'], b_['hm']), '#ffcf80', -0.3, -1, 0.5, 0.006)
    # one old portrait, uncrated, leaning on the slate
    pm = rot(rect(0.74, 0.45, 0.94, 0.73), 4, 0.84, 0.73)
    cv.mul(blur(shift(pm, 0.015, 0.01), 0.012), 0.5)
    S(cv, pm, hgrad('#f6d878', '#a87a28', 0.74, 0.94), 0.02, 0.8, 0.3, 0.55)
    inn = rot(rect(0.765, 0.475, 0.915, 0.705), 4, 0.84, 0.73)
    cv.over(vgrad('#3a2a1c', '#1e140c', 0.47, 0.7), inn)
    fig = rot(union(ellp(0.84, 0.545, 0.022, 0.028), poly([(0.79, 0.705), (0.8, 0.6), (0.84, 0.58), (0.88, 0.6), (0.89, 0.705)])), 4, 0.84, 0.73)
    cv.over('#2a2420', fig * inn)
    cv.over('#d8b090', rot(ellp(0.84, 0.545, 0.02, 0.026), 4, 0.84, 0.73) * inn)
    cv.over('#f0ece0', rot(ellp(0.84, 0.59, 0.03, 0.01), 4, 0.84, 0.73) * inn * 0.9)
    cv.over('#7a1e1a', rot(rect(0.765, 0.475, 0.795, 0.6), 4, 0.84, 0.73) * inn * 0.7)
    cv.add('#ffe0a0', edge_m(pm, 7) * 0.35)
    return fin(cv)


# ============================================================== ZF 14. A COMET AT SHORT NOTICE
@reg
def hz_zf_short_notice():
    cv = Canvas(8114)
    K.space(cv, '#060a20', nstars=80)
    # the comet: dust tail sweeping away from the Sun (off to the right), ion tail, coma
    nx, ny = 0.7, 0.34
    tail = ribbon([(nx, ny), (0.55, 0.25), (0.38, 0.16), (0.2, 0.09), (0.0, 0.05)], 0.04, 0.3, 2.0)
    cv.add('#f6e8c8', blur(tail, 0.03) * 0.75)
    cv.add('#fffaf0', blur(ribbon([(nx, ny), (0.5, 0.23), (0.25, 0.11), (0.03, 0.03)], 0.012, 0.08, 2.0), 0.015) * 0.6)
    cv.add('#9ad0ff', blur(line([(nx, ny), (0.08, 0.25)], 0.014), 0.012) * 0.55)
    cv.add('#f0f8ff', rmask(nx, ny, 0.14) ** 2 * 0.95)
    cv.glow(ell(nx, ny, 0.045), '#e8f4ff', 0.07, 1.0)
    # the Earth below, night side to the left
    K.planet(cv, 0.2, 1.08, 0.58, 'earth', light=(0.75, -0.6))
    # satellites hiding in the night shadow
    for (x, y) in ((0.04, 0.62), (0.1, 0.56), (0.17, 0.53)):
        S(cv, rect(x - 0.012, y - 0.004, x + 0.012, y + 0.004), '#3a4a6a', 0.002, 0.3, 0.1, 0.45, 0.003)
        cv.add('#ff6040', ell(x, y, 0.003) * 0.9)
    # the ring of mirror satellites, beams converging on the nucleus
    mir = []
    for k, ang in enumerate(np.linspace(-78, -28, 6)):
        t = math.radians(ang)
        mir.append((0.2 + 0.68 * math.cos(t), 1.08 + 0.68 * math.sin(t)))
    bm = union(*[line([m_, (nx, ny)], 0.004) for m_ in mir])
    cv.add('#b07aff', blur(bm, 0.006) * 0.55)
    cv.add('#e8d0ff', bm * 0.45)
    for (x, y) in mir:
        S(cv, regpoly(x, y, 0.026, 6, 0.3), hgrad('#f0f4ff', '#8a9ab8', x - 0.026, x + 0.026), 0.006, 0.9, 0.1, 0.5)
        cv.over('#2a3040', lines([((x - 0.03, y + 0.01), (x + 0.03, y - 0.01))], 0.003) * 0.8)
    # jets of vapour where the beams strike
    jets = union(*[poly([(nx, ny), (nx + 0.045 * math.cos(math.radians(a - 12)), ny + 0.045 * math.sin(math.radians(a - 12))),
                         (nx + 0.05 * math.cos(math.radians(a + 12)), ny + 0.05 * math.sin(math.radians(a + 12)))]) for a in (70, 100, 125)])
    cv.add('#ffffff', blur(jets, 0.006) * 0.8)
    S(cv, ell(nx, ny, 0.012, 0.01), '#d8d0c8', 0.004, 0.6, 0, 0.4)
    cv.add('#ffffff', ell(nx, ny, 0.016, soft=2.0) * 0.6)
    # a watcher at the station window
    S(cv, union(ellp(0.86, 1.02, 0.14, 0.12), ellp(0.86, 0.85, 0.05, 0.058)), '#1a2030', 0.02, 0.3, 0.2, 0.5)
    S(cv, arc(0.86, 0.85, 0.058, 0.064, 200, 340, 0.01), '#2a3040', 0.003, 0.4, 0, 0.5)
    S(cv, ellp(0.808, 0.86, 0.012, 0.02), '#2a3040', 0.004, 0.4, 0, 0.5)
    rim(cv, union(ellp(0.86, 1.02, 0.14, 0.12), ellp(0.86, 0.85, 0.05, 0.058)), '#d8ccff', -0.6, -1, 0.95, 0.008)
    cv.over('#3a4a78', union(ellp(0.86, 1.02, 0.14, 0.12) * band(0.92, 1.1) * hmask(0.75, 0.8)) * 0.5)
    cv.over('#2a3040', sub(rect(XMIN - 0.1, 0.0, XMAX + 0.1, 1.1), rrect(0.07, 0.07, 0.93, 0.96, 0.08)) * 0.9)
    return fin(cv)


# ============================================================== ZF 15. IF THERE IS LIFE ON MARS
@reg
def hz_zf_life_on_mars():
    cv = Canvas(8115)
    cv.fill(vgrad('#6e5040', '#e6c494', 0.0, 0.5))
    cv.add('#9ac4e8', rmask(0.22, 0.5, 0.3) ** 2 * 0.7)
    cv.over('#eef6ff', ell(0.22, 0.49, 0.016, soft=1.5))
    gem_glints(cv, [(0.38, 0.12), (0.55, 0.08), (0.7, 0.15)], 0.007, '#ffffff')
    # layered polar ice: white and rust bands
    cl = poly([(XMIN - 0.1, 0.5), (0.2, 0.47), (0.45, 0.5), (0.7, 0.46), (XMAX + 0.1, 0.49), (XMAX + 0.1, 0.66), (XMIN - 0.1, 0.66)])
    cv.over('#efe2d8', cl)
    lay = np.clip(np.sin((YN + 0.01 * np.sin(XN * 30)) * 260) * 2 - 0.6, 0, 1)
    cv.over('#b8704a', cl * lay * 0.65)
    cv.mul(cl * vmask(0.46, 0.66), 0.15)
    gm = band(0.64, 1.1)
    cv.over(vgrad('#f2e6e0', '#d8b8a8', 0.64, 1.0), gm)
    cv.over('#c87a52', gm * np.clip((noise(cv.rng, 16, 2) - 0.55) * 3, 0, 1) * 0.6)
    # the drill rig on the ice
    S(cv, rect(0.06, 0.62, 0.36, 0.67), '#8a8a90', 0.006, 0.4, 0.35, 0.5)
    tr = union(line([(0.13, 0.62), (0.2, 0.12)], 0.007), line([(0.29, 0.62), (0.22, 0.12)], 0.007),
               lines([((0.13 + 0.07 * t, 0.62 - 0.5 * t), (0.29 - 0.07 * (t + 0.1), 0.62 - 0.5 * (t + 0.1))) for t in np.arange(0.0, 0.9, 0.1)], 0.004))
    S(cv, tr, '#d8d0c8', 0.003, 0.5, 0.3, 0.5)
    S(cv, rect(0.185, 0.1, 0.235, 0.13), '#e07a2a', 0.004, 0.4, 0.2, 0.5)
    S(cv, line([(0.21, 0.13), (0.21, 0.66)], 0.008), '#5a5a62', 0.003, 0.5, 0.1, 0.5)
    cv.add('#fff0c0', ell(0.21, 0.1, 0.008) * 0.9)
    cv.glow(ell(0.21, 0.1, 0.008), '#ffe0a0', 0.03, 0.6)
    # the laboratory module with its lit window
    S(cv, rects([(0.48, 0.74, 0.5, 0.86), (0.9, 0.74, 0.92, 0.86)]), '#7a7a80', 0.003, 0.3, 0.35, 0.5)
    md = rrect(0.4, 0.36, 0.99, 0.78, 0.08)
    S(cv, md, vgrad('#f4f2ee', '#b8b4ae', 0.36, 0.78), 0.03, 0.4, 0.4, 0.55)
    cv.over('#d86a2a', md * band(0.73, 0.75))
    win = rrect(0.47, 0.42, 0.93, 0.71, 0.04)
    cv.over(vgrad('#f6d8a8', '#c89060', 0.42, 0.71), win)
    scr = rect(0.72, 0.47, 0.9, 0.6)
    S(cv, scr, '#1a2a26', 0.005, 0.4, 0.2, 0.5)
    rng = np.random.default_rng(15)
    cells = [(0.74 + 0.15 * rng.random(), 0.49 + 0.09 * rng.random()) for _ in range(9)]
    cv.over('#7aff9a', union(*[ring(x, y, 0.009, 0.006, 0.0025) for (x, y) in cells]) * scr * 0.9)
    cv.over('#c8ffd0', ells([(x + 0.002, y, 0.0025, 0.0025) for (x, y) in cells]) * scr * 0.9)
    motion(cv, [[(x - 0.016, y), (x - 0.011, y)] for (x, y) in cells[:4]], '#7aff9a', 0.002, 0.7)
    sc = person(cv, 0.6, 0.86, 0.5, d=1, cloth='#3a5aa0', skin=SK['brown'], arms=([(0.06, -0.5), (0.1, -0.4)], [(0.14, -0.66), (0.17, -0.86)]),
                legs=None, expr='wonder', hair='short', hairc='#1a1410', look=(0.6, -1.0))
    vx, vy = sc['hands'][1]
    S(cv, rrect(vx - 0.012, vy - 0.1, vx + 0.012, vy - 0.005, 0.009), '#e8f6fa', 0.005, 0.8, 0.15, 0.5, 0.004)
    cv.over('#7ac8f0', rect(vx - 0.009, vy - 0.055, vx + 0.009, vy - 0.01) * 0.9)
    cv.glow(rect(vx - 0.012, vy - 0.1, vx + 0.012, vy - 0.005), '#c8f0ff', 0.02, 0.5)
    hand(cv, vx, vy, 0.016, SK['brown'])
    S(cv, sub(rrect(0.455, 0.405, 0.945, 0.725, 0.05), win), '#9a9aa0', 0.006, 0.5, 0.2, 0.5)
    cv.add('#ffffff', win * lines([((0.55, 0.42), (0.47, 0.6))], 0.01) * 0.1)
    return fin(cv)


# ============================================================== ZG 1. A GIRAFFE IN THE PROCESSION
def cells(rng, x0, y0, x1, y1, n, gap):
    """Reticulated patches (1 inside a patch, 0 on the pale net between)."""
    d1 = np.full(XN.shape, 9.0, np.float32)
    d2 = np.full(XN.shape, 9.0, np.float32)
    for _ in range(n):
        px, py = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        dd = np.sqrt((XN - px) ** 2 + (YN - py) ** 2)
        d2 = np.where(dd < d1, d1, np.minimum(d2, dd))
        d1 = np.minimum(d1, dd)
    return np.clip((d2 - d1 - gap) / 0.004, 0, 1)


def giraffe(cv, x, base, s, d=1, col='#e8c070', patch='#a0602a', rng=None):
    f = lambda u: x + d * u * s
    y = lambda v: base - v * s
    rng = rng or np.random.default_rng(1)
    far = union(sline([(f(0.24), y(0.72)), (f(0.27), y(0.38)), (f(0.29), y(0.02))], s * 0.05),
                sline([(f(-0.3), y(0.7)), (f(-0.33), y(0.36)), (f(-0.3), y(0.02))], s * 0.055))
    S(cv, far, darken(col, 0.25), s * 0.02, 0.2, 0.25, 0.5)
    S(cv, sline([(f(-0.42), y(0.82)), (f(-0.5), y(0.6)), (f(-0.5), y(0.4))], s * 0.02), col, 0.002, 0.2, 0.2, 0.5)
    S(cv, ellp(f(-0.5), y(0.38), s * 0.025, s * 0.05), '#2a1a10', 0.003, 0.2, 0.1, 0.5)
    near = union(sline([(f(0.32), y(0.72)), (f(0.35), y(0.38)), (f(0.36), y(0.02))], s * 0.055),
                 sline([(f(-0.22), y(0.7)), (f(-0.25), y(0.36)), (f(-0.21), y(0.02))], s * 0.06))
    bod = spoly([(f(-0.43), y(0.86)), (f(-0.15), y(0.93)), (f(0.15), y(1.02)), (f(0.36), y(1.0)), (f(0.43), y(0.8)), (f(0.27), y(0.62)),
                 (f(-0.2), y(0.62)), (f(-0.44), y(0.7))], 5)
    neck = spoly([(f(0.1), y(0.97)), (f(0.47), y(1.8)), (f(0.58), y(1.74)), (f(0.43), y(0.8))], 4)
    head = union(ellp(f(0.62), y(1.77), s * 0.13, s * 0.055, 22 * d), ellp(f(0.72), y(1.71), s * 0.055, s * 0.045))
    m = union(near, bod, neck, head)
    S(cv, m, col, s * 0.06, 0.25, 0.3, 0.55)
    bb = (min(f(-0.45), f(0.75)), y(1.9), max(f(-0.45), f(0.75)), y(0.6))
    cv.over(patch, union(bod, neck) * cells(rng, bb[0], bb[1], bb[2], bb[3], 70, s * 0.018) * 0.92)
    cv.over(patch, near * band(y(0.72), y(0.5)) * cells(rng, bb[0], y(0.75), bb[2], y(0.45), 20, s * 0.015) * 0.6)
    cv.over('#f6ecd8', union(near, far) * band(y(0.12), y(0.0)) * 0.9)
    S(cv, sline([(f(0.12), y(1.0)), (f(0.3), y(1.35)), (f(0.47), y(1.78))], s * 0.035), '#6a3a1a', 0.003, 0.3, 0, 0.5)
    S(cv, union(line([(f(0.55), y(1.82)), (f(0.53), y(1.95))], s * 0.022), line([(f(0.6), y(1.83)), (f(0.6), y(1.96))], s * 0.022)), '#c89850', 0.002, 0.3, 0, 0.5)
    S(cv, union(ell(f(0.53), y(1.96), s * 0.02), ell(f(0.6), y(1.97), s * 0.02)), '#2a1a10', 0.003, 0.3, 0, 0.5)
    S(cv, ellp(f(0.5), y(1.8), s * 0.06, s * 0.022, -20 * d), col, 0.003, 0.2, 0, 0.5)
    cv.over(INK, ell(f(0.6), y(1.79), s * 0.018))
    cv.over('#5a3a2a', ell(f(0.75), y(1.72), s * 0.012) * 0.8)
    return dict(mask=m, halter=(f(0.6), y(1.72)), neck=(f(0.4), y(1.4)))


def elephant(cv, x, base, s, d=1, col='#8e8c90'):
    f = lambda u: x + d * u * s
    y = lambda v: base - v * s
    S(cv, union(rect(min(f(-0.08), f(0.06)), y(0.55), max(f(-0.08), f(0.06)), y(0.0)), rect(min(f(-0.62), f(-0.48)), y(0.55), max(f(-0.62), f(-0.48)), y(0.0))),
      darken(col, 0.25), s * 0.03, 0.2, 0.25, 0.5)
    bd = ellp(f(-0.3), y(0.78), s * 0.48, s * 0.33)
    hdm = ellp(f(0.28), y(0.86), s * 0.22, s * 0.25)
    tr = sline([(f(0.4), y(0.78)), (f(0.5), y(0.5)), (f(0.5), y(0.22)), (f(0.58), y(0.12))], s * 0.09)
    legs = union(rect(min(f(0.04), f(0.2)), y(0.6), max(f(0.04), f(0.2)), y(0.0)), rect(min(f(-0.52), f(-0.36)), y(0.6), max(f(-0.52), f(-0.36)), y(0.0)))
    m = union(bd, hdm, tr, legs)
    S(cv, m, col, s * 0.08, 0.2, 0.3, 0.55)
    cv.mul(m * lines([((f(0.44), y(0.6 - 0.07 * k)), (f(0.56), y(0.6 - 0.07 * k))) for k in range(5)], 0.003), 0.3)
    ear = spoly([(f(0.16), y(1.02)), (f(0.0), y(1.0)), (f(-0.04), y(0.78)), (f(0.06), y(0.62)), (f(0.18), y(0.72))], 4)
    S(cv, ear, darken(col, 0.08), s * 0.04, 0.2, 0.2, 0.5)
    S(cv, sline([(f(0.36), y(0.66)), (f(0.5), y(0.6)), (f(0.6), y(0.68))], s * 0.04), '#f2ead8', s * 0.012, 0.5, 0.1, 0.5)
    cv.over(INK, ell(f(0.31), y(0.9), s * 0.022))
    cap_ = spoly([(f(-0.62), y(1.02)), (f(-0.05), y(1.1)), (f(0.0), y(0.82)), (f(-0.6), y(0.74))], 4)
    S(cv, cap_, '#b8282a', s * 0.03, 0.3, 0.2, 0.5)
    cv.over('#f0c040', edge_m(cap_, 6) * 0.9)
    return m


@reg
def hz_zg_giraffe_parade():
    cv = Canvas(8201)
    cv.fill(vgrad('#2f7ad0', '#cde6f8', 0.0, 0.3))
    for (x0, x1, top) in ((XMIN - 0.1, 0.18, 0.17), (0.24, 0.5, 0.14), (0.58, 0.78, 0.19), (0.82, XMAX + 0.1, 0.15)):
        S(cv, rect(x0, top, x1, 0.32), '#f4f0e6', 0.006, 0.25, 0.3, 0.45)
        cv.mul(rect(x0, top, x1, 0.32) * rects([(x, top + 0.03, x + 0.012, top + 0.06) for x in np.arange(x0 + 0.02, x1 - 0.02, 0.04)]), 0.4)
    palms(cv, [(0.2, 0.3, 0.16, 0.01), (0.54, 0.3, 0.19, -0.02), (0.8, 0.31, 0.15, 0.02)], '#7a5a3a', '#3a8a3a')
    # the stone tiers full of people
    for (y0, y1) in ((0.3, 0.38), (0.38, 0.45), (0.45, 0.52)):
        S(cv, band(y0, y1), vgrad('#e8dcc0', '#c8b898', y0, y1), 0.004, 0.2, 0.3, 0.45)
    rng = np.random.default_rng(21)
    for (yy, ss) in ((0.315, 0.03), (0.39, 0.034), (0.462, 0.038)):
        crowd(cv, [(x + 0.01 * rng.random(), yy) for x in np.arange(XMIN + 0.02, XMAX, ss * 1.05)], ss, rng,
              ['#d84a3a', '#3a8ad8', '#f0c040', '#f4f0e6', '#4aa85a', '#c860a0'], ol=0.35, sh=0.1)
    cv.over(vgrad('#ecd09c', '#c8a466', 0.52, 1.0), band(0.52, 1.1))
    cv.mul(band(0.52, 0.56), 0.15)
    # far back in the procession: a rhinoceros
    S(cv, union(ellp(0.66, 0.6, 0.05, 0.026), ellp(0.715, 0.605, 0.022, 0.016), rects([(0.625, 0.6, 0.637, 0.64), (0.68, 0.6, 0.692, 0.64)])), '#8a8478', 0.006, 0.2, 0.25, 0.5)
    S(cv, poly([(0.73, 0.6), (0.745, 0.575), (0.738, 0.604)]), '#e8e0d0', 0.002, 0.3, 0.1, 0.45)
    # the elephant pulling the chariot (left)
    elephant(cv, 0.08, 0.93, 0.36, d=1)
    S(cv, lines([((XMIN, 0.7), (-0.05, 0.69)), ((XMIN, 0.74), (-0.05, 0.73))], 0.006), '#5a3a20', 0.002, 0.3, 0.2, 0.5)
    person(cv, 0.0, 0.58, 0.26, d=1, cloth='#f4f0e6', skin=SK['brown'], arms=([(0.08, -0.5), (0.16, -0.48)], [(0.1, -0.5), (0.2, -0.5)]), legs=None,
           expr='happy', hair='short', hairc='#1a1410')
    # the white bear on its cage cart (right)
    S(cv, rect(0.68, 0.71, 1.02, 0.76), '#8a5a30', 0.006, 0.3, 0.35, 0.5)
    S(cv, rect(0.69, 0.47, 1.01, 0.5), '#7a4a26', 0.006, 0.3, 0.3, 0.5)
    S(cv, union(ellp(0.86, 0.645, 0.09, 0.055), ell(0.78, 0.62, 0.04, 0.036), ell(0.765, 0.588, 0.012), ell(0.795, 0.588, 0.012),
                rects([(0.8, 0.66, 0.825, 0.71), (0.9, 0.66, 0.925, 0.71)])), '#f6f4ee', 0.02, 0.3, 0.3, 0.5)
    cv.over(INK, union(ell(0.752, 0.628, 0.008), ell(0.772, 0.612, 0.005)))
    S(cv, rects([(x - 0.006, 0.5, x + 0.006, 0.71) for x in np.arange(0.7, 1.02, 0.045)]), '#6a4422', 0.003, 0.3, 0.2, 0.5)
    for x in (0.74, 0.95):
        wheel(cv, x, 0.79, 0.05, '#6a4422', 8, sh=0.3)
    # the giraffe, led on ropes
    gf = giraffe(cv, 0.43, 0.92, 0.38, d=1, rng=np.random.default_rng(5))
    hx_, hy_ = gf['halter']
    sk = SK['tan']
    a1 = person(cv, 0.27, 0.95, 0.44, d=1, cloth='#d84a3a', skin=sk, arms=([(0.08, -0.55), (0.14, -0.66)], [(0.14, -0.6), (0.22, -0.72)]),
                legs='walk', robe='tunic', legc=sk, shoe='#6a4a2a', expr='strain', hair='short', hairc='#1a1410', look=(0.5, -1))
    a2 = person(cv, 0.68, 0.96, 0.44, d=-1, cloth='#3a7ad0', skin=SK['brown'], arms=([(0.08, -0.6), (0.12, -0.74)], [(0.12, -0.62), (0.17, -0.78)]),
                legs='stand', robe='tunic', legc=SK['brown'], shoe='#6a4a2a', expr='happy', hair='short', hairc='#1a1410', look=(0.5, -1))
    rope = union(line([a1['hands'][1], ((a1['hands'][1][0] + hx_) / 2 - 0.02, (a1['hands'][1][1] + hy_) / 2 + 0.03), (hx_, hy_)], 0.004),
                 line([a2['hands'][1], ((a2['hands'][1][0] + hx_) / 2 + 0.02, (a2['hands'][1][1] + hy_) / 2 + 0.03), (hx_, hy_)], 0.004))
    S(cv, rope, '#c8a060', 0.001, 0.3, 0.15, 0.45, 0.003)
    S(cv, ring(hx_ + 0.005, hy_ - 0.008, 0.026, 0.02, 0.006), '#c8302a', 0.002, 0.4, 0, 0.5)
    return fin(cv)


# ============================================================== ZG 2. THE PRINCE WHO PLANTED HIS OWN TREES
@reg
def hz_zg_prince_planted():
    cv = Canvas(8202)
    cv.fill(vgrad('#3484d8', '#d0e8f6', 0.0, 0.36))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.6) * 2.6, 0, 1) * 0.5 * vmask(0.36, 0.0))
    wl = rect(XMIN - 0.1, 0.22, XMAX + 0.1, 0.38)
    S(cv, union(wl, *[poly([(x - 0.02, 0.222), (x, 0.2), (x + 0.02, 0.222)]) for x in np.arange(XMIN, XMAX + 0.05, 0.05)]),
      vgrad('#d8b07a', '#b48a58', 0.2, 0.38), 0.006, 0.2, 0.3, 0.5)
    bricks(cv, wl, bw=0.05, bh=0.02, mort='#7a5432', a=0.3, var=0.1)
    cv.over(vgrad('#86c058', '#4e8a34', 0.37, 1.0), band(0.37, 1.1))
    VP = (0.5, 0.36)
    # the water channel down the middle
    ch = poly([(0.49, 0.37), (0.51, 0.37), (0.62, 1.05), (0.5, 1.05)])
    cv.over('#5ab0e0', ch)
    cv.add('#ffffff', ch * np.clip(np.sin(YN * 90) - 0.6, 0, 1) * 0.5)
    S(cv, union(line([(0.488, 0.37), (0.49, 1.05)], 0.008), line([(0.512, 0.37), (0.63, 1.05)], 0.008)), '#e8dcc4', 0.002, 0.3, 0.15, 0.4)
    # rows of trees and roses converging on the far gate
    trees, cyp, roses = [], [], []
    for xe in (-0.55, -0.05, 1.05, 1.55):
        for k in range(7):
            t = 0.12 + (k / 6.0) ** 1.6 * 0.85
            x, y = VP[0] + (xe - VP[0]) * t, VP[1] + (1.02 - VP[1]) * t
            (cyp if k % 2 else trees).append((x, y, 0.05 + 0.3 * t))
            if k < 6:
                t2 = t + 0.05
                roses.append((VP[0] + (xe - VP[0]) * t2 * 0.97, VP[1] + (1.02 - VP[1]) * t2, 0.015 + 0.06 * t2))
    for (x, y, s) in sorted(trees + cyp + roses, key=lambda q: q[1]):
        if (x, y, s) in cyp:
            S(cv, rect(x - s * 0.04, y - s * 0.15, x + s * 0.04, y), '#6a4a2a', 0.003, 0.2, 0.2, 0.45)
            S(cv, spoly([(x, y - s * 1.1), (x + s * 0.13, y - s * 0.5), (x + s * 0.1, y - s * 0.12), (x - s * 0.1, y - s * 0.12), (x - s * 0.13, y - s * 0.5)], 4),
              '#2e6a3a', s * 0.06, 0.2, 0.25, 0.5)
        elif (x, y, s) in trees:
            S(cv, rect(x - s * 0.04, y - s * 0.3, x + s * 0.04, y), '#7a5432', 0.003, 0.2, 0.2, 0.45)
            cm = union(ell(x, y - s * 0.52, s * 0.26), ell(x - s * 0.16, y - s * 0.4, s * 0.18), ell(x + s * 0.16, y - s * 0.4, s * 0.18))
            S(cv, cm, '#5a9a3a', s * 0.1, 0.2, 0.25, 0.5)
            cv.over('#f6d0e0', cm * ells([(x + s * 0.2 * math.cos(a), y - s * 0.45 + s * 0.18 * math.sin(a), s * 0.025, s * 0.025) for a in range(0, 12, 2)]) * 0.9)
        else:
            bm = ell(x, y - s * 0.4, s * 0.55, s * 0.4)
            S(cv, bm, '#3e7a30', s * 0.15, 0.2, 0.2, 0.45)
            cv.over('#d82a3a', bm * ells([(x + s * 0.35 * math.cos(a), y - s * 0.42 + s * 0.22 * math.sin(a), s * 0.1, s * 0.1) for a in (0.3, 1.9, 3.4, 4.8)]))
    # the sapling and the soil
    S(cv, ellp(0.47, 0.91, 0.08, 0.022), '#5a3a20', 0.006, 0.2, 0.3, 0.5)
    S(cv, sline([(0.47, 0.91), (0.475, 0.75), (0.468, 0.56)], 0.008), '#6a4a2a', 0.002, 0.3, 0.2, 0.45)
    S(cv, union(*[ellp(0.47 + 0.03 * sx, 0.58 + 0.04 * k, 0.024, 0.01, 25 * sx) for k in range(4) for sx in (-1, 1)], ell(0.468, 0.55, 0.02, 0.015)),
      '#5ab03a', 0.004, 0.3, 0.15, 0.45)
    S(cv, union(line([(0.6, 0.94), (0.66, 0.78)], 0.007), poly([(0.58, 0.93), (0.62, 0.94), (0.61, 0.98), (0.575, 0.97)])), '#8a6a3a', 0.003, 0.4, 0.3, 0.5)
    # the general in his plain red cloak, astonished
    gn = person(cv, 0.78, 0.94, 0.68, d=-1, cloth='#a8281e', skin=SK['tan'], arms=([(-0.1, -0.5), (-0.09, -0.38)], [(0.12, -0.6), (0.16, -0.76)]),
                legs='stand', robe='long', shoe='#4a3020', expr='gasp', hair='long', hairc='#6a5a4a', beard='full', beardc='#7a6a5a', look=(1, 0.6))
    # the prince on his knees, planting, in embroidered robes and gold
    sk = SK['olive']
    pr = kneel(cv, 0.31, 0.93, 0.6, d=1, bow=0.12, arms=([(0.14, -0.4), (0.25, -0.26)], [(0.18, -0.42), (0.26, -0.18)]), cloth='#2a3a8a', skin=sk,
               legc='#2a3a8a', shoe='#8a5a2a', robe=[(-0.13, -0.42), (0.11, -0.42), (0.16, -0.18), (-0.2, -0.08)], expr='happy', hair='short',
               hairc='#1e140c', beard='short', beardc='#1e140c', look=(0.6, 0.8))
    rm = pr['mask']
    cv.over('#f0c040', rm * np.clip(np.sin(XN * 160) * np.sin(YN * 160) - 0.5, 0, 1) * 0.9)
    hx, hy = pr['head']
    hr = pr['hr']
    S(cv, union(rect(hx - 0.85 * hr, hy - 1.75 * hr, hx + 0.85 * hr, hy - 0.55 * hr), ellp(hx, hy - 1.75 * hr, 0.85 * hr, 0.25 * hr)), '#e8b830', hr * 0.2, 0.6, 0.1, 0.5)
    cv.over('#b8282a', band(hy - 1.25 * hr, hy - 1.05 * hr) * hmask(hx - 0.86 * hr, hx - 0.85 * hr) * (1 - hmask(hx + 0.85 * hr, hx + 0.86 * hr)))
    nx_, ny_ = (hx - 0.1 * hr, hy + 1.45 * hr)
    S(cv, arc(nx_, ny_, hr * 0.9, hr * 0.6, 20, 160, hr * 0.18), '#f4c838', 0.002, 0.8, 0, 0.45)
    S(cv, arc(nx_, ny_ + 0.2 * hr, hr * 1.05, hr * 0.75, 20, 160, hr * 0.14), '#f4c838', 0.002, 0.8, 0, 0.45)
    for hp in pr['hands']:
        if hp:
            S(cv, ring(hp[0] - 0.012, hp[1], 0.008, 0.014, 0.005), '#f4c838', 0.002, 0.8, 0, 0.45)
    gem_glints(cv, [(hx + 0.4 * hr, hy - 1.4 * hr), (nx_ + 0.5 * hr, ny_ + 0.5 * hr), (0.39, 0.8)], 0.006)
    return fin(cv)


# ============================================================== ZG 3. THE POET WHO REMEMBERED EVERY SEAT
@reg
def hz_zg_fallen_hall():
    cv = Canvas(8203)
    cv.fill(vgrad('#0e1840', '#4a5a8a', 0.0, 0.55))
    K.stars(cv, 20, region=lambda x, y: y < 0.25)
    # what stands of the hall: back wall, columns, fallen beams
    S(cv, poly([(0.3, 0.62), (0.3, 0.3), (0.42, 0.27), (0.48, 0.34), (0.58, 0.29), (0.7, 0.36), (0.78, 0.32), (0.9, 0.38), (0.9, 0.62)]),
      vgrad('#d8b888', '#a88a60', 0.27, 0.62), 0.008, 0.2, 0.3, 0.5)
    for (x, top) in ((0.26, 0.2), (0.48, 0.42), (0.86, 0.26)):
        S(cv, rect(x - 0.025, top, x + 0.025, 0.66), hgrad('#f2e6d0', '#b8a888', x - 0.025, x + 0.03), 0.01, 0.3, 0.35, 0.5)
        cv.mul(rect(x - 0.025, top, x + 0.025, 0.66) * lines([((x - 0.012, top), (x - 0.012, 0.66)), ((x + 0.008, top), (x + 0.008, 0.66))], 0.003), 0.15)
    S(cv, poly([(0.45, 0.42), (0.47, 0.41), (0.5, 0.43), (0.51, 0.42), (0.51, 0.44), (0.45, 0.44)]), '#d8ccb4', 0.003, 0.2, 0.1, 0.45)
    cv.over(vgrad('#8a6a4a', '#5a4430', 0.62, 1.0), band(0.62, 1.1))
    S(cv, union(line([(0.22, 0.22), (0.62, 0.6)], 0.022), line([(0.68, 0.32), (0.52, 0.64)], 0.02), line([(0.9, 0.42), (0.7, 0.62)], 0.018)), '#5a3a22', 0.006, 0.25, 0.4, 0.55)
    tl = Z()
    rng = np.random.default_rng(23)
    for _ in range(26):
        x, y = 0.38 + 0.52 * rng.random(), 0.6 + 0.08 * rng.random()
        tl = union(tl, rot(rect(x - 0.016, y - 0.008, x + 0.016, y + 0.008), rng.random() * 60 - 30, x, y))
    S(cv, tl, '#b8583a', 0.004, 0.3, 0.3, 0.5)
    S(cv, rot(union(rect(0.56, 0.6, 0.72, 0.62), rect(0.57, 0.62, 0.58, 0.66), rect(0.7, 0.62, 0.71, 0.66)), 14, 0.64, 0.62), '#7a5232', 0.004, 0.3, 0.3, 0.5)
    # dust rising
    dn = np.clip((noise(cv.rng, 6, 3) - 0.35) * 1.6, 0, 1) * blur(poly([(0.3, 0.68), (0.95, 0.68), (0.9, 0.2), (0.35, 0.25)]), 0.06)
    cv.over('#e0c090', dn * 0.55)
    # a torch on its post
    S(cv, line([(0.95, 0.4), (0.95, 0.7)], 0.008), '#5a3a20', 0.002, 0.3, 0.3, 0.5)
    K.flame(cv, 0.95, 0.4, 0.06)
    lamp_glow(cv, 0.95, 0.4, 0.5, '#ffb050', 0.35)
    # the mourners, veiled
    for (x, b, s, c) in ((0.86, 0.96, 0.56, '#3a3a4a'), (0.73, 0.95, 0.58, '#4a3a3a')):
        mb = person(cv, x, b, s, d=-1, cloth=c, skin=SK['fair'], arms=([(-0.06, -0.5), (0.04, -0.45)], [(0.06, -0.55), (0.06, -0.72)]),
                    legs='stand', robe='long', shoe='#2a2018', expr='sad', hair='long', hairc=darken(c, 0.1), look=(0.6, 0.8))
        rim(cv, union(mb['mask'], mb['hm']), '#ffc070', 1, -0.4, 0.4, 0.006)
    # the scribe writing the names
    sc = seated(cv, 0.46, 0.84, 0.48, d=-1, lean=0.06, arms=([(0.1, -0.44), (0.16, -0.4)], [(0.12, -0.46), (0.2, -0.47)]), cloth='#c8a050',
                skin=SK['olive'], legc=SK['olive'], shoe='#6a4a2a', expr='intent', hair='short', hairc='#2a1a10', look=(1, 1))
    S(cv, rect(0.36, 0.84, 0.54, 0.95), '#a8987a', 0.01, 0.2, 0.3, 0.5)
    tb = rot(rect(0.34, 0.6, 0.4, 0.64), 15, 0.37, 0.62)
    S(cv, tb, '#8a5a2a', 0.004, 0.3, 0.2, 0.5)
    cv.over('#3a2a1a', rot(rect(0.345, 0.605, 0.395, 0.635), 15, 0.37, 0.62))
    hand(cv, 0.4, 0.61, 0.013, SK['olive'])
    # the old poet pointing to where each guest lay
    po = person(cv, 0.2, 0.95, 0.66, d=1, cloth='#e8e4dc', skin=SK['fair'], arms=([(-0.08, -0.5), (-0.06, -0.38)], [(0.18, -0.68), (0.34, -0.74)]),
                legs='stand', robe='long', robec='#5a6a9a', shoe='#6a4a2a', expr='calm', hair='bald', hairc='#f0eee8', beard='long',
                beardc='#f4f2ec', look=(1, 0.2))
    fx, fy = po['hands'][1]
    S(cv, line([(fx, fy), (fx + 0.03, fy - 0.006)], 0.006), SK['fair'], 0.002, 0.3, 0, 0.45, 0.003)
    for b_ in (po, sc):
        rim(cv, union(b_['mask'], b_['hm']), '#ffd090', 1, -0.3, 0.4, 0.006)
    return fin(cv)


# ============================================================== ZG 4. THE CROWN PRINCE MEASURES THE RAIN
@reg
def hz_zg_rain_vessel():
    cv = Canvas(8204)
    cv.fill(vgrad('#7a8694', '#c4ccd2', 0.0, 0.3))
    # the palace hall: tiled roof with upturned eaves, painted eaves, red pillars
    rf = poly(cr([(XMIN - 0.1, 0.25), (0.0, 0.2), (0.15, 0.07), (0.85, 0.07), (1.0, 0.2), (XMAX + 0.1, 0.25), (XMAX + 0.1, 0.27), (XMIN - 0.1, 0.27)], 4, True))
    S(cv, rf, vgrad('#5a626c', '#2e343c', 0.05, 0.27), 0.01, 0.3, 0.3, 0.55)
    cv.mul(rf * lines([((x, 0.05), (x * 1.1 - 0.05, 0.27)) for x in np.arange(-0.2, 1.3, 0.025)], 0.004), 0.3)
    cv.over('#3a8a6a', band(0.27, 0.3))
    cv.over('#c8402a', band(0.27, 0.3) * np.clip(np.sin(XN * 120), 0, 1) * 0.7)
    cv.over('#f0e8d8', band(0.283, 0.288) * 0.8)
    cv.over(vgrad('#e8dcc4', '#c8b898', 0.3, 0.46), band(0.3, 0.46))
    cv.mul(band(0.3, 0.46) * lines([((x, 0.3), (x, 0.46)) for x in np.arange(-0.2, 1.3, 0.03)] + [((XMIN, y), (XMAX, y)) for y in np.arange(0.31, 0.46, 0.03)], 0.003), 0.3)
    for x in np.arange(XMIN + 0.05, XMAX, 0.2):
        S(cv, rect(x - 0.018, 0.29, x + 0.018, 0.47), hgrad('#d84a34', '#8a2418', x - 0.018, x + 0.02), 0.006, 0.3, 0.3, 0.5)
    S(cv, band(0.46, 0.52), vgrad('#b8bcc0', '#8a9094', 0.46, 0.52), 0.006, 0.2, 0.35, 0.5)
    # the wet stone courtyard with ripples
    pv = band(0.52, 1.1)
    cv.over(vgrad('#9ca2a8', '#62686e', 0.52, 1.0), pv)
    cv.mul(pv * lines([((XMIN, y), (XMAX, y)) for y in (0.58, 0.66, 0.77, 0.9)] + [((0.5 + k * 0.08, 0.52), (0.5 + k * 0.25, 1.05)) for k in range(-6, 7)], 0.003), 0.18)
    for x in np.arange(XMIN + 0.05, XMAX, 0.2):
        cv.over('#b8503a', pv * rect(x - 0.012, 0.53, x + 0.012, 0.7) * vmask(0.7, 0.53) * 0.25)
    rng = np.random.default_rng(24)
    cv.add('#e8eef4', union(*[ring(0.05 + 0.9 * rng.random(), 0.6 + 0.38 * rng.random(), 0.02, 0.006, 0.0025) for _ in range(12)]) * 0.5)
    # the scribe with brush and paper
    sb = person(cv, 0.8, 0.95, 0.6, d=-1, cloth='#3a6a7a', skin=SK['fair'], arms=([(0.06, -0.5), (0.14, -0.52)], [(0.12, -0.55), (0.2, -0.58)]),
                legs='stand', robe='long', shoe='#2a2420', expr='intent', hair='short', hairc='#1a1410', beard='short', beardc='#1a1410',
                hat='skull', hatc='#16161a', look=(1, 0.6))
    hx, hy = sb['head']
    hr = sb['hr']
    S(cv, union(ellp(hx - 1.15 * hr, hy - 0.75 * hr, 0.5 * hr, 0.14 * hr), ellp(hx + 1.15 * hr, hy - 0.75 * hr, 0.5 * hr, 0.14 * hr)), '#16161a', 0.002, 0.4, 0, 0.5)
    S(cv, rot(rect(0.62, 0.56, 0.7, 0.62), -10, 0.66, 0.59), '#f6f0e0', 0.004, 0.2, 0.2, 0.45)
    S(cv, line([(0.67, 0.6), (0.7, 0.53)], 0.004), '#2a1e14', 0.002, 0.3, 0.1, 0.45, 0.003)
    # the rain gauge: copper vessel on a carved stone stand
    st = rect(0.46, 0.62, 0.64, 0.86)
    S(cv, st, vgrad('#d0d0cc', '#9a9a96', 0.62, 0.86), 0.01, 0.3, 0.4, 0.55)
    cv.mul(rect(0.48, 0.66, 0.62, 0.82) * edge_m(rect(0.48, 0.66, 0.62, 0.82), 5), 0.4)
    cv.mul(ring(0.55, 0.74, 0.035, 0.045, 0.006), 0.3)
    S(cv, rect(0.44, 0.6, 0.66, 0.63), '#c8c8c4', 0.004, 0.3, 0.2, 0.5)
    vs = union(rect(0.505, 0.44, 0.595, 0.605), ellp(0.55, 0.605, 0.045, 0.01))
    S(cv, vs, hgrad('#e8a060', '#8a4a20', 0.505, 0.6), 0.008, 0.7, 0.3, 0.55)
    S(cv, union(*[ring(0.55, y, 0.046, 0.008, 0.005) * band(y - 0.001, 2) for y in (0.47, 0.525, 0.58)]), '#a85a28', 0.002, 0.6, 0, 0.4)
    S(cv, ring(0.55, 0.44, 0.045, 0.01, 0.006), '#c8783a', 0.003, 0.7, 0.1, 0.5)
    cv.over('#3a4048', ellp(0.55, 0.44, 0.04, 0.008))
    # the crown prince, kneeling, reads the rule dipped in the vessel
    sk = SK['fair']
    S(cv, line([(0.535, 0.44), (0.5, 0.29)], 0.007), '#d8b880', 0.002, 0.4, 0.2, 0.5, 0.004)
    cv.over('#3a2a1a', union(*[line([(0.5 + 0.035 * t - 0.004, 0.29 + 0.15 * t), (0.5 + 0.035 * t + 0.004, 0.29 + 0.15 * t)], 0.002) for t in np.arange(0.1, 1.0, 0.12)]))
    pc = kneel(cv, 0.34, 0.93, 0.62, d=1, bow=0.06, arms=([(0.12, -0.5), (0.2, -0.56)], [(0.16, -0.6), (0.25, -0.75)]), cloth='#b8282a', skin=sk,
               legc='#b8282a', shoe='#1e1a1a', robe=[(-0.14, -0.42), (0.12, -0.42), (0.18, -0.16), (-0.22, -0.06)], expr='intent',
               hair='short', hairc='#1a1410', look=(1, -0.4))
    hx, hy = pc['head']
    hr = pc['hr']
    cv.over('#f0c040', pc['mask'] * ell(hx + 0.4 * hr, hy + 3.0 * hr, 0.9 * hr, 0.9 * hr) * 0.9)
    S(cv, ellp(hx - 0.05 * hr, hy - 0.62 * hr, 1.0 * hr, 0.55 * hr) * band(-1, hy - 0.45 * hr), '#16161a', hr * 0.2, 0.4, 0.1, 0.5)
    S(cv, union(ellp(hx - 0.65 * hr, hy - 1.35 * hr, 0.22 * hr, 0.4 * hr, -15), ellp(hx - 0.15 * hr, hy - 1.42 * hr, 0.22 * hr, 0.4 * hr, 10)), '#16161a', hr * 0.08, 0.4, 0.1, 0.5)
    rim(cv, union(pc['mask'], pc['hm'], sb['mask']), '#ffffff', -0.5, -1, 0.35, 0.006)
    # rain
    rn = lines([((x, y), (x - 0.015, y + 0.06)) for (x, y) in zip(rng.random(160) * 1.2 - 0.1, rng.random(160) * 1.0)], 0.0025)
    cv.add('#e8f0f8', rn * 0.35)
    return fin(cv)


# ============================================================== ZG 5. THE DEER THAT LIVED ONLY IN ZOOS
def milu(cv, x, base, s, d=1, col='#9a6448', graze=False, haze=0.0, hazec='#dce4dc'):
    """Pere David's deer: long face, long tufted tail, antlers whose tines point backwards."""
    f = lambda u: x + d * u * s
    y = lambda v: base - v * s
    far = union(sline([(f(0.3), y(0.6)), (f(0.33), y(0.3)), (f(0.33), y(0.02))], s * 0.085), sline([(f(-0.33), y(0.6)), (f(-0.38), y(0.32)), (f(-0.31), y(0.02))], s * 0.09))
    S(cv, far, darken(col, 0.3), s * 0.02, 0.2, 0.25, 0.5)
    tail = sline([(f(-0.44), y(0.8)), (f(-0.53), y(0.62)), (f(-0.55), y(0.42))], s * 0.045)
    S(cv, tail, col, 0.002, 0.2, 0.2, 0.5)
    S(cv, ellp(f(-0.55), y(0.38), s * 0.04, s * 0.08), '#2a1e18', 0.003, 0.2, 0.1, 0.5)
    near = union(sline([(f(0.37), y(0.6)), (f(0.4), y(0.3)), (f(0.39), y(0.02))], s * 0.09), sline([(f(-0.26), y(0.6)), (f(-0.31), y(0.32)), (f(-0.25), y(0.02))], s * 0.1))
    bod = spoly([(f(-0.46), y(0.82)), (f(-0.1), y(0.87)), (f(0.3), y(0.9)), (f(0.47), y(0.8)), (f(0.43), y(0.6)), (f(-0.4), y(0.57))], 5)
    if graze:
        neck = spoly([(f(0.28), y(0.88)), (f(0.47), y(0.82)), (f(0.62), y(0.3)), (f(0.5), y(0.3))], 4)
        head = ellp(f(0.6), y(0.2), s * 0.07, s * 0.15, -15 * d)
        hb = (f(0.58), y(0.32))
    else:
        neck = spoly([(f(0.28), y(0.86)), (f(0.5), y(1.2)), (f(0.62), y(1.16)), (f(0.47), y(0.75))], 4)
        head = ellp(f(0.66), y(1.12), s * 0.17, s * 0.07, 25 * d)
        hb = (f(0.56), y(1.22))
    m = union(near, bod, neck, head)
    S(cv, m, col, s * 0.07, 0.2, 0.3, 0.55)
    cv.over('#e8dcc8', bod * ellp(f(0.0), y(0.6), s * 0.3, s * 0.05) * 0.6)
    cv.over(darken(col, 0.35), bod * sline([(f(-0.42), y(0.84)), (f(0.0), y(0.88)), (f(0.3), y(0.88))], s * 0.05) * 0.6)
    ang = union(sline([hb, (hb[0] - d * s * 0.04, hb[1] - s * 0.26), (hb[0] - d * s * 0.2, hb[1] - s * 0.44)], s * 0.035),
                sline([(hb[0] - d * s * 0.03, hb[1] - s * 0.14), (hb[0] - d * s * 0.26, hb[1] - s * 0.2)], s * 0.028),
                sline([(hb[0] - d * s * 0.09, hb[1] - s * 0.34), (hb[0] - d * s * 0.3, hb[1] - s * 0.33)], s * 0.025),
                sline([(hb[0] + d * s * 0.03, hb[1]), (hb[0] + d * s * 0.05, hb[1] - s * 0.24), (hb[0] - d * s * 0.08, hb[1] - s * 0.4)], s * 0.028))
    S(cv, ang, '#efe4cc', s * 0.01, 0.3, 0.2, 0.55)
    S(cv, ellp(hb[0] - d * s * 0.04, hb[1] + s * 0.02, s * 0.05, s * 0.022, -20 * d), col, 0.002, 0.2, 0, 0.5)
    if haze:
        cv.over(hazec, union(m, ang, tail, far) * haze)
    return m


def oak(cv, x, base, s, leaf='#3e6a34', trunk='#4a3a2a', rng=None, haze=0.0, hazec='#dce4dc'):
    rng = rng or np.random.default_rng(2)
    tm = union(poly([(x - s * 0.1, base), (x - s * 0.06, base - s * 0.5), (x + s * 0.06, base - s * 0.5), (x + s * 0.12, base)]),
               sline([(x, base - s * 0.45), (x - s * 0.3, base - s * 0.7)], s * 0.06), sline([(x, base - s * 0.45), (x + s * 0.32, base - s * 0.66)], s * 0.06))
    S(cv, tm, trunk, s * 0.03, 0.2, 0.25, 0.5)
    es = [(x + s * 0.55 * math.cos(a) * rng.uniform(0.6, 1.0), base - s * 0.85 + s * 0.35 * math.sin(a) * rng.uniform(0.6, 1.0), s * rng.uniform(0.2, 0.3), s * rng.uniform(0.17, 0.25))
          for a in np.linspace(0, 2 * math.pi, 11, endpoint=False)] + [(x, base - s * 0.85, s * 0.4, s * 0.3)]
    cm = ells(es)
    S(cv, cm, leaf, s * 0.08, 0.2, 0.25, 0.5)
    cv.mul(cm * np.clip((noise(rng, 30, 2) - 0.45) * 2, 0, 1), 0.2)
    if haze:
        cv.over(hazec, union(tm, cm) * haze)


@reg
def hz_zg_last_herd():
    cv = Canvas(8205)
    cv.fill(vgrad('#b4c0bc', '#dfe6de', 0.0, 0.52))
    rng = np.random.default_rng(25)
    for (x, s) in ((0.42, 0.18), (0.6, 0.22), (0.95, 0.2), (0.3, 0.15)):
        oak(cv, x, 0.52, s, '#7a907a', '#6a6a60', rng, 0.45, '#dce4dc')
    cv.over(vgrad('#9ab27e', '#5e7e4a', 0.5, 1.0), band(0.5, 1.1))
    pd = ellp(0.62, 0.6, 0.26, 0.05)
    cv.over(vgrad('#c8d4d4', '#9aacb0', 0.55, 0.65), pd)
    cv.add('#ffffff', pd * lines([((0.4, 0.59), (0.55, 0.59)), ((0.62, 0.61), (0.82, 0.61))], 0.003) * 0.6)
    oak(cv, 0.14, 0.62, 0.5, '#3e6634', '#4a3a2a', rng)
    cv.over('#e4ece6', vmask(0.75, 0.3) * 0.25)
    milu(cv, 0.38, 0.66, 0.11, d=1, graze=True, haze=0.3)
    milu(cv, 0.86, 0.66, 0.11, d=-1, haze=0.3)
    milu(cv, 0.58, 0.82, 0.21, d=1, graze=True)
    milu(cv, 0.79, 0.86, 0.2, d=-1, col='#9c6a54')
    # the keeper at the fence
    kp = person(cv, 0.17, 0.98, 0.58, d=1, cloth='#7a6a48', skin=SK['fair'], arms=([(0.1, -0.5), (0.2, -0.48)], [(0.14, -0.52), (0.24, -0.5)]),
                legs='stand', legc='#5a4a38', shoe='#2a2018', robe='coat', expr='calm', hair='short', hairc='#6a5040', beard='short',
                beardc='#8a6a50', hat='flatcap', hatc='#5a4a38', look=(1, 0.4))
    cv.mul(kp['mask'] * lines([((x, 0.5), (x, 1.0)) for x in np.arange(0.0, 0.4, 0.016)] + [((0.0, y), (0.4, y)) for y in np.arange(0.5, 1.0, 0.016)], 0.002), 0.18)
    S(cv, union(rect(XMIN - 0.1, 0.69, 0.4, 0.71), rect(XMIN - 0.1, 0.78, 0.4, 0.8), rects([(x, 0.66, x + 0.018, 0.95) for x in (0.05, 0.36)])), '#8a6a44', 0.004, 0.3, 0.3, 0.5)
    hand(cv, 0.3, 0.69, 0.016, SK['fair'])
    hand(cv, 0.32, 0.7, 0.016, SK['fair'])
    # inset: the flood breaking the wall of the imperial hunting park
    ix, iy, ir = 0.77, 0.2, 0.125
    disc = ell(ix, iy, ir)
    cv.mul(blur(shift(disc, 0.008, 0.012), 0.01), 0.4)
    cv.over(vgrad('#c8d4dc', '#e8ece8', iy - ir, iy + ir), disc)
    cv.over('#7a9a6a', disc * band(iy + 0.02, 1))
    wlm = disc * union(rect(ix - 0.2, iy - 0.035, ix - 0.03, iy + 0.04), rect(ix + 0.035, iy - 0.035, ix + 0.2, iy + 0.04))
    S(cv, wlm, '#e8e0d0', 0.004, 0.2, 0.2, 0.45)
    cv.over('#5a5e66', disc * union(rect(ix - 0.2, iy - 0.05, ix - 0.03, iy - 0.03), rect(ix + 0.035, iy - 0.05, ix + 0.2, iy - 0.03)))
    S(cv, disc * union(*[rot(rect(ix - 0.03 + 0.012 * k, iy + 0.02 + 0.01 * (k % 2), ix - 0.015 + 0.012 * k, iy + 0.035), 20 * k, ix, iy + 0.03) for k in range(5)]),
      '#d8d0c0', 0.002, 0.2, 0.1, 0.4)
    wat = disc * poly([(ix - 0.03, iy - 0.02), (ix + 0.035, iy - 0.02), (ix + 0.13, iy + 0.13), (ix - 0.12, iy + 0.13)])
    cv.over('#8a7a5a', wat * 0.85)
    cv.add('#ffffff', wat * np.clip(np.sin((XN - ix) * 120 + YN * 40), 0, 1) * 0.35)
    S(cv, ring(ix, iy, ir, ir, 0.008), '#c8a050', 0.003, 0.6, 0.1, 0.55)
    return fin(cv)


# ============================================================== ZG 6. OAKS FOR A FLEET NOT YET BUILT
@reg
def hz_zg_oaks_for_the_fleet():
    cv = Canvas(8206)
    cv.fill(vgrad('#8eaac4', '#e2eaee', 0.0, 0.4))
    # the forest that will be: tall oaks, faint as a vision
    vm, tm = Z(), Z()
    for k, x in enumerate(np.arange(XMIN + 0.04, XMAX, 0.13)):
        h = 0.3 + 0.04 * (k % 3)
        tm = union(tm, rect(x - 0.012, 0.4 - h * 0.45, x + 0.012, 0.4))
        vm = union(vm, ell(x, 0.4 - h * 0.65, 0.075, 0.1), ell(x - 0.045, 0.4 - h * 0.5, 0.05, 0.06), ell(x + 0.045, 0.4 - h * 0.52, 0.05, 0.06))
    cv.over('#8a9a8a', tm * 0.3)
    cv.over('#9ab4a2', blur(vm, 0.004) * 0.38)
    cv.add('#ffffff', blur(vm, 0.02) * vmask(0.4, 0.05) * 0.1)
    # far shore and the grey lake
    S(cv, poly([(XMIN - 0.1, 0.375), (0.3, 0.37), (0.7, 0.372), (XMAX + 0.1, 0.368), (XMAX + 0.1, 0.39), (XMIN - 0.1, 0.39)]), '#4a5a4e', 0.003, 0.1, 0.0, 0.3)
    cv.over(vgrad('#9aa8b0', '#7a8890', 0.39, 0.45), band(0.39, 0.45))
    cv.add('#ffffff', lines([((x, 0.41 + 0.01 * (k % 3)), (x + 0.06, 0.41 + 0.01 * (k % 3))) for k, x in enumerate(np.arange(XMIN, XMAX, 0.11))], 0.002) * 0.4)
    # the planted rows running to the shore
    gm = band(0.445, 1.1)
    cv.over(vgrad('#8a7a4e', '#5a4a2e', 0.445, 1.0), gm)
    VP = (0.56, 0.43)
    ends = np.arange(-1.4, 2.6, 0.2)
    cv.over('#6e9a4a', polys([[(VP[0] + (e - VP[0]) * 0.05, 0.445), (VP[0] + (e + 0.08 - VP[0]) * 0.05, 0.445), (e + 0.08, 1.05), (e, 1.05)] for e in ends]) * gm * 0.55)
    sp_s, sp_l = Z(), Z()
    for e in ends + 0.04:
        for t in [0.06 + (k / 9.0) ** 1.7 * 0.94 for k in range(10)]:
            x, y = VP[0] + (e - VP[0]) * t, VP[1] + (1.02 - VP[1]) * t
            if XMIN - 0.05 < x < XMAX + 0.05:
                h = 0.012 + 0.05 * t
                sp_s = union(sp_s, line([(x, y), (x, y - h)], max(0.002, 0.006 * t)))
                sp_l = union(sp_l, ell(x - h * 0.25, y - h * 0.8, h * 0.28, h * 0.18), ell(x + h * 0.25, y - h * 0.95, h * 0.28, h * 0.18), ell(x, y - h, h * 0.22, h * 0.22))
    S(cv, sp_s, '#6a4a2a', 0.002, 0.2, 0.15, 0.35, 0.003)
    S(cv, sp_l, '#5ab040', 0.003, 0.3, 0.1, 0.35, 0.003)
    # the planters in shirtsleeves
    sk = SK['fair']
    w1 = kneel(cv, 0.27, 0.9, 0.5, d=1, arms=([(0.1, -0.42), (0.2, -0.3)], [(0.14, -0.42), (0.26, -0.28)]), cloth='#f2eee4', skin=sk, legc='#6a5a44',
               shoe='#2a2018', sleeve=0.9, expr='happy', hair='short', hairc='#c8a060', hat='flatcap', hatc='#4a4a50', look=(0.6, 1))
    cv.over('#6a4a2a', w1['mask'] * band(0.62, 0.72) * hmask(0.22, 0.23) * (1 - hmask(0.31, 0.32)) * 0.85)
    S(cv, union(ellp(0.13, 0.9, 0.055, 0.03) * band(0.87, 2), rect(0.075, 0.86, 0.185, 0.9)), '#a8783a', 0.008, 0.3, 0.3, 0.5)
    S(cv, ells([(0.1 + 0.014 * i, 0.856 - 0.004 * (i % 2), 0.008, 0.007) for i in range(6)]), '#8a5a2a', 0.003, 0.5, 0.1, 0.4)
    S(cv, ells([(0.39, 0.86, 0.007, 0.006), (0.405, 0.87, 0.007, 0.006)]), '#8a5a2a', 0.003, 0.5, 0.1, 0.4)
    w2 = person(cv, 0.08, 0.84, 0.46, d=1, cloth='#ece6d8', skin=sk, arms=([(0.08, -0.52), (0.12, -0.62)], [(0.12, -0.46), (0.14, -0.36)]),
                legs='stand', legc='#4a4a50', shoe='#2a2018', sleeve=0.9, expr='calm', hair='short', hairc='#5a3a1e', hat='flatcap', hatc='#5a4a3a')
    S(cv, union(line([(0.13, 0.55), (0.15, 0.84)], 0.006), poly([(0.135, 0.84), (0.165, 0.84), (0.16, 0.88), (0.14, 0.88)])), '#7a6a52', 0.003, 0.4, 0.2, 0.5)
    # the naval officer with the plan
    of = person(cv, 0.77, 0.96, 0.7, d=-1, cloth='#1e2e5a', skin=SK['fair'], arms=([(0.06, -0.5), (0.15, -0.56)], [(0.1, -0.52), (0.2, -0.58)]),
                legs='stand', legc='#f2eee4', shoe='#141010', robe='coat', coll='stock', expr='calm', hair='short', hairc='#8a6a4a', look=(1, 0.6))
    om = of['mask']
    cv.over('#e8c048', om * ells([(0.73 + 0.0, y, 0.006, 0.006) for y in np.arange(0.57, 0.72, 0.03)]) * 0.9)
    hx, hy = of['head']
    hr = of['hr']
    for ox in (0.62, -0.92):
        S(cv, ellp(hx + ox * hr, hy + 1.85 * hr, hr * 0.42, hr * 0.15), '#e8c048', 0.002, 0.6, 0, 0.5)
    bic = poly(cr([(hx - 1.5 * hr, hy - 0.6 * hr), (hx, hy - 1.55 * hr), (hx + 1.5 * hr, hy - 0.6 * hr), (hx, hy - 0.85 * hr)], 4, True))
    S(cv, bic, '#16161a', hr * 0.15, 0.4, 0.15, 0.5)
    cv.over('#e8c048', edge_m(bic, 4) * band(-1, hy - 0.75 * hr) * 0.7)
    pl = poly([(0.55, 0.52), (0.66, 0.5), (0.68, 0.6), (0.565, 0.62)])
    S(cv, pl, '#f4ecd6', 0.004, 0.2, 0.3, 0.45)
    cv.over('#6a8aa8', pl * lines([((0.555 + 0.02 * k, 0.515), (0.57 + 0.02 * k, 0.615)) for k in range(6)] + [((0.55, 0.53 + 0.02 * k), (0.68, 0.51 + 0.02 * k)) for k in range(5)], 0.002) * 0.7)
    hand(cv, 0.565, 0.6, 0.016, SK['fair'])
    hand(cv, 0.66, 0.585, 0.016, SK['fair'])
    return fin(cv)


# ============================================================== ZG 7. THE CYLINDER THAT GREW HOTTEST
@reg
def hz_zg_glass_cylinders():
    cv = Canvas(8207)
    cv.fill(vgrad('#3a5442', '#1e2e24', 0.0, 1.0))
    cv.over('#5a7a5a', ells([(x + 0.04 * (int(y * 20) % 2), y, 0.008, 0.012) for x in np.arange(XMIN, XMAX, 0.08) for y in np.arange(0.04, 0.7, 0.07)]) * 0.35)
    # the sunny window
    wn = rect(0.06, 0.08, 0.34, 0.62)
    cv.over(vgrad('#e8f2f8', '#f6f0d8', 0.08, 0.62), wn)
    cv.over('#a8c890', wn * band(0.45, 0.62) * 0.6)
    S(cv, sub(rect(0.05, 0.07, 0.35, 0.63), wn), '#f2ece0', 0.005, 0.3, 0.3, 0.5)
    S(cv, wn * union(rect(0.195, 0.08, 0.205, 0.62), rect(0.06, 0.34, 0.34, 0.35), rect(0.06, 0.2, 0.34, 0.205), rect(0.06, 0.48, 0.34, 0.485)), '#f2ece0', 0.002, 0.3, 0.1, 0.4)
    for (x0, x1) in ((0.0, 0.08), (0.32, 0.4)):
        S(cv, rect(x0, 0.04, x1, 0.72), hgrad('#8a2a24', '#5a1a14', x0, x1), 0.02, 0.3, 0.35, 0.5)
    beam = blur(poly([(0.08, 0.1), (0.34, 0.1), (0.72, 0.68), (0.36, 0.72)]), 0.03)
    cv.add('#fff4c8', beam * 0.3)
    # the table
    S(cv, rect(0.18, 0.66, 0.96, 0.71), '#5a2e1a', 0.006, 0.4, 0.4, 0.5)
    cv.over(vgrad('#4a2414', '#2a140a', 0.71, 1.0), band(0.71, 1.1) * hmask(0.18, 0.19) * (1 - hmask(0.96, 0.97)))
    cv.over('#1a120c', band(0.71, 1.1) * (1 - hmask(0.18, 0.19)))
    # two tall glass cylinders with thermometers, the air pump, the notebook
    for (x, hot) in ((0.42, 1), (0.55, 0)):
        gl = union(rect(x - 0.045, 0.3, x + 0.045, 0.66), ellp(x, 0.3, 0.045, 0.012))
        cv.over('#c8e0e8', gl * 0.18)
        cv.add('#fff8d8' if hot else '#e8f4ff', gl * (0.25 if hot else 0.1))
        cv.over('#e0f0f8', edge_m(gl, 4) * 0.7)
        cv.add('#ffffff', gl * hmask(x - 0.035, x - 0.03) * (1 - hmask(x - 0.022, x - 0.017)) * 0.7)
        S(cv, union(line([(x + 0.01, 0.36), (x + 0.01, 0.6)], 0.008), ell(x + 0.01, 0.61, 0.011)), '#f2f2f0', 0.003, 0.6, 0.1, 0.4, 0.003)
        S(cv, union(line([(x + 0.01, 0.6), (x + 0.01, 0.46 - 0.08 * hot)], 0.004), ell(x + 0.01, 0.61, 0.008)), '#d8282a', 0.002, 0.6, 0, 0.3, 0.003)
        S(cv, rect(x - 0.05, 0.285, x + 0.05, 0.305), '#c8963a', 0.004, 0.6, 0.2, 0.5)
        S(cv, rect(x - 0.05, 0.645, x + 0.05, 0.67), '#c8963a', 0.004, 0.6, 0.2, 0.5)
        S(cv, line([(x, 0.285), (x, 0.25), (x + 0.04, 0.25)], 0.006), '#c8963a', 0.002, 0.6, 0.1, 0.5)
        if hot:
            cv.glow(gl, '#fff0b0', 0.04, 0.35)
    S(cv, union(rect(0.64, 0.47, 0.68, 0.64), rect(0.62, 0.635, 0.7, 0.665), line([(0.66, 0.47), (0.66, 0.4)], 0.006), line([(0.62, 0.4), (0.7, 0.4)], 0.008)),
      hgrad('#f0c860', '#a8782a', 0.62, 0.7), 0.006, 0.7, 0.3, 0.5)
    S(cv, line([(0.64, 0.6), (0.6, 0.62), (0.59, 0.27)], 0.004), '#8a6a3a', 0.002, 0.5, 0.15, 0.4)
    nb = poly([(0.28, 0.7), (0.4, 0.69), (0.41, 0.74), (0.28, 0.75)])
    S(cv, nb, '#f4ecd8', 0.003, 0.2, 0.3, 0.45)
    scribble(cv, 0.29, 0.698, 0.39, 0.735, 3, '#4a3a2a', 0.0025, 0.7, np.random.default_rng(27))
    # the woman reading the thermometer
    wo = person(cv, 0.78, 0.99, 0.7, d=-1, cloth='#3e2a3a', skin=SK['fair'], arms=([(0.1, -0.5), (0.2, -0.52)], [(0.14, -0.58), (0.22, -0.68)]),
                legs=None, robe=[(-0.14, -0.42), (0.12, -0.42), (0.22, 0.0), (-0.26, 0.0)], lean=0.1,
                expr='intent', hair='bun', hairc='#2a1a12', look=(1, 0.2), sleeve=0.9)
    sx_, sy_ = wo['shoulder']
    lc = union(ellp(sx_, sy_ + 0.008, 0.042, 0.014), ells([(sx_ + 0.04 * math.cos(a), sy_ + 0.01 + 0.016 * math.sin(a), 0.008, 0.008) for a in np.linspace(0.3, 2.8, 6)]))
    S(cv, lc, '#f8f4ec', 0.004, 0.3, 0.1, 0.45, 0.004)
    cv.mul(lc * np.clip(np.sin(XN * 400) * np.sin(YN * 400), 0, 1), 0.2)
    rim(cv, union(wo['mask'], wo['hm']), '#fff0c0', -1, -0.4, 0.5, 0.006)
    return fin(cv)


# ============================================================== ZG 8. A PRIVY THAT WASHES ITSELF
@reg
def hz_zg_ajax():
    cv = Canvas(8208)
    cv.fill(vgrad('#eadcbc', '#cdbb94', 0.0, 0.5))
    cv.over(vgrad('#8a5a32', '#5e3a1e', 0.5, 0.88), band(0.5, 0.88))
    cv.mul(band(0.5, 0.88) * lines([((x, 0.52), (x, 0.86)) for x in np.arange(XMIN, XMAX, 0.12)] + [((XMIN, 0.52), (XMAX, 0.52)), ((XMIN, 0.86), (XMAX, 0.86))], 0.005), 0.4)
    cv.mul(band(0.54, 0.84) * np.clip(np.sin(XN * 2 * math.pi / 0.02) * 0.5 + 0.2, 0, 1), 0.15)
    S(cv, band(0.48, 0.505), '#6a4428', 0.005, 0.3, 0.3, 0.5)
    cv.over(vgrad('#6a4a2e', '#3a2414', 0.88, 1.0), band(0.88, 1.1))
    # the leaded window
    wn = rect(0.52, 0.08, 0.72, 0.36)
    cv.over(vgrad('#c8dcec', '#f2f0e0', 0.08, 0.36), wn)
    cv.over('#4a4a4a', wn * lines([((0.52 + k * 0.035, 0.08), (0.52 + k * 0.035 + 0.14, 0.36)) for k in range(-5, 7)] + [((0.52 + k * 0.035, 0.08), (0.52 + k * 0.035 - 0.14, 0.36)) for k in range(0, 11)], 0.0025) * 0.8)
    S(cv, sub(rect(0.5, 0.06, 0.74, 0.38), wn), '#7a5432', 0.006, 0.3, 0.3, 0.5)
    # the lead cistern, its pipe and valve
    cs = rect(0.08, 0.14, 0.34, 0.3)
    S(cv, cs, vgrad('#a8acb0', '#6e7276', 0.14, 0.3), 0.012, 0.5, 0.4, 0.55)
    cv.over('#5a5e62', cs * ells([(x, y, 0.006, 0.006) for x in np.arange(0.1, 0.34, 0.04) for y in (0.16, 0.28)]) * 0.9)
    cv.mul(cs * ring(0.21, 0.22, 0.04, 0.035, 0.006), 0.3)
    S(cv, union(rect(0.255, 0.3, 0.275, 0.6), rect(0.24, 0.31, 0.29, 0.33)), '#8a8e92', 0.004, 0.5, 0.3, 0.5)
    S(cv, union(line([(0.29, 0.32), (0.38, 0.27)], 0.008), ell(0.385, 0.268, 0.012)), '#5a5e62', 0.003, 0.5, 0.2, 0.5)
    # the oak seat and the gush of water in the bowl
    S(cv, rect(0.06, 0.62, 0.42, 0.93), vgrad('#9a6a3e', '#6a4424', 0.62, 0.93), 0.012, 0.3, 0.4, 0.55)
    cv.mul(rect(0.06, 0.62, 0.42, 0.93) * edge_m(rect(0.1, 0.68, 0.38, 0.89), 5), 0.4)
    S(cv, poly([(0.04, 0.6), (0.44, 0.6), (0.43, 0.64), (0.05, 0.64)]), '#a8784a', 0.006, 0.4, 0.3, 0.5)
    S(cv, ellp(0.22, 0.615, 0.07, 0.016), '#2a1e14', 0.004, 0.3, 0, 0.5, depth=-1)
    wt = union(poly([(0.255, 0.56), (0.275, 0.56), (0.25, 0.61), (0.2, 0.61)]), ellp(0.22, 0.6, 0.05, 0.014))
    cv.over('#a8d8f0', wt * 0.9)
    cv.add('#ffffff', wt * 0.3)
    dm = union(*[drop_m(0.22 + 0.06 * math.cos(math.radians(a)), 0.58 + 0.04 * math.sin(math.radians(a)), 0.006, a + 180) for a in (200, 230, 260, 290, 320, 340)])
    S(cv, dm, '#c8ecff', 0.003, 0.8, 0.1, 0.35, 0.003)
    motion(cv, [[(0.16, 0.56), (0.14, 0.53)], [(0.28, 0.55), (0.3, 0.52)]], '#ffffff', 0.004, 0.8)
    # the proud courtier with his book
    sk = SK['fair']
    ct = person(cv, 0.58, 0.95, 0.68, d=1, cloth='#1e1a20', skin=sk, arms=([(-0.14, -0.6), (-0.3, -0.64)], [(0.1, -0.5), (0.16, -0.58)]),
                legs='stand', legc='#efe6d0', shoe='#141010', robe=[(-0.14, -0.42), (0.14, -0.42), (0.2, -0.24), (-0.2, -0.24)], robec='#a82a2a',
                coll='ruff', expr='grin', hair='short', hairc='#6a3a1a', beard='short', beardc='#6a3a1a', hat='tilt', hatc='#1e1a20',
                hat_trim='#f4f0e6', look=(1, 0))
    cv.over('#d84a3a', ct['mask'] * lines([((x, 0.53), (x, 0.66)) for x in np.arange(0.53, 0.64, 0.025)], 0.004) * band(0.53, 0.66) * 0.8)
    bk = rot(rect(0.65, 0.53, 0.69, 0.59), -15, 0.67, 0.56)
    S(cv, bk, '#7a4a24', 0.004, 0.3, 0.3, 0.5)
    cv.over('#f4ecd8', rot(rect(0.652, 0.535, 0.656, 0.585), -15, 0.67, 0.56))
    hand(cv, 0.66, 0.56, 0.016, sk)
    # the startled lady
    ld = person(cv, 0.85, 0.97, 0.64, d=-1, cloth='#a8202a', skin=SK['pale'], arms=([(-0.1, -0.5), (-0.08, -0.4)], [(0.06, -0.55), (0.0, -0.6)]),
                legs=None, robe=[(-0.13, -0.42), (0.13, -0.42), (0.3, -0.06), (0.32, 0.0), (-0.32, 0.0), (-0.3, -0.06)], coll='ruff',
                expr='gasp', hair='bun', hairc='#a8502a', blush=0.4, look=(1, 0.3))
    cv.over('#f0c040', ld['mask'] * lines([((0.85, 0.7), (0.85, 0.97)), ((0.78, 0.72), (0.74, 0.97)), ((0.92, 0.72), (0.96, 0.97))], 0.004) * 0.8)
    return fin(cv)


# ============================================================== ZG 9. A RETREAT FOR TROUBLED MINDS
@reg
def hz_zg_hannah_mills():
    cv = Canvas(8209)
    cv.fill(vgrad('#86aed0', '#f2e8d6', 0.0, 0.46))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.58) * 2.6, 0, 1) * 0.5 * vmask(0.45, 0.0))
    # far off, the dark old asylum of the city
    am = union(rect(0.7, 0.31, 0.96, 0.42), rect(0.79, 0.27, 0.87, 0.31), poly([(0.78, 0.27), (0.83, 0.23), (0.88, 0.27)]))
    cv.over('#4a4a52', am)
    cv.mul(am * rects([(x, 0.34, x + 0.01, 0.36) for x in np.arange(0.72, 0.95, 0.025)] + [(x, 0.38, x + 0.01, 0.4) for x in np.arange(0.72, 0.95, 0.025)]), 0.6)
    cv.over('#c8ccd0', am * 0.35)
    K.hills(cv, 0.41, '#8aa878', 0.02, seed_scale=3, soft=1.2)
    # the Retreat: a plain brick house with unbarred sash windows
    hs = rect(0.06, 0.2, 0.56, 0.47)
    S(cv, hs, '#b8664a', 0.008, 0.25, 0.35, 0.5)
    bricks(cv, hs, bw=0.03, bh=0.012, mort='#8a4a34', a=0.25, var=0.08)
    S(cv, poly([(0.03, 0.205), (0.12, 0.12), (0.5, 0.12), (0.59, 0.205)]), '#5a6068', 0.008, 0.3, 0.3, 0.5)
    S(cv, rects([(0.15, 0.07, 0.18, 0.13), (0.44, 0.07, 0.47, 0.13)]), '#9a5a40', 0.004, 0.3, 0.2, 0.5)
    for (y0, y1) in ((0.235, 0.29), (0.32, 0.385)):
        for x in np.arange(0.09, 0.54, 0.09):
            S(cv, rect(x, y0, x + 0.045, y1), '#f4f0e6', 0.003, 0.3, 0.15, 0.45)
            cv.over('#5a7a94', rect(x + 0.005, y0 + 0.005, x + 0.04, y1 - 0.005))
            cv.over('#f4f0e6', union(rect(x, (y0 + y1) / 2 - 0.002, x + 0.045, (y0 + y1) / 2 + 0.002), rect(x + 0.021, y0, x + 0.024, y1)))
    S(cv, union(rect(0.285, 0.39, 0.335, 0.47), ell(0.31, 0.39, 0.025, 0.02)), '#3a4a3a', 0.004, 0.3, 0.2, 0.5)
    cv.over('#f6f0e0', ellp(0.31, 0.388, 0.022, 0.016) * band(-1, 0.39) * 0.9)
    S(cv, rect(XMIN - 0.1, 0.47, 0.62, 0.5), '#a85a40', 0.004, 0.25, 0.3, 0.5)
    cv.over(vgrad('#7ab05a', '#4e8a3a', 0.47, 1.0), band(0.5, 1.1))
    cv.over(vgrad('#8ab868', '#5a9442', 0.47, 0.5), band(0.47, 0.5) * hmask(0.62, 0.63))
    # vegetable beds with cabbages and beans
    for (y, x0, x1) in ((0.56, -0.05, 0.6), (0.64, -0.05, 0.55)):
        S(cv, rect(x0, y - 0.025, x1, y + 0.02), '#6a4a2e', 0.004, 0.2, 0.2, 0.4)
        S(cv, ells([(x, y - 0.02, 0.018, 0.014) for x in np.arange(x0 + 0.03, x1, 0.05)]), '#6ab04a', 0.006, 0.3, 0.2, 0.45)
    S(cv, lines([((x, 0.5), (x - 0.005, 0.61)) for x in np.arange(0.62, 0.92, 0.05)], 0.004), '#8a6a42', 0.002, 0.3, 0.2, 0.4)
    S(cv, ells([(x + 0.01 * (k % 2), 0.52 + 0.02 * (k % 4), 0.01, 0.008) for k, x in enumerate(np.repeat(np.arange(0.62, 0.92, 0.05), 3))]), '#4e9a3a', 0.003, 0.2, 0.1, 0.4)
    sk = SK['fair']
    # a patient digging
    dg = person(cv, 0.12, 0.83, 0.42, d=1, cloth='#7a5a3a', skin=sk, arms=([(0.08, -0.48), (0.12, -0.36)], [(0.12, -0.52), (0.16, -0.44)]), legs='walk',
                legc='#4a4a40', shoe='#2a2018', lean=0.06, expr='calm', hair='short', hairc='#8a5a2a', look=(0.6, 0.9))
    S(cv, union(line([(0.17, 0.62), (0.2, 0.81)], 0.006), poly([(0.185, 0.8), (0.215, 0.8), (0.215, 0.84), (0.19, 0.84)])), '#8a7a62', 0.002, 0.4, 0.2, 0.45)
    # the Quaker couple walking with a patient
    q1 = person(cv, 0.32, 0.93, 0.56, d=1, cloth='#6a6a66', skin=sk, arms='down', legs='walk', legc='#5a5a56', shoe='#1e1a16', robe='coat',
                expr='calm', hair='short', hairc='#6a5a4a', hat='broad', hatc='#1e1e22', hat_trim='#1e1e22', look=(1, 0))
    pt = person(cv, 0.46, 0.94, 0.54, d=1, cloth='#4a7aa0', skin=SK['olive'], arms=([(-0.1, -0.5), (-0.14, -0.4)], [(0.1, -0.5), (0.12, -0.4)]), legs='walk',
                legc='#3a4a5a', shoe='#2a2018', robe='coat', expr='calm', hair='short', hairc='#2a1a10', face=-1, look=(1, 0))
    q2 = person(cv, 0.58, 0.95, 0.52, d=1, cloth='#8a8a84', skin=SK['pale'], arms=([(-0.12, -0.5), (-0.16, -0.42)], [(0.08, -0.5), (0.12, -0.42)]),
                legs=None, robe='long', shoe='#2a2018', expr='happy', hair='bun', hairc='#7a5a3a', hat='mob', hatc='#fbf8f0', look=(-1, 0), face=-1)
    S(cv, poly([(0.56, 0.6), (0.62, 0.6), (0.6, 0.66), (0.575, 0.66)]), '#fbf8f0', 0.004, 0.2, 0.1, 0.45)
    # the bench and a reader
    S(cv, rect(0.7, 0.79, 0.96, 0.81), '#8a6a42', 0.004, 0.3, 0.3, 0.5)
    S(cv, rects([(0.72, 0.81, 0.73, 0.88), (0.93, 0.81, 0.94, 0.88), (0.7, 0.68, 0.96, 0.69)]), '#7a5a36', 0.003, 0.3, 0.3, 0.5)
    rd = seated(cv, 0.83, 0.79, 0.44, d=-1, lean=0.05, arms=([(0.1, -0.45), (0.17, -0.48)], [(0.12, -0.46), (0.19, -0.5)]), cloth='#7a4a6a', skin=sk,
                legc='#7a4a6a', shoe='#2a2018', robe=[(-0.12, -0.42), (0.12, -0.42), (0.28, -0.3), (0.26, 0.0), (0.05, 0.0), (-0.12, -0.3)],
                expr='bliss', hair='bun', hairc='#c8a060', look=(1, 1))
    bk = poly([(0.72, 0.55), (0.76, 0.565), (0.765, 0.6), (0.72, 0.59)])
    S(cv, bk, '#f4ecd8', 0.003, 0.2, 0.2, 0.45)
    hand(cv, 0.75, 0.6, 0.012, sk)
    return fin(cv)


# ============================================================== ZG 10. THE CLEANING MACHINE IN THE STREET
@reg
def hz_zg_puffing_billy():
    cv = Canvas(8210)
    cv.fill(vgrad('#8898ae', '#c8d0d8', 0.0, 0.3))
    # the terrace of tall sooty houses
    ter = rect(XMIN - 0.1, 0.04, XMAX + 0.1, 0.68)
    S(cv, ter, vgrad('#7a4a3a', '#5a3428', 0.04, 0.68), 0.006, 0.2, 0.0, 0.4)
    bricks(cv, ter, bw=0.04, bh=0.016, mort='#3a2218', a=0.3, var=0.1)
    cv.mul(ter * np.clip((noise(cv.rng, 8, 2) - 0.3), 0, 1), 0.3)
    S(cv, band(0.0, 0.04), '#e8e4dc', 0.004, 0.3, 0.3, 0.45)
    for (y0, y1) in ((0.08, 0.18), (0.24, 0.38), (0.45, 0.56)):
        for x in np.arange(0.04, 1.0, 0.16):
            op = (y0 == 0.24 and abs(x - 0.68) < 0.05)
            S(cv, rect(x, y0, x + 0.07, y1), '#f2eee6', 0.003, 0.3, 0.25, 0.45)
            cv.over('#1e2228' if op else '#4a5a6a', rect(x + 0.006, y0 + 0.006, x + 0.064, y1 - 0.006))
            if not op:
                cv.over('#f2eee6', union(rect(x, (y0 + y1) / 2 - 0.003, x + 0.07, (y0 + y1) / 2 + 0.003), rect(x + 0.033, y0, x + 0.037, y1)))
                cv.add('#c8d8e8', rect(x + 0.008, y0 + 0.008, x + 0.03, (y0 + y1) / 2 - 0.006) * 0.25)
            else:
                S(cv, rect(x, y0 - 0.05, x + 0.07, y0 + 0.004), '#f2eee6', 0.003, 0.3, 0.2, 0.45)
    S(cv, rect(XMIN - 0.1, 0.4, XMAX + 0.1, 0.42), '#d8d4cc', 0.004, 0.3, 0.3, 0.45)
    cv.over('#141414', lines([((x, 0.58), (x, 0.68)) for x in np.arange(XMIN, XMAX, 0.02)] + [((XMIN, 0.59), (XMAX, 0.59))], 0.003) * 0.8)
    cobbles(cv, 0.68, 1.0, '#8a8680', '#3a3834', np.random.default_rng(30))
    # the red cart with its engine and pump
    S(cv, rect(0.33, 0.62, 0.74, 0.78), '#c8302a', 0.01, 0.35, 0.4, 0.55)
    cv.over('#f0c040', edge_m(rect(0.345, 0.635, 0.725, 0.765), 4) * 0.9)
    S(cv, union(rect(0.38, 0.52, 0.56, 0.6), ellp(0.38, 0.56, 0.02, 0.04)), '#2a4a3a', 0.01, 0.5, 0.3, 0.55)
    wheel(cv, 0.6, 0.55, 0.05, '#1e1e1e', 6, w=0.012, hub='#c8a040')
    S(cv, rect(0.63, 0.5, 0.71, 0.62), '#5a5e66', 0.006, 0.4, 0.3, 0.5)
    S(cv, rect(0.43, 0.42, 0.45, 0.52), '#2a2a2a', 0.003, 0.4, 0.2, 0.5)
    K.puff(cv, 0.44, 0.4, 0.05, n=5, col='#8a8a8c', drift=(-0.03, -0.05), a=0.85)
    for x in (0.4, 0.68):
        wheel(cv, x, 0.82, 0.075, '#4a2a18', 10, tyre='#1e1e1e', tw=0.012, hub='#c8a040', sh=0.35)
    # hoses up into the open first-floor window
    hz_ = union(sline([(0.67, 0.52), (0.7, 0.42), (0.69, 0.3), (0.7, 0.26)], 0.016), sline([(0.69, 0.52), (0.74, 0.4), (0.73, 0.3), (0.72, 0.26)], 0.014))
    S(cv, hz_, '#3a3630', 0.006, 0.4, 0.35, 0.55)
    # the rearing cab horse
    S(cv, union(ring(0.06, 0.86, 0.07, 0.07, 0.012), rect(XMIN - 0.1, 0.62, 0.05, 0.8)), '#1e1e22', 0.006, 0.4, 0.35, 0.5)
    qz_horse(cv, 0.17, 0.9, 0.2, d=1, col='#2a2220', mane='#0c0a0a', pose='rear', ang=40, neck=-30, tail='swish', ears='back')
    motion(cv, [[(0.33, 0.38), (0.36, 0.36)], [(0.34, 0.43), (0.37, 0.42)]], '#ffffff', 0.004, 0.8)
    # an onlooker and the engineer in his top hat
    sk = SK['fair']
    person(cv, 0.31, 0.98, 0.38, d=1, cloth='#5a4a3a', skin=sk, arms=([(0.1, -0.5), (0.14, -0.62)], [(0.12, -0.6), (0.17, -0.78)]), legs='stand',
           legc='#3a3430', shoe='#1e1a16', expr='delight', hair='short', hairc='#c89a5a', hat='flatcap', hatc='#4a4a50', look=(0.6, -1))
    en = person(cv, 0.875, 0.97, 0.62, d=-1, cloth='#1e1e24', skin=sk, arms=([(-0.1, -0.5), (-0.09, -0.38)], [(0.12, -0.66), (0.2, -0.82)]),
                legs='stand', legc='#2a2a30', shoe='#141010', robe='coat', coll='tie', expr='happy', hair='short', hairc='#5a3a1e',
                beard='short', beardc='#5a3a1e', hat='top', hatc='#141418', look=(1, -1))
    return fin(cv)


# ============================================================== ZG 11. THE TALKING CURE
@reg
def hz_zg_talking_cure():
    cv = Canvas(8211)
    cv.fill(vgrad('#6a2420', '#3a1210', 0.0, 0.75))
    cv.over('#8a3a30', ells([(x + 0.04 * (int(y * 15) % 2), y, 0.01, 0.014) for x in np.arange(XMIN, XMAX, 0.08) for y in np.arange(0.05, 0.75, 0.065)]) * 0.4)
    # window with heavy curtains
    wn = rect(0.1, 0.08, 0.3, 0.5)
    cv.over(vgrad('#1e2a5a', '#5a6a9a', 0.08, 0.5), wn)
    cv.over('#e8dcc4', wn * union(rect(0.197, 0.08, 0.203, 0.5), rect(0.1, 0.29, 0.3, 0.295)))
    for (pts) in ([(0.02, 0.04), (0.14, 0.04), (0.13, 0.3), (0.16, 0.66), (0.02, 0.66)], [(0.26, 0.04), (0.38, 0.04), (0.38, 0.66), (0.24, 0.66), (0.27, 0.3)]):
        cm = poly(pts)
        S(cv, cm, hgrad('#6a1418', '#3a080c', pts[0][0], pts[1][0]), 0.02, 0.3, 0.35, 0.5)
        cv.mul(cm * np.clip(np.sin(XN * 2 * math.pi / 0.03) * 0.5 + 0.3, 0, 1), 0.25)
    S(cv, rect(0.0, 0.025, 0.4, 0.045), '#c8a040', 0.004, 0.6, 0.3, 0.5)
    # the upright piano
    pn = rect(0.7, 0.3, 1.02, 0.72)
    S(cv, pn, vgrad('#4a2a1a', '#2a160c', 0.3, 0.72), 0.01, 0.4, 0.35, 0.55)
    S(cv, rect(0.7, 0.5, 1.02, 0.53), '#2a160c', 0.004, 0.4, 0.2, 0.5)
    cv.over('#f2eee4', rect(0.71, 0.53, 1.02, 0.545))
    cv.over('#141414', rects([(x, 0.53, x + 0.007, 0.539) for x in np.arange(0.715, 1.02, 0.018)]))
    S(cv, rect(0.78, 0.34, 0.9, 0.44), '#f2ead8', 0.003, 0.2, 0.2, 0.45)
    stroke_rows(cv, 0.79, 0.35, 0.89, 0.43, 5, '#4a3a2a', 0.0015, 0.6)
    candle(cv, 0.74, 0.3, 0.06, 0.01, glow=0.4)
    cv.over(vgrad('#3a1c14', '#20100a', 0.72, 1.0), band(0.72, 1.1))
    # the lamp on its little table
    S(cv, union(ellp(0.5, 0.68, 0.08, 0.02), rect(0.49, 0.68, 0.51, 0.86), ellp(0.5, 0.86, 0.05, 0.012)), '#5a3420', 0.006, 0.4, 0.35, 0.5)
    S(cv, union(rect(0.485, 0.6, 0.515, 0.67), ellp(0.5, 0.67, 0.03, 0.008)), '#c8a040', 0.004, 0.7, 0.2, 0.5)
    gl = ellp(0.5, 0.56, 0.045, 0.05)
    S(cv, gl, '#ffe8b0', 0.02, 0.6, 0.1, 0.4)
    lamp_glow(cv, 0.5, 0.56, 0.6, '#ffb860', 0.55)
    cv.glow(gl, '#ffd890', 0.06, 0.6)
    # the sofa and the young woman who talks
    sf = union(spoly([(0.04, 0.6), (0.1, 0.56), (0.42, 0.62), (0.44, 0.7), (0.06, 0.68)], 4), rect(0.04, 0.66, 0.46, 0.84))
    S(cv, sf, vgrad('#2e5a44', '#1a3a2a', 0.56, 0.84), 0.02, 0.3, 0.4, 0.55)
    S(cv, spoly([(0.03, 0.82), (0.02, 0.62), (0.08, 0.57), (0.12, 0.62), (0.11, 0.82)], 4), '#24503c', 0.015, 0.3, 0.3, 0.55)
    sk = SK['pale']
    wb = body(cv, (0.17, 0.6), (0.28, 0.72), 0.5, d=1, arms=([(0.21, 0.68), (0.27, 0.7)], [(0.22, 0.69), (0.28, 0.71)]), legs=(None, None),
              cloth='#33344e', skin=sk, head=(0.155, 0.545), robe=[(0.22, 0.66), (0.3, 0.66), (0.44, 0.69), (0.46, 0.75), (0.24, 0.76)], sleeve=0.95)
    S(cv, ellp(0.165, 0.595, 0.022, 0.012), '#33344e', 0.004, 0.3, 0, 0.5)
    hd(cv, 0.155, 0.545, 0.044, sk, d=1, expr='talk', hair='bun', hairc='#1e140c', tilt=-10, look=(1, -0.2))
    hand(cv, 0.27, 0.7, 0.013, sk)
    # the physician in his frock coat, listening, notebook closed on his knee
    S(cv, rrect(0.7, 0.47, 0.86, 0.76, 0.04), '#6a2a22', 0.02, 0.3, 0.35, 0.55)
    S(cv, union(rect(0.62, 0.72, 0.86, 0.77), rects([(0.63, 0.77, 0.645, 0.92), (0.835, 0.77, 0.85, 0.92)])), '#5a2a1a', 0.008, 0.3, 0.35, 0.55)
    ph = seated(cv, 0.73, 0.72, 0.62, d=-1, lean=0.06, arms=([(0.08, -0.43), (0.18, -0.34)], [(0.1, -0.44), (0.2, -0.36)]), cloth='#1e1a1e',
                skin=SK['fair'], legc='#2a2628', shoe='#141010', coll='stock', collc='#f4f0e6', tiec='#1e1e1e', expr='calm', hair='short',
                hairc='#2a1a10', beard='full', beardc='#2a1a10', tilt=8, look=(1, 0.3))
    S(cv, rot(rect(0.56, 0.705, 0.62, 0.725), -4, 0.59, 0.715), '#5a2a1a', 0.004, 0.4, 0.3, 0.5)
    for b_ in (ph,):
        rim(cv, union(b_['mask'], b_['hm']), '#ffc070', 1, -0.3, 0.5, 0.006)
    rim(cv, wb['mask'], '#ffc070', 1, -0.3, 0.5, 0.006)
    return fin(cv)


# ============================================================== ZG 12. A FOAL FROM A FROZEN CELL
@reg
def hz_zg_frozen_stallion():
    cv = Canvas(8212)
    cv.fill(vgrad('#3484d6', '#d0e8f6', 0.0, 0.42))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.56) * 2.6, 0, 1) * 0.6 * vmask(0.42, 0.0))
    # farm buildings and trees at the back
    S(cv, rect(0.04, 0.26, 0.3, 0.42), '#b83a2a', 0.006, 0.25, 0.3, 0.5)
    S(cv, poly([(0.02, 0.265), (0.17, 0.19), (0.32, 0.265)]), '#5a4a48', 0.006, 0.3, 0.2, 0.5)
    cv.over('#f4f0e6', edge_m(rect(0.13, 0.32, 0.21, 0.42), 4))
    S(cv, rect(0.34, 0.3, 0.6, 0.42), '#f2eee6', 0.006, 0.25, 0.3, 0.5)
    S(cv, poly([(0.33, 0.305), (0.47, 0.25), (0.61, 0.305)]), '#6a7078', 0.006, 0.3, 0.2, 0.5)
    cv.over('#5a7a9a', rects([(x, 0.33, x + 0.03, 0.36) for x in (0.37, 0.43, 0.5, 0.55)]))
    for (x, s) in ((0.7, 0.16), (0.86, 0.2), (0.98, 0.14)):
        K.tree(cv, x, 0.43, s, leaf='#3e8a3a')
    cv.over(vgrad('#8ac85a', '#4e9a36', 0.42, 1.0), band(0.42, 1.1))
    # the keeper at the white fence
    person(cv, 0.86, 0.62, 0.3, d=-1, cloth='#3e6a4a', skin=SK['tan'], arms=([(0.1, -0.5), (0.18, -0.44)], [(0.12, -0.52), (0.2, -0.45)]), legs=None,
           expr='happy', hair='short', hairc='#2a1a10', look=(1, 0.5))
    S(cv, union(rect(XMIN - 0.1, 0.5, XMAX + 0.1, 0.515), rect(XMIN - 0.1, 0.55, XMAX + 0.1, 0.565), rects([(x, 0.48, x + 0.016, 0.62) for x in np.arange(XMIN + 0.03, XMAX, 0.17)])),
      '#f6f4ee', 0.004, 0.3, 0.3, 0.5)
    # the bay mare and the dun foal pressed against her
    cv.mul(blur(ellp(0.62, 0.86, 0.2, 0.025), 0.01), 0.35)
    mr = qz_horse(cv, 0.66, 0.85, 0.27, d=-1, col='#8a4422', mane='#1a100a', pose='stand', neck=6, tail='hang')
    cv.over('#1e1410', mr['mask'] * band(0.85 - 0.27 * 0.32, 0.86) * 0.85)
    cv.mul(blur(ellp(0.4, 0.89, 0.12, 0.018), 0.008), 0.35)
    fo = qz_horse(cv, 0.38, 0.885, 0.16, d=1, col='#c8a468', mane='#2a1a10', pose='stand', neck=16, tail='hang')
    cv.over('#3a2a1a', fo['mask'] * band(0.885 - 0.16 * 0.3, 0.9) * 0.85)
    nx_, ny_ = fo['nose']
    cv.over('#f2e6d0', ell(nx_ - 0.012, ny_ + 0.002, 0.022, 0.018) * fo['mask'] * 0.95)
    # the frosted liquid-nitrogen tank, lid open, vapour spilling
    tk = union(rrect(0.07, 0.72, 0.25, 0.97, 0.05), rect(0.13, 0.67, 0.19, 0.73))
    S(cv, tk, hgrad('#e0e6ec', '#8a949e', 0.07, 0.25), 0.02, 0.7, 0.35, 0.55)
    cv.over('#ffffff', tk * np.clip((noise(cv.rng, 40, 2) - 0.5) * 3, 0, 1) * 0.55)
    S(cv, rot(ellp(0.25, 0.68, 0.035, 0.012), -40, 0.25, 0.68), '#b8c0c8', 0.004, 0.6, 0.2, 0.5)
    S(cv, union(ring(0.07, 0.8, 0.015, 0.03, 0.006), ring(0.25, 0.8, 0.015, 0.03, 0.006)), '#8a949e', 0.002, 0.5, 0.1, 0.5)
    steam(cv, 0.16, 0.66, 0.16, n=3, w=0.016, a=0.7, spread=0.02, col='#ffffff')
    cv.add('#ffffff', blur(poly([(0.13, 0.67), (0.07, 0.75), (0.04, 0.9), (0.1, 0.9), (0.13, 0.74)]), 0.02) * 0.35)
    return fin(cv)


# ============================================================== ZG 13. THE SECRETARY AND THE PROGRAM
@reg
def hz_zg_leave_the_room():
    cv = Canvas(8213)
    cv.fill(vgrad('#ddd2b6', '#b8ac90', 0.0, 0.76))
    cv.over(vgrad('#9a9a92', '#6e6e68', 0.76, 1.0), band(0.76, 1.1))
    cv.mul(band(0.76, 1.1) * lines([((XMIN, y), (XMAX, y)) for y in (0.8, 0.86, 0.94)] + [((0.5 + k * 0.1, 0.76), (0.5 + k * 0.3, 1.05)) for k in range(-6, 7)], 0.003), 0.15)
    # the computer cabinet with its tape reels and lamps
    cb = rect(0.05, 0.1, 0.33, 0.7)
    S(cv, cb, hgrad('#a8aeb2', '#7e8488', 0.05, 0.33), 0.01, 0.4, 0.4, 0.55)
    for (x, y) in ((0.12, 0.2), (0.26, 0.2)):
        S(cv, ell(x, y, 0.05), '#d8dcdc', 0.008, 0.5, 0.15, 0.5)
        cv.over('#3a3a3a', ring(x, y, 0.032, 0.032, 0.012) * 0.8)
        S(cv, ell(x, y, 0.012), '#5a5e62', 0.003, 0.5, 0, 0.45)
    rng = np.random.default_rng(33)
    cv.add('#ffe080', ells([(0.09 + 0.022 * i, 0.32 + 0.025 * j, 0.005, 0.005) for i in range(10) for j in range(3) if rng.random() < 0.5]) * 0.9)
    cv.mul(cb * lines([((0.08, y), (0.3, y)) for y in np.arange(0.44, 0.68, 0.02)], 0.003), 0.3)
    # the doorway and the professor in it
    S(cv, sub(rect(0.68, 0.1, 0.94, 0.8), rect(0.7, 0.12, 0.92, 0.8)), '#7a5432', 0.006, 0.3, 0.35, 0.5)
    cv.over(vgrad('#f2eee2', '#d8d2c0', 0.12, 0.8), rect(0.7, 0.12, 0.92, 0.8))
    S(cv, poly([(0.92, 0.12), (1.02, 0.08), (1.02, 0.86), (0.92, 0.8)]), '#9a7448', 0.008, 0.3, 0.3, 0.5)
    pf = person(cv, 0.81, 0.8, 0.6, d=-1, cloth='#2a2a34', skin=SK['fair'], arms=([(-0.1, -0.5), (-0.09, -0.38)], [(0.1, -0.5), (0.13, -0.6)]),
                legs='stand', legc='#2a2a34', shoe='#141010', coll='tie', expr='surprise', hair='short', hairc='#1e1610', look=(1, 0.2))
    glasses(cv, pf['head'][0], pf['head'][1], pf['hr'], d=-1, kind='round')
    # the teletype with its paper rising and curling
    S(cv, rects([(0.15, 0.68, 0.17, 0.92), (0.38, 0.68, 0.4, 0.92)]), '#5a5e62', 0.003, 0.4, 0.3, 0.5)
    tt = union(rect(0.12, 0.54, 0.43, 0.68), poly([(0.12, 0.6), (0.43, 0.6), (0.45, 0.68), (0.1, 0.68)]))
    S(cv, tt, vgrad('#e2dac4', '#b8ae94', 0.54, 0.68), 0.012, 0.4, 0.4, 0.55)
    cv.over('#5a5650', rects([(0.14 + 0.022 * i + 0.006 * j, 0.615 + 0.018 * j, 0.152 + 0.022 * i + 0.006 * j, 0.627 + 0.018 * j) for i in range(12) for j in range(3)]) * 0.9)
    pp = union(rect(0.17, 0.26, 0.37, 0.56), ellp(0.27, 0.26, 0.1, 0.03))
    S(cv, pp, '#f8f4e2', 0.004, 0.2, 0.3, 0.45)
    cv.mul(rect(0.17, 0.26, 0.37, 0.56) * band(0.26, 0.3), 0.15)
    stroke_rows(cv, 0.19, 0.3, 0.35, 0.54, 9, '#2a2a2a', 0.0028, 0.85, np.random.default_rng(34), caps=True)
    S(cv, rect(0.15, 0.53, 0.39, 0.56), '#3a3a3e', 0.004, 0.4, 0.2, 0.5)
    # the secretary, turning round to send her professor out
    sk = SK['fair']
    S(cv, union(rect(0.44, 0.71, 0.6, 0.74), rect(0.51, 0.74, 0.53, 0.9), rect(0.46, 0.88, 0.58, 0.9)), '#4a4e52', 0.004, 0.4, 0.3, 0.5)
    sc = seated(cv, 0.52, 0.72, 0.6, d=-1, lean=0.04, arms=([(-0.12, -0.6), (-0.2, -0.76)], [(0.12, -0.46), (0.22, -0.5)]), cloth='#d88aa0',
                skin=sk, legc=sk, shoe='#3a2a2a', robe=[(-0.12, -0.42), (0.12, -0.42), (0.26, -0.3), (0.24, -0.12), (-0.1, -0.2)], robec='#6a6a70',
                face=1, expr='intent', hair='long', hairc='#5a3a24', look=(1, 0))
    cv.over('#f6f0f2', sc['mask'] * ells([(0.52, y, 0.004, 0.004) for y in np.arange(0.55, 0.68, 0.03)]) * 0.9)
    hx_, hy_ = sc['hands'][0]
    S(cv, union(*[ellp(hx_ + 0.004 * k, hy_ - 0.02, 0.004, 0.012, 8 * (k - 1.5)) for k in range(-2, 2)]), sk, 0.002, 0.2, 0, 0.45, 0.003)
    return fin(cv)


# ============================================================== ZG 14. THE TRANSLATOR THAT WOKE UP FLUENT
@reg
def hz_zg_overnight_fluent():
    cv = Canvas(8214)
    cv.fill(vgrad('#161c30', '#0c0f1a', 0.0, 1.0))
    # the window on the night city
    wn = rect(0.1, 0.06, 0.9, 0.52)
    cv.over(vgrad('#0e1838', '#2e3a6a', 0.06, 0.52), wn)
    rng = np.random.default_rng(35)
    for (x0, x1, top, c) in ((0.1, 0.24, 0.24, '#1a2038'), (0.22, 0.34, 0.12, '#22284a'), (0.36, 0.46, 0.3, '#1a2038'), (0.46, 0.6, 0.18, '#262c50'),
                             (0.62, 0.72, 0.1, '#1e2444'), (0.72, 0.9, 0.26, '#1a2038')):
        bm = rect(x0, top, x1, 0.53) * wn
        cv.over(c, bm)
        cv.add('#ffd890', bm * rects([(x, y, x + 0.008, y + 0.008) for x in np.arange(x0 + 0.01, x1 - 0.01, 0.018) for y in np.arange(top + 0.02, 0.52, 0.025) if rng.random() < 0.35]) * 0.8)
    cv.add('#ff3a2a', ell(0.67, 0.095, 0.006) * 0.9)
    cv.glow(ell(0.67, 0.095, 0.006), '#ff5040', 0.02, 0.6)
    S(cv, sub(rect(0.08, 0.04, 0.92, 0.54), wn), '#2a2e3a', 0.006, 0.3, 0.3, 0.5)
    S(cv, wn * rect(0.495, 0.06, 0.505, 0.52), '#2a2e3a', 0.002, 0.3, 0.1, 0.4)
    # the desk, the books, the laptop
    S(cv, rect(XMIN - 0.1, 0.62, XMAX + 0.1, 1.1), vgrad('#4a3628', '#22180e', 0.62, 1.0), 0.006, 0.3, 0.4, 0.5)
    lp = poly([(0.4, 0.34), (0.74, 0.35), (0.73, 0.64), (0.41, 0.64)])
    S(cv, lp, '#3a3e46', 0.006, 0.5, 0.35, 0.55)
    sc = poly([(0.42, 0.36), (0.72, 0.37), (0.71, 0.62), (0.43, 0.62)])
    cv.over('#eef2f8', sc)
    stroke_rows(cv, 0.445, 0.39, 0.565, 0.6, 9, '#3a4a6a', 0.0025, 0.8, np.random.default_rng(36))
    cv.over('#2a2a3a', rects([(x, y, x + 0.009, y + 0.009) for x in np.arange(0.59, 0.7, 0.014) for y in np.arange(0.39, 0.6, 0.022)]) * 0.75)
    cv.glow(sc, '#c8dcff', 0.12, 0.45)
    S(cv, poly([(0.38, 0.64), (0.76, 0.64), (0.8, 0.7), (0.34, 0.7)]), '#5a5e66', 0.005, 0.5, 0.3, 0.5)
    S(cv, poly([(0.06, 0.7), (0.2, 0.68), (0.33, 0.7), (0.33, 0.76), (0.2, 0.74), (0.06, 0.76)]), '#f2ead6', 0.004, 0.2, 0.3, 0.45)
    cv.over('#6a5a48', lines([((0.2, 0.68), (0.2, 0.74))], 0.003))
    scribble(cv, 0.08, 0.705, 0.18, 0.745, 4, '#6a5a4a', 0.002, 0.7, np.random.default_rng(37))
    scribble(cv, 0.22, 0.705, 0.31, 0.745, 4, '#6a5a4a', 0.002, 0.7, np.random.default_rng(38))
    S(cv, rect(0.8, 0.5, 0.86, 0.68), '#b8282a', 0.006, 0.4, 0.3, 0.5)
    S(cv, rect(0.86, 0.47, 0.91, 0.68), '#2a4a8a', 0.006, 0.4, 0.3, 0.5)
    cv.over('#f4ecd8', rects([(0.81, 0.53, 0.85, 0.545), (0.87, 0.5, 0.9, 0.515)]) * 0.85)
    S(cv, union(rect(0.78, 0.74, 0.84, 0.82), ellp(0.81, 0.82, 0.03, 0.008)), '#e8e2d6', 0.006, 0.4, 0.3, 0.5)
    steam(cv, 0.81, 0.73, 0.08, n=2, w=0.008, a=0.35, spread=0.015, col='#c8c8d0')
    # the man reading over his laptop, seen from behind
    mn = person(cv, 0.22, 1.25, 0.9, d=1, cloth='#4a4a52', skin=SK['fair'], arms=([(0.12, -0.52), (0.2, -0.5)], [(0.16, -0.52), (0.26, -0.5)]),
                legs=None, expr='calm', hair='short', hairc='#2a2a2a')
    hx, hy = mn['head']
    hr = mn['hr']
    back_head(cv, hx, hy, hr, SK['fair'], '#2e2e30')
    cv.over('#9a9a98', ellp(hx, hy - 0.1 * hr, hr * 1.06, hr * 1.0) * band(-1, hy + 0.66 * hr) * np.clip((noise(cv.rng, 120, 1) - 0.55) * 4, 0, 1) * 0.7)
    cv.over('#141414', line([(hx + 0.95 * hr, hy - 0.05 * hr), (hx + 1.3 * hr, hy - 0.05 * hr)], 0.004))
    rim(cv, union(mn['mask'], mn['hm']), '#b8ccff', 1, -0.3, 0.6, 0.008)
    return fin(cv)


# ============================================================== ZG 15. THE BALLOON THAT DID NOT FLY
def reindeer(cv, x, base, s, d=1, col='#5a4636'):
    f = lambda u: x + d * u * s
    y = lambda v: base - v * s
    m = union(ellp(f(0.0), y(0.55), s * 0.35, s * 0.17), lines([((f(u), y(0.45)), (f(u), y(0.0))) for u in (-0.25, -0.15, 0.18, 0.27)], s * 0.06),
              sline([(f(0.25), y(0.6)), (f(0.4), y(0.8)), (f(0.5), y(0.78))], s * 0.12))
    cv.over(col, m)
    cv.over('#efe8dc', ellp(f(0.22), y(0.6), s * 0.1, s * 0.08) * m * 0.7)
    cv.over(col, union(sline([(f(0.38), y(0.86)), (f(0.3), y(1.05)), (f(0.18), y(1.12))], s * 0.03), sline([(f(0.42), y(0.86)), (f(0.46), y(1.06)), (f(0.38), y(1.18))], s * 0.03)))


@reg
def hz_zg_balloon_grounded():
    cv = Canvas(8215)
    cv.fill(vgrad('#4e86c8', '#dcecf6', 0.0, 0.48))
    rg = spoly([(0.5, 0.46), (0.62, 0.38), (0.76, 0.33), (0.9, 0.32), (1.1, 0.34), (1.1, 0.5), (0.5, 0.5)], 5)
    S(cv, rg, vgrad('#eef4fa', '#c4d4e2', 0.32, 0.5), 0.02, 0.2, 0.0, 0.3)
    for (x, b, s) in ((0.67, 0.37, 0.045), (0.73, 0.352, 0.042), (0.8, 0.338, 0.046), (0.88, 0.334, 0.04)):
        reindeer(cv, x, b, s, d=-1 if x > 0.76 else 1)
    hl = K.hills(cv, 0.45, '#e8f0f6', 0.03, seed_scale=3, soft=1.2)
    cv.over(vgrad('#f4f8fc', '#b8c8d8', 0.42, 0.56), hl)
    # the hangar
    hg = rect(0.02, 0.3, 0.34, 0.6)
    S(cv, hg, vgrad('#d8dce0', '#a8b0b8', 0.3, 0.6), 0.008, 0.3, 0.35, 0.5)
    S(cv, poly([(0.0, 0.31), (0.18, 0.24), (0.36, 0.31)]), '#f4f8fc', 0.006, 0.3, 0.2, 0.45)
    cv.over('#3a4048', rect(0.08, 0.38, 0.28, 0.6))
    cv.mul(hg * lines([((x, 0.3), (x, 0.38)) for x in np.arange(0.04, 0.34, 0.03)], 0.003), 0.2)
    sg = band(0.55, 1.1)
    cv.over(vgrad('#f4f8fc', '#c4d4e4', 0.55, 1.0), sg)
    cv.mul(sg * np.clip((noise(cv.rng, 12, 2) - 0.5) * 2, 0, 1), 0.08)
    # the tall white balloon, half filled, on its launch vehicle
    bub = ellp(0.47, 0.16, 0.1, 0.1)
    col_ = spoly([(0.4, 0.2), (0.54, 0.2), (0.5, 0.36), (0.485, 0.52), (0.475, 0.6), (0.465, 0.6), (0.455, 0.52), (0.44, 0.36)], 5)
    S(cv, union(bub, col_), hgrad('#ffffff', '#c8d0d8', 0.37, 0.57), 0.03, 0.4, 0.3, 0.5)
    cv.mul(union(bub, col_) * lines([((0.47 + 0.03 * k, 0.06), (0.47 + 0.004 * k, 0.6)) for k in range(-3, 4)], 0.003), 0.12)
    S(cv, union(rect(0.4, 0.58, 0.56, 0.64), rects([(0.42, 0.64, 0.44, 0.66), (0.52, 0.64, 0.54, 0.66)])), '#d86a2a', 0.006, 0.4, 0.35, 0.5)
    S(cv, rect(0.56, 0.54, 0.64, 0.62), '#e8eaee', 0.006, 0.4, 0.35, 0.5)
    cv.over('#3a4a6a', rect(0.57, 0.555, 0.63, 0.575) * 0.8)
    for x in (0.555, 0.645):
        S(cv, union(ellp(x, 0.545, 0.012, 0.004, 20), ellp(x, 0.545, 0.012, 0.004, -20)), '#4a4e56', 0.002, 0.4, 0.1, 0.45)
    sil(cv, [(0.36, 0.63), (0.39, 0.635), (0.68, 0.64)], 0.1, '#d8602a')
    # the Saami with their letter
    for (x, s, c, hc, e) in ((0.66, 0.6, '#2a4aa8', '#2a4aa8', 'stern'), (0.84, 0.64, '#2448a0', '#c82a2a', 'calm')):
        sm = person(cv, x, 0.97, s, d=-1, cloth=c, skin=SK['fair'], arms=([(-0.1, -0.5), (-0.08, -0.38)], [(0.13, -0.56), (0.2, -0.62)]) if x < 0.7 else 'down',
                    legs='stand', robe='skirt', legc='#2a2a3a', shoe='#8a5a3a', expr=e, hair='short' if x < 0.7 else 'bun', hairc='#4a3020', look=(1, 0))
        mk = sm['mask']
        cv.over('#d82a2a', mk * band(0.97 - 0.13 * s, 0.97 - 0.09 * s) * 0.95)
        cv.over('#f0c040', mk * band(0.97 - 0.15 * s, 0.97 - 0.13 * s) * 0.95)
        cv.over('#d82a2a', mk * band(0.97 - 0.66 * s, 0.97 - 0.62 * s) * 0.9)
        hx, hy = sm['head']
        hr = sm['hr']
        if x < 0.7:
            S(cv, union(ellp(hx, hy - 0.55 * hr, 1.0 * hr, 0.5 * hr) * band(-1, hy - 0.4 * hr), poly([(hx - 0.7 * hr, hy - 0.8 * hr), (hx - 1.4 * hr, hy - 1.6 * hr),
                                                                                                        (hx + 1.4 * hr, hy - 1.6 * hr), (hx + 0.7 * hr, hy - 0.8 * hr)])),
              '#2a4aa8', hr * 0.15, 0.3, 0.1, 0.5)
            cv.over('#d82a2a', band(hy - 0.75 * hr, hy - 0.5 * hr) * ell(hx, hy - 0.6 * hr, 1.05 * hr, 0.4 * hr))
            pl = rot(rect(0.52, 0.56, 0.58, 0.63), 8, 0.55, 0.6)
            S(cv, pl, '#fbf8f0', 0.003, 0.2, 0.25, 0.45)
            scribble(cv, 0.53, 0.575, 0.57, 0.615, 3, '#4a4a5a', 0.0018, 0.6, np.random.default_rng(39))
            hand(cv, 0.565, 0.615, 0.014, SK['fair'])
        else:
            S(cv, ellp(hx, hy - 0.5 * hr, 1.12 * hr, 0.75 * hr) * band(-1, hy - 0.1 * hr), '#c82a2a', hr * 0.2, 0.3, 0.1, 0.5)
            cv.over('#f0c040', band(hy - 0.2 * hr, hy - 0.08 * hr) * ell(hx, hy - 0.3 * hr, 1.14 * hr, 0.6 * hr))
    return fin(cv)


# ============================================================== ZG 16. A TOWER GROWN FROM MUSHROOMS
@reg
def hz_zg_mushroom_tower():
    cv = Canvas(8216)
    cv.fill(vgrad('#2a7ad8', '#c8e4fa', 0.0, 0.4))
    # the courtyard walls: concrete above, warm brick below
    S(cv, rect(XMIN - 0.1, 0.3, XMAX + 0.1, 0.36), '#c8c4bc', 0.004, 0.2, 0.3, 0.45)
    bw = rect(XMIN - 0.1, 0.36, XMAX + 0.1, 0.64)
    S(cv, bw, vgrad('#c07858', '#9a5a40', 0.36, 0.64), 0.004, 0.2, 0.3, 0.45)
    bricks(cv, bw, bw=0.04, bh=0.016, mort='#7a4a34', a=0.3, var=0.1)
    cv.over(vgrad('#e2d6ba', '#bcae90', 0.64, 1.0), band(0.64, 1.1))
    cv.mul(band(0.64, 1.1) * np.clip((noise(cv.rng, 60, 1) - 0.4), 0, 1), 0.25)
    # the long shade of the tower
    cv.mul(blur(poly([(0.36, 0.84), (0.7, 0.84), (1.1, 0.95), (1.1, 1.1), (0.5, 1.1)]), 0.01), 0.3)
    # three merging cylinders of grown bricks, silver at the top
    for (x0, x1, top, flare) in ((0.29, 0.47, 0.18, 0.025), (0.55, 0.71, 0.24, 0.022), (0.4, 0.6, 0.1, 0.03)):
        cx_ = (x0 + x1) / 2
        rx = (x1 - x0) / 2
        cm = union(poly([(x0, 0.84), (x0 - flare * 0.3, 0.5), (x0 - flare, top + 0.02), (x1 + flare, top + 0.02), (x1 + flare * 0.3, 0.5), (x1, 0.84)]),
                   ellp(cx_, 0.84, rx, 0.02))
        S(cv, cm, hgrad('#f8f4ea', '#b8b0a0', x0, x1 + 0.02), 0.02, 0.2, 0.3, 0.5)
        lump = np.clip((noise(cv.rng, 70, 2) - 0.5) * 2.5, 0, 1)
        cv.mul(cm * lump, 0.12)
        bricks(cv, cm, bw=0.034, bh=0.024, mort='#8a8270', a=0.35, var=0.06)
        sv = cm * band(top - 0.02, top + 0.06)
        cv.over(vgrad('#ffffff', '#8a9aac', top, top + 0.06), sv)
        cv.add('#ffffff', sv * hmask(x0, x0 + 0.03) * (1 - hmask(x0 + 0.03, x0 + 0.06)) * 0.6)
        S(cv, ring(cx_, top + 0.02, rx + flare, 0.018, 0.008), '#d8e0e8', 0.003, 0.8, 0.1, 0.45)
        cv.over('#3a3630', ellp(cx_, top + 0.02, rx + flare - 0.008, 0.012))
    S(cv, union(rect(0.44, 0.7, 0.5, 0.84), ellp(0.47, 0.7, 0.03, 0.025)), '#2a2620', 0.006, 0.2, 0, 0.5, depth=-1)
    # people resting in its shade
    sk = [SK['fair'], SK['brown'], SK['olive'], SK['tan']]
    from icons_r4_qa import sitting
    sitting(cv, 0.68, 0.9, 0.36, -1, '#3aa0c8', sk[1], arms='knees', legc='#3a3a4a', shoe='#e8e8e8', expr='bliss', hair='short', hairc='#1a1410')
    sitting(cv, 0.82, 0.92, 0.34, -1, '#f0c040', sk[0], arms='clasp', legc=sk[0], shoe='#c83a3a', expr='happy', hair='bun', hairc='#a8602a')
    lie = body(cv, (0.63, 0.97), (0.78, 0.98), 0.36, d=-1, arms=([(0.58, 0.95), (0.55, 0.92)], None), legs=([(0.86, 0.975), (0.95, 0.98)], [(0.86, 0.96), (0.94, 0.97)]),
               cloth='#d84a6a', skin=sk[2], legc='#4a5a8a', shoe='#2a2a2a', head=(0.585, 0.955))
    hd(cv, 0.585, 0.955, 0.033, sk[2], d=0, expr='sleep', hair='short', hairc='#2a1a10')
    person(cv, 0.2, 0.92, 0.5, d=1, cloth='#5a9a5a', skin=sk[3], arms=([(-0.1, -0.5), (-0.09, -0.38)], [(0.12, -0.56), (0.2, -0.64)]), legs='stand',
           legc='#c8b890', shoe='#4a3a2a', expr='wonder', hair='short', hairc='#2a1a10', look=(0.6, -1))
    # inset: one fuzzy grown brick, close up
    ix, iy, ir = 0.82, 0.2, 0.12
    disc = ell(ix, iy, ir)
    cv.mul(blur(shift(disc, 0.008, 0.012), 0.01), 0.4)
    cv.over('#5a4a3a', disc)
    br = disc * blur(rrect(ix - 0.08, iy - 0.05, ix + 0.08, iy + 0.06, 0.02), 0.006)
    cv.over('#f2eee4', br)
    cv.add('#ffffff', br * np.clip((noise(cv.rng, 160, 1) - 0.5) * 3, 0, 1) * 0.5)
    rng = np.random.default_rng(41)
    cv.over('#c8a060', br * lines([((ix - 0.07 + 0.14 * rng.random(), iy - 0.04 + 0.08 * rng.random()), (ix - 0.07 + 0.14 * rng.random(), iy - 0.04 + 0.08 * rng.random())) for _ in range(14)], 0.004) * 0.6)
    S(cv, ring(ix, iy, ir, ir, 0.008), '#d8c8a0', 0.003, 0.5, 0.1, 0.55)
    return fin(cv)


# ============================================================== ZG 17. WIRES THAT HELP REMEMBER
@reg
def hz_zg_memory_code():
    cv = Canvas(8217)
    cv.fill(vgrad('#e8f0f4', '#c8d6e0', 0.0, 0.7))
    cv.over(vgrad('#b8c4cc', '#8a98a2', 0.7, 1.0), band(0.7, 1.1))
    # the glass window into the monitoring room
    gw = rect(0.46, 0.1, 0.94, 0.5)
    cv.over(vgrad('#3a4a5a', '#2a3440', 0.1, 0.5), gw)
    for (x, c) in ((0.6, '#5aff7a'), (0.73, '#ffb84a'), (0.86, '#5aff7a')):
        sc = rect(x - 0.055, 0.2, x + 0.055, 0.29)
        S(cv, sc, '#0e1418', 0.004, 0.3, 0.2, 0.5)
        pts = [(x - 0.05 + 0.1 * t, 0.245 + 0.02 * math.sin(t * 25 + x * 10) * (0.5 + 0.5 * math.sin(t * 7))) for t in np.linspace(0, 1, 40)]
        cv.over(c, line(pts, 0.003) * sc)
        cv.glow(line(pts, 0.003) * sc, c, 0.01, 0.6)
    S(cv, rect(0.48, 0.38, 0.94, 0.41), '#6a7480', 0.004, 0.3, 0.3, 0.5)
    rs = seated(cv, 0.72, 0.5, 0.4, d=-1, legs=False, arms=([(0.1, -0.44), (0.16, -0.5)], [(0.12, -0.46), (0.18, -0.52)]), cloth='#f4f6f8',
                skin=SK['olive'], expr='intent', hair='bun', hairc='#2a1a10', look=(1, -0.3))
    back_head(cv, rs['head'][0], rs['head'][1], rs['hr'], SK['olive'], '#2a1a10', 'bun')
    cv.add('#c8e0f0', gw * 0.12)
    cv.add('#ffffff', gw * lines([((0.6, 0.1), (0.5, 0.5)), ((0.66, 0.1), (0.56, 0.5)), ((0.86, 0.1), (0.78, 0.5))], 0.01) * 0.18)
    S(cv, sub(rect(0.44, 0.08, 0.96, 0.52), gw), '#dfe6ea', 0.006, 0.3, 0.35, 0.5)
    # the cable stand
    S(cv, union(rect(0.6, 0.52, 0.61, 0.86), rect(0.55, 0.52, 0.66, 0.6), ellp(0.605, 0.87, 0.05, 0.012)), '#9aa4ac', 0.004, 0.5, 0.35, 0.5)
    cv.add('#5aff7a', ells([(0.57 + 0.02 * k, 0.56, 0.004, 0.004) for k in range(4)]))
    # the bed and the patient with the bandaged head
    S(cv, rect(0.02, 0.4, 0.06, 0.92), '#c8d0d6', 0.004, 0.5, 0.3, 0.5)
    S(cv, rrect(0.04, 0.64, 0.58, 0.9, 0.03), '#f4f6f8', 0.02, 0.2, 0.35, 0.5)
    S(cv, rrect(0.06, 0.48, 0.2, 0.64, 0.04), '#ffffff', 0.02, 0.2, 0.25, 0.5)
    sk = SK['tan']
    pt = body(cv, (0.24, 0.52), (0.26, 0.7), 0.5, d=1, arms=([(0.3, 0.64), (0.37, 0.62)], [(0.32, 0.65), (0.39, 0.63)]), legs=(None, None),
              cloth='#a8c8e0', skin=sk, head=(0.24, 0.45), sleeve=0.45)
    S(cv, poly([(0.2, 0.72), (0.58, 0.68), (0.58, 0.86), (0.2, 0.86)]), '#e8eef2', 0.02, 0.2, 0.25, 0.5)
    cv.mul(poly([(0.2, 0.72), (0.58, 0.68), (0.58, 0.86), (0.2, 0.86)]) * lines([((0.25, 0.73), (0.55, 0.76)), ((0.3, 0.78), (0.56, 0.8))], 0.004), 0.12)
    hd(cv, 0.24, 0.45, 0.05, sk, d=1, expr='wonder', hair='short', hairc='#2a1a10', look=(1, 0.6))
    bd_ = ellp(0.235, 0.425, 0.055, 0.045) * band(-1, 0.44)
    S(cv, bd_, '#ffffff', 0.01, 0.3, 0.1, 0.5)
    cv.mul(bd_ * lines([((0.18, 0.41), (0.29, 0.43)), ((0.18, 0.425), (0.29, 0.445))], 0.003), 0.15)
    for k, c in enumerate(('#d83a3a', '#3a6ad8', '#e8b030', '#3ab05a')):
        S(cv, sline([(0.23 + 0.01 * k, 0.385), (0.3 + 0.03 * k, 0.3 - 0.01 * k), (0.48, 0.36 + 0.02 * k), (0.56, 0.54 + 0.01 * k)], 0.0035), c, 0.001, 0.4, 0.1, 0.35, 0.003)
    # the tablet showing a picture to remember
    tb = poly([(0.34, 0.56), (0.45, 0.555), (0.455, 0.64), (0.345, 0.645)])
    S(cv, tb, '#2a2e34', 0.004, 0.5, 0.3, 0.5)
    pic = poly([(0.35, 0.567), (0.443, 0.563), (0.447, 0.633), (0.353, 0.637)])
    cv.over('#8ac8f0', pic)
    cv.over('#6ab04a', pic * band(0.61, 0.7))
    S(cv, pic * union(rect(0.38, 0.59, 0.42, 0.62), poly([(0.375, 0.592), (0.4, 0.572), (0.425, 0.592)])), '#d84a3a', 0.002, 0.3, 0, 0.3, 0.003)
    cv.over('#ffe060', pic * ell(0.435, 0.578, 0.007))
    for hp in pt['hands']:
        if hp:
            hand(cv, hp[0], hp[1], 0.013, sk)
    return fin(cv)


# ============================================================== ZG 18. TORTOISES FOR A COOLER SWAMP
def tortoise(cv, x, y, s, d=1, col='#6a4a2a'):
    f = lambda u: x + d * u * s
    g = lambda v: y - v * s
    legs = union(ellp(f(-0.55), g(-0.25), s * 0.12, s * 0.08), ellp(f(0.5), g(-0.3), s * 0.13, s * 0.08, 20 * d), ellp(f(-0.3), g(-0.32), s * 0.1, s * 0.07),
                 ellp(f(0.3), g(-0.34), s * 0.1, s * 0.07))
    S(cv, legs, '#5a4a3a', s * 0.04, 0.3, 0.3, 0.5)
    hd_ = union(ellp(f(0.86), g(0.0), s * 0.16, s * 0.11), ellp(f(0.7), g(-0.02), s * 0.13, s * 0.1))
    S(cv, hd_, '#6a5a48', s * 0.05, 0.3, 0.2, 0.5)
    cv.over(INK, ell(f(0.9), g(0.04), s * 0.025))
    sh = union(ellp(f(0.0), g(0.08), s * 0.7, s * 0.38) * band(-1, g(-0.12)), ellp(f(0.0), g(-0.12), s * 0.7, s * 0.08))
    S(cv, sh, rgrad(f(-0.15), g(0.25), s * 0.8, '#8a6a42', '#4a3420'), s * 0.12, 0.4, 0.35, 0.55)
    cv.mul(sh * lines([((f(-0.25), g(0.4)), (f(-0.32), g(-0.1))), ((f(0.2), g(0.42)), (f(0.27), g(-0.1))), ((f(-0.6), g(0.12)), (f(0.62), g(0.14)))], 0.004), 0.35)
    tg = rect(min(f(-0.32), f(-0.1)), g(0.44), max(f(-0.32), f(-0.1)), g(0.32))
    S(cv, tg, '#5a5e66', s * 0.03, 0.5, 0.2, 0.5)
    S(cv, sline([(f(-0.28), g(0.43)), (f(-0.4), g(0.8)), (f(-0.5), g(1.0))], s * 0.02), '#1e1e22', 0.001, 0.3, 0.1, 0.4, 0.003)
    return sh


@reg
def hz_zg_cool_swamps():
    cv = Canvas(8218)
    cv.fill(vgrad('#b4bcc0', '#e4e8e6', 0.0, 0.46))
    # paperbarks: pale peeling trunks with thin crowns
    for (x, top, w, lean) in ((0.12, 0.02, 0.035, 0.01), (0.34, 0.06, 0.03, -0.02), (0.56, 0.0, 0.04, 0.02), (0.76, 0.08, 0.03, -0.01), (0.92, 0.03, 0.035, 0.0)):
        cv.over('#9aa88a', blur(ells([(x + lean + 0.06 * math.cos(a), top + 0.05 + 0.04 * math.sin(a), 0.07, 0.04) for a in np.linspace(0, 6.28, 6)]), 0.01) * 0.75)
        tm = poly([(x - w, 0.66), (x - w * 0.6 + lean, top + 0.06), (x + w * 0.6 + lean, top + 0.06), (x + w, 0.66)])
        S(cv, tm, hgrad('#f2ece0', '#bcb2a0', x - w, x + w), 0.01, 0.2, 0.25, 0.5)
        cv.mul(tm * np.clip((noise(cv.rng, 50, 2) - 0.55) * 3, 0, 1), 0.35)
    # tea-coloured water among the reeds
    wt = poly([(0.3, 0.6), (XMAX + 0.1, 0.56), (XMAX + 0.1, 1.1), (0.55, 1.1), (0.5, 0.9), (0.36, 0.72)])
    cv.over(vgrad('#5a3a1e', '#24160a', 0.56, 1.0), wt)
    cv.add('#e8e0d0', wt * lines([((x, 0.62), (x + 0.004, 0.86)) for x in (0.56, 0.76, 0.92)], 0.02) * 0.12)
    cv.add('#ffffff', wt * union(*[ring(0.62 + 0.1 * k, 0.8 + 0.04 * k, 0.04, 0.008, 0.002) for k in range(3)]) * 0.3)
    bank = sub(band(0.58, 1.1), wt)
    cv.over(vgrad('#6a7a4a', '#4a3a24', 0.58, 1.0), bank)
    rng = np.random.default_rng(42)
    rd = Z()
    for x in np.arange(0.3, 1.0, 0.035):
        if rng.random() < 0.6:
            b = 0.6 + 0.06 * rng.random()
            rd = union(rd, line([(x, b), (x + 0.012 * (rng.random() - 0.5), b - 0.06 - 0.06 * rng.random())], 0.005))
    S(cv, rd, '#6a9a3a', 0.002, 0.2, 0.1, 0.35, 0.003)
    # the carry box and clipboard on the bank
    S(cv, rect(0.04, 0.8, 0.16, 0.9), '#e8e4d8', 0.008, 0.3, 0.35, 0.5)
    cv.mul(rect(0.04, 0.8, 0.16, 0.9) * ells([(0.06 + 0.02 * i, 0.835, 0.004, 0.004) for i in range(5)]), 0.5)
    S(cv, rot(rect(0.14, 0.82, 0.2, 0.9), -12, 0.17, 0.86), '#8a6a42', 0.004, 0.3, 0.3, 0.5)
    cv.over('#f4f0e6', rot(rect(0.148, 0.83, 0.192, 0.892), -12, 0.17, 0.86))
    # the keeper kneeling, hands opened to let the tortoise go
    sk = SK['fair']
    rs = kneel(cv, 0.29, 0.97, 0.62, d=1, bow=0.1, arms=([(0.14, -0.38), (0.25, -0.2)], [(0.18, -0.4), (0.28, -0.16)]), cloth='#5a7a4a', skin=sk,
               legc='#a8946a', shoe='#4a3a2a', sleeve=0.6, expr='happy', hair='short', hairc='#8a5a2a', hat='broad', hatc='#8a6a44', hat_trim='#5a4a34',
               look=(1, 0.8))
    cv.mul(blur(ellp(0.6, 0.905, 0.1, 0.018), 0.008), 0.35)
    tortoise(cv, 0.6, 0.865, 0.14, d=1)
    return fin(cv)


# ============================================================== END OF SCENES


def _sheets(keys=None):
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    allk = list(ICONS)
    groups = []
    for pre in ('hz_zf_', 'hz_zg_'):
        ks = [k for k in allk if k.startswith(pre)]
        for i in range(0, len(ks), 8):
            groups.append(ks[i:i + 8])
    outs = []
    for n, g in enumerate(groups):
        if keys is not None and not any(k in keys for k in g):
            continue
        ks = [k for k in g if os.path.exists(os.path.join(here, 'out', 'event', k + '.png'))]
        if not ks:
            continue
        sh = Image.new('RGB', (4 * 264 + 8, 2 * 280 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ks):
            im = Image.open(os.path.join(here, 'out', 'event', k + '.png')).convert('RGB')
            x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
            sh.paste(im, (x, y))
            d.text((x, y + 260), k[:40], fill=(220, 220, 220))
        p = os.path.join(here, 'out', 'r8_stories_b_event_%d.png' % (n + 1))
        sh.save(p)
        outs.append(p)
        print(p)
    return outs


if __name__ == '__main__':
    import time
    if len(sys.argv) > 1 and sys.argv[1] == 'sheets':
        _sheets()
    elif _P.MODE == 'event':
        from multiprocessing import Pool
        from sheet import _work
        here = os.path.dirname(os.path.abspath(__file__))
        keys = [k for k in sys.argv[1:] if k in ICONS] or list(ICONS)
        t0 = time.time()
        with Pool(min(2, len(keys))) as p:
            res = p.map(_work, [('icons_r8_stories_b', k, os.path.join(here, 'out')) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('ok %d errors %d  %.0f s' % (sum(1 for k, e in res if not e), sum(1 for k, e in res if e), time.time() - t0))
        _sheets(keys)
    else:
        print('use PAINT_MODE=event')
    print('S8B_RENDER_DONE')
