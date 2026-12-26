"""Round 11 "Grandeur" - batch UC: 14 unit buttons, Renaissance to Industrial (painter r11-art-u1).

    python icons_r11_uc.py [ids] [--procs 4]     -> art/out/r11_uc/icon, big, sheets, lint

Uses the unit gear library of icons_r11_ub (hat, shields, arms, poses).  New here: `sedan` (a 1920s car), `wagon`
pieces, `maxim` (a water-jacketed machine gun on a wheeled carriage), `easel`.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ub import (hat, round_shield, javelin, pole_head, club, bow, gun, knife, standard, cattle, bird, along,
                          POSE_THROW, POSE_POINT, POSE_KNEEL, POSE_BEND, POSE_ARMS_UP, POSE_CRADLE, POSE_GLOVE, POSE_HAUL,
                          POSE_HOLD2, POSE_KNEEL_AIM)
from icons_r8_units_a import HLEGS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def sedan(cv, cx, base, L, d=1, col='#16161a', lights=True):
    """A 1920s sedan in side view: upright cabin, long bonnet, running board, spoked wheels."""
    def X(t):
        return cx + d * t * L
    body = union(poly([(X(-0.50), base - L * 0.14), (X(-0.50), base - L * 0.30), (X(0.12), base - L * 0.30), (X(0.50), base - L * 0.26), (X(0.52), base - L * 0.14)]),
                 poly([(X(-0.44), base - L * 0.30), (X(-0.40), base - L * 0.56), (X(0.06), base - L * 0.56), (X(0.12), base - L * 0.30)]))
    S(cv, body, vgrad(lighten(col, 0.3), darken(col, 0.2), base - L * 0.56, base - L * 0.14), bv=0.014, gl=0.75, sh=0.4)
    for a, b in ((-0.36, -0.16), (-0.12, 0.04)):
        D(cv, poly([(X(a), base - L * 0.34), (X(a), base - L * 0.52), (X(b), base - L * 0.52), (X(b + 0.04), base - L * 0.34)]), '#3a4a5a')
    S(cv, rect(min(X(-0.40), X(0.30)), base - L * 0.15, max(X(-0.40), X(0.30)), base - L * 0.12), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rect(min(X(0.46), X(0.53)), base - L * 0.28, max(X(0.46), X(0.53)), base - L * 0.17), '#c8ccd2', bv=0.004, gl=0.8, sh=0.1)
    for t in (-0.32, 0.34):
        wheel(cv, X(t), base - L * 0.10, L * 0.10, col='#1a1a1a', spokes=8, hub='#c8ccd2')
    if lights:
        S(cv, ell(X(0.50), base - L * 0.30, L * 0.03), '#fffbe0', bv=0.004, gl=0.9, sh=0)
        cv.add('#fff6c8', blur(poly([(X(0.50), base - L * 0.30), (X(1.6), base - L * 0.50), (X(1.6), base + L * 0.05)]), 0.03) * 0.45)
    return X


def maxim(cv, cx, base, s, d=1):
    """A water-jacketed machine gun on a two-wheeled carriage (s = length), ammunition belt hanging."""
    wheel(cv, cx - d * s * 0.10, base - s * 0.16, s * 0.16, col='#6a4a2a', spokes=10)
    S(cv, poly([(cx - d * s * 0.42, base), (cx - d * s * 0.36, base - s * 0.03), (cx - d * s * 0.05, base - s * 0.22), (cx + d * s * 0.02, base - s * 0.18)]), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3)
    y = base - s * 0.34
    S(cv, rrect(min(cx - d * s * 0.20, cx + d * s * 0.04), y - s * 0.06, max(cx - d * s * 0.20, cx + d * s * 0.04), y + s * 0.06, s * 0.02), '#5a5a5e', bv=0.008, gl=0.6, sh=0.35)
    S(cv, rrect(min(cx + d * s * 0.03, cx + d * s * 0.42), y - s * 0.05, max(cx + d * s * 0.03, cx + d * s * 0.42), y + s * 0.05, s * 0.05), vgrad('#e0c080', '#8a6a2a', y - s * 0.05, y + s * 0.05), bv=0.012, gl=0.85, sh=0.35)
    for t in (0.12, 0.24, 0.36):
        D(cv, rect(cx + d * s * t - s * 0.006, y - s * 0.05, cx + d * s * t + s * 0.006, y + s * 0.05), '#7a5a1a')
    S(cv, rect(min(cx + d * s * 0.42, cx + d * s * 0.50), y - s * 0.015, max(cx + d * s * 0.42, cx + d * s * 0.50), y + s * 0.015), '#3a3a3e', bv=0.003, gl=0.6, sh=0.2)
    S(cv, rect(min(cx - d * s * 0.20, cx - d * s * 0.30), y - s * 0.02, max(cx - d * s * 0.20, cx - d * s * 0.30), y + s * 0.03), '#3a3a3e', bv=0.004, gl=0.6, sh=0.2)
    belt = bez((cx - d * s * 0.02, y + s * 0.06), (cx + d * s * 0.02, base - s * 0.02), (cx + d * s * 0.26, base - s * 0.04), 12)
    S(cv, line(belt, s * 0.045), '#8a6a3a', bv=0.004, gl=0.3, sh=0.2)
    cv.over('#e8c060', lines([(p, (p[0], p[1] - s * 0.03)) for p in belt[::2]], mw(0.008, 0.003)) * 0.9)


def easel(cv, cx, base, h, art):
    thin(cv, lines([((cx - h * 0.25, base), (cx, base - h)), ((cx + h * 0.25, base), (cx, base - h)), ((cx, base - h * 0.9), (cx + h * 0.05, base))], mw(0.012, 0.005)), '#6a4a2a', sh=0.3)
    S(cv, rect(cx - h * 0.32, base - h * 0.92, cx + h * 0.32, base - h * 0.42), '#efe2c0', bv=0.008, gl=0.2, sh=0.4)
    art(cx, base - h * 0.67, h * 0.5)


# ================================================================================================= UC scenes
@unit('town', 'renaissance', tod='day')
def hz_petardiers(cv):
    gate = rect(0.58, 0.20, 1.02, 0.92)
    S(cv, rect(0.52, 0.12, 1.04, 0.92), '#8a847a', bv=0.01, sh=0.3)
    S(cv, union(rect(0.60, 0.36, 1.02, 0.92), ell(0.81, 0.36, 0.21, 0.14)), vgrad('#7a4a24', '#4a2a14', 0.2, 0.92), bv=0.012, gl=0.3, sh=0.3)
    cv.over('#3a2010', lines([((x, 0.26), (x, 0.92)) for x in np.arange(0.64, 1.0, 0.07)], mw(0.006, 0.0025)) * 0.6)
    for x in np.arange(0.64, 1.0, 0.07):
        for y in np.arange(0.40, 0.90, 0.10):
            D(cv, ell(x + 0.035, y, 0.010), '#2a2a2e')
    S(cv, rect(0.56, 0.38, 0.60, 0.80), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3)          # the plank against the gate
    S(cv, union(poly([(0.40, 0.52), (0.56, 0.46), (0.56, 0.72), (0.40, 0.66)]), ell(0.40, 0.59, 0.03, 0.07)), vgrad('#4a4a50', '#141418', 0.46, 0.72), bv=0.02, gl=0.7, sh=0.4)
    s = 0.70
    P = person(cv, 0.22, 0.93, s, d=1, pose='brace', wang=12, coat='#8a3a2a', legs='#4a3a2a', skin=SKINS[1], head='morion', headc='#b0b8c0', armour='#c0c8d0')
    hx, hy = P['a2'][1]
    thin(cv, line([(hx, hy), (hx - 0.04, hy - 0.16)], mw(0.008, 0.003)), '#5a4a3a', sh=0)
    glowdot(cv, hx - 0.04, hy - 0.165, 0.014, '#ffa030', 1.0)
    puffs(cv, [(hx - 0.06, hy - 0.22, 0.025), (hx - 0.03, hy - 0.28, 0.03)], '#b8b8b8', a=0.6, soft=2)


@unit('sea', 'renaissance', tod='day', clouds=0.4)
def hz_sea_soldiers(cv):
    thin(cv, lines([((0.70, 0.02), (0.70, 0.64)), ((0.18, 0.06), (0.18, 0.64))], mw(0.016, 0.006)), '#5a3a1a', sh=0.2)
    for (x, y0, y1, w) in ((0.70, 0.08, 0.34, 0.20), (0.70, 0.38, 0.58, 0.24), (0.18, 0.12, 0.40, 0.16)):
        S(cv, poly([(x - w, y0), (x + w, y0), (x + w * 1.08, y1), (x - w * 1.08, y1)]), '#f0e8d4', bv=0.012, gl=0.3, sh=0.25)
    rigging(cv, [((0.70, 0.02), (0.98, 0.60)), ((0.70, 0.02), (0.40, 0.62)), ((0.18, 0.06), (0.02, 0.60))], w=mw(0.005, 0.002))
    S(cv, rect(0.0, 0.64, 1.0, 1.0), vgrad('#6a4424', '#3a2414', 0.64, 1.0), bv=0.01, gl=0.25, sh=0.3)
    s = 0.72
    P = person(cv, 0.44, 0.93, s, d=1, pose='shoulder', coat='#e0b830', legs='#3a3a5a', skin=SKINS[1], head='none', weapon_='musket', belt='#5a3a1e')
    hat(cv, 'broad', P, s, 1, col='#1a1a1e')
    S(cv, rect(0.0, 0.74, 1.0, 0.78), '#8a5a2e', bv=0.008, gl=0.35, sh=0.4)
    thin(cv, lines([((x, 0.78), (x, 0.96)) for x in np.arange(0.04, 1.0, 0.08)], mw(0.012, 0.005)), '#7a4a24', sh=0.3)


@unit('desert', 'industrial', tod='day', ground='#c8a870')
def hz_naval_brigade(cv):
    cannon(cv, 0.24, 0.66, 0.40, d=1, metal='#3a3a40', carriage='#7a5030', kind='field', ang=4)
    pts = []
    for i, x in enumerate((0.58, 0.80)):
        P = person(cv, x, 0.93 - 0.02 * i, 0.56, d=1, pose=POSE_HAUL, wang=80, coat='#1e2a5a', legs='#f0ece0', skin=SKINS[1 + i], head='none')
        hat(cv, 'straw', P, 0.56, 1)
        pts.append(P['a2'][1])
    thin(cv, line([(0.34, 0.76), pts[0], pts[1]], mw(0.012, 0.005)), '#d8c08a', sh=0.2)
    cv.add('#e8d8b0', blur(ell(0.30, 0.90, 0.2, 0.04), 0.03) * 0.4)


@unit('country', 'renaissance', tod='day')
def hz_veterinary_surgeons(cv):
    def chart(x, y, s):
        cv.over('#6a4a2a', union(ell(x, y, s * 0.30, s * 0.16), line([(x + s * 0.24, y - s * 0.04), (x + s * 0.38, y - s * 0.24)], s * 0.08),
                                  lines([((x - s * 0.2, y + s * 0.1), (x - s * 0.22, y + s * 0.34)), ((x + s * 0.2, y + s * 0.1), (x + s * 0.22, y + s * 0.34))], s * 0.05)) * 0.8)
        cv.over('#a8281e', lines([((x - s * 0.1, y - s * 0.1), (x - s * 0.1, y + s * 0.1)), ((x + s * 0.08, y - s * 0.1), (x + s * 0.08, y + s * 0.1))], mw(0.006, 0.0025)) * 0.7)
    easel(cv, 0.16, 0.80, 0.42, chart)
    horse(cv, 0.66, 0.90, 0.46, d=1, col='#8a4a22', head='high')
    s = 0.64
    P = person(cv, 0.40, 0.93, s, d=1, pose=POSE_BEND, wang=90, coat='#2a4a2a', legs='#e8dcc0', skin=SKINS[1], head='tricorn')
    D(cv, poly([(P['p'][0] - 0.06, P['p'][1] - 0.02), (P['p'][0] + 0.04, P['p'][1] - 0.02), (P['p'][0] - 0.02, P['p'][1] + 0.18), (P['p'][0] - 0.12, P['p'][1] + 0.16)]), '#244024')


@unit('workshop', 'renaissance')
def hz_millwrights(cv):
    cv.over('#2a5a5a', rect(0.56, 0.06, 0.98, 0.70) * 0.8)
    for a in range(0, 360, 30):
        thin(cv, line([(0.80, 0.36), (0.80 + 0.34 * math.cos(math.radians(a + 8)), 0.36 + 0.34 * math.sin(math.radians(a + 8)))], mw(0.016, 0.006)), '#5a4030', sh=0.2)
    S(cv, ring(0.80, 0.36, 0.30, 0.30, 0.03), '#5a4030', bv=0.006, sh=0.2)
    cv.add('#9ad8e8', blur(rect(0.56, 0.62, 0.98, 0.70), 0.02) * 0.4)
    S(cv, union(rect(0.56, 0.0, 0.62, 0.76), rect(0.94, 0.0, 1.0, 0.76), rect(0.56, 0.0, 1.0, 0.06)), '#6a5038', bv=0.008, sh=0.2)
    cx, cy, r = 0.56, 0.52, 0.24
    teeth = union(*[rot(rect(cx - 0.02, cy - r - 0.05, cx + 0.02, cy - r + 0.01), a, cx, cy) for a in range(0, 360, 20)])
    S(cv, union(ring(cx, cy, r, r, 0.05), teeth), '#b07a3e', bv=0.012, gl=0.4, sh=0.45)
    for a in (0, 60, 120):
        S(cv, rot(rect(cx - r, cy - 0.02, cx + r, cy + 0.02), a, cx, cy), '#9a6a34', bv=0.006, gl=0.3, sh=0.2)
    S(cv, ell(cx, cy, 0.05), '#4a4e56', bv=0.012, gl=0.7, sh=0.2)
    s = 0.66
    P = person(cv, 0.20, 0.93, s, d=1, pose='raise', wang=80, coat='#7a5a3a', legs='#3a3a40', skin=SKINS[2], head='cap', headc='#4a4a3a')
    hx, hy = P['a1'][1]
    S(cv, union(rot(rect(hx - 0.012, hy - 0.02, hx + 0.012, hy + 0.10), -20, hx, hy), rot(rrect(hx - 0.05, hy - 0.06, hx + 0.05, hy - 0.01, 0.01), -20, hx, hy)), '#8a5a2a', bv=0.008, gl=0.4, sh=0.3)
    D(cv, poly([(P['n'][0] - 0.05, P['n'][1] + 0.04), (P['n'][0] + 0.05, P['n'][1] + 0.04), (P['p'][0] + 0.07, P['p'][1] + 0.12), (P['p'][0] - 0.07, P['p'][1] + 0.12)]), '#a88a6a')


@unit('town', 'industrial', tod='day')
def hz_palace_guard(cv):
    S(cv, rect(0.50, 0.30, 1.02, 0.86), '#e8dcc4', bv=0.01, sh=0.3)
    for x in (0.56, 0.96):
        S(cv, union(rect(x - 0.04, 0.24, x + 0.04, 0.86), ell(x, 0.22, 0.05, 0.03)), '#f4ecd8', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#2a2a30', lines([((x, 0.40), (x, 0.86)) for x in np.arange(0.62, 0.92, 0.04)] + [((0.60, 0.44), (0.92, 0.44)), ((0.60, 0.80), (0.92, 0.80))], mw(0.010, 0.004)))
    for x in np.arange(0.62, 0.92, 0.04):
        D(cv, poly([(x - 0.01, 0.40), (x, 0.36), (x + 0.01, 0.40)]), GOLD)
    s = 0.74
    P = person(cv, 0.32, 0.93, s, d=1, pose='shoulder', coat='#1e4a2a', legs='#1a1a22', skin=SKINS[1], head='none', weapon_='rifle', belt='#f4f0e8')
    hat(cv, 'bearskin', P, s, 1)
    n_ = P['n']
    D(cv, union(*[rect(n_[0] - 0.05, n_[1] + 0.05 + 0.04 * k, n_[0] + 0.05, n_[1] + 0.06 + 0.04 * k) for k in range(4)]), GOLD)


@unit('city', 'industrial', tod='night')
def hz_secret_service_agents(cv):
    thin(cv, line([(0.80, 0.92), (0.80, 0.30)], mw(0.02, 0.008)), '#2a2a30', sh=0.3)
    S(cv, poly([(0.74, 0.30), (0.86, 0.30), (0.84, 0.20), (0.76, 0.20)]), '#3a3a40', bv=0.006, sh=0.2)
    cv.glow(ell(0.80, 0.25, 0.04), '#ffe080', 0.1, 1.0)
    cv.over('#fff0a0', rect(0.765, 0.21, 0.835, 0.29))
    cv.add('#ffe8a0', blur(poly([(0.80, 0.26), (0.55, 0.95), (1.05, 0.95)]), 0.05) * 0.25)
    for k in range(4):
        cv.over('#c8ccd0', blur(ell(0.2 + 0.25 * k, 0.70 + 0.05 * (k % 2), 0.3, 0.06), 0.04) * 0.25)
    s = 0.74
    P = person(cv, 0.40, 0.93, s, d=1, pose='hold', wang=84, coat='#3a3a42', legs='#2a2a30', skin=SKINS[1], head='none')
    hat(cv, 'bowler', P, s, 1)
    D(cv, poly([(P['p'][0] - 0.07, P['p'][1] - 0.02), (P['p'][0] + 0.07, P['p'][1] - 0.02), (P['p'][0] + 0.09, P['p'][1] + 0.18), (P['p'][0] - 0.09, P['p'][1] + 0.18)]), '#34343c')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.02, hy - 0.10, hx + 0.12, hy - 0.01), '#f2ead6', bv=0.006, gl=0.3, sh=0.3)
    D(cv, lines([((hx - 0.02, hy - 0.10), (hx + 0.05, hy - 0.05), (hx + 0.12, hy - 0.10))], mw(0.006, 0.0025)), '#b8a880')
    S(cv, ell(hx + 0.05, hy - 0.045, 0.022), '#1a8a3a', bv=0.006, gl=0.6, sh=0.1)


@unit('mountain', 'industrial', tod='night', ground='#3a4a3a')
def hz_bootleggers(cv):
    S(cv, poly([(-0.02, 0.74), (0.60, 0.80), (1.02, 0.94), (1.02, 1.02), (-0.02, 1.02)]), '#6a5a42', bv=0.01, gl=0.15, sh=0.2)
    S(cv, ell(0.82, 0.16, 0.05), '#f4f0e0', bv=0.006, gl=0.4, sh=0, ol=0.2)
    sedan(cv, 0.40, 0.92, 0.70, d=1, col='#2a2a32')
    for i in range(3):
        x = 0.18 + i * 0.045
        S(cv, rect(x - 0.02, 0.625, x + 0.02, 0.665), '#a8783a', bv=0.004, gl=0.3, sh=0.1)
        S(cv, union(ell(x, 0.605, 0.015, 0.017), rect(x - 0.005, 0.578, x + 0.005, 0.595)), '#e0d0a8', bv=0.004, gl=0.4, sh=0.1)
    cv.add('#c8ccd0', blur(ell(0.06, 0.86, 0.08, 0.04), 0.03) * 0.5)


@unit('steppe', 'industrial', tod='day', ground='#c8a850')
def hz_safari_outfit(cv):
    S(cv, rect(0.82, 0.48, 0.84, 0.70), '#5a4030', bv=0.004, sh=0.2)
    S(cv, union(ell(0.83, 0.46, 0.14, 0.04), ell(0.78, 0.44, 0.08, 0.03), ell(0.90, 0.45, 0.07, 0.025)), '#5a8a3a', bv=0.01, gl=0.2, sh=0.2)
    gx, gy = 0.64, 0.70
    thin(cv, lines([((gx - 0.02, gy), (gx - 0.02, gy - 0.06)), ((gx + 0.02, gy), (gx + 0.02, gy - 0.06)), ((gx + 0.02, gy - 0.07), (gx + 0.04, gy - 0.16))], mw(0.008, 0.003)), '#c8a060', sh=0)
    S(cv, ell(gx, gy - 0.075, 0.03, 0.014), '#c8a060', bv=0.002, sh=0)
    for i, x in enumerate((0.70, 0.88)):
        P = person(cv, x, 0.93 - 0.02 * i, 0.46, d=-1, pose='walk', coat='#e8e0cc', legs=SKINS[4], skin=SKINS[4], head='hair')
        hx, hy = P['h']
        S(cv, rrect(hx - 0.05, hy - 0.10, hx + 0.05, hy - 0.04, 0.01), '#a8783a', bv=0.006, gl=0.3, sh=0.2)
    s = 0.72
    P = person(cv, 0.36, 0.93, s, d=-1, pose='shoulder', coat='#c8b080', legs='#a89060', skin=SKINS[0], head='topi', weapon_='rifle', belt='#6a4a2a')


@unit('country', 'industrial', tod='day', ground='#6a5a3a', clouds=0.6)
def hz_rifle_grenadiers(cv):
    S(cv, poly([(-0.02, 0.70), (1.02, 0.66), (1.02, 1.02), (-0.02, 1.02)]), '#5a4a32', bv=0.01, gl=0.15, sh=0.2)
    S(cv, poly([(0.50, 0.66), (1.02, 0.64), (1.02, 0.78), (0.54, 0.80)]), '#7a6a4a', bv=0.012, gl=0.15, sh=0.3)
    for x in np.arange(0.56, 1.0, 0.09):
        S(cv, rrect(x, 0.60, x + 0.085, 0.66, 0.02), '#a8a070', bv=0.008, gl=0.2, sh=0.25)
    s = 0.76
    P = person(cv, 0.34, 0.95, s, d=1, pose=POSE_KNEEL_AIM, wang=90, coat='#6a7aa0', legs='#5a6a8a', skin=SKINS[1], head='none', belt='#5a4a32')
    hat(cv, 'adrian', P, s, 1)
    a1, a2 = P['a1'][1], P['a2'][1]
    butt = (a1[0] - 0.08, a1[1] + 0.10)
    muzzle = (a1[0] + 0.24, a1[1] - 0.42)
    gun(cv, butt, muzzle, 0.035, stock='#6a4a24')
    S(cv, union(rect(muzzle[0] - 0.02, muzzle[1] - 0.05, muzzle[0] + 0.02, muzzle[1] + 0.01)), '#3a3a40', bv=0.004, gl=0.6, sh=0.2)
    S(cv, ell(muzzle[0], muzzle[1] - 0.07, 0.03, 0.04), '#5a6040', bv=0.008, gl=0.5, sh=0.2)
    cv.over('#2a2a20', lines([((muzzle[0] - 0.03, muzzle[1] - 0.07 + 0.02 * k), (muzzle[0] + 0.03, muzzle[1] - 0.07 + 0.02 * k)) for k in (-1, 0, 1)], mw(0.006, 0.0025)) * ell(muzzle[0], muzzle[1] - 0.07, 0.03, 0.04) * 0.6)


@unit('country', 'industrial', tod='day', clouds=0.6)
def hz_rocket_troop(cv):
    rl = 0.38
    thin(cv, lines([((0.60, 0.93), (0.70, 0.54)), ((0.82, 0.93), (0.70, 0.54)), ((0.70, 0.93), (0.70, 0.54))], mw(0.012, 0.005)), '#6a4a2a', sh=0.3)
    S(cv, line([(0.50, 0.74), (0.86, 0.42)], 0.022), '#5a5a5e', bv=0.004, gl=0.6, sh=0.3)
    thin(cv, line([(0.52, 0.76), (0.74, 0.57)], mw(0.008, 0.003)), '#c8a868', sh=0.1)
    S(cv, union(rot(rect(0.74, 0.47, 0.86, 0.51), 42, 0.80, 0.49), poly(tp([(-0.03, 0), (0.03, 0), (0, -0.06)], 0.86, 0.44, 1.0, -48))), '#3a3a40', bv=0.008, gl=0.7, sh=0.3)
    fire_jet(cv, (0.30, 0.30), (0.12, 0.44), 0.01, 0.05)
    S(cv, rot(rect(0.30, 0.25, 0.40, 0.28), 34, 0.35, 0.265), '#3a3a40', bv=0.006, gl=0.7, sh=0.2)
    thin(cv, line([(0.40, 0.23), (0.62, 0.08)], mw(0.008, 0.003)), '#c8a868', sh=0)
    s = 0.66
    P = person(cv, 0.36, 0.93, s, d=1, pose=POSE_BEND, wang=90, coat='#1e2a5a', legs='#e8e0cc', skin=SKINS[1], head='shako', headc='#1a1a20', belt='#f4f0e8')
    hat(cv, 'shako', P, s, 1, col='#1a1a20', col2='#c8281e')


@unit('mountain', 'industrial', tod='day', ground='#8a5a3a')
def hz_steam_shovel_crew(cv):
    for k in range(3):
        S(cv, poly([(0.60 + 0.08 * k, 0.30 + 0.16 * k), (1.04, 0.28 + 0.16 * k), (1.04, 0.46 + 0.16 * k), (0.62 + 0.08 * k, 0.46 + 0.16 * k)]), vgrad('#b0603a', '#6a3a22', 0.3, 0.8), bv=0.014, gl=0.15, sh=0.3)
    thin(cv, lines([((-0.02, 0.92), (0.66, 0.92)), ((-0.02, 0.95), (0.66, 0.95))], mw(0.010, 0.004)), '#3a3a40', sh=0.2)
    for x in np.arange(0.02, 0.66, 0.06):
        S(cv, rect(x, 0.925, x + 0.03, 0.96), '#5a4030', bv=0.002, sh=0.1)
    S(cv, rect(0.06, 0.66, 0.46, 0.88), '#2a2a2e', bv=0.012, gl=0.5, sh=0.4)
    for x in (0.12, 0.24, 0.36):
        wheel(cv, x, 0.89, 0.04, col='#1a1a1e', spokes=6)
    S(cv, rect(0.10, 0.50, 0.38, 0.68), '#3a3a40', bv=0.01, gl=0.5, sh=0.3)
    D(cv, rect(0.12, 0.54, 0.20, 0.62), '#ffb040')
    S(cv, rect(0.14, 0.24, 0.20, 0.50), '#1e1e22', bv=0.008, gl=0.5, sh=0.3)
    puffs(cv, [(0.17, 0.18, 0.05), (0.22, 0.10, 0.06), (0.30, 0.05, 0.05)], '#f4f4f2', a=0.9, soft=2)
    S(cv, line([(0.36, 0.64), (0.70, 0.30)], 0.03), '#3a3a40', bv=0.006, gl=0.5, sh=0.35)
    S(cv, line([(0.56, 0.44), (0.72, 0.56)], 0.022), '#4a4a50', bv=0.004, gl=0.5, sh=0.3)
    S(cv, poly([(0.66, 0.50), (0.80, 0.52), (0.80, 0.64), (0.70, 0.66), (0.64, 0.58)]), '#2a2a2e', bv=0.01, gl=0.6, sh=0.35)
    for i in range(4):
        S(cv, poly([(0.80, 0.53 + 0.03 * i), (0.85, 0.545 + 0.03 * i), (0.80, 0.56 + 0.03 * i)]), '#8a8e96', bv=0.002, sh=0)
    person(cv, 0.30, 0.66, 0.26, d=1, pose='hold', wang=84, coat='#3a4a6a', legs='#2a2a30', skin=SKINS[1], head='cap', headc='#2a2a30')


@unit('hall', 'renaissance')
def hz_opera_company(cv):
    cv.fill(vgrad('#2a1a20', '#3a1a1a', 0, 1))
    S(cv, rect(0.12, 0.10, 0.88, 0.76), vgrad('#8ab0d8', '#d8e4f0', 0.10, 0.76), bv=0.004, sh=0, ol=0.3)
    for x, y, r in ((0.30, 0.28, 0.10), (0.42, 0.24, 0.08), (0.64, 0.34, 0.11), (0.76, 0.30, 0.07)):
        S(cv, union(ell(x, y, r, r * 0.6), ell(x + r * 0.7, y + r * 0.1, r * 0.6, r * 0.45), ell(x - r * 0.7, y + r * 0.15, r * 0.55, r * 0.4)), '#fbfbf6', bv=0.02, gl=0.3, sh=0.1, ol=0.2)
    for x in (0.20, 0.80):
        S(cv, union(rect(x - 0.035, 0.30, x + 0.035, 0.76), rect(x - 0.05, 0.26, x + 0.05, 0.30)), '#efe6d2', bv=0.01, gl=0.3, sh=0.3)
    for k in (-1, 1):
        x0 = 0.0 if k < 0 else 0.86
        S(cv, poly([(x0, 0.0), (x0 + 0.14, 0.0), (x0 + 0.14 - k * 0.04, 0.50), (x0 + 0.14, 0.80), (x0, 0.80)]), vgrad('#c8202e', '#6a0a14', 0.0, 0.8), bv=0.02, gl=0.3, sh=0.4)
    S(cv, poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.10), (0.5, 0.14), (0.0, 0.10)]), '#a8141e', bv=0.016, gl=0.3, sh=0.4)
    D(cv, rect(0.0, 0.0, 1.0, 0.03), GOLD)
    S(cv, rect(0.0, 0.76, 1.0, 0.86), '#6a4424', bv=0.01, gl=0.3, sh=0.3)
    S(cv, rect(0.0, 0.86, 1.0, 1.0), '#2a1a14', bv=0.004, sh=0)
    for x in np.arange(0.10, 0.95, 0.14):
        S(cv, rect(x - 0.008, 0.80, x + 0.008, 0.85), '#f4f0e0', bv=0.002, sh=0)
        glowdot(cv, x, 0.785, 0.010, '#ffd060', 1.0)
    s = 0.58
    P = person(cv, 0.50, 0.78, s, d=1, pose=POSE_ARMS_UP, wang=90, coat='#c8963a', legs='#7a1a20', skin=SKINS[1], head='plume', headc='#f2f2f2', cape='#8a1a20')
    px, py = P['p']
    S(cv, poly([(px - 0.06, py - 0.04), (px + 0.06, py - 0.04), (px + 0.14, py + 0.26), (px - 0.14, py + 0.26)]), vgrad('#e0b04a', '#8a5a1a', py, py + 0.26), bv=0.012, gl=0.5, sh=0.3)


@unit('desert', 'industrial', tod='noon')
def hz_maxim_gun_section(cv):
    S(cv, poly([(-0.02, 0.80), (0.30, 0.70), (0.70, 0.68), (1.02, 0.76), (1.02, 1.02), (-0.02, 1.02)]), vgrad('#d8b070', '#a07a40', 0.7, 1.0), bv=0.02, gl=0.15, sh=0.3)
    maxim(cv, 0.50, 0.80, 0.50, d=1)
    for x, d_ in ((0.18, 1), (0.84, -1)):
        P = person(cv, x, 0.86, 0.48, d=d_, pose=POSE_KNEEL, wang=90, coat='#c8b07a', legs='#a89060', skin=SKINS[1], head='topi', headc='#e8dcb8')


# dropped by the batch review (no longer a row of art_UC.tsv, 2026-11-28): the scene stays, unregistered
ICONS.pop('hz_bootleggers', None)

if __name__ == '__main__':
    run('icons_r11_uc', ICONS, 'r11_uc', procs=4)
