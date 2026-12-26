"""Round 11 "Grandeur" - painter r11-art-e2: story batch EB (20 story pictures, staging/EB/art_EB.tsv).

Story helpers come from icons_r11_ea.py (and the people of icons_r11_wm.py).

    $env:PAINT_MODE='event'; python icons_r11_eb.py [ids] --procs 4; Remove-Item Env:PAINT_MODE
        -> art/out/r11_eb/event/<id>.png and the sheets art/out/r11_eb/r11_eb_event_N.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import cow, tufts, blob, blade, curve, vmask, GP, ridge, haze
from icons_r8_units_a import lightpool
from icons_r11_wm import (figure, crowd, table, smoke, cauldron, basket, sack, thatch_roof, palm_tree, spread_tree,
                          blobm, tex, specks, lens, glint, clipped)
from icons_r11_ea import (hall, column, screen, clock, starsky, window_lit, galley_ship, lantern, spacesuit,
                          station_window, XL, XR)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def stela_marks(cv, x0, y0, x1, y1, col, rows, kind='glyph'):
    """Rows of tiny carved marks (an inscription as texture, no readable text)."""
    rng = cv.rng
    segs = []
    for r in range(rows):
        y = y0 + (y1 - y0) * (r + 0.5) / rows
        x = x0
        while x < x1 - 0.01:
            w = 0.006 + 0.01 * rng.random() if kind == 'glyph' else 0.004 + 0.004 * rng.random()
            segs.append(((x, y - 0.006), (x + w * 0.6, y + 0.006)) if kind != 'glyph' or rng.random() < 0.5 else ((x, y), (x + w, y)))
            x += w + 0.006
    cv.over(col, lines(segs, mw(0.004, 0.002)) * 0.8)


def strings_of_dom(cv, xs, y0, y1, n, col='#7adfff'):
    for x in xs:
        cv.over('#0a1430', line([(x, y0), (x, y1)], mw(0.006, 0.003)) * 0.8)
        for k in range(n):
            y = y0 + (y1 - y0) * (k + 0.5) / n
            S(cv, ell(x, y, 0.012), '#2a3a4a', bv=0.004, gl=0.6, sh=0, ol=0.3)
            glowdot(cv, x, y, 0.007, col, 0.9)


def habitat_curve(cv, y_floor, col='#7aa86a', houses=True):
    """The land of a rotating habitat seen along its axis: it rises on both sides and closes overhead."""
    for (yy, c, k) in ((y_floor, col, 1.0), (y_floor - 0.06, lighten(col, 0.15), 0.8)):
        m = np.clip((YN - (yy - 1.6 * (XN - 0.5) ** 2 * k)) * 80, 0, 1)
        cv.over(vgrad(lighten(c, 0.1), darken(c, 0.2), yy - 0.3, 1.0), m)


# ===================================================================================== the 20 stories
@event('desert', 'ancient', tod='dawn', horizon=0.62, ground='#d8c090')
def hz_eb_canopus_leap_day(cv):
    cv.over(vgrad('#0e1a4a', '#e8a070', 0.0, 0.62), band(-1, 0.62))
    starsky(cv, band(-1, 0.30), 30)
    glowdot(cv, 0.70, 0.50, 0.016, '#ffffff', 1.0)
    cv.add('#ffffff', union(line([(0.66, 0.50), (0.74, 0.50)], 0.004), line([(0.70, 0.46), (0.70, 0.54)], 0.004)) * 0.9)                                  # the bright star low in the east
    cv.glow(ell(0.70, 0.50, 0.03), '#ffe8c0', 0.06, 1.0)
    for x in (0.04, 0.96):                                                          # the temple court: pylon walls
        S(cv, poly([(x - 0.16, 0.66), (x - 0.12, 0.18), (x + 0.12, 0.18), (x + 0.16, 0.66)]), vgrad('#f0e4c8', '#b8a480', 0.18, 0.66), bv=0.01, sh=0.3)
        S(cv, rect(x - 0.14, 0.16, x + 0.14, 0.19), '#f4ead4', bv=0.004, sh=0.2)
    S(cv, union(rect(0.38, 0.20, 0.62, 0.74), ell(0.50, 0.20, 0.12, 0.06)), vgrad('#5a5a62', '#26262c', 0.14, 0.74), bv=0.02, gl=0.5, sh=0.4)   # granite stela
    D(cv, ell(0.50, 0.21, 0.06, 0.03), '#3a3a40')
    stela_marks(cv, 0.41, 0.28, 0.59, 0.44, '#c8c4b8', 4, 'glyph')                  # three scripts
    stela_marks(cv, 0.41, 0.46, 0.59, 0.58, '#c8c4b8', 4, 'cursive')
    stela_marks(cv, 0.41, 0.60, 0.59, 0.72, '#c8c4b8', 4, 'cursive')
    S(cv, rect(0.34, 0.74, 0.66, 0.78), '#c8b890', bv=0.006, sh=0.3)
    for i, x in enumerate((0.10, 0.22, 0.78, 0.90)):                               # priests in white linen
        figure(cv, x, 0.96 - 0.02 * (i % 2), 0.40, d=1 if x < 0.5 else -1, pose='stand' if i % 3 else 'point', coat='#f4f2ea', robe='#f4f2ea', skin=SKINS[3], hat='skull', hatc=SKINS[3])
    lightpool(cv, 0.71, 0.52, 0.5, '#ffb080', 0.2)


@event('coast', 'ancient', tod='dawn', horizon=0.40, water='#2a80b8')
def hz_eb_tunny_and_the_horn(cv):
    S(cv, poly([(0.70, 0.40), (0.80, 0.30), (0.84, 0.31), (0.88, 0.40)]), '#f8f6f0', bv=0.006, gl=0.3, sh=0.1)   # the white rock across the strait
    ridge(cv, [(0.55, 0.40), (0.65, 0.37), (0.92, 0.36), (XR, 0.38)], '#8aa0b0', '#7a90a0')
    S(cv, poly([(XL, 0.18), (0.10, 0.16), (0.36, 0.24), (0.42, 0.44), (0.30, 0.60), (XL, 0.64)]), vgrad('#c8b080', '#8a7448', 0.16, 0.64), bv=0.012, sh=0.3)   # the headland
    S(cv, union(rect(0.02, 0.12, 0.34, 0.20), *[rect(0.02 + 0.06 * k, 0.09, 0.05 + 0.06 * k, 0.12) for k in range(6)]), '#e0d4b0', bv=0.006, sh=0.3)   # the walled town
    for (x, w) in ((0.08, 0.06), (0.16, 0.05), (0.26, 0.06)):
        S(cv, rect(x - w / 2, 0.05, x + w / 2, 0.12), '#f0e8d4', bv=0.004, sh=0.2)
    cv.over(vgrad('#3a98c8', '#1a5a8a', 0.42, 0.82), poly([(0.40, 0.44), (XR, 0.40), (XR, 0.86), (XL, 0.84), (XL, 0.68), (0.30, 0.60)]))
    cx, cy = 0.64, 0.58                                                             # the shoal of tunny inside the nets
    cv.over('#c8d8e4', ell(cx, cy, 0.20, 0.07) * 0.5)
    rng = cv.rng
    for _ in range(12):
        x, y = cx + 0.18 * (rng.random() - 0.5) * 2, cy + 0.05 * (rng.random() - 0.5) * 2
        S(cv, lens(x, y - 0.02, 0.10, 0.035, 20 + 60 * (rng.random() - 0.5)), vgrad('#2a4a6a', '#e8f0f4', y - 0.04, y), bv=0.008, gl=0.9, sh=0.1, ol=0.4)
    cv.add('#ffffff', ring(cx, cy, 0.22, 0.08, mw(0.006, 0.003)) * 0.5)
    for (x, y, d_) in ((0.44, 0.58, 1), (0.86, 0.54, -1), (0.66, 0.70, 1)):
        boat(cv, x, y, 0.16, d=d_, hull='#5a3a24')
        figure(cv, x, y - 0.02, 0.10, d=d_, pose='work', coat='#c8a878', legs='#c8a878', skin=SKINS[3])
    S(cv, poly([(XL, 0.76), (0.40, 0.80), (XR, 0.84), (XR, 1.05), (XL, 1.05)]), vgrad('#e0d0a8', '#b8a07a', 0.76, 1.0), bv=0.008, sh=0.2)   # the shore
    for x in (0.10, 0.30, 0.50):                                                    # stone salting vats, split fish
        S(cv, rect(x - 0.08, 0.86, x + 0.08, 0.94), '#c8c0a8', bv=0.008, sh=0.3)
        D(cv, rect(x - 0.065, 0.87, x + 0.065, 0.90), '#f0f0ec', depth=-1)
        S(cv, lens(x, 0.88, 0.10, 0.025, 4), '#c86a5a', bv=0.004, gl=0.5, sh=0.1)
    figure(cv, 0.70, 0.98, 0.30, d=-1, pose='work', coat='#e8dcc0', legs='#a87454', skin=SKINS[3])
    figure(cv, 0.86, 0.99, 0.30, d=-1, pose='carry', coat='#a8543a', legs='#a87454', skin=SKINS[2])


@event('sea', 'classical', tod='noon', horizon=0.62, water='#2a8ac0')
def hz_eb_name_under_the_plaster(cv):
    for (x, s) in ((0.86, 0.20), (0.16, 0.16)):                                    # ships with square sails entering the harbour
        ship(cv, x, 0.70, s, kind='cog', d=-1 if x > 0.5 else 1, hull='#5a3a24', sail='#f0e6cc')
    white = '#f4f0e6'                                                              # the lighthouse: a square tier, an octagon, a round top
    S(cv, poly([(0.20, 0.84), (0.80, 0.84), (0.82, 0.92), (0.18, 0.92)]), '#c8c0aa', bv=0.008, sh=0.3)
    S(cv, poly([(0.30, 0.84), (0.33, 0.30), (0.67, 0.30), (0.70, 0.84)]), vgrad(lighten(white, 0.05), darken(white, 0.18), 0.3, 0.84), bv=0.012, gl=0.2, sh=0.35)
    S(cv, poly([(0.38, 0.30), (0.40, 0.12), (0.60, 0.12), (0.62, 0.30)]), vgrad(white, darken(white, 0.12), 0.12, 0.3), bv=0.01, gl=0.2, sh=0.3)
    S(cv, union(rect(0.45, 0.04, 0.55, 0.12), ell(0.50, 0.04, 0.05, 0.02)), white, bv=0.008, gl=0.3, sh=0.3)
    D(cv, union(*[rect(0.44 + 0.06 * k, 0.40 + 0.10 * r, 0.47 + 0.06 * k, 0.45 + 0.10 * r) for k in range(3) for r in range(3)]), '#5a5040', depth=-1)
    # near the base: one band of cut marks, and beside it fresh white plaster smoothed over another band
    S(cv, rect(0.31, 0.72, 0.50, 0.77), '#e0d8c4', bv=0.004, sh=0.1, ol=0.25)
    cv.over('#5a4a3a', lines([((x, 0.735), (x + 0.008, 0.76)) for x in np.arange(0.32, 0.49, 0.014)], mw(0.004, 0.002)) * 0.9)
    S(cv, rect(0.50, 0.72, 0.69, 0.77), '#ffffff', bv=0.006, gl=0.6, sh=0.1, ol=0.25)
    S(cv, union(rect(0.24, 0.80, 0.76, 0.82), rect(0.25, 0.62, 0.27, 0.92), rect(0.73, 0.62, 0.75, 0.92)), '#8a6a44', bv=0.003, sh=0.3)   # the scaffold
    P = figure(cv, 0.36, 0.80, 0.20, d=1, pose='work', coat='#c8a878', legs='#a87454', skin=SKINS[2], hat='hair')     # the mason with a chisel
    thin(cv, line([P['a1'][1], (0.43, 0.75)], mw(0.006, 0.003)), '#5a5a5a')
    P = figure(cv, 0.62, 0.80, 0.20, d=-1, pose='work', coat='#e8dcc0', legs='#a87454', skin=SKINS[3], hat='hair')     # the plasterer with a float
    S(cv, rect(P['a1'][1][0] - 0.03, P['a1'][1][1] - 0.01, P['a1'][1][0] + 0.005, P['a1'][1][1] + 0.005), '#8a6a44', bv=0.003, sh=0.2)
    cv.add('#ffffff', lines([((x, 0.90 + 0.03 * (i % 3)), (x + 0.07, 0.90 + 0.03 * (i % 3))) for i, x in enumerate(np.arange(-0.1, 1.1, 0.12))], mw(0.004, 0.002)) * 0.4)


@event('night', 'classical', horizon=0.62)
def hz_eb_guest_star(cv):
    cv.fill(vgrad('#04061a', '#1a2450', 0.0, 0.62))
    starsky(cv, band(-1, 0.6), 90)
    for (x, y) in ((0.70, 0.40), (0.88, 0.46)):                                     # two bright stars of the Southern Gate
        glowdot(cv, x, y, 0.008, '#f0f4ff', 0.9)
    cv.glow(ell(0.79, 0.50, 0.02), '#ffd0a0', 0.07, 0.9)                            # the new star with its coloured halo
    cv.add('#a8d0ff', ring(0.79, 0.50, 0.045, 0.045, mw(0.008, 0.004)) * 0.35)
    cv.add('#ffc0e0', ring(0.79, 0.50, 0.03, 0.03, mw(0.006, 0.003)) * 0.35)
    glowdot(cv, 0.79, 0.50, 0.012, '#fffaf0', 1.0)
    S(cv, poly([(XL, 0.62), (XR, 0.62), (XR, 1.05), (XL, 1.05)]), vgrad('#4a4240', '#1e1a18', 0.62, 1.0), bv=0.006, sh=0)   # the terrace
    S(cv, rect(XL, 0.60, XR, 0.64), '#5a5048', bv=0.004, sh=0.2)
    armillary(cv, 0.30, 0.58, 0.36, col='#a8843a', stand='#4a3020')                # the bronze armillary sphere
    S(cv, rect(0.50, 0.84, 0.84, 0.88), '#3a2418', bv=0.006, sh=0.3)              # a low table, a scroll star chart
    S(cv, rect(0.52, 0.82, 0.82, 0.85), '#e8dcb8', bv=0.004, gl=0.2, sh=0.2)
    cv.over('#3a3a6a', ells([(0.56 + 0.03 * k, 0.835 + 0.008 * (k % 2), 0.004, 0.004) for k in range(9)]))
    cv.over('#a8843a', rect(0.51, 0.815, 0.53, 0.86) + rect(0.81, 0.815, 0.83, 0.86))
    figure(cv, 0.56, 0.98, 0.40, d=1, pose='point', coat='#1e2230', robe='#1e2230', skin=SKINS[1], hat='futou')
    figure(cv, 0.14, 0.99, 0.40, d=1, pose='stand', coat='#2a1e28', robe='#2a1e28', skin=SKINS[1], hat='futou')
    lightpool(cv, 0.79, 0.50, 0.3, '#ffd0a0', 0.12)


@event('interior', 'medieval')
def hz_eb_foundling_tokens(cv):
    hall(cv, '#4a3424', vgrad('#3a2818', '#160e08', 0.72, 1.0), back=(0.0, 0.0, 1.0, 0.72), vp=(0.5, 0.42))
    cv.mul(band(-1, 2), 0.25)
    S(cv, rect(0.04, 0.10, 0.30, 0.72), '#2a1a10', bv=0.006, sh=0.2, depth=-1)       # the doorway, a cradle in it
    S(cv, union(ell(0.17, 0.64, 0.10, 0.05) * band(0.62, 9), rect(0.07, 0.58, 0.27, 0.64)), '#6a4a2a', bv=0.012, gl=0.3, sh=0.35)
    S(cv, poly([(0.07, 0.58), (0.10, 0.48), (0.16, 0.46), (0.16, 0.58)]), '#6a4a2a', bv=0.008, sh=0.2)
    S(cv, ell(0.20, 0.57, 0.05, 0.02), '#e8e0cc', bv=0.006, sh=0)
    S(cv, poly([(0.40, 0.56), (0.96, 0.52), (0.98, 0.58), (0.40, 0.62)]), '#5a3a20', bv=0.008, gl=0.3, sh=0.4)    # the tall sloped desk
    S(cv, rect(0.42, 0.60, 0.96, 0.66), '#4a3018', bv=0.006, sh=0.3)
    for x in (0.44, 0.94):
        S(cv, rect(x - 0.012, 0.66, x + 0.012, 0.98), '#3a2414', bv=0.004, sh=0.3)
    S(cv, rect(0.84, 0.40, 0.86, 0.52), '#f4ecd0', bv=0.003, sh=0.2)               # the candle
    K.flame(cv, 0.85, 0.40, 0.05)
    lightpool(cv, 0.80, 0.50, 0.55, '#ffc060', 0.5)
    figure(cv, 0.40, 0.98, 0.52, d=1, pose='work', coat='#3a3a4a', legs='#2a2a30', hat='wig', hatc='#e8e4dc')       # the clerk
    S(cv, poly([(0.52, 0.53), (0.60, 0.52), (0.61, 0.56), (0.53, 0.57)]), '#f4ecd8', bv=0.004, gl=0.2, sh=0.2)    # the paper packet
    # the tokens: a pierced coin, a red ribbon, a brass thimble, half a playing card
    S(cv, ell(0.68, 0.53, 0.025, 0.014), '#c8c8c4', bv=0.006, gl=0.8, sh=0.2)
    D(cv, ell(0.68, 0.53, 0.005), '#2a1a10', depth=-1)
    S(cv, curve([(0.72, 0.52), (0.75, 0.50), (0.78, 0.53), (0.81, 0.51)], mw(0.01, 0.005)), '#c81e24', bv=0.003, gl=0.5, sh=0.15)
    S(cv, union(rect(0.62, 0.50, 0.645, 0.535), ell(0.6325, 0.50, 0.0125, 0.006)), BRASS, bv=0.006, gl=0.8, sh=0.2)
    S(cv, poly([(0.74, 0.545), (0.79, 0.54), (0.792, 0.565), (0.77, 0.57), (0.76, 0.56), (0.742, 0.568)]), '#f8f6f0', bv=0.003, sh=0.15)
    S(cv, ell(0.765, 0.553, 0.006), '#c81e24', bv=0.002, sh=0)


@event('meadow', 'medieval', tod='day', horizon=0.40, ground='#7aa84a')
def hz_eb_new_sarum(cv):
    S(cv, poly([(0.54, 0.40), (0.66, 0.26), (0.86, 0.24), (0.98, 0.40)]), vgrad('#c8d0a0', '#9aaa70', 0.24, 0.40), bv=0.01, sh=0.1)   # the bare chalk hill
    cv.over('#f4f2e8', poly([(0.62, 0.36), (0.66, 0.30), (0.70, 0.40)]) * 0.6)
    S(cv, union(rect(0.66, 0.20, 0.88, 0.26), *[rect(0.66 + 0.04 * k, 0.18, 0.68 + 0.04 * k, 0.20) for k in range(6)]), '#a8a8a0', bv=0.004, sh=0.2)   # the old fortress town
    S(cv, union(rect(0.74, 0.12, 0.77, 0.20), poly([(0.735, 0.12), (0.755, 0.08), (0.775, 0.12)])), '#9a9a92', bv=0.004, sh=0.2)
    cv.over(vgrad('#7ab8d8', '#4a88b0', 0.44, 0.50), poly([(XL, 0.46), (0.5, 0.44), (XR, 0.47), (XR, 0.50), (XL, 0.50)]))   # the river
    gp = GP(yh=0.36, h=1.0, f=0.4)
    # the cathedral's foundations: grey footings of nave and transept
    S(cv, union(gp.quad(-1.4, 2.0, -0.2, 2.3), gp.quad(-1.4, 3.6, -0.2, 3.9), gp.quad(-1.4, 2.0, -1.2, 3.9), gp.quad(-0.4, 2.0, -0.2, 3.9),
                gp.quad(-2.2, 2.8, 0.6, 3.0)), '#b8b4a8', bv=0.006, gl=0.2, sh=0.3)
    # cords and stakes marking square blocks of the new town
    segs = []
    for x in np.arange(0.2, 2.6, 0.6):
        segs.append((gp.p(x, 1.1), gp.p(x, 4.0)))
    for z in (1.1, 1.8, 2.6, 4.0):
        segs.append((gp.p(0.2, z), gp.p(2.0, z)))
    cv.over('#f4eed8', lines(segs, mw(0.004, 0.002)) * 0.9)
    for x in np.arange(0.2, 2.6, 0.6):
        for z in (1.1, 1.8, 2.6, 4.0):
            px, py = gp.p(x, z)
            S(cv, rect(px - 0.004, py - 0.04 / z, px + 0.004, py), '#6a4a2a', bv=0.002, sh=0.1, ol=0.3)
    P = figure(cv, 0.56, 0.98, 0.34, d=1, pose='work', coat='#6a5a3a', legs='#4a3a2a', hat='hood', hatc='#4a6a3a', weapon_='staff', wang=70)
    figure(cv, 0.86, 0.96, 0.32, d=-1, pose='offer', coat='#8a2a2a', legs='#3a3a3a', hat='cap', hatc='#2a2a2a')
    figure(cv, 0.14, 0.97, 0.34, d=1, pose='point', coat='#1e1e24', robe='#1e1e24', skin=SKINS[0], hat='skull', hatc='#1e1e24')   # a cleric with the plan
    thin(cv, line([(0.62, 0.84), (0.86, 0.86)], mw(0.004, 0.002)), '#f4eed8')


@event('hall', 'renaissance')
def hz_eb_rumford_new_year(cv):
    hall(cv, '#d8ccb0', vgrad('#a8946c', '#5a4a34', 0.66, 1.0), back=(0.08, 0.06, 0.92, 0.66), vp=(0.5, 0.38))
    for x in (0.18, 0.42, 0.66):                                                    # tall windows with snow
        def snow(c, x=x):
            c.fill(vgrad('#c8d4e0', '#eef2f6', 0.10, 0.44))
            c.over('#ffffff', band(0.38, 0.46))
            rng = c.rng
            for _ in range(20):
                c.over('#ffffff', ell(x + 0.08 * (rng.random() - 0.5) * 2, 0.10 + 0.3 * rng.random(), 0.004))
        window_view(cv, rect(x - 0.07, 0.10, x + 0.07, 0.44), snow, frame='#6a5a4a', bars=[((x, 0.10), (x, 0.44)), ((x - 0.07, 0.27), (x + 0.07, 0.27))])
    # the great copper soup kettle, steaming; the cook ladling
    S(cv, union(ell(0.82, 0.76, 0.14, 0.12) * band(0.70, 9), rect(0.68, 0.64, 0.96, 0.72)), rgrad(0.76, 0.70, 0.2, '#f0a070', '#8a4520'), bv=0.03, gl=0.7, sh=0.4)
    S(cv, ell(0.82, 0.64, 0.14, 0.025), '#6a3a18', bv=0.004, sh=0, ol=0.5)
    smoke(cv, 0.80, 0.54, 0.08, 5, '#f4f2ee', 0.5, (0.01, -0.06))
    figure(cv, 0.66, 0.98, 0.40, d=1, pose='work', coat='#f4f0e4', legs='#3a3028', hat='toque')
    for (x, y) in ((0.58, 0.96), (0.52, 0.97)):
        S(cv, ell(x, y, 0.03, 0.015) * band(y - 0.002, 9), '#8a6038', bv=0.006, sh=0.3)
    # rows of men, women and children at spinning wheels
    for i, (x, s) in enumerate(((0.10, 0.30), (0.30, 0.30), (0.20, 0.38), (0.44, 0.36))):
        base = 0.74 + 0.20 * (s - 0.30) / 0.08 + 0.02 * (i % 2)
        wx = x + 0.08
        wheel(cv, wx, base - s * 0.34, s * 0.22, col='#7a5030', spokes=8)
        S(cv, line([(wx, base - s * 0.34), (wx - 0.02, base)], mw(0.008, 0.004)), '#5a3a20', bv=0.003, sh=0.2)
        figure(cv, x, base, s, d=1, pose='sit', coat=['#6a3a2a', '#3a4a6a', '#7a6a3a', '#5a3a4a'][i], robe=None if i % 2 else '#5a4a3a', legs='#3a3028', hat=['bonnet', 'hair', 'coif', 'cap'][i])


@event('town', 'renaissance', tod='noon', ground='#d8c8a8', horizon=0.70)
def hz_eb_silent_court(cv):
    cv.over(vgrad('#3a8ad8', '#a8d0f0', 0.0, 0.3), band(-1, 0.3))
    for x in (0.04, 0.96):                                                          # cypresses
        S(cv, ell(x, 0.36, 0.05, 0.24), '#1e4a2a', bv=0.02, gl=0.2, sh=0.3)
    S(cv, rect(0.08, 0.28, 0.92, 0.70), '#f0e8d8', bv=0.006, sh=0.3)               # tiled arcade
    for x in np.arange(0.14, 0.90, 0.16):
        D(cv, union(rect(x - 0.05, 0.40, x + 0.05, 0.70), ell(x, 0.40, 0.05, 0.05)), '#3a2a24', depth=-1)
    cv.over('#2a9ab0', rect(0.08, 0.30, 0.92, 0.36))
    cv.over('#e8f0f0', ells([(x, 0.33, 0.012, 0.012) for x in np.arange(0.10, 0.92, 0.04)]) * 0.8)
    S(cv, rect(0.42, 0.40, 0.58, 0.70), '#7a4a24', bv=0.01, gl=0.3, sh=0.3)       # the carved door
    cv.over('#c8a040', lines([((0.44, y), (0.56, y)) for y in np.arange(0.44, 0.70, 0.05)] + [((0.5, 0.40), (0.5, 0.70))], mw(0.006, 0.003)) * 0.8)
    for (x, hand) in ((0.36, 'both'), (0.64, 'stand')):                             # two deaf attendants in tall felt hats
        P = figure(cv, x, 0.82, 0.34, d=1 if x < 0.5 else -1, pose=hand, coat='#7a2a2a', robe='#7a2a2a', skin=SKINS[1], hat='toque', hatc='#e8e0cc')
    S(cv, rect(0.70, 0.82, 0.98, 0.88), '#b8862a', bv=0.006, gl=0.6, sh=0.35)     # the young sultan on a low throne
    S(cv, rect(0.72, 0.78, 0.96, 0.82), '#c02030', bv=0.006, gl=0.3, sh=0.2)
    figure(cv, 0.84, 0.86, 0.34, d=-1, pose='sit', coat='#e8c040', robe='#c02030', skin=SKINS[1], hat='turban', hatc='#f8f6f0')
    D(cv, ell(0.835, 0.585, 0.008), '#2a9ab0')
    crowd(cv, 0.0, 0.28, 0.86, 0.09, ['#2a5a6a', '#6a2a2a', '#c8a040'], hats=('turban',))   # silent courtiers


@event('lab', 'industrial')
def hz_eb_heavy_glass(cv):
    hall(cv, '#8a7a62', vgrad('#6a5a44', '#2a2218', 0.68, 1.0), back=(0.0, 0.0, 1.0, 0.68), vp=(0.5, 0.4))
    cv.mul(band(-1, 2), 0.3)
    S(cv, rect(0.04, 0.24, 0.48, 0.27), '#5a3a22', bv=0.004, sh=0.3)              # a shelf of crucibles
    for x in (0.10, 0.20, 0.30, 0.40):
        S(cv, poly([(x - 0.03, 0.17), (x + 0.03, 0.17), (x + 0.02, 0.24), (x - 0.02, 0.24)]), '#c8c0b0', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(-0.02, 0.70, 1.02, 0.76), '#5a3a22', bv=0.008, sh=0.35)           # the bench
    for x in (0.38, 0.62):                                                          # the iron poles of the horseshoe magnet
        S(cv, rect(x - 0.06, 0.50, x + 0.06, 0.70), vgrad('#5a5e66', '#22252a', 0.5, 0.7), bv=0.02, gl=0.6, sh=0.4)
        cv.over('#b8783a', lines([((x - 0.06, y), (x + 0.06, y)) for y in np.arange(0.53, 0.68, 0.015)], mw(0.006, 0.003)) * rect(x - 0.06, 0.52, x + 0.06, 0.68) * 0.8)
    S(cv, union(rect(0.32, 0.66, 0.68, 0.70)), '#2a2c30', bv=0.006, sh=0.3)
    S(cv, rect(0.24, 0.47, 0.76, 0.51), vgrad('#fff4a8', '#c8a838', 0.47, 0.51), bv=0.008, gl=0.9, sh=0.3)   # the bar of pale yellow glass
    S(cv, union(rect(0.08, 0.40, 0.18, 0.56), ell(0.13, 0.40, 0.05, 0.02)), '#3a3a40', bv=0.01, gl=0.5, sh=0.35)   # the lamp
    cv.add('#fff0b0', blur(poly([(0.18, 0.47), (0.80, 0.47), (0.80, 0.51), (0.18, 0.51)]), 0.01) * 0.7)
    cv.glow(ell(0.17, 0.49, 0.02), '#fff0b0', 0.04, 0.9)
    S(cv, union(rect(0.80, 0.46, 0.86, 0.52), rect(0.86, 0.47, 0.90, 0.51)), BRASS, bv=0.006, gl=0.7, sh=0.3)   # polarizing eyepiece
    figure(cv, 0.86, 0.99, 0.50, d=-1, pose='bow', coat='#1e1c22', legs='#26242a', hat='hair', hatc='#6a5a4a')   # the bearded chemist bending over it
    lightpool(cv, 0.5, 0.5, 0.5, '#ffe08a', 0.3)


@event('city', 'industrial', tod='day', ground='#8a8680', horizon=0.62)
def hz_eb_empty_tomb(cv):
    cv.over(vgrad('#a8acb4', '#d8d8d8', 0.0, 0.62), band(-1, 0.62))                # a muted sky
    for x0 in (XL, 0.72):                                                           # the wide street's stone fronts
        S(cv, rect(x0, 0.14, x0 + 0.36, 0.62), '#b8b0a0', bv=0.008, sh=0.2)
        D(cv, union(*[rect(x0 + 0.04 + 0.08 * k, 0.20 + 0.12 * r, x0 + 0.08 + 0.08 * k, 0.28 + 0.12 * r) for k in range(4) for r in range(3)]), '#6a6a6a', depth=-1)
    pale = '#e8e4d8'                                                                # the tall plain pylon, the empty tomb on top
    S(cv, poly([(0.38, 0.70), (0.40, 0.22), (0.60, 0.22), (0.62, 0.70)]), vgrad(lighten(pale, 0.1), darken(pale, 0.15), 0.2, 0.7), bv=0.01, gl=0.2, sh=0.35)
    S(cv, rect(0.36, 0.16, 0.64, 0.22), pale, bv=0.006, sh=0.3)
    S(cv, union(rect(0.42, 0.10, 0.58, 0.16), ell(0.50, 0.10, 0.08, 0.015)), pale, bv=0.006, gl=0.3, sh=0.3)
    for (x, y) in ((0.42, 0.66), (0.50, 0.68), (0.58, 0.66), (0.38, 0.70), (0.62, 0.70), (0.46, 0.72), (0.54, 0.72)):   # poppy wreaths
        S(cv, ring(x, y, 0.03, 0.022, mw(0.016, 0.01)), '#3a5a2a', bv=0.004, gl=0.2, sh=0.25)
        cv.over('#c8101a', ells([(x + 0.03 * math.cos(a), y + 0.022 * math.sin(a), 0.007, 0.006) for a in np.linspace(0, 6, 7)]))
    crowd(cv, XL, XR, 0.82, 0.10, ['#2a2a2e', '#3a3a3e', '#26262a', '#3a342e'], hats=('bowler', 'top', 'bonnet', 'cap', 'hair'))


@event('sea', 'atomic', tod='day', horizon=0.34, clouds=0.6)
def hz_eb_mulberry(cv):
    cv.over('#8a9098', band(-1, 0.34) * 0.45)
    S(cv, poly([(XL, 0.34), (0.2, 0.30), (0.4, 0.33), (0.7, 0.29), (XR, 0.33), (XR, 0.36), (XL, 0.36)]), '#a8a490', bv=0.006, sh=0.1)   # the French coast
    cv.over(vgrad('#6a7a84', '#2a3a44', 0.36, 1.0), band(0.36, 1.02))
    for k, x in enumerate(np.arange(XL, XR, 0.13)):                                # the line of sunken caissons
        S(cv, rect(x, 0.42 - 0.002 * k, x + 0.11, 0.46), '#a8a8a0', bv=0.006, gl=0.2, sh=0.3)
    cv.add('#ffffff', band(0.46, 0.47) * 0.3)
    # floating steel roadways snaking to the shore on pontoons
    path = [(0.40, 0.98), (0.30, 0.80), (0.42, 0.62), (0.34, 0.48), (0.40, 0.36)]
    S(cv, curve(path, mw(0.05, 0.03)), '#6a6e72', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#3a3e42', lines([((x - 0.03, y), (x + 0.03, y)) for (x, y) in bez((0.40, 0.98), (0.20, 0.70), (0.40, 0.40), 14)], mw(0.006, 0.003)) * 0.6)
    for (x, y) in ((0.34, 0.80), (0.38, 0.64)):
        S(cv, rect(x - 0.03, y - 0.04, x + 0.03, y), '#4a5a3a', bv=0.006, gl=0.3, sh=0.3)    # lorries
        wheel(cv, x - 0.02, y, 0.008, col='#1a1a1a', spokes=0)
        wheel(cv, x + 0.02, y, 0.008, col='#1a1a1a', spokes=0)
    S(cv, rect(0.56, 0.52, 0.82, 0.60), '#7a7e82', bv=0.008, gl=0.3, sh=0.35)      # a square pierhead, a cargo ship unloading
    ship(cv, 0.78, 0.50, 0.36, kind='tug', d=-1, hull='#4a5058', upper='#8a9098')
    crane(cv, 0.62, 0.52, 0.18, col='#8a8e92', d=1)
    S(cv, blobm(0.12, 0.88, 0.08, 0.04, cv.rng), '#8a8880', bv=0.01, sh=0.3)        # old concrete in the surf
    S(cv, blobm(0.82, 0.90, 0.10, 0.04, cv.rng), '#8a8880', bv=0.01, sh=0.3)
    cv.add('#ffffff', ring(0.12, 0.89, 0.10, 0.03, mw(0.006, 0.003)) * 0.4)


@event('harbour', 'atomic', tod='day', horizon=0.40, clouds=0.6, water='#4a5a64')
def hz_eb_halibut_treaty(cv):
    cv.over('#b8bec4', band(-1, 0.40) * 0.5)
    ridge(cv, [(XL, 0.30), (0.1, 0.20), (0.3, 0.26), (0.55, 0.16), (0.8, 0.24), (XR, 0.20)], '#2a4030', '#1a2a20')     # dark forested hills
    rng = cv.rng
    cv.over('#14241a', ells([(XMIN + (XMAX - XMIN) * rng.random(), 0.22 + 0.14 * rng.random(), 0.012, 0.03) for _ in range(60)]) * 0.8)
    cv.over('#e8eef2', ells([(XMIN + (XMAX - XMIN) * rng.random(), 0.20 + 0.06 * rng.random(), 0.02, 0.006) for _ in range(20)]) * 0.6)
    for (x, s) in ((0.16, 0.34), (0.50, 0.38), (0.86, 0.34)):                      # wooden halibut schooners moored in a row
        ship(cv, x, 0.60, s, kind='schooner', d=1, hull='#2a2a2e', trim='#c8c0a8', sail='#d8d2c4')
        for k in range(3):                                                         # dories stacked on deck
            S(cv, poly([(x - s * 0.20, 0.545 - 0.012 * k), (x + s * 0.10, 0.545 - 0.012 * k), (x + s * 0.06, 0.556 - 0.012 * k), (x - s * 0.16, 0.556 - 0.012 * k)]),
              ('#c8a060', '#a8b4a0', '#c8a060')[k], bv=0.003, sh=0.15, ol=0.35)
    S(cv, poly([(XL, 0.64), (XR, 0.66), (XR, 1.05), (XL, 1.05)]), vgrad('#8a7a64', '#5a4a3a', 0.64, 1.0), bv=0.008, sh=0.3)   # the wharf
    cv.over('#3a2e24', lines([((x, 0.64), (x - 0.06, 1.0)) for x in np.arange(XL, XR, 0.08)], mw(0.004, 0.002)) * 0.5)
    m = blob([(XL, 0.70), (0.3, 0.66), (0.6, 0.72), (XR, 0.68), (XR, 0.86), (0.5, 0.82), (XL, 0.90)])
    cv.over('#f4f6f8', m * 0.85)                                                   # snow on the wharf
    cv.over('#f4f6f8', blob([(0.6, 0.94), (0.8, 0.90), (1.1, 0.94), (1.1, 1.1), (0.6, 1.1)]) * 0.8)
    for (x, col, hat) in ((0.38, '#2a2a30', 'bowler'), (0.54, '#4a3a2a', 'top')):     # two officials in overcoats with a folder
        P = figure(cv, x, 0.98, 0.44, d=1, pose='walk' if x < 0.5 else 'hold', coat=col, robe=col, skin=SKINS[0], hat=hat)
    S(cv, rect(0.58, 0.62, 0.64, 0.68), '#c8a878', bv=0.004, sh=0.2)
    for _ in range(40):
        x, y = rng.random(), rng.random()
        cv.over('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * 0.7)


@event('lab', 'information')
def hz_eb_names_for_the_bones(cv):
    hall(cv, '#e8eef2', vgrad('#c8d0d8', '#8a96a2', 0.66, 1.0), back=(0.0, 0.0, 1.0, 0.66), vp=(0.5, 0.4))

    def seq(c):
        c.fill(vgrad('#0a1420', '#14283a', 0.08, 0.40))
        rng = c.rng
        cols = ['#4ad06a', '#4a8aff', '#ffd04a', '#ff5a4a']
        for r in range(6):
            x = 0.30
            while x < 0.84:
                c.over(cols[int(rng.integers(4))], rect(x, 0.12 + r * 0.045, x + 0.012, 0.145 + r * 0.045))
                x += 0.016
    screen(cv, 0.28, 0.08, 0.86, 0.40, seq)
    S(cv, poly([(-0.02, 0.68), (1.02, 0.68), (1.02, 0.74), (-0.02, 0.74)]), '#f2f4f6', bv=0.008, gl=0.3, sh=0.4)     # the bench
    S(cv, rect(0.48, 0.60, 0.66, 0.64), '#c8ccd2', bv=0.004, sh=0.3)                # tube rack
    for x in np.arange(0.50, 0.66, 0.025):
        S(cv, rrect(x - 0.006, 0.54, x + 0.006, 0.62, 0.006), '#e0f0f8', bv=0.003, gl=0.8, sh=0.1)
        D(cv, rect(x - 0.005, 0.58, x + 0.005, 0.61), '#e8c8a0')
    S(cv, union(ell(0.40, 0.675, 0.03, 0.01), ell(0.43, 0.672, 0.012, 0.012), ell(0.37, 0.678, 0.01, 0.01)), '#f0e8d0', bv=0.006, gl=0.3, sh=0.3)   # the bone fragment
    S(cv, rect(0.76, 0.56, 0.98, 0.68), '#8a6a4a', bv=0.006, sh=0.3)              # the side table: an old sepia photograph
    S(cv, rect(0.78, 0.48, 0.96, 0.62), '#f0e8d4', bv=0.004, sh=0.3)
    S(cv, rect(0.79, 0.49, 0.95, 0.61), vgrad('#c8a878', '#8a6a44', 0.49, 0.61), bv=0.002, sh=0, ol=0.2)
    busts(cv, [0.82, 0.92], 0.535, 0.03, ['#4a3420'], hats=('hair',))
    busts(cv, [0.80, 0.835, 0.87, 0.905, 0.94], 0.575, 0.02, ['#5a3e28'], hats=('hair',))
    figure(cv, 0.22, 1.02, 0.58, d=1, pose='offer', coat='#f8f8f6', legs='#3a4a5a', hat='hair', hatc='#2a1a10')    # the scientist, white coat and mask
    D(cv, ell(0.24, 0.53, 0.03, 0.02), '#c8e0f0')


@event('snow', 'information', tod='night', horizon=0.42)
def hz_eb_neutrino_alert(cv):
    cv.fill(vgrad('#060a24', '#2a3a7a', 0.0, 0.42))
    starsky(cv, band(-1, 0.40), 60)
    cv.add('#e8d8ff', ell(0.24, 0.12, 0.05, 0.02) * 0.8)                            # the far galaxy, its jet pointing at us
    cv.glow(ell(0.24, 0.12, 0.012), '#ffffff', 0.02, 1.0)
    cv.add('#a8c8ff', blur(poly([(0.24, 0.12), (0.30, 0.30), (0.34, 0.28)]), 0.01) * 0.6)
    cv.over(vgrad('#e8f0f8', '#c8d4e4', 0.42, 0.52), band(0.40, 0.52))              # the white ice surface
    for x in (0.52, 0.80):
        S(cv, rect(x - 0.01, 0.40, x + 0.01, 0.48), '#5a5e66', bv=0.003, sh=0.2)
    S(cv, rect(0.46, 0.28, 0.86, 0.41), '#4a5262', bv=0.01, gl=0.3, sh=0.3)       # the laboratory on stilts, lit
    for x in np.arange(0.49, 0.84, 0.05):
        window_lit(cv, x, 0.31, x + 0.03, 0.35, '#ffd890', bars=False)
    cv.over(vgrad('#9ab0d0', '#1a2a5a', 0.52, 1.0), band(0.52, 1.02))              # the cutaway: deep clear ice
    S(cv, rect(XL, 0.515, XR, 0.53), '#f4f8fc', bv=0.004, sh=0.2)
    strings_of_dom(cv, np.arange(0.08, 1.0, 0.12), 0.56, 0.98, 7)
    cv.add('#5ab0ff', blur(line([(0.18, 0.62), (0.70, 0.94)], 0.006), 0.006) * 1.0)     # one thin streak of blue light
    cv.glow(line([(0.18, 0.62), (0.70, 0.94)], 0.004), '#3a8aff', 0.03, 0.8)


@event('moon', 'transhuman', horizon=0.60, sky_body='earth', sky_pos=(0.86, 0.54, 0.06))
def hz_eb_dry_glass(cv):
    S(cv, ell(0.24, 0.40, 0.18, 0.20), rgrad(0.20, 0.36, 0.25, '#f4f6f8', '#8a909a'), bv=0.02, gl=0.8, sh=0.3, depth=-1)   # the solar furnace dish
    S(cv, rect(0.23, 0.58, 0.25, 0.80), '#8a8e96', bv=0.003, sh=0.3)
    cv.add('#fff4c0', blur(poly([(0.30, 0.34), (0.52, 0.66), (0.54, 0.62)]), 0.01) * 0.6)    # focused light on the crucible
    S(cv, union(ell(0.54, 0.70, 0.08, 0.03), rect(0.46, 0.64, 0.62, 0.70)), '#3a3a40', bv=0.008, gl=0.5, sh=0.4)
    S(cv, ell(0.54, 0.64, 0.07, 0.02), '#ff8a2a', bv=0.006, gl=0.5, sh=0)
    cv.glow(ell(0.54, 0.64, 0.06, 0.02), '#ff7a1a', 0.04, 1.0)
    for x in np.arange(0.62, 0.98, 0.07):                                            # rollers drawing a beam of dark green glass
        S(cv, ell(x, 0.73, 0.018), '#8a8e96', bv=0.006, gl=0.6, sh=0.3)
    S(cv, rect(0.60, 0.70, 1.02, 0.715), vgrad('#5a8a6a', '#1a3a2a', 0.70, 0.715), bv=0.004, gl=0.9, sh=0.3)
    cv.glow(rect(0.60, 0.70, 0.66, 0.715), '#ff8a2a', 0.02, 0.6)
    S(cv, union(rect(0.04, 0.78, 0.06, 0.94), rect(0.40, 0.78, 0.42, 0.94), rect(0.04, 0.78, 0.42, 0.80)), '#9aa0a8', bv=0.004, gl=0.4, sh=0.3)   # a test frame
    S(cv, rect(0.06, 0.84, 0.40, 0.86), vgrad('#5a8a6a', '#1a3a2a', 0.84, 0.86), bv=0.004, gl=0.9, sh=0.2)
    spacesuit(cv, 0.18, 0.99, 0.26, d=1, pose='hold')
    spacesuit(cv, 0.52, 0.98, 0.28, d=-1, pose='point')


@event('habitat', 'transhuman')
def hz_eb_class_born_aboard(cv):
    cv.fill(vgrad('#f4f6f2', '#dce4dc', 0.0, 1.0))

    def view(c):                                                                     # the habitat floor curving up into the sky
        c.fill(vgrad('#8ab8d8', '#e8f0e4', 0.06, 0.40))
        m = np.clip((YN - (0.40 - 2.2 * (XN - 0.5) ** 2)) * 80, 0, 1)
        c.over(vgrad('#9ac880', '#5a8a48', 0.1, 0.40), m)
        for x in (0.12, 0.30, 0.70, 0.88):
            yy = 0.40 - 2.2 * (x - 0.5) ** 2
            c.over('#f0e8d8', rect(x - 0.015, yy - 0.01, x + 0.015, yy + 0.005))
    window_view(cv, rect(0.04, 0.06, 0.96, 0.40), view, frame='#c8ccd0', bars=[((0.35, 0.06), (0.35, 0.40)), ((0.65, 0.06), (0.65, 0.40))])
    S(cv, rect(0.56, 0.44, 0.84, 0.66), '#f8f8f6', bv=0.006, sh=0.3)                # the picture of Earth with clouds and rain
    K.planet(cv, 0.64, 0.55, 0.07, 'earth')
    S(cv, ell(0.76, 0.50, 0.05, 0.025), '#9aa4ae', bv=0.01, sh=0.1)
    cv.over('#4a8ad8', lines([((0.73 + 0.02 * k, 0.53), (0.72 + 0.02 * k, 0.58)) for k in range(4)], mw(0.006, 0.003)))
    figure(cv, 0.90, 0.92, 0.46, d=-1, pose='point', coat='#3a6a8a', legs='#4a4a54', hat='bun', hatc='#5a3a20')    # the teacher
    for i, x in enumerate((0.10, 0.28, 0.46, 0.64)):                                 # a row of young children at low desks
        S(cv, rect(x - 0.07, 0.82, x + 0.07, 0.85), '#d8c8a8', bv=0.004, sh=0.3)
        figure(cv, x - 0.03, 0.96, 0.24, d=1, pose='sit', coat=['#e86a4a', '#4aa86a', '#f0c040', '#6a7ad8'][i], legs='#4a4a54',
               hat=['hair', 'bun', 'long', 'hair'][i], skin=SKINS[(i * 2) % 5])


@event('habitat', 'transhuman')
def hz_eb_meal_paid_forward(cv):
    hall(cv, '#dcd8cc', vgrad('#a8a49a', '#6a665e', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.4))

    def crops(c):                                                                  # rows of green crops under lamps
        c.fill(vgrad('#2a2e2a', '#3a4a3a', 0.06, 0.36))
        for y in (0.18, 0.26, 0.34):
            for x in np.arange(0.40, 0.98, 0.04):
                S(c, ell(x, y, 0.022, 0.016), '#5ac050', bv=0.006, gl=0.3, sh=0.1)
        for x in np.arange(0.44, 0.98, 0.14):
            c.over('#fff0c0', rect(x - 0.04, 0.08, x + 0.04, 0.095))
            c.add('#ffe8a0', blur(poly([(x - 0.04, 0.095), (x + 0.04, 0.095), (x + 0.07, 0.34), (x - 0.07, 0.34)]), 0.02) * 0.25)
    window_view(cv, rect(0.38, 0.06, 0.98, 0.36), crops, frame='#9aa0a8')
    S(cv, rect(0.02, 0.06, 0.32, 0.40), '#8a6a4a', bv=0.006, sh=0.3)               # the wall board of small paper tickets
    for r in range(5):
        for c in range(5):
            x, y = 0.04 + c * 0.056, 0.08 + r * 0.062
            S(cv, rot(rect(x, y, x + 0.044, y + 0.044), (r * 7 + c * 11) % 9 - 4, x + 0.022, y + 0.022), ('#fff8e0', '#f8f0d8', '#fffcf0')[(r + c) % 3], bv=0.002, sh=0.15, ol=0.25)
            cv.over('#c83a2a', ell(x + 0.022, y + 0.004, 0.005))
    S(cv, rect(0.30, 0.56, 0.98, 0.62), '#c8ccd2', bv=0.008, gl=0.6, sh=0.35)      # the serving counter, brushed steel
    S(cv, rect(0.30, 0.62, 0.98, 0.74), '#9aa0a8', bv=0.006, gl=0.4, sh=0.2)
    figure(cv, 0.78, 0.74, 0.38, d=-1, pose='offer', coat='#f4f4f0', legs='#3a3a40', hat='toque')                # the cook
    S(cv, ell(0.62, 0.52, 0.045, 0.02) * band(0.51, 9), '#e8e4dc', bv=0.008, gl=0.6, sh=0.2)                     # a steaming bowl
    smoke(cv, 0.62, 0.46, 0.03, 3, '#ffffff', 0.5, (0.0, -0.04))
    figure(cv, 0.50, 0.98, 0.42, d=1, pose='offer', coat='#4a6a8a', legs='#4a6a8a', hat='hair', hatc='#3a2a1a')   # the tired young worker in overalls
    S(cv, poly([(-0.02, 0.84), (0.34, 0.84), (0.36, 0.88), (-0.02, 0.88)]), '#c8a070', bv=0.006, gl=0.3, sh=0.35)   # residents at a long table
    busts(cv, [0.04, 0.14, 0.24], 0.82, 0.10, ['#8a4a3a', '#3a6a4a', '#c8a040', '#5a5a8a'], hats=('hair', 'bun', 'long'))
    S(cv, poly([(-0.02, 0.84), (0.34, 0.84), (0.36, 0.88), (-0.02, 0.88)]), '#c8a070', bv=0.006, gl=0.3, sh=0.35)
    lightpool(cv, 0.5, 0.5, 0.6, '#ffd890', 0.2)


@event('habitat', 'transhuman')
def hz_eb_midwinter_greetings(cv):
    hall(cv, '#c8ccd4', vgrad('#7a808a', '#3a3e46', 0.62, 1.0), back=(0.10, 0.06, 0.90, 0.62), vp=(0.5, 0.36), ceil='#5a606a')
    cv.mul(band(-1, 2), 0.3)

    def far(c):
        c.fill('#020308')
        starsky(c, ell(0.18, 0.22, 0.09), 15)
        glowdot(c, 0.20, 0.20, 0.008, '#fff8e8', 1.0)                                 # the Sun, small and far
    window_view(cv, ell(0.18, 0.22, 0.09), far, frame='#9aa0a8')

    def dots(c):
        c.fill('#0a0e1a')
        for (x, y) in ((0.48, 0.16), (0.62, 0.22), (0.56, 0.30), (0.70, 0.14), (0.74, 0.28)):
            glowdot(c, x, y, 0.008, '#ffe8a0', 0.8)
    screen(cv, 0.42, 0.10, 0.80, 0.36, dots)
    S(cv, rot(rect(0.66, 0.24, 0.78, 0.36), -8, 0.72, 0.30), '#fff8e8', bv=0.004, sh=0.3)    # the hand-drawn card pinned to it
    cv.over('#c83a2a', rot(curve([(0.68, 0.32), (0.72, 0.27), (0.76, 0.32)], mw(0.008, 0.004)), -8, 0.72, 0.30))
    cv.over('#3a8a4a', rot(poly([(0.72, 0.26), (0.70, 0.31), (0.74, 0.31)]), -8, 0.72, 0.30))
    S(cv, poly([(0.06, 0.66), (0.94, 0.66), (1.0, 0.82), (0.0, 0.82)]), vgrad('#ffffff', '#d8d8d4', 0.66, 0.82), bv=0.01, gl=0.2, sh=0.35)   # the long table, white cloth
    for x in (0.24, 0.50, 0.76):                                                      # candles in sealed lanterns
        S(cv, rrect(x - 0.02, 0.60, x + 0.02, 0.68, 0.01), '#e8f4fc', bv=0.006, gl=0.9, sh=0.2)
        cv.glow(ell(x, 0.635, 0.01), '#ffcc66', 0.04, 1.0)
        lightpool(cv, x, 0.66, 0.25, '#ffc060', 0.35)
    xs = [0.06, 0.20, 0.34, 0.66, 0.80, 0.94]
    for i, x in enumerate(xs):                                                        # a crew in their best clothes raising cups
        P = figure(cv, x, 0.98, 0.44, d=1 if x < 0.5 else -1, pose='raise', coat=['#8a2a3a', '#2a4a7a', '#e8e0d0', '#3a6a4a', '#6a3a7a', '#c8a040'][i],
                   legs='#2a2a30', hat=['hair', 'bun', 'long', 'hair', 'bun', 'hair'][i], skin=SKINS[i % 5])
        hx, hy = P['a1'][1]
        S(cv, rect(hx - 0.012, hy - 0.04, hx + 0.012, hy), '#f0f0ee', bv=0.004, gl=0.6, sh=0.2)


@event('habitat', 'stellar')
def hz_eb_new_accent(cv):
    cv.fill(vgrad('#3a2e48', '#5a5a6a', 0.0, 1.0))
    for x in np.arange(0.06, 1.0, 0.18):                                              # grow lights
        S(cv, rect(x - 0.06, 0.04, x + 0.06, 0.07), '#e8e0f8', bv=0.004, gl=0.5, sh=0.2)
        cv.add('#f0b0ff', blur(poly([(x - 0.05, 0.07), (x + 0.05, 0.07), (x + 0.12, 0.70), (x - 0.12, 0.70)]), 0.03) * 0.18)

    def sun(c):
        c.fill('#020308')
        starsky(c, rect(0.70, 0.12, 0.94, 0.30), 12)
        glowdot(c, 0.84, 0.20, 0.006, '#fffaf0', 1.0)
    window_view(cv, rect(0.70, 0.12, 0.94, 0.30), sun, frame='#8a8a98')
    cv.over(vgrad('#5a8a3a', '#2a4a1e', 0.70, 1.0), band(0.70, 1.02))                 # the garden module's beds
    for x in np.arange(0.02, 1.0, 0.07):
        S(cv, ells([(x, 0.70, 0.03, 0.03), (x + 0.02, 0.68, 0.025, 0.025)]), '#4aa040', bv=0.01, gl=0.3, sh=0.2)
    for (pts, col) in (([(0.18, 0.52), (0.30, 0.44), (0.42, 0.50), (0.52, 0.42)], '#c890ff'),          # speech as drifting ribbons
                       ([(0.52, 0.48), (0.42, 0.40), (0.32, 0.46), (0.22, 0.38)], '#ffb070'),
                       ([(0.40, 0.56), (0.52, 0.34), (0.66, 0.38), (0.74, 0.30)], '#80e0ff')):
        S(cv, curve(pts, mw(0.014, 0.008)), col, bv=0.004, gl=0.5, sh=0, ol=0.2)
        cv.glow(curve(pts, 0.006), col, 0.01, 0.4)
    for i, (x, d_) in enumerate(((0.16, 1), (0.30, 1), (0.50, -1))):                  # children laughing
        figure(cv, x, 0.92, 0.30, d=d_, pose='both' if i == 1 else 'raise', coat=['#e8d8b8', '#c8d8e8', '#d8e8c8'][i], legs='#6a6a7a',
               hat=['hair', 'bun', 'long'][i], skin=SKINS[(i * 2 + 1) % 5])
    P = figure(cv, 0.82, 0.99, 0.48, d=-1, pose='hold', coat='#5a4a6a', legs='#3a3444', hat='hair', hatc='#c8c4bc')   # the puzzled linguist
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.03, hy - 0.02, hx + 0.005, hy + 0.03), '#2a2a30', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rect(0.88, 0.62, 0.94, 0.70), '#e8e4d8', bv=0.003, sh=0.2)


@event('space', 'stellar')
def hz_eb_street_overhead(cv):
    cv.fill(vgrad('#a8c8e0', '#d8e8f0', 0.0, 1.0))
    # overhead: the far side of the cylinder, roofs and fields hanging upside down in blue haze
    m_top = np.clip(((0.16 + 1.6 * (XN - 0.5) ** 2) - YN) * 80, 0, 1)
    cv.over(vgrad('#5a8a58', '#8ab0a0', 0.0, 0.30), m_top)
    for x in np.arange(0.06, 1.0, 0.10):
        yy = 0.16 + 1.6 * (x - 0.5) ** 2
        cv.over('#e8e0d4', rect(x - 0.02, yy - 0.025, x + 0.02, yy - 0.002) * 0.85)
        cv.over('#b0603a', poly([(x - 0.024, yy - 0.002), (x, yy + 0.02), (x + 0.024, yy - 0.002)]) * 0.85)
    cv.over('#c8e4ff', blur(band(0.22, 0.34), 0.03) * 0.35)                           # haze
    for (y0, c) in ((0.40, '#f8fae8'),):                                              # the long bright window strip, seen edge-on running away
        cv.add(c, poly([(0.46, 0.34), (0.54, 0.34), (0.70, 0.40), (0.30, 0.40)]) * 0.5)
    # the valley floor rising on both sides
    m = np.clip((YN - (0.50 - 1.8 * (XN - 0.5) ** 2)) * 80, 0, 1)
    cv.over(vgrad('#9acc78', '#4a8a38', 0.3, 1.0), m)
    for x in (0.08, 0.20, 0.80, 0.92):                                               # houses on the rising slopes
        yy = 0.50 - 1.8 * (x - 0.5) ** 2
        house(cv, x, yy + 0.02, 0.06, 0.04, wall='#f0e8d8', roof='gable', roofc='#b05a3a', windows='none', door=False)
    S(cv, curve([(0.50, 0.50), (0.44, 0.62), (0.56, 0.76), (0.46, 1.02)], mw(0.05, 0.03)), '#d8c8a8', bv=0.006, sh=0.1)   # the winding street
    for (x, y) in ((0.24, 0.66), (0.32, 0.72), (0.70, 0.64), (0.78, 0.74), (0.20, 0.82), (0.84, 0.86)):   # orchards
        S(cv, rect(x - 0.005, y, x + 0.005, y + 0.04), '#5a4030', bv=0.002, sh=0.2)
        S(cv, ell(x, y - 0.01, 0.035, 0.03), '#3a7a2a', bv=0.01, gl=0.2, sh=0.2)
    for (x, d_) in ((0.60, -1), (0.66, -1), (0.36, 1)):                               # tiny people in the park looking up
        figure(cv, x, 0.92 + 0.02 * (x > 0.5), 0.12, d=d_, pose='point' if x == 0.6 else 'stand', coat='#c84a3a' if x < 0.5 else '#3a5a8a', legs='#3a3a40')


if __name__ == '__main__':
    run('icons_r11_eb', ICONS, 'r11_eb', procs=4)
