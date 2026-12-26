"""Round 12 "Worldwright" - batch KE, part 2: story pictures 16-30 of staging/KE/art_KE.tsv (256 x 256, @event).
Painter r12-art-b, 2026-12-01. Helpers come from icons_r12_ke.py (part 1); same rules: the moment the story tells,
faceless figures, no text or flags, and in the disasters the water, the land and the broken work - never people in
distress.

    $env:PAINT_MODE='event'; python icons_r12_ke2.py [ids] --procs 4; Remove-Item Env:PAINT_MODE
        -> art/out/r12_ke2/event/<id>.png and the sheets art/out/r12_ke2/r12_ke2_event_N.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import tufts, blob, curve, ridge, cow
from icons_r8_units_a import lightpool
from icons_r11_wm import figure, basket, sack, blobm, tex, specks, spread_tree
from icons_r11_ea import hall
from icons_r11_pc import birch, locomotive
from icons_r11_na import tent
from icons_r12_ke import (water, rapids, foam, rain, rocks, scatter, courses, church, reeds, tool, dark_hut, XL, XR)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own pieces
def paddle_steamer(cv, cx, wl, L, d=1, hull='#f2efe6', trim='#2a2a30'):
    """A river steamboat: low white hull, two decks of cabins, a wheelhouse, two tall black stacks, a side wheel."""
    S(cv, poly([(cx - L * 0.5, wl - L * 0.05), (cx + L * 0.5, wl - L * 0.05), (cx + d * L * 0.46, wl + L * 0.02), (cx - d * L * 0.44, wl + L * 0.02)]),
      hull, bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(cx - L * 0.40, wl - L * 0.13, cx + L * 0.36, wl - L * 0.05), hull, bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(cx - L * 0.30, wl - L * 0.20, cx + L * 0.24, wl - L * 0.13), hull, bv=0.006, gl=0.3, sh=0.2)
    D(cv, union(*[rect(cx - L * 0.38 + L * 0.06 * k, wl - L * 0.115, cx - L * 0.35 + L * 0.06 * k, wl - L * 0.07) for k in range(12)]), '#4a4a52')
    S(cv, rect(cx + d * L * 0.02 - L * 0.06, wl - L * 0.27, cx + d * L * 0.02 + L * 0.06, wl - L * 0.20), hull, bv=0.004, sh=0.2)
    for k in (-0.04, 0.04):
        S(cv, rect(cx + d * L * (0.18 + k) - L * 0.018, wl - L * 0.50, cx + d * L * (0.18 + k) + L * 0.018, wl - L * 0.13), trim, bv=0.004, gl=0.4, sh=0.2)
    wheel(cv, cx - d * L * 0.08, wl - L * 0.06, L * 0.09, col='#a83a2a', spokes=10)
    S(cv, ell(cx - d * L * 0.08, wl - L * 0.08, L * 0.10, L * 0.08) * band(-9, wl - L * 0.06), hull, bv=0.006, gl=0.3, sh=0.2)
    puffs(cv, [(cx + d * L * (0.18 - 0.08 * i), wl - L * (0.56 + 0.06 * i), L * (0.04 + 0.02 * i)) for i in range(5)], col='#5a5a60', a=0.7)


def antelope(cv, x, base, s, d=1, col='#b8763a', horns=True, lying=False):
    """A small antelope in side view (s = body length); lying=True: legs folded and tied."""
    body = ell(x, base - s * (0.20 if lying else 0.45), s * 0.36, s * 0.15)
    neck = line([(x + d * s * 0.28, base - s * (0.28 if lying else 0.52)), (x + d * s * 0.42, base - s * (0.44 if lying else 0.80))], s * 0.09)
    head = ell(x + d * s * 0.47, base - s * (0.46 if lying else 0.84), s * 0.09, s * 0.06)
    if not lying:
        for k in (-0.24, -0.16, 0.18, 0.26):
            thin(cv, line([(x + d * k * s, base - s * 0.40), (x + d * k * s, base)], s * 0.05), darken(col, 0.2), sh=0.1)
    S(cv, union(body, neck, head), vgrad(lighten(col, 0.15), darken(col, 0.2), base - s * 0.9, base), bv=0.008, gl=0.3, sh=0.25)
    D(cv, ell(x, base - s * (0.14 if lying else 0.38), s * 0.30, s * 0.05), '#f0e8d8')
    if horns:
        thin(cv, curve([(x + d * s * 0.45, base - s * (0.50 if lying else 0.88)), (x + d * s * 0.40, base - s * (0.66 if lying else 1.04)), (x + d * s * 0.46, base - s * (0.76 if lying else 1.14))], s * 0.025), '#3a2a1e', sh=0)
    if lying:
        thin(cv, lines([((x - s * 0.30, base - s * 0.05), (x + s * 0.30, base - s * 0.05)), ((x - s * 0.1, base - s * 0.02), (x - s * 0.1, base - s * 0.34))], s * 0.02), '#e8d8a8', sh=0)


def antelope_tied(cv, x, base, s, d=1, col='#b8763a'):
    """art fix r12: the rescued antelope lying on its side as the rangers lift it - legs folded under it and tied with
    a soft cord, the head up with ear, eye, pale muzzle and ringed lyre horns (the old lying antelope read as a bundle)."""
    X = lambda u: x + d * u * s
    body = union(ell(X(0.0), base - s * 0.24, s * 0.34, s * 0.15), ell(X(-0.26), base - s * 0.26, s * 0.13, s * 0.14))
    neck = taper([(X(0.22), base - s * 0.28), (X(0.33), base - s * 0.42), (X(0.40), base - s * 0.55)], s * 0.13, s * 0.08)
    head = rot(ell(X(0.48), base - s * 0.58, s * 0.11, s * 0.06), 25 * d, X(0.48), base - s * 0.58)
    for (p0, p1, p2) in (((X(0.18), base - s * 0.14), (X(0.34), base - s * 0.06), (X(0.12), base - s * 0.01)),
                         ((X(0.10), base - s * 0.14), (X(0.24), base - s * 0.02), (X(0.02), base + s * 0.01)),
                         ((X(-0.22), base - s * 0.14), (X(-0.04), base - s * 0.05), (X(-0.30), base + s * 0.00)),
                         ((X(-0.30), base - s * 0.14), (X(-0.12), base - s * 0.02), (X(-0.38), base + s * 0.01))):
        S(cv, line([p0, p1, p2], s * 0.045), darken(col, 0.15), bv=0.003, gl=0.2, sh=0.2, ol=0.5)       # folded legs
        S(cv, ell(p2[0], p2[1], s * 0.03, s * 0.022), '#2a2420', bv=0.002, sh=0.1, ol=0.4)              # hooves
    S(cv, union(body, neck, head), vgrad(lighten(col, 0.18), darken(col, 0.15), base - s * 0.62, base), bv=0.008, gl=0.35, sh=0.3, ol=0.6)
    D(cv, ell(X(-0.02), base - s * 0.33, s * 0.28, s * 0.05) * body, darken(col, 0.25))                    # the darker back
    D(cv, ell(X(0.0), base - s * 0.13, s * 0.28, s * 0.045) * body, '#f4ecdc')                          # pale belly
    D(cv, ell(X(0.57), base - s * 0.535, s * 0.04, s * 0.03), '#e8e0d0')                                # muzzle
    D(cv, ell(X(0.50), base - s * 0.60, s * 0.016), '#1a1410')                                         # eye
    S(cv, rot(ell(X(0.40), base - s * 0.66, s * 0.07, s * 0.025), -35 * d, X(0.40), base - s * 0.66), lighten(col, 0.1), bv=0.003, gl=0.2, sh=0.2, ol=0.5)  # ear
    for o in (0.0, 0.035):                                                                               # ringed lyre horns
        pts = [(X(0.45 + o), base - s * 0.64), (X(0.38 + o), base - s * 0.82), (X(0.44 + o), base - s * 0.98), (X(0.40 + o), base - s * 1.06)]
        S(cv, curve(pts, s * 0.028), '#3a2a1e', bv=0.002, gl=0.3, sh=0.1, ol=0.4)
    cord = union(line([(X(0.06), base - s * 0.18), (X(0.22), base + s * 0.01)], s * 0.018),
                 line([(X(-0.30), base - s * 0.18), (X(-0.18), base + s * 0.01)], s * 0.018))
    S(cv, cord, '#e8d8a8', bv=0.002, gl=0.3, sh=0.1, ol=0.4)


def dead_tree(cv, x, base, h, col='#8a8a84'):
    segs = [((x, base), (x + h * 0.04, base - h))]
    for (t, dx) in ((0.45, -0.30), (0.60, 0.28), (0.78, -0.20), (0.88, 0.18)):
        bx, by = x + h * 0.04 * t, base - h * t
        segs.append(((bx, by), (bx + dx * h, by - h * 0.22)))
    S(cv, lines(segs, max(0.004, h * 0.035)), col, bv=0.003, gl=0.2, sh=0.15, ol=0.4)


def round_hut(cv, x, base, w, h, wall='#b8643a', thatch='#c8a058'):
    S(cv, rect(x - w / 2, base - h * 0.45, x + w / 2, base), vgrad(lighten(wall, 0.1), darken(wall, 0.2), base - h * 0.45, base), bv=0.008, sh=0.3)
    S(cv, poly([(x - w * 0.66, base - h * 0.40), (x, base - h), (x + w * 0.66, base - h * 0.40)]), vgrad(lighten(thatch, 0.1), darken(thatch, 0.2), base - h, base - h * 0.4), bv=0.01, gl=0.2, sh=0.3)
    D(cv, rect(x - w * 0.10, base - h * 0.28, x + w * 0.10, base), '#2a1a10')


def rowhouses(cv, x0, x1, base, h, n, wall='#7a4a34', trim='#e8dcc8'):
    w = (x1 - x0) / n
    for k in range(n):
        x = x0 + w * k
        hh = h * (0.94 + 0.08 * ((k * 37) % 5) / 5)
        S(cv, rect(x, base - hh, x + w, base), vgrad(lighten(wall, 0.08), darken(wall, 0.18), base - hh, base), bv=0.004, gl=0.2, sh=0.25, ol=0.4)
        S(cv, rect(x + w * 0.10, base - hh * 0.82, x + w * 0.45, base - hh * 0.15), lighten(wall, 0.05), bv=0.004, gl=0.3, sh=0.2, ol=0.35)   # the bow front
        D(cv, rects([(x + w * 0.18, base - hh * (0.75 - 0.22 * r), x + w * 0.36, base - hh * (0.62 - 0.22 * r)) for r in range(3)]
                    + [(x + w * 0.60, base - hh * (0.75 - 0.22 * r), x + w * 0.80, base - hh * (0.62 - 0.22 * r)) for r in range(3)]), '#2a2a34')
        S(cv, rect(x - 0.002, base - hh - 0.012, x + w + 0.002, base - hh), trim, bv=0.003, sh=0.1, ol=0.3)
        S(cv, rect(x + w * 0.56, base - hh * 0.14, x + w * 0.84, base), '#9a8a7a', bv=0.003, sh=0.2, ol=0.3)


def hopper(cv, cx, rail, L, heap='#b8a078'):
    S(cv, poly([(cx - L * 0.48, rail - L * 0.32), (cx + L * 0.48, rail - L * 0.32), (cx + L * 0.42, rail - L * 0.08), (cx - L * 0.42, rail - L * 0.08)]), '#4a3a30', bv=0.006, gl=0.3, sh=0.3)
    S(cv, ell(cx, rail - L * 0.32, L * 0.46, L * 0.12) * band(-9, rail - L * 0.30), heap, bv=0.012, gl=0.2, sh=0.1)
    specks(cv, ell(cx, rail - L * 0.36, L * 0.40, L * 0.08), 8, 0.004, '#8a7a5a', 0.8)
    for k in (-0.28, 0.28):
        wheel(cv, cx + k * L, rail - L * 0.06, L * 0.07, col='#2a2a2e', spokes=6)


def sail_boat(cv, x, wl, s, sail='#f0ece0', hull='#4a3a2a', d=1):
    S(cv, poly([(x - s * 0.5, wl - s * 0.06), (x + s * 0.5, wl - s * 0.06), (x + d * s * 0.40, wl + s * 0.04), (x - d * s * 0.40, wl + s * 0.04)]), hull, bv=0.004, gl=0.3, sh=0.2)
    thin(cv, line([(x, wl - s * 0.06), (x, wl - s * 0.9)], 0.004), '#3a2a1a', sh=0.1)
    S(cv, poly([(x + d * 0.004, wl - s * 0.88), (x + d * s * 0.42, wl - s * 0.14), (x + d * 0.004, wl - s * 0.14)]), sail, bv=0.004, gl=0.3, sh=0.2)


# ===================================================================================== the 15 stories of part 2
@event('country', 'renaissance', tod='day', horizon=0.30, ground='#7ab04a', clouds=0.3)
def hz_ke_seven_locks_of_rogny(cv):
    hill = poly([(XL, 0.86), (0.30, 0.66), (0.70, 0.36), (XR, 0.28), (XR, 1.02), (XL, 1.02)])
    S(cv, hill, vgrad('#8ac05a', '#4a8a34', 0.3, 1.0), bv=0.02, gl=0.1, sh=0.3)
    tex(cv, hill, 0.2, 40)
    for (x, w) in ((0.80, 0.06), (0.88, 0.07), (0.97, 0.05)):                              # the village on the hill
        S(cv, rect(x - w / 2, 0.24, x + w / 2, 0.31), '#e8dcc0', bv=0.004, sh=0.3)
        S(cv, poly([(x - w * 0.6, 0.245), (x, 0.20), (x + w * 0.6, 0.245)]), '#8a4a3a', bv=0.004, sh=0.2)
    church(cv, 0.70, 0.33, 0.22, wall='#e0d4b8', roof='#4a4a52', d=1)
    stone = '#e4dcc8'
    for k in range(6, -1, -1):                                                             # seven chambers, each opening into the next
        x0, x1 = 0.06 + k * 0.105, 0.19 + k * 0.105
        y = 0.84 - k * 0.075
        S(cv, rect(x0 - 0.012, y - 0.012, x1 + 0.012, y + 0.05), stone, bv=0.006, gl=0.2, sh=0.3)
        water(cv, rect(x0, y, x1, y + 0.04), '#7ab8a0', '#4a8a78', y, y + 0.04, n=2)
        face = rect(x0 - 0.012, y + 0.05, x1 + 0.012, y + 0.05 + 0.075)
        S(cv, face, vgrad(stone, darken(stone, 0.25), y + 0.05, y + 0.125), bv=0.006, gl=0.2, sh=0.35)
        courses(cv, face, y + 0.05, y + 0.125, 0.025, darken(stone, 0.5), a=0.45, x0=x0 - 0.012, x1=x1 + 0.012)
        S(cv, rect(x1 - 0.004, y - 0.03, x1 + 0.010, y + 0.05), '#4a3220', bv=0.003, gl=0.3, sh=0.3)          # the gate
        thin(cv, line([(x1 + 0.003, y - 0.025), (x1 + 0.06, y - 0.045)], 0.006), '#5a3a22')                 # its balance beam
    bx, by = 0.06 + 2 * 0.105, 0.84 - 2 * 0.075                                              # a barge hauled up the flight
    S(cv, poly([(bx + 0.005, by + 0.006), (bx + 0.118, by + 0.006), (bx + 0.11, by + 0.034), (bx + 0.012, by + 0.034)]), '#5a3a22', bv=0.004, gl=0.3, sh=0.2)
    S(cv, rect(bx + 0.02, by - 0.004, bx + 0.10, by + 0.008), '#e8c870', bv=0.004, sh=0.1)
    for i, x in enumerate((0.44, 0.52)):
        P = figure(cv, x, 0.67 - 0.06 * i, 0.15, d=1, pose='brace', coat=['#7a3a2a', '#4a5a7a'][i], legs='#3a3428', skin=SKINS[1], hat='hair')
    cv.over('#4a3a2a', line([(bx + 0.11, by + 0.01), (0.46, 0.60), (0.53, 0.55)], 0.003) * 0.9)
    tufts(cv, cv.rng, XL, 0.40, 0.80, 1.0, 30, 0.03, '#4a7a2a', w=0.004)


@event('meadow', 'renaissance', tod='day', horizon=0.34, ground='#6a9a48', clouds=0.4)
def hz_ke_oder_moved_east(cv):
    old = [(0.62, 0.34), (0.80, 0.40), (0.70, 0.48), (0.86, 0.56), (0.98, 0.62), (0.92, 0.72), (XR, 0.80)]
    S(cv, curve(old, 0.045), '#6aa8d0', bv=0.006, gl=0.4, sh=0.1, ol=0.35)                  # the old winding arm
    for (x, y) in ((0.92, 0.50), (1.0, 0.70)):
        S(cv, poly([(x - 0.03, y), (x, y - 0.06), (x + 0.03, y)]), '#c8a058', bv=0.006, gl=0.2, sh=0.3)       # reed huts
    S(cv, poly([(0.80, 0.57), (0.86, 0.57), (0.85, 0.585), (0.81, 0.585)]), '#4a3020', bv=0.003, sh=0.2)     # a fishing boat
    figure(cv, 0.83, 0.575, 0.06, d=1, pose='stand', coat='#5a4a3a', legs='#3a3028', hat='hair')
    reeds(cv, 0.76, XR, 0.66, 0.10, 30, col='#6a8a4a')
    a, b = (0.64, 0.44), (0.12, 1.02)                                                       # the new straight cut between fresh dikes
    for w, c in ((0.30, '#9a7a4e'), (0.17, None)):
        m = poly([(a[0] - w * 0.12, a[1]), (a[0] + w * 0.12, a[1]), (b[0] + w, b[1]), (b[0] - w, b[1])])
        if c:
            S(cv, m, vgrad('#b08a5a', '#7a5a38', a[1], b[1]), bv=0.012, gl=0.2, sh=0.3)
        else:
            water(cv, m, '#7aa4c0', '#4a7a98', a[1], b[1], n=8, a=0.35)
            cv.add('#ffffff', lines([((0.56 - 0.1 * t, 0.50 + 0.1 * t), (0.52 - 0.1 * t, 0.56 + 0.1 * t)) for t in range(4)], 0.004) * m * 0.5)
    S(cv, blobm(0.66, 0.42, 0.06, 0.03, cv.rng, 0.3, 8), '#8a6a42', bv=0.012, gl=0.2, sh=0.3)     # the last earth dam, being broken
    foam(cv, poly([(0.62, 0.42), (0.68, 0.40), (0.64, 0.50), (0.58, 0.50)]), a=0.85)
    for (x, b_) in ((0.60, 0.40), (0.72, 0.42)):
        P = figure(cv, x, b_, 0.08, d=1 if x < 0.66 else -1, pose='work', coat='#6a5a44', legs='#3a3428', skin=SKINS[1], hat='hair')
        tool(cv, P, 'spade', 0.08, d=1 if x < 0.66 else -1)
    P = figure(cv, 0.18, 0.98, 0.44, d=1, pose='point', coat='#24346a', legs='#e8e0c8', skin=SKINS[0], hat='tricorn', hatc='#1a1a1e')   # the officer in blue
    D(cv, rect(0.155, 0.80, 0.205, 0.815), '#c8a040')


@event('country', 'industrial', tod='day', horizon=0.46, ground='#7a9a5a', clouds=0.0)
def hz_ke_lake_pumped_dry(cv):
    cv.over(vgrad('#8a929c', '#c8ccd0', 0.0, 0.46), band(-1, 0.46))                      # grey Dutch sky
    cv.over('#a8aeb6', np.clip(noise(cv.rng, 4, 3) - 0.45, 0, 1) * band(-1, 0.42) * 1.2)
    water(cv, rect(0.56, 0.48, XR, 0.58), '#c8d4dc', '#9aaab4', 0.48, 0.58, n=6)          # the ring canal, higher
    for (x, s) in ((0.74, 0.12), (0.92, 0.10)):
        sail_boat(cv, x, 0.55, s, sail='#f2ece0', hull='#3a2a20')
    S(cv, poly([(0.50, 0.58), (XR, 0.58), (XR, 0.64), (0.50, 0.66)]), vgrad('#7a9a52', '#4a6a34', 0.58, 0.66), bv=0.008, gl=0.2, sh=0.3)  # ring dike
    flats = poly([(XL, 0.52), (0.50, 0.58), (0.50, 0.66), (XR, 0.66), (XR, 1.02), (XL, 1.02)])
    S(cv, flats, vgrad('#7a6a52', '#4a3e30', 0.52, 1.0), bv=0.004, sh=0.1, ol=0.2)          # the lake bed, falling dry
    water(cv, blob([(XL, 0.52), (0.30, 0.55), (0.44, 0.60), (0.20, 0.64), (XL, 0.66)]), '#c8d0d6', '#a0aab2', 0.52, 0.66, n=6)
    for (x, y, rx) in ((0.14, 0.78, 0.10), (0.40, 0.86, 0.12), (0.70, 0.80, 0.08), (0.88, 0.92, 0.10), (0.24, 0.94, 0.07)):
        water(cv, blobm(x, y, rx, rx * 0.22, cv.rng, 0.3, 8), '#c8d0d8', '#9aa6b0', y - 0.03, y + 0.03, n=2)
    brick = '#a84a34'
    puffs(cv, [(0.70 + 0.05 * i, 0.12 - 0.015 * i, 0.025 + 0.012 * i) for i in range(6)], col='#2e2e34', a=0.8)
    S(cv, poly([(0.655, 0.64), (0.67, 0.13), (0.70, 0.13), (0.715, 0.64)]), hgrad('#c0604a', '#6a2a1e', 0.655, 0.715), bv=0.006, gl=0.3, sh=0.3)   # chimney
    S(cv, rect(0.662, 0.12, 0.708, 0.14), '#5a2418', bv=0.003, sh=0.1)
    body = rect(0.30, 0.30, 0.64, 0.64)
    S(cv, body, hgrad(lighten(brick, 0.1), darken(brick, 0.25), 0.30, 0.64), bv=0.014, gl=0.25, sh=0.45)   # the castle-like engine house
    courses(cv, body, 0.30, 0.64, 0.02, '#5a2418', a=0.3, joints=False)
    tower = rect(0.40, 0.20, 0.54, 0.64)
    S(cv, tower, hgrad(lighten(brick, 0.15), darken(brick, 0.2), 0.40, 0.54), bv=0.012, gl=0.25, sh=0.35)
    S(cv, union(rect(0.39, 0.17, 0.55, 0.21), *[rect(0.39 + 0.035 * k, 0.15, 0.405 + 0.035 * k, 0.17) for k in range(5)]), '#c8b8a0', bv=0.004, gl=0.3, sh=0.2)
    S(cv, union(rect(0.29, 0.28, 0.65, 0.31), *[rect(0.29 + 0.04 * k, 0.26, 0.305 + 0.04 * k, 0.28) for k in range(9)]), '#c8b8a0', bv=0.004, gl=0.3, sh=0.2)
    for x in (0.44, 0.50):
        D(cv, union(rect(x - 0.014, 0.30, x + 0.014, 0.40), ell(x, 0.30, 0.014, 0.018)), '#e8e0c8')
    for x in (0.34, 0.60):
        D(cv, union(rect(x - 0.016, 0.42, x + 0.016, 0.56), ell(x, 0.42, 0.016, 0.02)), '#2a2a34')
    for (y, L) in ((0.34, 0.16), (0.40, 0.14), (0.46, 0.12)):                               # the great iron beams through the wall
        S(cv, poly([(0.30, y), (0.30 - L, y + 0.04), (0.30 - L, y + 0.055), (0.30, y + 0.018)]), '#2a2a30', bv=0.004, gl=0.5, sh=0.3)
        thin(cv, line([(0.30 - L + 0.01, y + 0.05), (0.30 - L + 0.01, 0.62)], 0.005), '#3a3a40')
    foam(cv, ell(0.20, 0.63, 0.08, 0.012), a=0.5)


@event('forest', 'industrial', tod='day', horizon=0.52, ground='#2a221c', clouds=0.0)
def hz_ke_post_at_holme_fen(cv):
    cv.over(vgrad('#9aa2aa', '#d0d4d6', 0.0, 0.52), band(-1, 0.52))
    cv.over('#8a9a6a', band(0.50, 0.545))                                                  # the drained fields beyond
    cv.over('#5a4a34', lines([((XL, y), (XR, y)) for y in (0.515, 0.53)], 0.003) * 0.6)
    peat = band(0.545, 1.02)
    cv.over(vgrad('#2e2620', '#14100c', 0.545, 1.0), peat)
    tex(cv, peat, 0.35, 40)
    for (x, h) in ((0.02, 0.56), (0.10, 0.48), (0.18, 0.52), (0.28, 0.40), (0.76, 0.42), (0.84, 0.50), (0.92, 0.56), (0.99, 0.46)):
        birch(cv, x, 0.60 + 0.06 * ((x * 13) % 1), h, w=0.018, lean=0.01, leaf='#c8b040')
    dip = ell(0.50, 0.84, 0.30, 0.06)
    cv.mul(blur(dip, 0.02), 0.5)                                                           # the ground sunk away round the post
    S(cv, rect(0.485, 0.18, 0.515, 0.86), hgrad('#7a8088', '#1e2024', 0.485, 0.515), bv=0.008, gl=0.6, sh=0.4)   # the iron post
    S(cv, union(rect(0.475, 0.16, 0.525, 0.185), rect(0.47, 0.84, 0.53, 0.87)), '#3a3e44', bv=0.004, gl=0.5, sh=0.3)
    S(cv, rect(0.48, 0.30, 0.52, 0.312), '#c8a040', bv=0.003, gl=0.6, sh=0.1)               # the old ground level, near the top
    P = figure(cv, 0.64, 0.88, 0.26, d=-1, pose='hold', coat='#5a5a4a', legs='#3a3428', skin=SKINS[1], hat='cap', hatc='#4a4a40')   # the farmer and his staff
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, 0.88), (hx - 0.005, 0.56)], 0.007), '#c8b07a')
    cv.over('#2a2018', lines([((hx - 0.008, 0.60 + 0.06 * k), (hx + 0.004, 0.60 + 0.06 * k)) for k in range(5)], 0.004))
    tufts(cv, cv.rng, XL, XR, 0.90, 1.0, 30, 0.03, '#4a5a34', w=0.004)


@event('harbour', 'industrial', tod='day', horizon=0.46, water='#7a8a94', clouds=0.0)
def hz_ke_filling_the_back_bay(cv):
    cv.over(vgrad('#8a929a', '#c4c8cc', 0.0, 0.46), band(-1, 0.46))
    water(cv, band(0.46, 1.02), '#8a98a2', '#5a6a76', 0.46, 1.0, n=20, a=0.3)            # the grey tidal bay
    made = poly([(0.40, 0.46), (XR, 0.44), (XR, 1.02), (0.70, 1.02), (0.48, 0.62)])
    S(cv, made, vgrad('#c8b08a', '#a08860', 0.44, 1.0), bv=0.01, gl=0.1, sh=0.3)            # new land
    rowhouses(cv, 0.50, XR, 0.52, 0.18, 6)
    puffs(cv, [(0.66 + 0.05 * i, 0.30 - 0.02 * i, 0.02 + 0.01 * i) for i in range(4)], col='#6a6a70', a=0.5)
    emb = poly([(0.06, 0.70), (0.48, 0.60), (XR, 0.60), (XR, 0.70), (0.56, 0.74), (0.10, 0.82)])
    S(cv, emb, vgrad('#d8c098', '#9a7e56', 0.6, 0.82), bv=0.012, gl=0.15, sh=0.4)         # the raw gravel embankment
    specks(cv, emb, 80, 0.004, '#8a7050', 0.7)
    cv.over('#3a3030', lines([((0.10, 0.705), (XR, 0.585)), ((0.10, 0.715), (XR, 0.595))], 0.004))      # rails
    cv.over('#5a4a3a', lines([((x, 0.712 - 0.025 * (x - 0.1) / 0.2), (x + 0.01, 0.69 - 0.025 * (x - 0.1) / 0.2)) for x in np.arange(0.12, 1.1, 0.03)], 0.003) * 0.5)
    for k in range(4):                                                                    # open cars heaped with gravel
        hopper(cv, 0.42 + 0.17 * k, 0.665 - 0.022 * k, 0.15)
    locomotive(cv, 0.24, 0.70, 0.24, d=-1, col='#222428', wheelc='#a8281e', trim='#c8a040', smoke=True)
    tip = poly([(0.02, 0.72), (0.10, 0.70), (0.12, 0.86), (-0.02, 0.88)])
    S(cv, tip, vgrad('#c8b08a', '#8a7454', 0.70, 0.88), bv=0.01, sh=0.3)                    # fill tipped into the water
    specks(cv, ell(0.05, 0.86, 0.06, 0.02), 14, 0.005, '#a89070', 0.8)
    for (x, b, d_) in ((0.06, 0.70, -1), (0.16, 0.83, -1)):
        P = figure(cv, x, b, 0.18, d=d_, pose='work', coat='#3a3a44', legs='#2a2a30', skin=SKINS[1], hat='cap', hatc='#2a2a30')
        tool(cv, P, 'spade', 0.18, d=d_)


@event('country', 'industrial', tod='storm', horizon=0.30, ground='#3a5a34', clouds=0.6)
def hz_ke_south_fork(cv):
    ridge(cv, [(XL, 0.26), (0.20, 0.20), (0.50, 0.24), (0.80, 0.18), (XR, 0.22)], '#4a6a44', '#3a5634', y_bottom=0.34)
    cv.over('#8a96a0', rect(0.26, 0.24, 0.74, 0.32) * 0.6)                                # the lake behind the dam
    for pts, c in (([(XL, 0.28), (0.14, 0.26), (0.30, 0.34), (0.44, 0.62), (0.30, 1.02), (XL, 1.02)], '#2e5a2e'),
                   ([(XR, 0.26), (0.86, 0.26), (0.70, 0.34), (0.60, 0.58), (0.86, 0.76), (XR, 0.78)], '#355e30')):
        m = blob(pts)
        S(cv, m, vgrad(lighten(c, 0.1), darken(c, 0.25), 0.26, 1.0), bv=0.02, gl=0.1, sh=0.3)
        tex(cv, m, 0.3, 40)
    # art fix r12 (the two flat green trapezoids read as slabs): the dam is a high bank of earth and rubble stone
    # seen from downstream - a sloping stony face wider at its foot, a light crest road, the lake brimming behind it -
    # torn by a deep V-shaped breach whose raw earth sides frame the torrent
    for (x0, x1, xb0, xb1, sgn) in ((0.12, 0.42, 0.04, 0.46, -1), (0.58, 0.88, 0.54, 0.96, 1)):
        face = poly([(x0, 0.30), (x1, 0.30), (xb1, 0.52), (xb0, 0.52)])
        S(cv, face, vgrad('#a8987a', '#5a4a36', 0.30, 0.52), bv=0.012, gl=0.2, sh=0.4, ol=0.7)
        tex(cv, face, 0.45, 60)
        cv.over('#4a3c2c', lines([((xb0 + (x0 - xb0) * (0.52 - y) / 0.22 + 0.01, y), (xb1 + (x1 - xb1) * (0.52 - y) / 0.22 - 0.01, y))
                                  for y in np.arange(0.335, 0.52, 0.035)], 0.003) * face * 0.45)                 # rubble courses
        S(cv, rect(x0, 0.288, x1, 0.305), '#c8b890', bv=0.003, gl=0.3, sh=0.1, ol=0.4)                       # the crest road
        gx, gb = (x1, xb1) if sgn < 0 else (x0, xb0)
        edge = poly([(gx, 0.30), (gx + sgn * 0.035, 0.30), (gb + sgn * 0.06, 0.52), (gb, 0.52)])
        S(cv, edge, vgrad('#7a5a38', '#4a3220', 0.30, 0.52), bv=0.004, gl=0.1, sh=0.2, ol=0.4)                # raw earth of the breach
    torrent = poly([(0.42, 0.31), (0.58, 0.31), (0.54, 0.52), (0.70, 0.66), (0.96, 1.02), (0.26, 1.02), (0.38, 0.66), (0.46, 0.52)])
    rapids(cv, torrent, '#8a6a44', '#4a3620', 0.31, 1.0, scale=18, thr=0.54)
    foam(cv, union(poly([(0.43, 0.30), (0.57, 0.30), (0.54, 0.52), (0.46, 0.52)]), ell(0.50, 0.54, 0.12, 0.03)), a=0.85)
    for (x, y, ang, L) in ((0.52, 0.62, 20, 0.12), (0.64, 0.82, -15, 0.18), (0.40, 0.90, 35, 0.14)):   # uprooted trees in the flood
        a = math.radians(ang)
        p, q = (x - L / 2 * math.cos(a), y + L / 2 * math.sin(a)), (x + L / 2 * math.cos(a), y - L / 2 * math.sin(a))
        S(cv, line([p, q], 0.016), '#4a3a2a', bv=0.004, gl=0.2, sh=0.2)
        S(cv, blobm(q[0], q[1], 0.03, 0.025, cv.rng, 0.4, 8), '#5a4632', bv=0.008, sh=0.2)
        S(cv, blobm(p[0], p[1], 0.045, 0.03, cv.rng, 0.4, 8), '#3a5a2a', bv=0.01, gl=0.1, sh=0.2)
    for (x, h, kind) in ((0.82, 0.09, 'spire'), (0.88, 0.06, 'stack'), (0.93, 0.10, 'spire'), (0.98, 0.07, 'stack')):   # the town far down the valley
        if kind == 'spire':
            cv.over('#4a5054', union(rect(x - 0.008, 0.76 - h, x + 0.008, 0.78), poly([(x - 0.011, 0.76 - h), (x, 0.76 - h - 0.045), (x + 0.011, 0.76 - h)])) * 0.85)
        else:
            cv.over('#4a4448', rect(x - 0.006, 0.78 - h - 0.02, x + 0.006, 0.78) * 0.85)
    cv.over('#5a5c60', rect(0.78, 0.74, XR, 0.79) * 0.8)
    rain(cv, 300, 0.4)


@event('snow', 'industrial', tod='day', horizon=0.40, ground='#e6eaec', clouds=0.2)
def hz_ke_river_that_runs_backward(cv):
    cv.over(vgrad('#b8c8d8', '#eef0f0', 0.0, 0.40), band(-1, 0.40))                      # pale winter light
    lake = poly([(XL, 0.40), (0.30, 0.40), (0.26, 0.56), (0.32, 0.72), (0.20, 1.02), (XL, 1.02)])
    water(cv, lake, '#4a8ac8', '#2a5a98', 0.40, 1.0, n=14)                                # the great blue lake
    for (x, h, kind) in ((-0.02, 0.08, 'stack'), (0.04, 0.13, 'elev'), (0.12, 0.06, 'stack'), (0.19, 0.15, 'elev'), (0.27, 0.07, 'stack'), (-0.14, 0.10, 'elev')):
        if kind == 'elev':                                                                 # the city on its shore: elevators, chimneys
            S(cv, union(rect(x - 0.03, 0.40 - h, x + 0.03, 0.40), rect(x - 0.015, 0.40 - h - 0.04, x + 0.015, 0.40 - h)), '#a89880', bv=0.004, gl=0.2, sh=0.2, ol=0.3)
        else:
            S(cv, rect(x - 0.008, 0.40 - h - 0.04, x + 0.008, 0.40), '#9a4a34', bv=0.003, sh=0.2, ol=0.3)
            cv.over('#6a6a70', blobm(x + 0.025, 0.40 - h - 0.07, 0.03, 0.015, cv.rng, 0.3, 7) * 0.5)
    S(cv, band(0.545, 0.565) * rect(0.28, 0, XR, 1), '#a8a094', bv=0.004, gl=0.3, sh=0.2)   # the canal's stone walls
    S(cv, band(0.70, 0.725) * rect(0.30, 0, XR, 1), '#b8b0a4', bv=0.004, gl=0.3, sh=0.3)
    canal = rect(0.28, 0.565, XR, 0.70)
    cv.over(vgrad('#8a6a44', '#6a4a2c', 0.565, 0.70), canal)                              # muddy water running away from the lake
    # art fix r12 (no flow direction): clear lake water pours through the gates and pushes a blue tongue down the muddy
    # canal, away from the lake; chevron ripples and the wakes of drifting ice floes all point downstream (to the right)
    tongue = poly([(0.28, 0.575), (0.50, 0.59), (0.78, 0.625), (0.98, 0.635), (0.78, 0.645), (0.50, 0.675), (0.28, 0.69)])
    cv.over(hgrad('#4a8ac8', '#7a6a50', 0.30, 0.98), blur(tongue, 0.012) * canal * 0.85)
    chev = []
    for (x, y) in ((0.56, 0.60), (0.70, 0.665), (0.84, 0.595), (0.98, 0.655), (1.10, 0.61), (0.62, 0.635), (0.92, 0.625)):
        chev += [((x - 0.03, y - 0.012), (x, y)), ((x - 0.03, y + 0.012), (x, y))]
    cv.add('#e8e0cc', lines(chev, 0.0045) * canal * 0.7)
    for (x, y, w) in ((0.66, 0.59, 0.05), (0.82, 0.655, 0.04), (1.04, 0.62, 0.05)):
        cv.add('#d8d0c0', lines([((x - w * 0.6, y), (x - w * 1.6, y - 0.014)), ((x - w * 0.6, y), (x - w * 1.6, y + 0.014))], 0.003) * canal * 0.6)
        S(cv, poly([(x - w * 0.6, y - 0.008), (x + w * 0.4, y - 0.010), (x + w * 0.6, y + 0.004), (x - w * 0.5, y + 0.009)]), '#f4f8fa', bv=0.003, gl=0.5, sh=0.25, ol=0.4)
    for x in (0.30, 0.36, 0.42):                                                          # the gate works at the canal head
        S(cv, rect(x - 0.012, 0.50, x + 0.012, 0.74), vgrad('#d8d0c4', '#8a8478', 0.5, 0.74), bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(0.27, 0.48, 0.45, 0.51), '#c8c0b4', bv=0.004, gl=0.3, sh=0.3)
    for x in (0.33, 0.39):
        S(cv, rect(x - 0.016, 0.515, x + 0.016, 0.56), '#4a5058', bv=0.004, gl=0.5, sh=0.3)  # the gates, lifted
    foam(cv, union(ell(0.47, 0.60, 0.04, 0.012), ell(0.48, 0.66, 0.04, 0.012)), a=0.6)
    cv.over('#8a8478', band(0.392, 0.405) * rect(0.30, 0, XR, 1) * 0.7)                    # the flat far prairie
    tufts(cv, cv.rng, 0.30, XR, 0.42, 0.54, 30, 0.015, '#b8b4a0', w=0.003)
    tufts(cv, cv.rng, 0.30, XR, 0.74, 1.0, 40, 0.025, '#b8b4a0', w=0.003)
    for (x, s, pose) in ((0.66, 0.24, 'point'), (0.78, 0.22, 'stand'), (0.88, 0.23, 'stand')):
        figure(cv, x, 0.92, s, d=-1, pose=pose, coat='#2a2a34', legs='#2a2a30', skin=SKINS[0], hat='bowler')


@event('interior', 'atomic')
def hz_ke_law_of_the_river(cv):
    hall(cv, '#d8a86a', vgrad('#a8784a', '#5a3a22', 0.62, 1.0), back=(0.12, 0.08, 0.88, 0.62), vp=(0.5, 0.40), ceil='#8a5a34')
    tex(cv, rect(0.12, 0.08, 0.88, 0.62), 0.15, 40)
    S(cv, rect(0.18, 0.14, 0.56, 0.48), '#f0e6cc', bv=0.006, gl=0.2, sh=0.4)               # the map of the river basin
    trunk = [(0.30, 0.44), (0.34, 0.36), (0.38, 0.30), (0.44, 0.24), (0.50, 0.18)]
    cv.over('#2a6aa8', union(curve(trunk, 0.008), curve([(0.34, 0.36), (0.24, 0.30), (0.22, 0.20)], 0.005), curve([(0.38, 0.30), (0.34, 0.20)], 0.005),
                             curve([(0.44, 0.24), (0.52, 0.28), (0.54, 0.34)], 0.005), curve([(0.44, 0.24), (0.42, 0.16)], 0.004), curve([(0.30, 0.44), (0.26, 0.47)], 0.006)))
    cv.over('#b8a070', ring(0.37, 0.31, 0.15, 0.13, 0.003) * 0.6)
    for (x, y) in ((0.19, 0.15), (0.55, 0.15), (0.19, 0.47), (0.55, 0.47)):
        S(cv, ell(x, y, 0.006), '#b02a24', bv=0.002, sh=0.1)

    def canyon(c):
        c.fill(vgrad('#8ab8e0', '#e8d8c0', 0.16, 0.44))
        S(c, poly([(0.62, 0.30), (0.70, 0.22), (0.74, 0.30), (0.78, 0.44), (0.62, 0.44)]), '#b8502a', bv=0.006, sh=0.2)
        S(c, poly([(0.86, 0.30), (0.80, 0.24), (0.76, 0.32), (0.78, 0.44), (0.86, 0.44)]), '#a8462a', bv=0.006, sh=0.2)
        c.over('#4a8ab8', poly([(0.755, 0.44), (0.775, 0.44), (0.772, 0.36), (0.762, 0.36)]))
    window_view(cv, rect(0.62, 0.16, 0.84, 0.44), canyon, frame='#5a3a22')
    table = poly([(0.40, 0.60), (0.60, 0.60), (0.86, 1.02), (0.14, 1.02)])                  # the long table seen down its length
    S(cv, table, vgrad('#7a4e2a', '#4a2e18', 0.60, 1.0), bv=0.01, gl=0.4, sh=0.4)
    seats = [(0.5, 0.60, 0.05, 'end')] + [(0.5 + k * (0.11 + 0.20 * t), 0.62 + 0.34 * t, 0.06 + 0.10 * t, 'side') for t in (0.15, 0.45, 0.80) for k in (-1, 1)]
    for (x, y, s, kind) in seats:                                                           # seven empty chairs
        if kind == 'end':
            S(cv, rect(x - s * 0.5, y - s * 1.3, x + s * 0.5, y), '#5a3a22', bv=0.004, gl=0.3, sh=0.3)
        else:
            sx = x + (s * 0.4 if x > 0.5 else -s * 0.4)
            S(cv, rect(sx - s * 0.12, y - s * 1.1, sx + s * 0.12, y + s * 0.1), '#5a3a22', bv=0.004, gl=0.3, sh=0.3)
    for (x, y, s, kind) in seats:                                                           # a blank paper and a pen at each place
        px = x if kind == 'end' else x - (s * 0.9 if x > 0.5 else -s * 0.9)
        py = y + (0.02 if kind == 'end' else 0.0)
        S(cv, poly([(px - s * 0.35, py - s * 0.12), (px + s * 0.35, py - s * 0.12), (px + s * 0.40, py + s * 0.12), (px - s * 0.40, py + s * 0.12)]), '#f8f6ee', bv=0.003, gl=0.2, sh=0.2, ol=0.3)
        thin(cv, line([(px - s * 0.1, py + s * 0.05), (px + s * 0.25, py - s * 0.06)], max(0.004, s * 0.06)), '#1a1a1e', sh=0.1)


@event('sea', 'atomic', tod='storm', horizon=0.36, water='#8a7454', clouds=0.3)
def hz_ke_levees_only(cv):
    cv.over(vgrad('#7a8088', '#c0c0bc', 0.0, 0.36), band(-1, 0.36))                      # overcast
    water(cv, band(0.36, 1.02), '#9a8462', '#6a5234', 0.36, 1.0, n=30, a=0.3)            # the flood to the horizon
    for (x, y, s) in ((0.10, 0.44, 0.04), (0.30, 0.42, 0.03), (0.62, 0.48, 0.05), (0.84, 0.52, 0.06), (0.20, 0.56, 0.05)):   # roofs and treetops
        S(cv, poly([(x - s, y), (x - s * 0.6, y - s * 0.5), (x + s * 0.6, y - s * 0.5), (x + s, y)]), '#4a3a34', bv=0.004, gl=0.2, sh=0.2)
    for (x, y, r) in ((0.42, 0.46, 0.04), (0.48, 0.45, 0.03), (0.72, 0.44, 0.035), (0.96, 0.47, 0.04), (0.04, 0.50, 0.05)):
        S(cv, blobm(x, y, r, r * 0.6, cv.rng, 0.35, 8) * band(-9, y + 0.01), '#4a6a3a', bv=0.01, gl=0.15, sh=0.2)
    paddle_steamer(cv, 0.76, 0.66, 0.36, d=-1)
    lev = poly([(XL, 0.74), (0.60, 0.88), (0.80, 1.02), (XL, 1.02)])                       # the levee crest, tents and mules on it
    S(cv, lev, vgrad('#7a9a4a', '#4a6a34', 0.74, 1.0), bv=0.012, gl=0.15, sh=0.35)
    S(cv, poly([(XL, 0.74), (0.60, 0.88), (0.62, 0.90), (XL, 0.765)]), '#9ab868', bv=0.004, sh=0, ol=0.3)
    for (x, y, w) in ((0.04, 0.80, 0.10), (0.20, 0.83, 0.12), (0.40, 0.87, 0.12)):
        tent(cv, x, y, w, w * 0.7, col='#e8e2d0')
    horse(cv, 0.30, 0.90, 0.10, d=1, col='#6a5040', kind='mule', legs='stand', head='low', bridle=None)
    horse(cv, 0.52, 0.94, 0.11, d=-1, col='#5a4434', kind='mule', legs='stand', head='high', bridle=None)
    for (x, b, s) in ((0.12, 0.88, 0.18), (0.62, 0.99, 0.20)):
        figure(cv, x, b, s, d=1, pose='stand', coat=['#4a5a7a', '#7a4a3a'][int(x > 0.5)], legs='#3a3a40', skin=SKINS[4], hat='hair')


@event('mountain', 'atomic', tod='dawn', horizon=0.52, ground='#8a7a64', clouds=0.15)
def hz_ke_dam_at_san_francisquito(cv):
    for pts, c in (([(XL, 0.20), (0.12, 0.22), (0.32, 0.40), (0.40, 0.62), (0.30, 1.02), (XL, 1.02)], '#9a7a58'),
                   ([(XR, 0.18), (0.86, 0.22), (0.66, 0.40), (0.60, 0.62), (0.72, 1.02), (XR, 1.02)], '#8a6a4c')):
        m = blob(pts)
        S(cv, m, vgrad(lighten(c, 0.12), darken(c, 0.25), 0.2, 1.0), bv=0.02, gl=0.1, sh=0.3)
        tex(cv, m, 0.3, 40)
    floor = poly([(0.40, 0.60), (0.60, 0.60), (0.80, 1.02), (0.20, 1.02)])
    cv.over(vgrad('#8a8478', '#6a6050', 0.6, 1.0), floor)                                 # the scoured canyon floor
    tex(cv, floor, 0.35, 50)
    for (x0, y0, x1, y1) in ((0.36, 0.40, 0.40, 0.62), (0.60, 0.40, 0.64, 0.62)):           # stubs of the wings on the canyon sides
        S(cv, poly([(x0, y0), (x1, y0 + 0.04), (x1, y1), (x0, y1)]), '#b8b4aa', bv=0.006, gl=0.2, sh=0.3)
    conc = '#c8c4b8'
    S(cv, poly([(0.45, 0.24), (0.55, 0.24), (0.58, 0.64), (0.42, 0.64)]), hgrad(lighten(conc, 0.12), darken(conc, 0.25), 0.42, 0.58), bv=0.012, gl=0.3, sh=0.45)   # the section left standing
    cv.over('#8a8478', lines([((0.43, y), (0.57, y)) for y in np.arange(0.30, 0.64, 0.05)], 0.003) * 0.5)
    for (x, y, w, h, ang) in ((0.22, 0.80, 0.14, 0.08, 18), (0.76, 0.78, 0.16, 0.09, -24), (0.36, 0.92, 0.18, 0.08, -8),
                              (0.64, 0.94, 0.14, 0.10, 30), (0.50, 0.76, 0.10, 0.06, 12)):         # great tilted blocks carried down
        m = rot(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), ang, x, y)
        S(cv, m, vgrad(lighten(conc, 0.1), darken(conc, 0.3), y - h, y + h), bv=0.012, gl=0.3, sh=0.45)
        D(cv, rot(rect(x - w / 2, y - h / 2, x + w / 2, y - h / 4), ang, x, y), lighten(conc, 0.15))
    rocks(cv, scatter(cv, cv.rng, 0.24, 0.76, 0.68, 1.0, 12, 0.008, 0.02), '#7a7264')


@event('sea', 'atomic', tod='storm', horizon=0.34, water='#4a5a5a', clouds=0.4)
def hz_ke_ship_in_the_dike(cv):
    cv.over(vgrad('#2a3038', '#9a8a84', 0.0, 0.34), band(-1, 0.34))                      # storm at dawn
    cv.add('#e8c8a8', blur(band(0.26, 0.32), 0.02) * 0.25)
    water(cv, band(0.34, 0.47), '#a8b0b4', '#8a949a', 0.34, 0.47, n=6)                   # the flooded fields behind
    for (x, w) in ((0.12, 0.08), (0.84, 0.09)):
        S(cv, poly([(x - w, 0.45), (x, 0.39), (x + w, 0.45)]), '#5a3a34', bv=0.006, gl=0.2, sh=0.2)
        S(cv, rect(x - w * 0.7, 0.45, x + w * 0.7, 0.47), '#d8d0c0', bv=0.003, sh=0.1)
    for (x0, x1) in ((XL, 0.36), (0.66, XR)):                                              # the dike, its river face toward us
        S(cv, poly([(x0, 0.46), (x1, 0.46), (x1, 0.70), (x0, 0.70)]), vgrad('#6a9a4a', '#3a6a2a', 0.46, 0.70), bv=0.012, gl=0.2, sh=0.3)
        S(cv, rect(x0, 0.455, x1, 0.47), '#8ab05a', bv=0.004, sh=0, ol=0.3)
    S(cv, poly([(0.36, 0.46), (0.66, 0.46), (0.66, 0.70), (0.36, 0.70)]), '#4a3a2a', bv=0.006, sh=0, ol=0.3, depth=-1)   # the breach
    hull = poly([(0.28, 0.50), (0.74, 0.50), (0.72, 0.64), (0.31, 0.64)])                  # the river ship, wedged across it
    S(cv, hull, vgrad('#2a2a2e', '#0a0a0c', 0.50, 0.64), bv=0.012, gl=0.5, sh=0.4)
    D(cv, rect(0.29, 0.505, 0.73, 0.52), '#5a5a60')
    S(cv, rect(0.62, 0.42, 0.71, 0.50), '#e8e4dc', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rects([(0.635, 0.44, 0.655, 0.46), (0.67, 0.44, 0.69, 0.46)]), '#2a3a4a')
    water(cv, band(0.68, 1.02), '#5a6a6a', '#2a3a3c', 0.68, 1.0, n=20, a=0.4)            # the storm river
    cv.add('#ffffff', union(*[curve([(x, 0.78 + 0.06 * k), (x + 0.05, 0.76 + 0.06 * k), (x + 0.10, 0.78 + 0.06 * k)], 0.006) for k in range(4) for x in np.arange(XL + 0.03 * k, XR, 0.22)]) * 0.5)
    for (x, y, r) in ((0.30, 0.62, 0.06), (0.72, 0.62, 0.06), (0.50, 0.66, 0.08), (0.24, 0.56, 0.04), (0.78, 0.55, 0.04)):   # spray round the hull
        foam(cv, union(blobm(x, y, r, r * 0.55, cv.rng, 0.5, 11), blobm(x, y - r * 0.4, r * 0.6, r * 0.5, cv.rng, 0.5, 9)), a=0.75, soft=0.014)
        specks(cv, ell(x, y - r * 0.5, r * 1.2, r * 0.8), 14, 0.005, '#ffffff', 0.8)
    for (x, d_) in ((0.08, 1), (0.18, 1), (0.80, -1), (0.92, -1)):                         # men with sandbags on the crest
        P = figure(cv, x, 0.46, 0.15, d=d_, pose='carry', coat=['#3a3a44', '#5a4a3a'][int(x > 0.5)], legs='#2a2a30', skin=SKINS[0], hat='cap', hatc='#2a2a30')
        hx, hy = P['a1'][1]
        S(cv, rrect(hx - 0.015, hy - 0.012, hx + 0.02, hy + 0.012, 0.008), '#c8b48a', bv=0.004, sh=0.2)
    rain(cv, 160, 0.3, slant=0.5)


@event('sea', 'atomic', tod='noon', horizon=0.40, water='#3a7ab0', clouds=0.1)
def hz_ke_operation_noah(cv):
    ridge(cv, [(XL, 0.36), (0.20, 0.30), (0.50, 0.34), (0.75, 0.28), (XR, 0.33)], '#b8805a', '#9a6a48', y_bottom=0.42)
    S(cv, poly([(0.56, 0.42), (XR, 0.40), (XR, 0.46), (0.56, 0.44)]), '#b8603a', bv=0.004, sh=0.1, ol=0.3)    # far shore, red earth
    for (x, w) in ((0.70, 0.04), (0.78, 0.035), (0.88, 0.045)):
        round_hut(cv, x, 0.43, w, 0.05)
    water(cv, band(0.44, 1.02), '#4a8ac0', '#24588a', 0.44, 1.0, n=24, a=0.35)
    for (x, y, h) in ((0.14, 0.62, 0.14), (0.30, 0.50, 0.08), (0.62, 0.56, 0.10), (0.88, 0.64, 0.16), (0.46, 0.48, 0.06)):   # drowned treetops
        dead_tree(cv, x, y, h)
        cv.add('#ffffff', ell(x, y + 0.004, h * 0.2, 0.004) * 0.4)
    isle = blob([(0.10, 0.62), (0.18, 0.56), (0.30, 0.53), (0.44, 0.56), (0.50, 0.62), (0.30, 0.64)]) * band(-9, 0.625)   # a shrinking island
    S(cv, isle, vgrad('#7a8a3a', '#8a5a30', 0.53, 0.63), bv=0.012, gl=0.15, sh=0.2)
    tufts(cv, cv.rng, 0.16, 0.44, 0.555, 0.615, 18, 0.015, '#5a6a2a', w=0.003)
    dead_tree(cv, 0.40, 0.59, 0.10)
    antelope(cv, 0.22, 0.60, 0.09, d=1, col='#a86a3a')
    antelope(cv, 0.32, 0.595, 0.075, d=-1, col='#8a5a34', horns=False)
    S(cv, ell(0.12, 0.618, 0.04, 0.004), '#ffffff', bv=0, sh=0, ol=0)
    S(cv, poly([(0.38, 0.80), (0.86, 0.80), (0.82, 0.88), (0.42, 0.88)]), vgrad('#c8ccd0', '#7a8088', 0.80, 0.88), bv=0.01, gl=0.6, sh=0.3)   # the rangers' boat
    S(cv, rect(0.84, 0.74, 0.88, 0.84), '#2a2a2e', bv=0.004, gl=0.4, sh=0.3)
    foam(cv, ell(0.40, 0.88, 0.05, 0.01), a=0.6)
    P1 = figure(cv, 0.44, 0.82, 0.30, d=1, pose='carry', coat='#a89a6a', legs='#7a7050', skin=SKINS[4], hat='cap', hatc='#8a7a50')
    P2 = figure(cv, 0.80, 0.82, 0.30, d=-1, pose='carry', coat='#9a8a5a', legs='#6a6040', skin=SKINS[3], hat='topi', hatc='#a89a6a')
    antelope_tied(cv, 0.58, 0.76, 0.26, d=1, col='#b8763a')                                  # the tied antelope lifted aboard


@event('mountain', 'atomic', tod='day', horizon=0.40, ground='#6a6a62', clouds=0.3)
def hz_ke_mountain_above_the_lake(cv):
    toc = poly([(XL, 0.14), (0.20, 0.08), (0.50, 0.16), (0.70, 0.12), (XR, 0.18), (XR, 0.40), (XL, 0.40)])
    S(cv, toc, vgrad('#7a8a6a', '#4a5a44', 0.08, 0.40), bv=0.01, gl=0.1, sh=0.1)
    scar = blob([(0.06, 0.12), (0.30, 0.14), (0.52, 0.24), (0.60, 0.34), (0.40, 0.36), (0.16, 0.30)])
    S(cv, scar, vgrad('#c8a074', '#8a6a48', 0.12, 0.36), bv=0.02, gl=0.15, sh=0.1, ol=0.3)  # the raw scar where the slope came down
    tex(cv, scar, 0.4, 50)
    rocks(cv, scatter(cv, cv.rng, 0.30, 0.66, 0.28, 0.36, 10, 0.012, 0.025), '#a8845e')
    for pts, c in (([(XL, 0.18), (0.30, 0.30), (0.40, 0.50), (0.44, 1.02), (XL, 1.02)], '#6a6a66'),
                   ([(XR, 0.20), (0.70, 0.30), (0.60, 0.50), (0.56, 1.02), (XR, 1.02)], '#5a5a58')):   # the gorge walls
        m = poly(pts)
        S(cv, m, hgrad(lighten(c, 0.15), darken(c, 0.2), 0.3, 0.7), bv=0.02, gl=0.15, sh=0.35)
        cv.over(darken(c, 0.35), lines([((0.40 + (0.2 if c == '#5a5a58' else -0.3) * cv.rng.random(), y), (0.42 + (0.2 if c == '#5a5a58' else -0.3) * cv.rng.random(), y + 0.08)) for y in np.arange(0.3, 1.0, 0.04)], 0.004) * m * 0.5)
    dam = poly([(0.335, 0.34), (0.665, 0.34), (0.58, 0.62), (0.42, 0.62)])                  # the thin arch, still standing
    S(cv, dam, hgrad('#e8e6e0', '#9a9890', 0.34, 0.66), bv=0.012, gl=0.4, sh=0.4)
    for t in (0.3, 0.6):
        cv.over('#8a8880', curve([(0.335 + 0.085 * t, 0.34 + 0.28 * t), (0.50, 0.33 + 0.28 * t), (0.665 - 0.085 * t, 0.34 + 0.28 * t)], 0.003) * dam * 0.6)
    S(cv, curve([(0.33, 0.345), (0.50, 0.33), (0.67, 0.345)], 0.014), '#f4f2ec', bv=0.004, gl=0.4, sh=0.2)
    cv.over('#f4f6f8', blur(union(ell(0.50, 0.30, 0.22, 0.06), ell(0.44, 0.24, 0.12, 0.05), ell(0.58, 0.26, 0.10, 0.04)), 0.03) * 0.7)   # mist and spray above the crest
    mud = poly([(0.42, 0.62), (0.58, 0.62), (0.62, 1.02), (0.38, 1.02)])
    cv.over(vgrad('#9a9a94', '#6a6a64', 0.62, 1.0), mud)                                   # the valley floor under grey mud
    tex(cv, mud, 0.3, 40)
    rocks(cv, scatter(cv, cv.rng, 0.42, 0.58, 0.70, 0.98, 8, 0.01, 0.022), '#8a8a84')


@event('desert', 'information', tod='noon', horizon=0.42, clouds=0.0)
def hz_ke_sea_that_left(cv):
    cv.over(vgrad('#8ab8e0', '#e4eef4', 0.0, 0.42), band(-1, 0.42))
    dust = blob([(XL, 0.44), (-0.05, 0.16), (0.10, 0.06), (0.26, 0.14), (0.40, 0.30), (0.46, 0.44)])
    cv.over('#a8845a', blur(dust, 0.05) * 0.85)                                              # the dust storm rising on the far side
    cv.over('#c8a87a', blur(blob([(XL, 0.44), (0.0, 0.26), (0.16, 0.20), (0.30, 0.44)]), 0.03) * 0.7)
    tex(cv, dust, 0.25, 20)
    salt = band(0.42, 1.02)
    cv.over(vgrad('#e8e4dc', '#fbfaf6', 0.42, 1.0), salt)
    cv.over('#6aa0c8', rect(0.56, 0.418, XR, 0.428) * 0.9)                                # the far thin line of water
    rng = cv.rng
    segs = []
    for r in range(14):                                                                    # the cracked crust, larger toward us
        y = 0.44 + 0.58 * (r / 14.0) ** 1.6
        h = 0.012 + 0.06 * (r / 14.0) ** 1.6
        segs.append(((XL, y), (XR, y + 0.004 * rng.standard_normal())))
        for x in np.arange(XL + rng.random() * h * 2, XR, h * 2.4):
            segs.append(((x, y), (x + h * (rng.random() - 0.5), y + h)))
    cv.over('#b8ac98', lines(segs, 0.0035) * salt * 0.7)
    rust = '#9a4a2a'
    S(cv, poly([(0.18, 0.66), (0.66, 0.70), (0.72, 0.62), (0.70, 0.74), (0.62, 0.80), (0.26, 0.78)]), vgrad('#b0603a', '#5a2a18', 0.62, 0.80), bv=0.014, gl=0.3, sh=0.45)   # the stranded boat, listing
    D(cv, poly([(0.20, 0.68), (0.67, 0.71), (0.66, 0.725), (0.21, 0.695)]), '#d8c8b0')
    tex(cv, poly([(0.18, 0.66), (0.66, 0.70), (0.72, 0.62), (0.70, 0.74), (0.62, 0.80), (0.26, 0.78)]), 0.4, 60)
    S(cv, poly([(0.28, 0.54), (0.42, 0.55), (0.42, 0.68), (0.28, 0.67)]), vgrad('#c8b8a4', '#8a6a54', 0.54, 0.68), bv=0.008, gl=0.3, sh=0.35)   # wheelhouse
    D(cv, rects([(0.30, 0.57, 0.34, 0.61), (0.36, 0.575, 0.40, 0.615)]), '#2a2a2e')
    thin(cv, line([(0.52, 0.69), (0.50, 0.36)], 0.008), '#6a3a22')
    thin(cv, line([(0.50, 0.40), (0.64, 0.62)], 0.004), '#5a3a2a')
    cv.mul(blur(ell(0.46, 0.80, 0.30, 0.02), 0.02), 0.6)
    for (x, b, u) in ((0.66, 0.93, 0.10), (0.84, 0.96, 0.11)):
        camel(cv, x, b, u, d=-1, col='#b88a52', legs='walk')


@event('country', 'information', tod='day', horizon=0.36, ground='#7ab04a', clouds=0.7)
def hz_ke_room_for_the_river(cv):
    for x in np.arange(XL, XR, 0.07):                                                     # the far bank, trees
        K.tree(cv, x, 0.40, 0.06 + 0.03 * ((x * 17) % 1), kind='round', leaf='#4a7a3a')
    water(cv, poly([(XL, 0.40), (XR, 0.40), (XR, 0.70), (XL, 0.74)]), '#d0dce4', '#98aab6', 0.40, 0.74, n=24, a=0.4)   # the river in flood, silver
    tufts(cv, cv.rng, XL, XR, 0.56, 0.74, 70, 0.018, '#6a9a4a', w=0.003)
    S(cv, curve([(XL, 0.56), (0.30, 0.55), (0.60, 0.57), (XR, 0.55)], 0.018), '#7aa04a', bv=0.004, gl=0.2, sh=0.15, ol=0.3)   # the old dike, lowered
    side = curve([(XL, 0.66), (0.20, 0.64), (0.50, 0.68), (0.80, 0.64), (XR, 0.66)], 0.03)
    water(cv, side, '#7aa8c8', '#5a88a8', 0.62, 0.70, n=4)                                # the new side channel
    reeds(cv, XL, XR, 0.66, 0.05, 80, col='#8aa04a')
    terp = blobm(0.30, 0.62, 0.10, 0.03, cv.rng, 0.2, 9) * band(-9, 0.63)
    S(cv, terp, '#7ab04a', bv=0.01, gl=0.15, sh=0.2)                                        # a mound with cows above the water
    cow(cv, 0.27, 0.615, 0.06, d=1)
    cow(cv, 0.35, 0.612, 0.05, d=-1, body='#6a4a32')
    newd = poly([(XL, 0.74), (XR, 0.72), (XR, 0.80), (XL, 0.82)])                          # the new dike, set far back
    S(cv, newd, vgrad('#8ac05a', '#4a8a34', 0.72, 0.82), bv=0.012, gl=0.2, sh=0.3)
    S(cv, band(0.81, 1.02), vgrad('#6aa042', '#4a8030', 0.81, 1.0), bv=0.004, sh=0.1, ol=0.2)
    for (x, w, h) in ((0.10, 0.08, 0.07), (0.22, 0.07, 0.06), (0.62, 0.08, 0.07), (0.86, 0.09, 0.07)):   # houses safe behind it
        S(cv, rect(x - w / 2, 0.92 - h, x + w / 2, 0.92), '#b0603e', bv=0.006, gl=0.2, sh=0.3)
        S(cv, poly([(x - w * 0.6, 0.925 - h), (x, 0.89 - h - 0.02), (x + w * 0.6, 0.925 - h)]), '#4a4a52', bv=0.006, gl=0.2, sh=0.3)
        D(cv, rects([(x - w * 0.3, 0.92 - h * 0.7, x - w * 0.1, 0.92 - h * 0.4), (x + w * 0.1, 0.92 - h * 0.7, x + w * 0.3, 0.92 - h * 0.4)]), '#f0e0a0')
    church(cv, 0.42, 0.93, 0.30, wall='#a85a3a', roof='#3a4048', d=1)


if __name__ == '__main__':
    run('icons_r12_ke2', ICONS, 'r12_ke2', procs=4)
