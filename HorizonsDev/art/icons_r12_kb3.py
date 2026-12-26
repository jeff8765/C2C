"""Round 12 "Worldwright" - batch KB, painter r12-art-a: the four late World Wonders of water (Sand Motor, MOSE,
Chek Lap Kok, Rhine-Main-Danube Canal) and the six National Wonders (10 ids, icon + splash). Helpers from icons_r12_kb1.

    python icons_r12_kb3.py [ids] [--procs 4]                                 -> art/out/r12_kb3/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r12_kb3.py; Remove-Item Env:PAINT_MODE  -> the splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_wm import figure, crowd, table, tex                             # noqa: F401
from icons_r11_pa import pylon, rockfx                                         # noqa: F401
from icons_r12_kb1 import (L0, L1, ripples, water, earth, dilate_, px_at, persp_ys, persp_grid, persp_band, poplar,
                           round_tree, polder_mill, church_tower)                # noqa: F401
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def chair(cv, x, base, s, col='#7a5030', d=0):
    """A plain wooden chair seen from the front, slightly turned (d)."""
    S(cv, rect(x - s * 0.22, base - s * 0.48, x + s * 0.22, base - s * 0.40), col, bv=0.003, gl=0.3, sh=0.25)
    for k in (-1, 1):
        S(cv, rect(x + k * s * 0.18 - s * 0.03, base - s * 1.0, x + k * s * 0.18 + s * 0.03, base), darken(col, 0.1), bv=0.002, gl=0.2, sh=0.25)
    for y in (base - s * 0.92, base - s * 0.76, base - s * 0.62):
        D(cv, rect(x - s * 0.18, y - s * 0.03, x + s * 0.18, y + s * 0.03), lighten(col, 0.08))


def gothic_portal(cv, cx, base, w, h, col='#d8b478'):
    """A Gothic cathedral doorway: pointed archivolts with niche statues in the jambs, a rose above, a gable."""
    S(cv, rect(cx - w * 0.75, base - h * 1.25, cx + w * 0.75, base), vgrad(lighten(col, 0.06), darken(col, 0.2), base - h * 1.3, base), bv=0.008, gl=0.15, sh=0.3)
    cv.over(darken(col, 0.3), lines([((cx - w * 0.75, y), (cx + w * 0.75, y)) for y in np.arange(base - h * 1.2, base, 0.035)], mw(0.004, 0.0015)) * 0.3)
    S(cv, poly([(cx - w * 0.72, base - h * 1.0), (cx, base - h * 1.42), (cx + w * 0.72, base - h * 1.0)]), lighten(col, 0.05), bv=0.006, gl=0.2, sh=0.2)
    S(cv, ring(cx, base - h * 1.12, w * 0.14, w * 0.14, mw(0.012, 0.005)), darken(col, 0.15), bv=0.003, sh=0.1)
    D(cv, ell(cx, base - h * 1.12, w * 0.11), '#3a3040', depth=-1)
    for i, k in enumerate((1.0, 0.82, 0.64)):
        hw = w * 0.5 * k
        sp = base - h * 0.55
        arch = poly([(cx - hw, base)] + bez((cx - hw, sp), (cx - hw, sp - h * 0.35 * k), (cx, sp - h * 0.45 * k), 10) +
                    bez((cx, sp - h * 0.45 * k), (cx + hw, sp - h * 0.35 * k), (cx + hw, sp), 10) + [(cx + hw, base)])
        S(cv, arch, darken(col, 0.06 + 0.07 * i), bv=0.006, gl=0.2, sh=0.1 if i else 0.3, ol=0.45)
    door = poly([(cx - w * 0.22, base)] + bez((cx - w * 0.22, base - h * 0.45), (cx - w * 0.22, base - h * 0.62), (cx, base - h * 0.68), 8) +
                bez((cx, base - h * 0.68), (cx + w * 0.22, base - h * 0.62), (cx + w * 0.22, base - h * 0.45), 8) + [(cx + w * 0.22, base)])
    D(cv, door, '#4a2e1c', depth=-1)
    for k in (-1, 1):
        for j in range(3):
            sx = cx + k * w * (0.30 + 0.06 * j)
            S(cv, union(ell(sx, base - h * 0.52, w * 0.022, w * 0.03), rect(sx - w * 0.025, base - h * 0.49, sx + w * 0.025, base - h * 0.30)), lighten(col, 0.12), bv=0.003, gl=0.2, sh=0.15, ol=0.4)


def level_tripod(cv, x, base, h, brass=BRASS, wood='#8a5a2a'):
    """A surveyor's level (telescope with bubble) on a wooden tripod."""
    hy = base - h * 0.78
    for dx in (-0.32, 0.05, 0.30):
        thin(cv, line([(x, hy), (x + dx * h, base)], mw(0.016, 0.006)), wood, sh=0.25)
    S(cv, rect(x - h * 0.05, hy - h * 0.02, x + h * 0.05, hy + h * 0.03), '#3a3a3a', bv=0.004, gl=0.4, sh=0.2)
    S(cv, rect(x - h * 0.03, hy - h * 0.08, x + h * 0.03, hy - h * 0.02), brass, bv=0.003, gl=0.6, sh=0.2)
    tube = poly([(x - h * 0.30, hy - h * 0.12), (x + h * 0.26, hy - h * 0.15), (x + h * 0.26, hy - h * 0.08), (x - h * 0.30, hy - h * 0.06)])
    S(cv, tube, vgrad(lighten(brass, 0.3), darken(brass, 0.3), hy - h * 0.15, hy - h * 0.06), bv=0.006, gl=0.7, sh=0.3)
    S(cv, ell(x + h * 0.27, hy - h * 0.115, h * 0.025, h * 0.045), '#2a3a4a', bv=0.003, gl=0.8, sh=0.1)
    S(cv, rect(x - h * 0.08, hy - h * 0.20, x + h * 0.08, hy - h * 0.15), '#e8e4d8', bv=0.002, gl=0.4, sh=0.1)
    D(cv, ell(x, hy - h * 0.175, h * 0.02, h * 0.012), '#7ad08a')


def stake(cv, x, base, h, flag='#c8302a'):
    thin(cv, line([(x, base), (x, base - h)], mw(0.010, 0.004)), '#c8a878', sh=0.2)
    S(cv, poly([(x, base - h), (x + h * 0.25, base - h * 0.92), (x, base - h * 0.84)]), flag, bv=0.002, gl=0.2, sh=0.1)


def mitre_lock(cv, x0, x1, base, top, col='#a8a090', gate='#6a4a2a'):
    """A stone canal lock seen from the side: chamber walls and a pair of wooden mitre gates with balance beams."""
    S(cv, rect(x0, top, x1, base), vgrad(lighten(col, 0.05), darken(col, 0.2), top, base), bv=0.006, gl=0.15, sh=0.3)
    cv.over(darken(col, 0.3), lines([((x0, y), (x1, y)) for y in np.arange(top + 0.02, base, 0.025)], mw(0.004, 0.0015)) * rect(x0, top, x1, base) * 0.35)
    gx = x0 + (x1 - x0) * 0.35
    S(cv, rect(gx - 0.012, top - 0.07, gx + 0.012, base - 0.01), gate, bv=0.003, gl=0.2, sh=0.2)
    thin(cv, line([(gx, top - 0.06), (gx - 0.16, top - 0.03)], mw(0.016, 0.006)), gate, sh=0.25)
    water(cv, rect(x0 + 0.01, top + 0.02, x1 - 0.01, top + 0.05), top, top + 0.05, '#8ab8d0', '#4a7a98', rip=0)


def lock_view(cv, cx, top, base, w, col='#b8b0a0', gate='#5a3a1e'):
    """art fix r12: a stone canal lock seen from above and in front - the chamber narrowing away from the viewer,
    low water in the near chamber, high water beyond a pair of mitre gates meeting in a V that points upstream, the
    gates' balance beams lying out over the copings, white water spilling through the paddles."""
    wf = w * 0.45
    L = lambda y: cx - (wf + (w - wf) * (y - top) / (base - top)) / 2
    R = lambda y: cx + (wf + (w - wf) * (y - top) / (base - top)) / 2
    cop = 0.035
    S(cv, poly([(L(top) - cop * 0.6, top), (R(top) + cop * 0.6, top), (R(base) + cop * 1.4, base), (L(base) - cop * 1.4, base)]),
      vgrad('#d8d2c4', '#9a9282', top, base), bv=0.008, gl=0.2, sh=0.35, ol=0.6)                           # the copings / walls
    gy = top + (base - top) * 0.42
    high = poly([(L(top), top), (R(top), top), (R(gy), gy), (L(gy), gy)])
    water(cv, high, top, gy, '#9ac8e0', '#4a88b0', rip=0.3)
    low = poly([(L(gy), gy), (R(gy), gy), (R(base), base), (L(base), base)])
    S(cv, low, vgrad('#6a6458', '#8a8272', gy, base), bv=0.004, gl=0.1, sh=0.2)                          # the chamber's wet walls
    lw = poly([(L(gy + 0.08) + 0.01, gy + 0.08), (R(gy + 0.08) - 0.01, gy + 0.08), (R(base) - 0.015, base), (L(base) + 0.015, base)])
    water(cv, lw, gy, base, '#7ab0cc', '#2a6a90', rip=0.3)
    cv.over('#5a5244', lines([((L(gy) + 0.01, y), (R(gy) - 0.01, y)) for y in np.arange(gy + 0.02, gy + 0.08, 0.02)], mw(0.004, 0.0016)) * low * 0.4)
    apex = (cx, gy - 0.05)
    for sgn, edge in ((-1, L), (1, R)):                                                                   # the two gate leaves
        heel = (edge(gy), gy)
        leaf = poly([heel, apex, (apex[0], apex[1] + 0.06), (heel[0], heel[1] + 0.06)])
        S(cv, leaf, vgrad(lighten(gate, 0.15), darken(gate, 0.2), gy - 0.05, gy + 0.06), bv=0.004, gl=0.3, sh=0.3, ol=0.5)
        cv.over(darken(gate, 0.4), line([(heel[0], heel[1] + 0.03), (apex[0], apex[1] + 0.03)], mw(0.005, 0.002)) * 0.7)
        thin(cv, line([(heel[0], heel[1] - 0.005), (heel[0] + sgn * w * 0.38, heel[1] + 0.035)], mw(0.022, 0.008)), gate, sh=0.3)   # balance beam
    cv.add('#ffffff', blur(union(rect(cx - w * 0.16, gy + 0.065, cx - w * 0.06, gy + 0.10), rect(cx + w * 0.06, gy + 0.065, cx + w * 0.16, gy + 0.10)), 0.008) * 0.8)


def model_estuary(cv, x0, x1, yt, yb, col='#7aa860'):
    """A hydraulic scale model on the floor seen at a slant: model land, branching channels with water, little dikes."""
    m = poly([(x0 + 0.08, yt), (x1 - 0.08, yt), (x1, yb), (x0, yb)])
    S(cv, m, vgrad('#c8c4b8', '#8a867c', yt, yb), bv=0.008, gl=0.15, sh=0.35)
    inner = poly([(x0 + 0.10, yt + 0.015), (x1 - 0.10, yt + 0.015), (x1 - 0.025, yb - 0.02), (x0 + 0.025, yb - 0.02)])
    cv.over(vgrad(lighten(col, 0.1), darken(col, 0.15), yt, yb), inner)
    tex(cv, inner, 0.2, 30)
    cx = (x0 + x1) / 2
    main = [(cx - 0.02, yt + 0.015), (cx - 0.05, yt + (yb - yt) * 0.4), (cx + 0.02, yt + (yb - yt) * 0.75), (cx + 0.06, yb - 0.02)]
    ch = taper(main, 0.02, 0.10)
    for (a, b, c) in (((cx - 0.05, yt + (yb - yt) * 0.4), (cx - 0.20, yt + (yb - yt) * 0.6), (x0 + 0.06, yb - 0.02)),
                      ((cx + 0.02, yt + (yb - yt) * 0.5), (cx + 0.18, yt + (yb - yt) * 0.62), (x1 - 0.06, yb - 0.02)),
                      ((cx - 0.03, yt + (yb - yt) * 0.2), (cx + 0.12, yt + (yb - yt) * 0.25), (x1 - 0.12, yt + (yb - yt) * 0.38))):
        ch = union(ch, taper(bez(a, b, c, 10), 0.012, 0.05))
    ch = ch * inner
    water(cv, ch, yt, yb, '#9ad4f0', '#2a7ab0', rip=0.5)
    cv.over('#e8e4d8', ring(cx + 0.06, yb - 0.02, 0.10, 0.02, mw(0.008, 0.003)) * inner * 0.8)
    return inner


def basin_map(cv, x0, y0, x1, y1, ang=0.0, paper='#efe6c8'):
    """A map of a whole river basin: the branching river network inside a dashed watershed line, a dam marked red."""
    pm = rot(rect(x0, y0, x1, y1), ang, (x0 + x1) / 2, (y0 + y1) / 2)
    S(cv, pm, paper, bv=0.004, gl=0.2, sh=0.35)
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0), (y1 - y0)
    R_ = lambda m: rot(m, ang, cx, cy)
    cv.over('#b8d0a0', R_(ell(cx, cy, w * 0.42, h * 0.40)) * 0.7)
    trunk = [(cx - w * 0.38, cy + h * 0.30), (cx - w * 0.1, cy + h * 0.05), (cx + w * 0.15, cy - h * 0.02), (cx + w * 0.40, cy - h * 0.25)]
    segs = [trunk]
    for t, dy in ((0, 1), (1, -1), (2, 1), (1, 1), (2, -1)):
        px_, py_ = trunk[t + 1] if t < 3 else trunk[t]
        segs.append([(px_, py_), (px_ + w * 0.08, py_ + dy * h * 0.22), (px_ + w * 0.04, py_ + dy * h * 0.34)])
    cv.over('#2a6ab0', R_(lines(segs, mw(0.010, 0.004))))
    cv.over('#2a6ab0', R_(line(trunk, mw(0.018, 0.007))))
    for t in (1, 2):
        dx_, dy_ = trunk[t]
        S(cv, R_(rect(dx_ - w * 0.02, dy_ - h * 0.06, dx_ + w * 0.02, dy_ + h * 0.06)), '#c8302a', bv=0.002, gl=0.2, sh=0.1, ol=0.4)


def dam_front(cv, x0, x1, top, base, col='#e4e2da'):
    """A straight concrete gravity dam with a powerhouse at its foot (seen from downstream)."""
    S(cv, poly([(x0, top), (x1, top), (x1 + 0.02, base), (x0 - 0.02, base)]), vgrad(col, darken(col, 0.25), top, base), bv=0.008, gl=0.2, sh=0.35)
    cv.over(darken(col, 0.35), lines([((x, top + 0.01), (x, base)) for x in np.arange(x0 + 0.04, x1, 0.05)], mw(0.004, 0.0015)) * 0.4)
    S(cv, rect(x0 - 0.01, top - 0.015, x1 + 0.01, top + 0.005), lighten(col, 0.05), bv=0.003, gl=0.3, sh=0.2)
    cx = (x0 + x1) / 2
    S(cv, rect(cx - (x1 - x0) * 0.3, base - (base - top) * 0.35, cx + (x1 - x0) * 0.3, base + 0.01), vgrad('#d8d6ce', '#9a988e', base - 0.1, base), bv=0.006, gl=0.2, sh=0.3)
    D(cv, union(*[rect(x, base - (base - top) * 0.28, x + 0.014, base - 0.01) for x in np.arange(cx - (x1 - x0) * 0.27, cx + (x1 - x0) * 0.27, 0.03)]), '#3a4656', depth=-1)


# ===================================================================================== Atomic / Information World Wonders
@wonder('atomic', 'sea', tod='day', horizon=0.10, water='#4a9a90', people='none', clouds=0.2)
def hz_sand_motor(cv):
    sea = band(0.10, 1.03)
    # art fix r12 (unreadable at 32 px): deeper sea, a wider beach and dune band in the icon
    water(cv, sea, 0.10, 1.0, '#4a9ab8', '#14507a', rip=0.35)
    # the long straight coast on the right: beach, dunes, dune grass
    coast = lambda y: (0.70 if ICON else 0.80) + 0.10 * (y - 0.1)
    ys = np.linspace(0.08, 1.05, 30)
    beach = poly([(coast(y), y) for y in ys] + [(L1 + 0.1, 1.05), (L1 + 0.1, 0.08)])
    cv.over(vgrad('#efe2c0', '#e0cc9c', 0.1, 1.0), beach)
    dunes = poly([(coast(y) + (0.09 if ICON else 0.06) + 0.02 * (y - 0.1), y) for y in ys] + [(L1 + 0.1, 1.05), (L1 + 0.1, 0.08)])
    cv.over(vgrad('#a8b880', '#7a9a5a', 0.1, 1.0), dunes)
    tex(cv, dunes, 0.3, 26)
    # the hook of new sand curving out from the coast into the sea, its shallow lagoon inside
    outer = [(coast(0.20), 0.20)] + bez((0.56, 0.22), (0.22, 0.30), (0.24, 0.56), 14) + bez((0.24, 0.56), (0.26, 0.76), (0.56, 0.84), 12)[1:]
    inner = bez((0.54, 0.78), (0.38, 0.72), (0.40, 0.58), 10) + bez((0.40, 0.58), (0.44, 0.46), (coast(0.46) + 0.01, 0.46), 8)[1:]
    hook = poly(outer + [(0.62, 0.84), (0.60, 0.80)] + inner + [(coast(0.46) + 0.05, 0.46), (coast(0.20) + 0.05, 0.20)])
    lag = poly(inner + [(coast(0.80), 0.80), (0.58, 0.80)])
    water(cv, dilate_(hook, 0.03) * np.clip((coast(0.5) + 0.02 - XN) / 0.06, 0, 1), 0.1, 1.0, '#a8dcd0', '#5aa8a0', rip=0)   # shallows (art fix r12: soft edge, no hard cut)
    S(cv, hook, vgrad('#f8eed4', '#dcc698', 0.15, 0.9), bv=0.02, gl=0.25, sh=0.25, ol=0.35)
    tex(cv, hook, 0.12, 30)
    water(cv, blur(lag, 0.02), 0.5, 0.9, '#c8f0e8', '#7ac8c0', rip=0)                     # art fix r12: soft mouth, no hard edge
    cv.add('#ffffff', blur(sub(dilate_(hook, 0.012), hook) * band(-9, 0.86) * (XN < 0.6), 0.006) * 0.7)
    cv.over('#c8b888', lines([((0.24 + 0.02 * k, 0.40 + 0.08 * k), (0.34 + 0.02 * k, 0.36 + 0.08 * k)) for k in range(3)], mw(0.006, 0.0025)) * hook * 0.4)
    if not ICON:     # walkers and kites on the beach
        for x, y, c in ((1.00, 0.70, '#c8302a'), (1.04, 0.52, '#2a6ac8'), (0.40, 0.70, '#e8b020')):
            figure(cv, x, y, 0.06, d=1, pose='walk', coat='#3a4a6a', legs='#2a2a30', hat='hair')
            thin(cv, line([(x + 0.01, y - 0.05), (x + 0.10, y - 0.22)], 0.0015), '#ffffff', sh=0)
            S(cv, poly([(x + 0.10, y - 0.25), (x + 0.125, y - 0.22), (x + 0.10, y - 0.19), (x + 0.075, y - 0.22)]), c, bv=0.002, gl=0.3, sh=0.2)
        for x in (1.14, 1.20):
            figure(cv, x, 0.88, 0.07, d=-1, pose='walk', coat='#8a3a2a', legs='#2a2a30', hat='hair')


@wonder('information', 'sea', tod='dusk', horizon=0.50, water='#2a7a80', people='none')
def hz_mose(cv):
    # the city on the water at dusk: domes and bell towers behind the calm lagoon
    sil = '#6a4a5a'
    for x, kind, s in ((0.10, 'tower', 0.20), (0.30, 'dome', 0.12), (0.46, 'dome', 0.08), (0.62, 'tower', 0.16), (0.80, 'dome', 0.10)) + \
            (((-0.18, 'dome', 0.10), (-0.06, 'tower', 0.14), (1.06, 'dome', 0.12), (1.20, 'tower', 0.18)) if not ICON else ()):
        if kind == 'tower':
            S(cv, rect(x - 0.016, 0.50 - s, x + 0.016, 0.505), sil, bv=0.003, gl=0.1, sh=0.1, ol=0.3)
            S(cv, poly([(x - 0.02, 0.50 - s), (x, 0.50 - s - 0.05), (x + 0.02, 0.50 - s)]), sil, bv=0.002, sh=0.1, ol=0.3)
        else:
            S(cv, union(rect(x - s * 0.6, 0.50 - s * 0.6, x + s * 0.6, 0.505), ell(x, 0.50 - s * 0.6, s * 0.4, s * 0.4) * band(-9, 0.50 - s * 0.6)), sil, bv=0.004, gl=0.15, sh=0.1, ol=0.3)
    cv.over(sil, band(0.47, 0.505))
    water(cv, band(0.505, 0.66), 0.5, 0.66, '#d8a0a0', '#4a7a84', rip=0.2)
    # the open sea in front, higher and rougher
    water(cv, band(0.62, 1.03), 0.62, 1.0, '#3a8a90', '#14444a', rip=0.6, dens=45)
    # the row of yellow flap gates raised across the inlet, receding to the right
    n = 6 if ICON else 12
    a0, a1 = (-0.02 if ICON else L0, 0.86), (1.04 if ICON else L1, 0.62)
    for i in range(n):
        t0, t1 = i / n + 0.008, (i + 1) / n - 0.008
        p0 = (a0[0] + (a1[0] - a0[0]) * t0, a0[1] + (a1[1] - a0[1]) * t0)
        p1 = (a0[0] + (a1[0] - a0[0]) * t1, a0[1] + (a1[1] - a0[1]) * t1)
        k = 1.0 - 0.5 * (t0 + t1) / 2 * (1.0 if ICON else 0.6)
        lift = (-0.05 * k, -0.20 * k)
        face = poly([p0, p1, (p1[0] + lift[0], p1[1] + lift[1]), (p0[0] + lift[0], p0[1] + lift[1])])
        S(cv, face, vgrad('#ffe060', '#d89a10', min(p0[1], p1[1]) + lift[1], max(p0[1], p1[1])), bv=0.008, gl=0.5, sh=0.3, ol=0.5)
        top_ = poly([(p0[0] + lift[0], p0[1] + lift[1]), (p1[0] + lift[0], p1[1] + lift[1]), (p1[0] + lift[0] + 0.012 * k, p1[1] + lift[1] - 0.012 * k),
                     (p0[0] + lift[0] + 0.012 * k, p0[1] + lift[1] - 0.012 * k)])
        S(cv, top_, '#fff0a0', bv=0.002, gl=0.4, sh=0.1, ol=0.45)
        cv.over('#a87008', lines([((p0[0] + (p1[0] - p0[0]) * u + lift[0] * 0.1, p0[1] + (p1[1] - p0[1]) * u + lift[1] * 0.1),
                                   (p0[0] + (p1[0] - p0[0]) * u + lift[0] * 0.9, p0[1] + (p1[1] - p0[1]) * u + lift[1] * 0.9)) for u in (0.33, 0.66)], mw(0.005, 0.002)) * face * 0.5)
    cv.add('#ffffff', blur(line([a0, a1], mw(0.02, 0.008)), 0.006) * 0.6)
    if ICON:
        S(cv, poly([(0.90, 0.64), (1.06, 0.60), (1.06, 0.66), (0.92, 0.69)]), '#a8a49a', bv=0.004, gl=0.2, sh=0.3)
    else:
        S(cv, poly([(-0.30, 0.89), (-0.12, 0.84), (-0.10, 0.90), (-0.30, 0.95)]), '#a8a49a', bv=0.004, gl=0.2, sh=0.3)
        house(cv, -0.20, 0.87, 0.08, 0.06, wall='#e0dcd2', roof='flat', windows='band', door=False)


@wonder('information', 'sea', tod='day', horizon=0.30, water='#2a8a7a', people='none')
def hz_chek_lap_kok(cv):
    # the steep green mountains of the big island behind
    for pts in ([(L0, 0.34), (-0.05, 0.20), (0.12, 0.10), (0.26, 0.22), (0.40, 0.16), (0.52, 0.30), (0.52, 0.42), (L0, 0.42)],
                [(0.48, 0.36), (0.62, 0.20), (0.78, 0.12), (0.92, 0.24), (1.08, 0.16), (L1, 0.26), (L1, 0.42), (0.48, 0.42)]):
        q_ = 5 if pts[0][0] < 0.3 else 9
        m = poly(KS.crest(pts[:-2], q_, rough=0.17) + pts[-2:])
        S(cv, m, vgrad('#6a9f58', '#2f6a42', 0.1, 0.40), bv=0.006, gl=0.05, sh=0.2, ol=0.3)
        KS.woods(cv, m * KS.step(0.13, 0.27, YN + 0.03 * noise(cv.rng, 18, 2)), '#3f7a40', mw(0.022, 0.0105), q_, grow=2.0, y0=0.2, a=0.75, other='#2f6640')
        KS.rock_face(cv, m, q_ + 30, a=0.95, ribs=1.25)
        cv.over('#bfe0e4', m * KS.step(0.26, 0.42, YN) * 0.34)                      # sea haze at the foot
    water(cv, band(0.40, 1.03), 0.40, 1.0, '#4aa898', '#1a5a5a', rip=0.35)
    # the flat island platform with two runways and the terminal under its long vaulted roof
    pf = poly([(0.10, 0.46), (0.90, 0.46), (1.02 if ICON else 1.10, 0.90), (-0.02 if ICON else -0.10, 0.90)])
    S(cv, pf, vgrad('#9aa890', '#7a8a72', 0.46, 0.9), bv=0.01, gl=0.15, sh=0.35, ol=0.5)
    cv.over('#e8e4d4', sub(dilate_(pf, 0.008), pf) * 0.8)
    for y0, y1 in ((0.49, 0.53), (0.80, 0.86)):
        rw = poly([(0.10 + (y0 - 0.46) * -0.27, y0), (0.90 - (y0 - 0.46) * -0.27, y0), (0.90 - (y1 - 0.46) * -0.27, y1), (0.10 + (y1 - 0.46) * -0.27, y1)]) * pf
        cv.over('#4a4e52', rw)
        cv.over('#f4f4f0', lines([((x, (y0 + y1) / 2), (x + 0.03, (y0 + y1) / 2)) for x in np.arange(L0, L1, 0.06)], mw(0.006, 0.002)) * rw)
    # art fix r12 (the row of half-ellipses read as white bumps): the terminal's roof as a broad low block seen from
    # above, its LONG shallow barrel vaults running front to back (each shaded light to dark across), glass front
    S(cv, poly([(0.17, 0.585), (0.83, 0.585), (0.87, 0.705), (0.13, 0.705)]), '#5a6a72', bv=0.006, gl=0.1, sh=0.4, ol=0.6)
    nv = 8
    for i in range(nv):
        ua, ub = i / nv, (i + 1) / nv
        xa0, xb0 = 0.17 + 0.66 * ua, 0.17 + 0.66 * ub
        xa1, xb1 = 0.13 + 0.74 * ua, 0.13 + 0.74 * ub
        vm = poly([(xa0, 0.585), (xb0, 0.585), (xb1, 0.69), (xa1, 0.69)])
        S(cv, vm, hgrad('#ffffff', '#8a96a2', xa1, xb1), bv=0.003, gl=0.7, sh=0.15, ol=0.35)
        S(cv, ell((xa1 + xb1) / 2, 0.69, (xb1 - xa1) / 2, 0.018) * band(-9, 0.69), hgrad('#eef2f6', '#9aa6b2', xa1, xb1), bv=0.002, gl=0.6, sh=0.1, ol=0.3)
    D(cv, rect(0.13, 0.69, 0.87, 0.705), '#3a5a6a')
    for k in (-1, 1):                      # the concourse arms of the Y
        S(cv, poly([(0.5 + k * 0.30, 0.70), (0.5 + k * 0.36, 0.70), (0.5 + k * 0.48, 0.78), (0.5 + k * 0.42, 0.78)]), '#dfe4e8', bv=0.004, gl=0.5, sh=0.3, ol=0.45)
    for x, y in ((0.18, 0.75), (0.84, 0.75), (0.30, 0.545), (0.70, 0.545)) + (((-0.02, 0.76), (1.02, 0.76)) if not ICON else ()):
        aircraft(cv, x, y, 0.10, kind='airliner', d=1 if x < 0.5 else -1, col='#f4f6f8', trim='#2a6a5a')
    if not ICON:      # the long bridge to the mainland
        dk = 0.396
        ca = lambda xa, ya, xb, yb, sag: [(xa + (xb - xa) * t, ya + (yb - ya) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 25)]
        main = ca(0.985, 0.279, 1.170, 0.279, 0.100)
        cv.over('#0f3a3a', blur(rect(0.86, dk + 0.012, L1, dk + 0.030), 0.004) * 0.45)
        cv.over('#eef4f4', lines([((x, y), (x, dk)) for x, y in main[2:-2]], 0.0011) * 0.75)
        cv.over('#f4f8f8', union(line(main, 0.0032), line(ca(0.870, dk, 0.985, 0.279, 0.012), 0.0032), line(ca(1.170, 0.279, 1.300, dk + 0.01, 0.012), 0.0032)))
        for x in (0.985, 1.170):                                               # Tsing Ma, two decks for road and rail
            S(cv, union(rect(x - 0.0090, 0.276, x - 0.0040, 0.412), rect(x + 0.0040, 0.276, x + 0.0090, 0.412), rect(x - 0.009, 0.288, x + 0.009, 0.294), rect(x - 0.009, 0.332, x + 0.009, 0.338)), '#f2f4f2', bv=0.0015, sh=0.15, ol=0.35)
        S(cv, rect(0.860, dk, L1, dk + 0.0095), '#dfe6e6', bv=0.0020, sh=0.25, ol=0.35)
        cw = [(1.045, 0.640), (1.110, 0.590), (1.190, 0.545), (1.340, 0.500)]
        cv.over('#0f3a3a', blur(shift(KP.tube(cw, [0.024, 0.019, 0.014, 0.010]), 0.004, 0.016), 0.005) * 0.40)
        S(cv, union(*[rect(x - 0.0025, y, x + 0.0025, y + 0.022) for x, y in ((1.075, 0.622), (1.110, 0.594), (1.145, 0.573), (1.180, 0.553), (1.215, 0.541), (1.245, 0.532))]), '#aab2b2', bv=0.001, sh=0.1)
        S(cv, KP.tube(cw, [0.018, 0.014, 0.010, 0.007]), '#e2e6e4', bv=0.003, gl=0.3, sh=0.2, ol=0.35)                   # the road and rail link to it
        aircraft(cv, -0.12, 0.22, 0.12, kind='airliner', d=1, col='#f4f6f8', trim='#2a6a5a', ang=8)


@wonder('information', 'country', tod='day', horizon=0.36, ground='#5a9a3e', people='none')
def hz_rhine_main_danube_canal(cv):
    K.hills(cv, 0.40, '#4a7a3a', 0.05)
    for x in np.arange(L0, L1, 0.05):        # dark forest on the hills
        K.tree(cv, x, 0.42 + 0.02 * math.sin(x * 21), 0.07, kind='pine', leaf='#2a5a2c')
    vx, vy = 0.50, 0.36
    # the deep lock chamber, looking down it from its upper gates toward the lower gate
    wt_n, wt_f = 0.56, 0.44          # wall tops, near / far
    wl_n, wl_f = 0.96, 0.585         # water, near / far
    lw = poly([(-0.06, wt_n), (0.38, wt_f), (0.43, wl_f), (0.20, wl_n)])
    rw = poly([(1.06, wt_n), (0.62, wt_f), (0.57, wl_f), (0.80, wl_n)])
    for m, g in ((lw, ('#cfcbc0', '#8a867a')), (rw, ('#b0aca0', '#6e6a60'))):
        S(cv, m, hgrad(g[0], g[1], 0.0, 1.0) if m is lw else hgrad(g[1], g[0], 0.0, 1.0), bv=0.004, gl=0.1, sh=0.0, ol=0.5)
        cv.over('#5a5850', lines([((x, 0.0), (x, 1.0)) for x in np.arange(-0.05, 1.06, 0.05)], mw(0.004, 0.0015)) * m * 0.35)
    cv.over('#3a4a3a', lw * band(0.80, 1.0) * 0.25)
    cv.over('#3a4a3a', rw * band(0.80, 1.0) * 0.25)
    # tops of the walls
    S(cv, poly([(L0, wt_n - 0.05), (0.36, wt_f - 0.02), (0.38, wt_f), (-0.06, wt_n)]), '#dcd8cc', bv=0.004, gl=0.2, sh=0.2)
    S(cv, poly([(L1, wt_n - 0.05), (0.64, wt_f - 0.02), (0.62, wt_f), (1.06, wt_n)]), '#dcd8cc', bv=0.004, gl=0.2, sh=0.2)
    # the lower gate in its tall portal at the far end
    S(cv, union(rect(0.36, 0.22, 0.40, 0.60), rect(0.60, 0.22, 0.64, 0.60), rect(0.36, 0.20, 0.64, 0.25)), '#c8c4b8', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.40, 0.44, 0.60, 0.59), vgrad('#5a6a7a', '#2a3440', 0.44, 0.59), bv=0.004, gl=0.4, sh=0.2)
    water(cv, poly([(0.43, wl_f), (0.57, wl_f), (0.80, wl_n), (0.20, wl_n)]), wl_f, wl_n, '#6a9ab0', '#1e4a60', rip=0.3)
    # the long barge rising in the chamber (seen from astern)
    bx, by, bw = 0.50, 0.84, 0.36
    S(cv, poly([(bx - bw / 2, by - 0.18), (bx + bw / 2, by - 0.18), (bx + bw * 0.46, by + 0.04), (bx - bw * 0.46, by + 0.04)]), vgrad('#2a3a4a', '#121a22', by - 0.18, by), bv=0.008, gl=0.3, sh=0.25)
    D(cv, rect(bx - bw * 0.46, by - 0.02, bx + bw * 0.46, by + 0.015), '#a8281e')
    S(cv, poly([(bx - bw * 0.4, by - 0.18), (bx + bw * 0.4, by - 0.18), (bx + bw * 0.22, by - 0.30), (bx - bw * 0.22, by - 0.30)]), '#4a5a68', bv=0.004, gl=0.3, sh=0.1)
    S(cv, rect(bx - 0.06, by - 0.32, bx + 0.06, by - 0.18), '#f0ece2', bv=0.004, gl=0.3, sh=0.25)
    D(cv, rect(bx - 0.05, by - 0.30, bx + 0.05, by - 0.26), '#2a3a4a')
    cv.add('#ffffff', blur(rect(bx - bw * 0.5, by + 0.03, bx + bw * 0.5, by + 0.05), 0.006) * 0.4)
    if not ICON:      # the side ponds stepped down the hill, a medieval town with spires in the valley
        for i in range(3):
            y = 0.62 + 0.10 * i
            m = poly([(1.06 + 0.02 * i, y), (L1, y - 0.03), (L1, y + 0.06), (1.08 + 0.02 * i, y + 0.08)])
            S(cv, m, '#c8c4b8', bv=0.004, sh=0.2)
            water(cv, m * band(y + 0.01, y + 0.08), y, y + 0.08, '#8ab8d0', '#4a7a98', rip=0)
        for x, sp in ((-0.22, True), (-0.14, False), (-0.08, True), (-0.02, False)):
            house(cv, x, 0.70, 0.06, 0.06, wall='#efe6d4', roof='gable', roofc='#b83a28', windows='rows', door=False)
            if sp:
                church_tower(cv, x + 0.03, 0.70, 0.22, w=0.03)


# ===================================================================================== National Wonders
@wonder('ancient', 'country', tod='day', horizon=0.58, ground='#7aa848', national=True, people='none')
def hz_canal_inspectorate(cv):
    vx, vy = 0.62, 0.58
    if not ICON or True:     # a ziggurat on the horizon of the flat green land
        zx = 0.84 if ICON else 1.0
        for i in range(3):
            w = 0.16 - 0.045 * i
            S(cv, rect(zx - w / 2, 0.58 - 0.04 * (i + 1), zx + w / 2, 0.585 - 0.04 * i), '#b8945e', bv=0.003, gl=0.1, sh=0.15, ol=0.3)
    fl = band(0.58, 1.03)
    cv.over(vgrad('#9ac060', '#6a9a3a', 0.58, 1.0), fl)
    cv.over('#c8c070', lines([((px_at(vx, vy, xb, 0.58), 0.58), (px_at(vx, vy, xb, 1.05), 1.05)) for xb in np.arange(-2, 3, 0.07)], mw(0.006, 0.0025)) * fl * 0.4)
    S(cv, persp_band(vx, vy, 0.30, 0.94, 0.583, 1.05), '#a8885a', bv=0.006, gl=0.1, sh=0.2, ol=0.3)
    water(cv, persp_band(vx, vy, 0.40, 0.84, 0.585, 1.05), 0.58, 1.0, '#8ac4dc', '#2a6a92', rip=0.4)
    # the clay tablet propped on the bank
    tx, ty = 0.30, 0.56
    tm = rot(rrect(tx - 0.17, ty - 0.24, tx + 0.17, ty + 0.24, 0.04), 8, tx, ty)
    S(cv, tm, rgrad(tx - 0.06, ty - 0.12, 0.4, '#d8aa6e', '#8a5a30'), bv=0.03, gl=0.3, sh=0.45)
    rng = cv.rng
    wedges = []
    for r_ in range(7):
        y = ty - 0.17 + r_ * 0.05
        for c in range(6):
            x = tx - 0.12 + c * 0.045 + 0.01 * rng.random()
            if rng.random() < 0.85:
                wedges.append(poly([(x, y), (x + 0.022, y + 0.006), (x, y + 0.014)]))
    wm = rot(union(*wedges), 8, tx, ty) * tm
    D(cv, wm, '#6a4020', depth=-1)
    cv.over('#5a3418', rot(lines([((tx - 0.13, ty - 0.17 + r_ * 0.05 - 0.012), (tx + 0.13, ty - 0.17 + r_ * 0.05 - 0.012)) for r_ in range(1, 7)], mw(0.004, 0.0015)), 8, tx, ty) * tm * 0.4)
    if not ICON:      # the inspector with his staff, the scribe with a tablet, farmers clearing silt
        P = figure(cv, 1.00, 0.95, 0.20, d=-1, pose='hold', coat='#e8dcc0', robe='#a8402a', skin=SKINS[2], hat='hair', hatc='#1a1410', weapon_='staff')
        figure(cv, 1.12, 0.96, 0.18, d=-1, pose='hold', coat='#efe6d0', robe='#efe6d0', skin=SKINS[2], hat='hair', hatc='#1a1410')
        S(cv, rect(1.06, 0.82, 1.10, 0.86), '#c89a5e', bv=0.004, gl=0.2, sh=0.2)
        for x, pose in ((-0.18, 'work'), (-0.08, 'carry'), (0.62, 'work')):
            P = figure(cv, x, 0.98 if x < 0 else 0.80, 0.15 if x < 0 else 0.11, d=1, pose=pose, coat='#d8c8a0', legs=SKINS[3], skin=SKINS[3], hat='hair')
            if pose == 'carry':
                S(cv, ell(P['a1'][1][0], P['a1'][1][1] - 0.012, 0.03, 0.02), '#a88048', bv=0.006, gl=0.2, sh=0.2)


@wonder('medieval', 'town', tod='day', horizon=0.86, ground='#c8b48a', national=True, people='none')
def hz_tribunal_of_waters(cv):
    gothic_portal(cv, 0.50, 0.80, 0.56 if ICON else 0.62, 0.48)
    if not ICON:      # orange trees and an irrigation channel beside the cathedral square
        for x in (-0.18, -0.06, 1.06, 1.18):
            round_tree(cv, x, 0.80, 0.26, '#2f6a2c')
            S(cv, ells([(x + dx, 0.62 + dy, 0.012, 0.012) for dx, dy in ((-0.05, 0.02), (0.03, -0.02), (0.06, 0.03), (-0.02, -0.04))]), '#f08a20', bv=0.003, gl=0.5, sh=0.1)
        water(cv, rect(L0, 0.82, -0.02, 0.85), 0.82, 0.85, '#8ac4dc', '#3a7aa8', rip=0)
        water(cv, rect(1.02, 0.82, L1, 0.85), 0.82, 0.85, '#8ac4dc', '#3a7aa8', rip=0)
    S(cv, band(0.80, 1.03), vgrad('#d8c49a', '#a8946a', 0.8, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cv.over('#8a7a5a', lines([((L0, y), (L1, y)) for y in (0.86, 0.93)], mw(0.004, 0.0015)) * 0.4)
    # the semicircle of chairs (and in the splash the syndics in their black smocks)
    n = 8
    pos = []
    for i in range(n):
        a = math.pi * (0.06 + 0.88 * i / (n - 1))
        pos.append((0.50 - 0.40 * math.cos(a), 0.82 + 0.10 * math.sin(a)))
    pos.sort(key=lambda p: p[1])
    for x, y in pos:
        s = 0.13 + 0.06 * (y - 0.82) / 0.1
        if ICON:
            chair(cv, x, y + 0.03, s)
        else:
            chair(cv, x, y + 0.03, s)
            figure(cv, x, y + 0.03, s * 1.15, d=1 if x < 0.5 else -1, pose='sit', coat='#1e1e22', legs='#1e1e22', skin=SKINS[2], hat='hair')
    if not ICON:     # a farmer stands before them to speak, a small crowd watches
        figure(cv, 0.50, 0.99, 0.20, d=1, pose='raise', coat='#3a4a6a', legs='#2a2a30', skin=SKINS[2], hat='cap', hatc='#2a2a2a')
        for x in (-0.20, -0.13, 1.12, 1.20):
            figure(cv, x, 1.0, 0.19, d=1 if x < 0.5 else -1, pose='stand', coat=('#7a3a2a', '#4a6a3a', '#8a6a3a', '#5a4a6a')[int(x * 10) % 4], legs='#3a3430', skin=SKINS[1], hat='hair')


@wonder('renaissance', 'interior', national=True, people='none', horizon=0.70)
def hz_water_board(cv):
    # the tall window: a sluice in the dike and the mills beyond
    wx0, wx1, wy0, wy1 = 0.30, 0.74, 0.10, 0.60
    S(cv, rect(wx0 - 0.03, wy0 - 0.03, wx1 + 0.03, wy1 + 0.03), '#4a3020', bv=0.01, gl=0.2, sh=0.4)
    vw = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#a8d0ec', '#e8f2f6', wy0, wy1), vw)
    cv.over('#6aa048', vw * band(0.42, 1.0))
    water(cv, vw * band(0.40, 0.46), 0.40, 0.46, '#a8d0e4', '#5a8ab0', rip=0)
    cv.over('#5a9a3a', vw * band(0.455, 0.50))
    S(cv, vw * rect(0.46, 0.42, 0.56, 0.51), '#9a5a3a', bv=0.003, gl=0.1, sh=0.1, ol=0.4)
    D(cv, vw * rect(0.48, 0.45, 0.54, 0.51), '#2a2a2a', depth=-1)
    for x, a in ((0.38, 20), (0.66, 40)):
        polder_mill(cv, x, 0.46, 0.18, ang=a, lattice=False)
    cv.over('#3a2818', lines([((0.52, wy0), (0.52, wy1)), ((wx0, 0.33), (wx1, 0.33))], mw(0.016, 0.006)) * 0.9)
    cv.over('#3a2818', lines([((x, wy0), (x, wy1)) for x in np.arange(wx0 + 0.055, wx1, 0.11)] + [((wx0, y), (wx1, y)) for y in np.arange(wy0 + 0.06, wy1, 0.115)], mw(0.005, 0.002)) * vw * 0.45)
    # the table, the map of dikes and drains, the staff of office, a ledger
    S(cv, poly([(L0, 0.70), (L1, 0.70), (L1, 1.03), (L0, 1.03)]), vgrad('#6a4026', '#3a2414', 0.7, 1.0), bv=0.01, gl=0.3, sh=0.3)
    mp = poly([(0.14, 0.72), (0.86, 0.72), (0.94, 0.96), (0.06, 0.96)])
    S(cv, mp, vgrad('#efe2be', '#d8c494', 0.72, 0.96), bv=0.006, gl=0.2, sh=0.4)
    cv.over('#8ab860', mp * poly([(0.20, 0.75), (0.80, 0.75), (0.86, 0.93), (0.14, 0.93)]) * 0.55)
    segs = [((0.5 + (x - 0.5) * (0.6 + 0.4 * (y - 0.72) / 0.24), y), (0.5 + (x - 0.5) * (0.6 + 0.4 * (y + 0.24 - 0.72) / 0.24), y + 0.24)) for x in np.arange(0.18, 0.84, 0.11) for y in (0.72,)]
    segs += [((0.12, y), (0.88, y)) for y in (0.79, 0.86)]
    cv.over('#2a6ab0', lines(segs, mw(0.006, 0.0022)) * mp * 0.85)
    cv.over('#5a4020', ring(0.5, 0.84, 0.36, 0.10, mw(0.012, 0.005)) * mp * 0.6)
    thin(cv, line([(0.10, 0.99), (0.92, 0.76)], mw(0.022, 0.009)), '#2a1a10', sh=0.4)
    S(cv, ell(0.92, 0.76, 0.022), GOLD, bv=0.006, gl=0.7, sh=0.2)
    S(cv, rect(0.04, 0.74, 0.20, 0.80), '#6a2a22', bv=0.006, gl=0.3, sh=0.35)
    D(cv, rect(0.05, 0.745, 0.19, 0.76), '#f2e8cf')
    if not ICON:      # board members in their black coats and collars round the table
        for x, d in ((-0.18, 1), (-0.06, 1), (1.06, -1), (1.18, -1)):
            P = figure(cv, x, 1.02, 0.42, d=d, pose='stand', coat='#1e1c1e', legs='#1e1c1e', skin=SKINS[0], hat='top' if x in (-0.18, 1.18) else 'hair', hatc='#1a1a1a')
            nx_, ny_ = P['n']
            S(cv, ell(nx_, ny_ + 0.005, 0.045, 0.016), '#f4f2ec', bv=0.004, gl=0.3, sh=0.1)


@wonder('renaissance', 'country', tod='day', horizon=0.58, ground='#6a9a48', national=True, people='none')
def hz_canal_commission(cv):
    for x in np.arange(L0, L1, 0.06):          # the wooded hills
        K.tree(cv, x, 0.60 + 0.02 * math.sin(x * 17), 0.12 + 0.04 * math.sin(x * 31), kind='round' if int(x * 50) % 3 else 'pine', leaf='#2f6a2c' if int(x * 50) % 2 else '#3a7a32')
    # the river below, the planned line staked out along the bank
    water(cv, poly([(L0, 0.66), (L1, 0.63), (L1, 0.72), (L0, 0.76)]), 0.63, 0.76, '#8ab8d0', '#3a7aa0', rip=0.3)
    lock_view(cv, 0.72 if ICON else 0.86, 0.64 if ICON else 0.68, 1.0, 0.56)     # art fix r12: was mitre_lock (a grey box)
    for i, x in enumerate(np.arange(0.06, 0.56, 0.12)):
        stake(cv, x, 0.84 + 0.01 * i, 0.10)
    level_tripod(cv, 0.26 if ICON else 0.34, 0.98, 0.50)
    if not ICON:      # gentlemen with rolled maps, a surveyor, a horse and wagon
        for i, x in enumerate((-0.20, -0.10, 0.70)):
            P = figure(cv, x, 0.98 if x < 0 else 0.97, 0.24, d=1 if x < 0.5 else -1, pose='hold' if i == 1 else 'point',
                       coat=('#1e2a4a', '#2a3a2a', '#4a3020')[i], legs='#d8d0b8', skin=SKINS[0], hat='top', hatc='#1a1a1a')
            if i == 1:
                hx, hy = P['a1'][1]
                S(cv, rect(hx - 0.004, hy - 0.06, hx + 0.012, hy + 0.01), '#efe2be', bv=0.003, gl=0.3, sh=0.2)
        mounted(cv, 1.16, 0.97, 0.24, mount='horse', d=-1, coat='#5a4a3a', head='hair', saddlecloth=None)


@wonder('atomic', 'hall', national=True, people='none', horizon=0.40)
def hz_hydraulics_laboratory(cv):
    # tall windows high in the concrete hall
    for x in (0.15, 0.38, 0.62, 0.85) + ((-0.12, 1.12) if not ICON else ()):
        D(cv, rect(x - 0.07, 0.06, x + 0.07, 0.30), '#cfe4f0', depth=-1)
        cv.over('#6a7a88', lines([((x, 0.06), (x, 0.30)), ((x - 0.07, 0.18), (x + 0.07, 0.18))], mw(0.006, 0.0025)) * 0.7)
    model_estuary(cv, -0.04, 1.04, 0.44, 0.98)
    # a measuring gauge on its stand and an engineer in a white coat
    S(cv, rect(0.80, 0.40, 0.82, 0.70), '#6a6e76', bv=0.003, gl=0.4, sh=0.3)
    S(cv, ell(0.81, 0.38, 0.05), '#f4f4f0', bv=0.008, gl=0.5, sh=0.3)
    thin(cv, line([(0.81, 0.38), (0.84, 0.35)], mw(0.008, 0.003)), '#c8302a', sh=0)
    S(cv, ring(0.81, 0.38, 0.05, 0.05, mw(0.010, 0.004)), '#3a3e46', bv=0.003, gl=0.5, sh=0.1)
    figure(cv, 0.18, 0.74, 0.30, d=1, pose='point', coat='#f4f4f0', legs='#3a3a40', skin=SKINS[1], hat='hair')
    if not ICON:      # the wave flume along the wall and more engineers
        fl = rect(-0.24, 0.34, 1.24, 0.42)
        S(cv, fl, '#9aa4ac', bv=0.004, gl=0.4, sh=0.3)
        water(cv, rect(-0.23, 0.37, 1.23, 0.415), 0.37, 0.42, '#9ad4f0', '#3a8ab8', rip=0)
        cv.add('#ffffff', line([(x, 0.37 + 0.008 * math.sin(x * 40)) for x in np.linspace(-0.23, 1.23, 80)], 0.003) * 0.7)
        for x, d, pose in ((-0.10, 1, 'work'), (-0.20, 1, 'stand'), (1.10, -1, 'point'), (1.20, -1, 'stand')):
            figure(cv, x, 0.94 if pose != 'work' else 0.90, 0.30, d=d, pose=pose, coat='#f4f4f0', legs='#3a3a40', skin=SKINS[(int(x * 10) + 2) % 5], hat='hair')

@wonder('atomic', 'country', tod='day', horizon=0.44, ground='#5a9a3e', national=True, people='none')
def hz_river_basin_authority(cv):
    K.hills(cv, 0.46, '#4a8a3e', 0.07)
    # the lake behind the dam, the dam and its power lines
    water(cv, poly([(0.18, 0.40), (0.82, 0.40), (0.76, 0.46), (0.24, 0.46)]), 0.40, 0.46, '#7ab8e0', '#3a7aa8', rip=0.3)
    dam_front(cv, 0.24, 0.76, 0.42, 0.62)
    water(cv, poly([(0.38, 0.62), (0.62, 0.62), (0.70, 0.70), (0.30, 0.70)]), 0.62, 0.70, '#8ac4e0', '#3a7aa8', rip=0.3)
    cv.add('#ffffff', blur(ell(0.5, 0.63, 0.1, 0.012), 0.008) * 0.7)
    pylon(cv, 0.90, 0.68, 0.40, col='#8a929a')
    pylon(cv, 0.10, 0.62, 0.30, col='#8a929a')
    cv.over('#3a3e44', lines([[(0.10, 0.36), (0.50, 0.40), (0.90, 0.33)], [(0.10, 0.39), (0.50, 0.43), (0.90, 0.36)]], mw(0.005, 0.002)) * 0.7)
    # the planners' map of the whole basin
    basin_map(cv, 0.06, 0.70, 0.94, 0.98, ang=0.0)
    if not ICON:
        for x in np.arange(-0.22, -0.02, 0.05):     # a small new town in the valley
            house(cv, x, 0.56, 0.04, 0.04, wall='#f0ece2', roof='gable', roofc='#5a6a8a', windows='none', door=False)
        for x, d, pose in ((-0.10, 1, 'point'), (1.08, -1, 'stand'), (1.18, -1, 'hold')):
            figure(cv, x, 1.0, 0.26, d=d, pose=pose, coat=('#3a4a6a', '#6a6a70', '#8a6a4a')[int(x > 1) + int(x > 1.1)], legs='#2a2a30', skin=SKINS[1], hat='hair')
        pylon(cv, 1.18, 0.60, 0.30, col='#8a929a')
        pylon(cv, -0.18, 0.56, 0.24, col='#8a929a')


if __name__ == '__main__':
    run(__name__, ICONS, 'r12_kb3', procs=4)
