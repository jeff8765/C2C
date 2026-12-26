"""Round 14 "Cavalcade" - thread JH (the Tide: hydrography and tide prediction): 4 technology icons, 10 building
icons, 2 World Wonders and the capstone (icon 64 + splash 720 x 480 from ONE scene each) of
content/r14/staging/JH/art_JH.tsv. Painter r14-art-t4, 2026-12-06.

    python icons_r14_jh.py [ids] --procs 4                                                         -> out/r14_jh/icon
    $env:PAINT_MODE='splash'; python icons_r14_jh.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jh/splash

Real things: Kelvin's tide-predicting machine (1872-73: a wooden frame carrying a row of pulleys on cranks driven by
gear trains, one cord over them all to a pen on a paper drum, a crank handle at the end); TOPEX/Poseidon (1992: a
box-shaped bus wrapped in gold foil, one long solar array on a boom, a large nadir-pointing altimeter dish).
The capstone's icon shows the office's front on the quay, its splash the chart room inside (the brief's two views).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, smoke                                           # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
PAPER, NAVYB, COPPERP = '#f2e8cc', '#1e2e5a', '#c87a48'


# ===================================================================================== helpers
def wave_pts(x0, x1, y, amp, n=40, k=3.0, ph=0.0):
    return [(x, y + amp * math.sin((x - x0) / (x1 - x0) * k * 2 * math.pi + ph)) for x in np.linspace(x0, x1, n)]


def tide_curve(x0, x1, y, amp, n=48):
    """An irregular tidal curve: two constituents."""
    return [(x, y + amp * (0.7 * math.sin((x - x0) * 26) + 0.35 * math.sin((x - x0) * 11 + 1.3))) for x in np.linspace(x0, x1, n)]


def press(cv, cx, base, h, col='#6a4428'):
    """A wooden hand press in front view (cheeks, head, screw and bar, platen, bed)."""
    w = h * 0.62
    for k in (-1, 1):
        S(cv, rect(cx + k * w / 2 - h * 0.05, base - h, cx + k * w / 2 + h * 0.05, base), vgrad(lighten(col, 0.1), darken(col, 0.25), base - h, base), bv=0.008, sh=0.35)
    S(cv, rect(cx - w / 2 - h * 0.08, base - h * 1.04, cx + w / 2 + h * 0.08, base - h * 0.88), col, bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(cx - h * 0.03, base - h * 0.88, cx + h * 0.03, base - h * 0.60), '#7a7a80', bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(cx - w * 0.45, base - h * 0.70, cx + w * 0.75, base - h * 0.665), '#5a5a60', bv=0.003, gl=0.6, sh=0.2)
    S(cv, rect(cx - w * 0.36, base - h * 0.60, cx + w * 0.36, base - h * 0.50), lighten(col, 0.08), bv=0.006, sh=0.3)
    S(cv, rect(cx - w / 2 - h * 0.06, base - h * 0.40, cx + w / 2 + h * 0.06, base - h * 0.30), darken(col, 0.1), bv=0.006, sh=0.35)


def almanac_sheet(cv, x0, y0, x1, y1, ang=0, moon=True):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    S(cv, R_(rect(x0, y0, x1, y1)), vgrad(lighten(PAPER, 0.06), darken(PAPER, 0.1), y0, y1), bv=0.008, gl=0.2, sh=0.4, ol=0.45)
    w, h = x1 - x0, y1 - y0
    if moon:
        mx, my, mr = x0 + w * 0.25, y0 + h * 0.17, min(w, h) * 0.11
        D(cv, R_(sub(ell(mx, my, mr), ell(mx + mr * 0.45, my - mr * 0.15, mr * 0.85))), '#2a2a3a', ol=0.0)
    rows = lines([((x0 + w * 0.12, y0 + h * (0.36 + 0.09 * i)), (x0 + w * 0.40, y0 + h * (0.36 + 0.09 * i))) for i in range(6)] +
                 [((x0 + w * 0.52, y0 + h * (0.36 + 0.09 * i)), (x0 + w * (0.80 - 0.06 * (i % 2)), y0 + h * (0.36 + 0.09 * i))) for i in range(6)], mw(0.010, 0.004))
    cv.over('#2a2420', R_(rows) * 0.7)


def pulley_row(cv, x0, x1, y, r, n, col=BRASS, cord='#f4ecd8', crank=True):
    """A row of n pulleys on cranks (alternately higher and lower) with one cord running over and under them."""
    xs = np.linspace(x0, x1, n)
    ys = [y + (r * 0.9 if i % 2 else -r * 0.9) + r * 0.4 * math.sin(i * 1.7) for i in range(n)]
    pts = []
    for i, (x, yy) in enumerate(zip(xs, ys)):
        pts.append((x, yy - r if i % 2 == 0 else yy + r))
    if crank:
        for x, yy in zip(xs, ys):
            S(cv, rect(x - r * 0.12, yy, x + r * 0.12, y + r * 3.0), '#5a5a62', bv=0.003, gl=0.5, sh=0.2)
    for x, yy in zip(xs, ys):
        S(cv, ell(x, yy, r), rgrad(x - r * 0.3, yy - r * 0.3, r * 1.6, lighten(col, 0.35), darken(col, 0.3)), bv=r * 0.25, gl=0.8, sh=0.35)
        D(cv, ell(x, yy, r * 0.3), darken(col, 0.35), gl=0.5)
    cv.over(cord, line(pts, mw(0.008, 0.003)))
    return pts


def drum(cv, cx, cy, r, h, paper=PAPER, curve=True):
    """A paper drum (recording cylinder) seen from the side: width 2r, height h."""
    S(cv, rect(cx - r, cy - h / 2, cx + r, cy + h / 2), hgrad(darken(paper, 0.15), lighten(paper, 0.06), cx - r, cx + r), bv=r * 0.3, gl=0.5, sh=0.35)
    for yy in (cy - h / 2, cy + h / 2):
        S(cv, ell(cx, yy, r * 1.05, r * 0.22), BRASS, bv=0.004, gl=0.7, sh=0.2)
    if curve:
        cv.over('#1a1a2a', line(tide_curve(cx - r * 0.85, cx + r * 0.85, cy, h * 0.18), mw(0.009, 0.0035)) * rect(cx - r, cy - h / 2, cx + r, cy + h / 2))


def columns(cv, x0, x1, top, base, n, col='#c8c4b8'):
    g = (x1 - x0) / (n - 1)
    cw = g * 0.32
    for i in range(n):
        x = x0 + g * i
        S(cv, rect(x - cw / 2, top, x + cw / 2, base), hgrad(lighten(col, 0.12), darken(col, 0.22), x - cw / 2, x + cw / 2), bv=cw * 0.25, gl=0.4, sh=0.3)
        S(cv, rect(x - cw * 0.75, top - cw * 0.3, x + cw * 0.75, top), col, bv=cw * 0.1, gl=0.3, sh=0.2)


def launch(cv, cx, wl, L, d=1, hull='#f2f2ee', cab='#2a4a7a'):
    """A small motor survey launch: white hull, little cabin."""
    S(cv, poly([(cx - L / 2, wl - L * 0.14), (cx + d * L * 0.55, wl - L * 0.18), (cx + d * L * 0.42, wl + L * 0.04), (cx - d * L * 0.46, wl + L * 0.04)]),
      vgrad(lighten(hull, 0.05), darken(hull, 0.2), wl - L * 0.18, wl + L * 0.04), bv=0.008, gl=0.5, sh=0.3)
    D(cv, rect(cx - L / 2, wl - L * 0.02, cx + L * 0.5, wl + L * 0.01), '#c83a2a', ol=0.0)
    S(cv, rect(cx - L * 0.15, wl - L * 0.34, cx + L * 0.12, wl - L * 0.15), cab, bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(cx - L * 0.11, wl - L * 0.30, cx + L * 0.08, wl - L * 0.22), '#bfe4f8')


# ===================================================================================== technologies (4)
@tech('renaissance')
def hz_tech_tide_tables(cv):
    almanac_sheet(cv, 0.20, 0.08, 0.80, 0.76, ang=-4)
    sea = poly(wave_pts(-0.05, 1.05, 0.70, 0.035, k=2.5) + [(1.05, 1.05), (-0.05, 1.05)])
    S(cv, sea, vgrad('#4a9ad0', '#1a4a8a', 0.66, 1.0), bv=0.02, gl=0.5, sh=0.35)
    cv.over('#ffffff', line(wave_pts(-0.05, 1.05, 0.70, 0.035, k=2.5), mw(0.012, 0.005)) * 0.7)


@tech('renaissance')
def hz_tech_hydrographic_survey(cv):
    S(cv, rot(rect(0.08, 0.30, 0.92, 0.92), 3, 0.5, 0.6), vgrad('#f4ead0', '#d8c8a0', 0.3, 0.92), bv=0.01, gl=0.2, sh=0.45, ol=0.45)    # the chart
    land = poly([(0.09, 0.31), (0.50, 0.31), (0.46, 0.40), (0.36, 0.44), (0.30, 0.56), (0.18, 0.60), (0.09, 0.66)])
    D(cv, land, '#c8b078', ol=0.5)
    cv.over(NAVYB, line([(0.50, 0.31), (0.46, 0.40), (0.36, 0.44), (0.30, 0.56), (0.18, 0.60), (0.09, 0.66)], mw(0.010, 0.004)) * 0.8)
    for i, (x, y) in enumerate(((0.44, 0.52), (0.56, 0.48), (0.66, 0.60), (0.40, 0.70), (0.52, 0.80), (0.74, 0.76), (0.30, 0.82), (0.84, 0.56), (0.62, 0.88))):
        cv.over(NAVYB, lines([((x, y), (x + 0.025, y))] + ([((x + 0.035, y), (x + 0.05, y))] if i % 2 else []), mw(0.010, 0.004)) * 0.75)
    cv.over('#5a7ab0', arc(0.12, 0.40, 0.30, 0.30, 0, 90, mw(0.006, 0.0025)) * 0.5)
    # the lead line from the top right and the lead hanging over the chart
    ln = [(0.92, -0.02), (0.66, 0.40)]
    cv.over('#e8dcc0', line(ln, mw(0.012, 0.005)))
    for t, c in ((0.25, '#c83a2a'), (0.45, '#f4f4f0'), (0.65, '#2a4a8a')):
        x, y = ln[0][0] + (ln[1][0] - ln[0][0]) * t, ln[0][1] + (ln[1][1] - ln[0][1]) * t
        S(cv, ell(x, y, 0.018), c, bv=0.004, gl=0.4, sh=0.2)
    S(cv, poly([(0.62, 0.40), (0.70, 0.40), (0.73, 0.62), (0.59, 0.62)]), vgrad('#a8acb4', '#4a4e56', 0.40, 0.62), bv=0.02, gl=0.6, sh=0.45)
    S(cv, ell(0.66, 0.62, 0.07, 0.02), '#5a5e66', bv=0.006, gl=0.3, sh=0.3)


@tech('atomic')
def hz_tech_echo_sounding(cv):
    cv.over(vgrad('#1a5a8a', '#06142a', 0.28, 1.0), band(0.28, 1.05))
    cv.over('#8ac8f0', line(wave_pts(-0.05, 1.05, 0.28, 0.008, k=6), mw(0.010, 0.004)) * 0.6)
    floor = poly([(-0.05, 1.05), (-0.05, 0.86), (0.10, 0.80), (0.22, 0.88), (0.34, 0.74), (0.46, 0.84), (0.58, 0.78), (0.70, 0.90), (0.84, 0.76), (1.05, 0.84), (1.05, 1.05)])
    S(cv, floor, vgrad('#d8b880', '#7a5a30', 0.74, 1.0), bv=0.02, gl=0.3, sh=0.3)
    ship(cv, 0.42, 0.29, 0.34, kind='steamer', d=1, hull='#2a2a30', upper='#f2efe8', funnel='#c8a030')
    for i, r in enumerate((0.12, 0.22, 0.32)):                                                         # pulses down
        cv.add('#ffffff', arc(0.42, 0.32, r, r * 0.8, 50, 130, mw(0.014, 0.005)) * (0.85 - 0.15 * i))
    for i, r in enumerate((0.10, 0.20)):                                                                # echoes up from the floor
        cv.add('#7affd0', arc(0.42, 0.78, r, r * 0.7, 225, 315, mw(0.010, 0.004)) * (0.6 - 0.15 * i))


@tech('atomic')
def hz_tech_satellite_altimetry(cv):
    def hv(x):
        return 0.13 * np.sin(2 * math.pi * 1.25 * x - 0.785)
    top = [(x, 0.54 - hv(x)) for x in np.linspace(-0.05, 1.05, 50)]
    sea = poly(top + [(1.05, 0.86), (-0.05, 0.86)])
    S(cv, sea, '#1a3a9a', bv=0.02, gl=0.4, sh=0.4)
    t = (hv(XN) + 0.13) / 0.26                                                                           # the column's height -> colour
    stops = (0.0, 0.35, 0.65, 1.0)
    img = np.stack([np.interp(t, stops, [C(c)[k] for c in ('#1a3a9a', '#3aa0e0', '#f0d040', '#e83a2a')]) for k in range(3)], -1)
    cv.over(img, sea * 0.95)
    cv.mul(sea * np.clip((YN - 0.62) * 4, 0, 1), 0.45)
    cv.over('#ffffff', line(top, mw(0.010, 0.004)) * 0.6)
    S(cv, rect(-0.05, 0.86, 1.05, 0.92), '#0e1a3a', bv=0.006, sh=0.3)
    cx = 0.30
    cy = min(p[1] for p in top if abs(p[0] - cx) < 0.04)
    cv.add('#ffffff', line([(cx, 0.06), (cx, cy)], mw(0.010, 0.004)) * 0.9)
    cv.glow(ell(cx, cy, 0.015), '#ffffff', 0.03, 0.9)
    for y in np.arange(0.12, cy - 0.02, 0.10):
        cv.add('#ffffff', line([(cx - 0.025, y), (cx + 0.025, y)], mw(0.008, 0.003)) * 0.7)


# ===================================================================================== buildings (10)
@building('renaissance', 'interior')
def hz_tide_almanac_printer(cv):
    S(cv, rect(0.62, 0.08, 0.94, 0.44), '#5a3a22', bv=0.01, sh=0.3)                                      # window: a ship's mast
    cv.over(vgrad('#8ab8e0', '#d8ecf4', 0.10, 0.42), rect(0.645, 0.10, 0.915, 0.42))
    cv.over('#2a5a8a', rect(0.645, 0.34, 0.915, 0.42) * 0.7)
    S(cv, union(rect(0.765, 0.12, 0.78, 0.38), rect(0.70, 0.18, 0.86, 0.19), rect(0.72, 0.26, 0.84, 0.27)), '#4a3020', bv=0.002, sh=0.1, ol=0.3)
    cv.over('#5a3a22', lines([((0.78, 0.10), (0.78, 0.42)), ((0.645, 0.26), (0.915, 0.26))], mw(0.012, 0.005)) * 0.0)
    press(cv, 0.36, 0.92, 0.62)
    almanac_sheet(cv, 0.58, 0.50, 0.94, 0.90, ang=6)


@building('renaissance', 'harbour', tod='day', water='#2a7a6a')
def hz_harbour_tide_pole(cv):
    S(cv, poly([(-0.05, 0.50), (0.30, 0.50), (0.42, 1.05), (-0.05, 1.05)]), vgrad('#b8b0a0', '#6a6458', 0.5, 1.0), bv=0.012, gl=0.2, sh=0.4)   # stone quay
    cv.over('#5a5448', lines([((0.0, y), (0.30 + (y - 0.5) * 0.22, y)) for y in np.arange(0.56, 1.0, 0.06)], mw(0.006, 0.0025)) * 0.5)
    S(cv, rect(-0.05, 0.47, 0.31, 0.51), '#d0c8b8', bv=0.006, sh=0.3)
    cv.over(vgrad('#3a8a7a', '#14403a', 0.5, 1.0), poly([(0.30, 0.62), (1.05, 0.62), (1.05, 1.05), (0.42, 1.05)]) * 0.0)
    px, w = 0.66, 0.045
    pole = rect(px - w, 0.06, px + w, 0.86)
    S(cv, pole, '#f4f2ea', bv=0.012, gl=0.5, sh=0.4)
    cv.over('#1a1a1e', pole * union(*[band(0.06 + i * 0.08, 0.06 + (i + 0.5) * 0.08) for i in range(10)]))
    cv.add('#ffffff', rect(px - w * 0.6, 0.06, px - w * 0.2, 0.86) * 0.15)
    for i in range(4):                                                                                    # reflection in the water
        y = 0.88 + i * 0.03
        cv.over('#1a1a1e' if i % 2 == 0 else '#e8f0ea', rect(px - w * 1.1, y, px + w * 1.1, y + 0.012) * 0.45)
    cv.add('#ffffff', line(wave_pts(0.36, 1.05, 0.865, 0.006, k=8), mw(0.008, 0.003)) * 0.5)


@building('renaissance', 'coast', tod='day')
def hz_bar_pilots_lookout(cv):
    cv.over('#5a9ac8', poly([(0.40, 0.66), (0.70, 0.66), (1.05, 0.86), (1.05, 1.05), (0.80, 1.05)]))     # river mouth
    S(cv, poly([(-0.05, 1.05), (-0.05, 0.70), (0.20, 0.62), (0.44, 0.70), (0.66, 0.90), (0.74, 1.05)]), vgrad('#e8d4a0', '#b89a60', 0.62, 1.0), bv=0.03, gl=0.2, sh=0.3)
    grass(cv, 0.64, 0.74, '#7a8a4a', n=26, h=0.05, x0=0.0, x1=0.46)
    tx, tb = 0.28, 0.80
    S(cv, union(line([(tx - 0.10, tb), (tx - 0.06, 0.36)], 0.022), line([(tx + 0.10, tb), (tx + 0.06, 0.36)], 0.022),
                line([(tx - 0.09, 0.66), (tx + 0.08, 0.50)], 0.014), line([(tx + 0.09, 0.66), (tx - 0.08, 0.50)], 0.014)), '#6a4a2a', bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(tx - 0.12, 0.22, tx + 0.12, 0.37), '#8a5a32', bv=0.01, gl=0.3, sh=0.4)                          # the cabin
    D(cv, rect(tx - 0.09, 0.25, tx + 0.09, 0.31), '#2a3440', depth=-1)
    S(cv, poly([(tx - 0.15, 0.23), (tx, 0.14), (tx + 0.15, 0.23)]), '#5a3a22', bv=0.008, sh=0.3)
    # the pilot boat with a red sail beyond
    S(cv, poly([(0.62, 0.70), (0.92, 0.70), (0.88, 0.75), (0.66, 0.75)]), '#2a2a30', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.77, 0.68), (0.77, 0.36), (0.92, 0.66)]), vgrad('#e84a32', '#a8281e', 0.36, 0.68), bv=0.01, gl=0.4, sh=0.3)
    S(cv, poly([(0.75, 0.68), (0.75, 0.44), (0.65, 0.66)]), '#d8442e', bv=0.008, gl=0.3, sh=0.25)
    S(cv, rect(0.757, 0.34, 0.765, 0.70), '#3a2a1a', bv=0.002, sh=0.1, ol=0.3)


@building('renaissance', 'interior')
def hz_chart_depot(cv):
    x0, x1, y0, y1 = 0.06, 0.94, 0.08, 0.62
    S(cv, rect(x0, y0, x1, y1), '#6a4424', bv=0.012, sh=0.4)
    for r in range(4):
        for c in range(5):
            cx0, cy0 = x0 + 0.02 + c * 0.172, y0 + 0.02 + r * 0.13
            D(cv, rect(cx0, cy0, cx0 + 0.16, cy0 + 0.115), '#2a1a0e', depth=-1)
            if (r + c) % 3 == 0:                                                                          # flat charts
                D(cv, rect(cx0 + 0.01, cy0 + 0.07, cx0 + 0.15, cy0 + 0.11), '#e8dcc0')
            else:                                                                                         # rolled charts, ends on
                for k in range(3):
                    S(cv, ell(cx0 + 0.035 + k * 0.045, cy0 + 0.075, 0.021), rgrad(cx0 + 0.03 + k * 0.045, cy0 + 0.07, 0.03, '#fbf4e0', '#c8b48a'), bv=0.006, gl=0.4, sh=0.2, ol=0.4)
                    D(cv, ell(cx0 + 0.035 + k * 0.045, cy0 + 0.075, 0.006), '#8a7a5a', ol=0.0)
    S(cv, rect(-0.05, 0.70, 1.05, 1.05), vgrad('#7a5030', '#3a2416', 0.7, 1.0), bv=0.01, gl=0.3, sh=0.4)      # table
    S(cv, rot(rect(0.18, 0.74, 0.66, 0.94), -4, 0.42, 0.84), vgrad('#e8a070', '#9a5030', 0.74, 0.94), bv=0.012, gl=0.8, sh=0.45)   # copper plate
    cv.over('#6a3010', rot(line([(0.22, 0.80), (0.30, 0.78), (0.36, 0.84), (0.46, 0.82), (0.50, 0.90)], mw(0.008, 0.003)), -4, 0.42, 0.84) * 0.6)
    S(cv, rot(rect(0.62, 0.84, 0.90, 0.86), 20, 0.76, 0.85), '#8a5a2a', bv=0.004, gl=0.4, sh=0.3)          # burin
    S(cv, rot(poly([(0.90, 0.84), (0.95, 0.85), (0.90, 0.86)]), 20, 0.76, 0.85), '#c8ccd4', bv=0.003, gl=0.8, sh=0.2)


@building('renaissance', 'harbour', tod='day')
def hz_survey_sloop_yard(cv):
    S(cv, poly([(-0.05, 0.94), (0.70, 0.60), (0.86, 0.60), (0.20, 1.05), (-0.05, 1.05)]), '#8a7a5a', bv=0.01, gl=0.2, sh=0.3)   # slipway
    cv.over('#5a4a30', lines([((x, 0.95 - (x + 0.05) * 0.45), (x + 0.08, 0.98 - (x + 0.05) * 0.45)) for x in np.arange(0.0, 0.7, 0.07)], mw(0.008, 0.003)) * 0.6)
    # the two-masted survey ship on the slip
    hull = poly([(0.06, 0.66), (0.80, 0.50), (0.74, 0.62), (0.52, 0.72), (0.16, 0.80)])
    S(cv, hull, vgrad('#8a5a32', '#4a2c18', 0.5, 0.8), bv=0.02, gl=0.3, sh=0.45)
    D(cv, line([(0.08, 0.68), (0.79, 0.52)], mw(0.012, 0.005)), '#f2e8d0', ol=0.0)
    for x, h in ((0.30, 0.48), (0.58, 0.42)):
        y = 0.66 - (x - 0.06) * 0.20
        S(cv, rect(x - 0.008, y - h, x + 0.008, y), '#4a3020', bv=0.003, sh=0.2)
        S(cv, poly([(x + 0.01, y - h + 0.04), (x + 0.01, y - 0.06), (x + 0.16, y - 0.08)]), vgrad('#fbf6ea', '#d8ccb0', y - h, y), bv=0.008, gl=0.3, sh=0.3)
    # the quay: a sounding lead and a coil of line
    S(cv, rect(0.62, 0.80, 1.05, 1.05), vgrad('#b0a898', '#7a7266', 0.8, 1.0), bv=0.01, gl=0.2, sh=0.4)
    S(cv, ring(0.76, 0.88, 0.08, 0.035, mw(0.022, 0.009)), '#d8c8a0', bv=0.006, gl=0.4, sh=0.3)
    S(cv, ring(0.76, 0.875, 0.05, 0.022, mw(0.018, 0.007)), '#c8b890', bv=0.004, gl=0.4, sh=0.2)
    S(cv, poly([(0.88, 0.80), (0.93, 0.80), (0.95, 0.92), (0.86, 0.92)]), vgrad('#a8acb4', '#4a4e56', 0.8, 0.92), bv=0.012, gl=0.6, sh=0.4)
    cv.over('#d8c8a0', line([(0.84, 0.88), (0.905, 0.80)], mw(0.008, 0.003)))


@building('renaissance', 'harbour', tod='day', water='#3a7090')
def hz_harbour_datum_office(cv):
    S(cv, rect(-0.05, 0.62, 0.62, 0.70), '#8a6a4a', bv=0.008, gl=0.3, sh=0.4)                             # the pier
    for x in np.arange(0.0, 0.62, 0.12):
        S(cv, rect(x, 0.70, x + 0.03, 0.96), '#5a4030', bv=0.004, sh=0.3)
    house(cv, 0.24, 0.62, 0.34, 0.24, wall='#a8a49a', roof='pyramid', roofc='#4a4e56', rh=0.12, courses='stone', windows='none', door=True)
    # the recording drum on its stand, the pen drawing a wavy line
    S(cv, rect(0.56, 0.56, 0.96, 0.60), '#3a3a40', bv=0.006, gl=0.4, sh=0.4)
    for x in (0.60, 0.92):
        S(cv, rect(x - 0.012, 0.60, x + 0.012, 0.90), '#3a3a40', bv=0.004, sh=0.3)
    drum(cv, 0.76, 0.40, 0.14, 0.28)
    S(cv, rect(0.88, 0.20, 0.90, 0.40), '#6a6a70', bv=0.003, sh=0.2)
    S(cv, line([(0.89, 0.24), (0.80, 0.41)], mw(0.012, 0.005)), '#6a6a70', bv=0.003, gl=0.5, sh=0.2)
    glowdot(cv, 0.80, 0.41, 0.008, '#2a2a6a', 0.3)


@building('renaissance', 'coast', tod='day', water='#2a8a8a')
def hz_tidal_institute(cv):
    S(cv, rect(-0.05, 0.80, 1.05, 0.88), vgrad('#c8c0b0', '#8a8274', 0.8, 0.88), bv=0.008, gl=0.2, sh=0.4)      # the sea wall
    b = house(cv, 0.50, 0.80, 0.80, 0.50, wall='#b0533a', roof='hip', roofc='#4a4e56', rh=0.08, courses='brick', windows='none', door=True, doorc='#2a2a30')
    for x in (0.18, 0.32, 0.68, 0.82):
        D(cv, union(rect(x - 0.035, 0.52, x + 0.035, 0.68), ell(x, 0.52, 0.035)), '#2a3440', depth=-1)
        S(cv, rect(x - 0.04, 0.68, x + 0.04, 0.70), '#f0ece0', bv=0.003, sh=0.2)
    S(cv, rect(0.10, 0.44, 0.90, 0.46), '#f0ece0', bv=0.004, sh=0.2)
    cx, cy, r = 0.50, 0.42, 0.15                                                                          # the tide clock: one hand
    S(cv, ell(cx, cy, r), '#f4f2ea', bv=0.02, gl=0.5, sh=0.45)
    S(cv, ring(cx, cy, r, r, mw(0.02, 0.008)), '#2a6a5a', bv=0.006, gl=0.6, sh=0)
    cv.over('#2a2a30', lines([((cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72), (cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], mw(0.010, 0.004)))
    cv.over('#2a7a9a', ell(cx, cy + r * 0.45, r * 0.55, r * 0.18) * 0.0)
    D(cv, union(arc(cx, cy + 0.02, r * 0.45, r * 0.18, 20, 160, mw(0.010, 0.004))), '#3a8aa8', ol=0.0)
    S(cv, rot(poly([(cx - 0.01, cy), (cx, cy - r * 0.78), (cx + 0.01, cy)]), -35, cx, cy), '#1a1a20', bv=0.003, gl=0.5, sh=0.2)
    S(cv, ell(cx, cy, 0.015), '#1a1a20', bv=0.004, sh=0.1)


@building('atomic', 'harbour', tod='day', water='#2a5a7a')
def hz_echo_sounding_survey_base(cv):
    S(cv, poly([(0.50, 0.86), (0.62, 0.86), (0.96, 1.05), (0.80, 1.05)]), '#8a8a86', bv=0.008, gl=0.2, sh=0.3)   # slipway into the water
    house(cv, 0.30, 0.86, 0.56, 0.24, wall='#a8acb0', roof='flat', windows='band', winc='#2a3a4a', door=True, doorc='#3a4a5a')
    S(cv, rect(0.02, 0.58, 0.58, 0.62), '#d8dce0', bv=0.004, sh=0.2)
    mx = 0.18
    S(cv, union(line([(mx - 0.06, 0.62), (mx, 0.06)], mw(0.014, 0.006)), line([(mx + 0.06, 0.62), (mx, 0.06)], mw(0.014, 0.006)),
                *[line([(mx - 0.06 * (1 - t), 0.62 - 0.56 * t), (mx + 0.06 * (1 - t - 0.12), 0.62 - 0.56 * (t + 0.12))], mw(0.008, 0.003)) for t in (0.1, 0.3, 0.5, 0.7)]),
      '#c8ccd2', bv=0.003, gl=0.5, sh=0.3)
    glowdot(cv, mx, 0.06, 0.012, '#ff4a3a', 0.8)
    launch(cv, 0.72, 0.80, 0.30, d=1)
    launch(cv, 0.84, 0.70, 0.22, d=-1, cab='#3a6a5a')


@building('atomic', 'interior')
def hz_storm_surge_warning_centre(cv):
    cv.mul(band(-1, 2), 0.7)
    # the window onto the storm: dark sky, a breaking wave
    wx0, wx1, wy0, wy1 = 0.50, 0.96, 0.08, 0.56
    S(cv, rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.02), '#2a2e36', bv=0.008, sh=0.35)
    W = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#2a2f3c', '#6a7480', wy0, wy1), W)
    wave = poly([(wx0, wy1), (wx0, 0.40), (0.62, 0.30), (0.74, 0.22), (0.84, 0.26), (0.80, 0.32), (0.88, 0.38), (wx1, 0.42), (wx1, wy1)])
    cv.over(vgrad('#3a6a7a', '#1a3a4a', 0.22, wy1), wave * W)
    cv.over('#e8f0f4', poly([(0.74, 0.22), (0.84, 0.26), (0.80, 0.32), (0.76, 0.27)]) * W * 0.9)
    cv.over('#e8f0f4', W * union(arc(0.80, 0.30, 0.06, 0.05, 180, 330, mw(0.016, 0.006)), line([(0.52, 0.42), (0.62, 0.32), (0.72, 0.24)], mw(0.012, 0.005))) * 0.9)
    cv.add('#ffffff', W * lines([((x, 0.46 + 0.02 * (i % 3)), (x + 0.06, 0.44 + 0.02 * (i % 3))) for i, x in enumerate(np.arange(0.52, 0.94, 0.07))], mw(0.008, 0.003)) * 0.4)
    S(cv, rect(0.725, wy0, 0.735, wy1), '#2a2e36', bv=0.002, sh=0.1, ol=0.3)
    # the wall map of the sea
    S(cv, rect(0.04, 0.10, 0.44, 0.52), '#e8ecf0', bv=0.008, sh=0.35)
    D(cv, rect(0.06, 0.12, 0.42, 0.50), '#3a7ab8', ol=0.3)
    D(cv, poly([(0.06, 0.12), (0.20, 0.12), (0.16, 0.24), (0.24, 0.34), (0.20, 0.50), (0.06, 0.50)]), '#7aa05a', ol=0.3)
    D(cv, poly([(0.42, 0.20), (0.34, 0.30), (0.38, 0.50), (0.42, 0.50)]), '#7aa05a', ol=0.3)
    for (x, y) in ((0.26, 0.24), (0.30, 0.40)):
        cv.over('#ffffff', ring(x, y, 0.04, 0.03, mw(0.008, 0.003)) * 0.7)
    # the red warning lamp on the console
    S(cv, rect(-0.05, 0.70, 1.05, 1.05), vgrad('#3a3e46', '#1a1c22', 0.7, 1.0), bv=0.01, gl=0.3, sh=0.4)
    cv.glow(ell(0.50, 0.66, 0.06), '#ff3020', 0.12, 1.0)
    S(cv, union(ell(0.50, 0.66, 0.055, 0.06) * band(-9, 0.68), rect(0.43, 0.68, 0.57, 0.72)), '#ff4a30', bv=0.02, gl=0.9, sh=0.3)
    for x, c in ((0.16, '#40ff80'), (0.26, '#ffcc40'), (0.76, '#40c0ff'), (0.86, '#40ff80')):
        glowdot(cv, x, 0.80, 0.012, c, 0.7)


@building('atomic', 'lab', tod='night')
def hz_altimetry_data_centre(cv):
    cv.mul(band(-1, 2), 0.35)
    # the big screen at the back: an ocean-height map in bands
    sx0, sx1, sy0, sy1 = 0.22, 0.78, 0.10, 0.42
    S(cv, rect(sx0 - 0.02, sy0 - 0.02, sx1 + 0.02, sy1 + 0.02), '#1a1a1e', bv=0.006, sh=0.3)
    scr = rect(sx0, sy0, sx1, sy1)
    cv.over('#2a3a9a', scr)
    for y, c in ((0.20, '#3a9ad8'), (0.24, '#40c0a0'), (0.27, '#f0d040'), (0.29, '#e8602a'), (0.30, '#e83a2a')):
        cv.over(c, scr * poly(wave_pts(sx0, sx1, y, 0.02, k=1.5, ph=0.5) + [(sx1, 0.62 - y), (sx0, 0.62 - y)]) * 0.9)
    cv.over('#4a7a3a', scr * union(ell(0.26, 0.16, 0.05, 0.04), ell(0.74, 0.34, 0.05, 0.06)))
    cv.glow(scr, '#4a8ad0', 0.05, 0.35)
    # racks in perspective on both sides
    for side in (-1, 1):
        for i, t in enumerate((0.0, 0.35, 0.6)):
            xa, xb = 0.5 + side * (0.48 - t * 0.28), 0.5 + side * (0.36 - t * 0.24)
            ya, yb = 0.20 + t * 0.14, 0.96 - t * 0.26
            q = poly([(xa, ya), (xb, ya + 0.04), (xb, yb - 0.04), (xa, yb)])
            S(cv, q, hgrad('#4a4e56', '#2a2c32', min(xa, xb), max(xa, xb)), bv=0.006, gl=0.3, sh=0.35)
            for j in range(6):
                y = ya + 0.05 + j * (yb - ya - 0.08) / 6
                glowdot(cv, (xa + xb) / 2, y + 0.02, 0.006, ('#40ff80', '#40c0ff', '#ffcc40')[(i + j) % 3], 0.7)
    cv.over('#2a2c32', band(0.92, 1.05))


# ===================================================================================== World Wonders (2) + capstone
def _kelvin_splash(cv):
    # the window on the harbour at low water, the scientist at the handle, the assistant with the ledger
    S(cv, rect(-0.24, 0.10, 0.00, 0.50), '#4a3222', bv=0.01, sh=0.3)
    cv.over(vgrad('#b8c4cc', '#e0e4e4', 0.12, 0.48), rect(-0.22, 0.12, -0.02, 0.48))
    cv.over('#8a7a5a', rect(-0.22, 0.40, -0.02, 0.48))                                               # mud flats at low water
    cv.over('#5a7a8a', rect(-0.22, 0.38, -0.02, 0.41) * 0.8)
    S(cv, union(rect(-0.10, 0.26, -0.095, 0.40), poly([(-0.16, 0.40), (-0.04, 0.40), (-0.06, 0.43), (-0.14, 0.43)])), '#3a2a1a', bv=0.002, sh=0.1, ol=0.3)
    cv.over('#4a3222', lines([((-0.12, 0.12), (-0.12, 0.48)), ((-0.22, 0.30), (-0.02, 0.30))], 0.006))
    # no figures: the machine is the subject. A side table with the open ledger of tide tables and a lamp
    S(cv, rect(0.96, 0.70, 1.22, 0.74), '#6a2a1a', bv=0.008, gl=0.4, sh=0.4)
    for x in (0.99, 1.19):
        S(cv, rect(x - 0.012, 0.74, x + 0.012, 0.98), '#4a1a10', bv=0.004, sh=0.3)
    for k in (-1, 1):
        S(cv, poly([(1.09, 0.69), (1.09 + k * 0.09, 0.675), (1.09 + k * 0.09, 0.70), (1.09, 0.71)]), '#f2e8cc', bv=0.004, gl=0.2, sh=0.3, ol=0.4)
    cv.over('#5a4a3a', lines([((1.09 + k * 0.015, 0.685 + 0.006 * i), (1.09 + k * 0.08, 0.68 + 0.006 * i)) for k in (-1, 1) for i in range(3)], 0.002) * 0.6)
    S(cv, union(rect(1.165, 0.58, 1.18, 0.70), ell(1.17, 0.70, 0.03, 0.008)), BRASS, bv=0.004, gl=0.6, sh=0.3)
    cv.glow(ell(1.17, 0.57, 0.02, 0.03), '#ffc860', 0.06, 0.9)
    glowdot(cv, 1.17, 0.57, 0.012, '#fff0b0')


@wonder('industrial', 'interior', people='none', splash=_kelvin_splash)
def hz_kelvin_tide_predicting_machine(cv):
    wide = not ICON
    x0, x1 = (0.04, 0.96) if ICON else (0.10, 0.92)
    # the mahogany table frame
    S(cv, rect(x0, 0.66, x1, 0.74), vgrad('#8a3a22', '#4a1a10', 0.66, 0.74), bv=0.012, gl=0.4, sh=0.45)
    for x in (x0 + 0.04, x1 - 0.04):
        S(cv, rect(x - 0.025, 0.74, x + 0.025, 0.98), '#5a2414', bv=0.008, sh=0.35)
    S(cv, rect(x0 + 0.02, 0.86, x1 - 0.02, 0.89), '#5a2414', bv=0.006, sh=0.3)
    # gear trains under the pulleys
    for i, x in enumerate(np.linspace(x0 + 0.10, x1 - 0.26, 5)):
        gear(cv, x, 0.58, 0.10 if i % 2 else 0.08, col='#c89a3a', teeth=10)
    S(cv, rect(x0 + 0.04, 0.575, x1 - 0.20, 0.59), '#6a6a70', bv=0.004, gl=0.6, sh=0.2)                     # drive shaft
    # the row of pulleys with the one cord
    pts = pulley_row(cv, x0 + (0.20 if ICON else 0.08), x1 - 0.26, 0.28, 0.055 if ICON else 0.035, 5 if ICON else 10)
    # the paper drum and the pen at the right
    drum(cv, x1 - 0.11, 0.40, 0.08, 0.40)
    cv.over('#f4ecd8', line([pts[-1], (x1 - 0.20, 0.36), (x1 - 0.13, 0.38)], mw(0.008, 0.003)))
    S(cv, line([(x1 - 0.19, 0.36), (x1 - 0.12, 0.40)], mw(0.014, 0.006)), '#3a3a40', bv=0.003, gl=0.5, sh=0.2)
    # the crank handle at the left with its flywheel
    wheel(cv, x0 + 0.03, 0.50, 0.10, col='#2a2a30', spokes=6)
    S(cv, line([(x0 + 0.03, 0.50), (x0 + 0.03 - 0.07, 0.44)], mw(0.016, 0.006)), '#c8ccd4', bv=0.004, gl=0.7, sh=0.3)
    S(cv, ell(x0 - 0.04, 0.44, 0.02), '#5a3a22', bv=0.006, sh=0.2)


def _topex_splash(cv):
    # the ocean coloured by sea-surface height, the El Nino bulge along the equator, a faint radar beam
    ey, r = 0.62 + 0.9, 0.9
    E = ell(0.5, ey, r)
    for k, (rr, c, a) in enumerate(((0.885, '#2a4aa8', 0.4), (0.86, '#3a8ad8', 0.35), (0.83, '#f0d040', 0.3), (0.80, '#e8602a', 0.3), (0.77, '#3a8ad8', 0.3), (0.74, '#2a4aa8', 0.35))):
        cv.over(c, E * ring(0.5, ey, rr, rr, 0.03) * a)
    cv.over('#e83a2a', E * ell(0.62, 0.72, 0.30, 0.025) * 0.5)
    cv.add('#a0f0ff', poly([(0.495, 0.44), (0.505, 0.44), (0.53, 0.66), (0.47, 0.66)]) * 0.25)


@wonder('atomic', 'orbit', limb_y=0.62, people='none', splash=_topex_splash)
def hz_topex_poseidon(cv):
    cx, cy = (0.38, 0.36) if ICON else (0.50, 0.30)
    # the long solar array on its boom
    S(cv, rect(cx + 0.10, cy - 0.012, cx + 0.22, cy + 0.012), '#c8ccd2', bv=0.004, gl=0.6, sh=0.3)
    arr = rot(rect(cx + 0.22, cy - 0.10, cx + 0.62, cy + 0.10), 8, cx + 0.22, cy)
    S(cv, arr, vgrad('#3a5ac8', '#122a6a', cy - 0.1, cy + 0.1), bv=0.008, gl=0.6, sh=0.4)
    cv.over('#8aa0e0', rot(lines([((cx + 0.22 + i * 0.05, cy - 0.10), (cx + 0.22 + i * 0.05, cy + 0.10)) for i in range(1, 8)] +
                                 [((cx + 0.22, cy), (cx + 0.62, cy))], mw(0.006, 0.0025)), 8, cx + 0.22, cy) * 0.5)
    # the gold-foil box bus with the altimeter dish pointing straight down and the high-gain antenna mast
    S(cv, rect(cx - 0.11, cy - 0.16, cx + 0.11, cy + 0.10), hgrad('#f4d070', '#a8781e', cx - 0.11, cx + 0.11), bv=0.02, gl=0.8, sh=0.45)
    cv.over('#ffffff', noise(cv.rng, 18, 2) * rect(cx - 0.11, cy - 0.16, cx + 0.11, cy + 0.10) * 0.18)
    D(cv, rect(cx - 0.11, cy - 0.04, cx + 0.11, cy - 0.02), '#e8e8e4', ol=0.2)
    S(cv, rect(cx - 0.012, cy + 0.10, cx + 0.012, cy + 0.14), '#c8ccd2', bv=0.004, sh=0.2)
    S(cv, ell(cx, cy + 0.17, 0.12, 0.045), rgrad(cx - 0.03, cy + 0.15, 0.14, '#ffffff', '#9aa0a8'), bv=0.012, gl=0.7, sh=0.4)
    D(cv, ell(cx, cy + 0.18, 0.09, 0.028), '#d8dce2', depth=-1)
    S(cv, rect(cx - 0.07, cy - 0.30, cx - 0.06, cy - 0.16), '#c8ccd2', bv=0.002, sh=0.2)
    S(cv, ell(cx - 0.065, cy - 0.31, 0.04, 0.015), '#e8e8e4', bv=0.004, gl=0.6, sh=0.2)


def _hydro_room(cv):
    """Splash: the chart room inside - tall windows on the harbour, engravers, pigeonholes, the hydrographer."""
    cv.fill(vgrad('#d8c8a8', '#a08a68', 0.0, 0.76))
    cv.over(vgrad('#8a6a4a', '#4a3424', 0.76, 1.0), band(0.76, 1.02))
    for x in (-0.12, 0.20, 0.80):                                                                    # tall windows on the harbour
        S(cv, rect(x - 0.08, 0.08, x + 0.08, 0.62), '#f0e8d8', bv=0.008, sh=0.3)
        cv.over(vgrad('#8ab8e0', '#d8ecf4', 0.1, 0.6), rect(x - 0.065, 0.10, x + 0.065, 0.60))
        cv.over('#3a6a9a', rect(x - 0.065, 0.46, x + 0.065, 0.60) * 0.8)
        S(cv, rect(x - 0.002, 0.30, x + 0.002, 0.46), '#4a3020', bv=0.001, sh=0, ol=0.2)
        cv.over('#f0e8d8', lines([((x, 0.10), (x, 0.60)), ((x - 0.065, 0.28), (x + 0.065, 0.28)), ((x - 0.065, 0.44), (x + 0.065, 0.44))], 0.006))
    S(cv, rect(0.95, 0.10, 1.25, 0.72), '#6a4424', bv=0.01, sh=0.35)                               # pigeonholes of charts
    for r in range(5):
        for c in range(3):
            x, y = 0.97 + c * 0.095, 0.12 + r * 0.12
            D(cv, rect(x, y, x + 0.085, y + 0.105), '#2a1a0e', depth=-1)
            for k in range(2):
                S(cv, ell(x + 0.025 + k * 0.035, y + 0.07, 0.016), '#f4ead0', bv=0.004, sh=0.1, ol=0.4)
    for x in (0.38, 0.58):                                                                           # engravers at a long table
        figure(cv, x, 0.86, 0.30, d=1 if x < 0.5 else -1, pose='work', coat=('#3a3a4a', '#5a3a2a')[x > 0.5], legs='#2a2a30', hat='wig')
    S(cv, rect(0.26, 0.70, 0.70, 0.74), '#6a4424', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.42, 0.67, 0.54, 0.70), '#c87a48', bv=0.006, gl=0.8, sh=0.3)
    figure(cv, 0.84, 0.98, 0.36, d=-1, pose='hold', coat='#1e2a4a', legs='#2a2a30', hat='wig', hatc='#d8d8d4')   # the hydrographer
    S(cv, rect(0.68, 0.70, 0.78, 0.78), '#f4ead0', bv=0.004, sh=0.2)
    S(cv, union(ell(-0.12, 0.70, 0.07), rect(-0.13, 0.77, -0.11, 0.86)), '#3a7ab8', bv=0.02, gl=0.6, sh=0.3)   # globe
    ship(cv, 0.10, 0.84, 0.18, kind='sail', d=1)


@wonder('renaissance', 'harbour', tod='day', people='none', national=True, splash=_hydro_room)
def hz_capstone_tide(cv):
    if not ICON:
        return
    x0, x1, top, base = 0.10, 0.90, 0.30, 0.86
    S(cv, rect(x0, top, x1, base), vgrad('#c8c4b8', '#8a867c', top, base), bv=0.012, gl=0.2, sh=0.4)       # the stone front
    S(cv, poly([(x0 - 0.03, top + 0.005), (0.5, 0.12), (x1 + 0.03, top + 0.005)]), vgrad('#d8d4c8', '#9a968c', 0.12, top), bv=0.012, gl=0.3, sh=0.4)
    D(cv, poly([(x0 + 0.06, top - 0.012), (0.5, 0.15), (x1 - 0.06, top - 0.012)]), '#b8b4a8', depth=-1)
    S(cv, rect(x0 - 0.02, top, x1 + 0.02, top + 0.04), '#d8d4c8', bv=0.006, sh=0.3)
    columns(cv, x0 + 0.06, x1 - 0.06, top + 0.06, base - 0.02, 4)
    D(cv, rect(0.42, 0.56, 0.58, base), '#2a2a34', depth=-1)
    # anchor with a rolled chart over the door, gilded
    S(cv, rot(rect(0.34, 0.45, 0.66, 0.50), 0, 0.5, 0.47), '#f4ead0', bv=0.008, gl=0.4, sh=0.3)
    for x in (0.34, 0.66):
        S(cv, ell(x, 0.475, 0.02, 0.03), '#e8dcc0', bv=0.004, sh=0.2)
    S(cv, union(rect(0.492, 0.36, 0.508, 0.53), arc(0.5, 0.48, 0.07, 0.06, 20, 160, 0.016), rect(0.46, 0.38, 0.54, 0.395), ring(0.5, 0.345, 0.016, 0.016, 0.008)),
      GOLD, bv=0.005, gl=0.8, sh=0.35)
    S(cv, rect(-0.05, base, 1.05, 0.90), '#d0c8b8', bv=0.006, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jh', procs=4)
