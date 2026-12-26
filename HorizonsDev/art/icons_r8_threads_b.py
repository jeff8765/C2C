"""Horizons round 8 "Crescendo" - painter "threads_b": four threads of technology, from early history to the far
future: CL "the Lens" (optics), CF "the Flask" (chemistry), CM "the Mine" (mining), CV "the Wing" (flight).

  28 technology emblems  fin(cv, 'azure')  - ONE object of the craft, large, on a calm backdrop (parchment before the
                         Industrial era, a graded field after it, black space for the far future)
  ordinary buildings     'bronze' before the Industrial era, 'steel' from it on (era of the prerequisite technology);
                         space buildings by body: cislunar (+ Solar System) 'steel', Solar-System-only and Sol-wide
                         'violet' (the round-7 convention)
  World Wonders          icon + splash from ONE scene function, fin(cv, 'gold', 'gold')
  National Wonders       the four capstones and the Alkali Inspectorate, icon + splash, fin(cv, 'silver', 'silver')

The icon and the splash of one wonder tell the same subject twice: the icon as one bold object or building (the
author's icon brief), the splash as the historical scene of the splash brief. No letters or digits anywhere (writing
is strokes, a clock or a dial has hands only); people are generic figures, never likenesses.

Render (from HZ\\art; at most two worker processes):
    python icons_r8_threads_b.py [ids]                      -> out\\r8_threads_b_icon_<n>.png   (15 per sheet)
    PAINT_MODE=splash python icons_r8_threads_b.py [ids]    -> out\\r8_threads_b_splash_<n>.png (9 per sheet)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, rmask, hmask, vmask, rim, bez, ribbon, sag, sparkles, head, quad
from icons_r7_tj import man, tiny, seated_upper, writing, writing_quad, quad_map, glint, rr, tex, bricks
from icons_r6_outbound import starfield, milkyway, sunstar, orb, starshade, rotf, rock_field, lump
from icons_r7_tm import field, glass, edge, outline_only, sheen, window
from icons_r4_qa import rp, arcpts, ellp, cr, spoly, sline, steam, drop_m
import kit_scenery as KS
import kit_people as KP

ICON = (MODE == 'icon')
ICONS = {}
SPLASH = []


def reg(splash=False):
    def deco(f):
        ICONS[f.__name__] = f
        if splash:
            SPLASH.append(f.__name__)
        return f
    return deco


# ============================================================== helpers
SK = {'pale': '#efcfb4', 'light': '#e2b48e', 'olive': '#c99a6c', 'tan': '#b07a50', 'brown': '#8c5a38', 'dark': '#5e3a24'}


def mw(icon, other):
    """Mode-dependent value: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def S(cv, m, col, bv=0.02, gl=0.3, sh=0.3, ol=0.55, ow=None, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow or mw(0.012, 0.005), grad=grad)


def D(cv, m, col, ol=0.4, bv=0.0, gl=0.0, ow=None):
    """A detail that sits ON another shape (no drop shadow)."""
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=0, outline=ol, ow=ow or mw(0.008, 0.003))


def P(cv, x, base, s, d, cloth, sk='olive', **kw):
    """Standing person (icons_r7_tj.man) with a named skin tone."""
    return man(cv, x, base, s, d, cloth, SK.get(sk, sk), **kw)


def Q(cv, x, ytop, s, d, cloth, sk='olive', **kw):
    """Upper body of a seated person (head centre at ytop), to be hidden below the waist by a desk or bench."""
    return seated_upper(cv, x, ytop, s, d, cloth, SK.get(sk, sk), **kw)


def hue_rgb(t, s=0.9, v=1.0):
    """Rainbow colour field for t in 0 (red) .. 1 (violet)."""
    h6 = (np.asarray(t, np.float32) * 0.76 % 1.0) * 6.0
    i = np.floor(h6).astype(np.int32) % 6
    f = h6 - np.floor(h6)
    vv = np.full_like(f, v)
    p, q, tt = vv * (1 - s), vv * (1 - s * f), vv * (1 - s * (1 - f))
    r = np.choose(i, [vv, q, p, p, tt, vv])
    g = np.choose(i, [tt, vv, vv, q, p, p])
    b = np.choose(i, [p, p, tt, vv, vv, q])
    return np.stack([r, g, b], -1).astype(np.float32)


def beam(cv, pts, w, col='#ffffff', glow='#fff4d0', gs=0.02, gk=0.7, a=1.0):
    m = line(pts, w)
    cv.glow(m, glow, gs, gk)
    cv.add(col, m * a)
    return m


def laurel(cv, cx, cy, r, a0, a1, col='#d8a838', n=8, lf=0.055, w=None):
    """One laurel branch along the circle (cx, cy, r) from angle a0 to a1 (degrees clockwise from +x, 90 = bottom)."""
    stem = line(arcpts(cx, cy, r, r, a0, a1, 40), w or mw(0.016, 0.006))
    sg = 1 if a1 > a0 else -1
    lv = []
    for k in range(n):
        t = a0 + (a1 - a0) * (k + 0.55) / n
        tr = math.radians(t)
        g = math.radians(t + 90 * sg)
        px, py = cx + r * math.cos(tr), cy + r * math.sin(tr)
        for side in (-1, 1):
            ox = math.cos(tr) * side * lf * 0.6 + math.cos(g) * lf * 0.25
            oy = math.sin(tr) * side * lf * 0.6 + math.sin(g) * lf * 0.25
            lv.append(ellp(px + ox, py + oy, lf, lf * 0.42, ang=t + 90 * sg - side * 32 * sg))
    tip = math.radians(a1)
    lv.append(ellp(cx + r * math.cos(tip), cy + r * math.sin(tip), lf * 0.9, lf * 0.38, ang=a1 + 90 * sg))
    m = union(stem, *lv)
    S(cv, m, col, bv=0.012, gl=0.5, sh=0.35)
    return m


def shield_m(cx, top, w, h):
    hw = w / 2.0
    pts = [(cx - hw, top), (cx + hw, top), (cx + hw, top + h * 0.45)]
    pts += bez((cx + hw, top + h * 0.45), (cx + hw, top + h * 0.86), (cx, top + h), 16)[1:]
    pts += bez((cx, top + h), (cx - hw, top + h * 0.86), (cx - hw, top + h * 0.45), 16)[1:]
    return poly(pts)


def crown(cv, cx, base, w, col='#f0c040', gem='#c0302a'):
    h = w * 0.6
    pts = [(cx - w / 2, base), (cx - w / 2, base - h * 0.78), (cx - w * 0.3, base - h * 0.42), (cx - w * 0.15, base - h * 0.98),
           (cx, base - h * 0.5), (cx + w * 0.15, base - h * 0.98), (cx + w * 0.3, base - h * 0.42), (cx + w / 2, base - h * 0.78),
           (cx + w / 2, base)]
    bl = ells([(cx + dx * w, base - hy * h - w * 0.05, w * 0.07, w * 0.07) for (dx, hy) in ((-0.5, 0.78), (-0.15, 0.98), (0.15, 0.98), (0.5, 0.78))])
    S(cv, union(poly(pts), bl), col, bv=w * 0.06, gl=0.6, sh=0.35)
    D(cv, rect(cx - w / 2, base - h * 0.22, cx + w / 2, base), lighten(col, 0.2), ol=0.3)
    D(cv, ells([(cx + dx * w, base - h * 0.11, w * 0.05, w * 0.05) for dx in (-0.25, 0, 0.25)]), gem, ol=0.3, bv=0.004, gl=0.6)


def planks(cv, y0, col, vx=0.5, vy=0.1, n=30, k=0.3, step=0.07):
    """Wooden floor from y0 down, its boards converging toward the vanishing point (vx, vy)."""
    m = band(y0, 1.02)
    cv.over(vgrad(darken(col, 0.25), lighten(col, 0.06), y0, 1.0), m)
    t = (y0 - vy) / (1.02 - vy)
    segs = [[(vx + (vx + i * step - vx) * t, y0), (vx + i * step, 1.02)] for i in range(-n, n + 1)]
    cv.mul(lines(segs, mw(0.006, 0.0022)) * m, k)
    tex(cv, m, 18, 0.12)


def backs(cv, row):
    """People seen from behind (an audience): row = [(x, y_neck, s, coat, hair)]."""
    for (x, y, s, coat, hair) in row:
        S(cv, ell(x, y + s * 0.55, s * 0.62, s * 0.55) * band(-1, y + s * 0.95), coat, bv=s * 0.25, gl=0.12, sh=0.3, ol=0.5, ow=0.005)
        S(cv, ell(x, y - s * 0.18, s * 0.27, s * 0.31), hair, bv=s * 0.14, gl=0.25, sh=0.1, ol=0.5, ow=0.005)


def lamp(cv, x, base, s, shade='#2f6a3a', light='#ffc878'):
    """Desk lamp with a shade, glowing."""
    cv.add(light, rmask(x, base - s * 0.55, s * 4.0) ** 2 * 0.45)
    S(cv, union(ell(x, base - s * 0.04, s * 0.32, s * 0.08), rect(x - s * 0.04, base - s * 0.62, x + s * 0.04, base)), '#b08a3a', bv=s * 0.05, gl=0.5)
    sh_ = poly([(x - s * 0.36, base - s * 0.5), (x - s * 0.16, base - s * 0.86), (x + s * 0.16, base - s * 0.86), (x + s * 0.36, base - s * 0.5)])
    cv.glow(ell(x, base - s * 0.45, s * 0.3, s * 0.1), light, s * 0.6, 0.9)
    S(cv, sh_, shade, bv=s * 0.08, gl=0.4, sh=0.2)
    cv.add('#fff0c0', ell(x, base - s * 0.48, s * 0.3, s * 0.06) * 0.9)


def spruce(cv, x, base, h, col='#1e3a2a', sh=0.2, ol=0.45):
    """A dark conifer: jagged tiers."""
    w = h * 0.3
    pts = [(x, base - h)]
    n = 5
    for i in range(1, n + 1):
        y = base - h + h * 0.9 * i / n
        pts.append((x + w * i / n, y))
        if i < n:
            pts.append((x + w * i / n * 0.45, y - h * 0.02))
    pts += [(x + w * 0.12, base - h * 0.1), (x + w * 0.12, base), (x - w * 0.12, base), (x - w * 0.12, base - h * 0.1)]
    for i in range(n, 0, -1):
        y = base - h + h * 0.9 * i / n
        if i < n:
            pts.append((x - w * i / n * 0.45, y - h * 0.02))
        pts.append((x - w * i / n, y))
    S(cv, poly(pts), col, bv=h * 0.05, gl=0.1, sh=sh, ol=ol, ow=mw(0.008, 0.003))


def cyl(cv, x0, x1, y0, y1, col, cap=None, k=0.22, ol=0.5, gl=0.4, sh=0.3):
    """Upright cylinder (tank, column, drum) seen slightly from above."""
    w = x1 - x0
    body = union(rect(x0, y0, x1, y1), ell((x0 + x1) / 2, y1, w / 2, w * k / 2))
    S(cv, body, hgrad(lighten(col, 0.3), darken(col, 0.45), x0, x1), bv=w * 0.12, gl=gl, sh=sh, ol=ol, grad=0)
    D(cv, ell((x0 + x1) / 2, y0, w / 2, w * k / 2), cap or lighten(col, 0.2), ol=ol * 0.8, bv=w * 0.05, gl=0.3)
    return body


def tower_door(cv, x, base, w, h, col='#2a1c14'):
    D(cv, union(rect(x - w / 2, base - h + w / 2, x + w / 2, base), ell(x, base - h + w / 2, w / 2)), col, ol=0.4)


def tall_window(cv, x0, y0, x1, y1, lit='#fff4d8', frame='#efe8da', arch=True, glow=0.5):
    window(cv, x0, y0, x1, y1, frame=frame, lit=lit, arch=arch, ol=0.45)
    cv.glow(rect(x0, y0 + (x1 - x0) / 2, x1, y1), lit, 0.05, glow)


def hexpts(cx, cy, r, rot0=30.0, sx=1.0, sy=1.0, ang=0.0):
    out = []
    for i in range(6):
        a = math.radians(rot0 + 60 * i)
        out.append(rp((cx + r * math.cos(a) * sx, cy + r * math.sin(a) * sy), (cx, cy), ang))
    return out


def hexmirror(cv, cx, cy, R, sy=1.0, ang=0.0, col='#e8b84a', gap='#2a2010', rings=2, clip=None):
    """Segmented telescope mirror of hexagons (rings around a central gap), squashed by sy and turned by ang (CW)."""
    hr = R / (rings + 0.6) / math.sqrt(3) * 1.04
    cells = []
    for q in range(-rings, rings + 1):
        for r_ in range(-rings, rings + 1):
            if abs(q + r_) > rings or (q == 0 and r_ == 0):
                continue
            x = hr * math.sqrt(3) * (q + r_ / 2.0)
            y = hr * 1.5 * r_
            px, py = rp((cx + x, cy + y * sy), (cx, cy), ang)
            cells.append(hexpts(px, py, hr * 0.9, 30, 1.0, sy, ang))
    allm = polys(cells)
    if clip is not None:
        allm = allm * clip
    cv.over(gap, polys([hexpts(cx, cy, R * 1.0, 0, 1.0, sy, ang)]) * (clip if clip is not None else 1) * 0.85)
    cv.shape(allm, agrad(lighten(col, 0.35), darken(col, 0.35), 40), bevel=hr * 0.25, gloss=0.6, shadow=0, outline=0.4, ow=mw(0.006, 0.002), grad=0)
    return allm


def truss_m(p0, p1, w, n=8, lw=None):
    """Lattice girder mask from p0 to p1, width w."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1e-6
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    a = [(x0 + (x1 - x0) * i / n + nx, y0 + (y1 - y0) * i / n + ny) for i in range(n + 1)]
    b = [(x0 + (x1 - x0) * i / n - nx, y0 + (y1 - y0) * i / n - ny) for i in range(n + 1)]
    segs = [a, b] + [[a[i], b[i]] for i in range(n + 1)] + [[a[i], b[i + 1]] for i in range(n)]
    return lines(segs, lw or mw(0.012, 0.004))


def robot_arm(cv, pts, w, col='#eef0f2', joint='#3a3e46', lit='#ffd060', hand=True):
    """Jointed arm through pts (base first): white booms, dark joint drums with small lights."""
    for i in range(len(pts) - 1):
        S(cv, line([pts[i], pts[i + 1]], w * (1.0 - 0.12 * i)), col, bv=w * 0.35, gl=0.5, sh=0.35)
    for i, p in enumerate(pts[:-1]):
        S(cv, ell(p[0], p[1], w * (0.85 - 0.08 * i)), joint, bv=w * 0.2, gl=0.5, sh=0.2)
        cv.glow(ell(p[0], p[1], w * 0.18), lit, w * 0.4, 0.8)
        cv.add(lit, ell(p[0], p[1], w * 0.16) * 0.9)
    if hand:
        e = pts[-1]
        S(cv, ell(e[0], e[1], w * 0.6), joint, bv=w * 0.2, gl=0.4, sh=0.2)


# ============================================================== CL - the Lens (optics)
@reg()
def hz_tech_catoptrics():
    cv = Canvas(8001)
    K.parchment(cv, '#2a3c78')
    cv.add('#5a7ad8', rmask(0.55, 0.45, 0.75) ** 2 * 0.25)
    mx, my = 0.53, 0.43
    S(cv, sline([(0.43, 0.60), (0.35, 0.73), (0.25, 0.87)], 0.07), '#9a6624', bv=0.025, gl=0.4)
    S(cv, union(ellp(0.39, 0.665, 0.055, 0.03, ang=-55), ellp(0.30, 0.80, 0.05, 0.028, ang=-55)), '#d8a44a', bv=0.015, gl=0.5, sh=0.15)
    S(cv, ell(0.235, 0.895, 0.045), '#d8a44a', bv=0.02, gl=0.5, sh=0.2)
    S(cv, ellp(mx, my, 0.31, 0.25, ang=-35), agrad('#f6cc6a', '#7a4612', 45), bv=0.03, gl=0.6, sh=0.45, grad=0)
    face = ellp(mx, my, 0.265, 0.21, ang=-35)
    cv.shape(face, rgrad(mx - 0.09, my - 0.08, 0.42, '#fff4d0', '#b07c2c'), bevel=0.015, depth=-0.7, gloss=0.3, shadow=0,
             outline=0.45, ow=mw(0.01, 0.004), grad=0)
    cv.add('#ffffff', blur(ellp(mx - 0.1, my - 0.05, 0.04, 0.11, ang=-35), 0.02) * 0.5)
    hit = (mx - 0.01, my + 0.01)
    beam(cv, [(0.07, 0.05), hit], mw(0.032, 0.012), '#fffbea', '#ffe9a0', 0.03, 0.8, 0.8)
    beam(cv, [hit, (0.98, 0.17)], mw(0.05, 0.02), '#fffbea', '#ffe9a0', 0.035, 0.9, 0.95)
    glint(cv, hit[0], hit[1], 0.12, '#ffffff', 1.0)
    return fin(cv, 'azure')


@reg()
def hz_tech_achromatic_lenses():
    cv = Canvas(8002)
    K.parchment(cv, '#21443d')
    cx, cy, h, a = 0.42, 0.5, 0.31, 0.08
    us = np.linspace(-1, 1, 41)
    lf = [(cx - a * (1 - u * u) - 0.01, cy + h * u) for u in us]
    md = [(cx + a * 0.85 * (1 - u * u) + 0.01, cy + h * u) for u in us]
    xr = cx + a * 0.85 + 0.05
    rt = [(xr, cy + h * u) for u in us]
    crown_l, flint = poly(lf + md[::-1]), poly(md + rt[::-1])
    fx, fy = 0.88, cy
    for y in (cy - 0.21, cy - 0.105, cy, cy + 0.105, cy + 0.21):
        u = (y - cy) / h
        xi = cx - a * (1 - u * u) - 0.01
        m = union(line([(0.05, y), (xi, y)], mw(0.017, 0.006)), line([(xr, y), (fx, fy)], mw(0.017, 0.006)))
        cv.glow(m, '#fff6d8', 0.012, 0.6)
        cv.add('#ffffff', m * 0.9)
    glass(cv, crown_l, '#eef8f2', a=0.6, rim=0.7, ol=0.75, ow=mw(0.014, 0.005))
    glass(cv, flint, '#4cc088', a=0.72, rim=0.6, ol=0.75, ow=mw(0.014, 0.005))
    cv.add('#ffffff', blur(ellp(cx - 0.035, cy - 0.12, 0.012, 0.09), 0.006) * 0.8)
    for (y0, y1) in ((cy - h - 0.075, cy - h + 0.03), (cy + h - 0.03, cy + h + 0.075)):
        S(cv, rrect(cx - 0.12, y0, xr + 0.04, y1, 0.015), agrad('#f6d070', '#8a5a14', 60), bv=0.015, gl=0.6, sh=0.35, grad=0)
    cv.glow(ell(fx, fy, 0.02), '#fff0c0', 0.04, 0.9)
    glint(cv, fx, fy, 0.09, '#ffffff', 1.0)
    return fin(cv, 'azure')


@reg()
def hz_tech_spectroscopy():
    cv = Canvas(8003)
    field(cv, '#3a4656', '#10151c', cy=0.36)
    A, Bl, Br = (0.32, 0.08), (0.14, 0.40), (0.50, 0.40)
    ex, ey = 0.43, 0.29
    bx0, bx1, by0, by1 = 0.10, 0.90, 0.66, 0.86
    beam(cv, [(0.02, 0.33), (0.225, 0.27)], mw(0.04, 0.015), '#ffffff', '#ffffff', 0.02, 0.6)
    ang = np.arctan2(YN - ey, XN - ex)
    a0, a1 = math.atan2(by0 - ey, bx1 - ex), math.atan2(by0 - ey, bx0 - ex)
    t = np.clip((ang - a0) / (a1 - a0), 0, 1)
    fan = poly([(ex - 0.012, ey), (ex + 0.012, ey + 0.006), (bx1 - 0.01, by0 + 0.01), (bx0 + 0.01, by0 + 0.01)])
    cv.add(hue_rgb(1 - t, 0.85, 1.0), fan * vmask(ey - 0.05, by0) * 0.75)
    pr = poly([A, Br, Bl])
    glass(cv, pr, '#dfe8f2', a=0.45, rim=0.9, ol=0.8, ow=mw(0.016, 0.005))
    cv.add('#ffffff', blur(line([(A[0] - 0.02, A[1] + 0.08), (Bl[0] + 0.06, Bl[1] - 0.04)], 0.015), 0.006) * 0.6)
    band_m = rrect(bx0, by0, bx1, by1, 0.012)
    tb = np.clip((XN - bx0) / (bx1 - bx0), 0, 1)
    S(cv, band_m, hue_rgb(tb, 0.9, 1.0), bv=0.01, gl=0.3, sh=0.5, grad=0)
    lns = []
    for (u, w) in ((0.07, 0.012), (0.16, 0.008), (0.30, 0.016), (0.33, 0.007), (0.47, 0.012), (0.58, 0.008), (0.70, 0.014), (0.84, 0.01), (0.92, 0.008)):
        x = bx0 + (bx1 - bx0) * u
        lns.append((x - w / 2, by0, x + w / 2, by1))
    cv.over('#060608', rects(lns) * band_m * 0.92)
    cv.glow(band_m, '#ffffff', 0.03, 0.25)
    return fin(cv, 'azure')


@reg()
def hz_tech_electron_microscopy():
    cv = Canvas(8004)
    field(cv, '#244a74', '#081222', cy=0.36)
    S(cv, rect(0.06, 0.80, 0.94, 0.86), '#9aa6b4', bv=0.01, gl=0.4)
    S(cv, rect(0.10, 0.86, 0.90, 0.97), '#4a525c', bv=0.012, sh=0.2)
    cx = 0.5
    S(cv, rrect(0.31, 0.66, 0.69, 0.81, 0.02), '#30343c', bv=0.02, gl=0.4)
    S(cv, rect(cx - 0.055, 0.15, cx + 0.055, 0.68), hgrad('#c0cad6', '#4a5460', cx - 0.055, cx + 0.055), bv=0.012, gl=0.5, grad=0)
    bm = line([(cx, 0.12), (cx, 0.73)], mw(0.018, 0.006))
    cv.glow(bm, '#5ab0ff', 0.03, 1.0)
    cv.add('#e0f4ff', bm)
    for (y, w) in ((0.25, 0.15), (0.37, 0.17), (0.49, 0.16), (0.60, 0.14)):
        lm = union(rect(cx - w, y - 0.035, cx + w, y + 0.035), ell(cx, y + 0.035, w, 0.018))
        S(cv, lm, hgrad('#4a4e58', '#0c0d10', cx - w, cx + w), bv=0.02, gl=0.6, sh=0.4, grad=0)
        D(cv, ell(cx, y - 0.035, w, 0.018), '#5a606a', ol=0.35, bv=0.006, gl=0.4)
        cv.over('#141820', ell(cx, y - 0.035, 0.05, 0.01))
    S(cv, union(ell(cx, 0.14, 0.09, 0.07) * band(-1, 0.15), rect(cx - 0.09, 0.13, cx + 0.09, 0.17)), '#1a1c22', bv=0.02, gl=0.6)
    S(cv, sline([(cx + 0.05, 0.09), (cx + 0.2, 0.06), (cx + 0.32, 0.12)], mw(0.022, 0.008)), '#202228', bv=0.006, sh=0.2)
    cv.glow(ell(cx, 0.735, 0.05, 0.015), '#6ab8ff', 0.03, 0.9)
    cv.add('#cfeaff', ell(cx, 0.735, 0.04, 0.012) * 0.9)
    return fin(cv, 'azure')


@reg()
def hz_tech_photolithography():
    cv = Canvas(8005)
    field(cv, '#3c2660', '#0c0816', cy=0.25)
    wcx, wcy, wrx, wry = 0.5, 0.72, 0.41, 0.20
    wafer = sub(ell(wcx, wcy, wrx, wry), rect(0, wcy + wry * 0.86, 1, 1.1))
    S(cv, wafer, '#a0aabc', bv=0.015, gl=0.5, sh=0.5)
    irid = hue_rgb(np.clip((XN - 0.1) * 0.9 + (YN - 0.55) * 1.4, 0, 1) * 0.55 + 0.2, 0.7, 1.0)
    cv.over(irid, wafer * 0.38)
    segs = [[(wcx + k * wrx / 6.5, wcy - wry), (wcx + k * wrx / 6.5, wcy + wry)] for k in range(-6, 7)]
    segs += [[(wcx - wrx, wcy + k * wry / 6.5), (wcx + wrx, wcy + k * wry / 6.5)] for k in range(-6, 7)]
    cv.mul(lines(segs, mw(0.007, 0.0025)) * wafer, 0.55)
    cv.add('#ffffff', blur(ellp(wcx - 0.18, wcy - 0.08, 0.14, 0.035, ang=-8), 0.01) * wafer * 0.35)
    # violet light: through the small square mask, shrunk onto the wafer
    mq = [(0.39, 0.30), (0.61, 0.30), (0.64, 0.38), (0.36, 0.38)]
    cone1 = poly([(0.47, -0.02), (0.53, -0.02), (0.62, 0.32), (0.38, 0.32)])
    cone2 = poly([(0.38, 0.36), (0.62, 0.36), (0.55, 0.70), (0.45, 0.70)])
    cv.add('#a060ff', cone1 * vmask(-0.05, 0.3) * 0.45)
    cv.add('#b878ff', cone2 * 0.5)
    expo = poly([(0.44, 0.68), (0.56, 0.68), (0.57, 0.73), (0.43, 0.73)])
    cv.glow(expo, '#c890ff', 0.04, 0.9)
    cv.add('#f0dcff', expo * 0.85)
    S(cv, poly(mq), '#cfd6e2', bv=0.008, gl=0.6, sh=0.35)
    cv.over('#3a3048', polys([[quad_map(mq, u, v) for (u, v) in ((a, b), (a + 0.12, b), (a + 0.12, b + 0.3), (a, b + 0.3))]
                              for a in (0.12, 0.3, 0.48, 0.66, 0.8) for b in (0.18, 0.56)]) * 0.8)
    return fin(cv, 'azure')


@reg()
def hz_tech_adaptive_optics():
    cv = Canvas(8006)
    cv.fill(vgrad('#050a1e', '#1c2c5c', 0, 1))
    starfield(cv, 170, 1.0, big=4)
    lp0, lp1 = (0.70, 0.60), (0.80, 0.07)
    beam(cv, [lp0, lp1], mw(0.014, 0.005), '#ffc070', '#ff8a20', 0.025, 0.9)
    glint(cv, lp1[0], lp1[1], 0.06, '#ffe0b0', 1.0)
    cv.glow(ell(lp1[0], lp1[1], 0.012), '#ffb060', 0.03, 0.9)
    cx, cy, rx, ry = 0.44, 0.58, 0.36, 0.13
    # base plate (thick disc)
    S(cv, union(ell(cx, cy + 0.17, rx, ry), rect(cx - rx, cy + 0.13, cx + rx, cy + 0.17), ell(cx, cy + 0.13, rx, ry)),
      hgrad('#7a8494', '#2a303a', cx - rx, cx + rx), bv=0.02, gl=0.4, sh=0.5, grad=0)
    D(cv, ell(cx, cy + 0.13, rx, ry), '#4a525e', ol=0.4)
    # the honeycomb of pistons standing on the plate, back rows first
    pts = []
    for j in range(-4, 5):
        for i in range(-6, 7):
            u, v = (i + (0.5 if j % 2 else 0)) / 6.3, j / 4.6
            if u * u + v * v < 0.92:
                pts.append((v, cx + u * rx * 0.95, cy + 0.13 + v * ry * 0.92))
    pts.sort()
    for (v, x, y) in pts:
        pm = union(rect(x - 0.016, y - 0.06, x + 0.016, y), ell(x, y, 0.016, 0.006))
        cv.shape(pm, hgrad('#e6eaf0', '#6a7280', x - 0.016, x + 0.016), bevel=0.006, gloss=0.5, shadow=0.15, outline=0.45, ow=mw(0.007, 0.003), grad=0)
    # thin face sheet, gently rippled
    face = ell(cx, cy, rx * 1.02, ry * 1.02)
    S(cv, face, rgrad(cx - 0.12, cy - 0.05, 0.5, '#f4f8ff', '#8a96aa'), bv=0.012, gl=0.6, sh=0.3, grad=0)
    rip = np.sin((XN - cx) * 34 + np.sin((YN - cy) * 40) * 1.4) * 0.5 + 0.5
    cv.mul(face * rip * 0.22, 1.0)
    cv.add('#ffffff', face * (1 - rip) * 0.12)
    D(cv, ring(cx, cy, rx * 1.02, ry * 1.02, mw(0.012, 0.004)), '#c8d0dc', ol=0.5)
    return fin(cv, 'azure')


@reg()
def hz_tech_exo_earth_imaging():
    cv = Canvas(8007)
    cv.fill(vgrad('#020308', '#0a0f22'))
    starfield(cv, 140, 0.9, big=3)
    sx, sy = 0.42, 0.53
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#fff0c8', np.clip(1 - d / 0.62, 0, 1) ** 2.4 * 0.95)
    cv.add('#ffd27a', np.clip(1 - d / 0.95, 0, 1) ** 3 * 0.5)
    m = starshade(cv, sx, sy, 0.31, n=16, k=1.0, dark=True, petal='#030305')
    halo = np.clip(blur(m, 0.012) * 1.6 - m * 1.6, 0, 1)
    cv.add('#fff4d8', halo * 0.9)
    K.planet(cv, 0.80, 0.24, 0.075, 'earth', light=(0.6, 0.3))
    cv.glow(ell(0.80, 0.24, 0.075), '#9fd0ff', 0.05, 0.7)
    return fin(cv, 'azure')


@reg()
def hz_mirror_makers_workshop():
    cv = Canvas(8008)
    cv.fill(vgrad('#7a5638', '#3c2818', 0.0, 0.8))
    cv.add('#ffd8a0', rmask(0.80, 0.16, 0.6) ** 2 * 0.4)
    tex(cv, band(0, 0.8), 8, 0.25)
    S(cv, rect(-0.3, 0.80, 1.3, 1.05), vgrad('#a06a3a', '#5a3418', 0.80, 1.0), bv=0.02, sh=0.3)
    S(cv, ell(0.16, 0.835, 0.11, 0.035), '#6a4a2a', bv=0.012, gl=0.2, sh=0.3)
    S(cv, ellp(0.85, 0.83, 0.08, 0.03), '#d8c4a0', bv=0.01, gl=0.1, sh=0.3)
    cx, cy, r = 0.5, 0.39, 0.26
    hm = union(rect(cx - 0.034, cy + r - 0.02, cx + 0.034, 0.84), ell(cx, 0.855, 0.065, 0.03))
    S(cv, hm, '#8a5a20', bv=0.02, gl=0.4)
    for (y, rx_) in ((cy + r + 0.05, 0.062), (0.745, 0.056), (0.80, 0.05)):
        S(cv, ell(cx, y, rx_, 0.022), '#dcaa4e', bv=0.012, gl=0.6, sh=0.15)
    S(cv, ell(cx, cy, r + 0.04), agrad('#f6cf70', '#7a4a14', 50), bv=0.03, gl=0.6, sh=0.5, grad=0)
    bd = ells([(cx + (r + 0.02) * math.cos(t), cy + (r + 0.02) * math.sin(t), 0.012, 0.012) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)])
    cv.shape(bd, '#ffe08a', bevel=0.006, gloss=0.7, shadow=0, outline=0.3, ow=mw(0.006, 0.003))
    face = ell(cx, cy, r)
    cv.shape(face, rgrad(cx - 0.1, cy - 0.1, r * 1.6, '#fff2cc', '#a8742a'), bevel=0.02, depth=-0.6, gloss=0.3, shadow=0,
             outline=0.5, ow=mw(0.01, 0.004), grad=0)
    win = union(rect(cx - 0.17, cy - 0.10, cx - 0.04, cy + 0.07), ell(cx - 0.105, cy - 0.10, 0.065, 0.06))
    cv.add('#ffffff', blur(win, 0.012) * 0.6)
    cv.mul(blur(union(rect(cx - 0.108, cy - 0.16, cx - 0.102, cy + 0.07), rect(cx - 0.17, cy - 0.03, cx - 0.04, cy - 0.024)), 0.003), 0.3)
    glint(cv, cx + 0.12, cy - 0.14, 0.07, '#ffffff', 0.8)
    return fin(cv, 'bronze')


@reg()
def hz_optical_instrument_maker():
    cv = Canvas(8009)
    K.interior(cv, '#24180f', '#6e4c30', 0.55, 0.38)
    S(cv, rect(-0.3, 0.88, 1.3, 1.05), '#4a2e1a', bv=0.01, sh=0.2)
    top = (0.42, 0.52)
    S(cv, lines([[top, (0.20, 0.93)], [top, (0.45, 0.95)], [top, (0.64, 0.91)]], mw(0.032, 0.012)), '#5a3418', bv=0.008, gl=0.3)
    S(cv, rrect(0.38, 0.47, 0.47, 0.55, 0.012), '#7a4a24', bv=0.012, gl=0.3)
    A, B = (0.10, 0.62), (0.80, 0.21)
    at = lambda t: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
    for (t0, t1, w, c) in ((0.0, 0.13, 0.04, '#b08432'), (0.11, 0.38, 0.056, '#d8aa48'), (0.36, 0.93, 0.08, '#e8be5a'), (0.91, 1.0, 0.095, '#c89a3a')):
        S(cv, line([at(t0), at(t1)], w, round_caps=False), c, bv=w * 0.42, gl=0.65, sh=0.35)
    ang = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
    for (t, w) in ((0.12, 0.062), (0.37, 0.088), (0.92, 0.1)):
        p = at(t)
        D(cv, ellp(p[0], p[1], 0.012, w / 2 + 0.006, ang=ang), '#f6dc8a', ol=0.45, bv=0.004, gl=0.6)
    D(cv, ellp(B[0], B[1], 0.016, 0.046, ang=ang), '#5a8ac8', ol=0.5, bv=0.006, gl=0.8)
    glint(cv, B[0] - 0.005, B[1] - 0.012, 0.035, '#ffffff', 0.8)
    lx, ly = 0.75, 0.70
    S(cv, lines([[(0.98, 0.99), (0.84, 0.705)], [(1.0, 0.92), (0.835, 0.74)]], mw(0.02, 0.008)), '#2a2c30', bv=0.005, gl=0.5)
    lens = ellp(lx, ly, 0.075, 0.095, ang=12)
    S(cv, lens, rgrad(lx - 0.03, ly - 0.03, 0.12, '#cfe6ff', '#3a6ab0'), bv=0.03, gl=0.8, sh=0.4, grad=0)
    glint(cv, lx - 0.025, ly - 0.035, 0.045, '#ffffff', 0.9)
    return fin(cv, 'bronze')


@reg()
def hz_camera_works():
    cv = Canvas(8010)
    K.interior(cv, '#18222c', '#4a5e70', 0.5, 0.38)
    S(cv, poly([(0.04, 0.80), (0.92, 0.74), (0.98, 0.82), (0.08, 0.90)]), '#7a4e2a', bv=0.012, sh=0.45)
    S(cv, lines([[(0.10, 0.83), (0.93, 0.775)], [(0.10, 0.865), (0.95, 0.80)]], mw(0.014, 0.005)), '#c89a3a', bv=0.004, gl=0.6, sh=0)
    S(cv, rect(0.10, 0.20, 0.24, 0.82), '#b07a40', bv=0.015, gl=0.45)
    D(cv, rect(0.125, 0.25, 0.215, 0.77), '#6a7a86', ol=0.5)
    cv.add('#c8d8e4', rect(0.125, 0.25, 0.215, 0.77) * vmask(0.77, 0.25) * 0.25)
    bel = poly([(0.23, 0.24), (0.62, 0.35), (0.62, 0.69), (0.23, 0.78)])
    S(cv, bel, vgrad('#d03a2c', '#7a1a14', 0.24, 0.78), bv=0.02, gl=0.25, sh=0.4, grad=0)
    dk, lt = [], []
    for k in range(1, 9):
        x = 0.23 + 0.39 * k / 9.0
        yt, yb = 0.24 + 0.11 * k / 9.0, 0.78 - 0.09 * k / 9.0
        dk.append([(x, yt), (x, yb)])
        lt.append([(x + 0.012, yt + 0.004), (x + 0.012, yb - 0.004)])
    cv.mul(lines(dk, mw(0.012, 0.004)) * bel, 0.5)
    cv.add('#ff9a8a', lines(lt, mw(0.008, 0.003)) * bel * 0.4)
    S(cv, rect(0.60, 0.28, 0.70, 0.76), '#b07a40', bv=0.012, gl=0.45)
    S(cv, rect(0.68, 0.41, 0.84, 0.61), hgrad('#f2cc6a', '#a87828', 0.68, 0.84), bv=0.025, gl=0.65, grad=0)
    D(cv, rect(0.75, 0.40, 0.765, 0.62), '#f8e0a0', ol=0.4)
    S(cv, ell(0.845, 0.51, 0.04, 0.105), '#c89a3a', bv=0.015, gl=0.6, sh=0.2)
    D(cv, ell(0.85, 0.51, 0.026, 0.08), '#22344a', ol=0.5, bv=0.008, gl=0.9)
    glint(cv, 0.845, 0.475, 0.035, '#ffffff', 0.9)
    for (x, y) in ((0.105, 0.21), (0.235, 0.21), (0.105, 0.81), (0.605, 0.29), (0.695, 0.29)):
        D(cv, ell(x, y, 0.014), '#e8c060', ol=0.4, bv=0.004, gl=0.7)
    return fin(cv, 'steel')


def _dorpat_scope(cv, E, O, Cf=0.40, w=0.07):
    """Fraunhofer's refractor: pale wooden tube E (eyepiece) -> O (objective) on its German equatorial mount."""
    ux, uy = O[0] - E[0], O[1] - E[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux            # perpendicular, pointing down-right for a tube rising to the right
    C = (E[0] + ux * L * Cf, E[1] + uy * L * Cf)
    W = (C[0] + nx * w * 2.6, C[1] + ny * w * 2.6)
    top = (C[0] + nx * w * 1.3 + 0.01, C[1] + ny * w * 1.3 + 0.07)
    S(cv, poly([(top[0] - w * 1.4, 0.97), (top[0] + w * 1.4, 0.97), (top[0] + w * 0.5, top[1] + 0.04), (top[0] - w * 0.5, top[1] + 0.04)]),
      vgrad('#5a3a22', '#2a1a10', top[1], 0.97), bv=0.015, gl=0.3, sh=0.4, grad=0)
    S(cv, line([top, (C[0] + nx * w * 1.0, C[1] + ny * w * 1.0)], w * 0.75), '#2a2a2e', bv=w * 0.25, gl=0.5)
    S(cv, line([C, W], w * 0.32), '#3a3a40', bv=w * 0.12, gl=0.5)
    S(cv, line([(W[0] - nx * w * 0.2, W[1] - ny * w * 0.2), (W[0] + nx * w * 0.5, W[1] + ny * w * 0.5)], w * 1.0, round_caps=False),
      '#d8a840', bv=w * 0.35, gl=0.7, sh=0.3)
    Ee = (E[0] - ux * w * 0.9, E[1] - uy * w * 0.9)
    S(cv, line([Ee, E], w * 0.32, round_caps=False), '#c89a3a', bv=w * 0.12, gl=0.6)
    tube = poly([(E[0] + nx * w * 0.42, E[1] + ny * w * 0.42), (O[0] + nx * w * 0.58, O[1] + ny * w * 0.58),
                 (O[0] - nx * w * 0.58, O[1] - ny * w * 0.58), (E[0] - nx * w * 0.42, E[1] - ny * w * 0.42)])
    S(cv, tube, agrad('#f2d8a8', '#9a6e3e', math.degrees(math.atan2(ny, nx))), bv=w * 0.3, gl=0.5, sh=0.45, grad=0)
    cv.mul(tube * np.clip(np.sin(((XN - E[0]) * ux + (YN - E[1]) * uy) * 260) * 0.5 + 0.5, 0, 1) * 0.06, 1.0)
    for f in (0.06, 0.40, 0.97):
        p = (E[0] + ux * L * f, E[1] + uy * L * f)
        ww = w * (0.48 + 0.12 * f)
        D(cv, line([(p[0] + nx * ww, p[1] + ny * ww), (p[0] - nx * ww, p[1] - ny * ww)], w * 0.22, round_caps=False), '#e8bc50', ol=0.45, bv=0.004, gl=0.7)
    S(cv, line([(C[0] + nx * w * 0.55, C[1] + ny * w * 0.55), (C[0] + nx * w * 1.05, C[1] + ny * w * 1.05)], w * 0.6, round_caps=False), '#3a3a40', bv=0.008, gl=0.5)
    D(cv, ellp(O[0], O[1], w * 0.6, w * 0.2, ang=math.degrees(math.atan2(ny, nx))), '#2c4a6a', ol=0.5, bv=0.006, gl=0.8)
    return C


@reg(True)
def hz_dorpat_refractor():
    cv = Canvas(8011)
    cv.fill(vgrad('#121828', '#3a2c1e', 0.0, 0.95))
    ribs = [cr([(0.5 + k * 0.17, 1.0), (0.5 + k * 0.14, 0.62), (0.5 + k * 0.08, 0.22), (0.5 + k * 0.025, -0.12)]) for k in range(-9, 10)]
    cv.add('#7a6a56', lines(ribs, mw(0.02, 0.007)) * 0.28)
    hoops = [arcpts(0.5, y + 0.9, 1.6, 0.9, 200, 340, 40) for y in (0.05, 0.28)]
    cv.add('#7a6a56', lines(hoops, mw(0.02, 0.007)) * 0.22)
    sl = poly([(0.58, -0.05), (0.81, -0.05), (0.78, 0.60), (0.61, 0.60)])
    cv.over(vgrad('#081040', '#24326c', 0.0, 0.6), sl)
    starfield(cv, 300, 1.0, mask=sl, big=3)
    S(cv, union(line([(0.58, -0.05), (0.61, 0.60)], 0.028), line([(0.81, -0.05), (0.78, 0.60)], 0.028), line([(0.61, 0.60), (0.78, 0.60)], 0.028)),
      '#4a3a2a', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(XMIN - 0.1, 0.66, XMAX + 0.1, 0.70), '#5a4028', bv=0.006, sh=0.3)
    S(cv, rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.86), vgrad('#4a3220', '#2a1c12', 0.70, 0.86), bv=0.0, sh=0)
    pan = [(x, 0.72, x + 0.1, 0.84) for x in np.arange(XMIN, XMAX, 0.13)]
    cv.mul(sub(rects(pan), rects([(a + 0.01, b + 0.01, c - 0.01, d - 0.01) for (a, b, c, d) in pan])), 0.25)
    planks(cv, 0.86, '#6a4428', vx=0.5, vy=0.3)
    if not ICON:
        cv.add('#ffb860', rmask(1.02, 0.66, 0.65) ** 2 * 0.5)
        S(cv, rect(0.86, 0.72, 1.32, 0.76), '#7a4a26', bv=0.008, gl=0.3, sh=0.4)
        S(cv, rect(0.88, 0.76, 1.30, 0.95), '#5a3418', bv=0.01, sh=0.3)
        Q(cv, 1.08, 0.55, 0.36, -1, '#2a2a34', 'light', hat='hair', hatc='#4a3424', hand=(0.99, 0.71), hand2=(1.0, 0.73))
        S(cv, rect(0.86, 0.72, 1.32, 0.76), '#7a4a26', bv=0.008, gl=0.3, sh=0.2)
        S(cv, poly([(0.95, 0.715), (1.06, 0.705), (1.07, 0.725), (0.95, 0.735)]), '#f2ead6', bv=0.003, sh=0.2)
        writing(cv, 0.96, 0.712, 1.05, 0.728, 3, '#3a2a20', 0.0016, 0.7)
        lamp(cv, 0.92, 0.72, 0.13)
        S(cv, rect(1.12, 0.69, 1.24, 0.72), '#6a2a1e', bv=0.005, sh=0.3)
        S(cv, rect(1.13, 0.665, 1.23, 0.69), '#2a4a3a', bv=0.005, sh=0.3)
    C = _dorpat_scope(cv, (0.24, 0.64), (0.71, 0.08), Cf=0.40, w=mw(0.075, 0.07))
    if not ICON:
        P(cv, 0.175, 0.995, 0.43, 1, '#1e1e28', 'light', hat='hair', hatc='#5a4030', hand=(0.30, 0.565), hand2=(0.25, 0.62),
          legc='#26262e', collar='#f0ece2')
        cv.add('#ffcc80', rmask(0.2, 0.62, 0.25) ** 2 * 0.12)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_spectral_analysis_laboratory():
    cv = Canvas(8012)
    K.interior(cv, '#12221e', '#3e5c4e', 0.5, 0.38)
    S(cv, rect(-0.3, 0.86, 1.3, 1.05), '#5a3a22', bv=0.01, sh=0.2)
    S(cv, union(rect(0.475, 0.60, 0.525, 0.86), ell(0.5, 0.865, 0.16, 0.035)), '#34343a', bv=0.012, gl=0.4)
    S(cv, line([(0.40, 0.53), (0.15, 0.53)], 0.062, round_caps=False), hgrad('#f0c860', '#c8962e', 0.15, 0.4), bv=0.022, gl=0.7)
    S(cv, line([(0.60, 0.52), (0.86, 0.37)], 0.066, round_caps=False), '#e0b450', bv=0.024, gl=0.7)
    S(cv, line([(0.85, 0.375), (0.93, 0.33)], 0.035, round_caps=False), '#b08432', bv=0.012, gl=0.6)
    S(cv, union(rect(0.38, 0.47, 0.62, 0.60), ell(0.5, 0.60, 0.12, 0.035)), hgrad('#f6d070', '#a87828', 0.38, 0.62), bv=0.02, gl=0.6, grad=0)
    D(cv, ell(0.5, 0.47, 0.12, 0.035), '#f8dc88', ol=0.45, bv=0.008, gl=0.5)
    D(cv, poly([(0.47, 0.43), (0.53, 0.43), (0.5, 0.40)]), '#dfeaf2', ol=0.4)
    S(cv, rect(0.135, 0.495, 0.155, 0.565), '#3a3a3e', bv=0.004, gl=0.3)
    # Bunsen burner and its blue flame at the slit
    S(cv, union(rect(0.075, 0.62, 0.105, 0.84), ell(0.09, 0.85, 0.06, 0.02)), '#9aa0a8', bv=0.008, gl=0.5)
    fl = drop_m(0.09, 0.565, 0.032, -90)
    cv.glow(fl, '#5aa0ff', 0.04, 0.9)
    cv.over('#3a7aff', fl * 0.85)
    cv.over('#cfe4ff', drop_m(0.09, 0.575, 0.016, -90) * 0.9)
    cv.add('#ffe060', ell(0.09, 0.53, 0.012) * 0.6)
    bx0, bx1, by0, by1 = 0.52, 0.92, 0.12, 0.21
    bm = rrect(bx0, by0, bx1, by1, 0.012)
    S(cv, bm, hue_rgb(np.clip((XN - bx0) / (bx1 - bx0), 0, 1), 0.9, 1.0), bv=0.008, gl=0.3, sh=0.4, grad=0)
    cv.glow(bm, '#ffffff', 0.025, 0.3)
    cv.over('#fffbe0', rects([(bx0 + 0.15, by0, bx0 + 0.162, by1), (bx0 + 0.168, by0, bx0 + 0.178, by1)]) * bm)
    return fin(cv, 'steel')


@reg(True)
def hz_henry_draper_catalogue():
    cv = Canvas(8013)
    if ICON:
        field(cv, '#6c4a30', '#24160c', cy=0.5)
        tex(cv, band(0, 1), 12, 0.15)
        q = [(0.40, 0.13), (0.89, 0.10), (0.92, 0.57), (0.43, 0.60)]
        cv.add('#ffe2a0', blur(poly(q), 0.06) * 0.7)
        S(cv, poly(q), rgrad(0.62, 0.30, 0.45, '#d8e2e2', '#6a7a82'), bv=0.008, gl=0.7, sh=0.5, grad=0)
        cv.add('#ffffff', edge(poly(q), mw(0.022, 0.008)) * 0.55)
        segs = []
        for r_ in range(8):
            for c_ in range(5):
                if cv.rng.random() < 0.8:
                    u = 0.05 + 0.19 * c_ + 0.06 * cv.rng.random()
                    v = 0.09 + 0.115 * r_ + 0.02 * cv.rng.random()
                    segs.append([quad_map(q, u, v), quad_map(q, u + 0.07 + 0.04 * cv.rng.random(), v)])
        cv.over('#0c1014', lines(segs, mw(0.012, 0.004)) * poly(q) * 0.85)
        mx, my, mr = 0.72, 0.33, 0.10
        S(cv, line([(mx + mr * 0.7, my + mr * 0.7), (0.93, 0.62)], mw(0.04, 0.015)), '#3a2414', bv=0.01, gl=0.5, sh=0.4)
        cv.add('#ffffff', ell(mx, my, mr) * 0.25)
        S(cv, ring(mx, my, mr, mr, mw(0.026, 0.01)), agrad('#ffe08a', '#8a5a14', 50), bv=0.008, gl=0.7, sh=0.45, grad=0)
        glint(cv, mx - 0.04, my - 0.04, 0.04, '#ffffff', 0.8)
        S(cv, poly([(0.05, 0.63), (0.42, 0.57), (0.80, 0.63), (0.80, 0.95), (0.42, 0.90), (0.05, 0.95)]), '#5a1e18', bv=0.012, sh=0.5)
        q1 = [(0.08, 0.62), (0.42, 0.575), (0.42, 0.88), (0.08, 0.92)]
        q2 = [(0.42, 0.575), (0.77, 0.62), (0.77, 0.92), (0.42, 0.88)]
        for qq in (q1, q2):
            S(cv, poly(qq), vgrad('#fbf3dc', '#d8c8a0', 0.57, 0.92), bv=0.012, gl=0.2, sh=0.15, grad=0)
            writing_quad(cv, qq, 6, '#1e1a2a', mw(0.011, 0.0035), 0.8)
        cv.mul(blur(line([(0.42, 0.58), (0.42, 0.88)], 0.012), 0.008), 0.4)
        return fin(cv, 'gold', 'gold')
    # Harvard College Observatory, about 1910: the women who classified the spectra
    cv.fill(vgrad('#cfba98', '#9a7c58', 0.0, 0.72))
    tex(cv, band(0, 0.72), 6, 0.12)
    for x in (0.20, 0.50, 0.80):
        tall_window(cv, x - 0.085, 0.05, x + 0.085, 0.60, lit='#fff8e6', frame='#e8dcc4', glow=0.55)
        cv.add('#fff4dc', poly([(x - 0.085, 0.60), (x + 0.085, 0.60), (x + 0.2, 0.98), (x - 0.02, 0.98)]) * 0.12)
    for (x0, x1) in ((XMIN - 0.02, 0.035), (0.965, XMAX + 0.02)):
        S(cv, rect(x0, -0.02, x1, 0.86), '#5a3c24', bv=0.01, sh=0.4)
        cols = ('#d8c8a8', '#b8a888', '#c8b48e', '#a89878', '#e2d4b8')
        for k in range(12):
            y = 0.02 + k * 0.069
            bx = x0 + 0.008
            groups = [[] for _ in cols]
            while bx < x1 - 0.03:
                bw = 0.022 + 0.02 * cv.rng.random()
                groups[int(cv.rng.integers(0, len(cols)))].append((bx, y + 0.012, bx + bw - 0.003, y + 0.058))
                bx += bw
            for c, g in zip(cols, groups):
                if g:
                    S(cv, rects(g), c, bv=0.003, gl=0.2, sh=0.25, ol=0.35)
            S(cv, rect(x0, y + 0.058, x1, y + 0.068), '#3e2814', bv=0.003, sh=0.3, ol=0.35)
    planks(cv, 0.72, '#7a5232', vx=0.5, vy=0.2)
    hair = ('#3a2a1e', '#6a4a2a', '#2a1e16', '#8a6440', '#4a3420')
    blouse = ('#f2ece0', '#dfd2bc', '#cdd6e2', '#ecdcd4', '#f6f2ea')
    women = [(0.13, 0.50, 1, (0.22, 0.43), None), (0.37, 0.52, 1, (0.45, 0.63), (0.42, 0.66)),
             (0.64, 0.51, -1, (0.57, 0.69), (0.60, 0.70)), (0.87, 0.50, -1, (0.78, 0.43), None)]
    # the viewing frame in front of the second woman
    for i, (x, yt, d, hd, hd2) in enumerate(women):
        Q(cv, x, yt, 0.40, d, blouse[i], 'pale', hat='bun', hatc=hair[i], collar='#ffffff', hand=hd, hand2=hd2)
    for (hx, hy) in ((0.22, 0.43), (0.78, 0.43)):
        pm = rect(hx - 0.022, hy - 0.06, hx + 0.022, hy + 0.0)
        cv.add('#fff8e8', blur(pm, 0.01) * 0.6)
        S(cv, pm, '#e8eef0', bv=0.004, gl=0.5, sh=0.2, ol=0.5)
        cv.over('#202428', lines([[(hx - 0.016, hy - 0.05 + 0.012 * k), (hx + 0.012, hy - 0.05 + 0.012 * k)] for k in range(4)], 0.0025) * pm * 0.7)
    S(cv, rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.745), '#8a5a32', bv=0.006, gl=0.35, sh=0.3)
    S(cv, rect(XMIN - 0.1, 0.745, XMAX + 0.1, 0.93), vgrad('#6a4426', '#4a2e18', 0.745, 0.93), bv=0.008, sh=0.2)
    pan = [(x, 0.765, x + 0.11, 0.91) for x in np.arange(XMIN + 0.02, XMAX, 0.14)]
    cv.mul(sub(rects(pan), rects([(a + 0.01, b + 0.012, c - 0.01, d - 0.012) for (a, b, c, d) in pan])), 0.3)
    S(cv, poly([(0.405, 0.71), (0.47, 0.71), (0.455, 0.60), (0.415, 0.61)]), '#5a3a22', bv=0.004, sh=0.3)
    pm = poly([(0.418, 0.695), (0.462, 0.695), (0.452, 0.615), (0.424, 0.622)])
    cv.add('#fff8e8', blur(pm, 0.008) * 0.5)
    S(cv, pm, '#dfe6e8', bv=0.003, gl=0.5, sh=0.1, ol=0.45)
    S(cv, ring(0.44, 0.645, 0.022, 0.022, 0.006), '#3a3028', bv=0.002, sh=0.2)
    S(cv, poly([(0.52, 0.718), (0.60, 0.706), (0.66, 0.716), (0.66, 0.735), (0.52, 0.738)]), '#f2ead4', bv=0.003, sh=0.3)
    writing(cv, 0.53, 0.712, 0.65, 0.73, 3, '#2a2030', 0.0016, 0.75)
    for (x, n) in ((0.06, 3), (0.27, 2), (0.76, 4)):
        for k in range(n):
            S(cv, rect(x - 0.03, 0.70 - 0.012 * (k + 1), x + 0.03, 0.70 - 0.012 * k), ('#c8b48e', '#a89878', '#d8c8a8')[k % 3], bv=0.002, gl=0.2, sh=0.2, ol=0.35)
    if WIDE:
        P(cv, 1.11, 0.97, 0.42, -1, '#e8e2d4', 'pale', hat='bun', hatc='#5a3a22', robe=0.0, robec='#3a3044', hand=(1.06, 0.60), hand2=(1.15, 0.62))
        S(cv, rect(1.03, 0.56, 1.15, 0.62), '#c8b48e', bv=0.004, gl=0.2, sh=0.3)
        P(cv, -0.12, 0.97, 0.41, 1, '#d6dce6', 'pale', hat='bun', hatc='#2a1e16', robe=0.0, robec='#2a2a36', hand=(-0.04, 0.50), hand2=(-0.15, 0.62))
        S(cv, rect(-0.07, 0.47, 0.0, 0.53), '#c8b48e', bv=0.004, gl=0.2, sh=0.3)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_electron_microscope_suite():
    cv = Canvas(8014)
    cv.fill(vgrad('#cfd6d2', '#8a9692', 0, 0.84))
    S(cv, rect(-0.3, 0.84, 1.3, 1.05), '#5a6460', bv=0.008, sh=0)
    S(cv, poly([(0.08, 0.60), (0.92, 0.60), (0.92, 0.88), (0.08, 0.88)]), vgrad('#a8b0b6', '#6a7278', 0.6, 0.88), bv=0.02, gl=0.4, sh=0.45, grad=0)
    S(cv, rect(0.06, 0.575, 0.94, 0.62), '#d6dce0', bv=0.01, gl=0.5, sh=0.3)
    for x in (0.16, 0.22, 0.28, 0.72, 0.78, 0.84):
        D(cv, ell(x, 0.68, 0.018), '#2a2e34', ol=0.4, bv=0.006, gl=0.6)
    D(cv, rect(0.14, 0.74, 0.32, 0.82), '#2a2e34', ol=0.4)
    cx = 0.5
    S(cv, rect(cx - 0.085, 0.13, cx + 0.085, 0.60), hgrad('#e2e8ec', '#6e7880', cx - 0.085, cx + 0.085), bv=0.02, gl=0.5, grad=0)
    for y in (0.22, 0.33, 0.44):
        D(cv, rect(cx - 0.095, y, cx + 0.095, y + 0.035), '#3a4048', ol=0.45, bv=0.008, gl=0.5)
    S(cv, union(ell(cx, 0.13, 0.085, 0.03), ell(cx, 0.10, 0.06, 0.05)), '#4a525a', bv=0.015, gl=0.5, sh=0.2)
    S(cv, sline([(cx + 0.04, 0.07), (cx + 0.2, 0.03), (cx + 0.36, 0.10)], mw(0.024, 0.009)), '#26282e', bv=0.006, sh=0.2)
    win = ell(cx, 0.52, 0.045)
    D(cv, ring(cx, 0.52, 0.045, 0.045, 0.014), '#c8ccd0', ol=0.5, bv=0.005, gl=0.6)
    cv.over('#0a1a10', win)
    cv.glow(ell(cx, 0.52, 0.03), '#3aff7a', 0.02, 0.7)
    cv.add('#7aff9a', ell(cx, 0.52, 0.026) * 0.75)
    scr = ell(cx, 0.71, 0.11, 0.075)
    D(cv, ell(cx, 0.71, 0.13, 0.09), '#3a4048', ol=0.5, bv=0.008, gl=0.4)
    cv.over('#06140a', scr)
    cv.glow(scr, '#2aff6a', 0.04, 0.8)
    cv.add('#5aff8a', scr * rgrad(cx, 0.71, 0.11, '#ffffff', '#202020')[..., 0] * 0.85)
    cv.mul(scr * np.clip(noise(cv.rng, 30, 2) - 0.45, 0, 1), 0.8)
    return fin(cv, 'steel')


@reg(True)
def hz_capstone_lens():
    cv = Canvas(8015)
    if ICON:
        field(cv, '#3050c0', '#0c1850', cy=0.45)
        cx, cy = 0.53, 0.55
        laurel(cv, cx, cy, 0.34, 100, 222, '#e8b840', n=6, lf=0.06)
        laurel(cv, cx, cy, 0.34, 80, -42, '#e8b840', n=6, lf=0.06)
        beam(cv, [(0.06, cy), (cx - 0.15, cy)], mw(0.03, 0.01), '#ffffff', '#cfe0ff', 0.02, 0.6)
        S(cv, ell(cx, cy, 0.20), agrad('#ffe08a', '#a06a14', 50), bv=0.03, gl=0.7, sh=0.5, grad=0)
        g = ell(cx, cy, 0.155)
        cv.shape(g, rgrad(cx - 0.06, cy - 0.06, 0.25, '#f4faff', '#7aa0d8'), bevel=0.06, depth=1.0, gloss=0.8, shadow=0, outline=0.5,
                 ow=mw(0.01, 0.004), grad=0)
        for dy in (-0.07, 0.0, 0.07):
            cv.add('#ffffff', line([(cx - 0.15, cy + dy), (cx + 0.15, cy + dy * 0.3)], mw(0.012, 0.004)) * g * 0.6)
        beam(cv, [(cx + 0.15, cy), (0.95, cy)], mw(0.03, 0.01), '#ffffff', '#cfe0ff', 0.02, 0.7)
        glint(cv, cx - 0.06, cy - 0.07, 0.06, '#ffffff', 0.9)
        return fin(cv, 'silver', 'silver')
    # a Paris lecture hall, about 1925: the optical bench before the blackboard
    cv.fill(vgrad('#f0e8d4', '#cdbf9e', 0.0, 0.6))
    tex(cv, band(0, 0.6), 5, 0.08)
    S(cv, rect(XMIN - 0.1, 0.56, XMAX + 0.1, 0.76), vgrad('#9a6a3a', '#6a4424', 0.56, 0.76), bv=0.006, sh=0.2)
    pan = [(x, 0.585, x + 0.11, 0.735) for x in np.arange(XMIN, XMAX, 0.14)]
    cv.mul(sub(rects(pan), rects([(a + 0.012, b + 0.014, c - 0.012, d - 0.014) for (a, b, c, d) in pan])), 0.28)
    planks(cv, 0.76, '#7a5230', vx=0.5, vy=0.3)
    for x in (-0.12, 1.12):
        tall_window(cv, x - 0.07, 0.04, x + 0.07, 0.48, lit='#dcecff', frame='#f2ece0', glow=0.4)
    for (x0, x1) in ((-0.02, 0.13), (0.87, 1.02)):
        S(cv, rect(x0, 0.12, x1, 0.62), '#7a4e2a', bv=0.01, gl=0.3, sh=0.4)
        cv.over('#bcd4e4', rect(x0 + 0.012, 0.14, x1 - 0.012, 0.6) * 0.55)
        for k, y in enumerate((0.27, 0.43, 0.60)):
            S(cv, rect(x0 + 0.01, y - 0.008, x1 - 0.01, y), '#5a3820', bv=0.003, sh=0.2, ol=0.3)
        xm = (x0 + x1) / 2
        S(cv, line([(xm - 0.05, 0.25), (xm + 0.05, 0.19)], 0.018), '#c89a3a', bv=0.006, gl=0.6, sh=0.2)
        S(cv, union(rect(xm - 0.012, 0.36, xm + 0.012, 0.42), ell(xm, 0.425, 0.03, 0.008), line([(xm, 0.37), (xm + 0.02, 0.33)], 0.01)), '#2a2c30', bv=0.004, gl=0.5, sh=0.2)
        S(cv, union(rect(xm - 0.006, 0.50, xm + 0.006, 0.59), line([(xm - 0.03, 0.5), (xm + 0.03, 0.5)], 0.008)), '#c89a3a', bv=0.003, gl=0.6, sh=0.2)
        cv.add('#ffffff', line([(x0 + 0.03, 0.15), (x0 + 0.06, 0.58)], 0.006) * 0.35)
    S(cv, rect(0.17, 0.08, 0.83, 0.48), '#6a4424', bv=0.012, gl=0.3, sh=0.4)
    bb = rect(0.19, 0.10, 0.81, 0.46)
    cv.over('#1e2a26', bb)
    tex(cv, bb, 10, 0.2)
    ch = '#e8ece6'
    lens_c = union(arc(0.5 + 0.07, 0.28, 0.1, 0.14, 140, 220, 0.004), arc(0.5 - 0.07, 0.28, 0.1, 0.14, -40, 40, 0.004))
    cv.over(ch, lens_c * 0.8)
    cv.over(ch, line([(0.22, 0.28), (0.78, 0.28)], 0.0025) * 0.45)
    for dy in (-0.09, -0.045, 0.045, 0.09):
        cv.over(ch, union(line([(0.24, 0.28 + dy), (0.5, 0.28 + dy)], 0.003), line([(0.5, 0.28 + dy), (0.70, 0.28)], 0.003)) * 0.7)
    cv.over(ch, ell(0.70, 0.28, 0.006) * 0.9)
    cv.over(ch, line([(0.66, 0.40), (0.76, 0.40)], 0.003) * 0.5)
    # the long optical bench
    S(cv, rect(0.13, 0.585, 0.78, 0.605), '#2a2c30', bv=0.004, gl=0.6, sh=0.4)
    S(cv, lines([[(0.2, 0.6), (0.18, 0.80)], [(0.7, 0.6), (0.72, 0.80)]], 0.012), '#2a2c30', bv=0.004, sh=0.3)
    S(cv, rrect(0.10, 0.50, 0.19, 0.585, 0.008), '#1c1c20', bv=0.006, gl=0.4, sh=0.3)
    cv.glow(ell(0.19, 0.535, 0.012), '#fff2c0', 0.03, 1.0)
    beam(cv, [(0.19, 0.535), (0.64, 0.535)], 0.004, '#fffbe8', '#fff0b0', 0.01, 0.8)
    beam(cv, [(0.66, 0.535), (0.80, 0.50)], 0.004, '#fffbe8', '#fff0b0', 0.01, 0.8)
    for x in (0.33, 0.47):
        S(cv, rect(x - 0.004, 0.545, x + 0.004, 0.585), '#2a2c30', bv=0.002, sh=0.2)
        glass(cv, ell(x, 0.535, 0.012, 0.035), '#cfe6ff', a=0.5, rim=0.8, ol=0.6)
    S(cv, rect(0.635, 0.555, 0.68, 0.585), '#2a2c30', bv=0.003, sh=0.2)
    glass(cv, poly([(0.635, 0.555), (0.68, 0.555), (0.6575, 0.515)]), '#dfeaf6', a=0.5, rim=0.9, ol=0.6)
    P(cv, 0.84, 0.90, 0.46, -1, '#8a8c90', 'light', hat='hair', hatc='#d8d8d8', hand=(0.74, 0.32), hand2=(0.80, 0.70), legc='#5a5c62', collar='#f2f2f0')
    S(cv, rect(XMIN - 0.1, 0.885, XMAX + 0.1, 0.915), '#8a5a30', bv=0.005, gl=0.4, sh=0.3)
    coats = ('#22242a', '#2e2a26', '#1c2230', '#3a3632', '#2a2a30')
    hairs = ('#2a1e16', '#4a3424', '#1a1410', '#6a5440', '#8a8a8a', '#3a2a1a')
    row1 = [(x, 0.865, 0.085, coats[i % 5], hairs[i % 6]) for i, x in enumerate(np.arange(XMIN + 0.05, XMAX, 0.105))]
    backs(cv, row1)
    S(cv, rect(XMIN - 0.1, 0.975, XMAX + 0.1, 1.02), '#7a4a26', bv=0.005, gl=0.4, sh=0.3)
    row2 = [(x, 0.97, 0.11, coats[(i + 2) % 5], hairs[(i + 3) % 6]) for i, x in enumerate(np.arange(XMIN + 0.1, XMAX, 0.15))]
    backs(cv, row2)
    for x in np.arange(XMIN + 0.1, XMAX, 0.21):
        S(cv, poly([(x, 0.895), (x + 0.05, 0.89), (x + 0.055, 0.905), (x + 0.005, 0.91)]), '#f6f2e6', bv=0.002, sh=0.2, ol=0.35)
    return fin(cv, 'silver', 'silver')


@reg()
def hz_photomask_shop():
    cv = Canvas(8016)
    cv.fill(rgrad(0.5, 0.42, 0.75, '#ffd060', '#5a3000'))
    cx, cy = 0.5, 0.45
    sq = rot(rect(cx - 0.27, cy - 0.27, cx + 0.27, cy + 0.27), 8, cx, cy)
    S(cv, sq, '#e8f0f4', bv=0.012, gl=0.6, sh=0.5)
    inner = rot(rect(cx - 0.22, cy - 0.22, cx + 0.22, cy + 0.22), 8, cx, cy)
    cv.over('#c8d0d8', inner * 0.6)
    cells = []
    for i in range(4):
        for j in range(4):
            x0, y0 = cx - 0.2 + i * 0.1, cy - 0.2 + j * 0.1
            cells.append((x0 + 0.008, y0 + 0.008, x0 + 0.092, y0 + 0.092))
    cm = rot(rects(cells), 8, cx, cy)
    cv.over('#8a919c', cm * 0.9)
    pat = []
    for i in range(4):
        for j in range(4):
            x0, y0 = cx - 0.2 + i * 0.1, cy - 0.2 + j * 0.1
            pat += [[(x0 + 0.02, y0 + 0.03), (x0 + 0.08, y0 + 0.03)], [(x0 + 0.02, y0 + 0.07), (x0 + 0.08, y0 + 0.07)],
                    [(x0 + 0.05, y0 + 0.02), (x0 + 0.05, y0 + 0.08)]]
    pm = rot(lines(pat, mw(0.008, 0.003)), 8, cx, cy)
    cv.over('#f2c440', pm * cm * 0.95)
    cv.add('#ffffff', blur(rot(line([(cx - 0.24, cy - 0.12), (cx - 0.08, cy - 0.26)], 0.03), 8, cx, cy), 0.01) * sq * 0.45)
    for (x, y, a, sg) in ((0.20, 0.84, 28, 1), (0.82, 0.80, -32, -1)):
        f = union(rr(x, y, 0.07, 0.26, a, 0.035), rr(x + sg * 0.065, y + 0.01, 0.065, 0.22, a * 0.75, 0.032))
        S(cv, f, '#9cc4f0', bv=0.03, gl=0.45, sh=0.45)
        cv.mul(lines([[(x - 0.03, y + 0.02), (x + 0.03, y)]], mw(0.008, 0.003)) * f, 0.2)
    return fin(cv, 'steel')


@reg()
def hz_laser_guide_star_station():
    cv = Canvas(8017)
    cv.fill(vgrad('#04081a', '#1e2c5c', 0, 0.8))
    milkyway(cv, 0.3, 0.3, -55, 0.16, strength=0.22)
    starfield(cv, 170, 1.0, big=4)
    ridge = poly([(XMIN - 0.1, 0.82), (0.15, 0.76), (0.45, 0.71), (0.72, 0.73), (XMAX + 0.1, 0.80), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    S(cv, ridge, vgrad('#4a3a30', '#1c1612', 0.7, 1.0), bv=0.01, sh=0, ol=0.4, grad=0)
    cx = 0.47
    beam(cv, [(cx + 0.02, 0.47), (0.64, 0.07)], mw(0.016, 0.006), '#ffd070', '#ff9a20', 0.03, 1.0)
    glint(cv, 0.64, 0.07, 0.06, '#fff0c0', 1.0)
    cv.glow(ell(0.64, 0.07, 0.012), '#ffc060', 0.03, 0.9)
    S(cv, rect(cx - 0.17, 0.56, cx + 0.17, 0.76), hgrad('#f6f8fa', '#9aa4b0', cx - 0.17, cx + 0.17), bv=0.015, gl=0.4, grad=0)
    dm = ell(cx, 0.565, 0.17, 0.15) * band(-1, 0.565)
    S(cv, dm, rgrad(cx - 0.06, 0.47, 0.22, '#ffffff', '#a8b2bc'), bv=0.04, gl=0.5, sh=0.2, grad=0)
    D(cv, poly([(cx - 0.02, 0.42), (cx + 0.06, 0.43), (cx + 0.07, 0.565), (cx - 0.01, 0.565)]) * dm, '#10141e', ol=0.4)
    cv.add('#ffb050', poly([(cx - 0.0, 0.47), (cx + 0.05, 0.47), (cx + 0.055, 0.52), (cx + 0.005, 0.52)]) * 0.5)
    D(cv, rect(cx - 0.17, 0.64, cx + 0.17, 0.655), '#7a8490', ol=0.3)
    D(cv, rect(cx - 0.03, 0.68, cx + 0.03, 0.76), '#3a404a', ol=0.4)
    return fin(cv, 'steel')


def ut_enclosure(cv, x, base, s, opened=False, lit=None):
    """A unit-telescope enclosure of the VLT: a squat silver cylinder with a low curved top and a slit."""
    w, h = s, s * 0.92
    body = union(rect(x - w, base - h, x + w, base), ell(x, base, w, w * 0.16))
    S(cv, body, hgrad('#f4f6fa', '#6a7486', x - w, x + w), bv=w * 0.12, gl=0.5, sh=0.4, grad=0)
    cv.mul(lines([[(x + w * f, base - h + 0.004), (x + w * f, base + w * 0.14 * math.sqrt(max(0.0, 1 - f * f)))] for f in (-0.66, -0.33, 0.33, 0.66)],
                  mw(0.006, 0.002)) * body, 0.2)
    top = ell(x, base - h, w, w * 0.34) * band(-1, base - h + 0.002)
    S(cv, top, rgrad(x - w * 0.3, base - h - w * 0.2, w * 1.4, '#ffffff', '#a8b0bc'), bv=w * 0.1, gl=0.6, sh=0, grad=0)
    if opened:
        op = rect(x - w * 0.36, base - h - w * 0.28, x + w * 0.36, base - h * 0.30)
        D(cv, op, '#12161e', ol=0.5)
        S(cv, lines([[(x - w * 0.25, base - h * 0.34), (x - w * 0.12, base - h - w * 0.2)], [(x + w * 0.25, base - h * 0.34), (x + w * 0.12, base - h - w * 0.2)]],
                    max(0.004, w * 0.05)), '#4a5260', bv=0.002, sh=0, ol=0.3)
        S(cv, ell(x, base - h * 0.36, w * 0.3, w * 0.07), rgrad(x - w * 0.1, base - h * 0.38, w * 0.4, '#f0f6ff', '#5a6a80'), bv=w * 0.04, gl=0.8, sh=0, grad=0)
        if lit:
            cv.add(lit, op * 0.15)
    else:
        D(cv, rect(x - w * 0.09, base - h - w * 0.3, x + w * 0.09, base - h * 0.42), '#2a303c', ol=0.4)


@reg(True)
def hz_very_large_telescope():
    cv = Canvas(8018)
    cv.fill(vgrad('#100a2c', '#7a4878', 0.0, 0.68))
    cv.add('#ff9a5a', np.clip(1 - np.abs(YN - 0.68) / 0.18, 0, 1) ** 2 * 0.4)
    milkyway(cv, 0.66, 0.26, 38, 0.15, '#dcccff', 0.28)
    starfield(cv, 230, 0.9, mask=np.clip((0.6 - YN) / 0.2, 0, 1))
    if WIDE:
        far = poly([(XMIN - 0.1, 0.80), (-0.15, 0.74), (0.0, 0.77), (1.0, 0.78), (1.15, 0.73), (XMAX + 0.1, 0.78), (XMAX + 0.1, 1.0), (XMIN - 0.1, 1.0)])
        cv.over('#5a3448', far * 0.9)
    mtn = poly([(XMIN - 0.1, 0.98), (-0.06, 0.86), (0.08, 0.735), (0.92, 0.735), (1.06, 0.84), (XMAX + 0.1, 0.96), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    S(cv, mtn, vgrad('#d08c4c', '#6a3e22', 0.73, 1.0), bv=0.02, sh=0, gl=0.2, grad=0)
    tex(cv, mtn, 14, 0.3)
    cv.mul(lines([[(0.0 + k * 0.1, 0.80), (-0.05 + k * 0.12, 1.0)] for k in range(-3, 14)], mw(0.008, 0.003)) * mtn * vmask(0.76, 0.9), 0.25)
    cv.add('#ffc890', band(0.733, 0.745) * 0.25)
    xs = (0.155, 0.385, 0.615, 0.845) if ICON else (0.03, 0.35, 0.67, 0.99)
    sz = mw(0.112, 0.125)
    laser_from = xs[2]
    for i, x in enumerate(xs):
        ut_enclosure(cv, x, 0.735, sz * (1.0 - 0.03 * i), opened=(i in (1, 2) and not ICON))
    lx0 = (laser_from + sz * 0.02, 0.735 - sz * 1.15)
    lx1 = (0.86, -0.02) if ICON else (1.0, -0.02)
    beam(cv, [lx0, lx1], mw(0.014, 0.005), '#ffc070', '#ff8a20', mw(0.025, 0.015), 1.0)
    cv.glow(ell(lx1[0] - 0.01, 0.03, 0.01), '#ffb060', 0.03, 0.6)
    if not ICON:
        tiny(cv, 0.51, 0.765, 0.095, '#d8282a', SK['light'], d=1, arm=20, arm2=-15, hat='bowler', hatc='#f2f2f2')
    return fin(cv, 'gold', 'gold')


def small_scope(cv, x, y, r, foil='#d8a838'):
    """Free-flying collector telescope: gold-foil hexagonal sunshield with a silver mirror cup on it."""
    S(cv, polys([hexpts(x, y + r * 0.25, r, 0, 1.0, 0.55)]), agrad(lighten(foil, 0.3), darken(foil, 0.35), 30), bv=r * 0.15, gl=0.6, sh=0.3)
    cv.mul(lines([[(x - r, y + r * 0.25), (x + r, y + r * 0.25)], [(x, y + r * 0.25 - r * 0.5), (x, y + r * 0.25 + r * 0.5)]], mw(0.006, 0.002)) *
           polys([hexpts(x, y + r * 0.25, r, 0, 1.0, 0.55)]), 0.25)
    cup = union(ell(x, y - r * 0.05, r * 0.52, r * 0.24), rect(x - r * 0.42, y - r * 0.05, x + r * 0.42, y + r * 0.2))
    S(cv, cup, '#d8dee8', bv=r * 0.1, gl=0.6, sh=0.2)
    D(cv, ell(x, y - r * 0.05, r * 0.44, r * 0.19), rgrad(x - r * 0.15, y - r * 0.1, r * 0.5, '#ffffff', '#5a6a80'), ol=0.4, bv=r * 0.04, gl=0.7)


@reg()
def hz_nulling_interferometer_array():
    cv = Canvas(8019)
    cv.fill(vgrad('#020308', '#0a0c1e'))
    starfield(cv, 150, 0.9, big=2)
    cx, cy = 0.5, 0.52
    pts = [(0.50, 0.17), (0.84, 0.50), (0.50, 0.86), (0.16, 0.50)]
    for (x, y) in pts:
        beam(cv, [(x, y), (cx, cy)], mw(0.01, 0.0035), '#e8f6ff', '#7fd0ff', 0.015, 0.7, 0.8)
    for (x, y) in sorted(pts, key=lambda p: p[1]):
        small_scope(cv, x, y, mw(0.105, 0.1))
    S(cv, polys([hexpts(cx, cy + 0.03, 0.11, 0, 1.0, 0.6)]), '#c89a3a', bv=0.02, gl=0.6, sh=0.3)
    S(cv, union(rect(cx - 0.06, cy - 0.06, cx + 0.06, cy + 0.03), ell(cx, cy - 0.06, 0.06, 0.025)), '#e6eaf0', bv=0.015, gl=0.5, sh=0.2)
    cv.glow(ell(cx, cy - 0.02, 0.02), '#9fe8ff', 0.03, 0.9)
    cv.add('#e0f8ff', ell(cx, cy - 0.02, 0.015) * 0.9)
    return fin(cv, 'steel')


@reg()
def hz_biosignature_laboratory():
    cv = Canvas(8020)
    cv.fill(vgrad('#03050c', '#0c1430'))
    starfield(cv, 90, 0.7, big=1)
    col = full3('#2a6ac0') * (0.8 + 0.4 * noise(cv.rng, 6, 3)[..., None])
    cl = np.clip((noise(cv.rng, 8, 3) - 0.55) * 4, 0, 1)
    col = col * (1 - cl[..., None] * 0.7) + 0.7 * cl[..., None]
    orb(cv, 0.5, 0.98, 0.52, col, light=(-0.5, -0.8, 0.5), atmo='#7fc0ff')
    bx0, bx1, by0, by1 = 0.10, 0.90, 0.30, 0.47
    bm = rrect(bx0, by0, bx1, by1, 0.02)
    cv.glow(bm, '#ffffff', 0.05, 0.35)
    S(cv, bm, hue_rgb(np.clip((XN - bx0) / (bx1 - bx0), 0, 1), 0.85, 1.0), bv=0.012, gl=0.3, sh=0.4, grad=0)
    lns = [(bx0 + (bx1 - bx0) * u - w / 2, by0, bx0 + (bx1 - bx0) * u + w / 2, by1) for (u, w) in ((0.17, 0.014), (0.33, 0.01), (0.55, 0.02), (0.73, 0.012), (0.86, 0.01))]
    cv.over('#06060a', rects(lns) * bm * 0.92)
    xc = bx0 + (bx1 - bx0) * 0.55
    rgm = ring(xc, (by0 + by1) / 2, 0.065, 0.13, mw(0.022, 0.008))
    cv.glow(rgm, '#ffffff', 0.02, 0.6)
    S(cv, rgm, '#f4f6f8', bv=0.006, gl=0.6, sh=0.4)
    return fin(cv, 'steel')


def hwo_scope(cv, F, B, rx, ry, ang, mir=0.82, panels=True):
    """Habitable Worlds Observatory: long white baffle, open at F, with the segmented gold mirror at the back end B."""
    hull = Z()
    for t in np.linspace(0, 1, 10):
        hull = union(hull, ellp(B[0] + (F[0] - B[0]) * t, B[1] + (F[1] - B[1]) * t, rx, ry, ang))
    if panels:
        bx, by = B[0] + (B[0] - F[0]) * 0.15, B[1] + (B[1] - F[1]) * 0.15 + ry * 0.75
        pm = poly([(bx - rx * 1.6, by + ry * 0.35), (bx + rx * 1.4, by - ry * 0.05), (bx + rx * 1.5, by + ry * 0.45), (bx - rx * 1.5, by + ry * 0.8)])
        S(cv, pm, '#1e2c5a', bv=0.006, gl=0.5, sh=0.3)
        cv.add('#5a7ad8', lines([[(bx - rx * 1.6 + k * rx * 0.31, by + ry * 0.35 - k * ry * 0.04), (bx - rx * 1.5 + k * rx * 0.3, by + ry * 0.8 - k * ry * 0.035)] for k in range(1, 10)],
                                mw(0.006, 0.002)) * pm * 0.4)
        S(cv, rect(bx - rx * 0.5, by - ry * 0.2, bx + rx * 0.5, by + ry * 0.3), '#c8a040', bv=0.01, gl=0.6, sh=0.3)
    S(cv, hull, agrad('#ffffff', '#8a94a2', ang + 30), bv=min(rx, ry) * 0.12, gl=0.5, sh=0.3, grad=0)
    fe = ellp(F[0], F[1], rx * 0.97, ry * 0.97, ang)
    cv.over('#0c1018', fe)
    mc = (B[0] + (F[0] - B[0]) * 0.55, B[1] + (F[1] - B[1]) * 0.55)
    cv.add('#6a7488', fe * np.clip(1 - np.sqrt((XN - mc[0]) ** 2 + (YN - mc[1]) ** 2) / rx, 0, 1) * 0.5)
    hexmirror(cv, mc[0], mc[1], rx * mir, sy=ry / rx, ang=ang, col='#e8b444', clip=fe)
    sc = (F[0] + (mc[0] - F[0]) * 0.25, F[1] + (mc[1] - F[1]) * 0.25)
    sp = []
    for a in (0, 120, 240):
        p = rp((mc[0] + rx * mir * 0.9 * math.cos(math.radians(a + 90)), mc[1] + ry * mir * 0.9 * math.sin(math.radians(a + 90))), mc, ang)
        sp.append([p, sc])
    S(cv, lines(sp, mw(0.008, 0.003)) * fe, '#c8ccd2', bv=0, sh=0, ol=0.3)
    S(cv, ell(sc[0], sc[1], rx * 0.09), '#d8dce4', bv=0.006, gl=0.6, sh=0.2)
    D(cv, np.clip(ellp(F[0], F[1], rx, ry, ang) - ellp(F[0], F[1], rx * 0.93, ry * 0.93, ang), 0, 1), '#f6f8fa', ol=0.5, bv=0.004, gl=0.6)


@reg(True)
def hz_habitable_worlds_observatory():
    cv = Canvas(8021)
    cv.fill(vgrad('#020308', '#090c1c'))
    starfield(cv, 160, 0.9, big=3)
    if ICON:
        K.planet(cv, 0.86, 0.15, 0.03, 'earth', light=(0.4, 0.3))
        cv.glow(ell(0.86, 0.15, 0.03), '#9fd0ff', 0.03, 0.6)
        hwo_scope(cv, (0.56, 0.44), (0.40, 0.62), 0.27, 0.31, -20)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.4, 0.5, -25, 0.25, strength=0.15)
    K.planet(cv, 1.13, 0.86, 0.07, 'earth', light=(-0.6, -0.3))
    cv.glow(ell(1.13, 0.86, 0.07), '#7fb8ff', 0.04, 0.5)
    tx, ty = -0.04, 0.30
    d = np.sqrt((XN - tx) ** 2 + (YN - ty) ** 2)
    cv.add('#fff0c8', np.clip(1 - d / 0.2, 0, 1) ** 2 * 0.5)
    cv.over('#020204', ell(tx, ty, 0.05))
    cv.add('#ffe8b0', ring(tx, ty, 0.055, 0.055, 0.012) * 0.6)
    K.planet(cv, tx + 0.12, ty - 0.03, 0.014, 'earth', light=(-0.8, 0.0))
    cv.glow(ell(tx + 0.12, ty - 0.03, 0.014), '#9fd0ff', 0.03, 0.8)
    cv.add('#fff4e0', line([(tx + 0.07, ty + 0.01), (0.42, 0.40)], 0.003) * 0.12)
    hwo_scope(cv, (0.52, 0.42), (0.80, 0.56), 0.20, 0.25, -12)
    return fin(cv, 'gold', 'gold')


# ============================================================== CF - the Flask (chemistry)
def beard(cv, h, d, col='#3a2a1e', length=1.0):
    hx, hy, hr = h
    m = ell(hx + d * hr * 0.18, hy + hr * (0.30 + 0.22 * length), hr * 0.86, hr * (0.55 + 0.32 * length)) * (YN > hy + hr * 0.02)
    cv.shape(m, col, bevel=hr * 0.3, gloss=0.2, shadow=0, outline=0.45, ow=0.004)


def chimney(cv, x, base, h, w, col='#a8503a', smoke=None, cap='#4a241a', smokec='#bdb8b0'):
    m = poly([(x - w, base), (x + w, base), (x + w * 0.6, base - h), (x - w * 0.6, base - h)])
    S(cv, m, hgrad(lighten(col, 0.15), darken(col, 0.4), x - w, x + w), bv=w * 0.3, gl=0.2, grad=0)
    S(cv, rect(x - w * 0.78, base - h - w * 0.3, x + w * 0.78, base - h + w * 0.1), cap, bv=w * 0.1, sh=0.2)
    if smoke:
        K.puff(cv, x + w * 0.4, base - h - w * 0.8, smoke, n=5, col=smokec, drift=(smoke * 0.7, -smoke * 0.2), a=0.7)


def shed(cv, x0, x1, base, h, rh, col='#a8583c', roofc='#4a4e58', side=False, wins=True):
    S(cv, rect(x0, base - h, x1, base), col, bv=0.008, gl=0.2, sh=0.3)
    if side:
        rm = poly([(x0 - 0.01, base - h), (x0 + rh * 0.8, base - h - rh), (x1 - rh * 0.8, base - h - rh), (x1 + 0.01, base - h)])
    else:
        rm = poly([(x0 - 0.012, base - h), ((x0 + x1) / 2, base - h - rh), (x1 + 0.012, base - h)])
    S(cv, rm, roofc, bv=0.006, gl=0.3, sh=0.2)
    if wins:
        n = max(1, int((x1 - x0) / 0.06))
        ws = [(x0 + (x1 - x0) * (i + 0.3) / n, base - h * 0.75, x0 + (x1 - x0) * (i + 0.7) / n, base - h * 0.35) for i in range(n)]
        D(cv, rects(ws), '#2a1c18', ol=0.3)


def bell_jar(cv, x, base, w, h, tint='#e6f2fa', knob=True):
    m = union(ell(x, base - h + w, w, w) * band(-1, base - h + w), rect(x - w, base - h + w, x + w, base))
    glass(cv, m, tint, a=0.3, rim=0.8, ol=0.6)
    cv.add('#ffffff', blur(line([(x - w * 0.6, base - h + w * 0.7), (x - w * 0.62, base - h * 0.2)], w * 0.12), w * 0.05) * 0.6)
    if knob:
        S(cv, ell(x, base - h - w * 0.06, w * 0.16), '#d8a840', bv=0.004, gl=0.6, sh=0.2)
    return m


def gasometer(cv, cx, base, s):
    """Lavoisier's great gasometer: a brass column carrying a balance beam; a copper bell hangs into its water tank on
    one side, a stack of weights on the other."""
    brass, copper = '#e2b44e', '#c8703a'
    by = base - s * 0.98
    lx, rx = cx - s * 0.34, cx + s * 0.34
    S(cv, rect(cx - s * 0.36, base - s * 0.07, cx + s * 0.36, base), '#6a4424', bv=s * 0.02, gl=0.3, sh=0.4)
    S(cv, union(rect(cx - s * 0.035, by, cx + s * 0.035, base - s * 0.07), ell(cx, base - s * 0.07, s * 0.07, s * 0.02)),
      hgrad('#fbe08a', '#9a6a1a', cx - s * 0.035, cx + s * 0.035), bv=s * 0.015, gl=0.7, grad=0)
    # tank (back half), bell, tank (front)
    tx0, tx1 = lx - s * 0.13, lx + s * 0.13
    S(cv, union(rect(tx0, base - s * 0.40, tx1, base - s * 0.07), ell(lx, base - s * 0.07, s * 0.13, s * 0.03)),
      hgrad('#e8c060', '#7a5214', tx0, tx1), bv=s * 0.02, gl=0.6, grad=0)
    D(cv, ell(lx, base - s * 0.40, s * 0.13, s * 0.03), '#3a4a52', ol=0.5)
    bell = union(rect(lx - s * 0.10, base - s * 0.66, lx + s * 0.10, base - s * 0.40), ell(lx, base - s * 0.66, s * 0.10, s * 0.035))
    S(cv, bell, hgrad('#f0a070', '#7a3a1a', lx - s * 0.1, lx + s * 0.1), bv=s * 0.02, gl=0.6, sh=0.2, grad=0)
    D(cv, ell(lx, base - s * 0.66, s * 0.10, s * 0.035), lighten(copper, 0.3), ol=0.4, bv=s * 0.01, gl=0.5)
    for k in (0.28, 0.33):
        D(cv, rect(tx0, base - s * k, tx1, base - s * k + s * 0.015), '#fbe08a', ol=0.3)
    # beam with quadrant ends and chains
    S(cv, union(line([(lx, by), (rx, by)], s * 0.035), arc(lx + s * 0.06, by + s * 0.0, s * 0.06, s * 0.06, 180, 270, s * 0.02),
                arc(rx - s * 0.06, by, s * 0.06, s * 0.06, 270, 360, s * 0.02)), brass, bv=s * 0.012, gl=0.7, sh=0.35)
    S(cv, ell(cx, by, s * 0.05), '#fbe08a', bv=s * 0.015, gl=0.7, sh=0.3)
    ch = lines([[(lx, by), (lx, base - s * 0.69)], [(rx, by), (rx, base - s * 0.62)]], max(0.002, s * 0.01))
    cv.over('#4a3a20', ch * 0.9)
    wts = [(rx - s * 0.07, base - s * (0.62 - 0.05 * k) , rx + s * 0.07, base - s * (0.57 - 0.05 * k)) for k in range(4)]
    S(cv, rects(wts), hgrad('#f6d070', '#8a5a14', rx - s * 0.07, rx + s * 0.07), bv=s * 0.01, gl=0.7, sh=0.3, grad=0)
    cv.mul(lines([[(rx - s * 0.07, base - s * (0.57 - 0.05 * k)), (rx + s * 0.07, base - s * (0.57 - 0.05 * k))] for k in range(4)], max(0.002, s * 0.006)), 0.4)
    S(cv, line([(cx, by + s * 0.05), (cx - s * 0.12, by + s * 0.2)], s * 0.012), brass, bv=0.002, gl=0.6, sh=0.2)


def trefoil(cv, x, y, r, col='#141414'):
    m = Z()
    for a in (90, 210, 330):
        m = union(m, pie(x, y, r, a - 30, a + 30))
    m = sub(m, ell(x, y, r * 0.32))
    m = union(m, ell(x, y, r * 0.2))
    cv.over(col, m)


@reg()
def hz_tech_perfumery():
    cv = Canvas(8101)
    K.parchment(cv, '#e6cf9e')
    cx = 0.44
    curl = sline([(cx, 0.24), (cx + 0.07, 0.16), (cx + 0.01, 0.09), (cx + 0.11, 0.04), (cx + 0.23, 0.08), (cx + 0.30, 0.03)], mw(0.036, 0.013))
    cv.over('#c87aa8', blur(curl, 0.012) * 0.6)
    cv.add('#ffffff', blur(curl, 0.004) * 0.25)
    pet = spoly([(0.69, 0.87), (0.79, 0.76), (0.92, 0.79), (0.91, 0.90), (0.80, 0.93)])
    S(cv, pet, rgrad(0.80, 0.82, 0.13, '#ffb8cc', '#c8406c'), bv=0.03, gl=0.4, sh=0.35, grad=0)
    cv.mul(line([(0.72, 0.865), (0.87, 0.845)], mw(0.006, 0.002)) * pet, 0.3)
    S(cv, ell(cx, 0.875, 0.10, 0.03), '#c8962e', bv=0.012, gl=0.6, sh=0.4)
    body = union(ell(cx, 0.64, 0.22, 0.21), rect(cx - 0.045, 0.33, cx + 0.045, 0.50))
    S(cv, body, rgrad(cx - 0.08, 0.56, 0.32, '#5a7af0', '#0a1458'), bv=0.05, gl=0.75, sh=0.5, grad=0)
    gb = np.clip(ell(cx, 0.665, 0.22, 0.06) - ell(cx, 0.64, 0.23, 0.05), 0, 1) * body
    D(cv, gb, '#f0c050', ol=0.3, bv=0.004, gl=0.6)
    S(cv, ell(cx, 0.33, 0.072, 0.024), '#f0c050', bv=0.01, gl=0.7, sh=0.2)
    S(cv, union(ell(cx, 0.262, 0.046, 0.05), poly([(cx - 0.032, 0.27), (cx + 0.032, 0.27), (cx, 0.16)])), agrad('#ffe08a', '#a8741c', 50), bv=0.015, gl=0.7, sh=0.3, grad=0)
    cv.add('#ffffff', blur(ellp(cx - 0.11, 0.57, 0.035, 0.08, ang=25), 0.015) * 0.6)
    glint(cv, cx - 0.10, 0.52, 0.05, '#ffffff', 0.9)
    return fin(cv, 'azure')


@reg()
def hz_tech_mineral_acids():
    cv = Canvas(8102)
    K.parchment(cv, '#dcc496')
    fm = rect(0.07, 0.59, 0.43, 0.91)
    S(cv, fm, '#a8543a', bv=0.015, gl=0.2, sh=0.45)
    bricks(cv, fm, 0.07, 0.43, 0.59, 0.91, 0.07, 0.035, '#4a1e12', 0.45, mw(0.006, 0.002))
    door = union(rect(0.18, 0.75, 0.32, 0.89), ell(0.25, 0.75, 0.07, 0.05))
    cv.over('#2a0c04', door)
    cv.glow(door, '#ff7a1a', 0.03, 0.8)
    K.flame(cv, 0.25, 0.89, 0.12)
    S(cv, rect(0.05, 0.565, 0.45, 0.60), '#7a3a26', bv=0.008, sh=0.3)
    bulb = ell(0.25, 0.45, 0.13, 0.12)
    neck = ribbon(bez((0.30, 0.37), (0.48, 0.30), (0.71, 0.585), 20), 0.07, 0.022)
    cv.over('#c8e040', bulb * band(0.47, 1.0) * 0.85)
    glass(cv, union(bulb, neck), '#eef8ff', a=0.28, rim=0.85, ol=0.7, ow=mw(0.013, 0.005))
    cv.add('#ffffff', blur(ellp(0.2, 0.40, 0.025, 0.05, ang=30), 0.01) * 0.7)
    S(cv, lines([[(0.70, 0.86), (0.67, 0.93)], [(0.86, 0.86), (0.89, 0.93)]], mw(0.016, 0.006)), '#3a3a3e', bv=0.004, sh=0.2)
    rec = union(ell(0.78, 0.75, 0.12, 0.115), rect(0.745, 0.58, 0.815, 0.66))
    cv.over('#c8e040', ell(0.78, 0.75, 0.12, 0.115) * band(0.76, 1.0) * 0.9)
    cv.add('#f0ffb0', ell(0.78, 0.76, 0.11, 0.012) * 0.5)
    glass(cv, rec, '#eef8ff', a=0.25, rim=0.85, ol=0.7, ow=mw(0.013, 0.005))
    cv.add('#ffffff', blur(ellp(0.73, 0.70, 0.02, 0.045, ang=25), 0.01) * 0.7)
    dm = drop_m(0.72, 0.625, 0.013, -90)
    S(cv, dm, '#d8f050', bv=0.006, gl=0.8, sh=0.2)
    steam(cv, 0.80, 0.57, 0.16, n=2, w=mw(0.02, 0.008), a=0.4, spread=0.04, col='#eef6c8')
    return fin(cv, 'azure')


@reg()
def hz_tech_heavy_chemicals():
    cv = Canvas(8103)
    K.parchment(cv, '#d4bc94')
    K.puff(cv, 0.80, 0.07, 0.07, n=4, col='#a8a49e', drift=(0.045, -0.006))
    ch = poly([(0.69, 0.90), (0.87, 0.90), (0.83, 0.10), (0.73, 0.10)])
    S(cv, ch, hgrad('#c8684a', '#6a2a1a', 0.69, 0.87), bv=0.015, gl=0.2, sh=0.45, grad=0)
    bricks(cv, ch, 0.69, 0.87, 0.10, 0.90, 0.045, 0.03, '#3a1810', 0.35, mw(0.005, 0.002))
    S(cv, rect(0.715, 0.075, 0.845, 0.11), '#4a241a', bv=0.006, sh=0.2)
    lead = '#8c949e'
    S(cv, lines([[(0.08, 0.83), (0.08, 0.30)], [(0.62, 0.83), (0.62, 0.30)], [(0.08, 0.56), (0.62, 0.56)]], mw(0.024, 0.009)), '#5a3a22', bv=0.006, sh=0.3)
    for (x0, y0, x1, y1) in ((0.10, 0.28, 0.60, 0.54), (0.10, 0.58, 0.60, 0.82)):
        S(cv, rect(x0, y0, x1, y1), vgrad(lighten(lead, 0.15), darken(lead, 0.3), y0, y1), bv=0.015, gl=0.5, sh=0.35, grad=0)
        cv.mul(lines([[(x0 + (x1 - x0) * k / 5.0, y0 + 0.01), (x0 + (x1 - x0) * k / 5.0, y1 - 0.01)] for k in range(1, 5)], mw(0.006, 0.002)), 0.3)
    S(cv, line([(0.60, 0.40), (0.70, 0.40)], mw(0.03, 0.012)), '#5a5e66', bv=0.006, sh=0.2)
    sack = spoly([(0.24, 0.94), (0.20, 0.76), (0.27, 0.64), (0.35, 0.60), (0.45, 0.60), (0.53, 0.65), (0.58, 0.77), (0.55, 0.94)])
    S(cv, sack, '#f6f4ee', bv=0.05, gl=0.25, sh=0.5)
    S(cv, union(ell(0.40, 0.585, 0.045, 0.03), poly([(0.37, 0.58), (0.43, 0.58), (0.45, 0.52), (0.35, 0.52)])), '#ece8de', bv=0.015, gl=0.2, sh=0.25)
    D(cv, rect(0.355, 0.585, 0.445, 0.6), '#a88a5a', ol=0.4)
    hx, hy, r = 0.39, 0.78, 0.075
    hexo = np.clip(polys([hexpts(hx, hy, r, 30)]) - polys([hexpts(hx, hy, r * 0.72, 30)]), 0, 1)
    cv.over('#1c2a6a', hexo * 0.9)
    cv.over('#1c2a6a', lines([[(hx, hy - r * 0.7), (hx, hy + r * 0.7)], [(hx - r * 0.6, hy - r * 0.35), (hx + r * 0.6, hy + r * 0.35)]], mw(0.01, 0.004)) * 0.8)
    return fin(cv, 'azure')


@reg()
def hz_tech_pneumatic_chemistry():
    cv = Canvas(8104)
    K.parchment(cv, '#dac6a0')
    S(cv, ell(0.5, 0.76, 0.45, 0.15), vgrad('#efe6d2', '#a89a80', 0.62, 0.9), bv=0.03, gl=0.4, sh=0.5, grad=0)
    water = ell(0.5, 0.74, 0.40, 0.11)
    D(cv, water, vgrad('#7ac0e8', '#2a6aa8', 0.63, 0.85), ol=0.5)
    cv.add('#ffffff', blur(ellp(0.36, 0.71, 0.10, 0.02), 0.01) * 0.3)
    fl = union(ell(0.16, 0.42, 0.09), rect(0.14, 0.26, 0.18, 0.36))
    cv.over('#c87a5a', ell(0.16, 0.42, 0.09) * band(0.43, 1.0) * 0.8)
    glass(cv, fl, '#eef8ff', a=0.25, rim=0.85, ol=0.7, ow=mw(0.013, 0.005))
    K.flame(cv, 0.16, 0.60, 0.08, glow=True)
    tube = sline([(0.16, 0.27), (0.20, 0.22), (0.30, 0.22), (0.36, 0.30), (0.37, 0.70), (0.42, 0.79), (0.55, 0.80), (0.60, 0.74)], mw(0.026, 0.009), n=8)
    glass(cv, tube, '#eef8ff', a=0.35, rim=0.8, ol=0.65, ow=mw(0.011, 0.004), rw=mw(0.01, 0.004))
    jx0, jx1, jt = 0.48, 0.78, 0.15
    jar = union(rect(jx0, jt + 0.15, jx1, 0.76), ell((jx0 + jx1) / 2, jt + 0.15, (jx1 - jx0) / 2, 0.15) * band(-1, jt + 0.15))
    cv.over('#4a9ad8', jar * band(0.47, 1.0) * 0.55)
    cv.add('#ffffff', jar * band(0.465, 0.48) * 0.5)
    bub = ells([(0.60 + 0.03 * math.sin(k * 1.7), 0.72 - 0.05 * k, 0.012 + 0.004 * (k % 3), 0.012 + 0.004 * (k % 3)) for k in range(6)])
    S(cv, bub, '#e8f4ff', bv=0.006, gl=0.8, sh=0, ol=0.4)
    glass(cv, jar, '#eef6ff', a=0.22, rim=0.9, ol=0.75, ow=mw(0.013, 0.005))
    cv.add('#ffffff', blur(line([(jx0 + 0.04, jt + 0.1), (jx0 + 0.04, 0.68)], 0.02), 0.008) * 0.55)
    return fin(cv, 'azure')


@reg()
def hz_tech_periodic_law():
    cv = Canvas(8105)
    field(cv, '#a02c2c', '#360808', cy=0.5)
    tiles = [(0.08, 0.42, 0.42), (0.53, 0.42, 0.18), (0.63, 0.24, 0.16), (0.73, 0.08, 0.14)]
    tints = ('#f2d8a0', '#f0c0b0', '#c8d8e8', '#fbf6e6')
    for i, (x, y, s) in enumerate(tiles[::-1]):
        S(cv, rrect(x, y, x + s, y + s, s * 0.08), vgrad(lighten(tints[i], 0.3), darken(tints[i], 0.12), y, y + s), bv=s * 0.08, gl=0.4, sh=0.5, grad=0)
        D(cv, np.clip(rrect(x + s * 0.06, y + s * 0.06, x + s * 0.94, y + s * 0.94, s * 0.05) - rrect(x + s * 0.09, y + s * 0.09, x + s * 0.91, y + s * 0.91, s * 0.04), 0, 1),
          '#a82a2a', ol=0.2)
        if i < 3:
            gx, gy = x + s * 0.5, y + s * 0.52
            cv.over('#141018', ring(gx, gy, s * 0.30, s * 0.14, mw(0.012, 0.005)) * 0.9)
            cv.over('#141018', rot(ring(gx, gy, s * 0.30, s * 0.14, mw(0.012, 0.005)), 70, gx, gy) * 0.9)
            cv.over('#141018', ell(gx, gy, s * 0.08) * 0.95)
    x, y, s = tiles[0]
    cx, cy = x + s * 0.5, y + s * 0.56
    cv.over('#141018', ell(cx, cy, s * 0.11))
    cv.over('#141018', ring(cx, cy, s * 0.30, s * 0.13, mw(0.016, 0.006)))
    cv.over('#141018', rot(ring(cx, cy, s * 0.30, s * 0.13, mw(0.016, 0.006)), 60, cx, cy))
    cv.over('#141018', rot(ring(cx, cy, s * 0.30, s * 0.13, mw(0.016, 0.006)), -60, cx, cy))
    cv.over('#a82a2a', ells([(x + s * 0.17 + 0.045 * k, y + s * 0.17, s * 0.03, s * 0.03) for k in range(3)]))
    cv.over('#141018', rect(x + s * 0.22, y + s * 0.84, x + s * 0.78, y + s * 0.87))
    return fin(cv, 'azure')


@reg()
def hz_tech_petrochemicals():
    cv = Canvas(8106)
    field(cv, '#26405a', '#08101a', cy=0.4)
    cx, x0, x1 = 0.40, 0.31, 0.49
    for (y, c) in ((0.30, '#d8322a'), (0.50, '#f0c020'), (0.70, '#2a6ad8')):
        S(cv, sline([(x1 - 0.01, y), (0.80, y), (0.86, y + 0.04), (0.87, 0.92)], mw(0.05, 0.02), n=8), c, bv=0.018, gl=0.6, sh=0.4)
        S(cv, rect(x1 - 0.005, y - 0.04, x1 + 0.04, y + 0.04), '#8a949e', bv=0.008, gl=0.5, sh=0.2)
    S(cv, union(rect(x0, 0.16, x1, 0.88), ell(cx, 0.16, (x1 - x0) / 2, 0.035)), hgrad('#e2e8ee', '#5a6470', x0, x1), bv=0.02, gl=0.55, grad=0)
    for y in (0.24, 0.40, 0.56, 0.72):
        S(cv, rect(x0 - 0.03, y, x1 + 0.03, y + 0.018), '#4a525c', bv=0.004, gl=0.4, sh=0.2)
    cv.mul(lines([[(x0 + 0.03, 0.18), (x0 + 0.03, 0.86)], [(x0 + 0.06, 0.18), (x0 + 0.06, 0.86)]], mw(0.006, 0.002)), 0.3)
    S(cv, rect(cx - 0.008, 0.06, cx + 0.008, 0.15), '#5a6470', bv=0.003, sh=0.2)
    K.flame(cv, cx, 0.075, 0.09)
    S(cv, rect(0.18, 0.87, 0.62, 0.93), '#4a5058', bv=0.008, sh=0.3)
    return fin(cv, 'azure')


@reg()
def hz_tech_molecular_machines():
    cv = Canvas(8107)
    field(cv, '#1a2a5a', '#04081a', cy=0.45)
    A, B = (0.15, 0.72), (0.85, 0.30)
    ux, uy = B[0] - A[0], B[1] - A[1]
    ang = math.degrees(math.atan2(uy, ux))
    t = 0.40
    rc = (A[0] + ux * t, A[1] + uy * t)
    back = ellp(rc[0], rc[1], 0.075, 0.17, ang=ang)
    ringm = np.clip(back - ellp(rc[0], rc[1], 0.035, 0.105, ang=ang), 0, 1)
    nx, ny = -uy, ux
    side = (XN - rc[0]) * ux + (YN - rc[1]) * uy
    front = ringm * (side < 0.0)
    cv.glow(ringm, '#3ae0ff', 0.04, 0.8)
    S(cv, ringm, '#38c8f0', bv=0.03, gl=0.7, sh=0.2, grad=0)
    rod = line([A, B], mw(0.05, 0.02))
    cv.glow(rod, '#a060ff', 0.03, 0.7)
    S(cv, rod, '#9a6ae8', bv=0.02, gl=0.6, sh=0.3)
    cv.shape(front, '#4ad8ff', bevel=0.03, gloss=0.7, shadow=0, outline=0.5, ow=mw(0.012, 0.005), grad=0)
    for p in (A, B):
        S(cv, ell(p[0], p[1], 0.085), rgrad(p[0] - 0.03, p[1] - 0.03, 0.12, '#f4eaff', '#6a3ac0'), bv=0.04, gl=0.8, sh=0.4, grad=0)
    L = math.hypot(ux, uy)
    o = (nx / L * -0.12, ny / L * -0.12)
    a0 = (A[0] + ux * 0.50 + o[0], A[1] + uy * 0.50 + o[1])
    a1 = (A[0] + ux * 0.72 + o[0], A[1] + uy * 0.72 + o[1])
    hd_ = (ux / L, uy / L)
    arrow = union(line([a0, a1], mw(0.022, 0.008)),
                  poly([(a1[0] + hd_[0] * 0.05, a1[1] + hd_[1] * 0.05), (a1[0] - hd_[1] * 0.035, a1[1] + hd_[0] * 0.035),
                        (a1[0] + hd_[1] * 0.035, a1[1] - hd_[0] * 0.035)]))
    S(cv, arrow, '#ffffff', bv=0.006, gl=0.3, sh=0.3)
    return fin(cv, 'azure')


@reg()
def hz_kohl_maker():
    cv = Canvas(8108)
    K.interior(cv, '#5a3e22', '#d8b080', 0.5, 0.34)
    S(cv, rect(-0.3, 0.80, 1.3, 1.05), vgrad('#c89a5a', '#7a5428', 0.8, 1.0), bv=0.01, sh=0.3)
    cv.mul(lines([[(x, 0.80), (x - 0.05, 1.0)] for x in np.arange(-0.2, 1.3, 0.05)], mw(0.006, 0.002)) * band(0.8, 1.0), 0.15)
    sm = spoly([(0.66, 0.86), (0.74, 0.82), (0.86, 0.835), (0.92, 0.87), (0.82, 0.90), (0.70, 0.895)])
    cv.over('#141210', sm * 0.85)
    cv.mul(blur(sm, 0.01), 0.2)
    S(cv, union(ell(0.88, 0.82, 0.045, 0.03), ell(0.84, 0.835, 0.03, 0.022)), '#2a9a5a', bv=0.012, gl=0.5, sh=0.4)
    cx = 0.42
    S(cv, ell(cx, 0.83, 0.10, 0.03), '#e8dcc0', bv=0.01, gl=0.3, sh=0.4)
    body = union(ell(cx, 0.64, 0.19, 0.17), rect(cx - 0.07, 0.42, cx + 0.07, 0.52), rect(cx - 0.05, 0.78, cx + 0.05, 0.83))
    S(cv, body, rgrad(cx - 0.06, 0.56, 0.28, '#fffaf0', '#c8b48e'), bv=0.05, gl=0.4, sh=0.5, grad=0)
    vein = lines([[(cx - 0.17, 0.60), (cx - 0.05, 0.66), (cx + 0.06, 0.62), (cx + 0.17, 0.68)], [(cx - 0.12, 0.72), (cx + 0.02, 0.76), (cx + 0.12, 0.72)]], mw(0.008, 0.003))
    cv.over('#b8a07a', vein * body * 0.5)
    S(cv, ell(cx, 0.42, 0.13, 0.04), '#f6efe0', bv=0.012, gl=0.4, sh=0.2)
    D(cv, ell(cx, 0.42, 0.065, 0.02), '#18140f', ol=0.4)
    S(cv, line([(cx - 0.22, 0.36), (cx + 0.24, 0.46)], mw(0.024, 0.009)), '#8a5a2a', bv=0.008, gl=0.5, sh=0.35)
    S(cv, ell(cx + 0.24, 0.46, mw(0.02, 0.008)), '#202020', bv=0.004, sh=0.2)
    return fin(cv, 'bronze')


@reg()
def hz_aqua_fortis_works():
    cv = Canvas(8109)
    K.interior(cv, '#1e1a18', '#5a4a3e', 0.35, 0.5)
    cv.add('#ff8a3a', rmask(0.26, 0.72, 0.5) ** 2 * 0.35)
    fm = union(rect(0.08, 0.50, 0.44, 0.86), ell(0.26, 0.50, 0.18, 0.05))
    S(cv, fm, '#9a5038', bv=0.015, gl=0.2, sh=0.4)
    bricks(cv, fm, 0.08, 0.44, 0.50, 0.86, 0.07, 0.036, '#3a160c', 0.45, mw(0.006, 0.002))
    door = union(rect(0.20, 0.70, 0.32, 0.84), ell(0.26, 0.70, 0.06, 0.04))
    cv.over('#2a0c04', door)
    cv.glow(door, '#ff7a1a', 0.03, 0.9)
    K.flame(cv, 0.26, 0.84, 0.10)
    cuc = union(ell(0.26, 0.38, 0.11, 0.10), rect(0.23, 0.22, 0.29, 0.30))
    cv.over('#e8d060', ell(0.26, 0.38, 0.11, 0.10) * band(0.41, 1.0) * 0.8)
    glass(cv, cuc, '#eef8ff', a=0.28, rim=0.85, ol=0.7, ow=mw(0.013, 0.005))
    head_m = union(ell(0.26, 0.20, 0.06, 0.045), ribbon(bez((0.30, 0.19), (0.52, 0.10), (0.70, 0.44), 20), 0.04, 0.02))
    glass(cv, head_m, '#eef8ff', a=0.3, rim=0.85, ol=0.7, ow=mw(0.012, 0.005))
    S(cv, union(rect(0.63, 0.66, 0.85, 0.70), lines([[(0.65, 0.70), (0.63, 0.86)], [(0.83, 0.70), (0.85, 0.86)]], mw(0.016, 0.006))), '#6a4024', bv=0.006, sh=0.3)
    rec = union(ell(0.74, 0.56, 0.10, 0.10), rect(0.715, 0.40, 0.765, 0.48))
    cv.over('#f0e070', ell(0.74, 0.56, 0.10, 0.10) * band(0.58, 1.0) * 0.8)
    glass(cv, rec, '#eef8ff', a=0.25, rim=0.85, ol=0.7, ow=mw(0.013, 0.005))
    S(cv, ell(0.62, 0.89, 0.25, 0.07), vgrad('#e8e2d6', '#9a948a', 0.82, 0.96), bv=0.02, gl=0.5, sh=0.5, grad=0)
    D(cv, ell(0.62, 0.885, 0.20, 0.05), '#7a7268', ol=0.4)
    S(cv, ell(0.56, 0.885, 0.07, 0.035), rgrad(0.54, 0.875, 0.08, '#fff2a0', '#c08a18'), bv=0.012, gl=0.8, sh=0.3, grad=0)
    S(cv, ell(0.70, 0.885, 0.065, 0.032), rgrad(0.68, 0.875, 0.08, '#ffffff', '#8a929e'), bv=0.012, gl=0.8, sh=0.3, grad=0)
    return fin(cv, 'bronze')


@reg()
def hz_alkali_works():
    cv = Canvas(8110)
    cv.fill(vgrad('#7a8088', '#d0ccc2', 0.0, 0.84))
    chimney(cv, 0.80, 0.86, 0.72, 0.065, smoke=0.07, smokec='#9a968e')
    S(cv, rect(-0.3, 0.84, 1.3, 1.05), vgrad('#6a6258', '#3a342e', 0.84, 1.0), bv=0.005, sh=0)
    fm = rect(0.06, 0.56, 0.72, 0.88)
    S(cv, fm, '#a8503a', bv=0.015, gl=0.2, sh=0.45)
    bricks(cv, fm, 0.06, 0.72, 0.56, 0.88, 0.07, 0.035, '#3a160c', 0.45, mw(0.006, 0.002))
    for x in (0.22, 0.52):
        door = union(rect(x - 0.06, 0.73, x + 0.06, 0.86), ell(x, 0.73, 0.06, 0.04))
        cv.over('#2a0c04', door)
        cv.glow(door, '#ff7a1a', 0.03, 0.9)
        cv.add('#ffb050', door * vmask(0.86, 0.75) * 0.6)
    S(cv, poly([(0.03, 0.50), (0.75, 0.50), (0.73, 0.58), (0.05, 0.58)]), '#3a3a40', bv=0.01, gl=0.5, sh=0.3)
    heap = union(ell(0.25, 0.51, 0.18, 0.07), ell(0.50, 0.505, 0.17, 0.06)) * band(-1, 0.52)
    S(cv, heap, '#f6f4f0', bv=0.03, gl=0.2, sh=0.15)
    steam(cv, 0.30, 0.44, 0.24, n=3, w=mw(0.03, 0.012), a=0.45, spread=0.08, col='#ffffff')
    steam(cv, 0.52, 0.45, 0.20, n=2, w=mw(0.03, 0.012), a=0.4, spread=0.08, col='#ffffff', phase=1.3)
    return fin(cv, 'bronze')


@reg(True)
def hz_alkali_inspectorate():
    cv = Canvas(8111)
    if ICON:
        field(cv, '#24386a', '#0a1430', cy=0.5)
        cx, cy, r = 0.54, 0.58, 0.29
        S(cv, ell(cx, cy, r + 0.04), agrad('#ffe08a', '#8a5a14', 50), bv=0.03, gl=0.7, sh=0.5, grad=0)
        D(cv, ell(cx, cy, r), rgrad(cx - 0.06, cy - 0.08, 0.4, '#3a56a8', '#101c4a'), ol=0.5, bv=0.02, gl=0.3)
        S(cv, poly([(cx - 0.075, cy + 0.22), (cx - 0.005, cy + 0.22), (cx - 0.02, cy - 0.10), (cx - 0.06, cy - 0.10)]), '#f4f4f2', bv=0.012, gl=0.3, sh=0.3)
        S(cv, rect(cx - 0.07, cy - 0.125, cx - 0.01, cy - 0.095), '#f4f4f2', bv=0.006, sh=0.2)
        cl = union(ell(cx + 0.03, cy - 0.15, 0.06, 0.045), ell(cx + 0.10, cy - 0.17, 0.065, 0.055), ell(cx + 0.16, cy - 0.13, 0.05, 0.04), ell(cx + 0.08, cy - 0.11, 0.07, 0.04))
        S(cv, cl, '#cdd2da', bv=0.03, gl=0.3, sh=0.3)
        S(cv, rr(cx + 0.09, cy - 0.14, 0.30, mw(0.045, 0.018), 35, 0.01), agrad('#ffe08a', '#a06a14', 50), bv=0.012, gl=0.7, sh=0.4, grad=0)
        crown(cv, cx, cy - r - 0.04, 0.22)
        return fin(cv, 'silver', 'silver')
    # a Lancashire alkali works in the 1860s
    cv.fill(vgrad('#6a6c72', '#c8c4ba', 0.0, 0.66))
    n = noise(cv.rng, 3, 3)
    cv.over('#8a847a', np.clip((n - 0.5) * 2.2, 0, 1) * 0.4 * vmask(0.7, 0.0))
    for (x, h, w, sm) in ((-0.17, 0.48, 0.03, 0.06), (0.62, 0.56, 0.035, 0.08), (0.80, 0.44, 0.03, 0.06), (1.16, 0.52, 0.032, 0.07)):
        chimney(cv, x, 0.62, h, w, smoke=sm, smokec='#a8a298')
    for (x0, x1, h, rh, side) in ((-0.3, -0.02, 0.12, 0.06, True), (-0.04, 0.18, 0.15, 0.08, False), (0.46, 0.74, 0.12, 0.06, True),
                                  (0.72, 0.92, 0.15, 0.08, False), (0.92, 1.3, 0.12, 0.06, True)):
        shed(cv, x0, x1, 0.66, h, rh, '#9a5038', '#4a4e58', side)
    S(cv, rect(XMIN - 0.1, 0.64, XMAX + 0.1, 1.05), vgrad('#6e665a', '#3a342c', 0.64, 1.0), bv=0.004, sh=0)
    tex(cv, band(0.64, 1.0), 16, 0.2)
    tw = rect(0.22, 0.08, 0.38, 0.84)
    S(cv, tw, hgrad('#b8604a', '#5a2418', 0.22, 0.38), bv=0.012, gl=0.2, sh=0.45, grad=0)
    bricks(cv, tw, 0.22, 0.38, 0.08, 0.84, 0.04, 0.022, '#3a160c', 0.3, 0.002)
    S(cv, rect(0.205, 0.04, 0.395, 0.09), '#4a4e56', bv=0.008, gl=0.4, sh=0.3)
    S(cv, lines([[(0.36, 0.09), (0.36, 0.84)], [(0.39, 0.09), (0.39, 0.84)]] + [[(0.36, y), (0.39, y)] for y in np.arange(0.12, 0.84, 0.03)], 0.004), '#2a2a2e', bv=0, sh=0.2, ol=0.3)
    S(cv, line([(0.38, 0.76), (0.60, 0.76)], 0.035, round_caps=False), '#3a3a40', bv=0.01, gl=0.5, sh=0.3)
    S(cv, line([(0.13, 0.80), (0.22, 0.80)], 0.03, round_caps=False), '#3a3a40', bv=0.01, gl=0.5, sh=0.3)
    for (x, y, w) in ((0.90, 0.95, 0.15), (1.10, 0.90, 0.13), (0.76, 0.99, 0.10), (-0.12, 0.93, 0.12), (0.05, 0.97, 0.09)):
        S(cv, ell(x, y, w, w * 0.5) * band(-1, y), '#f2f0ea', bv=0.03, gl=0.15, sh=0.3)
    for (x, d) in ((-0.05, 1), (1.02, -1)):
        tiny(cv, x, 0.74, 0.11, '#3a3630', SK['tan'], d=d, arm=60, arm2=40, hat='cap', hatc='#2a2622')
        S(cv, poly([(x + d * 0.03, 0.70), (x + d * 0.10, 0.70), (x + d * 0.09, 0.73), (x + d * 0.04, 0.73)]), '#6a4a2a', bv=0.003, sh=0.2)
        S(cv, ell(x + d * 0.065, 0.695, 0.035, 0.012) * band(-1, 0.70), '#f4f2ec', bv=0.004, sh=0)
    ins = P(cv, 0.49, 0.95, 0.42, 1, '#1c1c22', 'light', hat='tall', hatc='#121216', hand=(0.55, 0.69), hand2=(0.45, 0.67), legc='#24242a', collar='#f2f0ea')
    beard(cv, ins['head'], 1, '#6a5440', 1.3)
    S(cv, rect(0.535, 0.665, 0.575, 0.72), '#2a2018', bv=0.004, sh=0.2)
    S(cv, rect(0.565, 0.67, 0.572, 0.715), '#f2ead6', bv=0, sh=0, ol=0.2)
    glass(cv, union(rect(0.437, 0.62, 0.453, 0.69), ell(0.445, 0.69, 0.012)), '#dff0f8', a=0.4, rim=0.9, ol=0.6)
    S(cv, rect(0.438, 0.61, 0.452, 0.625), '#8a5a30', bv=0.002, sh=0)
    mgr = P(cv, 0.68, 0.94, 0.40, -1, '#4a3a2a', 'tan', hat='bowler', hatc='#2a2018', hand=(0.60, 0.40), hand2=(0.71, 0.70), legc='#3a3028')
    beard(cv, mgr['head'], -1, '#3a2a1e', 0.6)
    return fin(cv, 'silver', 'silver')


@reg(True)
def hz_st_rollox_chemical_works():
    cv = Canvas(8112)
    cv.fill(vgrad('#9aa4ae', '#e8e0cc', 0.0, 0.8))
    n = noise(cv.rng, 3, 3)
    cv.over('#a49a8a', np.clip((n - 0.5) * 2.2, 0, 1) * 0.35 * vmask(0.8, 0.1))
    sx = 0.58
    K.puff(cv, sx + 0.02, 0.05, mw(0.06, 0.05), n=6, col='#6a665e', drift=(mw(0.05, 0.07), 0.002), a=0.75)
    base = 0.86 if ICON else 0.80
    if not ICON:
        for (x, h, w) in ((-0.10, 0.30, 0.025), (0.20, 0.26, 0.022), (0.88, 0.32, 0.026), (1.15, 0.24, 0.022)):
            chimney(cv, x, 0.62, h, w, smoke=0.05, smokec='#8a857c')
    rows = ((0.62, (0.10, 0.16, 0.10, 0.18, 0.12, 0.14, 0.11)), (0.72, (0.14, 0.12, 0.16, 0.12, 0.15, 0.13)), (base, (0.16, 0.18, 0.14, 0.17, 0.15)))
    for ri, (yb, hs) in enumerate(rows):
        n_ = len(hs)
        span0, span1 = (0.04, 0.96) if ICON else (XMIN - 0.05, XMAX + 0.05)
        wdt = (span1 - span0) / n_
        for i, h in enumerate(hs):
            x0 = span0 + i * wdt + 0.005
            col = ('#a8543c', '#b8644a', '#9a4a34', '#8c929a')[(i + ri) % 4]
            shed(cv, x0, x0 + wdt - 0.01, yb, h * (0.6 + 0.2 * ri), 0.06 if (i + ri) % 2 else 0.04, col, '#3e424a', side=(i + ri) % 2 == 0)
    stalk = poly([(sx - 0.042, base), (sx + 0.042, base), (sx + 0.018, 0.08), (sx - 0.018, 0.08)])
    S(cv, stalk, hgrad('#c87458', '#5a2416', sx - 0.04, sx + 0.04), bv=0.012, gl=0.25, sh=0.4, grad=0)
    bricks(cv, stalk, sx - 0.045, sx + 0.045, 0.08, base, 0.03, 0.02, '#3a160c', 0.25, mw(0.004, 0.0015))
    S(cv, rect(sx - 0.03, 0.065, sx + 0.03, 0.09), '#4a2418', bv=0.005, sh=0.2)
    S(cv, rect(sx - 0.026, 0.16, sx + 0.026, 0.172), '#5a2a1c', bv=0.003, sh=0, ol=0.3)
    S(cv, rect(sx - 0.05, base - 0.05, sx + 0.05, base), '#7a3a26', bv=0.006, sh=0.3)
    if ICON:
        return fin(cv, 'gold', 'gold')
    # Glasgow in the 1840s: the Monkland Canal, its wharf and the barges
    S(cv, rect(XMIN - 0.1, 0.80, XMAX + 0.1, 0.845), '#8a8478', bv=0.006, gl=0.2, sh=0.3)
    cv.mul(lines([[(x, 0.80), (x, 0.845)] for x in np.arange(XMIN, XMAX, 0.07)], 0.002), 0.25)
    cv.over(vgrad('#4a6a52', '#1a3024', 0.845, 1.0), band(0.845, 1.02))
    cv.over('#3a2018', blur(rect(sx - 0.03, 0.85, sx + 0.03, 1.0), 0.01) * 0.35)
    cv.add('#cfd8c0', lines([[(x, 0.87 + 0.03 * (k % 4)), (x + 0.06, 0.87 + 0.03 * (k % 4))] for k, x in enumerate(np.arange(XMIN, XMAX, 0.09))], 0.002) * 0.25)
    for (x0, x1, cargo) in ((-0.20, 0.22, '#f2f0e8'), (0.70, 1.12, '#1c1a1a')):
        S(cv, poly([(x0, 0.88), (x1, 0.88), (x1 - 0.03, 0.93), (x0 + 0.02, 0.93)]), '#3a2618', bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell((x0 + x1) / 2, 0.885, (x1 - x0) * 0.42, 0.04) * band(-1, 0.885), cargo, bv=0.015, gl=0.2, sh=0.2)
    tiny(cv, 0.12, 0.88, 0.10, '#3a342c', SK['tan'], d=1, arm=70, arm2=-10, hat='cap', hatc='#2a2622')
    for (x, d) in ((0.36, 1), (0.80, -1), (1.05, -1)):
        tiny(cv, x, 0.82, 0.12, '#4a4038', SK['tan'], d=d, arm=60, arm2=40, hat='cap', hatc='#2a2622')
        S(cv, poly([(x + d * 0.03, 0.78), (x + d * 0.11, 0.78), (x + d * 0.10, 0.81), (x + d * 0.04, 0.81)]), '#6a4a2a', bv=0.003, sh=0.2)
        S(cv, ell(x + d * 0.07, 0.775, 0.04, 0.015) * band(-1, 0.78), '#f8f6f0', bv=0.004, sh=0)
        S(cv, ell(x + d * 0.12, 0.81, 0.012), '#2a2a2a', bv=0.002, sh=0.1)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_soda_water_works():
    cv = Canvas(8113)
    K.interior(cv, '#1a3a3c', '#5a9a96', 0.5, 0.36)
    for y in (0.30, 0.56):
        S(cv, rect(-0.3, y, 1.3, y + 0.02), '#6a4a2e', bv=0.004, sh=0.3)
        for x in np.arange(0.04, 0.98, 0.075):
            glass(cv, union(rect(x - 0.022, y - 0.12, x + 0.022, y), rect(x - 0.008, y - 0.16, x + 0.008, y - 0.11)), '#9ad8d0', a=0.35, rim=0.5, ol=0.4)
    cv.mul(band(0, 0.62), 0.35)
    S(cv, rect(-0.3, 0.86, 1.3, 1.05), '#5a3e26', bv=0.008, sh=0.2)
    cx, x0, x1 = 0.48, 0.36, 0.60
    bottle = union(rect(x0, 0.34, x1, 0.86), ell(cx, 0.86, (x1 - x0) / 2, 0.03), ell(cx, 0.34, (x1 - x0) / 2, 0.035))
    cv.over('#7ac0e0', bottle * 0.55)
    bub = ells([(x0 + 0.03 + (x1 - x0 - 0.06) * cv.rng.random(), 0.38 + 0.46 * cv.rng.random(), r, r) for r in (0.008 + 0.012 * cv.rng.random(20))])
    cv.add('#ffffff', bub * 0.8)
    S(cv, line([(cx, 0.32), (cx, 0.84)], mw(0.012, 0.004)), '#d8eef6', bv=0.003, gl=0.5, sh=0, ol=0.3)
    glass(cv, bottle, '#cfeef8', a=0.25, rim=0.9, ol=0.75, ow=mw(0.013, 0.005))
    cv.add('#ffffff', blur(line([(x0 + 0.03, 0.38), (x0 + 0.03, 0.82)], 0.022), 0.008) * 0.6)
    S(cv, union(rect(cx - 0.085, 0.22, cx + 0.085, 0.34), ell(cx, 0.22, 0.085, 0.03)), hgrad('#ffffff', '#6a7480', cx - 0.085, cx + 0.085), bv=0.02, gl=0.8, sh=0.3, grad=0)
    S(cv, union(line([(cx + 0.06, 0.25), (cx + 0.24, 0.20)], mw(0.034, 0.013)), ell(cx + 0.245, 0.205, 0.022)), '#e8eef4', bv=0.01, gl=0.8, sh=0.3)
    S(cv, line([(cx - 0.05, 0.20), (cx - 0.02, 0.10), (cx + 0.10, 0.08)], mw(0.03, 0.011)), '#d0d8e0', bv=0.008, gl=0.8, sh=0.3)
    cv.add('#ffffff', ells([(cx + 0.26 + 0.03 * k, 0.21 + 0.012 * k, 0.008, 0.008) for k in range(3)]) * 0.7)
    return fin(cv, 'bronze')


@reg(True)
def hz_lavoisier_laboratory():
    cv = Canvas(8114)
    if ICON:
        cv.fill(vgrad('#efe4cc', '#b8a688', 0.0, 0.86))
        cv.add('#ffffff', rmask(0.3, 0.2, 0.6) ** 2 * 0.3)
        planks(cv, 0.88, '#7a5232', vx=0.5, vy=0.4)
        gasometer(cv, 0.44, 0.88, 0.80)
        S(cv, rect(0.68, 0.84, 0.94, 0.87), '#8a6a3a', bv=0.004, gl=0.5, sh=0.4)
        bell_jar(cv, 0.81, 0.84, 0.08, 0.22)
        return fin(cv, 'gold', 'gold')
    # the Arsenal laboratory, Paris, the 1780s
    cv.fill(vgrad('#f4ecdc', '#d6c8ac', 0.0, 0.72))
    tex(cv, band(0, 0.72), 5, 0.06)
    for x in (-0.12, 0.12, 0.88, 1.12):
        tall_window(cv, x - 0.07, 0.06, x + 0.07, 0.58, lit='#fff6dc', frame='#f6f0e2', glow=0.5)
        cv.add('#fff2d0', poly([(x - 0.07, 0.58), (x + 0.07, 0.58), (x + 0.25 * (1 if x < 0.5 else -1) + 0.07, 1.0), (x + 0.25 * (1 if x < 0.5 else -1) - 0.07, 1.0)]) * 0.12)
    S(cv, rect(XMIN - 0.1, 0.62, XMAX + 0.1, 0.72), '#e8dcc4', bv=0.004, sh=0)
    D(cv, rect(XMIN - 0.1, 0.62, XMAX + 0.1, 0.63), '#bfae8c', ol=0.2)
    planks(cv, 0.72, '#8a6038', vx=0.5, vy=0.25)
    gasometer(cv, 0.50, 0.80, 0.66)
    S(cv, rect(-0.24, 0.62, 0.20, 0.65), '#7a5230', bv=0.005, gl=0.4, sh=0.4)
    S(cv, lines([[(-0.21, 0.65), (-0.21, 0.86)], [(0.17, 0.65), (0.17, 0.86)]], 0.012), '#5a3a20', bv=0.003, sh=0.3)
    case = rect(-0.20, 0.46, -0.02, 0.62)
    S(cv, lines([[(-0.20, 0.46), (-0.20, 0.62)], [(-0.02, 0.46), (-0.02, 0.62)], [(-0.2, 0.46), (-0.02, 0.46)]], 0.006), '#7a5230', bv=0, sh=0.2)
    S(cv, union(rect(-0.115, 0.50, -0.105, 0.61), line([(-0.16, 0.51), (-0.06, 0.51)], 0.005), ell(-0.15, 0.56, 0.02, 0.006), ell(-0.07, 0.56, 0.02, 0.006),
                lines([[(-0.16, 0.51), (-0.15, 0.56)], [(-0.06, 0.51), (-0.07, 0.56)]], 0.002)), '#d8a840', bv=0.002, gl=0.6, sh=0.2)
    glass(cv, case, '#e8f2f6', a=0.15, rim=0.6, ol=0.3)
    ma = Q(cv, 0.10, 0.50, 0.36, -1, '#9ab0c8', 'pale', hat='bun', hatc='#d8d2c8', hand=(0.03, 0.615), hand2=(0.06, 0.62))
    S(cv, poly([(-0.03, 0.62), (0.07, 0.60), (0.08, 0.625), (-0.02, 0.645)]), '#f6f0e0', bv=0.003, sh=0.3)
    cv.over('#5a4a3a', lines([[(-0.01, 0.62), (0.03, 0.605), (0.05, 0.615)], [(0.0, 0.63), (0.05, 0.62)]], 0.002) * 0.7)
    S(cv, rect(-0.24, 0.62, 0.20, 0.65), '#7a5230', bv=0.005, gl=0.4, sh=0.2)
    S(cv, rect(0.62, 0.66, 1.20, 0.70), '#7a5230', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(0.64, 0.70, 1.18, 0.88), '#5a3a20', bv=0.008, sh=0.3)
    S(cv, rect(0.66, 0.635, 0.96, 0.665), '#5a4a3a', bv=0.004, gl=0.4, sh=0.3)
    cv.over('#d8dee6', rect(0.67, 0.64, 0.95, 0.655))
    for x in (0.72, 0.81, 0.90):
        bell_jar(cv, x, 0.648, 0.035, 0.11)
    lav = P(cv, 0.98, 0.95, 0.44, -1, '#1e1c24', 'light', hat='curls', hairc='#e8e2d8', hand=(0.905, 0.60), hand2=(0.92, 0.66), legc='#2a2630', collar='#f6f2ea')
    S(cv, rect(1.03, 0.62, 1.18, 0.665), '#6a4424', bv=0.004, sh=0.3)
    asst = P(cv, 1.13, 0.96, 0.42, -1, '#245a3a', 'olive', hat='curls', hairc='#4a3424', hand=(1.08, 0.40), hand2=(1.12, 0.62), legc='#3a3028')
    S(cv, union(rect(1.074, 0.30, 1.084, 0.40), ell(1.079, 0.40, 0.009)), '#f0f4f6', bv=0.002, gl=0.6, sh=0.1, ol=0.4)
    cv.over('#c83a2a', rect(1.077, 0.35, 1.081, 0.40))
    return fin(cv, 'gold', 'gold')


def silk_bag(cv, cx, cy, rx, ry, col='#2a8a4a', mouth=None):
    m = spoly([(cx - rx, cy), (cx - rx * 0.7, cy - ry * 0.8), (cx, cy - ry), (cx + rx * 0.75, cy - ry * 0.75), (cx + rx, cy + ry * 0.05),
               (cx + rx * 0.7, cy + ry * 0.85), (cx, cy + ry), (cx - rx * 0.75, cy + ry * 0.8)])
    S(cv, m, rgrad(cx - rx * 0.35, cy - ry * 0.4, max(rx, ry) * 1.6, lighten(col, 0.4), darken(col, 0.45)), bv=min(rx, ry) * 0.5, gl=0.7, sh=0.4, grad=0)
    cv.mul(lines([[(cx - rx * 0.5, cy - ry * 0.3), (cx + rx * 0.1, cy + ry * 0.1)], [(cx - rx * 0.1, cy + ry * 0.5), (cx + rx * 0.5, cy - ry * 0.1)]], max(0.002, rx * 0.04)) * m, 0.25)
    return m


@reg(True)
def hz_pneumatic_institution():
    cv = Canvas(8115)
    if ICON:
        cv.fill(vgrad('#efe2c4', '#bfa882', 0.0, 0.82))
        pan = [(0.02, 0.08, 0.30, 0.40), (0.34, 0.08, 0.66, 0.40), (0.70, 0.08, 0.98, 0.40)]
        cv.mul(sub(rects(pan), rects([(a + 0.015, b + 0.015, c - 0.015, d - 0.015) for (a, b, c, d) in pan])), 0.15)
        S(cv, rect(-0.3, 0.80, 1.3, 1.05), vgrad('#8a5a30', '#5a3418', 0.8, 1.0), bv=0.01, gl=0.4, sh=0.3)
        tank = union(rect(0.08, 0.50, 0.40, 0.84), ell(0.24, 0.84, 0.16, 0.03))
        S(cv, tank, hgrad('#a8743c', '#5a3418', 0.08, 0.40), bv=0.015, gl=0.4, grad=0)
        D(cv, rects([(0.08, 0.58, 0.40, 0.60), (0.08, 0.74, 0.40, 0.76)]), '#d8a840', ol=0.3)
        bell = union(rect(0.12, 0.26, 0.36, 0.52), ell(0.24, 0.26, 0.12, 0.08) * band(-1, 0.26))
        glass(cv, bell, '#e8f4ff', a=0.3, rim=0.9, ol=0.7, ow=mw(0.013, 0.005))
        cv.add('#ffffff', blur(line([(0.15, 0.24), (0.15, 0.48)], 0.02), 0.008) * 0.6)
        D(cv, ell(0.24, 0.50, 0.16, 0.03), '#3a6a8a', ol=0.4)
        S(cv, ell(0.24, 0.18, 0.025), '#d8a840', bv=0.004, gl=0.6, sh=0.2)
        silk_bag(cv, 0.62, 0.64, 0.24, 0.18, '#2a8a4a')
        S(cv, union(rect(0.70, 0.42, 0.75, 0.50), ell(0.725, 0.42, 0.03, 0.012)), '#d8a840', bv=0.006, gl=0.7, sh=0.2)
        S(cv, line([(0.73, 0.43), (0.86, 0.26)], mw(0.05, 0.02)), '#8a5428', bv=0.015, gl=0.7, sh=0.4)
        S(cv, ellp(0.875, 0.245, 0.04, 0.025, ang=-52), '#6a3e1c', bv=0.008, gl=0.6, sh=0.2)
        return fin(cv, 'gold', 'gold')
    # Bristol, 1799: the drawing room in Dowry Square
    cv.fill(vgrad('#f2e6ca', '#cbb690', 0.0, 0.70))
    pan = [(x, 0.12, x + 0.16, 0.50) for x in np.arange(XMIN + 0.04, XMAX, 0.2)]
    cv.mul(sub(rects(pan), rects([(a + 0.012, b + 0.012, c - 0.012, d - 0.012) for (a, b, c, d) in pan])), 0.12)
    S(cv, rect(XMIN - 0.1, 0.56, XMAX + 0.1, 0.58), '#d8c8a4', bv=0.004, sh=0.2)
    for x in (-0.13, 0.08):
        tall_window(cv, x - 0.075, 0.08, x + 0.075, 0.60, lit='#fffbea', frame='#f8f2e2', arch=False, glow=0.6)
        cv.add('#fff6dc', poly([(x - 0.075, 0.60), (x + 0.075, 0.60), (x + 0.42, 1.0), (x + 0.22, 1.0)]) * 0.14)
    planks(cv, 0.70, '#8a5a34', vx=0.5, vy=0.3)
    S(cv, rect(-0.26, 0.60, 0.30, 0.64), '#7a4a26', bv=0.005, gl=0.4, sh=0.4)
    S(cv, rect(-0.24, 0.64, 0.28, 0.84), '#5a3418', bv=0.008, sh=0.3)
    for x in (-0.18, -0.08):
        g = union(ell(x, 0.56, 0.04), ribbon(bez((x + 0.03, 0.53), (x + 0.07, 0.48), (x + 0.10, 0.56), 12), 0.02, 0.008))
        glass(cv, g, '#eef8ff', a=0.3, rim=0.85, ol=0.6)
    tank = union(rect(0.04, 0.42, 0.24, 0.62), ell(0.14, 0.62, 0.10, 0.02))
    S(cv, tank, hgrad('#a8743c', '#5a3418', 0.04, 0.24), bv=0.012, gl=0.4, grad=0)
    D(cv, rects([(0.04, 0.47, 0.24, 0.485), (0.04, 0.57, 0.24, 0.585)]), '#d8a840', ol=0.3)
    gb = union(rect(0.065, 0.24, 0.215, 0.44), ell(0.14, 0.24, 0.075, 0.05) * band(-1, 0.24))
    glass(cv, gb, '#e8f4ff', a=0.3, rim=0.9, ol=0.7)
    bed = P(cv, 0.37, 0.95, 0.44, 1, '#2a2a34', 'light', hat='hair', hatc='#5a4a3e', hand=(0.445, 0.635), hand2=(0.33, 0.66), legc='#d8d0bc', collar='#f6f2ea')
    dav = P(cv, 0.52, 0.95, 0.43, 1, '#3a5a8a', 'pale', hat='curls', hairc='#6a3e22', hand=(0.56, 0.58), hand2=(0.45, 0.64), legc='#e2dac6', collar='#ffffff')
    hx, hy, hr = dav['head']
    S(cv, line([(hx + hr * 0.9, hy + hr * 0.45), (hx + hr * 1.6, hy + hr * 1.6)], 0.012), '#8a5428', bv=0.004, gl=0.7, sh=0.2)
    silk_bag(cv, hx + hr * 2.0, hy + hr * 3.2, 0.07, 0.085, '#2a8a4a')
    lady = P(cv, 0.74, 0.95, 0.42, -1, '#e8dcc8', 'pale', hat='bun', hatc='#4a3020', robe=0.0, robec='#d8ccb4', hand=(0.70, 0.62), hand2=(0.77, 0.60))
    gent = P(cv, 0.88, 0.96, 0.45, -1, '#2a3a2a', 'light', hat='curls', hairc='#7a6a5a', hand=(0.84, 0.49), hand2=(0.92, 0.62), legc='#e2dac6', collar='#f6f2ea')
    S(cv, union(ell(1.06, 0.62, 0.05, 0.012), rect(1.03, 0.55, 1.09, 0.62)), '#1a1a1e', bv=0.004, gl=0.4, sh=0.2)
    if WIDE:
        S(cv, rect(1.0, 0.62, 1.22, 0.65), '#7a4a26', bv=0.005, gl=0.4, sh=0.4)
        S(cv, lines([[(1.02, 0.65), (1.02, 0.84)], [(1.20, 0.65), (1.20, 0.84)]], 0.01), '#5a3418', bv=0.003, sh=0.3)
        S(cv, union(ell(1.06, 0.62, 0.05, 0.012), rect(1.03, 0.55, 1.09, 0.62)), '#1a1a1e', bv=0.004, gl=0.4, sh=0.2)
        bell_jar(cv, 1.16, 0.62, 0.035, 0.1)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_radiochemistry_laboratory():
    cv = Canvas(8116)
    K.interior(cv, '#10161c', '#3a4a52', 0.5, 0.36)
    fx, fy = 0.5, 0.40
    cv.glow(ell(fx, fy, 0.14), '#5aff6a', 0.12, 0.8)
    fl = union(ell(fx, fy, 0.14, 0.13), rect(fx - 0.04, 0.12, fx + 0.04, 0.30))
    cv.over('#3aff5a', ell(fx, fy, 0.14, 0.13) * band(0.40, 1.0) * 0.8)
    glass(cv, fl, '#c8ffd0', a=0.35, rim=0.9, ol=0.7, ow=mw(0.013, 0.005))
    S(cv, rect(fx - 0.05, 0.10, fx + 0.05, 0.14), '#5a6066', bv=0.008, gl=0.5, sh=0.2)
    cv.add('#d8ffe0', blur(ellp(fx - 0.06, fy - 0.04, 0.025, 0.05, ang=25), 0.01) * 0.6)
    wall = rect(0.08, 0.50, 0.92, 0.92)
    S(cv, wall, vgrad('#8a929a', '#4a5058', 0.5, 0.92), bv=0.012, gl=0.4, sh=0.5, grad=0)
    bricks(cv, wall, 0.08, 0.92, 0.50, 0.92, 0.14, 0.07, '#1c2024', 0.7, mw(0.008, 0.003))
    cv.add('#7aff8a', band(0.50, 0.52) * hmask(0.2, 0.5) * hmask(0.8, 0.5) * 0.25)
    S(cv, rrect(0.40, 0.62, 0.60, 0.80, 0.02), '#f6d020', bv=0.01, gl=0.4, sh=0.3)
    trefoil(cv, 0.50, 0.71, 0.075)
    return fin(cv, 'steel')


@reg(True)
def hz_capstone_flask():
    cv = Canvas(8117)
    if ICON:
        field(cv, '#6a2a1e', '#240a06', cy=0.5)
        cx = 0.54
        laurel(cv, cx, 0.52, 0.36, 100, 222, '#e8b840', n=6, lf=0.06)
        laurel(cv, cx, 0.52, 0.36, 80, -42, '#e8b840', n=6, lf=0.06)
        sh_ = shield_m(cx, 0.17, 0.50, 0.66)
        S(cv, sh_, agrad('#e8ecf2', '#7a8494', 50), bv=0.03, gl=0.6, sh=0.5, grad=0)
        D(cv, shield_m(cx, 0.20, 0.44, 0.60), rgrad(cx - 0.06, 0.4, 0.5, '#3a56b8', '#0e1a52'), ol=0.4, bv=0.02, gl=0.3)
        fl = union(ell(cx, 0.58, 0.12, 0.115), rect(cx - 0.035, 0.32, cx + 0.035, 0.48), ell(cx, 0.32, 0.055, 0.018))
        S(cv, fl, rgrad(cx - 0.04, 0.52, 0.18, '#ffffff', '#9aa4b2'), bv=0.03, gl=0.8, sh=0.3, grad=0)
        cv.over('#7aa8e0', ell(cx, 0.58, 0.12, 0.115) * band(0.60, 1.0) * 0.5)
        for x in (cx - 0.15, cx + 0.15):
            S(cv, star(x, 0.42, 0.055, 5, 0.45), '#f6cc4a', bv=0.012, gl=0.7, sh=0.3)
        return fin(cv, 'silver', 'silver')
    # a Victorian lecture theatre of a chemical society
    cv.fill(vgrad('#1c2a5a', '#101a3a', 0.0, 0.62))
    pat = (np.sin(XN * 60) * np.sin(YN * 60) > 0.6).astype(np.float32)
    cv.add('#3a4a8a', blur(pat, 0.002) * band(0, 0.6) * 0.15)
    for x in (0.08, 0.92, -0.18, 1.18):
        S(cv, line([(x, 0.30), (x, 0.24)], 0.006), '#c8a040', bv=0, sh=0.2)
        cv.glow(ell(x, 0.21, 0.03), '#ffd890', 0.08, 0.9)
        S(cv, ell(x, 0.21, 0.022, 0.028), '#fff2c8', bv=0.006, gl=0.6, sh=0)
    S(cv, line([(0.16, 0.06), (0.84, 0.06)], 0.012), '#5a3418', bv=0.004, gl=0.5, sh=0.3)
    chart = rect(0.18, 0.065, 0.82, 0.46)
    S(cv, chart, vgrad('#f4ecd6', '#d8ccae', 0.06, 0.46), bv=0.006, gl=0.1, sh=0.45, grad=0)
    cw_, chh = 0.033, 0.042
    heights = [7, 6, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 6, 6, 6, 6, 7]
    cells = {0: [], 1: [], 2: [], 3: []}
    for c in range(18):
        for r_ in range(heights[c]):
            y = 0.40 - (r_ + 1) * chh
            if c in (0, 17) or heights[c] > 6 and r_ > 0:
                g = 0
            elif c < 2:
                g = 1
            elif c < 12:
                g = 2
            else:
                g = 3
            cells[g].append((0.20 + c * cw_, y, 0.20 + c * cw_ + cw_ - 0.004, y + chh - 0.004))
    for g, col in ((0, '#d8d0c0'), (1, '#e8a08a'), (2, '#9ab8d8'), (3, '#b8d89a')):
        if cells[g]:
            D(cv, rects(cells[g]), col, ol=0.35)
    cv.over('#2a2a30', rects([(a + 0.01, b + 0.016, a + 0.022, b + 0.022) for g in cells for (a, b, c_, d_) in cells[g]]) * 0.7)
    planks(cv, 0.70, '#6a4426', vx=0.5, vy=0.3)
    spk = P(cv, 0.86, 0.80, 0.48, -1, '#1a1a20', 'light', hat='hair', hatc='#5a4a3a', hand=(0.76, 0.27), hand2=(0.88, 0.56), legc='#22222a', collar='#f2f0ea')
    beard(cv, spk['head'], -1, '#6a5a4a', 1.0)
    S(cv, rect(0.04, 0.58, 0.96, 0.62), '#6a2a18', bv=0.006, gl=0.5, sh=0.4)
    S(cv, rect(0.06, 0.62, 0.94, 0.78), vgrad('#5a2416', '#3a160c', 0.62, 0.78), bv=0.01, sh=0.3)
    for (x, c) in ((0.16, '#d8303a'), (0.30, '#3a8ad8'), (0.58, '#e8c020')):
        fm = union(ell(x, 0.555, 0.03), rect(x - 0.01, 0.49, x + 0.01, 0.53))
        cv.over(c, ell(x, 0.555, 0.03) * band(0.55, 1) * 0.85)
        glass(cv, fm, '#eef8ff', a=0.3, rim=0.85, ol=0.6)
    ret = union(ell(0.42, 0.55, 0.035), ribbon(bez((0.445, 0.53), (0.49, 0.48), (0.52, 0.56), 12), 0.018, 0.008))
    glass(cv, ret, '#eef8ff', a=0.3, rim=0.85, ol=0.6)
    S(cv, union(rect(0.68, 0.53, 0.69, 0.58), ell(0.685, 0.58, 0.02, 0.006)), '#9aa0a8', bv=0.002, gl=0.5, sh=0.2)
    fl = drop_m(0.685, 0.515, 0.009, -90)
    cv.glow(fl, '#5aa0ff', 0.02, 0.8)
    cv.over('#5a9aff', fl)
    coats = ('#1a1a20', '#26221e', '#1c2028', '#2e2a26', '#222226')
    hairs = ('#2a1e16', '#4a3424', '#6a6a66', '#1a1410', '#6a5440', '#3a2a1e')
    k = 0
    for (yb, s, step) in ((0.80, 0.075, 0.085), (0.885, 0.09, 0.1), (0.98, 0.11, 0.125)):
        row = []
        S(cv, (YN > yb + 0.005 - 0.32 * (XN - 0.5) ** 2) * (YN < yb + 0.03 - 0.32 * (XN - 0.5) ** 2) * 1.0, '#5a2a18', bv=0.004, gl=0.4, sh=0.4)
        for x in np.arange(XMIN + 0.03, XMAX, step):
            row.append((x, yb - 0.32 * (x - 0.5) ** 2, s, coats[k % 5], hairs[(k * 7) % 6]))
            k += 1
        backs(cv, row)
    return fin(cv, 'silver', 'silver')


@reg()
def hz_steam_cracker():
    cv = Canvas(8118)
    cv.fill(vgrad('#060a1c', '#24305a', 0, 0.86))
    starfield(cv, 60, 0.6, big=1)
    for (x, top, w) in ((0.14, 0.10, 0.035), (0.24, 0.20, 0.03), (0.70, 0.06, 0.04), (0.80, 0.16, 0.032), (0.46, 0.14, 0.03), (0.58, 0.22, 0.028)):
        S(cv, union(rect(x - w, top, x + w, 0.6), ell(x, top, w, w * 0.4)), hgrad('#a8b4c0', '#3a4450', x - w, x + w), bv=w * 0.3, gl=0.5, grad=0)
        cv.add('#ffd890', ells([(x + w * 0.4 * ((k % 2) * 2 - 1), top + 0.06 + 0.08 * k, 0.006, 0.006) for k in range(5)]) * 0.9)
    S(cv, rect(0.92, 0.12, 0.935, 0.6), '#5a6470', bv=0.003, sh=0.2)
    K.flame(cv, 0.928, 0.13, 0.08)
    S(cv, rect(-0.3, 0.86, 1.3, 1.05), '#2a2c30', bv=0.006, sh=0)
    for (x0, x1) in ((0.08, 0.32), (0.36, 0.60), (0.64, 0.88)):
        S(cv, rect(x0, 0.40, x1, 0.88), vgrad('#7a8490', '#3a424c', 0.4, 0.88), bv=0.012, gl=0.4, sh=0.5, grad=0)
        xm = (x0 + x1) / 2
        S(cv, rect(xm - 0.03, 0.26, xm + 0.03, 0.40), '#4a525c', bv=0.008, gl=0.4, sh=0.3)
        ws = [(x0 + 0.03 + c_ * (x1 - x0 - 0.06) / 3.0, 0.62 + r_ * 0.07, x0 + 0.03 + c_ * (x1 - x0 - 0.06) / 3.0 + 0.035, 0.62 + r_ * 0.07 + 0.035)
              for c_ in range(4) for r_ in range(3)]
        wm = rects(ws)
        cv.glow(wm, '#ff8a2a', 0.03, 0.9)
        cv.over('#ffb040', wm)
        cv.add('#fff0c0', wm * 0.5)
        D(cv, rect(x0, 0.52, x1, 0.535), '#2a3038', ol=0.3)
    return fin(cv, 'steel')


def plant_skyline(cv, x0, x1, base, s, rng, lights=True, night=False):
    """Distillation columns, spherical tanks, cylindrical tanks and pipe racks along a waterfront."""
    x = x0
    lm = []
    while x < x1:
        k = rng.random()
        if k < 0.35:
            w, h = s * (0.10 + 0.06 * rng.random()), s * (0.6 + 0.9 * rng.random())
            cyl(cv, x, x + w, base - h, base, '#b8c4d0' if not night else '#7a8696', ol=0.4)
            for j in range(int(h / (s * 0.18))):
                lm.append((x + w * 0.5, base - h + s * 0.08 + j * s * 0.18, s * 0.012, s * 0.012))
            x += w + s * 0.03
        elif k < 0.6:
            r = s * (0.12 + 0.05 * rng.random())
            S(cv, union(ell(x + r, base - r * 1.4, r), lines([[(x + r * 0.4, base - r), (x + r * 0.3, base)], [(x + r * 1.6, base - r), (x + r * 1.7, base)]], s * 0.02)),
              rgrad(x + r * 0.6, base - r * 1.8, r * 2, '#f4f8fc', '#6a7684') if not night else rgrad(x + r * 0.6, base - r * 1.8, r * 2, '#a8b4c4', '#3a4452'),
              bv=r * 0.2, gl=0.5, sh=0.3, ol=0.4, grad=0)
            lm.append((x + r, base - r * 2.4, s * 0.012, s * 0.012))
            x += 2 * r + s * 0.04
        elif k < 0.8:
            w, h = s * (0.22 + 0.1 * rng.random()), s * (0.18 + 0.1 * rng.random())
            cyl(cv, x, x + w, base - h, base, '#d8dee6' if not night else '#8a96a6', k=0.3, ol=0.4)
            x += w + s * 0.03
        else:
            w, h = s * (0.25 + 0.1 * rng.random()), s * 0.22
            S(cv, union(*[rect(x + w * i / 4.0, base - h, x + w * i / 4.0 + s * 0.012, base) for i in range(5)], rect(x, base - h, x + w, base - h + s * 0.015),
                        rect(x, base - h * 0.55, x + w, base - h * 0.55 + s * 0.012)), '#8a949e', bv=0, sh=0.2, ol=0.4)
            for i in range(6):
                lm.append((x + w * rng.random(), base - h * rng.random(), s * 0.01, s * 0.01))
            x += w + s * 0.02
    if lights and lm:
        m = ells(lm, 0.8)
        cv.glow(m, '#ffb040', 0.01, 0.9)
        cv.add('#ffd890', m)


@reg(True)
def hz_jurong_island():
    cv = Canvas(8119)
    if ICON:
        cv.fill(vgrad('#2a6aa8', '#123a68', 0, 1))
        n = noise(cv.rng, 20, 2)
        cv.add('#7ab8e8', np.clip((n - 0.6) * 3, 0, 1) * 0.25)
        S(cv, poly([(-0.1, 0.80), (0.20, 0.86), (0.30, 1.1), (-0.1, 1.1)]), '#4a8a3a', bv=0.02, gl=0.2, sh=0.3)
        S(cv, line([(0.16, 0.86), (0.42, 0.66)], mw(0.035, 0.013)), '#c8c4b8', bv=0.008, gl=0.3, sh=0.4)
        isl = poly([(0.30, 0.42), (0.62, 0.26), (0.94, 0.34), (0.92, 0.66), (0.62, 0.80), (0.32, 0.70)])
        S(cv, isl, '#cbc4b0', bv=0.012, gl=0.2, sh=0.5)
        D(cv, np.clip(isl - shift(isl, 0.0, -0.012), 0, 1), '#8a8474', ol=0)
        tanks = [(0.42, 0.50, 0.05), (0.54, 0.44, 0.055), (0.66, 0.38, 0.05), (0.80, 0.42, 0.05), (0.48, 0.64, 0.05), (0.62, 0.62, 0.055), (0.78, 0.56, 0.05)]
        for (x, y, r) in tanks:
            S(cv, ell(x, y, r, r * 0.8), rgrad(x - r * 0.4, y - r * 0.4, r * 1.6, '#ffffff', '#7a8694'), bv=r * 0.4, gl=0.7, sh=0.4, grad=0)
        for (x, y) in ((0.36, 0.58), (0.58, 0.53), (0.72, 0.48), (0.86, 0.50)):
            cyl(cv, x - 0.018, x + 0.018, y - 0.20, y, '#d8e0e8', ol=0.5)
        for (x, y) in ((0.70, 0.27), (0.88, 0.30)):
            S(cv, rect(x - 0.006, y, x + 0.006, y + 0.12), '#5a6470', bv=0.002, sh=0.2)
            K.flame(cv, x, y + 0.01, 0.07)
        return fin(cv, 'gold', 'gold')
    # dusk over the Singapore Strait
    cv.fill(vgrad('#0a1640', '#e8885a', 0.0, 0.62))
    cv.add('#ffb070', np.clip(1 - np.abs(YN - 0.62) / 0.12, 0, 1) ** 2 * 0.35)
    starfield(cv, 40, 0.5, mask=np.clip((0.3 - YN) / 0.2, 0, 1), big=0)
    K.sea(cv, '#1c3a6a', 0.64, '#ffb060', 0.6)
    S(cv, poly([(XMIN - 0.1, 0.56), (-0.12, 0.52), (0.02, 0.60), (0.06, 0.64), (XMIN - 0.1, 0.66)]), '#1e3a24', bv=0.01, gl=0.1, sh=0)
    S(cv, line([(0.0, 0.625), (0.16, 0.63)], 0.008), '#5a5a58', bv=0, sh=0)
    S(cv, rect(0.12, 0.615, 1.22, 0.645), '#3a3a3a', bv=0.004, sh=0)
    rng = np.random.default_rng(81191)
    plant_skyline(cv, 0.14, 1.20, 0.62, 0.28, rng, night=True)
    for (x, y) in ((0.36, 0.30), (0.83, 0.34), (1.08, 0.38)):
        S(cv, rect(x - 0.004, y, x + 0.004, 0.62), '#4a525c', bv=0, sh=0)
        K.flame(cv, x, y + 0.005, 0.05)
    refl = np.clip(np.sin(YN * 400 + noise(cv.rng, 20, 2) * 8) * 0.5 + 0.5, 0, 1) * band(0.645, 0.9) * hmask(0.1, 0.2)
    cv.add('#ff9a40', refl * 0.25 * np.clip(1 - (YN - 0.645) / 0.25, 0, 1))
    for (x0, x1, y) in ((0.05, 0.55, 0.78), (0.62, 1.12, 0.73)):
        S(cv, rect(x0 + 0.05, y - 0.07, x0 + 0.06, y - 0.005), '#5a5a58', bv=0, sh=0)
        S(cv, poly([(x0, y - 0.03), (x1, y - 0.03), (x1 - 0.02, y), (x0 + 0.015, y)]), '#3a2a2a', bv=0.006, gl=0.3, sh=0.3)
        D(cv, rect(x0 + 0.02, y - 0.034, x1 - 0.03, y - 0.03), '#a83a2a', ol=0.2)
        S(cv, rect(x1 - 0.09, y - 0.08, x1 - 0.03, y - 0.03), '#e8e8e2', bv=0.004, gl=0.4, sh=0.3)
        cv.add('#ffd890', ells([(x1 - 0.08 + 0.012 * i, y - 0.06, 0.003, 0.003) for i in range(5)]))
        S(cv, line([(x0 + 0.2, y - 0.03), (x0 + 0.24, y - 0.09)], 0.006), '#6a6a68', bv=0, sh=0.2)
        S(cv, rect(x0 - 0.15, y - 0.004, x0 + 0.02, y + 0.004), '#4a4a48', bv=0, sh=0.2)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_molecular_shuttle_laboratory():
    cv = Canvas(8120)
    cv.fill(vgrad('#c8d0d8', '#7a8692', 0, 0.8))
    S(cv, rect(-0.3, 0.80, 1.3, 1.05), vgrad('#e8ecf0', '#9aa4ae', 0.8, 1.0), bv=0.01, gl=0.4, sh=0.3)
    S(cv, rrect(0.08, 0.10, 0.92, 0.66, 0.03), '#2a2e36', bv=0.02, gl=0.5, sh=0.5)
    scr = rrect(0.11, 0.13, 0.89, 0.63, 0.02)
    cv.over(rgrad(0.5, 0.38, 0.5, '#122a5a', '#040a1c'), scr)
    cv.add('#3a5aaa', lines([[(x, 0.13), (x, 0.63)] for x in np.arange(0.15, 0.89, 0.06)] + [[(0.11, y), (0.89, y)] for y in np.arange(0.17, 0.63, 0.06)], mw(0.004, 0.0015)) * scr * 0.25)
    y = 0.40
    rod = line([(0.20, y), (0.80, y)], mw(0.03, 0.012))
    cv.glow(rod, '#ffffff', 0.02, 0.5)
    S(cv, rod, '#e8ecf6', bv=0.008, gl=0.6, sh=0)
    for x in (0.24, 0.76):
        st = ell(x, y, 0.06)
        cv.glow(st, '#ff3ad0', 0.05, 0.9)
        S(cv, st, rgrad(x - 0.02, y - 0.02, 0.08, '#ffe0f8', '#c0208a'), bv=0.03, gl=0.8, sh=0, grad=0)
    rx = 0.42
    cv.add('#3ae0ff', blur(rect(0.30, y - 0.07, rx, y + 0.07), 0.02) * hmask(0.28, rx) * 0.35)
    rg = np.clip(ell(rx, y, 0.045, 0.11) - ell(rx, y, 0.02, 0.07), 0, 1)
    cv.glow(rg, '#3ae0ff', 0.04, 0.9)
    S(cv, rg, '#5ae8ff', bv=0.02, gl=0.8, sh=0, grad=0)
    S(cv, rect(0.46, 0.66, 0.54, 0.74), '#3a3e46', bv=0.006, sh=0.3)
    S(cv, rect(0.36, 0.73, 0.64, 0.76), '#4a4e56', bv=0.006, sh=0.3)
    fl = union(ell(0.84, 0.86, 0.06, 0.055), rect(0.825, 0.74, 0.855, 0.81))
    cv.over('#c83ab8', ell(0.84, 0.86, 0.06, 0.055) * band(0.87, 1) * 0.8)
    glass(cv, fl, '#eef6ff', a=0.3, rim=0.85, ol=0.6)
    return fin(cv, 'steel')


@reg()
def hz_mechanosynthesis_bay():
    cv = Canvas(8121)
    cv.fill(vgrad('#020308', '#0a0e1e'))
    starfield(cv, 120, 0.8, big=2)
    atoms, bonds = [], []
    for j in range(5):
        for i in range(-6, 8):
            x = 0.5 + (i + (0.5 if j % 2 else 0.0)) * (0.075 + 0.012 * j) + (j - 2) * 0.0
            y = 0.62 + j * 0.075
            atoms.append((y, x, 0.018 + 0.004 * j))
    pts = {(round(y, 3), round(x, 3)): r for (y, x, r) in atoms}
    for (y, x, r) in atoms:
        for (y2, x2, r2) in atoms:
            if 0 < y2 - y < 0.08 and abs(x2 - x) < 0.06:
                bonds.append([(x, y), (x2, y2)])
            if y2 == y and 0 < x2 - x < 0.1:
                bonds.append([(x, y), (x2, y2)])
    S(cv, lines(bonds, mw(0.012, 0.004)), '#9aa4b4', bv=0.003, gl=0.5, sh=0.3, ol=0.4)
    atoms.sort()
    for (y, x, r) in atoms:
        S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.6, '#ffffff', '#8a96aa'), bv=r * 0.5, gl=0.8, sh=0.2, ol=0.45, grad=0)
    robot_arm(cv, [(1.02, 0.12), (0.80, 0.18), (0.62, 0.34)], mw(0.06, 0.04), col='#c8d0dc', joint='#3a3e46', lit='#3ae0ff', hand=False)
    S(cv, poly([(0.60, 0.30), (0.66, 0.36), (0.52, 0.52), (0.505, 0.535)]), hgrad('#e8ecf2', '#6a7480', 0.5, 0.66), bv=0.01, gl=0.6, sh=0.3, grad=0)
    for (x, y) in ((0.47, 0.57), (0.53, 0.575)):
        m = ell(x, y, 0.024)
        cv.glow(m, '#3ae0ff', 0.04, 1.0)
        S(cv, m, rgrad(x - 0.01, y - 0.01, 0.035, '#e0fcff', '#20a8d8'), bv=0.012, gl=0.8, sh=0, grad=0)
    cv.add('#bff6ff', line([(0.47, 0.57), (0.53, 0.575)], mw(0.012, 0.004)) * 0.8)
    return fin(cv, 'steel')


@reg()
def hz_light_driven_motor_works():
    cv = Canvas(8122)
    cv.fill(vgrad('#020308', '#0c0a18'))
    starfield(cv, 110, 0.8, big=2)
    sunstar(cv, 0.06, 0.06, 0.03, '#fffbe8', '#ffd890', spikes=4, halo=5.0)
    cv.add('#fff2c8', poly([(0.0, 0.0), (0.18, -0.02), (0.98, 0.62), (0.70, 0.98)]) * rgrad(0.0, 0.0, 1.3, '#ffffff', '#000000')[..., 0] * 0.3)
    pts = [(0.10 + 0.8 * t, 0.62 - 0.30 * t + 0.13 * math.sin(t * 7.0)) for t in np.linspace(0, 1, 40)]
    film = ribbon(pts, 0.10, 0.22)
    S(cv, film, agrad('#fff2a0', '#a06a10', 60), bv=0.02, gl=0.8, sh=0.4, grad=0)
    under = ribbon([(x, y + 0.03) for (x, y) in pts], 0.08, 0.16)
    cv.mul(np.clip(under - film, 0, 1), 0.0)
    shade = np.clip(np.sin((XN * 0.8 + YN * 0.5) * 22) * 0.5 + 0.5, 0, 1)
    cv.mul(film * shade * 0.25, 1.0)
    rotors = []
    for t in (0.12, 0.3, 0.48, 0.66, 0.84):
        x, y = pts[int(t * 39)]
        rotors.append((x, y))
    for (x, y) in rotors:
        r = mw(0.035, 0.022)
        bl = Z()
        for a in (0, 120, 240):
            bl = union(bl, ellp(x + r * 0.55 * math.cos(math.radians(a)), y + r * 0.55 * math.sin(math.radians(a)), r * 0.55, r * 0.22, ang=a))
        D(cv, bl, '#fffbea', ol=0.5, bv=0.004, gl=0.6)
        glint(cv, x, y, r * 0.9, '#ffffff', 0.7)
    return fin(cv, 'violet')


# ============================================================== CM - the Mine (mining)
def water_wheel(cv, cx, cy, r, col='#6a4424'):
    rimm = np.clip(ell(cx, cy, r) - ell(cx, cy, r * 0.80), 0, 1)
    sp = lines([[(cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a)), (cx - r * 0.85 * math.cos(a), cy - r * 0.85 * math.sin(a))]
                for a in np.linspace(0, math.pi, 4, endpoint=False)], max(0.003, r * 0.08))
    pad = lines([[(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)), (cx + r * 1.06 * math.cos(a), cy + r * 1.06 * math.sin(a))]
                 for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], max(0.003, r * 0.07))
    S(cv, union(rimm, sp, pad), col, bv=r * 0.05, gl=0.3, sh=0.45)
    S(cv, ell(cx, cy, r * 0.13), darken(col, 0.4), bv=r * 0.05, gl=0.4, sh=0.2)


def derrick(cv, x, base, h, wb, wt, col='#7a5230', boards=0.0, lw=None, pulley=True):
    lw = lw or mw(0.016, 0.006)
    top = base - h
    if boards:
        yb = base - h * boards
        k = (base - yb) / h
        xl, xr = x - wb / 2 + (wb - wt) / 2 * k, x + wb / 2 - (wb - wt) / 2 * k
        bm = poly([(x - wb / 2, base), (x + wb / 2, base), (xr, yb), (xl, yb)])
        S(cv, bm, hgrad(lighten(col, 0.2), darken(col, 0.3), x - wb / 2, x + wb / 2), bv=0.006, gl=0.2, sh=0.4, grad=0)
        cv.mul(lines([[(x - wb / 2 + wb * i / 8.0, base), (xl + (xr - xl) * i / 8.0, yb)] for i in range(1, 8)], max(0.0015, lw * 0.35)) * bm, 0.35)
    segs = [[(x - wb / 2, base), (x - wt / 2, top)], [(x + wb / 2, base), (x + wt / 2, top)]]
    n = 6
    for i in range(n + 1):
        t = i / float(n)
        y = base - h * t
        w = wb + (wt - wb) * t
        segs.append([(x - w / 2, y), (x + w / 2, y)])
        if i < n:
            t2 = (i + 1) / float(n)
            w2 = wb + (wt - wb) * t2
            y2 = base - h * t2
            segs += [[(x - w / 2, y), (x + w2 / 2, y2)], [(x + w / 2, y), (x - w2 / 2, y2)]]
    S(cv, lines(segs, lw), col, bv=0, gl=0.3, sh=0.35, ol=0.5, ow=mw(0.008, 0.003))
    S(cv, rect(x - wt / 2 - 0.01, top - 0.012, x + wt / 2 + 0.01, top + 0.004), darken(col, 0.2), bv=0.003, sh=0.2)
    if pulley:
        S(cv, ell(x, top - 0.02, max(0.012, wt * 0.3)), '#3a3a3e', bv=0.004, gl=0.5, sh=0.2)


def engine_house(cv, x0, x1, base, h, col='#8a6a48', roof='#4a3e34', smoke=0.0):
    S(cv, rect(x0, base - h, x1, base), col, bv=0.008, gl=0.2, sh=0.35)
    cv.mul(lines([[(x0 + (x1 - x0) * i / 7.0, base - h), (x0 + (x1 - x0) * i / 7.0, base)] for i in range(1, 7)], mw(0.006, 0.002)) * rect(x0, base - h, x1, base), 0.3)
    S(cv, poly([(x0 - 0.015, base - h), (x0 + (x1 - x0) * 0.5, base - h - h * 0.45), (x1 + 0.015, base - h)]), roof, bv=0.006, gl=0.3, sh=0.25)
    D(cv, rect(x0 + (x1 - x0) * 0.6, base - h * 0.7, x0 + (x1 - x0) * 0.85, base), '#2a1c14', ol=0.4)
    px = x0 + (x1 - x0) * 0.3
    S(cv, rect(px - 0.012, base - h * 1.75, px + 0.012, base - h * 1.1), '#2a2a2c', bv=0.003, gl=0.4, sh=0.2)
    if smoke:
        K.puff(cv, px + 0.01, base - h * 1.85, smoke, n=4, col='#c8c4be', drift=(smoke * 0.7, -smoke * 0.3), a=0.75)


def ore_train(cv, x, y, s, d=1, cars=3, smoke=True, ore='#c8783a'):
    """A small steam locomotive (facing d) pulling ore cars; y = rail level."""
    f = lambda u: x + d * u * s
    for i in range(cars):
        cx0 = f(-0.55 - 0.62 * i)
        cm = rect(min(cx0, cx0 - d * s * 0.5), y - s * 0.32, max(cx0, cx0 - d * s * 0.5), y - s * 0.08)
        S(cv, cm, '#3a2a22', bv=s * 0.04, gl=0.3, sh=0.3, ol=0.5, ow=0.004)
        S(cv, ell(cx0 - d * s * 0.25, y - s * 0.32, s * 0.24, s * 0.09) * band(-1, y - s * 0.31), ore, bv=s * 0.05, gl=0.2, sh=0, ol=0.4, ow=0.003)
        cv.over('#141414', ells([(cx0 - d * s * 0.1, y - s * 0.05, s * 0.06, s * 0.06), (cx0 - d * s * 0.4, y - s * 0.05, s * 0.06, s * 0.06)]))
    S(cv, union(rrect(min(f(-0.45), f(0.25)), y - s * 0.40, max(f(-0.45), f(0.25)), y - s * 0.12, s * 0.08),
                rect(min(f(-0.45), f(-0.15)), y - s * 0.62, max(f(-0.45), f(-0.15)), y - s * 0.12),
                rect(min(f(0.08), f(0.18)), y - s * 0.62, max(f(0.08), f(0.18)), y - s * 0.38)), '#1c1c20', bv=s * 0.05, gl=0.4, sh=0.3, ol=0.5, ow=0.004)
    cv.over('#141414', ells([(f(u), y - s * 0.07, s * 0.08, s * 0.08) for u in (-0.32, -0.08, 0.14)]))
    if smoke:
        K.puff(cv, f(0.13), y - s * 0.72, s * 0.22, n=4, col='#e8e4dc', drift=(-d * s * 0.25, -s * 0.12), a=0.75)


def steam_shovel(cv, x, y, s, d=1, col='#2a2a2e'):
    f = lambda u: x + d * u * s
    S(cv, rect(min(f(-0.5), f(0.4)), y - s * 0.15, max(f(-0.5), f(0.4)), y), '#141416', bv=s * 0.04, sh=0.3, ol=0.5, ow=0.004)
    S(cv, rect(min(f(-0.45), f(0.3)), y - s * 0.55, max(f(-0.45), f(0.3)), y - s * 0.15), col, bv=s * 0.05, gl=0.3, sh=0.3, ol=0.5, ow=0.004)
    S(cv, rect(min(f(-0.35), f(-0.25)), y - s * 0.8, max(f(-0.35), f(-0.25)), y - s * 0.55), '#141416', bv=0.002, sh=0.2, ol=0.4, ow=0.003)
    S(cv, line([(f(0.2), y - s * 0.4), (f(0.95), y - s * 1.0)], s * 0.08), '#4a4a50', bv=0.002, sh=0.2, ol=0.4, ow=0.003)
    S(cv, line([(f(0.55), y - s * 0.7), (f(0.85), y - s * 0.2)], s * 0.06), '#4a4a50', bv=0.002, sh=0.2, ol=0.4, ow=0.003)
    S(cv, poly([(f(0.72), y - s * 0.32), (f(1.0), y - s * 0.30), (f(0.98), y - s * 0.05), (f(0.78), y - s * 0.08)]), '#3a3a40', bv=s * 0.03, sh=0.2, ol=0.5, ow=0.003)


def terraces(cv, cx, cy, rx, ry, n, cols, wallk=0.35, dy=None, jit=0.0, rng=None, rails=False):
    """Stepped pit: n benches (outermost first); each bench = a light ledge above a darker wall."""
    dy = ry * 0.45 if dy is None else dy
    out = []
    for k in range(n):
        f = 1 - k / (n + 0.5)
        a, b, yk = rx * f, ry * f, cy + dy * k / float(n)
        if jit and rng is not None:
            pts = []
            for i in range(36):
                t = 2 * math.pi * i / 36
                j = 1 + jit * (rng.random() - 0.5)
                pts.append((cx + a * j * math.cos(t), yk + b * j * math.sin(t)))
            led = spoly(pts, 3)
        else:
            led = ell(cx, yk, a, b)
        c = C(cols[k % len(cols)])
        S(cv, led, lighten(c, 0.25), bv=0.004, gl=0.15, sh=0.2, ol=0.35, ow=mw(0.006, 0.0025))
        wall = ell(cx, yk + b * 0.10, a * 0.96, b * 0.88)
        cv.over(np.clip(darken(c, wallk) * (0.85 + 0.3 * noise(cv.rng, 18, 2)[..., None]), 0, 1), wall)
        out.append((cx, yk, a, b))
        if rails:
            cv.mul(arc(cx, yk + b * 0.02, a * 0.985, b * 0.97, 190, 350, mw(0.006, 0.0018)), 0.45)
    S(cv, ell(cx, cy + dy, rx * 0.5 / (n + 0.5) * 1.2, ry * 0.5 / (n + 0.5) * 1.2), '#5a7a8a', bv=0.003, sh=0, ol=0.4)
    return out


def mule(cv, x, base, s, d=1, col='#6a5040', pack=None):
    m = quad(x, base, s, d, 'donkey')
    S(cv, m, col, bv=s * 0.05, gl=0.2, sh=0.3, ol=0.5, ow=0.004)
    if pack:
        S(cv, union(rr(x - d * s * 0.05, base - s * 0.66, s * 0.36, s * 0.16, 0, s * 0.04), ell(x - d * s * 0.05, base - s * 0.56, s * 0.22, s * 0.1)), pack,
          bv=s * 0.04, gl=0.2, sh=0.2, ol=0.5, ow=0.004)


def gb_map(cv, x0, y0, x1, y1):
    """A geological map of Great Britain on a framed sheet: the island coloured in strata bands, no lettering."""
    S(cv, rect(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012), '#5a3a20', bv=0.006, gl=0.4, sh=0.45)
    cv.over(vgrad('#d8e6ea', '#b8cfd8', y0, y1), rect(x0, y0, x1, y1))
    gbp = [(0.42, 0.02), (0.52, 0.03), (0.50, 0.11), (0.58, 0.14), (0.55, 0.22), (0.62, 0.29), (0.58, 0.37), (0.66, 0.47), (0.72, 0.55), (0.80, 0.61),
           (0.83, 0.71), (0.93, 0.77), (0.87, 0.86), (0.71, 0.90), (0.56, 0.93), (0.40, 0.95), (0.27, 0.98), (0.35, 0.89), (0.46, 0.85), (0.38, 0.80),
           (0.29, 0.80), (0.36, 0.71), (0.44, 0.69), (0.41, 0.61), (0.47, 0.55), (0.39, 0.47), (0.35, 0.39), (0.40, 0.33), (0.33, 0.27), (0.36, 0.19),
           (0.29, 0.13), (0.38, 0.09)]
    pts = [(x0 + (x1 - x0) * (0.1 + 0.8 * u), y0 + (y1 - y0) * (0.03 + 0.94 * v)) for (u, v) in gbp]
    isl = poly(pts)
    t = ((XN - x0) / (x1 - x0) * 0.8 + (YN - y0) / (y1 - y0)) * 7.0
    pal = [C(c) for c in ('#c84a4a', '#e8a060', '#f2d870', '#9ac860', '#5aa87a', '#7ab0d8', '#b88ac8', '#e8c8a0')]
    idx = np.floor(t + (noise(cv.rng, 10, 2) - 0.5) * 1.2).astype(np.int32) % len(pal)
    colf = np.stack(pal, 0)[idx]
    cv.over(colf, isl * 0.95)
    outline_only(cv, isl, 0.6, mw(0.008, 0.003))


@reg()
def hz_tech_fire_setting():
    cv = Canvas(8201)
    K.parchment(cv, '#4a3a2c')
    rock = spoly([(0.10, 0.22), (0.30, 0.10), (0.62, 0.08), (0.88, 0.16), (0.93, 0.48), (0.90, 0.80), (0.10, 0.80), (0.07, 0.50)])
    S(cv, rock, vgrad('#9a948c', '#4a4640', 0.08, 0.80), bv=0.05, gl=0.25, sh=0.5, grad=0)
    tex(cv, rock, 10, 0.35)
    fac = polys([[(0.18, 0.24), (0.40, 0.16), (0.36, 0.40)], [(0.62, 0.14), (0.84, 0.22), (0.70, 0.36)], [(0.14, 0.52), (0.30, 0.46), (0.26, 0.66)]])
    cv.mul(fac * rock, 0.2)
    cv.mul(blur(ell(0.5, 0.80, 0.34, 0.22), 0.05) * rock, 0.55)
    ck = lines([[(0.50, 0.72), (0.46, 0.58), (0.52, 0.46), (0.47, 0.30), (0.53, 0.16)], [(0.46, 0.58), (0.30, 0.50), (0.22, 0.36)],
                [(0.52, 0.46), (0.70, 0.40), (0.80, 0.28)], [(0.60, 0.70), (0.66, 0.56), (0.80, 0.56)], [(0.38, 0.70), (0.30, 0.62), (0.16, 0.64)]], mw(0.016, 0.006))
    cv.over('#1a0c06', ck * rock)
    cv.glow(ck * rock, '#ff7a1a', 0.02, 0.9)
    cv.add('#ffb040', ck * rock * 0.85)
    for (y, x0, x1) in ((0.86, 0.22, 0.78), (0.80, 0.28, 0.72), (0.74, 0.34, 0.66)):
        S(cv, rrect(x0, y - 0.035, x1, y + 0.035, 0.035), '#6a4022', bv=0.02, gl=0.3, sh=0.4)
        for x in (x0 + 0.03, x1 - 0.03):
            D(cv, ell(x, y, 0.03), '#c89060', ol=0.4, bv=0.006)
    cv.glow(ell(0.5, 0.74, 0.25, 0.1), '#ff8a2a', 0.06, 0.8)
    for (x, s) in ((0.36, 0.20), (0.50, 0.30), (0.64, 0.22)):
        K.flame(cv, x, 0.80, s, glow=False)
    return fin(cv, 'azure')


@reg()
def hz_tech_mine_drainage():
    cv = Canvas(8202)
    K.parchment(cv, '#d8c49a')
    S(cv, rect(-0.3, 0.42, 1.3, 1.05), vgrad('#8a6a48', '#4a3422', 0.42, 1.0), bv=0.006, sh=0.2)
    tex(cv, band(0.42, 1.0), 12, 0.25)
    sh_ = rect(0.26, 0.42, 0.58, 1.02)
    cv.over('#160e08', sh_)
    S(cv, lines([[(0.25, 0.42), (0.25, 1.0)], [(0.59, 0.42), (0.59, 1.0)]] + [[(0.25, y), (0.59, y)] for y in (0.56, 0.72, 0.88)], mw(0.022, 0.008)), '#7a5230', bv=0.004, sh=0.3)
    wx = 0.52
    cv.over('#2a6aa8', rect(0.36, 0.95, 0.50, 1.02) * 0.9)
    S(cv, rect(wx - 0.025, 0.24, wx + 0.025, 1.0), hgrad('#a8743c', '#5a3418', wx - 0.025, wx + 0.025), bv=0.008, gl=0.3, grad=0)
    cx, cy, r = 0.43, 0.24, 0.12
    S(cv, lines([[(0.24, 0.42), (cx, cy)], [(0.62, 0.42), (cx, cy)]], mw(0.026, 0.01)), '#6a4424', bv=0.004, sh=0.3)
    ch = lines([[(cx - r, cy), (cx - r, 1.0)]], mw(0.012, 0.004))
    S(cv, ch, '#2a2420', bv=0, sh=0, ol=0.3)
    balls = ells([(cx - r, 0.32 + 0.09 * k, 0.026, 0.016) for k in range(8)])
    S(cv, balls, '#5a3a22', bv=0.008, gl=0.3, sh=0.2)
    S(cv, union(np.clip(ell(cx, cy, r) - ell(cx, cy, r * 0.78), 0, 1),
                lines([[(cx - r * 0.8, cy), (cx + r * 0.8, cy)], [(cx, cy - r * 0.8), (cx, cy + r * 0.8)]], mw(0.018, 0.007))), '#8a5a30', bv=0.008, gl=0.4, sh=0.4)
    S(cv, ell(cx, cy, 0.022), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2)
    S(cv, sline([(cx, cy), (cx - 0.07, cy - 0.08), (cx - 0.13, cy - 0.10)], mw(0.02, 0.008)), '#2a2a2e', bv=0.004, gl=0.4, sh=0.3)
    S(cv, line([(wx, 0.25), (0.66, 0.25)], mw(0.035, 0.013)), '#8a5a30', bv=0.008, gl=0.3, sh=0.3)
    wt = sline([(0.66, 0.25), (0.69, 0.30), (0.70, 0.38)], mw(0.03, 0.012))
    cv.over('#4a9ad8', wt * 0.9)
    cv.add('#ffffff', blur(line([(0.665, 0.26), (0.69, 0.34)], 0.006), 0.004) * 0.5)
    S(cv, poly([(0.62, 0.36), (0.94, 0.36), (0.92, 0.43), (0.64, 0.43)]), '#7a5230', bv=0.008, gl=0.3, sh=0.35)
    D(cv, poly([(0.645, 0.365), (0.915, 0.365), (0.905, 0.385), (0.655, 0.385)]), '#3a8ad0', ol=0.3)
    return fin(cv, 'azure')


@reg()
def hz_tech_silver_amalgamation():
    cv = Canvas(8203)
    K.parchment(cv, '#cdb88e')
    S(cv, poly([(-0.3, 0.40), (1.3, 0.40), (1.3, 1.05), (-0.3, 1.05)]), vgrad('#8a8680', '#5a5650', 0.4, 1.0), bv=0.0, sh=0)
    stones = []
    for j, y in enumerate(np.arange(0.40, 1.02, 0.07 + 0.0)):
        off = 0.06 * (j % 2)
        for x in np.arange(-0.1 + off, 1.1, 0.14 + 0.03 * j):
            stones.append([(x, y), (x, y + 0.06 + 0.01 * j)])
        stones.append([(-0.1, y), (1.1, y)])
    cv.mul(lines(stones, mw(0.008, 0.003)) * band(0.40, 1.02), 0.35)
    heap = ell(0.5, 0.67, 0.37, 0.18) * band(-1, 0.71)
    S(cv, union(heap, ell(0.5, 0.71, 0.37, 0.06)), vgrad('#a8aaa8', '#5a5c5c', 0.5, 0.77), bv=0.06, gl=0.2, sh=0.5, grad=0)
    tex(cv, heap, 16, 0.3)
    hp = np.clip(ell(0.64, 0.64, 0.07, 0.045) - ell(0.64, 0.655, 0.045, 0.028), 0, 1)
    cv.mul(hp, 0.45)
    cv.add('#ffffff', np.clip(shift(hp, 0.0, 0.006) - hp, 0, 1) * 0.3)
    rng = np.random.default_rng(8203)
    for k in range(13):
        a = rng.random() * math.pi
        d = rng.random() ** 0.7
        x = 0.5 + math.cos(a) * 0.30 * d * (1 if k % 2 else -1)
        y = 0.62 - math.sin(a) * 0.08 * d + 0.04 * rng.random()
        r = 0.016 + 0.018 * rng.random()
        S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.5, '#ffffff', '#6a7078'), bv=r * 0.5, gl=0.9, sh=0.3, grad=0)
        glint(cv, x - r * 0.3, y - r * 0.35, r * 1.2, '#ffffff', 0.7)
    return fin(cv, 'azure')


@reg()
def hz_tech_oil_drilling():
    cv = Canvas(8204)
    field(cv, '#b8dcf4', '#3a78b8', cy=0.7, r=0.9)
    S(cv, rect(-0.3, 0.84, 1.3, 1.05), vgrad('#7a5a3a', '#3a2a1a', 0.84, 1.0), bv=0.004, sh=0)
    engine_house(cv, 0.06, 0.30, 0.86, 0.17, col='#9a7a52', roof='#5a4a3a', smoke=0.0)
    derrick(cv, 0.56, 0.86, 0.62, 0.30, 0.07, col='#6a4424', boards=0.18)
    jet = poly([(0.545, 0.25), (0.575, 0.25), (0.60, 0.08), (0.52, 0.08)])
    plume = union(jet, ell(0.56, 0.075, 0.10, 0.045), ell(0.47, 0.105, 0.065, 0.035), ell(0.65, 0.105, 0.065, 0.035))
    dr = []
    for sg in (-1, 1):
        for k in range(5):
            t = (k + 1) / 5.0
            dr.append(drop_m(0.56 + sg * (0.09 + 0.17 * t), 0.12 + 0.30 * t * t, 0.017 - 0.002 * k, -90))
    S(cv, union(plume, *dr), '#100c08', bv=0.012, gl=0.7, sh=0.25)
    return fin(cv, 'azure')


@reg()
def hz_tech_open_pit_mining():
    cv = Canvas(8205)
    field(cv, '#f2dcb8', '#c89a6a', cy=0.2, r=0.9)
    S(cv, rect(-0.3, 0.26, 1.3, 1.05), '#b08058', bv=0.0, sh=0)
    tex(cv, band(0.26, 1.0), 12, 0.2)
    terraces(cv, 0.5, 0.56, 0.47, 0.30, 7, ('#d8823a', '#a8482a', '#8a8a86', '#c86a34', '#9a3a26', '#7a7a76', '#b85a2a'), wallk=0.42, dy=0.16, rails=True)
    steam_shovel(cv, 0.47, 0.74, 0.10, 1)
    return fin(cv, 'azure')


@reg()
def hz_tech_ocean_floor_mining():
    cv = Canvas(8206)
    cv.fill(vgrad('#04102a', '#0a1c3a', 0, 1))
    cone = poly([(0.46, 0.10), (0.54, 0.10), (0.86, 0.80), (0.14, 0.80)])
    cv.add('#8ab8d8', cone * vmask(0.05, 0.9) * 0.25)
    cv.add('#5a7a9a', blur(rect(0.0, 0.0, 1.0, 1.0) * np.clip(noise(cv.rng, 30, 2) - 0.6, 0, 1), 0.002) * cone * 0.5)
    mud = poly([(-0.3, 0.64), (0.3, 0.62), (0.7, 0.63), (1.3, 0.66), (1.3, 1.05), (-0.3, 1.05)])
    lit = np.clip(1 - np.sqrt(((XN - 0.5) / 0.42) ** 2 + ((YN - 0.76) / 0.18) ** 2), 0, 1)
    cv.over(vgrad('#2a3a4a', '#121c28', 0.62, 1.0), mud)
    cv.add('#c8c0a8', mud * lit ** 0.8 * 0.75)
    tex(cv, mud, 20, 0.2)
    for (x, y, r) in ((0.16, 0.74, 0.035), (0.84, 0.72, 0.03), (0.27, 0.86, 0.04), (0.78, 0.88, 0.045)):
        S(cv, lump(cv, x, y, r, shape_only=True, seed=int(x * 100)), '#141416', bv=r * 0.3, gl=0.3, sh=0.3)
    nod = lump(cv, 0.5, 0.72, 0.15, shape_only=True, seed=11)
    S(cv, nod, rgrad(0.44, 0.64, 0.2, '#6a5034', '#141210'), bv=0.06, gl=0.5, sh=0.6, grad=0)
    cv.add('#d8a060', nod * np.clip(noise(cv.rng, 20, 2) - 0.55, 0, 1) * 0.8)
    glint(cv, 0.44, 0.63, 0.05, '#ffe0b0', 0.7)
    S(cv, rrect(0.42, 0.02, 0.58, 0.10, 0.02), '#e8a020', bv=0.012, gl=0.5, sh=0.3)
    cv.glow(ell(0.5, 0.10, 0.05, 0.015), '#fff4d0', 0.04, 1.0)
    cv.add('#fffbe8', ell(0.5, 0.10, 0.045, 0.012))
    return fin(cv, 'azure')


@reg()
def hz_tech_mercury_disassembly():
    cv = Canvas(8207)
    cv.fill(vgrad('#020206', '#0a0808'))
    starfield(cv, 120, 0.8, big=2)
    d = np.sqrt((XN - 1.0) ** 2 + (YN - 0.0) ** 2)
    cv.add('#ffb040', np.clip(1 - d / 0.95, 0, 1) ** 2 * 0.6)
    cv.over(rgrad(0.88, 0.1, 0.42, '#fffbe0', '#ffb030'), ell(1.0, 0.0, 0.40))
    cv.add('#fff6d0', np.clip(1 - np.abs(d - 0.40) / 0.06, 0, 1) * 0.5)
    mx, my, mr = 0.36, 0.64, 0.25
    col = rock_field(cv, mx, my, mr, '#9a928a', mare=0.3, ncr=14)
    orb(cv, mx, my, mr, col, light=(0.75, -0.6, 0.45), amb=0.03)
    trk = line([(0.17, 0.76), (0.50, 0.50)], mw(0.022, 0.008))
    cv.glow(trk, '#cfe8ff', 0.02, 0.9)
    cv.add('#ffffff', trk)
    pts = bez((0.50, 0.50), (0.60, 0.30), (0.80, 0.24), 12)
    for i, (x, y) in enumerate(pts[1:]):
        r = mw(0.012, 0.005) * (1.0 - 0.04 * i)
        cv.glow(ell(x, y, r), '#ffffff', 0.012, 0.8)
        cv.add('#ffffff', ell(x, y, r))
    return fin(cv, 'azure')


@reg()
def hz_fire_setting_gallery():
    cv = Canvas(8208)
    cv.fill('#120c08')
    rng = np.random.default_rng(8208)
    for k, f in enumerate((1.0, 0.82, 0.66, 0.52, 0.40)):
        pts = []
        for i in range(24):
            t = math.pi * (1 + i / 23.0)
            j = 1 + 0.08 * (rng.random() - 0.5)
            pts.append((0.5 + 0.48 * f * j * math.cos(t), 0.86 - (0.80 * f) * j * (-math.sin(t)) * 0.95))
        pts += [(0.5 + 0.48 * f, 0.86 + 0.1 * f), (0.5 - 0.48 * f, 0.86 + 0.1 * f)]
        g = 0.18 + 0.16 * k
        cv.over(np.clip(C('#8a7a6a') * g * 1.6, 0, 1), spoly(pts, 3) * 1.0)
        tex(cv, spoly(pts, 3), 14, 0.3)
    end = spoly([(0.32, 0.86), (0.30, 0.62), (0.40, 0.50), (0.56, 0.48), (0.70, 0.58), (0.70, 0.86)], 4)
    cv.over('#9a7a5a', end)
    tex(cv, end, 12, 0.35)
    ck = lines([[(0.50, 0.80), (0.46, 0.66), (0.52, 0.56)], [(0.46, 0.66), (0.36, 0.60)], [(0.54, 0.72), (0.64, 0.62), (0.66, 0.54)]], mw(0.014, 0.005))
    cv.over('#140a06', ck * end)
    cv.glow(ell(0.5, 0.80, 0.22, 0.1), '#ff8a2a', 0.08, 0.9)
    for (y, x0, x1) in ((0.86, 0.36, 0.64), (0.82, 0.40, 0.60)):
        S(cv, rrect(x0, y - 0.022, x1, y + 0.022, 0.022), '#5a361c', bv=0.012, gl=0.3, sh=0.4)
    for (x, s) in ((0.42, 0.15), (0.50, 0.22), (0.58, 0.16)):
        K.flame(cv, x, 0.84, s, glow=False)
    cv.add('#ff9a40', rmask(0.5, 0.78, 0.6) ** 2 * 0.35)
    S(cv, union(rect(0.12, 0.30, 0.17, 0.98), rect(0.83, 0.30, 0.88, 0.98), rect(0.10, 0.27, 0.90, 0.32)), '#5a3a20', bv=0.012, gl=0.3, sh=0.5)
    S(cv, rect(-0.3, 0.92, 1.3, 1.05), '#2a1e16', bv=0.004, sh=0)
    return fin(cv, 'bronze')


@reg()
def hz_drainage_adit():
    cv = Canvas(8209)
    K.sky(cv, 'day', clouds=0.4)
    hill = poly([(-0.3, 0.30), (0.2, 0.24), (0.6, 0.26), (1.3, 0.34), (1.3, 1.05), (-0.3, 1.05)])
    S(cv, hill, vgrad('#7ab84a', '#3a6a28', 0.24, 1.0), bv=0.01, sh=0, grad=0)
    tex(cv, hill, 14, 0.2)
    K.tree(cv, 0.12, 0.42, 0.18, 'round', '#3a7a34')
    K.tree(cv, 0.88, 0.44, 0.16, 'round', '#3a7a34')
    cx, cy = 0.5, 0.62
    stones = union(ell(cx, cy, 0.25, 0.25) * band(-1, cy), rect(cx - 0.25, cy, cx + 0.25, 0.80))
    S(cv, stones, '#a8a49a', bv=0.02, gl=0.3, sh=0.5)
    vs = []
    for i in range(9):
        a = math.radians(180 + 180 * i / 8.0)
        vs.append([(cx + 0.15 * math.cos(a), cy + 0.15 * math.sin(a)), (cx + 0.25 * math.cos(a), cy + 0.25 * math.sin(a))])
    cv.mul(lines(vs, mw(0.008, 0.003)) * stones, 0.45)
    cv.mul(lines([[(cx - 0.25, cy + 0.06), (cx - 0.15, cy + 0.06)], [(cx + 0.15, cy + 0.06), (cx + 0.25, cy + 0.06)],
                  [(cx - 0.25, cy + 0.12), (cx - 0.15, cy + 0.12)], [(cx + 0.15, cy + 0.12), (cx + 0.25, cy + 0.12)]], mw(0.008, 0.003)) * stones, 0.45)
    mouth = union(ell(cx, cy, 0.15, 0.15) * band(-1, cy), rect(cx - 0.15, cy, cx + 0.15, 0.80))
    cv.over(vgrad('#0a0806', '#2a2018', cy - 0.15, 0.8), mouth)
    st = poly([(cx - 0.10, 0.80), (cx + 0.10, 0.80), (cx + 0.30, 1.05), (cx - 0.30, 1.05)])
    S(cv, st, '#6a5a3a', bv=0.006, sh=0.3)
    wat = poly([(cx - 0.08, 0.78), (cx + 0.08, 0.78), (cx + 0.24, 1.05), (cx - 0.24, 1.05)])
    cv.over(vgrad('#2a5a8a', '#4a9ad8', 0.78, 1.0), wat)
    cv.add('#ffffff', lines([[(cx - 0.05 + 0.03 * k, 0.82 + 0.04 * k), (cx + 0.02 + 0.03 * k, 0.83 + 0.04 * k)] for k in range(-2, 4)], mw(0.008, 0.003)) * wat * 0.5)
    return fin(cv, 'bronze')


@reg(True)
def hz_upper_harz_water_system():
    cv = Canvas(8210)
    if ICON:
        K.sky(cv, 'day', clouds=0.35)
        K.hills(cv, 0.30, '#2e4e3a', 0.04)
        for x in np.arange(0.04, 1.0, 0.07):
            spruce(cv, x, 0.42 + 0.01 * math.sin(x * 20), 0.16 + 0.04 * math.sin(x * 13), '#1c3a26')
        pond = ell(0.42, 0.45, 0.40, 0.075)
        S(cv, pond, vgrad('#8cc0e6', '#2a5a8c', 0.38, 0.52), bv=0.006, gl=0.6, sh=0.2, grad=0)
        cv.add('#ffffff', pond * hmask(0.1, 0.5) * hmask(0.8, 0.5) * 0.25)
        S(cv, poly([(-0.1, 0.47), (0.86, 0.46), (0.92, 0.60), (-0.1, 0.62)]), vgrad('#6a9a48', '#3a6a2a', 0.46, 0.62), bv=0.012, gl=0.2, sh=0.4, grad=0)
        D(cv, poly([(-0.1, 0.465), (0.86, 0.455), (0.87, 0.48), (-0.1, 0.49)]), '#8a8a82', ol=0.4, bv=0.004, gl=0.3)
        S(cv, rect(-0.3, 0.60, 1.3, 1.05), vgrad('#4a7a34', '#2a4a1e', 0.6, 1.0), bv=0.004, sh=0)
        D(cv, rect(0.56, 0.565, 0.62, 0.61), '#1a120c', ol=0.4)
        S(cv, union(line([(0.60, 0.60), (0.80, 0.60)], mw(0.035, 0.014)), lines([[(0.66, 0.61), (0.66, 0.70)], [(0.76, 0.61), (0.76, 0.66)]], mw(0.014, 0.006))),
          '#7a5230', bv=0.006, gl=0.3, sh=0.35)
        water_wheel(cv, 0.72, 0.78, 0.15, '#6a4424')
        wf = sline([(0.80, 0.60), (0.84, 0.63), (0.83, 0.70)], mw(0.03, 0.012))
        cv.over('#7ab8e8', wf * 0.9)
        for (x, h) in ((0.12, 0.30), (0.24, 0.26), (0.92, 0.26)):
            spruce(cv, x, 0.98, h, '#1a3420')
        return fin(cv, 'gold', 'gold')
    # a wooded upland of the Harz in the eighteenth century
    cv.fill(vgrad('#6a98d0', '#e2eae8', 0.0, 0.5))
    K.hills(cv, 0.32, '#5a7a8a', 0.05)
    K.hills(cv, 0.40, '#3a5a4a', 0.05)
    for x in np.arange(XMIN, XMAX, 0.035):
        spruce(cv, x, 0.47 + 0.02 * math.sin(x * 9), 0.09 + 0.03 * math.sin(x * 17), '#1e3a2a', sh=0.1, ol=0.3)
    slope = poly([(XMIN - 0.1, 0.50), (0.4, 0.52), (0.9, 0.58), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    S(cv, slope, vgrad('#6a9a48', '#2e4e22', 0.5, 1.0), bv=0.004, sh=0, grad=0)
    tex(cv, slope, 12, 0.18)
    pond = ell(0.02, 0.535, 0.30, 0.045)
    S(cv, pond, vgrad('#7ab0dc', '#2a5a8c', 0.49, 0.58), bv=0.004, gl=0.7, sh=0.1, grad=0)
    cv.add('#ffffff', pond * band(0.505, 0.52) * 0.3)
    S(cv, poly([(-0.30, 0.56), (0.33, 0.555), (0.38, 0.61), (-0.30, 0.62)]), vgrad('#7aa858', '#4a7a34', 0.55, 0.62), bv=0.01, gl=0.2, sh=0.4, grad=0)
    dpts = cr([(0.33, 0.585), (0.50, 0.595), (0.66, 0.615), (0.80, 0.64)], 8)
    S(cv, line(dpts, 0.03), '#c8b48a', bv=0.002, sh=0.2, ol=0.3)
    S(cv, line([(x, y - 0.006) for (x, y) in dpts], 0.012), '#6aa0d0', bv=0, gl=0.5, sh=0, ol=0.3)
    for (x, y) in ((0.46, 0.60), (0.53, 0.605)):
        tiny(cv, x, y + 0.012, 0.06, '#18181c', SK['tan'], d=1, arm=10, arm2=-10, hat='cap', hatc='#18181c')
    for (x, h) in ((1.18, 0.30), (1.06, 0.20)):
        S(cv, union(rect(x - 0.06, 0.78 - h, x + 0.06, 0.78), poly([(x - 0.075, 0.78 - h), (x, 0.78 - h - 0.1), (x + 0.075, 0.78 - h)])), '#6a4a2e', bv=0.008, gl=0.2, sh=0.4)
        cv.mul(lines([[(x - 0.06 + 0.02 * i, 0.78 - h), (x - 0.06 + 0.02 * i, 0.78)] for i in range(1, 6)], 0.002), 0.35)
    for (x, r) in ((0.78, 0.085), (0.95, 0.075)):
        S(cv, rect(x - 0.11, 0.70, x + 0.11, 0.80), '#5a3c22', bv=0.006, sh=0.3)
        water_wheel(cv, x, 0.70, r, '#7a5230')
        cv.over('#9ad0f0', sline([(x - 0.06, 0.64), (x - 0.03, 0.62), (x + 0.02, 0.625)], 0.012) * 0.8)
    S(cv, line([(0.80, 0.64), (1.0, 0.64)], 0.014), '#7a5230', bv=0.002, sh=0.2)
    for (x, y, w) in ((0.90, 0.88, 0.10), (1.12, 0.86, 0.12), (1.22, 0.92, 0.08)):
        S(cv, ell(x, y, w, w * 0.5) * band(-1, y), '#8a8680', bv=0.02, gl=0.2, sh=0.3)
    for (x, h) in ((-0.20, 0.36), (-0.06, 0.28), (0.12, 0.40), (0.66, 0.32), (1.24, 0.30)):
        spruce(cv, x, 1.02, h, '#16301e')
    return fin(cv, 'gold', 'gold')


@reg()
def hz_amalgamation_patio():
    cv = Canvas(8211)
    cv.fill(vgrad('#3a6ab8', '#a8c8e8', 0, 0.3))
    S(cv, rect(-0.3, 0.14, 1.3, 0.34), '#d8a870', bv=0.01, gl=0.2, sh=0.3)
    ar = [(x, 0.19, x + 0.12, 0.34) for x in np.arange(0.04, 1.0, 0.2)]
    for (a, b, c, d) in ar:
        D(cv, union(rect(a, b + 0.06, c, d), ell((a + c) / 2, b + 0.06, (c - a) / 2, 0.06)), '#7a4a28', ol=0.4)
    S(cv, rect(-0.3, 0.12, 1.3, 0.15), '#b88a5a', bv=0.004, sh=0.3)
    S(cv, rect(-0.3, 0.34, 1.3, 1.05), vgrad('#8c8a84', '#5a5852', 0.34, 1.0), bv=0.004, sh=0)
    fs = [[(x, 0.34), (x + (x - 0.5) * 0.9, 1.02)] for x in np.arange(-0.2, 1.25, 0.12)] + [[(-0.3, y), (1.3, y)] for y in (0.40, 0.48, 0.58, 0.70, 0.84)]
    cv.mul(lines(fs, mw(0.006, 0.002)), 0.35)
    torta = ell(0.5, 0.66, 0.44, 0.20)
    S(cv, torta, vgrad('#9a9c9a', '#5a5c5c', 0.46, 0.86), bv=0.03, gl=0.2, sh=0.4, grad=0)
    tex(cv, torta, 18, 0.25)
    hp = []
    for k in range(7):
        x, y = 0.18 + 0.08 * k, 0.78 - 0.035 * k + 0.02 * (k % 2)
        hp.append((x, y, 0.016, 0.011))
    hpm = ells(hp)
    cv.mul(hpm, 0.45)
    rng = np.random.default_rng(8211)
    for k in range(9):
        x, y = 0.2 + 0.6 * rng.random(), 0.56 + 0.2 * rng.random()
        r = 0.012 + 0.008 * rng.random()
        S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.5, '#ffffff', '#7a8088'), bv=r * 0.5, gl=0.9, sh=0.2, grad=0)
    mule(cv, 0.66, 0.66, 0.30, 1, '#7a5a44')
    return fin(cv, 'bronze')


def valenciana_church(cv, cx, base, s, tower_side=1):
    """San Cayetano: pink stone facade with an ornate (churrigueresque) central bay and one tower."""
    pink, dpink = '#e8a0a0', '#b86a70'
    w, h = s * 0.42, s * 0.62
    tx = cx + tower_side * (w + s * 0.08)
    tw = s * 0.12
    S(cv, union(rect(tx - tw, base - s * 0.95, tx + tw, base), rect(tx - tw * 0.8, base - s * 1.08, tx + tw * 0.8, base - s * 0.95)), hgrad('#f4b8b4', '#a85a60', tx - tw, tx + tw), bv=s * 0.02, gl=0.3, sh=0.4, grad=0)
    D(cv, union(rect(tx - tw * 0.5, base - s * 0.9, tx + tw * 0.5, base - s * 0.76), ell(tx, base - s * 0.9, tw * 0.5, tw * 0.5)), '#3a1a1c', ol=0.4)
    S(cv, union(ell(tx, base - s * 1.08, tw * 0.75, tw * 0.6) * band(-1, base - s * 1.08), rect(tx - tw * 0.06, base - s * 1.24, tx + tw * 0.06, base - s * 1.12)), '#d88a8a', bv=s * 0.015, gl=0.4, sh=0.2)
    S(cv, union(rect(cx - w, base - h, cx + w, base), poly([(cx - w, base - h), (cx - w * 0.5, base - h - s * 0.08), (cx, base - h - s * 0.18), (cx + w * 0.5, base - h - s * 0.08), (cx + w, base - h)])),
      hgrad('#f8c0bc', '#b8707a', cx - w, cx + w), bv=s * 0.02, gl=0.3, sh=0.45, grad=0)
    bay = union(rect(cx - w * 0.55, base - h * 0.95, cx + w * 0.55, base), ell(cx, base - h * 0.95, w * 0.55, s * 0.08))
    D(cv, bay, '#d88890', ol=0.4)
    rng = np.random.default_rng(int(cx * 1000))
    bumps = [(cx + w * 0.5 * (rng.random() * 2 - 1), base - h * 0.95 * rng.random() - s * 0.02, s * 0.010, s * 0.014) for _ in range(120)]
    bm = ells(bumps) * bay
    cv.shape(bm, '#c87a84', bevel=s * 0.006, gloss=0.1, shadow=0.3, outline=0.15, ow=mw(0.004, 0.0015))
    cv.add('#ffe0e0', np.clip(shift(bm, -0.002, -0.002) - bm, 0, 1) * 0.5)
    for f in (-0.75, -0.28, 0.28, 0.75):
        x = cx + w * f * 0.73
        D(cv, poly([(x - s * 0.03, base - h * 0.95), (x + s * 0.03, base - h * 0.95), (x + s * 0.012, base - h * 0.3), (x - s * 0.012, base - h * 0.3)]), '#c87880', ol=0.4, bv=s * 0.006, gl=0.4)
    D(cv, union(rect(cx - w * 0.2, base - h * 0.42, cx + w * 0.2, base), ell(cx, base - h * 0.42, w * 0.2, w * 0.2)), '#3a2018', ol=0.5)
    D(cv, ell(cx, base - h * 0.75, s * 0.05), '#6a3a3a', ol=0.4)


@reg(True)
def hz_valenciana_mine():
    cv = Canvas(8212)
    cv.fill(vgrad('#1a3a8a', '#7aa8e0', 0.0, 0.8))
    if ICON:
        S(cv, rect(-0.3, 0.86, 1.3, 1.05), vgrad('#c8a060', '#8a6a3a', 0.86, 1.0), bv=0.004, sh=0)
        derrick(cv, 0.12, 0.87, 0.51, 0.14, 0.05, col='#9a7048', lw=mw(0.024, 0.009), pulley=False)
        S(cv, ring(0.12, 0.34, 0.045, 0.045, mw(0.018, 0.007)), '#e2e6ea', bv=0.004, gl=0.7, sh=0.3)
        valenciana_church(cv, 0.50, 0.88, 0.72, 1)
        return fin(cv, 'gold', 'gold')
    # a sunny hillside above Guanajuato in the 1790s
    K.mountains(cv, 0.56, '#8a7a9a', n=5, height=0.18, snow=False)
    hill = poly([(XMIN - 0.1, 0.62), (0.2, 0.60), (0.7, 0.66), (XMAX + 0.1, 0.74), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    S(cv, hill, vgrad('#d8b070', '#8a6a3a', 0.6, 1.0), bv=0.004, sh=0, grad=0)
    tex(cv, hill, 12, 0.2)
    for (x, y) in ((-0.15, 0.64), (-0.05, 0.66), (0.58, 0.68), (1.15, 0.76)):
        S(cv, rect(x - 0.03, y - 0.03, x + 0.03, y), '#e8d8c0', bv=0.004, sh=0.2, ol=0.4)
        S(cv, poly([(x - 0.035, y - 0.03), (x, y - 0.05), (x + 0.035, y - 0.03)]), '#a85a3a', bv=0.003, sh=0.1, ol=0.4)
    valenciana_church(cv, 0.24, 0.70, 0.52, -1)
    sx = 0.82
    oc = polys([[(sx - 0.10, 0.72), (sx - 0.10, 0.40), (sx - 0.05, 0.34), (sx + 0.05, 0.34), (sx + 0.10, 0.40), (sx + 0.10, 0.72)]])
    S(cv, oc, hgrad('#d8d0c4', '#7a7064', sx - 0.1, sx + 0.1), bv=0.012, gl=0.3, sh=0.45, grad=0)
    cv.mul(lines([[(sx - 0.05, 0.34), (sx - 0.05, 0.72)], [(sx + 0.05, 0.34), (sx + 0.05, 0.72)]], 0.003) * oc, 0.3)
    S(cv, polys([[(sx - 0.15, 0.72), (sx - 0.10, 0.50), (sx - 0.10, 0.72)], [(sx + 0.15, 0.72), (sx + 0.10, 0.50), (sx + 0.10, 0.72)]]), '#b8ae9e', bv=0.008, sh=0.3)
    D(cv, union(rect(sx - 0.03, 0.60, sx + 0.03, 0.72), ell(sx, 0.60, 0.03)), '#2a2018', ol=0.4)
    wx = 1.10
    S(cv, poly([(wx - 0.10, 0.62), (wx, 0.52), (wx + 0.10, 0.62)]), '#8a5a3a', bv=0.008, gl=0.3, sh=0.3)
    S(cv, lines([[(wx - 0.08, 0.62), (wx - 0.08, 0.72)], [(wx + 0.08, 0.62), (wx + 0.08, 0.72)], [(wx, 0.62), (wx, 0.72)]], 0.008), '#5a3a22', bv=0, sh=0.2)
    S(cv, line([(wx, 0.68), (wx - 0.12, 0.70)], 0.006), '#5a3a22', bv=0, sh=0.2)
    mule(cv, wx - 0.15, 0.76, 0.12, -1, '#5a4434')
    for i, (x, y) in enumerate(((0.62, 0.80), (0.53, 0.82), (0.44, 0.84), (0.35, 0.86))):
        mule(cv, x, y, 0.10, -1, '#6a5040' if i % 2 else '#4a3a2e', pack='#c8b48a')
    tiny(cv, 0.70, 0.79, 0.09, '#e8e0d0', SK['tan'], d=-1, arm=40, hat='broad', hatc='#c8a860')
    pat = poly([(0.56, 0.92), (XMAX + 0.1, 0.88), (XMAX + 0.1, 1.05), (0.50, 1.05)])
    S(cv, pat, '#8a8680', bv=0.004, sh=0.2)
    cv.mul(lines([[(x, 0.9), (x - 0.04, 1.05)] for x in np.arange(0.6, 1.3, 0.08)], 0.002) * pat, 0.3)
    S(cv, ell(0.92, 0.97, 0.22, 0.05), '#6a6c6c', bv=0.01, gl=0.2, sh=0.2)
    for (x, d) in ((0.78, 1), (0.98, -1), (1.12, -1)):
        tiny(cv, x, 0.99, 0.13, '#efe8d8', SK['brown'], d=d, arm=70, arm2=30, hat='broad', hatc='#d8b870')
    return fin(cv, 'gold', 'gold')


@reg()
def hz_pipeline_pumping_station():
    cv = Canvas(8213)
    K.sky(cv, 'sepia', clouds=0.3)
    S(cv, rect(-0.3, 0.70, 1.3, 1.05), vgrad('#9a8a5a', '#5a4a2a', 0.7, 1.0), bv=0.004, sh=0)
    chimney(cv, 0.80, 0.62, 0.50, 0.05, smoke=0.07, smokec='#6a6660')
    S(cv, rect(0.12, 0.40, 0.74, 0.70), '#a8503a', bv=0.012, gl=0.2, sh=0.45)
    bricks(cv, rect(0.12, 0.40, 0.74, 0.70), 0.12, 0.74, 0.40, 0.70, 0.06, 0.03, '#3a160c', 0.35, mw(0.005, 0.002))
    S(cv, poly([(0.09, 0.40), (0.20, 0.28), (0.66, 0.28), (0.77, 0.40)]), '#4a4e58', bv=0.01, gl=0.3, sh=0.3)
    for x in (0.22, 0.36, 0.50, 0.64):
        D(cv, union(rect(x - 0.035, 0.48, x + 0.035, 0.62), ell(x, 0.48, 0.035)), '#2a1a14', ol=0.4)
    pipe = line([(0.40, 0.66), (0.62, 0.80), (1.15, 1.05)], mw(0.07, 0.028), round_caps=False)
    S(cv, lines([[(0.70, 0.86), (0.70, 0.93)], [(0.88, 0.94), (0.88, 1.02)]], mw(0.03, 0.012)), '#3a3a3e', bv=0.004, sh=0.3)
    S(cv, pipe, '#2a2a2e', bv=0.03, gl=0.55, sh=0.5)
    for (x, y) in ((0.56, 0.76), (0.78, 0.875)):
        D(cv, ellp(x, y, 0.016, 0.045, ang=-30), '#4a4a50', ol=0.4, bv=0.004, gl=0.5)
    return fin(cv, 'steel')


@reg(True)
def hz_drake_well():
    cv = Canvas(8214)
    if ICON:
        K.sky(cv, 'day', clouds=0.3)
        K.hills(cv, 0.44, '#2e5a2e', 0.05)
        for x in np.arange(0.0, 1.05, 0.08):
            K.tree(cv, x, 0.62 + 0.02 * math.sin(x * 11), 0.16, 'round', '#2a5a2a')
        S(cv, rect(-0.3, 0.84, 1.3, 1.05), vgrad('#6a5034', '#3a2a1a', 0.84, 1.0), bv=0.004, sh=0)
        engine_house(cv, 0.58, 0.90, 0.88, 0.20, col='#8a6a48', roof='#4a3e34', smoke=0.05)
        derrick(cv, 0.38, 0.88, 0.70, 0.22, 0.08, col='#7a5634', boards=0.8, lw=mw(0.018, 0.007))
        return fin(cv, 'gold', 'gold')
    # Oil Creek, Pennsylvania, late summer 1859
    cv.fill(vgrad('#8ab4d8', '#f0e2c0', 0.0, 0.55))
    K.hills(cv, 0.40, '#4a6a3a', 0.06)
    K.hills(cv, 0.50, '#2e5226', 0.05)
    for x in np.arange(XMIN, XMAX, 0.06):
        K.tree(cv, x, 0.62 + 0.03 * math.sin(x * 7), 0.12 + 0.03 * math.sin(x * 13), 'round' if int(x * 100) % 3 else 'pine', '#2a5a28')
    gr = band(0.62, 1.02)
    cv.over(vgrad('#7a6040', '#4a3a26', 0.62, 1.0), gr)
    tex(cv, gr, 14, 0.3)
    cv.over('#2a2016', blur(ell(0.32, 0.86, 0.35, 0.05), 0.02) * 0.5)
    for (x, y) in ((-0.15, 0.70), (0.06, 0.76), (0.62, 0.68), (0.98, 0.92), (1.18, 0.74)):
        cyl(cv, x - 0.025, x + 0.025, y - 0.03, y, '#8a6a48', k=0.4, ol=0.4)
    engine_house(cv, 0.04, 0.24, 0.80, 0.17, col='#9a7a52', roof='#4a3e34', smoke=0.05)
    derrick(cv, 0.36, 0.80, 0.66, 0.20, 0.07, col='#7a5634', boards=0.75, lw=0.006)
    for i, x in enumerate(np.arange(0.62, 1.22, 0.075)):
        cyl(cv, x - 0.03, x + 0.03, 0.74, 0.82, '#8a5a30', k=0.35, ol=0.45)
        D(cv, rects([(x - 0.03, 0.765, x + 0.03, 0.772), (x - 0.03, 0.80, x + 0.03, 0.807)]), '#3a3a3e', ol=0.2)
    for (x, d) in ((-0.20, 1), (-0.13, 1), (-0.06, 1), (1.12, -1), (1.19, -1)):
        tiny(cv, x, 0.70, 0.10, ('#4a3a5a', '#5a4a3a', '#3a4a5a', '#6a3a3a', '#3a3a3a')[int(abs(x * 10)) % 5], SK['light'], d=d, arm=10, hat='broad', hatc='#2a2018')
    dr = P(cv, 0.53, 0.97, 0.42, 1, '#f2eee4', 'light', hat='broad', hatc='#4a3a2a', hand=(0.62, 0.56), hand2=(0.50, 0.70), legc='#3a3a42', sleeve='#f2eee4')
    S(cv, lines([[(0.515, 0.62), (0.525, 0.80)], [(0.545, 0.62), (0.535, 0.80)]], 0.004), '#3a2a1e', bv=0, sh=0, ol=0.2)
    S(cv, union(rect(0.62, 0.50, 0.66, 0.535), ell(0.64, 0.535, 0.02, 0.006)), '#9aa0a8', bv=0.004, gl=0.6, sh=0.3)
    S(cv, line([(0.62, 0.52), (0.60, 0.565)], 0.006), '#5a4a3a', bv=0, sh=0)
    cv.over('#0c0a08', ell(0.64, 0.50, 0.018, 0.005))
    for k in range(3):
        S(cv, drop_m(0.645 + 0.004 * k, 0.56 + 0.035 * k, 0.006, -90), '#0c0a08', bv=0.002, gl=0.8, sh=0)
    tm = P(cv, 0.74, 0.96, 0.44, -1, '#1e1e24', 'light', hat='tall', hatc='#141418', hand=(0.70, 0.66), hand2=(0.77, 0.68), legc='#26262c', collar='#f2f0ea')
    beard(cv, tm['head'], -1, '#5a4434', 0.8)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_flotation_mill():
    cv = Canvas(8215)
    K.interior(cv, '#1c2420', '#5a6a60', 0.6, 0.3)
    S(cv, rect(-0.3, 0.86, 1.3, 1.05), '#3a3e3a', bv=0.004, sh=0)
    cells = [(0.06, 0.52, 0.46, 0.84), (0.46, 0.40, 0.76, 0.62), (0.70, 0.30, 0.94, 0.48)]
    for i, (x0, y0, x1, y1) in enumerate(cells[::-1]):
        h = (y1 - y0) * 0.5
        S(cv, rect(x0, y0 + h * 0.4, x1, y1), vgrad('#7a848c', '#3a4248', y0, y1), bv=0.01, gl=0.4, sh=0.45, grad=0)
        top = ell((x0 + x1) / 2, y0 + h * 0.4, (x1 - x0) / 2, h * 0.45)
        fr = union(top, rect(x0, y0 + h * 0.4 - 0.005, x1, y0 + h * 0.45))
        S(cv, fr, '#8a9a7a', bv=0.02, gl=0.3, sh=0.2)
        rng = np.random.default_rng(8215 + i)
        bub = [((x0 + (x1 - x0) * rng.random()), y0 + h * 0.4 + h * 0.4 * (rng.random() - 0.5), r, r) for r in (0.008 + 0.014 * rng.random(int(60 * (x1 - x0))))]
        bm = ells(bub) * fr
        cv.shape(bm, '#dfe6d8', bevel=0.005, gloss=0.8, shadow=0.15, outline=0.35, ow=mw(0.005, 0.002))
    x0, y0, x1, y1 = cells[0]
    S(cv, line([(x0 - 0.02, y0 + 0.02), (x1 + 0.06, y0 - 0.02)], mw(0.022, 0.008)), '#2a2c30', bv=0.006, gl=0.5, sh=0.3)
    for k in range(4):
        px = x0 + 0.06 + k * 0.1
        py = y0 + 0.02 - 0.01 * k
        S(cv, rr(px, py + 0.02, 0.016, 0.07, -20 + 30 * (k % 2), 0.004), '#4a4e56', bv=0.004, gl=0.4, sh=0.3)
    S(cv, poly([(0.02, 0.84), (0.50, 0.84), (0.50, 0.92), (0.02, 0.92)]), '#5a646c', bv=0.008, gl=0.3, sh=0.4)
    fo = ell(0.26, 0.84, 0.22, 0.03)
    S(cv, fo, '#c8d4c0', bv=0.008, gl=0.5, sh=0)
    return fin(cv, 'steel')


@reg()
def hz_diamond_cutting_works():
    cv = Canvas(8216)
    K.interior(cv, '#060a14', '#2a3a5a', 0.5, 0.4)
    wc = (0.48, 0.80)
    S(cv, union(ell(wc[0], wc[1], 0.44, 0.13), rect(wc[0] - 0.44, wc[1], wc[0] + 0.44, wc[1] + 0.04), ell(wc[0], wc[1] + 0.04, 0.44, 0.13)),
      hgrad('#c8d0d8', '#3a424c', 0.04, 0.92), bv=0.01, gl=0.6, sh=0.4, grad=0)
    D(cv, ell(wc[0], wc[1], 0.44, 0.13), rgrad(wc[0] - 0.1, wc[1] - 0.04, 0.5, '#e8eef4', '#5a6470'), ol=0.45, bv=0.004, gl=0.6)
    sw = np.clip(np.sin(np.arctan2((YN - wc[1]) / 0.3, XN - wc[0]) * 18) * 0.5 + 0.5, 0, 1)
    cv.mul(ell(wc[0], wc[1], 0.44, 0.13) * sw * 0.15, 1.0)
    cv.add('#ffffff', arc(wc[0], wc[1], 0.36, 0.09, 200, 300, mw(0.012, 0.004)) * 0.5)
    dx, dy = 0.48, 0.47
    crown_m = poly([(dx - 0.13, dy), (dx - 0.08, dy - 0.07), (dx + 0.08, dy - 0.07), (dx + 0.13, dy)])
    pav = poly([(dx - 0.13, dy), (dx + 0.13, dy), (dx, dy + 0.17)])
    S(cv, union(crown_m, pav), rgrad(dx - 0.04, dy - 0.04, 0.2, '#ffffff', '#8ad0f0'), bv=0.012, gl=0.9, sh=0.4, grad=0)
    fac = lines([[(dx - 0.08, dy - 0.07), (dx - 0.05, dy)], [(dx + 0.08, dy - 0.07), (dx + 0.05, dy)], [(dx, dy - 0.07), (dx - 0.05, dy)], [(dx, dy - 0.07), (dx + 0.05, dy)],
                 [(dx - 0.05, dy), (dx, dy + 0.17)], [(dx + 0.05, dy), (dx, dy + 0.17)], [(dx - 0.13, dy), (dx + 0.13, dy)]], mw(0.006, 0.002))
    cv.over('#3a7ab0', fac * union(crown_m, pav) * 0.6)
    cv.add('#ffffff', poly([(dx - 0.06, dy - 0.065), (dx + 0.02, dy - 0.065), (dx - 0.02, dy - 0.01)]) * 0.6)
    S(cv, union(line([(dx + 0.10, dy - 0.03), (0.92, 0.10)], mw(0.03, 0.012)), line([(dx + 0.12, dy + 0.0), (0.97, 0.16)], mw(0.03, 0.012))),
      hgrad('#e8eef4', '#6a7480', 0.5, 0.97), bv=0.008, gl=0.8, sh=0.4, grad=0)
    for (x, y, r) in ((0.30, 0.36, 0.06), (0.66, 0.30, 0.05), (0.34, 0.62, 0.04), (0.70, 0.60, 0.035), (0.48, 0.26, 0.045)):
        glint(cv, x, y, r, '#e8f8ff', 0.9)
    return fin(cv, 'steel')


@reg(True)
def hz_bingham_canyon_mine():
    cv = Canvas(8217)
    cv.fill(vgrad('#a8c8e0', '#f2e6cc', 0.0, 0.4))
    if ICON:
        K.mountains(cv, 0.34, '#a87a5a', n=4, height=0.16, snow=False)
        S(cv, rect(-0.3, 0.30, 1.3, 1.05), vgrad('#b88a5a', '#8a6040', 0.3, 1.0), bv=0.004, sh=0)
        rng = np.random.default_rng(82171)
        terraces(cv, 0.52, 0.62, 0.50, 0.32, 8, ('#d8823a', '#9a8a7a', '#b8502a', '#8a8680', '#c86a34', '#7a6a60'), wallk=0.42, dy=0.16, jit=0.05, rng=rng, rails=True)
        ore_train(cv, 0.40, 0.505, 0.11, 1, cars=2, smoke=True)
        return fin(cv, 'gold', 'gold')
    # Bingham Canyon from its rim in the 1920s
    K.hills(cv, 0.20, '#a88a72', amp=0.07, seed_scale=4)
    K.hills(cv, 0.27, '#b8906a', amp=0.05, seed_scale=6)
    S(cv, rect(XMIN - 0.1, 0.28, XMAX + 0.1, 1.05), '#9a7050', bv=0.004, sh=0)
    rng = np.random.default_rng(82172)
    tr = terraces(cv, 0.5, 0.66, 0.95, 0.40, 11, ('#d8823a', '#9a8a7a', '#b8502a', '#8a8680', '#c86a34', '#7a6a60', '#c87848'), wallk=0.42, dy=0.24, jit=0.03, rng=rng, rails=True)
    for (k, u, d) in ((2, 0.30, 1), (4, 0.62, -1), (6, 0.40, 1), (3, 0.82, -1)):
        cx, yk, a, b = tr[k]
        x = cx + a * (u * 2 - 1) * 0.8
        y = yk - b * math.sqrt(max(0.0, 1 - ((x - cx) / a) ** 2)) + 0.012
        ore_train(cv, x, y, 0.06, d, cars=3, smoke=True)
    for (k, u, d) in ((5, 0.2, 1), (7, 0.7, -1), (3, 0.12, 1)):
        cx, yk, a, b = tr[k]
        x = cx + a * (u * 2 - 1) * 0.8
        y = yk - b * math.sqrt(max(0.0, 1 - ((x - cx) / a) ** 2)) + 0.014
        steam_shovel(cv, x, y, 0.05, d)
    rimm = poly([(XMIN - 0.1, 0.86), (0.05, 0.84), (0.30, 0.90), (0.40, 1.05), (XMIN - 0.1, 1.05)])
    S(cv, rimm, vgrad('#7a5a3a', '#4a3424', 0.84, 1.0), bv=0.01, gl=0.2, sh=0.5, grad=0)
    for (x, hat, c, hand) in ((-0.14, 'broad', '#4a4a3a', None), (-0.02, 'bowler', '#3a3a44', (0.04, 0.80)), (0.10, 'broad', '#5a4a3a', (0.18, 0.74))):
        p = P(cv, x, 1.0, 0.26, 1, c, 'light', hat=hat, hatc='#2a2018', hand=hand, legc='#3a3028')
    S(cv, poly([(0.0, 0.79), (0.07, 0.775), (0.08, 0.81), (0.01, 0.825)]), '#f2ecd8', bv=0.003, sh=0.3)
    cv.over('#3a5a8a', lines([[(0.01, 0.80), (0.06, 0.79)], [(0.02, 0.81), (0.07, 0.80)]], 0.002) * 0.7)
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_capstone_mine():
    cv = Canvas(8218)
    if ICON:
        field(cv, '#1a2650', '#04060e', cy=0.5)
        cx = 0.54
        laurel(cv, cx, 0.54, 0.36, 100, 222, '#e8b840', n=6, lf=0.06)
        laurel(cv, cx, 0.54, 0.36, 80, -42, '#e8b840', n=6, lf=0.06)
        sh_ = shield_m(cx, 0.30, 0.46, 0.58)
        S(cv, sh_, agrad('#ffe08a', '#8a5a14', 50), bv=0.025, gl=0.6, sh=0.5, grad=0)
        D(cv, shield_m(cx, 0.33, 0.40, 0.52), rgrad(cx - 0.06, 0.45, 0.4, '#3a3a40', '#08080a'), ol=0.4, bv=0.02, gl=0.3)
        for a in (40, -40):
            hm = union(rr(cx, 0.60, mw(0.035, 0.015), 0.38, a, 0.01),
                       rot(rr(cx, 0.43, 0.16, 0.06, 0, 0.012), a, cx, 0.60))
            S(cv, hm, agrad('#ffe48a', '#a06a14', 50), bv=0.012, gl=0.7, sh=0.4, grad=0)
        crown(cv, cx, 0.29, 0.24)
        return fin(cv, 'silver', 'silver')
    # the galleried hall of the Museum of Practical Geology, Jermyn Street, 1860s
    cv.fill(vgrad('#d8d0c0', '#a89c88', 0.0, 0.7))
    tex(cv, band(0, 0.7), 6, 0.1)
    cv.add('#fff8e8', rect(0.2, -0.1, 0.8, 0.05) * 0.4)
    gb_map(cv, 0.36, 0.10, 0.64, 0.50)
    for (y, side) in ((0.26, 0), (0.48, 1)):
        for (x0, x1) in ((XMIN - 0.1, 0.26), (0.74, XMAX + 0.1)):
            S(cv, rect(x0, y, x1, y + 0.025), '#5a5e66', bv=0.004, gl=0.4, sh=0.4)
            cases = [(x, y - 0.12, x + 0.09, y - 0.005) for x in np.arange(x0 + 0.02, x1 - 0.08, 0.11)]
            for (a, b, c, d) in cases:
                S(cv, rect(a, b, c, d), '#6a4424', bv=0.003, gl=0.3, sh=0.3, ol=0.4)
                cv.over('#a8c0c8', rect(a + 0.006, b + 0.006, c - 0.006, d - 0.004) * 0.7)
                sparkles(cv, 4, a + 0.01, b + 0.03, c - 0.01, d - 0.01, '#ffffff', 0.002, 0.005, 0.9, 0.4)
            rail = lines([[(x0, y - 0.05), (x1, y - 0.05)]] + [[(x, y - 0.05), (x, y)] for x in np.arange(x0, x1, 0.02)], 0.003)
            S(cv, rail, '#2a2c30', bv=0, sh=0.2, ol=0.3)
    for x in (0.28, 0.72, -0.05, 1.05):
        S(cv, rect(x - 0.008, 0.0, x + 0.008, 0.72), '#4a4e56', bv=0.004, gl=0.5, sh=0.3)
    planks(cv, 0.70, '#7a5a3a', vx=0.5, vy=0.2)
    lec = P(cv, 0.70, 0.78, 0.36, -1, '#2a2a30', 'light', hat='hair', hatc='#5a4a3a', hand=(0.60, 0.32), legc='#26262c', collar='#f2f0ea')
    beard(cv, lec['head'], -1, '#4a3a2e', 1.0)
    for (x, d, c, hair) in ((0.12, 1, '#26242a', '#3a2a1e'), (0.22, 1, '#2e2a26', '#6a4a2a'), (0.82, -1, '#22242a', '#2a1e16'), (0.92, -1, '#2a2a2e', '#8a6a4a'),
                            (-0.05, 1, '#2a262a', '#4a3424'), (1.06, -1, '#262a2e', '#3a2a1a')):
        P(cv, x, 0.86, 0.34, d, c, 'light', hat='hair', hatc=hair, hand=(x + d * 0.08, 0.66), legc='#22222a', collar='#f2f0ea')
    S(cv, rect(0.12, 0.66, 0.90, 0.70), '#7a4a26', bv=0.006, gl=0.4, sh=0.45)
    S(cv, rect(0.14, 0.70, 0.88, 0.84), '#5a3418', bv=0.008, sh=0.3)
    rng = np.random.default_rng(82181)
    for x in np.arange(0.18, 0.86, 0.055):
        if 0.44 < x < 0.58:
            continue
        r = 0.016 + 0.01 * rng.random()
        S(cv, lump(cv, x, 0.655, r, shape_only=True, seed=int(x * 1000)), ('#8a7a6a', '#c8a050', '#5a6a7a', '#a85a4a', '#e8e0d0', '#4a4a4a')[int(rng.integers(0, 6))],
          bv=r * 0.4, gl=0.5, sh=0.3)
    S(cv, rect(0.46, 0.60, 0.56, 0.66), '#8a6a48', bv=0.004, sh=0.3)
    derrick(cv, 0.51, 0.60, 0.10, 0.05, 0.02, col='#3a2a1e', lw=0.003)
    backs(cv, [(x, 0.93, 0.10, ('#1e1e24', '#2a2622', '#22262e')[i % 3], ('#2a1e16', '#5a4030', '#1a1410', '#7a6a5a')[i % 4]) for i, x in enumerate(np.arange(XMIN + 0.08, XMAX, 0.16))])
    return fin(cv, 'silver', 'silver')


@reg()
def hz_nodule_processing_plant():
    cv = Canvas(8219)
    K.sky(cv, 'day', clouds=0.3, horizon=0.5)
    K.sea(cv, '#2a6aa8', 0.50, '#ffffff', 0.5)
    S(cv, poly([(0.30, 0.56), (1.3, 0.54), (1.3, 1.05), (0.20, 1.05)]), vgrad('#c8c4bc', '#8a8680', 0.54, 1.0), bv=0.01, sh=0.3)
    S(cv, rect(0.52, 0.30, 0.94, 0.62), hgrad('#ffffff', '#a8b0b8', 0.52, 0.94), bv=0.012, gl=0.4, sh=0.45, grad=0)
    S(cv, rect(0.60, 0.18, 0.80, 0.32), hgrad('#f4f6f8', '#9aa4ae', 0.6, 0.8), bv=0.01, gl=0.4, sh=0.3, grad=0)
    cyl(cv, 0.84, 0.94, 0.14, 0.32, '#e8ecf0', ol=0.5)
    D(cv, rects([(0.56 + 0.07 * i, 0.40, 0.60 + 0.07 * i, 0.46) for i in range(5)]), '#3a5a7a', ol=0.3)
    D(cv, rect(0.52, 0.52, 0.94, 0.535), '#2a6ab0', ol=0.2)
    belt = poly([(0.04, 0.86), (0.14, 0.92), (0.62, 0.56), (0.56, 0.50)])
    S(cv, lines([[(0.10, 0.90), (0.12, 0.98)], [(0.30, 0.76), (0.32, 0.86)], [(0.48, 0.63), (0.50, 0.72)]], mw(0.016, 0.006)), '#4a4e56', bv=0.003, sh=0.3)
    S(cv, belt, '#8a9098', bv=0.008, gl=0.4, sh=0.4)
    nod = [(0.12 + 0.072 * k, 0.86 - 0.053 * k, 0.032, 0.026) for k in range(7)]
    S(cv, ells(nod), '#121214', bv=0.012, gl=0.6, sh=0.3)
    heap = union(*[ell(0.24 + dx, 0.90 + dy, 0.045, 0.034) for (dx, dy) in ((-0.06, 0.0), (0.0, -0.03), (0.06, 0.0), (0.03, 0.03), (-0.03, 0.03), (0.09, 0.03))])
    S(cv, heap, '#18181a', bv=0.014, gl=0.6, sh=0.45)
    cv.add('#c89a6a', heap * np.clip(noise(cv.rng, 30, 2) - 0.6, 0, 1) * 0.8)
    return fin(cv, 'steel')


@reg()
def hz_mercurian_mass_driver():
    cv = Canvas(8220)
    K.surface(cv, 'mercury', horizon=0.56)
    cv.add('#ffe0a0', np.clip(1 - np.abs(YN - 0.56) / 0.05, 0, 1) * 0.15)
    pts = [(0.06 + 0.88 * t, 0.94 - 0.40 * t) for t in np.linspace(0, 1, 12)]
    rails = lines([[(0.06, 0.96), (0.94, 0.55)], [(0.10, 0.99), (0.96, 0.57)]], mw(0.012, 0.004))
    S(cv, rails, '#5a5e66', bv=0, sh=0.3)
    for i in range(len(pts) - 1, -1, -1):
        x, y = pts[i]
        s = 0.10 - 0.072 * i / 11.0
        rg = ring(x, y - s * 0.4, s * 0.55, s * 0.75, max(mw(0.012, 0.004), s * 0.18))
        S(cv, rg, '#9aa4b4', bv=s * 0.08, gl=0.6, sh=0.3)
        cv.add('#5ac8ff', ring(x, y - s * 0.4, s * 0.48, s * 0.66, max(mw(0.006, 0.002), s * 0.06)) * 0.6)
    pl = (0.88, 0.28)
    tr_ = line([(0.94, 0.52), pl], mw(0.016, 0.006))
    cv.glow(tr_, '#5ac8ff', 0.02, 0.6)
    cv.glow(ell(pl[0], pl[1], 0.02), '#cfeaff', 0.05, 1.0)
    S(cv, ell(pl[0], pl[1], 0.022), '#ffffff', bv=0.006, gl=0.5, sh=0)
    return fin(cv, 'violet')


@reg()
def hz_swarm_feedstock_yard():
    cv = Canvas(8221)
    cv.fill(vgrad('#040204', '#120806'))
    starfield(cv, 80, 0.6, big=1)
    d = np.sqrt((XN - 0.80) ** 2 + (YN - 0.22) ** 2)
    cv.add('#ff9a30', np.clip(1 - d / 1.0, 0, 1) ** 2.2 * 0.85)
    cv.over(rgrad(0.76, 0.18, 0.38, '#fffbe0', '#ffa020'), ell(0.80, 0.22, 0.30))
    pel = bez((-0.02, 0.98), (0.10, 0.70), (0.30, 0.56), 14)
    for i, (x, y) in enumerate(pel[:-1]):
        r = mw(0.012, 0.005)
        cv.glow(ell(x, y, r), '#ffe8b0', 0.012, 0.7)
        cv.add('#fff6e0', ell(x, y, r))
    nc = (0.38, 0.52)
    net = rot(ell(nc[0], nc[1], 0.06, 0.20), 20, nc[0], nc[1])
    mesh = rot(union(lines([[(nc[0] - 0.06, nc[1] + v), (nc[0] + 0.06, nc[1] + v)] for v in np.arange(-0.18, 0.2, 0.04)], mw(0.006, 0.002)),
                     lines([[(nc[0] + u, nc[1] - 0.2), (nc[0] + u, nc[1] + 0.2)] for u in np.arange(-0.05, 0.06, 0.03)], mw(0.006, 0.002))), 20, nc[0], nc[1]) * net
    cv.over('#c8c0b0', net * 0.25)
    S(cv, mesh, '#e8e0d0', bv=0, sh=0, ol=0.3)
    S(cv, rot(ring(nc[0], nc[1], 0.06, 0.20, mw(0.016, 0.006)), 20, nc[0], nc[1]), '#c8a040', bv=0.004, gl=0.6, sh=0.3)
    hub = (0.62, 0.62)
    legs = lines([[hub, (0.44, 0.38)], [hub, (0.46, 0.70)], [hub, (0.80, 0.86)], [hub, (0.86, 0.56)], [hub, (0.70, 0.90)]], mw(0.016, 0.006))
    S(cv, legs, '#8a8c90', bv=0.003, gl=0.5, sh=0.3)
    for p in ((0.80, 0.86), (0.86, 0.56), (0.70, 0.90)):
        S(cv, rect(p[0] - 0.03, p[1] - 0.02, p[0] + 0.03, p[1] + 0.02), '#d8a840', bv=0.006, gl=0.6, sh=0.3)
    S(cv, union(ell(hub[0], hub[1], 0.08, 0.06), rect(hub[0] - 0.08, hub[1], hub[0] + 0.08, hub[1] + 0.05), ell(hub[0], hub[1] + 0.05, 0.08, 0.06)),
      hgrad('#e8e2d6', '#5a5650', hub[0] - 0.08, hub[0] + 0.08), bv=0.02, gl=0.5, sh=0.4, grad=0)
    cv.add('#ffcf80', ells([(hub[0] - 0.04 + 0.04 * k, hub[1] + 0.03, 0.008, 0.008) for k in range(3)]) * 0.9)
    return fin(cv, 'violet')


# ============================================================== CV - the Wing (flight)
def maple_m(cx, cy, s, ang=0.0):
    pts = [(0, -0.5), (0.08, -0.3), (0.2, -0.36), (0.16, -0.12), (0.36, -0.2), (0.3, -0.06), (0.44, 0.0), (0.2, 0.14), (0.24, 0.24), (0.04, 0.2),
           (0.04, 0.42), (-0.04, 0.42), (-0.04, 0.2), (-0.24, 0.24), (-0.2, 0.14), (-0.44, 0.0), (-0.3, -0.06), (-0.36, -0.2), (-0.16, -0.12),
           (-0.2, -0.36), (-0.08, -0.3)]
    return poly([rp((cx + u * s, cy + v * s), (cx, cy), ang) for (u, v) in pts])


def biplane_front(cv, cx, cy, s, col='#b8c0ca'):
    """Four-engined biplane airliner (the Croydon type) seen from the front; (cx, cy) = middle of the lower wing."""
    ol, ow = 0.55, mw(0.008, 0.004)
    S(cv, rect(cx - s * 0.22, cy - s * 0.47, cx + s * 0.22, cy - s * 0.44), darken(col, 0.2), bv=0.002, gl=0.3, sh=0.1, ol=ol, ow=ow)
    S(cv, rects([(cx + u * s - s * 0.014, cy - s * 0.57, cx + u * s + s * 0.014, cy - s * 0.44) for u in (-0.20, 0.0, 0.20)]), darken(col, 0.1), bv=0.002, gl=0.3, sh=0.1, ol=ol, ow=ow)
    for u in (-0.22, 0.22):
        S(cv, lines([[(cx + u * s, cy + s * 0.04), (cx + u * s - s * 0.03, cy + s * 0.22)], [(cx + u * s, cy + s * 0.04), (cx + u * s + s * 0.03, cy + s * 0.22)]], max(0.002, s * 0.014)),
          '#3a3e46', bv=0, sh=0.2, ol=0.4, ow=ow)
        S(cv, ells([(cx + u * s - s * 0.04, cy + s * 0.25, s * 0.03, s * 0.055), (cx + u * s + s * 0.04, cy + s * 0.25, s * 0.03, s * 0.055)]), '#16161a', bv=s * 0.01, gl=0.4, sh=0.35, ol=ol, ow=ow)
    S(cv, rrect(cx - s * 0.50, cy - s * 0.02, cx + s * 0.50, cy + s * 0.05, s * 0.02), vgrad(lighten(col, 0.25), darken(col, 0.3), cy - s * 0.02, cy + s * 0.05),
      bv=s * 0.012, gl=0.5, sh=0.35, ol=ol, ow=ow, grad=0)
    fus = rrect(cx - s * 0.10, cy - s * 0.30, cx + s * 0.10, cy + s * 0.12, s * 0.09)
    S(cv, fus, hgrad(lighten(col, 0.35), darken(col, 0.3), cx - s * 0.1, cx + s * 0.1), bv=s * 0.04, gl=0.6, sh=0.3, ol=ol, ow=ow, grad=0)
    D(cv, rrect(cx - s * 0.07, cy - s * 0.25, cx + s * 0.07, cy - s * 0.19, s * 0.02), '#1e2a36', ol=0.4)
    cv.add('#ffffff', rrect(cx - s * 0.06, cy - s * 0.245, cx - s * 0.02, cy - s * 0.215, s * 0.01) * 0.35)
    st = [[(cx + u * s, cy - s * 0.34), (cx + u * s, cy - s * 0.01)] for u in (-0.46, -0.30, 0.30, 0.46)]
    st += [[(cx - s * 0.46, cy - s * 0.34), (cx - s * 0.30, cy - s * 0.01)], [(cx + s * 0.46, cy - s * 0.34), (cx + s * 0.30, cy - s * 0.01)],
           [(cx - s * 0.10, cy - s * 0.30), (cx - s * 0.16, cy - s * 0.34)], [(cx + s * 0.10, cy - s * 0.30), (cx + s * 0.16, cy - s * 0.34)]]
    S(cv, lines(st, max(0.002, s * 0.011)), '#4a4e56', bv=0, sh=0.25, ol=0.4, ow=ow)
    S(cv, rrect(cx - s * 0.64, cy - s * 0.41, cx + s * 0.64, cy - s * 0.33, s * 0.025), vgrad(lighten(col, 0.3), darken(col, 0.3), cy - s * 0.41, cy - s * 0.33),
      bv=s * 0.014, gl=0.5, sh=0.4, ol=ol, ow=ow, grad=0)
    for (u, v) in ((-0.21, -0.28), (0.21, -0.28), (-0.38, 0.0), (0.38, 0.0)):
        ex, ey = cx + u * s, cy + v * s
        cv.over('#eef2f6', ell(ex, ey, s * 0.12) * 0.22)
        cv.add('#ffffff', ring(ex, ey, s * 0.12, s * 0.12, max(0.002, s * 0.006)) * 0.25)
        S(cv, ell(ex, ey, s * 0.058), hgrad('#9aa2ac', '#3a3e46', ex - s * 0.06, ex + s * 0.06), bv=s * 0.02, gl=0.6, sh=0.25, ol=ol, ow=ow, grad=0)
        D(cv, ell(ex, ey, s * 0.024), '#1e2024', ol=0.3)


def c54(cv, x, y, s, d=-1, col='#b8c0ca', gear=True, haze=0.0):
    """Four-engined transport seen from below and the side as it passes overhead, nose toward d."""
    f = lambda u: x + d * u * s
    ol = 0.5
    far = poly([(f(0.10), y - s * 0.02), (f(-0.10), y - s * 0.02), (f(-0.20), y - s * 0.40), (f(-0.08), y - s * 0.40)])
    S(cv, far, darken(col, 0.18), bv=s * 0.012, gl=0.4, sh=0.15, ol=ol, ow=0.004)
    for t in (0.35, 0.75):
        u0, v0 = 0.04 - 0.14 * t, -0.40 * t
        S(cv, rr(f(u0 + 0.06), y + s * v0, s * 0.16, s * 0.05, 0, s * 0.02), darken(col, 0.25), bv=s * 0.01, gl=0.4, sh=0.1, ol=ol, ow=0.003)
        cv.add('#ffffff', ell(f(u0 + 0.15), y + s * v0, s * 0.01, s * 0.07) * 0.3)
    fus = spoly([(f(0.66), y), (f(0.58), y - s * 0.07), (f(0.3), y - s * 0.09), (f(-0.5), y - s * 0.08), (f(-0.78), y - s * 0.05), (f(-0.8), y - s * 0.02),
                 (f(-0.5), y + s * 0.05), (f(0.3), y + s * 0.07), (f(0.58), y + s * 0.05)])
    S(cv, fus, vgrad(lighten(col, 0.2), darken(col, 0.35), y - s * 0.09, y + s * 0.07), bv=s * 0.04, gl=0.6, sh=0.2, ol=ol, ow=0.004, grad=0)
    D(cv, poly([(f(0.58), y - s * 0.06), (f(0.50), y - s * 0.085), (f(0.44), y - s * 0.08), (f(0.46), y - s * 0.05)]), '#1e2a36', ol=0.3)
    D(cv, rects([(min(f(u), f(u + 0.035)), y - s * 0.05, max(f(u), f(u + 0.035)), y - s * 0.02) for u in np.arange(-0.4, 0.3, 0.07)]), '#3a4450', ol=0.2)
    S(cv, poly([(f(-0.62), y - s * 0.07), (f(-0.74), y - s * 0.34), (f(-0.82), y - s * 0.34), (f(-0.80), y - s * 0.04)]), darken(col, 0.05), bv=s * 0.012, gl=0.4, sh=0.2, ol=ol, ow=0.004)
    S(cv, poly([(f(-0.62), y + s * 0.01), (f(-0.86), y + s * 0.0), (f(-0.80), y + s * 0.12), (f(-0.68), y + s * 0.10)]), darken(col, 0.1), bv=s * 0.01, gl=0.4, sh=0.2, ol=ol, ow=0.004)
    near = poly([(f(0.14), y + s * 0.04), (f(-0.14), y + s * 0.04), (f(-0.26), y + s * 0.62), (f(-0.08), y + s * 0.62)])
    S(cv, near, vgrad(col, darken(col, 0.3), y, y + s * 0.62), bv=s * 0.015, gl=0.5, sh=0.25, ol=ol, ow=0.004, grad=0)
    for t in (0.30, 0.66):
        u0, v0 = 0.06 - 0.16 * t, 0.04 + 0.58 * t
        S(cv, rr(f(u0 + 0.07), y + s * v0, s * 0.20, s * 0.075, 0, s * 0.03), col, bv=s * 0.02, gl=0.6, sh=0.2, ol=ol, ow=0.004)
        cv.over('#e8ecf0', ell(f(u0 + 0.18), y + s * v0, s * 0.012, s * 0.11) * 0.45)
        if gear and t < 0.5:
            S(cv, line([(f(u0 + 0.02), y + s * (v0 + 0.03)), (f(u0 + 0.0), y + s * (v0 + 0.22))], max(0.002, s * 0.015)), '#3a3e46', bv=0, sh=0.1, ol=0.3, ow=0.003)
            S(cv, ell(f(u0 + 0.0), y + s * (v0 + 0.25), s * 0.045, s * 0.05), '#16161a', bv=s * 0.01, gl=0.4, sh=0.1, ol=ol, ow=0.003)
    if gear:
        S(cv, line([(f(0.48), y + s * 0.05), (f(0.48), y + s * 0.20)], max(0.002, s * 0.012)), '#3a3e46', bv=0, sh=0.1, ol=0.3, ow=0.003)
        S(cv, ell(f(0.48), y + s * 0.22, s * 0.035, s * 0.04), '#16161a', bv=s * 0.01, gl=0.4, sh=0.1, ol=ol, ow=0.003)
    if haze:
        cv.over('#b8c0c8', union(far, fus, near) * haze)


def bat_glider(cv, cx, cy, s, man_=True, skin='#e2b48e'):
    """Lilienthal's standard glider seen from the front and below: two ribbed bat-like wings, the pilot hanging under them."""
    ribs, wings = [], []
    for sg in (-1, 1):
        lead = [(cx + sg * s * 0.04, cy - s * 0.02), (cx + sg * s * 0.25, cy - s * 0.10), (cx + sg * s * 0.46, cy - s * 0.10), (cx + sg * s * 0.62, cy - s * 0.04)]
        tips = [(cx + sg * s * 0.62, cy - s * 0.04), (cx + sg * s * 0.50, cy + s * 0.06), (cx + sg * s * 0.40, cy + s * 0.05), (cx + sg * s * 0.30, cy + s * 0.12),
                (cx + sg * s * 0.20, cy + s * 0.11), (cx + sg * s * 0.10, cy + s * 0.16), (cx + sg * s * 0.04, cy + s * 0.12)]
        wings.append(poly(cr(lead, 4) + tips))
        for (tx, ty) in tips[1::2]:
            ribs.append([(cx + sg * s * 0.04, cy), (tx, ty)])
    wm = union(*wings)
    S(cv, wm, vgrad('#ffffff', '#c8c4b8', cy - s * 0.1, cy + s * 0.16), bv=s * 0.03, gl=0.4, sh=0.35, ol=0.55, ow=mw(0.01, 0.004), grad=0)
    cv.mul(lines(ribs, mw(0.008, max(0.002, s * 0.008))) * wm, 0.35)
    if man_:
        hy = cy + s * 0.06
        S(cv, lines([[(cx - s * 0.05, cy + s * 0.02), (cx - s * 0.03, hy + s * 0.08)], [(cx + s * 0.05, cy + s * 0.02), (cx + s * 0.03, hy + s * 0.08)]], max(0.003, s * 0.025)),
          '#f2eee4', bv=0, sh=0.2, ol=0.5, ow=0.004)
        S(cv, rr(cx, hy + s * 0.12, s * 0.07, s * 0.10, 0, s * 0.02), '#f2eee4', bv=s * 0.02, gl=0.3, sh=0.2, ol=0.5, ow=0.004)
        S(cv, lines([[(cx - s * 0.02, hy + s * 0.16), (cx - s * 0.05, hy + s * 0.25), (cx - s * 0.02, hy + s * 0.33)],
                     [(cx + s * 0.02, hy + s * 0.16), (cx + s * 0.06, hy + s * 0.24), (cx + s * 0.08, hy + s * 0.31)]], max(0.003, s * 0.028)), '#3a3430', bv=0, sh=0.2, ol=0.5, ow=0.004)
        S(cv, ell(cx, hy + s * 0.035, s * 0.032), skin, bv=s * 0.01, gl=0.3, sh=0.1, ol=0.5, ow=0.004)
        cv.over('#4a3424', ell(cx, hy + s * 0.055, s * 0.025, s * 0.016) * 0.85)


def lecture_wall(cv, top, bot, base_col, pat_col, kind='damask'):
    cv.over(vgrad(lighten(base_col, 0.08), darken(base_col, 0.2), top, bot), band(top, bot))
    if kind == 'damask':
        pat = np.clip(np.sin(XN * 70) * np.sin(YN * 45 + np.sin(XN * 35) * 1.5), 0, 1) ** 3
        cv.add(pat_col, blur(pat.astype(np.float32), 0.002) * band(top, bot) * 0.25)
    else:
        st = (np.sin(XN * 90) > 0.6).astype(np.float32)
        cv.add(pat_col, blur(st, 0.002) * band(top, bot) * 0.18)


@reg()
def hz_tech_kites():
    cv = Canvas(8301)
    K.parchment(cv, '#86b8e0')
    cv.add('#ffffff', rmask(0.6, 0.3, 0.6) ** 2 * 0.25)
    T, L_, R_, B = (0.60, 0.07), (0.33, 0.29), (0.84, 0.33), (0.55, 0.70)
    cx, cy = 0.585, 0.31
    S(cv, sline([(cx, cy + 0.02), (0.40, 0.58), (0.20, 0.82), (0.06, 1.04)], mw(0.012, 0.004)), '#3a3028', bv=0, sh=0.25, ol=0.3)
    tail = cr([(0.55, 0.70), (0.64, 0.78), (0.58, 0.86), (0.70, 0.94), (0.76, 1.04)], 8)
    S(cv, line(tail, mw(0.016, 0.006)), '#f0c030', bv=0.003, gl=0.4, sh=0.25)
    for i, (x, y) in enumerate(tail[4::7]):
        bw = union(poly([(x, y), (x - 0.04, y - 0.025), (x - 0.04, y + 0.025)]), poly([(x, y), (x + 0.04, y - 0.025), (x + 0.04, y + 0.025)]))
        S(cv, bw, ('#e8302a', '#f0c030')[i % 2], bv=0.008, gl=0.4, sh=0.3)
    kite = poly([T, R_, B, L_])
    S(cv, kite, agrad('#ff6a4a', '#a8141a', 50), bv=0.015, gl=0.35, sh=0.5, grad=0)
    cv.mul(poly([T, R_, (cx, cy)]) * 0.18 + poly([L_, B, (cx, cy)]) * 0.1, 1.0)
    S(cv, union(line([T, B], mw(0.022, 0.008)), line([L_, R_], mw(0.022, 0.008))), '#e0b860', bv=0.006, gl=0.6, sh=0.15)
    cv.mul(ells([(T[0] + (B[0] - T[0]) * t, T[1] + (B[1] - T[1]) * t, 0.012, 0.004) for t in (0.25, 0.5, 0.75)]), 0.4)
    return fin(cv, 'azure')


@reg()
def hz_tech_aerodynamics():
    cv = Canvas(8302)
    K.parchment(cv, '#3a5a7c')
    yc, xl, c = 0.58, 0.16, 0.70
    up, lo = [], []
    for i in range(41):
        u = (1 - math.cos(math.pi * i / 40.0)) / 2
        yt = 5 * 0.15 * (0.2969 * math.sqrt(u) - 0.1260 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1015 * u ** 4) * c
        cm = 0.06 * c * math.sin(math.pi * u) * (1.1 - 0.2 * u)
        up.append(rp((xl + c * u, yc - cm - yt), (0.5, yc), 7))
        lo.append(rp((xl + c * u, yc - cm + yt * 0.7), (0.5, yc), 7))
    foil = poly(up + lo[::-1])
    segs = []
    for (y0, B, W) in ((0.20, 0.05, 0.03), (0.30, 0.07, 0.04), (0.39, 0.09, 0.05), (0.72, -0.03, 0.05), (0.81, -0.02, 0.04), (0.90, -0.01, 0.03)):
        pts = []
        for x in np.linspace(0.02, 0.98, 50):
            g = math.exp(-((x - 0.42) / 0.22) ** 2)
            sgm = 1.0 / (1.0 + math.exp(-(x - 0.80) / 0.05))
            pts.append((x, y0 - B * g + W * sgm))
        segs.append(pts)
    lm = lines(segs, mw(0.012, 0.004))
    cv.glow(lm, '#ffffff', 0.008, 0.3)
    cv.add('#f4f8ff', lm * 0.85)
    S(cv, foil, vgrad('#e8eef6', '#6a84a4', 0.48, 0.66), bv=0.025, gl=0.7, sh=0.5, grad=0)
    cv.add('#ffffff', blur(line(up[3:22], 0.01), 0.004) * 0.6)
    ar = union(line([(0.50, 0.42), (0.50, 0.17)], mw(0.035, 0.013)), poly([(0.50, 0.09), (0.555, 0.19), (0.445, 0.19)]))
    S(cv, ar, '#e0302a', bv=0.01, gl=0.4, sh=0.4)
    return fin(cv, 'azure')


@reg()
def hz_tech_airlines():
    cv = Canvas(8303)
    field(cv, '#2a3e6a', '#0a1228', cy=0.4)
    cv.add('#8aa8d8', rmask(0.5, 0.35, 0.6) ** 2 * 0.2)
    x, y, s, d = 0.47, 0.44, 0.54, -1
    f = lambda u: x + d * u * s
    far = poly([(f(0.12), y - s * 0.02), (f(-0.10), y - s * 0.02), (f(-0.18), y - s * 0.30), (f(-0.06), y - s * 0.30)])
    S(cv, far, '#9aa4b0', bv=0.008, gl=0.4, sh=0.2)
    S(cv, rr(f(0.08), y - s * 0.12, s * 0.16, s * 0.07, 0, s * 0.03), '#8a94a0', bv=0.01, gl=0.5, sh=0.2)
    cv.add('#ffffff', ell(f(0.17), y - s * 0.12, s * 0.012, s * 0.09) * 0.4)
    fus = spoly([(f(0.62), y + s * 0.01), (f(0.55), y - s * 0.07), (f(0.3), y - s * 0.09), (f(-0.5), y - s * 0.07), (f(-0.74), y - s * 0.04),
                 (f(-0.76), y - s * 0.01), (f(-0.5), y + s * 0.05), (f(0.3), y + s * 0.08), (f(0.56), y + s * 0.06)])
    S(cv, fus, vgrad('#f4f6f8', '#7a8490', y - s * 0.09, y + s * 0.08), bv=0.02, gl=0.7, sh=0.4, grad=0)
    D(cv, rect(min(f(0.55), f(-0.74)), y - s * 0.005, max(f(0.55), f(-0.74)), y + s * 0.012) * fus, '#1c2c5a', ol=0)
    D(cv, poly([(f(0.56), y - s * 0.06), (f(0.48), y - s * 0.085), (f(0.42), y - s * 0.08), (f(0.44), y - s * 0.045)]), '#1e2a36', ol=0.3)
    D(cv, rects([(min(f(u), f(u + 0.035)), y - s * 0.055, max(f(u), f(u + 0.035)), y - s * 0.025) for u in np.arange(-0.36, 0.3, 0.075)]), '#2a3a50', ol=0.2)
    S(cv, poly([(f(-0.58), y - s * 0.06), (f(-0.70), y - s * 0.30), (f(-0.78), y - s * 0.30), (f(-0.76), y - s * 0.03)]), '#d8dee6', bv=0.01, gl=0.5, sh=0.2)
    D(cv, rect(min(f(-0.66), f(-0.78)), y - s * 0.22, max(f(-0.66), f(-0.78)), y - s * 0.18), '#c0302a', ol=0.2)
    door = rect(min(f(-0.30), f(-0.38)), y - s * 0.06, max(f(-0.30), f(-0.38)), y + s * 0.05)
    D(cv, door, '#141820', ol=0.4)
    sk = spoly([(f(-0.33), y + s * 0.0), (f(-0.39), y + s * 0.06), (f(-0.40), y + s * 0.15), (f(-0.33), y + s * 0.19), (f(-0.27), y + s * 0.14), (f(-0.28), y + s * 0.05)])
    S(cv, sk, '#e8e2d2', bv=0.015, gl=0.2, sh=0.4)
    D(cv, rect(min(f(-0.42), f(-0.24)), y + s * 0.09, max(f(-0.42), f(-0.24)), y + s * 0.115) * sk, '#c8302a', ol=0)
    near = poly([(f(0.16), y + s * 0.05), (f(-0.12), y + s * 0.05), (f(-0.24), y + s * 0.62), (f(-0.08), y + s * 0.62)])
    S(cv, near, vgrad('#e8ecf0', '#8a94a0', y, y + s * 0.6), bv=0.012, gl=0.6, sh=0.35, grad=0)
    S(cv, rr(f(0.11), y + s * 0.20, s * 0.22, s * 0.09, 0, s * 0.035), '#c8ced6', bv=0.015, gl=0.7, sh=0.3)
    cv.over('#e8ecf0', ell(f(0.23), y + s * 0.20, s * 0.016, s * 0.15) * 0.5)
    D(cv, ell(f(0.225), y + s * 0.20, s * 0.016, s * 0.022), '#3a3e46', ol=0.3)
    return fin(cv, 'azure')


@reg()
def hz_tech_air_traffic_control():
    cv = Canvas(8304)
    field(cv, '#2a3a3a', '#0a1010', cy=0.4)
    cx, cy, r = 0.5, 0.5, 0.36
    S(cv, ell(cx, cy, r + 0.05), agrad('#ffffff', '#7a8288', 50), bv=0.03, gl=0.7, sh=0.5, grad=0)
    scr = ell(cx, cy, r)
    cv.over(rgrad(cx, cy, r, '#0e3a1a', '#031208'), scr)
    cv.over('#2a8a4a', union(*[ring(cx, cy, r * f, r * f, mw(0.008, 0.003)) for f in (0.33, 0.66)], line([(cx - r, cy), (cx + r, cy)], mw(0.006, 0.002)),
                             line([(cx, cy - r), (cx, cy + r)], mw(0.006, 0.002))) * scr * 0.6)
    a0 = math.radians(-50)
    ang = np.arctan2(YN - cy, XN - cx)
    dang = (a0 - ang) % (2 * math.pi)
    wedge = np.clip(1 - dang / 1.6, 0, 1) ** 2 * scr
    cv.add('#3aff6a', wedge * 0.45)
    sw = line([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0))], mw(0.016, 0.006))
    cv.glow(sw, '#7aff9a', 0.02, 0.9)
    cv.add('#d8ffe0', sw * scr)
    for (bx, by, tx, ty) in ((0.36, 0.34, 0.31, 0.37), (0.64, 0.66, 0.70, 0.66), (0.40, 0.70, 0.36, 0.74)):
        cv.add('#5aff7a', line([(bx, by), (tx, ty)], mw(0.012, 0.004)) * 0.5)
        cv.glow(ell(bx, by, 0.018), '#7aff9a', 0.02, 0.9)
        cv.add('#e8ffe8', ell(bx, by, 0.016))
    cv.add('#ffffff', blur(arc(cx, cy, r * 0.85, r * 0.85, 200, 250, 0.02), 0.01) * 0.35)
    return fin(cv, 'azure')


@reg()
def hz_tech_reusable_launchers():
    cv = Canvas(8305)
    field(cv, '#4a6a9a', '#141e38', cy=0.35)
    cx = 0.5
    K.puff(cv, cx - 0.18, 0.86, 0.10, n=4, col='#f0ece4', drift=(-0.06, -0.01), a=0.9)
    K.puff(cv, cx + 0.18, 0.86, 0.10, n=4, col='#f0ece4', drift=(0.06, -0.01), a=0.9)
    cv.glow(ell(cx, 0.80, 0.08, 0.05), '#ff8a2a', 0.06, 0.9)
    K.flame(cv, cx, 0.86, 0.12)
    S(cv, poly([(cx - 0.04, 0.72), (cx + 0.04, 0.72), (cx + 0.055, 0.78), (cx - 0.055, 0.78)]), '#3a3a3e', bv=0.006, gl=0.5, sh=0.3)
    legs = lines([[(cx - 0.06, 0.62), (cx - 0.20, 0.84)], [(cx + 0.06, 0.62), (cx + 0.20, 0.84)], [(cx - 0.02, 0.64), (cx - 0.08, 0.86)], [(cx + 0.02, 0.64), (cx + 0.08, 0.86)]], mw(0.024, 0.009))
    S(cv, legs, '#2a2a2e', bv=0.005, gl=0.5, sh=0.4)
    S(cv, rect(cx - 0.075, 0.18, cx + 0.075, 0.73), hgrad('#ffffff', '#a8b0b8', cx - 0.075, cx + 0.075), bv=0.02, gl=0.6, sh=0.45, grad=0)
    D(cv, rect(cx - 0.075, 0.16, cx + 0.075, 0.24), '#1c1c20', ol=0.4, bv=0.006, gl=0.5)
    cv.mul(rect(cx - 0.075, 0.60, cx + 0.075, 0.73) * np.clip(noise(cv.rng, 20, 2) - 0.4, 0, 1), 0.6)
    for sg in (-1, 1):
        S(cv, rect(min(cx + sg * 0.075, cx + sg * 0.12), 0.19, max(cx + sg * 0.075, cx + sg * 0.12), 0.23), '#3a3a40', bv=0.004, gl=0.5, sh=0.3)
    S(cv, union(arc(cx, 0.26, 0.30, 0.17, 200, 345, mw(0.03, 0.011)), poly([(0.18, 0.30), (0.25, 0.20), (0.15, 0.21)])), '#ffffff', bv=0.008, gl=0.4, sh=0.4)
    return fin(cv, 'azure')


@reg()
def hz_tech_in_space_assembly():
    cv = Canvas(8306)
    cv.fill(vgrad('#020308', '#0a0c1a'))
    starfield(cv, 150, 0.9, big=2)
    tm = truss_m((-0.05, 0.70), (0.50, 0.46), 0.12, n=7, lw=mw(0.016, 0.006))
    S(cv, tm, '#e8c060', bv=0.004, gl=0.6, sh=0.3)
    seg = poly([(0.52, 0.36), (0.66, 0.30), (0.72, 0.43), (0.58, 0.49)])
    sgm = union(np.clip(seg - poly([(0.545, 0.375), (0.645, 0.33), (0.695, 0.425), (0.585, 0.465)]), 0, 1),
                lines([[(0.52, 0.36), (0.72, 0.43)], [(0.66, 0.30), (0.58, 0.49)]], mw(0.014, 0.005)))
    S(cv, sgm, '#f0f2f4', bv=0.005, gl=0.6, sh=0.35)
    robot_arm(cv, [(1.02, 0.10), (0.84, 0.16), (0.70, 0.30)], mw(0.06, 0.035), lit='#ffd060')
    robot_arm(cv, [(1.02, 0.92), (0.84, 0.80), (0.68, 0.48)], mw(0.06, 0.035), lit='#ffd060')
    glint(cv, 0.52, 0.42, 0.10, '#fff4c0', 1.0)
    cv.glow(ell(0.52, 0.42, 0.02), '#ffd060', 0.03, 1.0)
    return fin(cv, 'azure')


@reg()
def hz_tech_cycler_orbits():
    cv = Canvas(8307)
    cv.fill(vgrad('#020308', '#080a18'))
    starfield(cv, 120, 0.8, big=2)
    cx, cy, re, rm = 0.48, 0.52, 0.17, 0.33
    cv.add('#4a8ae8', ring(cx, cy, re, re, mw(0.012, 0.004)) * 0.75)
    cv.add('#e86a4a', ring(cx, cy, rm, rm, mw(0.012, 0.004)) * 0.75)
    a = (re + rm) / 2
    c = a - re
    b = math.sqrt(a * a - c * c)
    th = math.radians(-35)
    ex, ey = cx + c * math.cos(th), cy + c * math.sin(th)
    dots = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        px, py = rp((ex + a * math.cos(t), ey + b * math.sin(t)), (ex, ey), math.degrees(th))
        dots.append((px, py, mw(0.011, 0.004), mw(0.011, 0.004)))
    cv.add('#ffffff', ells(dots) * 0.9)
    sunstar(cv, cx, cy, mw(0.03, 0.02), '#fff6d0', '#ffc040', spikes=0, halo=3.0)
    S(cv, ell(cx, cy, 0.045), rgrad(cx - 0.01, cy - 0.01, 0.06, '#fffbe0', '#f0a020'), bv=0.01, gl=0.5, sh=0, grad=0)
    pe = (cx - re * math.cos(th), cy - re * math.sin(th))
    ap = (cx + rm * math.cos(th), cy + rm * math.sin(th))
    S(cv, ell(pe[0], pe[1], 0.035), '#4a8ae8', bv=0.01, gl=0.6, sh=0.2)
    S(cv, ell(ap[0], ap[1], 0.032), '#e05a3a', bv=0.01, gl=0.6, sh=0.2)
    t = 2.1
    sx, sy = rp((ex + a * math.cos(t), ey + b * math.sin(t)), (ex, ey), math.degrees(th))
    S(cv, rot(poly([(sx + 0.04, sy), (sx - 0.025, sy - 0.022), (sx - 0.012, sy), (sx - 0.025, sy + 0.022)]), 75, sx, sy), '#ffffff', bv=0.004, gl=0.5, sh=0.3)
    return fin(cv, 'azure')


@reg()
def hz_kite_makers_workshop():
    cv = Canvas(8308)
    cv.fill(vgrad('#e2c494', '#a88458', 0.0, 0.62))
    tex(cv, band(0, 0.62), 7, 0.15)
    for (x, y, c, s) in ((0.20, 0.10, '#d8302a', 0.12), (0.50, 0.06, '#f0c030', 0.13), (0.80, 0.11, '#2a8a6a', 0.12)):
        km = poly([(x, y - s * 0.2), (x + s * 0.55, y + s * 0.25), (x, y + s * 1.3), (x - s * 0.55, y + s * 0.25)])
        tl = sline([(x, y + s * 1.3), (x + 0.03, y + s * 1.6), (x - 0.02, y + s * 1.9), (x + 0.02, y + s * 2.2)], mw(0.01, 0.004))
        S(cv, tl, '#6a4a2a', bv=0, sh=0.2, ol=0.3)
        S(cv, km, agrad(lighten(c, 0.2), darken(c, 0.3), 50), bv=0.01, gl=0.3, sh=0.45, grad=0)
        S(cv, lines([[(x, y - s * 0.2), (x, y + s * 1.3)], [(x - s * 0.55, y + s * 0.25), (x + s * 0.55, y + s * 0.25)]], mw(0.01, 0.004)), '#e8c878', bv=0, sh=0, ol=0.3)
    S(cv, rect(-0.3, 0.60, 1.3, 0.66), '#8a5a30', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(-0.3, 0.66, 1.3, 1.05), vgrad('#a06a3a', '#5a3418', 0.66, 1.0), bv=0.01, sh=0.3)
    kx, ky = 0.50, 0.80
    half = poly([(kx, ky - 0.14), (kx - 0.24, ky - 0.02), (kx, ky + 0.12)])
    S(cv, half, '#d8302a', bv=0.01, gl=0.3, sh=0.35)
    S(cv, lines([[(kx, ky - 0.14), (kx, ky + 0.12)], [(kx - 0.24, ky - 0.02), (kx + 0.24, ky - 0.02)], [(kx, ky - 0.14), (kx + 0.24, ky - 0.02)], [(kx + 0.24, ky - 0.02), (kx, ky + 0.12)]],
                mw(0.016, 0.006)), '#d8b060', bv=0.004, gl=0.5, sh=0.3)
    S(cv, lines([[(0.06, 0.70 + 0.012 * k), (0.30, 0.66 + 0.012 * k)] for k in range(5)], mw(0.014, 0.005)), '#c8a050', bv=0.003, gl=0.5, sh=0.3)
    S(cv, rect(0.15, 0.66, 0.19, 0.74), '#a83a2a', bv=0.004, sh=0.2)
    cyl(cv, 0.78, 0.90, 0.70, 0.80, '#7a6a5a', k=0.35)
    S(cv, line([(0.86, 0.70), (0.92, 0.60)], mw(0.016, 0.006)), '#c8a050', bv=0.004, gl=0.4, sh=0.3)
    S(cv, union(ell(0.86, 0.92, 0.06, 0.035), rect(0.80, 0.86, 0.92, 0.92), ell(0.86, 0.86, 0.06, 0.035)), '#e8dcc0', bv=0.012, gl=0.4, sh=0.4)
    D(cv, ell(0.86, 0.86, 0.02, 0.012), '#5a3a22', ol=0.3)
    return fin(cv, 'bronze')


@reg()
def hz_wind_tunnel():
    cv = Canvas(8309)
    K.interior(cv, '#2a241e', '#7a6a58', 0.5, 0.4)
    S(cv, rect(-0.3, 0.80, 1.3, 1.05), '#4a3a2a', bv=0.006, sh=0.2)
    y0, y1 = 0.32, 0.64
    tube = union(poly([(0.03, y0 - 0.05), (0.14, y0), (0.14, y1), (0.03, y1 + 0.05)]), rect(0.14, y0, 0.74, y1))
    S(cv, tube, vgrad('#b8844a', '#5a3418', y0, y1), bv=0.02, gl=0.4, sh=0.5, grad=0)
    cv.mul(lines([[(x, y0), (x, y1)] for x in np.arange(0.18, 0.74, 0.04)], mw(0.006, 0.002)) * tube, 0.2)
    for x in (0.14, 0.34, 0.56, 0.74):
        D(cv, rect(x - 0.012, y0 - 0.01, x + 0.012, y1 + 0.01), '#4a4e56', ol=0.4, bv=0.004, gl=0.5)
    win = rect(0.36, y0 + 0.03, 0.54, y1 - 0.03)
    cv.over('#e8e2d6', win)
    fl = lines([[(0.36, y), (0.54, y + (0.02 if y > 0.48 else -0.02) * math.exp(-((y - 0.48) / 0.06) ** 2))] for y in np.arange(0.38, 0.60, 0.03)], mw(0.008, 0.003))
    cv.over('#6a8aaa', fl * win * 0.8)
    S(cv, rect(0.445, 0.50, 0.452, 0.60), '#2a2a2e', bv=0, sh=0.2, ol=0.3)
    S(cv, rot(ellp(0.45, 0.49, 0.05, 0.012), 6, 0.45, 0.49), '#f4f4f0', bv=0.006, gl=0.6, sh=0.3)
    D(cv, np.clip(win - rect(0.37, y0 + 0.04, 0.53, y1 - 0.04), 0, 1), '#4a4e56', ol=0.4)
    S(cv, rect(0.74, 0.22, 0.98, 0.74), vgrad('#8a6a48', '#4a3020', 0.22, 0.74), bv=0.015, gl=0.3, sh=0.5, grad=0)
    fc = (0.86, 0.48)
    D(cv, ell(fc[0], fc[1], 0.15, 0.20), '#1c1a18', ol=0.5)
    bl = Z()
    for a in (20, 110, 200, 290):
        bl = union(bl, ellp(fc[0] + 0.07 * math.cos(math.radians(a)), fc[1] + 0.09 * math.sin(math.radians(a)), 0.075, 0.03, ang=a))
    S(cv, bl, '#c8ccd2', bv=0.01, gl=0.6, sh=0.3)
    S(cv, ell(fc[0], fc[1], 0.03), '#3a3a3e', bv=0.008, gl=0.6, sh=0.2)
    S(cv, lines([[(0.20, y1), (0.18, 0.82)], [(0.68, y1), (0.70, 0.82)]], mw(0.03, 0.012)), '#5a3a22', bv=0.006, sh=0.3)
    return fin(cv, 'bronze')


@reg()
def hz_gliding_club():
    cv = Canvas(8310)
    K.sky(cv, 'day', clouds=0.45, horizon=0.9)
    hill = poly([(-0.3, 0.92), (0.2, 0.80), (0.55, 0.66), (0.80, 0.64), (1.3, 0.72), (1.3, 1.05), (-0.3, 1.05)])
    S(cv, hill, vgrad('#7ac050', '#3a7a2a', 0.64, 1.0), bv=0.01, sh=0, grad=0)
    tex(cv, hill, 14, 0.18)
    S(cv, line([(0.34, 0.86), (0.34, 0.66)], mw(0.016, 0.006)), '#e8e8e8', bv=0.002, sh=0.3)
    ws = poly([(0.34, 0.665), (0.48, 0.69), (0.48, 0.71), (0.34, 0.72)])
    S(cv, ws, '#f07a2a', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#ffffff', ws * hmask(0.39, 0.40) * hmask(0.44, 0.43))
    cx, cy, ang = 0.52, 0.38, -16
    wing = rot(poly([(cx - 0.46, cy + 0.01), (cx - 0.40, cy - 0.025), (cx + 0.40, cy - 0.025), (cx + 0.46, cy + 0.01), (cx + 0.40, cy + 0.02), (cx - 0.40, cy + 0.02)]), ang, cx, cy)
    fus = rot(spoly([(cx - 0.05, cy - 0.20), (cx + 0.0, cy - 0.24), (cx + 0.05, cy - 0.20), (cx + 0.035, cy + 0.04), (cx + 0.012, cy + 0.26), (cx - 0.012, cy + 0.26), (cx - 0.035, cy + 0.04)]), ang, cx, cy)
    tl = rot(rect(cx - 0.09, cy + 0.24, cx + 0.09, cy + 0.27), ang, cx, cy)
    S(cv, union(wing, tl), vgrad('#ffffff', '#b8c0c8', cy - 0.1, cy + 0.1), bv=0.012, gl=0.6, sh=0.4, grad=0)
    S(cv, fus, '#f4f6f8', bv=0.02, gl=0.6, sh=0.3)
    D(cv, rot(ell(cx, cy - 0.14, 0.022, 0.05), ang, cx, cy), '#5a7a9a', ol=0.4, bv=0.006, gl=0.8)
    return fin(cv, 'bronze')


@reg(True)
def hz_lilienthals_flying_hill():
    cv = Canvas(8311)
    if ICON:
        K.sky(cv, 'day', clouds=0.3, horizon=0.95)
        cv.add('#ffffff', band(0.6, 1.0) * 0.15)
        hill = spoly([(-0.2, 1.05), (0.02, 0.80), (0.16, 0.66), (0.28, 0.63), (0.40, 0.66), (0.54, 0.80), (0.74, 1.05)], 4)
        S(cv, hill, vgrad('#8ac85a', '#3a7a2a', 0.62, 1.0), bv=0.02, gl=0.2, sh=0.3, grad=0)
        tex(cv, hill, 14, 0.2)
        S(cv, union(rect(0.22, 0.58, 0.34, 0.65), poly([(0.21, 0.58), (0.28, 0.54), (0.35, 0.58)])), '#8a6a4a', bv=0.006, sh=0.3)
        bat_glider(cv, 0.60, 0.36, 0.62)
        return fin(cv, 'gold', 'gold')
    # Lichterfelde, a summer afternoon in 1894
    cv.fill(vgrad('#7aa8dc', '#e6eef2', 0.0, 0.72))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.5 * vmask(0.7, 0.1))
    for x in np.arange(XMIN, XMAX, 0.07):
        if 0.0 < x < 0.62:
            continue
        h = 0.04 + 0.03 * ((int(x * 100) % 3) / 2.0)
        S(cv, rect(x, 0.72 - h, x + 0.05, 0.72), '#e8dcc8', bv=0.003, sh=0.2, ol=0.35)
        S(cv, poly([(x - 0.006, 0.72 - h), (x + 0.025, 0.72 - h - 0.03), (x + 0.056, 0.72 - h)]), '#c04a32', bv=0.003, sh=0.1, ol=0.35)
    for x in (-0.2, 0.7, 0.95, 1.2):
        K.tree(cv, x, 0.74, 0.10, 'round', '#4a8a3a')
    S(cv, rect(XMIN - 0.1, 0.72, XMAX + 0.1, 1.05), vgrad('#8ac85a', '#4a8a34', 0.72, 1.0), bv=0.004, sh=0)
    KS._tufts(cv, np.random.default_rng(83112), '#79b850', 0.74, 1.0)
    hill = poly(KS.crest([(-0.22, 0.925), (-0.06, 0.765), (0.06, 0.625), (0.155, 0.515), (0.215, 0.476), (0.345, 0.474), (0.405, 0.515), (0.50, 0.625), (0.62, 0.765), (0.78, 0.925)], 3, rough=0.045, depth=3) + [(0.60, 0.945), (0.28, 0.955), (-0.04, 0.945)], soft=1.2)
    S(cv, hill, vgrad('#9ad069', '#4c8c38', 0.46, 0.94), bv=0.012, gl=0.05, sh=0.3, grad=0)
    tex(cv, hill, 14, 0.2)
    KS.rock_face(cv, hill, 3, a=0.50, ribs=0.9)
    cv.over('#a8875a', hill * KS.step(0.565, 0.500, YN + 0.05 * noise(np.random.default_rng(83113), 22, 2)) * 0.45)                    # bare earth near the top
    KS._tufts(cv, np.random.default_rng(83114), '#7dbb54', 0.50, 0.95, hill)
    pa = KP.tube([(0.52, 0.945), (0.475, 0.83), (0.405, 0.72), (0.385, 0.62), (0.335, 0.545), (0.318, 0.484)], [0.040, 0.031, 0.024, 0.018, 0.013, 0.010])
    cv.over('#cdb684', blur(pa, 0.004) * hill * 0.85)                                                                                    # the path he climbed after every flight
    S(cv, union(rect(0.23, 0.41, 0.33, 0.48), poly([(0.22, 0.41), (0.28, 0.37), (0.34, 0.41)])), '#8a6a4a', bv=0.006, sh=0.3)
    cols = ('#2a2a32', '#4a3a2a', '#3a3a4a', '#5a4a3a', '#e8e0d0', '#6a3a3a')
    rng = np.random.default_rng(83111)
    crowd = [(x, 0.88 + 0.04 * rng.random()) for x in np.concatenate([np.arange(-0.22, -0.02, 0.035), np.arange(0.62, 1.0, 0.035)])]
    crowd.sort(key=lambda p: p[1])
    for i, (x, y) in enumerate(crowd):
        tiny(cv, x, y, 0.09, cols[i % 6], SK['light'], d=1 if x > 0.3 else -1, arm=(150 if i % 5 == 0 else 10), hat='broad' if i % 3 else 'bowler', hatc='#1e1e22')
    bat_glider(cv, 0.68, 0.30, 0.42)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_air_mail_service():
    cv = Canvas(8312)
    cv.fill(vgrad('#4a5058', '#2a2e34', 0, 0.72))
    cv.mul(lines([[(x, 0.0), (x, 0.72)] for x in np.arange(-0.2, 1.3, 0.05)], mw(0.008, 0.003)) * band(0, 0.72), 0.25)
    S(cv, rect(-0.3, 0.72, 1.3, 1.05), vgrad('#9a9a94', '#5a5a56', 0.72, 1.0), bv=0.004, sh=0)
    wx, wy, r = 0.70, 0.56, 0.25
    S(cv, line([(wx, wy), (wx + 0.10, -0.05)], mw(0.05, 0.02)), '#8a929a', bv=0.012, gl=0.5, sh=0.4)
    S(cv, ell(wx, wy, r), '#1a1a1c', bv=0.06, gl=0.4, sh=0.5)
    D(cv, ell(wx, wy, r * 0.62), '#8a929a', ol=0.5, bv=0.02, gl=0.5)
    cv.over('#5a626a', lines([[(wx + r * 0.6 * math.cos(a), wy + r * 0.6 * math.sin(a)), (wx, wy)] for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], mw(0.008, 0.003)) * 0.8)
    S(cv, ell(wx, wy, r * 0.15), '#c8ccd2', bv=0.01, gl=0.6, sh=0.2)
    sk = spoly([(0.18, 0.90), (0.14, 0.62), (0.22, 0.42), (0.30, 0.32), (0.40, 0.30), (0.50, 0.36), (0.58, 0.48), (0.60, 0.70), (0.56, 0.90)])
    S(cv, sk, rgrad(0.32, 0.5, 0.45, '#d8c890', '#7a6a3a'), bv=0.05, gl=0.25, sh=0.55, grad=0)
    cv.mul(lines([[(0.26, 0.38), (0.30, 0.70)], [(0.48, 0.40), (0.50, 0.80)]], mw(0.01, 0.004)) * sk, 0.15)
    bandm = (np.abs(YN - (0.62 + (XN - 0.37) * 0.08)) < 0.06).astype(np.float32) * sk
    cv.over('#e8e4d8', blur(bandm, 0.002))
    for k, c in enumerate(('#c8302a', '#2a4a9a', '#c8302a', '#2a4a9a', '#c8302a')):
        st = (np.abs(XN - (0.20 + 0.08 * k) - (YN - 0.62) * 0.4) < 0.02).astype(np.float32) * bandm
        cv.over(c, blur(st, 0.002))
    em = union(ell(0.37, 0.48, 0.03), poly([(0.36, 0.48), (0.22, 0.44), (0.26, 0.48), (0.22, 0.50)]), poly([(0.38, 0.48), (0.52, 0.44), (0.48, 0.48), (0.52, 0.50)]))
    D(cv, em, '#f6f2e6', ol=0.4, bv=0.004, gl=0.3)
    S(cv, union(ell(0.36, 0.30, 0.05, 0.03), rect(0.34, 0.24, 0.38, 0.30)), '#b8a870', bv=0.01, gl=0.2, sh=0.3)
    S(cv, line([(0.33, 0.28), (0.40, 0.29)], mw(0.012, 0.004)), '#5a3a22', bv=0, sh=0.1)
    return fin(cv, 'steel')


@reg(True)
def hz_croydon_airport():
    cv = Canvas(8313)
    cv.fill(vgrad('#6a9ad0', '#e2ecf0', 0.0, 0.66))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.45 * vmask(0.66, 0.1))
    tw_top = 0.18 if ICON else 0.16
    span = (0.04, 0.96) if ICON else (-0.20, 1.20)
    base = 0.62 if ICON else 0.58
    S(cv, rect(span[0], base - 0.18, span[1], base), hgrad('#f6f2e6', '#b8b0a0', span[0], span[1]), bv=0.012, gl=0.3, sh=0.45, grad=0)
    S(cv, rect(span[0] - 0.01, base - 0.20, span[1] + 0.01, base - 0.175), '#e8e2d2', bv=0.006, gl=0.3, sh=0.3)
    cv.mul(lines([[(x, base - 0.17), (x, base)] for x in np.arange(span[0] + 0.04, span[1], 0.06)], mw(0.008, 0.003)), 0.2)
    D(cv, rects([(x - 0.012, base - 0.14, x + 0.012, base - 0.05) for x in np.arange(span[0] + 0.07, span[1] - 0.02, 0.06) if abs(x - 0.5) > 0.06]), '#3a4a5a', ol=0.3)
    S(cv, rect(0.42, tw_top + 0.06, 0.58, base - 0.17), hgrad('#fbf8ee', '#c0b8a8', 0.42, 0.58), bv=0.01, gl=0.3, sh=0.4, grad=0)
    S(cv, rect(0.40, tw_top, 0.60, tw_top + 0.07), '#e8e4d8', bv=0.008, gl=0.3, sh=0.3)
    D(cv, rects([(0.415 + 0.045 * k, tw_top + 0.012, 0.45 + 0.045 * k, tw_top + 0.06) for k in range(4)]), '#2a3a4a', ol=0.3)
    S(cv, rect(0.39, tw_top - 0.015, 0.61, tw_top + 0.005), '#d8d2c2', bv=0.004, sh=0.2)
    S(cv, line([(0.5, tw_top - 0.015), (0.5, tw_top - 0.08)], mw(0.008, 0.003)), '#5a5a5e', bv=0, sh=0.2)
    if not ICON:
        S(cv, ell(0.5, tw_top + 0.14, 0.035), '#f8f6f0', bv=0.006, gl=0.4, sh=0.3)
        S(cv, lines([[(0.5, tw_top + 0.14), (0.5, tw_top + 0.115)], [(0.5, tw_top + 0.14), (0.52, tw_top + 0.15)]], 0.004), '#1a1a1e', bv=0, sh=0, ol=0.2)
        D(cv, union(rect(0.47, base - 0.10, 0.53, base), ell(0.5, base - 0.10, 0.03)), '#2a3a4a', ol=0.4)
    S(cv, rect(XMIN - 0.1, base, XMAX + 0.1, 1.05), vgrad('#7ab85a', '#3e7a30', base, 1.0), bv=0.004, sh=0)
    tex(cv, band(base, 1.0), 16, 0.15)
    if ICON:
        biplane_front(cv, 0.50, 0.76, 0.66, col='#aeb6c2')
        return fin(cv, 'gold', 'gold')
    # Croydon on a bright morning in 1930
    biplane_front(cv, 0.30, 0.76, 0.74, col='#b8c0ca')
    pl = (1.08, 0.635)
    S(cv, union(rr(pl[0], pl[1], 0.10, 0.015, 0, 0.006), rr(pl[0], pl[1] - 0.025, 0.11, 0.008, 0, 0.003), rr(pl[0] + 0.02, pl[1] - 0.012, 0.08, 0.012, 0, 0.005)), '#3a7a3a', bv=0.003, gl=0.4, sh=0.2, ol=0.4)
    cv.add('#ffffff', ell(pl[0] - 0.055, pl[1] - 0.01, 0.003, 0.02) * 0.5)
    S(cv, ells([(pl[0] - 0.02, pl[1] + 0.015, 0.008, 0.008), (pl[0] + 0.02, pl[1] + 0.015, 0.008, 0.008)]), '#1a1a1a', bv=0.002, sh=0, ol=0.3)
    people = [(0.80, 0.97, 0.36, -1, '#3a3a4a', 'bowler', None), (0.90, 0.95, 0.34, -1, '#6a2a3a', 'bun', None), (0.68, 0.92, 0.30, -1, '#4a4a3a', 'tall', None),
              (1.02, 0.97, 0.34, -1, '#2a3a5a', 'cap', 'porter'), (1.15, 0.96, 0.33, -1, '#2a3a5a', 'cap', 'porter')]
    for (x, b, s, d, c, hat, role) in people:
        P(cv, x, b, s, d, c, 'light', hat=hat, hatc='#1e1e22' if hat != 'bun' else '#5a3a22', robe=(0.0 if hat == 'bun' else None), hand=(x - 0.06, b - s * 0.42) if role else None,
          legc='#2a2a30', collar='#f2f0ea' if hat != 'bun' else None)
        if role:
            S(cv, rect(x - 0.10, b - s * 0.40, x - 0.03, b - s * 0.25), '#6a3a1e', bv=0.006, gl=0.3, sh=0.3)
            D(cv, rect(x - 0.10, b - s * 0.34, x - 0.03, b - s * 0.32), '#c8a040', ol=0.2)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_aerodrome_control_tower():
    cv = Canvas(8314)
    K.sky(cv, 'day', clouds=0.35, horizon=0.86)
    S(cv, rect(-0.3, 0.84, 1.3, 1.05), vgrad('#7a7a78', '#4a4a48', 0.84, 1.0), bv=0.004, sh=0)
    cv.over('#f2f2f0', rects([(x, 0.90, x + 0.06, 0.91) for x in np.arange(-0.1, 1.1, 0.12)]))
    cx = 0.5
    S(cv, poly([(cx - 0.07, 0.86), (cx + 0.07, 0.86), (cx + 0.05, 0.36), (cx - 0.05, 0.36)]), hgrad('#e8e6e0', '#8a8884', cx - 0.07, cx + 0.07), bv=0.015, gl=0.3, sh=0.45, grad=0)
    cv.mul(lines([[(cx - 0.06, y), (cx + 0.06, y)] for y in np.arange(0.42, 0.86, 0.08)], mw(0.006, 0.002)) * rect(cx - 0.07, 0.36, cx + 0.07, 0.86), 0.2)
    S(cv, rect(cx - 0.17, 0.34, cx + 0.17, 0.38), '#c8c6c0', bv=0.008, gl=0.3, sh=0.4)
    cab = poly([(cx - 0.15, 0.34), (cx + 0.15, 0.34), (cx + 0.20, 0.18), (cx - 0.20, 0.18)])
    S(cv, cab, vgrad('#7ac0a8', '#2a6a5a', 0.18, 0.34), bv=0.01, gl=0.7, sh=0.3, grad=0)
    cv.mul(lines([[(cx + f * 0.15, 0.34), (cx + f * 0.20, 0.18)] for f in (-0.5, 0.0, 0.5)], mw(0.008, 0.003)) * cab, 0.4)
    cv.add('#ffffff', poly([(cx - 0.12, 0.33), (cx - 0.06, 0.33), (cx - 0.11, 0.19), (cx - 0.17, 0.19)]) * 0.25)
    S(cv, rect(cx - 0.21, 0.15, cx + 0.21, 0.185), '#d8d6d0', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(cx - 0.006, 0.07, cx + 0.006, 0.15), '#5a5a5e', bv=0.002, sh=0.2)
    cv.glow(ell(cx, 0.065, 0.02), '#ff3a2a', 0.04, 1.0)
    S(cv, ell(cx, 0.065, 0.018), '#ff4a3a', bv=0.006, gl=0.8, sh=0)
    return fin(cv, 'steel')


def ruins(cv, x0, x1, base, rng, col='#8a8680'):
    x = x0
    while x < x1:
        w = 0.08 + 0.08 * rng.random()
        h = 0.12 + 0.16 * rng.random()
        top = [(x, base - h * (0.7 + 0.3 * rng.random()))]
        for k in range(1, 5):
            top.append((x + w * k / 4.0, base - h * (0.5 + 0.5 * rng.random())))
        m = poly([(x, base)] + top + [(x + w, base)])
        c = mix(col, '#5a5650', rng.random() * 0.6)
        S(cv, m, c, bv=0.006, gl=0.2, sh=0.3, ol=0.45)
        wins = []
        for r_ in range(int(h / 0.045)):
            for c_ in range(int(w / 0.03)):
                if rng.random() < 0.7:
                    wx, wy = x + 0.01 + c_ * 0.03, base - 0.03 - r_ * 0.045
                    wins.append((wx, wy - 0.022, wx + 0.014, wy))
        if wins:
            cv.over('#1e1c1a', rects(wins) * m * 0.85)
        x += w + 0.005


@reg(True)
def hz_tempelhof_airport():
    cv = Canvas(8315)
    cv.fill(vgrad('#8a9aaa', '#d8dee2', 0.0, 0.7))
    n = noise(cv.rng, 3, 3)
    cv.over('#c8ccd0', np.clip((n - 0.5) * 2, 0, 1) * 0.4 * vmask(0.7, 0.0))
    if ICON:
        S(cv, rect(-0.3, 0.72, 1.3, 1.05), vgrad('#8a8c86', '#5a5c58', 0.72, 1.0), bv=0.004, sh=0)
        term = poly([(p[0], p[1]) for p in arcpts(0.5, 1.30, 0.70, 0.64, 205, 335, 30)] + [(p[0], p[1]) for p in arcpts(0.5, 1.30, 0.70, 0.52, 335, 205, 30)])
        S(cv, term, vgrad('#c8c2b4', '#7a7468', 0.6, 0.8), bv=0.012, gl=0.3, sh=0.4, grad=0)
        roof = poly([(p[0], p[1]) for p in arcpts(0.5, 1.30, 0.72, 0.66, 205, 335, 30)] + [(p[0], p[1]) for p in arcpts(0.5, 1.30, 0.70, 0.63, 335, 205, 30)])
        S(cv, roof, '#5a5c60', bv=0.006, gl=0.4, sh=0.3)
        cv.mul(lines([[(0.5 + 0.7 * math.cos(math.radians(a)), 1.30 + 0.63 * math.sin(math.radians(a))), (0.5 + 0.7 * math.cos(math.radians(a)), 1.30 + 0.53 * math.sin(math.radians(a)))]
                      for a in range(210, 335, 7)], mw(0.008, 0.003)) * term, 0.3)
        c54(cv, 0.52, 0.30, 0.50, -1, '#c8ced6')
        for (x, arm) in ((0.18, 160), (0.30, 150), (0.80, 165)):
            tiny(cv, x, 0.96, 0.16, '#3a3a44', SK['light'], d=1, arm=arm, arm2=-20, hat='cap', hatc='#2a2a30')
        return fin(cv, 'gold', 'gold')
    # Berlin, the winter of 1948
    S(cv, rect(XMIN - 0.1, 0.70, XMAX + 0.1, 1.05), vgrad('#9a9a94', '#5a5a56', 0.70, 1.0), bv=0.004, sh=0)
    tcx, tcy, trx = 0.42, 1.50, 0.78
    roof = poly(arcpts(tcx, tcy, trx + 0.01, 0.905, 238, 302, 30) + arcpts(tcx, tcy, trx, 0.875, 302, 238, 30))
    term = poly(arcpts(tcx, tcy, trx, 0.88, 238, 302, 30) + arcpts(tcx, tcy, trx, 0.79, 302, 238, 30))
    S(cv, term, vgrad('#ddd6c8', '#9a9488', 0.62, 0.76), bv=0.008, gl=0.3, sh=0.35, grad=0)
    S(cv, roof, '#6a6c70', bv=0.004, gl=0.4, sh=0.3)
    cv.mul(lines([[(tcx + trx * math.cos(math.radians(a)), tcy + 0.86 * math.sin(math.radians(a))), (tcx + trx * math.cos(math.radians(a)), tcy + 0.81 * math.sin(math.radians(a)))]
                  for a in np.arange(240, 301, 2.2)], 0.004) * term, 0.4)
    rng = np.random.default_rng(83151)
    ruins(cv, 0.78, XMAX + 0.05, 0.80, rng)
    ruins(cv, XMIN - 0.05, 0.0, 0.80, rng)
    c54(cv, 0.98, 0.10, 0.12, -1, '#a8b0b8', gear=False, haze=0.4)
    c54(cv, 0.86, 0.24, 0.22, -1, '#b0b8c0', gear=True, haze=0.25)
    c54(cv, 0.36, 0.36, 0.46, -1, '#c4cad2')
    heap = spoly([(XMIN - 0.1, 1.05), (-0.20, 0.86), (-0.02, 0.80), (0.16, 0.82), (0.34, 0.90), (0.46, 1.05)], 4)
    S(cv, heap, vgrad('#7a7268', '#4a443c', 0.8, 1.0), bv=0.02, gl=0.2, sh=0.4, grad=0)
    bk = [(x, 0.84 + 0.12 * rng.random(), 0.015 + 0.01 * rng.random(), 0.01) for x in np.linspace(-0.2, 0.4, 30)]
    cv.over('#8a5a44', ells(bk) * heap * 0.7)
    for i, (x, y, arm) in enumerate(((-0.14, 0.86, 160), (-0.04, 0.83, 150), (0.06, 0.84, 165), (0.16, 0.86, 140), (0.26, 0.90, 155))):
        p = P(cv, x, y, 0.20, 1, ('#3a3a46', '#4a3a32', '#2e3a46', '#5a4a3a', '#3a4a3a')[i], 'light', hat='cap', hatc=('#2a2a30', '#5a3a2a', '#2a3a4a', '#3a2a2a', '#2a2a30')[i],
              hand=(x + 0.05, y - 0.27), hand2=(x - 0.03, y - 0.12), legc='#2a2a30')
        hx, hy, hr = p['head']
        S(cv, rect(hx - hr * 1.0, hy + hr * 0.9, hx + hr * 1.0, hy + hr * 1.5), ('#c8302a', '#e8e0d0', '#2a6aa8', '#d8a020', '#8a3a6a')[i], bv=0.002, sh=0, ol=0.3)
    return fin(cv, 'gold', 'gold')


@reg(True)
def hz_capstone_wing():
    cv = Canvas(8316)
    if ICON:
        field(cv, '#d8e8f6', '#5a7ea8', cy=0.4)
        cx = 0.54
        sh_ = shield_m(cx, 0.30, 0.56, 0.62)
        S(cv, sh_, agrad('#ffe08a', '#8a5a14', 50), bv=0.025, gl=0.6, sh=0.5, grad=0)
        D(cv, shield_m(cx, 0.33, 0.50, 0.56), rgrad(cx - 0.06, 0.45, 0.45, '#8ac4f0', '#2a6aa8'), ol=0.4, bv=0.02, gl=0.3)
        for sg in (-1, 1):
            fe = []
            bx, by = cx + sg * 0.03, 0.53
            for k in range(5):
                L = 0.22 - 0.03 * k
                bar = rrect(bx, by - 0.022, bx + L, by + 0.022, 0.022) if sg > 0 else rrect(bx - L, by - 0.022, bx, by + 0.022, 0.022)
                S(cv, rot(bar, sg * (40 - 20 * k), bx, by), vgrad('#ffffff', '#c8d4e2', by - 0.15, by + 0.1), bv=0.012, gl=0.4, sh=0.35, ol=0.6, grad=0)
            S(cv, ell(cx + sg * 0.055, by, 0.055, 0.045), '#ffffff', bv=0.015, gl=0.4, sh=0.3, ol=0.6)
        crown(cv, cx, 0.42, 0.16)
        return fin(cv, 'silver', 'silver')
    # the lecture room of a learned society in Victorian London
    lecture_wall(cv, -0.02, 0.62, '#1c2c5c', '#c8a050', 'damask')
    for x in (0.06, 0.94, -0.18, 1.18):
        S(cv, line([(x, 0.30), (x, 0.26)], 0.006), '#c8a040', bv=0, sh=0.2)
        cv.glow(ell(x, 0.23, 0.035), '#ffd890', 0.10, 1.0)
        S(cv, ell(x, 0.23, 0.022, 0.028), '#fff2c8', bv=0.006, gl=0.6, sh=0)
    cv.add('#ffc870', vmask(0.6, 0.0) * 0.08)
    S(cv, rect(XMIN - 0.1, 0.56, XMAX + 0.1, 0.72), vgrad('#5a3418', '#3a2010', 0.56, 0.72), bv=0.006, sh=0.2)
    planks(cv, 0.72, '#5a3a22', vx=0.5, vy=0.3)
    S(cv, lines([[(0.56, 0.62), (0.62, 0.08)], [(0.86, 0.62), (0.80, 0.08)], [(0.71, 0.62), (0.71, 0.30)]], 0.010), '#5a3418', bv=0.003, sh=0.3)
    sheet = rect(0.54, 0.08, 0.88, 0.46)
    S(cv, sheet, vgrad('#f4ead0', '#d8c8a4', 0.08, 0.46), bv=0.006, gl=0.1, sh=0.45, grad=0)
    wpts = cr([(0.58, 0.40), (0.60, 0.24), (0.68, 0.14), (0.80, 0.12), (0.85, 0.16)], 6)
    feathers = []
    for k in range(10):
        t = k / 9.0
        px, py = 0.60 + 0.24 * t, 0.36 - 0.18 * t + 0.08 * t * t
        feathers.append([(px, py), (px + 0.02 + 0.03 * t, py + 0.10 + 0.08 * (1 - t))])
    cv.over('#5a4030', union(line(wpts, 0.004), lines(feathers, 0.003)) * 0.8)
    cv.over('#8a6a4a', poly([(0.60, 0.38), (0.84, 0.17), (0.86, 0.30), (0.66, 0.44)]) * 0.15)
    S(cv, union(rect(0.33, 0.50, 0.43, 0.74), poly([(0.31, 0.50), (0.45, 0.50), (0.45, 0.47), (0.31, 0.45)])), '#5a3418', bv=0.008, gl=0.3, sh=0.4)
    spk = P(cv, 0.40, 0.80, 0.42, 1, '#1a1a20', 'light', hat='hair', hatc='#6a5040', hand=(0.56, 0.26), hand2=(0.36, 0.50), legc='#22222a', collar='#f2f0ea')
    beard(cv, spk['head'], 1, '#6a5040', 1.1)
    S(cv, union(rect(0.33, 0.52, 0.43, 0.74), poly([(0.31, 0.52), (0.45, 0.52), (0.45, 0.49), (0.31, 0.47)])), '#5a3418', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(-0.02, 0.70, 1.02, 0.74), '#6a3a1c', bv=0.006, gl=0.5, sh=0.4)
    S(cv, rect(0.0, 0.74, 1.0, 0.84), vgrad('#4a2a14', '#2a160a', 0.74, 0.84), bv=0.008, sh=0.3)
    for (x, s) in ((0.10, 0.10), (0.24, 0.08)):
        S(cv, union(rr(x, 0.66, s * 1.4, s * 0.12, 4, s * 0.05), rr(x + s * 0.1, 0.68, s * 0.14, s * 0.5, 0, s * 0.05)), '#f2ead6', bv=0.006, gl=0.4, sh=0.35)
    S(cv, rect(0.50, 0.64, 0.74, 0.70), '#8a5a30', bv=0.008, gl=0.4, sh=0.4)
    D(cv, rect(0.55, 0.65, 0.66, 0.69), '#e8e2d2', ol=0.4)
    S(cv, rot(ellp(0.60, 0.67, 0.025, 0.006), 5, 0.60, 0.67), '#f4f4f0', bv=0.002, sh=0.1, ol=0.3)
    S(cv, ell(0.71, 0.67, 0.035, 0.045), '#2a2a2e', bv=0.004, sh=0.2)
    S(cv, union(ell(0.88, 0.65, 0.06, 0.035), poly([(0.84, 0.64), (0.80, 0.62), (0.84, 0.66)]), poly([(0.90, 0.63), (0.96, 0.60), (0.93, 0.645)])), '#f4f4f2', bv=0.012, gl=0.4, sh=0.3)
    S(cv, ell(0.835, 0.625, 0.016), '#f4f4f2', bv=0.004, gl=0.4, sh=0.2)
    S(cv, poly([(0.81, 0.625), (0.80, 0.63), (0.815, 0.635)]), '#e8b030', bv=0, sh=0, ol=0.3)
    bell_jar(cv, 0.88, 0.70, 0.08, 0.17)
    coats = ('#1a1a20', '#26221e', '#1c2028', '#2e2a26', '#222226')
    hairs = ('#2a1e16', '#4a3424', '#6a6a66', '#1a1410', '#6a5440', '#3a2a1e')
    k = 0
    for (y, s, step) in ((0.86, 0.085, 0.10), (0.97, 0.11, 0.13)):
        S(cv, rect(XMIN - 0.1, y + s * 0.4, XMAX + 0.1, y + s * 0.4 + 0.03), '#5a3418', bv=0.004, gl=0.4, sh=0.4)
        backs(cv, [(x, y, s, coats[(k + i) % 5], hairs[(k * 3 + i) % 6]) for i, x in enumerate(np.arange(XMIN + 0.04 + (0.05 if y > 0.9 else 0), XMAX, step))])
        k += 2
    return fin(cv, 'silver', 'silver')


@reg()
def hz_booster_landing_zone():
    cv = Canvas(8317)
    cv.fill(vgrad('#2a3a6a', '#e8a070', 0.0, 0.62))
    S(cv, rect(-0.3, 0.60, 1.3, 1.05), vgrad('#6a7a5a', '#3a4a30', 0.6, 1.0), bv=0.004, sh=0)
    pad = ell(0.5, 0.82, 0.46, 0.14)
    S(cv, pad, vgrad('#c8c4bc', '#8a8680', 0.68, 0.96), bv=0.01, gl=0.3, sh=0.3, grad=0)
    cv.over('#f8f8f4', ring(0.5, 0.82, 0.30, 0.09, mw(0.022, 0.008)))
    cv.over('#f8f8f4', union(line([(0.30, 0.76), (0.70, 0.88)], mw(0.026, 0.01)), line([(0.70, 0.76), (0.30, 0.88)], mw(0.026, 0.01))))
    dust = np.clip(ell(0.5, 0.80, 0.42, 0.12) - ell(0.5, 0.80, 0.20, 0.06) * 0.5, 0, 1)
    cv.over('#e8d8c0', blur(dust, 0.03) * 0.55)
    K.puff(cv, 0.24, 0.78, 0.07, n=3, col='#efe4d0', drift=(-0.05, 0.0), a=0.8)
    K.puff(cv, 0.76, 0.78, 0.07, n=3, col='#efe4d0', drift=(0.05, 0.0), a=0.8)
    cv.glow(ell(0.5, 0.70, 0.06, 0.04), '#ff8a2a', 0.06, 0.9)
    K.flame(cv, 0.5, 0.74, 0.16)
    cx = 0.5
    S(cv, lines([[(cx - 0.05, 0.56), (cx - 0.16, 0.66)], [(cx + 0.05, 0.56), (cx + 0.16, 0.66)], [(cx - 0.015, 0.58), (cx - 0.06, 0.68)], [(cx + 0.015, 0.58), (cx + 0.06, 0.68)]], mw(0.022, 0.008)),
      '#2a2a2e', bv=0.004, gl=0.5, sh=0.3)
    S(cv, rect(cx - 0.065, 0.08, cx + 0.065, 0.62), hgrad('#ffffff', '#9aa2aa', cx - 0.065, cx + 0.065), bv=0.018, gl=0.6, sh=0.4, grad=0)
    D(cv, rect(cx - 0.065, 0.06, cx + 0.065, 0.13), '#1c1c20', ol=0.4, bv=0.006, gl=0.5)
    cv.mul(rect(cx - 0.065, 0.48, cx + 0.065, 0.62) * np.clip(noise(cv.rng, 20, 2) - 0.4, 0, 1), 0.6)
    return fin(cv, 'steel')


@reg()
def hz_orbital_propellant_depot():
    cv = Canvas(8318)
    cv.fill(vgrad('#020308', '#0a1020'))
    starfield(cv, 100, 0.8, big=2)
    K.limb(cv, 'earth', y=0.80, r=1.1)
    cv.add('#7ab8ff', np.clip(1 - np.abs(YN - (0.80 + 1.1 - np.sqrt(np.clip(1.21 - (XN - 0.5) ** 2, 0, None)))) / 0.03, 0, 1) * 0.5)
    S(cv, union(truss_m((0.16, 0.42), (0.64, 0.42), 0.06, n=6), truss_m((0.40, 0.18), (0.40, 0.66), 0.06, n=6)), '#c8a040', bv=0.003, gl=0.6, sh=0.3)
    for (x, y, r) in ((0.24, 0.30, 0.10), (0.56, 0.30, 0.10), (0.24, 0.56, 0.10), (0.56, 0.56, 0.10)):
        S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.45, r * 1.7, '#ffffff', '#7a8494'), bv=r * 0.4, gl=0.7, sh=0.4, grad=0)
        D(cv, ring(x, y, r, r * 0.25, mw(0.008, 0.003)), '#c8ccd2', ol=0.2)
    S(cv, sline([(0.66, 0.56), (0.74, 0.62), (0.80, 0.58)], mw(0.02, 0.008)), '#2a2a2e', bv=0.004, gl=0.4, sh=0.3)
    ship = union(rect(0.78, 0.30, 0.86, 0.66), ell(0.82, 0.30, 0.04, 0.06) * band(-1, 0.30))
    S(cv, ship, hgrad('#ffffff', '#8a94a2', 0.78, 0.86), bv=0.015, gl=0.6, sh=0.4, grad=0)
    D(cv, rect(0.78, 0.40, 0.86, 0.43), '#2a2c30', ol=0.3)
    S(cv, poly([(0.78, 0.66), (0.86, 0.66), (0.88, 0.71), (0.76, 0.71)]), '#3a3a40', bv=0.006, gl=0.5, sh=0.3)
    return fin(cv, 'steel')


@reg()
def hz_robotic_assembly_bay():
    cv = Canvas(8319)
    cv.fill(vgrad('#020308', '#0a0c18'))
    starfield(cv, 90, 0.7, big=1)
    fq = [(0.06, 0.12), (0.94, 0.12), (0.94, 0.90), (0.06, 0.90)]
    bq = [(0.26, 0.30), (0.74, 0.30), (0.74, 0.70), (0.26, 0.70)]
    cv.over(vgrad('#8a6a2a', '#4a3410', 0.3, 0.7), poly(bq))
    cv.add('#ffd890', poly(bq) * np.clip(noise(cv.rng, 18, 2) - 0.45, 0, 1) * 0.5)
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        side = poly([fq[a], fq[b], bq[b], bq[a]])
        cv.over('#d8b050' if a in (0, 2) else '#b88a30', side * 0.55)
        cv.add('#fff0c0', side * np.clip(noise(cv.rng, 14, 2) - 0.5, 0, 1) * 0.4)
    edges = lines([[fq[i], fq[(i + 1) % 4]] for i in range(4)] + [[bq[i], bq[(i + 1) % 4]] for i in range(4)] + [[fq[i], bq[i]] for i in range(4)], mw(0.03, 0.012))
    S(cv, edges, '#eef0f2', bv=0.006, gl=0.5, sh=0.3)
    cv.add('#fff0c0', ells([(x, y, 0.012, 0.012) for (x, y) in fq + bq]) * 0.9)
    tm = truss_m((0.22, 0.58), (0.78, 0.44), 0.07, n=7, lw=mw(0.014, 0.005))
    S(cv, tm, '#f0f2f4', bv=0.004, gl=0.6, sh=0.35)
    robot_arm(cv, [(0.10, 0.14), (0.18, 0.32), (0.30, 0.54)], mw(0.05, 0.03), lit='#5ae8ff')
    robot_arm(cv, [(0.92, 0.16), (0.84, 0.30), (0.70, 0.46)], mw(0.05, 0.03), lit='#5ae8ff')
    robot_arm(cv, [(0.50, 0.92), (0.54, 0.74), (0.52, 0.53)], mw(0.05, 0.03), lit='#5ae8ff')
    return fin(cv, 'steel')


def canadarm_scope(cv, pts, w, leaf_t=0.45, boom=2):
    robot_arm(cv, pts, w, col='#f4f4f2', joint='#2a2c32', lit='#ffd060')
    (x0, y0), (x1, y1) = pts[boom], pts[boom + 1]
    lx, ly = x0 + (x1 - x0) * leaf_t, y0 + (y1 - y0) * leaf_t
    D(cv, maple_m(lx, ly, w * 0.95), '#d8261e', ol=0.35, bv=0.003, gl=0.3)


@reg(True)
def hz_canadarm():
    cv = Canvas(8320)
    cv.fill(vgrad('#020308', '#0a0c1a'))
    starfield(cv, 140, 0.9, big=2)
    if ICON:
        mod = (0.76, 0.30)
        S(cv, rot(union(rect(mod[0] - 0.13, mod[1] - 0.075, mod[0] + 0.13, mod[1] + 0.075), ell(mod[0] + 0.13, mod[1], 0.03, 0.075)), -25, mod[0], mod[1]),
          vgrad('#ffffff', '#9aa4b0', mod[1] - 0.1, mod[1] + 0.1), bv=0.03, gl=0.6, sh=0.4, grad=0)
        D(cv, rot(rect(mod[0] - 0.05, mod[1] - 0.075, mod[0] + 0.0, mod[1] + 0.075), -25, mod[0], mod[1]), '#d8a838', ol=0.3, bv=0.006, gl=0.6)
        pts = [(0.14, 0.94), (0.22, 0.80), (0.34, 0.42), (0.68, 0.44)]
        canadarm_scope(cv, pts, 0.095, 0.5)
        S(cv, rect(0.04, 0.92, 0.22, 0.98), '#8a8c90', bv=0.008, gl=0.4, sh=0.3)
        return fin(cv, 'gold', 'gold')
    # low Earth orbit above a blue ocean
    K.limb(cv, 'earth', y=0.78, r=1.6)
    cv.add('#8ac8ff', np.clip(1 - np.abs(np.sqrt((XN - 0.5) ** 2 + (YN - 2.38) ** 2) - 1.6) / 0.025, 0, 1) * 0.8)
    S(cv, union(truss_m((0.66, 0.40), (XMAX + 0.05, 0.40), 0.07, n=10, lw=0.005), truss_m((0.92, 0.10), (0.92, 0.70), 0.06, n=8, lw=0.005)), '#d8dce2', bv=0.002, gl=0.5, sh=0.3)
    for (x0, y0, x1, y1) in ((0.80, -0.02, 0.88, 0.32), (0.96, -0.02, 1.04, 0.32), (0.80, 0.48, 0.88, 0.76), (0.96, 0.48, 1.04, 0.76)):
        S(cv, rect(x0, y0, x1, y1), vgrad('#3a4a8a', '#1a2450', y0, y1), bv=0.004, gl=0.6, sh=0.3)
        cv.add('#d8a838', lines([[(x0, y), (x1, y)] for y in np.arange(y0, y1, 0.03)], 0.002) * 0.5)
    S(cv, union(rect(1.06, 0.33, 1.25, 0.47), ell(1.06, 0.40, 0.025, 0.07)), vgrad('#ffffff', '#9aa4b0', 0.33, 0.47), bv=0.01, gl=0.6, sh=0.3, grad=0)
    S(cv, rect(-0.25, 0.60, 0.05, 0.70), '#c8ccd2', bv=0.008, gl=0.5, sh=0.3)
    mod = (0.56, 0.30)
    S(cv, rot(union(rect(mod[0] - 0.12, mod[1] - 0.06, mod[0] + 0.12, mod[1] + 0.06), ell(mod[0] + 0.12, mod[1], 0.025, 0.06)), -8, mod[0], mod[1]),
      vgrad('#ffffff', '#9aa4b0', mod[1] - 0.07, mod[1] + 0.07), bv=0.02, gl=0.6, sh=0.4, grad=0)
    D(cv, rot(rect(mod[0] - 0.04, mod[1] - 0.06, mod[0] + 0.0, mod[1] + 0.06), -8, mod[0], mod[1]), '#d8a838', ol=0.3, bv=0.004, gl=0.6)
    pts = [(-0.02, 0.62), (0.04, 0.50), (0.24, 0.20), (0.46, 0.34)]
    canadarm_scope(cv, pts, 0.05, 0.5)
    S(cv, rect(0.42, 0.37, 0.50, 0.385), '#8a8c90', bv=0.003, sh=0.2)
    sp = P(cv, 0.46, 0.38, 0.11, 1, '#f4f4f2', '#f4f4f2', hat='helmet', hatc='#f4f4f2', hand=(0.50, 0.32), legc='#e8e8e6')
    hx, hy, hr = sp['head']
    D(cv, ell(hx + hr * 0.25, hy + hr * 0.1, hr * 0.6, hr * 0.5), '#d8a838', ol=0.3, bv=0.002, gl=0.8)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_cycler_taxi_port():
    cv = Canvas(8321)
    cv.fill(vgrad('#020308', '#0a0a16'))
    starfield(cv, 130, 0.85, big=2)
    shp_ = (0.78, 0.22)
    S(cv, rot(union(rect(shp_[0] - 0.16, shp_[1] - 0.025, shp_[0] + 0.16, shp_[1] + 0.025), ell(shp_[0] + 0.16, shp_[1], 0.02, 0.025)), 12, shp_[0], shp_[1]),
      '#3a3c44', bv=0.008, gl=0.4, sh=0.2)
    S(cv, rot(ring(shp_[0] - 0.06, shp_[1], 0.035, 0.11, mw(0.018, 0.007)), 12, shp_[0], shp_[1]), '#4a4c54', bv=0.004, gl=0.4, sh=0.2)
    cv.add('#ffc860', rot(ells([(shp_[0] - 0.12 + 0.04 * k, shp_[1], 0.006, 0.006) for k in range(7)]), 12, shp_[0], shp_[1]) * 0.9)
    path = bez((0.40, 0.62), (0.55, 0.38), (0.70, 0.26), 12)
    cv.add('#ffd890', ells([(x, y, mw(0.01, 0.004), mw(0.01, 0.004)) for (x, y) in path[2::2]]) * 0.9)
    rc = (0.30, 0.70)
    S(cv, np.clip(ell(rc[0], rc[1], 0.26, 0.11) - ell(rc[0], rc[1], 0.18, 0.065), 0, 1), vgrad('#e8ecf0', '#7a8490', 0.6, 0.8), bv=0.02, gl=0.6, sh=0.4, grad=0)
    cv.add('#ffc860', ells([(rc[0] + 0.22 * math.cos(t), rc[1] + 0.09 * math.sin(t), 0.008, 0.008) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]) * 0.9)
    S(cv, union(lines([[rc, (rc[0] + 0.2, rc[1] - 0.07)], [rc, (rc[0] - 0.2, rc[1] + 0.07)]], mw(0.016, 0.006)), ell(rc[0], rc[1], 0.04, 0.03)), '#c8ccd2', bv=0.006, gl=0.5, sh=0.3)
    tx, ty = 0.46, 0.55
    S(cv, rot(poly([(tx + 0.09, ty), (tx - 0.06, ty - 0.05), (tx - 0.04, ty), (tx - 0.06, ty + 0.05)]), 38, tx, ty), '#d8dce4', bv=0.012, gl=0.6, sh=0.4)
    cv.glow(ell(tx - 0.05 * math.cos(math.radians(38)), ty + 0.05 * math.sin(math.radians(38)), 0.015), '#ffb040', 0.03, 1.0)
    return fin(cv, 'steel')



# ============================================================== rendering
def _sheets(keys, outdir, mode, prefix='r8_threads_b'):
    """Contact sheets: icons 15 per sheet (192 px preview + true 64 px + 48 px), splashes 9 per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        per, cols, cw, ch = 9, 3, 488, 340
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[3:63], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_splash_%d.png' % (prefix, si // per + 1))
            sh.save(p)
            outs.append(p)
        return outs
    per, cols = 15, 5
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * 280 + 8, rows * 214 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * 280, 8 + (i // cols) * 214
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            small = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(small, (x + 198, y))
            sh.paste(small.resize((48, 48), Image.LANCZOS), (x + 206, y + 70))
            d.text((x, y + 194), k[3:33], fill=(220, 220, 220))
        p = os.path.join(outdir, '%s_%s_%d.png' % (prefix, mode, si // per + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from sheet import run
    keys = [k for k in sys.argv[1:] if k in ICONS] or None
    if MODE == 'splash':
        keys = [k for k in (keys or SPLASH) if k in SPLASH]
    else:
        keys = keys or list(ICONS)
    prefix = os.environ.get('SHEET', 'r8_threads_b')
    errs = run('icons_r8_threads_b', prefix + '_raw', keys=keys, procs=2)
    ok = [k for k in keys if k not in dict(errs)]
    for p in _sheets(ok, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), MODE, prefix):
        print(p)
    print('RENDER_DONE')
