"""Round 11 "Grandeur" - thread LA "the Fathom" (diving, cables, offshore, undersea and extraterrestrial seas):
10 buildings, 4 World Wonders, 1 capstone National Wonder (icon + splash), 1 unit.  Painter r11-art-b6, 2026-11-28.
Requests: staging/LA/art_LA.tsv (tech icons are another painter's), facts: staging/LA/notes_LA.md.

    python icons_r11_la.py [ids] [--procs 4]                        -> art/out/r11_la/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_la.py; Remove-Item Env:PAINT_MODE
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def xl(pad=0.04):
    return pad if ICON else XMIN - 0.05


def xr(pad=0.04):
    return 1 - pad if ICON else XMAX + 0.05


def pts_(pts, cx, cy, s, d=1, ang=0.0):
    """unit-box points (x forward) mirrored by d, scaled, rotated (deg CCW)"""
    return tp([(x * d, y) for x, y in pts], cx, cy, s, ang * d)


def dolphin(cv, cx, cy, s, d=1, ang=0.0, col='#8a98a6'):
    body = [(0.52, 0.02), (0.44, 0.0), (0.40, -0.05), (0.32, -0.085), (0.10, -0.10), (-0.15, -0.08), (-0.36, -0.03), (-0.46, 0.0),
            (-0.36, 0.025), (-0.10, 0.075), (0.18, 0.075), (0.36, 0.035)]
    fin_ = [(0.02, -0.09), (-0.10, -0.21), (-0.14, -0.075)]
    fluke = [(-0.42, 0.0), (-0.56, -0.10), (-0.50, 0.0), (-0.56, 0.10)]
    pec = [(0.16, 0.06), (0.04, 0.17), (0.07, 0.05)]
    S(cv, union(poly(pts_(fin_, cx, cy, s, d, ang)), poly(pts_(fluke, cx, cy, s, d, ang))), darken(col, 0.15), bv=0.006, gl=0.3, sh=0.2)
    bm = poly(pts_(body, cx, cy, s, d, ang))
    S(cv, bm, vgrad(lighten(col, 0.15), darken(col, 0.25), cy - s * 0.1, cy + s * 0.08), bv=s * 0.05, gl=0.6, sh=0.25)
    D(cv, poly(pts_([(0.40, 0.01), (0.10, 0.07), (-0.20, 0.06), (0.10, 0.03)], cx, cy, s, d, ang)) * bm, '#e4ecf0', ol=0)
    S(cv, poly(pts_(pec, cx, cy, s, d, ang)), darken(col, 0.2), bv=0.004, gl=0.3, sh=0.1)
    D(cv, ell(*pts_([(0.33, -0.03)], cx, cy, s, d, ang)[0], s * 0.012), '#101418')


def diving_helmet(cv, cx, cy, s, brass='#d4a444', glass='#1a2a30'):
    """a standard-dress copper and brass helmet: bonnet, corselet, round face port with bars, side ports"""
    S(cv, union(ell(cx, cy + s * 0.40, s * 0.56, s * 0.20), rect(cx - s * 0.56, cy + s * 0.40, cx + s * 0.56, cy + s * 0.50)),
      vgrad(lighten(brass, 0.15), darken(brass, 0.35), cy + s * 0.2, cy + s * 0.5), bv=s * 0.06, gl=0.6, sh=0.4)
    D(cv, ells([(cx + k * s * 0.09, cy + s * 0.46, s * 0.022, s * 0.022) for k in range(-5, 6)]), lighten(brass, 0.35))
    S(cv, ell(cx, cy, s * 0.36, s * 0.40), rgrad(cx - s * 0.12, cy - s * 0.15, s * 0.55, '#f0c870', '#8a5a1e'), bv=s * 0.12, gl=0.8, sh=0.35)
    for k in (-1, 1):
        S(cv, ell(cx + k * s * 0.31, cy - s * 0.02, s * 0.085, s * 0.11), lighten(brass, 0.1), bv=s * 0.03, gl=0.7, sh=0.15)
        D(cv, ell(cx + k * s * 0.31, cy - s * 0.02, s * 0.05, s * 0.07), glass, gl=0.9)
    S(cv, ell(cx, cy + s * 0.03, s * 0.19), lighten(brass, 0.2), bv=s * 0.04, gl=0.8, sh=0.15)
    D(cv, ell(cx, cy + s * 0.03, s * 0.14), glass, gl=0.9)
    cv.over(darken(brass, 0.2), lines([((cx + k * s * 0.05, cy - s * 0.10), (cx + k * s * 0.05, cy + s * 0.16)) for k in (-1, 0, 1)], mw(0.008, 0.003)) * ell(cx, cy + s * 0.03, s * 0.14))
    cv.add('#ffffff', ell(cx - s * 0.05, cy - s * 0.03, s * 0.04, s * 0.025) * 0.5)
    S(cv, ell(cx, cy - s * 0.37, s * 0.07, s * 0.04), lighten(brass, 0.2), bv=0.006, gl=0.7, sh=0.1)


def concrete_sack(cv, cx, base, s, col='#a8a49a'):
    m = union(rrect(cx - s * 0.32, base - s * 0.62, cx + s * 0.32, base, s * 0.14),
              poly([(cx - s * 0.12, base - s * 0.60), (cx + s * 0.12, base - s * 0.60), (cx + s * 0.20, base - s * 0.86), (cx - s * 0.20, base - s * 0.86)]))
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), base - s * 0.86, base), bv=s * 0.12, gl=0.15, sh=0.4)
    D(cv, rect(cx - s * 0.15, base - s * 0.68, cx + s * 0.15, base - s * 0.62), '#6a5a3a')
    cv.over(darken(col, 0.3), lines([((cx - s * 0.2, base - s * 0.3), (cx + s * 0.1, base - s * 0.42)), ((cx - s * 0.05, base - s * 0.15), (cx + s * 0.22, base - s * 0.25))], mw(0.006, 0.0025)) * m * 0.5)


def diver_suit(cv, cx, base, s, d=1, pose='carry', suit='#16181c', lamp=True, fins=True, mask='#7ac8e0'):
    """an aquanaut in a black wetsuit, full-face mask, fins and a lamp"""
    P = person(cv, cx, base, s, d=d, pose=pose, coat=suit, legs=suit, head='hood', headc=suit)
    hx, hy = P['h']
    D(cv, ell(hx + d * s * 0.04, hy, s * 0.05, s * 0.055), mask, gl=0.9)
    S(cv, rrect(P['n'][0] - d * s * 0.16, P['n'][1] + s * 0.02, P['n'][0] - d * s * 0.06, P['p'][1] - s * 0.02, s * 0.03) if d > 0 else
      rrect(P['n'][0] + s * 0.06, P['n'][1] + s * 0.02, P['n'][0] + s * 0.16, P['p'][1] - s * 0.02, s * 0.03), '#e8c040', bv=0.006, gl=0.5, sh=0.1)
    if fins:
        for k in ('l1', 'l2'):
            fx, fy = P[k][-1]
            S(cv, poly([(fx - d * s * 0.03, fy - s * 0.02), (fx + d * s * 0.16, fy + s * 0.01), (fx + d * s * 0.15, fy + s * 0.04), (fx - d * s * 0.02, fy + s * 0.02)]), '#e8c040', bv=0.004, sh=0.1)
    if lamp:
        lx, ly = P['a1'][1]
        glowdot(cv, lx + d * s * 0.03, ly, s * 0.03, '#fff2b0', 0.9)
    return P


def buoy(cv, x, y, s, col='#f2c230'):
    S(cv, union(ell(x, y, s * 0.5, s * 0.36), rect(x - s * 0.06, y - s * 0.7, x + s * 0.06, y)), vgrad(lighten(col, 0.25), darken(col, 0.3), y - s * 0.4, y + s * 0.36), bv=s * 0.12, gl=0.6, sh=0.3)
    D(cv, rect(x - s * 0.5, y - s * 0.02, x + s * 0.5, y + s * 0.06) * ell(x, y, s * 0.5, s * 0.36), '#f4f4f0')


def corals(cv, x0, x1, base, rng, n=8, cols=('#e86a7a', '#f0a050', '#d84a8a', '#f4c060', '#a868c8')):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rng.random() * 0.8) / n
        h = 0.05 + 0.08 * rng.random()
        c = cols[i % len(cols)]
        if i % 3 == 0:          # branching
            segs = [((x, base), (x, base - h)), ((x, base - h * 0.5), (x - h * 0.4, base - h * 0.9)), ((x, base - h * 0.4), (x + h * 0.45, base - h * 0.85))]
            S(cv, lines(segs, mw(0.016, 0.006)), c, bv=0.005, gl=0.3, sh=0.2)
        elif i % 3 == 1:        # brain / boulder coral
            S(cv, ell(x, base - h * 0.3, h * 0.6, h * 0.4) * band(-9, base), c, bv=0.012, gl=0.3, sh=0.25)
        else:                   # tube sponges
            for k in (-1, 0, 1):
                S(cv, rrect(x + k * h * 0.22 - h * 0.08, base - h * (0.8 + 0.25 * (k == 0)), x + k * h * 0.22 + h * 0.08, base, h * 0.06), c, bv=0.005, gl=0.3, sh=0.2)


def small_fish(cv, rng, x0, x1, y0, y1, n, col='#f4d040', d=1):
    for _ in range(n):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        s = 0.025 + 0.015 * rng.random()
        m = union(ell(x, y, s, s * 0.45), poly([(x - d * s * 0.8, y), (x - d * s * 1.5, y - s * 0.5), (x - d * s * 1.5, y + s * 0.5)]))
        S(cv, m, col, bv=0.004, gl=0.4, sh=0.1, ol=0.4)


def submarine_titan(cv, cx, cy, s, d=1, col='#d8d4c8', trim='#e07a2a', fin_h=0.45):
    """the slender NASA-concept Titan submarine: torpedo hull, tall mast with an antenna dish, stern propeller"""
    L = s
    hullm = union(ell(cx, cy, L * 0.5, L * 0.07), rect(cx - L * 0.3, cy - L * 0.07, cx + L * 0.3, cy + L * 0.07))
    hullm = union(ell(cx + d * L * 0.30, cy, L * 0.20, L * 0.07), rect(cx - L * 0.32, cy - L * 0.07, cx + L * 0.32, cy + L * 0.07), ell(cx - d * L * 0.32, cy, L * 0.18, L * 0.06))
    fx = cx + d * L * 0.12
    mast = poly([(fx - L * 0.05, cy - L * 0.05), (fx + L * 0.05, cy - L * 0.05), (fx + L * 0.03, cy - L * fin_h), (fx - L * 0.02, cy - L * fin_h)])
    S(cv, mast, col, bv=0.008, gl=0.5, sh=0.3)
    S(cv, rot(ell(fx, cy - L * fin_h - L * 0.03, L * 0.07, L * 0.025), -15 * d, fx, cy - L * fin_h - L * 0.03), '#f2f2f0', bv=0.006, gl=0.7, sh=0.2)
    S(cv, hullm, vgrad(lighten(col, 0.2), darken(col, 0.35), cy - L * 0.07, cy + L * 0.07), bv=L * 0.04, gl=0.6, sh=0.35)
    D(cv, rect(cx - L * 0.5, cy + L * 0.01, cx + L * 0.5, cy + L * 0.03) * hullm, trim)
    sx = cx - d * L * 0.50
    S(cv, union(poly([(sx, cy), (sx - d * L * 0.06, cy - L * 0.10), (sx - d * L * 0.03, cy)]), poly([(sx, cy), (sx - d * L * 0.06, cy + L * 0.10), (sx - d * L * 0.03, cy)])), darken(col, 0.2), bv=0.004, sh=0.2)
    glowdot(cv, cx + d * L * 0.46, cy - L * 0.01, L * 0.012, '#fff6c8', 0.9)


# ===================================================================================== Medieval / Industrial
@building('medieval', 'sea', tod='day', horizon=0.60)
def hz_salvage_wharf(cv):
    oak = '#7a5434'
    for x in (0.06, 0.17, 0.28, 0.39):                                              # piles and deck of the wharf
        S(cv, rect(x - 0.02, 0.60, x + 0.02, 1.02), darken(oak, 0.25), bv=0.006, sh=0.3)
    S(cv, rect(-0.02, 0.56, 0.46, 0.62), oak, bv=0.008, gl=0.3, sh=0.4)
    cv.over(darken(oak, 0.35), lines([((x, 0.56), (x, 0.62)) for x in np.arange(0.02, 0.46, 0.05)], mw(0.005, 0.002)) * 0.6)
    S(cv, poly([(0.54, 0.80), (0.99, 0.79), (0.96, 0.92), (0.58, 0.92)]), '#5a4030', bv=0.01, gl=0.3, sh=0.3)    # the barge
    D(cv, rect(0.60, 0.80, 0.96, 0.83), '#3a2a1e')
    S(cv, rect(0.24, 0.12, 0.29, 0.57), oak, bv=0.008, gl=0.3, sh=0.35)               # the timber crane: post, jib, brace
    S(cv, line([(0.22, 0.30), (0.74, 0.12)], mw(0.034, 0.014)), oak, bv=0.008, gl=0.3, sh=0.35)
    S(cv, line([(0.27, 0.44), (0.50, 0.22)], mw(0.022, 0.009)), darken(oak, 0.1), bv=0.006, sh=0.3)
    wheel(cv, 0.17, 0.48, 0.07, col=darken(oak, 0.1), spokes=6)
    thin(cv, line([(0.72, 0.13), (0.66, 0.40)], mw(0.008, 0.003)), '#c8b48a')
    thin(cv, lines([((0.66, 0.40), (0.56, 0.47)), ((0.66, 0.40), (0.76, 0.46))], mw(0.007, 0.003)), '#c8b48a')
    cannon(cv, 0.66, 0.50, 0.40, d=1, metal='#6f8a5c', kind='barrel', ang=-6)        # bronze gone green under the sea
    for i, (x, y) in enumerate(((0.58, 0.58), (0.66, 0.62), (0.74, 0.57), (0.62, 0.68), (0.71, 0.70))):
        S(cv, union(ell(x, y, 0.011, 0.014), poly([(x - 0.008, y - 0.004), (x, y - 0.028), (x + 0.008, y - 0.004)])), '#cfeaf6', bv=0.004, gl=0.8, sh=0, ol=0.3)
    for r in (0.05, 0.09):
        cv.add('#e8f6ff', ring(0.66, 0.76, r, r * 0.25, mw(0.008, 0.003)) * 0.6)


@building('industrial', 'workshop')
def hz_recompression_chamber(cv):
    steel = '#9aa4ae'
    for x in (0.26, 0.62):                                                           # saddle supports
        S(cv, poly([(x - 0.08, 0.86), (x + 0.08, 0.86), (x + 0.05, 0.70), (x - 0.05, 0.70)]), '#4a4e56', bv=0.006, sh=0.4)
    body = union(rect(0.14, 0.40, 0.76, 0.74), ell(0.14, 0.57, 0.07, 0.17))
    S(cv, body, vgrad(lighten(steel, 0.3), darken(steel, 0.4), 0.40, 0.74), bv=0.05, gl=0.7, sh=0.45)
    D(cv, union(*[rect(x - 0.008, 0.40, x + 0.008, 0.74) for x in (0.30, 0.50)]), darken(steel, 0.15))
    S(cv, ell(0.38, 0.55, 0.065), BRASS, bv=0.01, gl=0.8, sh=0.2)                     # porthole
    D(cv, ell(0.38, 0.55, 0.045), '#1a2a3a', gl=0.9)
    cv.add('#ffe8a0', ell(0.38, 0.55, 0.03) * 0.25)
    S(cv, ell(0.80, 0.57, 0.075, 0.19), vgrad(lighten(steel, 0.2), darken(steel, 0.35), 0.38, 0.76), bv=0.03, gl=0.6, sh=0.4)   # the heavy end door
    D(cv, ells([(0.80 + 0.055 * math.cos(math.radians(a)), 0.57 + 0.15 * math.sin(math.radians(a)), 0.009, 0.009) for a in range(0, 360, 40)]), '#5a6068')
    S(cv, rect(0.74, 0.44, 0.80, 0.48), '#3a3e46', bv=0.004, sh=0.2)
    S(cv, rect(0.74, 0.66, 0.80, 0.70), '#3a3e46', bv=0.004, sh=0.2)
    S(cv, line([(0.84, 0.57), (0.92, 0.57)], mw(0.022, 0.009)), BRASS, bv=0.006, gl=0.7, sh=0.2)           # door wheel handle
    thin(cv, lines([((0.36, 0.40), (0.36, 0.24)), ((0.56, 0.40), (0.56, 0.24))], mw(0.012, 0.005)), BRASS, sh=0.2)
    S(cv, rect(0.26, 0.10, 0.66, 0.26), '#5a3a22', bv=0.008, sh=0.35)                # gauge board
    for x in (0.36, 0.56):
        S(cv, ell(x, 0.18, 0.06), '#f4f0e4', bv=0.008, gl=0.6, sh=0.2)
        S(cv, ring(x, 0.18, 0.06, 0.06, mw(0.014, 0.006)), BRASS, bv=0.004, gl=0.8, sh=0)
        cv.over('#2a2a2a', line([(x, 0.18), (x + 0.03, 0.15 if x < 0.5 else 0.20)], mw(0.01, 0.004)))


@wonder('industrial', 'town', tod='day', clouds=0.8, people='none', ground='#7a6a52')
def hz_winchester_cathedral(cv):
    stone, dark = '#b4ae9e', '#5a564e'
    gy = 0.60                                                                         # the ground at the wall foot
    if not ICON:
        cv.over('#7a6a52', band(gy, 1.02))
    S(cv, poly([(0.12, gy), (0.12, 0.22), (0.5, 0.04), (0.88, 0.22), (0.88, gy)]), vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.04, gy), bv=0.01, gl=0.2, sh=0.4)
    cv.over(darken(stone, 0.25), lines([((0.12, y), (0.88, y)) for y in np.arange(0.26, gy, 0.045)], mw(0.005, 0.002)) * poly([(0.12, gy), (0.12, 0.22), (0.5, 0.04), (0.88, 0.22), (0.88, gy)]) * 0.35)
    win = union(rect(0.36, 0.26, 0.64, 0.52), ell(0.5, 0.26, 0.14, 0.13) * band(-9, 0.27) * poly([(0.36, 0.27), (0.5, 0.10), (0.64, 0.27)]))
    win = union(rect(0.36, 0.27, 0.64, 0.52), poly([(0.36, 0.275), (0.40, 0.18), (0.45, 0.13), (0.5, 0.11), (0.55, 0.13), (0.60, 0.18), (0.64, 0.275)]))
    D(cv, win, '#3a4048', depth=-1)
    cv.over(stone, lines([((x, 0.18), (x, 0.52)) for x in (0.43, 0.50, 0.57)] + [((0.36, 0.38), (0.64, 0.38))], mw(0.012, 0.005)) * win)
    for x in (0.12, 0.30, 0.70, 0.88) if ICON else (0.12, 0.30, 0.70, 0.88, -0.08, 1.08):   # buttresses with pinnacles
        S(cv, poly([(x - 0.04, gy), (x - 0.04, 0.34), (x - 0.025, 0.24), (x + 0.025, 0.24), (x + 0.04, 0.34), (x + 0.04, gy)]), lighten(stone, 0.05), bv=0.008, sh=0.35)
        S(cv, poly([(x - 0.02, 0.24), (x, 0.13), (x + 0.02, 0.24)]), lighten(stone, 0.05), bv=0.004, sh=0.2)
    if not ICON:
        S(cv, rect(-0.12, 0.26, 0.11, gy), darken(stone, 0.05), bv=0.008, sh=0.3)             # the choir aisles running on
        S(cv, rect(0.89, 0.26, 1.12, gy), darken(stone, 0.05), bv=0.008, sh=0.3)
        for x in (-0.02, 1.0):
            D(cv, union(rect(x - 0.03, 0.34, x + 0.03, 0.50), ell(x, 0.34, 0.03)), '#3a4048', depth=-1)
    shore = '#6a4a2a'                                                                 # raking timber shores against the wall
    for (x0, x1, y1) in ((0.02, 0.18, 0.36), (0.06, 0.26, 0.46), (0.98, 0.82, 0.36), (0.94, 0.74, 0.46)) + (() if ICON else ((-0.2, -0.04, 0.40), (1.2, 1.04, 0.40))):
        S(cv, line([(x0, gy + 0.02), (x1, y1)], mw(0.024, 0.01)), shore, bv=0.006, gl=0.3, sh=0.35)
    pit = rect(xl(0.0) if not ICON else 0.0, 0.66, xr(0.0) if not ICON else 1.0, 1.02)
    pit = rect(0.04 if ICON else 0.02, 0.66, 0.96 if ICON else 0.98, 1.02)
    S(cv, rect(0.02 if ICON else 0.0, 0.62, 0.98 if ICON else 1.0, 0.67), shore, bv=0.006, gl=0.3, sh=0.3)
    cv.over(vgrad('#1e2628', '#06090a', 0.66, 1.0), pit)
    cv.over(darken(shore, 0.3), lines([((0.04, y), (0.96, y)) for y in (0.70, 0.76)], mw(0.006, 0.0025)) * pit * 0.0)
    for x in (0.06, 0.94):
        S(cv, rect(x - 0.02, 0.62, x + 0.02, 1.02), shore, bv=0.006, sh=0.3)
    cv.add('#c8d8d8', ring(0.42, 0.90, 0.20, 0.035, mw(0.008, 0.003)) * 0.35)
    diving_helmet(cv, 0.42, 0.80, 0.24)                                              # the diver rising with a bag of concrete
    thin(cv, line(bez((0.50, 0.73), (0.66, 0.56), (0.80, 0.70), 16), mw(0.016, 0.006)), '#3a3430', sh=0.3)
    concrete_sack(cv, 0.80, 0.665, 0.16)
    if not ICON:                                                                       # the pump men on the edge, timber stacks
        S(cv, rect(1.06, 0.78, 1.18, 0.88), '#6a4a2a', bv=0.008, sh=0.4)
        wheel(cv, 1.06, 0.80, 0.05, col='#3a3a40', spokes=6)
        wheel(cv, 1.18, 0.80, 0.05, col='#3a3a40', spokes=6)
        S(cv, line([(1.02, 0.74), (1.22, 0.74)], mw(0.008, 0.008)), IRON, bv=0.003, sh=0.2)
        for x, d in ((1.0, 1), (1.24, -1)):
            person(cv, x, 0.94, 0.22, d=d, pose='carry', coat='#4a4038', legs='#2a2a2a', head='cap', headc='#3a3a3a')
        for y in (0.90, 0.86, 0.82):
            S(cv, rect(-0.22, y, -0.04, y + 0.035), '#8a6a42', bv=0.006, sh=0.3)
        person(cv, -0.10, 0.80, 0.20, d=1, pose='stand', coat='#2a2a30', legs='#2a2a30', head='bowler', headc='#1a1a1a')


@building('industrial', 'sea', tod='day', horizon=0.56, clouds=0.5)
def hz_cable_station(cv):
    sand = '#d8c8a0'
    cv.over(vgrad(lighten(sand, 0.08), darken(sand, 0.12), 0.55, 1.0), poly([(-0.02, 0.55), (0.55, 0.58), (1.02, 0.86), (1.02, 1.02), (-0.02, 1.02)]))
    cv.add('#ffffff', line([(0.55, 0.585), (1.02, 0.865)], mw(0.012, 0.005)) * 0.6)
    for x, top in ((0.10, 0.22), (0.80, 0.30)):                                       # telegraph poles and wires
        S(cv, rect(x - 0.012, top, x + 0.012, 0.60 if x < 0.5 else 0.66), '#5a4030', bv=0.004, sh=0.25)
        S(cv, rect(x - 0.05, top + 0.02, x + 0.05, top + 0.035), '#5a4030', bv=0.003, sh=0.2)
    thin(cv, lines([((0.06, 0.24), (0.36, 0.42)), ((0.14, 0.24), (0.40, 0.42)), ((0.76, 0.32), (0.56, 0.43)), ((0.84, 0.32), (1.02, 0.30))], mw(0.005, 0.002)), '#2a2a2a', sh=0)
    house(cv, 0.42, 0.70, 0.40, 0.22, wall='#9c9a92', roof='gable', roofc='#4a4c54', rh=0.10, courses='stone', windows='slits', doorc='#2a2a2a')
    chimney(cv, 0.30, 0.43, 0.08, 0.035, col='#8a8880', smoke=False)
    S(cv, line(bez((1.04, 0.97), (0.70, 0.98), (0.48, 0.86), 24) + [(0.43, 0.70)], mw(0.05, 0.02)), '#202022', bv=0.016, gl=0.5, sh=0.4)
    cv.add('#ffffff', ell(0.95, 0.98, 0.07, 0.015) * 0.5)


@wonder('industrial', 'sea', national=True, tod='day', horizon=0.30, water='#2ab0b8', people='none')
def hz_capstone_fathom(cv):
    sand, gran = '#f2ead6', '#7a7670'
    vm = poly(KS.crest([(xl(0.0), 0.30), (0.06, 0.235), (0.22, 0.215), (0.38, 0.255), (0.50, 0.275), (0.64, 0.240), (0.80, 0.205), (0.95, 0.225), (xr(0.0), 0.29)], 4, rough=0.07) + [(xr(0.0), 0.50), (xl(0.0), 0.50)])
    cv.over(vgrad('#8cb262', '#527c3c', 0.18, 0.46), vm)
    KS.rock_face(cv, vm, 3, a=0.55, ribs=0.8)
    cv.over('#e0b83a', vm * np.clip(KS.samp(KS.tile(1.1, 66), XN * 2.2, YN * 3.4) * 0.8 - 0.75, 0, 0.55))      # gorse in flower
    if not ICON:
        cv.over('#4a5a3a', lines([[(x, 0.300 + 0.05 * k + 0.018 * math.sin(7 * x + k)) for x in np.linspace(0.18, 0.84, 24)] for k in range(3)] + [((0.36, 0.265), (0.40, 0.40)), ((0.62, 0.25), (0.585, 0.40))], 0.0032) * vm * 0.6)       # hedgebanks
    cv.over(vgrad('#3ac8c8', '#1a7a9a', 0.62, 1.0), band(0.62, 1.02))                   # turquoise cove water
    S(cv, poly([(0.20, 0.66), (0.30, 0.44), (0.70, 0.44), (0.82, 0.66)]), vgrad(lighten(sand, 0.05), darken(sand, 0.12), 0.44, 0.66), bv=0.01, gl=0.2, sh=0.15, ol=0.25)
    n_ = noise(cv.rng, 40, 2)
    cv.over('#c8b890', poly([(0.20, 0.66), (0.225, 0.628), (0.50, 0.642), (0.795, 0.628), (0.82, 0.66)]) * 0.55)                 # wet sand
    for (yw, dy, a_) in ((0.662, 0.020, 0.95), (0.700, 0.026, 0.75), (0.760, 0.034, 0.55)):                                      # breakers running up the beach
        wv = line(bez((0.10, yw), (0.5, yw + dy), (0.90, yw), 30), mw(0.016, 0.0095))
        cv.over('#ffffff', blur(wv, 0.0025) * np.clip(0.35 + 1.1 * n_, 0, 1) * a_)
        cv.over('#0e6a86', blur(shift(wv, 0.0, 0.010), 0.004) * 0.22)
    for k in (1, -1):                                                                  # granite cliffs either side (k = inward)
        x0 = 0.0 if k > 0 else 1.0
        e = 0.06 if ICON else 0.42
        pts = [(x0 - k * e, 0.150 if k > 0 else 0.125), (x0 - k * 0.03, 0.165), (x0 + k * 0.08, 0.185), (x0 + k * 0.155, 0.255), (x0 + k * 0.205, 0.370), (x0 + k * 0.255, 0.500), (x0 + k * 0.285, 0.640), (x0 + k * 0.215, 0.742), (x0 + k * 0.05, 0.795), (x0 - k * e, 0.835)]
        m = poly(KS.crest(pts, 12 + k, rough=0.15))
        cv.mul(blur(shift(m, 0.0, 0.020), 0.016), 0.34)                                       # its shadow on the sand and the water
        KS.rock_wall(cv, m, '#aaa092', 12 + k, size=mw(0.13, 0.092), tall=1.05, turf='#7fa85a')
        KS.rock_face(cv, m, 12 + k, a=0.85, ribs=0.9)
        on = m > 0.5                                                                          # turf on the cliff top, hanging over the edge
        tp_ = np.where(on.any(0), on.argmax(0) / float(U), 9.0).astype(np.float32)[None, :]
        tf = m * KS.step(0.052, 0.030, YN - tp_ + 0.030 * (noise(cv.rng, 26, 2) - 0.5)) * KS.step(0.36, 0.28, np.broadcast_to(tp_, YN.shape))
        cv.over(np.clip(C('#7dae4c') * (0.80 + 0.45 * noise(cv.rng, 60, 2))[..., None], 0, 1), tf)
        cv.over('#ffffff', blur(np.clip(shift(m, 0.0, 0.010) - m, 0, 1), 0.003) * band(0.62, 1.0) * np.clip(0.4 + n_, 0, 1))      # surf at its foot
    house(cv, 0.50, 0.50, 0.26, 0.10, wall='#a8a49a', roof='hip', roofc='#4a4c54', rh=0.05, courses='stone', windows='slits', doorc='#2a2a2a')
    for i, xe in enumerate((0.30, 0.42, 0.56, 0.70)):                                  # the cables into the sea
        S(cv, line([(0.47 + i * 0.02, 0.50), (xe, 0.66)], mw(0.022, 0.009)), '#1a1a1c', bv=0.006, gl=0.4, sh=0.25)
        cv.over('#0a2a3a', line([(xe, 0.66), (xe + (xe - 0.5) * 0.9, 1.02)], mw(0.022, 0.009)) * 0.5)
    if not ICON:
        ship(cv, 1.045, 0.945, 0.34, kind='cable', d=-1, hull='#1e1e24', upper='#f2efe8')            # she lies off the cove and pays out the shore end
        cv.over('#ffffff', blur(ell(1.045, 0.950, 0.185, 0.008), 0.003) * np.clip(0.3 + n_, 0, 1) * 0.8)
        cv.over('#141418', line(bez((0.885, 0.925), (0.84, 0.985), (0.775, 1.04), 12), 0.006) * 0.9)
        person(cv, 0.36, 0.60, 0.07, d=1, coat='#2a2a30', legs='#2a2a30', head='bowler')
        person(cv, 0.62, 0.56, 0.065, d=-1, coat='#e8e0cc', legs='#2a2a30', head='hair')


# ===================================================================================== Atomic
@building('atomic', 'sea', tod='day', horizon=0.56)
def hz_saturation_complex(cv):
    S(cv, rect(xl(0.0) - 0.1, 0.76, 1.1, 1.02), vgrad('#6a7a8a', '#3a4450', 0.76, 1.0), bv=0.01, sh=0.3)    # ship deck and rail
    thin(cv, lines([((-0.02, 0.66), (1.02, 0.66))] + [((x, 0.66), (x, 0.76)) for x in np.arange(0.02, 1.0, 0.12)], mw(0.01, 0.004)), '#d8dce2', sh=0.2)
    S(cv, line([(0.88, 0.76), (0.76, 0.12)], mw(0.03, 0.012)), '#3a5a8a', bv=0.008, gl=0.4, sh=0.35)   # the A-frame
    S(cv, line([(0.98, 0.76), (0.76, 0.12)], mw(0.03, 0.012)), '#34507a', bv=0.008, gl=0.4, sh=0.35)
    thin(cv, line([(0.76, 0.12), (0.68, 0.18), (0.68, 0.30)], mw(0.008, 0.003)), '#2a2a2a')
    for (cx, cy, L, r) in ((0.30, 0.58, 0.38, 0.11), (0.66, 0.62, 0.26, 0.095)):
        m = union(rect(cx - L / 2, cy - r, cx + L / 2, cy + r), ell(cx - L / 2, cy, r * 0.45, r), ell(cx + L / 2, cy, r * 0.45, r))
        S(cv, m, vgrad('#ffffff', '#a8b0b8', cy - r, cy + r), bv=r * 0.6, gl=0.7, sh=0.4)
        for t in (-0.25, 0.1):
            S(cv, ell(cx + t * L, cy - r * 0.15, r * 0.24), '#5a6a7a', bv=0.006, gl=0.6, sh=0.1)
            D(cv, ell(cx + t * L, cy - r * 0.15, r * 0.15), '#16202a', gl=0.9)
        S(cv, rect(cx - 0.07, cy + r * 0.8, cx - 0.05, 0.78), '#4a4e56', bv=0.004, sh=0.2)
        S(cv, rect(cx + 0.05, cy + r * 0.8, cx + 0.07, 0.78), '#4a4e56', bv=0.004, sh=0.2)
    S(cv, rect(0.48, 0.56, 0.54, 0.64), '#c8ccd2', bv=0.006, gl=0.5, sh=0.2)            # transfer trunk
    S(cv, rect(0.645, 0.44, 0.675, 0.53), '#c8ccd2', bv=0.006, gl=0.5, sh=0.2)
    S(cv, ell(0.66, 0.37, 0.085), rgrad(0.63, 0.34, 0.13, '#fff07a', '#c89a10'), bv=0.03, gl=0.8, sh=0.35)   # the yellow bell
    S(cv, rect(0.60, 0.43, 0.72, 0.46), '#c89a10', bv=0.004, sh=0.2)
    D(cv, ells([(0.64, 0.36, 0.018, 0.018), (0.69, 0.35, 0.014, 0.014)]), '#16202a')


@wonder('atomic', 'underwater', people='none')
def hz_sealab_ii(cv):
    cv.over(vgrad('#2a6a6a', '#081a1c', 0.0, 1.0), band(-1, 2) * 0.7)                 # murky Pacific water
    cv.over(vgrad('#4a4a3a', '#22221a', 0.80, 1.0), band(0.80, 1.02))
    cv.add('#fff2b0', blur(poly([(0.50, 0.30), (0.18, 0.86), (0.82, 0.86)]), 0.04) * 0.20)   # the cone of lamp light
    steel = '#8a949c'
    for x in (0.22, 0.40, 0.60, 0.78):
        S(cv, line([(x, 0.56), (x + (x - 0.5) * 0.15, 0.84)], mw(0.016, 0.006)), '#4a5058', bv=0.004, sh=0.3)
    body = union(rect(0.14, 0.36, 0.86, 0.58), ell(0.14, 0.47, 0.05, 0.11), ell(0.86, 0.47, 0.05, 0.11))
    if not ICON:
        body = union(rect(0.04, 0.36, 0.96, 0.58), ell(0.04, 0.47, 0.05, 0.11), ell(0.96, 0.47, 0.05, 0.11))
    S(cv, body, vgrad(lighten(steel, 0.25), darken(steel, 0.5), 0.36, 0.58), bv=0.05, gl=0.6, sh=0.4)
    D(cv, union(*[rect(x - 0.006, 0.36, x + 0.006, 0.58) for x in (0.32, 0.50, 0.68)]), darken(steel, 0.2))
    for x in np.arange(0.22, 0.80, 0.09):
        D(cv, ell(x, 0.44, 0.017), '#ffd88a')
        cv.glow(ell(x, 0.44, 0.012), '#ffcc66', 0.02, 0.6)
    S(cv, rect(0.46, 0.58, 0.54, 0.64), '#5a646c', bv=0.006, sh=0.2)                   # the open hatch underneath
    cv.glow(ell(0.50, 0.64, 0.04, 0.012), '#fff0b0', 0.03, 0.9)
    diver_suit(cv, 0.30, 0.86, 0.26, d=1, pose='carry')
    diver_suit(cv, 0.72, 0.88, 0.24, d=-1, pose='hold')
    thin(cv, line([(0.74, -0.05), (0.60, 0.20)], mw(0.006, 0.0025)), '#c8c4b0', sh=0)
    dolphin(cv, 0.58, 0.20, 0.34, d=-1, ang=-25)
    if not ICON:
        diver_suit(cv, -0.10, 0.90, 0.22, d=1, pose='walk')
        diver_suit(cv, 1.12, 0.86, 0.22, d=-1, pose='carry')
        S(cv, rect(1.0, 0.80, 1.06, 0.86), '#c8a040', bv=0.006, sh=0.3)


@building('atomic', 'harbour', tod='day')
def hz_offshore_supply_base(cv):
    cv.over('#2a5a7a', band(0.62, 0.86))
    S(cv, poly([(0.05, 0.70), (0.62, 0.70), (0.66, 0.66), (0.66, 0.84), (0.10, 0.84)]), vgrad('#f07a2a', '#a8400e', 0.66, 0.84), bv=0.012, gl=0.4, sh=0.35)   # supply ship hull
    S(cv, rect(0.48, 0.48, 0.64, 0.70), '#f2efe8', bv=0.008, gl=0.3, sh=0.3)            # bridge forward
    D(cv, rect(0.50, 0.52, 0.62, 0.57), '#2a3a4a')
    S(cv, rect(0.53, 0.40, 0.56, 0.48), '#c8ccd2', bv=0.004, sh=0.2)
    for i in range(3):                                                               # drill pipe on the after deck
        S(cv, rect(0.10, 0.64 - i * 0.025, 0.46, 0.66 - i * 0.025 + 0.02), '#8a7a6a' if i % 2 else '#6a5a4a', bv=0.008, gl=0.5, sh=0.2)
    S(cv, rect(0.74, 0.10, 0.78, 0.86), '#f2c230', bv=0.008, gl=0.4, sh=0.35)            # the yellow crane, a bundle of pipe on its hook
    S(cv, line([(0.82, 0.12), (0.26, 0.12)], mw(0.026, 0.011)), '#f2c230', bv=0.006, gl=0.4, sh=0.35)
    S(cv, rect(0.70, 0.08, 0.84, 0.14), '#d8a018', bv=0.006, sh=0.3)
    thin(cv, line([(0.30, 0.13), (0.30, 0.38)], mw(0.008, 0.003)), '#2a2a2a', sh=0)
    for j in range(3):
        S(cv, rect(0.16, 0.38 + j * 0.022, 0.44, 0.40 + j * 0.022), '#7a6a5a', bv=0.006, gl=0.5, sh=0.25)
    S(cv, rect(0.82, 0.58, 1.02, 0.86), '#c8ccd2', bv=0.008, sh=0.35)                   # shed with a helicopter pad on its roof
    S(cv, ell(0.92, 0.57, 0.10, 0.025), '#4a5058', bv=0.004, sh=0.2)
    D(cv, ring(0.92, 0.57, 0.07, 0.016, mw(0.006, 0.0025)), '#f2c230')


@wonder('atomic', 'sea', tod='dawn', horizon=0.44, water='#5a7a8a', people='none', clouds=0.2)
def hz_oil_rocks(cv):
    rust = '#8a4a2a'
    cv.over('#c8c0b0', band(0.30, 0.46) * 0.25)                                       # morning haze
    far = [(0.14, 0.44), (0.40, 0.46), (0.86, 0.45)] + ([(-0.16, 0.45), (1.14, 0.44)] if not ICON else [])
    for x, y in far:                                                                  # distant derricks
        thin(cv, union(line([(x - 0.02, y), (x, y - 0.10)], mw(0.006, 0.0025)), line([(x + 0.02, y), (x, y - 0.10)], mw(0.006, 0.0025))), '#6a5a52', sh=0)
        cv.over('#6a5a52', rect(x - 0.03, y - 0.005, x + 0.03, y + 0.005))
    thin(cv, line([(0.0 if ICON else XMIN, 0.47), (1.0 if ICON else XMAX, 0.455)], mw(0.006, 0.0025)), '#6a5a52', sh=0)
    # the trestle road, running from the foreground out to the platform
    # art fix pass (the road read as a ramp, the derrick dominated): the trestle road runs LEVEL across the sea on
    # many legs, from the near platform into the distance, with more derricks and platforms along it
    for (x0, x1, y, h, w) in ((-0.06, 1.06, 0.72, 0.10, 0.028), (0.10, 0.62, 0.53, 0.05, 0.014)):
        for x in np.arange(x0 + 0.01, x1, 0.05 if w > 0.02 else 0.035):
            S(cv, rect(x - w * 0.22, y, x + w * 0.22, y + h), darken(rust, 0.25), bv=0.003, sh=0.2)
            cv.over(darken(rust, 0.3), line([(x - w * 0.2, y + h * 0.2), (x + 0.025 if w > 0.02 else x + 0.017, y + h * 0.9)], mw(0.004, 0.0015)) * 0.6)
        S(cv, rect(x0, y - w * 0.5, x1, y + w * 0.4), vgrad('#a89888', '#5a4a3e', y - w * 0.5, y + w * 0.4), bv=0.004, gl=0.3, sh=0.3)
        cv.over('#d8c8b0', line([(x0, y - w * 0.5), (x1, y - w * 0.5)], mw(0.004, 0.0015)) * 0.7)
    for x, h in ((0.14, 0.12), (0.30, 0.10), (0.50, 0.08)):                              # small derricks along the far road
        thin(cv, union(line([(x - 0.025, 0.52), (x, 0.52 - h)], mw(0.006, 0.0025)), line([(x + 0.025, 0.52), (x, 0.52 - h)], mw(0.006, 0.0025))), '#5a4a42', sh=0)
    # the platform with a derrick and a block of flats on stilts
    S(cv, rect(0.52, 0.56, 0.98, 0.60), rust, bv=0.006, sh=0.3)
    for x in np.arange(0.55, 0.98, 0.07):
        S(cv, rect(x - 0.008, 0.60, x + 0.008, 0.70), darken(rust, 0.25), bv=0.003, sh=0.2)
    for x in (0.66, 0.78, 0.90):
        S(cv, rect(x - 0.01, 0.42, x + 0.01, 0.56), '#5a5a5a', bv=0.003, sh=0.2)
    house(cv, 0.78, 0.42, 0.28, 0.22, wall='#d8cbb4', roof='flat', windows='rows', door=False)
    der = union(line([(0.16, 0.71), (0.24, 0.30)], mw(0.013, 0.005)), line([(0.32, 0.71), (0.24, 0.30)], mw(0.013, 0.005)))
    der = union(der, lines([((0.16 + 0.08 * t, 0.71 - 0.41 * t), (0.32 - 0.08 * (t + 0.18), 0.71 - 0.41 * (t + 0.18))) for t in np.arange(0.0, 0.85, 0.18)], mw(0.007, 0.003)))
    S(cv, rect(0.10, 0.69, 0.40, 0.73), rust, bv=0.006, sh=0.3)
    thin(cv, der, '#4a3a32', sh=0.3)
    if not ICON:
        S(cv, rrect(0.36, 0.67, 0.44, 0.72, 0.01), '#4a6a3a', bv=0.006, sh=0.25)        # a lorry of workers on the road
        wheel(cv, 0.38, 0.725, 0.012, col='#1a1a1a', spokes=0)
        wheel(cv, 0.43, 0.70, 0.012, col='#1a1a1a', spokes=0)
        for (x0, x1, y) in ((-0.26, -0.02, 0.62), (1.02, 1.26, 0.58)):
            S(cv, rect(x0, y, x1, y + 0.03), rust, bv=0.005, sh=0.3)
            for x in np.arange(x0 + 0.02, x1, 0.05):
                S(cv, rect(x - 0.006, y + 0.03, x + 0.006, y + 0.12), darken(rust, 0.25), bv=0.003, sh=0.2)
            house(cv, (x0 + x1) / 2, y, 0.12, 0.10, wall='#c8bca4', roof='flat', windows='rows', door=False)


@building('atomic', 'underwater')
def hz_aquanaut_station(cv):
    thin(cv, line([(0.52, 0.10), (0.50, 0.40)], mw(0.008, 0.003)), '#2a2a2a', sh=0)
    cv.over('#bfe8f8', band(0.0, 0.05) * 0.5)
    buoy(cv, 0.52, 0.10, 0.16)
    for k in (-1, 0, 1):
        S(cv, line([(0.50 + k * 0.10, 0.70), (0.50 + k * 0.26, 0.90)], mw(0.022, 0.009)), '#5a6068', bv=0.006, sh=0.3)
    S(cv, ell(0.50, 0.58, 0.24, 0.20), rgrad(0.42, 0.50, 0.32, '#fff6c8', '#c8a018'), bv=0.06, gl=0.8, sh=0.45)
    D(cv, rect(0.26, 0.60, 0.74, 0.63) * ell(0.50, 0.58, 0.24, 0.20), '#f4f4f0')
    for x in (0.40, 0.50, 0.60):
        D(cv, ell(x, 0.54, 0.028), '#ffd88a')
        cv.glow(ell(x, 0.54, 0.02), '#ffcc66', 0.02, 0.6)
    S(cv, rect(0.46, 0.76, 0.54, 0.80), '#5a6068', bv=0.004, sh=0.2)
    small_fish(cv, cv.rng, 0.12, 0.30, 0.30, 0.46, 4, col='#e8f0f4')


@wonder('atomic', 'underwater', people='none')
def hz_aquarius_reef_base(cv):
    cv.fill(vgrad('#7ae4e8', '#127a9a', 0.0, 1.0))                                     # clear turquoise water, sun rays
    for i in range(4 if ICON else 7):
        x = 0.1 + 0.25 * i if ICON else XMIN + 0.22 * i
        cv.add('#e8ffff', blur(poly([(x, 0.0), (x + 0.04, 0.0), (x + 0.16, 0.9), (x + 0.08, 0.9)]), 0.03) * 0.16)
    cv.over(vgrad('#e8d8b0', '#b8a478', 0.80, 1.0), band(0.80, 1.02))
    corals(cv, 0.0 if ICON else XMIN, 1.0 if ICON else XMAX, 0.86, cv.rng, n=8 if ICON else 14)
    thin(cv, line([(0.56, 0.07), (0.50, 0.44)], mw(0.007, 0.003)), '#2a2a2a', sh=0)
    buoy(cv, 0.56, 0.08, 0.10)
    S(cv, rect(0.16, 0.66, 0.82, 0.70), '#8a8e94', bv=0.006, sh=0.35)                  # the baseplate on its legs
    for x in (0.20, 0.42, 0.62, 0.80):
        S(cv, rect(x - 0.012, 0.70, x + 0.012, 0.84), '#6a6e74', bv=0.004, sh=0.3)
    body = union(rect(0.20, 0.44, 0.76, 0.66), ell(0.20, 0.55, 0.04, 0.11), ell(0.76, 0.55, 0.06, 0.11))
    S(cv, body, vgrad('#ffffff', '#9aa4ac', 0.44, 0.66), bv=0.05, gl=0.7, sh=0.4)
    D(cv, union(*[rect(x - 0.005, 0.44, x + 0.005, 0.66) for x in (0.36, 0.56)]), '#c8ccd2')
    for x in (0.30, 0.46, 0.64):
        D(cv, ell(x, 0.52, 0.02), '#1a3a4a', gl=0.9)
    S(cv, rect(0.12, 0.60, 0.22, 0.68), '#c8ccd2', bv=0.006, sh=0.2)                   # the wet porch
    suited_ = dict(suit='#f2f2ee', mask='#5ab8e0', lamp=False)
    diver_suit(cv, 0.84, 0.42, 0.22, d=-1, pose='carry', **suited_)
    S(cv, rect(0.62, 0.32, 0.76, 0.35), '#e8c040', bv=0.004, sh=0.2)
    small_fish(cv, cv.rng, 0.12, 0.42, 0.26, 0.40, 7, col='#f4d040', d=1)
    if not ICON:
        diver_suit(cv, 1.06, 0.44, 0.20, d=-1, pose='carry', **suited_)
        small_fish(cv, cv.rng, -0.20, 0.10, 0.20, 0.40, 9, col='#4ab8f0', d=1)
        small_fish(cv, cv.rng, 1.02, 1.22, 0.50, 0.70, 7, col='#f4d040', d=-1)


# ===================================================================================== Transhuman (Titan, Europa)
@building('transhuman', 'titan', horizon=0.56)
def hz_kraken_mare_survey_station(cv):
    cv.over(vgrad('#2a1a10', '#0a0604', 0.56, 1.0), poly([(0.36, 0.56), (1.02, 0.56), (1.02, 1.02), (0.70, 1.02)]))    # the methane sea
    cv.add('#e8a050', lines([((0.55, 0.62), (0.75, 0.62)), ((0.64, 0.70), (0.92, 0.70)), ((0.76, 0.80), (0.98, 0.80))], mw(0.006, 0.0025)) * 0.35)
    cv.over(vgrad('#e8e0d0', '#a89a84', 0.56, 1.0), poly([(-0.02, 0.56), (0.36, 0.56), (0.70, 1.02), (-0.02, 1.02)]))   # icy shore
    for (x, y, r) in ((0.08, 0.90, 0.05), (0.20, 0.96, 0.035), (0.04, 0.70, 0.03)):
        S(cv, ell(x, y, r, r * 0.6), '#d8d0c0', bv=0.01, gl=0.3, sh=0.3)
    S(cv, poly([(0.30, 0.70), (0.40, 0.70), (0.66, 0.96), (0.54, 0.98)]), '#7a7268', bv=0.006, sh=0.3)   # the ramp
    S(cv, ell(0.26, 0.70, 0.24, 0.20) * band(-9, 0.70), vgrad('#f2ece0', '#a8a094', 0.5, 0.70), bv=0.04, gl=0.5, sh=0.4)   # the domed hangar
    D(cv, ell(0.34, 0.70, 0.08, 0.09) * band(-9, 0.70), '#2a2018', depth=-1)
    cv.glow(ell(0.34, 0.68, 0.05, 0.02), '#ffe0a0', 0.03, 0.8)
    D(cv, union(*[rect(x - 0.004, 0.52, x + 0.004, 0.70) for x in (0.14, 0.22)]) * ell(0.26, 0.70, 0.24, 0.20), '#c8c0b0')
    submarine_titan(cv, 0.62, 0.86, 0.52, d=1, fin_h=0.30)
    cv.over('#d88a40', band(0.36, 0.58) * 0.18)
    cv.over('#1a0e06', poly([(0.62, 0.86), (0.80, 0.86), (0.80, 0.92), (0.62, 0.92)]) * 0.0)


@building('transhuman', 'europa', horizon=0.20)
def hz_europan_hydrobot_bay(cv):
    cv.fill(vgrad('#04060e', '#0a0e1e', 0.0, 0.18))
    K.stars(cv, 25, region=lambda x, y: y < 0.16)
    K.planet(cv, 0.80, 0.08, 0.10, 'jupiter')
    S(cv, band(0.17, 0.26), vgrad('#efe6d8', '#c8b8a0', 0.17, 0.26), bv=0.006, gl=0.2, sh=0.2)              # the surface crust
    cv.over('#8a5a3a', lines([((-0.02, 0.21), (0.40, 0.19)), ((0.55, 0.24), (1.02, 0.20))], mw(0.008, 0.003)) * 0.7)
    cv.over(vgrad('#9ad8f0', '#2a6ab0', 0.26, 0.74), band(0.26, 0.74))                  # the ice shell in section
    cv.over('#e8f8ff', lines([((-0.02, y), (1.02, y + 0.02)) for y in (0.34, 0.46, 0.58)], mw(0.006, 0.0025)) * 0.25)
    cv.over(vgrad('#0a1a3a', '#020610', 0.74, 1.0), band(0.74, 1.02))                   # the ocean below
    shaft = rect(0.45, 0.20, 0.55, 0.76)
    cv.glow(shaft, '#bff4ff', 0.05, 0.8)
    cv.over(vgrad('#ffffff', '#7ae0ff', 0.2, 0.76), shaft)
    S(cv, ell(0.50, 0.17, 0.14, 0.08) * band(-9, 0.18), vgrad('#f2f2f0', '#9aa0a8', 0.09, 0.18), bv=0.02, gl=0.6, sh=0.3)   # the bay dome on top
    cv.add('#7ae0ff', blur(ell(0.50, 0.78, 0.10, 0.03), 0.02) * 0.6)
    m = union(ell(0.62, 0.88, 0.18, 0.04), poly([(0.44, 0.88), (0.40, 0.85), (0.40, 0.91)]))   # the hydrobot
    S(cv, m, vgrad('#f4f4f0', '#8a9098', 0.84, 0.92), bv=0.02, gl=0.7, sh=0.3)
    D(cv, rect(0.62, 0.85, 0.66, 0.91) * m, '#e07a2a')
    glowdot(cv, 0.79, 0.88, 0.012, '#fff6c8', 0.9)
    cv.add('#fff6c8', blur(poly([(0.80, 0.88), (1.02, 0.83), (1.02, 0.94)]), 0.02) * 0.3)


@unit('titan', 'transhuman', horizon=0.56)
def hz_titan_submarine(cv):
    K.planet(cv, 0.74, 0.20, 0.13, 'saturn')
    cv.over('#e8a050', band(-1, 0.56) * 0.55)                                          # Titan's haze over Saturn
    cv.over(vgrad('#3a2410', '#0a0604', 0.56, 1.0), band(0.56, 1.02))                    # the dark hydrocarbon sea
    cv.add('#f0a050', lines([((x, y), (x + 0.10, y)) for x, y in ((0.06, 0.62), (0.70, 0.64), (0.14, 0.92), (0.78, 0.94), (0.40, 0.97))], mw(0.007, 0.003)) * 0.3)
    submarine_titan(cv, 0.48, 0.70, 0.86, d=1, fin_h=0.42)
    cv.over('#2a1a0c', band(0.73, 1.02) * 0.5 * rect(0.0, 0.0, 1.0, 2.0))
    cv.add('#f0b060', line(bez((0.06, 0.73), (0.48, 0.70), (0.92, 0.73), 20), mw(0.012, 0.005)) * 0.5)


if __name__ == '__main__':
    run('icons_r11_la', ICONS, 'r11_la', procs=4)
