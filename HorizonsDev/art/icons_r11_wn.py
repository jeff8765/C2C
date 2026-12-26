"""Round 11 "Grandeur" - painter r11-art-e2: batch WN, nine tile improvements (staging/WN/art_WN.tsv).

Each picture is the improvement's icon AND the button of its build: the worked tile seen from above at a slant, as
the pack's improvement buttons since round 8 (icons_r8_world_b), steel frame.

    python icons_r11_wn.py [ids] [--procs 4]     -> art/out/r11_wn/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r8_world_b import cow, tufts, blob, blade, curve, vmask, GP, ridge, haze
from icons_r11_wm import figure, cauldron, smoke, thatch_roof, palm_tree, spread_tree, blobm, tex, specks, lens

ICONS = {}
XL, XR = XMIN - 0.05, XMAX + 0.05


def impr(seed=None):
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed if seed is not None else seed_of(name))
            body(cv)
            return fin(cv, 'steel')
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


def sky(cv, top, bottom, hz, clouds=0.3):
    cv.fill(vgrad(top, bottom, 0.0, hz))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(hz, 0.01), 0, 1))


def land(cv, y, top, bottom, rough=0.25, scale=14, m=None):
    g = vgrad(top, bottom, y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - rough / 2 + rough * n[..., None]), 0, 1), band(y, 1.05) if m is None else m)


def peaks(cv, y, col='#8a96a8', snow='#f4f8fc', pts=None):
    pts = pts or [(XL, y), (0.08, y - 0.14), (0.22, y - 0.05), (0.40, y - 0.22), (0.58, y - 0.08), (0.74, y - 0.18), (0.92, y - 0.06), (XR, y - 0.1)]
    m = poly(pts + [(XR, y + 0.1), (XL, y + 0.1)])
    cv.over(vgrad(lighten(col, 0.1), darken(col, 0.2), y - 0.22, y + 0.1), m)
    KS.rock_face(cv, m, 17, snow=y - 0.10, ribs=1.1)


def windwheel(cv, cx, cy, r, col='#c8ccd2', n=16):
    """The multi-bladed wheel of an American windpump, seen at a slant."""
    m = Z()
    for i in range(n):
        a = 2 * math.pi * i / n
        m = union(m, line([(cx + r * 0.25 * math.cos(a) * 0.6, cy + r * 0.25 * math.sin(a)), (cx + r * math.cos(a) * 0.6, cy + r * math.sin(a))], mw(0.014, 0.006)))
    S(cv, m, col, bv=0.003, gl=0.5, sh=0.25, ol=0.45)
    S(cv, ell(cx, cy, r * 0.1, r * 0.16), '#4a4e56', bv=0.004, sh=0.1)


def windmill(cv, x, base, h, body='#5a5a52', sails='#e8e0cc', ang=20):
    S(cv, poly([(x - h * 0.16, base), (x - h * 0.10, base - h * 0.75), (x + h * 0.10, base - h * 0.75), (x + h * 0.16, base)]), body, bv=0.01, gl=0.2, sh=0.35)
    S(cv, poly([(x - h * 0.13, base - h * 0.74), (x, base - h * 0.92), (x + h * 0.13, base - h * 0.74)]), '#3a3a3a', bv=0.006, sh=0.2)
    hub = (x, base - h * 0.78)
    for k in range(4):
        a = math.radians(ang + 90 * k)
        tip = (hub[0] + h * 0.62 * math.cos(a), hub[1] + h * 0.62 * math.sin(a))
        nx, ny = -math.sin(a), math.cos(a)
        S(cv, poly([(hub[0] + (tip[0] - hub[0]) * 0.15, hub[1] + (tip[1] - hub[1]) * 0.15), tip,
                    (tip[0] + nx * h * 0.12, tip[1] + ny * h * 0.12), (hub[0] + (tip[0] - hub[0]) * 0.15 + nx * h * 0.08, hub[1] + (tip[1] - hub[1]) * 0.15 + ny * h * 0.08)]),
          sails, bv=0.004, gl=0.2, sh=0.25, ol=0.5)
        thin(cv, line([hub, tip], mw(0.008, 0.003)), '#4a3a2a')
    S(cv, ell(hub[0], hub[1], h * 0.035), '#3a2a1a', bv=0.004, sh=0.1)


def whale(cv, cx, cy, L, d=1, col='#3a4a5a', belly='#c8d0d4'):
    """A humpback whale gliding: long body, long white-edged flippers, knobbly head, fluked tail."""
    Q = lambda a, b: (cx + d * a * L, cy + b * L)
    body = blob([Q(0.50, 0.0), Q(0.40, -0.09), Q(0.10, -0.12), Q(-0.25, -0.08), Q(-0.45, -0.02), Q(-0.45, 0.02), Q(-0.20, 0.08), Q(0.15, 0.11), Q(0.42, 0.06)])
    fluke = poly([Q(-0.43, 0.0), Q(-0.58, -0.10), Q(-0.52, 0.0), Q(-0.58, 0.10)])
    fl_far = taper([Q(0.18, 0.02), Q(0.0, -0.10), Q(-0.12, -0.16)], 0.05 * L, 0.02 * L)
    fl_near = taper([Q(0.20, 0.05), Q(0.06, 0.20), Q(-0.06, 0.30)], 0.06 * L, 0.025 * L)
    S(cv, fl_far, darken(col, 0.2), bv=0.01, gl=0.3, sh=0.2)
    S(cv, union(body, fluke), vgrad(lighten(col, 0.1), darken(col, 0.3), cy - 0.1 * L, cy + 0.08 * L), bv=0.03, gl=0.4, sh=0.3)
    D(cv, body * blob([Q(0.45, 0.03), Q(0.1, 0.07), Q(-0.2, 0.05), Q(-0.1, 0.10), Q(0.3, 0.10)]), belly)
    cv.over(darken(col, 0.4), lines([(Q(0.42, 0.02 + 0.012 * k), Q(0.10, 0.05 + 0.012 * k)) for k in range(3)], mw(0.005, 0.002)) * body * 0.6)
    S(cv, fl_near, belly, bv=0.01, gl=0.4, sh=0.25)
    D(cv, ells([(Q(0.40 - 0.05 * k, -0.06)[0], Q(0.40 - 0.05 * k, -0.06)[1], L * 0.012, L * 0.01) for k in range(4)]), lighten(col, 0.3))
    D(cv, ell(*Q(0.33, 0.005), L * 0.012), '#101418')


# ===================================================================================== the nine improvements
@impr()
def hz_impr_summer_pasture(cv):
    sky(cv, '#4a88d8', '#cfe4f4', 0.30, 0.4)
    peaks(cv, 0.32)
    land(cv, 0.30, '#9ad050', '#4a8a2a', 0.3, 12, blob([(XL, 0.40), (0.2, 0.30), (0.5, 0.34), (0.8, 0.28), (XR, 0.32), (XR, 1.1), (XL, 1.1)]))
    tufts(cv, cv.rng, XL, XR, 0.40, 1.0, 120, 0.05, '#5a9a2a', w=mw(0.006, 0.003))
    for (x, y) in ((0.12, 0.62), (0.84, 0.70), (0.30, 0.86)):
        cv.over('#f4e040', ells([(x + 0.04 * k, y + 0.01 * (k % 2), 0.008, 0.008) for k in range(-2, 3)]) * 0.9)
    house(cv, 0.40, 0.56, 0.30, 0.14, wall='#7a5030', roof='gable', roofc='#6a6a70', rh=0.10, windows='none', courses='timber', doorc='#2a1a10')
    S(cv, union(*[ell(0.30 + 0.04 * k, 0.43 - 0.01 * k, 0.02, 0.015) for k in range(3)]), '#8a8a88', bv=0.006, sh=0.1, ol=0.3)  # stones on the roof
    cow(cv, 0.72, 0.62, 0.22, d=-1, body='#7a4a2a', patch='#e8dcc8', graze=True)
    cow(cv, 0.30, 0.86, 0.30, d=1, body='#8a5a34', patch='#f0e8d8', graze=False)
    cow(cv, 0.80, 0.92, 0.32, d=-1, body='#6a3a22', patch='#e8dcc8', graze=True)


@impr()
def hz_impr_cattle_ranch(cv):
    sky(cv, '#5a98d8', '#f0e0c0', 0.36, 0.3)
    land(cv, 0.36, '#e0c070', '#a8803a', 0.3, 12)
    cv.over('#c89a48', band(0.36, 0.40) * 0.5)
    tufts(cv, cv.rng, XL, XR, 0.40, 1.0, 90, 0.04, '#b08a3a', w=mw(0.006, 0.003))
    house(cv, 0.24, 0.50, 0.34, 0.12, wall='#9a6a42', roof='gable', roofc='#5a4a42', rh=0.07, windows='rows', courses='timber')
    S(cv, rect(0.07, 0.46, 0.41, 0.48), '#7a5030', bv=0.004, sh=0.2)        # porch roof
    S(cv, union(line([(0.56, 0.52), (0.62, 0.20)], mw(0.012, 0.005)), line([(0.68, 0.52), (0.62, 0.20)], mw(0.012, 0.005)),
                line([(0.575, 0.42), (0.665, 0.42)], mw(0.008, 0.003)), line([(0.59, 0.32), (0.65, 0.32)], mw(0.008, 0.003))), '#8a8e96', bv=0.003, sh=0.25)   # windpump
    windwheel(cv, 0.62, 0.18, 0.09)
    S(cv, poly([(0.66, 0.17), (0.78, 0.15), (0.78, 0.20)]), '#c8ccd2', bv=0.003, sh=0.1)
    S(cv, union(rect(0.70, 0.48, 0.80, 0.53), ell(0.75, 0.48, 0.05, 0.012)), '#7a8088', bv=0.006, sh=0.3)   # trough
    # the rail corral: an oval of posts and rails in perspective
    cx, cy, rx, ry = 0.50, 0.76, 0.46, 0.17
    posts = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
    far = [p for p in posts if p[1] <= cy]
    near = [p for p in posts if p[1] > cy]
    rails = lambda pts: lines([((pts[i][0], pts[i][1] - dy), (pts[(i + 1) % len(posts)][0], pts[(i + 1) % len(posts)][1] - dy))
                               for i in range(len(posts)) for dy in (0.03, 0.06) if pts[i][1] <= cy + 0.02 or pts[(i + 1) % len(posts)][1] <= cy + 0.02], mw(0.01, 0.004))
    S(cv, rails(posts), '#8a6a44', bv=0.003, sh=0.2, ol=0.45)
    for (x, y) in far:
        S(cv, rect(x - 0.008, y - 0.08, x + 0.008, y), '#6a4a2a', bv=0.003, sh=0.2)
    for (x, y, dd, col) in ((0.30, 0.78, 1, '#8a4a24'), (0.56, 0.74, -1, '#d8c8a8'), (0.70, 0.84, -1, '#5a3a24'), (0.42, 0.88, 1, '#b07a44')):
        cow(cv, x, y, 0.24, d=dd, body=col, patch='#f0e8d8', horns='#f0e6cc', graze=dd < 0)
    near_m = lines([((near[i][0], near[i][1] - dy), (near[i + 1][0], near[i + 1][1] - dy)) for i in range(len(near) - 1) for dy in (0.03, 0.06)], mw(0.012, 0.005))
    S(cv, near_m, '#8a6a44', bv=0.003, sh=0.25, ol=0.5)
    for (x, y) in near:
        S(cv, rect(x - 0.01, y - 0.09, x + 0.01, y), '#6a4a2a', bv=0.004, sh=0.25)


@impr()
def hz_impr_tuntian(cv):
    sky(cv, '#8ab0d0', '#e8e4d0', 0.24, 0.3)
    ridge(cv, [(XL, 0.24), (0.2, 0.18), (0.5, 0.22), (0.8, 0.16), (XR, 0.22)], '#8a9a8a', '#6a7a6a')
    land(cv, 0.26, '#a89a5a', '#7a6a3a', 0.25, 12)
    gp = GP(yh=0.20, h=1.0, f=0.42)
    # millet in strips inside the wall
    for i, (z0, z1) in enumerate(((0.9, 1.3), (1.4, 2.0), (2.1, 3.2))):
        for j, (x0, x1) in enumerate(((-1.6, -0.1), (0.1, 1.6))):
            m = gp.quad(x0, z0, x1, z1)
            col = ('#c8b050', '#a8a040', '#d0b858')[(i + j) % 3]
            cv.over(vgrad(lighten(col, 0.1), darken(col, 0.15), gp.p(0, z1)[1], gp.p(0, z0)[1]), m)
            cv.over(darken(col, 0.35), lines([(gp.p(x, z0), gp.p(x, z1)) for x in np.arange(x0 + 0.1, x1, 0.18)], mw(0.006, 0.0025)) * m * 0.6)
    # the low rammed-earth wall round the fields
    wall_far = [gp.p(-1.8, 3.4), gp.p(1.8, 3.4)]
    S(cv, line(wall_far, mw(0.03, 0.012)), '#b8905a', bv=0.006, sh=0.3)
    for side in (-1.8, 1.8):
        S(cv, taper([gp.p(side, 3.4), gp.p(side, 0.8)], 0.025, 0.07), '#b8905a', bv=0.01, sh=0.3)
    S(cv, union(taper([gp.p(-1.8, 0.85), gp.p(-0.25, 0.85)], 0.09, 0.09), taper([gp.p(0.25, 0.85), gp.p(1.8, 0.85)], 0.09, 0.09)), vgrad('#d0a870', '#9a7040', 0.6, 0.75), bv=0.012, sh=0.35)
    cv.over('#8a6038', lines([(gp.p(-1.8, 0.85), gp.p(-0.25, 0.85)), (gp.p(0.25, 0.85), gp.p(1.8, 0.85))], mw(0.006, 0.0025)) * 0.5)
    # watchtower at the far right corner
    tx, tb = gp.p(1.5, 3.2)
    for k in (-1, 1):
        S(cv, line([(tx + k * 0.03, tb), (tx + k * 0.02, tb - 0.20)], mw(0.01, 0.004)), '#6a4a2a', bv=0.003, sh=0.2)
    S(cv, rect(tx - 0.04, tb - 0.24, tx + 0.04, tb - 0.18), '#7a5434', bv=0.004, sh=0.25)
    S(cv, poly([(tx - 0.055, tb - 0.24), (tx, tb - 0.30), (tx + 0.055, tb - 0.24)]), '#5a4a3a', bv=0.004, sh=0.2)
    # spears stacked by the gate, soldier-farmers with hoes
    gx, gy = gp.p(0.0, 0.85)
    for k in range(4):
        spear(cv, gx - 0.05 + 0.02 * k, gy - 0.02, 0.24, ang=(k - 1.5) * 8)
    figure(cv, 0.26, 0.96, 0.26, d=1, pose='work', coat='#5a6a8a', legs='#4a4a50', hat='conical', hatc='#c8a860', weapon_='staff', wang=40)
    figure(cv, 0.78, 0.98, 0.26, d=-1, pose='raise', coat='#7a4a3a', legs='#4a4a50', hat='conical', hatc='#c8a860', weapon_='staff', wang=60)


@impr()
def hz_impr_breakwater(cv):
    sky(cv, '#5a98d8', '#d8ecf8', 0.18, 0.3)
    cv.over(vgrad('#3a8ac8', '#0e3a6a', 0.18, 1.0), band(0.18, 1.05))
    cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for y in np.arange(0.24, 1.0, 0.07) for x in np.arange(XL + (y * 3 % 0.2), XR, 0.22)], mw(0.006, 0.0025)) * 0.25)
    # land in the lower left, the harbour basin inside, the mole curving out to the upper right
    land(cv, 0.0, '#c8b890', '#8a7a5a', 0.3, 14, blob([(XL, 0.62), (0.10, 0.70), (0.22, 0.86), (0.30, 1.1), (XL, 1.1)]))
    mole = [(0.14, 0.74), (0.34, 0.62), (0.56, 0.50), (0.74, 0.36), (0.86, 0.24)]
    inner = blob([(0.20, 0.80), (0.36, 0.66), (0.58, 0.54), (0.80, 0.30), (0.92, 0.36), (0.96, 0.80), (0.70, 1.05), (0.30, 1.05)])
    cv.over(vgrad('#5ab0d0', '#2a7a9a', 0.3, 1.0), inner * 0.8)
    m = taper(mole, 0.11, 0.06)
    cv.over('#ffffff', blur(shift(m, -0.03, -0.03), 0.02) * 0.8)          # surf breaking on the outer face
    S(cv, m, vgrad('#b8b8b0', '#6a6a68', 0.2, 0.8), bv=0.02, gl=0.2, sh=0.35)
    specks(cv, m, 120, 0.012, '#8a8a84', 0.8)
    specks(cv, m, 60, 0.010, '#d8d8d0', 0.8)
    S(cv, union(ell(0.88, 0.235, 0.035), rect(0.865, 0.16, 0.895, 0.235)), '#e8e4dc', bv=0.006, sh=0.3)     # a beacon on the mole head
    D(cv, rect(0.865, 0.16, 0.895, 0.18), '#c83a2a')
    for (x, y, s, col) in ((0.62, 0.80, 0.16, '#c8a060'), (0.80, 0.66, 0.12, '#e8e4dc'), (0.48, 0.92, 0.14, '#a8402a')):
        boat(cv, x, y, s, hull=col)
        thin(cv, line([(x, y - s * 0.1), (x, y - s * 0.8)], mw(0.008, 0.003)), '#5a3a20')
        S(cv, poly([(x + 0.005, y - s * 0.78), (x + s * 0.4, y - s * 0.15), (x + 0.005, y - s * 0.15)]), '#f2ead6', bv=0.004, sh=0.2)


@impr()
def hz_impr_polder(cv):
    sky(cv, '#7aa8d8', '#e4eef6', 0.24, 0.45)
    cv.over(vgrad('#4a7aa8', '#2a5a88', 0.12, 0.26), band(0.12, 0.26))     # the sea, higher than the land
    cv.add('#ffffff', lines([((x, 0.18 + 0.03 * (i % 3)), (x + 0.06, 0.18 + 0.03 * (i % 3))) for i, x in enumerate(np.arange(XL, XR, 0.09))], mw(0.005, 0.002)) * 0.3)
    S(cv, poly([(XL, 0.25), (XR, 0.25), (XR, 0.33), (XL, 0.36)]), vgrad('#8ac85a', '#4a8a2a', 0.22, 0.36), bv=0.02, gl=0.1, sh=0.35)   # the grassy dike
    land(cv, 0.35, '#8ad050', '#3a8a24', 0.2, 10)
    gp = GP(yh=0.30, h=1.0, f=0.45)
    for x in np.arange(-3.0, 3.1, 0.6):                                  # straight drainage ditches
        S(cv, line([gp.p(x, 0.6), gp.p(x, 9.0)], mw(0.012, 0.005)), '#4a8ac8', bv=0.003, gl=0.7, sh=0, ol=0.25)
    S(cv, line([gp.p(-5, 1.3), gp.p(5, 1.3)], mw(0.018, 0.007)), '#4a8ac8', bv=0.004, gl=0.7, sh=0, ol=0.25)
    for (x, z) in ((-0.9, 1.8), (0.3, 2.6), (1.5, 1.6)):
        cow(cv, gp.p(x, z)[0], gp.p(x, z)[1], 0.26 / z, d=1 if x < 0 else -1, body='#2a2624', patch='#f0ece4', graze=True)
    windmill(cv, 0.74, 0.34, 0.30)
    S(cv, poly([(0.70, 0.34), (0.80, 0.34), (0.80, 0.37), (0.70, 0.37)]), '#6a5a4a', bv=0.003, sh=0.2)


@impr()
def hz_impr_village_tank(cv):
    sky(cv, '#78acd8', '#f0e4c8', 0.22, 0.25)
    land(cv, 0.22, '#b8a060', '#8a7040', 0.3, 12)
    for (x, h) in ((0.06, 0.20), (0.92, 0.22), (0.80, 0.16)):
        palm_tree(cv, x, 0.30, h, 0.04 if x < 0.5 else -0.05, col='#3a7a34')
    tank = blob([(0.06, 0.40), (0.30, 0.28), (0.66, 0.27), (0.94, 0.38), (0.86, 0.52), (0.50, 0.56), (0.14, 0.52)])
    S(cv, tank, vgrad('#7a9a7a', '#3a5a4a', 0.27, 0.56), bv=0.01, gl=0.6, sh=0, ol=0.4, depth=-1)
    cv.add('#ffffff', lines([((0.3, 0.36), (0.42, 0.36)), ((0.56, 0.42), (0.70, 0.42))], mw(0.006, 0.0025)) * 0.35)
    for (x, y, r) in ((0.24, 0.42, 0.04), (0.32, 0.46, 0.03), (0.70, 0.36, 0.035), (0.62, 0.48, 0.03)):   # lotus leaves
        S(cv, sub(ell(x, y, r, r * 0.5), pie(x, y, r * 1.2, -20, 10)), '#5aa04a', bv=0.006, gl=0.3, sh=0.15)
    S(cv, ell(0.27, 0.40, 0.012), '#f4a8c8', bv=0.004, gl=0.5, sh=0.1)
    bund = taper([(0.02, 0.50), (0.30, 0.58), (0.60, 0.59), (0.98, 0.50)], 0.07, 0.07)
    S(cv, bund, vgrad('#c8a070', '#8a6a42', 0.48, 0.64), bv=0.02, gl=0.1, sh=0.35)
    tufts(cv, cv.rng, 0.02, 0.98, 0.52, 0.60, 30, 0.03, '#7a8a3a', w=mw(0.006, 0.003))
    S(cv, union(rect(0.46, 0.55, 0.56, 0.66), rect(0.44, 0.53, 0.58, 0.56)), '#a8a49a', bv=0.006, sh=0.3)    # the stone sluice
    D(cv, rect(0.48, 0.58, 0.54, 0.66), '#3a4a4a', depth=-1)
    cv.over('#8ac8e0', poly([(0.49, 0.66), (0.53, 0.66), (0.56, 0.74), (0.46, 0.74)]) * 0.8)
    for i, (y0, y1) in enumerate(((0.68, 0.78), (0.80, 0.90), (0.92, 1.02))):    # rice paddies below
        for x0 in np.arange(-0.1 + 0.08 * i, 1.0, 0.34):
            m = poly([(x0, y0), (x0 + 0.30, y0), (x0 + 0.31, y1), (x0 - 0.01, y1)])
            S(cv, m, vgrad('#8acc5a', '#4a9a3a', y0, y1), bv=0.006, gl=0.3, sh=0.1, ol=0.35)
            cv.over('#3a7a2a', lines([((x0 + t, y0 + 0.01), (x0 + t, y1 - 0.01)) for t in np.arange(0.03, 0.3, 0.04)], mw(0.006, 0.0025)) * m * 0.7)


@impr()
def hz_impr_saltpetre_beds(cv):
    sky(cv, '#9ab8d0', '#ece0c8', 0.24, 0.3)
    land(cv, 0.24, '#b89a70', '#7a5a3a', 0.3, 14)
    for (y, x0, x1, h) in ((0.30, 0.04, 0.70, 0.10), (0.50, 0.00, 0.62, 0.14)):    # long low thatched sheds
        for x in np.linspace(x0 + 0.04, x1 - 0.04, 4):
            S(cv, rect(x - 0.008, y + 0.02, x + 0.008, y + h + 0.06), '#6a4a2a', bv=0.003, sh=0.25)
        for x in np.arange(x0 + 0.05, x1 - 0.02, 0.08):                       # brown earth heaps under them
            S(cv, ell(x, y + h + 0.06, 0.04, 0.03) * band(-9, y + h + 0.06), '#6a4a2a', bv=0.012, gl=0.15, sh=0.25)
            specks(cv, ell(x, y + h + 0.05, 0.03, 0.02), 5, 0.004, '#f0e8d8', 0.7)
        thatch_roof(cv, x0, x1, y + 0.03, h * 0.6, col='#c8a058')
    cauldron(cv, 0.84, 0.66, 0.18, col='#3a3a3e', fill='#c8c0b0')
    smoke(cv, 0.84, 0.48, 0.06, 4, '#f0ece4', 0.6)
    for x in np.arange(0.08, 0.6, 0.09):                                   # an open bed in front
        S(cv, ell(x, 0.90, 0.045, 0.035) * band(-9, 0.90), '#7a5434', bv=0.012, gl=0.1, sh=0.25)
    P = figure(cv, 0.70, 0.96, 0.30, d=-1, pose='carry', coat='#8a6a4a', legs='#4a3a30', hat='cap', hatc='#4a3a2a')
    hx, hy = P['a1'][1]
    S(cv, union(rect(hx - 0.07, hy - 0.02, hx - 0.01, hy + 0.04), line([(hx - 0.07, hy), (hx - 0.13, hy + 0.04)], mw(0.012, 0.005))), '#8a8e96', bv=0.006, gl=0.5, sh=0.3)   # watering can
    cv.over('#a8d0f0', lines([((hx - 0.13 - 0.01 * k, hy + 0.05), (hx - 0.15 - 0.01 * k, hy + 0.10)) for k in range(3)], mw(0.005, 0.002)) * 0.7)


@impr()
def hz_impr_hydrophone_array(cv):
    cv.fill(vgrad('#1a4a7a', '#041026', 0.0, 1.0))
    for i in range(5):
        x = 0.05 + 0.22 * i
        cv.add('#6ab0e0', blur(poly([(x, 0.0), (x + 0.04, 0.0), (x + 0.16, 0.7), (x + 0.08, 0.7)]), 0.03) * 0.10)
    whale(cv, 0.52, 0.30, 0.74, d=1)
    S(cv, blob([(XL, 0.78), (0.2, 0.74), (0.5, 0.77), (0.8, 0.72), (XR, 0.76), (XR, 1.1), (XL, 1.1)]), vgrad('#3a4a4a', '#141c20', 0.72, 1.0), bv=0.01, sh=0, ol=0.3)
    specks(cv, band(0.80, 1.0), 60, 0.006, '#5a6a6a', 0.6)
    gp = GP(yh=0.60, h=1.0, f=0.5)
    pts = [gp.p(-1.8 + 0.5 * k, 1.3 + 0.9 * k) for k in range(7)]
    thin(cv, curve(pts, mw(0.01, 0.004)), '#1a1a1c')                     # the cable along the sea floor
    for k, (x, y) in enumerate(pts[:-1]):                                # grey cylindrical hydrophones on it
        s = 0.20 / (1 + 0.4 * k)
        S(cv, rot(union(rect(x - s * 0.5, y - s * 0.22, x + s * 0.5, y + s * 0.22), ell(x - s * 0.5, y, s * 0.1, s * 0.22), ell(x + s * 0.5, y, s * 0.1, s * 0.22)), 20, x, y),
          vgrad('#c8ccd2', '#5a6068', y - s * 0.2, y + s * 0.2), bv=0.01, gl=0.6, sh=0.3)
        glowdot(cv, x, y - s * 0.12, s * 0.06, '#7affd0', 0.6)


@impr()
def hz_impr_rodwell(cv):
    sky(cv, '#c89a7a', '#f0d8c0', 0.28, 0.0)
    S(cv, blob([(XL, 0.30), (0.1, 0.24), (0.4, 0.21), (0.7, 0.23), (XR, 0.26), (XR, 0.34), (XL, 0.34)]), vgrad('#ffffff', '#d8dce4', 0.2, 0.34), bv=0.01, gl=0.3, sh=0, ol=0.25)  # the polar cap
    land(cv, 0.30, '#c0704a', '#7a3a24', 0.35, 14)
    for (y, x0, x1) in ((0.40, -0.1, 0.5), (0.52, 0.3, 1.1), (0.70, -0.1, 0.4), (0.84, 0.55, 1.1)):     # streaks of ground ice
        cv.over('#f4f6fa', blob([(x0, y), ((x0 + x1) / 2, y - 0.02), (x1, y + 0.01), ((x0 + x1) / 2, y + 0.03)]) * 0.85)
    # the insulated drilling hut: a white padded box on skids, a gold-foil roof
    S(cv, rect(0.18, 0.62, 0.56, 0.66), '#5a5a60', bv=0.004, sh=0.35)
    S(cv, rrect(0.20, 0.42, 0.54, 0.63, 0.03), vgrad('#f4f4f2', '#b8bcc4', 0.42, 0.63), bv=0.02, gl=0.4, sh=0.35)
    cv.over('#a8acb4', lines([((x, 0.43), (x, 0.62)) for x in np.arange(0.24, 0.54, 0.05)], mw(0.006, 0.0025)) * 0.6)
    S(cv, rect(0.19, 0.39, 0.55, 0.43), vgrad('#ffe08a', '#a8741a', 0.39, 0.43), bv=0.006, gl=0.8, sh=0.2)
    D(cv, ell(0.30, 0.52, 0.035), '#3a5a7a')
    S(cv, rect(0.42, 0.24, 0.45, 0.40), '#8a8e96', bv=0.004, gl=0.5, sh=0.3)          # the drill mast
    solar_wing(cv, 0.86, 0.44, 0.20, 0.10, -10)
    # the hose into the borehole, steam of melt water
    S(cv, curve([(0.54, 0.58), (0.66, 0.66), (0.72, 0.78), (0.76, 0.80)], mw(0.022, 0.009)), '#e0a030', bv=0.006, gl=0.5, sh=0.3)
    S(cv, ell(0.78, 0.81, 0.05, 0.02), '#2a1810', bv=0.004, sh=0, depth=-1)
    S(cv, union(rect(0.755, 0.76, 0.805, 0.81), ell(0.78, 0.76, 0.025, 0.008)), '#9aa0a8', bv=0.004, gl=0.5, sh=0.3)
    smoke(cv, 0.78, 0.70, 0.04, 4, '#ffffff', 0.35)
    figure(cv, 0.90, 0.96, 0.26, d=-1, pose='hold', coat='#f2f4f6', legs='#d8dce0', hat='spacehelm', weapon_='tablet')


if __name__ == '__main__':
    run('icons_r11_wn', ICONS, 'r11_wn', procs=4)
