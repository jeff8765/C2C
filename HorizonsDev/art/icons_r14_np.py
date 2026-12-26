"""Round 14 "Cavalcade" - thread NP "The Blue Helmet" (peacekeeping): 3 technology icons (no thread seal, decision 33),
10 ordinary buildings, 2 World Wonders (Jerusalem truce supervision 1948, Namibia transition 1989) and the capstone
National Wonder (icon + splash from ONE scene each) of content/r14/staging/NP/_work/art_NP.tsv. Painter r14-art-f2,
2026-12-06.

House rules of this thread (review_NP.md section 6): plain light-blue helmets, berets, pennants and cloths with NO
lettering, badge or emblem; white vehicles without letters or insignia; no national flags; no protected emblem; weapons
only as objects (the disarmament depot cuts old rifles apart).

    python icons_r14_np.py [ids] --procs 4                                                         -> out/r14_np/icon
    $env:PAINT_MODE='splash'; python icons_r14_np.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_np/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_ud import tyre                                     # noqa: F401
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
BLUE = '#5aa8e0'          # the plain light blue
KHAKI, OLIVE = '#b8a478', '#6a7a3a'
JSTONE = '#e8dcc0'        # Jerusalem stone


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def helmet(cv, cx, cy, s, col=BLUE, cracked=False):
    """A plain combat helmet seen from the side: a dome on a narrow brim, no marks. (cx, cy) = centre of the brim."""
    dome = ell(cx, cy, s * 0.48, s * 0.46) * band(-9, cy + 0.002)
    S(cv, union(dome, rrect(cx - s * 0.56, cy - s * 0.03, cx + s * 0.56, cy + s * 0.06, s * 0.03)),
      rgrad(cx - s * 0.18, cy - s * 0.28, s * 0.8, lighten(col, 0.35), darken(col, 0.35)), bv=s * 0.12, gl=0.7, sh=0.45)
    D(cv, rect(cx - s * 0.48, cy - s * 0.09, cx + s * 0.48, cy - s * 0.05) * dome, darken(col, 0.15), ol=0.1)
    if cracked:
        thin(cv, line([(cx + s * 0.05, cy - s * 0.46), (cx + s * 0.12, cy - s * 0.30), (cx + s * 0.04, cy - s * 0.18), (cx + s * 0.10, cy - s * 0.05)], mw(0.008, 0.003)), '#1e1e22', sh=0, ol=0)


def beret(cv, cx, cy, s, col=BLUE):
    S(cv, union(ell(cx + s * 0.08, cy - s * 0.12, s * 0.42, s * 0.20), rrect(cx - s * 0.34, cy - s * 0.10, cx + s * 0.30, cy + s * 0.04, s * 0.04)),
      rgrad(cx - s * 0.1, cy - s * 0.2, s * 0.6, lighten(col, 0.3), darken(col, 0.3)), bv=s * 0.1, gl=0.4, sh=0.35)
    D(cv, rect(cx - s * 0.34, cy - s * 0.02, cx + s * 0.30, cy + s * 0.04), '#2a2a2e', ol=0.1)


def jeep(cv, cx, base, L, d=1, col='#f4f4f0'):
    """An open white jeep in side view, no letters: flat bonnet, folded windscreen, spare wheel at the back."""
    def X(t):
        return cx + d * L * (t - 0.5)
    h = L * 0.42
    S(cv, poly([(X(0.0), base - h * 0.30), (X(0.0), base - h * 0.78), (X(0.55), base - h * 0.78), (X(0.60), base - h * 0.82),
                (X(1.0), base - h * 0.80), (X(1.0), base - h * 0.30)]), vgrad('#ffffff', darken(col, 0.2), base - h, base), bv=0.008, gl=0.6, sh=0.4)
    thin(cv, line([(X(0.58), base - h * 0.80), (X(0.52), base - h * 1.18)], mw(0.010, 0.004)), '#5a626c', sh=0.1)
    S(cv, ell(X(-0.02), base - h * 0.58, L * 0.10, h * 0.22), '#2a2a2e', bv=0.004, gl=0.4, sh=0.2)
    for t in (0.20, 0.82):
        S(cv, ell(X(t), base - h * 0.32, L * 0.15, h * 0.2) * band(-9, base - h * 0.32), darken(col, 0.1), bv=0.004, sh=0.1)
        tyre(cv, X(t), base - h * 0.24, h * 0.26)


def truck(cv, cx, base, L, d=1, col='#f4f4f0'):
    def X(t):
        return cx + d * L * (t - 0.5)
    h = L * 0.48
    S(cv, rect(min(X(0.0), X(0.66)), base - h, max(X(0.0), X(0.66)), base - h * 0.25), vgrad('#ffffff', darken(col, 0.2), base - h, base), bv=0.008, gl=0.4, sh=0.4)
    S(cv, poly([(X(0.68), base - h * 0.25), (X(0.68), base - h * 0.80), (X(0.88), base - h * 0.80), (X(1.0), base - h * 0.50), (X(1.0), base - h * 0.25)]),
      vgrad('#ffffff', darken(col, 0.2), base - h, base), bv=0.008, gl=0.6, sh=0.4)
    D(cv, poly([(X(0.72), base - h * 0.74), (X(0.86), base - h * 0.74), (X(0.95), base - h * 0.52), (X(0.72), base - h * 0.52)]), '#2a3a4a', gl=0.8)
    for t in (0.18, 0.40, 0.86):
        tyre(cv, X(t), base - h * 0.2, h * 0.2)


def sandbags(cv, x0, x1, base, rows=3, col='#c8b080'):
    for r in range(rows):
        y = base - r * 0.045
        off = 0.03 if r % 2 else 0.0
        for x in np.arange(x0 + off, x1 - 0.03, 0.06):
            S(cv, rrect(x, y - 0.045, x + 0.058, y, 0.018), vgrad(lighten(col, 0.1), darken(col, 0.2), y - 0.045, y), bv=0.01, gl=0.2, sh=0.3)


def barrel(cv, cx, base, w, h, col='#8a8a80', band_='#f4f4f0'):
    S(cv, union(rect(cx - w / 2, base - h, cx + w / 2, base), ell(cx, base, w / 2, w * 0.12)), hgrad(lighten(col, 0.2), darken(col, 0.35), cx - w / 2, cx + w / 2), bv=0.008, gl=0.5, sh=0.4)
    S(cv, ell(cx, base - h, w / 2, w * 0.12), lighten(col, 0.1), bv=0.004, gl=0.4, sh=0)
    D(cv, rect(cx - w / 2, base - h * 0.62, cx + w / 2, base - h * 0.52), band_)


def marker_stake(cv, x, base, h, w=0.022):
    """A demining marker: a wooden stake with a red top over a white band."""
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), '#a8885a', bv=0.003, gl=0.3, sh=0.35)
    S(cv, rect(x - w * 0.7, base - h, x + w * 0.7, base - h * 0.72), '#d0281e', bv=0.004, gl=0.6, sh=0.2)
    D(cv, rect(x - w * 0.7, base - h * 0.72, x + w * 0.7, base - h * 0.60), '#f8f6f0', ol=0.3)


def rifle(cv, x0, y0, x1, y1, col='#4a4e54', stock='#6a4a2a'):
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    sx, sy = x0 + ux * L * 0.30, y0 + uy * L * 0.30
    S(cv, line([(x0, y0), (sx, sy)], mw(0.028, 0.012)), stock, bv=0.004, gl=0.4, sh=0.3)
    S(cv, line([(sx, sy), (x1, y1)], mw(0.014, 0.006)), col, bv=0.003, gl=0.8, sh=0.3)


def pouched_rat(cv, cx, base, L, d=1, col='#8a6a50'):
    """An African giant pouched rat sniffing the ground, in a small red harness: long body, big ears, long pale-tipped tail."""
    def X(t):
        return cx + d * L * t
    thin(cv, line(bez3((X(-0.40), base - L * 0.10), (X(-0.70), base - L * 0.02), (X(-0.85), base - L * 0.02), (X(-1.10), base - L * 0.06), n=12), L * 0.035), '#c8a890', sh=0.1)
    body = union(ell(X(-0.08), base - L * 0.16, L * 0.36, L * 0.15), ell(X(0.30), base - L * 0.10, L * 0.17, L * 0.10),
                 poly([(X(0.38), base - L * 0.16), (X(0.56), base - L * 0.03), (X(0.40), base - L * 0.02)]))
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.25), base - L * 0.3, base), bv=L * 0.06, gl=0.3, sh=0.4)
    D(cv, ell(X(0.10), base - L * 0.04, L * 0.30, L * 0.04), '#d8c8b0', ol=0.1)             # pale belly
    S(cv, ell(X(0.22), base - L * 0.22, L * 0.07, L * 0.09), '#c89a88', bv=0.004, gl=0.3, sh=0.2)   # ear
    S(cv, ell(X(0.36), base - L * 0.13, L * 0.018), '#141414', bv=0.002, gl=0.9, sh=0)
    S(cv, ell(X(0.56), base - L * 0.03, L * 0.02), '#d88a8a', bv=0.002, sh=0)
    for k in (-0.30, 0.05, 0.26):
        thin(cv, line([(X(k), base - L * 0.06), (X(k + 0.03), base)], L * 0.04), '#d8b8a0', sh=0.1)
    S(cv, union(line([(X(0.10), base - L * 0.30), (X(0.12), base - L * 0.04)], L * 0.035), line([(X(0.10), base - L * 0.22), (X(-0.24), base - L * 0.30)], L * 0.035)), '#d0281e', bv=0.003, gl=0.5, sh=0.1)
    return (X(-0.24), base - L * 0.31)


def sand_table(cv, x0, x1, top, legs=True):
    """A sand-table model on trestles: brown hills, grey roads, small plain light-blue markers along a line."""
    if legs:
        for x in (x0 + 0.04, x1 - 0.04):
            thin(cv, union(line([(x - 0.03, top + 0.20), (x, top + 0.04)], mw(0.012, 0.005)), line([(x + 0.03, top + 0.20), (x, top + 0.04)], mw(0.012, 0.005))), '#6a4a2a', sh=0.3)
    m = poly([(x0 + 0.03, top - 0.06), (x1 - 0.03, top - 0.06), (x1, top + 0.04), (x0, top + 0.04)])
    S(cv, m, '#c8a86a', bv=0.006, gl=0.2, sh=0.4)
    w = x1 - x0
    for cx_, s_ in ((0.25, 0.10), (0.50, 0.14), (0.78, 0.09)):
        S(cv, ell(x0 + w * cx_, top - 0.005, w * s_, 0.06) * band(-9, top + 0.02) * m, '#9a7a4a', bv=0.01, gl=0.2, sh=0.2)
    cv.over('#6a6a6a', line([(x0 + w * 0.05, top + 0.02), (x0 + w * 0.40, top - 0.02), (x0 + w * 0.95, top + 0.01)], mw(0.006, 0.0025)) * m)
    for t in np.linspace(0.18, 0.82, 5):
        S(cv, rect(x0 + w * t - 0.006, top - 0.05 + 0.02 * math.sin(t * 9), x0 + w * t + 0.006, top - 0.02 + 0.02 * math.sin(t * 9)), BLUE, bv=0.002, gl=0.6, sh=0.2, ol=0.4)


def acacia(cv, x, base, h, col='#6a8a3a'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, h, col, '#4a3a2a', half=0.72, top=0.86, thick=0.16)


# ===================================================================================== technologies (3)
@tech('atomic', mark=False)
def hz_tech_peacekeeping(cv):
    S(cv, poly([(0.10, 0.80), (0.70, 0.80), (0.76, 0.90), (0.06, 0.90)]), '#f8f8f4', bv=0.012, gl=0.3, sh=0.45)   # folded white cloth
    cv.over('#d8d8d0', lines([((0.12, 0.84), (0.72, 0.84)), ((0.10, 0.87), (0.74, 0.87))], mw(0.006, 0.002)) * 0.7)
    helmet(cv, 0.40, 0.76, 0.56)
    for k in (-1, 1):                                                                      # olive binoculars
        S(cv, rrect(0.78 + k * 0.05 - 0.04, 0.62, 0.78 + k * 0.05 + 0.04, 0.84, 0.02), OLIVE, bv=0.01, gl=0.4, sh=0.4)
        S(cv, ell(0.78 + k * 0.05, 0.62, 0.035, 0.014), '#2a3a4a', bv=0.004, gl=0.9, sh=0)
    S(cv, rect(0.76, 0.68, 0.80, 0.74), darken(OLIVE, 0.2), bv=0.003, sh=0.1)


@tech('atomic', mark=False)
def hz_tech_peacebuilding(cv):
    cx, cy, s = 0.50, 0.66, 0.70                                                          # a cracked steel helmet, upside down, full of earth
    bowl = ell(cx, cy, s * 0.46, s * 0.40) * band(cy - 0.002, 9)
    S(cv, union(bowl, rrect(cx - s * 0.54, cy - s * 0.05, cx + s * 0.54, cy + s * 0.03, s * 0.03)), rgrad(cx - s * 0.2, cy + s * 0.05, s * 0.7, '#b8bcc0', '#4a5058'), bv=s * 0.1, gl=0.7, sh=0.5)
    S(cv, ell(cx, cy - s * 0.01, s * 0.48, s * 0.07), '#5a3a22', bv=0.01, gl=0.2, sh=0.1)
    thin(cv, line([(cx + s * 0.12, cy + s * 0.02), (cx + s * 0.18, cy + s * 0.16), (cx + s * 0.10, cy + s * 0.26), (cx + s * 0.16, cy + s * 0.36)], mw(0.010, 0.004)), '#1e1e22', sh=0, ol=0)
    thin(cv, line(bez3((cx, cy - s * 0.02), (cx - 0.02, cy - 0.12), (cx + 0.03, cy - 0.20), (cx + 0.01, cy - 0.32), n=12), mw(0.016, 0.006)), '#5a7a2a', sh=0.2)
    for (x, y, a, sz) in ((0.49, 0.48, 40, 0.10), (0.53, 0.43, -40, 0.11), (0.48, 0.38, 50, 0.09), (0.52, 0.34, -30, 0.08)):   # olive leaves
        S(cv, rot(ell(x + (0.04 if a < 0 else -0.04), y, sz * 0.5, sz * 0.15), a, x, y), '#6a9a3a', bv=0.008, gl=0.5, sh=0.25)


@tech('atomic', mark=False)
def hz_tech_humanitarian_demining(cv):
    S(cv, poly([(0.02, 0.70), (0.98, 0.64), (0.98, 0.94), (0.02, 0.94)]), vgrad('#a87a4a', '#6a4a2a', 0.64, 0.94), bv=0.01, gl=0.1, sh=0.3)   # cleared earth
    cv.img = np.clip(cv.img * (1 - 0.12 * noise(cv.rng, 50, 1)[..., None] * poly([(0.02, 0.70), (0.98, 0.64), (0.98, 0.94), (0.02, 0.94)])[..., None]), 0, 1)
    marker_stake(cv, 0.24, 0.80, 0.62, w=0.05)
    thin(cv, line([(0.40, 0.82), (0.84, 0.50)], mw(0.022, 0.009)), '#4a4e54', sh=0.35)     # the metal detector lying down
    S(cv, rot(ell(0.38, 0.84, 0.13, 0.05), 8, 0.38, 0.84), '#2a2c30', bv=0.012, gl=0.6, sh=0.4)
    D(cv, rot(ring(0.38, 0.84, 0.10, 0.035, mw(0.008, 0.003)), 8, 0.38, 0.84), '#e8c020', ol=0)
    S(cv, rrect(0.64, 0.58, 0.74, 0.66, 0.012), '#e8c020', bv=0.006, gl=0.5, sh=0.3)
    S(cv, line([(0.80, 0.52), (0.90, 0.44)], mw(0.03, 0.012)), '#1e1e22', bv=0.006, gl=0.4, sh=0.3)


# ===================================================================================== ordinary buildings (10)
@building('atomic', 'desert', tod='day', ground='#d8bc88', horizon=0.62)
def hz_truce_observers_post(cv):
    S(cv, poly([(XL, 0.86), (0.20, 0.66), (0.44, 0.56), (0.70, 0.58), (0.92, 0.70), (XR, 0.86), (XR, 1.02), (XL, 1.02)]), vgrad('#e0c494', '#a88a5a', 0.56, 1.0), bv=0.01, gl=0.1, sh=0.3)   # bare hilltop
    x0, x1, base = 0.30, 0.70, 0.62
    for x in (x0 + 0.02, x1 - 0.02):                                                      # hut on short legs, lookout platform
        S(cv, rect(x - 0.01, 0.50, x + 0.01, base + 0.02), '#9aa0a8', bv=0.003, sh=0.3)
    S(cv, rect(x0, 0.34, x1, 0.52), vgrad('#ffffff', '#c8ccd0', 0.34, 0.52), bv=0.008, gl=0.4, sh=0.45)
    cv.over('#d8dce0', lines([((x, 0.35), (x, 0.51)) for x in np.arange(x0 + 0.05, x1, 0.06)], mw(0.004, 0.0015)) * 0.7)
    D(cv, rect(0.40, 0.38, 0.52, 0.46), '#2a3a4a', gl=0.6)
    S(cv, rect(x0 - 0.04, 0.30, x1 + 0.04, 0.34), '#e8e8e4', bv=0.004, gl=0.4, sh=0.35)     # the lookout platform with a rail
    thin(cv, union(*[line([(x, 0.30), (x, 0.24)], mw(0.008, 0.003)) for x in np.arange(x0 - 0.03, x1 + 0.05, 0.07)], line([(x0 - 0.04, 0.24), (x1 + 0.04, 0.24)], mw(0.008, 0.003))), '#c8ccd0', sh=0.2)
    thin(cv, line([(0.64, 0.30), (0.64, 0.06)], mw(0.010, 0.004)), '#8a929c', sh=0.2)      # mast + plain light blue pennant
    S(cv, poly([(0.645, 0.07), (0.86, 0.11), (0.645, 0.15)]), BLUE, bv=0.004, gl=0.4, sh=0.3)
    thin(cv, line([(0.34, 0.52), (0.22, 0.66)], mw(0.012, 0.005)), '#9aa0a8', sh=0.2)        # ladder
    jeep(cv, 0.82, 0.72, 0.20, d=-1)


@building('atomic', 'interior')
def hz_peacekeepers_barracks(cv):
    room(cv, '#c8c0a0', '#8a7a58', fy=0.62, light=0.2)
    S(cv, rect(0.02, 0.18, 0.98, 0.22), '#7a5a3a', bv=0.004, gl=0.3, sh=0.35)              # peg rail
    for i, x in enumerate((0.12, 0.30, 0.50, 0.70, 0.88)):
        S(cv, ell(x, 0.24, 0.012), '#5a4028', bv=0.003, sh=0.2)
        if i % 2 == 0:
            beret(cv, x, 0.36, 0.28)
        else:
            helmet(cv, x, 0.42, 0.24, col='#f4f4f0')
    for k, x0 in enumerate((0.02, 0.52)):                                                  # neat army cots
        S(cv, rect(x0, 0.70, x0 + 0.46, 0.78), KHAKI, bv=0.01, gl=0.2, sh=0.4)
        S(cv, rect(x0, 0.68, x0 + 0.46, 0.71), '#6a6a4a', bv=0.004, gl=0.2, sh=0.2)
        S(cv, rrect(x0 + 0.02, 0.64, x0 + 0.14, 0.70, 0.02), '#f4f2ea', bv=0.012, gl=0.3, sh=0.3)
        cv.over('#8a7a50', line([(x0 + 0.18, 0.72), (x0 + 0.44, 0.72)], mw(0.006, 0.002)) * 0.6)
        for x in (x0 + 0.03, x0 + 0.43):
            thin(cv, line([(x, 0.78), (x, 0.90)], mw(0.012, 0.005)), '#4a4a40', sh=0.3)
    S(cv, rect(0.40, 0.84, 0.60, 0.94), OLIVE, bv=0.008, gl=0.3, sh=0.4)                    # a footlocker


@building('atomic', 'interior')
def hz_mixed_armistice_commission(cv):
    room(cv, '#d8d4cc', '#8a7a68', fy=0.50, light=0.2)
    S(cv, rect(0.30, 0.08, 0.70, 0.40), BLUE, bv=0.01, gl=0.3, sh=0.35)                    # plain light blue cloth on the wall
    cv.over(darken(BLUE, 0.2), lines([((x, 0.09), (x, 0.39)) for x in np.arange(0.34, 0.70, 0.06)], mw(0.006, 0.002)) * 0.5)
    tab = poly([(0.40, 0.50), (0.60, 0.50), (0.82, 0.96), (0.18, 0.96)])                    # the long table, in perspective
    for t in np.linspace(0.1, 0.9, 5):                                                      # two rows of empty chairs facing each other
        y = 0.50 + 0.46 * t ** 0.9
        hw = 0.10 + 0.22 * t
        s = 0.05 + 0.08 * t
        for d in (-1, 1):
            x = 0.5 + d * (hw + s * 0.6)
            S(cv, rect(x - s * 0.4, y - s * 1.2, x + s * 0.4, y), '#7a5030', bv=0.004, gl=0.3, sh=0.3)
            S(cv, rect(x - (s * 0.4 if d > 0 else s * 0.5), y - s * 0.4, x + (s * 0.5 if d > 0 else s * 0.4), y - s * 0.25), '#8a6038', bv=0.003, sh=0.2)
    S(cv, tab, vgrad('#9a6a3a', '#6a4424', 0.5, 0.96), bv=0.01, gl=0.4, sh=0.45)
    S(cv, rect(0.46, 0.40, 0.54, 0.50), '#6a4424', bv=0.006, gl=0.3, sh=0.3)               # the single chair at the head
    S(cv, rect(0.45, 0.38, 0.55, 0.42), '#7a5030', bv=0.004, sh=0.2)
    for t in (0.3, 0.6):
        y = 0.50 + 0.46 * t
        for d in (-1, 1):
            S(cv, rect(0.5 + d * (0.05 + 0.12 * t) - 0.025, y - 0.012, 0.5 + d * (0.05 + 0.12 * t) + 0.025, y + 0.012), '#f4f2ea', bv=0.002, sh=0.2)


@building('atomic', 'city', tod='day', ground='#b8a88a', horizon=0.56)
def hz_buffer_zone_headquarters(cv):
    cv.over('#c8bca0', poly([(0.40, 0.56), (0.60, 0.56), (1.0, 1.02), (0.0, 1.02)]))       # the empty street
    for d in (-1, 1):                                                                      # shuttered houses each side
        S(cv, poly([(0.5 + d * 0.10, 0.20), (0.5 + d * 0.60, 0.0), (0.5 + d * 0.60, 0.80), (0.5 + d * 0.10, 0.58)]), '#d8c8a8', bv=0.008, gl=0.1, sh=0.3)
        for k in range(3):
            xa = 0.5 + d * (0.14 + 0.10 * k)
            D(cv, rect(min(xa, xa + d * 0.05), 0.30 - 0.04 * k, max(xa, xa + d * 0.05), 0.40 - 0.03 * k), '#5a6a5a', depth=-1)
    for d in (-1, 1):                                                                      # two lines of barrels and sandbags, facing
        sandbags(cv, 0.5 + (d - 1) * 0.25 if d < 0 else 0.62, 0.38 if d < 0 else 1.0, 0.88, rows=2)
        for k in range(2):
            barrel(cv, 0.5 + d * (0.30 + 0.10 * k), 0.80, 0.07, 0.10, col='#8a8a7a' if k else '#6a7a5a')
    S(cv, rect(0.47, 0.30, 0.53, 0.70), '#f4f4f0', bv=0.006, gl=0.4, sh=0.4)               # the white watchtower between them
    S(cv, rect(0.41, 0.16, 0.59, 0.30), '#f8f8f4', bv=0.008, gl=0.4, sh=0.45)
    D(cv, rect(0.43, 0.19, 0.57, 0.24), '#2a3a4a', gl=0.6)
    S(cv, poly([(0.38, 0.17), (0.50, 0.10), (0.62, 0.17)]), BLUE, bv=0.006, gl=0.4, sh=0.35)


@building('atomic', 'workshop')
def hz_disarmament_depot(cv):
    room(cv, '#5a5448', '#3a342a', fy=0.70, light=0.15)
    rng = cv.rng
    for _ in range(16):                                                                    # a heap of old rifles
        x = 0.08 + 0.50 * rng.random()
        y = 0.72 + 0.20 * rng.random()
        a = (rng.random() - 0.5) * 1.2
        L = 0.30
        rifle(cv, x - L / 2 * math.cos(a), y + L / 2 * math.sin(a), x + L / 2 * math.cos(a), y - L / 2 * math.sin(a))
    P = figure(cv, 0.78, 0.94, 0.56, d=-1, pose='work', coat=KHAKI, legs='#5a5040', hat='hardhat', hatc='#3a3a3a')   # the worker
    hx, hy = P['a1'][1]
    S(cv, rect(P['h'][0] - 0.05, P['h'][1] - 0.02, P['h'][0] + 0.0, P['h'][1] + 0.03), '#1e2a1e', bv=0.003, gl=0.7, sh=0)  # welding visor
    tip = (0.50, 0.70)
    thin(cv, line([(hx, hy), tip], mw(0.014, 0.006)), '#9aa0a8', sh=0.2)                   # cutting torch
    cv.glow(ell(tip[0], tip[1], 0.02), '#ffffff', 0.05, 1.0)
    for _ in range(26):                                                                    # sparks flying
        a = math.radians(200 + 140 * rng.random())
        r = 0.05 + 0.20 * rng.random()
        e = (tip[0] + r * math.cos(a), tip[1] + r * math.sin(a) * 0.8)
        cv.add('#ffb040', line([(tip[0] + r * 0.6 * math.cos(a), tip[1] + r * 0.6 * math.sin(a) * 0.8), e], mw(0.006, 0.0025)) * 0.95)
    rifle(cv, 0.26, 0.66, 0.48, 0.70, col='#5a5e64')                                       # the rifle on the block, cut in two
    rifle(cv, 0.52, 0.70, 0.66, 0.72, col='#5a5e64')
    S(cv, rect(0.30, 0.71, 0.66, 0.76), '#3a3c40', bv=0.006, gl=0.4, sh=0.4)


@building('atomic', 'interior')
def hz_transitional_administration_office(cv):
    room(cv, '#e8eef2', '#9aa8b4', fy=0.60, light=0.15)
    cv.add('#bfe0ff', band(-1, 0.6) * 0.08)
    thin(cv, line([(0.50, 0.0), (0.50, 0.08)], mw(0.012, 0.005)), '#5a5e66', sh=0)          # ceiling fan
    S(cv, ell(0.50, 0.09, 0.04, 0.02), '#5a5e66', bv=0.004, gl=0.6, sh=0.2)
    for a in (0, 120, 240):
        S(cv, rot(ell(0.50 + 0.14, 0.09, 0.12, 0.015), a * 0.12, 0.50, 0.09) if a == 0 else rot(ell(0.50 - 0.12, 0.10 + (0.006 if a == 120 else -0.006), 0.10, 0.012), 0, 0.5, 0.09), '#8a6a44', bv=0.003, gl=0.4, sh=0.3)
    S(cv, rect(0.04, 0.66, 0.96, 0.72), '#8a6038', bv=0.01, gl=0.4, sh=0.45)               # the plain desk
    S(cv, rect(0.08, 0.72, 0.92, 0.98), '#6a4426', bv=0.006, sh=0.3)
    for k in range(7):                                                                     # piles of stamped forms
        for j, x in enumerate((0.20, 0.42)):
            if k < 7 - 2 * j:
                y = 0.65 - k * 0.022
                S(cv, rect(x - 0.10 + 0.004 * (k % 2), y - 0.02, x + 0.10 + 0.004 * (k % 2), y), '#f8f8f4', bv=0.002, gl=0.1, sh=0.3, ol=0.35)
    for x, y in ((0.24, 0.50), (0.45, 0.54)):
        D(cv, ring(x, y, 0.025, 0.012, mw(0.008, 0.003)), '#3a5ab0', ol=0)
    for k, c in enumerate(('#2a4a7a', '#7a2a2a', '#2a5a3a')):                              # ledgers
        S(cv, rect(0.56, 0.64 - k * 0.035, 0.74, 0.665 - k * 0.035), c, bv=0.004, gl=0.4, sh=0.3)
        D(cv, rect(0.72, 0.64 - k * 0.035, 0.74, 0.665 - k * 0.035), '#f2ead6', ol=0.2)
    S(cv, rect(0.78, 0.54, 0.94, 0.66), '#5a626c', bv=0.008, gl=0.6, sh=0.4)               # the payroll box
    S(cv, rect(0.78, 0.53, 0.94, 0.57), '#6a727c', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(0.85, 0.58, 0.87, 0.61), '#d8b040', bv=0.002, gl=0.8, sh=0.1)


@building('atomic', 'interior')
def hz_truth_commission(cv):
    room(cv, '#3a2e24', '#241c16', fy=0.86, light=0.0)
    cv.add('#fff0c8', blur(poly([(0.44, -0.05), (0.56, -0.05), (0.84, 0.86), (0.16, 0.86)]), 0.04) * 0.30)   # a single spotlight
    S(cv, poly([(0.38, 0.62), (0.62, 0.62), (0.58, 0.92), (0.42, 0.92)]), '#6a4426', bv=0.01, gl=0.3, sh=0.45)   # lectern
    S(cv, rect(0.34, 0.90, 0.66, 0.95), '#5a3a20', bv=0.006, sh=0.4)
    S(cv, poly([(0.14, 0.62), (0.86, 0.62), (0.80, 0.46), (0.20, 0.46)]), '#8a5a2a', bv=0.01, gl=0.4, sh=0.45)   # thick bound report, open
    for d in (-1, 1):
        S(cv, poly([(0.50, 0.47), (0.5 + d * 0.32, 0.44), (0.5 + d * 0.34, 0.60), (0.50, 0.61)]), vgrad('#fffaf0', '#e8dcc0', 0.44, 0.61), bv=0.012, gl=0.2, sh=0.15)
        cv.over('#7a6a58', lines([((0.5 + d * 0.06, 0.48 + 0.022 * k), (0.5 + d * 0.28, 0.465 + 0.022 * k)) for k in range(6)], mw(0.006, 0.0025)) * 0.6)
    D(cv, rect(0.495, 0.47, 0.505, 0.61), '#c8a04a', ol=0)
    S(cv, rect(0.18, 0.60, 0.82, 0.635), '#f4ecd8', bv=0.004, sh=0.2)                       # page edges
    thin(cv, line(bez3((0.76, 0.62), (0.80, 0.36), (0.70, 0.30), (0.60, 0.34), n=14), mw(0.012, 0.005)), '#2a2a2e', sh=0.25)   # microphone bent over the pages
    S(cv, rot(rrect(0.53, 0.32, 0.61, 0.38, 0.025), 20, 0.57, 0.35), '#3a3a40', bv=0.008, gl=0.7, sh=0.3)
    cv.add('#d8b050', ring(0.50, 0.53, 0.40, 0.12, mw(0.006, 0.002)) * 0.0)


@building('atomic', 'interior')
def hz_monitoring_centre(cv):
    room(cv, '#6a7050', '#4a4a38', fy=0.66, light=0.15)
    S(cv, rect(0.06, 0.06, 0.94, 0.58), '#e8e0c0', bv=0.008, gl=0.2, sh=0.4)                 # the wall map
    mp = rect(0.08, 0.08, 0.92, 0.56)
    cv.over('#d8d0a8', mp)
    rng = cv.rng
    for _ in range(5):                                                                     # contours
        cx_, cy_ = 0.15 + 0.7 * rng.random(), 0.15 + 0.35 * rng.random()
        for r in (0.04, 0.08, 0.12):
            cv.over('#b8a878', ring(cx_, cy_, r, r * 0.7, mw(0.005, 0.002)) * mp * 0.6)
    cv.over('#5a8ac8', line(bez3((0.08, 0.40), (0.30, 0.30), (0.50, 0.50), (0.92, 0.36), n=20), mw(0.012, 0.005)) * mp)   # a river
    cv.over(BLUE, line([(0.30, 0.08), (0.36, 0.30), (0.52, 0.36), (0.58, 0.56)], mw(0.010, 0.004)) * mp * 0.9)   # the line
    for _ in range(14):                                                                    # pins and colour-coded markers
        x, y = 0.12 + 0.76 * rng.random(), 0.12 + 0.40 * rng.random()
        c = ('#d0281e', '#d0281e', '#2a6ae8', '#f2c41a', '#3aa84a')[int(rng.integers(5))]
        thin(cv, line([(x, y), (x + 0.008, y + 0.025)], mw(0.006, 0.002)), '#8a8a8a', sh=0.1)
        S(cv, ell(x, y, 0.014), c, bv=0.004, gl=0.8, sh=0.3)
    S(cv, rect(0.0, 0.70, 1.0, 0.76), '#6a4a2a', bv=0.008, gl=0.4, sh=0.45)                # desk
    S(cv, rect(0.04, 0.76, 0.96, 0.98), '#4a3420', bv=0.006, sh=0.3)
    S(cv, rect(0.10, 0.56, 0.48, 0.71), '#4a5038', bv=0.01, gl=0.4, sh=0.45)              # the radio set
    D(cv, rect(0.13, 0.59, 0.30, 0.68), '#2a2e24')
    cv.add('#f2c860', rect(0.14, 0.60, 0.29, 0.635) * 0.6)
    for x in (0.36, 0.43):
        S(cv, ell(x, 0.64, 0.025), '#1e1e22', bv=0.006, gl=0.6, sh=0.2)
    thin(cv, line([(0.44, 0.56), (0.48, 0.30)], mw(0.008, 0.003)), '#2a2a2e', sh=0)
    thin(cv, line([(0.80, 0.70), (0.80, 0.56), (0.70, 0.48)], mw(0.014, 0.006)), '#2a2a2e', sh=0.3)   # desk lamp
    S(cv, poly([(0.64, 0.46), (0.74, 0.44), (0.76, 0.52), (0.62, 0.54)]), '#3a5a3a', bv=0.006, gl=0.5, sh=0.3)
    cv.add('#ffe08a', blur(poly([(0.63, 0.53), (0.75, 0.51), (0.80, 0.72), (0.52, 0.72)]), 0.03) * 0.6)
    S(cv, ell(0.80, 0.70, 0.05, 0.015), '#2a2a2e', bv=0.004, sh=0.3)


@building('atomic', 'country', tod='day', ground='#5aa040', horizon=0.40)
def hz_demining_centre(cv):
    rng = cv.rng
    segs = []
    for r in range(14):                                                                    # a field of green rice shoots
        y = 0.44 + r * 0.04
        for x in np.arange(-0.02 + (r % 2) * 0.03, 1.02, 0.06 - r * 0.0015):
            segs += [((x, y), (x - 0.01, y - 0.03 - r * 0.002)), ((x, y), (x + 0.012, y - 0.03 - r * 0.002))]
    cv.over('#cfe8f4', band(0.42, 1.0) * 0.25)
    cv.over('#3a8a2a', lines(segs, mw(0.006, 0.0025)))
    cv.over('#7ac84a', lines(segs[::3], mw(0.005, 0.002)) * 0.8)
    for i, x in enumerate(np.linspace(0.06, 0.94, 7)):                                      # red-topped marker stakes
        marker_stake(cv, x, 0.88 - 0.02 * (i % 2), 0.22, w=0.026)
    thin(cv, line([(0.04, 0.73), (0.96, 0.73)], mw(0.006, 0.002)), '#e8e8e4', sh=0)
    S(cv, rect(0.70, 0.30, 0.72, 0.62), '#8a6a44', bv=0.003, sh=0.3)                       # a plain white sign on a post
    S(cv, rect(0.60, 0.22, 0.82, 0.36), '#f8f8f4', bv=0.006, gl=0.3, sh=0.4)
    D(cv, rect(0.62, 0.24, 0.80, 0.26), '#d0281e', ol=0)


@building('atomic', 'steppe', tod='day', ground='#d8b868', horizon=0.50)
def hz_mine_detection_kennel(cv):
    cv.over('#c8a04a', poly([(XL, 0.62), (XR, 0.62), (XR, 1.02), (XL, 1.02)]) * 0.4)
    S(cv, poly([(0.0, 0.66), (1.0, 0.66), (1.0, 0.90), (0.0, 0.90)]), vgrad('#d8bc7a', '#a8884a', 0.66, 0.9), bv=0.006, gl=0.1, sh=0.2)   # the cleared strip
    thin(cv, line([(0.02, 0.66), (0.98, 0.66)], mw(0.008, 0.003)), '#d0281e', sh=0)
    thin(cv, line([(0.02, 0.90), (0.98, 0.90)], mw(0.008, 0.003)), '#d0281e', sh=0)
    hp = pouched_rat(cv, 0.50, 0.84, 0.56, d=1)
    thin(cv, line(bez3(hp, (0.26, 0.56), (0.12, 0.50), (0.0, 0.52), n=14), mw(0.010, 0.004)), '#d0281e', sh=0.1)    # the handler's line


# ===================================================================================== World Wonders (2) + capstone
def _jerusalem_wide(cv):
    """Splash, 1948 evening: across the valley the walls and domes of the Old City glow in the low sun and fill the
    middle; the observers' house with its square tower stands on its ridge at the left; one small white jeep with two
    officers in light-blue armbands and a map on its bonnet in front. No flags or emblems."""
    rng = cv.rng
    S(cv, poly([(XL, 0.50), (0.1, 0.43), (0.5, 0.41), (0.9, 0.44), (XR, 0.47), (XR, 0.64), (XL, 0.64)]), vgrad('#c8a87a', '#8a7a58', 0.41, 0.64), bv=0.006, gl=0.1, sh=0.2)   # the far hill
    for _ in range(70):                                                                   # the houses inside the wall
        x = 0.04 + 0.98 * rng.random()
        top = 0.405 + 0.05 * rng.random()
        w = 0.03 + 0.04 * rng.random()
        c = ('#f0dcb4', '#e8d0a4', '#dcc49a', '#f4e4c4')[int(rng.integers(4))]
        S(cv, rect(x, top, x + w, 0.50), c, bv=0.003, gl=0.2, sh=0.25)
    for x, h in ((0.20, 0.11), (0.86, 0.09)):                                              # two plain towers
        S(cv, rect(x - 0.014, 0.49 - h, x + 0.014, 0.50), '#f0dcb4', bv=0.003, gl=0.3, sh=0.3)
        S(cv, rect(x - 0.018, 0.49 - h - 0.01, x + 0.018, 0.49 - h), '#d8c49a', bv=0.002, sh=0.2)
    S(cv, rect(0.48, 0.36, 0.64, 0.42), '#4a7ab8', bv=0.004, gl=0.5, sh=0.3)             # the great golden dome on its drum
    S(cv, ell(0.56, 0.36, 0.06, 0.055) * band(-9, 0.362), '#f2c040', bv=0.012, gl=0.95, sh=0.2)
    S(cv, rect(0.44, 0.42, 0.68, 0.45), '#e8dcc0', bv=0.003, sh=0.2)
    for x, r in ((0.32, 0.032), (0.74, 0.026), (0.12, 0.022), (0.94, 0.02)):              # grey domes
        S(cv, ell(x, 0.43, r, r * 0.9) * band(-9, 0.432), '#a8b0b4', bv=0.006, gl=0.8, sh=0.2)
        S(cv, rect(x - r, 0.43, x + r, 0.45), '#e8d8b8', bv=0.002, sh=0.2)
    S(cv, rect(0.0, 0.49, 1.06, 0.57), vgrad('#f4dca8', '#c8a470', 0.49, 0.57), bv=0.006, gl=0.3, sh=0.4)   # the wall
    cv.over('#c8a470', union(*[rect(x, 0.478, x + 0.014, 0.492) for x in np.arange(0.0, 1.06, 0.028)]))
    for x in np.arange(0.02, 1.06, 0.17):                                                 # its square towers
        S(cv, rect(x, 0.46, x + 0.05, 0.57), vgrad('#f8e0b0', '#c8a470', 0.46, 0.57), bv=0.004, gl=0.3, sh=0.4)
        cv.over('#c8a470', union(*[rect(xx, 0.45, xx + 0.012, 0.462) for xx in np.arange(x, x + 0.05, 0.02)]))
    D(cv, union(rect(0.43, 0.52, 0.47, 0.57), ell(0.45, 0.52, 0.02)), '#5a4a38', depth=-1)   # a gate
    cv.add('#ffb060', blur(rect(0.0, 0.34, 1.06, 0.57), 0.02) * 0.10)                    # evening glow on the stone
    S(cv, poly([(XL, 0.60), (0.3, 0.57), (0.7, 0.58), (XR, 0.60), (XR, 0.72), (XL, 0.72)]), vgrad('#6a7a48', '#4a5a34', 0.57, 0.72), bv=0.006, gl=0.1, sh=0.2)   # the valley
    for x in np.arange(XL + 0.03, XR, 0.07):
        S(cv, ell(x + 0.02 * rng.random(), 0.64 + 0.04 * rng.random(), 0.025, 0.015), '#5a6a3a', bv=0.004, gl=0.2, sh=0.3)   # olive trees
    S(cv, poly([(XL, 0.74), (0.3, 0.71), (0.8, 0.73), (XR, 0.76), (XR, 1.02), (XL, 1.02)]), vgrad('#b8a870', '#8a7a48', 0.71, 1.0), bv=0.008, gl=0.1, sh=0.3)   # our ridge
    x0, x1 = XMIN + 0.02, XMIN + 0.40                                                     # the observers' house on its ridge
    S(cv, rect(x0, 0.64, x1, 0.80), vgrad('#f4e8d0', '#c8b490', 0.64, 0.80), bv=0.008, gl=0.3, sh=0.45)
    for r_ in (0.66, 0.73):
        for x in np.arange(x0 + 0.02, x1 - 0.02, 0.04):
            D(cv, union(rect(x, r_ + 0.01, x + 0.018, r_ + 0.05), ell(x + 0.009, r_ + 0.01, 0.009)), '#4a4038', depth=-1)
    S(cv, rect(x1 - 0.14, 0.50, x1 - 0.06, 0.64), vgrad('#f4e8d0', '#c8b490', 0.50, 0.64), bv=0.006, gl=0.3, sh=0.45)
    D(cv, union(rect(x1 - 0.12, 0.53, x1 - 0.11, 0.57), rect(x1 - 0.09, 0.53, x1 - 0.08, 0.57)), '#4a4038', depth=-1)
    S(cv, rect(x1 - 0.145, 0.49, x1 - 0.055, 0.505), '#e8dcc0', bv=0.003, sh=0.3)
    jeep(cv, 0.66, 0.93, 0.13, d=-1)                                                      # the observers' jeep, small, in front
    S(cv, rect(0.68, 0.875, 0.73, 0.888), '#f2ead0', bv=0.002, sh=0.2)
    for x, c in ((0.54, '#8a7a5a'), (0.59, '#6a7a4a')):
        P = figure(cv, x, 0.95, 0.15, d=1, pose='stand', coat=c, legs='#4a4434', hat='cap', hatc='#4a4434')
        n_ = P['n']
        S(cv, rect(n_[0] - 0.008, n_[1] + 0.02, n_[0] + 0.008, n_[1] + 0.03), BLUE, bv=0.002, sh=0.1, ol=0.3)


@wonder('atomic', 'country', people='none', tod='dusk', ground='#a8a070', horizon=0.56)
def hz_jerusalem_truce_supervision(cv):
    """The truce observers' headquarters of 1948 in the former British High Commissioner's residence on the ridge
    south of Jerusalem: a long pale-stone house with a square tower; white jeeps at the gate. No flags. The splash
    turns to the view: the Old City across the valley."""
    if not ICON:
        return _jerusalem_wide(cv)
    S(cv, poly([(XL, 0.72), (0.2, 0.66), (0.7, 0.64), (XR, 0.70), (XR, 1.02), (XL, 1.02)]), vgrad('#b8a870', '#7a7040', 0.64, 1.0), bv=0.01, gl=0.1, sh=0.3)   # the ridge
    for x in (0.06, 0.92):
        K.tree(cv, x, 0.68, 0.16, kind='pine', leaf='#4a6a3a')
    b = house(cv, 0.44, 0.66, 0.76, 0.18, wall=JSTONE, roof='flat', windows='arched', winc='#4a4038', courses='stone', storeys=2, door=False)
    S(cv, rect(0.52, 0.22, 0.66, 0.50), vgrad('#f4e8d0', '#c8b490', 0.22, 0.50), bv=0.01, gl=0.3, sh=0.45)   # the square tower
    cv.over(darken(JSTONE, 0.25), lines([((0.52, y), (0.66, y)) for y in np.arange(0.26, 0.50, 0.04)], mw(0.004, 0.0015)) * 0.5)
    D(cv, union(rect(0.555, 0.27, 0.575, 0.34), rect(0.605, 0.27, 0.625, 0.34)), '#4a4038', depth=-1)
    S(cv, rect(0.51, 0.20, 0.67, 0.23), '#e8dcc0', bv=0.004, gl=0.3, sh=0.3)
    D(cv, union(rect(0.36, 0.56, 0.44, 0.66), ell(0.40, 0.56, 0.04)), '#3a3028', depth=-1)  # the gate
    cv.add('#ffcc80', band(-1, 2) * 0.06)
    jeep(cv, 0.24, 0.80, 0.22, d=1)
    jeep(cv, 0.62, 0.84, 0.24, d=-1)


def _namibia_splash(cv):
    """Splash: the line stretches on across the red earth; a white truck and peacekeepers in plain light blue berets."""
    truck(cv, XMAX - 0.16, 0.86, 0.28, d=-1)
    for x in (XMAX - 0.36, XMAX - 0.30):
        P = figure(cv, x, 0.90, 0.20, d=-1, pose='stand', coat=KHAKI, legs='#5a5040', hat='hair', hatc='#1e1a16')
        beret(cv, P['h'][0], P['h'][1] - 0.006, 0.05)
    acacia(cv, XMIN + 0.14, 0.80, 0.34)
    _queue(cv, XMIN + 0.02, 0.04, 0.84, 0.86, 9, 0.17)


def _queue(cv, x0, x1, y0, y1, n, s):
    coats = ('#e84a2a', '#f2c41a', '#2a7ae8', '#3aa84a', '#c83a8a', '#f08a3a', '#f4f4f0', '#8a3ac8')
    for i in range(n):
        t = i / max(1, n - 1)
        figure(cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, s * (0.85 + 0.15 * t), d=1, pose='stand', coat=coats[i % 8],
               robe=coats[(i + 3) % 8] if i % 3 == 0 else None, legs='#3a2e24', skin=SKINS[3 + (i % 2)],
               hat=('hair', 'bun', 'hair', 'long')[i % 4], hatc='#1a1410')


@wonder('atomic', 'steppe', people='none', tod='day', ground='#c87a48', horizon=0.62, splash=_namibia_splash)
def hz_namibia_transition_mission(cv):
    """The 1989 election in Namibia under the transition mission: a long patient line of voters on dry savanna at a
    simple canvas polling tent. No flags, no emblems."""
    acacia(cv, 0.80, 0.66, 0.30)
    S(cv, poly([(0.62, 0.84), (0.66, 0.56), (0.82, 0.48), (0.98, 0.56), (1.02, 0.84)]), vgrad('#f4ecd8', '#b8a888', 0.48, 0.84), bv=0.012, gl=0.3, sh=0.45)   # canvas polling tent
    D(cv, poly([(0.74, 0.84), (0.78, 0.64), (0.86, 0.64), (0.90, 0.84)]), '#3a3020', depth=-1)
    thin(cv, line([(0.82, 0.48), (0.82, 0.42)], mw(0.008, 0.003)), '#6a5a4a', sh=0)
    _queue(cv, 0.06, 0.66, 0.96, 0.84, 7, 0.36)


def _classroom(cv):
    """Splash, the 1990s: a classroom; officers, police and civilians in different plain uniforms round a sand table
    of hills, roads and checkpoints; the instructor points at a buffer line of small plain light-blue markers. No flags,
    badges, emblems or world map."""
    room(cv, '#e8e0cc', '#8a7a62', fy=0.56, light=0.2)
    wx0, wx1 = XMIN + 0.04, XMIN + 0.34                                                  # windows on the left
    D(cv, rect(wx0, 0.06, wx1, 0.46), vgrad('#a8d0f0', '#e8f0f4', 0.06, 0.46), gl=0.6, depth=-1)
    cv.over('#f4f2ec', lines([((wx0 + (wx1 - wx0) / 2, 0.06), (wx0 + (wx1 - wx0) / 2, 0.46)), ((wx0, 0.26), (wx1, 0.26))], mw(0.008, 0.004)))
    cv.add('#fff8e0', blur(poly([(wx0, 0.46), (wx1, 0.46), (wx1 + 0.40, 0.90), (wx0 + 0.20, 0.90)]), 0.04) * 0.12)
    S(cv, rect(0.74, 0.10, XMAX - 0.06, 0.38), '#6a4a2a', bv=0.006, gl=0.3, sh=0.4)     # a plain green board, wiped clean
    D(cv, rect(0.755, 0.115, XMAX - 0.075, 0.365), '#2e4a3a')
    cv.add('#ffffff', blur(ell(0.95, 0.24, 0.12, 0.05), 0.03) * 0.06)
    for x in (0.20, 0.60, 1.0):                                                          # ceiling lights
        S(cv, rect(x - 0.08, 0.0, x + 0.08, 0.025), '#f8f8f0', bv=0.003, gl=0.9, sh=0.2)
        cv.glow(rect(x - 0.08, 0.0, x + 0.08, 0.025), '#fffbe8', 0.03, 0.4)
    uniforms = (('#6a7a4a', 'cap'), ('#2a3a5a', 'cap'), ('#b8a478', 'hair'), ('#e8e4d8', 'bun'), ('#4a5a3a', 'hair'),
                ('#3a4a7a', 'cap'), ('#7a6a5a', 'hair'), ('#5a6a3a', 'bun'))
    for i, x in enumerate((0.10, 0.27, 0.44, 0.61, 0.78, 0.94)):                          # the class across the table
        c, h = uniforms[i]
        figure(cv, x, 0.70, 0.34, d=1 if i % 2 else -1, pose='stand', coat=c, legs='#2a2a30', hat=h,
               hatc='#2a3040' if h == 'cap' else '#2a1e14', skin=SKINS[(i * 2) % len(SKINS)])
    T = poly([(0.02, 0.60), (0.98, 0.60), (1.12, 0.82), (-0.12, 0.82)])                   # the sand table
    S(cv, T, '#d0b074', bv=0.008, gl=0.2, sh=0.45)
    for cx_, cy_, rx, ry in ((0.22, 0.68, 0.16, 0.05), (0.52, 0.65, 0.20, 0.045), (0.84, 0.72, 0.15, 0.05), (0.35, 0.77, 0.12, 0.03)):
        S(cv, ell(cx_, cy_, rx, ry) * T, vgrad('#b08a54', '#8a6a3e', cy_ - ry, cy_ + ry), bv=0.01, gl=0.25, sh=0.25)
        S(cv, ell(cx_ - rx * 0.1, cy_ - ry * 0.2, rx * 0.5, ry * 0.45) * T, '#c09a64', bv=0.006, gl=0.2, sh=0)
    cv.over('#5a8ac8', line(bez3((0.02, 0.74), (0.30, 0.70), (0.60, 0.80), (1.06, 0.76), n=20), mw(0.010, 0.005)) * T)   # a stream
    cv.over('#7a7a74', line(bez3((-0.06, 0.80), (0.30, 0.62), (0.70, 0.78), (1.0, 0.62), n=20), mw(0.008, 0.004)) * T)   # a road
    for x, y in ((0.25, 0.685), (0.74, 0.72)):                                            # two checkpoints
        S(cv, rect(x - 0.012, y - 0.02, x + 0.012, y), '#f4f4f0', bv=0.002, gl=0.4, sh=0.3)
    for t in np.linspace(0.0, 1.0, 9):                                                    # the buffer line of plain light-blue markers
        x, y = 0.40 + 0.26 * t, 0.80 - 0.18 * t
        S(cv, rect(x - 0.005, y - 0.022, x + 0.005, y), BLUE, bv=0.002, gl=0.6, sh=0.3, ol=0.4)
    S(cv, rect(-0.12, 0.82, 1.12, 0.87), '#7a5030', bv=0.006, gl=0.3, sh=0.45)
    for x in (-0.08, 0.30, 0.70, 1.08):
        S(cv, rect(x - 0.012, 0.87, x + 0.012, 1.0), '#5a3a20', bv=0.003, sh=0.3)
    for i, x in enumerate((XMIN + 0.07, XMIN + 0.19)):                                    # two more on our side
        c, h = uniforms[6 + i]
        figure(cv, x, 0.99, 0.46, d=1, pose='stand', coat=c, legs='#2a2a30', hat=h, hatc='#2a1e14')
    figure(cv, XMAX - 0.10, 0.99, 0.48, d=-1, pose='point', coat='#8a7a5a', legs='#4a4434', hat='hair', hatc='#5a4a3a')   # the instructor
    thin(cv, line([(XMAX - 0.20, 0.60), (0.62, 0.70)], mw(0.008, 0.004)), '#6a4a2a', sh=0.2)   # the pointer on the blue line


@wonder('atomic', 'country', national=True, people='none', tod='day', ground='#6aa848', horizon=0.56)
def hz_capstone_blue_helmet(cv):
    """The capstone: a peacekeeping training centre of the 1990s - a low brick-and-glass campus behind a round lawn, a
    sand-table model of hills and roads on trestles before its door. No flags. The splash goes inside: the classroom."""
    if not ICON:
        return _classroom(cv)
    x0, x1 = 0.02, 0.98
    S(cv, rect(x0, 0.30, x1, 0.56), vgrad('#c06a40', '#8a4428', 0.30, 0.56), bv=0.008, gl=0.2, sh=0.4)   # low brick wings
    cv.over('#7a3a22', lines([((x0, y), (x1, y)) for y in np.arange(0.32, 0.56, 0.02)], mw(0.004, 0.0015)) * rect(x0, 0.30, x1, 0.56) * 0.35)
    D(cv, rect(x0, 0.37, x1, 0.47), vgrad('#cfe8f8', '#5a8ab0', 0.37, 0.47), gl=0.9)         # one long band of glass
    cv.over('#e8eef2', lines([((x, 0.37), (x, 0.47)) for x in np.arange(x0 + 0.04, x1, 0.07)], mw(0.006, 0.0025)) * 0.9)
    S(cv, rect(x0 - 0.01, 0.27, x1 + 0.01, 0.30), '#e8eef2', bv=0.004, gl=0.4, sh=0.35)      # flat roof edge
    S(cv, rect(0.36, 0.20, 0.64, 0.56), vgrad('#d8f0fc', '#4a7aa8', 0.20, 0.56), bv=0.01, gl=0.9, sh=0.45)   # glazed entrance hall
    cv.over('#f4f8fa', lines([((x, 0.20), (x, 0.56)) for x in np.arange(0.40, 0.64, 0.045)] + [((0.36, 0.38), (0.64, 0.38))], mw(0.007, 0.003)) * 0.9)
    S(cv, rect(0.34, 0.17, 0.66, 0.21), '#f4f8fa', bv=0.004, gl=0.5, sh=0.35)
    D(cv, rect(0.45, 0.44, 0.55, 0.56), '#2a3a4a', gl=0.6)
    S(cv, ell(0.50, 0.70, 0.46, 0.09), '#7ac050', bv=0.01, gl=0.2, sh=0.2)                 # the round lawn
    S(cv, ell(0.50, 0.70, 0.34, 0.06), '#8ad060', bv=0.006, gl=0.2, sh=0)
    sand_table(cv, 0.14, 0.86, 0.80)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_np', procs=4)
