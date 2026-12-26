"""Round 11 "Grandeur" - painter r11-art-e2: story batch EC (20 story pictures, staging/EC/art_EC.tsv).

Story helpers come from icons_r11_ea.py (and the people of icons_r11_wm.py).

    $env:PAINT_MODE='event'; python icons_r11_ec.py [ids] --procs 4; Remove-Item Env:PAINT_MODE
        -> art/out/r11_ec/event/<id>.png and the sheets art/out/r11_ec/r11_ec_event_N.png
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


def saucer_lamp(cv, x, y, s):
    S(cv, ell(x, y, s, s * 0.4) * band(y - s * 0.1, 9), '#b8603a', bv=0.003, sh=0.1, ol=0.35)
    cv.glow(ell(x, y - s * 0.6, s * 0.4), '#ffb040', s * 2.5, 0.9)
    cv.over('#fff0a0', ell(x, y - s * 0.55, s * 0.25, s * 0.45))


def albatross(cv, cx, base, s, d=1):
    """A great albatross sitting on its mud nest: white body, dark wings folded, pale pink bill."""
    S(cv, union(ell(cx, base - s * 0.12, s * 0.5, s * 0.14) * band(base - s * 0.2, 9), rect(cx - s * 0.5, base - s * 0.18, cx + s * 0.5, base - s * 0.08)), '#6a5a42', bv=0.01, gl=0.1, sh=0.35)
    body = ell(cx, base - s * 0.34, s * 0.40, s * 0.20)
    head = ell(cx + d * s * 0.34, base - s * 0.54, s * 0.12, s * 0.11)
    S(cv, union(body, head, taper([(cx + d * s * 0.22, base - s * 0.40), (cx + d * s * 0.32, base - s * 0.52)], s * 0.16, s * 0.12)), '#f8f8f4', bv=s * 0.08, gl=0.3, sh=0.35)
    D(cv, ell(cx - d * s * 0.06, base - s * 0.36, s * 0.34, s * 0.11), '#3a3a40')
    S(cv, poly([(cx + d * s * 0.42, base - s * 0.56), (cx + d * s * 0.66, base - s * 0.50), (cx + d * s * 0.42, base - s * 0.50)]), '#f0c0b0', bv=0.004, sh=0.1)
    D(cv, ell(cx + d * s * 0.37, base - s * 0.56, s * 0.018), '#101010')


def bunk(cv, x0, y0, x1, y1):
    """A padded sleep bay with a sleeper under a thin silver blanket (crew in torpor)."""
    S(cv, rrect(x0, y0, x1, y1, 0.02), '#c8d0d8', bv=0.008, gl=0.3, sh=0.3, depth=-1)
    S(cv, ell(x0 + 0.04, (y0 + y1) / 2, 0.022, 0.024), SKINS[1], bv=0.008, sh=0.1)
    S(cv, rrect(x0 + 0.06, y0 + (y1 - y0) * 0.2, x1 - 0.02, y1 - (y1 - y0) * 0.15, 0.015), vgrad('#f4f6fa', '#9aa4b0', y0, y1), bv=0.01, gl=0.9, sh=0.15)
    cv.over('#2a3a4a', lines([((x0 + 0.04, y0), (x0 + 0.06, y0 - 0.03)), ((x0 + 0.08, y0), (x0 + 0.12, y0 - 0.03))], mw(0.004, 0.002)) * 0.7)


def robot_crawler(cv, cx, cy, s, ang=0, col='#e0a030'):
    """A squat many-armed maintenance robot clinging to a truss."""
    body = rot(rrect(cx - s * 0.3, cy - s * 0.18, cx + s * 0.3, cy + s * 0.18, s * 0.08), ang, cx, cy)
    for k in range(4):
        a = math.radians(200 + 45 * k + ang)
        ex, ey = cx + s * 0.52 * math.cos(a), cy - s * 0.52 * math.sin(a) * -1
        S(cv, taper([(cx, cy), ((cx + ex) / 2, (cy + ey) / 2 - s * 0.1), (ex, ey)], s * 0.08, s * 0.05), '#6a6e76', bv=0.004, gl=0.4, sh=0.2)
    S(cv, body, col, bv=0.01, gl=0.6, sh=0.3)
    glowdot(cv, cx + s * 0.15, cy - s * 0.05, s * 0.04, '#7affd0', 0.8)


# ===================================================================================== the 20 stories
@event('night', 'ancient', horizon=0.50)
def hz_ec_feast_of_lamps(cv):
    cv.fill(vgrad('#040a26', '#142458', 0.0, 0.50))
    starsky(cv, band(-1, 0.4), 50)
    S(cv, poly([(0.62, 0.50), (0.66, 0.14), (0.80, 0.14), (0.84, 0.50)]), vgrad('#3a3a56', '#1e1e30', 0.1, 0.5), bv=0.01, sh=0.2)   # the temple pylon
    S(cv, poly([(0.86, 0.50), (0.88, 0.18), (1.0, 0.18), (1.04, 0.50)]), vgrad('#3a3a56', '#1e1e30', 0.1, 0.5), bv=0.01, sh=0.2)
    cv.over(vgrad('#0a1430', '#1a2a50', 0.50, 0.62), band(0.50, 0.62))                 # the Nile, a dark ribbon full of flames
    rng = cv.rng
    for _ in range(40):
        x = XMIN + (XMAX - XMIN) * rng.random()
        cv.add('#ffb040', ell(x, 0.52 + 0.09 * rng.random(), 0.006, 0.002) * 0.8)
    for (x0, x1, y, h) in ((XL, 0.24, 0.80, 0.24), (0.20, 0.56, 0.74, 0.16)):         # whitewashed mud-brick houses
        S(cv, rect(x0, y - h, x1, y), vgrad('#5a5a7a', '#34344a', y - h, y), bv=0.008, sh=0.3)
        D(cv, rect((x0 + x1) / 2 - 0.03, y - 0.10, (x0 + x1) / 2 + 0.03, y), '#1a1420', depth=-1)
        for x in np.arange(max(x0, 0.0) + 0.03, x1, 0.05):                            # lamps on roof edges and doorsteps
            saucer_lamp(cv, x, y - h, 0.012)
            saucer_lamp(cv, x + 0.02, y + 0.01, 0.012)
    cv.over('#2a2232', band(0.80, 1.02))
    for x in np.arange(0.04, 1.0, 0.07):
        saucer_lamp(cv, x, 0.86 + 0.06 * ((x * 13) % 1), 0.016)
    busts(cv, [0.16, 0.30, 0.66, 0.80], 0.90, 0.11, ['#e8e0d0', '#c8b890', '#d8c8a0'], hats=('hair', 'veil', 'long'), dim=0.35)
    lightpool(cv, 0.5, 0.9, 0.6, '#ff9a30', 0.35)


@event('desert', 'ancient', tod='noon', horizon=0.40, ground='#c8a070')
def hz_ec_ice_house_of_terqa(cv):
    cv.over('#fff8ec', band(-1, 0.40) * 0.55)                                          # white-hot sky
    cv.over(vgrad('#8a6a44', '#6a5034', 0.40, 0.50), poly([(XL, 0.40), (XR, 0.38), (XR, 0.48), (XL, 0.50)]))   # the broad brown river
    S(cv, rect(XL, 0.18, 0.40, 0.56), vgrad('#d8a868', '#a07040', 0.18, 0.56), bv=0.01, sh=0.3)   # the mud-brick palace
    cv.over('#8a5a30', lines([((XL, y), (0.40, y)) for y in np.arange(0.20, 0.56, 0.03)], mw(0.004, 0.002)) * 0.4)
    D(cv, rect(0.14, 0.32, 0.24, 0.56), '#3a2414', depth=-1)
    # the deep shaded pit roofed with palm beams, steps going down
    S(cv, poly([(0.36, 0.66), (0.98, 0.62), (0.96, 0.80), (0.40, 0.84)]), '#1e140c', bv=0.01, sh=0, depth=-1)
    cv.over('#6a4a2a', lines([((0.44 + 0.07 * k, 0.64), (0.46 + 0.07 * k, 0.82)) for k in range(8)], mw(0.012, 0.006)) * poly([(0.60, 0.62), (0.98, 0.62), (0.96, 0.80), (0.62, 0.82)]))
    for k in range(4):
        S(cv, rect(0.38 + 0.04 * k, 0.66 + 0.035 * k, 0.48 + 0.04 * k, 0.69 + 0.035 * k), '#b88a5a', bv=0.004, sh=0.25)
    for (x, s) in ((0.34, 0.34), (0.50, 0.30)):                                         # servants carrying blocks of grey ice in straw
        P = figure(cv, x, 0.66 + s * 0.6, s, d=1, pose='carry', coat=SKINS[3], legs=SKINS[3], skin=SKINS[3], hat='hair')
        hx, hy = P['a1'][1]
        S(cv, rect(hx - 0.05, hy - 0.08, hx + 0.03, hy), '#c8d4dc', bv=0.01, gl=0.8, sh=0.3)
        cv.over('#d8b860', lines([((hx - 0.05, hy - 0.06 + 0.02 * k), (hx + 0.03, hy - 0.05 + 0.02 * k)) for k in range(3)], mw(0.005, 0.002)) * 0.8)
        D(cv, rect(x - s * 0.08, 0.66 + s * 0.6 - s * 0.5, x + s * 0.08, 0.66 + s * 0.6 - s * 0.34), '#f0e8d8')    # kilt
    P = figure(cv, 0.12, 0.98, 0.40, d=1, pose='hold', coat='#c03028', robe='#e8dcc0', skin=SKINS[2], hat='hair', hatc='#1a1410')   # the bearded king with a cup
    S(cv, ell(0.12 + 0.03, 0.66, 0.025, 0.035), '#1a1410', bv=0.006, sh=0)
    hx, hy = P['a1'][1]
    S(cv, union(ell(hx, hy - 0.02, 0.02, 0.012) * band(-9, hy - 0.015), rect(hx - 0.004, hy - 0.015, hx + 0.004, hy)), GOLD, bv=0.004, gl=0.8, sh=0.2)
    P = figure(cv, 0.86, 0.99, 0.36, d=-1, pose='kneel', coat='#f0ece0', robe='#f0ece0', skin=SKINS[3], hat='skull')   # the scribe with a clay tablet
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.05, hy - 0.05, hx + 0.01, hy + 0.01, 0.01), '#b88a5a', bv=0.006, sh=0.25)


@event('town', 'classical', tod='day', horizon=0.56, ground='#d8ccb0')
def hz_ec_snail_that_walked_alone(cv):
    for k in range(5):                                                                 # the theatre's tiers, full of spectators
        y = 0.18 + 0.075 * k
        S(cv, rect(XL, y, XR, y + 0.075), vgrad('#f4f0e6', '#c8c0b0', y, y + 0.075), bv=0.006, sh=0.2)
        if k < 4:
            busts(cv, list(np.arange(-0.02 + 0.03 * (k % 2), 1.04, 0.075)), y + 0.05, 0.035, ['#c83a2a', '#e8dcc0', '#3a6a8a', '#7a8a3a', '#c8a040'], hats=('hair', 'veil'))
    cv.over('#5a8a3a', ells([(x, 0.18, 0.02, 0.01) for x in np.arange(0.0, 1.0, 0.04)]) * 0.9)     # ivy garlands
    # the procession: the huge painted wooden snail on hidden wheels at its head
    sx, sb = 0.42, 0.88
    S(cv, poly([(sx - 0.34, sb), (sx + 0.22, sb), (sx + 0.30, sb - 0.04), (sx + 0.32, sb - 0.10), (sx + 0.26, sb - 0.12), (sx - 0.30, sb - 0.06)]), '#a8b878', bv=0.02, gl=0.8, sh=0.4)   # foot
    S(cv, union(line([(sx + 0.26, sb - 0.10), (sx + 0.30, sb - 0.24)], mw(0.016, 0.008)), line([(sx + 0.22, sb - 0.10), (sx + 0.22, sb - 0.22)], mw(0.016, 0.008))), '#a8b878', bv=0.004, gl=0.5, sh=0.2)
    for (x, y) in ((sx + 0.30, sb - 0.245), (sx + 0.22, sb - 0.225)):
        S(cv, ell(x, y, 0.014), '#3a3a2a', bv=0.004, gl=0.6, sh=0.1)
    S(cv, ell(sx - 0.04, sb - 0.22, 0.20, 0.17), rgrad(sx - 0.10, sb - 0.30, 0.26, '#f0b060', '#a8401e'), bv=0.03, gl=0.6, sh=0.4)   # painted shell
    cv.over('#5a2410', union(*[ring(sx - 0.04 + 0.02 * k, sb - 0.22 + 0.01 * k, 0.16 - 0.045 * k, 0.13 - 0.035 * k, mw(0.012, 0.006)) for k in range(3)]) * 0.8)
    cv.add('#ffffff', curve([(sx - 0.34, sb + 0.005), (sx - 0.60, sb + 0.01), (sx - 0.90, sb)], mw(0.016, 0.01)) * 0.5)    # the glistening wet trail
    cv.over('#c8c8b8', ell(sx - 0.08, sb + 0.02, 0.36, 0.02) * 0.4)
    horse(cv, 0.86, 0.88, 0.20, d=-1, col='#8a8278', kind='mule', legs='walk', head='high')    # garlanded donkeys
    cv.over('#5a8a3a', ring(0.95, 0.76, 0.03, 0.02, mw(0.008, 0.004)))
    figure(cv, 0.06, 0.99, 0.34, d=1, pose='point', coat='#7a2a6a', robe='#e8e0d0', skin=SKINS[1], hat='hair')     # the proud governor's crowd laughing
    figure(cv, 0.94, 0.98, 0.34, d=-1, pose='both', coat='#c83a2a', robe='#c83a2a', skin=SKINS[2], hat='hair')


@event('sea', 'classical', tod='dusk', horizon=0.44, water='#1a3a6a')
def hz_ec_divers_of_byzantium(cv):
    cv.over('#3a2a4a', band(-1, 0.44) * 0.35)
    S(cv, rect(XL, 0.18, 0.46, 0.46), vgrad('#8a8496', '#4a4656', 0.18, 0.46), bv=0.01, sh=0.3)    # the city walls
    for x in np.arange(XL, 0.46, 0.06):
        S(cv, rect(x, 0.15, x + 0.03, 0.18), '#7a7486', bv=0.004, sh=0.2)
    for x in (0.08, 0.30):
        S(cv, rect(x - 0.05, 0.08, x + 0.05, 0.46), '#7a7486', bv=0.008, sh=0.3)
        K.flame(cv, x, 0.08, 0.04)
        lightpool(cv, x, 0.10, 0.2, '#ffa040', 0.4)
    for (x, d_) in ((0.18, 1), (0.24, 1)):                                               # soldiers on the wall hauling on the rope
        figure(cv, x, 0.18, 0.12, d=d_, pose='brace', coat='#7a2a2a', legs='#4a3a30', hat='helmet', hatc='#a8a8b0')
    # the besieging galley drifting toward the walls without oars or sail
    galley_ship(cv, 0.72, 0.52, 0.48, d=-1, hull='#1e1a18', oars=False, mast=False)
    thin(cv, line([(0.50, 0.53), (0.42, 0.62), (0.28, 0.58), (0.22, 0.20)], mw(0.006, 0.003)), '#b89a6a')       # the rope from its hull
    cv.over('#0a1428', band(0.56, 1.02) * 0.45)                                           # dark water
    cv.add('#ffb060', lines([((x, 0.48 + 0.04 * (i % 3)), (x + 0.05, 0.48 + 0.04 * (i % 3))) for i, x in enumerate(np.arange(0.0, 0.5, 0.07))], mw(0.004, 0.002)) * 0.5)
    hx, hy = 0.64, 0.86                                                                  # a diver's head breaking the surface, a knife in his teeth
    S(cv, ell(hx, hy, 0.06, 0.065), SKINS[2], bv=0.02, gl=0.4, sh=0.2)
    S(cv, ell(hx - 0.01, hy - 0.035, 0.06, 0.04) * band(-9, hy - 0.02), '#1a1410', bv=0.01, gl=0.3, sh=0)
    S(cv, poly([(hx - 0.10, hy + 0.025), (hx + 0.09, hy + 0.02), (hx + 0.10, hy + 0.03), (hx - 0.10, hy + 0.035)]), '#d8dce2', bv=0.004, gl=0.8, sh=0.1)
    cv.add('#c8d8f0', ring(hx, hy + 0.06, 0.10, 0.02, mw(0.008, 0.004)) * 0.7)
    cv.over('#0e2244', band(hy + 0.06, 1.02) * 0.7)


@event('interior', 'medieval')
def hz_ec_eclipse_on_the_wall(cv):
    cv.fill('#0c0a08')
    S(cv, rect(0.02, 0.10, 0.18, 0.60), '#2a1e14', bv=0.006, sh=0, depth=-1)            # the closed shutter with its small hole
    glowdot(cv, 0.10, 0.30, 0.006, '#fff4d0', 1.0)
    cv.add('#fff0c0', blur(poly([(0.10, 0.295), (0.10, 0.305), (0.70, 0.44), (0.70, 0.24)]), 0.01) * 0.25)   # the thin white beam
    S(cv, rect(0.36, 0.0, 1.02, 0.72), vgrad('#2a2018', '#1a140e', 0.0, 0.72), bv=0, sh=0, ol=0)   # the far wall
    disc = sub(ell(0.70, 0.34, 0.12), ell(0.80, 0.27, 0.08))                            # the Sun with a dark bite out of it
    cv.over('#ffe8a0', disc)
    cv.glow(disc, '#ffc860', 0.04, 0.6)
    cv.over('#1a1008', ring(0.70, 0.34, 0.12, 0.12, mw(0.004, 0.002)) * 0.6)
    lightpool(cv, 0.70, 0.36, 0.5, '#ffb050', 0.3)
    S(cv, rect(-0.02, 0.72, 1.02, 1.02), vgrad('#2a2018', '#0e0a06', 0.72, 1.0), bv=0, sh=0, ol=0)
    P = figure(cv, 0.52, 0.98, 0.54, d=1, pose='point', coat='#161418', robe='#161418', skin=SKINS[1], hat='skull', hatc='#0e0e10')   # scholars in black gowns tracing its edge
    S(cv, line([P['a1'][1], (P['a1'][1][0] + 0.05, P['a1'][1][1] - 0.03)], mw(0.006, 0.003)), '#d8c8a0', bv=0.002, sh=0)
    figure(cv, 0.86, 0.99, 0.50, d=-1, pose='raise', coat='#1e1a1e', robe='#1e1a1e', skin=SKINS[0], hat='skull', hatc='#0e0e10')
    S(cv, union(line([(0.78, 0.30), (0.74, 0.40)], mw(0.006, 0.003)), line([(0.78, 0.30), (0.82, 0.40)], mw(0.006, 0.003))), BRASS, bv=0.002, gl=0.8, sh=0)   # compasses
    figure(cv, 0.20, 0.98, 0.46, d=1, pose='stand', coat='#121014', robe='#121014', skin=SKINS[1], hat='cap', hatc='#0e0e10')


@event('country', 'medieval', tod='day', horizon=0.40, ground='#7a8a5a')
def hz_ec_hundred_in_the_bath(cv):
    stone = '#c8bca0'                                                                   # the palace chapel with its octagonal dome
    S(cv, rect(0.56, 0.16, 0.94, 0.48), vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.16, 0.48), bv=0.01, sh=0.3)
    S(cv, poly([(0.60, 0.16), (0.64, 0.06), (0.86, 0.06), (0.90, 0.16)]), '#6a6a6a', bv=0.01, gl=0.3, sh=0.3)
    cv.over(darken(stone, 0.3), lines([((x, 0.06), (x + (x - 0.75) * 0.3, 0.16)) for x in (0.68, 0.75, 0.82)], mw(0.006, 0.003)) * 0.6)
    D(cv, union(*[union(rect(x - 0.02, 0.28, x + 0.02, 0.40), ell(x, 0.28, 0.02)) for x in (0.64, 0.75, 0.86)]), '#3a3024', depth=-1)
    S(cv, rect(XL, 0.36, 0.56, 0.48), '#b8ac90', bv=0.008, sh=0.3)                       # the wall, the guards' spears leaning on it
    for x in (0.10, 0.14, 0.18):
        spear(cv, x, 0.40, 0.22, ang=-8)
    pool = rect(XL, 0.50, XR, 1.02)                                                    # the steaming green pool
    cv.over(vgrad('#5a9a7a', '#1e4a3a', 0.50, 1.0), pool)
    S(cv, rect(XL, 0.48, XR, 0.52), '#a89c80', bv=0.004, sh=0.2)
    def swimmer(x, y, s, skin, hair, beard, arm=0):
        """head and shoulders above the water line y, the water closing over the rest"""
        if arm:
            S(cv, taper([(x + arm * s * 0.4, y), (x + arm * s * 0.9, y - s * 0.5)], s * 0.22, s * 0.18), skin, bv=0.01, sh=0.2)
        S(cv, ell(x, y + s * 0.1, s * 0.55, s * 0.3), skin, bv=0.01, gl=0.3, sh=0.2)
        S(cv, ell(x, y - s * 0.38, s * 0.30, s * 0.34), skin, bv=0.01, gl=0.3, sh=0.2)
        D(cv, ell(x, y - s * 0.58, s * 0.30, s * 0.16) * band(-9, y - s * 0.55), hair)
        D(cv, ell(x, y - s * 0.16, s * 0.22, s * 0.14), beard)
        cv.over(vgrad('#4a8a6a', '#2a5a44', y, y + s * 0.6), rect(x - s * 0.9, y, x + s * 0.9, y + s * 0.6) * 0.85)
        cv.add('#e8fff4', ring(x, y + 0.005, s * 0.6, s * 0.08, mw(0.006, 0.003)) * 0.6)
    for (x, y, s, sk, hr) in ((0.10, 0.60, 0.10, SKINS[1], '#4a3020'), (0.30, 0.58, 0.10, SKINS[2], '#2a1e16'), (0.70, 0.60, 0.10, SKINS[1], '#6a4a2a'),
                              (0.88, 0.64, 0.11, SKINS[0], '#8a6a4a'), (0.18, 0.78, 0.13, SKINS[2], '#2a1e16'), (0.84, 0.82, 0.14, SKINS[1], '#4a3020')):
        swimmer(x, y, s, sk, hr, hr)                                                     # bearded men swimming and talking
    swimmer(0.50, 0.72, 0.18, SKINS[0], '#e8e4dc', '#f4f2ec', arm=1)                    # the tall king, white moustache, swimming strongly
    cv.add('#ffffff', ring(0.52, 0.74, 0.16, 0.03, mw(0.008, 0.004)) * 0.6)
    rng = cv.rng
    for _ in range(9):
        smoke(cv, XMIN + (XMAX - XMIN) * rng.random(), 0.44 + 0.4 * rng.random(), 0.06, 3, '#f4f8f8', 0.25, (0.0, -0.05))


@event('workshop', 'renaissance')
def hz_ec_pot_that_would_not_burst(cv):
    cv.mul(band(-1, 2), 0.35)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.008, 0.30, x + 0.008, 0.40), '#f4ecd0', bv=0.003, sh=0.2)
        K.flame(cv, x, 0.30, 0.04)
        lightpool(cv, x, 0.34, 0.4, '#ffc060', 0.35)
    S(cv, rect(0.04, 0.40, 0.20, 0.42), '#5a3a22', bv=0.004, sh=0.2)
    S(cv, rect(0.80, 0.40, 0.96, 0.42), '#5a3a22', bv=0.004, sh=0.2)
    cauldron(cv, 0.40, 0.88, 0.24, col='#2a2a30', fill='#2a2a30', fire=True)           # the brazier and the squat iron pot
    S(cv, rect(0.31, 0.70, 0.49, 0.74), '#3a3a42', bv=0.006, gl=0.5, sh=0.3)           # the lid with its heavy screw clamp
    S(cv, union(rect(0.29, 0.60, 0.51, 0.63), rect(0.29, 0.60, 0.31, 0.76), rect(0.49, 0.60, 0.51, 0.76)), '#3a3a42', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.39, 0.54, 0.41, 0.70), '#5a5a62', bv=0.004, gl=0.6, sh=0.2)
    S(cv, line([(0.40, 0.68), (0.62, 0.62)], mw(0.012, 0.006)), '#4a4a52', bv=0.004, gl=0.5, sh=0.2)   # the valve on its lever, a weight
    S(cv, ell(0.62, 0.63, 0.025), '#2a2a30', bv=0.008, gl=0.6, sh=0.2)
    S(cv, rect(0.43, 0.66, 0.46, 0.70), BRASS, bv=0.003, gl=0.8, sh=0.1)
    cv.add('#ffffff', blur(poly([(0.445, 0.66), (0.43, 0.60), (0.50, 0.44), (0.56, 0.48)]), 0.012) * 0.7)   # a jet of steam
    smoke(cv, 0.52, 0.42, 0.06, 4, '#f0f0f0', 0.5, (0.03, -0.05))
    figure(cv, 0.84, 0.98, 0.46, d=-1, pose='point', coat='#3a2a4a', legs='#2a2028', hat='wig', hatc='#4a3420')     # the Frenchman in a long wig
    figure(cv, 0.12, 0.99, 0.44, d=1, pose='stand', coat='#4a2a20', legs='#2a2028', hat='wig', hatc='#e8e4dc')      # gentlemen at a safe distance
    figure(cv, 0.24, 0.97, 0.40, d=1, pose='raise', coat='#2a3a4a', legs='#2a2028', hat='wig', hatc='#c8c0b0')


@event('hall', 'renaissance')
def hz_ec_tableau_economique(cv):
    hall(cv, '#f0e6cc', vgrad('#c8a870', '#8a6a40', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.4))
    for x in (0.20, 0.80):                                                              # gilded panels
        S(cv, rect(x - 0.14, 0.08, x + 0.14, 0.56), '#f4ecd6', bv=0.006, sh=0.15)
        cv.over(GOLD, sub(rect(x - 0.12, 0.10, x + 0.12, 0.54), rect(x - 0.11, 0.11, x + 0.11, 0.53)) * 0.8)
    S(cv, rect(0.82, 0.46, 0.96, 0.70), '#5a3a22', bv=0.008, sh=0.35)                  # a small printing press in the corner
    S(cv, union(rect(0.82, 0.30, 0.84, 0.46), rect(0.94, 0.30, 0.96, 0.46), rect(0.82, 0.30, 0.96, 0.33)), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, line([(0.89, 0.33), (0.89, 0.44)], mw(0.012, 0.006)), '#3a3a40', bv=0.004, gl=0.5, sh=0.2)
    S(cv, line([(0.86, 0.38), (0.98, 0.36)], mw(0.008, 0.004)), '#3a3a40', bv=0.004, gl=0.5, sh=0.2)
    S(cv, poly([(0.06, 0.70), (0.66, 0.70), (0.70, 0.78), (0.02, 0.78)]), '#8a5a2a', bv=0.008, gl=0.4, sh=0.35)   # the gilded desk
    cv.over(GOLD, band(0.77, 0.79) * rect(0.02, 0, 0.70, 1) * 0.9)
    S(cv, rect(0.04, 0.78, 0.68, 0.98), '#6a4220', bv=0.008, sh=0.3)
    figure(cv, 0.22, 0.98, 0.50, d=1, pose='sit', coat='#3a2a3a', legs='#2a2028', hat='wig', hatc='#f0ece4')       # the old physician
    figure(cv, 0.52, 0.98, 0.52, d=-1, pose='bow', coat='#5a7aa8', legs='#e8e4dc', hat='wig', hatc='#f0ece4')       # the young nobleman leaning over
    S(cv, rot(rect(0.30, 0.38, 0.48, 0.58), 6, 0.39, 0.48), '#fbf8ee', bv=0.004, sh=0.35)   # the printed sheet held up: columns joined by zigzags
    cv.over('#2a2420', rot(union(lines([((0.32, y), (0.35, y)) for y in np.arange(0.40, 0.57, 0.02)] + [((0.43, y), (0.46, y)) for y in np.arange(0.40, 0.57, 0.02)], mw(0.004, 0.002)),
                                 lines([((0.36, 0.41), (0.42, 0.45)), ((0.42, 0.45), (0.36, 0.49)), ((0.36, 0.49), (0.42, 0.53)), ((0.42, 0.41), (0.36, 0.45)),
                                        ((0.36, 0.45), (0.42, 0.49)), ((0.42, 0.49), (0.36, 0.53))], mw(0.004, 0.002))), 6, 0.39, 0.48) * 0.85)


@event('hall', 'industrial')
def hz_ec_grandfather_or_grandmother(cv):
    hall(cv, '#a8a49a', vgrad('#7a7062', '#3a342c', 0.64, 1.0), back=(0.10, 0.06, 0.90, 0.64), vp=(0.5, 0.34), ceil='#5a5a62')
    for x in (0.26, 0.50, 0.74):                                                        # Gothic arches of iron and glass
        D(cv, union(rect(x - 0.08, 0.16, x + 0.08, 0.50), pie(x, 0.16, 0.08, 180, 360)), '#c8d8e4', depth=-0.5)
        cv.over('#4a4e56', lines([((x, 0.08), (x, 0.50)), ((x - 0.08, 0.30), (x + 0.08, 0.30))], mw(0.006, 0.003)))
    for x in (0.18, 0.82):
        cv.glow(ell(x, 0.14, 0.015), '#ffe0a0', 0.05, 0.8)
    S(cv, rect(XL, 0.52, XR, 0.56), '#6a5a44', bv=0.004, sh=0.3)                        # students in the gallery
    crowd(cv, 0.0, 1.0, 0.50, 0.05, ['#2a2a30', '#3a2e28', '#2a3040'], hats=('hair', 'top'), dim=0.2)
    crowd(cv, -0.02, 0.40, 0.88, 0.10, ['#5a2a4a', '#2a4a5a', '#6a5a2a', '#3a3a3a'], hats=('bonnet', 'bonnet', 'top', 'hair'))     # ladies waving handkerchiefs
    for (x, y) in ((0.10, 0.70), (0.26, 0.72)):
        S(cv, poly([(x, y), (x + 0.03, y - 0.03), (x + 0.04, y + 0.01)]), '#f8f8f4', bv=0.003, sh=0.1)
    P = figure(cv, 0.56, 0.98, 0.52, d=1, pose='offer', coat='#0e0e12', robe='#0e0e12', skin=SKINS[0], hat='hair', hatc='#c8c4bc')   # the portly bishop, white sleeves
    for k in ('a1', 'a2'):
        S(cv, ell(P[k][0][0], P[k][0][1], 0.03, 0.04), '#f8f8f4', bv=0.01, sh=0.1)
    figure(cv, 0.86, 0.98, 0.50, d=-1, pose='point', coat='#1e1e24', legs='#2a2a30', hat='hair', hatc='#1a1410')   # the young dark-haired scientist rising


@event('snow', 'industrial', tod='dusk', horizon=0.48)
def hz_ec_nansen_at_cape_flora(cv):
    cv.over(vgrad('#c8c8d8', '#f0d890', 0.0, 0.48), band(-1, 0.48))
    S(cv, poly([(0.40, 0.48), (0.48, 0.20), (0.62, 0.14), (0.78, 0.22), (0.90, 0.16), (XR, 0.24), (XR, 0.50)]), vgrad('#3a3a40', '#16161a', 0.14, 0.5), bv=0.01, gl=0.1, sh=0.2)   # black basalt cliffs
    cv.over('#f4f6f8', lines([((x, 0.22), (x - 0.02, 0.46)) for x in np.arange(0.50, 1.0, 0.06)], mw(0.006, 0.003)) * 0.5)
    for k in range(6):                                                                   # pack ice
        x = XL + 0.18 * k
        S(cv, poly([(x, 0.52), (x + 0.06, 0.48), (x + 0.15, 0.50), (x + 0.14, 0.54), (x + 0.02, 0.55)]), '#f0f4f8', bv=0.006, gl=0.4, sh=0.2)
    glowdot(cv, 0.24, 0.42, 0.03, '#fff0b0', 0.8)                                       # the low sun
    house(cv, 0.80, 0.62, 0.20, 0.10, wall='#7a5a3a', roof='gable', roofc='#5a4a3a', rh=0.05, windows='none', courses='timber')   # a wooden hut
    for x in (0.60, 0.70):
        S(cv, union(ell(x, 0.64, 0.03, 0.015), ell(x + 0.025, 0.625, 0.012, 0.01)), '#8a8478', bv=0.004, sh=0.2)     # dogs
    P1 = figure(cv, 0.34, 0.98, 0.50, d=1, pose='offer', coat='#4a3a2a', legs='#3a2e24', skin='#5a4a3a', hat='long', hatc='#3a3028')   # the ragged, soot-blackened man
    S(cv, ell(0.36, 0.60, 0.04, 0.06), '#3a3028', bv=0.01, sh=0)
    tex(cv, rect(0.24, 0.50, 0.46, 0.98), 0.25, 60)
    figure(cv, 0.62, 0.98, 0.46, d=-1, pose='offer', coat='#8a7a5a', legs='#6a5a42', hat='cap', hatc='#7a6a4a')     # the neat Englishman in a tweed cap


@event('interior', 'atomic')
def hz_ec_mars_by_numbers(cv):
    hall(cv, '#c8ccc0', vgrad('#7a8078', '#3a3e38', 0.74, 1.0), back=(0.0, 0.0, 1.0, 0.74), vp=(0.5, 0.42))
    S(cv, rect(0.06, 0.06, 0.94, 0.62), '#8a7a5a', bv=0.006, sh=0.3)                    # the board of pinned printout strips
    rng = cv.rng
    for k in range(10):
        x0 = 0.08 + k * 0.085
        S(cv, rect(x0, 0.08, x0 + 0.08, 0.60), '#f8f8f2', bv=0.002, sh=0.1, ol=0.25)
        cv.over('#9a9a96', lines([((x0 + 0.01, y), (x0 + 0.07, y)) for y in np.arange(0.10, 0.60, 0.012)], mw(0.002, 0.001)) * 0.6)   # rows of print, unreadable
    # the pastel colouring: browns, oranges and yellows; a rough image of the planet's edge emerging
    pal = ['#8a5a3a', '#c87a3a', '#e8a858', '#f0d080', '#f8e8b0']
    for k in range(7):
        x0 = 0.08 + k * 0.085
        for j, y in enumerate(np.arange(0.08, 0.60, 0.04)):
            d = math.hypot(x0 + 0.04 - 0.30, y - 0.70)
            idx = int(np.clip((0.62 - d) * 10, 0, 4))
            cv.over(pal[idx], rect(x0 + 0.004, y, x0 + 0.076, y + 0.04) * (0.85 if d < 0.6 else 0.0))
    for (x, d_, pose) in ((0.30, 1, 'point'), (0.62, -1, 'raise'), (0.86, -1, 'stand')):     # three engineers in white shirts and ties
        P = figure(cv, x, 1.0, 0.48, d=d_, pose=pose, coat='#f4f4f0', legs='#2a2e36', hat='hair', hatc='#2a2018')
        n_, p_ = P['n'], P['p']
        D(cv, line([(n_[0], n_[1] + 0.01), (n_[0] + (p_[0] - n_[0]) * 0.4, n_[1] + (p_[1] - n_[1]) * 0.4)], mw(0.01, 0.006)), '#2a2a4a')
    cv.add('#e8f4ff', band(0.0, 0.03) * 0.6)


@event('sea', 'atomic', tod='day', horizon=0.40, water='#2a6aa0')
def hz_ec_bolt_across_the_deck(cv):
    S(cv, poly([(XL, 0.64), (XR, 0.58), (XR, 1.05), (XL, 1.05)]), vgrad('#9a9a94', '#5a5a56', 0.58, 1.0), bv=0.01, sh=0.3)    # the deck
    cv.over('#4a4a46', lines([((x, 0.62), (x - 0.1, 1.0)) for x in np.arange(XL, XR, 0.14)], mw(0.004, 0.002)) * 0.5)
    S(cv, rect(XL, 0.56, XR, 0.60), '#7a7a76', bv=0.004, sh=0.3)                        # rail
    S(cv, union(ell(0.86, 0.66, 0.10, 0.10), rect(0.80, 0.58, 0.92, 0.66)), '#5a5e66', bv=0.02, gl=0.5, sh=0.4)     # the big steel winch drum
    cv.over('#2a2a2a', lines([((0.76, y), (0.96, y)) for y in np.arange(0.60, 0.74, 0.02)], mw(0.006, 0.003)) * ell(0.86, 0.66, 0.10, 0.10) * 0.7)
    S(cv, union(line([(0.20, 0.96), (0.32, 0.06)], mw(0.024, 0.012)), line([(0.32, 0.06), (0.48, 0.08)], mw(0.02, 0.01))), '#c8a040', bv=0.006, gl=0.4, sh=0.3)   # the crane
    thin(cv, line([(0.46, 0.08), (0.46, 0.26)], mw(0.006, 0.003)), '#2a2a2a')
    S(cv, ell(0.46, 0.40, 0.14), rgrad(0.42, 0.34, 0.2, '#8a9098', '#2a2e34'), bv=0.04, gl=0.6, sh=0.4)    # the round steel diving ball
    for (x, y) in ((0.40, 0.38), (0.52, 0.36), (0.46, 0.48)):                            # three thick quartz windows
        S(cv, ell(x, y, 0.03), '#9ad8f0', bv=0.008, gl=0.9, sh=0, ol=0.6)
    S(cv, rect(0.43, 0.24, 0.49, 0.27), '#4a4e56', bv=0.004, sh=0.2)
    cv.add('#ffffff', blur(poly([(0.58, 0.40), (0.98, 0.30), (0.98, 0.40)]), 0.01) * 0.9)   # the white jet of water
    S(cv, rot(union(rect(0.80, 0.33, 0.86, 0.35), rect(0.85, 0.32, 0.87, 0.36)), 8, 0.83, 0.34), '#b8bcc4', bv=0.004, gl=0.8, sh=0.2)   # the flying bolt
    cv.add('#ffffff', lines([((0.70, 0.34), (0.78, 0.33))], mw(0.004, 0.002)) * 0.8)
    figure(cv, 0.14, 0.98, 0.36, d=1, pose='bow', coat='#3a4a6a', legs='#2a2a34', hat='cap', hatc='#3a3a3a')    # crewmen ducking
    figure(cv, 0.66, 0.98, 0.36, d=-1, pose='bow', coat='#e8e4dc', legs='#2a2a34', hat='hair')


@event('hall', 'atomic')
def hz_ec_meet_me_in_new_york(cv):
    hall(cv, '#e8d8b8', vgrad('#d8c8a8', '#9a8868', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.4))
    for x in (0.20, 0.50, 0.80):                                                         # high arched windows, sunbeams slanting in
        D(cv, union(rect(x - 0.08, 0.10, x + 0.08, 0.40), ell(x, 0.10, 0.08, 0.06)), '#f8f0d8', depth=-0.5)
        cv.over('#9a8a6a', lines([((x - 0.08 + 0.04 * k, 0.06), (x - 0.08 + 0.04 * k, 0.40)) for k in range(5)], mw(0.004, 0.002)) * 0.6)
        cv.add('#fff4d0', blur(poly([(x - 0.08, 0.30), (x + 0.08, 0.30), (x + 0.36, 0.96), (x + 0.12, 0.96)]), 0.03) * 0.25)
    crowd(cv, -0.02, 1.02, 0.66, 0.06, ['#2a2a30', '#3a2e28', '#2a3040', '#4a3a2a'], hats=('bowler', 'hair', 'top'), dim=0.3)    # dark crowds
    S(cv, union(ell(0.50, 0.70, 0.14, 0.04), rect(0.36, 0.56, 0.64, 0.70)), '#c8a870', bv=0.01, gl=0.4, sh=0.35)   # the round information booth
    S(cv, rect(0.40, 0.58, 0.60, 0.66), '#e8dcc0', bv=0.004, sh=0.1)
    S(cv, union(ell(0.50, 0.56, 0.14, 0.03), rect(0.48, 0.44, 0.52, 0.56)), GOLD, bv=0.006, gl=0.7, sh=0.3)
    S(cv, union(ell(0.50, 0.40, 0.06), ell(0.50, 0.35, 0.02)), GOLD, bv=0.01, gl=0.8, sh=0.3)          # the four-faced clock on top
    clock(cv, 0.47, 0.40, 0.035, face='#f8f4e8', rim=GOLD, h1=-90, h2=-90)
    clock(cv, 0.535, 0.40, 0.025, face='#e8e0cc', rim=GOLD, h1=-90, h2=-90)
    figure(cv, 0.18, 0.98, 0.46, d=1, pose='walk', coat='#7a5a3a', legs='#2a2a30', hat='bowler', hatc='#4a3a2a')     # two strangers in 1950s coats
    figure(cv, 0.84, 0.98, 0.46, d=-1, pose='offer', coat='#3a4a6a', robe='#3a4a6a', skin=SKINS[0], hat='bun', hatc='#8a5a2a')


@event('lab', 'information')
def hz_ec_nature_isnt_classical(cv):
    hall(cv, '#d8ccb4', vgrad('#a8885a', '#5a4024', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.40))

    def trees(c):
        c.fill(vgrad('#b8d8f0', '#e8f4f8', 0.08, 0.44))
        c.over('#5aa040', ells([(0.80 + 0.04 * k, 0.30 + 0.04 * (k % 2), 0.06, 0.08) for k in range(-2, 4)]))
    window_view(cv, rect(0.70, 0.08, 0.96, 0.44), trees, frame='#6a4a2a', bars=[((0.83, 0.08), (0.83, 0.44)), ((0.70, 0.26), (0.96, 0.26))])
    S(cv, rect(0.04, 0.10, 0.62, 0.46), '#1e2a22', bv=0.008, gl=0.2, sh=0.35)            # the blackboard of arrows, boxes and wavy lines
    chalk = union(rect(0.10, 0.16, 0.18, 0.22), rect(0.44, 0.30, 0.54, 0.38), line([(0.18, 0.19), (0.30, 0.19), (0.30, 0.34), (0.44, 0.34)], mw(0.006, 0.003)),
                  line([(0.40, 0.31), (0.44, 0.34), (0.40, 0.37)], mw(0.006, 0.003)), arc(0.20, 0.36, 0.06, 0.03, 180, 540, mw(0.006, 0.003)),
                  line([(0.08 + 0.02 * k, 0.40 + 0.015 * (-1) ** k) for k in range(10)], mw(0.006, 0.003)), line([(0.36, 0.14), (0.58, 0.14)], mw(0.006, 0.003)),
                  line([(0.34 + 0.02 * k, 0.22 + 0.012 * (-1) ** k) for k in range(12)], mw(0.006, 0.003)))
    cv.over('#f4f4ec', chalk * 0.85)
    P = figure(cv, 0.66, 0.92, 0.50, d=-1, pose='point', coat='#7a8a9a', legs='#3a3a44', hat='hair', hatc='#c8c4bc')     # the lively grey-haired physicist
    for (x, col) in ((0.12, '#8a5a3a'), (0.30, '#3a5a7a'), (0.48, '#6a7a4a'), (0.86, '#7a3a3a')):   # an audience in sweaters on folding chairs
        busts(cv, [x], 0.90, 0.14, [col], hats=('hair',))


@event('habitat', 'nanotech')
def hz_ec_suit_that_pulls(cv):
    cv.fill(rgrad(0.5, 0.5, 0.75, '#f8fafc', '#a8b4c0'))                               # inside a white cylindrical module, seen along its axis
    for r in (0.30, 0.40, 0.48):
        cv.over('#c8d0d8', ring(0.5, 0.5, r, r, mw(0.008, 0.004)) * 0.6)
    for a in range(0, 360, 45):
        cv.over('#d8dee4', line([(0.5 + 0.30 * math.cos(math.radians(a)), 0.5 + 0.30 * math.sin(math.radians(a))),
                                 (0.5 + 0.75 * math.cos(math.radians(a)), 0.5 + 0.75 * math.sin(math.radians(a)))], mw(0.006, 0.003)) * 0.7)
    S(cv, ell(0.5, 0.5, 0.16), '#6a7a8a', bv=0.02, gl=0.4, sh=0, depth=-1)             # the far hatch
    wheel(cv, 0.50, 0.40, 0.05, col='#3a3e46', spokes=0)                                # the exercise cycle in the background
    S(cv, union(line([(0.50, 0.40), (0.56, 0.30)], mw(0.014, 0.007)), line([(0.50, 0.40), (0.44, 0.31)], mw(0.012, 0.006)),
                rect(0.53, 0.28, 0.60, 0.30), rect(0.41, 0.29, 0.47, 0.31)), '#4a4e56', bv=0.004, gl=0.5, sh=0.2)
    suit = '#5a6a80'
    # one crew member standing (floating upright), the other kneeling to adjust a buckle at the first one's ankle
    A = figure(cv, 0.40, 0.92, 0.62, d=1, pose='stand', coat=suit, legs=darken(suit, 0.1), hat='hair', hatc='#3a2a1a')
    B = figure(cv, 0.68, 0.94, 0.52, d=-1, pose='kneel', coat=suit, legs=darken(suit, 0.1), hat='bun', hatc='#1a1410')
    for P_ in (A, B):                                                                     # elastic bands from shoulders to boots
        n_, p_ = P_['n'], P_['p']
        f1 = P_['l1'][-1]
        for dx in (-0.018, 0.018):
            cv.over('#e8a030', line([(n_[0] + dx, n_[1] + 0.01), (p_[0] + dx * 0.6, p_[1]), (f1[0] + dx * 0.3, f1[1] - 0.02)], mw(0.008, 0.004)) * 0.95)
    S(cv, rect(0.43, 0.86, 0.47, 0.89), '#c8ccd2', bv=0.003, gl=0.8, sh=0.2)          # the buckle at the ankle
    for (x, y, a, kind) in ((0.20, 0.26, 30, 'w'), (0.80, 0.20, -50, 'b'), (0.86, 0.62, 70, 'w')):   # floating tools
        if kind == 'w':
            S(cv, rot(union(rect(x - 0.05, y - 0.008, x + 0.05, y + 0.008), ell(x + 0.05, y, 0.018)), a, x, y), '#9aa0a8', bv=0.004, gl=0.7, sh=0.2)
        else:
            S(cv, rot(rrect(x - 0.015, y - 0.04, x + 0.015, y + 0.04, 0.01), a, x, y), '#4a9ae0', bv=0.006, gl=0.8, sh=0.2)


@event('coast', 'transhuman', tod='day', horizon=0.40, water='#4a6a7a', clouds=0.7)
def hz_ec_the_island_and_the_mice(cv):
    cv.over('#a8b0b4', band(-1, 0.40) * 0.45)                                           # grey cloud
    ship(cv, 0.82, 0.40, 0.18, kind='supply', d=-1, hull='#c83a2a', upper='#f0f0ec')    # the ship offshore
    S(cv, poly([(XL, 0.46), (0.06, 0.36), (0.30, 0.32), (0.60, 0.38), (0.70, 0.48), (XL, 1.05)]), vgrad('#6a7a5a', '#3a4a30', 0.3, 1.0), bv=0.01, sh=0.2)   # cliffs and tussock
    S(cv, poly([(XL, 0.52), (XR, 0.50), (XR, 1.05), (XL, 1.05)]), vgrad('#7aa04a', '#3a6a2a', 0.5, 1.0), bv=0.01, sh=0.2)
    tufts(cv, cv.rng, XL, XR, 0.54, 1.0, 120, 0.07, '#a8c060', w=mw(0.008, 0.004))
    house(cv, 0.18, 0.48, 0.18, 0.08, wall='#e8e4dc', roof='gable', roofc='#2a5a8a', rh=0.04, windows='rows', door=True)   # the research hut
    albatross(cv, 0.36, 0.86, 0.46, d=1)                                                # a great white albatross on its mud nest
    S(cv, rect(0.66, 0.84, 0.78, 0.90), '#a8acb2', bv=0.004, gl=0.5, sh=0.3)            # the small wire cage being set
    cv.over('#5a5e66', lines([((0.66 + 0.02 * k, 0.84), (0.66 + 0.02 * k, 0.90)) for k in range(7)] + [((0.66, 0.87), (0.78, 0.87))], mw(0.004, 0.002)))
    figure(cv, 0.70, 0.99, 0.40, d=-1, pose='kneel', coat='#d02a24', legs='#2a2a34', hat='hood', hatc='#d02a24')     # biologists in red parkas
    figure(cv, 0.90, 0.97, 0.42, d=-1, pose='hold', coat='#d02a24', legs='#2a2a34', hat='hood', hatc='#d02a24', weapon_='tablet')


@event('space', 'transhuman')
def hz_ec_crew_asleep_to_mars(cv):
    cv.fill(vgrad('#2a3a4a', '#0e1620', 0.0, 1.0))                                       # a dim, quiet cabin
    cv.add('#7ab8e8', band(-1, 2) * 0.08)

    def port(c):
        c.fill('#020308')
        starsky(c, ell(0.80, 0.20, 0.10), 15)
        S(c, ell(0.80, 0.20, 0.012), '#d8603a', bv=0.004, gl=0.3, sh=0, ol=0)          # Mars, a small red disc
    window_view(cv, ell(0.80, 0.20, 0.10), port, frame='#6a7480')
    for (x0, y0) in ((0.04, 0.38), (0.04, 0.58), (0.50, 0.42), (0.50, 0.62)):            # four sleepers in padded bays
        bunk(cv, x0, y0, x0 + 0.40, y0 + 0.14)
        cv.glow(rect(x0, y0, x0 + 0.40, y0 + 0.14), '#9ad8ff', 0.03, 0.15)
    screen(cv, 0.06, 0.08, 0.40, 0.26, lambda c: (c.fill('#06121e'), c.over('#4ad0a0', lines([((0.08 + 0.02 * k, 0.17 + 0.03 * math.sin(k * 0.9)),
                                                                                                (0.10 + 0.02 * k, 0.17 + 0.03 * math.sin((k + 1) * 0.9))) for k in range(15)], mw(0.006, 0.003)))))
    P = figure(cv, 0.30, 1.0, 0.36, d=1, pose='hold', coat='#e8eef4', legs='#3a4a5a', hat='hair', hatc='#4a3020', weapon_='tablet')   # the one awake crew member
    cv.add('#c8e8ff', noise(cv.rng, 30, 2) * band(0.8, 1.02) * 0.08)


@event('titan', 'transhuman', horizon=0.48)
def hz_ec_submarine_for_kraken_mare(cv):
    cv.fill(vgrad('#a85a24', '#e09a5a', 0.0, 0.48))                                      # orange haze, Saturn hidden
    cv.over('#f0b070', blur(band(0.36, 0.50), 0.03) * 0.5)
    S(cv, poly([(XL, 0.50), (0.06, 0.44), (0.20, 0.46), (0.34, 0.42), (0.46, 0.48), (XL, 0.50)]), vgrad('#c8b8a0', '#8a7a64', 0.42, 0.5), bv=0.006, sh=0.1)   # low ice hills
    S(cv, poly([(0.70, 0.49), (0.80, 0.45), (0.92, 0.46), (XR, 0.49)]), vgrad('#c8b8a0', '#8a7a64', 0.44, 0.5), bv=0.006, sh=0.1)
    cv.over(vgrad('#2a1a10', '#060404', 0.48, 1.0), band(0.48, 1.02))                    # the dark glassy methane sea
    cv.add('#e09a5a', lines([((x, y), (x + 0.10, y)) for y in np.arange(0.52, 1.0, 0.06) for x in np.arange(XL + (y * 7) % 0.3, XR, 0.34)], mw(0.004, 0.002)) * 0.25)
    cv.add('#e09a5a', blur(rect(XL, 0.48, XR, 0.56), 0.02) * 0.15)
    hull = union(ell(0.50, 0.64, 0.36, 0.05), rect(0.30, 0.56, 0.42, 0.62))                 # the long slim submarine surfacing
    S(cv, hull, vgrad('#d8d4cc', '#5a5650', 0.56, 0.70), bv=0.02, gl=0.6, sh=0.2)
    S(cv, union(ell(0.36, 0.53, 0.06, 0.03), rect(0.355, 0.53, 0.365, 0.58)), '#e8e4dc', bv=0.006, gl=0.6, sh=0.2)   # the dish on its back
    S(cv, poly([(0.84, 0.62), (0.90, 0.58), (0.90, 0.66)]), '#a8a49c', bv=0.004, sh=0.1)
    cv.over('#0a0604', band(0.655, 1.02) * ell(0.5, 0.66, 0.40, 0.06) * 0.6)
    cv.add('#f0a060', ring(0.50, 0.66, 0.42, 0.04, mw(0.006, 0.003)) * 0.4)               # faint ripples
    cv.add('#f0a060', ring(0.50, 0.67, 0.50, 0.06, mw(0.004, 0.002)) * 0.25)


@event('deep', 'stellar')
def hz_ec_wardens_of_the_starship(cv):
    ang = 14
    sp = rot(rect(0.0, 0.48, 1.04, 0.52), ang, 0.5, 0.5)                                 # the long truss
    S(cv, sp, '#8a8e96', bv=0.004, gl=0.5, sh=0.2)
    cv.over('#4a4e56', rot(lines([((x, 0.48), (x + 0.03, 0.52)) for x in np.arange(0.0, 1.0, 0.04)], mw(0.004, 0.002)), ang, 0.5, 0.5))
    for (t, r) in ((0.30, 0.10), (0.50, 0.12), (0.70, 0.10)):                           # spherical fuel tanks in gold foil
        x = 0.5 + (t - 0.5) * math.cos(math.radians(ang))
        y = 0.5 - (t - 0.5) * math.sin(math.radians(ang))
        S(cv, ell(x, y - 0.02, r), rgrad(x - r * 0.4, y - r * 0.5, r * 1.6, '#fff0a0', '#8a5a10'), bv=r * 0.4, gl=0.8, sh=0.3)
        cv.over('#6a4a10', rot(lines([((x - r, y - 0.02 + k * r * 0.4), (x + r, y - 0.02 + k * r * 0.4)) for k in (-1, 0, 1)], mw(0.004, 0.002)), 20, x, y) * ell(x, y - 0.02, r) * 0.5)
    bx, by = 0.06, 0.5 + 0.44 * math.sin(math.radians(ang))                              # the wide engine bell
    S(cv, poly([(bx + 0.06, by - 0.04), (bx - 0.10, by - 0.22), (bx - 0.10, by + 0.18), (bx + 0.06, by + 0.04)]), vgrad('#c8ccd4', '#4a4e56', by - 0.2, by + 0.2), bv=0.02, gl=0.7, sh=0.3)
    S(cv, union(rect(0.84, 0.28, 0.98, 0.40), ell(0.91, 0.28, 0.07, 0.02)), '#d8dce2', bv=0.01, gl=0.6, sh=0.3)    # the forward module
    robot_crawler(cv, 0.44, 0.60, 0.18, ang=ang)                                          # two squat many-armed robots on the truss
    robot_crawler(cv, 0.76, 0.47, 0.17, ang=ang, col='#d0d4da')
    S(cv, rect(0.80, 0.40, 0.86, 0.44), '#2a2e36', bv=0.004, sh=0, depth=-1)             # the open access panel, a component lifted out
    S(cv, rrect(0.84, 0.36, 0.90, 0.40, 0.006), '#3a8a6a', bv=0.006, gl=0.6, sh=0.3)


@event('moon', 'stellar', horizon=0.66)
def hz_ec_laser_beacon(cv):
    cv.fill(vgrad('#000002', '#04060e', 0.0, 0.66))
    starsky(cv, band(-1, 0.64), 120)
    glowdot(cv, 0.62, 0.08, 0.008, '#fff8e8', 1.0)                                        # one bright star
    cv.over(vgrad('#5a5a5c', '#2a2a2c', 0.64, 1.0), band(0.64, 1.02))                      # the dark airless plain
    specks(cv, band(0.66, 1.0), 80, 0.006, '#7a7a7c', 0.7)
    S(cv, ell(0.40, 0.76, 0.30, 0.08), rgrad(0.36, 0.73, 0.32, '#f4f6f8', '#6a7078'), bv=0.03, gl=0.9, sh=0.3, depth=-1)   # the vast dish mirror
    S(cv, sub(ring(0.40, 0.76, 0.30, 0.08, mw(0.012, 0.006)), Z()), '#9aa0a8', bv=0.004, gl=0.6, sh=0)
    S(cv, rect(0.39, 0.62, 0.41, 0.76), '#8a8e96', bv=0.003, sh=0.2)
    beam = line([(0.40, 0.62), (0.62, 0.08)], mw(0.006, 0.003))                             # the thin brilliant green beam
    cv.glow(beam, '#30ff70', 0.012, 1.0)
    cv.add('#c0ffd0', beam)
    S(cv, poly([(0.70, 0.86), (0.82, 0.78), (1.02, 0.80), (1.02, 1.02), (0.68, 1.02)]), vgrad('#6a6a6c', '#2a2a2c', 0.78, 1.0), bv=0.01, sh=0.3)   # the ridge
    spacesuit(cv, 0.84, 0.86, 0.16, d=-1, pose='point')
    spacesuit(cv, 0.94, 0.87, 0.15, d=-1, pose='stand')


if __name__ == '__main__':
    run('icons_r11_ec', ICONS, 'r11_ec', procs=4)
