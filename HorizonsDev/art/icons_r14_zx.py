"""Round 14 "Cavalcade" - batch ZX: 17 civics of live categories (Religion, Currency, Workforce, Immigration,
Agriculture, Garbage, Foreign Affairs, Justice, Purpose) of content/r14/staging/ZX/_work/art_ZX.tsv.
Painter r14-art-c, 2026-12-05. Icons only.

Same style as icons_r14_zw (one bold object or small scene on a plain ground of its own colour, copper frame).
Departures from the briefs, on purpose: Seeker Spirituality shows plain stars (no symbols of living faiths drawn
small in a sky); Free Movement Area has no flags at all (the brief's "two plain flags" add nothing and invite a
reading as some state's flag); the hazard drum carries stripes and a flame pictogram, no letters or "!"; the
regional ring is a ring of linked arms in many sleeve colours around a cluster of invented coast shapes (no real
map). The Moonshot crescent carries a target and no star beside it (not the crescent-and-star emblem).

    python icons_r14_zx.py [ids] --procs 4          -> out/r14_zx/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, clasp                            # noqa: F401
from icons_r11_ie import gavel, waves                                   # noqa: F401
from icons_r11_id import forearm                                        # noqa: F401
from icons_r14_zv import coin                                           # noqa: F401  (this painter's batch ZV)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)


# ===================================================================================== helpers (this painter)
def stars_(cv, n=24, x0=0.12, x1=0.88, y0=0.12, y1=0.60):
    rng = cv.rng
    for _ in range(n):
        cv.add('#ffffff', ell(x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), mw(0.006, 0.0025)) * (0.3 + 0.6 * rng.random()))


def globe(cv, cx, cy, r, sea=('#7ac0f0', '#1a5aa0'), land='#5aa048'):
    m = ell(cx, cy, r)
    S(cv, m, rgrad(cx - r * 0.35, cy - r * 0.35, r * 1.6, sea[0], sea[1]), bv=r * 0.12, gl=0.6, sh=0.45)
    cv.over(land, inter(m, union(ell(cx - r * 0.35, cy - r * 0.25, r * 0.30, r * 0.22), ell(cx + r * 0.25, cy - r * 0.05, r * 0.35, r * 0.20),
                                 ell(cx - r * 0.10, cy + r * 0.45, r * 0.22, r * 0.15), ell(cx + r * 0.55, cy + r * 0.45, r * 0.15, r * 0.12))))
    cv.over('#ffffff', inter(m, union(arc(cx, cy, r * 0.98, r * 0.35, 0, 360, mw(0.006, 0.0025)), arc(cx, cy, r * 0.35, r * 0.98, 0, 360, mw(0.006, 0.0025)))) * 0.25)
    return m


def deer(cv, cx, base, s, col='#8a5a30', d=1):
    """A small stag in profile, facing d (feet at base, height s)."""
    def P(x, y):
        return (cx + d * x * s, base - y * s)
    body = ell(*P(0.0, 0.52), s * 0.30, s * 0.13)
    neck = poly([P(0.18, 0.58), P(0.30, 0.86), P(0.38, 0.84), P(0.28, 0.52)])
    head = rot(ell(*P(0.38, 0.86), s * 0.09, s * 0.045), -d * 25, *P(0.38, 0.86))
    legs = union(*[line([P(x, 0.46), P(x + 0.02 * (i % 2), 0.0)], s * 0.035) for i, x in enumerate((-0.22, -0.14, 0.14, 0.22))])
    S(cv, union(body, neck, head, legs), col, bv=0.008, gl=0.3, sh=0.3)
    ant = union(line([P(0.33, 0.90), P(0.28, 1.08), P(0.20, 1.14)], s * 0.022), line([P(0.29, 1.02), P(0.36, 1.10)], s * 0.02),
                line([P(0.37, 0.90), P(0.40, 1.06)], s * 0.02))
    S(cv, ant, '#d8c8a0', bv=0.003, gl=0.3, sh=0.2, ol=0.4)


# ===================================================================================== RELIGION
@civic_on('#0c0a2e', '#3a2a80')
def hz_civic_seeker_spirituality(cv):
    stars_(cv, 34, y1=0.58)
    cl = [(0.24, 0.20), (0.32, 0.26), (0.42, 0.22), (0.50, 0.30)]
    cv.over('#a8b0ff', lines(list(zip(cl, cl[1:])), mw(0.006, 0.0025)) * 0.35)
    for x, y in cl + [(0.70, 0.18), (0.78, 0.30), (0.64, 0.40)]:
        glowdot(cv, x, y, 0.010, '#fff6d0', 0.8)
    S(cv, union(ell(0.25, 0.80, 0.40, 0.22), ell(0.82, 0.74, 0.30, 0.18)) * band(0.58, 9), vgrad('#2a2050', '#140e2a', 0.56, 0.9), bv=0.01, gl=0.1, sh=0.2)   # dark hills
    path = poly([(0.40, 0.92), (0.62, 0.92), (0.56, 0.80), (0.50, 0.72), (0.56, 0.64), (0.54, 0.60), (0.51, 0.60), (0.50, 0.65), (0.44, 0.72), (0.46, 0.82)])
    cv.over(vgrad('#c8b8e8', '#8a7ab8', 0.6, 0.92), path * 0.8)                                                     # the winding open path
    # the small lantern, held up on its staff on the path
    thin(cv, line([(0.58, 0.88), (0.60, 0.46)], mw(0.016, 0.006)), '#5a3a22', sh=0.3)
    S(cv, line(bez((0.60, 0.46), (0.62, 0.40), (0.56, 0.38), 8), mw(0.012, 0.005)), '#3a2a1e', bv=0.003, sh=0.2)
    cv.glow(ell(0.54, 0.47, 0.06), '#ffd060', 0.10, 1.0)
    S(cv, poly([(0.50, 0.42), (0.58, 0.42), (0.59, 0.53), (0.49, 0.53)]), vgrad('#fff8c8', '#ffb030', 0.42, 0.53), bv=0.008, gl=0.8, sh=0.2, ol=0.3)
    S(cv, union(poly([(0.49, 0.42), (0.54, 0.37), (0.59, 0.42)]), rect(0.48, 0.53, 0.60, 0.55)), '#3a2a1e', bv=0.006, gl=0.5, sh=0.3)


# ===================================================================================== CURRENCY
@civic_on('#082a1e', '#2a7a58')
def hz_civic_inflation_targeting(cv):
    cx, cy, r = 0.42, 0.52, 0.30
    S(cv, ell(cx, cy, r), rgrad(cx - 0.1, cy - 0.1, 0.4, '#f4f6f8', '#8a929c'), bv=0.03, gl=0.8, sh=0.5)          # the coin-shaped gauge
    D(cv, lines([((cx + r * 0.92 * math.cos(math.radians(a)), cy + r * 0.92 * math.sin(math.radians(a))), (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))) for a in range(0, 360, 8)], mw(0.008, 0.003)), '#6a727c')   # milled edge
    S(cv, ell(cx, cy, r * 0.78), '#e8f0ea', bv=0.01, gl=0.3, sh=0, ol=0.3)
    D(cv, lines([((cx + r * 0.60 * math.cos(math.radians(a)), cy + r * 0.60 * math.sin(math.radians(a))), (cx + r * 0.72 * math.cos(math.radians(a)), cy + r * 0.72 * math.sin(math.radians(a)))) for a in range(150, 391, 20)], mw(0.010, 0.004)), '#1e5a40')
    cv.over('#1e7a50', arc(cx, cy, r * 0.66, r * 0.66, 150, 390, mw(0.014, 0.006)))
    S(cv, sub(pie(cx, cy, r * 0.76, 263, 277), ell(cx, cy, r * 0.48)), '#d82a2a', bv=0.004, gl=0.4, sh=0.1, ol=0.3)   # the red target mark
    S(cv, line([(cx, cy + 0.03), (cx, cy - r * 0.68)], mw(0.022, 0.009)), '#1a2a22', bv=0.004, gl=0.4, sh=0.3)    # needle held on it
    S(cv, ell(cx, cy, 0.035), '#1e5a40', bv=0.008, gl=0.6, sh=0.3)
    # the small bank column
    S(cv, rect(0.77, 0.30, 0.87, 0.78), vgrad('#f4f2ea', '#b8b4a8', 0.3, 0.78), bv=0.01, gl=0.3, sh=0.4)
    cv.over('#a8a498', lines([((x, 0.32), (x, 0.76)) for x in (0.795, 0.82, 0.845)], mw(0.006, 0.0025)) * 0.7)
    S(cv, union(rect(0.74, 0.26, 0.90, 0.30), rect(0.74, 0.78, 0.90, 0.82)), '#e8e4dc', bv=0.006, gl=0.4, sh=0.3)


# ===================================================================================== WORKFORCE
@civic_on('#123266', '#5a8ad0')
def hz_civic_four_day_week(cv):
    S(cv, rrect(0.10, 0.20, 0.90, 0.84, 0.03), vgrad('#ffffff', '#dce4ec', 0.2, 0.84), bv=0.02, gl=0.3, sh=0.5)   # the desk calendar
    S(cv, rect(0.10, 0.20, 0.90, 0.32), '#2a5aa8', bv=0.008, gl=0.4, sh=0.1)
    for x in np.linspace(0.20, 0.80, 5):
        S(cv, ring(x, 0.20, 0.02, 0.035, mw(0.012, 0.005)), '#3a3e46', bv=0.003, gl=0.6, sh=0.2)
    for i, x in enumerate(np.linspace(0.13, 0.73, 5)):
        cell = rect(x + 0.005, 0.36, x + 0.135, 0.80)
        if i < 4:
            S(cv, cell, vgrad('#6a9ae0', '#2a5aa8', 0.36, 0.8), bv=0.006, gl=0.3, sh=0.1, ol=0.3)
            D(cv, line([(x + 0.035, 0.58), (x + 0.06, 0.62), (x + 0.10, 0.52)], mw(0.016, 0.006)), '#ffffff')
        else:
            S(cv, cell, vgrad('#fff2a0', '#f0b830', 0.36, 0.8), bv=0.006, gl=0.5, sh=0.1, ol=0.3)                  # the fifth day
            cv.glow(ell(x + 0.07, 0.48, 0.04), '#ffffff', 0.04, 0.7)
            S(cv, star(x + 0.07, 0.48, 0.055, 10, 0.6), '#ffffff', bv=0.004, gl=0.5, sh=0, ol=0.2)
            S(cv, ell(x + 0.07, 0.48, 0.032), '#ffd040', bv=0.006, gl=0.7, sh=0, ol=0.3)
            S(cv, union(rect(x + 0.02, 0.68, x + 0.12, 0.70), rect(x + 0.02, 0.64, x + 0.12, 0.655), rect(x + 0.03, 0.70, x + 0.04, 0.75), rect(x + 0.10, 0.70, x + 0.11, 0.75)), '#7a4a22', bv=0.003, gl=0.3, sh=0.2, ol=0.4)   # park bench


# ===================================================================================== IMMIGRATION
@civic_on('#7a8088', '#eef0f4')
def hz_civic_free_movement_area(cv):
    S(cv, rect(0.06, 0.76, 0.94, 0.90), vgrad('#8a8e96', '#5a5e66', 0.76, 0.9), bv=0.004, sh=0.2)                 # the road
    cv.over('#f0d060', union(*[rect(x, 0.825, x + 0.06, 0.835) for x in np.arange(0.10, 0.92, 0.12)]))
    S(cv, rect(0.10, 0.44, 0.28, 0.76), vgrad('#3a6ab8', '#1e3a78', 0.44, 0.76), bv=0.012, gl=0.4, sh=0.45)         # the empty guard booth
    S(cv, rect(0.08, 0.40, 0.30, 0.45), '#d8b040', bv=0.006, gl=0.6, sh=0.3)
    D(cv, rect(0.13, 0.50, 0.25, 0.60), '#cfe4f4')
    S(cv, rect(0.33, 0.56, 0.37, 0.78), '#4a4e56', bv=0.006, gl=0.5, sh=0.4)                                         # the barrier post
    bar = line([(0.35, 0.58), (0.72, 0.14)], 0.035)
    S(cv, bar, '#f4f4f0', bv=0.006, gl=0.5, sh=0.4)
    cv.over('#d8282a', bar * union(*[rot(rect(0.0, y, 1.0, y + 0.04), -40, 0.5, 0.36) for y in np.arange(0.0, 0.9, 0.08)]))
    S(cv, ell(0.35, 0.58, 0.03), '#d8b040', bv=0.008, gl=0.7, sh=0.3)
    # the lorry passing freely, and a traveller
    S(cv, rect(0.46, 0.50, 0.80, 0.74), vgrad('#e8c868', '#b8902a', 0.5, 0.74), bv=0.01, gl=0.4, sh=0.4)           # the box
    S(cv, union(rect(0.80, 0.58, 0.92, 0.74), poly([(0.80, 0.58), (0.88, 0.58), (0.92, 0.64), (0.92, 0.74)])), '#2a5aa8', bv=0.01, gl=0.5, sh=0.4)
    D(cv, poly([(0.83, 0.60), (0.87, 0.60), (0.905, 0.65), (0.83, 0.65)]), '#cfe4f4')
    for x in (0.54, 0.70, 0.86):
        S(cv, ell(x, 0.76, 0.04), '#1e1e22', bv=0.008, gl=0.4, sh=0.3)
        D(cv, ell(x, 0.76, 0.015), '#a8acb4')
    person(cv, 0.24, 0.88, 0.28, d=1, pose='walk', coat='#3a6ab8', legs='#2a2e38', head='hair', headc='#3a2a1a', skin=SKINS[2])
    S(cv, rrect(0.28, 0.80, 0.34, 0.86, 0.008), '#d8a030', bv=0.006, gl=0.5, sh=0.3)


@civic_on('#0a3a38', '#3a8a84')
def hz_civic_regularization(cv):
    forearm(cv, 0.98, 0.10, 0.70, 0.34, '#1e2a4a', SKINS[1], w=0.13, cuff='#f0f0f0')                                # the official's hand
    forearm(cv, 0.02, 0.96, 0.30, 0.70, '#6a4a2a', SKINS[3], w=0.14)                                                # the worker's hand (overall sleeve)
    cv.over('#4a3018', lines([((0.06 + 0.04 * i, 0.98), (0.10 + 0.04 * i, 0.86)) for i in range(3)], mw(0.008, 0.003)) * 0.6)   # stitched seams
    cd = rot(rrect(0.20, 0.34, 0.80, 0.70, 0.03), 10, 0.5, 0.52)                                                    # the plain identity card
    S(cv, cd, vgrad('#ffffff', '#dce8e8', 0.34, 0.70), bv=0.02, gl=0.5, sh=0.5)
    D(cv, rot(rect(0.20, 0.34, 0.80, 0.41), 10, 0.5, 0.52), '#1a8a84')
    D(cv, rot(rrect(0.25, 0.44, 0.40, 0.64, 0.01), 10, 0.5, 0.52), '#c8d4d8')
    cv.over('#6a7a84', rot(union(ell(0.325, 0.51, 0.03, 0.035), ell(0.325, 0.61, 0.06, 0.04) * band(-9, 0.64)), 10, 0.5, 0.52))
    cv.over('#7a8a90', rot(lines([((0.45, y), (0.70 - 0.06 * (i % 2), y)) for i, y in enumerate((0.47, 0.52, 0.57))], mw(0.010, 0.004)), 10, 0.5, 0.52) * 0.8)
    S(cv, rot(ring(0.68, 0.62, 0.045, 0.045, mw(0.012, 0.005)), 10, 0.5, 0.52), '#1a8a84', bv=0.003, gl=0.3, sh=0, ol=0.2)   # the tax stamp
    D(cv, rot(star(0.68, 0.62, 0.025, 8, 0.5), 10, 0.5, 0.52), '#1a8a84')
    S(cv, ell(0.70, 0.36, 0.06, 0.05), SKINS[1], bv=0.015, gl=0.3, sh=0.3)                                          # fingers over the card edge
    S(cv, ell(0.30, 0.68, 0.065, 0.055), SKINS[3], bv=0.015, gl=0.3, sh=0.3)


# ===================================================================================== AGRICULTURE
@civic_on('#1e4a1e', '#8ac860')
def hz_civic_regenerative_agriculture(cv):
    cv.over(vgrad('#6a4a2a', '#3a2412', 0.62, 0.9), rect(0.06, 0.66, 0.94, 0.94))                                  # the field soil
    for x in np.linspace(0.14, 0.86, 9):                                                                            # cover crop
        S(cv, union(X.leaf(x - 0.02, 0.62, 0.05, 30), X.leaf(x + 0.02, 0.61, 0.05, -30)), '#5ab040', bv=0.006, gl=0.4, sh=0.2, ol=0.4)
    # the spade: handle from the upper right, blade under the lifted slice
    S(cv, line([(0.86, 0.10), (0.62, 0.50)], mw(0.034, 0.014)), '#a87a48', bv=0.008, gl=0.4, sh=0.45)
    S(cv, rot(rrect(0.80, 0.07, 0.94, 0.11, 0.02), 30, 0.87, 0.09), '#8a5a30', bv=0.008, gl=0.4, sh=0.3)
    blade = rot(poly([(0.28, 0.60), (0.66, 0.60), (0.64, 0.66), (0.30, 0.66)]), 8, 0.48, 0.62)
    S(cv, blade, vgrad('#e8ecf0', '#7a828c', 0.58, 0.66), bv=0.008, gl=0.8, sh=0.45)
    sl = rot(union(rrect(0.28, 0.36, 0.66, 0.61, 0.04)), 8, 0.48, 0.5)                                              # the slice of dark crumbly soil
    S(cv, sl, vgrad('#4a3018', '#1e120a', 0.36, 0.61), bv=0.03, gl=0.2, sh=0.4)
    rng = cv.rng
    cv.over('#6a4a2a', ells([(0.30 + 0.36 * rng.random(), 0.40 + 0.18 * rng.random(), 0.012, 0.010) for _ in range(30)]) * sl * 0.8)
    cv.over('#f0e6d0', lines([((x, 0.38), (x + 0.03 * (rng.random() - 0.5), 0.58)) for x in np.linspace(0.33, 0.62, 7)], mw(0.007, 0.003)) * sl * 0.75)   # roots
    S(cv, line(bez((0.36, 0.52), (0.46, 0.44), (0.56, 0.52), 12) + bez((0.56, 0.52), (0.62, 0.56), (0.60, 0.46), 8)[1:], mw(0.022, 0.009)), '#e88a8a', bv=0.006, gl=0.6, sh=0.3)   # the earthworm
    for x in np.linspace(0.32, 0.62, 5):                                                                            # green on top of the slice
        S(cv, union(X.leaf(x - 0.02, 0.33, 0.06, 35), X.leaf(x + 0.02, 0.32, 0.06, -35)), '#6ac84a', bv=0.006, gl=0.4, sh=0.2, ol=0.4)


@civic_on('#0e2a12', '#4a8a3a')
def hz_civic_land_sparing(cv):
    rng = cv.rng
    cv.over(vgrad('#1e4a22', '#0e2a12', 0.12, 0.54), rect(0.06, 0.06, 0.94, 0.54))                                 # the wild forest
    for j, y in enumerate((0.30, 0.40, 0.50)):
        for x in np.arange(0.10 + 0.04 * (j % 2), 0.95, 0.09):
            h = 0.12 + 0.05 * rng.random()
            S(cv, poly([(x - 0.05, y + 0.03), (x, y - h), (x + 0.05, y + 0.03)]), ('#1e5a2a', '#2a6a30', '#184a24')[j], bv=0.008, gl=0.2, sh=0.3, ol=0.4)
    deer(cv, 0.74, 0.55, 0.16, d=-1)
    fld = rect(0.06, 0.55, 0.94, 0.94)                                                                              # the compact crop field, sharp edge
    cv.over(vgrad('#9ae04a', '#4aa02a', 0.55, 0.94), fld)
    cv.over('#2a7a1e', lines([((0.5 + (x - 0.5) * 0.45, 0.56), (x, 0.94)) for x in np.linspace(-0.4, 1.4, 15)], mw(0.012, 0.005)) * fld * 0.6)
    S(cv, rect(0.06, 0.545, 0.94, 0.56), '#c8b060', bv=0.002, gl=0.3, sh=0.3, ol=0.3)


# ===================================================================================== GARBAGE
@civic_on('#242422', '#6a6a5e')
def hz_civic_hazardous_waste_manifests(cv):
    S(cv, union(rect(0.56, 0.36, 0.92, 0.70), rect(0.92, 0.46, 0.96, 0.70)), '#3a3e44', bv=0.008, gl=0.2, sh=0.2, ol=0.3)   # lorry silhouette behind
    for x in (0.66, 0.84):
        S(cv, ell(x, 0.71, 0.05), '#1a1a1c', bv=0.006, sh=0.2)
    dm = union(rect(0.22, 0.30, 0.62, 0.86), ell(0.42, 0.86, 0.20, 0.04), ell(0.42, 0.30, 0.20, 0.04))              # the sealed steel drum
    S(cv, dm, hgrad('#ffe060', '#b88a10', 0.22, 0.62), bv=0.02, gl=0.7, sh=0.5)
    S(cv, ell(0.42, 0.30, 0.20, 0.04), '#f0c838', bv=0.008, gl=0.6, sh=0)
    D(cv, ell(0.50, 0.30, 0.03, 0.012), '#5a4a10')
    for y in (0.44, 0.72):
        D(cv, arc(0.42, y, 0.20, 0.03, 0, 180, mw(0.016, 0.006)), '#b88a10')
    band_ = rect(0.22, 0.76, 0.62, 0.84)
    cv.over('#1a1a1a', band_ * union(*[rot(rect(0, y, 1, y + 0.025), 35, 0.42, 0.8) for y in np.arange(0.4, 1.2, 0.05)]))
    tri = regpoly(0.42, 0.59, 0.11, 3, -math.pi / 2)
    S(cv, tri, '#1a1a1a', bv=0.004, gl=0.3, sh=0.1, ol=0.3)
    D(cv, regpoly(0.42, 0.595, 0.075, 3, -math.pi / 2), '#ffe060')
    S(cv, union(ell(0.42, 0.62, 0.022, 0.026), poly([(0.40, 0.62), (0.42, 0.54), (0.44, 0.62)])), '#1a1a1a', bv=0.003, sh=0, ol=0.2)   # flame pictogram
    # the long tracking slip tied to the rim
    thin(cv, line([(0.60, 0.32), (0.66, 0.30)], mw(0.008, 0.003)), '#c8b890', sh=0.2)
    sl = poly([(0.64, 0.26), (0.84, 0.24), (0.86, 0.36)] + [(0.86 - 0.02 * math.sin(t * 6), 0.36 + 0.46 * t) for t in np.linspace(0, 1, 12)] + [(0.70, 0.84), (0.70, 0.28)])
    S(cv, sl, vgrad('#ffffff', '#e8e4d8', 0.24, 0.84), bv=0.01, gl=0.3, sh=0.5)
    cv.over('#4a4a4a', lines([((0.73, y), (0.82, y)) for y in np.arange(0.34, 0.66, 0.04)], mw(0.008, 0.003)) * sl * 0.7)
    cv.over('#1a1a1a', union(*[rect(x, 0.70, x + w, 0.78) for x, w in ((0.73, 0.008), (0.745, 0.004), (0.755, 0.01), (0.772, 0.004), (0.782, 0.008), (0.797, 0.004), (0.808, 0.01))]) * sl)


@civic_on('#141c20', '#3e4c54')
def hz_civic_zero_waste(cv):
    cx, cy, r = 0.5, 0.5, 0.31
    lp = sub(ring(cx, cy, r, r, 0.08), pie(cx, cy, r + 0.06, 290, 318))                                             # the closed loop arrow
    head = poly([(cx + (r + 0.08) * math.cos(math.radians(290)), cy + (r + 0.08) * math.sin(math.radians(290))),
                 (cx + (r - 0.08) * math.cos(math.radians(290)), cy + (r - 0.08) * math.sin(math.radians(290))),
                 (cx + r * math.cos(math.radians(322)), cy + r * math.sin(math.radians(322)))])
    m = union(lp, head)
    cv.glow(m, '#8af0a0', 0.03, 0.4)
    S(cv, m, agrad('#f4fff4', '#7ad08a', 35), bv=0.02, gl=0.7, sh=0.5)
    S(cv, X.leaf(0.5, 0.50, 0.30, -35), vgrad('#7ad85a', '#2a8a2a', 0.3, 0.7), bv=0.03, gl=0.6, sh=0.45)            # the single leaf
    cv.over('#1e6a1e', line([(0.40, 0.62), (0.60, 0.38)], mw(0.012, 0.005)) * 0.8)


# ===================================================================================== FOREIGN AFFAIRS
@civic_on('#0c2858', '#3a6ab8')
def hz_civic_regional_integration(cv):
    # the cluster of neighbouring countries (invented shapes) and the cargo crate at their meeting point
    for (x, y, rx, ry, c) in ((0.42, 0.42, 0.12, 0.10, '#6ab04a'), (0.60, 0.44, 0.11, 0.12, '#d8b060'), (0.44, 0.60, 0.11, 0.10, '#c88a4a'), (0.60, 0.60, 0.10, 0.09, '#8ac060')):
        S(cv, regpoly(x, y, rx, 7, x * 9), c, bv=0.012, gl=0.3, sh=0.3, ol=0.5)
    S(cv, rect(0.45, 0.45, 0.57, 0.56), vgrad('#b8783a', '#7a4a1e', 0.45, 0.56), bv=0.012, gl=0.4, sh=0.45)
    D(cv, union(rect(0.45, 0.495, 0.57, 0.51), rect(0.505, 0.45, 0.515, 0.56)), '#5a3412')
    # the ring of linked arms: six sleeves, hands clasped at each joint
    cols = ('#e8483a', '#f0b030', '#3a9a5a', '#8a5ab0', '#e8e8e8', '#2a8ad8')
    for i in range(6):
        S(cv, arc(0.5, 0.51, 0.33, 0.33, i * 60 + 8, i * 60 + 52, 0.075), cols[i], bv=0.015, gl=0.4, sh=0.4)
    for i in range(6):
        a = math.radians(i * 60)
        S(cv, ell(0.5 + 0.33 * math.cos(a), 0.51 + 0.33 * math.sin(a), 0.048), SKINS[i % 5], bv=0.015, gl=0.3, sh=0.3)
    cv.over(GOLD, ring(0.5, 0.51, 0.40, 0.40, mw(0.008, 0.003)) * 0.6)


@civic_on('#0e2a4a', '#4a8ab0')
def hz_civic_climate_diplomacy(cv):
    # art fix pass: no handshake - a large thermometer held at a low mark, crossed by an olive branch
    S(cv, union(rrect(0.33, 0.12, 0.49, 0.70, 0.08), ell(0.41, 0.76, 0.11)), vgrad('#ffffff', '#d4e0ea', 0.12, 0.86), bv=0.025, gl=0.8, sh=0.5)
    S(cv, union(rrect(0.385, 0.52, 0.435, 0.74, 0.025), ell(0.41, 0.76, 0.075)), vgrad('#7ac8ff', '#1a5ac8', 0.52, 0.84), bv=0.012, gl=0.7, sh=0, ol=0.3)
    D(cv, lines([((0.34, y), (0.37, y)) for y in np.arange(0.20, 0.66, 0.07)], mw(0.012, 0.005)), '#5a6a7a')
    S(cv, rect(0.29, 0.50, 0.53, 0.53), '#3ac060', bv=0.004, gl=0.5, sh=0.3)                                         # the agreed mark
    br = bez((0.30, 0.90), (0.62, 0.62), (0.86, 0.20), 16)                                                          # the olive branch
    S(cv, line(br, mw(0.022, 0.009)), '#6a5a2a', bv=0.004, gl=0.4, sh=0.4)
    for i, (x, y) in enumerate(br[3:-1:2]):
        k = 1 if i % 2 else -1
        S(cv, rot(ell(x + k * 0.05, y - 0.01, 0.065, 0.024), 40 + k * 35, x + k * 0.05, y - 0.01), '#7a9a3a', bv=0.012, gl=0.5, sh=0.35)
    for (x, y) in ((0.66, 0.60), (0.76, 0.42)):
        S(cv, ell(x, y, 0.03, 0.038), '#3a4a22', bv=0.01, gl=0.8, sh=0.3)


# ===================================================================================== JUSTICE
@civic_on('#06102a', '#24346a')
def hz_civic_universal_jurisdiction(cv):
    scales(cv, 0.5, 0.26, 0.56, col='#c8a050')                                                                    # the scales, faint behind
    cv.over('#06102a', ell(0.5, 0.26, 0.36, 0.20) * 0.5)
    g = globe(cv, 0.5, 0.98, 0.40, sea=('#4a8ad8', '#0e2a6a'), land='#3a7a4a')
    S(cv, union(ell(0.5, 0.60, 0.13, 0.03), rect(0.37, 0.54, 0.63, 0.60), ell(0.5, 0.54, 0.13, 0.03)), vgrad('#7a4a26', '#3a2210', 0.52, 0.62), bv=0.012, gl=0.5, sh=0.4)   # the sounding block
    D(cv, ell(0.5, 0.54, 0.13, 0.03), '#8a5a30')
    gavel(cv, 0.58, 0.36, 0.44, ang=20, wood='#5a3018')
    cv.over('#ffe8a0', union(arc(0.5, 0.52, 0.20, 0.07, 190, 240, mw(0.010, 0.004)), arc(0.5, 0.52, 0.20, 0.07, 300, 350, mw(0.010, 0.004))) * 0.8)   # the strike


@civic_on('#1a3a6a', '#7aaee0')
def hz_civic_parliamentary_ombudsman(cv):
    # art fix pass: one door in a sandstone surround, a brass letter slot, one letter in it - no hand
    st = '#e0c898'
    S(cv, union(rect(0.18, 0.28, 0.82, 0.90), poly([(0.14, 0.30), (0.5, 0.10), (0.86, 0.30)])), vgrad(lighten(st, 0.1), darken(st, 0.2), 0.1, 0.9), bv=0.015, gl=0.3, sh=0.45)
    D(cv, poly([(0.24, 0.27), (0.5, 0.15), (0.76, 0.27)]), '#c8a868')
    dr = rect(0.28, 0.34, 0.72, 0.90)                                                                               # the blue door
    S(cv, dr, vgrad('#3a6ab8', '#1a3a78', 0.34, 0.9), bv=0.015, gl=0.4, sh=0.2)
    for (x0, y0, x1, y1) in ((0.32, 0.38, 0.68, 0.52), (0.32, 0.70, 0.68, 0.86)):
        D(cv, sub(rect(x0, y0, x1, y1), rect(x0 + 0.025, y0 + 0.025, x1 - 0.025, y1 - 0.025)), '#5a8ad0')
    S(cv, ell(0.64, 0.64, 0.025), BRASS, bv=0.008, gl=0.8, sh=0.3)                                                 # the knob
    S(cv, rrect(0.34, 0.565, 0.66, 0.645, 0.012), vgrad('#f8dc7a', '#a8862a', 0.565, 0.645), bv=0.01, gl=0.9, sh=0.4)   # the letter slot
    D(cv, rect(0.37, 0.595, 0.63, 0.615), '#1a1410', depth=-1)
    lt = poly([(0.40, 0.61), (0.60, 0.61), (0.62, 0.42), (0.42, 0.40)])                                            # one letter, half posted
    S(cv, lt, vgrad('#ffffff', '#e8e2d0', 0.40, 0.61), bv=0.01, gl=0.3, sh=0.45)
    D(cv, lines([((0.42, 0.40), (0.52, 0.47)), ((0.62, 0.42), (0.52, 0.47))], mw(0.010, 0.004)), '#a89a80')
    S(cv, ell(0.52, 0.47, 0.025), '#c8282a', bv=0.006, gl=0.6, sh=0.2)


@civic_on('#200e30', '#5a2e7a')
def hz_civic_truth_commissions(cv):
    cv.add('#ffb060', blur(ell(0.5, 0.48, 0.34, 0.30), 0.08) * 0.35)                                               # candlelight
    wd = '#8a5a30'
    for d_, x in ((1, 0.20), (-1, 0.80)):                                                                           # two plain chairs facing
        back = rect(x - d_ * 0.02 - 0.02, 0.36, x - d_ * 0.02 + 0.02, 0.86)
        seat = rect(min(x, x + d_ * 0.16), 0.62, max(x, x + d_ * 0.16), 0.66)
        legs = union(rect(x + d_ * 0.14 - 0.015, 0.66, x + d_ * 0.14 + 0.015, 0.86), rect(x - 0.015, 0.66, x + 0.015, 0.86))
        S(cv, union(back, seat, legs), vgrad(lighten(wd, 0.15), darken(wd, 0.2), 0.36, 0.86), bv=0.008, gl=0.4, sh=0.4)
        D(cv, union(rect(x - d_ * 0.02 - 0.02, 0.42, x - d_ * 0.02 + 0.02, 0.44), rect(x - d_ * 0.02 - 0.02, 0.50, x - d_ * 0.02 + 0.02, 0.52)), darken(wd, 0.3))
    S(cv, union(rect(0.38, 0.56, 0.62, 0.60), rect(0.48, 0.60, 0.52, 0.86), rect(0.42, 0.84, 0.58, 0.87)), vgrad('#7a4a26', '#3a2412', 0.56, 0.87), bv=0.008, gl=0.4, sh=0.4)   # the small table
    book(cv, 0.44, 0.52, 0.20, cover='#4a2a5a', open_=True)
    S(cv, rect(0.565, 0.42, 0.595, 0.56), '#f4ecd8', bv=0.006, gl=0.4, sh=0.3)                                      # the lit candle
    cv.glow(ell(0.58, 0.38, 0.04), '#ffc060', 0.08, 1.0)
    flame(cv, 0.58, 0.36, 0.09, glow=False)


# ===================================================================================== PURPOSE
@civic_on('#2a6aa8', '#b0dcf6')
def hz_civic_sustainable_development(cv):
    S(cv, K.gear(0.5, 0.66, 0.27, 12, 0.42), vgrad('#c8ccd2', '#6a727c', 0.4, 0.92), bv=0.02, gl=0.6, sh=0.5)      # the grey cogwheel
    cv.over('#1e3a5a', ell(0.5, 0.66, 0.10) * 0.7)
    S(cv, union(poly([(0.47, 0.70), (0.53, 0.70), (0.52, 0.36), (0.48, 0.36)]), line([(0.5, 0.48), (0.40, 0.38)], mw(0.016, 0.006)), line([(0.5, 0.44), (0.60, 0.34)], mw(0.016, 0.006))), '#7a5030', bv=0.008, gl=0.4, sh=0.4)   # the young trunk
    S(cv, union(ell(0.5, 0.26, 0.16, 0.13), ell(0.37, 0.32, 0.10, 0.08), ell(0.63, 0.30, 0.10, 0.08)), vgrad('#8ad85a', '#2a8a2a', 0.13, 0.4), bv=0.03, gl=0.5, sh=0.45)
    cv.over('#a8f080', ells([(0.44, 0.22, 0.02, 0.015), (0.55, 0.20, 0.025, 0.015), (0.36, 0.30, 0.02, 0.012)]) * 0.6)


@civic_on('#0a0822', '#2a2870')
def hz_civic_moonshot_missions(cv):
    stars_(cv, 22, y1=0.9)
    mx, my, r = 0.66, 0.32, 0.22                                                                                     # the Moon and its target
    lit = sub(ell(mx, my, r), ell(mx + 0.14, my - 0.06, r * 0.86))
    S(cv, lit, rgrad(mx - 0.1, my - 0.05, 0.3, '#f4f4ec', '#9a9a90'), bv=0.02, gl=0.4, sh=0.3)
    tc = (mx - 0.12, my + 0.04)
    for rr, c in ((0.085, '#d82a2a'), (0.060, '#ffffff'), (0.036, '#d82a2a'), (0.014, '#ffffff')):
        cv.over(c, ell(*tc, rr) * lit)
    # the slim rocket from the lower left, aimed at the target
    R_ = (lambda m: rot(m, -45, 0.32, 0.66))
    cv.over('#ffffff', lines([((0.10 + 0.05 * i, 0.88 - 0.05 * i), (0.12 + 0.05 * i, 0.86 - 0.05 * i)) for i in range(3)], mw(0.008, 0.003)) * 0.5)
    S(cv, R_(poly([(0.30, 0.79), (0.34, 0.79), (0.36, 0.90), (0.32, 0.86), (0.28, 0.90)])), vgrad('#fff2a0', '#ff6a1a', 0.79, 0.9), bv=0.008, gl=0.5, sh=0, ol=0.2)
    S(cv, R_(union(rect(0.295, 0.50, 0.345, 0.79), ell(0.32, 0.50, 0.025, 0.09) * band(-9, 0.51))), vgrad('#ffffff', '#a8b0bc', 0.41, 0.79), bv=0.012, gl=0.8, sh=0.45)
    S(cv, R_(union(poly([(0.295, 0.70), (0.26, 0.80), (0.295, 0.79)]), poly([(0.345, 0.70), (0.38, 0.80), (0.345, 0.79)]))), '#c82a2a', bv=0.006, gl=0.4, sh=0.3)
    # small laboratory flasks along the trail
    for x, y, liq in ((0.16, 0.62, '#4fd0a0'), (0.26, 0.84, '#e8b040')):
        flask(cv, x, y, 0.12, liquid=liq)


@civic_on('#1e4a2e', '#a0d8a8')
def hz_civic_wellbeing_budget(cv):
    gd = '#d8b04a'
    S(cv, union(rect(0.48, 0.22, 0.52, 0.80), poly([(0.38, 0.86), (0.62, 0.86), (0.56, 0.80), (0.44, 0.80)])), vgrad('#f0d070', '#9a7a20', 0.2, 0.86), bv=0.01, gl=0.7, sh=0.45)   # the post
    ang = 14                                                                                                        # CCW on screen: the left (heavier) end goes down
    bm = rot(rect(0.16, 0.25, 0.84, 0.29), ang, 0.5, 0.27)
    S(cv, bm, gd, bv=0.01, gl=0.8, sh=0.4)
    S(cv, ell(0.5, 0.27, 0.035), gd, bv=0.01, gl=0.8, sh=0.3)
    lx, ly = 0.5 - 0.31 * math.cos(math.radians(ang)), 0.27 + 0.31 * math.sin(math.radians(ang))
    rx, ry = 0.5 + 0.31 * math.cos(math.radians(ang)), 0.27 - 0.31 * math.sin(math.radians(ang))
    for (x, y) in ((lx, ly), (rx, ry)):
        cv.over('#7a5a1e', lines([((x, y), (x - 0.09, y + 0.20)), ((x, y), (x + 0.09, y + 0.20))], mw(0.008, 0.003)))
        S(cv, ell(x, y + 0.21, 0.12, 0.035), vgrad('#f0d070', '#9a7a20', y + 0.18, y + 0.25), bv=0.01, gl=0.8, sh=0.4)
    hx, hy = lx, ly + 0.12                                                                                          # the red heart (heavier)
    hm = union(ell(hx - 0.045, hy, 0.055), ell(hx + 0.045, hy, 0.055), poly([(hx - 0.098, hy + 0.012), (hx + 0.098, hy + 0.012), (hx, hy + 0.10)]))
    S(cv, hm, rgrad(hx - 0.03, hy - 0.02, 0.12, '#ff6a6a', '#a8101a'), bv=0.025, gl=0.7, sh=0.4)
    coins(cv, rx, ry + 0.12, 0.12, n=2)                                                                              # the small stack of coins


if __name__ == '__main__':
    run('icons_r14_zx', ICONS, 'r14_zx', procs=4)
