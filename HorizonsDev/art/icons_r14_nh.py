"""Round 14 "Cavalcade" - thread NH "the Air Harvest" (food from microbes, gas and current): 4 technology icons,
10 building icons, 2 World Wonders and the capstone (icon + splash from one scene each), of
content/r14/staging/NH/_work/art_NH.tsv. Painter r14-art-t1, 2026-12-06.

    python icons_r14_nh.py [ids] --procs 4                                                         -> out/r14_nh/icon
    $env:PAINT_MODE='splash'; python icons_r14_nh.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nh/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, blobm, smoke                # noqa: F401
from icons_r11_ph import glowline                                                # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
CREAM = '#efe4c4'


# ===================================================================================== helpers
def sack_(cv, cx, base, w, h, col='#d8c8a0'):
    """A tied feed sack standing on the ground."""
    m = union(rrect(cx - w / 2, base - h * 0.8, cx + w / 2, base, w * 0.25), poly([(cx - w * 0.3, base - h * 0.78), (cx + w * 0.3, base - h * 0.78), (cx + w * 0.12, base - h), (cx - w * 0.12, base - h)]))
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.25), base - h, base), bv=w * 0.15, gl=0.2, sh=0.4)
    D(cv, rect(cx - w * 0.16, base - h * 0.84, cx + w * 0.16, base - h * 0.78), '#8a6a3a')


def pellets(cv, cx, base, w, h, col='#8a5a2e', n=40):
    """A heap of feed pellets."""
    S(cv, ell(cx, base, w / 2, h) * band(-9, base), darken(col, 0.15), bv=0.01, gl=0.2, sh=0.35)
    rng = cv.rng
    es = []
    for _ in range(n):
        t = rng.random() * 2 - 1
        y = base - h * (1 - t * t) * rng.random()
        es.append((cx + t * w / 2 * 0.9, y, 0.012, 0.008))
    S(cv, ells(es), col, bv=0.004, gl=0.5, sh=0.15, ol=0.45)


def bubbles(cv, x0, x1, y0, y1, n, col='#ffffff', a=0.8):
    rng = cv.rng
    m = Z()
    for _ in range(n):
        x, y, r = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), 0.006 + 0.01 * rng.random()
        m = union(m, ring(x, y, r, r, mw(0.005, 0.002)))
    cv.over(col, m * a)


def vessel(cv, cx, base, w, h, liquid='#a8d870', level=0.75, glass='#e0f0f0', cap='#9aa0a8'):
    """A rounded glass bioreactor: tall rounded body, liquid with bubbles, a steel cap and foot."""
    body = rrect(cx - w / 2, base - h, cx + w / 2, base, w * 0.35)
    S(cv, body, glass, bv=w * 0.2, gl=0.9, sh=0.4, ol=0.55)
    liq = body * band(base - h * level, 9)
    cv.over(vgrad(lighten(liquid, 0.2), darken(liquid, 0.15), base - h * level, base), liq * 0.85)
    cv.glow(liq, liquid, 0.02, 0.3)
    bubbles(cv, cx - w * 0.3, cx + w * 0.3, base - h * level + 0.02, base - 0.03, 6)
    cv.add('#ffffff', rect(cx - w * 0.36, base - h * 0.9, cx - w * 0.26, base - h * 0.1) * body * 0.4)
    S(cv, rrect(cx - w * 0.3, base - h - 0.03, cx + w * 0.3, base - h + 0.01, 0.01), cap, bv=0.006, gl=0.6, sh=0.3)
    S(cv, rect(cx - w * 0.55, base, cx + w * 0.55, base + 0.025), cap, bv=0.004, gl=0.5, sh=0.3)


def lettuce(cv, cx, cy, r, col='#6ac84a'):
    m = union(*[ell(cx + r * 0.45 * math.cos(a), cy + r * 0.25 * math.sin(a), r * 0.55, r * 0.4) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)])
    S(cv, m, rgrad(cx, cy - r * 0.2, r * 1.2, lighten(col, 0.3), darken(col, 0.3)), bv=r * 0.2, gl=0.5, sh=0.3)


def spark(cv, pts, col='#7ad8ff'):
    glowline(cv, pts, mw(0.012, 0.005), col, core='#ffffff', strength=1.0)


def microbe(cv, cx, cy, s, col='#e8e0f0', ang=0.0):
    """A rod-shaped bacterium (a capsule) with a short flagellum."""
    S(cv, rot(rrect(cx - s / 2, cy - s * 0.16, cx + s / 2, cy + s * 0.16, s * 0.16), ang, cx, cy), col, bv=s * 0.08, gl=0.6, sh=0.25, ol=0.5)


# ===================================================================================== technologies
@tech('atomic')
def hz_tech_single_cell_protein(cv):
    """A round microscope field of rod-shaped bacteria; a spoon of pale protein powder beside the lens."""
    cx, cy, r = 0.44, 0.44, 0.32
    S(cv, ell(cx, cy, r + 0.04, r + 0.04), '#5a6068', bv=0.03, gl=0.6, sh=0.45)
    S(cv, ell(cx, cy, r, r), rgrad(cx - 0.08, cy - 0.08, r * 1.3, '#d8c8f0', '#5a3a8a'), bv=0.01, gl=0.3, sh=0.0)
    rng = cv.rng
    for _ in range(16):
        a, rr = rng.random() * 6.283, r * 0.78 * math.sqrt(rng.random())
        microbe(cv, cx + rr * math.cos(a), cy + rr * math.sin(a), 0.09, ('#f4eefc', '#e8d8f8', '#c8b0e8')[_ % 3], rng.random() * 180)
    cv.add('#ffffff', ell(cx - 0.10, cy - 0.12, 0.08, 0.04) * 0.35)
    S(cv, taper([(0.98, 0.98), (0.74, 0.80)], 0.03, 0.02), '#c8ccd4', bv=0.008, gl=0.8, sh=0.35)
    S(cv, ell(0.68, 0.76, 0.10, 0.06), '#c8ccd4', bv=0.015, gl=0.8, sh=0.4)
    S(cv, ell(0.68, 0.745, 0.085, 0.04) * band(-9, 0.765), CREAM, bv=0.01, gl=0.3, sh=0.0)
    specks(cv, ell(0.68, 0.745, 0.08, 0.035), 8, 0.004, '#d8c8a0', 0.8)


@tech('transhuman', field='field')
def hz_tech_gas_fermentation(cv):
    """A water drop splitting into two hydrogen bubbles and one oxygen bubble, above a heap of protein flour."""
    d = union(ell(0.50, 0.42, 0.16, 0.16), poly([(0.36, 0.36), (0.50, 0.12), (0.64, 0.36)]))
    S(cv, d, rgrad(0.45, 0.34, 0.24, '#d8f4ff', '#2a88d8'), bv=0.05, gl=0.9, sh=0.4)
    cv.over('#1a4a8a', poly([(0.50, 0.30), (0.47, 0.42), (0.53, 0.46), (0.50, 0.58)]) * 0.0)
    for (x, y, r, c) in ((0.24, 0.58, 0.075, '#ffffff'), (0.76, 0.58, 0.075, '#ffffff'), (0.50, 0.64, 0.10, '#9ad8ff')):
        S(cv, ell(x, y, r, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.6, '#ffffff', darken(c, 0.25)), bv=r * 0.4, gl=0.9, sh=0.3)
        cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.15) * 0.7)
    thin(cv, lines([((0.40, 0.52), (0.30, 0.56)), ((0.60, 0.52), (0.70, 0.56)), ((0.50, 0.56), (0.50, 0.56))], mw(0.008, 0.003)), '#cfe8ff', sh=0)
    S(cv, ell(0.50, 0.90, 0.34, 0.12) * band(-9, 0.90), vgrad('#f8f0d8', '#c8b890', 0.78, 0.90), bv=0.03, gl=0.3, sh=0.4)
    specks(cv, ell(0.50, 0.88, 0.30, 0.08) * band(-9, 0.89), 20, 0.004, '#b8a880', 0.6)


@tech('transhuman', field='field')
def hz_tech_microbial_electrosynthesis(cv):
    """A dark graphite electrode plate glowing with a thin green film of microbes, a spark touching its edge."""
    cx, cy = 0.46, 0.54
    m = rot(rect(cx - 0.24, cy - 0.32, cx + 0.24, cy + 0.32), -12, cx, cy)
    S(cv, m, vgrad('#4a4a50', '#1a1a1e', cy - 0.32, cy + 0.32), bv=0.02, gl=0.6, sh=0.45)
    tex(cv, m, 0.25, 40)
    film = m * blur((noise(cv.rng, 18, 3) > 0.48).astype(float), 0.006)
    cv.glow(film, '#5aff6a', 0.012, 0.7)
    cv.over('#7aff7a', film * 0.55)
    S(cv, rot(rect(cx - 0.05, cy - 0.44, cx + 0.05, cy - 0.30), -12, cx, cy), '#c8a040', bv=0.008, gl=0.8, sh=0.3)
    spark(cv, [(0.92, 0.14), (0.80, 0.26), (0.86, 0.30), (0.72, 0.42)])


@tech('stellar', field='field')
def hz_tech_electro_agriculture(cv):
    """In total darkness: a tomato plant fed by a flask of clear acetate, wired to a solar panel by a glowing line."""
    cv.fill(vgrad('#06070a', '#0e1014', 0.0, 1.0))
    S(cv, rot(rect(0.06, 0.14, 0.38, 0.32), 20, 0.22, 0.23), '#1e3a8a', bv=0.01, gl=0.8, sh=0.4)
    cv.over('#8ab0ff', rot(lines([((x, 0.14), (x, 0.32)) for x in (0.14, 0.22, 0.30)] + [((0.06, 0.23), (0.38, 0.23))], mw(0.006, 0.002)), 20, 0.22, 0.23) * 0.6)
    spark(cv, [(0.30, 0.34), (0.40, 0.56), (0.62, 0.60), (0.72, 0.70)], '#5ac8ff')
    S(cv, union(ell(0.76, 0.80, 0.12, 0.10), rect(0.72, 0.56, 0.80, 0.72)), '#e8f4ff', bv=0.03, gl=0.9, sh=0.35)
    cv.over('#d8e8f0', ell(0.76, 0.82, 0.10, 0.07) * 0.5)
    S(cv, rect(0.20, 0.82, 0.52, 0.92), '#6a4a30', bv=0.01, gl=0.3, sh=0.4)
    thin(cv, line(bez((0.36, 0.82), (0.30, 0.60), (0.40, 0.36), 12), mw(0.016, 0.006)), '#3a8a3a', sh=0.2)
    for (x, y) in ((0.30, 0.62), (0.42, 0.50), (0.32, 0.44)):
        leaf(cv, x, y, 0.12, '#3aa03a', ang=-35 if x > 0.35 else 35)
    for (x, y, r) in ((0.44, 0.64, 0.055), (0.26, 0.54, 0.05), (0.46, 0.40, 0.045)):
        S(cv, ell(x, y, r, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.6, '#ff8a6a', '#a81a10'), bv=r * 0.4, gl=0.8, sh=0.35)


# ===================================================================================== Atomic buildings
@building('atomic', 'industrial', tod='day', horizon=0.62)
def hz_single_cell_protein_plant(cv):
    """A squat steel fermenter lying on its side, a round sight glass on the bubbling cream broth; a feed sack."""
    m = union(rect(0.18, 0.40, 0.78, 0.76), ell(0.18, 0.58, 0.08, 0.18), ell(0.78, 0.58, 0.08, 0.18))
    thin(cv, lines([((0.26, 0.76), (0.22, 0.86)), ((0.70, 0.76), (0.74, 0.86))], mw(0.03, 0.012)), '#5a5e66', sh=0.3)
    S(cv, m, vgrad('#e8ecf0', '#6a7078', 0.40, 0.76), bv=0.05, gl=0.7, sh=0.45)
    cv.over('#8a9098', lines([((x, 0.41), (x, 0.75)) for x in (0.32, 0.64)], mw(0.008, 0.003)) * m * 0.6)
    S(cv, ell(0.48, 0.56, 0.11, 0.11), '#9aa0a8', bv=0.02, gl=0.7, sh=0.35)
    D(cv, ell(0.48, 0.56, 0.08, 0.08), CREAM, gl=0.6)
    cv.over('#c8b890', ell(0.48, 0.52, 0.08, 0.03) * ell(0.48, 0.56, 0.08, 0.08) * 0.5)
    bubbles(cv, 0.42, 0.54, 0.52, 0.62, 6, '#ffffff', 0.9)
    thin(cv, line([(0.56, 0.40), (0.56, 0.24), (0.86, 0.24)], mw(0.022, 0.008)), '#3a6ab0', sh=0.3)
    sack_(cv, 0.86, 0.90, 0.14, 0.22, '#e0d4b0')


@building('atomic', 'interior')
def hz_mycoprotein_works(cv):
    """A cut block of pale fibrous fungal protein on a board, fine mould threads curling from one edge."""
    S(cv, rect(XL, 0.70, XR, 0.80), '#9a7a52', bv=0.01, gl=0.3, sh=0.4)
    S(cv, rot(rrect(0.10, 0.64, 0.90, 0.78, 0.03), 0, 0.5, 0.7), vgrad('#d8b880', '#a8885a', 0.64, 0.78), bv=0.02, gl=0.4, sh=0.45)
    x0, y0, x1, y1, ex, ey = 0.18, 0.40, 0.62, 0.68, 0.16, -0.12
    S(cv, poly([(x0, y0), (x1, y0), (x1 + ex, y0 + ey), (x0 + ex, y0 + ey)]), '#f6eed8', bv=0.01, gl=0.3, sh=0.3)
    S(cv, poly([(x1, y0), (x1 + ex, y0 + ey), (x1 + ex, y1 + ey), (x1, y1)]), '#d8c8a0', bv=0.01, gl=0.2, sh=0.3)
    face = rect(x0, y0, x1, y1)
    S(cv, face, vgrad('#f2e8cc', '#dcc89c', y0, y1), bv=0.01, gl=0.3, sh=0.35)
    cv.over('#c8b080', lines([((x0 + 0.01, y), (x1 - 0.01, y + 0.01 * math.sin(y * 50))) for y in np.arange(y0 + 0.03, y1, 0.025)], mw(0.006, 0.002)) * face * 0.7)
    fil = [bez3((x0 + 0.02, y0 + 0.05 + k * 0.05), (x0 - 0.06, y0 + 0.02 + k * 0.06), (x0 - 0.08, y0 - 0.06 + k * 0.05), (x0 - 0.02 + k * 0.03, y0 - 0.14 + k * 0.02), 14) for k in range(4)]
    cv.over('#8ac870', lines([(p[i], p[i + 1]) for p in fil for i in range(len(p) - 1)], mw(0.007, 0.0025)) * 0.9)
    S(cv, rot(rect(0.70, 0.62, 0.96, 0.645), -12, 0.83, 0.63), '#d8dce2', bv=0.004, gl=0.9, sh=0.35)
    S(cv, rot(rect(0.88, 0.60, 0.98, 0.655), -12, 0.93, 0.63), '#2a2a2e', bv=0.006, gl=0.5, sh=0.3)


@building('atomic', 'workshop')
def hz_yeast_feed_factory(cv):
    """A wooden trough of brown feed pellets; a glass flask of foaming yeast beside it."""
    S(cv, poly([(0.06, 0.58), (0.66, 0.58), (0.60, 0.86), (0.12, 0.86)]), vgrad('#a8743e', '#6a4422', 0.58, 0.86), bv=0.02, gl=0.3, sh=0.45)
    cv.over('#4a2e16', lines([((0.08, y), (0.64, y)) for y in (0.66, 0.74, 0.82)], mw(0.006, 0.002)) * poly([(0.06, 0.58), (0.66, 0.58), (0.60, 0.86), (0.12, 0.86)]) * 0.6)
    pellets(cv, 0.36, 0.60, 0.58, 0.12, '#8a5a2e', 60)
    cx, base = 0.80, 0.86
    S(cv, union(ell(cx, base - 0.14, 0.14, 0.14), rect(cx - 0.045, base - 0.50, cx + 0.045, base - 0.20)), '#e8f4f4', bv=0.03, gl=0.9, sh=0.4)
    cv.over(vgrad('#f0c870', '#c8862a', base - 0.22, base), ell(cx, base - 0.14, 0.12, 0.12) * band(base - 0.20, 9) * 0.9)
    foam = union(*[ell(cx + dx, base - 0.20 + dy, 0.03, 0.025) for dx, dy in ((-0.06, 0.0), (-0.02, -0.02), (0.02, -0.01), (0.06, 0.0), (0.0, -0.06), (0.01, -0.12), (-0.01, -0.18), (0.0, -0.26), (0.0, -0.32))])
    S(cv, foam, '#fbf6e8', bv=0.01, gl=0.4, sh=0.2)
    cv.add('#ffffff', rect(cx - 0.10, base - 0.22, cx - 0.07, base - 0.06) * 0.35)


@building('atomic', 'lab')
def hz_culture_collection(cv):
    """A frosty steel drawer pulled out of a freezer: a rack of small sealed glass ampoules, cold vapour rising."""
    cv.over(vgrad('#c8d8e4', '#9ab0c0', 0.0, 0.78), band(-1, 0.78))
    S(cv, rect(0.04, 0.10, 0.96, 0.52), vgrad('#d8dee4', '#8a929a', 0.10, 0.52), bv=0.02, gl=0.6, sh=0.4)
    D(cv, rect(0.10, 0.16, 0.90, 0.46), '#3a4048', depth=-1)
    S(cv, poly([(0.06, 0.52), (0.94, 0.52), (1.0, 0.86), (0.0, 0.86)]), vgrad('#b8c4d0', '#7a8692', 0.52, 0.86), bv=0.02, gl=0.6, sh=0.45)
    for j, y in enumerate((0.62, 0.72, 0.82)):
        n = 7 + j
        for i in range(n):
            x = 0.12 + (0.76 + 0.06 * j) * i / (n - 1) - 0.03 * j
            S(cv, rrect(x - 0.022, y - 0.10, x + 0.022, y, 0.02), vgrad('#ffffff', '#b8d8ec', y - 0.10, y), bv=0.008, gl=0.9, sh=0.25)
            S(cv, poly([(x - 0.012, y - 0.10), (x, y - 0.14), (x + 0.012, y - 0.10)]), '#e8f4ff', bv=0.004, gl=0.8, sh=0.1)
            D(cv, rect(x - 0.018, y - 0.05, x + 0.018, y - 0.01), ('#e8c860', '#c86a8a', '#6ab8e8')[(i + j) % 3])
    smoke(cv, 0.30, 0.48, 0.07, n=4, col='#f4fbff', a=0.6, drift=(0.02, -0.06))
    smoke(cv, 0.70, 0.50, 0.07, n=4, col='#f4fbff', a=0.6, drift=(-0.02, -0.06))
    cv.over('#ffffff', specks_m(cv, rect(0.06, 0.52, 0.94, 0.56), 0.004) * 0.7)


def specks_m(cv, m, r):
    rng = cv.rng
    pts = [(0.06 + 0.88 * rng.random(), 0.52 + 0.04 * rng.random()) for _ in range(30)]
    return ells([(x, y, r, r) for x, y in pts]) * m


# ===================================================================================== World Wonders
def fermenter_tower(cv, cx, base, w, h, col='#d8dcd8'):
    """The pressure-cycle fermenter: a very tall pale cylinder with ring galleries, a narrower head and pipe runs."""
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), hgrad(lighten(col, 0.12), darken(col, 0.35), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.6, sh=0.45)
    S(cv, rect(cx - w * 0.32, base - h - h * 0.08, cx + w * 0.32, base - h + 0.004), hgrad(lighten(col, 0.1), darken(col, 0.35), cx - w * 0.3, cx + w * 0.3), bv=w * 0.08, gl=0.6, sh=0.35)
    S(cv, ell(cx, base - h - h * 0.08, w * 0.32, w * 0.08) * band(-9, base - h - h * 0.08 + 0.002), lighten(col, 0.1), bv=0.004, gl=0.5, sh=0.1)
    for f in (0.18, 0.42, 0.66, 0.88):
        y = base - h * f
        S(cv, rect(cx - w * 0.62, y - 0.008, cx + w * 0.62, y + 0.006), '#8a3a2a', bv=0.003, gl=0.3, sh=0.3)
    thin(cv, lines([((cx + w * 0.58, base), (cx + w * 0.58, base - h * 0.9)), ((cx - w * 0.56, base), (cx - w * 0.56, base - h * 0.6))], mw(0.010, 0.004)), '#9a9890', sh=0.2)


def cooling_tower(cv, cx, base, w, h, col='#bab4a8'):
    hw = [w * (0.5 - 0.16 * math.sin(math.pi * t) ** 1.5 * (1 if t > 0.25 else t / 0.25)) for t in np.linspace(0, 1, 20)]
    ys = np.linspace(base, base - h, 20)
    pts = [(cx - a, y) for a, y in zip(hw, ys)] + [(cx + a, y) for a, y in zip(hw[::-1], ys[::-1])]
    S(cv, poly(pts), hgrad(lighten(col, 0.12), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=0.01, gl=0.3, sh=0.35)


@wonder('atomic', 'river', tod='day', horizon=0.62, people='none', clouds=0.6, ground='#7a7a68')
def hz_billingham_protein_plant(cv):
    """ICI's Pruteen plant at Billingham on the Tees (1980): a pressure-cycle fermenter about as tall as a church
    spire, among the pipe racks and cooling towers of the chemical works; methanol bacteria for animal feed."""
    cv.over(vgrad('#9aa0a8', '#c8ccd0', 0.0, 0.62), band(-1, 0.625))
    cv.over(vgrad('#6a8aa0', '#4a6a80', 0.70, 1.0), poly([(XL, 0.86), (XR, 0.80), (XR, 1.02), (XL, 1.02)]))
    if not ICON:
        cooling_tower(cv, -0.14, 0.70, 0.12, 0.22)
        cooling_tower(cv, 1.14, 0.70, 0.12, 0.23)
        smoke(cv, -0.14, 0.46, 0.06, n=4, col='#f4f4f2', a=0.75, drift=(0.04, -0.05))
        smoke(cv, 1.14, 0.45, 0.06, n=4, col='#f4f4f2', a=0.75, drift=(0.04, -0.05))
        S(cv, ell(1.30, 0.70, 0.08, 0.10) * band(-9, 0.70), '#6a6a64', bv=0.01, gl=0.3, sh=0.3)
        thin(cv, lines([((x, 0.70), (x, 0.56)) for x in np.arange(XMIN, -0.20, 0.03)], mw(0.008, 0.003)), '#5a5a54', sh=0.1)
    # pipe racks and low plant
    for (x0, x1, h) in ((0.04, 0.34, 0.10), (0.62, 0.96, 0.12)) if ICON else ((XL, 0.36, 0.10), (0.60, XR, 0.12)):
        S(cv, rect(x0, 0.70 - h, x1, 0.72), '#7a7872', bv=0.006, gl=0.2, sh=0.3)
        thin(cv, lines([((x0, 0.70 - h - 0.02 * k), (x1, 0.70 - h - 0.02 * k)) for k in range(1, 3)], mw(0.008, 0.003)), '#9a4a32', sh=0.2)
    fermenter_tower(cv, 0.50, 0.74, 0.18 if ICON else 0.075, 0.62 if ICON else 0.64)
    smoke(cv, 0.52, 0.06 if ICON else 0.04, 0.06 if ICON else 0.045, n=3, col='#ffffff', a=0.8, drift=(0.05, -0.02))
    S(cv, rect(XL, 0.72, XR, 0.80) if not ICON else rect(0.0, 0.72, 1.0, 0.80), '#8a887e', bv=0.004, gl=0.2, sh=0.2)
    if not ICON:
        S(cv, rect(0.16, 0.42, 0.47, 0.44), '#9a4a32', bv=0.003, gl=0.3, sh=0.3)
        thin(cv, lines([((0.16, 0.39), (0.47, 0.39))] + [((x, 0.39), (x, 0.42)) for x in np.arange(0.16, 0.48, 0.04)] + [((0.18, 0.44), (0.18, 0.72)), ((0.30, 0.44), (0.30, 0.60))], mw(0.008, 0.003)), '#9a4a32', sh=0.2)
        for x in (0.26, 0.34):
            figure(cv, x, 0.42, 0.10, d=1, pose='walk', coat='#e8a020', legs='#2a3a4a', skin=SKINS[1], hat='hardhat')
        S(cv, rect(0.70, 0.66, 0.84, 0.74), '#3a5a8a', bv=0.006, gl=0.4, sh=0.3)
        S(cv, rect(0.84, 0.68, 0.90, 0.74), '#3a5a8a', bv=0.006, gl=0.4, sh=0.3)
        for k in range(3):
            sack_(cv, 0.73 + k * 0.04, 0.66, 0.04, 0.06, '#e8dcc0')


@wonder('information', 'lab', people='none')
def hz_melissa_pilot_plant(cv):
    """ESA's MELiSSA Pilot Plant at the Universitat Autonoma de Barcelona (opened 2009): a loop of linked compartments -
    bacterial reactors glowing orange and clear, a green algae column, a lettuce chamber - feeding a sealed habitat."""
    cv.fill(vgrad('#f4f2ec', '#d8d4cc', 0.0, 0.74))
    cv.over(vgrad('#c8c4bc', '#9a968e', 0.74, 1.0), band(0.74, 1.02))
    if ICON:
        cx, cy, R = 0.50, 0.56, 0.30
        cv.over('#9aa0a8', ring(cx, cy, R, R * 0.55, 0.022))
        S(cv, rrect(cx - 0.11, cy - 0.06, cx + 0.11, cy + 0.08, 0.02), '#e8ecf0', bv=0.012, gl=0.6, sh=0.4)
        D(cv, ell(cx, cy + 0.01, 0.04, 0.03), '#2a3a4a', gl=0.8)
        for i, (liq, a) in enumerate((('#f0a040', 200), ('#c8e8f0', 250), ('#3aa84a', 300), ('#a83a5a', 340), ('#e8e8e0', 150))):
            x, y = cx + R * math.cos(math.radians(a)), cy + R * 0.55 * math.sin(math.radians(a))
            if i == 2:
                vessel(cv, x, y + 0.12, 0.13, 0.24, liquid='#2a9a3a', level=0.9)
                lettuce(cv, x, y - 0.02, 0.04)
            else:
                vessel(cv, x, y + 0.10, 0.10, 0.20, liquid=liq)
        return
    xs = [(-0.16, '#f0a040'), (0.04, '#a83a5a'), (0.22, '#d8eef4'), (0.42, '#2a9a3a')]
    for x, liq in xs:
        vessel(cv, x, 0.74, 0.14, 0.52, liquid=liq, level=0.8)
    thin(cv, line([(-0.16, 0.20), (-0.16, 0.14), (0.86, 0.14), (0.86, 0.30)], mw(0.012, 0.004)), '#9aa0a8', sh=0.2)
    thin(cv, lines([((x, 0.14), (x, 0.20)) for x, _ in xs], mw(0.012, 0.004)), '#9aa0a8', sh=0.2)
    S(cv, rect(0.58, 0.30, 0.92, 0.74), '#e8ecf0', bv=0.01, gl=0.5, sh=0.4)
    D(cv, rect(0.60, 0.34, 0.90, 0.70), '#203024')
    cv.glow(rect(0.60, 0.32, 0.90, 0.35), '#ffe8f0', 0.02, 0.8)
    for y in (0.46, 0.60):
        S(cv, rect(0.61, y, 0.89, y + 0.02), '#c8ccd0', bv=0.003, gl=0.5, sh=0.2)
        for x in np.arange(0.64, 0.88, 0.06):
            lettuce(cv, x, y - 0.02, 0.026)
    S(cv, rrect(0.98, 0.52, 1.16, 0.74, 0.03), '#d8dce2', bv=0.01, gl=0.6, sh=0.4)
    D(cv, ell(1.07, 0.62, 0.04, 0.04), '#2a3a4a', gl=0.8)
    thin(cv, line([(0.92, 0.60), (0.98, 0.60)], mw(0.012, 0.004)), '#9aa0a8', sh=0.2)
    S(cv, rect(-0.26, 0.36, -0.20, 0.50), '#2a2e36', bv=0.004, gl=0.4, sh=0.3)
    for i, x in enumerate((0.50, 1.20)):
        figure(cv, x, 0.96, 0.34, d=-1 if i else 1, pose='point' if i else 'stand', coat='#f6f6f2', robe='#f6f6f2', skin=SKINS[i + 1], hat='hair')
    S(cv, rect(1.16, 0.40, 1.26, 0.56), '#2a2e36', bv=0.006, gl=0.4, sh=0.3)
    cv.glow(rect(1.17, 0.41, 1.25, 0.55), '#5af0a0', 0.01, 0.6)


# ===================================================================================== Transhuman buildings
@building('transhuman', 'industrial', tod='day', horizon=0.60, clouds=0.2)
def hz_gas_fermentation_plant(cv):
    """A row of rounded glass tanks of pale green broth, piped to a white electrolyser box."""
    S(cv, rect(0.04, 0.40, 0.30, 0.82), '#f4f6f8', bv=0.012, gl=0.5, sh=0.45)
    cv.over('#8a9aa8', lines([((0.08, y), (0.26, y)) for y in np.arange(0.48, 0.80, 0.05)], mw(0.006, 0.002)) * 0.7)
    D(cv, rect(0.10, 0.44, 0.24, 0.47), '#3ab0e8')
    thin(cv, line([(0.30, 0.50), (0.94, 0.50)], mw(0.016, 0.006)), '#9aa0a8', sh=0.3)
    for x in (0.42, 0.60, 0.78):
        thin(cv, line([(x, 0.50), (x, 0.56)], mw(0.014, 0.005)), '#9aa0a8', sh=0.2)
        vessel(cv, x, 0.84, 0.15, 0.28, liquid='#b8e890', level=0.82)


@building('transhuman', 'industrial', tod='day', horizon=0.62, clouds=0.2)
def hz_hydrogen_bacteria_farm(cv):
    """A squat white fermenter, a tall hydrogen gas bottle beside it, a sack of pale protein flour."""
    S(cv, union(rect(0.18, 0.40, 0.62, 0.84), ell(0.40, 0.40, 0.22, 0.07)), hgrad('#ffffff', '#a8b0b8', 0.18, 0.62), bv=0.04, gl=0.7, sh=0.45)
    S(cv, ell(0.40, 0.40, 0.22, 0.07), '#f4f6f8', bv=0.01, gl=0.6, sh=0.1)
    D(cv, rect(0.18, 0.56, 0.62, 0.60), '#f0d060')
    D(cv, ell(0.40, 0.70, 0.06, 0.06), '#d8e8c8', gl=0.7)
    S(cv, union(rect(0.70, 0.30, 0.82, 0.86), ell(0.76, 0.30, 0.06, 0.06)), hgrad('#7ab0e8', '#2a5a9a', 0.70, 0.82), bv=0.03, gl=0.7, sh=0.4)
    S(cv, rect(0.74, 0.18, 0.78, 0.26), '#c8ccd4', bv=0.006, gl=0.8, sh=0.2)
    thin(cv, line([(0.76, 0.20), (0.68, 0.16), (0.62, 0.40)], mw(0.01, 0.004)), '#2a2a2e', sh=0.1)
    sack_(cv, 0.86, 0.92, 0.14, 0.20, '#f4ecd0')


@building('transhuman', 'industrial', tod='day', horizon=0.62, clouds=0.1)
def hz_flue_gas_feed_plant(cv):
    """A factory chimney whose gas is led down into a green fermenting tank; feed pellets heaped below."""
    S(cv, poly([(0.14, 0.86), (0.18, 0.12), (0.26, 0.12), (0.30, 0.86)]), vgrad('#a8a49c', '#6a665e', 0.12, 0.86), bv=0.02, gl=0.4, sh=0.45)
    D(cv, rect(0.18, 0.16, 0.26, 0.19), '#c8402a')
    smoke_path = bez3((0.22, 0.10), (0.40, -0.04), (0.62, 0.10), (0.62, 0.34), 30)
    for i, p in enumerate(smoke_path[::3]):
        cv.over('#c8ccc8', ell(p[0], p[1], 0.04 + 0.005 * i, 0.035 + 0.004 * i, soft=3.0) * 0.7)
    thin(cv, line([(0.30, 0.56), (0.48, 0.56)], mw(0.022, 0.008)), '#8a8e96', sh=0.3)
    vessel(cv, 0.64, 0.80, 0.30, 0.44, liquid='#5ab84a', level=0.8, glass='#d8ecd8')
    pellets(cv, 0.80, 0.92, 0.26, 0.08, '#8a5a2e', 40)


@building('transhuman', 'hall')
def hz_electrosynthesis_cell_hall(cv):
    """Rows of black electrode plates standing in shallow green-lit tanks, receding down a long hall."""
    cv.fill(vgrad('#1e2632', '#0c1014', 0.0, 1.0))
    for k in range(4):
        y = 0.06 + k * 0.03
        cv.glow(rect(0.20 + k * 0.04, y, 0.80 - k * 0.04, y + 0.006), '#7ad8ff', 0.01, 0.5)
    # three rows of shallow tanks, far to near; black electrode plates standing in green-lit liquid
    for (y, h, x0, x1, n, ph) in ((0.40, 0.12, 0.22, 0.78, 7, 0.045), (0.60, 0.17, 0.12, 0.88, 6, 0.07), (0.86, 0.24, 0.02, 0.98, 5, 0.11)):
        for x in np.linspace(x0 + 0.04, x1 - 0.04, n):
            S(cv, rect(x - ph / 2, y - h, x + ph / 2, y), vgrad('#3a3e44', '#0e0f12', y - h, y), bv=0.003, gl=0.7, sh=0.3, ol=0.5)
        tank = rect(x0, y - h * 0.30, x1, y + h * 0.12)
        cv.glow(tank, '#4aff6a', 0.03, 0.5)
        S(cv, tank, vgrad('#3a9a4a', '#145a24', y - h * 0.3, y + h * 0.12), bv=0.006, gl=0.6, sh=0.35)
        cv.over('#0e1014', lines([((x, y - h * 0.30), (x, y - h * 0.05)) for x in np.linspace(x0 + 0.04, x1 - 0.04, n)], ph) * 0.55)
        thin(cv, line([(x0, y - h - 0.01), (x1, y - h - 0.01)], mw(0.008, 0.003)), '#c8a040', sh=0.1)

@building('stellar', 'industrial', tod='day', horizon=0.62, clouds=0.1)
def hz_acetate_plant(cv):
    """Two boxy electrolysers joined by a pipe; a clear stream of acetate pouring into a vat."""
    for (x0, x1) in ((0.06, 0.34), (0.40, 0.68)):
        S(cv, rect(x0, 0.36, x1, 0.80), vgrad('#ffffff', '#c8ccd4', 0.36, 0.80), bv=0.012, gl=0.5, sh=0.45)
        cv.over('#9aa4ae', lines([((x0 + 0.03, y), (x1 - 0.03, y)) for y in np.arange(0.44, 0.78, 0.05)], mw(0.006, 0.002)) * 0.7)
        D(cv, rect(x0 + 0.04, 0.40, x0 + 0.12, 0.43), '#5ac8ff')
    thin(cv, line([(0.34, 0.46), (0.40, 0.46)], mw(0.022, 0.008)), '#9aa0a8', sh=0.3)
    thin(cv, line([(0.68, 0.46), (0.80, 0.46), (0.80, 0.52)], mw(0.022, 0.008)), '#9aa0a8', sh=0.3)
    cv.over('#fff4d8', blur(rect(0.792, 0.52, 0.808, 0.70), 0.004) * 0.85)
    cv.add('#ffffff', rect(0.796, 0.52, 0.800, 0.70) * 0.6)
    S(cv, union(rect(0.70, 0.68, 0.92, 0.86), ell(0.81, 0.68, 0.11, 0.025)), vgrad('#a8b0b8', '#5a6068', 0.66, 0.86), bv=0.02, gl=0.6, sh=0.45)
    D(cv, ell(0.81, 0.685, 0.095, 0.018), '#f0d8a0', gl=0.8)


@building('stellar', 'hall')
def hz_dark_farm(cv):
    """Stacked racks of lettuces in a pitch-dark hall, lit only by thin glowing feed tubes."""
    cv.fill(vgrad('#050608', '#0a0c10', 0.0, 1.0))
    for (x0, x1) in ((0.06, 0.46), (0.54, 0.94)):
        thin(cv, lines([((x0, 0.10), (x0, 0.92)), ((x1, 0.10), (x1, 0.92))], mw(0.014, 0.005)), '#3a3e44', sh=0.1)
        for y in (0.30, 0.54, 0.78):
            S(cv, rect(x0, y, x1, y + 0.03), '#2a2e34', bv=0.004, gl=0.3, sh=0.2)
            glowline(cv, [(x0 + 0.01, y + 0.012), (x1 - 0.01, y + 0.012)], mw(0.008, 0.003), '#ffb040', core='#fff0c0', strength=0.9)
            for x in np.arange(x0 + 0.05, x1 - 0.02, 0.09):
                lettuce(cv, x, y - 0.035, 0.04, '#5ab83a')
            cv.add('#ffb040', blur(rect(x0, y - 0.08, x1, y), 0.02) * 0.18)


# ===================================================================================== capstone
def imf_seal(cv, cx, cy, r):
    """The institute's seal: a fermenter flask, a wheat ear and a coiled microbe on a deep green field."""
    S(cv, ell(cx, cy, r, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.5, '#2a7a3a', '#0e3a1a'), bv=r * 0.1, gl=0.5, sh=0.4, ol=0.6)
    D(cv, ring(cx, cy, r * 0.88, r * 0.88, r * 0.05), '#e8c050')
    fl = union(ell(cx, cy + r * 0.22, r * 0.30, r * 0.28), rect(cx - r * 0.09, cy - r * 0.40, cx + r * 0.09, cy + r * 0.05))
    S(cv, fl, '#f4fbff', bv=r * 0.06, gl=0.8, sh=0.3)
    cv.over('#b8e890', ell(cx, cy + r * 0.24, r * 0.26, r * 0.22) * band(cy + r * 0.12, 9) * 0.9)
    stalk = [(cx - r * 0.58, cy + r * 0.50), (cx - r * 0.50, cy - r * 0.10), (cx - r * 0.44, cy - r * 0.56)]
    thin(cv, line(stalk, max(r * 0.05, mw(0.008, 0.003))), '#e8c050', sh=0.1)
    S(cv, union(*[rot(ell(cx - r * 0.47 + (k % 2) * r * 0.10 - r * 0.05, cy - r * 0.40 + (k // 2) * r * 0.16, r * 0.06, r * 0.10), 25 if k % 2 else -25,
                      cx - r * 0.47 + (k % 2) * r * 0.10 - r * 0.05, cy - r * 0.40 + (k // 2) * r * 0.16) for k in range(6)]), '#f0c850', bv=r * 0.03, gl=0.6, sh=0.2)
    coil = [(cx + r * (0.50 + 0.12 * math.cos(t)), cy - r * 0.30 + r * 0.12 * math.sin(t) + t * r * 0.06) for t in np.linspace(0, 4 * math.pi, 40)]
    S(cv, line(coil, max(r * 0.07, mw(0.01, 0.004))), '#f4f4f0', bv=r * 0.02, gl=0.6, sh=0.2)


@wonder('transhuman', 'lab', national=True, people='none')
def hz_capstone_air_harvest(cv):
    """The Institute of Microbial Food: a long laboratory hall of glass pilot fermenters in pale greens and yellows, its
    seal on the end wall; in the splash, frosty sample freezers, researchers sampling, a window onto the city."""
    cv.fill(vgrad('#f2f4f0', '#d0d4cc', 0.0, 0.76))
    cv.over(vgrad('#b8bcb4', '#8a8e86', 0.76, 1.0), band(0.76, 1.02))
    imf_seal(cv, 0.50, 0.30, 0.17 if ICON else 0.13)
    xs = (0.14, 0.86) if ICON else (-0.20, -0.04, 0.14, 0.86, 1.04, 1.20)
    for i, x in enumerate(xs):
        vessel(cv, x, 0.84, 0.15, 0.42 if ICON else 0.40, liquid=('#b8e890', '#e8e070', '#a8d8a0')[i % 3], level=0.8)
    if ICON:
        S(cv, rect(0.30, 0.62, 0.70, 0.86), '#e8ecf0', bv=0.01, gl=0.5, sh=0.4)
        for k in range(3):
            D(cv, rect(0.33 + k * 0.125, 0.66, 0.42 + k * 0.125, 0.82), '#c8dce8', gl=0.7)
        return
    S(cv, rect(0.30, 0.52, 0.70, 0.86), '#e8ecf0', bv=0.01, gl=0.5, sh=0.4)
    for k in range(3):
        D(cv, rect(0.33 + k * 0.125, 0.56, 0.42 + k * 0.125, 0.82), '#c8dce8', gl=0.7)
        cv.over('#ffffff', specks_m(cv, rect(0.33 + k * 0.125, 0.56, 0.42 + k * 0.125, 0.60), 0.004) * 0.0)
    S(cv, rect(-0.24, 0.04, 0.06, 0.40), '#5a6068', bv=0.008, gl=0.4, sh=0.3)
    cv.over(vgrad('#8ab8e0', '#dce8f0', 0.05, 0.39), rect(-0.23, 0.05, 0.05, 0.39))
    cv.over('#7a8a9e', union(*[rect(x, 0.39 - h, x + 0.03, 0.39) for x, h in ((-0.22, 0.10), (-0.18, 0.18), (-0.14, 0.08), (-0.10, 0.22), (-0.05, 0.12), (-0.01, 0.16), (0.02, 0.07))]))
    thin(cv, lines([((-0.09, 0.05), (-0.09, 0.39)), ((-0.23, 0.22), (0.05, 0.22))], mw(0.01, 0.004)), '#5a6068', sh=0.1)
    for i, x in enumerate((0.04, 0.96)):
        figure(cv, x, 0.96, 0.32, d=1 if i == 0 else -1, pose='hold', coat='#f6f6f2', robe='#f6f6f2', skin=SKINS[i * 2], hat='hair')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nh', procs=4)
