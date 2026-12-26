"""Round 14 "Cavalcade" - thread NX "the Index" (information science): 3 technology icons (no seal, decision 33), 10
building icons, 2 World Wonders and the capstone (icon + splash from one scene each), of
content/r14/staging/NX/art_NX.tsv. Painter r14-art-f1, 2026-12-06.

No readable text or digits anywhere: pages, cards and screens carry lines and dashes only. Index Medicus: the
Surgeon General's library, Washington, monthly from January 1879; the National Union Catalog, Pre-1956 Imprints:
754 folio volumes, 1968-1981 (en.wikipedia.org summaries fetched 2026-12-06). People are the kit's faceless figures.

    python icons_r14_nx.py [ids] --procs 4                                                         -> out/r14_nx/icon
    $env:PAINT_MODE='splash'; python icons_r14_nx.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nx/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, blobm, tex                                     # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
OAK, OAK_D = '#a8743e', '#5a3818'
NUC_GREEN = '#1e4a32'


# ===================================================================================== helpers
def room(cv, wall_top, wall_bot, fy=0.76, f_top='#5a5a5a', f_bot='#2a2a2a'):
    cv.fill(vgrad(wall_top, wall_bot, 0.0, fy))
    cv.over(vgrad(f_top, f_bot, fy, 1.0), band(fy, 1.02))
    cv.over(darken(f_top, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)


def text_lines(cv, x0, x1, y0, y1, n, col='#5a5048', w=None, a=0.7, ragged=True, rng=None):
    """Lines standing for print: n rows of dashes between x0 and x1 (no letters)."""
    rng = rng if rng is not None else np.random.default_rng(7)
    segs = []
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        x = x0
        while x < x1:
            L = (x1 - x0) * (0.12 + 0.22 * rng.random())
            segs.append(((x, y), (min(x1, x + L), y)))
            x += L + (x1 - x0) * 0.04
        if ragged and i % 4 == 3:
            segs[-1] = (segs[-1][0], ((segs[-1][0][0] + segs[-1][1][0]) / 2, y))
    cv.over(col, lines(segs, w or mw(0.006, 0.0025)) * a)


def spines(cv, x0, x1, top, base, cols, rng, wmin=0.025, wmax=0.045, bands=True, gold='#d8b860', acc=None):
    """A row of book spines, grouped by colour so a whole row (or, with acc, a whole bookcase) costs a few strokes."""
    own = acc is None
    acc = {} if own else acc
    x = x0
    while x < x1 - 0.01:
        w = wmin + (wmax - wmin) * rng.random()
        h = (base - top) * (0.82 + 0.18 * rng.random())
        c = cols[int(rng.random() * len(cols))]
        acc.setdefault(c, []).append((x, base - h, min(x1, x + w), base))
        if bands:
            acc.setdefault('_gold', []).extend([(x + w * 0.15, base - h * 0.85, x + w * 0.85, base - h * 0.80), (x + w * 0.15, base - h * 0.25, x + w * 0.85, base - h * 0.20)])
        x += w + 0.003
    if own:
        paint_spines(cv, acc, gold)


def paint_spines(cv, acc, gold='#d8b860'):
    for c, rs in acc.items():
        if c != '_gold':
            S(cv, rects(rs, soft=0.4), c, bv=0.004, gl=0.4, sh=0.2, ol=0.45)
    if acc.get('_gold'):
        D(cv, rects(acc['_gold'], soft=0.4), gold, bv=0.002, ol=0.2)


def shelves(cv, x0, x1, y0, y1, rows, rng, cols=('#7a2a22', '#2a4a6a', '#5a4a2a', '#2a5a3a', '#8a6a3a', '#3a2a4a'), wood=OAK_D):
    S(cv, rect(x0, y0, x1, y1), wood, bv=0.008, gl=0.2, sh=0.3)
    h = (y1 - y0) / rows
    cv.over('#1a120a', rects([(x0 + 0.01, y0 + r * h + 0.008, x1 - 0.01, y0 + r * h + h - 0.012) for r in range(rows)]))
    acc = {}
    for r in range(rows):
        ys = y0 + r * h
        spines(cv, x0 + 0.012, x1 - 0.012, ys + 0.015, ys + h - 0.012, cols, rng, 0.012 if h < 0.08 else 0.02, 0.022 if h < 0.08 else 0.035, bands=h > 0.08, acc=acc)
    paint_spines(cv, acc)
    S(cv, rects([(x0, y0 + r * h + h - 0.012, x1, y0 + r * h + h) for r in range(rows)]), lighten(wood, 0.15), bv=0.003, sh=0.2)


def drawer_grid(cv, x0, y0, x1, y1, nx, ny, wood, handle='#e0b860', label=True, pulled=None):
    S(cv, rect(x0, y0, x1, y1), wood, bv=0.012, gl=0.3, sh=0.4)
    dw, dh = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            if pulled == (i, j):
                continue
            a, b = x0 + i * dw, y0 + j * dh
            D(cv, rect(a + dw * 0.08, b + dh * 0.08, a + dw * 0.92, b + dh * 0.92), lighten(wood, 0.08), bv=0.004, gl=0.3, ol=0.45)
            if label:
                D(cv, rect(a + dw * 0.32, b + dh * 0.22, a + dw * 0.68, b + dh * 0.42), '#efe6cc', bv=0.002, ol=0.3)
            D(cv, ell(a + dw * 0.5, b + dh * 0.64, dw * 0.12, dh * 0.08), handle, bv=0.003, gl=0.8, ol=0.4)
    return dw, dh


def card_drawer(cv, cx, top, w, depth, wood=OAK, fan=True):
    """An index-card drawer pulled toward us: box sides in perspective, cards standing in it, a front with handle."""
    fy = top + depth
    box = poly([(cx - w * 0.38, top), (cx + w * 0.38, top), (cx + w / 2, fy), (cx - w / 2, fy)])
    S(cv, box, darken(wood, 0.3), bv=0.006, sh=0.35)
    for k in range(9):
        t = k / 8.0
        y = top + depth * t * 0.95
        hw = w * (0.36 + 0.12 * t)
        lift = 0.05 if not (fan and k in (5, 6)) else 0.12
        ang = 0 if not (fan and k in (5, 6)) else (8 if k == 5 else -6)
        card = rot(rect(cx - hw, y - lift - 0.01, cx + hw, y + 0.01), ang, cx, y)
        S(cv, card, '#f4ecd6', bv=0.003, gl=0.2, sh=0.15, ol=0.45)
        if k in (2, 6):
            D(cv, rot(rect(cx - hw * 0.3, y - lift - 0.028, cx + hw * 0.1, y - lift + 0.002), ang, cx, y), '#c8b08a', bv=0.002, ol=0.3)
    front = rect(cx - w / 2, fy, cx + w / 2, fy + w * 0.42)
    S(cv, front, vgrad(lighten(wood, 0.1), darken(wood, 0.15), fy, fy + w * 0.42), bv=0.012, gl=0.4, sh=0.4)
    S(cv, rect(cx - w * 0.14, fy + w * 0.08, cx + w * 0.14, fy + w * 0.18), '#d8b050', bv=0.004, gl=0.8, sh=0.1)
    D(cv, rect(cx - w * 0.11, fy + w * 0.095, cx + w * 0.11, fy + w * 0.165), '#f4ecd6')
    S(cv, arc(cx, fy + w * 0.26, w * 0.09, w * 0.07, 0, 180, mw(0.016, 0.007)), '#e0b860', bv=0.004, gl=0.8, sh=0.2)


def nodes_net(cv, cx, cy, R, rng, n=12, col='#4ae0ff', hub=True, sphere=False):
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i / n + 0.07 * rng.random())
        r = R * (0.45 + 0.55 * rng.random())
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * (1.0 if not sphere else 0.95)))
    segs = []
    for i, p in enumerate(pts):
        segs.append((p, (cx, cy)) if (hub and i % 2 == 0) else (p, pts[(i + 1) % n]))
        segs.append((p, pts[(i + 3) % n]) if i % 3 == 0 else (p, pts[(i + 1) % n]))
    cv.glow(lines(segs, mw(0.006, 0.0025)), col, 0.01, 0.6)
    cv.over(lighten(col, 0.4), lines(segs, mw(0.005, 0.002)) * 0.9)
    for (x, y) in pts:
        r = R * (0.05 + 0.04 * rng.random())
        cv.glow(ell(x, y, r), col, r * 1.5, 0.7)
        S(cv, ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.5, '#ffffff', col), bv=r * 0.3, gl=0.7, sh=0, ol=0.3)
    return pts


def plaque(cv, cx, cy, r):
    """The bibliographic centre's plaque: gold-rimmed navy disc, an open book over a small globe (no letters)."""
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#f4d878', '#9a7020'), bv=r * 0.12, gl=0.7, sh=0.4)
    S(cv, ell(cx, cy, r * 0.84), rgrad(cx - r * 0.2, cy - r * 0.2, r * 1.3, '#2a4a8a', '#101e44'), bv=r * 0.06, gl=0.4, sh=0, ol=0.5)
    gy = cy + r * 0.30
    S(cv, ell(cx, gy, r * 0.30), rgrad(cx - r * 0.1, gy - r * 0.1, r * 0.4, '#ffffff', '#c8d0e0'), bv=r * 0.08, gl=0.6, sh=0.2)
    cv.over('#2a4a8a', union(ring(cx, gy, r * 0.12, r * 0.30, max(mw(0.006, 0.0025), r * 0.025)), line([(cx - r * 0.3, gy), (cx + r * 0.3, gy)], max(mw(0.006, 0.0025), r * 0.025))) * 0.7)
    for k in (-1, 1):
        S(cv, poly([(cx, cy - r * 0.18), (cx + k * r * 0.52, cy - r * 0.32), (cx + k * r * 0.52, cy + r * 0.0), (cx, cy + r * 0.10)]), '#fbf6e8', bv=r * 0.04, gl=0.3, sh=0.25)
        cv.over('#9a8a6a', lines([((cx + k * r * 0.1, cy - r * 0.14 + j * r * 0.07), (cx + k * r * 0.44, cy - r * 0.25 + j * r * 0.07)) for j in range(3)], max(mw(0.006, 0.0025), r * 0.02)) * 0.6)


# ===================================================================================== technologies
@tech('atomic', mark=False)
def hz_tech_decimal_classification(cv):
    card_drawer(cv, 0.50, 0.24, 0.66, 0.40)


@tech('atomic', mark=False)
def hz_tech_information_retrieval(cv):
    S(cv, rect(0.22, 0.08, 0.78, 0.86), vgrad('#c8ccd2', '#7a8088', 0.08, 0.86), bv=0.02, gl=0.4, sh=0.45)
    D(cv, rect(0.26, 0.12, 0.74, 0.50), '#3a3e46', depth=-1)
    for x in (0.37, 0.63):
        S(cv, ell(x, 0.28, 0.105), '#2a2a30', bv=0.015, gl=0.5, sh=0.3)
        S(cv, ell(x, 0.28, 0.095), '#9aa0aa', bv=0.006, gl=0.6, sh=0.0)
        D(cv, ell(x, 0.28, 0.07), '#4a3a30')
        S(cv, ell(x, 0.28, 0.03), '#c8ccd2', bv=0.006, gl=0.7, sh=0)
    cv.over('#2a2a2a', line([(0.37, 0.38), (0.50, 0.44), (0.63, 0.38)], mw(0.006, 0.0025)))
    for k in range(5):
        glowdot(cv, 0.32 + k * 0.05, 0.56, mw(0.01, 0.004), ('#ff5a3a', '#ffd040', '#5aff8a', '#ffd040', '#ff5a3a')[k], 0.7)
    D(cv, rect(0.30, 0.66, 0.70, 0.68), '#1a1a1e', depth=-1)
    paper = poly(bez3((0.32, 0.67), (0.30, 0.80), (0.44, 0.88), (0.36, 0.98)) + bez3((0.70, 0.98), (0.80, 0.88), (0.66, 0.80), (0.68, 0.67)))
    S(cv, paper, '#fbfaf4', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#8ac08a', lines([((0.34, y), (0.66, y)) for y in np.arange(0.71, 0.96, 0.035)], mw(0.012, 0.005)) * paper * 0.35)
    text_lines(cv, 0.37, 0.63, 0.70, 0.95, 6, '#3a3a40', a=0.6)


@tech('information', mark=False)
def hz_tech_linked_data(cv):
    rng = np.random.default_rng(31)
    nodes_net(cv, 0.50, 0.50, 0.36, rng, n=13, col='#3ad8ff')
    cv.glow(ell(0.5, 0.5, 0.07), '#bff4ff', 0.08, 1.0)
    S(cv, ell(0.5, 0.5, 0.07), rgrad(0.48, 0.48, 0.1, '#ffffff', '#4ae0ff'), bv=0.02, gl=0.8, sh=0, ol=0.3)


# ===================================================================================== buildings (Decimal Classification)
@building('atomic', 'interior')
def hz_card_catalogue_hall(cv):
    room(cv, '#e8dcc0', '#c8b48a', 0.90, '#8a5a34', '#4a2e18')
    # ranks of drawer fronts behind
    drawer_grid(cv, 0.02, 0.02, 0.98, 0.66, 6, 5, OAK, pulled=(2, 3))
    dw, dh = 0.96 / 6, 0.64 / 5
    a, b = 0.02 + 2 * dw, 0.02 + 3 * dh
    D(cv, rect(a + dw * 0.08, b + dh * 0.08, a + dw * 0.92, b + dh * 0.92), '#1a120a', depth=-1)
    S(cv, rect(XL, 0.66, XR, 0.70), darken(OAK, 0.25), bv=0.006, gl=0.3, sh=0.4)
    # the one drawer drawn out toward us, seen from above: an orderly row of cards on their rod
    ry, fy = b + dh * 0.55, 0.80
    rl, rr = a + dw * 0.10, a + dw * 0.90
    fl, fr = 0.20, 0.80

    def X(t, u):
        return (rl + (fl - rl) * t) * (1 - u) + (rr + (fr - rr) * t) * u

    def Y(t):
        return ry + (fy - ry) * t
    S(cv, poly([(rl, ry), (rr, ry), (fr, fy), (fl, fy)]), '#3a2410', bv=0.006, sh=0.4)
    n = 22
    for i in range(n):
        t = (i + 0.5) / n
        y = Y(t)
        guide = i % 6 == 2
        h = (0.016 + 0.05 * t) * (1.5 if guide else 1.0)
        xl, xr = X(t, 0.06), X(t, 0.94)
        card = rect(xl, y - h, xr, y)
        S(cv, card, '#e4c890' if guide else ('#f8f0dc' if i % 2 else '#efe6cc'), bv=0.002, gl=0.2, sh=0.12, ol=0.4)
        if guide:
            D(cv, rect(X(t, 0.15), y - h - 0.012 * (0.5 + t), X(t, 0.38), y - h + 0.004), '#d8b878', bv=0.002, ol=0.3)
    for u, side in ((0.0, -1), (1.0, 1)):
        wall = poly([(X(0, u), ry), (X(0, u) + side * 0.012, ry), (X(1, u) + side * 0.03, fy), (X(1, u), fy)])
        S(cv, wall, OAK, bv=0.004, gl=0.4, sh=0.3)
    fh = 0.16
    S(cv, rect(fl - 0.02, fy, fr + 0.02, fy + fh), vgrad(lighten(OAK, 0.12), darken(OAK, 0.15), fy, fy + fh), bv=0.012, gl=0.4, sh=0.45)
    S(cv, rect(0.42, fy + 0.025, 0.58, fy + 0.06), '#d8b050', bv=0.004, gl=0.8, sh=0.1)
    D(cv, rect(0.435, fy + 0.032, 0.565, fy + 0.053), '#f4ecd6')
    S(cv, arc(0.50, fy + 0.085, 0.05, 0.035, 0, 180, mw(0.016, 0.007)), '#e0b860', bv=0.004, gl=0.8, sh=0.2)
    S(cv, ell(0.50, fy + 0.135, 0.018), '#e0b860', bv=0.004, gl=0.9, sh=0.3)


@building('atomic', 'hall')
def hz_classified_reading_room(cv):
    rng = np.random.default_rng(5)
    cv.fill(vgrad('#4a3a2a', '#2a1e14', 0.0, 0.70))
    shelves(cv, XL, XR, 0.02, 0.26, 2, rng)
    S(cv, rect(XL, 0.26, XR, 0.30), '#6a4a2a', bv=0.006, gl=0.3, sh=0.35)
    thin(cv, lines([((x, 0.26), (x, 0.20)) for x in np.arange(XL, XR, 0.05)] + [((XL, 0.20), (XR, 0.20))], mw(0.008, 0.003)), '#c8a050', sh=0.1)
    shelves(cv, XL, XR, 0.30, 0.66, 3, rng)
    cv.over(vgrad('#7a5232', '#3a2414', 0.66, 1.0), band(0.66, 1.02))
    table = poly([(0.30, 0.66), (0.70, 0.66), (0.96, 1.02), (0.04, 1.02)])
    S(cv, table, vgrad('#8a5a30', '#5a3618', 0.66, 1.0), bv=0.01, gl=0.5, sh=0.4)
    for (t, side) in ((0.2, -1), (0.2, 1), (0.55, -1), (0.55, 1)):
        y = 0.66 + 0.36 * t
        x = 0.5 + side * (0.12 + 0.26 * t)
        s = 0.5 + 0.8 * t
        thin(cv, line([(x, y), (x, y - 0.08 * s)], mw(0.008, 0.003)), '#d8b050', sh=0.1)
        shade = poly([(x - 0.07 * s, y - 0.06 * s), (x + 0.07 * s, y - 0.06 * s), (x + 0.05 * s, y - 0.10 * s), (x - 0.05 * s, y - 0.10 * s)])
        S(cv, shade, vgrad('#4ac06a', '#1a6a3a', y - 0.1 * s, y - 0.06 * s), bv=0.006, gl=0.7, sh=0.2)
        cv.glow(rect(x - 0.06 * s, y - 0.06 * s, x + 0.06 * s, y - 0.055 * s), '#ffd890', 0.04 * s, 0.9)
        lightpool(cv, x, y + 0.01, 0.1 * s, '#ffd890', 0.5)


@building('atomic', 'interior')
def hz_bibliographic_institute(cv):
    room(cv, '#8a8e94', '#6a6e74', 0.92, '#5a5c60', '#3a3c40')
    drawer_grid(cv, -0.02, 0.02, 1.02, 0.92, 7, 9, '#8a929c', handle='#2a2a2e')
    thin(cv, union(line([(0.56, 0.98), (0.80, 0.06)], mw(0.022, 0.009)), line([(0.70, 0.98), (0.92, 0.10)], mw(0.022, 0.009))), '#a8743e', sh=0.4)
    for t in np.linspace(0.1, 0.9, 8):
        thin(cv, line([(0.56 + 0.24 * t, 0.98 - 0.92 * t), (0.70 + 0.22 * t, 0.98 - 0.88 * t)], mw(0.016, 0.006)), '#b8844a', sh=0.25)


@building('atomic', 'town', tod='day', horizon=0.90)
def hz_library_school(cv):
    S(cv, rect(XL, -0.02, XR, 0.90), vgrad('#b8583a', '#8a3a24', 0.0, 0.9), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cv.over('#6a2a18', lines([((XL, y), (XR, y)) for y in np.arange(0.0, 0.9, 0.025)], mw(0.005, 0.002)) * 0.35)
    stone = '#efebe2'
    S(cv, union(rect(0.18, 0.30, 0.82, 0.84), ell(0.5, 0.30, 0.32, 0.22) * band(-9, 0.30)), stone, bv=0.012, gl=0.3, sh=0.4)
    S(cv, union(rect(0.22, 0.30, 0.30, 0.84), rect(0.70, 0.30, 0.78, 0.84)), '#f8f6f0', bv=0.008, gl=0.4, sh=0.2)
    fan = ell(0.5, 0.30, 0.18, 0.14) * band(-9, 0.30)
    cv.over(vgrad('#2a3a5a', '#4a6a9a', 0.16, 0.30), fan)
    cv.over(stone, lines([((0.5, 0.30), (0.5 + 0.18 * math.cos(a), 0.30 - 0.14 * math.sin(a))) for a in np.linspace(0.3, math.pi - 0.3, 5)] + [((0.32, 0.30), (0.68, 0.30))], mw(0.01, 0.004)))
    S(cv, rect(0.34, 0.33, 0.66, 0.84), '#1e2e5a', bv=0.01, gl=0.4, sh=0.2)
    D(cv, rects([(0.37, 0.37, 0.48, 0.56), (0.52, 0.37, 0.63, 0.56), (0.37, 0.60, 0.48, 0.80), (0.52, 0.60, 0.63, 0.80)]), '#2a3c6e')
    S(cv, ell(0.55, 0.60, 0.012), '#e0b860', bv=0.004, gl=0.8, sh=0.1)
    S(cv, rect(0.10, 0.84, 0.90, 0.90), '#d8d4cc', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.04, 0.90, 0.96, 0.98), '#c8c4bc', bv=0.006, gl=0.3, sh=0.3)
    for k, (c, w) in enumerate((('#7a2a22', 0.16), ('#2a4a6a', 0.14), ('#c8a050', 0.15))):
        y = 0.90 - k * 0.028
        S(cv, rect(0.70 - w / 2 + k * 0.01, y - 0.028, 0.70 + w / 2 + k * 0.01, y), c, bv=0.004, gl=0.4, sh=0.25)
        D(cv, rect(0.70 - w / 2 + k * 0.01 + 0.01, y - 0.022, 0.70 + w / 2 + k * 0.01 - 0.004, y - 0.006), '#f4ecd6')


@building('atomic', 'interior')
def hz_abstracting_service(cv):
    room(cv, '#4a5a4a', '#2a362a', 0.40, '#6a4a2a', '#3a2614')
    cv.over(vgrad('#7a5432', '#4a2e16', 0.40, 1.0), band(0.40, 1.02))
    S(cv, poly([(0.04, 0.24), (0.50, 0.30), (0.96, 0.24), (0.98, 0.90), (0.50, 0.96), (0.02, 0.90)]), '#7a1e1a', bv=0.015, gl=0.4, sh=0.5)
    rng = np.random.default_rng(3)
    for k in (-1, 1):
        page = poly([(0.50, 0.31), (0.50 + k * 0.43, 0.26), (0.50 + k * 0.43, 0.86), (0.50, 0.92)])
        S(cv, page, vgrad('#fbf4e0', '#e0d2ac', 0.26, 0.92), bv=0.01, gl=0.2, sh=0.0, ol=0.45)
        for j in range(5):
            y0 = 0.33 + j * 0.11
            x0, x1 = (0.54, 0.89) if k > 0 else (0.11, 0.46)
            D(cv, rect(x0, y0 - 0.006 * k, x0 + 0.025, y0 + 0.02 - 0.006 * k), '#7a1e1a', bv=0.002, ol=0.2)
            text_lines(cv, x0 + 0.035, x1, y0 - 0.006 * k, y0 + 0.09 - 0.006 * k, 3, '#5a5048', a=0.6, rng=rng)
    magnifier(cv, 0.68, 0.62, 0.34)


@wonder('industrial', 'interior', people='none')
def hz_index_medicus(cv):
    rng = np.random.default_rng(11)
    if ICON:
        room(cv, '#3a2a1e', '#22180e', 0.78, '#6a4224', '#3a2412')
        shelves(cv, XL, XR, 0.0, 0.62, 3, rng, cols=('#3a4a6a', '#5a3a2a', '#2a3a2a', '#6a5a3a'))
        S(cv, rect(XL, 0.74, XR, 1.02), vgrad('#7a4a26', '#3a2010', 0.74, 1.0), bv=0.01, gl=0.4, sh=0.4)
        for k in range(8):
            y = 0.76 - k * 0.075
            w = 0.36 + 0.02 * ((k * 7) % 3)
            x = 0.40 + 0.012 * ((k * 5) % 3 - 1)
            S(cv, rect(x - w / 2, y - 0.07, x + w / 2, y), vgrad('#8a9aae', '#4a5a70', y - 0.07, y), bv=0.008, gl=0.4, sh=0.3)
            D(cv, rect(x - w / 2 + 0.01, y - 0.045, x + w / 2 - 0.01, y - 0.025), '#f4ecd6', bv=0.002, ol=0.2)
        # the stethoscope beside the stack
        thin(cv, union(line([(0.66, 0.30), (0.70, 0.50)], mw(0.022, 0.009)), line([(0.94, 0.30), (0.88, 0.50)], mw(0.022, 0.009))), '#c8ccd2', sh=0.3)
        thin(cv, line(bez3((0.70, 0.50), (0.72, 0.62), (0.86, 0.62), (0.88, 0.50)), mw(0.03, 0.012)), '#1e1e24', sh=0.3)
        for x in (0.655, 0.945):
            S(cv, ell(x, 0.29, 0.022), '#2a2a30', bv=0.006, gl=0.6, sh=0.2)
        thin(cv, line(bez3((0.79, 0.61), (0.80, 0.74), (0.66, 0.80), (0.74, 0.88)), mw(0.03, 0.012)), '#1e1e24', sh=0.3)
        S(cv, ell(0.80, 0.90, 0.075, 0.05), rgrad(0.78, 0.88, 0.09, '#ffffff', '#9aa0aa'), bv=0.015, gl=0.9, sh=0.4)
        S(cv, ell(0.80, 0.90, 0.05, 0.032), '#e8ecf0', bv=0.008, gl=0.8, sh=0)
        return
    # splash: the Surgeon General's library around 1880, under gas lamps
    room(cv, '#3a2a1e', '#22180e', 0.80, '#6a4224', '#3a2412')
    for x0 in np.arange(XMIN - 0.02, XMAX, 0.30):
        shelves(cv, x0, x0 + 0.28, 0.02, 0.74, 5, rng, cols=('#3a4a6a', '#5a3a2a', '#2a3a2a', '#6a5a3a', '#7a2a22'))
    for x in (0.0, 0.5, 1.0):
        thin(cv, line([(x, 0.0), (x, 0.10)], 0.004), '#c8a050', sh=0)
        cv.glow(ell(x, 0.12, 0.02), '#ffd890', 0.08, 0.9)
        S(cv, ell(x, 0.12, 0.015), '#fff4c8', bv=0.004, gl=0.6, sh=0)
    cv.add('#ffd890', blur(band(0.0, 0.5), 0.1) * 0.06)
    # the high desk with journals, the surgeon in a dark frock coat
    S(cv, poly([(0.30, 0.56), (0.70, 0.52), (0.72, 0.58), (0.32, 0.62)]), '#7a4a26', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rects([(0.33, 0.62, 0.35, 0.92), (0.67, 0.58, 0.69, 0.92)]), '#5a3418', bv=0.004, sh=0.3)
    for (x, y, c) in ((0.38, 0.55, '#f4ecd6'), (0.46, 0.54, '#c8b08a'), (0.54, 0.535, '#f4ecd6'), (0.62, 0.525, '#d8c8a0')):
        S(cv, rot(rect(x - 0.035, y - 0.02, x + 0.035, y + 0.01), 6, x, y), c, bv=0.003, sh=0.2, ol=0.4)
    for k in range(5):
        S(cv, rect(0.64, 0.50 - k * 0.025, 0.72, 0.525 - k * 0.025), ('#4a5a70', '#7a2a22', '#5a4a2a', '#3a4a6a', '#6a6a5a')[k], bv=0.003, sh=0.2)
    figure(cv, 0.50, 0.92, 0.42, d=-1, pose='work', coat='#1e2238', legs='#1a1a24', skin=SKINS[0], hat='hair', hatc='#5a4a3a')
    S(cv, ell(0.475, 0.62, 0.025, 0.03), '#6a5040', bv=0.006, sh=0)
    # clerks copying titles onto slips at a long table
    S(cv, rect(XMIN, 0.78, 0.22, 0.82), '#7a4a26', bv=0.006, gl=0.4, sh=0.35)
    S(cv, rect(0.78, 0.78, XMAX, 0.82), '#7a4a26', bv=0.006, gl=0.4, sh=0.35)
    for (x, d) in ((-0.15, 1), (0.05, -1), (0.92, 1), (1.12, -1)):
        figure(cv, x, 0.98, 0.34, d=d, pose='sit', coat=('#2a2a3a', '#3a2a22')[int(x * 10) % 2], legs='#1a1a24', skin=SKINS[1], hat='hair')
    for x in (-0.05, 0.10, 0.85, 1.05):
        S(cv, rect(x - 0.03, 0.765, x + 0.03, 0.782), '#f4ecd6', bv=0.002, sh=0.1, ol=0.3)


# ===================================================================================== buildings (Information Retrieval)
@building('atomic', 'interior')
def hz_documentation_centre(cv):
    room(cv, '#c8b88a', '#a8986a', 0.62, '#7a6a4a', '#4a3e2a')
    thin(cv, line([(0.5, 0.0), (0.5, 0.08)], mw(0.012, 0.005)), '#3a3a3a', sh=0)
    S(cv, ell(0.5, 0.09, 0.03, 0.015), '#4a4a4a', bv=0.004, sh=0.2)
    for a in (-8, 12):
        S(cv, rot(ell(0.5, 0.10, 0.30, 0.025), a, 0.5, 0.10), '#5a5a5a', bv=0.006, gl=0.3, sh=0.25)
    S(cv, rect(XL, 0.62, XR, 0.70), '#8a6a44', bv=0.01, gl=0.4, sh=0.4)
    S(cv, rect(XL, 0.70, XR, 1.02), '#6a5034', bv=0.006, sh=0.2)
    for (x, n) in ((0.18, 7), (0.80, 5)):
        for k in range(n):
            y = 0.62 - k * 0.045
            S(cv, rect(x - 0.14 + 0.01 * (k % 2), y - 0.04, x + 0.14 + 0.01 * (k % 2), y), vgrad('#a8acb2', '#6a7078', y - 0.04, y), bv=0.004, gl=0.3, sh=0.25)
            D(cv, rect(x - 0.06, y - 0.03, x + 0.04, y - 0.012), '#f4f0e4', bv=0.002, ol=0.2)
    # the hand passing a folder across the counter
    S(cv, rot(rect(0.30, 0.44, 0.64, 0.60), -6, 0.47, 0.52), vgrad('#c0c4ca', '#7a8088', 0.44, 0.60), bv=0.008, gl=0.3, sh=0.45)
    D(cv, rot(rect(0.36, 0.48, 0.50, 0.53), -6, 0.47, 0.52), '#f4f0e4', bv=0.002, ol=0.3)
    limb(cv, [(1.10, 0.30), (0.80, 0.44), (0.66, 0.50)], 0.10, '#a8986a')
    S(cv, rect(0.62, 0.46, 0.70, 0.56), '#f4f0e4', bv=0.006, gl=0.3, sh=0.2)
    S(cv, union(ell(0.60, 0.52, 0.05, 0.04), rrect(0.50, 0.49, 0.60, 0.53, 0.02)), SKINS[1], bv=0.012, gl=0.3, sh=0.3)


@building('atomic', 'field', col=('#d8dce2', '#ffffff'))
def hz_citation_index_office(cv):
    cv.fill(rgrad(0.5, 0.5, 0.75, '#ffffff', '#c8ccd4'))
    rng = np.random.default_rng(9)
    cx, cy = 0.50, 0.50
    around = [(0.16, 0.18), (0.50, 0.12), (0.84, 0.20), (0.88, 0.52), (0.82, 0.84), (0.50, 0.88), (0.16, 0.82), (0.12, 0.50)]
    for (x, y) in around:
        dx, dy = cx - x, cy - y
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        p0 = (x + ux * 0.08, y + uy * 0.08)
        p1 = (cx - ux * 0.17, cy - uy * 0.20)
        thin(cv, line([p0, p1], mw(0.012, 0.005)), '#d82a2a', sh=0.15, ol=0.3)
        S(cv, poly([(p1[0] + ux * 0.04, p1[1] + uy * 0.04), (p1[0] - uy * 0.025, p1[1] + ux * 0.025), (p1[0] + uy * 0.025, p1[1] - ux * 0.025)]), '#d82a2a', bv=0.003, sh=0.15, ol=0.3)
    for (x, y) in around:
        S(cv, rect(x - 0.06, y - 0.075, x + 0.06, y + 0.075), '#fbfbf8', bv=0.004, gl=0.2, sh=0.35)
        text_lines(cv, x - 0.04, x + 0.04, y - 0.055, y + 0.055, 4, '#2a2a2e', a=0.55, rng=rng)
    S(cv, rect(cx - 0.13, cy - 0.17, cx + 0.13, cy + 0.17), '#ffffff', bv=0.008, gl=0.2, sh=0.45)
    text_lines(cv, cx - 0.10, cx + 0.10, cy - 0.13, cy + 0.13, 8, '#1a1a1e', a=0.7, rng=rng)


@building('atomic', 'interior')
def hz_online_catalogue_centre(cv):
    room(cv, '#14161a', '#0a0b0d', 0.70, '#3a2a1e', '#1a120c')
    S(cv, rect(XL, 0.70, XR, 0.78), '#6a4a2a', bv=0.008, gl=0.4, sh=0.4)
    S(cv, poly([(0.22, 0.18), (0.78, 0.18), (0.82, 0.66), (0.18, 0.66)]), vgrad('#e0d4b0', '#a8986e', 0.18, 0.66), bv=0.02, gl=0.4, sh=0.45)
    scr = rrect(0.28, 0.24, 0.72, 0.56, 0.03)
    cv.over('#061a08', scr)
    cv.glow(scr, '#3aff5a', 0.05, 0.5)
    rng = np.random.default_rng(4)
    text_lines(cv, 0.32, 0.68, 0.27, 0.53, 7, '#5aff7a', w=mw(0.012, 0.005), a=0.95, rng=rng)
    S(cv, rect(0.66, 0.52, 0.69, 0.535), '#9aff9a', bv=0.0, sh=0, ol=0)
    S(cv, poly([(0.14, 0.70), (0.86, 0.70), (0.92, 0.80), (0.08, 0.80)]), vgrad('#d8ccaa', '#a89a76', 0.7, 0.8), bv=0.01, gl=0.4, sh=0.4)
    cv.over('#7a6e54', lines([((0.15 + 0.7 * t, 0.72), (0.12 + 0.76 * t, 0.78)) for t in np.linspace(0, 1, 14)] + [((0.12, 0.75), (0.88, 0.75))], mw(0.005, 0.002)) * 0.6)
    lightpool(cv, 0.5, 0.74, 0.4, '#3aff5a', 0.25)


@wonder('atomic', 'interior', people='none')
def hz_national_union_catalog(cv):
    rng = np.random.default_rng(13)
    room(cv, '#d8dce0', '#a8acb2', 0.76, '#8a8a86', '#5a5a58')
    for x in np.arange(XMIN, XMAX, 0.30):
        S(cv, rect(x, 0.015, x + 0.20, 0.035), '#f8fbff', bv=0.004, gl=0.4, sh=0.2)
        cv.glow(rect(x, 0.015, x + 0.20, 0.035), '#e8f4ff', 0.03, 0.5)
    # the endless row of identical dark green folio volumes, receding to the left along a steel shelf
    vx, vy = (0.02, 0.40) if ICON else (-0.20, 0.40)
    x_near = 1.04 if ICON else 1.28
    S(cv, poly([(vx, vy + 0.02), (x_near, 0.80), (x_near, 0.86), (vx, vy + 0.03)]), '#8a929a', bv=0.006, gl=0.4, sh=0.35)
    S(cv, poly([(vx, vy - 0.10), (x_near, -0.05), (x_near, 0.0), (vx, vy - 0.09)]), '#8a929a', bv=0.006, gl=0.4, sh=0.35)
    n = 30
    for i in range(n):
        t0, t1 = (i / n) ** 1.8, ((i + 0.92) / n) ** 1.8
        xa, xb = vx + (x_near - vx) * t0, vx + (x_near - vx) * t1
        top_a, top_b = (vy - 0.09) + (0.0 - (vy - 0.09)) * t0, (vy - 0.09) + (0.0 - (vy - 0.09)) * t1
        bot_a, bot_b = (vy + 0.02) + (0.80 - (vy + 0.02)) * t0, (vy + 0.02) + (0.80 - (vy + 0.02)) * t1
        top_a += (bot_a - top_a) * 0.08
        top_b += (bot_b - top_b) * 0.08
        sp = poly([(xa, top_a), (xb, top_b), (xb, bot_b), (xa, bot_a)])
        S(cv, sp, hgrad('#2e6a48', '#163a26', xa, xb), bv=0.004 + 0.006 * t1, gl=0.5, sh=0.1, ol=0.45)
        for f in (0.15, 0.22, 0.85):
            ya, yb = top_a + (bot_a - top_a) * f, top_b + (bot_b - top_b) * f
            cv.over('#e0c060', line([(xa, ya), (xb, yb)], max(0.002, mw(0.008, 0.003) * t1 * 1.4)) * 0.9)
    if ICON:
        return
    # splash: a librarian on a rolling step stool, readers at a long table
    S(cv, rect(0.18, 0.80, 0.34, 0.90), '#c8ccd2', bv=0.008, gl=0.5, sh=0.35)
    S(cv, rect(0.20, 0.74, 0.32, 0.80), '#c8ccd2', bv=0.008, gl=0.5, sh=0.35)
    P = figure(cv, 0.26, 0.74, 0.40, d=1, pose='raise', coat='#8a3a2a', legs='#2a2a34', skin=SKINS[2], hat='bun', robe='#3a3a4a')
    S(cv, rect(P['a1'][1][0] - 0.02, P['a1'][1][1] - 0.06, P['a1'][1][0] + 0.06, P['a1'][1][1] + 0.08), NUC_GREEN, bv=0.006, gl=0.4, sh=0.35)
    S(cv, poly([(-0.25, 0.86), (0.10, 0.86), (0.14, 0.92), (-0.25, 0.92)]), '#a87a4a', bv=0.006, gl=0.4, sh=0.35)
    for (x, c) in ((-0.20, '#3a5a7a'), (-0.02, '#6a4a3a')):
        figure(cv, x, 1.02, 0.30, d=1, pose='sit', coat=c, legs='#2a2a34', skin=SKINS[1], hat='hair')
    for x in (-0.20, -0.02):
        for k in (-1, 1):
            S(cv, poly([(x + 0.10, 0.855), (x + 0.10 + k * 0.08, 0.845), (x + 0.10 + k * 0.08, 0.865), (x + 0.10, 0.872)]), '#f4f0e4', bv=0.002, sh=0.15, ol=0.35)


def hall(cv, rng):
    """The receiving hall of a national library in perspective: galleried bookcases receding on both sides, high
    windows, long tables down the middle with sacks of new books, cataloguers and trolleys."""
    VX, VY = 0.50, 0.40
    L, R, T, B = XMIN - 0.05, XMAX + 0.05, -0.12, 1.02

    def P(x, y, s):
        f = 1.0 - 0.80 * s
        return (VX + (x - VX) * f, VY + (y - VY) * f)

    def F(s):
        return 1.0 - 0.80 * s
    cv.fill(vgrad('#2a3e6a', '#1a2a4a', 0.0, 0.6))
    ceil = poly([P(L, T, 0), P(R, T, 0), P(R, T, 1), P(L, T, 1)])
    cv.over(vgrad('#1a2648', '#34487a', -0.1, VY), ceil)
    cv.over('#4a5e8e', lines([(P(x, T, 0), P(x, T, 1)) for x in np.linspace(L, R, 9)] + [(P(L, T, s), P(R, T, s)) for s in np.linspace(0, 1, 8) ** 0.7], 0.004) * ceil * 0.6)
    floor = poly([P(L, B, 0), P(R, B, 0), P(R, B, 1), P(L, B, 1)])
    cv.over(vgrad('#3a2818', '#7a5634', VY, 1.0), floor)
    # far end wall: tall window, the plaque above the door
    a, b = P(L, T, 1), P(R, B, 1)
    cv.over(vgrad('#2a3e6a', '#22345a', a[1], b[1]), rect(a[0], a[1], b[0], b[1]))
    cv.over(vgrad('#f0f4f8', '#b8c8d8', a[1], b[1]), union(rect(0.46, 0.24, 0.54, 0.38), ell(0.50, 0.24, 0.04, 0.03)))
    plaque(cv, 0.50, 0.17, 0.035)
    for side in (L, R):
        wall = poly([P(side, T, 0), P(side, T, 1), P(side, B, 1), P(side, B, 0)])
        cv.over(vgrad('#2a3e6a', '#1e2e52', 0.0, 1.0), wall)
        # high windows above the gallery
        for s0 in np.linspace(0.0, 0.85, 6):
            s1 = s0 + 0.09
            cv.over(vgrad('#eef2f6', '#b0c0d0', 0.0, 0.3), poly([P(side, -0.08, s0), P(side, -0.08, s1), P(side, 0.08, s1), P(side, 0.08, s0)]) * 0.95)
        # two tiers of bookcases: upper gallery and ground floor, spines grouped by colour (cheap strokes)
        for (y0, y1, rows) in ((0.13, 0.42, 3), (0.50, 0.98, 5)):
            case = poly([P(side, y0, 0), P(side, y0, 1), P(side, y1, 1), P(side, y1, 0)])
            cv.over('#4a2e18', case)
            groups = {}
            for r in range(rows):
                ya, yb = y0 + (y1 - y0) * r / rows, y0 + (y1 - y0) * (r + 1) / rows
                s = 0.0
                while s < 1.0:
                    f = F(s)
                    step = 0.010 / f
                    c = ('#7a2a22', '#2a4a6a', '#5a4a2a', '#2a5a3a', '#8a6a3a', '#3a2a4a')[int(rng.random() * 6)]
                    hh = (yb - ya) * (0.72 + 0.2 * rng.random())
                    groups.setdefault(c, []).append(((P(side, yb - 0.01, s)), (P(side, yb - 0.01 - hh, s))))
                    s += step * (0.8 + 0.6 * rng.random())
            for c, segs in groups.items():
                cv.over(c, lines(segs, 0.006))
            cv.over('#6a4a2a', lines([(P(side, y0 + (y1 - y0) * r / rows, 0), P(side, y0 + (y1 - y0) * r / rows, 1)) for r in range(rows + 1)], 0.006))
        # the gallery walkway and its railing
        inner = side + (0.10 if side < 0.5 else -0.10)
        cv.over('#5a3a20', poly([P(side, 0.45, 0), P(side, 0.45, 1), P(inner, 0.45, 1), P(inner, 0.47, 0)]))
        cv.over('#c8a050', lines([(P(inner, 0.38, 0), P(inner, 0.38, 1)), (P(inner, 0.45, 0), P(inner, 0.45, 1))], 0.006))
        cv.over('#c8a050', lines([(P(inner, 0.38, s), P(inner, 0.45, s)) for s in np.linspace(0, 1, 40) ** 0.8], 0.003) * 0.8)
    cv.add('#ffffff', blur(poly([P(L, 0.08, 0.3), P(R, 0.08, 0.5), P(0.7, B, 0.4), P(0.3, B, 0.2)]), 0.08) * 0.06)
    # long tables down the middle, far to near, with sacks, stacks of books, cataloguers at typewriters
    for (s, who) in ((0.80, 2), (0.55, 1), (0.28, 0)):
        f = F(s)
        tl, tr = P(0.30, 0.78, s + 0.12), P(0.70, 0.78, s + 0.12)
        nl, nr = P(0.30, 0.78, s), P(0.70, 0.78, s)
        S(cv, poly([tl, tr, nr, nl]), '#8a5a30', bv=0.006 * f, gl=0.4, sh=0.35)
        S(cv, rect(nl[0], nl[1], nr[0], nl[1] + 0.02 * f), '#5a3818', bv=0.003, sh=0.3)
        thin(cv, lines([((nl[0] + 0.02 * f, nl[1]), (nl[0] + 0.02 * f, P(0.3, B, s)[1])), ((nr[0] - 0.02 * f, nr[1]), (nr[0] - 0.02 * f, P(0.7, B, s)[1]))], 0.006 * f + 0.001), '#4a2e14', sh=0.2)
        for k, x in enumerate(np.linspace(nl[0] + 0.06 * f, nr[0] - 0.08 * f, 4)):
            c = ('#7a2a22', '#2a4a6a', '#5a6a3a', '#8a6a3a')[(k + who) % 4]
            S(cv, rect(x, nl[1] - 0.04 * f, x + 0.05 * f, nl[1]), c, bv=0.004 * f, gl=0.4, sh=0.25)
        if who == 0:
            for (x, c) in ((nl[0] + 0.02, '#a89a7a'), (nl[0] + 0.12, '#9a8c6c')):
                S(cv, union(ell(x, nl[1] - 0.06, 0.06, 0.065), poly([(x - 0.05, nl[1] - 0.06), (x - 0.02, nl[1] - 0.13), (x + 0.02, nl[1] - 0.13), (x + 0.05, nl[1] - 0.06)])), c, bv=0.02, gl=0.2, sh=0.35)
                D(cv, rect(x - 0.02, nl[1] - 0.125, x + 0.02, nl[1] - 0.112), '#5a3a22')
        fb = P(0.5, B, s)[1]
        for (x, d, c, pose) in ((P(0.26, B, s)[0], 1, '#8a6a4a', 'work'), (P(0.74, B, s)[0], -1, '#5a3a4a', 'work')):
            figure(cv, x, fb, 0.40 * f, d=d, pose=pose, coat=c, legs='#2a2a34', skin=SKINS[1 + (who + d) % 2], hat=('bun', 'hair')[(who + d) % 2])
    # a trolley of finished books rolling toward the stacks
    tx, tb = P(0.86, B, 0.20)
    S(cv, rect(tx - 0.12, tb - 0.10, tx + 0.12, tb - 0.075), '#8a929a', bv=0.006, gl=0.5, sh=0.3)
    spines(cv, tx - 0.11, tx + 0.11, tb - 0.17, tb - 0.10, ('#7a2a22', '#2a4a6a', '#5a4a2a', '#2a5a3a'), rng, 0.012, 0.02, bands=False)
    thin(cv, lines([((tx - 0.10, tb - 0.075), (tx - 0.10, tb - 0.02)), ((tx + 0.10, tb - 0.075), (tx + 0.10, tb - 0.02))], 0.004), '#8a929a')
    S(cv, ells([(tx - 0.10, tb - 0.012, 0.014, 0.014), (tx + 0.10, tb - 0.012, 0.014, 0.014)]), '#2a2a2e', bv=0.004, sh=0.2)
    figure(cv, tx + 0.17, tb, 0.36 * F(0.2), d=-1, pose='carry', coat='#3a4a6a', legs='#2a2a34', skin=SKINS[2], hat='hair')


@wonder('atomic', 'hall', national=True, people='none')
def hz_capstone_index(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.75, '#2a3e6a', '#0e1834'))
        cv.over('#4a6aa8', lines([((x, -0.1), (x, 1.1)) for x in np.arange(0.0, 1.0, 0.125)], mw(0.004, 0.0015)) * 0.15)
        plaque(cv, 0.52, 0.52, 0.36)
        return
    rng = np.random.default_rng(17)
    hall(cv, rng)


# ===================================================================================== buildings (Linked Data)
@building('information', 'field', col=('#0e2440', '#2a5a8a'))
def hz_linked_data_registry(cv):
    tag = poly([(0.22, 0.30), (0.40, 0.14), (0.86, 0.14), (0.86, 0.86), (0.40, 0.86), (0.22, 0.70)])
    S(cv, tag, vgrad('#ffffff', '#d8dee6', 0.14, 0.86), bv=0.015, gl=0.3, sh=0.45)
    D(cv, ell(0.33, 0.50, 0.045), '#0e2440', depth=-1)
    S(cv, ring(0.33, 0.50, 0.05, 0.05, mw(0.012, 0.005)), '#c8ccd2', bv=0.004, gl=0.7, sh=0.1)
    rng = np.random.default_rng(21)
    x = 0.48
    bars = []
    while x < 0.80:
        w = 0.006 + 0.014 * rng.random()
        bars.append((x, 0.40, x + w, 0.62))
        x += w + 0.006 + 0.01 * rng.random()
    cv.over('#141418', rects(bars))
    D(cv, rect(0.48, 0.68, 0.80, 0.72), '#2ab8e8')
    links = [(0.30, 0.50, 0.075, 0.035, 0), (0.17, 0.53, 0.035, 0.075, 15), (0.06, 0.58, 0.075, 0.035, 25), (-0.04, 0.64, 0.035, 0.075, 35)]
    for i, (cx, cy, rx, ry, ang) in enumerate(links):
        m = rot(ring(cx, cy, rx, ry, mw(0.024, 0.01)), ang, cx, cy)
        if i == 0:
            m = m * (1 - rect(0.27, 0.40, 0.36, 0.48))
        S(cv, m, '#3ad0f0', bv=0.006, gl=0.8, sh=0.35)


@building('information', 'interior')
def hz_knowledge_graph_institute(cv):
    room(cv, '#14203a', '#0a1224', 0.80, '#1a2440', '#0a1020')
    S(cv, poly([(0.18, 0.80), (0.82, 0.80), (0.88, 0.92), (0.12, 0.92)]), '#7a2a22', bv=0.01, gl=0.4, sh=0.45)
    S(cv, poly([(0.20, 0.78), (0.80, 0.78), (0.84, 0.86), (0.16, 0.86)]), '#f4ecd6', bv=0.006, gl=0.2, sh=0.0)
    cv.over('#a89878', lines([((0.20 + 0.6 * t, 0.78), (0.16 + 0.68 * t, 0.86)) for t in (0.5,)] + [((0.2, 0.80 + k * 0.015), (0.8, 0.80 + k * 0.015)) for k in range(4)], mw(0.004, 0.0015)) * 0.5)
    cx, cy, R = 0.50, 0.44, 0.28
    cv.over('#1a4a7a', ell(cx, cy, R) * 0.35)
    rng = np.random.default_rng(8)
    pts = []
    n = 30
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * math.pi * (3 - math.sqrt(5)) + 0.4
        r = math.sqrt(1 - z * z)
        pts.append((cx + R * r * math.cos(a), cy + R * z, r * math.sin(a)))
    segs_b, segs_f = [], []
    for i, p in enumerate(pts):
        d = sorted(range(len(pts)), key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)
        for j in d[1:4]:
            (segs_f if p[2] + pts[j][2] > 0 else segs_b).append(((p[0], p[1]), (pts[j][0], pts[j][1])))
    cv.over('#2a7ab0', lines(segs_b, mw(0.005, 0.002)) * 0.6)
    for p in sorted(pts, key=lambda q: q[2]):
        r = 0.018 + 0.012 * (p[2] + 1) / 2
        S(cv, ell(p[0], p[1], r), rgrad(p[0] - r * 0.3, p[1] - r * 0.3, r * 1.5, '#ffffff', '#3ad0f0' if p[2] > 0 else '#2a6a9a'), bv=r * 0.3, gl=0.7, sh=0, ol=0.3)
    cv.glow(lines(segs_f, mw(0.006, 0.0025)), '#4ae0ff', 0.01, 0.5)
    cv.over('#bff4ff', lines(segs_f, mw(0.005, 0.002)) * 0.9)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nx', procs=4)
