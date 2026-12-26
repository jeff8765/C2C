"""Round 14 "Cavalcade" - batch JL (the Carillon: bells and bell-founding): 4 technology icons, 10 building icons,
2 World Wonders and the capstone National Wonder (icon 64 + splash 720 x 480 from ONE scene each), of
content/r14/staging/JL/_work/art_JL.tsv. Painter r14-art-t2, 2026-12-06.

The kit's bell() is weak at small sizes (round 11 fix list): every bell here is this module's own church_bell().

    python icons_r14_jl.py [ids] --procs 4                                                         -> out/r14_jl/icon
    $env:PAINT_MODE='splash'; python icons_r14_jl.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jl/splash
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
BRONZE = '#b8862e'
OAK = '#7a5030'
PATINA = '#6e7e5e'


# ===================================================================================== helpers
def grid_m(dy, dx=None, w=None, stagger=True):
    """Course lines (every dy) and staggered joints (every dx) over the whole canvas, as a mask."""
    w = w or mw(0.005, 0.0022)
    h = (np.abs(((YN / dy) % 1.0) - 0.5) > 0.5 - w / dy / 2).astype(float)
    if not dx:
        return h
    row = np.floor(YN / dy)
    xx = XN + ((row % 2) * dx / 2 if stagger else 0)
    v = (np.abs(((xx / dx) % 1.0) - 0.5) > 0.5 - w / dx / 2).astype(float)
    return np.clip(h + v, 0, 1)


BELL_PROFILE = ((0.00, 0.50), (0.05, 0.545), (0.14, 0.56), (0.35, 0.565), (0.55, 0.60), (0.70, 0.68), (0.82, 0.80),
                (0.91, 0.93), (0.97, 1.00), (1.00, 1.00))


def bell_m(cx, top, h, w=None, inv=False):
    """Mask of a church bell in profile (crown at `top`, lip at top + h; inv=True: mouth up, lip at `top`)."""
    W = (w or h * 1.05) / 2
    pr = [(t if not inv else 1 - t, r) for t, r in BELL_PROFILE]
    right = [(cx + W * r, top + h * t) for t, r in pr]
    left = [(cx - W * r, top + h * t) for t, r in pr[::-1]]
    ty = top + (0.02 if not inv else 0.98) * h
    return union(poly(right + left), ell(cx, ty, W * 0.5, h * 0.06))


def church_bell(cv, cx, top, h, col=BRONZE, w=None, mouth=True, crown=True, sh=0.4, notch=None):
    """A church bell of height h hanging with its crown at `top`: canons, shoulder, waist, sound-bow bands, the dark
    mouth with its clapper seen from a little below.  notch = mask cut out of the body (the Tsar Bell)."""
    W = (w or h * 1.05) / 2
    if crown:
        cw = max(h * 0.035, mw(0.012, 0.004))
        loop = ring(cx, top - h * 0.05, h * 0.075, h * 0.065, cw) if cw < h * 0.11 else ell(cx, top - h * 0.05, h * 0.085, h * 0.075)
        S(cv, union(loop, rect(cx - h * 0.09, top - h * 0.02, cx + h * 0.09, top + h * 0.02)), darken(col, 0.15), bv=h * 0.02, gl=0.6, sh=0.2)
    body = bell_m(cx, top, h, w)
    if notch is not None:
        body = sub(body, notch)
    S(cv, body, hgrad(lighten(col, 0.38), darken(col, 0.45), cx - W * 0.9, cx + W), bv=W * 0.22, gl=0.85, sh=sh)
    cv.over(darken(col, 0.35), lines([((cx - W * 0.56, top + h * 0.16), (cx + W * 0.56, top + h * 0.16)),
                                      ((cx - W * 0.84, top + h * 0.82), (cx + W * 0.84, top + h * 0.82)),
                                      ((cx - W * 0.92, top + h * 0.88), (cx + W * 0.92, top + h * 0.88))], max(h * 0.012, mw(0.006, 0.002))) * body * 0.7)
    if mouth:
        S(cv, ell(cx, top + h, W, h * 0.075), darken(col, 0.2), bv=h * 0.02, gl=0.5, sh=0)
        D(cv, ell(cx, top + h - h * 0.005, W * 0.84, h * 0.052), '#1a1208', depth=-1)
        S(cv, ell(cx, top + h + h * 0.03, h * 0.05), darken(col, 0.4), bv=h * 0.02, gl=0.5, sh=0)
    return body


def sally(cv, x, y0, y1, w, cols=('#b02a2a', '#f2ece0', '#2a4a9a')):
    """A bell rope's woollen grip, striped diagonally."""
    m = rrect(x - w / 2, y0, x + w / 2, y1, w * 0.45)
    S(cv, m, cols[0], bv=w * 0.3, gl=0.3, sh=0.3)
    k = (y1 - y0) / 6.0
    for i in range(7):
        yy = y0 + k * (i - 0.2)
        cv.over(cols[1 + i % 2], poly([(x - w, yy), (x + w, yy - w * 0.8), (x + w, yy - w * 0.8 + k * 0.42), (x - w, yy + k * 0.42)]) * m * 0.95)
    cv.mul(m * np.clip((XN - x) / w + 0.3, 0, 1), 0.35)                        # round shading


def rope(cv, x, y0, y1, col='#d8c08a', w=None):
    thin(cv, line([(x, y0), (x, y1)], w or mw(0.012, 0.004)), col, sh=0.15)


def stepped_gable(cx, base, w, h, steps=4):
    """Mask of a Flemish stepped gable front of width w and height h above base."""
    pts = [(cx - w / 2, base)]
    for i in range(steps):
        x = cx - w / 2 + (w / 2) * i / steps
        y = base - h * 0.45 - (h * 0.55) * i / steps
        pts += [(x, y), (x + (w / 2) / steps, y)]
    right = [(2 * cx - x, y) for (x, y) in pts[::-1]]
    return poly(pts + right)


# ===================================================================================== technologies (4)
@tech('medieval')
def hz_tech_bell_founding(cv):
    """A newly cast bell hanging from a timber frame above the open casting pit."""
    S(cv, ell(0.5, 0.86, 0.40, 0.08), '#6a4a2c', bv=0.012, sh=0.35)
    D(cv, ell(0.5, 0.86, 0.30, 0.055), '#1e1208', depth=-1)
    cv.glow(ell(0.5, 0.87, 0.24, 0.035), '#ff8a2a', 0.05, 0.9)
    for x0, x1 in ((0.14, 0.20), (0.86, 0.80)):
        thin(cv, line([(x0, 0.88), (x1, 0.14)], mw(0.04, 0.016)), OAK, sh=0.35)
    S(cv, rect(0.10, 0.10, 0.90, 0.17), vgrad('#9a6a3a', '#6a4422', 0.10, 0.17), bv=0.012, gl=0.35, sh=0.35)
    thin(cv, line([(0.5, 0.17), (0.5, 0.26)], mw(0.022, 0.008)), '#3a3a40', sh=0.2)
    church_bell(cv, 0.5, 0.30, 0.42)
    smoke(cv, 0.26, 0.74, 0.05, n=3, col='#c8c0b4', a=0.45, drift=(-0.02, -0.06))


@tech('medieval')
def hz_tech_clock_chimes(cv):
    """A tower clock's single-handed dial; above it a bell and the small hammer raised to strike."""
    S(cv, rect(0.18, 0.44, 0.82, 0.92), vgrad('#b8b4aa', '#7a766e', 0.44, 0.92), bv=0.012, sh=0.4)
    S(cv, ell(0.5, 0.67, 0.21), rgrad(0.46, 0.62, 0.26, '#2a4a8a', '#101e44'), bv=0.02, gl=0.4, sh=0.3)
    S(cv, ring(0.5, 0.67, 0.21, 0.21, mw(0.024, 0.01)), GOLD, bv=0.008, gl=0.8, sh=0)
    for k in range(12):
        a = 2 * math.pi * k / 12
        D(cv, ell(0.5 + 0.165 * math.cos(a), 0.67 + 0.165 * math.sin(a), 0.016 if k % 3 else 0.024), '#f0d070')
    S(cv, poly(tp([(-0.025, 0.02), (0.0, -0.17), (0.025, 0.02)], 0.5, 0.67, 1.0, -55)), GOLD, bv=0.008, gl=0.8, sh=0.2)
    S(cv, ell(0.5, 0.67, 0.025), GOLD, bv=0.008, gl=0.8, sh=0.2)
    S(cv, rect(0.24, 0.08, 0.76, 0.12), '#7a766e', bv=0.008, sh=0.3)          # the bell's iron frame on the tower
    for x in (0.27, 0.73):
        S(cv, rect(x - 0.015, 0.08, x + 0.015, 0.45), '#5a5650', bv=0.006, sh=0.3)
    church_bell(cv, 0.47, 0.15, 0.24)
    thin(cv, line([(0.86, 0.38), (0.66, 0.26)], mw(0.02, 0.008)), '#3a3a40', sh=0.3)   # the hammer on its lever
    S(cv, rot(rrect(0.60, 0.20, 0.68, 0.27, 0.01), -30, 0.64, 0.235), BRONZE, bv=0.01, gl=0.7, sh=0.3)
    S(cv, ell(0.86, 0.38, 0.02), '#3a3a40', bv=0.006, sh=0.2)


@tech('renaissance')
def hz_tech_change_ringing(cv):
    """Six bell ropes with striped woollen sallies hanging in a circle in the ringing room."""
    S(cv, rect(-0.1, 0.0, 1.1, 0.12), vgrad('#8a6038', '#5a3a20', 0.0, 0.12), bv=0.01, sh=0.4)
    S(cv, ell(0.5, 0.80, 0.42, 0.12), '#9a7a52', bv=0.01, gl=0.2, sh=0.3)    # the ringing-room floor
    pos = sorted([(0.5 + 0.33 * math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 60)], key=lambda p: p[1])
    for x, dz in pos:
        sc = 1.0 + dz * 0.15
        ys = 0.44 + dz * 0.12
        rope(cv, x, 0.12, ys + 0.30 * sc, w=mw(0.016, 0.006))
        sally(cv, x, ys, ys + 0.20 * sc, 0.075 * sc)
        thin(cv, arc(x + 0.03 * sc, ys + 0.30 * sc, 0.03 * sc, 0.05 * sc, 270, 450, mw(0.014, 0.005)), '#d8c08a', sh=0.1)


@tech('renaissance')
def hz_tech_tuned_carillons(cv):
    """A curved row of tuned bells of falling size hung in a tower frame."""
    S(cv, rect(0.04, 0.12, 0.96, 0.17), vgrad('#8a8478', '#5a564e', 0.12, 0.17), bv=0.01, sh=0.35)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.02, 0.12, x + 0.02, 0.92), '#6a665e', bv=0.008, sh=0.35)
    specs = [(0.28, 0.40), (0.52, 0.30), (0.69, 0.22), (0.80, 0.16), (0.875, 0.12)]
    for (x, h) in specs:
        thin(cv, line([(x, 0.17), (x, 0.20)], mw(0.014, 0.005)), '#3a3a40', sh=0.1)
        church_bell(cv, x, 0.22, h, col=('#c8963a', '#b8862e')[int(x * 10) % 2], sh=0.35)


# ===================================================================================== buildings (10)
@building('medieval', 'workshop')
def hz_bell_foundry(cv):
    """A bronze bell lifted on chains out of the smoking casting pit, in a brick foundry hall."""
    wall = rect(-0.1, 0.0, 1.1, 0.78)
    cv.over(vgrad('#8a4a32', '#4a2a1e', 0.0, 0.78), wall)
    cv.mul(wall * grid_m(0.035, 0.08), 0.35)
    D(cv, union(rect(0.70, 0.30, 0.92, 0.78), ell(0.81, 0.30, 0.11)), '#2a1810', depth=-1)
    S(cv, rect(-0.1, 0.06, 1.1, 0.11), '#5a3a22', bv=0.01, sh=0.4)
    D(cv, ell(0.46, 0.86, 0.36, 0.07), '#140a06', depth=-1)
    cv.glow(ell(0.46, 0.86, 0.30, 0.04), '#ff7a20', 0.06, 0.9)
    smoke(cv, 0.22, 0.70, 0.07, n=4, col='#9a928a', a=0.55, drift=(-0.02, -0.07))
    smoke(cv, 0.72, 0.72, 0.06, n=4, col='#8a827a', a=0.5, drift=(0.02, -0.07))
    S(cv, ell(0.46, 0.14, 0.05), '#3a3a40', bv=0.012, gl=0.6, sh=0.3)       # pulley
    for k in (-1, 1):
        thin(cv, line([(0.46 + k * 0.01, 0.14), (0.46 + k * 0.06, 0.30)], mw(0.016, 0.006)), '#2a2a30', sh=0.15)
    church_bell(cv, 0.46, 0.32, 0.44, col='#c08a34')
    cv.glow(ell(0.46, 0.76, 0.18, 0.03), '#ffa040', 0.04, 0.5)


@building('medieval', 'country', tod='day')
def hz_church_bell_tower(cv):
    """A square stone church tower with open arched bell windows, a dark bell inside; the nave beside it."""
    house(cv, 0.78, 0.88, 0.40, 0.18, wall='#c8bca4', roof='gable', roofc='#5a6068', rh=0.10, windows='arched', door=False, courses='stone')
    tw = rect(0.26, 0.24, 0.62, 0.88)
    S(cv, tw, vgrad('#d4c8b0', '#9a8e78', 0.24, 0.88), bv=0.01, gl=0.2, sh=0.45)
    cv.mul(tw * grid_m(0.04, 0.07), 0.25)
    S(cv, poly([(0.24, 0.25), (0.44, 0.08), (0.64, 0.25)]), vgrad('#6a7078', '#3a3e46', 0.08, 0.25), bv=0.01, sh=0.35)
    S(cv, rect(0.24, 0.235, 0.64, 0.26), '#b8ac94', bv=0.006, sh=0.3)
    for x in (0.35, 0.53):
        D(cv, union(rect(x - 0.06, 0.34, x + 0.06, 0.50), ell(x, 0.34, 0.06)), '#1e1a20', depth=-1)
        D(cv, rect(x - 0.06, 0.48, x + 0.06, 0.50), '#b8ac94')
    church_bell(cv, 0.35, 0.33, 0.15, col='#9a7030', sh=0.2)
    church_bell(cv, 0.53, 0.35, 0.13, col='#9a7030', sh=0.2)
    D(cv, union(rect(0.42, 0.60, 0.46, 0.70), ell(0.44, 0.60, 0.02)), '#2a2420', depth=-1)
    D(cv, union(rect(0.38, 0.76, 0.50, 0.88), ell(0.44, 0.76, 0.06)), '#4a3020', depth=-1)


@building('medieval', 'town', tod='dusk')
def hz_curfew_bell(cv):
    """A small bell in a stone bellcote above a town gate at dusk; a hooded watchman with a lantern below."""
    stone = '#a89c88'
    gate = rect(0.10, 0.42, 0.90, 0.88)
    S(cv, gate, vgrad(lighten(stone, 0.05), darken(stone, 0.3), 0.42, 0.88), bv=0.01, sh=0.45)
    cv.mul(gate * grid_m(0.045, 0.09), 0.25)
    for x in np.arange(0.10, 0.90, 0.10):                                      # crenellations
        S(cv, rect(x, 0.38, x + 0.055, 0.43), stone, bv=0.006, sh=0.3)
    D(cv, union(rect(0.36, 0.64, 0.64, 0.88), ell(0.50, 0.64, 0.14, 0.12)), '#141420', depth=-1)
    bc = union(rect(0.40, 0.18, 0.60, 0.42), poly([(0.38, 0.19), (0.50, 0.08), (0.62, 0.19)]))
    S(cv, bc, vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.08, 0.42), bv=0.01, sh=0.4)
    D(cv, union(rect(0.44, 0.24, 0.56, 0.38), ell(0.50, 0.24, 0.06)), '#16162a', depth=-1)
    church_bell(cv, 0.50, 0.255, 0.12, col='#c8963a', sh=0.15)
    thin(cv, line([(0.50, 0.40), (0.50, 0.62)], mw(0.008, 0.003)), '#d8c08a', sh=0.1)
    P = figure(cv, 0.26, 0.95, 0.34, d=1, pose='hold', coat='#4a3a30', legs='#2a2420', hat='hood', hatc='#4a3a30')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx, hy + 0.04)], mw(0.008, 0.003)), '#2a2420', sh=0.1)
    S(cv, rrect(hx - 0.025, hy + 0.04, hx + 0.025, hy + 0.10, 0.008), '#ffe08a', bv=0.008, gl=0.7, sh=0.2, ol=0.7)
    cv.glow(ell(hx, hy + 0.07, 0.03), '#ffc860', 0.08, 1.0)


@building('medieval', 'country', tod='day')
def hz_bellfounders_loam_yard(cv):
    """A bell-shaped loam mould built up over its core, the wooden template board turning on its spindle; straw."""
    S(cv, rect(0.20, 0.82, 0.70, 0.88), '#8a4a32', bv=0.008, sh=0.4)         # brick hearth plate
    m = bell_m(0.45, 0.34, 0.48, w=0.50)
    S(cv, m, vgrad('#a8784a', '#6a4426', 0.34, 0.82), bv=0.04, gl=0.2, sh=0.45)
    tex(cv, m, 0.3, 30)
    thin(cv, line([(0.45, 0.14), (0.45, 0.88)], mw(0.02, 0.008)), '#5a3a22', sh=0.3)   # the spindle
    S(cv, rect(0.43, 0.14, 0.47, 0.18), '#3a3a40', bv=0.004, sh=0.2)
    pr = [(0.45 + 0.25 * r + 0.035, 0.34 + 0.48 * t) for t, r in BELL_PROFILE]   # the strickle board, its edge the bell's profile
    board = poly(pr + [(0.80, 0.82), (0.80, 0.28), (0.52, 0.28)])
    S(cv, board, vgrad('#e4c48a', '#b08a54', 0.28, 0.82), bv=0.01, gl=0.3, sh=0.4)
    thin(cv, line([(0.45, 0.30), (0.80, 0.30)], mw(0.022, 0.009)), '#8a6034', sh=0.3)
    S(cv, blob([(0.70, 0.90), (0.76, 0.74), (0.88, 0.70), (0.98, 0.78), (1.0, 0.90)]), '#e8c860', bv=0.02, gl=0.3, sh=0.35)   # straw
    cv.over('#b8902a', lines([((x, 0.88), (x + 0.04, 0.74)) for x in np.arange(0.74, 0.98, 0.03)], mw(0.006, 0.0025)) * 0.6)


@building('medieval', 'town', tod='day')
def hz_chiming_tower(cv):
    """A tall town tower with a great clock face and a cluster of bells in its open lantern top."""
    for x, h in ((0.16, 0.20), (0.84, 0.24)):
        house(cv, x, 0.90, 0.24, h, wall=('#e8dcc0', '#d8c8a8')[x > 0.5], roof='gable', roofc=TILE, windows='rows', door=False)
    tw = rect(0.36, 0.30, 0.64, 0.92)
    S(cv, tw, vgrad('#e0d4bc', '#a89a80', 0.30, 0.92), bv=0.01, gl=0.2, sh=0.45)
    cv.mul(tw * grid_m(0.045, 0.07), 0.2)
    S(cv, ell(0.5, 0.46, 0.115), rgrad(0.47, 0.43, 0.14, '#3a5aa8', '#162a5a'), bv=0.016, gl=0.4, sh=0.3)
    S(cv, ring(0.5, 0.46, 0.115, 0.115, mw(0.016, 0.006)), GOLD, bv=0.006, gl=0.8, sh=0)
    S(cv, poly(tp([(-0.015, 0.0), (0.0, -0.09), (0.015, 0.0)], 0.5, 0.46, 1.0, 30)), GOLD, bv=0.006, gl=0.8, sh=0.1)
    S(cv, poly(tp([(-0.012, 0.0), (0.0, -0.06), (0.012, 0.0)], 0.5, 0.46, 1.0, -100)), GOLD, bv=0.006, gl=0.8, sh=0.1)
    S(cv, rect(0.34, 0.29, 0.66, 0.31), '#c8b898', bv=0.006, sh=0.3)
    S(cv, rect(0.37, 0.14, 0.63, 0.295), '#1e1e2a', bv=0.006, sh=0.2)         # the open lantern
    for x in (0.37, 0.50, 0.63):
        S(cv, rect(x - 0.012, 0.14, x + 0.012, 0.295), '#d8ccb4', bv=0.004, sh=0.2)
    for (x, t, h) in ((0.435, 0.16, 0.10), (0.565, 0.16, 0.10), (0.435, 0.235, 0.05), (0.565, 0.235, 0.05)):
        church_bell(cv, x, t, h, col='#d8a040', mouth=h > 0.06, sh=0.1)
    S(cv, poly([(0.34, 0.145), (0.5, 0.04), (0.66, 0.145)]), vgrad('#4a7a6a', '#2a4a3e', 0.04, 0.145), bv=0.01, sh=0.35)
    S(cv, ell(0.5, 0.045, 0.012), GOLD, bv=0.004, gl=0.8, sh=0.1)


@building('medieval', 'town', tod='day')
def hz_clock_jack_house(cv):
    """A painted wooden knight automaton on a clock tower ledge, raising his hammer beside the bell."""
    wall = rect(-0.1, 0.0, 1.1, 1.1)
    cv.over(vgrad('#c8bca4', '#8a806c', 0.0, 1.0), wall)
    cv.mul(wall * grid_m(0.06, 0.12), 0.25)
    S(cv, ell(0.20, 1.02, 0.30), rgrad(0.18, 0.95, 0.34, '#3a5aa8', '#162a5a'), bv=0.02, gl=0.4, sh=0.35)   # the clock face below
    S(cv, ring(0.20, 1.02, 0.30, 0.30, mw(0.02, 0.008)), GOLD, bv=0.006, gl=0.8, sh=0)
    S(cv, rect(0.04, 0.74, 0.96, 0.80), '#a89a80', bv=0.01, gl=0.3, sh=0.45)   # the ledge
    S(cv, poly([(0.54, 0.24), (0.76, 0.10), (0.98, 0.24)]), '#5a6a5a', bv=0.01, sh=0.35)
    for x in (0.58, 0.94):
        thin(cv, line([(x, 0.24), (x, 0.74)], mw(0.018, 0.007)), '#4a3a2a', sh=0.3)
    church_bell(cv, 0.76, 0.32, 0.30, col='#d0a040')
    P = figure(cv, 0.34, 0.75, 0.56, d=1, pose='raise', coat='#b02a24', legs='#d8b04a', hat='helmet', hatc='#d8b04a', skin='#e8c8a0')
    n_, p_ = P['n'], P['p']
    D(cv, union(rect(n_[0] - 0.05, n_[1] + 0.03, n_[0] + 0.05, p_[1]), ell(n_[0], n_[1] + 0.03, 0.05, 0.02)), '#d8b04a', bv=0.01, gl=0.6)   # gilt breastplate
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + 0.12, hy + 0.12)], mw(0.018, 0.007)), '#5a3a22', sh=0.3)
    S(cv, rot(rect(hx + 0.10, hy + 0.08, hx + 0.18, hy + 0.15), -45, hx + 0.14, hy + 0.115), '#d8b04a', bv=0.01, gl=0.7, sh=0.3)


@building('renaissance', 'interior')
def hz_ringing_chamber(cv):
    """A peal board of dark wood with gilded lines on the stone wall above a circle of hanging ropes and sallies."""
    S(cv, rect(0.14, 0.08, 0.86, 0.42), '#2a1a12', bv=0.012, gl=0.3, sh=0.45)
    S(cv, sub(rect(0.14, 0.08, 0.86, 0.42), rect(0.18, 0.12, 0.82, 0.38)), '#6a4426', bv=0.01, gl=0.4, sh=0)
    S(cv, poly([(0.14, 0.09), (0.5, 0.02), (0.86, 0.09)]), '#6a4426', bv=0.008, gl=0.4, sh=0.3)
    cv.over(GOLD, lines([((0.30, 0.16), (0.70, 0.16))] + [((0.22 + 0.02 * (i % 2), y), (0.78 - 0.04 * (i % 3), y)) for i, y in enumerate(np.arange(0.22, 0.37, 0.035))], mw(0.012, 0.005)) * 0.9)
    pos = sorted([(0.5 + 0.36 * math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 60)], key=lambda p: p[1])
    for x, dz in pos:
        sc = 1.0 + dz * 0.12
        ys = 0.60 + dz * 0.11
        rope(cv, x, -0.05 if x < 0.14 or x > 0.86 else 0.42, ys + 0.24 * sc, w=mw(0.014, 0.005))
        sally(cv, x, ys, ys + 0.15 * sc, 0.06 * sc, cols=('#2a4a9a', '#f2ece0', '#b02a2a'))


@building('renaissance', 'interior')
def hz_ringers_society(cv):
    """Ringers in seventeenth-century coats raising their tankards round a table under a painted bell sign."""
    sign(cv, 0.5, 0.20, 0.11, lambda cv_, x, y, s: church_bell(cv_, x, y - s * 0.35, s * 0.62, col='#c8963a', sh=0.1), plate='#1e3a2a', bracket=False)
    thin(cv, line([(0.5, 0.0), (0.5, 0.09)], mw(0.01, 0.004)), '#3a2a1a', sh=0.1)
    coats = (('#2a4a32', 'tricorn'), ('#6a4428', 'wig'), ('#3a3a5a', 'tricorn'))
    for (x, d), (c, hat) in zip(((0.20, 1), (0.50, 1), (0.80, -1)), coats):
        P = figure(cv, x, 0.84, 0.50, d=d, pose='raise', coat=c, legs='#2a2420', hat=hat)
        hx, hy = P['a1'][1]
        S(cv, union(rrect(hx - 0.03, hy - 0.07, hx + 0.03, hy + 0.01, 0.01), ring(hx + d * 0.04, hy - 0.03, 0.015, 0.025, mw(0.01, 0.004))), '#b8bcc4', bv=0.008, gl=0.7, sh=0.25)
        D(cv, ell(hx, hy - 0.07, 0.03, 0.01), '#f4ead0')
    S(cv, rect(0.04, 0.70, 0.96, 0.76), '#8a5a30', bv=0.01, gl=0.35, sh=0.45)   # the table
    S(cv, rect(0.04, 0.76, 0.96, 0.90), '#c8a070', bv=0.008, gl=0.2, sh=0.3)
    for x in (0.34, 0.66):
        S(cv, union(rect(x - 0.03, 0.62, x + 0.03, 0.70), ell(x, 0.62, 0.03, 0.01)), '#8a6a3a', bv=0.006, gl=0.5, sh=0.3)


def _mechelen_splash(cv):
    for x, d in ((-0.10, 1), (1.10, -1)):                                      # stepped-gable houses of the square
        g = stepped_gable(x, 0.88, 0.24, 0.46, steps=3)
        S(cv, g, vgrad('#b8563a', '#6a2e20', 0.42, 0.88), bv=0.008, gl=0.2, sh=0.4)
        cv.mul(g * grid_m(0.02, 0.04), 0.3)
        for y in (0.56, 0.70):
            D(cv, union(*[rect(xx - 0.018, y, xx + 0.018, y + 0.07) for xx in (x - 0.05, x + 0.05)]), '#f0c070', bv=0.004, gl=0.6)


@wonder('industrial', 'town', tod='dusk', national=True, flank='town', people='crowd', splash=_mechelen_splash)
def hz_capstone_carillon(cv):
    """The carillon itself: a belfry stage open to view with its ranked bells hung in tiers, wires running down to the
    lit cabin where the baton keyboard waits (Mechelen, home of the Royal Carillon School)."""
    stone = '#c8bca0'
    tw = rect(0.16, 0.06, 0.84, 1.0)
    S(cv, tw, vgrad(lighten(stone, 0.06), darken(stone, 0.25), 0.06, 1.0), bv=0.012, gl=0.2, sh=0.45)
    cv.mul(tw * grid_m(0.04, 0.09), 0.18)
    for x in (0.16, 0.84):                                                     # corner buttresses with pinnacles
        S(cv, rect(x - 0.035, 0.04, x + 0.035, 1.0), vgrad(stone, darken(stone, 0.3), 0.04, 1.0), bv=0.008, gl=0.25, sh=0.4)
        S(cv, poly([(x - 0.035, 0.05), (x, -0.04), (x + 0.035, 0.05)]), darken(stone, 0.1), bv=0.006, sh=0.35)
    S(cv, rect(0.12, 0.05, 0.88, 0.08), lighten(stone, 0.08), bv=0.006, gl=0.3, sh=0.3)   # parapet
    op = union(rect(0.24, 0.20, 0.76, 0.56), poly([(0.24, 0.20), (0.50, 0.10), (0.76, 0.20)]))
    D(cv, op, '#1e1a26', depth=-1)                                             # the open belfry stage
    tiers = ((0.17, 0.055, (0.33, 0.40, 0.47, 0.53, 0.60, 0.67)), (0.27, 0.085, (0.32, 0.44, 0.56, 0.68)), (0.39, 0.14, (0.38, 0.62)))
    for y, h, xs in tiers:
        S(cv, rect(0.24, y - 0.012, 0.76, y + 0.004) * op, '#6a4a2e', bv=0.004, sh=0.3)   # bell beam
        for x in xs:
            church_bell(cv, x, y, h, col='#d0a040', sh=0.25)
    cv.over('#c8ccd2', lines([((x, 0.555), (x, 0.62)) for x in np.linspace(0.30, 0.70, 9)], mw(0.005, 0.002)) * 0.9)   # tracker wires
    S(cv, rect(0.20, 0.555, 0.80, 0.585), lighten(stone, 0.05), bv=0.006, gl=0.3, sh=0.3)
    cab = rect(0.26, 0.62, 0.74, 0.82)
    S(cv, cab, vgrad('#ffd890', '#c88a40', 0.62, 0.82), bv=0.006, gl=0.3, sh=0, ol=0.6)   # the lit cabin
    cv.glow(cab, '#ffc060', 0.05, 0.5)
    S(cv, rect(0.29, 0.70, 0.71, 0.80), '#6a4426', bv=0.006, gl=0.3, sh=0.35)  # the baton keyboard
    for i, x in enumerate(np.linspace(0.32, 0.68, 9)):
        upper = i % 3 == 1
        S(cv, rrect(x - 0.014, 0.66 if upper else 0.71, x + 0.014, 0.73 if upper else 0.78, 0.008), '#2a1a10' if upper else '#f4ead0', bv=0.004, gl=0.5, sh=0.3)
    D(cv, union(rect(0.44, 0.88, 0.56, 1.0), ell(0.50, 0.88, 0.06)), '#3a2418', depth=-1)


@building('renaissance', 'workshop')
def hz_tuning_foundry(cv):
    """A bell turned mouth-up on a great lathe while a craftsman shaves metal from inside it to tune it."""
    S(cv, rect(0.10, 0.80, 0.70, 0.92), '#4a4e56', bv=0.012, gl=0.4, sh=0.45)   # lathe bed
    S(cv, ell(0.40, 0.80, 0.26, 0.05), '#6a6e78', bv=0.012, gl=0.5, sh=0.3)    # the turntable
    m = bell_m(0.40, 0.30, 0.48, w=0.48, inv=True)
    S(cv, m, hgrad('#e8b860', '#7a5018', 0.16, 0.64), bv=0.05, gl=0.85, sh=0.4)
    S(cv, ell(0.40, 0.30, 0.24, 0.06), '#a87428', bv=0.01, gl=0.5, sh=0)
    D(cv, ell(0.40, 0.305, 0.20, 0.045), '#2a1a0a', depth=-1)
    for a in (0, 1, 2):                                                        # bright shavings
        cv.over('#ffe0a0', arc(0.62 + 0.03 * a, 0.86 - 0.02 * a, 0.02, 0.015, 0, 300, mw(0.006, 0.0025)) * 0.9)
    S(cv, rect(0.68, 0.40, 0.74, 0.82), '#4a4e56', bv=0.008, sh=0.35)          # the tool rest
    P = figure(cv, 0.84, 0.94, 0.52, d=-1, pose='work', coat='#6a4a32', legs='#3a3028', hat='cap')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx + 0.05, hy + 0.02), (0.48, 0.33)], mw(0.016, 0.006)), '#9aa0a8', sh=0.3)


@building('renaissance', 'interior')
def hz_city_carillon(cv):
    """The carillonneur's cabin: a keyboard of wooden batons and pedals, wires rising to the bells above."""
    S(cv, rect(-0.1, 0.0, 1.1, 0.30), '#2a2430', bv=0.0, sh=0)
    for (x, h) in ((0.14, 0.20), (0.36, 0.16), (0.56, 0.13), (0.74, 0.10), (0.90, 0.08)):
        church_bell(cv, x, 0.03, h, col='#c8963a', sh=0.2)
    S(cv, rect(-0.1, 0.27, 1.1, 0.31), '#6a4a2e', bv=0.008, sh=0.4)
    cv.over('#c8ccd2', lines([((x, 0.31), (x + 0.02 * (x - 0.5), 0.52)) for x in np.linspace(0.12, 0.88, 12)], mw(0.006, 0.0022)) * 0.9)
    S(cv, rect(0.06, 0.50, 0.94, 0.70), vgrad('#a87a48', '#6a4426', 0.50, 0.70), bv=0.012, gl=0.3, sh=0.45)   # the keyboard frame
    for i, x in enumerate(np.linspace(0.12, 0.88, 12)):
        upper = i % 7 in (1, 3, 6)
        y0 = 0.56 if upper else 0.62
        S(cv, rrect(x - 0.018, y0, x + 0.018, y0 + 0.10, 0.012), '#3a2618' if upper else '#efe2c4', bv=0.008, gl=0.5, sh=0.35)
    for x in np.linspace(0.18, 0.82, 7):                                       # pedals
        S(cv, rect(x - 0.022, 0.84, x + 0.022, 0.92), '#8a6034', bv=0.006, gl=0.4, sh=0.35)
        thin(cv, line([(x, 0.70), (x, 0.84)], mw(0.006, 0.0022)), '#c8ccd2', sh=0.1)


def _kremlin_splash(cv):
    for i, x in enumerate((-0.12, 0.02, 1.00, 1.12)):
        figure(cv, x, 0.98, 0.15, d=1 if x < 0.5 else -1, pose='stand', coat=('#4a3a2e', '#2a3a5a', '#6a2a2a', '#3a3a30')[i], legs='#2a2420', hat='cap', hatc='#5a4a3a')


def _tsar_backdrop(cv):
    """Splash only, drawn before the bell: one plain white bell tower behind, a low wall beside it."""
    S(cv, rect(XMIN - 0.1, 0.56, XMAX + 0.1, 0.70), vgrad('#e8e2d4', '#b8b2a4', 0.56, 0.70), bv=0.006, sh=0.3)   # low white wall
    x0, x1 = 0.96, 1.16
    for i, (y0, y1, k) in enumerate(((0.44, 0.80, 0.0), (0.22, 0.44, 0.012), (0.06, 0.22, 0.024))):
        S(cv, rect(x0 + k, y0, x1 - k, y1), vgrad('#f6f4ec', '#c8c4b8', y0, y1), bv=0.008, gl=0.3, sh=0.35)
        S(cv, rect(x0 + k - 0.01, y0 - 0.012, x1 - k + 0.01, y0 + 0.004), '#e4e0d4', bv=0.004, sh=0.3)
        D(cv, union(*[union(rect(x - 0.012, y0 + 0.05, x + 0.012, y0 + 0.13), ell(x, y0 + 0.05, 0.012)) for x in (x0 + 0.06, x1 - 0.06)]), '#2a2a34', depth=-1)
    S(cv, ell(1.06, 0.04, 0.05, 0.05), rgrad(1.05, 0.03, 0.06, '#fff0a0', '#b0801a'), bv=0.01, gl=0.9, sh=0.2)
    S(cv, union(rect(1.056, -0.06, 1.064, 0.0), rect(1.045, -0.04, 1.075, -0.032)), GOLD, bv=0.003, gl=0.8, sh=0.2)


@wonder('renaissance', 'snow', tod='day', people='none', ground='#e8eef2', splash=_kremlin_splash)
def hz_tsar_bell(cv):
    """The Tsar Bell on its stone pedestal, the great broken slab resting against its side; orb and cross on top."""
    if not ICON:
        _tsar_backdrop(cv)
    S(cv, poly([(0.08, 0.92), (0.14, 0.82), (0.86, 0.82), (0.92, 0.92)]), vgrad('#c8c4bc', '#7a766e', 0.82, 0.92), bv=0.01, gl=0.3, sh=0.45)
    S(cv, rect(0.14, 0.78, 0.86, 0.83), '#a8a49c', bv=0.008, sh=0.3)
    notch = poly([(0.62, 0.86), (0.64, 0.70), (0.76, 0.66), (0.86, 0.86)])
    body = church_bell(cv, 0.47, 0.20, 0.58, col=PATINA, w=0.70, mouth=False, crown=False, notch=notch)
    D(cv, notch * bell_m(0.47, 0.20, 0.58, w=0.70), '#2a2a24', depth=-1)
    for y in (0.40, 0.56):                                                     # relief bands and medallions
        cv.over('#4a5a40', lines([((0.20, y), (0.74, y))], mw(0.008, 0.003)) * body * 0.7)
    for x in (0.34, 0.47, 0.60):
        D(cv, ell(x, 0.50, 0.035, 0.045), '#8a9a78', bv=0.008, gl=0.5)
    S(cv, union(ell(0.47, 0.19, 0.10, 0.03), rect(0.44, 0.12, 0.50, 0.19)), darken(PATINA, 0.1), bv=0.01, gl=0.5, sh=0.2)
    S(cv, ell(0.47, 0.10, 0.035), rgrad(0.46, 0.09, 0.05, '#fff0a0', '#a8781a'), bv=0.01, gl=0.9, sh=0.2)
    S(cv, union(rect(0.463, 0.02, 0.477, 0.08), rect(0.445, 0.035, 0.495, 0.048)), GOLD, bv=0.004, gl=0.8, sh=0.2)
    slab = poly([(0.68, 0.90), (0.72, 0.56), (0.88, 0.50), (0.97, 0.88)])
    S(cv, slab, hgrad('#8a9a78', '#4a5a40', 0.68, 0.97), bv=0.02, gl=0.6, sh=0.45)
    D(cv, poly([(0.72, 0.56), (0.88, 0.50), (0.90, 0.55), (0.74, 0.61)]), '#c8a878', bv=0.004, gl=0.6)   # the broken bronze edge


def _bruges_splash(cv):
    for x in (0.14, 0.86):
        awning(cv, x - 0.08, x + 0.08, 0.80, '#3a6a9a' if x < 0.5 else '#a83a2a', drop=0.06)
        S(cv, rect(x - 0.07, 0.86, x + 0.07, 0.92), '#8a6a44', bv=0.006, sh=0.3)
    for x, c in ((0.30, '#e8dcc0'), (0.36, '#c8a070'), (0.66, '#b8c8d8')):     # cloth bales
        S(cv, rrect(x - 0.03, 0.90, x + 0.03, 0.95, 0.01), c, bv=0.01, gl=0.3, sh=0.35)
    for x, y in ((0.20, 0.22), (0.27, 0.18), (0.75, 0.25), (0.82, 0.20)):
        cv.over('#4a4a50', union(arc(x - 0.008, y, 0.009, 0.006, 200, 340, 0.003), arc(x + 0.008, y, 0.009, 0.006, 200, 340, 0.003)))


@wonder('medieval', 'town', tod='day', flank='town', people='crowd', splash=_bruges_splash)
def hz_belfry_of_bruges(cv):
    """The Belfry of Bruges: a brown brick tower in square stages with corner turrets, the pale stone octagon on top,
    rising from the front of the market hall on the Markt."""
    brick, stone = '#8a5a3a', '#cdb894'
    hall = rect(0.02 if ICON else XL, 0.60, 0.98 if ICON else XR, 0.90)
    S(cv, hall, vgrad('#9a6a48', '#5a3a26', 0.60, 0.90), bv=0.01, sh=0.4)
    cv.mul(hall * grid_m(0.03, 0.06), 0.25)
    for x in np.arange(0.06 if ICON else XL + 0.04, 0.98 if ICON else XR, 0.09):
        if abs(x - 0.5) > 0.14:
            D(cv, union(rect(x - 0.018, 0.66, x + 0.018, 0.76), ell(x, 0.66, 0.018)), '#2a2430', depth=-1)
    for x in np.arange(0.04 if ICON else XL, 0.98 if ICON else XR, 0.05):
        S(cv, rect(x, 0.565, x + 0.03, 0.605), brick, bv=0.004, sh=0.25)
    tw = rect(0.38, 0.30, 0.62, 0.90)
    S(cv, tw, vgrad('#9a6a48', '#5a3826', 0.30, 0.90), bv=0.01, gl=0.2, sh=0.45)
    cv.mul(tw * grid_m(0.025, 0.05), 0.25)
    D(cv, union(rect(0.45, 0.76, 0.55, 0.90), ell(0.50, 0.76, 0.05)), '#2a1c14', depth=-1)
    S(cv, ell(0.5, 0.52, 0.055), rgrad(0.49, 0.51, 0.06, '#3a5aa8', '#162a5a'), bv=0.01, gl=0.4, sh=0.2)
    S(cv, ring(0.5, 0.52, 0.055, 0.055, mw(0.012, 0.005)), GOLD, bv=0.004, gl=0.8, sh=0)
    D(cv, union(rect(0.47, 0.36, 0.53, 0.45), ell(0.5, 0.36, 0.03)), '#2a2430', depth=-1)
    S(cv, rect(0.41, 0.17, 0.59, 0.31), vgrad('#9a6a48', '#6a4430', 0.17, 0.31), bv=0.008, sh=0.4)
    D(cv, union(*[union(rect(x - 0.018, 0.20, x + 0.018, 0.29), ell(x, 0.20, 0.018)) for x in (0.46, 0.54)]), '#2a2430', depth=-1)
    for (x, y0, y1, w) in ((0.38, 0.24, 0.31, 0.03), (0.62, 0.24, 0.31, 0.03), (0.41, 0.13, 0.18, 0.024), (0.59, 0.13, 0.18, 0.024)):
        S(cv, union(rect(x - w / 2, y0, x + w / 2, y1), poly([(x - w / 2, y0), (x, y0 - 0.04), (x + w / 2, y0)])), stone, bv=0.004, gl=0.3, sh=0.3)
    octo = rect(0.43, 0.06, 0.57, 0.18)
    S(cv, octo, hgrad('#efe2c4', '#a8946e', 0.43, 0.57), bv=0.008, gl=0.3, sh=0.4)
    D(cv, union(*[rect(x - 0.008, 0.08, x + 0.008, 0.16) for x in (0.465, 0.5, 0.535)]), '#3a3440', depth=-1)
    S(cv, rect(0.42, 0.045, 0.58, 0.065), stone, bv=0.004, gl=0.3, sh=0.3)
    cv.over('#8a7a5a', lines([((x, 0.045), (x, 0.065)) for x in np.arange(0.425, 0.58, 0.015)], mw(0.004, 0.0015)) * 0.7)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jl', procs=4)
