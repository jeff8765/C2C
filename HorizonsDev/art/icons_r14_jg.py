"""Round 14 "Cavalcade" - thread JG "the Vault" (nuclear waste and decommissioning): 5 technology icons, 10 building
icons, 2 World Wonders and the capstone (icon + splash from one scene each), of content/r14/staging/JG/art_JG.tsv.
Painter r14-art-f1, 2026-12-05.

Sober pictures of real kinds of place: no warning-sign text, no trefoil. WIPP (New Mexico): white surface buildings and a
steel headframe on flat desert, rooms cut in bedded salt 655 m down with drums stacked on pallets. Onkalo (Olkiluoto,
Finland): a ramp tunnel spiralling down through granite to deposition tunnels where copper canisters stand in bored holes
in the floor (KBS-3).

    python icons_r14_jg.py [ids] --procs 4                                                         -> out/r14_jg/icon
    $env:PAINT_MODE='splash'; python icons_r14_jg.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jg/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, blobm, tex                                     # noqa: F401
from icons_r12_ke import water                                                  # noqa: F401
from icons_r8_world_b import tufts                                              # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
COPPER_C = '#d08048'


# ===================================================================================== helpers
def room(cv, wall_top, wall_bot, fy=0.76, f_top='#5a5a5a', f_bot='#2a2a2a'):
    cv.fill(vgrad(wall_top, wall_bot, 0.0, fy))
    cv.over(vgrad(f_top, f_bot, fy, 1.0), band(fy, 1.02))
    cv.over(darken(f_top, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)


def cyl(cv, cx, top, base, r, col, open_=False, gloss=0.6, ry=None, inner='#1a1a1e', sh=0.35):
    """An upright cylinder seen slightly from above: body, top ellipse (open: dark inside)."""
    ry = ry if ry is not None else r * 0.28
    body = union(rect(cx - r, top, cx + r, base), ell(cx, base, r, ry))
    S(cv, body, hgrad(lighten(col, 0.25), darken(col, 0.35), cx - r, cx + r), bv=r * 0.25, gl=gloss, sh=sh)
    S(cv, ell(cx, top, r, ry), lighten(col, 0.15), bv=r * 0.1, gl=0.4, sh=0, ol=0.45)
    if open_:
        D(cv, ell(cx, top, r * 0.82, ry * 0.7), inner, depth=-1)


def drum(cv, x, base, w, col='#c8ccc8'):
    """A 55-gallon drum, side view: body with two rolling hoops and a lid line."""
    h = w * 1.35
    S(cv, rrect(x - w / 2, base - h, x + w / 2, base, w * 0.08), hgrad(lighten(col, 0.2), darken(col, 0.3), x - w / 2, x + w / 2), bv=w * 0.15, gl=0.5, sh=0.3, ol=0.5)
    cv.over(darken(col, 0.4), lines([((x - w / 2, base - h * t), (x + w / 2, base - h * t)) for t in (0.33, 0.66)], mw(0.005, 0.002)) * 0.6)


def strata(cv, y0, y1, cols, m=None, wav=0.012):
    """Horizontal rock beds from y0 to y1 (full width), slightly wavy, with texture; clipped to m if given."""
    n = len(cols)
    rng = cv.rng
    for i, c in enumerate(cols):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        ph = rng.random() * 6
        top = [(x, a + wav * math.sin(x * 7 + ph)) for x in np.linspace(XL, XR, 24)]
        bed = poly(top + [(XR, b + 0.01), (XL, b + 0.01)], soft=1.5)
        cv.over(vgrad(lighten(c, 0.06), darken(c, 0.1), a, b), bed * (m if m is not None else 1))
    tex(cv, (band(y0, y1) if m is None else m * band(y0, y1)), 0.2, 30)


def headframe(cv, x, base, h, col='#9aa4ae'):
    """A steel lattice headframe over a shaft: two legs, a back stay, sheave wheels on top."""
    w = h * 0.30
    top = base - h
    lattice_ = [((x - w / 2, base), (x - w * 0.15, top)), ((x + w / 2, base), (x + w * 0.15, top)),
                ((x + w * 0.15, top), (x + w * 1.1, base))]
    for k in range(1, 6):
        y = base - h * k / 6
        xl = x - w / 2 + (w * 0.35) * k / 6
        segs = [((xl, y), (2 * x - xl, y))]
        lattice_ += segs
        yb = base - h * (k - 1) / 6
        xlb = x - w / 2 + (w * 0.35) * (k - 1) / 6
        lattice_ += [((xlb, yb), (2 * x - xl, y)), ((2 * x - xlb, yb), (xl, y))]
    thin(cv, lines(lattice_, mw(0.012, 0.004) if h < 0.5 else mw(0.014, 0.005)), col, sh=0.3)
    S(cv, rect(x - w * 0.3, top - h * 0.05, x + w * 0.3, top + h * 0.02), col, bv=0.004, gl=0.4, sh=0.3)
    for dx in (-0.12, 0.12):
        S(cv, ring(x + dx * w, top - h * 0.08, h * 0.07, h * 0.07, mw(0.012, 0.004)), '#5a6068', bv=0.004, gl=0.4, sh=0.2)
    thin(cv, line([(x, top), (x, base)], mw(0.005, 0.0018)), '#3a3a3a', sh=0)


def pine(cv, x, base, h, col='#24502c', snow=False):
    K.tree(cv, x, base, h, kind='pine', leaf=col)
    if snow:
        cv.over('#f4f8fc', union(*[poly([(x - h * 0.16 * (1 - t), base - h * (0.35 + 0.6 * t)), (x, base - h * (0.42 + 0.6 * t)), (x + h * 0.06 * (1 - t), base - h * (0.36 + 0.6 * t))]) for t in (0.0, 0.3, 0.6)]) * 0.7)


def canister(cv, cx, top, base, r):
    """A KBS-3 copper canister: tall polished copper cylinder with a flat lid."""
    cyl(cv, cx, top, base, r, COPPER_C, gloss=0.8, ry=r * 0.25)
    cv.add('#fff0d8', rect(cx - r * 0.55, top + r * 0.2, cx - r * 0.35, base - r * 0.1) * 0.35)
    D(cv, rect(cx - r, top + r * 0.18, cx + r, top + r * 0.26), darken(COPPER_C, 0.2))


def hands_pair(cv, side, y, skin, sleeve, old=False):
    """Two forearms coming in from the left (side -1) or right (side 1) edge, hands holding at y +/- 0.12."""
    for dy in (-0.13, 0.13):
        x0 = 0.5 + side * 0.62
        x1 = 0.5 + side * 0.32
        limb(cv, [(x0, y + dy * 1.6), (x1, y + dy)], 0.10, sleeve)
        S(cv, ell(x1 - side * 0.02, y + dy, 0.06, 0.045), skin, bv=0.015, gl=0.3, sh=0.3)
        for k in range(3):
            D(cv, ell(x1 - side * 0.075, y + dy - 0.025 + k * 0.022, 0.024, 0.011), lighten(skin, 0.05))
        if old:
            cv.over(darken(skin, 0.35), lines([((x1 - side * 0.04, y + dy - 0.015 + k * 0.012), (x1 + side * 0.01, y + dy - 0.01 + k * 0.012)) for k in range(3)], mw(0.004, 0.0015)) * 0.6)


# ===================================================================================== technologies
@tech('atomic', thread='JG')
def hz_tech_vitrification(cv):
    lightpool(cv, 0.42, 0.18, 0.65, '#eaf6ff', 0.45)
    cv.over('#3a4a50', band(0.82, 1.02) * 0.5)
    cyl(cv, 0.68, 0.36, 0.80, 0.13, '#b8c0c8', open_=True)
    S(cv, rot(ell(0.86, 0.30, 0.13, 0.035), -70, 0.86, 0.30), '#c8ced6', bv=0.01, gl=0.6, sh=0.3)
    cyl(cv, 0.36, 0.20, 0.80, 0.15, '#2a2a32', gloss=0.9, ry=0.04)
    cv.add('#ffffff', rect(0.26, 0.24, 0.29, 0.78) * 0.55)
    cv.add('#cfe8ff', rect(0.44, 0.26, 0.46, 0.74) * 0.25)


@tech('atomic', thread='JG')
def hz_tech_decommissioning(cv):
    yel = '#f0b820'
    S(cv, rect(0.08, 0.10, 0.14, 0.92), yel, bv=0.006, gl=0.4, sh=0.35)
    S(cv, rect(0.04, 0.08, 0.80, 0.13), yel, bv=0.006, gl=0.4, sh=0.35)
    cv.over('#a87a10', lines([((x, 0.08), (x + 0.04, 0.13)) for x in np.arange(0.06, 0.78, 0.05)] + [((0.08, y), (0.14, y + 0.04)) for y in np.arange(0.14, 0.9, 0.06)], mw(0.006, 0.0025)) * 0.7)
    thin(cv, line([(0.56, 0.13), (0.56, 0.24)], mw(0.008, 0.003)), '#2a2a2a', sh=0)
    S(cv, rect(0.50, 0.22, 0.62, 0.26), '#5a5a60', bv=0.004, sh=0.2)
    vessel = union(rect(0.42, 0.28, 0.70, 0.56), ell(0.56, 0.56, 0.14, 0.08), ell(0.56, 0.28, 0.14, 0.04))
    S(cv, vessel, hgrad('#c8784a', '#5a2a14', 0.42, 0.70), bv=0.03, gl=0.4, sh=0.4)
    D(cv, rect(0.42, 0.33, 0.70, 0.36), '#7a3a1a')
    S(cv, rects([(0.37, 0.38, 0.42, 0.42), (0.70, 0.38, 0.75, 0.42)]), '#8a4a24', bv=0.004, sh=0.2)
    S(cv, union(rect(0.22, 0.70, 0.30, 0.92), rect(0.82, 0.70, 0.90, 0.92)), '#9a9a96', bv=0.008, gl=0.2, sh=0.35)
    cv.over('#2a2a30', rect(0.30, 0.72, 0.82, 0.92))
    for x in (0.38, 0.48):
        figure(cv, x, 0.96, 0.13, d=1, pose='stand', coat='#e86a1a', legs='#2a2a34', hat='hardhat', hatc='#f8f8f0')


@tech('transhuman', field='field', thread='JG')
def hz_tech_geological_disposal(cv):
    x0, y0, x1, y1 = 0.12, 0.34, 0.66, 0.90
    ex, ey = 0.20, -0.14
    front = rect(x0, y0, x1, y1)
    cols = ('#8a8270', '#a89888', '#7a7a80', '#b8aca4', '#8a8a92', '#6a6a74')
    for i, c in enumerate(cols):
        a, b = y0 + (y1 - y0) * i / 6, y0 + (y1 - y0) * (i + 1) / 6
        S(cv, rect(x0, a, x1, b), c, bv=0.0, gl=0.0, sh=0.0 if i else 0.3, ol=0.0)
        S(cv, poly([(x1, a), (x1 + ex, a + ey), (x1 + ex, b + ey), (x1, b)]), darken(c, 0.25), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    tex(cv, union(front, poly([(x1, y0), (x1 + ex, y0 + ey), (x1 + ex, y1 + ey), (x1, y1)])), 0.25, 26)
    S(cv, poly([(x0, y0), (x0 + ex, y0 + ey), (x1 + ex, y0 + ey), (x1, y0)]), vgrad('#7ac050', '#4a8a30', y0 + ey, y0), bv=0.006, gl=0.3, sh=0.0)
    cv.over('#2a2a30', line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], mw(0.01, 0.004)) * 0.6)
    cv.over('#2a2a30', line([(x1, y0), (x1 + ex, y0 + ey), (x1 + ex, y1 + ey), (x1, y1)], mw(0.01, 0.004)) * 0.6)
    cv.over('#d8d0c0', line([(0.38, y0), (0.38, 0.80)], mw(0.006, 0.0025)) * 0.5)
    D(cv, rect(0.33, 0.805, 0.43, 0.835), '#3a3a40', depth=-1)
    S(cv, rrect(0.355, 0.795, 0.405, 0.84, 0.01), '#f09a58', bv=0.006, gl=0.8, sh=0.1)
    cv.glow(ell(0.38, 0.82, 0.02), '#ffb070', 0.03, 0.5)


@tech('transhuman', field='field', thread='JG')
def hz_tech_waste_transmutation(cv):
    cx, cy, r = 0.48, 0.62, 0.25
    glass = union(ell(cx, cy, r), rect(cx - 0.06, 0.12, cx + 0.06, cy - r * 0.8))
    cv.over('#dfeef6', glass * 0.22)
    liquid = ell(cx, cy, r * 0.9) * band(cy - r * 0.45, 9)
    cv.over(vgrad('#ffe060', '#5a5e68', cy - r * 0.45, cy + r * 0.25), liquid)
    cv.over('#4a4e58', liquid * band(cy + r * 0.25, 9))
    cv.add('#fff0a0', blur(ell(cx, cy - r * 0.35, r * 0.7, 0.04), 0.03) * 0.5)
    for (dx, dy, rr) in ((-0.06, -0.20, 0.012), (0.04, -0.28, 0.009), (0.0, -0.36, 0.007), (0.08, -0.14, 0.01)):
        S(cv, ell(cx + dx, cy + dy, rr), '#ffd840', bv=0.004, gl=0.8, sh=0, ol=0.3)
    S(cv, sub(glass, union(ell(cx, cy, r - 0.018), rect(cx - 0.045, 0.10, cx + 0.045, cy - r * 0.8 + 0.02))), '#bcd8e8', bv=0.006, gl=0.9, sh=0.3, ol=0.5)
    S(cv, rect(cx - 0.075, 0.10, cx + 0.075, 0.13), '#bcd8e8', bv=0.006, gl=0.9, sh=0.2)
    cv.add('#ffffff', arc(cx, cy, r * 0.75, r * 0.75, 200, 250, mw(0.02, 0.008)) * 0.6)


@tech('stellar', field='field', thread='JG')
def hz_tech_rolling_stewardship(cv):
    # the plain vault door behind them, in a concrete wall
    S(cv, rect(XL, 0.86, XR, 1.02), vgrad('#8a8a8c', '#5a5a5e', 0.86, 1.0), bv=0.006, gl=0.2, sh=0.2)
    S(cv, rrect(0.24, 0.04, 0.76, 0.86, 0.03), vgrad('#a8acb0', '#6a6e74', 0.04, 0.86), bv=0.02, gl=0.3, sh=0.4)
    S(cv, rrect(0.29, 0.09, 0.71, 0.86, 0.02), vgrad('#c8ccd2', '#7a8088', 0.09, 0.86), bv=0.02, gl=0.6, sh=0.3)
    D(cv, rect(0.31, 0.11, 0.69, 0.84), '#9aa0a8')
    for y in (0.20, 0.72):
        S(cv, rrect(0.25, y - 0.05, 0.31, y + 0.05, 0.01), '#5a5e66', bv=0.006, gl=0.5, sh=0.2)
    # the older keeper (left, grey coat, white hair, a little bent) and the younger (right, taller, blue jacket)
    P1 = figure(cv, 0.24, 0.92, 0.60, d=1, pose='offer', coat='#7a7468', legs='#3a3a40', skin='#d8b49a', hat='cap', hatc='#4a4a52')
    P2 = figure(cv, 0.78, 0.94, 0.72, d=-1, pose='offer', coat='#2a5aa0', legs='#2a2a34', skin='#9a6a44', hat='hair', hatc='#1a1414')
    (x1, y1), (x2, y2) = P1['a1'][1], P2['a1'][1]
    bx, by = (x1 + x2) / 2, (y1 + y2) / 2
    S(cv, rot(rrect(bx - 0.11, by - 0.075, bx + 0.11, by + 0.055, 0.012), -4, bx, by), vgrad('#8a2a1e', '#5a160e', by - 0.075, by + 0.055), bv=0.012, gl=0.5, sh=0.45)
    D(cv, rot(rect(bx - 0.11, by + 0.035, bx + 0.10, by + 0.05), -4, bx, by), '#f4ecd0')
    D(cv, rot(rect(bx - 0.06, by - 0.05, bx + 0.06, by - 0.042), -4, bx, by), '#d8b050')
    for (x, y) in ((x1, y1), (x2, y2)):
        S(cv, ell(x, y, 0.028, 0.024), '#d8b49a' if x < 0.5 else '#9a6a44', bv=0.006, gl=0.3, sh=0.2)


# ===================================================================================== buildings (atomic)
@building('atomic', 'interior')
def hz_vitrification_plant(cv):
    room(cv, '#4a5058', '#2a2e34', 0.78, '#3a3c40', '#1a1a1e')
    S(cv, rect(XL, 0.14, XR, 0.18), '#6a7078', bv=0.006, sh=0.3)
    S(cv, rect(XL, 0.80, XR, 0.86), '#5a5e66', bv=0.008, gl=0.4, sh=0.35)
    cv.over('#2a2a2e', union(*[ell(x, 0.83, 0.018, 0.018) for x in np.arange(XL, XR, 0.07)]) * 0.8)
    for i, x in enumerate((0.13, 0.33, 0.53, 0.73, 0.93)):
        cyl(cv, x, 0.38, 0.80, 0.075, '#c0c8d0', open_=(i == 2), inner='#ff7a1a')
    m = ell(0.53, 0.38, 0.06, 0.016)
    cv.glow(m, '#ff8a20', 0.06, 1.0)
    S(cv, rect(0.49, 0.18, 0.57, 0.24), '#7a8088', bv=0.006, gl=0.4, sh=0.3)
    stream = rect(0.522, 0.24, 0.538, 0.38)
    cv.glow(stream, '#ff9a30', 0.03, 0.9)
    cv.over('#ffd070', stream)
    cv.add('#ff8a30', blur(ell(0.53, 0.50, 0.2, 0.25), 0.06) * 0.15)


@building('atomic', 'interior')
def hz_interim_storage_hall(cv):
    vx, vy = 0.50, 0.40
    cv.fill(vgrad('#b8bcc0', '#7a7e84', 0.0, vy))
    cv.over(vgrad('#8a8c8e', '#5a5c60', vy, 1.0), band(vy, 1.02))
    for k in range(6):
        t = 0.15 + 0.17 * k
        y = vy - (vy + 0.05) * t
        w = 0.06 + 0.4 * t
        cv.add('#ffffff', poly([(0.5 - w * 0.4, y), (0.5 + w * 0.4, y), (0.5 + w * 0.42, y - 0.02 * t), (0.5 - w * 0.42, y - 0.02 * t)]) * 0.7)
    cv.over('#6a6e74', lines([((vx, vy), (XL, -0.2)), ((vx, vy), (XR, -0.2))], mw(0.008, 0.003)) * 0.5)
    for t in (0.22, 0.34, 0.50, 0.72, 1.02):
        for side in (-1, 1):
            x = vx + side * 0.50 * t
            base = vy + 0.56 * t
            r = 0.12 * t
            h = 0.48 * t
            cyl(cv, x, base - h, base, r, '#a8a8a4', gloss=0.3, ry=r * 0.3)
            if t > 0.3:
                D(cv, rect(x - r, base - h * 0.85, x + r, base - h * 0.80), '#7a7a78')
    lightpool(cv, 0.5, 0.2, 0.5, '#ffffff', 0.15)


@building('atomic', 'interior')
def hz_hot_cell_laboratory(cv):
    room(cv, '#9a9c9e', '#6a6c70', 0.86, '#5a5c60', '#3a3c40')
    tex(cv, band(-1, 0.86), 0.08, 20)
    win = rrect(0.20, 0.30, 0.80, 0.74, 0.02)
    S(cv, rrect(0.16, 0.26, 0.84, 0.78, 0.03), '#4a4c52', bv=0.02, gl=0.4, sh=0.35)
    cv.over(vgrad('#f0b040', '#8a4a10', 0.30, 0.74), win)
    cv.add('#ffe0a0', blur(ell(0.42, 0.42, 0.18, 0.12), 0.04) * win * 0.4)
    # the slave tongs inside the cell, seen through the glass
    for x in (0.36, 0.64):
        cv.over('#5a3a10', line([(x, 0.30), (x + (0.06 if x < 0.5 else -0.06), 0.58)], mw(0.016, 0.006)) * win)
        cv.over('#5a3a10', union(line([(x + (0.06 if x < 0.5 else -0.06), 0.58), (x + (0.03 if x < 0.5 else -0.03), 0.64)], mw(0.01, 0.004)),
                                line([(x + (0.06 if x < 0.5 else -0.06), 0.58), (x + (0.09 if x < 0.5 else -0.09), 0.64)], mw(0.01, 0.004))) * win)
    cv.over('#4a2a08', rect(0.42, 0.62, 0.58, 0.70) * win * 0.7)
    cv.add('#ffffff', poly([(0.24, 0.72), (0.34, 0.32), (0.38, 0.32), (0.28, 0.72)]) * 0.15)
    # the master arms in front: through-wall tubes above the window, grips hanging
    for x in (0.30, 0.70):
        S(cv, rect(x - 0.03, 0.10, x + 0.03, 0.26), '#b8bec6', bv=0.008, gl=0.6, sh=0.35)
        limb(cv, [(x, 0.22), (x + (-0.08 if x < 0.5 else 0.08), 0.52), (x + (-0.04 if x < 0.5 else 0.04), 0.80)], 0.035, '#c8ced6')
        S(cv, rrect(x + (-0.04 if x < 0.5 else 0.04) - 0.03, 0.78, x + (-0.04 if x < 0.5 else 0.04) + 0.03, 0.88, 0.01), '#2a2a2e', bv=0.008, gl=0.4, sh=0.3)


@building('atomic', 'interior')
def hz_cooling_pond_hall(cv):
    room(cv, '#8a9098', '#5a6068', 0.34, '#7a8088', '#5a6068')
    S(cv, rect(XL, 0.06, XR, 0.10), '#e0b020', bv=0.006, gl=0.4, sh=0.35)
    pool = poly([(0.18, 0.40), (0.82, 0.40), (1.02, 0.90), (-0.02, 0.90)])
    S(cv, poly([(0.14, 0.37), (0.86, 0.37), (1.08, 0.93), (-0.08, 0.93)]), '#9aa0a8', bv=0.006, gl=0.3, sh=0.35)
    cv.over(vgrad('#0a3a9a', '#1aa8ff', 0.40, 0.90), pool)
    racks = Z()
    for j in range(5):
        t0, t1 = j / 5.0, (j + 0.8) / 5.0
        for i in range(6):
            def P_(u, v):
                y = 0.46 + 0.36 * v
                hw = 0.26 + 0.20 * v
                return (0.5 + (u - 0.5) * 2 * hw, y)
            u0, u1 = i / 6.0 + 0.01, (i + 0.85) / 6.0
            racks = union(racks, poly([P_(u0, t0), P_(u1, t0), P_(u1, t1), P_(u0, t1)], soft=0.3))
    cv.add('#7ae0ff', racks * pool * 0.35)
    cv.glow(pool, '#2ab0ff', 0.05, 0.4)
    cv.add('#bff4ff', blur(ell(0.5, 0.65, 0.3, 0.15), 0.06) * pool * 0.35)
    thin(cv, union(line([(XL, 0.84), (XR, 0.84)], mw(0.014, 0.005)), line([(XL, 0.92), (XR, 0.92)], mw(0.012, 0.005)),
                   lines([((x, 0.84), (x, 1.02)) for x in np.arange(-0.1, 1.2, 0.2)], mw(0.014, 0.005))), '#e8c020', sh=0.35)


@building('atomic', 'workshop')
def hz_decommissioning_works(cv):
    for (x0, x1, tag, kind) in ((0.02, 0.34, '#f0c020', 'pipe'), (0.36, 0.66, '#3a7ad8', 'block'), (0.68, 0.98, '#3ab04a', 'pipe')):
        S(cv, rect(x0, 0.60, x1, 0.92), vgrad('#7a7e86', '#4a4e56', 0.60, 0.92), bv=0.01, gl=0.3, sh=0.4)
        if kind == 'pipe':
            rng = cv.rng
            for k in range(7):
                x = x0 + 0.05 + (x1 - x0 - 0.1) * (k % 4) / 3 + (0.02 if k >= 4 else 0)
                y = 0.58 - (0.05 if k >= 4 else 0)
                r = 0.035
                S(cv, ell(x, y, r), '#c8ccd2', bv=0.008, gl=0.6, sh=0.25)
                D(cv, ell(x, y, r * 0.6), '#3a3e46', depth=-1)
        else:
            for (bx, by) in ((0.42, 0.56), (0.52, 0.56), (0.47, 0.49), (0.60, 0.56)):
                S(cv, rect(bx - 0.045, by - 0.045, bx + 0.045, by + 0.045), '#b8b4aa', bv=0.01, gl=0.2, sh=0.3)
        S(cv, rect((x0 + x1) / 2 - 0.06, 0.70, (x0 + x1) / 2 + 0.06, 0.78), tag, bv=0.006, gl=0.4, sh=0.2)
    # the remote cutting arm reaching down from above
    org = '#e88a1a'
    limb(cv, [(1.05, 0.06), (0.70, 0.12), (0.52, 0.34)], 0.05, org)
    S(cv, ell(0.70, 0.12, 0.04), '#3a3a40', bv=0.008, gl=0.4, sh=0.2)
    S(cv, ell(0.52, 0.34, 0.035), '#3a3a40', bv=0.008, gl=0.4, sh=0.2)
    S(cv, ell(0.46, 0.40, 0.075), '#d8dce2', bv=0.01, gl=0.8, sh=0.3)
    D(cv, ell(0.46, 0.40, 0.02), '#3a3a40')
    for (dx, dy) in ((-0.10, 0.08), (-0.13, 0.03), (-0.06, 0.11), (-0.14, 0.10)):
        cv.add('#ffd070', line([(0.42, 0.45), (0.42 + dx, 0.45 + dy)], mw(0.006, 0.0025)) * 0.9)
    cv.glow(ell(0.42, 0.46, 0.02), '#ffb040', 0.04, 0.9)


@building('atomic', 'country', tod='day', horizon=0.36)
def hz_low_level_waste_vault(cv):
    S(cv, poly([(XL, 0.50), (0.10, 0.40), (0.50, 0.30), (0.90, 0.34), (XR, 0.44), (XR, 0.56), (XL, 0.56)], soft=3), vgrad('#7ab84a', '#4a8a2a', 0.3, 0.56), bv=0.02, gl=0.2, sh=0.2, ol=0.3)
    S(cv, rect(-0.04, 0.50, 1.04, 0.96), '#c8c4bc', bv=0.01, gl=0.3, sh=0.35)
    cv.over('#6a6660', rect(0.04, 0.54, 0.96, 0.92))
    for x in (0.34, 0.66):
        S(cv, rect(x - 0.012, 0.53, x + 0.012, 0.93), '#bcb8b0', bv=0.004, gl=0.3, sh=0.3)
    for c in range(3):
        cx0 = 0.04 + c * 0.32 + 0.02
        for row, y in enumerate((0.66, 0.79, 0.92)):
            for i in range(2):
                if (c + row + i) % 5 == 4:
                    continue
                bx0 = cx0 + i * 0.135
                S(cv, rect(bx0, y - 0.115, bx0 + 0.125, y - 0.005), vgrad('#d0d4da', '#7a8088', y - 0.115, y), bv=0.006, gl=0.5, sh=0.25)
                cv.over('#5a6068', lines([((bx0 + 0.125 * t, y - 0.115), (bx0 + 0.125 * t, y - 0.005)) for t in (0.33, 0.66)], mw(0.005, 0.002)) * 0.5)


@wonder('atomic', 'desert', tod='day', horizon=0.62 if ICON else 0.40, ground='#d8b880', people='none', clouds=0.15, flank='dunes')
def hz_waste_isolation_pilot_plant(cv):
    g = 0.62
    if not ICON:
        salt_room(cv)
        return
    # the surface site: white buildings and the steel headframe on the flat desert
    sc = 1.0
    hx = 0.62
    S(cv, rect(0.08, g - 0.14 * sc, 0.52, g + 0.02), vgrad('#ffffff', '#d0d4d8', g - 0.14 * sc, g), bv=0.01, gl=0.3, sh=0.35)
    D(cv, rect(0.08, g - 0.14 * sc, 0.52, g - 0.12 * sc), '#9aa0a8')
    D(cv, union(*[rect(x, g - 0.09 * sc, x + 0.04 * sc, g - 0.05 * sc) for x in np.arange(0.12, 0.48, 0.08)]), '#4a5a6a', depth=-1)
    S(cv, rect(0.30, g - 0.22 * sc, 0.44, g - 0.13 * sc), '#f4f4f2', bv=0.008, gl=0.3, sh=0.3)
    headframe(cv, hx, g + 0.01, 0.50, '#a8b0ba')
    S(cv, rect(0.74, g - 0.08 * sc, 0.94, g + 0.02), vgrad('#f4f4f2', '#c8ccd0', g - 0.08 * sc, g), bv=0.008, gl=0.3, sh=0.3)


def salt_room(cv):
    """A disposal room mined in bedded salt 655 m down: banded walls, roof bolts, drums on pallets, a forklift."""
    VX, VY = 0.50, 0.44
    L, R, T, B = XMIN - 0.05, XMAX + 0.05, -0.04, 1.02

    def P(x, y, s):
        f = 1.0 - 0.84 * s
        return (VX + (x - VX) * f, VY + (y - VY) * f)
    cv.fill('#e4ddd2')
    # banded salt: horizontal beds on both walls run to the vanishing point
    beds = ('#efeae2', '#d0b49c', '#e6ddd2', '#c49a7c', '#ece6dc', '#cdb6a0', '#e2d8cc', '#b89478', '#ebe4da', '#d2bca8')
    n = len(beds)
    for side in (L, R):
        for i, c in enumerate(beds):
            y0, y1 = T + (B - T) * i / n, T + (B - T) * (i + 1) / n
            m = poly([P(side, y0, 0), P(side, y0, 1), P(side, y1, 1), P(side, y1, 0)], soft=1.0)
            cv.over(vgrad(lighten(c, 0.04), darken(c, 0.06), y0, y1), m)
    # roof and floor: pale crushed salt
    roof = poly([P(L, T, 0), P(R, T, 0), P(R, T, 1), P(L, T, 1)])
    cv.over(vgrad('#cfc8bc', '#e8e2d8', -0.1, VY), roof)
    floor = poly([P(L, B, 0), P(R, B, 0), P(R, B, 1), P(L, B, 1)])
    cv.over(vgrad('#efe9de', '#bdb5a8', VY, 1.0), floor)
    tex(cv, union(roof, floor), 0.08, 60)
    # roof bolt plates in rows, the lamp line along the crown
    bolts = []
    for s in np.linspace(0.02, 0.92, 12):
        for x in np.linspace(L + 0.25, R - 0.25, 5):
            px, py = P(x, T, s)
            r = 0.011 * (1 - 0.84 * s)
            bolts.append((px - r, py - r * 0.5, px + r, py + r * 0.5))
    cv.over('#7a746c', rects(bolts, soft=0.4))
    for s in np.linspace(0.05, 0.9, 9):
        px, py = P(0.5, T + 0.03, s)
        glowdot(cv, px, py, 0.012 * (1 - 0.84 * s) + 0.002, '#fff6dc', 0.9)
    cv.add('#fff4dc', blur(roof, 0.05) * 0.15)
    # the far face of the room
    a, b = P(L, T, 1), P(R, B, 1)
    cv.over(vgrad('#8a7e70', '#6a6056', a[1], b[1]), rect(a[0], a[1], b[0], b[1]))
    # drums stacked three high on pallets along both ribs, far to near (near ones as true cylinders)
    for s in np.linspace(0.94, 0.04, 11):
        f = 1.0 - 0.84 * s
        for side, inner in ((L, L + 0.34), (R, R - 0.34)):
            x0, y0 = P(min(side, inner), B, s)
            x1, _ = P(max(side, inner), B, s)
            w = (x1 - x0) / 3.15
            pal = 0.02 * f
            hgt = w * 1.3
            for k in range(3):
                base = y0 - k * (hgt + pal * 1.6)
                cv.over('#9a7448', rect(x0, base - pal, x1, base))
                for j in range(3):
                    cx_ = x0 + w * (j * 1.05 + 0.5)
                    top, bot = base - pal - hgt, base - pal
                    col = '#c8ccc8' if (j + k) % 3 else '#b4b8b0'
                    if s < 0.3:
                        cyl(cv, cx_, top + w * 0.12, bot, w * 0.5, col, gloss=0.5, ry=w * 0.12, sh=0.25)
                        cv.over(darken(col, 0.4), lines([((cx_ - w * 0.5, top + hgt * t), (cx_ + w * 0.5, top + hgt * t)) for t in (0.38, 0.70)], max(0.002, 0.004 * f)) * 0.6)
                    else:
                        cv.over(hgrad(lighten(col, 0.2), darken(col, 0.35), cx_ - w * 0.5, cx_ + w * 0.5), union(rect(cx_ - w * 0.5, top + w * 0.1, cx_ + w * 0.5, bot), ell(cx_, top + w * 0.1, w * 0.5, w * 0.1)))
                        cv.over(lighten(col, 0.15), ell(cx_, top + w * 0.1, w * 0.48, w * 0.09))
                        cv.over(darken(col, 0.4), lines([((cx_ - w * 0.5, top + hgt * t), (cx_ + w * 0.5, top + hgt * t)) for t in (0.38, 0.70)], max(0.0015, 0.004 * f)) * 0.5)
    # one forklift in the aisle bringing a pallet of drums
    s = 0.32
    f = 1.0 - 0.84 * s
    fx, fy = P(0.62, B, s)
    u = 0.42 * f
    S(cv, rrect(fx - u * 0.10, fy - u * 0.42, fx + u * 0.40, fy - u * 0.08, u * 0.04), vgrad('#f0b030', '#b87a10', fy - u * 0.42, fy - u * 0.08), bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(fx + u * 0.28, fy - u * 0.56, fx + u * 0.42, fy - u * 0.30), '#3a3a3e', bv=0.006, gl=0.4, sh=0.3)
    thin(cv, lines([((fx - u * 0.04, fy - u * 0.42), (fx - u * 0.04, fy - u * 0.86)), ((fx + u * 0.30, fy - u * 0.42), (fx + u * 0.30, fy - u * 0.86)), ((fx - u * 0.06, fy - u * 0.86), (fx + u * 0.32, fy - u * 0.86))], max(0.004, 0.012 * f)), '#2a2a2e', sh=0.2)
    figure(cv, fx + u * 0.14, fy - u * 0.36, u * 0.52, d=-1, pose='sit', coat='#3a5a8a', legs='#2a2a34', skin=SKINS[1], hat='hardhat', hatc='#f4f4f2')
    thin(cv, line([(fx - u * 0.14, fy - u * 0.02), (fx - u * 0.14, fy - u * 0.96)], max(0.006, 0.02 * f)), '#3a3a3e', sh=0.3)
    thin(cv, line([(fx - u * 0.14, fy - u * 0.30), (fx - u * 0.62, fy - u * 0.30)], max(0.004, 0.012 * f)), '#5a5a5e', sh=0.2)
    cv.over('#9a7448', rect(fx - u * 0.62, fy - u * 0.34, fx - u * 0.16, fy - u * 0.30))
    for j in range(3):
        drum(cv, fx - u * (0.54 - 0.16 * j), fy - u * 0.34, u * 0.15, '#d0d4d0')
    for x in (fx + u * 0.02, fx + u * 0.32):
        S(cv, ell(x, fy - u * 0.06, u * 0.07), '#1a1a1e', bv=0.006, sh=0.3)
    cv.mul(blur(ell(fx + u * 0.0, fy, u * 0.6, u * 0.05), 0.02), 0.5)


@building('transhuman', 'interior')
def hz_underground_rock_laboratory(cv):
    cv.fill(rgrad(0.5, 0.42, 0.75, '#8a8a8a', '#2a2a2c'))
    tex(cv, band(-1, 2), 0.35, 16)
    for k, s in enumerate((1.0, 0.70, 0.48, 0.32)):
        cx, base = 0.5, 0.48 + 0.48 * s
        prof = union(rect(cx - 0.44 * s, base - 0.50 * s, cx + 0.44 * s, base), ell(cx, base - 0.50 * s, 0.44 * s, 0.30 * s))
        cv.over('#3a3a3c', ring(cx, base - 0.50 * s, 0.44 * s, 0.30 * s, mw(0.008, 0.003)) * band(-9, base - 0.50 * s) * 0.5)
    cv.over('#141416', union(rect(0.43, 0.48, 0.57, 0.63), ell(0.5, 0.48, 0.07, 0.06)))
    cv.over('#5a5a5a', poly([(0.43, 0.63), (0.57, 0.63), (0.98, 1.02), (0.02, 1.02)]) * 0.8)
    for y in (0.08, 0.20, 0.30):
        glowdot(cv, 0.5, y + 0.02, mw(0.014, 0.006) * (1.3 - y * 2), '#ffffff', 0.9)
    lightpool(cv, 0.5, 0.25, 0.4, '#ffffff', 0.25)
    for (x, y, w, h, c) in ((0.10, 0.36, 0.12, 0.14, '#e8e8e4'), (0.80, 0.40, 0.10, 0.12, '#e8e8e4'), (0.25, 0.48, 0.06, 0.08, '#d8b040'), (0.70, 0.52, 0.05, 0.07, '#e8e8e4')):
        S(cv, rect(x, y, x + w, y + h), c, bv=0.006, gl=0.4, sh=0.35)
        D(cv, ell(x + w * 0.5, y + h * 0.4, w * 0.25), '#2a3a4a')
    for x in (0.10, 0.22, 0.80, 0.88):
        cv.over('#9aa0a8', ell(x, 0.34 if x < 0.5 else 0.38, 0.008) * 1.0)
    thin(cv, union(line(bez3((0.16, 0.50), (0.14, 0.80), (0.30, 0.86), (0.46, 0.66)), mw(0.016, 0.006)),
                   line(bez3((0.84, 0.52), (0.84, 0.82), (0.62, 0.92), (0.54, 0.66)), mw(0.016, 0.006)),
                   line(bez3((0.02, 0.98), (0.30, 0.90), (0.42, 0.76), (0.47, 0.64)), mw(0.016, 0.006))), '#f08020', sh=0.3)


@building('transhuman', 'lab')
def hz_encapsulation_plant(cv):
    cv.fill(vgrad('#fbfcfd', '#d8dee4', 0.0, 0.80))
    cv.over(vgrad('#e8ecf0', '#b8c0c8', 0.80, 1.0), band(0.80, 1.02))
    S(cv, rect(XL, 0.06, XR, 0.11), '#c8ced6', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.42, 0.11, 0.58, 0.16), '#8a9098', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, lines([((0.46, 0.16), (0.46, 0.20)), ((0.54, 0.16), (0.54, 0.20))], mw(0.01, 0.004)), '#6a7078')
    S(cv, rect(0.30, 0.84, 0.70, 0.90), '#5a6270', bv=0.008, gl=0.4, sh=0.35)
    canister(cv, 0.50, 0.22, 0.84, 0.15)
    cv.add('#ffffff', blur(rect(0.0, 0.0, 1.0, 0.06), 0.04) * 0.5)


@wonder('information', 'forest', tod='day', horizon=0.34 if ICON else 0.30, ground='#9aa08a', people='none', clouds=0.4)
def hz_onkalo_spent_fuel_repository(cv):
    g = 0.34 if ICON else 0.30
    # the surface: pines standing on low, pale, glacier-smoothed bedrock (whalebacks)
    rng = np.random.default_rng(5)
    px = 0.80 if ICON else 0.10
    xs = [x for x in np.arange(XL + 0.02, XR, 0.085 if ICON else 0.06) if abs(x - px) > 0.09]
    for x in xs:
        pine(cv, x + 0.02 * rng.random(), g - 0.03, (0.20 if ICON else 0.13) * (0.7 + 0.5 * rng.random()))
    amp = 0.05 if ICON else 0.03
    humps = [(XL, g + 0.05)] + [(x, g - 0.01 - amp * abs(math.sin(x * 6.0 + 0.6))) for x in np.linspace(XL, XR, 40)] + [(XR, g + 0.05)]
    rockface = poly(humps + [(XR, g + 0.06), (XL, g + 0.06)], soft=1.5)
    S(cv, rockface, vgrad('#e4dad6', '#a89a96', g - 0.06, g + 0.05), bv=0.02, gl=0.5, sh=0.25, ol=0.4)
    cv.over('#8a7e7a', lines([((x, g - 0.005), (x + 0.08, g + 0.004)) for x in np.arange(XL, XR, 0.13)], mw(0.004, 0.0015)) * rockface * 0.45)
    if not ICON:
        # the low grey surface building over the shafts
        S(cv, rect(0.70, g - 0.10, 1.02, g - 0.01), vgrad('#e0e4e8', '#a0a8b0', g - 0.10, g), bv=0.008, gl=0.3, sh=0.3)
        D(cv, union(*[rect(x, g - 0.07, x + 0.025, g - 0.045) for x in np.arange(0.73, 1.0, 0.05)]), '#3a4a5a', depth=-1)
    # the cut-away: grey granite and gneiss below
    gr = band(g + 0.04, 1.02)
    cv.over(vgrad('#9a9294', '#6e6668', g, 1.0), gr)
    tex(cv, gr, 0.4, 30 if ICON else 60)
    cv.over('#b89890', blobm(0.3, 0.6, 0.3, 0.1, cv.rng, 0.4, 12) * gr * 0.25)
    cv.over('#4a4446', lines([((XL, g + 0.20), (0.3, g + 0.26), (XR, g + 0.18)), ((XL, 0.78), (0.6, 0.72), (XR, 0.76))], mw(0.005, 0.002)) * gr * 0.4)
    cv.over('#2a2628', band(g + 0.035, g + 0.045) * 0.6)
    # the access tunnel from its portal, spiralling down (a helix: back half dark, front half lit)
    cx = 0.52 if ICON else 0.50
    rx, ry = (0.27, 0.05) if ICON else (0.30, 0.045)
    y0, y1 = (g + 0.12, 0.60) if ICON else (g + 0.10, 0.70)
    turns = 2.0 if ICON else 3.5
    tw = 0.042 if ICON else 0.022
    py = g + 0.035
    D(cv, union(rect(px - tw * 1.6, py - tw * 1.2, px + tw * 1.6, py + 0.005), ell(px, py - tw * 1.2, tw * 1.6, tw * 0.8) * band(-9, py - tw * 1.2)), '#1a1618', depth=-1)
    S(cv, sub(union(rect(px - tw * 2.2, py - tw * 1.6, px + tw * 2.2, py + 0.008), ell(px, py - tw * 1.6, tw * 2.2, tw * 1.2) * band(-9, py - tw * 1.6)), union(rect(px - tw * 1.6, py - tw * 1.2, px + tw * 1.6, py + 0.01), ell(px, py - tw * 1.2, tw * 1.6, tw * 0.8) * band(-9, py - tw * 1.2))), '#c8c8c4', bv=0.006, gl=0.3, sh=0.3)
    N = 400
    ts = np.linspace(0, turns * 2 * math.pi, N)
    pts = [(cx + rx * math.cos(t + math.pi), y0 + (y1 - y0) * t / ts[-1] + ry * math.sin(t + math.pi)) for t in ts]
    front = [math.sin(t + math.pi) > 0 for t in ts]
    lead = [(px, py), (px - 0.04 if ICON else px + 0.04, py + 0.03), pts[0]]
    thin(cv, line(lead, tw), '#2a2426', sh=0.1, ol=0.3)
    for want in (False, True):
        seg = []
        for p, fr in zip(pts, front):
            if fr == want:
                seg.append(p)
            elif seg:
                if len(seg) > 1:
                    if want:
                        thin(cv, line(seg, tw), '#2a2426', sh=0.15, ol=0.35)
                        cv.over('#c8c0b0', line(seg, tw * 0.35) * 0.55)
                    else:
                        cv.over('#3a3436', line(seg, tw * 0.8) * 0.85)
                seg = []
        if len(seg) > 1:
            if want:
                thin(cv, line(seg, tw), '#2a2426', sh=0.15, ol=0.35)
                cv.over('#c8c0b0', line(seg, tw * 0.35) * 0.55)
            else:
                cv.over('#3a3436', line(seg, tw * 0.8) * 0.85)
    for p in pts[::40 if ICON else 25]:
        glowdot(cv, p[0], p[1], tw * 0.18, '#ffe0a0', 0.6)
    # at depth: the central tunnel with deposition tunnels branching off it, receding
    yd = 0.68 if ICON else 0.78
    end = pts[-1]
    thin(cv, line([end, (end[0], yd)], tw), '#2a2426', sh=0.1, ol=0.3)
    cv.over('#2a2426', line([(XL, yd), (XR, yd)], tw * 0.9))
    for x in np.arange(XL + 0.06, XR, 0.14 if ICON else 0.11):
        cv.over('#3a3436', line([(x, yd), (x + 0.10, yd - 0.07)], tw * 0.55) * 0.9)
    # one deposition tunnel opened along its length: copper canisters in bored holes, bentonite around them
    gal_t, gal_b = yd + 0.04, yd + (0.11 if ICON else 0.08)
    cv.over(vgrad('#3a3436', '#2a2426', gal_t, gal_b), rect(XL, gal_t, XR, gal_b))
    for x in np.arange(XL + 0.03, XR, 0.075 if ICON else 0.06):
        glowdot(cv, x, gal_t + 0.008, 0.004, '#ffe0a0', 0.8)
    cr = 0.05 if ICON else 0.018
    for x in ((0.22, 0.50, 0.78) if ICON else np.arange(-0.15, XR - 0.05, 0.15)):
        D(cv, rect(x - cr * 1.5, gal_b, x + cr * 1.5, 1.0), '#c8b898', depth=-1)
        canister(cv, x, gal_b + cr * 0.6, 0.985, cr)


# ===================================================================================== capstone and late buildings
def seal(cv, cx, cy, r):
    """The agency's plain seal: a disc with a stylised mountain over a line and a small capsule beneath."""
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#5a7aa8', '#22365a'), bv=r * 0.12, gl=0.5, sh=0.4)
    S(cv, ring(cx, cy, r * 0.92, r * 0.92, max(mw(0.016, 0.006), r * 0.05)), '#e8ecf0', bv=r * 0.03, gl=0.6, sh=0)
    S(cv, poly([(cx - r * 0.62, cy + r * 0.10), (cx - r * 0.18, cy - r * 0.52), (cx + r * 0.02, cy - r * 0.24), (cx + r * 0.20, cy - r * 0.40), (cx + r * 0.62, cy + r * 0.10)]),
      vgrad('#ffffff', '#c8d0dc', cy - r * 0.5, cy + r * 0.1), bv=r * 0.04, gl=0.4, sh=0.2)
    S(cv, rect(cx - r * 0.70, cy + r * 0.16, cx + r * 0.70, cy + r * 0.22), '#f4f4f2', bv=r * 0.02, gl=0.4, sh=0.1)
    S(cv, rrect(cx - r * 0.18, cy + r * 0.40, cx + r * 0.18, cy + r * 0.56, r * 0.07), '#e8945a', bv=r * 0.04, gl=0.8, sh=0.15)


@wonder('transhuman', 'interior', national=True, people='none')
def hz_capstone_vault(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.75, '#4a6488', '#1a2840'))
        cv.over('#7a90b0', lines([((x, -0.1), (x, 1.1)) for x in np.arange(0.0, 1.0, 0.125)], mw(0.004, 0.0015)) * 0.15)
        S(cv, rect(XL, 0.88, XR, 1.02), vgrad('#8a5a34', '#4a2e18', 0.88, 1.0), bv=0.006, gl=0.3, sh=0.3)
        seal(cv, 0.52, 0.50, 0.34)
        return
    room(cv, '#4a6488', '#2a3e5e', 0.66, '#6a4a30', '#3a2618')
    cv.over('#7a90b0', lines([((x, 0.0), (x, 0.66)) for x in np.arange(XMIN, XMAX, 0.125)], 0.0015) * 0.2)
    # the window with the quiet coastal town
    win = rect(0.88, 0.08, 1.20, 0.52)
    cv.over(vgrad('#9ac4e8', '#d8ecf8', 0.08, 0.36), win)
    cv.over(vgrad('#3a7aa8', '#2a5a80', 0.36, 0.52), rect(0.88, 0.36, 1.20, 0.52))
    rng = cv.rng
    for i in range(7):
        x = 0.90 + i * 0.045
        h = 0.04 + 0.03 * rng.random()
        S(cv, rect(x, 0.36 - h, x + 0.04, 0.37), ('#e8dcc8', '#c85a3a', '#f0ece4', '#d8b878')[i % 4], bv=0.003, sh=0.1, ol=0.3)
        S(cv, poly([(x - 0.004, 0.36 - h), (x + 0.02, 0.33 - h), (x + 0.044, 0.36 - h)]), '#8a3a2a', bv=0.003, sh=0.1, ol=0.3)
    S(cv, sub(rect(0.86, 0.06, 1.22, 0.54), win), '#e8e4dc', bv=0.006, gl=0.3, sh=0.3)
    thin(cv, lines([((1.04, 0.08), (1.04, 0.52)), ((0.88, 0.30), (1.20, 0.30))], 0.006), '#e8e4dc')
    # coast maps on the left wall
    for (x0, y0) in ((-0.20, 0.10), (0.04, 0.14)):
        S(cv, rect(x0, y0, x0 + 0.20, y0 + 0.26), '#f2ecd8', bv=0.004, gl=0.2, sh=0.35)
        cv.over('#8ab0c8', rect(x0 + 0.01, y0 + 0.01, x0 + 0.19, y0 + 0.25))
        cv.over('#d8c8a0', blobm(x0 + 0.06, y0 + 0.13, 0.08, 0.12, rng, 0.35, 10) * rect(x0 + 0.01, y0 + 0.01, x0 + 0.19, y0 + 0.25))
    seal(cv, 0.50, 0.24, 0.13)
    # the long table with the cut-away model of the repository
    S(cv, poly([(-0.20, 0.70), (1.20, 0.70), (1.30, 0.86), (-0.30, 0.86)]), vgrad('#a86a3a', '#6a3e1e', 0.70, 0.86), bv=0.012, gl=0.5, sh=0.4)
    S(cv, rect(-0.30, 0.86, 1.30, 0.90), '#5a3418', bv=0.006, sh=0.3)
    mx0, mx1, my0, my1 = 0.24, 0.76, 0.48, 0.74
    S(cv, rect(mx0, my0, mx1, my1), '#a89a98', bv=0.01, gl=0.2, sh=0.45)
    S(cv, rect(mx0, my0 - 0.03, mx1, my0), '#6aa040', bv=0.006, gl=0.3, sh=0.0)
    tex(cv, rect(mx0, my0, mx1, my1), 0.3, 30)
    thin(cv, union(*[arc(0.60, my0 + 0.05 + k * 0.045, 0.07, 0.014, 0, 360, 0.006) for k in range(3)]), '#2a2426', sh=0, ol=0.2)
    cv.over('#2a2426', rect(mx0 + 0.02, my1 - 0.07, mx1 - 0.02, my1 - 0.05))
    for x in np.arange(mx0 + 0.05, mx1 - 0.03, 0.06):
        cv.over(COPPER_C, rect(x - 0.006, my1 - 0.05, x + 0.006, my1 - 0.025))
    for (x, c) in ((-0.10, '#2a3a5a'), (0.06, '#5a3a2a'), (0.92, '#3a3a3e'), (1.10, '#2a4a3a')):
        S(cv, rrect(x - 0.06, 0.88, x + 0.06, 1.02, 0.03), c, bv=0.01, gl=0.3, sh=0.3)


@building('transhuman', 'hall')
def hz_transmutation_reactor(cv):
    cv.fill(vgrad('#1a2438', '#0a0e18', 0.0, 0.84))
    S(cv, rect(XL, 0.84, XR, 1.02), vgrad('#4a5060', '#1a1e28', 0.84, 1.0), bv=0.006, sh=0.2)
    cx, top, base, r = 0.64, 0.30, 0.84, 0.25
    cv.glow(ell(cx, 0.56, r * 1.1, 0.30), '#3a8aff', 0.10, 0.5)
    pipe = rect(-0.10, 0.50, 0.42, 0.56)
    S(cv, pipe, vgrad('#e8ecf0', '#8a9098', 0.50, 0.56), bv=0.01, gl=0.7, sh=0.35)
    cv.glow(rect(-0.10, 0.525, 0.42, 0.535), '#7ac8ff', 0.02, 0.9)
    for x in (0.06, 0.24):
        S(cv, rect(x - 0.05, 0.44, x + 0.05, 0.62), '#2a4a9a', bv=0.01, gl=0.5, sh=0.35)
        D(cv, rect(x - 0.05, 0.515, x + 0.05, 0.545), '#e8ecf0')
    body = union(rect(cx - r, top, cx + r, base), ell(cx, top, r, 0.10))
    S(cv, body, hgrad('#dfe4ea', '#4a5260', cx - r, cx + r), bv=0.03, gl=0.6, sh=0.4)
    S(cv, ell(cx, top, r, 0.10), '#c8ced6', bv=0.02, gl=0.5, sh=0, ol=0.45)
    S(cv, ell(cx, top - 0.02, r * 0.55, 0.05), '#9aa0aa', bv=0.012, gl=0.6, sh=0.2)
    for y in (0.42, 0.70):
        D(cv, rect(cx - r, y, cx + r, y + 0.025), '#6a727e')
    win = rrect(cx - 0.10, 0.48, cx + 0.10, 0.60, 0.03)
    S(cv, win, '#3a4250', bv=0.008, gl=0.3, sh=0.0)
    m = rrect(cx - 0.08, 0.50, cx + 0.08, 0.58, 0.02)
    cv.over('#2a7aff', m)
    cv.glow(m, '#5ab8ff', 0.05, 0.9)
    cv.add('#cfeaff', rrect(cx - 0.05, 0.52, cx + 0.05, 0.56, 0.015) * 0.6)


@building('stellar', 'meadow', tod='day', horizon=0.68)
def hz_stewardship_chapter_house(cv):
    stone = '#a8a49a'
    S(cv, rect(0.08, 0.40, 0.92, 0.86), vgrad('#c0bcb2', '#8a867c', 0.40, 0.86), bv=0.01, gl=0.2, sh=0.4)
    cv.over(darken(stone, 0.3), lines([((0.08, y), (0.92, y)) for y in np.arange(0.44, 0.86, 0.045)] +
                                      [((x + (0.03 if int((y - 0.40) / 0.045) % 2 else 0), y), (x + (0.03 if int((y - 0.40) / 0.045) % 2 else 0), y + 0.045)) for y in np.arange(0.40, 0.86, 0.045) for x in np.arange(0.10, 0.92, 0.07)], mw(0.005, 0.002)) * rect(0.08, 0.40, 0.92, 0.86) * 0.35)
    S(cv, poly([(0.03, 0.41), (0.20, 0.24), (0.80, 0.24), (0.97, 0.41)]), vgrad('#5a6070', '#3a3e4a', 0.24, 0.41), bv=0.01, gl=0.3, sh=0.35)
    S(cv, ell(0.50, 0.36, 0.07), '#7a766c', bv=0.012, gl=0.3, sh=0.3)
    S(cv, ell(0.50, 0.36, 0.05), rgrad(0.48, 0.34, 0.07, '#5a8ad8', '#14286a'), bv=0.01, gl=0.8, sh=0, ol=0.5)
    cv.over('#c8d0e0', lines([((0.45, 0.36), (0.55, 0.36)), ((0.50, 0.31), (0.50, 0.41))], mw(0.006, 0.0025)) * 0.7)
    door = union(rect(0.40, 0.62, 0.60, 0.86), ell(0.50, 0.62, 0.10, 0.08) * band(-9, 0.62))
    S(cv, union(rect(0.37, 0.48, 0.63, 0.86), ell(0.50, 0.62, 0.13, 0.11) * band(-9, 0.62)), '#b8b4aa', bv=0.012, gl=0.3, sh=0.3)
    S(cv, door, vgrad('#7a4a26', '#4a2a14', 0.54, 0.86), bv=0.01, gl=0.3, sh=0.2)
    cv.over('#2a1608', lines([((x, 0.56), (x, 0.86)) for x in np.arange(0.44, 0.58, 0.04)], mw(0.006, 0.0025)) * door * 0.7)
    D(cv, rects([(0.40, 0.68, 0.60, 0.695), (0.40, 0.79, 0.60, 0.805)]), '#2a2a30')
    # the ledger carved over the lintel
    for k in (-1, 1):
        D(cv, poly([(0.50, 0.505), (0.50 + k * 0.10, 0.49), (0.50 + k * 0.10, 0.535), (0.50, 0.55)]), '#d0ccc2', bv=0.006, gl=0.3, ol=0.5)
    cv.over('#7a766c', lines([((0.50 + k * 0.02, 0.51 + j * 0.012), (0.50 + k * 0.08, 0.50 + j * 0.012)) for k in (-1, 1) for j in range(3)], mw(0.004, 0.0015)) * 0.7)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jg', procs=4)
