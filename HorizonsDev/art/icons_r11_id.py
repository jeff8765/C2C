"""Round 11 "Grandeur" - batch ID: 15 civics of live categories (Government, Rule, Power, Military, Religion,
Society, Economy), painter r11-art-e1.

Like the pack's earlier civics of these categories, one bold object on a plain ground of its own colour, copper frame.
Motifs from icons_r11_ie (padlock, gavel, bubble ...) and icons_r11_ia (clasp, sil, pointed_arch).

    python icons_r11_id.py [ids] [--procs 4]      -> art/out/r11_id/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, sil, clasp, porthole   # noqa: F401
from icons_r11_ie import padlock, gavel, seedling, waves      # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)


def forearm(cv, x0, y0, x1, y1, sleeve, skin, w=0.10, slip=False, cuff=None):
    """A forearm from (x0, y0) reaching to a hand at (x1, y1); optional white slip in the fingers."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    wx, wy = x1 - ux * w * 0.9, y1 - uy * w * 0.9
    S(cv, taper([(x0, y0), (wx, wy)], w * 1.05, w * 0.9), sleeve, bv=0.015, gl=0.3, sh=0.4)
    if cuff:
        S(cv, taper([(wx - ux * w * 0.3, wy - uy * w * 0.3), (wx, wy)], w * 0.95, w * 0.92), cuff, bv=0.006, gl=0.3, sh=0.1)
    if slip:
        sx, sy = x1 + ux * w * 0.5, y1 + uy * w * 0.5
        S(cv, rot(rect(sx - w * 0.35, sy - w * 0.22, sx + w * 0.35, sy + w * 0.22), -math.degrees(math.atan2(uy, ux)), sx, sy), '#fbfaf4', bv=0.006, gl=0.3, sh=0.3)
    S(cv, ell(x1 - ux * w * 0.3, y1 - uy * w * 0.3, w * 0.55, w * 0.55), skin, bv=0.02, gl=0.3, sh=0.3)


# ===================================================================================== GOVERNMENT
@civic_on('#2a1a10', '#6a4a30')
def hz_civic_two_party_system(cv):
    cv.over('#3a2414', lines([((x, 0.10), (x, 0.70)) for x in np.arange(0.16, 0.86, 0.14)], mw(0.008, 0.003)) * 0.6)   # wall panels
    S(cv, rect(0.10, 0.80, 0.90, 0.88), '#5a3a22', bv=0.008, gl=0.3, sh=0.35)                   # the low stage
    thin(cv, line([(0.5, 0.10), (0.5, 0.26)], mw(0.01, 0.004)), '#2a2a2a', sh=0.1)
    S(cv, union(ell(0.5, 0.30, 0.08, 0.05) * band(-9, 0.30), rect(0.42, 0.29, 0.58, 0.31)), '#3a3a3a', bv=0.01, gl=0.6, sh=0.3)    # lamp
    cv.add('#ffe8a0', blur(poly([(0.44, 0.31), (0.56, 0.31), (0.80, 0.80), (0.20, 0.80)]), 0.03) * 0.25)
    glowdot(cv, 0.5, 0.315, 0.02, '#fff2c0', 1.0)
    for k, cloth in ((-1, '#2a4ab0'), (1, '#e8862a')):
        cx = 0.5 + k * 0.22
        S(cv, rot(rect(cx - 0.14, 0.44, cx + 0.14, 0.50), k * 10, cx, 0.47), '#7a4a26', bv=0.008, gl=0.4, sh=0.4)   # slanted desk top
        S(cv, poly([(cx - 0.10, 0.50), (cx + 0.10, 0.50), (cx + 0.08, 0.80), (cx - 0.08, 0.80)]), '#8a5a30', bv=0.012, gl=0.3, sh=0.45)
        S(cv, poly([(cx - 0.11, 0.50), (cx + 0.11, 0.50), (cx + 0.10, 0.66), (cx, 0.70), (cx - 0.10, 0.66)]), vgrad(lighten(cloth, 0.15), darken(cloth, 0.2), 0.5, 0.7), bv=0.012, gl=0.3, sh=0.3)
        D(cv, rect(cx - 0.11, 0.53, cx + 0.11, 0.545), GOLD)


@civic_on('#14204a', '#4a6ab0')
def hz_civic_social_democracy(cv):
    S(cv, poly([(0.08, 0.50), (0.50, 0.18), (0.92, 0.50), (0.84, 0.54), (0.50, 0.28), (0.16, 0.54)]), vgrad('#e0644a', '#9a2e1e', 0.18, 0.54), bv=0.025, gl=0.4, sh=0.5)
    cv.over('#7a2010', lines([((0.5 - 0.42 * t, 0.18 + 0.32 * t), (0.5 - 0.34 * t, 0.28 + 0.26 * t)) for t in np.linspace(0.2, 0.9, 5)] +
                             [((0.5 + 0.42 * t, 0.18 + 0.32 * t), (0.5 + 0.34 * t, 0.28 + 0.26 * t)) for t in np.linspace(0.2, 0.9, 5)], mw(0.008, 0.003)) * 0.6)
    cv.add('#ffe8b0', blur(ell(0.5, 0.62, 0.30, 0.20), 0.05) * 0.3)
    S(cv, rect(0.14, 0.86, 0.86, 0.88), '#2a3a6a', bv=0.004, sh=0.2)
    person(cv, 0.24, 0.87, 0.40, d=1, pose='stand', coat='#c84a3a', legs='#3a3a4a', head='hair', headc='#5a3a1a', skin=SKINS[0])        # parent
    person(cv, 0.36, 0.87, 0.22, d=1, pose='hold', coat='#e8b040', legs='#3a4a6a', head='hair', skin=SKINS[0])                           # child
    person(cv, 0.54, 0.87, 0.42, d=1, pose='stand', coat='#3a5a8a', legs='#2a3a5a', head='cap', headc='#4a4a50', skin=SKINS[2])          # worker
    person(cv, 0.76, 0.87, 0.38, d=-1, pose='hold', coat='#6a5a4a', legs='#4a4038', head='hair', headc='#e8e8e8', skin=SKINS[1], weapon_='staff')   # elder


# ===================================================================================== RULE
@civic_on('#06102a', '#1a3a7a')
def hz_civic_digital_residency(cv):
    cd = rot(rrect(0.14, 0.46, 0.80, 0.84, 0.04), 8, 0.47, 0.65)
    S(cv, cd, vgrad('#d8ecf8', '#8ab0d0', 0.46, 0.84), bv=0.02, gl=0.6, sh=0.5)
    cv.over('#5a7a9a', rot(lines([((0.46, 0.62), (0.72, 0.62)), ((0.46, 0.68), (0.66, 0.68)), ((0.46, 0.74), (0.70, 0.74))], mw(0.01, 0.004)), 8, 0.47, 0.65) * 0.7)
    S(cv, rot(rrect(0.22, 0.58, 0.36, 0.70, 0.015), 8, 0.47, 0.65), vgrad('#ffe08a', '#b8862a', 0.58, 0.70), bv=0.012, gl=0.9, sh=0.3)    # the chip
    D(cv, rot(lines([((0.29, 0.58), (0.29, 0.70)), ((0.22, 0.64), (0.36, 0.64))], mw(0.008, 0.003)), 8, 0.47, 0.65), '#8a6a1a')
    gx, gy, r = 0.36, 0.30, 0.15
    cv.add('#40d8ff', blur(poly([(0.27, 0.62), (0.31, 0.62), (gx + 0.06, gy + r), (gx - 0.06, gy + r)]), 0.02) * 0.35)
    wm = union(ring(gx, gy, r, r, mw(0.012, 0.005)), ring(gx, gy, r * 0.45, r, mw(0.01, 0.004)),
               line([(gx, gy - r), (gx, gy + r)], mw(0.01, 0.004)), ring(gx, gy, r, r * 0.35, mw(0.01, 0.004)), line([(gx - r, gy), (gx + r, gy)], mw(0.01, 0.004)))
    cv.glow(wm, '#40d8ff', 0.03, 0.9)
    cv.over('#c8f4ff', wm)


@civic_on('#140806', '#4a2018')
def hz_civic_self_governing_colonies(cv):
    porthole(cv, cx=0.5, cy=0.5, r=0.37, top='#0a0a14', bottom='#1a0e0a', n=18)
    cv.over(vgrad('#b8583a', '#6a2a18', 0.60, 0.88), ell(0.5, 0.5, 0.37) * band(0.60, 1.0))
    K.dome_hab(cv, 0.50, 0.64, 0.42)
    sc = rot(rect(0.20, 0.70, 0.72, 0.80), -6, 0.46, 0.75)                                    # the rolled charter
    S(cv, sc, vgrad('#f6e8c8', '#c8b088', 0.70, 0.80), bv=0.02, gl=0.4, sh=0.5)
    for x in (0.20, 0.72):
        S(cv, rot(ell(x, 0.75, 0.025, 0.055), -6, 0.46, 0.75), '#e0cca0', bv=0.012, gl=0.4, sh=0.3)
    S(cv, union(ell(0.52, 0.82, 0.05), ell(0.48, 0.86, 0.015)), rgrad(0.5, 0.80, 0.06, '#e8483a', '#8a1010'), bv=0.02, gl=0.6, sh=0.4)


# ===================================================================================== POWER
@civic_on('#06302e', '#2a8a80')
def hz_civic_universal_suffrage(cv):
    S(cv, rect(0.28, 0.56, 0.72, 0.86), vgrad('#b8804a', '#7a4a24', 0.56, 0.86), bv=0.015, gl=0.3, sh=0.5)     # the ballot box
    S(cv, poly([(0.28, 0.56), (0.72, 0.56), (0.66, 0.48), (0.34, 0.48)]), '#c8925a', bv=0.01, gl=0.3, sh=0)
    D(cv, poly([(0.42, 0.53), (0.58, 0.53), (0.57, 0.51), (0.43, 0.51)]), '#1a0e06', depth=-1)
    D(cv, rect(0.28, 0.62, 0.72, 0.64), '#6a3a18')
    for (x0, y0, x1, y1, sl, sk) in ((0.08, 0.50, 0.34, 0.38, '#c84a3a', SKINS[0]), (0.92, 0.50, 0.66, 0.38, '#3a6aa8', SKINS[4]),
                                     (0.20, 0.10, 0.40, 0.28, '#e8b040', SKINS[2]), (0.80, 0.10, 0.60, 0.28, '#5a8a4a', SKINS[1])):
        forearm(cv, x0, y0, x1, y1, sl, sk, w=0.10, slip=True, cuff=None)          # art fix pass: no lumpy cuffs over the slips
    S(cv, rect(0.47, 0.34, 0.53, 0.50), '#fbfaf4', bv=0.006, gl=0.3, sh=0.35)                 # a slip going into the slot


@civic_on('#0e2a16', '#3a7a4a')
def hz_civic_tripartism(cv):
    # art fix pass (the three arms read as a propeller): the three-legged stool - government, employers and workers
    # each one leg, the seat stands only on all three (legs in the three colours of the old picture's sleeves)
    S(cv, ell(0.5, 0.86, 0.30, 0.05), '#082010', bv=0.004, sh=0, ol=0)
    for (bx, by, tx, col) in ((0.22, 0.86, 0.38, '#3a6ab0'), (0.78, 0.86, 0.62, '#8a8e94'), (0.50, 0.92, 0.50, '#24242c')):
        S(cv, taper([(tx, 0.44), (bx, by)], 0.075, 0.055), vgrad(lighten(col, 0.25), darken(col, 0.2), 0.44, by), bv=0.012, gl=0.5, sh=0.45)
    S(cv, union(ell(0.5, 0.40, 0.34, 0.09), rect(0.16, 0.40, 0.84, 0.46), ell(0.5, 0.46, 0.34, 0.09) * band(0.46, 9)), vgrad('#c8904a', '#6a4220', 0.30, 0.56), bv=0.02, gl=0.5, sh=0.45)
    S(cv, ell(0.5, 0.40, 0.32, 0.08), vgrad('#e8b06a', '#a8743a', 0.32, 0.48), bv=0.012, gl=0.6, sh=0.1)
    cv.over('#7a4a20', ring(0.5, 0.40, 0.20, 0.05, mw(0.006, 0.0025)) * 0.5)
    S(cv, ring(0.5, 0.66, 0.18, 0.035, mw(0.016, 0.006)), '#c8a040', bv=0.004, gl=0.7, sh=0.3)          # the stretcher ring binding the legs


@civic_on('#24142e', '#6a4a8a')
def hz_civic_constitutional_court(cv):
    stone = '#d8d0c0'
    arch = sub(union(rect(0.14, 0.24, 0.86, 0.88), ell(0.5, 0.24, 0.36, 0.20) * band(-9, 0.24)), union(rect(0.22, 0.28, 0.78, 0.90), ell(0.5, 0.28, 0.28, 0.16) * band(-9, 0.28)))
    S(cv, arch, vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.04, 0.88), bv=0.02, gl=0.3, sh=0.45)
    D(cv, union(*[rot(rect(0.495, 0.03, 0.505, 0.09), a, 0.5, 0.24) for a in range(-60, 61, 30)]), darken(stone, 0.25))
    S(cv, poly([(0.30, 0.62), (0.70, 0.62), (0.64, 0.88), (0.36, 0.88)]), vgrad('#c8c0b0', '#8a8478', 0.62, 0.88), bv=0.012, gl=0.3, sh=0.4)   # lectern
    book(cv, 0.5, 0.54, 0.40, cover='#9a1a22', open_=True)
    gavel(cv, 0.52, 0.46, 0.34, ang=-25)


# ===================================================================================== MILITARY
@civic_on('#3a0810', '#8a1a2a')
def hz_civic_condottieri(cv):
    ct = rot(rect(0.18, 0.18, 0.70, 0.74), -6, 0.44, 0.46)
    S(cv, ct, vgrad('#f8eed4', '#d8c49a', 0.18, 0.74), bv=0.01, gl=0.2, sh=0.5)
    cv.over('#5a4030', rot(lines([((0.24, y), (0.62 - 0.1 * (i % 3 == 2), y)) for i, y in enumerate(np.arange(0.26, 0.62, 0.045))], mw(0.008, 0.003)), -6, 0.44, 0.46) * 0.6)
    S(cv, line([(0.40, 0.72), (0.38, 0.80)], mw(0.014, 0.006)), '#c8a040', bv=0.004, sh=0.2)
    S(cv, ell(0.38, 0.84, 0.07), rgrad(0.36, 0.82, 0.08, '#e8483a', '#8a1010'), bv=0.02, gl=0.6, sh=0.4)
    sword(cv, 0.52, 0.48, 0.80, ang=-45)
    coins(cv, 0.76, 0.66, 0.26, n=4)


@civic_on('#a8a49a', '#f4f2ea')
def hz_civic_reserve_system(cv):
    cv.over('#d8d4ca', lines([((0.10, y), (0.90, y)) for y in np.arange(0.18, 0.86, 0.12)], mw(0.006, 0.0025)) * 0.3)
    for x in (0.26, 0.64, 0.82):                                                                # wall pegs
        S(cv, ell(x, 0.40 if x < 0.8 else 0.28, 0.022), '#6a4022', bv=0.008, gl=0.4, sh=0.4)
    # the bolt-action rifle across two pegs
    S(cv, taper([(0.12, 0.42), (0.34, 0.385)], 0.07, 0.04), '#7a4a24', bv=0.008, gl=0.4, sh=0.45)
    S(cv, line([(0.34, 0.385), (0.88, 0.35)], 0.024), '#3a3a40', bv=0.004, gl=0.6, sh=0.45)
    S(cv, line([(0.34, 0.39), (0.62, 0.375)], 0.036), '#8a5a2e', bv=0.006, gl=0.4, sh=0.3)
    D(cv, line([(0.40, 0.37), (0.43, 0.34)], mw(0.012, 0.005)), '#2a2a2e')
    # the field cap on the third peg, the call-up notice pinned beside it
    S(cv, union(rrect(0.74, 0.26, 0.90, 0.34, 0.03), ell(0.82, 0.34, 0.09, 0.025)), '#6a6e5a', bv=0.012, gl=0.3, sh=0.4)
    nt = rect(0.40, 0.50, 0.70, 0.84)
    S(cv, nt, '#f8f4e4', bv=0.006, gl=0.2, sh=0.45)
    S(cv, rect(0.43, 0.54, 0.67, 0.58), '#2a2a2a', bv=0.003, sh=0)
    cv.over('#4a4a4a', lines([((0.43, y), (0.67 - 0.06 * (i % 2), y)) for i, y in enumerate(np.arange(0.63, 0.80, 0.035))], mw(0.008, 0.003)) * 0.7)
    S(cv, ell(0.55, 0.52, 0.012), '#c8302a', bv=0.004, gl=0.6, sh=0.3)
    S(cv, rect(0.10, 0.86, 0.90, 0.90), '#8a6a44', bv=0.006, sh=0.3)                             # the table edge


# ===================================================================================== RELIGION
@civic_on('#0e1a3a', '#3a5a9a')
def hz_civic_civil_religion(cv):
    for x in (0.22, 0.78):                                                                      # two plain columns
        S(cv, rect(x - 0.04, 0.22, x + 0.04, 0.70), vgrad('#e8e4dc', '#9a968c', 0.22, 0.7), bv=0.012, gl=0.3, sh=0.35)
        S(cv, rect(x - 0.06, 0.18, x + 0.06, 0.22), '#e8e4dc', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(0.30, 0.58, 0.70, 0.84), vgrad('#b8b4ac', '#6a6862', 0.58, 0.84), bv=0.015, gl=0.2, sh=0.5)   # the altar
    S(cv, rect(0.27, 0.54, 0.73, 0.60), '#c8c4bc', bv=0.01, gl=0.3, sh=0.3)
    D(cv, rect(0.36, 0.64, 0.64, 0.78), '#8a8880', depth=-1)
    flame(cv, 0.5, 0.38, 0.32)
    laurel(cv, 0.5, 0.72, 0.20, col='#7aa84a')


@civic_on('#3a1a4a', '#f0905a')
def hz_civic_liberation_theology(cv):
    S(cv, ell(0.5, 1.02, 0.56, 0.40) * band(0.62, 9), vgrad('#7a5a4a', '#3a2a2a', 0.62, 0.92), bv=0.02, gl=0.1, sh=0.3)   # the hillside
    S(cv, rect(0.47, 0.16, 0.53, 0.66), vgrad('#a87a4a', '#6a4a2a', 0.16, 0.66), bv=0.01, gl=0.3, sh=0.45)   # the wooden cross
    S(cv, rect(0.36, 0.26, 0.64, 0.31), '#9a6e42', bv=0.01, gl=0.3, sh=0.4)
    rng = cv.rng
    for i, (x, y, w) in enumerate(((0.18, 0.76, 0.14), (0.32, 0.80, 0.12), (0.62, 0.78, 0.13), (0.78, 0.74, 0.12), (0.46, 0.84, 0.14), (0.70, 0.86, 0.12), (0.24, 0.88, 0.12))):
        S(cv, rect(x - w / 2, y - 0.05, x + w / 2, y + 0.03), ('#c8a888', '#d8b89a', '#a88a6a')[i % 3], bv=0.006, gl=0.2, sh=0.35)
        S(cv, poly([(x - w / 2 - 0.01, y - 0.05), (x + w / 2 + 0.01, y - 0.07), (x + w / 2 + 0.01, y - 0.04), (x - w / 2 - 0.01, y - 0.03)]), ('#a8b0b8', '#b85a3a', '#8a9098')[i % 3], bv=0.006, gl=0.6, sh=0.2)
        if i % 2 == 0:
            D(cv, rect(x - 0.015, y - 0.025, x + 0.015, y + 0.005), '#ffd870')


# ===================================================================================== SOCIETY
@civic_on('#1a4a8a', '#8ac8f0')
def hz_civic_civic_nationalism(cv):
    bn = poly([(0.10, 0.30), (0.30, 0.24), (0.50, 0.30), (0.70, 0.24), (0.90, 0.30), (0.90, 0.48), (0.70, 0.42), (0.50, 0.48), (0.30, 0.42), (0.10, 0.48)])
    S(cv, bn, vgrad('#f8f2e2', '#d8ccb0', 0.24, 0.48), bv=0.02, gl=0.3, sh=0.5)                # one plain banner, no emblem
    D(cv, union(*[line([(x0, y0), (x1, y1)], mw(0.016, 0.006)) for (x0, y0, x1, y1) in ((0.10, 0.45, 0.30, 0.39), (0.30, 0.39, 0.50, 0.45), (0.50, 0.45, 0.70, 0.39), (0.70, 0.39, 0.90, 0.45))]), '#c8402a')
    for i, (x, sk, sl) in enumerate(zip(np.linspace(0.18, 0.82, 6), (SKINS[0], SKINS[3], SKINS[1], SKINS[4], SKINS[2], SKINS[0]),
                                        ('#3a5a8a', '#c8a040', '#5a8a4a', '#8a3a3a', '#6a5a8a', '#3a7a8a'))):
        top = 0.44 + 0.02 * (i % 2)
        S(cv, taper([(x + (0.02 if i % 2 else -0.02), 0.74), (x, top + 0.08)], 0.075, 0.065), sl, bv=0.012, gl=0.3, sh=0.4)
        S(cv, ell(x, top + 0.04, 0.045, 0.06), sk, bv=0.015, gl=0.3, sh=0.3)
    for i, x in enumerate(np.linspace(0.14, 0.86, 7)):                                        # the crowd below, seen from behind
        S(cv, ell(x, 0.94, 0.075, 0.09), ('#2a3a5a', '#4a3a2a', '#3a4a3a', '#5a2a2a', '#3a3a4a', '#2a4a4a', '#4a2a3a')[i], bv=0.02, gl=0.2, sh=0.4)
        S(cv, ell(x, 0.80, 0.042, 0.05), ('#2a1e16', '#1a1410', '#5a3a1a', '#2a1e16', '#8a6a3a', '#1a1410', '#3a2a1a')[i], bv=0.015, gl=0.3, sh=0.3)


@civic_on('#5a3a10', '#d8a050')
def hz_civic_free_press(cv):
    oak = '#5a3a1e'
    S(cv, rect(0.10, 0.84, 0.90, 0.88), '#3a2a1a', bv=0.004, sh=0.2)                           # floor
    for x in (0.20, 0.56):
        S(cv, rect(x, 0.16, x + 0.07, 0.84), vgrad(lighten(oak, 0.15), darken(oak, 0.2), 0.16, 0.84), bv=0.01, gl=0.3, sh=0.45)
    S(cv, rect(0.16, 0.14, 0.67, 0.22), oak, bv=0.01, gl=0.3, sh=0.45)                         # head
    S(cv, rect(0.40, 0.22, 0.44, 0.40), '#8a8a90', bv=0.006, gl=0.7, sh=0.3)                    # screw
    cv.over('#4a4a50', lines([((0.40, y), (0.44, y + 0.012)) for y in np.arange(0.24, 0.38, 0.025)], mw(0.006, 0.0025)))
    S(cv, line([(0.42, 0.30), (0.62, 0.36), (0.70, 0.34)], mw(0.016, 0.007)), '#6a6a72', bv=0.004, gl=0.6, sh=0.35)   # the bar
    S(cv, rect(0.30, 0.40, 0.54, 0.46), '#7a7a80', bv=0.008, gl=0.5, sh=0.3)                    # platen
    S(cv, rect(0.12, 0.54, 0.82, 0.60), oak, bv=0.01, gl=0.3, sh=0.4)                           # bed
    sheet = poly([(0.60, 0.54), (0.78, 0.54)] + bez((0.78, 0.54), (0.90, 0.46), (0.86, 0.28), 10) + bez((0.74, 0.28), (0.80, 0.44), (0.60, 0.50), 10))
    S(cv, sheet, '#fbfaf4', bv=0.01, gl=0.3, sh=0.5)
    cv.over('#2a2a2a', lines([((0.72 + 0.01 * i, 0.34 + i * 0.03), (0.84 - 0.01 * i, 0.32 + i * 0.03)) for i in range(5)], mw(0.008, 0.003)) * sheet * 0.75)
    padlock(cv, 0.80, 0.72, 0.20, body='#7a4a2a', shackle='#8a6a4a', broken=True)


# ===================================================================================== ECONOMY
@civic_on('#6a5030', '#e0c890')
def hz_civic_just_weights(cv):
    bz = '#b8863a'
    S(cv, rect(0.48, 0.14, 0.52, 0.58), bz, bv=0.008, gl=0.6, sh=0.4)                          # the post
    S(cv, union(rect(0.18, 0.20, 0.82, 0.24), ell(0.5, 0.22, 0.04)), bz, bv=0.01, gl=0.7, sh=0.4)   # the level beam
    S(cv, poly([(0.47, 0.20), (0.5, 0.12), (0.53, 0.20)]), '#6a9a7a', bv=0.006, gl=0.5, sh=0.2)   # the pointer, upright
    for x in (0.22, 0.78):
        cv.over('#6a4a1e', lines([((x, 0.24), (x - 0.08, 0.44)), ((x, 0.24), (x + 0.08, 0.44))], mw(0.008, 0.003)))
        S(cv, ell(x, 0.45, 0.11, 0.035), vgrad('#d8a850', '#7a5a20', 0.42, 0.49), bv=0.012, gl=0.7, sh=0.4)
    S(cv, rect(0.34, 0.56, 0.66, 0.60), bz, bv=0.008, gl=0.5, sh=0.3)
    S(cv, rect(0.12, 0.80, 0.88, 0.88), vgrad('#c8bca8', '#8a8070', 0.80, 0.88), bv=0.01, gl=0.2, sh=0.4)   # the stone counter
    for i, (x, w, h) in enumerate(((0.22, 0.13, 0.14), (0.40, 0.11, 0.115), (0.56, 0.09, 0.09), (0.70, 0.07, 0.07), (0.81, 0.05, 0.05))):
        m = union(rect(x - w / 2, 0.80 - h, x + w / 2, 0.80), ell(x, 0.80 - h, w / 2, w * 0.18))
        S(cv, m, vgrad('#d8a850', '#6a8a6a', 0.80 - h, 0.80), bv=0.012, gl=0.7, sh=0.45)
        S(cv, rect(x - w * 0.15, 0.80 - h - w * 0.28, x + w * 0.15, 0.80 - h), '#c89a48', bv=0.004, gl=0.7, sh=0.2)
        D(cv, ell(x, 0.80 - h * 0.5, w * 0.16), '#7a5a20', depth=-1)                              # the stamp


@civic_on('#141a20', '#3a4654')
def hz_civic_market_design(cv):
    cols = ('#e8483a', '#f0b030', '#4ac060', '#3a9ae8', '#b060e0')
    L = [(0.24, 0.20 + i * 0.13) for i in range(5)]
    Rr = [(0.76, 0.20 + i * 0.13) for i in range(5)]
    pairs = (3, 0, 4, 1, 2)
    lm = lines([(L[i], Rr[j]) for i, j in enumerate(pairs)], mw(0.012, 0.005))
    cv.glow(lm, '#ffffff', 0.015, 0.3)
    cv.over('#e8ecf2', lm * 0.9)
    for i, j in enumerate(pairs):
        S(cv, ell(*L[i], 0.05), cols[i], bv=0.015, gl=0.7, sh=0.4)
        S(cv, ell(*Rr[j], 0.05), cols[i], bv=0.015, gl=0.7, sh=0.4)
    gavel(cv, 0.5, 0.80, 0.22, ang=-15, block=True)


if __name__ == '__main__':
    run('icons_r11_id', ICONS, 'r11_id', procs=4)
