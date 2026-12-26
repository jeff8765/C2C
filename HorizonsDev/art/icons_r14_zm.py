"""Round 14 "Cavalcade" - batch ZM (infill F5, Information era): 28 ordinary-building button icons of
content/r14/staging/ZM/art_ZM.tsv. Painter r14-art-f2, 2026-12-05. No splashes.

    python icons_r14_zm.py [ids] --procs 4          -> out/r14_zm/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_ph import lander                                   # noqa: F401
from icons_r11_ur import missile                                  # noqa: F401
from icons_r11_ud import car, tyre                                # noqa: F401
from icons_r11_ie import padlock                                  # noqa: F401
from icons_r11_jb import aurora                                   # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
GREYS = ('#d8d8d4', '#c8c4bc', '#e4e0d8')


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    """Repaint the background as a plain room: wall to fy, floor below, soft light from the upper left."""
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def crt(cv, cx, base, w, case='#d8ccae', glow='#5ab0ff'):
    """A chunky 1990s beige CRT monitor seen from the front-left: deep back, bezel, glowing blue screen."""
    h = w * 0.82
    S(cv, poly([(cx - w * 0.30, base - h * 0.15), (cx + w * 0.62, base - h * 0.25), (cx + w * 0.62, base - h * 0.85), (cx - w * 0.30, base - h * 0.95)]),
      darken(case, 0.18), bv=0.01, gl=0.2, sh=0.4)
    S(cv, rrect(cx - w / 2, base - h, cx + w / 2, base - h * 0.08, w * 0.06), vgrad(lighten(case, 0.1), darken(case, 0.1), base - h, base), bv=0.012, gl=0.4, sh=0.3)
    m = rrect(cx - w * 0.38, base - h * 0.90, cx + w * 0.38, base - h * 0.28, w * 0.05)
    D(cv, m, vgrad(lighten(glow, 0.3), darken(glow, 0.35), base - h * 0.9, base - h * 0.28), gl=0.7, depth=-1)
    cv.glow(m, glow, 0.03, 0.45)
    cv.over('#ffffff', lines([((cx - w * 0.30, base - h * (0.78 - 0.1 * k)), (cx + w * (0.05 + 0.08 * (k % 3)), base - h * (0.78 - 0.1 * k))) for k in range(4)], mw(0.008, 0.003)) * 0.55)
    S(cv, rect(cx - w * 0.22, base - h * 0.08, cx + w * 0.22, base), darken(case, 0.1), bv=0.006, sh=0.3)


def mug(cv, cx, base, s, col='#f4f0e8', drink='#5a3420'):
    S(cv, union(rect(cx - s * 0.32, base - s, cx + s * 0.32, base), ring(cx + s * 0.38, base - s * 0.5, s * 0.18, s * 0.24, s * 0.08)), col, bv=s * 0.12, gl=0.5, sh=0.35)
    D(cv, ell(cx, base - s, s * 0.30, s * 0.08), drink)


def oryx(cv, cx, base, L, d=1, col='#f0ede4', calf=False):
    """An Arabian oryx in side view: white body, dark legs and face marks, long straight horns (none on the calf)."""
    u = L
    X = lambda t: cx + d * t * u       # noqa: E731
    for k, dk in ((0.30, 0.25), (-0.28, 0.25), (0.22, 0.0), (-0.36, 0.0)):
        thin(cv, line([(X(k), base - u * 0.34), (X(k + 0.02), base - u * 0.06)], u * 0.06), col, sh=0.1)
        thin(cv, line([(X(k + 0.02), base - u * 0.16), (X(k + 0.02), base)], u * 0.055), '#3a3430' if not calf else '#c8a878', sh=0.1)
    body = ell(cx - d * u * 0.03, base - u * 0.42, u * 0.40, u * 0.15)
    neck = poly([(X(0.22), base - u * 0.52), (X(0.36), base - u * 0.80), (X(0.48), base - u * 0.74), (X(0.38), base - u * 0.40)])
    head = rot(ell(X(0.48), base - u * 0.80, u * 0.15, u * 0.075), -35 * d, X(0.48), base - u * 0.80)
    bc = col if not calf else '#d8b890'
    S(cv, union(body, neck, head), vgrad(lighten(bc, 0.1), darken(bc, 0.2), base - u * 0.9, base - u * 0.3), bv=u * 0.06, gl=0.3, sh=0.4)
    if not calf:
        D(cv, line([(X(-0.36), base - u * 0.36), (X(0.30), base - u * 0.34)], u * 0.035), '#6a5a4a', ol=0)      # flank stripe
        D(cv, union(ell(X(0.47), base - u * 0.82, u * 0.05, u * 0.04), line([(X(0.42), base - u * 0.86), (X(0.60), base - u * 0.72)], u * 0.04)), '#2a2420', ol=0)
        D(cv, line([(X(0.30), base - u * 0.60), (X(0.38), base - u * 0.76)], u * 0.05), '#4a4038', ol=0)
        thin(cv, union(line([(X(0.40), base - u * 0.90), (X(0.18), base - u * 1.40)], u * 0.03),
                       line([(X(0.44), base - u * 0.90), (X(0.24), base - u * 1.41)], u * 0.03)), '#2a2420', sh=0.15)
    thin(cv, line([(X(-0.40), base - u * 0.46), (X(-0.47), base - u * 0.30)], u * 0.03), '#4a4038', sh=0)    # tail


def caulk_gun(cv, P, s, d=1, col='#d8a030'):
    hx, hy = P['a1'][1]
    S(cv, union(rect(min(hx, hx + d * s * 0.34), hy - s * 0.07, max(hx, hx + d * s * 0.34), hy - s * 0.02),
                line([(hx + d * s * 0.34, hy - s * 0.045), (hx + d * s * 0.46, hy - s * 0.06)], s * 0.025)), col, bv=0.004, gl=0.5, sh=0.2)
    thin(cv, line([(hx, hy - s * 0.03), (hx - d * s * 0.02, hy + s * 0.07)], s * 0.035), '#2a2a2e', sh=0.1)


def shelf_unit(cv, x0, x1, top, base, col='#6a7a8a', n=3):
    for x in (x0, x1):
        S(cv, rect(x - 0.012, top, x + 0.012, base), col, bv=0.004, sh=0.3)
    ys = np.linspace(top + 0.02, base - 0.01, n + 1)[1:]
    for y in ys:
        S(cv, rect(x0, y - 0.012, x1, y + 0.004), col, bv=0.004, sh=0.35)
    return list(ys)


# ===================================================================================== the 28 buildings
@building('information', 'lab')
def hz_sample_curation_facility(cv):
    room(cv, '#b8c0c8', '#6a727c', fy=0.80, light=0.15)
    S(cv, rect(0.08, 0.78, 0.92, 0.92), '#5a626c', bv=0.01, sh=0.45)
    S(cv, rect(0.08, 0.14, 0.92, 0.80), vgrad('#d8dee4', '#7a828c', 0.14, 0.80), bv=0.02, gl=0.6, sh=0.5)
    win = rect(0.13, 0.20, 0.87, 0.74)
    D(cv, win, vgrad('#f4f8fc', '#a8b4c0', 0.20, 0.74), depth=-1)                         # clean white-lit interior
    cv.add('#ffffff', blur(ell(0.5, 0.20, 0.34, 0.08), 0.03) * win * 0.6)
    S(cv, union(ell(0.50, 0.44, 0.15, 0.04), rect(0.47, 0.44, 0.53, 0.74)), '#8a929c', bv=0.008, gl=0.7, sh=0.3)    # steel stand + dish
    cv.glow(ell(0.50, 0.33, 0.09), '#ffffff', 0.06, 0.6)
    S(cv, union(ell(0.49, 0.34, 0.10, 0.075), ell(0.55, 0.38, 0.07, 0.05), ell(0.44, 0.38, 0.05, 0.04)), '#1e1a18', bv=0.03, gl=0.9, sh=0.5)  # the dark grain
    for x, d in ((0.26, 1), (0.74, -1)):                                                    # glove ports + black gloves
        S(cv, line([(x, 0.63), (x + d * 0.06, 0.58), (x + d * 0.09, 0.56)], 0.075), '#141416', bv=0.02, gl=0.5, sh=0.3)
        S(cv, ell(x + d * 0.10, 0.555, 0.035), '#141416', bv=0.012, gl=0.5, sh=0.2)
        S(cv, ring(x, 0.63, 0.085, 0.085, 0.028), '#5a626c', bv=0.01, gl=0.8, sh=0.3)
    cv.add('#ffffff', poly([(0.62, 0.20), (0.70, 0.20), (0.44, 0.74), (0.36, 0.74)]) * 0.10)


@building('information', 'workshop')
def hz_spacecraft_sterilization_bay(cv):
    room(cv, '#4a4e56', '#3a3c42', fy=0.84, light=0.1)
    S(cv, rect(0.12, 0.10, 0.80, 0.86), '#c8ccd2', bv=0.02, gl=0.5, sh=0.5)                # the oven
    inner = rect(0.18, 0.16, 0.74, 0.84)
    D(cv, inner, vgrad('#ffb060', '#8a3a14', 0.16, 0.84), depth=-1)
    cv.glow(inner, '#ff9a3a', 0.05, 0.5)
    for y in (0.22, 0.30, 0.38):                                                           # heating rods
        cv.add('#ffe0a0', line([(0.20, y), (0.72, y)], mw(0.008, 0.003)) * 0.7)
    S(cv, poly([(0.80, 0.10), (0.92, 0.16), (0.92, 0.82), (0.80, 0.86)]), '#a8aeb6', bv=0.01, gl=0.4, sh=0.4)    # open door
    lander(cv, 0.46, 0.82, 0.42, body='#f2f2ee', foil='#d8a84a')
    figure(cv, 0.86, 0.95, 0.40, d=-1, pose='hold', coat='#f4f6f8', robe='#eef0f2', hat='hood', hatc='#f4f6f8')


@building('information', 'interior')
def hz_internet_cafe(cv):
    room(cv, '#6a4a34', '#3a2a20', fy=0.60)
    for x in (0.10, 0.50, 0.90):                                                           # pendant lamps
        thin(cv, line([(x, 0.0), (x, 0.08)], mw(0.006, 0.002)), '#2a2a2a', sh=0)
        S(cv, ell(x, 0.10, 0.05, 0.03) * band(-9, 0.10), '#e8b050', bv=0.006, gl=0.5, sh=0.2)
        cv.glow(ell(x, 0.12, 0.03), '#ffd890', 0.05, 0.5)
    S(cv, rect(0.02, 0.62, 0.98, 0.70), '#8a5a34', bv=0.01, gl=0.4, sh=0.45)              # counter
    S(cv, rect(0.04, 0.70, 0.96, 0.98), '#5a3a22', bv=0.01, sh=0.3)
    for x, w in ((0.24, 0.32), (0.62, 0.34)):
        crt(cv, x, 0.64, w)
        S(cv, rect(x - w * 0.42, 0.655, x + w * 0.30, 0.68), '#e4dac4', bv=0.004, gl=0.3, sh=0.3)    # keyboard
    mug(cv, 0.86, 0.66, 0.09)
    mug(cv, 0.44, 0.665, 0.07, col='#f8f4ec')


@building('information', 'field', col=('#3a0e10', '#a8403a'))
def hz_permanent_magnet_works(cv):
    for d, x0 in ((1, 0.08), (-1, 0.92)):                                                  # two blocks, red pole faces
        x1 = x0 + d * 0.30
        S(cv, rect(min(x0, x1), 0.32, max(x0, x1), 0.68), vgrad('#f4f6f8', '#7a828c', 0.32, 0.68), bv=0.025, gl=0.9, sh=0.5)
        D(cv, rect(min(x1, x1 - d * 0.06), 0.33, max(x1, x1 - d * 0.06), 0.67), '#b01e1e' if d > 0 else '#2a2a30', gl=0.6)
    segs = []                                                                               # filings standing in spikes
    for k in range(-6, 7):
        y = 0.50 + k * 0.028
        bow = 0.10 * (1 - abs(k) / 7.0) * (1 if k >= 0 else -1)
        pts = [(0.38 + 0.24 * t, y + bow * math.sin(math.pi * t) * 0.6) for t in np.linspace(0, 1, 9)]
        segs += list(zip(pts[:-1], pts[1:]))
    cv.over('#0e0e12', lines(segs, mw(0.012, 0.004)) * 0.95)
    for d, x in ((1, 0.385), (-1, 0.615)):
        for k in range(-5, 6):
            y = 0.50 + k * 0.03
            S(cv, poly([(x, y - 0.014), (x + d * (0.10 - 0.012 * abs(k)), y + 0.004 * k), (x, y + 0.014)]), '#16161a', bv=0.003, gl=0.7, sh=0.15, ol=0.4)


@building('information', 'desert', tod='noon', ground='#e0c48a')
def hz_captive_breeding_centre(cv):
    oryx(cv, 0.44, 0.80, 0.46, d=1)
    oryx(cv, 0.78, 0.82, 0.24, d=-1, calf=True)
    for x in np.arange(0.10, 0.95, 0.20):                                                  # low fence in front
        S(cv, rect(x - 0.012, 0.80, x + 0.012, 0.94), '#8a6a44', bv=0.004, sh=0.3)
    S(cv, union(rect(0.02, 0.84, 0.98, 0.858), rect(0.02, 0.895, 0.98, 0.91)), '#a8845a', bv=0.004, gl=0.3, sh=0.35)


@building('information', 'interior')
def hz_open_courseware_studio(cv):
    room(cv, '#8a9098', '#4a4e56', fy=0.70)
    S(cv, rect(0.08, 0.08, 0.92, 0.50), '#6a4a30', bv=0.01, sh=0.4)
    D(cv, rect(0.11, 0.11, 0.89, 0.47), '#1e4a34', depth=-1)                               # blackboard + chalk diagram
    cv.over('#f2f2ea', union(ring(0.52, 0.28, 0.09, 0.09, mw(0.009, 0.003)), line([(0.66, 0.40), (0.76, 0.18), (0.86, 0.40), (0.66, 0.40)], mw(0.009, 0.003)),
                             line([(0.14 + 0.02 * i, 0.30 - 0.06 * math.sin(i * 0.9)) for i in range(14)], mw(0.009, 0.003))) * 0.85)
    figure(cv, 0.30, 0.74, 0.46, d=1, pose='point', coat='#3a4a6a', legs='#2a2a30')
    for a in (-1, 0, 1):                                                                   # camera on a tripod
        thin(cv, line([(0.78, 0.62), (0.78 + a * 0.08, 0.90)], mw(0.012, 0.004)), '#2a2a2e')
    S(cv, rrect(0.70, 0.52, 0.86, 0.62, 0.015), '#1e1e22', bv=0.008, gl=0.6, sh=0.4)
    S(cv, ell(0.70, 0.57, 0.035, 0.04), '#3a4a5a', bv=0.008, gl=0.9, sh=0.1)
    S(cv, poly([(0.06, 0.94), (0.40, 0.94), (0.44, 0.97), (0.02, 0.97)]), '#b8bcc4', bv=0.004, sh=0.3)     # laptop in front
    S(cv, rect(0.08, 0.72, 0.38, 0.94), '#2a2a30', bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(0.10, 0.74, 0.36, 0.92), '#2a6a4a')
    cv.over('#f2f2ea', ring(0.25, 0.82, 0.03, 0.03, mw(0.006, 0.002)) * 0.8)


@building('information', 'field', col=('#080c24', '#2a3a7a'))
def hz_citizen_science_hub(cv):
    S(cv, rrect(0.12, 0.08, 0.88, 0.62, 0.02), '#2a2c34', bv=0.012, gl=0.5, sh=0.5)
    scr = rect(0.15, 0.11, 0.85, 0.59)
    D(cv, scr, '#06081a', depth=-1)
    cx, cy = 0.50, 0.30                                                                    # the galaxy
    cv.add('#c8b0ff', blur(ell(cx, cy, 0.20, 0.10), 0.03) * 0.35)
    for arm in (0, 180):
        pts = [(cx + 0.012 * t * math.cos(math.radians(arm + t * 28)), cy + 0.006 * t * math.sin(math.radians(arm + t * 28))) for t in np.linspace(0, 16, 40)]
        cv.add('#d8c8ff', blur(line(pts, mw(0.018, 0.008)), 0.008) * 0.9)
    cv.add('#ffffff', blur(ell(cx, cy, 0.04, 0.025), 0.01))
    for x, m in ((0.32, ell(0.32, 0.51, 0.03)), (0.50, rect(0.47, 0.48, 0.53, 0.54)), (0.68, poly([(0.65, 0.54), (0.68, 0.48), (0.71, 0.54)]))):
        D(cv, m, '#f2f0ff', gl=0.5)
    S(cv, poly([(0.12, 0.62), (0.88, 0.62), (0.98, 0.90), (0.02, 0.90)]), vgrad('#c8ccd4', '#8a9098', 0.62, 0.9), bv=0.01, gl=0.5, sh=0.5)
    cv.over('#3a3e46', lines([((0.16 + 0.03 * i, 0.66), (0.14 + 0.03 * i, 0.74)) for i in range(23)] + [((0.15, 0.70), (0.85, 0.70))], mw(0.006, 0.002)) * 0.5)
    D(cv, rect(0.40, 0.77, 0.60, 0.87), '#a8aeb6', depth=-1)                              # touchpad
    hand(cv, 0.58, 0.88, 0.22, skin=SKINS[2])


@building('information', 'country', ground='#8a6a44')
def hz_technical_textile_mill(cv):
    cv.over(vgrad('#a8865a', '#6a4a2c', 0.72, 1.0), poly([(0.38, 0.72), (0.62, 0.72), (1.10, 1.02), (-0.10, 1.02)]))     # the road bed
    S(cv, poly([(0.30, 0.70), (0.62, 0.70), (0.98, 0.98), (0.06, 0.98)]) * band(0.72, 0.99) * poly([(-1, 0.72), (2, 0.72), (2, 0.99), (-1, 0.99)]),
      vgrad('#3a3a3e', '#141416', 0.72, 0.98), bv=0.006, gl=0.2, sh=0.25)                 # black geotextile laid out
    cv.over('#4a4a50', lines([((0.30 + 0.04 * i, 0.72), (0.06 + 0.12 * i, 0.98)) for i in range(9)], mw(0.004, 0.0015)) * band(0.72, 0.98) * 0.6)
    S(cv, rect(0.14, 0.46, 0.70, 0.72), vgrad('#3a3a40', '#121214', 0.46, 0.72), bv=0.03, gl=0.5, sh=0.5)    # the big roll
    S(cv, ell(0.70, 0.59, 0.05, 0.13), '#2a2a2e', bv=0.02, gl=0.4, sh=0.2)
    cv.over('#5a5a60', union(*[ring(0.70, 0.59, 0.05 * f, 0.13 * f, mw(0.005, 0.002)) for f in (0.4, 0.65, 0.9)]) * 0.7)
    D(cv, ell(0.70, 0.59, 0.012, 0.03), '#c8ccd2')
    S(cv, ell(0.84, 0.80, 0.09, 0.09), '#f2c21a', bv=0.02, gl=0.6, sh=0.45)                # yellow webbing roll
    cv.over('#b08a10', union(*[ring(0.84, 0.80, 0.09 * f, 0.09 * f, mw(0.005, 0.002)) for f in (0.35, 0.6, 0.85)]) * 0.8)
    S(cv, poly([(0.84, 0.89), (0.98, 0.89), (0.98, 0.93), (0.84, 0.93)]), '#f2c21a', bv=0.004, sh=0.3)


@building('information', 'night', ground='#2a3040')
def hz_anti_ballistic_missile_battery(cv):
    S(cv, poly([(0.56, 0.70), (0.66, 0.16), (0.94, 0.22), (0.94, 0.76)]), '#4a5468', bv=0.012, gl=0.3, sh=0.5)   # radar face
    face = poly([(0.60, 0.66), (0.68, 0.21), (0.91, 0.26), (0.91, 0.71)])
    D(cv, face, '#2a3a5a', depth=-1)
    g = Z()
    for i in range(7):
        g = union(g, line([(0.61 + 0.043 * i, 0.20 + 0.009 * i), (0.61 + 0.043 * i, 0.70 + 0.008 * i)], mw(0.005, 0.002)))
    for j in range(8):
        t = j / 7.0
        g = union(g, line([(0.61, 0.24 + 0.42 * t), (0.90, 0.28 + 0.42 * t)], mw(0.005, 0.002)))
    cv.add('#6ab8ff', g * face * 0.5)
    cv.glow(face, '#4a90ff', 0.04, 0.25)
    S(cv, ell(0.30, 0.86, 0.17, 0.05), '#5a5e66', bv=0.01, sh=0.3)                          # open silo + raised lid
    D(cv, ell(0.30, 0.86, 0.12, 0.035), '#0a0a0e', depth=-1)
    S(cv, rot(rect(0.10, 0.70, 0.13, 0.86), -10, 0.13, 0.86), '#6a6e76', bv=0.006, sh=0.3)
    K.puff(cv, 0.30, 0.80, 0.10, 6, col='#c8ccd8', drift=(0.05, 0.0), a=0.6)
    cv.glow(ell(0.30, 0.74, 0.05, 0.08), '#ffffff', 0.08, 0.9)
    missile(cv, 0.30, 0.42, 0.42, 88, col='#eef0f2', nose='#c8ccd2')


@building('information', 'interior')
def hz_grid_control_room(cv):
    room(cv, '#34466a', '#1e2638', fy=0.70, light=0.2)
    S(cv, rect(0.04, 0.06, 0.96, 0.58), '#5a6478', bv=0.01, sh=0.4)
    wall = rect(0.06, 0.08, 0.94, 0.56)
    D(cv, wall, '#0a2244', depth=-1)
    cv.add('#3a6aa0', blur(ell(0.5, 0.32, 0.4, 0.2), 0.06) * wall * 0.4)
    rng = cv.rng
    pts = [(0.10 + 0.80 * rng.random(), 0.12 + 0.40 * rng.random()) for _ in range(14)]
    segs = []
    for i, p in enumerate(pts):
        q = min((x for x in pts if x is not p), key=lambda x: (x[0] - p[0]) ** 2 + (x[1] - p[1]) ** 2)
        segs += [(p, (q[0], p[1])), ((q[0], p[1]), q)]
    cv.add('#3aff7a', lines(segs, mw(0.012, 0.004)) * wall * 0.95)
    cv.glow(lines(segs, 0.006) * wall, '#3aff7a', 0.02, 0.3)
    for p in pts[:10]:
        cv.add('#bfffc8', ell(p[0], p[1], 0.012) * 0.9)
    for p in pts[10:]:
        glowdot(cv, p[0], p[1], 0.016, '#ff3a2a', 1.0)
    S(cv, union(ell(0.5, 1.10, 0.62, 0.36) * band(0.74, 0.86)), '#6a7488', bv=0.01, gl=0.5, sh=0.4)    # curved desk
    for x in (0.26, 0.74):
        S(cv, rect(x - 0.09, 0.64, x + 0.09, 0.76), '#1e2228', bv=0.006, gl=0.4, sh=0.3)
        D(cv, rect(x - 0.075, 0.655, x + 0.075, 0.745), '#2a6a5a')
    figure(cv, 0.50, 0.97, 0.36, d=1, pose='sit', coat='#c8d0dc', legs='#2a2e38')


@building('information', 'hall')
def hz_flywheel_storage_hall(cv):
    room(cv, '#c8ced6', '#8a929c', fy=0.56)
    for row, (y, s) in enumerate(((0.58, 0.12), (0.70, 0.16))):
        for x in np.arange(0.12 + row * 0.08, 0.95, 0.24 + row * 0.06):
            S(cv, union(rect(x - s * 0.5, y - s * 0.9, x + s * 0.5, y), ell(x, y, s * 0.5, s * 0.15)), hgrad('#d8dce2', '#6a727c', x - s / 2, x + s / 2), bv=0.01, gl=0.6, sh=0.4)
            S(cv, ell(x, y - s * 0.9, s * 0.5, s * 0.15), '#e8ecf0', bv=0.006, gl=0.5, sh=0)
    x, y, s = 0.50, 0.92, 0.40                                                           # the cut-away one in front
    S(cv, union(rect(x - s * 0.5, y - s * 0.75, x + s * 0.5, y), ell(x, y, s * 0.5, s * 0.12)), hgrad('#e0e4ea', '#5a626c', x - s / 2, x + s / 2), bv=0.014, gl=0.7, sh=0.5)
    S(cv, ell(x, y - s * 0.75, s * 0.5, s * 0.12), '#eef0f4', bv=0.008, gl=0.5, sh=0)
    cut = poly([(x - s * 0.36, y - s * 0.66), (x + s * 0.36, y - s * 0.66), (x + s * 0.36, y - s * 0.08), (x - s * 0.36, y - s * 0.08)])
    D(cv, cut, '#0e1420', depth=-1)
    S(cv, ell(x, y - s * 0.37, s * 0.30, s * 0.09), '#1e2228', bv=0.01, gl=0.7, sh=0.2)   # the rotor, spinning
    S(cv, rect(x - s * 0.30, y - s * 0.46, x + s * 0.30, y - s * 0.37), '#26292e', bv=0.006, gl=0.6, sh=0)
    cv.add('#3ab0ff', arc(x, y - s * 0.40, s * 0.32, s * 0.11, 200, 340, mw(0.01, 0.004)) * 0.9)
    cv.add('#3ab0ff', arc(x, y - s * 0.40, s * 0.32, s * 0.11, 20, 160, mw(0.01, 0.004)) * 0.6)
    cv.glow(cut * ell(x, y - s * 0.40, s * 0.34, s * 0.14), '#3a90ff', 0.04, 0.5)
    thin(cv, line([(x, y - s * 0.66), (x, y - s * 0.08)], mw(0.012, 0.004)), '#9aa2ac', sh=0)


@building('information', 'interior')
def hz_podcast_studio(cv):
    room(cv, '#7a5032', '#3a261a', fy=0.64)
    cv.over('#5a3a24', lines([((x, 0.0), (x, 0.64)) for x in np.arange(0.05, 1.0, 0.09)], mw(0.008, 0.003)) * 0.6)   # slatted wood wall
    S(cv, rrect(0.36, 0.06, 0.64, 0.16, 0.02), '#2a1a1a', bv=0.006, sh=0.4)                # on-air light
    m = rrect(0.38, 0.075, 0.62, 0.145, 0.015)
    D(cv, m, '#ff2a20', gl=0.7)
    cv.glow(m, '#ff3a2a', 0.05, 0.8)
    S(cv, rect(0.04, 0.70, 0.96, 0.76), '#9a6a3e', bv=0.01, gl=0.4, sh=0.45)              # the table
    S(cv, rect(0.08, 0.76, 0.92, 0.98), '#6a4426', bv=0.008, sh=0.3)
    for d in (1, -1):                                                                      # two mics on arms
        bx = 0.5 - d * 0.46
        thin(cv, line([(bx, 0.70), (bx + d * 0.06, 0.34), (0.5 - d * 0.16, 0.42)], mw(0.016, 0.006)), '#1e1e22', sh=0.3)
        mx = 0.5 - d * 0.12
        S(cv, rot(rrect(mx - 0.05, 0.38, mx + 0.05, 0.54, 0.045), 40 * d, mx, 0.46), '#26262a', bv=0.02, gl=0.6, sh=0.3)
        cv.over('#5a5a60', rot(lines([((mx - 0.04, 0.40 + 0.02 * k), (mx + 0.04, 0.40 + 0.02 * k)) for k in range(5)], mw(0.004, 0.0015)), 40 * d, mx, 0.46) * 0.8)
    S(cv, arc(0.62, 0.70, 0.12, 0.09, 180, 360, mw(0.025, 0.01)), '#1a1a1e', bv=0.006, gl=0.5, sh=0.3)   # headphones
    for x in (0.50, 0.74):
        S(cv, ell(x, 0.69, 0.04, 0.025), '#2a2a2e', bv=0.008, gl=0.6, sh=0.3)


@building('information', 'field', col=('#06102e', '#24408a'))
def hz_data_trust_office(cv):
    rng = cv.rng
    segs = []
    for k in range(11):                                                                    # the cable bundle
        y = 0.50 + (k - 5) * 0.012
        segs.append(((0.02, y + (k - 5) * 0.012), (0.36, y)))
        segs.append(((0.64, y), (0.98, y + (k - 5) * 0.012)))
    cv.add('#7ac8ff', lines(segs, mw(0.006, 0.0025)) * 0.9)
    cv.glow(lines(segs, 0.005), '#3a8aff', 0.03, 0.4)
    S(cv, rect(0.34, 0.43, 0.66, 0.57), '#2a4a8a', bv=0.006, sh=0.2)
    padlock(cv, 0.50, 0.46, 0.50, body='#e8b030', shackle='#f0d890')
    cv.glow(ell(0.50, 0.52, 0.16, 0.12), '#ffd060', 0.06, 0.35)
    for x, y, a, sk in ((0.30, 0.78, 20, 0), (0.42, 0.84, 6, 2), (0.58, 0.84, -6, 4), (0.70, 0.78, -20, 1)):
        hand(cv, x, y, 0.16, skin=SKINS[sk])


@building('information', 'hall')
def hz_neighbourhood_budget_forum(cv):
    room(cv, '#a8784a', '#6a4426', fy=0.62)
    cv.over('#8a5a34', lines([((x, 0.0), (x, 0.62)) for x in np.arange(0.0, 1.0, 0.12)], mw(0.01, 0.004)) * 0.4)
    S(cv, rect(0.20, 0.08, 0.80, 0.40), '#f4f4f0', bv=0.008, gl=0.3, sh=0.4)               # whiteboard of projects
    cols = ('#f2c23a', '#5ab0e8', '#f07a5a', '#7ac85a', '#c87ad8', '#f2c23a')
    for i, c in enumerate(cols):
        x, y = 0.27 + (i % 3) * 0.17, 0.14 + (i // 3) * 0.13
        D(cv, rect(x - 0.05, y, x + 0.05, y + 0.08), c, ol=0.2)
    cards = ('#e83a3a', '#3a9a4a', '#f2c23a', '#3a6ae8', '#e83a3a')
    for i, x in enumerate((0.14, 0.32, 0.50, 0.68, 0.86)):                                 # raised arms and cards
        top = 0.40 + 0.06 * (i % 2)
        thin(cv, line([(x + 0.03, 0.78), (x + 0.05, top + 0.08)], 0.03), ('#3a4a6a', '#7a3a2a', '#2a6a5a', '#6a4a8a', '#8a6a2a')[i], sh=0.2)
        S(cv, rot(rect(x + 0.01, top - 0.04, x + 0.10, top + 0.06), 8 - 4 * i, x + 0.05, top), cards[i], bv=0.006, gl=0.4, sh=0.35)
    busts(cv, [0.12, 0.30, 0.48, 0.66, 0.84], 0.86, 0.20, ('#3a4a6a', '#7a3a2a', '#2a6a5a', '#6a4a8a', '#8a6a2a'), hats=('hair', 'bun', 'hair'))


@building('information', 'interior')
def hz_sortition_office(cv):
    room(cv, '#e4e0d4', '#9a8a70', fy=0.78)
    for x in (0.26, 0.74):                                                                 # the stand
        thin(cv, line([(x, 0.56), (x + (0.08 if x > 0.5 else -0.08), 0.92)], 0.03), '#7a5a3a', sh=0.3)
    cx, cy, r = 0.48, 0.52, 0.27                                                          # glass drum
    rng = cv.rng
    pal = ('#e83a3a', '#3a8ae8', '#f2c23a', '#3aaa5a', '#c85ad8', '#f08a3a')
    inside = ell(cx, cy, r * 0.92)
    cv.over('#c8dce8', inside * 0.35)
    for _ in range(46):
        a, rr = rng.random() * 2 * math.pi, r * 0.85 * math.sqrt(rng.random())
        x, y = cx + rr * math.cos(a), cy + abs(rr * math.sin(a)) * 0.9 + 0.02
        S(cv, ell(x, y, 0.024, 0.018) * inside, pal[int(rng.integers(6))], bv=0.006, gl=0.6, sh=0.1, ol=0.3)
    S(cv, ring(cx, cy, r, r, mw(0.02, 0.008)), '#a8b0b8', bv=0.006, gl=0.9, sh=0.3)
    cv.add('#ffffff', arc(cx, cy, r * 0.82, r * 0.82, 200, 260, mw(0.02, 0.008)) * 0.7)
    S(cv, ell(cx + r, cy, 0.03), '#6a6e76', bv=0.006, sh=0.2)                             # axle + crank
    thin(cv, line([(cx + r, cy), (cx + r + 0.08, cy + 0.08)], mw(0.016, 0.006)), '#4a4e56')
    S(cv, ring(cx, cy - r, 0.05, 0.02, mw(0.012, 0.005)), '#a8b0b8', bv=0.004, sh=0.2)   # the opening
    hand(cv, 0.66, 0.16, 0.24, skin=SKINS[1])
    S(cv, ell(0.60, 0.25, 0.032, 0.024), '#ffffff', bv=0.008, gl=0.8, sh=0.4)            # the drawn white token
    cv.glow(ell(0.60, 0.25, 0.03), '#ffffff', 0.03, 0.5)


@building('information', 'snow', tod='night', ground='#d8e4f0')
def hz_magnetometer_station(cv):
    aurora(cv, 0.02, 0.52, col='#40f090', col2='#60e0c0', a=0.6)
    house(cv, 0.30, 0.80, 0.34, 0.20, wall='#7a5030', roof='gable', roofc='#4a3a30', rh=0.10, windows='rows', courses='timber', lit=True)
    cv.over('#f4f8fc', poly([(0.11, 0.62), (0.30, 0.51), (0.49, 0.62), (0.47, 0.60), (0.30, 0.53), (0.13, 0.60)]))
    thin(cv, line([(0.47, 0.78), (0.60, 0.84), (0.74, 0.80)], mw(0.008, 0.003)), '#1e1e22', sh=0)
    S(cv, rect(0.74, 0.58, 0.76, 0.80), '#e8e8e4', bv=0.004, sh=0.3)                       # instrument post
    S(cv, rrect(0.70, 0.54, 0.80, 0.62, 0.01), '#c8ccd4', bv=0.006, gl=0.5, sh=0.3)
    glowdot(cv, 0.75, 0.58, 0.012, '#80ffb0', 0.8)


@building('information', 'field', col=('#0a0614', '#4a2a7a'))
def hz_quantum_key_distribution_link(cv):
    pts = [(0.22, 0.58), (0.36, 0.40), (0.50, 0.36), (0.64, 0.40), (0.78, 0.58)]
    fib = line(bez3(pts[0], (0.34, 0.22), (0.66, 0.22), pts[-1], n=30), mw(0.016, 0.006))
    cv.glow(fib, '#a060ff', 0.04, 0.7)
    S(cv, fib, '#c890ff', bv=0.004, gl=0.8, sh=0, ol=0.3)
    for x in (0.18, 0.82):                                                                 # two black boxes
        S(cv, rrect(x - 0.13, 0.56, x + 0.13, 0.80, 0.02), vgrad('#3a3a44', '#0e0e14', 0.56, 0.8), bv=0.014, gl=0.6, sh=0.5)
        for k in range(3):
            glowdot(cv, x - 0.07 + 0.05 * k, 0.74, 0.008, ('#7aff9a', '#c890ff', '#ffffff')[k], 0.8)
    a, b = (0.39, 0.29), (0.61, 0.29)
    cv.add('#ffffff', line([a, b], mw(0.004, 0.0015)) * 0.5)
    for p in (a, b):                                                                       # the linked pair of light
        glowdot(cv, p[0], p[1], 0.028, '#ffffff', 1.0)


@building('information', 'field', col=('#04060e', '#2a3448'))
def hz_led_foundry(cv):
    cx, cy, r = 0.50, 0.54, 0.38
    wafer = ell(cx, cy, r) * band(-9, cy + r * 0.92)
    S(cv, wafer, rgrad(cx - 0.12, cy - 0.14, 0.6, '#c8ccd8', '#3a3e4c'), bv=0.02, gl=0.25, sh=0.5)
    cv.add('#c8a0ff', blur(poly([(0.22, 0.30), (0.40, 0.22), (0.78, 0.70), (0.60, 0.78)]), 0.04) * wafer * 0.25)   # thin-film sheen
    g = 0.064
    segs = [((x, cy - r), (x, cy + r)) for x in np.arange(cx - r + 0.02, cx + r, g)] + [((cx - r, y), (cx + r, y)) for y in np.arange(cy - r + 0.02, cy + r, g)]
    cv.over('#e8c070', ell(cx, cy, r * 0.94) * band(-9, cy + r * 0.88) * 0.25)              # gold-tinted dies
    cv.over('#2a3240', lines(segs, mw(0.008, 0.003)) * ell(cx, cy, r * 0.94) * band(-9, cy + r * 0.88) * 0.9)
    x0 = cx - r + 0.02 + g * 6
    y0 = cy - r + 0.02 + g * 5
    m = rect(x0 + 0.004, y0 + 0.004, x0 + g - 0.004, y0 + g - 0.004)
    gx, gy = x0 + g / 2, y0 + g / 2
    cv.add('#2a7aff', blur(ell(gx, gy, 0.16), 0.05) * 0.9)
    cv.add('#bfe6ff', blur(ell(gx, gy, 0.08), 0.025) * 1.0)
    cv.add('#ffffff', union(line([(gx - 0.16, gy), (gx + 0.16, gy)], mw(0.008, 0.003)), line([(gx, gy - 0.16), (gx, gy + 0.16)], mw(0.008, 0.003))) * 0.8)
    S(cv, m, '#ffffff', bv=0.004, gl=0.9, sh=0, ol=0.2)


@building('information', 'steppe', tod='noon', ground='#b0603a')
def hz_community_water_kiosk(cv):
    b = house(cv, 0.50, 0.70, 0.62, 0.40, wall='#2a7ac8', roof='shed', roofc='#c8ccd2', rh=0.07, windows='none', door=False)
    D(cv, rect(0.36, 0.38, 0.64, 0.46), '#e8f0f8')                                         # attendant's hatch
    S(cv, rect(0.20, 0.53, 0.80, 0.57), '#c8ccd2', bv=0.004, gl=0.6, sh=0.3)              # the pipe and four taps
    for x in (0.27, 0.42, 0.58, 0.73):
        S(cv, union(rect(x - 0.012, 0.55, x + 0.012, 0.61), rect(x - 0.012, 0.60, x + 0.03, 0.62)), '#b8bcc4', bv=0.004, gl=0.7, sh=0.2)
        cv.over('#bfe8ff', line([(x + 0.02, 0.63), (x + 0.02, 0.70)], mw(0.006, 0.002)) * 0.8)
    for i, x in enumerate((0.16, 0.32, 0.48, 0.64, 0.80)):                                # yellow jerrycans
        y = 0.88 if i % 2 else 0.86
        S(cv, rrect(x - 0.065, y - 0.15, x + 0.065, y, 0.015), '#f2c41a', bv=0.012, gl=0.5, sh=0.45)
        S(cv, rect(x - 0.02, y - 0.18, x + 0.02, y - 0.15), '#f2c41a', bv=0.004, sh=0.2)
        D(cv, ring(x - 0.02, y - 0.11, 0.02, 0.016, mw(0.008, 0.003)), '#c89a10', ol=0)


@building('information', 'country', ground='#8aa858')
def hz_self_help_housing_office(cv):
    wall = '#a8aaa8'                                                                      # half-built block house
    S(cv, poly([(0.12, 0.84), (0.12, 0.42), (0.40, 0.40), (0.40, 0.50), (0.62, 0.52), (0.62, 0.60), (0.78, 0.62), (0.78, 0.84)]),
      vgrad('#c4c6c4', '#848684', 0.4, 0.84), bv=0.008, gl=0.15, sh=0.4)
    cv.over(darken(wall, 0.35), lines([((0.12, y), (0.78, y)) for y in np.arange(0.46, 0.84, 0.04)] +
                                      [((x + (0.03 if int((y - 0.42) / 0.04) % 2 else 0), y), (x + (0.03 if int((y - 0.42) / 0.04) % 2 else 0), y + 0.04)) for y in np.arange(0.42, 0.84, 0.04) for x in np.arange(0.12, 0.78, 0.07)], mw(0.005, 0.002))
            * poly([(0.12, 0.84), (0.12, 0.42), (0.40, 0.40), (0.40, 0.50), (0.62, 0.52), (0.62, 0.60), (0.78, 0.62), (0.78, 0.84)]) * 0.5)
    D(cv, rect(0.20, 0.54, 0.32, 0.66), '#2a2e34', depth=-1)                               # window opening + door
    D(cv, rect(0.46, 0.64, 0.56, 0.84), '#2a2e34', depth=-1)
    for k in range(3):                                                                     # fresh red bricks on the wall top
        S(cv, rect(0.62 + k * 0.05, 0.57, 0.66 + k * 0.05, 0.62), '#c04a2a', bv=0.004, sh=0.2)
    figure(cv, 0.74, 0.62, 0.22, d=-1, pose='work', coat='#2a5a9a', legs='#3a3a40', hat='cap', hatc='#e8c040')
    figure(cv, 0.90, 0.92, 0.36, d=-1, pose='carry', coat='#c86a2a', legs='#3a3a40')
    S(cv, rect(0.81, 0.69, 0.91, 0.73), '#c04a2a', bv=0.004, sh=0.2)
    S(cv, rect(0.05, 0.70, 0.065, 0.94), '#e8e4d8', bv=0.004, sh=0.3)                     # plot marker post
    S(cv, rect(0.03, 0.68, 0.09, 0.73), '#e87a2a', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.30, 0.80, 0.32, 0.94), '#4a6a9a', bv=0.004, sh=0.3)                       # standpipe tap
    S(cv, rect(0.30, 0.80, 0.36, 0.82), '#4a6a9a', bv=0.003, sh=0.2)


@building('information', 'interior')
def hz_adult_day_centre(cv):
    room(cv, '#f0d890', '#b89a5a', fy=0.66)
    S(cv, rect(0.20, 0.08, 0.80, 0.46), '#f4f4ee', bv=0.01, sh=0.35)                       # garden window
    win = rect(0.23, 0.11, 0.77, 0.43)
    cv.over(vgrad('#bfe0f5', '#8ac06a', 0.11, 0.43), win)
    K.tree(cv, 0.38, 0.43, 0.24, kind='round', leaf='#5aa04a')
    K.tree(cv, 0.66, 0.43, 0.18, kind='round', leaf='#6ab05a')
    cv.over('#f4f4ee', union(line([(0.50, 0.11), (0.50, 0.43)], mw(0.014, 0.005)), line([(0.23, 0.27), (0.77, 0.27)], mw(0.012, 0.004))))
    for x, d, c in ((0.18, 1, '#8a5ab0'), (0.82, -1, '#3a7ab0')):                        # two older people seated
        S(cv, rect(x - d * 0.08 - 0.02, 0.62, x - d * 0.08 + 0.02, 0.92), '#9a6a3a', bv=0.004, sh=0.3)
        figure(cv, x, 0.92, 0.42, d=d, pose='sit', coat=c, legs='#4a4a52', hat='hair', hatc='#e8e8e8')
    figure(cv, 0.50, 0.70, 0.34, d=1, pose='offer', coat='#8ac08a', legs='#4a6a4a', hat='bun', hatc='#3a2a1a')
    S(cv, rect(0.20, 0.70, 0.80, 0.75), '#f8f4e8', bv=0.008, gl=0.4, sh=0.45)             # bright table
    S(cv, rect(0.24, 0.75, 0.76, 0.96), '#e8b84a', bv=0.006, sh=0.3)
    S(cv, poly([(0.38, 0.69), (0.62, 0.69), (0.60, 0.72), (0.40, 0.72)]), '#c8302a', bv=0.003, sh=0.2)      # the board game
    cv.over('#f8f4e8', union(*[rect(0.40 + 0.04 * i, 0.695, 0.42 + 0.04 * i, 0.712) for i in range(5)]))
    for x, c in ((0.44, '#2a6ae8'), (0.56, '#f2c23a')):
        S(cv, ell(x, 0.680, 0.012), c, bv=0.003, gl=0.6, sh=0.2)


@building('information', 'city', tod='day')
def hz_charging_hub(cv):
    for x in (0.16, 0.84):
        S(cv, rect(x - 0.015, 0.26, x + 0.015, 0.86), '#e8eaee', bv=0.004, sh=0.3)
    S(cv, poly([(0.04, 0.30), (0.96, 0.18), (0.96, 0.24), (0.04, 0.36)]), '#1e2a48', bv=0.01, gl=0.6, sh=0.5)   # solar canopy
    cv.over('#7a9ad8', lines([((0.04 + 0.092 * i, 0.30 - 0.012 * i), (0.04 + 0.092 * i, 0.36 - 0.012 * i)) for i in range(11)] +
                              [((0.04, 0.33), (0.96, 0.21))], mw(0.005, 0.002)) * poly([(0.04, 0.30), (0.96, 0.18), (0.96, 0.24), (0.04, 0.36)]) * 0.6)
    for i, x in enumerate((0.30, 0.68)):                                                   # charging posts + cars
        S(cv, rrect(x - 0.04, 0.44, x + 0.04, 0.84, 0.02), '#f4f6f8', bv=0.01, gl=0.5, sh=0.4)
        D(cv, rect(x - 0.025, 0.48, x + 0.025, 0.56), '#2a3a2a')
        glowdot(cv, x, 0.60, 0.012, '#3aff7a', 0.9)
        car(cv, x - 0.22 if i == 0 else x - 0.12, x + 0.12 if i == 0 else x + 0.22, 0.92, 0.17, ('#e8eef4', '#3a8a5a')[i], kind='limo', d=-1 if i == 0 else 1)
        thin(cv, line(bez3((x + 0.03, 0.60), (x + 0.12, 0.66), (x + 0.10, 0.70), (x + 0.04, 0.76), n=10), mw(0.014, 0.005)), '#1e1e22', sh=0.1)


@building('information', 'workshop')
def hz_battery_swap_station(cv):
    room(cv, '#3a3e46', '#26282e', fy=0.70, light=0.1)
    cv.add('#e8f0ff', blur(rect(0.10, 0.02, 0.90, 0.06), 0.02) * 0.6)                      # strip light
    S(cv, rect(0.06, 0.60, 0.94, 0.66), '#8a9098', bv=0.008, gl=0.4, sh=0.4)               # the raised platform
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.03, 0.66, x + 0.03, 0.92), '#5a606a', bv=0.006, sh=0.3)
    car(cv, 0.14, 0.86, 0.60, 0.30, '#d8dce2', kind='limo', d=1)
    S(cv, rect(0.30, 0.78, 0.70, 0.86), '#c8ccd4', bv=0.01, gl=0.6, sh=0.45)               # robot cart
    for x in (0.34, 0.66):
        tyre(cv, x, 0.875, 0.025)
    glowdot(cv, 0.66, 0.80, 0.008, '#3aff7a', 0.8)
    S(cv, rect(0.40, 0.72, 0.84, 0.78), '#3ac85a', bv=0.008, gl=0.6, sh=0.35)              # the battery sliding out
    cv.glow(rect(0.40, 0.72, 0.84, 0.78), '#3aff6a', 0.03, 0.35)
    D(cv, union(*[rect(0.44 + 0.08 * k, 0.735, 0.48 + 0.08 * k, 0.765) for k in range(5)]), '#1e6a32')


@building('information', 'workshop')
def hz_ablative_shield_workshop(cv):
    room(cv, '#6a6660', '#4a4640', fy=0.80, light=0.2)
    cx, cy, r = 0.44, 0.48, 0.38
    S(cv, ell(cx, cy, r), rgrad(cx - 0.12, cy - 0.12, 0.6, '#e8d0a0', '#8a6a40'), bv=0.03, gl=0.4, sh=0.5)
    disc = ell(cx, cy, r * 0.92)
    s = 0.045                                                                              # the honeycomb
    edges = Z()
    for j in range(-10, 11):
        for i in range(-10, 11):
            x = cx + i * s * 1.5
            y = cy + j * s * math.sqrt(3) + (s * math.sqrt(3) / 2 if i % 2 else 0)
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                edges = union(edges, ring(x, y, s * 0.92, s * 0.80, mw(0.006, 0.0025)))
    cv.over('#6a4a28', edges * disc * 0.75)
    D(cv, regpoly(cx + 0.09, cy - 0.06, s * 0.8, 6, 0), '#4a4038', depth=-1)              # the empty cell being filled
    S(cv, ring(cx, cy, r, r, mw(0.02, 0.008)), '#a8aeb6', bv=0.006, gl=0.8, sh=0.3)
    P = figure(cv, 0.80, 0.96, 0.52, d=-1, pose='hold', coat='#f2f2ee', legs='#e4e4e0', hat='cap', hatc='#3a5a9a')
    caulk_gun(cv, P, 0.52, d=-1)


@building('information', 'interior')
def hz_pandemic_preparedness_office(cv):
    room(cv, '#eef0f2', '#a8b0b8', fy=0.82)
    S(cv, rect(0.42, 0.08, 0.94, 0.40), '#f8f8f6', bv=0.008, sh=0.35)                     # world map on the wall
    mp = rect(0.44, 0.10, 0.92, 0.38)
    cv.over('#5a8ac8', mp)
    land = union(blur(poly([(0.48, 0.14), (0.58, 0.13), (0.60, 0.22), (0.54, 0.24), (0.50, 0.20)]), 0.004),
                 blur(poly([(0.55, 0.25), (0.59, 0.25), (0.58, 0.36), (0.55, 0.34)]), 0.004),
                 blur(poly([(0.66, 0.13), (0.86, 0.12), (0.88, 0.22), (0.76, 0.26), (0.70, 0.20)]), 0.004),
                 blur(poly([(0.68, 0.22), (0.74, 0.23), (0.74, 0.34), (0.69, 0.32)]), 0.004),
                 blur(ell(0.86, 0.32, 0.03, 0.02), 0.004))
    cv.over('#e8f0e4', land * mp)
    for x, y in ((0.53, 0.18), (0.72, 0.29), (0.80, 0.17), (0.57, 0.30)):
        glowdot(cv, x, y, 0.012, '#e8302a', 0.6)
    ys = shelf_unit(cv, 0.06, 0.38, 0.10, 0.92, col='#7a8a9a', n=3)                        # shelves of boxes and vials
    for j, y in enumerate(ys):
        for k in range(3):
            x = 0.10 + k * 0.095
            if (j + k) % 2:
                S(cv, rect(x - 0.035, y - 0.16 + 0.04, x + 0.035, y - 0.012), '#f8f8f8', bv=0.004, sh=0.3)
                D(cv, rect(x - 0.035, y - 0.09, x + 0.035, y - 0.07), '#2a6ab0')
            else:
                for v in range(3):
                    S(cv, rrect(x - 0.03 + v * 0.025, y - 0.08, x - 0.015 + v * 0.025, y - 0.012, 0.006), '#9ad0f0', bv=0.003, gl=0.8, sh=0.2)
                    D(cv, rect(x - 0.03 + v * 0.025, y - 0.09, x - 0.015 + v * 0.025, y - 0.075), '#2a5ab0')
    for x in (0.56, 0.76):                                                                 # stacked cartons on the floor
        S(cv, rect(x - 0.08, 0.74, x + 0.08, 0.90), '#f2f2f0', bv=0.006, sh=0.4)
        S(cv, rect(x - 0.07, 0.60, x + 0.07, 0.74), '#e8eaec', bv=0.006, sh=0.3)
        D(cv, rect(x - 0.08, 0.80, x + 0.08, 0.82), '#2a6ab0')


@building('information', 'lab')
def hz_maximum_containment_laboratory(cv):
    room(cv, '#cfd8d4', '#7a8a86', fy=0.80, light=0.2)
    S(cv, rect(0.50, 0.24, 0.96, 0.72), '#d8dce0', bv=0.012, gl=0.4, sh=0.45)               # sealed cabinet behind glass
    gl_ = rect(0.54, 0.28, 0.92, 0.56)
    D(cv, gl_, '#2a3a40', depth=-1)
    cv.add('#bfe8ff', gl_ * 0.25)
    cv.add('#ffffff', poly([(0.66, 0.28), (0.72, 0.28), (0.62, 0.56), (0.56, 0.56)]) * 0.25)
    S(cv, rect(0.52, 0.72, 0.94, 0.92), '#b8bcc0', bv=0.008, sh=0.3)
    for k, x in enumerate((0.64, 0.76, 0.86)):
        S(cv, rrect(x - 0.012, 0.42, x + 0.012, 0.54, 0.006), ('#e8a030', '#7ac8e0', '#e8a030')[k], bv=0.003, gl=0.7, sh=0.1)
    P = figure(cv, 0.36, 0.94, 0.70, d=1, pose='hold', coat='#2a5ad8', legs='#2450c0', hat='spacehelm', hatc='#2a5ad8')
    cv.add('#cfefff', ell(P['h'][0] + 0.02, P['h'][1], 0.045, 0.04) * 0.4)
    pts = [(0.20 + 0.03 * math.sin(t * 2.2), 0.0 + t * 0.075) for t in np.linspace(0, 6, 60)]  # coiled yellow air hose
    pts.append((P['p'][0], P['p'][1]))
    thin(cv, line(pts, mw(0.016, 0.006)), '#f2c41a', sh=0.25)


@building('information', 'interior')
def hz_freight_forwarders_office(cv):
    room(cv, '#c8b49a', '#7a6248', fy=0.70)
    S(cv, rect(0.08, 0.06, 0.92, 0.54), '#5a4a3a', bv=0.01, sh=0.35)                       # big window onto the port
    win = rect(0.11, 0.09, 0.89, 0.51)
    cv.over(vgrad('#a8d0ee', '#e4eef4', 0.09, 0.40), win)
    cv.over('#4a6a8a', rect(0.11, 0.40, 0.89, 0.51) * win)
    cols = ('#c8302a', '#2a5aa8', '#e8a030', '#3a8a5a', '#c8302a', '#2a5aa8')
    for r_ in range(3):
        for c in range(6):
            x = 0.13 + c * 0.075 + (0.03 if r_ % 2 else 0)
            y = 0.44 - r_ * 0.05
            if x < 0.62:
                D(cv, rect(x, y - 0.045, x + 0.07, y), cols[(r_ * 2 + c) % 6], ol=0.4)
    for x in (0.70, 0.84):                                                                 # gantry crane
        thin(cv, line([(x, 0.18), (x, 0.47)], mw(0.014, 0.005)), '#e8b030', sh=0)
    thin(cv, line([(0.60, 0.18), (0.89, 0.18)], mw(0.016, 0.006)), '#e8b030', sh=0)
    thin(cv, line([(0.66, 0.18), (0.66, 0.30)], mw(0.005, 0.002)), '#2a2a2a', sh=0)
    D(cv, rect(0.62, 0.30, 0.70, 0.345), '#2a5aa8', ol=0.4)
    S(cv, rect(0.0, 0.70, 1.0, 0.78), '#7a5434', bv=0.01, gl=0.4, sh=0.45)                  # desk with papers + stamp
    S(cv, rect(0.04, 0.78, 0.96, 1.0), '#5a3a22', bv=0.008, sh=0.3)
    for i, (x, a) in enumerate(((0.22, -8), (0.36, 5), (0.48, -3))):
        S(cv, rot(rect(x - 0.08, 0.68, x + 0.08, 0.745), a, x, 0.71), '#f8f6ee', bv=0.003, gl=0.2, sh=0.3)
        cv.over('#7a7a80', rot(lines([((x - 0.06, 0.69 + 0.012 * k), (x + 0.04, 0.69 + 0.012 * k)) for k in range(4)], mw(0.004, 0.0015)), a, x, 0.71) * 0.6)
    D(cv, rot(ell(0.34, 0.71, 0.03, 0.015), 5, 0.36, 0.71), '#c8302a', ol=0.2)
    S(cv, rect(0.70, 0.62, 0.78, 0.69), '#2a2a2e', bv=0.006, gl=0.5, sh=0.3)              # rubber stamp
    S(cv, ell(0.74, 0.60, 0.03, 0.035), '#7a4a2a', bv=0.008, gl=0.6, sh=0.2)
    S(cv, rect(0.82, 0.66, 0.94, 0.70), '#c8302a', bv=0.004, gl=0.4, sh=0.3)


@building('information', 'city', tod='day')
def hz_parcel_locker_bank(cv):
    S(cv, rect(0.04, 0.10, 0.96, 0.90), '#3a3e46', bv=0.012, gl=0.3, sh=0.5)               # the locker bank
    cols = ('#f2c21a', '#a8acb4')
    for c in range(5):
        for r_ in range(4):
            x0, y0 = 0.07 + c * 0.18, 0.13 + r_ * 0.19
            if c == 2 and r_ in (1, 2):
                continue
            if (c, r_) == (3, 2):
                D(cv, rect(x0, y0, x0 + 0.16, y0 + 0.17), '#141418', depth=-1)              # the open door
                parcel(cv, x0 + 0.08, y0 + 0.11, 0.11)
                S(cv, poly([(x0 + 0.16, y0), (x0 + 0.22, y0 - 0.02), (x0 + 0.22, y0 + 0.19), (x0 + 0.16, y0 + 0.17)]), cols[(c + r_) % 2], bv=0.004, gl=0.4, sh=0.4)
                continue
            S(cv, rect(x0, y0, x0 + 0.16, y0 + 0.17), cols[(c + r_) % 2], bv=0.006, gl=0.4, sh=0.15, ol=0.4)
            D(cv, rect(x0 + 0.12, y0 + 0.07, x0 + 0.14, y0 + 0.10), '#2a2a2e')
    S(cv, rect(0.43, 0.32, 0.57, 0.68), '#1e2026', bv=0.006, gl=0.4, sh=0.2)               # keypad screen
    D(cv, rect(0.445, 0.34, 0.555, 0.44), '#5ac8f0', gl=0.8)
    cv.glow(rect(0.445, 0.34, 0.555, 0.44), '#5ac8f0', 0.02, 0.4)
    for i in range(3):
        for j in range(3):
            D(cv, rect(0.455 + i * 0.033, 0.48 + j * 0.05, 0.48 + i * 0.033, 0.515 + j * 0.05), '#c8ccd4')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zm', procs=4)
