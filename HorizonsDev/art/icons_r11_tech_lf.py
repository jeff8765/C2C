"""Round 11 "Grandeur" - technology icons of thread LF (the Frost), painter r11-art-t2.
hz_tech_ice_trade is the art lead's sample scene (icons_r11_sample.py), taken over unchanged.

    python icons_r11_tech_lf.py [ids] [--procs 4]      -> art/out/r11_tech_lf/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'LF'


def vapour(cv, pts, col='#f4fbff', a=0.75):
    puffs(cv, pts, col=col, a=a)


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_artificial_cold(cv):
    # wine cooled below the freezing point: a flask standing in a tub of crushed ice and salt
    cx = 0.48
    # the flask behind the tub's front rim
    S(cv, union(ell(cx, 0.46, 0.14, 0.15), rect(cx - 0.035, 0.12, cx + 0.035, 0.36), rect(cx - 0.05, 0.10, cx + 0.05, 0.13)),
      '#e8f4fa', bv=0.03, gl=0.9, sh=0.35, ol=0.5)
    cv.over(vgrad('#c8283a', '#5a0a18', 0.36, 0.60), ell(cx, 0.47, 0.12, 0.12) * band(0.40, 1))
    cv.add('#ffffff', union(arc(cx - 0.03, 0.44, 0.08, 0.10, 190, 250, mw(0.014, 0.006)), line([(cx - 0.02, 0.16), (cx - 0.02, 0.32)], mw(0.008, 0.003))) * 0.6)
    rng = cv.rng
    for _ in range(26):                                                          # frost on the glass
        x, y = cx + rng.uniform(-0.12, 0.12), rng.uniform(0.36, 0.60)
        if ((x - cx) / 0.13) ** 2 + ((y - 0.46) / 0.14) ** 2 < 1:
            cv.add('#ffffff', ell(x, y, 0.005) * 0.8)
    tub = poly([(0.16, 0.54), (0.80, 0.54), (0.74, 0.88), (0.22, 0.88)])
    S(cv, tub, hgrad('#c8904a', '#6a3a18', 0.16, 0.80), bv=0.02, gl=0.35, sh=0.45)
    cv.over('#4a2a10', lines([((x, 0.56), (x + (0.48 - x) * 0.12, 0.88)) for x in np.arange(0.22, 0.80, 0.08)], mw(0.006, 0.0025)) * tub * 0.6)
    for y in (0.62, 0.80):
        S(cv, line([(0.16 + (y - 0.54) * 0.18, y), (0.80 - (y - 0.54) * 0.18, y)], mw(0.024, 0.01)), '#3a3a42', bv=0.006, gl=0.6, sh=0.2)
    for i in range(14):                                                          # crushed ice heaped in the tub's mouth
        x = 0.18 + i * 0.045
        if abs(x - cx) < 0.10:
            continue
        S(cv, regpoly(x, 0.53 + 0.015 * (i % 3), 0.035, 5, i), '#eef8ff', bv=0.01, gl=0.9, sh=0.2, ol=0.4)
    S(cv, ell(cx, 0.55, 0.12, 0.03), '#eef8ff', bv=0.006, gl=0.8, sh=0, ol=0.4)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_ice_trade(cv):
    ice_block(cv, 0.5, 0.56, 0.62)


@tech('industrial', thread=T)
def hz_tech_gas_liquefaction(cv):
    # a silvered double-walled vacuum flask, cut open to show the liquid air inside; cold vapour spills over its rim
    cx = 0.48
    outer = union(rect(cx - 0.18, 0.24, cx + 0.18, 0.66), ell(cx, 0.66, 0.18, 0.18) * band(0.66, 9))
    S(cv, outer, hgrad('#ffffff', '#5a6676', cx - 0.18, cx + 0.18), bv=0.05, gl=0.95, sh=0.45)
    cv.add('#ffffff', union(line([(cx - 0.12, 0.28), (cx - 0.12, 0.70)], mw(0.022, 0.009)), line([(cx + 0.06, 0.28), (cx + 0.06, 0.72)], mw(0.01, 0.004))) * 0.45)
    win = union(rect(cx - 0.02, 0.30, cx + 0.16, 0.66), ell(cx + 0.07, 0.66, 0.09, 0.14) * band(0.66, 0.78)) * outer
    cv.over('#1a2a3a', win)
    inner = union(rect(cx - 0.02, 0.30, cx + 0.12, 0.66), ell(cx + 0.05, 0.66, 0.07, 0.10) * band(0.66, 0.76))
    cv.over(vgrad('#c8f0ff', '#4aa8e0', 0.40, 0.76), inner * band(0.40, 1))
    cv.add('#ffffff', line([(cx - 0.02, 0.40), (cx + 0.12, 0.40)], mw(0.008, 0.003)) * 0.8)
    cv.over('#c8d4de', line([(cx + 0.14, 0.30), (cx + 0.14, 0.66)], mw(0.012, 0.005)))
    S(cv, ring(cx, 0.24, 0.18, 0.04, mw(0.024, 0.01)), '#c8d0d8', bv=0.006, gl=0.9, sh=0.2)
    S(cv, ell(cx, 0.24, 0.165, 0.032), '#203040', bv=0.004, gl=0.3, sh=0, depth=-1)
    vapour(cv, [(cx - 0.08, 0.20, 0.05), (cx + 0.06, 0.16, 0.06), (cx - 0.02, 0.10, 0.05), (cx + 0.16, 0.12, 0.04), (cx - 0.18, 0.24, 0.04), (cx - 0.20, 0.32, 0.03)])
    S(cv, union(rect(cx - 0.22, 0.84, cx + 0.22, 0.88), ell(cx, 0.84, 0.22, 0.02)), '#3a4250', bv=0.008, gl=0.4, sh=0.4)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_cryopreservation(cv):
    # a steel canister of vials lifted out of its liquid-nitrogen tank in a cloud of cold vapour
    cx = 0.46
    tank = union(rect(cx - 0.28, 0.62, cx + 0.28, 0.88), ell(cx, 0.88, 0.28, 0.05))
    S(cv, tank, hgrad('#dce2e8', '#5a646e', cx - 0.28, cx + 0.28), bv=0.03, gl=0.8, sh=0.45)
    S(cv, ell(cx, 0.62, 0.28, 0.06), '#8a949e', bv=0.01, gl=0.6, sh=0)
    S(cv, ell(cx, 0.62, 0.20, 0.04), '#1a2a3a', bv=0.006, gl=0.3, sh=0, depth=-1)
    D(cv, union(rect(cx - 0.285, 0.70, cx + 0.285, 0.72), rect(cx - 0.285, 0.82, cx + 0.285, 0.84)), '#9aa4ae')
    vapour(cv, [(cx - 0.14, 0.58, 0.07), (cx + 0.12, 0.57, 0.08), (cx, 0.55, 0.06), (cx - 0.22, 0.52, 0.05), (cx + 0.24, 0.50, 0.05)], a=0.85)
    can = union(rect(cx - 0.11, 0.24, cx + 0.11, 0.50), ell(cx, 0.50, 0.11, 0.03))
    S(cv, can, hgrad('#f4f8fc', '#7a8490', cx - 0.11, cx + 0.11), bv=0.02, gl=0.9, sh=0.4)
    S(cv, rect(cx - 0.08, 0.27, cx + 0.08, 0.47), '#2a3440', bv=0.004, gl=0.3, sh=0, depth=-1)
    for r in range(3):
        for i in range(4):
            x, y = cx - 0.06 + i * 0.04, 0.30 + r * 0.06
            S(cv, rect(x - 0.012, y, x + 0.012, y + 0.045), '#e8f0f8', bv=0.004, gl=0.8, sh=0, ol=0.4)
            D(cv, rect(x - 0.014, y - 0.008, x + 0.014, y + 0.004), ('#e84a4a', '#4a9ae8', '#f0c040', '#5ac05a')[(i + r) % 4])
    S(cv, rect(cx - 0.015, 0.08, cx + 0.015, 0.24), '#9aa4ae', bv=0.004, gl=0.7, sh=0.3)
    S(cv, rrect(cx - 0.08, 0.06, cx + 0.08, 0.10, 0.02), '#5a646e', bv=0.008, gl=0.6, sh=0.3)
    vapour(cv, [(cx + 0.14, 0.40, 0.04), (cx - 0.15, 0.34, 0.035)], a=0.6)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_laser_cooling(cv):
    # six laser beams crossing in a glass vacuum cell; where they meet, a cloud of atoms near absolute zero
    cx, cy = 0.48, 0.48
    front = rect(0.24, 0.30, 0.66, 0.72)
    back = shift(front, 0.06, -0.06)
    cv.over('#a8d8f0', union(back, front) * 0.10)
    cv.over('#c8ecff', union(*[line(e, mw(0.008, 0.003)) for e in (
        [(0.24, 0.30), (0.66, 0.30), (0.66, 0.72), (0.24, 0.72), (0.24, 0.30)], [(0.30, 0.24), (0.72, 0.24), (0.72, 0.66)],
        [(0.24, 0.30), (0.30, 0.24)], [(0.66, 0.30), (0.72, 0.24)], [(0.66, 0.72), (0.72, 0.66)])]) * 0.7)
    beams = [((0.04, cy), (0.92, cy)), ((cx, 0.04), (cx, 0.92)), ((0.14, 0.82), (0.82, 0.14))]
    for p0, p1 in beams:
        m = line([p0, p1], mw(0.014, 0.006))
        cv.glow(m, '#ff2020', 0.03, 0.9)
        cv.over('#ff3a2a', m * 0.9)
        cv.add('#ffd0c8', line([p0, p1], mw(0.004, 0.0015)) * 0.8)
    cv.glow(ell(cx, cy, 0.07), '#c070ff', 0.09, 1.0)
    cv.add('#e8c8ff', blur(ell(cx, cy, 0.05), 0.02))
    rng = cv.rng
    for _ in range(18):
        r, a = 0.05 * rng.random() ** 0.5, rng.uniform(0, 2 * math.pi)
        cv.add('#ffffff', ell(cx + r * math.cos(a), cy + r * math.sin(a), 0.005))
    for p in ((0.04, cy), (cx, 0.04), (0.14, 0.82)):
        S(cv, ell(p[0], p[1], 0.03), '#2a2a32', bv=0.006, gl=0.6, sh=0.3)


if __name__ == '__main__':
    run('icons_r11_tech_lf', ICONS, 'r11_tech_lf', procs=4)
