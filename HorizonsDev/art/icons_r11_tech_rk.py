"""Round 11 "Grandeur" - technology icons of thread RK (the Kiln). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rk.py [ids] [--procs 4]      -> art/out/r11_tech_rk/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RK'

SPECTRUM = ('#e83a3a', '#f08a2a', '#f4d83a', '#5ac84a', '#3a8ae8', '#6a4ac8')


# ------------------------------------------------------------------------------------------------ the Kiln (7)
@tech('medieval', thread=T)
def hz_tech_porcelain_making(cv):
    # Jingdezhen blue-and-white: a cobalt-painted vase before the glow of the kiln mouth
    cv.add('#ff8a2a', blur(union(rect(0.18, 0.40, 0.78, 0.92), ell(0.48, 0.40, 0.30, 0.22)), 0.06) * 0.35)
    vase(cv, 0.46, 0.50, 0.74)
    vase(cv, 0.20, 0.80, 0.22, kind='bowl')


@tech('renaissance', thread=T)
def hz_tech_plate_glass(cv):
    # cast plate glass: molten glass poured on an iron table and rolled flat, still glowing at one edge
    S(cv, poly([(0.04, 0.56), (0.80, 0.42), (0.96, 0.62), (0.18, 0.80)]), vgrad('#5a5e66', '#22242a', 0.42, 0.80), bv=0.016, gl=0.6, sh=0.45)
    S(cv, poly([(0.18, 0.80), (0.96, 0.62), (0.96, 0.68), (0.18, 0.86)]), '#2a2c32', bv=0.008, gl=0.4, sh=0.3)
    for x, y in ((0.22, 0.84), (0.90, 0.66)):
        S(cv, rect(x - 0.025, y, x + 0.025, y + 0.10), '#2a2c32', bv=0.006, gl=0.4, sh=0.3)
    gl_ = poly([(0.14, 0.54), (0.76, 0.43), (0.88, 0.60), (0.24, 0.72)])
    S(cv, gl_, vgrad('#e4f6ff', '#8ac0dc', 0.43, 0.72), bv=0.006, gl=0.95, sh=0.2, ol=0.45)
    edge = poly([(0.76, 0.43), (0.88, 0.60), (0.80, 0.615), (0.69, 0.445)])
    cv.over(hgrad('#8ac0dc', '#ffb040', 0.70, 0.88), edge * 0.95)
    cv.glow(line([(0.77, 0.44), (0.88, 0.60)], mw(0.016, 0.006)), '#ff8a2a', 0.04, 1.0)
    cv.add('#ffffff', gl_ * poly([(0.30, 0.52), (0.40, 0.50), (0.46, 0.68), (0.36, 0.70)]) * 0.35)
    S(cv, taper([(0.10, 0.30), (0.58, 0.20)], 0.08, 0.08), hgrad('#9aa0a8', '#3a3e46', 0.1, 0.6), bv=0.03, gl=0.8, sh=0.45)
    for p in ((0.10, 0.30), (0.58, 0.20)):
        S(cv, ell(p[0], p[1], 0.03, 0.045), '#4a4e56', bv=0.008, gl=0.6, sh=0.2)


@tech('industrial', thread=T)
def hz_tech_optical_glass(cv):
    # Fraunhofer's flint glass: a clear lens blank parting white light into its colours
    S(cv, rect(0.70, 0.20, 0.86, 0.78), '#f8f8f4', bv=0.01, gl=0.2, sh=0.45)
    cv.over('#fffbe0', poly([(0.0, 0.40), (0.40, 0.44), (0.40, 0.52), (0.0, 0.50)]) * 0.8)
    for i, c in enumerate(SPECTRUM):
        y0 = 0.44 + i * 0.013
        cv.over(c, poly([(0.42, y0), (0.71, 0.24 + i * 0.085), (0.71, 0.24 + (i + 1) * 0.085), (0.42, y0 + 0.013)]) * 0.75)
    for i, c in enumerate(SPECTRUM):
        S(cv, rect(0.72, 0.24 + i * 0.085, 0.84, 0.24 + (i + 1) * 0.085), c, bv=0.002, gl=0.3, sh=0, ol=0)
    S(cv, union(ell(0.40, 0.48, 0.10, 0.26), rect(0.36, 0.22, 0.40, 0.74), ell(0.36, 0.48, 0.10, 0.26)), vgrad('#c8e8f8', '#6a98b8', 0.22, 0.74), bv=0.02, gl=0.6, sh=0.45, ol=0.45)
    S(cv, ell(0.40, 0.48, 0.10, 0.26), rgrad(0.37, 0.40, 0.25, '#ffffff', '#a8d0e8'), bv=0.04, gl=0.95, sh=0, ol=0.45)
    cv.add('#ffffff', arc(0.39, 0.46, 0.06, 0.18, 200, 260, mw(0.014, 0.006)) * 0.8)
    S(cv, poly([(0.06, 0.78), (0.62, 0.74), (0.66, 0.86), (0.10, 0.90)]), '#7a2a3a', bv=0.02, gl=0.2, sh=0.4)


@tech('atomic', thread=T)
def hz_tech_glass_fiber(cv):
    # glass drawn through the holes of a hot platinum bushing into fine fibres and wound on a drum
    S(cv, rect(0.24, 0.08, 0.72, 0.18), vgrad('#fff0c0', '#d88a2a', 0.08, 0.18), bv=0.01, gl=0.8, sh=0.4)
    cv.glow(rect(0.26, 0.17, 0.70, 0.19), '#ffb040', 0.04, 0.9)
    fib = lines([((0.27 + i * 0.03, 0.19), (0.47 + i * 0.002, 0.52)) for i in range(15)], mw(0.005, 0.002))
    cv.over('#fbfcff', fib * 0.95)
    cv.glow(fib, '#ffffff', 0.01, 0.3)
    S(cv, line([(0.48, 0.52), (0.48, 0.58)], mw(0.016, 0.006)), '#f4f6f8', bv=0.004, gl=0.9, sh=0.1)
    cx, cy = 0.48, 0.70
    S(cv, union(rect(cx - 0.30, cy - 0.12, cx + 0.30, cy + 0.12), ell(cx + 0.30, cy, 0.05, 0.12)), vgrad('#ffffff', '#b8c4cc', cy - 0.12, cy + 0.12), bv=0.03, gl=0.95, sh=0.45)
    cv.over('#c8d4dc', lines([((cx - 0.30 + 0.02 * i, cy - 0.12), (cx - 0.28 + 0.02 * i, cy + 0.12)) for i in range(30)], mw(0.004, 0.0015)) * rect(cx - 0.30, cy - 0.12, cx + 0.30, cy + 0.12) * 0.6)
    S(cv, ell(cx - 0.30, cy, 0.05, 0.12), '#8a9098', bv=0.01, gl=0.7, sh=0.2)
    D(cv, ell(cx - 0.30, cy, 0.02, 0.04), '#3a3e46')


@tech('atomic', thread=T)
def hz_tech_technical_ceramics(cv):
    # engineered ceramics: the ribbed porcelain insulator of the power lines and a ferrite ring magnet
    cx = 0.46
    S(cv, union(rect(cx - 0.04, 0.06, cx + 0.04, 0.16), ell(cx, 0.06, 0.04, 0.015)), hgrad('#c8ccd2', '#5a5e66', cx - 0.04, cx + 0.04), bv=0.008, gl=0.8, sh=0.3)
    S(cv, rect(cx - 0.07, 0.14, cx + 0.07, 0.82), hgrad('#ffffff', '#b8b4aa', cx - 0.07, cx + 0.07), bv=0.02, gl=0.8, sh=0.4)
    for i, y in enumerate(np.linspace(0.20, 0.74, 6)):
        r = 0.22 if i % 2 == 0 else 0.17
        S(cv, union(ell(cx, y + 0.02, r, 0.045), ell(cx, y, r * 0.96, 0.04)), vgrad('#ffffff', '#a8a49a', y - 0.04, y + 0.06), bv=0.02, gl=0.9, sh=0.35)
    S(cv, union(rect(cx - 0.05, 0.80, cx + 0.05, 0.90), ell(cx, 0.90, 0.05, 0.015)), hgrad('#c8ccd2', '#5a5e66', cx - 0.05, cx + 0.05), bv=0.008, gl=0.8, sh=0.3)
    S(cv, sub(ell(0.78, 0.56, 0.12, 0.12), ell(0.78, 0.56, 0.05, 0.05)), rgrad(0.74, 0.52, 0.16, '#5a5a62', '#141418'), bv=0.03, gl=0.6, sh=0.45)


@tech('information', thread=T)
def hz_tech_thermal_protection(cv):
    # a capsule's ablative heat shield meeting the atmosphere in a sheath of plasma
    cx, cy, a = 0.52, 0.42, 35
    for i in range(5):
        cv.over('#ffb060', rot(blur(poly([(cx - 0.06 + i * 0.03, cy - 0.20), (cx + 0.40, cy - 0.30 + i * 0.05), (cx + 0.40, cy - 0.28 + i * 0.05)]), 0.012), 0, cx, cy) * 0.35)
    body = rot(poly([(cx - 0.20, cy + 0.08), (cx + 0.20, cy + 0.08), (cx + 0.08, cy - 0.20), (cx - 0.08, cy - 0.20)]), a, cx, cy)
    sh_ = rot(ell(cx, cy + 0.10, 0.23, 0.06), a, cx, cy)
    plasma = rot(blur(ell(cx, cy + 0.16, 0.34, 0.16) * band(cy + 0.08, 9), 0.03), a, cx, cy)
    cv.glow(plasma, '#ff6a1a', 0.08, 1.0)
    cv.over(rgrad(cx - 0.12, cy + 0.26, 0.4, '#fff0b0', '#e04a10'), plasma * 0.85)
    S(cv, body, hgrad('#e8ecf0', '#5a5e66', cx - 0.2, cx + 0.2), bv=0.02, gl=0.8, sh=0.4)
    S(cv, rot(rect(cx - 0.04, cy - 0.06, cx + 0.04, cy - 0.01), a, cx, cy), '#2a3a5a', bv=0.006, gl=0.8, sh=0)
    S(cv, sh_, rgrad(cx - 0.10, cy + 0.14, 0.24, '#ffd060', '#5a1a08'), bv=0.016, gl=0.5, sh=0.2)


@tech('transhuman', thread=T, field='moon')
def hz_tech_regolith_glass(cv):
    # lunar dust melted by concentrated sunlight into clear glass
    S(cv, ell(0.48, 0.16, 0.30, 0.06), vgrad('#e8f4ff', '#7aa0c0', 0.10, 0.22), bv=0.012, gl=0.9, sh=0.3, ol=0.5)
    cv.over('#5a7a9a', union(*[ring(0.48, 0.16, 0.30 * f, 0.06 * f, mw(0.005, 0.002)) for f in (0.35, 0.6, 0.85)]) * 0.6)
    for k in (-1, 1):
        S(cv, line([(0.48 + k * 0.30, 0.16), (0.48 + k * 0.32, 0.30)], mw(0.016, 0.006)), '#9aa0a8', bv=0.004, gl=0.6, sh=0.3)
    cone = poly([(0.20, 0.18), (0.76, 0.18), (0.49, 0.70)])
    cv.add('#ffd860', blur(cone, 0.02) * 0.45)
    cv.glow(ell(0.49, 0.70, 0.05, 0.03), '#ffb040', 0.08, 1.0)
    S(cv, ell(0.49, 0.71, 0.07, 0.035), rgrad(0.48, 0.70, 0.08, '#fff8c0', '#e0601a'), bv=0.012, gl=0.8, sh=0.3)
    S(cv, ell(0.24, 0.76, 0.06), rgrad(0.22, 0.74, 0.08, '#ffffff', '#7ab8d8'), bv=0.03, gl=0.95, sh=0.4, ol=0.4)
    S(cv, ell(0.34, 0.80, 0.035), rgrad(0.33, 0.79, 0.05, '#ffffff', '#8ac0dc'), bv=0.02, gl=0.95, sh=0.4, ol=0.4)


if __name__ == '__main__':
    run('icons_r11_tech_rk', ICONS, 'r11_tech_rk', procs=4)
