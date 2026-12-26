"""Round 11 "Grandeur" - technology icons of thread RA (the Alms). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_ra.py [ids] [--procs 4]      -> art/out/r11_tech_ra/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RA'


def box3(cv, x0, y0, w, h, d, col, top=None, side=None, bv=0.01):
    S(cv, rect(x0, y0, x0 + w, y0 + h), col, bv=bv, gl=0.2, sh=0.45)
    S(cv, poly([(x0, y0), (x0 + d, y0 - d * 0.7), (x0 + w + d, y0 - d * 0.7), (x0 + w, y0)]), top or lighten(col, 0.18), bv=0.008, gl=0.2, sh=0)
    S(cv, poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.7), (x0 + w + d, y0 + h - d * 0.7), (x0 + w, y0 + h)]), side or darken(col, 0.22), bv=0.008, gl=0.1, sh=0)


def padlock(cv, x, y, s, col=BRASS):
    S(cv, arc(x, y - s * 0.25, s * 0.28, s * 0.35, 180, 360, mw(0.018, 0.007)), '#5a5e66', bv=0.004, gl=0.7, sh=0.3)
    S(cv, rrect(x - s * 0.42, y - s * 0.25, x + s * 0.42, y + s * 0.45, s * 0.1), vgrad(lighten(col, 0.2), darken(col, 0.3), y - s * 0.25, y + s * 0.45), bv=0.01, gl=0.8, sh=0.35)
    D(cv, ell(x, y + s * 0.08, s * 0.1), '#2a1a08')


# ------------------------------------------------------------------------------------------------ the Alms (7)
@tech('classical', thread=T)
def hz_tech_almsgiving(cv):
    # dana: the wooden alms bowl held out in two hands, rice and a coin given into it
    sk = SKINS[2]
    S(cv, poly([(0.0, 0.98), (0.0, 0.70), (0.20, 0.66), (0.30, 0.86)]), '#e8962a', bv=0.02, gl=0.3, sh=0.3)
    S(cv, poly([(1.0, 0.98), (1.0, 0.70), (0.80, 0.66), (0.70, 0.86)]), '#d8862a', bv=0.02, gl=0.3, sh=0.3)
    for k in (-1, 1):
        S(cv, union(ell(0.48 + k * 0.16, 0.70, 0.17, 0.12), rot(rrect(0.48 + k * 0.30 - 0.04, 0.44, 0.48 + k * 0.30 + 0.04, 0.64, 0.04), -k * 15, 0.48 + k * 0.30, 0.60)), sk, bv=0.025, gl=0.3, sh=0.4)
    bowl = union(ell(0.48, 0.48, 0.26, 0.20) * band(0.46, 9), rect(0.22, 0.44, 0.74, 0.49))
    S(cv, bowl, vgrad('#8a5a30', '#3a2210', 0.42, 0.68), bv=0.03, gl=0.6, sh=0.45)
    S(cv, ell(0.48, 0.46, 0.25, 0.05), '#3a2210', bv=0.008, gl=0.2, sh=0, depth=-0.6)
    heap = union(ell(0.48, 0.45, 0.21, 0.035), ell(0.48, 0.42, 0.15, 0.06) * band(-9, 0.45))
    S(cv, heap, '#f4f0e2', bv=0.012, gl=0.3, sh=0)
    cv.over('#c8c0aa', heap * ells([(0.34 + 0.025 * i, 0.40 + 0.015 * ((i * 3) % 4), 0.007, 0.004) for i in range(12)]) * 0.9)
    for x, y in ((0.60, 0.40), (0.64, 0.42)):
        S(cv, ell(x, y, 0.04, 0.02), vgrad('#e8a070', '#8a4a20', y - 0.02, y + 0.02), bv=0.006, gl=0.8, sh=0.2)
        D(cv, rect(x - 0.008, y - 0.006, x + 0.008, y + 0.006), '#3a2010')
    for k in (-1, 1):
        S(cv, rot(rrect(0.48 + k * 0.27 - 0.025, 0.40, 0.48 + k * 0.27 + 0.025, 0.50, 0.025), -k * 20, 0.48 + k * 0.27, 0.45), sk, bv=0.01, gl=0.3, sh=0.3)


@tech('medieval', thread=T)
def hz_tech_pious_endowments(cv):
    # the waqf: an endowment deed sealed for ever, and the public fountain its income kept running
    niche = union(rect(0.06, 0.46, 0.34, 0.88), poly([(0.06, 0.46), (0.20, 0.30), (0.34, 0.46)]))
    S(cv, niche, vgrad('#3ab0b8', '#1a6a72', 0.30, 0.88), bv=0.014, gl=0.4, sh=0.45)
    cv.over('#f4f0e0', niche * union(lines([((0.06, y), (0.34, y)) for y in np.arange(0.52, 0.88, 0.06)], mw(0.005, 0.002)), lines([((x, 0.46), (x, 0.88)) for x in np.arange(0.11, 0.34, 0.06)], mw(0.005, 0.002))) * 0.5)
    inner = union(rect(0.12, 0.52, 0.28, 0.80), poly([(0.12, 0.52), (0.20, 0.42), (0.28, 0.52)]))
    D(cv, inner, '#e8e0d0', depth=-0.5)
    S(cv, rect(0.185, 0.56, 0.215, 0.60), BRASS, bv=0.004, gl=0.8, sh=0.1)
    cv.over('#7ac8f0', rect(0.19, 0.60, 0.21, 0.74) * 0.9)
    S(cv, union(rect(0.10, 0.74, 0.30, 0.80), ell(0.20, 0.74, 0.10, 0.02)), vgrad('#f0ece0', '#a8a090', 0.72, 0.80), bv=0.008, gl=0.4, sh=0.3)
    S(cv, rect(0.36, 0.10, 0.82, 0.62), vgrad('#f6eccc', '#d8c494', 0.1, 0.62), bv=0.01, gl=0.2, sh=0.45)
    cv.over('#c8a040', rect(0.40, 0.14, 0.78, 0.20) * 0.9)
    cv.over('#2a7a8a', ells([(0.44 + 0.06 * i, 0.17, 0.012, 0.012) for i in range(6)]))
    cv.over('#5a3a1e', lines([[(0.78 - 0.01 * j, 0.26 + i * 0.05 + 0.006 * math.sin(j)) for j in range(0, 36, 2)] for i in range(6)], mw(0.006, 0.0025)) * 0.7)
    thin(cv, union(line([(0.55, 0.62), (0.58, 0.74)], mw(0.01, 0.004)), line([(0.63, 0.62), (0.60, 0.74)], mw(0.01, 0.004))), '#a8281e', sh=0.1)
    S(cv, ell(0.59, 0.80, 0.08, 0.075), rgrad(0.57, 0.77, 0.10, '#d8483a', '#6a0e0a'), bv=0.03, gl=0.6, sh=0.45)
    D(cv, ring(0.59, 0.80, 0.05, 0.05, mw(0.01, 0.004)), '#8a1a10')


@tech('renaissance', thread=T)
def hz_tech_poor_relief(cv):
    # the town's poor chest: alms in through the slot, out only when every keyholder unlocked his padlock
    x0, y0, w, h, d = 0.10, 0.42, 0.62, 0.40, 0.18
    box3(cv, x0, y0, w, h, d, '#7a4a24', top='#9a6234', side='#5a3418', bv=0.016)
    iron = '#2a2a30'
    for x in (x0 + 0.02, x0 + w - 0.06):
        D(cv, rect(x, y0, x + 0.04, y0 + h), iron)
    D(cv, union(rect(x0, y0 + 0.02, x0 + w, y0 + 0.05), rect(x0, y0 + h - 0.05, x0 + w, y0 + h - 0.02)), iron)
    D(cv, poly([(x0 + 0.22, y0 - 0.06), (x0 + 0.40, y0 - 0.06), (x0 + 0.42, y0 - 0.09), (x0 + 0.24, y0 - 0.09)]), '#1a0e06', depth=-1)
    for i in range(4):
        padlock(cv, x0 + 0.13 + i * 0.12, y0 + 0.20, 0.10, col=('#d8b04a', '#a8a8b0', '#c87a48', '#d8b04a')[i])


@tech('renaissance', thread=T)
def hz_tech_mutual_aid(cv):
    # the friendly society's badge: clasped hands in a wreath - members insuring one another
    S(cv, ell(0.48, 0.48, 0.38), rgrad(0.42, 0.40, 0.45, '#c8343a', '#5a0e14'), bv=0.03, gl=0.5, sh=0.45)
    D(cv, ring(0.48, 0.48, 0.36, 0.36, mw(0.016, 0.006)), GOLD)
    for k in (-1, 1):
        for i in range(7):
            t = i / 6
            a = math.radians(110 + 140 * t) if k < 0 else math.radians(70 - 140 * t)
            x, y = 0.48 + 0.29 * math.cos(a), 0.50 + 0.29 * math.sin(a)
            S(cv, rot(ell(x, y, 0.025, 0.05), -math.degrees(a), x, y), '#e8c050', bv=0.006, gl=0.8, sh=0.2)
    sk1, sk2 = SKINS[1], SKINS[3]
    S(cv, poly([(0.08, 0.60), (0.30, 0.48), (0.36, 0.56), (0.14, 0.70)]), '#2a3a6a', bv=0.012, gl=0.3, sh=0.35)
    S(cv, poly([(0.88, 0.60), (0.66, 0.48), (0.60, 0.56), (0.82, 0.70)]), '#3a2a1a', bv=0.012, gl=0.3, sh=0.35)
    S(cv, rot(rrect(0.28, 0.44, 0.52, 0.58, 0.06), 10, 0.40, 0.51), sk1, bv=0.02, gl=0.3, sh=0.35)
    S(cv, rot(rrect(0.44, 0.42, 0.68, 0.56, 0.06), -10, 0.56, 0.49), sk2, bv=0.02, gl=0.3, sh=0.35)
    cv.over(darken(sk2, 0.3), lines([((0.47 + 0.035 * i, 0.43), (0.46 + 0.035 * i, 0.52)) for i in range(4)], mw(0.007, 0.003)) * 0.7)
    S(cv, rot(rrect(0.40, 0.36, 0.50, 0.42, 0.03), 30, 0.45, 0.39), sk1, bv=0.012, gl=0.3, sh=0.2)
    D(cv, union(rect(0.28, 0.46, 0.31, 0.58), rect(0.65, 0.44, 0.68, 0.56)), '#f4f0e6')


@tech('industrial', thread=T)
def hz_tech_philanthropy(cv):
    # the philanthropist's silver trowel laying the foundation stone of a library or hospital
    S(cv, poly([(0.10, 0.62), (0.62, 0.54), (0.86, 0.62), (0.34, 0.72)]), '#e4cc9a', bv=0.012, gl=0.3, sh=0)
    S(cv, poly([(0.10, 0.62), (0.34, 0.72), (0.34, 0.90), (0.10, 0.80)]), vgrad('#d8bc88', '#a88a58', 0.62, 0.90), bv=0.012, gl=0.2, sh=0.45)
    S(cv, poly([(0.34, 0.72), (0.86, 0.62), (0.86, 0.80), (0.34, 0.90)]), vgrad('#c8a874', '#8a6a3e', 0.62, 0.90), bv=0.012, gl=0.2, sh=0.4)
    D(cv, poly([(0.42, 0.75), (0.78, 0.68), (0.78, 0.78), (0.42, 0.85)]), '#b89a66', depth=-0.6)
    blade = poly([(0.26, 0.56), (0.44, 0.30), (0.62, 0.36), (0.50, 0.48)])
    S(cv, blade, vgrad('#ffffff', '#9aa0aa', 0.30, 0.56), bv=0.014, gl=0.95, sh=0.45)
    cv.over('#c8ccd4', line([(0.30, 0.54), (0.53, 0.33)], mw(0.006, 0.0025)) * blade * 0.8)
    S(cv, line([(0.53, 0.33), (0.56, 0.24), (0.62, 0.22)], mw(0.016, 0.006)), '#c8ccd2', bv=0.004, gl=0.8, sh=0.3)
    S(cv, taper([(0.62, 0.22), (0.84, 0.14)], 0.055, 0.05), vgrad('#f4ecd8', '#b8a888', 0.12, 0.24), bv=0.014, gl=0.6, sh=0.4)
    D(cv, rect(0.615, 0.195, 0.64, 0.25), '#c8a040')
    S(cv, line(bez((0.66, 0.22), (0.62, 0.32), (0.70, 0.40), 10), mw(0.014, 0.006)), '#2a7a4a', bv=0.004, gl=0.5, sh=0.2)
    S(cv, line(bez((0.66, 0.22), (0.74, 0.30), (0.74, 0.42), 10), mw(0.014, 0.006)), '#2a7a4a', bv=0.004, gl=0.5, sh=0.2)


@tech('atomic', thread=T)
def hz_tech_welfare_state(cv):
    # the pension book, stamped each week at the post office: security from cradle to grave
    S(cv, poly([(0.08, 0.56), (0.44, 0.50), (0.46, 0.88), (0.10, 0.92)]), '#e8d8a8', bv=0.01, gl=0.2, sh=0.45)
    S(cv, poly([(0.44, 0.50), (0.78, 0.56), (0.76, 0.92), (0.46, 0.88)]), '#f0e2b4', bv=0.01, gl=0.2, sh=0.4)
    for i in range(3):
        for j in range(2):
            x, y = 0.50 + j * 0.13, 0.60 + i * 0.09
            cv.over('#3a5ab0', ring(x + 0.05, y + 0.03, 0.04, 0.03, mw(0.008, 0.003)) * (0.9 if (i + j) < 3 else 0.0))
            D(cv, rect(x, y, x + 0.10, y + 0.06), '#e4d4a4', bv=0.002, gl=0.1, ol=0.3)
    cv.over('#5a4a2a', lines([((0.14, 0.62 + 0.05 * i), (0.40, 0.58 + 0.05 * i)) for i in range(5)], mw(0.006, 0.0025)) * 0.5)
    S(cv, rect(0.58, 0.40, 0.80, 0.46), '#2a3a6a', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(0.60, 0.30, 0.78, 0.40), '#7a5030', bv=0.008, gl=0.4, sh=0.3)
    S(cv, union(rect(0.66, 0.14, 0.72, 0.30), ell(0.69, 0.12, 0.06, 0.05)), vgrad('#a8743e', '#5a3418', 0.08, 0.30), bv=0.014, gl=0.6, sh=0.4)
    coins(cv, 0.22, 0.38, 0.22, col='#d8dce2', n=2)


@tech('transhuman', thread=T)
def hz_tech_life_support_rights(cv):
    # the right to breathe: a habitat's air treated as a right, not a bill
    S(cv, ring(0.48, 0.50, 0.42, 0.42, 0.04), vgrad('#c8ccd8', '#5a6074', 0.08, 0.92), bv=0.016, gl=0.7, sh=0.4)
    S(cv, rot(rect(0.18, 0.56, 0.74, 0.84), -6, 0.46, 0.70), vgrad('#f6eccc', '#d0bc90', 0.56, 0.84), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#5a3a1e', rot(lines([((0.24, 0.62 + 0.04 * i), (0.68 - 0.06 * (i % 2), 0.62 + 0.04 * i)) for i in range(5)], mw(0.006, 0.0025)), -6, 0.46, 0.70) * 0.5)
    thin(cv, line(bez((0.48, 0.52), (0.80, 0.52), (0.76, 0.76), 16), mw(0.03, 0.012)), '#9aa0aa', sh=0.3)
    thin(cv, union(line([(0.34, 0.36), (0.14, 0.26)], mw(0.016, 0.006)), line([(0.58, 0.36), (0.78, 0.26)], mw(0.016, 0.006))), '#4a5a6a', sh=0.2)
    rim = poly([(0.46, 0.16), (0.56, 0.24), (0.62, 0.42), (0.56, 0.54), (0.36, 0.54), (0.30, 0.42), (0.36, 0.24)])
    S(cv, rim, '#3a4250', bv=0.016, gl=0.5, sh=0.4)
    cup = poly([(0.46, 0.19), (0.54, 0.26), (0.59, 0.42), (0.54, 0.51), (0.38, 0.51), (0.33, 0.42), (0.38, 0.26)])
    S(cv, cup, vgrad('#e8f8ff', '#8ab8d0', 0.19, 0.51), bv=0.03, gl=0.95, sh=0, ol=0.45)
    cv.add('#ffffff', ell(0.42, 0.30, 0.03, 0.06) * 0.5)
    S(cv, ell(0.46, 0.47, 0.055), rgrad(0.45, 0.46, 0.06, '#9aff7a', '#2a8a3a'), bv=0.014, gl=0.8, sh=0.3)
    D(cv, ring(0.46, 0.47, 0.03, 0.03, mw(0.008, 0.003)), '#1a5a2a')


if __name__ == '__main__':
    run('icons_r11_tech_ra', ICONS, 'r11_tech_ra', procs=4)
