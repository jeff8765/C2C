"""Round 14 "Cavalcade" - batch ZJ (infill F2, Renaissance to early-modern): 13 ordinary-building button icons of
content/r14/staging/ZJ/_work/art_ZJ.tsv. Painter r14-art-f2, 2026-12-05. No splashes.

    python icons_r14_zj.py [ids] --procs 4          -> out/r14_zj/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3, horse                          # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_lb import glazed_lantern                           # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
ERA = 'renaissance'


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def cloth_top(cv, y, col, x0=-0.1, x1=1.1):
    """A table covered in cloth from y to the bottom of the picture."""
    S(cv, rect(x0, y, x1, 1.05), vgrad(lighten(col, 0.08), darken(col, 0.3), y, 1.0), bv=0.01, gl=0.1, sh=0.4)
    cv.img = np.clip(cv.img * (1 - 0.06 * noise(cv.rng, 40, 2)[..., None] * band(y, 1.05)[..., None]), 0, 1)


def balance(cv, cx, base, s, col=BRASS, tilt=6):
    """A small hand-made assay balance: pillar on a foot, a beam tilted tilt deg, two pans on cords. Returns the pan
    centres (left, right)."""
    S(cv, union(rect(cx - s * 0.03, base - s * 0.9, cx + s * 0.03, base), ell(cx, base, s * 0.22, s * 0.05)), col, bv=0.008, gl=0.7, sh=0.4)
    a = math.radians(tilt)
    L = s * 0.62
    p0 = (cx - L * math.cos(a), base - s * 0.86 + L * math.sin(a))
    p1 = (cx + L * math.cos(a), base - s * 0.86 - L * math.sin(a))
    S(cv, line([p0, p1], mw(0.018, 0.007)), col, bv=0.004, gl=0.8, sh=0.3)
    S(cv, ell(cx, base - s * 0.9, s * 0.04), col, bv=0.006, gl=0.8, sh=0.1)
    pans = []
    for (x, y) in (p0, p1):
        py = y + s * 0.48
        cv.over('#3a3020', lines([((x, y), (x - s * 0.14, py)), ((x, y), (x + s * 0.14, py))], mw(0.005, 0.002)) * 0.9)
        S(cv, ell(x, py, s * 0.17, s * 0.045) * band(py - 0.005, 9) + ell(x, py, s * 0.17, s * 0.02), col, bv=0.008, gl=0.7, sh=0.35)
        pans.append((x, py))
    return pans


def ladder(cv, x0, y0, x1, y1, w=0.06, col='#7a5a34', n=7):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    segs = [((x0 + nx, y0 + ny), (x1 + nx, y1 + ny)), ((x0 - nx, y0 - ny), (x1 - nx, y1 - ny))]
    for t in np.linspace(0.08, 0.95, n):
        segs.append(((x0 + dx * t + nx, y0 + dy * t + ny), (x0 + dx * t - nx, y0 + dy * t - ny)))
    thin(cv, lines(segs, mw(0.012, 0.005)), col, sh=0.3)


def gas_lantern(cv, cx, cy, s, iron='#1e1e24', halo=1.0):
    """A lit street lantern: bright glass flaring out to the top, a thin iron frame, a cap and a finial."""
    cv.glow(ell(cx, cy, s * 0.3, s * 0.32), '#ffb347', s * 1.2, halo)
    body = poly([(cx - s * 0.30, cy - s * 0.24), (cx + s * 0.30, cy - s * 0.24), (cx + s * 0.18, cy + s * 0.26), (cx - s * 0.18, cy + s * 0.26)])
    S(cv, body, rgrad(cx, cy, s * 0.4, '#ffffe8', '#ffc040'), bv=0.006, gl=0.8, sh=0.2, ol=0.5)
    cv.glow(ell(cx, cy, s * 0.12, s * 0.16), '#fff6c0', s * 0.3, 1.0)
    cv.over(iron, lines([((cx, cy - s * 0.24), (cx, cy + s * 0.26))], mw(0.006, 0.002)) * 0.7)
    S(cv, poly([(cx - s * 0.40, cy - s * 0.22), (cx, cy - s * 0.46), (cx + s * 0.40, cy - s * 0.22)]), iron, bv=s * 0.04, gl=0.45, sh=0.3)
    S(cv, ell(cx, cy - s * 0.50, s * 0.05), iron, bv=0.004, sh=0.1)
    S(cv, rect(cx - s * 0.22, cy + s * 0.24, cx + s * 0.22, cy + s * 0.32), iron, bv=0.004, gl=0.4, sh=0.3)


def rattle(cv, x, y, s, col='#7a5030'):
    """A watchman's rattle: a handle, a toothed wheel hub and a wooden frame tongue."""
    thin(cv, line([(x, y), (x, y + s * 0.6)], s * 0.12), darken(col, 0.2), sh=0.2)
    S(cv, rect(x - s * 0.08, y - s * 0.40, x + s * 0.32, y - s * 0.12), col, bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(x + s * 0.02, y - s * 0.34, x + s * 0.26, y - s * 0.18), darken(col, 0.45), depth=-1)
    S(cv, ell(x, y - s * 0.02, s * 0.11), '#4a4a50', bv=0.006, gl=0.6, sh=0.2)


# ===================================================================================== the 13 buildings
@building(ERA, 'interior')
def hz_consistory_court(cv):
    room(cv, '#f2eee2', '#a8987a', fy=0.62, light=0.15)
    S(cv, rect(0.40, 0.08, 0.60, 0.36), '#e8e4d8', bv=0.006, sh=0.2)                      # a tall plain window
    D(cv, rect(0.42, 0.10, 0.58, 0.34), vgrad('#dff0ff', '#a8c8e0', 0.10, 0.34), gl=0.6, depth=-1)
    cv.over('#8a8478', union(line([(0.50, 0.10), (0.50, 0.34)], mw(0.008, 0.003)), line([(0.42, 0.22), (0.58, 0.22)], mw(0.008, 0.003))))
    busts(cv, [0.14, 0.38, 0.62, 0.86], 0.62, 0.30, ('#16161a', '#1e1c20'), hats=('skull', 'hair', 'skull', 'hair'), hatcs={'skull': '#141414'}, jit=0.0)
    for x in (0.14, 0.38, 0.62, 0.86):                                                    # white bands at the collar
        S(cv, poly([(x - 0.03, 0.56), (x + 0.03, 0.56), (x + 0.02, 0.62), (x - 0.02, 0.62)]), '#f8f6f0', bv=0.004, sh=0.1, ol=0.3)
    S(cv, rect(0.0, 0.64, 1.0, 0.71), '#8a6038', bv=0.01, gl=0.35, sh=0.45)               # plain oak table
    S(cv, rect(0.04, 0.71, 0.96, 1.0), '#6a4628', bv=0.008, sh=0.3)
    cv.over('#4a3020', lines([((x, 0.71), (x, 1.0)) for x in np.arange(0.12, 0.95, 0.14)], mw(0.006, 0.002)) * 0.5)
    book(cv, 0.44, 0.71, 0.30, cover='#1e1a18', pages='#f4ecd4', open_=True)
    quill(cv, 0.74, 0.66, 0.24, ang=-50)


@building(ERA, 'interior')
def hz_assay_office(cv):
    room(cv, '#6a5440', '#3a2c20', fy=0.66, light=0.2)
    cloth_top(cv, 0.70, '#2a5a3a')
    pans = balance(cv, 0.50, 0.80, 0.54, tilt=-5)
    x, y = pans[0]                                                                        # the silver ingot on the low pan
    S(cv, poly([(x - 0.11, y - 0.01), (x - 0.08, y - 0.09), (x + 0.08, y - 0.09), (x + 0.11, y - 0.01)]), vgrad('#ffffff', '#7a828c', y - 0.09, y), bv=0.012, gl=1.0, sh=0.35)
    x, y = pans[1]
    for k in range(3):                                                                    # small brass weights
        S(cv, rect(x - 0.03 + k * 0.025, y - 0.03 - 0.005 * k, x - 0.012 + k * 0.025, y - 0.01), BRASS, bv=0.004, gl=0.7, sh=0.2)
    S(cv, rot(rect(0.70, 0.78, 0.92, 0.81), 12, 0.81, 0.80), '#9aa2ac', bv=0.006, gl=0.8, sh=0.35)   # steel punch
    S(cv, rot(rect(0.89, 0.775, 0.94, 0.815), 12, 0.81, 0.80), '#6a727c', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(0.12, 0.84, 0.30, 0.90), vgrad('#e8ecf0', '#8a929c', 0.84, 0.9), bv=0.008, gl=0.9, sh=0.35)    # a struck bar with the lion mark
    D(cv, rrect(0.18, 0.855, 0.24, 0.885, 0.006), '#6a6e78', depth=-1)
    D(cv, union(ell(0.205, 0.866, 0.012, 0.008), rect(0.19, 0.866, 0.23, 0.876)), '#c8ccd2', ol=0.1)


@building(ERA, 'interior')
def hz_learned_journal_press(cv):
    room(cv, '#8a6a4a', '#4a3424', fy=0.50, light=0.2)
    cloth_top(cv, 0.54, '#2a6a44')
    for k in range(6):                                                                    # stack of tied journals
        y = 0.86 - k * 0.07
        x = 0.36 + 0.012 * ((k * 5) % 3 - 1)
        S(cv, rect(x - 0.20, y - 0.065, x + 0.20, y), vgrad('#f4ecd4', '#c8b890', y - 0.065, y), bv=0.006, gl=0.15, sh=0.35)
        D(cv, rect(x - 0.20, y - 0.065, x + 0.20, y - 0.054), ('#6a3a2a', '#3a4a6a', '#5a5a3a')[k % 3], ol=0.2)
    cv.over('#c8a46a', union(line([(0.36, 0.40), (0.36, 0.87)], mw(0.012, 0.005)), line([(0.16, 0.66), (0.56, 0.66)], mw(0.012, 0.005))))
    S(cv, ell(0.36, 0.40, 0.03, 0.018), '#c8a46a', bv=0.004, sh=0.1)
    quill(cv, 0.74, 0.56, 0.38, ang=-60)
    magnifier(cv, 0.76, 0.80, 0.28)


@building(ERA, 'interior')
def hz_air_pump_laboratory(cv):
    room(cv, '#5a4434', '#3a2a1c', fy=0.74, light=0.2)
    S(cv, rect(0.12, 0.80, 0.88, 0.86), '#5a3a22', bv=0.008, gl=0.3, sh=0.45)              # dark wooden stand
    for x in (0.18, 0.82):
        S(cv, rect(x - 0.025, 0.86, x + 0.025, 0.98), '#4a3018', bv=0.004, sh=0.3)
    S(cv, rect(0.56, 0.36, 0.70, 0.80), vgrad(BRASS, '#8a6a2a', 0.36, 0.8), bv=0.014, gl=0.8, sh=0.4)    # the pump barrel
    for y in (0.40, 0.76):
        S(cv, rect(0.54, y - 0.015, 0.72, y + 0.015), '#b08a3a', bv=0.004, gl=0.7, sh=0.2)
    S(cv, ell(0.80, 0.46, 0.11), BRASS, bv=0.01, gl=0.7, sh=0.4)                          # crank wheel
    D(cv, ell(0.80, 0.46, 0.08), '#5a4434', depth=-1)
    cv.over(BRASS, lines([((0.80, 0.46), (0.80 + 0.08 * math.cos(a), 0.46 + 0.08 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 7)], mw(0.01, 0.004)))
    thin(cv, line([(0.80, 0.46), (0.90, 0.36)], mw(0.016, 0.006)), '#4a3018', sh=0.2)
    S(cv, union(ell(0.34, 0.74, 0.20, 0.04), rect(0.14, 0.74, 0.54, 0.79)), '#c89a3a', bv=0.008, gl=0.8, sh=0.4)   # the brass plate
    jar = union(ell(0.34, 0.36, 0.16, 0.18) * band(-9, 0.40), rect(0.18, 0.36, 0.50, 0.74))
    cv.over('#cfe8f4', jar * 0.22)
    S(cv, ring(0.34, 0.36, 0.16, 0.18, mw(0.008, 0.003)) * band(-9, 0.36), '#e8f4fa', bv=0.002, gl=0.9, sh=0, ol=0.3)
    cv.over('#e8f4fa', lines([((0.18, 0.36), (0.18, 0.74)), ((0.50, 0.36), (0.50, 0.74))], mw(0.008, 0.003)) * 0.9)
    cv.add('#ffffff', line([(0.23, 0.30), (0.23, 0.66)], mw(0.014, 0.006)) * 0.45)
    S(cv, ell(0.34, 0.18, 0.025, 0.02), '#e8f4fa', bv=0.004, gl=0.9, sh=0.1)
    thin(cv, line([(0.34, 0.20), (0.34, 0.46)], mw(0.006, 0.002)), '#6a5a3a', sh=0)
    bell(cv, 0.34, 0.54, 0.18)


@building(ERA, 'country', tod='day')
def hz_moral_treatment_retreat(cv):
    b = house(cv, 0.48, 0.66, 0.76, 0.22, wall='#b0603a', roof='hip', roofc='#5a5048', rh=0.10, windows='rows', courses='brick', storeys=2)
    chimney(cv, 0.68, b['roof_top'] + 0.07, 0.12, col='#8a4a2a')
    for y in (0.74, 0.79, 0.84):                                                          # the kitchen garden
        cv.over('#4a7a2a', band(y - 0.006, y + 0.006) * rect(0.10, 0, 0.62, 1) * 0.9)
        for x in np.arange(0.12, 0.62, 0.04):
            S(cv, ell(x, y - 0.006, 0.018, 0.014), '#5aa03a', bv=0.004, gl=0.3, sh=0.15, ol=0.3)
    K.tree(cv, 0.84, 0.86, 0.36, kind='round', leaf='#4a8a3a')
    S(cv, rect(0.70, 0.80, 0.90, 0.82), '#8a6a44', bv=0.004, gl=0.3, sh=0.35)             # the bench under the tree
    for x in (0.72, 0.88):
        S(cv, rect(x - 0.008, 0.82, x + 0.008, 0.87), '#6a4a2a', bv=0.002, sh=0.2)
    S(cv, rect(0.70, 0.75, 0.90, 0.77), '#8a6a44', bv=0.004, sh=0.2)


@building(ERA, 'night', tod='night', ground='#3a4050')
def hz_watch_house(cv):
    b = house(cv, 0.42, 0.84, 0.52, 0.36, wall='#9a4a30', roof='gable', roofc='#3a3a44', rh=0.12, windows='none', courses='brick', door=True, doorc='#2a1a10')
    D(cv, rect(0.22, 0.58, 0.30, 0.68), '#ffd27a', depth=-1)
    cv.glow(rect(0.22, 0.58, 0.30, 0.68), '#ffb347', 0.03, 0.5)
    thin(cv, line([(0.42, 0.62), (0.42, 0.58)], mw(0.01, 0.004)), IRON, sh=0)
    gas_lantern(cv, 0.42, 0.50, 0.15)                                                     # the lantern over the door
    thin(cv, line([(0.78, 0.40), (0.72, 0.86)], mw(0.018, 0.007)), '#7a5a34', sh=0.3)     # staff leaning by the step
    S(cv, ell(0.78, 0.40, 0.018), '#c8a24a', bv=0.004, gl=0.6, sh=0.2)
    rattle(cv, 0.84, 0.70, 0.18)
    S(cv, rect(0.26, 0.84, 0.58, 0.88), '#6a6a70', bv=0.004, sh=0.3)


@building(ERA, 'town', tod='day', ground='#9a8a68')
def hz_hue_and_cry_office(cv):
    S(cv, rect(0.44, 0.04, 0.56, 0.98), vgrad('#7a5a3a', '#4a3420', 0.0, 1.0), bv=0.012, gl=0.3, sh=0.45)   # the post
    paper = poly([(0.18, 0.18), (0.82, 0.16), (0.84, 0.80), (0.16, 0.82)])
    S(cv, paper, vgrad('#d8d4c8', '#a8a498', 0.16, 0.82), bv=0.006, gl=0.1, sh=0.45)
    D(cv, rect(0.30, 0.22, 0.70, 0.44), '#c8c4b8', ol=0.4)                                 # the woodcut of a running man
    figure(cv, 0.50, 0.43, 0.20, d=1, pose='walk', coat='#141414', legs='#141414', skin='#141414', hat='top', hatc='#141414')
    cv.over('#2a2a2a', lines([((0.24, y), (0.24 + w, y)) for y, w in ((0.50, 0.52), (0.55, 0.48), (0.60, 0.52), (0.65, 0.40))], mw(0.012, 0.005)) * 0.8)
    S(cv, ell(0.62, 0.73, 0.06, 0.055), '#b8201a', bv=0.02, gl=0.6, sh=0.35)              # magistrate's red wax seal
    D(cv, ring(0.62, 0.73, 0.035, 0.032, mw(0.008, 0.003)), '#7a1410', ol=0)
    for x, y in ((0.20, 0.20), (0.80, 0.19), (0.81, 0.78), (0.19, 0.79)):                 # nails
        S(cv, ell(x, y, 0.012), '#3a3a40', bv=0.004, gl=0.7, sh=0.1)


@building(ERA, 'harbour', tod='night')
def hz_river_police_office(cv):
    cv.add('#3a5a9a', band(-1, 0.62) * 0.35)
    K.planet(cv, 0.84, 0.14, 0.06, 'moon')
    cv.glow(ell(0.84, 0.14, 0.06), '#e8f0ff', 0.06, 0.4)
    cv.over('#1a2a4a', band(0.62, 1.02) * 0.6)
    for x, s in ((0.24, 0.36), (0.74, 0.44)):                                             # moored sailing ships behind
        ship(cv, x, 0.66, s, kind='sail', hull='#2a2a38', sail='#5a6488', d=-1)
    cv.over('#14223e', band(0.66, 1.02) * 0.75)
    cv.add('#c8d8ff', lines([((0.74 + 0.03 * k, 0.70 + 0.03 * k), (0.84 + 0.02 * k, 0.70 + 0.03 * k)) for k in range(4)], mw(0.006, 0.002)) * 0.4)
    cv.add('#ffd27a', lines([((0.30 + 0.05 * k, 0.86 + 0.012 * (k % 2)), (0.34 + 0.05 * k, 0.86 + 0.012 * (k % 2))) for k in range(8)], mw(0.006, 0.002)) * 0.4)
    S(cv, poly([(0.10, 0.76), (0.88, 0.74), (0.80, 0.84), (0.16, 0.84)]), '#6a5038', bv=0.01, gl=0.3, sh=0.3)    # the galley
    D(cv, rect(0.12, 0.755, 0.86, 0.765), '#c8a46a')
    for i, x in enumerate((0.26, 0.40, 0.54, 0.68)):                                      # uniformed oarsmen
        figure(cv, x, 0.80, 0.18, d=-1, pose='sit', coat='#1e2a5a', legs='#1e2a5a', hat='top', hatc='#101018')
        thin(cv, line([(x - 0.02, 0.73), (x + 0.10, 0.90)], mw(0.008, 0.003)), '#8a6a44', sh=0)
    figure(cv, 0.80, 0.77, 0.22, d=-1, pose='stand', coat='#1e2a5a', legs='#1e2a5a', hat='top', hatc='#101018')
    thin(cv, line([(0.13, 0.76), (0.12, 0.64)], mw(0.01, 0.004)), IRON, sh=0)
    gas_lantern(cv, 0.12, 0.60, 0.11)                                                     # lantern at the bow
    cv.add('#ffc860', blur(poly([(0.06, 0.86), (0.18, 0.86), (0.16, 0.98), (0.08, 0.98)]), 0.02) * 0.5)


@building(ERA, 'interior')
def hz_board_of_longitude_office(cv):
    room(cv, '#2a3a5a', '#1e2638', fy=0.52, light=0.2)
    cloth_top(cv, 0.54, '#3a6a9a')                                                        # a sea chart spread out
    cv.over('#e8eef4', lines([((x, 0.54), (x - 0.1, 1.0)) for x in np.arange(0.1, 1.2, 0.16)] + [((0, y), (1, y)) for y in (0.66, 0.82)], mw(0.005, 0.002)) * band(0.54, 1.0) * 0.35)
    S(cv, poly([(0.08, 0.60), (0.56, 0.60), (0.60, 0.92), (0.04, 0.92)]), '#6a2a1a', bv=0.012, gl=0.4, sh=0.5)   # mahogany box, lid up
    S(cv, poly([(0.08, 0.60), (0.56, 0.60), (0.54, 0.28), (0.10, 0.28)]), '#7a3420', bv=0.012, gl=0.4, sh=0.3)
    D(cv, poly([(0.12, 0.57), (0.52, 0.57), (0.50, 0.32), (0.14, 0.32)]), '#4a1e12', depth=-1)
    S(cv, ell(0.32, 0.72, 0.18, 0.10), BRASS, bv=0.014, gl=0.8, sh=0.3)                    # the chronometer
    S(cv, ell(0.32, 0.72, 0.15, 0.08), '#f8f4e8', bv=0.008, gl=0.5, sh=0, ol=0.4)
    cv.over('#2a2a2a', union(*[ell(0.32 + 0.12 * math.cos(a), 0.72 + 0.064 * math.sin(a), 0.006) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]))
    cv.over('#1a1a1a', lines([((0.32, 0.72), (0.32, 0.665)), ((0.32, 0.72), (0.41, 0.735))], mw(0.008, 0.003)))
    scroll(cv, 0.80, 0.46, 0.30, col='#e8dcb8', ang=-70)                                  # rolled chart
    S(cv, pie(0.76, 0.66, 0.20, 200, 280) - pie(0.76, 0.66, 0.16, 200, 280), BRASS, bv=0.006, gl=0.8, sh=0.35)   # sextant arc
    thin(cv, union(line([(0.76, 0.66), (0.57, 0.71)], mw(0.012, 0.005)), line([(0.76, 0.66), (0.70, 0.47)], mw(0.012, 0.005))), BRASS, sh=0.3)
    S(cv, ell(0.76, 0.66, 0.025), '#8a6a2a', bv=0.006, gl=0.7, sh=0.2)


@building(ERA, 'town', tod='day', ground='#c8b070')
def hz_horse_infirmary(cv):
    b = house(cv, 0.42, 0.72, 0.84, 0.40, wall='#a8583a', roof='hip', roofc='#5a4a42', rh=0.08, windows='none', courses='brick', door=False)
    D(cv, union(rect(0.20, 0.52, 0.52, 0.72), ell(0.36, 0.52, 0.16, 0.12)), '#2a1a12', depth=-1)    # wide arched door
    cv.over('#e8c84a', poly([(0.20, 0.72), (0.52, 0.72), (0.56, 0.78), (0.16, 0.78)]) * 0.8)        # straw spilling out
    cv.over('#c8a03a', lines([((0.18 + 0.03 * k, 0.74), (0.21 + 0.03 * k, 0.78)) for k in range(12)], mw(0.005, 0.002)) * 0.8)
    horse(cv, 0.52, 0.92, 0.36, d=1, col='#b8bcc0', mane='#6a6e74', legs='walk', head='high')
    S(cv, rect(0.585, 0.83, 0.615, 0.89), '#f8f8f4', bv=0.004, gl=0.4, sh=0.1, ol=0.5)       # bandaged foreleg
    cv.over('#c8c8c0', lines([((0.585, 0.845 + 0.012 * k), (0.615, 0.84 + 0.012 * k)) for k in range(4)], mw(0.004, 0.0015)))
    P = figure(cv, 0.84, 0.94, 0.40, d=-1, pose='hold', coat='#5a4a3a', legs='#3a3028', hat='cap', hatc='#3a3a3a')
    thin(cv, line([P['a1'][1], (0.70, 0.66)], mw(0.006, 0.002)), '#3a2418', sh=0)          # lead rope


@building(ERA, 'workshop')
def hz_mirror_silvering_works(cv):
    room(cv, '#8a7a66', '#5a4a3a', fy=0.76, light=0.2)
    S(cv, rect(0.70, 0.10, 0.92, 0.44), '#5a4a3a', bv=0.008, sh=0.2)                      # the real window, to the side
    D(cv, rect(0.72, 0.12, 0.90, 0.42), vgrad('#e8f4ff', '#a8c8e0', 0.12, 0.42), gl=0.6, depth=-1)
    cv.over('#5a4a3a', union(line([(0.81, 0.12), (0.81, 0.42)], mw(0.01, 0.004)), line([(0.72, 0.27), (0.90, 0.27)], mw(0.01, 0.004))))
    fr = poly([(0.08, 0.08), (0.56, 0.06), (0.62, 0.80), (0.14, 0.82)])                    # big framed mirror leaning
    S(cv, fr, '#a8823a', bv=0.02, gl=0.7, sh=0.5)
    gl_ = poly([(0.13, 0.12), (0.52, 0.10), (0.57, 0.76), (0.18, 0.78)])
    D(cv, gl_, vgrad('#dfe6ec', '#8a96a2', 0.1, 0.78), gl=0.8, depth=-1)
    D(cv, poly([(0.20, 0.18), (0.36, 0.17), (0.38, 0.42), (0.22, 0.43)]), vgrad('#f4faff', '#c8dcec', 0.17, 0.43), gl=0.6)   # the window seen in it
    cv.over('#7a6a58', union(line([(0.29, 0.175), (0.30, 0.425)], mw(0.01, 0.004)), line([(0.21, 0.30), (0.37, 0.295)], mw(0.01, 0.004))))
    cv.add('#ffffff', poly([(0.40, 0.10), (0.46, 0.10), (0.30, 0.78), (0.24, 0.78)]) * gl_ * 0.15)
    S(cv, rect(0.50, 0.70, 0.98, 0.78), '#a8a49a', bv=0.012, gl=0.3, sh=0.45)              # stone table + foil sheet
    S(cv, rect(0.56, 0.78, 0.62, 0.98), '#8a867c', bv=0.006, sh=0.3)
    S(cv, rect(0.88, 0.78, 0.94, 0.98), '#8a867c', bv=0.006, sh=0.3)
    S(cv, poly([(0.58, 0.69), (0.92, 0.68), (0.94, 0.715), (0.56, 0.72)]), vgrad('#f8fafc', '#a8b0b8', 0.68, 0.72), bv=0.003, gl=1.0, sh=0.2, ol=0.4)


@building(ERA, 'town', tod='dusk', ground='#6a5a60')
def hz_lamplighters_depot(cv):
    cv.over('#5a3a8a', band(-1, 0.72) * 0.35)                                             # dusk violet
    x = 0.50
    S(cv, union(rect(x - 0.018, 0.22, x + 0.018, 0.92), rect(x - 0.045, 0.86, x + 0.045, 0.94)), '#1e1e24', bv=0.006, gl=0.5, sh=0.45)   # lamp post
    S(cv, rect(x - 0.08, 0.28, x + 0.08, 0.30), '#1e1e24', bv=0.003, sh=0.2)              # ladder bar
    gas_lantern(cv, x, 0.15, 0.22, halo=1.2)
    ladder(cv, 0.30, 0.96, 0.46, 0.32, w=0.08, col='#7a5a34', n=8)                         # ladder at its foot
    thin(cv, line([(0.74, 0.96), (0.54, 0.18)], mw(0.016, 0.006)), '#6a4a2a', sh=0.3)     # long lighting pole
    S(cv, rect(0.535, 0.16, 0.56, 0.20), BRASS, bv=0.003, gl=0.7, sh=0.1)
    glowdot(cv, 0.545, 0.155, 0.008, '#ffcc66', 0.8)


@building(ERA, 'river', tod='day', ground='#6aa048')
def hz_river_conservancy(cv):
    for x in np.arange(0.02, 1.0, 0.07):
        K.tree(cv, x, 0.73, 0.07 + 0.03 * ((x * 37) % 1), kind='round', leaf='#3a6a3a')
    cv.over(vgrad('#8ac0e8', '#1e5a98', 0.72, 1.0), poly([(0.44, 0.72), (0.56, 0.72), (0.98, 1.02), (0.02, 1.02)]))   # straight channel
    cv.add('#ffffff', blur(poly([(0.49, 0.72), (0.51, 0.72), (0.60, 1.02), (0.40, 1.02)]), 0.02) * 0.25)
    for k in (-1, 1):                                                                     # grassy embankments
        S(cv, poly([(0.5 + k * 0.06, 0.72), (0.5 + k * 0.12, 0.71), (0.5 + k * 0.80, 1.02), (0.5 + k * 0.50, 1.02)]), vgrad('#7ab050', '#3a7a2a', 0.71, 1.0), bv=0.012, gl=0.25, sh=0.35)
    cv.add('#ffffff', lines([((0.5 + 0.02 * k, 0.78 + 0.04 * abs(k)), (0.5 + 0.03 * k, 0.82 + 0.04 * abs(k))) for k in (-3, -1, 1, 3)], mw(0.006, 0.002)) * 0.4)
    for i in range(7):                                                                    # red-white survey pole
        S(cv, rect(0.835, 0.34 + i * 0.06, 0.86, 0.40 + i * 0.06), '#c8302a' if i % 2 == 0 else '#f4f0e8', bv=0.003, gl=0.4, sh=0.2, ol=0.4)
    S(cv, union(rect(0.14, 0.64, 0.24, 0.84), ell(0.19, 0.64, 0.05, 0.03)), vgrad('#b8b4aa', '#7a766e', 0.62, 0.84), bv=0.01, gl=0.3, sh=0.45)   # stone marker
    D(cv, rect(0.165, 0.70, 0.215, 0.72), '#5a564e', depth=-1)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zj', procs=4)
