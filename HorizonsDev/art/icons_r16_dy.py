"""Round 16 "Sunward" - batch DY: the Swarm Keystone's button (marker building, the victory gate) of
content/r16/staging/DY/_work/art_DY.tsv. Painter r16-art, 2026-12-08.

    python icons_r16_dy.py [ids] --procs 1                                                        -> out/r16_dy/icon
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r15_lk import R                                                       # noqa: F401
from icons_r16_st import lingrad, sun, GOLD_F                                   # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def hex_tile(cv, cx, cy, r, ang, lt, dk, sh=0.3, ol=0.6):
    pts = [(cx + r * math.cos(math.radians(ang + 60 * k)), cy + r * math.sin(math.radians(ang + 60 * k))) for k in range(6)]
    m = poly(pts)
    S(cv, m, lingrad(lt, dk, (cx - r, cy - r), (cx + r, cy + r)), bv=0.006, gl=0.9, sh=sh, ol=ol)
    D(cv, sub(m, poly([(cx + (x - cx) * 0.72, cy + (y - cy) * 0.72) for x, y in pts])), darken(dk, 0.2), bv=0.002)
    return m


@building('stellar', 'space', frame='steel', stars=35)
def hz_sw_keystone(cv):
    # a closed golden ring of hexagonal films round a dimmed orange Sun; one bright tile slides into the last gap
    cx, cy, rr = 0.50, 0.52, 0.30
    sun(cv, cx, cy, 0.17, glow=0.6, dim=0.6, halo=0.6)
    n = 14
    gap = 2                                    # index of the empty place (upper right)
    for k in range(n):
        if k == gap:
            continue
        t = math.radians(-90 + 360.0 * k / n)
        hex_tile(cv, cx + rr * math.cos(t), cy + rr * math.sin(t), 0.066, math.degrees(t), '#fff0b0', '#b07a18')
    t = math.radians(-90 + 360.0 * gap / n)
    gx, gy = cx + rr * math.cos(t), cy + rr * math.sin(t)
    cv.over('#ffe08a', ring(gx, gy, 0.05, 0.05, mw(0.010, 0.004)) * 0.8)           # the empty berth, faintly marked
    ox, oy = gx + 0.12 * math.cos(t), gy + 0.12 * math.sin(t)                       # the last tile, still outside
    cv.add('#fff4c0', line([(ox + 0.06 * math.cos(t), oy + 0.06 * math.sin(t)), (ox + 0.16 * math.cos(t), oy + 0.16 * math.sin(t))], mw(0.05, 0.02)) * 0.25)
    cv.glow(ell(ox, oy, 0.07), '#fff0b0', 0.06, 0.9)
    hex_tile(cv, ox, oy, 0.078, math.degrees(t) + 12, '#ffffff', '#e8b440', sh=0.4)
    glowdot(cv, ox - 0.02, oy - 0.02, mw(0.016, 0.007), '#ffffff', 0.9)


if __name__ == '__main__':
    run(__name__, ICONS, 'r16_dy', procs=1)
