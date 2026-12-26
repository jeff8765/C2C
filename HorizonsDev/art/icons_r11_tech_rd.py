"""Round 11 "Grandeur" - technology icons of thread RD (the Cradle). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rd.py [ids] [--procs 4]      -> art/out/r11_tech_rd/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RD'


def swaddled(cv, cx, cy, s, cloth='#fbfaf4', band_='#a8c0e0', skin=SKINS[0], arms=False):
    """A swaddled infant, upright, head at the top (box height s)."""
    body = union(ell(cx, cy + s * 0.08, s * 0.16, s * 0.36), ell(cx, cy - s * 0.18, s * 0.17, s * 0.12))
    S(cv, body, vgrad(cloth, darken(cloth, 0.15), cy - s * 0.3, cy + s * 0.45), bv=0.02, gl=0.4, sh=0.4)
    cv.over(band_, body * lines([((cx - s * 0.2, cy + s * (0.0 + 0.12 * i)), (cx + s * 0.2, cy + s * (0.08 + 0.12 * i))) for i in range(4)], mw(0.012, 0.005)) * 0.8)
    if arms:
        for k in (-1, 1):
            S(cv, taper([(cx + k * s * 0.12, cy - s * 0.14), (cx + k * s * 0.30, cy - s * 0.26)], s * 0.08, s * 0.06), skin, bv=0.01, gl=0.3, sh=0.3)
            S(cv, ell(cx + k * s * 0.32, cy - s * 0.28, s * 0.05), skin, bv=0.008, gl=0.3, sh=0.2)
    S(cv, ell(cx, cy - s * 0.32, s * 0.12, s * 0.12), skin, bv=0.02, gl=0.3, sh=0.3)
    D(cv, ell(cx, cy - s * 0.38, s * 0.11, s * 0.06) * band(-9, cy - s * 0.38), '#c8a070')


def hand_shape(cx, cy, s, ang=0):
    palm = rrect(cx - s * 0.2, cy - s * 0.05, cx + s * 0.2, cy + s * 0.32, s * 0.12)
    fingers = union(*[rrect(cx + (i - 1.5) * s * 0.1 - s * 0.04, cy - s * (0.42 - abs(i - 1.5) * 0.05), cx + (i - 1.5) * s * 0.1 + s * 0.04, cy + 0.0, s * 0.04) for i in range(4)])
    thumb = rot(rrect(cx + s * 0.16, cy - s * 0.02, cx + s * 0.4, cy + s * 0.08, s * 0.05), 35, cx + s * 0.18, cy + s * 0.05)
    return rot(union(palm, fingers, thumb), ang, cx, cy)


# ------------------------------------------------------------------------------------------------ the Cradle (7)
@tech('classical', thread=T)
def hz_tech_midwifery(cv):
    # an Egyptian birth brick (Abydos): the mother and her newborn painted on the brick she knelt upon
    S(cv, poly([(0.16, 0.24), (0.70, 0.18), (0.84, 0.26), (0.84, 0.82), (0.30, 0.88), (0.16, 0.80)]), '#7a5032', bv=0.02, gl=0.2, sh=0.45)
    face = poly([(0.16, 0.24), (0.70, 0.18), (0.70, 0.74), (0.16, 0.80)])
    S(cv, face, vgrad('#b8875a', '#8a603c', 0.18, 0.80), bv=0.012, gl=0.15, sh=0)
    cv.over('#2a7ab0', sub(face, poly([(0.20, 0.28), (0.66, 0.23), (0.66, 0.70), (0.20, 0.75)])) * 0.9)
    cv.over('#f2ead6', union(poly([(0.34, 0.40), (0.44, 0.38), (0.48, 0.56), (0.56, 0.58), (0.56, 0.68), (0.30, 0.70)]), ell(0.39, 0.40, 0.06, 0.04)))
    cv.over('#1a1410', union(ell(0.38, 0.33, 0.055, 0.06), poly([(0.33, 0.33), (0.43, 0.33), (0.42, 0.45), (0.33, 0.43)])))
    cv.over('#a86a40', ell(0.40, 0.34, 0.03, 0.035))
    cv.over('#a86a40', ell(0.52, 0.48, 0.035))
    cv.over('#f2ead6', ell(0.50, 0.54, 0.04, 0.05))
    cv.over('#c84a2a', union(rect(0.30, 0.68, 0.58, 0.70), ell(0.30, 0.46, 0.02, 0.06)))
    cv.over('#2a7ab0', ell(0.36, 0.52, 0.03, 0.02))


@tech('medieval', thread=T)
def hz_tech_foundling_hospitals(cv):
    # the glazed roundels of Florence's foundling hospital: a swaddled child on blue in a garland of fruit
    cx, cy = 0.47, 0.47
    for i in range(20):
        a = math.radians(i * 18)
        x, y = cx + 0.33 * math.cos(a), cy + 0.33 * math.sin(a)
        S(cv, rot(ell(x, y, 0.05, 0.03), -math.degrees(a) + 90, x, y), '#4a9a3a' if i % 2 else '#6ab84a', bv=0.008, gl=0.4, sh=0.3)
        if i % 3 == 0:
            S(cv, ell(x, y, 0.028), '#f0c030', bv=0.008, gl=0.6, sh=0.2)
    S(cv, ell(cx, cy, 0.28), rgrad(cx - 0.05, cy - 0.06, 0.32, '#4a7ad8', '#16348a'), bv=0.03, gl=0.6, sh=0.4)
    swaddled(cv, cx, cy + 0.03, 0.44, arms=True, skin='#f4f0ea', cloth='#ffffff', band_='#c8d0e0')


@tech('medieval', thread=T)
def hz_tech_obstetrics(cv):
    # art fix pass: obstetric forceps as they are - two steel branches locked together, the handles side by side with
    # finger rests, the fenestrated blades bowing apart (the curve that cradles a head) and closing at the tips
    steel = hgrad('#f4f6fa', '#7a828c', 0.25, 0.75)
    for k in (-1, 1):
        hx = 0.48 + k * 0.035
        S(cv, rrect(hx - 0.026, 0.62, hx + 0.026, 0.93, 0.02), vgrad('#e8ecf0', '#8a929c', 0.62, 0.93), bv=0.01, gl=0.8, sh=0.4)
        cv.over('#6a727c', lines([((hx - 0.02, y), (hx + 0.02, y)) for y in np.arange(0.70, 0.92, 0.03)], mw(0.004, 0.0015)) * 0.5)
        S(cv, poly([(hx, 0.60), (hx + k * 0.10, 0.585), (hx + k * 0.10, 0.62), (hx, 0.645)]), steel, bv=0.006, gl=0.8, sh=0.3)   # finger rest
        outer = bez((hx, 0.58), (0.48 + k * 0.44, 0.36), (0.48 + k * 0.12, 0.08), 18)
        inner = bez((hx, 0.53), (0.48 + k * 0.30, 0.36), (0.48 + k * 0.10, 0.14), 18)
        blade = poly(outer + inner[::-1])
        S(cv, blade, steel, bv=0.01, gl=0.95, sh=0.4)
        win = poly(bez((0.48 + k * 0.10, 0.50), (0.48 + k * 0.33, 0.36), (0.48 + k * 0.12, 0.16), 14) +
                   bez((0.48 + k * 0.08, 0.47), (0.48 + k * 0.24, 0.36), (0.48 + k * 0.11, 0.20), 14)[::-1])
        D(cv, win, '#d8c8a0', depth=-1)                                            # the fenestration (parchment shows through)
    S(cv, rrect(0.42, 0.55, 0.54, 0.62, 0.02), vgrad('#ffffff', '#9aa2ac', 0.55, 0.62), bv=0.008, gl=0.9, sh=0.35)   # the lock
    S(cv, ell(0.48, 0.585, 0.016), '#6a727c', bv=0.004, gl=0.6, sh=0)


@tech('industrial', thread=T)
def hz_tech_child_protection(cv):
    # the law's open hand held over the child: protection from cruelty and from the factory
    hm = hand_shape(0.50, 0.40, 0.72)
    S(cv, hm, rgrad(0.44, 0.30, 0.5, '#f4c87a', '#b8862e'), bv=0.03, gl=0.5, sh=0.45)
    cv.add('#fff0c0', blur(ell(0.46, 0.62, 0.22, 0.10), 0.05) * 0.3)
    c, x, b = '#2a4a9a', 0.44, 0.88
    S(cv, union(ell(x + 0.01, b - 0.27, 0.045), poly([(x - 0.05, b - 0.22), (x + 0.06, b - 0.22), (x + 0.07, b - 0.10), (x - 0.04, b - 0.10)]),
                line([(x, b - 0.11), (x - 0.07, b - 0.04), (x - 0.10, b)], 0.03), line([(x + 0.04, b - 0.11), (x + 0.10, b - 0.05), (x + 0.12, b - 0.01)], 0.03),
                line([(x - 0.04, b - 0.20), (x - 0.10, b - 0.13)], 0.025), line([(x + 0.05, b - 0.20), (x + 0.12, b - 0.24)], 0.025)), c, bv=0.012, gl=0.4, sh=0.4)


@tech('atomic', thread=T)
def hz_tech_family_planning(cv):
    # the oral contraceptive in its round dial pack: the means to choose when to have children
    cx, cy = 0.47, 0.48
    S(cv, ell(cx, cy, 0.36), rgrad(cx - 0.08, cy - 0.10, 0.45, '#fbe8ee', '#d898aa'), bv=0.04, gl=0.6, sh=0.45)
    S(cv, ell(cx, cy, 0.31), rgrad(cx - 0.05, cy - 0.08, 0.36, '#f4f6f8', '#c8ccd4'), bv=0.012, gl=0.8, sh=0, ol=0.4)
    for i in range(21):
        a = math.radians(-90 + i * 360 / 21)
        x, y = cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a)
        S(cv, ell(x, y, 0.028), rgrad(x - 0.01, y - 0.01, 0.04, '#ffffff', '#d8d8dc'), bv=0.012, gl=0.9, sh=0.3)
    leaf(cv, cx, cy, 0.24, col='#5ab84a', ang=-35)


@tech('information', thread=T)
def hz_tech_gerontology(cv):
    # the science of ageing: the hourglass of a life, with the double helix it is written in
    hourglass(cv, 0.48, 0.50, 0.80, frame='#c8ccd8', sand='#e8c070')
    helix(cv, 0.48, 0.50, 0.66, c1='#3ac8b8', c2='#e8e0f0', ang=0)
    cv.add('#ffffff', rect(0.33, 0.20, 0.36, 0.40) * 0.2)


@tech('transhuman', thread=T)
def hz_tech_spaceborn_childhood(cv):
    # the first children born off Earth: an infant asleep in the light of a turning habitat ring
    cx, cy = 0.48, 0.50
    r = ring(cx, cy, 0.36, 0.14, 0.05)
    back = r * band(-9, cy)
    front = r * band(cy, 9)
    S(cv, back, vgrad('#c8ccd8', '#6a7088', cy - 0.16, cy), bv=0.012, gl=0.6, sh=0.2)
    cv.add('#ffd890', blur(ell(cx, cy, 0.20), 0.06) * 0.5)
    sk, suit = '#f2caa4', '#f4e070'
    S(cv, union(ell(cx + 0.06, cy + 0.02, 0.12, 0.09), ell(cx + 0.14, cy + 0.07, 0.06, 0.06)), vgrad(suit, '#c8a838', cy - 0.08, cy + 0.12), bv=0.03, gl=0.4, sh=0.3)  # body + bottom
    S(cv, taper([(cx + 0.14, cy + 0.08), (cx + 0.04, cy + 0.12), (cx - 0.02, cy + 0.10)], 0.07, 0.06), '#e8d058', bv=0.016, gl=0.4, sh=0.3)    # drawn-up leg
    S(cv, ell(cx - 0.04, cy + 0.11, 0.035, 0.03), sk, bv=0.01, gl=0.3, sh=0.2)                                                              # foot
    S(cv, ell(cx - 0.10, cy - 0.04, 0.10, 0.095), rgrad(cx - 0.13, cy - 0.08, 0.13, '#ffe0c0', '#d8a07a'), bv=0.03, gl=0.3, sh=0.3)   # head
    D(cv, ell(cx - 0.08, cy - 0.12, 0.08, 0.04) * band(-9, cy - 0.10), '#a87048')
    D(cv, arc(cx - 0.14, cy - 0.04, 0.025, 0.015, 20, 160, mw(0.008, 0.003)), '#6a3a2a')
    D(cv, ell(cx - 0.06, cy - 0.03, 0.02, 0.026), '#e8b090')
    S(cv, ell(cx - 0.10, cy + 0.06, 0.035, 0.03), sk, bv=0.01, gl=0.3, sh=0.2)                                                              # fist
    S(cv, front, vgrad('#e8ecf4', '#8a90a8', cy, cy + 0.16), bv=0.012, gl=0.7, sh=0.3)
    cv.over('#fff4c0', front * lines([((x, cy - 0.2), (x, cy + 0.2)) for x in np.arange(0.16, 0.84, 0.06)], mw(0.008, 0.003)) * 0.4)


if __name__ == '__main__':
    run('icons_r11_tech_rd', ICONS, 'r11_tech_rd', procs=4)
