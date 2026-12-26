"""Round 12 "Worldwright" - batch KE, part 1: story pictures 1-15 of staging/KE/art_KE.tsv (256 x 256, @event).
Painter r12-art-b, 2026-12-01. Part 2 (stories 16-30) is icons_r12_ke2.py, which imports the helpers below.

Each picture is the moment its story tells (staging/KE XML texts), in its real place and period. Figures are the
kit's faceless silhouettes; no text, no flags, no portraits. In the disasters (floods, dam failures) the picture
shows the water, the land and the broken work - never people in distress.

    $env:PAINT_MODE='event'; python icons_r12_ke.py [ids] --procs 4; Remove-Item Env:PAINT_MODE
        -> art/out/r12_ke/event/<id>.png and the sheets art/out/r12_ke/r12_ke_event_N.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import tufts, blob, curve, ridge, cow
from icons_r8_units_a import lightpool, bez3
from icons_r11_wm import figure, basket, sack, palm_tree, blobm, tex, specks
from icons_r11_ea import galley_ship

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== story helpers (shared with part 2)
def water(cv, m, top, bot, y0, y1, n=10, col='#ffffff', a=0.25, w=0.004):
    """Fill a water mask with a vertical gradient and a few horizontal glints (longer toward the viewer)."""
    cv.over(vgrad(top, bot, y0, y1), m)
    rng = cv.rng
    segs = []
    for _ in range(n):
        y = y0 + (y1 - y0) * rng.random()
        x = XMIN + (XMAX - XMIN) * rng.random()
        L = 0.02 + 0.08 * rng.random() * (0.3 + (y - y0) / max(1e-3, y1 - y0))
        segs.append(((x, y), (x + L, y)))
    if segs:
        cv.add(col, lines(segs, w) * m * a)


def rapids(cv, m, top, bot, y0, y1, foam_a=0.8, scale=14, thr=0.56, a=0.95):
    """Rushing water inside mask m: a flat gradient, broken white water where the noise is high, a few streaks."""
    cv.over(vgrad(top, bot, y0, y1), m * a)
    n = noise(cv.rng, scale, 3)
    cv.over('#f4efe4', np.clip((n - thr) * 5.0, 0, 1) * m * foam_a)
    n2 = noise(cv.rng, scale * 2, 2)
    cv.over(darken(bot, 0.25), np.clip((0.40 - n2) * 4.0, 0, 1) * m * 0.35)


def foam(cv, m, a=0.9, soft=0.01, streaks=None, w=0.004):
    cv.over('#ffffff', blur(m, soft) * a)
    if streaks:
        cv.add('#ffffff', lines(streaks, w) * 0.6)


def rain(cv, n=180, a=0.3, slant=0.25, L=0.07, col='#e4eaf0'):
    rng = cv.rng
    segs = []
    for _ in range(n):
        x, y = XMIN - 0.1 + (XMAX - XMIN + 0.1) * rng.random(), -0.05 + 1.05 * rng.random()
        segs.append(((x, y), (x + slant * L, y + L)))
    cv.add(col, lines(segs, 0.0025) * a)


def rocks(cv, pts, col='#9a9284', bv=None):
    for (x, y, r) in pts:
        m = blobm(x, y, r, r * 0.72, cv.rng, 0.3, 7)
        S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.3), y - r, y + r), bv=bv or r * 0.45, gl=0.25, sh=0.35, ol=0.45)


def scatter(cv, rng, x0, x1, y0, y1, n, rmin, rmax):
    return [(x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), rmin + (rmax - rmin) * rng.random()) for _ in range(n)]


def courses(cv, m, y0, y1, h, col, a=0.5, w=0.003, joints=True, x0=None, x1=None):
    """Horizontal courses of ashlar or brick inside mask m, with staggered vertical joints."""
    x0 = XL if x0 is None else x0
    x1 = XR if x1 is None else x1
    segs = []
    for i, y in enumerate(np.arange(y0, y1, h)):
        segs.append(((x0, y), (x1, y)))
        if joints:
            for x in np.arange(x0 + (i % 2) * h * 1.1, x1, h * 2.2):
                segs.append(((x, y), (x, y + h)))
    cv.over(col, lines(segs, w) * m * a)


def church(cv, x, base, h, wall='#9a5a3a', roof='#3a3a44', nave=True, spire=True, d=1):
    """A village church: square tower (with spire) and a low nave to one side."""
    w = h * 0.22
    if nave:
        nx0, nx1 = (x - d * w * 0.5 - d * h * 0.55, x - d * w * 0.5)
        nx0, nx1 = min(nx0, nx1), max(nx0, nx1)
        S(cv, rect(nx0, base - h * 0.30, nx1, base), wall, bv=0.006, gl=0.2, sh=0.3)
        S(cv, poly([(nx0 - 0.006, base - h * 0.30), ((nx0 + nx1) / 2, base - h * 0.52), (nx1 + 0.006, base - h * 0.30)]), roof, bv=0.006, sh=0.2)
    S(cv, rect(x - w / 2, base - h * 0.80, x + w / 2, base), vgrad(lighten(wall, 0.08), darken(wall, 0.12), base - h, base), bv=0.008, gl=0.25, sh=0.35)
    D(cv, union(rect(x - w * 0.15, base - h * 0.72, x + w * 0.15, base - h * 0.60), rect(x - w * 0.12, base - h * 0.40, x + w * 0.12, base - h * 0.32)), '#1e1a18')
    if spire:
        S(cv, poly([(x - w * 0.62, base - h * 0.80), (x, base - h * 1.16), (x + w * 0.62, base - h * 0.80)]), roof, bv=0.006, gl=0.3, sh=0.2)
    else:
        S(cv, rect(x - w * 0.6, base - h * 0.86, x + w * 0.6, base - h * 0.80), darken(wall, 0.1), bv=0.004, sh=0.2)


def reeds(cv, x0, x1, base, h, n, col='#7a8a4a', head='#7a5a34', w=0.005):
    rng = cv.rng
    segs, heads = [], []
    for _ in range(n):
        x = x0 + (x1 - x0) * rng.random()
        hh = h * (0.55 + 0.5 * rng.random())
        lean = (rng.random() - 0.4) * h * 0.15
        b = base + 0.02 * rng.random()
        segs.append(((x, b), (x + lean, b - hh)))
        if rng.random() < 0.5:
            heads.append((x + lean, b - hh + 0.012, w * 0.9, 0.016))
    S(cv, lines(segs, w), col, bv=0.002, gl=0.2, sh=0.15, ol=0.25)
    if heads:
        cv.over(head, ells(heads))


def tool(cv, P, kind, s, d=1, col='#6a4a2a', metal='#8a8e96'):
    """A hand tool in the leading hand of a figure: pick, hoe, spade, rod, pole, glaive."""
    hx, hy = P['a1'][1]
    if kind == 'pick':
        a = (hx - d * s * 0.10, hy + s * 0.10)
        b = (hx + d * s * 0.10, hy - s * 0.26)
        thin(cv, line([a, b], s * 0.035), col)
        S(cv, curve([(b[0] - d * s * 0.14, b[1] + s * 0.06), (b[0], b[1] - s * 0.01), (b[0] + d * s * 0.14, b[1] + s * 0.07)], s * 0.035), metal, bv=0.003, gl=0.5, sh=0.2)
    elif kind == 'hoe':
        foot = (hx + d * s * 0.30, P['l1'][1][1] if 'l1' in P else hy + s * 0.5)
        thin(cv, line([(hx - d * s * 0.08, hy - s * 0.10), foot], s * 0.03), col)
        S(cv, poly([foot, (foot[0] - d * s * 0.02, foot[1] - s * 0.08), (foot[0] + d * s * 0.08, foot[1] - s * 0.04), (foot[0] + d * s * 0.06, foot[1])]), metal, bv=0.003, sh=0.1)
    elif kind == 'spade':
        foot = (hx + d * s * 0.16, hy + s * 0.42)
        thin(cv, line([(hx - d * s * 0.04, hy - s * 0.10), foot], s * 0.03), col)
        S(cv, poly([(foot[0] - s * 0.04, foot[1] - s * 0.02), (foot[0] + s * 0.04, foot[1] - s * 0.02), (foot[0] + s * 0.03, foot[1] + s * 0.10),
                    (foot[0] - s * 0.03, foot[1] + s * 0.10)]), '#8a6a44', bv=0.003, sh=0.1)
    elif kind == 'rod':
        thin(cv, line([(hx, hy - s * 0.30), (hx, hy + s * 0.55)], s * 0.025), '#d8c89a')
    elif kind in ('pole', 'glaive'):
        top = (hx + d * s * 0.20, hy - s * 0.75)
        thin(cv, line([(hx - d * s * 0.05, hy + s * 0.35), top], s * 0.025), col)
        if kind == 'glaive':
            cv.over(metal, lines([(top, (top[0] + d * s * 0.02 * k, top[1] - s * 0.12)) for k in (-2, 0, 2)], s * 0.018))


def shoulder_pole(cv, P, s, load='#a07a4a', heap='#c8a060'):
    nx, ny = P['n']
    a, b = (nx - s * 0.26, ny + s * 0.02), (nx + s * 0.26, ny + s * 0.02)
    thin(cv, line([a, b], s * 0.025), '#7a5a34')
    for (x, y) in (a, b):
        cv.over('#4a3a2a', line([(x, y), (x, y + s * 0.18)], s * 0.008))
        basket(cv, x, y + s * 0.30, s * 0.16, s * 0.12, col=load, heap=heap)


def oil_lamp(cv, x, y, s=0.04):
    S(cv, union(ell(x, y, s, s * 0.45), poly([(x + s * 0.6, y - s * 0.2), (x + s * 1.3, y - s * 0.15), (x + s * 0.8, y + s * 0.2)])), '#b8643a', bv=0.006, gl=0.4, sh=0.3)
    K.flame(cv, x + s * 1.25, y - s * 0.1, s * 1.4)
    lightpool(cv, x + s, y - s, s * 6, '#ffb060', 0.45)


def dark_hut(cv, x, base, w, h, wall='#a08060', roof='#c8a058'):
    S(cv, rect(x - w / 2, base - h * 0.5, x + w / 2, base), wall, bv=0.006, sh=0.3)
    S(cv, poly([(x - w * 0.62, base - h * 0.48), (x, base - h), (x + w * 0.62, base - h * 0.48)]), roof, bv=0.008, gl=0.2, sh=0.3)
    D(cv, rect(x - w * 0.12, base - h * 0.30, x + w * 0.12, base), '#2a1e14')


# ===================================================================================== the 15 stories of part 1
@event('desert', 'ancient', tod='noon', horizon=0.40, clouds=0.1)
def hz_ke_dam_that_did_not_hold(cv):
    cv.over(vgrad('#c4d4e2', '#f2eadc', 0.0, 0.40), band(-1, 0.40))                      # pale sky
    lime = '#dccca4'
    for pts in ([(XL, 0.14), (0.06, 0.16), (0.16, 0.26), (0.26, 0.36), (0.30, 0.44), (0.24, 0.60), (XL, 0.64)],
                [(XR, 0.12), (0.94, 0.16), (0.84, 0.26), (0.74, 0.36), (0.70, 0.44), (0.76, 0.60), (XR, 0.64)]):
        m = poly(pts)
        S(cv, m, vgrad(lighten(lime, 0.1), darken(lime, 0.25), 0.12, 0.6), bv=0.02, gl=0.15, sh=0.3)
        cv.over(darken(lime, 0.35), lines([((XL, y), (XR, y + 0.01)) for y in np.arange(0.20, 0.62, 0.045)], 0.004) * m * 0.5)
    cv.over('#a88a5e', poly([(0.26, 0.43), (0.74, 0.43), (0.80, 0.50), (0.20, 0.50)]) * 0.7)   # the wet wadi bed behind
    chan = poly([(0.36, 0.60), (0.64, 0.60), (0.98, 1.02), (0.02, 1.02)])                 # the scoured flood channel
    cv.over(vgrad('#a08058', '#6a5034', 0.6, 1.0), blur(chan, 0.02))
    cv.add('#e8dcc0', lines([((0.50 + 0.6 * (t - 0.5), 0.64 + 0.34 * t), (0.52 + 0.62 * (t - 0.5), 0.68 + 0.34 * t)) for t in np.linspace(0, 1, 9)], 0.004) * chan * 0.35)
    stone = '#e6dcc0'
    for (x0, x1, jag) in ((0.10, 0.37, 1), (0.63, 0.90, -1)):
        e = x1 if jag > 0 else x0
        j = [(e, 0.46), (e - jag * 0.02, 0.50), (e + jag * 0.01, 0.54), (e - jag * 0.03, 0.58), (e, 0.62)]
        outer = x0 if jag > 0 else x1
        m = poly([(outer, 0.46)] + j + [(outer, 0.62)])
        S(cv, m, vgrad(lighten(stone, 0.08), darken(stone, 0.22), 0.46, 0.62), bv=0.01, gl=0.25, sh=0.4)
        courses(cv, m, 0.46, 0.62, 0.032, darken(stone, 0.45), a=0.55, w=0.003, x0=x0, x1=x1)
        D(cv, poly(j + [(e - jag * 0.04, 0.62), (e - jag * 0.05, 0.46)]) * m, '#8a7a5a')       # the rubble core at the break
    rocks(cv, scatter(cv, cv.rng, 0.26, 0.74, 0.66, 0.96, 18, 0.015, 0.045), '#c8b894')
    rocks(cv, [(0.40, 0.64, 0.035), (0.58, 0.63, 0.04), (0.48, 0.70, 0.03), (0.52, 0.80, 0.05)], '#d8ccae')
    for (x, pose, d_) in ((0.15, 'stand', 1), (0.23, 'point', 1), (0.31, 'carry', 1)):    # builders on the wall that still stands
        P = figure(cv, x, 0.462, 0.15, d=d_, pose=pose, coat='#f4f0e6', legs=SKINS[3], skin=SKINS[3], hat='hair')
        if pose == 'carry':
            hx, hy = P['a1'][1]
            basket(cv, hx + 0.012, hy + 0.012, 0.035, 0.022, heap='#b89868')
    basket(cv, 0.19, 0.46, 0.03, 0.02)


@event('country', 'ancient', tod='noon', horizon=0.40, ground='#a8b050', clouds=0.15)
def hz_ke_law_of_the_dike(cv):
    for x in (-0.1, 0.05, 0.12, 0.40, 0.46, 0.74, 0.86, 1.1):
        palm_tree(cv, x, 0.42, 0.10, lean=0.05 * ((x * 7) % 1 - 0.5))
    cv.over('#c8c060', lines([((XL, y), (XR, y)) for y in np.arange(0.44, 1.0, 0.018)], 0.003) * band(0.44, 1.02) * 0.35)
    S(cv, band(0.475, 0.50), '#9a7a4a', bv=0.006, gl=0.2, sh=0.2)                          # far bank
    water(cv, band(0.50, 0.555), '#6a9ab0', '#4a7488', 0.50, 0.555, n=6)                 # the canal
    for (x0, x1) in ((XL, 0.56), (0.67, XR)):
        S(cv, poly([(x0, 0.555), (x1, 0.555), (x1, 0.60), (x0, 0.60)]), vgrad('#b08a58', '#7a5a34', 0.555, 0.60), bv=0.008, gl=0.2, sh=0.35)
    flood = blob([(0.56, 0.58), (0.67, 0.58), (0.92, 0.66), (XR, 0.70), (XR, 0.94), (0.70, 0.96), (0.46, 0.84), (0.48, 0.70)])
    water(cv, flood, '#b8d0dc', '#7a98a4', 0.58, 0.96, n=14, a=0.4)
    cv.over('#c8c060', lines([((0.50 + 0.6 * cv.rng.random(), y), (0.50 + 0.6 * cv.rng.random() + 0.005, y - 0.02)) for y in np.linspace(0.66, 0.92, 24)], 0.003) * flood * 0.7)
    foam(cv, poly([(0.56, 0.555), (0.67, 0.555), (0.70, 0.64), (0.54, 0.64)]), a=0.8)
    cv.add('#ffffff', lines([((0.58, 0.56), (0.57, 0.63)), ((0.62, 0.56), (0.62, 0.64)), ((0.65, 0.56), (0.67, 0.63))], 0.004) * 0.7)
    S(cv, rect(0.11, 0.73, 0.27, 0.78), '#8a8478', bv=0.006, gl=0.3, sh=0.35)              # the black stele on its base
    st = union(rect(0.15, 0.30, 0.23, 0.74), ell(0.19, 0.30, 0.04, 0.035))
    S(cv, st, hgrad('#4a4a52', '#0e0e12', 0.15, 0.23), bv=0.012, gl=0.8, sh=0.4)
    D(cv, union(rect(0.16, 0.30, 0.22, 0.40), ell(0.19, 0.30, 0.03, 0.025)), '#26262c', gl=0.5)
    P = figure(cv, 0.33, 0.94, 0.34, d=-1, pose='offer', coat='#e8dcc0', robe='#d8c8a0', skin=SKINS[2], hat='skull', hatc='#6a4a2a')   # the scribe
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.035, hy - 0.04, hx + 0.005, hy + 0.01, 0.008), '#b8885a', bv=0.006, gl=0.3, sh=0.3)
    for (x, b, s, d_) in ((0.50, 0.90, 0.30, 1), (0.88, 0.86, 0.26, -1)):                 # farmers with hoes
        P = figure(cv, x, b, s, d=d_, pose='work', coat=SKINS[2], legs=SKINS[2], skin=SKINS[2], hat='hair')
        S(cv, poly([(P['p'][0] - s * 0.09, P['p'][1] - s * 0.02), (P['p'][0] + s * 0.09, P['p'][1] - s * 0.02), (P['p'][0] + s * 0.11, P['p'][1] + s * 0.16),
                    (P['p'][0] - s * 0.11, P['p'][1] + s * 0.16)]), '#e8e0cc', bv=0.006, sh=0.1)   # linen kilt
        tool(cv, P, 'hoe', s, d=d_)


@event('river', 'ancient', tod='noon', horizon=0.40, ground='#c8a868', clouds=0.15)
def hz_ke_height_of_the_flood(cv):
    water(cv, band(0.40, 1.02), '#a8906a', '#6a5236', 0.40, 1.0, n=20, a=0.3)            # the brown Nile in flood
    S(cv, band(0.38, 0.42), '#d8c08a', bv=0.004, sh=0.1, ol=0.3)                         # far bank
    for x in (0.50, 0.58, 0.66, 0.90, 1.0, 1.15):
        palm_tree(cv, x, 0.41, 0.12, lean=0.03)
    hull = poly([(0.66, 0.52), (0.92, 0.52), (0.96, 0.49), (0.88, 0.555), (0.70, 0.555), (0.62, 0.49)])  # a Nile boat, square sail
    S(cv, hull, '#7a5432', bv=0.006, gl=0.3, sh=0.2)
    thin(cv, line([(0.79, 0.52), (0.79, 0.30)], 0.006), '#4a3020')
    S(cv, rect(0.72, 0.31, 0.86, 0.45), '#f0e8d4', bv=0.008, gl=0.3, sh=0.2)
    thin(cv, union(line([(0.71, 0.31), (0.87, 0.31)], 0.005), line([(0.71, 0.45), (0.87, 0.45)], 0.005)), '#4a3020')
    sand = '#e0b868'
    wall = poly([(XL, 0.04), (0.30, 0.04), (0.30, 1.02), (XL, 1.02)])                       # the high side wall, its notches
    S(cv, wall, hgrad(lighten(sand, 0.1), darken(sand, 0.15), 0.0, 0.30), bv=0.012, gl=0.2, sh=0.45)
    courses(cv, wall, 0.04, 1.0, 0.06, darken(sand, 0.4), a=0.45, x0=XL, x1=0.30)
    cv.over('#4a3418', lines([((0.30 - (0.07 if k % 4 == 0 else 0.035), 0.20 + 0.05 * k), (0.30, 0.20 + 0.05 * k)) for k in range(16)], 0.006) * 0.9)
    back = rect(0.30, 0.22, 0.60, 0.82)
    S(cv, back, vgrad(darken(sand, 0.05), darken(sand, 0.3), 0.22, 0.82), bv=0.01, gl=0.15, sh=0.3)
    courses(cv, back, 0.22, 0.82, 0.06, darken(sand, 0.45), a=0.35, x0=0.30, x1=0.60)
    for i in range(9):                                                                     # the stairway down to the water
        y = 0.30 + i * 0.058
        x0 = 0.30 + i * 0.030
        S(cv, rect(x0, y, 0.58, y + 0.058), darken(sand, 0.28), bv=0.004, gl=0.1, sh=0.35)
        D(cv, rect(x0, y, 0.58, y + 0.014), lighten(sand, 0.2), gl=0.3)
    water(cv, rect(0.30, 0.84, XR, 1.02), '#9a8460', '#5a4630', 0.84, 1.0, n=8, a=0.3)
    P = figure(cv, 0.60, 0.826, 0.30, d=1, pose='hold', coat='#f4f2ea', robe='#f0ece2', skin=SKINS[3], hat='none')   # the priest and his rod
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy - 0.06), (hx + 0.02, 0.97)], 0.008), '#c8a060')
    cv.over('#4a3418', lines([((hx + 0.003 * k / 3, hy + 0.05 * k), (hx + 0.012 + 0.003 * k / 3, hy + 0.05 * k)) for k in range(6)], 0.004))


@event('desert', 'ancient', tod='noon', horizon=0.46, clouds=0.0)
def hz_ke_when_the_great_dam_broke(cv):
    cv.over(vgrad('#f2f0ea', '#e6e0d2', 0.0, 0.46), band(-1, 0.46))                      # a white sky
    ridge(cv, [(XL, 0.40), (0.10, 0.31), (0.30, 0.36), (0.55, 0.28), (0.80, 0.34), (XR, 0.32)], '#c8b490', '#a8946c', y_bottom=0.48)
    cv.over(vgrad('#e2c88e', '#c8a062', 0.46, 1.0), band(0.46, 1.02))
    bed = poly([(0.36, 0.60), (0.64, 0.60), (0.92, 1.02), (0.08, 1.02)])                    # the dry riverbed running away
    cv.over('#ead8b0', blur(bed, 0.02) * 0.8)
    specks(cv, bed, 60, 0.006, '#b8a07a', 0.8)
    lime = '#e8e0cc'
    for (x0, x1, d_) in ((0.06, 0.30, 1), (0.70, 0.94, -1)):
        edge = x1 if d_ > 0 else x0
        dam = poly([(edge, 0.34), (edge + d_ * 0.04, 0.34), (edge + d_ * 0.12, 0.62), (edge, 0.66)])
        S(cv, dam, vgrad('#c8a874', '#8a6a42', 0.34, 0.66), bv=0.02, gl=0.15, sh=0.35)   # the earthen wall, torn away
        tex(cv, dam, 0.3, 40)
        T = rect(x0, 0.20, x1, 0.68)
        S(cv, T, hgrad(lighten(lime, 0.05), darken(lime, 0.25), x0, x1), bv=0.014, gl=0.25, sh=0.45)   # the cut-stone sluice tower
        courses(cv, T, 0.20, 0.68, 0.045, darken(lime, 0.5), a=0.5, x0=x0, x1=x1)
        sx = (x0 + x1) / 2 + d_ * 0.04
        D(cv, rect(sx - 0.025, 0.40, sx + 0.025, 0.68), '#3a3226', depth=-1)
    rocks(cv, scatter(cv, cv.rng, 0.36, 0.64, 0.52, 0.70, 16, 0.02, 0.045), '#cdbf9c')
    rocks(cv, scatter(cv, cv.rng, 0.20, 0.80, 0.72, 0.80, 7, 0.012, 0.025), '#cdbf9c')
    for i, x in enumerate(np.linspace(0.56, 0.98, 7)):                                     # the families leaving with their camels
        b = 0.80 + 0.12 * (x - 0.56)
        if i % 3 == 1:
            camel(cv, x, b, 0.055, d=1, col='#b88a52', legs='walk')
        else:
            P = figure(cv, x, b + 0.01, 0.13, d=1, pose='walk', coat=['#5a4a3a', '#8a3a2a', '#3a4a5a'][i % 3], legs='#3a3028', skin=SKINS[3], hat='hair')
            hx, hy = P['h']
            S(cv, ell(hx - 0.004, hy - 0.022, 0.02, 0.011), '#d8c8a0', bv=0.004, sh=0.1)


@event('interior', 'classical')
def hz_ke_tunnel_from_both_ends(cv):
    cv.fill(vgrad('#2a2420', '#120e0c', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.35, 25)
    for pts, c in (([(XL, -0.02), (0.22, 0.16), (0.22, 0.82), (XL, 1.04)], '#5a5248'), ([(XR, -0.02), (0.78, 0.16), (0.78, 0.82), (XR, 1.04)], '#4a443c'),
                   ([(XL, -0.02), (XR, -0.02), (0.78, 0.16), (0.22, 0.16)], '#3a342e'), ([(0.22, 0.82), (0.78, 0.82), (XR, 1.04), (XL, 1.04)], '#6a6052')):
        m = poly(pts)
        cv.over(c, m)
        tex(cv, m, 0.4, 30)
    face = blob([(0.24, 0.18), (0.50, 0.14), (0.76, 0.18), (0.80, 0.50), (0.76, 0.82), (0.24, 0.82), (0.20, 0.50)])
    S(cv, face, rgrad(0.5, 0.45, 0.40, '#b8b0a0', '#4a443a'), bv=0.04, gl=0.2, sh=0.5)  # the last thin wall of rock
    tex(cv, face, 0.3, 40)
    hole = blobm(0.53, 0.42, 0.055, 0.05, cv.rng, 0.3, 8)
    S(cv, hole, '#ffe0a0', bv=0.006, gl=0.2, sh=0, ol=0.6)
    cv.glow(hole, '#ff9a3a', 0.12, 1.0)
    cv.add('#ffb860', blur(poly([(0.53, 0.42), (0.30, 0.86), (0.62, 0.90)]), 0.04) * 0.22)
    S(cv, poly([(0.47, 0.82), (0.53, 0.82), (0.60, 1.04), (0.40, 1.04)]), '#2a241e', bv=0.006, sh=0, ol=0.4, depth=-1)   # the water channel
    cv.add('#a8c0c8', line([(0.50, 0.84), (0.50, 1.02)], 0.006) * 0.4)
    oil_lamp(cv, 0.10, 0.60, 0.03)
    oil_lamp(cv, 0.84, 0.86, 0.03)
    P = figure(cv, 0.32, 0.96, 0.50, d=1, pose='work', coat='#8a6a4a', legs='#5a4636', skin=SKINS[2], hat='hair')   # the diggers
    tool(cv, P, 'pick', 0.50, d=1)
    P = figure(cv, 0.72, 0.97, 0.46, d=-1, pose='raise', coat='#a8846a', legs='#5a4636', skin=SKINS[3], hat='hair', hatc='#4a3020')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx - 0.02, hy - 0.12)], 0.012), '#6a4a2a')
    S(cv, curve([(hx - 0.09, hy - 0.08), (hx - 0.02, hy - 0.13), (hx + 0.05, hy - 0.09)], 0.016), '#8a8e96', bv=0.003, gl=0.5, sh=0.2)
    lightpool(cv, 0.53, 0.42, 0.40, '#ff9a3a', 0.25)


@event('sea', 'classical', tod='day', horizon=0.40, water='#2a7ab8')
def hz_ke_king_who_cut_the_isthmus(cv):
    athos = poly([(0.56, 0.42), (0.74, 0.14), (0.80, 0.06), (0.86, 0.10), (XR, 0.30), (XR, 0.42)])
    S(cv, athos, vgrad('#4a7a4a', '#1e4a2a', 0.06, 0.42), bv=0.02, gl=0.15, sh=0.2)
    tex(cv, athos, 0.35, 50)
    cv.over('#d8d8d0', poly([(0.76, 0.12), (0.80, 0.06), (0.85, 0.10), (0.81, 0.13)]) * 0.9)
    land = poly([(0.10, 0.42), (0.92, 0.42), (XR, 0.56), (XR, 1.02), (XL, 1.02), (XL, 0.56)])
    S(cv, land, vgrad('#8ab04a', '#5a8a34', 0.42, 1.0), bv=0.01, gl=0.1, sh=0.2)
    tex(cv, land, 0.25, 40)
    L = poly([(0.02, 1.02), (0.46, 0.42), (0.49, 0.42), (0.34, 1.02)])                     # the cut: sloping banks, water in the bottom
    R = poly([(0.98, 1.02), (0.54, 0.42), (0.51, 0.42), (0.66, 1.02)])
    S(cv, L, vgrad('#9a6a3a', '#6a4424', 0.42, 1.0), bv=0.01, gl=0.15, sh=0.3)
    S(cv, R, vgrad('#c8925a', '#a0703e', 0.42, 1.0), bv=0.01, gl=0.15, sh=0.3)
    water(cv, poly([(0.34, 1.02), (0.49, 0.42), (0.51, 0.42), (0.66, 1.02)]), '#4a9ad0', '#2a6aa0', 0.42, 1.0, n=6)
    for t in (0.30, 0.55, 0.80):                                                          # timber stages up both banks
        y = 0.42 + 0.60 * t
        for (xo, xi) in ((0.46 - 0.44 * t, 0.49 - 0.15 * t), (0.54 + 0.44 * t, 0.51 + 0.15 * t)):
            a, b = xo + (xi - xo) * 0.30, xo + (xi - xo) * 0.62
            S(cv, rect(min(a, b), y - 0.008, max(a, b), y + 0.006), '#c8a070', bv=0.003, sh=0.3, ol=0.4)
            for k, x in enumerate((a, b)):
                s = 0.06 + 0.16 * t
                P = figure(cv, x, y - 0.006, s, d=1 if xo < 0.5 else -1, pose='raise' if k == 0 else 'carry',
                           coat=['#e8dcc0', '#8a3a2a', '#3a5a7a', '#c8a060'][(int(t * 10) + k) % 4], legs=SKINS[2], skin=SKINS[2], hat='hair')
                hx, hy = P['a1'][1]
                basket(cv, hx, hy + s * 0.02, s * 0.20, s * 0.14, heap='#8a6a44')
    galley_ship(cv, 0.42, 0.405, 0.16, d=1, sail='#e8dcc0', oars=True)


@event('country', 'classical', tod='day', horizon=0.42, ground='#7aa84a')
def hz_ke_spy_who_built_a_canal(cv):
    m = ridge(cv, [(XL, 0.28), (0.10, 0.16), (0.30, 0.22), (0.50, 0.12), (0.75, 0.20), (XR, 0.15)], '#e4c47c', '#c09a58', y_bottom=0.44)
    cv.over('#a87a40', lines([((x, 0.12), (x + 0.01, 0.44)) for x in np.arange(XL, XR, 0.035)], 0.004) * m * 0.4)
    cv.over('#f0d898', lines([((XL, y), (XR, y)) for y in np.arange(0.24, 0.44, 0.04)], 0.004) * m * 0.5)
    S(cv, band(0.485, 0.51), '#c8a464', bv=0.006, sh=0.2)
    water(cv, band(0.51, 0.59), '#b09a6e', '#8a7650', 0.51, 0.59, n=10)                   # the wide muddy canal
    S(cv, band(0.59, 0.625), '#c8a464', bv=0.006, gl=0.2, sh=0.3)
    for i, x in enumerate((0.06, 0.20, 0.34, 0.62, 0.80)):                                 # diggers carrying earth on shoulder poles
        P = figure(cv, x, 0.49, 0.13, d=1, pose='walk', coat='#8a6a44', legs='#6a5034', skin=SKINS[2], hat='bun')
        shoulder_pole(cv, P, 0.13)
    figure(cv, 0.40, 0.98, 0.42, d=1, pose='stand', coat='#3a4a5a', robe='#4a5a6a', skin=SKINS[1], hat='bun', hatc='#1a1a1a')   # the engineer
    lac = '#2a1c16'
    P = figure(cv, 0.64, 0.98, 0.44, d=-1, pose='point', coat=lac, legs='#3a2a20', skin=SKINS[1], hat='bun', hatc='#1a1410')   # the official
    cv.over('#8a2a1e', lines([((0.60, y), (0.68, y)) for y in np.arange(0.68, 0.80, 0.025)], 0.004) * 0.9)
    for x in (0.80, 0.92):
        P = figure(cv, x, 0.97, 0.40, d=-1, pose='hold', coat='#3a2a22', legs='#3a2a20', skin=SKINS[1], hat='kettle', hatc='#2a2a2a')
        hx, hy = P['a1'][1]
        thin(cv, line([(hx, hy + 0.12), (hx - 0.03, hy - 0.30)], 0.007), '#6a4a2a')
        S(cv, poly([(hx - 0.03, hy - 0.30), (hx - 0.07, hy - 0.29), (hx - 0.035, hy - 0.36)]), '#a8acb4', bv=0.003, gl=0.5, sh=0.1)


@event('mountain', 'classical', tod='day', horizon=0.38, ground='#8a7a5a')
def hz_ke_emperor_drains_a_lake(cv):
    ridge(cv, [(XL, 0.32), (0.15, 0.22), (0.40, 0.28), (0.60, 0.20), (0.85, 0.26), (XR, 0.24)], '#a8865e', '#7a6040', y_bottom=0.46)
    water(cv, band(0.42, 1.02), '#5aa0a0', '#2a6a78', 0.42, 1.0, n=22)                    # the lake, right up to us
    galley_ship(cv, 0.46, 0.53, 0.24, d=1, sail='#e0d4b8')
    galley_ship(cv, 0.76, 0.47, 0.16, d=-1, sail='#a83028')
    bank = poly([(0.60, 0.74), (XR, 0.64), (XR, 1.02), (0.70, 1.02)])
    S(cv, bank, vgrad('#8a9a52', '#5a6a34', 0.62, 1.0), bv=0.01, sh=0.3)
    stand = poly([(0.66, 0.72), (0.98, 0.66), (0.98, 0.84), (0.68, 0.88)])               # the wooden stand, purple awnings
    S(cv, stand, vgrad('#b08a5a', '#6a4a2a', 0.66, 0.88), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#5a3a1e', lines([((0.66, 0.76 + 0.03 * k), (0.98, 0.70 + 0.03 * k)) for k in range(4)], 0.004) * stand * 0.7)
    for k in range(4):
        x = 0.68 + 0.08 * k
        y = 0.715 - 0.015 * k
        thin(cv, line([(x, y), (x, y - 0.12)], 0.006), '#5a3a1e')
        S(cv, poly([(x - 0.004, y - 0.12), (x + 0.08, y - 0.135), (x + 0.085, y - 0.10), (x, y - 0.085)]), '#6a2a6a' if k % 2 == 0 else '#8a3a8a', bv=0.004, gl=0.3, sh=0.2)
    rockf = poly([(XL, 0.48), (0.10, 0.50), (0.26, 0.58), (0.30, 0.98), (XL, 1.02)])     # the hillside the tunnel enters
    S(cv, rockf, vgrad('#8a8478', '#5a554c', 0.48, 1.0), bv=0.02, gl=0.15, sh=0.3)
    tex(cv, rockf, 0.3, 40)
    portal = union(rect(0.06, 0.62, 0.26, 0.90), ell(0.16, 0.62, 0.10, 0.08))
    S(cv, portal, '#c8c0b0', bv=0.012, gl=0.3, sh=0.4)
    courses(cv, portal, 0.54, 0.90, 0.04, '#7a7266', a=0.6, x0=0.06, x1=0.26)
    D(cv, union(rect(0.10, 0.66, 0.22, 0.90), ell(0.16, 0.66, 0.06, 0.05)), '#14120e', depth=-1)
    surge = poly([(0.18, 0.74), (0.40, 0.70), (0.66, 0.78), (0.70, 1.02), (0.14, 1.02), (0.12, 0.88)])
    rapids(cv, blur(surge, 0.03), '#a8946c', '#6a5638', 0.70, 1.0, scale=16, thr=0.50)       # the muddy wave bursting out over the lake
    foam(cv, union(blobm(0.17, 0.86, 0.06, 0.05, cv.rng, 0.4, 9), blobm(0.30, 0.80, 0.06, 0.04, cv.rng, 0.4, 9)), a=0.9, soft=0.01)
    for k, r in enumerate((0.12, 0.24, 0.36)):
        foam(cv, arc(0.16, 0.88, r * 1.3, r * 0.6, 290, 360, 0.010) * blur(surge, 0.03), a=0.8, soft=0.004)
    foam(cv, curve([(0.46, 0.72), (0.58, 0.74), (0.66, 0.78)], 0.02), a=0.85, soft=0.008)
    specks(cv, ell(0.64, 0.72, 0.06, 0.05), 40, 0.006, '#ffffff', 0.85)



@event('meadow', 'medieval', tod='storm', horizon=0.40, ground='#6a8a4a', clouds=0.6)
def hz_ke_kings_ditch(cv):
    hill = blob([(0.60, 0.44), (0.78, 0.36), (0.96, 0.38), (XR, 0.44)])
    S(cv, union(hill, band(0.43, 0.46) * rect(0.58, 0, XR, 1)), '#6a8a4a', bv=0.01, sh=0.1, ol=0.2)
    trench = poly([(XL, 0.86), (0.84, 0.44), (0.90, 0.45), (0.46, 1.02), (XL, 1.02)])
    bed = poly([(XL, 0.92), (0.85, 0.445), (0.88, 0.45), (0.36, 1.02), (XL, 1.02)])
    S(cv, trench, vgrad('#8a6a44', '#5a4028', 0.44, 1.0), bv=0.02, gl=0.15, sh=0.35)
    water(cv, bed, '#8a7a5a', '#5a4a34', 0.44, 1.0, n=10, a=0.3)
    for (x, y, r) in ((0.10, 0.84, 0.05), (0.28, 0.74, 0.04), (0.48, 0.63, 0.035), (0.64, 0.55, 0.025), (0.36, 0.90, 0.05), (0.56, 0.74, 0.04)):
        S(cv, blobm(x, y, r * 1.4, r * 0.6, cv.rng, 0.3, 8), '#7a5a38', bv=0.02, gl=0.2, sh=0.2)    # banks slumping back in
    tufts(cv, cv.rng, XL, XR, 0.46, 1.0, 60, 0.03, '#4a6a34', w=0.004)
    coats = ['#6a5a44', '#4a4a3a', '#7a6a50', '#5a4a3a']
    for i, (x, b, s, d_) in enumerate(((0.08, 0.80, 0.22, 1), (0.22, 0.72, 0.19, 1), (0.40, 0.62, 0.15, 1), (0.56, 0.54, 0.12, 1),
                                       (0.62, 0.92, 0.26, -1), (0.80, 0.80, 0.22, -1), (0.92, 0.70, 0.18, -1))):
        P = figure(cv, x, b, s, d=d_, pose='work', coat=coats[i % 4], legs='#3a3428', skin=SKINS[1], hat='hood' if i % 2 else 'hair', hatc='#5a4a3a')
        tool(cv, P, 'spade', s, d=d_)
    mounted(cv, 0.84, 0.40, 0.18, mount='horse', d=-1, mcol='#e8e4dc', coat='#a82a24', head='hair', cape='#b02a24')
    rain(cv, 240, 0.35)


@event('mountain', 'medieval', tod='day', horizon=0.30, ground='#4a9a3a', clouds=0.4)
def hz_ke_water_temples(cv):
    cv.over(vgrad('#e4ecf0', '#f6f8f6', 0.0, 0.30), band(-1, 0.31))
    S(cv, poly([(0.40, 0.31), (0.62, 0.08), (0.70, 0.08), (0.96, 0.31)]), vgrad('#8a98a8', '#a8b4bc', 0.08, 0.31), bv=0.01, sh=0, ol=0.2)   # the volcano
    for k in range(9):                                                                    # the terraces, flooded and bare left, young rice right
        y = 0.30 + k * 0.08
        top = [(x, y - 0.10 * ((x - 0.5) / 0.75) ** 2) for x in np.linspace(XL, XR, 24)]
        m = poly(top + [(XR, 1.04), (XL, 1.04)])
        left = m * np.clip((0.50 - XN) / 0.01, 0, 1)
        S(cv, m * np.clip((XN - 0.50) / 0.01, 0, 1), vgrad('#7ad04a', '#3a8a2a', y - 0.05, y + 0.08), bv=0.006, gl=0.1, sh=0.25, ol=0.3)
        cv.over(vgrad('#c8d8e2', '#8aa0ac', y - 0.05, y + 0.08), left)
        cv.add('#ffffff', curve([(x, yy + 0.02) for (x, yy) in top[2:12:3]], 0.004) * left * 0.5)
        S(cv, line(top, 0.012) * np.clip((0.50 - XN) / 0.01, 0, 1), '#8a6a44', bv=0.004, gl=0.2, sh=0.15, ol=0.35)
        cv.over('#5a4a30', line(top, 0.006) * 0.6)
        if k % 2 == 0:
            cv.over('#2e6a1e', lines([((x, y + 0.01), (x, y + 0.05)) for x in np.arange(0.52, XR, 0.02)], 0.003) * m * 0.4)
    S(cv, line([(0.50, 0.30), (0.50, 0.50)], 0.018), '#5ab0d8', bv=0.004, gl=0.5, sh=0.1, ol=0.4)     # the canal and its split
    S(cv, union(curve([(0.50, 0.62), (0.34, 0.66), (0.10, 0.70)], 0.014), curve([(0.50, 0.62), (0.66, 0.66), (0.92, 0.70)], 0.014)), '#5ab0d8', bv=0.004, gl=0.5, sh=0.1, ol=0.4)
    S(cv, rect(0.40, 0.52, 0.60, 0.64), vgrad('#3a3a40', '#1a1a1e', 0.52, 0.64), bv=0.008, gl=0.3, sh=0.4)     # the shrine of black stone
    for i, (y, w) in enumerate(((0.52, 0.12), (0.46, 0.095), (0.41, 0.07))):
        if i:
            S(cv, rect(0.495, y, 0.505, y + 0.05), '#3a2a1e', bv=0.002, sh=0.1)
        S(cv, poly([(0.50 - w, y), (0.50 - w * 0.4, y - 0.04), (0.50 + w * 0.4, y - 0.04), (0.50 + w, y)]), '#2a2420', bv=0.008, gl=0.2, sh=0.35)
    S(cv, rect(0.47, 0.56, 0.53, 0.64), '#c8a050', bv=0.004, gl=0.4, sh=0.1)
    for (x, b, s, d_) in ((0.74, 0.90, 0.30, -1), (0.88, 0.80, 0.24, -1), (0.18, 0.92, 0.28, 1)):
        P = figure(cv, x, b, s, d=d_, pose='work', coat='#e8e0cc' if x > 0.5 else '#4a5a6a', legs='#3a3a3a', skin=SKINS[3], hat='conical', hatc='#d8b870')


@event('meadow', 'medieval', tod='day', horizon=0.40, ground='#7ab04a', clouds=0.35)
def hz_ke_salt_canal(cv):
    church(cv, 0.84, 0.42, 0.26, wall='#a8503a', roof='#3a4048', d=-1)
    S(cv, band(0.535, 0.56), '#6a9a3a', bv=0.004, sh=0.1, ol=0.3)
    water(cv, band(0.56, 0.68), '#7aa8c8', '#4a7898', 0.56, 0.68, n=10)                  # the narrow canal
    cv.over('#8ab8d8', rect(0.68, 0.56, XR, 0.66) * 0.5)                                  # the pound held back above the lock
    S(cv, union(rect(0.66, 0.52, 0.70, 0.70), rect(0.80, 0.52, 0.84, 0.70)), '#6a4a2a', bv=0.006, gl=0.3, sh=0.4)   # the flash lock: posts and boards
    S(cv, rect(0.70, 0.56, 0.80, 0.68), '#8a6238', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#4a2e18', lines([((0.70, y), (0.80, y)) for y in np.arange(0.58, 0.68, 0.02)], 0.004) * 0.8)
    S(cv, rect(0.64, 0.50, 0.86, 0.53), '#5a3a20', bv=0.004, sh=0.3)
    foam(cv, ell(0.75, 0.69, 0.06, 0.012), a=0.6)
    S(cv, band(0.68, 0.74), vgrad('#a88a5a', '#7a6040', 0.68, 0.74), bv=0.006, gl=0.2, sh=0.3)   # the towpath
    for (x, L) in ((0.40, 0.30), (0.08, 0.26)):                                            # flat barges heaped with salt
        S(cv, poly([(x - L / 2, 0.615), (x + L / 2, 0.615), (x + L / 2 - 0.02, 0.655), (x - L / 2 + 0.02, 0.655)]), '#3a2a1e', bv=0.006, gl=0.3, sh=0.2)
        for t in np.linspace(0, 1, 7):
            sx = x - L * 0.38 + L * 0.76 * t
            S(cv, rrect(sx - 0.02, 0.585, sx + 0.02, 0.617, 0.012), '#ece6d6', bv=0.008, gl=0.3, sh=0.2, ol=0.4)
        for t in np.linspace(0.08, 0.92, 6):
            sx = x - L * 0.38 + L * 0.76 * t
            S(cv, rrect(sx - 0.018, 0.562, sx + 0.018, 0.592, 0.012), '#f6f2e8', bv=0.008, gl=0.3, sh=0.2, ol=0.4)
    for i, x in enumerate((0.60, 0.70, 0.80)):                                             # men hauling on the towpath
        P = figure(cv, x, 0.74, 0.20, d=1, pose='brace', coat=['#6a5a44', '#8a3a2a', '#4a5a6a'][i], legs='#3a3428', skin=SKINS[1], hat='hood' if i == 1 else 'hair', hatc='#6a5a44')
    cv.over('#4a3a2a', line([(0.55, 0.605), (0.82, 0.64)], 0.004) * 0.9)
    tufts(cv, cv.rng, XL, XR, 0.76, 1.0, 50, 0.035, '#4a7a2a', w=0.004)


@event('sea', 'medieval', tod='dawn', horizon=0.44, water='#6a7a84')
def hz_ke_st_elizabeths_flood(cv):
    cv.over(vgrad('#4a525e', '#c8a8a0', 0.0, 0.44), band(-1, 0.44))                      # grey dawn after the storm
    cv.over('#8a96a0', np.clip(noise(cv.rng, 4, 3) - 0.45, 0, 1) * band(-1, 0.40) * 1.2)
    water(cv, band(0.44, 0.52), '#7a8a94', '#5a6a74', 0.44, 0.52, n=8, a=0.4)            # the sea beyond the dike
    water(cv, band(0.52, 1.02), '#9a8a6a', '#5a4a34', 0.52, 1.0, n=24, a=0.3)            # the drowned polder
    cv.add('#e8c8b8', blur(poly([(0.60, 0.52), (0.80, 0.52), (0.70, 1.0), (0.50, 1.0)]), 0.04) * 0.12)
    for (x0, x1) in ((XL, 0.30), (0.42, XR)):                                              # the dike, broken
        y0, y1 = 0.62 - 0.08 * (x0 - XL) / (XR - XL), 0.62 - 0.08 * (x1 - XL) / (XR - XL)
        m = poly([(x0, y0 - 0.06), (x1, y1 - 0.06), (x1, y1 + 0.02), (x0, y0 + 0.02)])
        S(cv, m, vgrad('#6a9a4a', '#3a5a2a', y1 - 0.06, y0 + 0.02), bv=0.012, gl=0.2, sh=0.3)
    gap = poly([(0.30, 0.52), (0.42, 0.51), (0.46, 0.66), (0.26, 0.68)])
    S(cv, gap, vgrad('#8a9aa4', '#6a5a44', 0.52, 0.68), bv=0.01, gl=0.4, sh=0, ol=0.2)
    foam(cv, union(poly([(0.30, 0.55), (0.42, 0.54), (0.44, 0.62), (0.28, 0.63)]), ell(0.36, 0.66, 0.12, 0.03)), a=0.85, soft=0.012)
    cv.add('#ffffff', lines([((0.31 + 0.025 * k, 0.55), (0.30 + 0.03 * k, 0.66)) for k in range(5)], 0.004) * 0.6)
    church(cv, 0.68, 0.64, 0.30, wall='#8a5040', roof='#3a3a44', nave=False)              # a church tower standing out of the water
    S(cv, poly([(0.73, 0.64), (0.78, 0.60), (0.88, 0.60), (0.88, 0.64)]), '#4a4048', bv=0.006, sh=0.2)   # the nave's drowned roof
    for (x, w) in ((0.52, 0.06), (0.92, 0.07), (0.16, 0.05)):
        S(cv, poly([(x - w, 0.70), (x, 0.66), (x + w, 0.70)]), '#5a4a48', bv=0.006, gl=0.2, sh=0.2)
    for (x, ang) in ((0.10, -30), (0.24, 18)):                                             # broken pollard willows
        S(cv, taper([(x, 0.96), (x + 0.06 * math.sin(math.radians(ang)), 0.82)], 0.035, 0.028), '#4a3a2a', bv=0.006, sh=0.2)
        S(cv, lines([((x + 0.06 * math.sin(math.radians(ang)), 0.82), (x + 0.06 * math.sin(math.radians(ang)) + dx, 0.82 - 0.08)) for dx in (-0.04, 0.0, 0.03)], 0.006), '#5a4a34', bv=0.002, sh=0.1)
    reeds(cv, 0.70, XR, 1.0, 0.16, 50, col='#7a7a4a')


@event('town', 'renaissance', tod='day', horizon=0.38)
def hz_ke_mitre_gate(cv):
    brick = '#b0603e'
    water(cv, poly([(0.38, 0.38), (0.62, 0.38), (0.60, 0.46), (0.40, 0.46)]), '#8ab8a8', '#6a9a88', 0.38, 0.46, n=3)   # the upper level
    for (top, face) in (([(XL, 0.38), (0.38, 0.38), (0.18, 1.02), (XL, 1.02)], [(0.38, 0.38), (0.42, 0.44), (0.30, 1.02), (0.18, 1.02)]),
                        ([(0.62, 0.38), (XR, 0.38), (XR, 1.02), (0.82, 1.02)], [(0.62, 0.38), (0.58, 0.44), (0.70, 1.02), (0.82, 1.02)])):
        S(cv, poly(top), vgrad('#c8b8a0', '#a89880', 0.38, 1.0), bv=0.01, gl=0.2, sh=0.3)
        S(cv, poly(face), vgrad(darken(brick, 0.1), darken(brick, 0.35), 0.38, 1.0), bv=0.008, gl=0.2, sh=0.3)
        courses(cv, poly(face), 0.38, 1.02, 0.025, '#5a2a18', a=0.4, joints=False)
    water(cv, poly([(0.42, 0.62), (0.58, 0.62), (0.70, 1.02), (0.30, 1.02)]), '#5a8a70', '#2a5a44', 0.62, 1.0, n=8)   # the chamber below
    oak = '#4a3220'
    for (hx, ax) in ((0.385, 0.50), (0.615, 0.50)):                                       # the two leaves meeting at an angle
        lf = poly([(hx, 0.47), (ax, 0.42), (ax, 0.60), (hx, 0.66)])
        S(cv, lf, hgrad(lighten(oak, 0.15), darken(oak, 0.2), min(hx, ax), max(hx, ax)), bv=0.008, gl=0.3, sh=0.35)
        cv.over('#7a5a3a', lines([((hx, 0.47 + 0.05 * k), (ax, 0.42 + 0.045 * k)) for k in range(1, 4)], 0.006) * lf * 0.8)
        thin(cv, line([(hx, 0.465), (hx - (0.26 if hx < 0.5 else -0.26), 0.44)], 0.012), '#5a3a22')      # balance beams
    hatch = rect(0.425, 0.52, 0.455, 0.555)
    D(cv, hatch, '#1a120a', depth=-1)
    foam(cv, union(poly([(0.43, 0.545), (0.45, 0.545), (0.47, 0.64), (0.42, 0.64)]), ell(0.445, 0.645, 0.04, 0.012)), a=0.85, soft=0.006)
    S(cv, poly([(0.36, 0.78), (0.64, 0.78), (0.62, 0.90), (0.38, 0.90)]), '#3a2a1e', bv=0.008, gl=0.3, sh=0.3)   # the barge with marble
    for (x0, y0, x1, y1) in ((0.39, 0.72, 0.47, 0.78), (0.48, 0.70, 0.58, 0.78), (0.58, 0.73, 0.62, 0.78), (0.43, 0.67, 0.52, 0.72)):
        S(cv, rect(x0, y0, x1, y1), vgrad('#ffffff', '#d8d8d4', y0, y1), bv=0.006, gl=0.4, sh=0.3)
    P = figure(cv, 0.14, 0.80, 0.40, d=1, pose='offer', coat='#3a4a6a', legs='#2a2a34', skin=SKINS[1], hat='beret', hatc='#b02a24')   # the man with the drawing
    hx, hy = P['a1'][1]
    sheet = poly([(hx - 0.03, hy - 0.11), (hx + 0.09, hy - 0.12), (hx + 0.10, hy + 0.01), (hx - 0.02, hy + 0.02)])
    S(cv, sheet, '#f2ead6', bv=0.004, gl=0.2, sh=0.3)
    # art fix r12: the sketch (a box, its diagonal and an upright) read as the letter N - now the two gate leaves drawn
    # front-on, each with its rails, the paddle hatch in one, water lines below: a picture, no letter shapes
    ink = union(*[line(pts, 0.0028) for pts in (
        [(hx - 0.003, hy - 0.085), (hx + 0.032, hy - 0.087), (hx + 0.033, hy - 0.022), (hx - 0.002, hy - 0.020), (hx - 0.003, hy - 0.085)],
        [(hx + 0.040, hy - 0.087), (hx + 0.075, hy - 0.089), (hx + 0.076, hy - 0.024), (hx + 0.041, hy - 0.022), (hx + 0.040, hy - 0.087)],
        [(hx - 0.002, hy - 0.064), (hx + 0.032, hy - 0.065)], [(hx - 0.002, hy - 0.043), (hx + 0.032, hy - 0.044)],
        [(hx + 0.041, hy - 0.066), (hx + 0.075, hy - 0.067)], [(hx + 0.041, hy - 0.045), (hx + 0.075, hy - 0.046)])])
    ink = union(ink, rect(hx + 0.008, hy - 0.040, hx + 0.022, hy - 0.028),
                curve([(hx - 0.004, hy - 0.008), (hx + 0.012, hy - 0.013), (hx + 0.028, hy - 0.008), (hx + 0.044, hy - 0.013), (hx + 0.06, hy - 0.008), (hx + 0.076, hy - 0.013)], 0.0022))
    cv.over('#6a4a2a', ink * 0.85)


@event('country', 'renaissance', tod='day', horizon=0.28, ground='#7ab04a', clouds=0.3)
def hz_ke_confine_the_current(cv):
    S(cv, band(0.30, 0.345), vgrad('#a8b060', '#8a8a48', 0.30, 0.345), bv=0.008, gl=0.2, sh=0.2)   # the far dike
    water(cv, band(0.345, 0.52), '#d8a860', '#a87838', 0.345, 0.52, n=16, col='#f8e0b0', a=0.35)   # the yellow river, high in its bed
    cv.add('#f8e0b0', lines([((XL + 0.15 * k, 0.40 + 0.03 * (k % 3)), (XL + 0.15 * k + 0.10, 0.40 + 0.03 * (k % 3))) for k in range(12)], 0.004) * 0.4)
    dike = poly([(XL, 0.52), (XR, 0.52), (XR, 0.58), (XR, 0.70), (XL, 0.70)])            # the near dike, higher than the land behind
    S(cv, dike, vgrad('#b8a868', '#7a8a44', 0.52, 0.70), bv=0.02, gl=0.15, sh=0.4)
    tex(cv, dike, 0.25, 50)
    for k in range(9):                                                                     # reed-and-rod bundles rammed into its face
        x = 0.46 + 0.05 * k
        S(cv, rrect(x - 0.022, 0.50, x + 0.022, 0.545, 0.015), '#c8aa68', bv=0.01, gl=0.3, sh=0.3)
        D(cv, ell(x - 0.016, 0.522, 0.008, 0.02), '#8a6a3a')
    for i, x in enumerate((0.56, 0.68, 0.82)):
        P = figure(cv, x, 0.52, 0.18, d=1, pose='brace', coat=['#e8dcc0', '#8a7a5a', '#c8b48a'][i], legs='#5a4a3a', skin=SKINS[2], hat='conical', hatc='#e0c070')
        hx, hy = P['a1'][1]
        thin(cv, line([(hx - 0.05, hy + 0.03), (hx + 0.05, hy - 0.02)], 0.006), '#6a4a2a')
    S(cv, band(0.70, 1.02), vgrad('#7ab04a', '#4a8a34', 0.70, 1.0), bv=0.004, sh=0.1, ol=0.2)  # the plain, lower than the river
    for (x, w) in ((0.52, 0.10), (0.66, 0.12), (0.82, 0.09), (0.96, 0.10)):                # the village below the waterline
        S(cv, rect(x - w / 2, 0.74, x + w / 2, 0.82), '#d8ccb0', bv=0.006, sh=0.3)
        S(cv, poly([(x - w * 0.62, 0.745), (x - w * 0.5, 0.72), (x + w * 0.5, 0.72), (x + w * 0.62, 0.745), (x + w * 0.45, 0.735), (x - w * 0.45, 0.735)]), '#4a4a52', bv=0.006, gl=0.3, sh=0.3)
        D(cv, rect(x - 0.012, 0.77, x + 0.012, 0.82), '#3a2a1e')
    P = figure(cv, 0.20, 0.98, 0.44, d=1, pose='offer', coat='#2a4a9a', robe='#2a4a9a', skin=SKINS[1], hat='futou', hatc='#141414')   # the official, a rolled map
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.01, hy - 0.02, hx + 0.10, hy + 0.012, 0.012), '#f0e4c0', bv=0.008, gl=0.3, sh=0.3)
    D(cv, ell(hx + 0.10, hy - 0.004, 0.008, 0.016), '#c8b890')


@event('meadow', 'renaissance', tod='day', horizon=0.56, ground='#6a7a4a', clouds=0.55)
def hz_ke_fen_tigers(cv):
    bankL = poly([(0.36, 1.02), (0.495, 0.56), (0.48, 0.56), (0.30, 1.02)])
    bankR = poly([(0.64, 1.02), (0.505, 0.56), (0.52, 0.56), (0.70, 1.02)])
    S(cv, union(bankL, bankR), '#8a9a5a', bv=0.004, sh=0.1, ol=0.2)
    water(cv, poly([(0.36, 1.02), (0.495, 0.56), (0.505, 0.56), (0.64, 1.02)]), '#2a3034', '#101416', 0.56, 1.0, n=6, a=0.3)   # the new straight cut
    S(cv, union(rect(0.445, 0.62, 0.455, 0.70), rect(0.545, 0.62, 0.555, 0.70)), '#5a4028', bv=0.003, sh=0.3)   # a wooden sluice across it
    S(cv, rect(0.44, 0.61, 0.56, 0.625), '#6a4a2e', bv=0.003, sh=0.3)
    S(cv, rect(0.455, 0.64, 0.545, 0.69), '#7a5a3a', bv=0.004, gl=0.2, sh=0.2)
    pool = blob([(XL, 0.80), (0.10, 0.78), (0.30, 0.84), (0.34, 0.98), (XL, 1.02)])
    water(cv, pool, '#3a4044', '#1a1e20', 0.78, 1.0, n=4)
    reeds(cv, XL, 0.30, 0.82, 0.30, 70, col='#7a8a5a')
    S(cv, poly([(0.02, 0.88), (0.30, 0.88), (0.27, 0.92), (0.05, 0.92)]), '#4a3a28', bv=0.006, gl=0.3, sh=0.3)   # the punt
    for (x, s, coat, hat) in ((0.10, 0.34, '#5a4a3a', 'hood'), (0.22, 0.30, '#6a6050', 'cap')):
        P = figure(cv, x, 0.885, s, d=1, pose='hold', coat=coat, legs='#3a3028', skin=SKINS[1], hat=hat, hatc='#4a3a2a')
        tool(cv, P, 'glaive', s, d=1, col='#7a5a34')
    reeds(cv, 0.0, 0.08, 0.98, 0.20, 16, col='#8a9a5a')
    for (x, d_) in ((0.70, -1), (0.88, -1)):                                               # the Adventurers' surveyors
        P = figure(cv, x, 0.98, 0.40, d=d_, pose='offer', coat='#1e1e24', legs='#2a2a30', skin=SKINS[0], hat='top', hatc='#1a1a1a')
        nx, ny = P['n']
        S(cv, ell(nx, ny + 0.008, 0.035, 0.012), '#f8f6f0', bv=0.004, gl=0.3, sh=0.1)
    S(cv, poly([(0.62, 0.70), (0.80, 0.69), (0.80, 0.77), (0.62, 0.78)]), '#f0e4c4', bv=0.006, gl=0.2, sh=0.3)    # the survey map
    cv.over('#6a5a3a', union(line([(0.63, 0.75), (0.70, 0.71), (0.79, 0.72)], 0.003), line([(0.66, 0.70), (0.68, 0.77)], 0.003), line([(0.74, 0.70), (0.75, 0.77)], 0.003)) * 0.8)
    S(cv, ell(0.80, 0.73, 0.012, 0.045), '#e0d0a8', bv=0.006, gl=0.3, sh=0.2)


if __name__ == '__main__':
    run('icons_r12_ke', ICONS, 'r12_ke', procs=4)
