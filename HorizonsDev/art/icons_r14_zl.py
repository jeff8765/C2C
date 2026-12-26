"""Round 14 "Cavalcade" - batch ZL (Part II infill, Atomic era): 39 ordinary-building button icons of
content/r14/staging/ZL/art_ZL.tsv. Painter r14-art-f1, 2026-12-05. Icons only (no splashes).

    python icons_r14_zl.py [ids] --procs 4          -> out/r14_zl/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke, spread_tree                 # noqa: F401
from icons_r12_ke import water, foam, rocks, reeds                              # noqa: F401
from icons_r8_world_b import tufts                                              # noqa: F401
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'atomic'


# ===================================================================================== helpers
def ramp(v0, v1, a0=0.0, a1=1.0, axis='y'):
    """A scalar mask ramp from a0 at v0 to a1 at v1 along y (or x)."""
    g = YN if axis == 'y' else XN
    return a0 + (a1 - a0) * np.clip((g - v0) / (v1 - v0), 0, 1)


def room(cv, wall_top, wall_bot, fy=0.76, f_top='#5a5a5a', f_bot='#2a2a2a'):
    """A plain room: wall gradient down to the floor line fy, floor below."""
    cv.fill(vgrad(wall_top, wall_bot, 0.0, fy))
    cv.over(vgrad(f_top, f_bot, fy, 1.0), band(fy, 1.02))
    cv.over(darken(f_top, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)


def screen(cv, x0, y0, x1, y1, scr='#081830', bezel='#2a2e36', glow='#3aa0ff'):
    S(cv, rrect(x0, y0, x1, y1, 0.01), bezel, bv=0.008, gl=0.3, sh=0.3)
    m = rect(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012)
    cv.over(scr, m)
    cv.glow(m, glow, 0.02, 0.25)
    return m


def net_graph(cv, m, x0, y0, x1, y1, col='#5aff9a', alarm=None, n=6):
    rng = cv.rng
    pts = [(x0 + (x1 - x0) * (0.15 + 0.7 * rng.random()), y0 + (y1 - y0) * (0.15 + 0.7 * rng.random())) for _ in range(n)]
    segs = [(pts[i], pts[j]) for i in range(n) for j in range(i + 1, n) if (i + j) % 3 != 0]
    cv.over(col, lines(segs, mw(0.006, 0.002)) * m * 0.8)
    for p in pts:
        cv.over(lighten(col, 0.3), ell(p[0], p[1], mw(0.012, 0.005)) * m)
    if alarm:
        glowdot(cv, pts[0][0], pts[0][1], mw(0.016, 0.007), alarm, 0.9)


def back_head(cv, x, y, s, coat='#1a2030', hair='#14100c'):
    """An operator seen from behind: shoulders and head, s = head-to-desk height."""
    S(cv, union(rrect(x - s * 0.45, y - s * 0.35, x + s * 0.45, y + s * 0.2, s * 0.2)), coat, bv=0.01, gl=0.15, sh=0.3)
    S(cv, ell(x, y - s * 0.55, s * 0.22, s * 0.26), hair, bv=0.01, gl=0.2, sh=0.2)


def back_head(cv, x, y, s, coat='#1a2030', hair='#14100c'):  # noqa: F811  (December 2026: the older one above stays as reference)
    KP.bust(cv, x, y - s * 0.20, s * 0.9, s * 0.45, x, y - s * 0.58, s * 0.225, coat, KP._rng(cv, 983 + int(x * 100)).choice(SKINS), hair, 'hair', sh=0.3, ol=0.5)


def dashes(pts, w, on=0.03, off=0.02):
    """A dashed line mask along a polyline."""
    segs = []
    for (a, b) in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        t = 0.0
        while t < L:
            t1 = min(L, t + on)
            segs.append(((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L),
                         (a[0] + (b[0] - a[0]) * t1 / L, a[1] + (b[1] - a[1]) * t1 / L)))
            t += on + off
    return lines(segs, w)


def hull(cv, x0, x1, wl, h, col, d=1, deck=None):
    """A plain steel hull in side view, bow toward d."""
    bow, stern = (x1, x0) if d > 0 else (x0, x1)
    m = poly([(stern, wl - h), (bow + d * h * 0.6, wl - h * 1.2), (bow - d * h * 0.3, wl + h * 0.3), (stern + d * h * 0.2, wl + h * 0.3)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), wl - h, wl + h * 0.3), bv=0.01, gl=0.35, sh=0.2)
    return m


def receipt_lens(cv, cx, cy, s, col='#1e7a4a'):
    """A shop receipt (a paper strip with a torn edge and printed lines) under a magnifying glass."""
    x0, x1, y0, y1 = cx - s * 0.26, cx + s * 0.10, cy - s * 0.40, cy + s * 0.32
    teeth = [(x1 - (x1 - x0) * i / 6.0, y1 + (s * 0.04 if i % 2 else 0)) for i in range(7)]
    S(cv, poly([(x0, y0), (x1, y0)] + teeth), '#fbfaf4', bv=0.004, gl=0.2, sh=0.3, ol=0.6)
    cv.over('#5a5a60', lines([((x0 + s * 0.05, y), (x1 - s * (0.05 if k % 3 else 0.14), y)) for k, y in enumerate(np.linspace(y0 + s * 0.08, y1 - s * 0.06, 6))], mw(0.008, 0.003)) * 0.8)
    lx, ly, r = cx + s * 0.06, cy - s * 0.02, s * 0.2
    thin(cv, line([(lx + r * 0.7, ly + r * 0.7), (cx + s * 0.38, cy + s * 0.40)], mw(0.03, 0.012)), col, sh=0.3)
    cv.over('#cfe8f4', ell(lx, ly, r) * 0.45)
    cv.add('#ffffff', ell(lx - r * 0.3, ly - r * 0.3, r * 0.3, r * 0.2) * 0.5)
    S(cv, ring(lx, ly, r, r, mw(0.022, 0.009)), col, bv=0.006, gl=0.6, sh=0.2)


def lattice(cv, top, bot, n, col, w=0.012, cross=True):
    """A lattice girder between two polylines top/bot (lists of 2 points each): chords, posts and X braces."""
    (ax, ay), (bx, by) = top
    (cx_, cy_), (dx, dy) = bot
    segs = [top, bot]
    for i in range(n + 1):
        t = i / n
        p = (ax + (bx - ax) * t, ay + (by - ay) * t)
        q = (cx_ + (dx - cx_) * t, cy_ + (dy - cy_) * t)
        segs.append((p, q))
        if cross and i < n:
            t2 = (i + 1) / n
            p2 = (ax + (bx - ax) * t2, ay + (by - ay) * t2)
            q2 = (cx_ + (dx - cx_) * t2, cy_ + (dy - cy_) * t2)
            segs += [(p, q2), (q, p2)]
    thin(cv, lines(segs, w), col, sh=0.25)


def street(cv, y0=0.84, col='#4a4c52', dash=True):
    cv.over(vgrad(lighten(col, 0.1), darken(col, 0.2), y0, 1.0), band(y0, 1.02))
    D(cv, band(y0 - 0.012, y0 + 0.004), '#9a9890')
    if dash:
        cv.over('#f2f0e0', union(*[rect(x, 0.93, x + 0.07, 0.94) for x in np.arange(XL, XR, 0.14)]) * 0.9)


def car(cv, cx, base, L, col='#c83a2a', d=1):
    S(cv, union(rrect(cx - L / 2, base - L * 0.28, cx + L / 2, base - L * 0.08, L * 0.06),
                rrect(cx - L * 0.26, base - L * 0.44, cx + L * 0.2, base - L * 0.24, L * 0.08)), col, bv=0.008, gl=0.5, sh=0.3)
    D(cv, rect(cx - L * 0.2, base - L * 0.4, cx + L * 0.15, base - L * 0.28), '#9ac8e0')
    for k in (-0.3, 0.3):
        S(cv, ell(cx + k * L, base - L * 0.07, L * 0.09), '#1a1a1a', bv=0.006, sh=0.2)


def glove(cv, x, y, s, ang, col='#8ab8a8'):
    """A gloved hand reaching in along angle ang (deg CCW from +x): forearm, fist."""
    a = math.radians(ang)
    ex, ey = x - math.cos(a) * s, y + math.sin(a) * s
    limb(cv, [(ex, ey), (x, y)], s * 0.32, col)
    S(cv, ell(x, y, s * 0.2, s * 0.17), col, bv=0.01, gl=0.4, sh=0.25)


def core(cv, x0, x1, cy, r, rng, palette=('#8a8a88', '#b08a50', '#6a5a48', '#a8a8a0', '#c09a60', '#7a6a58')):
    """A split drill core lying along x: a half cylinder seen from above, banded in rock layers."""
    m = rrect(x0, cy - r, x1, cy + r, r * 0.6)
    S(cv, m, '#8a8a88', bv=r * 0.5, gl=0.3, sh=0.3, ol=0.5)
    x = x0
    while x < x1:
        w = 0.015 + 0.05 * rng.random()
        c = palette[int(rng.random() * len(palette))]
        cv.over(c, rect(x, cy - r, min(x1, x + w), cy + r) * m * 0.85)
        x += w
    cv.add('#ffffff', rect(x0, cy - r * 0.8, x1, cy - r * 0.25) * m * 0.18)
    cv.mul(rect(x0, cy + r * 0.3, x1, cy + r) * m, 0.3)


def shelf_rack(cv, x0, x1, ys, col='#5a6070', w=0.014):
    for x in (x0, x1):
        S(cv, rect(x - w / 2, ys[0] - 0.04, x + w / 2, ys[-1] + 0.02), col, bv=0.004, sh=0.2)
    for y in ys:
        S(cv, rect(x0 - w / 2, y, x1 + w / 2, y + w), lighten(col, 0.1), bv=0.004, sh=0.25)


def sparkle(cv, x, y, r, col='#ffffff', a=1.0):
    cv.add(col, union(poly([(x - r, y), (x, y - r * 0.18), (x + r, y), (x, y + r * 0.18)]),
                      poly([(x, y - r), (x + r * 0.18, y), (x, y + r), (x - r * 0.18, y)])) * a)
    cv.glow(ell(x, y, r * 0.25), col, r * 0.8, 0.6 * a)


def cloud_bank(cv, y, col='#f4f4f6', n=10, s=0.07, a=0.95, fill=True):
    rng = cv.rng
    pts = [(XL + (XR - XL) * (i + rng.random() * 0.6) / n, y + 0.02 * rng.random(), s * (0.7 + 0.6 * rng.random())) for i in range(n)]
    m = ells([(x, yy, r * 1.4, r) for (x, yy, r) in pts] + [(XL, y + s * 0.6, XR - XL, s * 0.6)], soft=2.0)
    if fill:
        m = union(m, band(y + s * 0.4, 1.02))
    cv.over(vgrad(col, darken(col, 0.18), y - s, y + s * 2), m * a)
    return m


def moon_disc(cv, cx, cy, r, sharp=True):
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#e8e8e4', '#7a7a78'), bv=r * 0.2, gl=0.3, sh=0.1, ol=0.3)
    for (dx, dy, rr) in ((-0.3, -0.2, 0.22), (0.25, 0.1, 0.18), (-0.1, 0.35, 0.14), (0.35, -0.35, 0.1), (0.0, 0.0, 0.08)):
        m = ell(cx + dx * r, cy + dy * r, rr * r)
        if sharp:
            D(cv, m, '#8a8a88', depth=-1)
        else:
            cv.over('#8a8a88', blur(m, r * 0.12) * 0.6)


# ===================================================================================== scenes
@building(ERA, 'interior')
def hz_rehearsal_rooms(cv):
    room(cv, '#4a4c54', '#2a2b32', 0.74, '#6a3a30', '#2a1814')
    cv.over('#62646e', union(*[regpoly(0.04 + 0.1 * i + 0.05 * (j % 2), 0.05 + 0.09 * j, 0.035, 4, 0.0) for i in range(-3, 14) for j in range(8)]) * band(-1, 0.72) * 0.55)
    lightpool(cv, 0.55, 0.15, 0.55, '#ffc070', 0.35)
    # amplifier
    S(cv, rrect(0.07, 0.48, 0.31, 0.88, 0.012), '#1e1f24', bv=0.012, gl=0.3, sh=0.4)
    D(cv, rect(0.095, 0.56, 0.285, 0.85), '#3a3a40', depth=-1)
    cv.over('#24252a', lines([((0.095, y), (0.285, y)) for y in np.arange(0.57, 0.85, 0.018)], mw(0.006, 0.002)) * 0.7)
    D(cv, rect(0.09, 0.495, 0.29, 0.535), '#c8b070')
    # guitar leaning on the amplifier
    gx, gy = 0.37, 0.76
    body = union(ell(gx, gy, 0.075, 0.085), ell(gx, gy - 0.10, 0.058, 0.062))
    neck = rect(gx - 0.013, 0.30, gx + 0.013, gy - 0.12)
    S(cv, rot(neck, 16, gx, gy), '#5a3418', bv=0.006, sh=0.25)
    S(cv, rot(rect(gx - 0.022, 0.25, gx + 0.022, 0.31), 16, gx, gy), '#2a1a10', bv=0.006, sh=0.2)
    S(cv, rot(body, 16, gx, gy), rgrad(gx + 0.01, gy - 0.05, 0.12, '#f0c050', '#7a1e0e'), bv=0.025, gl=0.6, sh=0.35)
    D(cv, rot(ell(gx, gy - 0.06, 0.018), 16, gx, gy), '#1a1008', depth=-1)
    # drum kit: bass drum (red shell, pale head), tom, snare, cymbal
    S(cv, ell(0.66, 0.72, 0.175), '#b01e1e', bv=0.03, gl=0.5, sh=0.4)
    S(cv, ell(0.66, 0.72, 0.145), rgrad(0.62, 0.68, 0.2, '#f4efe4', '#c8c0b0'), bv=0.015, gl=0.3, sh=0, ol=0.4)
    S(cv, union(rect(0.53, 0.42, 0.69, 0.53), ell(0.61, 0.42, 0.08, 0.025)), '#c82424', bv=0.02, gl=0.5, sh=0.3)
    D(cv, ell(0.61, 0.42, 0.07, 0.02), '#f0ece0')
    thin(cv, line([(0.90, 0.88), (0.90, 0.40)], mw(0.012, 0.004)), '#c8ccd2')
    S(cv, ell(0.88, 0.39, 0.10, 0.022), '#e0b840', bv=0.008, gl=0.8, sh=0.25)
    S(cv, union(rect(0.80, 0.62, 0.95, 0.70), ell(0.875, 0.62, 0.075, 0.02)), '#d02828', bv=0.012, gl=0.5, sh=0.3)
    D(cv, ell(0.875, 0.62, 0.065, 0.016), '#f0ece0')


@building(ERA, 'desert', tod='noon', horizon=0.40)
def hz_drip_irrigation_farm(cv):
    vx, vy = 0.5, 0.40
    for xb in (-0.55, -0.05, 0.45, 0.95, 1.45):
        xt = vx + (xb - vx) * 0.12
        thin(cv, line([(xt, vy + 0.02), (xb, 1.05)], mw(0.008, 0.003)), '#1a1a1a', sh=0.1, ol=0.2)
        for t in (0.10, 0.2, 0.33, 0.5, 0.72, 0.98):
            x, y = xt + (xb - xt) * t, vy + 0.02 + (1.03 - vy) * t
            s = 0.02 + 0.10 * t
            if not (-0.05 < x < 1.05):
                continue
            leaves = union(rot(ell(x - s * 0.35, y - s * 0.55, s * 0.38, s * 0.16), 30, x, y - s * 0.3),
                           rot(ell(x + s * 0.35, y - s * 0.6, s * 0.38, s * 0.16), -30, x, y - s * 0.3),
                           ell(x, y - s * 0.85, s * 0.14, s * 0.3))
            S(cv, union(leaves, rect(x - s * 0.04, y - s * 0.6, x + s * 0.04, y)), '#3ab83a', bv=s * 0.15, gl=0.5, sh=0.25, ol=0.4)
            if t > 0.4:
                drop(cv, x + s * 0.45, y - s * 0.02, s * 0.35, '#3aa0f0')


@building(ERA, 'desert', tod='day', horizon=0.50)
def hz_dune_fixation_station(cv):
    crest = bez3((XL, 0.66), (0.20, 0.50), (0.45, 0.30), (0.70, 0.34)) + bez3((0.70, 0.34), (0.80, 0.36), (0.95, 0.50), (XR, 0.56))[1:]
    dune = poly(crest + [(XR, 0.84), (XL, 0.84)], soft=3)
    S(cv, dune, vgrad('#f0c870', '#b8863a', 0.30, 0.84), bv=0.03, gl=0.3, sh=0.2, ol=0.3)
    lee = poly(bez3((0.70, 0.34), (0.80, 0.36), (0.95, 0.50), (XR, 0.56)) + [(XR, 0.84), (0.80, 0.84), (0.74, 0.60)], soft=4)
    cv.mul(lee * dune, 0.3)
    # straw checkerboard on the dune face
    segs = []
    for i in range(-6, 9):
        segs.append(((0.40 + i * 0.06, 0.36), (0.30 + i * 0.12, 0.80)))
    for y in np.arange(0.47, 0.80, 0.065):
        segs.append(((XL, y + 0.02), (XR, y - 0.02)))
    grid = lines(segs, mw(0.014, 0.006)) * dune * band(0.37, 0.80) * (1 - lee * 0.7)
    cv.over('#5a3e1a', shift(grid, 0.004, 0.006) * 0.5)
    cv.over('#f4e08a', grid)
    rng = cv.rng
    for _ in range(12):
        x, y = 0.15 + 0.8 * rng.random(), 0.52 + 0.26 * rng.random()
        S(cv, blobm(x, y, 0.022, 0.016, rng, 0.3, 7), '#5a8a2a', bv=0.008, gl=0.3, sh=0.25)
    # railway at the foot of the dune
    cv.over('#8a7a68', band(0.84, 1.02))
    cv.over('#5a3a24', union(*[rect(x, 0.88, x + 0.025, 0.97) for x in np.arange(XL, XR, 0.06)]))
    for y in (0.895, 0.955):
        S(cv, rect(XL, y - 0.007, XR, y + 0.007), '#9aa0a8', bv=0.004, gl=0.7, sh=0.3)


@building(ERA, 'town', tod='day')
def hz_seismic_retrofit_office(cv):
    b = house(cv, 0.50, 0.84, 0.66, 0.50, wall='#a84a32', roof='flat', windows='rows', courses='brick', winc='#2a2a34', trim='#d8c8a8')
    for (x0, x1) in ((0.18, 0.50), (0.50, 0.82)):
        thin(cv, union(line([(x0, 0.36), (x1, 0.82)], mw(0.03, 0.012)), line([(x1, 0.36), (x0, 0.82)], mw(0.03, 0.012))), '#8a96a4', sh=0.45, ol=0.6, ow=mw(0.012, 0.005))
        S(cv, rect(x0 - 0.02, 0.33, x1 + 0.02, 0.36), '#7a8694', bv=0.006, gl=0.5, sh=0.3)
        S(cv, rect((x0 + x1) / 2 - 0.025, 0.565, (x0 + x1) / 2 + 0.025, 0.615), '#6a7684', bv=0.006, gl=0.5, sh=0.2)
    for x in (0.18, 0.50, 0.82):
        S(cv, rect(x - 0.016, 0.33, x + 0.016, 0.84), '#7a8694', bv=0.006, gl=0.5, sh=0.3)
    cv.over('#8a6a48', band(0.84, 1.02) * 0.6)
    crack = poly([(0.20, 0.86), (0.33, 0.90), (0.40, 0.88), (0.52, 0.95), (0.62, 0.92), (0.80, 1.0), (0.78, 1.02), (0.60, 0.94), (0.51, 0.97), (0.40, 0.90), (0.32, 0.92)])
    D(cv, crack, '#1e140c', depth=-1)
    cv.over('#c8a878', blur(ell(0.5, 0.86, 0.4, 0.03), 0.02) * 0.4)


@building(ERA, 'interior')
def hz_core_repository(cv):
    room(cv, '#3a5068', '#22303e', 0.62, '#4a5462', '#1e242c')
    cv.add('#8ac8ff', blur(rect(0.0, 0.0, 1.0, 0.08), 0.05) * 0.4)
    shelf_rack(cv, 0.06, 0.94, [0.26, 0.48], '#5a6474')
    rng = cv.rng
    for y in (0.20, 0.42):
        S(cv, rect(0.08, y - 0.035, 0.92, y + 0.06), '#8a6a44', bv=0.006, sh=0.25)
        for k in range(3):
            core(cv, 0.10, 0.90, y - 0.012 + k * 0.024, 0.009, rng)
    # the near tray
    S(cv, poly([(0.02, 0.62), (0.98, 0.62), (1.04, 0.96), (-0.04, 0.96)]), '#9a7448', bv=0.012, gl=0.3, sh=0.4)
    D(cv, poly([(0.05, 0.645), (0.95, 0.645), (1.0, 0.93), (0.0, 0.93)]), '#5a4028', depth=-1)
    for k, (yy, r) in enumerate(((0.69, 0.028), (0.78, 0.032), (0.875, 0.036))):
        core(cv, 0.06 - k * 0.015, 0.94 + k * 0.015, yy, r, rng)
    cv.add('#9ad0ff', blur(ell(0.5, 0.2, 0.6, 0.3), 0.1) * 0.12)


@building(ERA, 'interior')
def hz_network_operations_centre(cv):
    room(cv, '#0e1630', '#060a18', 0.80, '#1a2030', '#0a0c14')
    for i in range(3):
        for j in range(2):
            x0 = 0.06 + i * 0.30
            y0 = 0.10 + j * 0.25 + 0.06 * abs(i - 1)
            m = screen(cv, x0, y0, x0 + 0.28, y0 + 0.22, scr='#06203a', bezel='#1a1e28', glow='#2aff9a')
            net_graph(cv, m, x0 + 0.01, y0 + 0.01, x0 + 0.27, y0 + 0.21, alarm='#ffb030' if (i + j) % 2 == 0 else None)
    cv.add('#2aff9a', blur(rect(0, 0.6, 1, 0.8), 0.06) * 0.12)
    S(cv, rect(XL, 0.78, XR, 0.84), '#2a3040', bv=0.006, gl=0.3, sh=0.3)
    for x in (0.18, 0.50, 0.82):
        back_head(cv, x, 0.86, 0.17)
        glowdot(cv, x + 0.08, 0.80, 0.008, '#ffb030', 0.6)


@building(ERA, 'lab')
def hz_cyclotron_laboratory(cv):
    iron = '#3a3e46'
    S(cv, union(rect(0.06, 0.18, 0.94, 0.30), rect(0.06, 0.66, 0.94, 0.78), rect(0.06, 0.18, 0.20, 0.78), rect(0.80, 0.18, 0.94, 0.78)),
      vgrad('#5a5e66', '#24262c', 0.18, 0.78), bv=0.02, gl=0.3, sh=0.4)
    for (y0, y1) in ((0.30, 0.43), (0.53, 0.66)):
        S(cv, rect(0.22, y0, 0.78, y1), vgrad('#f0a868', '#8a4a1e', y0, y1), bv=0.02, gl=0.6, sh=0.3)
        cv.over('#7a3a14', lines([((0.22, y), (0.78, y)) for y in np.arange(y0 + 0.02, y1, 0.022)], mw(0.006, 0.002)) * 0.5)
    S(cv, rect(0.28, 0.455, 0.72, 0.515), '#9aa0aa', bv=0.008, gl=0.7, sh=0.2)
    cv.glow(rect(0.30, 0.47, 0.70, 0.50), '#c070ff', 0.05, 0.9)
    cv.add('#e0b0ff', rect(0.30, 0.477, 0.70, 0.493) * 0.8)
    S(cv, rect(0.72, 0.47, 1.02, 0.50), '#aab0b8', bv=0.006, gl=0.6, sh=0.25)
    S(cv, rect(0.36, 0.78, 0.64, 0.90), iron, bv=0.01, sh=0.35)
    thin(cv, union(line(bez3((0.25, 0.66), (0.24, 0.90), (0.10, 0.88), (0.02, 0.95)), mw(0.014, 0.006)),
                   line(bez3((0.75, 0.66), (0.80, 0.92), (0.92, 0.86), (1.0, 0.94)), mw(0.014, 0.006))), '#1a1a1a')


@building(ERA, 'city', tod='dusk', ground='#7a7a78')
def hz_air_freight_terminal(cv):
    fus = union(rect(-0.2, 0.34, 0.66, 0.56), ell(-0.2, 0.45, 0.04, 0.11))
    S(cv, fus, vgrad('#ffffff', '#a8acb4', 0.34, 0.56), bv=0.03, gl=0.6, sh=0.35)
    D(cv, rect(-0.2, 0.47, 0.66, 0.49), '#e07a20')
    D(cv, ell(0.68, 0.45, 0.025, 0.105), '#1a1a22', depth=-1)
    nose = union(rect(0.66, 0.34, 0.82, 0.56), ell(0.82, 0.47, 0.11, 0.09) * band(-9, 0.56))
    S(cv, rot(nose, 38, 0.66, 0.34), vgrad('#ffffff', '#b0b4bc', 0.1, 0.4), bv=0.025, gl=0.6, sh=0.35)
    S(cv, union(rect(0.18, 0.56, 0.38, 0.60), ell(0.28, 0.62, 0.05, 0.04)), '#9aa0a8', bv=0.01, sh=0.2)
    for x in (0.10, 0.50):
        thin(cv, line([(x, 0.56), (x, 0.84)], mw(0.016, 0.006)), '#6a6e76')
        S(cv, ell(x, 0.84, 0.03, 0.025), '#1a1a1a', bv=0.006, sh=0.2)
    # loader with a pallet of boxes
    S(cv, rect(0.66, 0.58, 1.02, 0.62), '#f0c020', bv=0.008, gl=0.4, sh=0.3)
    thin(cv, union(line([(0.70, 0.62), (0.96, 0.80)], mw(0.014, 0.006)), line([(0.96, 0.62), (0.70, 0.80)], mw(0.014, 0.006))), '#e0a818')
    S(cv, rect(0.64, 0.80, 1.02, 0.86), '#e8a818', bv=0.008, gl=0.3, sh=0.35)
    for (x, y, c) in ((0.74, 0.535, '#c8803a'), (0.83, 0.535, '#e0a040'), (0.78, 0.49, '#b8702a')):
        S(cv, rect(x - 0.045, y - 0.045, x + 0.045, y + 0.045), c, bv=0.008, gl=0.3, sh=0.3)
    cv.over('#2a2a2a', lines([((0.69, 0.47), (0.88, 0.58)), ((0.88, 0.47), (0.69, 0.58))], mw(0.006, 0.002)) * 0.5)


@building(ERA, 'city', tod='day', ground='#8a8a86')
def hz_airline_catering_kitchen(cv):
    fus = union(rect(-0.3, 0.12, 0.42, 0.52), ell(0.42, 0.32, 0.06, 0.20))
    S(cv, fus, vgrad('#ffffff', '#b8bcc4', 0.12, 0.52), bv=0.035, gl=0.6, sh=0.35)
    D(cv, rect(-0.3, 0.36, 0.48, 0.385), '#2a5aa8')
    D(cv, ells([(x, 0.25, 0.012, 0.018) for x in np.arange(0.0, 0.30, 0.06)]), '#2a3a4a')
    D(cv, rrect(0.32, 0.20, 0.40, 0.46, 0.01), '#2a2e36', depth=-1)
    S(cv, rect(0.25, 0.52, 0.35, 0.86), '#3a3a3a', bv=0.006, sh=0.2)
    S(cv, ell(0.30, 0.86, 0.045, 0.035), '#1a1a1a', bv=0.006, sh=0.2)
    # the catering truck: box raised on a scissor lift to the door
    S(cv, rect(0.40, 0.20, 0.86, 0.46), vgrad('#ffffff', '#c8ccd2', 0.2, 0.46), bv=0.012, gl=0.4, sh=0.35)
    D(cv, rect(0.40, 0.38, 0.86, 0.41), '#2a6ab0')
    S(cv, rect(0.36, 0.44, 0.44, 0.47), '#c8ccd2', bv=0.004, gl=0.5, sh=0.2)
    thin(cv, lines([((0.48, 0.46), (0.80, 0.62)), ((0.80, 0.46), (0.48, 0.62)), ((0.48, 0.62), (0.80, 0.76)), ((0.80, 0.62), (0.48, 0.76))], mw(0.016, 0.006)), '#9aa0aa', sh=0.3)
    S(cv, rect(0.42, 0.76, 0.98, 0.83), '#6a7078', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rrect(0.82, 0.62, 0.98, 0.83, 0.02), '#f2f2f0', bv=0.01, gl=0.5, sh=0.3)
    D(cv, rect(0.86, 0.65, 0.96, 0.71), '#2a3a4a')
    for x in (0.52, 0.90):
        S(cv, ell(x, 0.85, 0.04), '#1a1a1a', bv=0.008, sh=0.25)


@building(ERA, 'interior')
def hz_clinical_genetics_clinic(cv):
    room(cv, '#d8ecec', '#a8cccc', 0.70, '#c8d4d8', '#8a9aa0')
    S(cv, rect(0.22, 0.06, 0.78, 0.60), '#fbfbf8', bv=0.008, gl=0.2, sh=0.35)
    helix(cv, 0.50, 0.33, 0.50, c1='#1a9a9a', c2='#3a6ad8', ang=-90)
    S(cv, rect(XL, 0.74, XR, 0.80), '#f0f2f2', bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(0.05, 0.80, 0.95, 0.99), '#b8c8cc', bv=0.006, sh=0.2)
    figure(cv, 0.86, 0.98, 0.42, d=-1, pose='sit', coat='#ffffff', legs='#3a4a5a', skin=SKINS[1], hat='hair')
    figure(cv, 0.14, 0.98, 0.42, d=1, pose='sit', coat='#2a8a8a', legs='#2a3a4a', skin=SKINS[3], hat='bun')
    figure(cv, 0.30, 0.98, 0.30, d=1, pose='sit', coat='#e8a040', legs='#3a4a7a', skin=SKINS[3], hat='hair')
    S(cv, rect(XL, 0.74, XR, 0.80), '#f0f2f2', bv=0.008, gl=0.4, sh=0.35)


def chimp(cv, x, y, s):
    """A chimpanzee sitting on a branch, facing right: dark body, long arms, pale face."""
    fur = '#2a1e16'
    S(cv, ell(x, y, s * 0.30, s * 0.34), fur, bv=s * 0.1, gl=0.2, sh=0.3)
    limb(cv, [(x + s * 0.18, y - s * 0.20), (x + s * 0.32, y + s * 0.08), (x + s * 0.30, y + s * 0.36)], s * 0.12, fur)
    limb(cv, [(x - s * 0.05, y + s * 0.2), (x + s * 0.2, y + s * 0.36), (x + s * 0.12, y + s * 0.52)], s * 0.14, fur)
    hx, hy = x + s * 0.12, y - s * 0.44
    S(cv, union(ell(hx, hy, s * 0.19, s * 0.18), ell(hx - s * 0.17, hy, s * 0.07, s * 0.08), ell(hx + s * 0.17, hy, s * 0.07, s * 0.08)), fur, bv=s * 0.06, gl=0.2, sh=0.25)
    S(cv, union(ell(hx + s * 0.04, hy + s * 0.02, s * 0.12, s * 0.12), ell(hx + s * 0.07, hy + s * 0.09, s * 0.11, s * 0.08)), '#c8a080', bv=s * 0.04, gl=0.3, sh=0, ol=0.4)
    D(cv, ells([(hx + s * 0.0, hy - s * 0.01, s * 0.022, s * 0.022), (hx + s * 0.09, hy - s * 0.01, s * 0.022, s * 0.022)]), '#1a1008')
    D(cv, ell(hx + s * 0.08, hy + s * 0.13, s * 0.05, s * 0.012), '#5a3a28')


@building(ERA, 'forest', tod='day')
def hz_primate_research_centre(cv):
    S(cv, union(line([(XL, 0.58), (0.30, 0.66), (0.62, 0.62)], mw(0.06, 0.025)), rect(0.02, 0.20, 0.10, 1.02)), '#5a3e26', bv=0.02, gl=0.2, sh=0.35)
    for (x, y, r) in ((0.0, 0.18, 0.16), (0.16, 0.10, 0.12), (0.55, 0.54, 0.05)):
        S(cv, blobm(x, y, r, r * 0.8, cv.rng, 0.3, 9), '#3a6a2a', bv=0.02, gl=0.2, sh=0.25)
    chimp(cv, 0.32, 0.48, 0.34)
    P = figure(cv, 0.76, 0.96, 0.52, d=-1, pose='hold', coat='#b0a070', legs='#6a5a3a', skin=SKINS[1], hat='topi', hatc='#c8b888')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.05, hy - 0.05, hx + 0.01, hy + 0.02), '#f4f0e4', bv=0.004, gl=0.3, sh=0.2)
    D(cv, rect(hx - 0.05, hy - 0.05, hx - 0.04, hy + 0.02), '#2a4a2a')


@building(ERA, 'city', tod='smog')
def hz_air_quality_monitoring_station(cv):
    street(cv, 0.86)
    car(cv, 0.14, 0.95, 0.24, '#c83a2a')
    car(cv, 0.88, 0.95, 0.22, '#3a5a8a')
    S(cv, rrect(0.30, 0.48, 0.74, 0.82, 0.012), vgrad('#ffffff', '#c8ccd0', 0.48, 0.82), bv=0.012, gl=0.4, sh=0.4)
    D(cv, rect(0.38, 0.58, 0.47, 0.81), '#8a9098', depth=-1)
    D(cv, rect(0.56, 0.58, 0.68, 0.68), '#9aa0a8')
    cv.over('#5a6068', lines([((0.57, y), (0.67, y)) for y in np.arange(0.60, 0.68, 0.015)], mw(0.006, 0.002)) * 0.7)
    for x in (0.38, 0.48):
        S(cv, rect(x - 0.012, 0.36, x + 0.012, 0.48), '#c8ccd2', bv=0.004, gl=0.6, sh=0.2)
        S(cv, union(ell(x, 0.35, 0.035, 0.022) * band(-9, 0.35), rect(x - 0.035, 0.35, x + 0.035, 0.37)), '#e8eaec', bv=0.006, gl=0.6, sh=0.25)
    thin(cv, line([(0.64, 0.48), (0.64, 0.16)], mw(0.014, 0.005)), '#9aa0a8')
    thin(cv, line([(0.58, 0.20), (0.70, 0.20)], mw(0.01, 0.004)), '#9aa0a8')
    S(cv, ells([(0.58, 0.20, 0.018, 0.012), (0.70, 0.20, 0.018, 0.012)]), '#e8eaec', bv=0.004, gl=0.5, sh=0.2)
    cv.add('#f0d080', blur(ell(0.5, 0.25, 0.8, 0.3), 0.1) * 0.15)


@building(ERA, 'interior')
def hz_area_control_centre(cv):
    room(cv, '#0c1430', '#060a1a', 0.80, '#121a2a', '#06080e')
    cx, cy, r = 0.40, 0.44, 0.31
    S(cv, ell(cx, cy, r + 0.04), '#2a3040', bv=0.02, gl=0.3, sh=0.4)
    cv.over('#031a0a', ell(cx, cy, r))
    for k in (0.33, 0.66, 1.0):
        cv.over('#2aa84a', ring(cx, cy, r * k, r * k, mw(0.006, 0.002)) * 0.6)
    cv.over('#2aa84a', lines([((cx - r, cy), (cx + r, cy)), ((cx, cy - r), (cx, cy + r))], mw(0.005, 0.002)) * 0.4)
    cv.add('#3aff6a', pie(cx, cy, r, 300, 340) * ramp(cx - r * 0.2, cx + r, 0, 1, 'x') * 0.6)
    thin(cv, line([(cx, cy), (cx + r * math.cos(math.radians(340)), cy + r * math.sin(math.radians(340)))], mw(0.01, 0.004)), '#9aff9a', sh=0, ol=0)
    for (dx, dy) in ((0.12, -0.10), (-0.15, 0.08), (0.05, 0.18), (-0.06, -0.2)):
        glowdot(cv, cx + dx, cy + dy, mw(0.012, 0.005), '#9aff9a', 0.9)
    S(cv, rect(XL, 0.80, XR, 0.86), '#2a3040', bv=0.006, gl=0.3, sh=0.3)
    # controller with a headset
    x, y = 0.80, 0.58
    S(cv, rrect(x - 0.12, y + 0.10, x + 0.14, y + 0.36, 0.06), '#e8ecf0', bv=0.015, gl=0.2, sh=0.3)
    S(cv, ell(x, y, 0.075, 0.09), SKINS[2], bv=0.02, gl=0.2, sh=0.25)
    S(cv, ell(x + 0.01, y - 0.04, 0.08, 0.06) * band(-9, y - 0.02), '#2a1e16', bv=0.01, sh=0)
    thin(cv, arc(x, y - 0.01, 0.085, 0.095, 190, 350, mw(0.014, 0.005)), '#3a3a40', sh=0.1)
    S(cv, ell(x - 0.08, y + 0.0, 0.025, 0.035), '#3a3a40', bv=0.008, gl=0.4, sh=0.1)
    thin(cv, line([(x - 0.08, y + 0.02), (x - 0.06, y + 0.07), (x - 0.03, y + 0.08)], mw(0.01, 0.004)), '#3a3a40', sh=0)
    cv.add('#3aff6a', blur(ell(0.5, 0.5, 0.5, 0.4), 0.08) * 0.08)


@building(ERA, 'night', tod='night', ground='#3a3a40')
def hz_sodium_street_lighting(cv):
    cv.over(vgrad('#1a1a20', '#0a0a0e', 0.70, 1.0), band(0.70, 1.02))
    beam = poly([(0.58, 0.20), (0.70, 0.20), (1.05, 0.92), (0.20, 0.92)])
    cv.add('#ff9a20', blur(beam, 0.04) * ramp(0.2, 0.92, 1.0, 0.4) * 0.45)
    cv.add('#ffa030', blur(ell(0.62, 0.90, 0.38, 0.06), 0.04) * 0.6)
    rng = cv.rng
    for _ in range(14):
        x = 0.25 + 0.7 * rng.random()
        cv.add('#ffb040', blur(rect(x - 0.006, 0.80, x + 0.006, 0.99), 0.006) * (0.2 + 0.3 * rng.random()))
    pole = union(line([(0.30, 0.95), (0.30, 0.28)], mw(0.028, 0.012)), line(bez3((0.30, 0.30), (0.30, 0.14), (0.45, 0.12), (0.58, 0.16)), mw(0.024, 0.01)))
    S(cv, pole, '#2a2c32', bv=0.008, gl=0.4, sh=0.3)
    S(cv, rect(0.26, 0.90, 0.34, 0.97), '#2a2c32', bv=0.008, gl=0.3, sh=0.3)
    S(cv, union(ell(0.66, 0.18, 0.11, 0.04), poly([(0.55, 0.17), (0.60, 0.14), (0.62, 0.20)])), '#3a3c44', bv=0.012, gl=0.5, sh=0.2)
    m = ell(0.67, 0.205, 0.08, 0.018)
    cv.over('#fff0a0', m)
    cv.glow(m, '#ff9a20', 0.08, 1.0)


@building(ERA, 'harbour', tod='day')
def hz_platform_fabrication_yard(cv):
    S(cv, rect(XL, 0.56, XR, 0.62), '#5a5650', bv=0.004, sh=0.2)
    hull(cv, 0.40, 1.15, 0.60, 0.05, '#6a5040', d=1)
    # crane
    thin(cv, line([(0.78, 0.86), (0.36, 0.06)], mw(0.03, 0.012)), '#e8801a', sh=0.3)
    lattice(cv, [(0.77, 0.86), (0.355, 0.07)], [(0.81, 0.86), (0.385, 0.07)], 10, '#e8801a', w=mw(0.008, 0.003))
    thin(cv, line([(0.37, 0.07), (0.37, 0.36)], mw(0.006, 0.0025)), '#2a2a2a', sh=0)
    S(cv, rect(0.70, 0.78, 0.92, 0.86), '#e8801a', bv=0.01, gl=0.3, sh=0.35)
    # the jacket lying on its side
    lattice(cv, [(0.06, 0.48), (0.94, 0.56)], [(0.04, 0.82), (0.94, 0.72)], 6, '#c8ccd2', w=mw(0.016, 0.006))
    thin(cv, union(line([(0.06, 0.48), (0.94, 0.56)], mw(0.024, 0.01)), line([(0.04, 0.82), (0.94, 0.72)], mw(0.024, 0.01))), '#d8dce2', sh=0.35)
    S(cv, rects([(0.08, 0.82, 0.14, 0.88), (0.46, 0.79, 0.52, 0.88), (0.84, 0.74, 0.90, 0.88)]), '#e8801a', bv=0.006, sh=0.3)


@building(ERA, 'mountain', tod='day', horizon=0.80)
def hz_coronagraph_station(cv):
    cv.fill(vgrad('#061a5a', '#4a80d0', 0.0, 0.80))
    sx, sy = 0.80, 0.18
    cv.glow(ell(sx, sy, 0.05), '#fff0b0', 0.12, 0.9)
    S(cv, ell(sx, sy, 0.055), rgrad(sx - 0.015, sy - 0.015, 0.07, '#ffffff', '#ffd040'), bv=0.01, gl=0.6, sh=0, ol=0.3)
    peak = poly([(XL, 0.86), (0.12, 0.70), (0.30, 0.56), (0.42, 0.50), (0.60, 0.52), (0.76, 0.64), (0.95, 0.74), (XR, 0.86)], soft=2)
    S(cv, peak, vgrad('#8a8070', '#4a4238', 0.5, 0.86), bv=0.02, gl=0.25, sh=0.2)
    tex(cv, peak, 0.25, 22)
    cloud_bank(cv, 0.76, '#f4f6fa', 9, 0.06)
    S(cv, rect(0.37, 0.43, 0.63, 0.53), '#f0f2f4', bv=0.008, gl=0.3, sh=0.35)
    S(cv, ell(0.50, 0.43, 0.13, 0.12) * band(-9, 0.432), rgrad(0.46, 0.35, 0.16, '#ffffff', '#b8c0cc'), bv=0.02, gl=0.6, sh=0.3)
    thin(cv, rot(rect(0.47, 0.20, 0.53, 0.40), -48, 0.50, 0.40), '#e8ecf0', sh=0.3)
    D(cv, rot(rect(0.47, 0.20, 0.53, 0.23), -48, 0.50, 0.40), '#c8a030')


@building(ERA, 'field', col=('#18202a', '#3a4a5a'))
def hz_chip_packaging_plant(cv):
    x0, y0, x1, y1 = 0.24, 0.24, 0.76, 0.76
    legs = []
    for i in range(7):
        y = y0 + 0.05 + i * (y1 - y0 - 0.10) / 6
        legs += [(x0 - 0.10, y - 0.014, x0 + 0.01, y + 0.014), (x1 - 0.01, y - 0.014, x1 + 0.10, y + 0.014)]
    S(cv, rects(legs), vgrad('#ffffff', '#9aa0aa', y0, y1), bv=0.006, gl=0.8, sh=0.35)
    body = sub(rect(x0, y0, x1, y1), poly([(0.52, y0 - 0.02), (x1 + 0.02, y0 - 0.02), (x1 + 0.02, 0.48)]))
    S(cv, body, vgrad('#3a3a40', '#121216', y0, y1), bv=0.02, gl=0.4, sh=0.45)
    D(cv, ell(x0 + 0.06, y1 - 0.06, 0.02), '#0a0a0c', depth=-1)
    # the cut corner: the die, its frame and gold bond wires
    S(cv, poly([(0.54, y0), (x1, y0), (x1, 0.46)]), '#b8a070', bv=0.004, gl=0.4, sh=0.1, ol=0.3)
    S(cv, rect(0.60, 0.26, 0.70, 0.36), '#4a5a8a', bv=0.006, gl=0.8, sh=0.2)
    cv.over('#8aa0d8', lines([((0.61, y), (0.69, y)) for y in np.arange(0.275, 0.36, 0.02)], mw(0.004, 0.0015)) * 0.6)
    wires = [bez3((0.70, 0.28 + k * 0.025), (0.73, 0.26 + k * 0.025), (0.75, 0.27 + k * 0.03), (0.77, 0.30 + k * 0.035)) for k in range(4)]
    wires += [bez3((0.62 + k * 0.025, 0.26), (0.62 + k * 0.025, 0.23), (0.64 + k * 0.03, 0.22), (0.66 + k * 0.03, 0.21)) for k in range(3)]
    cv.over('#ffd84a', lines(sum([[(w[i], w[i + 1]) for i in range(len(w) - 1)] for w in wires], []), mw(0.006, 0.002)))
    cv.add('#ffe080', blur(rect(0.58, 0.22, 0.78, 0.42), 0.02) * 0.15)


@building(ERA, 'country', tod='dawn', horizon=0.80)
def hz_balloon_launch_facility(cv):
    bx, by = 0.52, 0.18
    env = poly([(bx - 0.11, by + 0.02), (bx - 0.05, by + 0.20), (bx - 0.02, 0.48), (bx + 0.02, 0.48), (bx + 0.05, by + 0.20), (bx + 0.11, by + 0.02)])
    S(cv, union(ell(bx, by, 0.12, 0.10), env), hgrad('#ffffff', '#b8b0c0', bx - 0.12, bx + 0.12), bv=0.03, gl=0.7, sh=0.25)
    cv.over('#a8a0b8', lines([((bx + k * 0.035, by + 0.06), (bx + k * 0.006, 0.47)) for k in (-2, -1, 0, 1, 2)], mw(0.005, 0.002)) * 0.6)
    cv.add('#ffc8c8', ell(bx - 0.05, by - 0.03, 0.05, 0.04) * 0.4)
    thin(cv, line([(bx, 0.48), (bx, 0.70)], mw(0.006, 0.0025)), '#4a4a50', sh=0)
    S(cv, ell(bx, 0.55, 0.035, 0.02) * band(-9, 0.55), '#e86a2a', bv=0.006, sh=0.15)
    S(cv, rect(bx - 0.035, 0.70, bx + 0.035, 0.75), '#e8e8ea', bv=0.006, gl=0.5, sh=0.3)
    D(cv, rect(bx - 0.035, 0.725, bx + 0.035, 0.735), '#e86a2a')
    S(cv, rect(0.70, 0.80, 0.94, 0.86), '#e8e4dc', bv=0.008, gl=0.3, sh=0.3)
    S(cv, union(rect(0.74, 0.74, 0.90, 0.80), ell(0.82, 0.74, 0.08, 0.05) * band(-9, 0.74)), '#f2f0ea', bv=0.01, gl=0.4, sh=0.3)


@building(ERA, 'field', col=('#0e2a5a', '#2a5a9a'))
def hz_human_factors_laboratory(cv):
    cv.over('#8ab8f0', lines([((x, -0.1), (x, 1.1)) for x in np.arange(XL, XR, 0.0625)] + [((XL, y), (XR, y)) for y in np.arange(0.0, 1.0, 0.0625)], mw(0.004, 0.0015)) * 0.18)
    ink = '#e8f2ff'
    S(cv, union(rect(0.14, 0.62, 0.40, 0.66), rect(0.16, 0.66, 0.19, 0.90), rect(0.34, 0.66, 0.37, 0.90), rect(0.14, 0.30, 0.18, 0.64)), '#9ab8e0', bv=0.006, sh=0.2)
    P = figure(cv, 0.30, 0.90, 0.62, d=1, pose='sit', coat=ink, legs='#c8dcf4', skin='#f4f8ff', hat='hair', hatc='#c8dcf4')
    S(cv, rect(0.56, 0.56, 0.92, 0.61), '#c8dcf4', bv=0.006, gl=0.3, sh=0.25)
    S(cv, rect(0.86, 0.61, 0.90, 0.90), '#9ab8e0', bv=0.004, sh=0.2)
    thin(cv, line([(0.66, 0.56), (0.62, 0.47)], mw(0.014, 0.006)), '#3a4a5a', sh=0.1)
    S(cv, ell(0.62, 0.465, 0.02), '#ff8a2a', bv=0.006, gl=0.6, sh=0.1)
    for x in (0.76, 0.86):
        S(cv, ell(x, 0.50, 0.035), '#f4f8ff', bv=0.006, gl=0.4, sh=0.2)
        thin(cv, line([(x, 0.50), (x + 0.02, 0.48)], mw(0.006, 0.0025)), '#ff8a2a', sh=0, ol=0)
    orange = '#ff9a3a'
    hx, hy = P['h']
    kx, ky = P['l1'][0]
    px, py = P['p']
    cv.over(orange, dashes([(hx, hy - 0.06), (hx, 0.97)], mw(0.008, 0.003), 0.03, 0.02))
    cv.over(orange, dashes([(px - 0.02, py + 0.03), (kx + 0.04, ky + 0.03)], mw(0.008, 0.003), 0.03, 0.02))
    cv.over(orange, arc(kx, ky, 0.07, 0.07, 10, 95, mw(0.008, 0.003)))
    cv.over(orange, arc(px, py, 0.08, 0.08, 270, 360, mw(0.008, 0.003)))
    cv.over(orange, line([(0.06, 0.90), (0.06, 0.28)], mw(0.006, 0.0025)) * 0.9)
    cv.over(orange, lines([((0.04, 0.90), (0.08, 0.90)), ((0.04, 0.28), (0.08, 0.28))], mw(0.006, 0.0025)))


@building(ERA, 'interior')
def hz_television_archive(cv):
    room(cv, '#2a4a6a', '#14243a', 0.70, '#8aa8c4', '#4a6a88')
    shelf_rack(cv, 0.04, 0.96, [0.24, 0.46, 0.68], '#6a7a8c')
    rng = cv.rng
    for y in (0.24, 0.46, 0.68):
        x = 0.06
        while x < 0.93:
            w = 0.035 + 0.006 * rng.random()
            S(cv, rect(x, y - 0.17, x + w, y), vgrad('#2a2a30', '#0e0e12', y - 0.17, y), bv=0.004, gl=0.5, sh=0.2, ol=0.5)
            D(cv, rect(x + 0.006, y - 0.13, x + w - 0.006, y - 0.09), '#e8eef4')
            x += w + 0.006
    cv.add('#7ab8ff', blur(rect(0.0, 0.0, 1.0, 0.7), 0.05) * 0.06)
    # the foreground reel, tape unspooling
    rx, ry, r = 0.30, 0.78, 0.21
    tape = line(bez3((rx + r * 0.75, ry + 0.02), (0.62, 0.86), (0.72, 0.98), (1.05, 0.88)), mw(0.04, 0.016))
    S(cv, tape, '#1a1614', bv=0.008, gl=0.7, sh=0.35)
    flange = ell(rx, ry, r)
    for a in range(0, 360, 60):
        flange = sub(flange, ell(rx + r * 0.6 * math.cos(math.radians(a)), ry + r * 0.6 * math.sin(math.radians(a)), r * 0.2))
    S(cv, ell(rx, ry, r * 0.9), '#1a1614', bv=0.02, gl=0.6, sh=0.4)
    cv.over('#4a4038', ring(rx, ry, r * 0.6, r * 0.6, mw(0.006, 0.002)) * 0.6)
    S(cv, union(flange, ell(rx, ry, r * 0.3)), rgrad(rx - 0.05, ry - 0.06, r * 1.4, '#f4f8fc', '#8a9098'), bv=0.012, gl=0.8, sh=0.3)
    D(cv, ell(rx, ry, r * 0.1), '#1a1a1a', depth=-1)


@building(ERA, 'town', tod='day')
def hz_household_survey_office(cv):
    S(cv, rect(0.58, 0.14, 0.98, 0.56), '#f6f4ee', bv=0.01, gl=0.2, sh=0.35)
    for x in (0.64, 0.94):
        S(cv, rect(x - 0.012, 0.56, x + 0.012, 0.86), '#5a5a60', bv=0.004, sh=0.2)
    for i, h in enumerate((0.10, 0.17, 0.24, 0.33)):
        S(cv, rect(0.62 + i * 0.085, 0.52 - h, 0.68 + i * 0.085, 0.52), ('#2a3a6a', '#3a5aa0', '#c8602a', '#2a3a6a')[i], bv=0.006, gl=0.4, sh=0.2)
    D(cv, rect(0.60, 0.52, 0.96, 0.53), '#3a3a40')
    house(cv, 0.24, 0.86, 0.40, 0.36, wall='#b8583a', roof='gable', roofc='#5a3a30', windows='rows', courses='brick', doorc='#2a3a5a')
    P = figure(cv, 0.48, 0.92, 0.42, d=-1, pose='hold', coat='#1e2a4a', legs='#2a2a34', skin=SKINS[2], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.045, hy - 0.06, hx + 0.005, hy + 0.01), '#f6f2e6', bv=0.004, gl=0.3, sh=0.2)
    D(cv, rect(hx - 0.035, hy - 0.065, hx - 0.01, hy - 0.05), '#8a8a90')


@building(ERA, 'sea', tod='day')
def hz_fishery_patrol_base(cv):
    wl = 0.70
    m = hull(cv, 0.30, 1.10, wl, 0.09, '#8a929c', d=-1)
    D(cv, poly([(0.40, wl - 0.10), (0.50, wl - 0.10), (0.42, wl + 0.03), (0.32, wl + 0.03)]) * m, '#1e46b0')
    D(cv, poly([(0.53, wl - 0.10), (0.56, wl - 0.10), (0.48, wl + 0.03), (0.45, wl + 0.03)]) * m, '#f2f2f0')
    S(cv, rect(0.56, 0.42, 0.92, 0.61), '#a8b0ba', bv=0.01, gl=0.4, sh=0.3)
    S(cv, rect(0.58, 0.32, 0.82, 0.43), '#b8c0c8', bv=0.008, gl=0.4, sh=0.3)
    D(cv, rect(0.60, 0.35, 0.80, 0.38), '#2a3a4a')
    S(cv, poly([(0.69, 0.32), (0.73, 0.32), (0.72, 0.16), (0.70, 0.16)]), '#9aa0a8', bv=0.004, gl=0.4, sh=0.25)
    S(cv, rect(0.66, 0.205, 0.76, 0.225), '#5a6068', bv=0.004, gl=0.5, sh=0.2)
    S(cv, ell(0.71, 0.14, 0.022), '#f2f2f0', bv=0.006, gl=0.5, sh=0.2)
    # trawler alongside, nearer to us
    wl2 = 0.82
    hull(cv, -0.10, 0.48, wl2, 0.07, '#2a5a4a', d=1)
    S(cv, rect(0.02, 0.62, 0.20, 0.76), '#e8e4d8', bv=0.008, gl=0.3, sh=0.3)
    D(cv, rect(0.04, 0.65, 0.18, 0.68), '#2a3a4a')
    thin(cv, union(line([(0.30, 0.76), (0.30, 0.46)], mw(0.014, 0.005)), line([(0.30, 0.48), (0.46, 0.66)], mw(0.01, 0.004))), '#d8a030')
    # rope ladder up the patrol ship's side with the inspector
    cv.over('#d8c8a0', lines([((0.50, 0.60), (0.50, 0.78)), ((0.54, 0.60), (0.54, 0.78))] + [((0.50, y), (0.54, y)) for y in np.arange(0.62, 0.78, 0.03)], mw(0.008, 0.003)))
    figure(cv, 0.52, 0.76, 0.16, d=1, pose='raise', coat='#e86a1a', legs='#1e2a4a', skin=SKINS[1], hat='hair')


@building(ERA, 'coast', tod='day', horizon=0.40)
def hz_coastal_research_station(cv):
    cv.over(vgrad('#e8d8a8', '#c8a870', 0.78, 1.0), poly([(XL, 0.80), (0.30, 0.82), (0.70, 0.90), (XR, 0.88), (XR, 1.02), (XL, 1.02)], soft=3))
    for y, a in ((0.52, 0.5), (0.60, 0.7), (0.70, 0.9)):
        cv.over('#ffffff', blur(poly([(XL, y), (XR, y - 0.02), (XR, y + 0.012), (XL, y + 0.02)]), 0.006) * a)
    deck_t = [(-0.02, 0.76), (0.82, 0.42)]
    for i in range(12):
        t = i / 11.0
        x = deck_t[0][0] + (deck_t[1][0] - deck_t[0][0]) * t
        y = deck_t[0][1] + (deck_t[1][1] - deck_t[0][1]) * t
        thin(cv, line([(x, y), (x, y + 0.14 - 0.08 * t)], mw(0.014 - 0.006 * t, 0.004)), '#5a5048', sh=0.1)
    S(cv, poly([(-0.04, 0.73), (0.84, 0.405), (0.84, 0.43), (-0.04, 0.79)]), '#c8c0b0', bv=0.006, gl=0.3, sh=0.3)
    thin(cv, line([(-0.04, 0.72), (0.84, 0.40)], mw(0.006, 0.0025)), '#e8e4dc', sh=0)
    S(cv, rect(0.70, 0.36, 0.80, 0.43), '#f4f2ec', bv=0.006, gl=0.4, sh=0.3)
    thin(cv, union(line([(0.82, 0.42), (0.82, 0.22)], mw(0.012, 0.005)), line([(0.82, 0.23), (0.94, 0.30)], mw(0.01, 0.004))), '#e8a020')
    thin(cv, line([(0.94, 0.30), (0.94, 0.46)], mw(0.005, 0.002)), '#2a2a2a', sh=0)
    thin(cv, line([(0.62, 0.45), (0.62, 0.30)], mw(0.008, 0.003)), '#c8ccd2')
    glowdot(cv, 0.62, 0.30, mw(0.01, 0.004), '#ff5a3a', 0.6)


@building(ERA, 'workshop')
def hz_industrial_diamond_tool_works(cv):
    cx, cy, r = 0.44, 0.44, 0.32
    S(cv, ell(cx, cy, r), rgrad(cx - 0.1, cy - 0.1, r * 1.5, '#e8ecf0', '#6a7078'), bv=0.03, gl=0.7, sh=0.4)
    cv.over('#5a6068', ring(cx, cy, r * 0.62, r * 0.62, mw(0.008, 0.003)) * 0.5)
    S(cv, ell(cx, cy, 0.07), '#3a3e46', bv=0.015, gl=0.6, sh=0.2)
    D(cv, ell(cx, cy, 0.025), '#14161a', depth=-1)
    segs = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        segs.append(rot(rect(cx - 0.035, cy - r - 0.012, cx + 0.035, cy - r + 0.03), math.degrees(a), cx, cy))
    S(cv, union(*segs), '#e8eef4', bv=0.006, gl=0.9, sh=0.2)
    for i in range(0, 16, 3):
        a = 2 * math.pi * i / 16 + 0.2
        sparkle(cv, cx + (r + 0.005) * math.sin(a), cy - (r + 0.005) * math.cos(a), 0.035)
    block = rect(0.18, 0.66, 1.05, 0.96)
    S(cv, block, vgrad('#e4d4b0', '#a8916a', 0.66, 0.96), bv=0.02, gl=0.25, sh=0.35)
    tex(cv, block, 0.18, 26)
    D(cv, rect(0.40, 0.66, 0.48, 0.74), '#5a4a38', depth=-1)
    rng = cv.rng
    pts = [(0.48 + 0.4 * rng.random() ** 1.5, 0.64 - 0.25 * rng.random() * rng.random(), 0.01 + 0.03 * rng.random()) for _ in range(30)]
    cv.over('#f0e6d0', ells([(x, y, rr, rr) for (x, y, rr) in pts], soft=2.5) * 0.7)
    sparkle(cv, 0.47, 0.66, 0.05, '#fff6d0')


@building(ERA, 'city', tod='day', ground='#6aa848')
def hz_athletes_village(cv):
    for (x0, x1, top) in ((0.00, 0.30, 0.18), (0.34, 0.66, 0.10), (0.70, 1.00, 0.20)):
        S(cv, rect(x0, top, x1, 0.62), vgrad('#ffffff', '#c8ccd4', top, 0.62), bv=0.008, gl=0.3, sh=0.35)
        for y in np.arange(top + 0.04, 0.60, 0.07):
            D(cv, rect(x0 + 0.015, y, x1 - 0.015, y + 0.02), '#4a5a6a', depth=-1)
    rng = cv.rng
    cols = ('#e83a2a', '#2a6ad8', '#f0c020', '#2aa84a', '#e87a1a', '#8a3ab8', '#1ab8c8', '#f2f2f2')
    for (x0, x1, top) in ((0.00, 0.30, 0.18), (0.34, 0.66, 0.10), (0.70, 1.00, 0.20)):
        for y in np.arange(top + 0.065, 0.60, 0.07):
            for x in np.arange(x0 + 0.03, x1 - 0.03, 0.07):
                if rng.random() < 0.6:
                    S(cv, rect(x, y, x + 0.035, y + 0.05), cols[int(rng.random() * len(cols))], bv=0.004, gl=0.3, sh=0.15, ol=0.4)
    cv.over(vgrad('#7ac050', '#4a8a30', 0.62, 1.0), band(0.62, 1.02))
    S(cv, sub(ell(0.5, 0.82, 0.44, 0.14), ell(0.5, 0.82, 0.32, 0.075)), '#c8583a', bv=0.008, gl=0.3, sh=0.25)
    for k in (0.36, 0.40):
        cv.over('#f8f0e8', ring(0.5, 0.82, 0.32 + (k - 0.32) * 1.5, 0.075 + (k - 0.32) * 0.8, mw(0.004, 0.0015)) * 0.8)


@building(ERA, 'lab')
def hz_reconstructive_surgery_unit(cv):
    cv.fill(vgrad('#5aa08a', '#2a6a5a', 0.0, 1.0))
    paper = rot(rect(0.16, 0.16, 0.80, 0.90), 6, 0.48, 0.53)
    S(cv, paper, '#f8f6f0', bv=0.01, gl=0.2, sh=0.45)
    pencil = '#5a5a60'
    fx, fy = 0.48, 0.50
    cv.over(pencil, ring(fx, fy, 0.17, 0.23, mw(0.008, 0.003)) * 0.9)
    cv.over(pencil, union(arc(fx - 0.07, fy - 0.05, 0.04, 0.02, 190, 350, mw(0.007, 0.003)), arc(fx + 0.07, fy - 0.05, 0.04, 0.02, 190, 350, mw(0.007, 0.003)),
                          ell(fx - 0.07, fy - 0.03, 0.018, 0.012), ell(fx + 0.07, fy - 0.03, 0.018, 0.012),
                          line([(fx, fy - 0.02), (fx - 0.02, fy + 0.07), (fx + 0.02, fy + 0.08)], mw(0.007, 0.003)),
                          arc(fx, fy + 0.10, 0.06, 0.03, 20, 160, mw(0.007, 0.003))) * 0.85)
    cv.over('#2a7ad8', dashes([(fx + 0.04, fy + 0.02), (fx + 0.12, fy - 0.02), (fx + 0.15, fy + 0.08), (fx + 0.07, fy + 0.12), (fx + 0.04, fy + 0.02)], mw(0.008, 0.003), 0.025, 0.018))
    cv.over('#d83a2a', dashes([(fx - 0.14, fy + 0.04), (fx - 0.06, fy + 0.10)], mw(0.008, 0.003), 0.02, 0.015))
    # gloved hands with instruments
    thin(cv, union(line([(0.86, 0.40), (0.66, 0.56)], mw(0.012, 0.005)), line([(0.88, 0.44), (0.67, 0.565)], mw(0.008, 0.003))), '#d8dee4', sh=0.3)
    glove(cv, 0.86, 0.42, 0.16, 140, '#a8d8c8')
    thin(cv, line([(0.18, 0.86), (0.36, 0.66)], mw(0.012, 0.005)), '#d8dee4', sh=0.3)
    glove(cv, 0.20, 0.84, 0.16, -40, '#a8d8c8')


@building(ERA, 'interior')
def hz_strategic_studies_institute(cv):
    room(cv, '#5a3a24', '#3a2414', 0.56, '#4a2e1a', '#2a180c')
    S(cv, rect(0.08, 0.06, 0.92, 0.44), '#2a4a7a', bv=0.01, gl=0.2, sh=0.35)
    land = union(blobm(0.24, 0.18, 0.09, 0.06, cv.rng, 0.3, 8), blobm(0.30, 0.33, 0.05, 0.07, cv.rng, 0.3, 8),
                 blobm(0.52, 0.18, 0.06, 0.05, cv.rng, 0.3, 8), blobm(0.54, 0.32, 0.06, 0.07, cv.rng, 0.3, 8),
                 blobm(0.72, 0.18, 0.12, 0.06, cv.rng, 0.3, 8), blobm(0.80, 0.34, 0.05, 0.035, cv.rng, 0.3, 8))
    D(cv, land * rect(0.10, 0.08, 0.90, 0.42), '#c8d8a8')
    S(cv, rect(XL, 0.56, XR, 1.02), vgrad('#7a4a28', '#3a2010', 0.56, 1.0), bv=0.01, gl=0.3, sh=0.3)
    # chessboard in perspective
    n = 6
    def P_(u, v):
        y = 0.62 + 0.30 * v
        hw = 0.20 + 0.10 * v
        return (0.36 + (u - 0.5) * 2 * hw, y)
    for i in range(n):
        for j in range(n):
            q = poly([P_(i / n, j / n), P_((i + 1) / n, j / n), P_((i + 1) / n, (j + 1) / n), P_(i / n, (j + 1) / n)], soft=0.3)
            cv.over('#f0e8d8' if (i + j) % 2 == 0 else '#1e1a18', q)
    for (u, v, c) in ((0.25, 0.3, '#f4f0e8'), (0.6, 0.55, '#1a1614'), (0.42, 0.75, '#f4f0e8')):
        x, y = P_(u, v)
        S(cv, union(ell(x, y - 0.075, 0.022), poly([(x - 0.02, y), (x - 0.01, y - 0.06), (x + 0.01, y - 0.06), (x + 0.02, y)]), ell(x, y, 0.03, 0.01)), c, bv=0.008, gl=0.5, sh=0.3)
    card = rot(rect(0.70, 0.64, 0.95, 0.86), -8, 0.82, 0.75)
    S(cv, card, '#f8f6ee', bv=0.006, gl=0.2, sh=0.4)
    cv.over('#2a2a30', rot(union(lines([((0.70, 0.75), (0.95, 0.75)), ((0.825, 0.64), (0.825, 0.86))], mw(0.007, 0.003)),
                                ells([(0.76, 0.69, 0.012, 0.012), (0.89, 0.81, 0.012, 0.012)])), -8, 0.82, 0.75))
    cv.over('#c83a2a', rot(ells([(0.89, 0.69, 0.012, 0.012), (0.76, 0.81, 0.012, 0.012)]), -8, 0.82, 0.75))


@building(ERA, 'lab')
def hz_lunar_sample_laboratory(cv):
    S(cv, rect(0.04, 0.10, 0.96, 0.90), vgrad('#c8ccd2', '#7a8088', 0.1, 0.9), bv=0.02, gl=0.4, sh=0.4)
    win = poly([(0.10, 0.14), (0.90, 0.14), (0.90, 0.66), (0.10, 0.66)])
    cv.over(vgrad('#3a4a5a', '#1e2630', 0.14, 0.66), win)
    lightpool(cv, 0.5, 0.3, 0.35, '#c8e0ff', 0.35)
    S(cv, rect(0.10, 0.60, 0.90, 0.66), '#9aa0a8', bv=0.004, sh=0.2)
    # rock under a glass bell
    S(cv, ell(0.50, 0.60, 0.19, 0.025), '#c8ccd2', bv=0.006, gl=0.6, sh=0.25)
    S(cv, blobm(0.50, 0.50, 0.13, 0.09, cv.rng, 0.35, 9), vgrad('#c8c8c4', '#5a5a58', 0.41, 0.59), bv=0.035, gl=0.25, sh=0.35)
    tex(cv, ell(0.50, 0.50, 0.13, 0.09), 0.45, 40)
    cv.over('#e8f2ff', union(arc(0.50, 0.36, 0.17, 0.14, 180, 360, mw(0.012, 0.005)), line([(0.33, 0.36), (0.33, 0.60)], mw(0.012, 0.005)),
                              line([(0.67, 0.36), (0.67, 0.60)], mw(0.012, 0.005))) * 0.75)
    cv.add('#ffffff', line([(0.39, 0.30), (0.37, 0.52)], mw(0.016, 0.006)) * 0.6)
    cv.add('#ffffff', blur(line([(0.12, 0.62), (0.40, 0.16)], 0.03), 0.02) * 0.2)
    # glove ports and gloves
    for x in (0.24, 0.76):
        S(cv, ell(x, 0.78, 0.10, 0.08), '#5a6068', bv=0.015, gl=0.5, sh=0.3)
        D(cv, ell(x, 0.78, 0.075, 0.06), '#1a1a1e', depth=-1)
        hx, hy = (0.28, 0.54) if x < 0.5 else (0.72, 0.54)
        limb(cv, [(x, 0.78), (x + (hx - x) * 0.5 + (0.03 if x < 0.5 else -0.03), 0.66), (hx, hy)], 0.07, '#2a2a2e')
        S(cv, ell(hx, hy, 0.04, 0.035), '#2a2a2e', bv=0.01, gl=0.4, sh=0.2)


@building(ERA, 'field', col=('#e8eef4', '#ffffff'))
def hz_planetary_image_facility(cv):
    cv.fill(rgrad(0.5, 0.45, 0.8, '#ffffff', '#c8d4e0'))
    for (x0, y0, x1, y1, body, ang) in ((0.06, 0.10, 0.56, 0.58, 'mars', 0), (0.42, 0.36, 0.94, 0.86, 'saturn', 0)):
        S(cv, rect(x0, y0, x1, y1), '#f8f8f4', bv=0.006, gl=0.2, sh=0.45)
        m = rect(x0 + 0.025, y0 + 0.025, x1 - 0.025, y1 - 0.025)
        cv.over('#0a0c14', m)
        pcx, pcy = (x0 + x1) / 2, (y0 + y1) / 2
        if body == 'mars':
            S(cv, ell(pcx, pcy, 0.17), rgrad(pcx - 0.05, pcy - 0.05, 0.24, '#e8905a', '#6a2a14'), bv=0.03, gl=0.3, sh=0, ol=0.3)
            for (dx, dy, rr) in ((-0.06, -0.04, 0.035), (0.05, 0.05, 0.03), (0.02, -0.08, 0.02), (-0.05, 0.08, 0.025), (0.09, -0.02, 0.018)):
                D(cv, ell(pcx + dx, pcy + dy, rr), '#8a3a1a', depth=-1)
        else:
            cv.over('#d8b060', ring(pcx, pcy, 0.21, 0.06, mw(0.03, 0.012)) * band(-9, pcy) * m)
            S(cv, ell(pcx, pcy, 0.12), rgrad(pcx - 0.04, pcy - 0.04, 0.17, '#f8e0a0', '#a87a30'), bv=0.03, gl=0.3, sh=0, ol=0.3)
            cv.over('#b88a40', lines([((pcx - 0.12, pcy + k * 0.03), (pcx + 0.12, pcy + k * 0.03)) for k in (-2, -1, 1, 2)], mw(0.006, 0.0025)) * ell(pcx, pcy, 0.12) * 0.5)
            cv.over('#e8c070', ring(pcx, pcy, 0.21, 0.06, mw(0.03, 0.012)) * band(pcy, 9) * m)
    magnifier(cv, 0.30, 0.76, 0.34)


@building(ERA, 'interior')
def hz_mine_rescue_station(cv):
    cv.fill(rgrad(0.62, 0.42, 0.7, '#4a3e34', '#0a0806'))
    tex(cv, band(-1, 2), 0.3, 18)
    for k, s in enumerate((1.0, 0.72, 0.52)):
        cx, base = 0.62, 0.48 + 0.42 * s
        w, h = 0.70 * s, 0.80 * s
        S(cv, union(rect(cx - w / 2, base - h, cx - w / 2 + 0.06 * s, base), rect(cx + w / 2 - 0.06 * s, base - h, cx + w / 2, base),
                    rect(cx - w / 2 - 0.02 * s, base - h - 0.05 * s, cx + w / 2 + 0.02 * s, base - h)), darken('#8a6a42', 0.25 * k), bv=0.01, gl=0.2, sh=0.3)
    cv.add('#fff6d0', blur(poly([(0.30, 0.30), (0.62, 0.36), (0.66, 0.60), (0.31, 0.34)]), 0.03) * 0.6)
    lightpool(cv, 0.64, 0.50, 0.15, '#fff2c0', 0.5)
    P = figure(cv, 0.24, 0.96, 0.66, d=1, pose='walk', coat='#2a2a2a', legs='#1e1e22', skin=SKINS[1], hat='hardhat', hatc='#f0c020')
    nx, ny = P['n']
    S(cv, rrect(nx - 0.15, ny - 0.02, nx - 0.04, ny + 0.24, 0.02), '#9aa0a8', bv=0.01, gl=0.5, sh=0.3)
    thin(cv, line(bez3((nx - 0.07, ny), (nx - 0.04, ny - 0.06), (nx + 0.04, ny - 0.02), (nx + 0.06, ny + 0.05)), mw(0.014, 0.006)), '#3a3a3a', sh=0.1)
    D(cv, rect(nx - 0.06, ny + 0.16, nx + 0.06, ny + 0.18), '#f0e040')
    hx, hy = P['h']
    glowdot(cv, hx + 0.045, hy - 0.04, mw(0.016, 0.007), '#fffbe0', 1.0)


@building(ERA, 'coast', tod='day', horizon=0.42, water='#3a9a9a')
def hz_mangrove_nursery(cv):
    mud = poly([(XL, 0.58), (0.4, 0.60), (XR, 0.56), (XR, 1.02), (XL, 1.02)], soft=3)
    cv.over(vgrad('#7a5a3a', '#4a3420', 0.56, 1.0), mud)
    rng = cv.rng
    for (x, h) in ((0.12, 0.30), (0.42, 0.26), (0.74, 0.32), (1.0, 0.28)):
        segs = []
        for k in range(-3, 4):
            if k == 0:
                continue
            segs += [((x, 0.58 - h * 0.55), (x + k * 0.025, 0.54 - h * 0.3)), ((x + k * 0.025, 0.54 - h * 0.3), (x + k * 0.05, 0.60))]
        thin(cv, lines(segs, mw(0.012, 0.005)), '#6a5040', sh=0.2)
        thin(cv, line([(x, 0.58 - h * 0.5), (x, 0.58 - h)], mw(0.02, 0.008)), '#6a5040', sh=0.2)
        S(cv, blobm(x, 0.58 - h, 0.13, 0.08, rng, 0.3, 10), '#2a6a34', bv=0.02, gl=0.2, sh=0.3)
    for row, (y, s) in enumerate(((0.70, 0.07), (0.83, 0.09), (0.98, 0.11))):
        for x in np.arange(0.06 + 0.04 * row, 1.0, s * 1.3):
            S(cv, poly([(x - s * 0.35, y - s * 0.5), (x + s * 0.35, y - s * 0.5), (x + s * 0.27, y), (x - s * 0.27, y)]), '#1a1a1c', bv=0.006, gl=0.3, sh=0.3)
            thin(cv, line([(x, y - s * 0.5), (x, y - s * 1.2)], mw(0.008, 0.003)), '#5a6a2a', sh=0, ol=0.3)
            S(cv, union(rot(ell(x - s * 0.15, y - s * 1.15, s * 0.18, s * 0.07), 30, x, y - s * 1.15), rot(ell(x + s * 0.15, y - s * 1.25, s * 0.18, s * 0.07), -30, x, y - s * 1.25)),
              '#4ab84a', bv=0.004, gl=0.4, sh=0.15, ol=0.4)


@building(ERA, 'coast', tod='day', horizon=0.36, water='#5a8a80')
def hz_oyster_reef_breakwater(cv):
    cv.over(vgrad('#7a9a88', '#5a7a70', 0.5, 0.78), band(0.50, 0.80))
    reef = poly([(XL, 0.58), (0.0, 0.54), (0.3, 0.50), (0.6, 0.50), (0.9, 0.53), (XR, 0.56), (XR, 0.66), (XL, 0.68)], soft=3)
    S(cv, reef, vgrad('#d8d4c8', '#8a8a80', 0.5, 0.68), bv=0.02, gl=0.3, sh=0.35)
    rng = cv.rng
    shells = [(rng.random() * 1.1 - 0.05, 0.52 + 0.14 * rng.random(), 0.012 + 0.014 * rng.random()) for _ in range(70)]
    for (x, y, r) in shells:
        m = rot(ell(x, y, r * 1.5, r * 0.8), rng.random() * 180, x, y) * reef
        D(cv, m, mix('#f0ece4', '#9a9a90', rng.random()), bv=0.003, gl=0.5, ol=0.4)
    curl = union(ell(0.40, 0.47, 0.30, 0.045) * band(-9, 0.49), poly([(0.12, 0.49), (0.70, 0.49), (0.62, 0.53), (0.18, 0.53)]))
    cv.over('#ffffff', blur(curl, 0.01) * 0.85)
    for (x, y) in ((0.2, 0.44), (0.32, 0.43), (0.55, 0.44), (0.66, 0.45)):
        cv.over('#ffffff', blur(ell(x, y, 0.03, 0.02), 0.01) * 0.8)
    cv.over(vgrad('#7aa858', '#3a6a28', 0.76, 1.0), poly([(XL, 0.80), (0.3, 0.77), (0.7, 0.79), (XR, 0.76), (XR, 1.02), (XL, 1.02)], soft=3))
    tufts(cv, rng, -0.05, 1.05, 0.80, 1.0, 70, 0.07, '#5a9a3a', w=mw(0.008, 0.003))


@building(ERA, 'town', tod='day')
def hz_consumer_advice_centre(cv):
    S(cv, rect(0.02, 0.22, 0.98, 0.90), '#f4f2ec', bv=0.01, gl=0.2, sh=0.35)
    S(cv, rect(0.0, 0.22, 1.0, 0.32), '#1e8a4a', bv=0.01, gl=0.4, sh=0.3)
    D(cv, rect(0.08, 0.36, 0.92, 0.88), '#bcd8e4', depth=-1)
    cv.add('#ffffff', line([(0.12, 0.84), (0.34, 0.40)], 0.04) * 0.25)
    P = figure(cv, 0.62, 0.98, 0.56, d=-1, pose='offer', coat='#1e8a4a', legs='#2a2a34', skin=SKINS[2], hat='hair')
    S(cv, rect(0.08, 0.70, 0.92, 0.90), vgrad('#c89058', '#8a5a30', 0.7, 0.9), bv=0.01, gl=0.3, sh=0.3)
    hx, hy = P['a1'][1]
    S(cv, rot(rect(hx - 0.07, hy - 0.04, hx - 0.01, hy + 0.04), -10, hx - 0.04, hy), '#ffffff', bv=0.004, gl=0.3, sh=0.25)
    D(cv, rot(rect(hx - 0.065, hy - 0.03, hx - 0.015, hy - 0.015), -10, hx - 0.04, hy), '#1e8a4a')
    sign(cv, 0.24, 0.56, 0.18, receipt_lens, plate='#eef6f0', rim='#1e8a4a', d=-1)


@building(ERA, 'city', tod='noon', horizon=0.24)
def hz_cool_roof_works(cv):
    sx, sy = 0.84, 0.08
    cv.glow(ell(sx, sy, 0.05), '#fff4c0', 0.12, 1.0)
    S(cv, ell(sx, sy, 0.05), '#fffbe8', bv=0.01, gl=0.5, sh=0, ol=0.2)
    # a terrace of flat roofs seen from above at a slant: white (cool) and black (hot) roofs in turn
    for j, (y0, whites) in enumerate(((0.30, (1,)), (0.56, (0, 2)))):
        for i in range(3):
            x0 = -0.12 + i * 0.40 + 0.10 * j
            top = poly([(x0, y0 + 0.10), (x0 + 0.10, y0), (x0 + 0.44, y0), (x0 + 0.34, y0 + 0.10)])
            side = poly([(x0, y0 + 0.10), (x0 + 0.34, y0 + 0.10), (x0 + 0.34, y0 + 0.26), (x0, y0 + 0.26)])
            S(cv, side, '#b8987a' if i % 2 else '#a88a6e', bv=0.006, gl=0.1, sh=0.35)
            D(cv, union(*[rect(x0 + 0.04 + k * 0.10, y0 + 0.14, x0 + 0.09 + k * 0.10, y0 + 0.21) for k in range(3)]), '#3a3a40', depth=-1)
            if i in whites:
                S(cv, top, '#ffffff', bv=0.006, gl=0.9, sh=0.2)
                cv.glow(top, '#ffffff', 0.03, 0.5)
            else:
                S(cv, top, '#1a1a1e', bv=0.006, gl=0.3, sh=0.2)
                for k in range(3):
                    yy = y0 - 0.015 - k * 0.028
                    pts = [(x0 + 0.10 + t * 0.30, yy + 0.010 * math.sin(t * 16 + k * 1.7)) for t in np.linspace(0, 1, 14)]
                    cv.over('#ff6a1a', line(pts, mw(0.012, 0.005)) * (0.85 - 0.22 * k))


@building(ERA, 'sea', tod='day', horizon=0.62)
def hz_marine_cloud_brightening_trial(cv):
    cloud_bank(cv, 0.08, '#e8ecf0', 8, 0.08, 0.9, fill=False)
    cv.over('#c8ccd4', blur(band(0.0, 0.2), 0.03) * 0.3)
    plume = poly([(0.50, 0.68), (0.30, 0.18), (0.72, 0.18)])
    cv.over('#ffffff', blur(plume, 0.05) * ramp(0.18, 0.68, 0.6, 0.95) * 0.75)
    rng = cv.rng
    pts = [(0.5 + (rng.random() - 0.5) * 0.4 * (1 - t), 0.66 - 0.5 * t, 0.004 + 0.006 * rng.random()) for t in rng.random(60) ** 0.7]
    cv.add('#ffffff', ells([(x, y, r, r) for (x, y, r) in pts]) * 0.8)
    m = hull(cv, 0.26, 0.76, 0.76, 0.05, '#e8e4dc', d=1)
    D(cv, rect(0.20, 0.755, 0.82, 0.77) * m, '#e86a2a')
    S(cv, rect(0.30, 0.64, 0.44, 0.71), '#f4f2ec', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.32, 0.66, 0.42, 0.68), '#2a3a4a')
    thin(cv, line([(0.50, 0.71), (0.50, 0.64), (0.51, 0.62)], mw(0.016, 0.006)), '#9aa0a8')
    S(cv, ell(0.51, 0.62, 0.015), '#5a6068', bv=0.004, gl=0.5, sh=0.1)


@building(ERA, 'town', tod='day')
def hz_exit_poll_centre(cv):
    S(cv, rect(-0.1, 0.12, 0.62, 0.86), '#e8ecf4', bv=0.01, gl=0.2, sh=0.35)
    S(cv, rect(-0.1, 0.12, 0.62, 0.20), '#2a4a9a', bv=0.006, gl=0.3, sh=0.2)
    D(cv, rect(0.12, 0.42, 0.40, 0.86), '#3a3428', depth=-1)
    S(cv, rect(0.36, 0.42, 0.42, 0.86), '#5a6a8a', bv=0.006, sh=0.3)
    urn(cv, 0.26, 0.30, 0.16, col='#f8f8f4')
    figure(cv, 0.30, 0.94, 0.48, d=1, pose='walk', coat='#3a5a9a', legs='#2a2a34', skin=SKINS[1], hat='hair')
    P = figure(cv, 0.74, 0.96, 0.52, d=-1, pose='offer', coat='#c83a2a', legs='#2a2a34', skin=SKINS[3], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.06, hy - 0.05, hx - 0.005, hy + 0.025), '#f6f2e6', bv=0.004, gl=0.3, sh=0.2)
    D(cv, rect(hx - 0.06, hy - 0.06, hx - 0.005, hy - 0.045), '#5a5a60')
    hx2, hy2 = P['a2'][1]
    S(cv, rect(hx2 - 0.075, hy2 - 0.07, hx2 - 0.035, hy2 - 0.01), '#ffffff', bv=0.004, gl=0.3, sh=0.2)
    D(cv, rect(hx2 - 0.07, hy2 - 0.06, hx2 - 0.04, hy2 - 0.05), '#2a4a9a')


@building(ERA, 'desert', tod='day', horizon=0.62)
def hz_rocket_test_stand(cv):
    rng = cv.rng
    pts = [(0.66 + 0.5 * t, 0.56 + (rng.random() - 0.5) * 0.34 * t - 0.16 * t * t, 0.05 + 0.11 * t) for t in rng.random(26)]
    smoke_m = ells([(x, y, r, r * 0.8) for (x, y, r) in pts], soft=3)
    cv.over('#f4f2ee', smoke_m * 0.9)
    cv.add('#ffffff', blur(shift(smoke_m, -0.01, -0.015), 0.01) * smoke_m * 0.2)
    cv.glow(poly([(0.60, 0.56), (1.15, 0.40), (1.15, 0.72)]), '#ff9a2a', 0.06, 0.9)
    cv.over('#ffa030', blur(poly([(0.58, 0.49), (0.90, 0.48), (1.06, 0.56), (0.90, 0.64), (0.58, 0.63)]), 0.02))
    cv.over('#fff4c0', blur(poly([(0.58, 0.52), (0.78, 0.53), (0.86, 0.56), (0.78, 0.59), (0.58, 0.60)]), 0.012))
    # concrete thrust block on the left, the motor lying along the stand
    S(cv, rect(-0.06, 0.26, 0.12, 0.86), vgrad('#d0ccc4', '#7a7670', 0.26, 0.86), bv=0.015, gl=0.2, sh=0.4)
    tex(cv, rect(-0.06, 0.26, 0.12, 0.86), 0.12, 30)
    S(cv, rect(0.10, 0.70, 0.60, 0.86), vgrad('#bcb8b0', '#7a7670', 0.70, 0.86), bv=0.012, gl=0.2, sh=0.35)
    for x in (0.22, 0.44):
        S(cv, poly([(x - 0.05, 0.70), (x - 0.015, 0.62), (x + 0.015, 0.62), (x + 0.05, 0.70)]), '#5a5e66', bv=0.006, sh=0.3)
    S(cv, rect(0.12, 0.49, 0.52, 0.63), vgrad('#fafaf8', '#9aa0a8', 0.49, 0.63), bv=0.025, gl=0.6, sh=0.4)
    for x in (0.22, 0.44):
        D(cv, rect(x - 0.014, 0.485, x + 0.014, 0.635), '#3a3e46')
    D(cv, rect(0.12, 0.535, 0.52, 0.55), '#c83a2a')
    S(cv, poly([(0.52, 0.525), (0.59, 0.495), (0.59, 0.625), (0.52, 0.595)]), vgrad('#9a9ea6', '#3a3c42', 0.49, 0.63), bv=0.008, gl=0.6, sh=0.2)
    m = ell(0.595, 0.56, 0.018, 0.064)
    cv.glow(m, '#ffd070', 0.04, 1.0)
    cv.over('#fff8d8', m)


@building(ERA, 'field', col=('#f4d8dc', '#ffffff'))
def hz_assisted_conception_unit(cv):
    cv.fill(rgrad(0.5, 0.5, 0.75, '#fff2f2', '#d8a8b0'))
    cv.mul(sub(band(-1, 2), ell(0.5, 0.5, 0.44)), 0.55)
    cv.over('#2a2a30', sub(band(-1, 2), ell(0.5, 0.5, 0.46)) * 0.6)
    cx, cy, r = 0.50, 0.52, 0.22
    S(cv, ell(cx, cy, r), rgrad(cx - 0.05, cy - 0.05, r * 1.3, '#ffe8ec', '#e8b8c0'), bv=0.03, gl=0.2, sh=0.15, ol=0.3)
    cv.over('#ffffff', ring(cx, cy, r * 0.92, r * 0.92, mw(0.02, 0.008)) * 0.6)
    S(cv, ell(cx + 0.01, cy + 0.01, r * 0.72), rgrad(cx - 0.03, cy - 0.03, r, '#f8d0d8', '#d898a8'), bv=0.03, gl=0.2, sh=0, ol=0.3)
    tex(cv, ell(cx, cy, r * 0.7), 0.15, 50)
    S(cv, ell(cx + 0.05, cy - 0.03, 0.03), '#e8a8b8', bv=0.008, gl=0.3, sh=0, ol=0.3)
    # holding pipette (left) and the fine needle (right)
    hold = union(rect(-0.05, cy - 0.06, cx - r - 0.01, cy + 0.06), ell(cx - r - 0.01, cy, 0.012, 0.06))
    cv.over('#ffffff', hold * 0.35)
    cv.over('#8a9aa8', sub(hold, rect(-0.05, cy - 0.045, cx - r - 0.02, cy + 0.045)) * 0.8)
    needle = poly([(1.05, cy - 0.03), (cx + r * 0.6, cy - 0.006), (cx + r * 0.6, cy + 0.0), (1.05, cy + 0.03)])
    cv.over('#ffffff', needle * 0.5)
    cv.over('#7a8a98', sub(needle, poly([(1.05, cy - 0.02), (cx + r * 0.7, cy - 0.003), (1.05, cy + 0.02)])) * 0.9)


@building(ERA, 'interior')
def hz_image_processing_laboratory(cv):
    room(cv, '#3a4048', '#1e2228', 0.74, '#3a3a3a', '#141414')
    S(cv, rect(XL, 0.62, XR, 0.70), '#5a5a5e', bv=0.008, gl=0.3, sh=0.35)
    for (x0, sharp) in ((0.04, False), (0.54, True)):
        S(cv, rrect(x0, 0.12, x0 + 0.42, 0.60, 0.02), '#d8d4c8', bv=0.015, gl=0.3, sh=0.4)
        m = rrect(x0 + 0.035, 0.16, x0 + 0.385, 0.53, 0.02)
        cv.over('#0a140c', m)
        moon_disc(cv, x0 + 0.21, 0.345, 0.13, sharp)
        if not sharp:
            n = noise(cv.rng, 60, 1)
            cv.img = np.clip(cv.img + ((n - 0.5) * 0.5 * m)[..., None], 0, 1)
        cv.over('#3aff7a', lines([((x0 + 0.035, y), (x0 + 0.385, y)) for y in np.arange(0.17, 0.53, 0.02)], mw(0.003, 0.001)) * m * 0.12)
        cv.glow(m, '#5aff8a', 0.02, 0.15)
    # the reel of computer tape on the desk
    rx, ry, r = 0.50, 0.80, 0.14
    S(cv, ell(rx, ry, r), '#4a6a9a', bv=0.02, gl=0.5, sh=0.4)
    S(cv, ell(rx, ry, r * 0.78), '#2a2420', bv=0.01, gl=0.5, sh=0, ol=0.4)
    S(cv, ell(rx, ry, r * 0.32), '#c8ccd2', bv=0.008, gl=0.6, sh=0.1)
    D(cv, ell(rx, ry, r * 0.1), '#1a1a1a', depth=-1)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zl', procs=4)
