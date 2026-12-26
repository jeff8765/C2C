"""Round 14 "Cavalcade" - thread JN "The Field Note" (anthropology and ethnography): 4 technology icons (no seal,
decision 33), 10 building icons, 2 World Wonders and the capstone (icon + splash from ONE scene each) of
staging/JN/_work/art_JN.tsv. Painter r14-art-w1, 2026-12-06.

Living peoples with respect: buildings, cases, notebooks and landscape; no sacred objects, no persons as exhibits;
carved poles and the plank-house front carry plain carved bands and a generic formline design, no crest figures.

    python icons_r14_jn.py [ids] --procs 4                                                         -> out/r14_jn/icon
    $env:PAINT_MODE='splash'; python icons_r14_jn.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jn/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve                                         # noqa: F401
from icons_r8_threads_a import busts                                             # noqa: F401
from icons_r11_wm import figure, palm_tree, blobm, tex, basket                   # noqa: F401
from icons_r11_pa import rarch                                                   # noqa: F401
from icons_r14_zr import green_lamp, lunette                                     # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
CEDAR = '#9a5a34'
DARKWOOD = '#4a2e1c'


# ===================================================================================== helpers
def notebook(cv, cx, cy, w, h, cover='#6a4428', page='#f4ecd4', ink='#5a3a22', ang=0, sketch=True):
    """An open field notebook seen from above: two ruled pages of handwriting, a small ink sketch on the right page."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    S(cv, R_(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.03)), cover, bv=w * 0.03, gl=0.3, sh=0.45, ol=0.55)
    for k in (-1, 1):
        pg = poly([(cx, cy - h * 0.42), (cx + k * w * 0.46, cy - h * 0.46), (cx + k * w * 0.46, cy + h * 0.43), (cx, cy + h * 0.46)])
        S(cv, R_(pg), vgrad(lighten(page, 0.04), darken(page, 0.08), cy - h / 2, cy + h / 2), bv=w * 0.015, gl=0.2, sh=0.2, ol=0.4)
    rows = [((cx - w * 0.40, cy - h * 0.30 + i * h * 0.09), (cx - w * (0.06 + 0.08 * ((i * 5) % 3) / 2), cy - h * 0.30 + i * h * 0.09)) for i in range(8)]
    rows += [((cx + w * 0.06, cy + h * 0.12 + i * h * 0.09), (cx + w * (0.40 - 0.1 * (i % 2)), cy + h * 0.12 + i * h * 0.09)) for i in range(4)]
    cv.over(ink, R_(lines(rows, mw(0.008, 0.0025))) * 0.6)
    if sketch:                                                           # a carved canoe prow, sketched in ink
        px, py = cx + w * 0.22, cy - h * 0.12
        prow = [(px - w * 0.16, py + h * 0.10), (px + w * 0.06, py + h * 0.10), (px + w * 0.14, py - h * 0.04), (px + w * 0.12, py - h * 0.20), (px + w * 0.05, py - h * 0.18)]
        cv.over(ink, R_(union(line(prow, mw(0.012, 0.004)), line([(px - w * 0.16, py + h * 0.04), (px + w * 0.08, py + h * 0.04)], mw(0.008, 0.003)),
                              ring(px + w * 0.08, py - h * 0.08, w * 0.025, w * 0.025, mw(0.008, 0.003)))) * 0.85)


def pencil(cv, x0, y0, x1, y1, w=0.03, col='#e8b030'):
    S(cv, line([(x0, y0), (x1, y1)], w), col, bv=w * 0.3, gl=0.5, sh=0.4, ol=0.5)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    tip = (x1 + ux * w * 1.6, y1 + uy * w * 1.6)
    S(cv, poly([(x1 - uy * w / 2, y1 + ux * w / 2), tip, (x1 + uy * w / 2, y1 - ux * w / 2)]), '#e8c8a0', bv=0.004, gl=0.2, sh=0.0)
    cv.over('#2a2a2a', ell(tip[0] - ux * w * 0.3, tip[1] - uy * w * 0.3, w * 0.2, w * 0.2))


def tent(cv, cx, base, w, h, col='#f2ecdc', pole='#7a5a34', open_=True):
    S(cv, poly([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)]), vgrad(lighten(col, 0.05), darken(col, 0.18), base - h, base), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(cx, base - h), (cx + w / 2, base), (cx + w * 0.62, base - h * 0.06)]), darken(col, 0.25), bv=0.006, gl=0.1, sh=0.2)
    if open_:
        D(cv, poly([(cx - w * 0.14, base), (cx, base - h * 0.72), (cx + w * 0.14, base)]), '#4a3e30', depth=-1)
    thin(cv, line([(cx, base - h), (cx, base - h - h * 0.12)], mw(0.012, 0.004)), pole, sh=0.0)


def thatch_hut(cv, cx, base, w, h, wall='#c8a868', roof='#8a6a2a', stilts=0.0):
    b = base - stilts
    if stilts:
        for x in (cx - w * 0.4, cx, cx + w * 0.4):
            S(cv, rect(x - w * 0.025, b, x + w * 0.025, base), '#5a3a22', bv=0.003, sh=0.3)
    S(cv, rect(cx - w * 0.42, b - h * 0.45, cx + w * 0.42, b), vgrad(lighten(wall, 0.1), darken(wall, 0.15), b - h * 0.45, b), bv=0.006, gl=0.2, sh=0.35)
    cv.over(darken(wall, 0.3), lines([((x, b - h * 0.45), (x, b)) for x in np.arange(cx - w * 0.40, cx + w * 0.42, w * 0.06)], mw(0.006, 0.002)) * 0.5)
    m = poly([(cx - w * 0.58, b - h * 0.40), (cx, b - h), (cx + w * 0.58, b - h * 0.40)])
    S(cv, m, vgrad(lighten(roof, 0.2), darken(roof, 0.2), b - h, b - h * 0.4), bv=0.008, gl=0.2, sh=0.35)
    cv.over(darken(roof, 0.35), lines([((cx, b - h), (cx + t * w * 0.58, b - h * 0.40)) for t in np.linspace(-0.95, 0.95, 11)], mw(0.006, 0.002)) * m * 0.5)
    D(cv, rect(cx - w * 0.08, b - h * 0.32, cx + w * 0.08, b), '#3a2a1c', depth=-1)


def folding_table(cv, cx, base, w, h, top='#8a6a3a'):
    for k in (-1, 1):
        thin(cv, line([(cx + k * w * 0.4, base), (cx - k * w * 0.3, base - h)], mw(0.012, 0.004)), '#5a3a22', sh=0.1)
    S(cv, rect(cx - w / 2, base - h - h * 0.12, cx + w / 2, base - h), top, bv=0.004, gl=0.3, sh=0.3)


def mask_face(cv, cx, cy, s, wood=CEDAR, black='#1e1a18', red='#b8281e'):
    """A carved wooden face mask: an oval of cedar, black brows, painted eyes, red lips."""
    S(cv, ell(cx, cy, s * 0.36, s * 0.48), rgrad(cx - s * 0.1, cy - s * 0.15, s * 0.6, lighten(wood, 0.2), darken(wood, 0.2)), bv=s * 0.08, gl=0.4, sh=0.4, ol=0.55)
    for k in (-1, 1):
        S(cv, curve([(cx + k * s * 0.05, cy - s * 0.14), (cx + k * s * 0.16, cy - s * 0.22), (cx + k * s * 0.28, cy - s * 0.14)], s * 0.07), black, bv=s * 0.02, gl=0.2, sh=0.0, ol=0.2)
        S(cv, ell(cx + k * s * 0.16, cy - s * 0.04, s * 0.09, s * 0.06), '#f2ead6', bv=s * 0.02, gl=0.3, sh=0.0, ol=0.4)
        cv.over(black, ell(cx + k * s * 0.16, cy - s * 0.04, s * 0.04, s * 0.045))
    S(cv, poly([(cx, cy - s * 0.04), (cx - s * 0.06, cy + s * 0.14), (cx + s * 0.06, cy + s * 0.14)]), darken(wood, 0.1), bv=s * 0.02, gl=0.3, sh=0.2)
    S(cv, ell(cx, cy + s * 0.27, s * 0.13, s * 0.05), red, bv=s * 0.02, gl=0.4, sh=0.0, ol=0.4)


def carved_mask(cv, cx, cy, s, wood=CEDAR, black='#1e1a18', red='#a8281e'):
    """A carved wooden mask in museum light: flat oval face, hollow almond eyes, a nose ridge, painted bands."""
    face = ell(cx, cy, s * 0.30, s * 0.42)
    S(cv, ell(cx + s * 0.03, cy + s * 0.02, s * 0.30, s * 0.42), darken(wood, 0.45), bv=s * 0.02, gl=0.2, sh=0.5)
    S(cv, face, rgrad(cx - s * 0.08, cy - s * 0.12, s * 0.55, lighten(wood, 0.25), darken(wood, 0.25)), bv=s * 0.06, gl=0.5, sh=0.45, ol=0.6)
    cv.over(black, face * band(cy - s * 0.26, cy - s * 0.17) * 0.9)
    for k in (-1, 1):
        eye = rot(ell(cx + k * s * 0.12, cy - s * 0.06, s * 0.08, s * 0.035), -12 * k, cx + k * s * 0.12, cy - s * 0.06)
        D(cv, eye, '#2a1a12', depth=-1)
        cv.over(red, rot(ell(cx + k * s * 0.15, cy + s * 0.12, s * 0.07, s * 0.022), 20 * k, cx + k * s * 0.15, cy + s * 0.12) * 0.85)
    S(cv, poly([(cx - s * 0.025, cy - s * 0.14), (cx + s * 0.025, cy - s * 0.14), (cx + s * 0.05, cy + s * 0.10), (cx - s * 0.05, cy + s * 0.10)]), lighten(wood, 0.08), bv=s * 0.02, gl=0.5, sh=0.3)
    D(cv, ell(cx, cy + s * 0.24, s * 0.06, s * 0.025), '#2a1a12', depth=-1)
    cv.over(darken(wood, 0.35), arc(cx, cy, s * 0.26, s * 0.38, 20, 160, mw(0.008, 0.003)) * 0.5)


def glove(cv, x, y, s, d, col='#f4f2ec', to=None):
    """A white cotton museum glove holding an object's rim at x, y from side d; the sleeve runs to a lower corner."""
    S(cv, line([to or (x + d * s * 3.2, y + s * 1.2), (x + d * s * 0.35, y + s * 0.1)], s * 0.62), '#3a4a6a', bv=s * 0.12, gl=0.3, sh=0.4)
    S(cv, ell(x + d * s * 0.22, y + s * 0.18, s * 0.32, s * 0.38), col, bv=s * 0.1, gl=0.4, sh=0.4, ol=0.55)
    for k in range(4):
        fy = y - s * 0.22 + s * 0.17 * k
        S(cv, rrect(x - d * s * 0.02 - s * 0.14, fy - s * 0.065, x - d * s * 0.02 + s * 0.14, fy + s * 0.065, s * 0.06), col, bv=s * 0.05, gl=0.4, sh=0.3, ol=0.5)


def hand_from(cv, x, y, s, d=1, ang=0, skin='#c8926a', sleeve='#3a4a6a'):
    """A hand reaching in from the side d (-1 left edge, +1 right edge) to a grip point x, y."""
    a = math.radians(ang)
    ex, ey = x - d * math.cos(a) * s * 1.4, y + math.sin(a) * s * 1.4
    S(cv, line([(ex - d * s * 0.6, ey + s * 0.1), (ex, ey)], s * 0.42), sleeve, bv=s * 0.1, gl=0.3, sh=0.3)
    S(cv, line([(ex, ey), (x, y)], s * 0.26), skin, bv=s * 0.08, gl=0.3, sh=0.3)
    S(cv, ell(x, y, s * 0.22, s * 0.18), skin, bv=s * 0.06, gl=0.3, sh=0.3)


def crate(cv, cx, base, w, h, col='#d8b06a', open_=False, straw=False):
    m = rect(cx - w / 2, base - h, cx + w / 2, base)
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.15), base - h, base), bv=0.006, gl=0.3, sh=0.4)
    cv.over(darken(col, 0.3), lines([((cx - w / 2, base - h * t), (cx + w / 2, base - h * t)) for t in (0.34, 0.67)], mw(0.008, 0.003)) * m * 0.6)
    D(cv, union(line([(cx - w / 2 + w * 0.05, base - h * 0.05), (cx + w / 2 - w * 0.05, base - h * 0.95)], mw(0.02, 0.007)),
                rect(cx - w / 2, base - h, cx - w / 2 + w * 0.06, base), rect(cx + w / 2 - w * 0.06, base - h, cx + w / 2, base)), darken(col, 0.12))
    if straw:
        cv.over('#e8cc70', blobm(cx, base - h, w * 0.46, h * 0.12, cv.rng, 0.3, 11) * 0.95)
        cv.over('#b8962a', lines([((cx - w * 0.4 + w * 0.08 * k, base - h - h * 0.08), (cx - w * 0.36 + w * 0.08 * k, base - h + h * 0.06)) for k in range(10)], mw(0.006, 0.002)) * 0.7)


def card_drawer(cv, cx, cy, w, h, wood='#c89a4a', tabs=('#c83a2a', '#3a7ac8', '#3a9a4a', '#e8b030')):
    """A library card drawer pulled out towards us, slips standing in it with coloured tabs."""
    back = (cx - w * 0.36, cy - h * 0.45, cx + w * 0.36)
    box = poly([(cx - w / 2, cy + h * 0.10), (back[0], back[1]), (back[2], back[1]), (cx + w / 2, cy + h * 0.10)])
    S(cv, box, darken(wood, 0.35), bv=0.004, gl=0.1, sh=0.4)
    n = 9
    for i in range(n):
        t = i / (n - 1)
        y = back[1] + (cy + h * 0.06 - back[1]) * t
        hw = w * (0.34 + 0.15 * t)
        S(cv, rect(cx - hw, y - h * 0.10, cx + hw, y), '#f8f4ea', bv=0.002, gl=0.2, sh=0.25, ol=0.4)
        tx = cx - hw + (2 * hw) * (0.15 + 0.23 * (i % 4))
        S(cv, rect(tx, y - h * 0.15, tx + w * 0.10, y - h * 0.08), tabs[i % len(tabs)], bv=0.002, gl=0.3, sh=0.1, ol=0.35)
    front = rect(cx - w / 2, cy + h * 0.06, cx + w / 2, cy + h * 0.45)
    S(cv, front, vgrad(lighten(wood, 0.15), darken(wood, 0.15), cy, cy + h * 0.45), bv=0.01, gl=0.4, sh=0.45)
    S(cv, rrect(cx - w * 0.10, cy + h * 0.22, cx + w * 0.10, cy + h * 0.32, 0.006), BRASS, bv=0.004, gl=0.7, sh=0.2)
    D(cv, rect(cx - w * 0.06, cy + h * 0.15, cx + w * 0.06, cy + h * 0.20), '#f4f0e6')


def world_map(cv, x0, y0, x1, y1, sea='#5a8ab8', land='#d8c890'):
    m = rect(x0, y0, x1, y1)
    S(cv, m, sea, bv=0.004, gl=0.2, sh=0.3)
    W, H = x1 - x0, y1 - y0
    P = lambda u, v: (x0 + u * W, y0 + v * H)
    conts = [[P(0.08, 0.25), P(0.28, 0.18), P(0.30, 0.40), P(0.22, 0.48), P(0.12, 0.40)], [P(0.22, 0.52), P(0.30, 0.55), P(0.28, 0.85), P(0.22, 0.80)],
             [P(0.44, 0.20), P(0.56, 0.16), P(0.54, 0.34), P(0.44, 0.34)], [P(0.46, 0.40), P(0.58, 0.40), P(0.56, 0.74), P(0.48, 0.66)],
             [P(0.58, 0.16), P(0.90, 0.18), P(0.86, 0.44), P(0.68, 0.42), P(0.60, 0.30)], [P(0.78, 0.62), P(0.90, 0.62), P(0.88, 0.76), P(0.78, 0.74)]]
    cv.over(land, union(*[blob(c) for c in conts]) * m)
    cv.over('#ffffff', lines([((x0, y0 + H * t), (x1, y0 + H * t)) for t in (0.33, 0.66)] + [((x0 + W * t, y0), (x0 + W * t, y1)) for t in (0.25, 0.5, 0.75)], mw(0.004, 0.0015)) * m * 0.3)


def glass_case(cv, x0, y0, x1, y1, frame=DARKWOOD, inner='#5a4030', shelves=2):
    """A tall wooden museum case: dark frame, glass front with reflections, shelves; returns the inside box."""
    S(cv, rect(x0, y0, x1, y1), frame, bv=0.008, gl=0.3, sh=0.45)
    ins = rect(x0 + (x1 - x0) * 0.06, y0 + (y1 - y0) * 0.04, x1 - (x1 - x0) * 0.06, y1 - (y1 - y0) * 0.10)
    cv.over(vgrad(lighten(inner, 0.25), darken(inner, 0.1), y0, y1), ins)
    for k in range(1, shelves + 1):
        y = y0 + (y1 - y0) * (0.04 + 0.86 * k / (shelves + 1))
        D(cv, rect(x0 + (x1 - x0) * 0.06, y - 0.004, x1 - (x1 - x0) * 0.06, y + 0.004), darken(frame, 0.1))
    return (x0 + (x1 - x0) * 0.06, y0 + (y1 - y0) * 0.04, x1 - (x1 - x0) * 0.06, y1 - (y1 - y0) * 0.10)


def glass_over(cv, x0, y0, x1, y1, a=0.22):
    cv.add('#ffffff', poly([(x0, y0), (x0 + (x1 - x0) * 0.35, y0), (x0, y0 + (y1 - y0) * 0.45)]) * a)
    cv.add('#ffffff', line([(x0 + (x1 - x0) * 0.55, y0), (x0 + (x1 - x0) * 0.10, y1)], (x1 - x0) * 0.05) * a * 0.6)


def paddle(cv, cx, cy, s, ang=-20, col=CEDAR):
    m = rot(union(rect(cx - s * 0.03, cy - s * 0.5, cx + s * 0.03, cy + s * 0.05), ell(cx, cy + s * 0.25, s * 0.10, s * 0.25)), ang, cx, cy)
    S(cv, m, col, bv=s * 0.03, gl=0.4, sh=0.35)
    cv.over('#1e1a18', rot(ring(cx, cy + s * 0.24, s * 0.05, s * 0.13, mw(0.008, 0.002)), ang, cx, cy) * 0.8)


def pot(cv, cx, base, s, col='#b8643a', band_='#2a1e18'):
    m = union(ell(cx, base - s * 0.4, s * 0.36, s * 0.38), rect(cx - s * 0.16, base - s * 0.92, cx + s * 0.16, base - s * 0.7), ell(cx, base - s * 0.92, s * 0.2, s * 0.05))
    S(cv, m, rgrad(cx - s * 0.12, base - s * 0.55, s * 0.6, lighten(col, 0.2), darken(col, 0.2)), bv=s * 0.08, gl=0.4, sh=0.35)
    cv.over(band_, union(*[lines([((cx - s * 0.34, base - s * y), (cx + s * 0.34, base - s * y))], mw(0.008, 0.002)) for y in (0.42, 0.52)]) * m * 0.8)


def carved_pole(cv, cx, base, h, w, wood=CEDAR, black='#1e1a18', red='#a8301e', top=True):
    """A tall carved cedar pole drawn soberly: stacked carved sections with black and red bands, no crest figures."""
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), hgrad(lighten(wood, 0.18), darken(wood, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.2, gl=0.3, sh=0.4, ol=0.5)
    n = 6
    for i in range(n):
        y = base - h * (i + 0.5) / n
        sh_ = h / n
        cv.over(black, rect(cx - w / 2, y - sh_ * 0.46, cx + w / 2, y - sh_ * 0.40) * 0.8)
        S(cv, ell(cx, y - sh_ * 0.10, w * 0.32, sh_ * 0.16), darken(wood, 0.15), bv=w * 0.06, gl=0.2, sh=0.2, ol=0.4)
        cv.over(red if i % 2 else black, union(ell(cx - w * 0.16, y - sh_ * 0.12, w * 0.07, sh_ * 0.05), ell(cx + w * 0.16, y - sh_ * 0.12, w * 0.07, sh_ * 0.05)) * 0.85)
        cv.over(darken(wood, 0.4), line([(cx - w * 0.3, y + sh_ * 0.25), (cx + w * 0.3, y + sh_ * 0.25)], mw(0.008, 0.002)) * 0.6)
    if top:
        S(cv, poly([(cx - w * 1.4, base - h + w * 0.25), (cx - w * 0.5, base - h - w * 0.3), (cx + w * 0.5, base - h - w * 0.3), (cx + w * 1.4, base - h + w * 0.25)]), wood, bv=w * 0.12, gl=0.3, sh=0.3)
        cv.over(black, rect(cx - w * 1.2, base - h, cx + w * 1.2, base - h + w * 0.08) * 0.7)


def formline(cv, x0, y0, x1, y1, black='#1a1614', red='#a8281e'):
    """A generic formline design: black ovoids and U-forms with red inner forms, laid out symmetrically."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    W, H = x1 - x0, y1 - y0
    ovs = []
    for k in (-1, 1):
        ox = cx + k * W * 0.24
        ovs.append((ox, cy - H * 0.15))
        cv.over(black, sub(rrect(ox - W * 0.16, cy - H * 0.36, ox + W * 0.16, cy + H * 0.06, W * 0.10), rrect(ox - W * 0.10, cy - H * 0.28, ox + W * 0.10, cy - H * 0.02, W * 0.06)))
        cv.over(red, rrect(ox - W * 0.06, cy - H * 0.22, ox + W * 0.06, cy - H * 0.08, W * 0.04))
        cv.over(black, sub(ell(ox, cy + H * 0.22, W * 0.14, H * 0.18), ell(ox, cy + H * 0.16, W * 0.08, H * 0.14)) * band(cy + H * 0.08, 9))
    cv.over(red, sub(ell(cx, cy + H * 0.05, W * 0.08, H * 0.30), ell(cx, cy + H * 0.05, W * 0.04, H * 0.22)))
    cv.over(black, union(rect(cx - W * 0.46, cy - H * 0.44, cx + W * 0.46, cy - H * 0.40), rect(cx - W * 0.46, cy + H * 0.40, cx + W * 0.46, cy + H * 0.44)))


def phonograph(cv, cx, base, s, brass=BRASS, box='#5a3420'):
    S(cv, rect(cx - s * 0.30, base - s * 0.26, cx + s * 0.30, base), vgrad(lighten(box, 0.15), darken(box, 0.2), base - s * 0.26, base), bv=s * 0.03, gl=0.4, sh=0.4)
    S(cv, rect(cx - s * 0.22, base - s * 0.34, cx + s * 0.10, base - s * 0.26), '#3a2a1e', bv=s * 0.01, gl=0.3, sh=0.2)
    S(cv, rrect(cx - s * 0.20, base - s * 0.41, cx + s * 0.06, base - s * 0.33, s * 0.03), '#6a4420', bv=s * 0.02, gl=0.6, sh=0.2)   # the wax cylinder on the mandrel
    thin(cv, curve([(cx + s * 0.04, base - s * 0.40), (cx + s * 0.10, base - s * 0.52), (cx + s * 0.16, base - s * 0.56)], s * 0.035), brass, sh=0.2)
    nx, ny, mx, my = cx + s * 0.16, base - s * 0.56, cx + s * 0.44, base - s * 1.00
    L = math.hypot(mx - nx, my - ny)
    px_, py_ = -(my - ny) / L, (mx - nx) / L
    horn = poly([(nx + px_ * s * 0.03, ny + py_ * s * 0.03), (mx + px_ * s * 0.26, my + py_ * s * 0.26), (mx - px_ * s * 0.26, my - py_ * s * 0.26), (nx - px_ * s * 0.03, ny - py_ * s * 0.03)])
    S(cv, horn, hgrad(lighten(brass, 0.3), darken(brass, 0.3), nx - s * 0.2, mx + s * 0.2), bv=s * 0.04, gl=0.8, sh=0.35)
    ang_ = math.degrees(math.atan2(my - ny, mx - nx)) + 90
    S(cv, rot(ell(mx, my, s * 0.27, s * 0.17), ang_, mx, my), lighten(brass, 0.25), bv=s * 0.03, gl=0.9, sh=0.2)
    D(cv, rot(ell(mx, my, s * 0.21, s * 0.12), ang_, mx, my), darken(brass, 0.45), depth=-1)
    D(cv, union(ell(cx + s * 0.26, base - s * 0.13, s * 0.025), rect(cx + s * 0.25, base - s * 0.14, cx + s * 0.36, base - s * 0.12)), brass)


def cylinder_box(cv, cx, base, s, col='#a8744a', cap='#3a2a1e'):
    S(cv, rect(cx - s * 0.2, base - s, cx + s * 0.2, base), hgrad(lighten(col, 0.2), darken(col, 0.25), cx - s * 0.2, cx + s * 0.2), bv=s * 0.06, gl=0.4, sh=0.35)
    S(cv, rect(cx - s * 0.22, base - s, cx + s * 0.22, base - s * 0.85), cap, bv=s * 0.03, gl=0.4, sh=0.2)
    S(cv, ell(cx, base - s, s * 0.22, s * 0.06), lighten(cap, 0.15), bv=s * 0.02, gl=0.4, sh=0.0)


def kinship(cv, x0, y0, x1, y1, chalk='#f0f0e8', w=0.004):
    """A kinship diagram in chalk: triangles (men) and circles (women), marriage bars and descent lines."""
    W, H = x1 - x0, y1 - y0
    P = lambda u, v: (x0 + u * W, y0 + v * H)
    r = min(W, H) * 0.07
    m = Z()

    def tri(u, v):
        x, y = P(u, v)
        return poly([(x - r, y + r * 0.8), (x, y - r), (x + r, y + r * 0.8)]) - poly([(x - r * 0.55, y + r * 0.5), (x, y - r * 0.35), (x + r * 0.55, y + r * 0.5)])

    def cir(u, v):
        x, y = P(u, v)
        return ring(x, y, r, r, w)
    for (u, v) in ((0.20, 0.18), (0.60, 0.18), (0.10, 0.78), (0.50, 0.78)):
        m = union(m, tri(u, v).clip(0, 1))
    for (u, v) in ((0.40, 0.18), (0.80, 0.18), (0.30, 0.78), (0.70, 0.78), (0.90, 0.78)):
        m = union(m, cir(u, v))
    segs = [(P(0.25, 0.18), P(0.35, 0.18)), (P(0.65, 0.18), P(0.75, 0.18)), (P(0.30, 0.18), P(0.30, 0.48)), (P(0.70, 0.18), P(0.70, 0.48)),
            (P(0.10, 0.48), P(0.50, 0.48)), (P(0.50, 0.48), P(0.90, 0.48)), (P(0.10, 0.48), P(0.10, 0.66)), (P(0.30, 0.48), P(0.30, 0.66)),
            (P(0.50, 0.48), P(0.50, 0.66)), (P(0.70, 0.48), P(0.70, 0.66)), (P(0.90, 0.48), P(0.90, 0.66)), (P(0.45, 0.68), P(0.55, 0.68))]
    m = union(m, lines(segs, w))
    cv.over(chalk, m * 0.9)


def cabinet_bank(cv, x0, x1, top, base, cols, rows, col='#8a9098', open_at=None):
    S(cv, rect(x0, top, x1, base), vgrad(lighten(col, 0.1), darken(col, 0.2), top, base), bv=0.006, gl=0.3, sh=0.4)
    gx, gy = (x1 - x0) / cols, (base - top) / rows
    for i in range(cols):
        for j in range(rows):
            dx0, dy0 = x0 + gx * i + gx * 0.08, top + gy * j + gy * 0.1
            D(cv, rect(dx0, dy0, dx0 + gx * 0.84, dy0 + gy * 0.8), lighten(col, 0.08), gl=0.3)
            D(cv, rect(dx0 + gx * 0.3, dy0 + gy * 0.15, dx0 + gx * 0.54, dy0 + gy * 0.32), '#f4f0e6')
            D(cv, rect(dx0 + gx * 0.36, dy0 + gy * 0.45, dx0 + gx * 0.48, dy0 + gy * 0.6), '#4a4e56')


def film_camera(cv, cx, cy, s, body='#1e1e22', metal='#b8bcc4'):
    """A hand-cranked wooden-and-black film camera with two reel magazines on top and a lens."""
    S(cv, rrect(cx - s * 0.32, cy - s * 0.18, cx + s * 0.26, cy + s * 0.22, s * 0.04), vgrad('#7a5030', '#4a2e1a', cy - s * 0.18, cy + s * 0.22), bv=s * 0.04, gl=0.4, sh=0.4)
    for k in (-1, 1):
        S(cv, ell(cx + k * s * 0.16 - s * 0.03, cy - s * 0.34, s * 0.17, s * 0.17), body, bv=s * 0.04, gl=0.4, sh=0.3)
        S(cv, ell(cx + k * s * 0.16 - s * 0.03, cy - s * 0.34, s * 0.05, s * 0.05), metal, bv=s * 0.02, gl=0.6, sh=0.0)
    S(cv, rect(cx + s * 0.26, cy - s * 0.06, cx + s * 0.44, cy + s * 0.10), body, bv=s * 0.03, gl=0.4, sh=0.3)
    S(cv, ell(cx + s * 0.46, cy + s * 0.02, s * 0.05, s * 0.09), metal, bv=s * 0.02, gl=0.8, sh=0.1)
    thin(cv, union(line([(cx - s * 0.32, cy + s * 0.04), (cx - s * 0.44, cy + s * 0.04)], s * 0.03), line([(cx - s * 0.44, cy + s * 0.04), (cx - s * 0.44, cy + s * 0.16)], s * 0.03)), metal, sh=0.2)


def film_reel(cv, cx, cy, r, col='#b8bcc4'):
    S(cv, ell(cx, cy, r, r), col, bv=r * 0.12, gl=0.7, sh=0.4)
    D(cv, union(*[ell(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55, r * 0.2, r * 0.2) for a in np.linspace(0, 6.28, 6, endpoint=False)]), '#3a3a40', depth=-1)
    D(cv, ell(cx, cy, r * 0.12, r * 0.12), '#2a2a2e', depth=-1)
    cv.over('#2a2420', ring(cx, cy, r * 0.88, r * 0.88, r * 0.12) * 0.8)


def chaillot_wing(cv, cx, base, w, h, d=1, stone='#ece4d0', pillars=9):
    """One curved wing of the Palais de Chaillot seen from the Trocadero esplanade: a long, slightly curving stone
    colonnade of tall square pillars under a plain attic, the wing bending away from the centre."""
    pts_top, pts_bot = [], []
    for t in np.linspace(0, 1, 16):
        x = cx + d * w * t
        yb = base - h * 0.10 * t ** 2
        yt = base - h * (1 - 0.32 * t)
        pts_top.append((x, yt))
        pts_bot.append((x, yb))
    m = poly(pts_top + pts_bot[::-1])
    S(cv, m, hgrad(lighten(stone, 0.05), darken(stone, 0.15), cx, cx + d * w), bv=0.006, gl=0.3, sh=0.35)
    holes = Z()
    for i in range(pillars):
        t0, t1 = (i + 0.28) / pillars, (i + 0.72) / pillars
        xa, xb = cx + d * w * t0, cx + d * w * t1
        ya = base - h * (1 - 0.32 * t0) + h * 0.22 * (1 - 0.3 * t0)
        yb_ = base - h * 0.10 * t0 ** 2 - h * 0.04
        holes = union(holes, poly([(xa, ya), (xb, ya + h * 0.01), (xb, yb_), (xa, yb_)]))
    D(cv, holes, '#6a6a74', depth=-1)
    cv.over('#c8a040', line([pts_top[i] for i in range(2, 14)], mw(0.006, 0.003)) * 0.0)
    cv.over('#b8902a', curve([(cx + d * w * 0.05, base - h * 0.90), (cx + d * w * 0.5, base - h * 0.78), (cx + d * w * 0.9, base - h * 0.68)], mw(0.010, 0.003)) * 0.85)


def eiffel(cv, cx, base, h, col='#8a6a4a'):
    m = union(poly([(cx - h * 0.22, base), (cx - h * 0.05, base - h * 0.45), (cx, base - h), (cx + h * 0.05, base - h * 0.45), (cx + h * 0.22, base)]))
    hole = ell(cx, base, h * 0.10, h * 0.12) * band(-9, base)
    cv.over(col, sub(m, hole) * 0.9)
    cv.over(darken(col, 0.3), lines([((cx - h * 0.14, base - h * 0.22), (cx + h * 0.14, base - h * 0.22)), ((cx - h * 0.06, base - h * 0.48), (cx + h * 0.06, base - h * 0.48))], mw(0.008, 0.003)) * 0.9)


def fountain_jets(cv, x0, x1, y, h, n=7):
    cv.over('#dff0ff', union(*[blur(line([(x, y), (x + 0.004, y - h * (0.6 + 0.4 * ((k * 3) % 4) / 3))], mw(0.012, 0.005)), 0.004) for k, x in enumerate(np.linspace(x0, x1, n))]) * 0.85)


def lectern_register(cv, cx, base, s, leather='#6a3a22'):
    S(cv, poly([(cx - s * 0.08, base), (cx + s * 0.08, base), (cx + s * 0.05, base - s * 0.55), (cx - s * 0.05, base - s * 0.55)]), '#4a2e1c', bv=s * 0.03, gl=0.4, sh=0.4)
    S(cv, poly([(cx - s * 0.30, base - s * 0.55), (cx + s * 0.30, base - s * 0.55), (cx + s * 0.22, base - s * 0.66), (cx - s * 0.22, base - s * 0.66)]), '#5a3a22', bv=s * 0.02, gl=0.3, sh=0.3)
    bk = rot(rect(cx - s * 0.40, base - s * 0.86, cx + s * 0.40, base - s * 0.56), 0, cx, base - s * 0.7)
    S(cv, bk, leather, bv=s * 0.03, gl=0.3, sh=0.4)
    for k in (-1, 1):
        pg = poly([(cx, base - s * 0.84), (cx + k * s * 0.37, base - s * 0.86), (cx + k * s * 0.37, base - s * 0.60), (cx, base - s * 0.58)])
        S(cv, pg, '#f4ecd4', bv=s * 0.02, gl=0.2, sh=0.15, ol=0.4)
        cv.over('#6a5a40', lines([((cx + k * s * 0.05, base - s * (0.80 - 0.035 * i)), (cx + k * s * 0.32, base - s * (0.81 - 0.035 * i))) for i in range(6)], mw(0.008, 0.002)) * 0.5)


def microphone(cv, cx, base, s, col='#b8bcc4'):
    thin(cv, line([(cx, base), (cx, base - s * 0.7)], s * 0.05), '#3a3a40', sh=0.2)
    S(cv, rect(cx - s * 0.18, base - s * 0.04, cx + s * 0.18, base), '#3a3a40', bv=s * 0.02, gl=0.4, sh=0.3)
    S(cv, rrect(cx - s * 0.14, base - s * 1.0, cx + s * 0.14, base - s * 0.66, s * 0.06), col, bv=s * 0.04, gl=0.8, sh=0.3)
    cv.over('#5a5e66', lines([((cx - s * 0.12, base - s * y), (cx + s * 0.12, base - s * y)) for y in np.arange(0.70, 0.98, 0.05)], mw(0.006, 0.0015)) * 0.7)


def small_figure(cv, cx, base, s, wood='#8a5a34'):
    """A small carved wooden standing figure (generic, simplified)."""
    S(cv, union(ell(cx, base - s * 0.85, s * 0.12, s * 0.14), rrect(cx - s * 0.15, base - s * 0.72, cx + s * 0.15, base - s * 0.30, s * 0.06),
                rect(cx - s * 0.12, base - s * 0.32, cx - s * 0.03, base - s * 0.06), rect(cx + s * 0.03, base - s * 0.32, cx + s * 0.12, base - s * 0.06),
                rect(cx - s * 0.2, base - s * 0.07, cx + s * 0.2, base)), hgrad(lighten(wood, 0.2), darken(wood, 0.25), cx - s * 0.2, cx + s * 0.2), bv=s * 0.05, gl=0.4, sh=0.4)


# ===================================================================================== technologies (no seal: decision 33)
@tech('industrial', mark=False)
def hz_tech_ethnography(cv):
    notebook(cv, 0.48, 0.52, 0.80, 0.56, ang=-8)
    pencil(cv, 0.30, 0.90, 0.80, 0.80, w=0.045)


@tech('atomic', mark=False)
def hz_tech_participant_observation(cv):
    cv.over(vgrad('#6aa8d8', '#c8e4f0', 0.06, 0.56), rect(0.06, 0.06, 0.94, 0.58))
    cv.over(vgrad('#3a8ab0', '#6ab0c8', 0.48, 0.58), rect(0.06, 0.48, 0.94, 0.58))
    cv.over(vgrad('#f0dca8', '#d8bc80', 0.56, 0.94), rect(0.06, 0.56, 0.94, 0.94))
    palm_tree(cv, 0.86, 0.62, 0.40, lean=-0.04, col='#3a8a3a')
    thatch_hut(cv, 0.22, 0.62, 0.28, 0.22)
    thatch_hut(cv, 0.74, 0.60, 0.22, 0.18)
    tent(cv, 0.48, 0.80, 0.42, 0.34)
    folding_table(cv, 0.72, 0.90, 0.22, 0.10)
    notebook(cv, 0.72, 0.785, 0.16, 0.05, sketch=False)


@tech('atomic', mark=False)
def hz_tech_cultural_repatriation(cv):
    """A woven textile lifted from its museum crate by gloved hands, to be handed back."""
    box = poly([(0.06, 0.64), (0.94, 0.64), (0.98, 0.94), (0.02, 0.94)])               # an open crate seen from above
    S(cv, box, vgrad('#e0bc78', '#b08a4a', 0.64, 0.94), bv=0.01, gl=0.3, sh=0.45)
    D(cv, poly([(0.12, 0.68), (0.88, 0.68), (0.90, 0.82), (0.10, 0.82)]), '#7a5a2a', depth=-1)
    woven_cloth(cv, 0.24, 0.76, 0.22, 0.80)
    cv.over('#e8cc70', blobm(0.50, 0.79, 0.40, 0.06, cv.rng, 0.35, 13))
    cv.over('#b8962a', lines([((0.14 + 0.06 * k, 0.75 + 0.01 * (k % 3)), (0.17 + 0.06 * k, 0.82)) for k in range(12)], mw(0.006, 0.002)) * 0.7)
    cv.over('#8a6a34', lines([((0.03, 0.88), (0.97, 0.88))], 0.006) * 0.6)
    for d in (-1, 1):
        glove(cv, 0.50 + d * 0.25, 0.22, 0.12, d, to=(0.50 + d * 0.62, -0.08))


def woven_cloth(cv, x0, x1, y0, y1):
    """A hanging woven cloth: bands of indigo, red, ochre and black with a row of stepped diamonds, soft folds."""
    W, H = x1 - x0, y1 - y0
    top = [(x0 + W * t, y0 + 0.03 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 21)]
    m = poly(top + [(x1 + 0.015, y1), (x0 - 0.015, y1)])
    S(cv, m, '#b8402a', bv=0.01, gl=0.3, sh=0.45, ol=0.55)
    for (f0, f1, c) in ((0.06, 0.14, '#1e2a5a'), (0.14, 0.17, '#e8b440'), (0.30, 0.46, '#1e2a5a'), (0.46, 0.49, '#e8b440'), (0.62, 0.70, '#1a1614'), (0.80, 0.90, '#1e2a5a')):
        cv.over(c, band(y0 + H * f0, y0 + H * f1) * m)
    zz = []
    for (yc, amp, col) in ((y0 + H * 0.38, H * 0.06, '#e8b440'), (y0 + H * 0.85, H * 0.04, '#f2ead6')):
        pts = [(x0 - 0.02 + k * W / 12, yc + (amp if k % 2 else -amp)) for k in range(14)]
        cv.over(col, line(pts, mw(0.012, 0.004)) * m)
    cv.over('#f2ead6', union(*[regpoly(x0 + W * t, y0 + H * 0.56, H * 0.035, 4, 45) for t in np.linspace(0.1, 0.9, 7)]) * m)
    cv.over('#000000', union(*[blur(rect(x0 + W * t - 0.012, y0, x0 + W * t + 0.012, y1), 0.012) for t in (0.2, 0.47, 0.75)]) * m * 0.22)
    cv.add('#ffffff', union(*[blur(rect(x0 + W * t - 0.01, y0, x0 + W * t + 0.01, y1), 0.012) for t in (0.33, 0.6, 0.88)]) * m * 0.10)


@tech('atomic', mark=False)
def hz_tech_cross_cultural_survey(cv):
    world_map(cv, 0.12, 0.10, 0.88, 0.48)
    for (x, y) in ((0.14, 0.12), (0.86, 0.12)):
        S(cv, ell(x, y, 0.015, 0.015), '#c83a2a', bv=0.004, gl=0.6, sh=0.2)
    card_drawer(cv, 0.50, 0.70, 0.64, 0.40)


# ===================================================================================== buildings
@building('industrial', 'interior')
def hz_ethnographic_museum(cv):
    x0, y0, x1, y1 = glass_case(cv, 0.22, 0.10, 0.78, 0.92, shelves=2)
    paddle(cv, 0.38, 0.34, 0.42, ang=-15)
    basket(cv, 0.60, 0.33, 0.16, 0.12, col='#c89a4a')
    cv.over('#7a4a1e', lines([((0.53, 0.25 + 0.025 * k), (0.67, 0.25 + 0.025 * k)) for k in range(3)], 0.003) * 0.0)
    pot(cv, 0.40, 0.62, 0.18)
    basket(cv, 0.62, 0.62, 0.14, 0.10, col='#a8742a')
    for (x, c) in ((0.34, '#c8302a'), (0.38, '#e8a030'), (0.42, '#2a6a9a')):       # a feathered fan
        S(cv, rot(ell(x, 0.75, 0.018, 0.07), (0.38 - x) * 400, 0.38, 0.82), c, bv=0.006, gl=0.4, sh=0.2)
    S(cv, rect(0.36, 0.80, 0.40, 0.84), '#7a4a2a', bv=0.003, sh=0.2)
    glass_over(cv, x0, y0, x1, y1)
    D(cv, rect(0.22, 0.86, 0.78, 0.92), '#2a1a10')


@building('industrial', 'interior', horizon=0.78)
def hz_ethnological_society(cv):
    cv.fill(vgrad('#5a3a22', '#3a2416', 0.0, 0.78))
    cv.over('#4a2e1c', lines([((x, 0.0), (x, 0.78)) for x in np.arange(0.0, 1.0, 0.12)], 0.006) * 0.6)
    world_map(cv, 0.22, 0.12, 0.78, 0.46, land='#d8c070')
    S(cv, union(rect(0.20, 0.10, 0.80, 0.12), rect(0.20, 0.46, 0.80, 0.48), rect(0.20, 0.10, 0.22, 0.48), rect(0.78, 0.10, 0.80, 0.48)), GOLD, bv=0.004, gl=0.7, sh=0.2)
    S(cv, poly([(0.44, 0.70), (0.56, 0.70), (0.58, 0.54), (0.42, 0.54)]), '#6a4024', bv=0.006, gl=0.4, sh=0.35)
    cv.over(vgrad('#3a6a3a', '#2a4a2a', 0.78, 1.0), band(0.78, 1.02))
    for (y, n, s) in ((0.72, 6, 0.08), (0.84, 5, 0.11), (0.97, 4, 0.15)):
        for x in np.linspace(0.12, 0.88, n):
            S(cv, rrect(x - s * 0.40, y - s * 0.9, x + s * 0.40, y, s * 0.1), '#5a2e1a', bv=s * 0.08, gl=0.4, sh=0.4)
            S(cv, rect(x - s * 0.30, y - s * 0.78, x + s * 0.30, y - s * 0.40), '#2a5a3a', bv=s * 0.04, gl=0.3, sh=0.0, ol=0.3)


@building('industrial', 'workshop')
def hz_expedition_outfitter(cv):
    crate(cv, 0.30, 0.92, 0.36, 0.26)
    crate(cv, 0.30, 0.66, 0.30, 0.22, col='#e0bc78')
    S(cv, rect(0.48, 0.66, 0.90, 0.92), vgrad('#5a6a3a', '#3a4a2a', 0.66, 0.92), bv=0.012, gl=0.4, sh=0.45)   # the trunk
    S(cv, rect(0.48, 0.66, 0.90, 0.72), '#4a5a32', bv=0.006, gl=0.4, sh=0.2)
    D(cv, union(*[rect(x - 0.025, y - 0.025, x + 0.025, y + 0.025) for x in (0.50, 0.88) for y in (0.68, 0.90)]), BRASS, gl=0.6)
    D(cv, rect(0.66, 0.70, 0.72, 0.76), BRASS, gl=0.6)
    cv.over('#2a2a1e', lines([((0.48, 0.79), (0.90, 0.79))], 0.006) * 0.6)
    S(cv, rrect(0.52, 0.52, 0.86, 0.66, 0.03), vgrad('#e8dcc0', '#b8a888', 0.52, 0.66), bv=0.012, gl=0.3, sh=0.35)   # folded tent
    cv.over('#8a7a5a', lines([((0.53, 0.57), (0.85, 0.57)), ((0.53, 0.61), (0.85, 0.61))], 0.004) * 0.7)
    S(cv, ring(0.69, 0.46, 0.10, 0.05, 0.022), '#c8a868', bv=0.01, gl=0.4, sh=0.3)          # coiled rope
    S(cv, ring(0.69, 0.43, 0.07, 0.035, 0.02), '#d8b878', bv=0.01, gl=0.4, sh=0.3)


@building('atomic', 'forest', tod='dusk', horizon=0.62)
def hz_field_station(cv):
    palm_tree(cv, 0.86, 0.80, 0.56, lean=-0.03, col='#3a7a3a')
    palm_tree(cv, 0.14, 0.78, 0.48, lean=0.03, col='#3a7a3a')
    b, st = 0.88, 0.20
    for x in (0.26, 0.50, 0.74):
        S(cv, rect(x - 0.015, b - st, x + 0.015, b), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, rect(0.20, b - st - 0.03, 0.80, b - st), '#7a5432', bv=0.004, gl=0.3, sh=0.3)
    thin(cv, line([(0.18, b), (0.30, b - st)], 0.012), '#6a4a2a')
    S(cv, rect(0.44, b - st - 0.26, 0.78, b - st - 0.03), vgrad('#c8a868', '#8a6a3a', b - st - 0.26, b - st), bv=0.006, gl=0.2, sh=0.3)
    cv.over('#6a4a2a', lines([((x, b - st - 0.26), (x, b - st - 0.03)) for x in np.arange(0.46, 0.78, 0.04)], 0.003) * 0.5)
    D(cv, rect(0.56, b - st - 0.18, 0.66, b - st - 0.03), '#3a2a1c', depth=-1)
    for x in (0.24, 0.42):
        thin(cv, line([(x, b - st - 0.03), (x, b - st - 0.24)], 0.01), '#5a3a22')
    roof = poly([(0.14, b - st - 0.20), (0.48, b - st - 0.44), (0.86, b - st - 0.22), (0.80, b - st - 0.18), (0.20, b - st - 0.16)])
    S(cv, roof, vgrad('#a88a44', '#6a5428', b - st - 0.44, b - st - 0.16), bv=0.01, gl=0.2, sh=0.35)
    cv.over('#5a4420', lines([((0.48, b - st - 0.44), (0.14 + 0.72 * t, b - st - 0.18)) for t in np.linspace(0, 1, 12)], 0.003) * roof * 0.5)
    folding_table(cv, 0.32, b - st - 0.03, 0.12, 0.07)
    S(cv, rect(0.33, b - st - 0.16, 0.35, b - st - 0.11), '#3a3a3a', bv=0.002, sh=0.0)
    S(cv, ell(0.34, b - st - 0.17, 0.022, 0.03), '#ffe8a0', bv=0.006, gl=0.9, sh=0.0)
    cv.glow(ell(0.34, b - st - 0.17, 0.02, 0.025), '#ffd060', 0.08, 0.9)


@building('atomic', 'interior')
def hz_phonogram_archive(cv):
    S(cv, rect(0.04, 0.80, 0.96, 0.86), '#5a3420', bv=0.006, gl=0.3, sh=0.4)
    phonograph(cv, 0.34, 0.80, 0.56)
    for i, x in enumerate(np.linspace(0.62, 0.90, 4)):
        cylinder_box(cv, x, 0.80, 0.16 + 0.01 * (i % 2), col='#b07a4a')


@building('atomic', 'interior', horizon=0.80)
def hz_department_of_anthropology(cv):
    cv.fill(vgrad('#8a6a4a', '#5a4030', 0.0, 0.80))
    S(cv, rect(0.08, 0.08, 0.92, 0.62), '#4a3020', bv=0.008, gl=0.3, sh=0.4)
    D(cv, rect(0.11, 0.11, 0.89, 0.59), '#26302c', depth=-1)
    kinship(cv, 0.14, 0.14, 0.86, 0.56, w=0.008)
    S(cv, rect(0.08, 0.62, 0.92, 0.65), '#5a3a22', bv=0.004, gl=0.3, sh=0.3)
    cv.over('#f0f0e8', rect(0.70, 0.60, 0.74, 0.62))
    cv.over(vgrad('#6a4a2a', '#3a2416', 0.80, 1.0), band(0.80, 1.02))
    for (y, h) in ((0.80, 0.06), (0.93, 0.08)):
        S(cv, rect(-0.02, y - h, 1.02, y), vgrad('#7a4e2c', '#4a2e1a', y - h, y), bv=0.006, gl=0.4, sh=0.4)


@building('atomic', 'lab')
def hz_area_files_centre(cv):
    cabinet_bank(cv, 0.06, 0.94, 0.12, 0.86, 4, 6)
    x0, y0 = 0.30, 0.50
    S(cv, poly([(x0 - 0.06, y0 + 0.16), (x0 - 0.02, y0), (x0 + 0.22, y0), (x0 + 0.26, y0 + 0.16)]), '#5a5e66', bv=0.004, sh=0.4)
    for k in range(6):
        y = y0 + 0.02 + 0.022 * k
        S(cv, rect(x0 - 0.03 + 0.005 * k, y - 0.03, x0 + 0.23 - 0.005 * k, y), '#f8f4ea', bv=0.002, gl=0.2, sh=0.2, ol=0.35)
        D(cv, rect(x0 + 0.02 + 0.03 * (k % 4), y - 0.045, x0 + 0.06 + 0.03 * (k % 4), y - 0.03), ('#c83a2a', '#3a7ac8', '#e8b030', '#3a9a4a')[k % 4])
    S(cv, rect(x0 - 0.08, y0 + 0.14, x0 + 0.28, y0 + 0.26), vgrad('#a8aeb6', '#6a7078', y0 + 0.14, y0 + 0.26), bv=0.008, gl=0.5, sh=0.45)
    D(cv, rect(x0 + 0.04, y0 + 0.165, x0 + 0.16, y0 + 0.19), '#f4f0e6')


@building('atomic', 'country', tod='day', horizon=0.62, ground='#c8a868')
def hz_ethnographic_film_unit(cv):
    cv.over(vgrad('#d8b878', '#b89058', 0.62, 1.0), band(0.62, 1.02))
    for (x, h) in ((0.14, 0.18), (0.86, 0.14)):
        S(cv, union(ell(x, 0.56, h * 0.9, h * 0.25), rect(x - 0.008, 0.56, x + 0.008, 0.64)), '#5a7a3a', bv=0.006, gl=0.2, sh=0.3)
    top = (0.48, 0.42)
    for (fx, fy) in ((0.24, 0.94), (0.70, 0.94), (0.52, 0.86)):
        S(cv, line([top, (fx, fy)], 0.022), '#8a5a34', bv=0.006, gl=0.4, sh=0.4)
    film_camera(cv, 0.48, 0.34, 0.50)
    film_reel(cv, 0.76, 0.84, 0.10)


@building('atomic', 'hall', horizon=0.80)
def hz_museum_of_world_cultures(cv):
    cv.fill(vgrad('#fafaf6', '#dcdad2', 0.0, 0.80))
    cv.add('#ffffff', blur(rect(0.30, 0.0, 0.70, 0.08), 0.04) * 0.6)
    cv.over(vgrad('#d8b48a', '#a8845a', 0.80, 1.0), band(0.80, 1.02))
    S(cv, rect(0.38, 0.62, 0.62, 0.86), vgrad('#f4f2ec', '#c8c6be', 0.62, 0.86), bv=0.008, gl=0.3, sh=0.4)
    small_figure(cv, 0.50, 0.62, 0.42, wood='#8a4a2a')
    cv.add('#fff4d8', blur(poly([(0.40, 0.0), (0.60, 0.0), (0.66, 0.62), (0.34, 0.62)]), 0.03) * 0.25)
    for (x, s, d, c, h) in ((0.16, 0.42, 1, '#b8402a', 'bun'), (0.27, 0.26, 1, '#3a6a9a', 'hair'), (0.80, 0.44, -1, '#4a7a4a', 'hair'), (0.90, 0.34, -1, '#e0a030', 'bun')):
        figure(cv, x, 0.97, s, d=d, pose='stand', coat=c, legs='#3a3a44', skin=SKINS[int(x * 10) % 5], hat=h)


@building('atomic', 'forest', tod='day', horizon=0.56)
def hz_community_heritage_centre(cv):
    cv.over(vgrad('#6a7a5a', '#4a5a3a', 0.56, 1.0), band(0.56, 1.02))
    x0, x1, base, top = 0.08, 0.80, 0.88, 0.40
    front = poly([(x0, base), (x0, top + 0.08), ((x0 + x1) / 2, top - 0.04), (x1, top + 0.08), (x1, base)])
    S(cv, front, vgrad('#b07848', '#7a4a2a', top, base), bv=0.008, gl=0.2, sh=0.4)
    cv.over('#5a3420', lines([((x, top), (x, base)) for x in np.arange(x0 + 0.04, x1, 0.045)], 0.004) * front * 0.6)
    formline(cv, x0 + 0.06, top + 0.08, x1 - 0.06, base - 0.10)
    D(cv, ell((x0 + x1) / 2, base - 0.05, 0.05, 0.06), '#2a1a10', depth=-1)
    S(cv, poly([(x0 - 0.04, top + 0.10), ((x0 + x1) / 2, top - 0.06), (x1 + 0.04, top + 0.10), (x1 + 0.04, top + 0.12), ((x0 + x1) / 2, top - 0.04), (x0 - 0.04, top + 0.12)]), '#5a3420', bv=0.004, sh=0.3)
    carved_pole(cv, 0.88, 0.90, 0.72, 0.08, top=True)


# ===================================================================================== wonders and the capstone
def _pitt_splash(cv):
    pass


def _iron_roof(cv, x0, x1, y0, y1):
    cv.over(vgrad('#e8eef0', '#b8c4c8', y0, y1), rect(x0, y0, x1, y1))
    cv.over('#5a6066', lines([((x, y0), (x, y1)) for x in np.arange(x0, x1, 0.05)] + [((x0, y), (x1, y)) for y in np.arange(y0, y1, 0.04)], mw(0.006, 0.002)) * 0.8)


@wonder('industrial', 'interior', people='none', splash=_pitt_splash)
def hz_pitt_rivers_museum(cv):
    if ICON:
        cv.fill(vgrad('#3a2e28', '#2a201a', 0.0, 1.0))
        _iron_roof(cv, 0.06, 0.94, 0.04, 0.26)
        for x in (0.14, 0.86):
            S(cv, rect(x - 0.018, 0.22, x + 0.018, 0.96), hgrad('#8a8e94', '#4a4e54', x - 0.018, x + 0.018), bv=0.006, gl=0.4, sh=0.3)
        S(cv, rect(0.06, 0.40, 0.94, 0.44), '#3a2a1e', bv=0.004, gl=0.3, sh=0.4)     # the gallery
        for (x0, x1, y0, y1) in ((0.04, 0.34, 0.50, 0.92), (0.66, 0.96, 0.50, 0.92), (0.06, 0.32, 0.26, 0.40), (0.68, 0.94, 0.26, 0.40)):
            bx = glass_case(cv, x0, y0, x1, y1, shelves=2 if y1 > 0.6 else 0)
            for k in range(6):
                cx = bx[0] + (bx[2] - bx[0]) * (0.12 + 0.16 * k)
                cy = bx[1] + (bx[3] - bx[1]) * (0.22 + 0.36 * (k % 2))
                cv.over(('#c8a060', '#8a4a2a', '#d8c8a0', '#6a3a22', '#b86a3a', '#e8d8b0')[k], ell(cx, cy, 0.02, 0.03) * 0.9)
            glass_over(cv, *bx)
        cv.over(vgrad('#6a4a30', '#3a2a1e', 0.92, 1.0), band(0.92, 1.02))
        carved_pole(cv, 0.50, 0.97, 0.80, 0.10)
        return
    cv.fill(vgrad('#3a2e28', '#2a201a', 0.0, 1.0))
    _iron_roof(cv, XL, XR, 0.0, 0.18)
    cv.add('#fff4d8', blur(poly([(0.20, 0.18), (0.80, 0.18), (1.0, 0.9), (0.0, 0.9)]), 0.05) * 0.12)
    for x in np.arange(XL + 0.08, XR, 0.25):
        S(cv, rect(x - 0.014, 0.16, x + 0.014, 0.96), hgrad('#8a8e94', '#4a4e54', x - 0.014, x + 0.014), bv=0.005, gl=0.4, sh=0.3)
    for y in (0.30, 0.50):                                                  # two upper galleries with cases
        S(cv, rect(XL, y, XR, y + 0.025), '#3a2a1e', bv=0.004, gl=0.3, sh=0.4)
        for x in np.arange(XL, XR, 0.14):
            bx = glass_case(cv, x + 0.01, y - 0.12, x + 0.13, y, shelves=0)
            for k in range(4):
                cv.over(('#c8a060', '#8a4a2a', '#d8c8a0', '#6a3a22')[(k + int(x * 10)) % 4], ell(bx[0] + (bx[2] - bx[0]) * (0.15 + 0.23 * k), y - 0.05, 0.010, 0.025) * 0.9)
            glass_over(cv, *bx, a=0.15)
    cv.over(vgrad('#6a4a30', '#3a2a1e', 0.90, 1.0), band(0.90, 1.02))
    for (x0, x1) in ((XL + 0.02, 0.28), (0.72, XR - 0.02)):                  # floor cases packed with objects by kind
        bx = glass_case(cv, x0, 0.58, x1, 0.94, shelves=2)
        W = bx[2] - bx[0]
        for k in range(7):
            paddle(cv, bx[0] + W * (0.08 + 0.13 * k), 0.66, 0.10, ang=0)
        for k in range(5):
            basket(cv, bx[0] + W * (0.1 + 0.2 * k), 0.78, 0.05, 0.035, col=('#c89a4a', '#a8742a')[k % 2])
        S(cv, poly([(bx[0] + W * 0.05, 0.86), (bx[2] - W * 0.05, 0.85), (bx[2] - W * 0.12, 0.88), (bx[0] + W * 0.1, 0.885)]), '#7a4a2a', bv=0.004, gl=0.3, sh=0.3)   # a model boat
        glass_over(cv, *bx, a=0.15)
    carved_pole(cv, 0.50, 0.97, 0.86, 0.08)
    for (x, d, c) in ((0.34, 1, '#3a3a4a'), (0.62, -1, '#6a3a3a'), (0.68, -1, '#3a4a3a')):
        figure(cv, x, 0.98, 0.18, d=d, pose='stand' if x != 0.34 else 'point', coat=c, legs='#2a2a2e', skin=SKINS[1], hat='hair')


def _chaillot_splash(cv):
    pass


@wonder('atomic', 'city', tod='day', horizon=0.56, ground='#c8c4b8', people='none', clouds=0.3, splash=_chaillot_splash)
def hz_musee_de_lhomme(cv):
    STN = '#ece4d0'
    if ICON:
        cv.fill(vgrad('#5a8ac8', '#d0e2f0', 0.0, 0.66))
        eiffel(cv, 0.14, 0.62, 0.28, col='#8a7a6a')
        chaillot_wing(cv, 0.96, 0.66, 0.76, 0.50, d=-1, pillars=8)
        terrace = band(0.66, 1.02)
        cv.over(vgrad('#d8d2c4', '#b8b2a4', 0.66, 1.0), terrace)
        S(cv, rect(0.16, 0.74, 0.84, 0.90), vgrad('#6aa8d8', '#2a6aa8', 0.74, 0.90), bv=0.006, gl=0.6, sh=0.3, depth=-1)
        fountain_jets(cv, 0.22, 0.78, 0.82, 0.14, n=8)
        return
    cv.over('#a8b4c0', union(*[rect(x, 0.445 - 0.012 * ((k * 7) % 3), x + 0.05, 0.47) for k, x in enumerate(np.arange(XL, XR, 0.05))]) * 0.8)   # Paris across the river
    eiffel(cv, 0.50, 0.47, 0.36, col='#7a6a5a')
    cv.over(vgrad('#7a9ab0', '#5a7a98', 0.465, 0.50), band(0.465, 0.50))     # the Seine
    cv.over(vgrad('#7aa85a', '#5a8a3a', 0.50, 0.72), band(0.50, 0.72))     # the gardens running down to it
    basin = poly([(0.45, 0.505), (0.55, 0.505), (0.70, 0.70), (0.30, 0.70)])
    S(cv, basin, vgrad('#8ac0e0', '#3a7ab0', 0.5, 0.7), bv=0.004, gl=0.6, sh=0.2, depth=-1)
    for k in range(12):
        t = k / 11
        y = 0.51 + 0.18 * t
        hw = 0.05 + 0.15 * t
        fountain_jets(cv, 0.5 - hw * 0.7, 0.5 + hw * 0.7, y, 0.02 + 0.06 * t, n=3)
    for dd in (-1, 1):
        for k in range(8):
            t = k / 7
            S(cv, ell(0.5 + dd * (0.10 + 0.24 * t), 0.51 + 0.17 * t, 0.012 + 0.03 * t, 0.010 + 0.024 * t), '#4a7a3a', bv=0.004, gl=0.2, sh=0.2, ol=0.3)
    for dd in (-1, 1):
        chaillot_arc_wing(cv, dd)
    terr = band(0.72, 1.02)                                                # the esplanade between the wings
    cv.over(vgrad('#e4dccb', '#c0b8a6', 0.72, 1.0), terr)
    cv.over('#a8a090', lines([((0.5 + k * 0.06, 0.72), (0.5 + k * 0.30, 1.02)) for k in range(-12, 13)], mw(0.006, 0.002)) * terr * 0.35)
    S(cv, rect(XL, 0.70, XR, 0.735), '#ece4d2', bv=0.004, gl=0.3, sh=0.35)   # the parapet
    for x in (-0.06, 0.16, 0.84, 1.06):                                      # gilded bronze statues on the terrace
        S(cv, rect(x - 0.03, 0.62, x + 0.03, 0.72), '#e8e0cc', bv=0.004, gl=0.3, sh=0.3)
        figure(cv, x, 0.62, 0.12, d=1 if x < 0.5 else -1, pose='raise' if x in (0.16, 0.84) else 'stand', coat=GOLD, robe=GOLD, legs=GOLD, skin=GOLD, hat='hair', hatc=GOLD)
    for i, (x, b_, c, h) in enumerate(((0.26, 0.86, '#2a2a3a', 'top'), (0.32, 0.88, '#c83a4a', 'bonnet'), (0.66, 0.85, '#e8e0cc', 'boater'), (0.74, 0.90, '#3a4a6a', 'bowler'),
                                       (-0.12, 0.98, '#5a3a2a', 'boater'), (1.12, 0.97, '#e8a0a8', 'bonnet'), (0.50, 0.95, '#4a5a4a', 'bowler'))):
        figure(cv, x, b_, 0.13 + 0.08 * (b_ - 0.85) / 0.13, d=1 if x < 0.5 else -1, pose='walk', coat=c, legs='#2a2a2e', skin=SKINS[0], hat=h)


def _chaillot_proj(phi, Y, d, hor=0.46, f=0.70, D=0.5):
    """Perspective of a point of the palace's arc (unit radius, seen from D behind its middle) at height Y."""
    X = math.sin(phi) * d
    Z = 1 - math.cos(phi) + D
    return (0.5 + f * X / Z, hor - f * Y / Z)


def chaillot_arc_wing(cv, d, stone='#ece4d0'):
    """One wing of the Palais de Chaillot seen from the esplanade: it sweeps out from beside the viewer and curves
    round towards the river, its colonnade of tall square pillars under a plain attic with a gilded line."""
    P = lambda ph_, Y: _chaillot_proj(ph_, Y, d)
    ph = np.linspace(0.55, 2.2, 48)
    m = poly([P(p, 0.14) for p in ph] + [P(p, -0.30) for p in ph[::-1]])
    S(cv, m, hgrad(lighten(stone, 0.05), darken(stone, 0.14), 0.5 + d * 0.25, 0.5 + d * 0.65), bv=0.004, gl=0.3, sh=0.35)
    holes = [poly([P(p, 0.075), P(p + 0.042, 0.075), P(p + 0.042, -0.24), P(p, -0.24)]) for p in np.arange(0.62, 2.14, 0.072)]
    D(cv, union(*holes), '#5e5e6a', depth=-1)
    cv.over('#c8a040', line([P(p, 0.105) for p in ph], mw(0.008, 0.003)) * 0.9)
    S(cv, poly([P(p, 0.155) for p in ph] + [P(p, 0.135) for p in ph[::-1]]), lighten(stone, 0.06), bv=0.003, gl=0.3, sh=0.2)
    S(cv, poly([P(p, -0.24) for p in ph] + [P(p, -0.30) for p in ph[::-1]]), darken(stone, 0.06), bv=0.003, gl=0.2, sh=0.3)


def _institute_splash(cv):
    pass


@wonder('atomic', 'interior', people='none', national=True, splash=_institute_splash)
def hz_capstone_field_note(cv):
    if ICON:
        cv.fill(vgrad('#6a4a30', '#3a2416', 0.0, 1.0))
        cv.over('#5a3a24', lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.1)], 0.004) * 0.5)
        lectern_register(cv, 0.48, 0.96, 0.86)
        small_figure(cv, 0.15, 0.62, 0.30, wood='#8a5a34')
        microphone(cv, 0.86, 0.62, 0.34)
        return
    cv.fill(vgrad('#6a4a30', '#3a2416', 0.0, 0.70))
    for x0 in np.arange(XL, XR, 0.22):                                       # shelves of journals and boxes of field notes
        if 0.20 < x0 < 0.62:
            continue
        S(cv, rect(x0 + 0.01, 0.06, x0 + 0.20, 0.62), '#4a2e1c', bv=0.006, gl=0.3, sh=0.4)
        for j, y in enumerate(np.arange(0.10, 0.60, 0.10)):
            cv.over(['#8a3a2a', '#2a4a6a', '#6a6a3a', '#c8b48a'][j % 4], union(*[rect(x, y, x + 0.010, y + 0.08) for x in np.arange(x0 + 0.02, x0 + 0.19, 0.013)]) * 0.9)
    world_map(cv, 0.24, 0.08, 0.60, 0.34)
    S(cv, rect(0.64, 0.20, 0.80, 0.62), '#4a2e1c', bv=0.006, gl=0.3, sh=0.4)
    D(cv, rect(0.655, 0.22, 0.785, 0.58), '#6a5040')
    small_figure(cv, 0.70, 0.40, 0.12)
    pot(cv, 0.75, 0.40, 0.08)
    small_figure(cv, 0.72, 0.56, 0.10, wood='#5a3a22')
    glass_over(cv, 0.655, 0.22, 0.785, 0.58)
    cv.over(vgrad('#5a3a22', '#3a2416', 0.62, 1.0), band(0.62, 1.02))
    coats = ['#3a3a4a', '#5a4a3a', '#2a3a4a', '#4a3a3a', '#6a6a5a']
    for (y, sc, xs) in ((0.74, 0.10, np.arange(-0.14, 1.20, 0.13)), (0.92, 0.17, np.arange(-0.12, 1.22, 0.24))):
        busts(cv, list(xs), y - sc * 0.15, sc, coats, hats=('hair', 'bun', 'hair', 'long'), dim=0.1 if y < 0.8 else 0.0)
        top = poly([(XL, y - sc * 0.20), (XR, y - sc * 0.20), (XR, y + sc * 0.05), (XL, y + sc * 0.05)])
        S(cv, top, vgrad('#7a4a28', '#5a3418', y - sc * 0.2, y + sc * 0.05), bv=0.006, gl=0.4, sh=0.4)
        cv.over('#3a2416', band(y + sc * 0.05, y + sc * 0.6) * 0.9)
        for i, x in enumerate(xs):
            green_lamp(cv, x + sc * 0.62, y - sc * 0.42, sc * 0.20)
            S(cv, rect(x + sc * 0.58, y - sc * 0.42, x + sc * 0.66, y - sc * 0.20), BRASS, bv=0.002, gl=0.6, sh=0.2)
            cv.add('#fff0b0', blur(ell(x + sc * 0.62, y - sc * 0.12, sc * 0.5, sc * 0.10), 0.02) * 0.35)
            nb = poly([(x - sc * 0.32, y - sc * 0.18), (x + sc * 0.32, y - sc * 0.18), (x + sc * 0.36, y - sc * 0.02), (x - sc * 0.36, y - sc * 0.02)])
            S(cv, nb, '#f4ecd4' if i % 3 else '#d8d0bc', bv=0.002, gl=0.3, sh=0.25, ol=0.4)
            cv.over('#6a5a40', line([(x, y - sc * 0.18), (x, y - sc * 0.02)], mw(0.004, 0.0015)) * 0.7)
            if i % 3 == 1:
                S(cv, rect(x - sc * 0.26, y - sc * 0.15, x - sc * 0.06, y - sc * 0.05), '#7a7a70', bv=0.002, gl=0.3, sh=0.1)
    cv.add('#fff0c0', blur(rect(XL, 0.0, XR, 0.6), 0.1) * 0.04)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jn', procs=4)
