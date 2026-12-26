"""Round 14 "Cavalcade" - batch ZU (Part III World Wonders, Nanotech / Transhuman): 8 wonders that are real proposals,
plans, studies and one mission in development, icon 64 + splash 720 x 480 from one scene each (@wonder).
Requests: content/r14/staging/ZU/art_ZU.tsv; facts: ZU/notes_ZU.md.  Painter r14-art-w2, 2026-12-05.
Each is drawn soberly as its published design shows it; no text, flags, logos or likenesses.

    python icons_r14_zu.py [ids] --procs 4                                                         -> out/r14_zu/icon
    $env:PAINT_MODE='splash'; python icons_r14_zu.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_zu/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ph import ellpts, glowline, sun, rock_blob, truss, suited, haze   # noqa: F401
from icons_r11_wm import figure, tex, specks, smoke                             # noqa: F401
from icons_r8_world_b import ridge, blob, curve                                 # noqa: F401
from icons_r12_ke import water                                                  # noqa: F401
from icons_r11_rv import dish_                                                  # noqa: F401
from icons_r8_units_a import bez3                                               # noqa: F401
from icons_r11_pg import pylon                                                  # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
SUITS = ('#e8602a', '#2a6ad8', '#f0c030', '#d83a6a', '#3aa86a', '#f2f2f0')


def panel(cv, p0, p1, w, col='#2a4aa8', cells=6):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    m = poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    S(cv, m, hgrad(lighten(col, 0.25), darken(col, 0.2), min(x0, x1), max(x0, x1) + 0.001), bv=0.004, gl=0.7, sh=0.3, ol=0.6)
    segs = [((x0 + (x1 - x0) * t + nx, y0 + (y1 - y0) * t + ny), (x0 + (x1 - x0) * t - nx, y0 + (y1 - y0) * t - ny)) for t in np.linspace(0, 1, cells + 1)[1:-1]]
    cv.over('#c8d0e0', lines(segs, mw(0.004, 0.0015)) * m * 0.5)
    return m


# ===================================================================================== 21 Gibraltar tunnel
def hs_train(cv, x, base, L, d=1, h=None, col='#e4e8ec', stripe='#2a6ab8'):
    """a sleek high-speed train in side view, nose toward d"""
    h = h or L * 0.07
    nose = x + d * L / 2
    tail = x - d * L / 2
    pts = [(tail, base), (tail, base - h), (nose - d * L * 0.16, base - h), (nose - d * L * 0.04, base - h * 0.6), (nose, base - h * 0.15), (nose, base)]
    m = poly(pts)
    S(cv, m, vgrad('#ffffff', darken(col, 0.3), base - h, base), bv=h * 0.25, gl=0.7, sh=0.35, ol=0.6)
    D(cv, poly([(tail, base - h * 0.72), (nose - d * L * 0.17, base - h * 0.72), (nose - d * L * 0.07, base - h * 0.52), (tail, base - h * 0.52)]), '#2a3440')
    cv.over(stripe, rect(min(tail, nose), base - h * 0.30, max(tail, nose), base - h * 0.20) * m)
    cv.over('#5a6068', lines([((xx, base - h), (xx, base - h * 0.2)) for xx in np.linspace(min(tail, nose) + L * 0.2, max(tail, nose) - L * 0.2, 4)], mw(0.004, 0.0015)) * m * 0.5)


def white_town(cv, x0, x1, base, rng, n=10):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rng.random() * 0.5) / n
        w, h = 0.02 + 0.015 * rng.random(), 0.015 + 0.02 * rng.random()
        y = base - 0.01 * rng.random()
        S(cv, rect(x - w / 2, y - h, x + w / 2, y), '#f4f2ea', bv=0.003, gl=0.3, sh=0.2, ol=0.35)
    if n > 6:
        S(cv, rect(x0 + (x1 - x0) * 0.45, base - 0.07, x0 + (x1 - x0) * 0.45 + 0.012, base - 0.01), '#f4f2ea', bv=0.003, sh=0.2, ol=0.35)


@wonder('nanotech', 'sea', tod='day', horizon=0.36, water='#2a78b0', people='none', clouds=0.3)
def hz_gibraltar_tunnel(cv):
    """Strait of Gibraltar fixed link (Spain-Morocco studies since 1979): a twin-bore rail tunnel of about 40 km
    from near Tarifa to near Tangier, under the Camarinal Sill some 300 m below the sea."""
    rng = cv.rng
    if ICON:
        ridge(cv, [(0.0, 0.33), (0.20, 0.24), (0.36, 0.30), (0.60, 0.27), (0.80, 0.22), (1.0, 0.30)], '#a89a7a', '#8a7a5a', y_bottom=0.37)
        white_town(cv, 0.45, 0.75, 0.36, rng, n=7)
        # the Spanish hillside and the portal
        hill = blob([(-0.05, 0.62), (0.30, 0.52), (0.70, 0.54), (1.05, 0.50), (1.05, 1.05), (-0.05, 1.05)])
        S(cv, hill, vgrad('#d0a868', '#8a6038', 0.5, 1.0), bv=0.02, gl=0.15, sh=0.3, ol=0.5)
        tex(cv, hill, 0.3, 30)
        cx, cy, r = 0.34, 0.74, 0.22
        S(cv, ell(cx, cy, r, r * 0.95) * band(-9, 0.98), '#d8d4ca', bv=0.02, gl=0.3, sh=0.4, ol=0.6)
        D(cv, ell(cx, cy + 0.02, r * 0.78, r * 0.76) * band(-9, 0.98), '#141418', depth=-1)
        # the train sweeping out of the bore toward the lower right
        body = poly([(cx - r * 0.55, cy - r * 0.35), (cx + r * 0.10, cy - r * 0.45), (0.80, 0.70), (0.94, 0.80), (0.96, 0.92), (0.86, 0.98),
                     (cx - r * 0.50, cy + r * 0.60)])
        S(cv, body, vgrad('#ffffff', '#8a9098', 0.55, 1.0), bv=0.03, gl=0.8, sh=0.35, ol=0.6)
        D(cv, poly([(0.72, 0.70), (0.86, 0.76), (0.92, 0.84), (0.80, 0.82)]), '#2a3440')
        cv.over('#2a6ab8', poly([(cx - r * 0.5, cy + r * 0.25), (0.90, 0.90), (0.92, 0.94), (cx - r * 0.5, cy + r * 0.42)]) * body)
        cv.over('#2a3440', lines([((cx + d_, cy - r * 0.2 + d_ * 0.55), (cx + d_ + 0.05, cy - r * 0.2 + d_ * 0.55 + 0.03)) for d_ in (0.10, 0.20, 0.30)], 0.02) * body * 0.8)
        glowdot(cv, 0.90, 0.92, 0.016, '#fff8e0')
        return
    # a cutaway of the strait: water in section, the seabed sill, rock strata with the twin bores beneath
    sea_m = poly([(0.10, 0.36), (0.92, 0.36), (0.92, 0.66), (0.70, 0.60), (0.50, 0.54), (0.30, 0.60), (0.10, 0.66)])
    cv.over(vgrad('#2a78b0', '#0a2a50', 0.36, 0.66), sea_m)
    rock = poly([(0.10, 0.66), (0.30, 0.60), (0.50, 0.54), (0.70, 0.60), (0.92, 0.66), (XR, 0.58), (XR, 1.05), (XL, 1.05), (XL, 0.60)])
    S(cv, rock, vgrad('#a87a4a', '#4a3020', 0.54, 1.0), bv=0.01, gl=0.1, sh=0.2, ol=0.5)
    for k in range(5):
        cv.over('#6a4a2a', curve([(XL, 0.70 + 0.06 * k), (0.2, 0.68 + 0.06 * k + 0.02), (0.5, 0.64 + 0.07 * k), (0.8, 0.68 + 0.06 * k), (XR, 0.66 + 0.06 * k)], 0.004) * rock * 0.5)
    # the coasts: Spain (left) with the portal, Morocco (right) with its white towns
    spain = blob([(XL, 0.38), (-0.12, 0.26), (0.0, 0.28), (0.08, 0.34), (0.14, 0.40), (0.12, 0.66), (XL, 0.70)])
    S(cv, spain, vgrad('#d0a868', '#8a6038', 0.26, 0.7), bv=0.02, gl=0.15, sh=0.3, ol=0.5)
    tex(cv, spain, 0.3, 30)
    morocco = blob([(0.90, 0.66), (0.90, 0.40), (0.98, 0.34), (1.10, 0.24), (1.20, 0.20), (XR, 0.26), (XR, 0.70)])
    S(cv, morocco, vgrad('#c8a070', '#7a5a34', 0.2, 0.7), bv=0.02, gl=0.15, sh=0.3, ol=0.5)
    tex(cv, morocco, 0.3, 30)
    white_town(cv, 0.98, 1.22, 0.30, rng, n=12)
    # the twin bores
    path = bez3((-0.04, 0.42), (0.30, 0.86), (0.70, 0.86), (1.04, 0.44), 30)
    for (off, col, a) in ((0.016, '#8a8078', 0.7), (0.0, '#d8d4ca', 1.0)):
        p2 = [(x + off, y - off) for x, y in path]
        S(cv, line(p2, 0.026), col, bv=0.006, gl=0.3, sh=0.2, ol=0.6)
        cv.over('#2a2a30', line(p2, 0.012) * a)
    for t in (0.35, 0.45):
        x, y = path[int(t * 29)]
        cv.add('#ffe8a0', ell(x, y, 0.01, 0.004) * 0.8)
    # the portal on the Spanish hillside and the train entering it
    S(cv, ell(-0.04, 0.42, 0.04, 0.045) * band(-9, 0.44), '#d8d4ca', bv=0.006, gl=0.3, sh=0.3)
    D(cv, ell(-0.04, 0.43, 0.028, 0.032) * band(-9, 0.44), '#141418', depth=-1)
    S(cv, rect(XL, 0.445, -0.02, 0.455), '#5a5e66', bv=0.003, sh=0.3)
    hs_train(cv, -0.17, 0.445, 0.30, d=1, h=0.045)
    for (x, d_) in ((0.36, 1), (0.68, -1)):
        ship(cv, x, 0.37, 0.14, kind='liner' if x < 0.5 else 'steamer', d=d_, hull='#2a3a4a', trim='#c83a2a', upper='#f2efe8', funnel='#e8a030')
    cv.add('#ffffff', band(0.355, 0.365) * rect(0.10, 0, 0.92, 1) * 0.5)


# ===================================================================================== 22 Moon Village
def hab_dome(cv, x, base, r, col='#f2f2ee', ribs=0, h=1.0, lit=True):
    m = ell(x, base, r, r * h) * band(-9, base)
    S(cv, m, rgrad(x - r * 0.4, base - r * h * 0.8, r * 1.6, '#ffffff', darken(col, 0.35)), bv=r * 0.25, gl=0.6, sh=0.4, ol=0.55)
    if ribs:
        cv.over(darken(col, 0.3), lines([((x + r * k, base), (x + r * k * 0.3, base - r * h * 0.95)) for k in np.linspace(-0.8, 0.8, ribs)], mw(0.005, 0.002)) * m * 0.5)
    if lit:
        D(cv, rrect(x - r * 0.18, base - r * h * 0.42, x + r * 0.18, base - r * h * 0.22, r * 0.05), '#ffd88a')
    return m


def hab_cyl(cv, x, base, w, h, col='#e8e6e0'):
    m = union(rect(x - w / 2, base - h, x + w / 2, base), ell(x, base - h, w / 2, h * 0.12))
    S(cv, m, hgrad('#ffffff', darken(col, 0.35), x - w / 2, x + w / 2), bv=w * 0.15, gl=0.5, sh=0.4, ol=0.55)
    for y in (base - h * 0.6, base - h * 0.3):
        D(cv, ell(x, y, w * 0.12, w * 0.12), '#ffd88a')
    return m


def walkway(cv, x0, x1, base, h=0.03, col='#c8c8c4'):
    S(cv, rrect(x0, base - h, x1, base, h * 0.45), vgrad('#f2f2ee', darken(col, 0.3), base - h, base), bv=h * 0.3, gl=0.4, sh=0.3, ol=0.5)
    cv.over(darken(col, 0.35), lines([((x, base - h), (x, base)) for x in np.arange(x0 + 0.02, x1, 0.03)], mw(0.004, 0.0015)) * 0.4)


@wonder('nanotech', 'moon', horizon=0.62, people='none', sky_pos=(0.80, 0.18, 0.10))
def hz_moon_village(cv):
    """Moon Village (ESA, 2015): an open, international settlement on the Moon to which many nations and partners
    bring their own modules - domes, cylinders and inflatable halls side by side."""
    if ICON:
        hab_dome(cv, 0.36, 0.78, 0.22, ribs=5)
        hab_cyl(cv, 0.68, 0.80, 0.16, 0.30, col='#e8e2d4')
        walkway(cv, 0.50, 0.62, 0.78, 0.04)
        hab_dome(cv, 0.86, 0.82, 0.10, h=0.7, col='#d8dce4')
        hab_dome(cv, 0.16, 0.84, 0.09, h=1.3, col='#e8d8c8', lit=False)
        return
    hab_dome(cv, -0.12, 0.80, 0.12, h=1.2, col='#e8d8c8')
    walkway(cv, -0.02, 0.12, 0.80)
    hab_cyl(cv, 0.18, 0.80, 0.12, 0.26, col='#e8e2d4')
    walkway(cv, 0.24, 0.36, 0.80)
    hab_dome(cv, 0.50, 0.80, 0.18, ribs=7)
    walkway(cv, 0.66, 0.78, 0.80)
    S(cv, rrect(0.78, 0.66, 1.04, 0.80, 0.06), vgrad('#ffffff', '#a8a49a', 0.66, 0.80), bv=0.03, gl=0.5, sh=0.4, ol=0.55)   # inflatable hall
    cv.over('#a8a49a', lines([((x, 0.665), (x, 0.80)) for x in np.arange(0.82, 1.02, 0.035)], 0.003) * 0.5)
    walkway(cv, 1.04, 1.14, 0.80)
    hab_dome(cv, 1.20, 0.80, 0.08, h=0.8, col='#d8dce4')
    K.mast(cv, 0.34, 0.80, 0.24)
    for i, (x, d_, p) in enumerate(((0.06, 1, 'walk'), (0.14, -1, 'raise'), (0.40, 1, 'stand'), (0.72, -1, 'walk'), (0.90, 1, 'raise'), (1.00, -1, 'stand'))):
        suited(cv, x, 0.96, 0.16, d=d_, pose=p, coat=SUITS[i])


# ===================================================================================== 23 ILRS
def drill_rig(cv, x, base, h, col='#d8a030'):
    w = h * 0.12
    truss(cv, (x - w / 2, base), (x - w / 4, base - h), w * 0.3, col=col)
    truss(cv, (x + w / 2, base), (x + w / 4, base - h), w * 0.3, col=col)
    thin(cv, lines([((x - w * 0.45, base - h * k), (x + w * 0.45, base - h * k)) for k in (0.25, 0.5, 0.75)] + [((x, base - h), (x, base + 0.01))], mw(0.010, 0.003)), '#c8ccd2', sh=0.2)
    S(cv, rect(x - w * 0.35, base - h * 1.04, x + w * 0.35, base - h * 0.96), col, bv=0.004, gl=0.4, sh=0.2)
    S(cv, rect(x - w * 0.8, base - h * 0.08, x + w * 0.8, base), '#8a8e96', bv=0.004, gl=0.3, sh=0.3)


def buried_module(cv, x, base, w, h):
    mound = ell(x, base, w / 2, h) * band(-9, base)
    S(cv, mound, vgrad('#c8b898', '#6a5e4c', base - h, base), bv=h * 0.3, gl=0.1, sh=0.4, ol=0.5)
    tex(cv, mound, 0.25, 40)
    S(cv, ell(x + w * 0.5, base - h * 0.35, h * 0.32, h * 0.38), '#e8e8e4', bv=h * 0.1, gl=0.5, sh=0.2)
    D(cv, ell(x + w * 0.5, base - h * 0.35, h * 0.14, h * 0.16), '#ffd88a')


def rover(cv, x, base, s, d=1, cart=True):
    for k in (-0.3, 0.0, 0.3):
        S(cv, ell(x + k * s, base - s * 0.10, s * 0.11, s * 0.11), '#3a3a40', bv=s * 0.03, gl=0.3, sh=0.3)
    S(cv, rect(x - s * 0.45, base - s * 0.38, x + s * 0.45, base - s * 0.18), '#e8e4dc', bv=s * 0.04, gl=0.5, sh=0.3)
    S(cv, rect(min(x + d * s * 0.10, x + d * s * 0.42), base - s * 0.55, max(x + d * s * 0.10, x + d * s * 0.42), base - s * 0.38), '#d8b040', bv=s * 0.03, gl=0.6, sh=0.2)
    if cart:
        cx = x - d * s * 0.95
        thin(cv, line([(x - d * s * 0.45, base - s * 0.22), (cx + d * s * 0.3, base - s * 0.22)], s * 0.03), '#6a6e76', sh=0)
        for k in (-0.18, 0.18):
            S(cv, ell(cx + k * s, base - s * 0.08, s * 0.08, s * 0.08), '#3a3a40', bv=s * 0.02, sh=0.3)
        S(cv, poly([(cx - s * 0.32, base - s * 0.36), (cx + s * 0.32, base - s * 0.36), (cx + s * 0.26, base - s * 0.15), (cx - s * 0.26, base - s * 0.15)]), '#8a8e96', bv=s * 0.03, sh=0.3)
        S(cv, ell(cx, base - s * 0.37, s * 0.26, s * 0.08), '#9a9080', bv=s * 0.03, gl=0.2, sh=0.1)


def solar_tower(cv, x, base, h, w=0.05):
    thin(cv, line([(x, base), (x, base - h)], mw(0.010, 0.004)), '#9aa0a8', sh=0.2)
    panel(cv, (x, base - h * 0.35), (x, base - h), w, col='#2a3a8a', cells=5)


@wonder('nanotech', 'moon', horizon=0.56, people='none', sky_body='earth', sky_pos=(0.86, 0.14, 0.06))
def hz_international_lunar_research_station(cv):
    """International Lunar Research Station (CNSA and Roscosmos road map, 2021): a long-term robotic and later crewed
    base near the lunar south pole - shielded modules, drilling, in-situ resource use, power and communications."""
    # long low light from the right: a black crater bowl falling away, long shadows
    cv.over('#b89a6a', band(0.555, 1.02) * 0.40)
    cv.add('#ffd8a0', np.clip(1 - np.abs(XN - (0.95 if ICON else 1.25)) / 0.8, 0, 1) * band(0.555, 1.02) * 0.12)
    crater = ell(0.80 if ICON else 0.95, 1.06, 0.50 if ICON else 0.70, 0.22)
    cv.over('#050506', crater)
    cv.add('#d8d0bc', ring(0.80 if ICON else 0.95, 1.06, 0.50 if ICON else 0.70, 0.22, mw(0.012, 0.005)) * band(-9, 1.0) * 0.6)
    if ICON:
        cv.mul(poly([(0.06, 0.80), (0.36, 0.80), (0.10, 0.88), (-0.2, 0.88)]), 0.6)
        buried_module(cv, 0.32, 0.80, 0.42, 0.13)
        drill_rig(cv, 0.68, 0.80, 0.56)
        K.mast(cv, 0.88, 0.70, 0.30)
        return
    sun(cv, 1.30, 0.40, 0.03)
    for (x, w, h) in ((-0.06, 0.34, 0.11), (0.28, 0.26, 0.09)):
        cv.mul(poly([(x - w / 2, 0.80), (x + w / 2, 0.80), (x - w / 2 - 0.25, 0.84), (x - w / 2 - 0.3, 0.80)]), 0.5)
        buried_module(cv, x, 0.80, w, h)
    drill_rig(cv, 0.52, 0.80, 0.46)
    S(cv, rect(0.60, 0.70, 0.72, 0.80), '#c8ccd2', bv=0.006, gl=0.4, sh=0.3)                 # ore processor
    S(cv, poly([(0.62, 0.70), (0.70, 0.70), (0.72, 0.64), (0.60, 0.64)]), '#9aa0a8', bv=0.004, sh=0.2)
    smoke(cv, 0.66, 0.62, 0.02, n=2, col='#e8e8e8', a=0.0)
    for x in (-0.20, -0.16, 0.10, 0.14):
        solar_tower(cv, x, 0.80, 0.34)
    dish_(cv, 0.80, 0.66, 0.06, ang=30)
    thin(cv, line([(0.80, 0.66), (0.80, 0.80)], 0.008), '#9aa0a8', sh=0.2)
    rover(cv, 0.30, 0.92, 0.12, d=-1)


# ===================================================================================== 24 Mars Ice Home
@wonder('nanotech', 'mars', horizon=0.66, people='none')
def hz_mars_ice_home(cv):
    """Mars Ice Home (NASA Langley with two architecture offices, 2016): an inflatable dome filled with water ice
    as a radiation shield, an insulating layer of carbon dioxide, several floors inside; robots fill it before the
    crew arrives."""
    hz = 0.66
    # the Martian sunset: butterscotch sky, a blue glow round the small Sun
    cv.over(vgrad('#2a2a44', '#c89a6a', 0.0, hz), band(-1, hz))
    sx, sy = (0.84, 0.58) if ICON else (1.06, 0.58)
    cv.add('#6a9ad8', np.clip(1 - np.hypot(XN - sx, (YN - sy) * 1.4) / 0.35, 0, 1) ** 1.5 * 0.8)
    cv.over('#f4f8ff', ell(sx, sy, 0.016))
    cv.over(vgrad('#8a4a2a', '#4a2416', hz, 1.0), band(hz, 1.02))
    cv.over('#c88a5a', blur(band(hz - 0.01, hz + 0.02), 0.01) * 0.5)
    cx, base = 0.48, 0.86
    r, h = (0.34, 0.62) if ICON else (0.28, 0.56)
    # the base ring (the CO2 layer's torus) and the tall ice shell
    shell = ell(cx, base, r, h) * band(-9, base)
    cv.glow(shell, '#ffe8c8', 0.06, 0.5)
    cv.over(vgrad('#f4f8fc', '#c8d8e8', base - h, base), shell * 0.80)
    for f in (0.32, 0.56, 0.78):                                                   # floors inside, lit
        y = base - h * f
        w = r * math.sqrt(max(0.0, 1 - f * f)) * 0.82
        cv.over('#e8a860', rect(cx - w, y - 0.006, cx + w, y + 0.004) * 0.7)
        cv.add('#ffd8a0', blur(rect(cx - w, y + 0.004, cx + w, y + h * 0.16), 0.02) * 0.35)
    cv.over('#a8b8c8', lines([((cx + r * k, base), (cx + r * k * 0.55, base - h * 0.92)) for k in np.linspace(-0.85, 0.85, 9)], mw(0.006, 0.002)) * shell * 0.5)
    cv.add('#ffffff', blur(arc(cx - r * 0.2, base, r * 0.7, h * 0.92, 200, 250, mw(0.02, 0.01)), 0.01) * 0.6)
    cv.over('#7a8a9a', ring(cx, base, r, h, mw(0.01, 0.004)) * band(-9, base) * 0.6)
    S(cv, ell(cx, base, r * 1.06, h * 0.10) * band(base - h * 0.10, base + 0.01), vgrad('#e8eef4', '#8a96a4', base - 0.05, base), bv=0.01, gl=0.5, sh=0.3, ol=0.5)
    D(cv, rrect(cx + r * 0.25, base - h * 0.28, cx + r * 0.55, base - h * 0.14, 0.01), '#ffe0a0')
    if not ICON:
        for (x, d_) in ((0.06, 1), (0.88, -1)):
            S(cv, rect(x - 0.03, 0.90, x + 0.03, 0.93), '#e8e4dc', bv=0.004, gl=0.4, sh=0.3)
            for k in (-0.02, 0.02):
                S(cv, ell(x + k, 0.94, 0.012, 0.012), '#3a3a40', bv=0.003, sh=0.2)
            thin(cv, line([(x + d_ * 0.03, 0.91), (x + d_ * 0.06, 0.88)], 0.004), '#c8ccd2', sh=0)
            thin(cv, curve([(x + d_ * 0.06, 0.88), (x + d_ * 0.10, 0.92), ((x + cx) / 2 + d_ * 0.05, 0.90), (cx - d_ * r * 0.9, base)], 0.006), '#e8c040', sh=0.2)
        cv.add('#e8b080', blur(band(hz - 0.04, hz + 0.01), 0.02) * 0.25)


# ===================================================================================== 25 Nautilus-X
def inflatable(cv, x0, y0, x1, y1, r, col='#f2f0e8'):
    m = line([(x0, y0), (x1, y1)], r * 2)
    S(cv, m, col, bv=r * 0.6, gl=0.4, sh=0.35, ol=0.55)
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L * r, (x1 - x0) / L * r
    seams = [((x0 + (x1 - x0) * t + nx, y0 + (y1 - y0) * t + ny), (x0 + (x1 - x0) * t - nx, y0 + (y1 - y0) * t - ny)) for t in np.linspace(0.1, 0.9, 6)]
    cv.over(darken(col, 0.3), lines(seams, mw(0.004, 0.0015)) * m * 0.5)


@wonder('nanotech', 'space', people='none', stars=80)
def hz_nautilus_x(cv):
    """Nautilus-X (NASA Technology Applications Assessment Team, January 2011): a multi-mission explorer - a long
    spine, inflatable modules, a docked crew capsule, solar arrays, and a rotating centrifuge ring for the crew."""
    if ICON:
        K.planet(cv, 0.84, 0.82, 0.16, 'moon')
    else:
        K.planet(cv, 1.10, 0.20, 0.17, 'moon')
    ang = -14
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)
    cx, cy = (0.50, 0.50) if ICON else (0.48, 0.48)
    L = 0.92 if ICON else 1.10
    p = lambda t, n=0.0: (cx + dx * L * t - dy * n, cy + dy * L * t + dx * n)
    # the spine
    truss(cv, p(-0.50), p(0.42), 0.035 if ICON else 0.03, col='#c8ccd2')
    # propulsion module and tanks at the rear
    S(cv, line([p(-0.48), p(-0.36)], 0.08 if ICON else 0.07), '#d8d4ca', bv=0.02, gl=0.5, sh=0.35)
    S(cv, poly([p(-0.50, -0.02), p(-0.50, 0.02), p(-0.56, 0.04), p(-0.56, -0.04)]), '#5a5e66', bv=0.006, sh=0.3)
    # solar arrays
    for k in (-1, 1):
        panel(cv, p(-0.28, k * 0.03), p(-0.28, k * (0.26 if ICON else 0.24)), 0.06, cells=5)
    # inflatable modules
    inflatable(cv, *p(-0.18, 0.0), *p(0.0, 0.0), 0.055 if ICON else 0.045)
    inflatable(cv, *p(-0.10, 0.06), *p(-0.10, 0.16), 0.035 if ICON else 0.03)
    # the centrifuge ring near the front, seen obliquely, with spokes and lit windows
    rc = p(0.16)
    rx, ry = (0.07, 0.26) if ICON else (0.06, 0.24)
    ringm = rot(ring(rc[0], rc[1], rx, ry, 0.05 if ICON else 0.04), ang, rc[0], rc[1])
    S(cv, ringm, '#e8e8ea', bv=0.01, gl=0.6, sh=0.35, ol=0.55)
    pts = ellpts(rc[0], rc[1], rx, ry, 0, 360, 14 if ICON else 20, ang=ang)
    for (x, y) in pts[:-1]:
        cv.over('#ffd88a', ell(x, y, mw(0.012, 0.005)) * ringm)
    thin(cv, lines([(rc, q) for q in ellpts(rc[0], rc[1], rx * 0.9, ry * 0.9, 30, 390, 4, ang=ang)[:3]], mw(0.010, 0.004)), '#b8bcc4', sh=0.1)
    # the docked capsule at the bow
    S(cv, line([p(0.30), p(0.40)], 0.05 if ICON else 0.04), '#d8dce2', bv=0.01, gl=0.5, sh=0.3)
    tip = p(0.48)
    S(cv, poly([p(0.40, -0.035), p(0.40, 0.035), tip]), '#f2f2f0', bv=0.01, gl=0.6, sh=0.3)


# ===================================================================================== 26 Trans-Mediterranean solar
def trough_fan(cv, vx, vy, ends, s, tfar=0.86):
    """parabolic troughs in perspective, rows running from near ends toward a vanishing point (vx, vy): the curved
    mirror section at each near end, the mirror's hollow reflecting the sky, the glowing receiver tube at the focus
    on struts, a support frame under the near end."""
    def P(xn, yn, u, t, lift=0.0):
        bx, by = xn + u * s * 0.5, yn - s * 0.30 * u * u - lift
        return (bx + (vx - bx) * t, by + (vy - by) * t)
    us = np.linspace(-1, 1, 24)
    for (xn, yn) in sorted(ends, key=lambda e: -abs(e[0] - vx)):
        # shadow and support frame
        thin(cv, lines([(P(xn, yn, 0, 0), (xn, yn + s * 0.16)), (P(xn, yn, -0.7, 0), (xn - s * 0.12, yn + s * 0.16)),
                        (P(xn, yn, 0.7, 0), (xn + s * 0.12, yn + s * 0.16))], mw(0.010, 0.004)), '#5a5e66', sh=0.3)
        for t in (0.25, 0.5, 0.72):
            a = P(xn, yn, 0, t)
            thin(cv, line([a, (a[0], a[1] + s * 0.16 * (1 - t))], mw(0.008, 0.003) * (1 - t * 0.7)), '#5a5e66', sh=0.2)
        # the concave mirror: pale at the lips, deep sky in the hollow, the tube's bright reflection along the bottom
        def strip(u0, u1):
            return poly([P(xn, yn, u, 0) for u in np.linspace(u0, u1, 12)] + [P(xn, yn, u, tfar) for u in np.linspace(u1, u0, 12)])
        S(cv, strip(-1, 1), '#d8ecfa', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
        cv.over('#7aaee0', blur(strip(-0.7, 0.7), 0.006) * 0.85)
        cv.over('#2e62a8', blur(strip(-0.35, 0.35), 0.006) * 0.9)
        cv.over('#fff4d0', strip(-0.05, 0.05) * 0.8)
        # receiver tube at the focus, on struts
        for t in np.linspace(0.04, tfar, 6):
            thin(cv, line([P(xn, yn, 0, t), P(xn, yn, 0, t, lift=s * 0.34 * (1 - t))], mw(0.006, 0.0025) * (1 - 0.6 * t)), '#8a8e96', sh=0)
        tube = line([P(xn, yn, 0, 0, lift=s * 0.34), P(xn, yn, 0, tfar, lift=s * 0.34 * (1 - tfar))], s * 0.05)
        cv.glow(tube, '#ffe8a0', 0.015, 0.6)
        S(cv, tube, '#fff2c8', bv=0.003, gl=0.6, sh=0.2)
        S(cv, ell(*P(xn, yn, 0, 0, lift=s * 0.34), s * 0.035, s * 0.035), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2)
        # the curved section of the near end: the mirror edge and its steel backing
        thin(cv, line([P(xn, yn, u, 0) for u in us], s * 0.045), '#e8eef4', sh=0.35, ol=0.6)
        thin(cv, line([P(xn, yn, u, 0, lift=-s * 0.04) for u in us], s * 0.03), '#6a6e76', sh=0.35, ol=0.5)


@wonder('nanotech', 'desert', tod='noon', horizon=0.40, ground='#d8b070', people='none', clouds=0.2)
def hz_trans_mediterranean_solar(cv):
    """The German Aerospace Center's TRANS-CSP study (2006): concentrating solar power in North Africa, carried to
    Europe by high-voltage direct-current lines under the Mediterranean."""
    hz = 0.40
    # the sea and the far green shore at the horizon
    cv.over(vgrad('#2a7ab8', '#1a5a90', hz - 0.06, hz), band(hz - 0.06, hz))
    cv.over('#5a8a4a', band(hz - 0.075, hz - 0.06) * (0.6 if ICON else 0.8))
    if not ICON:
        for x in np.arange(XL, XR, 0.25):
            S(cv, blob([(x, 0.425), (x + 0.06, 0.405), (x + 0.14, 0.41), (x + 0.20, 0.425)]), '#e0c080', bv=0.006, sh=0.1, ol=0.3)
    # pylons marching from the field to the coast
    pyl = [(0.92, 0.82, 0.34), (0.80, 0.62, 0.20), (0.71, 0.50, 0.12), (0.65, 0.44, 0.07)] if ICON else \
          [(1.10, 0.88, 0.40), (0.94, 0.66, 0.24), (0.83, 0.54, 0.15), (0.76, 0.47, 0.09), (0.72, 0.43, 0.05)]
    tops = []
    for (x, b, h) in pyl[::-1]:
        pylon(cv, x, b, h, col='#7a7e86')
        tops.append((x, b - h * 0.75))
    for k in (-1, 1):
        thin(cv, line([(x + k * h * 0.2, b - h * 0.75) for (x, b, h) in pyl], mw(0.004, 0.0015)), '#3a3a40', sh=0, ol=0)
    if not ICON:
        thin(cv, line([(0.72, 0.43), (0.70, hz - 0.01), (0.60, hz - 0.03)], 0.003), '#2a2a30', sh=0)
        cv.add('#ffffff', line([(0.40, hz - 0.035), (0.70, hz - 0.012)], 0.003) * 0.3)
    # the mirror field: long parabolic troughs running away toward the coast, their curved ends nearest us
    if ICON:
        trough_fan(cv, 0.30, 0.44, [(-0.08, 0.78), (0.24, 0.85), (0.56, 0.93)], 0.27, tfar=0.70)
    else:
        trough_fan(cv, 0.20, 0.44, [(-0.40, 0.78), (-0.10, 0.84), (0.20, 0.90), (0.50, 0.96)], 0.25, tfar=0.70)

# ===================================================================================== 27 Dragonfly
def dragonfly(cv, x, y, s, tilt=-6):
    """Dragonfly: a lander body on two skids, four arms each with a pair of stacked rotors, a dish on top, the
    radioisotope power unit at the back"""
    P = lambda u, v: tp([(u, v)], x, y, s, tilt)[0]
    for k in (-1, 1):                                                                   # far rotors first
        ax, ay = P(k * 0.42, -0.10)
        thin(cv, line([P(k * 0.18, -0.02), (ax, ay)], s * 0.035), '#8a8e96', sh=0.1)
        for dz in (-0.07, 0.0):
            cv.over('#c8c0b0', blur(ell(ax, ay + dz * s, s * 0.20, s * 0.025), s * 0.01) * 0.55)
            S(cv, ell(ax, ay + dz * s, s * 0.03, s * 0.012), '#5a5e66', bv=0.002, sh=0.1)
    for k in (-1, 1):
        sx0, sy0 = P(k * 0.18, 0.26)
        thin(cv, lines([(P(k * 0.12, 0.10), (sx0, sy0))], s * 0.02), '#8a8e96', sh=0.1)
    thin(cv, line([P(-0.30, 0.27), P(0.30, 0.27)], s * 0.03), '#9aa0a8', sh=0.2)
    body = poly([P(-0.24, -0.06), P(0.24, -0.06), P(0.28, 0.06), P(0.22, 0.14), P(-0.22, 0.14), P(-0.28, 0.06)])
    S(cv, body, hgrad('#f2f2f0', '#9aa0a8', x - s * 0.28, x + s * 0.28), bv=s * 0.04, gl=0.5, sh=0.35, ol=0.6)
    S(cv, poly([P(-0.36, -0.02), P(-0.26, -0.04), P(-0.26, 0.10), P(-0.36, 0.08)]), '#5a5e66', bv=s * 0.02, gl=0.3, sh=0.2)
    dish_(cv, *P(0.04, -0.14), s * 0.09, ang=-20)
    for k in (-1, 1):                                                                   # near rotors
        ax, ay = P(k * 0.48, 0.02)
        thin(cv, line([P(k * 0.22, 0.04), (ax, ay)], s * 0.04), '#9aa0a8', sh=0.15)
        for dz in (-0.08, 0.0):
            cv.over('#e8e0d0', blur(ell(ax, ay + dz * s, s * 0.24, s * 0.03), s * 0.012) * 0.6)
            S(cv, ell(ax, ay + dz * s, s * 0.035, s * 0.015), '#4a4e56', bv=0.002, sh=0.1)


@wonder('transhuman', 'titan', horizon=0.62, people='none')
def hz_dragonfly_titan_rotorcraft(cv):
    """Dragonfly (NASA, APL; selected 27 June 2019, launch 2028, arrival 2034): an eight-rotor nuclear-powered
    rotorcraft lander hopping between sites across the dunes of Titan."""
    hz = 0.62
    cv.fill(vgrad('#c8822a', '#e8b060', 0.0, hz))
    if not ICON:
        cv.over('#e8c88a', ring(1.06, 0.26, 0.16, 0.035, 0.010) * 0.25)
        cv.over('#e8c88a', ell(1.06, 0.26, 0.07) * 0.18)
    cv.over(vgrad('#8a5a2a', '#3a2412', hz, 1.0), band(hz, 1.02))
    for k in range(5 if ICON else 9):                                                  # dune crests
        y = hz + 0.04 + 0.06 * k
        pts = [(x, y + 0.02 * math.sin(x * 9 + k)) for x in np.linspace(XL, XR, 30)]
        cv.over('#b88a4a', line(pts, mw(0.012, 0.005)) * 0.6)
        cv.mul(blur(line([(x, yy + 0.012) for x, yy in pts], 0.012), 0.01), 0.35)
    if not ICON:
        lake = ell(1.04, hz + 0.03, 0.22, 0.025)
        cv.over('#2a1e14', lake)
        cv.add('#ffd890', ell(1.00, hz + 0.028, 0.08, 0.006) * 0.6)
    cv.over('#e8a858', band(hz - 0.10, hz + 0.04) * 0.25)
    dragonfly(cv, 0.50, 0.40 if ICON else 0.40, 0.82 if ICON else 0.62)
    cv.mul(blur(ell(0.50, 0.92 if ICON else 0.88, 0.24, 0.03), 0.02), 0.35)


# ===================================================================================== 28 Neptune Odyssey
def neptune_orbiter(cv, x, y, s, ang=12):
    P = lambda u, v: tp([(u, v)], x, y, s, ang)[0]
    thin(cv, line([P(-0.15, 0.10), P(-0.95, 0.45)], s * 0.012), '#c8ccd2', sh=0)          # magnetometer boom
    for k in (-1, 1):                                                                   # RTGs on short booms
        thin(cv, line([P(0.0, 0.12), P(k * 0.34, 0.30)], s * 0.02), '#9aa0a8', sh=0.1)
        S(cv, rot(rrect(*P(k * 0.34 - 0.05, 0.24), *P(k * 0.34 + 0.05, 0.40), s * 0.02), ang, *P(k * 0.34, 0.32)), '#5a5e66', bv=s * 0.01, gl=0.4, sh=0.2)
    S(cv, rot(rect(*P(-0.14, -0.02), *P(0.14, 0.24)), ang, *P(0, 0.11)), rgrad(*P(-0.05, 0.0), s * 0.3, '#ffd888', '#a87a2a'), bv=s * 0.03, gl=0.8, sh=0.3)
    S(cv, rot(ell(*P(0.0, -0.08), s * 0.36, s * 0.10), ang, *P(0.0, -0.08)), rgrad(*P(-0.1, -0.12), s * 0.4, '#ffffff', '#a8acb4'), bv=s * 0.03, gl=0.7, sh=0.35, ol=0.55)
    thin(cv, line([P(0.0, -0.10), P(0.0, -0.32)], s * 0.015), '#9aa0a8', sh=0)
    S(cv, ell(*P(0.0, -0.33), s * 0.03), '#5a6068', bv=0.002, sh=0.1)


@wonder('transhuman', 'space', people='none', stars=70)
def hz_neptune_odyssey(cv):
    """Neptune Odyssey (a NASA flagship concept for the 2023-2032 decadal survey): an orbiter in a retrograde orbit
    for studying Triton, and an atmospheric probe dropped into Neptune."""
    if ICON:
        K.planet(cv, 0.30, 0.62, 0.46, 'neptune')
        K.planet(cv, 0.84, 0.84, 0.09, 'triton')
        neptune_orbiter(cv, 0.68, 0.34, 0.40)
        return
    K.planet(cv, 0.10, 0.60, 0.58, 'neptune')
    # the probe falling in on a glowing trail
    glowline(cv, [(0.52, 0.30), (0.42, 0.44)], 0.010, '#ff8a3a', strength=0.8, core_a=0.6)
    S(cv, poly([(0.405, 0.455), (0.43, 0.43), (0.445, 0.455)]), '#c8a070', bv=0.004, sh=0.1)
    neptune_orbiter(cv, 0.78, 0.26, 0.34)
    # Triton in the foreground: pinkish ice, dark plume streaks
    tx, ty, tr = 1.06, 0.86, 0.24
    K.planet(cv, tx, ty, tr, 'triton')
    tm = ell(tx, ty, tr)
    cv.over('#e8b8b0', tm * 0.25)
    for (u, v, a) in ((-0.10, -0.14, 30), (0.04, -0.06, 20), (-0.04, 0.04, 35), (0.10, -0.16, 25)):
        cv.over('#4a3a3a', rot(ell(tx + u, ty + v, 0.035, 0.008), a, tx + u, ty + v) * tm * 0.7)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zu', procs=4)
