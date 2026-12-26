"""Round 17 "Mosaic" - batch FS (Nanotech, Transhuman, Stellar): 38 button icons + 11 splashes (2 World, 9 National Wonders) of
content/r17/staging/FS/_work/art_FS.tsv. 20 on Earth; 18 off Earth (Mars 5, Moon 3, frozen Venus 2, orbit 8).
Painter r17-art4, 2026-12-19.

    python icons_r17_fs.py [ids] --procs 3                                                         -> out/r17_fs/icon
    $env:PAINT_MODE='splash'; python icons_r17_fs.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r17_fs/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_ph import truss, glowline, suited                  # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
NANO, TRANS, STEL = 'nanotech', 'transhuman', 'stellar'
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def porthole(cv, cx, cy, r, rim='#c8ccd4', body=None):
    """A round window onto black space (stars; optionally a world)."""
    S(cv, ell(cx, cy, r * 1.18), rim, bv=0.01, gl=0.7, sh=0.35)
    m = ell(cx, cy, r)
    cv.over('#04060e', m)
    rng = cv.rng
    for _ in range(int(40 * r / 0.1)):
        x, y = cx + r * (2 * rng.random() - 1), cy + r * (2 * rng.random() - 1)
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * m * (0.5 + 0.5 * rng.random()))
    if body:
        K.planet(cv, cx + r * 0.45, cy + r * 0.5, r * 0.6, body)
    D(cv, ring(cx, cy, r, r, mw(0.01, 0.004)), darken(rim, 0.3), ol=0.2)


def strip_window(cv, x0, y0, x1, y1, frame='#d8dce2'):
    S(cv, rect(x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02), frame, bv=0.008, gl=0.5, sh=0.3)
    m = rect(x0, y0, x1, y1)
    cv.over('#04060e', m)
    rng = cv.rng
    for _ in range(int(120 * (x1 - x0) * (y1 - y0) / 0.05)):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * m * (0.4 + 0.6 * rng.random()))
    return m


def robot_arm(cv, base, pts, w=0.03, col='#e8ecf0', joint='#5a626c', tip=True):
    P = [base] + list(pts)
    for a, b in zip(P[:-1], P[1:]):
        S(cv, line([a, b], w), col, bv=0.006, gl=0.8, sh=0.3)
    for p in P[:-1]:
        S(cv, ell(p[0], p[1], w * 0.75), joint, bv=0.006, gl=0.7, sh=0.15)
    if tip:
        x, y = P[-1]
        S(cv, poly([(x - w * 0.4, y - w * 0.3), (x + w * 0.4, y - w * 0.3), (x, y + w * 0.9)]), '#9aa2ac', bv=0.003, gl=0.8, sh=0.1)


def trefoil(cv, cx, cy, r, fg='#1a1a1a', bg='#f2c41a', disc=True):
    """The radiation trefoil on a yellow disc (three 60-degree blades round a central dot)."""
    if disc:
        S(cv, ell(cx, cy, r), bg, bv=r * 0.15, gl=0.5, sh=0.25, ol=0.5)
    rr = r * 0.82
    blades = union(pie(cx, cy, rr, 180, 240), pie(cx, cy, rr, 300, 360), pie(cx, cy, rr, 60, 120))
    m = union(np.clip(blades - ell(cx, cy, rr * 0.3), 0, 1), ell(cx, cy, rr * 0.2))
    cv.over(fg, m)


def honeycomb(x0, y0, x1, y1, a):
    """Segments of a pointy-top hexagon lattice (side a) covering the box."""
    segs = []
    w = math.sqrt(3) * a
    j, y = 0, y0
    while y < y1 + a:
        x = x0 - w + (w / 2 if j % 2 else 0.0)
        while x < x1 + w:
            pts = [(x + a * math.cos(math.radians(90 + 60 * k)), y + a * math.sin(math.radians(90 + 60 * k))) for k in range(7)]
            segs += list(zip(pts[:-1], pts[1:]))
            x += w
        y += 1.5 * a
        j += 1
    return segs


def lorry(cv, cx, base, L, d=-1, box='#f4f6f8', cab='#2a5aa8'):
    """A box lorry from the side; d=-1: cab on the left."""
    def X(t):
        return cx + d * L * (t - 0.5)
    h = L * 0.42
    S(cv, rect(min(X(0.0), X(0.70)), base - h, max(X(0.0), X(0.70)), base - h * 0.22), vgrad('#ffffff', darken(box, 0.18), base - h, base), bv=0.008, gl=0.4, sh=0.4)
    cv.over(darken(box, 0.25), lines([((X(t), base - h * 0.96), (X(t), base - h * 0.26)) for t in (0.18, 0.36, 0.54)], mw(0.005, 0.002)) * 0.5)
    S(cv, poly([(X(0.72), base - h * 0.22), (X(0.72), base - h * 0.80), (X(0.90), base - h * 0.80), (X(1.0), base - h * 0.52), (X(1.0), base - h * 0.22)]),
      vgrad(lighten(cab, 0.25), darken(cab, 0.2), base - h, base), bv=0.008, gl=0.6, sh=0.4)
    D(cv, poly([(X(0.76), base - h * 0.74), (X(0.88), base - h * 0.74), (X(0.96), base - h * 0.54), (X(0.76), base - h * 0.54)]), '#2a3a4a', gl=0.8)
    S(cv, rect(min(X(0.0), X(1.0)), base - h * 0.24, max(X(0.0), X(1.0)), base - h * 0.16), '#2a2c30', bv=0.003, sh=0.2)
    for t in (0.12, 0.28, 0.86):
        S(cv, ell(X(t), base - h * 0.12, h * 0.13), '#1e1e22', bv=0.006, gl=0.3, sh=0.3)
        D(cv, ell(X(t), base - h * 0.12, h * 0.06), '#9aa0a8', gl=0.6)


def quartz(cv, x, base, w, h, ang=0, col='#eef6fc'):
    """A clear quartz point: a six-sided prism with a pointed tip, rotated ang (deg, CCW)."""
    pts = [(x - w / 2, base), (x - w / 2, base - h * 0.72), (x, base - h), (x + w / 2, base - h * 0.72), (x + w / 2, base)]
    m = rot(poly(pts), ang, x, base)
    S(cv, m, hgrad('#ffffff', darken(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.2, gl=0.9, sh=0.3, ol=0.45)
    cv.over(darken(col, 0.3), rot(lines([((x, base), (x, base - h)), ((x - w / 2, base - h * 0.72), (x + w / 2, base - h * 0.72))], mw(0.005, 0.002)), ang, x, base) * 0.45)
    cv.add('#ffffff', rot(line([(x - w * 0.25, base - h * 0.1), (x - w * 0.25, base - h * 0.66)], mw(0.007, 0.003)), ang, x, base) * 0.6)


def frozen_venus(cv, hz=0.56, snow=('#f6f4fc', '#a8a0c4')):
    """Venus after the freeze-out: a dim violet sky under the shade, a white plain of carbon-dioxide snow."""
    cv.fill(vgrad('#1a1628', '#6a5a7c', 0.0, hz))
    K.stars(cv, 25, region=lambda x, y: y < hz * 0.6)
    cv.add('#d8c0f0', blur(band(hz - 0.04, hz + 0.02), 0.04) * 0.35)
    K.hills(cv, hz + 0.01, '#b8b0cc', 0.025)
    cv.over(vgrad(snow[0], snow[1], hz, 1.0), band(hz + 0.01, 1.02))
    cv.img = np.clip(cv.img * (1 - 0.06 * noise(cv.rng, 30, 2)[..., None] * (YN > hz)[..., None]), 0, 1)


def gas_sphere(cv, cx, cy, r, col='#c8ccd2'):
    for k in (-0.7, -0.25, 0.25, 0.7):
        S(cv, rect(cx + k * r - 0.008, cy, cx + k * r + 0.008, cy + r * 1.6), darken(col, 0.3), bv=0.003, sh=0.25)
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.4, cy - r * 0.45, r * 1.9, '#ffffff', darken(col, 0.45)), bv=r * 0.3, gl=0.8, sh=0.45)
    D(cv, ell(cx, cy, r) * band(cy - 0.006, cy + 0.006), darken(col, 0.25), ol=0.2)


def dome_frame(cv, cx, base, rx, ry, glass='#9ad0e8', a=0.25, rib='#c8ccd4', n=5):
    m = ell(cx, base, rx, ry) * band(-9, base)
    cv.over(glass, m * a)
    cv.add('#ffffff', arc(cx, base, rx * 0.86, ry * 0.86, 205, 245, mw(0.014, 0.006)) * 0.5)
    segs = []
    for k in range(1, n):
        x = cx - rx + 2 * rx * k / n
        yy = base - ry * math.sqrt(max(0.0, 1 - ((x - cx) / rx) ** 2))
        segs.append(bez3((x, base), (x, yy + (base - yy) * 0.3), (cx + (x - cx) * 0.4, base - ry), (cx, base - ry), n=12))
    for s_ in segs:
        cv.over(rib, line(s_, mw(0.008, 0.003)) * 0.8)
    for f in (0.45, 0.8):
        cv.over(rib, arc(cx, base - ry * f, rx * math.sqrt(1 - f * f), ry * 0.12, 0, 180, mw(0.007, 0.003)) * 0.6)
    S(cv, ring(cx, base, rx, ry, mw(0.014, 0.006)) * band(-9, base), rib, bv=0.004, gl=0.8, sh=0.3)


# ===================================================================================== National Wonder splashes (decision 16)
SIDES = ((XL, -0.02), (1.02, XR))


def sp_nano_office(cv):
    for x0, x1 in ((XL, 0.04), (0.98, XR)):                                                  # the wings of the office, lit windows
        S(cv, rect(x0, 0.40, x1, 0.80), vgrad('#ece4d4', '#bcb29c', 0.40, 0.80), bv=0.008, gl=0.2, sh=0.3)
        S(cv, rect(x0, 0.37, x1, 0.41), '#ddd4c2', bv=0.005, sh=0.3)
        for x in np.arange(x0 + 0.04, x1 - 0.02, 0.07):
            D(cv, rect(x - 0.018, 0.46, x + 0.018, 0.72), '#ffd88a', depth=-1)
            cv.glow(rect(x - 0.018, 0.46, x + 0.018, 0.72), '#ffcc66', 0.01, 0.3)
            cv.over('#4a3a2a', ell(x, 0.66, 0.012, 0.03) * 0.8)                              # officials at the windows
    S(cv, rect(XL, 0.80, XR, 0.84), '#d8d0c0', bv=0.004, sh=0.3)


def sp_parts_registry(cv):
    for x0, x1 in ((XL + 0.02, -0.03), (1.03, XR - 0.02)):                                  # more walls of drawers along the hall
        S(cv, rect(x0, 0.08, x1, 0.70), '#a8b4c0', bv=0.012, gl=0.3, sh=0.4)
        for r_ in range(5):
            for x in np.arange(x0 + 0.015, x1 - 0.1, 0.11):
                y0 = 0.11 + r_ * 0.115
                S(cv, rect(x, y0, x + 0.10, y0 + 0.10), vgrad('#eef4f8', '#aab6c2', y0, y0 + 0.1), bv=0.006, gl=0.6, sh=0.1, ol=0.35)
                D(cv, rect(x + 0.03, y0 + 0.065, x + 0.07, y0 + 0.08), '#7a8692', gl=0.7)
    for x in (-0.20, 1.06):                                                                  # benches of pipettes
        S(cv, rect(x, 0.74, x + 0.18, 0.78), '#f4f6f8', bv=0.006, gl=0.5, sh=0.4)
        S(cv, rect(x + 0.01, 0.78, x + 0.17, 0.92), '#c8d2dc', bv=0.006, sh=0.3)
        for k in range(4):
            S(cv, line([(x + 0.03 + k * 0.04, 0.66), (x + 0.035 + k * 0.04, 0.74)], 0.008), '#e8eef4', bv=0.002, gl=0.8, sh=0.1, ol=0.5)
    P = figure(cv, -0.10, 0.98, 0.50, d=1, pose='hold', coat='#f8fafc', legs='#3a4a6a', hat='bun', hatc='#3a2a1a')   # a student draws out a rack
    hx, hy = P['a1'][1]
    S(cv, rect(hx, hy - 0.02, hx + 0.12, hy + 0.02), '#d8e0e8', bv=0.004, gl=0.6, sh=0.3)
    for k, c in enumerate(('#e83a3a', '#2a7ae8', '#f4c81a', '#3ab04a', '#e86ac8')):
        S(cv, ell(hx + 0.015 + k * 0.022, hy - 0.025, 0.009), c, bv=0.003, gl=0.8, sh=0.1, ol=0.4)
    K.puff(cv, hx + 0.06, hy - 0.04, 0.06, 4, col='#f4faff', drift=(0.02, -0.03), a=0.6)


def sp_cert(cv):
    S(cv, rect(1.00, 0.08, XR - 0.02, 0.50), '#0a0e1a', bv=0.01, gl=0.3, sh=0.3)            # dark window, a campus tower beyond
    cv.over('#1a2440', rect(1.02, 0.10, XR - 0.04, 0.48))
    S(cv, union(rect(1.12, 0.22, 1.18, 0.48), poly([(1.12, 0.22), (1.15, 0.14), (1.18, 0.22)])), '#2a3450', bv=0.004, gl=0.2, sh=0.1)
    for y in np.arange(0.26, 0.46, 0.04):
        cv.add('#ffc860', ell(1.15, y, 0.006) * 0.8)
    for x in (-0.20, -0.08, 1.04, 1.16):                                                     # analysts at their desks, lit by monitors
        S(cv, rect(x - 0.04, 0.56, x + 0.04, 0.64), '#1e2228', bv=0.004, gl=0.4, sh=0.3)
        D(cv, rect(x - 0.033, 0.567, x + 0.033, 0.633), '#ff5a4a' if x < 0 else '#3a8ac8', ol=0.1)
        cv.add('#ff8a6a', blur(ell(x, 0.66, 0.08, 0.06), 0.03) * 0.3)
        S(cv, union(ell(x, 0.66, 0.03, 0.035), rrect(x - 0.06, 0.69, x + 0.06, 0.86, 0.03)), '#0c1220', bv=0.008, gl=0.2, sh=0.2, ol=0.4)
    S(cv, rect(XL, 0.72, 0.02, 0.78), '#2a3448', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.98, 0.72, XR, 0.78), '#2a3448', bv=0.008, gl=0.3, sh=0.4)


def sp_extension(cv):
    for x, s_ in ((-0.16, 0.13), (-0.04, 0.09), (1.10, 0.11)):                              # half-buried greenhouse domes, glowing green
        m = ell(x, 0.80, s_, s_ * 0.8) * band(-9, 0.80)
        cv.glow(m, '#7aff8a', 0.04, 0.4)
        S(cv, m, vgrad('#d8ffe0', '#5ab06a', 0.80 - s_, 0.80), bv=0.02, gl=0.7, sh=0.3)
        cv.over('#f4f6f8', arc(x, 0.80, s_ * 0.6, s_ * 0.8, 180, 360, mw(0.006, 0.003)) * 0.7)
        cv.over('#7a4a2a', ell(x, 0.80, s_ * 1.2, 0.02))
    for k in range(10):                                                                      # the rover's tracks across the plain
        cv.over('#8a3a1a', ell(0.98 + k * 0.03, 0.90 - k * 0.004, 0.01, 0.004) * 0.7)


def sp_resuscitation(cv):
    bx = -0.14                                                                               # an intensive care bed ringed by monitors
    S(cv, rect(bx - 0.10, 0.62, bx + 0.10, 0.70), '#f4f8fa', bv=0.01, gl=0.5, sh=0.4)
    S(cv, rect(bx - 0.08, 0.70, bx + 0.08, 0.90), '#c8d4de', bv=0.006, sh=0.3)
    S(cv, rrect(bx - 0.10, 0.56, bx - 0.04, 0.63, 0.02), '#ffffff', bv=0.01, gl=0.4, sh=0.2)
    S(cv, rect(bx - 0.06, 0.55, bx + 0.06, 0.60), '#5a6878', bv=0.006, gl=0.5, sh=0.3)      # the chest compression band
    for x, y in ((bx - 0.08, 0.30), (bx + 0.06, 0.24)):
        S(cv, rect(x - 0.05, y - 0.04, x + 0.05, y + 0.04), '#2a3440', bv=0.006, gl=0.4, sh=0.4)
        D(cv, rect(x - 0.04, y - 0.03, x + 0.04, y + 0.03), '#0a1a14')
        cv.over('#5aff7a', line([(x - 0.035, y + 0.01), (x - 0.01, y + 0.01), (x, y - 0.02), (x + 0.01, y + 0.02), (x + 0.035, y + 0.01)], mw(0.006, 0.0025)))
    S(cv, rect(1.04, 0.18, XR - 0.02, 0.44), '#2a3440', bv=0.008, gl=0.4, sh=0.4)          # the trace on a big screen
    D(cv, rect(1.05, 0.19, XR - 0.03, 0.43), '#0a1a14')
    glowline(cv, [(1.06, 0.33), (1.12, 0.33), (1.14, 0.25), (1.16, 0.40), (1.18, 0.33), (XR - 0.04, 0.33)], mw(0.01, 0.004), '#5aff7a')
    for x, c in ((1.08, '#5aa8a8'), (1.18, '#4a8ab0')):                                      # doctors in scrubs
        figure(cv, x, 0.98, 0.46, d=-1, pose='stand', coat=c, legs=c, hat='cap', hatc=c)


def sp_soil_survey(cv):
    rx, rb = -0.13, 0.80                                                                     # a rover
    S(cv, rect(rx - 0.10, rb - 0.10, rx + 0.10, rb - 0.04), '#f4f4f0', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(rx + 0.04, rb - 0.15, rx + 0.10, rb - 0.10), '#e8e8e4', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, line([(rx - 0.06, rb - 0.10), (rx - 0.06, rb - 0.22)], mw(0.008, 0.003)), '#c8ccd2')
    for x in (rx - 0.07, rx, rx + 0.07):
        S(cv, ell(x, rb - 0.02, 0.025), '#2a2a2e', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(rx + 0.14, 0.72, rx + 0.24, 0.80), '#2a3440', bv=0.006, gl=0.4, sh=0.4)      # portable screen with a banded soil map
    for k, c in enumerate(('#d8843a', '#a83a1a', '#e8b860', '#7a4a3a', '#3a6ac8')):
        cv.over(c, rect(rx + 0.15, 0.73 + k * 0.012, rx + 0.23, 0.742 + k * 0.012))
    for x in (1.08, 1.18):                                                                   # surveyors drilling cores
        S(cv, rect(x - 0.06, 0.72, x - 0.05, 0.94), '#9aa0a8', bv=0.003, gl=0.7, sh=0.3)
        S(cv, rect(x - 0.09, 0.71, x - 0.02, 0.73), '#e8601a', bv=0.003, gl=0.6, sh=0.2)
        figure(cv, x, 0.94, 0.34, d=-1, pose='hold', coat='#f2f0ea', legs='#e0ded8', hat='spacehelm')


def sp_hibernation(cv):
    porthole(cv, -0.13, 0.30, 0.09, body='earth')                                            # the night side of Earth in the window
    cv.mul(ell(-0.09, 0.35, 0.06), 0.5)
    for x0, x1 in ((XL + 0.02, -0.02), (1.02, XR - 0.02)):                                   # rows of warm-lit capsules
        for y in (0.62, 0.84):
            for x in np.arange(x0 + 0.05, x1 - 0.03, 0.10):
                S(cv, ell(x, y, 0.045), '#c8ccd4', bv=0.01, gl=0.6, sh=0.4)
                D(cv, ell(x, y, 0.035), '#ffd8a0', depth=-1)
                S(cv, ell(x, y + 0.008, 0.022, 0.015), '#9a7a5a', bv=0.006, gl=0.3, sh=0.1, ol=0.3)
    P = dict(h=(0.30, 0.70), n=(0.20, 0.66), p=(-0.10, 0.62), l1=[(-0.30, 0.66), (-0.52, 0.62)], l2=[(-0.30, 0.56), (-0.50, 0.50)],
             a1=[(0.30, 0.56), (0.44, 0.60)], a2=[(0.10, 0.52), (0.26, 0.46)])
    figure(cv, 1.12, 0.50, 0.36, d=-1, pose=P, coat='#e8ecf2', legs='#3a4a6a', hat='hair', hatc='#2a1a10', wang=80)   # a scientist floating


def sp_lunar_air(cv):
    for x, s_ in ((-0.16, 0.05), (-0.05, 0.03), (1.10, 0.045), (1.20, 0.03)):              # distant settlements venting faint plumes
        S(cv, ell(x, 0.64, s_, s_ * 0.7) * band(-9, 0.64), '#d8d8d4', bv=0.006, gl=0.5, sh=0.3)
        cv.add('#9ac8ff', blur(poly([(x - 0.01, 0.64 - s_ * 0.6), (x + 0.01, 0.64 - s_ * 0.6), (x + 0.05, 0.40), (x - 0.03, 0.40)]), 0.02) * 0.3)
        glowdot(cv, x, 0.635, 0.004, '#ffcc66')
    for x in (0.26, 0.36, 0.56, 0.66):                                                       # delegates behind the table
        busts(cv, [x], 0.715, 0.065, ['#3a4a6a' if x < 0.5 else '#6a5a3a'], hats=('hair',))


def sp_burial(cv):
    for r_, y in enumerate((0.47, 0.54, 0.64, 0.78)):                                        # the flag rows run on to the horizon
        s_ = 0.5 + r_ * 0.35
        for x in np.arange(1.0, XR, 0.10 * s_):
            thin(cv, line([(x, y), (x, y - 0.07 * s_)], mw(0.008, 0.003)), '#2a2a30', sh=0.1)
            S(cv, poly([(x, y - 0.07 * s_), (x + 0.045 * s_, y - 0.058 * s_), (x, y - 0.044 * s_)]), '#ff7a1a', bv=0.003, sh=0.1, ol=0.3)
    for k in range(3):                                                                       # finished strips, long and dark
        y = 0.44 + k * 0.025
        cv.over('#2a2a32', poly([(XL, y + 0.03), (-0.02, y), (-0.02, y + 0.012), (XL, y + 0.05)]))
    S(cv, rrect(-0.18, 0.48, -0.08, 0.53, 0.01), '#5a5a66', bv=0.006, gl=0.5, sh=0.4)
    glowdot(cv, -0.10, 0.475, 0.008, '#ff8a2a')


# ===================================================================================== Nanotech (Earth)
@building(NANO, 'interior')
def hz_nanofiltration_water_works(cv):
    room(cv, '#b8c8d4', '#6a7a88', fy=0.82, light=0.2)
    for x in (0.10, 0.70):                                                                   # rack posts
        S(cv, rect(x - 0.015, 0.10, x + 0.015, 0.84), '#7a8692', bv=0.004, gl=0.5, sh=0.3)
    for i, y in enumerate((0.20, 0.33, 0.46, 0.59)):                                         # rows of white pressure tubes
        S(cv, rrect(0.06, y - 0.05, 0.76, y + 0.05, 0.05), vgrad('#ffffff', '#a8b4c0', y - 0.05, y + 0.05), bv=0.03, gl=0.8, sh=0.4)
        for x in (0.09, 0.73):
            D(cv, rrect(x - 0.03, y - 0.055, x + 0.03, y + 0.055, 0.02), '#5a7aa0', gl=0.6)
    S(cv, rect(0.77, 0.18, 0.82, 0.64), '#3a6ab0', bv=0.006, gl=0.6, sh=0.3)                # blue header pipe
    S(cv, union(rect(0.77, 0.58, 0.92, 0.63), rect(0.87, 0.58, 0.92, 0.66)), '#3a6ab0', bv=0.006, gl=0.6, sh=0.3)
    S(cv, union(rect(0.70, 0.84, 0.98, 0.94), ell(0.84, 0.84, 0.14, 0.03)), '#8a96a2', bv=0.008, gl=0.5, sh=0.4)   # basin
    D(cv, ell(0.84, 0.845, 0.12, 0.022), '#5ab0e8', gl=0.9)
    st = poly([(0.875, 0.66), (0.905, 0.66), (0.90, 0.85), (0.87, 0.85)])                   # the clear stream
    cv.glow(st, '#9ae0ff', 0.03, 0.7)
    cv.over('#bfeaff', st * 0.9)
    cv.add('#ffffff', line([(0.885, 0.67), (0.885, 0.84)], mw(0.006, 0.002)) * 0.8)
    cv.add('#ffffff', ell(0.885, 0.85, 0.05, 0.012) * 0.7)


@building(NANO, 'lab')
def hz_nanotoxicology_laboratory(cv):
    S(cv, rrect(0.05, 0.12, 0.95, 0.90, 0.04), vgrad('#c8ced6', '#6a727c', 0.12, 0.90), bv=0.02, gl=0.5, sh=0.45)   # the glove box
    D(cv, rect(0.11, 0.18, 0.89, 0.64), '#24323c', depth=-1)                                 # its window
    cv.add('#8ab0c8', blur(rect(0.12, 0.19, 0.88, 0.30), 0.03) * 0.25)
    rng = cv.rng
    cv.glow(ell(0.50, 0.38, 0.12, 0.09), '#e8ff6a', 0.08, 0.7)                               # the glowing particle cloud
    for _ in range(70):
        a, r = 2 * math.pi * rng.random(), 0.11 * math.sqrt(rng.random())
        cv.add('#f8ff9a', ell(0.50 + r * math.cos(a), 0.38 + r * 0.8 * math.sin(a), 0.004 + 0.004 * rng.random()))
    S(cv, rect(0.30, 0.50, 0.70, 0.56), '#8a929c', bv=0.004, gl=0.5, sh=0.3)                # sample dish
    for x0, x1 in ((0.28, 0.40), (0.72, 0.60)):                                              # the black gloves reaching in
        S(cv, ring(x0, 0.70, 0.075, 0.075, mw(0.03, 0.012)), '#b8c0c8', bv=0.006, gl=0.8, sh=0.2)
        S(cv, line([(x0, 0.68), ((x0 + x1) / 2, 0.56), (x1, 0.46)], 0.085), '#16161a', bv=0.03, gl=0.5, sh=0.3)
        S(cv, ell(x1, 0.44, 0.055, 0.045), '#16161a', bv=0.02, gl=0.6, sh=0.2)
    st = rect(0.05, 0.80, 0.95, 0.88)                                                       # warning stripes
    cv.over('#f2c41a', st)
    cv.over('#1a1a1a', union(*[poly([(x, 0.80), (x + 0.05, 0.80), (x + 0.01, 0.88), (x - 0.04, 0.88)]) for x in np.arange(0.06, 1.0, 0.10)]) * st)
    cv.add('#ffffff', poly([(0.62, 0.19), (0.70, 0.19), (0.56, 0.63), (0.48, 0.63)]) * 0.10)


@wonder(NANO, 'city', national=True, tod='day', splash=sp_nano_office)
def hz_nanotechnology_initiative_office(cv):
    S(cv, rect(0.04, 0.34, 0.98, 0.80), vgrad('#f2ece0', '#c8bea8', 0.34, 0.80), bv=0.01, gl=0.2, sh=0.4)   # pale stone offices
    S(cv, rect(0.02, 0.30, 1.0, 0.35), '#e4dccc', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#a89c88', lines([((0.04, y), (0.98, y)) for y in np.arange(0.40, 0.80, 0.06)], mw(0.004, 0.0015)) * 0.35)
    for x in np.arange(0.10, 0.96, 0.09):                                                    # tall windows
        D(cv, rect(x - 0.022, 0.40, x + 0.022, 0.72), '#4a6a8a', depth=-1)
    S(cv, rect(0.0, 0.80, 1.0, 0.84), '#d8d0c0', bv=0.004, sh=0.3)                          # steps
    cv.over(vgrad('#cfc8b8', '#9a9484', 0.84, 1.0), band(0.84, 1.02))                       # forecourt
    cx, w, top, base = 0.58, 0.26, 0.10, 0.92                                                # the nanotube sculpture
    m = union(rect(cx - w / 2, top, cx + w / 2, base), ell(cx, top, w / 2, 0.03))
    S(cv, m, hgrad('#4a5058', '#0e1014', cx - w / 2, cx + w / 2), bv=0.02, gl=0.6, sh=0.5)
    lat = lines(honeycomb(cx - w / 2, top, cx + w / 2, base, 0.032), mw(0.010, 0.004)) * m
    cv.over('#8ac8f8', lat * hgrad('#ffffff', '#202020', cx - w / 2, cx + w / 2)[..., 0] * 0.95)
    cv.add('#5ab0ff', blur(m * rect(cx - w / 2, 0, cx - w * 0.1, 1), 0.01) * 0.15)
    S(cv, rect(cx - w * 0.62, base - 0.02, cx + w * 0.62, base + 0.03), '#8a8478', bv=0.006, gl=0.3, sh=0.4)


@building(NANO, 'town', tod='dusk')
def hz_community_biology_lab(cv):
    S(cv, rect(0.04, 0.16, 0.96, 0.90), vgrad('#a85a3a', '#6a3424', 0.16, 0.90), bv=0.01, gl=0.2, sh=0.4)   # brick shop front
    cv.over('#4a2418', lines([((0.04, y), (0.96, y)) for y in np.arange(0.18, 0.90, 0.025)], mw(0.004, 0.0015)) * 0.3)
    S(cv, rect(0.04, 0.18, 0.96, 0.28), '#2a7a4a', bv=0.008, gl=0.4, sh=0.3)                # green fascia
    win = rect(0.10, 0.34, 0.90, 0.84)
    S(cv, rect(0.08, 0.32, 0.92, 0.86), '#f4f0e4', bv=0.006, gl=0.5, sh=0.3)
    cv.over(vgrad('#fff4c8', '#f2c060', 0.34, 0.84), win)                                    # warm light inside
    cv.glow(win, '#ffd060', 0.04, 0.6)
    D(cv, rect(0.12, 0.38, 0.88, 0.40), '#e8e4d8')                                           # shelf with bottles
    for i, x in enumerate(np.arange(0.16, 0.86, 0.07)):
        S(cv, rrect(x - 0.015, 0.33, x + 0.015, 0.385, 0.008), ('#5ab0e8', '#7ad07a', '#f4f4f4', '#e8a05a')[i % 4], bv=0.004, gl=0.7, sh=0.1, ol=0.3)
    for x, c, hat in ((0.32, '#f8f8f8', 'bun'), (0.66, '#e8f4ec', 'hair')):                 # people at the bench, pipettes
        P = figure(cv, x, 0.98, 0.56, d=1 if x < 0.5 else -1, pose='hold', coat=c, legs='#3a4a6a', hat=hat, hatc='#3a2a1a')
        hx, hy = P['a1'][1]
        S(cv, line([(hx, hy - 0.06), (hx + 0.01, hy + 0.06)], mw(0.016, 0.006)), '#e8eef4', bv=0.003, gl=0.8, sh=0.1, ol=0.5)
    S(cv, rect(0.10, 0.70, 0.90, 0.75), '#f8f8f4', bv=0.006, gl=0.6, sh=0.3)                # bench
    D(cv, rect(0.10, 0.75, 0.90, 0.84), '#3a8a5a')
    for x in (0.22, 0.46, 0.54, 0.78):                                                       # petri dishes
        S(cv, ell(x, 0.69, 0.04, 0.012), '#e8f8f0', bv=0.003, gl=0.9, sh=0.1, ol=0.4)
        D(cv, ell(x, 0.69, 0.025, 0.007), '#f4d84a', ol=0.0)
    cv.over('#f4f0e4', union(rect(0.495, 0.34, 0.505, 0.70), rect(0.10, 0.535, 0.90, 0.545)) * 0.9)
    cv.add('#ffffff', poly([(0.70, 0.34), (0.78, 0.34), (0.60, 0.84), (0.52, 0.84)]) * 0.10)


@wonder(NANO, 'interior', national=True, people='none', splash=sp_parts_registry)
def hz_biological_parts_registry(cv):
    room(cv, '#dce8f0', '#8a9aa8', fy=0.92, light=0.1)
    S(cv, rect(0.06, 0.08, 0.94, 0.90), '#a8b4c0', bv=0.012, gl=0.3, sh=0.4)               # the wall of freezer drawers
    for r_ in range(7):
        for c in range(6):
            x0, y0 = 0.09 + c * 0.142, 0.11 + r_ * 0.112
            S(cv, rect(x0, y0, x0 + 0.13, y0 + 0.10), vgrad('#eef4f8', '#aab6c2', y0, y0 + 0.1), bv=0.006, gl=0.6, sh=0.1, ol=0.35)
            D(cv, rect(x0 + 0.035, y0 + 0.02, x0 + 0.095, y0 + 0.035), '#3a4a5a', ol=0.1)    # label
            D(cv, rect(x0 + 0.04, y0 + 0.065, x0 + 0.09, y0 + 0.08), '#7a8692', gl=0.7)       # handle
    cv.add('#ffffff', noise(cv.rng, 25, 2) * 0.25 * rect(0.06, 0.08, 0.94, 0.90))           # frost
    D(cv, rect(0.37, 0.448, 0.63, 0.55), '#1a2430', depth=-1)                                # the open slot
    S(cv, poly([(0.30, 0.52), (0.70, 0.52), (0.80, 0.80), (0.20, 0.80)]), '#d8e0e8', bv=0.01, gl=0.5, sh=0.5)   # drawer pulled out
    cols = ('#e83a3a', '#2a7ae8', '#f4c81a', '#3ab04a', '#e86ac8', '#ff8a2a')
    for r_ in range(4):
        y = 0.56 + r_ * 0.06
        n = 6
        xl = 0.30 - (y - 0.52) * 0.36 + 0.04
        xr = 0.70 + (y - 0.52) * 0.36 - 0.04
        for i in range(n):
            x = xl + (xr - xl) * (i + 0.5) / n
            S(cv, ell(x, y, 0.022 + r_ * 0.002, 0.016 + r_ * 0.002), cols[(i + r_) % 6], bv=0.006, gl=0.8, sh=0.2, ol=0.5)
    S(cv, rect(0.20, 0.80, 0.80, 0.86), '#9aa6b2', bv=0.006, gl=0.5, sh=0.4)
    D(cv, rect(0.44, 0.82, 0.56, 0.845), '#5a6672', gl=0.7)


@building(NANO, 'interior')
def hz_rehabilitation_robotics_centre(cv):
    room(cv, '#d4e4f0', '#9ab0c4', fy=0.74, light=0.2)
    S(cv, rect(0.46, 0.08, 0.94, 0.42), '#2a3440', bv=0.01, gl=0.5, sh=0.4)                # screen with the curved track
    D(cv, rect(0.48, 0.10, 0.92, 0.40), '#163048')
    cv.over('#5ac8ff', arc(0.70, 0.44, 0.17, 0.24, 200, 340, mw(0.018, 0.007)))
    cv.glow(arc(0.70, 0.44, 0.17, 0.24, 200, 340, mw(0.018, 0.007)), '#5ac8ff', 0.02, 0.6)
    glowdot(cv, 0.62, 0.25, 0.022, '#ffe06a', 1.0)
    P = figure(cv, 0.20, 0.96, 0.62, d=1, pose='sit', coat='#5a8ac8', legs='#2a3a5a', hat='hair', hatc='#5a3a1a')
    S(cv, rect(0.04, 0.62, 0.96, 0.68), '#f4f8fa', bv=0.008, gl=0.6, sh=0.4)               # table
    D(cv, rect(0.04, 0.68, 0.96, 0.74), '#c8d8e4')
    S(cv, line([(0.30, 0.58), (0.56, 0.58)], 0.05), SKINS[1], bv=0.015, gl=0.3, sh=0.3)    # forearm on the table
    S(cv, ell(0.58, 0.58, 0.035, 0.028), SKINS[1], bv=0.01, gl=0.3, sh=0.2)
    S(cv, rrect(0.38, 0.54, 0.52, 0.62, 0.02), '#8ac0e8', bv=0.01, gl=0.6, sh=0.3)          # soft blue cuff
    robot_arm(cv, (0.86, 0.62), [(0.82, 0.44), (0.62, 0.42), (0.46, 0.52)], w=0.04, col='#e4eaf0', tip=False)
    S(cv, rect(0.80, 0.60, 0.92, 0.64), '#9aa4ae', bv=0.004, gl=0.7, sh=0.3)


@building(NANO, 'workshop')
def hz_synthetic_opal_works(cv):
    cv.over(vgrad('#6a4428', '#2a180c', 0.62, 1.0), band(0.62, 1.02))                      # dark wood bench
    cv.over('#2a1608', lines([((XL, y), (XR, y + 0.02)) for y in np.arange(0.66, 1.0, 0.035)], mw(0.005, 0.002)) * 0.35)
    cv.add('#ffe0b0', blur(ell(0.42, 0.40, 0.4, 0.3), 0.08) * 0.25)
    S(cv, union(rect(0.70, 0.40, 0.90, 0.82), ell(0.80, 0.82, 0.10, 0.02)), '#e8f0f4', bv=0.008, gl=0.9, sh=0.3, ol=0.4)   # beaker
    cv.over(vgrad('#f8f6f0', '#d8dce8', 0.54, 0.82), rect(0.715, 0.54, 0.885, 0.81) * 0.95)  # milky liquid
    cv.add('#ffffff', rect(0.72, 0.42, 0.74, 0.80) * 0.5)
    cx, cy, rx, ry = 0.40, 0.58, 0.31, 0.22                                                  # the opal
    m = ell(cx, cy, rx, ry)
    S(cv, m, rgrad(cx - 0.08, cy - 0.06, 0.34, '#2a3a6a', '#0a1020'), bv=0.05, gl=0.4, sh=0.5)
    rng = cv.rng
    cols = ('#3aff8a', '#2a8aff', '#ff4a3a', '#ffa02a', '#9a5aff', '#3ae8ff', '#5aff3a', '#3aff8a', '#2a8aff')
    for _ in range(90):
        a, r = 2 * math.pi * rng.random(), math.sqrt(rng.random()) * 0.95
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        p = regpoly(x, y, 0.022 + 0.03 * rng.random(), int(rng.integers(4, 7)), rng.random() * 3)
        cv.over(cols[int(rng.integers(len(cols)))], p * m * (0.6 + 0.35 * rng.random()))
    cv.mul(np.clip(m - ell(cx, cy, rx * 0.8, ry * 0.75, soft=8), 0, 1), 0.35)
    cv.add('#ffffff', blur(ell(cx - 0.10, cy - 0.09, 0.12, 0.05), 0.02) * m * 0.7)
    D(cv, ring(cx, cy, rx, ry, mw(0.012, 0.005)), '#c8d0dc', gl=0.8, ol=0.4)
    for x, y, s_ in ((0.22, 0.42, 0.05), (0.56, 0.48, 0.04), (0.46, 0.72, 0.035)):
        cv.add('#ffffff', star(x, y, s_, 4, 0.15))


@building(NANO, 'country', tod='day', horizon=0.44)
def hz_platoon_freight_depot(cv):
    road = poly([(-0.06, 0.448), (0.06, 0.442), (XR, 0.74), (XR, 1.02), (-0.02, 1.02)])      # motorway running to the horizon
    S(cv, road, vgrad('#7a7e84', '#3a3e44', 0.44, 1.0), bv=0.006, gl=0.1, sh=0.15, ol=0.4)
    cv.over('#f4f4f0', lines([((0.0 + t * 0.62, 0.445 + t * 0.58), (0.0 + (t + 0.05) * 0.62, 0.445 + (t + 0.05) * 0.58)) for t in np.arange(0.05, 1.0, 0.12)], mw(0.008, 0.003)) * 0.8)
    cv.over('#f4f4f0', line([(0.06, 0.442), (1.2, 0.76)], mw(0.006, 0.0025)) * 0.6)
    lorry(cv, 0.22, 0.57, 0.20, d=-1)                                                       # three lorries nose to tail
    lorry(cv, 0.47, 0.72, 0.34, d=-1)
    lorry(cv, 0.73, 0.935, 0.50, d=-1)
    for a, b in (((0.50, 0.75), (0.62, 0.59)), ((0.32, 0.60), (0.31, 0.49))):              # blue signal links
        pts = bez3(a, (a[0] - 0.02, a[1] - 0.10), (b[0] - 0.01, b[1] - 0.08), b, n=16)
        glowline(cv, pts, mw(0.014, 0.005), '#3aa0ff')
        glowdot(cv, a[0], a[1], 0.012, '#7ac8ff')
        glowdot(cv, b[0], b[1], 0.010, '#7ac8ff')


# ===================================================================================== Transhuman
@building(TRANS, 'workshop')
def hz_hydrothermal_crystal_works(cv):
    for x in (0.20, 0.80):                                                                   # back autoclaves
        S(cv, union(rect(x - 0.13, 0.30, x + 0.13, 0.70), ell(x, 0.30, 0.13, 0.07)), hgrad('#c8ccd4', '#4a5058', x - 0.13, x + 0.13), bv=0.02, gl=0.6, sh=0.4)
        D(cv, rect(x - 0.14, 0.36, x + 0.14, 0.39), '#6a7078', gl=0.6)
        for k in range(5):
            D(cv, ell(x - 0.11 + k * 0.055, 0.375, 0.008), '#9aa0a8', gl=0.8)
        cv.glow(rect(x - 0.13, 0.62, x + 0.13, 0.68), '#ff7a2a', 0.04, 0.8)
        D(cv, rect(x - 0.13, 0.62, x + 0.13, 0.68), '#e8601a', gl=0.6)
    cx = 0.50                                                                                # the opened front vessel
    S(cv, union(rect(cx - 0.22, 0.70, cx + 0.22, 0.98), ell(cx, 0.98, 0.22, 0.04)), hgrad('#dce0e6', '#4a5058', cx - 0.22, cx + 0.22), bv=0.02, gl=0.6, sh=0.45)
    S(cv, ell(cx, 0.70, 0.24, 0.06), '#8a9098', bv=0.008, gl=0.6, sh=0.2)
    D(cv, ell(cx, 0.70, 0.19, 0.045), '#1a1008', depth=-1)
    cv.glow(ell(cx, 0.70, 0.16, 0.035), '#ff8a2a', 0.05, 0.9)
    cv.glow(rect(cx - 0.22, 0.88, cx + 0.22, 0.93), '#ff7a2a', 0.04, 0.8)
    thin(cv, lines([((cx - 0.12, 0.70), (cx - 0.12, 0.36)), ((cx + 0.12, 0.70), (cx + 0.12, 0.36))], mw(0.012, 0.005)), '#9aa0a8', sh=0.2)
    S(cv, rect(cx - 0.17, 0.58, cx + 0.17, 0.61), '#8a9098', bv=0.004, gl=0.6, sh=0.3)    # the rack, lifted out
    for x, h, w, a in ((0.38, 0.20, 0.06, 18), (0.45, 0.30, 0.075, 6), (0.53, 0.34, 0.08, -4), (0.60, 0.24, 0.065, -16), (0.66, 0.16, 0.05, -26), (0.33, 0.13, 0.045, 30)):
        quartz(cv, x, 0.59, w, h, a)
    cv.glow(ell(0.50, 0.44, 0.14, 0.12), '#ffffff', 0.04, 0.25)


def alpine_splash(cv):
    rain = ('#ff6a6a', '#ffb04a', '#fff06a', '#6aff8a', '#6ac8ff', '#a87aff')                 # rainbows over the valleys
    for cx in (0.04, 0.98):
        for i, c in enumerate(rain):
            cv.add(c, arc(cx, 1.0, 0.26 - i * 0.012, 0.34 - i * 0.012, 195, 345, 0.012) * 0.35)
    for px, top in ((-0.14, 0.50), (1.15, 0.54)):                                            # two more crowned peaks, lower and broad
        S(cv, poly([(px - 0.36, 0.96), (px - 0.10, top + 0.12), (px, top), (px + 0.08, top + 0.08), (px + 0.36, 0.96)]),
          vgrad('#f8fbff', '#9aa8c0', top, 0.96), bv=0.02, gl=0.3, sh=0.3, ol=0.4)
        cv.mul(poly([(px, top), (px + 0.08, top + 0.08), (px + 0.36, 0.96), (px + 0.06, 0.96)]), 0.25)
        crystal_crown(cv, px, top + 0.02, 0.26, 0.24)
    for (x0, y0), (x1, y1) in (((-0.06, 0.50), (0.38, 0.44)), ((0.76, 0.44), (1.07, 0.54))):   # glass arches spanning between the crowns
        for k, dy in enumerate((0.0, 0.03)):
            mid = min(y0, y1) - 0.20 + dy
            pts = bez3((x0, y0 + dy * 0.3), (x0 + 0.08, mid), (x1 - 0.08, mid), (x1, y1 + dy * 0.3), n=40)
            cv.glow(line(pts, 0.016), '#ffc0e8', 0.03, 0.45)
            cv.over('#d8ecff', line(pts, 0.010) * 0.75)
            cv.add('#ffffff', line(pts, 0.004) * 0.7)
        for t in np.linspace(0.15, 0.85, 7):                                                 # glass struts between the two arcs
            i = int(t * 39)
            p = bez3((x0, y0), (x0 + 0.08, min(y0, y1) - 0.20), (x1 - 0.08, min(y0, y1) - 0.20), (x1, y1), n=40)[i]
            cv.over('#e8f4ff', line([p, (p[0], p[1] + 0.03)], 0.005) * 0.7)


def crystal_crown(cv, cx, top, w, h):
    """A faceted crown of coloured glass on a summit (top = the summit), rising to a spire."""
    facets = [
        ([(cx - w * 0.5, top), (cx - w * 0.3, top - h * 0.45), (cx - w * 0.1, top)], '#8ac8ff'),
        ([(cx - w * 0.3, top), (cx - w * 0.05, top - h * 0.75), (cx + w * 0.15, top)], '#f49ac8'),
        ([(cx - w * 0.12, top), (cx + w * 0.05, top - h), (cx + w * 0.22, top)], '#d8f0ff'),
        ([(cx + w * 0.05, top), (cx + w * 0.28, top - h * 0.6), (cx + w * 0.45, top)], '#7ab0f0'),
        ([(cx + w * 0.25, top), (cx + w * 0.45, top - h * 0.32), (cx + w * 0.58, top)], '#ffc880'),
    ]
    cv.glow(ell(cx, top - h * 0.4, w * 0.6, h * 0.6), '#ffe8f4', w * 0.6, 0.45)
    for pts, c in facets:
        S(cv, poly(pts), vgrad(lighten(c, 0.4), darken(c, 0.12), top - h, top), bv=0.006, gl=0.9, sh=0.15, ol=0.35)
        (x0, y0), (x1, y1), (x2, y2) = pts
        cv.add('#ffffff', line([(x1, y1), ((x0 + x2) / 2, y0)], mw(0.006, 0.002)) * 0.6)
    cv.add('#ffffff', star(cx + w * 0.05, top - h * 0.92, w * 0.22, 4, 0.12) * 0.9)


@wonder(TRANS, 'snow', tod='dawn', people='none', splash=alpine_splash)
def hz_alpine_architecture(cv):
    cv.add('#ffc8d8', blur(band(0.0, 0.5), 0.05) * 0.15)
    S(cv, poly([(0.02, 0.96), (0.30, 0.62), (0.46, 0.50), (0.56, 0.44), (0.64, 0.52), (0.80, 0.62), (1.0, 0.86), (1.0, 0.96)]),
      vgrad('#ffffff', '#9eaccc', 0.44, 0.96), bv=0.02, gl=0.3, sh=0.4, ol=0.45)            # the snowy peak
    cv.mul(poly([(0.56, 0.44), (0.64, 0.52), (0.80, 0.62), (1.0, 0.86), (1.0, 0.96), (0.62, 0.96)]), 0.28)   # shadow face
    cv.over('#7a86a0', lines([((0.40, 0.62), (0.34, 0.80)), ((0.50, 0.56), (0.47, 0.74)), ((0.70, 0.62), (0.76, 0.80))], mw(0.008, 0.003)) * 0.5)
    cv.add('#ffd0a8', poly([(0.30, 0.62), (0.46, 0.50), (0.56, 0.44), (0.50, 0.60), (0.34, 0.72)]) * 0.25)
    crystal_crown(cv, 0.57, 0.47, 0.50, 0.42)


@building(TRANS, 'field')
def hz_bug_bounty_office(cv):
    G = '#3aff8a'
    cx, cy = 0.44, 0.44
    body = ell(cx, cy + 0.04, 0.12, 0.17)
    trace = union(ring(cx, cy + 0.04, 0.12, 0.17, mw(0.016, 0.006)), ring(cx, cy - 0.17, 0.065, 0.05, mw(0.014, 0.006)),
                  line([(cx, cy - 0.13), (cx, cy + 0.21)], mw(0.012, 0.005)))
    legs = []
    for k in (-1, 1):                                                                        # six legs and two feelers, as traces
        for y0, dx, dy in ((cy - 0.04, 0.10, -0.10), (cy + 0.04, 0.13, 0.0), (cy + 0.12, 0.10, 0.12)):
            legs.append(((cx + k * 0.11, y0), (cx + k * (0.11 + dx), y0)))
            legs.append(((cx + k * (0.11 + dx), y0), (cx + k * (0.11 + dx), y0 + dy)))
        legs.append(((cx + k * 0.03, cy - 0.21), (cx + k * 0.09, cy - 0.29)))
    trace = union(trace, lines(legs, mw(0.014, 0.006)))
    for y in (cy - 0.04, cy + 0.06, cy + 0.14):
        trace = union(trace, lines([((cx - 0.08, y), (cx - 0.03, y)), ((cx + 0.03, y + 0.02), (cx + 0.08, y + 0.02))], mw(0.010, 0.004)))
    cv.over('#0a2a18', body * 0.7)
    cv.glow(trace, G, 0.025, 0.7)
    cv.over(G, trace)
    for x, y in [(cx + k * (0.11 + dx), y0 + dy) for k in (-1, 1) for y0, dx, dy in ((cy - 0.04, 0.10, -0.10), (cy + 0.04, 0.13, 0.0), (cy + 0.12, 0.10, 0.12))]:
        S(cv, ell(x, y, 0.018), '#c8ffd8', bv=0.004, gl=0.8, sh=0.1, ol=0.3)
    S(cv, line([(cx, cy + 0.04), (cx + 0.02, cy - 0.02)], mw(0.012, 0.005)), '#d8dce2', bv=0.003, gl=0.9, sh=0.2)   # the pin
    S(cv, ell(cx + 0.02, cy - 0.02, 0.022), '#e83a3a', bv=0.006, gl=0.8, sh=0.3)
    gx, gy, gr = 0.48, 0.44, 0.34                                                            # magnifier over it
    cv.add('#bfe8ff', ell(gx, gy, gr) * 0.10)
    cv.add('#ffffff', arc(gx, gy, gr * 0.8, gr * 0.8, 200, 250, mw(0.02, 0.008)) * 0.5)
    S(cv, line([(gx + gr * 0.72, gy + gr * 0.72), (0.94, 0.94)], 0.06), '#2a2a2e', bv=0.015, gl=0.6, sh=0.4)
    S(cv, ring(gx, gy, gr, gr, mw(0.04, 0.016)), BRASS, bv=0.01, gl=0.8, sh=0.4)
    S(cv, ell(0.18, 0.84, 0.10, 0.09), rgrad(0.15, 0.81, 0.14, '#fff0a0', '#a87a10'), bv=0.03, gl=0.9, sh=0.4)   # gold coin
    D(cv, ring(0.18, 0.84, 0.07, 0.063, mw(0.008, 0.003)), '#a87a10', ol=0.2)


@wonder(TRANS, 'interior', national=True, people='none', splash=sp_cert)
def hz_computer_emergency_response_team(cv):
    room(cv, '#24345c', '#141c38', fy=0.80, light=0.10)
    S(cv, rect(0.30, 0.06, 0.94, 0.54), '#1e2228', bv=0.01, gl=0.4, sh=0.4)                # big wall screen: the network map
    D(cv, rect(0.32, 0.08, 0.92, 0.52), '#06142a')
    nodes = [(0.38, 0.16), (0.50, 0.12), (0.66, 0.18), (0.84, 0.14), (0.44, 0.30), (0.60, 0.32), (0.78, 0.30), (0.88, 0.42),
             (0.38, 0.44), (0.54, 0.46), (0.70, 0.46)]
    edges = [(0, 1), (1, 2), (2, 3), (0, 4), (1, 4), (4, 5), (2, 5), (5, 6), (3, 6), (6, 7), (4, 8), (8, 9), (5, 9), (9, 10), (6, 10), (10, 7)]
    red = {5, 6, 9, 10, 2}
    for a, b in edges:
        hot = a in red and b in red
        m = line([nodes[a], nodes[b]], mw(0.008, 0.003))
        if hot:
            cv.glow(m, '#ff2a2a', 0.02, 0.8)
        cv.over('#ff5a4a' if hot else '#4a8ac8', m)
    for i, (x, y) in enumerate(nodes):
        glowdot(cv, x, y, 0.018 if i in red else 0.012, '#ff3a2a' if i in red else '#bfe0ff', 0.9)
    for y in (0.14, 0.34):                                                                   # small side screens
        S(cv, rect(0.06, y + 0.18, 0.26, y + 0.36), '#1e2228', bv=0.008, gl=0.4, sh=0.4)
        D(cv, rect(0.075, y + 0.195, 0.245, y + 0.345), '#0a2038')
        cv.over('#ff5a4a', lines([((0.09, y + 0.24 + k * 0.03), (0.09 + 0.12 * ((k * 37) % 7 + 3) / 9, y + 0.24 + k * 0.03)) for k in range(3)], mw(0.008, 0.003)) * 0.8)
    cv.add('#ff6a5a', blur(ell(0.6, 0.66, 0.5, 0.2), 0.08) * 0.15)
    S(cv, rect(0.02, 0.72, 0.98, 0.78), '#2a3448', bv=0.008, gl=0.3, sh=0.4)               # desk
    S(cv, union(ell(0.58, 0.60, 0.06, 0.07), rrect(0.44, 0.66, 0.72, 0.96, 0.06)), '#0c1220', bv=0.01, gl=0.2, sh=0.2, ol=0.4)   # figure from behind
    cv.add('#ff7a6a', arc(0.58, 0.60, 0.06, 0.07, 200, 340, mw(0.01, 0.004)) * 0.6)
    S(cv, rect(0.20, 0.64, 0.36, 0.72), '#1e2228', bv=0.004, gl=0.4, sh=0.3)
    D(cv, rect(0.21, 0.65, 0.35, 0.70), '#ff5a4a', ol=0.1)


@building(TRANS, 'mars')
def hz_greenhouse_gas_design_lab(cv):
    rack_x = (0.72, 0.79, 0.86, 0.93)
    S(cv, rect(0.68, 0.40, 0.97, 0.43), '#7a8088', bv=0.004, sh=0.3)
    for i, x in enumerate(rack_x):                                                           # tall rack of gas bottles
        S(cv, union(rect(x - 0.03, 0.44, x + 0.03, 0.88), ell(x, 0.44, 0.03, 0.025)), hgrad('#e8fff0', '#6aa88a', x - 0.03, x + 0.03) if i % 2 == 0 else hgrad('#ffffff', '#8a9aa0', x - 0.03, x + 0.03),
          bv=0.01, gl=0.7, sh=0.35)
        S(cv, rect(x - 0.012, 0.39, x + 0.012, 0.43), '#5a6068', bv=0.003, gl=0.6, sh=0.2)
    S(cv, rect(0.68, 0.62, 0.97, 0.645), '#7a8088', bv=0.004, sh=0.3)
    cv.over('#4a3a30', ell(0.38, 0.88, 0.36, 0.04))
    S(cv, union(ell(0.38, 0.86, 0.32, 0.36) * band(-9, 0.86)), '#bfe8d8', bv=0.02, gl=0.3, sh=0.45, ol=0.45)   # glass dome lab
    cv.over('#2a5a4a', ell(0.38, 0.86, 0.29, 0.32) * band(-9, 0.86) * 0.35)
    cv.add('#c8ffe0', blur(ell(0.38, 0.74, 0.20, 0.10), 0.03) * 0.35)
    S(cv, rect(0.16, 0.78, 0.60, 0.82), '#e8eef0', bv=0.004, gl=0.4, sh=0.2, ol=0.3)         # long bench inside
    for x in (0.24, 0.34, 0.46):
        S(cv, rrect(x - 0.015, 0.71, x + 0.015, 0.78, 0.01), '#9aff9a', bv=0.004, gl=0.8, sh=0.1, ol=0.4)
    dome_frame(cv, 0.38, 0.86, 0.32, 0.36, glass='#d8fff0', a=0.15, n=5)
    S(cv, rect(0.375, 0.20, 0.385, 0.50), '#9aa0a8', bv=0.002, sh=0.2)                     # the molecule model on its mast
    mx, my = 0.38, 0.20
    for dx, dy in ((0, -0.10), (0, 0.10), (-0.10, 0.0), (0.10, 0.0), (-0.06, -0.04), (0.06, 0.04)):
        thin(cv, line([(mx, my), (mx + dx, my + dy)], mw(0.012, 0.005)), '#d8dce2', sh=0.1)
    for dx, dy in ((0, -0.10), (-0.10, 0.0), (0.10, 0.0), (-0.06, -0.04), (0.06, 0.04), (0, 0.10)):
        S(cv, ell(mx + dx, my + dy, 0.035), rgrad(mx + dx - 0.012, my + dy - 0.012, 0.05, '#efffe0', '#5ab05a'), bv=0.012, gl=0.8, sh=0.3)
    S(cv, ell(mx, my, 0.045), rgrad(mx - 0.015, my - 0.015, 0.06, '#ffffff', '#9aa0a8'), bv=0.015, gl=0.9, sh=0.3)


@building(TRANS, 'mars', horizon=0.62)
def hz_silica_aerogel_works(cv):
    S(cv, rect(0.10, 0.62, 0.86, 0.96), vgrad('#c8603a', '#6a2a18', 0.62, 0.96), bv=0.02, gl=0.3, sh=0.45)   # rust-red kiln
    cv.over('#5a2214', lines([((0.10, y), (0.86, y)) for y in np.arange(0.66, 0.96, 0.05)], mw(0.006, 0.002)) * 0.4)
    mouth = union(rect(0.30, 0.76, 0.66, 0.94), ell(0.48, 0.76, 0.18, 0.08))
    D(cv, mouth, '#2a0a04', depth=-1)
    cv.glow(mouth, '#ff8a2a', 0.05, 0.9)
    cv.over(vgrad('#ffe08a', '#ff6a1a', 0.70, 0.94), mouth * 0.85)
    cv.add('#ffe8c0', blur(ell(0.48, 0.38, 0.28, 0.22), 0.05) * 0.9)                        # back light
    x0, y0, x1, y1, dx, dy = 0.28, 0.30, 0.58, 0.52, 0.09, -0.08                             # the aerogel block, smoky and translucent
    front = rect(x0, y0, x1, y1)
    top = poly([(x0, y0), (x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1, y0)])
    side = poly([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)])
    cv.over('#4a7ad0', front * 0.65)
    cv.over('#a8ccff', top * 0.75)
    cv.over('#2a4a98', side * 0.7)
    cv.add('#e8f4ff', blur(front, 0.03) * front * 0.25)
    cv.over('#f4faff', lines([((x0, y0), (x1, y0)), ((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x0 + dx, y0 + dy)),
                              ((x1, y0), (x1 + dx, y0 + dy)), ((x1, y1), (x1 + dx, y1 + dy)), ((x0 + dx, y0 + dy), (x1 + dx, y0 + dy)), ((x1 + dx, y0 + dy), (x1 + dx, y1 + dy))],
                             mw(0.008, 0.003)) * 0.85)
    thin(cv, line([(0.98, 0.14), (0.80, 0.26), (0.66, 0.30)], mw(0.022, 0.009)), '#8a929c', sh=0.3)   # tongs on the side face
    thin(cv, line([(0.98, 0.24), (0.80, 0.32), (0.66, 0.42)], mw(0.022, 0.009)), '#6a727c', sh=0.3)
    S(cv, ell(0.80, 0.29, 0.025), '#4a5058', bv=0.006, gl=0.6, sh=0.2)


@wonder(TRANS, 'mars', national=True, people='none', splash=sp_extension)
def hz_martian_extension_service(cv):
    gh = union(rect(0.04, 0.54, 0.58, 0.84), ell(0.31, 0.54, 0.27, 0.16) * band(-9, 0.54))   # vaulted greenhouse
    cv.over(vgrad('#e8fff0', '#9ad0b0', 0.38, 0.84), gh * 0.8)
    for x in np.arange(0.08, 0.58, 0.05):
        cv.over('#3a8a2a', ell(x, 0.76, 0.03, 0.06) * gh)
    cv.over('#2a7a2a', band(0.78, 0.84) * gh)
    cv.over('#f4f6f8', union(lines([((x, 0.84), (x, 0.40)) for x in np.arange(0.12, 0.58, 0.09)] + [((0.04, 0.62), (0.58, 0.62))], mw(0.010, 0.004))) * gh)
    S(cv, union(ring(0.31, 0.54, 0.27, 0.16, mw(0.016, 0.006)) * band(-9, 0.54), rect(0.035, 0.54, 0.045, 0.84), rect(0.575, 0.54, 0.585, 0.84)), '#f4f6f8', bv=0.004, gl=0.7, sh=0.3)
    cv.add('#ffffff', arc(0.31, 0.54, 0.22, 0.12, 200, 250, mw(0.014, 0.006)) * 0.6)
    S(cv, rect(0.02, 0.83, 0.60, 0.87), '#9aa0a8', bv=0.004, sh=0.3)
    D(cv, rect(0.42, 0.62, 0.54, 0.84), '#2a3a3a', depth=-1)                                # its door
    rx, rb = 0.62, 0.86                                                                      # the rover, a canopy of seedlings
    S(cv, rect(rx - 0.20, rb - 0.13, rx + 0.18, rb - 0.06), '#f4f4f0', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(rx + 0.12, rb - 0.20, rx + 0.20, rb - 0.06), '#e8e8e4', bv=0.006, gl=0.5, sh=0.3)
    D(cv, rect(rx + 0.135, rb - 0.185, rx + 0.185, rb - 0.15), '#2a3a5a', gl=0.8)
    for i in range(7):
        x = rx - 0.18 + i * 0.045
        S(cv, ell(x, rb - 0.15, 0.022, 0.03), '#5ac84a', bv=0.006, gl=0.5, sh=0.15, ol=0.4)
        S(cv, ell(x + 0.012, rb - 0.17, 0.014, 0.02), '#7ae05a', bv=0.004, gl=0.5, sh=0.1, ol=0.3)
    cv.over('#e8f8ff', ell(rx - 0.01, rb - 0.13, 0.21, 0.09) * band(-9, rb - 0.13) * 0.3)
    cv.over('#c8ccd4', arc(rx - 0.01, rb - 0.13, 0.21, 0.09, 180, 360, mw(0.01, 0.004)))
    for x in (rx - 0.15, rx - 0.02, rx + 0.12):
        S(cv, ell(x, rb - 0.035, 0.035), '#2a2a2e', bv=0.008, gl=0.3, sh=0.3)
        D(cv, ell(x, rb - 0.035, 0.014), '#9aa0a8')
    figure(cv, 0.89, 0.96, 0.40, d=-1, pose='hold', coat='#f4f4f0', legs='#e4e4e0', hat='spacehelm', weapon_='tablet')


@building(TRANS, 'field')
def hz_verified_software_lab(cv):
    S(cv, rrect(0.24, 0.56, 0.76, 0.92, 0.02), '#16181c', bv=0.02, gl=0.5, sh=0.5)         # black chip
    for k in range(8):
        x = 0.28 + k * 0.064
        S(cv, rect(x, 0.92, x + 0.03, 0.97), '#c8ccd4', bv=0.003, gl=0.8, sh=0.2)
        S(cv, rect(x, 0.51, x + 0.03, 0.56), '#c8ccd4', bv=0.003, gl=0.8, sh=0.2)
    D(cv, rrect(0.36, 0.64, 0.64, 0.84, 0.01), '#2a2e34', gl=0.4)
    tick = line([(0.16, 0.38), (0.38, 0.62), (0.86, 0.10)], 0.13, round_caps=True)         # the big tick, made of lines of logic
    cv.glow(tick, '#3aff6a', 0.05, 0.8)
    S(cv, tick, '#0a4a1e', bv=0.02, gl=0.4, sh=0.4)
    rows = []
    for y in np.arange(0.06, 0.70, 0.028):
        x = 0.10 + (y * 37 % 0.05)
        while x < 0.92:
            L = 0.02 + 0.035 * ((x * 13 + y * 7) % 1)
            rows.append(((x, y), (x + L, y)))
            x += L + 0.015
    cv.over('#b8ffc8', lines(rows, mw(0.010, 0.004)) * blur(tick, 0.004) * 0.95)


@wonder(TRANS, 'interior', national=True, people='none', splash=sp_resuscitation)
def hz_resuscitation_research_centre(cv):
    room(cv, '#cfe0ec', '#8aa0b4', fy=0.70, light=0.2)
    cv.over(vgrad('#f4f6f8', '#b8c4d0', 0.66, 1.0), ell(0.46, 1.08, 0.66, 0.40))              # the chest, white shirt
    cv.over('#9aa8b8', arc(0.46, 1.08, 0.66, 0.40, 200, 340, mw(0.01, 0.004)) * 0.6)
    sk1, sk2 = SKINS[1], SKINS[2]
    far = KP.tube([(1.10, 0.235), (0.86, 0.500), (0.655, 0.735)], [0.150, 0.128, 0.098])                # straight arms from above right, locked at the elbow
    S(cv, far, vgrad('#2a62a0', '#1c4272', 0.2, 0.75), bv=0.032, gl=0.25, sh=0.35)
    S(cv, KP.tube([(0.690, 0.700), (0.625, 0.775)], [0.092, 0.080]), sk2, bv=0.020, gl=0.3, sh=0.2)
    lower = KP.curve_m([(0.640, 0.765), (0.560, 0.770), (0.470, 0.795), (0.420, 0.820), (0.415, 0.868), (0.480, 0.892), (0.570, 0.890), (0.640, 0.860), (0.668, 0.815)], 6)
    for k, (yy, xx) in enumerate(((0.812, 0.300), (0.836, 0.272), (0.860, 0.280), (0.882, 0.312))):      # the lower hand lies flat, its fingers point across the chest
        S(cv, KP.tube([(0.455, 0.822 + 0.017 * k), (0.375, yy - 0.006), (xx, yy + 0.004)], [0.036, 0.030, 0.024]), sk2, bv=0.010, gl=0.3, sh=0.30, ol=0.45)
        cv.over(lighten(sk2, 0.40), ell(xx + 0.003, yy + 0.000, 0.0085, 0.0065) * 0.8)
    S(cv, lower, sk2, bv=0.022, gl=0.3, sh=0.4)
    near = KP.tube([(1.14, 0.370), (0.905, 0.590), (0.705, 0.745)], [0.160, 0.138, 0.104])
    S(cv, near, vgrad('#3f86cc', '#24568e', 0.3, 0.8), bv=0.036, gl=0.3, sh=0.45)
    KP.folds(cv, near, [[(0.96, 0.46), (0.99, 0.54), (1.03, 0.57)], [(0.86, 0.56), (0.89, 0.63), (0.93, 0.65)], [(0.77, 0.64), (0.80, 0.70), (0.83, 0.715)]], 0.026, 0.45)
    S(cv, KP.tube([(0.745, 0.712), (0.640, 0.790)], [0.096, 0.086]), sk1, bv=0.022, gl=0.3, sh=0.25)
    D(cv, KP.tube([(0.728, 0.690), (0.768, 0.744)], [0.024, 0.024]), '#2a2e36', gl=0.6)                    # a watch: a hundred and ten beats a minute
    D(cv, ell(0.746, 0.714, 0.020, 0.022), '#e8ecf0', gl=0.8)
    S(cv, KP.tube([(0.600, 0.742), (0.545, 0.715), (0.490, 0.735)], [0.046, 0.040, 0.030]), sk1, bv=0.012, gl=0.3, sh=0.30, ol=0.45)       # its thumb
    upper = KP.curve_m([(0.668, 0.752), (0.600, 0.738), (0.520, 0.748), (0.462, 0.775), (0.448, 0.812), (0.480, 0.838), (0.560, 0.846), (0.640, 0.838), (0.690, 0.805)], 6)
    S(cv, upper, sk1, bv=0.026, gl=0.35, sh=0.45)
    for k, x in enumerate((0.462, 0.503, 0.546, 0.589)):                                                    # its fingers close between the fingers below
        S(cv, KP.tube([(x + 0.022, 0.806), (x - 0.004, 0.842), (x + 0.004, 0.886 - 0.004 * k)], [0.040, 0.037, 0.030]), sk1, bv=0.012, gl=0.3, sh=0.30, ol=0.45)
        cv.over(lighten(sk1, 0.45), ell(x + 0.003, 0.882 - 0.004 * k, 0.009, 0.008) * 0.8)
        cv.mul(KP.tube([(x + 0.002, 0.836), (x + 0.026, 0.842)], [0.004, 0.004]), 0.25)
    hx, hy, r = 0.50, 0.36, 0.17                                                             # heart outline
    heart = union(ell(hx - r * 0.5, hy - r * 0.2, r * 0.56), ell(hx + r * 0.5, hy - r * 0.2, r * 0.56),
                  poly([(hx - r * 1.03, hy - r * 0.05), (hx + r * 1.03, hy - r * 0.05), (hx, hy + r * 1.15)]))
    inner = union(ell(hx - r * 0.5, hy - r * 0.2, r * 0.36), ell(hx + r * 0.5, hy - r * 0.2, r * 0.36),
                  poly([(hx - r * 0.82, hy - r * 0.08), (hx + r * 0.82, hy - r * 0.08), (hx, hy + r * 0.86)]))
    S(cv, np.clip(heart - inner, 0, 1), '#d8283a', bv=0.012, gl=0.6, sh=0.35)
    pulse = [(0.08, 0.40), (0.32, 0.40), (0.38, 0.30), (0.45, 0.54), (0.53, 0.14), (0.60, 0.44), (0.64, 0.40), (0.92, 0.40)]
    glowline(cv, pulse, mw(0.018, 0.007), '#3a7aff')


@building(TRANS, 'mars', horizon=0.52)
def hz_lichen_crust_nursery(cv):
    thin(cv, line([(0.90, 0.80), (0.90, 0.14), (0.62, 0.14)], mw(0.016, 0.006)), '#8a9098', sh=0.3)   # lamp on its stand
    S(cv, poly([(0.48, 0.12), (0.70, 0.12), (0.74, 0.20), (0.44, 0.20)]), '#d8dce2', bv=0.008, gl=0.6, sh=0.35)
    cv.add('#fff0d8', blur(poly([(0.46, 0.20), (0.72, 0.20), (0.92, 0.70), (0.18, 0.70)]), 0.03) * 0.3)
    D(cv, rect(0.46, 0.195, 0.72, 0.215), '#fff8e8', gl=0.9)
    tray = poly([(0.20, 0.56), (0.80, 0.56), (0.94, 0.80), (0.06, 0.80)])
    S(cv, union(tray, rect(0.06, 0.80, 0.94, 0.86)), '#a8b0b8', bv=0.012, gl=0.5, sh=0.5)   # shallow tray
    inner = poly([(0.23, 0.58), (0.77, 0.58), (0.89, 0.78), (0.11, 0.78)])
    cv.over('#9a5a3a', inner)
    n1, n2 = noise(cv.rng, 22, 2), noise(cv.rng, 18, 2)
    cv.over('#f08a2a', np.clip((n1 - 0.52) * 9, 0, 1) * inner)                               # orange and grey-green crust
    cv.over('#8aa88a', np.clip((n2 - 0.54) * 9, 0, 1) * inner)
    cv.over('#e8c04a', np.clip((n1 - 0.66) * 9, 0, 1) * inner * 0.8)
    cv.img = np.clip(cv.img * (1 - 0.2 * noise(cv.rng, 70, 1)[..., None] * inner[..., None]), 0, 1)
    cv.add('#fff0d8', inner * 0.10)


@wonder(TRANS, 'mars', national=True, horizon=0.40, people='none', splash=sp_soil_survey)
def hz_martian_soil_survey(cv):
    ground = band(0.40, 1.02)
    ns = [noise(cv.rng, 3.5, 2) for _ in range(4)]                                          # plain divided into map patches
    lab = np.argmax(np.stack(ns), axis=0)
    cols = ('#d8843a', '#a83a1a', '#e8b860', '#7a4a3a')
    persp = np.clip((YN - 0.40) * 2.5 + 0.3, 0, 1)
    for k, c in enumerate(cols):
        cv.over(c, (lab == k).astype(np.float32) * ground * 0.7)
    edge = ((np.abs(np.diff(lab, axis=0, prepend=lab[:1])) + np.abs(np.diff(lab, axis=1, prepend=lab[:, :1]))) > 0).astype(np.float32)
    cv.over('#3a6ac8', ndi.maximum_filter(edge, size=2 if ICON else 3) * ground * 0.85)
    cv.over('#f4f0e8', lines([((x, 0.40), (0.5 + (x - 0.5) * 2.4, 1.02)) for x in np.arange(-0.3, 1.4, 0.1)] +
                           [((XL, y), (XR, y)) for y in (0.46, 0.55, 0.68, 0.86)], mw(0.004, 0.0015)) * ground * 0.35)
    cv.mul(ground, 0.1)
    for x, y in ((0.20, 0.52), (0.44, 0.47), (0.66, 0.58)):                                  # survey flags
        thin(cv, line([(x, y), (x, y - 0.08)], mw(0.008, 0.003)), '#e8e8e8', sh=0.1)
        S(cv, poly([(x, y - 0.08), (x + 0.04, y - 0.065), (x, y - 0.05)]), '#3a6ac8', bv=0.003, sh=0.1, ol=0.3)
    ax = 0.50                                                                                # the soil auger, held by its T-handle
    S(cv, rect(ax - 0.012, 0.61, ax + 0.012, 0.97), '#9aa0a8', bv=0.004, gl=0.7, sh=0.3)
    cv.over('#5a3a2a', lines([((ax - 0.012, y), (ax + 0.012, y + 0.014)) for y in np.arange(0.86, 0.97, 0.022)], mw(0.007, 0.003)))
    S(cv, rrect(ax - 0.09, 0.595, ax + 0.09, 0.625, 0.012), '#e8601a', bv=0.004, gl=0.6, sh=0.3)
    figure(cv, 0.64, 0.96, 0.52, d=-1, pose='hold', coat='#f2f0ea', legs='#e0ded8', hat='spacehelm')   # surveyor
    S(cv, rrect(0.12, 0.86, 0.30, 0.92, 0.025), vgrad('#e8b860', '#7a4a3a', 0.86, 0.92), bv=0.006, gl=0.3, sh=0.3)   # a soil core laid out
    cv.over('#a83a1a', rect(0.18, 0.865, 0.22, 0.915) * 0.8)


@building(TRANS, 'industrial')
def hz_electromethanogenesis_plant(cv):
    gas_sphere(cv, 0.26, 0.34, 0.17)                                                         # two round gas stores
    gas_sphere(cv, 0.74, 0.32, 0.15)
    for i, x in enumerate((0.16, 0.38, 0.62, 0.84)):                                         # row of reactor tanks
        S(cv, union(rect(x - 0.09, 0.56, x + 0.09, 0.86), ell(x, 0.56, 0.09, 0.03)), hgrad('#d8dce2', '#5a6068', x - 0.09, x + 0.09), bv=0.015, gl=0.6, sh=0.4)
        D(cv, rect(x - 0.09, 0.62, x + 0.09, 0.65), '#3a9a5a', gl=0.6)
        D(cv, rect(x - 0.09, 0.79, x + 0.09, 0.82), '#3a9a5a', gl=0.6)
    thin(cv, line([(0.06, 0.58), (0.94, 0.58)], mw(0.014, 0.006)), '#7a8088', sh=0.2)
    bolt = poly([(0.52, 0.64), (0.44, 0.74), (0.50, 0.74), (0.46, 0.83), (0.56, 0.71), (0.50, 0.71), (0.55, 0.64)])
    cv.glow(bolt, '#ffe84a', 0.03, 0.8)
    S(cv, bolt, '#ffe84a', bv=0.004, gl=0.7, sh=0.1, ol=0.4)
    S(cv, rect(0.47, 0.90, 0.53, 0.98), '#5a6068', bv=0.004, gl=0.6, sh=0.3)              # burner, blue flame
    S(cv, ell(0.50, 0.90, 0.05, 0.012), '#3a3e44', bv=0.003, sh=0.1)
    fl = union(ell(0.50, 0.85, 0.035, 0.05), poly([(0.47, 0.85), (0.50, 0.74), (0.53, 0.85)]))
    cv.glow(fl, '#3a8aff', 0.04, 0.9)
    cv.over('#5aa8ff', fl)
    cv.add('#e8f4ff', ell(0.50, 0.86, 0.015, 0.025))


@building(TRANS, 'city', tod='day')
def hz_height_datum_office(cv):
    cv.over(vgrad('#5a8aa8', '#1e4a6a', 0.80, 1.0), band(0.80, 1.02))                      # canal water
    cv.add('#ffffff', lines([((x, 0.86 + (x * 7 % 0.1)), (x + 0.08, 0.86 + (x * 7 % 0.1))) for x in np.arange(XL, XR, 0.17)], mw(0.006, 0.002)) * 0.4)
    S(cv, rect(0.06, 0.10, 0.64, 0.84), vgrad('#c8c4bc', '#8a8680', 0.1, 0.84), bv=0.012, gl=0.2, sh=0.45)   # stone pillar
    cv.over('#6a6660', lines([((0.06, y), (0.64, y)) for y in np.arange(0.22, 0.84, 0.12)] +
                           [((x + (0.0 if int(y / 0.12) % 2 else 0.1), y), (x + (0.0 if int(y / 0.12) % 2 else 0.1), y + 0.12)) for y in np.arange(0.10, 0.82, 0.12) for x in (0.24, 0.44)], mw(0.006, 0.002)) * 0.45)
    cx, cy, r = 0.35, 0.46, 0.17                                                             # the brass benchmark disc
    S(cv, ell(cx, cy, r + 0.02), '#6a6660', bv=0.01, sh=0, depth=-1)
    S(cv, ell(cx, cy, r), rgrad(cx - 0.06, cy - 0.06, r * 1.8, '#fff0a0', '#8a5a10'), bv=0.03, gl=0.9, sh=0.3)
    D(cv, ring(cx, cy, r * 0.78, r * 0.78, mw(0.008, 0.003)), '#8a5a10', ol=0.2)
    S(cv, rect(cx - r * 0.85, cy - 0.008, cx + r * 0.85, cy + 0.008), '#6a4208', bv=0.002, sh=0, ol=0.2)
    D(cv, ell(cx, cy, 0.022), '#a87a20', gl=0.8)
    px = 0.80                                                                                # tide gauge pole in the water
    S(cv, rect(px - 0.035, 0.30, px + 0.035, 0.96), '#f8f8f4', bv=0.006, gl=0.6, sh=0.4)
    for y in np.arange(0.32, 0.96, 0.08):
        D(cv, rect(px - 0.035, y, px + 0.035, y + 0.04), '#1e2a4a', ol=0.1)
    cv.over('#5a8aa8', rect(px - 0.04, 0.82, px + 0.04, 0.97) * 0.6)
    atom(cv, 0.80, 0.16, 0.20, col='#3a8aff')                                                # the atomic clock sign


@wonder(TRANS, 'interior', national=True, people='none', splash=sp_hibernation)
def hz_hibernation_research_institute(cv):
    room(cv, '#1e2a4e', '#121a34', fy=0.86, light=0.06)
    porthole(cv, 0.86, 0.16, 0.06)
    cx, cy, r = 0.50, 0.52, 0.34                                                             # the capsule window
    S(cv, ell(cx, cy, r + 0.05), vgrad('#e8ecf2', '#8a92a0', cy - r, cy + r), bv=0.03, gl=0.7, sh=0.5)
    D(cv, ell(cx, cy, r), rgrad(cx, cy + 0.05, r * 1.2, '#ffe8c8', '#8a6a5a'), depth=-1)
    S(cv, ell(cx, cy + r * 0.55, r * 0.9, r * 0.35) * ell(cx, cy, r), '#f4f0ea', bv=0.03, gl=0.3, sh=0.2, ol=0.0)   # white bedding
    lx, ly = 0.50, 0.58                                                                      # the lemur, curled asleep
    S(cv, ell(lx + 0.02, ly - 0.01, 0.15, 0.11), rgrad(lx - 0.03, ly - 0.07, 0.2, '#b8957a', '#6a4a36'), bv=0.04, gl=0.3, sh=0.35)
    tail = arc(lx + 0.0, ly + 0.01, 0.19, 0.125, -40, 150, 0.075)                            # the thick tail wrapped round the front
    S(cv, tail, hgrad('#a88a70', '#e0c8a8', lx + 0.2, lx - 0.2), bv=0.03, gl=0.3, sh=0.35)
    cv.over('#8a6a50', lines([((lx + 0.19 * math.cos(math.radians(a)), ly + 0.01 + 0.125 * math.sin(math.radians(a))),
                               (lx + 0.23 * math.cos(math.radians(a + 6)), ly + 0.01 + 0.16 * math.sin(math.radians(a + 6)))) for a in range(-20, 140, 24)], mw(0.006, 0.0025)) * tail * 0.6)
    hx, hy = lx - 0.12, ly - 0.03
    S(cv, ell(hx, hy, 0.075, 0.065), rgrad(hx - 0.02, hy - 0.02, 0.09, '#e0ccb4', '#8a6a50'), bv=0.025, gl=0.3, sh=0.3)
    S(cv, ell(hx + 0.045, hy - 0.06, 0.022, 0.026), '#7a5a44', bv=0.01, sh=0.1)              # ear
    D(cv, ell(hx - 0.012, hy - 0.004, 0.026, 0.018), '#4a3020', ol=0.1)                       # dark eye ring, the eye closed
    cv.over('#e8d8c0', arc(hx - 0.012, hy - 0.006, 0.018, 0.010, 20, 160, mw(0.008, 0.003)))
    S(cv, ell(hx - 0.068, hy + 0.012, 0.012), '#2a1a14', bv=0.003, gl=0.6, sh=0, ol=0.3)
    cv.add('#ffffff', arc(cx, cy, r * 0.88, r * 0.88, 205, 245, mw(0.016, 0.006)) * 0.45)
    D(cv, ring(cx, cy, r + 0.025, r + 0.025, mw(0.01, 0.004)), '#5a626c', ol=0.2)
    for a in range(0, 360, 45):
        D(cv, ell(cx + (r + 0.025) * math.cos(math.radians(a)), cy + (r + 0.025) * math.sin(math.radians(a)), 0.012), '#c8ccd4', gl=0.8)


@building(TRANS, 'interior')
def hz_actinide_partitioning_plant(cv):
    room(cv, '#9a9894', '#5a5854', fy=0.90, light=0.1)
    cv.img = np.clip(cv.img * (0.92 + 0.12 * noise(cv.rng, 30, 2)[..., None]), 0, 1)
    for i, (d_, c) in enumerate(((0.0, '#6a6a68'), (0.03, '#5a5a58'), (0.055, '#4a4a48'))):   # thick lead-glass window, stepped frame
        D(cv, rect(0.10 + d_, 0.08 + d_, 0.90 - d_, 0.64 - d_), c, depth=-1)
    win = rect(0.18, 0.16, 0.82, 0.56)
    cv.over(vgrad('#c8c06a', '#6a7030', 0.16, 0.56), win)
    cv.add('#ffffff', poly([(0.24, 0.16), (0.34, 0.16), (0.24, 0.40)]) * 0.18)
    for k in (-1, 1):                                                                        # manipulator arms inside
        x0 = 0.50 + k * 0.22
        thin(cv, line([(x0, 0.16), (x0, 0.30), (0.50 + k * 0.06, 0.40)], mw(0.026, 0.01)), '#5a5a4a', sh=0.2)
        S(cv, poly([(0.50 + k * 0.06, 0.38), (0.50 + k * 0.035, 0.44), (0.50 + k * 0.045, 0.45), (0.50 + k * 0.075, 0.40)]), '#3a3a30', bv=0.004, gl=0.5, sh=0.1)
    v = rrect(0.475, 0.37, 0.525, 0.51, 0.02)                                                # the glowing green vial
    cv.glow(v, '#7aff3a', 0.06, 0.9)
    S(cv, v, vgrad('#e8ffd0', '#4ae82a', 0.37, 0.51), bv=0.01, gl=0.9, sh=0.1, ol=0.4)
    for x in (0.28, 0.72):                                                                   # master handles outside
        thin(cv, line([(x, 0.64), (x, 0.76)], mw(0.022, 0.009)), '#7a7a74', sh=0.3)
        S(cv, rrect(x - 0.05, 0.75, x + 0.05, 0.80, 0.02), '#f2c41a', bv=0.008, gl=0.6, sh=0.35)
    trefoil(cv, 0.50, 0.80, 0.075)


# ===================================================================================== Stellar
@building(STEL, 'space', neb='#3a1a6a')
def hz_fusion_pellet_factory(cv):
    cx, cy = 0.50, 0.68                                                                      # the ring chamber, seen obliquely
    tor = np.clip(ell(cx, cy, 0.42, 0.20) - ell(cx, cy - 0.02, 0.22, 0.08), 0, 1)
    S(cv, tor, vgrad('#f4f4ff', '#4a4a6a', cy - 0.20, cy + 0.20), bv=0.06, gl=0.8, sh=0.5)
    cv.over('#7a6ab0', lines([((cx + 0.42 * math.cos(math.radians(a)), cy + 0.20 * math.sin(math.radians(a))),
                               (cx + 0.22 * math.cos(math.radians(a)), cy - 0.02 + 0.08 * math.sin(math.radians(a)))) for a in range(0, 360, 30)], mw(0.008, 0.003)) * tor * 0.7)
    cv.glow(ell(cx, cy - 0.04, 0.05, 0.04), '#c08aff', 0.12, 1.0)                            # the spark of fusion at its centre
    cv.add('#ffffff', star(cx, cy - 0.04, 0.10, 8, 0.22))
    cv.add('#f0e0ff', ell(cx, cy - 0.04, 0.03))
    tube = rect(cx - 0.05, 0.0, cx + 0.05, cy - 0.12)                                        # the feed tube from above
    cv.over('#c8c8f0', tube * 0.25)
    S(cv, union(rect(cx - 0.055, 0.0, cx - 0.04, cy - 0.12), rect(cx + 0.04, 0.0, cx + 0.055, cy - 0.12)), '#b8b8d0', bv=0.004, gl=0.8, sh=0.3)
    for y in np.arange(0.08, cy - 0.14, 0.075):                                              # tiny shining spheres falling in
        S(cv, ell(cx, y, 0.03), rgrad(cx - 0.01, y - 0.012, 0.04, '#ffffff', '#8a8aa8'), bv=0.012, gl=0.95, sh=0.3)
        cv.add('#ffffff', ell(cx - 0.01, y - 0.011, 0.008))
    for k in (-1, 1):                                                                        # struts
        thin(cv, line([(cx + k * 0.05, 0.22), (cx + k * 0.36, 0.60)], mw(0.014, 0.006)), '#8a8aa8', sh=0.2)


@wonder(STEL, 'deep', people='none')
def hz_project_dragonfly(cv):
    ox, oy = -0.10, 0.82                                                                     # the beam comes from the emitters round Earth
    if WIDE:
        K.planet(cv, ox, oy, 0.08, 'earth')
        for a in range(0, 360, 20):
            glowdot(cv, ox + 0.13 * math.cos(math.radians(a)), oy + 0.05 * math.sin(math.radians(a)), 0.006, '#e0c0ff', 0.9)
    sail = [(0.38, 0.20), (0.92, 0.12), (0.88, 0.70), (0.42, 0.80)]
    beam = poly([(ox, oy - 0.02), (0.38, 0.20), (0.92, 0.12), (0.88, 0.70), (0.42, 0.80), (ox, oy + 0.02)])
    cv.add('#9a5aff', blur(beam, 0.04) * 0.55)
    cv.add('#e8d8ff', blur(poly([(ox, oy - 0.01), (0.50, 0.36), (0.74, 0.56), (ox, oy + 0.01)]), 0.03) * 0.45)
    m = poly(sail)
    S(cv, m, agrad('#ffffff', '#8a86a8', 35), bv=0.008, gl=0.9, sh=0.2, ol=0.4)             # the square silver sail
    cv.add('#8a5aff', blur(ell(0.62, 0.48, 0.30, 0.28), 0.05) * m * 0.30)                    # lit from behind by the beam
    cv.over('#c8c8e0', lines([((0.38 + 0.54 * t, 0.20 - 0.08 * t), (0.42 + 0.46 * t, 0.80 - 0.10 * t)) for t in np.linspace(0.2, 0.8, 4)] +
                           [((0.38 + 0.04 * t, 0.20 + 0.60 * t), (0.92 - 0.04 * t, 0.12 + 0.58 * t)) for t in np.linspace(0.2, 0.8, 4)], mw(0.004, 0.0015)) * m * 0.5)
    cv.add('#ffffff', blur(poly([(0.48, 0.20), (0.62, 0.18), (0.50, 0.60), (0.44, 0.62)]), 0.03) * m * 0.45)
    cv.glow(line(sail + [sail[0]], mw(0.014, 0.005)), '#b080ff', 0.05, 1.0)
    cv.add('#f0e8ff', line(sail + [sail[0]], mw(0.010, 0.004)))
    px, py = 0.65, 0.455                                                                     # the tiny probe at the centre
    S(cv, rect(px - 0.025, py - 0.02, px + 0.025, py + 0.02), '#d8b040', bv=0.006, gl=0.8, sh=0.3)
    cv.add('#ffffff', star(px, py, 0.05, 4, 0.12) * 0.9)


@building(STEL, 'moon', horizon=0.60, sky_body='earth', sky_pos=(0.82, 0.18, 0.08))
def hz_exosphere_watch_station(cv):
    hz = 0.60
    cv.add('#ffb070', blur(band(hz - 0.10, hz), 0.04) * 0.30)                               # the faint glowing haze
    cv.add('#ffc890', blur(ell(0.40, hz - 0.12, 0.40, 0.10), 0.05) * 0.25)
    S(cv, union(rect(0.18, 0.72, 0.60, 0.86), ell(0.39, 0.72, 0.21, 0.17) * band(-9, 0.72)), vgrad('#ffffff', '#9a9a98', 0.55, 0.86), bv=0.03, gl=0.6, sh=0.5)   # domed instrument hut
    D(cv, rect(0.33, 0.76, 0.45, 0.86), '#3a3e44', depth=-1)
    D(cv, ring(0.39, 0.72, 0.21, 0.17, mw(0.008, 0.003)) * band(-9, 0.72), '#c8c8c4', ol=0.1)
    S(cv, ell(0.33, 0.62, 0.03, 0.02), '#2a3a5a', bv=0.004, gl=0.9, sh=0)
    thin(cv, line([(0.74, 0.88), (0.74, 0.26)], mw(0.016, 0.006)), '#c8ccd2', sh=0.3)       # sniffer mast
    S(cv, union(rect(0.70, 0.26, 0.78, 0.40), ell(0.74, 0.26, 0.04, 0.015)), '#e8e8e4', bv=0.008, gl=0.6, sh=0.3)
    S(cv, poly([(0.70, 0.28), (0.62, 0.24), (0.62, 0.34), (0.70, 0.32)]), '#e8a040', bv=0.006, gl=0.6, sh=0.2)   # inlet funnel
    glowdot(cv, 0.74, 0.23, 0.01, '#ff6a2a')
    thin(cv, line([(0.60, 0.80), (0.74, 0.80)], mw(0.008, 0.003)), '#8a8a88', sh=0.1)
    shadow_under(cv, 0.39, 0.86, 0.5)


@wonder(STEL, 'moon', national=True, people='none', splash=sp_lunar_air, horizon=0.62, sky_body='earth', sky_pos=(0.40, 0.24, 0.07))
def hz_lunar_air_commission(cv):
    cv.over(vgrad('#8a8a90', '#4a4a50', 0.62, 1.0), band(0.70, 1.02))                        # floor under the dome
    dome_frame(cv, 0.50, 0.80, 0.56, 0.76, glass='#9ac8ff', a=0.10, n=6)
    gx, gy = 0.72, 0.40                                                                      # lunar globe, a blue haze drawn round it
    S(cv, rect(gx - 0.01, gy + 0.12, gx + 0.01, 0.70), '#b8a060', bv=0.003, sh=0.2)
    S(cv, ell(gx, 0.70, 0.05, 0.015), '#b8a060', bv=0.003, sh=0.2)
    cv.glow(ring(gx, gy, 0.135, 0.135, 0.02), '#5aa8ff', 0.04, 0.8)
    K.planet(cv, gx, gy, 0.12, 'moon')
    cv.add('#7ac0ff', ring(gx, gy, 0.135, 0.135, mw(0.02, 0.008)) * 0.8)
    S(cv, ell(0.46, 0.80, 0.34, 0.10), vgrad('#e8f0f8', '#8aa0b8', 0.70, 0.90), bv=0.02, gl=0.5, sh=0.4)   # round council table
    D(cv, ring(0.46, 0.80, 0.33, 0.095, mw(0.014, 0.006)), GOLD, gl=0.8)
    for a in (200, 240, 300, 340, 20, 160, 90):
        x, y = 0.46 + 0.40 * math.cos(math.radians(a)), 0.80 + 0.13 * math.sin(math.radians(a))
        S(cv, rrect(x - 0.03, y - 0.07, x + 0.03, y, 0.012), '#5a7aa8', bv=0.006, gl=0.4, sh=0.3)


@building(STEL, 'venus')
def hz_dry_ice_quarry(cv):
    frozen_venus(cv, 0.40, snow=('#b8b0d0', '#6a6088'))
    S(cv, poly([(XL, 0.50), (0.10, 0.46), (0.10, 0.52), (0.50, 0.50), (0.50, 0.58), (XR, 0.56), (XR, 0.66), (XL, 0.66)]), vgrad('#ffffff', '#c8c0e0', 0.46, 0.66), bv=0.008, gl=0.3, sh=0.3)   # stepped quarry face
    cv.mul(band(0.66, 0.70), 0.35)
    cv.over('#8a80b0', lines([((XL, 0.52), (0.10, 0.52)), ((0.10, 0.52), (0.50, 0.52)), ((0.50, 0.58), (XR, 0.58))] +
                           [((x, 0.52 if x < 0.5 else 0.58), (x, 0.66)) for x in (0.06, 0.20, 0.34, 0.62, 0.78)], mw(0.008, 0.003)) * 0.7)
    for x, y, s_ in ((0.14, 0.94, 0.26), (0.40, 0.86, 0.16)):                               # giant blocks cut out
        dx, dy = s_ * 0.32, -s_ * 0.24
        S(cv, rect(x - s_ / 2, y - s_, x + s_ / 2, y), vgrad('#ffffff', '#d0c8e8', y - s_, y), bv=0.01, gl=0.5, sh=0.5)
        S(cv, poly([(x - s_ / 2, y - s_), (x - s_ / 2 + dx, y - s_ + dy), (x + s_ / 2 + dx, y - s_ + dy), (x + s_ / 2, y - s_)]), '#fcfaff', bv=0.006, gl=0.6, sh=0.1)
        S(cv, poly([(x + s_ / 2, y - s_), (x + s_ / 2 + dx, y - s_ + dy), (x + s_ / 2 + dx, y + dy), (x + s_ / 2, y)]), '#9488c0', bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(0.60, 0.50, 0.96, 0.70), vgrad('#6a6a76', '#2a2a32', 0.50, 0.70), bv=0.015, gl=0.5, sh=0.45)   # the saw machine, dark grey
    S(cv, rect(0.58, 0.70, 0.98, 0.80), '#1e1e24', bv=0.01, gl=0.3, sh=0.4)
    for x in np.arange(0.62, 0.96, 0.06):
        D(cv, ell(x, 0.75, 0.022), '#4a4a52', gl=0.4)
    D(cv, rect(0.82, 0.54, 0.92, 0.62), '#3a4a6a', gl=0.8)
    S(cv, line([(0.70, 0.58), (0.62, 0.70)], 0.05), '#3a3a42', bv=0.008, gl=0.5, sh=0.3)
    bx, by, br = 0.62, 0.74, 0.16                                                            # big circular blade cutting the plain
    m = ell(bx, by, br) * band(-9, 0.86)
    S(cv, m, rgrad(bx - 0.05, by - 0.06, 0.22, '#f4f4fa', '#6a6a7a'), bv=0.02, gl=0.9, sh=0.3)
    cv.over('#5a5a6a', np.clip(star(bx, by, br * 1.04, 28, 0.93) - ell(bx, by, br * 0.94), 0, 1) * band(-9, 0.86))
    D(cv, ell(bx, by, 0.04), '#3a3a42', gl=0.5)
    cv.over('#3a3448', rect(XL, 0.86, XR, 0.875) * (XN > bx - br - 0.02) * (XN < bx + br + 0.02))
    for x, y, s_ in ((0.48, 0.84, 0.08), (0.74, 0.86, 0.07), (0.56, 0.66, 0.06), (0.30, 0.74, 0.05)):   # cold vapour curling off
        K.puff(cv, x, y, s_, 4, col='#f8f4ff', drift=(-0.02, -0.04), a=0.75)


@wonder(STEL, 'venus', national=True, people='none', splash=sp_burial)
def hz_carbon_ice_burial_authority(cv):
    frozen_venus(cv, 0.40)
    for r_, y in enumerate((0.47, 0.54, 0.64, 0.78)):                                        # rows of orange survey flags on the white plain
        s_ = 0.5 + r_ * 0.35
        for k in range(7):
            x = 0.36 + r_ * 0.10 + k * 0.10 * s_
            if x > 0.94:
                continue
            thin(cv, line([(x, y), (x, y - 0.07 * s_)], mw(0.008, 0.003)), '#2a2a30', sh=0.1)
            S(cv, poly([(x, y - 0.07 * s_), (x + 0.045 * s_, y - 0.058 * s_), (x, y - 0.044 * s_)]), '#ff7a1a', bv=0.003, sh=0.1, ol=0.3)
    edge = [(XL, 0.52), (0.30, 0.56), (0.62, 1.02)]
    blanket = poly(edge + [(XL, 1.02)])                                                      # dark insulating blanket over the snow
    cv.over(vgrad('#3a3a44', '#16161c', 0.5, 1.0), blanket)
    zz = 1.0 / np.maximum(YN - 0.40, 0.03)                                                   # the quilting of the foil, in perspective, with a sheen
    qu = np.abs(np.sin((XN - 0.30) * zz * 2.6)) * np.abs(np.sin(zz * 2.1 + 0.4))
    cv.add('#8a90b8', blanket * np.clip(qu - 0.35, 0, 1).astype(np.float32) * 0.24)
    cv.over('#0a0a10', blanket * np.clip(0.16 - qu, 0, 1).astype(np.float32) * 3.6)
    ends_ = ((0.285, 0.535, 0.030), (0.640, 1.060, 0.082))                                    # the roll being laid out: thinner in the distance
    roll = KP.tube([(ends_[0][0], ends_[0][1]), (0.445, 0.770), (ends_[1][0], ends_[1][1])], [0.070, 0.112, 0.170], 0)
    S(cv, roll, '#4a4a58', bv=0.045, gl=0.7, sh=0.5)
    cv.add('#c8ccf0', blur(KP.tube([(0.300, 0.520), (0.462, 0.742), (0.665, 1.03)], [0.008, 0.016, 0.026], 0), 0.006) * roll * 0.45)
    ex_, ey_ = 0.283, 0.530
    S(cv, rot(ell(ex_, ey_, 0.036, 0.029), 35, ex_, ey_), '#6e6e7e', bv=0.008, gl=0.5, sh=0.1)
    cv.over('#1a1a22', rot(union(ring(ex_, ey_, 0.024, 0.019, mw(0.007, 0.003)), ring(ex_, ey_, 0.012, 0.009, mw(0.007, 0.003))), 35, ex_, ey_) * 0.9)
    for (x, y, s_) in ((0.50, 0.605, 0.62), (0.82, 0.885, 1.15)):                              # crawlers push it: tracks, a cab with a lit window, a blade
        q = lambda a, b: (x + a * s_, y + b * s_)
        trk = rrect(*q(-0.085, -0.045), *q(0.125, 0.030), 0.034 * s_)
        S(cv, trk, '#22222a', bv=0.010 * s_, gl=0.3, sh=0.5)
        for a in (-0.052, -0.006, 0.042, 0.090):
            D(cv, ell(*q(a, -0.007), 0.0195 * s_), '#7a7e8c', gl=0.6)
            cv.over('#22222a', ell(*q(a, -0.007), 0.0075 * s_))
        S(cv, KP.robe_m([q(-0.070, -0.050), q(-0.055, -0.105), q(0.095, -0.105), q(0.120, -0.050)]), vgrad('#f0a030', '#a85a14', y - 0.105 * s_, y - 0.05 * s_), bv=0.010 * s_, gl=0.5, sh=0.35)
        S(cv, KP.robe_m([q(-0.030, -0.100), q(-0.018, -0.165), q(0.052, -0.165), q(0.062, -0.100)]), '#e8e4dc', bv=0.010 * s_, gl=0.5, sh=0.25)
        win = poly([q(-0.018, -0.110), q(-0.009, -0.152), q(0.022, -0.152), q(0.022, -0.110)])
        cv.glow(win, '#ffd890', 0.02 * s_, 0.6)
        D(cv, win, '#ffe6b0', gl=0.8)
        S(cv, KP.robe_m([q(-0.128, 0.026), q(-0.118, -0.070), q(-0.098, -0.070), q(-0.104, 0.026)]), '#c8ccd6', bv=0.006 * s_, gl=0.7, sh=0.3)      # the blade
        thin(cv, line([q(-0.098, -0.02), q(-0.05, -0.02)], 0.012 * s_), '#5a5e6a', sh=0.1)
        glowdot(cv, *q(0.020, -0.180), 0.011 * s_, '#ff8a2a')
        lamp = q(-0.062, -0.088)
        cv.add('#fff0c8', blur(poly([lamp, q(-0.34, -0.10), q(-0.34, 0.05)]), 0.02) * 0.35)
        glowdot(cv, lamp[0], lamp[1], 0.008 * s_, '#fff4d0')


@building(STEL, 'interior')
def hz_spacecraft_conservation_workshop(cv):
    room(cv, '#c8b49a', '#7a6a58', fy=0.86, light=0.25)
    strip_window(cv, 0.08, 0.05, 0.92, 0.12)
    for x in (0.25, 0.75):
        cv.add('#ffe8c0', blur(poly([(x - 0.04, 0.15), (x + 0.04, 0.15), (x + 0.16, 0.90), (x - 0.16, 0.90)]), 0.04) * 0.2)
    cx, cy = 0.50, 0.52
    S(cv, ring(cx, cy, 0.38, 0.33, mw(0.04, 0.016)), '#eeeae2', bv=0.01, gl=0.6, sh=0.35)  # the cradle ring
    for a in range(0, 360, 60):                                                              # soft-lit work arms
        x0, y0 = cx + 0.38 * math.cos(math.radians(a + 30)), cy + 0.33 * math.sin(math.radians(a + 30))
        x1, y1 = cx + 0.22 * math.cos(math.radians(a + 30)), cy + 0.19 * math.sin(math.radians(a + 30))
        thin(cv, line([(x0, y0), (x1, y1)], mw(0.02, 0.008)), '#d8d4cc', sh=0.2)
        glowdot(cv, x1, y1, 0.014, '#ffe0a0', 0.8)
    S(cv, rect(0.37, 0.36, 0.63, 0.66), rgrad(0.42, 0.40, 0.34, '#fff0a0', '#9a6a10'), bv=0.02, gl=0.8, sh=0.45)   # old box satellite, gold foil
    cv.over('#b08020', lines([((0.37, 0.44), (0.63, 0.46)), ((0.40, 0.36), (0.42, 0.66)), ((0.37, 0.58), (0.63, 0.56))], mw(0.006, 0.002)) * 0.5)
    for k in (-1, 1):                                                                        # folded solar panels
        for j in range(3):
            x = 0.50 + k * (0.15 + j * 0.035)
            S(cv, poly([(x - 0.015, 0.38 + j * 0.01), (x + 0.015, 0.40 + j * 0.01), (x + 0.015, 0.64 - j * 0.01), (x - 0.015, 0.62 - j * 0.01)]), '#2a4aa8', bv=0.004, gl=0.7, sh=0.2, ol=0.5)
    thin(cv, line([(0.50, 0.36), (0.50, 0.24)], mw(0.01, 0.004)), '#c8ccd2', sh=0.1)
    S(cv, ell(0.50, 0.23, 0.06, 0.025), '#f4f4f0', bv=0.006, gl=0.7, sh=0.2)


@building(STEL, 'orbit', body='earth', limb_y=0.92)
def hz_slow_cargo_terminal(cv):
    cv.add('#3a5a9a', blur(band(-0.2, 0.5), 0.1) * 0.25)
    cx, cy = 0.16, 0.62                                                                      # the docking hub, end-on
    S(cv, ell(cx, cy, 0.22), rgrad(cx - 0.07, cy - 0.07, 0.28, '#f4f6f8', '#4a5260'), bv=0.03, gl=0.7, sh=0.5)
    S(cv, ring(cx, cy, 0.14, 0.14, mw(0.035, 0.014)), '#f08a2a', bv=0.006, gl=0.7, sh=0.2)
    D(cv, ell(cx, cy, 0.10), '#1a1e28', depth=-1)
    glowdot(cv, cx, cy, 0.02, '#ffd080')
    path = bez3((0.30, 0.56), (0.50, 0.38), (0.70, 0.46), (0.94, 0.10), n=30)               # curved dotted path
    for i, (x, y) in enumerate(path[::2]):
        cv.add('#ffb060', ell(x, y, 0.007) * 0.9)
    pods = [(0.38, 0.50, 0.14), (0.53, 0.42, 0.115), (0.67, 0.40, 0.095), (0.78, 0.30, 0.075), (0.87, 0.19, 0.058)]
    for i in range(len(pods) - 1):
        thin(cv, line([pods[i][:2], pods[i + 1][:2]], mw(0.008, 0.003)), '#9aa0a8', sh=0.1)
    for x, y, s_ in pods:                                                                    # plain cargo pods
        S(cv, rrect(x - s_ * 0.6, y - s_ * 0.4, x + s_ * 0.6, y + s_ * 0.4, s_ * 0.1), vgrad('#d8dce2', '#6a707a', y - s_ * 0.4, y + s_ * 0.4), bv=0.008, gl=0.5, sh=0.4)
        D(cv, rect(x - s_ * 0.6, y - s_ * 0.08, x + s_ * 0.6, y + s_ * 0.08), '#e8802a', ol=0.2)


@building(STEL, 'interior')
def hz_nuclear_waste_fund_office(cv):
    room(cv, '#4a5868', '#2a323c', fy=0.80, light=0.15)
    x0, x1, top, base = 0.08, 0.62, 0.40, 0.88                                               # heavy steel strongbox
    S(cv, rect(x0, top, x1, base), vgrad('#c8ced6', '#5a626c', top, base), bv=0.02, gl=0.5, sh=0.5)
    S(cv, poly([(x0, top), (x0 + 0.10, top - 0.16), (x1 + 0.10, top - 0.16), (x1, top)]), '#e0e4ea', bv=0.012, gl=0.6, sh=0.2)   # the lid
    S(cv, poly([(x1, top), (x1 + 0.10, top - 0.16), (x1 + 0.10, base - 0.16), (x1, base)]), '#6a727c', bv=0.012, gl=0.3, sh=0.2)
    D(cv, rect(x0, top, x1, top + 0.06), '#8a929c', gl=0.6)
    for x in np.arange(x0 + 0.03, x1, 0.05):
        D(cv, ell(x, top + 0.03, 0.008), '#d8dce2', gl=0.9, ol=0.2)
        D(cv, ell(x, base - 0.03, 0.008), '#d8dce2', gl=0.9, ol=0.2)
    trefoil(cv, 0.35, 0.64, 0.14)
    for k, x in enumerate((0.74, 0.86)):                                                     # stacks of gold coins
        n = 7 - 2 * k
        for i in range(n):
            y = 0.88 - i * 0.035
            S(cv, ell(x, y, 0.065, 0.022), rgrad(x - 0.02, y - 0.01, 0.08, '#fff0a0', '#a87a10'), bv=0.006, gl=0.8, sh=0.25)


@building(STEL, 'moon', horizon=0.30, sky_body=None)
def hz_cold_trap_station(cv):
    rim = poly([(XL, 0.50), (0.30, 0.46), (0.60, 0.50), (XR, 0.44), (XR, 1.02), (XL, 1.02)])  # crater rim, the bowl below in black
    cv.over(vgrad('#14141a', '#020204', 0.46, 1.0), rim)
    cv.add('#d8c8a0', blur(poly([(XL, 0.50), (0.30, 0.46), (0.60, 0.50), (XR, 0.44), (XR, 0.47), (0.60, 0.53), (0.30, 0.49), (XL, 0.53)]), 0.004) * 0.6)
    rng = cv.rng
    for _ in range(int(90 * (XMAX - XMIN))):                                                 # frost sparkles in the shadow
        x, y = randx(rng), 0.62 + 0.36 * rng.random()
        cv.add('#e8f4ff', ell(x, y, 0.003 + 0.004 * rng.random()) * (0.4 + 0.6 * rng.random()))
    for x, y in ((0.30, 0.86), (0.62, 0.80), (0.48, 0.70)):
        cv.add('#ffffff', star(x, y, 0.03, 4, 0.15))
    sx = 0.62                                                                                # the lit station on the rim
    S(cv, union(rect(sx - 0.16, 0.36, sx + 0.10, 0.50), ell(sx - 0.03, 0.36, 0.13, 0.05) * band(-9, 0.36)), vgrad('#f4f0e8', '#8a8a88', 0.30, 0.50), bv=0.015, gl=0.6, sh=0.4)
    S(cv, rect(sx + 0.10, 0.42, sx + 0.24, 0.50), '#d8d4cc', bv=0.01, gl=0.5, sh=0.35)
    for x in (sx - 0.12, sx - 0.06, sx, sx + 0.06, sx + 0.14, sx + 0.20):
        glowdot(cv, x, 0.44, 0.011, '#ff9a2a', 1.0)
    thin(cv, line([(sx - 0.20, 0.24), (sx - 0.20, 0.50)], mw(0.01, 0.004)), '#c8c8c4', sh=0.2)
    glowdot(cv, sx - 0.20, 0.23, 0.009, '#ff3a2a', 1.0)
    cab = bez3((sx - 0.12, 0.50), (sx - 0.20, 0.62), (0.36, 0.70), (0.30, 0.92), n=24)      # cable down into the black
    S(cv, line(cab, mw(0.016, 0.006)), '#e88a3a', bv=0.003, gl=0.6, sh=0, ol=0.4)
    cv.glow(ell(0.30, 0.92, 0.025), '#ff9a2a', 0.05, 0.9)
    cv.add('#ffe0b0', blur(poly([(0.24, 0.92), (0.36, 0.92), (0.46, 1.02), (0.14, 1.02)]), 0.02) * 0.4)


@building(STEL, 'interior')
def hz_radioprotectant_pharmacy(cv):
    room(cv, '#e4ecf4', '#9aa8b8', fy=0.80, light=0.2)
    porthole(cv, 0.84, 0.20, 0.10, body='earth')
    S(cv, rect(0.30, 0.30, 0.70, 0.80), vgrad('#7a9ac8', '#3a5a8a', 0.30, 0.80), bv=0.02, gl=0.5, sh=0.45)   # the press body
    S(cv, poly([(0.26, 0.08), (0.62, 0.08), (0.54, 0.30), (0.34, 0.30)]), '#e8ecf0', bv=0.012, gl=0.6, sh=0.4)   # hopper
    trefoil(cv, 0.44, 0.18, 0.08)
    D(cv, rect(0.34, 0.36, 0.66, 0.52), '#1e2a3a', depth=-1)                                 # press window: ram and die
    S(cv, rect(0.46, 0.36, 0.54, 0.45), '#c8ccd4', bv=0.004, gl=0.8, sh=0.2)
    S(cv, rect(0.38, 0.48, 0.62, 0.51), '#9aa0a8', bv=0.003, gl=0.6, sh=0.1)
    S(cv, ell(0.50, 0.47, 0.035, 0.012), '#ffffff', bv=0.003, gl=0.9, sh=0.1)
    S(cv, poly([(0.62, 0.66), (0.96, 0.78), (0.96, 0.84), (0.62, 0.72)]), '#c8ccd4', bv=0.006, gl=0.6, sh=0.4)   # chute
    S(cv, rect(0.04, 0.84, 0.96, 0.94), '#d8dee6', bv=0.008, gl=0.5, sh=0.4)                # tray of white tablets
    for i, x in enumerate(np.arange(0.10, 0.94, 0.11)):
        y = 0.87 + (0.03 if i % 2 else 0.0)
        S(cv, ell(x, y, 0.045, 0.022), '#ffffff', bv=0.012, gl=0.7, sh=0.25, ol=0.45)
        cv.over('#3a6ac8', poly([(x - 0.014, y - 0.012), (x + 0.014, y - 0.012), (x + 0.014, y + 0.0), (x, y + 0.012), (x - 0.014, y + 0.0)]) * 0.85)
    for x, y in ((0.74, 0.70), (0.84, 0.74)):
        S(cv, ell(x, y, 0.035, 0.018), '#ffffff', bv=0.01, gl=0.7, sh=0.2, ol=0.45)


@building(STEL, 'town', tod='night')
def hz_pulsar_clock_tower(cv):
    sx, sy = 0.80, 0.16                                                                      # the pulsar and its rings
    for i, r in enumerate((0.05, 0.09, 0.13)):
        cv.add('#8ae8ff', ring(sx, sy, r, r, mw(0.008, 0.003)) * (0.8 - i * 0.2))
    glowdot(cv, sx, sy, 0.016, '#e0f8ff', 1.0)
    cx, w, top, base = 0.44, 0.30, 0.34, 1.0                                                 # brick tower
    S(cv, rect(cx - w / 2, top, cx + w / 2, base), hgrad('#c86a48', '#6a2a1a', cx - w / 2, cx + w / 2), bv=0.012, gl=0.2, sh=0.45)
    cv.over('#5a2414', lines([((cx - w / 2, y), (cx + w / 2, y)) for y in np.arange(top + 0.02, base, 0.024)], mw(0.004, 0.0015)) * 0.35)
    for y in (0.66, 0.84):
        D(cv, union(rect(cx - 0.035, y, cx + 0.035, y + 0.10), ell(cx, y, 0.035)), '#1a1a2a', depth=-1)
    S(cv, rect(cx - w / 2 - 0.02, top - 0.03, cx + w / 2 + 0.02, top + 0.01), '#8a3a24', bv=0.006, sh=0.3)
    S(cv, poly([(cx - 0.12, top - 0.03), (cx - 0.08, top - 0.13), (cx + 0.08, top - 0.13), (cx + 0.12, top - 0.03)]), '#4a8a6a', bv=0.01, gl=0.5, sh=0.3)   # copper helmet
    S(cv, union(ell(cx, top - 0.17, 0.05, 0.05), poly([(cx - 0.02, top - 0.20), (cx, top - 0.30), (cx + 0.02, top - 0.20)])), '#5a9a7a', bv=0.008, gl=0.6, sh=0.2)
    clock_r = 0.10
    cv.glow(ell(cx, 0.48, clock_r), '#ffd870', 0.06, 0.6)                                    # the clock face
    S(cv, ell(cx, 0.48, clock_r), '#fff4d8', bv=0.02, gl=0.6, sh=0.2)
    S(cv, ring(cx, 0.48, clock_r, clock_r, mw(0.018, 0.007)), GOLD, bv=0.004, gl=0.8, sh=0)
    for a, L in ((-60, 0.55), (30, 0.8)):
        aa = math.radians(a)
        cv.over('#2a2a2a', line([(cx, 0.48), (cx + math.cos(aa) * clock_r * L, 0.48 + math.sin(aa) * clock_r * L)], mw(0.012, 0.005)))
    K.dish(cv, cx + 0.12, top - 0.03, 0.14, ang=-40)                                         # small radio dish at the top


@building(STEL, 'field')
def hz_astrometric_catalogue_office(cv):
    S(cv, rect(0.08, 0.06, 0.92, 0.66), '#1a2a5a', bv=0.01, gl=0.3, sh=0.4)                # the star chart
    cv.over('#4a6aa8', lines([((x, 0.06), (x, 0.66)) for x in np.arange(0.16, 0.92, 0.12)] + [((0.08, y), (0.92, y)) for y in np.arange(0.14, 0.66, 0.12)], mw(0.004, 0.0015)) * rect(0.08, 0.06, 0.92, 0.66) * 0.6)
    for x, y, r in ((0.22, 0.20, 0.008), (0.36, 0.50, 0.007), (0.70, 0.18, 0.009), (0.80, 0.52, 0.007), (0.30, 0.34, 0.005), (0.62, 0.58, 0.005), (0.86, 0.30, 0.006)):
        glowdot(cv, x, y, r, '#ffffff', 0.9)
    sx, sy = 0.56, 0.34                                                                      # target star with crosshairs
    glowdot(cv, sx, sy, 0.016, '#fff8e0', 1.0)
    cv.over(GOLD, ring(sx, sy, 0.10, 0.10, mw(0.010, 0.004)))
    cv.over(GOLD, lines([((sx - 0.16, sy), (sx - 0.04, sy)), ((sx + 0.04, sy), (sx + 0.16, sy)), ((sx, sy - 0.16), (sx, sy - 0.04)), ((sx, sy + 0.04), (sx, sy + 0.16))], mw(0.008, 0.003)))
    pa = Z()                                                                                 # the parallax ellipse, dashed
    for a in range(0, 360, 30):
        pa = union(pa, arc(sx, sy, 0.055, 0.03, a, a + 18, mw(0.008, 0.003)))
    cv.over('#ffd060', pa)
    S(cv, rect(0.12, 0.70, 0.88, 0.80), '#f2ead6', bv=0.006, gl=0.3, sh=0.3)              # thick bound catalogue
    cv.over('#c8bca0', lines([((0.13, y), (0.87, y)) for y in np.arange(0.715, 0.80, 0.012)], mw(0.004, 0.0015)) * 0.6)
    S(cv, rect(0.10, 0.80, 0.90, 0.88), '#7a1e1e', bv=0.012, gl=0.5, sh=0.45)
    S(cv, rect(0.10, 0.66, 0.90, 0.71), '#8a2424', bv=0.01, gl=0.5, sh=0.3)
    D(cv, union(rect(0.20, 0.81, 0.24, 0.87), rect(0.76, 0.81, 0.80, 0.87)), GOLD, gl=0.8)


@building(STEL, 'space', stars=90)
def hz_stellar_flare_watch(cv):
    cx, cy, r = 0.30, 0.68, 0.38                                                             # the red dwarf, filling the lower left
    cv.glow(ell(cx, cy, r), '#ff3a1a', 0.08, 0.8)
    S(cv, ell(cx, cy, r), rgrad(cx + 0.05, cy - 0.08, r * 1.3, '#ff8a4a', '#6a0a04'), bv=0.05, gl=0.2, sh=0, ol=0.3)
    cv.img = np.clip(cv.img * (1 - 0.25 * noise(cv.rng, 14, 2)[..., None] * ell(cx, cy, r)[..., None]), 0, 1)
    fa = math.radians(-38)                                                                   # the flare on the upper-right limb
    fx, fy = cx + r * math.cos(fa), cy + r * math.sin(fa)
    ux, uy = math.cos(fa), math.sin(fa)
    plume = poly([(fx - uy * 0.05, fy + ux * 0.05), (fx + ux * 0.40 - uy * 0.20, fy + uy * 0.40 + ux * 0.20),
                  (fx + ux * 0.40 + uy * 0.20, fy + uy * 0.40 - ux * 0.20), (fx + uy * 0.05, fy - ux * 0.05)])
    cv.add('#ffc890', blur(plume, 0.05) * 0.6)                                               # a broad fan of hot plasma outward
    for k, (da, hh) in enumerate(((-0.22, 0.07), (-0.08, 0.10), (0.08, 0.08), (0.20, 0.06))):   # low bright arcs along the limb
        A = (cx + r * math.cos(fa + da - 0.06), cy + r * math.sin(fa + da - 0.06))
        B = (cx + r * math.cos(fa + da + 0.06), cy + r * math.sin(fa + da + 0.06))
        u2 = (math.cos(fa + da), math.sin(fa + da))
        loop = bez3(A, (A[0] + u2[0] * hh, A[1] + u2[1] * hh), (B[0] + u2[0] * hh, B[1] + u2[1] * hh), B, n=16)
        cv.glow(line(loop, 0.015), '#ff8a3a', 0.02, 0.6)
        cv.over('#ffb060', line(loop, mw(0.009, 0.004)) * 0.9)
    cv.glow(rot(ell(fx, fy, 0.05, 0.11), -math.degrees(fa), fx, fy), '#ffffff', 0.10, 1.0)   # the white flash, along the limb
    cv.add('#ffffff', rot(ell(fx, fy, 0.035, 0.09), -math.degrees(fa), fx, fy))
    px, py, pr = 0.80, 0.22, 0.08                                                            # lone planet, its rim glowing toward the star
    K.planet(cv, px, py, pr, 'rock', light=(-0.6, 0.6))
    cv.add('#ffc0a0', arc(px, py, pr * 1.05, pr * 1.05, 80, 220, mw(0.014, 0.006)))
    cv.glow(arc(px, py, pr * 1.05, pr * 1.05, 80, 220, mw(0.014, 0.006)), '#ff8a5a', 0.03, 0.8)


@building(STEL, 'interior')
def hz_long_term_trust_office(cv):
    room(cv, '#3a5244', '#5a3a22', fy=0.62, light=0.2)
    cv.over(vgrad('#8a5a32', '#4a2a14', 0.62, 1.0), band(0.62, 1.02))                      # desk top
    cv.over('#3a200e', lines([((XL, y), (XR, y + 0.01)) for y in np.arange(0.66, 1.0, 0.05)], mw(0.004, 0.0015)) * 0.35)
    scroll(cv, 0.32, 0.70, 0.50, col='#f2e6c4', ang=-8, ink='#8a6a4a')                       # rolled will with a red wax seal
    S(cv, ell(0.36, 0.80, 0.055), rgrad(0.34, 0.78, 0.07, '#f05a4a', '#8a1010'), bv=0.02, gl=0.7, sh=0.4)
    D(cv, star(0.36, 0.80, 0.03, 6, 0.6), '#a81a14', ol=0.2)
    thin(cv, line([(0.30, 0.74), (0.33, 0.80)], mw(0.012, 0.005)), '#a81a14', sh=0.1)
    hx, hy = 0.74, 0.86                                                                      # heap of gold coins
    for i, (dx, dy) in enumerate(((-0.12, 0.02), (0.12, 0.02), (-0.06, -0.02), (0.06, -0.02), (0.0, 0.03), (-0.02, -0.06), (0.05, -0.07), (0.0, -0.10))):
        S(cv, ell(hx + dx, hy + dy, 0.06, 0.025), rgrad(hx + dx - 0.02, hy + dy - 0.01, 0.07, '#fff0a0', '#a87a10'), bv=0.008, gl=0.8, sh=0.25)
    thin(cv, line([(hx, hy - 0.10), (hx - 0.01, 0.30)], mw(0.016, 0.007)), '#6a4a2a', sh=0.2)   # oak sapling
    for x, y, a in ((hx - 0.07, 0.36, 35), (hx + 0.06, 0.32, -35), (hx - 0.06, 0.52, 25), (hx + 0.06, 0.48, -30), (hx - 0.01, 0.24, 0)):
        thin(cv, line([(hx - 0.005, y + 0.03), (x, y)], mw(0.008, 0.003)), '#6a4a2a', sh=0.1)
        lobes = union(ell(x, y, 0.016, 0.05), *[ell(x + k * 0.018, y + t, 0.014, 0.012) for k in (-1, 1) for t in (-0.026, 0.0, 0.026)])
        S(cv, rot(lobes, a, x, y), '#4a9a3a', bv=0.01, gl=0.4, sh=0.3)
        cv.over('#2a6a20', rot(line([(x, y - 0.035), (x, y + 0.035)], mw(0.006, 0.002)), a, x, y) * 0.6)


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fs', procs=3)
