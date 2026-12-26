"""Round 12 "Worldwright" - batch KB, painter r12-art-a: World Wonders of water, Renaissance to Atomic (10 ids, icon +
splash). Helpers come from icons_r12_kb1.

    python icons_r12_kb2.py [ids] [--procs 4]                                 -> art/out/r12_kb2/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r12_kb2.py; Remove-Item Env:PAINT_MODE  -> the splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_wm import figure, smoke, tex                                    # noqa: F401
from icons_r8_world_b import cow                                               # noqa: F401
from icons_r11_pa import pylon, rockfx, dhow                                   # noqa: F401
from icons_r12_kb1 import (L0, L1, ripples, water, earth, dilate_, px_at, persp_ys, persp_grid, persp_band, poplar,
                           round_tree, polder_mill, church_tower, marble_block)          # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def truss(cv, x0, x1, yt, yb, col='#4a4e56', n=None, w=None):
    """A steel truss girder (top and bottom chords, verticals, diagonals)."""
    n = n or max(3, int((x1 - x0) / max(0.04, (yb - yt) * 1.1)))
    w = w or mw(0.012, 0.004)
    xs = np.linspace(x0, x1, n + 1)
    segs = [((x0, yt), (x1, yt)), ((x0, yb), (x1, yb))]
    for i in range(n):
        segs += [((xs[i], yt), (xs[i], yb)), ((xs[i], yb if i % 2 else yt), (xs[i + 1], yt if i % 2 else yb))]
    segs.append(((x1, yt), (x1, yb)))
    thin(cv, lines(segs, w), col, sh=0.2, ol=0.4, ow=mw(0.005, 0.002))


def trestle(cv, x, top, base, w0, w1, col='#4a4e56'):
    """A tapering steel lattice pier."""
    segs = [((x - w0 / 2, base), (x - w1 / 2, top)), ((x + w0 / 2, base), (x + w1 / 2, top))]
    ys = np.linspace(base, top, 7)
    for i in range(6):
        a, b = ys[i], ys[i + 1]
        wa = w0 / 2 + (w1 / 2 - w0 / 2) * i / 6
        wb = w0 / 2 + (w1 / 2 - w0 / 2) * (i + 1) / 6
        segs += [((x - wa, a), (x + wb, b)), ((x + wa, a), (x - wb, b)), ((x - wb, b), (x + wb, b))]
    thin(cv, lines(segs, mw(0.010, 0.0035)), col, sh=0.15, ol=0.35, ow=mw(0.004, 0.002))


def ship_bow(cv, cx, wl, w, h, hull='#2a2a30', boot='#a8281e', upper='#f2efe8', funnel='#d8a030', d=0):
    """A steamer seen bow-on (or stern-on): hull, bridge house, funnel and masts."""
    S(cv, poly([(cx - w / 2, wl - h * 0.35), (cx + w / 2, wl - h * 0.35), (cx + w * 0.30, wl + h * 0.08), (cx - w * 0.30, wl + h * 0.08)]),
      hgrad(lighten(hull, 0.2), darken(hull, 0.2), cx - w / 2, cx + w / 2), bv=0.008, gl=0.4, sh=0.2)
    D(cv, rect(cx - w * 0.36, wl - h * 0.02, cx + w * 0.36, wl + h * 0.04), boot)
    S(cv, rect(cx - w * 0.36, wl - h * 0.62, cx + w * 0.36, wl - h * 0.35), upper, bv=0.006, gl=0.3, sh=0.2)
    D(cv, rect(cx - w * 0.30, wl - h * 0.56, cx + w * 0.30, wl - h * 0.48), '#2a3a4a')
    S(cv, rect(cx - w * 0.10, wl - h * 1.0, cx + w * 0.10, wl - h * 0.62), funnel, bv=0.006, gl=0.4, sh=0.2)
    D(cv, rect(cx - w * 0.10, wl - h * 1.0, cx + w * 0.10, wl - h * 0.9), '#1a1a1a')
    thin(cv, line([(cx, wl - h * 0.62), (cx, wl - h * 1.35)], mw(0.008, 0.003)), '#4a3a2a', sh=0.1)
    K.puff(cv, cx + 0.02, wl - h * 1.1, w * 0.3, 4, drift=(0.05, -0.04))
    cv.add('#ffffff', blur(ell(cx, wl + h * 0.08, w * 0.5, h * 0.05), 0.006) * 0.4)


def lotus_tower(cv, x, base, h, col='#f2f0ea'):
    """The Friendship monument at Aswan: five tall concrete petals joined near the top by a ring."""
    # art fix r12: the pointed narrow leaves read as blades - now an opening lotus bud: five broad petals with ROUNDED
    # tips rising from one stem, the outer ones curving outwards, a ring tying them together under the tips
    w = h * 0.30
    yr = base - h * 0.70

    def petal(k, W, lean, shade, top=1.0):
        n = 28
        Lp, Rp = [], []
        for i in range(n + 1):
            t = i / float(n)
            cxp = x + k * w * lean * t ** 1.6
            if t < 0.62:
                hw = w * (0.07 + (W - 0.07) * (t / 0.62) ** 0.8)
            else:
                hw = w * W * math.sqrt(max(0.0, 1.0 - ((t - 0.62) / 0.38) ** 2))
            y = base - h * top * t
            Lp.append((cxp - hw, y))
            Rp.append((cxp + hw, y))
        m = poly(Lp + Rp[::-1])
        S(cv, m, hgrad(lighten(col, 0.08), darken(col, shade), x + k * w * lean * 0.5 - w * W, x + k * w * lean * 0.5 + w * W),
          bv=0.008, gl=0.4, sh=0.3, ol=0.6)
        cv.over(darken(col, 0.28), line([((Lp[i][0] + Rp[i][0]) / 2, Lp[i][1]) for i in range(2, n - 2)], mw(0.005, 0.002)) * m * 0.45)
    for k, W, ln, sd, tp_ in ((-1, 0.36, 1.45, 0.30, 0.90), (1, 0.36, 1.45, 0.45, 0.90)):
        petal(k, W, ln, sd, tp_)
    S(cv, ring(x, yr, w * 0.62, w * 0.13, mw(0.022, 0.008)), '#e0e0dc', bv=0.004, gl=0.5, sh=0.25)
    for k, W, ln, sd, tp_ in ((-1, 0.34, 0.75, 0.20, 0.97), (1, 0.34, 0.75, 0.35, 0.97), (1, 0.36, 0.0, 0.25, 1.0)):
        petal(k, W, ln, sd, tp_)
    S(cv, ring(x, yr, w * 0.62, w * 0.13, mw(0.022, 0.008)) * band(yr, 9), '#e0e0dc', bv=0.004, gl=0.5, sh=0.25)
    S(cv, rect(x - w * 0.5, base - 0.01, x + w * 0.5, base + 0.012), '#c8c4b8', bv=0.004, sh=0.3)


def shell_roof(cv, x, base, w, h, col='#d8dee4'):
    """A Thames Barrier pier: concrete pier and its tall stainless-steel shell roof, hooded to the right."""
    S(cv, rect(x - w * 0.28, base - h * 0.30, x + w * 0.28, base + h * 0.1), vgrad('#bab6ac', '#7a766c', base - h * 0.3, base), bv=0.006, gl=0.15, sh=0.3)
    yb = base - h * 0.28
    outer = bez((x - w * 0.5, yb), (x - w * 0.46, yb - h * 0.9), (x + w * 0.12, yb - h * 0.72), 14) + \
        bez((x + w * 0.12, yb - h * 0.72), (x + w * 0.48, yb - h * 0.55), (x + w * 0.5, yb), 10)[1:]
    m = poly(outer)
    S(cv, m, hgrad('#ffffff', darken(col, 0.45), x - w * 0.45, x + w * 0.55), bv=w * 0.12, gl=0.8, sh=0.35, ol=0.5)
    segs = []
    for t in (0.33, 0.62, 0.84):
        inner = bez((x - w * 0.5 * t, yb), (x - w * 0.46 * t, yb - h * 0.9 * t), (x + w * 0.12 * t, yb - h * 0.72 * t), 10) + \
            bez((x + w * 0.12 * t, yb - h * 0.72 * t), (x + w * 0.48 * t, yb - h * 0.55 * t), (x + w * 0.5 * t, yb), 8)[1:]
        segs.append(inner)
    cv.over(darken(col, 0.5), lines(segs, mw(0.006, 0.0022)) * m * 0.55)
    cv.add('#ffffff', blur(line(bez((x - w * 0.36, yb - h * 0.05), (x - w * 0.34, yb - h * 0.62), (x - w * 0.05, yb - h * 0.66), 10), mw(0.014, 0.006)), 0.004) * m * 0.6)


def excavator(cv, x, base, s, d=1, col='#c8a030'):
    """A 1930s dragline excavator: crawler tracks, house, lattice boom, bucket on its rope."""
    S(cv, rrect(x - s * 0.32, base - s * 0.12, x + s * 0.32, base, s * 0.05), '#3a3a3a', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(x - s * 0.26, base - s * 0.36, x + s * 0.22, base - s * 0.12), col, bv=0.008, gl=0.3, sh=0.3)
    D(cv, rect(x + d * s * 0.05, base - s * 0.32, x + d * s * 0.17, base - s * 0.22) if d > 0 else rect(x - s * 0.17, base - s * 0.32, x - s * 0.05, base - s * 0.22), '#2a3a4a')
    tip = (x + d * s * 1.05, base - s * 1.0)
    pts = [(x + d * s * 0.15, base - s * 0.24), tip]
    thin(cv, union(line(pts, mw(0.014, 0.006)), line([(x + d * s * 0.15, base - s * 0.34), tip], mw(0.01, 0.004))), '#5a5a60', sh=0.2)
    thin(cv, line([(x - d * s * 0.05, base - s * 0.36), (x - d * s * 0.0, base - s * 0.62), tip], mw(0.006, 0.0022)), '#2a2a2a', sh=0)
    thin(cv, line([tip, (tip[0], base - s * 0.25)], mw(0.006, 0.0022)), '#2a2a2a', sh=0)
    S(cv, poly([(tip[0] - s * 0.08, base - s * 0.25), (tip[0] + s * 0.08, base - s * 0.25), (tip[0] + s * 0.06, base - s * 0.14), (tip[0] - s * 0.07, base - s * 0.15)]), '#4a4a4e', bv=0.004, gl=0.3, sh=0.2)
    K.puff(cv, x - d * s * 0.15, base - s * 0.45, s * 0.12, 3)


# ===================================================================================== Renaissance
@wonder('renaissance', 'country', tod='day', horizon=0.40, ground='#7a9a58', people='none', clouds=0.7)
def hz_bedford_level(cv):
    vx, vy = 0.50, 0.40
    yb = 1.0
    fen = band(0.40, 1.03)
    cv.over(vgrad('#8aa868', '#5a7a3e', 0.40, 1.0), fen)
    # peat-dark ditches and strips out in the fen
    for xb in np.arange(-3.0, 4.0, 0.36):
        cv.over('#5a4a32', persp_band(vx, vy, xb, xb + 0.06, 0.40, 1.03) * 0.35)
    if not ICON or True:      # the cathedral on its low hill far off
        hx = 0.86 if ICON else 1.08
        cv.over('#9aae80', ell(hx, 0.405, 0.12, 0.025) * band(-9, 0.405))
        S(cv, rect(hx - 0.05, 0.35, hx + 0.04, 0.40), '#a8a49a', bv=0.003, gl=0.1, sh=0.1, ol=0.3)
        S(cv, rect(hx - 0.015, 0.31, hx + 0.015, 0.40), '#a8a49a', bv=0.003, gl=0.1, sh=0.1, ol=0.3)
        S(cv, rect(hx + 0.02, 0.33, hx + 0.035, 0.40), '#a8a49a', bv=0.002, gl=0.1, sh=0.1, ol=0.3)
    # the washland between the two rivers, half flooded
    wash = persp_band(vx, vy, 0.30, 0.70, 0.405, 1.03)
    cv.over('#7a9a5a', wash)
    rng = cv.rng
    pools = Z()
    for _ in range(26):
        y = 0.43 + 0.6 * rng.random() ** 1.5
        x = px_at(vx, vy, 0.32 + 0.36 * rng.random(), y)
        pools = union(pools, ell(x, y, 0.02 + 0.06 * (y - 0.4), 0.004 + 0.012 * (y - 0.4)))
    water(cv, pools * wash, 0.4, 1.0, '#e8f0f2', '#8aa4b2', rip=0)
    # the two straight cut rivers with high banks
    for xa, xb_ in ((-0.02, 0.24), (0.76, 1.02)):
        S(cv, persp_band(vx, vy, xa - 0.08, xb_ + 0.08, 0.402, 1.05), vgrad('#6a5a3a', '#4a3a24', 0.4, 1.0), bv=0.008, gl=0.1, sh=0.3, ol=0.45)
        cv.over('#9aba68', persp_band(vx, vy, xa - 0.08, xa - 0.035, 0.402, 1.05))
        cv.over('#9aba68', persp_band(vx, vy, xb_ + 0.035, xb_ + 0.08, 0.402, 1.05))
        rv = persp_band(vx, vy, xa, xb_, 0.403, 1.05)
        water(cv, rv, 0.40, 1.0, '#b8d0e0', '#3a5a78', rip=0.5)
        cv.add('#ffffff', persp_band(vx, vy, xa + 0.04, xa + 0.08, 0.403, 1.05) * 0.25)
    # a fen lighter under sail on the left river
    bx = px_at(vx, vy, 0.11, 0.62)
    S(cv, poly([(bx - 0.05, 0.615), (bx + 0.05, 0.615), (bx + 0.035, 0.635), (bx - 0.04, 0.635)]), '#4a3020', bv=0.004, gl=0.2, sh=0.2)
    thin(cv, line([(bx, 0.615), (bx, 0.49)], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    S(cv, poly([(bx - 0.035, 0.50), (bx + 0.035, 0.505), (bx + 0.04, 0.60), (bx - 0.035, 0.60)]), '#a8603a', bv=0.004, gl=0.2, sh=0.2)
    grass(cv, 0.90, 1.02, '#5a6a2a', n=40, h=0.08, x0=L0, x1=0.0)
    grass(cv, 0.90, 1.02, '#5a6a2a', n=40, h=0.08, x0=1.0, x1=L1)
    if not ICON:     # labourers with spades and barrows on the near bank
        for i, (x, pose) in enumerate(((-0.20, 'work'), (-0.12, 'carry'), (1.10, 'work'), (1.20, 'push'))):
            P = figure(cv, x, 0.98, 0.16, d=1 if x < 0.5 else -1, pose='work' if pose != 'carry' else 'carry', coat=('#6a5a3a', '#8a3a2a', '#4a5a6a', '#5a4a3a')[i], legs='#4a3a2a', skin=SKINS[1], hat='cap', hatc='#3a3028')
            hx, hy = P['a1'][1]
            if pose == 'work':
                thin(cv, line([(hx, hy), (hx + (0.03 if x < 0.5 else -0.03), 0.975)], mw(0.008, 0.003)), '#6a4a2a', sh=0.1)
                S(cv, rect(hx + (0.022 if x < 0.5 else -0.042), 0.96, hx + (0.042 if x < 0.5 else -0.022), 0.985), '#8a8a8a', bv=0.002, sh=0.1)
        S(cv, poly([(-0.07, 0.93), (0.0, 0.93), (-0.01, 0.96), (-0.06, 0.96)]), '#7a5030', bv=0.004, gl=0.2, sh=0.25)
        K.wheel(cv, -0.065, 0.965, 0.014) if hasattr(K, 'wheel') else wheel(cv, -0.065, 0.965, 0.014)


@wonder('renaissance', 'country', tod='day', horizon=0.16, ground='#86a65c', people='none')
def hz_upper_rhine_correction(cv):
    # hills along the far side; the wide plain seen from high above
    K.hills(cv, 0.17, '#6a8a6a', 0.03)
    pl = band(0.17, 1.03)
    cv.over(vgrad('#9ab872', '#6a9a48', 0.17, 1.0), pl)
    tex(cv, pl, 0.15, 16)
    # the old wild river: gravel bars, islands and winding arms over a broad bed
    rng = cv.rng
    spread = lambda y: 0.10 + 1.15 * (y - 0.17)          # the braided bed widens toward us
    ys = np.linspace(0.17, 1.05, 40)
    bed = poly([(0.5 - spread(y) * 0.9 + 0.04 * math.sin(y * 9), y) for y in ys] + [(0.5 + spread(y) * 0.9 + 0.04 * math.sin(y * 7 + 1), y) for y in ys[::-1]])
    cv.over('#d2c8a8', bed)
    tex(cv, bed, 0.2, 26)
    isl = Z()
    for _ in range(16):
        y = 0.22 + 0.8 * rng.random()
        x = 0.5 + (rng.random() - 0.5) * 1.6 * spread(y)
        isl = union(isl, ell(x, y, 0.015 + 0.08 * (y - 0.15), 0.006 + 0.03 * (y - 0.15)))
    cv.over('#5a8a3e', isl * bed)
    for k in range(7):
        off, A, f, ph = (k - 3) * 0.26, 0.35 + 0.2 * rng.random(), 9 + 5 * rng.random(), 6.28 * rng.random()
        pts = [(0.5 + spread(y) * (off + A * math.sin(f * y + ph)) * 0.8, y) for y in ys]
        water(cv, taper(pts, 0.006, 0.035 + 0.02 * (k % 2)), 0.17, 1.0, '#b8dcec', '#4a88b0', rip=0.15)
    # an old loop left behind as an oxbow
    water(cv, ring(0.16, 0.78, 0.12, 0.05, mw(0.03, 0.014)) * band(-9, 0.80), 0.7, 0.85, '#a8d0e4', '#4a88b0', rip=0)
    # the new straight channel between stone-faced embankments
    vx, vy = 0.50, 0.12
    S(cv, persp_band(vx, vy, 0.30, 0.70, 0.17, 1.05), '#b8b2a6', bv=0.006, gl=0.2, sh=0.35, ol=0.45)
    cv.over('#7a766c', lines([((px_at(vx, vy, xb, 0.17), 0.17), (px_at(vx, vy, xb, 1.05), 1.05)) for xb in (0.335, 0.665)], mw(0.006, 0.0025)) * 0.6)
    ch = persp_band(vx, vy, 0.36, 0.64, 0.172, 1.05)
    water(cv, ch, 0.17, 1.0, '#7ab8dc', '#1e5a90', rip=0.45)
    if not ICON:
        # vineyards on the hills to the right, surveyors with ranging poles on the left
        vy_ = poly([(1.02, 0.17), (L1, 0.14), (L1, 0.55), (1.10, 0.40)])
        cv.over('#7a9a4a', vy_)
        cv.over('#4a6a2a', lines([((x, 0.14), (x + 0.08, 0.6)) for x in np.arange(1.0, L1, 0.02)], mw(0.005, 0.002)) * vy_ * 0.6)
        for i, x in enumerate((-0.20, -0.08, 0.04)):
            P = figure(cv, x, 0.96 - 0.04 * i, 0.15, d=1, pose='hold', coat=('#2a3a5a', '#5a2a2a', '#3a4a3a')[i], legs='#e8e0d0', skin=SKINS[1], hat='tricorn')
            hx, hy = P['a1'][1]
            pole = line([(hx, 0.96 - 0.04 * i), (hx, hy - 0.12)], mw(0.008, 0.003))
            S(cv, pole, '#f0ece4', bv=0.002, sh=0.1)
            cv.over('#c8302a', pole * union(*[band(hy - 0.12 + k * 0.04, hy - 0.10 + k * 0.04) for k in range(0, 6, 2)]))


# ===================================================================================== Industrial
@wonder('industrial', 'industrial', tod='smog', horizon=0.52, people='none')
def hz_manchester_ship_canal(cv):
    if not ICON or True:   # mill chimneys beyond
        for x, h in ((0.12, 0.22), (0.62, 0.28), (0.94, 0.20)) + (((-0.15, 0.24), (1.15, 0.26)) if not ICON else ()):
            chimney(cv, x, 0.52, h, 0.028, BRICK, smoke=True)
    for x, w, h in ((0.24, 0.20, 0.10), (0.80, 0.24, 0.12)) + (((-0.08, 0.22, 0.12), (1.10, 0.20, 0.10)) if not ICON else ()):
        house(cv, x, 0.56, w, h, wall='#8a4030', roof='flat', windows='rows', courses='brick', door=False)
    cv.over('#7a6a5a', band(0.55, 0.60))
    cm = band(0.595, 1.03)
    water(cv, cm, 0.595, 1.0, '#8a9a96', '#3a4a4a', rip=0.35)
    # the island, its central pier and the brick control tower
    S(cv, ell(0.52, 0.72, 0.16, 0.035), '#8a8070', bv=0.006, gl=0.1, sh=0.3)
    S(cv, rect(0.46, 0.60, 0.58, 0.72), vgrad('#a8a090', '#6a6458', 0.6, 0.72), bv=0.008, gl=0.2, sh=0.3)
    house(cv, 0.66, 0.70, 0.06, 0.16, wall='#9a4a32', roof='hip', roofc='#4a4a50', windows='rows', courses='brick', door=False)
    # the iron trough, swung open along the canal, still full of water
    ang = -9
    tr = rot(rect(0.02, 0.48, 0.98, 0.60), ang, 0.5, 0.56)
    S(cv, tr, vgrad('#9aa0a6', '#4a5056', 0.46, 0.62), bv=0.008, gl=0.4, sh=0.4)
    cv.over('#2e3236', rot(lines([((x, 0.49), (x, 0.59)) for x in np.arange(0.04, 0.98, 0.035)], mw(0.005, 0.002)), ang, 0.5, 0.56) * tr * 0.6)
    cv.over('#d0d4d8', rot(lines([((0.02, 0.495), (0.98, 0.495)), ((0.02, 0.585), (0.98, 0.585))], mw(0.006, 0.0025)), ang, 0.5, 0.56) * 0.6)
    tw = rot(rect(0.02, 0.455, 0.98, 0.482), ang, 0.5, 0.56)
    water(cv, tw, 0.40, 0.55, '#7a9aa0', '#4a6a72', rip=0.4)
    S(cv, rot(rect(0.0, 0.445, 1.0, 0.458), ang, 0.5, 0.56), '#6a7076', bv=0.003, gl=0.4, sh=0.1)
    # an ocean steamer passing in the cut
    ship(cv, 0.40, 0.88, 0.62, kind='steamer', d=1, hull='#26262c', trim='#a8281e', funnel='#e08a2a')
    if not ICON:
        ship(cv, 1.12, 0.80, 0.24, kind='tug', d=-1, hull='#2a2a30')


@wonder('industrial', 'country', tod='day', horizon=0.60, ground='#6a9a48', people='none')
def hz_kiel_canal(cv):
    vx, vy = 0.50, 0.60
    # green banks and the straight cut receding to the horizon
    S(cv, persp_band(vx, vy, -0.10, 1.10, 0.60, 1.05), vgrad('#7ab050', '#4a8a32', 0.6, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cm = persp_band(vx, vy, 0.16, 0.84, 0.602, 1.05)
    water(cv, cm, 0.60, 1.0, '#7aa8c8', '#2a5a80', rip=0.4)
    cv.over('#c8c0a0', lines([((px_at(vx, vy, xb, 0.60), 0.60), (px_at(vx, vy, xb, 1.05), 1.05)) for xb in (0.16, 0.84)], mw(0.008, 0.003)) * 0.7)
    if not ICON:     # lock gates far off, sailing ships waiting at the entrance
        S(cv, rect(0.47, 0.585, 0.53, 0.605), '#6a5a4a', bv=0.002, sh=0.1, ol=0.3)
        for x in (-0.16, 1.12):
            ship(cv, x, 0.66, 0.16, kind='sail', d=1 if x < 0 else -1, hull='#3a2a22')
    # the high bridge: approach trestles and the deep main span
    deck = 0.24
    piers = (0.06, 0.94) if ICON else (-0.22, -0.02, 0.06, 0.94, 1.02, 1.22)
    for x in piers:
        bse = 0.70 if x in (0.06, 0.94) else 0.66
        trestle(cv, x, deck + 0.02, bse, 0.13 if x in (0.06, 0.94) else 0.09, 0.05)
    truss(cv, L0, 0.06, deck - 0.035, deck + 0.02, n=4 if ICON else 10)
    truss(cv, 0.94, L1, deck - 0.035, deck + 0.02, n=4 if ICON else 10)
    S(cv, rect(L0, deck + 0.012, L1, deck + 0.026), '#3a3e44', bv=0.003, gl=0.3, sh=0.3)
    # main span: deeper truss with curved top chord
    top = [(x, deck - 0.03 - 0.07 * math.sin(math.pi * (x - 0.06) / 0.88)) for x in np.linspace(0.06, 0.94, 23)]
    segs = [top, [(0.06, deck + 0.02), (0.94, deck + 0.02)]]
    for i in range(len(top) - 1):
        segs.append([top[i], (top[i][0], deck + 0.02)])
        segs.append([(top[i][0], deck + 0.02) if i % 2 else top[i], top[i + 1] if i % 2 else (top[i + 1][0], deck + 0.02)])
    thin(cv, lines(segs, mw(0.012, 0.004)), '#3e434a', sh=0.25, ol=0.4, ow=mw(0.005, 0.002))
    # a train on the bridge, the transporter gondola hanging low over the water
    S(cv, rect(0.30, deck - 0.02, 0.66, deck + 0.012), '#5a2a22', bv=0.003, gl=0.2, sh=0.2)
    D(cv, union(*[rect(x, deck - 0.012, x + 0.02, deck - 0.002) for x in np.arange(0.31, 0.65, 0.03)]), '#e8d8a8')
    gx = 0.70
    thin(cv, lines([((gx - 0.03, deck + 0.026), (gx - 0.03, 0.64)), ((gx + 0.03, deck + 0.026), (gx + 0.03, 0.64))], mw(0.005, 0.002)), '#2a2a2e', sh=0, ol=0.2)
    S(cv, rect(gx - 0.06, 0.64, gx + 0.06, 0.665), '#4a5058', bv=0.004, gl=0.3, sh=0.3)
    # the steamer coming down the canal
    ship_bow(cv, 0.47, 0.86, 0.20, 0.20)


@wonder('industrial', 'desert', tod='noon', horizon=0.38, ground='#a8784a', people='none')
def hz_gezira_scheme(cv):
    vx, vy = 0.62, 0.38
    pl = band(0.38, 1.03)
    cv.over(vgrad('#a87a50', '#7a5232', 0.38, 1.0), pl)
    if not ICON:      # the long dam across the river far away
        water(cv, band(0.375, 0.39), 0.37, 0.39, '#7ab0d0', '#4a80a8', rip=0)
        S(cv, rect(-0.22, 0.365, 0.30, 0.38), '#c8c4b8', bv=0.002, sh=0.1, ol=0.3)
        cv.over('#6a6a6a', lines([((x, 0.368), (x, 0.38)) for x in np.arange(-0.21, 0.3, 0.02)], 0.002) * 0.6)
    # endless rows of cotton
    xbs = list(np.arange(-1.6, 3.2, 0.11))
    for i, xb in enumerate(xbs):
        row = persp_band(vx, vy, xb, xb + 0.065, 0.385, 1.05)
        cv.over('#3e7a2e', row)
        cv.over('#5aa03e', row * band(0.385, 1.05) * 0.4)
    rng = cv.rng
    bolls = Z()
    for _ in range(int(300 if ICON else 900)):
        y = 0.39 + 0.66 * rng.random() ** 1.3
        xb = xbs[int(rng.integers(len(xbs)))] + 0.032
        x = px_at(vx, vy, xb, y) + (rng.random() - 0.5) * 0.02 * (y - 0.38) * 3
        r = 0.003 + 0.012 * (y - 0.38)
        bolls = union(bolls, ell(x, y - r, r))
    S(cv, bolls, '#fbfaf4', bv=0.002, gl=0.4, sh=0.15, ol=0.25)
    # art fix r12 (the free-standing grey gate box read as "grey boxes"): the canal now runs up the middle between the
    # cotton, and a concrete REGULATOR spans it - piers, three steel gates lifted on spindles with hand wheels, water
    # spilling white under the gates, small field outlets feeding the rows
    S(cv, persp_band(vx, vy, 0.10, 0.96, 0.385, 1.05), '#b0885a', bv=0.006, gl=0.1, sh=0.2, ol=0.3)
    cm = persp_band(vx, vy, 0.20, 0.86, 0.39, 1.05)
    water(cv, cm, 0.39, 1.0, '#9ac4d0', '#3a6a7a', rip=0.35)
    for y in (0.50, 0.58, 0.90):                                                   # field outlets into the rows
        for xb, sg in ((0.20, -1), (0.86, 1)):
            x = px_at(vx, vy, xb, y)
            cv.over('#7ab0c8', line([(x, y), (x + sg * 0.06 * (y - 0.3), y + 0.004)], mw(0.010, 0.004)) * 0.9)
    gy = 0.72
    xa, xb_ = px_at(vx, vy, 0.12, gy), px_at(vx, vy, 0.94, gy)
    S(cv, rect(xa, gy - 0.115, xb_, gy - 0.085), vgrad('#eeeae0', '#b8b4a8', gy - 0.115, gy - 0.085), bv=0.006, gl=0.35, sh=0.35)   # the deck
    xs = np.linspace(xa + 0.02, xb_ - 0.02, 4)
    for x in xs:                                                                    # piers
        S(cv, rect(x - 0.022, gy - 0.10, x + 0.022, gy + 0.02), vgrad('#e4e0d8', '#9a968a', gy - 0.1, gy + 0.02), bv=0.006, gl=0.25, sh=0.35)
    for i in range(3):                                                              # gates, spindles, wheels
        x0, x1 = xs[i] + 0.022, xs[i + 1] - 0.022
        cx_ = (x0 + x1) / 2
        S(cv, rect(x0, gy - 0.085, x1, gy - 0.01), vgrad('#6a7a8a', '#2a3440', gy - 0.085, gy - 0.01), bv=0.005, gl=0.5, sh=0.3)
        cv.over('#1a2028', lines([((x0, y), (x1, y)) for y in (gy - 0.06, gy - 0.035)], mw(0.005, 0.002)) * 0.6)
        thin(cv, line([(cx_, gy - 0.115), (cx_, gy - 0.17)], mw(0.010, 0.004)), '#3a3e46', sh=0.2)
        S(cv, ring(cx_, gy - 0.175, 0.03, 0.012, mw(0.010, 0.004)), '#2a2e34', bv=0.003, gl=0.5, sh=0.3)
        cv.add('#ffffff', blur(rect(x0 + 0.005, gy - 0.008, x1 - 0.005, gy + 0.03), 0.008) * 0.75)
    if not ICON:     # tenant farmers in white picking cotton
        for i, x in enumerate((0.92, 1.04, 1.16, -0.12, 0.04)):
            y = 0.72 + 0.06 * (i % 2)
            P = figure(cv, x, y, 0.15, d=-1 if i % 2 else 1, pose='work', coat='#f4f2ea', robe='#f4f2ea', skin=SKINS[4], hat='turban', hatc='#ffffff')
            S(cv, ell(x - 0.03, y - 0.03, 0.03, 0.025), '#e8e0c8', bv=0.006, gl=0.2, sh=0.25)


# ===================================================================================== Atomic
@wonder('atomic', 'desert', tod='day', horizon=0.42, ground='#d8b070', people='none')
def hz_aswan_high_dam(cv):
    # desert hills, the great lake behind the dam
    K.hills(cv, 0.43, '#c89a60', 0.04)
    lake = band(0.44, 0.56)
    water(cv, lake, 0.44, 0.56, '#3a8ac8', '#1a4a8a', rip=0.4)
    # the broad embankment: a low, enormous wedge with a road on its crest
    S(cv, rect(L0, 0.545, L1, 0.565), '#d8d4c8', bv=0.003, gl=0.3, sh=0.2)
    em = poly([(L0, 0.565), (L1, 0.565), (L1, 0.80), (L0, 0.80)])
    S(cv, em, vgrad('#b8a890', '#7a6a58', 0.565, 0.8), bv=0.01, gl=0.1, sh=0.3)
    rockfx(cv, em, '#9a8a74', 0.35, 30)
    cv.over('#d8ccb0', lines([((L0, y), (L1, y)) for y in (0.62, 0.69)], mw(0.008, 0.003)) * 0.6)
    # intake towers and the power station at the downstream foot
    for x in (0.34, 0.40, 0.46):
        S(cv, rect(x - 0.012, 0.51, x + 0.012, 0.55), '#e8e4dc', bv=0.003, gl=0.2, sh=0.2)
    S(cv, rect(0.24, 0.74, 0.58, 0.82), vgrad('#e4e0d8', '#a8a49a', 0.74, 0.82), bv=0.006, gl=0.2, sh=0.35)
    D(cv, union(*[rect(x, 0.76, x + 0.02, 0.80) for x in np.arange(0.26, 0.56, 0.035)]), '#3a4a5a', depth=-1)
    # the river below
    rv = poly([(0.10, 0.82), (0.66, 0.82), (0.86, 1.03), (-0.05, 1.03)])
    water(cv, rv, 0.82, 1.0, '#4a9ad0', '#1a5a90', rip=0.4)
    cv.over('#cfa86a', poly([(L0, 0.80), (0.10, 0.82), (-0.05, 1.03), (L0, 1.03)]))
    cv.over('#cfa86a', poly([(0.66, 0.82), (L1, 0.80), (L1, 1.03), (0.86, 1.03)]))
    # the lotus monument on the bank
    lotus_tower(cv, 0.76, 0.92, 0.66)
    if not ICON:
        dhow(cv, 0.20, 0.94, 0.16, d=1)
        dhow(cv, -0.12, 0.90, 0.12, d=1)
        for x in (1.06, 1.12, 1.18):
            figure(cv, x, 0.98, 0.13, d=-1, pose='stand' if x < 1.1 else 'point', coat=('#e8e4dc', '#3a5a8a', '#e8e4dc')[int((x - 1.06) / 0.06 + 0.1)], legs='#3a3430', skin=SKINS[3], hat='hair')


@wonder('atomic', 'country', tod='day', horizon=0.34, ground='#c8b080', people='none')
def hz_grand_coulee_dam(cv):
    tan = '#c8a878'
    for sgn in (-1, 1):       # basalt canyon walls in horizontal strata
        if sgn < 0:
            m = poly([(L0, 0.30), (0.04, 0.32), (0.10, 0.40), (0.12, 0.80), (L0, 0.86)])
        else:
            m = poly([(L1, 0.30), (0.96, 0.32), (0.90, 0.40), (0.88, 0.80), (L1, 0.86)])
        S(cv, m, vgrad(lighten(tan, 0.1), '#7a6248', 0.3, 0.86), bv=0.01, gl=0.1, sh=0.25, ol=0.4)
        cv.over('#6a5440', lines([((L0, y), (L1, y)) for y in np.arange(0.36, 0.86, 0.05)], mw(0.006, 0.0025)) * m * 0.5)
    # the long straight concrete face
    dm = poly([(0.10, 0.36), (0.90, 0.36), (0.88, 0.72), (0.12, 0.72)])
    S(cv, dm, vgrad('#dcdad2', '#a4a298', 0.36, 0.72), bv=0.008, gl=0.2, sh=0.35)
    cv.over('#8a887e', lines([((x, 0.37), (x, 0.72)) for x in np.arange(0.14, 0.88, 0.04)], mw(0.004, 0.0015)) * dm * 0.4)
    S(cv, rect(0.09, 0.345, 0.91, 0.37), '#e8e6de', bv=0.003, gl=0.3, sh=0.2)
    # the central spillway: white water pouring down the face
    sp = poly([(0.30, 0.37), (0.70, 0.37), (0.70, 0.72), (0.30, 0.72)])
    cv.over(vgrad('#cfe4ee', '#ffffff', 0.37, 0.72), sp)
    rng = cv.rng
    streaks = [((x, 0.37 + 0.05 * rng.random()), (x + (rng.random() - 0.5) * 0.01, 0.72)) for x in np.linspace(0.31, 0.69, 26 if ICON else 70)]
    cv.over('#8ab0c8', lines(streaks, mw(0.006, 0.0022)) * sp * 0.5)
    for x in np.arange(0.30, 0.71, 0.05):
        S(cv, rect(x - 0.008, 0.33, x + 0.008, 0.37), '#dcdad2', bv=0.002, gl=0.2, sh=0.15)
    # powerhouses at both ends
    for x0, x1 in ((0.12, 0.28), (0.72, 0.88)):
        S(cv, rect(x0, 0.60, x1, 0.74), vgrad('#e2e0d8', '#a8a69c', 0.6, 0.74), bv=0.006, gl=0.2, sh=0.35)
        D(cv, union(*[rect(x, 0.62, x + 0.012, 0.70) for x in np.arange(x0 + 0.01, x1 - 0.01, 0.022)]), '#3a4656', depth=-1)
    # foam and the river below
    rv = band(0.72, 1.03)
    water(cv, rv, 0.72, 1.0, '#5a9ab8', '#1e5a7a', rip=0.4)
    cv.add('#ffffff', blur(ell(0.50, 0.74, 0.26, 0.05), 0.02) * 0.9)
    cv.add('#ffffff', blur(ell(0.50, 0.80, 0.34, 0.05), 0.03) * 0.5)
    if not ICON:      # the pumping plant and its pipes climbing the cliff to the canal above
        for k in range(3):
            x = -0.20 + 0.035 * k
            S(cv, line([(x, 0.78), (x - 0.03, 0.30)], mw(0.02, 0.010)), '#8a8e94', bv=0.004, gl=0.5, sh=0.25)
        S(cv, rect(-0.24, 0.76, -0.08, 0.84), '#d8d6ce', bv=0.004, gl=0.2, sh=0.3)
        water(cv, rect(L0, 0.27, 0.0, 0.295), 0.27, 0.3, '#7ab0d0', '#3a7aa8', rip=0)


@wonder('atomic', 'desert', tod='day', horizon=0.40, ground='#e8c478', people='none')
def hz_all_american_canal(cv):
    vx, vy = 0.50, 0.40
    # the green valley at the end of the canal
    cv.over('#5a9a3a', poly([(0.30, 0.40), (0.78, 0.40), (0.86, 0.425), (0.22, 0.425)]))
    if not ICON:      # the diversion dam on the river behind
        S(cv, rect(-0.24, 0.37, 0.10, 0.40), '#d8d4c8', bv=0.002, sh=0.1, ol=0.3)
        water(cv, rect(-0.24, 0.355, 0.10, 0.37), 0.35, 0.37, '#7ab0d0', '#4a88b0', rip=0)
    # dunes both sides
    rng = cv.rng
    for k in range(7):
        y = 0.44 + 0.085 * k
        amp = 0.02 + 0.02 * k
        pts = [(x, y - amp * (0.5 + 0.5 * math.sin(x * (9 - k * 0.6) + k * 1.7))) for x in np.linspace(L0, L1, 40)]
        m = poly(pts + [(L1, 1.05), (L0, 1.05)])
        cv.over(vgrad(lighten('#e8c070', 0.12 - 0.02 * k), darken('#d8a858', 0.04 * k), y - amp, y + 0.1), m)
        cv.over('#fff0c8', line(pts, mw(0.006, 0.0025)) * 0.5)
    # the concrete-lined canal running dead straight to the horizon
    S(cv, persp_band(vx, vy, 0.04, 0.96, 0.402, 1.05), vgrad('#e4e0d6', '#a8a498', 0.4, 1.0), bv=0.006, gl=0.2, sh=0.3, ol=0.45)
    cv.over('#8a867c', lines([((px_at(vx, vy, xb, 0.40), 0.40), (px_at(vx, vy, xb, 1.05), 1.05)) for xb in (0.10, 0.90)], mw(0.005, 0.002)) * 0.6)
    cv.over('#8a867c', lines([((px_at(vx, vy, 0.04, y), y), (px_at(vx, vy, 0.18, y), y)) for y in persp_ys(vy, 9, 1.05)] +
                             [((px_at(vx, vy, 0.82, y), y), (px_at(vx, vy, 0.96, y), y)) for y in persp_ys(vy, 9, 1.05)], mw(0.004, 0.0015)) * 0.45)
    cm = persp_band(vx, vy, 0.18, 0.82, 0.404, 1.05)
    water(cv, cm, 0.40, 1.0, '#6ac0e8', '#1a5a9a', rip=0.45)
    if not ICON:
        excavator(cv, -0.10, 0.80, 0.22, d=1)
        excavator(cv, 1.10, 0.70, 0.16, d=-1, col='#d0a838')


@wonder('atomic', 'sea', tod='storm', horizon=0.58, water='#5a6a6a', people='none', clouds=0.8)
def hz_thames_barrier(cv):
    # the city skyline under heavy clouds
    for x, w, h in ((0.04, 0.06, 0.10), (0.12, 0.05, 0.14), (0.86, 0.06, 0.12), (0.94, 0.05, 0.08)) + \
            (((-0.20, 0.06, 0.14), (-0.12, 0.05, 0.20), (-0.05, 0.05, 0.10), (1.08, 0.05, 0.22), (1.16, 0.05, 0.16)) if not ICON else ()):
        S(cv, rect(x - w / 2, 0.58 - h, x + w / 2, 0.585), '#6a7078', bv=0.003, gl=0.1, sh=0.1, ol=0.3)
    cv.over('#4a5048', band(0.575, 0.60))
    water(cv, band(0.60, 1.03), 0.60, 1.0, '#7a8a88', '#3a4a4c', rip=0.45)
    # the rising sector gates between the piers, turned up to hold the tide
    xs = [0.12, 0.50, 0.88] if ICON else [-0.18, 0.12, 0.40, 0.68, 0.96, 1.20]
    ys = [0.82, 0.80, 0.82] if ICON else [0.78, 0.80, 0.81, 0.81, 0.80, 0.78]
    for i in range(len(xs) - 1):
        xa, xb = xs[i] + 0.06, xs[i + 1] - 0.06
        yg = (ys[i] + ys[i + 1]) / 2
        gm = ell((xa + xb) / 2, yg + 0.04, (xb - xa) / 2, 0.10) * band(-9, yg + 0.02)
        S(cv, gm, vgrad('#8a96a0', '#4a5660', yg - 0.06, yg + 0.02), bv=0.008, gl=0.4, sh=0.3)
        cv.over('#3a444c', lines([((x, yg - 0.07), (x, yg + 0.02)) for x in np.arange(xa + 0.02, xb, 0.03)], mw(0.004, 0.0015)) * gm * 0.4)
    cv.add('#ffffff', lines([((x, 0.835 + 0.01 * (k % 2)), (x + 0.05, 0.835 + 0.01 * (k % 2))) for k, x in enumerate(np.arange(L0, L1, 0.07))], mw(0.008, 0.003)) * 0.5)
    for i, (x, y) in enumerate(zip(xs, ys)):
        big = 1.0 if (ICON and i == 1) else 0.86
        shell_roof(cv, x, y, 0.20 * big if ICON else 0.17, 0.62 * big if ICON else 0.46)


@wonder('atomic', 'country', tod='day', horizon=0.36, ground='#6aaa48', people='none')
def hz_flevoland_polders(cv):
    # the lake on the far side, held by the dike; the new land lies lower
    water(cv, band(0.36, 0.44), 0.36, 0.44, '#9ac8e4', '#4a88b8', rip=0.4)
    S(cv, band(0.435, 0.49), vgrad('#8ac058', '#5a9a3a', 0.435, 0.49), bv=0.01, gl=0.1, sh=0.35)
    vx, vy = 0.50, 0.40
    ys = [0.49] + [y for y in persp_ys(vy, 5, 1.10, 0.45) if y > 0.49]
    persp_grid(cv, vx, vy, [-4.0, -1.2, -0.2, 0.42, 0.58, 1.2, 2.2, 5.0], ys,
               lambda i, j: None if i == 3 else ('#8ac04e', '#c8b460', '#6aa840', '#9ac858', '#b0a050', '#7ab848', '#a8c060')[(i + 2 * j) % 7])
    # the straight road to the pumping station, young poplars along it
    S(cv, persp_band(vx, vy, 0.42, 0.58, 0.49, 1.05), '#5a5a5e', bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    cv.over('#e8e4d8', persp_band(vx, vy, 0.495, 0.505, 0.49, 1.05) * 0.8)
    cv.over('#4a88b8', lines([((px_at(vx, vy, xb, 0.49), 0.49), (px_at(vx, vy, xb, 1.05), 1.05)) for xb in (0.36, 0.64)], mw(0.008, 0.003)) * 0.8)
    for y in [y for y in persp_ys(vy, 10, 1.15, 0.6) if 0.50 < y < 1.0]:
        for xb in (0.32, 0.68):
            poplar(cv, px_at(vx, vy, xb, y), y, 0.04 + 0.4 * (y - 0.45), '#4a8a32')
    # the brick pumping station on the dike
    px_, pb = 0.50, 0.47
    S(cv, rect(px_ - 0.17, pb - 0.16, px_ + 0.17, pb + 0.01), vgrad('#b0583c', '#7a3a26', pb - 0.16, pb), bv=0.008, gl=0.15, sh=0.4)
    cv.over('#5a2a1a', lines([((px_ - 0.17, y), (px_ + 0.17, y)) for y in np.arange(pb - 0.15, pb, 0.015)], mw(0.004, 0.0015)) * rect(px_ - 0.17, pb - 0.16, px_ + 0.17, pb) * 0.35)
    D(cv, union(*[rect(x - 0.015, pb - 0.13, x + 0.015, pb - 0.03) for x in (px_ - 0.11, px_ - 0.055, px_, px_ + 0.055, px_ + 0.11)]), '#2a3440', depth=-1)
    S(cv, rect(px_ - 0.185, pb - 0.18, px_ + 0.185, pb - 0.155), '#e8e4dc', bv=0.004, gl=0.3, sh=0.2)
    S(cv, rect(px_ + 0.11, pb - 0.28, px_ + 0.16, pb - 0.17), vgrad('#b0583c', '#7a3a26', pb - 0.28, pb - 0.17), bv=0.004, gl=0.15, sh=0.3)
    cv.add('#ffffff', blur(rect(px_ - 0.10, 0.415, px_ + 0.10, 0.44), 0.008) * 0.6)
    if not ICON:     # the new town far off, young woods on the right
        for x in np.arange(-0.24, 0.0, 0.04):
            S(cv, rect(x, 0.47, x + 0.03, 0.50), '#e8e2d4', bv=0.002, gl=0.1, sh=0.1, ol=0.3)
            S(cv, poly([(x - 0.003, 0.47), (x + 0.015, 0.455), (x + 0.033, 0.47)]), '#a83a2a', bv=0.002, sh=0.1, ol=0.3)
        for x in np.arange(1.02, 1.26, 0.035):
            round_tree(cv, x, 0.53 + 0.02 * math.sin(x * 40), 0.07, '#3a7a2e')


if __name__ == '__main__':
    run(__name__, ICONS, 'r12_kb2', procs=4)
