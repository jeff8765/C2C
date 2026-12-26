"""Round 17 "Mosaic" - batch FU (Atomic era, second half): 30 button icons + 9 splashes (4 World Wonders, 5 National
Wonders) of content/r17/staging/FU/_work/art_FU.tsv; all on Earth. Painter r17-art4, 2026-12-19.

    python icons_r17_fu.py [ids] --procs 2                                                         -> out/r17_fu/icon
    $env:PAINT_MODE='splash'; python icons_r17_fu.py [ids] --procs 2; Remove-Item Env:PAINT_MODE   -> out/r17_fu/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_ph import glowline                                 # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
AT = 'atomic'
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def robot_arm(cv, base, pts, w=0.03, col='#e8ecf0', joint='#5a626c'):
    P = [base] + list(pts)
    for a, b in zip(P[:-1], P[1:]):
        S(cv, line([a, b], w), col, bv=0.006, gl=0.8, sh=0.3)
    for p in P[:-1]:
        S(cv, ell(p[0], p[1], w * 0.75), joint, bv=0.006, gl=0.7, sh=0.15)
    x, y = P[-1]
    S(cv, poly([(x - w * 0.4, y - w * 0.3), (x + w * 0.4, y - w * 0.3), (x, y + w * 0.9)]), '#9aa2ac', bv=0.003, gl=0.8, sh=0.1)


def screen(cv, x0, y0, x1, y1, scr='#0a1a30', bezel='#2a2e36'):
    S(cv, rect(x0, y0, x1, y1), bezel, bv=0.008, gl=0.4, sh=0.4)
    m = rect(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012)
    cv.over(scr, m)
    return m


def flask_round(cv, cx, cy, r, neck=0.05, liquid=None, glass='#e8f6fa'):
    m = union(ell(cx, cy, r), rect(cx - neck / 2, cy - r - 0.10, cx + neck / 2, cy - r * 0.6))
    cv.over(glass, m * 0.25)
    if liquid:
        cv.over(liquid, ell(cx, cy, r * 0.94) * band(cy + r * 0.1, 9) * 0.8)
    S(cv, np.clip(m - union(ell(cx, cy, r - mw(0.012, 0.005)), rect(cx - neck / 2 + mw(0.01, 0.004), cy - r - 0.11, cx + neck / 2 - mw(0.01, 0.004), cy - r * 0.5)), 0, 1),
      glass, bv=0.003, gl=0.9, sh=0.2, ol=0.45)
    cv.add('#ffffff', arc(cx, cy, r * 0.75, r * 0.75, 200, 250, mw(0.012, 0.005)) * 0.7)
    return m


def tank_(cv, cx, base, L, col='#6a7048', d=1):
    """A tracked battle tank from the side."""
    h = L * 0.36
    S(cv, rrect(cx - L / 2, base - h * 0.45, cx + L / 2, base, h * 0.2), '#2a2c28', bv=0.006, gl=0.3, sh=0.4)
    for k in range(5):
        D(cv, ell(cx - L * 0.38 + k * L * 0.19, base - h * 0.22, h * 0.17), '#5a5c56', gl=0.4)
    S(cv, poly([(cx - L * 0.48, base - h * 0.45), (cx - L * 0.40, base - h * 0.80), (cx + L * 0.44, base - h * 0.80), (cx + L * 0.52, base - h * 0.45)]), col, bv=0.008, gl=0.4, sh=0.3)
    S(cv, rrect(cx - L * 0.22, base - h * 1.15, cx + L * 0.18, base - h * 0.78, h * 0.12), lighten(col, 0.05), bv=0.008, gl=0.4, sh=0.3)
    S(cv, rect(cx + d * L * 0.15, base - h * 1.02, cx + d * L * 0.62, base - h * 0.94) if d > 0 else rect(cx - L * 0.62, base - h * 1.02, cx - L * 0.15, base - h * 0.94), darken(col, 0.1), bv=0.003, sh=0.2)


def helicopter(cv, cx, cy, s, body='#5a6448', d=1, blur_rotor=True, trim=None):
    """A helicopter from the side: cabin, tail boom, rotor disc, skids."""
    S(cv, union(ell(cx, cy, s * 0.30, s * 0.17), poly([(cx - d * s * 0.15, cy - s * 0.08), (cx - d * s * 0.85, cy - s * 0.05), (cx - d * s * 0.85, cy + s * 0.0), (cx - d * s * 0.15, cy + s * 0.08)])),
      body, bv=0.012, gl=0.5, sh=0.4)
    if trim:
        D(cv, ell(cx, cy, s * 0.30, s * 0.17) * band(cy + s * 0.04, cy + s * 0.10), trim, ol=0.2)
    D(cv, ell(cx + d * s * 0.14, cy - s * 0.04, s * 0.12, s * 0.09), '#2a3a4a', gl=0.9)
    S(cv, poly([(cx - d * s * 0.80, cy - s * 0.05), (cx - d * s * 0.92, cy - s * 0.22), (cx - d * s * 0.85, cy - s * 0.0)]), body, bv=0.004, sh=0.2)
    thin(cv, line([(cx, cy - s * 0.17), (cx, cy - s * 0.25)], mw(0.012, 0.005)), '#3a3a3a')
    cv.over('#2a2a2e', ell(cx, cy - s * 0.26, s * 0.75, s * 0.025) * (0.5 if blur_rotor else 1.0))
    thin(cv, lines([((cx - s * 0.25, cy + s * 0.25), (cx + s * 0.25, cy + s * 0.25)), ((cx - s * 0.12, cy + s * 0.14), (cx - s * 0.15, cy + s * 0.25)),
                    ((cx + s * 0.12, cy + s * 0.14), (cx + s * 0.15, cy + s * 0.25))], mw(0.01, 0.004)), '#3a3a3a', sh=0.1)


def aircraft(cv, cx, cy, s, kind='airliner', d=1, col='#f4f4f0', trim='#2a5aa8', ang=0):
    """A side-view aeroplane of length s, nose toward d: airliner (swept, jet pods) | prop (four-engined, straight wing) |
    jet (small swept fighter)."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    def X(u):
        return cx + d * u * s
    h = s * (0.07 if kind != 'jet' else 0.06)
    fus = poly([(X(0.50), cy), (X(0.40), cy - h * 0.8), (X(-0.40), cy - h * 0.7), (X(-0.50), cy - h * 0.4), (X(-0.50), cy + h * 0.2), (X(0.40), cy + h * 0.8)])
    if kind == 'prop':
        fin = poly([(X(-0.34), cy - h * 0.6), (X(-0.46), cy - h * 3.2), (X(-0.50), cy - h * 3.2), (X(-0.50), cy - h * 0.4)])
        wing = poly([(X(0.10), cy), (X(-0.02), cy), (X(-0.06), cy + h * 1.6), (X(0.06), cy + h * 1.6)])
    else:
        fin = poly([(X(-0.30), cy - h * 0.6), (X(-0.48), cy - h * 3.0), (X(-0.54), cy - h * 3.0), (X(-0.50), cy - h * 0.4)])
        wing = poly([(X(0.12), cy + h * 0.2), (X(-0.02), cy + h * 0.2), (X(-0.18), cy + h * 1.8), (X(-0.10), cy + h * 1.8)])
    S(cv, R_(fin), darken(col, 0.08), bv=0.004, gl=0.5, sh=0.25)
    S(cv, R_(fus), vgrad(col, darken(col, 0.25), cy - h, cy + h), bv=h * 0.4, gl=0.7, sh=0.35)
    S(cv, R_(wing), darken(col, 0.12), bv=0.004, gl=0.5, sh=0.25)
    if kind == 'airliner':
        for u in (0.06, -0.06):
            S(cv, R_(rrect(min(X(u), X(u - 0.12)), cy + h * 0.9, max(X(u), X(u - 0.12)), cy + h * 1.5, h * 0.3)), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2)
        cv.over(trim, R_(rect(min(X(-0.45), X(0.40)), cy - h * 0.05, max(X(-0.45), X(0.40)), cy + h * 0.2)))
        cv.over('#1e2a3a', R_(lines([((X(u), cy - h * 0.35), (X(u - 0.01), cy - h * 0.35)) for u in np.arange(-0.36, 0.34, 0.035)], mw(0.006, 0.002))) * 0.8)
    elif kind == 'prop':
        for u in (0.05, -0.0):
            for k in (0.7, 1.4):
                S(cv, R_(rrect(min(X(u + 0.10), X(u - 0.02)), cy + h * (k - 0.25), max(X(u + 0.10), X(u - 0.02)), cy + h * (k + 0.25), h * 0.2)), darken(col, 0.2), bv=0.003, sh=0.2)
        cv.over(trim, R_(rect(min(X(-0.45), X(0.40)), cy - h * 0.1, max(X(-0.45), X(0.40)), cy + h * 0.1)) * 0.7)
    D(cv, R_(ell(X(0.40), cy - h * 0.35, s * 0.04, h * 0.3)), '#2a3a5a', gl=0.9)


def cypress_bent(cv, x, base, s, lean=1):
    """A wind-bent Monterey cypress: leaning trunk, flat dark crown swept to one side."""
    thin(cv, line([(x, base), (x + lean * s * 0.15, base - s * 0.45), (x + lean * s * 0.30, base - s * 0.62)], mw(0.022, 0.01)), '#5a4030', sh=0.2)
    m = union(ell(x + lean * s * 0.30, base - s * 0.66, s * 0.42, s * 0.12), ell(x + lean * s * 0.05, base - s * 0.58, s * 0.24, s * 0.10),
              ell(x + lean * s * 0.50, base - s * 0.62, s * 0.20, s * 0.08))
    S(cv, m, vgrad('#4a6a3a', '#1e3a20', base - s * 0.8, base - s * 0.5), bv=0.02, gl=0.2, sh=0.3)


def rocket_v2(cv, cx, base, h, ang=0):
    """A slim black-and-white rocket with four fins, rotated ang (deg, CCW)."""
    w = h * 0.12
    body = poly([(cx - w / 2, base - h * 0.08), (cx - w / 2, base - h * 0.72), (cx, base - h), (cx + w / 2, base - h * 0.72), (cx + w / 2, base - h * 0.08)])
    S(cv, rot(body, ang, cx, base), hgrad('#ffffff', '#9aa0a8', cx - w / 2, cx + w / 2), bv=w * 0.25, gl=0.7, sh=0.35)
    chk = union(rect(cx - w / 2, base - h * 0.55, cx, base - h * 0.40), rect(cx, base - h * 0.40, cx + w / 2, base - h * 0.25), rect(cx - w / 2, base - h * 0.25, cx, base - h * 0.1))
    cv.over('#1a1a1e', rot(chk * body, ang, cx, base))
    fins = poly([(cx - w / 2, base - h * 0.22), (cx - w * 1.2, base), (cx + w * 1.2, base), (cx + w / 2, base - h * 0.22)])
    S(cv, rot(fins * band(-9, base), ang, cx, base), '#1a1a1e', bv=0.004, gl=0.4, sh=0.3)


# ===================================================================================== World Wonders
def theme_splash(cv):
    for x, d in ((-0.12, 1), (1.13, -1)):                                                    # jet airliners on the apron
        aircraft(cv, x, 0.86, 0.22, kind='airliner', d=d, col='#f4f4f0', trim='#2a5aa8')
    for x in (-0.22, 1.02, 1.22):
        K.tree(cv, x, 0.84, 0.26, kind='palm', leaf='#3a7a3a')
    S(cv, rect(1.04, 0.40, 1.08, 0.80), '#d8d4cc', bv=0.006, sh=0.3)                         # control tower
    S(cv, rect(1.01, 0.34, 1.11, 0.41), '#2a4a6a', bv=0.006, gl=0.8, sh=0.3)


@wonder(AT, 'desert', tod='day', people='none', splash=theme_splash)
def hz_theme_building(cv):
    cv.over(vgrad('#0e2e7a', '#7ab0e0', 0.0, 0.70), band(-1, 0.80))
    cv.over('#f0c090', band(0.66, 0.80) * vgrad('#000000', '#ffffff', 0.66, 0.80)[..., 0] * 0.8)                          # deep blue sky going warm at the horizon
    cv.over(vgrad('#a8a49c', '#6a665e', 0.80, 1.0), band(0.80, 1.02))                        # airport apron
    cv.over('#e8e4d8', lines([((XL, 0.88), (XR, 0.88))], mw(0.006, 0.002)) * 0.5)
    cx = 0.50

    def arch(half, top, base, w, col):
        pts = [(cx + half * t, top + (base - top) * t * t) for t in np.linspace(-1, 1, 41)]
        S(cv, line(pts, w), vgrad('#ffffff', col, top, base), bv=w * 0.35, gl=0.7, sh=0.35)
    arch(0.26, 0.16, 0.88, 0.032, '#a8acb4')                                                 # the second arch, behind
    S(cv, rect(cx - 0.04, 0.50, cx + 0.04, 0.88), vgrad('#f4f4f0', '#9a9ca4', 0.5, 0.88), bv=0.01, gl=0.5, sh=0.3)   # core
    S(cv, union(ell(cx, 0.50, 0.34, 0.09), ell(cx, 0.46, 0.18, 0.06)), vgrad('#ffffff', '#b8bcc4', 0.40, 0.59), bv=0.025, gl=0.85, sh=0.5)   # the saucer
    D(cv, ell(cx, 0.51, 0.30, 0.035) * band(0.495, 0.535), '#2a3a5a', gl=0.8)
    cv.add('#ffd88a', ell(cx, 0.515, 0.28, 0.012) * 0.6)
    arch(0.42, 0.10, 0.90, 0.045, '#9aa0a8')                                                 # the front arch
    S(cv, ell(cx, 0.12, 0.05, 0.02), '#ffffff', bv=0.006, gl=0.8, sh=0.2)


def asilomar_splash(cv):
    for x, s_, l in ((-0.18, 0.42, 1), (1.12, 0.46, -1), (1.24, 0.30, -1)):
        cypress_bent(cv, x, 0.86, s_, l)
    S(cv, poly([(XL, 0.92), (-0.10, 0.84), (0.0, 0.90), (XL, 1.02)]), '#e8dcb8', bv=0.02, gl=0.2, sh=0.2)


@wonder(AT, 'coast', tod='day', people='crowd', splash=asilomar_splash, clouds=0.6)
def hz_asilomar_conference(cv):
    cv.over(vgrad('#a8b4c0', '#dcdcd4', 0.0, 0.62), band(-1, 0.63) * 0.7)                    # grey winter light
    S(cv, poly([(XL, 0.86), (0.1, 0.80), (0.4, 0.84), (0.7, 0.80), (XR, 0.84), (XR, 1.02), (XL, 1.02)]), vgrad('#ece0c0', '#c8b48a', 0.8, 1.0), bv=0.02, gl=0.2, sh=0.2)   # dunes
    cypress_bent(cv, 0.86, 0.82, 0.40, -1)
    x0, x1, top, base = 0.14, 0.78, 0.56, 0.84                                               # the timber-and-stone lodge
    S(cv, rect(x0, top, x1, base), vgrad('#7a5a3c', '#4a3222', top, base), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#3a2414', lines([((x, top), (x, base)) for x in np.arange(x0 + 0.02, x1, 0.03)], mw(0.004, 0.0015)) * 0.5)
    S(cv, rect(x0, base - 0.10, x1, base), vgrad('#b8ae9c', '#7a7264', base - 0.1, base), bv=0.008, gl=0.2, sh=0.2)   # stone base
    cv.over('#5a5248', lines([((x0, y), (x1, y)) for y in (base - 0.07, base - 0.035)] + [((x, base - 0.10), (x, base)) for x in np.arange(x0 + 0.03, x1, 0.05)], mw(0.004, 0.0015)) * 0.6)
    S(cv, poly([(x0 - 0.04, top + 0.01), (0.46, 0.30), (x1 + 0.04, top + 0.01)]), vgrad('#5a4a3a', '#2e2620', 0.30, top), bv=0.012, gl=0.3, sh=0.35)   # steep shingle roof
    S(cv, rect(0.62, 0.30, 0.70, top), vgrad('#b8ae9c', '#6a6254', 0.30, top), bv=0.008, gl=0.2, sh=0.3)   # stone chimney
    for x in (0.24, 0.36, 0.56, 0.68):
        D(cv, rect(x - 0.035, 0.62, x + 0.035, 0.72), '#e8c880', depth=-1)
        cv.over('#4a3222', rect(x - 0.003, 0.62, x + 0.003, 0.72))
    D(cv, union(rect(0.42, 0.64, 0.50, 0.84), ell(0.46, 0.64, 0.04)), '#2a1a10', depth=-1)
    cypress_bent(cv, 0.12, 0.88, 0.36, 1)


def miller_splash(cv):
    S(cv, rect(XL, 0.80, XR, 0.86), '#6a4a2a', bv=0.008, gl=0.3, sh=0.4)                    # the bench runs on
    for x0, x1 in ((XL, -0.02), (1.02, XR)):
        S(cv, rect(x0, 0.30, x1, 0.33), '#7a5a3a', bv=0.004, sh=0.3)                         # shelf of reagent bottles
        for i, x in enumerate(np.arange(x0 + 0.03, x1 - 0.02, 0.05)):
            S(cv, rrect(x - 0.017, 0.21, x + 0.017, 0.30, 0.008), ('#8a5a2a', '#e8eef0', '#4a6a8a', '#9a7a3a')[i % 4], bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(1.04, 0.66, 1.18, 0.80), '#3a3e44', bv=0.008, gl=0.4, sh=0.4)                # spark coil box
    for k in range(3):
        D(cv, ell(1.07 + k * 0.04, 0.70, 0.01), '#c8a040', gl=0.8)
    S(cv, rect(-0.20, 0.74, -0.06, 0.80), '#f2ead6', bv=0.004, gl=0.3, sh=0.3)               # an open notebook
    cv.over('#8a8a9a', lines([((-0.19, y), (-0.07, y)) for y in np.arange(0.755, 0.80, 0.01)], mw(0.004, 0.0015)) * 0.6)


@wonder(AT, 'lab', people='none', splash=miller_splash)
def hz_miller_urey_experiment(cv):
    cv.over(rgrad(0.62, 0.36, 0.95, '#3a4460', '#0e1420'), band(-1, 0.90) * 0.90)             # a dim laboratory: the spark is the light
    S(cv, rect(XL, 0.86, XR, 0.92), '#6a4a2a', bv=0.008, gl=0.3, sh=0.4)                    # 1950s bench
    thin(cv, line([(0.12, 0.10), (0.12, 0.86)], mw(0.014, 0.006)), '#7a7e84', sh=0.2)        # stand
    bx, by, br = 0.62, 0.36, 0.22                                                            # the large flask of gases
    gas = ell(bx, by, br * 0.97)                                                             # methane, ammonia, hydrogen: a violet haze round the spark
    cv.over(rgrad(bx, by, br, '#a878f0', '#2a2050'), gas * 0.62)
    cv.over('#5a3a78', gas * np.clip(noise(cv.rng, 9, 3) - 0.42, 0, 1) * 1.3)
    flask_round(cv, bx, by, br, neck=0.06)
    for k in (-1, 1):                                                                        # tungsten electrodes and the lightning between them
        S(cv, KP.tube([(bx + k * (br + 0.045), by - 0.03), (bx + k * 0.12, by - 0.012), (bx + k * 0.068, by)], [0.018, 0.015, 0.010]), '#c8ccd4', bv=0.004, gl=0.9, sh=0.15)
        S(cv, ell(bx + k * (br + 0.004), by - 0.022, 0.018, 0.024), '#8a5a3a', bv=0.005, gl=0.5, sh=0.1)
    r3 = np.random.default_rng(1952)
    cv.glow(ell(bx, by, 0.075, 0.05), '#b880ff', 0.10, 1.0)
    for j in range(4):
        zz = [(bx - 0.068 + 0.136 * u, by + (0.030 * r3.normal() if 0 < u < 1 else 0)) for u in np.linspace(0, 1, 8)]
        glowline(cv, zz, mw(0.013, 0.0065) * (1.0 if j == 0 else 0.55), '#d0a8ff')
        if j < 3:
            a_ = zz[int(r3.integers(2, 6))]
            glowline(cv, [a_, (a_[0] + 0.03 * r3.normal(), a_[1] + 0.035 * (1 if j % 2 else -1)), (a_[0] + 0.045 * r3.normal(), a_[1] + 0.075 * (1 if j % 2 else -1))], mw(0.007, 0.0035), '#c090ff')
    cv.add('#ffffff', union(ell(bx - 0.068, by, 0.008), ell(bx + 0.068, by, 0.008)))
    sx, sy, sr = 0.24, 0.70, 0.12                                                            # boiling flask of water
    flask_round(cv, sx, sy, sr, neck=0.04, liquid='#7ac0e8')
    for k in range(5):
        cv.add('#ffffff', ring(sx - 0.05 + k * 0.025, sy + 0.04 - (k % 2) * 0.03, 0.008, 0.008, mw(0.004, 0.0015)) * 0.8)
    man = KP.curve_m([(sx - 0.112, 0.762), (sx - 0.110, 0.805), (sx - 0.072, 0.846), (sx, 0.858), (sx + 0.072, 0.846), (sx + 0.110, 0.805), (sx + 0.112, 0.762), (sx + 0.050, 0.782), (sx - 0.050, 0.782)], 5)
    S(cv, man, hgrad('#9aa0a8', '#3a3e46', sx - 0.11, sx + 0.11), bv=0.012, gl=0.35, sh=0.3)  # the electric heating mantle under it
    rim_ = KP.tube([(sx - 0.108, 0.764), (sx - 0.050, 0.784), (sx + 0.050, 0.784), (sx + 0.108, 0.764)], [0.006, 0.010, 0.010, 0.006])
    cv.glow(rim_, '#ff7a2a', 0.022, 0.75)
    cv.over('#ffb45a', rim_ * 0.9)
    tub = [(sx, sy - sr - 0.10), (sx, 0.12), (bx - 0.10, 0.06), (bx, by - br - 0.10)]        # the looping glass tubes
    tub2 = [(bx + br * 0.9, by + 0.08), (0.92, 0.62), (0.80, 0.84), (0.56, 0.84), (sx + sr, sy + 0.02)]
    for pts in (bez3(*tub, n=30), [(bx + br * 0.7, by + br * 0.7), (0.86, 0.66), (0.86, 0.78), (0.42, 0.78), (sx + sr * 0.9, sy)]):
        S(cv, line(pts, mw(0.024, 0.014)), '#a8c8d4', bv=0.005, gl=1.0, sh=0.2, ol=0.4)
        cv.over('#24344a', line(pts, mw(0.008, 0.005)) * 0.55)
    trap = KP.curve_m([(0.600, 0.765), (0.592, 0.800), (0.612, 0.838), (0.660, 0.850), (0.708, 0.838), (0.728, 0.800), (0.720, 0.765)], 5)      # the trap: the broth turns brown
    S(cv, trap, '#c4dce4', bv=0.008, gl=0.9, sh=0.25, ol=0.45)
    S(cv, KP.curve_m([(0.604, 0.792), (0.616, 0.830), (0.660, 0.842), (0.704, 0.830), (0.716, 0.792)], 5), vgrad('#d8803a', '#6a2c10', 0.79, 0.845), bv=0.006, gl=0.8, sh=0, ol=0.3)
    cv.glow(ell(0.66, 0.815, 0.035, 0.018), '#ff9a4a', 0.025, 0.35)


def gis_splash(cv):
    for x in (-0.20, -0.08, 1.04, 1.16):                                                     # tape drives
        S(cv, rect(x - 0.05, 0.22, x + 0.05, 0.86), vgrad('#d8d4c8', '#8a8678', 0.22, 0.86), bv=0.008, gl=0.4, sh=0.4)
        D(cv, rect(x - 0.04, 0.26, x + 0.04, 0.56), '#2a2e36', depth=-1)
        for y in (0.33, 0.48):
            S(cv, ell(x, y, 0.032), '#3a3a40', bv=0.006, gl=0.5, sh=0.2)
            D(cv, ell(x, y, 0.012), '#c8ccd2')
        for k in range(4):
            glowdot(cv, x - 0.03 + k * 0.02, 0.62, 0.005, ('#ff5a3a', '#ffd040')[k % 2], 0.8)
    for i, c in enumerate(('#6ab04a', '#3a8ac8', '#e8c060', '#c86a3a')):                    # polygon overlays on the wall
        cv.over(c, poly([(1.08 + 0.03 * i, 0.04), (1.20, 0.06 + 0.02 * i), (1.16 - 0.02 * i, 0.16), (1.04, 0.14)]) * 0.5)


@wonder(AT, 'interior', people='none', splash=gis_splash)
def hz_canada_gis(cv):
    room(cv, '#d8dcd4', '#8a8e88', fy=0.86, light=0.15)
    mx0, my0, mx1, my1 = 0.30, 0.08, 0.92, 0.62                                              # the land-use map in polygons
    S(cv, rect(mx0, my0, mx1, my1), '#f4f0e2', bv=0.008, gl=0.3, sh=0.45)
    rng = cv.rng
    cols = ('#4a9a3a', '#2a6a2a', '#e8d070', '#c8a060', '#4a8ad0', '#8ac060')
    pts = [(mx0 + 0.02 + (mx1 - mx0 - 0.04) * rng.random(), my0 + 0.02 + (my1 - my0 - 0.04) * rng.random()) for _ in range(16)]
    d = np.stack([(XN - x) ** 2 + (YN - y) ** 2 for x, y in pts])
    lab = np.argmin(d, axis=0)
    inner = rect(mx0 + 0.015, my0 + 0.015, mx1 - 0.015, my1 - 0.015)
    for k in range(len(pts)):
        cv.over(cols[k % len(cols)], (lab == k).astype(np.float32) * inner * 0.85)
    edge = ((np.abs(np.diff(lab, axis=0, prepend=lab[:1])) + np.abs(np.diff(lab, axis=1, prepend=lab[:, :1]))) > 0).astype(np.float32)
    cv.over('#1a1a1a', ndi.maximum_filter(edge, size=2 if ICON else 3) * inner * 0.9)
    tx, ty, tr = 0.32, 0.68, 0.24                                                            # the reel of magnetic tape
    S(cv, ell(tx, ty, tr), rgrad(tx - 0.08, ty - 0.08, tr * 1.6, '#e8ecf0', '#6a7078'), bv=0.03, gl=0.8, sh=0.5)
    D(cv, ell(tx, ty, tr * 0.82), '#3a2a20', gl=0.5)
    D(cv, ell(tx, ty, tr * 0.36), '#c8ccd2', gl=0.7)
    for a in range(0, 360, 120):
        D(cv, ell(tx + tr * 0.22 * math.cos(math.radians(a)), ty + tr * 0.22 * math.sin(math.radians(a)), tr * 0.08), '#3a3e44', depth=-1)
    cv.add('#ffffff', arc(tx, ty, tr * 0.6, tr * 0.6, 200, 250, mw(0.012, 0.005)) * 0.4)
    S(cv, line([(tx + tr * 0.80, ty - tr * 0.20), (0.78, 0.84)], mw(0.02, 0.008)), '#4a3020', bv=0.003, gl=0.5, sh=0.2)


# ===================================================================================== National Wonders
def gaming_splash(cv):
    for x, c in ((-0.18, '#c83a3a'), (-0.07, '#3a6ac8'), (1.07, '#c8a03a'), (1.18, '#3aa86a')):   # slot machines under inspection
        S(cv, rrect(x - 0.045, 0.46, x + 0.045, 0.86, 0.02), c, bv=0.01, gl=0.6, sh=0.4)
        D(cv, rect(x - 0.03, 0.52, x + 0.03, 0.62), '#f4f0e4')
        for k in range(3):
            D(cv, rect(x - 0.028 + k * 0.02, 0.54, x - 0.012 + k * 0.02, 0.60), ('#c82a2a', '#2a5aa8', '#e8b020')[k], ol=0.1)
        thin(cv, line([(x + 0.045, 0.56), (x + 0.065, 0.50)], mw(0.008, 0.003)), '#c8ccd2')
        S(cv, ell(x + 0.065, 0.50, 0.012), '#e83a3a', bv=0.004, gl=0.7, sh=0.1)
    for x, d in ((-0.12, 1), (1.12, -1)):                                                    # inspectors in shirtsleeves
        figure(cv, x, 0.98, 0.44, d=d, pose='hold', coat='#f4f4ee', legs='#3a3e4a', hat='hair', hatc='#2a1a10', weapon_='tablet')


@wonder(AT, 'interior', national=True, people='none', splash=gaming_splash)
def hz_gaming_control_board(cv):
    room(cv, '#c8c0a8', '#7a7468', fy=0.70, light=0.1)
    S(cv, rect(XL, 0.06, XR, 0.44), '#3a3830', bv=0.008, sh=0.3)                             # window at night, neon beyond
    cv.over('#141030', rect(XL, 0.08, XR, 0.42))
    for x, c, sh_ in ((0.20, '#ff4aa8', 'star'), (0.55, '#3ae8ff', 'arrow'), (0.86, '#ffd040', 'ring'), (-0.12, '#7aff5a', 'ring'), (1.14, '#ff6a3a', 'star')):
        m = {'star': star(x, 0.22, 0.08, 6, 0.45), 'ring': ring(x, 0.22, 0.07, 0.07, mw(0.016, 0.006)),
             'arrow': line([(x - 0.10, 0.30), (x + 0.06, 0.16), (x + 0.10, 0.24)], mw(0.018, 0.007))}[sh_]
        cv.glow(m, c, 0.04, 0.9)
        cv.add(c, m)
    cv.over('#3a3830', lines([((x, 0.08), (x, 0.42)) for x in np.arange(XL, XR, 0.25)], mw(0.014, 0.006)))
    cv.over(vgrad('#8a6a48', '#4a3422', 0.62, 1.0), band(0.62, 1.02))                        # the desk
    for i in range(7):                                                                       # a stack of casino chips
        y = 0.86 - i * 0.04
        S(cv, ell(0.24, y, 0.12, 0.035), '#c82a2a', bv=0.008, gl=0.6, sh=0.25)
        cv.over('#f4f4f0', union(*[rect(0.24 + k * 0.05 - 0.01, y - 0.01, 0.24 + k * 0.05 + 0.01, y + 0.025) for k in (-2, -1, 0, 1, 2)]) * ell(0.24, y + 0.008, 0.12, 0.03))
    S(cv, ell(0.24, 0.60, 0.12, 0.035), '#d83a3a', bv=0.006, gl=0.7, sh=0.1)
    D(cv, ring(0.24, 0.60, 0.07, 0.02, mw(0.008, 0.003)), '#f4f4f0', ol=0.1)
    sx, sy = 0.50, 0.72                                                                      # the gold badge
    S(cv, star(sx, sy, 0.12, 7, 0.62), rgrad(sx - 0.04, sy - 0.04, 0.16, '#fff0a0', '#a87a10'), bv=0.02, gl=0.9, sh=0.45)
    D(cv, ell(sx, sy, 0.045), '#c89a20', gl=0.8)
    D(cv, star(sx, sy, 0.03, 5, 0.45), '#8a6a10', ol=0.1)
    scales(cv, 0.78, 0.66, 0.34)                                                             # the balance scales


def flight_splash(cv):
    for x in (-0.20, -0.08):                                                                 # hangars at the lakebed's edge
        S(cv, union(rect(x - 0.06, 0.62, x + 0.06, 0.70), ell(x, 0.62, 0.06, 0.05) * band(-9, 0.62)), '#c8c4bc', bv=0.008, gl=0.4, sh=0.3)
        D(cv, rect(x - 0.035, 0.64, x + 0.035, 0.70), '#3a3a3e', depth=-1)
    S(cv, rect(1.05, 0.50, 1.08, 0.70), '#d8d4cc', bv=0.004, sh=0.3)                         # control tower
    S(cv, rect(1.03, 0.46, 1.10, 0.51), '#2a4a6a', bv=0.004, gl=0.8, sh=0.2)
    aircraft(cv, 1.10, 0.16, 0.26, kind='prop', d=-1, col='#c8ccd2', trim='#5a6068')        # the four-engined mother ship, high up
    S(cv, union(ell(1.07, 0.25, 0.05, 0.012), poly([(1.03, 0.25), (1.06, 0.235), (1.06, 0.265)])), '#ff7a1a', bv=0.004, gl=0.7, sh=0.2)   # the orange rocket plane dropping away
    cv.add('#ffffff', line([(1.12, 0.25), (1.20, 0.25)], mw(0.006, 0.002)) * 0.5)
    aircraft(cv, -0.12, 0.30, 0.10, kind='jet', d=1, col='#d8dce2', trim='#3a4a6a', ang=-15)   # chase plane banking


@wonder(AT, 'desert', national=True, tod='dawn', people='none', splash=flight_splash, horizon=0.58, ground='#e4d4b4')
def hz_flight_test_centre(cv):
    cv.over(vgrad('#e8dcc4', '#c8b898', 0.58, 1.0), band(0.60, 1.02))                        # the flat dry lakebed
    cv.img = np.clip(cv.img * (1 - 0.05 * noise(cv.rng, 40, 1)[..., None] * (YN > 0.6)[..., None]), 0, 1)
    cv.over('#5a4a3a', lines([((0.5 + (x - 0.5) * 0.2, 0.60), (x, 1.02)) for x in (-0.2, 0.25, 0.75, 1.2)] +
                           [((XL, 0.72), (XR, 0.72)), ((XL, 0.90), (XR, 0.90))], mw(0.010, 0.004)) * band(0.6, 1.02) * 0.45)
    cx, cy = 0.52, 0.74                                                                      # needle-nosed rocket plane
    S(cv, poly([(0.08, cy), (0.20, cy - 0.04), (0.78, cy - 0.045), (0.86, cy - 0.03), (0.86, cy + 0.03), (0.20, cy + 0.03)]), hgrad('#ffffff', '#a8acb4', 0.1, 0.9), bv=0.02, gl=0.8, sh=0.4)
    S(cv, poly([(0.40, cy + 0.0), (0.66, cy + 0.0), (0.74, cy + 0.12), (0.56, cy + 0.12)]), '#d8dce2', bv=0.008, gl=0.6, sh=0.3)   # wing
    S(cv, poly([(0.72, cy - 0.04), (0.84, cy - 0.20), (0.90, cy - 0.20), (0.86, cy - 0.03)]), '#e8ecf0', bv=0.008, gl=0.6, sh=0.3)   # fin
    D(cv, ell(0.26, cy - 0.04, 0.05, 0.018), '#2a3a5a', gl=0.9)
    S(cv, ell(0.88, cy, 0.02, 0.03), '#3a3a40', bv=0.004, sh=0.1)
    cv.mul(blur(ell(0.50, cy + 0.10, 0.36, 0.02), 0.01), 0.35)


def missile_splash(cv):
    gx = 1.12                                                                                # the V-2 rising from its gantry on flame
    S(cv, rect(gx + 0.05, 0.28, gx + 0.07, 0.80), '#8a3a2a', bv=0.003, sh=0.3)
    cv.over('#8a3a2a', lines([((gx + 0.05, y), (gx + 0.10, y + 0.04)) for y in np.arange(0.30, 0.80, 0.06)], mw(0.006, 0.002)))
    fl = blur(poly([(gx - 0.02, 0.52), (gx + 0.02, 0.52), (gx + 0.04, 0.74), (gx, 0.80), (gx - 0.04, 0.74)]), 0.01)
    cv.glow(fl, '#ff8a2a', 0.04, 0.9)
    cv.over('#ff9a2a', fl)
    cv.over('#fff0b0', blur(poly([(gx - 0.012, 0.52), (gx + 0.012, 0.52), (gx, 0.66)]), 0.006))
    K.puff(cv, gx, 0.80, 0.08, 5, col='#f4f0e8', drift=(0.05, 0.0), a=0.8)
    rocket_v2(cv, gx, 0.52, 0.30)


@wonder(AT, 'desert', national=True, tod='noon', people='none', splash=missile_splash, horizon=0.60, ground='#f2eee4')
def hz_missile_test_range(cv):
    K.mountains(cv, 0.61, '#8a8aa0', n=5, height=0.10, snow=False)
    cv.over(vgrad('#fbfaf6', '#d8d2c4', 0.6, 1.0), band(0.61, 1.02))                         # white gypsum dunes
    for y in (0.70, 0.80, 0.92):
        cv.over('#c8c0b0', blur(line([(XL, y), (0.3, y - 0.02), (0.7, y + 0.01), (XR, y - 0.01)], 0.006), 0.006) * 0.6)
    S(cv, poly([(0.06, 0.84), (0.10, 0.74), (0.34, 0.74), (0.38, 0.84)]), vgrad('#c8c4b8', '#8a8478', 0.74, 0.84), bv=0.008, gl=0.3, sh=0.4)   # blockhouse
    D(cv, rect(0.14, 0.77, 0.20, 0.79), '#2a2a2e')
    K.dish(cv, 0.24, 0.74, 0.18, ang=-30)                                                    # tracking dish
    thin(cv, line([(0.50, 0.88), (0.86, 0.30)], mw(0.022, 0.009)), '#6a6e74', sh=0.3)        # launch rail
    thin(cv, lines([((0.62, 0.69), (0.62, 0.88)), ((0.74, 0.50), (0.74, 0.88))], mw(0.016, 0.006)), '#6a6e74', sh=0.3)
    rocket_v2(cv, 0.566, 0.70, 0.50, ang=-32)


def astro_splash(cv):
    for x in (1.06, 1.16):                                                                   # trainees with rock hammers on the rim
        figure(cv, x, 0.86, 0.26, d=-1, pose='hold', coat='#6a7a4a', legs='#4a4a3a', hat='cap', hatc='#c8a060')
    figure(cv, -0.12, 0.86, 0.28, d=1, pose='point', coat='#a86a3a', legs='#3a3a3a', hat='hair', hatc='#2a1a10')


@wonder(AT, 'desert', national=True, tod='day', people='none', splash=astro_splash, horizon=0.42, ground='#c8844a')
def hz_astrogeology_centre(cv):
    cv.over('#cfe0ea', band(-1, 0.42) * 0.4)                                                 # pale sky
    K.mountains(cv, 0.43, '#5a6a50', n=3, height=0.12, snow=False)                          # pine-dark volcanic peaks
    w = 0.95 if WIDE else 0.62
    S(cv, ell(0.50, 0.56, w, 0.12), vgrad('#d8945a', '#a85a2a', 0.44, 0.68), bv=0.02, gl=0.2, sh=0.2, ol=0.4)   # the crater bowl, raised rim
    cv.over(vgrad('#8a4a24', '#c87a44', 0.50, 0.66), ell(0.50, 0.57, w * 0.86, 0.08))
    cv.over('#7a3e1e', lines([((0.5 - w * 0.6, 0.55 + k * 0.015), (0.5 + w * 0.6, 0.55 + k * 0.015)) for k in range(3)], mw(0.005, 0.002)) * ell(0.5, 0.57, w * 0.86, 0.08) * 0.5)
    S(cv, poly([(0.06, 0.94), (0.10, 0.80), (0.22, 0.76), (0.34, 0.82), (0.36, 0.94)]), vgrad('#4a4448', '#1e1a1e', 0.76, 0.94), bv=0.02, gl=0.4, sh=0.4)   # dark volcanic rock
    cv.img = np.clip(cv.img * (1 - 0.25 * noise(cv.rng, 60, 1)[..., None] * poly([(0.06, 0.94), (0.10, 0.80), (0.22, 0.76), (0.34, 0.82), (0.36, 0.94)])[..., None]), 0, 1)
    P = figure(cv, 0.64, 0.98, 0.56, d=-1, pose='work', coat='#d8d4c8', legs='#5a5a52', hat='cap', hatc='#e8e4d8')   # geologist with a backpack
    hx, hy = P['n']
    S(cv, rrect(hx + 0.03, hy - 0.02, hx + 0.13, hy + 0.16, 0.02), '#8a8a80', bv=0.01, gl=0.4, sh=0.3)
    thin(cv, line([(hx + 0.08, hy - 0.02), (hx + 0.08, hy - 0.10)], mw(0.008, 0.003)), '#5a5a52', sh=0.1)
    ax, ay = P['a1'][1]
    thin(cv, line([(ax, ay), (ax - 0.08, ay + 0.03)], mw(0.012, 0.005)), '#7a5030', sh=0.2)   # rock hammer
    S(cv, rect(ax - 0.10, ay + 0.01, ax - 0.06, ay + 0.05), '#5a5e66', bv=0.004, gl=0.7, sh=0.2)


def ballot_splash(cv):
    S(cv, rect(XL, 0.70, -0.02, 0.76), '#5a3a1e', bv=0.008, gl=0.3, sh=0.4)                 # long table, members sorting ballots
    for x in (-0.20, -0.08):
        figure(cv, x, 0.96, 0.38, d=1, pose='hold', coat='#2a2a34', legs='#2a2a30', hat='hair', hatc='#3a2a1a')
    for x in (-0.22, -0.14, -0.06):
        S(cv, rect(x - 0.025, 0.67, x + 0.025, 0.70), '#f4f0e0', bv=0.003, gl=0.3, sh=0.2)
    S(cv, rect(1.03, 0.14, XR - 0.02, 0.44), '#2a3a2e', bv=0.01, gl=0.3, sh=0.4)             # blackboard of quotas and transfers
    cv.over('#e8e8e0', lines([((1.06, y), (1.06 + 0.04 + 0.08 * ((y * 31) % 1), y)) for y in np.arange(0.18, 0.42, 0.035)] +
                             [((1.20, 0.20), (1.20, 0.40))], mw(0.006, 0.0025)) * 0.8)
    S(cv, rect(1.03, 0.50, XR - 0.02, 0.86), '#7a5a3a', bv=0.008, gl=0.3, sh=0.4)            # pigeonholes
    for r_ in range(5):
        for c in range(3):
            D(cv, rect(1.05 + c * 0.055, 0.53 + r_ * 0.065, 1.095 + c * 0.055, 0.58 + r_ * 0.065), '#2a1a10', depth=-1)
            if (r_ + c) % 2:
                cv.over('#f4f0e0', rect(1.055 + c * 0.055, 0.56 + r_ * 0.065, 1.09 + c * 0.055, 0.58 + r_ * 0.065))


@wonder(AT, 'interior', national=True, people='none', splash=ballot_splash)
def hz_electoral_reform_society(cv):
    room(cv, '#6a4a2e', '#3a2a1a', fy=0.70, light=0.15)                                      # Victorian panelling
    for x in np.arange(XL, XR, 0.16):
        D(cv, rect(x + 0.02, 0.08, x + 0.14, 0.40), '#7a5838', depth=-1)
        D(cv, rect(x + 0.02, 0.46, x + 0.14, 0.66), '#7a5838', depth=-1)
    S(cv, union(rect(0.20, 0.56, 0.80, 0.92), poly([(0.20, 0.56), (0.28, 0.48), (0.88, 0.48), (0.80, 0.56)]), poly([(0.80, 0.56), (0.88, 0.48), (0.88, 0.84), (0.80, 0.92)])),
      vgrad('#a8743c', '#5a3a1e', 0.48, 0.92), bv=0.014, gl=0.4, sh=0.5)                     # wooden ballot box
    S(cv, poly([(0.20, 0.56), (0.28, 0.48), (0.88, 0.48), (0.80, 0.56)]), '#b8844a', bv=0.008, gl=0.5, sh=0.1)
    D(cv, poly([(0.42, 0.53), (0.46, 0.505), (0.70, 0.505), (0.66, 0.53)]), '#1a0e06', depth=-1)   # the slot
    D(cv, rect(0.44, 0.66, 0.56, 0.70), BRASS, gl=0.8)
    bx, by = 0.56, 0.28                                                                      # a paper ballot dropping in
    bal = rot(rect(bx - 0.17, by - 0.20, bx + 0.17, by + 0.20), -12, bx, by)
    S(cv, bal, '#f8f6ee', bv=0.006, gl=0.3, sh=0.4)
    for k in range(3):                                                                       # three preference boxes, marked one, two, three strokes
        yy = by - 0.11 + k * 0.10
        box = rot(rect(bx + 0.05, yy - 0.035, bx + 0.12, yy + 0.035), -12, bx, by)
        D(cv, np.clip(box - rot(rect(bx + 0.058, yy - 0.027, bx + 0.112, yy + 0.027), -12, bx, by), 0, 1), '#1a1a1a', ol=0.0)
        cv.over('#1a1a1a', rot(lines([((bx - 0.13, yy), (bx + 0.02, yy))], mw(0.007, 0.003)), -12, bx, by) * 0.4)
        segs = [((bx + 0.085 + (j - k / 2) * 0.014, yy - 0.022), (bx + 0.085 + (j - k / 2) * 0.014, yy + 0.022)) for j in range(k + 1)]
        cv.over('#1a3aa8', rot(lines(segs, mw(0.008, 0.003)), -12, bx, by))


# ===================================================================================== ordinary buildings
@building(AT, 'town', tod='dusk')
def hz_googie_coffee_shop(cv):
    S(cv, rect(0.08, 0.58, 0.80, 0.88), vgrad('#f4ece0', '#c8b8a0', 0.58, 0.88), bv=0.01, gl=0.3, sh=0.4)
    win = rect(0.12, 0.62, 0.76, 0.82)
    cv.over(vgrad('#fff0c0', '#f0b060', 0.62, 0.82), win)
    cv.glow(win, '#ffc060', 0.03, 0.5)
    cv.over('#c8b8a0', lines([((x, 0.62), (x, 0.82)) for x in (0.28, 0.44, 0.60)], mw(0.008, 0.003)))
    S(cv, poly([(0.02, 0.60), (0.40, 0.50), (0.90, 0.24), (0.92, 0.30), (0.46, 0.60)]), vgrad('#3ac8c0', '#1a7a7a', 0.24, 0.6), bv=0.012, gl=0.5, sh=0.4)   # upswept roof
    S(cv, poly([(0.02, 0.60), (0.46, 0.60), (0.40, 0.56)]), '#e84a6a', bv=0.006, gl=0.5, sh=0.2)
    thin(cv, line([(0.86, 0.90), (0.86, 0.30)], mw(0.016, 0.006)), '#c8ccd2', sh=0.3)       # sign pole
    sx, sy = 0.80, 0.18
    m = star(sx, sy, 0.13, 8, 0.35)
    cv.glow(m, '#ff4aa8', 0.05, 0.9)
    S(cv, m, '#ff8ac8', bv=0.006, gl=0.7, sh=0.2)
    cv.add('#fff0ff', star(sx, sy, 0.06, 8, 0.4))
    for x in (0.18, 0.34, 0.52):                                                             # bar stools seen through the glass
        S(cv, ell(x, 0.78, 0.025, 0.01), '#e84a6a', bv=0.003, gl=0.6, sh=0.1, ol=0.3)
    S(cv, rect(XL, 0.88, XR, 0.90), '#6a6660', bv=0.003, sh=0.2)


@building(AT, 'underwater')
def hz_underwater_habitat(cv):
    cv.over(vgrad('#c8b88a', '#7a6a4a', 0.86, 1.0), band(0.86, 1.02))
    cx, cy = 0.50, 0.50                                                                      # the yellow star-shaped house, seen from above at a slant
    for a in range(5):
        ang = math.radians(90 + a * 72)
        x, y = cx + 0.30 * math.cos(ang), cy + 0.14 * math.sin(ang)
        thin(cv, line([(x, y + 0.02), (x, 0.86)], mw(0.016, 0.006)), '#5a5e66', sh=0.2)
    pts = []
    for k in range(10):
        ang = math.radians(-90 + k * 36)
        r = 0.36 if k % 2 == 0 else 0.15
        pts.append((cx + r * math.cos(ang), cy + r * 0.42 * math.sin(ang)))
    S(cv, poly(pts), vgrad('#ffe85a', '#c89a10', cy - 0.12, cy + 0.12), bv=0.03, gl=0.6, sh=0.45)
    cv.over('#c89010', poly(pts) * band(cy + 0.02, 9) * 0.5)
    S(cv, ell(cx, cy - 0.04, 0.10, 0.06), '#f2d040', bv=0.02, gl=0.7, sh=0.2)
    for k in range(0, 10, 2):
        ang = math.radians(-90 + k * 36)
        D(cv, ell(cx + 0.22 * math.cos(ang), cy + 0.09 * math.sin(ang) + 0.01, 0.018), '#ffe8a0', gl=0.9)
    cv.add('#d8f8ff', blur(poly([(0.30, 0.0), (0.50, 0.0), (0.70, 0.5), (0.40, 0.5)]), 0.05) * 0.18)
    for x, y, d in ((0.18, 0.80, 1), (0.84, 0.24, -1)):                                      # divers
        S(cv, rrect(x - 0.06, y - 0.02, x + 0.06, y + 0.02, 0.02), '#2a2a30', bv=0.008, gl=0.4, sh=0.2)
        S(cv, rrect(x - 0.03, y - 0.045, x + 0.04, y - 0.02, 0.01), '#e8e8e4', bv=0.004, gl=0.8, sh=0.1)
        S(cv, ell(x + d * 0.08, y, 0.022), '#2a2a30', bv=0.006, gl=0.4, sh=0.1)
        S(cv, poly([(x - d * 0.06, y), (x - d * 0.13, y - 0.03), (x - d * 0.13, y + 0.03)]), '#e8c020', bv=0.003, sh=0.1)
    for x, y in ((0.76, 0.76), (0.70, 0.82), (0.24, 0.20), (0.30, 0.26)):
        fish(cv, x, y, 0.07, col='#e8a040')


@building(AT, 'workshop')
def hz_tree_ring_laboratory(cv):
    cx, cy, r = 0.46, 0.52, 0.36                                                             # the polished trunk section
    S(cv, ell(cx, cy, r, r * 0.92), '#5a3a20', bv=0.02, gl=0.3, sh=0.5)
    D(cv, ell(cx, cy, r * 0.94, r * 0.86), '#e0b878', gl=0.5)
    for i, k in enumerate(np.linspace(0.06, 0.90, 22)):
        rr = r * k * (1 + 0.03 * math.sin(i * 1.7))
        cv.over('#8a5a2a', ring(cx + 0.01 * k, cy, rr, rr * 0.92, mw(0.006, 0.0025) * (1.6 if i % 5 == 0 else 1.0)) * (0.8 if i % 5 else 1.0))
    cv.over('#4a2a10', ell(cx + 0.01, cy, 0.015) * 0.8)
    for a in (40, 160):                                                                      # pin markers
        x, y = cx + r * 0.6 * math.cos(math.radians(a)), cy + r * 0.55 * math.sin(math.radians(a))
        S(cv, ell(x, y, 0.016), '#e83a3a', bv=0.004, gl=0.8, sh=0.3)
    gx, gy, gr = 0.66, 0.40, 0.14                                                            # magnifying glass
    cv.add('#ffffff', ell(gx, gy, gr) * 0.12)
    S(cv, line([(gx + gr * 0.7, gy + gr * 0.7), (0.94, 0.90)], 0.045), '#3a2a20', bv=0.012, gl=0.5, sh=0.4)
    S(cv, ring(gx, gy, gr, gr, mw(0.026, 0.01)), BRASS, bv=0.008, gl=0.8, sh=0.35)


@building(AT, 'country', tod='night')
def hz_lidar_station(cv):
    m = poly([(0.495, 0.0), (0.505, 0.0), (0.51, 0.52), (0.49, 0.52)])                       # green laser straight up
    cv.glow(m, '#3aff5a', 0.03, 0.9)
    cv.add('#c8ffc8', m)
    S(cv, rect(0.22, 0.66, 0.78, 0.86), vgrad('#f4f4f0', '#a8acb4', 0.66, 0.86), bv=0.01, gl=0.4, sh=0.4)   # small observatory
    dome = ell(0.50, 0.66, 0.26, 0.17) * band(-9, 0.66)
    slot = rect(0.46, 0.40, 0.54, 0.66)
    S(cv, np.clip(dome - slot, 0, 1), vgrad('#ffffff', '#9aa0a8', 0.49, 0.66), bv=0.02, gl=0.7, sh=0.35)
    D(cv, slot * dome, '#0a1020', depth=-1)
    S(cv, rect(0.47, 0.50, 0.53, 0.64), '#3a3e44', bv=0.004, gl=0.6, sh=0.1)
    cv.glow(ell(0.50, 0.52, 0.02), '#3aff5a', 0.04, 1.0)
    D(cv, rect(0.44, 0.76, 0.56, 0.86), '#2a2e34', depth=-1)
    cv.add('#ffd88a', rect(0.30, 0.74, 0.38, 0.80) * 0.8)


@building(AT, 'steppe', tod='day', horizon=0.40)
def hz_seismic_monitoring_array(cv):
    for x, y, s_ in ((0.12, 0.46, 0.06), (0.36, 0.44, 0.05), (0.62, 0.45, 0.055), (0.86, 0.47, 0.06)):   # vault huts across open ground
        S(cv, rect(x - s_, y - s_ * 0.8, x + s_, y), '#d8d4c8', bv=0.006, gl=0.3, sh=0.4)
        S(cv, rect(x - s_ * 1.1, y - s_ * 0.95, x + s_ * 1.1, y - s_ * 0.8), '#8a8a84', bv=0.003, sh=0.2)
        thin(cv, line([(x + s_ * 0.6, y - s_ * 0.9), (x + s_ * 0.6, y - s_ * 2.0)], mw(0.006, 0.0025)), '#5a5a5a', sh=0.1)
    S(cv, rect(0.06, 0.62, 0.94, 0.66), '#5a5e66', bv=0.004, gl=0.5, sh=0.4)                 # the seismograph frame
    S(cv, rect(0.08, 0.66, 0.12, 0.96), '#5a5e66', bv=0.004, sh=0.3)
    S(cv, rect(0.88, 0.66, 0.92, 0.96), '#5a5e66', bv=0.004, sh=0.3)
    drum = rect(0.14, 0.66, 0.86, 0.94)
    S(cv, drum, '#d8d4c8', bv=0.004, gl=0, sh=0.3)
    cv.over(vgrad('#a8a498', '#fcfaf2', 0.66, 0.80), drum * band(0.66, 0.80))
    cv.over(vgrad('#fcfaf2', '#9a968a', 0.80, 0.94), drum * band(0.80, 0.94))
    rng = cv.rng
    xs = np.linspace(0.15, 0.85, 90)
    ys = [0.80 + (0.08 * math.exp(-((x - 0.55) / 0.08) ** 2) + 0.006) * math.sin(i * 1.9) * (1 if rng.random() > 0.2 else 0.5) for i, x in enumerate(xs)]
    cv.over('#1a1a3a', line(list(zip(xs, ys)), mw(0.008, 0.003)))
    S(cv, poly([(0.62, 0.62), (0.66, 0.62), (0.60, 0.78), (0.58, 0.78)]), '#8a8e94', bv=0.004, gl=0.6, sh=0.2)   # the pen arm


@building(AT, 'lab')
def hz_water_quality_laboratory(cv):
    S(cv, rect(0.10, 0.14, 0.90, 0.62), vgrad('#e8e8e2', '#a8a8a0', 0.14, 0.62), bv=0.015, gl=0.4, sh=0.45)   # gas chromatograph
    D(cv, rect(0.14, 0.18, 0.46, 0.42), '#3a3e44', depth=-1)
    D(cv, ell(0.30, 0.30, 0.08), '#5a5e66', gl=0.6)
    S(cv, rect(0.52, 0.18, 0.86, 0.44), '#f8f8f2', bv=0.004, gl=0.3, sh=0.2)                 # paper chart of sharp peaks
    pk = [(0.54, 0.42)]
    for x, h in ((0.58, 0.06), (0.62, 0.20), (0.67, 0.10), (0.72, 0.22), (0.77, 0.04), (0.81, 0.15)):
        pk += [(x - 0.01, 0.42), (x, 0.42 - h), (x + 0.01, 0.42)]
    pk.append((0.85, 0.42))
    cv.over('#c82a2a', line(pk, mw(0.008, 0.003)))
    for x in (0.18, 0.26, 0.34):
        glowdot(cv, x, 0.52, 0.008, '#3aff6a', 0.8)
    S(cv, rect(0.02, 0.86, 0.98, 0.92), '#4a5a6a', bv=0.006, gl=0.4, sh=0.4)                 # bench
    for i, x in enumerate(np.arange(0.12, 0.92, 0.135)):                                     # row of water sample bottles
        m = union(rrect(x - 0.05, 0.66, x + 0.05, 0.86, 0.02), rect(x - 0.02, 0.62, x + 0.02, 0.67))
        cv.over(('#cfe8f4', '#d8ecd0', '#e4e0c8', '#cfe0f0', '#d0e8e0', '#e8e4d0')[i % 6], m * 0.8)
        S(cv, np.clip(m - rrect(x - 0.04, 0.68, x + 0.04, 0.85, 0.015), 0, 1), '#f0f8fa', bv=0.003, gl=0.9, sh=0.2, ol=0.45)
        S(cv, rect(x - 0.025, 0.60, x + 0.025, 0.63), '#2a5aa8', bv=0.003, gl=0.6, sh=0.1)
        cv.add('#ffffff', line([(x - 0.03, 0.69), (x - 0.03, 0.83)], mw(0.006, 0.002)) * 0.6)


@building(AT, 'interior')
def hz_mission_control_centre(cv):
    room(cv, '#2a3040', '#1a1e28', fy=0.52, light=0.05)
    m = screen(cv, 0.06, 0.06, 0.94, 0.46, scr='#0a2a3a')                                   # big wall map
    cv.over('#4a9a6a', ndi.gaussian_filter((noise(cv.rng, 3, 2) > 0.62).astype(np.float32), 1.0) * m)
    cv.over('#3a6a8a', lines([((x, 0.07), (x, 0.45)) for x in np.arange(0.12, 0.94, 0.08)] + [((0.07, y), (0.93, y)) for y in (0.16, 0.26, 0.36)], mw(0.003, 0.0012)) * m * 0.6)
    pts = [(0.08 + 0.84 * t, 0.26 - 0.12 * math.sin(2 * math.pi * t)) for t in np.linspace(0, 1, 60)]
    glowline(cv, pts, mw(0.012, 0.005), '#ffd040')
    glowdot(cv, pts[40][0], pts[40][1], 0.014, '#ffffff')
    for r_, (y, w) in enumerate(((0.62, 0.74), (0.76, 0.86), (0.92, 0.98))):                 # tiered rows of grey consoles
        S(cv, rect(0.5 - w / 2, y - 0.05, 0.5 + w / 2, y + 0.04), vgrad('#a8acb4', '#5a5e66', y - 0.05, y + 0.04), bv=0.008, gl=0.4, sh=0.45)
        for x in np.arange(0.5 - w / 2 + 0.05, 0.5 + w / 2 - 0.03, 0.10):
            D(cv, rect(x - 0.03, y - 0.045, x + 0.03, y - 0.01), '#1a3a4a', gl=0.8)
            cv.add('#5ae0ff', rect(x - 0.025, y - 0.04, x + 0.025, y - 0.015) * 0.5)


@building(AT, 'coast', tod='day')
def hz_fibreglass_boatyard(cv):
    S(cv, poly([(-0.02, 0.26), (0.50, 0.10), (1.02, 0.26), (1.02, 0.30), (-0.02, 0.30)]), '#8a6a4a', bv=0.01, gl=0.3, sh=0.4)   # open shed roof
    for x in (0.04, 0.96):
        S(cv, rect(x - 0.02, 0.28, x + 0.02, 0.92), '#6a4a2a', bv=0.004, sh=0.3)
    cv.over('#3a3e44', rect(0.06, 0.30, 0.94, 0.90) * 0.25)
    cv.over(vgrad('#9a9488', '#6a645a', 0.88, 1.0), band(0.90, 1.02))
    for x in (0.34, 0.62, 0.86):                                                             # trestles
        thin(cv, lines([((x - 0.04, 0.92), (x, 0.80)), ((x + 0.04, 0.92), (x, 0.80))], mw(0.012, 0.005)), '#6a4a2a', sh=0.2)
    hull = poly([(0.22, 0.80), (0.22, 0.60), (0.30, 0.52), (0.62, 0.48), (0.82, 0.50), (0.94, 0.58), (0.98, 0.70), (0.96, 0.80)])   # white hull upside down: keel up, transom left, bow right
    S(cv, hull, vgrad('#ffffff', '#a8b0b8', 0.48, 0.80), bv=0.035, gl=0.85, sh=0.5)
    cv.over('#9aa4ae', line([(0.22, 0.76), (0.96, 0.76)], mw(0.008, 0.003)) * 0.8)           # sheer line
    cv.over('#c8d0d8', line(bez3((0.30, 0.53), (0.50, 0.49), (0.80, 0.49), (0.96, 0.64), n=20), mw(0.006, 0.0025)) * 0.8)
    S(cv, rect(0.20, 0.79, 0.98, 0.82), '#2a5aa8', bv=0.004, gl=0.5, sh=0.3)                 # rubbing strake
    P = figure(cv, 0.14, 0.94, 0.44, d=1, pose='hold', coat='#4a6aa8', legs='#2a3a5a', hat='cap', hatc='#e8c040')   # worker rolling resin
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + 0.08, hy - 0.06)], mw(0.012, 0.005)), '#8a5a2a', sh=0.1)
    S(cv, rrect(hx + 0.06, hy - 0.09, hx + 0.10, hy - 0.03, 0.01), '#e8c870', bv=0.004, gl=0.5, sh=0.2)
    cv.over('#e8c870', ell(0.30, 0.62, 0.05, 0.08) * hull * 0.45)
    S(cv, union(rect(0.04, 0.80, 0.12, 0.92), ell(0.08, 0.80, 0.04, 0.012)), '#c86a2a', bv=0.006, gl=0.5, sh=0.3)   # resin drum


@building(AT, 'desert', tod='day', horizon=0.46)
def hz_combat_training_centre(cv):
    K.mountains(cv, 0.47, '#a8886a', n=4, height=0.12, snow=False)
    for x, y, w, h in ((0.14, 0.62, 0.16, 0.12), (0.34, 0.60, 0.14, 0.10), (0.56, 0.63, 0.18, 0.13), (0.80, 0.61, 0.14, 0.11)):   # mock village of blank block houses
        S(cv, rect(x - w / 2, y - h, x + w / 2, y), vgrad('#e4d4b4', '#b8a482', y - h, y), bv=0.008, gl=0.3, sh=0.45)
        D(cv, rect(x - w * 0.12, y - h * 0.55, x + w * 0.12, y), '#3a3028', depth=-1)
        D(cv, rect(x + w * 0.22, y - h * 0.75, x + w * 0.38, y - h * 0.5), '#3a3028', depth=-1)
    K.puff(cv, 0.30, 0.88, 0.10, 6, col='#d8c098', drift=(-0.06, -0.02), a=0.75)             # dust behind the tank
    tank_(cv, 0.56, 0.90, 0.46, d=1)
    K.puff(cv, 0.70, 0.44, 0.07, 5, col='#d8c098', drift=(0.05, 0.02), a=0.45)
    helicopter(cv, 0.70, 0.26, 0.34, body='#5a6448', d=-1)


@building(AT, 'forest', tod='day', horizon=0.70)
def hz_smokejumper_base(cv):
    sm = union(*[ell(0.78 + 0.03 * k, 0.60 - k * 0.10, 0.05 + k * 0.02, 0.06 + k * 0.01, soft=3) for k in range(7)])   # column of smoke
    cv.over('#8a847a', sm * 0.75)
    cv.add('#ff9a3a', blur(ell(0.78, 0.70, 0.06, 0.02), 0.02) * 0.8)
    for x in np.arange(-0.05, 1.1, 0.07):
        K.tree(cv, x, 0.96 + 0.02 * math.sin(x * 20), 0.22, kind='pine', leaf='#2a5a2c')
    cx, cy = 0.40, 0.20                                                                      # the round canopy
    can = ell(cx, cy, 0.24, 0.14) * band(-9, cy + 0.02)
    S(cv, can, '#f08a2a', bv=0.02, gl=0.5, sh=0.3)
    cv.over('#f4f4f0', union(*[poly([(cx, cy - 0.14), (cx + 0.24 * math.cos(math.radians(a)), cy + 0.02), (cx + 0.24 * math.cos(math.radians(a + 25)), cy + 0.02)]) for a in (200, 250, 300)]) * can * 0.9)
    fx, fy = 0.44, 0.62
    thin(cv, lines([((cx - 0.22, cy + 0.02), (fx - 0.02, fy - 0.14)), ((cx + 0.22, cy + 0.02), (fx + 0.02, fy - 0.14)), ((cx, cy + 0.02), (fx, fy - 0.14))], mw(0.006, 0.0025)), '#e8e8e4', sh=0, ol=0.2)
    P = dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.06, 0.24), (0.10, 0.02)], l2=[(-0.06, 0.24), (-0.08, 0.0)],
             a1=[(0.10, 0.82), (0.06, 0.98)], a2=[(-0.10, 0.82), (-0.06, 0.98)])
    figure(cv, fx, fy + 0.18, 0.34, d=1, pose=P, coat='#e8d8a8', legs='#d8c898', hat='helmet', hatc='#3a3e44', wang=80)   # padded suit, caged helmet
    cv.over('#2a2a2e', lines([((fx - 0.03, fy - 0.12 + k * 0.012), (fx + 0.03, fy - 0.12 + k * 0.012)) for k in range(3)], mw(0.004, 0.0015)))


@building(AT, 'interior')
def hz_smart_card_works(cv):
    room(cv, '#c8ccd4', '#6a707a', fy=0.66, light=0.15)
    S(cv, rect(XL, 0.70, XR, 0.80), '#3a3e44', bv=0.008, gl=0.4, sh=0.4)                    # production belt
    for x in np.arange(0.0, 1.05, 0.06):
        D(cv, ell(x, 0.80, 0.02), '#5a5e66', gl=0.5)
    for i, a in enumerate((-30, -18, -6, 6)):                                                # a fan of identical cards
        card = rot(rrect(0.42, 0.40, 0.86, 0.68, 0.03), a, 0.72, 0.76)
        S(cv, card, vgrad('#4a8ae8', '#1a4ab0', 0.40, 0.68), bv=0.01, gl=0.6, sh=0.35)
    cx, cy = 0.40, 0.40                                                                      # the big card in front
    S(cv, rrect(cx - 0.32, cy - 0.20, cx + 0.32, cy + 0.20, 0.04), vgrad('#5a9af0', '#1a4ab0', cy - 0.2, cy + 0.2), bv=0.015, gl=0.7, sh=0.45)
    cv.add('#ffffff', poly([(cx - 0.30, cy - 0.18), (cx - 0.10, cy - 0.18), (cx - 0.24, cy + 0.18), (cx - 0.30, cy + 0.18)]) * 0.12)
    px, py = cx - 0.16, cy - 0.02                                                            # gold eight-pad chip contact
    S(cv, rrect(px - 0.08, py - 0.065, px + 0.08, py + 0.065, 0.015), rgrad(px - 0.03, py - 0.03, 0.12, '#fff0a0', '#a87a10'), bv=0.01, gl=0.9, sh=0.2)
    cv.over('#8a6a10', lines([((px - 0.08, py - 0.022), (px - 0.02, py - 0.022)), ((px + 0.02, py - 0.022), (px + 0.08, py - 0.022)),
                              ((px - 0.08, py + 0.022), (px - 0.02, py + 0.022)), ((px + 0.02, py + 0.022), (px + 0.08, py + 0.022)),
                              ((px - 0.02, py - 0.065), (px - 0.02, py + 0.065)), ((px + 0.02, py - 0.065), (px + 0.02, py + 0.065))], mw(0.007, 0.003)))
    cv.over('#e8eef8', lines([((cx + 0.0, cy + 0.10), (cx + 0.24, cy + 0.10)), ((cx + 0.0, cy + 0.14), (cx + 0.16, cy + 0.14))], mw(0.010, 0.004)) * 0.5)


@building(AT, 'workshop')
def hz_embedded_systems_workshop(cv):
    S(cv, rect(0.06, 0.08, 0.94, 0.92), vgrad('#e8a040', '#a86a20', 0.08, 0.92), bv=0.02, gl=0.4, sh=0.45)   # the machine, panel open
    D(cv, rect(0.14, 0.18, 0.86, 0.84), '#2a2e34', depth=-1)
    S(cv, poly([(0.86, 0.18), (0.98, 0.10), (0.98, 0.92), (0.86, 0.84)]), '#c88a30', bv=0.01, gl=0.4, sh=0.3)   # door swung open
    for i, (y, c) in enumerate(((0.26, '#e83a3a'), (0.32, '#2a2a2a'), (0.38, '#3a8ae8'), (0.70, '#e8c020'), (0.76, '#3ab04a'))):   # wiring
        cv.over(c, line([(0.16, y), (0.30, y), (0.36, 0.50 + i * 0.02)], mw(0.012, 0.005)))
    bx0, by0, bx1, by1 = 0.36, 0.32, 0.80, 0.70                                               # small green circuit board
    S(cv, rect(bx0, by0, bx1, by1), '#2a8a4a', bv=0.008, gl=0.5, sh=0.4)
    cv.over('#c8e080', lines([((bx0 + 0.03, y), (bx1 - 0.03, y)) for y in np.arange(by0 + 0.04, by1, 0.05)] +
                           [((x, by0 + 0.03), (x, by1 - 0.03)) for x in (bx0 + 0.06, bx1 - 0.06)], mw(0.005, 0.002)) * 0.6)
    S(cv, rect(0.50, 0.42, 0.66, 0.58), '#16181c', bv=0.008, gl=0.6, sh=0.3)                # the single black chip
    for k in range(5):
        D(cv, rect(0.515 + k * 0.03, 0.40, 0.525 + k * 0.03, 0.42), '#c8ccd2')
        D(cv, rect(0.515 + k * 0.03, 0.58, 0.525 + k * 0.03, 0.60), '#c8ccd2')
    glowdot(cv, 0.42, 0.38, 0.012, '#ff3a2a')
    glowdot(cv, 0.42, 0.64, 0.012, '#3aff6a')


@building(AT, 'interior')
def hz_planetary_mapping_office(cv):
    room(cv, '#b8b4a8', '#6a6458', fy=0.80, light=0.1)
    S(cv, poly([(0.02, 0.86), (0.98, 0.86), (0.88, 0.36), (0.12, 0.36)]), '#e8e2d0', bv=0.012, gl=0.3, sh=0.5)   # drafting table, tilted
    cx, cy = 0.50, 0.62                                                                      # coloured geological map of the Moon
    m = ell(cx, cy, 0.28, 0.20)
    S(cv, m, '#b8b8b0', bv=0.006, gl=0.2, sh=0.2)
    n1 = noise(cv.rng, 8, 2)
    for t, c in ((0.45, '#e86a5a'), (0.52, '#5a9ae8'), (0.58, '#e8c85a'), (0.64, '#7ac86a')):
        cv.over(c, (n1 > t).astype(np.float32) * m * 0.75)
    for x, y, r in ((0.40, 0.56, 0.05), (0.58, 0.68, 0.035), (0.62, 0.54, 0.03), (0.44, 0.72, 0.025)):
        cv.over('#1a1a2a', ring(x, y, r, r * 0.75, mw(0.007, 0.003)))
    D(cv, ring(cx, cy, 0.28, 0.20, mw(0.008, 0.003)), '#2a2a2a', ol=0.1)
    thin(cv, line([(0.92, 0.10), (0.78, 0.06), (0.66, 0.20)], mw(0.016, 0.006)), '#3a5a8a', sh=0.3)   # the lamp
    S(cv, poly([(0.58, 0.18), (0.72, 0.18), (0.76, 0.30), (0.54, 0.30)]), '#3a5a8a', bv=0.008, gl=0.6, sh=0.3)
    cv.add('#fff4c8', blur(poly([(0.56, 0.30), (0.74, 0.30), (0.86, 0.80), (0.20, 0.80)]), 0.04) * 0.25)
    thin(cv, line([(0.14, 0.80), (0.30, 0.66)], mw(0.012, 0.005)), '#e8c040', sh=0.2)         # pencil


@building(AT, 'city', tod='day')
def hz_mural_arts_centre(cv):
    x0, x1, top, base = 0.10, 0.84, 0.12, 0.90                                               # the blank brick side wall
    S(cv, rect(x0, top, x1, base), vgrad('#b0604a', '#7a3a2a', top, base), bv=0.01, gl=0.2, sh=0.45)
    cv.over('#5a2a1a', lines([((x0, y), (x1, y)) for y in np.arange(top + 0.02, base, 0.024)], mw(0.004, 0.0015)) * 0.35)
    S(cv, poly([(x0 - 0.02, top + 0.01), (x0 + 0.12, top - 0.06), (x1 - 0.12, top - 0.06), (x1 + 0.02, top + 0.01)]), '#4a4a50', bv=0.008, sh=0.3)
    mur = rect(x0 + 0.02, top + 0.06, x0 + 0.48, base - 0.14)                                 # the mural, half done
    cv.over(vgrad('#3ab0e8', '#f8d040', top, base), mur)
    S(cv, ell(0.30, 0.40, 0.10), '#ffd040', bv=0.01, gl=0.6, sh=0.1, ol=0.3)
    cv.over('#e84a6a', poly([(x0 + 0.02, 0.76), (0.22, 0.56), (0.34, 0.66), (0.50, 0.50), (x0 + 0.48, 0.60), (x0 + 0.48, base - 0.14), (x0 + 0.02, base - 0.14)]) * mur)
    cv.over('#3a9a4a', poly([(x0 + 0.02, 0.80), (0.30, 0.68), (0.58, 0.76), (0.58, base - 0.14), (x0 + 0.02, base - 0.14)]) * mur)
    cv.over('#f4f0e0', line([(0.60, 0.40), (0.74, 0.30), (0.78, 0.50)], mw(0.008, 0.003)) * 0.7)   # chalk outline of the rest
    for y in (0.48, 0.74):                                                                   # scaffolding
        S(cv, rect(0.04, y - 0.015, 0.96, y + 0.015), '#c8a060', bv=0.004, gl=0.3, sh=0.4)
    thin(cv, lines([((x, 0.40), (x, 0.92)) for x in (0.08, 0.36, 0.64, 0.92)], mw(0.012, 0.005)), '#9aa0a8', sh=0.3)
    for x, c in ((0.26, '#e84a6a'), (0.46, '#3ab0e8'), (0.78, '#f8d040')):                   # paint pots
        S(cv, union(rect(x - 0.035, 0.86, x + 0.035, 0.94), ell(x, 0.94, 0.035, 0.01)), '#c8ccd2', bv=0.006, gl=0.6, sh=0.3)
        D(cv, ell(x, 0.86, 0.033, 0.01), c, ol=0.2)


@building(AT, 'lab')
def hz_materials_research_laboratory(cv):
    S(cv, rect(0.04, 0.06, 0.70, 0.46), '#2a3a30', bv=0.01, gl=0.2, sh=0.4)                  # blackboard with a lattice of atoms
    D(cv, rect(0.06, 0.08, 0.68, 0.44), '#22302a')
    for i in range(5):
        for j in range(3):
            x, y = 0.12 + i * 0.12, 0.14 + j * 0.12
            if i < 4:
                cv.over('#e8e8e0', line([(x, y), (x + 0.12, y)], mw(0.006, 0.0025)) * 0.8)
            if j < 2:
                cv.over('#e8e8e0', line([(x, y), (x, y + 0.12)], mw(0.006, 0.0025)) * 0.8)
            cv.over('#f4f4ec', ring(x, y, 0.018, 0.018, mw(0.007, 0.003)))
    S(cv, rect(XL, 0.86, XR, 0.92), '#5a6a7a', bv=0.006, gl=0.4, sh=0.4)
    microscope(cv, 0.84, 0.86, 0.56)
    ix, iy, r = 0.34, 0.68, 0.11                                                              # fat crystal ingot (boule) on a cradle
    boule = union(rect(ix - 0.20, iy - r, ix + 0.16, iy + r), ell(ix + 0.16, iy, 0.08, r), ell(ix - 0.20, iy, 0.03, r))
    S(cv, boule, vgrad('#f4f6fa', '#3a404c', iy - r, iy + r), bv=0.04, gl=0.95, sh=0.5)
    cv.add('#ffffff', line([(ix - 0.18, iy - r * 0.55), (ix + 0.18, iy - r * 0.55)], mw(0.012, 0.005)) * 0.8)
    D(cv, ell(ix - 0.20, iy, 0.028, r * 0.92), '#8a90a0', gl=0.9)
    S(cv, poly([(ix - 0.16, 0.86), (ix - 0.12, iy + r * 0.8), (ix + 0.12, iy + r * 0.8), (ix + 0.16, 0.86)]), '#3a3e44', bv=0.006, gl=0.5, sh=0.3)


def microscope(cv, x, base, s):
    S(cv, rrect(x - s * 0.22, base - s * 0.07, x + s * 0.18, base, s * 0.02), '#2a2e36', bv=0.006, gl=0.5, sh=0.4)   # foot
    S(cv, poly([(x + s * 0.06, base - s * 0.06), (x + s * 0.16, base - s * 0.06), (x + s * 0.16, base - s * 0.70), (x + s * 0.0, base - s * 0.78), (x - s * 0.04, base - s * 0.70), (x + s * 0.06, base - s * 0.62)]),
      '#2a2e36', bv=0.01, gl=0.5, sh=0.4)                                                    # C-arm
    S(cv, rect(x - s * 0.22, base - s * 0.34, x + s * 0.08, base - s * 0.30), '#3a3e46', bv=0.004, gl=0.5, sh=0.2)   # stage
    tube = rot(rrect(x - s * 0.12, base - s * 0.98, x - s * 0.02, base - s * 0.40, s * 0.03), 18, x - s * 0.07, base - s * 0.68)
    S(cv, tube, hgrad('#ffffff', '#8a9098', x - s * 0.14, x), bv=0.01, gl=0.9, sh=0.3)
    S(cv, rect(x - s * 0.10, base - s * 0.44, x - s * 0.04, base - s * 0.36), '#c8ccd2', bv=0.004, gl=0.8, sh=0.2)   # objective


@building(AT, 'country', tod='day', horizon=0.60)
def hz_machinery_ring(cv):
    S(cv, poly([(0.0, 0.30), (0.50, 0.12), (1.0, 0.30), (1.0, 0.34), (0.0, 0.34)]), '#7a5030', bv=0.01, gl=0.3, sh=0.4)   # shared timber machine shed
    cv.over('#4a2e18', lines([((x, 0.14 + abs(x - 0.5) * 0.36), (x, 0.34)) for x in np.arange(0.04, 1.0, 0.06)], mw(0.004, 0.0015)) * 0.4)
    for x in (0.04, 0.50, 0.96):
        S(cv, rect(x - 0.02, 0.32, x + 0.02, 0.90), '#6a4428', bv=0.004, sh=0.3)
    cv.over('#2a2418', rect(0.06, 0.34, 0.94, 0.88) * 0.35)
    cv.over(vgrad('#a89870', '#7a6a4a', 0.88, 1.0), band(0.88, 1.02))
    # red combine harvester (left)
    S(cv, rect(0.08, 0.52, 0.44, 0.78), vgrad('#e84a3a', '#9a2a1a', 0.52, 0.78), bv=0.012, gl=0.5, sh=0.4)
    S(cv, rect(0.28, 0.40, 0.42, 0.52), '#c8e0f0', bv=0.006, gl=0.8, sh=0.3)
    S(cv, rect(0.06, 0.76, 0.24, 0.84), '#c8a030', bv=0.006, gl=0.4, sh=0.3)                # header
    cv.over('#7a5a10', lines([((x, 0.76), (x, 0.84)) for x in np.arange(0.07, 0.24, 0.02)], mw(0.004, 0.0015)) * 0.6)
    S(cv, ell(0.36, 0.82, 0.07), '#1e1e22', bv=0.008, gl=0.3, sh=0.3)
    D(cv, ell(0.36, 0.82, 0.03), '#c8c8c0')
    thin(cv, line([(0.12, 0.54), (0.04, 0.44)], mw(0.016, 0.006)), '#c83a2a', sh=0.2)
    # green tractor (right)
    S(cv, rect(0.56, 0.64, 0.86, 0.76), vgrad('#4ab04a', '#1e6a2a', 0.64, 0.76), bv=0.01, gl=0.5, sh=0.4)
    S(cv, rect(0.74, 0.48, 0.86, 0.64), '#c8e0f0', bv=0.006, gl=0.8, sh=0.3)
    S(cv, rect(0.73, 0.46, 0.87, 0.49), '#2a7a3a', bv=0.004, sh=0.2)
    thin(cv, line([(0.62, 0.64), (0.62, 0.54)], mw(0.012, 0.005)), '#3a3a3a', sh=0.1)
    S(cv, ell(0.80, 0.80, 0.09), '#1e1e22', bv=0.008, gl=0.3, sh=0.3)
    D(cv, ell(0.80, 0.80, 0.04), '#e8c020')
    S(cv, ell(0.60, 0.83, 0.05), '#1e1e22', bv=0.006, gl=0.3, sh=0.3)
    D(cv, ell(0.60, 0.83, 0.02), '#e8c020')


@building(AT, 'workshop')
def hz_laser_welding_line(cv):
    S(cv, rect(XL, 0.84, XR, 0.90), '#3a3e44', bv=0.006, gl=0.3, sh=0.4)                    # the line
    body = poly([(0.10, 0.80), (0.12, 0.66), (0.28, 0.62), (0.38, 0.48), (0.66, 0.48), (0.78, 0.62), (0.92, 0.64), (0.92, 0.80)])   # bare steel car body
    S(cv, body, vgrad('#d8dce2', '#6a707a', 0.48, 0.80), bv=0.02, gl=0.8, sh=0.45)
    D(cv, poly([(0.40, 0.52), (0.50, 0.52), (0.50, 0.62), (0.32, 0.62)]), '#2a2e34', depth=-1)
    D(cv, poly([(0.54, 0.52), (0.64, 0.52), (0.74, 0.62), (0.54, 0.62)]), '#2a2e34', depth=-1)
    for x in (0.26, 0.76):
        D(cv, ell(x, 0.80, 0.07), '#1a1c20', depth=-1)
    robot_arm(cv, (0.06, 0.20), [(0.20, 0.10), (0.36, 0.30), (0.44, 0.62)], w=0.05, col='#e8902a', joint='#3a3e44')   # orange robot arms
    robot_arm(cv, (0.96, 0.22), [(0.84, 0.10), (0.70, 0.30), (0.62, 0.62)], w=0.045, col='#e8902a', joint='#3a3e44')
    sx, sy = 0.52, 0.66                                                                       # the bright point and spray of sparks
    cv.glow(ell(sx, sy, 0.03), '#ffffff', 0.08, 1.0)
    cv.add('#ffffff', star(sx, sy, 0.06, 6, 0.2))
    rng = cv.rng
    segs = []
    for _ in range(24):
        a = math.radians(200 + 140 * rng.random())
        L = 0.06 + 0.14 * rng.random()
        segs.append(((sx, sy), (sx + L * math.cos(a), sy - L * math.sin(a) * -1 + 0.05 * rng.random())))
    cv.add('#ffd060', lines(segs, mw(0.006, 0.0025)) * 0.9)
    cv.over('#ffe8a0', line([(0.40, 0.66), (0.52, 0.66)], mw(0.008, 0.003)) * 0.8)


@building(AT, 'interior')
def hz_desktop_publishing_bureau(cv):
    room(cv, '#c8d4dc', '#8a8070', fy=0.70, light=0.15)
    cv.over(vgrad('#8a6a4a', '#5a4028', 0.72, 1.0), band(0.72, 1.02))                        # desk
    S(cv, rect(0.06, 0.12, 0.56, 0.62), vgrad('#ece4cc', '#b8ae94', 0.12, 0.62), bv=0.02, gl=0.4, sh=0.45)   # beige computer
    S(cv, rect(0.12, 0.18, 0.50, 0.48), '#1e2228', bv=0.008, gl=0.5, sh=0.1)
    pg = rect(0.20, 0.20, 0.42, 0.46)                                                        # page layout with columns
    cv.over('#f8f8f4', pg)
    cv.over('#2a2a2a', rect(0.22, 0.22, 0.40, 0.25))
    cv.over('#8a8a90', lines([((0.22 + c * 0.065, y), (0.27 + c * 0.065, y)) for c in range(3) for y in np.arange(0.28, 0.45, 0.018)], mw(0.006, 0.0025)))
    cv.over('#5a8ad8', rect(0.29, 0.30, 0.33, 0.36))
    S(cv, rect(0.04, 0.62, 0.58, 0.72), vgrad('#e8e0c8', '#a89e84', 0.62, 0.72), bv=0.008, gl=0.3, sh=0.4)   # keyboard / base
    D(cv, rect(0.36, 0.55, 0.50, 0.57), '#5a5448')
    S(cv, rect(0.60, 0.44, 0.96, 0.76), vgrad('#e8e4d8', '#9a968a', 0.44, 0.76), bv=0.015, gl=0.4, sh=0.45)   # laser printer
    D(cv, rect(0.64, 0.50, 0.92, 0.54), '#2a2a2e', depth=-1)
    S(cv, poly([(0.66, 0.52), (0.90, 0.52), (0.86, 0.30), (0.70, 0.30)]), '#ffffff', bv=0.006, gl=0.3, sh=0.3)   # the page coming out
    cv.over('#8a8a90', lines([((0.72, y), (0.84, y)) for y in np.arange(0.34, 0.50, 0.025)], mw(0.006, 0.0025)) * 0.8)
    glowdot(cv, 0.90, 0.60, 0.010, '#3aff6a')


@building(AT, 'interior')
def hz_videoconference_studio(cv):
    room(cv, '#3a4258', '#2a2a34', fy=0.66, light=0.1)
    for r_ in range(2):                                                                       # wall of television screens
        for c in range(4):
            x0, y0 = 0.08 + c * 0.215, 0.06 + r_ * 0.24
            m = screen(cv, x0, y0, x0 + 0.20, y0 + 0.22, scr='#2a4a6a')
            cv.over('#6a5a8a', rect(x0, y0 + 0.15, x0 + 0.20, y0 + 0.21) * m)                 # the far desk
            cv.over('#3a3a3a', ell(x0 + 0.10, y0 + 0.09, 0.022) * m)                          # a person far away
            cv.over('#4a6aa8', rrect(x0 + 0.065, y0 + 0.11, x0 + 0.135, y0 + 0.17, 0.02) * m)
            cv.add('#9ac8ff', m * 0.1)
    S(cv, union(ell(0.50, 0.84, 0.46, 0.14) * band(0.76, 9), rect(0.04, 0.76, 0.96, 0.80)), vgrad('#c8a070', '#6a4a2a', 0.70, 0.98), bv=0.015, gl=0.5, sh=0.45)   # curved desk
    for x in (0.16, 0.33, 0.50, 0.67, 0.84):                                                 # five chairs
        S(cv, rrect(x - 0.05, 0.62, x + 0.05, 0.76, 0.02), '#1e2228', bv=0.01, gl=0.4, sh=0.3)


@building(AT, 'city', tod='day', horizon=0.80)
def hz_air_ambulance_base(cv):
    S(cv, rect(0.0, 0.70, 1.0, 1.02), vgrad('#a8a8a4', '#6a6a66', 0.70, 1.0), bv=0.01, sh=0.3)   # the rooftop
    pad = ell(0.50, 0.80, 0.44, 0.13)
    S(cv, pad, '#4a4e54', bv=0.008, gl=0.2, sh=0.3)
    D(cv, ring(0.50, 0.80, 0.36, 0.10, mw(0.014, 0.006)), '#f4f4f0', ol=0.1)                 # pad ring and edge lights
    for a in range(0, 360, 30):
        glowdot(cv, 0.50 + 0.43 * math.cos(math.radians(a)), 0.80 + 0.125 * math.sin(math.radians(a)), 0.007, '#ffd040', 0.9)
    helicopter(cv, 0.52, 0.54, 0.62, body='#d83a2a', d=1, trim='#f4f4f0')                    # red and white rescue helicopter
    cv.over('#2a2a2e', ell(0.52, 0.54 - 0.62 * 0.26, 0.62 * 0.78, 0.028) * 0.25)
    S(cv, union(rect(0.36, 0.52, 0.54, 0.58)), '#f4f4f0', bv=0.004, gl=0.5, sh=0.0, ol=0.3)


@building(AT, 'interior')
def hz_quick_count_centre(cv):
    room(cv, '#d8d0bc', '#8a8070', fy=0.62, light=0.15)
    clock_r = 0.08                                                                           # big clock
    S(cv, ell(0.50, 0.12, clock_r), '#fff8e8', bv=0.012, gl=0.6, sh=0.35)
    S(cv, ring(0.50, 0.12, clock_r, clock_r, mw(0.014, 0.006)), '#3a3a3a', bv=0.004, gl=0.5, sh=0)
    cv.over('#1a1a1a', lines([((0.50, 0.12), (0.50, 0.065)), ((0.50, 0.12), (0.54, 0.13))], mw(0.010, 0.004)))
    for c in range(6):                                                                       # wall of tally sheets
        for r_ in range(2):
            x0, y0 = 0.05 + c * 0.155, 0.24 + r_ * 0.17
            if c in (2, 3) and r_ == 0:
                continue
            S(cv, rect(x0, y0, x0 + 0.13, y0 + 0.15), '#f8f6ec', bv=0.004, gl=0.2, sh=0.3)
            cv.over('#3a3a6a', lines([((x0 + 0.015 + k * 0.022, y0 + 0.02), (x0 + 0.015 + k * 0.022, y0 + 0.07)) for k in range(4)] +
                                   [((x0 + 0.01, y0 + 0.07), (x0 + 0.10, y0 + 0.02))] +
                                   [((x0 + 0.015, y), (x0 + 0.11, y)) for y in (y0 + 0.10, y0 + 0.125)], mw(0.005, 0.002)) * 0.8)
    S(cv, rect(XL, 0.72, XR, 0.78), '#7a5a3a', bv=0.008, gl=0.3, sh=0.4)                    # long table
    for x, c in ((0.18, '#c83a3a'), (0.50, '#3a6ac8'), (0.82, '#3a9a5a')):                  # volunteers adding columns
        figure(cv, x, 1.04, 0.44, d=1 if x < 0.5 else -1, pose='hold', coat=c, legs='#2a2a30', hat='hair', hatc='#2a1a10')
    for x in (0.08, 0.34, 0.66, 0.92):                                                       # telephones
        S(cv, rrect(x - 0.04, 0.68, x + 0.04, 0.72, 0.01), '#1a1a1e', bv=0.004, gl=0.6, sh=0.3)
        S(cv, rrect(x - 0.045, 0.655, x + 0.045, 0.675, 0.01), '#1a1a1e', bv=0.004, gl=0.6, sh=0.2)
    for x in (0.26, 0.58):
        S(cv, rect(x - 0.05, 0.705, x + 0.05, 0.725), '#f8f6ec', bv=0.002, sh=0.1, ol=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fu', procs=2)
