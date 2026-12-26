"""Horizons round 8 "Crescendo" - story-event pictures (256 px, `event` mode) for batches ZD and ZE.

Thirty true episodes from sport, art, theatre, literature, inns, optics, chemistry, mining, roads and flight, each
told as one moment with people in it: the Lydian famine games, the fresco cut out of a Spartan wall, the noise under
the philosopher's window, the puppet showman at the banquet, the boy who wept at the reading, the merchants' house on
the canal, Eclipse far ahead of the field, the laundry list on the stone, the masque quarrel, the boy in the cherry
tree, the royal dip, tennis on an oscilloscope, the curved screen, the portrait signed with a formula, the crypt
sealed for six thousand years; the water poured before the sledge, the straight smoke, fire and vinegar, fire from
the sun, the burning kite, the secret doublet lens, the Gonesse balloon, Rebecca's daughters, Drake's well, the
bullet train on television, the first airline seat, the pale blue dot, the nanocar race, the station that is never
empty and the craters of the artists on Mercury.

Real people in these stories are drawn as generic figures, small, from behind or turned away - never a likeness.
People come from `person()` (icons_r7_za) and `body()` / `hd()` (icons_r4_qa); horses from icons_r4_qz.

Render:   PAINT_MODE=event python icons_r8_stories_a.py [ids]   -> out/event/<id>.png, sheets out/r8_stories_a_event_<n>.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sag, sparkles, jar
from icons_r4_qa import (rp, arcpts, ellp, cr, spoly, sline, partial, motion, drop_m, steam, body, hd, glasses,
                         arm_draw, sitting, astro, helmet, dog_run, edge_m, EXPR, INK)
from icons_r7_za import SK, person, cap, collar, hand, scribble, tint, Lp, candle, flamelet, basket
from icons_r4_qz import horse as qz_horse

EXPR.setdefault('weep', ('closed', 'worry', 'frown'))
EXPR.setdefault('glare', ('lid', 'angry', 'flat'))
EXPR.setdefault('wince', ('squeeze', 'worry', 'frown'))

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== small helpers
def S(cv, m, col, bv=0.008, gl=0.25, sh=0.3, ol=0.5, ow=0.006, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow)


def D(cv, m, col, bv=0.004, gl=0.2, ol=0.45, ow=0.005):
    """Detail sitting on another shape: no drop shadow."""
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=0, outline=ol, ow=ow)


def texture(cv, m, k=0.12, scale=20):
    n = noise(cv.rng, scale, 2)
    cv.img = np.clip(cv.img * (1 + (m * k * (n - 0.5) * 2)[..., None]), 0, 1)


def bricks(cv, m, y0, y1, h, w, k=0.25, lw=0.003):
    rows = np.arange(y0, y1 + 1e-6, h)
    segs = [((XMIN - 0.1, y), (XMAX + 0.1, y)) for y in rows]
    for i, y in enumerate(rows[:-1]):
        off = (w / 2.0) * (i % 2)
        segs += [((x + off, y), (x + off, y + h)) for x in np.arange(XMIN - 0.1, XMAX + 0.1, w)]
    cv.mul(lines(segs, lw) * m, k)


def puff(cv, pts, col='#ffffff', a=0.8, soft=0.01):
    """Soft cloud of overlapping discs [(x, y, r), ...]."""
    m = ells([(x, y, r, r * 0.85) for (x, y, r) in pts], soft=1.0)
    m = blur(m, soft)
    cv.over(col, np.clip(m * 1.3, 0, 1) * a)
    return m


def back_head(cv, x, y, r, hairc, skin, hair='short', tilt=0.0, sh=0.2, lit=None):
    """Head seen from behind: hair over the crown, ears and nape showing."""
    if hair == 'long':
        lm = spoly([(x - r * 1.02, y - r * 0.2), (x - r * 1.1, y + r * 1.2), (x - r * 0.7, y + r * 1.9), (x + r * 0.7, y + r * 1.9),
                    (x + r * 1.1, y + r * 1.2), (x + r * 1.02, y - r * 0.2)], 4)
        cv.shape(lm, hairc, bevel=r * 0.3, gloss=0.3, shadow=sh, outline=0.45, ow=0.004)
    ears = union(ellp(x - r * 0.97, y + r * 0.12, r * 0.2, r * 0.3, tilt), ellp(x + r * 0.97, y + r * 0.12, r * 0.2, r * 0.3, tilt))
    if hair != 'long':
        cv.shape(ears, skin, bevel=r * 0.12, gloss=0.2, shadow=sh * 0.5, outline=0.45, ow=0.004)
    hm = ellp(x, y, r, r * 1.06, tilt)
    cv.shape(hm, skin, bevel=r * 0.4, gloss=0.2, shadow=sh, outline=0.5, ow=0.005)
    if hair == 'bald':
        hc = hm * np.clip((YN - (y - r * 0.05)) / (r * 0.2), 0, 1) * np.clip(((y + r * 0.72) - YN) / (r * 0.15), 0, 1)
    elif hair == 'bun':
        hc = union(hm * np.clip(((y + r * 0.7) - YN) / (r * 0.12), 0, 1), ell(x, y - r * 0.55, r * 0.42, r * 0.36))
    elif hair == 'long':
        hc = hm
    elif hair:
        hc = hm * np.clip(((y + r * 0.62) - YN) / (r * 0.12), 0, 1)
    else:
        hc = None
    if hc is not None:
        cv.shape(hc, hairc, bevel=r * 0.3, gloss=0.35, shadow=0, outline=0.35, ow=0.004)
    if lit is not None:
        rim(cv, hm, lit[0], lit[1], lit[2], lit[3], 0.006)
    return hm


def back_fig(cv, x, base, s, coat, hairc='#2a1a10', skin=None, hair='short', arms=None, sw=0.32, hat=None, hatc='#2a2a2e',
             lit=None, tilt=0.0, aw=0.08, sh=0.3, hand_c=None):
    """Half figure seen from behind (audiences, players): torso from the shoulders down to `base`, head, optional arms
    given as absolute joint lists from each shoulder [[elbow, hand], [elbow, hand]] (None = not drawn)."""
    skin = skin or SK['fair']
    r = s * 0.1
    hy = base - s * 0.8
    sy = base - s * 0.64
    W = sw * s
    sl, sr = (x - W * 0.42, sy + s * 0.02), (x + W * 0.42, sy + s * 0.02)
    if arms:
        for i, a in enumerate(arms):
            if a:
                st = sl if i == 0 else sr
                arm_draw(cv, [st] + list(a), s, hand_c or skin, coat, sleeve=0.75, aw=aw, sh=sh * 0.6)
    tor = union(poly([(x - W / 2, sy + s * 0.05), (x + W / 2, sy + s * 0.05), (x + W * 0.46, base + 0.05), (x - W * 0.46, base + 0.05)]),
                ell(x, sy + s * 0.05, W / 2, s * 0.08))
    cv.shape(tor, coat, bevel=s * 0.04, gloss=0.2, shadow=sh, outline=0.5, ow=0.006)
    cv.shape(rect(x - s * 0.04, hy + r * 0.6, x + s * 0.04, sy + s * 0.01), skin, bevel=s * 0.015, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    hm = back_head(cv, x, hy, r, hairc, skin, hair, tilt, sh * 0.6, lit)
    if hat:
        cap(cv, x, hy, r, hat, hatc, 0, tilt)
    if lit is not None:
        rim(cv, tor, lit[0], lit[1], lit[2], lit[3], 0.006)
    return union(tor, hm)


def note_m(x, y, s, flag=True):
    """A musical note (head, stem, flag) - a symbol, not a letter."""
    m = union(ellp(x, y, s * 0.55, s * 0.4, -25), line([(x + s * 0.48, y - s * 0.1), (x + s * 0.48, y - s * 1.9)], s * 0.18))
    if flag:
        m = union(m, sline([(x + s * 0.48, y - s * 1.9), (x + s * 0.95, y - s * 1.35), (x + s * 0.9, y - s * 0.95)], s * 0.18))
    return m


def wreath(cv, hx, hy, hr, d=1, col='#5a8a3a'):
    lv = Z()
    for k in range(11):
        a = math.radians(180 + 180 * k / 10.0)
        x, y = hx + 1.02 * hr * math.cos(a), hy - hr * 0.25 + 0.5 * hr * math.sin(a)
        lv = union(lv, ellp(x, y, hr * 0.26, hr * 0.12, math.degrees(a) + (35 if k % 2 else -35)))
    cv.shape(lv, col, bevel=hr * 0.08, gloss=0.4, shadow=0.15, outline=0.45, ow=0.004)


def flame_m(x, y, s, lean=0.0):
    """Teardrop flame with its foot at (x, y), height ~ s."""
    return poly(cr([(x - s * 0.32, y), (x - s * 0.28 + lean * s * 0.2, y - s * 0.45), (x + lean * s * 0.5, y - s), (x + s * 0.28 + lean * s * 0.2, y - s * 0.45),
                    (x + s * 0.32, y)], 4, True), 0.8)


def fire(cv, x, y, s, n=5, rng=None, glow=0.8):
    rng = rng or np.random.default_rng(3)
    cv.glow(ell(x, y - s * 0.4, s * 0.9, s * 0.6), '#ff8a2a', s * 0.8, glow)
    for k in range(n):
        dx = (k - (n - 1) / 2.0) * s * 0.28
        h = s * (0.65 + 0.5 * rng.random()) * (1.0 - 0.25 * abs(k - (n - 1) / 2.0) / max(1, n / 2.0))
        m = flame_m(x + dx, y, h, (rng.random() - 0.5) * 0.6)
        cv.shape(m, '#ff7a1e', bevel=h * 0.2, gloss=0.4, shadow=0, outline=0.15)
        cv.over('#ffd25a', flame_m(x + dx, y, h * 0.62) * 0.9)
        cv.over('#fff6d0', flame_m(x + dx, y, h * 0.3) * 0.8)


def bonfire(cv, x, y, w, h, seed=0, glow=1.0):
    """A big wood fire: many irregular leaning tongues in layers (red rim, orange, yellow, white core) and sparks."""
    rng = np.random.default_rng(seed)
    cv.glow(ellp(x, y - h * 0.4, w * 0.55, h * 0.6), '#ff7a20', h * 0.5, glow)
    n = int(w / 0.04) + 3
    tongues = []
    for i in range(n):
        tx = x - w / 2 + w * (i + 0.5) / n + (rng.random() - 0.5) * w / n
        th = h * (0.4 + 0.6 * rng.random()) * (1 - 0.55 * abs(tx - x) / (w / 2))
        tw = w / n * (1.3 + 0.7 * rng.random())
        tongues.append((tx, th, tw, (rng.random() - 0.5) * 0.9))
    for (col, k, a) in (('#c8301a', 1.0, 1.0), ('#ff7a1e', 0.82, 0.95), ('#ffc84a', 0.58, 0.95), ('#fff4c8', 0.3, 0.9)):
        m = Z()
        for (tx, th, tw, lean) in tongues:
            hh, ww = th * k, tw * (0.55 + 0.45 * k)
            pts = [(tx - ww / 2, y), (tx - ww * 0.4 + lean * hh * 0.15, y - hh * 0.42), (tx + lean * hh * 0.35, y - hh * 0.82),
                   (tx + lean * hh * 0.5, y - hh), (tx + ww * 0.28 + lean * hh * 0.22, y - hh * 0.5), (tx + ww / 2, y)]
            m = union(m, poly(cr(pts, 4, True), 0.8))
        if k == 1.0:
            cv.shape(m, col, bevel=0, gloss=0, shadow=0, outline=0.25, ow=0.004, grad=0)
        else:
            cv.over(col, blur(m, 0.002) * a)
    cv.over('#ffb040', ellp(x, y, w * 0.5, h * 0.07) * 0.9)
    sp = ells([(x + (rng.random() - 0.5) * w, y - h * (0.8 + 0.6 * rng.random()), 0.003, 0.003) for _ in range(14)], 1.0)
    cv.glow(sp, '#ffb040', 0.006, 0.8)
    cv.add('#fff0b0', sp)


def plank_lines(cv, m, x0, x1, y0, y1, n, k=0.3, vertical=False):
    if vertical:
        segs = [((x0 + (x1 - x0) * i / n, y0), (x0 + (x1 - x0) * i / n, y1)) for i in range(1, n)]
    else:
        segs = [((x0, y0 + (y1 - y0) * i / n), (x1, y0 + (y1 - y0) * i / n)) for i in range(1, n)]
    cv.mul(lines(segs, 0.003) * m, k)


def wood_grain(cv, m, k=0.12, horiz=True):
    n = noise(cv.rng, 6, 2)
    g = np.sin(((YN if horiz else XN) * 160 + n * 9))
    cv.mul(m * np.clip(g, 0, 1) * k, 1.0)


def wheel_m(cx, cy, r, spokes=8, w=None, ry=None):
    ry = ry or r
    w = w or r * 0.14
    m = ring(cx, cy, r - w / 2, ry - w / 2, w)
    ls = [((cx, cy), (cx + (r - w / 2) * math.cos(2 * math.pi * k / spokes), cy + (ry - w / 2) * math.sin(2 * math.pi * k / spokes))) for k in range(spokes)]
    return union(m, lines(ls, w * 0.45), ell(cx, cy, r * 0.18, ry * 0.18))


# ====================================================================================== ZD
# ============================================================== ZD 1. GAMES AGAINST HUNGER
def bone_m(x, y, s, ang=0.0):
    """Knucklebone (astragalus): a pinched lump."""
    return union(ellp(x - s * 0.45, y, s * 0.5, s * 0.42, ang), ellp(x + s * 0.45, y, s * 0.5, s * 0.42, ang), ellp(x, y, s * 0.42, s * 0.3, ang))


@reg
def hz_zd_games_against_hunger():
    cv = Canvas(8101)
    cv.fill(vgrad('#b4c8d2', '#efe2c0', 0.0, 0.34))
    cv.add('#fff8e0', rmask(0.82, 0.04, 0.6) ** 2 * 0.6)
    prof = lambda x: 0.305 - 0.075 * math.exp(-((x - 0.18) / 0.2) ** 2) - 0.012 * math.sin(x * 9.0)
    xs = np.linspace(XMIN - 0.1, XMAX + 0.1, 40)
    hill = poly([(XMIN - 0.1, 0.4)] + [(x, prof(x)) for x in xs] + [(XMAX + 0.1, 0.4)])
    cv.shape(hill, vgrad('#c8b08a', '#a89070', 0.22, 0.34), bevel=0.01, gloss=0.05, shadow=0, outline=0.25)
    for (x0, w, h) in ((0.05, 0.05, 0.045), (0.11, 0.06, 0.07), (0.18, 0.05, 0.055), (0.24, 0.06, 0.04), (0.31, 0.04, 0.03)):
        yb = prof(x0 + w / 2) + 0.012
        hm_ = rect(x0, yb - h, x0 + w, yb)
        cv.shape(hm_, '#dcc6a0', bevel=0.004, gloss=0.1, shadow=0.15, outline=0.35, ow=0.004)
        cv.mul(hm_ * rect(x0 + w * 0.68, yb - h, x0 + w, yb), 0.18)
        cv.over('#4a3424', rect(x0 + w * 0.3, yb - h * 0.6, x0 + w * 0.45, yb - h * 0.35) * 0.8)
    # mud-brick wall of the square
    wall = band(0.33, 0.64)
    cv.shape(wall, vgrad('#caa070', '#b0855a', 0.33, 0.64), bevel=0.01, gloss=0.1, shadow=0, outline=0.4)
    bricks(cv, wall, 0.345, 0.64, 0.036, 0.085, 0.2)
    texture(cv, wall, 0.18, 18)
    cv.shape(band(0.315, 0.347), '#a8835a', bevel=0.006, gloss=0.15, shadow=0.3, outline=0.45)
    door = union(rect(0.07, 0.43, 0.19, 0.64), ell(0.13, 0.43, 0.06, 0.04))
    cv.shape(door, '#3a2618', bevel=0.012, depth=-1, gloss=0.05, shadow=0, outline=0.5)
    # ground
    gm = band(0.64, 1.1)
    cv.over(vgrad('#d9b98a', '#a87e4c', 0.64, 1.0), gm)
    texture(cv, gm, 0.16, 26)
    cv.mul(gm * vmask(0.7, 0.64), 0.28)
    # empty grain jars against the wall
    for (x, h, w, c) in ((0.74, 0.22, 0.12, '#b46c3c'), (0.86, 0.25, 0.13, '#a8623a'), (0.98, 0.21, 0.12, '#b8744a')):
        m = jar(x, 0.67, h, w)
        cv.shape(m, c, bevel=0.02, gloss=0.3, shadow=0.35, outline=0.5)
        cv.over(darken(c, 0.35), m * ring(x, 0.67 - h * 0.48, w * 0.44, h * 0.09, 0.005) * 0.6)
        cv.over('#1e120a', ell(x, 0.67 - h * 0.985, w * 0.19, h * 0.03) * 0.95)
    lj = rot(jar(0.86, 0.84, 0.19, 0.11), 90, 0.86, 0.745)
    cv.shape(lj, '#bc7a4c', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over('#1e120a', ell(0.772, 0.745, 0.008, 0.02) * 0.95)
    # the second child jumping (behind)
    k2 = person(cv, 0.36, 0.83, 0.27, d=1, cloth='#8c6a46', skin=SK['tan'], arms=([(0.02, -0.82), (0.06, -0.98)], [(0.12, -0.8), (0.16, -0.96)]),
                legs=([(-0.08, -0.2), (-0.14, -0.06)], [(0.08, -0.22), (0.04, -0.06)]), robe='tunic', expr='laugh', hair='short', hairc='#2a1a10',
                look=(0.6, -1))
    # child who threw the ball
    k1 = person(cv, 0.21, 0.86, 0.36, d=1, cloth='#a26a3a', skin=SK['olive'], arms=([(0.06, -0.8), (0.13, -0.93)], [(0.13, -0.78), (0.21, -0.9)]),
                legs='walk', robe='tunic', expr='grin', hair='tousled', hairc='#1e1410', look=(1, -1))
    # old man reaching for it
    om = person(cv, 0.53, 0.83, 0.5, d=-1, cloth='#7c7c4a', skin=SK['tan'], arms=([(-0.02, -0.82), (0.03, -0.97)], [(0.1, -0.8), (0.09, -0.97)]),
                legs='wide', robe='long', expr='delight', hair='bald', hairc='#e2dcd2', beard='long', beardc='#ece6dc', look=(1, -1), shoe='#5a4030')
    # the ball, the one bright thing
    trail = arcpts(0.38, 0.42, 0.16, 0.25, 200, 285, 16)
    cv.add('#fff4d0', lines([(trail[i], trail[i + 1]) for i in range(0, 15, 2)], 0.006) * 0.75)
    bm = ell(0.47, 0.17, 0.034)
    cv.glow(bm, '#ffd890', 0.035, 0.6)
    S(cv, bm, '#e2442a', bv=0.016, gl=0.6, sh=0.15, ol=0.55)
    cv.over('#f6eedc', bm * union(arc(0.47, 0.17, 0.034, 0.012, 0, 360, 0.005), arc(0.47, 0.17, 0.012, 0.034, 0, 360, 0.005)) * 0.9)
    motion(cv, [arcpts(0.47, 0.17, 0.05, 0.05, 110, 160, 6), arcpts(0.47, 0.17, 0.065, 0.065, 115, 150, 6)], '#ffffff', 0.004, 0.7)
    # knucklebone players squatting over a mat
    mat = ell(0.75, 0.94, 0.17, 0.036)
    S(cv, mat, '#8a4a34', bv=0.006, gl=0.1, sh=0.3, ol=0.45)
    cv.over('#c89a5a', mat * union(ring(0.75, 0.94, 0.13, 0.026, 0.005), ring(0.75, 0.94, 0.08, 0.016, 0.004)) * 0.7)
    sitting(cv, 0.6, 0.995, 0.5, 1, '#6e6a40', SK['tan'], arms=([(0.66, 0.85), (0.71, 0.87)], [(0.68, 0.83), (0.745, 0.905)]), legc=SK['tan'],
            expr='grin', hair='short', hairc='#2a1a10', beard='full', beardc='#2a1a10', look=(1, 1))
    sitting(cv, 0.895, 0.995, 0.5, -1, '#8a7458', SK['olive'], arms=([(0.84, 0.86), (0.8, 0.88)], [(0.82, 0.8), (0.79, 0.73)]), legc=SK['olive'],
            expr='surprise', hair='short', hairc='#3a2618', beard='short', beardc='#3a2618', look=(1, 1))
    for (x, y, a) in ((0.71, 0.935, 10), (0.755, 0.95, -30), (0.79, 0.93, 40)):
        D(cv, bone_m(x, y, 0.012, a), '#efe4c8', bv=0.004, gl=0.4)
    dice = rot(rect(0.74, 0.915, 0.758, 0.933), 18, 0.749, 0.924)
    S(cv, dice, '#f6f0e2', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    cv.over('#1e1410', ells([(0.745, 0.921, 0.0022, 0.0022), (0.753, 0.928, 0.0022, 0.0022)]))
    d2 = rot(rect(0.776, 0.72, 0.792, 0.736), -20, 0.784, 0.728)
    S(cv, d2, '#f6f0e2', bv=0.004, gl=0.4, sh=0.2, ol=0.55)
    cv.over('#1e1410', ell(0.784, 0.728, 0.0025))
    return fin(cv)


# ============================================================== ZD 2. A WALL IN A CRATE
@reg
def hz_zd_wall_in_a_crate():
    cv = Canvas(8102)
    cv.fill(vgrad('#5f9ad0', '#d8e8ee', 0.0, 0.42))
    # the Greek colonnade behind
    cv.over(vgrad('#a89a84', '#7e705e', 0.19, 0.6), band(0.19, 0.6))
    cv.shape(band(0.085, 0.125), '#efe6d2', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.45)
    fr = band(0.122, 0.19)
    cv.shape(fr, '#e6dac2', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.45)
    cv.over('#5a6a8a', fr * rects([(x, 0.13, x + 0.03, 0.185) for x in np.arange(XMIN, XMAX, 0.1)]) * 0.75)
    for x in np.arange(XMIN + 0.04, XMAX, 0.15):
        sh_ = rect(x - 0.026, 0.19, x + 0.026, 0.6)
        cv.shape(sh_, hgrad('#fbf6ea', '#c8bca4', x - 0.026, x + 0.028), bevel=0.014, gloss=0.3, shadow=0.35, outline=0.5)
        cv.mul(rects([(x - 0.012 + k * 0.011, 0.21, x - 0.009 + k * 0.011, 0.59) for k in range(3)]), 0.07)
        cv.shape(rect(x - 0.036, 0.185, x + 0.036, 0.205), '#f2eadc', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.45)
    cv.shape(band(0.6, 0.64), '#e2d6be', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.45)
    gm = band(0.64, 1.1)
    cv.over(vgrad('#cdb894', '#a48c68', 0.64, 1.0), gm)
    texture(cv, gm, 0.14, 24)
    # hoist: A-frame of rough timber with a pulley
    for (p0, p1) in (((0.1, 0.95), (0.465, 0.075)), ((0.86, 0.95), (0.495, 0.075))):
        S(cv, line([p0, p1], 0.026), '#8a6038', bv=0.01, gl=0.25, sh=0.35, ol=0.55)
    S(cv, line([(0.43, 0.085), (0.53, 0.085)], 0.024), '#7a5432', bv=0.008, gl=0.25, sh=0.3, ol=0.55)
    pw = wheel_m(0.48, 0.115, 0.024, 6)
    S(cv, pw, '#6a4a2c', bv=0.005, gl=0.3, sh=0.2, ol=0.55)
    # crate back (inside)
    cv.shape(poly([(0.25, 0.6), (0.71, 0.6), (0.69, 0.64), (0.27, 0.64)]), '#5a3e24', bevel=0.004, gloss=0.1, shadow=0, outline=0.5)
    # ropes to the sling and down to the hauler
    rope = '#d8c08a'
    S(cv, union(line([(0.48, 0.14), (0.48, 0.255)], 0.006), line([(0.48, 0.255), (0.34, 0.31)], 0.005), line([(0.48, 0.255), (0.62, 0.31)], 0.005)),
      rope, bv=0.002, gl=0.3, sh=0.25, ol=0.5)
    S(cv, line([(0.458, 0.12), (0.2, 0.62)], 0.0065), rope, bv=0.002, gl=0.3, sh=0.25, ol=0.5)
    # the slab of wall with its painting
    slab_pts = [(0.33, 0.31), (0.36, 0.296), (0.4, 0.305), (0.45, 0.29), (0.5, 0.302), (0.55, 0.288), (0.6, 0.3), (0.635, 0.31),
                (0.628, 0.4), (0.638, 0.5), (0.63, 0.6), (0.64, 0.7), (0.33, 0.7), (0.322, 0.6), (0.333, 0.5), (0.325, 0.4)]
    slab = rot(poly(slab_pts), -3, 0.48, 0.5)
    S(cv, slab, '#a2563a', bv=0.012, gl=0.15, sh=0.4, ol=0.6)
    bricks(cv, slab, 0.29, 0.7, 0.03, 0.07, 0.3)
    face = rot(rect(0.35, 0.33, 0.615, 0.7), -3, 0.48, 0.5)
    cv.shape(face, '#c0482c', bevel=0.004, gloss=0.15, shadow=0, outline=0.45, ow=0.004)
    texture(cv, face, 0.12, 30)
    inner = rot(rect(0.365, 0.345, 0.6, 0.7), -3, 0.48, 0.5)
    cv.over('#1e1410', sub(face, inner) * 0.85)
    cv.over('#d8a848', rot(band(0.62, 0.7), -3, 0.48, 0.5) * inner * 0.85)
    # painted figures: a warrior in Egyptian blue and a woman in white facing him
    fig1 = rot(union(ell(0.43, 0.42, 0.022), poly([(0.415, 0.44), (0.448, 0.44), (0.465, 0.62), (0.4, 0.62)]),
                     line([(0.448, 0.47), (0.49, 0.43)], 0.012), line([(0.47, 0.36), (0.455, 0.64)], 0.005)), -3, 0.48, 0.5)
    cv.shape(fig1 * inner, '#2a5ab0', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    fig2 = rot(union(ell(0.54, 0.43, 0.02), poly([(0.527, 0.45), (0.556, 0.45), (0.575, 0.63), (0.51, 0.63)]),
                     line([(0.53, 0.48), (0.5, 0.45)], 0.011)), -3, 0.48, 0.5)
    cv.shape(fig2 * inner, '#f2ead8', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    cv.over('#1e1410', rot(ells([(0.43, 0.41, 0.022, 0.012), (0.54, 0.42, 0.02, 0.011)]), -3, 0.48, 0.5) * inner * 0.9)
    # crate front, raw timber
    cf = poly([(0.24, 0.64), (0.72, 0.64), (0.71, 0.93), (0.25, 0.93)])
    S(cv, cf, vgrad('#d6b07a', '#a8804c', 0.64, 0.93), bv=0.008, gl=0.2, sh=0.45, ol=0.55)
    plank_lines(cv, cf, 0.24, 0.72, 0.64, 0.93, 5, 0.35)
    wood_grain(cv, cf, 0.1)
    for x in (0.25, 0.7):
        D(cv, rect(x, 0.64, x + 0.025, 0.93), '#b88c58', bv=0.004, gl=0.25)
    D(cv, poly([(0.26, 0.65), (0.69, 0.91), (0.67, 0.92), (0.24, 0.66)]), '#bc905a', bv=0.004, gl=0.25)
    straw = Z()
    for x in np.arange(0.26, 0.71, 0.018):
        straw = union(straw, line([(x, 0.645), (x + 0.012 * math.sin(x * 50), 0.615)], 0.004))
    cv.over('#e8c860', straw * 0.9)
    # the hauler on the rope (left)
    hl = person(cv, 0.15, 0.96, 0.56, d=1, cloth='#9a6a3a', skin=SK['tan'], lean=-0.08,
                arms=([(0.02, -0.5), (0.09, -0.6)], [(0.06, -0.52), (0.1, -0.64)]), legs=([(0.06, -0.18), (0.12, 0.0)], [(-0.08, -0.17), (-0.12, 0.0)]),
                robe='tunic', expr='strain', hair='short', hairc='#2a1a10', beard='short', beardc='#2a1a10')
    # workman steadying the slab (right)
    person(cv, 0.73, 0.96, 0.56, d=-1, cloth='#c8b88a', skin=SK['olive'], arms=([(0.08, -0.62), (0.15, -0.72)], [(0.1, -0.56), (0.17, -0.62)]),
           legs='walk', robe='tunic', expr='strain', hair='short', hairc='#2a1a10', look=(1, 0))
    # the Roman envoy in his toga, hands clasped
    ev = person(cv, 0.875, 0.92, 0.5, d=-1, cloth='#f4f0e6', skin=SK['fair'], arms='fold', legs='stand', robe='long', expr='calm',
                hair='short', hairc='#3a2a1c', look=(1, -0.4), shoe='#5a2a1a')
    drape = poly(Lp(0.875, 0.92, 0.5, -1, [(-0.12, -0.66), (0.05, -0.62), (0.13, -0.3), (0.06, -0.1), (-0.05, -0.32)]))
    cv.shape(drape, '#ece6d8', bevel=0.01, gloss=0.2, shadow=0.2, outline=0.5)
    cv.over('#7a2a6a', line(Lp(0.875, 0.92, 0.5, -1, [(0.05, -0.62), (0.13, -0.3), (0.06, -0.1)]), 0.008) * 0.95)
    return fin(cv)


# ============================================================== ZD 3. THE NOISE OF THE BATHS
def halter(cv, x, y, s, ang=0.0):
    """Ancient jumping weight (lead dumbbell-like haltere)."""
    m = union(ellp(x - s * 0.55, y, s * 0.42, s * 0.5, ang), ellp(x + s * 0.55, y, s * 0.42, s * 0.5, ang), ellp(x, y, s * 0.6, s * 0.18, ang))
    S(cv, m, '#5e6066', bv=s * 0.25, gl=0.5, sh=0.25, ol=0.55)


@reg
def hz_zd_noise_of_the_baths():
    cv = Canvas(8103)
    # upper storey: the philosopher's lodging
    cv.fill(vgrad('#d9aa6c', '#bf8a50', 0.0, 0.36))
    texture(cv, band(0.0, 0.36), 0.12, 16)
    win = rect(0.5, 0.075, 0.9, 0.33)
    cv.shape(sub(rect(0.48, 0.06, 0.92, 0.345), win), '#e8d2a8', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
    cv.over(rgrad(0.62, 0.2, 0.36, '#ffcf80', '#6a3a1c'), win)
    cv.over('#5a3a22', win * band(0.075, 0.11) * 0.6)
    # lamp on the desk
    S(cv, union(ell(0.85, 0.268, 0.022, 0.01), line([(0.86, 0.264), (0.885, 0.255)], 0.006)), '#c8a050', bv=0.004, gl=0.5, sh=0.2, ol=0.5)
    flamelet(cv, 0.885, 0.25, 0.012, 0.9)
    # philosopher holding his head in both hands
    ph = person(cv, 0.68, 0.5, 0.42, d=-1, cloth='#e8e0cc', skin=SK['fair'], arms=([(0.17, -0.62), (0.11, -0.8)], [(-0.1, -0.62), (-0.08, -0.8)]),
                legs=None, robe=None, expr='wince', hair='bald', hairc='#9a948a', beard='short', beardc='#a8a298', tilt=8)
    hx, hy = ph['head']
    hr = ph['hr']
    for (x, y) in ((hx - hr * 0.95, hy - hr * 0.2), (hx + hr * 0.95, hy - hr * 0.15)):
        hand(cv, x, y, hr * 0.42, SK['fair'])
    for k in range(3):
        motion(cv, [arcpts(hx, hy, hr * (1.5 + 0.35 * k), hr * (1.5 + 0.35 * k), 200 + 4 * k, 240 - 4 * k, 6),
                    arcpts(hx, hy, hr * (1.5 + 0.35 * k), hr * (1.5 + 0.35 * k), 300 + 4 * k, 340 - 4 * k, 6)], '#5a3010', 0.004, 0.5)
    desk = rect(0.5, 0.28, 0.9, 0.33)
    S(cv, desk, '#6a4426', bv=0.005, gl=0.2, sh=0.3, ol=0.5)
    sc = union(rect(0.54, 0.262, 0.62, 0.282), ell(0.54, 0.272, 0.008, 0.012), ell(0.62, 0.272, 0.008, 0.012))
    D(cv, sc, '#efe0b0', bv=0.004, gl=0.3)
    cv.shape(sub(rect(0.48, 0.06, 0.92, 0.345), win), '#e8d2a8', bevel=0.008, gloss=0.2, shadow=0, outline=0.5)
    # a shuttered window at the left
    sw_ = rect(0.12, 0.1, 0.3, 0.3)
    S(cv, sw_, '#5a6a4a', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    plank_lines(cv, sw_, 0.12, 0.3, 0.1, 0.3, 4, 0.35, vertical=True)
    # floor beam
    S(cv, band(0.345, 0.385), '#a8502e', bv=0.008, gl=0.25, sh=0.45, ol=0.55)
    cv.over('#7a3a20', band(0.345, 0.385) * rects([(x, 0.35, x + 0.02, 0.38) for x in np.arange(XMIN, XMAX, 0.07)]) * 0.5)
    # the bath hall: warm marble, arches
    hall = band(0.385, 0.74)
    cv.over(vgrad('#efe0c6', '#d4bc98', 0.385, 0.74), hall)
    veins = noise(cv.rng, 7, 3)
    cv.mul(hall * np.clip(1 - np.abs(np.sin(veins * 22)) * 6, 0, 1), 0.12)
    for x in (0.06, 0.38, 0.7, 1.02):
        ar = union(rect(x, 0.5, x + 0.2, 0.74), ell(x + 0.1, 0.5, 0.1, 0.085))
        cv.shape(ar, vgrad('#9a7a5c', '#6a5038', 0.42, 0.74), bevel=0.012, depth=-1, gloss=0.1, shadow=0, outline=0.45)
    fl = band(0.74, 1.1)
    cv.over(vgrad('#e2d2b4', '#b8a07a', 0.74, 1.0), fl)
    cv.over('#2a2a30', fl * union(band(0.755, 0.762), band(0.775, 0.779)) * 0.6)
    # the plunge pool (left front) with steam
    pool = poly([(XMIN - 0.1, 0.84), (0.38, 0.84), (0.33, 1.1), (XMIN - 0.1, 1.1)])
    S(cv, pool, vgrad('#7ac8c8', '#2a7a8a', 0.84, 1.0), bv=0.01, gl=0.5, sh=0.3, ol=0.5, depth=-1)
    cv.add('#ffffff', pool * np.clip(np.sin(XN * 90 + YN * 40), 0, 1) * 0.12)
    # ball player in the back, ball in the air
    person(cv, 0.42, 0.74, 0.3, d=1, cloth='#e6ddc6', skin=SK['tan'], sleeve=0, arms=([(0.04, -0.82), (0.08, -0.98)], [(0.12, -0.8), (0.16, -0.96)]),
           legs='walk', robe='tunic', expr='shout', hair='short', hairc='#2a1a10', look=(1, -1))
    bl = ell(0.52, 0.43, 0.018)
    S(cv, bl, '#e0b030', bv=0.008, gl=0.6, sh=0.2, ol=0.5)
    motion(cv, [[(0.495, 0.455), (0.475, 0.47)], [(0.5, 0.445), (0.485, 0.455)]], '#ffffff', 0.004, 0.8)
    # the muscle man with lead weights
    lm = person(cv, 0.2, 0.84, 0.5, d=1, cloth=SK['olive'], skin=SK['olive'], sleeve=0, sw=0.36, hw=0.24, aw=0.095, lw=0.105,
                arms=([(-0.14, -0.78), (-0.1, -0.98)], [(0.15, -0.78), (0.12, -0.98)]), legs='wide', expr='strain', hair='short', hairc='#1e1410',
                beard='short', beardc='#1e1410', blush=0.4)
    loin = poly(Lp(0.2, 0.84, 0.5, 1, [(-0.12, -0.4), (0.12, -0.4), (0.1, -0.27), (0.0, -0.22), (-0.1, -0.27)]))
    D(cv, loin, '#f2ecdc', bv=0.006, gl=0.2)
    for (x, y) in ((0.15, 0.35), (0.26, 0.35)):
        halter(cv, x, y, 0.03)
    motion(cv, [[(0.1, 0.33), (0.08, 0.36)], [(0.31, 0.33), (0.33, 0.36)]], '#5a3010', 0.004, 0.6)
    # masseur slapping a bather on the bench
    ms = person(cv, 0.63, 0.86, 0.48, d=-1, cloth='#c86a3a', skin=SK['tan'], arms=([(0.12, -0.6), (0.2, -0.5)], [(0.05, -0.82), (0.12, -0.94)]),
                legs=None, robe='tunic', expr='grin', hair='short', hairc='#2a1a10', look=(1, 1))
    bench = rect(0.4, 0.79, 0.76, 0.82)
    S(cv, bench, '#d8c8b0', bv=0.006, gl=0.3, sh=0.35, ol=0.55)
    S(cv, rects([(0.42, 0.82, 0.45, 0.9), (0.71, 0.82, 0.74, 0.9)]), '#c8b8a0', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    bt = spoly([(0.47, 0.76), (0.55, 0.745), (0.63, 0.755), (0.7, 0.765), (0.76, 0.775), (0.76, 0.795), (0.47, 0.795)], 4)
    S(cv, bt, SK['fair'], bv=0.012, gl=0.3, sh=0.2, ol=0.5)
    D(cv, rect(0.58, 0.762, 0.64, 0.795), '#f2ecdc', bv=0.004, gl=0.2)
    hd(cv, 0.455, 0.765, 0.026, SK['fair'], d=-1, expr='wince', hair='short', hairc='#5a3a22', tilt=-10)
    cv.add('#ffe0a0', star(0.56, 0.745, 0.03, 8, 0.45) * 0.7)
    hand(cv, 0.565, 0.737, 0.014, SK['tan'])
    motion(cv, [[(0.6, 0.66), (0.575, 0.715)], [(0.62, 0.67), (0.6, 0.72)]], '#5a3010', 0.004, 0.6)
    # sausage seller with his tray
    vd = person(cv, 0.86, 0.97, 0.56, d=-1, cloth='#5a7a4a', skin=SK['tan'], arms=([(-0.12, -0.62), (-0.08, -0.48)], [(0.1, -0.68), (0.15, -0.82)]),
                legs='stand', robe='tunic', expr='shout', hair='short', hairc='#2a1a10', beard='short', beardc='#2a1a10', look=(1, 0))
    tray = ell(0.77, 0.51, 0.08, 0.018)
    S(cv, tray, '#8a5a30', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    for (x, a) in ((0.73, 15), (0.76, -10), (0.79, 5)):
        D(cv, ellp(x, 0.495, 0.022, 0.007, a), '#8a3a1e', bv=0.005, gl=0.5)
    for x in (0.805, 0.825):
        D(cv, ell(x, 0.494, 0.011, 0.007), '#e8b860', bv=0.004, gl=0.4)
    steam(cv, 0.76, 0.48, 0.06, n=2, w=0.006, a=0.4, spread=0.02)
    # steam over the pool
    for (x, y, h) in ((0.08, 0.88, 0.32), (0.3, 0.88, 0.3)):
        steam(cv, x, y, h, n=3, w=0.018, a=0.7, spread=0.035, phase=x * 10)
    puff(cv, [(0.12, 0.86, 0.05), (0.26, 0.86, 0.045), (0.05, 0.83, 0.04), (0.33, 0.83, 0.03)], '#ffffff', 0.5, 0.015)
    return fin(cv)


# ============================================================== ZD 4. THE SHOWMAN WHO LIVES ON FOOLS
def puppet(cv, x, y, s):
    """Jointed wooden puppet dancing: returns the string anchor points (head, hands, knees)."""
    wood, joint = '#c8945a', '#7a4a26'
    hh = (x, y)
    neck = (x, y + s * 0.13)
    hip = (x + s * 0.02, y + s * 0.45)
    hand_l, hand_r = (x - s * 0.3, y + s * 0.02), (x + s * 0.32, y + s * 0.18)
    el_l, el_r = (x - s * 0.2, y + s * 0.2), (x + s * 0.2, y + s * 0.24)
    kn_l, kn_r = (x - s * 0.12, y + s * 0.62), (x + s * 0.2, y + s * 0.55)
    ft_l, ft_r = (x - s * 0.1, y + s * 0.85), (x + s * 0.3, y + s * 0.75)
    for seg in ((neck, el_l), (el_l, hand_l), (neck, el_r), (el_r, hand_r), (hip, kn_l), (kn_l, ft_l), (hip, kn_r), (kn_r, ft_r)):
        S(cv, line(list(seg), s * 0.07), wood, bv=s * 0.02, gl=0.35, sh=0.25, ol=0.55, ow=0.004)
    tor = ellp((neck[0] + hip[0]) / 2, (neck[1] + hip[1]) / 2 + s * 0.02, s * 0.1, s * 0.19, -4)
    S(cv, tor, '#b83a2a', bv=s * 0.04, gl=0.35, sh=0.25, ol=0.55, ow=0.004)
    for p in (el_l, el_r, kn_l, kn_r, hip):
        D(cv, ell(p[0], p[1], s * 0.04), joint, bv=0.003, gl=0.5, ol=0.4, ow=0.003)
    hm = ell(hh[0], hh[1], s * 0.1)
    S(cv, hm, wood, bv=s * 0.04, gl=0.4, sh=0.2, ol=0.55, ow=0.004)
    cv.over(INK, ells([(hh[0] - s * 0.035, hh[1] - s * 0.01, s * 0.012, s * 0.014), (hh[0] + s * 0.035, hh[1] - s * 0.01, s * 0.012, s * 0.014)]))
    cv.over(INK, arc(hh[0], hh[1] + s * 0.02, s * 0.04, s * 0.03, 20, 160, s * 0.012))
    D(cv, poly([(hh[0] - s * 0.09, hh[1] - s * 0.06), (hh[0] + s * 0.02, hh[1] - s * 0.24), (hh[0] + s * 0.09, hh[1] - s * 0.06)]), '#d8b040', bv=0.003, gl=0.4)
    return [(hh[0], hh[1] - s * 0.1), hand_l, hand_r, kn_l, kn_r]


@reg
def hz_zd_fools_are_my_living():
    cv = Canvas(8104)
    cv.fill(vgrad('#3a1a10', '#24110a', 0.0, 0.8))
    cv.over(vgrad('#7a3420', '#5a2616', 0.08, 0.3), band(0.08, 0.3))
    fz = band(0.3, 0.345)
    cv.shape(fz, '#c86a38', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.5)
    mp_ = []
    for x in np.arange(XMIN, XMAX, 0.06):
        mp_ += [((x, 0.335), (x, 0.31)), ((x, 0.31), (x + 0.04, 0.31)), ((x + 0.04, 0.31), (x + 0.04, 0.327)), ((x + 0.04, 0.327), (x + 0.02, 0.327))]
    cv.over('#1e100a', lines(mp_, 0.004) * fz * 0.9)
    cv.over(vgrad('#3e3a1e', '#2a2614', 0.345, 0.8), band(0.345, 0.8))
    fl = band(0.8, 1.1)
    cv.over(vgrad('#6a3018', '#3a1a0c', 0.8, 1.0), fl)
    cv.mul(fl * lines([((XMIN, y), (XMAX, y)) for y in (0.84, 0.9, 0.97)], 0.003), 0.3)
    # lampstand and lamp light
    S(cv, union(line([(0.6, 0.27), (0.6, 0.8)], 0.01), poly([(0.57, 0.8), (0.63, 0.8), (0.6, 0.76)])), '#a07a3a', bv=0.004, gl=0.5, sh=0.3, ol=0.5)
    S(cv, union(ell(0.6, 0.265, 0.03, 0.01), line([(0.61, 0.262), (0.64, 0.252)], 0.008)), '#c89a48', bv=0.004, gl=0.6, sh=0.2, ol=0.5)
    flamelet(cv, 0.642, 0.247, 0.018, 1.0)
    cv.add('#ffb050', rmask(0.62, 0.3, 0.7) ** 1.6 * 0.4)
    # the couch with two reclining guests
    cv.shape(rect(0.06, 0.6, 0.58, 0.64), '#5a3a1c', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.5)
    S(cv, rects([(0.08, 0.64, 0.105, 0.74), (0.53, 0.64, 0.555, 0.74)]), '#5a3a1c', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    for (x, cl, hc, bd) in ((0.17, '#e8dcc0', '#3a2414', 'full'), (0.39, '#5a7a9a', '#1e1410', 'short')):
        legs_m = spoly([(x - 0.12, 0.6), (x - 0.02, 0.565), (x + 0.08, 0.57), (x + 0.09, 0.6)], 4)
        S(cv, legs_m, darken(cl, 0.12), bv=0.012, gl=0.2, sh=0.25, ol=0.5)
        g = person(cv, x, 0.6, 0.42, d=1, cloth=cl, skin=SK['tan'], neck=(x + 0.055, 0.44), hip=(x + 0.04, 0.585),
                   arms=([(-0.06, -0.12), (0.05, -0.08)], [(0.2, -0.3), (0.27, -0.38)]), legs=None, expr='laugh', hair='short', hairc=hc,
                   beard=bd, beardc=hc, look=(1, 0))
        wreath(cv, g['head'][0], g['head'][1], g['hr'])
        cup = union(ell(x + 0.12, 0.43, 0.024, 0.007), poly([(x + 0.1, 0.43), (x + 0.14, 0.43), (x + 0.125, 0.448), (x + 0.115, 0.448)]))
        S(cv, cup, '#1e1410', bv=0.003, gl=0.5, sh=0.2, ol=0.45)
    cush = spoly([(0.07, 0.6), (0.08, 0.53), (0.13, 0.52), (0.14, 0.6)], 4)
    S(cv, cush, '#b8402a', bv=0.01, gl=0.3, sh=0.3, ol=0.5)
    # the flute girl (back, centre)
    fg = person(cv, 0.48, 0.82, 0.38, d=-1, cloth='#d8a040', skin=SK['fair'], arms=([(0.1, -0.56), (0.17, -0.66)], [(0.12, -0.6), (0.2, -0.7)]),
                legs=None, robe='long', expr='bliss', hair='bun', hairc='#2a1610')
    hx, hy = fg['head']
    S(cv, union(line([(hx - 0.02, hy + 0.02), (hx - 0.1, hy + 0.08)], 0.005), line([(hx - 0.02, hy + 0.02), (hx - 0.09, hy + 0.1)], 0.005)),
      '#e8d0a0', bv=0.002, gl=0.5, sh=0.2, ol=0.5)
    # the showman with his puppet
    anchors = puppet(cv, 0.4, 0.5, 0.3)
    bar0, bar1 = (0.36, 0.22), (0.5, 0.25)
    cv.add('#fff0c8', lines([(bar0, anchors[0]), (bar0, anchors[1]), (bar1, anchors[2]), (bar0, anchors[3]), (bar1, anchors[4])], 0.0025) * 0.8)
    sm = person(cv, 0.66, 0.98, 0.66, d=-1, cloth='#2a5a6a', skin=SK['olive'], arms=([(0.06, -0.5), (0.14, -0.42)], [(0.16, -0.86), (0.2, -1.1)]),
                legs='stand', robe='long', robec='#1e4250', expr='grin', hair='short', hairc='#1e1410', beard='short', beardc='#1e1410', look=(1, -1),
                shoe='#3a2414')
    S(cv, line([bar0, bar1], 0.012), '#8a5a2a', bv=0.004, gl=0.4, sh=0.2, ol=0.55)
    hand(cv, 0.53, 0.255, 0.016, SK['olive'])
    # the dancer (left front)
    dn = person(cv, 0.2, 0.99, 0.56, d=1, cloth='#d84a3a', skin=SK['fair'], lean=-0.03, arms=([(-0.12, -0.82), (-0.1, -1.0)], [(0.14, -0.84), (0.2, -1.0)]),
                legs=([(-0.06, -0.18), (-0.04, 0.0)], [(0.12, -0.2), (0.2, -0.1)]), robe=[(-0.12, -0.42), (0.12, -0.42), (0.28, -0.12), (0.08, -0.06), (-0.12, -0.1), (-0.24, -0.16)],
                expr='bliss', hair='long', hairc='#2a1610', tilt=-8)
    motion(cv, [arcpts(0.2, 0.86, 0.15, 0.05, 20, 160, 10), arcpts(0.2, 0.9, 0.17, 0.05, 30, 150, 10)], '#ffd8a0', 0.004, 0.6)
    # the jester laughing with his head thrown back
    jm = person(cv, 0.875, 1.0, 0.54, d=-1, cloth='#8a9a3a', skin=SK['fair'], arms=([(0.12, -0.5), (0.04, -0.4)], [(0.1, -0.48), (0.0, -0.38)]),
                legs='stand', robe='tunic', expr='laugh', hair='tousled', hairc='#6a3a1a', tilt=22, blush=0.5)
    motion(cv, [[(0.78, 0.4), (0.75, 0.37)], [(0.8, 0.37), (0.79, 0.33)], [(0.83, 0.36), (0.84, 0.32)]], '#ffe8b0', 0.004, 0.8)
    cv.add('#ffb860', rmask(0.62, 0.3, 0.4) ** 2 * 0.3)
    return fin(cv)


# ============================================================== ZD 5. THE BOY WHO WEPT
def olive_tree(cv, cx, base, w, h):
    tr = union(sline([(cx, base), (cx - 0.01, base - h * 0.4), (cx + 0.02, base - h * 0.6)], w * 0.12),
               sline([(cx, base - h * 0.4), (cx - w * 0.25, base - h * 0.7)], w * 0.07))
    S(cv, tr, '#6a5a44', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    cl = [(cx + w * dx, base - h * dy, w * r) for (dx, dy, r) in ((-0.3, 0.75, 0.28), (0.05, 0.85, 0.32), (0.32, 0.7, 0.26), (-0.05, 0.62, 0.22), (0.22, 0.95, 0.2))]
    m = ells([(x, y, r, r * 0.75) for (x, y, r) in cl])
    S(cv, m, '#7a8a5a', bv=0.02, gl=0.15, sh=0.3, ol=0.45)
    n = noise(cv.rng, 40, 1)
    cv.over('#a8b888', m * np.clip((n - 0.55) * 4, 0, 1) * 0.6)


@reg
def hz_zd_boy_who_wept():
    cv = Canvas(8105)
    cv.fill(vgrad('#6aa2d6', '#e6eef0', 0.0, 0.5))
    # the temple front
    ped = poly([(0.1, 0.17), (0.5, 0.085), (0.9, 0.17)])
    S(cv, ped, '#f4efe2', bv=0.008, gl=0.2, sh=0.3, ol=0.5)
    cv.mul(poly([(0.16, 0.162), (0.5, 0.1), (0.84, 0.162)]), 0.12)
    S(cv, rect(0.08, 0.17, 0.92, 0.225), '#f2ece0', bv=0.006, gl=0.2, sh=0.35, ol=0.5)
    cv.over('#6a7aa0', rects([(x, 0.18, x + 0.025, 0.215) for x in np.arange(0.1, 0.9, 0.07)]) * 0.6)
    cv.over(vgrad('#8a8070', '#5a5044', 0.225, 0.52), rect(0.1, 0.225, 0.9, 0.52))
    for x in np.linspace(0.14, 0.86, 6):
        S(cv, rect(x - 0.03, 0.225, x + 0.03, 0.52), hgrad('#fffaf0', '#cfc6b2', x - 0.03, x + 0.03), bv=0.014, gl=0.3, sh=0.3, ol=0.5)
        cv.mul(rects([(x - 0.014 + k * 0.012, 0.24, x - 0.011 + k * 0.012, 0.51) for k in range(3)]), 0.07)
    S(cv, rect(0.06, 0.52, 0.94, 0.55), '#ece4d4', bv=0.005, gl=0.2, sh=0.3, ol=0.5)
    S(cv, band(0.55, 0.585), '#e2d8c4', bv=0.005, gl=0.2, sh=0.3, ol=0.5)
    olive_tree(cv, 0.02, 0.6, 0.22, 0.4)
    olive_tree(cv, 0.99, 0.6, 0.22, 0.42)
    gm = band(0.585, 1.1)
    cv.over(vgrad('#d4c094', '#b09a6a', 0.585, 1.0), gm)
    texture(cv, gm, 0.12, 24)
    # the reader on his stone platform
    pl = rect(0.1, 0.66, 0.4, 0.74)
    S(cv, pl, '#d8ccb2', bv=0.008, gl=0.2, sh=0.4, ol=0.5)
    rd = person(cv, 0.24, 0.665, 0.42, d=1, cloth='#5a6a3a', skin=SK['tan'], arms=([(0.08, -0.5), (0.16, -0.56)], [(0.2, -0.5), (0.36, -0.53)]),
                legs='stand', robe='long', robec='#7a5a34', expr='shout', hair='short', hairc='#3a2a1c', beard='full', beardc='#3a2a1c', look=(1, -0.3))
    scr = union(poly([(0.31, 0.43), (0.395, 0.44), (0.4, 0.5), (0.32, 0.49)]), ell(0.31, 0.46, 0.008, 0.032), ell(0.4, 0.47, 0.008, 0.032),
                spoly([(0.32, 0.49), (0.36, 0.5), (0.37, 0.56), (0.35, 0.6), (0.33, 0.56)], 4))
    S(cv, scr, '#f2d04a', bv=0.006, gl=0.35, sh=0.3, ol=0.55)
    cv.over('#7a5a20', scr * lines([((0.325, 0.45 + 0.009 * k), (0.385, 0.455 + 0.009 * k)) for k in range(4)], 0.002) * 0.6)
    hand(cv, 0.31, 0.46, 0.012, SK['tan'])
    hand(cv, 0.4, 0.47, 0.012, SK['tan'])
    # the seated crowd, listening (right, mid-ground)
    rng = np.random.default_rng(15)
    cols = ['#8a6a4a', '#5a6a8a', '#a8803a', '#6a7a4a', '#9a5a3a', '#d8ccb4', '#4a5a6a']
    for i, x in enumerate(np.arange(0.47, 0.95, 0.078)):
        y, s = 0.655, 0.3
        c = cols[i % len(cols)]
        sk = [SK['tan'], SK['olive'], SK['fair'], SK['brown']][i % 4]
        r = s * 0.12
        S(cv, ellp(x, y + r * 1.9, r * 1.6, r * 1.4), c, bv=r * 0.4, gl=0.2, sh=0.25, ol=0.5)
        hd(cv, x - 0.004, y, r, sk, d=-1, expr=['awe', 'calm', 'serene', 'awe'][i % 4], hair=['short', 'bald', 'short', 'bun'][i % 4],
           hairc=['#2a1a10', '#8a8278', '#4a2a1a', '#1e1410'][i % 4], beard=('full' if i % 3 == 0 else None), beardc='#3a2a1a', look=(1, -0.3))
    # the boy in tears and his father (front)
    sitting(cv, 0.86, 1.0, 0.64, -1, '#a8603a', SK['tan'], arms=([(0.8, 0.86), (0.76, 0.82)], [(0.78, 0.77), (0.69, 0.755)]), legc=SK['tan'],
            expr='serene', hair='short', hairc='#2a1a10', beard='full', beardc='#2a1a10', look=(1, 0.7))
    sitting(cv, 0.64, 1.0, 0.5, -1, '#e8e0c8', SK['tan'], arms='clasp', legc=SK['tan'], expr='weep', hair='tousled', hairc='#2a1a10', blush=0.8)
    hx, hy, hr = 0.64 - 0.5 * 0.035, 1.0 - 0.5 * 0.6, 0.5 * 0.105
    cv.over('#bfe6ff', sline([(hx - hr * 0.5, hy + hr * 0.02), (hx - hr * 0.58, hy + hr * 0.35), (hx - hr * 0.55, hy + hr * 0.6)], hr * 0.12) * 0.8)
    tears = union(drop_m(hx - hr * 0.62, hy + hr * 0.8, 0.008), drop_m(hx - hr * 0.75, hy + hr * 1.35, 0.007), drop_m(hx - hr * 0.08, hy + hr * 0.45, 0.007),
                  drop_m(hx - hr * 0.2, hy + hr * 1.1, 0.006))
    S(cv, tears, '#9ad8ff', bv=0.004, gl=0.9, sh=0.1, ol=0.45, ow=0.003)
    hand(cv, 0.672, 0.755, 0.018, SK['tan'])
    return fin(cv)


# ============================================================== ZD 6. THE INN OF THE THREE PURSES
def barrel(cv, x, base, w, h, col='#9a6a3a'):
    m = union(rrect(x - w / 2, base - h, x + w / 2, base, w * 0.2), ellp(x, base - h / 2, w * 0.56, h * 0.45))
    S(cv, m, hgrad(lighten(col, 0.2), darken(col, 0.3), x - w / 2, x + w / 2), bv=w * 0.2, gl=0.3, sh=0.3, ol=0.5)
    cv.over('#3a3a3a', m * union(band(base - h * 0.86, base - h * 0.8), band(base - h * 0.2, base - h * 0.14)) * 0.8)
    return m


def purse_m(x, y, s):
    """A money purse: round pouch, gathered neck with a frill, two tie ends. Returns (bag, neck, ties) masks."""
    bag = spoly([(x - s * 0.42, y - s * 0.05), (x - s * 0.5, y + s * 0.3), (x - s * 0.3, y + s * 0.55), (x + s * 0.3, y + s * 0.55),
                 (x + s * 0.5, y + s * 0.3), (x + s * 0.42, y - s * 0.05), (x + s * 0.16, y - s * 0.2), (x - s * 0.16, y - s * 0.2)], 5)
    neck = union(ellp(x, y - s * 0.24, s * 0.2, s * 0.08),
                 poly([(x - s * 0.26, y - s * 0.44), (x - s * 0.1, y - s * 0.26), (x + s * 0.1, y - s * 0.26), (x + s * 0.26, y - s * 0.44), (x, y - s * 0.36)]))
    ties = union(sline([(x, y - s * 0.24), (x - s * 0.16, y - s * 0.1), (x - s * 0.22, y + s * 0.06)], s * 0.07),
                 sline([(x, y - s * 0.24), (x + s * 0.14, y - s * 0.08)], s * 0.07))
    return bag, neck, ties


def stepped_gable(x0, x1, y_eave, y_peak, n, bottom=1.1):
    """Crow-stepped gable house front: returns (mask, treads [(xa, xb, y)])."""
    cx = (x0 + x1) / 2.0
    run = (cx - x0) / (n + 0.5)
    rise = (y_eave - y_peak) / float(n)
    left = [(x0, bottom), (x0, y_eave)]
    treads = []
    for i in range(1, n + 1):
        xa, xb, y = x0 + (i - 1) * run, x0 + i * run, y_eave - i * rise
        left += [(xa, y), (xb, y)]
        if i < n:
            treads += [(xa, xb, y), (2 * cx - xb, 2 * cx - xa, y)]
    treads.append((cx - run / 2.0, cx + run / 2.0, y_peak))
    right = [(2 * cx - x, y) for (x, y) in reversed(left)]
    return poly(left + right), treads


def gwin(cv, x0, y0, x1, y1, glass='#2a3444', stone='#ece4d4', shut=None):
    """Pointed (gothic) window with a stone surround, leaded panes and optional shutters on the lower half."""
    w = x1 - x0
    cx = (x0 + x1) / 2.0
    pts = [(x0, y1), (x0, y0 + 0.55 * w), (x0 + 0.1 * w, y0 + 0.22 * w), (cx, y0), (x1 - 0.1 * w, y0 + 0.22 * w), (x1, y0 + 0.55 * w), (x1, y1)]
    m = poly(pts)
    S(cv, union(m, rect(x0 - 0.008, y1 - 0.004, x1 + 0.008, y1 + 0.008)), stone, bv=0.004, gl=0.2, sh=0.35, ol=0.5)
    inner = poly([(x0 + 0.006, y1 - 0.004), (x0 + 0.006, y0 + 0.55 * w + 0.004), (x0 + 0.1 * w + 0.005, y0 + 0.22 * w + 0.006), (cx, y0 + 0.012),
                  (x1 - 0.1 * w - 0.005, y0 + 0.22 * w + 0.006), (x1 - 0.006, y0 + 0.55 * w + 0.004), (x1 - 0.006, y1 - 0.004)])
    cv.over(vgrad(lighten(glass, 0.25), glass, y0, y1), inner)
    cv.add('#c8d4e2', inner * hmask(x1, x0) * vmask(y1, y0) * 0.25)
    cv.mul(inner * lines([((cx, y0), (cx, y1))] + [((x0, y), (x1, y)) for y in np.arange(y0 + 0.03, y1, 0.022)], 0.0025), 0.45)
    if shut:
        ym = y0 + (y1 - y0) * 0.55
        for (a, b) in ((x0 - 0.026, x0 - 0.004), (x1 + 0.004, x1 + 0.026)):
            sm = rect(a, ym, b, y1)
            S(cv, sm, shut, bv=0.003, gl=0.2, sh=0.25, ol=0.5)
            cv.mul(sm * lines([((a, y), (b, y)) for y in np.arange(ym + 0.012, y1, 0.012)], 0.002), 0.3)


@reg
def hz_zd_three_purses():
    cv = Canvas(8106)
    cv.fill(vgrad('#7c8692', '#c6cacd', 0.0, 0.62))
    n = noise(cv.rng, 3, 3)
    cv.over('#e4e6e8', np.clip((n - 0.5) * 2.2, 0, 1) * 0.5 * vmask(0.62, 0.0))
    # the belfry in the haze behind
    bf = union(rect(0.75, 0.12, 0.83, 0.42), rect(0.765, 0.055, 0.815, 0.125), poly([(0.765, 0.057), (0.79, 0.025), (0.815, 0.057)]))
    cv.over('#a2a8b2', bf)
    cv.over('#868c96', bf * hmask(0.79, 0.83) * 0.6)
    cv.over('#6a707a', rects([(0.774, 0.17, 0.784, 0.25), (0.796, 0.17, 0.806, 0.25), (0.781, 0.075, 0.799, 0.105)]) * 0.6)
    # whitewashed house at the left edge
    lh = rect(XMIN - 0.1, 0.24, 0.135, 0.86)
    S(cv, lh, '#ddd2bc', bv=0.006, gl=0.1, sh=0.3, ol=0.5)
    texture(cv, lh, 0.1, 16)
    S(cv, rect(XMIN - 0.1, 0.205, 0.145, 0.245), '#4e4440', bv=0.004, gl=0.2, sh=0.35, ol=0.5)
    gwin(cv, 0.035, 0.3, 0.085, 0.43, shut='#3a5a3a')
    gwin(cv, 0.035, 0.52, 0.085, 0.64, shut='#3a5a3a')
    # the neighbour on the right with the board of exchange rates
    rh = rect(0.6, 0.335, XMAX + 0.1, 0.86)
    S(cv, rh, '#8a3e2c', bv=0.006, gl=0.1, sh=0.35, ol=0.5)
    bricks(cv, rh, 0.335, 0.86, 0.02, 0.046, 0.22)
    texture(cv, rh, 0.1, 20)
    S(cv, poly([(0.58, 0.34), (XMAX + 0.1, 0.34), (XMAX + 0.1, 0.27), (0.64, 0.27)]), vgrad('#3e4452', '#2a2e38', 0.27, 0.34), bv=0.006, gl=0.3, sh=0.35, ol=0.5)
    cv.mul(poly([(0.58, 0.34), (XMAX + 0.1, 0.34), (XMAX + 0.1, 0.27), (0.64, 0.27)]) * lines([((x, 0.27), (x - 0.01, 0.34)) for x in np.arange(0.62, XMAX, 0.025)], 0.003), 0.35)
    gwin(cv, 0.9, 0.56, 0.95, 0.7, shut='#6a2a22')
    bd_o = rect(0.645, 0.375, 0.885, 0.51)
    S(cv, bd_o, '#6a4a2c', bv=0.005, gl=0.3, sh=0.45, ol=0.55)
    bd = rect(0.655, 0.385, 0.875, 0.5)
    cv.over(vgrad('#24302a', '#18201c', 0.385, 0.5), bd)
    rng = np.random.default_rng(66)
    chalk = Z()
    for k in range(4):
        y = 0.4 + 0.028 * k
        chalk = union(chalk, ring(0.672, y, 0.0065, 0.0065, 0.0028))
        x = 0.69
        for j in range(3):
            L = 0.02 + 0.03 * rng.random()
            chalk = union(chalk, line([(x, y), (x + L, y)], 0.003))
            x += L + 0.012
        chalk = union(chalk, line([(0.845, y - 0.006), (0.86, y + 0.006)], 0.0025))
    cv.over('#ecebe2', chalk * 0.85)
    # the inn: tall brick front with a stepped gable
    inn, treads = stepped_gable(0.13, 0.61, 0.31, 0.072, 5)
    S(cv, inn, '#ad4a30', bv=0.008, gl=0.12, sh=0.45, ol=0.55)
    bricks(cv, inn, 0.07, 0.86, 0.02, 0.045, 0.2)
    texture(cv, inn, 0.12, 22)
    for (xa, xb, y) in treads:
        D(cv, rect(xa - 0.004, y - 0.008, xb + 0.004, y + 0.004), '#ece4d4', bv=0.003, gl=0.25)
    D(cv, rect(0.13, 0.306, 0.61, 0.318), '#ece4d4', bv=0.003, gl=0.25)
    S(cv, union(ell(0.37, 0.115, 0.017), rect(0.366, 0.095, 0.374, 0.1)), '#2a2e38', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    for x in (0.27, 0.42):
        gwin(cv, x, 0.15, x + 0.05, 0.28)
    for x in (0.18, 0.345, 0.51):
        gwin(cv, x, 0.335, x + 0.05, 0.43, shut='#3a5a3a')
    for x in (0.16, 0.53):
        gwin(cv, x, 0.445, x + 0.05, 0.56, shut='#3a5a3a')
    # the door, open on a warm room
    dpts = [(0.31, 0.86), (0.31, 0.63), (0.325, 0.595), (0.37, 0.57), (0.415, 0.595), (0.43, 0.63), (0.43, 0.86)]
    S(cv, poly([(x + (0.012 if x > 0.37 else -0.012) * (x != 0.37), y - 0.012) for (x, y) in dpts]), '#e8e0d0', bv=0.004, gl=0.2, sh=0.35, ol=0.5)
    dm = poly(dpts)
    cv.over(rgrad(0.37, 0.7, 0.2, '#ffc878', '#6a3a1c'), dm)
    leaf = poly([(0.31, 0.86), (0.31, 0.63), (0.325, 0.595), (0.345, 0.583), (0.35, 0.86)])
    S(cv, leaf, '#4a2e1c', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    # the sign of the three purses over the door
    sg = rect(0.255, 0.44, 0.485, 0.548)
    S(cv, sg, '#1e3e30', bv=0.006, gl=0.3, sh=0.5, ol=0.6)
    cv.over('#d8a83a', sub(sg, rect(0.262, 0.447, 0.478, 0.541)) * 0.95)
    S(cv, union(line([(0.27, 0.44), (0.27, 0.42)], 0.005), line([(0.47, 0.44), (0.47, 0.42)], 0.005)), '#2a2420', bv=0.002, gl=0.3, sh=0.2, ol=0.5)
    for x in (0.305, 0.37, 0.435):
        bag, nk, ties = purse_m(x, 0.49, 0.056)
        cv.glow(bag, '#ffe08a', 0.012, 0.35)
        S(cv, bag, '#e6b43a', bv=0.012, gl=0.75, sh=0.3, ol=0.6, ow=0.004)
        D(cv, nk, '#c88e2a', bv=0.004, gl=0.5, ol=0.5, ow=0.004)
        D(cv, ties, '#b07a24', bv=0.002, gl=0.4, ol=0.5, ow=0.003)
    # the square, cobbled
    sq = band(0.86, 1.1)
    cv.over(vgrad('#8a8274', '#5a5248', 0.86, 1.0), sq)
    cob = []
    for j, y in enumerate(np.arange(0.865, 1.02, 0.018)):
        sz = 0.006 + (y - 0.86) * 0.06
        for x in np.arange(XMIN - 0.05 + (j % 2) * sz, XMAX + 0.05, sz * 2.2):
            cob.append((x, y, sz, sz * 0.55))
    cv.add('#c8bca8', ells(cob) * sq * 0.3)
    cv.mul(sq * vmask(0.9, 0.86), 0.3)
    # the bailiff at the corner with his staff
    bl = person(cv, 0.88, 0.9, 0.42, d=-1, cloth='#b8302a', skin=SK['fair'], arms=([(-0.06, -0.5), (-0.07, -0.37)], [(0.08, -0.5), (0.12, -0.6)]),
                legs='stand', robe='tunic', legc='#2a2a30', expr='serene', hair='short', hairc='#5a3a22', beard='short', beardc='#5a3a22',
                hat='beret', hatc='#1e1e22', look=(1, 0))
    D(cv, poly(Lp(0.88, 0.9, 0.42, -1, [(-0.12, -0.6), (0.12, -0.6), (0.13, -0.5), (-0.12, -0.5)])), '#e8c040', bv=0.003, gl=0.3)
    S(cv, line([(0.83, 0.42), (0.83, 0.9)], 0.008), '#f0ece0', bv=0.003, gl=0.5, sh=0.3, ol=0.55)
    D(cv, ell(0.83, 0.418, 0.008), '#d8a83a', bv=0.003, gl=0.6)
    hand(cv, 0.832, 0.648, 0.012, SK['fair'])
    # an Italian merchant hands a letter to a Flemish one
    it = person(cv, 0.2, 0.975, 0.5, d=1, cloth='#a82a2a', skin=SK['olive'], arms=([(-0.08, -0.5), (-0.07, -0.37)], [(0.1, -0.52), (0.19, -0.55)]),
                legs='stand', robe='long', robec='#8a1e1e', shoe='#2a1a14', expr='calm', hair='short', hairc='#2a1a10', hat='chaperon',
                hatc='#2a1a1e', look=(1, 0))
    fl = person(cv, 0.4, 0.975, 0.52, d=-1, cloth='#2e2622', skin=SK['pale'], arms=([(-0.08, -0.5), (-0.07, -0.37)], [(0.1, -0.52), (0.18, -0.54)]),
                legs='stand', robe='long', robec='#2a221e', shoe='#1e1410', expr='calm', hair='short', hairc='#8a6a3a', hat='broad',
                hatc='#1a1a1e', hat_trim='#3a3a40', look=(1, 0))
    D(cv, ellp(0.4, 0.634, 0.05, 0.016), '#8a6a4a', bv=0.006, gl=0.2)
    D(cv, poly(Lp(0.4, 0.975, 0.52, -1, [(-0.165, -0.06), (0.175, -0.06), (0.18, 0.0), (-0.17, 0.0)])), '#8a6a4a', bv=0.005, gl=0.2)
    lt = rot(rect(0.287, 0.678, 0.32, 0.702), 8, 0.303, 0.69)
    S(cv, lt, '#f6f2e6', bv=0.003, gl=0.3, sh=0.3, ol=0.55)
    cv.mul(lt * line([(0.288, 0.684), (0.318, 0.688)], 0.002), 0.3)
    D(cv, ell(0.304, 0.692, 0.005), '#c02a20', bv=0.002, gl=0.6)
    # two merchants counting coins out of a purse
    ca = person(cv, 0.6, 0.98, 0.5, d=1, cloth='#3a6a4a', skin=SK['fair'], arms=([(0.06, -0.5), (0.14, -0.52)], [(0.1, -0.5), (0.2, -0.56)]),
                legs='stand', robe='long', robec='#2a5038', shoe='#2a1a14', expr='grin', hair='short', hairc='#5a3a22', hat='tilt',
                hatc='#5a1e1e', hat_trim='#e8d8a0', look=(1, 0.6))
    bag, nk, ties = purse_m(0.688, 0.708, 0.04)
    S(cv, bag, '#7a4a2a', bv=0.008, gl=0.4, sh=0.3, ol=0.55, ow=0.004)
    D(cv, nk, '#5a3a20', bv=0.003, gl=0.3, ol=0.5, ow=0.003)
    cv.over('#2a1a10', ellp(0.688, 0.69, 0.009, 0.004) * 0.9)
    cb = person(cv, 0.79, 0.98, 0.5, d=-1, cloth='#2a4a7a', skin=SK['tan'], arms=([(-0.08, -0.5), (-0.07, -0.37)], [(0.08, -0.48), (0.15, -0.46)]),
                legs='stand', robe='long', robec='#203a62', shoe='#2a1a14', expr='happy', hair='short', hairc='#1e1410', beard='short',
                beardc='#1e1410', hat='chaperon', hatc='#7a1e2a', look=(1, 0.8))
    cv.glow(ells([(0.7, 0.722, 0.006, 0.0035), (0.708, 0.738, 0.006, 0.0035), (0.712, 0.752, 0.008, 0.004)]), '#ffe08a', 0.006, 0.6)
    S(cv, ells([(0.7, 0.722, 0.006, 0.0035), (0.708, 0.738, 0.006, 0.0035), (0.714, 0.756, 0.009, 0.004), (0.72, 0.752, 0.008, 0.0035)]), '#f2c440',
      bv=0.002, gl=0.8, sh=0.15, ol=0.45, ow=0.003)
    return fin(cv)


# ============================================================== ZD 7. ECLIPSE FIRST, THE REST NOWHERE
@reg
def hz_zd_eclipse_first():
    cv = Canvas(8107)
    K.sky(cv, 'day', horizon=0.56, clouds=0.55)
    # chalk downs
    for (y, c, amp) in ((0.5, '#8aa070', 0.04), (0.55, '#7a9a58', 0.03)):
        m = K.hills(cv, y, c, amp=amp, seed_scale=2.5)
    cv.over('#f2f0e4', m * np.clip((noise(cv.rng, 18, 2) - 0.66) * 6, 0, 1) * band(0.5, 0.6) * 0.7)
    turf = band(0.6, 1.1)
    cv.over(vgrad('#6aa04a', '#3e7a2c', 0.6, 1.0), turf)
    cv.over('#7ab85a', turf * np.clip(np.sin((XN - 0.5) * 30 / (YN - 0.45)), 0, 1) * 0.25)
    # the course curving away to the left, the field far behind
    trk = poly([(XMIN - 0.1, 0.62), (0.2, 0.615), (0.5, 0.64), (XMAX + 0.1, 0.75), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over('#8ac066', trk * 0.25)
    for (x, c) in ((0.08, '#3a2a1a'), (0.11, '#6a3a1a'), (0.14, '#1e1410'), (0.175, '#8a5a2a')):
        hm_ = union(ellp(x, 0.627, 0.011, 0.005), line([(x + 0.009, 0.624), (x + 0.015, 0.617)], 0.004), lines([((x - 0.006, 0.63), (x - 0.01, 0.637)), ((x + 0.006, 0.63), (x + 0.01, 0.637))], 0.002))
        cv.over(c, hm_)
        cv.over('#e8402a', ell(x, 0.619, 0.003))
    # the rail with spectators, carriages and riders behind it
    for (x, y) in ((0.42, 0.6), (0.5, 0.605), (0.58, 0.61)):
        cv.over('#4a3a2a', union(rect(x - 0.02, y - 0.03, x + 0.02, y - 0.01), ell(x - 0.012, y - 0.008, 0.007), ell(x + 0.012, y - 0.008, 0.007)) * 0.9)
    for (x, y) in ((0.66, 0.6), (0.74, 0.605), (0.82, 0.61), (0.9, 0.615), (0.32, 0.598)):
        cv.over('#3a2a1e', union(ellp(x, y - 0.012, 0.014, 0.007), rect(x - 0.01, y - 0.01, x - 0.008, y), rect(x + 0.008, y - 0.01, x + 0.01, y),
                                 ell(x + 0.016, y - 0.02, 0.004, 0.006), rect(x - 0.003, y - 0.03, x + 0.003, y - 0.016), ell(x, y - 0.034, 0.004)) * 0.85)
    for x in np.arange(0.36, 0.98, 0.035):
        cv.over('#efece4', rect(x - 0.001, 0.6, x + 0.002, 0.62) * 0.9)
    cv.over('#f6f4ec', line([(0.34, 0.604), (XMAX, 0.622)], 0.004))
    for x in np.arange(0.2, XMAX, 0.04):
        cv.over('#f4f2ea', rect(x, 0.6 + 0.02 * (x - 0.2), x + 0.003, 0.618 + 0.02 * (x - 0.2)) * 0.0)
    # the winning post
    S(cv, rect(0.875, 0.42, 0.89, 0.72), '#f6f4ee', bv=0.004, gl=0.4, sh=0.3, ol=0.5)
    S(cv, ell(0.8825, 0.41, 0.02), '#f6f4ee', bv=0.006, gl=0.4, sh=0.2, ol=0.5)
    cv.over('#c8302a', ring(0.8825, 0.41, 0.012, 0.012, 0.005))
    # Eclipse at full gallop, far ahead
    hs = qz_horse(cv, 0.54, 0.93, 0.3, d=1, col='#b0602e', pose='gallop', tail='stream', blaze='#fbf6ee', flow=1.0, socks=('nh',), ears='back',
                  lit=('#fff2d0', -0.6, -0.8, 0.4))
    # jockey crouched in bright silks
    wx, wy = hs['withers']
    bx_, by_ = hs['back']
    hip = (bx_ - 0.01, by_ - 0.055)
    neck = (wx + 0.02, wy - 0.075)
    jb = body(cv, neck, hip, 0.3, 1, arms=([(wx + 0.02, wy - 0.02), (wx + 0.07, wy + 0.0)], [(wx + 0.03, wy - 0.015), (wx + 0.08, wy + 0.005)]),
              legs=([(hip[0] + 0.05, hip[1] + 0.02), (hip[0] + 0.03, hip[1] + 0.065)], [(hip[0] + 0.055, hip[1] + 0.025), (hip[0] + 0.035, hip[1] + 0.07)]),
              cloth='#d8282a', skin=SK['fair'], legc='#f4f0e6', shoe='#1e1410', sleeve=1.0, head=(neck[0] + 0.03, neck[1] - 0.025), sw=0.24, hw=0.2)
    cv.over('#f6d23a', jb['mask'] * np.clip(np.sin((XN + YN) * 160), 0, 1) * 0.0)
    cv.over('#f6d23a', jb['mask'] * band(neck[1] + 0.012, neck[1] + 0.024) * 0.9)
    hx, hy, hr = neck[0] + 0.03, neck[1] - 0.026, 0.021
    hd(cv, hx, hy, hr, SK['fair'], d=1, expr='grin', hair='short', hairc='#3a2414', look=(1, 0))
    cap(cv, hx, hy, hr, 'skull', '#f6d23a', 1)
    cv.over('#d8282a', ell(hx - hr * 0.1, hy - hr * 0.95, hr * 0.25) * 0.9)
    motion(cv, [[(0.14, 0.72), (0.26, 0.72)], [(0.12, 0.78), (0.24, 0.78)], [(0.16, 0.84), (0.27, 0.84)]], '#ffffff', 0.005, 0.6)
    turf_bits = Z()
    for (x, y) in ((0.3, 0.9), (0.27, 0.87), (0.33, 0.86), (0.24, 0.91)):
        turf_bits = union(turf_bits, ellp(x, y, 0.007, 0.004, 30))
    S(cv, turf_bits, '#5a3a1e', bv=0.002, gl=0.2, sh=0.2, ol=0.4)
    return fin(cv)


# ============================================================== ZD 8. THE LAUNDRY LIST ON THE STONE
@reg
def hz_zd_laundry_list():
    cv = Canvas(8108)
    cv.fill(vgrad('#5a4a3a', '#2e241a', 0.0, 0.75))
    texture(cv, band(0.0, 0.75), 0.15, 14)
    cv.over(vgrad('#4a3a2a', '#2a2018', 0.75, 1.0), band(0.75, 1.1))
    cv.mul(band(0.75, 1.1) * lines([((XMIN, y), (XMAX, y)) for y in (0.8, 0.87, 0.95)], 0.003), 0.3)
    # beams
    S(cv, band(0.0, 0.05), '#3a2818', bv=0.006, gl=0.2, sh=0.5, ol=0.5)
    for x in (0.35, 0.75):
        S(cv, rect(x, 0.0, x + 0.035, 0.75), '#3e2c1a', bv=0.006, gl=0.2, sh=0.4, ol=0.5)
    # the doorway: mother with linen, laundress behind
    dw = rect(0.07, 0.16, 0.31, 0.92)
    cv.over(vgrad('#e2d8c2', '#b8ac94', 0.16, 0.92), dw)
    cv.add('#ffffff', dw * rmask(0.18, 0.3, 0.4) * 0.3)
    cv.shape(sub(rect(0.05, 0.14, 0.33, 0.92), dw), '#4a3420', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.5)
    ld = person(cv, 0.25, 0.9, 0.56, d=1, face=1, cloth='#6a7a8a', skin=SK['fair'], arms=([(0.04, -0.5), (0.12, -0.48)], [(0.08, -0.52), (0.14, -0.6)]),
                legs=None, robe='long', robec='#5a6a7a', expr='puzzled', hair='bun', hairc='#5a3a22', look=(1, 0))
    cap(cv, ld['head'][0], ld['head'][1], ld['hr'], 'mob', '#f4f0e6', 1)
    bnd = ell(0.33, 0.56, 0.045, 0.035)
    S(cv, bnd, '#f4f2ec', bv=0.012, gl=0.3, sh=0.3, ol=0.5)
    mo = person(cv, 0.16, 0.92, 0.66, d=1, cloth='#7a3a2a', skin=SK['fair'], arms=([(0.08, -0.5), (0.2, -0.46)], [(0.12, -0.5), (0.24, -0.44)]),
                legs=None, robe='long', robec='#4a3a4a', expr='calm', hair='bun', hairc='#8a8278', look=(1, 0.2))
    cap(cv, mo['head'][0], mo['head'][1], mo['hr'], 'mob', '#f8f6f0', 1)
    D(cv, poly([(0.12, 0.55), (0.24, 0.55), (0.23, 0.72), (0.13, 0.72)]), '#f2eee4', bv=0.006, gl=0.2)
    bk = basket(cv, 0.3, 0.6, 0.15, 0.08, '#b48a4a')
    lin = union(ell(0.27, 0.59, 0.04, 0.025), ell(0.32, 0.585, 0.035, 0.022), ell(0.3, 0.57, 0.03, 0.02))
    S(cv, lin, '#f6f4ee', bv=0.01, gl=0.35, sh=0.2, ol=0.5)
    cv.over('#c8d4e0', lin * lines([((0.25, 0.58), (0.29, 0.6)), ((0.3, 0.57), (0.34, 0.59))], 0.003) * 0.6)
    # stacked stones and the small press (right)
    pr = union(rect(0.78, 0.3, 0.8, 0.74), rect(0.92, 0.3, 0.94, 0.74), rect(0.77, 0.29, 0.95, 0.33), rect(0.79, 0.56, 0.93, 0.6))
    S(cv, pr, '#7a5432', bv=0.006, gl=0.3, sh=0.35, ol=0.5)
    S(cv, union(line([(0.86, 0.33), (0.86, 0.5)], 0.016), rect(0.83, 0.49, 0.89, 0.52), line([(0.8, 0.36), (0.93, 0.34)], 0.008)), '#5a4a3a', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
    for k in range(4):
        y = 0.92 - k * 0.03
        S(cv, poly([(0.74 + k * 0.005, y), (0.95 - k * 0.006, y), (0.94 - k * 0.006, y - 0.028), (0.75 + k * 0.005, y - 0.028)]), '#9aa0a2', bv=0.004, gl=0.4, sh=0.3, ol=0.5)
    # the young man at the bench, writing on the stone
    yg = person(cv, 0.62, 1.02, 0.72, d=-1, cloth='#f2eee4', skin=SK['fair'], arms=([(0.02, -0.5), (0.12, -0.46)], [(0.1, -0.5), (0.18, -0.47)]),
                legs=None, robe=None, expr='calm', hair='short', hairc='#6a4a2a', look=(1, 1), sleeve=0.8)
    vest = poly(Lp(0.62, 1.02, 0.72, -1, [(-0.12, -0.63), (-0.02, -0.63), (0.02, -0.4), (-0.12, -0.38)]))
    D(cv, vest, '#5a6a3a', bv=0.008, gl=0.2)
    top = poly([(0.3, 0.67), (0.74, 0.67), (0.78, 0.72), (0.26, 0.72)])
    S(cv, top, '#6a4a2c', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.27, 0.72, 0.77, 0.77), '#4a3220', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    S(cv, rects([(0.29, 0.77, 0.32, 0.97), (0.72, 0.77, 0.75, 0.97)]), '#4a3220', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    slab = poly([(0.36, 0.6), (0.62, 0.6), (0.66, 0.685), (0.33, 0.685)])
    S(cv, slab, vgrad('#b8bec0', '#8a9294', 0.6, 0.69), bv=0.006, gl=0.6, sh=0.4, ol=0.55)
    S(cv, poly([(0.33, 0.685), (0.66, 0.685), (0.66, 0.7), (0.33, 0.7)]), '#7a8284', bv=0.002, gl=0.3, sh=0.2, ol=0.5)
    scribble(cv, 0.39, 0.61, 0.56, 0.675, 5, '#121010', 0.0035, 0.95, np.random.default_rng(81), jag=0.002)
    qx, qy = 0.585, 0.655
    hand(cv, qx + 0.012, qy - 0.006, 0.018, SK['fair'])
    S(cv, union(line([(qx, qy), (qx + 0.07, qy - 0.13)], 0.004), poly([(qx + 0.03, qy - 0.06), (qx + 0.085, qy - 0.16), (qx + 0.06, qy - 0.07)])), '#f2f0ea',
      bv=0.002, gl=0.4, sh=0.25, ol=0.5)
    hand(cv, 0.48, 0.668, 0.017, SK['fair'])
    pot = union(ell(0.68, 0.655, 0.02, 0.008), rect(0.66, 0.655, 0.7, 0.675))
    S(cv, pot, '#2a2a2e', bv=0.004, gl=0.5, sh=0.3, ol=0.5)
    candle(cv, 0.42, 0.62, 0.08, 0.013)
    cv.add('#ffc070', rmask(0.45, 0.55, 0.6) ** 2 * 0.45)
    cv.add('#ffe0a0', slab * rmask(0.43, 0.6, 0.2) * 0.25)
    return fin(cv)


# ============================================================== ZD 9. PAINTING AND CARPENTRY
def cloud_flat(cv, pts, col='#f6f2e6', edge='#d8a838'):
    m = ells([(x, y, r, r * 0.8) for (x, y, r) in pts])
    S(cv, m, col, bv=0.02, gl=0.25, sh=0.45, ol=0.55)
    cv.mul(m * vmask(min(p[1] for p in pts), max(p[1] for p in pts) + 0.06), 0.15)
    cv.over(edge, edge_m(m, 9) * 0.9)
    return m


@reg
def hz_zd_painting_and_carpentry():
    cv = Canvas(8109)
    cv.fill('#1a120c')
    # the stage: a painted sky cloth with a glory of light
    st = rect(0.15, 0.03, 0.85, 0.74)
    cv.over(vgrad('#3e70c4', '#c4dcf0', 0.03, 0.6), st)
    ang = np.arctan2(YN - 0.3, XN - 0.5)
    cv.add('#fff0c0', st * np.clip(np.sin(ang * 14), 0, 1) * rmask(0.5, 0.3, 0.45) * 0.45)
    cv.add('#fff4d0', st * rmask(0.5, 0.3, 0.3) ** 1.5 * 0.7)
    # ropes from the flies
    cv.over('#3a2a1a', lines([((0.24, 0.0), (0.24, 0.12)), ((0.34, 0.0), (0.34, 0.1)), ((0.66, 0.0), (0.66, 0.1)), ((0.76, 0.0), (0.76, 0.12))], 0.004) * 0.9)
    # the temple on its turning pivot
    tx, tb = 0.5, 0.53
    S(cv, ellp(tx, tb, 0.17, 0.035), '#5a3e22', bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    D(cv, ellp(tx, tb - 0.012, 0.16, 0.03), '#8a6a3a', bv=0.006, gl=0.3)
    S(cv, rect(tx - 0.12, tb - 0.05, tx + 0.12, tb - 0.018), '#d8b048', bv=0.005, gl=0.4, sh=0.3, ol=0.5)
    cv.over(vgrad('#8a6a30', '#5a4420', 0.3, 0.48), rect(tx - 0.1, 0.3, tx + 0.1, tb - 0.05))
    for k in range(5):
        x = tx - 0.1 + 0.05 * k
        S(cv, rect(x - 0.013, 0.3, x + 0.013, tb - 0.05), hgrad('#fff0a8', '#b88a28', x - 0.013, x + 0.013), bv=0.007, gl=0.6, sh=0.3, ol=0.5)
    S(cv, rect(tx - 0.125, 0.265, tx + 0.125, 0.305), '#e8c050', bv=0.006, gl=0.5, sh=0.35, ol=0.5)
    dome = ell(tx, 0.268, 0.105, 0.095) * (YN < 0.268)
    S(cv, dome, rgrad(tx - 0.04, 0.2, 0.14, '#fff2b0', '#c08a28'), bv=0.03, gl=0.6, sh=0.3, ol=0.5)
    S(cv, union(ell(tx, 0.165, 0.014), rect(tx - 0.004, 0.175, tx + 0.004, 0.18)), '#f6d860', bv=0.005, gl=0.7, sh=0.2, ol=0.5)
    cv.glow(dome, '#ffe8a0', 0.03, 0.4)
    for (a0, a1, rx, ry) in ((25, 80, 0.2, 0.05), (100, 155, 0.2, 0.05)):
        pts = arcpts(tx, tb, rx, ry, a0, a1, 10)
        cv.over('#ffffff', line(pts, 0.005) * 0.85)
        e = pts[-1]
        cv.over('#ffffff', poly([(e[0] - 0.012, e[1] - 0.01), (e[0] - 0.012 + (0.024 if a0 > 90 else 0.0) * 0, e[1] + 0.012), (e[0] + (-0.016 if a0 > 90 else 0.016), e[1] + 0.006)]) * 0.0)
    # cloud flats parting
    cloud_flat(cv, [(0.18, 0.12, 0.06), (0.25, 0.08, 0.06), (0.32, 0.12, 0.055), (0.24, 0.17, 0.065), (0.37, 0.19, 0.045), (0.18, 0.21, 0.05)])
    cloud_flat(cv, [(0.82, 0.12, 0.06), (0.75, 0.08, 0.06), (0.68, 0.12, 0.055), (0.76, 0.17, 0.065), (0.63, 0.19, 0.045), (0.82, 0.21, 0.05)])
    motion(cv, [[(0.43, 0.1), (0.4, 0.1)], [(0.44, 0.15), (0.41, 0.15)], [(0.57, 0.1), (0.6, 0.1)], [(0.56, 0.15), (0.59, 0.15)]], '#ffffff', 0.005, 0.9)
    # the wave machine: rolling painted cylinders
    for k, y in enumerate((0.585, 0.64, 0.695)):
        cyl = rrect(0.16, y - 0.025, 0.84, y + 0.025, 0.02)
        S(cv, cyl, vgrad('#4a8ad8', '#1a4282', y - 0.025, y + 0.025), bv=0.012, gl=0.5, sh=0.45, ol=0.55)
        crest = np.clip(np.sin((XN * 34 + (YN - y) * 60 + k * 1.7)) * 3 - 2.2, 0, 1)
        cv.over('#eaf6ff', cyl * crest * 0.9)
        S(cv, union(ell(0.85, y, 0.012), line([(0.85, y), (0.875, y - 0.02)], 0.006)), '#7a5a3a', bv=0.003, gl=0.4, sh=0.3, ol=0.5)
    # stage edge and candle footlights
    S(cv, rect(0.13, 0.725, 0.87, 0.755), '#5a3a1c', bv=0.006, gl=0.25, sh=0.4, ol=0.55)
    for x in np.arange(0.2, 0.82, 0.075):
        S(cv, rect(x - 0.005, 0.705, x + 0.005, 0.727), '#f2ead6', bv=0.002, gl=0.3, sh=0.2, ol=0.45)
        flamelet(cv, x, 0.705, 0.011, 0.55)
    # the dark wings
    for (x0, x1) in ((XMIN - 0.1, 0.155), (0.845, XMAX + 0.1)):
        wf = rect(x0, 0.0, x1, 0.8)
        S(cv, wf, '#2e2218', bv=0.006, gl=0.15, sh=0.5, ol=0.55)
        cv.mul(wf * lines([((x0, y), (x1, y)) for y in (0.2, 0.45, 0.7)], 0.006), 0.35)
    cv.add('#ffb860', rect(0.13, 0.0, 0.16, 0.8) * 0.12 + rect(0.84, 0.0, 0.87, 0.8) * 0.12)
    # a stagehand hauling on a line in the left wing
    S(cv, line([(0.125, 0.0), (0.125, 0.62)], 0.005), '#cdb88a', bv=0.002, gl=0.3, sh=0.25, ol=0.5)
    person(cv, 0.1, 0.8, 0.44, d=1, cloth='#6a5a3a', skin=SK['fair'], lean=-0.05, arms=([(0.02, -0.82), (0.06, -0.94)], [(0.08, -0.74), (0.06, -0.84)]),
           legs='wide', robe='tunic', legc='#3a3028', expr='strain', hair='short', hairc='#2a1a10', lit=('#ffc070', 1.0, -0.2, 0.4))
    hand(cv, 0.125, 0.39, 0.012, SK['fair'])
    # backstage floor
    cv.over(vgrad('#2e2016', '#140e0a', 0.755, 1.0), band(0.755, 1.1))
    # the architect holding out his drawing
    cape = poly(Lp(0.27, 1.06, 0.6, 1, [(-0.12, -0.68), (0.02, -0.66), (-0.04, -0.2), (-0.2, -0.02), (-0.26, -0.3)]))
    S(cv, cape, '#1a2440', bv=0.012, gl=0.2, sh=0.35, ol=0.55)
    person(cv, 0.27, 1.06, 0.6, d=1, cloth='#2e4278', skin=SK['fair'], sw=0.24, hw=0.2, arms=([(-0.06, -0.5), (0.0, -0.4)], [(0.12, -0.56), (0.24, -0.6)]),
           legs='stand', robe='coat', legc='#22263a', expr='glare', hair='short', hairc='#3a2a1c', beard='short', beardc='#3a2a1c', hat='tilt',
           hatc='#1a1a20', hat_trim='#f4f2ec', look=(1, 0), coll='bands', lit=('#ffc070', 1.0, -0.6, 0.45))
    S(cv, rot(union(rect(0.17, 0.69, 0.27, 0.72), ell(0.17, 0.705, 0.008, 0.015)), 20, 0.22, 0.705), '#efe6cc', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    sheet = rot(rect(0.405, 0.575, 0.505, 0.69), -6, 0.455, 0.63)
    S(cv, sheet, '#f2ead2', bv=0.004, gl=0.2, sh=0.4, ol=0.55)
    dr = union(line([(0.425, 0.6), (0.455, 0.585), (0.485, 0.6)], 0.003), rect(0.425, 0.6, 0.485, 0.604), rect(0.42, 0.66, 0.49, 0.664),
               *[rect(x, 0.605, x + 0.004, 0.66) for x in (0.43, 0.445, 0.46, 0.475)])
    cv.over('#2a4a9a', rot(dr, -6, 0.455, 0.63) * 0.85)
    hand(cv, 0.414, 0.692, 0.016, SK['fair'])
    # the stout poet glaring back
    person(cv, 0.73, 1.06, 0.6, d=-1, cloth='#4a3426', skin=SK['fair'], sw=0.38, hw=0.36, aw=0.085, arms=([(-0.12, -0.52), (-0.04, -0.42)], [(0.12, -0.54), (0.19, -0.62)]),
           legs='wide', robe='coat', legc='#2e2218', expr='glare', hair='short', hairc='#5a3a22', beard='full', beardc='#5a3a22', look=(1, 0),
           coll='bands', blush=0.4, lit=('#ffc070', -1.0, -0.6, 0.45))
    bk = rot(rect(0.592, 0.655, 0.635, 0.705), 12, 0.613, 0.68)
    S(cv, bk, '#6a1e1a', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
    D(cv, rot(rect(0.597, 0.66, 0.6, 0.7), 12, 0.613, 0.68), '#f2ead2', bv=0.001, gl=0.2, ol=0.3)
    hand(cv, 0.616, 0.69, 0.016, SK['fair'])
    for (x, y, s_) in ((0.5, 0.47, 1), (0.52, 0.5, -1)):
        cv.over('#ffe060', line([(x - 0.012, y - 0.02 * s_), (x + 0.004, y), (x - 0.006, y + 0.006), (x + 0.012, y + 0.024 * s_)], 0.0045) * 0.0)
    zz = line([(0.47, 0.44), (0.49, 0.47), (0.48, 0.48), (0.505, 0.51), (0.495, 0.52), (0.52, 0.55)], 0.006)
    cv.glow(zz, '#ff6030', 0.008, 0.6)
    cv.over('#ffd040', zz)
    return fin(cv)


# ============================================================== ZD 10. THE BOY IN THE CHERRY TREE
@reg
def hz_zd_cherry_tree():
    cv = Canvas(8110)
    cv.fill(vgrad('#141c46', '#5e5288', 0.0, 0.46))
    cv.over(vgrad('#5e5288', '#f2a868', 0.46, 0.73), band(0.46, 0.76) * vmask(0.44, 0.5))
    for _ in range(26):
        x, y = cv.rng.random(), cv.rng.random() * 0.4
        cv.add('#fff6e0', ell(x, y, 0.0025 + 0.002 * cv.rng.random(), soft=1.0) * (0.4 + 0.5 * cv.rng.random()) * vmask(0.45, 0.1))
    # Mars, the small red dot
    cv.glow(ell(0.76, 0.17, 0.012), '#ff7040', 0.03, 0.9)
    S(cv, ell(0.76, 0.17, 0.011), '#ff6a3a', bv=0.004, gl=0.5, sh=0.0, ol=0.3)
    cv.add('#ffd0b0', ell(0.756, 0.166, 0.004, soft=1.0) * 0.8)
    # fields, hills, the red barn
    K.hills(cv, 0.7, '#3e3050', amp=0.025, seed_scale=2)
    fm = band(0.73, 1.1)
    cv.over(vgrad('#c4903c', '#7a5a24', 0.73, 0.88), fm)
    cv.mul(fm * lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.745, 0.88, 0.016)], 0.003), 0.25)
    cv.add('#ffb060', fm * vmask(0.8, 0.73) * 0.25)
    bw = rect(0.66, 0.65, 0.88, 0.79)
    S(cv, bw, '#9a2e20', bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    plank_lines(cv, bw, 0.66, 0.88, 0.65, 0.79, 11, 0.25, vertical=True)
    roof = poly([(0.645, 0.655), (0.67, 0.6), (0.77, 0.565), (0.87, 0.6), (0.895, 0.655)])
    S(cv, roof, '#4a4048', bv=0.006, gl=0.3, sh=0.35, ol=0.55)
    dr = rect(0.74, 0.69, 0.8, 0.79)
    D(cv, dr, '#7a2418', bv=0.004, gl=0.2)
    cv.over('#f2ece0', union(sub(dr, rect(0.745, 0.695, 0.795, 0.785)), line([(0.745, 0.695), (0.795, 0.785)], 0.004), line([(0.795, 0.695), (0.745, 0.785)], 0.004)) * 0.9)
    D(cv, rect(0.69, 0.68, 0.72, 0.71), '#ffd27a', bv=0.002, gl=0.4)
    cv.glow(rect(0.69, 0.68, 0.72, 0.71), '#ffc060', 0.02, 0.6)
    cv.over('#2a1e14', lines([((0.5, 0.78), (0.64, 0.78)), ((0.5, 0.8), (0.64, 0.8))] + [((x, 0.77), (x, 0.81)) for x in np.arange(0.5, 0.65, 0.035)], 0.004) * 0.8)
    # the cherry tree in autumn leaves
    fol = ells([(x, y, r, r * 0.82) for (x, y, r) in ((0.1, 0.18, 0.1), (0.24, 0.12, 0.11), (0.37, 0.15, 0.08), (0.05, 0.36, 0.09), (0.19, 0.3, 0.09),
                                                      (0.33, 0.29, 0.06), (0.1, 0.5, 0.07), (0.46, 0.22, 0.05))])
    S(cv, fol, '#b8622a', bv=0.03, gl=0.15, sh=0.35, ol=0.45)
    n = noise(cv.rng, 34, 2)
    cv.over('#eab040', fol * np.clip((n - 0.52) * 5, 0, 1) * 0.85)
    cv.over('#7a2e16', fol * np.clip((0.44 - n) * 5, 0, 1) * 0.75)
    cv.add('#ff9a50', fol * hmask(0.1, 0.5) * 0.15)
    tr = union(sline([(0.2, 1.06), (0.215, 0.85), (0.24, 0.66), (0.29, 0.5)], 0.075), sline([(0.25, 0.62), (0.16, 0.45), (0.1, 0.3)], 0.035),
               sline([(0.28, 0.52), (0.3, 0.34), (0.34, 0.2)], 0.03), sline([(0.17, 0.46), (0.06, 0.4)], 0.02))
    S(cv, tr, '#4e3426', bv=0.012, gl=0.15, sh=0.4, ol=0.55)
    br = union(sline([(0.27, 0.53), (0.36, 0.45), (0.46, 0.415), (0.52, 0.405)], 0.034), sline([(0.5, 0.407), (0.6, 0.39), (0.68, 0.37)], 0.022))
    S(cv, br, '#553a2a', bv=0.01, gl=0.15, sh=0.4, ol=0.55)
    cv.mul(tr * lines([((x, 0.5), (x + 0.01, 1.05)) for x in (0.2, 0.23)], 0.003), 0.3)
    # the boy on the branch, looking at the red planet
    sk = SK['fair']
    bd = body(cv, (0.505, 0.272), (0.49, 0.395), 0.42, 1, arms=([(0.45, 0.33), (0.445, 0.395)], [(0.54, 0.335), (0.57, 0.378)]),
              legs=([(0.548, 0.405), (0.542, 0.515)], [(0.562, 0.41), (0.578, 0.522)]), cloth='#cfc6ac', skin=sk, legc='#5a4030', shoe='#2a1a10',
              head=(0.52, 0.225), sw=0.24, hw=0.2, aw=0.065, lw=0.075, sleeve=0.9)
    cv.over('#4a3020', lines([((0.49, 0.285), (0.48, 0.39)), ((0.52, 0.285), (0.505, 0.39))], 0.004) * 0.85)
    saw = poly([(0.52, 0.378), (0.665, 0.39), (0.665, 0.405), (0.52, 0.398)])
    S(cv, saw, hgrad('#e8ecf0', '#9aa2aa', 0.52, 0.67), bv=0.003, gl=0.7, sh=0.3, ol=0.5)
    cv.over('#5a6068', lines([((x, 0.399 + (x - 0.52) * 0.04), (x + 0.004, 0.407 + (x - 0.52) * 0.04)) for x in np.arange(0.525, 0.66, 0.008)], 0.002) * 0.8)
    S(cv, rrect(0.495, 0.37, 0.528, 0.402, 0.008), '#8a5a2a', bv=0.004, gl=0.3, sh=0.25, ol=0.5)
    hand(cv, 0.57, 0.378, 0.012, sk)
    hd(cv, 0.52, 0.222, 0.036, sk, d=1, expr='wonder', hair='short', hairc='#8a5a2a', tilt=-22, look=(1, -1))
    cap(cv, 0.52, 0.222, 0.036, 'flatcap', '#4a4a40', 1, -22)
    rim(cv, bd['mask'], '#ffb878', 1.0, 0.2, 0.35, 0.006)
    # a few leaves falling
    for (x, y, a, c) in ((0.6, 0.5, 30, '#e8a038'), (0.42, 0.6, -40, '#c8622a'), (0.55, 0.66, 60, '#eab040'), (0.34, 0.74, 10, '#b8522a')):
        D(cv, ellp(x, y, 0.012, 0.006, a), c, bv=0.003, gl=0.3)
    # grass and the dog-eared novel
    gm = band(0.86, 1.1)
    cv.over(vgrad('#4a5228', '#262c14', 0.86, 1.0), gm)
    tufts = lines([((x, 0.9 + 0.08 * ((x * 37) % 1)), (x + 0.008, 0.87 + 0.08 * ((x * 37) % 1))) for x in np.arange(XMIN, XMAX, 0.012)], 0.003)
    cv.over('#6a7a3a', tufts * gm * 0.7)
    cov = poly([(0.62, 0.925), (0.82, 0.915), (0.84, 0.965), (0.6, 0.975)])
    S(cv, cov, '#8a2420', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    pl = poly([(0.63, 0.918), (0.72, 0.926), (0.72, 0.962), (0.62, 0.962)])
    pr = poly([(0.72, 0.926), (0.81, 0.91), (0.82, 0.955), (0.72, 0.962)])
    D(cv, pl, '#efe4c8', bv=0.004, gl=0.25)
    D(cv, pr, '#f4ead2', bv=0.004, gl=0.25)
    D(cv, poly([(0.81, 0.91), (0.82, 0.93), (0.795, 0.925)]), '#d8c8a2', bv=0.002, gl=0.2)
    cv.mul(union(pl, pr) * lines([((0.635, 0.93 + 0.007 * k), (0.71, 0.935 + 0.007 * k)) for k in range(4)] + [((0.73, 0.932 + 0.007 * k), (0.805, 0.922 + 0.007 * k)) for k in range(4)], 0.002), 0.3)
    return fin(cv)


# ============================================================== ZD 11. THE ANTHEM IN THE BATHING MACHINE
def fiddle(cv, x, y, s, ang=0.0):
    m = rot(union(ell(x - s * 0.18, y, s * 0.24, s * 0.2), ell(x + s * 0.18, y, s * 0.2, s * 0.17), rect(x - s * 0.06, y - s * 0.12, x + s * 0.06, y + s * 0.12),
                  rect(x + s * 0.3, y - s * 0.035, x + s * 0.75, y + s * 0.035), ell(x + s * 0.8, y, s * 0.07, s * 0.06)), ang, x, y)
    S(cv, m, '#a8542a', bv=s * 0.08, gl=0.6, sh=0.3, ol=0.55)
    return m


def horn(cv, x, y, s, ang=0.0):
    m = rot(union(ring(x, y, s * 0.3, s * 0.3, s * 0.08), poly([(x + s * 0.25, y - s * 0.05), (x + s * 0.75, y - s * 0.32), (x + s * 0.8, y + s * 0.05), (x + s * 0.28, y + s * 0.06)]),
                  ell(x + s * 0.78, y - s * 0.13, s * 0.06, s * 0.2)), ang, x, y)
    S(cv, m, '#e8b840', bv=s * 0.06, gl=0.8, sh=0.3, ol=0.55)
    return m


@reg
def hz_zd_royal_dip():
    cv = Canvas(8111)
    cv.fill(vgrad('#78aed6', '#e8f0ec', 0.0, 0.42))
    puff(cv, [(0.45, 0.1, 0.05), (0.52, 0.08, 0.06), (0.6, 0.11, 0.045), (0.12, 0.06, 0.04)], '#ffffff', 0.7, 0.008)
    hl = poly([(XMIN - 0.1, 0.42), (XMIN - 0.1, 0.33), (0.0, 0.34), (0.12, 0.37), (0.22, 0.42)])
    cv.over('#a8b8a0', hl)
    cv.over('#e8e2cc', hl * band(0.37, 0.43) * 0.6)
    sea = band(0.42, 1.1)
    cv.over(vgrad('#6ac0b0', '#1e6a64', 0.42, 1.0), sea)
    cv.add('#ffffff', sea * np.clip(np.sin(YN * 180 + noise(cv.rng, 10, 2) * 6) - 0.8, 0, 1) * 1.5)
    # the royal machine (left): wheels in the water, crown over the door
    for wx in (0.1, 0.27):
        S(cv, wheel_m(wx, 0.565, 0.07, 10), '#5a3a22', bv=0.004, gl=0.3, sh=0.3, ol=0.55)
    S(cv, rect(0.07, 0.48, 0.3, 0.52), '#3a2618', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    mb = rect(0.065, 0.2, 0.305, 0.5)
    S(cv, mb, '#ece4d0', bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    plank_lines(cv, mb, 0.065, 0.305, 0.2, 0.5, 10, 0.2, vertical=True)
    S(cv, union(rect(0.055, 0.19, 0.315, 0.205), ell(0.185, 0.2, 0.13, 0.03) * (YN < 0.2)), '#3a6a9a', bv=0.006, gl=0.35, sh=0.3, ol=0.55)
    gb = rect(0.065, 0.22, 0.305, 0.245)
    D(cv, gb, '#e2b440', bv=0.003, gl=0.6)
    cv.over('#7a5a1a', gb * lines([((x, 0.227), (x + 0.012, 0.238)) for x in np.arange(0.075, 0.3, 0.02)], 0.0025) * 0.7)
    for x0 in (0.085, 0.15):
        w_ = rect(x0, 0.27, x0 + 0.045, 0.33)
        D(cv, w_, '#2a3a4a', bv=0.003, gl=0.3)
        cv.over('#e2b440', sub(rect(x0 - 0.005, 0.265, x0 + 0.05, 0.335), w_) * 0.9)
    dm = rect(0.23, 0.29, 0.29, 0.5)
    cv.over('#1e1410', dm * 0.9)
    crown = union(poly([(0.235, 0.262), (0.24, 0.25), (0.248, 0.258), (0.26, 0.245), (0.272, 0.258), (0.28, 0.25), (0.285, 0.262)]), rect(0.235, 0.26, 0.285, 0.272))
    S(cv, crown, '#f2c440', bv=0.003, gl=0.7, sh=0.25, ol=0.5)
    S(cv, union(rect(0.3, 0.46, 0.34, 0.47), rect(0.31, 0.49, 0.35, 0.5)), '#7a5432', bv=0.002, gl=0.3, sh=0.2, ol=0.5)
    # the band's machine (right): fiddler at the door, horn from the window
    for wx in (0.73, 0.9):
        S(cv, wheel_m(wx, 0.545, 0.07, 10), '#5a3a22', bv=0.004, gl=0.3, sh=0.3, ol=0.55)
    rb = rect(0.7, 0.18, 0.94, 0.48)
    S(cv, rb, '#e6dcc4', bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    plank_lines(cv, rb, 0.7, 0.94, 0.18, 0.48, 10, 0.2, vertical=True)
    S(cv, union(rect(0.69, 0.17, 0.95, 0.185), ell(0.82, 0.18, 0.13, 0.03) * (YN < 0.18)), '#9a3a2a', bv=0.006, gl=0.35, sh=0.3, ol=0.55)
    gb2 = rect(0.7, 0.2, 0.94, 0.222)
    D(cv, gb2, '#e2b440', bv=0.003, gl=0.6)
    cv.over('#7a5a1a', gb2 * lines([((x, 0.206), (x + 0.012, 0.216)) for x in np.arange(0.71, 0.94, 0.02)], 0.0025) * 0.7)
    cv.over('#1e1410', rect(0.705, 0.27, 0.775, 0.48) * 0.95)
    win = rect(0.83, 0.26, 0.91, 0.33)
    cv.over('#1e1410', win * 0.95)
    hp = person(cv, 0.875, 0.5, 0.36, d=-1, cloth='#2a3a6a', skin=SK['fair'], arms=([(0.1, -0.5), (0.16, -0.56)], [(0.14, -0.52), (0.2, -0.58)]),
                legs=None, robe=None, expr='laugh', hair=None, wig='#e8e2d8', blush=0.5, sh=0.2)
    cv.over('#e6dcc4', rect(0.82, 0.335, 0.92, 0.5) * 1.0)
    plank_lines(cv, rect(0.82, 0.335, 0.92, 0.5), 0.7, 0.94, 0.18, 0.48, 10, 0.2, vertical=True)
    horn(cv, 0.8, 0.29, 0.06, 10)
    fd = person(cv, 0.75, 0.6, 0.44, d=-1, cloth='#8a2a2a', skin=SK['fair'], lean=0.06, arms=([(0.06, -0.62), (0.12, -0.72)], [(0.16, -0.5), (0.26, -0.48)]),
                legs=None, robe='coat', expr='laugh', hair=None, wig='#ece6dc', blush=0.5)
    fiddle(cv, 0.665, 0.33, 0.07, -25)
    S(cv, line([(0.6, 0.39), (0.7, 0.29)], 0.004), '#d8c08a', bv=0.001, gl=0.3, sh=0.2, ol=0.45)
    S(cv, rect(0.705, 0.48, 0.775, 0.5), '#7a5432', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
    for (x, y, s_) in ((0.6, 0.27, 0.014), (0.56, 0.32, 0.012), (0.63, 0.21, 0.012), (0.53, 0.25, 0.011), (0.72, 0.15, 0.011)):
        S(cv, note_m(x, y, s_), '#1e1a2a', bv=0.002, gl=0.4, sh=0.15, ol=0.0)
    motion(cv, [arcpts(0.7, 0.33, 0.07, 0.07, 160, 220, 6), arcpts(0.7, 0.33, 0.1, 0.1, 160, 220, 6), arcpts(0.78, 0.29, 0.07, 0.07, 160, 220, 6)],
           '#ffffff', 0.004, 0.8)
    # the king ducking under the wave, held by two bathing women
    for (x, d_, cl) in ((0.35, 1, '#2a2a40'), (0.65, -1, '#3a2a3a')):
        dp = person(cv, x, 0.98, 0.5, d=d_, cloth=cl, skin=SK['fair'], sw=0.36, hw=0.34, sleeve=0.45, aw=0.085,
                    arms=([(0.1, -0.52), (0.18, -0.48)], [(0.12, -0.56), (0.2, -0.52)]), legs=None, robe='long', expr='grin', hair='short',
                    hairc='#5a3a22', look=(1, 0.4), blush=0.4)
        cap(cv, dp['head'][0], dp['head'][1], dp['hr'], 'bonnet', '#f4f0e6', d_)
    S(cv, ellp(0.5, 0.765, 0.075, 0.045), '#7a5a3a', bv=0.02, gl=0.3, sh=0.3, ol=0.55)
    back_head(cv, 0.505, 0.705, 0.04, '#ece6dc', SK['fair'], hair='short', tilt=15)
    wave = poly(cr([(0.7, 0.8), (0.68, 0.68), (0.62, 0.6), (0.53, 0.6), (0.46, 0.64), (0.44, 0.69), (0.5, 0.67), (0.56, 0.68), (0.6, 0.74), (0.6, 0.8)], 5, True))
    S(cv, wave, vgrad('#bff0e4', '#5ab4a4', 0.6, 0.8), bv=0.025, gl=0.6, sh=0.2, ol=0.4)
    foam = ells([(0.46 + 0.03 * k + 0.01 * math.sin(k * 2.3), 0.62 + 0.015 * math.cos(k * 1.7), 0.022, 0.016) for k in range(7)])
    S(cv, foam, '#ffffff', bv=0.01, gl=0.3, sh=0.1, ol=0.25)
    sp = Z()
    for (x, y, r) in ((0.42, 0.63, 0.008), (0.44, 0.58, 0.006), (0.5, 0.56, 0.007), (0.57, 0.55, 0.006), (0.4, 0.68, 0.006), (0.63, 0.57, 0.005)):
        sp = union(sp, ell(x, y, r))
    S(cv, sp, '#ffffff', bv=0.003, gl=0.5, sh=0.0, ol=0.25)
    wl = band(0.82, 1.1)
    cv.over(vgrad('#3a9a8c', '#1e6a64', 0.82, 1.0), wl * 0.72)
    cv.add('#ffffff', union(ellp(0.35, 0.82, 0.1, 0.012), ellp(0.65, 0.82, 0.1, 0.012), ellp(0.5, 0.81, 0.12, 0.014)) * 0.55)
    return fin(cv)


# ============================================================== ZD 12. TENNIS ON A SCREEN
def ctrl_box(cv, x, y, s):
    b = rrect(x - s * 0.5, y - s * 0.35, x + s * 0.5, y + s * 0.35, s * 0.1)
    S(cv, b, '#9aa4a8', bv=s * 0.12, gl=0.5, sh=0.35, ol=0.55)
    D(cv, ell(x - s * 0.15, y, s * 0.18), '#1e1e22', bv=s * 0.06, gl=0.5)
    D(cv, ell(x + s * 0.25, y, s * 0.09), '#d83a2a', bv=s * 0.04, gl=0.6)


@reg
def hz_zd_tennis_on_a_screen():
    cv = Canvas(8112)
    cv.fill(vgrad('#56665e', '#36443e', 0.0, 0.7))
    # racks of valve electronics
    for x0 in np.arange(XMIN, XMAX, 0.17):
        rk = rect(x0 + 0.006, 0.07, x0 + 0.16, 0.6)
        S(cv, rk, '#6c7c74', bv=0.006, gl=0.3, sh=0.35, ol=0.5)
        for y0 in (0.09, 0.22, 0.35, 0.48):
            pn = rect(x0 + 0.016, y0, x0 + 0.15, y0 + 0.11)
            D(cv, pn, '#56645e', bv=0.004, gl=0.2)
            for k in range(4):
                vx = x0 + 0.032 + k * 0.033
                vm = union(ell(vx, y0 + 0.04, 0.009, 0.012), rect(vx - 0.009, y0 + 0.04, vx + 0.009, y0 + 0.07))
                cv.over('#2a2a26', vm * 0.8)
                cv.glow(ell(vx, y0 + 0.055, 0.005), '#ff9a3a', 0.008, 0.7)
                cv.add('#ffc070', ell(vx, y0 + 0.055, 0.004) * 0.9)
            for k in range(2):
                dx = x0 + 0.05 + k * 0.06
                D(cv, ell(dx, y0 + 0.088, 0.012), '#e8e4d8', bv=0.003, gl=0.4)
                cv.over('#1e1e1e', line([(dx, y0 + 0.09), (dx + 0.008, y0 + 0.08)], 0.002))
    # the crowd around the bench, lit green
    gl_ = ('#8aff9a', 0.0, 1.0, 0.35)
    crowd = [(0.12, 0.47, 0.3, '#3a4a6a', SK['fair'], 'short', '#4a2a14', 'surprise', 1), (0.22, 0.44, 0.34, '#f2f2ee', SK['pale'], 'bald', '#8a8278', 'grin', 1),
             (0.31, 0.49, 0.26, '#c84a3a', SK['fair'], 'bun', '#8a5a2a', 'delight', 1), (0.4, 0.43, 0.32, '#5a4a3a', SK['tan'], 'short', '#1e1410', 'awe', 0),
             (0.5, 0.42, 0.3, '#3a6a4a', SK['fair'], 'tousled', '#c89a5a', 'grin', 0), (0.6, 0.43, 0.32, '#2a3a5a', SK['brown'], 'short', '#1e1410', 'delight', 0),
             (0.69, 0.48, 0.27, '#e8c04a', SK['fair'], 'long', '#3a2414', 'surprise', -1), (0.79, 0.44, 0.34, '#f2f2ee', SK['fair'], 'short', '#5a5048', 'calm', -1),
             (0.88, 0.47, 0.3, '#6a3a5a', SK['fair'], 'bun', '#2a1a10', 'awe', -1)]
    for (x, y, s, c, sk, hr_, hc, ex, d_) in crowd:
        r = s * 0.12
        S(cv, ellp(x, y + r * 2.2, r * 1.7, r * 1.4), c, bv=r * 0.4, gl=0.2, sh=0.3, ol=0.5)
        hm = hd(cv, x, y, r, sk, d=d_, expr=ex, hair=hr_, hairc=hc, look=(-d_ * 0.6 if d_ else 0.0, 0.8))
        if c == '#f2f2ee':
            glasses(cv, x, y, r, d=d_, kind='horn')
        rim(cv, hm, gl_[0], 0.0, 1.0, 0.35, 0.006)
    # the bench and the oscilloscope
    S(cv, rect(XMIN - 0.1, 0.6, XMAX + 0.1, 0.64), '#7a8a82', bv=0.006, gl=0.4, sh=0.4, ol=0.55)
    S(cv, rect(XMIN - 0.1, 0.64, XMAX + 0.1, 0.84), '#4e5c56', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    ob = rrect(0.375, 0.395, 0.625, 0.61, 0.012)
    S(cv, ob, '#5e6c66', bv=0.012, gl=0.35, sh=0.45, ol=0.6)
    for k in range(4):
        D(cv, ell(0.41 + 0.06 * k, 0.588, 0.01), '#2a2a2a', bv=0.003, gl=0.5)
    scr = ell(0.5, 0.49, 0.078)
    cv.shape(ell(0.5, 0.49, 0.088), '#2a302c', bevel=0.01, depth=-1, gloss=0.2, shadow=0, outline=0.55)
    cv.over(rgrad(0.5, 0.49, 0.08, '#0e3a1c', '#04140a'), scr)
    court = union(line([(0.44, 0.52), (0.56, 0.52)], 0.003), line([(0.5, 0.52), (0.5, 0.5)], 0.003))
    trail = [(0.46 + 0.06 * t, 0.505 - 0.11 * t * (1 - t) * 2.2) for t in np.linspace(0, 0.88, 12)]
    tm = Z()
    for i, p in enumerate(trail[:-1]):
        tm = union(tm, ell(p[0], p[1], 0.0016 + 0.0008 * i / 11.0) * (0.25 + 0.6 * i / 11.0))
    cv.glow(court, '#6aff80', 0.006, 0.8)
    cv.add('#b8ffc0', court)
    cv.add('#8aff9a', tm)
    dot = ell(trail[-1][0], trail[-1][1], 0.006)
    cv.glow(dot, '#aaffb0', 0.012, 1.0)
    cv.add('#f0fff0', dot)
    cv.add('#7aff8a', scr * 0.08)
    cv.add('#6aff80', rmask(0.5, 0.49, 0.45) ** 2 * 0.25)
    # the two players with their little boxes (seen from behind)
    for (x, bx, d_, coat, hc, hr_) in ((0.26, 0.37, 1, '#6a5a8a', '#3a2414', 'short'), (0.74, 0.63, -1, '#b8783a', '#1e1410', 'long')):
        cv.over('#1e1e1e', sline([(bx, 0.73), (bx + 0.02 * d_, 0.66), (0.5 - 0.06 * d_, 0.62)], 0.004) * 0.9)
        back_fig(cv, x, 1.08, 0.62, coat, hc, SK['fair'], hair=hr_, arms=[None, [(bx - 0.02 * d_, 0.86), (bx - 0.005 * d_, 0.76)]] if d_ > 0 else
                 [[(bx - 0.02 * d_, 0.86), (bx - 0.005 * d_, 0.76)], None], lit=('#9aff9a', 0.0, -1.0, 0.4))
        ctrl_box(cv, bx, 0.735, 0.07)
    return fin(cv)


# ============================================================== ZD 13. THE SCREEN THAT WENT ROUND THE HALL
@reg
def hz_zd_roller_coaster_screen():
    cv = Canvas(8113)
    cv.fill(vgrad('#080404', '#160a08', 0.0, 1.0))
    top = lambda x: 0.11 - 0.075 * (2 * x - 1) ** 2
    bot = lambda x: 0.56 + 0.07 * (2 * x - 1) ** 2
    X0, X1 = 0.07, 0.93

    def SP(u, v):
        x = X0 + (X1 - X0) * u
        return (x, top(x) + v * (bot(x) - top(x)))

    us = np.linspace(0, 1, 48)
    scr = poly([SP(u, 0) for u in us] + [SP(u, 1) for u in us[::-1]])
    cv.glow(scr, '#f2f8ff', 0.09, 0.75)
    # the picture: a blinding sky, the drop falling away in front, the next hill rising beyond
    cv.over(vgrad('#f4f9ff', '#ffffff', 0.0, 0.3), scr)
    hz = lambda u: 0.6 + 0.035 * math.sin(u * 5.0)
    land = poly([SP(u, hz(u)) for u in us] + [SP(u, 1) for u in us[::-1]])
    cv.over(vgrad('#d8e0cc', '#9aa88a', 0.35, 0.65), land)
    hill = [SP(u, v) for (u, v) in ((0.47, 0.84), (0.54, 0.6), (0.6, 0.4), (0.66, 0.27), (0.72, 0.24), (0.78, 0.3), (0.84, 0.48), (0.9, 0.66), (0.95, 0.8))]
    lat = []
    for (x, y) in hill[1:-1]:
        gy = top(x) + hz((x - X0) / (X1 - X0)) * (bot(x) - top(x))
        lat += [((x, y), (x, gy)), ((x - 0.025, y + 0.03), (x + 0.025, gy)), ((x + 0.025, y + 0.03), (x - 0.025, gy))]
    cv.over('#7a7e86', lines(lat, 0.003) * scr * 0.8)
    for dy in (0.0, 0.012):
        cv.over('#2a2a30', sline([(x, y + dy) for (x, y) in hill], 0.006) * scr)
    for (ua, ub) in ((0.29, 0.47), (0.71, 0.53)):
        cv.over('#1e1e24', poly([SP(ua - 0.025, 1.0), SP(ua + 0.025, 1.0), SP(ub + 0.004, 0.84), SP(ub - 0.004, 0.84)]) * scr)
    ties = []
    for k in range(8):
        t = (k / 7.0) ** 1.6
        v = 1.0 - 0.16 * t
        ties.append((SP(0.29 + 0.18 * t, v), SP(0.71 - 0.18 * t, v)))
    cv.over('#5a4a3a', lines(ties, 0.006) * scr * 0.9)
    cv.over('#d8322a', poly([SP(0.2, 1.0), SP(0.27, 0.93), SP(0.73, 0.93), SP(0.8, 1.0)]) * scr)
    cv.over('#8a1a14', poly([SP(0.24, 0.985), SP(0.29, 0.95), SP(0.71, 0.95), SP(0.76, 0.985)]) * scr * 0.6)
    # the screen strips and the two seams between the three projectors' panels
    cv.mul(lines([(SP(u, 0), SP(u, 1)) for u in np.linspace(0, 1, 52)], 0.0016) * scr, 0.1)
    cv.mul(lines([(SP(1 / 3.0, 0), SP(1 / 3.0, 1)), (SP(2 / 3.0, 0), SP(2 / 3.0, 1))], 0.0025) * scr, 0.1)
    # red velvet at the sides
    for (x0, x1, s_) in ((XMIN - 0.1, 0.09, 1), (0.91, XMAX + 0.1, -1)):
        dr = rect(x0, 0.0, x1, 0.8)
        cv.over(hgrad('#4a080c', '#8a161a', x0, x1) if s_ > 0 else hgrad('#8a161a', '#4a080c', x0, x1), dr)
        cv.mul(dr * np.clip(np.sin(XN * 170), 0, 1), 0.35)
        cv.add('#ffe8e8', dr * (hmask(x1 - 0.03, x1) if s_ > 0 else hmask(x0 + 0.03, x0)) * 0.15)
    # three projection beams crossing the dark
    dust = noise(cv.rng, 60, 2)
    for (sx, ua, ub) in ((0.28, 2 / 3.0, 1.0), (0.5, 1 / 3.0, 2 / 3.0), (0.72, 0.0, 1 / 3.0)):
        bm = poly([(sx - 0.01, 1.08), (sx + 0.01, 1.08), SP(ub, 0.96), SP(ub, 0.04), SP(ua, 0.04), SP(ua, 0.96)])
        cv.add('#d8e6ff', blur(bm, 0.006) * (0.16 + 0.12 * dust) * vmask(1.1, 0.35))
    # the audience: dark heads and raised hands against the white screen, red velvet seat backs
    lit = ('#f4f8ff', 0.0, -1.0, 0.75)
    rows = [(0.84, 0.34, 0.1, 0.05), (1.07, 0.52, 0.17, 0.0)]
    for ri, (base, s, step, off) in enumerate(rows):
        xs = np.arange(0.1 + off, 0.95, step)
        for i, x in enumerate(xs):
            hair = ['short', 'bun', 'bald', 'long', 'short'][(i + ri) % 5]
            sy = base - 0.64 * s
            arms = None
            if (i + ri) % 2 == 0:
                sp_ = 1 if (i % 4 == 0) else -1
                arms = [[(x - s * 0.2, sy - s * 0.18), (x - s * 0.24 - 0.02 * sp_, sy - s * 0.44)], [(x + s * 0.2, sy - s * 0.18), (x + s * 0.25, sy - s * 0.45)]]
            back_fig(cv, x, base, s, ['#141016', '#1a1214', '#12141a'][(i + ri) % 3], '#0c0806', '#2a1e1a', hair=hair, arms=arms, lit=lit,
                     tilt=((i % 3) - 1) * 10, hat=('bowler' if (i + 2 * ri) % 5 == 1 else None), hatc='#0e0e12', sh=0.2)
        sb = rect(XMIN - 0.1, base - s * 0.3, XMAX + 0.1, base + 0.1)
        S(cv, sb, vgrad('#9a1a1e', '#3a0608', base - s * 0.3, base + 0.05), bv=0.012, gl=0.35, sh=0.45, ol=0.6)
        cv.mul(sb * lines([((x - step / 2, 0.0), (x - step / 2, 1.2)) for x in xs] + [((xs[-1] + step / 2, 0.0), (xs[-1] + step / 2, 1.2))], 0.004), 0.5)
        cv.add('#ffffff', sb * band(base - s * 0.3, base - s * 0.27) * 0.2)
    return fin(cv)


# ============================================================== ZD 14. SIGNED WITH A FORMULA
@reg
def hz_zd_signed_with_a_formula():
    cv = Canvas(8114)
    cv.fill(vgrad('#3e4246', '#22262a', 0.0, 0.8))
    cv.mul(lines([((XMIN, 0.7), (XMAX, 0.7))] + [((x, 0.7), (x, 0.82)) for x in np.arange(XMIN, XMAX, 0.12)], 0.004), 0.35)
    # the bidding screen: cold blue glow, bars but no figures
    sc = rect(0.64, 0.08, 0.92, 0.3)
    cv.glow(sc, '#6ab0ff', 0.04, 0.5)
    S(cv, sc, vgrad('#2a6ab8', '#123a7a', 0.08, 0.3), bv=0.004, gl=0.4, sh=0.4, ol=0.6)
    for k, L in enumerate((0.2, 0.14, 0.17, 0.09)):
        cv.add('#bfe0ff', rect(0.67, 0.11 + 0.045 * k, 0.67 + L, 0.13 + 0.045 * k) * 0.7)
        cv.add('#ffffff', ell(0.655, 0.12 + 0.045 * k, 0.007) * 0.7)
    # the portrait on its easel
    S(cv, union(line([(0.2, 0.62), (0.13, 0.98)], 0.016), line([(0.48, 0.62), (0.55, 0.98)], 0.016), line([(0.34, 0.1), (0.34, 0.98)], 0.014)), '#6a4a2a',
      bv=0.005, gl=0.3, sh=0.4, ol=0.55)
    fr = rect(0.11, 0.08, 0.57, 0.64)
    S(cv, fr, agrad('#f6d77a', '#9a6a18', 55), bv=0.03, gl=0.6, sh=0.5, ol=0.6)
    orn = Z()
    for (x, y) in ((0.13, 0.1), (0.55, 0.1), (0.13, 0.62), (0.55, 0.62)):
        orn = union(orn, ell(x, y, 0.022))
    S(cv, orn, '#f2c860', bv=0.01, gl=0.7, sh=0.2, ol=0.5)
    cvs = rect(0.155, 0.125, 0.525, 0.595)
    cv.over(rgrad(0.34, 0.3, 0.35, '#4a3a2c', '#1e1812'), cvs)
    sit = Z()
    sit = union(spoly([(0.2, 0.6), (0.22, 0.45), (0.28, 0.4), (0.4, 0.4), (0.46, 0.45), (0.49, 0.6)], 5))
    tmp = Canvas(1)
    tmp.img = cv.img.copy()
    tmp.over('#141210', sit * cvs)
    tmp.over('#ece6d8', ellp(0.34, 0.41, 0.055, 0.02) * cvs)
    face = ellp(0.34, 0.3, 0.06, 0.08)
    tmp.over('#e2c4a0', face)
    tmp.over('#2a2018', ellp(0.34, 0.235, 0.065, 0.04) * cvs)
    tmp.over('#5a4030', ells([(0.315, 0.29, 0.012, 0.006), (0.365, 0.29, 0.012, 0.006), (0.34, 0.345, 0.018, 0.006)]) * 0.7)
    sm = blur(tmp.img[..., 0] * 0 + 1, 0.0) if False else None
    for c in range(3):
        tmp.img[..., c] = ndi.gaussian_filter(tmp.img[..., c], 0.012 * U)
    smear = ndi.uniform_filter1d(tmp.img, int(0.05 * U), axis=0)
    zone = blur(ellp(0.36, 0.33, 0.07, 0.1), 0.01)
    tmp.img = tmp.img * (1 - zone[..., None] * 0.7) + smear * zone[..., None] * 0.7
    cv.img = cv.img * (1 - cvs[..., None]) + tmp.img * cvs[..., None]
    cv.add('#ffffff', cvs * blur(lines([((0.3, 0.26), (0.37, 0.36)), ((0.33, 0.24), (0.4, 0.33))], 0.004), 0.004) * 0.15)
    ink = union(arc(0.395, 0.56, 0.008, 0.018, 90, 270, 0.0035), line([(0.405, 0.545), (0.418, 0.575)], 0.003), line([(0.418, 0.545), (0.405, 0.575)], 0.003),
                line([(0.425, 0.56), (0.437, 0.56)], 0.003), ring(0.448, 0.56, 0.007, 0.009, 0.003), line([(0.46, 0.565), (0.47, 0.548)], 0.003),
                line([(0.47, 0.548), (0.48, 0.572)], 0.003), arc(0.492, 0.56, 0.008, 0.018, 270, 450, 0.0035), line([(0.398, 0.578), (0.49, 0.578)], 0.002))
    cv.over('#0a0806', ink * 0.95)
    cv.add('#fff0c0', cvs * rmask(0.3, 0.2, 0.35) * 0.08)
    # auctioneer at the rostrum, gavel raised
    au = person(cv, 0.8, 0.84, 0.58, d=-1, cloth='#1e2024', skin=SK['fair'], arms=([(0.1, -0.5), (0.18, -0.48)], [(0.12, -0.8), (0.08, -0.98)]),
                legs=None, robe=None, expr='shout', hair='short', hairc='#8a8278', look=(1, 0), coll='tie', tiec='#7a1e2a',
                lit=('#8ac0ff', 1.0, -0.6, 0.35))
    gv = union(line([(0.75, 0.29), (0.76, 0.22)], 0.007), rot(rrect(0.73, 0.2, 0.79, 0.225, 0.006), -8, 0.76, 0.212))
    S(cv, gv, '#6a3a1a', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    motion(cv, [arcpts(0.8, 0.3, 0.07, 0.07, 215, 245, 5), arcpts(0.8, 0.3, 0.09, 0.09, 215, 245, 5)], '#ffffff', 0.004, 0.7)
    ro = poly([(0.66, 0.6), (0.94, 0.6), (0.92, 0.88), (0.68, 0.88)])
    S(cv, ro, vgrad('#5a3a22', '#3a2414', 0.6, 0.88), bv=0.008, gl=0.3, sh=0.45, ol=0.55)
    D(cv, rect(0.65, 0.59, 0.95, 0.615), '#7a5432', bv=0.004, gl=0.4)
    D(cv, ell(0.8, 0.72, 0.035), '#c8a048', bv=0.008, gl=0.6)
    # telephone bidders at the long desk
    for (x, d_, c, hc, hr_) in ((0.1, 1, '#2a2e3a', '#3a2414', 'bun'), (0.27, 1, '#3a2a2a', '#1e1410', 'short'), (0.46, -1, '#24302a', '#8a6a3a', 'short')):
        b = person(cv, x, 0.98, 0.5, d=d_, cloth=c, skin=SK['fair'], arms=([(0.1, -0.44), (0.16, -0.36)], [(0.04, -0.66), (0.07, -0.76)]),
                   legs=None, robe=None, expr=['puzzled', 'shout', 'calm'][int(x * 10) % 3], hair=hr_, hairc=hc, look=(-1, 0), coll='tie',
                   tiec='#3a5a8a', lit=('#7ab4ff', -1.0, -0.4, 0.4))
        hx, hy = b['head']
        hr = b['hr']
        ph = union(line([(hx - d_ * hr * 0.2, hy - hr * 0.1), (hx + d_ * hr * 0.9, hy + hr * 1.3)], hr * 0.35), ell(hx - d_ * hr * 0.25, hy - hr * 0.1, hr * 0.3),
                   ell(hx + d_ * hr * 0.95, hy + hr * 1.35, hr * 0.3))
        S(cv, ph, '#1a1a1e', bv=0.003, gl=0.6, sh=0.2, ol=0.5)
    dk = rect(XMIN - 0.1, 0.83, 0.6, 0.87)
    S(cv, dk, '#8a8a90', bv=0.005, gl=0.4, sh=0.45, ol=0.55)
    S(cv, rect(XMIN - 0.1, 0.87, 0.58, 1.1), '#2e3036', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    return fin(cv)


# ============================================================== ZD 15. SEALED UNTIL 8113
def jar_glass(cv, x, base, w, h, liquid='#c88a2a'):
    m = rrect(x - w / 2, base - h, x + w / 2, base, w * 0.2)
    cv.over('#e8f0f0', m * 0.25)
    cv.over(liquid, m * band(base - h * 0.7, base) * 0.75)
    cv.over('#ffffff', m * rect(x - w * 0.35, base - h * 0.9, x - w * 0.22, base - h * 0.1) * 0.5)
    cv.over('#2a2a2e', edge_m(m, 5) * 0.8)
    S(cv, rrect(x - w * 0.55, base - h - 0.012, x + w * 0.55, base - h + 0.004, 0.003), '#8a8e94', bv=0.003, gl=0.6, sh=0.2, ol=0.5)


@reg
def hz_zd_sealed_until_8113():
    cv = Canvas(8115)
    n = noise(cv.rng, 10, 4)
    cv.fill(vgrad('#5c5650', '#3a3632', 0.0, 1.0))
    cv.img = np.clip(cv.img * (0.7 + 0.6 * n[..., None]), 0, 1)
    cr_ = noise(cv.rng, 6, 3)
    cv.mul(np.clip(1 - np.abs(cr_ - 0.5) * 60, 0, 1), 0.5)
    # the vault, cut away: shelves of things in amber light (left)
    vt = rect(0.08, 0.17, 0.5, 0.84)
    cv.shape(vt, rgrad(0.3, 0.45, 0.5, '#f2b860', '#7a4a1e'), bevel=0.012, depth=-1, gloss=0.1, shadow=0, outline=0.6)
    for y in (0.36, 0.56, 0.76):
        S(cv, rect(0.08, y, 0.5, y + 0.016), '#8a6a44', bv=0.004, gl=0.3, sh=0.45, ol=0.55)
    for k, x in enumerate(np.arange(0.12, 0.28, 0.026)):
        dm = ell(x, 0.31, 0.024, 0.048)
        S(cv, dm, '#b8d4e0', bv=0.008, gl=0.8, sh=0.3, ol=0.55)
        cv.over('#4a6a7a', ring(x, 0.31, 0.012, 0.024, 0.003) * 0.7)
    jar_glass(cv, 0.34, 0.36, 0.06, 0.09, '#c88a2a')
    jar_glass(cv, 0.43, 0.36, 0.05, 0.07, '#6a9a4a')
    ts = rrect(0.13, 0.48, 0.25, 0.56, 0.02)
    S(cv, ts, hgrad('#f8fafc', '#8a929a', 0.13, 0.25), bv=0.015, gl=0.9, sh=0.35, ol=0.55)
    cv.over('#2a2a2e', rects([(0.16, 0.475, 0.22, 0.485), (0.16, 0.465, 0.22, 0.47)]) * 0.0)
    cv.over('#2a2a2e', union(rrect(0.155, 0.48, 0.225, 0.489, 0.003), rrect(0.155, 0.492, 0.225, 0.5, 0.003)) * 0.0)
    D(cv, union(rrect(0.15, 0.473, 0.23, 0.48, 0.003)), '#2a2a2e', bv=0.002, gl=0.3)
    D(cv, rect(0.25, 0.51, 0.265, 0.52), '#2a2a2e', bv=0.002, gl=0.5)
    jar_glass(cv, 0.33, 0.56, 0.05, 0.075, '#a83a2a')
    jar_glass(cv, 0.41, 0.56, 0.07, 0.11, '#d8c070')
    vm = rect(0.14, 0.64, 0.3, 0.76)
    S(cv, vm, '#3a3e48', bv=0.008, gl=0.4, sh=0.4, ol=0.55)
    S(cv, union(rect(0.3, 0.66, 0.33, 0.7), ell(0.33, 0.68, 0.02, 0.02)), '#8a6a3a', bv=0.006, gl=0.5, sh=0.3, ol=0.55)
    S(cv, union(line([(0.18, 0.69), (0.18, 0.66)], 0.01), line([(0.18, 0.66), (0.11, 0.66)], 0.008), ell(0.11, 0.66, 0.009)), '#c8a048', bv=0.003, gl=0.6, sh=0.3, ol=0.5)
    D(cv, ell(0.25, 0.7, 0.025), '#d8e4ec', bv=0.006, gl=0.8)
    for x in (0.38, 0.45):
        S(cv, rrect(x - 0.03, 0.66, x + 0.03, 0.76, 0.004), ['#7a2a2a', '#2a4a6a'][int(x * 10) % 2], bv=0.006, gl=0.3, sh=0.35, ol=0.55)
    cv.add('#ffc870', vt * rmask(0.3, 0.3, 0.5) * 0.15)
    # the wall in section and the steel door
    wl = rect(0.5, 0.0, 0.6, 1.0)
    cv.over('#2e2a26', wl * 0.85)
    dr = poly([(0.505, 0.18), (0.6, 0.15), (0.6, 0.87), (0.505, 0.84)])
    S(cv, dr, hgrad('#c8d0d8', '#eef2f6', 0.505, 0.6), bv=0.01, gl=0.8, sh=0.3, ol=0.6)
    cv.mul(dr * np.clip(np.sin(YN * 900 + noise(cv.rng, 40, 1) * 4), 0, 1), 0.08)
    for y in (0.28, 0.5, 0.72):
        D(cv, ellp(0.58, y, 0.012, 0.02), '#9aa2aa', bv=0.004, gl=0.7)
    # the corridor side: plaque with a long inscription, the welder kneeling
    pq = rect(0.66, 0.16, 0.9, 0.42)
    S(cv, pq, agrad('#e8eef4', '#8a949e', 55), bv=0.008, gl=0.6, sh=0.45, ol=0.6)
    scribble(cv, 0.68, 0.18, 0.88, 0.4, 11, '#2a2e34', 0.0028, 0.85, np.random.default_rng(8113))
    fl = band(0.84, 1.1) * hmask(0.58, 0.6)
    cv.over(vgrad('#4a4640', '#2a2622', 0.84, 1.0), fl)
    wd = person(cv, 0.76, 0.98, 0.56, d=-1, cloth='#5a4a3a', skin=SK['fair'], neck=(0.74, 0.62), hip=(0.77, 0.8),
                arms=([(0.1, -0.5), (0.2, -0.56)], [(0.12, -0.48), (0.24, -0.52)]), legs=([(-0.06, -0.12), (0.1, -0.02)], [(0.05, -0.2), (0.16, 0.0)]),
                legc='#3a3a40', robe=None, expr='calm', hair='short', hairc='#2a1a10')
    hx, hy = wd['head']
    hr = wd['hr']
    S(cv, rrect(hx - hr * 1.15, hy - hr * 1.2, hx + hr * 0.9, hy + hr * 1.25, hr * 0.3), '#2a2a2a', bv=hr * 0.3, gl=0.4, sh=0.2, ol=0.6)
    D(cv, rect(hx - hr * 1.0, hy - hr * 0.3, hx - hr * 0.2, hy + hr * 0.15), '#1a3a2a', bv=0.002, gl=0.8)
    D(cv, poly(Lp(0.77, 0.98, 0.56, -1, [(-0.12, -0.6), (0.1, -0.6), (0.14, -0.2), (-0.1, -0.22)])), '#7a5a3a', bv=0.008, gl=0.2)
    S(cv, line([(0.645, 0.67), (0.61, 0.6)], 0.012), '#3a3a40', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    hand(cv, 0.645, 0.672, 0.016, '#4a3a2a')
    cv.over('#1e1e22', sline([(0.65, 0.68), (0.72, 0.86), (0.9, 0.9)], 0.006) * 0.9)
    # the arc and its shower of sparks
    tip = (0.605, 0.595)
    cv.glow(ell(tip[0], tip[1], 0.02), '#a8d8ff', 0.08, 1.0)
    cv.add('#ffffff', ell(tip[0], tip[1], 0.012, soft=1.5))
    rng = np.random.default_rng(81)
    sp = []
    for k in range(34):
        a = math.radians(rng.uniform(-200, 20))
        L = rng.uniform(0.04, 0.2)
        pts = [(tip[0] + math.cos(a) * L * t, tip[1] + math.sin(a) * L * t + 0.25 * (L * t) ** 2 * 6) for t in np.linspace(0.15, 1, 6)]
        sp.append(line(pts, 0.0035))
    spm = union(*sp)
    cv.glow(spm, '#ffd27a', 0.006, 0.8)
    cv.add('#fff6dc', spm)
    cv.add('#cfe6ff', rmask(tip[0], tip[1], 0.45) ** 2 * 0.35)
    rim(cv, wd['mask'], '#cfe6ff', -1.0, -0.2, 0.5, 0.006)
    return fin(cv)


# ====================================================================================== ZE
# ============================================================== ZE 1. THE MAN WITH THE WATER JAR (tomb-painting style)
def F(cv, m, col, ol=0.8, ow=0.0045):
    """Flat fill with a dark outline, as on a painted plaster wall."""
    cv.shape(m, col, bevel=0, gloss=0, shadow=0, outline=ol, ow=ow, grad=0)


def eg_man(cv, x, base, s, lean=0.0, arms=None, skin='#b0582e', kilt='#f4efe2', wig='#1e1a1a'):
    """Egyptian profile figure facing right: striding legs, frontal shoulders, profile head with a short wig.
    arms: list of two absolute hand points (default: both forward at chest height)."""
    L = lean * s
    hip = (x, base - 0.46 * s)
    F(cv, union(line([hip, (x - 0.13 * s, base - 0.01)], 0.06 * s), line([hip, (x + 0.15 * s, base - 0.01)], 0.06 * s)), skin)
    F(cv, union(ellp(x - 0.15 * s, base - 0.01, 0.05 * s, 0.018 * s), ellp(x + 0.17 * s, base - 0.01, 0.05 * s, 0.018 * s)), skin)
    sh_l, sh_r = (x - 0.1 * s + L, base - 0.82 * s), (x + 0.12 * s + L, base - 0.82 * s)
    A = arms or [(x + 0.32 * s + L, base - 0.66 * s), (x + 0.34 * s + L, base - 0.6 * s)]
    F(cv, line([sh_l, ((sh_l[0] + A[0][0]) / 2, (sh_l[1] + A[0][1]) / 2 + 0.06 * s), A[0]], 0.05 * s), darken(skin, 0.12))
    tor = poly([sh_l, sh_r, (x + 0.06 * s + L * 0.5, base - 0.55 * s), (x - 0.05 * s + L * 0.5, base - 0.55 * s)])
    F(cv, tor, skin)
    F(cv, poly([(x - 0.08 * s, base - 0.58 * s), (x + 0.08 * s, base - 0.58 * s), (x + 0.14 * s, base - 0.36 * s), (x - 0.1 * s, base - 0.36 * s)]), kilt)
    hx, hy = x + 0.03 * s + L * 1.1, base - 0.95 * s
    F(cv, line([(hx - 0.01 * s, hy + 0.05 * s), (x + 0.01 * s + L, base - 0.82 * s)], 0.06 * s), skin)
    F(cv, ellp(hx, hy, 0.075 * s, 0.085 * s), skin)
    F(cv, union(ellp(hx - 0.02 * s, hy - 0.02 * s, 0.08 * s, 0.075 * s) * (XN < hx + 0.03 * s), rect(hx - 0.1 * s, hy - 0.02 * s, hx - 0.01 * s, hy + 0.07 * s)), wig)
    cv.over('#ffffff', ell(hx + 0.04 * s, hy - 0.01 * s, 0.014 * s, 0.009 * s))
    cv.over('#000000', ell(hx + 0.045 * s, hy - 0.01 * s, 0.006 * s))
    F(cv, line([sh_r, ((sh_r[0] + A[1][0]) / 2, (sh_r[1] + A[1][1]) / 2 + 0.06 * s), A[1]], 0.05 * s), skin)
    F(cv, union(ell(A[0][0], A[0][1], 0.03 * s), ell(A[1][0], A[1][1], 0.03 * s)), skin)


def eg_border(cv, y0, y1):
    cols = ['#2a5aa8', '#f4efe2', '#b8402a', '#f4efe2', '#3a8a5a', '#f4efe2', '#e0b030', '#f4efe2']
    for i, x in enumerate(np.arange(XMIN, XMAX, 0.03)):
        F(cv, rect(x, y0, x + 0.03, y1), cols[i % len(cols)], ol=0.6, ow=0.003)


@reg
def hz_ze_water_pourer():
    cv = Canvas(8201)
    cv.fill('#e6d2a2')
    texture(cv, band(-1, 2), 0.14, 22)
    cv.mul(np.clip((noise(cv.rng, 3, 2) - 0.55) * 3, 0, 1), 0.12)
    eg_border(cv, 0.06, 0.095)
    eg_border(cv, 0.905, 0.94)
    # registers of haulers on the right
    for rb in (0.35, 0.6):
        F(cv, rect(0.54, rb, XMAX + 0.1, rb + 0.01), '#8a5a2a', ol=0.5, ow=0.003)
    sand = rect(XMIN - 0.1, 0.84, XMAX + 0.1, 0.905)
    F(cv, sand, '#d8a24a', ol=0.6, ow=0.003)
    cv.mul(sand * np.clip((noise(cv.rng, 40, 1) - 0.5) * 3, 0, 1), 0.15)
    # wet patch where the water falls
    cv.over('#7a5022', ellp(0.6, 0.855, 0.075, 0.014) * 0.85)
    for rb in (0.35, 0.6, 0.845):
        ry = rb - 0.12
        F(cv, line([(0.5, 0.74 if rb > 0.8 else 0.745), (0.58, ry)], 0.006), '#c89a5a', ol=0.6, ow=0.003)
        F(cv, line([(0.58, ry), (XMAX + 0.1, ry)], 0.006), '#c89a5a', ol=0.6, ow=0.003)
        for x in (0.62, 0.73, 0.84, 0.95):
            eg_man(cv, x, rb, 0.2, lean=0.12, arms=[(x + 0.05, ry), (x + 0.075, ry)])
    # the colossus on its sledge
    F(cv, union(rect(0.07, 0.775, 0.48, 0.8), poly([(0.46, 0.8), (0.5, 0.8), (0.53, 0.76), (0.51, 0.75), (0.47, 0.775)])), '#a8743a')
    F(cv, rect(0.09, 0.735, 0.44, 0.775), '#d8d0bc')
    st = '#ece6d4'
    F(cv, rect(0.1, 0.45, 0.24, 0.735), '#ddd6c2')
    cv.over('#7a6a50', rect(0.12, 0.47, 0.22, 0.715) * 0.0)
    F(cv, poly([(0.2, 0.45), (0.37, 0.46), (0.37, 0.52), (0.2, 0.52)]), st)
    F(cv, rect(0.315, 0.5, 0.37, 0.72), st)
    F(cv, rect(0.31, 0.71, 0.43, 0.735), st)
    F(cv, poly([(0.16, 0.27), (0.28, 0.27), (0.27, 0.46), (0.19, 0.46)]), st)
    F(cv, line([(0.255, 0.3), (0.265, 0.44), (0.35, 0.455)], 0.034), st)
    F(cv, ell(0.25, 0.2, 0.048, 0.056), st)
    F(cv, union(ellp(0.235, 0.19, 0.055, 0.052) * (XN < 0.27), rect(0.185, 0.19, 0.24, 0.29)), '#8a96a8')
    cv.over('#2a2a2a', ell(0.282, 0.192, 0.006))
    F(cv, rect(0.282, 0.24, 0.294, 0.268), '#8a96a8', ol=0.6, ow=0.003)
    cv.over('#5a4a3a', lines([((0.12, 0.5), (0.4, 0.74)), ((0.12, 0.74), (0.4, 0.5)), ((0.14, 0.3), (0.3, 0.74))], 0.004) * 0.8)
    # the water pourer on the front of the sledge
    eg_man(cv, 0.455, 0.775, 0.26, lean=0.05, arms=[(0.53, 0.6), (0.54, 0.64)])
    jm = rot(union(ellp(0.545, 0.615, 0.03, 0.04), rect(0.535, 0.565, 0.555, 0.585)), -55, 0.545, 0.61)
    F(cv, jm, '#b8603a')
    wt = union(sline([(0.575, 0.585), (0.59, 0.64), (0.6, 0.72), (0.6, 0.845)], 0.008), *[ell(0.59 + 0.012 * k, 0.86 - 0.008 * (k % 2), 0.004) for k in range(-2, 3)])
    cv.over('#4a8ad8', wt)
    cv.over('#cfe6ff', sline([(0.577, 0.59), (0.589, 0.64), (0.597, 0.72)], 0.003) * 0.7)
    return fin(cv)


# ============================================================== ZE 2. SMOKE THAT RISES LIKE A STAFF
@reg
def hz_ze_smoke_column():
    cv = Canvas(8202)
    cv.fill(vgrad('#f2e6c4', '#e8d4a4', 0.0, 0.2))
    wall = band(0.16, 0.74)
    cv.over(vgrad('#dcb878', '#b8904e', 0.16, 0.74), wall)
    bricks(cv, wall, 0.16, 0.74, 0.07, 0.16, 0.25, 0.004)
    texture(cv, wall, 0.12, 14)
    S(cv, band(0.14, 0.17), '#e8cc90', bv=0.006, gl=0.2, sh=0.35, ol=0.5)
    for x0 in (0.04, 0.74):
        dw = rect(x0, 0.3, x0 + 0.2, 0.74)
        cv.shape(dw, vgrad('#5a3e22', '#3a2614', 0.3, 0.74), bevel=0.01, depth=-1, gloss=0.1, shadow=0, outline=0.55)
        S(cv, rect(x0 - 0.02, 0.27, x0 + 0.22, 0.31), '#e2c486', bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    pv = band(0.74, 1.1)
    cv.over(vgrad('#e2c88e', '#b89660', 0.74, 1.0), pv)
    cv.mul(pv * lines([((XMIN, 0.8), (XMAX, 0.8)), ((XMIN, 0.89), (XMAX, 0.89))] + [((x, 0.74), (x - 0.05, 1.0)) for x in np.arange(XMIN, XMAX + 0.1, 0.16)], 0.003), 0.25)
    # foreign perfumers with their drifting smoke (right, behind)
    for (x, c, ex, d_, arms) in ((0.91, '#c8a83a', 'puzzled', -1, 'down'), (0.84, '#8a3a5a', 'awe', -1, 'fold'),
                                  (0.76, '#2a7a8a', 'surprise', -1, ([(-0.06, -0.5), (-0.04, -0.38)], [(0.12, -0.62), (0.25, -0.67)]))):
        person(cv, x, 0.76, 0.32, d=d_, cloth=c, skin=SK['tan'], arms=arms, legs='stand', robe='long',
               expr=ex, hair='short', hairc='#1e1410', beard=('short' if x != 0.84 else None), beardc='#1e1410', hat=('wrap' if x == 0.91 else None),
               hatc='#f2ece0', look=(1, -0.6))
    S(cv, union(line([(0.655, 0.685), (0.635, 0.765)], 0.006), line([(0.655, 0.685), (0.675, 0.765)], 0.006), ellp(0.655, 0.68, 0.03, 0.01)), '#9a7a3a',
      bv=0.003, gl=0.5, sh=0.3, ol=0.5)
    cv.glow(ellp(0.655, 0.675, 0.02, 0.006), '#ff9a3a', 0.012, 0.7)
    drift = [(0.655, 0.67), (0.66, 0.625), (0.685, 0.59), (0.74, 0.575), (0.8, 0.57), (0.86, 0.555), (0.92, 0.54), (0.98, 0.52)]
    dm_ = blur(sline(drift, 0.022), 0.008)
    cv.over('#efeae2', np.clip(dm_ * 1.4, 0, 1) * 0.72)
    puff(cv, [(0.76, 0.565, 0.02), (0.84, 0.55, 0.024), (0.92, 0.535, 0.026), (0.7, 0.58, 0.016)], '#f2eee6', 0.55, 0.01)
    cv.mul(blur(sline([(x, y + 0.012) for (x, y) in drift[2:]], 0.004), 0.004), 0.12)
    # the bronze altar and the straight column of smoke
    alt = rect(0.42, 0.6, 0.58, 0.8)
    S(cv, alt, hgrad('#f6d070', '#9a6a1e', 0.42, 0.58), bv=0.012, gl=0.6, sh=0.45, ol=0.6)
    for (x0, x1) in ((0.41, 0.59),):
        S(cv, rect(x0, 0.585, x1, 0.61), '#e8b84a', bv=0.005, gl=0.6, sh=0.3, ol=0.55)
        S(cv, rect(x0, 0.78, x1, 0.81), '#c8962e', bv=0.005, gl=0.5, sh=0.3, ol=0.55)
    S(cv, union(*[poly([(x - 0.012, 0.588), (x, 0.56), (x + 0.012, 0.588)]) for x in (0.42, 0.58)]), '#f2c860', bv=0.004, gl=0.7, sh=0.2, ol=0.55)
    cv.over('#7a4a14', rect(0.46, 0.65, 0.54, 0.74) * 0.5)
    cv.glow(ellp(0.5, 0.585, 0.05, 0.01), '#ff9a3a', 0.02, 0.8)
    colm = rect(0.475, -0.1, 0.525, 0.59)
    sm = blur(colm, 0.006)
    cv.over('#fbf8f0', sm * 0.92)
    cv.mul(sm * np.clip(np.sin(XN * 300 + noise(cv.rng, 20, 1) * 3), 0, 1) * vmask(0.6, 0.0), 0.05)
    cv.glow(colm, '#ffffff', 0.02, 0.3)
    # the incense maker beside the altar
    im = person(cv, 0.28, 0.97, 0.62, d=1, cloth='#ece4d0', skin=SK['olive'], arms=([(0.06, -0.5), (0.12, -0.44)], [(0.16, -0.6), (0.24, -0.62)]),
                legs='stand', robe='long', robec='#e2d8c0', expr='serene', hair='short', hairc='#1e1410', beard='full', beardc='#1e1410', look=(1, -0.6),
                hat='wrap', hatc='#f2ece0')
    S(cv, union(ellp(0.44, 0.575, 0.03, 0.009), line([(0.41, 0.585), (0.43, 0.578)], 0.006)), '#c89a3a', bv=0.003, gl=0.6, sh=0.2, ol=0.5)
    cv.over('#7a4a20', ells([(0.437, 0.57, 0.006, 0.004), (0.447, 0.568, 0.005, 0.003)]))
    # baskets of spices and resins
    basket(cv, 0.12, 0.86, 0.14, 0.08, '#b88a4a', fill='olives', fillc='#c8822a', seed=1, fill_r=0.011)
    basket(cv, 0.68, 0.9, 0.13, 0.07, '#a87a3a', fill='olives', fillc='#a83a1e', seed=2, fill_r=0.009)
    basket(cv, 0.84, 0.92, 0.14, 0.07, '#b88a4a', fill='olives', fillc='#ead494', seed=3, fill_r=0.01)
    cv.add('#fff0c8', rmask(0.5, 0.3, 0.6) ** 2 * 0.25)
    return fin(cv)


# ============================================================== ZE 3. FIRE AND VINEGAR
def amphora_m(x, y, s, ang=0.0):
    m = union(ellp(x, y, s * 0.22, s * 0.36), rect(x - s * 0.06, y - s * 0.55, x + s * 0.06, y - s * 0.3),
              sline([(x - s * 0.06, y - s * 0.48), (x - s * 0.17, y - s * 0.45), (x - s * 0.17, y - s * 0.3)], s * 0.04),
              sline([(x + s * 0.06, y - s * 0.48), (x + s * 0.17, y - s * 0.45), (x + s * 0.17, y - s * 0.3)], s * 0.04),
              poly([(x - s * 0.08, y + s * 0.3), (x + s * 0.08, y + s * 0.3), (x, y + s * 0.5)]))
    return rot(m, ang, x, y)


@reg
def hz_ze_fire_and_vinegar():
    cv = Canvas(8203)
    cv.fill(vgrad('#9ab4cc', '#e6eef2', 0.0, 0.45))
    K.mountains(cv, 0.42, '#8a92a4', n=4, height=0.3, snow=True)
    # the rock walls of the pass
    lw = poly([(XMIN - 0.1, 0.3), (0.06, 0.34), (0.16, 0.48), (0.22, 0.62), (0.3, 0.7), (0.3, 1.1), (XMIN - 0.1, 1.1)])
    S(cv, lw, vgrad('#7a7670', '#4a4640', 0.3, 1.0), bv=0.02, gl=0.1, sh=0.4, ol=0.55)
    rk = poly([(0.4, 0.86), (0.42, 0.5), (0.47, 0.3), (0.56, 0.17), (0.7, 0.12), (0.85, 0.15), (XMAX + 0.1, 0.12), (XMAX + 0.1, 0.86)])
    S(cv, rk, vgrad('#8a8680', '#5a5650', 0.12, 0.86), bv=0.03, gl=0.15, sh=0.45, ol=0.6)
    texture(cv, union(lw, rk), 0.25, 12)
    cvk = lines([((0.55, 0.25), (0.6, 0.4)), ((0.6, 0.4), (0.58, 0.55)), ((0.7, 0.2), (0.74, 0.36)), ((0.74, 0.36), (0.82, 0.45)), ((0.86, 0.2), (0.9, 0.34))], 0.004)
    cv.mul(cvk * rk, 0.5)
    cv.over('#f4f8fc', rk * band(0.1, 0.2) * np.clip((noise(cv.rng, 20, 2) - 0.45) * 4, 0, 1) * 0.8)
    # the stone glowing red over the fire
    hot = rk * np.clip(1 - np.sqrt(((XN - 0.72) / 0.32) ** 2 + ((YN - 0.66) / 0.3) ** 2), 0, 1)
    cv.over('#d8320e', np.clip(hot * 1.6, 0, 1) ** 0.8 * 0.85)
    cv.add('#ffb040', hot ** 1.2 * 0.75)
    cv.mul(cvk * hot, 0.0)
    cv.add('#ffe080', cvk * hot * 1.2)
    # snowy road
    rd = band(0.86, 1.1)
    cv.over(vgrad('#c8ccd4', '#8a8e98', 0.86, 1.0), rd)
    cv.over('#f4f8fc', rd * np.clip((noise(cv.rng, 16, 2) - 0.5) * 4, 0, 1) * 0.7)
    # the great log fire
    bonfire(cv, 0.7, 0.86, 0.46, 0.34, seed=83)
    logs = Z()
    for (p0, p1) in (((0.47, 0.9), (0.9, 0.86)), ((0.5, 0.85), (0.93, 0.9)), ((0.58, 0.83), (0.82, 0.86))):
        logs = union(logs, line([p0, p1], 0.032))
    S(cv, logs, '#4a2e1a', bv=0.012, gl=0.2, sh=0.4, ol=0.6)
    rim(cv, logs, '#ff9a3a', 0.0, -1.0, 0.9, 0.008)
    cv.mul(logs * lines([((x, 0.8), (x + 0.01, 0.95)) for x in np.arange(0.48, 0.94, 0.03)], 0.003), 0.3)
    for (x, y) in ((0.47, 0.9), (0.93, 0.9), (0.9, 0.86)):
        D(cv, ell(x, y, 0.016), '#c87a3a', bv=0.005, gl=0.3)
        cv.over('#ff8a2a', ring(x, y, 0.008, 0.008, 0.003) * 0.8)
    cv.add('#ff9040', rmask(0.68, 0.72, 0.55) ** 2 * 0.45)
    # a workman on the ledge pours vinegar on the hot rock: steam
    S(cv, poly([(0.22, 0.6), (0.4, 0.58), (0.42, 0.63), (0.24, 0.65)]), '#6a6660', bv=0.006, gl=0.15, sh=0.4, ol=0.55)
    person(cv, 0.3, 0.6, 0.4, d=1, cloth='#a8402a', skin=SK['tan'], arms=([(0.12, -0.72), (0.24, -0.78)], [(0.16, -0.52), (0.26, -0.6)]),
           legs='wide', robe='tunic', expr='strain', hair='short', hairc='#1e1410', beard='short', beardc='#1e1410', lit=('#ffb060', 1.0, 0.2, 0.4))
    am = amphora_m(0.42, 0.37, 0.11, -100)
    S(cv, am, '#c0663a', bv=0.01, gl=0.4, sh=0.3, ol=0.55)
    S(cv, sline([(0.48, 0.39), (0.5, 0.42), (0.505, 0.47)], 0.008), '#8a2a3a', bv=0.002, gl=0.5, sh=0.1, ol=0.4)
    puff(cv, [(0.52, 0.42, 0.06), (0.58, 0.34, 0.07), (0.5, 0.3, 0.05), (0.64, 0.26, 0.06), (0.56, 0.22, 0.05), (0.7, 0.32, 0.05)], '#ffffff', 0.85, 0.012)
    puff(cv, [(0.55, 0.38, 0.04), (0.6, 0.29, 0.045)], '#fff4e0', 0.6, 0.008)
    # men with iron picks waiting
    for (x, b, s, c, hr_, ang) in ((0.12, 0.99, 0.58, '#7a5a3a', 'short', 1), (0.31, 0.985, 0.5, '#5a6a4a', 'tousled', 0)):
        p = person(cv, x, b, s, d=1, cloth=c, skin=SK['olive'], arms=([(0.08, -0.5), (0.06, -0.6)], [(0.12, -0.52), (0.1, -0.62)]),
                   legs='stand', robe='tunic', legc='#5a4a3a', expr=('awe' if ang else 'calm'), hair=hr_, hairc='#2a1a10', beard='short', beardc='#2a1a10',
                   look=(1, -1), lit=('#ffb060', 1.0, -0.2, 0.4))
        hx_ = x + 0.07 * s
        S(cv, union(line([(hx_, b - 0.62 * s), (hx_ - 0.05, b - 0.98 * s)], 0.008), poly([(hx_ - 0.1, b - 0.97 * s), (hx_ - 0.05, b - 1.0 * s), (hx_ + 0.03, b - 0.94 * s), (hx_ - 0.05, b - 0.965 * s)])),
          '#5a5a60', bv=0.003, gl=0.5, sh=0.3, ol=0.55)
        hand(cv, hx_, b - 0.6 * s, 0.014, SK['olive'])
    return fin(cv)


# ============================================================== ZE 4. FIRE FROM THE SUN
@reg
def hz_ze_sun_fire():
    cv = Canvas(8204)
    cv.fill(vgrad('#4a90d6', '#e6f0f4', 0.0, 0.62))
    sx, sy = 0.86, 0.12
    cv.add('#fff6d0', rmask(sx, sy, 0.6) ** 2 * 0.8)
    cv.over('#ffffff', ell(sx, sy, 0.05, soft=2.0))
    K.rays(cv, sx, sy, '#fff8e0', n=14, strength=0.25, length=0.6)
    # the round temple
    S(cv, rect(0.03, 0.6, 0.43, 0.67), '#ece6d8', bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    S(cv, rect(0.05, 0.57, 0.41, 0.6), '#f4efe4', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    cv.over(vgrad('#a89e8c', '#7a7262', 0.3, 0.57), rect(0.07, 0.3, 0.39, 0.57))
    S(cv, union(rect(0.17, 0.4, 0.29, 0.57), ell(0.23, 0.4, 0.06, 0.05)), '#4a3a2a', bv=0.006, gl=0.1, sh=0.2, ol=0.5)
    cv.add('#ff9a40', ell(0.23, 0.5, 0.03, 0.04) * 0.0)
    for t in np.linspace(-0.92, 0.92, 7):
        x = 0.23 + 0.17 * t
        w = 0.014 * math.sqrt(1 - t * t) + 0.006
        S(cv, rect(x - w, 0.3, x + w, 0.57), hgrad('#fffcf4', '#cfc6b4', x - w, x + w), bv=0.008, gl=0.3, sh=0.3, ol=0.5)
    ent = union(rect(0.05, 0.27, 0.41, 0.305), ellp(0.23, 0.305, 0.18, 0.025))
    S(cv, ent, '#f2ece0', bv=0.005, gl=0.2, sh=0.35, ol=0.55)
    roof = poly(cr([(0.04, 0.28), (0.12, 0.2), (0.23, 0.15), (0.34, 0.2), (0.42, 0.28)], 4, True))
    S(cv, roof, vgrad('#c89a5a', '#8a5a2a', 0.15, 0.28), bv=0.02, gl=0.5, sh=0.3, ol=0.55)
    cv.mul(roof * lines([((x, 0.15), (x + (x - 0.23) * 0.3, 0.29)) for x in np.arange(0.06, 0.42, 0.03)], 0.003), 0.3)
    # marble pavement
    pv = band(0.67, 1.1)
    cv.over(vgrad('#f2ece0', '#cfc6b4', 0.67, 1.0), pv)
    cv.mul(pv * lines([((XMIN, y), (XMAX, y)) for y in (0.72, 0.8, 0.9)] + [((x, 0.67), (x + (x - 0.5) * 0.4, 1.0)) for x in np.arange(XMIN, XMAX, 0.12)], 0.003), 0.2)
    # the bronze tripod with tinder
    tx, ty = 0.75, 0.66
    S(cv, union(line([(tx, ty), (tx - 0.06, 0.95)], 0.009), line([(tx, ty), (tx + 0.06, 0.95)], 0.009), line([(tx, ty), (tx, 0.95)], 0.008)), '#a8783a',
      bv=0.004, gl=0.6, sh=0.35, ol=0.55)
    S(cv, union(ellp(tx, ty, 0.06, 0.014), poly([(tx - 0.06, ty), (tx + 0.06, ty), (tx + 0.035, ty + 0.04), (tx - 0.035, ty + 0.04)])), '#c8903a', bv=0.006, gl=0.7, sh=0.35, ol=0.55)
    tinder = ells([(tx - 0.03 + 0.012 * k, ty - 0.01 - 0.006 * (k % 2), 0.014, 0.008) for k in range(6)])
    S(cv, tinder, '#d8b860', bv=0.004, gl=0.2, sh=0.2, ol=0.5)
    cv.mul(tinder * lines([((tx - 0.04 + 0.01 * k, ty - 0.02), (tx - 0.03 + 0.01 * k, ty)) for k in range(8)], 0.002), 0.3)
    steam(cv, tx, ty - 0.015, 0.2, n=2, w=0.01, a=0.5, spread=0.02, col='#d8d4cc')
    # the priestess holding the burning-mirror bowl up to the sun
    x, base, s = 0.42, 0.97, 0.66
    hx, hy, hr = x + 0.01 * s, base - 0.8 * s, 0.095 * s
    veil = union(ellp(hx - 0.15 * hr, hy - 0.1 * hr, 1.3 * hr, 1.35 * hr), poly([(hx - 1.25 * hr, hy), (hx + 0.1 * hr, hy), (hx - 0.4 * hr, hy + 3.4 * hr), (hx - 1.7 * hr, hy + 3.2 * hr)]))
    S(cv, veil, '#f6f4ee', bv=0.012, gl=0.25, sh=0.35, ol=0.55)
    pr = person(cv, x, base, s, d=1, cloth='#f8f6f0', skin=SK['fair'], arms=([(0.08, -0.84), (0.2, -0.98)], [(0.18, -0.8), (0.3, -0.92)]),
                legs='stand', robe='long', robec='#f2eee6', expr='serene', hair='short', hairc='#3a2a1c', look=(1, -1), shoe='#c8a060', sleeve=0.8,
                lit=('#fff6d0', 1.0, -1.0, 0.4))
    cap(cv, hx, hy, hr, 'skull', '#f8f6f0', 1)
    cv.over('#c83a3a', ellp(hx + 0.1 * hr, hy - 0.62 * hr, 0.85 * hr, 0.14 * hr, -8) * 0.85)
    bx, by = 0.6, 0.31
    bowl = ellp(bx, by, 0.085, 0.055, -35)
    S(cv, bowl, '#9a6a24', bv=0.006, gl=0.6, sh=0.35, ol=0.6)
    inner = ellp(bx + 0.004, by + 0.003, 0.075, 0.046, -35)
    cv.over(rgrad(bx + 0.02, by - 0.02, 0.09, '#fff6c8', '#c8902e'), inner)
    cv.add('#ffffff', ellp(bx + 0.02, by - 0.012, 0.025, 0.012, -35) * 0.9)
    for (hx_, hy_) in ((0.555, 0.33), (0.62, 0.36)):
        hand(cv, hx_, hy_, 0.014, SK['fair'])
    # light gathered to one bright point over the tinder
    fx, fy = tx - 0.005, ty - 0.03
    inc = poly([(sx - 0.03, sy + 0.02), (sx + 0.02, sy - 0.02), (bx + 0.07, by - 0.045), (bx - 0.06, by + 0.035)])
    cv.over('#fff2b0', blur(inc, 0.012) * 0.3)
    e0, e1 = (bx - 0.065, by + 0.035), (bx + 0.075, by - 0.045)
    cone = poly([e0, e1, (fx + 0.002, fy), (fx - 0.002, fy)])
    cv.over('#ffd860', blur(cone, 0.004) * 0.42)
    cv.add('#fff8d0', blur(cone, 0.004) * 0.35)
    cv.add('#ffffff', lines([(e0, (fx, fy)), (e1, (fx, fy))], 0.003) * 0.8)
    smoke_ = [(fx + 0.01 * math.sin(t * 9), fy - 0.03 - 0.22 * t) for t in np.linspace(0, 1, 12)]
    cv.over('#8a847a', blur(sline(smoke_, 0.014), 0.008) * 0.55)
    S(cv, flame_m(fx, ty - 0.01, 0.035, 0.2), '#ff8a20', bv=0.006, gl=0.4, sh=0.0, ol=0.2)
    cv.over('#ffe070', flame_m(fx, ty - 0.01, 0.02) * 0.9)
    cv.glow(ell(fx, fy, 0.012), '#ffb030', 0.05, 1.0)
    cv.add('#fff8c0', star(fx, fy, 0.04, 8, 0.25) * 0.9)
    cv.add('#ffffff', ell(fx, fy, 0.009, soft=1.2))
    sp = Z()
    for k in range(8):
        a = math.radians(k * 45 + 10)
        sp = union(sp, line([(fx + math.cos(a) * 0.012, fy + math.sin(a) * 0.012), (fx + math.cos(a) * 0.03, fy + math.sin(a) * 0.03)], 0.003))
    cv.add('#fff0a0', sp * 0.9)
    return fin(cv)


# ============================================================== ZE 5. THE STAR THAT ROSE AGAIN
def tiled_roof(cv, x0, x1, y_top, y_eave, lift=0.04, col='#2a2e36'):
    cx = (x0 + x1) / 2.0
    pts = [(x0 - 0.02, y_eave - lift), (x0 + 0.04, y_eave), (cx - (x1 - x0) * 0.32, y_top + 0.02), (cx, y_top), (cx + (x1 - x0) * 0.32, y_top + 0.02),
           (x1 - 0.04, y_eave), (x1 + 0.02, y_eave - lift), (x1 - 0.01, y_eave + 0.015), (x0 + 0.01, y_eave + 0.015)]
    m = poly(cr(pts, 5, True))
    S(cv, m, vgrad(lighten(col, 0.15), col, y_top, y_eave), bv=0.01, gl=0.35, sh=0.4, ol=0.6)
    cv.mul(m * lines([((x, y_top), (cx + (x - cx) * 1.25, y_eave + 0.02)) for x in np.linspace(x0, x1, 22)], 0.0025), 0.3)
    return m


@reg
def hz_ze_burning_kite():
    cv = Canvas(8205)
    cv.fill(vgrad('#040822', '#1c2c5c', 0.0, 0.7))
    K.stars(cv, 60, region=lambda x, y: y < 0.55)
    # the kite and its burning straw figure
    kx, ky = 0.7, 0.14
    kt = rot(rect(kx - 0.07, ky - 0.09, kx + 0.07, ky + 0.09), 12, kx, ky)
    S(cv, kt, '#efe6cc', bv=0.006, gl=0.2, sh=0.2, ol=0.6)
    cv.over('#d8322a', rot(ell(kx, ky - 0.055, 0.025), 12, kx, ky) * 0.95)
    cv.over(vgrad('#0a1030', '#14204a', 0.0, 0.4), rot(ell(kx, ky + 0.01, 0.028), 12, kx, ky))
    cv.over('#6a5030', rot(lines([((kx - 0.07, ky - 0.09), (kx + 0.07, ky + 0.09)), ((kx + 0.07, ky - 0.09), (kx - 0.07, ky + 0.09)), ((kx, ky - 0.09), (kx, ky + 0.09)),
                                   ((kx - 0.07, ky - 0.03), (kx + 0.07, ky - 0.03))], 0.003), 12, kx, ky) * kt * 0.7)
    fx, fy = 0.71, 0.3
    cv.over('#8a7a5a', line([(kx + 0.01, ky + 0.09), (fx, fy - 0.04)], 0.003))
    cv.glow(ell(fx, fy, 0.05), '#ff8a20', 0.12, 1.0)
    cv.add('#ffcf70', rmask(fx, fy, 0.35) ** 2 * 0.5)
    straw = union(line([(fx, fy - 0.03), (fx, fy + 0.04)], 0.012), line([(fx - 0.03, fy - 0.01), (fx + 0.03, fy - 0.01)], 0.01), ell(fx, fy - 0.035, 0.012))
    S(cv, straw, '#c89a40', bv=0.004, gl=0.3, sh=0.0, ol=0.5)
    fire(cv, fx, fy + 0.03, 0.09, n=5, rng=np.random.default_rng(85), glow=1.0)
    for k in range(10):
        a = math.radians(k * 36)
        cv.add('#ffe8a0', blur(line([(fx + math.cos(a) * 0.05, fy - 0.02 + math.sin(a) * 0.05), (fx + math.cos(a) * 0.1, fy - 0.02 + math.sin(a) * 0.1)], 0.003), 0.002) * 0.6)
    # the fortress gate pavilion and wall
    wl = band(0.6, 0.8)
    S(cv, wl, vgrad('#4a4a54', '#2e2e36', 0.6, 0.8), bv=0.008, gl=0.15, sh=0.4, ol=0.55)
    bricks(cv, wl, 0.6, 0.8, 0.035, 0.08, 0.3)
    S(cv, union(*[rect(x, 0.565, x + 0.05, 0.605) for x in np.arange(XMIN, XMAX, 0.08)]), '#4e4e58', bv=0.005, gl=0.2, sh=0.3, ol=0.55)
    S(cv, rect(0.5, 0.5, 0.84, 0.6), '#5a2a22', bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    for x in np.arange(0.52, 0.84, 0.065):
        S(cv, rect(x, 0.5, x + 0.012, 0.6), '#8a3a2a', bv=0.003, gl=0.3, sh=0.2, ol=0.5)
    tiled_roof(cv, 0.46, 0.88, 0.43, 0.5, lift=0.035)
    cv.add('#ff9a40', union(rect(0.46, 0.43, 0.88, 0.6), wl) * rmask(fx, fy, 0.55) * 0.3)
    # soldiers on the wall pointing up
    for (x, d_, up) in ((0.2, 1, True), (0.3, 1, False), (0.4, 1, True), (0.6, 1, True), (0.92, -1, True)):
        arms = ([(0.04, -0.82), (0.08, -0.98)], [(0.14, -0.8), (0.2, -0.95)]) if up else ([(0.08, -0.55), (0.06, -0.7)], 'down')
        if not up:
            arms = ([(0.08, -0.55), (0.06, -0.7)], [(0.1, -0.5), (0.1, -0.37)])
        p = person(cv, x, 0.6, 0.2, d=d_, cloth='#3a2e2a', skin=SK['tan'], arms=arms, legs=None, robe='tunic', expr='surprise', hair='short',
                   hairc='#141010', look=(1, -1), lit=('#ffb060', 1.0, -1.0, 0.5))
        cap(cv, p['head'][0], p['head'][1], p['hr'], 'conical', '#2a2a30', d_)
        if not up:
            S(cv, line([(x + 0.02, 0.34), (x + 0.02, 0.6)], 0.004), '#7a6a5a', bv=0.001, gl=0.3, sh=0.2, ol=0.5)
    # the general holding the kite line
    gx, gb, gs = 0.22, 1.04, 0.66
    cv.over('#c8b890', line([(kx, ky + 0.09), (0.31, 0.52)], 0.0028) * 0.9)
    g = person(cv, gx, gb, gs, d=1, cloth='#6a5a3a', skin=SK['tan'], sw=0.32, arms=([(0.06, -0.62), (0.12, -0.74)], [(0.14, -0.66), (0.14, -0.77)]),
               legs='wide', robe='tunic', robec='#5a4a2e', expr='calm', hair='short', hairc='#141010', beard='short', beardc='#141010', look=(1, -1), tilt=-15,
               lit=('#ffb060', 1.0, -1.0, 0.5))
    cv.over('#c8a040', g['mask'] * band(0.0, 2.0) * np.clip(np.sin(XN * 260) * np.sin(YN * 200) * 3, 0, 1) * 0.25)
    cap(cv, g['head'][0], g['head'][1], g['hr'], 'conical', '#3a3a40', 1, -15)
    S(cv, sline([(g['head'][0] - 0.005, g['head'][1] - g['hr'] * 1.4), (g['head'][0] - 0.03, g['head'][1] - g['hr'] * 2.2), (g['head'][0] - 0.06, g['head'][1] - g['hr'] * 2.3)], 0.008),
      '#c8322a', bv=0.003, gl=0.3, sh=0.2, ol=0.5)
    return fin(cv)


# ============================================================== ZE 6. THE SECRET IN TWO HALVES
def rainbow_ring(cv, x, y, r, w=0.006, a=0.8):
    ang = (np.arctan2(YN - y, XN - x) / (2 * math.pi)) % 1.0
    from icons_r4_qa import hsv_rgb
    col = hsv_rgb(ang * 1.0)
    m = ring(x, y, r, r, w)
    cv.img = cv.img * (1 - (m * a)[..., None]) + col * (m * a)[..., None]


@reg
def hz_ze_secret_doublet():
    cv = Canvas(8206)
    cv.fill(vgrad('#7a5232', '#4a2e1a', 0.0, 0.66))
    cv.mul(lines([((x, 0.0), (x, 0.66)) for x in np.arange(XMIN, XMAX, 0.11)], 0.004), 0.3)
    texture(cv, band(0.0, 0.66), 0.1, 10)
    # the window with the brass telescope on its stand
    wn = rect(0.6, 0.08, 0.93, 0.56)
    cv.over(vgrad('#c8d4dc', '#e8ecec', 0.08, 0.56), wn)
    cv.over('#9aa0a4', wn * poly([(0.6, 0.3), (0.7, 0.26), (0.72, 0.18), (0.8, 0.2), (0.82, 0.3), (0.93, 0.28), (0.93, 0.56), (0.6, 0.56)]) * 0.7)
    cv.over('#5a5048', wn * rects([(0.64, 0.36, 0.67, 0.42), (0.74, 0.34, 0.77, 0.4), (0.86, 0.38, 0.89, 0.44)]) * 0.6)
    cv.over('#3a2414', wn * lines([((0.6 + 0.066 * k, 0.08), (0.6 + 0.066 * k, 0.56)) for k in range(1, 5)] + [((0.6, 0.08 + 0.08 * k), (0.93, 0.08 + 0.08 * k)) for k in range(1, 6)], 0.004) * 0.9)
    S(cv, sub(rect(0.58, 0.06, 0.95, 0.58), wn), '#5a3a22', bv=0.008, gl=0.3, sh=0.4, ol=0.55)
    S(cv, union(line([(0.77, 0.4), (0.72, 0.66)], 0.008), line([(0.77, 0.4), (0.82, 0.66)], 0.008), line([(0.77, 0.4), (0.775, 0.66)], 0.007)), '#5a3a22',
      bv=0.003, gl=0.4, sh=0.35, ol=0.55)
    tb = rot(union(rrect(0.66, 0.36, 0.9, 0.39, 0.012), rrect(0.86, 0.352, 0.92, 0.398, 0.01), rrect(0.63, 0.366, 0.67, 0.384, 0.006)), -24, 0.77, 0.375)
    S(cv, tb, hgrad('#ffe8a0', '#b0782a', 0.63, 0.92), bv=0.008, gl=0.8, sh=0.35, ol=0.55)
    # the workbench
    S(cv, rect(XMIN - 0.1, 0.66, XMAX + 0.1, 0.72), vgrad('#a87a4a', '#7a5432', 0.66, 0.72), bv=0.006, gl=0.35, sh=0.45, ol=0.55)
    S(cv, rect(XMIN - 0.1, 0.72, XMAX + 0.1, 1.1), '#4a2e1a', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    wood_grain(cv, band(0.66, 0.72), 0.12)
    # the lawyer's paper with its red seal
    pp = rot(rect(0.66, 0.735, 0.88, 0.86), -4, 0.77, 0.8)
    S(cv, pp, '#f2ead6', bv=0.004, gl=0.2, sh=0.4, ol=0.55)
    scribble(cv, 0.68, 0.75, 0.86, 0.83, 6, '#3a3028', 0.0028, 0.75, np.random.default_rng(1758))
    cv.over('#c02a20', union(line([(0.8, 0.84), (0.79, 0.9)], 0.008), line([(0.815, 0.84), (0.83, 0.9)], 0.008)) * 0.9)
    S(cv, ell(0.807, 0.835, 0.022), '#c8281e', bv=0.008, gl=0.6, sh=0.3, ol=0.55)
    cv.over('#8a1a14', ring(0.807, 0.835, 0.012, 0.012, 0.003) * 0.7)
    # grinding dish and a spare lens on the bench
    S(cv, ellp(0.13, 0.68, 0.06, 0.016), '#8a8e94', bv=0.006, gl=0.6, sh=0.4, ol=0.55)
    # the craftsman with his loupe fitting the two lenses together
    cr_ = person(cv, 0.28, 1.12, 0.92, d=1, cloth='#e8e0cc', skin=SK['fair'], sleeve=0.45, arms=([(0.14, -0.5), (0.25, -0.58)], [(0.19, -0.52), (0.3, -0.53)]),
                 legs=None, robe=None, expr='calm', hair=None, wig='#d8d2c6', look=(1, 0.6), lean=0.06, lit=('#ffffff', 1.0, -0.4, 0.4))
    apron = poly(Lp(0.28, 1.12, 0.92, 1, [(-0.08, -0.58), (0.12, -0.58), (0.15, -0.32), (-0.1, -0.32)]))
    D(cv, apron, '#6a4428', bv=0.01, gl=0.25)
    hx, hy = cr_['head']
    hr = cr_['hr']
    lp = rot(rrect(hx + hr * 0.15, hy - hr * 0.35, hx + hr * 0.75, hy + hr * 0.15, hr * 0.12), -10, hx + hr * 0.4, hy - hr * 0.1)
    S(cv, lp, '#1e1e22', bv=0.004, gl=0.6, sh=0.25, ol=0.6)
    cv.over('#8ac0d8', ell(hx + hr * 0.78, hy - hr * 0.12, hr * 0.14, hr * 0.2) * 0.8)
    # the two lenses: clear crown and heavier flint
    for (lx, ly, r, c, edge) in ((0.53, 0.56, 0.072, '#dcecf2', '#9ab8c4'), (0.59, 0.61, 0.07, '#c8d4d8', '#6a8088')):
        m = ell(lx, ly, r)
        cv.glow(m, '#ffffff', 0.01, 0.3)
        cv.over(c, m * 0.55)
        cv.over(edge, ring(lx, ly, r - 0.004, r - 0.004, 0.008) * 0.9)
        cv.add('#ffffff', ellp(lx - r * 0.35, ly - r * 0.4, r * 0.3, r * 0.14, -35) * 0.8)
        cv.over('#2a2a2e', ring(lx, ly, r, r, 0.003) * 0.7)
    rainbow_ring(cv, 0.53, 0.56, 0.077, 0.006, 0.7)
    for (x, y) in ((0.47, 0.59), (0.645, 0.64), (0.6, 0.56)):
        hand(cv, x, y, 0.02, SK['fair'])
    return fin(cv)


# ============================================================== ZE 7. THE MONSTER OF GONESSE
@reg
def hz_ze_gonesse_monster():
    cv = Canvas(8207)
    K.sky(cv, 'day', horizon=0.5, clouds=0.45)
    K.hills(cv, 0.48, '#7a9a5a', amp=0.03, seed_scale=2)
    # village and church steeple
    S(cv, union(rect(0.08, 0.3, 0.16, 0.5), poly([(0.075, 0.3), (0.12, 0.12), (0.165, 0.3)])), '#d8cbb0', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    cv.over('#4a5a6a', poly([(0.08, 0.3), (0.12, 0.12), (0.16, 0.3)]) * 0.85)
    cv.over('#2a2a30', union(rect(0.112, 0.35, 0.128, 0.39), line([(0.12, 0.12), (0.12, 0.08)], 0.003), line([(0.11, 0.095), (0.13, 0.095)], 0.003)))
    for (x0, w) in ((0.15, 0.08), (0.24, 0.06), (0.86, 0.08), (0.94, 0.06)):
        S(cv, rect(x0, 0.43, x0 + w, 0.5), '#e2d6be', bv=0.003, gl=0.2, sh=0.25, ol=0.45, ow=0.004)
        S(cv, poly([(x0 - 0.008, 0.435), (x0 + w / 2, 0.39), (x0 + w + 0.008, 0.435)]), '#a8502e', bv=0.003, gl=0.2, sh=0.2, ol=0.45, ow=0.004)
    fld = band(0.5, 1.1)
    cv.over(vgrad('#6aa244', '#3e7a2a', 0.5, 1.0), fld)
    cv.mul(fld * lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.53, 1.0, 0.035)], 0.003), 0.15)
    # the half-collapsed balloon of striped silk
    bal = poly(cr([(0.25, 0.8), (0.24, 0.68), (0.28, 0.55), (0.37, 0.45), (0.48, 0.41), (0.58, 0.44), (0.66, 0.52), (0.72, 0.62), (0.78, 0.7), (0.8, 0.8)], 6, True))
    S(cv, bal, '#f0c83a', bv=0.04, gl=0.5, sh=0.45, ol=0.6)
    stp = blur((np.sin(np.arctan2(YN - 0.95, XN - 0.52) * 26) > 0).astype(np.float32), 0.002)
    cv.over('#c8322a', bal * stp * 0.95)
    cv.mul(bal * np.clip((YN - 0.55) / 0.3, 0, 1), 0.25)
    cv.add('#ffffff', bal * ellp(0.42, 0.5, 0.08, 0.04, -25) * 0.25)
    folds = lines([((0.36, 0.6), (0.45, 0.78)), ((0.5, 0.5), (0.55, 0.78)), ((0.62, 0.56), (0.66, 0.78)), ((0.3, 0.65), (0.36, 0.78))], 0.005)
    cv.mul(blur(folds, 0.004) * bal, 0.4)
    net = lines([((0.48, 0.41), (0.3, 0.8)), ((0.48, 0.41), (0.42, 0.8)), ((0.48, 0.41), (0.58, 0.8)), ((0.48, 0.41), (0.72, 0.8)),
                 ((0.27, 0.6), (0.72, 0.6)), ((0.25, 0.72), (0.79, 0.72))], 0.0025)
    cv.over('#5a3a1a', net * bal * 0.6)
    tears = union(rot(ellp(0.4, 0.62, 0.03, 0.006), 30, 0.4, 0.62), rot(ellp(0.6, 0.6, 0.025, 0.006), -40, 0.6, 0.6), rot(ellp(0.5, 0.7, 0.02, 0.005), 10, 0.5, 0.7))
    cv.over('#1e1410', tears * 0.9)
    S(cv, union(rect(0.46, 0.79, 0.54, 0.83), line([(0.47, 0.79), (0.45, 0.76)], 0.004), line([(0.53, 0.79), (0.55, 0.76)], 0.004)), '#8a5a2a', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
    # a man hauling it by a rope (behind, right)
    S(cv, sline([(0.62, 0.48), (0.72, 0.43), (0.8, 0.45)], 0.005), '#c8a870', bv=0.002, gl=0.3, sh=0.2, ol=0.5)
    person(cv, 0.86, 0.66, 0.36, d=-1, face=-1, cloth='#5a6a8a', skin=SK['fair'], lean=-0.1, arms=([(0.1, -0.52), (0.18, -0.58)], [(0.12, -0.56), (0.2, -0.6)]),
           legs=([(-0.04, -0.2), (-0.12, 0.0)], [(0.06, -0.18), (0.1, 0.0)]), robe='tunic', legc='#4a3a2a', expr='strain', hair='short', hairc='#5a3a22',
           hat='tricorn', hatc='#2a2420')
    # the pitchfork man (left) and the flail man (right)
    person(cv, 0.15, 0.95, 0.56, d=1, cloth='#e8e0cc', skin=SK['fair'], lean=0.08, arms=([(0.1, -0.56), (0.2, -0.56)], [(0.16, -0.5), (0.26, -0.48)]),
           legs='walk', robe='tunic', legc='#6a5a3a', shoe='#3a2a1a', expr='shout', hair='short', hairc='#3a2414', hat='flatcap', hatc='#c83a2a')
    S(cv, line([(0.18, 0.72), (0.34, 0.66)], 0.008), '#8a6038', bv=0.003, gl=0.3, sh=0.3, ol=0.55)
    S(cv, union(*[line([(0.33, 0.663 + k * 0.012), (0.39, 0.64 + k * 0.012)], 0.004) for k in (-1, 0, 1)], line([(0.33, 0.65), (0.335, 0.68)], 0.005)), '#5a5a60',
      bv=0.002, gl=0.6, sh=0.25, ol=0.55)
    for (x, y) in ((0.26, 0.69), (0.3, 0.675)):
        hand(cv, x, y, 0.014, SK['fair'])
    person(cv, 0.84, 0.97, 0.58, d=-1, cloth='#8a5a3a', skin=SK['tan'], arms=([(0.02, -0.82), (0.0, -0.98)], [(0.1, -0.8), (0.06, -0.98)]),
           legs='wide', robe='tunic', legc='#3a3a4a', shoe='#2a1a14', expr='strain', hair='short', hairc='#1e1410', beard='short', beardc='#1e1410', look=(1, 0.6))
    S(cv, line([(0.835, 0.4), (0.82, 0.25)], 0.009), '#8a6038', bv=0.003, gl=0.3, sh=0.3, ol=0.55)
    S(cv, line([(0.815, 0.24), (0.7, 0.28)], 0.012), '#a87848', bv=0.004, gl=0.3, sh=0.3, ol=0.55)
    motion(cv, [arcpts(0.8, 0.3, 0.1, 0.1, 190, 230, 6), arcpts(0.8, 0.3, 0.12, 0.12, 195, 225, 6)], '#ffffff', 0.004, 0.7)
    # the barking dog
    dog_run(cv, 0.42, 0.98, 0.2, d=1, col='#d8c8a8', patch='#6a4a2a')
    motion(cv, [[(0.535, 0.86), (0.56, 0.85)], [(0.535, 0.875), (0.565, 0.878)], [(0.53, 0.89), (0.555, 0.9)]], '#ffffff', 0.004, 0.9)
    return fin(cv)


# ============================================================== ZE 8. REBECCA AND HER DAUGHTERS
@reg
def hz_ze_rebecca_gates():
    cv = Canvas(8208)
    cv.fill(vgrad('#060a20', '#1e2c58', 0.0, 0.55))
    K.stars(cv, 40, region=lambda x, y: y < 0.42)
    cv.glow(ell(0.17, 0.13, 0.04), '#e8f0ff', 0.06, 0.6)
    S(cv, ell(0.17, 0.13, 0.034), '#f2f0e0', bv=0.01, gl=0.3, sh=0, ol=0.3)
    K.hills(cv, 0.48, '#141c2c', amp=0.04, seed_scale=2)
    gd = band(0.55, 1.1)
    cv.over(vgrad('#1e2818', '#0c120a', 0.55, 1.0), gd)
    road = poly([(0.18, 1.1), (0.46, 0.55), (0.52, 0.55), (0.86, 1.1)])
    cv.over(vgrad('#3a3a36', '#5a5a52', 0.55, 1.0), road)
    # the toll keeper's house and its lantern
    th = rect(0.71, 0.44, 0.96, 0.8)
    S(cv, th, '#7a8090', bv=0.006, gl=0.15, sh=0.4, ol=0.55)
    S(cv, poly([(0.69, 0.45), (0.835, 0.34), (0.98, 0.45)]), '#2a2e3a', bv=0.008, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.88, 0.3, 0.91, 0.38), '#4a4a52', bv=0.003, gl=0.2, sh=0.3, ol=0.5)
    wn = rect(0.85, 0.5, 0.92, 0.59)
    S(cv, wn, '#ffd27a', bv=0.003, gl=0.5, sh=0.2, ol=0.55)
    cv.glow(wn, '#ffc060', 0.03, 0.7)
    cv.over('#5a3a1a', wn * lines([((0.885, 0.5), (0.885, 0.59)), ((0.85, 0.545), (0.92, 0.545))], 0.004))
    D(cv, rect(0.74, 0.6, 0.8, 0.8), '#3a2a1e', bv=0.004, gl=0.2)
    S(cv, line([(0.71, 0.47), (0.66, 0.47)], 0.005), '#2a2a2a', bv=0.002, gl=0.3, sh=0.2, ol=0.5)
    lx, ly = 0.66, 0.515
    S(cv, union(rect(lx - 0.018, ly - 0.03, lx + 0.018, ly + 0.025), poly([(lx - 0.022, ly - 0.03), (lx, ly - 0.05), (lx + 0.022, ly - 0.03)])), '#2a2a2a', bv=0.003, gl=0.4, sh=0.3, ol=0.55)
    cv.over('#ffe8a0', rect(lx - 0.012, ly - 0.022, lx + 0.012, ly + 0.018))
    cv.glow(ell(lx, ly, 0.02), '#ffd060', 0.06, 1.0)
    cv.add('#ffcf70', rmask(lx, ly, 0.75) ** 2 * 0.55)
    # the leader on a grey horse, behind the gate in the moonlight
    hs = qz_horse(cv, 0.42, 0.62, 0.17, d=1, col='#b4b4bc', pose='rear', ang=14, tail='swish', lit=('#e8eeff', -0.6, -1.0, 0.5))
    bx_, by_ = hs['back']
    hip = (bx_ + 0.005, by_ - 0.015)
    skirt = poly([(hip[0] - 0.045, hip[1] - 0.015), (hip[0] + 0.045, hip[1] - 0.015), (hip[0] + 0.06, hip[1] + 0.1), (hip[0] - 0.055, hip[1] + 0.11)])
    rd = person(cv, hip[0], hip[1] + 0.11, 0.3, d=1, cloth='#ece8de', skin=SK['fair'], soot=0.7, neck=(hip[0] + 0.025, hip[1] - 0.085), hip=hip,
                arms=([(0.12, -0.52), (0.2, -0.46)], [(0.2, -0.78), (0.24, -0.98)]), legs=None, expr='shout', hair='long', hairc='#e8e4da',
                lit=('#e8eeff', -0.6, -1.0, 0.5))
    cap(cv, rd['head'][0], rd['head'][1], rd['hr'], 'bonnet', '#f2eee4', 1)
    S(cv, skirt, '#ece8de', bv=0.01, gl=0.2, sh=0.3, ol=0.55)
    # the five-bar tollgate, half smashed
    S(cv, rect(0.67, 0.53, 0.695, 0.83), '#c8c0b0', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.26, 0.56, 0.285, 0.83), '#c8c0b0', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    bars = Z()
    for k, y in enumerate((0.6, 0.64, 0.68, 0.72, 0.76)):
        x0 = 0.43 + 0.03 * math.sin(k * 2.1)
        bars = union(bars, rect(x0, y - 0.008, 0.67, y + 0.008))
    bars = union(bars, line([(0.46, 0.76), (0.67, 0.6)], 0.014), rect(0.44, 0.59, 0.46, 0.77))
    S(cv, bars, '#ece6d6', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    stubs = Z()
    for k, y in enumerate((0.6, 0.68, 0.76)):
        stubs = union(stubs, rot(rect(0.285, y - 0.008, 0.36 + 0.02 * k, y + 0.008), (-18, 12, -8)[k], 0.285, y))
    S(cv, stubs, '#e2dccc', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    rng = np.random.default_rng(88)
    sp = Z()
    for _ in range(12):
        x, y = 0.28 + rng.random() * 0.12, 0.5 + rng.random() * 0.2
        sp = union(sp, rot(rect(x, y, x + 0.03 * rng.random() + 0.01, y + 0.006), rng.uniform(-80, 80), x, y))
    S(cv, sp, '#f2ecdc', bv=0.002, gl=0.3, sh=0.25, ol=0.5)
    motion(cv, [arcpts(0.31, 0.56, 0.06, 0.06, 190, 250, 6), arcpts(0.31, 0.56, 0.08, 0.08, 190, 250, 6)], '#ffffff', 0.004, 0.7)
    # two "daughters" in flannel dresses and straw bonnets, soot on their faces: an axe (left) and a sledgehammer (right)
    dk = SK['fair']
    a1 = person(cv, 0.15, 0.97, 0.54, d=1, cloth='#a8423a', skin=dk, soot=0.8, sw=0.32, arms=([(0.02, -0.86), (0.06, -1.02)], [(0.08, -0.86), (0.1, -1.0)]),
                legs='wide', robe='long', robec='#7c2c2a', shoe='#1e1410', expr='shout', hair='short', hairc='#1e1410', look=(1, -0.2),
                lit=('#ffd070', 1.0, -0.4, 0.5))
    cap(cv, a1['head'][0], a1['head'][1], a1['hr'], 'bonnet', '#dcc488', 1)
    S(cv, union(line([(0.19, 0.42), (0.275, 0.32)], 0.008), poly([(0.255, 0.29), (0.305, 0.31), (0.295, 0.36), (0.265, 0.34)])), '#7a5a3a', bv=0.003, gl=0.4, sh=0.3, ol=0.55)
    D(cv, poly([(0.26, 0.292), (0.305, 0.31), (0.3, 0.356), (0.285, 0.32)]), '#c8ccd4', bv=0.002, gl=0.7)
    a2 = person(cv, 0.79, 0.99, 0.56, d=-1, cloth='#44709a', skin=dk, soot=0.8, sw=0.34, lean=0.05, arms=([(0.1, -0.56), (0.18, -0.5)], [(0.12, -0.6), (0.2, -0.56)]),
                legs='wide', robe='long', robec='#34557c', shoe='#1e1410', expr='strain', hair='short', hairc='#1e1410', look=(1, 0.4),
                lit=('#ffd070', 1.0, -0.4, 0.5))
    cap(cv, a2['head'][0], a2['head'][1], a2['hr'], 'bonnet', '#e4d8b8', -1)
    S(cv, union(line([(0.685, 0.672), (0.6, 0.655)], 0.009), rot(rect(0.57, 0.62, 0.605, 0.69), 12, 0.588, 0.655)), '#5a5a62', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    motion(cv, [arcpts(0.68, 0.6, 0.08, 0.08, 200, 250, 6), arcpts(0.68, 0.6, 0.1, 0.1, 205, 245, 6)], '#ffffff', 0.004, 0.7)
    return fin(cv)


# ============================================================== ZE 9. THE COLONEL'S FOLLY
@reg
def hz_ze_drakes_folly():
    cv = Canvas(8209)
    cv.fill(vgrad('#94a2ac', '#dcd8c8', 0.0, 0.5))
    m1 = K.hills(cv, 0.4, '#4a5a3a', amp=0.05, seed_scale=2)
    cv.mul(m1 * np.clip((noise(cv.rng, 30, 2) - 0.5) * 4, 0, 1), 0.3)
    K.hills(cv, 0.52, '#5e6a3e', amp=0.03, seed_scale=3)
    md = band(0.6, 1.1)
    cv.over(vgrad('#7a5a3a', '#463020', 0.6, 1.0), md)
    texture(cv, md, 0.2, 18)
    for (x, y, rx) in ((0.2, 0.86, 0.09), (0.72, 0.8, 0.06), (0.9, 0.93, 0.07)):
        pm = ellp(x, y, rx, rx * 0.18)
        cv.over(vgrad('#b8c4cc', '#8a9aa4', y - 0.02, y + 0.02), pm * 0.85)
    # the derrick and the engine house
    dl = [((0.12, 0.74), (0.22, 0.07)), ((0.4, 0.74), (0.3, 0.07))]
    dm = Z()
    for (p0, p1) in dl:
        dm = union(dm, line([p0, p1], 0.014))
    for y in np.arange(0.12, 0.74, 0.1):
        t = (y - 0.07) / 0.67
        xa, xb = 0.22 - 0.1 * t, 0.3 + 0.1 * t
        dm = union(dm, line([(xa, y), (xb, y)], 0.008))
        t2 = (y + 0.1 - 0.07) / 0.67
        if y + 0.1 < 0.74:
            dm = union(dm, line([(xa, y), (0.3 + 0.1 * t2, y + 0.1)], 0.005), line([(xb, y), (0.22 - 0.1 * t2, y + 0.1)], 0.005))
    S(cv, dm, '#b8925e', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
    S(cv, rect(0.2, 0.05, 0.32, 0.08), '#8a6a3e', bv=0.004, gl=0.3, sh=0.3, ol=0.55)
    eh = rect(0.36, 0.5, 0.64, 0.74)
    S(cv, eh, '#9a7a50', bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    plank_lines(cv, eh, 0.36, 0.64, 0.5, 0.74, 9, 0.3, vertical=True)
    S(cv, poly([(0.34, 0.51), (0.5, 0.42), (0.66, 0.51)]), '#5a4a3a', bv=0.006, gl=0.3, sh=0.35, ol=0.55)
    S(cv, rect(0.56, 0.24, 0.585, 0.47), '#2a2a2e', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    puff(cv, [(0.58, 0.21, 0.025), (0.61, 0.16, 0.035), (0.66, 0.11, 0.04), (0.72, 0.08, 0.04)], '#8a8a8e', 0.7, 0.01)
    cv.over('#2a1e14', rect(0.44, 0.6, 0.5, 0.74) * 0.9)
    # fence with laughing townspeople (right)
    for (x, c, ex, hat) in ((0.72, '#3a3a4a', 'laugh', 'top'), (0.8, '#7a3a2a', 'grin', 'bonnet'), (0.88, '#4a5a3a', 'laugh', 'bowler')):
        p = person(cv, x, 0.7, 0.26, d=-1, cloth=c, skin=SK['fair'], arms=([(0.08, -0.4), (0.12, -0.36)], [(0.1, -0.42), (0.14, -0.36)]),
                   legs=None, robe='coat', expr=ex, hair='short', hairc='#5a3a22', beard=('full' if hat == 'top' else None), beardc='#5a3a22', blush=0.4)
        cap(cv, p['head'][0], p['head'][1], p['hr'], hat, '#2a2420' if hat != 'bonnet' else '#e8dcc0', -1)
    fen = union(rect(0.66, 0.6, XMAX + 0.1, 0.612), rect(0.66, 0.635, XMAX + 0.1, 0.647), *[rect(x, 0.59, x + 0.012, 0.7) for x in np.arange(0.67, 1.0, 0.06)])
    S(cv, fen, '#a88a5e', bv=0.003, gl=0.3, sh=0.35, ol=0.55)
    # the pipe, the welling oil and the tub
    S(cv, rect(0.505, 0.72, 0.535, 0.86), hgrad('#7a7a80', '#3a3a40', 0.505, 0.535), bv=0.006, gl=0.6, sh=0.4, ol=0.6)
    S(cv, rect(0.495, 0.715, 0.545, 0.73), '#5a5a60', bv=0.003, gl=0.6, sh=0.2, ol=0.55)
    oil = union(ellp(0.52, 0.705, 0.03, 0.02), sline([(0.54, 0.71), (0.57, 0.74), (0.59, 0.8), (0.6, 0.86)], 0.014), sline([(0.51, 0.72), (0.505, 0.78)], 0.008))
    S(cv, oil, '#141210', bv=0.008, gl=0.9, sh=0.2, ol=0.6)
    cv.add('#c8d0e0', ellp(0.512, 0.698, 0.012, 0.006) * 0.7)
    tub = union(poly([(0.53, 0.86), (0.71, 0.86), (0.69, 0.97), (0.55, 0.97)]), ellp(0.62, 0.97, 0.07, 0.012))
    S(cv, tub, hgrad('#a8784a', '#5a3a20', 0.53, 0.71), bv=0.008, gl=0.3, sh=0.4, ol=0.6)
    plank_lines(cv, tub, 0.53, 0.71, 0.86, 0.97, 7, 0.3, vertical=True)
    cv.over('#3a3a40', tub * union(band(0.875, 0.885), band(0.945, 0.955)) * 0.8)
    D(cv, ellp(0.62, 0.86, 0.09, 0.018), '#141210', bv=0.004, gl=0.9)
    cv.add('#a8b8d0', ellp(0.6, 0.855, 0.04, 0.006) * 0.5)
    # the colonel in his tall hat and the driller, staring
    co = person(cv, 0.33, 0.985, 0.6, d=1, cloth='#2a2a30', skin=SK['fair'], arms=([(-0.02, -0.5), (0.04, -0.44)], [(0.14, -0.6), (0.2, -0.7)]),
                legs='stand', robe='coat', legc='#3a3434', shoe='#141010', expr='surprise', hair='short', hairc='#3a2a1c', beard='full', beardc='#3a2a1c',
                hat='top', hatc='#1e1e22', look=(1, 0.6), coll='stock', tiec='#1e1e22')
    dr = person(cv, 0.8, 0.99, 0.58, d=-1, cloth='#c8b890', skin=SK['tan'], sleeve=0.45, arms=([(0.12, -0.5), (0.16, -0.62)], [(-0.1, -0.5), (-0.12, -0.38)]),
                legs='wide', legc='#4a3a2e', shoe='#2a1a14', expr='awe', hair='short', hairc='#2a1a10', beard='short', beardc='#2a1a10', hat='flatcap',
                hatc='#4a4038', look=(1, 0.6))
    cv.over('#3a2414', lines([((0.775, 0.6), (0.77, 0.77)), ((0.81, 0.6), (0.81, 0.77))], 0.005) * 0.85)
    S(cv, union(line([(0.71, 0.63), (0.74, 0.6)], 0.008), poly([(0.695, 0.63), (0.715, 0.62), (0.72, 0.645), (0.7, 0.65)])), '#6a6a72', bv=0.003, gl=0.5, sh=0.3, ol=0.55)
    return fin(cv)


# ============================================================== ZE 10. NOT ON THE PLATFORM
def bullet_train(cv, x0, x1, y, h, nose='left', body='#f4f4f0', stripe='#1e4aa8', win='#2a3a5a', mono=False):
    """Long train with a rounded nose at x0 (pointing left)."""
    L = x1 - x0
    m = union(rect(x0 + h * 1.4, y - h / 2, x1, y + h / 2), ellp(x0 + h * 1.4, y + h * 0.1, h * 1.4, h * 0.4) * hmask(x0 + h * 1.4, x0) * (YN > y - h * 0.3) + 0,
              poly(cr([(x0, y + h * 0.4), (x0 + h * 0.3, y - h * 0.1), (x0 + h * 1.0, y - h * 0.45), (x0 + h * 1.6, y - h * 0.5), (x0 + h * 1.6, y + h * 0.5)], 4, True)))
    S(cv, m, vgrad(body, darken(body, 0.15), y - h / 2, y + h / 2), bv=h * 0.25, gl=0.5, sh=0.3, ol=0.55)
    cv.over(stripe, m * band(y + h * 0.12, y + h * 0.3) * 0.95)
    cv.over(stripe, m * band(y + h * 0.4, y + h * 0.5) * 0.8)
    cv.over(win, m * rects([(x, y - h * 0.28, x + h * 0.55, y - h * 0.02) for x in np.arange(x0 + h * 2.2, x1 - h * 0.4, h * 0.8)]) * 0.9)
    cv.over(win, m * poly([(x0 + h * 0.55, y - h * 0.1), (x0 + h * 1.0, y - h * 0.38), (x0 + h * 1.55, y - h * 0.38), (x0 + h * 1.55, y - h * 0.08)]) * 0.95)
    return m


@reg
def hz_ze_not_at_opening():
    cv = Canvas(8210)
    cv.fill(vgrad('#cfae7c', '#9a7a52', 0.0, 0.74))
    for x in (0.05, 0.47, 0.95):
        S(cv, rect(x - 0.015, 0.0, x + 0.015, 0.74), '#6a4428', bv=0.004, gl=0.3, sh=0.35, ol=0.5)
    S(cv, band(0.04, 0.065), '#6a4428', bv=0.004, gl=0.3, sh=0.35, ol=0.5)
    # the window: the real train goes by on its viaduct in the dusk
    wn = rect(0.08, 0.12, 0.42, 0.44)
    cv.over(vgrad('#3e5a9a', '#f2b07a', 0.12, 0.38), wn)
    sky_ = Z()
    for (x0, w, h) in ((0.08, 0.05, 0.12), (0.13, 0.04, 0.08), (0.17, 0.06, 0.15), (0.24, 0.04, 0.1), (0.28, 0.05, 0.13), (0.34, 0.04, 0.07), (0.38, 0.05, 0.11)):
        sky_ = union(sky_, rect(x0, 0.4 - h, x0 + w, 0.44))
    cv.over('#3a3a5a', sky_ * wn)
    cv.add('#ffd890', wn * sky_ * rects([(x, y, x + 0.008, y + 0.01) for x in np.arange(0.09, 0.42, 0.02) for y in np.arange(0.3, 0.43, 0.025)]) * 0.7)
    cv.over('#8a8a90', wn * union(band(0.355, 0.37), *[rect(x, 0.37, x + 0.012, 0.44) for x in np.arange(0.1, 0.42, 0.07)]))
    tm = bullet_train(cv, 0.1, 0.5, 0.338, 0.03)
    cv.over('#cfae7c', sub(rect(0.4, 0.1, 0.55, 0.46), wn))
    S(cv, sub(rect(0.065, 0.105, 0.435, 0.455), wn), '#6a4428', bv=0.005, gl=0.3, sh=0.4, ol=0.55)
    cv.over('#5a3a20', wn * lines([((0.08, 0.28), (0.42, 0.28)), ((0.25, 0.12), (0.25, 0.44))], 0.006))
    # tatami floor
    fl = band(0.74, 1.1)
    cv.over(vgrad('#cdc690', '#8a8456', 0.74, 1.0), fl)
    cv.mul(fl * lines([((XMIN, 0.84), (XMAX, 0.84)), ((0.32, 0.74), (0.24, 1.0)), ((0.7, 0.74), (0.78, 1.0))], 0.006), 0.35)
    # the television with the opening on its grey screen
    S(cv, union(line([(0.69, 0.25), (0.6, 0.12)], 0.004), line([(0.69, 0.25), (0.79, 0.11)], 0.004)), '#c8ccd4', bv=0.001, gl=0.6, sh=0.3, ol=0.5)
    S(cv, rect(0.53, 0.62, 0.86, 0.66), '#5a3a22', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    S(cv, union(rect(0.56, 0.66, 0.575, 0.75), rect(0.81, 0.66, 0.825, 0.75)), '#4a2e1a', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
    tv = rrect(0.5, 0.25, 0.89, 0.62, 0.015)
    S(cv, tv, '#6a4428', bv=0.01, gl=0.35, sh=0.45, ol=0.6)
    wood_grain(cv, tv, 0.1)
    sc = rrect(0.53, 0.29, 0.79, 0.55, 0.03)
    cv.over('#2a2c2e', sc)
    img = Canvas(2)
    img.img = cv.img.copy()
    img.over(vgrad('#c8cacc', '#9a9c9e', 0.29, 0.42), sc)
    img.over('#6a6c6e', sc * band(0.42, 0.56))
    img.over('#8e9092', sc * band(0.47, 0.49))
    bullet_train(img, 0.55, 0.95, 0.445, 0.04, body='#ececec', stripe='#5a5c5e', win='#3a3c3e')
    hm_ = ells([(x, 0.53 + 0.006 * math.sin(x * 90), 0.009, 0.011) for x in np.arange(0.545, 0.79, 0.016)])
    img.over('#2e3032', hm_ * sc)
    fm = Z()
    for x in np.arange(0.56, 0.79, 0.045):
        fm = union(fm, line([(x, 0.53), (x, 0.47)], 0.002), poly([(x, 0.47), (x + 0.02, 0.476), (x, 0.484)]))
    img.over('#e8e8e8', fm * sc)
    img.mul(sc * np.clip(np.sin(YN * 400), 0, 1), 0.12)
    cv.img = cv.img * (1 - sc[..., None]) + img.img * sc[..., None]
    cv.add('#d8e4f0', sc * rmask(0.62, 0.36, 0.2) * 0.25)
    cv.over('#141414', ring(0.66, 0.42, 0.13, 0.13, 0.0) * 0)
    cv.mul(lines([((0.82, y), (0.87, y)) for y in np.arange(0.3, 0.5, 0.015)], 0.003) * tv, 0.4)
    for y in (0.53, 0.575):
        D(cv, ell(0.845, y, 0.012), '#c8b080', bv=0.003, gl=0.6)
    cv.add('#c8d8f0', rmask(0.66, 0.42, 0.6) ** 2 * 0.25)
    # a small low table with tea
    S(cv, ellp(0.47, 0.83, 0.07, 0.018), '#5a3a22', bv=0.004, gl=0.4, sh=0.4, ol=0.55)
    S(cv, union(ellp(0.45, 0.81, 0.018, 0.014), line([(0.465, 0.805), (0.48, 0.795)], 0.004)), '#8a9a7a', bv=0.004, gl=0.5, sh=0.25, ol=0.5)
    S(cv, rect(0.49, 0.8, 0.505, 0.818), '#e8e4d8', bv=0.002, gl=0.4, sh=0.2, ol=0.5)
    # the two old men from behind
    lit = ('#d8e4ff', 0.6, -1.0, 0.45)
    back_fig(cv, 0.27, 1.09, 0.64, '#3a3e48', '#d8d4cc', SK['fair'], hair='short', lit=lit)
    back_fig(cv, 0.68, 1.1, 0.62, '#2e3038', '#c8c4bc', SK['fair'], hair='bald', lit=('#d8e4ff', -0.3, -1.0, 0.45))
    return fin(cv)


# ============================================================== ZE 11. THE FIRST SEAT
@reg
def hz_ze_airboat_ticket():
    cv = Canvas(8211)
    K.sky(cv, 'day', horizon=0.52, clouds=0.4)
    cv.add('#fff8e0', rmask(0.85, 0.08, 0.5) ** 2 * 0.5)
    for x in np.arange(0.6, 1.0, 0.05):
        cv.over('#4a6a3a', union(ellp(x, 0.505, 0.03, 0.01), line([(x, 0.51), (x + 0.005, 0.47)], 0.003), ellp(x + 0.005, 0.465, 0.015, 0.006)) * 0.7)
    sea = band(0.52, 1.1)
    cv.over(vgrad('#64d6cc', '#14848e', 0.52, 1.0), sea)
    cv.add('#ffffff', sea * np.clip(np.sin(YN * 220 + noise(cv.rng, 12, 2) * 6) - 0.82, 0, 1) * 1.6)
    # the pier with its crowd, pennants and banner
    deck = poly([(XMIN - 0.1, 0.48), (0.36, 0.52), (0.36, 0.545), (XMIN - 0.1, 0.505)])
    for x in np.arange(-0.02, 0.36, 0.05):
        S(cv, rect(x, 0.5 + 0.1 * (x + 0.1) / 0.46 * 0.4, x + 0.01, 0.6), '#5a4030', bv=0.003, gl=0.2, sh=0.3, ol=0.5)
    S(cv, deck, '#8a6a48', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
    for (x, h) in ((0.02, 0.24), (0.3, 0.22)):
        S(cv, line([(x, 0.5 - 0.0), (x, 0.5 - h)], 0.005), '#f2ece0', bv=0.002, gl=0.4, sh=0.3, ol=0.5)
    bunt = sag(0.02, 0.27, 0.3, 0.29, 0.04)
    cv.over('#3a3a3a', sline(bunt, 0.002))
    cols = ['#d8322a', '#f2f0e8', '#2a5ab8', '#f0c030']
    for i in range(1, len(bunt) - 1):
        x, y = bunt[i]
        S(cv, poly([(x - 0.008, y), (x + 0.008, y), (x, y + 0.02)]), cols[i % 4], bv=0.002, gl=0.3, sh=0.2, ol=0.45, ow=0.003)
    bn = rect(0.06, 0.34, 0.26, 0.38)
    S(cv, bn, '#f6f2e8', bv=0.003, gl=0.3, sh=0.3, ol=0.55)
    cv.over('#c83a2a', sub(bn, rect(0.066, 0.346, 0.254, 0.374)) * 0.9)
    cv.over('#2a5ab8', rect(0.09, 0.355, 0.23, 0.365) * 0.6)
    rng = np.random.default_rng(1914)
    for i, x in enumerate(np.arange(-0.02, 0.36, 0.028)):
        y = 0.49 + 0.035 * (x + 0.1) / 0.46
        c = ['#2a2a30', '#f2ece0', '#7a4a3a', '#3a4a6a', '#e8d8b0'][i % 5]
        S(cv, rrect(x - 0.01, y - 0.04, x + 0.01, y, 0.006), c, bv=0.003, gl=0.2, sh=0.2, ol=0.5, ow=0.004)
        D(cv, ell(x, y - 0.048, 0.008), SK['fair'], bv=0.002, gl=0.2, ow=0.003)
        if i % 2 == 0:
            D(cv, union(ellp(x, y - 0.054, 0.012, 0.003), ellp(x, y - 0.058, 0.007, 0.005)), ['#e8d8a0', '#2a2a2a'][i % 4 // 2], bv=0.001, gl=0.3, ow=0.003)
        if i % 3 == 1:
            cv.over('#3a3a3a', line([(x + 0.008, y - 0.03), (x + 0.016, y - 0.07)], 0.003))
    # spray and wake
    cv.add('#ffffff', blur(poly([(0.26, 0.7), (0.5, 0.65), (0.62, 0.68), (0.5, 0.72), (0.3, 0.74)]), 0.012) * 0.5)
    sp = Z()
    for _ in range(40):
        x, y = 0.28 + rng.random() * 0.34, 0.6 + rng.random() * 0.12
        sp = union(sp, ell(x, y, 0.003 + 0.006 * rng.random()))
    S(cv, sp, '#ffffff', bv=0.003, gl=0.5, sh=0.0, ol=0.25)
    puff(cv, [(0.36, 0.64, 0.04), (0.44, 0.62, 0.035), (0.3, 0.67, 0.035), (0.52, 0.64, 0.03)], '#ffffff', 0.75, 0.008)
    # the flying boat lifting off
    P = lambda pts: [rp(p, (0.62, 0.6), -5) for p in pts]
    hull = poly(P([(0.32, 0.6), (0.45, 0.615), (0.8, 0.6), (0.9, 0.585), (0.93, 0.6), (0.9, 0.65), (0.5, 0.67), (0.36, 0.63)]))
    S(cv, hull, vgrad('#ece2c4', '#a8784a', 0.58, 0.67), bv=0.01, gl=0.5, sh=0.35, ol=0.6)
    cv.over('#7a4a2a', hull * poly(P([(0.36, 0.635), (0.9, 0.635), (0.9, 0.67), (0.36, 0.67)])) * 0.6)
    fin_ = poly(P([(0.3, 0.6), (0.29, 0.48), (0.33, 0.48), (0.38, 0.605)]))
    S(cv, fin_, '#ece4cc', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
    S(cv, poly(P([(0.24, 0.53), (0.37, 0.535), (0.37, 0.548), (0.24, 0.545)])), '#e2d8bc', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    for yw in (0.42, 0.53):
        wg = poly(P([(0.42, yw + 0.04), (0.86, yw - 0.06), (0.89, yw - 0.05), (0.47, yw + 0.06)]))
        S(cv, wg, vgrad('#f6f0dc', '#c8bc98', yw - 0.06, yw + 0.06), bv=0.006, gl=0.5, sh=0.35, ol=0.6)
    strut = lines([(rp((x, 0.47 - (x - 0.45) * 0.24), (0.62, 0.6), -5), rp((x, 0.58 - (x - 0.45) * 0.24), (0.62, 0.6), -5)) for x in (0.5, 0.6, 0.7, 0.8)], 0.005)
    S(cv, strut, '#6a4a2a', bv=0.002, gl=0.3, sh=0.25, ol=0.5)
    cv.over('#3a3a3a', lines([(rp((0.5, 0.47 - 0.012), (0.62, 0.6), -5), rp((0.6, 0.58 - 0.036), (0.62, 0.6), -5)),
                              (rp((0.6, 0.47 - 0.036), (0.62, 0.6), -5), rp((0.7, 0.58 - 0.06), (0.62, 0.6), -5))], 0.0018) * 0.7)
    pc = rp((0.47, 0.5), (0.62, 0.6), -5)
    cv.add('#e8e4dc', blur(ellp(pc[0], pc[1], 0.012, 0.07), 0.004) * 0.6)
    S(cv, ell(pc[0], pc[1], 0.01), '#4a4a50', bv=0.003, gl=0.5, sh=0.2, ol=0.5)
    # pilot in goggles and his passenger in a hat
    for (x, y, sk, hat) in ((0.735, 0.555, SK['fair'], 'bowler'), (0.785, 0.548, SK['fair'], 'goggles')):
        q = rp((x, y), (0.62, 0.6), -5)
        S(cv, ellp(q[0], q[1] + 0.035, 0.03, 0.022), '#2a2a30' if hat == 'bowler' else '#6a4a2a', bv=0.006, gl=0.3, sh=0.2, ol=0.55)
        hm = hd(cv, q[0], q[1], 0.022, sk, d=1, expr=('delight' if hat == 'bowler' else 'grin'), hair='short', hairc='#3a2a1c', look=(1, 0))
        if hat == 'bowler':
            cap(cv, q[0], q[1], 0.022, 'bowler', '#2a2420', 1)
        else:
            cap(cv, q[0], q[1], 0.022, 'skull', '#5a3a22', 1)
            D(cv, union(ell(q[0] + 0.006, q[1] - 0.008, 0.008), ell(q[0] + 0.02, q[1] - 0.008, 0.007)), '#8ac0d8', bv=0.002, gl=0.8, ol=0.6)
    S(cv, poly(P([(0.7, 0.6), (0.84, 0.59), (0.84, 0.605), (0.7, 0.615)])), '#a8784a', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    return fin(cv)


# ============================================================== ZE 12. IS THERE LIFE ON EARTH?
@reg
def hz_ze_life_on_earth():
    cv = Canvas(8212)
    cv.fill(vgrad('#05070e', '#0c1220', 0.0, 1.0))
    # window on space: the starshade and the telescope behind it
    wn = rrect(0.63, 0.1, 0.93, 0.6, 0.02)
    cv.over('#020308', wn)
    rng = np.random.default_rng(1990)
    cv.add('#ffffff', ells([(0.63 + rng.random() * 0.3, 0.1 + rng.random() * 0.5, 0.002, 0.002) for _ in range(30)], 1.0) * wn * 0.8)
    pts = []
    for k in range(32):
        a = 2 * math.pi * k / 32.0
        r = 0.1 if k % 2 == 0 else 0.062
        pts.append((0.77 + r * math.cos(a), 0.3 + r * 0.9 * math.sin(a)))
    sh_ = poly(cr(pts, 3, True))
    S(cv, sh_ * wn, '#2a3040', bv=0.006, gl=0.4, sh=0.0, ol=0.6)
    rim(cv, sh_ * wn, '#fff4d0', -1.0, -0.6, 0.8, 0.008)
    cv.add('#8aa0c0', sh_ * rmask(0.74, 0.27, 0.08) * 0.2)
    tl = rot(union(rrect(0.81, 0.49, 0.89, 0.53, 0.01), rect(0.79, 0.485, 0.81, 0.535)), 25, 0.85, 0.51)
    S(cv, tl * wn, '#e8ecf0', bv=0.004, gl=0.6, sh=0.0, ol=0.55)
    D(cv, rot(rect(0.83, 0.535, 0.88, 0.55), 25, 0.85, 0.51) * wn, '#d8a838', bv=0.002, gl=0.6)
    S(cv, sub(rrect(0.61, 0.08, 0.95, 0.62, 0.03), wn), '#2a3040', bv=0.008, gl=0.4, sh=0.4, ol=0.6)
    # the big screen: a pale dot and its spectrum
    sc = rrect(0.07, 0.1, 0.58, 0.6, 0.012)
    S(cv, sc, vgrad('#0e1c40', '#081430', 0.1, 0.6), bv=0.006, gl=0.3, sh=0.4, ol=0.6)
    cv.add('#3a5a9a', sc * lines([((0.1, y), (0.55, y)) for y in np.arange(0.36, 0.56, 0.04)] + [((x, 0.34), (x, 0.56)) for x in np.arange(0.12, 0.56, 0.06)], 0.0015) * 0.35)
    cv.glow(ell(0.2, 0.22, 0.008), '#9ad0ff', 0.03, 1.0)
    cv.add('#d8f0ff', ell(0.2, 0.22, 0.006))
    cv.add('#5ab8ff', ring(0.2, 0.22, 0.03, 0.03, 0.003) * 0.6)
    cv.add('#5ab8ff', lines([((0.23, 0.22), (0.3, 0.22)), ((0.17, 0.22), (0.13, 0.22))], 0.002) * 0.5)
    xs = np.linspace(0.11, 0.55, 90)
    dips = ((0.22, 0.06, '#ff6a5a'), (0.33, 0.045, '#5ab0ff'), (0.46, 0.055, '#6ae08a'))
    ys = []
    for x in xs:
        y = 0.4 + 0.03 * (x - 0.11) + 0.006 * math.sin(x * 70)
        for (dx, dd, _) in dips:
            y += dd * math.exp(-((x - dx) / 0.012) ** 2)
        ys.append(y)
    spec = line(list(zip(xs, ys)), 0.004)
    cv.glow(spec, '#6ae0ff', 0.006, 0.6)
    cv.add('#b8f4ff', spec)
    for (dx, dd, c) in dips:
        y = 0.4 + 0.03 * (dx - 0.11) + dd + 0.03
        cv.add(c, ell(dx, y, 0.009) * 0.9)
        cv.add(c, line([(dx, y - 0.016), (dx, y - 0.026)], 0.002) * 0.7)
    # console desk
    dk = band(0.68, 1.1)
    S(cv, dk, vgrad('#1a2232', '#0a0e16', 0.68, 1.0), bv=0.006, gl=0.3, sh=0.4, ol=0.6)
    for x in np.arange(0.05, 0.98, 0.04):
        c = ['#ff6a3a', '#5ab8ff', '#6ae08a', '#ffd04a'][int(x * 100) % 4]
        cv.add(c, ell(x, 0.7 + 0.01 * math.sin(x * 30), 0.004) * 0.8)
    cv.add('#6aa8ff', rmask(0.32, 0.36, 0.7) ** 2 * 0.25)
    # two astronomers from behind
    back_fig(cv, 0.25, 1.08, 0.6, '#2a3448', '#1e1410', SK['tan'], hair='short', lit=('#8ac0ff', 0.0, -1.0, 0.5))
    back_fig(cv, 0.5, 1.09, 0.58, '#4a2e3e', '#3a2414', SK['fair'], hair='bun', lit=('#8ac0ff', -0.3, -1.0, 0.5),
             arms=[None, [(0.6, 0.92), (0.56, 0.74)]])
    return fin(cv)


# ============================================================== ZE 13. THE SMALLEST RACE
def hexring(cx, cy, r, sq=0.55, rot0=0.0):
    return [(cx + r * math.cos(rot0 + math.pi / 3 * k), cy + r * sq * math.sin(rot0 + math.pi / 3 * k)) for k in range(6)]


def molecule(cv, rings, r, ball='#2a5ad8', stick='#7aa8ff', ar=None):
    """Fused carbon rings: list of centres, ring radius r (screen), lying flat (squashed)."""
    ar = ar or r * 0.22
    atoms, bonds = [], []
    for (cx, cy) in rings:
        h = hexring(cx, cy, r, 0.55, 0.0)
        for k in range(6):
            bonds.append((h[k], h[(k + 1) % 6]))
            atoms.append(h[k])
    S(cv, lines(bonds, ar * 0.7), stick, bv=ar * 0.3, gl=0.5, sh=0.3, ol=0.5)
    uniq = []
    for p in atoms:
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > r * 0.1 for q in uniq):
            uniq.append(p)
    am = ells([(x, y, ar, ar * 0.95) for (x, y) in uniq])
    S(cv, am, ball, bv=ar * 0.6, gl=0.8, sh=0.2, ol=0.5)
    return uniq


@reg
def hz_ze_nanocar_race():
    cv = Canvas(8213)
    cv.fill(vgrad('#04081e', '#18286a', 0.0, 0.22))
    yh, k = 0.17, 0.2
    Yp = np.maximum(YN - yh, 1e-3)
    z = k / Yp
    u = (XN - 0.5) * z
    v = z
    a = 0.016
    rh = a * math.sqrt(3) / 2
    j0 = np.round(v / rh)
    best = np.full(XN.shape, 1e9, np.float32)
    bdu = np.zeros_like(best)
    bdv = np.zeros_like(best)
    for dj in (-1, 0, 1):
        jj = j0 + dj
        off = np.mod(jj, 2) * a / 2
        ii = np.round((u - off) / a)
        du = u - (ii * a + off)
        dv = v - jj * rh
        d2 = du * du + dv * dv
        sel = d2 < best
        best = np.where(sel, d2, best)
        bdu = np.where(sel, du, bdu)
        bdv = np.where(sel, dv, bdv)
    r = a * 0.5
    dn = np.sqrt(best) / r
    h = np.sqrt(np.clip(1 - dn ** 2, 0, 1))
    hl = np.clip(1 - ((bdu / r + 0.35) ** 2 + (bdv / r - 0.35) ** 2) * 5, 0, 1) ** 2
    gl, gd, gp = C('#ffe08a'), C('#8a5410'), C('#2a1606')
    hk = np.clip(h * 3, 0, 1)[..., None]
    col = gp * (1 - hk) + (gd + (gl - gd) * h[..., None]) * hk + hl[..., None] * 0.45
    f = np.clip((Yp - 0.03) / 0.2, 0, 1)[..., None]
    col = col * f + C('#c8963a') * (1 - f)
    surf = blur((YN > yh).astype(np.float32), 0.002)
    cv.over(np.clip(col, 0, 1), surf)
    cv.add('#ffd890', np.clip(1 - np.abs(YN - yh) / 0.04, 0, 1) * 0.5)
    # the race track: an S-curve lane marked with tiny flags
    uc = 0.07 * np.sin((v - 0.5) * 5)
    w = 0.045
    lane = np.clip((w - np.abs(u - uc)) / (0.012 * v), 0, 1) * surf
    cv.add('#fff0c0', lane * 0.22)
    edge = np.clip(1 - np.abs(np.abs(u - uc) - w) / (0.004 * v), 0, 1) * surf
    cv.add('#ffffff', edge * 0.25 * np.clip(Yp * 4, 0, 1))
    ucf = lambda vv: 0.07 * math.sin((vv - 0.5) * 5)
    S2 = lambda uu, vv: (0.5 + uu / vv, yh + k / vv)
    for i, vv in enumerate((0.3, 0.42, 0.55, 0.7, 0.88, 1.1, 1.4)):
        for side in (-1, 1):
            bx, by = S2(ucf(vv) + side * w, vv)
            sc = 0.016 / vv
            S(cv, line([(bx, by), (bx, by - sc * 3)], max(0.002, sc * 0.18)), '#e8eef4', bv=0.001, gl=0.5, sh=0.3, ol=0.45, ow=0.003)
            S(cv, poly([(bx, by - sc * 3), (bx + sc * 1.6, by - sc * 2.6), (bx, by - sc * 2.2)]), ['#e83a2a', '#f6f6f6'][(i + (side > 0)) % 2], bv=0.001, gl=0.4,
              sh=0.2, ol=0.45, ow=0.003)
    # the far car: three rings, no wheels
    c2 = S2(ucf(0.62), 0.62)
    molecule(cv, [(c2[0] - 0.05, c2[1] + 0.008), (c2[0], c2[1]), (c2[0] + 0.05, c2[1] - 0.008)], 0.029, ball='#3a62e0', stick='#8ab0ff')
    # the near car with four round wheels
    c1 = S2(ucf(0.36), 0.36)
    ang = math.radians(-28)
    ax_, ay_ = math.cos(ang), math.sin(ang)
    rr = 0.045
    centres = [(c1[0] + ax_ * rr * 1.73 * (i - 1.5), c1[1] + ay_ * rr * 1.73 * (i - 1.5)) for i in range(4)]
    wheels = []
    for (i, side) in ((0, -1), (3, -1), (0, 1), (3, 1)):
        cx_, cy_ = centres[i]
        wheels.append((cx_ - ay_ * side * rr * 1.9, cy_ + ax_ * side * rr * 1.9 * 0.55, side))
    for (wx, wy, side) in wheels:
        if side < 0:
            S(cv, line([(wx, wy), (wx + ay_ * rr * 0.9, wy - ax_ * rr * 0.5)], 0.006), '#8ab0ff', bv=0.002, gl=0.5, sh=0.2, ol=0.5)
            S(cv, ell(wx, wy, 0.04), rgrad(wx - 0.012, wy - 0.014, 0.05, '#8ab0ff', '#14307a'), bv=0.02, gl=0.8, sh=0.4, ol=0.6)
            cv.over('#0a1a4a', ell(wx, wy, 0.04) * lines([((wx - 0.04, wy - 0.01), (wx + 0.04, wy + 0.012)), ((wx - 0.02, wy - 0.035), (wx + 0.015, wy + 0.035))], 0.003) * 0.5)
    molecule(cv, centres, rr, ball='#2a56d8', stick='#7aa8ff')
    for (wx, wy, side) in wheels:
        if side > 0:
            S(cv, line([(wx, wy), (wx - ay_ * rr * 0.9, wy + ax_ * rr * 0.5)], 0.006), '#8ab0ff', bv=0.002, gl=0.5, sh=0.2, ol=0.5)
            S(cv, ell(wx, wy, 0.045), rgrad(wx - 0.014, wy - 0.016, 0.055, '#9ac0ff', '#14307a'), bv=0.022, gl=0.8, sh=0.45, ol=0.6)
            cv.over('#0a1a4a', ell(wx, wy, 0.045) * lines([((wx - 0.045, wy - 0.01), (wx + 0.045, wy + 0.014)), ((wx - 0.02, wy - 0.04), (wx + 0.016, wy + 0.04))], 0.003) * 0.5)
    # the scanning tip glowing above the near car
    apx, apy = c1[0] + 0.02, c1[1] - 0.12
    tip = poly([(apx, apy), (apx - 0.11, -0.05), (apx + 0.11, -0.05)])
    S(cv, tip, hgrad('#f4f8fc', '#5a6470', apx - 0.11, apx + 0.11), bv=0.02, gl=0.8, sh=0.35, ol=0.6)
    cv.mul(tip * lines([((apx + 0.02 * kk, -0.05), (apx, apy)) for kk in (-3, -1, 1, 3)], 0.002), 0.2)
    cv.glow(ell(apx, apy, 0.012), '#e0f0ff', 0.05, 1.0)
    cv.add('#ffffff', ell(apx, apy, 0.008, soft=1.2))
    cv.add('#cfe6ff', blur(line([(apx, apy), (c1[0] + 0.01, c1[1] - 0.02)], 0.006), 0.006) * 0.6)
    return fin(cv)


# ============================================================== ZE 14. THE HOUSE THAT IS NEVER EMPTY
def cyl_module(cv, x0, y0, x1, y1, col='#eceef0', bands=4, vertical=False):
    m = rrect(x0, y0, x1, y1, min(x1 - x0, y1 - y0) * 0.3)
    g = hgrad(lighten(col, 0.3), darken(col, 0.35), x0, x1) if vertical else vgrad(lighten(col, 0.3), darken(col, 0.4), y0, y1)
    S(cv, m, g, bv=0.006, gl=0.6, sh=0.35, ol=0.6)
    if vertical:
        cv.mul(m * lines([((x0, y), (x1, y)) for y in np.linspace(y0, y1, bands + 2)[1:-1]], 0.003), 0.3)
    else:
        cv.mul(m * lines([((x, y0), (x, y1)) for x in np.linspace(x0, x1, bands + 2)[1:-1]], 0.003), 0.3)
    return m


@reg
def hz_ze_never_empty():
    cv = Canvas(8214)
    K.space(cv, '#04061a', nstars=70)
    K.limb(cv, 'earth', y=0.8, r=1.2)
    cv.add('#fff6e0', rmask(-0.15, 0.1, 0.7) ** 2 * 0.35)
    # truss and golden solar wings
    ty = 0.34
    truss = rect(0.05, ty - 0.013, 0.95, ty + 0.013)
    S(cv, truss, '#c8ccd4', bv=0.004, gl=0.5, sh=0.4, ol=0.55)
    cv.mul(truss * lines([((x, ty - 0.013), (x + 0.026, ty + 0.013)) for x in np.arange(0.05, 0.95, 0.026)], 0.002), 0.45)
    for x0 in (0.07, 0.18, 0.73, 0.84):
        for (y0, y1) in ((0.06, 0.32), (0.36, 0.6)):
            pan = rect(x0, y0, x0 + 0.09, y1)
            S(cv, pan, vgrad('#f0c050', '#a8781e', y0, y1), bv=0.003, gl=0.7, sh=0.35, ol=0.55)
            cv.mul(pan * lines([((x0, y), (x0 + 0.09, y)) for y in np.arange(y0, y1, 0.026)] + [((x0 + 0.045, y0), (x0 + 0.045, y1))], 0.002), 0.35)
    # the modules
    cyl_module(cv, 0.46, 0.3, 0.54, 0.66, vertical=True)
    hm = cyl_module(cv, 0.26, 0.39, 0.7, 0.5, bands=5)
    S(cv, ell(0.5, 0.445, 0.05), '#e2e4e8', bv=0.012, gl=0.6, sh=0.3, ol=0.6)
    # the lit window: the crew at supper
    wx_, wy_, wr = 0.36, 0.445, 0.04
    S(cv, ell(wx_, wy_, wr + 0.008), '#8a8e96', bv=0.004, gl=0.6, sh=0.2, ol=0.6)
    win = ell(wx_, wy_, wr)
    cv.over(rgrad(wx_, wy_ - 0.01, wr * 1.2, '#ffe0a0', '#c8762a'), win)
    cv.over('#6a3a1a', ellp(wx_, wy_ + 0.018, 0.026, 0.008) * win)
    for (hx_, hy_, c) in ((wx_ - 0.022, wy_ + 0.002, '#3a2414'), (wx_, wy_ - 0.004, '#1e1410'), (wx_ + 0.022, wy_ + 0.002, '#8a5a2a')):
        cv.over('#4a6a9a', ellp(hx_, hy_ + 0.016, 0.01, 0.008) * win)
        cv.over(SK['fair'], ell(hx_, hy_, 0.007) * win)
        cv.over(c, ell(hx_, hy_ - 0.004, 0.007, 0.004) * win)
    cv.glow(win, '#ffc060', 0.02, 0.5)
    cv.add('#ffffff', ellp(wx_ - 0.015, wy_ - 0.02, 0.012, 0.006, -30) * 0.5)
    # the robot arm swinging a new module into place
    arm = union(line([(0.66, 0.42), (0.76, 0.22)], 0.016), line([(0.76, 0.22), (0.84, 0.5)], 0.014))
    S(cv, arm, '#f2f2ee', bv=0.006, gl=0.5, sh=0.35, ol=0.6)
    for p in ((0.66, 0.42), (0.76, 0.22), (0.84, 0.5)):
        D(cv, ell(p[0], p[1], 0.016), '#5a6070', bv=0.004, gl=0.6)
    nm = rot(rrect(0.72, 0.56, 0.92, 0.63, 0.03), -32, 0.82, 0.595)
    S(cv, nm, vgrad('#ffffff', '#9aa0a8', 0.5, 0.7), bv=0.012, gl=0.6, sh=0.35, ol=0.6)
    cv.mul(nm * lines([((x, 0.45), (x + 0.06, 0.75)) for x in (0.75, 0.8, 0.86)], 0.003), 0.25)
    # two astronauts guiding it
    astro(cv, (0.66, 0.6), (0.62, 0.69), 0.2, 1, arms=([(0.7, 0.6), (0.74, 0.585)], [(0.71, 0.62), (0.75, 0.61)]),
          legs=([(0.58, 0.74), (0.55, 0.78)], [(0.6, 0.75), (0.6, 0.8)]), lit=('#fff6e0', -1.0, -0.4, 0.5))
    astro(cv, (0.9, 0.67), (0.92, 0.76), 0.19, -1, arms=([(0.86, 0.65), (0.84, 0.63)], [(0.86, 0.68), (0.83, 0.66)]),
          legs=([(0.93, 0.81), (0.95, 0.85)], [(0.91, 0.82), (0.9, 0.86)]), lit=('#fff6e0', -1.0, -0.4, 0.5))
    return fin(cv)


# ============================================================== ZE 15. THE CRATERS OF THE ARTISTS
def crater(cv, x, y, rx, k=1.0):
    ry = rx * 0.3
    cv.mul(ell(x, y, rx, ry, soft=1.2), 0.25 * k)
    cv.mul(ell(x - rx * 0.15, y - ry * 0.1, rx * 0.85, ry * 0.75, soft=1.0) * hmask(x + rx * 0.2, x - rx * 0.6), 0.35 * k)
    cv.add('#ffffff', sub(ring(x, y, rx, ry, rx * 0.06), shift(ell(x, y, rx, ry), -0.004, -0.004)) * hmask(x - rx, x + rx) * 0.4 * k)


@reg
def hz_ze_artists_craters():
    cv = Canvas(8215)
    cv.fill('#000000')
    K.stars(cv, 30, region=lambda x, y: y < 0.5 and math.hypot(x - 0.16, y - 0.13) > 0.3)
    # the huge white Sun
    sx, sy = 0.15, 0.13
    cv.add('#fff4dc', rmask(sx, sy, 0.75) ** 2.2 * 0.8)
    cv.glow(ell(sx, sy, 0.13), '#ffffff', 0.05, 0.8)
    cv.over('#ffffff', ell(sx, sy, 0.13, soft=1.5))
    K.rays(cv, sx, sy, '#fff8e8', n=16, strength=0.18, length=0.8)
    # grey, cratered Mercury
    gm = band(0.5, 1.1)
    cv.over(vgrad('#a8a49c', '#55524c', 0.5, 1.0), gm)
    texture(cv, gm, 0.25, 30)
    for (x, y, rx) in ((0.7, 0.56, 0.08), (0.2, 0.6, 0.06), (0.45, 0.55, 0.05), (0.9, 0.62, 0.07), (0.62, 0.72, 0.1), (0.1, 0.76, 0.08)):
        crater(cv, x, y, rx)
    # the mass driver flinging glowing pods into the black
    p0, p1 = (0.06, 0.74), (0.7, 0.4)
    for t in np.linspace(0.08, 0.92, 7):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        S(cv, line([(x, y), (x, 0.74 + 0.02 * t)], 0.006), '#8a8e96', bv=0.002, gl=0.4, sh=0.3, ol=0.55)
    rail = line([p0, p1], 0.014)
    S(cv, rail, '#d8dce2', bv=0.004, gl=0.7, sh=0.4, ol=0.6)
    for t in np.linspace(0.05, 0.98, 16):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        D(cv, rot(ellp(x, y, 0.006, 0.016), 0, x, y), '#c8883a', bv=0.002, gl=0.7)
    for (t, sz) in ((0.55, 0.012), (0.82, 0.012)):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - 0.012
        cv.glow(ell(x, y, sz), '#ffa040', 0.03, 0.9)
        S(cv, ellp(x, y, sz * 1.6, sz * 0.8, -28), '#ffe0a0', bv=0.004, gl=0.8, sh=0.0, ol=0.4)
    for (x, y, sz) in ((0.78, 0.33, 0.011), (0.86, 0.25, 0.009), (0.92, 0.17, 0.007)):
        cv.add('#ffb050', blur(line([(x - 0.06, y + 0.035), (x, y)], 0.006), 0.004) * 0.7)
        cv.glow(ell(x, y, sz), '#ffa040', 0.03, 0.9)
        cv.add('#fff4d0', ell(x, y, sz * 0.8))
    # rows of spidery mining robots
    for (x, y, s) in ((0.5, 0.63, 0.05), (0.6, 0.62, 0.045), (0.7, 0.64, 0.05), (0.8, 0.63, 0.045), (0.9, 0.65, 0.05), (0.55, 0.68, 0.055), (0.67, 0.69, 0.055),
                      (0.79, 0.7, 0.055)):
        cv.mul(ellp(x + s * 1.2, y + s * 0.06, s * 1.4, s * 0.12), 0.4)
        lg = Z()
        for kk in range(6):
            sgn = -1 if kk < 3 else 1
            kx = x + sgn * s * (0.5 + 0.25 * (kk % 3))
            lg = union(lg, line([(x + sgn * s * 0.2, y - s * 0.45), (kx, y - s * 0.75), (kx + sgn * s * 0.2, y)], 0.004))
        S(cv, lg, '#3a3e46', bv=0.001, gl=0.4, sh=0.2, ol=0.5, ow=0.004)
        bm = ellp(x, y - s * 0.5, s * 0.42, s * 0.24)
        S(cv, bm, '#e8e4dc', bv=s * 0.15, gl=0.7, sh=0.2, ol=0.55, ow=0.004)
        cv.add('#ff6a3a', ell(x + s * 0.2, y - s * 0.5, s * 0.06) * 0.9)
    # the crater rim in front, with its small gold plaque
    rimm = poly([(XMIN - 0.1, 0.86)] + [(x, 0.83 - 0.04 * math.sin((x + 0.1) * 2.8)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 30)] + [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    S(cv, rimm, vgrad('#bab6ae', '#4a4640', 0.8, 1.0), bv=0.02, gl=0.3, sh=0.5, ol=0.6)
    texture(cv, rimm, 0.25, 24)
    S(cv, rect(0.335, 0.74, 0.345, 0.84), '#7a7e86', bv=0.003, gl=0.5, sh=0.4, ol=0.55)
    pq = rect(0.25, 0.66, 0.43, 0.75)
    S(cv, pq, agrad('#ffe28a', '#a87a1e', 55), bv=0.008, gl=0.8, sh=0.5, ol=0.6)
    cv.mul(pq * lines([((0.265, y), (0.415, y)) for y in np.linspace(0.68, 0.73, 5)], 0.0022), 0.55)
    for (x, y) in ((0.29, 0.715), (0.33, 0.7), (0.37, 0.708), (0.395, 0.692)):
        cv.over('#4a3008', note_m(x, y, 0.008) * 0.9)
    cv.mul(ellp(0.5, 0.85, 0.2, 0.02) * 0.0, 0.0)
    return fin(cv)


# ============================================================== render + contact sheets
def _sheets(prefix='r8_stories_a', per=8):
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    od = os.path.join(here, 'out', 'event')
    ids = [k for k in ICONS if os.path.exists(os.path.join(od, k + '.png'))]
    outs = []
    for si in range(0, len(ids), per):
        chunk = ids[si:si + per]
        sh = Image.new('RGB', (4 * 264 + 8, 2 * 280 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            im = Image.open(os.path.join(od, k + '.png')).convert('RGB')
            x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
            sh.paste(im, (x, y))
            d.text((x, y + 260), k[:40], fill=(220, 220, 220))
        p = os.path.join(here, 'out', '%s_event_%d.png' % (prefix, si // per + 1))
        sh.save(p)
        outs.append(p)
    for p in outs:
        print(p)


if __name__ == '__main__':
    import paint
    if len(sys.argv) > 1 and sys.argv[1] == 'sheets':
        _sheets()
    else:
        from sheet import run
        run('icons_r8_stories_a', 'r8_stories_a_all', procs=int(os.environ.get('S8A_PROCS', '2')))
        if paint.MODE == 'event':
            _sheets()
    print('S8A_RENDER_DONE')
