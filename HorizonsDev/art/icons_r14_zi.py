"""Round 14 "Cavalcade" - batch ZI (Part II infill, Classical / Medieval): 13 ordinary-building button icons of
content/r14/staging/ZI/_work/art_ZI.tsv. Painter r14-art-f1, 2026-12-05. Icons only (no splashes).

The Pest House brief asks for a red cross on the door: that is the protected emblem (art brief R14, "The bar"), so
the shut door is barred with nailed planks and a bundle of straw hangs at the gate instead (an old plague sign).

    python icons_r14_zi.py [ids] --procs 4          -> out/r14_zi/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import blobm, tex                                             # noqa: F401
from icons_r12_ke import water, rapids, foam                                    # noqa: F401
from icons_r8_world_b import tufts                                              # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== helpers
def room(cv, wall_top, wall_bot, fy=0.76, f_top='#5a5a5a', f_bot='#2a2a2a'):
    cv.fill(vgrad(wall_top, wall_bot, 0.0, fy))
    cv.over(vgrad(f_top, f_bot, fy, 1.0), band(fy, 1.02))
    cv.over(darken(f_top, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)


def brickwork(cv, m, y0, y1, col, step=0.022, a=0.35):
    cv.over(darken(col, 0.35), lines([((XL, y), (XR, y)) for y in np.arange(y0, y1, step)], mw(0.005, 0.002)) * m * a)


def stepped_gable(cv, cx, top, w, h, col, steps=3):
    """A brick gable rising in steps to a point: returns its mask (drawn)."""
    pts = [(cx - w / 2, top)]
    for i in range(steps):
        x = cx - w / 2 + (i + 1) * w / (2 * steps + 1)
        y = top - (i + 1) * h / (steps + 1)
        pts += [(pts[-1][0], y), (x, y)]
    pts += [(pts[-1][0], top - h), (cx + (cx - pts[-1][0]), top - h)]
    right = [(2 * cx - x, y) for (x, y) in pts[::-1]]
    m = poly(pts + right[1:])
    S(cv, m, vgrad(lighten(col, 0.08), darken(col, 0.1), top - h, top), bv=0.006, gl=0.2, sh=0.3)
    return m


def planks(m, x0, x1, y0, y1, n, vertical=True):
    if vertical:
        return lines([((x, y0), (x, y1)) for x in np.linspace(x0, x1, n + 1)[1:-1]], mw(0.006, 0.0025)) * m
    return lines([((x0, y), (x1, y)) for y in np.linspace(y0, y1, n + 1)[1:-1]], mw(0.006, 0.0025)) * m


def thatch(cv, m, y0, y1, col='#b8904a', a=0.35):
    tex(cv, m, 0.25, 40)
    cv.over(darken(col, 0.4), lines([((XL, y), (XR, y)) for y in np.arange(y0, y1, 0.03)], mw(0.006, 0.0025)) * m * a)


def sails(cv, cx, cy, L, ang=20, cloth='#f4f0e4', frame='#6a4a2a'):
    """Four windmill sails: lattice frames with cloth on one side of each stock."""
    for k in range(4):
        a = ang + 90 * k
        stock = rot(rect(cx - 0.008, cy - L, cx + 0.008, cy), a, cx, cy)
        sail = rot(rect(cx + 0.008, cy - L, cx + L * 0.24, cy - L * 0.18), a, cx, cy)
        S(cv, sail, cloth, bv=0.006, gl=0.3, sh=0.25)
        cv.over(frame, rot(lines([((cx, cy - L * t), (cx + L * 0.24, cy - L * t)) for t in np.linspace(0.18, 1.0, 6)] +
                                [((cx + L * 0.12, cy - L * 0.18), (cx + L * 0.12, cy - L))], mw(0.005, 0.002)), a, cx, cy) * 0.6)
        S(cv, stock, frame, bv=0.004, gl=0.3, sh=0.3)
    S(cv, ell(cx, cy, 0.025), '#3a2a1a', bv=0.008, gl=0.4, sh=0.2)


def oil_lamp(cv, x, y, s):
    S(cv, union(ell(x, y, s * 0.5, s * 0.22), poly([(x + s * 0.3, y - s * 0.1), (x + s * 0.7, y - s * 0.02), (x + s * 0.3, y + s * 0.12)])), '#b86a3a', bv=s * 0.15, gl=0.4, sh=0.3)
    D(cv, ell(x - s * 0.05, y - s * 0.08, s * 0.12, s * 0.05), '#3a1e10', depth=-1)
    fl = poly([(x + s * 0.62, y - s * 0.05), (x + s * 0.58, y - s * 0.45), (x + s * 0.72, y - s * 0.12)])
    cv.glow(fl, '#ffb040', s * 0.9, 1.0)
    cv.over('#fff2b0', fl)


def sceptre(cv, x0, y0, x1, y1, w=0.022):
    S(cv, line([(x0, y0), (x1, y1)], w), vgrad('#fff0a0', '#a87a1a', min(y0, y1), max(y0, y1)), bv=w * 0.4, gl=0.8, sh=0.3)
    S(cv, ell(x1, y1, w * 1.4), '#f0c840', bv=w * 0.6, gl=0.8, sh=0.2)
    S(cv, ell(x1, y1, w * 0.6), '#3a6ad8', bv=w * 0.3, gl=0.9, sh=0)


# ===================================================================================== scenes
@building('classical', 'interior')
def hz_armillary_workshop(cv):
    room(cv, '#1e2a4a', '#121a30', 0.70, '#5a3a22', '#2a1a0e')
    win = union(rect(0.62, 0.12, 0.90, 0.50), ell(0.76, 0.12, 0.14, 0.10))
    cv.over('#0a1030', win)
    K.stars(cv, 14, region=lambda x, y: (0.63 < x < 0.89) and (0.05 < y < 0.49))
    cv.over('#5a3a22', ring(0.76, 0.12, 0.14, 0.10, mw(0.02, 0.008)) * band(-9, 0.12))
    S(cv, sub(union(rect(0.60, 0.12, 0.92, 0.52), ell(0.76, 0.12, 0.16, 0.12)), win), '#3a3046', bv=0.008, sh=0.2, ol=0.3)
    lightpool(cv, 0.45, 0.55, 0.45, '#ffc870', 0.35)
    S(cv, rect(XL, 0.74, XR, 0.80), '#7a4a26', bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(XL, 0.80, XR, 1.02), '#4a2a16', bv=0.006, sh=0.2)
    # the carved stand and the sphere
    S(cv, union(poly([(0.36, 0.74), (0.40, 0.66), (0.48, 0.64), (0.52, 0.64), (0.60, 0.66), (0.64, 0.74)]), rect(0.47, 0.52, 0.53, 0.66)), '#6a3e1e', bv=0.012, gl=0.3, sh=0.35)
    D(cv, ells([(0.50, 0.60, 0.04, 0.02), (0.50, 0.70, 0.08, 0.02)]), '#8a5a30')
    cx, cy, r = 0.48, 0.34, 0.26
    for a, (rx, ry) in ((0, (r, r)), (0, (r, r * 0.30)), (60, (r, r * 0.30)), (-60, (r, r * 0.30)), (90, (r, r * 0.10))):
        m = ring(cx, cy, rx, ry, mw(0.024, 0.01))
        S(cv, rot(m, a, cx, cy) if a else m, '#e0b450', bv=0.008, gl=0.8, sh=0.3)
    S(cv, rot(ring(cx, cy, r * 1.08, r * 1.08, mw(0.03, 0.012)) * band(cy - 0.02, 9), 0, cx, cy), '#c89a3a', bv=0.008, gl=0.6, sh=0.3)
    S(cv, rot(rect(cx - 0.008, cy - r * 1.18, cx + 0.008, cy + r * 1.18), -23, cx, cy), '#8a6a2a', bv=0.004, sh=0.2)
    S(cv, ell(cx, cy, 0.045), rgrad(cx - 0.015, cy - 0.015, 0.06, '#8ac8ff', '#1a4a9a'), bv=0.015, gl=0.6, sh=0.2)
    # dividers on the bench
    thin(cv, union(line([(0.80, 0.70), (0.86, 0.77)], mw(0.01, 0.004)), line([(0.80, 0.70), (0.76, 0.78)], mw(0.01, 0.004))), '#c8a050', sh=0.3)


@building('classical', 'interior')
def hz_bureau_of_historiography(cv):
    room(cv, '#e8dcc0', '#c8b48a', 0.62, '#8a5a34', '#4a2e18')
    S(cv, rect(0.82, -0.05, 0.92, 0.62), vgrad('#d0402a', '#8a1e12', 0.0, 0.62), bv=0.012, gl=0.3, sh=0.3)
    S(cv, rect(0.04, 0.03, 0.40, 0.50), '#f4ecd4', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#3a2a1e', lines([((x, y), (x, y + 0.025)) for x in np.arange(0.09, 0.37, 0.045) for y in np.arange(0.07, 0.45, 0.04)], mw(0.007, 0.003)) * 0.55)
    # the low desk
    S(cv, rect(0.02, 0.66, 0.98, 0.72), '#5a2e1a', bv=0.01, gl=0.5, sh=0.4)
    S(cv, rects([(0.06, 0.72, 0.10, 0.90), (0.90, 0.72, 0.94, 0.90)]), '#4a2412', bv=0.006, sh=0.3)
    # stacked bound rolls of slips, tied with vermilion cords
    for (x, y, r, L) in ((0.10, 0.62, 0.045, 0.24), (0.15, 0.53, 0.042, 0.22), (0.13, 0.445, 0.04, 0.2), (0.32, 0.62, 0.045, 0.2)):
        S(cv, rect(x, y - r, x + L, y + r), vgrad('#f0d890', '#b08a40', y - r, y + r), bv=0.008, gl=0.3, sh=0.3)
        cv.over('#8a6a2a', lines([((x, y + k * r * 0.5), (x + L, y + k * r * 0.5)) for k in (-1, 0, 1)], mw(0.004, 0.0015)) * 0.5)
        S(cv, ell(x + L, y, r * 0.45, r), '#d8b868', bv=0.006, gl=0.3, sh=0.1)
        cv.over('#9a7a3a', ring(x + L, y, r * 0.3, r * 0.65, mw(0.005, 0.002)) * 0.6)
        D(cv, rect(x + L * 0.45, y - r - 0.004, x + L * 0.5, y + r + 0.004), '#d83a20')
    slips(cv, 0.68, 0.585, 0.30, col='#e8cc80', cord='#c8301c', n=9)
    # ink stone and brush
    S(cv, rrect(0.56, 0.645, 0.76, 0.68, 0.008), '#1e1e22', bv=0.006, gl=0.5, sh=0.3)
    D(cv, ell(0.62, 0.66, 0.035, 0.009), '#06060a', depth=-1)
    thin(cv, line([(0.70, 0.64), (0.94, 0.60)], mw(0.014, 0.006)), '#c8a060', sh=0.25)
    S(cv, poly([(0.70, 0.632), (0.70, 0.648), (0.66, 0.645)]), '#0a0a0a', bv=0.003, sh=0.1)
    S(cv, rect(0.93, 0.595, 0.95, 0.61), '#c8301c', bv=0.003, sh=0.1)


@building('classical', 'hall')
def hz_robing_room(cv):
    cv.over('#5a1a1a', rect(0.30, 0.0, 0.70, 0.76) * 0.25)
    # the tall carved oak chair
    oak = '#4a2a14'
    back = union(rect(0.08, 0.10, 0.40, 0.66), poly([(0.08, 0.10), (0.24, 0.02), (0.40, 0.10)]))
    S(cv, back, vgrad('#6a3e1e', oak, 0.02, 0.66), bv=0.015, gl=0.3, sh=0.4)
    D(cv, rect(0.13, 0.16, 0.35, 0.58), '#a8281e')
    cv.over('#e0b450', ring(0.24, 0.30, 0.06, 0.06, mw(0.012, 0.005)) * 0.8)
    for x in (0.08, 0.40):
        S(cv, union(rect(x - 0.025, 0.06, x + 0.025, 0.90), ell(x, 0.05, 0.03)), '#5a3418', bv=0.008, gl=0.4, sh=0.3)
    S(cv, rect(0.04, 0.64, 0.46, 0.72), '#5a3418', bv=0.01, gl=0.4, sh=0.35)
    S(cv, rect(0.08, 0.60, 0.40, 0.65), '#b02a22', bv=0.008, gl=0.4, sh=0.2)
    # the robe on its stand, the crown on top
    S(cv, rect(0.68, 0.18, 0.70, 0.92), '#3a2412', bv=0.004, sh=0.2)
    S(cv, ell(0.69, 0.92, 0.10, 0.02), '#3a2412', bv=0.004, sh=0.3)
    robe = poly([(0.60, 0.30), (0.78, 0.30), (0.92, 0.88), (0.46, 0.88)])
    S(cv, robe, vgrad('#d8282a', '#6a0c10', 0.30, 0.88), bv=0.02, gl=0.4, sh=0.4)
    cv.over('#4a0608', lines([((0.66, 0.34), (0.58, 0.86)), ((0.72, 0.34), (0.78, 0.86))], mw(0.008, 0.003)) * 0.5)
    erm = union(poly([(0.56, 0.24), (0.82, 0.24), (0.84, 0.36), (0.54, 0.36)]), rect(0.46, 0.84, 0.92, 0.90))
    S(cv, erm, '#f6f2ea', bv=0.008, gl=0.3, sh=0.25)
    D(cv, ells([(x, y, 0.006, 0.01) for x in np.arange(0.58, 0.82, 0.05) for y in (0.29, 0.33)] + [(x, 0.87, 0.006, 0.01) for x in np.arange(0.50, 0.90, 0.05)]), '#1a1a1a')
    crown(cv, 0.69, 0.15, 0.20, col='#f0c040', gem='#c8283a')


@building('classical', 'town', tod='day')
def hz_clepsydra_tower(cv):
    cx, base, top = 0.50, 0.84, 0.22
    S(cv, rect(cx - 0.20, base - 0.02, cx + 0.20, base + 0.04), '#c8c0b0', bv=0.006, sh=0.35)
    S(cv, rect(cx - 0.16, top, cx - 0.09, base), vgrad('#d8d4cc', '#a8a49c', top, base), bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(cx + 0.09, top, cx + 0.16, base), vgrad('#c8c4bc', '#8a867e', top, base), bv=0.006, gl=0.1, sh=0.3)
    S(cv, rect(cx - 0.09, top, cx + 0.09, base), vgrad('#fbf8f2', '#d0ccc2', top, base), bv=0.008, gl=0.3, sh=0.3)
    cv.over('#b8b0a0', lines([((cx - 0.16, y), (cx + 0.16, y)) for y in np.arange(top + 0.05, base, 0.06)], mw(0.004, 0.0015)) * 0.5)
    S(cv, rect(cx - 0.17, top + 0.04, cx + 0.17, top + 0.075), '#e8e2d4', bv=0.004, gl=0.3, sh=0.2)
    cv.over('#8a8274', lines([((x, top + 0.045), (x + 0.02, top + 0.07)) for x in np.arange(cx - 0.15, cx + 0.15, 0.04)], mw(0.006, 0.0025)) * 0.6)
    D(cv, union(rect(cx - 0.035, base - 0.20, cx + 0.035, base), ell(cx, base - 0.20, 0.035)), '#4a4038', depth=-1)
    S(cv, poly([(cx - 0.19, top + 0.005), (cx, top - 0.12), (cx + 0.19, top + 0.005)]), vgrad('#e8e2d4', '#a8a090', top - 0.12, top), bv=0.008, gl=0.3, sh=0.3)
    # bronze vane
    thin(cv, line([(cx, top - 0.12), (cx, top - 0.19)], mw(0.012, 0.005)), '#a8742a')
    S(cv, poly([(cx - 0.09, top - 0.19), (cx + 0.06, top - 0.21), (cx + 0.10, top - 0.18), (cx + 0.06, top - 0.16)]), '#c8862e', bv=0.006, gl=0.7, sh=0.25)
    # spout and basin with trickling water
    S(cv, rect(cx + 0.16, base - 0.14, cx + 0.24, base - 0.12), '#b07a30', bv=0.004, gl=0.7, sh=0.2)
    cv.over('#5ab0f0', line([(cx + 0.245, base - 0.125), (cx + 0.25, base - 0.03)], mw(0.014, 0.006)))
    cv.add('#ffffff', line([(cx + 0.245, base - 0.12), (cx + 0.248, base - 0.04)], mw(0.005, 0.002)) * 0.6)
    S(cv, union(ell(cx + 0.25, base - 0.02, 0.09, 0.03), rect(cx + 0.16, base - 0.02, cx + 0.34, base + 0.04)), '#d8d2c4', bv=0.008, gl=0.3, sh=0.35)
    D(cv, ell(cx + 0.25, base - 0.02, 0.075, 0.018), '#3a8ad8')


@building('classical', 'interior')
def hz_fossors_lodge(cv):
    cv.fill(rgrad(0.5, 0.45, 0.8, '#8a6040', '#1a0e08'))
    vx, vy = 0.5, 0.44
    far = rect(0.40, 0.30, 0.60, 0.58)
    cv.over('#0a0604', far)
    for side in (-1, 1):
        wall = poly([(0.5 + side * 0.10, 0.30), (0.5 + side * 0.10, 0.58), (0.5 + side * 0.62, 1.05), (0.5 + side * 0.62, -0.10)])
        cv.over(vgrad('#9a7048', '#5a3a22', 0.0, 1.0) if side < 0 else vgrad('#7a5638', '#4a2e1a', 0.0, 1.0), wall)
        tex(cv, wall, 0.3, 24)
        for row in range(4):
            for col in range(3):
                t0, t1 = 0.12 + col * 0.30, 0.30 + col * 0.30
                def P_(t, v):
                    x = 0.5 + side * (0.10 + 0.52 * t)
                    yt, yb = 0.30 - 0.40 * t, 0.58 + 0.47 * t
                    return (x, yt + (yb - yt) * v)
                v0, v1 = 0.10 + row * 0.22, 0.24 + row * 0.22
                q = poly([P_(t0, v0), P_(t1, v0), P_(t1, v1), P_(t0, v1)])
                D(cv, q, '#1e120a', depth=-1)
    cv.over('#2a1a10', poly([(0.40, 0.30), (0.60, 0.30), (1.12, -0.10), (-0.12, -0.10)]) * 0.6)
    cv.over('#4a3420', poly([(0.40, 0.58), (0.60, 0.58), (1.12, 1.05), (-0.12, 1.05)]))
    S(cv, poly([(0.68, 0.80), (1.05, 0.80), (1.05, 0.86), (0.66, 0.86)]), '#8a6444', bv=0.008, gl=0.2, sh=0.35)
    oil_lamp(cv, 0.80, 0.77, 0.12)
    lightpool(cv, 0.86, 0.70, 0.35, '#ffb050', 0.45)


@building('medieval', 'country', tod='day')
def hz_monastic_grange(cv):
    b = house(cv, 0.44, 0.84, 0.66, 0.26, wall='#a8a294', roof='gable', roofc='#c89a4a', rh=0.30, windows='slits', courses='stone', doorc='#3a2a1a', eaves=0.03)
    roof = poly([(0.11 - 0.03, 0.585), (0.44, 0.28), (0.77 + 0.03, 0.585)])
    thatch(cv, roof, 0.28, 0.59, '#c89a4a')
    S(cv, union(rect(0.33, 0.62, 0.55, 0.84), ell(0.44, 0.62, 0.11, 0.07) * band(-9, 0.62)), '#4a3220', bv=0.008, gl=0.2, sh=0.2)
    cv.over('#2a1a10', planks(union(rect(0.33, 0.62, 0.55, 0.84), ell(0.44, 0.62, 0.11, 0.07)), 0.33, 0.55, 0.55, 0.84, 5) * 0.6)
    # the mill wheel beside it
    wx, wy, r = 0.86, 0.70, 0.13
    S(cv, rect(0.78, 0.56, 0.98, 0.84), '#8a8478', bv=0.008, sh=0.3)
    S(cv, ring(wx, wy, r, r, mw(0.03, 0.012)), '#6a4a2a', bv=0.006, gl=0.3, sh=0.35)
    thin(cv, lines([((wx - r * math.cos(a), wy - r * math.sin(a)), (wx + r * math.cos(a), wy + r * math.sin(a))) for a in np.linspace(0, math.pi, 5)[:-1]], mw(0.012, 0.005)), '#6a4a2a', sh=0.2)
    S(cv, union(*[rot(rect(wx - 0.012, wy - r - 0.03, wx + 0.012, wy - r + 0.01), d_, wx, wy) for d_ in range(0, 360, 30)]), '#7a5432', bv=0.004, sh=0.2)
    cv.over('#5aa0d8', rect(0.70, 0.83, 1.05, 0.90) * 0.9)
    sheaf(cv, 0.12, 0.84, 0.22, col='#e8c050')


@building('medieval', 'river', tod='day', horizon=0.50)
def hz_dike_reeves_court(cv):
    cv.over(vgrad('#8aa0b0', '#5a7080', 0.5, 1.0), poly([(XL, 0.62), (0.32, 0.62), (0.18, 1.02), (XL, 1.02)]))
    cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for (x, y) in ((-0.05, 0.70), (0.02, 0.80), (-0.02, 0.92))], mw(0.006, 0.0025)) * 0.5)
    field = poly([(0.72, 0.62), (XR, 0.62), (XR, 1.02), (0.86, 1.02)])
    cv.over(vgrad('#8ab858', '#5a8a34', 0.62, 1.0), field)
    cv.over('#4a7a2a', lines([((0.78 + k * 0.06, 0.62), (0.92 + k * 0.12, 1.02)) for k in range(6)], mw(0.006, 0.0025)) * field * 0.6)
    dike = poly([(0.32, 0.62), (0.40, 0.56), (0.64, 0.56), (0.72, 0.62), (0.86, 1.02), (0.18, 1.02)])
    S(cv, dike, vgrad('#7ab04a', '#3a6a24', 0.56, 1.0), bv=0.02, gl=0.2, sh=0.25, ol=0.3)
    tufts(cv, cv.rng, 0.25, 0.80, 0.66, 1.0, 40, 0.04, '#4a8a2a', w=mw(0.006, 0.0025))
    # the court house with stepped gables on the crown of the dike
    col = '#b04a30'
    S(cv, rect(0.36, 0.34, 0.68, 0.58), vgrad('#c05a3a', '#8a3a24', 0.34, 0.58), bv=0.008, gl=0.2, sh=0.35)
    brickwork(cv, rect(0.36, 0.34, 0.68, 0.58), 0.35, 0.58, col)
    S(cv, poly([(0.36, 0.345), (0.40, 0.22), (0.64, 0.22), (0.68, 0.345)]), '#4a3a34', bv=0.008, gl=0.2, sh=0.3)
    for gx in (0.36, 0.68):
        stepped_gable(cv, gx, 0.35, 0.12, 0.16, col, steps=3)
    D(cv, union(*[union(rect(x - 0.018, 0.40, x + 0.018, 0.47), ell(x, 0.40, 0.018)) for x in (0.42, 0.62)]), '#2a2a36', depth=-1)
    D(cv, union(rect(0.49, 0.47, 0.55, 0.58), ell(0.52, 0.47, 0.03)), '#3a2418', depth=-1)
    D(cv, rect(0.36, 0.48, 0.68, 0.495), '#e8dcc8')


@building('medieval', 'river', tod='dusk', horizon=0.40)
def hz_sluice_house(cv):
    ch = poly([(0.24, 0.62), (0.76, 0.62), (1.05, 1.02), (-0.05, 1.02)])
    rapids(cv, ch, '#7ab0d0', '#2a5a80', 0.62, 1.0, foam_a=0.9)
    col = '#a8452c'
    piers = union(rect(0.04, 0.26, 0.26, 0.74), rect(0.74, 0.26, 0.96, 0.74))
    S(cv, piers, vgrad('#c05a3a', '#7a3020', 0.26, 0.74), bv=0.01, gl=0.2, sh=0.4)
    brickwork(cv, piers, 0.27, 0.74, col)
    S(cv, rect(0.02, 0.16, 0.98, 0.28), vgrad('#c05a3a', '#8a3a24', 0.16, 0.28), bv=0.01, gl=0.2, sh=0.35)
    brickwork(cv, rect(0.02, 0.16, 0.98, 0.28), 0.17, 0.28, col)
    S(cv, poly([(-0.02, 0.165), (0.50, 0.02), (1.02, 0.165)]), vgrad('#7a4a3a', '#4a2a22', 0.02, 0.165), bv=0.01, gl=0.2, sh=0.3)
    D(cv, rect(0.42, 0.19, 0.58, 0.25), '#ffcc66')
    # winch drum and chains, the raised timber gate
    S(cv, rect(0.30, 0.285, 0.70, 0.32), '#5a3a22', bv=0.008, gl=0.4, sh=0.3)
    for x in (0.36, 0.64):
        cv.over('#2a2a2a', dashes_v(x, 0.32, 0.44, 0.012))
    gate = rect(0.28, 0.44, 0.72, 0.60)
    S(cv, gate, vgrad('#7a5432', '#4a3018', 0.44, 0.60), bv=0.01, gl=0.3, sh=0.4)
    cv.over('#2a1a0e', planks(gate, 0.28, 0.72, 0.44, 0.60, 7) * 0.7)
    D(cv, union(rect(0.28, 0.46, 0.72, 0.475), rect(0.28, 0.565, 0.72, 0.58)), '#3a3a3e')
    foam(cv, ell(0.50, 0.66, 0.26, 0.04), 0.9, 0.012)


def dashes_v(x, y0, y1, w):
    """A hanging chain: alternating short links down from y0 to y1."""
    return union(*[ell(x, y, w * 0.5, w * 0.9) if i % 2 == 0 else rect(x - w * 0.2, y - w * 0.8, x + w * 0.2, y + w * 0.8)
                   for i, y in enumerate(np.arange(y0, y1, w * 1.4))])


@building('medieval', 'coast', tod='day', horizon=0.40, water='#4a9a8a')
def hz_covered_slipway(cv):
    # the long shed seen from the side, open between its posts; the slip runs down to the lagoon on the right
    water(cv, band(0.80, 1.02), '#5ab0a0', '#2a6a60', 0.80, 1.0)
    S(cv, poly([(-0.06, 0.70), (0.78, 0.70), (0.98, 0.84), (-0.06, 0.84)]), vgrad('#9a8a70', '#6a5a44', 0.7, 0.84), bv=0.006, gl=0.2, sh=0.3)
    cv.over(vgrad('#3a2a1e', '#20160e', 0.30, 0.70), rect(-0.06, 0.30, 0.86, 0.70))
    # galley skeleton: keel, stem and stern posts, a row of ribs
    keel = [(0.08, 0.64), (0.40, 0.67), (0.74, 0.62)]
    ribs = []
    for t in np.linspace(0.1, 0.9, 11):
        x = 0.08 + 0.66 * t
        yk = 0.64 + 0.03 * math.sin(math.pi * t) - 0.02 * t
        h = 0.20 * (0.55 + 0.45 * math.sin(math.pi * t))
        ribs.append([(x - 0.012, yk - h), (x - 0.004, yk - h * 0.4), (x, yk)])
    thin(cv, lines(sum([[(r[0], r[1]), (r[1], r[2])] for r in ribs], []), mw(0.014, 0.006)), '#d0a468', sh=0.3)
    thin(cv, union(line(keel, mw(0.024, 0.01)), line(bez3((0.08, 0.64), (0.02, 0.60), (0.02, 0.50), (0.05, 0.44)), mw(0.018, 0.008)),
                   line(bez3((0.74, 0.62), (0.80, 0.58), (0.82, 0.50), (0.80, 0.44)), mw(0.018, 0.008))), '#b8864a', sh=0.35)
    thin(cv, line([(0.09, 0.47), (0.40, 0.50), (0.76, 0.46)], mw(0.012, 0.005)), '#c89a5a', sh=0.2)
    S(cv, rects([(0.16, 0.66, 0.20, 0.71), (0.40, 0.67, 0.44, 0.71), (0.62, 0.64, 0.66, 0.71)]), '#5a4030', bv=0.004, sh=0.3)
    # posts and the long tiled roof
    for x in (-0.02, 0.28, 0.58, 0.86):
        S(cv, rect(x - 0.022, 0.28, x + 0.022, 0.72), vgrad('#a8845a', '#5a4430', 0.28, 0.72), bv=0.006, gl=0.2, sh=0.35)
    roof = poly([(-0.10, 0.31), (0.06, 0.08), (0.80, 0.08), (0.94, 0.31)])
    S(cv, roof, vgrad('#d8703e', '#8a3a20', 0.08, 0.31), bv=0.012, gl=0.3, sh=0.4)
    cv.over('#7a2a14', lines([((x, 0.09), (x - 0.06, 0.30)) for x in np.arange(0.0, 0.84, 0.045)], mw(0.006, 0.0025)) * roof * 0.5)
    S(cv, rect(-0.10, 0.30, 0.94, 0.33), '#6a4a2e', bv=0.004, sh=0.3)


@building('medieval', 'country', tod='day', horizon=0.62, ground='#9ab878')
def hz_pest_house(cv):
    house(cv, 0.52, 0.76, 0.40, 0.24, wall='#f4f2ea', roof='gable', roofc='#6a5a4a', rh=0.18, windows='none', door=False)
    D(cv, rect(0.62, 0.60, 0.67, 0.65), '#3a3a40', depth=-1)
    door = rect(0.46, 0.60, 0.56, 0.76)
    S(cv, door, '#8a3a2e', bv=0.004, gl=0.2, sh=0.0, ol=0.5)
    thin(cv, union(line([(0.45, 0.62), (0.57, 0.74)], mw(0.016, 0.006)), line([(0.57, 0.62), (0.45, 0.74)], mw(0.016, 0.006))), '#6a5034', sh=0.3)
    # low fence in front and the straw bundle on a pole at the gate
    posts = [(x, 0.84) for x in np.arange(0.04, 1.0, 0.08)]
    S(cv, rects([(x - 0.012, 0.76, x + 0.012, 0.86) for (x, _) in posts]), '#7a5a3a', bv=0.004, sh=0.25)
    S(cv, rects([(0.0, 0.785, 1.0, 0.80), (0.0, 0.82, 1.0, 0.835)]), '#8a6a44', bv=0.004, sh=0.25)
    thin(cv, line([(0.18, 0.86), (0.18, 0.50)], mw(0.014, 0.006)), '#6a4a2a', sh=0.3)
    S(cv, poly([(0.15, 0.50), (0.21, 0.50), (0.25, 0.64), (0.11, 0.64)]), '#e0c060', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#a8862a', lines([((0.15 + k * 0.015, 0.51), (0.12 + k * 0.03, 0.635)) for k in range(5)], mw(0.005, 0.002)) * 0.6)
    D(cv, rect(0.145, 0.52, 0.215, 0.535), '#6a4a2a')


@building('medieval', 'interior')
def hz_regalia_treasury(cv):
    room(cv, '#3a3436', '#1e1a1c', 0.72, '#4a4446', '#1a1618')
    vault = union(rect(0.30, 0.16, 0.92, 0.74), ell(0.61, 0.16, 0.31, 0.12) * band(-9, 0.16))
    S(cv, vault, '#5a5456', bv=0.02, gl=0.2, sh=0.3)
    inner = union(rect(0.36, 0.20, 0.86, 0.74), ell(0.61, 0.20, 0.25, 0.10) * band(-9, 0.20))
    cv.over(vgrad('#2a1e30', '#140e18', 0.1, 0.74), inner)
    lightpool(cv, 0.62, 0.55, 0.3, '#ffe0a0', 0.4)
    # the open door, hinged on the left
    door = poly([(0.04, 0.12), (0.30, 0.18), (0.30, 0.74), (0.04, 0.82)])
    S(cv, door, hgrad('#3a3a40', '#16161a', 0.04, 0.3), bv=0.012, gl=0.4, sh=0.45)
    for t in (0.2, 0.5, 0.8):
        S(cv, poly([(0.04, 0.12 + 0.70 * t - 0.02), (0.30, 0.18 + 0.56 * t - 0.015), (0.30, 0.18 + 0.56 * t + 0.015), (0.04, 0.12 + 0.70 * t + 0.02)]), '#6a6a72', bv=0.004, gl=0.6, sh=0.2)
        D(cv, ells([(0.04 + 0.26 * u, 0.12 + 0.70 * t + (0.06 * t - 0.06) * u + 0.06 * u * (1 - t) * 0 , 0.007, 0.009) for u in (0.15, 0.5, 0.85)]), '#9a9aa2')
    S(cv, ell(0.24, 0.47, 0.035), '#8a8a92', bv=0.008, gl=0.7, sh=0.2)
    # cushion with crown and sceptre
    S(cv, union(rrect(0.42, 0.58, 0.82, 0.70, 0.04)), vgrad('#7a3aa0', '#3a145a', 0.58, 0.70), bv=0.03, gl=0.5, sh=0.4)
    for (x, y) in ((0.42, 0.59), (0.82, 0.59), (0.42, 0.69), (0.82, 0.69)):
        S(cv, ell(x, y, 0.014), '#e0b040', bv=0.004, gl=0.7, sh=0.1)
    sceptre(cv, 0.46, 0.66, 0.80, 0.55, 0.018)
    crown(cv, 0.62, 0.48, 0.22, col='#f0c040', gem='#c8283a')


@building('medieval', 'river', tod='day', horizon=0.44)
def hz_weir_keepers_house(cv):
    up = poly([(XL, 0.44), (XR, 0.44), (XR, 0.60), (XL, 0.60)])
    water(cv, up, '#7ab8e0', '#3a7aa8', 0.44, 0.6)
    down = band(0.68, 1.02)
    rapids(cv, down, '#6aa8d0', '#2a5a88', 0.68, 1.0, foam_a=0.7)
    # the barge waiting upstream
    S(cv, poly([(0.02, 0.50), (0.40, 0.50), (0.36, 0.56), (0.05, 0.56)]), '#5a3a22', bv=0.008, gl=0.3, sh=0.25)
    S(cv, rect(0.08, 0.45, 0.30, 0.50), '#8a6a44', bv=0.006, sh=0.2)
    # the weir: a timber beam with a row of paddles, water spilling between them
    S(cv, rect(XL, 0.58, XR, 0.62), '#5a4028', bv=0.008, gl=0.3, sh=0.35)
    for i, x in enumerate(np.arange(0.04, 0.70, 0.055)):
        S(cv, union(rect(x - 0.018, 0.54, x + 0.018, 0.70), rect(x - 0.006, 0.46, x + 0.006, 0.54)), '#7a5434', bv=0.004, gl=0.3, sh=0.3)
        if i % 2:
            foam(cv, rect(x + 0.02, 0.62, x + 0.035, 0.74), 0.8, 0.006)
    S(cv, rect(XL, 0.69, XR, 0.72), '#4a3420', bv=0.006, sh=0.3)
    # the keeper's cottage on the weir's end
    house(cv, 0.84, 0.69, 0.30, 0.22, wall='#9a6a3e', roof='gable', roofc='#5a7a3a', rh=0.16, windows='rows', courses=None, winc='#2a2a30', doorc='#3a2414')
    cv.over('#3a2414', lines([((x, 0.47), (x, 0.69)) for x in np.arange(0.71, 0.99, 0.035)], mw(0.005, 0.002)) * rect(0.69, 0.47, 0.99, 0.69) * 0.4)
    tex(cv, poly([(0.66, 0.475), (0.84, 0.31), (1.02, 0.475)]), 0.35, 30)


@building('medieval', 'country', tod='day', horizon=0.70, clouds=0.5)
def hz_polder_mill(cv):
    cv.over(vgrad('#7ab84a', '#4a8a2a', 0.70, 1.0), band(0.70, 1.02))
    ditch = poly([(0.47, 0.70), (0.53, 0.70), (0.80, 1.02), (0.20, 1.02)])
    water(cv, ditch, '#8ac0e0', '#3a7aa8', 0.70, 1.0)
    dike = poly([(XL, 0.74), (0.0, 0.66), (1.0, 0.66), (XR, 0.74), (XR, 0.76), (XL, 0.76)])
    S(cv, dike, vgrad('#8ac058', '#5a8a34', 0.66, 0.76), bv=0.01, gl=0.2, sh=0.25, ol=0.3)
    cx, base = 0.50, 0.68
    body = poly([(cx - 0.13, base), (cx - 0.075, 0.30), (cx + 0.075, 0.30), (cx + 0.13, base)])
    S(cv, body, hgrad('#c8a05a', '#7a5a2a', cx - 0.13, cx + 0.13), bv=0.015, gl=0.2, sh=0.4)
    thatch(cv, body, 0.30, base, '#b8904a', 0.5)
    S(cv, rect(cx - 0.16, base - 0.04, cx + 0.16, base), '#e8e0cc', bv=0.006, gl=0.3, sh=0.3)
    D(cv, union(rect(cx - 0.025, base - 0.10, cx + 0.025, base - 0.04), ell(cx, base - 0.10, 0.025)), '#3a2a1a', depth=-1)
    S(cv, union(ell(cx, 0.30, 0.09, 0.06) * band(-9, 0.305), rect(cx - 0.09, 0.29, cx + 0.09, 0.31)), '#6a4a2a', bv=0.01, gl=0.3, sh=0.3)
    sails(cv, cx, 0.28, 0.26, ang=22)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zi', procs=4)
