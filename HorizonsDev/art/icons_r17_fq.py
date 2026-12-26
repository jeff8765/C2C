"""Round 17 "Mosaic" - batch FQ (Ancient I, columns 21-27): 22 button icons + 8 wonder splashes (5 World Wonders, 3
National Wonders by decision 16) of content/r17/staging/FQ/_work/art_FQ.tsv (icon 64 + splash 720 x 480 from ONE scene
each). Painter r17-art6, 2026-12-19.

    python icons_r17_fq.py [ids] --procs 2                                                         -> out/r17_fq/icon
    $env:PAINT_MODE='splash'; python icons_r17_fq.py [ids] --procs 2; Remove-Item Env:PAINT_MODE   -> out/r17_fq/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3, horse                              # noqa: F401
from icons_r8_world_b import blob, curve, tufts                                  # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke, palm_tree, basket, sack, table   # noqa: F401
from icons_r11_pa import rarch, SIT                                              # noqa: F401
from icons_r12_ke import water, rocks, courses, reeds                            # noqa: F401
from icons_r11_rh import cattle                                                  # noqa: F401
from icons_r11_sample import sheep                                               # noqa: F401
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'ancient'
LINEN = '#f4efe2'
CLAY = '#c8a070'
BRONZE = '#b07a3a'
MUDB = '#c49a68'

CARRY_HEAD = dict(POSES['stand'], a1=[(0.08, 0.84), (0.04, 0.98)], a2=[(-0.08, 0.84), (-0.04, 0.98)])   # both hands up to a load on the head
HAUL = dict(h=(-0.10, 0.86), n=(-0.07, 0.75), p=(0.02, 0.44), l1=[(0.12, 0.24), (0.22, 0.0)], l2=[(-0.02, 0.22), (-0.08, 0.0)],
            a1=[(0.04, 0.66), (0.14, 0.72)], a2=[(0.00, 0.64), (0.10, 0.68)])   # leaning back, hauling a rope


# ===================================================================================== helpers
def R(pts, ang, cx, cy):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca + (y - cy) * sa, cy - (x - cx) * sa + (y - cy) * ca) for (x, y) in pts]


def tree_spread(cv, x, base, h, w, col='#4a7a34', trunk='#5a4030', feathery=True, branches=False):
    """spread_tree of icons_r11_wm with a seed valid left of the square; returns (crown mask, branch tips)."""
    tips = [(x - w * 0.3, base - h * 0.62), (x + w * 0.32, base - h * 0.64)]
    S(cv, union(taper([(x, base), (x, base - h * 0.35), (x, base - h * 0.55)], h * 0.12, h * 0.07),
                taper([(x, base - h * 0.4), tips[0]], h * 0.06, h * 0.03),
                taper([(x, base - h * 0.42), tips[1]], h * 0.06, h * 0.03)), trunk, bv=0.01, sh=0.3)
    rng = np.random.default_rng(abs(int(x * 1000)) + 7)
    lobes = [(x + w * (rng.random() - 0.5) * 0.9, base - h * (0.62 + 0.28 * rng.random()), w * (0.16 + 0.08 * rng.random())) for _ in range(11)]
    m = ells([(lx, ly, r, r * 0.72) for lx, ly, r in lobes])
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.3), base - h, base - h * 0.5), bv=0.02, gl=0.15, sh=0.35)
    if feathery:
        tex(cv, m, 0.35, 70)
    return m


def tablet(cv, cx, cy, w, h, col=CLAY, ang=0, rows=None, sh=0.35, envelope=False):
    m = rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) * 0.22)
    if ang:
        m = rot(m, ang, cx, cy)
    S(cv, m, vgrad(lighten(col, 0.14), darken(col, 0.22), cy - h / 2, cy + h / 2), bv=min(w, h) * 0.16, gl=0.2, sh=sh, ol=0.5)
    rows = rows or max(2, int(h / max(w * 0.16, 0.012)))
    segs = []
    rng = cv.rng
    for i in range(rows):
        y = cy - h / 2 + h * (i + 0.7) / (rows + 0.4)
        x = cx - w * 0.36
        while x < cx + w * 0.34:
            L = w * (0.04 + 0.07 * rng.random())
            segs.append(((x, y), (x + L, y)))
            x += L + w * 0.05
    segs = [tuple(R(list(s_), ang, cx, cy)) for s_ in segs]
    cv.over(darken(col, 0.6), lines(segs, mw(0.008, 0.0024)) * m * 0.8)
    return m


def spiral(cx, cy, r, turns=2.2, w=0.01, a0=0.0, d=1):
    pts = []
    n = int(40 * turns)
    for i in range(n + 1):
        t = i / n
        a = a0 + d * t * turns * 2 * math.pi
        rr = r * (0.12 + 0.88 * t)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return line(pts, w)


def donkey(cv, cx, base, u, d=1, col='#8a847a', packs=True):
    """A pack donkey (the round-8 mule shape, grey), with bales and tin ingots slung over its back."""
    A = horse(cv, cx, base, u, d=d, col=col, kind='mule', legs='walk', head='high', mane=darken(col, 0.4), shade=darken(col, 0.24), socks=darken(col, 0.42))
    if packs:
        bx, by = A['back']
        bl = rrect(bx - u * 0.30, by - u * 0.12, bx + u * 0.26, by + u * 0.22, u * 0.08)                # a bale of woollen cloth, striped, roped
        S(cv, bl, vgrad('#e4cfa2', '#a88a5a', by - u * 0.12, by + u * 0.22), bv=u * 0.05, gl=0.15, sh=0.35)
        for k, c in ((-0.055, '#a83a2a'), (0.020, '#3a4a7a'), (0.095, '#a83a2a')):
            cv.over(c, rect(bx - u * 0.30, by + u * (k - 0.012), bx + u * 0.26, by + u * (k + 0.012)) * bl * 0.75)
        cv.over('#5a4430', lines([((bx + u * k, by - u * 0.12), (bx + u * k, by + u * 0.22)) for k in (-0.17, 0.13)], mw(0.008, u * 0.016)) * bl * 0.85)
        S(cv, rect(bx - u * 0.22, by - u * 0.22, bx + u * 0.16, by - u * 0.12), vgrad('#c8ccd0', '#6a7078', by - u * 0.22, by - u * 0.12), bv=0.006, gl=0.7, sh=0.3)
    return A


def hawk(cv, x, base, s, d=1, col='#6a4a2e', breast='#ece0c4', hood=None):
    """A hawk perched upright, feet at base (s = height)."""
    S(cv, poly([(x - d * s * 0.04, base - s * 0.34), (x - d * s * 0.14, base + s * 0.20), (x - d * s * 0.02, base + s * 0.20)]), darken(col, 0.1), bv=s * 0.03, gl=0.2, sh=0.25)
    S(cv, rot(ell(x, base - s * 0.42, s * 0.13, s * 0.30), -d * 14, x, base - s * 0.42), vgrad(lighten(col, 0.1), darken(col, 0.25), base - s * 0.72, base - s * 0.1), bv=s * 0.08, gl=0.35, sh=0.35)
    br = ell(x + d * s * 0.07, base - s * 0.42, s * 0.09, s * 0.21)
    cv.over(breast, br)
    cv.over(darken(col, 0.2), lines([((x + d * s * 0.04, base - s * y), (x + d * s * 0.1, base - s * (y - 0.02))) for y in (0.32, 0.40, 0.48, 0.56)], mw(0.006, 0.002)) * br * 0.7)
    S(cv, rot(ell(x - d * s * 0.05, base - s * 0.45, s * 0.11, s * 0.26), -d * 18, x - d * s * 0.05, base - s * 0.45), darken(col, 0.15), bv=s * 0.05, gl=0.3, sh=0.0, ol=0.45)
    S(cv, ell(x + d * s * 0.05, base - s * 0.76, s * 0.085, s * 0.08), col if not hood else hood, bv=s * 0.04, gl=0.35, sh=0.15)
    S(cv, poly([(x + d * s * 0.12, base - s * 0.80), (x + d * s * 0.20, base - s * 0.76), (x + d * s * 0.15, base - s * 0.70), (x + d * s * 0.12, base - s * 0.73)]), '#3a3a3a', bv=s * 0.01, gl=0.4, sh=0)
    if hood:
        S(cv, ell(x + d * s * 0.02, base - s * 0.90, s * 0.025, s * 0.05), '#c8302a', bv=s * 0.01, gl=0.3, sh=0)
    else:
        D(cv, ell(x + d * s * 0.08, base - s * 0.78, s * 0.025, s * 0.025), '#f0c030')
        D(cv, ell(x + d * s * 0.085, base - s * 0.78, s * 0.012, s * 0.012), '#1a1a1a')
    cv.over('#e8c040', lines([((x - s * 0.04, base - s * 0.14), (x - s * 0.05, base)), ((x + s * 0.04, base - s * 0.14), (x + s * 0.05, base))], mw(0.008, 0.003)))


def bird_ship(cv, cx, wl, L, d=1, hull='#3a2a20', beached=0.0):
    """A Sea Peoples' galley: a long low dark hull, upright stem and stern posts ending in bird heads, a rail along the
    gunwale, the sail furled on its yard. beached = tilt of the keel (the bow ride up the beach)."""
    h = L * 0.11
    def P_(x, y):
        return (x, y - beached * (x - cx) / (L / 2))
    top = [P_(cx - L * 0.44, wl - h), P_(cx + L * 0.44, wl - h)]
    bot = [P_(cx + L * 0.44 - L * 0.88 * t, wl - h + h * 1.3 * math.sin(math.pi * t) ** 0.6) for t in np.linspace(0, 1, 24)]
    m = poly(top + bot)
    S(cv, m, vgrad(lighten(hull, 0.18), darken(hull, 0.35), wl - h, wl + h * 0.3), bv=0.01, gl=0.35, sh=0.45)
    D(cv, line([P_(cx - L * 0.43, wl - h * 0.72), P_(cx + L * 0.43, wl - h * 0.72)], mw(0.014, 0.005)), '#c8903a')
    rail = [(P_(cx + L * t, wl - h), P_(cx + L * t, wl - h * 1.45)) for t in np.linspace(-0.38, 0.38, 11)]
    thin(cv, lines(rail + [(P_(cx - L * 0.40, wl - h * 1.45), P_(cx + L * 0.40, wl - h * 1.45))], mw(0.008, 0.003)), '#d8c08a', sh=0.1)
    for k in (-1, 1):
        x0, y0 = P_(cx + k * L * 0.44, wl - h)
        post = line([(x0, y0 + h * 0.3), (x0 + k * L * 0.015, y0 - L * 0.17)], mw(0.028, 0.01))
        hx, hy = x0 + k * L * 0.03, y0 - L * 0.18
        head = union(ell(hx, hy, L * 0.035, L * 0.026), poly([(hx + k * L * 0.025, hy - L * 0.012), (hx + k * L * 0.075, hy + L * 0.002), (hx + k * L * 0.025, hy + L * 0.012)]))
        S(cv, union(post, head), hull, bv=0.006, gl=0.4, sh=0.35)
        D(cv, ell(hx + k * L * 0.005, hy - L * 0.005, L * 0.007, L * 0.007), '#f0e0b0')
    mx, my = P_(cx, wl - h)
    thin(cv, line([(mx, my), (mx, my - L * 0.30)], mw(0.016, 0.006)), '#6a4a2a', sh=0.3)
    S(cv, line([(mx - L * 0.22, my - L * 0.28), (mx + L * 0.22, my - L * 0.28)], mw(0.022, 0.008)), '#d8c8a0', bv=0.004, gl=0.3, sh=0.2)
    return m


def ding(cv, cx, base, s, col='#5a8a6a'):
    """A bronze tripod cauldron (ding) green with age: a round bowl, two upright handles, three legs."""
    for k in (-1, 0, 1):
        S(cv, line([(cx + k * s * 0.28, base - s * 0.4), (cx + k * s * 0.32, base)], mw(0.024, 0.009) * (1 if k else 0.8)), darken(col, 0.15 if k else 0.3), bv=0.005, gl=0.3, sh=0.3)
    S(cv, union(ell(cx, base - s * 0.48, s * 0.42, s * 0.24) * band(base - s * 0.58, 9), rect(cx - s * 0.42, base - s * 0.62, cx + s * 0.42, base - s * 0.48)),
      vgrad(lighten(col, 0.2), darken(col, 0.25), base - s * 0.62, base - s * 0.25), bv=s * 0.06, gl=0.5, sh=0.35)
    cv.over(darken(col, 0.35), lines([((cx - s * 0.4, base - s * y), (cx + s * 0.4, base - s * y)) for y in (0.55, 0.50)], mw(0.006, 0.002)) * 0.6)
    for k in (-1, 1):
        S(cv, ring(cx + k * s * 0.28, base - s * 0.72, s * 0.07, s * 0.09, mw(0.016, 0.006)) * band(-9, base - s * 0.62), col, bv=0.004, gl=0.4, sh=0.2)
    S(cv, ell(cx, base - s * 0.62, s * 0.42, s * 0.06), '#2a2a24', bv=0.003, sh=0, ol=0.4)


def bell_pot(cv, cx, base, s, inverted=False, col='#b8643a'):
    """A heavy bell-shaped bread pot (bedja)."""
    if not inverted:
        m = poly([(cx - s * 0.20, base), (cx + s * 0.20, base), (cx + s * 0.34, base - s * 0.78), (cx - s * 0.34, base - s * 0.78)])
        m = union(m, ell(cx, base - s * 0.78, s * 0.36, s * 0.09))
    else:
        m = poly([(cx - s * 0.34, base), (cx + s * 0.34, base), (cx + s * 0.20, base - s * 0.70), (cx - s * 0.20, base - s * 0.70)])
        m = union(m, ell(cx, base - s * 0.70, s * 0.20, s * 0.07), ell(cx, base, s * 0.36, s * 0.07))
    S(cv, m, hgrad(lighten(col, 0.18), darken(col, 0.3), cx - s * 0.34, cx + s * 0.34), bv=s * 0.08, gl=0.3, sh=0.35)
    if not inverted:
        D(cv, ell(cx, base - s * 0.78, s * 0.28, s * 0.055), '#3a1a10', depth=-1)
    return m


def lamp_lit(cv, x, y, s, col='#c8a070'):
    """A small open clay lamp with its flame."""
    S(cv, union(ell(x, y, s * 0.5, s * 0.22) * band(y - 0.002, 9), poly([(x + s * 0.3, y - s * 0.04), (x + s * 0.62, y - s * 0.1), (x + s * 0.4, y + s * 0.1)])), vgrad(lighten(col, 0.2), darken(col, 0.3), y - s * 0.1, y + s * 0.22), bv=s * 0.08, gl=0.4, sh=0.3)
    cv.glow(ell(x + s * 0.58, y - s * 0.32, s * 0.2), '#ffc860', s * 0.9, 1.0)
    S(cv, union(ell(x + s * 0.58, y - s * 0.22, s * 0.12, s * 0.15), poly([(x + s * 0.47, y - s * 0.22), (x + s * 0.58, y - s * 0.62), (x + s * 0.69, y - s * 0.22)])), '#fff0a0', bv=s * 0.03, gl=0.8, sh=0, ol=0.2)


def basket_load(cv, x, y, s, heap='#3a9a5a'):
    S(cv, union(ell(x, y, s * 0.5, s * 0.3) * band(y - 0.002, 9), rect(x - s * 0.5, y - s * 0.02, x + s * 0.5, y + 0.002)), '#b8904a', bv=s * 0.08, gl=0.2, sh=0.3)
    S(cv, ell(x, y - s * 0.02, s * 0.44, s * 0.16) * band(-9, y + 0.0), heap, bv=s * 0.08, gl=0.5, sh=0.1)


def sky_band(cv, top, bot, y0, y1):
    cv.over(vgrad(top, bot, y0, y1), band(-1, y1))


def mud(cv, m, amt=0.18):
    tex(cv, m, amt, 26)


def flat_house(cv, x0, x1, base, h, col='#f2ece0', depth=0.04, door=True):
    """A flat-roofed whitewashed house in three-quarter view: front face, a lit roof parallelogram, a shaded side."""
    S(cv, poly([(x1, base - h), (x1 + depth, base - h - depth * 0.6), (x1 + depth, base - depth * 0.6), (x1, base)]), darken(col, 0.3), bv=0.004, gl=0.1, sh=0.3)
    S(cv, poly([(x0, base - h), (x0 + depth, base - h - depth * 0.6), (x1 + depth, base - h - depth * 0.6), (x1, base - h)]), lighten(col, 0.08), bv=0.003, gl=0.2, sh=0.0)
    S(cv, rect(x0, base - h, x1, base), vgrad(col, darken(col, 0.1), base - h, base), bv=0.004, gl=0.15, sh=0.25)
    if door:
        dw = min(0.03, (x1 - x0) * 0.3)
        D(cv, rect((x0 + x1) / 2 - dw / 2, base - min(h * 0.6, 0.06), (x0 + x1) / 2 + dw / 2, base), '#3a2a1e', depth=-1)


# ===================================================================================== Bread Making
def _heit_town(cv):
    """The splash: the walled workers' town under the pyramid - galleries, bakeries smoking, cattle driven in."""
    rng = cv.rng
    sky_band(cv, '#6a9ad0', '#f0e0b8', 0.0, 0.50)
    cv.over('#5a9a4a', band(0.40, 0.46))                                  # the green valley beyond
    for x in np.arange(0.70, XR, 0.05):
        palm_tree(cv, x, 0.44, 0.06, lean=0.1 * math.sin(x * 9), col='#2a6a2a')
    S(cv, rect(0.66, 0.425, XR, 0.44), '#4a8ac0', bv=0.002, gl=0.5, sh=0, ol=0.3)
    S(cv, poly([(-0.30, 0.50), (0.04, 0.06), (0.38, 0.50)]), vgrad('#f0e2c0', '#c8aa7a', 0.06, 0.50), bv=0.006, gl=0.2, sh=0.3)   # the pyramid
    cv.over('#a8885a', poly([(0.04, 0.06), (0.38, 0.50), (0.12, 0.50)]) * 0.4)
    cv.over(vgrad('#d8b880', '#b8945e', 0.46, 1.0), band(0.46, 1.03))
    # the great stone wall with its gate on the left, cattle driven through
    S(cv, rect(XL, 0.42, 0.10, 0.62), vgrad('#e8dcc0', '#a8987a', 0.42, 0.62), bv=0.008, gl=0.2, sh=0.4)
    courses(cv, rect(XL, 0.42, 0.10, 0.62), 0.45, 0.62, 0.04, '#7a6a54', a=0.5, w=0.002, x0=XL, x1=0.10)
    D(cv, rect(-0.08, 0.50, -0.02, 0.62), '#2a2018', depth=-1)
    for (x, b) in ((0.04, 0.70), (0.18, 0.72)):
        cattle(cv, x, b, 0.17, d=1, col='#8a5a36')
    figure(cv, -0.08, 0.70, 0.10, d=1, pose='walk', coat=LINEN, legs='#8a5a3a', skin=SKINS[3], hat='hair', weapon_='staff')
    # long barrack galleries running back
    for i, y in enumerate((0.52, 0.58, 0.64)):
        x0 = 0.20 + i * 0.02
        S(cv, rect(x0, y - 0.05, 1.10, y), vgrad(lighten(MUDB, 0.1), darken(MUDB, 0.1), y - 0.05, y), bv=0.004, gl=0.15, sh=0.3)
        D(cv, union(*[rect(x, y - 0.03, x + 0.012, y) for x in np.arange(x0 + 0.02, 1.08, 0.05)]), '#3a2618', depth=-1)
    # bakeries: rows of bread pots in the embers, smoke rising
    for (x0, x1, y) in ((0.16, 0.56, 0.80), (0.64, 1.02, 0.78)):
        S(cv, rect(x0, y - 0.02, x1, y + 0.02), '#6a3a1e', bv=0.004, sh=0.2)
        cv.glow(rect(x0, y - 0.015, x1, y + 0.01), '#ff8a2a', 0.03, 0.8)
        for x in np.arange(x0 + 0.03, x1 - 0.01, 0.05):
            bell_pot(cv, x, y, 0.07)
        for x in (x0 + 0.08, x1 - 0.1):
            smoke(cv, x, y - 0.14, 0.06, n=5, col='#f0ece4', a=0.75)
    # women grinding grain at querns
    for (x, d) in ((0.30, 1), (0.80, -1), (1.12, -1)):
        S(cv, ell(x + d * 0.06, 0.93, 0.05, 0.016), '#8a8278', bv=0.006, gl=0.3, sh=0.3)
        figure(cv, x, 0.95, 0.17, d=d, pose='kneel', coat=LINEN, legs=LINEN, skin=SKINS[3], hat='long', hatc='#1a1410')


@wonder(ERA, 'desert', tod='day', horizon=0.56, people='none', clouds=0.1)
def hz_heit_el_ghurab(cv):
    if not ICON:
        _heit_town(cv)
        return
    sky_band(cv, '#6a9ad0', '#f0dcb0', 0.0, 0.40)
    S(cv, poly([(0.48, 0.40), (0.76, 0.10), (1.04, 0.40)]), vgrad('#f0e2c0', '#c8aa7a', 0.10, 0.40), bv=0.006, gl=0.2, sh=0.3)
    cv.over('#a8885a', poly([(0.76, 0.10), (1.04, 0.40), (0.84, 0.40)]) * 0.4)
    # the long mud-brick gallery behind
    gal = rect(-0.02, 0.36, 1.02, 0.62)
    S(cv, gal, vgrad(lighten(MUDB, 0.08), darken(MUDB, 0.15), 0.36, 0.62), bv=0.006, gl=0.15, sh=0.35)
    mud(cv, gal)
    D(cv, union(*[rect(x, 0.46, x + 0.05, 0.62) for x in np.arange(0.04, 0.98, 0.12)]), '#2e1c12', depth=-1)
    S(cv, rect(-0.02, 0.34, 1.02, 0.37), darken(MUDB, 0.15), bv=0.004, sh=0.2)
    cv.over(vgrad('#b8986a', '#8a6a44', 0.62, 1.0), band(0.62, 1.03))
    # the bakery: an ember bed, bell pots heating mouth-up with inverted pots stacked on top
    S(cv, rect(0.04, 0.82, 0.96, 0.90), vgrad('#ff9a3a', '#8a2a10', 0.82, 0.90), bv=0.006, gl=0.4, sh=0.3)
    cv.glow(rect(0.06, 0.80, 0.94, 0.86), '#ff8a2a', 0.06, 0.9)
    rng = cv.rng
    cv.over('#ffd070', ells([(0.08 + 0.84 * rng.random(), 0.83 + 0.05 * rng.random(), 0.006, 0.004) for _ in range(30)]))
    for x in (0.16, 0.38, 0.60, 0.82):
        bell_pot(cv, x, 0.86, 0.24)
    for x in (0.27, 0.49, 0.71):
        bell_pot(cv, x, 0.66, 0.20, inverted=True, col='#a85a34')
    smoke(cv, 0.40, 0.42, 0.06, n=4, col='#e8e4dc', a=0.5)


# ===================================================================================== Caste System
def _tools_emblem(cv, cx, cy, s):
    """A copper chisel crossed with a reed paint brush."""
    S(cv, rot(union(rect(cx - s * 0.04, cy - s * 0.5, cx + s * 0.04, cy + s * 0.3), poly([(cx - s * 0.06, cy + s * 0.3), (cx + s * 0.06, cy + s * 0.3), (cx + s * 0.05, cy + s * 0.5), (cx - s * 0.05, cy + s * 0.5)])), 35, cx, cy),
      hgrad('#f0a870', '#8a4a24', cx - s * 0.3, cx + s * 0.3), bv=s * 0.03, gl=0.7, sh=0.35)
    S(cv, rot(rect(cx - s * 0.025, cy - s * 0.5, cx + s * 0.025, cy + s * 0.3), -35, cx, cy), '#d8c088', bv=s * 0.02, gl=0.4, sh=0.35)
    tip = rot(poly([(cx - s * 0.05, cy + s * 0.28), (cx + s * 0.05, cy + s * 0.28), (cx, cy + s * 0.52)]), -35, cx, cy)
    S(cv, tip, '#2a5ab0', bv=s * 0.02, gl=0.4, sh=0.2)


def _artisans_splash(cv):
    for i, (x, c) in enumerate(((0.62, '#f2ece0'), (0.70, '#d8c8a8'), (0.78, '#f2ece0'), (0.86, '#c8b090'))):
        P = figure(cv, x, 0.93 + 0.01 * (i % 2), 0.16, d=1, pose='walk', coat=c, legs=SKINS[3], skin=SKINS[3], hat='hair')
    S(cv, union(ell(0.885, 0.84, 0.02, 0.018), rect(0.878, 0.84, 0.892, 0.86)), '#2a5ab0', bv=0.003, gl=0.5, sh=0.2)


@wonder(ERA, 'desert', tod='dawn', horizon=0.52, people='none', clouds=0.1, national=True, splash=_artisans_splash)
def hz_artisans_village(cv):
    sky_band(cv, '#7a8ac0', '#f8c898', 0.0, 0.52)
    # the cliffs of the royal tombs behind, dark tomb mouths
    cl = poly([(XL, 0.52), (XL, 0.26), (0.10, 0.22), (0.30, 0.28), (0.50, 0.18), (0.80, 0.24), (1.05, 0.20), (XR, 0.26), (XR, 0.52)]) if not ICON else \
        poly([(-0.05, 0.50), (-0.05, 0.36), (0.30, 0.32), (0.60, 0.36), (1.05, 0.30), (1.05, 0.50)])
    S(cv, cl, vgrad('#e8b080', '#a8724a', 0.18, 0.52), bv=0.01, gl=0.1, sh=0.2)
    tex(cv, cl, 0.2, 30)
    if not ICON:
        D(cv, union(*[rect(x, 0.36, x + 0.02, 0.40) for x in (-0.12, 0.18, 0.44, 0.86, 1.12)]), '#3a2016', depth=-1)
    cv.over(vgrad('#e0bc88', '#b08a5a', 0.50, 1.0), band(0.50, 1.03))
    # the enclosure wall and the packed white houses along one street
    x0, x1 = (0.06, 0.94) if ICON else (-0.12, 1.12)
    wy0, wy1 = (0.52, 0.88) if ICON else (0.50, 0.84)
    S(cv, rect(x0, wy0, x1, wy0 + 0.03), '#c89a68', bv=0.004, gl=0.15, sh=0.2)
    n = 5 if ICON else 9
    xs = np.linspace(x0 + 0.02, x1 - 0.06, n)
    w = (x1 - x0) / n * 0.92
    for i, x in enumerate(xs):                                             # the back row
        flat_house(cv, x, x + w * 0.9, wy0 + 0.17, 0.12 + 0.03 * (i % 2), col='#f4efe4', depth=0.03)
    S(cv, rect(x0, wy0 + 0.17, x1, wy0 + 0.21), '#e8d0a0', bv=0.0, gl=0.0, sh=0.0, ol=0.3)   # the street
    for i, x in enumerate(xs):                                             # the front row
        flat_house(cv, x - 0.01, x + w * 0.95 - 0.01, wy1, 0.13 + 0.03 * ((i + 1) % 2), col='#f8f4ec', depth=0.03)
    S(cv, rect(x0 - 0.01, wy1 - 0.03, x1 + 0.01, wy1 + 0.02), vgrad('#d8aa78', '#a8784a', wy1 - 0.03, wy1 + 0.02), bv=0.005, gl=0.2, sh=0.35)
    if ICON:
        _tools_emblem(cv, 0.62, 0.22, 0.34)


# ===================================================================================== Caste System
@building(ERA, 'desert', tod='day', horizon=0.66)
def hz_medjay_post(cv):
    post = rect(0.54, 0.40, 0.92, 0.88)
    S(cv, post, vgrad(lighten(MUDB, 0.1), darken(MUDB, 0.15), 0.40, 0.88), bv=0.01, gl=0.15, sh=0.4)
    mud(cv, post, 0.2)
    S(cv, rect(0.52, 0.36, 0.94, 0.41), darken(MUDB, 0.12), bv=0.005, gl=0.2, sh=0.3)
    D(cv, rect(0.66, 0.62, 0.78, 0.88), '#2a1a10', depth=-1)
    D(cv, rect(0.60, 0.48, 0.64, 0.54), '#2a1a10', depth=-1)
    S(cv, rect(0.70, 0.27, 0.71, 0.36), '#6a4a2a', bv=0.002, sh=0.2)
    P = figure(cv, 0.32, 0.92, 0.70, d=1, pose='hold', coat='#f4efe2', legs=SKINS[4], skin=SKINS[4], hat='feather', hatc='#1a1410', weapon_='staff')
    # the bow slung over his back
    nx, ny = P['n']
    S(cv, arc(nx - 0.06, ny + 0.16, 0.06, 0.24, 270 - 70, 270 + 70, mw(0.018, 0.007)), '#7a4a24', bv=0.004, gl=0.4, sh=0.25)
    thin(cv, line([(nx - 0.06 + 0.06 * math.cos(math.radians(200)), ny + 0.16 + 0.24 * math.sin(math.radians(200))), (nx - 0.06 + 0.06 * math.cos(math.radians(340)), ny + 0.16 + 0.24 * math.sin(math.radians(340)))], mw(0.006, 0.002)), '#e8dcc0', sh=0)
    D(cv, rect(P['p'][0] - 0.07, P['p'][1] - 0.03, P['p'][0] + 0.07, P['p'][1] - 0.01), '#c8302a')


# ===================================================================================== Consciousness
def lying(cv, x0, x1, y, s, robe=LINEN, skin=SKINS[3], hair='#1a1410'):
    """A sleeper lying on his back along y, head at x0 on a wooden headrest."""
    S(cv, union(rect(x0 + 0.005, y - s * 0.06, x0 + s * 0.12, y + s * 0.02), ell(x0 + s * 0.06, y - s * 0.07, s * 0.09, s * 0.03) * band(-9, y - s * 0.06)), '#8a5a2a', bv=0.004, gl=0.4, sh=0.3)
    S(cv, union(rrect(x0 + s * 0.12, y - s * 0.15, x1, y - s * 0.02, s * 0.06), ell(x1 - s * 0.03, y - s * 0.12, s * 0.05, s * 0.08)), vgrad(lighten(robe, 0.05), darken(robe, 0.2), y - s * 0.16, y), bv=s * 0.04, gl=0.3, sh=0.3)
    S(cv, ell(x0 + s * 0.08, y - s * 0.14, s * 0.07, s * 0.07), skin, bv=s * 0.02, gl=0.3, sh=0.2)
    S(cv, ell(x0 + s * 0.05, y - s * 0.15, s * 0.06, s * 0.065) * band(-9, y - s * 0.13), hair, bv=0.004, sh=0)


@building(ERA, 'interior')
def hz_dream_incubation_hall(cv):
    cv.over(vgrad('#3a3048', '#1a1624', 0.0, 1.0), band(-1, 2))
    arch = union(rect(0.14, 0.34, 0.86, 0.80), ell(0.50, 0.34, 0.36, 0.26) * band(-9, 0.34))
    S(cv, sub(union(rect(0.08, 0.30, 0.92, 0.84), ell(0.50, 0.30, 0.42, 0.30) * band(-9, 0.30)), arch), vgrad('#c8b8a0', '#6a5a4a', 0.0, 0.84), bv=0.01, gl=0.2, sh=0.4)
    cv.over(vgrad('#0e1438', '#2a3a7a', 0.08, 0.80), arch)
    rng = cv.rng
    for _ in range(60):
        x, y = 0.16 + 0.68 * rng.random(), 0.10 + 0.66 * rng.random()
        if y > 0.34 or ((x - 0.5) / 0.34) ** 2 + ((y - 0.34) / 0.24) ** 2 < 1:
            glowdot(cv, x, y, 0.005 + 0.005 * rng.random(), '#fff8e0', 0.8)
    # the golden dream swirling above the sleeper
    sw = spiral(0.52, 0.40, 0.16, turns=2.0, w=mw(0.022, 0.008), a0=1.0)
    cv.glow(sw, '#ffd060', 0.03, 0.8)
    S(cv, sw, '#ffe08a', bv=0.004, gl=0.8, sh=0.0, ol=0.25)
    for (x, y) in ((0.30, 0.30), (0.72, 0.28), (0.66, 0.52)):
        glowdot(cv, x, y, 0.012, '#ffe8a0', 0.9)
    # the sleeper on a mat
    S(cv, rect(0.06, 0.80, 0.94, 0.86), '#c8a060', bv=0.006, gl=0.2, sh=0.4)
    cv.over('#8a6a34', lines([((x, 0.80), (x, 0.86)) for x in np.arange(0.08, 0.94, 0.025)], mw(0.005, 0.002)) * 0.5)
    lying(cv, 0.14, 0.86, 0.80, 0.55)


# ===================================================================================== Spinning
@building(ERA, 'country', tod='day', ground='#7a9a4a', horizon=0.52)
def hz_flax_retting_pond(cv):
    # a flax field in blue flower behind
    fld = band(0.50, 0.62)
    cv.over(vgrad('#6a9a4a', '#4a7a34', 0.5, 0.62), fld)
    rng = cv.rng
    cv.over('#6a8ad8', ells([(-0.05 + 1.1 * rng.random(), 0.50 + 0.11 * rng.random(), 0.007, 0.006) for _ in range(90)]) * fld)
    pond = ell(0.50, 0.80, 0.50, 0.16)
    S(cv, pond, vgrad('#7a8a5a', '#4a4a2e', 0.64, 0.96), bv=0.01, gl=0.3, sh=0.0, ol=0.45, depth=-1)
    water(cv, pond, '#a8b088', '#5a5a34', 0.64, 0.96, n=14, col='#f4f8e0', a=0.5, w=mw(0.008, 0.003))
    S(cv, ring(0.50, 0.80, 0.50, 0.16, mw(0.02, 0.008)), '#6a5a34', bv=0.006, gl=0.2, sh=0.2)
    # bundles of flax lying in the water, weighed down with stones
    for (cx, cy, a) in ((0.30, 0.78, 8), (0.52, 0.84, -6), (0.70, 0.76, 4)):
        bun = rot(union(rrect(cx - 0.16, cy - 0.035, cx + 0.16, cy + 0.035, 0.03), poly([(cx + 0.14, cy - 0.045), (cx + 0.22, cy - 0.06), (cx + 0.22, cy + 0.06), (cx + 0.14, cy + 0.045)])), a, cx, cy)
        S(cv, bun, vgrad('#d8c070', '#8a7a3a', cy - 0.05, cy + 0.05), bv=0.01, gl=0.3, sh=0.3)
        cv.over('#7a6a30', rot(lines([((cx - 0.16, cy + d_), (cx + 0.2, cy + d_)) for d_ in (-0.02, 0.0, 0.02)], mw(0.005, 0.002)), a, cx, cy) * bun * 0.6)
        D(cv, rot(rect(cx + 0.06, cy - 0.045, cx + 0.08, cy + 0.045), a, cx, cy), '#6a4a24')
        rocks(cv, [(cx - 0.06, cy - 0.04, 0.035), (cx + 0.02, cy - 0.05, 0.03)], col='#8a8a84')
    # the wooden rake at the bank
    thin(cv, line([(0.86, 0.96), (0.96, 0.46)], mw(0.022, 0.008)), '#8a6a3a', sh=0.35)
    S(cv, rot(rect(0.88, 0.43, 1.04, 0.47), -12, 0.96, 0.45), '#7a5a30', bv=0.004, gl=0.3, sh=0.3)
    thin(cv, rot(lines([((x, 0.47), (x, 0.52)) for x in np.arange(0.90, 1.03, 0.025)], mw(0.01, 0.004)), -12, 0.96, 0.45), '#7a5a30', sh=0.2)


# ===================================================================================== Ancestor Worship
def _trilithon(cv, cx, base, w, h, col='#e0c890', dark='#1a120c', lit=None):
    """A doorway cut in the rock in the form of a megalithic trilithon: two uprights and a lintel, dark beyond."""
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.08), darken(col, 0.2), base - h, base), bv=w * 0.04, gl=0.25, sh=0.4)
    op = rect(cx - w * 0.28, base - h * 0.80, cx + w * 0.28, base)
    cv.over(dark, op)
    if lit:
        cv.add(lit, blur(ell(cx, base - h * 0.3, w * 0.2, h * 0.3), 0.04) * op * 0.25)
    cv.over(darken(col, 0.35), union(line([(cx - w * 0.5, base - h * 0.80), (cx + w * 0.5, base - h * 0.80)], mw(0.008, 0.003)),
                                    line([(cx - w * 0.28, base - h * 0.80), (cx - w * 0.28, base)], mw(0.008, 0.003)), line([(cx + w * 0.28, base - h * 0.80), (cx + w * 0.28, base)], mw(0.008, 0.003))) * 0.7)
    return op


def _hypogeum_ceiling(cv, y0, y1, x0, x1, n):
    """Corbelled ceiling courses with red-ochre spirals."""
    m = rect(x0, y0, x1, y1)
    cv.over(vgrad('#c8a878', '#e8d4a8', y0, y1), m)
    cv.over('#8a6a44', lines([((x0, y0 + (y1 - y0) * t), (x1, y0 + (y1 - y0) * t)) for t in (0.35, 0.65, 0.95)], mw(0.008, 0.003)) * m * 0.45)
    sp = Z()
    xs = np.linspace(x0 + (x1 - x0) / (2 * n), x1 - (x1 - x0) / (2 * n), n)
    r = min((x1 - x0) / n * 0.42, (y1 - y0) * 0.36)
    for i, x in enumerate(xs):
        sp = union(sp, spiral(x, (y0 + y1) / 2, r, turns=2.0, w=mw(0.012, 0.0045), a0=i * 1.3, d=1 if i % 2 else -1))
    cv.over('#a8301e', sp * 0.85)


def _hypogeum_splash(cv):
    for (x, b, d) in ((0.14, 0.95, 1), (0.84, 0.95, -1), (1.06, 0.88, -1)):
        P = figure(cv, x, b, 0.24, d=d, pose='hold', coat='#8a5a3a', robe='#8a5a3a', skin=SKINS[2], hat='hood', hatc='#6a4a30')
        hx, hy = P['a1'][1]
        lamp_lit(cv, hx + d * 0.01, hy, 0.05)


@wonder(ERA, 'interior', people='none', horizon=0.92, splash=_hypogeum_splash)
def hz_hal_saflieni_hypogeum(cv):
    ST = '#e0c48a'
    cv.over(vgrad('#c8a470', '#7a5a38', 0.0, 1.0), band(-1, 2))
    tex(cv, band(-1, 2), 0.18, 30)
    if ICON:
        _hypogeum_ceiling(cv, 0.06, 0.26, -0.02, 1.02, 3)
        S(cv, rect(-0.02, 0.24, 1.02, 0.29), '#b8945e', bv=0.006, gl=0.2, sh=0.4)
        _trilithon(cv, 0.50, 0.92, 0.62, 0.62, col=ST, lit='#ffb060')
        _trilithon(cv, 0.50, 0.92, 0.22, 0.22, col='#5a4228', dark='#0e0a06')
        cv.over(vgrad('#a8885a', '#6a4a2a', 0.90, 1.0), band(0.90, 1.03))
        return
    cv.add('#fff0c8', blur(poly([(0.38, -0.05), (0.62, -0.05), (0.80, 0.95), (0.44, 0.95)]), 0.05) * 0.35)   # the shaft of daylight
    _hypogeum_ceiling(cv, 0.04, 0.22, XL, XR, 7)
    S(cv, rect(XL, 0.21, XR, 0.26), '#b8945e', bv=0.006, gl=0.2, sh=0.4)
    for (cx, w, h) in ((-0.06, 0.32, 0.48), (0.50, 0.46, 0.62), (1.06, 0.32, 0.48)):
        _trilithon(cv, cx, 0.86, w, h, col=ST, lit='#ffb060')
    floor = band(0.84, 1.03)
    cv.over(vgrad('#b8986a', '#7a5a3a', 0.84, 1.0), floor)
    for i in range(5):                                                    # worn steps down to the lower chambers
        y = 0.86 + i * 0.03
        S(cv, rect(0.30 - i * 0.03, y, 0.70 + i * 0.03, y + 0.03), vgrad('#d8bc88', '#9a7a50', y, y + 0.03), bv=0.004, gl=0.25, sh=0.3)
    cv.add('#fff0c8', blur(ell(0.55, 0.9, 0.2, 0.06), 0.03) * 0.3)


@building(ERA, 'country', tod='dusk', ground='#8a8a5a')
def hz_ancestral_hall(cv):
    S(cv, rect(0.06, 0.66, 0.94, 0.72), '#b8ae98', bv=0.006, gl=0.2, sh=0.4)            # rammed-earth platform
    S(cv, rect(0.10, 0.44, 0.90, 0.66), vgrad('#d8c8a8', '#a8987a', 0.44, 0.66), bv=0.006, gl=0.15, sh=0.3)
    for x in (0.16, 0.34, 0.66, 0.84):
        S(cv, rect(x - 0.018, 0.44, x + 0.018, 0.66), '#a8322a', bv=0.006, gl=0.35, sh=0.3)
    D(cv, rect(0.40, 0.48, 0.60, 0.66), '#2a1610', depth=-1)
    cv.add('#ffb060', blur(rect(0.42, 0.54, 0.58, 0.66), 0.03) * 0.3)
    # the tiled roof with upturned eaves
    roof = poly([(0.0, 0.44), (0.04, 0.40), (0.16, 0.22), (0.84, 0.22), (0.96, 0.40), (1.0, 0.44), (0.90, 0.42), (0.10, 0.42)])
    S(cv, roof, vgrad('#6a6e78', '#2e323a', 0.20, 0.44), bv=0.012, gl=0.4, sh=0.4)
    cv.over('#1e2228', lines([((x, 0.23), (x + (x - 0.5) * 0.25, 0.42)) for x in np.arange(0.18, 0.84, 0.035)], mw(0.006, 0.002)) * roof * 0.6)
    S(cv, rect(0.14, 0.19, 0.86, 0.23), '#4a4e58', bv=0.006, gl=0.4, sh=0.3)
    for k in (-1, 1):
        S(cv, curve([(0.5 + k * 0.36, 0.21), (0.5 + k * 0.41, 0.17), (0.5 + k * 0.42, 0.13)], mw(0.02, 0.008)), '#4a4e58', bv=0.004, gl=0.4, sh=0.2)
    # the bronze burner with incense smoke
    ding(cv, 0.50, 0.92, 0.26)
    sm = Z()
    for i in range(12):
        t = i / 11
        sm = union(sm, ell(0.50 + 0.05 * math.sin(t * 6), 0.72 - 0.44 * t, 0.02 + 0.03 * t, 0.025 + 0.02 * t, soft=3.0))
    cv.over('#d8dce4', sm * 0.5)


# ===================================================================================== Polytheism
def _uruk_splash(cv):
    rng = cv.rng
    for (x, b, d) in ((0.70, 0.96, -1), (0.80, 0.99, -1)):
        P = figure(cv, x, b, 0.18, d=d, pose=CARRY_HEAD, coat=LINEN, legs=SKINS[3], skin=SKINS[3], hat='skull')
        hx, hy = P['h']
        S(cv, ell(hx, hy - 0.035, 0.035, 0.016), '#e0b050', bv=0.004, gl=0.3, sh=0.2)
    for (x, b) in ((0.88, 0.98), (0.95, 0.97)):
        sheep(cv, x, b - 0.04, 0.08, d=-1, wool='#ece6d8')
    figure(cv, 1.02, 0.99, 0.18, d=-1, pose='walk', coat='#e8dcc0', legs=SKINS[3], skin=SKINS[3], hat='skull', weapon_='staff')


@wonder(ERA, 'river', tod='noon', horizon=0.62, ground='#7aa04a', people='none', clouds=0.05, splash=_uruk_splash)
def hz_white_temple_of_uruk(cv):
    sky_band(cv, '#7aa8d8', '#f4e8c8', 0.0, 0.64)
    if not ICON:                                                          # the flat green plain: canals and reed houses
        cv.over(vgrad('#8ab05a', '#6a9a42', 0.62, 1.0), band(0.62, 1.03))
        for (y, w) in ((0.70, 0.010), (0.80, 0.014)):
            S(cv, rect(XL, y, XR, y + w), '#4a90c0', bv=0.002, gl=0.6, sh=0.0, ol=0.3)
        for x in (-0.20, -0.08, 1.08, 1.20):
            S(cv, union(rect(x - 0.03, 0.64, x + 0.03, 0.68), ell(x, 0.64, 0.03, 0.025) * band(-9, 0.64)), '#d8c078', bv=0.004, gl=0.2, sh=0.3)
            cv.over('#8a7a3a', lines([((x + k * 0.012, 0.62), (x + k * 0.012, 0.68)) for k in (-2, -1, 0, 1, 2)], 0.002) * 0.6)
            palm_tree(cv, x + 0.05, 0.66, 0.08, lean=0.1, col='#3a7a3a')
    cx = 0.50
    base = 0.94 if ICON else 0.92
    bw, tw, th = (0.96, 0.62, 0.44) if ICON else (0.92, 0.56, 0.42)
    top = base - th
    ter = poly([(cx - bw / 2, base), (cx - tw / 2, top), (cx + tw / 2, top), (cx + bw / 2, base)])
    S(cv, ter, vgrad('#d8b07a', '#9a7244', top, base), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#7a5432', lines([((cx - bw / 2 + (bw - tw) / 2 * (1 - t), base - th * (1 - t)), (cx + bw / 2 - (bw - tw) / 2 * (1 - t), base - th * (1 - t))) for t in np.linspace(0.05, 0.95, 12)], mw(0.006, 0.002)) * ter * 0.35)
    cv.over('#8a6038', lines([((cx + k * bw * 0.08, base), (cx + k * tw * 0.08, top)) for k in range(-5, 6)], mw(0.008, 0.003)) * ter * 0.35)
    # the long stair up the face
    st = poly([(cx + bw * 0.18, base), (cx + bw * 0.30, base), (cx + tw * 0.12, top), (cx + tw * 0.02, top)])
    S(cv, st, vgrad('#e8c898', '#b08a5a', top, base), bv=0.004, gl=0.2, sh=0.3)
    cv.over('#8a6a44', lines([((cx - 0.2, y), (cx + 0.4, y)) for y in np.arange(top + 0.02, base, 0.02)], mw(0.006, 0.002)) * st * 0.6)
    # the white temple with its buttressed, niched walls
    S(cv, rect(cx - tw * 0.40, top - 0.15, cx + tw * 0.40, top + 0.004), vgrad('#ffffff', '#d8dce0', top - 0.15, top), bv=0.008, gl=0.5, sh=0.35)
    D(cv, union(*[rect(x - 0.008, top - 0.13, x + 0.008, top - 0.01) for x in np.linspace(cx - tw * 0.34, cx + tw * 0.34, 9)]), '#b8bcc4', depth=-1)
    D(cv, rect(cx - 0.03, top - 0.08, cx + 0.03, top), '#3a3a40', depth=-1)
    cv.glow(rect(cx - tw * 0.4, top - 0.15, cx + tw * 0.4, top), '#ffffff', 0.04, 0.35)


@building(ERA, 'workshop')
def hz_votive_statue_workshop(cv):
    S(cv, rect(XL, 0.80, XR, 0.86), '#8a5a34', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(XL, 0.86, XR, 1.03), '#5a3a22', bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    G = '#e8e2d0'
    cx, b = 0.44, 0.80
    # a Tell Asmar worshipper: flared fringed skirt, clasped hands, huge inlaid eyes, black beard
    S(cv, rect(cx - 0.10, b - 0.04, cx + 0.10, b), '#c8c0b0', bv=0.006, gl=0.2, sh=0.3)
    skirt = poly([(cx - 0.13, b - 0.04), (cx + 0.13, b - 0.04), (cx + 0.08, b - 0.30), (cx - 0.08, b - 0.30)])
    S(cv, skirt, vgrad(G, darken(G, 0.2), b - 0.3, b), bv=0.012, gl=0.3, sh=0.35)
    cv.over('#8a8474', lines([((cx - 0.125 + 0.02 * k, b - 0.04), (cx - 0.12 + 0.02 * k, b - 0.08)) for k in range(13)], mw(0.006, 0.002)) * skirt * 0.6)
    S(cv, poly([(cx - 0.08, b - 0.30), (cx + 0.08, b - 0.30), (cx + 0.10, b - 0.48), (cx - 0.10, b - 0.48)]), vgrad(G, darken(G, 0.12), b - 0.5, b - 0.3), bv=0.012, gl=0.3, sh=0.3)
    S(cv, union(ell(cx - 0.05, b - 0.40, 0.04, 0.05), ell(cx + 0.05, b - 0.40, 0.04, 0.05), ell(cx, b - 0.38, 0.04, 0.035)), darken(G, 0.06), bv=0.01, gl=0.3, sh=0.2)
    S(cv, poly([(cx - 0.07, b - 0.54), (cx + 0.07, b - 0.54), (cx + 0.05, b - 0.44), (cx, b - 0.40), (cx - 0.05, b - 0.44)]), '#1e1a1a', bv=0.008, gl=0.4, sh=0.2)   # beard
    cv.over('#4a4444', lines([((cx + k * 0.02, b - 0.53), (cx + k * 0.018, b - 0.45)) for k in (-2, -1, 0, 1, 2)], mw(0.005, 0.002)) * 0.6)
    S(cv, ell(cx, b - 0.60, 0.075, 0.085), G, bv=0.014, gl=0.3, sh=0.25)
    S(cv, ell(cx, b - 0.66, 0.08, 0.05) * band(-9, b - 0.64), '#1e1a1a', bv=0.006, gl=0.4, sh=0)
    for k in (-1, 1):
        S(cv, ell(cx + k * 0.032, b - 0.60, 0.028, 0.022), '#f8f6ee', bv=0.004, gl=0.4, sh=0, ol=0.6)
        S(cv, ell(cx + k * 0.032, b - 0.60, 0.015, 0.016), '#14121a', bv=0.003, gl=0.6, sh=0, ol=0.3)
    # chisels and a mallet on the bench
    for (x0, x1, y) in ((0.66, 0.90, 0.79), (0.70, 0.92, 0.765)):
        S(cv, line([(x0, y), (x1, y - 0.02)], mw(0.018, 0.007)), '#c87a48', bv=0.004, gl=0.7, sh=0.3)
    S(cv, union(rect(0.10, 0.73, 0.20, 0.79), line([(0.20, 0.76), (0.30, 0.78)], mw(0.016, 0.006))), '#8a6a44', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#efe8d8', ells([(0.60 + 0.03 * k, 0.79, 0.008, 0.004) for k in range(4)]) * 0.8)


# ===================================================================================== Standardization
def bevel_bowl(cv, cx, base, s, col='#d8b890'):
    m = poly([(cx - s * 0.5, base - s * 0.42), (cx + s * 0.5, base - s * 0.42), (cx + s * 0.18, base), (cx - s * 0.18, base)])
    S(cv, m, hgrad(lighten(col, 0.12), darken(col, 0.25), cx - s * 0.5, cx + s * 0.5), bv=s * 0.05, gl=0.15, sh=0.35)
    tex(cv, m, 0.2, 60)
    S(cv, poly([(cx - s * 0.52, base - s * 0.42), (cx + s * 0.52, base - s * 0.42), (cx + s * 0.46, base - s * 0.34), (cx - s * 0.46, base - s * 0.34)]), lighten(col, 0.08), bv=s * 0.02, gl=0.2, sh=0.0)
    return m


@building(ERA, 'town', tod='day', ground='#b8a070')
def hz_ration_bowl_workshop(cv):
    S(cv, rect(XL, 0.40, XR, 0.66), vgrad(lighten(MUDB, 0.08), darken(MUDB, 0.12), 0.40, 0.66), bv=0.006, gl=0.15, sh=0.3)
    mud(cv, rect(XL, 0.40, XR, 0.66), 0.2)
    D(cv, rect(0.66, 0.48, 0.80, 0.66), '#2e1c12', depth=-1)
    cv.over(vgrad('#c8aa78', '#9a7a4a', 0.66, 1.0), band(0.66, 1.03))
    # a tall stack of identical bowls
    for i in range(8):
        bevel_bowl(cv, 0.30, 0.92 - i * 0.055, 0.30)
    for (x, b) in ((0.08, 0.94), (0.52, 0.95)):
        bevel_bowl(cv, x, b, 0.22)
    # the mould: a cone pressed into a clay block
    S(cv, rect(0.56, 0.74, 0.76, 0.86), vgrad('#a8845a', '#6a4a2e', 0.74, 0.86), bv=0.01, gl=0.2, sh=0.4)
    D(cv, poly([(0.59, 0.745), (0.73, 0.745), (0.69, 0.80), (0.63, 0.80)]), '#4a3020', depth=-1)
    # a sack of barley spilling
    sack(cv, 0.86, 0.95, 0.28, col='#c8b48a')
    rng = cv.rng
    cv.over('#e8c060', ells([(0.66 + 0.14 * rng.random(), 0.92 + 0.05 * rng.random(), 0.008, 0.005) for _ in range(30)]))


# ===================================================================================== Lead Working
@building(ERA, 'workshop')
def hz_cupellation_hearth(cv):
    cv.over(vgrad('#2a2420', '#14100c', 0.0, 1.0), band(-1, 2) * 0.7)
    cx, cy = 0.56, 0.66
    S(cv, ell(cx, cy, 0.36, 0.16), vgrad('#8a6a50', '#4a3424', cy - 0.16, cy + 0.16), bv=0.03, gl=0.2, sh=0.5)
    bed = ell(cx, cy - 0.01, 0.28, 0.11)
    cv.over(rgrad(cx, cy - 0.01, 0.28, '#ffcc70', '#a8300e'), bed)
    cv.glow(bed, '#ff8a2a', 0.08, 0.9)
    S(cv, ell(cx, cy - 0.02, 0.14, 0.055), vgrad('#e8e0d4', '#a8a098', cy - 0.08, cy + 0.04), bv=0.012, gl=0.3, sh=0.3)   # the cupel
    S(cv, ell(cx, cy - 0.03, 0.10, 0.035), '#ff9a40', bv=0.004, gl=0.4, sh=0, ol=0.3, depth=-1)
    S(cv, ell(cx, cy - 0.04, 0.045, 0.035), rgrad(cx - 0.015, cy - 0.055, 0.05, '#ffffff', '#8a98a8'), bv=0.014, gl=1.0, sh=0.2, ol=0.5)
    glowdot(cv, cx - 0.012, cy - 0.055, 0.008, '#ffffff', 1.0)
    # bag bellows and a clay nozzle blowing into the hearth
    S(cv, union(ell(0.16, 0.50, 0.13, 0.09), poly([(0.24, 0.46), (0.34, 0.54), (0.32, 0.58), (0.22, 0.56)])), vgrad('#a87a4a', '#5a3a1e', 0.40, 0.60), bv=0.03, gl=0.35, sh=0.4)
    cv.over('#4a2e18', lines([((0.06, 0.46), (0.26, 0.50)), ((0.07, 0.53), (0.24, 0.55))], mw(0.008, 0.003)) * 0.5)
    S(cv, line([(0.32, 0.56), (0.40, 0.62)], mw(0.04, 0.015)), '#b8784a', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(0.04, 0.40, 0.28, 0.42), '#7a5a34', bv=0.004, gl=0.3, sh=0.3)
    cv.over('#c8c0b8', blur(ell(0.56, 0.42, 0.10, 0.06), 0.04) * 0.25)


# ===================================================================================== Negotiation
def cylinder_seal(cv, x, y, L, r, ang=0, col='#3a3a48'):
    m = rot(union(rect(x - L / 2, y - r, x + L / 2, y + r), ell(x + L / 2, y, r * 0.35, r)), ang, x, y)
    S(cv, m, vgrad(lighten(col, 0.3), darken(col, 0.2), y - r, y + r), bv=r * 0.4, gl=0.7, sh=0.4)
    cv.over(lighten(col, 0.4), rot(lines([((x - L / 2 + L * t, y - r * 0.7), (x - L / 2 + L * t, y + r * 0.7)) for t in np.linspace(0.1, 0.9, 7)], mw(0.006, 0.002)), ang, x, y) * m * 0.4)


def _karum_splash(cv):
    """The splash: the merchants' quarter at the foot of the mound of Kanesh, a caravan arriving, Erciyes beyond."""
    rng = cv.rng
    sky_band(cv, '#6a98c8', '#e8e4d8', 0.0, 0.52)
    KS.volcano(cv, 1.09, 0.52, 0.20, 0.80, '#8a90a8', seed=5, crater=0.06, haze=0.6, hazec='#dcdcd6')
    KS.volcano(cv, 0.86, 0.52, 0.405, 1.02, '#868ca6', snow=0.300, seed=12, crater=0.045, hollow=1.30, haze=0.45, hazec='#dcdcd6')
    cv.over(vgrad('#b8a070', '#8a7448', 0.50, 1.0), band(0.50, 1.03))
    # the great mound crowned by the palace
    mo_ = poly(KS.crest([(XL, 0.40), (-0.24, 0.345), (-0.17, 0.318), (0.05, 0.312), (0.30, 0.316), (0.37, 0.355), (0.44, 0.440), (0.56, 0.555)], 4, rough=0.08) + [(XL, 0.57)])
    S(cv, mo_, vgrad('#c4a878', '#8a6e4a', 0.30, 0.56), bv=0.006, gl=0.05, sh=0.3, ol=0.35)
    KS.rock_face(cv, mo_, 4, a=0.9, ribs=1.2)
    cv.over('#8a9a58', mo_ * np.clip(KS.samp(KS.tile(1.2, 66), XN * 1.6, YN * 3.0) * 0.6 - 0.3, 0, 0.5))
    wl_ = '#dcc49c'                                                       # the palace on its summit: a walled front with towers, flat-roofed storeys behind
    S(cv, rect(-0.06, 0.190, 0.20, 0.300), vgrad(lighten(wl_, 0.05), darken(wl_, 0.2), 0.19, 0.30), bv=0.005, gl=0.15, sh=0.3)
    S(cv, rect(0.00, 0.150, 0.13, 0.196), vgrad(lighten(wl_, 0.08), darken(wl_, 0.15), 0.15, 0.20), bv=0.004, gl=0.15, sh=0.25)
    D(cv, union(*[rect(x, 0.206, x + 0.010, 0.226) for x in np.arange(-0.045, 0.19, 0.027)] + [rect(x, 0.164, x + 0.010, 0.182) for x in np.arange(0.012, 0.12, 0.027)]), '#3a2a1e', depth=-1)
    S(cv, rect(-0.16, 0.246, 0.30, 0.326), vgrad(wl_, darken(wl_, 0.28), 0.246, 0.326), bv=0.005, gl=0.15, sh=0.35)
    for x in (-0.16, -0.045, 0.035, 0.105, 0.185, 0.30):
        S(cv, rect(x - 0.020, 0.226, x + 0.020, 0.330), vgrad(lighten(wl_, 0.06), darken(wl_, 0.25), 0.226, 0.33), bv=0.005, gl=0.15, sh=0.35)
        S(cv, rects([(x - 0.021 + j * 0.0165, 0.214, x - 0.021 + j * 0.0165 + 0.009, 0.230) for j in range(3)]), wl_, bv=0.002, sh=0.1, ol=0.4)
    D(cv, union(rect(0.056, 0.276, 0.084, 0.326), ell(0.070, 0.276, 0.014, 0.012)), '#2e2016', depth=-1)
    # the walled lower town of flat-roofed merchant houses
    rng2 = np.random.default_rng(11)
    for (yb, x, dx) in ((0.53, 0.04, 0.0), (0.57, 0.10, 0.0)):
        while x < XR:
            w = 0.10 + 0.06 * rng2.random()
            h = 0.06 + 0.06 * rng2.random()
            flat_house(cv, x, x + w, yb, h, col=mix('#d8c098', '#b08e64', rng2.random()), depth=0.025, door=rng2.random() < 0.5)
            x += w + 0.035
    S(cv, rect(0.04, 0.58, XR, 0.64), vgrad('#c8a878', '#9a7a50', 0.58, 0.64), bv=0.006, gl=0.15, sh=0.35)
    S(cv, union(rect(0.26, 0.54, 0.31, 0.64), rect(0.39, 0.54, 0.44, 0.64)), '#b8946a', bv=0.006, gl=0.2, sh=0.35)
    D(cv, rect(0.31, 0.57, 0.39, 0.64), '#2a1e14', depth=-1)
    # the caravan coming in through the gate
    for (x, b, s) in ((0.48, 0.78, 0.16), (0.66, 0.84, 0.18), (0.86, 0.90, 0.20)):
        donkey(cv, x, b, s, d=-1)
    figure(cv, 1.06, 0.94, 0.22, d=-1, pose='walk', coat='#a8503a', robe='#a8503a', skin=SKINS[2], hat='hair', weapon_='staff')
    # scribes in a courtyard rolling seals over clay envelopes
    S(cv, rect(-0.26, 0.82, 0.32, 0.86), '#a88a60', bv=0.004, gl=0.2, sh=0.3)
    for (x, d) in ((-0.16, 1), (0.04, 1), (0.22, -1)):
        P = figure(cv, x, 0.96, 0.22, d=d, pose='sit', coat='#e8dcc0', robe='#e8dcc0', skin=SKINS[2], hat='hair')
    for (x, y) in ((-0.08, 0.80), (0.12, 0.80)):
        tablet(cv, x, y, 0.06, 0.05, col='#c8a070', rows=2)
        cylinder_seal(cv, x + 0.04, y - 0.01, 0.03, 0.01)


@wonder(ERA, 'steppe', tod='day', horizon=0.54, people='none', clouds=0.2)
def hz_karum_of_kanesh(cv):
    if not ICON:
        _karum_splash(cv)
        return
    KS.volcano(cv, 0.73, 0.54, 0.37, 0.84, '#868ca6', snow=0.33, seed=12, crater=0.05, hollow=1.25, haze=0.35, hazec='#dcdcd6')
    donkey(cv, 0.60, 0.70, 0.52, d=-1)
    # the tablet in its sealed clay envelope, the seal beside it
    S(cv, rect(-0.02, 0.76, 1.02, 1.03), vgrad('#8a6a44', '#5a4028', 0.76, 1.0), bv=0.006, gl=0.2, sh=0.3)
    env = rrect(0.10, 0.62, 0.56, 0.94, 0.05)
    S(cv, env, vgrad('#d8b080', '#9a7044', 0.62, 0.94), bv=0.03, gl=0.25, sh=0.5)
    band_ = rect(0.12, 0.70, 0.54, 0.79)
    cv.over('#8a6034', band_ * 0.35)
    figs = union(*[union(ell(x, 0.725, 0.009, 0.01), rect(x - 0.008, 0.735, x + 0.008, 0.77)) for x in np.arange(0.15, 0.54, 0.045)])
    cv.over('#6a4626', figs * 0.8)
    cv.over('#7a5430', lines([((x, 0.84), (x + 0.03, 0.84)) for x in np.arange(0.15, 0.50, 0.05)] + [((x, 0.88), (x + 0.025, 0.88)) for x in np.arange(0.17, 0.50, 0.045)], mw(0.008, 0.003)) * 0.7)
    cylinder_seal(cv, 0.74, 0.90, 0.18, 0.045, ang=-8, col='#2a3a6a')


# ===================================================================================== Pulley
def pulley_block(cv, x, y, s, n=3):
    S(cv, rrect(x - s * 0.5, y - s * 0.6, x + s * 0.5, y + s * 0.6, s * 0.2), '#7a5030', bv=s * 0.1, gl=0.35, sh=0.3)
    for i in range(n):
        D(cv, ell(x, y - s * 0.4 + s * 0.4 * i, s * 0.16, s * 0.16), '#c8a070')


@building(ERA, 'country', tod='day', ground='#a89a6a')
def hz_hoisting_yard(cv):
    # the half-built wall
    wall = poly([(0.50, 0.92), (0.50, 0.58), (0.62, 0.58), (0.62, 0.52), (0.80, 0.52), (0.80, 0.46), (1.02, 0.46), (1.02, 0.92)])
    S(cv, wall, vgrad('#e0d0ac', '#a89878', 0.46, 0.92), bv=0.008, gl=0.2, sh=0.4)
    courses(cv, wall, 0.52, 0.92, 0.06, '#7a6a50', a=0.55, w=mw(0.006, 0.002), x0=0.50, x1=1.02)
    # the shear legs, leaning over the wall
    top = (0.60, 0.12)
    for foot in ((0.30, 0.92), (0.44, 0.92)):
        S(cv, line([foot, top], mw(0.03, 0.012)), '#7a5030', bv=0.006, gl=0.35, sh=0.4)
    thin(cv, line([top, (0.06, 0.70)], mw(0.008, 0.003)), '#c8b080', sh=0.1)          # back stay
    pulley_block(cv, top[0] + 0.01, top[1] + 0.04, 0.05)
    # the block hanging from the tackle, about to be set on the wall
    bx, by = 0.68, 0.44
    thin(cv, lines([((top[0] + 0.01, top[1] + 0.07), (bx, by - 0.08)), ((top[0] + 0.02, top[1] + 0.07), (bx + 0.01, by - 0.08))], mw(0.008, 0.003)), '#d8c090', sh=0.1)
    pulley_block(cv, bx, by - 0.10, 0.045)
    thin(cv, lines([((bx, by - 0.07), (bx - 0.06, by - 0.02)), ((bx, by - 0.07), (bx + 0.06, by - 0.02))], mw(0.008, 0.003)), '#d8c090', sh=0.1)
    S(cv, rect(bx - 0.08, by - 0.02, bx + 0.08, by + 0.07), vgrad('#efe4c8', '#b8a888', by - 0.02, by + 0.07), bv=0.008, gl=0.3, sh=0.45)
    # the haul rope down to the crew
    thin(cv, line([(top[0] - 0.005, top[1] + 0.07), (0.22, 0.74)], mw(0.008, 0.003)), '#d8c090', sh=0.1)
    for (x, c) in ((0.16, '#a8503a'), (0.27, '#e8dcc0'), (0.38, '#5a6a8a')):
        figure(cv, x + 0.02 * (x > 0.2), 0.95, 0.26, d=1, pose=HAUL, coat=c, legs=SKINS[3], skin=SKINS[3], hat='hair')
    thin(cv, line([(0.10, 0.80), (0.40, 0.70)], mw(0.008, 0.003)), '#d8c090', sh=0.1)


@building(ERA, 'town', tod='day', ground='#b8a478')
def hz_draw_well(cv):
    for (x0, x1, h) in ((0.02, 0.26, 0.16), (0.72, 0.98, 0.18)):
        flat_house(cv, x0, x1, 0.58, h, col='#d8c098', depth=0.03)
    cx, top, base, rx, ry = 0.48, 0.66, 0.92, 0.28, 0.07
    body = union(rect(cx - rx, top, cx + rx, base), ell(cx, base, rx, ry) * band(base, 9))
    S(cv, body, hgrad('#c8bca4', '#7a6e5a', cx - rx, cx + rx), bv=0.012, gl=0.2, sh=0.45)
    fitted = []
    for i, y in enumerate(np.arange(top + 0.04, base + 0.05, 0.05)):
        fitted.append(((cx - rx, y), (cx + rx, y)))
        for x in np.arange(cx - rx + (0.04 if i % 2 else 0.0), cx + rx, 0.08):
            fitted.append(((x, y - 0.05), (x, y)))
    cv.over('#4a4234', lines(fitted, mw(0.006, 0.002)) * body * 0.5)
    S(cv, ell(cx, top, rx, ry), '#a89c84', bv=0.008, gl=0.3, sh=0.2)
    D(cv, ell(cx, top + 0.005, rx * 0.78, ry * 0.65), '#1a1612', depth=-1)
    # the wooden frame, the wheel, the rope and the bucket
    for x in (cx - rx * 0.85, cx + rx * 0.85):
        S(cv, rect(x - 0.016, 0.22, x + 0.016, top + 0.01), '#7a5030', bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(cx - rx - 0.02, 0.19, cx + rx + 0.02, 0.23), '#6a4428', bv=0.006, gl=0.3, sh=0.35)
    S(cv, ring(cx, 0.30, 0.055, 0.055, mw(0.02, 0.008)), '#8a5a30', bv=0.005, gl=0.4, sh=0.3)
    thin(cv, lines([((cx, 0.30), (cx + 0.055 * math.cos(a), 0.30 + 0.055 * math.sin(a))) for a in np.linspace(0, math.pi * 2, 7)[:-1]], mw(0.008, 0.003)), '#6a4428', sh=0.1)
    thin(cv, line([(cx, 0.23), (cx, 0.245)], mw(0.014, 0.005)), '#6a4428', sh=0.1)
    thin(cv, line([(cx + 0.055, 0.30), (cx + 0.055, 0.50)], mw(0.008, 0.003)), '#d8c090', sh=0.1)
    thin(cv, line([(cx - 0.055, 0.30), (cx - 0.12, 0.60)], mw(0.008, 0.003)), '#d8c090', sh=0.1)
    S(cv, poly([(cx + 0.02, 0.50), (cx + 0.09, 0.50), (cx + 0.08, 0.58), (cx + 0.03, 0.58)]), vgrad('#a87a4a', '#6a4428', 0.5, 0.58), bv=0.008, gl=0.3, sh=0.35)
    D(cv, rect(cx + 0.02, 0.515, cx + 0.09, 0.525), '#4a2e18')
    cv.over('#8ac0e0', ells([(cx + 0.055, 0.60, 0.006, 0.01), (cx + 0.05, 0.63, 0.005, 0.008)]) * 0.8)


# ===================================================================================== Folk Medicine
@building(ERA, 'meadow', tod='dawn', ground='#6a9a48')
def hz_healing_well(cv):
    crown = tree_spread(cv, 0.40, 0.78, 0.86, 0.90, col='#3a6a2a', trunk='#5a4028')
    # strips of cloth tied to the low branches
    rng = cv.rng
    cols = ('#c8382a', '#f2ece0', '#2a5ab0', '#e8b040', '#8a3a8a', '#f2ece0')
    br = [((0.40, 0.40), (0.10, 0.48)), ((0.40, 0.42), (0.74, 0.47))]
    for (a, b) in br:
        S(cv, line([a, b], mw(0.02, 0.008)), '#5a4028', bv=0.004, gl=0.2, sh=0.3)
        for i, t in enumerate(np.linspace(0.15, 0.95, 6)):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            L = 0.08 + 0.05 * rng.random()
            S(cv, poly([(x - 0.01, y), (x + 0.01, y), (x + 0.012 + 0.01 * math.sin(i), y + L), (x - 0.006 + 0.01 * math.sin(i), y + L)]), cols[(i + int(a[0] * 10)) % len(cols)], bv=0.003, gl=0.3, sh=0.2, ol=0.4)
    # the stone-lined spring
    cx, cy = 0.62, 0.86
    S(cv, ell(cx, cy, 0.26, 0.08), '#9a9284', bv=0.01, gl=0.3, sh=0.4)
    rocks(cv, [(cx + 0.24 * math.cos(a), cy + 0.075 * math.sin(a), 0.03) for a in np.linspace(math.pi, 2 * math.pi, 7)], col='#a8a090')
    wm = ell(cx, cy + 0.005, 0.19, 0.05)
    S(cv, wm, vgrad('#9ad0e0', '#2a7a9a', cy - 0.05, cy + 0.05), bv=0.006, gl=0.7, sh=0.0, ol=0.4, depth=-1)
    cv.add('#ffffff', ring(cx, cy + 0.005, 0.06, 0.016, mw(0.006, 0.002)) * 0.5)
    rocks(cv, [(cx + 0.24 * math.cos(a), cy + 0.075 * math.sin(a), 0.032) for a in np.linspace(0.15, math.pi - 0.15, 5)], col='#b8b0a0')


# ===================================================================================== Fire-Setting
def _orme_splash(cv):
    """The splash: the grassy limestone headland over a grey sea, tunnel mouths and pits, miners with baskets of green
    ore, others crushing ore with round hammer stones, smoke from a smelting fire drifting over the bay."""
    rng = cv.rng
    sky_band(cv, '#8a98a8', '#dce2e6', 0.0, 0.50)
    K.sea(cv, '#5a6a78', horizon=0.48)
    head = poly([(XL, 1.03), (XL, 0.30), (-0.10, 0.22), (0.30, 0.20), (0.70, 0.28), (0.96, 0.42), (1.08, 0.60), (1.10, 1.03)])
    S(cv, head, vgrad('#b8b8b0', '#7a7a74', 0.2, 1.0), bv=0.02, gl=0.15, sh=0.3)
    tex(cv, head, 0.25, 40)
    S(cv, union(poly([(XL, 0.32), (-0.10, 0.20), (0.30, 0.18), (0.70, 0.26), (0.96, 0.40), (0.90, 0.44), (0.66, 0.34), (0.30, 0.27), (-0.10, 0.29), (XL, 0.38)])), vgrad('#7a9a4a', '#5a7a34', 0.18, 0.44), bv=0.01, gl=0.15, sh=0.2)
    cv.over('#3a8a5a', lines([((x, 0.40 + 0.2 * rng.random()), (x + 0.05, 0.46 + 0.25 * rng.random())) for x in np.arange(XL, 1.0, 0.09)], 0.004) * head * 0.6)
    for (x, y, r) in ((-0.10, 0.52, 0.07), (0.22, 0.48, 0.09), (0.60, 0.56, 0.08), (0.86, 0.66, 0.06)):
        S(cv, blobm(x, y, r, r * 0.75, rng, 0.3, 9), '#14120e', bv=0.0, gl=0.0, sh=0.0, ol=0.5, depth=-1)
        S(cv, ring(x, y + r * 0.05, r * 1.25, r, 0.012) * band(-9, y + r * 0.4), '#d8d8d0', bv=0.004, gl=0.2, sh=0.0, ol=0.2)
        cv.glow(ell(x, y + r * 0.3, r * 0.3, r * 0.2), '#ffb060', 0.02, 0.5)
    S(cv, rect(XL, 0.86, 1.10, 1.03), vgrad('#a8a49a', '#7a766c', 0.86, 1.0), bv=0.006, gl=0.1, sh=0.3)
    # miners carrying baskets of ore out of the tunnels
    for (x, b, d) in ((0.04, 0.92, 1), (0.34, 0.90, 1), (0.74, 0.92, -1)):
        P = figure(cv, x, b, 0.20, d=d, pose=CARRY_HEAD, coat='#8a6a4a', legs='#6a5040', skin=SKINS[1], hat='hair')
        hx, hy = P['h']
        basket_load(cv, hx, hy - 0.03, 0.08)
    for (x, d) in ((0.50, 1), (0.98, -1)):
        figure(cv, x, 0.98, 0.20, d=d, pose='kneel', coat='#6a5a4a', legs='#5a4a3a', skin=SKINS[1], hat='hair')
        rocks(cv, [(x + d * 0.07, 0.97, 0.025)], col='#8a8a84')
        S(cv, ell(x + d * 0.06, 0.92, 0.02, 0.018), '#a8a49a', bv=0.006, gl=0.4, sh=0.2)
        cv.over('#3a9a5a', ells([(x + d * 0.07 + 0.02 * k, 0.975, 0.008, 0.005) for k in (-1, 0, 1)]))
    # the smelting fire on the shore, smoke drifting over the bay
    S(cv, union(ell(1.16, 0.78, 0.05, 0.05) * band(-9, 0.80), rect(1.11, 0.78, 1.21, 0.86)), '#8a6a50', bv=0.01, gl=0.2, sh=0.35)
    cv.glow(ell(1.16, 0.76, 0.03, 0.02), '#ff8a2a', 0.05, 0.9)
    smoke(cv, 1.12, 0.66, 0.08, n=5, col='#c8c4be', a=0.55, drift=(-0.06, -0.04))


@wonder(ERA, 'coast', tod='day', horizon=0.48, people='none', clouds=0.3, splash=None)
def hz_great_orme_mines(cv):
    if not ICON:
        _orme_splash(cv)
        return
    cv.over(vgrad('#6a6458', '#2a2620', 0.0, 1.0), band(-1, 2))
    rock = band(-1, 2)
    tex(cv, rock, 0.3, 24)
    rng = cv.rng
    vein = Z()
    for _ in range(10):
        x, y = rng.random(), rng.random()
        vein = union(vein, curve([(x - 0.2, y), (x, y + 0.05 * (rng.random() - 0.5)), (x + 0.2, y + 0.08 * (rng.random() - 0.5))], mw(0.018, 0.006)))
    cv.over('#3aa86a', vein * 0.7)
    # the tunnel narrowing into darkness
    for k, (rx, ry, c) in enumerate(((0.34, 0.40, '#3a342c'), (0.26, 0.31, '#241f1a'), (0.17, 0.22, '#15120e'), (0.09, 0.13, '#0a0806'))):
        cv.over(c, ell(0.50, 0.50 + k * 0.02, rx, ry))
    S(cv, ring(0.50, 0.50, 0.34, 0.40, mw(0.03, 0.012)), '#5a5248', bv=0.01, gl=0.3, sh=0.3)
    lightpool(cv, 0.24, 0.58, 0.35, '#ffb060', 0.5)
    cv.over('#4ac07a', vein * ell(0.24, 0.58, 0.3, 0.3) * 0.5)
    # the tallow lamp on a ledge
    S(cv, rect(0.06, 0.62, 0.32, 0.66), '#7a7064', bv=0.006, gl=0.3, sh=0.35)
    lamp_lit(cv, 0.17, 0.61, 0.08, col='#a89a84')
    # a bone pick and a round hammer stone on the floor
    S(cv, rect(-0.02, 0.86, 1.02, 1.03), vgrad('#5a5248', '#3a342c', 0.86, 1.0), bv=0.006, gl=0.2, sh=0.3)
    S(cv, taper(bez3((0.28, 0.92), (0.40, 0.82), (0.56, 0.80), (0.70, 0.86), 18), mw(0.04, 0.015), mw(0.014, 0.006)), '#ece2c8', bv=0.01, gl=0.4, sh=0.4)
    S(cv, ell(0.82, 0.88, 0.09, 0.07), vgrad('#a8a094', '#5a544a', 0.81, 0.95), bv=0.03, gl=0.35, sh=0.45)
    D(cv, rect(0.74, 0.865, 0.90, 0.88), '#4a4238')
    basket_load(cv, 0.12, 0.92, 0.16)


# ===================================================================================== Falconry
def block_perch(cv, x, base, s):
    thin(cv, line([(x, base), (x, base - s * 0.5)], mw(0.012, 0.004)), '#5a4a3a', sh=0.2)
    S(cv, union(rect(x - s * 0.22, base - s * 0.75, x + s * 0.22, base - s * 0.5), ell(x, base - s * 0.75, s * 0.22, s * 0.07)), vgrad('#a88a64', '#6a5038', base - s * 0.8, base - s * 0.5), bv=s * 0.05, gl=0.3, sh=0.35)
    return base - s * 0.78


@building(ERA, 'country', tod='day', ground='#8a9a5a')
def hz_hawk_mews(cv):
    S(cv, rect(0.04, 0.36, 0.60, 0.70), vgrad('#9a7448', '#6a4a2a', 0.36, 0.70), bv=0.008, gl=0.15, sh=0.4)
    cv.over('#4a3018', lines([((x, 0.36), (x, 0.70)) for x in np.arange(0.06, 0.60, 0.04)], mw(0.006, 0.002)) * 0.5)
    S(cv, poly([(0.0, 0.38), (0.10, 0.24), (0.54, 0.24), (0.64, 0.38)]), vgrad('#b8a070', '#7a6440', 0.24, 0.38), bv=0.012, gl=0.2, sh=0.4)
    for (a, b) in ((0.10, 0.24), (0.36, 0.52)):
        D(cv, rect(a, 0.44, b, 0.56), '#1e140c', depth=-1)
        cv.over('#9a7448', lines([((x, 0.44), (x, 0.56)) for x in np.arange(a + 0.015, b, 0.025)], mw(0.01, 0.004)) * 0.95)
    sand = poly([(-0.02, 0.70), (1.02, 0.62), (1.02, 1.03), (-0.02, 1.03)])
    cv.over(vgrad('#e8d4a0', '#c8b080', 0.62, 1.0), sand)
    tex(cv, sand, 0.1, 50)
    for (x, b, s, c) in ((0.22, 0.96, 0.26, '#6a4a2e'), (0.52, 0.92, 0.24, '#8a6440'), (0.80, 0.88, 0.22, '#5a4a3a')):
        y = block_perch(cv, x, b, s * 0.8)
        hawk(cv, x, y, s, d=1 if x < 0.5 else -1, col=c)


def _hawk_splash(cv):
    """Splash extras: the heron and the stooping hawk, the party riding out, the mews by the gate."""
    S(cv, rect(-0.26, 0.46, -0.06, 0.72), vgrad('#9a7448', '#6a4a2a', 0.46, 0.72), bv=0.006, gl=0.15, sh=0.35)
    cv.over('#2a1a10', lines([((x, 0.52), (x, 0.62)) for x in np.arange(-0.24, -0.08, 0.025)], 0.004) * 0.8)
    S(cv, poly([(-0.28, 0.47), (-0.22, 0.40), (-0.10, 0.40), (-0.04, 0.47)]), '#a8905e', bv=0.006, gl=0.2, sh=0.3)
    for (x, b, s, c) in ((1.02, 0.90, 0.36, '#e8e0d0'), (1.18, 0.86, 0.30, '#5a3a24')):
        mounted(cv, x, b, s, mount='horse', d=1, mcol=c, coat='#3a5a8a', legs='#3a3a40', head='hair', saddlecloth='#a8281e')
    hx, hy = 0.92, 0.12
    S(cv, union(ell(hx, hy, 0.04, 0.012), poly([(hx - 0.02, hy), (hx - 0.08, hy - 0.05), (hx + 0.0, hy - 0.006)]), poly([(hx + 0.01, hy), (hx + 0.06, hy - 0.04), (hx + 0.03, hy - 0.004)]),
                line([(hx + 0.035, hy), (hx + 0.07, hy - 0.02)], 0.004)), '#a8b0b8', bv=0.003, gl=0.3, sh=0.0)
    S(cv, union(rot(ell(0.82, 0.05, 0.025, 0.008), -40, 0.82, 0.05), poly([(0.82, 0.05), (0.78, 0.0), (0.84, 0.045)]), poly([(0.82, 0.05), (0.86, 0.0), (0.83, 0.05)])), '#5a4030', bv=0.003, gl=0.3, sh=0.0)


@wonder(ERA, 'meadow', tod='day', horizon=0.56, ground='#7aa04a', people='none', clouds=0.3, national=True, splash=_hawk_splash)
def hz_royal_hawk_house(cv):
    # the palace gate behind: mud-brick towers flanking an arched gate
    gx = 0.56 if ICON else 0.30
    for k in (-1, 1):
        S(cv, rect(gx + k * 0.20 - 0.09, 0.16, gx + k * 0.20 + 0.09, 0.62), vgrad('#d8b888', '#9a7448', 0.16, 0.62), bv=0.008, gl=0.2, sh=0.35)
        S(cv, union(*[union(rect(x - 0.02, 0.135, x + 0.02, 0.17), rect(x - 0.01, 0.11, x + 0.01, 0.14)) for x in (gx + k * 0.20 - 0.06, gx + k * 0.20, gx + k * 0.20 + 0.06)]), '#c8a878', bv=0.004, gl=0.2, sh=0.2)
    S(cv, rect(gx - 0.11, 0.24, gx + 0.11, 0.62), vgrad('#c8a878', '#8a6a44', 0.24, 0.62), bv=0.006, gl=0.15, sh=0.3)
    D(cv, rarch(gx, 0.38, 0.14, 0.62), '#2a1a10', depth=-1)
    cv.over('#2a5ab0', union(*[rect(gx - 0.11, y, gx + 0.11, y + 0.012) for y in (0.28,)]) * 0.9)
    # the royal falconer on horseback, hawk on the raised fist
    rx, rb, rs = (0.42, 0.96, 0.80) if ICON else (0.62, 0.94, 0.62)
    A, P = mounted(cv, rx, rb, rs, mount='horse', d=1, mcol='#7a4a28', coat='#6a2a6a', legs='#3a2a3a', head='hair', saddlecloth='#d8a838')
    sx, sy = P['n']
    hx, hy = sx + rs * 0.22, sy - rs * 0.04
    limb(cv, [P['n'], (sx + rs * 0.14, sy + rs * 0.06), (hx, hy)], rs * 0.05, '#6a2a6a')
    S(cv, ell(hx, hy, rs * 0.04, rs * 0.035), '#c8a070', bv=0.004, gl=0.4, sh=0.2)
    hawk(cv, hx, hy - rs * 0.02, rs * 0.34, d=1, col='#6a4a2e')


# ===================================================================================== Abacus
def counting_board(cv, x0, y0, x1, y1, persp=0.10, counters=True):
    """A marble counting table seen from above and in front: ruled lines and crosses, bronze counters on the lines."""
    top = poly([(x0 + persp, y0), (x1 - persp, y0), (x1, y1), (x0, y1)])
    S(cv, top, vgrad('#ffffff', '#d8d6dc', y0, y1), bv=0.01, gl=0.4, sh=0.45)
    S(cv, poly([(x0, y1), (x1, y1), (x1, y1 + 0.05), (x0, y1 + 0.05)]), vgrad('#c8c6cc', '#8a8890', y1, y1 + 0.05), bv=0.006, gl=0.2, sh=0.4)
    n = 8
    segs = []
    pts = []
    for i in range(n):
        t = (i + 0.5) / n
        xa, xb = x0 + persp + (x1 - x0 - 2 * persp) * t, x0 + (x1 - x0) * t
        ya, yb = y0 + (y1 - y0) * 0.1, y1 - (y1 - y0) * 0.08
        segs.append(((xa, ya), (xb, yb)))
        if counters:
            for k in range(1 + (i * 3) % 4):
                u = 0.25 + 0.15 * k
                pts.append((xa + (xb - xa) * u, ya + (yb - ya) * u))
    ym = y0 + (y1 - y0) * 0.55
    segs.append(((x0 + persp * 0.45, ym), (x1 - persp * 0.45, ym)))
    for i in (1, 4, 7):
        t = (i + 0.5) / n
        x = x0 + persp * 0.45 + (x1 - x0 - persp * 0.9) * t
        segs += [((x - 0.012, ym - 0.012), (x + 0.012, ym + 0.012)), ((x - 0.012, ym + 0.012), (x + 0.012, ym - 0.012))]
    cv.over('#6a6a78', lines(segs, mw(0.006, 0.002)) * top * 0.7)
    if counters:
        r = (x1 - x0) * 0.022
        S(cv, ells([(x, y, r, r * 0.7) for (x, y) in pts]), '#c8883a', bv=r * 0.4, gl=0.8, sh=0.35, ol=0.5)
    return top


def wax_tablet(cv, x, y, w, h, ang=0):
    S(cv, rot(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), ang, x, y), '#8a5a2a', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rot(rect(x - w * 0.42, y - h * 0.38, x + w * 0.42, y + h * 0.38), ang, x, y), '#3a2a18', bv=0.004, gl=0.3, sh=0, depth=-1)
    cv.over('#c8a868', rot(lines([((x - w * 0.36, y - h * 0.2 + h * 0.13 * k), (x + w * 0.3, y - h * 0.2 + h * 0.13 * k)) for k in range(4)], mw(0.005, 0.002)), ang, x, y) * 0.6)


def _counting_hall(cv):
    """The splash: a columned treasury hall, the treasurer at the marble counting table, tribute bearers and scribes."""
    cv.over(vgrad('#d8c8a8', '#9a8a6a', 0.0, 0.72), band(-1, 0.72))
    cv.over(vgrad('#b8a888', '#7a6a50', 0.72, 1.0), band(0.72, 1.03))
    for x in np.arange(XL + 0.06, XR, 0.22):
        S(cv, rect(x - 0.03, 0.10, x + 0.03, 0.72), hgrad('#efe6d2', '#a89a7c', x - 0.03, x + 0.03), bv=0.01, gl=0.3, sh=0.35)
        cv.over('#9a8a6c', lines([((x + k * 0.01, 0.16), (x + k * 0.01, 0.70)) for k in (-2, -1, 0, 1, 2)], 0.002) * 0.5)
        S(cv, union(ell(x - 0.045, 0.09, 0.035, 0.03), ell(x + 0.045, 0.09, 0.035, 0.03), rect(x - 0.05, 0.08, x + 0.05, 0.11)), '#c8b48a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(XL, 0.0, XR, 0.07), '#6a4a2a', bv=0.006, gl=0.2, sh=0.4)
    D(cv, rect(XL, 0.40, XR, 0.44), '#5a3a6a')
    counting_board(cv, 0.12, 0.70, 0.88, 0.84, persp=0.08)
    for x in (0.18, 0.82):
        S(cv, rect(x - 0.025, 0.89, x + 0.025, 0.98), '#c8c6cc', bv=0.006, gl=0.3, sh=0.35)
    P = figure(cv, 0.50, 0.70, 0.36, d=1, pose='offer', coat='#5a2a6a', robe='#5a2a6a', skin=SKINS[2], hat='hair')
    for (x, b) in ((-0.10, 0.96), (-0.20, 0.98)):
        figure(cv, x, b, 0.28, d=1, pose=CARRY_HEAD, coat='#c8a878', robe='#c8a878', skin=SKINS[2], hat='hair')
        sack(cv, x + 0.01, b - 0.28, 0.10, col='#d8d0c0')
    for x in (1.06, 1.18):
        figure(cv, x, 0.98, 0.26, d=-1, pose='sit', coat='#e8dcc0', robe='#e8dcc0', skin=SKINS[2], hat='hair')
    wax_tablet(cv, 1.04, 0.78, 0.07, 0.05, ang=10)


@wonder(ERA, 'interior', people='none', national=True, horizon=0.72)
def hz_royal_counting_table(cv):
    if not ICON:
        _counting_hall(cv)
        return
    cv.over(vgrad('#4a3a5a', '#2a2032', 0.0, 1.0), band(-1, 2))
    lightpool(cv, 0.5, 0.4, 0.7, '#ffe0b0', 0.25)
    counting_board(cv, 0.04, 0.34, 0.96, 0.82, persp=0.14)
    wax_tablet(cv, 0.78, 0.86, 0.26, 0.14, ang=6)
    thin(cv, line([(0.64, 0.96), (0.80, 0.78)], mw(0.014, 0.005)), '#d8c8a0', sh=0.3)


# ===================================================================================== Piracy
@building(ERA, 'coast', tod='dusk', horizon=0.44, water='#3a5a7a')
def hz_raiders_beach_camp(cv):
    S(cv, poly([(0.40, 0.46), (0.60, 0.30), (0.90, 0.26), (1.05, 0.30), (1.05, 0.56), (0.40, 0.56)]), vgrad('#7a6a5a', '#4a3e34', 0.26, 0.56), bv=0.01, gl=0.15, sh=0.3)
    beach = poly([(XL, 0.62), (0.30, 0.54), (XR, 0.52), (XR, 1.03), (XL, 1.03)])
    cv.over(vgrad('#c8bca4', '#9a8e78', 0.52, 1.0), beach)
    rng = cv.rng
    cv.over('#5a5044', ells([(rng.random() * 1.1 - 0.05, 0.60 + 0.42 * rng.random(), 0.008, 0.005) for _ in range(120)]) * beach * 0.7)
    # tents and the camp fire behind
    for (x, w, c) in ((0.56, 0.16, '#b8a078'), (0.78, 0.18, '#a08a68')):
        S(cv, poly([(x - w / 2, 0.58), (x, 0.44), (x + w / 2, 0.58)]), vgrad(lighten(c, 0.1), darken(c, 0.2), 0.44, 0.58), bv=0.008, gl=0.2, sh=0.35)
        D(cv, poly([(x - 0.02, 0.58), (x, 0.50), (x + 0.02, 0.58)]), '#2a1e14', depth=-1)
    cv.glow(ell(0.92, 0.58, 0.04, 0.03), '#ff9a3a', 0.05, 1.0)
    for k in (-1, 0, 1):
        S(cv, poly([(0.92 + k * 0.02 - 0.012, 0.60), (0.92 + k * 0.015, 0.53 - 0.03 * (k == 0)), (0.92 + k * 0.02 + 0.012, 0.60)]), '#ffc048', bv=0.003, gl=0.6, sh=0, ol=0.2)
    smoke(cv, 0.93, 0.44, 0.05, n=4, col='#c8c0b8', a=0.45)
    # the two long ships drawn up on the pebbles
    bird_ship(cv, 0.42, 0.72, 0.70, d=1, hull='#4a3222', beached=0.03)
    bird_ship(cv, 0.52, 0.93, 0.86, d=1, hull='#3a2618', beached=0.04)


@building(ERA, 'town', tod='day', ground='#b8a070')
def hz_plunder_market(cv):
    S(cv, rect(XL, 0.30, XR, 0.62), vgrad('#d8c098', '#a88a60', 0.30, 0.62), bv=0.006, gl=0.15, sh=0.3)
    mud(cv, rect(XL, 0.30, XR, 0.62), 0.15)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.014, 0.24, x + 0.014, 0.70), '#6a4428', bv=0.004, sh=0.3)
    S(cv, poly([(0.0, 0.26), (1.0, 0.26), (1.04, 0.36), (-0.04, 0.36)]), '#7a6a8a', bv=0.008, gl=0.25, sh=0.35)
    # the shady dealer behind the stall, hooded
    figure(cv, 0.52, 0.84, 0.46, d=-1, pose='stand', coat='#3a3230', legs='#2a2420', skin=SKINS[2], hat='hood', hatc='#2a2422')
    S(cv, rect(0.04, 0.66, 0.96, 0.72), '#7a4a26', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(0.06, 0.72, 0.94, 0.94), vgrad('#6a4026', '#3a2414', 0.72, 0.94), bv=0.006, gl=0.2, sh=0.4)
    # the loot: bronze vessels, rolled cloth, jars
    S(cv, union(ell(0.22, 0.60, 0.10, 0.07) * band(0.58, 9), rect(0.12, 0.56, 0.32, 0.60)), vgrad('#f0b860', '#8a5020', 0.54, 0.67), bv=0.012, gl=0.85, sh=0.35)
    S(cv, union(ell(0.40, 0.62, 0.045, 0.05), rect(0.385, 0.52, 0.415, 0.58), ell(0.40, 0.52, 0.03, 0.008)), vgrad('#f0c070', '#8a5a24', 0.5, 0.67), bv=0.01, gl=0.85, sh=0.3)
    for (y, c) in ((0.635, '#2a4aa0'), (0.60, '#c8382a')):
        S(cv, rrect(0.56, y - 0.03, 0.80, y + 0.03, 0.03), c, bv=0.01, gl=0.3, sh=0.3)
        S(cv, ell(0.80, y, 0.018, 0.03), lighten(c, 0.2), bv=0.004, gl=0.3, sh=0)
    for (x, s) in ((0.86, 0.30), (0.12, 0.26)):
        m = union(ell(x, 1.0 - s * 0.55, s * 0.17, s * 0.30), rect(x - s * 0.05, 1.0 - s * 0.95, x + s * 0.05, 1.0 - s * 0.75), poly([(x - s * 0.06, 1.0 - s * 0.28), (x + s * 0.06, 1.0 - s * 0.28), (x, 1.0 - s * 0.05)]))
        S(cv, m, hgrad('#d8a070', '#8a5030', x - s * 0.17, x + s * 0.17), bv=s * 0.05, gl=0.3, sh=0.4)
        for k in (-1, 1):
            S(cv, ell(x + k * s * 0.16, 1.0 - s * 0.72, s * 0.03, s * 0.05), '#a8683a', bv=0.003, gl=0.3, sh=0.1)


# ===================================================================================== Soap Making
@building(ERA, 'country', tod='day', ground='#8aa050')
def hz_wool_scouring_yard(cv):
    for x in np.arange(0.0, 1.05, 0.12):
        thin(cv, line([(x, 0.56), (x, 0.72)], mw(0.014, 0.005)), '#7a5a34', sh=0.2)
    thin(cv, lines([((-0.02, 0.60), (1.02, 0.60)), ((-0.02, 0.67), (1.02, 0.67))], mw(0.012, 0.004)), '#8a6a40', sh=0.2)
    for (x, y) in ((0.10, 0.62), (0.80, 0.60), (0.92, 0.64)):
        sheep(cv, x, y, 0.10, d=1 if x < 0.5 else -1, wool='#efe9dc')
    cv.over(vgrad('#c8b080', '#9a8458', 0.74, 1.0), band(0.74, 1.03))
    # the wooden vat of steaming suds
    cx, top, base, rx = 0.42, 0.66, 0.96, 0.28
    body = union(poly([(cx - rx, top), (cx + rx, top), (cx + rx * 0.88, base), (cx - rx * 0.88, base)]), ell(cx, base, rx * 0.88, 0.04))
    S(cv, body, hgrad('#b8844a', '#6a4424', cx - rx, cx + rx), bv=0.012, gl=0.3, sh=0.45)
    cv.over('#4a2a14', lines([((cx + rx * t, top), (cx + rx * 0.88 * t, base)) for t in np.linspace(-0.85, 0.85, 8)], mw(0.006, 0.002)) * body * 0.5)
    for y in (top + 0.06, base - 0.06):
        D(cv, rect(cx - rx * 0.97, y - 0.012, cx + rx * 0.97, y + 0.012), '#5a5a5a')
    S(cv, ell(cx, top, rx, 0.05), '#6a4424', bv=0.006, gl=0.3, sh=0.2)
    S(cv, ell(cx, top + 0.004, rx * 0.9, 0.04), '#d8e0e0', bv=0.004, gl=0.4, sh=0, ol=0.4)
    rng = cv.rng
    S(cv, ells([(cx + rx * 0.8 * (rng.random() - 0.5) * 2, top - 0.005 + 0.02 * rng.random(), 0.02, 0.014) for _ in range(14)]) * ell(cx, top, rx * 0.9, 0.06), '#ffffff', bv=0.004, gl=0.8, sh=0, ol=0.3)
    smoke(cv, cx - 0.10, top - 0.12, 0.07, n=4, col='#f0f0f0', a=0.5, drift=(0.0, -0.06))
    smoke(cv, cx + 0.12, top - 0.14, 0.06, n=4, col='#f0f0f0', a=0.45, drift=(0.01, -0.06))
    # the pole lifting a dripping fleece
    thin(cv, line([(0.92, 0.98), (0.56, 0.38)], mw(0.022, 0.008)), '#8a6a3a', sh=0.35)
    fl = union(blobm(0.58, 0.40, 0.09, 0.06, rng, 0.25, 10), blobm(0.60, 0.47, 0.07, 0.06, rng, 0.3, 9))
    S(cv, fl, vgrad('#ffffff', '#c8ccd0', 0.34, 0.53), bv=0.02, gl=0.4, sh=0.35)
    tex(cv, fl, 0.15, 80)
    cv.over('#9ad0f0', ells([(0.56 + 0.02 * k, 0.55 + 0.03 * (k % 2), 0.004, 0.009) for k in range(-2, 3)]) * 0.9)
    figure(cv, 0.94, 0.98, 0.40, d=-1, pose='brace', coat='#a8503a', legs=SKINS[2], skin=SKINS[2], hat='hair')


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fq', procs=2)
