"""Round 17 "Mosaic" - batch FH (Ancient II, columns 28-34): 24 button icons + 6 World Wonder splashes of
content/r17/staging/FH/_work/art_FH.tsv (icon 64 + splash 720 x 480 from ONE scene each). Painter r17-art6, 2026-12-19.

    python icons_r17_fh.py [ids] --procs 2                                                         -> out/r17_fh/icon
    $env:PAINT_MODE='splash'; python icons_r17_fh.py [ids] --procs 2; Remove-Item Env:PAINT_MODE   -> out/r17_fh/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r8_world_b import blob, curve, tufts                                  # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke, spread_tree, palm_tree, cauldron, table   # noqa: F401
from icons_r11_pa import rarch, SIT                                              # noqa: F401
from icons_r12_ke import water, rapids, rocks, courses                           # noqa: F401
from icons_r11_rh import cattle                                                  # noqa: F401
from icons_r11_rm import goat                                                    # noqa: F401
from icons_r11_na import dog                                                     # noqa: F401
from icons_r11_sample import sheep                                               # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'ancient'
LINEN = '#f4efe2'
CLAY = '#c8a070'
BRONZE = '#b07a3a'
GRANITE_R = '#a4563f'
BASALT = '#3a3a3e'

TEACH = dict(SIT, a1=[(0.10, 0.46), (0.13, 0.68)])                  # seated cross-legged, near hand raised
SIT_HOLD = dict(SIT, a1=[(0.12, 0.40), (0.20, 0.44)])                 # seated cross-legged, holding something in front


# ===================================================================================== helpers
def R(pts, ang, cx, cy):
    """Rotate points by ang degrees (CCW on screen) about (cx, cy)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca + (y - cy) * sa, cy - (x - cx) * sa + (y - cy) * ca) for (x, y) in pts]


def tablet(cv, cx, cy, w, h, col=CLAY, ang=0, rows=None, sh=0.35):
    """A clay tablet (cushion-shaped) with rows of small wedge marks, never letters."""
    m = rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) * 0.22)
    if ang:
        m = rot(m, ang, cx, cy)
    S(cv, m, vgrad(lighten(col, 0.14), darken(col, 0.22), cy - h / 2, cy + h / 2), bv=min(w, h) * 0.16, gl=0.2, sh=sh, ol=0.5)
    rows = rows or max(2, int(h / max(w * 0.16, 0.012)))
    segs = []
    rng = cv.rng
    for i in range(rows):
        y = cy - h / 2 + h * (i + 0.7) / (rows + 0.4)
        x = cx - w * 0.36
        while x < cx + w * 0.34:
            L = w * (0.04 + 0.07 * rng.random())
            segs.append(((x, y), (x + L, y)))
            x += L + w * 0.05
    segs = [tuple(R(list(s_), ang, cx, cy)) for s_ in segs]
    cv.over(darken(col, 0.6), lines(segs, mw(0.008, 0.0024)) * m * 0.8)
    return m


def fitted_blocks(cv, m, x0, y0, x1, y1, size, col, grout='#16141a', k=0.2, gl=0.25):
    """Irregular fitted stones (basalt, conglomerate) filling mask m."""
    rng = cv.rng
    cv.over(grout, m)
    bl = []
    y, row = y0 + size * 0.45, 0
    while y < y1 + size * 0.5:
        x = x0 + (size * 0.55 if row % 2 else 0.0)
        while x < x1 + size * 0.6:
            w = size * (0.8 + 0.6 * rng.random())
            bl.append(blobm(x + w / 2, y, w * 0.46, size * 0.44, rng, k, 7))
            x += w
        y += size * 0.92
        row += 1
    blocks = union(*bl) * m
    S(cv, blocks, col, bv=size * 0.22, gl=gl, sh=0.0, ol=0.35)
    return blocks


def pot(cv, cx, base, s, col='#b8643a', band_='#3a2418'):
    m = union(ell(cx, base - s * 0.40, s * 0.34, s * 0.38), rect(cx - s * 0.15, base - s * 0.90, cx + s * 0.15, base - s * 0.68),
              ell(cx, base - s * 0.90, s * 0.20, s * 0.05))
    S(cv, m, rgrad(cx - s * 0.12, base - s * 0.55, s * 0.6, lighten(col, 0.22), darken(col, 0.22)), bv=s * 0.08, gl=0.35, sh=0.35)
    cv.over(band_, lines([((cx - s * 0.33, base - s * y), (cx + s * 0.33, base - s * y)) for y in (0.44, 0.54)], mw(0.008, 0.002)) * m * 0.7)


def cup(cv, cx, base, s, col=GOLD):
    """A tall Sumerian beaker / goblet."""
    S(cv, union(poly([(cx - s * 0.32, base - s), (cx + s * 0.32, base - s), (cx + s * 0.14, base - s * 0.30), (cx - s * 0.14, base - s * 0.30)]),
                rect(cx - s * 0.05, base - s * 0.32, cx + s * 0.05, base - s * 0.08), ell(cx, base - s * 0.06, s * 0.2, s * 0.06)),
      hgrad(lighten(col, 0.3), darken(col, 0.25), cx - s * 0.32, cx + s * 0.32), bv=s * 0.08, gl=0.8, sh=0.3)


def hand_at(cv, x, y, s, ang, col='#e8a84a'):
    """A small open hand at the end of an Aten ray: palm + four short fingers pointing along ang (deg, clockwise from +x)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    m = ell(x, y, s * 0.42, s * 0.42)
    segs = [((x + px * s * k * 0.28, y + py * s * k * 0.28), (x + px * s * k * 0.3 + ux * s * 0.85, y + py * s * k * 0.3 + uy * s * 0.85)) for k in (-1.5, -0.5, 0.5, 1.5)]
    m = union(m, lines(segs, s * 0.22))
    S(cv, m, col, bv=s * 0.1, gl=0.6, sh=0.0, ol=0.35)


def heaped_clouds(cv, x0, x1, y, h, rng, top='#c8ccd4', bot='#3a4250'):
    m = Z()
    x = x0
    while x < x1:
        r = h * (0.35 + 0.35 * rng.random())
        m = union(m, ell(x, y - r * 0.6, r * 1.2, r), ell(x + r * 0.6, y - r * 1.2, r * 0.9, r * 0.8))
        x += r * 1.4
    m = union(m, rect(x0, y - h * 0.3, x1, y + h * 0.15))
    S(cv, m, vgrad(top, bot, y - h * 1.6, y + h * 0.2), bv=h * 0.25, gl=0.2, sh=0.0, ol=0.2)
    return m


def column_minoan(cv, x, base, top, w, shaft='#a8322a', cap='#2a1e1a'):
    """A Minoan-Mycenaean column: shaft wider at the top, a black cushion capital."""
    S(cv, poly([(x - w * 0.38, base), (x - w * 0.5, top + w * 0.5), (x + w * 0.5, top + w * 0.5), (x + w * 0.38, base)]),
      hgrad(lighten(shaft, 0.18), darken(shaft, 0.25), x - w * 0.5, x + w * 0.5), bv=w * 0.2, gl=0.35, sh=0.3)
    S(cv, union(ell(x, top + w * 0.35, w * 0.72, w * 0.28), rect(x - w * 0.8, top, x + w * 0.8, top + w * 0.16)), cap, bv=w * 0.12, gl=0.4, sh=0.2)


def lyre_chelys(cv, cx, base, s, shell='#6a4a2a', arm='#e8d8b0'):
    """A Greek tortoise-shell lyre standing upright: a domed shell, two curving horn arms, a crossbar, strings."""
    S(cv, ell(cx, base - s * 0.14, s * 0.22, s * 0.15) * band(-9, base), vgrad(lighten(shell, 0.2), darken(shell, 0.2), base - s * 0.3, base), bv=s * 0.06, gl=0.5, sh=0.35)
    cv.over(darken(shell, 0.45), union(*[regpoly(cx + dx * s, base - s * 0.16 + dy * s, s * 0.05, 6) for dx, dy in ((-0.1, 0.0), (0.0, -0.03), (0.1, 0.0), (-0.05, 0.07), (0.05, 0.07))]) * 0.45)
    for k in (-1, 1):
        S(cv, taper(bez3((cx + k * s * 0.12, base - s * 0.2), (cx + k * s * 0.34, base - s * 0.45), (cx + k * s * 0.08, base - s * 0.70), (cx + k * s * 0.20, base - s * 0.92), 18),
                    s * 0.06, s * 0.035), arm, bv=s * 0.02, gl=0.5, sh=0.25)
    S(cv, line([(cx - s * 0.24, base - s * 0.86), (cx + s * 0.24, base - s * 0.86)], s * 0.045), '#8a5a2a', bv=s * 0.015, gl=0.4, sh=0.2)
    cv.over('#f4ecd0', lines([((cx + k * s * 0.035, base - s * 0.18), (cx + k * s * 0.05, base - s * 0.86)) for k in (-2, -1, 0, 1, 2)], mw(0.005, 0.0016)) * 0.85)


def ivy_ring(cv, cx, cy, rx, ry, s, col='#2a6a2a'):
    """A wreath of ivy leaves lying flat (an ellipse of small three-lobed leaves)."""
    rng = cv.rng
    leaves = []
    n = int(2 * math.pi * max(rx, ry) / (s * 0.8))
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        r = s * (0.45 + 0.15 * rng.random())
        leaves.append(union(ell(x, y, r, r * 0.75), ell(x - r * 0.55, y - r * 0.2, r * 0.55, r * 0.45), ell(x + r * 0.55, y - r * 0.2, r * 0.55, r * 0.45)))
    S(cv, ring(cx, cy, rx, ry, s * 0.25), '#5a3a1a', bv=0.003, sh=0.2)
    S(cv, union(*leaves), vgrad(lighten(col, 0.25), darken(col, 0.2), cy - ry, cy + ry), bv=s * 0.15, gl=0.5, sh=0.3, ol=0.45)


def tree_spread(cv, x, base, h, w, col='#4a7a34', trunk='#5a4030', feathery=True):
    """spread_tree of icons_r11_wm with a seed that stays valid left of the square (x < 0)."""
    S(cv, union(taper([(x, base), (x, base - h * 0.35), (x, base - h * 0.55)], h * 0.12, h * 0.07),
                taper([(x, base - h * 0.4), (x - w * 0.3, base - h * 0.62)], h * 0.06, h * 0.03),
                taper([(x, base - h * 0.42), (x + w * 0.32, base - h * 0.64)], h * 0.06, h * 0.03)), trunk, bv=0.01, sh=0.3)
    rng = np.random.default_rng(abs(int(x * 1000)) + 7)
    lobes = [(x + w * (rng.random() - 0.5) * 0.9, base - h * (0.62 + 0.28 * rng.random()), w * (0.16 + 0.08 * rng.random())) for _ in range(11)]
    m = ells([(lx, ly, r, r * 0.72) for lx, ly, r in lobes])
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.3), base - h, base - h * 0.5), bv=0.02, gl=0.15, sh=0.35)
    if feathery:
        tex(cv, m, 0.35, 70)
    return m


def sky_band(cv, top, bot, y0, y1):
    cv.over(vgrad(top, bot, y0, y1), band(-1, y1))


def mud(cv, m, col, amt=0.18):
    tex(cv, m, amt, 26)


# ===================================================================================== Candle Making
@building(ERA, 'workshop')
def hz_tallow_rendering_house(cv):
    rocks(cv, [(0.15, 0.88, 0.05), (0.27, 0.91, 0.045), (0.58, 0.91, 0.045), (0.69, 0.88, 0.05)], col='#6a5a4a')
    cauldron(cv, 0.42, 0.88, 0.52, col='#a8743a', fill='#f2e4a8')
    cv.add('#fff4c8', ell(0.42, 0.59, 0.20, 0.03) * 0.3)
    thin(cv, line([(0.50, 0.60), (0.66, 0.30)], mw(0.022, 0.008)), '#8a6a44', sh=0.3)
    smoke(cv, 0.40, 0.50, 0.08, n=4, col='#e8e2d4', a=0.45, drift=(-0.01, -0.06))
    # a rack of dipped candles hanging from a rod
    thin(cv, line([(0.06, 0.18), (0.44, 0.18)], mw(0.022, 0.008)), '#6a4a2a', sh=0.35)
    for x in (0.10, 0.16, 0.22, 0.28, 0.34, 0.40):
        S(cv, union(poly([(x - 0.014, 0.20), (x + 0.014, 0.20), (x + 0.010, 0.40), (x - 0.010, 0.40)]), ell(x, 0.40, 0.010, 0.012)),
          hgrad('#fffaf0', '#d8ccaa', x - 0.014, x + 0.014), bv=0.006, gl=0.5, sh=0.25, ol=0.45)
    # set tallow in pale blocks
    for (x0, y0, x1, y1) in ((0.70, 0.80, 0.81, 0.90), (0.81, 0.80, 0.93, 0.90), (0.73, 0.70, 0.85, 0.80), (0.85, 0.71, 0.94, 0.80), (0.77, 0.61, 0.89, 0.71)):
        S(cv, rrect(x0 + 0.003, y0, x1 - 0.003, y1, 0.012), vgrad('#fbf4dc', '#d8c89a', y0, y1), bv=0.012, gl=0.4, sh=0.3, ol=0.5)


# ===================================================================================== Divination
@building(ERA, 'workshop')
def hz_oracle_bone_workshop(cv):
    cv.over(vgrad('#3a2a20', '#1e1410', 0.0, 1.0), band(-1, 2) * 0.6)
    S(cv, poly([(XL, 0.80), (XR, 0.80), (XR, 1.03), (XL, 1.03)]), vgrad('#6a4a30', '#3a2818', 0.80, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    cx, cy, A = 0.42, 0.47, 12
    # a turtle plastron: two rounded lobes joined by the bridge, notched front and back
    m = union(ell(cx, cy - 0.17, 0.22, 0.20), ell(cx, cy + 0.17, 0.20, 0.20), rrect(cx - 0.30, cy - 0.09, cx + 0.30, cy + 0.07, 0.05))
    m = sub(m, union(ell(cx, cy - 0.38, 0.08, 0.05), ell(cx, cy + 0.38, 0.07, 0.05), ell(cx - 0.31, cy + 0.12, 0.08, 0.06), ell(cx + 0.31, cy + 0.12, 0.08, 0.06)))
    m = rot(m, A, cx, cy)
    S(cv, m, rgrad(cx - 0.1, cy - 0.15, 0.5, '#fbf4dc', '#c0a87a'), bv=0.03, gl=0.35, sh=0.5, ol=0.6)
    seams = [((cx, cy - 0.35), (cx, cy + 0.35))] + [((cx - 0.2, cy + dy), (cx + 0.2, cy + dy)) for dy in (-0.2, -0.06, 0.08, 0.22)]
    cv.over('#a88e64', lines([tuple(R(list(s_), A, cx, cy)) for s_ in seams], mw(0.007, 0.0025)) * m * 0.6)
    pits, cracks, marks = [], [], []
    for side in (-1, 1):
        for dy in (-0.22, -0.11, 0.15, 0.26):
            x, y = cx + side * 0.10, cy + dy
            pits.append((x, y))
            cracks += [((x, y - 0.045), (x, y + 0.045)), ((x, y - 0.005), (x + side * 0.05, y - 0.025))]
            for j in range(3):
                mx, my = x + side * 0.065, y + 0.01 + 0.016 * j
                marks.append(((mx, my), (mx + side * 0.016, my + 0.004 * (j % 2))))
    D(cv, ells([(x, y, 0.016, 0.022) for (x, y) in R(pits, A, cx, cy)]) * m, '#9a7a4a', depth=-1)
    cv.over('#2a160a', lines([tuple(R(list(s_), A, cx, cy)) for s_ in cracks], mw(0.012, 0.004)) * m * 0.95)
    cv.over('#a8281a', lines([tuple(R(list(s_), A, cx, cy)) for s_ in marks], mw(0.008, 0.003)) * m * 0.8)
    # the bronze brazier and the heated rod pressed to the shell's edge
    bx, bb = 0.80, 0.95
    for k in (-1, 1):
        thin(cv, line([(bx + k * 0.08, bb - 0.10), (bx + k * 0.11, bb)], mw(0.024, 0.009)), BRONZE, sh=0.3)
    S(cv, union(ell(bx, bb - 0.15, 0.15, 0.08) * band(bb - 0.15, 9), rect(bx - 0.15, bb - 0.19, bx + 0.15, bb - 0.15)), vgrad('#e0a858', '#6a4420', bb - 0.20, bb - 0.07), bv=0.014, gl=0.55, sh=0.4)
    S(cv, ell(bx, bb - 0.19, 0.14, 0.03), '#ff7a2a', bv=0.004, gl=0.3, sh=0, ol=0.4)
    cv.glow(ell(bx, bb - 0.20, 0.13, 0.04), '#ff8a2a', 0.08, 1.0)
    tipx, tipy = R([(cx + 0.29, cy + 0.04)], A, cx, cy)[0]
    S(cv, line([(bx - 0.02, bb - 0.21), (tipx + 0.04, tipy + 0.04)], mw(0.026, 0.01)), '#9a6a34', bv=0.006, gl=0.6, sh=0.4)
    S(cv, line([(tipx + 0.05, tipy + 0.05), (tipx, tipy)], mw(0.03, 0.011)), '#ff5a1a', bv=0.006, gl=0.9, sh=0, ol=0.3)
    cv.glow(ell(tipx, tipy, 0.025), '#ffc040', 0.07, 1.0)
    smoke(cv, tipx - 0.02, tipy - 0.06, 0.04, n=3, col='#e8e0d8', a=0.5)


# ===================================================================================== Leisure
@building(ERA, 'hall')
def hz_banquet_hall(cv):
    lightpool(cv, 0.40, 0.45, 0.6, '#ffd890', 0.25)
    table(cv, 0.06, 0.62, 0.62, 0.22, top='#8a4a2a')
    for (x, y) in ((0.13, 0.575), (0.22, 0.58)):                        # loaves
        S(cv, ell(x, y, 0.05, 0.03), vgrad('#e8b060', '#a8642a', y - 0.03, y + 0.03), bv=0.012, gl=0.4, sh=0.3)
        cv.over('#7a4018', lines([((x - 0.025, y - 0.008), (x + 0.025, y - 0.008))], mw(0.006, 0.002)) * 0.6)
    S(cv, ell(0.38, 0.585, 0.09, 0.03) * band(0.58, 9), '#c87a3a', bv=0.01, gl=0.4, sh=0.3)   # fruit bowl
    S(cv, ells([(0.33 + 0.02 * i, 0.555 - 0.012 * (i % 2), 0.015, 0.015) for i in range(4)]), '#6a2a6a', bv=0.006, gl=0.6, sh=0.1)
    S(cv, ells([(0.40, 0.545, 0.025, 0.025), (0.445, 0.56, 0.022, 0.022)]), '#c8302a', bv=0.008, gl=0.6, sh=0.15)
    pot(cv, 0.54, 0.61, 0.12, col='#c8784a')
    # the bull lyre of Ur: a sound box with a gold bull's head, two arms, a crossbar and strings
    S(cv, rect(0.64, 0.62, 0.92, 0.86), vgrad('#7a4a2a', '#4a2a18', 0.62, 0.86), bv=0.01, gl=0.3, sh=0.4)
    for i, c in enumerate(('#2a4aa8', '#f2ece0', '#b8322a', '#2a4aa8', '#f2ece0', '#b8322a', '#2a4aa8')):
        D(cv, rect(0.655 + i * 0.037, 0.66, 0.685 + i * 0.037, 0.70), c)
    for x0_, x1_, t_ in ((0.69, 0.70, 0.22), (0.88, 0.875, 0.18)):
        S(cv, poly([(x0_ - 0.014, 0.63), (x0_ + 0.014, 0.63), (x1_ + 0.012, t_), (x1_ - 0.012, t_)]), '#6a3a1e', bv=0.006, gl=0.4, sh=0.3)
    S(cv, line([(0.66, 0.225), (0.91, 0.175)], mw(0.026, 0.01)), '#7a4a24', bv=0.006, gl=0.4, sh=0.3)
    cv.over('#f4ecd0', lines([((0.71 + 0.02 * k, 0.63), (0.71 + 0.02 * k, 0.215 - 0.004 * k)) for k in range(8)], mw(0.005, 0.0015)) * 0.85)
    # the bull's head in profile at the front of the box: gold face and muzzle, horns, a lapis beard
    S(cv, poly([(0.62, 0.66), (0.59, 0.73), (0.64, 0.73)]), '#1e2a8a', bv=0.006, gl=0.5, sh=0.2)
    cv.over('#4a6ad0', lines([((0.60 + 0.01 * k, 0.665), (0.60 + 0.012 * k, 0.725)) for k in range(4)], mw(0.005, 0.002)) * 0.6)
    head = union(rot(ell(0.60, 0.585, 0.07, 0.042), 25, 0.60, 0.585), ell(0.635, 0.56, 0.04, 0.045), ell(0.545, 0.62, 0.028, 0.03))
    S(cv, head, rgrad(0.60, 0.55, 0.1, '#fff2a0', '#a8781a'), bv=0.012, gl=0.85, sh=0.35)
    D(cv, ell(0.60, 0.565, 0.009, 0.007), '#1e2a8a')
    S(cv, union(curve([(0.62, 0.53), (0.60, 0.47), (0.64, 0.44)], mw(0.016, 0.006)), curve([(0.645, 0.53), (0.66, 0.47), (0.69, 0.45)], mw(0.016, 0.006))), '#f0d060', bv=0.004, gl=0.7, sh=0.15)
    S(cv, ell(0.655, 0.545, 0.018, 0.01), '#d8a838', bv=0.003, gl=0.5, sh=0)
    # cups raised by the diners in front
    for (bx, by, hx, hy, sk) in ((0.07, 0.97, 0.17, 0.80, SKINS[2]), (0.50, 0.97, 0.41, 0.80, SKINS[3])):
        limb(cv, [(bx, by), ((bx + hx) / 2, hy + 0.08)], 0.075, '#a8503a' if bx < 0.3 else '#3a6a8a')
        limb(cv, [((bx + hx) / 2, hy + 0.08), (hx, hy)], 0.05, sk)
        cup(cv, hx, hy - 0.01, 0.13, col=GOLD if bx < 0.3 else '#d8d8d8')


# ===================================================================================== Matriarchy
@building(ERA, 'country', tod='dusk', ground='#8a8a4a')
def hz_mothers_clan_house(cv):
    S(cv, rect(0.10, 0.58, 0.90, 0.82), vgrad('#c09a68', '#8a6a44', 0.58, 0.82), bv=0.008, gl=0.15, sh=0.35)
    cv.over('#5a3e24', lines([((x, 0.58), (x, 0.82)) for x in np.arange(0.12, 0.90, 0.05)], mw(0.008, 0.003)) * 0.55)
    mud(cv, rect(0.10, 0.58, 0.90, 0.82), '#b08a5a', 0.2)
    roof = poly([(0.03, 0.62), (0.15, 0.30), (0.85, 0.30), (0.97, 0.62)])
    S(cv, roof, vgrad('#e0bc6a', '#8a6a34', 0.30, 0.62), bv=0.02, gl=0.25, sh=0.4)
    cv.over('#7a5a2a', lines([((0.03 + 0.94 * t, 0.62), (0.15 + 0.70 * t, 0.30)) for t in np.linspace(0.02, 0.98, 22)], mw(0.006, 0.0022)) * roof * 0.45)
    S(cv, rect(0.14, 0.285, 0.86, 0.31), '#6a4a24', bv=0.006, sh=0.2)
    D(cv, rect(0.45, 0.64, 0.55, 0.82), '#2a1a10', depth=-1)
    cv.glow(rect(0.46, 0.72, 0.54, 0.82), '#ff9a40', 0.03, 0.5)
    smoke(cv, 0.52, 0.26, 0.06, n=4, col='#d8d0c8', a=0.5)
    # the village ditch in front, a plank bridge to the door
    dm = poly([(XL, 0.90), (XR, 0.88), (XR, 0.95), (XL, 0.97)])
    S(cv, dm, vgrad('#5a4028', '#3a2818', 0.88, 0.97), bv=0.006, gl=0.1, sh=0.0, ol=0.4, depth=-1)
    S(cv, rect(0.44, 0.88, 0.56, 0.92), '#8a6a44', bv=0.005, gl=0.2, sh=0.3)
    # two women grinding grain at saddle querns beside the door
    for (x, d, qx, c) in ((0.27, 1, 0.37, '#a8503a'), (0.73, -1, 0.63, '#5a6a8a')):
        S(cv, ell(qx, 0.855, 0.065, 0.022), '#8a8278', bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell(qx, 0.84, 0.03, 0.014), '#a8a094', bv=0.005, gl=0.4, sh=0.2)
        S(cv, ell(qx + d * 0.04, 0.855, 0.025, 0.01), '#e8d8a0', bv=0.003, gl=0.2, sh=0.0)
        figure(cv, x, 0.875, 0.24, d=d, pose='kneel', coat=c, legs=darken(c, 0.2), skin=SKINS[2], hat='bun', hatc='#1e1410')


@building(ERA, 'interior')
def hz_lady_physicians_hall(cv):
    for i, c in enumerate(('#2a5aa0', '#c84a2a', '#3a8a5a') * 6):        # painted frieze and dado
        D(cv, rect(-0.02 + i * 0.06, 0.08, 0.035 + i * 0.06, 0.13), c)
    D(cv, rect(-0.05, 0.13, 1.05, 0.145), '#e8d8a0')
    D(cv, rect(-0.05, 0.70, 1.05, 0.74), '#3a6a5a')
    # a papyrus-bundle column
    S(cv, rect(0.06, 0.16, 0.14, 0.76), hgrad('#f0e4c8', '#a89670', 0.06, 0.14), bv=0.01, gl=0.3, sh=0.35)
    S(cv, poly([(0.04, 0.16), (0.16, 0.16), (0.13, 0.22), (0.07, 0.22)]), '#3a8a5a', bv=0.006, gl=0.3, sh=0.2)
    # scrolls on a stand
    S(cv, rect(0.66, 0.56, 0.94, 0.60), '#7a4a2a', bv=0.006, gl=0.3, sh=0.35)
    for x in (0.70, 0.78, 0.86):
        S(cv, rect(x - 0.015, 0.60, x + 0.015, 0.76), '#6a3e22', bv=0.004, sh=0.3)
    for (x, y) in ((0.70, 0.535), (0.76, 0.535), (0.82, 0.535), (0.88, 0.535), (0.73, 0.49), (0.79, 0.49), (0.85, 0.49)):
        S(cv, ell(x, y, 0.03, 0.022), '#efe2b8', bv=0.008, gl=0.3, sh=0.25)
        D(cv, ell(x, y, 0.01, 0.008), '#a8946a')
    # the copper basin
    S(cv, union(ell(0.80, 0.86, 0.11, 0.05) * band(0.86, 9), rect(0.69, 0.84, 0.91, 0.86)), vgrad('#e0905a', '#8a4a24', 0.84, 0.91), bv=0.012, gl=0.7, sh=0.35)
    S(cv, ell(0.80, 0.84, 0.11, 0.02), '#9ac8d8', bv=0.004, gl=0.8, sh=0, ol=0.4)
    # the stool and the healer holding a jar of salve
    S(cv, rect(0.24, 0.68, 0.46, 0.71), '#7a4a2a', bv=0.005, gl=0.3, sh=0.3)
    for x in (0.26, 0.44):
        S(cv, rect(x - 0.012, 0.71, x + 0.012, 0.92), '#6a3e22', bv=0.004, sh=0.3)
    P = figure(cv, 0.38, 0.92, 0.66, d=1, pose='sit', coat=LINEN, robe=LINEN, skin=SKINS[3], hat='long', hatc='#1a1410')
    nx, ny = P['n']
    S(cv, ell(nx, ny + 0.02, 0.07, 0.03) * band(ny, 9), '#3a8aa0', bv=0.006, gl=0.5, sh=0.1, ol=0.4)
    hx, hy = P['a1'][1]
    S(cv, union(ell(hx + 0.02, hy - 0.035, 0.03, 0.035), rect(hx + 0.005, hy - 0.085, hx + 0.035, hy - 0.06)), '#f4f0e4', bv=0.008, gl=0.6, sh=0.25)
    S(cv, ell(hx + 0.02, hy - 0.09, 0.022, 0.008), '#8a6a4a', bv=0.003, sh=0)


# ===================================================================================== Resurrection
def _osireion_splash(cv):
    S(cv, rect(1.15, 0.28, XR, 0.31), '#d8b880', bv=0.003, gl=0.2, sh=0.2)
    for (x, d) in ((1.18, -1), (1.22, -1)):
        figure(cv, x, 0.30, 0.08, d=d, pose='stand', coat=LINEN, robe=LINEN, skin=SKINS[3], hat='skull')


@wonder(ERA, 'desert', tod='noon', horizon=0.24, people='none', clouds=0.05, splash=_osireion_splash)
def hz_osireion(cv):
    gy = 0.30
    # Seti's temple on the higher ground behind: a row of white limestone pillars under a roof slab
    tx0, tx1 = (0.50, 0.96) if ICON else (-0.22, 0.70)
    S(cv, rect(tx0, 0.12, tx1, 0.26), '#c8b890', bv=0.004, gl=0.1, sh=0.2)
    for x in np.arange(tx0 + 0.02, tx1, 0.045 if ICON else 0.04):
        S(cv, rect(x - 0.011, 0.14, x + 0.011, 0.26), hgrad('#fbf6ea', '#c8bca4', x - 0.011, x + 0.011), bv=0.004, gl=0.3, sh=0.25, ol=0.4)
    S(cv, rect(tx0 - 0.01, 0.11, tx1 + 0.01, 0.14), '#f0e8d4', bv=0.004, gl=0.3, sh=0.3)
    cv.over(vgrad('#e0c48a', '#c8a468', 0.24, gy), band(0.25, gy + 0.01))
    # the pit: its back wall of sandstone blocks
    wall = band(gy, 0.74)
    S(cv, wall, vgrad('#d8b07a', '#7a5434', gy, 0.74), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    courses(cv, wall, gy + 0.05, 0.74, 0.055, '#5a3a24', a=0.45, w=mw(0.006, 0.002), x0=XL, x1=XR)
    cv.mul(blur(band(gy, gy + 0.12), 0.04), 0.35)
    x0, x1 = (0.11, 0.89) if ICON else (-0.14, 1.14)
    # the channel of dark water all round the island
    wat = union(band(0.84, 0.98), rect(XL, 0.70, x0 + 0.01, 0.98), rect(x1 - 0.01, 0.70, XR, 0.98))
    water(cv, wat, '#3a6a54', '#0e2a22', 0.70, 0.98, n=22, col='#d8f0d8', a=0.45, w=mw(0.008, 0.003))
    S(cv, rect(XL, 0.975, XR, 1.03), '#c8a068', bv=0.006, gl=0.2, sh=0.4)
    # the island and its granite hall
    S(cv, rect(x0, 0.72, x1, 0.84), vgrad('#c87a5e', '#7a3a2a', 0.72, 0.84), bv=0.008, gl=0.3, sh=0.4)
    n_back, n_front = (2, 3) if ICON else (4, 5)
    pw = 0.13 if ICON else 0.11
    for i in range(n_back):
        x = x0 + (x1 - x0) * (i + 1) / (n_back + 1)
        S(cv, rect(x - pw * 0.35, 0.40, x + pw * 0.35, 0.73), hgrad('#8a4434', '#4a2018', x - pw * 0.35, x + pw * 0.35), bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(x0 + 0.02, 0.36, x1 - 0.02, 0.41), '#6a3020', bv=0.006, gl=0.2, sh=0.3)
    xs = np.linspace(x0 + pw * 0.6, x1 - pw * 0.6, n_front)
    for x in xs:
        pm = rect(x - pw / 2, 0.30, x + pw / 2, 0.80)
        S(cv, pm, hgrad(lighten(GRANITE_R, 0.18), darken(GRANITE_R, 0.3), x - pw / 2, x + pw / 2), bv=0.012, gl=0.35, sh=0.45)
        tex(cv, pm, 0.25, 90)
        cv.over('#c86a5a', rect(x - pw * 0.42, 0.85, x + pw * 0.42, 0.97) * 0.22)
    beam = rect(x0 - 0.01, 0.24, x1 + 0.01, 0.31)
    S(cv, beam, vgrad('#c06a52', '#7a3626', 0.24, 0.31), bv=0.01, gl=0.35, sh=0.45)
    tex(cv, beam, 0.2, 90)
    # light falling in from above
    cv.add('#fff2d0', blur(poly([(x0 + 0.05, 0.31), (x0 + 0.22, 0.31), (x0 + 0.40, 0.84), (x0 + 0.18, 0.84)]), 0.03) * 0.22)


@building(ERA, 'interior')
def hz_funerary_papyrus_workshop(cv):
    cv.over(vgrad('#8a5a36', '#4a2e1a', 0.0, 1.0), band(-1, 2))
    cv.over('#3a2010', lines([((XL, y), (XR, y)) for y in (0.24, 0.50, 0.76)], mw(0.008, 0.003)) * 0.5)
    A, cx, cy = 6, 0.48, 0.44
    pap = rot(rect(0.06, 0.18, 0.86, 0.70), A, cx, cy)
    S(cv, pap, vgrad('#f2e4b8', '#d8c48e', 0.18, 0.70), bv=0.006, gl=0.2, sh=0.45, ol=0.5)
    cv.over('#c8b07a', lines([tuple(R([(0.06, y), (0.86, y)], A, cx, cy)) for y in np.arange(0.20, 0.70, 0.025)], mw(0.004, 0.0015)) * pap * 0.35)
    roll = rot(rrect(0.84, 0.16, 0.93, 0.72, 0.04), A, cx, cy)
    S(cv, roll, hgrad('#f4e8c4', '#b8a070', 0.84, 0.93), bv=0.02, gl=0.4, sh=0.4)
    # the vignette: the weighing of the heart - a balance between a figure and a seated god
    ink, red = '#1e1812', '#a82a1a'
    bx, by = R([(0.30, 0.40)], A, cx, cy)[0]
    thin(cv, line([(bx, by - 0.16), (bx, by + 0.18)], mw(0.014, 0.005)), ink, sh=0)
    thin(cv, line([(bx - 0.10, by - 0.12), (bx + 0.10, by - 0.15)], mw(0.012, 0.004)), ink, sh=0)
    for (px, py) in ((bx - 0.10, by - 0.12), (bx + 0.10, by - 0.15)):
        cv.over(ink, lines([((px, py), (px - 0.03, py + 0.07)), ((px, py), (px + 0.03, py + 0.07))], mw(0.006, 0.002)) * 0.9)
        S(cv, ell(px, py + 0.075, 0.035, 0.012) * band(py + 0.075, 9), GOLD, bv=0.003, gl=0.6, sh=0, ol=0.4)
    S(cv, ell(bx - 0.10, by - 0.06, 0.012, 0.014), red, bv=0.003, sh=0, ol=0.3)
    fx, fy = R([(0.12, 0.62)], A, cx, cy)[0]
    S(cv, union(poly([(fx - 0.035, fy), (fx + 0.035, fy), (fx + 0.02, fy - 0.20), (fx - 0.02, fy - 0.20)]), ell(fx, fy - 0.23, 0.022, 0.026)), LINEN, bv=0.004, gl=0.2, sh=0, ol=0.6)
    S(cv, ell(fx, fy - 0.245, 0.024, 0.014), ink, bv=0.002, sh=0, ol=0.2)
    gx, gy_ = R([(0.47, 0.62)], A, cx, cy)[0]
    S(cv, union(rect(gx - 0.03, gy_ - 0.10, gx + 0.03, gy_), ell(gx, gy_ - 0.14, 0.02, 0.025), poly([(gx - 0.012, gy_ - 0.16), (gx + 0.012, gy_ - 0.16), (gx, gy_ - 0.22)])), '#2a8a6a', bv=0.004, gl=0.2, sh=0, ol=0.6)
    # columns of hieroglyphs on the right
    cols = []
    glyph = []
    for j, x in enumerate(np.arange(0.56, 0.82, 0.045)):
        cols.append(((x, 0.22), (x, 0.66)))
        for k, y in enumerate(np.arange(0.25, 0.64, 0.045)):
            q = (j * 3 + k) % 4
            gxx, gyy = x + 0.0225, y + 0.02
            if q == 0:
                glyph.append(ell(gxx, gyy, 0.012, 0.009))
            elif q == 1:
                glyph.append(rect(gxx - 0.014, gyy - 0.004, gxx + 0.014, gyy + 0.004))
            elif q == 2:
                glyph.append(poly([(gxx - 0.012, gyy + 0.01), (gxx, gyy - 0.012), (gxx + 0.012, gyy + 0.01)]))
            else:
                glyph.append(rect(gxx - 0.004, gyy - 0.014, gxx + 0.004, gyy + 0.012))
    cv.over(ink, rot(lines(cols, mw(0.005, 0.0018)), A, cx, cy) * 0.6)
    gm = rot(union(*glyph), A, cx, cy)
    cv.over(ink, gm * 0.8)
    cv.over(red, rot(union(*glyph[::5]), A, cx, cy) * 0.9)
    # the scribe's palette (two ink wells, a slot of reed pens) and a reed pen
    pal = rot(rrect(0.14, 0.80, 0.86, 0.88, 0.02), -4, 0.5, 0.84)
    S(cv, pal, vgrad('#d8b47a', '#9a7444', 0.80, 0.88), bv=0.01, gl=0.35, sh=0.45)
    D(cv, ell(0.22, 0.84, 0.03, 0.025), '#1a1410', depth=-1)
    D(cv, ell(0.32, 0.835, 0.03, 0.025), '#b02a1a', depth=-1)
    D(cv, rot(rect(0.42, 0.825, 0.82, 0.85), -4, 0.5, 0.84), '#6a4a2a', depth=-1)
    cv.over('#c8a864', rot(lines([((0.44, 0.83), (0.80, 0.83)), ((0.46, 0.843), (0.79, 0.843))], mw(0.008, 0.003)), -4, 0.5, 0.84))
    thin(cv, line([(0.46, 0.74), (0.86, 0.56)], mw(0.014, 0.005)), '#c8aa6a', sh=0.4)
    thin(cv, line([(0.46, 0.74), (0.50, 0.722)], mw(0.014, 0.005)), '#1a1410', sh=0)


# ===================================================================================== Specialization
@building(ERA, 'town', tod='day', ground='#c8b088')
def hz_craftsmens_quarter(cv):
    W = '#c89a6a'
    block = rect(0.02, 0.30, 0.98, 0.84)
    S(cv, block, vgrad(lighten(W, 0.1), darken(W, 0.15), 0.30, 0.84), bv=0.008, gl=0.15, sh=0.35)
    mud(cv, block, W, 0.2)
    S(cv, rect(0.0, 0.27, 1.0, 0.31), darken(W, 0.12), bv=0.005, sh=0.2)
    for x in (0.02, 0.35, 0.65, 0.98):
        S(cv, ell(x, 0.27, 0.015, 0.01), '#6a4a2a', bv=0.003, sh=0.1)          # roof beam ends
    shops = ((0.06, 0.31), (0.37, 0.63), (0.69, 0.94))
    for (a, b) in shops:
        D(cv, rect(a, 0.46, b, 0.84), '#3a2418', depth=-1)
        cv.add('#ffcf8a', blur(rect(a, 0.56, b, 0.84), 0.04) * 0.18)
        S(cv, rect(a - 0.015, 0.43, b + 0.015, 0.47), '#6a4428', bv=0.005, gl=0.3, sh=0.3)
        S(cv, poly([(a - 0.02, 0.43), (b + 0.02, 0.43), (b + 0.04, 0.38), (a - 0.04, 0.38)]), '#c8b070', bv=0.006, gl=0.2, sh=0.3)
        cv.over('#8a7440', lines([((x, 0.38), (x, 0.43)) for x in np.arange(a - 0.03, b + 0.04, 0.012)], mw(0.004, 0.0015)) * 0.5)
    # potter: wheel and pots
    S(cv, ell(0.17, 0.72, 0.07, 0.018), '#8a6a4a', bv=0.004, gl=0.3, sh=0.2)
    S(cv, rect(0.165, 0.72, 0.175, 0.80), '#5a3a22', bv=0.002, sh=0.2)
    pot(cv, 0.17, 0.71, 0.10, col='#c8704a')
    figure(cv, 0.26, 0.84, 0.20, d=-1, pose='work', coat='#e8dcc0', legs='#e8dcc0', skin=SKINS[3], hat='hair')
    for (x, s) in ((0.04, 0.10), (0.11, 0.08), (0.30, 0.09)):
        pot(cv, x + 0.02, 0.92, s, col=('#b8643a', '#d08a50', '#a85a30')[int(x * 30) % 3])
    # weaver: an upright loom with striped cloth
    for x in (0.41, 0.59):
        S(cv, rect(x - 0.01, 0.48, x + 0.01, 0.84), '#6a4428', bv=0.003, sh=0.3)
    S(cv, rect(0.39, 0.48, 0.61, 0.51), '#7a5030', bv=0.004, sh=0.3)
    cloth = rect(0.42, 0.51, 0.58, 0.70)
    S(cv, cloth, '#c8382a', bv=0.004, gl=0.2, sh=0.2)
    cv.over('#2a4aa0', union(*[rect(0.42, y, 0.58, y + 0.022) for y in (0.54, 0.62)]) * 0.95)
    cv.over('#f2e6c0', union(*[rect(0.42, y, 0.58, y + 0.01) for y in (0.58, 0.665)]) * 0.95)
    cv.over('#e8dcc0', lines([((x, 0.70), (x, 0.80)) for x in np.arange(0.43, 0.58, 0.012)], mw(0.004, 0.0015)) * 0.7)
    cv.over('#8a8a80', ells([(x, 0.81, 0.008, 0.012) for x in np.arange(0.43, 0.58, 0.024)]) * 0.9)
    # smith: a glowing hearth, an anvil stone, an oxhide copper ingot
    cv.glow(ell(0.86, 0.66, 0.05, 0.04), '#ff8a2a', 0.05, 0.9)
    S(cv, ell(0.86, 0.68, 0.06, 0.03), '#ff9a3a', bv=0.006, gl=0.5, sh=0, ol=0.3)
    S(cv, rect(0.74, 0.74, 0.82, 0.84), '#7a7470', bv=0.008, gl=0.3, sh=0.3)
    figure(cv, 0.78, 0.74, 0.18, d=1, pose='raise', coat='#8a5a3a', legs='#5a3a22', skin=SKINS[3], hat='hair')
    ing = poly([(0.86, 0.86), (0.97, 0.86), (0.99, 0.82), (0.96, 0.84), (0.87, 0.84), (0.84, 0.82)])
    S(cv, union(ing, rect(0.855, 0.84, 0.975, 0.92), poly([(0.84, 0.94), (0.86, 0.92), (0.97, 0.92), (0.99, 0.94)])), vgrad('#e08a50', '#8a4a22', 0.82, 0.94), bv=0.008, gl=0.7, sh=0.4)
    tufts(cv, cv.rng, 0.0, 1.0, 0.93, 0.99, 6, 0.03, '#8a8a4a')


# ===================================================================================== Gears
@building(ERA, 'river', tod='day', ground='#7a9a4a')
def hz_saqiyah(cv):
    S(cv, poly([(0.44, 0.84), (XR, 0.80), (XR, 1.03), (0.40, 1.03)]), vgrad('#6aa8c8', '#1a5a80', 0.80, 1.0), bv=0.004, gl=0.5, sh=0.0, ol=0.4)
    S(cv, rect(0.48, 0.80, 0.50, 0.86), '#7a6a5a', bv=0.003, sh=0.2)
    cx, cy, r = 0.69, 0.56, 0.27
    # trough catching the water at the top
    S(cv, poly([(0.78, 0.30), (1.02, 0.36), (1.02, 0.40), (0.78, 0.34)]), '#7a5030', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#8ac8e8', poly([(0.80, 0.305), (1.02, 0.36), (1.02, 0.37), (0.80, 0.318)]) * 0.9)
    # the pot wheel
    S(cv, union(ring(cx, cy, r, r, mw(0.03, 0.012)), lines([((cx + r * math.cos(a), cy + r * math.sin(a)), (cx - r * math.cos(a), cy - r * math.sin(a))) for a in np.radians([0, 45, 90, 135])], mw(0.02, 0.008))),
      '#7a5030', bv=0.006, gl=0.35, sh=0.35)
    S(cv, ell(cx, cy, 0.04, 0.04), '#5a3a22', bv=0.01, gl=0.4, sh=0.2)
    for a in np.arange(0, 360, 30):
        t = math.radians(a)
        px, py = cx + (r + 0.035) * math.cos(t), cy + (r + 0.035) * math.sin(t)
        pm = rot(union(ell(px, py, 0.032, 0.026), rect(px - 0.014, py - 0.032, px + 0.014, py - 0.012)), -a - 90, px, py)
        S(cv, pm, '#c8683a', bv=0.008, gl=0.45, sh=0.25, ol=0.5)
    cv.over('#a8e0f8', curve([(0.80, 0.33), (0.82, 0.38), (0.83, 0.44)], mw(0.014, 0.005)) * 0.6)
    # the axle to the upright pegged gear, meshing with the horizontal gear wheel the ox turns
    thin(cv, line([(cx, cy), (0.47, cy + 0.02)], mw(0.024, 0.009)), '#6a4428', sh=0.3)
    S(cv, ring(0.47, 0.58, 0.065, 0.065, mw(0.022, 0.009)), '#7a5030', bv=0.004, gl=0.3, sh=0.3)
    cv.over('#c8a070', ells([(0.47 + 0.075 * math.cos(t), 0.58 + 0.075 * math.sin(t), 0.01, 0.01) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]))
    gx, gy, grx, gry = 0.32, 0.68, 0.16, 0.045
    S(cv, rect(gx - 0.014, 0.50, gx + 0.014, 0.69), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, ring(gx, gy, grx, gry, mw(0.028, 0.011)), '#7a5030', bv=0.005, gl=0.35, sh=0.35)
    pegs = [((gx + grx * math.cos(t), gy + gry * math.sin(t)), (gx + grx * math.cos(t), gy + gry * math.sin(t) - 0.03)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
    thin(cv, lines(pegs, mw(0.014, 0.005)), '#c8a070', sh=0.1)
    thin(cv, line([(gx, 0.52), (0.12, 0.76)], mw(0.024, 0.009)), '#6a4428', sh=0.3)
    cattle(cv, 0.26, 0.98, 0.36, d=-1, col='#5a3a26', horns='#efe4cc')
    S(cv, line([(0.10, 0.75), (0.16, 0.77)], mw(0.03, 0.012)), '#8a6a44', bv=0.004, gl=0.3, sh=0.2)


# ===================================================================================== Locks
@building(ERA, 'interior')
def hz_strong_room(cv):
    wallm = band(-1, 0.80)
    courses(cv, wallm, 0.02, 0.80, 0.05, '#5a3e26', a=0.35, w=mw(0.006, 0.002), x0=XL, x1=XR)
    S(cv, rect(0.10, 0.08, 0.66, 0.94), vgrad('#b8a888', '#7a6a54', 0.08, 0.94), bv=0.012, gl=0.25, sh=0.45)   # stone frame
    door = rect(0.15, 0.13, 0.61, 0.94)
    S(cv, door, vgrad('#7a4a2a', '#4a2c18', 0.13, 0.94), bv=0.008, gl=0.25, sh=0.0, ol=0.5)
    cv.over('#2a180c', lines([((x, 0.13), (x, 0.94)) for x in np.arange(0.15 + 0.077, 0.61, 0.077)], mw(0.008, 0.003)) * door * 0.7)
    for y in (0.24, 0.80):
        S(cv, rect(0.15, y - 0.03, 0.61, y + 0.03), '#5a3620', bv=0.006, gl=0.3, sh=0.3)
        S(cv, ells([(x, y, 0.012, 0.012) for x in np.arange(0.19, 0.60, 0.077)]), BRONZE, bv=0.005, gl=0.8, sh=0.1)
    # the long bolt through two bronze staples into the lock box on the wall
    S(cv, rrect(0.08, 0.47, 0.78, 0.535, 0.015), vgrad('#c89a60', '#7a5430', 0.47, 0.535), bv=0.01, gl=0.45, sh=0.4)
    for x in (0.24, 0.50):
        S(cv, rect(x - 0.025, 0.455, x + 0.025, 0.55), '#a8743a', bv=0.006, gl=0.7, sh=0.3)
    S(cv, rect(0.68, 0.40, 0.80, 0.60), vgrad('#8a5a34', '#5a3820', 0.40, 0.60), bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(0.715, 0.44, 0.765, 0.47), '#1a100a', depth=-1)
    # the great wooden pin-lock key leaning against the wall
    k0, k1 = (0.74, 0.96), (0.93, 0.22)
    S(cv, line([k0, k1], mw(0.045, 0.018)), vgrad('#e0c08a', '#a07a48', 0.2, 1.0), bv=0.012, gl=0.4, sh=0.45)
    ux, uy = (k1[0] - k0[0]), (k1[1] - k0[1])
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    pegs = [((k0[0] + ux * t, k0[1] + uy * t), (k0[0] + ux * t + 0.035, k0[1] + uy * t + 0.008)) for t in (0.03, 0.07, 0.11)]
    thin(cv, lines(pegs, mw(0.016, 0.006)), '#8a6a40', sh=0.2)
    S(cv, ell(k1[0], k1[1], 0.03, 0.03), '#c8a070', bv=0.008, gl=0.4, sh=0.3)
    D(cv, ell(k1[0], k1[1], 0.012, 0.012), '#3a2414', depth=-1)


# ===================================================================================== Magic
@building(ERA, 'interior')
def hz_exorcists_house(cv):
    cv.over(vgrad('#5a3426', '#2a1810', 0.0, 0.74), band(-1, 0.74))
    lightpool(cv, 0.80, 0.60, 0.5, '#ff9a4a', 0.35)
    S(cv, rect(XL, 0.72, XR, 0.80), vgrad('#b08a64', '#8a6444', 0.72, 0.80), bv=0.008, gl=0.25, sh=0.3)
    S(cv, rect(XL, 0.80, XR, 1.03), vgrad('#6a4a32', '#3a2618', 0.80, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    tablet(cv, 0.26, 0.48, 0.30, 0.46, col='#d0a874', ang=5, rows=9)
    cv.add('#ffd8a0', blur(rect(0.10, 0.26, 0.42, 0.72), 0.05) * 0.08)
    # a clay guardian dog figurine, sitting
    dx, db = 0.60, 0.74
    body = union(ell(dx - 0.03, db - 0.05, 0.08, 0.05), poly([(dx - 0.02, db - 0.03), (dx + 0.03, db - 0.14), (dx + 0.08, db - 0.13), (dx + 0.07, db)]),
                 ell(dx + 0.06, db - 0.15, 0.045, 0.04), poly([(dx + 0.08, db - 0.165), (dx + 0.135, db - 0.14), (dx + 0.13, db - 0.12), (dx + 0.08, db - 0.12)]),
                 rect(dx + 0.03, db - 0.05, dx + 0.075, db), ell(dx - 0.10, db - 0.03, 0.03, 0.015))
    S(cv, body, vgrad('#d8a878', '#8a5a34', db - 0.2, db), bv=0.016, gl=0.35, sh=0.45)
    S(cv, poly([(dx + 0.02, db - 0.17), (dx + 0.035, db - 0.20), (dx + 0.06, db - 0.18)]), '#9a6a40', bv=0.004, gl=0.3, sh=0.1)
    D(cv, rect(dx + 0.01, db - 0.115, dx + 0.085, db - 0.10), '#3a6aa0')
    D(cv, ell(dx + 0.08, db - 0.155, 0.007, 0.007), '#2a1a10')
    # a bowl of smouldering herbs
    bx = 0.82
    S(cv, union(ell(bx, db - 0.05, 0.09, 0.05) * band(db - 0.06, 9), rect(bx - 0.09, db - 0.07, bx + 0.09, db - 0.05)), vgrad('#c8844a', '#6a3a1e', db - 0.08, db), bv=0.012, gl=0.4, sh=0.35)
    S(cv, ell(bx, db - 0.07, 0.085, 0.018), '#3a2a1e', bv=0.003, sh=0, ol=0.4)
    cv.over('#ff7a2a', ells([(bx - 0.03, db - 0.072, 0.012, 0.006), (bx + 0.02, db - 0.07, 0.014, 0.006)]))
    cv.glow(ell(bx, db - 0.08, 0.05, 0.02), '#ff9a3a', 0.04, 0.8)
    S(cv, union(*[curve([(bx - 0.04 + 0.02 * k, db - 0.08), (bx - 0.02 + 0.03 * k, db - 0.05)], mw(0.008, 0.003)) for k in range(3)]), '#5a7a3a', bv=0.002, sh=0)
    sm = Z()
    for i in range(14):
        t = i / 13
        sm = union(sm, ell(bx + 0.05 * math.sin(t * 7) - 0.02 * t, db - 0.12 - 0.55 * t, 0.025 + 0.04 * t, 0.03 + 0.03 * t, soft=3.0))
    cv.over('#b8c0d0', sm * 0.45)


# ===================================================================================== Monotheism
def _aten_splash(cv):
    pass


def _rays(cv, cx, cy, r, a0, a1, n, L0, L1, hs):
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        t = math.radians(a)
        L = L0 + (L1 - L0) * (0.5 + 0.5 * math.cos(2 * t))
        p0 = (cx + math.cos(t) * r * 1.05, cy + math.sin(t) * r * 1.05)
        p1 = (cx + math.cos(t) * (r + L), cy + math.sin(t) * (r + L))
        S(cv, line([p0, p1], mw(0.012, 0.004)), '#f2c040', bv=0.003, gl=0.6, sh=0.0, ol=0.25)
        hand_at(cv, p1[0], p1[1], hs, a)


def _altar(cv, x, base, s, heap):
    S(cv, rect(x - s * 0.5, base - s * 0.55, x + s * 0.5, base), vgrad('#fbf6ea', '#c8bca0', base - s * 0.55, base), bv=s * 0.08, gl=0.3, sh=0.3, ol=0.45)
    S(cv, ell(x, base - s * 0.58, s * 0.42, s * 0.2) * band(-9, base - s * 0.5), heap, bv=s * 0.08, gl=0.4, sh=0.1, ol=0.4)
    cv.over('#c83a3a', ell(x - s * 0.15, base - s * 0.7, s * 0.09, s * 0.07))
    cv.over('#3a7ac8', ell(x + s * 0.17, base - s * 0.66, s * 0.08, s * 0.06))


@wonder(ERA, 'desert', tod='noon', horizon=0.52, people='none', clouds=0.0, splash=_aten_splash)
def hz_great_temple_of_the_aten(cv):
    sky_band(cv, '#5a9ad8', '#e8f0f4', 0.0, 0.56)
    if not ICON:
        K.hills(cv, 0.42, '#c8a070', 0.05)                                  # the eastern cliffs
        cv.over('#d8b07a', band(0.42, 0.50))
        S(cv, rect(XL, 0.455, XR, 0.475), '#4a8ac0', bv=0.003, gl=0.6, sh=0.0, ol=0.3)   # the Nile
        for x in np.arange(XL, XR, 0.07):
            palm_tree(cv, x + 0.02 * math.sin(x * 13), 0.46, 0.06, lean=0.1 * math.sin(x * 7), col='#3a7a3a')
    court = band(0.56 if ICON else 0.53, 1.03)
    cv.over(vgrad('#efe4c8', '#d8c8a0', 0.56, 1.0), court)
    # enclosure wall and pylons
    wy = 0.56 if ICON else 0.53
    S(cv, rect(XL, wy - 0.05, XR, wy + 0.01), '#f4ecdc', bv=0.004, gl=0.2, sh=0.25)
    pyl = [(0.06, 0.12), (0.94, 0.12)] if ICON else [(0.30, 0.13), (0.70, 0.13), (-0.12, 0.11), (1.12, 0.11)]
    for (px, pw) in pyl:
        S(cv, poly([(px - pw / 2, wy + 0.01), (px - pw * 0.4, wy - 0.17), (px + pw * 0.4, wy - 0.17), (px + pw / 2, wy + 0.01)]), vgrad('#fbf6ea', '#d8ccb0', wy - 0.17, wy), bv=0.006, gl=0.3, sh=0.3)
        D(cv, rect(px - pw * 0.42, wy - 0.17, px + pw * 0.42, wy - 0.155), '#c8a848')
    if not ICON:                                                          # the high altar and the royal couple
        S(cv, rect(0.36, 0.48, 0.64, 0.56), '#f6f0e2', bv=0.006, gl=0.3, sh=0.3)
        S(cv, poly([(0.45, 0.56), (0.55, 0.56), (0.57, 0.62), (0.43, 0.62)]), '#ece2cc', bv=0.004, sh=0.2)
        P1 = figure(cv, 0.47, 0.48, 0.10, d=1, pose='both', coat=LINEN, robe=LINEN, skin=SKINS[3], hat='bun', hatc='#2a4aa0')
        P2 = figure(cv, 0.53, 0.48, 0.095, d=-1, pose='both', coat=LINEN, robe=LINEN, skin=SKINS[2], hat='long', hatc='#2a4aa0')
        for P in (P1, P2):
            hx, hy = P['a1'][1]
            S(cv, ell(hx, hy - 0.008, 0.012, 0.008), '#e8b050', bv=0.003, gl=0.5, sh=0)
    # rows of offering tables
    rows = ((0.66, 0.050, 5), (0.75, 0.065, 4), (0.86, 0.085, 4), (0.99, 0.11, 3)) if ICON else ((0.60, 0.030, 15), (0.66, 0.040, 12), (0.73, 0.052, 10), (0.82, 0.068, 8), (0.93, 0.088, 6), (1.05, 0.11, 5))
    heaps = ('#d8a050', '#e8c070', '#c88a40')
    for j, (y, s, n) in enumerate(rows):
        span = (0.08, 0.92) if ICON else (XMIN + 0.04, XMAX - 0.04)
        xs = np.linspace(span[0], span[1], n) + (0.0 if j % 2 == 0 else (span[1] - span[0]) / n * 0.5 * (1 if ICON else 0.6))
        for i, x in enumerate(xs):
            if ICON and x > 0.95:
                continue
            _altar(cv, x, y, s, heaps[(i + j) % 3])
    # the sun disc and its rays ending in hands
    cx, cy, r = 0.50, 0.22 if ICON else 0.18, 0.11 if ICON else 0.085
    cv.glow(ell(cx, cy, r), '#fff2a0', r * 2.0, 0.9)
    if ICON:
        _rays(cv, cx, cy, r, 35, 145, 9, 0.22, 0.30, 0.03)
    else:
        _rays(cv, cx, cy, r, 20, 160, 17, 0.20, 0.30, 0.016)
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.35, cy - r * 0.35, r * 1.6, '#fff8c0', '#e0901a'), bv=r * 0.25, gl=0.8, sh=0.2, ol=0.45)
    S(cv, union(ell(cx, cy + r * 1.02, r * 0.12, r * 0.14), rect(cx - r * 0.05, cy + r * 1.1, cx + r * 0.05, cy + r * 1.28)), '#e0a020', bv=0.003, gl=0.5, sh=0, ol=0.4)


# ===================================================================================== Patriarchy
def _atreus_splash(cv):
    for (x, b, s, c) in ((0.36, 0.93, 0.13, '#5a6a8a'), (0.42, 0.95, 0.12, '#a8503a')):
        figure(cv, x, b, s, d=1, pose='walk', coat=c, robe=c, skin=SKINS[2], hat='hair')


@wonder(ERA, 'country', tod='day', horizon=0.50, ground='#8a9a58', people='none', clouds=0.25, splash=_atreus_splash)
def hz_treasury_of_atreus(cv):
    STN = '#b0a084'
    rng = cv.rng
    if not ICON:                                                          # the citadel hill and the far slopes
        K.hills(cv, 0.44, '#7a8a5a', 0.06)
        S(cv, poly([(-0.30, 0.46), (-0.18, 0.30), (-0.06, 0.28), (0.06, 0.40), (0.10, 0.48)]), '#8a8a5a', bv=0.01, gl=0.15, sh=0.2)
        S(cv, rect(-0.17, 0.27, -0.05, 0.31), '#b8a888', bv=0.004, sh=0.2)
        for x in (-0.24, 1.06, 1.14, 1.20):
            K.tree(cv, x, 0.52, 0.16, kind='pine', leaf='#2f5a2c')
    # the mound over the tomb
    S(cv, ell(0.50, 0.50, 0.62 if ICON else 0.75, 0.42) * band(-9, 0.60), vgrad('#9ab060', '#5a7a34', 0.08, 0.6), bv=0.03, gl=0.15, sh=0.3)
    tex(cv, ell(0.50, 0.50, 0.75, 0.42) * band(-9, 0.6), 0.2, 50)
    fx0, fx1, ft, fb = 0.22, 0.78, 0.14, 0.92
    # the dromos walls running toward us
    far = XL if not ICON else -0.04
    lw = poly([(fx0, ft + 0.02), (fx0, fb), (far, 1.06), (far, ft + 0.30 if ICON else 0.62)])
    rw = poly([(fx1, ft + 0.02), (fx1, fb), (1 - far, 1.06), (1 - far, ft + 0.30 if ICON else 0.62)])
    S(cv, lw, vgrad('#8a7a64', '#5a4c3c', 0.1, 1.0), bv=0.006, gl=0.1, sh=0.3)
    S(cv, rw, vgrad('#d8c8a8', '#9a8a70', 0.1, 1.0), bv=0.006, gl=0.2, sh=0.3)
    segs = []
    for t in np.linspace(0.08, 0.92, 9):
        for (x_a, x_b) in ((fx0, far), (fx1, 1 - far)):
            ya, yb = ft + 0.02 + (fb - ft - 0.02) * t, (ft + 0.30 if ICON else 0.62) + (1.06 - (ft + 0.30 if ICON else 0.62)) * t
            segs.append(((x_a, ya), (x_b, yb)))
    cv.over('#3a3024', lines(segs, mw(0.006, 0.002)) * union(lw, rw) * 0.5)
    S(cv, poly([(fx0, fb), (fx1, fb), (1 - far, 1.06), (far, 1.06)]), vgrad('#c8b088', '#a08a64', fb, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    # the facade of fitted conglomerate blocks
    fac = rect(fx0, ft, fx1, fb)
    S(cv, fac, vgrad(lighten(STN, 0.1), darken(STN, 0.15), ft, fb), bv=0.008, gl=0.2, sh=0.4)
    courses(cv, fac, ft + 0.045, fb, 0.048, '#5a4c3a', a=0.5, w=mw(0.006, 0.002), x0=fx0, x1=fx1)
    tex(cv, fac, 0.15, 60)
    # the doorway, lintel and relieving triangle
    door = poly([(0.395, fb), (0.425, 0.50), (0.575, 0.50), (0.605, fb)])
    cv.over('#1a1612', door)
    inside = []
    for k in range(7):                                                    # the dome's courses glimpsed inside
        y = fb - 0.06 - k * 0.055
        inside.append(arc(0.50, y + 0.18, 0.22 - k * 0.02, 0.18, 200, 340, mw(0.006, 0.002)))
    cv.over('#5a4c3c', union(*inside) * door * 0.6)
    cv.add('#fff0c8', blur(poly([(0.44, fb), (0.56, fb), (0.53, 0.70), (0.47, 0.70)]), 0.03) * door * 0.12)
    S(cv, rect(0.37, 0.42, 0.63, 0.50), vgrad('#c8baa0', '#8a7c64', 0.42, 0.50), bv=0.008, gl=0.3, sh=0.4)
    tri = poly([(0.405, 0.42), (0.50, 0.24), (0.595, 0.42)])
    cv.over('#1e1a16', tri)
    S(cv, sub(poly([(0.385, 0.425), (0.50, 0.21), (0.615, 0.425)]), tri), STN, bv=0.004, gl=0.2, sh=0.0, ol=0.4)
    # grass along the wall tops
    for (pa, pb) in (((fx0, ft + 0.02), (far, ft + 0.30 if ICON else 0.62)), ((fx1, ft + 0.02), (1 - far, ft + 0.30 if ICON else 0.62))):
        S(cv, line([pa, pb], mw(0.02, 0.008)), '#6a8a3a', bv=0.004, gl=0.2, sh=0.2)
    S(cv, rect(fx0 - 0.01, ft - 0.012, fx1 + 0.01, ft + 0.005), '#6a8a3a', bv=0.004, gl=0.2, sh=0.2)
    tufts(cv, rng, far, 1 - far, 0.95, 1.03, 10, 0.03, '#7a8a4a')


@building(ERA, 'country', tod='dusk', ground='#b8a070')
def hz_megaron(cv):
    W = '#d8c4a0'
    side = poly([(0.54, 0.40), (0.94, 0.47), (0.94, 0.80), (0.54, 0.86)])
    S(cv, side, vgrad('#b8a07a', '#7a6448', 0.40, 0.86), bv=0.008, gl=0.1, sh=0.4)
    cv.over('#6a543a', lines([((0.54, y), (0.94, y + 0.07 - (y - 0.40) * 0.14)) for y in np.arange(0.46, 0.86, 0.06)], mw(0.006, 0.002)) * side * 0.35)
    S(cv, poly([(0.08, 0.36), (0.56, 0.36), (0.96, 0.44), (0.96, 0.47), (0.54, 0.40), (0.08, 0.40)]), '#8a5a3a', bv=0.006, gl=0.2, sh=0.3)   # flat roof edge
    # the smoke hole's raised lantern over the hearth, smoke rising
    S(cv, poly([(0.62, 0.41), (0.62, 0.33), (0.72, 0.345), (0.72, 0.425)]), '#a88a64', bv=0.005, gl=0.2, sh=0.3)
    smoke(cv, 0.68, 0.27, 0.07, n=4, col='#c8c0b8', a=0.55)
    # the porch: antae, two red columns, the hall door with the hearth glowing inside
    S(cv, rect(0.08, 0.40, 0.54, 0.86), vgrad('#5a3e2a', '#2a1a10', 0.40, 0.86), bv=0.0, gl=0.0, sh=0.0, ol=0.4)
    D(cv, rect(0.22, 0.50, 0.40, 0.86), '#140a06', depth=-1)
    cv.glow(ell(0.31, 0.80, 0.08, 0.04), '#ff8a2a', 0.06, 0.9)
    S(cv, ell(0.31, 0.83, 0.08, 0.025), '#e8e0d0', bv=0.004, gl=0.3, sh=0, ol=0.4)
    S(cv, ell(0.31, 0.83, 0.06, 0.017), '#ff9a3a', bv=0.003, gl=0.6, sh=0, ol=0.3)
    for k in (-1, 0, 1):
        S(cv, poly([(0.31 + k * 0.025 - 0.012, 0.83), (0.31 + k * 0.02, 0.76 - 0.02 * (k == 0)), (0.31 + k * 0.025 + 0.012, 0.83)]), '#ffc050', bv=0.003, gl=0.6, sh=0, ol=0.2)
    for x in (0.08, 0.50):
        S(cv, rect(x, 0.40, x + 0.05, 0.86), vgrad(lighten(W, 0.08), darken(W, 0.15), 0.40, 0.86), bv=0.008, gl=0.25, sh=0.3)
    for x in (0.215, 0.405):
        column_minoan(cv, x, 0.86, 0.42, 0.06)
    S(cv, rect(0.06, 0.86, 0.98, 0.89), '#c8b490', bv=0.004, gl=0.2, sh=0.3)


# ===================================================================================== Central Heating
@building(ERA, 'country', tod='day', ground='#8a7a5a')
def hz_ondol(cv):
    earth = band(0.56, 1.03)
    cv.over(vgrad('#8a6a48', '#4a3422', 0.56, 1.0), earth)
    tex(cv, earth, 0.2, 30)
    # the house in section: clay walls, a thatched roof
    for (a, b) in ((0.20, 0.25), (0.83, 0.88)):
        S(cv, rect(a, 0.30, b, 0.56), vgrad('#c8a878', '#9a7a54', 0.30, 0.56), bv=0.006, gl=0.15, sh=0.3)
    D(cv, rect(0.25, 0.30, 0.83, 0.54), '#efe4c8')
    roof = poly([(0.10, 0.33), (0.54, 0.08), (0.98, 0.33), (0.94, 0.35), (0.54, 0.13), (0.14, 0.35)])
    S(cv, union(roof, poly([(0.12, 0.34), (0.54, 0.10), (0.96, 0.34)])), vgrad('#d8b468', '#8a6a34', 0.08, 0.36), bv=0.02, gl=0.2, sh=0.35)
    cv.over('#7a5a2a', lines([((0.54, 0.10), (0.12 + 0.84 * t, 0.34)) for t in np.linspace(0.04, 0.96, 16)], mw(0.006, 0.002)) * 0.35)
    # the warm floor: oiled paper over stone slabs
    S(cv, rect(0.18, 0.535, 0.90, 0.565), '#e8b850', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(0.18, 0.565, 0.90, 0.60), '#8a8a86', bv=0.004, gl=0.2, sh=0.2)
    cv.over('#4a4a48', lines([((x, 0.565), (x, 0.60)) for x in np.arange(0.26, 0.90, 0.09)], mw(0.007, 0.0025)) * 0.6)
    # the flue under it: fire, heat and smoke running from the kitchen hearth to the chimney
    flue = rect(0.14, 0.60, 0.92, 0.77)
    cv.over('#2a1810', flue)
    cv.add('#ff6a1a', flue * np.clip(1 - (XN - 0.12) / 0.75, 0, 1) ** 1.3 * 0.75)
    for x in np.arange(0.30, 0.90, 0.13):
        S(cv, rrect(x - 0.025, 0.68, x + 0.025, 0.77, 0.012), '#8a8478', bv=0.008, gl=0.25, sh=0.25)
    sm = union(*[curve([(0.16, y), (0.36, y - 0.015), (0.56, y + 0.012), (0.76, y - 0.012), (0.93, y)], mw(0.012, 0.004)) for y in (0.625, 0.65)])
    cv.over('#d8d0c8', sm * flue * 0.7)
    S(cv, rect(0.12, 0.77, 0.94, 0.80), '#6a6458', bv=0.004, sh=0.2)
    # the kitchen hearth on the left, a bronze pot set into it
    D(cv, rect(-0.02, 0.58, 0.15, 0.90), '#2a1208', depth=-1)
    cv.glow(ell(0.07, 0.78, 0.07, 0.06), '#ff8a2a', 0.06, 1.0)
    for k in (-1, 0, 1):
        S(cv, poly([(0.07 + k * 0.035 - 0.018, 0.86), (0.07 + k * 0.03, 0.72 - 0.04 * (k == 0)), (0.07 + k * 0.035 + 0.018, 0.86)]), '#ffb040', bv=0.003, gl=0.6, sh=0, ol=0.2)
    S(cv, rect(-0.02, 0.55, 0.17, 0.59), '#a89a84', bv=0.004, sh=0.2)
    S(cv, union(ell(0.08, 0.53, 0.075, 0.05) * band(0.51, 9), rect(0.005, 0.50, 0.155, 0.53)), vgrad('#d89a5a', '#6a3a1a', 0.49, 0.58), bv=0.01, gl=0.6, sh=0.3)
    smoke(cv, 0.08, 0.42, 0.04, n=3, col='#f0ece4', a=0.45)
    # the chimney outside the far wall
    S(cv, rect(0.90, 0.22, 0.98, 0.80), hgrad('#b0a08a', '#6a5e4e', 0.90, 0.98), bv=0.008, gl=0.2, sh=0.35)
    smoke(cv, 0.94, 0.15, 0.07, n=4, col='#d8d4cc', a=0.65)
    # a figure seated on the warm floor
    figure(cv, 0.52, 0.535, 0.22, d=-1, pose=SIT, coat='#f2ece0', legs='#f2ece0', skin=SKINS[1], hat='bun')
    cv.add('#ffcf8a', blur(rect(0.25, 0.42, 0.83, 0.54), 0.03) * 0.15)


# ===================================================================================== Hydraulic Mining
@building(ERA, 'mountain', tod='day')
def hz_hushing_tank(cv):
    hill = poly([(XL, 1.03), (XL, 0.80), (0.30, 0.60), (0.60, 0.40), (0.90, 0.24), (XR, 0.20), (XR, 1.03)])
    S(cv, hill, vgrad('#7a9a4a', '#4a6a2a', 0.2, 1.0), bv=0.02, gl=0.1, sh=0.3)
    tex(cv, hill, 0.2, 40)
    # the tank on the hilltop: an earthen bank round a pool
    S(cv, ell(0.86, 0.30, 0.22, 0.08), '#8a6a44', bv=0.02, gl=0.2, sh=0.3)
    S(cv, ell(0.86, 0.29, 0.18, 0.055), vgrad('#7ab0d0', '#2a6a90', 0.24, 0.34), bv=0.006, gl=0.6, sh=0, ol=0.4)
    # the gully torn down the slope
    path = [(0.70, 0.36), (0.58, 0.48), (0.50, 0.60), (0.36, 0.72), (0.24, 0.86), (0.14, 1.03)]
    gully = union(*[line([path[i], path[i + 1]], 0.06 + 0.035 * i) for i in range(len(path) - 1)])
    S(cv, gully, vgrad('#b0603a', '#7a3a22', 0.3, 1.0), bv=0.02, gl=0.1, sh=0.0, ol=0.5, depth=-1)
    tex(cv, gully, 0.25, 50)
    flow = union(*[line([path[i], path[i + 1]], 0.03 + 0.022 * i) for i in range(len(path) - 1)])
    rapids(cv, flow, '#a8d0e8', '#5a8aa8', 0.3, 1.0, foam_a=0.95, scale=16, thr=0.45)
    rocks(cv, [(0.40, 0.70, 0.022), (0.27, 0.86, 0.028), (0.52, 0.56, 0.018), (0.18, 0.97, 0.03)], col='#8a7a6a')
    # the sluice gate, lifted open
    for x in (0.66, 0.76):
        S(cv, rect(x - 0.012, 0.22, x + 0.012, 0.40), '#6a4428', bv=0.004, sh=0.35)
    S(cv, rect(0.645, 0.20, 0.775, 0.235), '#7a5030', bv=0.005, sh=0.3)
    S(cv, rect(0.675, 0.24, 0.745, 0.32), vgrad('#a8784a', '#6a4428', 0.24, 0.32), bv=0.005, gl=0.3, sh=0.3)
    cv.over('#4a2e18', lines([((0.675, y), (0.745, y)) for y in (0.265, 0.29)], mw(0.006, 0.002)) * 0.7)
    foam_m = blur(ell(0.71, 0.37, 0.05, 0.03), 0.01)
    cv.over('#ffffff', foam_m * 0.8)
    figure(cv, 0.86, 0.40, 0.16, d=-1, pose='hold', coat='#8a6a4a', legs='#5a4030', skin=SKINS[2], hat='hair', weapon_='staff')


# ===================================================================================== Karma
def _upanishad_court(cv):
    """The splash: Janaka's court in a grove - the sages on mats, Yajnavalkya with his hand raised answering Gargi,
    the sacred fire between them, the king under his canopy, cows with gold on their horns waiting as the prize."""
    rng = cv.rng
    sky_band(cv, '#e8a850', '#f8e0a8', 0.0, 0.62)
    for (x, h, w) in ((-0.20, 0.62, 0.36), (0.02, 0.56, 0.30), (0.98, 0.58, 0.32), (1.20, 0.64, 0.36), (0.50, 0.50, 0.30)):
        tree_spread(cv, x, 0.64, h, w, col='#3a6a2a', trunk='#4a3422')
    ground = band(0.62, 1.03)
    cv.over(vgrad('#b8a060', '#8a7040', 0.62, 1.0), ground)
    tufts(cv, rng, XL, XR, 0.66, 1.0, 30, 0.025, '#6a7a3a')
    # the king under a canopy
    for x in (0.70, 0.90):
        S(cv, rect(x - 0.008, 0.38, x + 0.008, 0.66), '#8a5a2a', bv=0.003, sh=0.25)
    S(cv, poly([(0.66, 0.38), (0.80, 0.32), (0.94, 0.38), (0.92, 0.41), (0.68, 0.41)]), '#f0e6d0', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.68, 0.40, 0.92, 0.415), '#c8382a')
    S(cv, rect(0.72, 0.58, 0.88, 0.66), '#a8743a', bv=0.006, gl=0.4, sh=0.3)
    figure(cv, 0.80, 0.58, 0.16, d=-1, pose=SIT, coat='#e8b040', legs='#e8b040', skin=SKINS[2], hat='turban', hatc='#f4e8c0')
    # the cows with gold on their horns
    for (x, b, d) in ((1.08, 0.80, -1), (1.18, 0.84, -1)):
        cattle(cv, x, b, 0.16, d=d, col='#e8e0d0', horns=GOLD)
    # the sages on mats in a ring
    for (x, b, s, d, c) in ((-0.16, 0.90, 0.17, 1, '#f2ece0'), (-0.04, 0.95, 0.18, 1, '#e8a040'), (0.10, 0.80, 0.14, 1, '#f2ece0'),
                            (0.62, 0.80, 0.14, -1, '#e8a040'), (0.88, 0.92, 0.17, -1, '#f2ece0'), (1.00, 0.97, 0.18, -1, '#e8b860')):
        S(cv, ell(x, b, s * 0.35, s * 0.06), '#c8a060', bv=0.004, gl=0.2, sh=0.2)
        figure(cv, x, b, s, d=d, pose=SIT, coat=c, legs=c, skin=SKINS[2 + int(x * 10) % 3], hat='bun', hatc='#2a2018')
    # the fire altar between the old teacher and the woman philosopher
    S(cv, rect(0.43, 0.82, 0.57, 0.88), '#a8603a', bv=0.006, gl=0.2, sh=0.35)
    courses(cv, rect(0.43, 0.82, 0.57, 0.88), 0.84, 0.88, 0.02, '#5a2a1a', a=0.5, w=0.002, x0=0.43, x1=0.57)
    cv.glow(ell(0.50, 0.78, 0.06, 0.05), '#ffa040', 0.06, 0.9)
    for k in (-1, 0, 1):
        S(cv, poly([(0.50 + k * 0.03 - 0.016, 0.82), (0.50 + k * 0.022, 0.74 - 0.03 * (k == 0)), (0.50 + k * 0.03 + 0.016, 0.82)]), '#ffc048', bv=0.004, gl=0.7, sh=0, ol=0.2)
    smoke(cv, 0.51, 0.66, 0.05, n=4, col='#e8e0d4', a=0.4)
    S(cv, ell(0.30, 0.95, 0.07, 0.014), '#c8a060', bv=0.004, gl=0.2, sh=0.2)
    figure(cv, 0.30, 0.95, 0.25, d=1, pose=TEACH, coat='#f4f0e6', legs='#f4f0e6', skin=SKINS[3], hat='bun', hatc='#d8d4cc')
    figure(cv, 0.70, 0.97, 0.27, d=-1, pose='point', coat='#c8503a', robe='#c8503a', skin=SKINS[3], hat='long', hatc='#1a1410')
    cv.add('#ffd890', blur(ell(0.5, 0.8, 0.4, 0.2), 0.08) * 0.12)


def _palm_leaf_book(cv, x0, x1, y, h, ang=-4):
    """Palm leaves bound between two wooden boards, a cord through two holes."""
    cx, cy = (x0 + x1) / 2, y
    Rm = (lambda m: rot(m, ang, cx, cy))
    S(cv, Rm(rrect(x0, y + h * 0.25, x1, y + h * 0.5, h * 0.08)), '#6a2a18', bv=0.01, gl=0.35, sh=0.45)
    leaves = Rm(rrect(x0 + 0.01, y - h * 0.25, x1 - 0.01, y + h * 0.27, h * 0.1))
    S(cv, leaves, vgrad('#f0dca0', '#c8a868', y - h * 0.25, y + h * 0.27), bv=0.006, gl=0.2, sh=0.2)
    cv.over('#9a7a44', Rm(lines([((x0 + 0.01, y + t * h), (x1 - 0.01, y + t * h)) for t in np.linspace(-0.18, 0.22, 6)], mw(0.005, 0.0018))) * leaves * 0.6)
    top = Rm(rrect(x0, y - h * 0.5, x1, y - h * 0.25, h * 0.08))
    S(cv, top, vgrad('#8a3a1e', '#5a2212', y - h * 0.5, y - h * 0.25), bv=0.01, gl=0.4, sh=0.3)
    cv.over(GOLD, Rm(union(ring(cx, y - h * 0.375, (x1 - x0) * 0.44, h * 0.09, mw(0.008, 0.003)))) * 0.8)
    cv.over('#e8c048', Rm(ells([(cx + k * (x1 - x0) * 0.16, y - h * 0.375, h * 0.06, h * 0.06) for k in (-1, 0, 1)])) * 0.9)
    for k in (-1, 1):
        hx = cx + k * (x1 - x0) * 0.28
        S(cv, Rm(rect(hx - 0.007, y - h * 0.55, hx + 0.007, y + h * 0.55)), '#b02a1a', bv=0.003, gl=0.4, sh=0.2)


@wonder(ERA, 'forest', tod='dusk', horizon=0.62, people='none', clouds=0.1, splash=None)
def hz_brihadaranyaka_upanishad(cv):
    if not ICON:
        _upanishad_court(cv)
        return
    cv.over(vgrad('#6a3418', '#2a140a', 0.0, 1.0), band(-1, 2))
    lightpool(cv, 0.80, 0.36, 0.55, '#ffc060', 0.45)
    cloth = band(0.62, 1.03)
    cv.over(vgrad('#e8962a', '#a85a14', 0.62, 1.0), cloth)
    cv.over('#8a4a10', lines([((x, 0.62), (x - 0.12, 1.02)) for x in np.arange(0.0, 1.2, 0.12)], mw(0.008, 0.003)) * cloth * 0.35)
    D(cv, band(0.62, 0.64), '#c8302a')
    _palm_leaf_book(cv, 0.08, 0.72, 0.64, 0.17, ang=-4)
    # a loose leaf in front, lines of script
    lf = rot(rrect(0.16, 0.82, 0.70, 0.87, 0.012), -4, 0.43, 0.845)
    S(cv, lf, '#f2e0a8', bv=0.006, gl=0.2, sh=0.35)
    cv.over('#5a3a1a', rot(lines([((x, 0.835), (x + 0.03, 0.835)) for x in np.arange(0.19, 0.66, 0.045)] + [((x, 0.856), (x + 0.025, 0.856)) for x in np.arange(0.21, 0.66, 0.04)], mw(0.006, 0.002)), -4, 0.43, 0.845) * lf * 0.7)
    # the oil lamp on its stand
    S(cv, rect(0.835, 0.40, 0.865, 0.72), hgrad('#f0c060', '#8a5a1a', 0.835, 0.865), bv=0.006, gl=0.6, sh=0.35)
    S(cv, ell(0.85, 0.72, 0.07, 0.02), '#c8902a', bv=0.006, gl=0.6, sh=0.35)
    S(cv, union(ell(0.85, 0.38, 0.075, 0.035) * band(0.375, 9), poly([(0.90, 0.37), (0.95, 0.355), (0.92, 0.385)])), vgrad('#e0b050', '#8a5a1a', 0.36, 0.42), bv=0.008, gl=0.7, sh=0.3)
    cv.glow(ell(0.935, 0.32, 0.02, 0.03), '#ffcf60', 0.07, 1.0)
    S(cv, union(ell(0.935, 0.33, 0.016, 0.022), poly([(0.922, 0.33), (0.935, 0.27), (0.948, 0.33)])), '#fff0a0', bv=0.004, gl=0.8, sh=0, ol=0.2)


@building(ERA, 'forest', tod='dawn', ground='#6a8a3a')
def hz_forest_hermitage(cv):
    for (x, h, w) in ((0.02, 0.70, 0.36), (0.98, 0.74, 0.40)):
        spread_tree(cv, x, 0.80, h, w, col='#2f5a2a', trunk='#4a3422')
    K.rays(cv, 0.80, 0.10, '#fff0c0', n=10, strength=0.16)
    clear = ell(0.52, 0.90, 0.56, 0.14)
    cv.over('#a8a060', clear * 0.8)
    # the round hut of wattle under a cone of leaf thatch
    S(cv, rect(0.48, 0.60, 0.80, 0.82), vgrad('#b8925a', '#7a5a34', 0.60, 0.82), bv=0.01, gl=0.15, sh=0.35)
    cv.over('#5a3e22', lines([((x, 0.60), (x, 0.82)) for x in np.arange(0.50, 0.80, 0.03)], mw(0.006, 0.002)) * 0.5)
    D(cv, rect(0.58, 0.67, 0.66, 0.82), '#2a1a10', depth=-1)
    cone = poly([(0.42, 0.63), (0.64, 0.30), (0.86, 0.63)])
    S(cv, cone, vgrad('#c8a860', '#7a6a34', 0.30, 0.63), bv=0.02, gl=0.2, sh=0.4)
    cv.over('#6a5a2a', lines([((0.64, 0.30), (0.42 + 0.44 * t, 0.63)) for t in np.linspace(0.05, 0.95, 12)], mw(0.006, 0.002)) * cone * 0.45)
    # the fire altar and the seated sage
    S(cv, rect(0.30, 0.82, 0.42, 0.88), '#a8603a', bv=0.006, gl=0.2, sh=0.35)
    cv.glow(ell(0.36, 0.78, 0.05, 0.04), '#ffa040', 0.05, 0.9)
    for k in (-1, 0, 1):
        S(cv, poly([(0.36 + k * 0.025 - 0.014, 0.82), (0.36 + k * 0.02, 0.75 - 0.03 * (k == 0)), (0.36 + k * 0.025 + 0.014, 0.82)]), '#ffc048', bv=0.003, gl=0.7, sh=0, ol=0.2)
    smoke(cv, 0.37, 0.66, 0.05, n=4, col='#e8e4dc', a=0.45, drift=(0.01, -0.07))
    figure(cv, 0.18, 0.92, 0.30, d=1, pose=SIT, coat='#e89a3a', legs='#e89a3a', skin=SKINS[3], hat='bun', hatc='#2a2018')


# ===================================================================================== Cloud Patterns
@building(ERA, 'harbour', tod='storm', horizon=0.60, water='#2a5a7a', clouds=0.2)
def hz_weather_lookout(cv):
    rng = cv.rng
    cv.over('#a8b0bc', blur(lines([((x, 0.30), (x - 0.06, 0.60)) for x in np.arange(0.0, 0.40, 0.03)], 0.004), 0.004) * 0.35)
    heaped_clouds(cv, -0.05, 1.05, 0.40, 0.22, rng, top='#d8dce4', bot='#3a4250')
    cv.add('#fff4d8', blur(ell(0.86, 0.10, 0.12, 0.06), 0.04) * 0.4)
    cv.add('#ffffff', lines([((x, y), (x + 0.04, y)) for x, y in zip(rng.random(10) * 1.0, 0.64 + rng.random(10) * 0.18)], mw(0.008, 0.003)) * 0.5)
    # the harbour wall and the round stone lookout on it
    S(cv, rect(0.36, 0.72, 1.03, 0.86), vgrad('#a89c88', '#6a6050', 0.72, 0.86), bv=0.008, gl=0.2, sh=0.4)
    courses(cv, rect(0.36, 0.72, 1.03, 0.86), 0.76, 0.86, 0.04, '#4a4234', a=0.5, w=mw(0.006, 0.002), x0=0.36, x1=1.03)
    tw = rect(0.62, 0.32, 0.86, 0.76)
    S(cv, tw, hgrad('#c8bca4', '#6a6050', 0.62, 0.86), bv=0.014, gl=0.25, sh=0.45)
    fitted_blocks(cv, tw, 0.62, 0.32, 0.86, 0.76, 0.05, hgrad('#c8bca4', '#6a6050', 0.62, 0.86), grout='#3a342c', gl=0.2)
    S(cv, rect(0.60, 0.28, 0.88, 0.33), '#b8ac94', bv=0.006, gl=0.3, sh=0.35)
    for x in (0.62, 0.70, 0.78, 0.86):
        S(cv, rect(x - 0.02, 0.24, x + 0.02, 0.29), '#b8ac94', bv=0.005, gl=0.3, sh=0.2)
    D(cv, rect(0.72, 0.62, 0.77, 0.76), '#2a2420', depth=-1)
    figure(cv, 0.68, 0.29, 0.12, d=-1, pose='point', coat='#7a4a2a', legs='#4a3020', skin=SKINS[2], hat='hood', hatc='#5a4a3a')
    thin(cv, line([(0.84, 0.29), (0.84, 0.10)], mw(0.012, 0.005)), '#6a4a2a', sh=0.3)
    S(cv, poly([(0.84, 0.10), (0.98, 0.115), (0.93, 0.13), (0.99, 0.145), (0.84, 0.15)]), '#c8382a', bv=0.004, gl=0.3, sh=0.2)
    # boats drawn up on the shingle below
    S(cv, poly([(XL, 0.88), (0.40, 0.86), (0.40, 1.03), (XL, 1.03)]), vgrad('#b8ac90', '#8a7c64', 0.86, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    for (x, b, s, c) in ((0.10, 0.95, 0.22, '#7a4a2a'), (0.30, 0.99, 0.20, '#5a6a7a')):
        S(cv, poly([(x - s / 2, b - s * 0.22), (x + s / 2, b - s * 0.26), (x + s * 0.36, b), (x - s * 0.38, b)]), vgrad(lighten(c, 0.15), darken(c, 0.25), b - s * 0.26, b), bv=0.008, gl=0.4, sh=0.4)
        S(cv, line([(x - s / 2, b - s * 0.22), (x + s / 2, b - s * 0.26)], mw(0.012, 0.004)), '#d8c8a0', bv=0.003, gl=0.4, sh=0)


# ===================================================================================== Linguistics
def _shelves(cv, x0, x1, ys, tw, th, rng, upr=None):
    for y in ys:
        S(cv, rect(x0, y, x1, y + 0.025), '#7a4a26', bv=0.006, gl=0.3, sh=0.4)
        x = x0 + 0.01
        while x < x1 - tw:
            ang = 0 if rng.random() < 0.45 else (rng.random() - 0.5) * 36
            h = th * (0.8 + 0.3 * rng.random())
            w = tw * (0.75 + 0.35 * rng.random())
            col = mix('#c8a070', '#9a6a40', rng.random())
            tablet(cv, x + w / 2 + abs(ang) * 0.0012, y - h / 2 + 0.002, w, h, col=col, ang=ang, rows=4, sh=0.3)
            x += w * (1.05 if ang == 0 else 1.25)
    for x in (upr or ()):
        S(cv, rect(x - 0.012, ys[0] - 0.22, x + 0.012, ys[-1] + 0.10), '#6a3e20', bv=0.005, gl=0.3, sh=0.35)


def _ebla_splash(cv):
    pass


@wonder(ERA, 'interior', people='none', horizon=0.90, splash=_ebla_splash)
def hz_royal_archives_of_ebla(cv):
    rng = cv.rng
    cv.over(vgrad('#b08058', '#6a4a30', 0.0, 0.9), band(-1, 0.9))
    courses(cv, band(-1, 0.9), 0.04, 0.9, 0.06, '#5a3a22', a=0.25, w=mw(0.006, 0.002), x0=XL, x1=XR)
    if ICON:
        lightpool(cv, 0.62, 0.40, 0.6, '#ffc880', 0.3)
        _shelves(cv, 0.05, 0.95, (0.44, 0.66, 0.88), 0.085, 0.17, rng, upr=(0.06, 0.50, 0.94))
        return
    lightpool(cv, 0.40, 0.50, 0.8, '#ffc880', 0.3)
    _shelves(cv, -0.24, 0.92, (0.36, 0.56, 0.76), 0.06, 0.12, rng, upr=(-0.23, 0.30, 0.91))
    # the door to the audience hall, bright beyond
    D(cv, rect(0.96, 0.14, 1.22, 0.90), '#f4e0b0', depth=-1)
    cv.over(vgrad('#f8ecc8', '#e0c890', 0.14, 0.9), rect(0.98, 0.16, 1.20, 0.90))
    for x in (1.03, 1.15):
        S(cv, rect(x - 0.02, 0.24, x + 0.02, 0.90), '#a8744a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.95, 0.12, 1.23, 0.16), '#6a3e20', bv=0.006, sh=0.3)
    floor = band(0.88, 1.03)
    cv.over(vgrad('#8a6a4a', '#5a4430', 0.88, 1.0), floor)
    # scribes copying at a bench, an official checking a tablet by lamplight
    S(cv, rect(-0.20, 0.90, 0.56, 0.93), '#7a4a26', bv=0.005, sh=0.3)
    for (x, c) in ((-0.12, '#e8dcc0'), (0.08, '#c8a878'), (0.28, '#e8dcc0'), (0.46, '#a8b0a0')):
        P = figure(cv, x, 1.00, 0.24, d=1, pose='sit', coat=c, robe=c, skin=SKINS[2 + int(x * 10) % 2], hat='hair')
        hx, hy = P['a1'][1]
        tablet(cv, hx + 0.02, hy - 0.02, 0.05, 0.065, col='#c8a070', ang=-20, rows=3)
    P = figure(cv, 0.74, 0.99, 0.32, d=-1, pose='offer', coat='#5a3a6a', robe='#5a3a6a', skin=SKINS[2], hat='hair')
    hx, hy = P['a1'][1]
    tablet(cv, hx - 0.01, hy - 0.04, 0.06, 0.08, col='#c8a070', ang=10, rows=3)
    hx2, hy2 = P['a2'][1]
    S(cv, ell(hx2 - 0.03, hy2 - 0.01, 0.03, 0.012), '#c8844a', bv=0.004, gl=0.5, sh=0.2)
    glowdot(cv, hx2 - 0.06, hy2 - 0.025, 0.012, '#ffd070', 0.9)


@building(ERA, 'country', tod='day', ground='#8aa050')
def hz_grammarians_school(cv):
    spread_tree(cv, 0.42, 0.80, 0.82, 1.0, col='#3a6a2a', trunk='#5a4028')
    S(cv, ell(0.27, 0.84, 0.16, 0.035), '#a89a7a', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.11, 0.80, 0.43, 0.84), '#b8aa88', bv=0.006, gl=0.2, sh=0.3)
    figure(cv, 0.26, 0.80, 0.40, d=1, pose=TEACH, coat='#f4f0e6', legs='#f4f0e6', skin=SKINS[3], hat='bun', hatc='#2a2018')
    for (x, b, c) in ((0.58, 0.94, '#e8a040'), (0.73, 0.90, '#f4f0e6'), (0.88, 0.95, '#e8b860')):
        figure(cv, x, b, 0.26, d=-1, pose=SIT_HOLD, coat=c, legs=c, skin=SKINS[2 + int(x * 10) % 3], hat='bun', hatc='#1e1410')


@building(ERA, 'interior')
def hz_orphic_initiation_hall(cv):
    cv.over(vgrad('#2a2850', '#100e22', 0.0, 0.80), band(-1, 0.80))
    cv.over(vgrad('#3a3450', '#1a1828', 0.80, 1.0), band(0.80, 1.03))
    lightpool(cv, 0.90, 0.30, 0.6, '#ffa860', 0.4)
    S(cv, rect(0.04, 0.04, 0.14, 0.82), hgrad('#9a96a8', '#4a465a', 0.04, 0.14), bv=0.012, gl=0.3, sh=0.4)
    cv.over('#3a364a', lines([((x, 0.06), (x, 0.80)) for x in (0.07, 0.09, 0.11)], mw(0.006, 0.002)) * 0.6)
    # the altar
    S(cv, rect(0.20, 0.58, 0.80, 0.94), vgrad('#e8e4ec', '#8a88a0', 0.58, 0.94), bv=0.012, gl=0.3, sh=0.45)
    S(cv, rect(0.16, 0.53, 0.84, 0.59), vgrad('#f4f2f8', '#a8a6b8', 0.53, 0.59), bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.17, 0.90, 0.83, 0.95), '#b8b6c8', bv=0.006, gl=0.3, sh=0.3)
    # lyre and kantharos on top, ivy laid across both
    lyre_chelys(cv, 0.38, 0.54, 0.46)
    kx, kb = 0.66, 0.54
    S(cv, union(ell(kx, kb - 0.10, 0.08, 0.05) * band(kb - 0.12, 9), rect(kx - 0.08, kb - 0.14, kx + 0.08, kb - 0.10), rect(kx - 0.012, kb - 0.06, kx + 0.012, kb - 0.02), ell(kx, kb - 0.015, 0.045, 0.015)),
      vgrad('#3a3030', '#120e0e', kb - 0.15, kb), bv=0.01, gl=0.7, sh=0.35)
    for k in (-1, 1):
        S(cv, curve([(kx + k * 0.075, kb - 0.12), (kx + k * 0.11, kb - 0.19), (kx + k * 0.07, kb - 0.21)], mw(0.014, 0.005)), '#1e1818', bv=0.004, gl=0.6, sh=0.2)
    S(cv, ell(kx, kb - 0.14, 0.075, 0.016), '#6a1a3a', bv=0.003, gl=0.8, sh=0, ol=0.4)
    D(cv, rect(kx - 0.07, kb - 0.11, kx + 0.07, kb - 0.095), '#c8602a')
    ivy_ring(cv, 0.52, 0.56, 0.30, 0.05, 0.05)


@building(ERA, 'town', tod='day', ground='#d0b888')
def hz_pythagorean_meeting_house(cv):
    S(cv, rect(XL, 0.30, XR, 0.54), vgrad('#f4efe4', '#c8c0b0', 0.30, 0.54), bv=0.006, gl=0.15, sh=0.3)
    S(cv, poly([(0.36, 0.30), (0.62, 0.20), (0.88, 0.30)]), '#b0533a', bv=0.006, gl=0.2, sh=0.3)
    D(cv, rect(0.40, 0.30, 0.84, 0.54), '#5a4a3e', depth=-1)
    for x in (0.40, 0.51, 0.62, 0.73, 0.84):
        S(cv, rect(x - 0.016, 0.30, x + 0.016, 0.54), hgrad('#fbf8f0', '#c8c2b4', x - 0.016, x + 0.016), bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.36, 0.29, 0.88, 0.32), '#efe8d8', bv=0.004, gl=0.3, sh=0.3)
    D(cv, rect(0.04, 0.36, 0.17, 0.54), '#2a2018', depth=-1)             # the gate
    sand = band(0.54, 1.03)
    cv.over(vgrad('#e8d0a0', '#c8a870', 0.54, 1.0), sand)
    tex(cv, sand, 0.12, 60)
    dog(cv, 0.11, 0.60, 0.09, d=1, col='#b8864a')
    # the figure drawn in the sand: a right triangle with a square on each side
    cx, cy, k = 0.54, 0.78, 0.5
    P = lambda pts: [(cx + x, cy + y * k) for (x, y) in pts]
    tri = P([(-0.10, 0.10), (0.10, 0.10), (-0.10, -0.08)])
    sq_a = P([(-0.10, 0.10), (0.10, 0.10), (0.10, 0.30), (-0.10, 0.30)])
    sq_b = P([(-0.10, 0.10), (-0.10, -0.08), (-0.28, -0.08), (-0.28, 0.10)])
    vx, vy = 0.20, 0.18
    sq_c = P([(0.10, 0.10), (-0.10, -0.08), (-0.10 + vy, -0.08 - vx), (0.10 + vy, 0.10 - vx)])
    segs = []
    for pts in (tri, sq_a, sq_b, sq_c):
        segs += [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    cv.over('#5a3e1e', lines(segs, mw(0.013, 0.004)) * 0.85)
    cv.over('#fff4dc', shift(lines(segs, mw(0.006, 0.002)), 0.0, 0.004) * 0.5)
    cv.over('#8a6a3a', ring(0.84, 0.66, 0.06, 0.025, mw(0.008, 0.003)) * 0.7)
    # the brothers round it
    S(cv, rect(0.08, 0.86, 0.30, 0.89), '#a89a80', bv=0.004, sh=0.3)
    P1 = figure(cv, 0.18, 0.98, 0.34, d=1, pose='sit', coat=LINEN, robe=LINEN, skin=SKINS[2], hat='hair', hatc='#3a3a3a', weapon_='staff', wang=40)
    S(cv, rect(0.74, 0.84, 0.96, 0.87), '#a89a80', bv=0.004, sh=0.3)
    figure(cv, 0.86, 0.96, 0.32, d=-1, pose='sit', coat='#e8dcc0', robe='#e8dcc0', skin=SKINS[1], hat='hair', hatc='#5a4a3a')
    figure(cv, 0.40, 0.66, 0.22, d=1, pose='sit', coat='#f0ece4', robe='#f0ece4', skin=SKINS[3], hat='hair', hatc='#2a2018')


# ===================================================================================== Earthen Dams
def _boulders(cv, rng, x0, x1, y0, y1, n, smin, smax, col=BASALT):
    pts = []
    for _ in range(n):
        y = y0 + (y1 - y0) * rng.random()
        s = smin + (smax - smin) * ((y - y0) / max(1e-6, y1 - y0)) * (0.6 + 0.6 * rng.random())
        pts.append((x0 + (x1 - x0) * rng.random(), y, s))
    pts.sort(key=lambda p: p[1])
    rocks(cv, pts, col=col)


def _dam(cv, x0, x1, y, h, curve_=0.02):
    m = poly([(x0, y + curve_), ((x0 + x1) / 2, y), (x1, y + curve_), (x1, y + curve_ + h), ((x0 + x1) / 2, y + h), (x0, y + curve_ + h)])
    fitted_blocks(cv, m, x0, y - 0.01, x1, y + h + curve_, h * 0.42, vgrad('#6a6a70', '#2a2a2e', y, y + h + curve_), grout='#141416', k=0.25, gl=0.35)
    S(cv, poly([(x0, y + curve_), ((x0 + x1) / 2, y), (x1, y + curve_), (x1, y + curve_ + h * 0.18), ((x0 + x1) / 2, y + h * 0.18), (x0, y + curve_ + h * 0.18)]), '#5a5a60', bv=0.004, gl=0.4, sh=0.0, ol=0.4)
    return m


def _jawa_splash(cv):
    pass


@wonder(ERA, 'desert', tod='day', horizon=0.40, ground='#8a765e', people='none', clouds=0.15, splash=_jawa_splash)
def hz_jawa_dam(cv):
    rng = cv.rng
    sky_band(cv, '#7aa8d0', '#e8e4d8', 0.0, 0.42)
    land = band(0.40, 1.03)
    cv.over(vgrad('#8a7a64', '#5a4a3a', 0.40, 1.0), land)
    tex(cv, land, 0.2, 40)
    if ICON:
        _boulders(cv, rng, -0.05, 1.05, 0.42, 0.50, 26, 0.008, 0.02)
        pool = poly([(0.30, 0.44), (0.70, 0.44), (0.94, 0.58), (0.06, 0.58)])
        S(cv, pool, vgrad('#9ab0b8', '#5a7a88', 0.44, 0.58), bv=0.004, gl=0.6, sh=0.0, ol=0.35)
        water(cv, pool, '#9ab0b8', '#5a7a88', 0.44, 0.58, n=10, a=0.35, w=mw(0.006, 0.002))
        bed = poly([(0.06, 0.70), (0.94, 0.70), (1.05, 1.03), (-0.05, 1.03)])
        S(cv, bed, vgrad('#d8c098', '#a88a64', 0.70, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
        cr = []
        for _ in range(26):
            x, y = 0.05 + 0.9 * rng.random(), 0.74 + 0.26 * rng.random()
            a = rng.random() * math.pi
            L = 0.03 + 0.05 * (y - 0.7)
            cr.append(((x, y), (x + math.cos(a) * L, y + math.sin(a) * L * 0.4)))
        cv.over('#6a5038', lines(cr, mw(0.007, 0.0025)) * bed * 0.7)
        _dam(cv, 0.02, 0.98, 0.56, 0.14)
        _boulders(cv, rng, -0.05, 1.05, 0.80, 1.0, 9, 0.03, 0.06)
        return
    # the splash: the black basalt town on its rise, the wadi below dammed into a chain of pools, flocks coming to water
    S(cv, poly([(XL, 0.62), (XL, 0.36), (-0.10, 0.30), (0.20, 0.30), (0.40, 0.42), (0.46, 0.62)]), vgrad('#7a6a58', '#4a3e30', 0.30, 0.62), bv=0.02, gl=0.1, sh=0.3)
    wallm = poly([(-0.26, 0.36), (-0.10, 0.27), (0.22, 0.27), (0.34, 0.37), (0.34, 0.41), (0.22, 0.31), (-0.10, 0.31), (-0.26, 0.40)])
    rng2 = np.random.default_rng(5)
    for row, yb in enumerate((0.25, 0.275)):
        x = -0.20 + 0.03 * row
        while x < 0.24:
            w = 0.05 + 0.04 * rng2.random()
            h = 0.03 + 0.03 * rng2.random()
            S(cv, rect(x, yb - h, x + w, yb + 0.01), mix('#4a4a50', '#5e5a58', rng2.random()), bv=0.003, gl=0.2, sh=0.25)
            if rng2.random() < 0.5:
                D(cv, rect(x + w * 0.4, yb - h * 0.5, x + w * 0.55, yb + 0.01), '#1a1a1e', depth=-1)
            x += w + 0.004
    S(cv, wallm, '#3a3a40', bv=0.004, gl=0.3, sh=0.3)
    for (x, y) in ((-0.10, 0.29), (0.06, 0.29), (0.22, 0.29)):
        S(cv, union(ell(x, y, 0.035, 0.03) * band(-9, y + 0.001), rect(x - 0.035, y, x + 0.035, y + 0.035)), '#2e2e34', bv=0.006, gl=0.3, sh=0.3)
    wadi = [(XR, 0.44), (0.96, 0.50), (0.70, 0.56), (0.52, 0.66), (0.40, 0.80), (0.30, 1.03)]
    wm = union(*[line([wadi[i], wadi[i + 1]], 0.06 + 0.05 * i) for i in range(len(wadi) - 1)])
    S(cv, wm, vgrad('#c8b08a', '#9a7e5a', 0.44, 1.0), bv=0.01, gl=0.1, sh=0.0, ol=0.4, depth=-1)
    for (a, b, wdt) in ((wadi[1], wadi[2], 0.07), (wadi[3], wadi[4], 0.16)):
        pm = line([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)], wdt * 1.1)
        water(cv, pm * wm, '#7a9aa8', '#4a6a78', a[1] - 0.03, b[1], n=6, a=0.35, w=0.002)
    for (p, w_, h_) in ((wadi[2], 0.16, 0.04), (wadi[4], 0.30, 0.07)):
        _dam(cv, p[0] - w_ / 2, p[0] + w_ / 2, p[1] - h_ * 0.5, h_)
    _boulders(cv, rng, XL, XR, 0.44, 1.0, 60, 0.006, 0.04)
    for (x, b, s, d) in ((0.86, 0.86, 0.06, -1), (0.92, 0.88, 0.06, -1), (0.98, 0.85, 0.055, -1), (1.04, 0.90, 0.065, -1), (0.80, 0.90, 0.06, -1)):
        sheep(cv, x, b - s * 0.5, s * 1.7, d=d, wool='#ece6d8')
    for (x, b) in ((1.10, 0.92), (1.16, 0.88)):
        goat(cv, x, b, 0.08, d=-1, col='#3a302a')
    figure(cv, 1.18, 0.97, 0.20, d=-1, pose='hold', coat='#8a5a3a', robe='#8a5a3a', skin=SKINS[3], hat='hair', weapon_='staff')


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fh', procs=2)
