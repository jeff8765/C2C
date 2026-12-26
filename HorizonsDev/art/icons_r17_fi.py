"""Round 17 "Mosaic" - batch FI (Industrial): 21 ordinary-building buttons, 6 World Wonders + 2 National Wonders (icon
64 + splash 720 x 480 from ONE scene each), of content/r17/staging/FI/_work/art_FI.tsv. Painter r17-art7, 2026-12-19.

    python icons_r17_fi.py [ids] --procs 2                                                         -> out/r17_fi/icon
    $env:PAINT_MODE='splash'; python icons_r17_fi.py [ids] --procs 2; Remove-Item Env:PAINT_MODE   -> out/r17_fi/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r8_threads_a import busts                                             # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke, spread_tree, table, sack, MORE_POSES   # noqa: F401
from icons_r11_rn import barrel                                                  # noqa: F401
from icons_r11_ea import window_lit                                              # noqa: F401
from icons_r12_ke import water, rocks                                            # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'industrial'
COATS = ('#2a2a30', '#3a3028', '#4a3a2a', '#2a3040', '#5a4a3a', '#3a2a2a')


# ===================================================================================== helpers
def R4(x0, y0, x1, y1):
    return rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def RR(x0, y0, x1, y1, rad):
    return rrect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), rad)


def grow(m, w):
    return np.clip(blur(m, w) * 3.0, 0, 1)


def ramp(v0, v1, a0=0.0, a1=1.0):
    return a0 + (a1 - a0) * np.clip((YN - v0) / (v1 - v0), 0, 1)


def clock(cv, x, y, r, face='#f4f0e2', rim=GOLD):
    S(cv, ell(x, y, r), face, bv=r * 0.2, gl=0.4, sh=0.3)
    S(cv, ring(x, y, r, r, max(r * 0.14, mw(0.008, 0.003))), rim, bv=0.003, gl=0.6, sh=0)
    cv.over('#2a2a2a', lines([((x + math.cos(a) * r * 0.70, y + math.sin(a) * r * 0.70), (x + math.cos(a) * r * 0.84, y + math.sin(a) * r * 0.84))
                              for a in np.radians(np.arange(0, 360, 30))], mw(0.006, 0.002)) * 0.8)
    cv.over('#1a1a1a', lines([((x, y), (x + r * 0.1, y - r * 0.6)), ((x, y), (x + r * 0.45, y + r * 0.15))], mw(0.010, 0.003)))


def rivets(cv, pts, r, col='#1a1a1a', a=0.7):
    cv.over(col, ells([(x, y, r, r) for (x, y) in pts]) * a)
    cv.add('#ffffff', ells([(x - r * 0.3, y - r * 0.3, r * 0.4, r * 0.4) for (x, y) in pts]) * 0.25)


def ring_pts(cx, cy, rx, ry, n, a0=0.0, a1=360.0):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n, endpoint=(a1 - a0) < 360)]


def gauge(cv, x, y, r, rim=BRASS, needle='#b0281e', ang=-30):
    S(cv, ell(x, y, r), rim, bv=r * 0.25, gl=0.7, sh=0.35)
    S(cv, ell(x, y, r * 0.80), vgrad('#ffffff', '#d8d4c8', y - r, y + r), bv=r * 0.1, gl=0.3, sh=0, ol=0.4)
    cv.over('#2a2a2a', lines([((x + math.cos(a) * r * 0.56, y + math.sin(a) * r * 0.56), (x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72))
                              for a in np.radians(np.linspace(135, 405, 10))], mw(0.006, 0.002)) * 0.8)
    a = math.radians(ang)
    thin(cv, line([(x, y), (x + math.cos(a) * r * 0.66, y + math.sin(a) * r * 0.66)], mw(0.012, 0.004)), needle, sh=0.1)
    S(cv, ell(x, y, r * 0.1), '#2a2a2a', bv=0.003, gl=0.5, sh=0)


def rifle(cv, xm, ym, xb, yb, w, wood='#8a5a2a', steel='#3a3e46'):
    """A long service rifle lying from muzzle (xm, ym) to butt (xb, yb); w = stock depth."""
    dx, dy = xb - xm, yb - ym
    L = math.hypot(dx, dy)
    nx, ny = dy / L, -dx / L
    P = lambda t, o: (xm + dx * t + nx * o, ym + dy * t + ny * o)
    S(cv, poly([P(0.08, w * 0.15), P(0.64, w * 0.15), P(0.64, -w * 0.45), P(0.08, -w * 0.30)]), wood, bv=w * 0.25, gl=0.4, sh=0.35)
    thin(cv, line([P(0.0, w * 0.25), P(0.66, w * 0.25)], w * 0.32), steel, sh=0.2)
    S(cv, poly([P(0.62, w * 0.3), P(0.74, w * 0.25), P(1.0, w * 0.45), P(1.0, -w * 1.15), P(0.84, -w * 0.7), P(0.72, -w * 0.45), P(0.62, -w * 0.45)]), wood, bv=w * 0.3, gl=0.4, sh=0.4)
    S(cv, ring(*P(0.70, -w * 0.62), w * 0.22, w * 0.22, w * 0.08), steel, bv=0.002, gl=0.5, sh=0)
    for t in (0.2, 0.5):
        D(cv, line([P(t, w * 0.4), P(t, -w * 0.35)], w * 0.12), '#c8ccd2')


def tyre_flat(cv, cx, top, rx, ry, h, col='#2a2a2e'):
    """A tyre lying flat, seen from a little above: top face centred at (cx, top), h thick."""
    side = union(rect(cx - rx, top, cx + rx, top + h), ell(cx, top + h, rx, ry) * band(top + h, 9))
    S(cv, side, vgrad(lighten(col, 0.18), darken(col, 0.5), top, top + h + ry), bv=h * 0.45, gl=0.45, sh=0.35)
    cv.over('#0a0a0a', lines([((cx + rx * u, top + ry * math.sqrt(1 - u * u) * 0.9), (cx + rx * u, top + h + ry * math.sqrt(1 - u * u) * 0.9))
                              for u in np.linspace(-0.92, 0.92, 13)], mw(0.006, 0.002)) * side * 0.55)
    S(cv, ell(cx, top, rx, ry), lighten(col, 0.1), bv=ry * 0.5, gl=0.5, sh=0.0, ol=0.5)
    D(cv, ell(cx, top + ry * 0.08, rx * 0.56, ry * 0.52), '#0a0a0c', depth=-1)


def tyre_up(cv, cx, cy, r, col='#202024'):
    """A pneumatic tyre standing upright, seen face-on: a fat black ring with tread notches."""
    w = r * 0.38
    S(cv, ring(cx, cy, r - w / 2, r - w / 2, w), rgrad(cx - r * 0.4, cy - r * 0.4, r * 1.8, lighten(col, 0.3), darken(col, 0.4)), bv=w * 0.45, gl=0.55, sh=0.4)
    cv.over('#050505', lines([((cx + math.cos(a) * (r - w * 0.15), cy + math.sin(a) * (r - w * 0.15)), (cx + math.cos(a) * (r + 0.002), cy + math.sin(a) * (r + 0.002)))
                              for a in np.radians(np.arange(0, 360, 15))], mw(0.010, 0.003)) * 0.8)


def flywheel(cv, cx, cy, r, col='#2a5a3a', spokes=6, hub=BRASS):
    rim = r * 0.13
    S(cv, ring(cx, cy, r - rim / 2, r - rim / 2, rim), vgrad(lighten(col, 0.25), darken(col, 0.3), cy - r, cy + r), bv=rim * 0.4, gl=0.6, sh=0.4)
    for k in range(spokes):
        a = math.radians(k * 360 / spokes + 15)
        S(cv, line([(cx + math.cos(a) * r * 0.12, cy + math.sin(a) * r * 0.12), (cx + math.cos(a) * (r - rim * 0.8), cy + math.sin(a) * (r - rim * 0.8))], r * 0.07), col, bv=r * 0.02, gl=0.4, sh=0.25, ol=0.45)
    S(cv, ell(cx, cy, r * 0.16), darken(col, 0.1), bv=r * 0.05, gl=0.5, sh=0.2)
    S(cv, ell(cx, cy, r * 0.07), hub, bv=r * 0.03, gl=0.8, sh=0)


def log_wall(cv, x0, x1, top, base, col='#8a5a34'):
    m = rect(x0, top, x1, base)
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.2), top, base), bv=0.006, gl=0.2, sh=0.35)
    n = max(3, int(round((base - top) / 0.034)))
    hh = (base - top) / n
    cv.over(darken(col, 0.55), lines([((x0, top + hh * i), (x1, top + hh * i)) for i in range(1, n)], mw(0.008, 0.003)) * m * 0.75)
    cv.add('#ffe0b0', lines([((x0, top + hh * i + hh * 0.3), (x1, top + hh * i + hh * 0.3)) for i in range(n)], mw(0.006, 0.002)) * m * 0.18)
    for x in (x0, x1):
        S(cv, ells([(x, top + hh * (i + 0.5), hh * 0.5, hh * 0.48) for i in range(n)]), lighten(col, 0.25), bv=hh * 0.15, gl=0.3, sh=0.1, ol=0.45)
    return m


def clapboard(cv, m, x0, x1, top, base, col):
    cv.over(darken(col, 0.25), lines([((x0, y), (x1, y)) for y in np.arange(top + 0.02, base, 0.022)], mw(0.006, 0.0022)) * m * 0.55)


def bricks(cv, m, x0, x1, top, base, col, a=0.45):
    cv.over(darken(col, 0.4), lines([((x0, y), (x1, y)) for y in np.arange(top + 0.018, base, mw(0.026, 0.018))], mw(0.005, 0.0018)) * m * a)


def derrick(cv, x, base, h, w, col='#8a6a44'):
    """A timber derrick over an oil shaft: two splayed legs, cross braces, a crown block."""
    tw = w * 0.18
    L = [(x - w / 2, base), (x - tw / 2, base - h)]
    Rr = [(x + w / 2, base), (x + tw / 2, base - h)]
    lerp = lambda A, t: (A[0][0] + (A[1][0] - A[0][0]) * t, A[0][1] + (A[1][1] - A[0][1]) * t)
    brace = []
    ts = [0.0, 0.25, 0.48, 0.68, 0.86, 1.0]
    for i in range(len(ts) - 1):
        a0, a1 = ts[i], ts[i + 1]
        brace += [(lerp(L, a0), lerp(Rr, a1)), (lerp(Rr, a0), lerp(L, a1)), (lerp(L, a1), lerp(Rr, a1))]
    thin(cv, lines(brace, mw(0.010, 0.004)), darken(col, 0.15), sh=0.25)
    for A in (L, Rr):
        S(cv, line(A, mw(0.024, 0.010) * (w / 0.3) ** 0.3), hgrad(lighten(col, 0.15), darken(col, 0.2), x - w / 2, x + w / 2), bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(x - tw * 0.9, base - h - h * 0.05, x + tw * 0.9, base - h + h * 0.01), darken(col, 0.1), bv=0.004, gl=0.3, sh=0.3)
    S(cv, ell(x, base - h - h * 0.02, tw * 0.45), '#4a4e56', bv=0.003, gl=0.5, sh=0.1)
    # the shaft collar of planks
    S(cv, poly([(x - w * 0.36, base - 0.004), (x + w * 0.36, base - 0.004), (x + w * 0.42, base + h * 0.05), (x - w * 0.42, base + h * 0.05)]), '#6a4a2a', bv=0.004, sh=0.3)
    D(cv, poly([(x - w * 0.2, base + h * 0.005), (x + w * 0.2, base + h * 0.005), (x + w * 0.24, base + h * 0.04), (x - w * 0.24, base + h * 0.04)]), '#0e0a08', depth=-1)
    thin(cv, line([(x, base - h), (x, base + h * 0.02)], mw(0.006, 0.002)), '#2a2420', sh=0)


def kero_lamp(cv, x, y, s, glow=True):
    """A glass kerosene lamp: brass font, glass chimney, flame; (x, y) = its middle."""
    if glow:
        cv.glow(ell(x, y - s * 0.1, s * 0.35, s * 0.45), '#ffc860', s * 0.9, 0.8)
        lightpool(cv, x, y, s * 3.2, '#ffd890', 0.35)
    S(cv, ell(x, y + s * 0.22, s * 0.24, s * 0.16), BRASS, bv=s * 0.08, gl=0.7, sh=0.3)
    S(cv, union(ell(x, y - s * 0.06, s * 0.15, s * 0.2), rect(x - s * 0.06, y - s * 0.45, x + s * 0.06, y - s * 0.1)), '#fff4d0', bv=s * 0.06, gl=0.9, sh=0, ol=0.35)
    cv.over('#ffb030', ell(x, y - s * 0.06, s * 0.05, s * 0.1))
    glowdot(cv, x, y - s * 0.06, s * 0.05, '#fff2b0', 0.9)


def mortar(cv, cx, cy, s, col='#c8c0b0', **kw):
    """A pharmacist's mortar and pestle (sign motif)."""
    S(cv, union(ell(cx, cy, s * 0.34, s * 0.26) * band(cy, 9), rect(cx - s * 0.36, cy - s * 0.03, cx + s * 0.36, cy + s * 0.02)), col, bv=s * 0.06, gl=0.4, sh=0.2)
    S(cv, rect(cx - s * 0.18, cy + s * 0.22, cx + s * 0.18, cy + s * 0.3), darken(col, 0.15), bv=s * 0.03, sh=0.1)
    thin(cv, line([(cx + s * 0.05, cy - s * 0.02), (cx + s * 0.28, cy - s * 0.36)], s * 0.09), '#8a6a4a', sh=0.1)


def tome3(cv, cx, cy, w, h, t, cover='#8a1e1e', pages='#f0e6cc', sk=0.06, emboss=True):
    """A thick closed book seen from a little above: cover face, page block on the front edge, spine on the left."""
    top = poly([(cx - w / 2 + sk, cy - h / 2), (cx + w / 2 + sk, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)])
    front = poly([(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2), (cx + w / 2, cy + h / 2 + t), (cx - w / 2, cy + h / 2 + t)])
    right = poly([(cx + w / 2, cy + h / 2), (cx + w / 2 + sk, cy - h / 2), (cx + w / 2 + sk, cy - h / 2 + t), (cx + w / 2, cy + h / 2 + t)])
    S(cv, union(front, right), pages, bv=0.004, gl=0.2, sh=0.4)
    cv.over(darken(pages, 0.25), lines([((cx - w / 2 + 0.01, cy + h / 2 + t * f), (cx + w / 2 - 0.005, cy + h / 2 + t * f)) for f in np.linspace(0.2, 0.8, 4)], mw(0.004, 0.0015)) * front * 0.6)
    S(cv, top, vgrad(lighten(cover, 0.15), darken(cover, 0.2), cy - h / 2, cy + h / 2), bv=0.01, gl=0.4, sh=0.0)
    S(cv, poly([(cx - w / 2 - 0.012, cy + h / 2 + t), (cx - w / 2, cy + h / 2 + t), (cx - w / 2 + sk, cy - h / 2), (cx - w / 2 + sk - 0.012, cy - h / 2 + 0.004)]), darken(cover, 0.25), bv=0.004, sh=0)
    if emboss:
        i = 0.12
        cv.over(darken(cover, 0.35), line([(cx - w / 2 * (1 - i) + sk * (1 - i), cy - h / 2 * (1 - i)), (cx + w / 2 * (1 - i) + sk * (1 - i), cy - h / 2 * (1 - i)),
                                           (cx + w / 2 * (1 - i), cy + h / 2 * (1 - i)), (cx - w / 2 * (1 - i), cy + h / 2 * (1 - i)),
                                           (cx - w / 2 * (1 - i) + sk * (1 - i), cy - h / 2 * (1 - i))], mw(0.007, 0.0025)) * 0.6)


def manuscript(cv, cx, cy, w, h, n, rng, ink='#3a3028', paper='#efe4c8'):
    """A loose stack of handwritten sheets."""
    for i in range(n):
        a = (rng.random() - 0.5) * 10
        y = cy + (n - i) * h * 0.035
        m = rot(rect(cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), a, cx, y)
        S(cv, m, mix(paper, '#d8c8a0', rng.random() * 0.5), bv=0.003, gl=0.1, sh=0.3, ol=0.4)
        if i == n - 1:
            pts = []
            for yy in np.arange(y - h / 2 + h * 0.12, y + h / 2 - h * 0.06, h * 0.085):
                xs = np.linspace(cx - w / 2 + w * 0.08, cx + w / 2 - w * 0.08 - w * 0.2 * rng.random(), 16)
                pts.append([(x, yy + 0.003 * math.sin(x * 160 + yy * 40)) for x in xs])
            cv.over(ink, rot(union(*[line(p, mw(0.004, 0.0015)) for p in pts]), a, cx, y) * 0.6)


def spool(cv, cx, cy, hw, r, wood='#9a6a3a', wire='#9aa2ac'):
    """A wooden cable drum wound with wire, seen from the side (axis left-right)."""
    core = rect(cx - hw, cy - r * 0.78, cx + hw, cy + r * 0.78)
    S(cv, core, vgrad(lighten(wire, 0.35), darken(wire, 0.4), cy - r * 0.8, cy + r * 0.8), bv=r * 0.2, gl=0.7, sh=0.3)
    cv.over(darken(wire, 0.45), lines([((cx - hw, y), (cx + hw, y + 0.004)) for y in np.arange(cy - r * 0.76, cy + r * 0.78, mw(0.016, 0.008))], mw(0.005, 0.0018)) * core * 0.7)
    cv.add('#ffffff', rect(cx - hw, cy - r * 0.45, cx + hw, cy - r * 0.35) * 0.3)
    for k in (-1, 1):
        x = cx + k * hw
        S(cv, ell(x, cy, r * 0.20, r), hgrad(lighten(wood, 0.15), darken(wood, 0.25), x - r * 0.2, x + r * 0.2), bv=r * 0.08, gl=0.3, sh=0.35)
    D(cv, ell(cx + hw + r * 0.02, cy, r * 0.06, r * 0.22), '#2a1a10', depth=-1)
    cv.over(darken(wood, 0.4), lines([((cx + hw, cy - r * 0.9), (cx + hw, cy + r * 0.9))], mw(0.005, 0.002)) * 0.4)


def barbed(cv, x0, x1, y, amp=0.006, col='#b8bec6'):
    pts1 = [(x, y + amp * math.sin(x * 90)) for x in np.linspace(x0, x1, 80)]
    pts2 = [(x, y - amp * math.sin(x * 90)) for x in np.linspace(x0, x1, 80)]
    thin(cv, union(line(pts1, mw(0.010, 0.0035)), line(pts2, mw(0.010, 0.0035))), col, sh=0.35)
    segs = []
    for x in np.arange(x0 + 0.06, x1, 0.14):
        segs += [((x - 0.022, y - 0.026), (x + 0.022, y + 0.026)), ((x + 0.022, y - 0.026), (x - 0.022, y + 0.026))]
    thin(cv, lines(segs, mw(0.010, 0.0035)), col, sh=0.35)


def beech(cv, x, base, h, w, col='#3a5a2a', trunk='#7a7a72'):
    rng = cv.rng
    thin(cv, line([(x, base), (x, base - h * 0.6)], max(mw(0.010, 0.004), w * 0.07)), trunk, sh=0.2)
    m = union(*[blobm(x + (rng.random() - 0.5) * w * 0.6, base - h * (0.58 + 0.28 * rng.random()), w * 0.36, h * 0.22, rng, 0.3, 9) for _ in range(4)])
    S(cv, m, vgrad(lighten(col, 0.2), darken(col, 0.25), base - h, base - h * 0.3), bv=0.02, gl=0.2, sh=0.3, ol=0.45)


def gas_lamp(cv, x, y, s):
    thin(cv, line([(x - s * 0.9, y - s * 0.9), (x, y - s * 0.9), (x, y - s * 0.6)], mw(0.012, 0.004)), BRASS, sh=0.2)
    cv.glow(ell(x, y, s * 0.4), '#ffe08a', s * 1.2, 0.9)
    S(cv, poly([(x - s * 0.28, y - s * 0.55), (x + s * 0.28, y - s * 0.55), (x + s * 0.2, y + s * 0.2), (x - s * 0.2, y + s * 0.2)]), '#fff2c0', bv=s * 0.08, gl=0.8, sh=0, ol=0.35)
    glowdot(cv, x, y - s * 0.1, s * 0.12, '#fffbe0', 1.0)


# ===================================================================================== ordinary buildings
@building(ERA, 'town', tod='day')
def hz_savings_bank(cv):
    SST = '#d4ac74'
    x0, x1, top, base = 0.12, 0.88, 0.36, 0.84
    m = rect(x0, top, x1, base)
    S(cv, m, vgrad(lighten(SST, 0.12), darken(SST, 0.15), top, base), bv=0.01, gl=0.2, sh=0.4)
    cv.over(darken(SST, 0.4), lines([((x0, y), (x1, y)) for y in np.arange(0.60, base, 0.04)], mw(0.007, 0.0025)) * m * 0.55)
    for x in (x0 + 0.035, x1 - 0.035):
        D(cv, rect(x - 0.025, top + 0.03, x + 0.025, base), lighten(SST, 0.1))
    S(cv, rect(x0 - 0.03, top - 0.05, x1 + 0.03, top + 0.012), vgrad(lighten(SST, 0.15), darken(SST, 0.05), top - 0.05, top), bv=0.006, gl=0.3, sh=0.35)
    S(cv, poly([(0.22, top - 0.05), (0.50, top - 0.20), (0.78, top - 0.05)]), vgrad(lighten(SST, 0.15), darken(SST, 0.1), top - 0.20, top - 0.05), bv=0.008, gl=0.3, sh=0.3)
    D(cv, poly([(0.30, top - 0.062), (0.50, top - 0.165), (0.70, top - 0.062)]), darken(SST, 0.12), depth=-1)
    for x in (0.25, 0.75):
        w_ = union(rect(x - 0.05, 0.46, x + 0.05, 0.66), ell(x, 0.46, 0.05))
        D(cv, w_, '#2a3440', depth=-1)
        cv.over('#141414', lines([((x + k * 0.025, 0.40), (x + k * 0.025, 0.66)) for k in (-1, 0, 1)] + [((x - 0.05, 0.56), (x + 0.05, 0.56))], mw(0.007, 0.0025)) * w_ * 0.9)
        D(cv, rect(x - 0.065, 0.66, x + 0.065, 0.685), lighten(SST, 0.1))
    S(cv, union(rect(0.37, 0.52, 0.63, 0.84), ell(0.5, 0.52, 0.13) * band(-9, 0.53)), '#e6c894', bv=0.008, gl=0.3, sh=0.2)
    door = union(rect(0.40, 0.54, 0.60, 0.84), ell(0.5, 0.54, 0.10) * band(-9, 0.545))
    S(cv, door, vgrad('#2e7a52', '#123a26', 0.44, 0.84), bv=0.008, gl=0.35, sh=0, ol=0.6)
    D(cv, rect(0.4985, 0.55, 0.5015, 0.84), '#0a2014')
    D(cv, union(*[rect(x0_, y0_, x0_ + 0.07, y0_ + 0.10) for x0_ in (0.415, 0.515) for y0_ in (0.58, 0.71)]), '#246a44', depth=-1)
    S(cv, ell(0.475, 0.70, 0.012), GOLD, bv=0.004, gl=0.8, sh=0.2)
    S(cv, rect(0.65, 0.60, 0.74, 0.665), hgrad('#fbe49a', '#a87a2a', 0.65, 0.74), bv=0.004, gl=0.9, sh=0.3)
    for i in range(3):
        S(cv, rect(0.33 - 0.035 * i, 0.835 + 0.022 * i, 0.67 + 0.035 * i, 0.86 + 0.022 * i), lighten(SST, 0.05 - 0.04 * i), bv=0.004, gl=0.3, sh=0.3)
    # the tin money box on the step
    S(cv, rrect(0.70, 0.79, 0.82, 0.875, 0.008), vgrad('#c8d0d8', '#6a7680', 0.79, 0.875), bv=0.008, gl=0.8, sh=0.4)
    D(cv, rect(0.70, 0.815, 0.82, 0.83), '#a8322a')
    D(cv, rect(0.735, 0.796, 0.785, 0.804), '#1a1a1a', depth=-1)


@building(ERA, 'steppe', tod='dusk', ground='#c8a24a', horizon=0.66)
def hz_mounted_police_post(cv):
    thin(cv, line([(0.13, 0.84), (0.13, 0.12)], mw(0.016, 0.006)), '#ece6da', sh=0.3)
    S(cv, ell(0.13, 0.115, 0.012), GOLD, bv=0.004, gl=0.8, sh=0.1)
    S(cv, poly([(0.138, 0.13), (0.34, 0.165), (0.138, 0.20)]), '#c8282a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.18, 0.50), (0.55, 0.30), (0.92, 0.50), (0.92, 0.52), (0.18, 0.52)]), vgrad('#6a4a30', '#3a2818', 0.30, 0.52), bv=0.01, gl=0.2, sh=0.35)
    cv.over('#2a1a10', lines([((0.20 + 0.04 * i, 0.50), (0.55, 0.31)) for i in range(18)], mw(0.005, 0.002)) * poly([(0.18, 0.50), (0.55, 0.30), (0.92, 0.50)]) * 0.35)
    log_wall(cv, 0.22, 0.88, 0.50, 0.80)
    D(cv, rect(0.47, 0.60, 0.60, 0.80), '#3a2418', depth=-1)
    window_lit(cv, 0.29, 0.58, 0.39, 0.68, col='#ffcf7a', frame='#4a2e1a')
    window_lit(cv, 0.70, 0.58, 0.80, 0.68, col='#ffcf7a', frame='#4a2e1a')
    # hitching rail
    for x in (0.26, 0.92):
        S(cv, rect(x - 0.014, 0.72, x + 0.014, 0.92), '#7a5634', bv=0.004, gl=0.2, sh=0.35)
    S(cv, rect(0.24, 0.735, 0.95, 0.755), '#8a6440', bv=0.004, gl=0.3, sh=0.35)
    A = horse(cv, 0.58, 0.96, 0.36, d=-1, col='#5a3420', legs='stand', head='high', tail='hang')
    sx, sy = A['back']
    u = 0.36
    S(cv, poly([(sx - 0.07 * u * 2, sy - 0.01), (sx + 0.07 * u * 2, sy - 0.01), (sx + 0.06 * u * 2, sy + 0.10 * u * 2), (sx - 0.06 * u * 2, sy + 0.10 * u * 2)]), '#c8242a', bv=0.01, gl=0.3, sh=0.2)
    D(cv, rect(sx - 0.06 * u * 2, sy + 0.08 * u * 2, sx + 0.06 * u * 2, sy + 0.095 * u * 2), GOLD)
    S(cv, ell(sx, sy - 0.012, 0.05, 0.02), '#3a2214', bv=0.006, gl=0.5, sh=0.1)
    mx, my = A['mouth']
    thin(cv, line([(mx, my), (0.32, 0.745)], mw(0.006, 0.002)), '#2a1a10', sh=0)


@building(ERA, 'coast', tod='day', water='#6e8592', ground='#6a9a48', horizon=0.40)
def hz_school_of_musketry(cv):
    grass = band(0.555, 1.02)
    cv.over(vgrad('#86b85a', '#3e7a2e', 0.555, 1.0), grass)
    tex(cv, grass, 0.18, 40)
    S(cv, poly([(XL, 0.62), (XL, 0.57), (XR, 0.56), (XR, 0.62)]), vgrad('#7a9a4a', '#5a7a3a', 0.56, 0.62), bv=0.006, gl=0.2, sh=0.3)   # the stop butt
    xs = (0.16, 0.39, 0.62, 0.85) if ICON else tuple(np.arange(-0.16, 1.2, 0.23))
    for x in xs:
        r = 0.085
        for k in (-1, 1):
            S(cv, rect(x + k * r * 0.5 - 0.008, 0.50, x + k * r * 0.5 + 0.008, 0.62), '#6a4a2a', bv=0.003, sh=0.3)
        S(cv, ell(x, 0.475, r), vgrad('#ffffff', '#dcdcd4', 0.39, 0.56), bv=0.01, gl=0.4, sh=0.4)
        cv.over('#1a1a1a', union(ring(x, 0.475, r * 0.66, r * 0.66, mw(0.008, 0.003)), ring(x, 0.475, r * 0.36, r * 0.36, mw(0.008, 0.003)), ell(x, 0.475, r * 0.2)))
    mound = ell(0.5, 1.0, 0.62, 0.20)
    S(cv, mound, vgrad('#9ac868', '#4a8a34', 0.80, 1.0), bv=0.02, gl=0.2, sh=0.35)
    tex(cv, mound, 0.15, 30)
    rifle(cv, 0.12, 0.80, 0.84, 0.90, 0.05)


@building(ERA, 'country', tod='day', ground='#8a9a4a', horizon=0.70)
def hz_freedmens_school(cv):
    WH = '#f4f1e8'
    for (x, h) in ((0.06, 0.34), (0.95, 0.30)):
        spread_tree(cv, x, 0.82, h, h * 0.7, col='#a8742a', trunk='#5a3a22')
    cv.over('#9a7448', poly([(0.44, 0.86), (0.56, 0.86), (0.66, 1.02), (0.34, 1.02)]))
    x0, x1, top, base = 0.22, 0.78, 0.48, 0.84
    S(cv, poly([(x0 - 0.03, top + 0.01), (0.5, 0.28), (x1 + 0.03, top + 0.01)]), vgrad('#7a8290', '#3e444e', 0.28, top), bv=0.01, gl=0.3, sh=0.35)
    m = rect(x0, top, x1, base)
    S(cv, m, vgrad('#ffffff', '#d8d2c4', top, base), bv=0.008, gl=0.2, sh=0.4)
    gab = poly([(x0 + 0.02, top + 0.004), (0.5, 0.315), (x1 - 0.02, top + 0.004)])
    S(cv, gab, vgrad('#ffffff', '#e0dacc', 0.31, top), bv=0.006, gl=0.2, sh=0.0)
    clapboard(cv, union(m, gab), x0, x1, 0.31, base, WH)
    # belfry on the ridge
    S(cv, rect(0.455, 0.17, 0.545, 0.32), vgrad('#ffffff', '#d8d2c4', 0.17, 0.32), bv=0.006, gl=0.3, sh=0.3)
    D(cv, union(rect(0.47, 0.20, 0.53, 0.27), ell(0.5, 0.20, 0.03)), '#2a2a30', depth=-1)
    S(cv, ell(0.5, 0.235, 0.022, 0.026) * band(-9, 0.255), GOLD, bv=0.004, gl=0.8, sh=0.1)
    S(cv, poly([(0.44, 0.175), (0.5, 0.09), (0.56, 0.175)]), '#4a525e', bv=0.006, gl=0.3, sh=0.3)
    for x in (0.30, 0.70):
        D(cv, rect(x - 0.04, 0.55, x + 0.04, 0.72), '#2a3a4a', depth=-1)
        cv.over('#f4f1e8', lines([((x, 0.55), (x, 0.72)), ((x - 0.04, 0.635), (x + 0.04, 0.635))], mw(0.007, 0.0025)))
        for k in (-1, 1):
            D(cv, rect(x + k * 0.055 - 0.012, 0.55, x + k * 0.055 + 0.012, 0.72), '#3a5a3a')
    D(cv, rect(0.45, 0.62, 0.55, 0.84), '#6a4428', depth=-1)
    for i in range(3):
        S(cv, rect(0.40 - 0.03 * i, 0.84 + 0.02 * i, 0.60 + 0.03 * i, 0.86 + 0.02 * i), '#9a6a3e', bv=0.004, gl=0.3, sh=0.3)
    # slates and primers on the steps
    for (x, y, a) in ((0.37, 0.88, 8), (0.62, 0.86, -6)):
        S(cv, rot(rect(x - 0.04, y - 0.03, x + 0.04, y + 0.02), a, x, y), '#a8784a', bv=0.003, gl=0.2, sh=0.4)
        D(cv, rot(rect(x - 0.032, y - 0.022, x + 0.032, y + 0.012), a, x, y), '#3a3e44')
    for (x, y, c) in ((0.47, 0.845, '#a83a2a'), (0.53, 0.84, '#2a4a7a'), (0.50, 0.825, '#c8a040')):
        S(cv, rect(x - 0.03, y - 0.012, x + 0.03, y + 0.004), c, bv=0.003, gl=0.3, sh=0.3)


@building(ERA, 'workshop')
def hz_steam_hammer_forge(cv):
    cv.mul(band(-1, 2), 0.45)
    lightpool(cv, 0.5, 0.80, 0.55, '#ff8a2a', 0.45)
    IR = '#2c2c30'
    for k in (-1, 1):
        leg = poly([(0.5 + k * 0.42, 0.92), (0.5 + k * 0.30, 0.92), (0.5 + k * 0.12, 0.24), (0.5 + k * 0.19, 0.24)])
        S(cv, leg, hgrad(lighten(IR, 0.2), darken(IR, 0.3), 0.5 + k * 0.42, 0.5 + k * 0.12) if k < 0 else hgrad(darken(IR, 0.3), lighten(IR, 0.1), 0.62, 0.92), bv=0.012, gl=0.4, sh=0.4)
        cv.add('#ff8a2a', blur(leg * (YN > 0.5), 0.02) * 0.25)
    S(cv, rect(0.28, 0.10, 0.72, 0.26), vgrad('#4a4a50', '#1e1e22', 0.10, 0.26), bv=0.014, gl=0.5, sh=0.4)
    for y in (0.10, 0.24):
        S(cv, rect(0.26, y - 0.012, 0.74, y + 0.012), '#3a3a40', bv=0.004, gl=0.5, sh=0.2)
    rivets(cv, [(x, 0.18) for x in np.linspace(0.31, 0.69, 8)], 0.007, '#0a0a0a', 0.6)
    S(cv, rect(0.485, 0.26, 0.515, 0.46), hgrad('#e8ecf0', '#6a7078', 0.485, 0.515), bv=0.006, gl=0.8, sh=0.2)
    S(cv, rect(0.38, 0.44, 0.62, 0.58), vgrad('#4a4a50', '#18181c', 0.44, 0.58), bv=0.012, gl=0.5, sh=0.35)
    cv.add('#ff9a3a', blur(rect(0.38, 0.56, 0.62, 0.58), 0.01) * 0.6)
    S(cv, rect(0.34, 0.76, 0.66, 0.92), vgrad('#3a3a40', '#141416', 0.76, 0.92), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(0.30, 0.71), (0.70, 0.71), (0.66, 0.77), (0.34, 0.77)]), '#4a4a52', bv=0.008, gl=0.5, sh=0.3)
    ing = rrect(0.39, 0.64, 0.61, 0.715, 0.015)
    cv.glow(ing, '#ff7a1a', 0.06, 0.9)
    S(cv, ing, vgrad('#fff0a0', '#ff6a10', 0.64, 0.715), bv=0.01, gl=0.6, sh=0.0, ol=0.4)
    for (x, y) in ((0.30, 0.64), (0.70, 0.62), (0.26, 0.70)):
        glowdot(cv, x, y, mw(0.008, 0.003), '#ffcc60', 0.9)
    smoke(cv, 0.24, 0.12, 0.06, n=4, col='#e8e8e8', a=0.7, drift=(-0.03, -0.03))
    smoke(cv, 0.78, 0.14, 0.05, n=3, col='#e8e8e8', a=0.6, drift=(0.03, -0.03))


@building(ERA, 'meadow', tod='day', horizon=0.74)
def hz_balloon_factory(cv):
    SH = '#9aa0a6'
    shed = union(rect(0.02, 0.34, 0.62, 0.86), ell(0.32, 0.34, 0.30, 0.14) * band(-9, 0.345))
    S(cv, shed, hgrad(lighten(SH, 0.15), darken(SH, 0.2), 0.02, 0.62), bv=0.012, gl=0.3, sh=0.4)
    cv.over(darken(SH, 0.3), lines([((x, 0.18), (x, 0.86)) for x in np.arange(0.04, 0.62, mw(0.03, 0.015))], mw(0.005, 0.002)) * shed * 0.45)
    D(cv, union(rect(0.10, 0.42, 0.54, 0.86), ell(0.32, 0.42, 0.22, 0.10) * band(-9, 0.425)), '#1e2024', depth=-1)
    # the airship, nose out of the door
    cx, cy, rx, ry = 0.58, 0.52, 0.36, 0.115
    env = ell(cx, cy, rx, ry)
    S(cv, env, vgrad('#fff8e8', '#b8ac90', cy - ry, cy + ry), bv=0.03, gl=0.6, sh=0.4)
    cv.over('#7a6040', lines([((cx - rx + 0.06 * i, cy - ry), (cx - rx + 0.06 * i + 0.10, cy + ry)) for i in range(14)] +
                             [((cx - rx + 0.06 * i + 0.10, cy - ry), (cx - rx + 0.06 * i, cy + ry)) for i in range(14)], mw(0.005, 0.0018)) * env * 0.35)
    for k in (-1, 1):
        S(cv, poly([(cx - rx * 0.78, cy), (cx - rx * 1.02, cy + k * ry * 1.25), (cx - rx * 0.90, cy + k * ry * 1.25), (cx - rx * 0.62, cy + k * ry * 0.3)]), '#d8ccb0', bv=0.006, gl=0.3, sh=0.3)
    thin(cv, lines([((cx + t * rx, cy + ry * 0.9), (cx + t * rx + 0.02, cy + ry + 0.06)) for t in (-0.4, -0.1, 0.2, 0.5)], mw(0.005, 0.002)), '#5a4a3a', sh=0)
    S(cv, rect(cx - rx * 0.45, cy + ry + 0.05, cx + rx * 0.55, cy + ry + 0.08), '#6a5034', bv=0.004, gl=0.3, sh=0.3)
    for (x0_, x1_) in ((0.78, 0.82), (0.94, 0.92), (0.66, 0.62)):
        thin(cv, line([(x0_, cy + ry * 0.4), (x1_, 0.86)], mw(0.006, 0.002)), '#8a6a44', sh=0)
    for (x, d) in ((0.82, 1), (0.90, -1), (0.66, 1)):
        figure(cv, x, 0.90, 0.13, d=d, pose='hold', coat='#4a4a52', legs='#2a2a30', hat='kepi' if x > 0.8 else 'hair', hatc='#3a3a44')


@building(ERA, 'harbour', tod='day', horizon=0.58)
def hz_harbour_trust(cv):
    PS = '#ece6d6'
    S(cv, rect(XL, 0.52, XR, 0.60), vgrad('#b8b0a0', '#7a7266', 0.52, 0.60), bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.06, 0.32, 0.70, 0.54), vgrad(lighten(PS, 0.05), darken(PS, 0.12), 0.32, 0.54), bv=0.008, gl=0.2, sh=0.35)
    S(cv, rect(0.04, 0.30, 0.72, 0.33), PS, bv=0.004, gl=0.3, sh=0.3)
    D(cv, union(*[union(rect(x - 0.018, 0.37, x + 0.018, 0.43), ell(x, 0.37, 0.018)) for x in np.arange(0.11, 0.70, 0.06) if abs(x - 0.38) > 0.05] +
                [union(rect(x - 0.018, 0.465, x + 0.018, 0.52), ell(x, 0.465, 0.018)) for x in np.arange(0.11, 0.70, 0.06)]), '#3a4656', depth=-1)
    S(cv, rect(0.32, 0.12, 0.44, 0.32), hgrad(lighten(PS, 0.08), darken(PS, 0.15), 0.32, 0.44), bv=0.006, gl=0.3, sh=0.35)
    clock(cv, 0.38, 0.19, 0.042)
    S(cv, union(ell(0.38, 0.12, 0.05, 0.04) * band(-9, 0.12), rect(0.33, 0.115, 0.43, 0.125)), '#5a8a7a', bv=0.006, gl=0.5, sh=0.2)
    thin(cv, line([(0.38, 0.08), (0.38, 0.04)], mw(0.008, 0.003)), GOLD, sh=0)
    # the bucket-ladder dredger
    wl = 0.76
    hull = poly([(0.38, wl - 0.05), (0.96, wl - 0.06), (0.92, wl + 0.03), (0.42, wl + 0.03)])
    S(cv, hull, vgrad('#b8502e', '#6a2a1a', wl - 0.06, wl + 0.03), bv=0.008, gl=0.3, sh=0.25)
    D(cv, rect(0.38, wl - 0.055, 0.96, wl - 0.045) * hull, '#e8e0d0')
    S(cv, rect(0.78, wl - 0.13, 0.90, wl - 0.05), '#e8e2d4', bv=0.006, gl=0.3, sh=0.25)
    D(cv, rect(0.79, wl - 0.115, 0.89, wl - 0.095), '#2a3440')
    S(cv, rect(0.835, wl - 0.24, 0.865, wl - 0.13), '#2a2a2e', bv=0.004, gl=0.4, sh=0.2)
    D(cv, rect(0.835, wl - 0.22, 0.865, wl - 0.20), '#b8502e')
    K.puff(cv, 0.86, wl - 0.27, 0.05, 3)
    S(cv, poly([(0.56, wl - 0.05), (0.62, wl - 0.20), (0.66, wl - 0.20), (0.70, wl - 0.05)]), '#8a3a22', bv=0.004, gl=0.3, sh=0.25)
    lad = line([(0.64, wl - 0.20), (0.30, wl + 0.10)], mw(0.026, 0.011))
    S(cv, lad, '#6a3a24', bv=0.004, gl=0.3, sh=0.3)
    for t in np.linspace(0.04, 0.80, 8):
        x, y = 0.64 + (0.30 - 0.64) * t, wl - 0.20 + 0.30 * t
        S(cv, rot(rect(x - 0.018, y - 0.026, x + 0.012, y + 0.004), -40, x, y), '#3a3a3e', bv=0.004, gl=0.4, sh=0.1)
    cv.over('#4a7aa0', band(wl + 0.035, 0.86) * poly([(0.20, wl), (0.50, wl), (0.50, 0.9), (0.20, 0.9)]) * 0.55)


@building(ERA, 'town', tod='day')
def hz_salvage_corps_station(cv):
    BR = '#a8482e'
    m = rect(0.04, 0.14, 0.96, 0.82)
    S(cv, m, vgrad(lighten(BR, 0.1), darken(BR, 0.15), 0.14, 0.82), bv=0.01, gl=0.2, sh=0.4)
    bricks(cv, m, 0.04, 0.96, 0.14, 0.82, BR)
    S(cv, rect(0.02, 0.12, 0.98, 0.16), '#e8dcc0', bv=0.004, gl=0.3, sh=0.3)
    for x in (0.16, 0.38, 0.62, 0.84):
        D(cv, union(rect(x - 0.035, 0.21, x + 0.035, 0.33), ell(x, 0.21, 0.035)), '#2a3440', depth=-1)
        D(cv, rect(x - 0.045, 0.33, x + 0.045, 0.35), '#e8dcc0')
    D(cv, union(rect(0.18, 0.40, 0.82, 0.82), ell(0.5, 0.42, 0.32, 0.12) * band(-9, 0.42)), '#e8dcc0')
    D(cv, union(rect(0.21, 0.42, 0.79, 0.82), ell(0.5, 0.43, 0.29, 0.10) * band(-9, 0.43)), '#241812', depth=-1)
    # the salvage van, its horse coming out of the door
    for (x, y, r) in ((0.27, 0.80, 0.075), (0.56, 0.82, 0.055)):
        wheel(cv, x, y, r, col='#c8282a', spokes=10, tyre='#1a1a1a', hub='#e8c040')
    body = rect(0.15, 0.52, 0.64, 0.75)
    S(cv, body, vgrad('#e03a2a', '#8a1a14', 0.52, 0.75), bv=0.01, gl=0.5, sh=0.35)
    D(cv, union(rect(0.17, 0.56, 0.38, 0.71), rect(0.41, 0.56, 0.62, 0.71)), '#b8221a', depth=-0.6)
    D(cv, rect(0.15, 0.63, 0.64, 0.645), GOLD)
    for i, x in enumerate((0.20, 0.33, 0.46, 0.59)):
        S(cv, union(rect(x - 0.06, 0.445, x + 0.06, 0.52), ell(x - 0.06, 0.4825, 0.012, 0.0375), ell(x + 0.06, 0.4825, 0.012, 0.0375)),
          vgrad('#e8d0a0', '#a8865a', 0.445, 0.52), bv=0.012, gl=0.3, sh=0.3)
        cv.over('#7a5a34', ring(x + 0.06, 0.4825, 0.008, 0.026, mw(0.005, 0.002)) * 0.7)
    thin(cv, line([(0.64, 0.70), (0.82, 0.68)], mw(0.010, 0.004)), '#3a2a1a', sh=0.2)
    horse(cv, 0.84, 0.92, 0.24, d=1, col='#3e3a3a', legs='walk', head='high', tail='hang')


@building(ERA, 'workshop')
def hz_tyre_works(cv):
    cv.mul(band(-1, 2), 0.75)
    # the moulding press with its steam
    S(cv, rect(0.60, 0.20, 0.94, 0.30), vgrad('#a8b0b8', '#5a626a', 0.20, 0.30), bv=0.008, gl=0.6, sh=0.35)
    for x in (0.64, 0.90):
        S(cv, rect(x - 0.02, 0.28, x + 0.02, 0.86), hgrad('#c8ced4', '#5a626a', x - 0.02, x + 0.02), bv=0.006, gl=0.6, sh=0.35)
    S(cv, rect(0.62, 0.40, 0.92, 0.47), '#7a828a', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.66, 0.47, 0.88, 0.62), vgrad('#8a9298', '#4a5258', 0.47, 0.62), bv=0.01, gl=0.5, sh=0.3)
    S(cv, rect(0.60, 0.62, 0.94, 0.70), '#6a7278', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.58, 0.84, 0.96, 0.90), '#4a5056', bv=0.006, gl=0.3, sh=0.3)
    smoke(cv, 0.70, 0.40, 0.06, n=4, col='#f4f4f4', a=0.75, drift=(-0.03, -0.05))
    smoke(cv, 0.86, 0.38, 0.05, n=3, col='#f4f4f4', a=0.7, drift=(0.02, -0.05))
    # a stack of new tyres
    for i in range(5):
        tyre_flat(cv, 0.28, 0.80 - i * 0.085, 0.20, 0.06, 0.06)
    tyre_up(cv, 0.56, 0.78, 0.13)
    cv.over('#d8d8d8', lines([((0.36, 0.72 + 0.03 * k), (0.40, 0.72 + 0.03 * k)) for k in range(4)], mw(0.007, 0.0025)) * 0.0)


@building(ERA, 'interior')
def hz_lubricating_oil_works(cv):
    lightpool(cv, 0.70, 0.84, 0.30, '#ff8a3a', 0.4)
    S(cv, rect(0.58, 0.80, 0.90, 0.90), '#7a4a32', bv=0.006, gl=0.2, sh=0.3)
    cv.glow(rect(0.64, 0.80, 0.84, 0.84), '#ff7a2a', 0.03, 0.8)
    pot = union(ell(0.74, 0.64, 0.15, 0.16), rect(0.64, 0.66, 0.84, 0.80))
    S(cv, pot, hgrad('#f0a870', '#7a3a1a', 0.59, 0.89), bv=0.03, gl=0.7, sh=0.4)
    rivets(cv, [(0.74 + 0.15 * math.cos(a) * 0.95, 0.64 + 0.04) for a in np.linspace(0.3, 2.84, 8)], 0.006, '#5a2a10', 0.5)
    S(cv, union(ell(0.74, 0.44, 0.07, 0.06), rect(0.71, 0.44, 0.77, 0.50)), hgrad('#f0a870', '#8a4a22', 0.67, 0.81), bv=0.012, gl=0.7, sh=0.3)
    pipe = bez3((0.76, 0.40), (0.74, 0.24), (0.56, 0.22), (0.54, 0.38), 30)
    S(cv, line(pipe, mw(0.026, 0.011)), '#c87a48', bv=0.006, gl=0.7, sh=0.3)
    for k in range(3):
        S(cv, ring(0.54, 0.44 + k * 0.05, 0.05, 0.018, mw(0.018, 0.008)), '#c87a48', bv=0.004, gl=0.7, sh=0.25)
    S(cv, rect(0.53, 0.56, 0.55, 0.62), '#c87a48', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(0.52, 0.60, 0.58, 0.625), BRASS, bv=0.004, gl=0.8, sh=0.2)
    drop_ = union(ell(0.545, 0.69, 0.012, 0.015), poly([(0.537, 0.685), (0.545, 0.66), (0.553, 0.685)]))
    cv.glow(drop_, '#ffb030', 0.02, 0.7)
    S(cv, drop_, '#e8901a', bv=0.006, gl=0.9, sh=0, ol=0.4)
    S(cv, union(rect(0.50, 0.76, 0.59, 0.88), ell(0.545, 0.76, 0.045, 0.012)), hgrad('#c8ccd2', '#6a7078', 0.50, 0.59), bv=0.008, gl=0.6, sh=0.35)
    D(cv, ell(0.545, 0.762, 0.038, 0.009), '#c8781a')
    for (x, b_, w, c) in ((0.13, 0.90, 0.17, '#8a5a30'), (0.31, 0.92, 0.17, '#7a4e28')):
        barrel(cv, x, b_, w, w * 1.3, col=c)
        D(cv, ell(x, b_ - w * 1.3, w * 0.36, w * 0.08), '#2a1a0a')
    barrel(cv, 0.22, 0.62, 0.15, 0.2, col='#9a6a38', lying=True)


@building(ERA, 'interior', horizon=0.66)
def hz_gas_engine_works(cv):
    fl = band(0.66, 1.02)
    cv.over(vgrad('#b8523a', '#7a2e20', 0.66, 1.0), fl)
    vx, vy = 0.5, 0.30
    seg = [((vx + (x - vx) * (0.66 - vy) / (1.05 - vy), 0.66), (x, 1.05)) for x in np.arange(-0.6, 1.7, 0.12)]
    ys = [0.66 + (1.05 - 0.66) * t * t for t in np.linspace(0.12, 1, 7)]
    cv.over('#e8d8c0', (lines(seg, mw(0.006, 0.0025)) + lines([((XL, y), (XR, y)) for y in ys], mw(0.006, 0.0025))) * fl * 0.55)
    G = '#2e6a4a'
    flywheel(cv, 0.70, 0.46, 0.30, col=G, spokes=6)
    S(cv, rect(0.06, 0.66, 0.78, 0.76), vgrad(lighten(G, 0.1), darken(G, 0.35), 0.66, 0.76), bv=0.01, gl=0.4, sh=0.4)
    cyl = rect(0.08, 0.46, 0.46, 0.66)
    S(cv, cyl, vgrad(lighten(G, 0.25), darken(G, 0.3), 0.46, 0.66), bv=0.02, gl=0.6, sh=0.4)
    cv.over(darken(G, 0.4), lines([((x, 0.46), (x, 0.66)) for x in np.arange(0.14, 0.40, 0.035)], mw(0.007, 0.0025)) * cyl * 0.5)
    S(cv, rect(0.05, 0.44, 0.10, 0.68), lighten(G, 0.05), bv=0.006, gl=0.5, sh=0.3)
    thin(cv, line([(0.46, 0.56), (0.70, 0.46)], mw(0.026, 0.01)), '#c8ccd2', sh=0.3)
    S(cv, ell(0.70, 0.46, 0.035), BRASS, bv=0.006, gl=0.8, sh=0.2)
    S(cv, union(rect(0.245, 0.34, 0.275, 0.46), ell(0.26, 0.34, 0.035, 0.05)), hgrad('#fff0a8', '#a87a2a', 0.225, 0.295), bv=0.008, gl=0.9, sh=0.3)
    cv.over('#e8a830', ell(0.26, 0.335, 0.018, 0.03) * 0.6)


@building(ERA, 'interior')
def hz_workers_educational_society(cv):
    S(cv, rect(0.04, 0.12, 0.34, 0.64), '#5a3a22', bv=0.008, gl=0.2, sh=0.35)
    cols = ('#8a2a22', '#2a4a6a', '#6a5a2a', '#3a5a3a', '#7a3a5a', '#a8783a')
    rng = cv.rng
    for j, y in enumerate((0.14, 0.31, 0.48)):
        x = 0.06
        while x < 0.32:
            w = 0.014 + 0.012 * rng.random()
            h = 0.12 + 0.03 * rng.random()
            S(cv, rect(x, y + 0.15 - h, min(x + w, 0.32), y + 0.15), cols[int(rng.integers(len(cols)))], bv=0.003, gl=0.3, sh=0.1, ol=0.35)
            x += w + 0.002
        D(cv, rect(0.04, y + 0.15, 0.34, y + 0.165), '#3a2414')
    gas_lamp(cv, 0.52, 0.20, 0.07)
    lightpool(cv, 0.52, 0.30, 0.55, '#ffd890', 0.25)
    figure(cv, 0.74, 0.76, 0.42, d=-1, pose='point', coat='#2a2a30', legs='#1e1e22', skin=SKINS[1], hat='hair', hatc='#3a2a1a')
    S(cv, poly([(0.62, 0.52), (0.86, 0.50), (0.84, 0.80), (0.64, 0.80)]), vgrad('#7a4a2a', '#4a2a18', 0.50, 0.80), bv=0.008, gl=0.3, sh=0.35)
    S(cv, poly([(0.63, 0.52), (0.85, 0.505), (0.82, 0.66), (0.66, 0.67)]), vgrad('#c8302a', '#7a1a14', 0.5, 0.67), bv=0.008, gl=0.3, sh=0.2)
    S(cv, rect(0.60, 0.495, 0.88, 0.52), '#6a4024', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(XL, 0.80, XR, 0.84), '#6a4428', bv=0.004, gl=0.3, sh=0.3)
    busts(cv, list(np.arange(0.06, 0.60, 0.09)), 0.85, 0.11, COATS, hats=('bowler', 'hair', 'bonnet', 'hair', 'bowler'), hatcs={'bonnet': '#5a3a4a'})
    S(cv, rect(XL, 0.93, XR, 0.97), '#7a5030', bv=0.004, gl=0.3, sh=0.3)
    busts(cv, list(np.arange(-0.02, 1.04, 0.15)), 1.02, 0.16, COATS, hats=('hair', 'bowler', 'bun', 'hair'), dim=0.1)


@building(ERA, 'workshop')
def hz_phenolic_resin_works(cv):
    cv.mul(band(-1, 2), 0.7)
    ST = '#8a949e'
    S(cv, rect(0.04, 0.08, 0.96, 0.18), vgrad(lighten(ST, 0.2), darken(ST, 0.3), 0.08, 0.18), bv=0.01, gl=0.6, sh=0.4)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.025, 0.16, x + 0.025, 0.90), hgrad(lighten(ST, 0.3), darken(ST, 0.35), x - 0.025, x + 0.025), bv=0.008, gl=0.7, sh=0.35)
    plat = rect(0.04, 0.76, 0.96, 0.86)
    S(cv, plat, vgrad(lighten(ST, 0.25), darken(ST, 0.3), 0.76, 0.86), bv=0.01, gl=0.6, sh=0.4)
    cv.glow(rect(0.04, 0.84, 0.96, 0.86), '#ff6a2a', 0.02, 0.7)
    cv.over('#ff7a3a', rect(0.04, 0.845, 0.96, 0.86) * 0.7)
    BK = '#5a3218'
    # the cathedral radio
    rad = union(rect(0.56, 0.42, 0.88, 0.76), ell(0.72, 0.42, 0.16, 0.14) * band(-9, 0.42))
    S(cv, rad, hgrad('#8a5a32', '#3a1e0e', 0.56, 0.88), bv=0.02, gl=0.85, sh=0.4)
    gr = union(rect(0.62, 0.40, 0.82, 0.62), ell(0.72, 0.40, 0.10, 0.08) * band(-9, 0.40))
    D(cv, gr, '#f0e4c8')
    cv.over('#5a3218', lines([((x, 0.30), (x, 0.62)) for x in np.arange(0.64, 0.82, 0.03)], mw(0.008, 0.003)) * gr * 0.9)
    for x in (0.65, 0.79):
        S(cv, ell(x, 0.69, 0.022), '#efe2c4', bv=0.006, gl=0.6, sh=0.2)
    # the desk telephone in front
    base_ = poly([(0.12, 0.76), (0.56, 0.76), (0.50, 0.56), (0.18, 0.56)])
    S(cv, base_, hgrad('#7a4a26', '#2e170a', 0.12, 0.56), bv=0.025, gl=0.85, sh=0.45)
    S(cv, ell(0.34, 0.67, 0.075, 0.065), '#f2e8d0', bv=0.008, gl=0.5, sh=0.2, ol=0.4)
    D(cv, ells([(0.34 + math.cos(a) * 0.05, 0.67 + math.sin(a) * 0.044, 0.011, 0.01) for a in np.radians(np.arange(-60, 240, 30))]), '#2a1608', depth=-1)
    D(cv, ell(0.34, 0.67, 0.018), '#c8b890')
    S(cv, union(rect(0.20, 0.53, 0.48, 0.56), rect(0.22, 0.48, 0.26, 0.56), rect(0.42, 0.48, 0.46, 0.56)), BK, bv=0.006, gl=0.7, sh=0.3)
    hs = union(rrect(0.16, 0.44, 0.52, 0.48, 0.02), ell(0.17, 0.47, 0.05, 0.04), ell(0.51, 0.47, 0.05, 0.04))
    S(cv, hs, vgrad('#8a5a32', '#3a1e0e', 0.42, 0.52), bv=0.02, gl=0.9, sh=0.4)


@building(ERA, 'workshop', horizon=0.40)
def hz_linoleum_works(cv):
    cv.mul(band(-1, 0.40), 0.75)
    # the roll at the back
    S(cv, rect(0.14, 0.24, 0.86, 0.44), vgrad('#e8b86a', '#8a5a2a', 0.24, 0.44), bv=0.03, gl=0.5, sh=0.4)
    S(cv, ell(0.86, 0.34, 0.035, 0.10), '#c89a58', bv=0.01, gl=0.4, sh=0.3)
    cv.over('#6a4420', union(*[ring(0.86, 0.34, 0.03 * k / 4, 0.10 * k / 4, mw(0.005, 0.002)) for k in range(1, 5)]) * 0.7)
    vx, vy = 0.5, 0.10
    y0, y1 = 0.44, 1.02
    xl0, xr0 = 0.16, 0.84
    sheet = poly([(xl0, y0), (xr0, y0), (1.20, y1), (-0.20, y1)])
    nx, ny = 6, 6
    ts = [((i / ny) ** 1.6) for i in range(ny + 1)]
    for i in range(ny):
        ya, yb = y0 + (y1 - y0) * ts[i], y0 + (y1 - y0) * ts[i + 1]
        fa, fb = (ya - y0) / (y1 - y0), (yb - y0) / (y1 - y0)
        la, ra = xl0 + (-0.20 - xl0) * fa, xr0 + (1.20 - xr0) * fa
        lb, rb = xl0 + (-0.20 - xl0) * fb, xr0 + (1.20 - xr0) * fb
        for j in range(nx):
            c = '#d89a3a' if (i + j) % 2 == 0 else '#a8402a'
            q = poly([(la + (ra - la) * j / nx, ya), (la + (ra - la) * (j + 1) / nx, ya), (lb + (rb - lb) * (j + 1) / nx, yb), (lb + (rb - lb) * j / nx, yb)])
            cv.over(c, q)
    cv.over('#f2d8a0', sheet * 0.0)
    cv.over('#4a2a14', blur(sheet, 0.003) * (1 - sheet) * 0.0)
    cv.add('#ffffff', blur(poly([(0.3, 0.44), (0.5, 0.44), (0.6, 1.02), (0.2, 1.02)]), 0.05) * sheet * 0.1)
    for (x, b_, s) in ((0.06, 0.98, 0.26), (0.92, 0.96, 0.24), (0.04, 0.70, 0.18)):
        sack(cv, x, b_, s, col='#a87a4a')
        D(cv, ell(x, b_ - s * 0.86, s * 0.16, s * 0.05), '#6a4428')


@building(ERA, 'workshop', horizon=0.66)
def hz_wire_mill(cv):
    S(cv, rect(XL, 0.42, XR, 0.50), '#6a5038', bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(0.70, 0.22, 0.80, 0.42), '#4a4e56', bv=0.008, gl=0.5, sh=0.3)
    S(cv, ell(0.75, 0.22, 0.08, 0.025), '#9aa2ac', bv=0.006, gl=0.6, sh=0.2)
    thin(cv, line([(0.06, 0.40), (0.66, 0.36), (0.71, 0.30)], mw(0.006, 0.002)), '#d8dde4', sh=0.1)
    S(cv, rect(0.40, 0.33, 0.46, 0.42), '#3a3e46', bv=0.004, gl=0.4, sh=0.3)
    spool(cv, 0.34, 0.66, 0.17, 0.22)
    spool(cv, 0.78, 0.70, 0.11, 0.16, wood='#8a5a30')
    barbed(cv, 0.02, 0.98, 0.92)


@building(ERA, 'country', tod='day', ground='#5a9a3a', horizon=0.74)
def hz_womens_college(cv):
    BR = '#b0442e'
    for x0, x1 in ((0.03, 0.38), (0.62, 0.97)):
        m = rect(x0, 0.44, x1, 0.84)
        S(cv, m, vgrad(lighten(BR, 0.1), darken(BR, 0.18), 0.44, 0.84), bv=0.008, gl=0.2, sh=0.35)
        bricks(cv, m, x0, x1, 0.44, 0.84, BR, 0.35)
        S(cv, poly([(x0 - 0.01, 0.445), ((x0 + x1) / 2, 0.30), (x1 + 0.01, 0.445)]), vgrad('#5a5e66', '#2e3036', 0.30, 0.445), bv=0.008, gl=0.3, sh=0.3)
        for xx in (x0 + 0.06, x1 - 0.06):
            D(cv, union(rect(xx - 0.025, 0.54, xx + 0.025, 0.70), poly([(xx - 0.025, 0.54), (xx, 0.505), (xx + 0.025, 0.54)])), '#2a3440', depth=-1)
            cv.over('#e8dcc0', line([(xx, 0.52), (xx, 0.70)], mw(0.006, 0.002)))
    for x in (0.10, 0.30, 0.70, 0.90):
        S(cv, rect(x - 0.018, 0.18, x + 0.018, 0.40), BR, bv=0.004, gl=0.2, sh=0.3)
        D(cv, rect(x - 0.024, 0.17, x + 0.024, 0.195), darken(BR, 0.2))
    for (x, y, r) in ((0.08, 0.66, 0.07), (0.20, 0.74, 0.06), (0.92, 0.70, 0.06), (0.30, 0.56, 0.05)):
        S(cv, blobm(x, y, r, r * 1.3, cv.rng, 0.35, 9), vgrad('#4a8a3a', '#2a5a2a', y - r, y + r), bv=0.01, gl=0.2, sh=0.25, ol=0.4)
    T = rect(0.36, 0.20, 0.64, 0.86)
    S(cv, T, hgrad(lighten(BR, 0.12), darken(BR, 0.2), 0.36, 0.64), bv=0.01, gl=0.25, sh=0.4)
    bricks(cv, T, 0.36, 0.64, 0.20, 0.86, BR, 0.35)
    S(cv, union(*[rect(x - 0.02, 0.16, x + 0.02, 0.21) for x in np.linspace(0.38, 0.62, 5)]), BR, bv=0.004, gl=0.2, sh=0.3)
    for x in (0.36, 0.64):
        S(cv, union(rect(x - 0.03, 0.12, x + 0.03, 0.86), poly([(x - 0.03, 0.12), (x, 0.06), (x + 0.03, 0.12)])), hgrad(lighten(BR, 0.15), darken(BR, 0.2), x - 0.03, x + 0.03), bv=0.006, gl=0.3, sh=0.3)
    D(cv, union(rect(0.44, 0.30, 0.56, 0.48), poly([(0.44, 0.30), (0.50, 0.25), (0.56, 0.30)])), '#e8dcc0')
    D(cv, rect(0.455, 0.31, 0.545, 0.47), '#2a3440', depth=-1)
    cv.over('#e8dcc0', lines([((0.50, 0.30), (0.50, 0.47)), ((0.455, 0.39), (0.545, 0.39))], mw(0.006, 0.002)))
    D(cv, union(rect(0.43, 0.64, 0.57, 0.86), poly([(0.43, 0.64), (0.50, 0.56), (0.57, 0.64)])), '#e8dcc0')
    D(cv, union(rect(0.445, 0.65, 0.555, 0.86), poly([(0.445, 0.65), (0.50, 0.585), (0.555, 0.65)])), '#1e1612', depth=-1)
    for (x, d) in ((0.40, 1), (0.60, -1)):
        figure(cv, x, 0.94, 0.20, d=d, pose='stand' if d > 0 else 'hold', coat='#1a1a20', robe='#1a1a20', skin=SKINS[0], hat='bun', hatc='#5a3a22')


@building(ERA, 'interior')
def hz_woodcut_studio(cv):
    cv.fill(vgrad('#c89a62', '#8a6038', 0.0, 1.0))
    cv.over('#6a4426', lines([((XL, y), (XR, y + 0.02)) for y in np.arange(0.05, 1.0, 0.11)], mw(0.006, 0.002)) * 0.4)

    def face(cx, cy, s, ink, acc, flip=1):
        head = poly([(cx - s * 0.30 * flip, cy - s * 0.42), (cx + s * 0.22 * flip, cy - s * 0.50), (cx + s * 0.32 * flip, cy - s * 0.05),
                     (cx + s * 0.12 * flip, cy + s * 0.50), (cx - s * 0.20 * flip, cy + s * 0.40), (cx - s * 0.36 * flip, cy - s * 0.02)])
        cv.over(ink, head)
        cv.over(acc, poly([(cx - s * 0.30 * flip, cy - s * 0.42), (cx + s * 0.22 * flip, cy - s * 0.50), (cx + s * 0.02 * flip, cy - s * 0.30), (cx - s * 0.36 * flip, cy - s * 0.20)]))
        lite = '#f6efe0' if acc != ink else '#e8cc96'
        cv.over(lite, union(poly([(cx - s * 0.22 * flip, cy - s * 0.12), (cx - s * 0.04 * flip, cy - s * 0.16), (cx - s * 0.10 * flip, cy - s * 0.06)]),
                            poly([(cx + s * 0.06 * flip, cy - s * 0.18), (cx + s * 0.22 * flip, cy - s * 0.16), (cx + s * 0.12 * flip, cy - s * 0.08)]),
                            poly([(cx - s * 0.02 * flip, cy - s * 0.04), (cx + s * 0.04 * flip, cy + s * 0.16), (cx - s * 0.06 * flip, cy + s * 0.14)]),
                            poly([(cx - s * 0.14 * flip, cy + s * 0.26), (cx + s * 0.14 * flip, cy + s * 0.22), (cx + s * 0.08 * flip, cy + s * 0.30)])))
        cv.over(lite, lines([((cx - s * 0.30 * flip, cy + s * 0.02 + k * 0.03), (cx - s * 0.20 * flip, cy + s * 0.12 + k * 0.03)) for k in range(3)], mw(0.008, 0.003)))

    blk = rect(0.06, 0.14, 0.50, 0.70)
    S(cv, union(blk, rect(0.06, 0.70, 0.50, 0.74)), vgrad('#f0d8a8', '#b88c58', 0.14, 0.74), bv=0.01, gl=0.3, sh=0.45)
    S(cv, rect(0.06, 0.70, 0.50, 0.74), '#b0864e', bv=0.004, gl=0.2, sh=0.0)
    face(0.28, 0.42, 0.44, '#1a1612', '#1a1612', 1)
    pap = rot(rect(0.50, 0.18, 0.94, 0.78), -6, 0.72, 0.48)
    S(cv, pap, '#f6efe0', bv=0.004, gl=0.1, sh=0.45, ol=0.4)
    keep = cv.img.copy()
    face(0.72, 0.48, 0.40, '#141010', '#d8361e', -1)
    a = np.clip(pap, 0, 1)[..., None]
    cv.img = keep * (1 - a) + cv.img * a
    S(cv, line([(0.12, 0.86), (0.44, 0.84)], 0.07), vgrad('#3a3a3e', '#0a0a0c', 0.80, 0.90), bv=0.02, gl=0.6, sh=0.4)
    thin(cv, line([(0.46, 0.85), (0.56, 0.84), (0.70, 0.94)], mw(0.016, 0.006)), '#9a9ea6', sh=0.3)
    S(cv, line([(0.68, 0.92), (0.80, 1.02)], mw(0.04, 0.016)), '#c89058', bv=0.008, gl=0.4, sh=0.3)


@building(ERA, 'interior')
def hz_jewel_bearing_works(cv):
    cv.fill(rgrad(0.45, 0.45, 0.8, '#3a2e40', '#120c16'))
    cx, cy, r = 0.44, 0.58, 0.38
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#f8e2a0', '#a8782a'), bv=0.02, gl=0.6, sh=0.5)
    cv.over('#c89a48', union(*[ring(cx, cy, r * k, r * k, mw(0.004, 0.0015)) for k in np.linspace(0.2, 0.95, 10)]) * ell(cx, cy, r) * 0.4)
    gear(cv, cx + 0.08, cy + 0.06, 0.22, col='#d8b060', teeth=16)
    gear(cv, cx - 0.14, cy + 0.14, 0.14, col='#c8a050', teeth=12)
    br = poly([(cx - r * 0.85, cy - r * 0.15), (cx - r * 0.2, cy - r * 0.55), (cx + r * 0.4, cy - r * 0.5), (cx + r * 0.2, cy - r * 0.2), (cx - r * 0.5, cy + r * 0.05)])
    S(cv, br, vgrad('#f4dc98', '#b8883a', cy - r * 0.6, cy), bv=0.012, gl=0.6, sh=0.4)
    br2 = poly([(cx + r * 0.25, cy + r * 0.85), (cx + r * 0.85, cy + r * 0.3), (cx + r * 0.95, cy + r * 0.5), (cx + r * 0.45, cy + r * 0.95)])
    S(cv, br2, vgrad('#f4dc98', '#b8883a', cy, cy + r), bv=0.012, gl=0.6, sh=0.4)
    S(cv, ring(cx - r * 0.38, cy + r * 0.48, r * 0.2, r * 0.2, mw(0.016, 0.006)), '#e8d080', bv=0.004, gl=0.7, sh=0.3)
    for (x, y) in ((cx - r * 0.45, cy - r * 0.18), (cx + r * 0.05, cy - r * 0.38), (cx + r * 0.62, cy + r * 0.62), (cx - r * 0.38, cy + r * 0.48), (cx + 0.08, cy + 0.06)):
        S(cv, ell(x, y, r * 0.085), '#e8d8a0', bv=0.004, gl=0.7, sh=0.2)
        S(cv, ell(x, y, r * 0.05), rgrad(x - 0.004, y - 0.004, r * 0.08, '#ff7a8a', '#8a0a1a'), bv=0.004, gl=0.9, sh=0, ol=0.4)
    rx, ry = 0.70, 0.30
    for k, c in ((1, '#9aa2ac'), (-1, '#c8ced6')):
        S(cv, poly([(rx + 0.01 * k, ry - 0.02), (1.02 + 0.02 * k, -0.10), (1.06 + 0.02 * k, -0.06), (rx + 0.025 * k + 0.012, ry + 0.005)]), c, bv=0.006, gl=0.8, sh=0.35)
    cv.glow(ell(rx, ry, 0.03), '#ff3a4a', 0.04, 0.6)
    S(cv, regpoly(rx, ry, 0.032, 6, 0.3), rgrad(rx - 0.01, ry - 0.01, 0.05, '#ffb0b8', '#a8101e'), bv=0.008, gl=0.9, sh=0.3)


@building(ERA, 'harbour', tod='day', horizon=0.50, water='#2a6a98')
def hz_research_trawler_base(cv):
    if not ICON:
        far_town(cv, 0.50, '#8aa0b0', 5)
    wl = 0.72
    hull = poly([(0.08, wl - 0.07), (0.86, wl - 0.10), (0.82, wl + 0.04), (0.14, wl + 0.04)])
    S(cv, hull, vgrad('#3a3a40', '#101014', wl - 0.10, wl + 0.04), bv=0.01, gl=0.4, sh=0.25)
    D(cv, rect(0.08, wl + 0.01, 0.86, wl + 0.025) * hull, '#a8442a')
    thin(cv, line([(0.74, wl - 0.095), (0.74, 0.16)], mw(0.012, 0.005)), '#5a3a22', sh=0.2)
    thin(cv, line([(0.74, 0.40), (0.88, 0.58)], mw(0.008, 0.003)), '#5a3a22', sh=0.1)
    thin(cv, line([(0.16, wl - 0.07), (0.16, 0.30)], mw(0.010, 0.004)), '#5a3a22', sh=0.2)
    S(cv, rect(0.28, 0.50, 0.62, 0.64), vgrad('#ffffff', '#c8ccd0', 0.50, 0.64), bv=0.006, gl=0.3, sh=0.3)
    D(cv, ells([(x, 0.57, 0.014, 0.014) for x in np.arange(0.32, 0.60, 0.05)]), '#2a4a6a')
    S(cv, rect(0.52, 0.42, 0.62, 0.50), '#f0f0ee', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.53, 0.44, 0.61, 0.47), '#2a3440')
    S(cv, rect(0.40, 0.30, 0.46, 0.50), hgrad('#e8c890', '#9a7a48', 0.40, 0.46), bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(0.40, 0.30, 0.46, 0.34), '#1a1a1a')
    K.puff(cv, 0.40, 0.25, 0.06, 4)
    q = band(0.82, 1.02)
    cv.over(vgrad('#a87a4a', '#6a4426', 0.82, 1.0), q)
    cv.over('#4a2e18', lines([((XL, y), (XR, y)) for y in (0.88, 0.95)] + [((x, 0.82), (x, 1.02)) for x in np.arange(XL, XR, 0.13)], mw(0.006, 0.002)) * q * 0.6)
    S(cv, rect(XL, 0.81, XR, 0.835), '#8a5a34', bv=0.004, gl=0.3, sh=0.3)
    for x in (0.80, 0.96):
        S(cv, rect(x - 0.01, 0.58, x + 0.01, 0.86), '#6a4a2a', bv=0.003, sh=0.3)
    net = poly([(0.80, 0.60), (0.96, 0.60), (0.94, 0.80), (0.82, 0.82)])
    cv.over('#8a6a3a', union(lines([((x, 0.60), (x - 0.04, 0.82)) for x in np.arange(0.80, 0.98, 0.02)] + [((x, 0.60), (x + 0.04, 0.82)) for x in np.arange(0.76, 0.96, 0.02)], mw(0.006, 0.002))) * net)
    for (x, c) in ((0.16, '#5ab0c8'), (0.30, '#7ac8a0'), (0.44, '#4a90c0')):
        jar = rrect(x - 0.045, 0.82, x + 0.045, 0.96, 0.02)
        S(cv, jar, '#d8eef4', bv=0.01, gl=0.8, sh=0.4, ol=0.5)
        D(cv, rrect(x - 0.038, 0.86, x + 0.038, 0.955, 0.015), c)
        S(cv, rect(x - 0.035, 0.80, x + 0.035, 0.825), '#4a4a4e', bv=0.004, gl=0.4, sh=0.2)
        cv.add('#ffffff', rect(x - 0.03, 0.84, x - 0.02, 0.94) * 0.4)


@building(ERA, 'lab')
def hz_physical_chemistry_laboratory(cv):
    S(cv, rect(0.06, 0.08, 0.94, 0.48), '#7a5030', bv=0.008, gl=0.3, sh=0.4)
    bd = rect(0.09, 0.11, 0.91, 0.45)
    cv.over(vgrad('#2a3a32', '#1a2420', 0.11, 0.45), bd)
    ch = '#f0f0e8'
    cv.over(ch, union(line([(0.14, 0.14), (0.14, 0.41), (0.52, 0.41)], mw(0.007, 0.0025)),
                      line([(0.16 + 0.34 * t, 0.39 - 0.24 * (1 - math.exp(-5 * t))) for t in np.linspace(0, 1, 30)], mw(0.007, 0.0025)),
                      line([(0.16 + 0.34 * t, 0.39 - 0.14 * (1 - math.exp(-5 * t))) for t in np.linspace(0, 1, 30)], mw(0.007, 0.0025)),
                      line([(0.60, 0.14), (0.60, 0.41), (0.88, 0.41)], mw(0.007, 0.0025)),
                      line([(0.62 + 0.25 * t, 0.16 + 0.22 * t * t) for t in np.linspace(0, 1, 20)], mw(0.007, 0.0025))) * 0.85)
    cv.over(ch, ells([(0.62 + 0.25 * t, 0.16 + 0.22 * t * t, 0.008, 0.008) for t in (0.2, 0.45, 0.7, 0.95)]) * 0.85)
    S(cv, rect(XL, 0.68, XR, 0.72), '#6a4428', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(XL, 0.72, XR, 1.02), vgrad('#8a6040', '#4a3020', 0.72, 1.0), bv=0.006, gl=0.2, sh=0.0)
    tank = rect(0.08, 0.46, 0.42, 0.68)
    S(cv, tank, '#d8eef8', bv=0.008, gl=0.6, sh=0.4, ol=0.5)
    D(cv, rect(0.09, 0.51, 0.41, 0.675), '#5aa8d8')
    cv.add('#ffffff', lines([((0.11, 0.53 + 0.03 * k), (0.39, 0.53 + 0.03 * k)) for k in range(4)], mw(0.004, 0.0015)) * 0.25)
    S(cv, rect(0.07, 0.44, 0.43, 0.47), '#4a4e56', bv=0.004, gl=0.5, sh=0.3)
    S(cv, rect(0.28, 0.32, 0.36, 0.44), '#3a3e46', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, line([(0.32, 0.44), (0.32, 0.62)], mw(0.008, 0.003)), '#9aa2ac', sh=0)
    S(cv, rect(0.15, 0.28, 0.18, 0.62), '#f4f4f0', bv=0.006, gl=0.8, sh=0.2, ol=0.45)
    D(cv, rect(0.158, 0.44, 0.172, 0.62), '#c8282a')
    for (x, c) in ((0.54, '#e89a3a'), (0.62, '#7ac85a')):
        S(cv, union(ell(x, 0.62, 0.045), rect(x - 0.012, 0.48, x + 0.012, 0.60)), '#e0f0f8', bv=0.01, gl=0.8, sh=0.35, ol=0.45)
        D(cv, ell(x, 0.635, 0.036, 0.03), c)
    S(cv, rect(0.70, 0.64, 0.90, 0.68), '#6a4428', bv=0.004, gl=0.3, sh=0.3)
    gauge(cv, 0.80, 0.54, 0.10, rim=BRASS, needle='#2a2a2a', ang=-60)


@building(ERA, 'interior')
def hz_land_mortgage_bank(cv):
    cv.fill(vgrad('#2a5a42', '#163a2a', 0.0, 0.40))
    S(cv, rect(XL, 0.36, XR, 0.40), '#5a3218', bv=0.004, gl=0.4, sh=0.3)
    cv.over(vgrad('#6a3a20', '#3a1e10', 0.40, 1.0), band(0.40, 1.02))
    lightpool(cv, 0.62, 0.62, 0.55, '#ffd890', 0.30)
    mp = rot(rect(0.06, 0.42, 0.60, 0.80), 5, 0.33, 0.61)
    S(cv, mp, '#efe8cc', bv=0.004, gl=0.1, sh=0.4, ol=0.4)
    plots = [poly([(0.10, 0.48), (0.26, 0.46), (0.28, 0.60), (0.12, 0.62)]), poly([(0.28, 0.46), (0.52, 0.44), (0.54, 0.58), (0.30, 0.60)]),
             poly([(0.12, 0.64), (0.30, 0.62), (0.32, 0.76), (0.14, 0.78)]), poly([(0.32, 0.62), (0.54, 0.60), (0.56, 0.74), (0.34, 0.76)])]
    for i, p in enumerate(plots):
        cv.over(('#a8c890', '#c8d8a0', '#b8d098', '#98b880')[i], rot(p, 5, 0.33, 0.61) * 0.8)
    cv.over('#3a5a2a', rot(lines([((0.26, 0.46), (0.32, 0.76)), ((0.10, 0.62), (0.56, 0.58))], mw(0.007, 0.0025)), 5, 0.33, 0.61) * 0.8)
    cv.over('#4a7aa8', rot(line([(0.08, 0.70), (0.2, 0.66), (0.4, 0.72), (0.58, 0.68)], mw(0.010, 0.004)), 5, 0.33, 0.61) * 0.8)
    dd = rot(rect(0.30, 0.62, 0.70, 0.94), -8, 0.5, 0.78)
    S(cv, dd, vgrad('#f4e4b8', '#d8c08a', 0.62, 0.94), bv=0.006, gl=0.2, sh=0.45, ol=0.45)
    cv.over('#5a4a3a', rot(lines([((0.34, y), (0.66, y)) for y in np.arange(0.66, 0.86, 0.03)], mw(0.005, 0.002)), -8, 0.5, 0.78) * 0.55)
    S(cv, rot(rect(0.44, 0.86, 0.48, 1.0), -8, 0.5, 0.78), '#a8222a', bv=0.004, gl=0.4, sh=0.2)
    S(cv, ell(0.60, 0.86, 0.04), '#b81e1e', bv=0.012, gl=0.6, sh=0.3)
    for i in range(6):
        y = 0.84 - i * 0.03
        S(cv, union(rect(0.76, y - 0.02, 0.92, y), ell(0.84, y - 0.02, 0.08, 0.018)), vgrad('#fff0a0', '#b8862a', y - 0.04, y), bv=0.004, gl=0.7, sh=0.3)
    S(cv, ell(0.84, 0.66, 0.08, 0.018), '#f8e08a', bv=0.004, gl=0.8, sh=0.0)
    thin(cv, line([(0.88, 0.60), (0.88, 0.30)], mw(0.016, 0.006)), BRASS, sh=0.3)
    S(cv, ell(0.88, 0.60, 0.07, 0.022), BRASS, bv=0.006, gl=0.8, sh=0.3)
    shade = poly([(0.64, 0.24), (0.98, 0.24), (1.02, 0.31), (0.60, 0.31)])
    cv.glow(rect(0.62, 0.30, 1.0, 0.33), '#ffe8a0', 0.05, 0.8)
    S(cv, shade, vgrad('#4aa87a', '#1a5a3a', 0.24, 0.31), bv=0.01, gl=0.8, sh=0.35)


# ===================================================================================== wonders
def great_eastern(cv, cx, wl, L, d=1, afloat=True, hk=0.072):
    hh = L * hk
    P = lambda t: cx + d * t * L
    top = wl - hh
    mh = L * 0.34
    masts = (-0.44, -0.33, -0.09, 0.08, 0.34, 0.44)
    for t in masts:
        h = mh * (1.0 if abs(t) < 0.4 else 0.9)
        thin(cv, line([(P(t), top), (P(t), top - h)], mw(0.010, 0.0035)), '#3a2a1e', sh=0.1)
        thin(cv, lines([((P(t) - L * 0.045 * (1.1 - f), top - h * f), (P(t) + L * 0.045 * (1.1 - f), top - h * f)) for f in ((0.72,) if ICON else (0.66, 0.88))], mw(0.007, 0.0025)), '#3a2a1e', sh=0)
    st = [((P(-0.5), top), (P(-0.44), top - mh * 0.9)), ((P(0.5), top), (P(0.44), top - mh * 0.9))]
    st += [((P(masts[i]), top - mh * 0.95), (P(masts[i + 1]), top - mh * 0.85)) for i in range(5)]
    cv.over('#2a2420', lines(st, mw(0.004, 0.0015)) * 0.55)
    for t in (-0.24, -0.165, 0.155, 0.225, 0.295):
        fw = L * 0.011
        S(cv, rect(P(t) - fw, top - L * 0.20, P(t) + fw, top + 0.002), hgrad('#3a3430', '#080808', P(t) - fw, P(t) + fw), bv=fw * 0.4, gl=0.12, sh=0.2)
        D(cv, rect(P(t) - fw, top - L * 0.20, P(t) + fw, top - L * 0.185), '#5a5448')
    for t in (-0.2, 0.22):
        smoke(cv, P(t) - d * L * 0.03, top - L * 0.23, L * 0.05, n=5, col='#8a8680', a=0.65, drift=(-d * 0.05, -0.012))
    hull = poly([(P(-0.5), top + hh * 0.05), (P(0.5), top - hh * 0.08), (P(0.497), wl + hh * 0.5), (P(-0.46), wl + hh * 0.5), (P(-0.50), wl - hh * 0.2)])
    S(cv, hull, vgrad('#3a3a40', '#0c0c10', top, wl + hh * 0.5), bv=0.008, gl=0.4, sh=0.3)
    if not afloat:
        D(cv, poly([(P(0.5), wl + hh * 0.05), (P(0.497), wl + hh * 0.5), (P(-0.46), wl + hh * 0.5), (P(-0.48), wl + hh * 0.05)]), '#8a3a26')
    D(cv, line([(P(-0.5), top + hh * 0.12), (P(0.5), top - hh * 0.01)], mw(0.006, 0.002)), '#d8c890')
    D(cv, ells([(P(t), top + hh * 0.45, L * 0.0045, L * 0.0045) for t in np.arange(-0.46, 0.48, 0.03) if abs(t) > 0.07]), '#8a8a80')
    pr = L * 0.105
    pb = ell(P(0.0), top + hh * 0.35, pr, pr) * band(-9, top + hh * 0.35)
    S(cv, pb, vgrad('#2e2e34', '#121216', top - pr, top), bv=0.008, gl=0.4, sh=0.3)
    cv.over('#7a7468', lines([((P(0.0), top + hh * 0.35), (P(0.0) + math.cos(a) * pr * 0.95, top + hh * 0.35 + math.sin(a) * pr * 0.95)) for a in np.radians(np.arange(195, 346, 18))], mw(0.005, 0.002)) * pb * 0.8)
    cv.over('#d8c890', arc(P(0.0), top + hh * 0.35, pr, pr, 180, 360, mw(0.007, 0.0025)) * 0.8)
    return hull


def _ge_scene(cv):
    """Splash: the ship broadside on her launching cradles at Millwall, the river in front, crowds on the bank."""
    rng = cv.rng
    far_town(cv, 0.50, '#9a9490', 5, modern=False)
    for (x, w, h) in ((-0.22, 0.20, 0.16), (1.04, 0.24, 0.18), (0.96, 0.10, 0.10)):
        m = rect(x, 0.50 - h, x + w, 0.62)
        S(cv, m, vgrad('#b0583a', '#7a3424', 0.50 - h, 0.62), bv=0.006, gl=0.2, sh=0.3)
        D(cv, union(*[rect(xx, yy, xx + 0.018, yy + 0.03) for xx in np.arange(x + 0.02, x + w - 0.02, 0.04) for yy in np.arange(0.50 - h + 0.03, 0.58, 0.05)]), '#2a2420', depth=-1)
    bank = band(0.66, 0.80)
    cv.over(vgrad('#8a7a62', '#5a4c3a', 0.66, 0.80), bank)
    tex(cv, bank, 0.2, 30)
    for x in np.arange(-0.10, 1.12, 0.09):
        S(cv, poly([(x - 0.03, 0.70), (x + 0.03, 0.70), (x + 0.04, 0.665), (x - 0.04, 0.665)]), '#7a5a3a', bv=0.003, gl=0.2, sh=0.3)
    great_eastern(cv, 0.50, 0.63, 1.22, d=1, afloat=False, hk=0.085)
    for x in (-0.18, 1.18):
        crane(cv, x, 0.70, 0.36, col='#6a5a44', d=1 if x < 0 else -1)
    busts(cv, list(np.arange(-0.20, 1.24, 0.025)), 0.79, 0.035, COATS, hats=('top', 'bowler', 'bonnet', 'hair', 'top'), dim=0.15)
    riv = band(0.80, 1.02)
    water(cv, riv, '#8a98a0', '#4a5a64', 0.80, 1.0, n=14, a=0.25)
    boat(cv, 0.92, 0.90, 0.12, d=-1, hull='#5a3a22')
    # the engineer on a pile of chain
    chain = Z()
    for i in range(9):
        x, y = -0.14 + (i % 3) * 0.06 + 0.03 * (i // 3 % 2), 0.82 - (i // 3) * 0.035
        chain = union(chain, ring(x, y, 0.03, 0.015, mw(0.012, 0.006)))
    S(cv, chain, '#4a4a50', bv=0.004, gl=0.6, sh=0.4)
    figure(cv, -0.10, 0.75, 0.22, d=1, pose='stand', coat='#1e1e22', legs='#2a2a2e', skin=SKINS[1], hat='top', hatc='#121214')


@wonder(ERA, 'river', tod='day', horizon=0.60, people='none', clouds=0.35, ground='#7a8a6a')
def hz_great_eastern(cv):
    if not ICON:
        _ge_scene(cv)
        return
    K.hills(cv, 0.66, '#7a8a6a', 0.02)
    riv = band(0.66, 1.02)
    water(cv, riv, '#98a4ac', '#5a6a74', 0.66, 1.0, n=10, a=0.25)
    great_eastern(cv, 0.40, 0.86, 1.45, d=1, hk=0.10)
    cv.add('#ffffff', blur(rect(0.02, 0.93, 0.98, 0.945), 0.01) * 0.25)


def boiler_front(cv, cx, cy, r, G='#2e5a3e'):
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.35, r * 1.7, lighten(G, 0.25), darken(G, 0.4)), bv=r * 0.12, gl=0.5, sh=0.5)
    rivets(cv, ring_pts(cx, cy, r * 0.90, r * 0.90, 36), r * 0.025, '#0e1a12', 0.7)
    rivets(cv, [(cx + r * u, cy - r * 0.05) for u in np.linspace(-0.8, 0.8, 15)], r * 0.022, '#0e1a12', 0.6)
    for k in (-1, 1):
        fx, fy = cx + k * r * 0.40, cy + r * 0.38
        S(cv, ell(fx, fy, r * 0.27), '#26282c', bv=r * 0.06, gl=0.5, sh=0.35)
        S(cv, ell(fx, fy, r * 0.21), vgrad('#3a3c42', '#18181c', fy - r * 0.2, fy + r * 0.2), bv=r * 0.04, gl=0.5, sh=0.1)
        cv.glow(rect(fx - r * 0.14, fy + r * 0.05, fx + r * 0.14, fy + r * 0.09), '#ff7a1a', r * 0.15, 0.8)
        cv.over('#ffb040', rect(fx - r * 0.14, fy + r * 0.05, fx + r * 0.14, fy + r * 0.085))
        S(cv, rect(fx - r * 0.02, fy - r * 0.12, fx + r * 0.16, fy - r * 0.08), BRASS, bv=0.004, gl=0.8, sh=0.2)


def _sua_splash(cv):
    """Splash: the engine house; a boiler lies the length of the room, the inspector at its open manhole."""
    rng = cv.rng
    G = '#2e5a3e'
    cy, r = 0.46, 0.17
    S(cv, rect(XL, cy + r * 0.6, 1.02, 0.86), vgrad('#8a4a32', '#4a2418', cy, 0.86), bv=0.006, gl=0.2, sh=0.3)
    bricks(cv, rect(XL, cy + r * 0.6, 1.02, 0.86), XL, 1.02, cy + r * 0.6, 0.86, '#8a4a32')
    shell = union(rect(-0.10, cy - r, 0.96, cy + r), ell(0.96, cy, r * 0.25, r))
    S(cv, shell, vgrad(lighten(G, 0.3), darken(G, 0.45), cy - r, cy + r), bv=0.03, gl=0.6, sh=0.45)
    for x in np.arange(0.0, 0.96, 0.16):
        rivets(cv, [(x, cy + r * v) for v in np.linspace(-0.9, 0.9, 12)], 0.003, '#0e1a12', 0.6)
    boiler_front(cv, -0.12, cy, r * 1.02, G)
    S(cv, rect(0.42, cy - r - 0.04, 0.54, cy - r + 0.01), '#3a4a3e', bv=0.006, gl=0.5, sh=0.3)
    D(cv, ell(0.48, cy - r - 0.04, 0.05, 0.014), '#0a0a0a', depth=-1)
    S(cv, rot(ell(0.60, cy - r - 0.07, 0.05, 0.016), 30, 0.60, cy - r - 0.07), '#4a5a4e', bv=0.004, gl=0.5, sh=0.3)
    P = figure(cv, 0.40, cy - r + 0.005, 0.26, d=1, pose='hold', coat='#2a2a30', legs='#26262a', skin=SKINS[1], hat='bowler', hatc='#141416')
    hx, hy = P['a1'][1]
    kero_lamp(cv, hx + 0.015, hy - 0.005, 0.03)
    lightpool(cv, 0.48, cy - r, 0.25, '#ffd890', 0.35)
    for (x, c) in ((-0.20, '#4a3a2a'), (0.06, '#3a3028')):
        P2 = figure(cv, x, 0.94, 0.30, d=-1 if x > 0 else 1, pose='work', coat=c, legs='#2a2420', skin=SKINS[2], hat='hair')
    cv.glow(ell(-0.12, cy + r * 0.45, 0.15, 0.06), '#ff7a1a', 0.06, 0.5)
    lightpool(cv, -0.12, 0.80, 0.35, '#ff8a3a', 0.3)
    thin(cv, line([(0.70, cy - r), (0.70, 0.10), (1.30, 0.10)], mw(0.02, 0.012)), '#5a5e66', sh=0.3)
    for (x, y, rr) in ((0.78, 0.16, 0.05), (0.92, 0.18, 0.04)):
        thin(cv, line([(x, 0.10), (x, y)], 0.008), '#5a5e66', sh=0.2)
        gauge(cv, x, y + rr, rr, ang=-20 - 40 * rng.random())
    table(cv, 1.02, 1.28, 0.70, 0.20, top='#6a4428')
    book(cv, 1.12, 0.66, 0.08, cover='#3a2a1a', open_=True)
    kero_lamp(cv, 1.22, 0.62, 0.06)


@wonder(ERA, 'interior', national=True, people='none', splash=None)
def hz_steam_users_association(cv):
    cv.fill(vgrad('#3a2e28', '#1a1410', 0.0, 1.0))
    if not ICON:
        _sua_splash(cv)
        return
    bricks(cv, band(-1, 2), XL, XR, 0.0, 1.0, '#4a3a30', 0.5)
    lightpool(cv, 0.40, 0.30, 0.6, '#ffc870', 0.35)
    thin(cv, line([(0.62, 0.30), (0.62, 0.28)], mw(0.03, 0.012)), '#4a4e56', sh=0.3)
    boiler_front(cv, 0.48, 0.60, 0.36)
    S(cv, rect(0.585, 0.20, 0.655, 0.30), '#5a5e66', bv=0.006, gl=0.5, sh=0.3)
    gauge(cv, 0.64, 0.17, 0.125, ang=-40)
    S(cv, rect(0.37, 0.40, 0.59, 0.47), hgrad('#fbe49a', '#9a6a22', 0.37, 0.59), bv=0.006, gl=0.9, sh=0.3)
    rivets(cv, [(0.385, 0.435), (0.575, 0.435)], 0.006, '#5a3a10', 0.8)
    cv.over('#7a5a1a', lines([((0.41, 0.425), (0.55, 0.425)), ((0.41, 0.447), (0.52, 0.447))], mw(0.006, 0.002)) * 0.6)


def _bobrka_splash(cv):
    rng = cv.rng
    for (x, h) in ((-0.06, 0.50), (0.96, 0.46)):
        derrick(cv, x, 0.74, h, 0.14)
    S(cv, rect(-0.26, 0.58, -0.08, 0.76), vgrad('#8a6a44', '#5a4028', 0.58, 0.76), bv=0.006, gl=0.2, sh=0.3)
    S(cv, poly([(-0.28, 0.59), (-0.17, 0.50), (-0.06, 0.59)]), '#4a3a2a', bv=0.006, gl=0.2, sh=0.3)
    smoke(cv, -0.14, 0.46, 0.06, n=5, col='#e8e4dc', a=0.6, drift=(0.03, -0.04))
    for (x, d, pose) in ((0.18, 1, 'carry'), (0.30, -1, 'work'), (0.80, 1, 'carry')):
        figure(cv, x, 0.86, 0.18, d=d, pose=pose, coat=('#5a4a3a', '#4a3a2a', '#6a5a3a')[int(x * 10) % 3], legs='#3a2e24', skin=SKINS[2], hat='hair')
    for (x, b_) in ((0.38, 0.88), (0.44, 0.89), (1.10, 0.86)):
        barrel(cv, x, b_, 0.06, 0.08, col='#6a4a2a')
    table(cv, 1.04, 1.24, 0.80, 0.14, top='#6a4428')
    kero_lamp(cv, 1.14, 0.74, 0.05)
    figure(cv, 1.02, 0.94, 0.26, d=1, pose='hold', coat='#1e1e24', legs='#24242a', skin=SKINS[1], hat='hair', hatc='#3a2a1a')


@wonder(ERA, 'country', tod='dusk', horizon=0.62, ground='#5a4a30', people='none', clouds=0.2, splash=_bobrka_splash)
def hz_bobrka_oil_mine(cv):
    rng = cv.rng
    xs = (-0.04, 0.12, 0.88, 1.02) if ICON else tuple(np.arange(XL, XR, 0.09))
    for i, x in enumerate(xs):
        if not ICON and 0.0 < x < 1.0 and abs(x - 0.5) < 0.3:
            continue
        h = 0.40 + 0.12 * rng.random()
        beech(cv, x, 0.66, h, h * 0.6, col=('#3a5a2a', '#2e4e26', '#4a6a30')[i % 3])
    mud = band(0.64, 1.02)
    cv.over(vgrad('#6a5434', '#3a2c1c', 0.64, 1.0), mud)
    tex(cv, mud, 0.2, 30)
    cv.over('#141010', ell(0.66, 0.92, 0.12, 0.02) * 0.6)
    base = 0.86 if ICON else 0.80
    derrick(cv, 0.50, base, 0.68 if ICON else 0.62, 0.30 if ICON else 0.24)
    S(cv, rect(0.50, base - 0.44, 0.74, base - 0.42), '#7a5a3a', bv=0.003, gl=0.2, sh=0.3)
    thin(cv, line([(0.70, base - 0.42), (0.70, base - 0.37)], mw(0.006, 0.002)), '#2a2420', sh=0)
    kero_lamp(cv, 0.70, base - 0.32, 0.07 if ICON else 0.05)
    if ICON:
        barrel(cv, 0.18, 0.94, 0.12, 0.15, col='#5a3e24')
        S(cv, union(rect(0.78, 0.86, 0.88, 0.94), ell(0.83, 0.86, 0.05, 0.012)), '#7a5a3a', bv=0.006, gl=0.3, sh=0.3)
        D(cv, ell(0.83, 0.862, 0.042, 0.009), '#0e0a08')


def motorwagen(cv, cx, base, L, d=1):
    P = lambda a, b: (cx + d * a * L, base - b * L)
    rr, rf = 0.21 * L, 0.13 * L
    rear, front = P(-0.20, 0.21), P(0.36, 0.13)
    wheel(cv, rear[0] + d * L * 0.03, rear[1] - L * 0.015, rr, col='#3a2a1a', spokes=12, tyre='#141414', hub='#8a8070')
    thin(cv, line([P(0.36, 0.13), P(0.32, 0.38), P(0.18, 0.40), P(-0.04, 0.36), P(-0.20, 0.24)], L * 0.022), '#1a1a1e', sh=0.3)
    S(cv, R4(*P(-0.44, 0.42), *P(-0.22, 0.24)), vgrad('#3a3a3e', '#141416', base - 0.42 * L, base - 0.24 * L), bv=0.006, gl=0.5, sh=0.3)
    S(cv, R4(*P(-0.40, 0.46), *P(-0.30, 0.42)), BRASS, bv=0.004, gl=0.8, sh=0.2)
    fw = P(-0.34, 0.22)
    S(cv, ell(fw[0], fw[1], 0.13 * L, 0.03 * L), '#2a2a2e', bv=0.006, gl=0.6, sh=0.3)
    D(cv, ell(fw[0], fw[1] - 0.008 * L, 0.11 * L, 0.018 * L), '#8a8a90')
    thin(cv, line([P(-0.30, 0.30), P(-0.20, 0.21)], L * 0.012), '#5a5a60', sh=0.1)
    S(cv, R4(*P(-0.34, 0.50), *P(0.04, 0.44)), vgrad('#3a2a22', '#141010', base - 0.5 * L, base - 0.44 * L), bv=0.008, gl=0.5, sh=0.35)
    S(cv, R4(*P(-0.34, 0.66), *P(-0.29, 0.44)), '#2a1e18', bv=0.006, gl=0.4, sh=0.3)
    thin(cv, line([P(0.08, 0.44), P(0.12, 0.64)], L * 0.016), '#1a1a1e', sh=0.2)
    thin(cv, line([P(0.08, 0.64), P(0.16, 0.64)], L * 0.016), '#1a1a1e', sh=0.1)
    wheel(cv, rear[0], rear[1], rr, col='#4a3422', spokes=12, tyre='#141414', hub=BRASS)
    wheel(cv, front[0], front[1], rf, col='#4a3422', spokes=10, tyre='#141414', hub=BRASS)
    return P


def _benz_scene(cv):
    rng = cv.rng
    for (y, c) in ((0.48, '#8aa058'), (0.56, '#7a9a48')):
        K.hills(cv, y, c, 0.05)
    for k in range(9):
        y0 = 0.50 + k * 0.016
        r = 0.004 + 0.0012 * k
        S(cv, ells([(x, y0 + 0.012 * math.sin(x * 4 + 1.0), r * 1.3, r) for x in np.arange(XL + 0.01 * (k % 2), XR, r * 3.2)]), '#3e6a26', bv=0.002, gl=0.3, sh=0.15, ol=0.3)
    for (x, w, h) in ((-0.20, 0.10, 0.08), (-0.08, 0.09, 0.10), (1.02, 0.10, 0.09), (1.14, 0.09, 0.08)):
        house(cv, x, 0.62, w, h, wall='#f2e8d4', roof='gable', roofc='#a84a2e', courses='timber', windows='rows', door=False)
    house(cv, 0.86, 0.66, 0.16, 0.16, wall='#f2e8d4', roof='gable', roofc='#a84a2e', courses='timber', windows='rows', door=True)
    sign(cv, 0.97, 0.58, 0.035, mortar, plate='#f4ecd8', d=-1)
    road = poly([(XL, 0.94), (0.10, 0.80), (0.60, 0.70), (XR, 0.64), (XR, 0.70), (0.62, 0.78), (0.14, 0.92), (XL, 1.04)])
    cv.over(vgrad('#e0cc9a', '#c8b07a', 0.64, 1.0), road)


@wonder(ERA, 'country', tod='noon', horizon=0.60, ground='#a8b04a', people='none', clouds=0.2)
def hz_bertha_benz_drive(cv):
    if ICON:
        K.hills(cv, 0.62, '#6a8a3a', 0.04)
        for k in range(5):
            cv.over('#3a6a2a', lines([((x, 0.64 + k * 0.03), (x + 0.01, 0.64 + k * 0.03)) for x in np.arange(-0.02, 1.02, 0.03)], mw(0.012, 0.004)) * 0.7)
        cv.over(vgrad('#e8d4a0', '#c8ae78', 0.76, 1.0), poly([(-0.05, 0.98), (0.30, 0.80), (1.05, 0.78), (1.05, 1.02), (-0.05, 1.02)]))
        cx, base, L = 0.60, 0.90, 0.64
    else:
        _benz_scene(cv)
        cx, base, L = 0.52, 0.86, 0.46
    P = motorwagen(cv, cx, base, L, d=1)
    sx, sy = P(-0.14, 0.50)
    s = L * 0.62
    W = figure(cv, sx, sy + 0.32 * s, s, d=1, pose='sit', coat='#2a2234', robe='#2a2234', skin=SKINS[0], hat='bonnet' if not ICON else 'bun', hatc='#3a2a3a')
    hx, hy = W['a1'][1]
    thin(cv, line([(hx, hy), P(0.12, 0.62)], L * 0.012), '#2a2234', sh=0)
    boys = ((-0.58, 0.55),) if ICON else ((-0.58, 0.55), (-0.80, 0.50))
    for i, (a, sc) in enumerate(boys):
        figure(cv, cx + a * L, base, L * sc, d=1, pose='work', coat=('#6a4a2a', '#3a4a6a')[i], legs='#3a3028', skin=SKINS[1], hat='hair', hatc=('#8a5a2a', '#4a3020')[i])
    cv.over('#e8d8b0', blur(ell(cx - L * 0.6, base - 0.02, L * 0.25, 0.03), 0.02) * 0.5)


def gertie(cv, cx, base, s, d=1, pose='bow', ink='#141414', paper='#fbf6ea'):
    Q = lambda a, b: (cx + d * a * s, base - b * s)
    far = union(RR(*Q(0.14, 0.36), *Q(0.24, 0.0), s * 0.04), RR(*Q(-0.26, 0.36), *Q(-0.16, 0.0), s * 0.04))
    near = union(RR(*Q(0.20, 0.38), *Q(0.31, -0.02), s * 0.04), RR(*Q(-0.20, 0.38), *Q(-0.09, -0.02), s * 0.04))
    body = ell(*Q(0.0, 0.44), s * 0.33, s * 0.22)
    tail = union(*[ell(*Q(-0.30 - 0.40 * t, 0.42 - 0.34 * t ** 1.3), s * (0.13 - 0.11 * t), s * (0.10 - 0.08 * t)) for t in np.linspace(0, 1, 14)])
    if pose == 'bow':
        neck_pts = bez3(Q(0.24, 0.52), Q(0.40, 0.72), Q(0.48, 0.86), Q(0.62, 0.84), 18)
    else:
        neck_pts = bez3(Q(0.22, 0.56), Q(0.30, 0.90), Q(0.38, 1.10), Q(0.56, 1.18), 18)
    neck = union(*[ell(x, y, s * (0.11 - 0.05 * i / 17), s * (0.11 - 0.05 * i / 17)) for i, (x, y) in enumerate(neck_pts)])
    hx, hy = neck_pts[-1]
    head = ell(hx + d * s * 0.06, hy + s * 0.01, s * 0.11, s * 0.07)
    main = union(body, tail, neck, head, near)
    ang = d * 14 if pose != 'bow' else 0
    if ang:
        pv = Q(-0.15, 0.0)
        far, main = rot(far, ang, *pv), rot(main, ang, *pv)
    w = s * mw(0.032, 0.022)
    cv.over(ink, grow(far, w))
    cv.over('#e4dccc', far)
    cv.over(ink, grow(main, w))
    cv.over(paper, main)
    lw = mw(0.008, 0.003)
    det = union(line([Q(-0.26, 0.30), Q(0.0, 0.24), Q(0.24, 0.30)], lw), line([Q(0.20, 0.36), Q(0.22, 0.30)], lw), line([Q(-0.20, 0.36), Q(-0.18, 0.28)], lw))
    if ang:
        det = rot(det, ang, *Q(-0.15, 0.0))
    cv.over(ink, det * 0.8)
    ex, ey = hx + d * s * 0.09, hy - s * 0.01
    cv.over(ink, line([(hx + d * s * 0.10, hy + s * 0.035), (hx + d * s * 0.14, hy + s * 0.03), (hx + d * s * 0.16, hy + s * 0.015)], mw(0.007, 0.0025)))
    if ang:
        pvx, pvy = Q(-0.15, 0.0)
        a = math.radians(ang)
        dx_, dy_ = ex - pvx, ey - pvy
        ex, ey = pvx + dx_ * math.cos(a) + dy_ * math.sin(a), pvy - dx_ * math.sin(a) + dy_ * math.cos(a)
    cv.over(ink, ell(ex, ey, s * 0.018))


def curtains(cv, x0, x1, top, bot, col='#a8141e', side=1):
    m = rect(x0, top, x1, bot)
    cv.over(col, m)
    n = max(3, int((x1 - x0) / 0.035))
    for i in range(n):
        xa = x0 + (x1 - x0) * i / n
        cv.over(darken(col, 0.45), blur(rect(xa, top, xa + (x1 - x0) / n * 0.35, bot), 0.006) * m * 0.7)
        cv.add('#ff8a8a', blur(rect(xa + (x1 - x0) / n * 0.55, top, xa + (x1 - x0) / n * 0.7, bot), 0.006) * m * 0.25)


def _gertie_splash(cv):
    pass


@wonder(ERA, 'interior', people='none', splash=None)
def hz_gertie_the_dinosaur(cv):
    cv.fill(vgrad('#2a0e10', '#120608', 0.0, 1.0))
    if ICON:
        sx0, sy0, sx1, sy1 = 0.16, 0.16, 0.84, 0.86
    else:
        sx0, sy0, sx1, sy1 = 0.08, 0.10, 0.92, 0.64
    scr = rect(sx0, sy0, sx1, sy1)
    cv.over('#f6f0e2', scr)
    cv.mul(scr * (1 - blur(rect(sx0 + 0.04, sy0 + 0.04, sx1 - 0.04, sy1 - 0.04), 0.05)), 0.15)
    INK = '#161412'
    ly = sy1 - (sy1 - sy0) * 0.22
    cv.over(INK, lines([((sx0 + 0.02, ly), (sx1 - 0.02, ly))] + [((x, ly + 0.025 + 0.02 * k), (x + 0.05 + 0.02 * k, ly + 0.025 + 0.02 * k))
                                                                 for k in range(3) for x in np.arange(sx0 + 0.04 + 0.03 * k, sx1 - 0.08, 0.14)], mw(0.007, 0.0025)) * scr * 0.8)
    for (x, y, r) in ((sx1 - 0.12, ly - 0.02, 0.06), (sx1 - 0.04, ly - 0.05, 0.07), (sx0 + 0.06, ly - 0.03, 0.05)):
        rk = blobm(x, y, r, r * 0.7, cv.rng, 0.3, 7)
        cv.over(INK, grow(rk, 0.006) * scr)
        cv.over('#f6f0e2', rk * scr)
    if ICON:
        gertie(cv, 0.46, ly + 0.01, 0.40, d=1, pose='bow')
    else:
        gertie(cv, 0.40, ly + 0.01, 0.30, d=1, pose='rear')
    S(cv, rect(XL, 0.0, XR, sy0 - 0.005 if ICON else 0.07), vgrad('#c8141e', '#7a0a10', 0.0, 0.1), bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(XL, (sy0 - 0.03) if ICON else 0.05, XR, (sy0 - 0.012) if ICON else 0.065), GOLD)
    cl = (0.0, sx0 + 0.02) if ICON else (XL, sx0 + 0.02)
    cr = (sx1 - 0.02, 1.0) if ICON else (sx1 - 0.02, XR)
    for (a, b) in (cl, cr):
        m = poly([(a, 0.0), (b, 0.0), (b - 0.01 if a < 0.5 else b, 1.02), (a, 1.02)])
        curtains(cv, a, b, 0.0, 1.02)
        cv.mul(m * 0.0, 0.0)
    for (x, y) in (((sx0 + 0.02, 0.62), (sx1 - 0.02, 0.62)) if ICON else ((sx0 - 0.03, 0.48), (sx1 + 0.03, 0.48))):
        S(cv, ell(x, y, 0.025, 0.035), GOLD, bv=0.006, gl=0.8, sh=0.3)
    if ICON:
        return
    stage = band(0.64, 0.76)
    cv.over(vgrad('#6a4424', '#3a2414', 0.64, 0.76), stage)
    cv.glow(rect(XL, 0.75, XR, 0.77), '#ffd890', 0.03, 0.6)
    figure(cv, 0.98, 0.74, 0.30, d=-1, pose='point', coat='#1a1a1e', legs='#1e1e22', skin=SKINS[0], hat='hair', hatc='#2a1e14')
    P_ = dict(MORE_POSES['point'])
    thin(cv, line([(0.98 - 0.32 * 0.30, 0.74 - 0.84 * 0.30), (0.84, 0.40)], mw(0.006, 0.002)), '#3a2a1a', sh=0)
    busts(cv, list(np.arange(XL, XR, 0.07)), 0.90, 0.10, COATS + ('#5a2a3a', '#2a3a5a'), hats=('boater', 'feather', 'bowler', 'boater', 'hair', 'feather'),
          hatcs={'boater': '#e8d8a0', 'feather': '#5a2a4a'}, dim=0.25)
    busts(cv, list(np.arange(XL + 0.04, XR, 0.10)), 1.05, 0.14, COATS, hats=('boater', 'feather', 'bowler', 'top'), hatcs={'boater': '#e8d8a0', 'feather': '#3a2a5a'}, dim=0.4)


def _kapital_splash(cv):
    rng = cv.rng
    win = rect(0.86, 0.10, 1.18, 0.56)

    def view(c):
        c.over(vgrad('#c8a07a', '#e8c89a', 0.10, 0.56), win)
        for (x, w, h) in ((0.90, 0.04, 0.26), (1.00, 0.03, 0.30), (1.10, 0.035, 0.22)):
            c.over('#5a4a44', rect(x, 0.56 - h, x + w, 0.56))
            smoke(c, x + w / 2, 0.56 - h - 0.02, 0.04, n=5, col='#7a6a64', a=0.6, drift=(0.03, -0.02))
        c.over('#6a5a54', rect(0.86, 0.48, 1.18, 0.56))
    window_view(cv, win, view, frame='#3a2418', bars=[((1.02, 0.10), (1.02, 0.56)), ((0.86, 0.33), (1.18, 0.33))])
    S(cv, rect(XL, 0.08, 0.06, 0.70), '#4a2e1a', bv=0.006, gl=0.2, sh=0.3)
    cols = ('#7a2a22', '#2a3a5a', '#5a4a2a', '#3a4a3a', '#6a3a2a')
    for y in (0.10, 0.30, 0.50):
        x = XL + 0.01
        while x < 0.05:
            w = 0.014 + 0.01 * rng.random()
            S(cv, rect(x, y + 0.17 - 0.12 - 0.04 * rng.random(), min(x + w, 0.05), y + 0.17), cols[int(rng.integers(5))], bv=0.003, gl=0.3, sh=0.1, ol=0.35)
            x += w + 0.002
    # the chair, the writer bent over the desk, the desk heaped with books and papers
    S(cv, rect(0.17, 0.40, 0.20, 0.72), '#4a2a18', bv=0.003, sh=0.3)
    S(cv, rect(0.15, 0.70, 0.36, 0.735), '#5a3420', bv=0.004, gl=0.3, sh=0.3)
    for x in (0.17, 0.34):
        S(cv, rect(x - 0.01, 0.735, x + 0.01, 0.92), '#4a2a18', bv=0.003, sh=0.3)
    pose = dict(MORE_POSES['sit'])
    pose.update(h=(0.20, 0.68), n=(0.13, 0.60), a1=[(0.26, 0.50), (0.38, 0.47)], a2=[(0.22, 0.50), (0.34, 0.45)])
    P = figure(cv, 0.24, 0.70 + 0.32 * 0.42, 0.42, d=1, pose=pose, coat='#26242a', legs='#2a2a2e', skin=SKINS[1], hat='hair', hatc='#4a4440')
    hx, hy = P['h']
    S(cv, ell(hx + 0.02, hy + 0.035, 0.032, 0.042), '#5a5650', bv=0.006, gl=0.2, sh=0.1, ol=0.4)
    table(cv, 0.38, 0.88, 0.66, 0.30, top='#5a3420')
    for (x, y, w, h, c) in ((0.40, 0.62, 0.12, 0.05, '#2a3a5a'), (0.41, 0.57, 0.10, 0.05, '#5a4a2a'), (0.42, 0.53, 0.08, 0.04, '#6a2a22'),
                            (0.76, 0.62, 0.10, 0.06, '#3a2a1a'), (0.77, 0.56, 0.09, 0.06, '#6a2a22'), (0.79, 0.51, 0.07, 0.05, '#2a4a3a')):
        S(cv, rect(x, y, x + w, y + h), c, bv=0.004, gl=0.3, sh=0.35)
    manuscript(cv, 0.60, 0.62, 0.20, 0.06, 5, rng)
    S(cv, rot(rect(0.50, 0.60, 0.64, 0.66), 6, 0.57, 0.63), '#ece4d0', bv=0.003, gl=0.1, sh=0.3)
    cv.over('#4a4a4a', rot(lines([((0.51, y), (0.63, y)) for y in (0.615, 0.63, 0.645)], 0.002), 6, 0.57, 0.63) * 0.5)
    kero_lamp(cv, 0.66, 0.55, 0.07)
    S(cv, rect(-0.20, 0.70, -0.02, 0.74), '#5a3420', bv=0.004, gl=0.3, sh=0.3)
    for x in (-0.18, -0.04):
        S(cv, rect(x - 0.01, 0.74, x + 0.01, 0.94), '#4a2a18', bv=0.003, sh=0.3)
    S(cv, rect(-0.19, 0.48, -0.17, 0.72), '#4a2a18', bv=0.003, sh=0.3)
    for i in range(4):
        tome3(cv, -0.11, 0.66 - i * 0.035, 0.13, 0.05, 0.02, cover='#8a1e1e', sk=0.02, emboss=False)
    thin(cv, lines([((-0.11, 0.54), (-0.11, 0.70)), ((-0.18, 0.60), (-0.04, 0.60))], mw(0.006, 0.002)), '#c8a878', sh=0)
    for (x, a) in ((0.92, 10), (1.10, -14)):
        S(cv, rot(rect(x - 0.08, 0.90, x + 0.08, 0.96), a, x, 0.93), '#e8e0cc', bv=0.003, gl=0.1, sh=0.3)
    lightpool(cv, 0.66, 0.55, 0.6, '#ffd890', 0.3)


@wonder(ERA, 'interior', people='none', splash=_kapital_splash)
def hz_das_kapital(cv):
    cv.fill(vgrad('#3a2a1e', '#1a120c', 0.0, 1.0))
    if not ICON:
        cv.over(vgrad('#3a3a30', '#2a2418', 0.0, 0.66), band(-1, 0.66))
        cv.over(vgrad('#4a3020', '#2a1a10', 0.66, 1.0), band(0.66, 1.02))
        return
    lightpool(cv, 0.80, 0.28, 0.9, '#ffd890', 0.45)
    S(cv, rect(XL, 0.62, XR, 1.02), vgrad('#5a3a22', '#2a1a0e', 0.62, 1.0), bv=0.006, gl=0.2, sh=0.0)
    manuscript(cv, 0.50, 0.74, 0.74, 0.30, 7, cv.rng)
    tome3(cv, 0.47, 0.52, 0.52, 0.26, 0.10, cover='#8a1a1a', sk=0.08)
    kero_lamp(cv, 0.84, 0.30, 0.10)


def observatory(cv, cx, base, s, rime=True):
    GR = '#8a8e92'
    hut = rect(cx - 0.44 * s, base - 0.20 * s, cx + 0.22 * s, base)
    S(cv, hut, vgrad(lighten(GR, 0.12), darken(GR, 0.25), base - 0.2 * s, base), bv=0.008, gl=0.2, sh=0.4)
    cv.over(darken(GR, 0.4), lines([((cx - 0.44 * s, base - 0.2 * s * f), (cx + 0.22 * s, base - 0.2 * s * f)) for f in (0.3, 0.6)] +
                                   [((cx - 0.44 * s + 0.07 * s * i + 0.03 * s * (i % 2), base - 0.2 * s), (cx - 0.44 * s + 0.07 * s * i + 0.03 * s * (i % 2), base)) for i in range(10)], mw(0.006, 0.002)) * hut * 0.45)
    S(cv, poly([(cx - 0.47 * s, base - 0.19 * s), (cx - 0.40 * s, base - 0.27 * s), (cx + 0.20 * s, base - 0.27 * s), (cx + 0.25 * s, base - 0.19 * s)]), vgrad('#f4f8fc', '#b8c4cc', base - 0.27 * s, base - 0.19 * s), bv=0.006, gl=0.4, sh=0.3)
    T = rect(cx + 0.14 * s, base - 0.46 * s, cx + 0.36 * s, base)
    S(cv, T, hgrad(lighten(GR, 0.15), darken(GR, 0.3), cx + 0.14 * s, cx + 0.36 * s), bv=0.008, gl=0.2, sh=0.4)
    cv.over(darken(GR, 0.4), lines([((cx + 0.14 * s, base - 0.46 * s + 0.07 * s * k), (cx + 0.36 * s, base - 0.46 * s + 0.07 * s * k)) for k in range(1, 7)], mw(0.006, 0.002)) * T * 0.45)
    S(cv, rect(cx + 0.12 * s, base - 0.49 * s, cx + 0.38 * s, base - 0.45 * s), '#e8eef2', bv=0.004, gl=0.4, sh=0.3)
    thin(cv, lines([((cx + 0.14 * s + 0.044 * s * k, base - 0.49 * s), (cx + 0.14 * s + 0.044 * s * k, base - 0.55 * s)) for k in range(6)] +
                   [((cx + 0.13 * s, base - 0.55 * s), (cx + 0.37 * s, base - 0.55 * s))], mw(0.006, 0.002)), '#3a3e44', sh=0.1)
    D(cv, union(*[rect(cx + x * s, base - 0.14 * s, cx + (x + 0.05) * s, base - 0.07 * s) for x in (-0.36, -0.22, -0.08)]), '#2a3440', depth=-1)
    D(cv, rect(cx + 0.22 * s, base - 0.34 * s, cx + 0.28 * s, base - 0.25 * s), '#2a3440', depth=-1)
    if rime:
        feath = Z()
        for (x, y) in [(cx - 0.44 * s, base - 0.2 * s + 0.04 * s * k) for k in range(5)] + [(cx + 0.14 * s, base - 0.46 * s + 0.05 * s * k) for k in range(5)]:
            feath = union(feath, poly([(x + 0.01 * s, y - 0.012 * s), (x - 0.06 * s, y), (x + 0.01 * s, y + 0.012 * s)]))
        S(cv, feath, '#f4fafe', bv=0.003, gl=0.5, sh=0.2, ol=0.3)


def _nevis_splash(cv):
    S(cv, union(rect(0.98, 0.70, 1.10, 0.78), poly([(0.97, 0.70), (1.04, 0.66), (1.11, 0.70)])), '#f4f4f0', bv=0.004, gl=0.4, sh=0.35)
    cv.over('#9aa0a8', lines([((0.99, 0.72 + 0.012 * k), (1.09, 0.72 + 0.012 * k)) for k in range(5)], 0.002) * 0.6)
    for x in (0.99, 1.09):
        thin(cv, line([(x, 0.78), (x, 0.86)], 0.005), '#4a4e56')
    figure(cv, 0.92, 0.88, 0.22, d=1, pose='hold', coat='#d8b034', legs='#c8a02a', skin=SKINS[0], hat='kepi', hatc='#c8a02a')
    for k in range(5):
        y = 0.16 + 0.12 * k
        cv.over('#ffffff', blur(poly([(XL, y), (XR, y - 0.06), (XR, y - 0.02), (XL, y + 0.03)]), 0.03) * 0.25)


@wonder(ERA, 'mountain', tod='day', horizon=0.60, people='none', clouds=0.0, splash=_nevis_splash)
def hz_ben_nevis_observatory(cv):
    rng = cv.rng
    cv.over(vgrad('#2e5a98', '#a8c0d8', 0.0, 0.60), band(-1, 0.62))
    if not ICON:
        cv.over('#3a6a9a', poly([(-0.24, 0.70), (0.10, 0.68), (0.20, 0.72), (-0.24, 0.74)]))
        for x in np.arange(-0.12, 0.10, 0.02):
            cv.over('#e8e0d0', rect(x, 0.69 + 0.01 * math.sin(x * 50), x + 0.008, 0.70 + 0.01 * math.sin(x * 50)))
    else:
        cv.over('#3a6a9a', poly([(0.04, 0.64), (0.30, 0.63), (0.32, 0.66), (0.04, 0.67)]))
    x = XL
    while x < XR:
        r = 0.05 + 0.06 * rng.random()
        y = 0.56 + 0.06 * rng.random()
        if ICON and 0.02 < x < 0.34 and abs(y - 0.6) < 0.05:
            x += r
            continue
        if not ICON and -0.26 < x < 0.24:
            y += 0.06
        S(cv, ell(x, y, r * 1.3, r * 0.7), vgrad('#ffffff', '#c8d0d8', y - r, y + r), bv=r * 0.4, gl=0.3, sh=0.1, ol=0.25)
        x += r * 1.2
    base = 0.72 if ICON else 0.70
    summit = poly([(XL, 1.02), (XL, base + 0.22), (0.10, base + 0.06), (0.50, base - 0.01), (0.92, base + 0.05), (XR, base + 0.20), (XR, 1.02)])
    S(cv, summit, vgrad('#8a8a86', '#4a4a48', base, 1.0), bv=0.01, gl=0.2, sh=0.4)
    tex(cv, summit, 0.35, 24)
    rocks(cv, [(0.12, 0.90, 0.06), (0.30, 0.94, 0.05), (0.76, 0.92, 0.06), (0.92, 0.86, 0.05), (0.56, 0.98, 0.05)], col='#7a7a76')
    cv.over('#f4f8fa', union(*[blobm(x_, y_, 0.04, 0.012, rng, 0.3, 7) for (x_, y_) in ((0.22, 0.84), (0.66, 0.82), (0.40, 0.90), (0.86, 0.80))]) * 0.9)
    observatory(cv, 0.50, base + 0.02, 0.74 if ICON else 0.62)
    if ICON:
        cv.over('#ffffff', blur(poly([(0.0, 0.48), (1.0, 0.40), (1.0, 0.43), (0.0, 0.52)]), 0.03) * 0.3)


def lectern(cv, cx, base, s, wood='#6a3a1e', cover='#8a8e92'):
    S(cv, rect(cx - s * 0.05, base - s * 0.62, cx + s * 0.05, base), hgrad(lighten(wood, 0.15), darken(wood, 0.3), cx - s * 0.05, cx + s * 0.05), bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(cx - s * 0.22, base - s * 0.05, cx + s * 0.22, base), wood, bv=0.006, gl=0.3, sh=0.35)
    S(cv, poly([(cx - s * 0.42, base - s * 0.60), (cx + s * 0.42, base - s * 0.60), (cx + s * 0.36, base - s * 0.86), (cx - s * 0.36, base - s * 0.86)]), wood, bv=0.008, gl=0.4, sh=0.4)
    S(cv, poly([(cx - s * 0.40, base - s * 0.64), (cx + s * 0.40, base - s * 0.64), (cx + s * 0.34, base - s * 0.86), (cx - s * 0.34, base - s * 0.86)]), cover, bv=0.006, gl=0.3, sh=0.3)
    for k in (-1, 1):
        pg = poly([(cx, base - s * 0.66), (cx + k * s * 0.38, base - s * 0.67), (cx + k * s * 0.32, base - s * 0.90), (cx, base - s * 0.88)])
        S(cv, pg, vgrad('#fbf6ea', '#dcd4c0', base - s * 0.9, base - s * 0.66), bv=0.006, gl=0.2, sh=0.1, ol=0.4)
        cv.over('#4a4a4a', lines([((cx + k * s * 0.05, base - s * (0.70 + 0.03 * i)), (cx + k * s * (0.34 - 0.008 * i), base - s * (0.70 + 0.03 * i))) for i in range(6)], mw(0.005, 0.0018)) * pg * 0.55)
    cv.over('#8a8478', line([(cx, base - s * 0.66), (cx, base - s * 0.88)], mw(0.006, 0.002)))


def panelled(cv, x0, x1, y0, y1, wood='#5a2a18'):
    m = rect(x0, y0, x1, y1)
    cv.over(vgrad(lighten(wood, 0.08), darken(wood, 0.15), y0, y1), m)
    for x in np.arange(x0 + 0.02, x1 - 0.08, 0.12):
        for (a, b) in ((y0 + 0.03, y0 + (y1 - y0) * 0.55), (y0 + (y1 - y0) * 0.6, y1 - 0.03)):
            D(cv, rect(x, a, x + 0.10, b), lighten(wood, 0.06), depth=-0.6)


def _bea_splash(cv):
    rng = cv.rng
    T = 6.0
    room(cv, (0.20, 0.10, 0.80, 0.56), (0.5, 0.40), vgrad('#6a3420', '#3a1a0e', 0.0, 0.6), vgrad('#3a2414', '#1e140a', 0.56, 1.0))
    panelled(cv, 0.20, 0.80, 0.30, 0.56)
    for x in (0.26, 0.56):
        win = rect(x, 0.12, x + 0.18, 0.30)

        def street(c, x=x):
            c.over(vgrad('#8a949c', '#b8c0c4', 0.12, 0.30), win)
            c.over('#5a6066', rect(x - 0.02, 0.24, x + 0.22, 0.30))
            c.over('#7a2a22', rect(x + 0.03, 0.215, x + 0.13, 0.27))
            c.over('#2a2a2a', ells([(x + 0.05, 0.275, 0.012, 0.012), (x + 0.11, 0.275, 0.012, 0.012)]))
            c.add('#ffffff', lines([((xx, 0.12), (xx - 0.02, 0.30)) for xx in np.arange(x, x + 0.22, 0.015)], 0.0015) * win * 0.4)
        window_view(cv, win, street, frame='#3a2014', bars=[((x + 0.09, 0.12), (x + 0.09, 0.30))])
    tb = poly([(0.36, 0.58), (0.64, 0.58), (0.98, 1.02), (0.02, 1.02)])
    S(cv, tb, vgrad('#3a7a4a', '#1e5030', 0.58, 1.0), bv=0.01, gl=0.2, sh=0.4)
    for (y, s) in ((0.64, 0.16), (0.74, 0.22), (0.88, 0.30)):
        f = (y - 0.58) / 0.44
        xl, xr = 0.36 - 0.34 * f, 0.64 + 0.34 * f
        for (x, d) in ((xl - s * 0.12, 1), (xr + s * 0.12, -1)):
            P = figure(cv, x, y + s * 0.42, s, d=d, pose='sit', coat=COATS[int(rng.integers(len(COATS)))], legs='#2a2a2e', skin=SKINS[int(rng.integers(3))], hat='hair', hatc=('#3a2a1a', '#8a8070', '#2a1e14')[int(rng.integers(3))])
            hx, hy = P['h']
            S(cv, ell(hx + d * s * 0.02, hy + s * 0.06, s * 0.05, s * 0.06), ('#5a4a3a', '#8a8478', '#3a2a1a')[int(rng.integers(3))], bv=0.004, gl=0.2, sh=0.1, ol=0.4)
        for x in (xl + 0.03 + 0.02 * f, xr - 0.06 - 0.02 * f):
            S(cv, rect(x, y - 0.012, x + 0.04 + 0.04 * f, y + 0.004), '#efe8d8', bv=0.002, gl=0.1, sh=0.3, ol=0.35)
    figure(cv, 0.50, 0.60, 0.16, d=1, pose='hold', coat='#1e1e22', legs='#1e1e22', skin=SKINS[1], hat='hair', hatc='#8a8070')
    S(cv, rect(0.53, 0.475, 0.56, 0.49), '#5a3a1a', bv=0.002, gl=0.4, sh=0.2)
    S(cv, rect(0.98, 0.30, 1.20, 0.56), '#f4f0e4', bv=0.006, gl=0.2, sh=0.4)
    cv.over('#2a2a2a', line([(1.00, 0.54), (1.00, 0.32)], 0.003))
    cv.over('#2a2a2a', line([(1.00, 0.54), (1.18, 0.54)], 0.003))
    cv.over('#a8282a', line([(1.01, 0.50), (1.05, 0.44), (1.09, 0.47), (1.13, 0.38), (1.17, 0.36)], 0.004))
    cv.over('#2a4a8a', line([(1.01, 0.42), (1.05, 0.45), (1.09, 0.41), (1.13, 0.46), (1.17, 0.44)], 0.004))
    for x in (1.00, 1.18):
        thin(cv, line([(x, 0.56), (x + (x - 1.09) * 0.3, 0.80)], 0.006), '#5a3a1e')


@wonder(ERA, 'interior', national=True, people='none', splash=None)
def hz_british_economic_association(cv):
    if not ICON:
        _bea_splash(cv)
        return
    cv.fill('#4a2414')
    panelled(cv, XL, XR, 0.0, 0.80)
    win = rect(0.10, 0.06, 0.40, 0.56)

    def rain(c):
        c.over(vgrad('#8a949c', '#c8ccd0', 0.06, 0.56), win)
        c.add('#ffffff', lines([((xx, 0.06), (xx - 0.04, 0.56)) for xx in np.arange(0.10, 0.46, 0.025)], mw(0.004, 0.0015)) * win * 0.4)
        c.over('#6a7078', rect(0.10, 0.46, 0.40, 0.56))
    window_view(cv, win, rain, frame='#2a140a', bars=[((0.25, 0.06), (0.25, 0.56)), ((0.10, 0.31), (0.40, 0.31))])
    lightpool(cv, 0.28, 0.40, 0.6, '#d8e0e8', 0.2)
    lectern(cv, 0.58, 0.86, 0.66, cover='#7a7e84')
    S(cv, rect(XL, 0.84, XR, 1.02), vgrad('#3a8a52', '#1e5030', 0.84, 1.0), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(XL, 0.83, XR, 0.86), '#5a2a16', bv=0.004, gl=0.5, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fi', procs=2)
