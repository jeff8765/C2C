"""Round 14 "Cavalcade" - batch ZR: 7 World Wonders (Industrial), icon 64 + splash 720 x 480 from ONE scene each, of
staging/ZR/_work/art_ZR.tsv. Painter r14-art-w1, 2026-12-05.

    python icons_r14_zr.py [ids] --procs 4                                                         -> out/r14_zr/icon
    $env:PAINT_MODE='splash'; python icons_r14_zr.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_zr/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r8_world_b import blob, curve                                         # noqa: F401
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, blobm, tex, crowd, smoke                        # noqa: F401
from icons_r11_pa import rarch                                                   # noqa: F401
from icons_r11_pc import carriage                                                # noqa: F401
from icons_r12_ke import water, courses                                          # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
PINK = '#e0867a'


# ===================================================================================== helpers
def jharokha(cv, x, y, w, h, col=PINK, trim='#f8f0ea'):
    """One small projecting latticed bay window of the Hawa Mahal: a box with a white frame, a lattice of dots and a
    small curved cupola."""
    m = rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.12), y - h / 2, y + h / 2), bv=w * 0.12, gl=0.3, sh=0.3, ol=0.45)
    inner = rect(x - w * 0.30, y - h * 0.28, x + w * 0.30, y + h * 0.36)
    D(cv, inner, '#7a3a34', depth=-1)
    cv.over(trim, ring(x, y - h * 0.28, w * 0.30, w * 0.2, mw(0.006, 0.002)) * band(-9, y - h * 0.28) * 0.9)
    if w > 0.03:
        cv.over(trim, union(*[ell(x + dx * w * 0.2, y + dy * h * 0.18, w * 0.05, w * 0.05) for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2)]) * inner * 0.8)
    else:
        cv.over(trim, inner * 0.35)
    S(cv, ell(x, y - h / 2, w * 0.48, h * 0.22) * band(-9, y - h / 2 + 0.001), lighten(col, 0.08), bv=w * 0.08, gl=0.4, sh=0.15, ol=0.4)
    thin(cv, line([(x, y - h / 2 - h * 0.22), (x, y - h / 2 - h * 0.34)], mw(0.006, 0.002)), trim, sh=0.0, ol=0.0)


def hawa_facade(cv, cx, base, s):
    """The street face of the Hawa Mahal: five pink storeys rising in a stepped pyramid to a crown of cupolas, every
    storey a row of projecting bay windows."""
    tiers = [(0.92, 0.17), (0.86, 0.15), (0.66, 0.13), (0.50, 0.12), (0.34, 0.11)]
    y = base
    for i, (w, h) in enumerate(tiers):
        W, H = w * s, h * s
        body = rect(cx - W / 2, y - H, cx + W / 2, y)
        S(cv, body, vgrad('#e89888', '#c86a5e', y - H, y), bv=0.006, gl=0.2, sh=0.35)
        cv.over('#f6e8e0', lines([((cx - W / 2, y - H + 0.004), (cx + W / 2, y - H + 0.004))], mw(0.010, 0.003)) * 0.8)
        n = max(3, int(W / (0.085 * s)))
        if i == 0:
            D(cv, rarch(cx, y - H * 0.55, W * 0.10, y), '#4a2a26', depth=-1)
        for k in range(n):
            x = cx - W / 2 + W * (k + 0.5) / n
            if i == 0 and abs(x - cx) < W * 0.08:
                continue
            jharokha(cv, x, y - H * 0.50, W / n * 0.70, H * 0.62)
        y -= H
    for (dx, sz) in ((0.0, 0.10), (-0.10, 0.07), (0.10, 0.07)):          # the crown
        x = cx + dx * s
        S(cv, ell(x, y + 0.005, sz * s * 0.5, sz * s * 0.45) * band(-9, y + 0.006), '#f0a094', bv=0.006, gl=0.4, sh=0.3)
        thin(cv, line([(x, y - sz * s * 0.45), (x, y - sz * s * 0.75)], mw(0.008, 0.003)), '#f8f0ea', sh=0.0)


def coffers(cv, cx, cy, rx, ry, col='#e8dcc0', gold=GOLD):
    """A coffered half dome seen from below: rings of sunken panels with gilded ribs."""
    m = ell(cx, cy, rx, ry) * band(-9, cy)
    S(cv, m, rgrad(cx, cy - ry * 0.4, rx * 1.2, lighten(col, 0.1), darken(col, 0.25)), bv=0.0, gl=0.0, sh=0.2, ol=0.4)
    pan = []
    for j in range(5):
        t0, t1 = 0.25 + 0.15 * j, 0.25 + 0.15 * (j + 1)
        for k in range(16):
            a0 = 180 + 180 * (k + 0.15) / 16
            a1 = 180 + 180 * (k + 0.85) / 16
            pts = []
            for (a, t) in ((a0, t0), (a1, t0), (a1, t1 - 0.03), (a0, t1 - 0.03)):
                r_ = 1 - t + 0.25
                pts.append((cx + math.cos(math.radians(a)) * rx * r_, cy + math.sin(math.radians(a)) * ry * r_))
            pan.append(poly(pts))
    D(cv, union(*pan) * m, darken(col, 0.2), depth=-1)
    cv.over(gold, union(*[ring(cx, cy, rx * r_, ry * r_, mw(0.006, 0.002)) for r_ in (1.0, 0.85, 0.70, 0.55, 0.40)]) * m * 0.6)
    S(cv, ell(cx, cy - ry * 0.96, rx * 0.12, ry * 0.05), '#fff4d0', bv=0.004, gl=0.6, sh=0.0)


def lunette(cv, cx, spring, w, bottom, glass='#c8d8c0', lead='#6a5a3a'):
    m = rarch(cx, spring, w, bottom)
    D(cv, m, glass, depth=-1)
    cv.over(lead, union(lines([((cx, spring - w / 2), (cx, bottom))], mw(0.006, 0.002)),
                        ring(cx, spring, w * 0.25, w * 0.25, mw(0.006, 0.002)), lines([((cx - w / 2, spring), (cx + w / 2, spring))], mw(0.006, 0.002))) * m * 0.7)
    return m


def green_lamp(cv, x, y, s):
    S(cv, ell(x, y, s, s * 0.45) * band(-9, y + 0.001), '#2a8a4a', bv=s * 0.2, gl=0.7, sh=0.2)
    cv.glow(ell(x, y + s * 0.15, s * 0.6, s * 0.2), '#fff0b0', s * 1.5, 0.6)


def wave_print(cv, x0, y0, x1, y1, paper='#efe4c8', boat=True):
    """The Great Wave, drawn into the box x0..x1, y0..y1: a towering Prussian-blue wave curling from the left with
    claw-like foam, a small wave rising at the right, a tiny snow-capped mountain in the trough, and a boat."""
    W, H = x1 - x0, y1 - y0
    P = lambda u, v: (x0 + u * W, y0 + v * H)
    box = rect(x0, y0, x1, y1)
    cv.over(paper, box)
    cv.over('#e8d8b0', box * band(y0, y0 + H * 0.12) * 0.7)
    sea = poly([P(0, 0.80), P(0.3, 0.76), P(0.55, 0.80), P(0.75, 0.70), P(1, 0.74), P(1, 1), P(0, 1)])
    cv.over('#2a4a7a', sea * box)
    mt = poly([P(0.56, 0.78), P(0.66, 0.62), P(0.76, 0.78)])
    cv.over('#3a5a8a', mt * box)
    cv.over('#f8f4ea', poly([P(0.625, 0.68), P(0.66, 0.62), P(0.695, 0.68), P(0.675, 0.665), P(0.66, 0.69), P(0.645, 0.665)]) * box)
    outer = bez3(P(0.0, 0.96), P(0.02, 0.30), P(0.30, 0.02), P(0.68, 0.12), 30)
    lip = bez3(P(0.68, 0.12), P(0.82, 0.17), P(0.80, 0.32), P(0.68, 0.34), 14)
    inner = bez3(P(0.68, 0.34), P(0.52, 0.30), P(0.40, 0.52), P(0.50, 0.98), 24)
    body = poly(outer + lip[1:] + inner[1:])
    cv.over(vgrad('#1a3a7a', '#3a6aa8', y0, y1), body * box)
    cv.over('#8ab4d8', poly(bez3(P(0.10, 0.92), P(0.14, 0.44), P(0.34, 0.14), P(0.62, 0.16), 20) + bez3(P(0.62, 0.20), P(0.38, 0.22), P(0.22, 0.50), P(0.20, 0.92), 20)) * box * 0.4)
    cv.over('#f8f6ee', curve(outer[12:] + lip[1:], max(0.004, W * 0.04)) * box)
    claws = []
    rim = outer[14:] + lip[1:]
    for k in range(14):
        bx, by = rim[min(len(rim) - 1, 1 + k * len(rim) // 14)]
        L_ = W * (0.035 + 0.015 * (k % 3))
        claws.append(curve([(bx, by), (bx + L_ * 0.9, by + L_ * 0.6), (bx + L_ * 0.5, by + L_ * 1.4)], max(0.003, W * 0.014)))
    cv.over('#f8f6ee', union(*claws) * box)
    cv.over('#f8f6ee', ells([(rim[-1][0] - W * 0.02 * k, rim[-1][1] + H * (0.05 + 0.04 * k), W * 0.012, H * 0.012) for k in range(5)]) * box * 0.9)
    sm = poly(bez3(P(0.78, 0.80), P(0.84, 0.60), P(0.94, 0.58), P(1.0, 0.70), 12) + [P(1.0, 0.82)])
    cv.over('#2a5a98', sm * box)
    cv.over('#f8f6ee', curve(bez3(P(0.80, 0.70), P(0.86, 0.58), P(0.94, 0.58), P(0.99, 0.66), 10), max(0.003, W * 0.02)) * box)
    if boat:
        bm = poly([P(0.22, 0.84), P(0.66, 0.78), P(0.64, 0.83), P(0.26, 0.90)])
        cv.over('#e8d8a8', bm * box)
        cv.over('#8a7a5a', line([P(0.24, 0.87), P(0.65, 0.81)], max(0.002, H * 0.006)) * box)
        cv.over('#2a2a3a', ells([(P(0.30 + 0.06 * k, 0.83 - 0.008 * k)[0], P(0.30 + 0.06 * k, 0.83 - 0.008 * k)[1], W * 0.016, H * 0.016) for k in range(6)]) * box)
    cv.over('#c83a2a', rect(x0 + W * 0.04, y0 + H * 0.04, x0 + W * 0.10, y0 + H * 0.10) * 0.0)


def wood_block(cv, x, y, w, h, col='#a86a3a'):
    S(cv, rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), vgrad(lighten(col, 0.12), darken(col, 0.18), y - h / 2, y + h / 2), bv=0.006, gl=0.3, sh=0.35)
    cv.over(darken(col, 0.4), curve([(x - w * 0.4, y + h * 0.2), (x - w * 0.1, y - h * 0.35), (x + w * 0.2, y - h * 0.1), (x + w * 0.4, y + h * 0.3)], mw(0.008, 0.002)) * 0.6)
    cv.over(darken(col, 0.4), lines([((x - w * 0.4, y + h * 0.35), (x + w * 0.4, y + h * 0.35))], mw(0.006, 0.002)) * 0.5)


def radial_prison(cv, cx, cy, R, sq=1.0, n=7, gap=None, col='#9a9a96', roof='#5a5a5c'):
    """Eastern State seen from above: a central rotunda with a watch tower and n long cell blocks radiating like the
    spokes of a wheel, each cell block lined with small walled exercise yards; sq squashes y for an oblique view."""
    gap = gap if gap is not None else 90.0
    span = 360.0 - 64.0
    angs = [90 + 32 + span * k / (n - 1) for k in range(n)]
    yards, blocks = Z(), []
    for a in angs:
        r = math.radians(a)
        ux, uy = math.cos(r), math.sin(r) * sq
        L = R * (0.95 if k_long(a) else 0.70)
        x1, y1 = cx + ux * L, cy + uy * L
        bw = R * 0.075
        px, py = -math.sin(r) * bw, math.cos(r) * bw * sq
        blk = poly([(cx + px, cy + py), (x1 + px, y1 + py), (x1 - px, y1 - py), (cx - px, cy - py)])
        ys = []
        for t in np.linspace(0.25, 0.95, 7):
            mx, my = cx + ux * L * t, cy + uy * L * t
            for e in (-1, 1):
                ex, ey = mx + e * px * 2.1, my + e * py * 2.1
                ys.append(poly([(ex - ux * L * 0.045 - px * 0.9, ey - uy * L * 0.045 - py * 0.9), (ex + ux * L * 0.045 - px * 0.9, ey + uy * L * 0.045 - py * 0.9),
                                (ex + ux * L * 0.045 + px * 0.9, ey + uy * L * 0.045 + py * 0.9), (ex - ux * L * 0.045 + px * 0.9, ey - uy * L * 0.045 + py * 0.9)]))
        yards = union(yards, *ys)
        blocks.append((blk, (cx, cy), (x1, y1)))
    S(cv, yards, '#b8b8b2', bv=0.002, gl=0.1, sh=0.25, ol=0.4)
    for (blk, a_, b_) in blocks:
        S(cv, blk, col, bv=R * 0.03, gl=0.3, sh=0.4, ol=0.5)
        D(cv, line([a_, b_], max(0.002, R * 0.018)), roof)
        cv.over('#d8e0e8', ells([(a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t, R * 0.012, R * 0.012 * max(sq, 0.5)) for t in np.linspace(0.2, 0.95, 8)]) * 0.8)
    S(cv, ell(cx, cy, R * 0.16, R * 0.16 * sq), '#a8a8a4', bv=R * 0.04, gl=0.3, sh=0.4)
    S(cv, union(rect(cx - R * 0.045, cy - R * 0.30, cx + R * 0.045, cy), ell(cx, cy - R * 0.30, R * 0.045, R * 0.02)), hgrad('#c8c8c4', '#6a6a68', cx - R * 0.045, cx + R * 0.045), bv=R * 0.015, gl=0.3, sh=0.35)


def k_long(a):
    return int(a) % 2 == 0


def gatehouse(cv, cx, base, w, h, col='#8a8a86'):
    """The castle-like front of Eastern State: a crenellated gate block between two towers."""
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.1), darken(col, 0.15), base - h, base), bv=0.006, gl=0.2, sh=0.35)
    cren = union(*[rect(x, base - h - h * 0.12, x + w * 0.05, base - h + 0.002) for x in np.arange(cx - w / 2, cx + w / 2 - w * 0.04, w * 0.1)])
    S(cv, cren, col, bv=0.003, gl=0.2, sh=0.2)
    for k in (-1, 1):
        tx = cx + k * w * 0.30
        S(cv, rect(tx - w * 0.09, base - h * 1.55, tx + w * 0.09, base), hgrad(lighten(col, 0.12), darken(col, 0.2), tx - w * 0.09, tx + w * 0.09), bv=0.006, gl=0.2, sh=0.35)
        S(cv, union(*[rect(x, base - h * 1.67, x + w * 0.04, base - h * 1.55 + 0.002) for x in np.arange(tx - w * 0.09, tx + w * 0.07, w * 0.07)]), col, bv=0.003, sh=0.2)
        D(cv, union(*[rect(tx - w * 0.012, base - h * y, tx + w * 0.012, base - h * y + h * 0.12) for y in (1.3, 0.9)]), '#2a2a2a', depth=-1)
    D(cv, rarch(cx, base - h * 0.45, w * 0.16, base), '#1a1a1c', depth=-1)


def rowhouses(cv, x0, x1, base, h, rng, cols=('#8a4a3a', '#7a3e32', '#9a5a44', '#6a3a30')):
    x = x0
    k = 0
    while x < x1:
        w = 0.035 + 0.02 * rng.random()
        hh = h * (0.8 + 0.4 * rng.random())
        S(cv, rect(x, base - hh, x + w, base), cols[k % len(cols)], bv=0.002, gl=0.1, sh=0.2, ol=0.35)
        D(cv, union(*[rect(x + w * 0.2, base - hh + hh * t, x + w * 0.4, base - hh + hh * t + hh * 0.15) for t in (0.2, 0.55)] +
                    [rect(x + w * 0.6, base - hh + hh * t, x + w * 0.8, base - hh + hh * t + hh * 0.15) for t in (0.2, 0.55)]), '#3a3434', depth=-1)
        S(cv, rect(x - 0.002, base - hh - 0.008, x + w + 0.002, base - hh), '#3a3434', bv=0.002, sh=0.1)
        x += w + 0.002
        k += 1


def saddle_tank(cv, cx, rail, L, d=1, col='#2a5aa8', trim='#c83a2a', smoke_=True):
    """A tiny Darjeeling B-class 0-4-0 saddle-tank engine in side view; L = length; front towards d."""
    X = lambda u: cx + d * u * L
    Y = lambda v: rail - v * L
    R = lambda u0, v0, u1, v1: rect(min(X(u0), X(u1)), Y(max(v0, v1)), max(X(u0), X(u1)), Y(min(v0, v1)))
    if smoke_:
        puffs(cv, [(X(0.34 - 0.18 * i), Y(0.80 + 0.12 * i), L * (0.07 + 0.04 * i)) for i in range(5)], col='#f2f2ee', a=0.9)
    for u in (-0.16, 0.16):
        wheel(cv, X(u), Y(0.10), 0.10 * L, col='#c83a2a', spokes=8)
    S(cv, R(-0.46, 0.18, 0.46, 0.24), '#2a2a2e', bv=0.004, sh=0.3)
    S(cv, R(-0.10, 0.24, 0.40, 0.44), vgrad(lighten(col, 0.25), darken(col, 0.2), Y(0.44), Y(0.24)), bv=0.012, gl=0.6, sh=0.3)
    S(cv, ell(X(0.15), Y(0.44), 0.26 * L, 0.10 * L) * band(-9, Y(0.44)), col, bv=0.01, gl=0.6, sh=0.2)
    S(cv, R(-0.44, 0.24, -0.10, 0.62), col, bv=0.008, gl=0.4, sh=0.3)
    S(cv, R(-0.48, 0.60, -0.06, 0.66), '#2a2a2e', bv=0.004, gl=0.3, sh=0.3)
    D(cv, R(-0.36, 0.42, -0.18, 0.54), '#f8e8b0')
    S(cv, union(R(0.30, 0.44, 0.38, 0.70), R(0.28, 0.68, 0.40, 0.74)), '#2a2a2e', bv=0.004, gl=0.4, sh=0.3)
    S(cv, R(0.44, 0.14, 0.50, 0.26), trim, bv=0.003, gl=0.3, sh=0.2)
    glowdot(cv, X(0.42), Y(0.40), 0.03 * L, '#fff2c0', 0.8)


def loop_track(cv, cx, cy, rx, ry, w=0.008, col='#5a4a3a'):
    S(cv, ring(cx, cy, rx, ry, w * 2.2), '#a89878', bv=0.002, gl=0.1, sh=0.2, ol=0.35)
    cv.over(col, union(ring(cx, cy, rx - w * 0.5, ry - w * 0.5, mw(0.006, 0.0018)), ring(cx, cy, rx + w * 0.5, ry + w * 0.5, mw(0.006, 0.0018))))


def tea_rows(cv, m, y0, y1, n, col='#4a8a3a'):
    for k in range(n):
        y = y0 + (y1 - y0) * k / n
        cv.over(darken(col, 0.25), curve([(XL, y), (0.2, y + 0.02), (0.6, y - 0.01), (XR, y + 0.015)], mw(0.016, 0.006)) * m * 0.6)
        cv.over(lighten(col, 0.25), curve([(XL, y - 0.008), (0.2, y + 0.012), (0.6, y - 0.018), (XR, y + 0.007)], mw(0.01, 0.004)) * m * 0.5)


def snow_peaks(cv, y, pts, col='#c8d0e0'):
    m = poly([(pts[0][0], y)] + pts + [(pts[-1][0], y)])
    S(cv, m, vgrad('#f8fafc', col, min(p[1] for p in pts), y), bv=0.01, gl=0.4, sh=0.2, ol=0.3)
    KS.rock_face(cv, m, 29, a=0.85, ribs=1.1)


def tree_sketch(cv, x0, y0, x1, y1, ink='#4a3a2a', w=0.003):
    """A branching tree of descent drawn in ink in the box: one root, forking upward into many twigs."""
    segs = []

    def br(x, y, ang, L, depth):
        if depth == 0:
            return
        x2, y2 = x + math.cos(ang) * L, y - math.sin(ang) * L
        segs.append(((x, y), (x2, y2)))
        br(x2, y2, ang + 0.42, L * 0.72, depth - 1)
        br(x2, y2, ang - 0.38, L * 0.70, depth - 1)
    br((x0 + x1) / 2, y1, math.pi / 2, (y1 - y0) * 0.32, 5)
    cv.over(ink, lines(segs, w) * 0.85)


def green_book(cv, cx, cy, w, h, ang=0, cloth='#2a5a3a', gilt=GOLD, open_=True):
    """A green clothbound book seen from above, open: cream pages framed by the green boards, a gilt-banded spine."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    S(cv, R_(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.02)), vgrad(lighten(cloth, 0.12), darken(cloth, 0.15), cy - h / 2, cy + h / 2), bv=w * 0.03, gl=0.3, sh=0.45, ol=0.55)
    if open_:
        for k in (-1, 1):
            pg = poly([(cx, cy - h * 0.42), (cx + k * w * 0.46, cy - h * 0.45), (cx + k * w * 0.46, cy + h * 0.42), (cx, cy + h * 0.45)])
            S(cv, R_(pg), vgrad('#fbf4e0', '#e0d4b4', cy - h / 2, cy + h / 2), bv=w * 0.02, gl=0.2, sh=0.2, ol=0.4)
            cv.over('#7a6a50', R_(lines([((cx + k * w * 0.06, cy - h * 0.30 + i * h * 0.075), (cx + k * w * 0.40, cy - h * 0.31 + i * h * 0.075)) for i in range(9)], mw(0.006, 0.0018))) * 0.45)
        cv.over(darken(cloth, 0.3), R_(line([(cx, cy - h * 0.45), (cx, cy + h * 0.45)], mw(0.008, 0.003))) * 0.6)
    else:
        cv.over(gilt, R_(union(*[rect(cx - w / 2, cy - h / 2 + h * t, cx - w * 0.40, cy - h / 2 + h * t + h * 0.03) for t in (0.1, 0.3, 0.7, 0.86)])) * 0.9)


def microscope(cv, x, base, s, col=BRASS):
    S(cv, poly([(x - s * 0.30, base), (x + s * 0.30, base), (x + s * 0.20, base - s * 0.08), (x - s * 0.20, base - s * 0.08)]), '#2a2a2a', bv=s * 0.03, gl=0.4, sh=0.3)
    S(cv, line([(x - s * 0.05, base - s * 0.08), (x - s * 0.12, base - s * 0.60)], s * 0.08), col, bv=s * 0.03, gl=0.6, sh=0.3)
    S(cv, rot(rect(x - s * 0.06, base - s * 0.95, x + s * 0.06, base - s * 0.45), -18, x, base - s * 0.7), col, bv=s * 0.03, gl=0.7, sh=0.3)
    S(cv, rect(x - s * 0.18, base - s * 0.36, x + s * 0.22, base - s * 0.32), '#2a2a2a', bv=s * 0.01, gl=0.3, sh=0.2)


def beetle(cv, x, y, s, col='#2a5a3a'):
    S(cv, union(ell(x, y, s * 0.30, s * 0.42), ell(x, y - s * 0.48, s * 0.16, s * 0.12)), vgrad(lighten(col, 0.3), darken(col, 0.2), y - s * 0.6, y + s * 0.4), bv=s * 0.1, gl=0.8, sh=0.2, ol=0.5)
    cv.over('#1a1a1a', union(line([(x, y - s * 0.38), (x, y + s * 0.4)], mw(0.006, 0.0015)), lines([((x - s * 0.28, y + s * k * 0.2), (x - s * 0.5, y + s * (k * 0.2 + 0.15))) for k in (-1, 0, 1)] +
                                                                                                     [((x + s * 0.28, y + s * k * 0.2), (x + s * 0.5, y + s * (k * 0.2 + 0.15))) for k in (-1, 0, 1)], mw(0.006, 0.0015))))


def obs_dome(cv, cx, base, r, col='#f4f4f2', slit=True, scope=0.0, ang=58):
    """An observatory dome on a drum; slit open; scope > 0 draws the long refractor in the slit pointing up at ang."""
    S(cv, rect(cx - r, base - r * 0.55, cx + r, base), vgrad('#e8e4dc', '#a8a49c', base - r * 0.55, base), bv=r * 0.05, gl=0.2, sh=0.35)
    dy = base - r * 0.55
    dm = ell(cx, dy, r * 1.02, r * 0.95) * band(-9, dy + 0.001)
    S(cv, dm, rgrad(cx - r * 0.4, dy - r * 0.7, r * 1.8, '#ffffff', '#b0b4c4'), bv=r * 0.12, gl=0.7, sh=0.35)
    if slit:
        sm = rect(cx - r * 0.12, dy - r * 0.95, cx + r * 0.12, dy) * dm
        D(cv, sm, '#141428', depth=-1)
        if scope:
            a = math.radians(ang)
            p0 = (cx, dy - r * 0.15)
            p1 = (cx + math.cos(a) * scope * 0.3, dy - r * 0.15 - math.sin(a) * scope)
            S(cv, line([p0, p1], r * 0.10) * sm, vgrad('#e8e8f0', '#8a8ea0', p1[1], p0[1]), bv=r * 0.03, gl=0.6, sh=0.0, ol=0.45)
            glowdot(cv, cx, dy - r * 0.80, r * 0.05, '#fff8e0', 0.7)


def lick_dome(cv, cx, base, r, ang=74):
    """The great dome of Lick Observatory with its shutter open: the 36-inch refractor's long tube rising on its
    pier inside the wide slit, the interior lit."""
    S(cv, rect(cx - r, base - r * 0.55, cx + r, base), vgrad('#e8e4dc', '#a8a49c', base - r * 0.55, base), bv=r * 0.05, gl=0.2, sh=0.35)
    dy = base - r * 0.55
    dm = ell(cx, dy, r * 1.02, r * 0.95) * band(-9, dy + 0.001)
    S(cv, dm, rgrad(cx - r * 0.4, dy - r * 0.7, r * 1.8, '#ffffff', '#b0b4c4'), bv=r * 0.12, gl=0.7, sh=0.35)
    sm = rect(cx - r * 0.28, dy - r * 0.99, cx + r * 0.28, dy + 0.002) * dm
    cv.over(vgrad('#1a1830', '#5a4048', dy - r, dy), sm)
    cv.add('#ffc890', blur(ell(cx, dy, r * 0.25, r * 0.3), r * 0.15) * sm * 0.5)
    for k in (-1, 1):                                                     # the open shutter leaves
        S(cv, rect(cx + k * r * 0.28 - r * 0.035, dy - r * 0.93, cx + k * r * 0.28 + r * 0.035, dy) * dm, '#d8dce4', bv=r * 0.02, gl=0.5, sh=0.3)
    S(cv, rect(cx - r * 0.05, dy - r * 0.25, cx + r * 0.05, dy) * sm, '#3a3440', bv=r * 0.02, gl=0.3, sh=0.2)     # the pier
    a = math.radians(ang)
    px, py = cx - r * 0.02, dy - r * 0.28
    p0 = (px - math.cos(a) * r * 0.30, py + math.sin(a) * r * 0.30)
    p1 = (px + math.cos(a) * r * 0.95, py - math.sin(a) * r * 0.95)
    tube = line([p0, p1], r * 0.22)
    S(cv, tube * sm, hgrad('#eef0f6', '#7a8094', px - r * 0.1, px + r * 0.2), bv=r * 0.04, gl=0.7, sh=0.2, ol=0.5)
    cv.over('#4a4e5e', lines([((p0[0] + (p1[0] - p0[0]) * t - r * 0.09, p0[1] + (p1[1] - p0[1]) * t), (p0[0] + (p1[0] - p0[0]) * t + r * 0.09, p0[1] + (p1[1] - p0[1]) * t)) for t in (0.15, 0.45, 0.85)], mw(0.008, 0.003)) * tube * sm * 0.8)
    S(cv, ell(px, py, r * 0.07, r * 0.07) * sm, '#2a2a34', bv=r * 0.02, gl=0.4, sh=0.2)


# ===================================================================================== the wonders
def _hawa_splash(cv):
    rng = cv.rng
    for (x0, x1) in ((XL, -0.06), (1.06, XR)):
        S(cv, rect(x0, 0.40, x1, 0.86), vgrad('#e89a8a', '#c87a6c', 0.40, 0.86), bv=0.006, gl=0.2, sh=0.3)
        cv.over('#f6e8e0', union(*[ring(x, 0.55, 0.03, 0.04, 0.003) for x in np.arange(x0 + 0.04, x1, 0.08)]) * 0.8)
        D(cv, union(*[rarch(x, 0.70, 0.04, 0.86) for x in np.arange(x0 + 0.04, x1, 0.08)]), '#6a3a34', depth=-1)
    camel(cv, 0.12, 0.98, 0.17, d=1, col='#c89a5c')
    S(cv, rect(0.74, 0.88, 0.92, 0.93), '#8a5a34', bv=0.004, gl=0.3, sh=0.3)
    wheel(cv, 0.83, 0.94, 0.035, col='#5a3a22', spokes=8)
    crowd(cv, XL + 0.02, 0.06, 0.98, 0.11, coats=('#e8c030', '#c83a6a', '#f4f0e6', '#3a7ac8', '#e86a2a'), hats=('turban', 'hair', 'veil', 'turban'), n=6)
    crowd(cv, 0.94, XR - 0.02, 0.98, 0.11, coats=('#c83a2a', '#f0a030', '#3a9a6a', '#e84a8a', '#f4f0e6'), hats=('turban', 'veil', 'turban', 'hair'), n=6)
    for (x, c) in ((0.32, '#e8c030'), (0.50, '#c83a6a'), (0.66, '#3a9a6a')):
        figure(cv, x, 0.99, 0.15, d=1 if x < 0.5 else -1, pose='walk', coat=c, robe=c, skin=SKINS[3], hat='turban', hatc='#f4f0e6')


@wonder('industrial', 'city', tod='noon', horizon=0.86, ground='#d8b48a', people='none', clouds=0.0, splash=_hawa_splash)
def hz_hawa_mahal(cv):
    cv.over(vgrad('#2a68c0', '#a8d0f0', 0.0, 0.86), band(-1, 0.86))
    street = band(0.86, 1.02)
    cv.over(vgrad('#d8b48a', '#b88a60', 0.86, 1.0), street)
    if ICON:
        hawa_facade(cv, 0.50, 0.97, 1.05)
    else:
        hawa_facade(cv, 0.50, 0.88, 1.12)


def _loc_splash(cv):
    pass


@wonder('industrial', 'hall', tod='day', horizon=0.80, people='none', splash=_loc_splash)
def hz_library_of_congress(cv):
    if ICON:
        cv.fill(vgrad('#5a8ac8', '#d8e8f4', 0.0, 0.8))
        cv.over(vgrad('#7aa05a', '#4a7a3a', 0.86, 1.0), band(0.86, 1.02))
        STN = '#d8d2c2'
        S(cv, rect(0.04, 0.62, 0.96, 0.88), vgrad(lighten(STN, 0.05), darken(STN, 0.18), 0.62, 0.88), bv=0.008, gl=0.2, sh=0.35)
        D(cv, union(*[rarch(x, 0.71, 0.05, 0.80) for x in (0.10, 0.20, 0.80, 0.90)]), '#3a3a44', depth=-1)
        S(cv, rect(0.30, 0.50, 0.70, 0.88), lighten(STN, 0.06), bv=0.006, gl=0.3, sh=0.35)
        for x in np.linspace(0.33, 0.67, 6):
            S(cv, rect(x - 0.016, 0.56, x + 0.016, 0.86), hgrad('#f4f0e6', '#b8b2a2', x - 0.016, x + 0.016), bv=0.006, gl=0.4, sh=0.25)
        S(cv, rect(0.29, 0.50, 0.71, 0.56), STN, bv=0.004, gl=0.3, sh=0.3)
        S(cv, poly([(0.29, 0.50), (0.50, 0.43), (0.71, 0.50)]), lighten(STN, 0.04), bv=0.004, gl=0.3, sh=0.3)
        S(cv, rect(0.36, 0.30, 0.64, 0.44), STN, bv=0.006, gl=0.3, sh=0.3)          # the drum
        D(cv, union(*[rarch(x, 0.37, 0.03, 0.42) for x in np.linspace(0.39, 0.61, 5)]), '#3a3a44', depth=-1)
        dm = ell(0.50, 0.30, 0.15, 0.13) * band(-9, 0.30)
        S(cv, dm, rgrad(0.45, 0.22, 0.2, '#fff0a0', '#a87a1a'), bv=0.02, gl=0.8, sh=0.3)
        cv.over('#8a5a10', lines([((0.50 + k * 0.05, 0.30), (0.50 + k * 0.012, 0.175)) for k in (-2, -1, 0, 1, 2)], 0.004) * dm * 0.5)
        S(cv, rect(0.48, 0.12, 0.52, 0.175), STN, bv=0.003, gl=0.3, sh=0.2)
        S(cv, ell(0.50, 0.10, 0.018, 0.024), GOLD, bv=0.004, gl=0.8, sh=0.1)
        glowdot(cv, 0.50, 0.085, 0.012, '#fff8c0', 0.8)
        return
    # the Main Reading Room
    cv.fill(vgrad('#c8b898', '#8a7a5a', 0.0, 0.80))
    coffers(cv, 0.50, 0.58, 0.95, 0.56)
    for (x, c) in ((-0.06, '#c8d8c0'), (0.30, '#d8c8a0'), (0.70, '#d8c8a0'), (1.06, '#c8d8c0')):
        m = lunette(cv, x, 0.30, 0.20, 0.44, glass=c)
        if x == 0.70:
            cv.over('#f4f4ee', (ell(0.70, 0.40, 0.04, 0.035) * band(-9, 0.40) + rect(0.66, 0.40, 0.74, 0.44)).clip(0, 1) * m)
            cv.over('#f4f4ee', rect(0.695, 0.33, 0.705, 0.37) * m)
    S(cv, rect(XL, 0.44, XR, 0.50), '#a88a5a', bv=0.006, gl=0.3, sh=0.35)
    for x in (-0.20, 0.12, 0.88, 1.20):                                     # marble columns with statues
        S(cv, rect(x - 0.035, 0.20, x + 0.035, 0.80), hgrad('#e8d8c0', '#8a6a4a', x - 0.035, x + 0.035), bv=0.012, gl=0.5, sh=0.35)
        S(cv, rect(x - 0.05, 0.18, x + 0.05, 0.22), GOLD, bv=0.006, gl=0.6, sh=0.3)
        figure(cv, x, 0.18, 0.14, d=1, pose='stand', coat='#e8e0d0', robe='#e8e0d0', skin='#e8e0d0', hat='hair', hatc='#d8d0c0')
    for y in (0.54, 0.62):                                                  # galleries of book stacks
        S(cv, rect(XL, y, XR, y + 0.06), '#5a3a22', bv=0.004, gl=0.2, sh=0.3)
        cv.over('#8a4a2a', union(*[rect(x, y + 0.008, x + 0.006, y + 0.055) for x in np.arange(XL, XR, 0.012)]) * 0.8)
        cv.over('#3a5a3a', union(*[rect(x, y + 0.008, x + 0.006, y + 0.055) for x in np.arange(XL + 0.004, XR, 0.03)]) * 0.8)
    floor = band(0.70, 1.02)
    cv.over(vgrad('#8a6a4a', '#5a3a22', 0.70, 1.0), floor)
    for (ry, n) in ((0.10, 7), (0.18, 11), (0.26, 15)):                     # concentric desks
        S(cv, ring(0.50, 0.84, 0.30 + ry * 1.6, ry, 0.018) * band(0.76, 1.1), '#6a3a1e', bv=0.004, gl=0.4, sh=0.35)
        for k in range(n):
            a = math.radians(200 + 140 * k / max(1, n - 1)) if False else math.radians(180 * (k + 0.5) / n)
            lx, ly = 0.50 + math.cos(a) * (0.30 + ry * 1.6), 0.84 + math.sin(a) * ry
            if ly < 1.0:
                green_lamp(cv, lx, ly - 0.025, 0.012)
    S(cv, ell(0.50, 0.84, 0.13, 0.05), '#7a4a2a', bv=0.01, gl=0.4, sh=0.35)
    S(cv, rect(0.37, 0.78, 0.63, 0.84), vgrad('#8a5a32', '#5a3a1e', 0.78, 0.84), bv=0.006, gl=0.3, sh=0.3)
    S(cv, ell(0.50, 0.78, 0.13, 0.04), '#9a6a3a', bv=0.006, gl=0.4, sh=0.2)
    green_lamp(cv, 0.44, 0.75, 0.016)
    green_lamp(cv, 0.56, 0.75, 0.016)
    for (x, b, d) in ((0.04, 0.97, 1), (0.22, 0.99, 1), (0.80, 0.99, -1), (0.96, 0.97, -1)):
        figure(cv, x, b, 0.14, d=d, pose='sit', coat='#2a2a30', legs='#2a2a30', skin=SKINS[1], hat='hair')


def _wave_splash(cv):
    pass


@wonder('industrial', 'parchment', people='none', splash=_wave_splash)
def hz_great_wave(cv):
    if ICON:
        wave_print(cv, 0.02, 0.02, 0.98, 0.98, paper='#efe4c8')
        return
    cv.fill(vgrad('#c8a878', '#8a6a44', 0.0, 0.66))                        # the printer's workshop
    cv.img = np.clip(cv.img * (0.94 + 0.12 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over('#5a3a22', union(*[rect(x - 0.012, 0.0, x + 0.012, 0.66) for x in (XL + 0.08, 0.02, 1.0, XR - 0.06)]))
    cv.over('#4a3a2a', line([(XL, 0.10), (XR, 0.10)], 0.004))
    for x in np.arange(XL + 0.12, XR - 0.1, 0.17):                         # prints hung up to dry
        if 0.0 < x < 0.95:
            continue
        wave_print(cv, x, 0.11, x + 0.12, 0.27, boat=False)
        cv.over('#2a2a2a', rect(x + 0.05, 0.10, x + 0.07, 0.12))
    for x in (0.04, 0.80):
        wave_print(cv, x, 0.11, x + 0.14, 0.30, boat=False)
        cv.over('#2a2a2a', rect(x + 0.06, 0.10, x + 0.08, 0.12))
    mat = band(0.66, 1.02)
    cv.over(vgrad('#d8c890', '#a89860', 0.66, 1.0), mat)
    cv.over('#8a7a48', lines([((XL, y), (XR, y)) for y in np.arange(0.70, 1.0, 0.06)], 0.002) * mat * 0.5)
    S(cv, rect(-0.20, 0.78, 0.40, 0.82), '#6a4428', bv=0.006, gl=0.3, sh=0.35)   # the low table
    S(cv, rect(-0.18, 0.82, -0.15, 0.90), '#4a2e1a', bv=0.004, sh=0.3)
    S(cv, rect(0.37, 0.82, 0.40, 0.90), '#4a2e1a', bv=0.004, sh=0.3)
    for (x, y, w, h) in ((-0.10, 0.75, 0.12, 0.05), (0.06, 0.76, 0.10, 0.04)):
        wood_block(cv, x, y, w, h)
    for (x, c) in ((0.22, '#1e3a8a'), (0.30, '#3a6ab8')):
        S(cv, ell(x, 0.775, 0.035, 0.012), '#e8e0d0', bv=0.004, gl=0.4, sh=0.3)
        D(cv, ell(x, 0.772, 0.026, 0.007), c)
    S(cv, union(line([(0.34, 0.77), (0.38, 0.71)], 0.006), ell(0.335, 0.775, 0.008, 0.006)), '#8a6a3a', bv=0.003, sh=0.2)
    P = figure(cv, 0.55, 0.96, 0.50, d=-1, pose='stand', coat='#3a4a6a', robe='#3a4a6a', skin=SKINS[1], hat='hair')
    wave_print(cv, 0.40, 0.53, 0.70, 0.78, paper='#f2e8cc')                 # the freshly pulled sheet, lifted from the block
    for (hx, hy) in ((0.40, 0.545), (0.70, 0.545)):
        S(cv, ell(hx, hy, 0.016, 0.014), SKINS[1], bv=0.004, gl=0.2, sh=0.2)


def _esp_splash(cv):
    pass


@wonder('industrial', 'town', tod='day', horizon=0.20, ground='#8a8a84', people='none', clouds=0.3, splash=_esp_splash)
def hz_eastern_state_penitentiary(cv):
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#c8ccd0', '#9a9e9e', 0.0, 1.0))
        cv.over('#b8bcb8', rect(0.06, 0.06, 0.94, 0.94))
        radial_prison(cv, 0.50, 0.46, 0.56, sq=1.0)
        S(cv, rect(0.40, 0.88, 0.60, 0.96), '#7a7a76', bv=0.006, gl=0.2, sh=0.3)
        return
    cv.over(vgrad('#8a929a', '#c8ccd0', 0.0, 0.20), band(-1, 0.20))
    cv.over(vgrad('#9a9890', '#7a7a74', 0.20, 1.0), band(0.20, 1.02))
    for y in np.arange(0.22, 1.0, 0.11):                                  # city blocks of brick rowhouses
        rowhouses(cv, XL, -0.10, y + 0.07, 0.05, rng)
        rowhouses(cv, 1.10, XR, y + 0.07, 0.05, rng)
    rowhouses(cv, XL, XR, 0.25, 0.045, rng)
    wall = poly([(-0.06, 0.30), (1.06, 0.30), (1.10, 0.94), (-0.10, 0.94)])
    S(cv, wall, '#8a8a86', bv=0.008, gl=0.2, sh=0.4)
    cv.over('#c8ccc4', poly([(-0.03, 0.32), (1.03, 0.32), (1.06, 0.92), (-0.06, 0.92)]))
    radial_prison(cv, 0.50, 0.58, 0.62, sq=0.52)
    gatehouse(cv, 0.50, 0.98, 0.34, 0.10)
    cv.over('#e8ecf0', band(-1, 0.20) * 0.15)


def kangchenjunga(cv, base):
    """The Kangchenjunga massif as seen from Darjeeling: a broad wall of snow summits - Kabru to the left, the
    main twin summit in the middle, Pandim to the right - with rock buttresses and gullies in blue shadow."""
    P = [(XL, base - 0.02), (-0.18, base - 0.09), (-0.10, base - 0.15), (-0.04, base - 0.13), (0.04, base - 0.21), (0.10, base - 0.19),
         (0.17, base - 0.24), (0.24, base - 0.19), (0.31, base - 0.26), (0.38, base - 0.31), (0.43, base - 0.29), (0.48, base - 0.33),
         (0.53, base - 0.30), (0.59, base - 0.26), (0.66, base - 0.27), (0.73, base - 0.20), (0.80, base - 0.22), (0.86, base - 0.18),
         (0.93, base - 0.13), (1.00, base - 0.15), (1.08, base - 0.09), (1.17, base - 0.11), (XR, base - 0.05)]
    m = poly([(XL, base)] + P + [(XR, base)])
    S(cv, m, vgrad('#ffffff', '#c8d4e8', base - 0.33, base), bv=0.006, gl=0.5, sh=0.15, ol=0.3)
    shade = Z()
    rock = Z()
    for i in range(1, len(P) - 1):
        x, y = P[i]
        if y < P[i - 1][1] and y < P[i + 1][1]:                          # a summit: its left face in shadow, gullies
            xl, yl = P[i - 1]
            shade = union(shade, poly([(x, y), (xl + (x - xl) * 0.3, base), (x + 0.012, base)]))
            for k in range(3):
                gx = x + (k - 1) * 0.03
                rock = union(rock, curve([(gx, y + 0.03 + 0.01 * k), (gx - 0.01, y + 0.08), (gx + 0.006, base - 0.02)], mw(0.006, 0.002)))
    cv.over('#8a9cc0', shade * m * 0.45)
    cv.over('#6a7488', rock * m * 0.5)
    cv.over('#ffffff', blur(band(base - 0.03, base + 0.02), 0.02) * 0.7)


def _dhr_splash(cv):
    pass


@wonder('industrial', 'mountain', tod='day', horizon=0.34, ground='#5a8a3a', people='none', clouds=0.0, splash=_dhr_splash)
def hz_darjeeling_railway(cv):
    sk = 0.40 if ICON else 0.48
    cv.over(vgrad('#3a7ac8', '#c8dcec', 0.0, sk), band(-1, sk))
    if ICON:
        snow_peaks(cv, 0.40, [(-0.05, 0.40), (0.20, 0.20), (0.34, 0.30), (0.56, 0.10), (0.78, 0.26), (1.05, 0.18)])
        cv.over('#ffffff', blur(band(0.34, 0.44), 0.03) * 0.8)
        hill = blob([(XL, 0.50), (0.20, 0.44), (0.60, 0.42), (XR, 0.48), (XR, 1.04), (XL, 1.04)])
        cv.over(vgrad('#6aa04a', '#3a6a2a', 0.42, 1.0), hill)
        tea_rows(cv, hill, 0.50, 1.0, 11)
    else:
        kangchenjunga(cv, 0.46)
        for (y, c, amp) in ((0.47, '#7a90a8', 0.02), (0.50, '#5a7a88', 0.025), (0.53, '#4a6a5a', 0.03)):   # the blue foothill ridges
            cv.over(c, blob([(XL, y + amp), (-0.05, y), (0.25, y + amp), (0.55, y - amp * 0.5), (0.85, y + amp * 0.7), (XR, y), (XR, 0.70), (XL, 0.70)]))
        for (x, y) in ((0.98, 0.50), (1.04, 0.495), (1.10, 0.50), (1.16, 0.505), (1.22, 0.50)):      # Darjeeling on its ridge
            S(cv, rect(x - 0.022, y - 0.02, x + 0.022, y + 0.008), '#f2ece0', bv=0.002, sh=0.3)
            S(cv, poly([(x - 0.026, y - 0.02), (x, y - 0.04), (x + 0.026, y - 0.02)]), ('#c83a2a', '#3a7a5a', '#c8502a', '#3a6a8a')[int(x * 50) % 4], bv=0.002, sh=0.2)
        hill = blob([(XL, 0.60), (0.20, 0.56), (0.60, 0.55), (XR, 0.58), (XR, 1.04), (XL, 1.04)])
        cv.over(vgrad('#6aa04a', '#3a6a2a', 0.55, 1.0), hill)
        tea_rows(cv, hill, 0.60, 1.0, 9)
    if ICON:
        S(cv, ell(0.50, 0.66, 0.24, 0.10), '#4a8a3a', bv=0.01, gl=0.2, sh=0.3)
        for (x, y, c) in ((0.42, 0.63, '#e84a4a'), (0.52, 0.61, '#f0c030'), (0.60, 0.65, '#e86aa0')):
            cv.over(c, ell(x, y, 0.025, 0.015))
        loop_track(cv, 0.50, 0.70, 0.38, 0.16, w=0.022)
        S(cv, curve([(0.12, 0.70), (0.06, 0.82), (0.02, 0.98)], 0.044), '#a89878', bv=0.002, gl=0.1, sh=0.2, ol=0.35)
        saddle_tank(cv, 0.58, 0.88, 0.40, d=1)
        return
    S(cv, ell(0.50, 0.78, 0.34, 0.07), '#4a8a3a', bv=0.01, gl=0.2, sh=0.3)          # the Batasia loop garden
    for (x, y, c) in ((0.34, 0.77, '#e84a4a'), (0.44, 0.75, '#f0c030'), (0.58, 0.76, '#e86aa0'), (0.66, 0.79, '#f4f0e6'), (0.40, 0.80, '#f0c030')):
        cv.over(c, ell(x, y, 0.025, 0.012))
    S(cv, union(rect(0.49, 0.66, 0.51, 0.78), rect(0.47, 0.76, 0.53, 0.785)), '#d8d4cc', bv=0.003, gl=0.3, sh=0.2)
    loop_track(cv, 0.50, 0.80, 0.66, 0.145, w=0.022)
    S(cv, curve([(-0.14, 0.86), (XL, 0.98)], 0.05), '#a89878', bv=0.002, gl=0.1, sh=0.2, ol=0.35)
    for (x, c) in ((1.00, '#2a5aa8'), (1.30, '#2a5aa8')):
        carriage(cv, x, 0.952, 0.28, col=c, roof='#5a5a5a')
    saddle_tank(cv, 0.62, 0.955, 0.42, d=-1)


def _origin_splash(cv):
    pass


@wonder('industrial', 'interior', people='none', splash=_origin_splash)
def hz_origin_of_species(cv):
    WAL = '#6a4428'
    if ICON:
        cv.fill(vgrad('#8a5a34', '#4a2e1a', 0.0, 1.0))
        cv.over('#7a4a2a', lines([((-0.1, y), (1.1, y + 0.03)) for y in np.arange(0.02, 1.0, 0.09)], 0.004) * 0.4)
        S(cv, rot(rect(0.10, 0.12, 0.62, 0.86), 6, 0.36, 0.49), '#f2e8cc', bv=0.006, gl=0.2, sh=0.4)
        tree_sketch(cv, 0.12, 0.16, 0.58, 0.86, w=0.009)
        green_book(cv, 0.64, 0.62, 0.56, 0.42, ang=-12, open_=True)
        return
    cv.fill(vgrad('#a89070', '#6a5238', 0.0, 0.66))                        # the study
    cv.img = np.clip(cv.img * (0.94 + 0.10 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    win = rect(0.30, 0.06, 0.70, 0.56)
    cv.over(vgrad('#a8c8e0', '#d8e8d0', 0.06, 0.40), win)
    cv.over(vgrad('#6a9a4a', '#3a6a2a', 0.38, 0.56), rect(0.30, 0.38, 0.70, 0.56))
    gh = rect(0.42, 0.28, 0.62, 0.42)
    S(cv, union(gh, poly([(0.42, 0.28), (0.52, 0.22), (0.62, 0.28)])), '#d8e8ec', bv=0.004, gl=0.6, sh=0.2)
    cv.over('#8a9a9a', lines([((x, 0.24), (x, 0.42)) for x in np.arange(0.44, 0.62, 0.025)], 0.002) * 0.8)
    for x in (0.34, 0.66):
        K.tree(cv, x, 0.50, 0.16, kind='round', leaf='#4a8a3a')
    S(cv, sub(rect(0.28, 0.04, 0.72, 0.58), win), '#f2ece0', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#f2ece0', union(rect(0.495, 0.06, 0.505, 0.56), rect(0.30, 0.30, 0.70, 0.31)))
    S(cv, rect(-0.24, 0.16, 0.02, 0.66), '#5a3a22', bv=0.008, gl=0.3, sh=0.35)   # specimen drawers
    for i in range(5):
        for j in range(3):
            y = 0.20 + 0.09 * i
            x = -0.22 + 0.08 * j
            S(cv, rect(x, y, x + 0.07, y + 0.08), '#7a4e2c', bv=0.004, gl=0.3, sh=0.2)
            S(cv, ell(x + 0.035, y + 0.04, 0.008, 0.006), GOLD, bv=0.002, gl=0.7, sh=0.0)
    S(cv, rect(0.96, 0.22, 1.22, 0.44), '#5a3a22', bv=0.008, gl=0.3, sh=0.35)    # a case of pinned beetles
    D(cv, rect(0.98, 0.24, 1.20, 0.42), '#f2ead6')
    for (x, y, c) in ((1.02, 0.29, '#2a5a3a'), (1.09, 0.29, '#6a2a1a'), (1.16, 0.29, '#2a3a6a'), (1.02, 0.37, '#8a6a1a'), (1.09, 0.37, '#1a3a2a'), (1.16, 0.37, '#5a2a5a')):
        beetle(cv, x, y, 0.045, col=c)
    cv.add('#ffffff', poly([(0.98, 0.24), (1.04, 0.24), (0.98, 0.32)]) * 0.15)
    desk = band(0.66, 1.02)
    cv.over(vgrad('#7a4a2a', '#4a2a16', 0.66, 1.0), desk)
    cv.over('#5a3420', lines([((XL, y), (XR, y + 0.02)) for y in np.arange(0.70, 1.0, 0.05)], 0.003) * desk * 0.5)
    S(cv, rot(rect(-0.10, 0.74, 0.22, 0.96), 4, 0.06, 0.85), '#f2e8cc', bv=0.004, gl=0.2, sh=0.35)
    tree_sketch(cv, -0.08, 0.75, 0.20, 0.95, w=0.003)
    green_book(cv, 0.50, 0.82, 0.36, 0.20, ang=-4, open_=True)
    green_book(cv, 0.80, 0.90, 0.16, 0.10, ang=10, open_=False)
    microscope(cv, 1.06, 0.80, 0.22)
    for (x, y) in ((0.86, 0.76), (0.92, 0.78)):                             # finch skulls
        S(cv, union(ell(x, y, 0.018, 0.014), poly([(x + 0.014, y - 0.004), (x + 0.04, y + 0.002), (x + 0.014, y + 0.008)])), '#f2ece0', bv=0.004, gl=0.4, sh=0.3)
        D(cv, ell(x - 0.004, y - 0.002, 0.005, 0.005), '#3a3028')


def _lick_splash(cv):
    pass


@wonder('industrial', 'mountain', tod='dusk', horizon=0.62, ground='#8a6a5a', people='none', clouds=0.0, splash=_lick_splash)
def hz_lick_observatory(cv):
    cv.over(vgrad('#2a2052', '#c88aa8', 0.0, 0.64), band(-1, 0.64))
    K.stars(cv, 30, region=lambda x, y: y < 0.30)
    if ICON:
        mtn = blob([(-0.10, 1.04), (-0.10, 0.80), (0.00, 0.72), (0.14, 0.74), (0.30, 0.64), (0.70, 0.62), (0.90, 0.68), (1.10, 0.72), (1.10, 1.04)])
        S(cv, mtn, vgrad('#b08a62', '#4a3a3a', 0.60, 1.0), bv=0.01, gl=0.1, sh=0.3)
        tex(cv, mtn, 0.2, 30)
        rng = cv.rng
        for _ in range(26):
            x, y = 1.1 * rng.random() - 0.05, 0.74 + 0.24 * rng.random()
            cv.over('#3a4a2a', blobm(x, y, 0.018, 0.012, rng, 0.3, 7) * mtn * 0.85)
        S(cv, rect(0.16, 0.54, 0.62, 0.64), vgrad('#f0ece4', '#b8b0a8', 0.54, 0.64), bv=0.006, gl=0.2, sh=0.35)
        D(cv, union(*[rarch(x, 0.585, 0.03, 0.625) for x in np.arange(0.24, 0.60, 0.065)]), '#3a3048', depth=-1)
        lick_dome(cv, 0.68, 0.66, 0.26)
        obs_dome(cv, 0.17, 0.63, 0.09, slit=True)
        return
    rng = cv.rng
    bay = band(0.62, 0.74)
    cv.over(vgrad('#4a4a7a', '#6a5a8a', 0.62, 0.74), bay)
    cv.over('#ffd890', ells([(XL + (XR - XL) * rng.random(), 0.74 + 0.02 * rng.random(), 0.003, 0.002) for _ in range(90)]) * 0.9)
    cv.over('#3a3a5a', band(0.74, 1.02))
    far = blob([(XL, 0.80), (XL, 0.68), (-0.05, 0.64), (0.25, 0.66), (0.55, 0.63), (0.95, 0.65), (XR, 0.62), (XR, 0.80)])
    cv.over(vgrad('#6a5a7a', '#4a4060', 0.62, 0.80), far * 0.9)
    mtn = blob([(XL, 1.04), (XL, 0.74), (-0.14, 0.66), (-0.04, 0.69), (0.10, 0.63), (0.22, 0.60), (0.80, 0.59), (1.00, 0.63),
                (1.10, 0.61), (1.20, 0.65), (XR, 0.70), (XR, 1.04)])                     # Mount Hamilton's ridge
    S(cv, mtn, vgrad('#b08a62', '#3a2e30', 0.58, 1.0), bv=0.01, gl=0.1, sh=0.3)
    tex(cv, mtn, 0.2, 30)
    for _ in range(60):                                                  # oaks on the grass slopes
        x, y = XL + (XR - XL) * rng.random(), 0.68 + 0.32 * rng.random()
        s_ = 0.008 + 0.025 * (y - 0.6)
        cv.over('#3a4a2a', blobm(x, y, s_ * 1.2, s_ * 0.8, rng, 0.3, 7) * mtn * 0.85)
    S(cv, curve([(0.30, 0.60), (0.10, 0.68), (0.40, 0.74), (0.00, 0.82), (0.30, 0.90), (-0.10, 1.00)], 0.010), '#c8b098', bv=0.002, gl=0.1, sh=0.2, ol=0.3)
    S(cv, rect(0.24, 0.46, 0.80, 0.60), vgrad('#f0ece4', '#b8b0a8', 0.46, 0.60), bv=0.006, gl=0.2, sh=0.35)
    S(cv, poly([(0.44, 0.46), (0.52, 0.42), (0.60, 0.46)]), '#e8e4dc', bv=0.004, gl=0.2, sh=0.3)
    D(cv, union(*[rarch(x, 0.51, 0.03, 0.57) for x in np.arange(0.28, 0.80, 0.055)]), '#3a3048', depth=-1)
    lick_dome(cv, 0.86, 0.60, 0.20)
    obs_dome(cv, 0.20, 0.58, 0.08)
    for (x, c) in ((0.40, '#2a2a3a'), (0.47, '#4a3a2a')):
        figure(cv, x, 0.66, 0.10, d=1, pose='point' if c == '#2a2a3a' else 'stand', coat=c, legs='#2a2a2a', skin=SKINS[0], hat='top')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zr', procs=4)
