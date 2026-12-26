"""Round 14 "Cavalcade" - batch ZN (infill F6, Nanotech / Transhuman): 16 ordinary-building button icons of
content/r14/staging/ZN/_work/art_ZN.tsv - 5 on Earth, 11 in space (cislunar / solar-system cities: habitat interiors
with a window of black sky, the Moon for the landing beacons, open orbit for the tank farm). Painter r14-art-f2,
2026-12-05. No splashes.

    python icons_r14_zn.py [ids] --procs 4          -> out/r14_zn/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_ph import truss                                    # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
NANO, TRANS = 'nanotech', 'transhuman'


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def porthole(cv, cx, cy, r, rim='#c8ccd4', body=None):
    """A round window onto black space (stars; optionally a world)."""
    S(cv, ell(cx, cy, r * 1.18), rim, bv=0.01, gl=0.7, sh=0.35)
    m = ell(cx, cy, r)
    cv.over('#04060e', m)
    rng = cv.rng
    for _ in range(int(40 * r / 0.1)):
        x, y = cx + r * (2 * rng.random() - 1), cy + r * (2 * rng.random() - 1)
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * m * (0.5 + 0.5 * rng.random()))
    if body:
        K.planet(cv, cx + r * 0.45, cy + r * 0.5, r * 0.6, body)
    D(cv, ring(cx, cy, r, r, mw(0.01, 0.004)), darken(rim, 0.3), ol=0.2)


def strip_window(cv, x0, y0, x1, y1, frame='#d8dce2'):
    """A long window of black space with stars."""
    S(cv, rect(x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02), frame, bv=0.008, gl=0.5, sh=0.3)
    m = rect(x0, y0, x1, y1)
    cv.over('#04060e', m)
    rng = cv.rng
    for _ in range(int(120 * (x1 - x0) * (y1 - y0) / 0.05)):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * m * (0.4 + 0.6 * rng.random()))
    return m


def robot_arm(cv, base, pts, w=0.03, col='#e8ecf0', joint='#5a626c'):
    """A slim jointed arm from base through pts (the last point = the tool tip)."""
    P = [base] + list(pts)
    for a, b in zip(P[:-1], P[1:]):
        S(cv, line([a, b], w), col, bv=0.006, gl=0.8, sh=0.3)
    for p in P[:-1]:
        S(cv, ell(p[0], p[1], w * 0.75), joint, bv=0.006, gl=0.7, sh=0.15)
    x, y = P[-1]
    S(cv, poly([(x - w * 0.4, y - w * 0.3), (x + w * 0.4, y - w * 0.3), (x, y + w * 0.9)]), '#9aa2ac', bv=0.003, gl=0.8, sh=0.1)


def tube(cv, x, top, base, w, fill, glass='#e8f6f4', bands=None):
    """An upright clear tube with a liquid (or layered) filling."""
    m = rrect(x - w / 2, top, x + w / 2, base, w * 0.45)
    if bands:
        n = len(bands)
        for i, c in enumerate(bands):
            cv.over(c, m * rect(x - w, top + (base - top) * i / n, x + w, top + (base - top) * (i + 1) / n))
    else:
        cv.over(fill, m)
    edge = np.clip(m - rrect(x - w / 2 + mw(0.010, 0.004), top + mw(0.010, 0.004), x + w / 2 - mw(0.010, 0.004), base - mw(0.010, 0.004), w * 0.4), 0, 1)
    S(cv, edge, glass, bv=0.003, gl=0.9, sh=0.3, ol=0.5)
    cv.add('#ffffff', line([(x - w * 0.22, top + w * 0.5), (x - w * 0.22, base - w * 0.5)], mw(0.008, 0.003)) * 0.7)


def mask_face(cv, P, s, col='#bfe0f0'):
    hx, hy = P['h']
    S(cv, ell(hx + s * 0.03, hy + s * 0.025, s * 0.05, s * 0.03), col, bv=0.004, gl=0.4, sh=0, ol=0.4)


# ===================================================================================== Earth (5)
@building(NANO, 'interior')
def hz_key_management_vault(cv):
    room(cv, '#4a525c', '#2a3038', fy=0.84, light=0.15)
    S(cv, rect(0.30, 0.10, 0.94, 0.86), '#7a828c', bv=0.02, gl=0.4, sh=0.4)                # the vault wall + doorway
    D(cv, rect(0.40, 0.18, 0.88, 0.80), '#0c1014', depth=-1)
    for r_ in range(5):                                                                    # rows of slim black modules, green lights
        for c in range(7):
            x, y = 0.43 + c * 0.065, 0.21 + r_ * 0.115
            S(cv, rect(x, y, x + 0.05, y + 0.10), '#1e2226', bv=0.004, gl=0.5, sh=0.1, ol=0.4)
            cv.add('#3aff6a', ell(x + 0.025, y + 0.02, 0.008) * (0.9 if (r_ + c) % 3 else 0.4))
    cv.glow(rect(0.43, 0.21, 0.88, 0.78), '#3aff6a', 0.02, 0.15)
    door = ell(0.24, 0.48, 0.16, 0.38)                                                     # the heavy round door, swung open
    S(cv, door, hgrad('#d8dee4', '#5a626c', 0.08, 0.40), bv=0.03, gl=0.8, sh=0.5)
    S(cv, ring(0.24, 0.48, 0.12, 0.29, mw(0.014, 0.006)), '#8a929c', bv=0.006, gl=0.7, sh=0)
    for k in range(8):
        a = k * math.pi / 4
        S(cv, ell(0.24 + 0.14 * math.cos(a), 0.48 + 0.34 * math.sin(a), 0.016, 0.024), '#c8ced6', bv=0.004, gl=0.9, sh=0.2)
    S(cv, ell(0.24, 0.48, 0.05, 0.10), '#9aa2ac', bv=0.008, gl=0.8, sh=0.3)                # wheel hub + spokes
    thin(cv, lines([((0.24, 0.48), (0.24 + 0.07 * math.cos(a), 0.48 + 0.16 * math.sin(a))) for a in (0, 2.1, 4.2)], mw(0.012, 0.005)), '#6a727c', sh=0.2)
    S(cv, rect(0.36, 0.30, 0.42, 0.40), '#5a626c', bv=0.004, sh=0.3)                       # hinge


@building(NANO, 'lab')
def hz_ancient_dna_clean_lab(cv):
    room(cv, '#f4f8fa', '#c8d8e4', fy=0.78, light=0.1)
    cv.add('#bfdfff', band(-1, 2) * 0.08)
    S(cv, rect(0.36, 0.14, 0.96, 0.84), '#e8eef2', bv=0.014, gl=0.5, sh=0.4)               # the hood
    D(cv, rect(0.40, 0.20, 0.92, 0.62), '#dfeef8', depth=-1)
    cv.add('#ffffff', blur(rect(0.42, 0.20, 0.90, 0.24), 0.02) * 0.8)
    S(cv, rect(0.38, 0.40, 0.94, 0.43), '#c8d4dc', bv=0.004, gl=0.7, sh=0.3)              # raised glass sash edge
    cv.add('#ffffff', poly([(0.70, 0.20), (0.76, 0.20), (0.66, 0.40), (0.60, 0.40)]) * 0.25)
    S(cv, rect(0.36, 0.62, 0.96, 0.66), '#c8d0d8', bv=0.004, gl=0.5, sh=0.3)
    P = figure(cv, 0.30, 0.96, 0.78, d=1, pose='hold', coat='#f8fafc', legs='#eef2f6', hat='hood', hatc='#f4f8fa')
    mask_face(cv, P, 0.78)
    S(cv, ell(P['h'][0] + 0.035, P['h'][1] - 0.02, 0.04, 0.015), '#6ab0e0', bv=0.004, gl=0.9, sh=0, ol=0.4)   # goggles
    hx, hy = P['a1'][1]
    S(cv, rot(union(ell(hx + 0.05, hy - 0.03, 0.025), rect(hx + 0.05, hy - 0.045, hx + 0.15, hy - 0.015), ell(hx + 0.15, hy - 0.03, 0.022)), 20, hx + 0.1, hy - 0.03),
      '#9a6a3a', bv=0.008, gl=0.4, sh=0.3)                                                # the brown bone fragment
    S(cv, ell(hx, hy, 0.03), '#bfdcf0', bv=0.006, gl=0.5, sh=0.1)                          # gloved hand


@building(NANO, 'interior')
def hz_sediment_core_dna_store(cv):
    room(cv, '#c8dcec', '#8aa0b4', fy=0.86, light=0.15)
    cv.add('#ffffff', noise(cv.rng, 20, 2) * 0.25)                                        # frost
    for x in (0.06, 0.94):
        S(cv, rect(x - 0.018, 0.06, x + 0.018, 0.94), '#9aa4ae', bv=0.004, gl=0.6, sh=0.3)
    layers = [('#7a5a3a', '#8a8a86', '#5a4030', '#a8a49a', '#6a4a30', '#4a4a48'), ('#8a6a44', '#6a6a66', '#a88a5a', '#5a4434', '#9a9890', '#7a5a3a')]
    for r_ in range(4):                                                                    # long clear core tubes in racks
        y = 0.18 + r_ * 0.20
        S(cv, rect(0.04, y + 0.07, 0.96, y + 0.09), '#a8b2bc', bv=0.004, gl=0.6, sh=0.35)
        for k in range(2):
            yy = y + k * 0.06 - 0.03
            L = layers[(r_ + k) % 2]
            m = rrect(0.10, yy - 0.025, 0.90, yy + 0.025, 0.02)
            xs = np.cumsum([0.0] + [0.08 + 0.08 * ((i * 7 + r_ + k) % 3) / 2 for i in range(12)])
            for i in range(12):
                cv.over(L[i % 6], m * rect(0.10 + xs[i], 0, 0.10 + xs[i + 1], 1))
            S(cv, np.clip(m - rrect(0.105, yy - 0.02, 0.895, yy + 0.02, 0.016), 0, 1), '#eef6fa', bv=0.003, gl=0.95, sh=0.3, ol=0.5)
            cv.add('#ffffff', line([(0.12, yy - 0.012), (0.86, yy - 0.012)], mw(0.006, 0.002)) * 0.6)
            S(cv, rect(0.88, yy - 0.028, 0.92, yy + 0.028), '#d84a2a' if k else '#2a6ae8', bv=0.004, gl=0.6, sh=0.2)
    cv.over('#ffffff', blur(band(0.0, 0.05), 0.02) * 0.6)


@building(NANO, 'lab')
def hz_remote_surgery_theatre(cv):
    room(cv, '#7ab89a', '#4a7a6a', fy=0.70, light=0.15)
    S(cv, rect(0.56, 0.06, 0.94, 0.34), '#2a2e34', bv=0.01, gl=0.5, sh=0.4)                # screen: the distant surgeon's hands
    D(cv, rect(0.58, 0.08, 0.92, 0.32), '#1a4a5a')
    for x, a in ((0.68, 15), (0.82, -15)):
        hand(cv, x, 0.22, 0.14, skin='#bfe0f0')
    for x in (0.18, 0.42):                                                                 # round operating lamps
        thin(cv, line([(x, 0.0), (x, 0.08)], mw(0.012, 0.005)), '#c8ccd2', sh=0)
        S(cv, ell(x, 0.12, 0.11, 0.05), '#e8ecf0', bv=0.012, gl=0.7, sh=0.35)
        D(cv, ell(x, 0.13, 0.08, 0.03), '#fffbe8', gl=0.9)
        cv.glow(ell(x, 0.14, 0.08, 0.03), '#ffffff', 0.05, 0.6)
    cv.add('#ffffff', blur(ell(0.42, 0.66, 0.34, 0.12), 0.05) * 0.4)
    S(cv, rect(0.10, 0.64, 0.80, 0.72), '#f4f8f8', bv=0.012, gl=0.6, sh=0.4)               # the bright table
    S(cv, rect(0.12, 0.60, 0.78, 0.66), '#5aa08a', bv=0.012, gl=0.3, sh=0.2)               # green drape
    S(cv, rect(0.40, 0.72, 0.50, 0.92), '#c8ccd2', bv=0.006, gl=0.6, sh=0.35)
    robot_arm(cv, (0.06, 0.40), [(0.20, 0.30), (0.30, 0.54)], w=0.028)
    robot_arm(cv, (0.92, 0.46), [(0.74, 0.40), (0.56, 0.56)], w=0.028)
    robot_arm(cv, (0.48, 0.24), [(0.38, 0.36), (0.44, 0.56)], w=0.026)


@building(TRANS, 'river', tod='day', ground='#5a9a48')
def hz_gene_drive_monitoring_station(cv):
    cv.over(vgrad('#7ab8c8', '#3a7a8a', 0.74, 1.0), blur(poly([(-0.1, 0.80), (0.40, 0.76), (0.66, 0.84), (0.50, 1.02), (-0.1, 1.02)]), 0.01) * 0.85)   # wetland pools
    rng = cv.rng
    segs = []
    for _ in range(60):                                                                    # reeds
        x, y = -0.05 + 1.1 * rng.random(), 0.74 + 0.24 * rng.random()
        segs.append(((x, y), (x + 0.02 * (rng.random() - 0.5), y - 0.05 - 0.06 * rng.random())))
    cv.over('#3a7a2a', lines(segs, mw(0.006, 0.0025)))
    house(cv, 0.24, 0.74, 0.30, 0.18, wall='#e8e4d8', roof='shed', roofc='#6a7a5a', rh=0.05, windows='rows', door=True)   # small field hut
    thin(cv, line([(0.56, 0.86), (0.56, 0.38)], mw(0.014, 0.005)), '#6a6e74', sh=0.25)     # white insect trap on a pole
    S(cv, rrect(0.50, 0.26, 0.62, 0.40, 0.02), '#f8f8f4', bv=0.012, gl=0.6, sh=0.4)
    S(cv, poly([(0.48, 0.42), (0.64, 0.42), (0.58, 0.48), (0.54, 0.48)]), '#f4f4f0', bv=0.006, gl=0.5, sh=0.3)
    D(cv, rect(0.52, 0.30, 0.60, 0.33), '#3a3a3a')
    P = figure(cv, 0.80, 0.94, 0.52, d=-1, pose='raise', coat='#3a6a8a', legs='#2a3a4a', hat='cap', hatc='#e8c040')
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.012, hy - 0.09, hx + 0.012, hy + 0.0, 0.01), '#f4f8f8', bv=0.004, gl=0.9, sh=0.2)   # amber sample tube
    S(cv, rect(hx - 0.010, hy - 0.05, hx + 0.010, hy - 0.004), '#e8a020', bv=0.002, gl=0.6, sh=0, ol=0.2)
    cv.glow(rect(hx - 0.01, hy - 0.06, hx + 0.01, hy), '#ffc040', 0.02, 0.5)


# ===================================================================================== space (11)
@building(NANO, 'habitat')
def hz_community_land_trust(cv):
    floor_y = lambda x: 0.84 - 2.6 * (x - 0.5) ** 2                                       # noqa: E731  the habitat floor curving up
    cv.over(vgrad('#9ac87a', '#5a9a48', 0.30, 1.0), np.clip((YN - floor_y(XN)) * 80, 0, 1))
    top_y = lambda x: 0.10 + 1.2 * (x - 0.5) ** 2                                         # noqa: E731  the far side of the cylinder overhead
    cv.over(vgrad('#6a9a58', '#9ac880', 0.0, 0.3), np.clip((top_y(XN) - YN) * 80, 0, 1) * 0.9)
    win = np.clip((top_y(XN) + 0.07 - YN) * 80, 0, 1) * np.clip((YN - top_y(XN) - 0.0) * 80, 0, 1)
    cv.over('#06081a', win)
    K.stars(cv, 25, region=lambda x, y: abs(y - (0.135 + 1.2 * (x - 0.5) ** 2)) < 0.025)
    cv.add('#fff8e0', blur(ell(0.5, 0.40, 0.4, 0.12), 0.06) * 0.25)
    cols = ('#f8f0e2', '#f4dcbc', '#f8e8cc', '#f2d4ae')
    for i, x in enumerate((0.10, 0.24, 0.76, 0.90)):                                       # a ring of terraced homes along the curve
        base = floor_y(x) + 0.02
        house(cv, x, base, 0.15, 0.13, wall=cols[i], roof='gable', roofc='#e8843a', rh=0.05, windows='rows', storeys=1, door=True, doorc='#8a5a3a')
    S(cv, ell(0.50, 0.80, 0.22, 0.07), '#6ac050', bv=0.01, gl=0.3, sh=0.25)                 # the shared garden in the middle
    for x, y, s_ in ((0.40, 0.80, 0.12), (0.52, 0.79, 0.16), (0.62, 0.81, 0.11)):
        K.tree(cv, x, y, s_, kind='round', leaf='#3a8a3a')
    for i, x in enumerate((0.22, 0.78)):                                                   # the near homes of the ring
        house(cv, x, 1.0, 0.30, 0.16, wall=cols[i + 1], roof='gable', roofc='#e07a3a', rh=0.06, windows='rows', storeys=1, door=True, doorc='#8a5a3a')


@building(NANO, 'orbit', body='earth', limb_y=1.10)
def hz_zero_boil_off_tank_farm(cv):
    truss(cv, (0.02, 0.62), (0.98, 0.62), 0.07, col='#a8b0ba', lw=mw(0.012, 0.004))        # open truss
    for x in (0.20, 0.50, 0.80):
        S(cv, rect(x + 0.08, 0.66, x + 0.10, 0.76), '#a8b0ba', bv=0.003, sh=0.2)           # radiator panel beside each
        S(cv, rect(x + 0.04, 0.74, x + 0.14, 0.92), vgrad('#f4f6f8', '#9aa2ac', 0.74, 0.92), bv=0.006, gl=0.6, sh=0.5)
        cv.over('#7a828c', lines([((x + 0.05, y), (x + 0.13, y)) for y in np.arange(0.77, 0.92, 0.025)], mw(0.004, 0.0015)) * 0.6)
        r = 0.13
        S(cv, ell(x, 0.44, r), rgrad(x - r * 0.45, 0.44 - r * 0.45, r * 1.9, '#fff0a8', '#7a4a08'), bv=0.03, gl=0.9, sh=0.6)   # gold foil
        cv.over('#ffe8a0', lines([((x - r, 0.44 + dy), (x + r, 0.44 + dy * 0.6)) for dy in (-0.06, 0.03)], mw(0.006, 0.002)) * ell(x, 0.44, r) * 0.5)
        S(cv, ell(x, 0.44, r) * band(0.42, 0.47), '#f8f8f6', bv=0.006, gl=0.7, sh=0, ol=0.4)   # white girth band
        cv.mul(ell(x + r * 0.55, 0.44 + r * 0.45, r * 0.9) * ell(x, 0.44, r), 0.55)       # hard shadow side
        S(cv, rect(x - 0.012, 0.56, x + 0.012, 0.62), '#c8ccd2', bv=0.003, sh=0.2)


@building(NANO, 'moon', horizon=0.52, sky_body='earth', sky_pos=(0.82, 0.16, 0.08))
def hz_landing_beacon_array(cv):
    S(cv, ell(0.50, 0.80, 0.40, 0.11), '#8a8a88', bv=0.01, gl=0.2, sh=0.25)               # grey landing pad
    D(cv, ring(0.50, 0.80, 0.30, 0.08, mw(0.008, 0.003)), '#c8c8c4', ol=0)
    pos = [(0.50 + 0.44 * math.cos(math.radians(a)), 0.80 + 0.13 * math.sin(math.radians(a))) for a in range(0, 360, 40)]
    for x, y in sorted(pos, key=lambda p: p[1]):
        s = 0.08 + (y - 0.67) * 0.25
        S(cv, rect(x - 0.008, y - s, x + 0.008, y), '#f4f4f0', bv=0.003, gl=0.5, sh=0.4)
        glowdot(cv, x, y - s - 0.005, 0.010, '#ff3a2a', 1.0)                             # ring of short beacon masts, red tips
    cv.add('#ffe0b0', blur(poly([(0.44, 0.40), (0.56, 0.40), (0.62, 0.70), (0.38, 0.70)]), 0.03) * 0.35)   # descending lander + plume
    cx, base, s = 0.50, 0.40, 0.30
    for k in (-1, 1):
        thin(cv, line([(cx + k * s * 0.18, base - s * 0.30), (cx + k * s * 0.46, base + s * 0.05)], mw(0.012, 0.005)), '#9aa0a8')
    S(cv, poly([(cx - s * 0.30, base - s * 0.28), (cx + s * 0.30, base - s * 0.28), (cx + s * 0.22, base - s * 0.02), (cx - s * 0.22, base - s * 0.02)]), hgrad('#f4dc80', '#8a6a1a', cx - 0.1, cx + 0.1), bv=0.01, gl=0.8, sh=0.3)
    S(cv, union(rect(cx - s * 0.18, base - s * 0.62, cx + s * 0.18, base - s * 0.28), ell(cx, base - s * 0.62, s * 0.18, s * 0.06)), '#e8e8e4', bv=0.01, gl=0.6, sh=0.3)
    S(cv, poly([(cx - s * 0.06, base), (cx + s * 0.06, base), (cx + s * 0.10, base + s * 0.08), (cx - s * 0.10, base + s * 0.08)]), '#5a5e66', bv=0.003, sh=0.1)
    cv.glow(ell(cx, base + s * 0.14, s * 0.06, s * 0.08), '#ffd8a0', 0.04, 0.9)


@building(TRANS, 'interior')
def hz_habitat_mockup_hall(cv):
    room(cv, '#7a8088', '#5a5e64', fy=0.80, light=0.15)
    cv.over('#5a6068', lines([((x, 0.0), (x, 0.80)) for x in np.arange(0.06, 1.0, 0.16)], mw(0.014, 0.005)) * 0.6)   # hall columns
    S(cv, rect(-0.1, 0.10, 1.1, 0.14), '#e8b820', bv=0.006, gl=0.5, sh=0.4)                # overhead crane, safety yellow
    S(cv, rect(0.62, 0.14, 0.74, 0.20), '#e8b820', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, line([(0.68, 0.20), (0.68, 0.34)], mw(0.006, 0.002)), '#2a2a2e', sh=0)
    S(cv, rect(0.64, 0.33, 0.72, 0.36), '#3a3a40', bv=0.003, sh=0.2)
    module_cyl(cv, 0.48, 0.56, 0.66, 0.16, col='#eef0f2', band_='#c8ccd2', windows=True)     # the full-size module
    D(cv, rrect(0.42, 0.50, 0.52, 0.66, 0.02), '#5a626c', depth=-1)                         # its hatch
    for x in (0.26, 0.70):                                                                 # yellow stands
        S(cv, poly([(x - 0.07, 0.86), (x - 0.03, 0.70), (x + 0.03, 0.70), (x + 0.07, 0.86)]), '#e8b820', bv=0.006, gl=0.5, sh=0.4)
    for x, c in ((0.12, '#2a5aa8'), (0.86, '#e86a2a'), (0.94, '#f4f4f0')):                # small figures for scale
        figure(cv, x, 0.92, 0.16, d=-1 if x > 0.5 else 1, coat=c, legs='#3a3a40', hat='hardhat', hatc='#f2c41a')


@building(TRANS, 'interior')
def hz_radiation_shielding_test_cell(cv):
    room(cv, '#5a6068', '#3a3e44', fy=0.82, light=0.1)
    for x0, x1 in ((0.0, 0.14), (0.86, 1.0)):                                             # thick walls in section
        S(cv, rect(x0, 0.0, x1, 1.0), vgrad('#8a929a', '#4a5058', 0.0, 1.0), bv=0.01, gl=0.2, sh=0.4)
        cv.over('#3a3e44', lines([((x0, y), (x1, y)) for y in np.arange(0.06, 1.0, 0.08)], mw(0.006, 0.0025)) * 0.5)
    S(cv, ell(0.14, 0.44, 0.04, 0.07), '#2a2e34', bv=0.006, sh=0.2)                        # beam port
    cv.glow(ell(0.15, 0.44, 0.02, 0.04), '#9ac8ff', 0.04, 0.8)
    cv.add('#7ab0ff', blur(poly([(0.15, 0.42), (0.40, 0.40), (0.40, 0.48), (0.15, 0.46)]), 0.01) * 0.5)
    cols = ('#7a8088', '#f2f2ee', '#2a4ab0', '#7a8088', '#f2f2ee', '#2a4ab0', '#9aa0a8')   # layered shielding panels
    for i, c in enumerate(cols):
        x = 0.40 + i * 0.045
        S(cv, rect(x, 0.20 - i * 0.004, x + 0.042, 0.74 + i * 0.004), c, bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(0.38, 0.74, 0.74, 0.80), '#3a3e44', bv=0.006, sh=0.3)
    for x, y in ((0.80, 0.40), (0.80, 0.62)):                                              # dosimeters on stands
        thin(cv, line([(x, y + 0.04), (x, 0.84)], mw(0.01, 0.004)), '#2a2e34', sh=0.2)
        S(cv, rrect(x - 0.04, y - 0.05, x + 0.04, y + 0.04, 0.01), '#f2c41a', bv=0.006, gl=0.6, sh=0.3)
        D(cv, rect(x - 0.025, y - 0.03, x + 0.025, y + 0.0), '#1a2a1a')
        cv.add('#7aff9a', rect(x - 0.02, y - 0.025, x + 0.0, y - 0.005) * 0.7)


@building(TRANS, 'interior')
def hz_digital_continuity_office(cv):
    room(cv, '#24345e', '#141e3a', fy=0.86, light=0.15)
    for cx in (0.25, 0.75):                                                               # two separate rooms
        S(cv, rect(cx - 0.20, 0.14, cx + 0.20, 0.86), '#4a5a80', bv=0.012, gl=0.3, sh=0.5)
        D(cv, rect(cx - 0.17, 0.17, cx + 0.17, 0.83), '#0e1830', depth=-1)
        S(cv, rect(cx - 0.10, 0.30, cx + 0.10, 0.82), '#1e2228', bv=0.008, gl=0.4, sh=0.4)   # identical server rack
        for k in range(8):
            y = 0.33 + k * 0.06
            D(cv, rect(cx - 0.085, y, cx + 0.085, y + 0.045), '#2a3038')
            cv.add('#5af0ff', ell(cx + 0.06, y + 0.022, 0.007) * 0.9)
            cv.add('#ffffff', ell(cx + 0.035, y + 0.022, 0.005) * (0.8 if k % 2 else 0.3))
        S(cv, ell(cx, 0.235, 0.04), '#d8b040', bv=0.008, gl=0.8, sh=0.3)                  # a small seal
        D(cv, star(cx, 0.235, 0.022, 5, 0.45), '#8a6a1a', ol=0.1)
    m = line([(0.35, 0.56), (0.45, 0.56), (0.45, 0.50), (0.55, 0.50), (0.55, 0.56), (0.65, 0.56)], mw(0.016, 0.006))
    cv.glow(m, '#5af0ff', 0.04, 0.9)
    S(cv, m, '#cffcff', bv=0.003, gl=0.9, sh=0, ol=0.2)


@building(TRANS, 'interior')
def hz_future_generations_office(cv):
    room(cv, '#eef2ea', '#b8a080', fy=0.66, light=0.15)
    win = rect(0.04, 0.10, 0.96, 0.50)                                                    # long curved window onto the garden ring
    S(cv, rect(0.02, 0.08, 0.98, 0.52), '#f4f4f0', bv=0.008, gl=0.4, sh=0.3)
    cv.over(vgrad('#8ab8d8', '#d8ecf4', 0.10, 0.30), win)
    for y, col in ((0.30, '#9ac880'), (0.38, '#7ab060'), (0.44, '#6aa050')):
        cv.over(col, np.clip((YN - (y - 0.5 * (XN - 0.5) ** 2)) * 80, 0, 1) * win)
    for x in (0.18, 0.40, 0.66, 0.84):
        K.tree(cv, x, 0.38 - 0.5 * (x - 0.5) ** 2 + 0.04, 0.10, kind='round', leaf='#4a8a3a')
    cv.over('#f4f4f0', union(*[line([(x, 0.10), (x, 0.50)], mw(0.012, 0.005)) for x in (0.26, 0.50, 0.74)]))
    S(cv, ell(0.50, 0.78, 0.40, 0.10), '#a87a4a', bv=0.014, gl=0.5, sh=0.45)               # the long oval table
    S(cv, rect(0.46, 0.80, 0.54, 0.96), '#8a6038', bv=0.006, sh=0.3)
    for x, y in ((0.20, 0.76), (0.34, 0.70), (0.66, 0.70), (0.80, 0.76)):                   # chairs round it
        S(cv, rrect(x - 0.04, y - 0.10, x + 0.04, y - 0.02, 0.015), '#f4f4ee', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rrect(0.42, 0.50, 0.58, 0.70, 0.025), '#7ab080', bv=0.012, gl=0.5, sh=0.4)        # the empty chair at the head
    S(cv, rrect(0.44, 0.52, 0.56, 0.66, 0.02), '#8ac090', bv=0.008, gl=0.4, sh=0)


@building(TRANS, 'interior')
def hz_low_gravity_paediatric_clinic(cv):
    room(cv, '#f4e4a0', '#c8b070', fy=0.88, light=0.15)
    for x in np.arange(0.04, 1.0, 0.16):                                                  # padded wall panels
        for y in np.arange(0.06, 0.86, 0.20):
            S(cv, rrect(x, y, x + 0.14, y + 0.18, 0.04), '#f8eebc', bv=0.03, gl=0.3, sh=0.15, ol=0.2)
    for x, y in ((0.20, 0.30), (0.52, 0.18), (0.84, 0.36)):                               # teal handholds
        S(cv, rrect(x - 0.06, y - 0.015, x + 0.06, y + 0.015, 0.012), '#2aa8a0', bv=0.006, gl=0.6, sh=0.35)
    porthole(cv, 0.84, 0.16, 0.07)
    P = figure(cv, 0.70, 0.96, 0.62, d=-1, pose='hold', coat='#f8fafc', legs='#2a8a88', weapon_='tablet')   # the doctor
    kid = dict(h=(0.18, 0.80), n=(0.12, 0.68), p=(-0.06, 0.42), l1=[(0.10, 0.26), (0.02, 0.06)], l2=[(-0.12, 0.28), (-0.20, 0.10)],
               a1=[(0.26, 0.74), (0.36, 0.86)], a2=[(0.0, 0.76), (-0.08, 0.92)])
    figure(cv, 0.32, 0.66, 0.30, d=1, pose=kid, coat='#f2a040', legs='#2aa8a0', hat='hair', hatc='#5a3a1a')   # the child, floating
    cv.mul(blur(ell(0.32, 0.90, 0.10, 0.02), 0.01), 0.3)


@building(TRANS, 'interior')
def hz_genetic_diversity_registry(cv):
    room(cv, '#0e1a40', '#0a1028', fy=0.86, light=0.05)
    rng = cv.rng
    cols = ('#ffd060', '#ffffff', '#5ae0ff', '#ff8ac8', '#9aff7a')

    def branch(x, y, ang, L, depth, ci):                                                  # a glowing family tree of strands
        x1, y1 = x + L * math.cos(ang), y - L * math.sin(ang)
        m = line(bez3((x, y), (x + L * 0.2 * math.cos(ang + 0.6), y - L * 0.5 * math.sin(ang)), (x1, y1 + L * 0.2), (x1, y1), n=10), mw(0.010 + 0.004 * depth, 0.004))
        cv.glow(m, cols[ci], 0.02, 0.5)
        cv.add(cols[ci], m * 0.95)
        if depth > 0:
            for da in (-0.45, 0.45):
                branch(x1, y1, ang + da + 0.1 * (rng.random() - 0.5), L * 0.72, depth - 1, (ci + (1 if da > 0 else 2)) % 5)
        else:
            cv.add('#ffffff', ell(x1, y1, 0.010))
    branch(0.42, 0.86, math.pi / 2, 0.24, 3, 0)
    P = figure(cv, 0.84, 0.96, 0.52, d=-1, pose='point', coat='#e8e8f0', legs='#2a2e44', hat='hair', hatc='#2a1a10')
    cv.add('#ffffff', ell(0.66, 0.29, 0.03) * 0.5)


@building(TRANS, 'moon', horizon=0.62, sky_body=None)
def hz_biomining_leach_heap(cv):
    dome = ell(0.50, 0.86, 0.48, 0.66) * band(-9, 0.86)                                    # the dome
    cv.over('#2a3a48', dome * 0.35)
    S(cv, poly([(0.08, 0.86), (0.20, 0.72), (0.30, 0.72), (0.38, 0.58), (0.62, 0.58), (0.70, 0.72), (0.80, 0.72), (0.92, 0.86)]),
      vgrad('#a8a8a4', '#5a5a58', 0.58, 0.86), bv=0.012, gl=0.2, sh=0.4)                  # terraced heap of crushed rock
    cv.img = np.clip(cv.img * (1 - 0.15 * noise(cv.rng, 80, 1)[..., None] * poly([(0.08, 0.86), (0.38, 0.58), (0.62, 0.58), (0.92, 0.86)])[..., None]), 0, 1)
    thin(cv, line([(0.12, 0.40), (0.88, 0.40)], mw(0.012, 0.005)), COPPER, sh=0.2)          # copper drip header
    for x in np.arange(0.24, 0.80, 0.08):
        cv.over('#9ae86a', line([(x, 0.41), (x, 0.56)], mw(0.004, 0.0015)) * 0.8)
        S(cv, ell(x, 0.50 + 0.03 * ((x * 17) % 1), 0.008, 0.012), '#7aff5a', bv=0.003, gl=0.8, sh=0, ol=0.2)
    for x in (0.12, 0.88):
        thin(cv, line([(x, 0.40), (x, 0.86)], mw(0.012, 0.005)), COPPER, sh=0.2)
    S(cv, ell(0.50, 0.90, 0.30, 0.05), '#5ad84a', bv=0.01, gl=0.8, sh=0.3)                 # acid-green pool at its foot
    cv.glow(ell(0.50, 0.90, 0.28, 0.04), '#7aff5a', 0.03, 0.4)
    S(cv, ring(0.50, 0.86, 0.48, 0.66, mw(0.014, 0.006)) * band(-9, 0.86), '#c8ccd4', bv=0.004, gl=0.8, sh=0.3)
    cv.over('#c8ccd4', lines([((0.50 + 0.48 * math.cos(a), 0.86 - 0.66 * math.sin(a)), (0.50, 0.20)) for a in (0.6, 1.1, 2.0, 2.5)], mw(0.006, 0.002)) * dome * 0.4)
    cv.add('#ffffff', arc(0.50, 0.86, 0.42, 0.60, 200, 250, mw(0.014, 0.006)) * 0.5)


@building(TRANS, 'interior')
def hz_spirulina_bioreactor(cv):
    room(cv, '#1e2a30', '#141c20', fy=0.88, light=0.05)
    strip_window(cv, 0.08, 0.06, 0.92, 0.18)
    for x in np.arange(0.12, 0.95, 0.19):                                                 # lamps
        S(cv, rect(x - 0.06, 0.22, x + 0.06, 0.25), '#e8ecf0', bv=0.004, gl=0.6, sh=0.3)
        cv.add('#f4ffe8', blur(poly([(x - 0.05, 0.25), (x + 0.05, 0.25), (x + 0.09, 0.90), (x - 0.09, 0.90)]), 0.03) * 0.12)
    rng = cv.rng
    for x in np.arange(0.14, 0.92, 0.12):                                                 # tall clear tubes of bright green
        cv.glow(rect(x - 0.035, 0.30, x + 0.035, 0.88), '#5aff3a', 0.04, 0.35)
        tube(cv, x, 0.30, 0.88, 0.07, vgrad('#9aff5a', '#2a9a2a', 0.30, 0.88))
        for _ in range(5):
            y = 0.36 + 0.48 * rng.random()
            cv.add('#e8ffe0', ring(x + 0.02 * (rng.random() - 0.5), y, 0.007, 0.007, mw(0.004, 0.0015)) * 0.9)
    S(cv, rect(0.04, 0.88, 0.96, 0.93), '#8a929c', bv=0.006, gl=0.5, sh=0.4)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zn', procs=4)
