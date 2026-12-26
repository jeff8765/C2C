"""Round 14 "Cavalcade" - thread JS "The Signal Box" (railway signalling): 3 technology icons (no thread seal, decision
33), 10 ordinary buildings, 2 World Wonders (Severn Bridge Junction, VAL of Lille) and the capstone National Wonder
(icon + splash from ONE scene each) of content/r14/staging/JS/_work/art_JS.tsv. Painter r14-art-f2, 2026-12-06.

    python icons_r14_js.py [ids] --procs 4                                                         -> out/r14_js/icon
    $env:PAINT_MODE='splash'; python icons_r14_js.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_js/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_pc import locomotive, carriage                     # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
SIGRED, IRONC = '#c8221a', '#2a2c30'


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def rails(cv, y, x0=None, x1=None, w=0.03, ballast='#8a8278', sleeper='#5a4030', steel='#3a3a40'):
    """A straight track seen from the side, full width at rail height y."""
    x0 = XL if x0 is None else x0
    x1 = XR if x1 is None else x1
    S(cv, rect(x0, y - w * 0.2, x1, y + w * 0.9), ballast, bv=0.004, gl=0.1, sh=0.2)
    D(cv, union(*[rect(x, y, x + w * 0.9, y + w * 0.55) for x in np.arange(x0, x1, w * 1.8)]), sleeper)
    S(cv, rect(x0, y - w * 0.25, x1, y + w * 0.05), steel, bv=0.003, gl=0.8, sh=0.2)


def track_persp(cv, x_far, y_far, x_near, y_near, g_far=0.01, g_near=0.16, steel='#2e2e34', sleeper='#5a4030', n=10):
    """A track running from the far point to the near point: two rails converging, sleepers getting closer."""
    segs = []
    for t in np.linspace(0, 1, n) ** 1.7:
        x = x_far + (x_near - x_far) * t
        y = y_far + (y_near - y_far) * t
        g = g_far + (g_near - g_far) * t
        segs.append(((x - g * 0.75, y), (x + g * 0.75, y)))
    cv.over(sleeper, lines(segs, mw(0.012, 0.005)) * 0.9)
    for k in (-0.5, 0.5):
        thin(cv, line([(x_far + k * g_far, y_far), (x_near + k * g_near, y_near)], mw(0.010, 0.004)), steel, sh=0.15, ol=0.3)


def semaphore(cv, x, base, h, up=True, arm=SIGRED, post='#f2f0ea', w=0.022, L=None, d=1):
    """A lower-quadrant semaphore signal: tall post with finial, a red arm with a white band (up = 'off')."""
    L = L or h * 0.42
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(post, darken(post, 0.3), x - w / 2, x + w / 2), bv=0.004, gl=0.5, sh=0.35)
    S(cv, poly([(x - w * 0.7, base - h), (x, base - h - w * 1.6), (x + w * 0.7, base - h)]), IRONC, bv=0.003, gl=0.5, sh=0.2)
    ay = base - h + h * 0.10
    ang = 40 if up else 0
    a = math.radians(ang)
    tip = (x + d * L * math.cos(a), ay - L * math.sin(a))
    nx, ny = math.sin(a) * w * 0.7, math.cos(a) * w * 0.7
    m = poly([(x - nx * 0 - d * 0.0, ay - ny), (tip[0], tip[1] - ny), (tip[0], tip[1] + ny), (x, ay + ny)])
    S(cv, m, arm, bv=0.004, gl=0.5, sh=0.3)
    bx = x + d * L * 0.78 * math.cos(a)
    by = ay - L * 0.78 * math.sin(a)
    D(cv, rot(rect(bx - w * 0.35, by - ny * 1.05, bx + w * 0.35, by + ny * 1.05), ang * d, bx, by), '#f8f6f0', ol=0.2)
    S(cv, ell(x - d * w * 0.6, ay + w * 0.4, w * 0.75), '#2a2a2e', bv=0.004, gl=0.4, sh=0.1)   # spectacle
    D(cv, ell(x - d * w * 0.6, ay + w * 0.4, w * 0.4), '#3aa84a' if up else '#c83a2a', gl=0.8)
    for k in range(int(h / 0.08)):                                                         # ladder rungs
        y = base - k * 0.08 - 0.04
        cv.over(IRONC, line([(x + w * 0.6, y), (x + w * 1.3, y)], mw(0.006, 0.002)) * 0.7)


def lever(cv, x, base, h, col=SIGRED, lean=0.0, grip='#d8dce2'):
    S(cv, line([(x, base), (x + lean, base - h)], mw(0.016, 0.006)), col, bv=0.004, gl=0.6, sh=0.3)
    S(cv, line([(x + lean * 1.05, base - h * 1.02), (x + lean * 1.12, base - h * 1.12)], mw(0.016, 0.006)), grip, bv=0.003, gl=0.9, sh=0.2)


def wagon(cv, x0, x1, rail, h, col='#8a4a2a', kind='box'):
    S(cv, rect(x0, rail - h, x1, rail - h * 0.18), vgrad(lighten(col, 0.1), darken(col, 0.25), rail - h, rail), bv=0.006, gl=0.3, sh=0.35)
    if kind == 'box':
        cv.over(darken(col, 0.35), lines([((x, rail - h), (x, rail - h * 0.2)) for x in np.linspace(x0 + 0.01, x1 - 0.01, 5)], mw(0.006, 0.002)) * 0.6)
    else:
        S(cv, ell((x0 + x1) / 2, rail - h, (x1 - x0) * 0.42, h * 0.28) * band(-9, rail - h + 0.004), '#3a3028', bv=0.004, sh=0.1)
    for x in (x0 + (x1 - x0) * 0.2, x1 - (x1 - x0) * 0.2):
        S(cv, ell(x, rail - h * 0.12, h * 0.16), '#1e1e22', bv=0.003, gl=0.4, sh=0.2)


def screen_map(cv, x0, y0, x1, y1, cols=('#5af0ff', '#ff9a3a', '#f2e85a', '#ff5a8a'), bg='#081428', seed=3):
    """A screen with a coloured line map (metro-diagram style: straight runs with 45-degree bends and station dots)."""
    m = rect(x0, y0, x1, y1)
    cv.over(bg, m)
    rng = np.random.default_rng(seed)
    W, H = x1 - x0, y1 - y0
    for i, c in enumerate(cols):
        y = y0 + H * (0.25 + 0.17 * i)
        pts = [(x0 + W * 0.05, y)]
        x = x0 + W * 0.05
        while x < x1 - W * 0.12:
            x += W * (0.12 + 0.15 * rng.random())
            y = min(y1 - H * 0.12, max(y0 + H * 0.12, y + (rng.random() - 0.5) * H * 0.4))
            pts.append((x, pts[-1][1]))
            pts.append((x + abs(y - pts[-1][1]), y))
            x += abs(y - pts[-2][1])
        lm = line(pts, mw(0.010, 0.004)) * m
        cv.add(c, lm * 0.95)
        cv.glow(lm, c, 0.015, 0.3)
        for p in pts[::2]:
            cv.over('#ffffff', ell(p[0], p[1], mw(0.008, 0.003)) * m)


# ===================================================================================== technologies (3)
@tech('industrial', field='parchment', mark=False)
def hz_tech_block_signalling(cv):
    rails(cv, 0.86, 0.06, 0.94, w=0.035, ballast='#a8987a')
    semaphore(cv, 0.34, 0.86, 0.60, up=True, w=0.045, L=0.42)


@tech('atomic', mark=False)
def hz_tech_automatic_train_control(cv):
    cx, cy, r = 0.50, 0.48, 0.36
    S(cv, ell(cx, cy, r + 0.04), '#9aa2ac', bv=0.02, gl=0.8, sh=0.5)                       # the cab dial
    S(cv, ell(cx, cy, r), '#0e1012', bv=0.01, gl=0.3, sh=0, ol=0.5)
    for k in range(11):
        a = math.radians(225 - k * 27)
        L0 = r * (0.80 if k % 2 else 0.72)
        cv.over('#e8ecef', line([(cx + L0 * math.cos(a), cy - L0 * math.sin(a)), (cx + r * 0.90 * math.cos(a), cy - r * 0.90 * math.sin(a))], mw(0.012, 0.005)))
    cv.add('#3aff6a', arc(cx, cy, r * 0.62, r * 0.62, 135, 250, mw(0.02, 0.008)) * 0.5)      # the permitted-speed band
    a = math.radians(150)
    nm = line([(cx, cy), (cx + r * 0.78 * math.cos(a), cy - r * 0.78 * math.sin(a))], mw(0.022, 0.009))
    cv.glow(nm, '#6aff8a', 0.03, 0.8)
    S(cv, nm, '#b8ffc8', bv=0.003, gl=0.9, sh=0, ol=0.3)
    S(cv, ell(cx, cy, 0.04), '#5a626c', bv=0.006, gl=0.8, sh=0.2)
    glowdot(cv, cx + 0.16, cy + 0.17, 0.035, '#3aff5a', 1.0)                               # green lamp
    gl_ = ell(cx, cy, r)                                                                   # the track reflected in the glass
    cv.add('#a8c8d8', lines([((cx - 0.02, cy - 0.30), (cx - 0.26, cy + 0.30)), ((cx + 0.02, cy - 0.30), (cx + 0.10, cy + 0.30))], mw(0.008, 0.003)) * gl_ * 0.25)
    cv.add('#ffffff', arc(cx - 0.04, cy - 0.04, r * 0.86, r * 0.86, 200, 250, mw(0.02, 0.008)) * 0.5)


@tech('nanotech', mark=False)
def hz_tech_virtual_coupling(cv):
    y = 0.62
    S(cv, rect(0.02, y + 0.07, 0.98, y + 0.09), '#5a626e', bv=0.004, gl=0.7, sh=0.3)       # one track
    L, h, gap = 0.27, 0.14, 0.035
    for i in range(3):                                                                     # three trains nose to tail
        x0 = 0.05 + i * (L + gap)
        body = union(rrect(x0, y - h / 2, x0 + L * 0.70, y + h / 2, 0.02),
                     poly([(x0 + L * 0.68, y - h / 2), (x0 + L * 0.84, y - h * 0.32), (x0 + L, y + h * 0.18), (x0 + L, y + h / 2), (x0 + L * 0.68, y + h / 2)]))
        S(cv, body, vgrad('#f8fafc', '#8a929e', y - h / 2, y + h / 2), bv=0.014, gl=0.9, sh=0.45)
        D(cv, union(rect(x0 + 0.02, y - h * 0.22, x0 + L * 0.68, y - h * 0.02), poly([(x0 + L * 0.70, y - h * 0.22), (x0 + L * 0.84, y - h * 0.22), (x0 + L * 0.93, y - h * 0.02), (x0 + L * 0.70, y - h * 0.02)])), '#1e3a6a', gl=0.9)
        D(cv, rect(x0 + 0.01, y + h * 0.22, x0 + L * 0.96, y + h * 0.30), '#2a6ae8')
        if i < 2:                                                                          # radio arcs linking them
            gx = x0 + L + gap / 2
            for k in range(3):
                r = 0.035 + 0.035 * k
                cv.add('#9ae4ff', arc(gx, y - h / 2 - 0.02, r, r, 205, 335, mw(0.012, 0.005)) * (1.0 - 0.25 * k))
            cv.glow(ell(gx, y - h / 2 - 0.02, 0.012), '#9ae4ff', 0.02, 0.9)


# ===================================================================================== ordinary buildings (10)
@building('industrial', 'country', tod='day', ground='#6a9a4a')
def hz_signal_box(cv):
    rails(cv, 0.90)
    x0, x1 = 0.18, 0.76
    S(cv, rect(x0, 0.56, x1, 0.86), BRICK, bv=0.008, gl=0.15, sh=0.4)                       # brick base
    cv.over(darken(BRICK, 0.35), lines([((x0, y), (x1, y)) for y in np.arange(0.58, 0.86, 0.022)], mw(0.005, 0.002)) * rect(x0, 0.56, x1, 0.86) * 0.4)
    for x in (0.30, 0.47, 0.64):
        D(cv, union(rect(x - 0.035, 0.66, x + 0.035, 0.78), ell(x, 0.66, 0.035, 0.02)), '#2a2a30', depth=-1)
    S(cv, rect(x0 - 0.01, 0.30, x1 + 0.01, 0.56), '#efe4c8', bv=0.008, gl=0.3, sh=0.35)     # cream timber upper storey
    for i in range(5):                                                                     # big windows, green frames
        x = x0 + 0.02 + i * 0.112
        S(cv, rect(x, 0.34, x + 0.10, 0.52), '#2a6a3a', bv=0.003, gl=0.4, sh=0.1, ol=0.4)
        D(cv, rect(x + 0.01, 0.35, x + 0.09, 0.51), vgrad('#bfe0f0', '#5a8aa8', 0.35, 0.51), gl=0.8)
        cv.over('#2a6a3a', line([(x + 0.05, 0.35), (x + 0.05, 0.51)], mw(0.006, 0.002)))
    S(cv, poly([(x0 - 0.05, 0.31), (x0 + 0.08, 0.18), (x1 - 0.08, 0.18), (x1 + 0.05, 0.31)]), vgrad('#6a6e78', '#3a3e46', 0.18, 0.31), bv=0.01, gl=0.3, sh=0.4)   # slate hip roof
    S(cv, rect(x1 + 0.0, 0.52, x1 + 0.12, 0.56), '#2a6a3a', bv=0.003, sh=0.2)              # landing + stair
    thin(cv, line([(x1 + 0.12, 0.56), (x1 + 0.20, 0.86)], mw(0.02, 0.008)), '#2a6a3a', sh=0.3)
    semaphore(cv, 0.92, 0.88, 0.50, up=False, w=0.02, L=0.10, d=-1)


@building('industrial', 'country', tod='day', ground='#8a9a6a')
def hz_interlocking_tower(cv):
    track_persp(cv, 0.50, 0.70, 0.12, 1.0, g_near=0.18)                                    # diverging tracks
    track_persp(cv, 0.50, 0.70, 0.88, 1.0, g_near=0.18)
    x0, x1 = 0.40, 0.60
    S(cv, poly([(x0 - 0.03, 0.82), (x0, 0.30), (x1, 0.30), (x1 + 0.03, 0.82)]), vgrad('#8a5a34', '#5a3a20', 0.3, 0.82), bv=0.01, gl=0.2, sh=0.45)   # tall narrow timber tower
    cv.over('#4a2e18', lines([((x0 - 0.02, y), (x1 + 0.02, y)) for y in np.arange(0.34, 0.82, 0.03)], mw(0.005, 0.002)) * poly([(x0 - 0.03, 0.82), (x0, 0.30), (x1, 0.30), (x1 + 0.03, 0.82)]) * 0.5)
    D(cv, rect(0.47, 0.50, 0.53, 0.58), '#2a1a10', depth=-1)
    S(cv, rect(x0 - 0.06, 0.14, x1 + 0.06, 0.30), '#f2f0ea', bv=0.008, gl=0.4, sh=0.4)      # glazed top storey
    for i in range(4):
        x = x0 - 0.05 + i * 0.075
        D(cv, rect(x + 0.006, 0.16, x + 0.066, 0.28), vgrad('#cfe8f8', '#6a9ab8', 0.16, 0.28), gl=0.8)
    S(cv, poly([(x0 - 0.10, 0.15), (0.50, 0.06), (x1 + 0.10, 0.15)]), '#3a3e46', bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(x0 - 0.08, 0.30, x1 + 0.08, 0.32), '#f2f0ea', bv=0.003, sh=0.3)


@building('industrial', 'country', tod='day', ground='#7a8a5a')
def hz_semaphore_gantry(cv):
    for y in (0.90, 0.80):
        rails(cv, y, w=0.024)
    for x in (0.10, 0.90):                                                                 # lattice legs
        thin(cv, union(line([(x - 0.03, 0.92), (x, 0.50)], mw(0.016, 0.006)), line([(x + 0.03, 0.92), (x, 0.50)], mw(0.016, 0.006))), IRONC, sh=0.3)
    S(cv, rect(0.04, 0.48, 0.96, 0.54), IRONC, bv=0.006, gl=0.4, sh=0.4)                    # the black iron bridge
    cv.over('#4a4e56', lines([((x, 0.48), (x + 0.04, 0.54)) for x in np.arange(0.06, 0.94, 0.04)], mw(0.005, 0.002)) * 0.8)
    for i, x in enumerate((0.24, 0.42, 0.60, 0.78)):                                       # a row of posts with red arms
        semaphore(cv, x, 0.48, 0.34, up=(i % 2 == 0), arm=SIGRED, post='#2a2c30', w=0.02, L=0.13)


@building('industrial', 'country', tod='day', ground='#6a9a48')
def hz_level_crossing_keepers_house(cv):
    cv.over('#9a9488', poly([(0.44, 0.66), (0.56, 0.66), (0.80, 1.02), (0.20, 1.02)]))      # the road coming toward us
    rails(cv, 0.76, w=0.028)
    house(cv, 0.20, 0.70, 0.30, 0.18, wall='#b0503a', roof='gable', roofc='#4a4a52', rh=0.10, windows='rows', courses='brick', storeys=1, door=True, doorc='#2a6a3a')
    chimney(cv, 0.28, 0.48, 0.08, col='#8a3a2a', smoke=True)
    for d, xh in ((-1, 0.30), (1, 0.70)):                                                  # white gates closed across the road
        S(cv, rect(xh - 0.015, 0.68, xh + 0.015, 0.90), '#f4f2ec', bv=0.004, gl=0.4, sh=0.35)
        gx1 = 0.50
        S(cv, union(rect(min(xh, gx1), 0.72, max(xh, gx1), 0.735), rect(min(xh, gx1), 0.80, max(xh, gx1), 0.815)), '#f4f2ec', bv=0.004, gl=0.4, sh=0.35)
        cv.over('#d8d4cc', lines([((xh + d * -0.0 + (gx1 - xh) * t, 0.72), (xh + (gx1 - xh) * (t + 0.1), 0.815)) for t in np.arange(0.0, 0.9, 0.2)], mw(0.008, 0.003)))
        glowdot(cv, (xh + gx1) / 2, 0.72, 0.01, '#ff3a2a', 0.8)
    S(cv, rect(0.495, 0.70, 0.505, 0.83), '#f4f2ec', bv=0.002, sh=0.2)


@building('industrial', 'workshop')
def hz_signal_works(cv):
    room(cv, '#5a5048', '#3a3028', fy=0.60, light=0.25)
    for x in (0.12, 0.34, 0.56, 0.78):                                                     # windows of the shop
        D(cv, rect(x, 0.08, x + 0.14, 0.30), vgrad('#e8e4d0', '#a8a490', 0.08, 0.3), gl=0.4, depth=-1)
    S(cv, rect(0.02, 0.66, 0.98, 0.72), '#8a6038', bv=0.01, gl=0.4, sh=0.45)               # the bench
    S(cv, rect(0.06, 0.72, 0.94, 0.98), '#5a3e24', bv=0.006, sh=0.3)
    S(cv, rect(0.12, 0.58, 0.88, 0.66), '#3a3c42', bv=0.008, gl=0.5, sh=0.4)               # half-assembled lever frame
    D(cv, union(*[rect(0.14 + k * 0.06, 0.60, 0.17 + k * 0.06, 0.64) for k in range(12)]), '#1a1a1e', depth=-1)
    for k in range(7):                                                                     # a row of red levers
        lever(cv, 0.155 + k * 0.06, 0.61, 0.30 + 0.02 * (k % 2), col=SIGRED if k != 3 else '#e8c020', lean=-0.03 if k == 5 else 0.0)
    for k in range(7, 12):                                                                 # gaps: levers still to fit
        S(cv, ell(0.155 + k * 0.06, 0.61, 0.012), '#6a6e76', bv=0.003, gl=0.6, sh=0.1)
    lever(cv, 0.62, 0.69, 0.22, col=SIGRED, lean=0.22)                                    # a loose lever lying on the bench
    S(cv, rect(0.80, 0.62, 0.90, 0.68), '#5a5e66', bv=0.004, gl=0.6, sh=0.3)


@building('atomic', 'interior')
def hz_power_signal_box(cv):
    room(cv, '#1a2440', '#10162a', fy=0.82, light=0.1)
    S(cv, rect(0.04, 0.10, 0.96, 0.70), '#3a4258', bv=0.012, gl=0.3, sh=0.45)              # the illuminated track diagram
    pm = rect(0.07, 0.13, 0.93, 0.67)
    D(cv, pm, '#14204a', depth=-1)
    segs = [((0.08, 0.30), (0.92, 0.30)), ((0.08, 0.46), (0.92, 0.46)), ((0.28, 0.30), (0.40, 0.46)), ((0.62, 0.46), (0.74, 0.30)),
            ((0.50, 0.46), (0.62, 0.58)), ((0.62, 0.58), (0.92, 0.58))]
    cv.over('#f2f2f0', lines(segs, mw(0.016, 0.006)) * 0.95)
    for x in np.arange(0.12, 0.92, 0.06):                                                  # lines of tiny red and white lights
        for y in (0.30, 0.46):
            glowdot(cv, x, y, 0.007, '#ff3a2a' if (x * 100) % 3 < 1 and y > 0.4 else '#ffffff', 0.7)
    for x in np.arange(0.70, 0.92, 0.06):
        glowdot(cv, x, 0.58, 0.008, '#ff3a2a', 0.9)
    for r_ in range(2):                                                                    # rows of buttons
        for x in np.arange(0.10, 0.92, 0.05):
            S(cv, ell(x, 0.18 + r_ * 0.05 if r_ == 0 else 0.62, 0.012), ('#e8c040', '#f4f4f0', '#3a8ae8')[int(x * 20) % 3], bv=0.004, gl=0.7, sh=0.2)
    S(cv, poly([(0.02, 0.78), (0.98, 0.78), (1.02, 0.86), (-0.02, 0.86)]), '#5a6070', bv=0.008, gl=0.4, sh=0.4)   # desk
    S(cv, rect(0.20, 0.72, 0.30, 0.78), '#1e1e22', bv=0.004, gl=0.5, sh=0.3)


@building('atomic', 'interior')
def hz_relay_interlocking_room(cv):
    room(cv, '#8a9098', '#5a5e66', fy=0.80, light=0.15)
    vp = (0.50, 0.46)
    for d in (-1, 1):                                                                       # tall cabinets down both sides of an aisle
        for k in range(4):
            xa, xb = 0.5 + d * (0.08 + 0.42 * (1 - k / 4.0)), 0.5 + d * (0.08 + 0.42 * (1 - (k + 1) / 4.0))
            ya, yb = 0.04 + 0.30 * (k / 4.0), 0.04 + 0.30 * ((k + 1) / 4.0)
            m = poly([(xa, ya), (xb, yb), (xb, 0.90 - 0.30 * ((k + 1) / 4.0)), (xa, 0.90 - 0.30 * (k / 4.0))])
            S(cv, m, '#a8aeb6', bv=0.006, gl=0.3, sh=0.3, ol=0.45)
            for j in range(6):                                                             # small clear relays, amber cores
                y = ya + (0.90 - 0.30 * (k / 4.0) - ya) * (0.1 + 0.14 * j)
                xm = (xa + xb) / 2
                S(cv, rect(xm - abs(xa - xb) * 0.3, y, xm + abs(xa - xb) * 0.3, y + 0.04 * (1 - k * 0.18)), '#dff0f4', bv=0.003, gl=0.9, sh=0.1, ol=0.3)
                cv.over('#e8a030', rect(xm - abs(xa - xb) * 0.12, y + 0.01, xm + abs(xa - xb) * 0.12, y + 0.03 * (1 - k * 0.18)) * 0.9)
            cv.over('#c87a3a', line([(xa, ya + 0.02), (xb, yb + 0.02)], mw(0.008, 0.003)) * 0.8)    # copper and coloured wiring
            cv.over('#3a6ae8', line([(xa, ya + 0.035), (xb, yb + 0.035)], mw(0.006, 0.002)) * 0.7)
    cv.add('#fff4d0', blur(rect(0.42, 0.0, 0.58, 0.04), 0.01) * 0.6)


@building('atomic', 'interior')
def hz_train_control_centre(cv):
    room(cv, '#0e1630', '#0a0e1e', fy=0.78, light=0.05)
    for i in range(5):                                                                     # curved wall of screens
        a = math.radians(-50 + i * 25)
        x = 0.50 + 0.42 * math.sin(a)
        y = 0.16 + 0.10 * (1 - math.cos(a))
        w, h = 0.19 * math.cos(a) + 0.02, 0.26
        S(cv, rect(x - w / 2, y, x + w / 2, y + h), '#2a3040', bv=0.004, gl=0.3, sh=0.3)
        screen_map(cv, x - w / 2 + 0.01, y + 0.01, x + w / 2 - 0.01, y + h - 0.01, seed=i)
    cv.glow(rect(0.06, 0.16, 0.94, 0.46), '#3ac8e8', 0.05, 0.18)
    S(cv, poly([(0.18, 0.74), (0.82, 0.74), (0.88, 0.82), (0.12, 0.82)]), '#3a4050', bv=0.008, gl=0.4, sh=0.4)   # the desk
    S(cv, rect(0.20, 0.82, 0.80, 0.98), '#262a34', bv=0.006, sh=0.3)
    for x in (0.34, 0.66):
        S(cv, rect(x - 0.06, 0.66, x + 0.06, 0.74), '#1a1c22', bv=0.004, gl=0.4, sh=0.3)
        D(cv, rect(x - 0.05, 0.67, x + 0.05, 0.73), '#ff8a2a')
        cv.glow(rect(x - 0.05, 0.67, x + 0.05, 0.73), '#ff8a2a', 0.03, 0.4)
    figure(cv, 0.50, 0.98, 0.40, d=1, pose='sit', coat='#4a5a7a', legs='#2a2e3a', hat='hair', hatc='#2a1e14')


@building('atomic', 'country', tod='day', ground='#8a7a64')
def hz_marshalling_yard_tower(cv):
    for i in range(7):                                                                     # a wide fan of tracks
        a = -0.75 + i * 0.25
        track_persp(cv, 0.22, 0.66, 0.22 + 1.1 * math.sin(a) + 0.5, 1.04, g_far=0.006, g_near=0.07, n=8)
    rng = cv.rng
    for i, (x, y, w) in enumerate(((0.40, 0.74, 0.12), (0.56, 0.78, 0.15), (0.74, 0.84, 0.18), (0.60, 0.92, 0.22), (0.90, 0.94, 0.20))):
        wagon(cv, x - w / 2, x + w / 2, y, w * 0.45, col=('#8a4a2a', '#6a3a24', '#9a5a30')[i % 3], kind='box' if i % 2 == 0 else 'hopper')
    for x in (0.10, 0.20, 0.30):                                                           # stilts
        thin(cv, line([(x, 0.76), (x + (0.20 - x) * 0.2, 0.36)], mw(0.016, 0.006)), '#5a626c', sh=0.3)
    S(cv, poly([(0.04, 0.36), (0.36, 0.36), (0.40, 0.14), (0.00, 0.14)]), vgrad('#a8d0ea', '#3a6a90', 0.14, 0.36), bv=0.01, gl=0.9, sh=0.45)   # glass-walled cab
    cv.over('#2a3a4a', lines([((x, 0.15), (x + 0.0, 0.35)) for x in (0.10, 0.20, 0.30)], mw(0.008, 0.003)) * 0.8)
    S(cv, rect(-0.02, 0.10, 0.42, 0.14), '#4a525c', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.02, 0.36, 0.38, 0.39), '#4a525c', bv=0.004, sh=0.3)


@building('nanotech', 'interior')
def hz_convoy_control_centre(cv):
    room(cv, '#0a1230', '#060a1c', fy=0.70, light=0.05)
    S(cv, ell(0.50, 0.72, 0.42, 0.13), '#2a3448', bv=0.012, gl=0.5, sh=0.4)                # the map table
    top = ell(0.50, 0.70, 0.38, 0.10)
    cv.over('#0a2a48', top)
    cv.add('#3ac8ff', blur(top, 0.01) * 0.25)
    cv.add('#7ae8ff', lines([((0.18, 0.72), (0.40, 0.66)), ((0.40, 0.66), (0.62, 0.70)), ((0.62, 0.70), (0.82, 0.68))], mw(0.006, 0.002)) * top * 0.6)
    cv.add('#3ac8ff', blur(poly([(0.20, 0.68), (0.80, 0.68), (0.72, 0.30), (0.28, 0.30)]), 0.04) * 0.15)   # hologram light
    for i, (x, y) in enumerate(((0.30, 0.46), (0.50, 0.42), (0.70, 0.46))):               # three trains, linked
        S(cv, rrect(x - 0.08, y - 0.025, x + 0.08, y + 0.025, 0.02), '#cff4ff', bv=0.006, gl=0.9, sh=0, ol=0.3)
        cv.glow(rect(x - 0.08, y - 0.025, x + 0.08, y + 0.025), '#5ad8ff', 0.03, 0.7)
    lk = lines([((0.38, 0.46), (0.42, 0.42)), ((0.58, 0.42), (0.62, 0.46))], mw(0.010, 0.004))
    cv.glow(lk, '#ffffff', 0.02, 0.9)
    cv.add('#ffffff', lk)
    for x, d, c in ((0.08, 1, '#4a5a7a'), (0.92, -1, '#5a4a6a')):                        # controllers standing around it
        figure(cv, x, 0.96, 0.52, d=d, pose='hold', coat=c, legs='#22263a', hat='hair', hatc='#2a1e14')
    busts(cv, [0.38, 0.62], 0.98, 0.22, ('#3a4a6a', '#6a5a4a'), hats=('hair', 'bun'), dim=0.3)


# ===================================================================================== World Wonders (2) + capstone
def _severn_interior(cv):
    """Splash: inside the box - the 180-lever frame running the whole length, block instruments on the shelf above,
    the track diagram hanging from the ceiling, the junction's tracks and a train through the band of windows."""
    cv.fill(vgrad('#efe6d0', '#c8b896', 0.0, 0.80))                                     # cream-painted timber
    wm = rect(XL, 0.08, XR, 0.40)
    cv.over(vgrad('#f8d8a8', '#b8c8d0', 0.08, 0.30), wm)                                # morning sky through the glass
    cv.over(vgrad('#7a9a5a', '#5a7a40', 0.29, 0.40), band(0.29, 0.40) * wm)             # the ground outside
    for k, y in enumerate((0.305, 0.325, 0.35, 0.375)):                                 # the junction's tracks outside
        pts = [(XL, y + 0.012 * (k - 1.5)), (0.2, y), (0.7, y + 0.004 * k), (XR, y - 0.01 * (k - 1.5))]
        cv.over('#3a3a40', line(pts, mw(0.006, 0.003)) * wm)
    locomotive(cv, 0.90, 0.305, 0.11, d=-1, col='#1e2a22', smoke=False)
    carriage(cv, 1.02, 0.305, 0.11, col='#6a2a22')
    S(cv, rect(XL, 0.0, XR, 0.08), '#e8dcc0', bv=0.004, gl=0.3, sh=0.4)                # ceiling beam
    for x in np.arange(XL, XR, 0.09):                                                     # white window frames
        S(cv, rect(x, 0.08, x + 0.012, 0.40), '#f4f2ec', bv=0.003, gl=0.4, sh=0.25)
    S(cv, rect(XL, 0.225, XR, 0.235), '#f4f2ec', bv=0.002, gl=0.3, sh=0.2)
    S(cv, rect(XL, 0.40, XR, 0.42), '#d8ccb0', bv=0.003, sh=0.3)
    for x in (0.32, 0.68):                                                                # the track diagram, hung from the beam
        thin(cv, line([(x, 0.06), (x, 0.11)], mw(0.006, 0.003)), '#3a3a40', sh=0)
    S(cv, rect(0.28, 0.10, 0.72, 0.21), '#f8f6ee', bv=0.006, gl=0.3, sh=0.5)
    cv.over('#1e1e22', lines([((0.30, 0.135), (0.70, 0.135)), ((0.30, 0.175), (0.70, 0.175)), ((0.38, 0.135), (0.44, 0.175)),
                              ((0.56, 0.175), (0.62, 0.135)), ((0.46, 0.175), (0.52, 0.195)), ((0.52, 0.195), (0.70, 0.195))], mw(0.006, 0.003)))
    for x, y in ((0.35, 0.135), (0.50, 0.175), (0.66, 0.135), (0.60, 0.195)):
        glowdot(cv, x, y, 0.006, '#ff3a2a', 0.9)
    S(cv, rect(XL, 0.44, XR, 0.47), '#6a4426', bv=0.004, gl=0.5, sh=0.45)               # shelf of block instruments
    for x in np.arange(XL + 0.03, XR - 0.06, 0.10):
        S(cv, rrect(x, 0.32, x + 0.065, 0.44, 0.014), vgrad('#8a5430', '#5a3418', 0.32, 0.44), bv=0.006, gl=0.6, sh=0.4)
        S(cv, ell(x + 0.0325, 0.36, 0.019), '#f8f4e8', bv=0.003, gl=0.6, sh=0.1)
        cv.over('#1e1e22', line([(x + 0.0325, 0.36), (x + 0.0325 + 0.012 * (1 if int(x * 50) % 2 else -1), 0.346)], mw(0.004, 0.002)))
        S(cv, ell(x + 0.0325, 0.415, 0.012, 0.008), '#d8b040', bv=0.003, gl=0.9, sh=0.1)   # the bell plunger
    cv.over(vgrad('#a86a3a', '#6a3a1e', 0.80, 1.0), band(0.80, 1.02))                   # polished linoleum
    cv.add('#fff0d0', blur(band(0.84, 0.88), 0.02) * 0.08)
    S(cv, rect(XL, 0.74, XR, 0.80), '#3a3c42', bv=0.006, gl=0.4, sh=0.45)               # the frame, the whole length
    D(cv, union(*[rect(x - 0.004, 0.745, x + 0.004, 0.77) for x in np.arange(XL + 0.02, XR - 0.01, 0.024)]), '#141416', depth=-1)
    cols = (SIGRED, SIGRED, '#1e1e22', '#2a5ae0', SIGRED, '#e8c020', '#1e1e22', '#8a5a2a', SIGRED, '#1e1e22', '#e8c020')
    rng = cv.rng
    for i, x in enumerate(np.arange(XL + 0.02, XR - 0.01, 0.024)):
        lever(cv, x, 0.755, 0.24, col=cols[i % len(cols)], lean=-0.07 if rng.random() < 0.18 else 0.0)
    S(cv, rect(XMIN + 0.02, 0.84, XMIN + 0.22, 0.88), '#6a4426', bv=0.006, gl=0.5, sh=0.4)   # the train register desk
    S(cv, poly([(XMIN + 0.05, 0.84), (XMIN + 0.19, 0.84), (XMIN + 0.18, 0.82), (XMIN + 0.06, 0.82)]), '#f8f4e8', bv=0.003, sh=0.2)
    P = figure(cv, 0.60, 0.98, 0.46, d=-1, pose='work', coat='#2a2a34', legs='#22222a', hat='hair', hatc='#4a3a2a')
    hx, hy = P['a1'][1]
    S(cv, ell(hx, hy, 0.016, 0.012), '#f4f2ec', bv=0.003, sh=0.2)                       # the signaller's duster on the lever


@wonder('industrial', 'country', people='none', tod='dawn', ground='#6a8a4a', horizon=0.40, splash=None)
def hz_severn_bridge_junction_signal_box(cv):
    """Severn Bridge Junction, Shrewsbury (1903, LNWR): the world's largest working mechanical signal box (180
    levers) - very long and low, red brick below, one unbroken band of windows above, a slate roof; it stands inside the
    triangle of lines, above the bridge over the Severn."""
    if not ICON:
        return _severn_interior(cv)
    cv.over(vgrad('#8ab0c8', '#4a6a80', 0.80, 1.0), band(0.82, 1.02))                     # the river below
    cv.add('#ffe0b0', lines([((x, 0.88 + 0.03 * ((x * 9) % 1)), (x + 0.08, 0.88 + 0.03 * ((x * 9) % 1))) for x in np.arange(XL, XR, 0.11)], mw(0.006, 0.002)) * 0.4)
    S(cv, rect(XL, 0.74, XR, 0.82), vgrad('#c8b08a', '#8a7458', 0.74, 0.82), bv=0.008, gl=0.2, sh=0.4)   # stone river bridge
    for x in np.arange(XL + 0.02, XR, 0.16):
        D(cv, union(rect(x, 0.80, x + 0.12, 0.84), ell(x + 0.06, 0.80, 0.06, 0.04)), '#3a4a58', depth=-1)
    rails(cv, 0.74, w=0.02)
    for pts in ([(XL, 0.665), (0.2, 0.652), (0.5, 0.642), (0.8, 0.652), (XR, 0.67)],      # the triangle of lines: a curve and two chords
                [(XL, 0.735), (0.25, 0.70), (0.55, 0.668), (0.62, 0.660)],
                [(0.40, 0.738), (0.70, 0.70), (XR, 0.68)]):
        thin(cv, line(pts, mw(0.022, 0.009)), '#9a9084', sh=0.15)
        for dy in (-0.005, 0.005):
            cv.over('#2e2e34', line([(x, y + dy) for x, y in pts], mw(0.006, 0.0025)))
    x0, x1 = (0.06, 0.94) if ICON else (-0.12, 1.12)
    yb, yt = 0.62, 0.38
    S(cv, rect(x0, 0.50, x1, yb), BRICK, bv=0.008, gl=0.15, sh=0.45)                        # very long, low brick box
    cv.over(darken(BRICK, 0.35), lines([((x0, y), (x1, y)) for y in np.arange(0.52, yb, 0.02)], mw(0.004, 0.0016)) * rect(x0, 0.50, x1, yb) * 0.4)
    S(cv, rect(x0 - 0.005, yt, x1 + 0.005, 0.50), '#f4f2ec', bv=0.006, gl=0.4, sh=0.3)       # one band of windows, white frames
    for x in np.arange(x0 + 0.01, x1 - 0.02, 0.045):
        D(cv, rect(x, yt + 0.02, x + 0.036, 0.48), vgrad('#ffe8c0', '#7a8aa0', yt, 0.41), gl=0.8)
    S(cv, poly([(x0 - 0.03, yt + 0.01), (x0 + 0.04, yt - 0.10), (x1 - 0.04, yt - 0.10), (x1 + 0.03, yt + 0.01)]), vgrad('#6a6e7a', '#3a3e48', yt - 0.10, yt), bv=0.01, gl=0.3, sh=0.4)   # slate roof
    for x in (x0 + 0.16, x1 - 0.20):
        chimney(cv, x, yt - 0.08, 0.06, w=0.03, col='#8a3a2a', smoke=False)
    S(cv, rect(x1 - 0.10, yb, x1 - 0.02, 0.66), '#5a4030', bv=0.003, sh=0.3)


def _val_splash(cv):
    """Splash: passengers of 1983 waiting along the platform doors."""
    coats = ('#8a3a3a', '#3a5a8a', '#c8a060', '#5a6a4a', '#7a4a6a', '#d8c8a8')
    for i, x in enumerate((XMIN + 0.04, XMIN + 0.15, -0.06, 0.20, 0.62, 1.04, XMAX - 0.14, XMAX - 0.04)):
        figure(cv, x, 0.94 + 0.03 * (i % 2), 0.22 + 0.03 * (i % 3), d=1 if x > 0.5 else -1, pose='stand', coat=coats[i % 6], legs='#3a3a40',
               hat=('hair', 'bun', 'hair', 'long')[i % 4], hatc=('#2a1e14', '#6a4a2a', '#c8a060')[i % 3])


@wonder('atomic', 'interior', people='none', splash=_val_splash)
def hz_val_metro_of_lille(cv):
    """VAL, Lille (opened 25 April 1983): the first automatic light metro of its kind - short white rubber-tyred
    two-car trains without a driver's cab, platforms sealed by glass screen doors."""
    cv.fill(vgrad('#c8c4bc', '#8a8680', 0.0, 0.70))                                      # curved concrete vault
    cv.over('#e8e4dc', ell(0.5, 0.0, 1.4 if not ICON else 0.9, 0.22) * 0.5)
    cv.over(darken('#8a8680', 0.2), lines([((x, 0.0), (x + (x - 0.5) * 0.2, 0.70)) for x in np.arange(XL, XR, 0.12)], mw(0.004, 0.0015)) * 0.3)
    S(cv, rect(0.70, 0.10, 0.94, 0.17), '#c81e1e', bv=0.006, gl=0.5, sh=0.3)               # a red station sign, wordless
    cv.glow(rect(0.70, 0.10, 0.94, 0.17), '#ff3a2a', 0.04, 0.5)
    # the short white train with a rounded front, gliding in from the left
    tx1 = 0.86
    body = union(rect(XL, 0.32, tx1 - 0.10, 0.70), ell(tx1 - 0.10, 0.51, 0.12, 0.19) * rect(tx1 - 0.10, 0.0, 2.0, 1.0))
    S(cv, body, vgrad('#ffffff', '#b8bcc0', 0.32, 0.70), bv=0.03, gl=0.9, sh=0.4)
    D(cv, union(rect(XL, 0.38, tx1 - 0.12, 0.50), ell(tx1 - 0.10, 0.44, 0.10, 0.07) * rect(tx1 - 0.12, 0, 2, 1)), '#26343a', gl=0.9)   # window band, no cab
    cv.add('#ffe8b0', union(*[rect(x, 0.40, x + 0.10, 0.48) for x in np.arange(XL + 0.02, tx1 - 0.2, 0.14)]) * 0.3)
    D(cv, rect(XL, 0.60, tx1 - 0.06, 0.62), '#7a8088')
    S(cv, rect(XL, 0.68, XR, 0.72), '#4a4e56', bv=0.004, sh=0.2)
    # glass platform doors, glass-green, in front
    cv.over('#7ac8a8', rect(XL, 0.26, XR, 0.80) * (0.12 if ICON else 0.18))
    for x in (np.arange(0.02, 1.0, 0.47) if ICON else np.arange(XL, XR, 0.16)):
        S(cv, rect(x, 0.26, x + 0.016, 0.80), '#9aa2aa', bv=0.003, gl=0.6, sh=0.3)
        cv.add('#ffffff', line([(x + 0.04, 0.30), (x + 0.10, 0.76)], mw(0.006, 0.002)) * 0.25)
    S(cv, rect(XL, 0.22, XR, 0.27), '#5a626c', bv=0.004, gl=0.4, sh=0.3)
    cv.over(vgrad('#d8d4cc', '#9a968e', 0.80, 1.0), band(0.80, 1.02))                     # platform floor
    S(cv, rect(XL, 0.80, XR, 0.82), '#f2c41a', bv=0.003, sh=0.1)


def _works_hall(cv):
    """Splash: inside the works around 1925 - light from the sawtooth roof, a travelling crane carrying a semaphore arm,
    lever frames being built on the floor, stacked arms and posts, the works locomotive in at the big doors."""
    cv.fill(vgrad('#b89a80', '#7a5e4a', 0.0, 0.66))                                     # brick walls
    cv.over('#6a4a38', lines([((XL, y), (XR, y)) for y in np.arange(0.26, 0.66, 0.02)], mw(0.003, 0.0012)) * 0.35)
    for x in np.arange(0.06, XR, 0.22):                                                   # tall arched windows
        D(cv, union(rect(x, 0.32, x + 0.09, 0.56), ell(x + 0.045, 0.32, 0.045, 0.04)), vgrad('#f4f0e0', '#c8c4b0', 0.28, 0.56), gl=0.5, depth=-1)
    D(cv, rect(XMIN + 0.02, 0.30, XMIN + 0.44, 0.66), vgrad('#f8f4e8', '#d8e0d0', 0.30, 0.66), gl=0.3, depth=-1)   # the big doors open to the yard
    S(cv, rect(XMIN + 0.0, 0.28, XMIN + 0.46, 0.31), '#5a3a28', bv=0.004, sh=0.3)
    for x in np.arange(XL, XR, 0.18):                                                     # sawtooth roof from inside
        cv.over('#eef4f6', poly([(x, 0.02), (x + 0.04, 0.02), (x + 0.04, 0.17), (x, 0.17)]))
        S(cv, poly([(x + 0.04, 0.02), (x + 0.18, 0.17), (x + 0.04, 0.17)]), '#4a4a52', bv=0.004, gl=0.2, sh=0.3)
        cv.add('#fff2d0', blur(poly([(x, 0.17), (x + 0.04, 0.17), (x + 0.22, 0.95), (x + 0.12, 0.95)]), 0.03) * 0.10)
    S(cv, rect(XL, 0.0, XR, 0.025), '#3a3a42', bv=0.003, sh=0.3)
    S(cv, rect(XL, 0.165, XR, 0.185), '#3a3e46', bv=0.004, gl=0.4, sh=0.4)
    for x in np.arange(0.10, XR, 0.40):                                                   # iron columns
        S(cv, rect(x - 0.012, 0.18, x + 0.012, 0.70), '#3a3e46', bv=0.004, gl=0.5, sh=0.4)
    S(cv, rect(XL, 0.21, XR, 0.25), '#2e3238', bv=0.006, gl=0.4, sh=0.45)               # travelling crane girder
    cv.over('#4a4e56', lines([((x, 0.21), (x + 0.03, 0.25)) for x in np.arange(XL, XR, 0.03)], mw(0.004, 0.0016)) * 0.8)
    S(cv, rect(0.54, 0.24, 0.64, 0.28), '#e8c020', bv=0.004, gl=0.5, sh=0.35)
    thin(cv, lines([((0.57, 0.28), (0.55, 0.44)), ((0.61, 0.28), (0.63, 0.44))], mw(0.006, 0.0025)), '#2a2a2e', sh=0)
    S(cv, rect(0.44, 0.44, 0.76, 0.47), SIGRED, bv=0.004, gl=0.5, sh=0.4)               # a semaphore arm on the crane
    D(cv, rect(0.70, 0.44, 0.72, 0.47), '#f8f6f0', ol=0.2)
    cv.over(vgrad('#8a8070', '#5a5248', 0.66, 1.0), band(0.66, 1.02))                   # concrete floor
    rails(cv, 0.94, XL, 0.30, w=0.022)
    locomotive(cv, XMIN + 0.22, 0.94, 0.28, d=1, col='#2a3a2a', smoke=False)            # the works shunting engine
    for (x0, x1, base, h, sp) in ((0.06, 0.52, 0.72, 0.12, 0.022), (0.30, 0.98, 0.86, 0.22, 0.034)):   # lever frames being built
        S(cv, rect(x0, base, x1, base + h * 0.22), '#3a3c42', bv=0.006, gl=0.5, sh=0.45)
        for i, x in enumerate(np.arange(x0 + sp * 0.6, x1 - sp * 0.3, sp)):
            if i % 7 in (5, 6):
                continue
            lever(cv, x, base + 0.005, h, col=(SIGRED, SIGRED, '#1e1e22', '#e8c020')[i % 4])
    for k in range(7):                                                                    # stacked semaphore arms
        y = 0.90 - k * 0.026
        c = (SIGRED, '#e8c020')[k % 2]
        S(cv, rect(XMAX - 0.30, y - 0.022, XMAX - 0.06, y), c, bv=0.003, gl=0.5, sh=0.35)
        D(cv, rect(XMAX - 0.12, y - 0.022, XMAX - 0.10, y), '#f8f6f0' if k % 2 == 0 else '#1e1e22', ol=0.1)
    for k in range(3):                                                                    # signal posts lying on trestles
        S(cv, rect(1.0, 0.70 - k * 0.022, XMAX - 0.02, 0.718 - k * 0.022), '#f2f0ea', bv=0.003, gl=0.4, sh=0.35)
    figure(cv, 0.48, 0.98, 0.40, d=1, pose='work', coat='#4a4a52', legs='#2a2a30', hat='cap', hatc='#2a2a30')
    figure(cv, 0.86, 0.98, 0.42, d=-1, pose='point', coat='#6a5a44', legs='#3a3028', hat='cap', hatc='#3a3028')
    figure(cv, XMAX - 0.36, 0.98, 0.40, d=-1, pose='work', coat='#3a4a5a', legs='#2a2a30', hat='hair', hatc='#2a1e14')


@wonder('industrial', 'industrial', national=True, people='none', tod='day', ground='#7a7064')
def hz_capstone_signal_box(cv):
    """The capstone: a railway signalling works of the 1920s - brick shops under sawtooth roofs, a tall chimney, a
    giant semaphore at the gate. The splash goes inside: the works hall about 1925."""
    if not ICON:
        return _works_hall(cv)
    rails(cv, 0.92, w=0.024)
    b = house(cv, 0.44, 0.80, 0.72, 0.30, wall=BRICK, roof='sawtooth', roofc='#5a5a62', rh=0.10, windows='arched', courses='brick', door=False)
    D(cv, rect(0.34, 0.62, 0.54, 0.80), '#2a1e18', depth=-1)                               # open doors
    cv.add('#ffb060', rect(0.36, 0.66, 0.52, 0.80) * 0.15)
    S(cv, rect(0.34, 0.10, 0.40, 0.50), vgrad('#a8503a', '#6a3020', 0.08, 0.5), bv=0.008, gl=0.2, sh=0.4)   # tall chimney
    S(cv, rect(0.33, 0.09, 0.41, 0.12), '#5a2a1a', bv=0.003, sh=0.2)
    K.puff(cv, 0.42, 0.05, 0.05, 4, col='#c8c4bc', drift=(0.05, -0.01), a=0.6)
    semaphore(cv, 0.88, 0.94, 0.62, up=True, w=0.036, L=0.24, d=-1)                         # the giant semaphore at the gate


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_js', procs=4)
