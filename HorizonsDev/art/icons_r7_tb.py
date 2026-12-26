"""Horizons round 7 "Tapestry", batch TB - the Naturalist (natural history, Earth and life sciences).

Eight technology emblems (fin(cv, 'azure')), ten ordinary buildings (bronze before the Industrial era, steel after),
five World Wonders (gold) and one National Wonder (silver, the Linnean Society) as icon + splash from ONE scene
function each (the function branches on the render mode: the icon is a bold emblem-like view, the splash the full
story scene of the request table).

Render:   python icons_r7_tb.py                      (icons  -> out/r7_tb_sheet.png, out/r7_tb_big.png)
          PAINT_MODE=splash python icons_r7_tb.py    (splash -> out/r7_tb_splash_N.png)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sparkles
from icons_r4_qa import body, hd, arm_draw, cr, spoly, sline, ellp, rp, arcpts, shp, steam, sitting

ICON = (MODE == 'icon')
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


def mw(icon, other):
    return icon if ICON else other


# ============================================================== helpers
def taper(pts, w0, w1, soft=0.6):
    """Stroke along pts whose width runs from w0 to w1 (round ends)."""
    n = len(pts)
    L, R = [], []
    for i in range(n):
        p = pts[i]
        q0, q1 = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        l = math.hypot(dx, dy) or 1e-6
        nx, ny = -dy / l, dx / l
        w = (w0 + (w1 - w0) * i / float(n - 1)) / 2.0
        L.append((p[0] + nx * w, p[1] + ny * w))
        R.append((p[0] - nx * w, p[1] - ny * w))
    m = poly(L + R[::-1], soft)
    return union(m, ell(pts[0][0], pts[0][1], w0 / 2.0, soft=soft), ell(pts[-1][0], pts[-1][1], max(w1 / 2.0, 0.0015), soft=soft))


def inner_edge(m, w):
    k = max(2, int(U * w))
    return np.clip(m - ndi.grey_erosion(m, size=(k, k)), 0, 1)


def outer_line(m, w=0.006):
    return np.clip(np.clip(blur(m, w) * 2.6, 0, 1) - m, 0, 1)


def glassy(cv, m, tint='#cfe8ff', a=0.22, edge=0.55, ol=0.55, spec=None, olc='#122232'):
    cv.over(tint, m * a)
    cv.over(lighten(tint, 0.55), inner_edge(m, 0.012) * edge)
    cv.over(olc, outer_line(m, 0.005) * ol)
    if spec is not None:
        cv.add('#ffffff', inter(m, spec) * 0.5)


def arrow_m(x0, y0, x1, y1, w, hw=None):
    hw = hw or w * 2.4
    dx, dy = x1 - x0, y1 - y0
    l = math.hypot(dx, dy)
    ux, uy = dx / l, dy / l
    nx, ny = -uy, ux
    bx, by = x1 - ux * hw * 1.1, y1 - uy * hw * 1.1
    head = poly([(x1, y1), (bx + nx * hw, by + ny * hw), (bx - nx * hw, by - ny * hw)])
    return union(line([(x0, y0), (bx, by)], w), head)


def tex(cv, m, amt=0.2, scale=40, oct=2):
    n = noise(cv.rng, scale, oct)
    cv.img = cv.img * (1 + (n[..., None] - 0.5) * amt * m[..., None])


def blobtree(cv, x, base, s, leaf='#7a9a5a', trunk='#5a4030', n=6, sh=0.25, spots=None):
    cv.shape(poly([(x - s * 0.06, base), (x - s * 0.03, base - s * 0.55), (x + s * 0.03, base - s * 0.55), (x + s * 0.07, base)]),
             trunk, bevel=0.004, shadow=sh * 0.6, outline=0.4)
    es = []
    for k in range(n):
        a = cv.rng.random() * 2 * math.pi
        rr = s * 0.2 * cv.rng.random()
        es.append((x + math.cos(a) * rr * 1.2, base - s * 0.72 + math.sin(a) * rr * 0.7,
                   s * (0.2 + 0.1 * cv.rng.random()), s * (0.16 + 0.08 * cv.rng.random())))
    m = ells(es)
    cv.shape(m, leaf, bevel=s * 0.1, gloss=0.12, shadow=sh, outline=0.4)
    if spots:
        cv.over(spots, m * np.clip((noise(cv.rng, 30, 2) - 0.55) * 4, 0, 1) * 0.6)
    return m


def opuntia(cv, x, base, s, trunk='#8a5a40', pad='#5a9a4a'):
    cv.shape(poly([(x - s * 0.05, base), (x - s * 0.03, base - s * 0.6), (x + s * 0.03, base - s * 0.6), (x + s * 0.05, base)]),
             trunk, bevel=0.006, shadow=0.25, outline=0.45)
    br = union(line([(x, base - s * 0.55), (x - s * 0.18, base - s * 0.75)], s * 0.04),
               line([(x, base - s * 0.55), (x + s * 0.16, base - s * 0.8)], s * 0.04))
    cv.shape(br, trunk, bevel=0.004, shadow=0.15, outline=0.45)
    pads = []
    for (dx, dy, a) in ((-0.2, 0.82, -30), (-0.28, 0.72, -70), (-0.1, 0.9, 10), (0.17, 0.88, 20), (0.26, 0.78, 60),
                        (0.05, 0.95, -10), (0.0, 0.75, 40), (-0.16, 0.95, -40), (0.2, 0.98, 15)):
        pads.append(ellp(x + dx * s, base - dy * s, s * 0.09, s * 0.06, a))
    pm = union(*pads)
    cv.shape(pm, pad, bevel=s * 0.03, gloss=0.25, shadow=0.2, outline=0.45)
    cv.over('#e8e0a0', pm * np.clip((noise(cv.rng, 120, 1) - 0.7) * 6, 0, 1) * 0.5)


def person(cv, x, base, s, d=1, cloth='#3a3a48', skin='#d8a07a', legc=None, shoe='#2a2018', arms=None, legs=None,
           robe=None, robec=None, neck=(0.0, 0.74), hip=(0.0, 0.42), head=(0.012, 0.85), hr=0.085, sleeve=0.5, sh=0.3,
           hk=None, **kw):
    """Figure in local units (a forward along d, b up from the feet, both times s)."""
    f = lambda a, b: (x + d * a * s, base - b * s)
    A = arms if arms is not None else ([(-0.07, 0.57), (-0.06, 0.42)], [(0.07, 0.57), (0.08, 0.42)])
    L = legs if legs is not None else ([(-0.03, 0.21), (-0.04, 0.0)], [(0.03, 0.21), (0.05, 0.0)])
    conv = lambda pts: [f(a, b) for (a, b) in pts] if pts else None
    b = body(cv, f(*neck), f(*hip), s, d=d, arms=(conv(A[0]), conv(A[1])), legs=(conv(L[0]), conv(L[1])),
             cloth=cloth, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve, robe=conv(robe), robec=robec,
             head=f(*head), sh=sh, **kw)
    hx, hy = f(*head)
    hm = hd(cv, hx, hy, hr * s, skin, d=d, **(hk or {}))
    return b, hm, (hx, hy), f


def atom_dot(cv, x, y, r, col='#7cff6a'):
    cv.glow(ell(x, y, r * 1.2), col, r * 1.5, 0.9)
    for a in (25, -35):
        cv.over(lighten(col, 0.3), rot(ring(x, y, r * 2.1, r * 0.8, max(0.004, r * 0.25)), a, x, y) * 0.9)
    cv.shape(ell(x, y, r), col, bevel=r * 0.6, gloss=0.8, shadow=0, outline=0.4, ow=0.004)


# ============================================================== TECHNOLOGIES (azure emblems)
@reg
def hz_tech_natural_history():
    cv = Canvas(70101)
    K.parchment(cv, '#a8814e')
    sheet = rect(0.18, 0.24, 0.82, 0.78)
    shp(cv, sheet, '#efdfae', bv=0.01, gloss=0.05, sh=0.45, ol=0.5)
    fib = np.clip((np.sin(YN * 260 + noise(cv.rng, 20, 1) * 6) - 0.4) * 2, 0, 1) * 0.5 + \
          np.clip((np.sin(XN * 200 + noise(cv.rng, 20, 1) * 6) - 0.6) * 2, 0, 1) * 0.3
    cv.mul(sheet * fib, 0.08)
    for x0 in (0.11, 0.81):
        roll = rrect(x0, 0.19, x0 + 0.08, 0.83, 0.035)
        cv.shape(roll, hgrad('#c8a86a', '#f2e2b4', x0, x0 + 0.05), bevel=0.035, depth=1.3, gloss=0.35, shadow=0.4)
        for y in (0.19, 0.83):
            cv.shape(ell(x0 + 0.04, y, 0.04, 0.014), '#8a6a3c', bevel=0.006, shadow=0, outline=0.5)
    # the drawn octopus
    cx, cy, s = 0.42, 0.44, 0.42
    mant = ellp(cx, cy - s * 0.17, s * 0.15, s * 0.19, 0)
    tent = Z()
    for a0 in (168, 146, 124, 102, 80, 58, 36, 14):
        curl = 75 if a0 > 91 else -75
        pts = []
        for i in range(12):
            t = i / 11.0
            r = s * (0.05 + 0.44 * t)
            th = math.radians(a0 + curl * t * t)
            pts.append((cx + r * math.cos(th), cy + r * math.sin(th) * 0.8))
        tent = union(tent, taper(pts, s * 0.1, s * 0.022))
    om = union(mant, tent, ell(cx, cy, s * 0.11, s * 0.07))
    cv.over('#8a4a26', om * 0.92)
    cv.over('#3a1c0c', inner_edge(om, 0.012) * 0.95)
    cv.over('#f2d8a8', ells([(cx - s * 0.06, cy - s * 0.1, s * 0.035, s * 0.03), (cx + s * 0.06, cy - s * 0.1, s * 0.035, s * 0.03)]))
    cv.over('#2a1408', ells([(cx - s * 0.06, cy - s * 0.1, s * 0.016, s * 0.022), (cx + s * 0.06, cy - s * 0.1, s * 0.016, s * 0.022)]))
    # the sprig of leaves
    stem = bez((0.70, 0.73), (0.64, 0.5), (0.73, 0.30))
    lm = taper(stem, 0.016, 0.008)
    for i, t in enumerate((0.25, 0.42, 0.58, 0.74, 0.9)):
        px, py = stem[int(t * (len(stem) - 1))]
        sg = -1 if i % 2 else 1
        lm = union(lm, X.leaf(px + sg * 0.045, py - 0.01, 0.13, -90 + sg * 50))
    lm = union(lm, X.leaf(0.735, 0.27, 0.12, -95))
    cv.shape(lm, '#2f8a6a', bevel=0.008, gloss=0.25, shadow=0.1, outline=0.6, ow=0.008)
    return fin(cv, 'azure')


@reg
def hz_tech_physic_gardens():
    cv = Canvas(70102)
    K.parchment(cv, '#cdb184')
    cx = 0.42
    cv.mul(blur(ell(cx + 0.06, 0.88, 0.22, 0.04), 0.02), 0.5)
    # herb sprigs growing from the jar (behind its rim)
    sm = Z()
    lm = Z()
    for (x0, x1, y1, bend) in ((cx - 0.05, cx - 0.15, 0.13, -0.06), (cx + 0.0, cx + 0.03, 0.07, 0.03), (cx + 0.06, cx + 0.16, 0.15, 0.05)):
        pts = bez((x0, 0.40), (x0 + bend, 0.26), (x1, y1))
        sm = union(sm, taper(pts, 0.02, 0.01))
        for j, t in enumerate((0.3, 0.5, 0.7, 0.88)):
            px, py = pts[int(t * (len(pts) - 1))]
            for sg in (-1, 1):
                lm = union(lm, X.leaf(px + sg * 0.035, py + 0.005, 0.085 - 0.012 * j, -90 + sg * 55))
        lm = union(lm, X.leaf(x1, y1 - 0.02, 0.07, -90))
    cv.shape(sm, '#5a8a32', bevel=0.006, shadow=0.15, outline=0.5)
    cv.shape(lm, '#56a83e', bevel=0.012, gloss=0.35, shadow=0.15, outline=0.55, ow=0.008)
    # the albarello
    pts = cr([(cx - 0.165, 0.44), (cx - 0.14, 0.56), (cx - 0.13, 0.66), (cx - 0.14, 0.77), (cx - 0.17, 0.87)], 5) + \
        cr([(cx + 0.17, 0.87), (cx + 0.14, 0.77), (cx + 0.13, 0.66), (cx + 0.14, 0.56), (cx + 0.165, 0.44)], 5)
    jar = union(poly(pts), rect(cx - 0.135, 0.40, cx + 0.135, 0.45), ell(cx, 0.87, 0.17, 0.025))
    cv.shape(jar, hgrad('#c8d2de', '#ffffff', cx - 0.2, cx - 0.02), bevel=0.06, depth=1.2, gloss=0.55, shadow=0.45)
    blue = '#2552a8'
    bands = union(rect(cx - 0.2, 0.46, cx + 0.2, 0.50), rect(cx - 0.2, 0.80, cx + 0.2, 0.835))
    wav = line([(cx - 0.15 + 0.3 * i / 30.0, 0.65 + 0.03 * math.sin(i * 0.9)) for i in range(31)], 0.022)
    dots = ells([(cx - 0.1 + 0.1 * k, 0.58, 0.016, 0.016) for k in range(3)] + [(cx - 0.05 + 0.1 * k, 0.72, 0.016, 0.016) for k in range(2)])
    cv.over(blue, union(bands, wav, dots) * jar * 0.92)
    cv.add('#ffffff', jar * rect(cx - 0.11, 0.47, cx - 0.085, 0.82, soft=3) * 0.45)
    cv.shape(ell(cx, 0.405, 0.14, 0.03), '#e8ecf2', bevel=0.01, gloss=0.5, shadow=0, outline=0.55)
    cv.shape(ell(cx, 0.405, 0.115, 0.02), '#4a3020', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    # the trowel leaning on the jar
    cv.shape(line([(0.625, 0.52), (0.71, 0.70)], 0.04), '#9a6434', bevel=0.012, gloss=0.4, shadow=0.35)
    cv.shape(line([(0.70, 0.68), (0.725, 0.73)], 0.03), '#c8ccd2', bevel=0.008, gloss=0.6, shadow=0.2)
    blade = poly([(0.70, 0.72), (0.77, 0.69), (0.84, 0.80), (0.83, 0.90), (0.72, 0.82)])
    cv.shape(blade, hgrad('#e6eaee', '#8a949e', 0.70, 0.86), bevel=0.012, gloss=0.6, shadow=0.4)
    return fin(cv, 'azure')


@reg
def hz_tech_scientific_expeditions():
    cv = Canvas(70103)
    K.parchment(cv, '#b48c56')
    paper = rot(rect(0.13, 0.11, 0.87, 0.89), 6, 0.5, 0.5)
    shp(cv, paper, '#f3ead2', bv=0.008, gloss=0.05, sh=0.4, ol=0.45)
    # the pressed fern
    rach = bez((0.24, 0.88), (0.30, 0.42), (0.80, 0.14), 30)
    fm = taper(rach, 0.018, 0.006)
    for i in range(2, 29, 2):
        t = i / 30.0
        px, py = rach[i]
        qx, qy = rach[i + 1]
        ang = math.degrees(math.atan2(qy - py, qx - px))
        Lp = 0.18 * (1 - t) + 0.035
        for sg in (-1, 1):
            a = ang + sg * 70
            ex, ey = px + math.cos(math.radians(a)) * Lp / 2, py + math.sin(math.radians(a)) * Lp / 2
            fm = union(fm, ellp(ex, ey, Lp / 2, Lp * 0.17, a))
    cv.shape(fm, '#4e8a3a', bevel=0.005, gloss=0.15, shadow=0.12, outline=0.45, ow=0.006)
    # the sextant
    brass = '#d8a838'
    px, py, R = 0.47, 0.22, 0.52
    a0, a1 = 63, 117
    E0 = (px + R * math.cos(math.radians(a0)), py + R * math.sin(math.radians(a0)))
    E1 = (px + R * math.cos(math.radians(a1)), py + R * math.sin(math.radians(a1)))
    frame = union(line([(px, py), E0], 0.04), line([(px, py), E1], 0.04),
                  line([(px + 0.14 * math.cos(math.radians(a1)) / 0.47 * 0.9, 0.52), (0.62, 0.52)], 0.03),
                  ring(px, 0.50, 0.055, 0.055, 0.024))
    cv.shape(frame, brass, bevel=0.012, gloss=0.6, shadow=0.45, outline=0.6)
    arcm = arc(px, py, R, R, a0 - 2, a1 + 2, 0.06)
    cv.shape(arcm, brass, bevel=0.016, gloss=0.6, shadow=0.45, outline=0.6)
    cv.shape(arc(px, py, R + 0.005, R + 0.005, a0, a1, 0.022), '#f4ecd8', bevel=0.004, shadow=0, outline=0.4)
    tm = Z()
    for k in range(13):
        a = math.radians(a0 + 2 + (a1 - a0 - 4) * k / 12.0)
        tm = union(tm, line([(px + (R - 0.004) * math.cos(a), py + (R - 0.004) * math.sin(a)),
                             (px + (R + 0.014) * math.cos(a), py + (R + 0.014) * math.sin(a))], 0.005, round_caps=False))
    cv.over('#3a2a10', tm * 0.8)
    ai = math.radians(97)
    IE = (px + (R + 0.02) * math.cos(ai), py + (R + 0.02) * math.sin(ai))
    cv.shape(line([(px, py), IE], 0.03), '#b07a20', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rot(rect(IE[0] - 0.035, IE[1] - 0.02, IE[0] + 0.035, IE[1] + 0.02), -7, IE[0], IE[1]), '#b07a20', bevel=0.008, gloss=0.6, shadow=0.2)
    cv.shape(rrect(px - 0.05, py - 0.075, px + 0.05, py + 0.005, 0.01), '#cfe2f2', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.6)
    cv.shape(rrect(0.27, 0.38, 0.33, 0.45, 0.006), '#cfe2f2', bevel=0.008, gloss=0.8, shadow=0.3, outline=0.6)
    tube = rrect(0.47, 0.375, 0.80, 0.425, 0.02)
    cv.shape(tube, vgrad('#f2d070', '#9a6a18', 0.375, 0.425), bevel=0.014, gloss=0.7, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.76, 0.365, 0.82, 0.435, 0.01), '#8a5a14', bevel=0.01, gloss=0.5, shadow=0.1)
    cv.shape(ell(px, py, 0.022), '#f8e0a0', bevel=0.008, gloss=0.8, shadow=0, outline=0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_radiometric_dating():
    cv = Canvas(70104)
    K.interior(cv, '#121a24', '#34506a')
    cx = 0.5
    upper = union(ell(cx, 0.31, 0.19, 0.16), poly([(cx - 0.17, 0.36), (cx - 0.025, 0.49), (cx + 0.025, 0.49), (cx + 0.17, 0.36)]))
    lower = union(ell(cx, 0.69, 0.19, 0.16), poly([(cx - 0.17, 0.64), (cx - 0.025, 0.51), (cx + 0.025, 0.51), (cx + 0.17, 0.64)]))
    neck = rect(cx - 0.025, 0.47, cx + 0.025, 0.53)
    G = union(upper, lower, neck)
    cv.over('#0c141c', G * 0.35)
    # grey stone in the lower bulb
    mound = inter(lower, poly([(cx - 0.3, 0.86), (cx - 0.2, 0.74), (cx - 0.06, 0.64), (cx, 0.62), (cx + 0.06, 0.64), (cx + 0.2, 0.74), (cx + 0.3, 0.86)]))
    cv.shape(mound, vgrad('#9aa2ac', '#4a525c', 0.62, 0.86), bevel=0.02, gloss=0.2, shadow=0, outline=0.3)
    peb = ells([(cx + (cv.rng.random() - 0.5) * 0.26, 0.70 + cv.rng.random() * 0.12, 0.012 + 0.012 * cv.rng.random(), 0.01 + 0.008 * cv.rng.random()) for _ in range(14)])
    cv.over('#5a626c', peb * mound * 0.8)
    # glowing atoms in the upper bulb
    cv.glow(upper, '#3aff6a', 0.05, 0.25)
    for (x, y, r) in ((cx - 0.08, 0.36, 0.03), (cx + 0.08, 0.35, 0.03), (cx, 0.24, 0.032), (cx, 0.41, 0.025), (cx - 0.1, 0.25, 0.022), (cx + 0.1, 0.24, 0.022)):
        atom_dot(cv, x, y, r)
    for (y, c) in ((0.48, '#9aff8a'), (0.535, '#b8d8a8'), (0.585, '#a8b0b4')):
        cv.shape(ell(cx, y, 0.011), c, bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    glassy(cv, G, '#d8f0ff', a=0.12, edge=0.5, ol=0.6, spec=union(rect(cx - 0.14, 0.2, cx - 0.115, 0.36, soft=2), rect(cx - 0.14, 0.62, cx - 0.115, 0.76, soft=2)))
    # wooden ends and posts
    wood = '#8a5530'
    cv.shape(union(rect(0.255, 0.13, 0.285, 0.87), rect(0.715, 0.13, 0.745, 0.87)), hgrad('#a86a3a', '#5a3418', 0.25, 0.75), bevel=0.01, gloss=0.4, shadow=0.35)
    for (y0, y1) in ((0.07, 0.15), (0.85, 0.93)):
        cv.shape(rrect(0.2, y0, 0.8, y1, 0.02), wood, bevel=0.02, gloss=0.4, shadow=0.4)
    return fin(cv, 'azure')


@reg
def hz_tech_plate_tectonics():
    cv = Canvas(70105)
    K.interior(cv, '#0a1222', '#26406a')
    cx, cy, r = 0.5, 0.5, 0.32
    globe = ell(cx, cy, r)
    cv.glow(globe, '#ff5a1a', 0.05, 0.9)
    cv.shape(globe, rgrad(cx, cy, r, '#fff070', '#d0300c'), bevel=0.02, gloss=0.3, shadow=0.3)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(-0.5 * dx - 0.6 * dy + 0.65 * nz, 0, 1)
    n = noise(cv.rng, 4.5, 4)
    land = np.clip((n - 0.53) * 10, 0, 1)
    oc = vgrad('#3a86d8', '#1c4c9a', 0.2, 0.8)
    lc = C('#9a7440') * (1 - land[..., None] * 0) * 0.6 + C('#5a8a3a') * 0.4 * (n[..., None] * 1.3)
    T = oc * (1 - land[..., None]) + np.clip(lc, 0, 1) * land[..., None]
    T = np.clip(T * (0.3 + 0.9 * lam[..., None]), 0, 1)
    ys = np.linspace(0.15, 0.85, 11)
    xk = cx + np.array([0, 0.03, -0.02, 0.035, -0.03, 0.02, -0.035, 0.03, -0.02, 0.025, 0])
    xs = np.interp(YN, ys, xk)
    sd = blur((XN < xs).astype(np.float32), 0.002)
    off = int(round(0.035 * U))
    for (half, sgn) in ((globe * sd, -1), (globe * (1 - sd), 1)):
        hm = np.roll(half, sgn * off, axis=1)
        Th = np.roll(T, sgn * off, axis=1)
        cv.shape(hm, Th, bevel=0.012, gloss=0.25, shadow=0.35, outline=0.6, grad=0)
    am = union(arrow_m(0.40, 0.5, 0.25, 0.5, 0.03, 0.045), arrow_m(0.60, 0.5, 0.75, 0.5, 0.03, 0.045))
    cv.shape(am, '#fff2c8', bevel=0.01, gloss=0.5, shadow=0.4, outline=0.8)
    return fin(cv, 'azure')


@reg
def hz_tech_conservation_biology():
    cv = Canvas(70106)
    cv.fill(rgrad(0.5, 0.42, 0.75, '#f4f6e0', '#a4bc88'))
    hand = '#3d8a58'
    # the hand seen from the side: forearm from lower left, palm up, fingers curling up on the right
    arm_ = poly([(-0.05, 0.86), (0.08, 0.76), (0.30, 0.68), (0.36, 0.80), (0.14, 0.92), (0.0, 1.05)])
    cv.shape(arm_, darken(hand, 0.12), bevel=0.05, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(poly([(0.0, 0.99), (0.12, 0.88), (0.17, 0.96), (0.05, 1.05)]), '#e8e2d0', bevel=0.02, gloss=0.2, shadow=0.2, outline=0.6)
    fingers = []
    for k, (y0, tip) in enumerate(((0.66, (0.80, 0.52)), (0.68, (0.82, 0.57)), (0.70, (0.83, 0.62)), (0.72, (0.82, 0.67)))):
        pts = bez((0.60, y0 + 0.02), (0.80, y0 + 0.06), tip, 12)
        fingers.append((taper(pts, 0.075, 0.055), k))
    for (fm, k) in fingers:
        cv.shape(fm, darken(hand, 0.22 - 0.06 * k), bevel=0.025, gloss=0.3, shadow=0.2, outline=0.6)
    palm = union(poly(cr([(0.26, 0.66), (0.40, 0.64), (0.56, 0.64), (0.68, 0.68), (0.66, 0.78), (0.50, 0.81), (0.34, 0.79), (0.26, 0.74)], 4, True)))
    cv.shape(palm, hand, bevel=0.05, gloss=0.35, shadow=0.35, outline=0.65)
    cv.shape(ellp(0.48, 0.665, 0.17, 0.03, 0), darken(hand, 0.25), bevel=0.02, depth=-0.8, gloss=0.1, shadow=0, outline=0.3)
    # sprout from the seed
    stem = bez((0.47, 0.62), (0.44, 0.45), (0.48, 0.31))
    cv.shape(taper(stem, 0.024, 0.016), '#7ec43e', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.6)
    lv = union(X.leaf(0.40, 0.29, 0.17, -160), X.leaf(0.56, 0.27, 0.17, -20))
    cv.shape(lv, '#9ade4a', bevel=0.014, gloss=0.45, shadow=0.25, outline=0.6, ow=0.008)
    cv.over('#5aa02a', union(line([(0.34, 0.30), (0.46, 0.31)], 0.006), line([(0.49, 0.30), (0.63, 0.26)], 0.006)) * lv * 0.7)
    cv.shape(ellp(0.47, 0.635, 0.065, 0.04, -10), '#8a5428', bevel=0.02, gloss=0.5, shadow=0.3, outline=0.6)
    cv.over('#c08a50', ellp(0.45, 0.62, 0.025, 0.012, -10) * 0.8)
    # the thumb, closing over the seed from the near side
    th = taper(bez((0.30, 0.72), (0.30, 0.62), (0.38, 0.58), 12), 0.075, 0.055)
    cv.shape(th, lighten(hand, 0.06), bevel=0.025, gloss=0.35, shadow=0.3, outline=0.65)
    # the red tag tied to the stem
    cv.shape(sline([(0.455, 0.47), (0.36, 0.45), (0.27, 0.47)], 0.006), '#f2ead8', bevel=0.002, shadow=0.2, outline=0.5)
    tag = rot(union(rrect(0.13, 0.43, 0.27, 0.52, 0.008), poly([(0.27, 0.43), (0.30, 0.475), (0.27, 0.52)])), 12, 0.21, 0.475)
    cv.shape(sub(tag, ell(0.275, 0.475, 0.011)), '#d83228', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.65)
    return fin(cv, 'azure')


@reg
def hz_tech_carbon_capture():
    cv = Canvas(70107)
    cv.fill(vgrad('#a8c4da', '#eef2f4'))
    # flow lines from cloud to fan, and from fan to cube
    fl = Z()
    for (p0, p1, p2) in (((0.30, 0.18), (0.42, 0.20), (0.48, 0.38)), ((0.36, 0.34), (0.40, 0.42), (0.44, 0.46)), ((0.18, 0.42), (0.30, 0.52), (0.40, 0.56))):
        fl = union(fl, taper(bez(p0, p1, p2), 0.03, 0.008))
    cv.over('#6a7078', fl * 0.75)
    cl = ells([(0.12, 0.30, 0.09, 0.07), (0.22, 0.22, 0.11, 0.09), (0.33, 0.27, 0.08, 0.07), (0.25, 0.33, 0.12, 0.06), (0.14, 0.2, 0.06, 0.05)])
    cv.shape(cl, vgrad('#9ca2aa', '#4a5058', 0.12, 0.4), bevel=0.05, gloss=0.15, shadow=0.3, outline=0.5)
    # fan
    fx, fy, fr = 0.55, 0.53, 0.19
    cv.shape(ell(fx, fy, fr), '#232a32', bevel=0.02, depth=-1, shadow=0.4, outline=0.6)
    bl = Z()
    for k in range(5):
        a = k * 72
        b = rot(ellp(fx + 0.085, fy - 0.02, 0.085, 0.04, 25), a, fx, fy)
        bl = union(bl, b)
    cv.shape(bl, '#c8d2dc', bevel=0.016, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(ell(fx, fy, 0.04), '#6a7682', bevel=0.016, gloss=0.6, shadow=0.2, outline=0.6)
    cv.shape(ring(fx, fy, fr, fr, 0.05), agrad('#e8eef2', '#6a7886', 55), bevel=0.022, gloss=0.6, shadow=0.35, outline=0.6)
    # white stone cube
    x, y, s = 0.78, 0.76, 0.12
    top = poly([(x, y - s * 0.95), (x + s, y - s * 0.45), (x, y + s * 0.05 - s * 0.0), (x - s, y - s * 0.45)])
    left = poly([(x - s, y - s * 0.45), (x, y + s * 0.05), (x, y + s * 1.05), (x - s, y + s * 0.55)])
    right = poly([(x + s, y - s * 0.45), (x, y + s * 0.05), (x, y + s * 1.05), (x + s, y + s * 0.55)])
    cv.mul(blur(shift(union(top, left, right), 0.02, 0.025), 0.02), 0.35)
    cv.shape(left, '#dcd8ce', bevel=0.008, gloss=0.2, shadow=0, outline=0.55)
    cv.shape(right, '#b4aea2', bevel=0.008, gloss=0.2, shadow=0, outline=0.55)
    cv.shape(top, '#fbfaf6', bevel=0.008, gloss=0.3, shadow=0, outline=0.55)
    sp = ells([(0.70, 0.62, 0.012, 0.012), (0.66, 0.66, 0.009, 0.009), (0.73, 0.57, 0.008, 0.008)])
    cv.shape(sp, '#f6f4ee', bevel=0.004, shadow=0.2, outline=0.5)
    return fin(cv, 'azure')


@reg
def hz_tech_de_extinction():
    cv = Canvas(70108)
    K.interior(cv, '#0a1422', '#24466e')
    cv.glow(rect(0.48, 0.08, 0.68, 0.58), '#2a8cff', 0.08, 0.5)
    # fossil tusk
    cl = bez((0.12, 0.88), (0.24, 0.52), (0.58, 0.63), 30)
    tm = taper(cl, 0.19, 0.04)
    cv.shape(tm, hgrad('#c8b48c', '#f2e8d0', 0.1, 0.6), bevel=0.04, gloss=0.35, shadow=0.45, outline=0.65)
    bands = Z()
    for t in (0.12, 0.26, 0.4, 0.55, 0.7):
        i = int(t * 30)
        px, py = cl[i]
        qx, qy = cl[i + 1]
        a = math.degrees(math.atan2(qy - py, qx - px))
        bands = union(bands, rot(rect(px - 0.004, py - 0.08, px + 0.004, py + 0.08), -a, px, py))
    cv.over('#8a6a44', bands * tm * 0.55)
    cv.over('#6a4a2a', tm * np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * 0.5)
    cv.shape(ellp(0.12, 0.88, 0.085, 0.06, -30), '#7a5a3a', bevel=0.012, gloss=0.2, shadow=0, outline=0.6)
    # the helix rising from its tip
    cv.glow(ell(0.58, 0.62, 0.05), '#7fd8ff', 0.05, 0.9)
    X.helix(cv, 0.60, 0.35, s=0.56, c1='#3aa8ff', c2='#9ae8ff', rung='#e8f6ff', ang=-6)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
@reg
def hz_root_cutters_garden():
    cv = Canvas(70201)
    K.sky(cv, 'noon', horizon=0.56, clouds=0.2, sun=(0.82, 0.16, 0.06, '#fff4c8'))
    K.hills(cv, 0.50, '#8a9a5a', amp=0.03)
    cv.over(vgrad('#c88a52', '#7a4a2a', 0.56, 1.0), band(0.56, 1.1))
    # plants behind the wall
    fen = Z()
    for (p0, p2) in (((0.62, 0.62), (0.63, 0.16)), ((0.62, 0.62), (0.70, 0.26)), ((0.62, 0.62), (0.55, 0.28))):
        fen = union(fen, line([p0, p2], 0.014))
    fr = Z()
    for k in range(16):
        y = 0.56 - k * 0.022
        sg = 1 if k % 2 else -1
        fr = union(fr, line([(0.62, y), (0.62 + sg * (0.05 + 0.03 * cv.rng.random()), y - 0.04)], 0.006))
    cv.shape(union(fen, fr), '#6aa83a', bevel=0.004, shadow=0.15, outline=0.45, ow=0.006)
    umb = Z()
    for (ux, uy, ur) in ((0.63, 0.15, 0.085), (0.71, 0.25, 0.06), (0.545, 0.27, 0.06)):
        for k in range(7):
            a = math.radians(200 + k * 140 / 6.0)
            ex, ey = ux + ur * math.cos(a), uy + 0.04 + ur * 0.55 * math.sin(a) + 0.02
            umb = union(umb, line([(ux, uy + 0.05), (ex, uy)], 0.006), ell(ex, uy - 0.005, 0.016, 0.012))
    cv.shape(umb, '#f0c824', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.5, ow=0.006)
    # poppy
    cv.shape(union(sline([(0.30, 0.58), (0.28, 0.40), (0.30, 0.24)], 0.014), sline([(0.30, 0.5), (0.38, 0.42), (0.40, 0.36)], 0.01)), '#6a9a6a', bevel=0.004, shadow=0.15, outline=0.45)
    cv.shape(ellp(0.40, 0.35, 0.018, 0.028, 25), '#7a9a5a', bevel=0.006, shadow=0.1, outline=0.5)
    pet = union(ell(0.25, 0.21, 0.06, 0.055), ell(0.35, 0.21, 0.06, 0.055), ell(0.30, 0.17, 0.065, 0.06), ell(0.30, 0.25, 0.06, 0.04))
    cv.shape(pet, '#e02a1c', bevel=0.02, gloss=0.35, shadow=0.25, outline=0.6)
    cv.shape(ell(0.30, 0.215, 0.024), '#1a1414', bevel=0.008, gloss=0.4, shadow=0, outline=0.4)
    cv.shape(ells([(0.24, 0.56, 0.05, 0.03), (0.34, 0.55, 0.045, 0.028), (0.8, 0.53, 0.07, 0.05), (0.86, 0.5, 0.05, 0.05), (0.75, 0.5, 0.05, 0.04)]), '#7a9a7a', bevel=0.02, gloss=0.2, shadow=0.2, outline=0.45)
    # the walled bed
    cv.shape(rect(0.10, 0.535, 0.90, 0.58), '#4a2e1a', bevel=0.006, shadow=0, outline=0.3)
    wall = rect(0.08, 0.58, 0.92, 0.74)
    cv.shape(wall, vgrad('#d89a62', '#a8683a', 0.58, 0.74), bevel=0.012, gloss=0.15, shadow=0.4)
    jl = [((0.08, 0.64), (0.92, 0.64)), ((0.08, 0.69), (0.92, 0.69))]
    for r_, y0, y1 in ((0, 0.6, 0.64), (1, 0.64, 0.69), (0, 0.69, 0.74)):
        for k in range(6):
            x = 0.08 + (k + 0.5 * r_) * 0.15
            jl.append(((x, y0), (x, y1)))
    cv.mul(lines(jl, 0.006) * wall, 0.3)
    cv.shape(rect(0.07, 0.575, 0.93, 0.605), '#e8c08a', bevel=0.008, gloss=0.3, shadow=0.3)
    # mandrake root and bronze knife on the earth
    cv.mul(blur(ell(0.38, 0.86, 0.17, 0.035), 0.012), 0.4)
    rt = union(ellp(0.36, 0.82, 0.10, 0.045, 12), sline([(0.43, 0.84), (0.52, 0.86), (0.6, 0.85)], 0.032),
               sline([(0.42, 0.82), (0.52, 0.80), (0.59, 0.77)], 0.028), line([(0.6, 0.85), (0.66, 0.87)], 0.008), line([(0.59, 0.77), (0.64, 0.75)], 0.008))
    cv.shape(rt, '#d0aa78', bevel=0.016, gloss=0.3, shadow=0.35, outline=0.6)
    cv.mul(union(arc(0.36, 0.82, 0.05, 0.03, 250, 290, 0.005), arc(0.32, 0.83, 0.04, 0.03, 250, 290, 0.005)) * rt, 0.3)
    lvs = union(X.leaf(0.24, 0.78, 0.11, -150), X.leaf(0.25, 0.83, 0.1, 170), X.leaf(0.27, 0.75, 0.09, -120))
    cv.shape(lvs, '#3f7a2a', bevel=0.008, gloss=0.3, shadow=0.25, outline=0.55)
    kb = poly([(0.66, 0.92), (0.80, 0.84), (0.90, 0.80), (0.86, 0.86), (0.70, 0.95)])
    cv.shape(kb, hgrad('#f6c870', '#a8641e', 0.66, 0.90), bevel=0.012, gloss=0.7, shadow=0.45, outline=0.65)
    cv.shape(line([(0.58, 0.965), (0.67, 0.935)], 0.036), '#5a3a20', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.65)
    return fin(cv, 'bronze')


@reg
def hz_herbarium():
    cv = Canvas(70202)
    K.interior(cv, '#24160c', '#6a4628', cx=0.45, cy=0.35)
    cv.mul(lines([((x, 0), (x, 1)) for x in np.arange(0.0, 1.01, 0.12)], 0.006), 0.25)
    # the stack of press boards (behind, right)
    x0, x1, base, ox, oy = 0.46, 0.86, 0.90, 0.06, -0.06
    y = base
    for k in range(5):
        h = 0.05
        front = rect(x0, y - h, x1, y)
        cv.shape(front, '#7a4a26', bevel=0.008, gloss=0.25, shadow=0.35 if k == 0 else 0.1)
        cv.mul(lines([((x0, y - h * 0.5 + 0.004 * j), (x1, y - h * 0.5 + 0.004 * j)) for j in (-1, 1)], 0.002) * front, 0.2)
        side = poly([(x1, y - h), (x1 + ox, y - h + oy), (x1 + ox, y + oy), (x1, y)])
        cv.shape(side, '#5a3418', bevel=0.004, shadow=0, outline=0.5)
        y -= h
        if k < 4:
            pap = rect(x0 + 0.01, y - 0.022, x1 - 0.005, y)
            cv.shape(pap, '#d8ccb0' if k % 2 else '#a8a090', bevel=0.004, shadow=0, outline=0.4)
            cv.shape(poly([(x1 - 0.005, y - 0.022), (x1 + ox - 0.005, y - 0.022 + oy), (x1 + ox - 0.005, y + oy), (x1 - 0.005, y)]), '#9a9080', bevel=0.002, shadow=0, outline=0.4)
            y -= 0.022
    top = poly([(x0, y), (x0 + ox, y + oy), (x1 + ox, y + oy), (x1, y)])
    cv.shape(top, '#9a6438', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    for sx in (0.56, 0.78):
        st = union(rect(sx - 0.022, y, sx + 0.022, base), poly([(sx - 0.022, y), (sx - 0.022 + ox, y + oy), (sx + 0.022 + ox, y + oy), (sx + 0.022, y)]))
        cv.shape(st, '#3a2010', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
        cv.shape(ring(sx, y + 0.15, 0.03, 0.026, 0.01), '#e0b050', bevel=0.004, gloss=0.7, shadow=0.2, outline=0.5)
    # the herbarium sheet in front
    sh_ = rect(0.10, 0.08, 0.56, 0.90)
    shp(cv, sh_, '#f2ead2', bv=0.006, gloss=0.05, sh=0.5, ol=0.5)
    stem = bez((0.31, 0.80), (0.27, 0.5), (0.33, 0.24))
    pm = taper(stem, 0.016, 0.01)
    for i, t in enumerate((0.15, 0.3, 0.45, 0.6, 0.74)):
        px, py = stem[int(t * (len(stem) - 1))]
        sg = 1 if i % 2 else -1
        pm = union(pm, X.leaf(px + sg * 0.055, py - 0.01, 0.12 - 0.01 * i, -90 + sg * 60))
    pm = union(pm, line([(0.31, 0.80), (0.27, 0.86)], 0.006), line([(0.31, 0.80), (0.34, 0.86)], 0.006), line([(0.31, 0.80), (0.31, 0.87)], 0.006))
    cv.shape(pm, '#7c9a58', bevel=0.006, gloss=0.1, shadow=0.15, outline=0.45, ow=0.006)
    fl = Z()
    for (fx, fy, fr) in ((0.33, 0.20, 0.05), (0.22, 0.27, 0.042), (0.43, 0.28, 0.042)):
        for k in range(5):
            a = math.radians(-90 + k * 72)
            fl = union(fl, ellp(fx + fr * 0.55 * math.cos(a), fy + fr * 0.55 * math.sin(a), fr * 0.5, fr * 0.3, math.degrees(a)))
    fl = union(fl, line([(0.31, 0.32), (0.22, 0.27)], 0.008), line([(0.32, 0.31), (0.43, 0.28)], 0.008))
    cv.shape(fl, '#8a64b8', bevel=0.008, gloss=0.25, shadow=0.15, outline=0.5, ow=0.006)
    cv.over('#f0d870', ells([(0.33, 0.20, 0.012, 0.012), (0.22, 0.27, 0.01, 0.01), (0.43, 0.28, 0.01, 0.01)]))
    tape = union(rot(rect(0.25, 0.56, 0.37, 0.585), 12, 0.31, 0.57), rot(rect(0.24, 0.40, 0.36, 0.425), -10, 0.30, 0.41), rect(0.26, 0.74, 0.37, 0.765))
    cv.over('#fffaf0', tape * 0.85)
    cv.over('#9a8a6a', inner_edge(tape, 0.006) * 0.5)
    lab = rect(0.38, 0.74, 0.54, 0.86)
    shp(cv, lab, '#f8f4e6', bv=0.004, gloss=0.05, sh=0.15, ol=0.55)
    cv.over('#3a2a20', lines([((0.40, 0.77), (0.52, 0.77)), ((0.40, 0.80), (0.50, 0.80)), ((0.40, 0.83), (0.48, 0.83))], 0.007) * 0.75)
    return fin(cv, 'bronze')


@reg
def hz_acclimatization_garden():
    cv = Canvas(70203)
    K.sky(cv, 'day', horizon=0.62, clouds=0.3)
    K.hills(cv, 0.56, '#3f7a3a', amp=0.03)
    cv.over(vgrad('#78a84a', '#3a6a2a', 0.78, 1.0), band(0.78, 1.1))
    # crate
    cr_ = rect(0.12, 0.64, 0.68, 0.92)
    cv.shape(cr_, '#b0824e', bevel=0.012, gloss=0.25, shadow=0.45)
    cv.mul(lines([((0.12, y), (0.68, y)) for y in (0.71, 0.78, 0.85)], 0.006) * cr_, 0.4)
    cv.shape(union(rect(0.12, 0.64, 0.17, 0.92), rect(0.63, 0.64, 0.68, 0.92), line([(0.17, 0.66), (0.63, 0.90)], 0.035)), '#8a5e32', bevel=0.008, gloss=0.25, shadow=0.2)
    # the Wardian case
    cv.shape(rect(0.14, 0.56, 0.66, 0.645), '#6a4426', bevel=0.01, gloss=0.3, shadow=0.3)
    inner = union(rect(0.16, 0.33, 0.64, 0.56), poly([(0.15, 0.335), (0.40, 0.17), (0.65, 0.335)]))
    cv.over('#2a3a30', inner * 0.25)
    cv.shape(rect(0.17, 0.51, 0.63, 0.56), '#4a3020', bevel=0.004, shadow=0, outline=0.3)
    tm_ = []
    for k in range(9):
        a = cv.rng.random() * 2 * math.pi
        rr = 0.11 * cv.rng.random()
        tm_.append((0.40 + math.cos(a) * rr * 1.2, 0.40 + math.sin(a) * rr * 0.8, 0.07, 0.055))
    bush = ells(tm_)
    cv.shape(line([(0.40, 0.53), (0.40, 0.42)], 0.016), '#5a3a20', bevel=0.004, shadow=0)
    cv.shape(bush, '#3f9a3a', bevel=0.03, gloss=0.3, shadow=0.25, outline=0.5)
    lf = Z()
    for _ in range(14):
        x, y = 0.40 + (cv.rng.random() - 0.5) * 0.3, 0.40 + (cv.rng.random() - 0.5) * 0.16
        lf = union(lf, X.leaf(x, y, 0.045, cv.rng.random() * 360))
    cv.shape(lf * bush, '#7ad05a', bevel=0.006, gloss=0.6, shadow=0, outline=0.35, ow=0.005)
    glassy(cv, inner, '#e0f6ff', a=0.16, edge=0.0, ol=0.0)
    cv.add('#ffffff', inner * lines([((0.20, 0.52), (0.30, 0.36)), ((0.46, 0.53), (0.56, 0.37)), ((0.27, 0.30), (0.36, 0.24))], 0.02, soft=2) * 0.35)
    fr = union(rect(0.155, 0.33, 0.175, 0.56), rect(0.625, 0.33, 0.645, 0.56), rect(0.39, 0.25, 0.41, 0.56), rect(0.15, 0.325, 0.65, 0.345),
               line([(0.15, 0.335), (0.40, 0.17)], 0.02), line([(0.40, 0.17), (0.65, 0.335)], 0.02), rect(0.15, 0.445, 0.65, 0.455))
    cv.shape(fr, '#5a3a20', bevel=0.005, gloss=0.35, shadow=0.25, outline=0.5)
    cv.shape(ell(0.40, 0.16, 0.02), '#c89a40', bevel=0.008, gloss=0.6, shadow=0.2)
    # the llama peering over
    wool = '#f0e6d2'
    neck = poly([(0.80, 1.0), (0.94, 1.0), (0.88, 0.50), (0.81, 0.36), (0.74, 0.40)])
    cv.shape(neck, wool, bevel=0.03, gloss=0.2, shadow=0.35, outline=0.6)
    ears = union(ellp(0.775, 0.19, 0.018, 0.06, -15), ellp(0.825, 0.20, 0.018, 0.06, 15))
    cv.shape(ears, '#c8a888', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.6)
    head = union(ellp(0.78, 0.31, 0.07, 0.06, 0), ellp(0.70, 0.36, 0.06, 0.04, -20))
    cv.shape(head, wool, bevel=0.03, gloss=0.25, shadow=0.3, outline=0.6)
    cv.over('#8a6a50', ellp(0.665, 0.37, 0.022, 0.02, -20) * head * 0.8)
    cv.shape(ell(0.745, 0.29, 0.014), '#1a1410', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    cv.over('#5a4030', line([(0.66, 0.395), (0.70, 0.40)], 0.005) * 0.8)
    tex(cv, union(neck, head), 0.18, 70)
    return fin(cv, 'bronze')


@reg
def hz_radiocarbon_laboratory():
    cv = Canvas(70204)
    cv.fill(vgrad('#eef2f4', '#c4ced6', 0.0, 0.72))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.08, 0.72, 0.1)] + [((x, 0), (x, 0.72)) for x in np.arange(0.0, 1.01, 0.1)], 0.003), 0.1)
    cv.over(vgrad('#6a7480', '#3a424c', 0.72, 1.0), band(0.72, 1.1))
    cv.shape(band(0.71, 0.745), '#8a96a2', bevel=0.008, gloss=0.4, shadow=0.3)
    # rack
    cv.shape(union(rect(0.10, 0.12, 0.125, 0.72), rect(0.54, 0.12, 0.565, 0.72), rect(0.10, 0.12, 0.565, 0.14)), '#8a96a4', bevel=0.006, gloss=0.5, shadow=0.3)
    # dewar
    cv.shape(rrect(0.36, 0.48, 0.50, 0.72, 0.02), hgrad('#f2f4f6', '#8a96a2', 0.36, 0.5), bevel=0.02, gloss=0.6, shadow=0.35)
    # glass vacuum line
    gm = union(line([(0.06, 0.28), (0.60, 0.28)], 0.04), line([(0.20, 0.28), (0.20, 0.46)], 0.03), ell(0.20, 0.52, 0.065, 0.075),
               line([(0.40, 0.28), (0.40, 0.56)], 0.026), line([(0.46, 0.28), (0.46, 0.56)], 0.026), arc(0.43, 0.56, 0.03, 0.03, 0, 180, 0.026),
               line([(0.30, 0.20), (0.30, 0.28)], 0.03), ell(0.30, 0.18, 0.035, 0.035))
    cv.over('#8ac0e8', gm * 0.45)
    cv.over('#e8f6ff', inner_edge(gm, 0.008) * 0.8)
    cv.over('#1a3a5a', outer_line(gm, 0.004) * 0.7)
    cv.add('#ffffff', gm * band(0.265, 0.272) * 0.8)
    cv.shape(rrect(0.36, 0.48, 0.50, 0.53, 0.01), '#c8d0d8', bevel=0.008, gloss=0.5, shadow=0.2)
    for x in (0.13, 0.35, 0.52):
        cv.shape(union(rect(x - 0.012, 0.245, x + 0.012, 0.315), line([(x - 0.03, 0.235), (x + 0.03, 0.235)], 0.016)), '#f2f2ee', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.6)
    # counter with amber dial
    cv.shape(rrect(0.60, 0.40, 0.92, 0.72, 0.02), vgrad('#c8c2b2', '#8a8476', 0.40, 0.72), bevel=0.02, gloss=0.4, shadow=0.45)
    cv.glow(ell(0.71, 0.53, 0.07), '#ffb030', 0.04, 0.7)
    cv.shape(ell(0.71, 0.53, 0.075), '#3a3632', bevel=0.012, depth=-1, shadow=0, outline=0.6)
    cv.shape(ell(0.71, 0.53, 0.06), rgrad(0.70, 0.52, 0.07, '#ffe8a0', '#e88a18'), bevel=0.01, gloss=0.6, shadow=0, outline=0.4)
    tk = Z()
    for k in range(7):
        a = math.radians(200 + k * 140 / 6.0)
        tk = union(tk, line([(0.71 + 0.045 * math.cos(a), 0.53 + 0.045 * math.sin(a)), (0.71 + 0.056 * math.cos(a), 0.53 + 0.056 * math.sin(a))], 0.005, round_caps=False))
    cv.over('#5a3a10', tk * 0.8)
    cv.over('#1a1410', line([(0.71, 0.545), (0.745, 0.49)], 0.008))
    cv.shape(ell(0.86, 0.47, 0.014), '#ff4a3a', bevel=0.005, gloss=0.8, shadow=0, outline=0.5)
    cv.glow(ell(0.86, 0.47, 0.014), '#ff4a3a', 0.02, 0.6)
    cv.shape(ells([(0.67, 0.66, 0.016, 0.016), (0.75, 0.66, 0.016, 0.016)]), '#3a3a3a', bevel=0.006, gloss=0.5, shadow=0.2)
    cv.shape(rect(0.82, 0.57, 0.89, 0.68), '#2a3a2a', bevel=0.004, depth=-1, shadow=0)
    # charcoal lump
    ch = poly([(0.18, 0.78), (0.21, 0.70), (0.28, 0.67), (0.36, 0.69), (0.39, 0.75), (0.35, 0.81), (0.24, 0.82)])
    cv.shape(ch, '#1e1e22', bevel=0.02, gloss=0.6, shadow=0.45, outline=0.7)
    cv.add('#8a96a8', inter(ch, union(line([(0.22, 0.72), (0.30, 0.69)], 0.008), line([(0.30, 0.70), (0.35, 0.73)], 0.006))) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_seismograph_station():
    cv = Canvas(70205)
    K.interior(cv, '#26303c', '#5a6c80', cy=0.4)
    # frame behind the drum
    cv.shape(union(rect(0.24, 0.08, 0.28, 0.6), rect(0.72, 0.08, 0.76, 0.6), rect(0.22, 0.07, 0.78, 0.12)), '#4a5562', bevel=0.01, gloss=0.4, shadow=0.35)
    cv.shape(line([(0.5, 0.11), (0.5, 0.24)], 0.008), '#c8ccd2', bevel=0.003, shadow=0.2, outline=0.4)
    # plinth and supports
    cv.shape(rect(0.06, 0.82, 0.94, 0.92), '#3a4048', bevel=0.012, gloss=0.3, shadow=0.4)
    cv.shape(union(rect(0.10, 0.60, 0.15, 0.83), rect(0.85, 0.60, 0.90, 0.83)), '#a8884a', bevel=0.01, gloss=0.5, shadow=0.3)
    # drum
    dm = rect(0.15, 0.50, 0.85, 0.78)
    cv.shape(dm, vgrad('#c8ccd0', '#c8ccd0', 0.5, 0.78), bevel=0.0, gloss=0, shadow=0.45)
    cv.over(vgrad('#9aa0a8', '#ffffff', 0.50, 0.60), dm * band(0.50, 0.60))
    cv.over('#fbfbf8', dm * band(0.60, 0.70))
    cv.over(vgrad('#ffffff', '#8a9098', 0.70, 0.78), dm * band(0.70, 0.78))
    tr = Z()
    for y in (0.555, 0.60, 0.69, 0.735):
        pts = [(0.16 + 0.68 * i / 60.0, y + (cv.rng.random() - 0.5) * 0.006) for i in range(61)]
        tr = union(tr, line(pts, 0.005))
    pts = []
    for i in range(70):
        x = 0.16 + 0.48 * i / 69.0
        amp = 0.004 if x < 0.36 else 0.075 * math.exp(-((x - 0.46) / 0.07) ** 2) + 0.01
        pts.append((x, 0.645 + amp * (1 if i % 2 else -1) * (0.6 + 0.4 * cv.rng.random())))
    tr = union(tr, line(pts, 0.009))
    cv.over('#14161a', tr * dm * 0.9)
    for x in (0.15, 0.85):
        cv.shape(ell(x, 0.64, 0.03, 0.145), '#c8a050', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    cv.shape(ell(0.85, 0.64, 0.012, 0.03), '#6a5428', bevel=0.004, shadow=0)
    # pendulum mass and pen arm
    cv.shape(line([(0.52, 0.34), (0.64, 0.645)], 0.012), '#2a2e34', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(ell(0.64, 0.645, 0.012), '#c83a2a', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    ms = rrect(0.38, 0.22, 0.62, 0.38, 0.03)
    cv.shape(ms, hgrad('#f2d07a', '#8a5e1c', 0.38, 0.62), bevel=0.035, gloss=0.7, shadow=0.45, outline=0.65)
    cv.mul(union(band(0.255, 0.262), band(0.335, 0.342)) * ms, 0.3)
    return fin(cv, 'steel')


def seed_jar(cv, x, base, w, h, seed, kind='round'):
    jm = rrect(x - w / 2, base - h, x + w / 2, base, w * 0.15)
    cv.over('#1a2a38', jm * 0.25)
    fill = jm * band(base - h * 0.72, 2)
    cv.shape(fill, seed, bevel=0.01, gloss=0.2, shadow=0, outline=0)
    es = []
    for _ in range(int(60 if ICON else 120)):
        es.append((x + (cv.rng.random() - 0.5) * w, base - cv.rng.random() * h * 0.72, w * 0.07, w * (0.05 if kind == 'round' else 0.09)))
    sm = ells(es) * fill
    cv.shape(sm, lighten(seed, 0.2), bevel=0.004, gloss=0.5, shadow=0, outline=0.35, ow=0.004)
    glassy(cv, jm, '#e8f4ff', a=0.1, edge=0.6, ol=0.6, spec=rect(x - w * 0.36, base - h * 0.9, x - w * 0.24, base - h * 0.1, soft=2))
    lid = rrect(x - w * 0.52, base - h - 0.04, x + w * 0.52, base - h + 0.008, 0.01)
    cv.shape(lid, vgrad('#e2e8ee', '#7a8692', base - h - 0.04, base - h), bevel=0.01, gloss=0.6, shadow=0.2, outline=0.6)
    cv.mul(lines([((x - w * 0.5, base - h - 0.028 + 0.01 * j), (x + w * 0.5, base - h - 0.028 + 0.01 * j)) for j in range(3)], 0.003) * lid, 0.3)
    return union(jm, lid)


def foil_packet(cv, x, base, w, h, ang=0.0):
    pm = rot(poly([(x - w / 2, base), (x - w / 2, base - h * 0.88), (x - w * 0.46, base - h), (x + w * 0.46, base - h), (x + w / 2, base - h * 0.88), (x + w / 2, base)]), ang, x, base)
    n = noise(cv.rng, 40, 2)
    col = np.clip(hgrad('#f4f6f8', '#7a8590', x - w / 2, x + w / 2) * (0.8 + 0.45 * n[..., None]), 0, 1)
    cv.shape(pm, col, bevel=0.014, gloss=0.7, shadow=0.35, outline=0.6)
    seal = rot(rect(x - w / 2, base - h, x + w / 2, base - h * 0.88), ang, x, base) * pm
    cv.mul(seal * np.clip(np.sin(XN * 300) * 2, 0, 1), 0.25)
    cv.mul(rot(lines([((x - w * 0.3, base - h * 0.7), (x + w * 0.1, base - h * 0.5)), ((x + w * 0.2, base - h * 0.3), (x - w * 0.1, base - h * 0.15))], 0.004), ang, x, base) * pm, 0.25)
    cv.shape(rot(rect(x - w * 0.3, base - h * 0.5, x + w * 0.3, base - h * 0.3), ang, x, base), '#f6f2e6', bevel=0.004, shadow=0, outline=0.4)
    return pm


@reg
def hz_seed_bank():
    cv = Canvas(70206)
    cv.fill(vgrad('#cfe2f0', '#86a6c0'))
    cv.mul(rects([(x, y, x + 0.16, y + 0.1) for x in np.arange(-0.02, 1.0, 0.18) for y in (0.08, 0.22)], soft=2), 0.12)
    cv.shape(band(0.32, 0.335), '#9aaab8', bevel=0.004, shadow=0.2, outline=0.3)
    fr = np.clip((noise(cv.rng, 18, 3) - 0.45) * 2.5, 0, 1)
    cv.over('#ffffff', fr * np.clip(np.maximum(np.abs(XN - 0.5) * 2, np.abs(YN - 0.5) * 2) - 0.55, 0, 1) * 1.6)
    # shelf
    cv.shape(band(0.70, 0.77), vgrad('#e8eef4', '#7a8a9a', 0.70, 0.77), bevel=0.012, gloss=0.6, shadow=0.5)
    cv.shape(union(rect(0.12, 0.77, 0.15, 0.92), rect(0.85, 0.77, 0.88, 0.92)), '#8a9aa8', bevel=0.006, gloss=0.4, shadow=0.3)
    items = Z()
    items = union(items, seed_jar(cv, 0.17, 0.70, 0.125, 0.28, '#d8a838'))
    items = union(items, foil_packet(cv, 0.335, 0.70, 0.14, 0.38, 2))
    items = union(items, seed_jar(cv, 0.50, 0.70, 0.125, 0.32, '#7a4428', 'long'))
    items = union(items, foil_packet(cv, 0.665, 0.70, 0.14, 0.34, -3))
    items = union(items, seed_jar(cv, 0.83, 0.70, 0.12, 0.26, '#e8c060'))
    # frost
    fm = np.clip((noise(cv.rng, 60, 2) - 0.5) * 3, 0, 1)
    cv.over('#ffffff', fm * union(band(0.69, 0.71), inner_edge(items, 0.02)) * 0.7)
    sparkles(cv, 18, 0.05, 0.3, 0.95, 0.75, '#ffffff', 0.002, 0.005, 0.8, 0.4)
    return fin(cv, 'steel')


@reg
def hz_wildlife_corridor():
    cv = Canvas(70207)
    K.sky(cv, 'day', horizon=0.5, clouds=0.25)
    K.mountains(cv, 0.47, '#5a7aaa', n=4, height=0.22, snow=True)
    K.hills(cv, 0.44, '#3a6a3a', amp=0.03)
    # far side seen through the arch
    cv.over(vgrad('#6a9a5a', '#3a6a3a', 0.5, 1.0), band(0.5, 1.1))
    road = poly([(0.47, 0.60), (0.53, 0.60), (0.98, 1.02), (0.02, 1.02)])
    cv.shape(road, vgrad('#7a8088', '#3e4248', 0.6, 1.0), bevel=0, shadow=0, outline=0.3)
    dash = Z()
    for k in range(6):
        t0, t1 = k / 6.0, k / 6.0 + 0.07
        y0, y1 = 0.60 + 0.42 * t0 ** 1.6, 0.60 + 0.42 * t1 ** 1.6
        w0, w1 = 0.003 + 0.012 * t0, 0.003 + 0.012 * t1
        dash = union(dash, poly([(0.5 - w0, y0), (0.5 + w0, y0), (0.5 + w1, y1), (0.5 - w1, y1)]))
    cv.over('#f6f2e0', dash)
    cv.over('#f0f0f0', union(line([(0.475, 0.6), (0.1, 1.02)], 0.008), line([(0.525, 0.6), (0.9, 1.02)], 0.008)) * 0.8)
    # the bridge face with its arch opening
    opening = union(ell(0.5, 0.66, 0.31, 0.12), rect(0.19, 0.66, 0.81, 1.1))
    face = sub(rect(XMIN - 0.1, 0.50, XMAX + 0.1, 1.1), opening)
    cv.shape(face, vgrad('#c8c6c0', '#8a8880', 0.5, 1.0), bevel=0.015, gloss=0.2, shadow=0.0, outline=0.6)
    cv.mul(opening * vmask(0.70, 0.54) * band(0.53, 0.75), 0.55)
    cv.mul(lines([((x, 0.53), (x, 1.0)) for x in (0.08, 0.92, -0.12, 1.12)], 0.006) * face, 0.25)
    # grassy deck with young trees
    deck = union(band(0.43, 0.52), ells([(x, 0.52, 0.04, 0.02) for x in np.arange(XMIN, XMAX, 0.06)]))
    cv.shape(deck, vgrad('#8ac85a', '#3a7a2a', 0.43, 0.53), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.5)
    for (x, s, kd) in ((0.12, 0.17, 'pine'), (0.25, 0.13, 'round'), (0.76, 0.14, 'round'), (0.89, 0.18, 'pine')):
        K.tree(cv, x, 0.47, s, kd, leaf='#2f7a2f' if kd == 'pine' else '#4f9a3a')
    if WIDE:
        for x in (-0.15, 1.05, 1.18):
            K.tree(cv, x, 0.47, 0.16, 'pine', leaf='#2f6a2f')
    # the deer crossing
    dc = '#a86a34'
    lg = lines([((0.43, 0.42), (0.425, 0.48)), ((0.455, 0.42), (0.46, 0.48)), ((0.55, 0.42), (0.54, 0.48)), ((0.575, 0.42), (0.585, 0.48))], 0.014)
    cv.shape(lg, darken(dc, 0.15), bevel=0.004, shadow=0.3, outline=0.55)
    bd = union(ellp(0.50, 0.40, 0.095, 0.042, 0), sline([(0.43, 0.39), (0.41, 0.33), (0.405, 0.30)], 0.03))
    cv.shape(bd, dc, bevel=0.02, gloss=0.3, shadow=0.3, outline=0.6)
    hm = union(ellp(0.395, 0.295, 0.03, 0.022, 20), ellp(0.415, 0.27, 0.01, 0.02, 30), ellp(0.385, 0.27, 0.01, 0.02, -20))
    cv.shape(hm, dc, bevel=0.01, gloss=0.3, shadow=0.2, outline=0.6)
    cv.over('#f6efe2', ellp(0.598, 0.39, 0.012, 0.015, 0))
    cv.over('#1a1410', ell(0.375, 0.305, 0.006))
    return fin(cv, 'steel')


@reg
def hz_direct_air_capture_plant():
    cv = Canvas(70208)
    K.sky(cv, 'day', horizon=0.86, ground='#7a8a5a', clouds=0.3)
    x0, x1, y0, y1 = 0.22, 0.90, 0.12, 0.86
    cv.shape(rect(x0, y0, x1, y1), '#4a5560', bevel=0.012, gloss=0.3, shadow=0.45)
    cols, rows = 3, 3
    cw, rh = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            cx, cy = x0 + cw * (i + 0.5), y0 + rh * (j + 0.5)
            r = min(cw, rh) * 0.42
            cv.shape(rrect(cx - cw * 0.46, cy - rh * 0.46, cx + cw * 0.46, cy + rh * 0.46, 0.01), '#e8ecf0', bevel=0.01, gloss=0.4, shadow=0.15)
            cv.shape(ell(cx, cy, r), '#1e252c', bevel=0.012, depth=-1, shadow=0, outline=0.6)
            bl = Z()
            for k in range(5):
                bl = union(bl, rot(ellp(cx + r * 0.45, cy - r * 0.1, r * 0.45, r * 0.2, 25), k * 72, cx, cy))
            cv.shape(bl * ell(cx, cy, r * 0.95), '#9aa8b6', bevel=0.006, gloss=0.6, shadow=0.15, outline=0.45, ow=0.005)
            cv.shape(ell(cx, cy, r * 0.22), '#5a6672', bevel=0.006, gloss=0.6, shadow=0)
            cv.shape(ring(cx, cy, r, r, 0.014), '#c8d2dc', bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(union(rect(x0 - 0.01, y0 - 0.02, x1 + 0.01, y0 + 0.005), rect(x0 - 0.01, y1 - 0.005, x1 + 0.01, y1 + 0.02)), '#8a96a4', bevel=0.008, gloss=0.5, shadow=0.2)
    # air flowing in
    am = Z()
    for (y, dy) in ((0.26, 0.03), (0.49, 0.0), (0.72, -0.03)):
        am = union(am, arrow_m(0.04, y - dy * 2, 0.20, y, 0.022, 0.035))
    cv.glow(am, '#7ac8ff', 0.02, 0.5)
    cv.shape(am, '#9ad8ff', bevel=0.008, gloss=0.5, shadow=0.15, outline=0.45)
    cv.over('#bfe6ff', lines([((0.06, 0.37), (0.14, 0.37)), ((0.06, 0.61), (0.14, 0.61))], 0.008) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_mineral_carbonation_works():
    cv = Canvas(70209)
    cv.fill(vgrad('#6aa8e0', '#dceef8', 0.0, 0.36))
    K.hills(cv, 0.30, '#5a6a5a', amp=0.03)
    K.puff(cv, 0.14, 0.24, 0.05, n=4, col='#f4f6f8', drift=(0.02, -0.04), a=0.85)
    # basalt cut-away
    bm = band(0.37, 1.1)
    n = noise(cv.rng, 12, 3)
    bc = C('#2c2e34')[None, None, :] * (0.75 + 0.5 * n[..., None])
    cv.over(np.clip(bc, 0, 1), bm)
    cv.mul(lines([((x + 0.02 * math.sin(x * 40), 0.38), (x, 1.0)) for x in np.arange(0.04, 1.0, 0.13)], 0.005) * bm, 0.35)
    # vesicles, the deeper ones filled with white calcite
    for k in range(16):
        x = 0.06 + 0.88 * cv.rng.random()
        y = 0.45 + 0.5 * cv.rng.random()
        if abs(x - 0.5) < 0.06:
            x += 0.12 * (1 if x >= 0.5 else -1)
        rx, ry = 0.025 + 0.03 * cv.rng.random(), 0.018 + 0.02 * cv.rng.random()
        hole = ellp(x, y, rx, ry, cv.rng.random() * 60 - 30)
        cv.shape(hole, '#141418', bevel=0.008, depth=-1.2, shadow=0, outline=0.4)
        if y > 0.6 or cv.rng.random() < 0.3:
            cr = Z()
            for j in range(5):
                a = j * 72 + cv.rng.random() * 30
                cr = union(cr, rot(poly([(x, y), (x + rx * 0.9, y - ry * 0.25), (x + rx * 0.9, y + ry * 0.25)]), a, x, y))
            cv.shape(union(cr, ell(x, y, rx * 0.5, ry * 0.5)) * hole, '#f6f8fa', bevel=0.006, gloss=0.8, shadow=0, outline=0.3, ow=0.004)
    # ground surface with moss
    sm = union(band(0.335, 0.385), ells([(x, 0.34, 0.035, 0.016) for x in np.arange(XMIN, XMAX, 0.05)]))
    cv.shape(sm, vgrad('#8ac05a', '#4a7a32', 0.33, 0.39), bevel=0.01, gloss=0.2, shadow=0.35, outline=0.5)
    # injection pipe and bubbles
    cv.shape(rect(0.47, 0.34, 0.53, 0.86), hgrad('#f2a060', '#a8501a', 0.47, 0.53), bevel=0.012, gloss=0.5, shadow=0.35)
    cv.mul(rects([(0.47, y, 0.53, y + 0.008) for y in (0.5, 0.66)]), 0.4)
    cv.shape(ell(0.5, 0.86, 0.03, 0.012), '#a8501a', bevel=0.004, shadow=0)
    bb = ells([(0.5 + (cv.rng.random() - 0.5) * 0.14, 0.80 + cv.rng.random() * 0.12, 0.008 + 0.008 * cv.rng.random(), 0.008 + 0.008 * cv.rng.random()) for _ in range(12)])
    cv.shape(bb, '#a8d8ff', bevel=0.004, gloss=0.8, shadow=0, outline=0.4, ow=0.004)
    # wellhead above ground
    cv.shape(union(rect(0.10, 0.235, 0.46, 0.27), rect(0.54, 0.235, 0.90, 0.27)), vgrad('#f4a868', '#a8501a', 0.235, 0.27), bevel=0.008, gloss=0.5, shadow=0.35)
    cv.shape(rect(0.44, 0.13, 0.56, 0.345), hgrad('#c8d0d8', '#5a6672', 0.44, 0.56), bevel=0.012, gloss=0.6, shadow=0.4)
    for y in (0.17, 0.30):
        cv.shape(rect(0.425, y - 0.018, 0.575, y + 0.018), '#e07a2a', bevel=0.008, gloss=0.5, shadow=0.2)
    for x in (0.38, 0.62):
        cv.shape(ring(x, 0.17, 0.03, 0.03, 0.01), '#c82a20', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.5)
        cv.shape(line([(x, 0.17), (0.5 + (x - 0.5) * 0.4, 0.17)], 0.008), '#8a949e', bevel=0.003, shadow=0)
    cv.shape(rect(0.47, 0.09, 0.53, 0.13), '#e07a2a', bevel=0.006, gloss=0.5, shadow=0.2)
    return fin(cv, 'steel')


@reg
def hz_ancient_dna_laboratory():
    cv = Canvas(70210)
    cv.fill(rgrad(0.5, 0.42, 0.8, '#ffffff', '#c4d2de'))
    cv.over('#8fcfff', blur(rect(0.3, 0.12, 0.7, 0.88), 0.08) * 0.45)
    X.helix(cv, 0.5, 0.48, s=0.86, c1='#1a7ae8', c2='#4ab8ff', rung='#bfe0ff', ang=-24)
    # the vial
    vm = rrect(0.38, 0.30, 0.62, 0.88, 0.10)
    cv.mul(blur(shift(vm, 0.02, 0.02), 0.02), 0.25)
    cv.over('#eef8ff', vm * 0.45)
    bone = poly(cr([(0.44, 0.58), (0.48, 0.52), (0.55, 0.54), (0.58, 0.62), (0.56, 0.74), (0.58, 0.80), (0.50, 0.82), (0.45, 0.76), (0.46, 0.68), (0.43, 0.63)], 4, True))
    cv.shape(bone, hgrad('#f2e6c8', '#b89a6a', 0.43, 0.6), bevel=0.02, gloss=0.3, shadow=0.3, outline=0.6)
    cv.over('#8a6a3a', bone * np.clip((noise(cv.rng, 40, 2) - 0.55) * 4, 0, 1) * 0.6)
    cv.mul(ells([(0.50, 0.60, 0.012, 0.008), (0.53, 0.70, 0.01, 0.007), (0.49, 0.76, 0.009, 0.006)]) * bone, 0.5)
    glassy(cv, vm, '#d8eeff', a=0.12, edge=0.7, ol=0.65, spec=rect(0.41, 0.36, 0.43, 0.80, soft=2))
    cap = rrect(0.365, 0.19, 0.635, 0.32, 0.02)
    cv.shape(cap, hgrad('#3a62c8', '#14286a', 0.365, 0.635), bevel=0.02, gloss=0.5, shadow=0.3, outline=0.65)
    cv.mul(lines([((x, 0.20), (x, 0.31)) for x in np.arange(0.39, 0.63, 0.03)], 0.006) * cap, 0.3)
    cv.shape(rect(0.37, 0.305, 0.63, 0.33), '#e8a030', bevel=0.006, gloss=0.5, shadow=0.15)
    return fin(cv, 'steel')


# ============================================================== WONDERS
def octopus(cv, cx, cy, s, col='#c4503a', dangle=True, spread=1.0):
    """Live octopus: mantle above (cx, cy), arms hanging (dangle) or spread out flat."""
    mant = ellp(cx, cy - s * 0.2, s * 0.17, s * 0.22, 0)
    tm = Z()
    for k in range(8):
        if dangle:
            a0 = 70 + k * 6
            x0 = cx + (k - 3.5) * s * 0.05
            pts = [(x0 + s * 0.12 * math.sin(t * 3.0 + k) * t + (k - 3.5) * s * 0.06 * t, cy + s * 0.75 * t) for t in np.linspace(0, 1, 10)]
        else:
            a0 = math.radians(-160 + k * 45 * spread)
            pts = []
            for t in np.linspace(0, 1, 10):
                r = s * (0.05 + 0.6 * t)
                th = a0 + 1.2 * t * t
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th) * 0.45))
        tm = union(tm, taper(pts, s * 0.1, s * 0.025))
    m = union(mant, tm, ell(cx, cy, s * 0.12, s * 0.07))
    cv.shape(m, col, bevel=s * 0.06, gloss=0.45, shadow=0.3, outline=0.6)
    cv.over(lighten(col, 0.35), m * np.clip((noise(cv.rng, 90, 1) - 0.62) * 5, 0, 1) * 0.5)
    for sx in (-1, 1):
        cv.over('#f6e8c8', ell(cx + sx * s * 0.07, cy - s * 0.08, s * 0.035))
        cv.over('#1a1010', ell(cx + sx * s * 0.07, cy - s * 0.08, s * 0.018, s * 0.025))
    return m


def olive_hills(cv, y, col, amp, n_trees, rng_y=(0.0, 0.06), tree='#6e8a54'):
    hm = K.hills(cv, y, col, amp=amp)
    es = []
    for _ in range(n_trees):
        x = randx(cv.rng)
        yy = y + amp * 0.6 + rng_y[0] + cv.rng.random() * (rng_y[1] - rng_y[0])
        r = 0.008 + 0.006 * cv.rng.random()
        es.append((x, yy, r * 1.3, r))
    tm = ells(es) * hm
    cv.shape(tm, tree, bevel=0.004, gloss=0.1, shadow=0.25, outline=0.3, ow=0.004)
    return hm


@reg
def hz_aristotles_lagoon():
    cv = Canvas(70301)
    sk = '#c8885a'
    if ICON:
        cv.fill(vgrad('#4aa0e6', '#dceef6', 0.0, 0.46))
        olive_hills(cv, 0.40, '#8aa266', 0.03, 30)
        cv.over(vgrad('#3cb0d8', '#1a74b0', 0.46, 0.72), band(0.46, 0.72))
        cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for (x, y) in ((0.1, 0.52), (0.6, 0.55), (0.3, 0.6), (0.75, 0.64), (0.2, 0.67))], 0.006) * 0.5)
        cv.over(vgrad('#f0dcb0', '#c8a878', 0.7, 1.0), union(band(0.72, 1.1), ells([(x, 0.72, 0.06, 0.012) for x in np.arange(-0.05, 1.1, 0.1)])))
        cv.over('#b89a6a', band(0.715, 0.74) * 0.5)
        # the philosopher, kneeling, holding up the octopus
        robe = '#f6f4ee'
        b = body(cv, (0.42, 0.50), (0.40, 0.70), 0.62, d=1,
                 arms=([(0.47, 0.60), (0.53, 0.66)], [(0.52, 0.45), (0.60, 0.33)]),
                 legs=([(0.37, 0.88), (0.24, 0.90)], [(0.54, 0.73), (0.56, 0.90)]),
                 cloth=robe, skin=sk, legc=sk, shoe='#8a5a30', sleeve=0.35, head=(0.43, 0.43),
                 robe=[(0.32, 0.62), (0.50, 0.64), (0.60, 0.76), (0.42, 0.86), (0.30, 0.84)])
        cv.over('#4a86c8', line([(0.33, 0.83), (0.43, 0.85), (0.59, 0.755)], 0.012) * 0.8)
        hd(cv, 0.432, 0.425, 0.052, sk, d=1, expr='wonder', hair='short', hairc='#5a4a40', beard='full', beardc='#6a5a50', look=(0.6, -1))
        octopus(cv, 0.66, 0.26, 0.24, '#c4503a')
        cv.shape(ell(0.60, 0.33, 0.02), sk, bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
        dm = union(*[ell(x, y, 0.007, 0.01) for (x, y) in ((0.70, 0.52), (0.64, 0.58), (0.74, 0.62))])
        cv.shape(dm, '#bfe6ff', bevel=0.003, gloss=0.8, shadow=0, outline=0.4)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the lagoon at Lesbos, morning
    cv.fill(vgrad('#5aa8e8', '#eef2e6', 0.0, 0.42))
    cv.add('#fff8e0', rmask(-0.05, 0.25, 0.6) ** 2 * 0.5)
    olive_hills(cv, 0.30, '#9aae7a', 0.05, 60, (0.0, 0.08), '#7a9060')
    olive_hills(cv, 0.37, '#7f9a5e', 0.03, 90, (0.0, 0.05), '#5e7a46')
    wm = band(0.42, 0.72)
    cv.over(vgrad('#5ac0dc', '#1f78b4', 0.42, 0.72), wm)
    refl = np.clip((0.47 - YN) / 0.05 + 1, 0, 1) * wm
    cv.over('#4a7a5a', refl * 0.35)
    gl = Z()
    for _ in range(40):
        x, y = randx(cv.rng), 0.45 + 0.25 * cv.rng.random()
        gl = union(gl, line([(x, y), (x + 0.03 + 0.04 * cv.rng.random(), y)], 0.003))
    cv.add('#ffffff', gl * 0.45)
    # a fishing boat on the lagoon
    cv.shape(poly([(0.86, 0.50), (1.02, 0.50), (0.99, 0.53), (0.89, 0.53)]), '#3a5a8a', bevel=0.004, shadow=0.15, outline=0.5)
    cv.shape(line([(0.94, 0.50), (0.94, 0.42)], 0.004), '#5a3a20', bevel=0.0, shadow=0, outline=0.3)
    cv.shape(poly([(0.945, 0.425), (0.99, 0.49), (0.945, 0.49)]), '#f2ead6', bevel=0.004, shadow=0, outline=0.4)
    # shore
    shore = union(band(0.70, 1.1), ells([(x, 0.70, 0.08, 0.015) for x in np.arange(XMIN, XMAX + 0.1, 0.12)]))
    cv.over(vgrad('#f2e0b8', '#c8a676', 0.68, 1.0), shore)
    cv.over('#a88a5c', band(0.69, 0.715) * 0.45)
    tex(cv, band(0.7, 1.1), 0.12, 80)
    if WIDE:
        blobtree(cv, -0.14, 0.86, 0.36, '#7a9468', '#6a5040', spots='#a8b890')
        cv.shape(poly([(1.02, 0.86), (1.22, 0.84), (1.19, 0.90), (1.05, 0.91)]), '#3a6aa0', bevel=0.008, gloss=0.3, shadow=0.35)
        for (x, c) in ((1.0, '#b88a4a'), (1.08, '#a87a3a')):
            cv.shape(union(ell(x, 0.90, 0.035, 0.03), rect(x - 0.035, 0.87, x + 0.035, 0.90)), c, bevel=0.01, gloss=0.2, shadow=0.35)
    # the flat stone with the animals
    cv.mul(blur(ell(0.44, 0.86, 0.2, 0.03), 0.01), 0.4)
    cv.shape(union(ellp(0.43, 0.79, 0.17, 0.04), rect(0.26, 0.79, 0.60, 0.845), ellp(0.43, 0.845, 0.17, 0.02)), '#d8d2c4', bevel=0.012, gloss=0.25, shadow=0.35)
    octopus(cv, 0.34, 0.79, 0.14, '#b8483a', dangle=False)
    cut = union(ellp(0.45, 0.785, 0.045, 0.018), ellp(0.45, 0.785, 0.052, 0.012))
    cv.shape(cut, '#d8c8b0', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.55)
    cv.mul(lines([((0.42 + 0.012 * k, 0.775), (0.425 + 0.012 * k, 0.795)) for k in range(5)], 0.003) * cut, 0.4)
    cv.shape(lines([((0.495, 0.785), (0.515, 0.79)), ((0.495, 0.788), (0.515, 0.80))], 0.003), '#c8b8a0', bevel=0, shadow=0, outline=0.4)
    sc = pie(0.55, 0.80, 0.035, 200, 340)
    cv.shape(union(sc, rect(0.543, 0.80, 0.557, 0.81)), '#e8a080', bevel=0.006, gloss=0.4, shadow=0.25, outline=0.55)
    cv.mul(union(*[line([(0.55, 0.80), (0.55 + 0.033 * math.cos(math.radians(a)), 0.80 + 0.033 * math.sin(math.radians(a)))], 0.003) for a in range(210, 340, 18)]) * sc, 0.35)
    # the pupil sketching (left)
    b, _ = sitting(cv, 0.17, 0.86, 0.36, 1, '#5a82b8', '#d8a074', arms=([(0.21, 0.74), (0.25, 0.73)], [(0.23, 0.75), (0.27, 0.71)]),
                   hair='short', hairc='#3a2414', expr='calm', look=(1, 0.5))
    cv.shape(rot(rrect(0.22, 0.70, 0.30, 0.75, 0.005), -20, 0.26, 0.725), '#8a5a30', bevel=0.004, gloss=0.3, shadow=0.25)
    cv.shape(rot(rect(0.23, 0.71, 0.29, 0.74), -20, 0.26, 0.725), '#e0c070', bevel=0.003, shadow=0, outline=0.3)
    # the philosopher crouching, writing on a wax tablet (facing left)
    robe = '#f8f6f0'
    body(cv, (0.645, 0.58), (0.665, 0.73), 0.44, d=-1,
         arms=([(0.60, 0.66), (0.575, 0.65)], [(0.62, 0.66), (0.59, 0.62)]),
         legs=([(0.60, 0.73), (0.63, 0.86)], [(0.585, 0.72), (0.605, 0.86)]),
         cloth=robe, skin=sk, legc=sk, shoe='#8a5a30', sleeve=0.4, head=(0.64, 0.52), leg_front=True,
         robe=[(0.62, 0.70), (0.70, 0.70), (0.70, 0.80), (0.60, 0.79)])
    tb = rot(rrect(0.54, 0.62, 0.60, 0.69, 0.004), 12, 0.57, 0.655)
    cv.shape(tb, '#7a4a26', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(rot(rect(0.548, 0.628, 0.592, 0.682), 12, 0.57, 0.655), '#d8b450', bevel=0.003, shadow=0, outline=0.3)
    cv.shape(line([(0.585, 0.62), (0.565, 0.645)], 0.004), '#5a3a20', bevel=0, shadow=0.2, outline=0.4)
    hd(cv, 0.64, 0.515, 0.036, sk, d=-1, expr='calm', hair='short', hairc='#5a4a40', beard='full', beardc='#6a5a50', look=(0.5, 1))
    # the fisherman holding up his dripping net (right)
    fs = '#a8683e'
    body(cv, (0.82, 0.52), (0.83, 0.69), 0.46, d=-1,
         arms=([(0.86, 0.47), (0.88, 0.39)], [(0.77, 0.47), (0.74, 0.40)]),
         legs=([(0.85, 0.79), (0.86, 0.88)], [(0.81, 0.79), (0.79, 0.88)]),
         cloth='#b8743a', skin=fs, legc=fs, shoe='#5a3a20', sleeve=0.2, head=(0.815, 0.465),
         robe=[(0.78, 0.66), (0.875, 0.66), (0.89, 0.76), (0.77, 0.76)])
    net = poly(cr([(0.735, 0.39), (0.885, 0.38), (0.88, 0.48), (0.84, 0.62), (0.80, 0.63), (0.76, 0.50)], 5, True))
    nl = Z()
    for k in range(10):
        nl = union(nl, line([(0.72 + k * 0.018, 0.37), (0.75 + k * 0.012, 0.65)], 0.003), line([(0.70, 0.40 + k * 0.025), (0.90, 0.38 + k * 0.025)], 0.003))
    cv.over('#e8dcc0', nl * net * 0.9)
    cv.shape(ellp(0.81, 0.58, 0.03, 0.01, 10), '#a8c0d0', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(ells([(0.74, 0.40, 0.012, 0.012), (0.885, 0.385, 0.012, 0.012)]), fs, bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    hd(cv, 0.815, 0.462, 0.036, fs, d=-1, expr='grin', hair='short', hairc='#1a1410', beard='short', beardc='#1a1410')
    dm = Z()
    for _ in range(12):
        x, y = 0.76 + 0.1 * cv.rng.random(), 0.62 + 0.22 * cv.rng.random()
        dm = union(dm, ellp(x, y, 0.003, 0.006))
    cv.shape(dm, '#cfeaff', bevel=0.002, gloss=0.7, shadow=0, outline=0.3)
    return fin(cv, 'gold', 'gold')


def pad_bed(cv, P4, hedge='#3a6a2a', fill='#6aa04a', flowers=('#d83a3a', '#8a5ab8', '#f0c830'), bv=0.006):
    m = poly(P4)
    cv.shape(m, hedge, bevel=bv, gloss=0.2, shadow=0.3, outline=0.45)
    cx = sum(p[0] for p in P4) / 4.0
    cy = sum(p[1] for p in P4) / 4.0
    inner = poly([(cx + (p[0] - cx) * 0.78, cy + (p[1] - cy) * 0.74) for p in P4])
    cv.over(fill, inner)
    n = noise(cv.rng, 150 if ICON else 220, 1)
    for i, fc in enumerate(flowers):
        cv.over(fc, inner * np.clip((np.roll(n, i * 37, axis=1) - 0.72) * 8, 0, 1) * 0.9)
    return m


@reg
def hz_botanical_garden_of_padua():
    cv = Canvas(70302)
    if ICON:
        # a high bird's-eye view: the circle seen as an ellipse, sky and the basilica domes at the top
        cv.fill(vgrad('#5aa0e0', '#cfe6f2', 0.0, 0.22))
        for (x, r) in ((0.62, 0.035), (0.70, 0.045), (0.78, 0.035)):
            cv.shape(union(ell(x, 0.17, r, r * 1.1), rect(x - r, 0.17, x + r, 0.22)), '#9a9488', bevel=0.01, gloss=0.3, shadow=0.2)
        cv.shape(union(rect(0.555, 0.07, 0.57, 0.22), rect(0.83, 0.07, 0.845, 0.22)), '#d8c8a8', bevel=0.004, shadow=0.15)
        cv.over(vgrad('#c4844e', '#8a5a34', 0.2, 1.0), band(0.2, 1.1))
        cv.over('#3a6a30', union(band(0.2, 0.3), ells([(x, 0.3, 0.05, 0.03) for x in np.arange(0, 1.05, 0.08)])) * 0.95)
        tex(cv, band(0.2, 0.32), 0.4, 50)
        cx, cy, rx, ry = 0.5, 0.60, 0.42, 0.30
        f = lambda u, v: (cx + rx * u, cy + ry * v)
        cv.shape(union(ell(cx, cy + 0.04, rx + 0.03, ry + 0.03), rect(cx - rx - 0.03, cy, cx + rx + 0.03, cy + 0.04)), '#c89a5a', bevel=0.01, gloss=0.2, shadow=0.45)
        cv.shape(ell(cx, cy, rx + 0.03, ry + 0.03), '#e8c88a', bevel=0.012, gloss=0.4, shadow=0, outline=0.55)
        cv.shape(ell(cx, cy, rx, ry), '#e6d8b4', bevel=0.008, depth=-1, shadow=0, outline=0.4)
        cv.over('#7aa04a', sub(ell(cx, cy, rx - 0.01, ry - 0.008), rect(cx - rx * 0.7, cy - ry * 0.7, cx + rx * 0.7, cy + ry * 0.7)) * 0.9)
        a, g = 0.68, 0.06
        for (su, sv) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            u0, u1 = sorted((su * g, su * a))
            v0, v1 = sorted((sv * g, sv * a))
            pad_bed(cv, [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)], hedge='#2f5a24', fill='#5a9a3e')
            um, vm = (u0 + u1) / 2, (v0 + v1) / 2
            cv.over('#e6d8b4', union(rect(f(um - 0.02, 0)[0], f(0, v0)[1], f(um + 0.02, 0)[0], f(0, v1)[1]), rect(f(u0, 0)[0], f(0, vm - 0.025)[1], f(u1, 0)[0], f(0, vm + 0.025)[1])) * 0.95)
        cv.shape(ell(cx, cy, 0.04, 0.03), '#f2eee4', bevel=0.006, gloss=0.3, shadow=0.2)
        cv.shape(ell(cx, cy, 0.025, 0.018), '#4aa0d8', bevel=0.006, depth=-1, gloss=0.5, shadow=0)
        for (u, v) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            x, y = f(u * 1.03, v * 1.03)
            cv.over('#e6d8b4', ell(x, y, 0.035, 0.025))
            for sg in (-1, 1):
                px, py = (x + sg * 0.035, y) if u == 0 else (x, y + sg * 0.03)
                cv.shape(rect(px - 0.012, py - 0.022, px + 0.012, py + 0.006), '#f6f2ea', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
        px, py = f(0.62, -0.78)
        cv.mul(blur(shift(ell(px, py, 0.05), 0.02, 0.02), 0.01), 0.4)
        fm = Z()
        for k in range(8):
            aa = math.radians(k * 45 + 10)
            fm = union(fm, X.leaf(px + 0.035 * math.cos(aa), py + 0.03 * math.sin(aa), 0.08, -k * 45 - 10))
        cv.shape(fm, '#3f8a3a', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.55)
        return fin(cv, 'gold', 'gold')
    # ---- splash: standing in the circular garden, late sixteenth century
    cv.fill(vgrad('#5a9ede', '#e8eef0', 0.0, 0.42))
    # the basilica of Saint Anthony beyond the wall
    bas = '#c8b8a0'
    cv.shape(rect(0.26, 0.26, 0.74, 0.42), '#b89a7a', bevel=0.008, gloss=0.2, shadow=0.2)
    for (x, r, y) in ((0.30, 0.045, 0.26), (0.40, 0.055, 0.24), (0.50, 0.05, 0.23), (0.60, 0.055, 0.24), (0.70, 0.045, 0.26)):
        cv.shape(rect(x - r * 0.8, y, x + r * 0.8, y + 0.04), bas, bevel=0.006, shadow=0.2)
        cv.shape(union(ell(x, y, r * 0.9, r * 0.95) * band(0, y + 0.001), rect(x - 0.003, y - r - 0.03, x + 0.003, y - r)), '#9a9890', bevel=0.012, gloss=0.4, shadow=0.2)
    cv.shape(poly([(0.47, 0.20), (0.50, 0.08), (0.53, 0.20)]), '#9a9890', bevel=0.008, shadow=0.2)
    for x in (0.355, 0.645):
        cv.shape(union(rect(x - 0.011, 0.10, x + 0.011, 0.30), poly([(x - 0.013, 0.10), (x, 0.05), (x + 0.013, 0.10)])), '#e2d6c0', bevel=0.004, shadow=0.15)
    cv.over('#cfe0ea', band(0.2, 0.45) * vmask(0.2, 0.45) * 0.25)
    # trees behind the wall
    tm = ells([(x, 0.40 + 0.02 * math.sin(x * 9), 0.06, 0.05) for x in np.arange(XMIN, XMAX, 0.07) if abs(x - 0.5) > 0.27])
    cv.shape(tm, '#3a6a34', bevel=0.02, gloss=0.15, shadow=0.2, outline=0.4)
    # perspective of the garden floor
    def pj(u, v, h=0.0):
        z = 1.8 - v
        return (0.5 + 1.25 * u / z, 0.28 + (0.52 - h) / z)
    cv.over(vgrad('#d8c8a0', '#c8b088', 0.44, 1.0), band(0.44, 1.1))
    # far wall: an arc of the circle, with balustrade
    ws = [pj(math.cos(t), -math.sin(t) * 1.0 + 0.0) for t in np.linspace(-0.25, math.pi + 0.25, 50)]
    wt = [pj(math.cos(t), -math.sin(t), 0.12) for t in np.linspace(-0.25, math.pi + 0.25, 50)]
    wl = poly(wt + ws[::-1])
    cv.shape(wl, vgrad('#e8c088', '#b88a52', 0.36, 0.46), bevel=0.006, gloss=0.2, shadow=0.3)
    cv.shape(line(wt, 0.012), '#f2ead8', bevel=0.004, gloss=0.4, shadow=0.2)
    bm = Z()
    for t in np.linspace(-0.2, math.pi + 0.2, 34):
        p0 = pj(math.cos(t), -math.sin(t), 0.12)
        p1 = pj(math.cos(t), -math.sin(t), 0.19)
        bm = union(bm, line([p0, p1], 0.006))
    cv.shape(bm, '#f2ead8', bevel=0.002, shadow=0.15, outline=0.35)
    cv.shape(line([pj(math.cos(t), -math.sin(t), 0.19) for t in np.linspace(-0.25, math.pi + 0.25, 50)], 0.01), '#f2ead8', bevel=0.003, gloss=0.4, shadow=0.15)
    # the four quartered beds
    a, g = 0.70, 0.07
    for (su, sv) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for (i0, i1) in ((g, 0.37), (0.43, a)):
            for (j0, j1) in ((g, 0.37), (0.43, a)):
                u0, u1 = sorted((su * i0, su * i1))
                v0, v1 = sorted((sv * j0, sv * j1))
                if sv > 0 and v1 > 0.75:
                    continue
                pad_bed(cv, [pj(u0, v0), pj(u1, v0), pj(u1, v1), pj(u0, v1)], hedge='#2f5a24', fill='#5e9a40')
    # fountains on the cross paths
    for (u, v, r) in ((0.0, 0.0, 0.07), (0.0, -0.55, 0.05)):
        x, y = pj(u, v)
        z = 1.8 - v
        cv.shape(ell(x, y, 1.25 * r / z * 1.4, 0.52 * r / z * 0.9), '#f0ebe0', bevel=0.006, gloss=0.3, shadow=0.3)
        cv.shape(ell(x, y, 1.25 * r / z * 1.1, 0.52 * r / z * 0.6), '#4a9ad0', bevel=0.004, depth=-1, gloss=0.5, shadow=0)
        cv.shape(rect(x - 0.005, y - 0.06 / z, x + 0.005, y), '#f0ebe0', bevel=0.003, shadow=0.15)
        cv.add('#e8f6ff', line([(x, y - 0.06 / z), (x, y - 0.1 / z)], 0.006) * 0.8)
    # the palm in its corner
    x, y = pj(0.86, -0.42)
    K.tree(cv, x, y, 0.24, 'palm', leaf='#3f8a3a', trunk='#7a5a3a')
    # the botanists at the near beds
    sheet_hands = []
    folk = (
        (0.08, 0.97, 0.32, 1, '#2a2430', '#d8a07a', 'scholar', '#1a1418', True, 'full'),
        (0.24, 0.95, 0.30, -1, '#8a2a2a', '#c88a5a', 'scholar', '#2a1a1a', True, 'short'),
        (0.74, 0.96, 0.30, 1, '#3a5a8a', '#e0aa80', None, '#4a2a14', False, None),
        (0.88, 0.97, 0.31, -1, '#6a4a2a', '#d8a074', 'scholar', '#3a2a1a', False, None),
        (1.06, 0.95, 0.30, -1, '#2a2a30', '#c88a5a', 'scholar', '#1a1418', True, 'long'),
    )
    for (x, base, s, d, cloth, sk_, hat, hc, robe, beard) in folk:
        rb = [(-0.15, 0.5), (0.15, 0.5), (0.2, 0.0), (-0.2, 0.0)] if robe else [(-0.13, 0.46), (0.13, 0.46), (0.15, 0.3), (-0.15, 0.3)]
        _, _, hpos, f = person(cv, x, base, s, d, cloth=cloth, skin=sk_, legc='#3a3030', shoe='#2a1a10',
                               arms=([(-0.02, 0.56), (0.12, 0.52)], [(0.12, 0.58), (0.2, 0.6)]), robe=rb,
                               hk=dict(expr='calm', hair='short', hairc=hc, hat=hat, hatc='#1a1418', beard=beard, beardc='#6a5a4a', look=(1, 0.5)))
        sx, sy = f(0.22, 0.62)
        sm = rot(rect(sx - 0.02, sy - 0.03, sx + 0.02, sy + 0.03), -10 * d, sx, sy)
        cv.shape(sm, '#f4eedc', bevel=0.003, gloss=0.1, shadow=0.25, outline=0.5)
        cv.over('#5a8a3a', rot(union(line([(sx, sy + 0.022), (sx, sy - 0.018)], 0.003), X.leaf(sx - 0.008, sy - 0.005, 0.016, -150), X.leaf(sx + 0.008, sy - 0.012, 0.016, -30)), -10 * d, sx, sy) * 0.9)
        cv.shape(ell(*f(0.2, 0.6), 0.01), sk_, bevel=0.003, shadow=0, outline=0.5)
    return fin(cv, 'gold', 'gold')


def survey_ship(cv, cx, base, L, sails=True, hull='#2a2622', sail='#f2ead6'):
    """Small three-masted survey ship seen side on, bow to the right."""
    rw = mw(0.007, 0.0035)
    masts = ((cx - 0.26 * L, 0.80 * L), (cx + 0.02 * L, 0.98 * L), (cx + 0.28 * L, 0.90 * L))
    deck = base - 0.13 * L
    rig = Z()
    for (mx, mh) in masts:
        rig = union(rig, line([(mx, deck - mh), (mx - 0.14 * L, deck)], rw * 0.7), line([(mx, deck - mh), (mx + 0.12 * L, deck)], rw * 0.7))
    rig = union(rig, line([(masts[2][0], deck - masts[2][1]), (cx + 0.70 * L, deck - 0.12 * L)], rw * 0.7))
    cv.over('#3a3028', rig * 0.55)
    cv.shape(line([(cx + 0.44 * L, deck - 0.02 * L), (cx + 0.72 * L, deck - 0.14 * L)], rw * 1.6), '#5a3a20', bevel=0.002, shadow=0, outline=0.4)
    for (mx, mh) in masts:
        cv.shape(rect(mx - rw, deck - mh, mx + rw, deck), '#5a3a20', bevel=0.002, shadow=0.15, outline=0.4)
    if sails:
        for k, (mx, mh) in enumerate(masts):
            if k == 0:
                g = poly([(mx - 0.005, deck - mh * 0.85), (mx - 0.22 * L, deck - mh * 0.55), (mx - 0.24 * L, deck - 0.12 * L), (mx - 0.005, deck - 0.12 * L)])
                cv.shape(g, darken(sail, 0.06), bevel=0.01, depth=0.8, gloss=0.1, shadow=0.15, outline=0.5)
                continue
            tiers = 3
            for t in range(tiers):
                y1 = deck - 0.14 * L - t * (mh - 0.16 * L) / tiers
                y0 = y1 - (mh - 0.2 * L) / tiers * 0.92
                w1 = 0.15 * L * (1 - 0.2 * t)
                w0 = w1 * 0.86
                sm = poly([(mx - w0, y0), (mx + w0, y0), (mx + w1 * 1.04, y1), (mx - w1 * 1.04, y1)])
                cv.shape(sm, sail, bevel=0.012, depth=0.9, gloss=0.15, shadow=0.15, outline=0.5)
        fx = masts[2][0]
        jib = union(poly([(fx + 0.01, deck - masts[2][1] * 0.9), (cx + 0.66 * L, deck - 0.12 * L), (fx + 0.02, deck - 0.1 * L)]))
        cv.shape(jib, sail, bevel=0.01, depth=0.8, gloss=0.1, shadow=0.15, outline=0.5)
    else:
        for (mx, mh) in masts:
            for t in range(3):
                y = deck - 0.2 * L - t * (mh - 0.25 * L) / 3
                w = 0.16 * L * (1 - 0.22 * t)
                cv.shape(line([(mx - w, y), (mx + w, y)], rw * 1.2), '#5a3a20', bevel=0.001, shadow=0, outline=0.4)
                cv.shape(line([(mx - w * 0.9, y + rw * 1.5), (mx + w * 0.9, y + rw * 1.5)], rw * 2.2), sail, bevel=0.002, shadow=0, outline=0.4)
    hm = poly([(cx - 0.47 * L, base - 0.16 * L), (cx + 0.40 * L, base - 0.15 * L), (cx + 0.52 * L, base - 0.19 * L), (cx + 0.40 * L, base),
               (cx - 0.38 * L, base), (cx - 0.48 * L, base - 0.09 * L)])
    cv.shape(hm, hull, bevel=0.012, gloss=0.35, shadow=0.2, outline=0.6)
    cv.over('#e8dcb8', hm * band(base - 0.115 * L, base - 0.09 * L) * 0.9)
    cv.over('#1a1410', rects([(cx - 0.36 * L + k * 0.09 * L, base - 0.112 * L, cx - 0.33 * L + k * 0.09 * L, base - 0.093 * L) for k in range(8)]) * hm * 0.8)
    return hm


def tortoise(cv, cx, base, s, d=1, shell='#5c5444', skin='#6e6a5e'):
    f = lambda a: cx + d * a * s
    legs = union(ellp(f(-0.32), base - s * 0.08, s * 0.1, s * 0.1), ellp(f(0.30), base - s * 0.08, s * 0.1, s * 0.11))
    cv.shape(legs, darken(skin, 0.1), bevel=s * 0.04, gloss=0.2, shadow=0.35, outline=0.6)
    neck = taper([(f(0.36), base - s * 0.24), (f(0.52), base - s * 0.34), (f(0.62), base - s * 0.40)], s * 0.16, s * 0.11)
    cv.shape(neck, skin, bevel=s * 0.05, gloss=0.25, shadow=0.3, outline=0.6)
    head = ellp(f(0.68), base - s * 0.42, s * 0.11, s * 0.075, -10 * d)
    cv.shape(head, skin, bevel=s * 0.04, gloss=0.3, shadow=0.2, outline=0.6)
    cv.over('#14100c', ell(f(0.70), base - s * 0.44, s * 0.016))
    cv.over('#2a2420', line([(f(0.72), base - s * 0.395), (f(0.78), base - s * 0.405)], max(0.003, s * 0.01)) * 0.8)
    dome = union(inter(ell(cx, base - s * 0.20, s * 0.46, s * 0.40), band(0, base - s * 0.16)), ell(cx, base - s * 0.17, s * 0.48, s * 0.06))
    cv.shape(dome, rgrad(cx - s * 0.12, base - s * 0.45, s * 0.6, lighten(shell, 0.2), darken(shell, 0.25)), bevel=s * 0.12, gloss=0.35, shadow=0.4, outline=0.65)
    sc = Z()
    for (u, v, r) in ((0.0, 0.42, 0.11), (-0.22, 0.36, 0.1), (0.22, 0.36, 0.1), (-0.1, 0.26, 0.08), (0.12, 0.26, 0.08), (-0.34, 0.24, 0.07), (0.34, 0.24, 0.07)):
        sc = union(sc, ring(cx + u * s, base - v * s, r * s, r * s * 0.75, max(0.003, s * 0.012)))
    cv.mul(sc * dome, 0.4)
    cv.shape(ellp(f(0.15), base - s * 0.05, s * 0.09, s * 0.08), skin, bevel=s * 0.03, gloss=0.2, shadow=0.2, outline=0.6)
    return dome


def finch(cv, x, base, s, d=1, col='#3a2e26'):
    bm = union(ellp(x, base - s * 0.45, s * 0.38, s * 0.26, -15 * d), ell(x + d * s * 0.30, base - s * 0.72, s * 0.19),
               poly([(x - d * s * 0.25, base - s * 0.5), (x - d * s * 0.7, base - s * 0.35), (x - d * s * 0.62, base - s * 0.28), (x - d * s * 0.2, base - s * 0.35)]))
    cv.shape(bm, col, bevel=s * 0.12, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(poly([(x + d * s * 0.45, base - s * 0.8), (x + d * s * 0.66, base - s * 0.70), (x + d * s * 0.45, base - s * 0.62)]), '#c8a070', bevel=s * 0.04, gloss=0.4, shadow=0, outline=0.5)
    cv.over('#0a0806', ell(x + d * s * 0.35, base - s * 0.76, s * 0.04))
    cv.over('#2a1a10', lines([((x, base - s * 0.22), (x - d * s * 0.04, base)), ((x + d * s * 0.1, base - s * 0.22), (x + d * s * 0.08, base))], max(0.002, s * 0.04)))


def lava(cv, y, col='#26221f', amp=0.03):
    m = K.hills(cv, y, col, amp=amp, seed_scale=9)
    n = noise(cv.rng, 30, 3)
    cv.add('#8a8070', m * np.clip((n - 0.62) * 4, 0, 1) * 0.35)
    cv.mul(m * np.clip((0.4 - n) * 4, 0, 1), 0.4)
    return m


@reg
def hz_voyage_of_the_beagle():
    cv = Canvas(70303)
    if ICON:
        cv.fill(vgrad('#3a98dc', '#d8f2f8', 0.0, 0.58))
        cv.shape(poly([(0.0, 0.58), (0.10, 0.50), (0.22, 0.46), (0.32, 0.52), (0.36, 0.58)]), '#7a8a9a', bevel=0.01, shadow=0, outline=0.3)
        cv.over(vgrad('#3ad0c8', '#1a8aa0', 0.58, 0.8), band(0.58, 0.8))
        cv.add('#ffffff', lines([((0.1, 0.64), (0.2, 0.64)), ((0.62, 0.67), (0.74, 0.67)), ((0.4, 0.72), (0.48, 0.72))], 0.006) * 0.5)
        survey_ship(cv, 0.60, 0.62, 0.44, sails=True)
        lava(cv, 0.76, '#2a2622', 0.025)
        opuntia(cv, 0.86, 0.86, 0.36)
        tortoise(cv, 0.36, 0.93, 0.38, d=-1)
        return fin(cv, 'gold', 'gold')
    # ---- splash: a Galapagos shore, 1835
    cv.fill(vgrad('#2f8ed8', '#d6f0f6', 0.0, 0.46))
    cv.over('#ffffff', np.clip((noise(cv.rng, 4, 3) - 0.6) * 2.5, 0, 1) * vmask(0.4, 0.05) * 0.5)
    cv.shape(poly([(-0.3, 0.46), (-0.12, 0.36), (0.02, 0.31), (0.16, 0.35), (0.30, 0.43), (0.36, 0.46)]), '#8696a6', bevel=0.012, shadow=0, outline=0.25)
    cv.shape(poly([(1.0, 0.46), (1.12, 0.40), (1.3, 0.42), (1.3, 0.46)]), '#96a4b2', bevel=0.01, shadow=0, outline=0.2)
    cv.over(vgrad('#48d4cc', '#147c98', 0.46, 0.78), band(0.46, 0.80))
    gl = Z()
    for _ in range(50):
        x, y = randx(cv.rng), 0.48 + 0.28 * cv.rng.random()
        gl = union(gl, line([(x, y), (x + 0.02 + 0.04 * (y - 0.46), y)], 0.003))
    cv.add('#ffffff', gl * 0.45)
    survey_ship(cv, 0.78, 0.56, 0.30, sails=False)
    cv.add('#ffffff', line([(0.70, 0.565), (0.88, 0.565)], 0.004) * 0.4)
    # the boat rowing in
    bx, by = 0.42, 0.66
    oars = lines([((bx - 0.05, by - 0.02), (bx - 0.09, by + 0.03)), ((bx + 0.02, by - 0.02), (bx - 0.01, by + 0.035)), ((bx + 0.08, by - 0.02), (bx + 0.06, by + 0.035))], 0.004)
    cv.shape(oars, '#c8a070', bevel=0.001, shadow=0, outline=0.4)
    for k, x in enumerate((bx - 0.05, bx + 0.02, bx + 0.08)):
        cv.shape(rrect(x - 0.012, by - 0.055, x + 0.012, by - 0.01, 0.006), ('#f2f2ee', '#2a3a6a', '#f2f2ee')[k], bevel=0.004, shadow=0.15, outline=0.5)
        cv.shape(ell(x, by - 0.065, 0.011), '#d8a07a', bevel=0.004, shadow=0, outline=0.5)
        cv.shape(rect(x - 0.012, by - 0.08, x + 0.012, by - 0.072), '#1a1a20', bevel=0.002, shadow=0, outline=0.4)
    cv.shape(poly([(bx - 0.10, by - 0.02), (bx + 0.13, by - 0.02), (bx + 0.11, by + 0.012), (bx - 0.08, by + 0.012)]), '#f4f0e6', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.55)
    cv.add('#ffffff', lines([((bx - 0.2, by + 0.012), (bx - 0.1, by + 0.008)), ((bx - 0.18, by + 0.022), (bx - 0.1, by + 0.016))], 0.003) * 0.6)
    # lava shore
    lava(cv, 0.74, '#2e2a26', 0.02)
    lava(cv, 0.84, '#221e1b', 0.03)
    for (x, s) in ((0.04, 0.58),) + (((-0.17, 0.5), (1.06, 0.6), (1.2, 0.44)) if WIDE else ()):
        opuntia(cv, x, 0.86, s)
    tortoise(cv, 0.22, 0.97, 0.36, d=1)
    # finches on a lava rock
    rk = poly(cr([(0.40, 0.92), (0.42, 0.85), (0.50, 0.83), (0.56, 0.86), (0.57, 0.93)], 4, True))
    cv.shape(rk, '#8a8076', bevel=0.02, gloss=0.3, shadow=0.4, outline=0.6)
    for (x, y, s, c) in ((0.435, 0.852, 0.065, '#2a2420'), (0.475, 0.836, 0.06, '#7a6248'), (0.515, 0.838, 0.065, '#2a2420'), (0.55, 0.858, 0.055, '#8a6a48')):
        finch(cv, x, y, s, 1 if x < 0.5 else -1, c)
    # the young naturalist kneeling with his notebook (facing left)
    sk = '#e0b088'
    coat = '#262a34'
    body(cv, (0.655, 0.70), (0.665, 0.82), 0.40, d=-1,
         arms=([(0.62, 0.77), (0.60, 0.76)], [(0.64, 0.78), (0.615, 0.745)]),
         legs=([(0.68, 0.92), (0.75, 0.925)], [(0.605, 0.80), (0.60, 0.925)]),
         cloth=coat, skin=sk, legc='#c8bca0', shoe='#2a1a10', sleeve=0.9, head=(0.65, 0.645),
         robe=[(0.63, 0.78), (0.70, 0.78), (0.71, 0.86), (0.64, 0.86)])
    nb = rot(rect(0.575, 0.725, 0.615, 0.775), 15, 0.595, 0.75)
    cv.shape(nb, '#f2ead6', bevel=0.003, gloss=0.1, shadow=0.3, outline=0.6)
    cv.over('#5a4a3a', rot(lines([((0.58, 0.74), (0.61, 0.74)), ((0.58, 0.75), (0.605, 0.75)), ((0.58, 0.76), (0.60, 0.76))], 0.002), 15, 0.595, 0.75) * 0.6)
    hd(cv, 0.648, 0.642, 0.033, sk, d=-1, expr='wonder', hair='short', hairc='#5a3a1e', look=(0.6, 1))
    hat = union(ellp(0.648, 0.618, 0.062, 0.013, -4), rrect(0.618, 0.575, 0.676, 0.62, 0.012))
    cv.shape(hat, '#3a2a1e', bevel=0.008, gloss=0.3, shadow=0.25, outline=0.6)
    if WIDE:
        cv.shape(ellp(1.05, 0.95, 0.1, 0.03), '#3a3430', bevel=0.01, gloss=0.2, shadow=0.3)
        iguana = taper([(0.98, 0.93), (1.04, 0.92), (1.10, 0.925), (1.16, 0.93)], 0.025, 0.006)
        cv.shape(iguana, '#3a3a36', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    return fin(cv, 'gold', 'gold')


def beetle(cv, x, y, s, col, ang=0):
    legs = Z()
    for k in (-1, 0, 1):
        for sg in (-1, 1):
            legs = union(legs, line([(x, y + k * s * 0.25), (x + sg * s * 0.55, y + k * s * 0.35 + s * 0.15)], max(0.002, s * 0.06)))
    cv.over('#1a1410', rot(legs, ang, x, y) * 0.9)
    bm = rot(union(ellp(x, y + s * 0.12, s * 0.3, s * 0.42), ell(x, y - s * 0.4, s * 0.2, s * 0.14), ell(x, y - s * 0.58, s * 0.11, s * 0.08)), ang, x, y)
    cv.shape(bm, col, bevel=s * 0.12, gloss=0.8, shadow=0.25, outline=0.55, ow=0.004)
    cv.mul(rot(line([(x, y - s * 0.28), (x, y + s * 0.5)], max(0.002, s * 0.04)), ang, x, y) * bm, 0.4)
    cv.add('#ffffff', ell(x, y - s * 0.4, s * 0.04) * 0.9)


def twinflower(cv, x, base, s):
    st = union(sline([(x, base), (x - s * 0.02, base - s * 0.5), (x, base - s * 0.75)], s * 0.035),
               sline([(x, base - s * 0.75), (x - s * 0.16, base - s * 0.9), (x - s * 0.24, base - s * 0.78)], s * 0.03),
               sline([(x, base - s * 0.75), (x + s * 0.16, base - s * 0.92), (x + s * 0.24, base - s * 0.8)], s * 0.03))
    cv.shape(st, '#8a5a3a', bevel=s * 0.01, shadow=0.2, outline=0.5)
    lv = union(ellp(x - s * 0.12, base - s * 0.05, s * 0.1, s * 0.06, -20), ellp(x + s * 0.12, base - s * 0.06, s * 0.1, s * 0.06, 20))
    cv.shape(lv, '#4a8a3a', bevel=s * 0.03, gloss=0.4, shadow=0.2, outline=0.55)
    for sg in (-1, 1):
        bx, by = x + sg * s * 0.24, base - s * 0.70
        bell = poly([(bx - s * 0.06, by - s * 0.08), (bx + s * 0.06, by - s * 0.08), (bx + s * 0.1, by + s * 0.08), (bx - s * 0.1, by + s * 0.08)])
        cv.shape(union(bell, ell(bx, by + s * 0.08, s * 0.1, s * 0.03)), '#f4a8c8', bevel=s * 0.04, gloss=0.5, shadow=0.25, outline=0.55)


@reg
def hz_linnean_society():
    cv = Canvas(70304)
    if ICON:
        K.interior(cv, '#1c120c', '#6a4626', cx=0.5, cy=0.3)
        mah = '#7a3420'
        cv.shape(rect(0.13, 0.31, 0.87, 0.94), vgrad('#8a3c24', '#4a1c10', 0.31, 0.94), bevel=0.014, gloss=0.3, shadow=0.5)
        cv.shape(rect(0.10, 0.28, 0.90, 0.33), '#9a4a2c', bevel=0.01, gloss=0.4, shadow=0.3)
        pulls = []
        for (y0, y1) in ((0.35, 0.44), (0.45, 0.53)):
            for (x0, x1) in ((0.16, 0.49), (0.51, 0.84)):
                cv.shape(rect(x0, y0, x1, y1), mah, bevel=0.008, gloss=0.3, shadow=0.15)
                pulls.append(((x0 + x1) / 2, (y0 + y1) / 2))
        for (x0, x1) in ((0.16, 0.49), (0.51, 0.84)):
            cv.shape(rect(x0, 0.83, x1, 0.92), mah, bevel=0.008, gloss=0.3, shadow=0.15)
            pulls.append(((x0 + x1) / 2, 0.875))
        for (x, y) in pulls:
            cv.shape(rrect(x - 0.035, y - 0.012, x + 0.035, y + 0.012, 0.01), '#e0b050', bevel=0.005, gloss=0.7, shadow=0.2, outline=0.5)
        # the open drawer of pinned beetles
        cv.shape(rect(0.15, 0.54, 0.85, 0.57), '#120804', bevel=0.0, shadow=0, outline=0.3)
        tray = poly([(0.17, 0.55), (0.83, 0.55), (0.92, 0.72), (0.08, 0.72)])
        cv.shape(tray, '#5a2414', bevel=0.006, gloss=0.2, shadow=0.45)
        inner = poly([(0.20, 0.565), (0.80, 0.565), (0.875, 0.705), (0.125, 0.705)])
        cv.shape(inner, vgrad('#ece2c8', '#fbf6e8', 0.56, 0.71), bevel=0.004, depth=-1, shadow=0, outline=0.4)
        cols = ('#3aa060', '#3a6ad0', '#c8802a', '#2a2a2a', '#c83a2a')
        for r_, (y, s, n) in enumerate(((0.60, 0.032, 5), (0.665, 0.038, 5))):
            for k in range(n):
                t = (k + 0.5) / n
                xl = 0.20 + (0.125 - 0.20) * (y - 0.565) / 0.14
                xr = 0.80 + (0.875 - 0.80) * (y - 0.565) / 0.14
                beetle(cv, xl + (xr - xl) * t, y, s, cols[(k + r_ * 2) % 5])
        cv.shape(rect(0.08, 0.72, 0.92, 0.81), '#8a3c22', bevel=0.01, gloss=0.35, shadow=0.35)
        cv.shape(rrect(0.43, 0.745, 0.57, 0.785, 0.004), '#e0b050', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.5)
        cv.shape(rect(0.448, 0.752, 0.552, 0.778), '#f6eed8', bevel=0.002, shadow=0, outline=0.3)
        cv.add('#ffcf70', rmask(0.5, 0.15, 0.6) ** 2 * 0.25)
        twinflower(cv, 0.68, 0.285, 0.26)
        return fin(cv, 'silver', 'silver')
    # ---- splash: the Linnean Society, 1 July 1858
    pan = '#5a2414'
    cv.fill(vgrad('#6a3020', '#3a160c', 0.0, 0.66))
    pm = Z()
    for x in np.arange(XMIN, XMAX + 0.1, 0.16):
        pm = union(pm, rect(x + 0.012, 0.04, x + 0.148, 0.30), rect(x + 0.012, 0.36, x + 0.148, 0.62))
    cv.shape(pm, pan, bevel=0.01, depth=-0.8, gloss=0.2, shadow=0, outline=0.35)
    cv.shape(band(0.0, 0.03), '#8a4a2a', bevel=0.008, gloss=0.3, shadow=0.3)
    # tall windows (sides)
    for x in (-0.16, 0.06, 0.94, 1.16):
        wm = union(rect(x - 0.06, 0.06, x + 0.06, 0.50), ell(x, 0.06, 0.06, 0.04))
        cv.shape(wm, vgrad('#e8eef0', '#a8c0d0', 0.02, 0.5), bevel=0.01, depth=-1, shadow=0, outline=0.6)
        cv.over('#5a3a28', union(rect(x - 0.004, 0.02, x + 0.004, 0.5), rect(x - 0.06, 0.27, x + 0.06, 0.28)) * wm)
        cv.add('#fff4d8', blur(wm, 0.03) * 0.25)
    # glass-fronted cabinets of dried plants
    for (x0, x1) in ((0.15, 0.33), (0.67, 0.85)):
        cv.shape(rect(x0, 0.12, x1, 0.60), '#6a2c18', bevel=0.012, gloss=0.3, shadow=0.45)
        for r_ in range(4):
            y = 0.15 + r_ * 0.11
            for c in range(3):
                sx = x0 + 0.02 + c * (x1 - x0 - 0.04) / 3.0
                sw = (x1 - x0 - 0.04) / 3.0 - 0.01
                cv.shape(rect(sx, y, sx + sw, y + 0.09), '#e8dcbc', bevel=0.002, shadow=0.15, outline=0.35)
                pts = [(sx + sw / 2, y + 0.085), (sx + sw / 2 + 0.008 * math.sin(c + r_), y + 0.04), (sx + sw / 2, y + 0.015)]
                cv.over('#6a8a4a', union(line(pts, 0.004), X.leaf(sx + sw / 2 - 0.01, y + 0.05, 0.02, -150), X.leaf(sx + sw / 2 + 0.01, y + 0.035, 0.02, -30)) * 0.9)
        gm = rect(x0 + 0.01, 0.13, x1 - 0.01, 0.59)
        cv.add('#ffffff', gm * lines([((x0 + 0.03, 0.55), (x0 + 0.1, 0.18)), ((x0 + 0.08, 0.57), (x0 + 0.15, 0.25))], 0.01, soft=3) * 0.18)
        cv.over('#3a1608', union(rect(x0 + 0.005, 0.12, x0 + 0.012, 0.60), rect((x0 + x1) / 2 - 0.004, 0.12, (x0 + x1) / 2 + 0.004, 0.60), rect(x1 - 0.012, 0.12, x1 - 0.005, 0.60)))
    # the portrait of the botanist holding a twinflower
    cv.shape(rect(0.41, 0.06, 0.59, 0.32), '#d8a840', bevel=0.012, gloss=0.6, shadow=0.45)
    cv.shape(rect(0.43, 0.08, 0.57, 0.30), vgrad('#3a3a2a', '#1a1a10', 0.08, 0.3), bevel=0.004, depth=-1, shadow=0, outline=0.4)
    pb = poly([(0.44, 0.30), (0.45, 0.22), (0.50, 0.20), (0.55, 0.22), (0.56, 0.30)])
    cv.shape(pb, '#6a4a2a', bevel=0.01, gloss=0.2, shadow=0.2, outline=0.4)
    cv.shape(ell(0.50, 0.165, 0.032, 0.038), '#e0b898', bevel=0.012, gloss=0.3, shadow=0.15, outline=0.4)
    cv.shape(union(ellp(0.47, 0.15, 0.015, 0.03), ellp(0.53, 0.15, 0.015, 0.03), ell(0.50, 0.135, 0.03, 0.018)), '#d8d4cc', bevel=0.006, shadow=0, outline=0.3)
    cv.over('#2a1a10', ells([(0.489, 0.165, 0.004, 0.004), (0.511, 0.165, 0.004, 0.004)]))
    twinflower(cv, 0.535, 0.29, 0.07)
    cv.shape(ell(0.53, 0.27, 0.01), '#e0b898', bevel=0.003, shadow=0, outline=0.4)
    # gas lamps
    for x in (0.37, 0.63, -0.02, 1.02):
        cv.shape(union(line([(x, 0.30), (x, 0.24)], 0.006), line([(x, 0.30), (x - 0.03 * (1 if x > 0.5 else -1), 0.33)], 0.006)), '#c89a40', bevel=0.002, shadow=0.2, outline=0.45)
        cv.glow(ell(x, 0.22, 0.02), '#ffd070', 0.06, 0.9)
        cv.shape(ell(x, 0.22, 0.02, 0.024), '#fff2c0', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#ffc860', rmask(0.5, 0.25, 0.9) ** 2 * 0.15)
    # floor
    cv.over(vgrad('#4a2a18', '#2a160c', 0.62, 1.0), band(0.62, 1.1))
    # the table of the officers, the secretary reading
    for (x, hc, bald) in ((0.37, '#c8c4bc', True), (0.63, '#4a2a18', False)):
        cv.shape(ell(x, 0.56, 0.045, 0.03), '#1e1e24', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.5)
        hd(cv, x, 0.51, 0.028, '#e0b090', d=0, expr='calm', hair='bald' if bald else 'short', hairc=hc, beard='short' if bald else None, beardc=hc)
    body(cv, (0.50, 0.44), (0.50, 0.60), 0.42, d=0, arms=([(0.465, 0.52), (0.475, 0.48)], [(0.535, 0.52), (0.525, 0.48)]),
         legs=(None, None), cloth='#1a1a20', skin='#e0b090', sleeve=0.95, head=(0.50, 0.39))
    cv.over('#f4f2ec', poly([(0.488, 0.44), (0.512, 0.44), (0.50, 0.48)]))
    hd(cv, 0.50, 0.39, 0.035, '#e0b090', d=0, expr='serene', hair='short', hairc='#5a3a20', beard='frizz', beardc='#5a3a20', look=(0, 1))
    mp = union(rot(rect(0.455, 0.45, 0.50, 0.51), 6, 0.48, 0.48), rot(rect(0.50, 0.45, 0.545, 0.51), -6, 0.52, 0.48))
    cv.shape(mp, '#f4ecd8', bevel=0.003, gloss=0.1, shadow=0.3, outline=0.55)
    cv.over('#5a4a3a', lines([((0.465, 0.46 + 0.01 * k), (0.495, 0.465 + 0.01 * k)) for k in range(4)] + [((0.505, 0.465 + 0.01 * k), (0.535, 0.46 + 0.01 * k)) for k in range(4)], 0.002) * mp * 0.5)
    tb = rect(0.26, 0.58, 0.74, 0.72)
    cv.shape(tb, vgrad('#2f5a34', '#1a3a1e', 0.58, 0.72), bevel=0.01, gloss=0.2, shadow=0.45)
    cv.shape(rect(0.25, 0.575, 0.75, 0.595), '#3a6a40', bevel=0.006, gloss=0.3, shadow=0.15)
    cv.shape(union(rect(0.30, 0.555, 0.36, 0.58), rect(0.62, 0.56, 0.69, 0.58)), '#f2ead6', bevel=0.003, shadow=0.2, outline=0.5)
    cv.shape(union(rect(0.555, 0.545, 0.575, 0.58), ell(0.565, 0.545, 0.012, 0.006)), '#c8a040', bevel=0.003, gloss=0.5, shadow=0.2)
    # the fellows, seen from behind in their rows
    for (y, s, dx, bench) in ((0.73, 0.075, 0.105, True), (0.84, 0.095, 0.13, True), (0.98, 0.12, 0.17, False)):
        if bench:
            cv.shape(band(y + s * 0.35, y + s * 0.6), '#5a3018', bevel=0.006, gloss=0.3, shadow=0.35)
        x = XMIN + dx * 0.4 + cv.rng.random() * 0.03
        while x < XMAX + 0.05:
            xx = x + (cv.rng.random() - 0.5) * 0.02
            coat = ('#16161c', '#1e1c22', '#22202a', '#18181a')[int(cv.rng.integers(0, 4))]
            sh_ = union(ellp(xx, y + s * 0.15, s * 0.42, s * 0.3), rect(xx - s * 0.42, y + s * 0.15, xx + s * 0.42, y + s * 0.6))
            cv.shape(sh_, coat, bevel=s * 0.12, gloss=0.25, shadow=0.35, outline=0.5)
            cv.shape(rect(xx - s * 0.08, y - s * 0.2, xx + s * 0.08, y - s * 0.05), '#e0b090', bevel=0.004, shadow=0, outline=0.4)
            cv.over('#f4f2ec', rect(xx - s * 0.13, y - s * 0.12, xx + s * 0.13, y - s * 0.04) * 0.9)
            hm = ellp(xx, y - s * 0.32, s * 0.17, s * 0.2)
            hc = ('#3a2414', '#5a3a20', '#a8a49c', '#2a1a10', '#8a5a30', '#c8c4bc')[int(cv.rng.integers(0, 6))]
            cv.shape(hm, '#e0b090', bevel=s * 0.06, gloss=0.2, shadow=0.15, outline=0.5)
            if cv.rng.random() < 0.25:
                cv.over(hc, sub(hm, ellp(xx, y - s * 0.38, s * 0.1, s * 0.1)) * band(y - s * 0.4, y) * 0.95)
            else:
                cv.over(hc, hm * band(y - s * 0.6, y - s * 0.16) * 0.95)
            cv.over('#c8906a', union(ellp(xx - s * 0.17, y - s * 0.3, s * 0.03, s * 0.05), ellp(xx + s * 0.17, y - s * 0.3, s * 0.03, s * 0.05)))
            x += dx * (0.9 + 0.25 * cv.rng.random())
    cv.add('#ffc860', vmask(1.0, 0.5) * 0.04)
    return fin(cv, 'silver', 'silver')


def ridge_map(cv, x0, y0, x1, y1, rw=0.16):
    """Ocean-floor relief map: Americas left, Africa right, the mid-ocean ridge with its rift, fracture zones."""
    mm = rect(x0, y0, x1, y1)
    cv.over(hgrad('#4a86c0', '#3a76b4', x0, x1), mm)
    w, h = x1 - x0, y1 - y0
    xr = lambda t: x0 + w * (0.5 + 0.08 * math.sin(t * 5.0 + 0.6))
    segs = 5
    ridge = Z()
    rift = Z()
    for k in range(segs):
        ta, tb = k / float(segs), (k + 1) / float(segs)
        off = (0.03 if k % 2 else -0.025) * w
        pts = [(xr(t) + off, y0 + h * t) for t in np.linspace(ta, tb, 8)]
        ridge = union(ridge, taper(pts, w * rw, w * rw))
        rift = union(rift, line(pts, max(0.006, w * rw * 0.1)))
        if k:
            yy = y0 + h * ta
            rift = union(rift, line([(x0 + w * 0.22, yy), (x1 - w * 0.22, yy)], max(0.003, w * 0.006)))
    ridge = ridge * mm
    cv.over('#7aaad0', blur(ridge, 0.03) * mm * 0.8)
    cv.over(hgrad('#c8b080', '#8a7048', x0 + w * 0.4, x0 + w * 0.6), ridge * 0.9)
    cv.mul(ridge * np.clip((np.sin((YN - y0) / h * 90) + 0.3) * 0.5, 0, 1), 0.18)
    cv.over('#1a2a40', rift * mm * 0.85)
    for (side, col) in ((0, '#9a8a5a'), (1, '#a8885a')):
        pts = []
        for t in np.linspace(0, 1, 9):
            xx = (x0 + w * (0.10 + 0.05 * math.sin(t * 7 + 1))) if side == 0 else (x1 - w * (0.10 + 0.05 * math.sin(t * 6 + 2)))
            pts.append((xx, y0 + h * t))
        edge = [(x0 - 0.01, y0), (x0 - 0.01, y1)] if side == 0 else [(x1 + 0.01, y0), (x1 + 0.01, y1)]
        lm = poly(pts + edge[::-1] if side == 0 else pts + edge[::-1]) * mm
        cv.over('#6aa0c8', blur(lm, 0.02) * mm * 0.6)
        cv.over(col, lm)
        cv.over('#6a8a4a', lm * np.clip((noise(cv.rng, 20, 2) - 0.5) * 3, 0, 1) * 0.6)
    return mm


@reg
def hz_lamont_geological_observatory():
    cv = Canvas(70305)
    if ICON:
        cv.fill(vgrad('#6a4a30', '#3a2616'))
        cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.05, 1, 0.17)], 0.006), 0.3)
        cv.shape(rect(0.15, 0.17, 0.85, 0.87), '#f2ead6', bevel=0.006, gloss=0.05, shadow=0.5)
        ridge_map(cv, 0.17, 0.19, 0.83, 0.85, rw=0.30)
        for x0 in (0.09, 0.83):
            cv.shape(rrect(x0, 0.14, x0 + 0.08, 0.90, 0.035), hgrad('#d8ccb0', '#fbf6ea', x0, x0 + 0.05), bevel=0.035, depth=1.3, gloss=0.35, shadow=0.4)
        # the sediment core tube lying across
        a = -24
        cx, cy = 0.50, 0.66
        tube = rot(rrect(cx - 0.40, cy - 0.045, cx + 0.40, cy + 0.045, 0.04), a, cx, cy)
        cv.shape(tube, vgrad('#e8eef4', '#6a7684', cy - 0.1, cy + 0.1), bevel=0.03, gloss=0.7, shadow=0.5, outline=0.65)
        win = rot(rect(cx - 0.22, cy - 0.028, cx + 0.26, cy + 0.028), a, cx, cy)
        layers = Z()
        cols = ('#7a6a4a', '#9a8a6a', '#5a5a4a', '#b8a888', '#6a5a3a', '#8a7a5a')
        for k in range(12):
            seg = rot(rect(cx - 0.22 + k * 0.04, cy - 0.03, cx - 0.18 + k * 0.04, cy + 0.03), a, cx, cy) * win
            cv.over(cols[k % 6], seg)
        cv.over('#1a1a1a', inner_edge(win, 0.008) * 0.6)
        for s_ in (-1, 1):
            cv.shape(rot(rrect(cx + s_ * 0.40 - 0.03, cy - 0.055, cx + s_ * 0.40 + 0.03, cy + 0.055, 0.015), a, cx, cy), '#c83a2a', bevel=0.012, gloss=0.5, shadow=0.2, outline=0.6)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the estate on the Palisades, the 1950s
    cv.fill(vgrad('#5a9ed8', '#e6eef0', 0.0, 0.34))
    cv.shape(union(band(0.29, 0.40), ells([(x, 0.30, 0.12, 0.03) for x in np.arange(XMIN, XMAX, 0.2)])), vgrad('#8a9ab0', '#6a7a8a', 0.27, 0.4), bevel=0.02, shadow=0, outline=0.2)
    cv.over(vgrad('#7aa0c0', '#3a6a90', 0.38, 0.62), band(0.38, 0.64))
    gl = Z()
    for _ in range(30):
        x, y = randx(cv.rng), 0.40 + 0.2 * cv.rng.random()
        gl = union(gl, line([(x, y), (x + 0.04, y)], 0.002))
    cv.add('#ffffff', gl * 0.35)
    # the white research schooner on the river
    sx, sb = 0.42, 0.50
    cv.add('#ffffff', line([(sx - 0.16, sb + 0.004), (sx - 0.06, sb + 0.002)], 0.004) * 0.5)
    survey_ship(cv, sx, sb, 0.13, sails=False, hull='#f4f4f0', sail='#e8e4d8')
    cv.shape(rect(sx + 0.005, sb - 0.04, sx + 0.016, sb - 0.016), '#c8b070', bevel=0.002, shadow=0, outline=0.4)
    K.puff(cv, sx + 0.01, sb - 0.05, 0.012, n=3, col='#d8d8d8', drift=(-0.03, -0.01), a=0.6)
    # autumn woods on the cliff top
    for k in range(18):
        x = XMIN + (XMAX - XMIN) * cv.rng.random()
        if 0.15 < x < 0.62:
            continue
        col = ('#d86a2a', '#e8a030', '#b8402a', '#c8902a', '#8a7a3a')[int(cv.rng.integers(0, 5))]
        blobtree(cv, x, 0.66, 0.22 + 0.1 * cv.rng.random(), col, '#4a3020', n=5, sh=0.2)
    # the stone mansion
    hx0, hx1 = 0.66, 1.02
    cv.shape(rect(hx0, 0.26, hx1, 0.66), '#a89a86', bevel=0.012, gloss=0.2, shadow=0.45)
    tex(cv, rect(hx0, 0.26, hx1, 0.66), 0.25, 60)
    cv.shape(poly([(hx0 - 0.02, 0.27), (hx0 + 0.06, 0.16), (hx1 - 0.06, 0.16), (hx1 + 0.02, 0.27)]), '#4a5260', bevel=0.012, gloss=0.3, shadow=0.3)
    for x in (hx0 + 0.07, hx1 - 0.07):
        cv.shape(rect(x - 0.015, 0.10, x + 0.015, 0.18), '#9a8a76', bevel=0.004, shadow=0.2)
    wm = Z()
    for r_ in range(3):
        for c in range(4):
            x = hx0 + 0.045 + c * 0.09
            y = 0.31 + r_ * 0.11
            wm = union(wm, rect(x - 0.022, y, x + 0.022, y + 0.07))
    cv.shape(wm, vgrad('#c8dce8', '#5a7a8a', 0.3, 0.6), bevel=0.004, depth=-1, shadow=0, outline=0.5)
    cv.over('#f2eee6', lines([((hx0 + 0.045 + c * 0.09, 0.3), (hx0 + 0.045 + c * 0.09, 0.6)) for c in range(4)], 0.004) * wm)
    if WIDE:
        blobtree(cv, 1.16, 0.66, 0.36, '#d8702a', '#4a3020')
        blobtree(cv, -0.2, 0.66, 0.40, '#c8902a', '#4a3020')
    # racks of mud cores by the house
    cv.shape(rect(0.74, 0.50, 0.98, 0.72), '#7a5434', bevel=0.008, gloss=0.3, shadow=0.45)
    for r_ in range(4):
        for c in range(9):
            x, y = 0.76 + c * 0.025, 0.52 + r_ * 0.05
            cv.shape(ell(x + 0.01, y + 0.02, 0.011), '#9aa4ae', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
            cv.over(('#6a5a3a', '#8a7a5a', '#5a5a4a')[(r_ + c) % 3], ell(x + 0.01, y + 0.02, 0.007))
    # the terrace and its balustrade
    cv.over(vgrad('#c8bca8', '#8a8070', 0.66, 1.0), band(0.66, 1.1))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.72, 0.80, 0.90)] + [((x, 0.66), (x - 0.1 * (x - 0.5), 1.0)) for x in np.arange(XMIN, XMAX, 0.12)], 0.003) * band(0.66, 1.1), 0.15)
    bm = Z()
    for x in np.arange(XMIN, 0.70, 0.03):
        bm = union(bm, union(ell(x, 0.62, 0.008, 0.014), rect(x - 0.005, 0.60, x + 0.005, 0.655)))
    cv.shape(bm, '#e2dacb', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.45)
    cv.shape(union(rect(XMIN - 0.1, 0.585, 0.72, 0.605), rect(XMIN - 0.1, 0.655, 0.72, 0.675)), '#ece4d4', bevel=0.006, gloss=0.3, shadow=0.3)
    # the drafting table and the woman inking the map of the Atlantic floor
    cv.shape(union(line([(0.30, 0.95), (0.36, 0.72)], 0.012), line([(0.50, 0.95), (0.44, 0.72)], 0.012)), '#5a5048', bevel=0.004, shadow=0.3, outline=0.5)
    board = poly([(0.25, 0.73), (0.53, 0.73), (0.50, 0.58), (0.28, 0.58)])
    cv.shape(board, '#d8cdb4', bevel=0.006, gloss=0.15, shadow=0.4)
    ridge_map(cv, 0.29, 0.595, 0.49, 0.715)
    cv.shape(sline([(0.35, 0.86), (0.33, 0.95)], 0.01), '#4a4440', bevel=0.003, shadow=0.3, outline=0.5)
    cv.shape(ell(0.35, 0.86, 0.04, 0.01), '#4a4440', bevel=0.004, shadow=0.2, outline=0.5)
    sk = '#e8b896'
    body(cv, (0.19, 0.66), (0.20, 0.82), 0.40, d=1, arms=([(0.24, 0.73), (0.30, 0.70)], [(0.25, 0.71), (0.33, 0.66)]),
         legs=([(0.27, 0.84), (0.27, 0.95)], [(0.28, 0.83), (0.29, 0.95)]), cloth='#dce8f2', skin=sk, legc=sk, shoe='#2a2a30',
         sleeve=0.45, head=(0.195, 0.605), robe=[(0.16, 0.79), (0.24, 0.79), (0.30, 0.86), (0.18, 0.88)], robec='#4a4a5a')
    hd(cv, 0.20, 0.605, 0.034, sk, d=1, expr='calm', hair='bun', hairc='#5a3a22', look=(1, 0.6))
    cv.shape(line([(0.33, 0.66), (0.355, 0.64)], 0.005), '#1a1a1a', bevel=0, shadow=0.2, outline=0.3)
    # men carrying a long core tube past the racks
    tb = line([(0.48, 0.70), (0.88, 0.69)], 0.018)
    for (x, sk_, cl) in ((0.56, '#d8a07a', '#f2f2ee'), (0.80, '#b07a52', '#c8dcf0')):
        body(cv, (x, 0.70), (x + 0.005, 0.85), 0.46, d=1, arms=([(x - 0.03, 0.75), (x - 0.01, 0.705)], [(x + 0.045, 0.75), (x + 0.03, 0.70)]),
             legs=([(x - 0.03, 0.92), (x - 0.05, 1.0)], [(x + 0.04, 0.92), (x + 0.06, 1.0)]), cloth=cl, skin=sk_, legc='#3a3a44', shoe='#1a1410',
             sleeve=0.4, head=(x + 0.005, 0.645))
        hd(cv, x + 0.005, 0.645, 0.036, sk_, d=1, expr='calm', hair='short', hairc='#2a1a10')
    cv.shape(tb, vgrad('#eef2f6', '#6a7684', 0.685, 0.71), bevel=0.006, gloss=0.7, shadow=0.35, outline=0.6)
    for (x, sk_) in ((0.55, '#d8a07a'), (0.59, '#d8a07a'), (0.79, '#b07a52'), (0.83, '#b07a52')):
        cv.shape(ell(x, 0.70, 0.011), sk_, bevel=0.004, shadow=0, outline=0.5)
    return fin(cv, 'gold', 'gold')


def species_tile(cv, x, y, w, h, kind, band_col):
    cv.shape(rect(x, y, x + w, y + h), band_col, bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    ix0, iy0, ix1, iy1 = x + w * 0.08, y + h * 0.08, x + w * 0.92, y + h * 0.92
    cv.over(vgrad('#f4f6f2', '#d8e0e4', iy0, iy1), rect(ix0, iy0, ix1, iy1))
    cx, cy, s = (ix0 + ix1) / 2, (iy0 + iy1) / 2, min(ix1 - ix0, iy1 - iy0)
    if kind == 'tiger':
        hm = union(ell(cx, cy + s * 0.04, s * 0.32, s * 0.28), ell(cx - s * 0.24, cy - s * 0.2, s * 0.08), ell(cx + s * 0.24, cy - s * 0.2, s * 0.08))
        cv.shape(hm, '#e8862a', bevel=s * 0.08, gloss=0.3, shadow=0.15, outline=0.5)
        cv.over('#1a1410', lines([((cx - s * 0.3, cy), (cx - s * 0.14, cy + s * 0.04)), ((cx + s * 0.3, cy), (cx + s * 0.14, cy + s * 0.04)), ((cx, cy - s * 0.22), (cx, cy - s * 0.1))], max(0.003, s * 0.04)) * hm)
        cv.over('#f6f0e6', ell(cx, cy + s * 0.16, s * 0.16, s * 0.1) * hm)
        cv.over('#1a1410', ells([(cx - s * 0.11, cy - s * 0.02, s * 0.03, s * 0.03), (cx + s * 0.11, cy - s * 0.02, s * 0.03, s * 0.03), (cx, cy + s * 0.1, s * 0.04, s * 0.025)]))
    elif kind == 'frog':
        fm = union(ell(cx, cy + s * 0.08, s * 0.32, s * 0.2), ell(cx - s * 0.16, cy - s * 0.1, s * 0.08), ell(cx + s * 0.16, cy - s * 0.1, s * 0.08))
        cv.shape(fm, '#3ab83a', bevel=s * 0.08, gloss=0.5, shadow=0.15, outline=0.5)
        cv.over('#1a1410', ells([(cx - s * 0.16, cy - s * 0.1, s * 0.035, s * 0.035), (cx + s * 0.16, cy - s * 0.1, s * 0.035, s * 0.035)]))
        cv.over('#e86a1a', ells([(cx - s * 0.32, cy + s * 0.26, s * 0.06, s * 0.03), (cx + s * 0.32, cy + s * 0.26, s * 0.06, s * 0.03)]))
    elif kind == 'orchid':
        pm = Z()
        for k in range(5):
            a = math.radians(-90 + k * 72)
            pm = union(pm, ellp(cx + s * 0.18 * math.cos(a), cy + s * 0.18 * math.sin(a), s * 0.17, s * 0.1, math.degrees(a)))
        cv.shape(pm, '#e870c0', bevel=s * 0.05, gloss=0.4, shadow=0.15, outline=0.5)
        cv.shape(ell(cx, cy + s * 0.06, s * 0.1, s * 0.12), '#a8287a', bevel=s * 0.04, gloss=0.4, shadow=0, outline=0.5)
    elif kind == 'albatross':
        wm = union(poly([(cx - s * 0.45, cy - s * 0.02), (cx, cy - s * 0.06), (cx + s * 0.45, cy - s * 0.02), (cx, cy + s * 0.04)]))
        cv.shape(wm, '#3a3a40', bevel=s * 0.03, gloss=0.3, shadow=0.15, outline=0.5)
        cv.shape(union(ellp(cx, cy, s * 0.17, s * 0.07), ell(cx + s * 0.18, cy - s * 0.03, s * 0.06)), '#fbfbf8', bevel=s * 0.04, gloss=0.3, shadow=0, outline=0.5)
        cv.over('#f0c050', poly([(cx + s * 0.22, cy - s * 0.04), (cx + s * 0.34, cy - s * 0.01), (cx + s * 0.22, cy)]))
    elif kind == 'coral':
        cm = Z()
        for (a, l) in ((-90, 0.38), (-60, 0.3), (-120, 0.3), (-40, 0.2), (-140, 0.2)):
            r = math.radians(a)
            cm = union(cm, line([(cx, cy + s * 0.32), (cx + s * l * math.cos(r), cy + s * 0.32 + s * l * math.sin(r) * 1.5)], max(0.004, s * 0.08)))
        cv.shape(cm, '#f08060', bevel=s * 0.03, gloss=0.4, shadow=0.15, outline=0.5)
    elif kind == 'turtle':
        cv.shape(union(ellp(cx - s * 0.25, cy - s * 0.12, s * 0.12, s * 0.05, -30), ellp(cx + s * 0.25, cy - s * 0.12, s * 0.12, s * 0.05, 30),
                       ell(cx, cy - s * 0.28, s * 0.07)), '#8aa06a', bevel=s * 0.03, gloss=0.3, shadow=0.15, outline=0.5)
        cv.shape(ell(cx, cy + s * 0.02, s * 0.22, s * 0.27), '#6a5a2a', bevel=s * 0.08, gloss=0.4, shadow=0.15, outline=0.5)
    elif kind == 'panda':
        cv.shape(union(ell(cx - s * 0.2, cy - s * 0.2, s * 0.08), ell(cx + s * 0.2, cy - s * 0.2, s * 0.08)), '#1a1a1e', bevel=s * 0.03, shadow=0.1, outline=0.5)
        hm = ell(cx, cy + s * 0.02, s * 0.28, s * 0.24)
        cv.shape(hm, '#f8f8f4', bevel=s * 0.08, gloss=0.3, shadow=0.1, outline=0.5)
        cv.over('#1a1a1e', union(ellp(cx - s * 0.1, cy, s * 0.06, s * 0.08, 25), ellp(cx + s * 0.1, cy, s * 0.06, s * 0.08, -25), ell(cx, cy + s * 0.12, s * 0.04, s * 0.025)))


RL_COLS = ('#2e9a3e', '#9ac22a', '#f0d020', '#f08a1a', '#d82a20')


@reg
def hz_red_list():
    cv = Canvas(70306)
    if ICON:
        cv.fill(rgrad(0.5, 0.42, 0.8, '#ffffff', '#c8d0d8'))
        cv.mul(blur(ell(0.52, 0.93, 0.36, 0.04), 0.02), 0.45)
        red = '#c8201c'
        # covers (a thick book standing open in a V)
        lc = poly([(0.08, 0.36), (0.50, 0.28), (0.50, 0.90), (0.08, 0.92)])
        rc = poly([(0.92, 0.36), (0.50, 0.28), (0.50, 0.90), (0.92, 0.92)])
        cv.shape(union(lc, rc), red, bevel=0.012, gloss=0.4, shadow=0.45, outline=0.65)
        for sg in (-1, 1):
            for k in range(3):
                o = 0.012 + k * 0.012
                pg = poly([(0.5 + sg * (0.40 - o), 0.36 - o * 0.25), (0.5, 0.30 - o * 0.1), (0.5, 0.88), (0.5 + sg * (0.40 - o), 0.90 - o * 0.4)])
                cv.shape(pg, ('#e8e4dc', '#f2eee8', '#fbfaf6')[k], bevel=0.004, gloss=0.05, shadow=0.1, outline=0.4)
        cv.mul(line([(0.5, 0.31), (0.5, 0.89)], 0.012), 0.5)
        # panda (left page), seedling (right page)
        px, py, s = 0.29, 0.56, 0.24
        cv.shape(union(ell(px - s * 0.22, py - s * 0.22, s * 0.09), ell(px + s * 0.22, py - s * 0.22, s * 0.09)), '#1a1a1e', bevel=0.008, shadow=0.1, outline=0.5)
        cv.shape(ell(px, py + s * 0.28, s * 0.3, s * 0.2), '#1a1a1e', bevel=0.012, gloss=0.3, shadow=0.1, outline=0.5)
        hm = ell(px, py, s * 0.3, s * 0.26)
        cv.shape(hm, '#fbfbf8', bevel=0.016, gloss=0.3, shadow=0.15, outline=0.6)
        cv.over('#1a1a1e', union(ellp(px - s * 0.11, py - s * 0.01, s * 0.065, s * 0.09, 25), ellp(px + s * 0.11, py - s * 0.01, s * 0.065, s * 0.09, -25), ell(px, py + s * 0.12, s * 0.045, s * 0.03)))
        cv.over('#ffffff', ells([(px - s * 0.1, py - s * 0.03, s * 0.02, s * 0.02), (px + s * 0.1, py - s * 0.03, s * 0.02, s * 0.02)]))
        sx, sy = 0.71, 0.66
        cv.shape(ell(sx, sy, 0.09, 0.03), '#8a5a2c', bevel=0.01, gloss=0.2, shadow=0.15, outline=0.5)
        cv.shape(taper(bez((sx, sy - 0.01), (sx - 0.02, sy - 0.12), (sx + 0.005, sy - 0.2)), 0.016, 0.01), '#5aa83a', bevel=0.005, shadow=0.15, outline=0.5)
        cv.shape(union(X.leaf(sx - 0.06, sy - 0.21, 0.12, -160), X.leaf(sx + 0.065, sy - 0.23, 0.12, -20)), '#6ac84a', bevel=0.01, gloss=0.4, shadow=0.15, outline=0.55)
        # the category colour band
        for sg, x0 in ((-1, 0.14), (1, 0.56)):
            for k, c in enumerate(RL_COLS):
                xa = x0 + k * 0.06
                cv.shape(rect(xa, 0.78, xa + 0.055, 0.82), c, bevel=0.004, gloss=0.3, shadow=0.1, outline=0.4)
        cv.shape(poly([(0.53, 0.30), (0.57, 0.30), (0.57, 0.20), (0.55, 0.22), (0.53, 0.20)]), '#2e9a3e', bevel=0.004, shadow=0.2, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the conference hall
    cv.fill(vgrad('#eef1f2', '#c8ced2', 0.0, 0.6))
    cv.shape(band(0.0, 0.035), '#f8f8f6', bevel=0.004, shadow=0.2)
    cv.add('#ffffff', rects([(x, 0.005, x + 0.12, 0.025) for x in np.arange(XMIN, XMAX, 0.2)]) * 0.8)
    if WIDE:
        for x in (-0.18, 1.06):
            cv.shape(rect(x, 0.06, x + 0.12, 0.56), vgrad('#cfe6f6', '#8ab8d8', 0.06, 0.56), bevel=0.006, depth=-1, shadow=0, outline=0.5)
            cv.over('#9aa4ac', rects([(x + 0.058, 0.06, x + 0.062, 0.56), (x, 0.30, x + 0.12, 0.305)]))
            K.tree(cv, x + 0.06, 0.62, 0.2, 'round', leaf='#4a9a4a', trunk='#6a5a4a')
    # the wall screen of species
    cv.shape(rect(0.02, 0.06, 0.98, 0.50), '#141a24', bevel=0.008, gloss=0.3, shadow=0.45)
    cv.glow(rect(0.03, 0.07, 0.97, 0.49), '#4a8ac8', 0.03, 0.25)
    kinds = ('tiger', 'frog', 'orchid', 'albatross', 'coral', 'turtle', 'panda')
    tw, th = 0.145, 0.128
    for r_ in range(3):
        for c in range(6):
            x = 0.04 + c * (tw + 0.012)
            y = 0.08 + r_ * (th + 0.012)
            species_tile(cv, x, y, tw, th, kinds[(c * 2 + r_ * 3) % 7], RL_COLS[(c + r_ * 2) % 5])
    # floor
    cv.over(vgrad('#b8bec4', '#8a929a', 0.56, 1.0), band(0.56, 1.1))
    # rows of delegates at long tables, facing the screen
    skins = ('#e8b896', '#c88a5a', '#8a5a3a', '#f0c8a8', '#b07850', '#5a3a28')
    hairs = ('#1a1410', '#3a2414', '#c8c4bc', '#8a5a30', '#2a1a10', '#d8c070')
    clothes = ('#3a4a6a', '#6a3a3a', '#2a2a30', '#4a6a5a', '#8a6a9a', '#c8a050', '#e8e8ea', '#3a6a8a')
    for (ty, s, dx) in ((0.60, 0.07, 0.085), (0.72, 0.09, 0.11)):
        x = XMIN + 0.04
        rowm = []
        while x < XMAX:
            xx = x + (cv.rng.random() - 0.5) * 0.02
            cl = clothes[int(cv.rng.integers(0, 8))]
            sh_ = union(ellp(xx, ty - s * 0.15, s * 0.45, s * 0.3), rect(xx - s * 0.45, ty - s * 0.15, xx + s * 0.45, ty + s * 0.3))
            cv.shape(sh_, cl, bevel=s * 0.12, gloss=0.2, shadow=0.3, outline=0.5)
            hm = ellp(xx, ty - s * 0.6, s * 0.18, s * 0.21)
            sk = skins[int(cv.rng.integers(0, 6))]
            cv.shape(hm, sk, bevel=s * 0.06, gloss=0.2, shadow=0.15, outline=0.5)
            cv.over(hairs[int(cv.rng.integers(0, 6))], hm * band(ty - s * 0.9, ty - s * 0.5) * 0.95)
            x += dx * (0.9 + 0.3 * cv.rng.random())
        cv.shape(band(ty + s * 0.15, ty + s * 0.45), vgrad('#fbfbfa', '#d8dcde', ty + s * 0.15, ty + s * 0.45), bevel=0.006, gloss=0.3, shadow=0.4)
        x = XMIN + 0.1
        while x < XMAX:
            if cv.rng.random() < 0.6:
                cv.shape(poly([(x - 0.025, ty + s * 0.18), (x + 0.025, ty + s * 0.18), (x + 0.02, ty - s * 0.1), (x - 0.02, ty - s * 0.1)]), '#9aa2aa', bevel=0.004, gloss=0.5, shadow=0.25, outline=0.5)
            else:
                cv.shape(rot(rect(x - 0.02, ty + s * 0.2, x + 0.02, ty + s * 0.32), 8, x, ty + s * 0.26), '#fbfbf8', bevel=0.002, shadow=0.2, outline=0.4)
            x += 0.11 + 0.05 * cv.rng.random()
    # the near table and the field biologist with the red binder
    cv.shape(rect(XMIN - 0.1, 0.86, 0.70, 0.90), '#f4f4f2', bevel=0.008, gloss=0.4, shadow=0.45)
    cv.shape(rect(XMIN - 0.1, 0.90, 0.70, 1.1), '#a8aeb4', bevel=0.006, gloss=0.2, shadow=0.2)
    cv.shape(union(rect(0.12, 0.835, 0.30, 0.865), rect(0.32, 0.845, 0.42, 0.862)), '#fbfbf8', bevel=0.002, shadow=0.2, outline=0.45)
    sk = '#c8906a'
    b = body(cv, (0.79, 0.57), (0.81, 0.76), 0.52, d=-1, arms=([(0.78, 0.69), (0.71, 0.79)], [(0.75, 0.68), (0.655, 0.785)]),
             legs=([(0.83, 0.87), (0.84, 0.98)], [(0.79, 0.87), (0.77, 0.98)]), cloth='#a8a070', skin=sk, legc='#4a5a3a', shoe='#4a3020',
             sleeve=0.55, head=(0.80, 0.505))
    mud = np.clip((noise(cv.rng, 120, 1) - 0.45) * 4, 0, 1)
    cv.over('#6a4a28', b['mask'] * band(0.90, 1.0) * mud * 0.85)
    cv.shape(union(rect(0.755, 0.93, 0.80, 0.985), rect(0.82, 0.93, 0.865, 0.985)), '#3a2a1a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55)
    cv.over('#7a5a30', union(rect(0.755, 0.95, 0.80, 0.985), rect(0.82, 0.955, 0.865, 0.985)) * mud * 0.8)
    hd(cv, 0.80, 0.505, 0.04, sk, d=-1, expr='calm', hair='short', hairc='#4a2a14', beard='short', beardc='#4a2a14', look=(1, 1))
    bind = rot(rrect(0.60, 0.79, 0.72, 0.865, 0.006), 4, 0.66, 0.83)
    cv.shape(bind, '#c8201c', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.65)
    cv.over('#f8f4ec', rot(rect(0.605, 0.855, 0.715, 0.866), 4, 0.66, 0.83))
    cv.shape(ells([(0.71, 0.795, 0.016, 0.016), (0.655, 0.79, 0.016, 0.016)]), sk, bevel=0.005, shadow=0, outline=0.5)
    return fin(cv, 'gold', 'gold')


if __name__ == '__main__':
    from sheet import run
    run('icons_r7_tb', os.environ.get('TB_PREFIX', 'r7_tb'), procs=int(os.environ.get('TB_PROCS', '4')), cols=8)
