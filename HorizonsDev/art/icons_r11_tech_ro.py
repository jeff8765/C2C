"""Round 11 "Grandeur" - technology icons of thread RO (the Harbor). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_ro.py [ids] [--procs 4]      -> art/out/r11_tech_ro/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RO'


def wavy(cv, m, y0, y1, col='#e8f4ff', a=0.55, k=40):
    cv.over(col, m * lines([[(x, y + 0.01 * math.sin(x * k + y * 30)) for x in np.linspace(-0.05, 1.05, 30)] for y in np.arange(y0, y1, 0.04)], mw(0.008, 0.003)) * a)


# ------------------------------------------------------------------------------------------------ the Harbor (6)
@tech('classical', thread=T)
def hz_tech_artificial_harbors(cv):
    # a harbour built into the open sea: two curved moles of Roman sea-concrete and a light at the mouth (as at Portus)
    sea = rrect(0.06, 0.06, 0.94, 0.80, 0.06)
    cv.over(vgrad('#5a9ac8', '#2a5a8a', 0.06, 0.80), sea)
    wavy(cv, sea, 0.10, 0.80)
    S(cv, poly([(0.04, 0.74), (0.96, 0.70), (0.96, 0.92), (0.04, 0.92)]), vgrad('#d8b47a', '#a8844a', 0.70, 0.92), bv=0.01, gl=0.2, sh=0.4)
    basin = ell(0.50, 0.56, 0.26, 0.20)
    cv.over(vgrad('#7ab8d8', '#3a7aa8', 0.36, 0.76), basin)
    st = '#c8b48a'
    S(cv, arc(0.50, 0.56, 0.30, 0.24, 120, 258, 0.05), st, bv=0.012, gl=0.3, sh=0.4)
    S(cv, arc(0.50, 0.56, 0.30, 0.24, 282, 420, 0.05), st, bv=0.012, gl=0.3, sh=0.4)
    tx, ty = 0.50 + 0.30 * math.cos(math.radians(282)), 0.56 + 0.24 * math.sin(math.radians(282))
    S(cv, union(rect(tx - 0.03, ty - 0.16, tx + 0.03, ty), rect(tx - 0.04, ty - 0.02, tx + 0.04, ty + 0.02)), '#f2ecdc', bv=0.008, gl=0.3, sh=0.35)
    flame(cv, tx, ty - 0.21, 0.08)
    S(cv, poly([(0.40, 0.58), (0.56, 0.58), (0.53, 0.62), (0.42, 0.62)]), '#5a3420', bv=0.006, gl=0.3, sh=0.2)
    S(cv, poly([(0.47, 0.50), (0.47, 0.58), (0.53, 0.58)]), '#f0e6cc', bv=0.004, gl=0.3, sh=0.1)


@tech('renaissance', thread=T)
def hz_tech_enclosed_docks(cv):
    # a wet dock: lock gates hold the water at high tide, so ships lie afloat at any state of the tide
    for x in (0.38, 0.60):
        thin(cv, line([(x, 0.04), (x, 0.40)], mw(0.016, 0.006)), '#5a3a20', sh=0.2)
        for y, w in ((0.12, 0.10), (0.24, 0.12)):
            thin(cv, line([(x - w, y), (x + w, y)], mw(0.012, 0.005)), '#5a3a20', sh=0.1)
    cv.over(vgrad('#3a6a8a', '#1a3a5a', 0.36, 0.44), rect(0.22, 0.38, 0.74, 0.44))
    for x0, x1 in ((0.04, 0.24), (0.72, 0.92)):
        S(cv, rect(x0, 0.30, x1, 0.92), vgrad('#b8ac98', '#6a6052', 0.30, 0.92), bv=0.012, gl=0.2, sh=0.4)
        cv.over('#5a5044', lines([((x0, y), (x1, y)) for y in np.arange(0.38, 0.92, 0.08)], mw(0.006, 0.0025)) * 0.6)
    for k, (xa, xb) in ((-1, (0.24, 0.49)), (1, (0.49, 0.72))):
        leaf = poly([(xa, 0.40), (xb, 0.42 if k < 0 else 0.42), (xb, 0.86), (xa, 0.88)]) if k < 0 else poly([(xa, 0.42), (xb, 0.40), (xb, 0.88), (xa, 0.86)])
        S(cv, leaf, hgrad('#9a6a3a', '#5a3a1e', xa, xb), bv=0.01, gl=0.3, sh=0.3)
        cv.over('#3a2410', lines([((xa, y), (xb, y)) for y in (0.54, 0.68, 0.80)], mw(0.01, 0.004)) * leaf * 0.7)
    for k in (-1, 1):
        S(cv, taper([(0.49 - k * 0.02, 0.40), (0.49 - k * 0.40, 0.34)], 0.035, 0.03), '#7a5030', bv=0.008, gl=0.4, sh=0.35)
    cv.over(vgrad('#6a9ab8', '#2a4a6a', 0.86, 1.0), band(0.88, 1.02) * rect(0.0, 0, 1.0, 1))


@tech('industrial', thread=T)
def hz_tech_free_ports(cv):
    # a free port: the key of the customs house laid over the cargo it no longer taxes
    S(cv, union(rrect(0.12, 0.40, 0.70, 0.84, 0.10)), rgrad(0.36, 0.52, 0.5, '#c87a4a', '#7a3a1e'), bv=0.04, gl=0.3, sh=0.45)
    rope = '#e8d4a0'
    D(cv, union(line([(0.12, 0.58), (0.70, 0.60)], mw(0.016, 0.006)), line([(0.12, 0.70), (0.70, 0.72)], mw(0.016, 0.006)), line([(0.40, 0.40), (0.42, 0.84)], mw(0.016, 0.006))), rope)
    gold = '#f0c040'
    shaft = taper([(0.24, 0.66), (0.80, 0.22)], 0.05, 0.05)
    S(cv, shaft, gold, bv=0.012, gl=0.85, sh=0.45)
    S(cv, sub(ell(0.20, 0.70, 0.12), ell(0.20, 0.70, 0.06)), hgrad('#fff0a0', '#b8861e', 0.08, 0.32), bv=0.016, gl=0.9, sh=0.45)
    S(cv, rot(union(rect(0.70, 0.24, 0.76, 0.36), rect(0.62, 0.30, 0.68, 0.38)), 38, 0.72, 0.28), gold, bv=0.008, gl=0.85, sh=0.3)
    S(cv, rot(rect(0.28, 0.60, 0.36, 0.66), 38, 0.32, 0.63), '#d8a830', bv=0.006, gl=0.8, sh=0.1)


@tech('atomic', thread=T)
def hz_tech_coastal_engineering(cv):
    # the sea dike in section: stone-clad sea slope, clay over a sand core, the polder lying below sea level
    sea = poly([(0.0, 0.50), (0.30, 0.50), (0.12, 0.86), (0.0, 0.86)])
    cv.over(vgrad('#3a7ab0', '#163a6a', 0.46, 0.86), sea)
    for i in range(3):
        x = 0.05 + i * 0.09
        S(cv, poly([(x - 0.05, 0.50), (x, 0.43), (x + 0.04, 0.47), (x + 0.05, 0.50)]), '#e8f4ff', bv=0.006, gl=0.5, sh=0, ol=0.3)
    cv.over('#e8f4ff', sea * lines([((0.0, y), (0.3, y)) for y in (0.58, 0.66, 0.74)], mw(0.008, 0.003)) * 0.4)
    S(cv, rect(0.70, 0.76, 1.0, 0.86), vgrad('#7ab84a', '#4a8a2a', 0.76, 0.86), bv=0.006, gl=0.2, sh=0.2)
    cv.over('#5a9ac8', rect(0.80, 0.77, 0.86, 0.80))
    dike = poly([(0.06, 0.86), (0.34, 0.40), (0.54, 0.40), (0.86, 0.86)])
    S(cv, dike, '#d8b878', bv=0.01, gl=0.2, sh=0.45)
    cv.over('#8a6a4a', sub(dike, poly([(0.20, 0.86), (0.39, 0.50), (0.50, 0.50), (0.72, 0.86)])))
    stone = poly([(0.06, 0.86), (0.34, 0.40), (0.38, 0.40), (0.12, 0.86)])
    S(cv, stone, '#7a7e86', bv=0.008, gl=0.4, sh=0)
    cv.over('#4a4e56', lines([((0.08 + 0.035 * i, 0.82 - 0.058 * i), (0.14 + 0.035 * i, 0.82 - 0.058 * i)) for i in range(8)], mw(0.008, 0.003)) * stone)
    cv.over('#5aa03a', union(rect(0.34, 0.38, 0.54, 0.42), poly([(0.54, 0.40), (0.86, 0.86), (0.81, 0.86), (0.52, 0.42)])))
    S(cv, rect(0.0, 0.86, 1.0, 0.94), '#6a5a42', bv=0.006, gl=0.1, sh=0.2)


@tech('atomic', thread=T)
def hz_tech_ocean_launch_platforms(cv):
    # a rocket climbing from a launch platform anchored at sea, near the equator
    cv.over(vgrad('#3a7ab0', '#163a6a', 0.76, 1.0), band(0.76, 1.02))
    wavy(cv, band(0.76, 1.02), 0.80, 1.0)
    for x in (0.24, 0.40, 0.58, 0.72):
        S(cv, rect(x - 0.02, 0.66, x + 0.02, 0.90), '#c8b040', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.16, 0.62, 0.80, 0.68), vgrad('#e8ecf0', '#7a8088', 0.62, 0.68), bv=0.01, gl=0.6, sh=0.4)
    S(cv, union(rect(0.66, 0.24, 0.70, 0.62), rect(0.74, 0.24, 0.78, 0.62)), '#c83a2a', bv=0.006, gl=0.5, sh=0.3)
    cv.over('#c83a2a', lines([((0.66, y), (0.78, y + 0.05)) for y in np.arange(0.26, 0.60, 0.07)], mw(0.008, 0.003)))
    puffs(cv, [(0.30, 0.60, 0.07), (0.44, 0.62, 0.08), (0.58, 0.60, 0.06), (0.22, 0.56, 0.05)], col='#f2f0ea', a=0.9)
    fire_jet(cv, (0.44, 0.50), (0.44, 0.62), 0.03, 0.07)
    S(cv, union(rect(0.40, 0.14, 0.48, 0.50), poly([(0.40, 0.14), (0.44, 0.04), (0.48, 0.14)])), hgrad('#ffffff', '#9aa0a8', 0.40, 0.48), bv=0.012, gl=0.8, sh=0.4)
    D(cv, rect(0.40, 0.30, 0.48, 0.33), '#2a2a30')


@tech('nanotech', thread=T, field='moon')
def hz_tech_lunar_landing_fields(cv):
    # a sintered landing pad on the Moon, ringed with lights, a lander settling onto it
    S(cv, ell(0.46, 0.82, 0.38, 0.09), vgrad('#b8b8b0', '#6a6a64', 0.73, 0.91), bv=0.01, gl=0.3, sh=0.3)
    D(cv, ring(0.46, 0.82, 0.24, 0.055, mw(0.012, 0.005)), '#e8e8e0')
    for i in range(12):
        a = math.radians(i * 30)
        glowdot(cv, 0.46 + 0.34 * math.cos(a), 0.82 + 0.08 * math.sin(a), 0.010, '#5ab0ff', 1.0)
    cv.over('#c8c0b0', blur(ell(0.46, 0.80, 0.30, 0.05), 0.02) * 0.6)
    cv.add('#ffc870', blur(poly([(0.42, 0.56), (0.50, 0.56), (0.56, 0.78), (0.36, 0.78)]), 0.02) * 0.4)
    cx, cy = 0.46, 0.44
    for k in (-1, 1):
        S(cv, line([(cx + k * 0.08, cy + 0.06), (cx + k * 0.20, cy + 0.20)], mw(0.016, 0.006)), '#c8ccd2', bv=0.004, gl=0.7, sh=0.3)
        S(cv, ell(cx + k * 0.20, cy + 0.21, 0.04, 0.012), '#c8ccd2', bv=0.004, gl=0.7, sh=0.2)
    S(cv, poly([(cx - 0.14, cy + 0.08), (cx + 0.14, cy + 0.08), (cx + 0.11, cy - 0.04), (cx - 0.11, cy - 0.04)]), rgrad(cx - 0.04, cy, 0.18, '#ffe08a', '#a8741a'), bv=0.012, gl=0.9, sh=0.4)
    S(cv, union(rect(cx - 0.08, cy - 0.16, cx + 0.08, cy - 0.04), ell(cx, cy - 0.16, 0.08, 0.03)), hgrad('#f4f6f8', '#8a9098', cx - 0.08, cx + 0.08), bv=0.012, gl=0.8, sh=0.35)
    D(cv, rect(cx - 0.03, cy - 0.12, cx + 0.03, cy - 0.08), '#2a3a5a')


if __name__ == '__main__':
    run('icons_r11_tech_ro', ICONS, 'r11_tech_ro', procs=4)
