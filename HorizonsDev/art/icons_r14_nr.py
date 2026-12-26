"""Round 14 "Cavalcade" - thread NR "the Reef": 4 technology icons, 10 building icons, 2 World Wonders and the capstone
(icon + splash from one scene each), of content/r14/staging/NR/_work/art_NR.tsv. Painter r14-art-t1, 2026-12-05.

    python icons_r14_nr.py [ids] --procs 4                                                         -> out/r14_nr/icon
    $env:PAINT_MODE='splash'; python icons_r14_nr.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nr/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, tex, specks, blobm, smoke                       # noqa: F401
from icons_r11_la import diver_suit, small_fish, corals, buoy                    # noqa: F401
from icons_r11_lf import dewar                                                   # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
CORAL = '#f07a8a'


# ===================================================================================== helpers
def staghorn(cv, x, base, h, col=CORAL, depth=3, ang=90.0, w=None, spread=28):
    """A branching (staghorn) coral: a forked tree of rounded branches, paler tips."""
    segs, tips = [], []

    def br(x0, y0, L, a, d):
        x1, y1 = x0 + L * math.cos(math.radians(a)), y0 - L * math.sin(math.radians(a))
        segs.append(((x0, y0), (x1, y1)))
        if d > 0:
            br(x1, y1, L * 0.72, a + spread, d - 1)
            br(x1, y1, L * 0.72, a - spread * 0.9, d - 1)
        else:
            tips.append((x1, y1))
    br(x, base, h * 0.38, ang, depth)
    w = w or mw(0.024, 0.009) * h / 0.3
    S(cv, lines(segs, w), vgrad(darken(col, 0.15), lighten(col, 0.1), base - h, base), bv=w * 0.4, gl=0.4, sh=0.25, ol=0.5)
    cv.over(lighten(col, 0.45), ells([(tx, ty, w * 0.45, w * 0.45) for tx, ty in tips]))


def oyster(cv, cx, cy, rx, ry, ang=0.0, col='#9a9a8a', ridges=True):
    """A rough oyster shell: an irregular cupped valve with growth ridges."""
    m = rot(blobm(cx, cy, rx, ry, cv.rng, k=0.16, n=11), ang, cx, cy)
    S(cv, m, vgrad(lighten(col, 0.22), darken(col, 0.3), cy - ry, cy + ry), bv=min(rx, ry) * 0.35, gl=0.35, sh=0.35, ol=0.6)
    if ridges:
        rs = union(*[rot(ring(cx - rx * 0.15 * k, cy, rx * f, ry * f, mw(0.006, 0.002)), ang, cx, cy) for k, f in ((1, 0.75), (2, 0.5), (3, 0.28))])
        cv.over(darken(col, 0.35), rs * m * 0.55)


def blades(cv, x0, x1, base, h, n, cols=('#3a9a4a', '#2a7a3a', '#5ab85a'), sway=0.10, w=None):
    """A meadow of long seagrass blades, each a tapering curve leaning with the current."""
    rng = cv.rng
    w = w or mw(0.020, 0.008)
    groups = {c: [] for c in cols}
    for i in range(n):
        x = x0 + (x1 - x0) * rng.random()
        hh = h * (0.6 + 0.5 * rng.random())
        s_ = sway * (0.3 + rng.random())
        pts = bez((x, base), (x + s_ * 0.2, base - hh * 0.6), (x + s_, base - hh), 10)
        groups[cols[i % len(cols)]].append(taper(pts, w, w * 0.35))
    for c, ms in groups.items():
        S(cv, union(*ms), vgrad(darken(c, 0.25), lighten(c, 0.2), base - h, base), bv=w * 0.3, gl=0.4, sh=0.2, ol=0.45)


def scallop(cv, cx, cy, s, col='#d89a60'):
    """A bay scallop: a ribbed fan on its two small ears, the row of bright blue eyes along its gape."""
    fan = pie(cx, cy + s * 0.32, s * 0.55, 200, 340)
    S(cv, union(fan, rect(cx - s * 0.20, cy + s * 0.22, cx + s * 0.20, cy + s * 0.36)), rgrad(cx - s * 0.1, cy - s * 0.1, s * 0.7, lighten(col, 0.3), darken(col, 0.3)),
      bv=s * 0.08, gl=0.5, sh=0.35, ol=0.6)
    cv.over(darken(col, 0.4), lines([((cx, cy + s * 0.32), (cx + s * 0.55 * math.cos(math.radians(a)), cy + s * 0.32 + s * 0.55 * math.sin(math.radians(a))))
                                     for a in np.linspace(205, 335, 9)], mw(0.006, 0.002)) * fan * 0.6)
    cv.over('#3aa8ff', ells([(cx + s * 0.48 * math.cos(math.radians(a)), cy + s * 0.32 + s * 0.48 * math.sin(math.radians(a)), s * 0.03, s * 0.03)
                            for a in np.linspace(210, 330, 7)]))


def water_body(cv, y0, top='#5ac8d8', bottom='#0e4a6a', rays=True):
    """Under the surface: a vertical gradient from y0 down, light shafts, a bright surface line."""
    cv.over(vgrad(top, bottom, y0, 1.0), band(y0, 1.02))
    if rays:
        for x in np.arange(XMIN + 0.05, XMAX, 0.21):
            cv.add('#d8ffff', blur(poly([(x, y0), (x + 0.04, y0), (x + 0.16, 1.0), (x + 0.08, 1.0)]), 0.03) * 0.10)
    cv.over('#e8ffff', band(y0 - 0.004, y0 + 0.006) * 0.7)


def silo(cv, x, base, w, h, col='#e8e6e0'):
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(col, 0.1), darken(col, 0.3), x - w / 2, x + w / 2), bv=0.012, gl=0.4, sh=0.4)
    S(cv, ell(x, base - h, w / 2, w * 0.22) * band(-9, base - h + 0.001), lighten(col, 0.05), bv=0.01, gl=0.5, sh=0.2)
    cv.over(darken(col, 0.2), lines([((x - w / 2, y), (x + w / 2, y)) for y in np.arange(base - h + 0.05, base, 0.06)], mw(0.004, 0.0015)) * 0.6)


def research_ship(cv, cx, wl, L, d=1, hull='#f2f2ee', boot='#1e2a4a'):
    """A white oceanographic research ship side-on: bridge forward, an open working deck aft with a yellow A-frame."""
    bow, st = cx + d * L * 0.5, cx - d * L * 0.5
    hp = [(st, wl - L * 0.07), (cx + d * L * 0.36, wl - L * 0.07), (bow, wl - L * 0.13), (cx + d * L * 0.42, wl + L * 0.03), (st + d * L * 0.02, wl + L * 0.03)]
    S(cv, poly(hp), vgrad('#ffffff', '#c8ccd0', wl - L * 0.13, wl + L * 0.03), bv=0.008, gl=0.4, sh=0.3)
    D(cv, poly(hp) * band(wl - L * 0.005, 9), boot)
    xa, xb = sorted((cx + d * L * 0.02, cx + d * L * 0.30))
    S(cv, rect(xa, wl - L * 0.19, xb, wl - L * 0.07), hull, bv=0.006, gl=0.4, sh=0.3)
    xa2, xb2 = sorted((cx + d * L * 0.10, cx + d * L * 0.27))
    S(cv, rect(xa2, wl - L * 0.27, xb2, wl - L * 0.19), hull, bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(xa2 + 0.005, wl - L * 0.25, xb2 - 0.005, wl - L * 0.22), '#1e2a3a', gl=0.7)
    D(cv, rect(xa + 0.005, wl - L * 0.16, xb - 0.005, wl - L * 0.14), '#1e2a3a')
    mx = cx + d * L * 0.18
    thin(cv, line([(mx, wl - L * 0.27), (mx, wl - L * 0.40)], mw(0.008, 0.003)), '#8a8e96', sh=0.1)
    S(cv, ell(mx, wl - L * 0.33, L * 0.03, L * 0.03), '#f2f2f0', bv=0.004, gl=0.6, sh=0.1)
    ax = st + d * L * 0.06
    thin(cv, lines([((ax, wl - L * 0.07), (ax - d * L * 0.03, wl - L * 0.24)), ((ax + d * L * 0.06, wl - L * 0.07), (ax - d * L * 0.03, wl - L * 0.24))], mw(0.014, 0.005)), '#f0c020', sh=0.2)
    return wl - L * 0.07


def glider(cv, cx, cy, L, col='#f2c230'):
    """An underwater glider: a torpedo body, long thin wings, a tail antenna."""
    S(cv, rot(rect(cx - L * 0.12, cy - L * 0.01, cx + L * 0.12, cy + L * 0.01), 8, cx, cy), '#e8e8e4', bv=0.003, gl=0.5, sh=0.2)
    S(cv, union(ell(cx + L * 0.30, cy, L * 0.20, L * 0.06), rect(cx - L * 0.35, cy - L * 0.06, cx + L * 0.30, cy + L * 0.06), ell(cx - L * 0.35, cy, L * 0.10, L * 0.055)),
      vgrad(lighten(col, 0.25), darken(col, 0.25), cy - L * 0.06, cy + L * 0.06), bv=L * 0.03, gl=0.6, sh=0.3)
    thin(cv, line([(cx - L * 0.44, cy), (cx - L * 0.56, cy - L * 0.10)], mw(0.006, 0.002)), '#2a2a2e', sh=0)


def tank_(cv, x0, y0, x1, y1, water='#1a6aa8', light='#9a7aff'):
    S(cv, rect(x0, y0, x1, y1), '#2a3038', bv=0.006, gl=0.4, sh=0.4)
    D(cv, rect(x0 + 0.012, y0 + 0.02, x1 - 0.012, y1 - 0.02), vgrad(lighten(water, 0.25), darken(water, 0.2), y0, y1), gl=0.6)
    cv.glow(rect(x0 + 0.01, y0 - 0.012, x1 - 0.01, y0 + 0.004), light, 0.02, 0.8)


def reef_seal(cv, cx, cy, r):
    """The institute's sign: a wave circled by a coral branch, an oyster shell and a seagrass blade."""
    S(cv, ell(cx, cy, r, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.5, '#1e3a6a', '#0e1a3a'), bv=r * 0.1, gl=0.5, sh=0.4, ol=0.6)
    D(cv, ring(cx, cy, r * 0.90, r * 0.90, r * 0.05), '#e8d8a8')
    wv = [(cx - r * 0.42 + i * r * 0.84 / 30, cy + r * 0.10 - r * 0.16 * math.sin(i / 30 * 2 * math.pi)) for i in range(31)]
    S(cv, union(line(wv, r * 0.12), poly(wv + [(cx + r * 0.42, cy + r * 0.32), (cx - r * 0.42, cy + r * 0.32)]) * ell(cx, cy, r * 0.6, r * 0.6)), '#3ac0d0', bv=r * 0.04, gl=0.5, sh=0.2)
    staghorn(cv, cx - r * 0.52, cy + r * 0.40, r * 0.80, CORAL, depth=2, ang=70, w=r * 0.09)
    S(cv, taper(bez((cx + r * 0.50, cy + r * 0.48), (cx + r * 0.62, cy), (cx + r * 0.30, cy - r * 0.62), 10), r * 0.12, r * 0.03), '#5ab85a', bv=r * 0.03, gl=0.4, sh=0.2)
    oyster(cv, cx, cy - r * 0.50, r * 0.20, r * 0.14, 10, '#c8c4b4', ridges=False)


# ===================================================================================== technologies
@tech('information', field='underwater')
def hz_tech_reef_restoration(cv):
    """A diver's gloved hand presses a coral fragment onto bare reef rock; small fish come close."""
    rng = cv.rng
    S(cv, union(blobm(0.30, 0.84, 0.30, 0.12, rng), blobm(0.72, 0.86, 0.28, 0.10, rng)), vgrad('#8a8270', '#4a4438', 0.72, 0.96), bv=0.03, gl=0.2, sh=0.4)
    specks(cv, rect(0.04, 0.76, 0.96, 0.95), 30, 0.008, '#6a6458', 0.7)
    staghorn(cv, 0.46, 0.76, 0.26, CORAL, depth=2, ang=95)
    S(cv, ell(0.46, 0.765, 0.05, 0.018), '#e8e4d8', bv=0.006, gl=0.3, sh=0.2)
    S(cv, taper([(0.98, 0.16), (0.66, 0.46)], 0.15, 0.12), vgrad('#2a2e36', '#14161a', 0.16, 0.5), bv=0.03, gl=0.4, sh=0.4)
    D(cv, rot(rect(0.86, 0.22, 0.98, 0.26), 42, 0.92, 0.24), '#e8c040')
    S(cv, union(ell(0.60, 0.52, 0.11, 0.08), rot(rrect(0.44, 0.52, 0.62, 0.58, 0.03), -38, 0.52, 0.56), rot(rrect(0.50, 0.56, 0.66, 0.62, 0.03), -55, 0.58, 0.60)),
      '#24282e', bv=0.025, gl=0.5, sh=0.45)
    small_fish(cv, rng, 0.12, 0.40, 0.18, 0.40, 3, '#f4d040', 1)
    small_fish(cv, rng, 0.70, 0.92, 0.56, 0.68, 2, '#5ad0f0', -1)


@tech('transhuman', field='sea', tod='day', horizon=0.40, clouds=0.0, water='#1a3a6a')
def hz_tech_ocean_alkalinity_enhancement(cv):
    """A ship spreads a pale plume of ground mineral over dark water under a hazy sky."""
    cv.over(vgrad('#c8ccc8', '#e8e8e0', 0.0, 0.40), band(-1, 0.405))
    cv.over(vgrad('#1e3a6a', '#0e1e3a', 0.40, 1.0), band(0.40, 1.02))
    plume = union(ell(0.36, 0.72, 0.36, 0.10), ell(0.12, 0.60, 0.22, 0.06), ell(0.50, 0.80, 0.24, 0.07))
    cv.over('#3ab89a', blur(plume, 0.04) * 0.55)
    cv.over('#eef2ec', blur(ell(0.40, 0.72, 0.26, 0.06), 0.03) * 0.75)
    cv.over('#f6f6f2', blur(union(ell(0.20, 0.62, 0.14, 0.035), ell(0.56, 0.78, 0.12, 0.03)), 0.02) * 0.6)
    research_ship(cv, 0.64, 0.66, 0.56, d=1, hull='#e8e8e4', boot='#a8281e')
    S(cv, line([(0.42, 0.56), (0.30, 0.52)], mw(0.016, 0.006)), '#8a8e96', bv=0.003, gl=0.4, sh=0.2)
    cv.over('#f8f8f4', blur(poly([(0.28, 0.52), (0.32, 0.52), (0.36, 0.70), (0.22, 0.70)]), 0.015) * 0.8)


@tech('transhuman', field='field')
def hz_tech_assisted_evolution(cv):
    """A glass tank: coral larvae glowing as they drift above a branching coral; a thermometer on its side."""
    x0, y0, x1, y1 = 0.14, 0.18, 0.76, 0.86
    S(cv, rect(x0, y0, x1, y1), '#1e2a30', bv=0.01, gl=0.5, sh=0.45)
    D(cv, rect(x0 + 0.02, y0 + 0.04, x1 - 0.02, y1 - 0.02), vgrad('#3ab8b8', '#0e4a58', y0, y1), gl=0.6)
    cv.over('#c8b080', rect(x0 + 0.02, y1 - 0.08, x1 - 0.02, y1 - 0.02))
    staghorn(cv, 0.45, 0.80, 0.42, '#f08a3a', depth=3, ang=90)
    rng = cv.rng
    for _ in range(14):
        x, y = x0 + 0.06 + (x1 - x0 - 0.12) * rng.random(), y0 + 0.08 + 0.30 * rng.random()
        glowdot(cv, x, y, 0.010, '#ffc860', 0.9)
    cv.add('#ffffff', poly([(x0 + 0.03, y0 + 0.05), (x0 + 0.10, y0 + 0.05), (x0 + 0.04, y1 - 0.1)]) * 0.18)
    S(cv, rrect(0.82, 0.18, 0.88, 0.74, 0.03), '#e8f0f4', bv=0.01, gl=0.8, sh=0.35)
    D(cv, rect(0.84, 0.40, 0.86, 0.72), '#e8a020')
    S(cv, ell(0.85, 0.78, 0.045, 0.045), '#e8a020', bv=0.01, gl=0.7, sh=0.3)
    cv.over('#5a6a7a', lines([((0.82, y), (0.84, y)) for y in np.arange(0.24, 0.72, 0.06)], mw(0.006, 0.002)))


@tech('stellar', field='moon', horizon=0.40)
def hz_tech_lunar_biorepository(cv):
    """A silver canister of frozen vials half buried in lunar soil inside a polar crater's permanent shadow; the lit
    curve of the Moon beyond."""
    cv.fill(vgrad('#020208', '#06060e', 0.0, 0.42))
    K.stars(cv, 25, region=lambda x, y: y < 0.36)
    S(cv, union(ell(0.62, 1.30, 1.10, 0.92)), vgrad('#e4e2dc', '#8a8a86', 0.38, 0.62), bv=0.01, gl=0.3, sh=0.0, ol=0.3)
    S(cv, poly([(-0.1, 0.50), (0.30, 0.46), (0.62, 0.54), (1.1, 0.50), (1.1, 1.02), (-0.1, 1.02)]), vgrad('#2a2a2e', '#121214', 0.46, 1.0), bv=0.02, gl=0.1, sh=0.4)
    specks(cv, rect(0.0, 0.56, 1.0, 1.0), 40, 0.006, '#3a3a40', 0.8)
    cx, base, w, h = 0.48, 0.80, 0.30, 0.40
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), hgrad('#e8ecf0', '#6a7078', cx - w / 2, cx + w / 2), bv=0.02, gl=0.8, sh=0.4)
    S(cv, ell(cx, base - h, w / 2, 0.035), '#c8ccd2', bv=0.008, gl=0.7, sh=0.2)
    D(cv, rect(cx - w * 0.30, base - h * 0.80, cx + w * 0.30, base - h * 0.30), '#0e1a2a', depth=-1)
    for k in range(5):
        x = cx - w * 0.24 + k * w * 0.12
        S(cv, rrect(x - 0.012, base - h * 0.76, x + 0.012, base - h * 0.34, 0.01), vgrad('#c8f0ff', '#5aa8d8', base - h * 0.76, base - h * 0.34), bv=0.004, gl=0.8, sh=0.1)
    S(cv, poly([(cx - w * 0.7, base + 0.01), (cx - w * 0.3, base - 0.06), (cx + w * 0.4, base - 0.05), (cx + w * 0.75, base + 0.02), (cx + w * 0.75, base + 0.08), (cx - w * 0.7, base + 0.08)]),
      vgrad('#3a3a3e', '#1a1a1e', base - 0.06, base + 0.08), bv=0.02, gl=0.15, sh=0.3)
    cv.add('#7ac8ff', ring(cx, base - h * 0.5, w * 0.62, h * 0.62, mw(0.01, 0.004)) * 0.0)
    cv.over('#d8f0ff', lines([((cx - w / 2 + 0.01, y), (cx - w / 2 + 0.03, y + 0.01)) for y in np.arange(base - h + 0.03, base - 0.05, 0.04)], mw(0.006, 0.002)) * 0.7)


# ===================================================================================== Information buildings
@building('information', 'underwater')
def hz_coral_nursery(cv):
    """A coral tree: a white frame of arms hung with coral fragments on lines, a diver tending it."""
    rng = cv.rng
    thin(cv, line([(0.56, 0.92), (0.56, 0.14)], mw(0.024, 0.009)), '#f4f4f0', sh=0.3)
    for k, (y, half) in enumerate(((0.24, 0.12), (0.40, 0.20), (0.56, 0.27), (0.72, 0.33))):
        thin(cv, line([(0.56 - half, y), (0.56 + half, y)], mw(0.018, 0.007)), '#f4f4f0', sh=0.3)
        for x in np.linspace(0.56 - half + 0.03, 0.56 + half - 0.03, 2 + k):
            if abs(x - 0.56) < 0.03:
                continue
            cv.over('#c8d8e0', line([(x, y), (x, y + 0.05)], mw(0.005, 0.002)) * 0.8)
            staghorn(cv, x, y + 0.11, 0.08, (CORAL, '#f0a050', '#d86aa8')[(k + int(x * 10)) % 3], depth=1, ang=90 + 20 * (rng.random() - 0.5), w=mw(0.016, 0.006))
    S(cv, rect(0.44, 0.88, 0.68, 0.94), '#8a8a84', bv=0.006, gl=0.2, sh=0.3)
    diver_suit(cv, 0.18, 0.94, 0.48, d=1, pose='hold')
    small_fish(cv, rng, 0.70, 0.90, 0.14, 0.30, 2, '#f4d040', -1)


@building('information', 'sea', tod='day', horizon=0.36, water='#3a7a68')
def hz_oyster_spat_hatchery(cv):
    """A cupped hand holding an old oyster shell set with tiny new oysters."""
    skin = SKINS[2]
    # an open palm seen from above, wrist at the bottom right, four fingers fanning to the upper left, thumb at the side
    fingers = union(*[rot(rrect(0.10, 0.50 + k * 0.075, 0.42, 0.555 + k * 0.075, 0.027), 18 - k * 9, 0.42, 0.53 + k * 0.075) for k in range(4)])
    palm = union(ell(0.52, 0.66, 0.22, 0.17), poly([(0.56, 0.74), (0.74, 0.70), (1.02, 0.92), (1.02, 1.02), (0.70, 1.02)]))
    thumb = rot(rrect(0.56, 0.42, 0.66, 0.62, 0.045), -28, 0.62, 0.60)
    S(cv, union(fingers, palm, thumb), vgrad(lighten(skin, 0.12), darken(skin, 0.2), 0.40, 1.0), bv=0.025, gl=0.3, sh=0.45)
    cv.over(darken(skin, 0.3), lines([((0.40, 0.535 + k * 0.075), (0.36, 0.54 + k * 0.075)) for k in range(4)], mw(0.006, 0.002)) * 0.5)
    oyster(cv, 0.50, 0.60, 0.25, 0.16, -14, '#a8a89a')
    rng = cv.rng
    sp = [(0.30 + 0.40 * rng.random(), 0.48 + 0.24 * rng.random()) for _ in range(22)]
    sp = [(x, y) for x, y in sp if ((x - 0.5) / 0.23) ** 2 + ((y - 0.6) / 0.14) ** 2 < 0.8]
    S(cv, ells([(x, y, 0.018, 0.013) for x, y in sp]), '#f2ecd8', bv=0.006, gl=0.5, sh=0.25, ol=0.5)

@building('information', 'underwater')
def hz_seagrass_seed_station(cv):
    """A glass jar of seagrass seeds held over a meadow of long blades swaying underwater."""
    cv.over(vgrad('#d8c898', '#a89868', 0.86, 1.0), band(0.86, 1.02))
    blades(cv, 0.0, 1.0, 0.92, 0.44, 30, sway=0.12)
    cx, y0, y1, w = 0.50, 0.20, 0.56, 0.30
    S(cv, rrect(cx - w / 2, y0, cx + w / 2, y1, 0.04), vgrad('#d8f4f0', '#8ac8c0', y0, y1), bv=0.03, gl=0.9, sh=0.4, ol=0.5)
    rng = cv.rng
    seeds = [(cx - w * 0.4 + w * 0.8 * rng.random(), y0 + 0.14 + (y1 - y0 - 0.17) * rng.random()) for _ in range(40)]
    cv.over('#3a2a1e', ells([(x, y, 0.010, 0.016) for x, y in seeds]) * rrect(cx - w * 0.44, y0 + 0.12, cx + w * 0.44, y1 - 0.02, 0.03))
    cv.add('#ffffff', rect(cx - w * 0.38, y0 + 0.04, cx - w * 0.30, y1 - 0.05) * 0.35)
    S(cv, rrect(cx - w * 0.44, y0 - 0.05, cx + w * 0.44, y0 + 0.02, 0.015), '#d8a040', bv=0.012, gl=0.7, sh=0.3)
    S(cv, union(ell(0.66, 0.12, 0.10, 0.06), rect(0.68, -0.02, 0.86, 0.12)), '#24282e', bv=0.02, gl=0.4, sh=0.35)


@building('information', 'coast', tod='dawn', horizon=0.52, water='#8a7a5a', clouds=0.1)
def hz_mangrove_planting_camp(cv):
    """Young mangroves on arched prop roots in shallow water, the sun rising behind."""
    cv.add('#ffd070', blur(ell(0.66, 0.50, 0.16, 0.16), 0.05) * 0.7)
    S(cv, ell(0.66, 0.50, 0.09, 0.09) * band(-9, 0.52), '#ffe8a0', bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cv.over(vgrad('#c89a5a', '#5a4a30', 0.52, 1.0), band(0.52, 1.02))
    cv.add('#ffd890', blur(rect(0.60, 0.53, 0.72, 0.80), 0.02) * 0.4)
    cv.over('#4a3a24', band(0.86, 1.02) * 0.7)
    for (x, base, h) in ((0.24, 0.86, 0.40), (0.52, 0.82, 0.30), (0.80, 0.88, 0.44)):
        roots = [bez((x + k * 0.005, base - h * 0.35), (x + k * 0.05, base - h * 0.45), (x + k * 0.07, base), 10) for k in (-2, -1, 1, 2)]
        thin(cv, lines(roots, mw(0.012, 0.005)), '#6a4a2a', sh=0.2)
        thin(cv, line([(x, base - h * 0.35), (x, base - h * 0.85)], mw(0.016, 0.006)), '#5a3e24', sh=0.2)
        for (dx, dy, r) in ((0, -0.95, 0.12), (-0.09, -0.82, 0.09), (0.09, -0.80, 0.09)):
            S(cv, ell(x + dx * h, base + dy * h, r * h * 1.3, r * h), vgrad('#6ab040', '#2a6a2a', base + dy * h - r * h, base + dy * h + r * h), bv=0.012, gl=0.35, sh=0.3)
        cv.over('#e8c890', ring(x, base, 0.06, 0.012, mw(0.006, 0.002)) * 0.5)


@building('information', 'harbour', tod='day', horizon=0.42, water='#2a78b0')
def hz_artificial_reef_yard(cv):
    """A quay crane lowers a perforated concrete reef dome into the water."""
    x = 0.18
    S(cv, rect(x - 0.06, 0.30, x + 0.06, 0.88), '#f0c020', bv=0.01, gl=0.4, sh=0.4)
    cv.over('#a88010', lines([((x - 0.06, y), (x + 0.06, y + 0.06)) for y in np.arange(0.32, 0.84, 0.08)], mw(0.008, 0.003)) * rect(x - 0.06, 0.30, x + 0.06, 0.88))
    S(cv, rect(x - 0.08, 0.22, x + 0.09, 0.32), '#e8b018', bv=0.01, gl=0.4, sh=0.35)
    D(cv, rect(x + 0.0, 0.24, x + 0.07, 0.29), '#2a3a4a', gl=0.8)
    S(cv, taper([(x + 0.04, 0.28), (0.82, 0.10)], 0.05, 0.025), '#f0c020', bv=0.008, gl=0.4, sh=0.35)
    thin(cv, line([(0.80, 0.11), (0.68, 0.40)], mw(0.008, 0.003)), '#2a2a2e', sh=0)
    thin(cv, lines([((0.68, 0.40), (0.58, 0.48)), ((0.68, 0.40), (0.78, 0.48)), ((0.68, 0.40), (0.68, 0.46))], mw(0.006, 0.002)), '#2a2a2e', sh=0)
    cx, cy, r = 0.68, 0.62, 0.16
    dome = ell(cx, cy, r, r * 0.95) * band(-9, cy + r * 0.25)
    S(cv, dome, rgrad(cx - r * 0.4, cy - r * 0.5, r * 1.8, '#d8d4cc', '#6a6862'), bv=0.03, gl=0.3, sh=0.45)
    D(cv, ells([(cx + r * a, cy + r * b, r * 0.15, r * 0.14) for a, b in ((-0.5, -0.1), (0.0, -0.45), (0.5, -0.1), (-0.15, 0.15), (0.35, 0.18), (0.0, -0.05))]) * dome, '#2a2c30', depth=-1)
    cv.over('#e8f4ff', ring(cx, cy + r * 0.3, r * 1.3, r * 0.18, mw(0.008, 0.003)) * band(cy + r * 0.3, 9) * 0.0)
    cv.over('#d8f0ff', ring(0.68, 0.86, 0.22, 0.03, mw(0.008, 0.003)) * 0.6)
    S(cv, rect(XL, 0.86, 0.32, 1.02), '#a8a090', bv=0.01, gl=0.2, sh=0.35)


# ===================================================================================== World Wonders
@wonder('information', 'sea', tod='noon', horizon=0.24, water='#3ab8c8', people='none', clouds=0.2)
def hz_virginia_eelgrass_meadows(cv):
    """The coastal bays behind Virginia's barrier islands, where eelgrass was sown back from 1999 and grew into the
    largest restored seagrass meadow: clear water over green blades, bay scallops returned among them."""
    wl = 0.24 if not ICON else 0.16
    cv.over(vgrad('#8ac8ec', '#d8f0f8', 0.0, wl), band(-1, wl + 0.002))
    isl = poly([(XL, wl + 0.002), (XL, wl - 0.02), (0.1, wl - 0.03), (0.6, wl - 0.025), (XR, wl - 0.03), (XR, wl + 0.002)])
    S(cv, isl, '#e8d8a8', bv=0.004, gl=0.2, sh=0.0, ol=0.3)
    cv.over('#6a9a4a', isl * band(-9, wl - 0.018) * 0.9)
    water_body(cv, wl, '#7ae0d8', '#1a7a8a')
    cv.over(vgrad('#e8d8a8', '#c8b080', 0.86, 1.0), band(0.86, 1.02))
    rng = cv.rng
    if ICON:
        blades(cv, 0.02, 0.98, 0.94, 0.62, 26, cols=('#4ab85a', '#2a8a3a', '#7ad070'), sway=0.14, w=0.026)
        scallop(cv, 0.40, 0.84, 0.20)
        small_fish(cv, rng, 0.60, 0.86, 0.30, 0.44, 2, '#e8e8d8', 1)
        return
    blades(cv, XMIN, XMAX, 0.94, 0.54, 90, cols=('#4ab85a', '#2a8a3a', '#7ad070'), sway=0.12)
    for (x, s) in ((0.40, 0.14), (0.86, 0.10), (-0.12, 0.11)):
        scallop(cv, x, 0.86, s)
    small_fish(cv, rng, -0.2, 1.2, 0.34, 0.56, 7, '#e8e8d8', 1)
    # the seed boat far off on the bright surface
    S(cv, poly([(0.70, wl - 0.002), (0.92, wl - 0.002), (0.89, wl - 0.03), (0.72, wl - 0.03)]), '#f2f0e8', bv=0.004, gl=0.4, sh=0.2)
    for x in (0.77, 0.84):
        figure(cv, x, wl - 0.03, 0.07, d=-1, pose='work', coat='#e87a2a', legs='#2a3a5a', skin=SKINS[1], hat='hair')


@wonder('information', 'river', tod='dawn', horizon=0.30, people='none', clouds=0.2)
def hz_harris_creek_oyster_sanctuary(cv):
    """Harris Creek, a Chesapeake tributary, where 2011-2015 brought the largest oyster reef restoration in the world:
    spat-set shell planted from work boats, reef mounds alive with fish and crabs below."""
    wl = 0.36 if not ICON else 0.12
    cv.over(vgrad('#f0b878', '#f8e0b0', 0.0, wl), band(-1, wl + 0.002))
    rng = cv.rng
    sh_ = Z()
    for x in np.arange(XL, XR, 0.03):
        sh_ = union(sh_, ell(x, wl - 0.02, 0.03, 0.03 + 0.02 * rng.random()))
    cv.over('#3a5a3a', sh_ * band(-9, wl + 0.002))
    water_body(cv, wl, '#6a9a6a', '#1a3a2e', rays=not ICON)
    cv.over(vgrad('#5a5a48', '#2a2a20', 0.88, 1.0), band(0.88, 1.02))

    def mound(cx, base, w, h, n):
        S(cv, ell(cx, base, w / 2, h) * band(-9, base), '#4a4a3e', bv=0.02, gl=0.1, sh=0.3)
        for i in range(n):
            a = rng.random() * math.pi
            rr = math.sqrt(rng.random())
            x, y = cx + w / 2 * 0.85 * rr * math.cos(a) * (1 if rng.random() < 0.5 else -1), base - h * 0.85 * rr * math.sin(a)
            oyster(cv, x, y, w * 0.10, w * 0.06, rng.random() * 180 - 90, ('#9a9a8a', '#8a8a7a', '#aaa494')[i % 3], ridges=ICON)
    if ICON:
        S(cv, blobm(0.50, 0.92, 0.42, 0.10, rng), '#5a5448', bv=0.02, gl=0.2, sh=0.4)
        mound(0.50, 0.88, 0.70, 0.50, 16)
        crab(cv, 0.80, 0.86, 0.14)
        small_fish(cv, rng, 0.14, 0.40, 0.22, 0.36, 2, '#c8d0b0', 1)
        return
    for (x, w, h) in ((-0.10, 0.36, 0.20), (0.30, 0.44, 0.26), (0.74, 0.40, 0.22), (1.12, 0.32, 0.18)):
        mound(x, 0.92, w, h, 14)
    crab(cv, 0.54, 0.92, 0.07)
    crab(cv, 1.0, 0.94, 0.06)
    small_fish(cv, rng, -0.2, 1.2, 0.46, 0.62, 8, '#c8d0b0', 1)
    # the work boat washing spat-set shell overboard
    bx = 0.30
    S(cv, poly([(bx - 0.20, wl - 0.04), (bx + 0.22, wl - 0.04), (bx + 0.26, wl - 0.08), (bx + 0.18, wl + 0.02), (bx - 0.18, wl + 0.02)]), '#f2f0e8', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(bx + 0.04, wl - 0.13, bx + 0.16, wl - 0.04), '#f2f0e8', bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(bx + 0.06, wl - 0.11, bx + 0.14, wl - 0.08), '#2a3a4a')
    S(cv, rect(bx - 0.16, wl - 0.08, bx + 0.0, wl - 0.04), '#8a8478', bv=0.004, gl=0.2, sh=0.2)
    figure(cv, bx - 0.06, wl - 0.04, 0.12, d=-1, pose='work', coat='#e8a020', legs='#2a3a4a', skin=SKINS[2], hat='hair')
    cv.over('#e8f4f0', blur(rect(bx - 0.26, wl - 0.04, bx - 0.18, wl + 0.03), 0.01) * 0.7)
    junk(cv, bx - 0.24, wl + 0.10, 0.04, 0.08, 14, cols=('#a8a494', '#8a8678'), sz=0.012)


def crab(cv, cx, base, s, col='#c8603a'):
    """A blue crab / mud crab side-on: broad shell, claws forward, legs."""
    legs = []
    for k in (-1, 1):
        for i in range(3):
            x0 = cx + k * s * (0.15 + i * 0.08)
            legs.append(((x0, base - s * 0.22), (x0 + k * s * 0.18, base - s * 0.30), (x0 + k * s * 0.26, base)))
    thin(cv, lines([(a, b) for a, b, c in legs] + [(b, c) for a, b, c in legs], mw(0.012, 0.004)), darken(col, 0.15), sh=0.2)
    S(cv, ell(cx, base - s * 0.28, s * 0.36, s * 0.16), vgrad(lighten(col, 0.2), darken(col, 0.25), base - s * 0.44, base - s * 0.12), bv=s * 0.06, gl=0.5, sh=0.35)
    for k in (-1, 1):
        S(cv, ell(cx + k * s * 0.42, base - s * 0.48, s * 0.12, s * 0.08), lighten(col, 0.05), bv=s * 0.04, gl=0.5, sh=0.3)
        thin(cv, line([(cx + k * s * 0.28, base - s * 0.34), (cx + k * s * 0.40, base - s * 0.44)], mw(0.014, 0.005)), col, sh=0.2)
    D(cv, ells([(cx - s * 0.06, base - s * 0.45, s * 0.03, s * 0.03), (cx + s * 0.06, base - s * 0.45, s * 0.03, s * 0.03)]), '#1a1a1a')


JUNK = ('#a8a494', '#8a8678')


def junk(cv, cx, cy, rx, ry, n, cols=JUNK, sz=0.02, sh=0.2):
    rng = cv.rng
    groups = {c: [] for c in cols}
    for i in range(n):
        a = rng.random() * 2 * math.pi
        rr = math.sqrt(rng.random())
        x, y = cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)
        s = sz * (0.5 + rng.random())
        groups[cols[i % len(cols)]].append([(x - s, y), (x, y - s * 0.6), (x + s, y), (x, y + s * 0.5)])
    for c, ps in groups.items():
        S(cv, polys(ps), c, bv=0.003, gl=0.3, sh=sh, ol=0.5)


# ===================================================================================== Transhuman buildings
@building('transhuman', 'harbour', tod='day', horizon=0.50, water='#2a6a9a', clouds=0.2)
def hz_alkalinity_works(cv):
    """A tall silo of ground olivine / lime and a conveyor gallery pouring the white powder into a ship's hold."""
    silo(cv, 0.22, 0.88, 0.22, 0.70)
    silo(cv, 0.40, 0.88, 0.14, 0.52, col='#d8d6d0')
    S(cv, poly([(0.26, 0.20), (0.30, 0.18), (0.78, 0.44), (0.76, 0.48)]), '#8a8e96', bv=0.006, gl=0.4, sh=0.35)
    thin(cv, lines([((0.44 + k * 0.1, 0.26 + k * 0.055), (0.44 + k * 0.1, 0.40 + k * 0.05)) for k in range(3)], mw(0.008, 0.003)), '#6a6e76', sh=0.1)
    S(cv, rect(0.74, 0.44, 0.80, 0.52), '#6a6e76', bv=0.004, gl=0.4, sh=0.3)
    cv.over('#f8f8f4', blur(poly([(0.75, 0.52), (0.79, 0.52), (0.82, 0.70), (0.72, 0.70)]), 0.012) * 0.95)
    S(cv, poly([(0.48, 0.72), (1.02, 0.72), (1.02, 0.84), (0.54, 0.84)]), vgrad('#3a4a5a', '#1e2a36', 0.72, 0.84), bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.52, 0.80, 1.02, 0.84), '#a8281e')
    S(cv, ell(0.77, 0.715, 0.10, 0.02), '#f4f4f0', bv=0.006, gl=0.3, sh=0.1)


@building('transhuman', 'sea', tod='day', horizon=0.44, water='#1a2e5a', clouds=0.25)
def hz_ocean_chemistry_fleet_base(cv):
    """A white research ship: a yellow buoy and an underwater glider on its open after deck."""
    deck = research_ship(cv, 0.50, 0.76, 0.90, d=1)
    buoy(cv, 0.22, deck - 0.03, 0.10)
    glider(cv, 0.42, deck - 0.03, 0.22)
    cv.over('#e8f0ff', band(0.78, 0.80) * 0.25)


@building('transhuman', 'lab')
def hz_coral_breeding_station(cv):
    """Spawning tanks under lights that follow the Moon's phases: coral colonies on tiles, a moon disc above."""
    cv.fill(vgrad('#141a3a', '#0a0e1e', 0.0, 0.80))
    cv.over(vgrad('#1e2230', '#0a0c12', 0.80, 1.0), band(0.80, 1.02))
    cv.glow(ell(0.50, 0.20, 0.09, 0.09), '#d8d8ff', 0.08, 0.6)
    S(cv, ell(0.50, 0.20, 0.09, 0.09), rgrad(0.47, 0.17, 0.12, '#ffffff', '#b8b8d8'), bv=0.02, gl=0.5, sh=0.2)
    D(cv, ells([(0.47, 0.18, 0.018, 0.015), (0.53, 0.23, 0.012, 0.01)]), '#a8a8c8', depth=-1)
    for i, x in enumerate((0.08, 0.38, 0.68)):
        tank_(cv, x, 0.42, x + 0.26, 0.82, water='#1a4aa8', light='#a87aff')
        for k, tx in enumerate(np.linspace(x + 0.05, x + 0.21, 3)):
            S(cv, rect(tx - 0.03, 0.72, tx + 0.03, 0.76), '#c8c0b0', bv=0.004, gl=0.3, sh=0.2)
            if k % 2:
                staghorn(cv, tx, 0.72, 0.12, '#f08a3a', depth=1, w=mw(0.016, 0.006))
            else:
                S(cv, ell(tx, 0.70, 0.03, 0.022) * band(-9, 0.72), '#f0a050', bv=0.01, gl=0.4, sh=0.2)
    S(cv, rect(XL, 0.82, XR, 0.86), '#3a3e48', bv=0.004, gl=0.3, sh=0.3)


@building('transhuman', 'lab')
def hz_coral_cryobank(cv):
    """A steaming steel dewar of liquid nitrogen with a coral branch painted on it; a rack of vials beside."""
    cv.over(vgrad('#c8dce8', '#9ab4c8', 0.0, 0.76), band(-1, 0.765))
    dewar(cv, 0.38, 0.88, 0.40, 0.56, lid_open=True)
    smoke(cv, 0.38, 0.28, 0.10, n=4, col='#f4fbff', a=0.75, drift=(0.03, -0.05))
    staghorn(cv, 0.38, 0.78, 0.22, CORAL, depth=2, w=mw(0.012, 0.005))
    S(cv, rect(0.64, 0.58, 0.92, 0.88), '#d8dce2', bv=0.008, gl=0.5, sh=0.4)
    for k in range(4):
        x = 0.68 + k * 0.065
        S(cv, rrect(x - 0.018, 0.48, x + 0.018, 0.66, 0.015), vgrad('#e8f4ff', '#a8c8e0', 0.48, 0.66), bv=0.006, gl=0.8, sh=0.2)
        S(cv, rect(x - 0.022, 0.45, x + 0.022, 0.50), CORAL, bv=0.004, gl=0.5, sh=0.2)
    D(cv, rect(0.64, 0.64, 0.92, 0.68), '#a8b0b8')


@wonder('transhuman', 'coast', tod='dusk', horizon=0.36, national=True, people='none', clouds=0.2)
def hz_capstone_reef(cv):
    """The Marine Restoration Institute: a long white campus on a tropical shore at dusk, its sign on the hall, glowing
    sea tanks in front; in the splash a jetty with research boats and divers taking frames of young coral to the reef."""
    cv.over(vgrad('#3a6aa8', '#2a8aa8', 0.36, 0.62), band(0.36, 0.62))
    S(cv, poly([(XL, 0.50), (XR, 0.48), (XR, 0.64), (XL, 0.64)]), vgrad('#e8d8b0', '#c8b088', 0.48, 0.64), bv=0.006, gl=0.2, sh=0.2, ol=0.3)
    # the campus
    hall = (0.18, 0.24, 0.82, 0.54)
    S(cv, rect(0.04, 0.38, 0.96, 0.54) if ICON else rect(XL, 0.38, XR, 0.54), '#f2f0ea', bv=0.008, gl=0.3, sh=0.35)
    D(cv, rect(0.04, 0.44, 0.96, 0.48) if ICON else rect(XL, 0.44, XR, 0.48), '#ffd890')
    S(cv, rect(*hall), vgrad('#ffffff', '#d8d4cc', 0.24, 0.54), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(hall[0] - 0.02, 0.22, hall[2] + 0.02, 0.26), '#e0dcd4', bv=0.006, gl=0.3, sh=0.3)
    reef_seal(cv, 0.50, 0.37, 0.155)
    for x in (0.26, 0.74):
        D(cv, rect(x - 0.05, 0.30, x + 0.05, 0.50), '#ffd890')
    # glowing tanks in front, then the lagoon over the reef
    xs = np.arange(0.06, 0.95, 0.15) if ICON else np.arange(XMIN + 0.04, XMAX, 0.15)
    for x in xs:
        S(cv, rect(x, 0.56, x + 0.11, 0.62), '#2a3a48', bv=0.004, gl=0.3, sh=0.3)
        cv.glow(rect(x + 0.01, 0.565, x + 0.10, 0.61), '#5ae8e0', 0.012, 0.7)
    water_body(cv, 0.66, '#3ad0d0', '#0e5a7a', rays=not ICON)
    rng = cv.rng
    corals(cv, 0.02 if ICON else XMIN, 0.98 if ICON else XMAX, 0.96, rng, n=8 if ICON else 16)
    if not ICON:
        S(cv, rect(0.96, 0.60, XR, 0.64), '#8a6a4a', bv=0.004, gl=0.3, sh=0.3)
        thin(cv, lines([((x, 0.64), (x, 0.76)) for x in np.arange(1.0, XR, 0.06)], mw(0.01, 0.004)), '#6a4a30', sh=0.1)
        for bx in (1.04, 1.18):
            S(cv, poly([(bx - 0.06, 0.60), (bx + 0.07, 0.60), (bx + 0.09, 0.57), (bx - 0.07, 0.57)]), '#f2f0e8', bv=0.004, gl=0.4, sh=0.2)
        # divers carrying hexagonal steel planting frames ("reef stars") studded with coral fragments
        for (x, base, s) in ((-0.16, 1.00, 0.30), (0.10, 0.96, 0.26)):
            diver_suit(cv, x, base, s, d=1, pose='carry')
            hx, hy, hr = x + s * 0.42, base - s * 0.48, s * 0.30
            hexa = [(hx + hr * math.cos(math.radians(30 + 60 * k)), hy + hr * 0.55 * math.sin(math.radians(30 + 60 * k))) for k in range(7)]
            S(cv, line(hexa, mw(0.012, 0.005)), '#4a5a4a', bv=0.003, gl=0.5, sh=0.25, ol=0.6)
            for k in range(6):
                px, py = hexa[k]
                staghorn(cv, px, py, s * 0.14, depth=2, col=('#e8906a', '#d8b060', '#c87aa0')[k % 3])


# ===================================================================================== the Moon
@building('stellar', 'moon', horizon=0.36)
def hz_lunar_cell_vault(cv):
    """A low silver vault door set into the wall of a polar crater, in permanent shadow, frost on its edges."""
    cv.fill(vgrad('#020206', '#06060c', 0.0, 0.30))
    K.stars(cv, 25, region=lambda x, y: y < 0.26)
    S(cv, poly([(XL, 0.30), (0.2, 0.26), (0.6, 0.28), (XR, 0.24), (XR, 0.36), (XL, 0.36)]), vgrad('#e8e6e0', '#9a9892', 0.24, 0.36), bv=0.01, gl=0.3, sh=0.0, ol=0.3)
    S(cv, band(0.34, 1.02), vgrad('#26262a', '#0e0e10', 0.34, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    specks(cv, band(0.36, 1.0), 40, 0.007, '#34343a', 0.8)
    S(cv, poly([(0.10, 0.84), (0.14, 0.46), (0.86, 0.46), (0.90, 0.84)]), vgrad('#3a3a40', '#1a1a1e', 0.46, 0.84), bv=0.02, gl=0.2, sh=0.4)
    door = rrect(0.22, 0.54, 0.78, 0.84, 0.05)
    S(cv, door, hgrad('#e8ecf2', '#7a8088', 0.22, 0.78), bv=0.03, gl=0.8, sh=0.4)
    D(cv, rrect(0.27, 0.58, 0.73, 0.82, 0.04), '#b8c0ca', gl=0.6)
    thin(cv, ring(0.50, 0.70, 0.08, 0.08, mw(0.018, 0.007)), '#5a626c', sh=0.2)
    thin(cv, lines([((0.42, 0.70), (0.58, 0.70)), ((0.50, 0.62), (0.50, 0.78))], mw(0.014, 0.005)), '#5a626c', sh=0.1)
    cv.over('#d8f0ff', union(ring(0.50, 0.69, 0.29, 0.16, mw(0.014, 0.005)) * band(0.54, 0.60), band(0.82, 0.86) * rect(0.22, 0, 0.78, 1)) * 0.75)
    cv.glow(ell(0.50, 0.86, 0.28, 0.02), '#9ad8ff', 0.03, 0.5)
    S(cv, rect(0.06, 0.84, 0.94, 0.90), '#2a2a30', bv=0.006, gl=0.2, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nr', procs=4)
