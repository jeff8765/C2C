"""Round 11 "Grandeur" - technology icons of thread LA (the Fathom), painter r11-art-t2.
hz_tech_submarine_cables is the art lead's sample scene (icons_r11_sample.py), taken over unchanged.

    python icons_r11_tech_la.py [ids] [--procs 4]      -> art/out/r11_tech_la/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'LA'


def bubbles(cv, pts, col='#e0f8ff'):
    for (x, y, r) in pts:
        cv.add(col, ring(x, y, r, r, mw(0.007, 0.003)) * 0.8)
        cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.35, r * 0.25) * 0.8)


def water(cv, top, c0='#3a9a8a', c1='#0a3a3a'):
    cv.over(vgrad(c0, c1, top, 1.0), rect(-1, top, 2, 2))
    cv.add('#ffffff', line([(x, top + 0.006 * math.sin(x * 40)) for x in np.linspace(-0.05, 1.05, 50)], mw(0.008, 0.003)) * 0.5)


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_diving_bell(cv):
    # a bronze diving bell lowered on its rope into green water, a diver breathing the air trapped inside
    S(cv, union(rect(0.10, 0.08, 0.80, 0.13), rect(0.10, 0.08, 0.16, 0.40)), '#7a5030', bv=0.01, gl=0.4, sh=0.4)      # the timber crane arm
    S(cv, ell(0.72, 0.12, 0.035), '#5a3a22', bv=0.008, gl=0.4, sh=0.3)
    water(cv, 0.40, '#4aa070', '#0e3a2a')
    cx = 0.66
    thin(cv, line([(0.72, 0.15), (cx, 0.36)], mw(0.014, 0.006)), '#c8a46a', sh=0.3)
    bellm = poly([(cx - 0.10, 0.38), (cx + 0.10, 0.38)] + [(cx + 0.10 + 0.12 * t ** 1.5, 0.38 + 0.36 * t) for t in np.linspace(0, 1, 10)] +
                 [(cx - 0.10 - 0.12 * t ** 1.5, 0.38 + 0.36 * t) for t in np.linspace(1, 0, 10)])
    S(cv, union(bellm, ell(cx, 0.38, 0.10, 0.04)), hgrad('#f0c070', '#7a4a14', cx - 0.22, cx + 0.22), bv=0.03, gl=0.8, sh=0.45)
    S(cv, ell(cx, 0.745, 0.22, 0.05), '#1a1410', bv=0.006, gl=0.3, sh=0, depth=-1)
    S(cv, ell(cx - 0.02, 0.73, 0.04), SKINS[2], bv=0.01, gl=0.3, sh=0.2)                     # the diver's head below the rim
    person(cv, cx - 0.02, 0.94, 0.26, d=-1, pose='stand', coat='#e8dcc0', head='hair', skin=SKINS[2])
    D(cv, union(rect(cx - 0.20, 0.62, cx + 0.20, 0.645), rect(cx - 0.11, 0.46, cx + 0.11, 0.48)), '#c89040')
    bubbles(cv, [(cx + 0.24, 0.66, 0.02), (cx + 0.26, 0.58, 0.015), (cx + 0.22, 0.50, 0.018), (cx - 0.28, 0.62, 0.014), (0.18, 0.54, 0.012)])


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_helmet_diving(cv):
    # the copper-and-brass diving helmet: three windows, the bolted breastplate, the air hose
    cx, cy = 0.46, 0.42
    S(cv, line(bez((cx + 0.18, cy - 0.10), (0.92, 0.10), (0.86, 0.56), 20), mw(0.05, 0.02)), '#3a3a3a', bv=0.015, gl=0.5, sh=0.4)    # the hose
    corselet = union(ell(cx, 0.78, 0.36, 0.14) * band(0.62, 0.86), rect(cx - 0.36, 0.78, cx + 0.36, 0.86))
    S(cv, corselet, hgrad('#f0c070', '#8a5a18', cx - 0.36, cx + 0.36), bv=0.025, gl=0.8, sh=0.45)
    for a in np.linspace(195, 345, 8):
        D(cv, ell(cx + 0.30 * math.cos(math.radians(a)) * 1.0, 0.80 + 0.10 * math.sin(math.radians(a)), 0.014), '#5a3a10')
    S(cv, ell(cx, cy, 0.24), rgrad(cx - 0.08, cy - 0.10, 0.34, '#ffe0a0', '#9a5a1a'), bv=0.05, gl=0.95, sh=0.45)
    for (x, y, r) in ((cx, cy + 0.02, 0.10), (cx - 0.20, cy, 0.05), (cx + 0.20, cy, 0.05)):
        S(cv, ell(x, y, r + 0.02), '#c8903a', bv=0.012, gl=0.9, sh=0.3)
        S(cv, ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.4, '#7ac0e0', '#0a2a4a'), bv=0.012, gl=0.9, sh=0, ol=0.5)
    cv.over('#c8903a', union(rect(cx - 0.005, cy - 0.08, cx + 0.005, cy + 0.12), rect(cx - 0.10, cy + 0.015, cx + 0.10, cy + 0.025)) * ell(cx, cy + 0.02, 0.10))
    S(cv, union(rect(cx - 0.04, cy - 0.30, cx + 0.04, cy - 0.22), ell(cx, cy - 0.30, 0.05, 0.02)), '#c8903a', bv=0.008, gl=0.8, sh=0.3)


@tech('industrial', thread=T)
def hz_tech_submarine_cables(cv):
    cable_section(cv, 0.46, 0.46, 0.66)
    S(cv, line(bez((0.66, 0.62), (0.80, 0.82), (0.92, 0.70), 20), 0.07), '#2a2a2a', bv=0.02, gl=0.4, sh=0.3)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_offshore_engineering(cv):
    # a steel platform on four legs in a grey storm sea, its gas flare burning at the end of the boom
    cv.over(vgrad('#5a6a78', '#2a3440', 0.0, 0.62), band(-1, 0.62) * 0.6)
    water(cv, 0.66, '#4a6a7a', '#1a2a34')
    for x, w in ((0.24, 0.035), (0.40, 0.03), (0.58, 0.03), (0.72, 0.035)):
        S(cv, rect(x - w / 2, 0.50, x + w / 2, 0.92), '#c8a040', bv=0.006, gl=0.5, sh=0.35)
    cv.over('#8a7030', lines([((0.24, 0.56), (0.40, 0.74)), ((0.40, 0.56), (0.24, 0.74)), ((0.58, 0.56), (0.72, 0.74)), ((0.72, 0.56), (0.58, 0.74)),
                              ((0.40, 0.62), (0.58, 0.62))], mw(0.01, 0.004)))
    S(cv, rect(0.14, 0.42, 0.82, 0.52), vgrad('#a8b0b8', '#5a6470', 0.42, 0.52), bv=0.012, gl=0.5, sh=0.45)
    S(cv, rect(0.20, 0.32, 0.42, 0.42), '#e8e4dc', bv=0.01, gl=0.5, sh=0.35)
    D(cv, union(*[rect(x, 0.35, x + 0.03, 0.38) for x in (0.23, 0.29, 0.35)]), '#2a3a4a')
    S(cv, poly([(0.54, 0.42), (0.66, 0.42), (0.61, 0.12), (0.59, 0.12)]), '#d8dce2', bv=0.006, gl=0.6, sh=0.35)       # the derrick
    cv.over('#5a6470', lines([((0.55 + 0.005 * i, 0.40 - 0.07 * i), (0.65 - 0.005 * i, 0.33 - 0.07 * i)) for i in range(4)], mw(0.006, 0.0025)) * 0.8)
    S(cv, line([(0.78, 0.44), (0.94, 0.26)], mw(0.016, 0.006)), '#9aa2ac', bv=0.004, gl=0.6, sh=0.3)
    K.flame(cv, 0.94, 0.26, 0.12)
    for (x, y) in ((0.18, 0.66), (0.50, 0.68), (0.80, 0.66)):
        puffs(cv, [(x, y - 0.01, 0.03), (x + 0.03, y - 0.03, 0.025)], col='#ffffff', a=0.7)


@tech('atomic', thread=T)
def hz_tech_underwater_habitats(cv):
    # a yellow sea-floor habitat on its legs over a coral reef, a diver at the open hatch
    cv.over(vgrad('#3ac0c8', '#0a4a6a', 0.0, 1.0), rect(-1, -1, 2, 2) * 0.9)
    for i in range(4):
        x = 0.1 + 0.25 * i
        cv.add('#bff8ff', blur(poly([(x - 0.02, 0.0), (x + 0.03, 0.0), (x + 0.14, 0.9), (x + 0.05, 0.9)]), 0.03) * 0.12)
    cv.over(vgrad('#d8c890', '#8a7a50', 0.78, 1.0), band(0.80, 1.02))
    for (x, h, c) in ((0.10, 0.12, '#f08a8a'), (0.20, 0.08, '#f0a050'), (0.62, 0.10, '#e86aa0'), (0.90, 0.12, '#f08a8a')):
        for k in (-1, 0, 1):
            S(cv, taper([(x, 0.84), (x + k * 0.04, 0.84 - h)], 0.025, 0.012), c, bv=0.006, gl=0.4, sh=0.2)
    for x in (0.26, 0.42, 0.58, 0.74):
        S(cv, line([(x, 0.62), (x + (0.02 if x > 0.5 else -0.02), 0.84)], mw(0.016, 0.006)), '#5a5a62', bv=0.004, gl=0.5, sh=0.3)
    hab = union(rect(0.22, 0.40, 0.78, 0.62), ell(0.22, 0.51, 0.06, 0.11), ell(0.78, 0.51, 0.06, 0.11))
    S(cv, hab, vgrad('#ffe060', '#c8901a', 0.40, 0.62), bv=0.035, gl=0.8, sh=0.45)
    for x in (0.34, 0.46, 0.58, 0.70):
        S(cv, ell(x, 0.48, 0.025), '#ffe8a8', bv=0.006, gl=0.9, sh=0, ol=0.6)
        cv.glow(ell(x, 0.48, 0.02), '#fff0b0', 0.02, 0.5)
    S(cv, ell(0.30, 0.60, 0.05, 0.018), '#2a2a2a', bv=0.004, gl=0.3, sh=0, depth=-1)                       # the hatch underneath
    person(cv, 0.30, 0.82, 0.26, d=1, pose='raise', coat='#1a1a22', legs='#1a1a22', head='hood', headc='#1a1a22', skin='#1a1a22')
    bubbles(cv, [(0.36, 0.34, 0.015), (0.40, 0.26, 0.02), (0.37, 0.18, 0.016)])


@tech('atomic', thread=T)
def hz_tech_saturation_diving(cv):
    # a pressurised diving bell, lit from inside, lowered on its umbilical from the ship's crane into black water
    S(cv, poly([(0.0, 0.10), (0.56, 0.10), (0.50, 0.22), (0.0, 0.22)]), '#3a4250', bv=0.012, gl=0.4, sh=0.4)       # the ship's stern
    S(cv, line([(0.40, 0.10), (0.62, 0.02), (0.66, 0.06)], mw(0.03, 0.012)), '#e8a020', bv=0.008, gl=0.6, sh=0.35)
    water(cv, 0.24, '#1a3a4a', '#020608')
    cx, cy = 0.62, 0.58
    thin(cv, line([(0.66, 0.06), (cx, cy - 0.20)], mw(0.012, 0.005)), '#c8ccd2', sh=0.2)
    thin(cv, line(bez((0.60, 0.10), (0.52, 0.30), (cx - 0.04, cy - 0.19), 14), mw(0.012, 0.005)), '#2a2a2a', sh=0.2)
    cv.glow(ell(cx, cy, 0.2), '#ffd890', 0.08, 0.35)
    S(cv, ell(cx, cy, 0.18), rgrad(cx - 0.06, cy - 0.06, 0.26, '#ffe070', '#a86a0a'), bv=0.05, gl=0.8, sh=0.45)
    S(cv, union(rect(cx - 0.05, cy - 0.22, cx + 0.05, cy - 0.16), rect(cx - 0.14, cy + 0.14, cx + 0.14, cy + 0.20)), '#6a6e76', bv=0.008, gl=0.6, sh=0.3)
    D(cv, rect(cx - 0.18, cy + 0.035, cx + 0.18, cy + 0.05) * ell(cx, cy, 0.18), '#8a5a0a')
    for (x, y, r) in ((cx - 0.11, cy - 0.01, 0.025), (cx - 0.02, cy - 0.03, 0.035), (cx + 0.09, cy - 0.02, 0.025)):
        S(cv, ell(x, y, r + 0.01), '#c8903a', bv=0.006, gl=0.8, sh=0.2)
        cv.over('#fff6c8', ell(x, y, r))
        cv.glow(ell(x, y, r), '#ffe8a0', 0.03, 0.8)
    cv.over('#5a3a0a', union(*[ell(cx + 0.17 * math.cos(math.radians(a)), cy + 0.17 * math.sin(math.radians(a)), 0.008) for a in range(0, 360, 30)]) * 0.8)


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_extraterrestrial_submersibles(cv):
    # a slender submarine gliding through a sea of liquid methane under Titan's orange haze, Saturn low behind it
    cv.over(vgrad('#c8782a', '#e8a850', 0.0, 0.50), band(-1, 0.52))
    K.planet(cv, 0.72, 0.42, 0.16, 'saturn')
    cv.over('#e8a850', band(0.30, 0.52) * 0.55)
    cv.over(vgrad('#6a3a10', '#1a0c04', 0.50, 1.0), band(0.50, 1.02))
    cv.add('#ffd090', line([(x, 0.51 + 0.004 * math.sin(x * 30)) for x in np.linspace(-0.05, 1.05, 40)], mw(0.008, 0.003)) * 0.6)
    cx, cy = 0.44, 0.70
    body = union(ell(cx, cy, 0.34, 0.06), poly([(cx - 0.32, cy), (cx - 0.44, cy - 0.06), (cx - 0.44, cy + 0.06)]))
    S(cv, body, vgrad('#e8e0d0', '#7a6a58', cy - 0.06, cy + 0.06), bv=0.03, gl=0.7, sh=0.45)
    S(cv, poly([(cx - 0.04, cy - 0.05), (cx + 0.10, cy - 0.05), (cx + 0.06, cy - 0.14), (cx + 0.0, cy - 0.14)]), '#d8d0c0', bv=0.008, gl=0.6, sh=0.3)    # the dorsal fin
    thin(cv, line([(cx + 0.03, cy - 0.14), (cx + 0.03, cy - 0.26)], mw(0.008, 0.003)), '#d8d0c0', sh=0.2)
    S(cv, ell(cx + 0.03, cy - 0.27, 0.035, 0.012), '#e8e4dc', bv=0.004, gl=0.7, sh=0.2)
    glowdot(cv, cx + 0.32, cy + 0.01, 0.014, '#fff4c0', 0.9)
    cv.add('#fff0c0', blur(poly([(cx + 0.33, cy + 0.01), (cx + 0.60, cy - 0.04), (cx + 0.60, cy + 0.10)]), 0.03) * 0.3)


if __name__ == '__main__':
    run('icons_r11_tech_la', ICONS, 'r11_tech_la', procs=4)
