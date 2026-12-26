"""Round 11 "Grandeur" - batch IB: the civic category URBANISM (CIVICOPTION_HZ_CITIES, 11 civics), painter r11-art-e1.

Family look (see icons_r11_ia): slate ground, a square wall frame with corner towers whose material climbs with the
rung. The rungs run from a cluster of roofs to a cluster of habitats.

    python icons_r11_ib.py [ids] [--procs 4]      -> art/out/r11_ib/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, porthole, sil   # noqa: F401  (this painter's family helpers)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)
CLAY, OCHRE, CREAM = '#c8955a', '#d8a868', '#efe4cc'


def cube(cv, x, top, w, h, dz, col, roof=None):
    """A flat-roofed block in an oblique view: front face, top face (shifted up-right by dz), right side."""
    S(cv, poly([(x + w, top), (x + w + dz, top - dz * 0.6), (x + w + dz, top + h - dz * 0.6), (x + w, top + h)]), darken(col, 0.25), bv=0.006, gl=0.1, sh=0.3)
    S(cv, rect(x, top, x + w, top + h), col, bv=0.008, gl=0.15, sh=0.35)
    S(cv, poly([(x, top), (x + w, top), (x + w + dz, top - dz * 0.6), (x + dz, top - dz * 0.6)]), roof or lighten(col, 0.18), bv=0.006, gl=0.2, sh=0.0)


def ladder(cv, x, y0, y1, col='#7a5030'):
    thin(cv, lines([((x - 0.015, y0), (x - 0.010, y1)), ((x + 0.015, y0), (x + 0.020, y1))], mw(0.010, 0.004)), col, sh=0.2)
    cv.over(col, lines([((x - 0.012, y), (x + 0.017, y)) for y in np.linspace(y0 - 0.02, y1 + 0.02, 4)], mw(0.008, 0.003)))


# ===================================================================================== URBANISM (11 rungs)
@fam('cities', 0)
def hz_civic_organic_growth(cv):
    S(cv, rect(0.12, 0.80, 0.88, 0.86), '#8a6a40', bv=0.006, sh=0.3)
    rows = (((0.14, 0.40, 0.22, 0.20), (0.36, 0.36, 0.20, 0.24), (0.56, 0.42, 0.20, 0.18)),
            ((0.12, 0.58, 0.20, 0.22), (0.32, 0.54, 0.24, 0.26), (0.56, 0.60, 0.22, 0.20)))
    for row in rows:
        for (x, top, w, h) in row:
            cube(cv, x, top, w, h, 0.07, CLAY if (x * 100) % 3 < 1.5 else OCHRE)
    for (x, top, w) in ((0.40, 0.36, 0.20), (0.18, 0.58, 0.20), (0.64, 0.60, 0.22)):          # roof hatches and ladders
        hx = x + w * 0.45
        D(cv, poly([(hx - 0.03, top - 0.012), (hx + 0.03, top - 0.012), (hx + 0.045, top - 0.032), (hx - 0.015, top - 0.032)]), '#2a1a0e', depth=-1)
        ladder(cv, hx + 0.01, top - 0.02, top - 0.15)
    sil(cv, 0.52, 0.535, 0.12, '#5a3a2a')
    sil(cv, 0.28, 0.375, 0.10, '#6a3a2a')


@fam('cities', 1)
def hz_civic_temple_cities(cv):
    mud = '#c89a62'
    for (x0, x1, y0, y1) in ((0.22, 0.78, 0.46, 0.58), (0.31, 0.69, 0.35, 0.46), (0.39, 0.61, 0.27, 0.35)):
        S(cv, rect(x0, y0, x1, y1), vgrad(lighten(mud, 0.12), darken(mud, 0.15), y0, y1), bv=0.01, gl=0.2, sh=0.4)
        cv.over(darken(mud, 0.3), lines([((x, y0 + 0.01), (x, y1 - 0.01)) for x in np.arange(x0 + 0.03, x1, 0.04)], mw(0.006, 0.0025)) * 0.35)
    S(cv, poly([(0.465, 0.58), (0.535, 0.58), (0.52, 0.27), (0.48, 0.27)]), lighten(mud, 0.22), bv=0.006, gl=0.2, sh=0.2)   # the stair
    S(cv, rect(0.44, 0.18, 0.56, 0.27), '#e0c090', bv=0.008, gl=0.3, sh=0.3)                                                # the shrine
    S(cv, rect(0.42, 0.165, 0.58, 0.19), '#3a6aa8', bv=0.006, gl=0.5, sh=0.2)
    wall = union(rect(0.13, 0.58, 0.87, 0.68), *[rect(x, 0.55, x + 0.035, 0.58) for x in np.arange(0.13, 0.86, 0.07)])
    S(cv, wall, '#b08050', bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(rect(0.47, 0.62, 0.53, 0.68), ell(0.5, 0.62, 0.03, 0.02)), '#3a2412', depth=-1)
    S(cv, rect(0.12, 0.69, 0.88, 0.73), vgrad('#6ab0e0', '#2a6aa0', 0.69, 0.73), bv=0.004, gl=0.7, sh=0.1, ol=0.3)          # the river
    # the counting tablet with round tally impressions
    tab = rot(rrect(0.60, 0.66, 0.86, 0.88, 0.04), 10, 0.73, 0.77)
    S(cv, tab, vgrad('#d8b080', '#a87a48', 0.66, 0.88), bv=0.025, gl=0.3, sh=0.5)
    D(cv, rot(ells([(0.64 + 0.045 * i, 0.71 + 0.06 * j, 0.014, 0.014) for i in range(5) for j in range(3) if (i + j * 2) % 7 != 6]), 10, 0.73, 0.77), '#7a5030', depth=-1)


def _plane(u, v):
    """The oblique town plane of the Hippodamian grid: u to the right, v toward the viewer."""
    return (0.24 + 0.56 * u / 4 - 0.12 * v / 4, 0.20 + 0.08 * u / 4 + 0.46 * v / 4)


@fam('cities', 2)
def hz_civic_hippodamian_plan(cv):
    P = _plane
    cv.over(vgrad('#3a8ac8', '#1a4a8a', 0.6, 0.9), poly([P(-0.4, 4.15), P(4.6, 4.15), P(5.2, 5.6), P(-0.4, 5.6)]))   # the harbour
    S(cv, poly([P(-0.25, -0.25), P(4.25, -0.25), P(4.25, 4.2), P(-0.25, 4.2)]), '#d8ccb0', bv=0.008, gl=0.1, sh=0.4)  # streets
    for i in range(4):
        for j in range(4):
            q = [P(i + 0.12, j + 0.12), P(i + 0.88, j + 0.12), P(i + 0.88, j + 0.88), P(i + 0.12, j + 0.88)]
            if (i, j) == (2, 1):                    # the agora: an open square with a stoa
                S(cv, poly(q), '#e8dcc0', bv=0.004, sh=0.0, ol=0.3)
                S(cv, poly([P(i + 0.15, j + 0.15), P(i + 0.85, j + 0.15), P(i + 0.85, j + 0.32), P(i + 0.15, j + 0.32)]), '#f6f2ea', bv=0.004, sh=0.2)
                continue
            fr = [q[3], q[2], (q[2][0], q[2][1] + 0.025), (q[3][0], q[3][1] + 0.025)]
            S(cv, poly(fr), '#f2eee4', bv=0.004, gl=0.1, sh=0.3, ol=0.4)
            if (i, j) == (1, 0):                    # the temple on its terrace
                S(cv, poly(q), '#f6f2ea', bv=0.006, gl=0.3, sh=0.0, ol=0.4)
                S(cv, poly([P(i + 0.3, j + 0.2), P(i + 0.7, j + 0.2), P(i + 0.7, j + 0.8), P(i + 0.3, j + 0.8)]), '#c86a42', bv=0.006, gl=0.3, sh=0.3)
            else:
                S(cv, poly(q), '#c8643a' if (i + j) % 3 else '#b85a34', bv=0.006, gl=0.25, sh=0.0, ol=0.4)
                D(cv, line([((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2), ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2)], mw(0.006, 0.0025)), '#8a3a1e')
    for k in range(3):                              # moored ships
        x, y = P(0.6 + 1.4 * k, 4.75)
        S(cv, poly([(x - 0.05, y), (x + 0.05, y), (x + 0.035, y + 0.02), (x - 0.035, y + 0.02)]), '#6a4428', bv=0.004, sh=0.2)


@fam('cities', 3)
def hz_civic_chartered_towns(cv):
    stone = '#d8b478'
    arc_m = sub(rect(0.14, 0.18, 0.86, 0.50), union(*[union(rect(x - 0.06, 0.32, x + 0.06, 0.51), ell(x, 0.32, 0.06, 0.06)) for x in (0.23, 0.41, 0.59, 0.77)]))
    S(cv, poly([(0.12, 0.18), (0.88, 0.18), (0.82, 0.12), (0.18, 0.12)]), '#8a4a2a', bv=0.006, gl=0.2, sh=0.3)
    S(cv, arc_m, vgrad(lighten(stone, 0.1), darken(stone, 0.15), 0.18, 0.5), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#3a2414', union(*[union(rect(x - 0.06, 0.32, x + 0.06, 0.50), ell(x, 0.32, 0.06, 0.06)) for x in (0.23, 0.41, 0.59, 0.77)]) * 0.75)
    D(cv, union(*[rect(x - 0.05, 0.22, x - 0.02, 0.27) for x in (0.27, 0.45, 0.63, 0.81)]), '#3a2a1a')
    # the charter on its cord, the big seal
    ch = rot(rect(0.25, 0.42, 0.75, 0.70), -5, 0.5, 0.56)
    S(cv, ch, vgrad('#f8eed6', '#d8c49c', 0.42, 0.70), bv=0.01, gl=0.2, sh=0.5)
    cv.over('#6a5038', rot(lines([((0.30, y), (0.70 - 0.08 * (i % 2), y)) for i, y in enumerate(np.arange(0.47, 0.64, 0.035))], mw(0.008, 0.003)), -5, 0.5, 0.56) * 0.6)
    S(cv, line([(0.49, 0.69), (0.47, 0.76), (0.50, 0.80)], mw(0.016, 0.006)), '#c8a040', bv=0.004, sh=0.2)
    S(cv, line([(0.52, 0.69), (0.53, 0.76), (0.50, 0.80)], mw(0.016, 0.006)), '#3a6a3a', bv=0.004, sh=0.2)
    S(cv, union(ell(0.5, 0.80, 0.095), ell(0.43, 0.84, 0.03), ell(0.58, 0.77, 0.025)), rgrad(0.47, 0.77, 0.12, '#e8483a', '#8a1010'), bv=0.03, gl=0.6, sh=0.5)
    D(cv, ring(0.5, 0.80, 0.058, 0.058, mw(0.01, 0.004)), '#7a0e0e', depth=-1)
    D(cv, star(0.5, 0.80, 0.035, 6, 0.5), '#7a0e0e', depth=-1)


@fam('cities', 4)
def hz_civic_grand_manner(cv):
    vx, vy = 0.5, 0.50
    cv.add('#ffb860', blur(ell(0.5, 0.40, 0.30, 0.20), 0.06) * 0.35)                            # evening glow
    S(cv, rect(0.26, 0.40, 0.74, 0.52), vgrad('#efe2c4', '#b8a074', 0.40, 0.52), bv=0.008, gl=0.3, sh=0.35)      # the church front
    cv.over('#8a7452', lines([((x, 0.42), (x, 0.51)) for x in np.arange(0.29, 0.73, 0.04)], mw(0.008, 0.003)) * 0.6)
    S(cv, union(ell(0.5, 0.34, 0.16, 0.15) * band(-9, 0.34), rect(0.36, 0.33, 0.64, 0.41)), vgrad('#f4e6c4', '#b89a6a', 0.19, 0.41), bv=0.02, gl=0.5, sh=0.3)   # the dome
    S(cv, rect(0.485, 0.14, 0.515, 0.20), '#d8b040', bv=0.004, sh=0.1)
    S(cv, poly([(0.26, 0.90), (0.74, 0.90), (0.515, vy), (0.485, vy)]), vgrad('#e8d8b0', '#c8b088', vy, 0.9), bv=0.004, gl=0.1, sh=0.0, ol=0.3)   # the avenue
    for k in (-1, 1):                                                                               # rows of trees
        for t in np.linspace(0.92, 0.0, 7):
            x = vx + k * (0.06 + 0.30 * (1 - t))
            y = vy + 0.38 * (1 - t) ** 1.0 + 0.02
            r = 0.012 + 0.06 * (1 - t)
            S(cv, rect(x - r * 0.12, y - r * 0.4, x + r * 0.12, y + r * 0.6), '#5a3a22', bv=0.003, sh=0.1, ol=0.3)
            S(cv, ell(x, y - r * 0.9, r, r * 1.1), vgrad('#6aa848', '#2a6a2a', y - r * 2, y), bv=0.01, gl=0.3, sh=0.25)
    K.obelisk(cv, 0.5, 0.60, 0.42, w=0.06, col='#c8a07a', cap=GOLD)


@fam('cities', 5)
def hz_civic_grand_boulevards(cv):
    box = rect(0.115, 0.115, 0.885, 0.885)
    cv.over(vgrad('#e8dcc0', '#c8b894', 0.1, 0.9), box)                                            # cream blocks
    cv.over('#6a7484', lines([((0.12, y), (0.88, y)) for y in np.arange(0.15, 0.88, 0.07)] + [((x, 0.12), (x, 0.88)) for x in np.arange(0.15, 0.88, 0.07)], mw(0.006, 0.0025)) * box * 0.35)
    roads, trees = Z(), []
    for i in range(12):
        a = math.radians(i * 30 + 15)
        x1, y1 = 0.5 + 0.6 * math.cos(a), 0.5 + 0.6 * math.sin(a)
        w = 0.055 if i % 3 == 0 else 0.035
        roads = union(roads, line([(0.5, 0.5), (x1, y1)], w))
        for t in np.arange(0.17, 0.5, 0.06):
            for s_ in (-1, 1):
                trees.append((0.5 + t * math.cos(a) - s_ * w * 0.55 * math.sin(a), 0.5 + t * math.sin(a) + s_ * w * 0.55 * math.cos(a), 0.012, 0.012))
    S(cv, roads * box, '#b8b4ac', bv=0.004, gl=0.1, sh=0.3, ol=0.4)
    S(cv, ells(trees) * box, '#3a8a3a', bv=0.006, gl=0.4, sh=0.3, ol=0.4)
    S(cv, ell(0.5, 0.5, 0.13), '#cfcac0', bv=0.008, gl=0.2, sh=0.35)                                # the round place
    S(cv, ring(0.5, 0.5, 0.10, 0.10, 0.02), '#3a8a3a', bv=0.004, gl=0.3, sh=0.1)
    S(cv, rect(0.46, 0.47, 0.54, 0.53), '#f4ecd8', bv=0.01, gl=0.5, sh=0.5)                          # the arch, from above
    D(cv, rect(0.485, 0.47, 0.515, 0.53), '#8a8478')


@fam('cities', 6)
def hz_civic_town_and_country_planning(cv):
    S(cv, ell(0.5, 0.5, 0.36), '#c8d4a0', bv=0.01, gl=0.1, sh=0.3)                                 # open country
    S(cv, ring(0.5, 0.5, 0.29, 0.29, 0.13), '#4a9a3a', bv=0.01, gl=0.2, sh=0.0, ol=0.4)            # the green belt
    rng = cv.rng
    pts = []
    for _ in range(46):
        a, r = rng.random() * 6.283, 0.24 + 0.10 * rng.random()
        pts.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a), 0.022, 0.022))
    S(cv, ells(pts), '#2a6a2a', bv=0.008, gl=0.3, sh=0.3, ol=0.4)
    S(cv, line(bez((0.10, 0.62), (0.40, 0.40), (0.90, 0.52), 16), 0.028), '#b8b4aa', bv=0.004, gl=0.1, sh=0.3)    # the road through
    S(cv, ell(0.5, 0.5, 0.21), '#d8d0c0', bv=0.008, sh=0.2)                                         # the new town
    for r_, n in ((0.17, 14), (0.11, 9)):
        for i in range(n):
            a = 6.283 * i / n
            x, y = 0.5 + r_ * math.cos(a), 0.5 + r_ * math.sin(a)
            S(cv, rot(rect(x - 0.032, y - 0.012, x + 0.032, y + 0.012), -math.degrees(a) + 90, x, y), '#b85a3a', bv=0.004, gl=0.3, sh=0.3, ol=0.4)
    S(cv, rect(0.46, 0.44, 0.54, 0.52), '#f0f0ec', bv=0.014, gl=0.5, sh=0.6)                        # the central tower
    cv.mul(poly([(0.54, 0.52), (0.62, 0.58), (0.62, 0.50), (0.54, 0.44)]) * 0.5, 0.6)
    S(cv, rect(0.42, 0.55, 0.58, 0.58), '#8a9aaa', bv=0.004, sh=0.3)                                 # the station


@fam('cities', 7)
def hz_civic_compact_city(cv):
    rng = cv.rng
    for (x0, x1, top, col) in ((0.14, 0.30, 0.30, '#a85a3a'), (0.30, 0.46, 0.22, '#d8c8a8'), (0.54, 0.70, 0.26, '#9a5236'), (0.70, 0.86, 0.32, '#c8b890')):
        S(cv, rect(x0, top, x1, 0.84), vgrad(col, darken(col, 0.25), top, 0.84), bv=0.008, gl=0.2, sh=0.35)
        for y in np.arange(top + 0.03, 0.70, 0.055):
            for x in np.arange(x0 + 0.02, x1 - 0.03, 0.04):
                D(cv, rect(x, y, x + 0.022, y + 0.032), '#ffd870' if rng.random() < 0.6 else '#3a3a48', bv=0.002, ol=0.2)
        S(cv, rect(x0 + 0.005, 0.72, x1 - 0.005, 0.745), ('#c84a3a', '#3a7a5a', '#d8a040', '#3a5a9a')[int(x0 * 10) % 4], bv=0.004, sh=0.2)   # shop awnings
        D(cv, rect(x0 + 0.01, 0.75, x1 - 0.01, 0.82), '#ffe8a0', ol=0.2)
    hall = union(rect(0.38, 0.56, 0.62, 0.84), ell(0.5, 0.56, 0.12, 0.10) * band(-9, 0.56))         # the glass station
    S(cv, hall, vgrad('#bfe4f8', '#4a8ab0', 0.46, 0.84), bv=0.012, gl=0.9, sh=0.45)
    cv.over('#e8f4fc', lines([((x, 0.48), (x, 0.84)) for x in np.arange(0.41, 0.61, 0.04)] + [((0.38, y), (0.62, y)) for y in (0.64, 0.74)], mw(0.006, 0.0025)) * hall * 0.6)
    cv.glow(hall, '#bfe8ff', 0.04, 0.3)
    S(cv, rect(0.115, 0.845, 0.885, 0.88), '#c8302a', bv=0.004, gl=0.3, sh=0.2)                      # the red bus lane
    S(cv, rrect(0.16, 0.79, 0.36, 0.86, 0.015), '#d83a2a', bv=0.01, gl=0.5, sh=0.4)                  # a bus
    D(cv, rect(0.18, 0.80, 0.34, 0.825), '#2a3a4a')
    for x in (0.70, 0.80):                                                                            # street trees
        S(cv, ell(x, 0.78, 0.035, 0.04), '#3a8a3a', bv=0.01, gl=0.3, sh=0.3)


@fam('cities', 8.5)   # the Nanotech sidegrade pair (Earth): same rung as Habitat Zoning
def hz_civic_arcological_planning(cv):
    S(cv, ell(0.5, 0.86, 0.40, 0.05), '#e4d0a0', bv=0.01, gl=0.1, sh=0.3)                           # desert plain
    n = 7
    for i in range(n):
        y1 = 0.84 - i * 0.092
        y0 = y1 - 0.092
        hw = 0.40 - i * 0.052
        S(cv, rect(0.5 - hw, y0, 0.5 + hw, y1), vgrad('#d8d6d0', '#8a8a86', y0, y1), bv=0.006, gl=0.3, sh=0.35)
        D(cv, rect(0.5 - hw, y0, 0.5 + hw, y0 + 0.018), '#5aa040', gl=0.4)                           # terrace gardens
        cv.over('#2a3a4a', lines([((x, y0 + 0.045), (x + 0.012, y0 + 0.045)) for x in np.arange(0.5 - hw + 0.02, 0.5 + hw - 0.02, 0.028)], mw(0.008, 0.0035)) * 0.8)
        cv.add('#ffe8a0', lines([((x, y0 + 0.065), (x + 0.012, y0 + 0.065)) for x in np.arange(0.5 - hw + 0.03, 0.5 + hw - 0.02, 0.056)], mw(0.006, 0.0025)) * 0.5)
    S(cv, rect(0.46, 0.13, 0.54, 0.196), '#e8ecf0', bv=0.008, gl=0.6, sh=0.3)
    S(cv, poly([(0.47, 0.90), (0.53, 0.90), (0.56, 0.98), (0.44, 0.98)]) * band(-9, 0.885), '#8a8478', bv=0.002, sh=0.1)


@fam('cities', 8.5)   # the Nanotech sidegrade pair (orbital)
def hz_civic_habitat_zoning(cv):
    porthole(cv, top='#101838')
    zones = (('#efe4cc', 'homes'), ('#5aa040', 'park'), ('#c8c040', 'fields'), ('#efe4cc', 'homes'), ('#5aa040', 'park'), ('#c8c040', 'fields'))
    cv.glow(ring(0.5, 0.5, 0.25, 0.25, 0.14), '#bfe4ff', 0.03, 0.4)
    S(cv, ring(0.5, 0.5, 0.25, 0.25, 0.16), '#c8ccd2', bv=0.02, gl=0.6, sh=0.4)
    for i, (col, kind) in enumerate(zones):
        a0, a1 = i * 60 + 3, i * 60 + 57
        m = sub(pie(0.5, 0.5, 0.315, a0, a1), ell(0.5, 0.5, 0.19))
        D(cv, m, col, gl=0.3)
        am = math.radians((a0 + a1) / 2)
        if kind == 'homes':
            cv.over('#b85a3a', ells([(0.5 + r * math.cos(am + da), 0.5 + r * math.sin(am + da), 0.012, 0.012) for r in (0.22, 0.28) for da in (-0.3, -0.1, 0.1, 0.3)]))
        elif kind == 'park':
            cv.over('#2a6a2a', ells([(0.5 + r * math.cos(am + da), 0.5 + r * math.sin(am + da), 0.016, 0.016) for r in (0.23, 0.28) for da in (-0.25, 0.05, 0.3)]))
        else:
            cv.over('#8a8a20', lines([((0.5 + 0.20 * math.cos(am + da), 0.5 + 0.20 * math.sin(am + da)), (0.5 + 0.31 * math.cos(am + da), 0.5 + 0.31 * math.sin(am + da))) for da in np.linspace(-0.4, 0.4, 6)], mw(0.008, 0.003)) * m)
    cv.add('#fff8e0', ring(0.5, 0.5, 0.32, 0.32, mw(0.012, 0.005)) * 0.7)                           # the window strip
    S(cv, union(*[line([(0.5, 0.5), (0.5 + 0.19 * math.cos(math.radians(a)), 0.5 + 0.19 * math.sin(math.radians(a)))], mw(0.016, 0.006)) for a in (30, 150, 270)]), '#9aa2ac', bv=0.004, sh=0.2)
    S(cv, ell(0.5, 0.5, 0.05), '#d8dce2', bv=0.015, gl=0.7, sh=0.3)


@fam('cities', 10)
def hz_civic_habitat_clusters(cv):
    porthole(cv, top='#0e1430', n=30)
    cv.glow(ell(0.20, 0.24, 0.04), '#ffe8a0', 0.12, 1.0)
    cv.over('#fffbe8', ell(0.20, 0.24, 0.035))
    hab = ((0.36, 0.36, 0.26, 30), (0.70, 0.34, 0.22, -20), (0.30, 0.66, 0.22, -35), (0.66, 0.66, 0.30, 15), (0.52, 0.50, 0.16, 70))
    links = [(0, 4), (1, 4), (2, 4), (3, 4), (0, 2), (1, 3)]
    lm = lines([((hab[a][0], hab[a][1]), (hab[b][0], hab[b][1])) for a, b in links], mw(0.008, 0.003))
    cv.glow(lm, '#ffd070', 0.02, 0.8)
    cv.over('#ffe8a0', lm * 0.9)
    for x, y, L, a in hab:
        module_cyl(cv, x, y, L, L * 0.22, a, col='#d8dce4', band_='#e8c060', windows=False)
        cv.add('#ffe8a0', rot(rect(x - L * 0.4, y - L * 0.02, x + L * 0.4, y + L * 0.02), a, x, y) * 0.8)
    for (x, y) in ((0.53, 0.35), (0.42, 0.58)):
        glowdot(cv, x, y, 0.008, '#fff6d0', 0.9)


if __name__ == '__main__':
    run('icons_r11_ib', ICONS, 'r11_ib', procs=4)
