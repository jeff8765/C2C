"""Round 14 "Cavalcade" - batch ZV: 13 civic ladder rungs of content/r14/staging/ZV/_work/art_ZV.tsv.
Painter r14-art-c, 2026-12-05. Icons only.

Twelve rungs join round 11's three civic FAMILIES (icons_r11_ia / ib / ic): Family (coral ground, ring of beads),
Urbanism (slate ground, square wall with towers), Doctrine (crimson ground, octagonal bastion). Each family frame's
material climbs with the rung; a new rung takes the fractional rung between its live neighbours (tech columns from
staging/ZV/_work/live_v1.txt), e.g. Married Women's Property (column 80) sits between Companionate Marriage (rung 5,
column 69) and Protected Childhood (rung 6, column 95) = 5.5. Language Revitalization follows the pack's Language
icons (one object on a plain ground of its own colour, copper frame; icons_r11_ie).
No text, no flags, no national markings, no real persons.

    python icons_r14_zv.py [ids] --procs 4          -> out/r14_zv/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, porthole, sil, FAMILY_FIELD      # noqa: F401  (round-11 civic families)
from icons_r11_ic import arrow, tank_sil, heli_sil, satellite           # noqa: F401
from icons_r11_id import forearm                                        # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)


# ===================================================================================== helpers (this painter)
def coin(cv, x, y, r, col=GOLD, tilt=1.0, rim=True):
    """One coin seen face on (tilt < 1 squashes it into an ellipse)."""
    m = ell(x, y, r, r * tilt)
    S(cv, m, rgrad(x - r * 0.3, y - r * 0.3 * tilt, r * 1.4, lighten(col, 0.35), darken(col, 0.3)), bv=r * 0.3, gl=0.9, sh=0.4)
    if rim:
        D(cv, ring(x, y, r * 0.72, r * 0.72 * tilt, mw(0.008, 0.003)), darken(col, 0.25))
    return m


def disc(cv, top, bottom, r=0.37, cy=0.5):
    """A coloured round window inside a family ring (the brief's own ground colour)."""
    m = ell(0.5, cy, r)
    cv.over(vgrad(top, bottom, cy - r, cy + r), m)
    cv.mul(ring(0.5, cy, r, r, 0.03) * 0.5, 0.6)
    return m


def oct_window(cv, top, bottom, r=0.40):
    """A coloured window inside the Doctrine octagon."""
    m = regpoly(0.5, 0.5, r, 8, math.pi / 8)
    cv.over(vgrad(top, bottom, 0.5 - r, 0.5 + r), m)
    cv.mul(sub(m, regpoly(0.5, 0.5, r - 0.03, 8, math.pi / 8)) * 0.5, 0.6)
    return m


def square_window(cv, top, bottom):
    """A coloured window inside the Urbanism wall."""
    m = rect(0.115, 0.115, 0.885, 0.885)
    cv.over(vgrad(top, bottom, 0.1, 0.9), m)
    return m


def bust_sil(cv, cx, base, s, col, bun=False):
    """A head-and-shoulders silhouette standing in a window (base = window sill)."""
    m = union(ell(cx, base, s * 0.46, s * 0.34) * band(-9, base), ell(cx, base - s * 0.52, s * 0.20, s * 0.23))
    if bun:
        m = union(m, ell(cx - s * 0.05, base - s * 0.78, s * 0.11, s * 0.09))
    cv.over(col, m)


# ===================================================================================== FAMILY (rungs 5.5 .. 8.5)
@fam('family', 5.5, FAMILY_FIELD)
def hz_civic_married_womens_property(cv):
    R_ = (lambda m: rot(m, -6, 0.5, 0.72))
    S(cv, R_(rect(0.14, 0.58, 0.86, 0.86)), vgrad('#f8eed4', '#d4bf94', 0.58, 0.86), bv=0.012, gl=0.2, sh=0.5)   # the folded deed
    D(cv, R_(rect(0.14, 0.715, 0.86, 0.725)), '#bca67a')
    cv.over('#7a6448', R_(lines([((0.20, y), (0.46, y)) for y in (0.63, 0.67, 0.77, 0.81)], mw(0.009, 0.0035))) * 0.55)
    S(cv, R_(rect(0.60, 0.58, 0.65, 0.86)), '#c8282a', bv=0.006, gl=0.5, sh=0.2)                               # the red ribbon
    S(cv, union(R_(ell(0.585, 0.70, 0.045, 0.028)), R_(ell(0.665, 0.70, 0.045, 0.028))), '#d83a34', bv=0.01, gl=0.5, sh=0.3)
    # the woman's forearm from the upper left, dark sleeve, white cuff
    S(cv, taper([(0.02, 0.10), (0.30, 0.32)], 0.15, 0.13), '#2a2438', bv=0.015, gl=0.3, sh=0.45)
    S(cv, taper([(0.27, 0.30), (0.32, 0.34)], 0.15, 0.15), '#efe8dc', bv=0.008, gl=0.4, sh=0.2)              # lace cuff
    S(cv, union(rot(rrect(0.30, 0.31, 0.48, 0.42, 0.05), -32, 0.39, 0.36), rot(rrect(0.33, 0.27, 0.43, 0.31, 0.02), -60, 0.38, 0.29)), SKINS[1], bv=0.02, gl=0.3, sh=0.4)
    # the leather purse hanging from her fingers, brass clasp
    thin(cv, line([(0.41, 0.40), (0.38, 0.50)], mw(0.014, 0.005)), '#4a2a14', sh=0.2)
    pm = union(ell(0.37, 0.60, 0.12, 0.10) * band(0.52, 9), rect(0.25, 0.50, 0.49, 0.60))
    S(cv, pm, vgrad('#b0703a', '#5a3218', 0.50, 0.70), bv=0.025, gl=0.5, sh=0.5)
    S(cv, union(rect(0.25, 0.48, 0.49, 0.52), ell(0.33, 0.47, 0.022), ell(0.41, 0.47, 0.022)), BRASS, bv=0.008, gl=0.8, sh=0.3)
    # the iron house key on the same fingers
    key(cv, 0.62, 0.44, 0.36, col='#6a6e78', ang=62)


@fam('family', 6.5, FAMILY_FIELD)
def hz_civic_family_allowances(cv):
    disc(cv, '#cfe4f4', '#7aa8d0')
    # the adult hand from above, palm down, fingers tipping
    S(cv, taper([(0.78, 0.04), (0.60, 0.22)], 0.15, 0.13), '#7a4a7a', bv=0.015, gl=0.3, sh=0.45)
    cv.over('#5a3060', lines([((0.70 + 0.02 * i, 0.08 + 0.03 * i), (0.74 + 0.02 * i, 0.12 + 0.03 * i)) for i in range(3)], mw(0.008, 0.003)) * 0.6)
    S(cv, union(rot(rrect(0.46, 0.20, 0.64, 0.30, 0.05), 35, 0.56, 0.25), rot(rrect(0.40, 0.25, 0.52, 0.30, 0.025), 60, 0.47, 0.28)), SKINS[1], bv=0.02, gl=0.3, sh=0.4)
    for i, (x, y) in enumerate(((0.44, 0.38), (0.53, 0.47), (0.46, 0.56))):
        cv.glow(ell(x, y, 0.06), '#ffd860', 0.04, 0.5)
        coin(cv, x, y, 0.07, tilt=0.55 + 0.15 * i)
    S(cv, taper([(0.44, 0.98), (0.48, 0.82)], 0.13, 0.11), '#c84a3a', bv=0.015, gl=0.3, sh=0.4)               # the child's woollen sleeve
    cv.over('#e8d8b0', taper([(0.475, 0.85), (0.48, 0.82)], 0.115, 0.11) * 0.9)
    hand(cv, 0.48, 0.72, 0.26, skin=SKINS[0], kind='open')                                                     # the small open hand


@fam('family', 7.5, FAMILY_FIELD)
def hz_civic_parental_leave(cv):
    disc(cv, '#4a5a8a', '#2a3460')
    cv.glow(ell(0.5, 0.52, 0.26, 0.15), '#fff2c0', 0.06, 0.45)
    S(cv, taper([(0.04, 0.92), (0.28, 0.68)], 0.14, 0.12), '#2a2a36', bv=0.015, gl=0.3, sh=0.45)              # dark sleeve
    S(cv, taper([(0.96, 0.92), (0.72, 0.68)], 0.14, 0.12), '#d8d0bc', bv=0.015, gl=0.3, sh=0.45)              # light sleeve
    bun = union(ell(0.55, 0.55, 0.25, 0.13), ell(0.32, 0.50, 0.14, 0.14))
    S(cv, bun, vgrad('#fff4b8', '#e0c060', 0.36, 0.68), bv=0.03, gl=0.4, sh=0.45)                              # the blanket
    S(cv, poly([(0.40, 0.66), (0.62, 0.42), (0.80, 0.50), (0.66, 0.66)]), vgrad('#a8d8a0', '#5aa060', 0.42, 0.66), bv=0.02, gl=0.4, sh=0.3)   # the green fold
    S(cv, ell(0.31, 0.50, 0.085, 0.09), SKINS[0], bv=0.02, gl=0.3, sh=0.1)                                        # the sleeping face
    D(cv, arc(0.31, 0.50, 0.11, 0.115, 160, 380, mw(0.022, 0.009)), '#f0dc90')                                   # the hood's edge
    cv.over('#6a4a3a', union(arc(0.285, 0.50, 0.022, 0.014, 20, 160, mw(0.009, 0.004)), arc(0.34, 0.50, 0.022, 0.014, 20, 160, mw(0.009, 0.004))))
    cv.over('#f0a090', ell(0.31, 0.545, 0.035, 0.017) * 0.5)
    for x, y, sk in ((0.27, 0.66, SKINS[3]), (0.73, 0.66, SKINS[0])):                                           # the cradling hands
        S(cv, ell(x, y, 0.085, 0.06), sk, bv=0.02, gl=0.3, sh=0.3)


@fam('family', 8.5, FAMILY_FIELD)
def hz_civic_multigenerational_homes(cv):
    disc(cv, '#5a3a8a', '#24164a')
    for x, y in ((0.22, 0.30), (0.78, 0.26), (0.30, 0.20), (0.70, 0.38)):
        glowdot(cv, x, y, 0.006, '#fff6d0', 0.7)
    wall = union(rect(0.32, 0.30, 0.68, 0.87), poly([(0.29, 0.31), (0.5, 0.12), (0.71, 0.31)]))
    S(cv, rect(0.32, 0.30, 0.68, 0.87), vgrad('#c8906a', '#7a4a34', 0.3, 0.87), bv=0.012, gl=0.2, sh=0.45)
    S(cv, poly([(0.28, 0.32), (0.5, 0.12), (0.72, 0.32)]), '#4a2a30', bv=0.012, gl=0.3, sh=0.4)               # the steep roof
    cv.over('#5a3424', lines([((0.32, y), (0.68, y)) for y in np.arange(0.34, 0.86, 0.04)], mw(0.005, 0.002)) * rect(0.32, 0.30, 0.68, 0.87) * 0.35)
    wins = ((0.5, 0.22, 0.055, 0.06, 0.34, True), (0.41, 0.42, 0.065, 0.08, 0.40, False), (0.59, 0.42, 0.065, 0.08, 0.34, False),
            (0.41, 0.62, 0.065, 0.08, 0.22, False))
    for (x, y, w, h, s_, bun) in wins:
        m = rect(x - w, y - h, x + w, y + h)
        cv.over(vgrad('#fff2b8', '#f0b040', y - h, y + h), m)
        cv.glow(m, '#ffd070', 0.04, 0.5)
        bust_sil(cv, x, y + h, s_ * h * 2.6, '#3a2028', bun=bun)
        D(cv, sub(rect(x - w - 0.012, y - h - 0.012, x + w + 0.012, y + h + 0.012), m), '#e8d8c0')
    D(cv, union(rect(0.53, 0.60, 0.65, 0.87), ell(0.59, 0.60, 0.06, 0.04)), '#3a2018', depth=-1)              # the door
    cv.add('#ffd070', ell(0.59, 0.90, 0.10, 0.02) * 0.4)


# ===================================================================================== URBANISM (rungs 4.5 .. 9.3)
@fam('cities', 4.5)
def hz_civic_improvement_commissions(cv):
    square_window(cv, '#141c34', '#0a0e1c')
    wall = rect(0.115, 0.115, 0.885, 0.70)
    cv.over(vgrad('#5a3a30', '#3a2420', 0.1, 0.7), wall)                                                        # the brick wall
    cv.over('#2a1612', lines([((0.12, y), (0.88, y)) for y in np.arange(0.15, 0.70, 0.045)], mw(0.006, 0.0025)) * 0.6)
    cv.over('#2a1612', lines([((x + 0.04 * (int(y / 0.045) % 2), y), (x + 0.04 * (int(y / 0.045) % 2), y + 0.045)) for y in np.arange(0.15, 0.66, 0.045) for x in np.arange(0.12, 0.88, 0.08)], mw(0.005, 0.002)) * 0.5)
    cob = Z()
    for j, y in enumerate(np.arange(0.73, 0.90, 0.045)):
        for x in np.arange(0.12 + 0.025 * (j % 2), 0.90, 0.05):
            cob = union(cob, ell(x, y, 0.022, 0.016))
    S(cv, cob * rect(0.115, 0.70, 0.885, 0.885), '#9a948a', bv=0.008, gl=0.5, sh=0.2, ol=0.5)                 # fresh cobbles
    cv.add('#ffc860', blur(ell(0.50, 0.70, 0.34, 0.16), 0.06) * 0.55)
    # the iron wall bracket and the oil lamp
    S(cv, union(rect(0.16, 0.24, 0.20, 0.34), line(bez((0.18, 0.28), (0.36, 0.20), (0.50, 0.24), 12), mw(0.022, 0.009))), '#1e1e22', bv=0.006, gl=0.5, sh=0.4)
    S(cv, line(bez((0.20, 0.33), (0.34, 0.34), (0.42, 0.26), 10), mw(0.012, 0.005)), '#1e1e22', bv=0.004, sh=0.3)
    gl_ = poly([(0.43, 0.32), (0.57, 0.32), (0.60, 0.50), (0.40, 0.50)])
    cv.glow(gl_, '#ffc040', 0.10, 1.0)
    S(cv, gl_, vgrad('#fff8c0', '#ffb030', 0.32, 0.5), bv=0.01, gl=0.8, sh=0.2, ol=0.3)
    D(cv, lines([((0.5, 0.32), (0.5, 0.50))], mw(0.010, 0.004)), '#1e1e22')
    S(cv, poly([(0.40, 0.33), (0.5, 0.22), (0.60, 0.33)]), '#24242a', bv=0.008, gl=0.6, sh=0.3)
    S(cv, rect(0.39, 0.50, 0.61, 0.53), '#24242a', bv=0.006, gl=0.5, sh=0.3)
    flame(cv, 0.5, 0.40, 0.08, glow=False)
    # the stiff broom leaning on the wall
    S(cv, line([(0.82, 0.30), (0.72, 0.76)], mw(0.022, 0.009)), '#a87a48', bv=0.006, gl=0.4, sh=0.45)
    S(cv, rot(poly([(0.66, 0.74), (0.78, 0.74), (0.80, 0.88), (0.64, 0.88)]), -12, 0.72, 0.80), '#c8a050', bv=0.012, gl=0.3, sh=0.45)
    cv.over('#8a6a30', rot(lines([((x, 0.77), (x, 0.88)) for x in np.arange(0.665, 0.79, 0.022)], mw(0.006, 0.0025)), -12, 0.72, 0.80) * 0.6)


@fam('cities', 5.5)
def hz_civic_functional_city(cv):
    S(cv, rect(0.15, 0.15, 0.85, 0.85), vgrad('#f6f2e6', '#e4dcc8', 0.15, 0.85), bv=0.008, gl=0.1, sh=0.45)   # pale paper
    zones = ((0.18, 0.18, 0.47, 0.47, '#c8483a'), (0.53, 0.18, 0.82, 0.47, '#8a8e96'), (0.18, 0.53, 0.47, 0.82, '#5aa048'), (0.53, 0.53, 0.82, 0.82, '#e0a840'))
    for x0, y0, x1, y1, c in zones:
        S(cv, rect(x0, y0, x1, y1), c, bv=0.006, gl=0.2, sh=0.0, ol=0.4)
    cv.over('#8a2a20', union(*[rect(0.21, y, 0.44, y + 0.035) for y in (0.22, 0.30, 0.38)]) * 0.75)            # housing slabs
    cv.over('#5a5e66', union(*[poly([(x, 0.42), (x + 0.04, 0.42), (x + 0.04, 0.30), (x, 0.36)]) for x in (0.57, 0.65, 0.73)]) * 0.8)   # sheds
    cv.over('#2a6a2a', ells([(0.23 + 0.06 * i, 0.58 + 0.07 * j, 0.022, 0.022) for i in range(4) for j in range(3) if (i + j) % 2 == 0]))  # park trees
    cv.over('#a8782a', union(*[rect(0.57 + 0.08 * i, 0.58, 0.62 + 0.08 * i, 0.78) for i in range(3)]) * 0.7)  # office slabs
    S(cv, union(rect(0.15, 0.47, 0.85, 0.53), rect(0.47, 0.15, 0.53, 0.85)), '#ffffff', bv=0.004, gl=0.2, sh=0.25, ol=0.35)   # roads
    D(cv, union(rect(0.15, 0.497, 0.85, 0.503), rect(0.497, 0.15, 0.503, 0.85)), '#c8c4b8')


@fam('cities', 6.5)
def hz_civic_transit_oriented_development(cv):
    square_window(cv, '#cfe6f6', '#f6e6c0')
    S(cv, union(ell(0.10, 0.80, 0.22, 0.16), ell(0.90, 0.80, 0.22, 0.16)) * rect(0.115, 0.6, 0.885, 0.885), '#6aa848', bv=0.01, gl=0.2, sh=0.2)  # fields
    blocks = ((0.20, 0.06, 0.56), (0.27, 0.07, 0.46), (0.35, 0.07, 0.34), (0.43, 0.07, 0.24), (0.51, 0.07, 0.20), (0.59, 0.07, 0.28), (0.67, 0.07, 0.40), (0.75, 0.06, 0.52), (0.81, 0.05, 0.60))
    rng = cv.rng
    for i, (x, w, top) in enumerate(blocks):
        col = ('#9ab0c4', '#d8d0bc', '#7a9ab4', '#c8bca4')[i % 4]
        S(cv, rect(x - w / 2, top, x + w / 2, 0.66), vgrad(lighten(col, 0.15), darken(col, 0.2), top, 0.66), bv=0.006, gl=0.5, sh=0.3, ol=0.4)
        for y in np.arange(top + 0.025, 0.62, 0.04):
            D(cv, rect(x - w / 2 + 0.012, y, x + w / 2 - 0.012, y + 0.014), '#ffe8a0' if rng.random() < 0.3 else '#3a4a5a', bv=0.002, ol=0.15)
    S(cv, rect(0.115, 0.66, 0.885, 0.885), vgrad('#b8b4aa', '#8a8680', 0.66, 0.885), bv=0.004, gl=0.1, sh=0.2)   # the station square
    S(cv, rect(0.16, 0.56, 0.84, 0.59), '#e8ecf0', bv=0.006, gl=0.6, sh=0.35)                                    # the platform canopy
    for x in (0.22, 0.5, 0.78):
        S(cv, rect(x - 0.01, 0.59, x + 0.01, 0.70), '#d8dce2', bv=0.003, sh=0.2)
    tr = union(rrect(0.14, 0.62, 0.78, 0.72, 0.025), ell(0.78, 0.67, 0.08, 0.05) * rect(0.78, 0.6, 0.9, 0.75))
    S(cv, tr, vgrad('#ffffff', '#c8ccd2', 0.62, 0.72), bv=0.016, gl=0.8, sh=0.45)                               # the sleek train
    D(cv, rect(0.14, 0.685, 0.84, 0.70) * tr, '#1aa8a0')
    D(cv, union(*[rect(x, 0.638, x + 0.05, 0.665) for x in np.arange(0.18, 0.74, 0.08)]), '#2a3a4a')
    S(cv, rect(0.115, 0.72, 0.885, 0.76), '#d8d4c8', bv=0.004, gl=0.2, sh=0.3)                                  # the platform edge


@fam('cities', 9.3)
def hz_civic_torus_planning(cv):
    square_window(cv, '#0a0e22', '#020308')
    rng = cv.rng
    for _ in range(26):
        cv.add('#ffffff', ell(0.12 + 0.76 * rng.random(), 0.12 + 0.76 * rng.random(), mw(0.006, 0.0025)) * (0.3 + 0.6 * rng.random()))
    cv.glow(ell(0.17, 0.17, 0.04), '#fff2c0', 0.10, 1.0)
    cv.over('#fffbe8', ell(0.17, 0.17, 0.035))
    cx, cy, rx, ry = 0.5, 0.64, 0.33, 0.14
    for a in (200, 270, 340, 20, 90, 160):                                                                      # spokes (back ones first)
        thin(cv, line([(cx, cy), (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))], mw(0.016, 0.006)), '#9aa2ac', sh=0.2)
    rim = ring(cx, cy, rx, ry, 0.06)
    S(cv, rim, vgrad('#eef0f4', '#6a7480', cy - ry, cy + ry), bv=0.02, gl=0.7, sh=0.4)
    D(cv, ring(cx, cy, rx - 0.012, ry - 0.012, mw(0.020, 0.008)) * band(cy - 0.02, 9), '#5ab048')               # the green inner band
    D(cv, ells([(cx + (rx + 0.002) * math.cos(math.radians(a)), cy + (ry + 0.002) * math.sin(math.radians(a)), 0.008, 0.006) for a in range(15, 170, 18)]), '#ffe9a0')
    S(cv, ell(cx, cy, 0.05, 0.035), '#d8dce2', bv=0.012, gl=0.7, sh=0.3)                                       # the hub
    thin(cv, line([(cx, cy), (0.52, 0.36)], mw(0.014, 0.006)), '#9aa2ac', sh=0.2)
    mir = poly([(0.24, 0.32), (0.66, 0.18), (0.80, 0.30), (0.38, 0.44)])                                         # the tilted mirror
    cv.glow(mir, '#ffe080', 0.05, 0.6)
    S(cv, mir, agrad('#fff6c8', '#b8902a', 30), bv=0.012, gl=0.9, sh=0.4)
    D(cv, sub(mir, poly([(0.28, 0.32), (0.65, 0.20), (0.76, 0.30), (0.39, 0.42)])), '#8a8e96')
    cv.add('#fff2b0', blur(poly([(0.36, 0.40), (0.62, 0.32), (0.66, 0.56), (0.34, 0.60)]), 0.03) * 0.18)


# ===================================================================================== DOCTRINE (rungs 4.5 .. 8.3)
@fam('doctrine', 4.5)
def hz_civic_corps_system(cv):
    R_ = (lambda m: rot(m, 5, 0.5, 0.5))
    S(cv, R_(rect(0.17, 0.20, 0.83, 0.76)), vgrad('#f4e8c8', '#d0b884', 0.2, 0.76), bv=0.012, gl=0.2, sh=0.5)     # the campaign map
    cv.over('#8ab0c8', R_(line(bez((0.20, 0.62), (0.45, 0.50), (0.80, 0.66), 14), mw(0.012, 0.005))) * 0.8)       # a river
    cv.over('#a89060', R_(ells([(0.30, 0.30, 0.04, 0.02), (0.72, 0.28, 0.05, 0.025)])) * 0.6)                       # hills
    tx, ty = 0.68, 0.44
    for sx, sy in ((0.22, 0.26), (0.20, 0.44), (0.24, 0.62)):                                                      # corps converging
        arrow(cv, [(sx, sy), ((sx + tx) / 2, (sy + ty) / 2 + (sy - ty) * 0.15), (tx - 0.05, ty + (sy - ty) * 0.12)], mw(0.022, 0.009), '#2a3a7a', head=2.2)
    S(cv, ring(tx + 0.02, ty, 0.04, 0.04, mw(0.016, 0.006)), '#c8282a', bv=0.004, gl=0.3, sh=0.1, ol=0.3)
    # the marshal's baton across the map
    bm = taper([(0.22, 0.84), (0.80, 0.56)], 0.075, 0.075)
    S(cv, bm, vgrad('#3a4ab0', '#141c5a', 0.56, 0.86), bv=0.025, gl=0.6, sh=0.5)
    for t in (0.0, 1.0):
        x, y = 0.22 + 0.58 * t, 0.84 - 0.28 * t
        S(cv, ell(x, y, 0.045, 0.045), GOLD, bv=0.012, gl=0.8, sh=0.3)
    for t in np.linspace(0.18, 0.82, 5):
        D(cv, star(0.22 + 0.58 * t, 0.84 - 0.28 * t, 0.025, 5, 0.45), '#f0c850')


@fam('doctrine', 6.35)
def hz_civic_flexible_response(cv):
    # art fix pass: one bold emblem - a steel-rimmed olive shield bearing three graded bars (escalation by steps)
    oct_window(cv, '#b8c0c8', '#6a7480')
    shield(cv, 0.5, 0.52, 0.74, col='#5a6a3a', rim='#c8ccd2')
    for i, (x, h) in enumerate(((0.37, 0.14), (0.50, 0.25), (0.63, 0.36))):
        S(cv, rrect(x - 0.045, 0.64 - h, x + 0.045, 0.64, 0.012), vgrad('#fff2c0', '#c8962a', 0.64 - h, 0.64), bv=0.015, gl=0.8, sh=0.45)
    S(cv, rect(0.29, 0.645, 0.71, 0.67), '#e8ecf0', bv=0.006, gl=0.6, sh=0.3)


@fam('doctrine', 6.7)
def hz_civic_airland_battle(cv):
    m = oct_window(cv, '#e8eef2', '#c8d4dc')
    cv.over(vgrad('#d8c08a', '#a8905a', 0.66, 0.9), m * band(0.66, 1.0))                                            # the flat plain
    cv.over('#b89a62', m * band(0.66, 0.675))
    puffs(cv, [(0.16, 0.76, 0.04), (0.10, 0.72, 0.035)], col='#d8c8a0', a=0.6)                                        # dust behind the tank
    tank_sil(cv, 0.36, 0.82, 0.32, col='#4a5230')
    heli_sil(cv, 0.66, 0.56, 0.30, col='#3e4628')
    aircraft(cv, 0.58, 0.28, 0.38, kind='jet', d=1, col='#5a6270', ang=8)
    cv.over('#ffffff', lines([((0.24, 0.30), (0.36, 0.29)), ((0.22, 0.33), (0.36, 0.315))], mw(0.008, 0.003)) * 0.6)


@fam('doctrine', 8.3)
def hz_civic_multi_domain_operations(cv):
    oct_window(cv, '#0e1838', '#050a1a')
    cy_ = '#5ae8ff'
    pts = [(0.5 + 0.27 * math.cos(math.radians(a)), 0.5 + 0.27 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    hx = lines([(pts[i], pts[(i + 1) % 6]) for i in range(6)] + [((0.5, 0.5), p) for p in pts], mw(0.008, 0.003))
    cv.glow(hx, cy_, 0.02, 0.5)
    cv.over('#2a8aa8', hx * 0.8)
    cv.glow(star(0.5, 0.5, 0.15, 5, 0.42), cy_, 0.05, 0.8)
    S(cv, star(0.5, 0.5, 0.14, 5, 0.42), vgrad('#e8fcff', '#5ac8e8', 0.36, 0.64), bv=0.02, gl=0.8, sh=0.3)
    for (x, y) in pts:
        S(cv, ell(x, y, 0.075), '#0e2a4a', bv=0.01, gl=0.4, sh=0.3, ol=0.4)
        cv.over(cy_, ring(x, y, 0.075, 0.075, mw(0.010, 0.004)))
    s_ = 0.05
    W = mw(0.012, 0.005)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3), (x4, y4), (x5, y5) = pts
    sym = union(line([(x0 - s_, y0 + 0.01), (x0 - s_ * 0.5, y0 - 0.012), (x0, y0 + 0.01), (x0 + s_ * 0.5, y0 - 0.012), (x0 + s_, y0 + 0.01)], W),   # wave (top)
                line([(x1 - s_, y1 + 0.03), (x1 - 0.01, y1 - 0.035), (x1 + 0.012, y1 - 0.005), (x1 + 0.025, y1 - 0.02), (x1 + s_, y1 + 0.03)], W),  # mountain
                line([(x2 - 0.03, y2 - 0.025), (x2 + 0.03, y2 + 0.025)], W), line([(x2 - 0.035, y2 + 0.02), (x2 + 0.02, y2 - 0.035)], W),   # satellite
                line([(x3 - 0.04, y3), (x3 + 0.04, y3)], W), line([(x3 + 0.01, y3 - 0.035), (x3 + 0.01, y3 + 0.035)], W),              # aircraft
                line([(x3 - 0.035, y3 - 0.015), (x3 - 0.035, y3 + 0.015)], W),
                line([(x4 - 0.04, y4 + 0.02), (x4 - 0.01, y4 + 0.02), (x4 + 0.01, y4 - 0.02), (x4 + 0.04, y4 - 0.02)], W),           # circuit trace
                arc(x5 - 0.03, y5, 0.03, 0.03, -50, 50, W), arc(x5 - 0.03, y5, 0.055, 0.055, -45, 45, W))                         # radio wave
    sym = union(sym, rect(x2 - 0.012, y2 - 0.012, x2 + 0.012, y2 + 0.012), ell(x4 - 0.04, y4 + 0.02, 0.01), ell(x4 + 0.04, y4 - 0.02, 0.01), ell(x5 - 0.03, y5, 0.01))
    cv.glow(sym, cy_, 0.015, 0.6)
    cv.over('#c8f8ff', sym)


# ===================================================================================== LANGUAGE
@civic_on('#052628', '#2a7a72')
def hz_civic_language_revitalization(cv):
    cv.glow(ell(0.5, 0.46, 0.22, 0.12), '#ffd870', 0.08, 0.7)
    # the open book, its pages glowing
    for k in (-1, 1):
        pg = poly([(0.5, 0.50), (0.5 + k * 0.25, 0.44), (0.5 + k * 0.25, 0.30), (0.5, 0.36)])
        S(cv, pg, vgrad('#fffbe0', '#f0d890', 0.3, 0.5), bv=0.012, gl=0.3, sh=0.3)
        cv.over('#c8a050', lines([((0.5 + k * 0.05, 0.39 + i * 0.03), (0.5 + k * 0.21, 0.35 + i * 0.03)) for i in range(3)], mw(0.007, 0.003)) * pg * 0.6)
    # the woven nest
    nest = union(ell(0.5, 0.60, 0.33, 0.13) * band(0.52, 9), ell(0.5, 0.53, 0.33, 0.06))
    S(cv, nest, vgrad('#8a6034', '#3a2410', 0.48, 0.74), bv=0.03, gl=0.3, sh=0.5)
    # woven bands of grass: arcs following the bowl, light over dark
    for i, y in enumerate(np.arange(0.55, 0.72, 0.035)):
        w_ = 0.31 - (y - 0.55) * 0.7
        pts = [(0.5 + w_ * t, y + 0.02 * math.sin(t * 9 + i)) for t in np.linspace(-1, 1, 24)]
        cv.over('#e0bc78' if i % 2 == 0 else '#c89a58', line(pts, mw(0.012, 0.005)) * nest * 0.85)
    rng = cv.rng
    sticks = [((0.17 + 0.66 * rng.random(), 0.52 + 0.05 * rng.random()), (rng.random() - 0.5) * 0.16) for _ in range(7)]
    S(cv, lines([((x, y), (x + dx, y - 0.04 - 0.03 * rng.random())) for (x, y), dx in sticks], mw(0.010, 0.004)), '#6a4422', bv=0.003, sh=0.3, ol=0.4)
    # the fern frond curling up beside it, ending in a coil
    st = bez((0.22, 0.58), (0.10, 0.36), (0.20, 0.20), 14)
    S(cv, line(st, mw(0.016, 0.007)), '#3a9a4a', bv=0.004, gl=0.4, sh=0.3)
    S(cv, arc(0.235, 0.215, 0.035, 0.035, 150, 520, mw(0.016, 0.007)), '#3a9a4a', bv=0.004, gl=0.4, sh=0.3)
    for i, (x, y) in enumerate(st[2:-2:2]):
        for k in (-1, 1):
            S(cv, rot(ell(x + k * 0.035, y, 0.035, 0.014), k * 25, x + k * 0.035, y), '#5ac05a', bv=0.006, gl=0.4, sh=0.2, ol=0.4)


if __name__ == '__main__':
    run('icons_r14_zv', ICONS, 'r14_zv', procs=4)
