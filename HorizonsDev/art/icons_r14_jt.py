"""Round 14 "Cavalcade" - batch JT (the Tile: roofs and roofing): 4 technology icons, 10 building icons, 2 World Wonders
and the capstone National Wonder (icon 64 + splash 720 x 480 from ONE scene each), of
content/r14/staging/JT/_work/art_JT.tsv. Painter r14-art-t2, 2026-12-06.

    python icons_r14_jt.py [ids] --procs 4                                                         -> out/r14_jt/icon
    $env:PAINT_MODE='splash'; python icons_r14_jt.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jt/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob                                   # noqa: F401
from icons_r11_wm import figure, smoke, tex                         # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
TERRA = '#b8583a'
OAK = '#8a5a32'
LEAD = '#8a9098'


# ===================================================================================== helpers
def grid_m(dy, dx=None, w=None, slope=0.0, stagger=True):
    """Course lines (every dy) and staggered joints (every dx) over the whole canvas, as a mask."""
    w = w or mw(0.005, 0.0022)
    yy = YN + slope * XN
    h = (np.abs(((yy / dy) % 1.0) - 0.5) > 0.5 - w / dy / 2).astype(float)
    if not dx:
        return h
    row = np.floor(yy / dy)
    xx = XN + ((row % 2) * dx / 2 if stagger else 0)
    v = (np.abs(((xx / dx) % 1.0) - 0.5) > 0.5 - w / dx / 2).astype(float)
    return np.clip(h + v, 0, 1)


def ribs_m(dx, w=None):
    """Vertical ribs every dx (the imbrices of a Roman roof seen from the front)."""
    w = w or mw(0.012, 0.005)
    return (np.abs(((XN / dx) % 1.0) - 0.5) > 0.5 - w / dx / 2).astype(float)


def beam(cv, p, q, w, col, gl=0.35):
    S(cv, line([p, q], w, round_caps=False), col, bv=w * 0.35, gl=gl, sh=0.35, ol=0.6)


def lozenge(cv, m, p=0.07, k=1.4):
    """The glazed tiles of Burgundy: a yellow lattice of lozenges filled green, red and black-brown, inner lozenges."""
    u = (XN * k + YN) / p
    v = (XN * k - YN) / p
    iu, iv = np.floor(u), np.floor(v)
    fu, fv = u - iu, v - iv
    cv.over('#7a3a1e', m)
    cells = ((iu % 2) * 2 + (iv % 2))
    for c, col in ((0, '#2f6e3a'), (1, '#b83228'), (2, '#b83228'), (3, '#2a2018')):
        cv.over(col, m * (cells == c))
    inner = ((np.abs(fu - 0.58) < 0.16) & (np.abs(fv - 0.58) < 0.16)).astype(float)
    cv.over('#e8b830', m * inner * (cells == 3))
    lat = ((fu < 0.17) | (fv < 0.17)).astype(float)
    cv.over('#e8b830', m * lat)
    cv.mul(m * grid_m(p * 0.18, p * 0.28, w=mw(0.003, 0.0012)), 0.25)           # the small tiles
    cv.add('#ffffff', m * blur(poly([(-0.5, 0.9), (0.2, 0.0), (0.35, 0.0), (-0.35, 0.9)]), 0.05) * 0.12)   # glaze sheen


def trowel_hammer(cv, cx, cy, s, col=GOLD):
    """The tilers' arms: a trowel and a lath hammer crossed (a carved and gilded emblem)."""
    S(cv, poly(tp([(-0.03, 0.42), (0.03, 0.42), (0.03, 0.0), (-0.03, 0.0)], cx, cy, s, 40)), '#6a3a1a', bv=0.006, sh=0.3)
    S(cv, poly(tp([(0.0, 0.0), (0.2, -0.12), (0.0, -0.48), (-0.2, -0.12)], cx, cy, s, 40)), col, bv=0.012, gl=0.7, sh=0.35)
    S(cv, poly(tp([(-0.03, 0.45), (0.03, 0.45), (0.03, -0.25), (-0.03, -0.25)], cx, cy, s, -40)), '#6a3a1a', bv=0.006, sh=0.3)
    S(cv, poly(tp([(-0.2, -0.24), (0.22, -0.24), (0.26, -0.32), (0.22, -0.38), (-0.12, -0.38), (-0.22, -0.30)], cx, cy, s, -40)), col, bv=0.01, gl=0.7, sh=0.35)


# ===================================================================================== technologies (4)
@tech('classical')
def hz_tech_roof_tiles(cv):
    """A curved imbrex resting across the joint of two flanged flat tegulae."""
    for (x0, x1, t0, t1) in ((0.08, 0.50, 0.16, 0.48), (0.50, 0.92, 0.52, 0.84)):
        m = poly([(x0, 0.84), (x1, 0.84), (t1, 0.18), (t0, 0.18)])
        S(cv, m, vgrad('#c86a48', '#8a3a24', 0.18, 0.84), bv=0.012, gl=0.25, sh=0.45)
        tex(cv, m, 0.18, 40)
    for (a, b, k) in ((0.08, 0.16, 1), (0.92, 0.84, -1)):              # the raised flanges on the outer edges
        D(cv, poly([(a, 0.84), (a + k * 0.05, 0.84), (b + k * 0.04, 0.18), (b, 0.18)]), '#d8825e', bv=0.01, gl=0.45)
    im = poly([(0.38, 0.90), (0.62, 0.90), (0.57, 0.14), (0.43, 0.14)])
    S(cv, im, hgrad('#f0a47a', '#74301c', 0.40, 0.60), bv=0.06, gl=0.6, sh=0.5)
    S(cv, union(ell(0.5, 0.90, 0.12, 0.06) * band(-9, 0.90)), '#c86a48', bv=0.01, gl=0.3, sh=0.2)
    D(cv, ell(0.5, 0.905, 0.085, 0.042) * band(-9, 0.905), '#3a160a', depth=-1)   # the hollow end of the imbrex


@tech('classical')
def hz_tech_roof_trusses(cv):
    """A king-post truss: tie beam, rafters, king post and two struts, before a sky disc."""
    S(cv, ell(0.5, 0.50, 0.40), rgrad(0.42, 0.38, 0.55, '#d8ecf8', '#6a9ac4'), bv=0.03, gl=0.3, sh=0.35)
    pale = '#d8b07a'
    beam(cv, (0.5, 0.20), (0.5, 0.75), 0.06, pale)
    for k in (-1, 1):
        beam(cv, (0.5 + k * 0.015, 0.68), (0.5 + k * 0.215, 0.44), 0.045, pale)
    beam(cv, (0.03, 0.77), (0.97, 0.77), 0.075, OAK)
    for k in (-1, 1):
        beam(cv, (0.5 + k * 0.43, 0.75), (0.5, 0.14), 0.065, OAK)
    D(cv, union(rect(0.46, 0.73, 0.54, 0.81), rect(0.45, 0.15, 0.55, 0.22), rect(0.07, 0.73, 0.13, 0.81), rect(0.87, 0.73, 0.93, 0.81)), '#2a2a30', bv=0.004, gl=0.5)


@tech('medieval')
def hz_tech_lead_roofing(cv):
    """A sheet of lead rolled back on the boards of a roof below its ridge; a bossing mallet beside it."""
    deck = poly([(0.06, 0.88), (0.94, 0.88), (0.80, 0.22), (0.20, 0.22)])
    S(cv, deck, vgrad('#c89a64', '#8a6038', 0.22, 0.88), bv=0.01, gl=0.2, sh=0.45)
    cv.over('#5a3a1e', lines([((0.20 - 0.14 * t, 0.22 + 0.66 * t), (0.80 + 0.14 * t, 0.22 + 0.66 * t)) for t in np.linspace(0.08, 0.92, 9)], mw(0.006, 0.0025)) * deck * 0.6)
    S(cv, rrect(0.14, 0.12, 0.86, 0.22, 0.05), vgrad('#a87a48', '#6a4426', 0.12, 0.22), bv=0.03, gl=0.4, sh=0.4)      # the ridge roll
    sheet = poly([(0.10, 0.88), (0.90, 0.88), (0.79, 0.44), (0.21, 0.44)])
    S(cv, sheet, vgrad('#a8b0bc', '#6a7280', 0.44, 0.88), bv=0.008, gl=0.5, sh=0.4)
    for x0, x1 in ((0.34, 0.37), (0.63, 0.66)):                                 # the wood-cored rolls of the joints
        S(cv, poly([(x0 - 0.04 * (x0 < 0.5) + 0.04 * (x0 > 0.5), 0.88), (x1 - 0.04 * (x0 < 0.5) + 0.04 * (x0 > 0.5), 0.88), (x1, 0.44), (x0, 0.44)]), '#b8c0cc', bv=0.01, gl=0.6, sh=0.2)
    S(cv, union(rect(0.20, 0.36, 0.80, 0.46), ell(0.20, 0.41, 0.03, 0.05), ell(0.80, 0.41, 0.03, 0.05)), vgrad('#c8d0dc', '#4a5262', 0.36, 0.46), bv=0.03, gl=0.8, sh=0.4)
    S(cv, ring(0.80, 0.41, 0.022, 0.036, mw(0.01, 0.004)), '#5a6272', bv=0.004, sh=0)
    S(cv, poly(tp([(-0.03, -0.05), (0.03, -0.05), (0.03, 0.45), (-0.03, 0.45)], 0.74, 0.60, 0.40, 35)), '#8a5a32', bv=0.008, gl=0.4, sh=0.4)   # the mallet
    S(cv, rot(rrect(0.60, 0.53, 0.78, 0.63, 0.04), 35, 0.69, 0.58), vgrad('#e0c084', '#9a6a34', 0.53, 0.63), bv=0.03, gl=0.5, sh=0.45)


@tech('renaissance')
def hz_tech_slate_quarrying(cv):
    """A block of slate with its cleavage, a stack of split slates and a splitting chisel across them."""
    S(cv, rect(0.08, 0.44, 0.44, 0.86), vgrad('#5a6478', '#3a4252', 0.44, 0.86), bv=0.01, gl=0.2, sh=0.45)
    S(cv, poly([(0.08, 0.44), (0.18, 0.34), (0.54, 0.34), (0.44, 0.44)]), '#7a8498', bv=0.01, gl=0.3, sh=0)
    S(cv, poly([(0.44, 0.44), (0.54, 0.34), (0.54, 0.76), (0.44, 0.86)]), '#3a4050', bv=0.01, gl=0.15, sh=0)
    cv.over('#262a34', lines([((0.08, y), (0.44, y)) for y in np.arange(0.48, 0.86, 0.04)] + [((0.44, y), (0.54, y - 0.10)) for y in np.arange(0.48, 0.86, 0.04)], mw(0.006, 0.0025)) * 0.7)
    for i in range(6):                                                         # the split slates
        y = 0.88 - i * 0.035
        col = ('#6a7288', '#6a6680')[i % 2]
        x0 = 0.52 + 0.012 * (i % 3)
        S(cv, poly([(x0, y), (x0 + 0.34, y), (x0 + 0.40, y - 0.06), (x0 + 0.06, y - 0.06)]), col, bv=0.006, gl=0.5, sh=0.3, ol=0.6)
        D(cv, rect(x0, y, x0 + 0.34, y + 0.012), darken(col, 0.3))
    S(cv, poly(tp([(-0.48, -0.025), (0.18, -0.03), (0.46, -0.08), (0.48, 0.08), (0.18, 0.03), (-0.48, 0.025)], 0.60, 0.56, 0.66, 24)),
      hgrad('#2a2a30', '#9aa4b0', 0.3, 0.9), bv=0.012, gl=0.8, sh=0.45)


# ===================================================================================== buildings (10)
@building('classical', 'country', tod='dusk')
def hz_tile_kiln(cv):
    """A squat round clay kiln with its fire-mouth glowing; curved tiles stacked to dry beside it."""
    cx, base = 0.38, 0.86
    body = union(rect(cx - 0.27, 0.58, cx + 0.27, base), ell(cx, 0.58, 0.27, 0.24) * band(-9, 0.585))
    S(cv, body, vgrad('#d08250', '#7a3e22', 0.34, base), bv=0.035, gl=0.25, sh=0.45)
    tex(cv, body, 0.22, 36)
    cv.over('#6a3018', arc(cx, 0.60, 0.27, 0.22, 200, 340, mw(0.008, 0.003)) * 0.5)
    S(cv, rect(cx - 0.05, 0.31, cx + 0.05, 0.37), '#8a4a2a', bv=0.01, sh=0.2)
    smoke(cv, cx + 0.02, 0.24, 0.05, n=4, col='#a8a098', a=0.6, drift=(0.02, -0.05))
    mouth = union(rect(cx - 0.085, 0.74, cx + 0.085, base), ell(cx, 0.74, 0.085, 0.065))
    D(cv, mouth, '#1a0804', depth=-1)
    cv.glow(ell(cx, 0.81, 0.07, 0.05), '#ff8a2a', 0.06, 1.0)
    K.flame(cv, cx, base - 0.005, 0.10)
    for j, x in enumerate((0.73, 0.88)):
        for r in range(6):
            y = base + 0.01 - r * 0.042
            m = sub(ell(x, y, 0.065, 0.05), ell(x, y + 0.01, 0.04, 0.032)) * band(-9, y)
            S(cv, m, '#d89060' if (r + j) % 2 else '#c47648', bv=0.006, gl=0.3, sh=0.25, ol=0.55)


@building('classical', 'town', tod='day')
def hz_tilers_yard(cv):
    """A roof half tiled: red tiles on the left, bare battens on the right; ladder at the eaves, a handcart of tiles."""
    S(cv, rect(0.10, 0.56, 0.74, 0.86), vgrad('#efe4c8', '#c8b894', 0.56, 0.86), bv=0.008, sh=0.4)
    D(cv, union(rect(0.20, 0.64, 0.25, 0.74), rect(0.58, 0.64, 0.63, 0.74), rect(0.38, 0.68, 0.46, 0.86)), '#3a2a1c', depth=-1)
    roof = poly([(0.06, 0.57), (0.78, 0.57), (0.70, 0.26), (0.14, 0.26)])
    S(cv, roof, '#3a281a', bv=0.01, sh=0.35)
    left = roof * (XN < 0.42)
    cv.over(vgrad('#d06a44', '#9a4228', 0.26, 0.57), left)
    cv.over('#e48a62', ribs_m(0.04) * left * 0.8)
    cv.mul(left * grid_m(0.045, w=mw(0.006, 0.0025)), 0.35)
    right = roof * (XN >= 0.42)
    cv.over('#c8a070', lines([((0.14, y), (0.80, y)) for y in np.arange(0.29, 0.57, 0.035)], mw(0.010, 0.004)) * right)
    D(cv, rect(0.414, 0.26, 0.426, 0.57), '#5a2a18')
    for t in (0.0, 1.0):                                                       # the ladder
        thin(cv, line([(0.50 + t * 0.07, 0.92), (0.47 + t * 0.07, 0.40)], mw(0.014, 0.005)), '#c8a070', sh=0.3)
    cv.over('#a8804e', lines([((0.50 - 0.03 * k / 0.52 + 0.0, 0.92 - k), (0.57 - 0.03 * k / 0.52, 0.92 - k)) for k in np.arange(0.05, 0.52, 0.06)], mw(0.010, 0.004)))
    wheel(cv, 0.84, 0.88, 0.06, col='#7a5030', spokes=8)                       # the handcart
    S(cv, poly([(0.70, 0.80), (0.96, 0.80), (0.94, 0.86), (0.72, 0.86)]), '#9a6a3a', bv=0.008, sh=0.35)
    thin(cv, line([(0.70, 0.82), (0.60, 0.90)], mw(0.014, 0.005)), '#7a5030', sh=0.3)
    for r in range(3):
        for c in range(3):
            x, y = 0.76 + c * 0.065, 0.80 - r * 0.03
            S(cv, sub(ell(x, y, 0.034, 0.028), ell(x, y + 0.006, 0.02, 0.016)) * band(-9, y), '#c8603a', bv=0.004, gl=0.3, sh=0.2, ol=0.55)


@building('classical', 'workshop')
def hz_antefix_workshop(cv):
    """A painted terracotta antefix: a palmette framing a staring Gorgon face, on the modeller's bench."""
    S(cv, rect(-0.1, 0.84, 1.1, 0.92), '#7a5030', bv=0.01, gl=0.25, sh=0.4)
    cx, cy = 0.48, 0.50
    plate = union(ell(cx, cy, 0.36, 0.38) * band(-9, cy + 0.06), rect(cx - 0.20, cy, cx + 0.20, 0.85))
    S(cv, plate, vgrad('#e8c49a', '#b8784a', 0.12, 0.85), bv=0.02, gl=0.3, sh=0.5)
    for i, a in enumerate(np.linspace(196, 344, 11)):                         # the palmette (anthemion) lobes
        r = math.radians(a)
        lx, ly = cx + math.cos(r) * 0.25, cy + math.sin(r) * 0.25
        D(cv, rot(ell(lx, ly, 0.10, 0.032), -a, lx, ly), '#1e1a18' if i % 2 else '#a83224', bv=0.008, gl=0.3)
    face = ell(cx, cy + 0.12, 0.17, 0.18)
    S(cv, face, rgrad(cx - 0.04, cy + 0.06, 0.22, '#f4dcb4', '#c8946a'), bv=0.03, gl=0.3, sh=0.3)
    for a in np.linspace(205, 335, 7):                                         # snake curls along the brow
        r = math.radians(a)
        D(cv, ring(cx + math.cos(r) * 0.165, cy + 0.12 + math.sin(r) * 0.175, 0.026, 0.026, mw(0.012, 0.005)), '#1e1a18', bv=0.004)
    for k in (-1, 1):
        D(cv, ell(cx + k * 0.068, cy + 0.10, 0.045, 0.038), '#fff8ea')
        D(cv, ell(cx + k * 0.064, cy + 0.105, 0.022), '#1e1a18')
        D(cv, line([(cx + k * 0.025, cy + 0.065), (cx + k * 0.115, cy + 0.045)], mw(0.016, 0.006)), '#3a2018')
    D(cv, union(ell(cx, cy + 0.215, 0.10, 0.04), rect(cx - 0.10, cy + 0.19, cx + 0.10, cy + 0.215)), '#3a1410', depth=-1)
    D(cv, union(ell(cx, cy + 0.26, 0.035, 0.05)), '#c83a30')                  # the tongue
    for k in (-1, 1):
        D(cv, poly([(cx + k * 0.06, cy + 0.19), (cx + k * 0.075, cy + 0.25), (cx + k * 0.09, cy + 0.19)]), '#fff8ea')
    S(cv, ell(cx, cy + 0.15, 0.022, 0.03), '#d8a47a', bv=0.006, sh=0)        # nose
    S(cv, union(rect(0.80, 0.70, 0.90, 0.84), ell(0.85, 0.70, 0.05, 0.015)), '#2a2420', bv=0.008, gl=0.5, sh=0.4)   # pot of black slip
    thin(cv, line([(0.86, 0.72), (0.94, 0.54)], mw(0.014, 0.005)), '#c8a070', sh=0.3)


@building('classical', 'meadow', tod='day')
def hz_carpenters_framing_yard(cv):
    """A full-size truss lying flat on trestles; a carpenter cuts its assembly mark with a chisel."""
    def trestle(x, top, h, w):
        for k in (-1, 1):
            thin(cv, line([(x + k * w * 0.2, top), (x + k * w * 0.5, top + h)], mw(0.016, 0.006)), '#7a5030', sh=0.35)
        S(cv, rect(x - w * 0.55, top - 0.012, x + w * 0.55, top + 0.004), '#9a6a3a', bv=0.004, sh=0.3)
    trestle(0.50, 0.53, 0.10, 0.10)
    for x in (0.22, 0.74):
        trestle(x, 0.73, 0.16, 0.16)
    pale = '#e0bc84'
    beam(cv, (0.50, 0.70), (0.50, 0.52), 0.035, pale)
    for k in (-1, 1):
        beam(cv, (0.5 + k * 0.02, 0.68), (0.5 + k * 0.22, 0.60), 0.03, pale)
        beam(cv, (0.5 + k * 0.45, 0.71), (0.5, 0.50), 0.04, pale)
    beam(cv, (0.03, 0.72), (0.97, 0.72), 0.05, '#d0a86e')
    cv.over('#5a3a1e', lines([((0.57, 0.715), (0.57, 0.735)), ((0.59, 0.715), (0.59, 0.735)), ((0.61, 0.715), (0.62, 0.735))], mw(0.006, 0.0025)))   # the scribed mark
    P = figure(cv, 0.80, 0.95, 0.36, d=-1, pose='work', coat='#b8763a', legs='#5a4030', hat='hair')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx - 0.05, hy + 0.06)], mw(0.014, 0.005)), '#8a8e96', sh=0.2)
    S(cv, rrect(hx - 0.03, hy - 0.08, hx + 0.02, hy - 0.04, 0.01), '#8a5a32', bv=0.006, sh=0.2)
    for i in range(3):                                                         # a stack of squared timbers
        S(cv, rect(0.06, 0.88 - i * 0.03, 0.40, 0.91 - i * 0.03), '#c8986a', bv=0.006, gl=0.3, sh=0.3)


@building('classical', 'country', tod='day')
def hz_great_barn(cv):
    """A long stone barn under a vast steep roof of stone slates, its tall arched cart porch in the side."""
    stone, slate = '#dcb478', '#6e7680'
    wall = rect(0.03, 0.62, 0.97, 0.87)
    S(cv, wall, vgrad(lighten(stone, 0.08), darken(stone, 0.15), 0.62, 0.87), bv=0.01, sh=0.4)
    cv.mul(wall * grid_m(0.035, 0.07), 0.2)
    roof = poly([(0.01, 0.635), (0.99, 0.635), (0.93, 0.18), (0.07, 0.18)])
    S(cv, roof, vgrad(lighten(slate, 0.14), darken(slate, 0.2), 0.18, 0.635), bv=0.012, gl=0.2, sh=0.35)
    cv.mul(roof * grid_m(0.03, 0.05, w=mw(0.005, 0.002)), 0.3)
    for x in (0.12, 0.26, 0.74, 0.88):                                         # buttresses
        S(cv, poly([(x - 0.025, 0.87), (x + 0.025, 0.87), (x + 0.025, 0.72), (x, 0.66), (x - 0.025, 0.66)]), lighten(stone, 0.04), bv=0.006, sh=0.3)
    D(cv, union(*[rect(x - 0.008, 0.68, x + 0.008, 0.76) for x in (0.19, 0.33, 0.67, 0.81)]), '#3a2a1c', depth=-1)
    porch = rect(0.37, 0.46, 0.63, 0.89)
    S(cv, porch, vgrad(lighten(stone, 0.1), darken(stone, 0.12), 0.46, 0.89), bv=0.01, sh=0.45)
    cv.mul(porch * grid_m(0.035, 0.07), 0.2)
    S(cv, poly([(0.34, 0.47), (0.50, 0.26), (0.66, 0.47)]), vgrad(lighten(slate, 0.1), darken(slate, 0.15), 0.26, 0.47), bv=0.01, sh=0.35)
    door = union(rect(0.42, 0.62, 0.58, 0.89), ell(0.50, 0.62, 0.08, 0.075) * band(-9, 0.62))
    D(cv, door, '#5a3a20', depth=-1)
    cv.over('#3a2414', lines([((x, 0.56), (x, 0.89)) for x in (0.46, 0.50, 0.54)], mw(0.006, 0.0025)) * door * 0.7)


@building('medieval', 'town', tod='day')
def hz_plumbery(cv):
    """A cast lead cistern under a rainwater head and downpipe; the plumber's ladle of molten lead on its brazier."""
    wall = rect(-0.1, 0.0, 1.1, 0.84)
    cv.over(vgrad('#b4583c', '#7a3424', 0.0, 0.84), wall)
    cv.mul(wall * grid_m(0.035, 0.08), 0.35)
    S(cv, rect(-0.1, 0.84, 1.1, 1.1), '#8a8478', bv=0.006, sh=0.2)
    S(cv, poly([(0.52, 0.10), (0.80, 0.10), (0.76, 0.24), (0.56, 0.24)]), vgrad('#a8b0bc', '#5a6270', 0.10, 0.24), bv=0.012, gl=0.6, sh=0.45)   # rainwater head
    D(cv, union(ell(0.60, 0.17, 0.02), ell(0.72, 0.17, 0.02), ell(0.66, 0.15, 0.022)), '#c8d0da')
    S(cv, rect(0.635, 0.23, 0.685, 0.50), hgrad('#b8c0cc', '#5a6270', 0.635, 0.685), bv=0.01, gl=0.6, sh=0.4)
    D(cv, union(rect(0.625, 0.32, 0.695, 0.34), rect(0.625, 0.42, 0.695, 0.44)), '#3a4250')
    cis = rect(0.24, 0.50, 0.92, 0.86)
    S(cv, cis, vgrad('#aab2be', '#5e6674', 0.50, 0.86), bv=0.016, gl=0.4, sh=0.5)
    S(cv, rect(0.22, 0.48, 0.94, 0.53), '#9aa2ae', bv=0.008, gl=0.5, sh=0.3)
    D(cv, sub(rect(0.27, 0.56, 0.89, 0.82), rect(0.29, 0.58, 0.87, 0.80)), '#c8d0da')
    for x in (0.38, 0.58, 0.78):                                               # cast rosettes
        D(cv, union(*[ell(x + 0.035 * math.cos(a), 0.69 + 0.035 * math.sin(a), 0.018) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], ell(x, 0.69, 0.02)), '#c8d0da', bv=0.006, gl=0.6)
    S(cv, union(rect(0.04, 0.72, 0.18, 0.86), ell(0.11, 0.72, 0.07, 0.02)), '#2a2624', bv=0.01, gl=0.3, sh=0.4)   # brazier
    cv.glow(ell(0.11, 0.72, 0.06, 0.02), '#ff8a2a', 0.04, 0.9)
    S(cv, ell(0.11, 0.70, 0.045, 0.022), '#c8ccd4', bv=0.008, gl=0.8, sh=0.2)
    thin(cv, line([(0.15, 0.70), (0.24, 0.62)], mw(0.014, 0.005)), '#2a2624', sh=0.2)


@building('medieval', 'country', tod='day')
def hz_spire_wrights_lodge(cv):
    """A slender lead-covered timber spire rising from a steep church roof, its scaffold still round its foot."""
    S(cv, rect(-0.1, 0.76, 1.1, 0.92), vgrad('#d8ccb0', '#a8987a', 0.76, 0.92), bv=0.008, sh=0.3)
    S(cv, poly([(-0.1, 0.77), (1.1, 0.77), (1.0, 0.56), (0.0, 0.56)]), vgrad('#5a6270', '#3a404c', 0.56, 0.77), bv=0.01, sh=0.35)
    S(cv, rect(0.39, 0.50, 0.61, 0.64), vgrad('#c8b48e', '#8a7a5c', 0.50, 0.64), bv=0.008, sh=0.35)
    D(cv, union(rect(0.42, 0.53, 0.47, 0.62), rect(0.53, 0.53, 0.58, 0.62)), '#2a2420', depth=-1)
    sp = poly([(0.385, 0.51), (0.5, 0.11), (0.615, 0.51)])
    S(cv, sp, hgrad('#eef0f4', '#6a7280', 0.385, 0.615), bv=0.014, gl=0.7, sh=0.45)
    cv.over('#5a626e', lines([((0.5 - 0.115 * t, 0.11 + 0.40 * t), (0.5, 0.11 + 0.40 * t + 0.05)) for t in np.linspace(0.15, 0.95, 8)] +
                           [((0.5 + 0.115 * t, 0.11 + 0.40 * t), (0.5, 0.11 + 0.40 * t + 0.05)) for t in np.linspace(0.15, 0.95, 8)], mw(0.006, 0.0025)) * sp * 0.6)
    S(cv, union(rect(0.492, 0.05, 0.508, 0.13), rect(0.475, 0.075, 0.525, 0.09)), '#d8b04a', bv=0.004, gl=0.7, sh=0.2)
    for x in (0.33, 0.67):                                                     # the scaffold
        thin(cv, line([(x, 0.66), (x, 0.30)], mw(0.018, 0.007)), '#b88a52', sh=0.3)
    cv.over('#b88a52', lines([((0.31, y), (0.69, y)) for y in (0.36, 0.48)], mw(0.016, 0.006)))
    for x in (0.12, 0.88):
        S(cv, union(rect(x - 0.05, 0.68, x + 0.05, 0.78)), '#c8b48e', bv=0.006, sh=0.3)
        D(cv, union(rect(x - 0.012, 0.70, x + 0.012, 0.76), ell(x, 0.70, 0.012)), '#2a2420', depth=-1)


@building('renaissance', 'mountain', tod='day')
def hz_slate_quarry(cv):
    """One tall cliff face of dark split slate, a rubble tip beside it, a loaded wagon and stacked roofing slates in front."""
    face = poly([(-0.1, 0.66), (-0.1, 0.20), (0.08, 0.14), (0.22, 0.18), (0.38, 0.10), (0.56, 0.15), (0.72, 0.09), (0.88, 0.16), (1.1, 0.12), (1.1, 0.66)])
    S(cv, union(face, shift(face, 0, -0.025)) * band(-9, 0.3), vgrad('#7a9a5a', '#5a7a3a', 0.06, 0.2), bv=0.01, sh=0.2)   # turf on the brow
    S(cv, face, vgrad('#4e5468', '#2a2c3a', 0.10, 0.66), bv=0.012, gl=0.2, sh=0.4, ol=0.6)
    cv.over('#1a1c28', lines([((x, 0.08), (x + 0.10, 0.68)) for x in np.arange(-0.2, 1.1, 0.045)], mw(0.006, 0.0025)) * face * 0.55)   # cleavage
    cv.over('#1a1c28', lines([((-0.1, y), (1.1, y + 0.02)) for y in (0.30, 0.44, 0.56)], mw(0.008, 0.003)) * face * 0.6)                # bedding
    for (x0, y0, y1, w) in ((0.14, 0.22, 0.50, 0.035), (0.20, 0.30, 0.62, 0.025), (0.50, 0.16, 0.42, 0.03), (0.70, 0.30, 0.64, 0.04), (0.78, 0.20, 0.44, 0.02)):
        s = (y1 - y0) / 6                                                      # fresh split faces along the cleavage
        D(cv, poly([(x0, y0), (x0 + w, y0 + 0.01), (x0 + w + s, y1), (x0 + s, y1 - 0.02)]) * face, '#5c6380', bv=0.004, gl=0.7)
    S(cv, rect(-0.1, 0.64, 1.1, 1.1), vgrad('#7a7a70', '#5a5a52', 0.64, 1.0), bv=0.004, sh=0.2)   # the quarry floor
    tip = blob([(-0.12, 0.90), (-0.06, 0.62), (0.08, 0.50), (0.22, 0.58), (0.36, 0.82), (0.40, 0.92)])
    S(cv, tip, vgrad('#5a5e70', '#34364a', 0.50, 0.92), bv=0.012, gl=0.15, sh=0.35)                # the rubble tip
    rng = np.random.default_rng(4)
    chips = [poly(tp([(-1, -0.5), (1, -0.7), (0.8, 0.6), (-0.9, 0.5)], x, y, 0.012, a)) for x, y, a in zip(rng.uniform(-0.05, 0.36, 40), rng.uniform(0.60, 0.90, 40), rng.uniform(0, 180, 40))]
    cv.over('#8a8ea0', union(*chips) * tip * 0.8)
    cv.over('#3a3028', lines([((0.0, 0.80), (1.1, 0.78)), ((0.0, 0.84), (1.1, 0.82))], mw(0.008, 0.003)))   # the rails
    S(cv, poly([(0.36, 0.66), (0.62, 0.66), (0.60, 0.78), (0.38, 0.78)]), '#7a5a3a', bv=0.008, gl=0.3, sh=0.4)   # the wagon
    for x in (0.42, 0.50, 0.56):
        S(cv, rect(x - 0.035, 0.60 + 0.02 * (x == 0.50), x + 0.035, 0.67), vgrad('#5a6278', '#3a3e50', 0.58, 0.67), bv=0.004, gl=0.5, sh=0.3)
    for x in (0.42, 0.56):
        S(cv, ell(x, 0.80, 0.03), '#2a2a30', bv=0.006, gl=0.5, sh=0.3)
        D(cv, ell(x, 0.80, 0.01), '#8a8a90')
    for sx in (0.68, 0.84):                                                     # roofing slates stacked on edge
        for i in range(9):
            x = sx + i * 0.015
            S(cv, poly([(x, 0.95), (x + 0.010, 0.95), (x + 0.022, 0.76), (x + 0.012, 0.76)]), ('#5a6276', '#4a5064', '#665e78')[i % 3], bv=0.002, gl=0.5, sh=0.25, ol=0.5)


@building('renaissance', 'country', tod='day')
def hz_slaters_yard(cv):
    """A slate trimmed square on a low dressing bench with a broad slater's knife; scaffold poles behind."""
    for x in (0.12, 0.46, 0.80):
        thin(cv, line([(x, 0.86), (x, 0.08)], mw(0.016, 0.006)), '#a8804e', sh=0.3)
    cv.over('#9a7444', lines([((0.06, y), (0.90, y)) for y in (0.20, 0.42)], mw(0.014, 0.005)))
    S(cv, rect(0.06, 0.40, 0.90, 0.44), '#c89a64', bv=0.006, sh=0.35)
    for i in range(4):
        S(cv, rect(0.56 + i * 0.07, 0.34, 0.62 + i * 0.07, 0.40), '#5a6276', bv=0.004, gl=0.4, sh=0.2)
    S(cv, rect(0.10, 0.70, 0.66, 0.75), '#9a6a3a', bv=0.008, gl=0.3, sh=0.4)   # the bench
    for x in (0.14, 0.62):
        thin(cv, line([(x, 0.75), (x, 0.88)], mw(0.016, 0.006)), '#7a5030', sh=0.3)
    D(cv, rect(0.36, 0.695, 0.46, 0.705), '#3a3a40')
    S(cv, poly([(0.26, 0.70), (0.46, 0.70), (0.47, 0.58), (0.27, 0.58)]), vgrad('#7a849a', '#4a5266', 0.58, 0.70), bv=0.006, gl=0.6, sh=0.35)
    P = figure(cv, 0.62, 0.95, 0.44, d=-1, pose='raise', coat='#9a5a2a', legs='#3a3430', hat='cap', hatc='#3a3028')
    hx, hy = P['a1'][1]
    S(cv, poly(tp([(-0.03, 0.0), (0.03, 0.0), (0.05, 0.36), (-0.06, 0.40)], hx, hy, 0.5, 40)), hgrad('#d8dee6', '#6a7280', hx - 0.1, hx), bv=0.008, gl=0.8, sh=0.35)
    for i in range(5):
        S(cv, rect(0.70 + 0.004 * i, 0.90 - i * 0.02, 0.92 + 0.004 * i, 0.915 - i * 0.02), ('#5a6276', '#665e78')[i % 2], bv=0.004, gl=0.4, sh=0.25)


@building('renaissance', 'industrial', tod='day')
def hz_roofing_tile_works(cv):
    """A heavy iron fly press stamping an orange interlocking tile; the works' chimney behind."""
    S(cv, rect(0.74, 0.08, 0.86, 0.86), vgrad('#b45a3a', '#7a3424', 0.08, 0.86), bv=0.01, sh=0.35)
    cv.mul(rect(0.74, 0.08, 0.86, 0.86) * grid_m(0.03, 0.05), 0.3)
    smoke(cv, 0.82, 0.02, 0.05, n=4, col='#8a8478', a=0.6, drift=(0.03, -0.02))
    iron = '#3a3c44'
    S(cv, rect(0.10, 0.76, 0.66, 0.90), iron, bv=0.012, gl=0.4, sh=0.45)
    for x in (0.16, 0.56):
        S(cv, rect(x, 0.22, x + 0.06, 0.78), hgrad('#5a5e68', '#22242a', x, x + 0.06), bv=0.01, gl=0.4, sh=0.35)
    S(cv, rect(0.12, 0.16, 0.66, 0.26), iron, bv=0.012, gl=0.4, sh=0.4)
    S(cv, rect(0.37, 0.06, 0.41, 0.50), '#6a6e78', bv=0.006, gl=0.6, sh=0.3)
    cv.over('#22242a', lines([((0.37, y), (0.41, y + 0.01)) for y in np.arange(0.27, 0.48, 0.02)], mw(0.005, 0.002)))
    thin(cv, line([(0.08, 0.08), (0.70, 0.08)], mw(0.018, 0.007)), '#4a4e58', sh=0.3)
    for x in (0.08, 0.70):
        S(cv, ell(x, 0.08, 0.045), rgrad(x - 0.015, 0.065, 0.06, '#8a8e98', '#22242a'), bv=0.02, gl=0.7, sh=0.35)
    S(cv, rect(0.27, 0.48, 0.51, 0.56), '#5a5e68', bv=0.008, gl=0.5, sh=0.3)
    tile = rrect(0.25, 0.66, 0.53, 0.76, 0.01)
    S(cv, tile, vgrad('#f09048', '#c05a24', 0.66, 0.76), bv=0.012, gl=0.4, sh=0.3)
    D(cv, union(rect(0.31, 0.665, 0.33, 0.755), rect(0.40, 0.665, 0.42, 0.755), rect(0.47, 0.665, 0.49, 0.755)), '#f8b070')
    for i in range(4):
        S(cv, rrect(0.66 + 0.006 * i, 0.88 - i * 0.025, 0.96, 0.905 - i * 0.025, 0.006), ('#e88040', '#d06a30')[i % 2], bv=0.006, gl=0.4, sh=0.3)


# ===================================================================================== wonders (2) and the capstone
def _ulpia_splash(cv):
    for i, x in enumerate((0.18, 0.30, 0.66, 0.80)):
        figure(cv, x, 0.97, 0.20, d=1 if x < 0.5 else -1, pose='walk' if i % 2 else 'stand', coat='#f2ece0', robe=('#f2ece0', '#d8c8a8', '#c8a878', '#e8dcc8')[i], hat='hair')


@wonder('classical', 'town', tod='day', people='crowd', ground='#d8ccb0', splash=_ulpia_splash)
def hz_basilica_ulpia(cv):
    """The long marble hall of Trajan's Forum: columns, clerestory, gilded bronze roof tiles, and the central porch
    with its attic and the gilt quadriga (flanking porches with two-horse chariots in the splash)."""
    xa, xb = (0.0, 1.0) if ICON else (XL, XR)
    marble, gilt = '#f0ebe0', '#e0b040'
    if not ICON:                                                               # Trajan's Column behind, to the north-west
        col = rect(1.10, 0.10, 1.16, 0.40)
        S(cv, col, hgrad('#f4f0e6', '#a8a090', 1.10, 1.16), bv=0.01, gl=0.3, sh=0.3)
        cv.over('#8a8474', lines([((1.10, y), (1.16, y - 0.025)) for y in np.arange(0.12, 0.40, 0.03)], 0.0025) * col * 0.6)
        S(cv, union(rect(1.115, 0.05, 1.145, 0.10), ell(1.13, 0.045, 0.012)), '#b89a4a', bv=0.004, gl=0.6, sh=0.2)
    roof = poly([(xa - 0.01, 0.43), (xb + 0.01, 0.43), (xb - 0.05, 0.27), (xa + 0.05, 0.27)])
    S(cv, roof, vgrad('#ffeaa8', '#c08a2a', 0.27, 0.43), bv=0.01, gl=0.8, sh=0.3)
    cv.mul(roof * ribs_m(0.03, mw(0.008, 0.0035)), 0.3)
    cv.add('#fff8d0', roof * blur(rect(0.62, 0.27, 0.74, 0.43), 0.04) * 0.5)
    S(cv, rect(xa + 0.02, 0.43, xb - 0.02, 0.57), vgrad(lighten(marble, 0.04), darken(marble, 0.12), 0.43, 0.57), bv=0.008, sh=0.35)
    D(cv, union(*[union(rect(x - 0.018, 0.46, x + 0.018, 0.54), ell(x, 0.46, 0.018)) for x in np.arange(xa + 0.06, xb - 0.03, 0.08)]), '#3a3a44', depth=-1)
    S(cv, rect(xa + 0.01, 0.57, xb - 0.01, 0.61), marble, bv=0.006, sh=0.3)
    D(cv, rect(xa + 0.02, 0.61, xb - 0.02, 0.85), '#6a6a72', depth=-1)
    for x in np.arange(xa + 0.03, xb, 0.055):
        S(cv, rect(x - 0.012, 0.61, x + 0.012, 0.85), hgrad('#ffffff', '#a8a294', x - 0.012, x + 0.012), bv=0.006, gl=0.4, sh=0.2, ol=0.45)
    S(cv, rect(xa - 0.01, 0.85, xb + 0.01, 0.89), '#e0d8c8', bv=0.006, sh=0.3)

    def porch(cx, w, chariot):
        S(cv, rect(cx - w / 2, 0.55, cx + w / 2, 0.64), vgrad('#fff8ea', '#c8c0b0', 0.55, 0.64), bv=0.008, gl=0.3, sh=0.4)   # attic
        D(cv, rect(cx - w / 2 + 0.02, 0.575, cx + w / 2 - 0.02, 0.615), '#d8d0c0')
        S(cv, rect(cx - w / 2 - 0.01, 0.64, cx + w / 2 + 0.01, 0.67), marble, bv=0.006, sh=0.3)
        n = 4 if w > 0.2 else 2
        for x in np.linspace(cx - w / 2 + 0.03, cx + w / 2 - 0.03, n):
            S(cv, rect(x - 0.022, 0.67, x + 0.022, 0.89), hgrad('#f4e0a0', '#b89a4a', x - 0.022, x + 0.022), bv=0.008, gl=0.5, sh=0.3)
        S(cv, rect(cx - w / 2 - 0.02, 0.89, cx + w / 2 + 0.02, 0.93), '#e8e0d0', bv=0.006, sh=0.35)
        if chariot:                                                            # gilt bronze chariot group: darker than the roof
            big = w > 0.2
            u = 0.17 if big else 0.10
            for j in range(2 if big else 1):
                horse(cv, cx + 0.02 + j * u * 0.35, 0.55, u, d=1, col='#a87420', legs='stand', head='high', outline=0.8)
            wheel(cv, cx - u * 0.55, 0.53, u * 0.16, col='#8a5a18', spokes=6)
            S(cv, rect(cx - u * 0.75, 0.47 - u * 0.1, cx - u * 0.35, 0.53), '#a87420', bv=0.008, gl=0.7, sh=0.3, ol=0.8)
            figure(cv, cx - u * 0.55, 0.50, u * 0.85, d=1, pose='raise', coat='#b8842a', robe='#b8842a', skin='#b8842a', hat='hair', hatc='#7a5418')
    if not ICON:
        for cx in (-0.08, 1.08):
            porch(cx, 0.18, True)
    porch(0.5, 0.36, True)


def _beaune_splash(cv):
    S(cv, ell(0.5, 0.93, 0.09, 0.03), '#9a9484', bv=0.01, sh=0.35)             # the well with its Gothic ironwork
    S(cv, rect(0.41, 0.86, 0.59, 0.93), vgrad('#d8d0c0', '#9a9484', 0.86, 0.93), bv=0.01, sh=0.35)
    cv.over('#1e1e22', union(line([(0.43, 0.86), (0.45, 0.72), (0.5, 0.68), (0.55, 0.72), (0.57, 0.86)], 0.005),
                             line([(0.5, 0.68), (0.5, 0.62)], 0.005), arc(0.5, 0.75, 0.04, 0.05, 180, 360, 0.004)))
    for i, x in enumerate((0.16, 0.30, 0.72, 0.86)):
        figure(cv, x, 0.98, 0.17, d=1 if i % 2 else -1, pose='walk' if i % 2 else 'stand', coat='#f4f2ec', robe='#f4f2ec', hat='veil', hatc='#f4f2ec')


@wonder('medieval', 'town', tod='day', people='none', ground='#b8ae9a', splash=_beaune_splash)
def hz_hospices_de_beaune(cv):
    """The courtyard roofs of the Hotel-Dieu at Beaune: glazed tiles in lozenges of red, yellow, green and brown,
    pointed dormers with iron finials; the two-storey gallery of timber over stone below."""
    xa, xb = (-0.02, 1.02) if ICON else (XL, XR)
    roof = poly([(xa, 0.66), (xb, 0.66), (xb - 0.08, 0.10), (xa + 0.08, 0.10)])
    S(cv, roof, '#7a3a1e', bv=0.01, sh=0.4)
    lozenge(cv, roof)
    xs = (0.24, 0.76) if ICON else (-0.12, 0.24, 0.76, 1.12)
    for x in xs:                                                               # tall pointed dormers
        S(cv, rect(x - 0.075, 0.40, x + 0.075, 0.62), vgrad('#d8c8a8', '#a8946e', 0.40, 0.62), bv=0.008, sh=0.4)
        D(cv, union(rect(x - 0.04, 0.46, x + 0.04, 0.60), ell(x, 0.46, 0.04)), '#3a2a20', depth=-1)
        cv.over('#d8c8a8', lines([((x, 0.42), (x, 0.60)), ((x - 0.04, 0.53), (x + 0.04, 0.53))], mw(0.008, 0.003)))
        g = poly([(x - 0.095, 0.415), (x, 0.20), (x + 0.095, 0.415)])
        S(cv, g, '#7a3a1e', bv=0.008, sh=0.35)
        lozenge(cv, g, p=0.05)
        thin(cv, line([(x, 0.21), (x, 0.10)], mw(0.012, 0.004)), '#2a2a2e', sh=0.2)
        S(cv, union(ell(x, 0.15, 0.012), poly([(x, 0.10), (x + 0.04, 0.115), (x, 0.13)])), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2)
    for x in ((0.50,) if ICON else (-0.30, 0.50, 1.30)):                    # a small attic dormer
        S(cv, rect(x - 0.035, 0.52, x + 0.035, 0.62), '#d8c8a8', bv=0.006, sh=0.3)
        S(cv, poly([(x - 0.045, 0.525), (x, 0.44), (x + 0.045, 0.525)]), '#3a4048', bv=0.006, sh=0.3)
        D(cv, rect(x - 0.018, 0.55, x + 0.018, 0.60), '#3a2a20', depth=-1)
    S(cv, rect(xa, 0.66, xb, 0.80), '#5a3a24', bv=0.006, sh=0.4)            # the timber gallery
    D(cv, rect(xa, 0.68, xb, 0.78), '#2a1c14', depth=-1)
    for x in np.arange(xa + 0.04, xb, 0.10):
        S(cv, rect(x - 0.012, 0.66, x + 0.012, 0.80), '#7a5434', bv=0.004, sh=0.2)
    cv.over('#9a7a54', lines([((xa, 0.745), (xb, 0.745))] + [((x, 0.745), (x + 0.05, 0.78)) for x in np.arange(xa, xb, 0.05)], mw(0.008, 0.003)))
    S(cv, rect(xa, 0.80, xb, 0.83), '#d8d0bc', bv=0.006, sh=0.3)            # the stone ground floor
    D(cv, rect(xa, 0.83, xb, 0.94), '#3a3028', depth=-1)
    for x in np.arange(xa + 0.04, xb, 0.10):
        S(cv, rect(x - 0.014, 0.83, x + 0.014, 0.94), hgrad('#f0e8d8', '#a89c86', x - 0.014, x + 0.014), bv=0.006, gl=0.3, sh=0.2)


def _guild_splash(cv):
    for i, (x, c) in enumerate(((0.12, '#6a4a2a'), (0.24, '#4a5a6a'), (0.78, '#7a3a2a'), (0.90, '#5a5a3a'))):
        P = figure(cv, x, 0.97, 0.19, d=1 if x < 0.5 else -1, pose='walk' if i % 2 else 'stand', coat=c, legs='#3a3028', hat=('hood', 'cap', 'coif', 'hair')[i])
        n_, p_ = P['n'], P['p']
        D(cv, poly([(n_[0] - 0.02, n_[1] + 0.03), (n_[0] + 0.02, n_[1] + 0.03), (p_[0] + 0.03, p_[1] + 0.05), (p_[0] - 0.03, p_[1] + 0.05)]), '#8a5a30')


@wonder('medieval', 'town', tod='day', national=True, flank='town', people='crowd', splash=_guild_splash)
def hz_capstone_tile(cv):
    """The Roofers' Guildhall: a jettied timber-framed front under a steep tiled roof, trowel and hammer over the door."""
    cx = 0.5
    rf = poly([(cx - 0.44, 0.34), (cx, 0.03), (cx + 0.44, 0.34)])
    S(cv, rf, vgrad('#d06a44', '#9a4228', 0.03, 0.34), bv=0.012, gl=0.3, sh=0.4)
    cv.mul(rf * grid_m(0.025, 0.04, w=mw(0.005, 0.002)), 0.35)
    plaster, oak = '#efe4c8', '#4a2e1a'
    gab = poly([(cx - 0.36, 0.34), (cx, 0.09), (cx + 0.36, 0.34)])
    S(cv, gab, plaster, bv=0.006, sh=0.2)
    cv.over(oak, union(lines([((cx, 0.10), (cx, 0.34)), ((cx - 0.24, 0.26), (cx + 0.24, 0.26)), ((cx - 0.12, 0.18), (cx, 0.26)), ((cx + 0.12, 0.18), (cx, 0.26))], mw(0.014, 0.006))) * gab)
    D(cv, rect(cx - 0.05, 0.27, cx + 0.05, 0.33), '#2a2a3a', depth=-1)
    for (y0, y1, w) in ((0.34, 0.50, 0.80), (0.50, 0.66, 0.74)):               # two jettied storeys
        st = rect(cx - w / 2, y0, cx + w / 2, y1)
        S(cv, st, plaster, bv=0.006, sh=0.4)
        segs = [((cx - w / 2, y0 + 0.008), (cx + w / 2, y0 + 0.008)), ((cx - w / 2, y1 - 0.008), (cx + w / 2, y1 - 0.008))]
        for x in np.linspace(cx - w / 2 + 0.01, cx + w / 2 - 0.01, 7):
            segs.append(((x, y0), (x, y1)))
        for x in np.linspace(cx - w / 2 + 0.01, cx + w / 2 - 0.01, 7)[:-1:2]:
            dx = (w - 0.02) / 6
            segs += [((x, y1), (x + dx, y0 + 0.07)), ((x + dx, y1), (x, y0 + 0.07))]
        cv.over(oak, lines(segs, mw(0.012, 0.005)) * st)
        for x in np.linspace(cx - w / 2 + 0.01, cx + w / 2 - 0.01, 7)[1:-1:2]:
            D(cv, rect(x - 0.035, y0 + 0.025, x + 0.035, y0 + 0.07), '#2a2a3a', depth=-1)
            cv.over('#8a8a70', lines([((x, y0 + 0.025), (x, y0 + 0.07)), ((x - 0.035, y0 + 0.047), (x + 0.035, y0 + 0.047))], mw(0.004, 0.0015)))
        D(cv, rect(cx - w / 2 - 0.01, y1 - 0.004, cx + w / 2 + 0.01, y1 + 0.012), '#3a2414')
    gs = rect(cx - 0.34, 0.66, cx + 0.34, 0.90)
    S(cv, gs, vgrad('#d8ccb0', '#a89a7a', 0.66, 0.90), bv=0.008, sh=0.45)
    cv.mul(gs * grid_m(0.04, 0.08), 0.2)
    D(cv, union(rect(cx - 0.07, 0.78, cx + 0.07, 0.90), ell(cx, 0.78, 0.07)), '#4a2e1a', depth=-1)
    S(cv, ell(cx, 0.70, 0.055, 0.035), '#6a3a1a', bv=0.006, gl=0.3, sh=0.3)
    trowel_hammer(cv, cx, 0.70, 0.11)
    for x in (cx - 0.22, cx + 0.22):
        D(cv, union(rect(x - 0.04, 0.74, x + 0.04, 0.84), ell(x, 0.74, 0.04)), '#2a2a3a', depth=-1)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jt', procs=4)
