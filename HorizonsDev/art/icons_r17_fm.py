"""Round 17 "Mosaic" - batch FM (Medieval): 38 button icons (25 ordinary buildings, 6 National Wonders, 7 World
Wonders) and 7 World Wonder splashes of content/r17/staging/FM/_work/art_FM.tsv. Painter r17-art1, 2026-12-19.

    python icons_r17_fm.py [ids] --procs 3                                                         -> out/r17_fm/icon
    $env:PAINT_MODE='splash'; python icons_r17_fm.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r17_fm/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve                                         # noqa: F401
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, palm_tree, blobm, tex, smoke, crowd            # noqa: F401
from icons_r11_pa import rarch, parch                                            # noqa: F401
from icons_r12_ke import water, courses                                          # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'medieval'
LIME = '#ece2c8'
BRK = '#b0503a'


# ===================================================================================== helpers
def cobbles(cv, y0, col='#8a7a62', y1=1.02, a=0.5):
    """A cobbled ground from y0 down, stones growing toward the viewer."""
    m = band(y0, y1)
    cv.over(vgrad(lighten(col, 0.08), darken(col, 0.22), y0, 1.0), m)
    rng = cv.rng
    es = []
    y = y0 + 0.006
    while y < 1.0:
        r = 0.006 + 0.03 * (y - y0)
        x = XL + rng.random() * r * 2
        while x < XR:
            es.append((x, y, r * 1.15, r * 0.62))
            x += r * 2.5
        y += r * 1.45
    cv.over(lighten(col, 0.14), ells(es) * m * a)


def pennon(cv, x, y, s, col, d=1):
    """A swallow-tailed pennon flying from a pole at (x, y) (its top corner)."""
    S(cv, poly([(x, y), (x + d * s, y + s * 0.12), (x + d * s * 0.66, y + s * 0.22), (x + d * s, y + s * 0.34), (x, y + s * 0.36)]),
      col, bv=0.004, gl=0.3, sh=0.25, ol=0.45)


def lance(cv, x0, y0, x1, y1, w, col='#e8dcc0', stripe=None, guard='#c8ccd2'):
    """A tilting lance from the butt (x0, y0) to the tip (x1, y1): tapered shaft, cone guard near the butt."""
    S(cv, taper([(x0, y0), (x1, y1)], w, w * 0.35), col, bv=w * 0.3, gl=0.4, sh=0.3, ol=0.5)
    if stripe:
        segs = [((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x0 + (x1 - x0) * (t + 0.06), y0 + (y1 - y0) * (t + 0.06))) for t in np.arange(0.2, 0.9, 0.14)]
        cv.over(stripe, lines(segs, w * 0.8) * 0.9)
    gx, gy = x0 + (x1 - x0) * 0.16, y0 + (y1 - y0) * 0.16
    S(cv, ell(gx, gy, w * 1.4, w * 1.4), guard, bv=w * 0.4, gl=0.7, sh=0.2)


def halberd(cv, x0, y0, x1, y1, s, shaft='#b89a6a', steel='#d4dae2'):
    """A halberd: shaft from the butt (x0, y0) to the head (x1, y1); s = size of the head (spike, axe blade, hook)."""
    thin(cv, line([(x0, y0), (x1, y1)], mw(0.016, 0.007)), shaft, sh=0.3)
    ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0)) - 90
    T = lambda pts: poly(tp(pts, x1, y1, s, ang))
    col = vgrad(lighten(steel, 0.2), darken(steel, 0.3), y1 - s * 0.8, y1 + s * 0.3)
    S(cv, T([(-0.04, -0.05), (0.0, -0.85), (0.04, -0.05)]), col, bv=0.004, gl=0.8, sh=0.3)
    S(cv, T([(0.03, -0.32), (0.30, -0.40), (0.42, -0.14), (0.38, 0.10), (0.28, 0.20), (0.03, 0.0)]), col, bv=s * 0.05, gl=0.8, sh=0.35)
    S(cv, T([(-0.03, -0.24), (-0.34, -0.04), (-0.30, 0.03), (-0.03, -0.08)]), col, bv=0.004, gl=0.7, sh=0.3)
    D(cv, T([(-0.035, -0.32), (0.035, -0.32), (0.035, 0.28), (-0.035, 0.28)]), darken(steel, 0.25))


def pike(cv, x0, y0, x1, y1, w, shaft='#c8ac7a', head='#d4dae2'):
    thin(cv, line([(x0, y0), (x1, y1)], w), shaft, sh=0.25)
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    hl = w * 4.5
    tip = (x1 + ux * hl, y1 + uy * hl)
    S(cv, poly([(x1 - uy * w * 1.2, y1 + ux * w * 1.2), tip, (x1 + uy * w * 1.2, y1 - ux * w * 1.2)]), head, bv=0.003, gl=0.8, sh=0.2, ol=0.45)


def barrel(cv, cx, base, w, h, col='#8a5a34', hoop='#3a3a3e'):
    m = union(ell(cx, base - h / 2, w / 2, h / 2), rect(cx - w * 0.42, base - h, cx + w * 0.42, base))
    m = m * rect(cx - w, base - h, cx + w, base)
    S(cv, m, hgrad(lighten(col, 0.2), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.2, gl=0.35, sh=0.35)
    D(cv, union(*[rect(cx - w * 0.5, y - h * 0.04, cx + w * 0.5, y + h * 0.04) for y in (base - h * 0.2, base - h * 0.8)]) * m, hoop)


def spoked_wheel(cv, cx, cy, r, col='#6a4a2a', n=8):
    S(cv, ring(cx, cy, r, r, r * 0.16), col, bv=r * 0.06, gl=0.3, sh=0.35)
    thin(cv, lines([((cx, cy), (cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))) for k in range(n)], max(0.004, r * 0.07)), col, sh=0.1)
    S(cv, ell(cx, cy, r * 0.18), darken(col, 0.2), bv=0.004, sh=0.1)


def gwin(cv, cx, top, w, h, col='#2a2a36', tracery=None):
    """A pointed (Gothic) window opening from top to top + h; optional tracery colour (mullion and a small circle)."""
    m = parch(cx, top + w * 0.8, w, top + h, rise=w * 0.8)
    D(cv, m, col, depth=-1)
    if tracery:
        cv.over(tracery, union(line([(cx, top + w * 0.7), (cx, top + h)], mw(0.008, 0.003)), ring(cx, top + w * 0.45, w * 0.2, w * 0.2, mw(0.006, 0.0025))) * m * 0.85)
    return m


def merlons(cv, x0, x1, y, h, col, n=None):
    n = n or max(3, int((x1 - x0) / 0.04))
    g = (x1 - x0) / n
    S(cv, union(*[rect(x0 + g * i + g * 0.18, y - h, x0 + g * i + g * 0.82, y + 0.002) for i in range(n)]), col, bv=0.003, gl=0.2, sh=0.25)


def stone_wall_bg(cv, col='#b8ae9a', x0=None, x1=None, y0=0.0, y1=1.02, h=0.06):
    x0 = XL if x0 is None else x0
    x1 = XR if x1 is None else x1
    m = rect(x0, y0, x1, y1)
    cv.over(vgrad(lighten(col, 0.08), darken(col, 0.22), y0, y1), m)
    tex(cv, m, 0.18, 24)
    courses(cv, m, y0, y1, h, darken(col, 0.35), a=0.35, w=mw(0.006, 0.0025), x0=x0, x1=x1)


def wood_wall(cv, col='#8a6040', y1=0.7):
    m = band(-0.1, y1)
    cv.over(vgrad(lighten(col, 0.08), darken(col, 0.2), 0.0, y1), m)
    cv.over(darken(col, 0.4), lines([((x, 0.0), (x, y1)) for x in np.arange(XL, XR, 0.11)], mw(0.008, 0.003)) * m * 0.6)
    cv.over(darken(col, 0.3), lines([((XL, y), (XR, y)) for y in (0.12, y1 - 0.12)], mw(0.012, 0.005)) * m * 0.6)
    tex(cv, m, 0.15, 40)


def table_top(cv, y0, col='#6a4428', y1=1.02, edge=None):
    m = band(y0, y1)
    cv.over(vgrad(lighten(col, 0.1), darken(col, 0.35), y0, 1.0), m)
    cv.over(darken(col, 0.4), lines([((XL, y), (XR, y)) for y in np.arange(y0 + 0.07, 1.0, 0.09)], mw(0.006, 0.002)) * m * 0.35)
    D(cv, band(y0 - 0.004, y0 + 0.012), edge or lighten(col, 0.2))


def rat(cv, x, y, s, d=1, col='#6a5a52'):
    """A rat sitting up and looking at something above it."""
    thin(cv, line(bez((x - d * s * 0.3, y + s * 0.18), (x - d * s * 0.75, y + s * 0.28), (x - d * s * 0.95, y + s * 0.05), 12), mw(0.008, 0.003)), '#b08a80', sh=0.1)
    S(cv, ell(x - d * s * 0.05, y, s * 0.32, s * 0.22), col, bv=s * 0.1, gl=0.3, sh=0.3)
    S(cv, poly([(x + d * s * 0.12, y - s * 0.24), (x + d * s * 0.48, y - s * 0.30), (x + d * s * 0.20, y - s * 0.04)]), col, bv=s * 0.05, gl=0.3, sh=0.2)
    S(cv, ell(x + d * s * 0.10, y - s * 0.30, s * 0.08, s * 0.10), '#c89a90', bv=0.003, gl=0.3, sh=0.1)
    cv.over('#100808', ell(x + d * s * 0.27, y - s * 0.25, s * 0.035, s * 0.035))


def bell(cv, cx, cy, s, col=BRASS):
    """r11kit.bell with a hanging ring that survives small sizes (kit bug: ring() with a negative inner radius)."""
    m = union(poly([(cx - s * 0.16, cy - s * 0.3)] + [(cx + s * 0.4 * t ** 1.6 + s * 0.16 * (1 - t), cy - s * 0.3 + s * 0.62 * t) for t in np.linspace(0, 1, 10)] +
                   [(cx - s * 0.4 * t ** 1.6 - s * 0.16 * (1 - t), cy - s * 0.3 + s * 0.62 * t) for t in np.linspace(1, 0, 10)]),
              ell(cx, cy - s * 0.3, s * 0.16, s * 0.1), rect(cx - s * 0.42, cy + s * 0.28, cx + s * 0.42, cy + s * 0.34))
    S(cv, m, hgrad(lighten(col, 0.3), darken(col, 0.35), cx - s * 0.4, cx + s * 0.4), bv=min(0.02, s * 0.1), gl=0.8, sh=0.4)
    r = max(s * 0.06, 0.006)
    S(cv, ring(cx, cy - s * 0.45, r, r, min(mw(0.02, 0.008), r * 1.2)), darken(col, 0.2), bv=0.004)
    S(cv, ell(cx, cy + s * 0.38, s * 0.07), darken(col, 0.4), bv=min(0.01, s * 0.04), sh=0.2)


def sword_jar(cv, cx, cy, s):
    """Sign motif of the Hangman's House: an executioner's sword beside a physician's jar."""
    sword(cv, cx + s * 0.16, cy, s * 0.82, ang=0)
    S(cv, union(ell(cx - s * 0.18, cy + s * 0.12, s * 0.16, s * 0.2), rect(cx - s * 0.25, cy - s * 0.16, cx - s * 0.11, cy + s * 0.0)), '#4a7a5a', bv=s * 0.05, gl=0.6, sh=0.2)
    S(cv, rect(cx - s * 0.28, cy - s * 0.2, cx - s * 0.08, cy - s * 0.14), '#d8c8a0', bv=0.002, sh=0.1)


def helmet_great(cv, cx, cy, s, col='#c8d0d8'):
    """A great helm / bascinet: rounded crown, eye slit, breaths."""
    m = union(ell(cx, cy - s * 0.12, s * 0.36, s * 0.38) * band(-9, cy), rrect(cx - s * 0.36, cy - s * 0.2, cx + s * 0.36, cy + s * 0.42, s * 0.12))
    S(cv, m, hgrad(lighten(col, 0.25), darken(col, 0.35), cx - s * 0.36, cx + s * 0.36), bv=s * 0.12, gl=0.9, sh=0.35)
    D(cv, rect(cx - s * 0.30, cy + s * 0.02, cx + s * 0.30, cy + s * 0.08), '#1a1a20', depth=-1)
    D(cv, line([(cx, cy - s * 0.48), (cx, cy + s * 0.4)], mw(0.008, 0.003)), lighten(col, 0.3))
    cv.over('#2a2a30', ells([(cx + s * (0.08 + 0.07 * i), cy + s * (0.2 + 0.06 * j), s * 0.018, s * 0.018) for i in range(3) for j in range(2)]) * 0.8)


def breastplate(cv, cx, top, s, col='#dfe6ee'):
    """A plate cuirass on a stand: globose breast with a central ridge, armholes, three fauld lames."""
    w = s * 0.5
    bp = poly([(cx - w * 0.92, top), (cx - w * 0.55, top - s * 0.03), (cx - w * 0.3, top + s * 0.06), (cx + w * 0.3, top + s * 0.06), (cx + w * 0.55, top - s * 0.03),
               (cx + w * 0.92, top), (cx + w * 0.78, top + s * 0.30), (cx + w * 0.62, top + s * 0.56), (cx - w * 0.62, top + s * 0.56), (cx - w * 0.78, top + s * 0.30)])
    for i in range(3):
        y = top + s * (0.53 + 0.09 * i)
        ww = w * (0.66 + 0.06 * i)
        S(cv, rrect(cx - ww, y, cx + ww, y + s * 0.10, s * 0.03), hgrad(lighten(col, 0.2), darken(col, 0.4), cx - ww, cx + ww), bv=s * 0.03, gl=0.8, sh=0.3)
    S(cv, bp, hgrad(lighten(col, 0.3), darken(col, 0.45), cx - w, cx + w), bv=s * 0.12, gl=0.95, sh=0.4)
    cv.add('#ffffff', blur(line([(cx, top + s * 0.08), (cx, top + s * 0.5)], mw(0.014, 0.005)), 0.004) * 0.6)
    cv.over(darken(col, 0.4), line([(cx + 0.004, top + s * 0.08), (cx + 0.004, top + s * 0.5)], mw(0.006, 0.002)) * 0.5)
    for k in (-1, 1):
        D(cv, ell(cx + k * w * 0.75, top + s * 0.05, w * 0.06, w * 0.06), '#c8a040')


def suit(cv, cx, base, s, col='#d8e0e8'):
    """A whole harness of plate on a stand (armet, cuirass, arms, legs), front view; s = height."""
    st = '#5a3a22'
    thin(cv, line([(cx, base), (cx, base - s * 0.3)], mw(0.014, 0.006)), st)
    for k in (-1, 1):
        S(cv, taper([(cx + k * s * 0.07, base - s * 0.46), (cx + k * s * 0.08, base - s * 0.24), (cx + k * s * 0.08, base - s * 0.02)], s * 0.075, s * 0.06), hgrad(lighten(col, 0.2), darken(col, 0.4), cx - s * 0.2, cx + s * 0.2), bv=s * 0.03, gl=0.8, sh=0.3)
        S(cv, ell(cx + k * s * 0.08, base - s * 0.26, s * 0.045, s * 0.04), col, bv=0.004, gl=0.8, sh=0.1)
        S(cv, taper([(cx + k * s * 0.17, base - s * 0.76), (cx + k * s * 0.21, base - s * 0.6), (cx + k * s * 0.2, base - s * 0.45)], s * 0.07, s * 0.055), hgrad(lighten(col, 0.2), darken(col, 0.4), cx - s * 0.25, cx + s * 0.25), bv=s * 0.03, gl=0.8, sh=0.3)
        S(cv, ell(cx + k * s * 0.17, base - s * 0.76, s * 0.075, s * 0.06), col, bv=s * 0.03, gl=0.8, sh=0.2)
    breastplate(cv, cx, base - s * 0.78, s * 0.46, col)
    helmet_great(cv, cx, base - s * 0.86, s * 0.2, col)


def tudor_rose(cv, cx, cy, r):
    S(cv, union(*[ell(cx + r * 0.55 * math.cos(math.radians(90 + 72 * k)), cy - r * 0.55 * math.sin(math.radians(90 + 72 * k)), r * 0.48, r * 0.48) for k in range(5)]), '#c8282a', bv=r * 0.15, gl=0.4, sh=0.3)
    S(cv, union(*[ell(cx + r * 0.3 * math.cos(math.radians(126 + 72 * k)), cy - r * 0.3 * math.sin(math.radians(126 + 72 * k)), r * 0.28, r * 0.28) for k in range(5)]), '#f6f0e4', bv=r * 0.08, gl=0.4, sh=0.2)
    S(cv, ell(cx, cy, r * 0.16), '#e8b830', bv=r * 0.05, gl=0.6, sh=0.1)


def flags_floor(cv, y0, col='#a89c88'):
    m = band(y0, 1.02)
    cv.over(vgrad(lighten(col, 0.05), darken(col, 0.3), y0, 1.0), m)
    cv.over(darken(col, 0.4), lines([((XL, y), (XR, y)) for y in np.arange(y0 + 0.04, 1.0, 0.06)] + [((0.5 + k * 0.1, y0), (0.5 + k * 0.32, 1.02)) for k in range(-12, 13)], mw(0.006, 0.0025)) * m * 0.4)


# ===================================================================================== ordinary buildings
@building(ERA, 'town', tod='day', horizon=0.60)
def hz_market_cross(cv):
    cobbles(cv, 0.64, '#8a7a62')
    for x in (0.70, 0.94):
        thin(cv, line([(x, 0.50), (x, 0.90)], mw(0.016, 0.006)), '#6a4a2a', sh=0.3)
    S(cv, rect(0.66, 0.70, 0.97, 0.76), '#8a5a34', bv=0.006, gl=0.2, sh=0.35)
    for i in range(7):
        x = 0.695 + 0.04 * i
        S(cv, ell(x, 0.685, 0.022, 0.02), ('#7aa83a', '#c83a2a', '#e8b030')[i % 3], bv=0.008, gl=0.5, sh=0.2, ol=0.4)
    awning(cv, 0.68, 0.94, 0.46, col='#c8342a', stripe='#f2e6c8', drop=0.08)
    figure(cv, 0.84, 0.95, 0.26, d=-1, pose='hold', coat='#4a6a8a', robe='#4a6a8a', hat='coif', skin=SKINS[1])
    cx = 0.38
    for (w, y0, y1) in ((0.58, 0.84, 0.93), (0.43, 0.77, 0.84), (0.29, 0.70, 0.77)):
        S(cv, rect(cx - w / 2, y0, cx + w / 2, y1), vgrad('#cac6ba', '#86827a', y0, y1), bv=0.006, gl=0.25, sh=0.35)
        D(cv, rect(cx - w / 2, y0, cx + w / 2, y0 + 0.014), '#e2ded4')
        cv.over('#5a5650', lines([((cx - w * 0.3, y0 + 0.014), (cx - w * 0.3, y1)), ((cx + w * 0.3, y0 + 0.014), (cx + w * 0.3, y1))], mw(0.008, 0.003)) * 0.5)
    S(cv, poly([(cx - 0.038, 0.71), (cx - 0.024, 0.25), (cx + 0.024, 0.25), (cx + 0.038, 0.71)]), hgrad('#e2ded2', '#86827a', cx - 0.038, cx + 0.038), bv=0.012, gl=0.3, sh=0.4)
    S(cv, rect(cx - 0.05, 0.64, cx + 0.05, 0.71), hgrad('#d2cec2', '#86827a', cx - 0.05, cx + 0.05), bv=0.008, gl=0.3, sh=0.3)
    head = union(poly([(cx - 0.024, 0.26), (cx - 0.034, 0.09), (cx + 0.034, 0.09), (cx + 0.024, 0.26)]),
                 poly([(cx - 0.12, 0.125), (cx - 0.02, 0.15), (cx + 0.02, 0.15), (cx + 0.12, 0.125), (cx + 0.12, 0.205), (cx + 0.02, 0.185), (cx - 0.02, 0.185), (cx - 0.12, 0.205)]))
    S(cv, head, hgrad('#ece8dc', '#86827a', cx - 0.12, cx + 0.12), bv=0.012, gl=0.35, sh=0.4)


@building(ERA, 'forest', tod='dusk', horizon=0.70)
def hz_fire_lookout_tower(cv):
    W = '#7a5634'

    def lx(t, k):
        return (0.30 + 0.12 * t) if k < 0 else (0.70 - 0.12 * t)
    for k in (-1, 1):
        thin(cv, line([(lx(0, k), 0.94), (lx(1, k), 0.33)], mw(0.028, 0.011)), W, sh=0.35)
    segs = []
    lv = [0.0, 0.36, 0.68, 1.0]
    for i in range(3):
        t0, t1 = lv[i], lv[i + 1]
        y0, y1 = 0.94 - 0.61 * t0, 0.94 - 0.61 * t1
        segs += [((lx(t0, -1), y0), (lx(t1, 1), y1)), ((lx(t0, 1), y0), (lx(t1, -1), y1)), ((lx(t1, -1), y1), (lx(t1, 1), y1))]
    thin(cv, lines(segs, mw(0.013, 0.005)), darken(W, 0.12), sh=0.25)
    for xa, xb in ((0.465, 0.48), (0.535, 0.52)):
        thin(cv, line([(xa, 0.95), (xb, 0.34)], mw(0.010, 0.004)), '#a07a4a', sh=0.25)
    cv.over('#a07a4a', lines([((0.465 + 0.015 * (0.95 - y) / 0.61, y), (0.535 - 0.015 * (0.95 - y) / 0.61, y)) for y in np.arange(0.40, 0.95, 0.045)], mw(0.008, 0.003)))
    S(cv, rect(0.31, 0.31, 0.69, 0.35), '#6a4a2c', bv=0.006, gl=0.2, sh=0.4)
    for x in (0.34, 0.66):
        S(cv, rect(x - 0.012, 0.15, x + 0.012, 0.31), W, bv=0.004, sh=0.3)
    S(cv, rect(0.32, 0.255, 0.68, 0.272), W, bv=0.003, sh=0.25)
    cv.over(darken(W, 0.2), lines([((x, 0.27), (x, 0.31)) for x in np.arange(0.36, 0.66, 0.035)], mw(0.008, 0.003)))
    S(cv, poly([(0.26, 0.165), (0.50, 0.04), (0.74, 0.165)]), vgrad('#7a4a2c', '#3a2416', 0.04, 0.17), bv=0.01, gl=0.25, sh=0.4)
    cv.over('#2a1a10', lines([((0.50, 0.045), (x, 0.165)) for x in np.arange(0.30, 0.72, 0.05)], mw(0.006, 0.002)) * poly([(0.26, 0.165), (0.50, 0.04), (0.74, 0.165)]) * 0.4)
    thin(cv, line([(0.50, 0.165), (0.50, 0.18)], mw(0.008, 0.003)), '#2a2a2a')
    bell(cv, 0.50, 0.215, 0.10, col='#d0a050')
    cv.glow(ell(0.50, 0.22, 0.04), '#ffd080', 0.04, 0.35)


@building(ERA, 'coast', tod='noon', horizon=0.50, water='#18a6b0', clouds=0.2)
def hz_kite_fishers_hut(cv):
    cv.over('#7ae0d8', band(0.62, 0.80) * 0.35)
    cv.over(vgrad('#f0dca8', '#c8aa70', 0.78, 1.0), band(0.80, 1.02))
    palm_tree(cv, 0.40, 0.84, 0.42, lean=0.10, col='#3a8a3a')
    S(cv, rect(0.06, 0.66, 0.34, 0.86), vgrad('#a8804e', '#6a4a2a', 0.66, 0.86), bv=0.008, gl=0.15, sh=0.35)
    cv.over('#5a3a1a', lines([((x, 0.66), (x, 0.86)) for x in np.arange(0.08, 0.34, 0.026)], mw(0.006, 0.002)) * 0.5)
    D(cv, rect(0.16, 0.73, 0.24, 0.86), '#2a1a10', depth=-1)
    roof = poly([(0.00, 0.69), (0.20, 0.47), (0.40, 0.69)])
    S(cv, roof, vgrad('#e8c878', '#a07a3a', 0.47, 0.69), bv=0.012, gl=0.25, sh=0.35)
    cv.over('#8a6a2a', lines([((0.20, 0.48), (x, 0.69)) for x in np.arange(0.02, 0.40, 0.03)], mw(0.006, 0.002)) * roof * 0.5)
    # the outrigger canoe and its fisher
    S(cv, poly([(0.46, 0.70), (0.74, 0.70), (0.71, 0.735), (0.49, 0.735)]), '#6a3a1e', bv=0.006, gl=0.3, sh=0.2)
    thin(cv, lines([((0.52, 0.71), (0.52, 0.76)), ((0.66, 0.71), (0.66, 0.76))], mw(0.008, 0.003)), '#6a4a2a', sh=0.1)
    S(cv, rrect(0.48, 0.755, 0.70, 0.77, 0.007), '#8a6a44', bv=0.003, sh=0.1)
    P = figure(cv, 0.58, 0.715, 0.16, d=1, pose='hold', coat=SKINS[3], legs=SKINS[3], skin=SKINS[3], hat='hair')
    hx, hy = P['a1'][1]
    kx, ky = 0.68, 0.22
    tail = (kx - 0.13 * math.cos(math.radians(28)), ky + 0.13 * math.sin(math.radians(28)))
    tipk = (kx + 0.16 * math.cos(math.radians(28)), ky - 0.16 * math.sin(math.radians(28)))
    cv.over('#3a3a3a', line([(hx, hy), (tail[0] + 0.02, tail[1] + 0.005)], mw(0.006, 0.002)) * 0.8)
    cv.over('#3a3a3a', line(bez(tipk, (0.90, 0.40), (0.86, 0.66), 12), mw(0.006, 0.002)) * 0.8)
    kite = rot(union(ell(kx, ky, 0.14, 0.07), poly([(kx + 0.12, ky - 0.015), (kx + 0.17, ky), (kx + 0.12, ky + 0.015)])), 28, kx, ky)
    S(cv, kite, vgrad('#8ad050', '#2a7a2a', ky - 0.1, ky + 0.1), bv=0.014, gl=0.45, sh=0.35)
    cv.over('#e0f4b8', rot(lines([((kx - 0.13, ky), (kx + 0.15, ky))] + [((kx + t, ky), (kx + t + 0.05, ky - 0.05 * k)) for t in (-0.08, -0.02, 0.04) for k in (-1, 1)], mw(0.006, 0.0025)), 28, kx, ky) * kite * 0.8)
    S(cv, ell(0.86, 0.665, 0.018, 0.012), '#f4f0e8', bv=0.003, gl=0.5, sh=0.1)
    cv.add('#ffffff', union(ring(0.86, 0.675, 0.04, 0.010, mw(0.006, 0.002)), ring(0.86, 0.675, 0.065, 0.016, mw(0.005, 0.002))) * 0.6)


@building(ERA, 'meadow', tod='day', horizon=0.52)
def hz_muster_field(cv):
    S(cv, rect(0.32, 0.47, 0.68, 0.57), vgrad('#8a5a34', '#5a3a22', 0.47, 0.57), bv=0.006, gl=0.2, sh=0.35)
    S(cv, rect(0.42, 0.57, 0.58, 0.60), '#6a4428', bv=0.004, sh=0.3)
    for x in (0.35, 0.65):
        thin(cv, line([(x, 0.47), (x, 0.28)], mw(0.014, 0.006)), '#5a3a22', sh=0.25)
    S(cv, rect(0.455, 0.35, 0.545, 0.47), '#c89a3a', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.44, 0.42, 0.56, 0.45), '#a82a2a', bv=0.004, gl=0.3, sh=0.2)
    can = poly([(0.30, 0.29), (0.50, 0.17), (0.70, 0.29)])
    S(cv, can, vgrad('#d03a3a', '#8a1e1e', 0.17, 0.30), bv=0.01, gl=0.3, sh=0.35)
    S(cv, union(rect(0.30, 0.285, 0.70, 0.31), ells([(0.31 + 0.04 * i, 0.31, 0.02, 0.014) for i in range(10)]) * band(0.30, 0.33)), '#b02a2a', bv=0.004, gl=0.3, sh=0.25)
    D(cv, rect(0.30, 0.293, 0.70, 0.299), '#e8c048')
    cols = ('#c8282a', '#f2ead6', '#2a4a9a', '#e8b830')
    for k in (-1, 1):
        for i, t in enumerate((0.0, 0.33, 0.62, 0.86)):
            x = 0.5 + k * (0.42 - 0.24 * t)
            y = 0.97 - 0.36 * t
            L = 0.54 * (1 - 0.6 * t)
            w = mw(0.016, 0.006) * (1 - 0.5 * t)
            thin(cv, line([(x, y), (x, y - L)], max(w, 0.004)), '#d0b88a', sh=0.25)
            S(cv, poly([(x - 0.012 * (1 - 0.5 * t), y - L + 0.004), (x, y - L - 0.045 * (1 - 0.5 * t)), (x + 0.012 * (1 - 0.5 * t), y - L + 0.004)]), '#d8dee6', bv=0.003, gl=0.8, sh=0.2)
            pennon(cv, x + 0.004, y - L + 0.02, 0.17 * (1 - 0.5 * t), cols[(i + (k > 0)) % 4], d=1)


@building(ERA, 'town', tod='day', horizon=0.44, clouds=0.5)
def hz_hangmans_house(cv):
    riv = band(0.66, 1.02)
    water(cv, riv, '#8a9aa2', '#4a5a66', 0.66, 1.0, n=12, a=0.3)
    S(cv, poly([(XL, 0.46), (0.02, 0.46), (0.08, 0.68), (XL, 0.68)]), '#9a8c78', bv=0.006, sh=0.3)
    S(cv, poly([(XR, 0.46), (0.98, 0.46), (0.92, 0.68), (XR, 0.68)]), '#9a8c78', bv=0.006, sh=0.3)
    for (x0, x1) in ((XL, 0.37), (0.67, XR)):
        S(cv, rect(x0, 0.50, x1, 0.60), vgrad('#8a6040', '#5a3a22', 0.50, 0.60), bv=0.006, gl=0.2, sh=0.35)
        cv.over('#3a2414', lines([((x, 0.50), (x, 0.60)) for x in np.arange(x0, x1, 0.04)], mw(0.006, 0.002)) * rect(x0, 0.50, x1, 0.60) * 0.5)
        D(cv, rect(x0, 0.535, x1, 0.56), '#2a1a10', depth=-1)
        S(cv, poly([(x0, 0.50), (x0, 0.44), (x1, 0.44), (x1, 0.50)]), '#7a3a26', bv=0.006, gl=0.2, sh=0.3)
        for x in np.arange(x0 + 0.05, x1, 0.16):
            S(cv, rect(x - 0.012, 0.60, x + 0.012, 0.72), '#6a4a2c', bv=0.004, sh=0.25)
    S(cv, union(rect(0.33, 0.60, 0.71, 0.80), poly([(0.33, 0.80), (0.52, 0.86), (0.71, 0.80)])), vgrad('#b0a490', '#6a6050', 0.60, 0.86), bv=0.008, gl=0.2, sh=0.35)
    courses(cv, rect(0.33, 0.60, 0.71, 0.80), 0.60, 0.80, 0.04, '#5a5040', a=0.4, w=mw(0.006, 0.0025), x0=0.33, x1=0.71)
    cv.over('#2a3a44', poly([(0.30, 0.82), (0.74, 0.82), (0.70, 0.95), (0.34, 0.95)]) * 0.35)
    b = house(cv, 0.52, 0.61, 0.30, 0.34, wall='#efe4cc', roof='gable', roofc='#8a3a2a', windows='rows', courses='timber', door=False)
    S(cv, rect(0.45, 0.10, 0.49, 0.20), '#8a3a2a', bv=0.004, sh=0.3)
    sign(cv, 0.80, 0.36, 0.085, sword_jar, plate='#efe4c8', d=-1)


def cross_pattee(cx, cy, r):
    """The Templars' cross pattee: four arms flaring to their ends (never the plain protected red cross)."""
    return union(*[poly(tp([(-0.10, 0.0), (0.10, 0.0), (0.40, -0.95), (-0.40, -0.95)], cx, cy, r, a)) for a in (0, 90, 180, 270)], ell(cx, cy, r * 0.16, r * 0.16))


def barn(cv, x0, x1, ridge, eave, foot, roofc='#b0583a', wall='#6a4a2c', porch=None):
    """A great aisled tithe barn seen along its side: low weatherboarded walls under a vast half-hipped tile roof;
    porch = x of a midstrey (a gabled wagon porch with big doors)."""
    w = x1 - x0
    S(cv, rect(x0, eave, x1, foot), vgrad(lighten(wall, 0.08), darken(wall, 0.3), eave, foot), bv=0.006, gl=0.15, sh=0.35)
    cv.over(darken(wall, 0.45), lines([((x, eave), (x, foot)) for x in np.arange(x0 + 0.01, x1, 0.022)], mw(0.006, 0.002)) * rect(x0, eave, x1, foot) * 0.5)
    h = eave - ridge
    roof = poly([(x0 - 0.02, eave + 0.006), (x0 + w * 0.10, ridge + h * 0.22), (x0 + w * 0.16, ridge), (x1 - w * 0.16, ridge), (x1 - w * 0.10, ridge + h * 0.22), (x1 + 0.02, eave + 0.006)])
    S(cv, roof, vgrad(lighten(roofc, 0.12), darken(roofc, 0.3), ridge, eave), bv=0.012, gl=0.3, sh=0.45)
    cv.over(darken(roofc, 0.4), lines([((x0, y), (x1, y)) for y in np.arange(ridge + 0.025, eave, 0.028)], mw(0.006, 0.002)) * roof * 0.45)
    cv.over(lighten(roofc, 0.25), line([(x0 + w * 0.16, ridge + 0.004), (x1 - w * 0.16, ridge + 0.004)], mw(0.010, 0.004)) * 0.6)
    if porch is not None:
        pw = w * 0.22
        pt = ridge + h * 0.45
        S(cv, rect(porch - pw / 2, pt + h * 0.2, porch + pw / 2, foot), vgrad(lighten(wall, 0.1), darken(wall, 0.25), pt, foot), bv=0.006, sh=0.4)
        D(cv, rect(porch - pw * 0.36, foot - (foot - pt) * 0.55, porch + pw * 0.36, foot), '#2a1a10', depth=-1)
        cv.over('#4a3020', line([(porch, foot - (foot - pt) * 0.55), (porch, foot)], mw(0.008, 0.003)) * 0.8)
        S(cv, poly([(porch - pw * 0.62, pt + h * 0.24), (porch, pt - h * 0.06), (porch + pw * 0.62, pt + h * 0.24)]), vgrad(lighten(roofc, 0.15), darken(roofc, 0.25), pt, pt + h * 0.25), bv=0.008, gl=0.3, sh=0.4)


@building(ERA, 'country', tod='day', horizon=0.54, clouds=0.3)
def hz_templar_preceptory(cv):
    barn(cv, 0.02, 0.60, 0.16, 0.52, 0.66, roofc='#a8503a', wall='#5a3e26')
    barn(cv, 0.36, 0.98, 0.24, 0.62, 0.78, roofc='#c0603e', wall='#6a4a2c', porch=0.70)
    wall_ = rect(XL, 0.74, XR, 0.92)
    S(cv, wall_, vgrad('#7a7a7c', '#4a4a4e', 0.74, 0.92), bv=0.006, gl=0.15, sh=0.4)
    rng = cv.rng
    es = [(XL + (XR - XL) * rng.random(), 0.76 + 0.15 * rng.random(), 0.010 + 0.008 * rng.random(), 0.008 + 0.005 * rng.random()) for _ in range(int(90 * (XR - XL)))]
    cv.over('#2a2a30', ells(es) * wall_ * 0.75)
    cv.over('#e8e4d8', ells([(x + 0.006, y - 0.004, rx * 0.4, ry * 0.4) for (x, y, rx, ry) in es[::2]]) * wall_ * 0.5)
    S(cv, rect(XL, 0.725, XR, 0.75), '#b8b0a0', bv=0.004, gl=0.3, sh=0.35)
    S(cv, rect(0.12, 0.60, 0.36, 0.92), vgrad('#8a8a8c', '#4a4a4e', 0.60, 0.92), bv=0.008, gl=0.2, sh=0.4)
    S(cv, poly([(0.10, 0.61), (0.24, 0.53), (0.38, 0.61)]), '#a8503a', bv=0.006, gl=0.3, sh=0.35)
    D(cv, rarch(0.24, 0.73, 0.14, 0.92), '#5a3a22', depth=-1)
    cv.over('#3a2414', lines([((x, 0.68), (x, 0.92)) for x in (0.205, 0.24, 0.275)], mw(0.006, 0.002)) * rarch(0.24, 0.73, 0.14, 0.92) * 0.7)
    thin(cv, line([(0.24, 0.535), (0.24, 0.22)], mw(0.012, 0.005)), '#5a3a22', sh=0.3)
    # the Templars' black-and-white standard (beauseant) with the red cross pattee over it
    ban = poly([(0.245, 0.23), (0.44, 0.24), (0.43, 0.42), (0.245, 0.41)])
    S(cv, ban, vgrad('#ffffff', '#d8d4cc', 0.23, 0.42), bv=0.008, gl=0.3, sh=0.4)
    cv.over('#1a1a1e', ban * band(-1, 0.30) * 0.95)
    cv.over('#c8282a', cross_pattee(0.343, 0.325, 0.065))


@building(ERA, 'country', tod='day', horizon=0.58)
def hz_horse_mill(cv):
    cv.over('#9a7a50', ell(0.5, 0.82, 0.46, 0.13) * 0.85)
    D(cv, ell(0.5, 0.80, 0.33, 0.07), '#6a9a48')
    for x in (0.10, 0.90):
        S(cv, rect(x - 0.016, 0.40, x + 0.016, 0.84), '#6a4a2a', bv=0.006, sh=0.3)
    S(cv, rect(0.485, 0.38, 0.515, 0.80), '#7a5a34', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.70, 0.56, 0.76, 0.70), '#8a6a44', bv=0.006, gl=0.2, sh=0.3)
    S(cv, ring(0.5, 0.555, 0.28, 0.065, mw(0.038, 0.014)), vgrad('#c08a50', '#6a4422', 0.49, 0.62), bv=0.008, gl=0.35, sh=0.4)
    cv.over('#f0d8a0', union(*[rect(0.5 + 0.28 * math.cos(t) - 0.009, 0.555 + 0.065 * math.sin(t) - 0.04, 0.5 + 0.28 * math.cos(t) + 0.009, 0.555 + 0.065 * math.sin(t) - 0.014) for t in np.linspace(0.1, math.pi - 0.1, 11)]) * 0.95)
    roof = union(poly([(0.02, 0.42), (0.50, 0.07), (0.98, 0.42)]), ell(0.5, 0.42, 0.48, 0.045) * band(0.42, 9))
    S(cv, roof, vgrad('#e2c470', '#9a7a3a', 0.07, 0.46), bv=0.014, gl=0.3, sh=0.4)
    cv.over('#8a6a2a', lines([((0.50, 0.08), (x, 0.44)) for x in np.arange(0.04, 0.98, 0.04)], mw(0.006, 0.0022)) * roof * 0.45)
    thin(cv, line([(0.5, 0.62), (0.24, 0.66)], mw(0.026, 0.011)), '#8a6a44', sh=0.35)
    A = horse(cv, 0.36, 0.92, 0.32, d=-1, col='#9a5a2a', legs='walk', head='fwd')
    wx, wy = A['withers']
    S(cv, ring(wx - 0.02, wy + 0.015, 0.03, 0.045, mw(0.014, 0.006)), '#3a2a1a', bv=0.004, gl=0.3, sh=0.2)


@building(ERA, 'interior', horizon=0.56)
def hz_studium_generale(cv):
    D(cv, parch(0.80, 0.24, 0.16, 0.52, rise=0.12), '#d4e6f2', depth=-1)
    cv.over('#8a7a5a', line([(0.80, 0.18), (0.80, 0.52)], mw(0.008, 0.003)) * 0.7)
    cv.add('#fff4d8', blur(poly([(0.72, 0.30), (0.88, 0.30), (0.70, 0.90), (0.30, 0.90)]), 0.06) * 0.25)
    table_top(cv, 0.56, '#6a4428')
    book(cv, 0.42, 0.72, 0.58, cover='#6a2a1a', open_=True)
    bx, by = 0.52, 0.66
    roll = rot(rrect(bx - 0.32, by - 0.05, bx + 0.30, by + 0.05, 0.045), 16, bx, by)
    S(cv, roll, vgrad('#f8f0d8', '#c8b48a', by - 0.08, by + 0.08), bv=0.03, gl=0.45, sh=0.45)
    ex, ey = bx + 0.30 * math.cos(math.radians(16)), by - 0.30 * math.sin(math.radians(16))
    S(cv, rot(ell(ex, ey, 0.022, 0.05), 16, ex, ey), '#e8dcb8', bv=0.008, gl=0.3, sh=0.1)
    cv.over('#a8946a', rot(ring(ex, ey, 0.012, 0.03, mw(0.006, 0.002)), 16, ex, ey) * 0.8)
    cx_, cy_ = bx + 0.06, by - 0.015
    thin(cv, line(bez((cx_, cy_), (0.62, 0.80), (0.70, 0.84), 12), mw(0.014, 0.006)), '#b02a24', sh=0.2)
    thin(cv, line(bez((cx_ + 0.02, cy_), (0.68, 0.76), (0.72, 0.84), 12), mw(0.014, 0.006)), '#c83a30', sh=0.2)
    S(cv, ell(0.72, 0.87, 0.075, 0.075), rgrad(0.70, 0.85, 0.1, '#c8ccd0', '#6a7078'), bv=0.02, gl=0.5, sh=0.45)
    cv.over('#5a6068', union(ring(0.72, 0.87, 0.055, 0.055, mw(0.008, 0.003)), ells([(0.70, 0.86, 0.012, 0.014), (0.74, 0.86, 0.012, 0.014)])) * 0.7)


@building(ERA, 'country', tod='day', horizon=0.62)
def hz_staddle_granary(cv):
    rng = cv.rng
    cv.over('#d8c078', union(*[line([(x, y), (x + 0.03 * (rng.random() - 0.5), y - 0.01)], mw(0.005, 0.002)) for x, y in zip(rng.random(60), 0.86 + 0.12 * rng.random(60))]) * 0.7)
    stone = '#aaa69c'
    for x in (0.27, 0.50, 0.73):
        S(cv, poly([(x - 0.036, 0.90), (x - 0.022, 0.74), (x + 0.022, 0.74), (x + 0.036, 0.90)]), hgrad('#c8c4ba', '#6a665e', x - 0.036, x + 0.036), bv=0.01, gl=0.2, sh=0.4)
        S(cv, union(ell(x, 0.725, 0.075, 0.035) * band(-9, 0.735), rect(x - 0.075, 0.715, x + 0.075, 0.745)), vgrad('#d0ccc2', '#7a766e', 0.69, 0.75), bv=0.012, gl=0.35, sh=0.4)
    S(cv, rect(0.17, 0.655, 0.83, 0.695), '#5a3a22', bv=0.006, gl=0.2, sh=0.35)
    body = rect(0.20, 0.38, 0.80, 0.66)
    S(cv, body, vgrad('#a88458', '#6a4a2c', 0.38, 0.66), bv=0.008, gl=0.15, sh=0.3)
    cv.over('#4a3018', lines([((0.20, y), (0.80, y)) for y in np.arange(0.40, 0.66, 0.028)], mw(0.006, 0.0022)) * body * 0.6)
    D(cv, rect(0.43, 0.44, 0.57, 0.65), '#5a3a22')
    cv.over('#3a2414', lines([((x, 0.44), (x, 0.65)) for x in (0.465, 0.50, 0.535)], mw(0.006, 0.002)) * 0.6)
    S(cv, ell(0.55, 0.55, 0.01, 0.01), '#2a2a2a', bv=0.002, sh=0.1)
    roof = poly([(0.13, 0.40), (0.27, 0.19), (0.73, 0.19), (0.87, 0.40)])
    S(cv, roof, vgrad('#c06a4a', '#7a3424', 0.19, 0.40), bv=0.012, gl=0.25, sh=0.4)
    cv.over('#6a2a1a', lines([((0.13 + 0.14 * t, y), (0.87 - 0.14 * t, y)) for t, y in ((k / 7.0, 0.40 - 0.21 * k / 7.0) for k in range(1, 7))], mw(0.006, 0.0025)) * roof * 0.5)
    rat(cv, 0.62, 0.885, 0.10, d=-1)


@building(ERA, 'night', tod='night', horizon=0.50)
def hz_night_soil_yard(cv):
    riv = band(0.54, 0.80)
    water(cv, riv, '#22325a', '#141c34', 0.54, 0.80, n=10, col='#ffd890', a=0.18)
    S(cv, poly([(0.42, 0.62), (0.99, 0.62), (0.95, 0.70), (0.46, 0.70)]), vgrad('#4a3424', '#22160e', 0.62, 0.70), bv=0.006, gl=0.2, sh=0.3)
    D(cv, rect(0.47, 0.60, 0.96, 0.625), '#5a4030')
    thin(cv, line([(0.60, 0.62), (0.60, 0.40)], mw(0.010, 0.004)), '#3a2a1e', sh=0.2)
    wh = band(0.76, 1.02)
    cv.over(vgrad('#6a4c34', '#2a1e14', 0.76, 1.0), wh)
    cv.over('#20160e', lines([((XL, y), (XR, y)) for y in np.arange(0.80, 1.0, 0.05)], mw(0.006, 0.0025)) * wh * 0.6)
    S(cv, rect(XL, 0.755, XR, 0.775), '#5a4030', bv=0.004, sh=0.3)
    cv.add('#ffb850', blur(ell(0.28, 0.62, 0.42, 0.36), 0.12) * 0.30)
    thin(cv, line([(0.14, 0.94), (0.14, 0.26)], mw(0.018, 0.007)), '#3a2a1e', sh=0.3)
    thin(cv, line([(0.14, 0.30), (0.24, 0.30)], mw(0.012, 0.005)), '#3a2a1e', sh=0.2)
    S(cv, rect(0.205, 0.32, 0.275, 0.41), '#ffe28a', bv=0.006, gl=0.6, sh=0.2)
    cv.over('#3a2a1e', lines([((0.24, 0.32), (0.24, 0.41)), ((0.205, 0.365), (0.275, 0.365))], mw(0.006, 0.002)) * 0.7)
    S(cv, poly([(0.195, 0.32), (0.24, 0.295), (0.285, 0.32)]), '#2a2a2a', bv=0.003, sh=0.1)
    cv.glow(rect(0.205, 0.32, 0.275, 0.41), '#ffc860', 0.08, 0.9)
    thin(cv, line([(0.34, 0.74), (0.08, 0.86)], mw(0.014, 0.006)), '#6a4a2a', sh=0.25)
    S(cv, rect(0.32, 0.70, 0.84, 0.76), vgrad('#8a6040', '#4a3020', 0.70, 0.76), bv=0.006, gl=0.2, sh=0.35)
    for (x, c) in ((0.42, '#8a5a34'), (0.58, '#7a4e2e'), (0.74, '#8a5a34')):
        barrel(cv, x, 0.71, 0.13, 0.17, col=c)
    spoked_wheel(cv, 0.58, 0.82, 0.10, col='#5a3a22')
    cv.add('#ffd890', blur(rect(0.30, 0.52, 0.62, 0.72), 0.03) * 0.15)


@building(ERA, 'workshop')
def hz_plate_armourers_workshop(cv):
    S(cv, rect(0.02, 0.36, 0.28, 0.76), '#4a3a32', bv=0.008, sh=0.3)
    D(cv, rarch(0.15, 0.56, 0.16, 0.76), '#1a0e08', depth=-1)
    cv.glow(ell(0.15, 0.70, 0.07, 0.05), '#ff8a2a', 0.08, 1.0)
    S(cv, union(*[poly([(0.15 + k * 0.04 - 0.025, 0.76), (0.15 + k * 0.04, 0.64 - 0.03 * (k == 0)), (0.15 + k * 0.04 + 0.025, 0.76)]) for k in (-1, 0, 1)]), '#ffb040', bv=0.004, gl=0.5, sh=0, ol=0.3)
    cv.add('#ff9a40', blur(ell(0.2, 0.7, 0.3, 0.2), 0.08) * 0.25)
    thin(cv, line([(0.60, 0.92), (0.60, 0.34)], mw(0.026, 0.011)), '#5a3a22', sh=0.3)
    S(cv, rect(0.48, 0.89, 0.72, 0.94), '#5a3a22', bv=0.006, sh=0.35)
    breastplate(cv, 0.60, 0.40, 0.56)
    helmet_great(cv, 0.60, 0.27, 0.24)
    anvil(cv, 0.26, 0.82, 0.32, hammer=True)
    S(cv, rot(rect(0.78, 0.84, 0.94, 0.86), -10, 0.86, 0.85), '#7a5a34', bv=0.004, sh=0.3)
    S(cv, rot(rrect(0.90, 0.81, 0.96, 0.89, 0.02), -10, 0.86, 0.85), '#8a9098', bv=0.008, gl=0.7, sh=0.3)


@building(ERA, 'interior')
def hz_squires_hall(cv):
    wood_wall(cv, '#8a6040', y1=0.72)
    cv.over(vgrad('#6a4a30', '#3a2818', 0.72, 1.0), band(0.72, 1.02))
    S(cv, rect(0.25, 0.10, 0.29, 0.16), '#4a2a14', bv=0.004, sh=0.3)
    S(cv, rrect(0.16, 0.26, 0.38, 0.42, 0.04), vgrad('#8a5026', '#4a2810', 0.26, 0.42), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(0.10, 0.19), (0.14, 0.15), (0.19, 0.22), (0.33, 0.22), (0.40, 0.14), (0.44, 0.17), (0.41, 0.28), (0.13, 0.28)]), vgrad('#b06a32', '#6a3818', 0.14, 0.28), bv=0.014, gl=0.45, sh=0.4)
    thin(cv, line([(0.27, 0.36), (0.27, 0.52)], mw(0.012, 0.005)), '#3a2010', sh=0.2)
    S(cv, union(ring(0.27, 0.56, 0.035, 0.04, mw(0.012, 0.005)) * band(-9, 0.57), rect(0.23, 0.565, 0.31, 0.58)), '#9aa0a8', bv=0.003, gl=0.6, sh=0.25)

    def bend(cv_, cx, cy, s):
        m = rot(rect(cx - s * 0.7, cy - s * 0.1, cx + s * 0.7, cy + s * 0.1), -40, cx, cy)
        D(cv_, m * blur(ell(cx, cy, s * 0.5, s * 0.6), 0.002), GOLD)
    shield(cv, 0.72, 0.34, 0.34, col='#2a4a9a', rim='#c8ccd2', charge=bend)
    S(cv, rect(0.10, 0.72, 0.90, 0.76), '#7a4a26', bv=0.006, gl=0.3, sh=0.4)
    for x in (0.16, 0.84):
        S(cv, rect(x - 0.02, 0.76, x + 0.02, 0.92), '#5a3418', bv=0.004, sh=0.3)
    P = figure(cv, 0.40, 0.93, 0.50, d=1, pose='sit', coat='#2a4a8a', legs='#6a4a2a', hat='hair', hatc='#6a3a1a', skin=SKINS[0])
    hx, hy = P['a1'][1]
    helmet_great(cv, hx + 0.07, hy - 0.04, 0.17)
    S(cv, ell(hx + 0.02, hy - 0.01, 0.03, 0.022), '#f2ece0', bv=0.004, gl=0.2, sh=0.1)


@building(ERA, 'country', tod='day', clouds=0.6, horizon=0.56, ground='#7a8a58')
def hz_bell_pit_colliery(cv):
    for (x, y, r) in ((0.10, 0.60, 0.12), (0.86, 0.59, 0.14), (0.60, 0.57, 0.08), (0.34, 0.585, 0.07)):
        m = ell(x, y, r, r * 0.42) * band(-9, y)
        S(cv, m, vgrad('#6a6a66', '#2a2a2a', y - r * 0.42, y), bv=0.01, gl=0.2, sh=0.3)
        D(cv, ell(x, y - r * 0.38, r * 0.35, r * 0.07), '#1a1a1a', depth=-1)
    cv.over('#5a5a50', ell(0.5, 0.87, 0.36, 0.09) * 0.8)
    D(cv, ell(0.5, 0.86, 0.22, 0.055), '#0a0a0a', depth=-1)
    S(cv, ring(0.5, 0.86, 0.23, 0.06, mw(0.028, 0.012)), '#7a5a34', bv=0.006, gl=0.2, sh=0.3)
    W = '#7a5634'
    for xc in (0.24, 0.76):
        thin(cv, lines([((xc - 0.07, 0.92), (xc, 0.44)), ((xc + 0.07, 0.92), (xc, 0.44))], mw(0.024, 0.01)), W, sh=0.35)
    S(cv, rrect(0.24, 0.425, 0.76, 0.475, 0.02), vgrad('#a07a4a', '#5a3a22', 0.425, 0.475), bv=0.012, gl=0.3, sh=0.35)
    cv.over('#c8b890', lines([((x, 0.43), (x + 0.012, 0.47)) for x in np.arange(0.42, 0.58, 0.018)], mw(0.008, 0.003)) * 0.9)
    thin(cv, lines([((0.77, 0.45), (0.84, 0.45)), ((0.84, 0.45), (0.84, 0.52))], mw(0.012, 0.005)), '#5a5a60', sh=0.2)
    thin(cv, line([(0.50, 0.47), (0.50, 0.61)], mw(0.008, 0.003)), '#c8b890', sh=0.1)
    S(cv, poly([(0.43, 0.62), (0.57, 0.62), (0.55, 0.73), (0.45, 0.73)]), vgrad('#8a6040', '#4a3020', 0.62, 0.73), bv=0.008, gl=0.2, sh=0.4)
    D(cv, union(rect(0.43, 0.645, 0.57, 0.655), rect(0.44, 0.70, 0.56, 0.71)), '#3a3a3e')
    S(cv, union(*[ell(0.47 + 0.02 * i, 0.615 - 0.012 * (i % 2), 0.022, 0.02) for i in range(4)]), '#1a1a1e', bv=0.006, gl=0.7, sh=0.1)
    thin(cv, lines([((0.43, 0.62), (0.50, 0.58)), ((0.57, 0.62), (0.50, 0.58))], mw(0.006, 0.002)), '#3a3a3e', sh=0)
    figure(cv, 0.88, 0.95, 0.34, d=-1, pose='work', coat='#5a5a58', legs='#3a3a34', hat='hood', hatc='#6a5a4a', skin=SKINS[2])


@building(ERA, 'country', tod='day', horizon=0.46, clouds=0.4)
def hz_coal_staithe(cv):
    riv = band(0.62, 1.02)
    water(cv, riv, '#8a9aa6', '#4a5a68', 0.62, 1.0, n=12, a=0.3)
    S(cv, poly([(XL, 0.40), (0.02, 0.42), (0.12, 0.62), (XL, 0.64)]), vgrad('#7a8a50', '#5a5a3a', 0.40, 0.64), bv=0.008, sh=0.3)
    W = '#6a4a2c'
    for x in (0.06, 0.20, 0.34, 0.48, 0.60):
        S(cv, rect(x - 0.014, 0.34, x + 0.014, 0.92), vgrad('#7a5634', '#3a2616', 0.34, 0.92), bv=0.004, sh=0.3)
    segs = []
    for x0, x1 in ((0.06, 0.20), (0.20, 0.34), (0.34, 0.48), (0.48, 0.60)):
        segs += [((x0, 0.40), (x1, 0.62)), ((x1, 0.40), (x0, 0.62)), ((x0, 0.62), (x1, 0.62))]
    thin(cv, lines(segs, mw(0.010, 0.004)), darken(W, 0.15), sh=0.2)
    S(cv, rect(XL, 0.31, 0.64, 0.35), vgrad('#8a6040', '#5a3a22', 0.31, 0.35), bv=0.006, gl=0.2, sh=0.4)
    S(cv, poly([(0.26, 0.31), (0.44, 0.31), (0.42, 0.24), (0.28, 0.24)]), '#2a2a2a', bv=0.006, gl=0.2, sh=0.3)
    S(cv, union(*[ell(0.29 + 0.025 * i, 0.235 - 0.01 * (i % 2), 0.02, 0.016) for i in range(6)]), '#151518', bv=0.006, gl=0.6, sh=0.1)
    spoked_wheel(cv, 0.30, 0.31, 0.03, col='#3a2a1a', n=6)
    spoked_wheel(cv, 0.40, 0.31, 0.03, col='#3a2a1a', n=6)
    chute = poly([(0.56, 0.33), (0.62, 0.33), (0.80, 0.56), (0.75, 0.58)])
    S(cv, chute, vgrad('#8a6040', '#4a3020', 0.33, 0.58), bv=0.006, gl=0.2, sh=0.35)
    rng = cv.rng
    pts = [(0.78 + 0.03 * (rng.random() - 0.5), 0.58 + 0.12 * rng.random()) for _ in range(30)]
    S(cv, ells([(x, y, 0.008, 0.007) for x, y in pts]), '#1a1a1e', bv=0.002, gl=0.5, sh=0.1, ol=0.3)
    hull = poly([(0.60, 0.70), (0.99, 0.69), (0.94, 0.80), (0.65, 0.80)])
    S(cv, hull, vgrad('#6a4428', '#3a2414', 0.68, 0.80), bv=0.008, gl=0.3, sh=0.3)
    cv.over('#2a1a10', lines([((0.62, 0.74), (0.97, 0.735))], mw(0.006, 0.002)) * 0.6)
    S(cv, union(*[ell(0.68 + 0.04 * i, 0.69 - 0.012 * (i % 2), 0.03, 0.022) for i in range(7)]) * band(-9, 0.70), '#18181c', bv=0.006, gl=0.6, sh=0.1)
    thin(cv, line([(0.92, 0.69), (0.92, 0.42)], mw(0.012, 0.005)), '#5a3a22', sh=0.2)
    S(cv, rect(0.90, 0.44, 0.94, 0.52), '#c8b48a', bv=0.004, sh=0.2)


@building(ERA, 'forest', tod='day', horizon=0.48)
def hz_pottery_stone_works(cv):
    W = '#7a5634'
    S(cv, poly([(0.30, 0.30), (0.96, 0.30), (0.98, 0.36), (0.28, 0.36)]), vgrad('#6a4a2c', '#3a2616', 0.30, 0.36), bv=0.006, gl=0.2, sh=0.4)
    for x in (0.33, 0.62, 0.93):
        S(cv, rect(x - 0.013, 0.34, x + 0.013, 0.86), W, bv=0.004, sh=0.3)
    for y in (0.48, 0.62, 0.76):
        S(cv, rect(0.31, y, 0.95, y + 0.018), '#8a6440', bv=0.004, gl=0.2, sh=0.35)
        for x in np.arange(0.35, 0.92, 0.052):
            S(cv, rect(x, y - 0.042, x + 0.04, y), vgrad('#ffffff', '#c8d4dc', y - 0.042, y), bv=0.004, gl=0.4, sh=0.25, ol=0.4)
    S(cv, rect(0.02, 0.74, 0.30, 0.92), vgrad('#b0aca2', '#6a665e', 0.74, 0.92), bv=0.01, gl=0.25, sh=0.4)
    D(cv, rect(0.045, 0.765, 0.275, 0.84), '#dce8ea', depth=-1)
    cv.add('#ffffff', lines([((0.07, 0.79), (0.14, 0.79)), ((0.16, 0.81), (0.24, 0.81))], mw(0.006, 0.002)) * 0.5)
    for i, x in enumerate((0.40, 0.52, 0.64, 0.76, 0.88)):
        S(cv, rect(x, 0.86, x + 0.07, 0.90), vgrad('#ffffff', '#c8d4dc', 0.86, 0.9), bv=0.004, gl=0.4, sh=0.3, ol=0.4)
        S(cv, rect(x + 0.01, 0.82, x + 0.06, 0.86), vgrad('#ffffff', '#c8d4dc', 0.82, 0.86), bv=0.004, gl=0.4, sh=0.3, ol=0.4)


@building(ERA, 'town', tod='day', horizon=0.40)
def hz_shire_hall(cv):
    cobbles(cv, 0.80, '#8a8270', a=0.35)
    st = '#a8a296'
    S(cv, poly([(0.02, 0.44), (0.10, 0.27), (0.90, 0.27), (0.98, 0.44)]), vgrad('#7a8490', '#3a4250', 0.27, 0.44), bv=0.01, gl=0.35, sh=0.4)
    cv.over('#2a323c', lines([((x, 0.28), (x - 0.02, 0.44)) for x in np.arange(0.12, 0.92, 0.035)], mw(0.006, 0.002)) * poly([(0.02, 0.44), (0.10, 0.27), (0.90, 0.27), (0.98, 0.44)]) * 0.35)
    wall = rect(0.05, 0.43, 0.95, 0.80)
    S(cv, wall, vgrad(lighten(st, 0.08), darken(st, 0.2), 0.43, 0.80), bv=0.008, gl=0.15, sh=0.35)
    courses(cv, wall, 0.43, 0.80, 0.04, '#5a5448', a=0.35, w=mw(0.006, 0.0025), x0=0.05, x1=0.95)
    for x in (0.14, 0.29, 0.71, 0.86):
        gwin(cv, x, 0.48, 0.065, 0.22, col='#2a3240', tracery='#c8c2b4')
    D(cv, parch(0.5, 0.60, 0.17, 0.80, rise=0.10), '#2a1e16', depth=-1)
    cv.over('#5a3a22', rect(0.43, 0.62, 0.57, 0.80) * 0.6)
    S(cv, union(*[rect(0.5 - w, y, 0.5 + w, y + 0.03) for w, y in ((0.14, 0.80), (0.18, 0.83))]), '#b0aa9c', bv=0.004, gl=0.2, sh=0.35)
    crowd(cv, 0.08, 0.92, 0.95, 0.09, ['#3a6a3a', '#6a4a2a', '#4a5a6a', '#7a3a2a', '#2a5a3a', '#8a7a5a'], hats=('hair', 'coif', 'hair'))


@building(ERA, 'town', tod='dusk', horizon=0.62)
def hz_tolbooth(cv):
    cobbles(cv, 0.86, '#6a6058', a=0.35)
    st = '#9a948a'
    body = rect(0.22, 0.40, 0.84, 0.88)
    S(cv, body, vgrad(lighten(st, 0.05), darken(st, 0.25), 0.40, 0.88), bv=0.008, gl=0.15, sh=0.4)
    courses(cv, body, 0.40, 0.88, 0.045, '#4a463e', a=0.35, w=mw(0.006, 0.0025), x0=0.22, x1=0.84)
    steps = [(0.22 + 0.04 * i, 0.40 - 0.035 * i) for i in range(4)] + [(0.84 - 0.04 * i, 0.40 - 0.035 * i) for i in range(4)]
    for (x, y) in steps:
        S(cv, rect(x - 0.025, y - 0.04, x + 0.025, y + 0.004), st, bv=0.004, gl=0.2, sh=0.25)
    S(cv, poly([(0.34, 0.40), (0.34, 0.29), (0.72, 0.29), (0.72, 0.40)]), vgrad('#a8a296', '#6a665e', 0.29, 0.4), bv=0.006, sh=0.3)
    S(cv, rect(0.455, 0.18, 0.605, 0.62), hgrad('#b0aa9e', '#6a665e', 0.455, 0.605), bv=0.008, gl=0.2, sh=0.4)
    S(cv, poly([(0.445, 0.185), (0.53, 0.03), (0.615, 0.185)]), vgrad('#6a7480', '#2a3038', 0.03, 0.19), bv=0.008, gl=0.4, sh=0.4)
    thin(cv, line([(0.53, 0.035), (0.53, 0.0)], mw(0.008, 0.003)), GOLD, sh=0)
    S(cv, ell(0.53, 0.27, 0.05, 0.05), rgrad(0.52, 0.26, 0.06, '#fff2b0', '#c89a30'), bv=0.012, gl=0.7, sh=0.3)
    cv.over('#2a2018', lines([((0.53, 0.27), (0.53, 0.235)), ((0.53, 0.27), (0.555, 0.28))], mw(0.008, 0.003)))
    for x in (0.30, 0.76):
        D(cv, rect(x - 0.035, 0.48, x + 0.035, 0.58), '#ffd27a')
        cv.glow(rect(x - 0.035, 0.48, x + 0.035, 0.58), '#ffc860', 0.02, 0.5)
    for x in (0.30, 0.42, 0.66, 0.76):
        m = rect(x - 0.03, 0.68, x + 0.03, 0.78)
        D(cv, m, '#1a1814', depth=-1)
        cv.over('#6a6a70', lines([((x + dx, 0.68), (x + dx, 0.78)) for dx in (-0.015, 0.0, 0.015)] + [((x - 0.03, 0.73), (x + 0.03, 0.73))], mw(0.007, 0.0025)))
    D(cv, parch(0.53, 0.76, 0.07, 0.88, rise=0.04), '#3a2a1e', depth=-1)
    S(cv, poly([(0.06, 0.88), (0.22, 0.62), (0.26, 0.62), (0.26, 0.66), (0.12, 0.88)]), '#8a847a', bv=0.006, gl=0.2, sh=0.35)
    cv.over('#5a5448', lines([((0.06 + 0.04 * i, 0.88 - 0.065 * i), (0.12 + 0.04 * i, 0.88 - 0.065 * i)) for i in range(5)], mw(0.006, 0.002)) * 0.6)


@building(ERA, 'interior', horizon=0.58)
def hz_inheritance_reckoners_office(cv):
    cv.fill(vgrad('#e2cfa4', '#a88a5c', 0.0, 0.62))
    tex(cv, band(-1, 0.62), 0.12, 30)
    win = rarch(0.80, 0.20, 0.20, 0.46)
    D(cv, win, '#f4e8c8', depth=-1)
    lat = []
    for k in np.arange(-0.4, 0.4, 0.035):
        lat += [((0.70 + k, 0.10), (0.90 + k, 0.46)), ((0.90 - k, 0.10), (0.70 - k, 0.46))]
    cv.over('#5a3a1e', lines(lat, mw(0.008, 0.003)) * win * 0.9)
    D(cv, rarch(0.18, 0.24, 0.16, 0.50), '#c8b088', depth=-1)
    cv.over(vgrad('#9a2a2a', '#5a1414', 0.58, 1.0), band(0.58, 1.02))
    cv.over('#e0b040', lines([((XL, y), (XR, y)) for y in (0.64, 0.97)], mw(0.010, 0.004)) * 0.7)
    cv.over('#2a3a6a', union(*[regpoly(x, 0.805, 0.03, 4, 45) for x in np.arange(0.04, 1.0, 0.12)]) * 0.7)
    S(cv, rect(0.08, 0.56, 0.92, 0.62), vgrad('#8a5a30', '#5a3418', 0.56, 0.62), bv=0.008, gl=0.3, sh=0.4)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.02, 0.62, x + 0.02, 0.74), '#5a3418', bv=0.004, sh=0.3)
    for k in (-1, 1):
        pg = poly([(0.40, 0.33), (0.40 + k * 0.28, 0.31), (0.40 + k * 0.28, 0.58), (0.40, 0.60)])
        S(cv, pg, '#f4ecd4', bv=0.008, gl=0.2, sh=0.35)
        cv.over('#9a8a6a', lines([((0.40 + k * x, 0.33), (0.40 + k * x, 0.585)) for x in (0.10, 0.19)], mw(0.006, 0.002)) * pg * 0.8)
        dash = [((0.40 + k * (x + 0.012), y), (0.40 + k * (x + 0.06), y)) for x in (0.02, 0.11, 0.20) for y in np.arange(0.37, 0.57, 0.032)]
        cv.over('#2a2020', lines(dash, mw(0.008, 0.003)) * pg * 0.75)
    S(cv, rect(0.115, 0.585, 0.685, 0.605), '#3a5a3a', bv=0.004, sh=0.2)
    S(cv, union(ell(0.74, 0.545, 0.03, 0.018) * band(0.535, 9), rect(0.715, 0.51, 0.765, 0.55)), '#1e1e24', bv=0.008, gl=0.6, sh=0.3)
    thin(cv, line([(0.745, 0.52), (0.66, 0.30)], mw(0.012, 0.005)), '#b08a50', sh=0.3)
    scales(cv, 0.84, 0.44, 0.24, col=BRASS)


@building(ERA, 'interior', horizon=0.70)
def hz_gear_cutters_shop(cv):
    cv.add('#e8f2ff', blur(poly([(0.0, 0.0), (0.30, 0.0), (0.70, 0.70), (0.30, 0.70)]), 0.05) * 0.18)
    table_top(cv, 0.68, '#5a3a24')
    F = '#4a4e56'
    for x in (0.18, 0.66):
        S(cv, rect(x - 0.022, 0.12, x + 0.022, 0.74), hgrad('#6a7078', '#2a2e34', x - 0.022, x + 0.022), bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.14, 0.10, 0.70, 0.15), F, bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.14, 0.70, 0.70, 0.75), F, bv=0.008, gl=0.4, sh=0.4)
    thin(cv, line([(0.42, 0.15), (0.42, 0.25)], mw(0.016, 0.006)), '#8a9098', sh=0.2)
    S(cv, rect(0.36, 0.13, 0.48, 0.15), '#8a9098', bv=0.004, gl=0.6, sh=0.2)
    gear(cv, 0.42, 0.46, 0.46, col=BRASS, teeth=16, hole=0.2)
    S(cv, ell(0.42, 0.46, 0.04), '#5a5e66', bv=0.008, gl=0.7, sh=0.3)
    thin(cv, line([(0.42, 0.70), (0.42, 0.64)], mw(0.016, 0.006)), '#8a9098', sh=0.2)
    S(cv, ell(0.84, 0.48, 0.13, 0.13), rgrad(0.80, 0.44, 0.18, '#d8dde4', '#6a7078'), bv=0.02, gl=0.6, sh=0.45)
    for r, n in ((0.105, 24), (0.08, 18), (0.055, 12)):
        cv.over('#2a2e34', ells([(0.84 + r * math.cos(2 * math.pi * k / n), 0.48 + r * math.sin(2 * math.pi * k / n), 0.005, 0.005) for k in range(n)]) * 0.85)
    thin(cv, line([(0.84, 0.48), (0.95, 0.40)], mw(0.012, 0.005)), '#3a3e46', sh=0.2)
    for i, (x, a) in enumerate(((0.54, -8), (0.66, -4), (0.78, 6))):
        S(cv, rot(rect(x - 0.10, 0.85, x + 0.06, 0.875), a, x, 0.86), '#9aa0a8', bv=0.004, gl=0.7, sh=0.35)
        cv.over('#5a5e66', rot(lines([((xx, 0.85), (xx + 0.006, 0.875)) for xx in np.arange(x - 0.09, x + 0.05, 0.012)], mw(0.005, 0.0018)), a, x, 0.86) * 0.6)
        S(cv, rot(rrect(x + 0.06, 0.848, x + 0.12, 0.877, 0.01), a, x, 0.86), '#8a5a30', bv=0.006, gl=0.3, sh=0.3)


@building(ERA, 'coast', tod='day', horizon=0.42, water='#5a8aa0', clouds=0.4)
def hz_copperas_works(cv):
    cv.over(vgrad('#9a8a62', '#5a4a32', 0.52, 1.0), band(0.52, 1.02))
    rng = cv.rng
    beds = ((0.04, 0.70, 0.84, 0.95), (0.08, 0.66, 0.71, 0.79), (0.12, 0.62, 0.60, 0.665))
    for (x0, x1, y0, y1) in beds[::-1]:
        S(cv, rect(x0, y0, x1, y1), vgrad('#8a6040', '#4a3020', y0, y1), bv=0.006, gl=0.2, sh=0.4)
        inner = rect(x0 + 0.012, y0 + 0.008, x1 - 0.012, y1 - (y1 - y0) * 0.35)
        D(cv, inner, '#3a3632', depth=-1)
        n = int((x1 - x0) * (y1 - y0) * 9000)
        es = [(x0 + 0.02 + (x1 - x0 - 0.04) * rng.random(), y0 + 0.012 + (y1 - y0) * 0.5 * rng.random(), 0.004 + 0.01 * (y1 - y0) / 0.1, 0.003 + 0.007 * (y1 - y0) / 0.1) for _ in range(n)]
        cv.over('#24201e', ells(es) * inner * 0.8)
        cv.over('#a8582a', ells(es[::3]) * inner * 0.6)
        D(cv, rect(x1 - 0.008, y0 + 0.01, x1 + 0.03, y1 - 0.01), '#4aa070')
    S(cv, rect(0.02, 0.80, 0.08, 0.98), '#7a5634', bv=0.004, sh=0.3)
    for (x0, x1, y0, y1) in beds:
        thin(cv, line([(x0 + 0.02, y0 - 0.05), (x1 - 0.02, y0 - 0.05)], mw(0.014, 0.006)), '#7a5634', sh=0.3)
        cv.over('#9ad0e8', ells([(x, y0 - 0.02, 0.004, 0.008) for x in np.arange(x0 + 0.06, x1 - 0.04, 0.07)]) * 0.9)
    S(cv, rect(0.70, 0.50, 0.96, 0.94), vgrad('#a09482', '#5a5244', 0.50, 0.94), bv=0.008, gl=0.15, sh=0.4)
    courses(cv, rect(0.70, 0.50, 0.96, 0.94), 0.50, 0.94, 0.045, '#4a4236', a=0.35, w=mw(0.006, 0.0025), x0=0.70, x1=0.96)
    S(cv, poly([(0.67, 0.51), (0.83, 0.36), (0.99, 0.51)]), vgrad('#6a6a70', '#3a3a40', 0.36, 0.51), bv=0.01, gl=0.3, sh=0.4)
    D(cv, rarch(0.83, 0.74, 0.08, 0.94), '#1a1410', depth=-1)
    cv.glow(ell(0.83, 0.90, 0.03, 0.02), '#ff8a2a', 0.03, 0.8)
    S(cv, rect(0.86, 0.24, 0.91, 0.42), '#7a6a5a', bv=0.006, sh=0.3)
    smoke(cv, 0.88, 0.20, 0.09, n=5, col='#f4f4f2', a=0.75, drift=(-0.02, -0.05))
    smoke(cv, 0.76, 0.40, 0.06, n=4, col='#eef2f2', a=0.55, drift=(-0.03, -0.04))


@building(ERA, 'steppe', tod='day', horizon=0.42, ground='#d8c090')
def hz_tiltyard(cv):
    cv.over(vgrad('#e4cc98', '#b8945a', 0.42, 1.0), band(0.42, 1.02))
    S(cv, rect(XL, 0.30, XR, 0.46), vgrad('#8a6040', '#4a3020', 0.30, 0.46), bv=0.006, gl=0.2, sh=0.35)
    crowd(cv, XL + 0.02, XR - 0.02, 0.43, 0.07, ['#c8282a', '#2a4a9a', '#e8c048', '#3a7a3a', '#f2ead6', '#7a3a7a'], hats=('hair', 'coif', 'hair'))
    can = rect(XL, 0.20, XR, 0.27)
    S(cv, can, '#c8282a', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#2a4a9a', union(*[rect(x, 0.20, x + 0.05, 0.27) for x in np.arange(XL, XR, 0.10)]) * can)
    cv.over('#c8282a', ells([(x + 0.025, 0.27, 0.025, 0.012) for x in np.arange(XL, XR, 0.10)]) * band(0.27, 0.29))
    cv.over('#2a4a9a', ells([(x + 0.075, 0.27, 0.025, 0.012) for x in np.arange(XL, XR, 0.10)]) * band(0.27, 0.29))
    for x in np.arange(XL + 0.08, XR, 0.3):
        thin(cv, line([(x, 0.27), (x, 0.46)], mw(0.010, 0.004)), '#5a3a22', sh=0.2)
    A, P = mounted(cv, 0.74, 0.72, 0.40, mount='horse', d=-1, mcol='#5a4a42', coat='#2a4a9a', head='helmet', headc='#c8ccd2', gait='gallop', caparison='#2a4a9a', armour='#c8ccd2')
    hx, hy = P['a1'][1]
    lance(cv, hx + 0.06, hy + 0.01, hx - 0.42, hy + 0.04, mw(0.020, 0.008), col='#f2ead6', stripe='#2a4a9a')
    S(cv, rect(XL, 0.64, XR, 0.69), vgrad('#a07a4a', '#5a3a22', 0.64, 0.69), bv=0.006, gl=0.3, sh=0.4)
    for x in np.arange(XL + 0.04, XR, 0.16):
        S(cv, rect(x - 0.012, 0.64, x + 0.012, 0.74), '#6a4a2a', bv=0.004, sh=0.3)
    A, P = mounted(cv, 0.28, 0.94, 0.50, mount='horse', d=1, mcol='#f0ece4', coat='#c8282a', head='helmet', headc='#d8dce2', gait='gallop', caparison='#c8282a', armour='#d8dce2')
    hx, hy = P['a1'][1]
    lance(cv, hx - 0.08, hy + 0.01, hx + 0.48, hy + 0.05, mw(0.024, 0.010), col='#f2ead6', stripe='#c8282a')


@building(ERA, 'sea', tod='day', horizon=0.46, water='#2a8a74', clouds=0.3)
def hz_bell_divers_barge(cv):
    hull = poly([(0.06, 0.70), (0.80, 0.70), (0.76, 0.80), (0.10, 0.80)])
    S(cv, hull, vgrad('#7a5634', '#3a2414', 0.70, 0.80), bv=0.008, gl=0.3, sh=0.3)
    cv.over('#2a1a10', lines([((0.07, y), (0.79, y)) for y in (0.73, 0.76)], mw(0.006, 0.002)) * hull * 0.6)
    S(cv, rect(0.04, 0.68, 0.82, 0.705), '#8a6440', bv=0.004, gl=0.2, sh=0.25)
    cv.over('#1a5a4a', band(0.80, 1.02) * blur(rect(0.04, 0.80, 0.84, 0.88), 0.02) * 0.5)
    thin(cv, line([(0.28, 0.69), (0.28, 0.14)], mw(0.026, 0.011)), '#6a4a2c', sh=0.35)
    thin(cv, line([(0.28, 0.40), (0.84, 0.20)], mw(0.022, 0.009)), '#7a5634', sh=0.35)
    thin(cv, line([(0.28, 0.16), (0.84, 0.20)], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    thin(cv, lines([((0.28, 0.16), (0.08, 0.69)), ((0.28, 0.16), (0.46, 0.69))], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    thin(cv, line([(0.82, 0.21), (0.82, 0.38)], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    S(cv, rrect(0.36, 0.62, 0.50, 0.68, 0.015), '#8a6440', bv=0.008, gl=0.3, sh=0.3)
    thin(cv, lines([((0.36, 0.65), (0.33, 0.60)), ((0.50, 0.65), (0.53, 0.60))], mw(0.010, 0.004)), '#5a5a60', sh=0.1)
    bell(cv, 0.82, 0.48, 0.24, col='#b8824a')
    thin(cv, line(bez((0.82, 0.565), (0.72, 0.66), (0.90, 0.88), 16), mw(0.012, 0.005)), '#3a3a34', sh=0.15)
    cv.add('#ffffff', union(ring(0.86, 0.86, 0.06, 0.014, mw(0.006, 0.002)), ring(0.86, 0.86, 0.10, 0.022, mw(0.005, 0.002))) * 0.5)
    figure(cv, 0.43, 0.70, 0.22, d=1, pose='work', coat='#6a4a3a', legs='#3a2a20', hat='hood', hatc='#8a6a4a', skin=SKINS[2])


@building(ERA, 'town', tod='day', horizon=0.40, clouds=0.3)
def hz_polearm_smithy(cv):
    cobbles(cv, 0.82, '#7a6e5c', a=0.35)
    wall = rect(XL, 0.26, XR, 0.84)
    S(cv, wall, vgrad('#b4aa98', '#6a6254', 0.26, 0.84), bv=0.006, gl=0.1, sh=0.3)
    courses(cv, wall, 0.26, 0.84, 0.05, '#4a4438', a=0.35, w=mw(0.006, 0.0025))
    S(cv, poly([(XL, 0.29), (XL, 0.18), (XR, 0.22), (XR, 0.29)]), vgrad('#8a4a34', '#5a2a1a', 0.18, 0.29), bv=0.008, gl=0.2, sh=0.4)
    D(cv, rarch(0.14, 0.52, 0.20, 0.84), '#1a0e08', depth=-1)
    cv.glow(ell(0.14, 0.76, 0.07, 0.05), '#ff8a2a', 0.08, 1.0)
    S(cv, union(*[poly([(0.14 + k * 0.035 - 0.022, 0.84), (0.14 + k * 0.035, 0.72 - 0.03 * (k == 0)), (0.14 + k * 0.035 + 0.022, 0.84)]) for k in (-1, 0, 1)]), '#ffb040', bv=0.004, gl=0.5, sh=0, ol=0.3)
    for y in (0.40, 0.70):
        S(cv, rect(0.36, y, 0.96, y + 0.025), '#7a5634', bv=0.004, gl=0.2, sh=0.35)
    for i, x in enumerate(np.linspace(0.40, 0.92, 7)):
        pike(cv, x + 0.02, 0.86, x - 0.01, 0.12 + 0.02 * (i % 2), mw(0.012, 0.005))
    halberd(cv, 0.30, 0.97, 0.58, 0.26, 0.26)
    anvil(cv, 0.20, 0.90, 0.20, hammer=False)


@building(ERA, 'interior', horizon=0.52)
def hz_toothbrush_maker(cv):
    cv.fill(vgrad('#d2a874', '#8a6a44', 0.0, 0.52))
    tex(cv, band(-1, 0.52), 0.12, 30)
    for i, y in enumerate((0.14, 0.26)):
        S(cv, rect(0.06, y, 0.40, y + 0.02), '#6a4428', bv=0.004, gl=0.2, sh=0.35)
        for k in range(4):
            S(cv, rrect(0.09 + 0.08 * k, y - 0.08, 0.13 + 0.08 * k, y, 0.01), ('#e8dcc0', '#d8c8a8')[k % 2], bv=0.006, gl=0.3, sh=0.3)
    table_top(cv, 0.50, '#7a5232')
    rng = cv.rng
    S(cv, blobm(0.84, 0.60, 0.11, 0.05, rng, 0.25, 9) * band(-9, 0.63), '#4a3424', bv=0.02, gl=0.2, sh=0.4)
    cv.over('#2a1a10', lines([((0.74 + 0.2 * rng.random(), 0.56 + 0.06 * rng.random()), (0.74 + 0.2 * rng.random(), 0.56 + 0.06 * rng.random())) for _ in range(30)], mw(0.005, 0.0018)) * ell(0.84, 0.60, 0.11, 0.05) * 0.6)
    px, py = 0.30, 0.82
    for a in (-4, 14, 32):
        m = rot(rrect(px - 0.22, py - 0.022, px + 0.44, py + 0.022, 0.02), a, px, py)
        S(cv, m, vgrad('#fbf6e8', '#c8b898', py - 0.03, py + 0.03), bv=0.01, gl=0.4, sh=0.4)
        tx = px + 0.33
        tuft = rot(rect(tx - 0.085, py - 0.07, tx + 0.09, py - 0.02), a, px, py)
        S(cv, tuft, '#3a2a1e', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
        cv.over('#7a5a40', rot(lines([((xx, py - 0.068), (xx, py - 0.024)) for xx in np.arange(tx - 0.08, tx + 0.09, 0.014)], mw(0.005, 0.002)), a, px, py) * 0.7)
    S(cv, rect(px - 0.04, py - 0.06, px - 0.022, py + 0.04), '#c8a060', bv=0.003, gl=0.3, sh=0.2, ol=0.45)
    S(cv, rect(px - 0.004, py - 0.08, px + 0.014, py + 0.035), '#c8a060', bv=0.003, gl=0.3, sh=0.2, ol=0.45)


@building(ERA, 'country', tod='dawn', horizon=0.60)
def hz_destrier_stud(cv):
    S(cv, rect(XL, 0.42, XR, 0.62), vgrad('#a08060', '#6a5038', 0.42, 0.62), bv=0.006, gl=0.1, sh=0.3)
    cv.over('#5a3a22', lines([((x, 0.42), (x, 0.62)) for x in np.arange(XL, XR, 0.03)], mw(0.006, 0.002)) * rect(XL, 0.42, XR, 0.62) * 0.4)
    for x in (0.12, 0.36, 0.60, 0.84):
        D(cv, rect(x - 0.06, 0.47, x + 0.06, 0.62), '#2a1a10', depth=-1)
        D(cv, rect(x - 0.06, 0.47, x + 0.06, 0.52), '#6a4a2c')
    S(cv, poly([(XL, 0.43), (XL, 0.30), (XR, 0.30), (XR, 0.43)]), vgrad('#b0583a', '#6a2a1a', 0.30, 0.43), bv=0.008, gl=0.25, sh=0.4)
    cv.over('#5a2414', lines([((XL, y), (XR, y)) for y in np.arange(0.33, 0.43, 0.025)], mw(0.006, 0.0022)) * 0.4)
    for y in (0.70, 0.78):
        S(cv, rect(XL, y, XR, y + 0.018), '#9a7a52', bv=0.004, gl=0.2, sh=0.35)
    for x in np.arange(XL + 0.04, XR, 0.22):
        S(cv, rect(x - 0.014, 0.66, x + 0.014, 0.84), '#6a4a2c', bv=0.004, sh=0.3)
    A = horse(cv, 0.42, 0.95, 0.50, d=1, col='#3a2418', legs='trot', head='high', tail='swish', mane='#120a06')
    mx, my = A['mouth']
    P = figure(cv, 0.88, 0.97, 0.36, d=-1, pose='hold', coat='#5a6a3a', legs='#4a3a2a', hat='hair', skin=SKINS[1])
    hx, hy = P['a1'][1]
    thin(cv, line(bez((mx, my), ((mx + hx) / 2, max(my, hy) + 0.05), (hx, hy), 10), mw(0.008, 0.003)), '#c8a060', sh=0.1)


# ===================================================================================== National Wonders
# (decision 16: every National Wonder has a splash too - one scene function, the icon and the splash branch)
def lion_banner(cv, bx, by, k=1.0):
    """A crimson banner with a gold winged lion passant; (bx, by) = top-left corner, k = scale (1 = 0.30 wide)."""
    X = lambda x: bx + (x - 0.09) * k
    Y = lambda y: by + (y - 0.09) * k
    P = lambda pts: [(X(x), Y(y)) for x, y in pts]
    E = lambda x, y, rx, ry: ell(X(x), Y(y), rx * k, ry * k)
    R = lambda x0, y0, x1, y1: rect(X(x0), Y(y0), X(x1), Y(y1))
    thin(cv, line([(X(0.06), Y(0.08)), (X(0.42), Y(0.08))], mw(0.014, 0.006)), GOLD, sh=0.2)
    S(cv, poly(P([(0.09, 0.09), (0.39, 0.09), (0.39, 0.48), (0.24, 0.56), (0.09, 0.48)])), vgrad('#c8283a', '#7a1420', Y(0.09), Y(0.56)), bv=0.01 * k, gl=0.25, sh=0.4)
    lion = union(E(0.23, 0.32, 0.085, 0.035), E(0.32, 0.27, 0.05, 0.055), E(0.335, 0.285, 0.03, 0.022),
                 *[R(x - 0.011, 0.32, x + 0.011, 0.41) for x in (0.165, 0.20, 0.26, 0.295)],
                 poly(P([(0.20, 0.30), (0.13, 0.15), (0.18, 0.17), (0.20, 0.13), (0.24, 0.17), (0.28, 0.27)])),
                 line(bez((X(0.15), Y(0.32)), (X(0.10), Y(0.28)), (X(0.12), Y(0.22)), 8), mw(0.010, 0.004)))
    S(cv, lion, '#f0c040', bv=0.006 * k, gl=0.5, sh=0.25, ol=0.5)
    cv.over('#a87a10', lines([((X(0.15), Y(0.17)), (X(0.25), Y(0.25))), ((X(0.17), Y(0.15)), (X(0.24), Y(0.22)))], mw(0.006, 0.002)) * 0.6)
    cv.over('#f0c040', union(*[line([(X(0.09 + 0.015 * i), Y(0.48 + 0.08 * min(i, 20 - i) / 10)), (X(0.09 + 0.015 * i), Y(0.50 + 0.08 * min(i, 20 - i) / 10))], mw(0.008, 0.003)) for i in range(21)]) * 0.8)


def archive_shelf(cv, x0, x1, y0, y1, rng, n=5):
    """A tall wooden press of an archive: shelves of bound registers alternating with bundles of rolled deeds whose
    red wax seals hang below the shelf edge."""
    S(cv, rect(x0 - 0.01, y0 - 0.02, x1 + 0.01, y1 + 0.02), '#5a3a22', bv=0.008, gl=0.2, sh=0.45)
    D(cv, rect(x0 + 0.01, y0, x1 - 0.01, y1), '#2a1a10', depth=-1)
    ys = np.linspace(y0, y1, n + 1)
    for j in range(n):
        ya, yb = ys[j], ys[j + 1]
        S(cv, rect(x0, yb - 0.016, x1, yb), '#7a5232', bv=0.004, gl=0.2, sh=0.3)
        if j % 2 == 0:
            x = x0 + 0.015
            while x < x1 - 0.03:
                w = 0.025 + 0.012 * rng.random()
                h = (yb - ya) * (0.7 + 0.18 * rng.random())
                c = ('#7a3a22', '#5a3a2a', '#8a5a30', '#3a4a3a', '#6a2a22')[int(rng.random() * 5)]
                S(cv, rect(x, yb - 0.016 - h, x + w, yb - 0.016), hgrad(lighten(c, 0.2), darken(c, 0.2), x, x + w), bv=0.004, gl=0.3, sh=0.2, ol=0.5)
                D(cv, rect(x, yb - 0.016 - h * 0.8, x + w, yb - 0.016 - h * 0.72), '#d8b860')
                x += w + 0.004
        else:
            # rolled deeds lying in piles, seen from the side: cream cylinders with darker ends, a cord and a red seal
            r = (yb - ya) * 0.13
            L = min(0.11, (x1 - x0) * 0.42)
            nk = max(1, int((x1 - x0) / (L + 0.03)))
            gap = (x1 - x0 - nk * L) / (nk + 1)
            for k in range(nk):
                px0 = x0 + gap + k * (L + gap)
                for row, cnt in enumerate((3, 2, 1)):
                    for q in range(cnt):
                        yy = yb - 0.016 - r - row * r * 1.75
                        xx = px0 + (q - (cnt - 1) / 2.0) * 0.0 + (row % 2) * 0.004
                        S(cv, rrect(xx, yy - r, xx + L, yy + r, r), vgrad('#f6ecd0', '#c8b488', yy - r, yy + r), bv=r * 0.4, gl=0.3, sh=0.3, ol=0.5)
                        D(cv, ell(xx + L - r * 0.3, yy, r * 0.35, r * 0.85), '#b09a6a')
                    if cnt == 1:
                        break
                cv.over('#a8202a', rect(px0 + L * 0.45, yb - 0.016 - r * 2 - r * 1.75 * 2, px0 + L * 0.45 + 0.006, yb - 0.016) * 0.9)
                thin(cv, line([(px0 + L * 0.47, yb - 0.016), (px0 + L * 0.47, yb + 0.02)], mw(0.006, 0.002)), '#a8202a', sh=0.1)
                S(cv, ell(px0 + L * 0.47, yb + 0.03, 0.014, 0.014), '#b81e1e', bv=0.004, gl=0.6, sh=0.25)


def _privy_scene(cv):
    """Splash: the vaulted floor of the white keep, bays of harness, racks of halberds and swords, two clerks
    counting by lantern light under a royal banner."""
    stone_wall_bg(cv, '#e4ddcc', y1=0.82, h=0.06)
    flags_floor(cv, 0.82, '#b8b0a0')
    cv.mul(blur(band(-1, 0.08), 0.05), 0.5)
    for cx in (-0.04, 0.50, 1.04):
        m = parch(cx, 0.36, 0.44, 0.82, rise=0.26)
        S(cv, m, vgrad('#bcb4a4', '#8a8272', 0.10, 0.82), bv=0.0, gl=0.0, sh=0.0, ol=0.5, depth=-1)
        cv.over('#ffffff', arc(cx, 0.36, 0.22, 0.26, 180, 360, 0.006) * 0.3)
        for k in (-1, 0, 1):
            suit(cv, cx + k * 0.13, 0.80, 0.34)
    for px in (0.23, 0.77):
        S(cv, rect(px - 0.035, -0.02, px + 0.035, 0.82), hgrad('#f4f0e6', '#a8a090', px - 0.035, px + 0.035), bv=0.01, gl=0.3, sh=0.35)
        S(cv, rect(px - 0.10, 0.60, px + 0.10, 0.615), '#6a4428', bv=0.003, gl=0.2, sh=0.3)
        for dx in (-0.075, -0.045, 0.045, 0.075):
            halberd(cv, px + dx, 0.90, px + dx, 0.30, 0.06, steel='#e0e6ee')
    for x0 in (-0.29, 1.15):
        S(cv, rect(x0, 0.52, x0 + 0.14, 0.54), '#6a4428', bv=0.003, sh=0.3)
        for x in np.arange(x0 + 0.015, x0 + 0.14, 0.03):
            sword(cv, x, 0.66, 0.30, ang=180)
    ban = poly([(0.42, 0.03), (0.58, 0.03), (0.58, 0.27), (0.50, 0.32), (0.42, 0.27)])
    S(cv, ban, vgrad('#c8202a', '#7a1018', 0.03, 0.32), bv=0.008, gl=0.25, sh=0.4)
    crown(cv, 0.50, 0.15, 0.11, col=GOLD)
    cv.add('#ffc870', blur(ell(0.50, 0.82, 0.32, 0.16), 0.06) * 0.35)
    for (x, d, c) in ((0.27, 1, '#3a3a4a'), (0.73, -1, '#5a2a2a')):
        figure(cv, x, 0.99, 0.30, d=d, pose='sit', coat=c, legs=darken(c, 0.2), hat='coif' if d > 0 else 'hair', skin=SKINS[1])
    S(cv, rect(0.32, 0.81, 0.68, 0.845), '#6a4428', bv=0.004, gl=0.3, sh=0.4)
    for x in (0.35, 0.65):
        S(cv, rect(x - 0.012, 0.845, x + 0.012, 0.98), '#4a2e1a', bv=0.003, sh=0.3)
    book(cv, 0.40, 0.80, 0.10, cover='#5a2a1a', open_=True)
    book(cv, 0.60, 0.80, 0.10, cover='#2a3a5a', open_=True)
    S(cv, rect(0.485, 0.73, 0.515, 0.80), '#ffe08a', bv=0.004, gl=0.6, sh=0.2)
    S(cv, poly([(0.48, 0.73), (0.50, 0.71), (0.52, 0.73)]), '#3a3a3a', bv=0.002, sh=0.1)
    cv.glow(rect(0.485, 0.73, 0.515, 0.80), '#ffc860', 0.05, 0.9)
    S(cv, poly([(0.62, 0.82), (0.66, 0.79), (0.70, 0.82)]), '#c8ccd2', bv=0.003, gl=0.7, sh=0.2)


@wonder(ERA, 'hall', national=True, people='none')
def hz_privy_wardrobe(cv):
    if not ICON:
        _privy_scene(cv)
        return
    stone_wall_bg(cv, '#e4ddcc', y1=0.80, h=0.07)
    flags_floor(cv, 0.80, '#b8b0a0')
    for cx in (0.27, 0.73):
        m = parch(cx, 0.36, 0.36, 0.80, rise=0.24)
        S(cv, m, vgrad('#b8b0a0', '#8a8272', 0.12, 0.80), bv=0.0, gl=0.0, sh=0.0, ol=0.5, depth=-1)
        cv.over('#ffffff', arc(cx, 0.36, 0.20, 0.24, 180, 360, mw(0.016, 0.006)) * 0.3)
        S(cv, union(rect(cx - 0.16, 0.30, cx + 0.16, 0.34), ells([(cx - 0.14 + 0.04 * i, 0.34, 0.02, 0.014) for i in range(8)]) * band(0.33, 0.36)), '#a8202a', bv=0.004, gl=0.3, sh=0.3)
        suit(cv, cx, 0.82, 0.46)
    S(cv, rect(0.47, 0.06, 0.53, 0.80), hgrad('#f0ebe0', '#a8a090', 0.47, 0.53), bv=0.01, gl=0.3, sh=0.3)
    S(cv, rect(0.06, 0.62, 0.94, 0.645), '#6a4428', bv=0.004, gl=0.2, sh=0.35)
    for i, x in enumerate(np.linspace(0.08, 0.92, 9)):
        if abs(x - 0.27) < 0.05 or abs(x - 0.73) < 0.05:
            continue
        halberd(cv, x, 0.96, x, 0.30, 0.10, steel='#e0e6ee')
    S(cv, poly([(0.40, 0.80), (0.60, 0.80), (0.70, 1.02), (0.30, 1.02)]), vgrad('#b02028', '#6a1018', 0.8, 1.0), bv=0.004, gl=0.2, sh=0.0, ol=0.4)


def _lagoon_window(cv, wx, top, w, bot, boats=True):
    """A tall stone window onto the lagoon: the walled island hospital with its church and a cypress, boats off the quay."""
    S(cv, union(parch(wx, top + w * 0.6, w, bot, rise=w * 0.6), rect(wx - w * 0.6, bot, wx + w * 0.6, bot + 0.03)), '#e8dcc0', bv=0.01, gl=0.3, sh=0.4)
    inner = parch(wx, top + w * 0.6 + 0.01, w * 0.84, bot - 0.01, rise=w * 0.5)
    hz_ = top + (bot - top) * 0.62
    cv.over(vgrad('#a8d0ec', '#eef4f4', top, hz_), inner)
    cv.over(vgrad('#5aa08a', '#2a6a5a', hz_, bot), inner * band(hz_, 9))
    s = w
    S(cv, ell(wx, hz_ + 0.01, s * 0.42, s * 0.06) * inner, '#7a8a5a', bv=0.003, sh=0.1, ol=0.3)
    S(cv, rect(wx - s * 0.36, hz_ - s * 0.10, wx + s * 0.36, hz_ + 0.005) * inner, '#d89a7a', bv=0.003, gl=0.2, sh=0.2, ol=0.35)
    S(cv, rect(wx - s * 0.18, hz_ - s * 0.26, wx + s * 0.14, hz_ - s * 0.09) * inner, '#c8785a', bv=0.003, gl=0.2, sh=0.2, ol=0.35)
    D(cv, poly([(wx - s * 0.20, hz_ - s * 0.25), (wx - s * 0.02, hz_ - s * 0.36), (wx + s * 0.16, hz_ - s * 0.25)]) * inner, '#9a4a34')
    S(cv, rect(wx + s * 0.20, hz_ - s * 0.42, wx + s * 0.27, hz_ - s * 0.09) * inner, '#c8785a', bv=0.003, sh=0.2, ol=0.35)
    S(cv, ell(wx - s * 0.30, hz_ - s * 0.18, s * 0.035, s * 0.14) * inner, '#2a5a2a', bv=0.003, sh=0.1, ol=0.3)
    if boats:
        for (dx, dy) in ((-0.22, 0.10), (0.18, 0.16)):
            S(cv, poly([(wx + s * dx - s * 0.12, hz_ + s * dy), (wx + s * dx + s * 0.12, hz_ + s * dy - 0.006), (wx + s * dx + s * 0.08, hz_ + s * dy + 0.012), (wx + s * dx - s * 0.08, hz_ + s * dy + 0.012)]) * inner, '#1e1a1a', bv=0.002, sh=0.1, ol=0.3)
    cv.over('#e8dcc0', line([(wx, top), (wx, bot)], mw(0.012, 0.005)) * inner)


def _magis_scene(cv):
    """Splash: the council chamber, magistrates in crimson at the table of ledgers and seals, the lion banner, the
    island hospital on the lagoon through the tall windows."""
    cv.fill(vgrad('#8a2a2e', '#4a1418', 0.0, 0.84))
    cv.over('#a8383c', union(*[regpoly(x + 0.05 * (j % 2), 0.05 + 0.1 * j, 0.025, 4, math.pi / 4) for x in np.arange(XL, XR, 0.1) for j in range(9)]) * band(-1, 0.84) * 0.5)
    fl = band(0.84, 1.02)
    cv.over('#e8dcc8', fl)
    cv.over('#8a2a2e', union(*[regpoly(x + 0.05 * (j % 2), 0.86 + 0.05 * j, 0.03, 4, math.pi / 4) for x in np.arange(XL, XR, 0.1) for j in range(4)]) * fl * 0.8)
    for wx in (-0.06, 1.06):
        _lagoon_window(cv, wx, 0.08, 0.30, 0.64)
    lion_banner(cv, 0.355, 0.04, 0.96)
    for i, x in enumerate((0.20, 0.35, 0.65, 0.80)):
        figure(cv, x, 0.97, 0.44, d=1 if x < 0.5 else -1, pose='sit', coat='#a01c28', robe='#a01c28', hat='skull', hatc='#5a0e14', skin=SKINS[i % 3])
    figure(cv, 0.50, 0.95, 0.40, d=1, pose='sit', coat='#b82a30', robe='#b82a30', hat='skull', hatc='#e0b040', skin=SKINS[1])
    S(cv, rect(0.08, 0.74, 0.92, 0.775), '#5a2a1a', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(0.09, 0.765, 0.91, 0.95), vgrad('#a82030', '#5a1018', 0.765, 0.95), bv=0.006, gl=0.2, sh=0.4)
    D(cv, rect(0.09, 0.93, 0.91, 0.95), '#e0b040')
    for (x, c) in ((0.26, '#3a2a1a'), (0.56, '#2a3a5a')):
        book(cv, x, 0.735, 0.12, cover=c, open_=True)
    for x in (0.40, 0.72):
        S(cv, ell(x, 0.745, 0.03, 0.012), '#d8b040', bv=0.004, gl=0.7, sh=0.3)
        S(cv, rect(x - 0.008, 0.70, x + 0.008, 0.745), '#5a3418', bv=0.003, sh=0.2)
    for (x, d, pose) in ((-0.16, 1, 'point'), (1.16, -1, 'hold')):
        figure(cv, x, 0.98, 0.46, d=d, pose=pose, coat='#a01c28', robe='#a01c28', hat='skull', hatc='#5a0e14', skin=SKINS[2])


@wonder(ERA, 'interior', national=True, people='none')
def hz_magistracy_of_health(cv):
    if not ICON:
        _magis_scene(cv)
        return
    cv.fill(vgrad('#8a2a2e', '#4a1418', 0.0, 0.66))
    cv.over('#a8383c', union(*[regpoly(x + 0.05 * (j % 2), 0.05 + 0.1 * j, 0.025, 4, math.pi / 4) for x in np.arange(XL, XR, 0.1) for j in range(7)]) * band(-1, 0.66) * 0.5)
    _lagoon_window(cv, 0.74, 0.10, 0.30, 0.62, boats=False)
    lion_banner(cv, 0.09, 0.09, 1.0)
    S(cv, rect(XL, 0.64, XR, 1.02), vgrad('#a82030', '#5a1018', 0.64, 1.0), bv=0.006, gl=0.2, sh=0.4)
    D(cv, rect(XL, 0.64, XR, 0.665), '#e0b040')
    book(cv, 0.36, 0.78, 0.42, cover='#3a2a1a', open_=True)
    S(cv, ell(0.74, 0.86, 0.07, 0.025), '#c8a040', bv=0.006, gl=0.7, sh=0.35)
    S(cv, rect(0.72, 0.72, 0.76, 0.85), '#5a3418', bv=0.006, gl=0.3, sh=0.3)
    S(cv, ell(0.74, 0.715, 0.03, 0.025), '#5a3418', bv=0.006, gl=0.3, sh=0.2)
    S(cv, ell(0.88, 0.90, 0.035, 0.022), '#b02020', bv=0.006, gl=0.5, sh=0.3)


def rods_on(cv, cx, cy, w, n=3, col='#f0d070'):
    """A few counting rods laid on a low table top (splash scale)."""
    for k in range(n):
        x = cx - w * 0.3 + w * 0.3 * k
        if k % 2:
            S(cv, rect(x - w * 0.12, cy - 0.003, x + w * 0.12, cy + 0.003), col, bv=0.002, gl=0.5, sh=0.2, ol=0.4)
        else:
            S(cv, union(rect(x - 0.003, cy - 0.008, x + 0.003, cy + 0.008), rect(x + 0.007, cy - 0.008, x + 0.013, cy + 0.008)), col, bv=0.002, gl=0.5, sh=0.2, ol=0.4)


def _school_scene(cv):
    """Splash: the academy courtyard - a red-pillared hall under a curved tile roof, a ginkgo, scholars kneeling at low
    lacquer tables with counting rods, the master reading from a string-bound canon."""
    cv.fill(vgrad('#6aa8e0', '#e4f0f4', 0.0, 0.58))
    S(cv, rect(XL, 0.54, XR, 0.62), vgrad('#c8c0b0', '#8a8478', 0.54, 0.62), bv=0.006, gl=0.2, sh=0.35)
    S(cv, rect(XL, 0.30, XR, 0.555), '#f2ead8', bv=0.004, sh=0.2)
    for x in np.arange(XL + 0.02, XR, 0.18):
        pm = rect(x + 0.035, 0.34, x + 0.145, 0.545)
        D(cv, pm, '#f8f0dc')
        cv.over('#6a3a1e', lines([((xx, 0.34), (xx, 0.545)) for xx in np.arange(x + 0.045, x + 0.145, 0.02)] + [((x + 0.035, yy), (x + 0.145, yy)) for yy in np.arange(0.35, 0.545, 0.025)], 0.003) * pm * 0.8)
    for x in np.arange(XL + 0.02, XR + 0.01, 0.18):
        S(cv, rect(x - 0.016, 0.30, x + 0.016, 0.56), hgrad('#e8503a', '#8a1e14', x - 0.016, x + 0.016), bv=0.008, gl=0.5, sh=0.35)
    S(cv, rect(XL, 0.27, XR, 0.31), '#2a6a6a', bv=0.004, gl=0.3, sh=0.3)
    cv.over('#e0b040', union(*[rect(x, 0.283, x + 0.04, 0.297) for x in np.arange(XL, XR, 0.09)]) * 0.8)
    roof = poly([(XL - 0.02, 0.24)] + [(x, 0.29 - 0.05 * ((x - 0.5) / 0.9) ** 4) for x in np.linspace(XL, XR, 30)] + [(XR + 0.02, 0.24), (XR - 0.05, 0.10), (XL + 0.05, 0.10)])
    S(cv, roof, vgrad('#6a707a', '#2a2e36', 0.10, 0.29), bv=0.01, gl=0.35, sh=0.45)
    cv.over('#1e2228', lines([((x, 0.105), (x + (x - 0.5) * 0.06, 0.28)) for x in np.arange(XL, XR, 0.022)], 0.0025) * roof * 0.6)
    S(cv, rect(XL + 0.04, 0.085, XR - 0.04, 0.11), '#3a3e46', bv=0.004, gl=0.4, sh=0.3)
    for x in (XL + 0.05, XR - 0.05):
        S(cv, poly([(x - 0.02, 0.11), (x, 0.05), (x + 0.02, 0.11)]), '#3a3e46', bv=0.004, sh=0.2)
    gx = 1.08
    S(cv, taper([(gx, 0.64), (gx - 0.01, 0.42), (gx + 0.02, 0.26)], 0.045, 0.022), '#5a4030', bv=0.01, sh=0.3)
    rng = cv.rng
    crownm = union(*[ell(gx + 0.20 * (rng.random() - 0.5), 0.14 + 0.26 * rng.random(), 0.06 + 0.04 * rng.random(), 0.05 + 0.03 * rng.random()) for _ in range(16)])
    S(cv, crownm, vgrad('#f4d040', '#c89a20', 0.05, 0.45), bv=0.02, gl=0.3, sh=0.3)
    tex(cv, crownm, 0.25, 60)
    pv = band(0.62, 1.02)
    cv.over(vgrad('#d0c8b8', '#8a8478', 0.62, 1.0), pv)
    cv.over('#7a7468', lines([((XL, y), (XR, y)) for y in np.arange(0.66, 1.0, 0.05)] + [((0.5 + k * 0.08, 0.62), (0.5 + k * 0.2, 1.02)) for k in range(-14, 15)], 0.002) * pv * 0.5)
    robes = ('#2a4a7a', '#3a6a5a', '#5a4a7a', '#2a5a6a', '#6a5a3a', '#3a4a6a', '#4a6a8a', '#5a3a3a')
    seats = [(-0.12, 0.74, 1, 0.24), (0.12, 0.74, 1, 0.24), (0.88, 0.74, -1, 0.24), (1.12, 0.74, -1, 0.24),
             (-0.06, 0.95, 1, 0.32), (0.22, 0.95, 1, 0.32), (0.78, 0.95, -1, 0.32), (1.06, 0.95, -1, 0.32)]
    for i, (x, b, d, s) in enumerate(seats):
        figure(cv, x, b, s, d=d, pose='kneel', coat=robes[i], robe=robes[i], hat='futou', hatc='#141414', skin=SKINS[i % 3])
        tx = x + d * s * 0.42
        S(cv, rect(tx - s * 0.20, b - s * 0.30, tx + s * 0.20, b - s * 0.26), '#1a1416', bv=0.004, gl=0.7, sh=0.35)
        for k in (-1, 1):
            S(cv, rect(tx + k * s * 0.16 - 0.006, b - s * 0.26, tx + k * s * 0.16 + 0.006, b), '#1a1416', bv=0.002, sh=0.2)
        rods_on(cv, tx, b - s * 0.285, s * 0.36)
    P = figure(cv, 0.50, 0.90, 0.40, d=-1, pose='hold', coat='#8a2a24', robe='#8a2a24', hat='futou', hatc='#141414', skin=SKINS[1])
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.05, hy - 0.035, hx + 0.01, hy + 0.01), '#2a3a6a', bv=0.004, gl=0.3, sh=0.3)
    cv.over('#f2ead6', ells([(hx + 0.002, hy - 0.03 + 0.012 * k, 0.003, 0.003) for k in range(4)]))


@wonder(ERA, 'interior', national=True, people='none', horizon=0.55)
def hz_imperial_school_of_mathematics(cv):
    if not ICON:
        _school_scene(cv)
        return
    cv.fill(vgrad('#efe4cc', '#b8a888', 0.0, 0.56))
    win = rect(0.30, 0.08, 0.70, 0.40)
    S(cv, win, '#4a2a1a', bv=0.006, gl=0.2, sh=0.35)
    D(cv, rect(0.32, 0.10, 0.68, 0.38), '#f4ecd4', depth=-1)
    lat = [((x, 0.10), (x, 0.38)) for x in np.arange(0.32, 0.69, 0.04)] + [((0.32, y), (0.68, y)) for y in np.arange(0.10, 0.39, 0.04)]
    cv.over('#4a2a1a', lines(lat, mw(0.008, 0.003)) * 0.9)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.05, -0.02, x + 0.05, 0.60), hgrad('#e8503a', '#8a1e14', x - 0.05, x + 0.05), bv=0.02, gl=0.5, sh=0.4)
    S(cv, rect(XL, 0.0, XR, 0.05), '#5a2a1a', bv=0.006, sh=0.35)
    tab = poly([(-0.10, 1.02), (1.10, 1.02), (0.90, 0.54), (0.10, 0.54)])
    S(cv, tab, vgrad('#3a3436', '#0e0c0e', 0.54, 1.0), bv=0.01, gl=0.8, sh=0.4)
    D(cv, poly([(0.10, 0.54), (0.90, 0.54), (0.905, 0.56), (0.095, 0.56)]), '#b02a1e')
    cv.add('#ffffff', blur(poly([(0.20, 0.58), (0.40, 0.58), (0.30, 0.98), (0.05, 0.98)]), 0.03) * 0.10)
    ROD = '#f0d070'
    digits = [[3, 0, 7, 2], [5, 1, 4, 8], [9, 6, 0, 3]]
    for j, row in enumerate(digits):
        y = 0.63 + 0.12 * j
        sx = 1.0 + 0.25 * j
        for i, dgt in enumerate(row):
            cx = 0.5 + (i - 1.5) * 0.17 * sx
            hh = 0.035 * sx
            g = 0.016 * sx
            rods = []
            vertical = (i + j) % 2 == 0
            n5, n1 = divmod(dgt, 5)
            if vertical:
                for k in range(n1):
                    x = cx + (k - (n1 - 1) / 2) * g
                    rods.append(rect(x - 0.004 * sx, y - hh, x + 0.004 * sx, y + hh))
                if n5:
                    rods.append(rect(cx - 0.04 * sx, y - hh - 0.012 * sx, cx + 0.04 * sx, y - hh - 0.004 * sx))
            else:
                for k in range(n1):
                    yy = y + (k - (n1 - 1) / 2) * g * 0.8
                    rods.append(rect(cx - 0.045 * sx, yy - 0.004 * sx, cx + 0.045 * sx, yy + 0.004 * sx))
                if n5:
                    rods.append(rect(cx - 0.004 * sx, y - hh - 0.01, cx + 0.004 * sx, y + hh + 0.01))
            if rods:
                S(cv, union(*rods), ROD, bv=0.003, gl=0.5, sh=0.4, ol=0.45)
    for k in range(3):
        y = 0.50 - 0.045 * k
        S(cv, rect(0.70 + 0.01 * k, y - 0.04, 0.95 - 0.01 * k, y), '#2a3a6a', bv=0.006, gl=0.3, sh=0.35)
        D(cv, rect(0.70 + 0.01 * k, y - 0.012, 0.95 - 0.01 * k, y), '#f2ead6')
        cv.over('#f2ead6', ells([(0.72 + 0.01 * k, yy, 0.003, 0.003) for yy in np.linspace(y - 0.035, y - 0.015, 3)]))
        D(cv, rect(0.88 - 0.01 * k, y - 0.036, 0.92 - 0.01 * k, y - 0.016), '#e8dcc0')


def barber_pole(cv, x, top, bot, w):
    pole = rrect(x - w / 2, top, x + w / 2, bot, w * 0.4)
    S(cv, pole, '#f6f2ea', bv=w * 0.4, gl=0.6, sh=0.4)
    stripes = union(*[poly([(x - w / 2 - 0.005, y), (x + w / 2 + 0.005, y - w), (x + w / 2 + 0.005, y - w / 2), (x - w / 2 - 0.005, y + w / 2)]) for y in np.arange(top + w * 0.5, bot + w, w * 1.15)])
    cv.over('#c8282a', stripes * pole)
    cv.add('#ffffff', blur(rect(x - w * 0.28, top + 0.01, x - w * 0.08, bot - 0.01), 0.006) * 0.35)
    S(cv, ell(x, top - w * 0.1, w * 0.55, w * 0.5), GOLD, bv=w * 0.15, gl=0.8, sh=0.3)
    S(cv, ell(x, bot + w * 0.1, w * 0.55, w * 0.4), GOLD, bv=w * 0.15, gl=0.8, sh=0.3)


def _barber_scene(cv):
    """Splash: the livery hall - oak panelling, tall leaded windows, the painted charter scene, the striped pole by the
    door, a lecturer at the central table with an anatomical skeleton, gowned barbers and surgeons around."""
    wood_wall(cv, '#6a4428', y1=0.80)
    cv.over(vgrad('#7a5a3a', '#3a2a1a', 0.80, 1.0), band(0.80, 1.02))
    cv.over('#2a1a10', lines([((XL, y), (XR, y)) for y in np.arange(0.84, 1.0, 0.05)], 0.002) * band(0.80, 1.02) * 0.5)
    for wx in (-0.15, 1.15):
        S(cv, rect(wx - 0.08, 0.08, wx + 0.08, 0.64), '#d8ccb0', bv=0.008, gl=0.2, sh=0.4)
        wm = rect(wx - 0.065, 0.10, wx + 0.065, 0.62)
        cv.over(vgrad('#eef4f6', '#b8cad4', 0.10, 0.62), wm)
        cv.over('#4a4a50', lines([((wx - 0.065 + t, 0.10), (wx - 0.065 + t + 0.3, 0.62)) for t in np.arange(-0.35, 0.15, 0.035)] + [((wx + 0.065 - t, 0.10), (wx + 0.065 - t - 0.3, 0.62)) for t in np.arange(-0.35, 0.15, 0.035)], 0.0022) * wm * 0.7)
        cv.over('#d8ccb0', line([(wx, 0.10), (wx, 0.62)], 0.006) * wm)
    S(cv, rect(0.20, 0.05, 0.80, 0.40), hgrad('#f0c850', '#8a6018', 0.20, 0.80), bv=0.01, gl=0.6, sh=0.45)
    D(cv, rect(0.225, 0.07, 0.775, 0.38), '#2a3a2a', depth=-1)
    S(cv, rect(0.44, 0.18, 0.56, 0.36), '#c8a040', bv=0.004, gl=0.4, sh=0.3)
    figure(cv, 0.50, 0.36, 0.20, d=1, pose='sit', coat='#b0282a', robe='#b0282a', hat='none', skin=SKINS[1])
    crown(cv, 0.505, 0.205, 0.035, col=GOLD)
    for (x, d) in ((0.30, 1), (0.36, 1), (0.64, -1), (0.70, -1)):
        figure(cv, x, 0.365, 0.15, d=d, pose='kneel', coat='#1e1e24', robe='#1e1e24', hat='hair', skin=SKINS[1])
    S(cv, rect(0.40, 0.30, 0.44, 0.33), '#f2ead6', bv=0.002, sh=0.1)
    D(cv, rarch(0.04, 0.52, 0.16, 0.80), '#2a1a10', depth=-1)
    barber_pole(cv, 0.17, 0.36, 0.76, 0.04)
    figure(cv, 0.40, 0.90, 0.40, d=1, pose='point', coat='#18181e', robe='#18181e', hat='beret', hatc='#18181e', skin=SKINS[1])
    S(cv, rect(0.44, 0.70, 0.66, 0.73), '#f2ece0', bv=0.004, gl=0.2, sh=0.4)
    S(cv, rect(0.45, 0.725, 0.65, 0.84), vgrad('#f2ece0', '#c8c0b0', 0.72, 0.84), bv=0.004, gl=0.2, sh=0.3)
    thin(cv, line([(0.60, 0.70), (0.60, 0.44)], 0.006), '#5a3a22', sh=0.2)
    skeleton(cv, 0.60, 0.70, 0.24, d=-1, with_bell=False)
    gowns = ('#18181e', '#6a1e1e', '#2a2a3a', '#4a3a2a', '#18181e', '#6a1e1e')
    for i, (x, d) in enumerate(((-0.22, 1), (-0.08, 1), (0.80, -1), (0.94, -1), (1.08, -1), (0.26, 1))):
        figure(cv, x, 0.93 + 0.02 * (i % 2), 0.40, d=d, pose='stand' if i % 2 else 'hold', coat=gowns[i], robe=gowns[i], hat='beret' if i % 3 == 0 else 'hair', hatc='#18181e', skin=SKINS[i % 4])
    crowd(cv, XL + 0.02, XR - 0.02, 1.0, 0.09, ['#18181e', '#6a1e1e', '#2a2a3a', '#4a3a2a'], hats=('hair', 'bowler'))


@wonder(ERA, 'town', tod='day', horizon=0.40, national=True, people='none')
def hz_barber_surgeons_hall(cv):
    if not ICON:
        _barber_scene(cv)
        return
    cobbles(cv, 0.90, '#8a7a62', a=0.35)
    b = house(cv, 0.52, 0.92, 0.76, 0.56, wall='#f0e6cc', roof='gable', roofc='#8a3a2a', windows='none', courses='timber', door=False)
    for x in (0.26, 0.78):
        D(cv, rect(x - 0.05, 0.44, x + 0.05, 0.56), '#2a3040', depth=-1)
        cv.over('#c8c0a0', lines([((x - 0.05, 0.50), (x + 0.05, 0.50)), ((x, 0.44), (x, 0.56))], mw(0.006, 0.002)) * 0.8)
    D(cv, parch(0.52, 0.72, 0.18, 0.92, rise=0.07), '#3a2414', depth=-1)
    cv.over('#5a3a22', lines([((x, 0.70), (x, 0.92)) for x in (0.47, 0.52, 0.57)], mw(0.006, 0.002)) * parch(0.52, 0.72, 0.18, 0.92, rise=0.07) * 0.6)

    def chev(cv_, cx, cy, s):
        D(cv_, poly([(cx - s * 0.5, cy + s * 0.25), (cx, cy - s * 0.25), (cx + s * 0.5, cy + s * 0.25), (cx + s * 0.5, cy + s * 0.45), (cx, cy - s * 0.05), (cx - s * 0.5, cy + s * 0.45)]), GOLD)
        for (dx, dy) in ((-0.32, -0.3), (0.32, -0.3), (0.0, 0.5)):
            D(cv_, ell(cx + s * dx, cy + s * dy, s * 0.11, s * 0.11), '#f2ece0')
    shield(cv, 0.52, 0.55, 0.22, col='#2a3a7a', rim=GOLD, charge=chev)
    thin(cv, line([(0.10, 0.36), (0.16, 0.36)], mw(0.014, 0.006)), IRON, sh=0.25)
    barber_pole(cv, 0.10, 0.36, 0.80, 0.07)


def post_rider(cv, cx, base, s):
    """The post rider in yellow and black livery on a galloping horse, mail bag at the saddle, blowing a curved horn."""
    A, P = mounted(cv, cx, base, s, mount='horse', d=1, mcol='#6a3a1e', coat='#e8b820', head='cap', headc='#1a1a1a', gait='gallop', saddlecloth='#1a1a1a')
    bx, by = A['back']
    k = s / 0.66
    S(cv, rrect(bx - 0.10 * k, by + 0.02 * k, bx - 0.01 * k, by + 0.10 * k, 0.02 * k), '#7a4a24', bv=0.01 * k, gl=0.3, sh=0.35)
    D(cv, rect(bx - 0.10 * k, by + 0.035 * k, bx - 0.01 * k, by + 0.05 * k), '#4a2a14')
    hx, hy = P['h']
    S(cv, poly([(hx + 0.02 * k, hy + 0.01 * k), (hx + 0.10 * k, hy - 0.04 * k), (hx + 0.13 * k, hy - 0.08 * k), (hx + 0.15 * k, hy - 0.05 * k), (hx + 0.12 * k, hy - 0.02 * k), (hx + 0.03 * k, hy + 0.025 * k)]), BRASS, bv=0.006 * k, gl=0.8, sh=0.3)
    S(cv, ell(hx + 0.14 * k, hy - 0.065 * k, 0.02 * k, 0.03 * k), BRASS, bv=0.006 * k, gl=0.8, sh=0.2)


def _post_scene(cv):
    """Splash: a post station on an Alpine road at dawn - the inn with its posthorn sign, a fresh horse led out for
    the next relay, the rider galloping off blowing his horn."""
    cv.fill(vgrad('#7a80b8', '#f8c8b0', 0.0, 0.62))
    cv.add('#fff0d0', blur(ell(-0.05, 0.58, 0.35, 0.16), 0.08) * 0.5)
    K.mountains(cv, 0.62, '#a898b8', n=5, height=0.32, snow=True)
    K.hills(cv, 0.68, '#5a7a4a', 0.03)
    cv.over(vgrad('#6a8a4a', '#3a5a2a', 0.66, 1.0), band(0.70, 1.02))
    road = poly([(XL, 0.84), (XR, 0.80), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#d8b890', '#a08058', 0.80, 1.0), road)
    house(cv, -0.04, 0.86, 0.44, 0.30, wall='#efe4cc', roof='hip', roofc='#6a4a3a', windows='rows', courses='timber', door=True)
    S(cv, rect(-0.12, 0.62, 0.04, 0.70), '#f0c828', bv=0.006, gl=0.4, sh=0.4)
    posthorn(cv, -0.04, 0.66, 0.08, col='#1a1a1a', cord='#1a1a1a')
    A = horse(cv, 0.26, 0.90, 0.20, d=1, col='#8a5a34', legs='walk', head='high')
    P = figure(cv, 0.44, 0.91, 0.26, d=-1, pose='hold', coat='#1a1a1a', legs='#e8b820', hat='cap', hatc='#1a1a1a', skin=SKINS[1])
    mx, my = A['mouth']
    hx, hy = P['a1'][1]
    thin(cv, line([(mx, my), (hx, hy)], 0.003), '#5a3a22', sh=0.1)
    post_rider(cv, 0.80, 0.96, 0.52)


@wonder(ERA, 'country', tod='day', horizon=0.58, clouds=0.25, national=True, people='none')
def hz_imperial_post(cv):
    if not ICON:
        _post_scene(cv)
        return
    cv.over(vgrad('#c8a874', '#8a7048', 0.66, 1.0), poly([(XL, 0.98), (XR, 0.98), (XR, 0.70), (XL, 0.74)]) * band(0.66, 1.02))
    thin(cv, line([(0.86, 0.90), (0.86, 0.30)], mw(0.026, 0.011)), '#1a1a1a', sh=0.3)
    cv.over('#e8c020', union(*[rect(0.84, y, 0.88, y + 0.04) for y in np.arange(0.34, 0.90, 0.08)]) * 0.95)
    S(cv, rect(0.74, 0.16, 0.98, 0.32), '#f0c828', bv=0.01, gl=0.4, sh=0.4)
    D(cv, rect(0.745, 0.165, 0.975, 0.315) * (1 - rect(0.76, 0.18, 0.96, 0.30)), '#1a1a1a')
    posthorn(cv, 0.86, 0.24, 0.17, col='#1a1a1a', cord='#1a1a1a')
    post_rider(cv, 0.42, 0.93, 0.66)


def _notary_scene(cv):
    """Splash: the vaulted archive of a commune - presses of registers and sealed deeds, the notary copying an act
    at his desk under the window, clients waiting, the city's seal hanging on its cord."""
    rng = cv.rng
    stone_wall_bg(cv, '#c8bca4', y1=0.86, h=0.06)
    flags_floor(cv, 0.86, '#a0947e')
    cv.mul(blur(band(-1, 0.06), 0.04), 0.5)
    for cx in (-0.10, 0.50, 1.10):
        cv.over('#8a7e68', arc(cx, 0.40, 0.34, 0.36, 180, 360, 0.010) * 0.6)
    m = parch(0.5, 0.26, 0.24, 0.58, rise=0.15)
    S(cv, union(m, rect(0.36, 0.58, 0.64, 0.61)), '#d8ccb4', bv=0.006, gl=0.3, sh=0.4)
    cv.over(vgrad('#fff8e0', '#e8d8b0', 0.10, 0.58), parch(0.5, 0.27, 0.20, 0.575, rise=0.13))
    cv.over('#8a7a5a', lines([((0.5, 0.12), (0.5, 0.575)), ((0.40, 0.36), (0.60, 0.36))], 0.004) * parch(0.5, 0.27, 0.20, 0.575, rise=0.13))
    cv.add('#fff4d8', blur(poly([(0.40, 0.30), (0.60, 0.30), (0.76, 1.0), (0.24, 1.0)]), 0.05) * 0.18)
    archive_shelf(cv, XL + 0.05, 0.20, 0.06, 0.90, rng)
    archive_shelf(cv, 0.80, XR - 0.05, 0.06, 0.90, rng)
    thin(cv, line([(0.71, 0.30), (0.71, 0.44)], 0.004), '#b02020', sh=0.1)
    S(cv, ell(0.71, 0.48, 0.045, 0.045), rgrad(0.70, 0.47, 0.06, '#d84040', '#7a1010'), bv=0.01, gl=0.6, sh=0.4)
    cv.over('#5a0a0a', union(ring(0.71, 0.48, 0.034, 0.034, 0.004), ell(0.71, 0.48, 0.012, 0.016)) * 0.7)
    S(cv, ell(0.71, 0.30, 0.006, 0.006), IRON, bv=0.002, sh=0.2)
    figure(cv, 0.50, 0.86, 0.38, d=1, pose='work', coat='#22222a', robe='#22222a', hat='skull', hatc='#1a1a1a', skin=SKINS[1])
    S(cv, rect(0.36, 0.68, 0.68, 0.715), '#6a4428', bv=0.004, gl=0.3, sh=0.4)
    S(cv, rect(0.38, 0.715, 0.66, 0.90), vgrad('#5a3a22', '#3a2414', 0.715, 0.9), bv=0.006, gl=0.2, sh=0.35)
    book(cv, 0.58, 0.675, 0.10, cover='#5a2a1a', open_=True)
    quill(cv, 0.62, 0.64, 0.08, ang=-50, ink=False)
    S(cv, ell(0.42, 0.67, 0.02, 0.014), '#1e1e24', bv=0.003, gl=0.6, sh=0.3)
    figure(cv, 0.22, 0.95, 0.40, d=1, pose='stand', coat='#5a4a3a', legs='#3a2a20', hat='hair', skin=SKINS[2])
    figure(cv, 0.29, 0.96, 0.36, d=1, pose='stand', coat='#3a5a7a', robe='#3a5a7a', hat='veil', hatc='#f2ece0', skin=SKINS[0])
    P = figure(cv, 0.78, 0.96, 0.40, d=-1, pose='offer', coat='#6a2a2a', legs='#3a2a20', hat='hair', skin=SKINS[1])
    hx, hy = P['a1'][1]
    scroll(cv, hx - 0.01, hy - 0.01, 0.06, ang=70)


@wonder(ERA, 'hall', national=True, people='none')
def hz_notarial_archive(cv):
    if not ICON:
        _notary_scene(cv)
        return
    stone_wall_bg(cv, '#c8bca4', y1=0.86, h=0.07)
    flags_floor(cv, 0.86, '#a0947e')
    m = parch(0.5, 0.36, 0.22, 0.86, rise=0.20)
    cv.over(vgrad('#fff4d8', '#e8d4a8', 0.16, 0.86), m)
    cv.add('#fff4d8', blur(poly([(0.40, 0.30), (0.60, 0.30), (0.75, 1.0), (0.25, 1.0)]), 0.05) * 0.2)
    S(cv, rect(0.44, 0.66, 0.56, 0.90), '#6a4428', bv=0.006, gl=0.2, sh=0.35)
    S(cv, poly([(0.40, 0.66), (0.60, 0.66), (0.58, 0.60), (0.42, 0.60)]), '#7a5032', bv=0.006, gl=0.2, sh=0.3)
    book(cv, 0.50, 0.60, 0.16, cover='#6a2a1a', open_=True)
    rng = cv.rng
    for (x0, x1) in ((0.03, 0.37), (0.63, 0.97)):
        archive_shelf(cv, x0, x1, 0.08, 0.90, rng)


# ===================================================================================== World Wonders
def _mont_splash(cv):
    """A discoidal stone stele on the meadow, walkers on the path."""
    S(cv, rect(0.04, 0.86, 0.10, 0.97), vgrad('#c8c4b8', '#7a766c', 0.86, 0.97), bv=0.006, gl=0.2, sh=0.4)
    S(cv, ell(0.07, 0.83, 0.05, 0.05), rgrad(0.06, 0.82, 0.07, '#dcd8cc', '#8a867c'), bv=0.01, gl=0.3, sh=0.4)
    for (x, b, s, c) in ((0.30, 0.90, 0.10, '#3a5a8a'), (0.34, 0.905, 0.095, '#8a3a2a'), (0.20, 0.78, 0.05, '#4a4a3a')):
        figure(cv, x, b, s, d=1, pose='walk', coat=c, legs='#3a3a3a', hat='hair', skin=SKINS[1])


@wonder(ERA, 'mountain', tod='day', horizon=0.64, clouds=0.15, people='none', splash=_mont_splash)
def hz_montsegur(cv):
    """The ruined castle on the pog of Montsegur: plain high walls and a single gate on a sheer limestone peak."""
    rng = cv.rng
    if ICON:
        cx, top, k = 0.50, 0.42, 1.0
    else:
        cx, top, k = 0.52, 0.34, 0.86
        K.hills(cv, 0.72, '#4a7a44', 0.04)
        cv.over(vgrad('#8ab858', '#5a8a3a', 0.84, 1.0), band(0.86, 1.02))
    base = 1.02 if ICON else 0.90
    pts = [(cx - 0.64 * k, base), (cx - 0.44 * k, top + 0.40 * k), (cx - 0.27 * k, top + 0.22 * k), (cx - 0.23 * k, top + 0.06 * k), (cx - 0.18 * k, top),
           (cx + 0.20 * k, top - 0.01 * k), (cx + 0.25 * k, top + 0.07 * k), (cx + 0.29 * k, top + 0.25 * k), (cx + 0.46 * k, top + 0.42 * k), (cx + 0.66 * k, base)]
    peak = poly(pts)
    S(cv, peak, vgrad('#ece8dc', '#9a968a', top, top + 0.5 * k), bv=0.012, gl=0.25, sh=0.35)
    cv.over('#8a867c', lines([((cx + (rng.random() - 0.5) * 0.48 * k, top + 0.02 + 0.3 * k * rng.random()), (cx + (rng.random() - 0.5) * 0.5 * k, top + 0.3 * k + 0.1 * rng.random())) for _ in range(14)], mw(0.006, 0.002)) * peak * 0.35)
    cv.mul(blur(poly([(cx + 0.05 * k, top), (cx + 0.20 * k, top - 0.01 * k), (cx + 0.29 * k, top + 0.25 * k), (cx + 0.46 * k, top + 0.42 * k), (cx + 0.66 * k, base), (cx + 0.2 * k, base)]), 0.03) * peak, 0.25)
    fy = top + 0.30 * k
    es = []
    fs = 1.0 if ICON else 0.55
    for _ in range(int((60 * k + 30) / (fs * fs))):
        y = fy + (base - fy) * rng.random() ** 0.7
        t = (y - fy) / max(0.01, base - fy)
        half = (0.36 + 0.30 * t) * k
        x = cx + (rng.random() * 2 - 1) * half
        es.append((x, y, (0.03 + 0.02 * rng.random()) * fs, (0.025 + 0.015 * rng.random()) * fs))
    fm = ells(es) * peak
    cv.over('#2e5a2e', fm)
    cv.over('#4a7a3a', ells([(x - 0.008, y - 0.008, rx * 0.6, ry * 0.5) for (x, y, rx, ry) in es]) * fm * 0.6)
    w0, w1 = cx - 0.15 * k, cx + 0.10 * k
    wt = top - 0.15 * k
    wall_ = poly([(w0, top + 0.01), (w0, wt + 0.02 * k), (w0 + 0.06 * k, wt + 0.01 * k), (w0 + 0.09 * k, wt + 0.03 * k), (w0 + 0.16 * k, wt), (w1, wt + 0.015 * k), (w1, top + 0.01)])
    S(cv, wall_, hgrad('#f6f2e8', '#a8a294', w0, w1), bv=0.008, gl=0.2, sh=0.45)
    tex(cv, wall_, 0.12, 40)
    kx0, kx1 = cx + 0.08 * k, cx + 0.19 * k
    keep = poly([(kx0, top), (kx0, top - 0.24 * k), (kx0 + 0.04 * k, top - 0.25 * k), (kx0 + 0.07 * k, top - 0.22 * k), (kx1, top - 0.235 * k), (kx1, top)])
    S(cv, keep, hgrad('#fbf8f0', '#8a8478', kx0, kx1), bv=0.008, gl=0.2, sh=0.45)
    tex(cv, keep, 0.12, 40)
    D(cv, rarch(w0 + 0.07 * k, top - 0.04 * k, 0.045 * k, top + 0.005), '#2a2622', depth=-1)
    D(cv, rect(kx0 + 0.045 * k, top - 0.17 * k, kx0 + 0.055 * k, top - 0.13 * k), '#2a2622', depth=-1)
    path = [(cx - 0.40 * k, base - 0.01), (cx - 0.20 * k, base - 0.10 * k), (cx - 0.34 * k, top + 0.40 * k), (cx - 0.16 * k, top + 0.30 * k), (cx - 0.25 * k, top + 0.18 * k), (w0 + 0.07 * k, top + 0.005)]
    cv.over('#efe2c0', line(path_pts(path, 50), mw(0.010, 0.0035) if ICON else 0.005) * 0.85)


def path_pts(pts, n=60):
    """A smooth path through pts (Catmull-Rom), returned as n (x, y) samples."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // (len(pts) - 1)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(pts[-1])
    return out


def _trh_book(cv, cx, cy, s):
    """The open Tres Riches Heures: the calendar miniature (blue lunette with the gold zodiac band, a white castle with
    blue-roofed towers over fields of reapers) on the left page, script and a gold initial on the right."""
    h = s * 0.78
    S(cv, poly([(cx, cy - h * 0.46), (cx - s * 0.53, cy - h * 0.53), (cx - s * 0.53, cy + h * 0.50), (cx, cy + h * 0.56), (cx + s * 0.53, cy + h * 0.50), (cx + s * 0.53, cy - h * 0.53)]),
      '#6a1a22', bv=0.012, gl=0.3, sh=0.5)
    for k in (-1, 1):
        pg = poly([(cx, cy - h * 0.44), (cx + k * s * 0.5, cy - h * 0.5), (cx + k * s * 0.5, cy + h * 0.46), (cx, cy + h * 0.52)])
        S(cv, pg, vgrad('#fbf4e0', '#e2d2a8', cy - h * 0.5, cy + h * 0.5), bv=0.008, gl=0.2, sh=0.2)
        cv.mul(blur(rect(cx - 0.02, cy - h, cx + 0.02, cy + h), 0.02) * pg, 0.25)
    px0, px1 = cx - s * 0.44, cx - s * 0.06
    py0, py1 = cy - h * 0.40, cy + h * 0.40
    pw, ph = px1 - px0, py1 - py0
    pic = rect(px0, py0, px1, py1)
    pcx = (px0 + px1) / 2
    ly = py0 + ph * 0.34
    lr = pw * 0.5
    cv.over(vgrad('#8ab8e8', '#dcecf4', ly, py0 + ph * 0.66), rect(px0, ly, px1, py0 + ph * 0.66))
    lun = ell(pcx, ly, lr, ph * 0.34) * band(-9, ly)
    cv.over(vgrad('#1a2a8a', '#2a4ab8', py0, ly), lun)
    cv.over('#e8c048', ring(pcx, ly, lr * 0.98, ph * 0.335, mw(0.016, 0.006)) * band(-9, ly))
    cv.over('#e8c048', ring(pcx, ly, lr * 0.74, ph * 0.25, mw(0.010, 0.004)) * band(-9, ly))
    cv.over('#f4d870', ells([(pcx + lr * 0.86 * math.cos(math.radians(a)), ly - ph * 0.29 * math.sin(math.radians(a)), pw * 0.018, pw * 0.018) for a in range(10, 171, 20)]))
    S(cv, ell(pcx, ly - ph * 0.02, pw * 0.09, pw * 0.09) * band(-9, ly), '#f4c840', bv=0.004, gl=0.7, sh=0, ol=0.4)
    cv.over('#e8c048', rect(px0, ly - 0.003, px1, ly + 0.004))
    gy = py0 + ph * 0.66
    hill = poly([(px0, gy), (px0 + pw * 0.3, gy - ph * 0.05), (px0 + pw * 0.7, gy - ph * 0.04), (px1, gy), (px1, py1), (px0, py1)])
    cv.over('#5a9a3a', hill)
    cb = gy - ph * 0.04
    S(cv, rect(pcx - pw * 0.30, cb - ph * 0.14, pcx + pw * 0.30, cb), '#f8f6f0', bv=0.003, gl=0.3, sh=0.2, ol=0.4)
    for (dx, th, tw) in ((-0.30, 0.26, 0.07), (-0.12, 0.30, 0.06), (0.06, 0.24, 0.07), (0.28, 0.28, 0.075)):
        tx = pcx + pw * dx
        S(cv, rect(tx - pw * tw / 2, cb - ph * th, tx + pw * tw / 2, cb), '#fbfaf6', bv=0.003, gl=0.3, sh=0.2, ol=0.4)
        S(cv, poly([(tx - pw * tw * 0.65, cb - ph * th), (tx, cb - ph * (th + 0.12)), (tx + pw * tw * 0.65, cb - ph * th)]), '#3a5ab8', bv=0.003, gl=0.5, sh=0.1, ol=0.4)
        cv.over('#e8c048', ell(tx, cb - ph * (th + 0.125), pw * 0.012, pw * 0.012))
    D(cv, rect(pcx - pw * 0.04, cb - ph * 0.06, pcx + pw * 0.04, cb), '#3a3a4a')
    fy = gy + ph * 0.06
    cv.over('#e8c048', rect(px0, fy, px1, fy + ph * 0.13))
    cv.over('#c89a30', lines([((x, fy), (x + pw * 0.02, fy + ph * 0.13)) for x in np.arange(px0, px1, pw * 0.05)], mw(0.004, 0.0015)) * rect(px0, fy, px1, fy + ph * 0.13) * 0.6)
    cv.over('#3a7a2a', rect(px0, fy + ph * 0.13, px1, py1))
    for i, (dx, c) in enumerate(((0.14, '#2a4ab8'), (0.34, '#f2ead6'), (0.56, '#2a4ab8'), (0.78, '#c83a2a'))):
        x = px0 + pw * dx
        y = fy + ph * 0.13
        S(cv, union(ell(x, y - ph * 0.05, pw * 0.028, ph * 0.045), ell(x + pw * 0.01, y - ph * 0.11, pw * 0.02, pw * 0.02)), c, bv=0.002, gl=0.2, sh=0.15, ol=0.4)
    cv.over('#c8a040', np.clip(rect(px0 - 0.006, py0 - 0.006, px1 + 0.006, py1 + 0.006) - pic, 0, 1))
    rx0, rx1 = cx + s * 0.07, cx + s * 0.43
    D(cv, rect(rx0, py0, rx0 + s * 0.09, py0 + s * 0.09), '#2a4ab8')
    D(cv, rect(rx0 + s * 0.015, py0 + s * 0.015, rx0 + s * 0.075, py0 + s * 0.075), '#e8c048')
    dash = []
    for i, y in enumerate(np.arange(py0 + s * 0.02, py1, s * 0.04)):
        xs = rx0 + (s * 0.11 if y < py0 + s * 0.1 else 0.0)
        dash.append(((xs, y), (rx1 - (s * 0.08 if i % 4 == 3 else 0.0), y)))
    cv.over('#4a3a2e', lines(dash, mw(0.008, 0.0025)) * 0.65)
    cv.over('#c83a2a', lines([d for k, d in enumerate(dash) if k % 5 == 0], mw(0.008, 0.0025)) * 0.6)
    cv.over('#e8c048', ells([(cx + s * 0.47, y, s * 0.012, s * 0.012) for y in np.arange(py0, py1, s * 0.05)]) * 0.9)
    cv.over('#2a4ab8', ells([(cx + s * 0.465, y + s * 0.025, s * 0.008, s * 0.008) for y in np.arange(py0, py1 - s * 0.03, s * 0.05)]) * 0.9)


def _trh_splash(cv):
    pass


@wonder(ERA, 'interior', people='none', splash=_trh_splash)
def hz_tres_riches_heures(cv):
    if ICON:
        K.interior(cv, '#1a1420', '#5a4a6a', 0.5, 0.5)
        _trh_book(cv, 0.5, 0.55, 0.90)
        return
    cv.fill(vgrad('#3a2c2a', '#1a1210', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.15, 30)
    for x0 in (XL + 0.02, 0.98):
        x1 = x0 + 0.27
        S(cv, rect(x0, 0.08, x1, 0.94), '#4a2e1c', bv=0.008, gl=0.2, sh=0.45)
        rng = cv.rng
        for y in np.arange(0.12, 0.90, 0.13):
            S(cv, rect(x0 + 0.01, y + 0.10, x1 - 0.01, y + 0.115), '#6a4428', bv=0.003, sh=0.3)
            x = x0 + 0.015
            while x < x1 - 0.03:
                w = 0.02 + 0.015 * rng.random()
                c = ('#7a2a22', '#2a3a5a', '#5a4a2a', '#3a5a3a', '#8a6a3a')[int(rng.random() * 5)]
                S(cv, rect(x, y + 0.10 - 0.08 * (0.75 + 0.25 * rng.random()), x + w, y + 0.10), c, bv=0.003, gl=0.3, sh=0.2, ol=0.5)
                x += w + 0.003
    D(cv, parch(0.5, 0.20, 0.30, 0.62, rise=0.16), '#2a3a5a', depth=-1)
    cv.over(vgrad('#6a8ab8', '#2a3a5a', 0.04, 0.62), parch(0.5, 0.20, 0.26, 0.60, rise=0.14))
    cv.over('#3a2a1a', lines([((0.5, 0.06), (0.5, 0.60)), ((0.37, 0.30), (0.63, 0.30))], 0.006) * parch(0.5, 0.20, 0.30, 0.62, rise=0.16))
    cv.add('#ffe0a0', blur(ell(0.5, 0.55, 0.55, 0.40), 0.12) * 0.30)
    S(cv, rect(0.47, 0.70, 0.53, 0.96), hgrad('#8a5a32', '#3a2414', 0.47, 0.53), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.38, 0.94, 0.62, 0.98), '#4a2e1c', bv=0.006, sh=0.4)
    S(cv, poly([(0.14, 0.76), (0.86, 0.76), (0.82, 0.68), (0.18, 0.68)]), vgrad('#7a4a2a', '#4a2a16', 0.68, 0.76), bv=0.008, gl=0.3, sh=0.45)
    _trh_book(cv, 0.5, 0.48, 0.62)
    for (x, y) in ((0.12, 0.66), (0.88, 0.66)):
        S(cv, rect(x - 0.014, y - 0.10, x + 0.014, y), '#f4ecd8', bv=0.006, gl=0.4, sh=0.3)
        S(cv, ell(x, y, 0.035, 0.01), '#c8a040', bv=0.004, gl=0.6, sh=0.3)
        K.flame(cv, x, y - 0.10, 0.04)
        cv.add('#ffd080', blur(ell(x, y - 0.12, 0.12, 0.12), 0.05) * 0.25)


def _popes_splash(cv):
    pass


@wonder(ERA, 'country', tod='day', horizon=0.62, clouds=0.25, people='none', splash=_popes_splash)
def hz_palace_of_the_popes(cv):
    rng = cv.rng
    riv = band(0.86, 1.02)
    water(cv, riv, '#5a90c0', '#2a5a8a', 0.86, 1.0, n=10, a=0.3)
    if not ICON:
        for (x0, x1) in ((XL, 0.06), (0.94, XR)):
            x = x0
            while x < x1:
                w = 0.05 + 0.04 * rng.random()
                b = 0.84
                h = 0.08 + 0.06 * rng.random()
                S(cv, rect(x, b - h, x + w, b), mix('#efe0c0', '#d8c098', rng.random()), bv=0.003, gl=0.1, sh=0.3, ol=0.4)
                S(cv, poly([(x - 0.006, b - h), (x + w / 2, b - h - 0.035), (x + w + 0.006, b - h)]), mix('#c8603a', '#a84a2a', rng.random()), bv=0.004, gl=0.2, sh=0.2, ol=0.4)
                D(cv, rect(x + w * 0.35, b - h * 0.6, x + w * 0.55, b - h * 0.35), '#4a3a30', depth=-1)
                x += w + 0.004
        bridge = rect(0.96, 0.86, XR, 0.89)
        S(cv, bridge, '#d8ccb0', bv=0.004, gl=0.2, sh=0.3)
        for x in np.arange(1.00, XR, 0.10):
            D(cv, rarch(x + 0.05, 0.92, 0.07, 1.0) * band(0.89, 1.02), '#2a4a6a', depth=-1)
            S(cv, poly([(x - 0.012, 0.89), (x + 0.012, 0.89), (x + 0.02, 1.0), (x - 0.02, 1.0)]), '#c8bca0', bv=0.004, sh=0.2)
        S(cv, rect(1.08, 0.80, 1.13, 0.86), '#e0d4b8', bv=0.003, sh=0.2)
        S(cv, poly([(1.075, 0.80), (1.105, 0.77), (1.135, 0.80)]), '#a84a2a', bv=0.003, sh=0.1)
    rock = poly([(XL if not ICON else -0.05, 0.86), (XL if not ICON else -0.05, 0.80), (0.04, 0.76), (0.14, 0.70), (0.86, 0.70), (0.96, 0.75), (XR if not ICON else 1.05, 0.80), (XR if not ICON else 1.05, 0.86)])
    S(cv, rock, vgrad('#c8b894', '#7a6a50', 0.70, 0.87), bv=0.01, gl=0.2, sh=0.35)
    tex(cv, rock, 0.25, 30)
    if not ICON:
        x, b = -0.06, 0.72
        S(cv, rect(x - 0.04, 0.24, x + 0.04, b), hgrad('#f2ead8', '#a89c80', x - 0.04, x + 0.04), bv=0.006, gl=0.2, sh=0.35)
        S(cv, rect(x - 0.05, 0.20, x + 0.05, 0.25), '#e8e0cc', bv=0.004, sh=0.3)
        S(cv, union(ell(x, 0.12, 0.012, 0.016), poly([(x - 0.016, 0.20), (x - 0.008, 0.13), (x + 0.008, 0.13), (x + 0.016, 0.20)])), hgrad('#fff0a0', '#b8862a', x - 0.016, x + 0.016), bv=0.004, gl=0.8, sh=0.2)
        S(cv, rect(-0.20, 0.50, -0.10, 0.72), '#ece2c8', bv=0.004, gl=0.2, sh=0.3)
    body = rect(0.10, 0.36, 0.90, 0.74)
    S(cv, body, vgrad('#f4ecd8', '#b8ac90', 0.36, 0.74), bv=0.01, gl=0.15, sh=0.4)
    tex(cv, body, 0.12, 40)
    for x in np.arange(0.16, 0.88, 0.09):
        m = parch(x, 0.44, 0.06, 0.71, rise=0.05)
        D(cv, m, '#c8bca0', depth=-1)
        cv.mul(blur(m * rect(x - 0.03, 0.0, x - 0.01, 1.0), 0.004), 0.25)
    D(cv, rect(0.10, 0.36, 0.90, 0.38), '#d8cdb4')
    cv.over('#5a5040', ells([(x, 0.385, 0.006, 0.008) for x in np.arange(0.12, 0.90, 0.025)]) * 0.6)
    merlons(cv, 0.10, 0.90, 0.362, 0.02, '#ece2c8', n=22)
    D(cv, parch(0.52, 0.62, 0.08, 0.74, rise=0.05), '#3a2e22', depth=-1)
    for (tx, tw, top) in ((0.17, 0.13, 0.30), (0.38, 0.10, 0.22), (0.63, 0.16, 0.10), (0.85, 0.11, 0.24)):
        m = rect(tx - tw / 2, top, tx + tw / 2, 0.74)
        S(cv, m, hgrad('#fbf6ea', '#a89c80', tx - tw / 2, tx + tw / 2), bv=0.008, gl=0.2, sh=0.45)
        tex(cv, m, 0.1, 40)
        merlons(cv, tx - tw / 2 - 0.005, tx + tw / 2 + 0.005, top + 0.002, 0.02, '#f0e8d4', n=4)
        D(cv, rect(tx - tw / 2, top + 0.006, tx + tw / 2, top + 0.02), '#d8cdb4')
        for y in np.arange(top + 0.07, 0.62, 0.09):
            D(cv, rect(tx - 0.005, y, tx + 0.005, y + 0.04), '#3a3028', depth=-1)


def _campo_splash(cv):
    pass


@wonder(ERA, 'town', tod='day', horizon=0.60, clouds=0.15, people='none', splash=_campo_splash)
def hz_palazzo_pubblico(cv):
    rng = cv.rng
    if ICON:
        fan_y, ox, oy = 0.80, 0.44, 0.78
        x0, x1, top, base = 0.04, 0.72, 0.40, 0.80
        tx, tw, ttop = 0.80, 0.085, 0.20
    else:
        fan_y, ox, oy = 0.62, 0.50, 0.60
        x0, x1, top, base = 0.20, 0.80, 0.34, 0.62
        tx, tw, ttop = 0.86, 0.06, 0.16
    cv.over('#c87048', band(fan_y, 1.02))
    camp = band(fan_y, 1.02)
    cv.over(vgrad('#d08058', '#9a4a2c', fan_y, 1.0), camp)
    cv.over('#7a3a22', lines([((ox + k * 0.012, oy), (ox + k * 0.9, 1.3)) for k in range(-40, 41)], mw(0.004, 0.0015)) * camp * 0.25)
    cv.over('#f2ece0', lines([((ox, oy), (ox + k * 0.35, 1.3)) for k in range(-4, 5)], mw(0.010, 0.004)) * camp * 0.9)
    if not ICON:
        cv.over('#f2ece0', ring(ox, oy, 0.62, 0.30, 0.008) * band(fan_y + 0.02, 1.02) * 0.9)
        for side in (-1, 1):
            for i in range(9):
                bx = 0.5 + side * (0.40 + 0.10 * i)
                bb = 0.62 + 0.035 * i
                bw = 0.10
                bh = 0.26 + 0.02 * (i % 3)
                c = ('#d8a878', '#c8885a', '#e0c098', '#b8704a')[i % 4]
                S(cv, rect(bx - bw / 2, bb - bh, bx + bw / 2, bb), vgrad(lighten(c, 0.08), darken(c, 0.2), bb - bh, bb), bv=0.004, gl=0.1, sh=0.35, ol=0.4)
                for yy in np.arange(bb - bh + 0.04, bb - 0.05, 0.06):
                    D(cv, union(*[rect(bx + dx - 0.008, yy, bx + dx + 0.008, yy + 0.03) for dx in (-0.025, 0.0, 0.025)]), '#3a2a22', depth=-1)
                merlons(cv, bx - bw / 2, bx + bw / 2, bb - bh, 0.012, c, n=4)
        for i in range(40):
            x = XL + 0.1 + (XR - XL - 0.2) * rng.random()
            y = 0.70 + 0.28 * rng.random()
            s = 0.05 + 0.08 * (y - 0.70)
            figure(cv, x, y, s, d=1 if rng.random() < 0.5 else -1, pose='walk' if i % 3 else 'stand', coat=('#5a3a2a', '#2a4a6a', '#8a2a2a', '#3a5a3a', '#e8dcc0')[i % 5], hat='hair', skin=SKINS[i % 4])
        for (x, y) in ((0.24, 0.82), (0.70, 0.90)):
            mounted(cv, x, y, 0.16, mount='horse', d=1 if x < 0.5 else -1, mcol='#6a4a30', coat='#2a3a6a', head='hair')
    curve_top = lambda x: top - 0.03 * ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2
    pts = [(x, curve_top(x)) for x in np.linspace(x0, x1, 20)]
    fac = poly(pts + [(x1, base), (x0, base)])
    S(cv, fac, vgrad('#c86848', '#8a3a24', top, base), bv=0.008, gl=0.15, sh=0.4)
    courses(cv, fac, top, base, 0.016 if ICON else 0.01, '#6a2a18', a=0.25, w=mw(0.005, 0.002), joints=False, x0=x0, x1=x1)
    tr = band(base - (base - top) * 0.28, base) * fac
    cv.over(vgrad('#efe8dc', '#c8bca8', base - (base - top) * 0.28, base), tr)
    n = 5 if ICON else 9
    g = (x1 - x0) / n
    for i in range(n):
        x = x0 + g * (i + 0.5)
        D(cv, parch(x, base - (base - top) * 0.18, g * 0.55, base, rise=g * 0.3), '#3a2a20', depth=-1)
        for row in (0.30, 0.58):
            yy = top + (base - top) * row - 0.03 * (((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
            D(cv, parch(x, yy + g * 0.25, g * 0.5, yy + (base - top) * 0.16, rise=g * 0.25), '#f2ece0')
            D(cv, union(*[rarch(x + dx * g * 0.15, yy + g * 0.28, g * 0.1, yy + (base - top) * 0.15) for dx in (-1, 0, 1)]), '#2a2a34', depth=-1)
    merlons(cv, x0, x1, curve_top(x0) + 0.006, 0.025 if ICON else 0.016, '#b85a3a', n=18 if ICON else 30)
    cx_ = (x0 + x1) / 2
    cw = (x1 - x0) * 0.36
    S(cv, rect(cx_ - cw / 2, top - (0.10 if ICON else 0.07), cx_ + cw / 2, top - 0.01), vgrad('#c86848', '#9a4a2c', top - 0.1, top), bv=0.006, gl=0.15, sh=0.35)
    merlons(cv, cx_ - cw / 2, cx_ + cw / 2, top - (0.10 if ICON else 0.07), 0.022 if ICON else 0.014, '#b85a3a', n=7)
    S(cv, ell(cx_, top - (0.055 if ICON else 0.04), 0.03 if ICON else 0.022), '#e8c048', bv=0.006, gl=0.7, sh=0.2)
    shaft = rect(tx - tw / 2, ttop, tx + tw / 2, base)
    S(cv, shaft, hgrad('#d07050', '#7a321e', tx - tw / 2, tx + tw / 2), bv=0.01, gl=0.25, sh=0.45)
    courses(cv, shaft, ttop, base, 0.014 if ICON else 0.008, '#5a2414', a=0.25, w=mw(0.005, 0.002), joints=False, x0=tx - tw / 2, x1=tx + tw / 2)
    for y in np.arange(ttop + 0.06, base - 0.1, 0.12):
        D(cv, rect(tx - 0.006, y, tx + 0.006, y + 0.03), '#2a1a14', depth=-1)
    gw = tw * 1.45
    gy0 = ttop - (0.06 if ICON else 0.045)
    S(cv, rect(tx - gw / 2, gy0, tx + gw / 2, ttop + 0.005), hgrad('#ffffff', '#b8b0a4', tx - gw / 2, tx + gw / 2), bv=0.006, gl=0.3, sh=0.4)
    cv.over('#8a8478', ells([(tx - gw / 2 + gw * (k + 0.5) / 6, ttop - 0.003, gw * 0.04, 0.008) for k in range(6)]) * 0.7)
    merlons(cv, tx - gw / 2, tx + gw / 2, gy0 + 0.002, 0.018 if ICON else 0.012, '#f4f0e8', n=5)
    bw2 = tw * 0.8
    by0 = gy0 - (0.075 if ICON else 0.055)
    S(cv, rect(tx - bw2 / 2, by0, tx + bw2 / 2, gy0 - 0.012), hgrad('#ffffff', '#b8b0a4', tx - bw2 / 2, tx + bw2 / 2), bv=0.005, gl=0.3, sh=0.35)
    D(cv, rarch(tx, by0 + 0.02, bw2 * 0.5, gy0 - 0.016), '#2a2a34', depth=-1)
    S(cv, rect(tx - bw2 * 0.6, by0 - 0.01, tx + bw2 * 0.6, by0 + 0.002), '#f4f0e8', bv=0.003, sh=0.2)
    S(cv, poly([(tx - bw2 * 0.3, by0 - 0.01), (tx, by0 - (0.04 if ICON else 0.03)), (tx + bw2 * 0.3, by0 - 0.01)]), '#efe8dc', bv=0.003, gl=0.3, sh=0.2)


def _table_disc(cv, cx, cy, R):
    """The Winchester Round Table: oak rim, 24 green and cream places, the Tudor rose, the king at the top."""
    S(cv, ell(cx, cy, R, R), '#6a4424', bv=R * 0.08, gl=0.4, sh=0.5)
    for k in range(24):
        a0 = -90 + 15 * k - 7.5
        cv.over('#2a7a3a' if k % 2 == 0 else '#f2ead2', pie(cx, cy, R * 0.92, a0, a0 + 15))
    cv.over('#3a2a1a', ring(cx, cy, R * 0.92, R * 0.92, mw(0.008, 0.003)) * 0.6)
    cv.over('#1a3a1a', ring(cx, cy, R * 0.72, R * 0.72, mw(0.006, 0.002)) * 0.4)
    S(cv, rect(cx - R * 0.16, cy - R * 0.90, cx + R * 0.16, cy - R * 0.36), '#efe2c0', bv=0.004, gl=0.2, sh=0.25, ol=0.45)
    S(cv, poly([(cx - R * 0.12, cy - R * 0.40), (cx - R * 0.09, cy - R * 0.66), (cx + R * 0.09, cy - R * 0.66), (cx + R * 0.12, cy - R * 0.40)]), '#b0282a', bv=0.004, gl=0.3, sh=0.1, ol=0.4)
    S(cv, ell(cx, cy - R * 0.71, R * 0.05, R * 0.06), SKINS[1], bv=0.003, gl=0.2, sh=0.1, ol=0.4)
    S(cv, poly([(cx - R * 0.05, cy - R * 0.76), (cx - R * 0.05, cy - R * 0.82), (cx - R * 0.025, cy - R * 0.79), (cx, cy - R * 0.83), (cx + R * 0.025, cy - R * 0.79), (cx + R * 0.05, cy - R * 0.82), (cx + R * 0.05, cy - R * 0.76)]), GOLD, bv=0.003, gl=0.7, sh=0.1, ol=0.4)
    tudor_rose(cv, cx, cy, R * 0.22)


def _rt_splash(cv):
    pass


@wonder(ERA, 'hall', people='none', splash=_rt_splash)
def hz_winchester_round_table(cv):
    if ICON:
        stone_wall_bg(cv, '#c8b894', h=0.08)
        cv.add('#fff0c8', blur(ell(0.3, 0.3, 0.5, 0.4), 0.1) * 0.15)
        _table_disc(cv, 0.53, 0.53, 0.40)
        return
    stone_wall_bg(cv, '#c8b894', y1=0.80, h=0.06)
    flags_floor(cv, 0.80, '#a89878')
    for x in (-0.16, 1.16):
        m = parch(x, 0.24, 0.14, 0.66, rise=0.10)
        S(cv, m, vgrad('#e8f0f8', '#a8c0d8', 0.12, 0.66), bv=0.006, gl=0.4, sh=0.0, ol=0.5)
        cv.over('#4a4a50', lines([((x, 0.12), (x, 0.66)), ((x - 0.07, 0.40), (x + 0.07, 0.40))], 0.004) * m)
        cv.add('#fff4d8', blur(poly([(x - 0.07, 0.3), (x + 0.07, 0.3), (x + 0.2 * (1 if x < 0.5 else -1), 1.0), (x, 1.0)]), 0.05) * 0.15)
    for x in (-0.04, 0.10, 0.90, 1.04):
        S(cv, rect(x - 0.016, 0.02, x + 0.016, 0.82), hgrad('#5a5a5a', '#1e1e22', x - 0.016, x + 0.016), bv=0.008, gl=0.6, sh=0.4)
        S(cv, rect(x - 0.03, 0.78, x + 0.03, 0.83), '#3a3a3e', bv=0.004, sh=0.3)
    _table_disc(cv, 0.5, 0.34, 0.27)
    coats = ('#c8282a', '#2a4a9a', '#e8c048', '#2a7a3a', '#f2ead6', '#7a2a6a', '#c8282a')
    for i, x in enumerate((0.12, 0.25, 0.38, 0.62, 0.75, 0.88, 0.50)):
        b = 0.97 if i < 6 else 0.92
        P = figure(cv, x, b, 0.30 if i < 6 else 0.26, d=1 if x < 0.5 else -1, pose='stand', coat=coats[i], legs='#8a9098', hat='helmet' if i % 2 else 'hair', hatc='#a8b0b8', skin=SKINS[i % 3])


def _ridder_splash(cv):
    pass


def ridderzaal(cv, cx, base, s):
    """The Ridderzaal front: a steep brick gable with a rose window between two slender round towers with spires."""
    B = '#a84a32'
    w = s * 0.52
    top = base - s * 0.50
    m = rect(cx - w / 2, top, cx + w / 2, base)
    S(cv, m, vgrad('#c06048', '#7a3220', top, base), bv=0.008, gl=0.15, sh=0.4)
    courses(cv, m, top, base, s * 0.018, '#5a2414', a=0.3, w=mw(0.005, 0.002), joints=False, x0=cx - w / 2, x1=cx + w / 2)
    gab = poly([(cx - w / 2, top + 0.004), (cx, base - s * 0.92), (cx + w / 2, top + 0.004)])
    S(cv, gab, vgrad('#c86a50', '#8a3a24', base - s * 0.92, top), bv=0.008, gl=0.2, sh=0.35)
    courses(cv, gab, base - s * 0.92, top, s * 0.018, '#5a2414', a=0.3, w=mw(0.005, 0.002), joints=False, x0=cx - w / 2, x1=cx + w / 2)
    cv.over('#f2ece0', lines([((cx - w / 2, top + 0.004), (cx, base - s * 0.92)), ((cx, base - s * 0.92), (cx + w / 2, top + 0.004))], mw(0.010, 0.004)) * 0.9)
    D(cv, rect(cx - w / 2, top - 0.004, cx + w / 2, top + s * 0.012), '#f2ece0')
    ry = top - s * 0.14
    S(cv, ell(cx, ry, s * 0.10, s * 0.10), '#f2ece0', bv=0.006, gl=0.3, sh=0.3)
    D(cv, ell(cx, ry, s * 0.08, s * 0.08), '#2a3a5a', depth=-1)
    cv.over('#f2ece0', union(ring(cx, ry, s * 0.04, s * 0.04, mw(0.008, 0.003)), lines([((cx, ry), (cx + s * 0.08 * math.cos(2 * math.pi * k / 8), ry + s * 0.08 * math.sin(2 * math.pi * k / 8))) for k in range(8)], mw(0.006, 0.0025))) * 0.9)
    for dx in (-0.12, 0.12):
        gwin(cv, cx + dx * s, top + s * 0.06, s * 0.09, s * 0.26, col='#2a3a5a', tracery='#f2ece0')
    D(cv, parch(cx, base - s * 0.14, s * 0.12, base, rise=s * 0.08), '#3a2418', depth=-1)
    for k in (-1, 1):
        tx = cx + k * (w / 2 + s * 0.045)
        tw = s * 0.10
        tb = rect(tx - tw / 2, base - s * 0.68, tx + tw / 2, base)
        S(cv, tb, hgrad('#c86a50', '#6a2a18', tx - tw / 2, tx + tw / 2), bv=tw * 0.3, gl=0.3, sh=0.4)
        courses(cv, tb, base - s * 0.68, base, s * 0.018, '#5a2414', a=0.3, w=mw(0.005, 0.002), joints=False, x0=tx - tw / 2, x1=tx + tw / 2)
        for y in (base - s * 0.55, base - s * 0.35):
            D(cv, rect(tx - tw * 0.12, y, tx + tw * 0.12, y + s * 0.06), '#2a2a34', depth=-1)
        D(cv, rect(tx - tw / 2, base - s * 0.69, tx + tw / 2, base - s * 0.665), '#f2ece0')
        S(cv, poly([(tx - tw * 0.62, base - s * 0.68), (tx, base - s * 1.02), (tx + tw * 0.62, base - s * 0.68)]), hgrad('#7a8694', '#2a323c', tx - tw * 0.6, tx + tw * 0.6), bv=0.006, gl=0.4, sh=0.35)
        thin(cv, line([(tx, base - s * 1.02), (tx, base - s * 1.07)], mw(0.008, 0.003)), GOLD, sh=0)
        S(cv, ell(tx, base - s * 1.075, s * 0.012), GOLD, bv=0.002, gl=0.8, sh=0)


@wonder(ERA, 'town', tod='day', horizon=0.62, clouds=0.25, people='none', splash=_ridder_splash)
def hz_ridderzaal(cv):
    if ICON:
        cobbles(cv, 0.90, '#8a7a62', a=0.35)
        ridderzaal(cv, 0.5, 0.92, 0.84)
        return
    cobbles(cv, 0.72, '#8a7a62')
    for side in (-1, 1):
        x0, x1 = (XL, 0.16) if side < 0 else (0.84, XR)
        m = rect(x0, 0.30, x1, 0.74)
        S(cv, m, vgrad('#b85a40', '#7a3220', 0.30, 0.74), bv=0.006, gl=0.1, sh=0.35)
        S(cv, poly([(x0, 0.31), (x0, 0.20), (x1, 0.20), (x1, 0.31)]), '#4a525c', bv=0.006, gl=0.3, sh=0.3)
        for x in np.arange(x0 + 0.03, x1 - 0.02, 0.06):
            for y in (0.38, 0.52):
                D(cv, rect(x, y, x + 0.025, y + 0.07), '#2a3040', depth=-1)
                D(cv, rect(x - 0.003, y - 0.006, x + 0.028, y), '#f2ece0')
        for x in np.arange(x0 + 0.05, x1 - 0.02, 0.12):
            S(cv, poly([(x - 0.025, 0.21), (x, 0.13), (x + 0.025, 0.21)]), '#b85a40', bv=0.004, sh=0.25)
            D(cv, rect(x - 0.008, 0.16, x + 0.008, 0.19), '#2a3040')
    ridderzaal(cv, 0.5, 0.76, 0.70)
    rng = cv.rng
    cx, b = 0.20, 0.92
    for k in (0, 1):
        horse(cv, cx + 0.22 + 0.10 * k, b + 0.01 * k, 0.16, d=1, col=('#2a2420', '#3a2a22')[k], legs='walk', head='high')
    S(cv, union(rrect(cx - 0.12, b - 0.20, cx + 0.12, b - 0.07, 0.03), poly([(cx - 0.10, b - 0.20), (cx - 0.06, b - 0.26), (cx + 0.06, b - 0.26), (cx + 0.10, b - 0.20)])), hgrad('#fff0a0', '#a87a20', cx - 0.12, cx + 0.12), bv=0.012, gl=0.8, sh=0.4)
    D(cv, rect(cx - 0.07, b - 0.18, cx + 0.07, b - 0.10), '#3a4a5a', depth=-1)
    S(cv, ell(cx, b - 0.275, 0.03, 0.02), GOLD, bv=0.004, gl=0.8, sh=0.2)
    spoked_wheel(cv, cx - 0.08, b - 0.04, 0.045, col='#c89a30')
    spoked_wheel(cv, cx + 0.09, b - 0.035, 0.04, col='#c89a30')
    crowd(cv, XL + 0.02, -0.02, 0.96, 0.08, ['#2a3a5a', '#6a4a2a', '#e8a030', '#3a3a3a', '#8a2a2a'], hats=('hair', 'top', 'bowler'))
    crowd(cv, 0.62, XR - 0.02, 0.97, 0.08, ['#2a3a5a', '#6a4a2a', '#e8a030', '#3a3a3a', '#8a2a2a'], hats=('hair', 'top', 'bowler'))


def orloj_dial(cv, cx, cy, R):
    """The astronomical dial: the black ring of the old Czech hours, the blue day sky, the dark night, the dawn and dusk
    bands, the gold Roman hours, the eccentric zodiac ring, the sun hand and the moon."""
    S(cv, ell(cx, cy, R * 1.08, R * 1.08), '#8a7a5a', bv=R * 0.06, gl=0.3, sh=0.45)
    cv.over('#1a1a1e', ell(cx, cy, R, R))
    cv.over('#e8c048', ells([(cx + R * 0.91 * math.cos(2 * math.pi * k / 24), cy + R * 0.91 * math.sin(2 * math.pi * k / 24), R * 0.035, R * 0.035) for k in range(24)]))
    inner = ell(cx, cy, R * 0.82, R * 0.82)
    cv.over('#2a2420', inner)
    cv.over(vgrad('#4a8ad8', '#2a5ab0', cy - R * 0.82, cy + R * 0.2), inner * (1 - ell(cx, cy + R * 0.75, R * 0.95, R * 0.75)))
    cv.over('#b0502a', inner * ring(cx, cy + R * 0.75, R * 0.95, R * 0.75, R * 0.10) * 0.9)
    cv.over('#e8c048', lines([((cx + R * 0.62 * math.cos(2 * math.pi * k / 12), cy + R * 0.62 * math.sin(2 * math.pi * k / 12)), (cx + R * 0.80 * math.cos(2 * math.pi * k / 12), cy + R * 0.80 * math.sin(2 * math.pi * k / 12))) for k in range(12)], mw(0.012, 0.004)) * inner * 0.9)
    zx, zy, zr = cx, cy - R * 0.22, R * 0.56
    S(cv, ring(zx, zy, zr, zr, R * 0.11), '#d8a838', bv=R * 0.03, gl=0.7, sh=0.35)
    cv.over('#6a4a10', lines([((zx + (zr - R * 0.05) * math.cos(2 * math.pi * k / 12), zy + (zr - R * 0.05) * math.sin(2 * math.pi * k / 12)), (zx + (zr + R * 0.05) * math.cos(2 * math.pi * k / 12), zy + (zr + R * 0.05) * math.sin(2 * math.pi * k / 12))) for k in range(12)], mw(0.006, 0.002)) * 0.8)
    a = math.radians(-55)
    sx, sy = cx + R * 0.70 * math.cos(a), cy + R * 0.70 * math.sin(a)
    S(cv, union(line([(cx - R * 0.15 * math.cos(a), cy - R * 0.15 * math.sin(a)), (cx + R * 0.95 * math.cos(a), cy + R * 0.95 * math.sin(a))], R * 0.04), poly([(cx + R * 0.95 * math.cos(a) + R * 0.05 * math.sin(a), cy + R * 0.95 * math.sin(a) - R * 0.05 * math.cos(a)), (cx + R * 1.06 * math.cos(a), cy + R * 1.06 * math.sin(a)), (cx + R * 0.95 * math.cos(a) - R * 0.05 * math.sin(a), cy + R * 0.95 * math.sin(a) + R * 0.05 * math.cos(a))])), GOLD, bv=0.004, gl=0.8, sh=0.35)
    S(cv, star(sx, sy, R * 0.13, 12, 0.6), '#ffd84a', bv=0.004, gl=0.8, sh=0.3)
    b = math.radians(200)
    mx, my = cx + R * 0.50 * math.cos(b), cy + R * 0.50 * math.sin(b)
    thin(cv, line([(cx, cy), (mx, my)], R * 0.025), '#c8ccd2', sh=0.2)
    S(cv, ell(mx, my, R * 0.09, R * 0.09), '#d8dce2', bv=R * 0.03, gl=0.8, sh=0.3)
    cv.over('#1a1a1e', ell(mx, my, R * 0.09, R * 0.09) * rect(mx, my - R, mx + R, my + R))
    S(cv, ell(cx, cy, R * 0.06, R * 0.06), GOLD, bv=0.004, gl=0.8, sh=0.3)


def skeleton(cv, x, base, s, d=-1, with_bell=True):
    """The Death figure of the Orloj: a bone-white skeleton holding a bell rope (and a small bell)."""
    BONE = '#f2ece0'
    hx, hy = x, base - s * 0.88
    thin(cv, lines([((x, base - s * 0.78), (x, base - s * 0.45)), ((x, base - s * 0.45), (x - s * 0.06, base)), ((x, base - s * 0.45), (x + s * 0.06, base)),
                    ((x, base - s * 0.72), (x + d * s * 0.16, base - s * 0.58)), ((x + d * s * 0.16, base - s * 0.58), (x + d * s * 0.20, base - s * 0.78)),
                    ((x, base - s * 0.72), (x - d * s * 0.12, base - s * 0.50))], mw(0.014, 0.006)), BONE, sh=0.35)
    cv.over(BONE, lines([((x - s * 0.07, base - s * (0.70 - 0.05 * k)), (x + s * 0.07, base - s * (0.70 - 0.05 * k))) for k in range(4)], mw(0.008, 0.003)))
    S(cv, ell(hx, hy, s * 0.08, s * 0.095), BONE, bv=s * 0.03, gl=0.4, sh=0.3)
    cv.over('#1a1a1e', ells([(hx - s * 0.03, hy - s * 0.01, s * 0.02, s * 0.022), (hx + s * 0.03, hy - s * 0.01, s * 0.02, s * 0.022)]))
    if not with_bell:
        return
    thin(cv, line([(x + d * s * 0.20, base - s * 0.78), (x + d * s * 0.20, base - s * 1.05)], mw(0.006, 0.002)), '#5a4a3a', sh=0)
    bell(cv, x + d * s * 0.20, base - s * 1.10, s * 0.14, col='#c8a050')


def _orloj_splash(cv):
    pass


@wonder(ERA, 'town', tod='day', horizon=0.70, clouds=0.25, people='none', splash=_orloj_splash)
def hz_prague_astronomical_clock(cv):
    if ICON:
        stone_wall_bg(cv, '#9a907e', h=0.07)
        S(cv, parch(0.47, 0.18, 0.86, 0.98, rise=0.16), vgrad('#b8ae9a', '#7a7262', 0.0, 1.0), bv=0.012, gl=0.2, sh=0.4)
        orloj_dial(cv, 0.47, 0.55, 0.33)
        skeleton(cv, 0.88, 0.80, 0.36, d=-1)
        return
    for (x0, x1, c, h) in ((XL, -0.06, '#e8c890', 0.44), (-0.06, 0.16, '#d8a8a0', 0.40), (0.84, 1.02, '#f0e0b8', 0.42), (1.02, XR, '#c8d0b0', 0.46)):
        m = rect(x0, 0.78 - h, x1, 0.80)
        S(cv, m, vgrad(lighten(c, 0.06), darken(c, 0.15), 0.78 - h, 0.8), bv=0.006, gl=0.1, sh=0.35)
        S(cv, poly([(x0, 0.78 - h), ((x0 + x1) / 2, 0.78 - h - 0.12), (x1, 0.78 - h)]), c, bv=0.006, gl=0.15, sh=0.3)
        for x in np.arange(x0 + 0.03, x1 - 0.03, 0.06):
            for y in np.arange(0.78 - h + 0.05, 0.72, 0.09):
                D(cv, rect(x, y, x + 0.025, y + 0.05), '#3a3a44', depth=-1)
    cobbles(cv, 0.80, '#8a8070')
    T = rect(0.18, 0.02, 0.82, 0.82)
    S(cv, T, vgrad('#b8ae98', '#7a7060', 0.0, 0.82), bv=0.012, gl=0.15, sh=0.45)
    tex(cv, T, 0.2, 30)
    courses(cv, T, 0.02, 0.82, 0.05, '#5a5444', a=0.3, w=0.002, x0=0.18, x1=0.82)
    for x in (0.38, 0.56):
        D(cv, rarch(x, 0.10, 0.06, 0.17), '#1e1e24', depth=-1)
    figure(cv, 0.38, 0.17, 0.06, pose='stand', coat='#c8a050', robe='#c8a050', skin=SKINS[1])
    S(cv, parch(0.47, 0.30, 0.50, 0.63, rise=0.10), '#9a9080', bv=0.01, gl=0.2, sh=0.4)
    orloj_dial(cv, 0.47, 0.44, 0.18)
    S(cv, ell(0.47, 0.72, 0.09, 0.09), '#d8c8a0', bv=0.01, gl=0.3, sh=0.4)
    cv.over('#e8c048', ring(0.47, 0.72, 0.075, 0.075, 0.008))
    cv.over('#3a6a9a', ell(0.47, 0.72, 0.035, 0.035))
    skeleton(cv, 0.72, 0.56, 0.16, d=-1)
    crowd(cv, XL + 0.02, XR - 0.02, 0.98, 0.09, ['#3a3a4a', '#6a4a2a', '#2a4a6a', '#8a2a2a', '#e8dcc0', '#3a5a3a'], hats=('hair', 'coif', 'hair', 'basin'))


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fm', procs=3)
