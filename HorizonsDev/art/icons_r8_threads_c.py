"""Horizons round 8 "Crescendo" - painter r8-art-threads-c: four technology threads, early history to the far future.

CZ  the Beast  (honey hunting, draught animals, menageries, zoological gardens, ethology, rewilding, assisted migration)
CG  the Grove  (paradise gardens, glasshouses, landscape gardens, silviculture, public parks, gene banks, ecopoiesis)
CC  the Cloud  (wind rose, rain gauges, climatology, upper-air soundings, atmospheric chemistry, solar geoengineering,
                planetary climate engineering)
CO  the Home   (window glass, water closets, home appliances, air conditioning, suburbia, home automation,
                grown architecture)

Finishes: technology emblems fin(cv, 'azure'); ordinary buildings 'bronze' before the Industrial era, 'steel' from it
on, Mars buildings 'copper' (space buildings by body); World Wonders icon + splash fin(cv, 'gold', 'gold'); each
thread's capstone (a National Wonder) icon + splash fin(cv, 'silver', 'silver').  An id with a splash row is ONE scene
function: in icon mode it paints the bold object of the brief, in splash mode the historical scene of the brief.
No letters or digits anywhere: labels, forms and maps carry blank shapes and strokes only.

Render (from HZ\\art, at most two worker processes):
    python icons_r8_threads_c.py [ids]                      -> out\\r8_threads_c_icon_<n>.png   (15 per sheet)
    PAINT_MODE=splash python icons_r8_threads_c.py [ids]    -> out\\r8_threads_c_splash_<n>.png (9 per sheet)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sky2, sag, ribbon
from icons_r7_tj import man, tiny, writing, glint, rr, bricks
from icons_r4_qz import cr, blob, limb, limbs, curve, mapper, MP, rotl, horse, goose, dot, edge
import kit_scenery as KS

ICON = (MODE == 'icon')
SPL = (MODE == 'splash')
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
def mw(icon, other):
    """Mode-dependent value: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def shp(cv, m, col, bv=0.012, gl=0.25, sh=0.3, ol=0.55, ow=0.008, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow, grad=grad)


def det(cv, m, col, bv=0.0, gl=0.1, ol=0.0, ow=0.005, depth=1.0):
    """A detail lying on another shape: no drop shadow."""
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=0, outline=ol, ow=ow, grad=0.1)


def parch(cv, col, glow='#fff2c8', k=0.3, cx=0.5, cy=0.45):
    K.parchment(cv, col)
    cv.add(glow, rmask(cx, cy, 0.62) ** 2 * k)


def field(cv, top, bottom, glow=None, k=0.3, cx=0.5, cy=0.45):
    cv.fill(vgrad(top, bottom, 0.0, 1.0))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.93 + 0.14 * n[..., None]), 0, 1)
    if glow:
        cv.add(glow, rmask(cx, cy, 0.62) ** 2 * k)


def texture(cv, m, amt=0.2, scale=14, cut=0.4):
    n = noise(cv.rng, scale, 3)
    cv.mul(m * np.clip((n - cut) * 2.0, 0, 1), amt)


def tube(pts, w0, w1=None, n=6, soft=0.6):
    """Tapered smooth stroke through control points (screen coordinates)."""
    P = cr(pts, n, closed=False)
    w1 = w0 if w1 is None else w1
    ws = [w0 + (w1 - w0) * i / float(len(P) - 1) for i in range(len(P))]
    return limb(P, ws, soft)


def grass(cv, x0, x1, y0, y1, n, h, col, w=None, lean=0.25, a=0.9):
    w = w or mw(0.008, 0.004)
    segs = []
    for _ in range(n):
        x = x0 + (x1 - x0) * cv.rng.random()
        y = y0 + (y1 - y0) * cv.rng.random()
        hh = h * (0.6 + 0.6 * cv.rng.random())
        dx = (cv.rng.random() - 0.5) * lean * hh * 2
        segs.append([(x, y), (x + dx * 0.4, y - hh * 0.55), (x + dx, y - hh)])
    m = lines(segs, w)
    cv.over(col, m * a)
    return m


def wave_lines(cv, x0, x1, y0, y1, n, col, w, a=0.5, amp=0.006, per=0.08):
    segs = []
    for i in range(n):
        y = y0 + (y1 - y0) * cv.rng.random()
        xa = x0 + (x1 - x0) * cv.rng.random()
        L = 0.04 + 0.1 * cv.rng.random()
        segs.append([(xa + L * k / 6.0, y + amp * math.sin(k * 1.4)) for k in range(7)])
    cv.add(col, lines(segs, w) * a)


def rain(cv, n, x0, x1, y0, y1, L=0.06, ang=12, col='#dfeaf6', w=None, a=0.5):
    w = w or mw(0.006, 0.0025)
    dx = math.sin(math.radians(ang)) * L
    segs = []
    for _ in range(n):
        x = x0 + (x1 - x0) * cv.rng.random()
        y = y0 + (y1 - y0) * cv.rng.random()
        segs.append([(x, y), (x - dx, y + L)])
    cv.add(col, lines(segs, w, 0.8) * a)


def radio_arcs(cv, x, y, r0, dr, a0, a1, n=3, col='#ff9a3a', w=None, glow=0.5):
    m = Z()
    for i in range(n):
        r = r0 + dr * i
        m = union(m, arc(x, y, r, r, a0, a1, w or mw(0.016, 0.006)))
    cv.glow(m, col, 0.012, glow)
    shp(cv, m, col, bv=0.003, gl=0.5, sh=0.15, ol=0.45, ow=0.005)


def cypress(cv, x, base, h, w, col='#22402a', sh=0.25):
    m = blob([(x, base - h), (x + w * 0.42, base - h * 0.7), (x + w * 0.5, base - h * 0.3), (x + w * 0.3, base - h * 0.02),
              (x - w * 0.3, base - h * 0.02), (x - w * 0.5, base - h * 0.3), (x - w * 0.42, base - h * 0.7)], n=6)
    shp(cv, m, col, bv=w * 0.3, gl=0.12, sh=sh, ol=0.5)
    return m


def spruce(cv, x, base, h, w, col='#1f3a2c', tiers=5, sh=0.25, ol=0.5):
    m = rect(x - w * 0.05, base - h * 0.2, x + w * 0.05, base)
    for i in range(tiers):
        t0, t1 = i / float(tiers), min(1.0, (i + 1.5) / float(tiers))
        ytop, ybot = base - h + h * 0.86 * t0, base - h + h * 0.86 * t1
        ww = w * 0.5 * (0.3 + 0.7 * t1)
        m = union(m, poly([(x, ytop), (x + ww, ybot), (x - ww, ybot)]))
    shp(cv, m, col, bv=w * 0.1, gl=0.1, sh=sh, ol=ol)
    return m


def broad_tree(cv, x, base, s, leaf='#3f7a34', trunk='#5a4030', sh=0.3, k=1.0, tex=True):
    """Broad shady tree; s = total height, k widens the crown."""
    tr = poly([(x - s * 0.06, base), (x - s * 0.035, base - s * 0.55), (x + s * 0.035, base - s * 0.55), (x + s * 0.06, base)])
    shp(cv, tr, trunk, bv=s * 0.02, gl=0.1, sh=sh)
    m = ells([(x, base - s * 0.70, s * 0.34 * k, s * 0.22), (x - s * 0.27 * k, base - s * 0.60, s * 0.22 * k, s * 0.16),
              (x + s * 0.27 * k, base - s * 0.60, s * 0.22 * k, s * 0.16), (x - s * 0.13 * k, base - s * 0.85, s * 0.2 * k, s * 0.14),
              (x + s * 0.14 * k, base - s * 0.84, s * 0.2 * k, s * 0.15)])
    shp(cv, m, leaf, bv=s * 0.08, gl=0.15, sh=sh, ol=0.5)
    if tex:
        texture(cv, m, 0.22, 28, 0.5)
    return m


def round_tree(cv, x, base, s, leaf='#3f7a34', trunk='#5a4030', sh=0.25):
    K.tree(cv, x, base, s, 'round', leaf, trunk)


def gable_house(cv, x0, x1, base, wh, rh, wall='#f2efe6', roof='#b8483a', door='#5a3a28', win='#34485c', chim=None,
                wins=2, ol=0.55, bv=0.008):
    cx = (x0 + x1) / 2.0
    shp(cv, rect(x0, base - wh, x1, base), wall, bv=bv, gl=0.15, ol=ol)
    if chim is not None:
        shp(cv, rect(chim - 0.012 * (x1 - x0) / 0.2, base - wh - rh * 0.9, chim + 0.012 * (x1 - x0) / 0.2, base - wh), darken(wall, 0.25), bv=bv * 0.5, ol=ol)
    shp(cv, poly([(x0 - (x1 - x0) * 0.08, base - wh + 0.004), (cx, base - wh - rh), (x1 + (x1 - x0) * 0.08, base - wh + 0.004)]), roof,
        bv=bv * 1.5, gl=0.2, ol=ol)
    w = x1 - x0
    if door:
        det(cv, rect(cx - w * 0.09, base - wh * 0.55, cx + w * 0.09, base), door, ol=0.4)
    if wins:
        ws = [(x0 + w * 0.12, base - wh * 0.72, x0 + w * 0.3, base - wh * 0.35), (x1 - w * 0.3, base - wh * 0.72, x1 - w * 0.12, base - wh * 0.35)]
        det(cv, rects(ws), win, ol=0.4, gl=0.4)


def edge_glow(cv, m, col, w=0.01, a=0.6):
    cv.add(col, np.clip(m - ndi.minimum_filter(m, size=max(3, int(w * U) * 2 + 1)), 0, 1) * a)


# ============================================================== animals
def bee(cv, x, y, s, ang=0.0, d=1, body='#f2b324', dark='#2a1a0c', wing=0.65):
    """Honeybee in flight seen from the side; s = body length."""
    R = (lambda m: rot(m, ang, x, y)) if ang else (lambda m: m)
    f = lambda u: x + d * u * s
    wings = R(union(ell(f(-0.02), y - s * 0.30, s * 0.17, s * 0.27), ell(f(0.14), y - s * 0.26, s * 0.12, s * 0.21)))
    ab = R(ell(f(-0.14), y + s * 0.03, s * 0.30, s * 0.20))
    th = R(ell(f(0.16), y - s * 0.01, s * 0.15, s * 0.14))
    hd_ = R(ell(f(0.33), y + s * 0.02, s * 0.10, s * 0.11))
    cv.over('#ffffff', wings * wing)
    cv.over(dark, edge(wings, 0.003) * 0.6)
    m = union(ab, th)
    cv.shape(m, body, bevel=s * 0.12, gloss=0.45, shadow=0.2, outline=0.65, ow=0.004)
    st = R(rects([(f(u) - s * 0.035, y - s * 0.3, f(u) + s * 0.035, y + s * 0.3) for u in (-0.04, -0.20)]))
    cv.over(dark, st * ab * 0.9)
    cv.over(darken(body, 0.5), th * 0.55)
    cv.shape(hd_, dark, bevel=s * 0.05, gloss=0.4, shadow=0, outline=0.6, ow=0.004)


def comb_cells(cv, m, box, r, cell='#b8640e', hi='#ffe9a0', capped=0.0, capc='#f6d888', a=0.85):
    """Hexagonal honeycomb cells laid into mask m (pointy-top hexagons of radius r)."""
    x0, y0, x1, y1 = box
    dx, dy = r * math.sqrt(3.0), r * 1.5
    hexes, caps, hl = [], [], []
    row, y = 0, y0
    while y < y1 + r:
        x = x0 + (dx / 2.0 if row % 2 else 0.0)
        while x < x1 + r:
            pts = [(x + r * 0.80 * math.cos(math.radians(30 + 60 * k)), y + r * 0.80 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
            if cv.rng.random() < capped:
                caps.append(pts)
            else:
                hexes.append(pts)
                hl.append((x - r * 0.28, y - r * 0.25, r * 0.2, r * 0.13))
            x += dx
        y += dy
        row += 1
    hm = polys(hexes, 0.5) * m
    cv.over(cell, hm * a)
    cv.mul(shift(hm, r * 0.12, r * 0.12) * hm, 0.25)
    if hl:
        cv.add(hi, ells(hl, 0.6) * m * 0.55)
    if caps:
        cv.over(capc, polys(caps, 0.5) * m * 0.9)


def ox_front(cv, cx, cy, s, col='#5a3a22', horn='#efe2c4', muz='#d8b08a', blaze=None):
    """Ox head seen from the front; cy = eye level, s = head scale (skull about 0.56 s wide)."""
    for sg in (-1, 1):
        hp = [(cx + sg * s * 0.20, cy - s * 0.30), (cx + sg * s * 0.40, cy - s * 0.40), (cx + sg * s * 0.47, cy - s * 0.60),
              (cx + sg * s * 0.38, cy - s * 0.80)]
        hm = tube(hp, s * 0.13, s * 0.035)
        shp(cv, hm, horn, bv=s * 0.035, gl=0.5, sh=0.3, ol=0.55)
        cv.mul(hm * vmask(cy - s * 0.62, cy - s * 0.82), 0.5)
        em = rot(ell(cx + sg * s * 0.37, cy - s * 0.17, s * 0.16, s * 0.07), -sg * 22, cx + sg * s * 0.37, cy - s * 0.17)
        shp(cv, em, darken(col, 0.12), bv=s * 0.03, gl=0.2, sh=0.25)
        cv.over(lighten(col, 0.25), rot(ell(cx + sg * s * 0.39, cy - s * 0.165, s * 0.10, s * 0.035), -sg * 22, cx + sg * s * 0.39, cy - s * 0.165) * 0.5)
    sk = blob([(cx - s * 0.24, cy - s * 0.36), (cx, cy - s * 0.42), (cx + s * 0.24, cy - s * 0.36), (cx + s * 0.29, cy - s * 0.06),
               (cx + s * 0.23, cy + s * 0.28), (cx + s * 0.21, cy + s * 0.50), (cx, cy + s * 0.60), (cx - s * 0.21, cy + s * 0.50),
               (cx - s * 0.23, cy + s * 0.28), (cx - s * 0.29, cy - s * 0.06)], n=6)
    shp(cv, sk, col, bv=s * 0.11, gl=0.3, sh=0.4, ol=0.6)
    if blaze:
        cv.over(blaze, blob([(cx - s * 0.07, cy - s * 0.30), (cx + s * 0.07, cy - s * 0.30), (cx + s * 0.05, cy + s * 0.25), (cx - s * 0.05, cy + s * 0.25)], n=4) * sk * 0.85)
    cv.mul(sk * vmask(cy - s * 0.1, cy + s * 0.6) * hmask(cx - s * 0.3, cx + s * 0.3), 0.15)
    cv.over(darken(col, 0.35), ells([(cx - s * 0.08, cy - s * 0.36, s * 0.09, s * 0.06), (cx + s * 0.06, cy - s * 0.37, s * 0.08, s * 0.05)], 1.0) * sk * 0.8)
    mz = ell(cx, cy + s * 0.46, s * 0.22, s * 0.15)
    shp(cv, mz, muz, bv=s * 0.07, gl=0.45, sh=0.15, ol=0.5)
    cv.over('#2a1610', ells([(cx - s * 0.09, cy + s * 0.47, s * 0.045, s * 0.03), (cx + s * 0.09, cy + s * 0.47, s * 0.045, s * 0.03)]))
    for sg in (-1, 1):
        dot(cv, cx + sg * s * 0.17, cy, s * 0.04)


def ox_side(cv, cx, base, s, d=1, col='#6a4428', horn='#eadcbc', dk=0.0, sh=0.3, head_up=0.0):
    """Ox in side view, s = height at the withers."""
    M = mapper(cx, base, s, d)
    c = darken(col, dk) if dk else C(col)
    leg = [0.13 * s, 0.09 * s, 0.085 * s]
    legs = limbs([(MP(M, [(0.38, 0.55), (0.40, 0.28), (0.41, 0.04)]), leg), (MP(M, [(0.22, 0.55), (0.21, 0.28), (0.20, 0.04)]), leg),
                  (MP(M, [(-0.36, 0.62), (-0.42, 0.30), (-0.37, 0.04)]), [0.17 * s, 0.09 * s, 0.085 * s]),
                  (MP(M, [(-0.50, 0.62), (-0.52, 0.30), (-0.50, 0.04)]), [0.17 * s, 0.09 * s, 0.085 * s])])
    body = blob(MP(M, [(0.52, 0.98), (0.62, 0.74), (0.50, 0.50), (0.20, 0.46), (-0.20, 0.48), (-0.52, 0.52), (-0.64, 0.74),
                       (-0.60, 0.95), (-0.30, 1.00), (0.10, 0.98), (0.32, 1.05)]))
    hu = head_up
    neck = blob(MP(M, [(0.40, 1.03), (0.62, 1.02 + hu * 0.5), (0.82, 0.94 + hu), (0.96, 0.82 + hu), (1.02, 0.66 + hu), (0.96, 0.58 + hu),
                       (0.84, 0.60 + hu), (0.70, 0.62 + hu * 0.5), (0.56, 0.52)]))
    dew = blob(MP(M, [(0.50, 0.66), (0.66, 0.58), (0.72, 0.46), (0.60, 0.44), (0.48, 0.52)]))
    tail = tube(MP(M, [(-0.62, 0.92), (-0.68, 0.70), (-0.67, 0.40)]), 0.04 * s, 0.03 * s)
    tuft = ell(*M(-0.67, 0.36), 0.04 * s, 0.07 * s)
    m = union(legs, body, neck, dew, tail, tuft)
    shp(cv, m, c, bv=0.07 * s, gl=0.25, sh=sh, ol=0.55)
    cv.mul(body * vmask(base - 0.66 * s, base - 0.46 * s), 0.25)
    cv.over('#201810', ells([(*M(u, 0.03), 0.065 * s, 0.035 * s) for u in (0.42, 0.21, -0.36, -0.49)]))
    cv.over(lighten(c, 0.35), ell(*M(1.0, 0.64 + hu), 0.07 * s, 0.06 * s) * 0.8)
    hp = MP(M, [(0.84, 0.88 + hu), (0.94, 0.98 + hu), (1.00, 1.10 + hu)])
    shp(cv, tube(hp, 0.07 * s, 0.025 * s), horn, bv=0.02 * s, gl=0.5, sh=0.2, ol=0.55)
    shp(cv, rot(ell(*M(0.78, 0.84 + hu), 0.08 * s, 0.035 * s), 20 * d, *M(0.78, 0.84 + hu)), darken(c, 0.15), bv=0.015 * s, sh=0.1)
    dot(cv, *M(0.90, 0.78 + hu), 0.03 * s)
    return M


def sheep_side(cv, cx, base, s, d=1, wool='#f2eee4', face='#2a2420', sh=0.3, graze=False):
    """Woolly sheep in side view; s = height to the top of the back."""
    M = mapper(cx, base, s, d)
    legs = lines([(M(u, 0.45), M(u + 0.01, 0.0)) for u in (-0.36, -0.22, 0.20, 0.32)], 0.075 * s)
    shp(cv, legs, face, bv=0.015 * s, gl=0.2, sh=sh * 0.6, ol=0.5)
    es = []
    for (u, v, r) in ((-0.42, 0.72, 0.22), (-0.20, 0.80, 0.24), (0.06, 0.82, 0.24), (0.28, 0.76, 0.22), (-0.32, 0.55, 0.2),
                      (-0.04, 0.56, 0.22), (0.24, 0.57, 0.2)):
        x, y = M(u, v)
        es.append((x, y, r * s, r * s * 0.9))
    wm = ells(es)
    shp(cv, wm, wool, bv=0.09 * s, gl=0.25, sh=sh, ol=0.5)
    texture(cv, wm, 0.12, 60, 0.45)
    hv = -0.35 if graze else 0.0
    head = blob(MP(M, [(0.40, 0.86 + hv), (0.56, 0.92 + hv), (0.70, 0.80 + hv), (0.76, 0.66 + hv), (0.64, 0.62 + hv), (0.48, 0.70 + hv)]))
    shp(cv, head, face, bv=0.04 * s, gl=0.3, sh=0.15, ol=0.5)
    shp(cv, rot(ell(*M(0.42, 0.84 + hv), 0.09 * s, 0.035 * s), -25 * d, *M(0.42, 0.84 + hv)), face, bv=0.02 * s, sh=0.1, ol=0.5)
    cv.add('#ffffff', ell(*M(0.58, 0.82 + hv), 0.02 * s, 0.02 * s) * 0.5)
    return wm


def lion_sit(cv, cx, base, s, d=1, col='#d9a443', mane='#8a4a1c', sh=0.35):
    """Seated lion in side view, facing d; s = height to the top of the mane."""
    M = mapper(cx, base, s, d)
    tm = tube(MP(M, [(-0.40, 0.12), (-0.30, 0.03), (-0.05, 0.02), (0.14, 0.05)]), 0.05 * s, 0.04 * s)
    tuft = ell(*M(0.16, 0.05), 0.055 * s, 0.035 * s)
    haunch = ell(*M(-0.20, 0.22), 0.27 * s, 0.22 * s)
    body = blob(MP(M, [(-0.44, 0.22), (-0.38, 0.44), (-0.16, 0.58), (0.10, 0.70), (0.28, 0.62), (0.31, 0.30), (0.20, 0.08),
                       (-0.10, 0.03), (-0.40, 0.04)]))
    legs = limbs([(MP(M, [(0.16, 0.50), (0.17, 0.06)]), [0.12 * s, 0.09 * s]), (MP(M, [(0.27, 0.50), (0.29, 0.06)]), [0.12 * s, 0.09 * s])])
    paws = ells([(*M(0.22, 0.035), 0.075 * s, 0.035 * s), (*M(0.34, 0.035), 0.075 * s, 0.035 * s), (*M(-0.02, 0.035), 0.08 * s, 0.035 * s)])
    m = union(tm, tuft, haunch, body, legs, paws)
    shp(cv, m, col, bv=0.06 * s, gl=0.3, sh=sh, ol=0.6)
    cv.over(mane, tuft * 0.95)
    cv.mul(curve(MP(M, [(-0.05, 0.40), (-0.10, 0.22), (0.02, 0.06)]), 0.012 * s, 1.5) * m, 0.35)
    mx, my = M(0.17, 0.78)
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        r = (0.26 if i % 2 == 0 else 0.20) * s
        pts.append((mx + r * math.cos(a), my + r * math.sin(a) * 1.05))
    manem = union(poly(pts, soft=1.0), blob(MP(M, [(0.02, 0.84), (0.30, 0.66), (0.33, 0.44), (0.12, 0.42), (-0.04, 0.60)])))
    shp(cv, manem, mane, bv=0.08 * s, gl=0.2, sh=0.25, ol=0.6)
    segs = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        segs.append([(mx + 0.10 * s * math.cos(a), my + 0.10 * s * math.sin(a)), (mx + 0.21 * s * math.cos(a + 0.2), my + 0.21 * s * math.sin(a + 0.2))])
    cv.mul(lines(segs, 0.012 * s) * manem, 0.3)
    shp(cv, ell(*M(0.18, 0.95), 0.05 * s, 0.045 * s), col, bv=0.02 * s, sh=0.1, ol=0.55)
    headm = union(ell(*M(0.27, 0.80), 0.13 * s, 0.135 * s), ell(*M(0.40, 0.745), 0.09 * s, 0.075 * s))
    shp(cv, headm, col, bv=0.05 * s, gl=0.3, sh=0.25, ol=0.6)
    cv.over('#f6e2b8', ell(*M(0.41, 0.725), 0.075 * s, 0.05 * s) * headm * 0.9)
    shp(cv, ell(*M(0.48, 0.775), 0.032 * s, 0.024 * s), '#3a2014', bv=0.01 * s, gl=0.5, sh=0)
    dot(cv, *M(0.32, 0.84), 0.024 * s)
    cv.mul(curve(MP(M, [(0.27, 0.865), (0.33, 0.875), (0.38, 0.86)]), 0.012 * s, 0.8), 0.45)
    return m


def giraffe_neck(cv, pts, w0, w1, hs, d=1, col='#e2aa52', patch='#8a4a1c', mane='#6a3a18'):
    """Giraffe neck along pts (base first) with the head at the last point, facing d; hs = head length."""
    nk = tube(pts, w0, w1)
    hx, hy = pts[-1]
    f = lambda u: hx + d * u * hs
    head = blob([(f(-0.25), hy - hs * 0.18), (f(0.25), hy - hs * 0.17), (f(0.70), hy - hs * 0.03), (f(0.80), hy + hs * 0.12),
                 (f(0.62), hy + hs * 0.22), (f(0.12), hy + hs * 0.24), (f(-0.22), hy + hs * 0.16)])
    ossi = lines([((f(-0.06), hy - hs * 0.15), (f(-0.12), hy - hs * 0.45)), ((f(0.08), hy - hs * 0.15), (f(0.05), hy - hs * 0.46))], hs * 0.08)
    knobs = ells([(f(-0.12), hy - hs * 0.47, hs * 0.065, hs * 0.065), (f(0.05), hy - hs * 0.48, hs * 0.065, hs * 0.065)])
    shp(cv, union(ossi, knobs), darken(col, 0.25), bv=hs * 0.03, gl=0.3, sh=0.2, ol=0.55)
    ear = rot(ell(f(-0.30), hy - hs * 0.10, hs * 0.17, hs * 0.06), -d * 20, f(-0.30), hy - hs * 0.10)
    shp(cv, ear, darken(col, 0.1), bv=hs * 0.03, sh=0.2, ol=0.55)
    m = union(nk, head)
    shp(cv, m, col, bv=min(w0, w1) * 0.35, gl=0.25, sh=0.35, ol=0.6)
    # reticulated patches on the neck
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    g = (w0 + w1) * 0.26
    inner = ndi.minimum_filter(nk, size=max(3, int(g * 0.25 * U)))
    ps = []
    y = min(ys) - g
    row = 0
    while y < max(ys) + g:
        x = min(xs) - w0 + (g * 0.5 if row % 2 else 0)
        while x < max(xs) + w0:
            ps.append(regpoly(x + (cv.rng.random() - 0.5) * g * 0.2, y + (cv.rng.random() - 0.5) * g * 0.2, g * 0.46, 6, cv.rng.random(), soft=0.6))
            x += g
        y += g * 0.86
        row += 1
    pm = union(*ps) * inner * sub(Z() + 1, ell(hx, hy, hs * 0.35, hs * 0.3))
    cv.over(patch, pm * 0.9)
    cv.over('#f6e8c8', ell(f(0.66), hy + hs * 0.08, hs * 0.16, hs * 0.11) * head * 0.6)
    dot(cv, f(0.18), hy - hs * 0.02, hs * 0.05)
    return m


def wolf_head(cv, cx, cy, s, d=1, col='#8f8b85', pale='#e8e2d6', dark='#4a4642', eye='#e0a830'):
    """Grey wolf head and neck ruff in profile, facing d; (cx, cy) = middle of the skull, s = head length."""
    M = mapper(cx, cy, s, d)
    ears = polys([MP(M, [(-0.32, 0.30), (-0.22, 0.74), (-0.04, 0.34)]), MP(M, [(-0.12, 0.36), (0.02, 0.72), (0.13, 0.32)])])
    shp(cv, ears, col, bv=0.04 * s, gl=0.2, sh=0.25, ol=0.6)
    cv.mul(polys([MP(M, [(-0.27, 0.34), (-0.21, 0.60), (-0.09, 0.36)]), MP(M, [(-0.07, 0.37), (0.02, 0.60), (0.09, 0.34)])]), 0.45)
    head = blob(MP(M, [(-0.66, -0.98), (-0.60, -0.30), (-0.48, 0.18), (-0.22, 0.40), (0.05, 0.40), (0.30, 0.26), (0.62, 0.14),
                       (0.86, 0.07), (0.91, -0.04), (0.80, -0.12), (0.58, -0.19), (0.36, -0.26), (0.20, -0.42), (0.10, -0.72), (0.08, -0.98)]))
    shp(cv, head, col, bv=0.12 * s, gl=0.25, sh=0.35, ol=0.6)
    cv.over(pale, blob(MP(M, [(0.22, -0.08), (0.86, -0.07), (0.62, -0.21), (0.32, -0.32), (0.08, -0.52), (-0.04, -0.22)]), 2.0) * head * 0.85)
    cv.over(pale, blob(MP(M, [(0.02, 0.06), (0.20, 0.14), (0.14, -0.04)]), 2.0) * head * 0.6)
    cv.over(dark, blob(MP(M, [(-0.66, -0.98), (-0.60, -0.30), (-0.48, 0.18), (-0.30, 0.12), (-0.42, -0.40), (-0.44, -0.98)]), 3.0) * head * 0.6)
    segs = [MP(M, [(-0.18 - 0.06 * k, -0.08 - 0.13 * k), (-0.30 - 0.06 * k, -0.28 - 0.13 * k)]) for k in range(5)]
    cv.mul(lines(segs, 0.012 * s) * head, 0.3)
    shp(cv, ell(*M(0.875, 0.025), 0.07 * s, 0.055 * s), '#1a1614', bv=0.02 * s, gl=0.5, sh=0, ol=0.4)
    cv.mul(curve(MP(M, [(0.86, -0.08), (0.62, -0.13), (0.44, -0.11)]), 0.022 * s, 0.8), 0.5)
    ex, ey = M(0.25, 0.165)
    em = rot(ell(ex, ey, 0.07 * s, 0.036 * s), -15 * d, ex, ey)
    cv.over(eye, em)
    cv.over('#100c08', ell(ex + d * 0.012 * s, ey, 0.026 * s, 0.03 * s) * em)
    cv.over('#1a1614', edge(em, 0.004) * 0.9)
    cv.add('#ffffff', ell(ex - d * 0.01 * s, ey - 0.012 * s, 0.01 * s) * 0.9)
    return head


def wolf_side(cv, cx, base, s, d=1, col='#8f8b85', pale='#e6e0d4', dark='#4c4844', step=True, sh=0.3):
    """Grey wolf walking in side view; s = shoulder height."""
    M = mapper(cx, base, s, d)
    lw = [0.10 * s, 0.075 * s, 0.065 * s]
    if step:
        fl = [[(0.36, 0.62), (0.50, 0.30), (0.62, 0.06)], [(0.26, 0.62), (0.24, 0.30), (0.22, 0.04)]]
        hl = [[(-0.42, 0.66), (-0.32, 0.32), (-0.40, 0.04)], [(-0.30, 0.66), (-0.48, 0.34), (-0.62, 0.10)]]
    else:
        fl = [[(0.36, 0.62), (0.38, 0.30), (0.38, 0.04)], [(0.26, 0.62), (0.25, 0.30), (0.24, 0.04)]]
        hl = [[(-0.42, 0.66), (-0.40, 0.32), (-0.42, 0.04)], [(-0.30, 0.66), (-0.30, 0.34), (-0.31, 0.04)]]
    far = limbs([(MP(M, fl[1]), lw), (MP(M, hl[1]), [0.13 * s, 0.075 * s, 0.065 * s])])
    shp(cv, far, darken(col, 0.3), bv=0.03 * s, gl=0.15, sh=sh * 0.5, ol=0.55)
    tail = tube(MP(M, [(-0.54, 0.90), (-0.70, 0.70), (-0.80, 0.40)]), 0.17 * s, 0.12 * s)
    shp(cv, tail, lighten(col, 0.08), bv=0.05 * s, gl=0.15, sh=sh * 0.5, ol=0.55)
    cv.over(dark, ell(*M(-0.80, 0.40), 0.075 * s, 0.075 * s) * tail * 0.9)
    body = blob(MP(M, [(0.45, 0.96), (0.58, 0.76), (0.46, 0.56), (0.10, 0.52), (-0.35, 0.55), (-0.56, 0.64), (-0.60, 0.86),
                       (-0.42, 0.96), (0.0, 0.94), (0.30, 1.02)]))
    neck = blob(MP(M, [(0.30, 1.00), (0.48, 1.20), (0.66, 1.26), (0.92, 1.12), (1.10, 1.02), (1.11, 0.93), (0.90, 0.86), (0.74, 0.78),
                       (0.56, 0.62)]))
    near = limbs([(MP(M, fl[0]), lw), (MP(M, hl[0]), [0.14 * s, 0.075 * s, 0.065 * s])])
    ears = polys([MP(M, [(0.56, 1.20), (0.61, 1.44), (0.70, 1.22)]), MP(M, [(0.66, 1.22), (0.73, 1.42), (0.79, 1.18)])])
    shp(cv, ears, col, bv=0.02 * s, sh=0.2, ol=0.55)
    m = union(body, neck, near)
    shp(cv, m, col, bv=0.06 * s, gl=0.25, sh=sh, ol=0.55)
    cv.over(dark, blob(MP(M, [(0.40, 1.02), (0.0, 0.97), (-0.50, 0.92), (-0.40, 0.84), (0.0, 0.88), (0.36, 0.92)]), 3.0) * m * 0.7)
    cv.over(pale, blob(MP(M, [(0.84, 0.92), (1.10, 0.96), (1.02, 0.89), (0.82, 0.84), (0.62, 0.68), (0.44, 0.58), (0.30, 0.56), (0.50, 0.74)]), 2.0) * m * 0.85)
    cv.over(pale, m * vmask(base - 0.58 * s, base - 0.45 * s) * 0.4)
    cv.mul(lines([MP(M, [(0.40 + 0.05 * k, 1.08 - 0.06 * k), (0.34 + 0.05 * k, 0.86 - 0.06 * k)]) for k in range(4)], 0.012 * s) * m, 0.25)
    shp(cv, ell(*M(1.10, 0.975), 0.04 * s, 0.032 * s), '#1a1614', bv=0.01 * s, gl=0.5, sh=0)
    ex, ey = M(0.84, 1.08)
    cv.over('#e0a830', ell(ex, ey, 0.034 * s, 0.02 * s))
    cv.over('#100c08', ell(ex + d * 0.007 * s, ey, 0.013 * s, 0.015 * s))
    return m


def muskox(cv, cx, base, s, d=1, col='#3a2a1e', saddle='#8c7656', horn='#e6d8b8', legc='#d6c8aa', sh=0.35, graze=False):
    """Musk ox in side view: a long skirt of hair, a shoulder hump and the horn boss; s = shoulder height."""
    M = mapper(cx, base, s, d)
    legs = lines([(M(u, 0.22), M(u, 0.0)) for u in (0.36, 0.24, -0.30, -0.42)], 0.075 * s)
    shp(cv, legs, legc, bv=0.015 * s, gl=0.2, sh=sh * 0.5, ol=0.5)
    pts = [(0.52, 0.92), (0.64, 0.62), (0.58, 0.20)]
    for i in range(9):
        u = 0.52 - 1.1 * i / 8.0
        pts.append((u, 0.10 if i % 2 == 0 else 0.20))
    pts += [(-0.62, 0.32), (-0.64, 0.66), (-0.48, 0.86), (-0.10, 0.92), (0.15, 1.03), (0.35, 1.06)]
    body = poly(cr(MP(M, pts), 5))
    hv = -0.30 if graze else 0.0
    head = blob(MP(M, [(0.48, 0.90), (0.62, 0.92 + hv * 0.3), (0.80, 0.78 + hv), (0.86, 0.55 + hv), (0.80, 0.40 + hv), (0.70, 0.42 + hv),
                       (0.60, 0.55 + hv * 0.5), (0.50, 0.65)]))
    m = union(body, head)
    shp(cv, m, col, bv=0.07 * s, gl=0.2, sh=sh, ol=0.6)
    cv.over(saddle, blob(MP(M, [(0.30, 1.02), (0.0, 0.94), (-0.30, 0.86), (-0.12, 0.80), (0.18, 0.86), (0.36, 0.94)]), 3.0) * m * 0.85)
    segs = []
    for _ in range(int(mw(26, 60))):
        u = -0.6 + 1.2 * cv.rng.random()
        v = 0.35 + 0.5 * cv.rng.random()
        segs.append(MP(M, [(u, v), (u - 0.02, v - 0.22)]))
    cv.mul(lines(segs, mw(0.006, 0.003)) * body, 0.35)
    cv.add('#ffffff', lines(segs[::3], mw(0.005, 0.002)) * body * 0.08)
    hp = MP(M, [(0.70, 0.95 + hv * 0.4), (0.57, 0.88 + hv * 0.5), (0.54, 0.70 + hv * 0.7), (0.63, 0.60 + hv)])
    shp(cv, union(tube(hp, 0.10 * s, 0.035 * s), ell(*M(0.66, 0.92 + hv * 0.4), 0.10 * s, 0.05 * s)), horn, bv=0.025 * s, gl=0.45, sh=0.2, ol=0.55)
    cv.over(lighten(col, 0.3), ell(*M(0.84, 0.48 + hv), 0.05 * s, 0.06 * s) * head * 0.7)
    dot(cv, *M(0.76, 0.72 + hv), 0.025 * s, '#0c0806')
    return m


def polar_bear(cv, cx, base, s, d=1, col='#f2efe4', shade='#a8b4c0', sh=0.35, fish=False):
    """Polar bear standing in side view; s = shoulder height."""
    M = mapper(cx, base, s, d)
    lw = [0.17 * s, 0.15 * s, 0.14 * s]
    far = limbs([(MP(M, [(0.20, 0.55), (0.17, 0.25), (0.15, 0.04)]), lw), (MP(M, [(-0.26, 0.55), (-0.22, 0.25), (-0.20, 0.04)]), lw)])
    shp(cv, far, mix(col, shade, 0.5), bv=0.04 * s, gl=0.15, sh=sh * 0.5, ol=0.55)
    body = blob(MP(M, [(0.30, 0.98), (0.50, 0.84), (0.52, 0.50), (0.30, 0.40), (-0.30, 0.42), (-0.54, 0.56), (-0.60, 0.86), (-0.40, 1.05),
                       (-0.05, 1.02)]))
    neck = blob(MP(M, [(0.22, 0.98), (0.45, 0.98), (0.64, 0.92), (0.82, 0.86), (0.95, 0.78), (0.96, 0.70), (0.82, 0.66), (0.62, 0.64),
                       (0.44, 0.58)]))
    near = limbs([(MP(M, [(0.36, 0.55), (0.40, 0.25), (0.42, 0.04)]), lw), (MP(M, [(-0.40, 0.55), (-0.44, 0.25), (-0.42, 0.04)]), lw)])
    m = union(body, neck, near)
    shp(cv, m, col, bv=0.08 * s, gl=0.3, sh=sh, ol=0.6)
    cv.over(shade, m * vmask(base - 0.62 * s, base - 0.30 * s) * 0.45)
    shp(cv, ell(*M(0.68, 0.94), 0.045 * s, 0.04 * s), col, bv=0.015 * s, sh=0.1, ol=0.55)
    shp(cv, ell(*M(0.955, 0.74), 0.035 * s, 0.03 * s), '#1a1614', bv=0.01 * s, gl=0.5, sh=0)
    dot(cv, *M(0.80, 0.82), 0.022 * s, '#0c0806')
    if fish:
        fm = rot(union(ell(*M(1.02, 0.66), 0.11 * s, 0.035 * s), poly(MP(M, [(1.12, 0.66), (1.20, 0.72), (1.20, 0.60)]))), 25 * d, *M(1.02, 0.66))
        shp(cv, fm, '#9ab4c0', bv=0.02 * s, gl=0.7, sh=0.1, ol=0.55)
    return m


def chimp(cv, cx, base, s, d=1, col='#2a1f18', face='#b08868', stem=None, sh=0.35):
    """Chimpanzee crouched in side view, facing d, the front arm reaching forward; s = crouched height.
    stem = end point (screen) of the grass stem held in the front hand."""
    M = mapper(cx, base, s, d)
    farm = tube(MP(M, [(0.10, 0.58), (0.18, 0.30), (0.24, 0.05)]), 0.12 * s, 0.09 * s)
    shp(cv, farm, darken(col, 0.25), bv=0.03 * s, sh=sh * 0.5, ol=0.55)
    body = blob(MP(M, [(0.12, 0.84), (0.28, 0.72), (0.32, 0.46), (0.22, 0.20), (0.0, 0.08), (-0.30, 0.08), (-0.40, 0.30), (-0.32, 0.62),
                       (-0.10, 0.80)]))
    leg = tube(MP(M, [(-0.24, 0.22), (0.04, 0.30), (0.06, 0.03)]), 0.15 * s, 0.10 * s)
    foot = ell(*M(0.10, 0.03), 0.10 * s, 0.035 * s)
    m = union(body, leg, foot)
    shp(cv, m, col, bv=0.07 * s, gl=0.2, sh=sh, ol=0.6)
    hand = M(0.62, 0.50)
    arm = tube([M(0.18, 0.66), M(0.40, 0.46), hand], 0.12 * s, 0.09 * s)
    shp(cv, arm, col, bv=0.04 * s, gl=0.2, sh=0.2, ol=0.6)
    if stem is not None:
        shp(cv, line([hand, stem], mw(0.012, 0.005)), '#d8c070', bv=0.003, gl=0.3, sh=0.15, ol=0.45, ow=0.005)
    shp(cv, ell(hand[0], hand[1], 0.055 * s, 0.045 * s), face, bv=0.015 * s, sh=0, ol=0.55)
    hx, hy = M(0.24, 0.86)
    shp(cv, ell(hx, hy, 0.15 * s, 0.15 * s), col, bv=0.05 * s, gl=0.2, sh=0.2, ol=0.6)
    shp(cv, ell(*M(0.12, 0.88), 0.055 * s, 0.07 * s), face, bv=0.02 * s, sh=0, ol=0.5)
    fm = blob(MP(M, [(0.24, 0.96), (0.38, 0.94), (0.44, 0.82), (0.40, 0.74), (0.28, 0.73), (0.22, 0.84)]))
    shp(cv, fm, face, bv=0.03 * s, gl=0.3, sh=0, ol=0.5)
    cv.over(darken(col, 0.2), blob(MP(M, [(0.22, 0.98), (0.42, 0.96), (0.40, 0.92), (0.24, 0.93)])) * 0.9)
    dot(cv, *M(0.34, 0.89), 0.022 * s, '#0c0806')
    cv.mul(curve(MP(M, [(0.32, 0.78), (0.40, 0.77)]), 0.012 * s, 0.8), 0.5)
    return m


def deer(cv, cx, base, s, d=1, col='#9a6438', run=False, antlers=True, sh=0.3, belly='#e8d6b8'):
    """Red deer in side view; s = shoulder height."""
    M = mapper(cx, base, s, d)
    lw = [0.09 * s, 0.05 * s, 0.045 * s]
    if run:
        fl = [[(0.40, 0.66), (0.66, 0.46), (0.86, 0.40)], [(0.30, 0.64), (0.50, 0.36), (0.62, 0.20)]]
        hl = [[(-0.40, 0.70), (-0.62, 0.42), (-0.88, 0.30)], [(-0.30, 0.66), (-0.50, 0.36), (-0.70, 0.18)]]
    else:
        fl = [[(0.38, 0.62), (0.40, 0.30), (0.40, 0.03)], [(0.28, 0.62), (0.27, 0.30), (0.26, 0.03)]]
        hl = [[(-0.40, 0.66), (-0.44, 0.32), (-0.40, 0.03)], [(-0.30, 0.66), (-0.30, 0.32), (-0.30, 0.03)]]
    shp(cv, limbs([(MP(M, fl[1]), lw), (MP(M, hl[1]), [0.12 * s, 0.05 * s, 0.045 * s])]), darken(col, 0.3), bv=0.02 * s, sh=sh * 0.5, ol=0.55)
    body = blob(MP(M, [(0.42, 0.96), (0.53, 0.80), (0.44, 0.60), (0.0, 0.57), (-0.40, 0.62), (-0.53, 0.80), (-0.44, 0.98), (0.0, 0.96)]))
    neck = blob(MP(M, [(0.28, 0.94), (0.44, 1.24), (0.55, 1.40), (0.66, 1.38), (0.62, 1.20), (0.54, 0.84)]))
    head = blob(MP(M, [(0.53, 1.45), (0.66, 1.47), (0.86, 1.33), (0.88, 1.27), (0.72, 1.26), (0.58, 1.31)]))
    near = limbs([(MP(M, fl[0]), lw), (MP(M, hl[0]), [0.13 * s, 0.05 * s, 0.045 * s])])
    m = union(body, neck, head, near)
    shp(cv, rot(ell(*M(0.55, 1.50), 0.08 * s, 0.03 * s), 30 * d, *M(0.55, 1.50)), col, bv=0.01 * s, sh=0.1, ol=0.55)
    shp(cv, m, col, bv=0.05 * s, gl=0.25, sh=sh, ol=0.55)
    cv.over(belly, m * vmask(base - 0.66 * s, base - 0.56 * s) * 0.5)
    cv.over(belly, ell(*M(-0.50, 0.86), 0.07 * s, 0.09 * s) * 0.9)
    dot(cv, *M(0.68, 1.38), 0.025 * s, '#0c0806')
    if antlers:
        a = curve(MP(M, [(0.60, 1.45), (0.52, 1.68), (0.40, 1.88), (0.30, 1.98)]), 0.035 * s)
        for (p, q) in (((0.54, 1.62), (0.66, 1.74)), ((0.47, 1.78), (0.58, 1.92)), ((0.40, 1.88), (0.44, 2.04)), ((0.57, 1.52), (0.70, 1.56))):
            a = union(a, line([M(*p), M(*q)], 0.03 * s))
        shp(cv, a, '#e8dcc0', bv=0.01 * s, gl=0.4, sh=0.2, ol=0.55)
    return m


def gosling(cv, x, base, s, d=1, col='#dcc66a', back='#9a9050'):
    """Fluffy greylag gosling; s = height."""
    legs = lines([((x - s * 0.06, base - s * 0.12), (x - s * 0.07, base)), ((x + s * 0.08, base - s * 0.12), (x + s * 0.09, base))], s * 0.07)
    shp(cv, legs, '#7a7060', bv=0.002, sh=0.1, ol=0.4, ow=0.004)
    body = ell(x, base - s * 0.36, s * 0.40, s * 0.28)
    headm = ell(x + d * s * 0.27, base - s * 0.80, s * 0.19, s * 0.18)
    neck = line([(x + d * s * 0.14, base - s * 0.45), (x + d * s * 0.25, base - s * 0.72)], s * 0.22)
    m = union(body, headm, neck)
    shp(cv, m, col, bv=s * 0.14, gl=0.2, sh=0.25, ol=0.5, ow=0.005)
    cv.over(back, blob([(x - d * s * 0.36, base - s * 0.40), (x - d * s * 0.05, base - s * 0.62), (x + d * s * 0.18, base - s * 0.52),
                        (x + d * s * 0.0, base - s * 0.36)], n=5) * m * 0.75)
    bill = poly([(x + d * s * 0.40, base - s * 0.84), (x + d * s * 0.58, base - s * 0.78), (x + d * s * 0.40, base - s * 0.73)])
    shp(cv, bill, '#4a463a', bv=0.002, sh=0, ol=0.4, ow=0.004)
    dot(cv, x + d * s * 0.30, base - s * 0.85, s * 0.04, '#0c0806')


def gull(cv, x, y, s, col='#f6f6f2', tip='#2a2a2c', up=0.0):
    """Flying gull seen from the front, wings in a shallow M; s = wingspan."""
    wl = tube([(x - s * 0.5, y - s * 0.02 - up), (x - s * 0.26, y - s * 0.16), (x - s * 0.04, y)], s * 0.05, s * 0.09)
    wr = tube([(x + s * 0.04, y), (x + s * 0.26, y - s * 0.16), (x + s * 0.5, y - s * 0.02 - up)], s * 0.09, s * 0.05)
    m = union(wl, wr, ell(x, y + s * 0.01, s * 0.07, s * 0.05))
    shp(cv, m, col, bv=s * 0.03, gl=0.3, sh=0.15, ol=0.5, ow=0.004)
    cv.over(tip, (ell(x - s * 0.47, y - s * 0.03 - up, s * 0.07, s * 0.05) + ell(x + s * 0.47, y - s * 0.03 - up, s * 0.07, s * 0.05)) * m)


def small_quad(cv, cx, base, s, d=1, col='#c8b490', kind='llama', sh=0.25, head_down=False):
    """Small distant quadrupeds for splashes: llama, horse (Yakutian), deer, ostrich-free generic grazer."""
    M = mapper(cx, base, s, d)
    lw = 0.07 * s
    legs = lines([(M(u, 0.5), M(u, 0.0)) for u in (0.30, 0.18, -0.26, -0.36)], lw)
    body = blob(MP(M, [(0.40, 0.90), (0.46, 0.66), (0.30, 0.50), (-0.30, 0.50), (-0.46, 0.66), (-0.40, 0.90), (0.0, 0.94)]))
    if kind == 'llama':
        neck = tube(MP(M, [(0.30, 0.80), (0.40, 1.20), (0.44, 1.50)]), 0.16 * s, 0.11 * s)
        head = union(ell(*M(0.50, 1.52), 0.11 * s, 0.07 * s), line([M(0.42, 1.56), M(0.40, 1.72)], 0.05 * s), line([M(0.47, 1.56), M(0.47, 1.73)], 0.05 * s))
    elif head_down:
        neck = tube(MP(M, [(0.34, 0.86), (0.56, 0.60), (0.64, 0.24)]), 0.20 * s, 0.10 * s)
        head = ell(*M(0.66, 0.18), 0.08 * s, 0.10 * s)
    else:
        neck = tube(MP(M, [(0.32, 0.84), (0.50, 1.10), (0.56, 1.20)]), 0.22 * s, 0.12 * s)
        head = ell(*M(0.66, 1.12), 0.12 * s, 0.07 * s)
    tail = tube(MP(M, [(-0.44, 0.86), (-0.54, 0.60)]), 0.06 * s, 0.05 * s)
    m = union(legs, body, neck, head, tail)
    shp(cv, m, col, bv=0.05 * s, gl=0.2, sh=sh, ol=0.5, ow=0.005)
    cv.mul(m * vmask(base - 0.56 * s, base - 0.3 * s), 0.25)
    return m


def elephant(cv, cx, base, s, d=1, col='#8e887e', sh=0.3):
    M = mapper(cx, base, s, d)
    legs = limbs([(MP(M, [(u, 0.52), (u, 0.02)]), [0.17 * s, 0.15 * s]) for u in (0.34, 0.18, -0.26, -0.40)])
    body = blob(MP(M, [(0.42, 0.95), (0.54, 0.70), (0.42, 0.44), (-0.40, 0.44), (-0.56, 0.66), (-0.48, 0.95), (-0.08, 1.04)]))
    head = blob(MP(M, [(0.38, 1.05), (0.64, 1.10), (0.80, 0.94), (0.82, 0.68), (0.70, 0.60), (0.50, 0.70)]))
    trunk = limb(MP(M, [(0.78, 0.78), (0.88, 0.54), (0.86, 0.28), (0.93, 0.14)]), [0.13 * s, 0.10 * s, 0.07 * s, 0.06 * s])
    tail = tube(MP(M, [(-0.52, 0.88), (-0.60, 0.60)]), 0.03 * s, 0.03 * s)
    m = union(legs, body, head, trunk, tail)
    shp(cv, m, col, bv=0.07 * s, gl=0.2, sh=sh, ol=0.55)
    ear = blob(MP(M, [(0.46, 1.02), (0.62, 1.00), (0.64, 0.72), (0.50, 0.58), (0.38, 0.70)]))
    shp(cv, ear, darken(col, 0.12), bv=0.03 * s, sh=0.15, ol=0.5)
    shp(cv, tube(MP(M, [(0.76, 0.72), (0.86, 0.62), (0.94, 0.66)]), 0.04 * s, 0.02 * s), '#f2ecdc', bv=0.01 * s, sh=0.1, ol=0.5)
    dot(cv, *M(0.70, 0.90), 0.025 * s, '#0c0806')
    return m


def ostrich(cv, cx, base, s, d=1, sh=0.25):
    M = mapper(cx, base, s, d)
    shp(cv, lines([(M(0.05, 0.62), M(0.10, 0.30), M(0.04, 0.0)), (M(-0.08, 0.62), M(-0.14, 0.30), M(-0.10, 0.0))], 0.045 * s), '#d8a8a0', bv=0.01 * s, sh=sh, ol=0.5)
    body = blob(MP(M, [(0.26, 0.82), (0.18, 0.62), (-0.20, 0.58), (-0.40, 0.70), (-0.34, 0.90), (0.0, 0.95)]))
    shp(cv, body, '#26201c', bv=0.06 * s, gl=0.3, sh=sh, ol=0.5)
    cv.over('#f4f0e8', ell(*M(-0.36, 0.80), 0.10 * s, 0.08 * s) * 0.9)
    shp(cv, union(tube(MP(M, [(0.18, 0.86), (0.26, 1.20), (0.24, 1.50)]), 0.06 * s, 0.04 * s), ell(*M(0.28, 1.52), 0.06 * s, 0.045 * s)), '#c8a8a0', bv=0.015 * s, sh=0.15, ol=0.5)


def parrot(cv, x, y, s, d=1, body='#d8281e', wing='#2a6ad8', band='#f2c830'):
    """Scarlet macaw perched, s = height without the tail."""
    tailm = poly([(x - d * s * 0.06, y + s * 0.30), (x - d * s * 0.22, y + s * 1.10), (x - d * s * 0.12, y + s * 1.12), (x + d * s * 0.06, y + s * 0.32)])
    shp(cv, tailm, body, bv=s * 0.04, gl=0.3, sh=0.25, ol=0.55)
    cv.over(wing, poly([(x - d * s * 0.14, y + s * 0.80), (x - d * s * 0.22, y + s * 1.10), (x - d * s * 0.12, y + s * 1.12), (x - d * s * 0.08, y + s * 0.82)]) * 0.9)
    bm = union(ell(x, y + s * 0.15, s * 0.20, s * 0.32), ell(x + d * s * 0.06, y - s * 0.22, s * 0.15, s * 0.15))
    shp(cv, bm, body, bv=s * 0.08, gl=0.35, sh=0.3, ol=0.55)
    wm = blob([(x - d * s * 0.02, y - s * 0.02), (x - d * s * 0.20, y + s * 0.10), (x - d * s * 0.16, y + s * 0.46), (x + d * s * 0.04, y + s * 0.30)], n=5)
    shp(cv, wm, band, bv=s * 0.04, gl=0.3, sh=0.1, ol=0.5)
    cv.over(wing, wm * vmask(y + s * 0.1, y + s * 0.3) * 0.95)
    cv.over('#f6f0e6', ell(x + d * s * 0.11, y - s * 0.22, s * 0.07, s * 0.06) * 0.95)
    bk = blob([(x + d * s * 0.16, y - s * 0.28), (x + d * s * 0.30, y - s * 0.22), (x + d * s * 0.28, y - s * 0.08), (x + d * s * 0.16, y - s * 0.14)], n=4)
    shp(cv, bk, '#2a2420', bv=s * 0.02, gl=0.5, sh=0, ol=0.5)
    dot(cv, x + d * s * 0.10, y - s * 0.24, s * 0.03, '#0c0806')


def fish_m(x, y, s, ang=0.0):
    return rot(union(ell(x, y, s * 0.5, s * 0.17), poly([(x - s * 0.45, y), (x - s * 0.72, y - s * 0.18), (x - s * 0.72, y + s * 0.18)])), ang, x, y)


# ============================================================== people
SKIN = {'pale': '#efcfb4', 'light': '#e2b48e', 'olive': '#c99a6c', 'tan': '#b07a50', 'brown': '#8c5a38', 'dark': '#5e3a24'}


def P(cv, x, base, s, d, cloth, sk='light', **kw):
    return man(cv, x, base, s, d, cloth, SKIN.get(sk, sk), **kw)


def crowd(cv, xs, base, s, cols, sk=('light', 'pale', 'olive'), hats=None, robes=None, a=1.0, dirs=None):
    for i, x in enumerate(xs):
        c = cols[i % len(cols)]
        h = hats[i % len(hats)] if hats else None
        rb = robes[i % len(robes)] if robes else False
        dd = dirs[i % len(dirs)] if dirs else (1 if i % 2 else -1)
        tiny(cv, x, base + (0.008 * ((i * 7) % 3)), s * (0.92 + 0.08 * ((i * 5) % 3) / 2.0), c, SKIN[sk[i % len(sk)]], d=dd, robe=rb,
             hat=h[0] if h else None, hatc=h[1] if h else None, a=a)


def shield_mask(cx, y0, w, h, soft=0.6):
    """Heater-shaped heraldic shield: flat top at y0, point at y0 + h."""
    a, b = cx - w / 2.0, cx + w / 2.0
    pts = [(a, y0), (b, y0), (b, y0 + h * 0.42)] + bez((b, y0 + h * 0.42), (b, y0 + h * 0.86), (cx, y0 + h))[1:] + \
        bez((cx, y0 + h), (a, y0 + h * 0.86), (a, y0 + h * 0.42))[1:]
    return poly(pts, soft)


def crown(cv, cx, cy, w, gold='#f2c440', cap='#b0202a', jewel='#3a7ad8'):
    """Small royal crown; (cx, cy) = middle of the band, w = width."""
    shp(cv, ell(cx, cy - w * 0.22, w * 0.36, w * 0.26) * band(-1, cy), cap, bv=w * 0.08, gl=0.3, sh=0.2)
    pts = [(cx - w * 0.5, cy), (cx - w * 0.52, cy - w * 0.42), (cx - w * 0.28, cy - w * 0.16), (cx, cy - w * 0.52), (cx + w * 0.28, cy - w * 0.16),
           (cx + w * 0.52, cy - w * 0.42), (cx + w * 0.5, cy)]
    shp(cv, union(poly(pts), rect(cx - w * 0.5, cy - w * 0.06, cx + w * 0.5, cy + w * 0.16)), gold, bv=w * 0.06, gl=0.7, sh=0.4, ol=0.6)
    shp(cv, ells([(cx - w * 0.52, cy - w * 0.46, w * 0.07, w * 0.07), (cx, cy - w * 0.57, w * 0.08, w * 0.08), (cx + w * 0.52, cy - w * 0.46, w * 0.07, w * 0.07)]),
        gold, bv=w * 0.04, gl=0.8, sh=0.2, ol=0.6)
    det(cv, ells([(cx - w * 0.25, cy + w * 0.05, w * 0.05, w * 0.05), (cx, cy + w * 0.05, w * 0.06, w * 0.06), (cx + w * 0.25, cy + w * 0.05, w * 0.05, w * 0.05)]),
        jewel, bv=w * 0.03, gl=0.8, ol=0.4)


def giraffe_full(cv, cx, base, s, d=1, col='#e8b44c', patch='#9a5a20'):
    """Standing giraffe in side view, s = total height (head top)."""
    M = mapper(cx, base, s, d)
    legs = lines([(M(u, 0.48), M(u + 0.01, 0.0)) for u in (0.16, 0.10, -0.16, -0.22)], 0.05 * s)
    body = blob(MP(M, [(0.24, 0.62), (0.20, 0.46), (-0.20, 0.44), (-0.28, 0.56), (-0.20, 0.62), (0.0, 0.64)]))
    neck = tube(MP(M, [(0.16, 0.58), (0.24, 0.80), (0.30, 0.94)]), 0.09 * s, 0.05 * s)
    head = union(ell(*M(0.34, 0.95), 0.08 * s, 0.035 * s), lines([(M(0.29, 0.97), M(0.28, 1.02))], 0.02 * s))
    tail = line([M(-0.26, 0.58), M(-0.32, 0.44)], 0.015 * s)
    m = union(legs, body, neck, head, tail)
    shp(cv, m, col, bv=0.03 * s, gl=0.4, sh=0.35, ol=0.6)
    ps = ells([(*M(u, v), 0.025 * s, 0.022 * s) for (u, v) in ((-0.15, 0.55), (-0.05, 0.57), (0.06, 0.55), (0.14, 0.52), (-0.10, 0.49),
                                                               (0.02, 0.49), (0.20, 0.66), (0.24, 0.76), (0.27, 0.86))])
    cv.over(patch, ps * m * 0.85)
    dot(cv, *M(0.34, 0.96), 0.012 * s, '#0c0806')
    return m


def menagerie_fan(cv, cx, cy, rx, ry, n=13, wall='#f0cc5a', grounds=('#d8c08a', '#8ab060', '#c8b07a', '#9ac070'), wh=0.03, a0=0.0):
    """The wheel of wedge-shaped enclosures around a central pavilion, seen from above at a slant."""
    disc = ell(cx, cy, rx, ry)
    for i in range(n):
        t0 = 2 * math.pi * (i / float(n)) + a0
        t1 = 2 * math.pi * ((i + 1) / float(n)) + a0
        pts = [(cx, cy)] + [(cx + rx * math.cos(t0 + (t1 - t0) * k / 8.0), cy + ry * math.sin(t0 + (t1 - t0) * k / 8.0)) for k in range(9)]
        cv.over(grounds[i % len(grounds)], poly(pts) * disc)
    texture(cv, disc, 0.15, 30, 0.45)
    segs = []
    for i in range(n):
        t = 2 * math.pi * (i / float(n)) + a0
        segs.append([(cx, cy), (cx + rx * math.cos(t), cy + ry * math.sin(t))])
    wl = union(lines(segs, mw(0.014, 0.006)), ring(cx, cy, rx, ry, mw(0.02, 0.009)))
    up = shift(wl, 0, -wh)
    cv.mul(blur(shift(wl, 0.006, 0.004), 0.004), 0.35)
    shp(cv, union(wl, up), wall, bv=0.004, gl=0.25, sh=0.25, ol=0.45, ow=0.005)
    return disc


def pavilion8(cv, cx, base, w, wall='#f4e6b0', domec='#5aa08a', trim='#ffffff'):
    """Octagonal baroque pavilion with a copper-green dome and a lantern; w = width."""
    h = w * 0.55
    body = rect(cx - w * 0.5, base - h, cx + w * 0.5, base)
    shp(cv, body, wall, bv=w * 0.06, gl=0.2, sh=0.4, ol=0.6)
    cv.mul(rect(cx + w * 0.17, base - h, cx + w * 0.5, base), 0.18)
    cv.mul(rect(cx - w * 0.5, base - h, cx - w * 0.33, base), 0.08)
    wins = rects([(cx + k * w * 0.2 - w * 0.045, base - h * 0.75, cx + k * w * 0.2 + w * 0.045, base - h * 0.22) for k in (-1, 0, 1)])
    det(cv, wins, '#3a4a5a', gl=0.4, ol=0.4)
    shp(cv, rect(cx - w * 0.55, base - h - w * 0.06, cx + w * 0.55, base - h + w * 0.02), trim, bv=w * 0.02, gl=0.3, sh=0.2)
    K.dome(cv, cx, base - h - w * 0.05, w * 0.45, w * 0.40, domec, finial=None, gloss=0.4, ribs=6)
    lt = base - h - w * 0.45
    shp(cv, rect(cx - w * 0.08, lt - w * 0.14, cx + w * 0.08, lt + w * 0.02), trim, bv=w * 0.02, gl=0.3, sh=0.1)
    shp(cv, ell(cx, lt - w * 0.15, w * 0.1, w * 0.07) * band(-1, lt - w * 0.14), domec, bv=w * 0.03, gl=0.5, sh=0.1)
    shp(cv, ell(cx, lt - w * 0.24, w * 0.025, w * 0.025), '#f2c440', bv=w * 0.01, gl=0.8, sh=0)


# ==================================================================================== CZ  the Beast
@reg()
def hz_tech_honey_hunting():
    cv = Canvas(88101)
    parch(cv, '#6a3a16', '#ffc860', 0.4)
    pts = [(0.20 + 0.06 * math.sin(t * 6.0), 0.95 - t * 0.80) for t in np.linspace(0, 1, 30)]
    smk = ribbon(pts, 0.05, 0.17, soft=3.0)
    cv.over('#c4c0b8', blur(smk, 0.012) * 0.7)
    cv.add('#ffffff', blur(ribbon(pts[:18], 0.02, 0.07, 2.0), 0.01) * 0.25)
    shp(cv, tube([(0.86, 1.02), (0.74, 0.86), (0.63, 0.74)], 0.17, 0.13), '#c4865a', bv=0.04, gl=0.2, sh=0.4)
    shp(cv, ell(0.55, 0.70, 0.13, 0.07), '#c4865a', bv=0.03, gl=0.2, sh=0.2)
    combm = blob([(0.18, 0.32), (0.36, 0.17), (0.62, 0.13), (0.82, 0.22), (0.88, 0.42), (0.78, 0.60), (0.54, 0.67), (0.30, 0.62), (0.16, 0.48)], n=8)
    shp(cv, combm, '#f2a92a', bv=0.035, gl=0.55, sh=0.55, ol=0.75)
    comb_cells(cv, combm, (0.12, 0.10, 0.92, 0.70), 0.042, capped=0.25)
    cv.add('#fff4c0', ell(0.36, 0.26, 0.14, 0.06, soft=4) * combm * 0.35)
    for (x, y0, L) in ((0.30, 0.60, 0.15), (0.40, 0.64, 0.24), (0.72, 0.58, 0.11)):
        dm = union(line([(x, y0), (x, y0 + L)], 0.026), ell(x, y0 + L + 0.01, 0.026, 0.034))
        shp(cv, dm, '#f6b224', bv=0.012, gl=0.8, sh=0.25, ol=0.55)
    shp(cv, lines([((x, 0.725), (x - 0.01, 0.635)) for x in (0.47, 0.53, 0.59)], 0.05), '#d0946a', bv=0.015, gl=0.25, sh=0.25, ol=0.6)
    shp(cv, tube([(0.66, 0.71), (0.72, 0.63), (0.745, 0.555)], 0.055, 0.045), '#d0946a', bv=0.015, gl=0.25, sh=0.25, ol=0.6)
    bee(cv, 0.25, 0.16, 0.11, 10, d=1)
    bee(cv, 0.83, 0.12, 0.10, -12, d=-1)
    bee(cv, 0.87, 0.70, 0.095, 15, d=-1)
    return fin(cv, 'azure')


@reg()
def hz_tech_draught_animals():
    cv = Canvas(88102)
    parch(cv, '#c08a34', '#fff2c0', 0.35)
    for cx in (0.30, 0.70):
        for sg in (-1, 1):
            x = cx + sg * 0.165
            shp(cv, tube([(x, 0.38), (x, 0.62), (x - sg * 0.035, 0.80)], 0.034, 0.028), '#8a5a2c', bv=0.012, gl=0.3, sh=0.35)
    beam = blob([(0.05, 0.36), (0.20, 0.30), (0.40, 0.335), (0.50, 0.325), (0.60, 0.335), (0.80, 0.30), (0.95, 0.36), (0.95, 0.43),
                 (0.80, 0.395), (0.60, 0.425), (0.50, 0.415), (0.40, 0.425), (0.20, 0.395), (0.05, 0.43)], n=4)
    shp(cv, beam, '#a86c34', bv=0.02, gl=0.35, sh=0.5, ol=0.65)
    cv.mul(lines([[(0.08, 0.372 + 0.014 * k), (0.92, 0.372 + 0.014 * k)] for k in range(3)], 0.004) * beam, 0.25)
    shp(cv, rect(0.487, 0.29, 0.513, 0.46), '#5a3a1c', bv=0.006, sh=0.2)
    ox_front(cv, 0.30, 0.585, 0.40, '#5e3c22', blaze='#e8d8c0')
    ox_front(cv, 0.70, 0.585, 0.40, '#7e4c28')
    return fin(cv, 'azure')


@reg()
def hz_tech_menageries():
    cv = Canvas(88103)
    parch(cv, '#7a1a1a', '#ffb070', 0.35)
    stone = rect(0.20, 0.70, 0.80, 0.92)
    shp(cv, stone, '#b8ad98', bv=0.02, gl=0.2, sh=0.5)
    texture(cv, stone, 0.2, 20, 0.45)
    shp(cv, rect(0.15, 0.665, 0.85, 0.715), '#d8cebc', bv=0.012, gl=0.3, sh=0.3)
    lion_sit(cv, 0.535, 0.675, 0.58, d=-1)
    xs = np.arange(0.12, 0.90, 0.095)
    bars = rects([(x - 0.011, 0.56, x + 0.011, 0.95) for x in xs])
    rails = rects([(0.08, 0.60, 0.92, 0.625), (0.08, 0.86, 0.92, 0.885)])
    tips = polys([[(x - 0.024, 0.565), (x, 0.51), (x + 0.024, 0.565)] for x in xs])
    scr = Z()
    for x in xs[:-1] + 0.0475:
        scr = union(scr, ring(x - 0.016, 0.74, 0.02, 0.032, 0.01), ring(x + 0.016, 0.74, 0.02, 0.032, 0.01))
    iron = union(bars, rails, tips, scr * rect(0.08, 0.62, 0.92, 0.86))
    shp(cv, iron, '#1c1c20', bv=0.006, gl=0.6, sh=0.45, ol=0.6)
    return fin(cv, 'azure')


@reg()
def hz_tech_zoological_gardens():
    cv = Canvas(88104)
    parch(cv, '#3e6a2c', '#e8f0b0', 0.35)
    giraffe_neck(cv, [(0.66, 0.99), (0.65, 0.66), (0.59, 0.38), (0.52, 0.18)], 0.15, 0.085, 0.17, d=1)
    for x in (0.18, 0.82):
        shp(cv, rect(x - 0.05, 0.42, x + 0.05, 0.96), '#2a2a2e', bv=0.015, gl=0.5, sh=0.5)
        shp(cv, rect(x - 0.065, 0.40, x + 0.065, 0.44), '#3a3a40', bv=0.008, gl=0.5, sh=0.3)
        shp(cv, ell(x, 0.36, 0.045, 0.045), '#2a2a2e', bv=0.02, gl=0.7, sh=0.3)
    xs = np.arange(0.275, 0.74, 0.0575)
    ytop = lambda x: 0.52 - 0.21 * math.sqrt(max(0.0, 1 - ((x - 0.5) / 0.32) ** 2))
    bars = rects([(x - 0.008, ytop(x), x + 0.008, 0.96) for x in xs])
    tips = polys([[(x - 0.018, ytop(x) + 0.01), (x, ytop(x) - 0.035), (x + 0.018, ytop(x) + 0.01)] for x in xs])
    archm = union(arc(0.5, 0.52, 0.32, 0.21, 180, 360, 0.024), arc(0.5, 0.56, 0.30, 0.17, 185, 355, 0.014))
    scr = union(*[ring(x + 0.029, 0.76, 0.022, 0.034, 0.009) for x in xs[:-1]]) * rect(0.23, 0.64, 0.77, 0.88)
    iron = union(bars, tips, archm, scr, rect(0.22, 0.63, 0.78, 0.65), rect(0.22, 0.88, 0.78, 0.90))
    shp(cv, iron, '#1e1e22', bv=0.005, gl=0.6, sh=0.45, ol=0.6)
    lv = Z()
    for k in range(13):
        t = math.radians(185 + 170 * k / 12.0)
        x, y = 0.5 + 0.33 * math.cos(t), 0.52 + 0.22 * math.sin(t)
        lv = union(lv, rot(ell(x, y - 0.012, 0.022, 0.011), -math.degrees(t) + 90 + (30 if k % 2 else -30), x, y - 0.012))
    shp(cv, lv, '#5aa040', bv=0.005, gl=0.4, sh=0.2, ol=0.5)
    return fin(cv, 'azure')


@reg()
def hz_tech_ethology():
    cv = Canvas(88105)
    field(cv, '#c4dce8', '#ece6cc', '#ffffff', 0.25)
    K.land(cv, '#7aa050', 0.70, haze_col='#e8ecd8', haze=0.3)
    grass(cv, -0.05, 1.05, 0.72, 0.98, 60, 0.05, '#4f7a30')
    goose(cv, 0.34, 0.785, 0.34, d=-1, pose='alert', col='#a29c90', bill='#f08a3c', wings=0.0, open_=False, shade='#686258')
    for i, (x, sz) in enumerate(((0.62, 0.11), (0.705, 0.105), (0.79, 0.10), (0.87, 0.095))):
        gosling(cv, x, 0.795 + 0.008 * (i % 2), sz, d=-1)
    for dx in (-0.034, 0.034):
        shp(cv, rrect(0.20 + dx - 0.03, 0.80, 0.20 + dx + 0.03, 0.93, 0.012), '#2a2c30', bv=0.012, gl=0.5, sh=0.4)
        shp(cv, ell(0.20 + dx, 0.80, 0.03, 0.012), '#5a7aa8', bv=0.006, gl=0.8, sh=0, ol=0.5)
    shp(cv, rect(0.19, 0.84, 0.21, 0.88), '#4a4c50', bv=0.004, sh=0)
    return fin(cv, 'azure')


@reg()
def hz_tech_rewilding():
    cv = Canvas(88106)
    field(cv, '#86b6e0', '#e6f0e8')
    K.hills(cv, 0.40, '#8aa4b8', amp=0.05)
    K.hills(cv, 0.52, '#6aa04c', amp=0.05)
    K.hills(cv, 0.66, '#4f8e3c', amp=0.04)
    rv = ribbon(cr([(0.74, 0.50), (0.64, 0.58), (0.82, 0.68), (0.62, 0.82), (0.88, 1.04)], 8, closed=False), 0.012, 0.14, soft=1.0)
    cv.over(vgrad('#c4e6f8', '#3a8ad0', 0.5, 1.0), rv)
    cv.add('#ffffff', edge(rv, 0.004) * 0.35)
    for (x, y, s) in ((0.93, 0.62, 0.13), (0.56, 0.60, 0.09), (0.95, 0.86, 0.17)):
        spruce(cv, x, y, s, s * 0.5, '#2a5a34', sh=0.2)
    wolf_head(cv, 0.385, 0.46, 0.44, d=1)
    return fin(cv, 'azure')


@reg()
def hz_tech_assisted_migration():
    cv = Canvas(88107)
    K.surface(cv, 'mars', horizon=0.56)
    cv.add('#ff9a5a', rmask(0.30, 0.45, 0.7) ** 2 * 0.25)
    K.dome_hab(cv, 0.845, 0.565, 0.15, inner='#4f8a4a')
    gm = blob([(0.06, 0.86), (0.20, 0.76), (0.50, 0.73), (0.82, 0.76), (0.95, 0.86), (0.80, 0.94), (0.40, 0.96), (0.12, 0.93)], n=8)
    shp(cv, gm, '#5f9a3e', bv=0.02, gl=0.1, sh=0.3, ol=0.4)
    grass(cv, 0.1, 0.9, 0.76, 0.93, 70, 0.04, '#3f7a2a')
    muskox(cv, 0.50, 0.885, 0.40, d=-1)
    return fin(cv, 'azure')


@reg()
def hz_honey_hunters_camp():
    cv = Canvas(88111)
    cv.fill(vgrad('#4e4844', '#2a2624', 0.0, 1.0))
    n = noise(cv.rng, 7, 4)
    cv.img = np.clip(cv.img * (0.72 + 0.56 * n[..., None]), 0, 1)
    cv.mul(lines([[(0.08, 0.30), (0.16, 0.50), (0.12, 0.70)], [(0.90, 0.70), (0.82, 0.86), (0.86, 0.98)], [(0.20, 0.80), (0.30, 0.86)]], 0.008), 0.5)
    comb = ell(0.64, 0.10, 0.26, 0.50) * band(0.10, 1.1)
    shp(cv, comb, '#f0a628', bv=0.03, gl=0.5, sh=0.6, ol=0.7)
    comb_cells(cv, comb, (0.36, 0.10, 0.92, 0.62), 0.036, capped=0.3)
    cv.mul(comb * vmask(0.30, 0.62), 0.25)
    shp(cv, blob([(-0.1, -0.05), (1.1, -0.05), (1.1, 0.11), (0.80, 0.14), (0.50, 0.12), (0.20, 0.15), (-0.1, 0.13)], n=4), '#3a3430', bv=0.02, sh=0.6)
    ropes = lines([[(0.28, 0.12), (0.31, 0.80)], [(0.38, 0.12), (0.40, 0.80)]], 0.016)
    rungs = lines([[(0.28 + 0.03 * (y - 0.12) / 0.68, y), (0.38 + 0.02 * (y - 0.12) / 0.68, y)] for y in np.arange(0.19, 0.80, 0.075)], 0.017)
    shp(cv, union(ropes, rungs), '#b08a5a', bv=0.004, gl=0.3, sh=0.45, ol=0.6)
    K.puff(cv, 0.50, 0.66, 0.07, n=5, col='#a8a29a', drift=(0.035, -0.06), a=0.7)
    shp(cv, line([(0.30, 0.97), (0.44, 0.80)], 0.03), '#6a4a2a', bv=0.008, sh=0.4)
    K.flame(cv, 0.45, 0.82, 0.14)
    for (x, y, a) in ((0.84, 0.70, 10), (0.52, 0.56, -15), (0.92, 0.48, 20)):
        bee(cv, x, y, 0.07, a, d=-1)
    return fin(cv, 'bronze')


def _ochre_figure(x, y, s, d=1):
    """Levantine honey gatherer, painted: head, body, legs on the ropes, one arm raised; s = figure height."""
    return union(ell(x, y, s * 0.075, s * 0.085),
                 line([(x - d * s * 0.01, y + s * 0.10), (x - d * s * 0.07, y + s * 0.42)], s * 0.10),
                 line([(x - d * s * 0.07, y + s * 0.42), (x - d * s * 0.18, y + s * 0.62), (x - d * s * 0.20, y + s * 0.82)], s * 0.06),
                 line([(x - d * s * 0.07, y + s * 0.42), (x + d * s * 0.04, y + s * 0.64), (x - d * s * 0.03, y + s * 0.86)], s * 0.06),
                 line([(x, y + s * 0.14), (x + d * s * 0.14, y - s * 0.04), (x + d * s * 0.22, y - s * 0.20)], s * 0.055),
                 line([(x - d * s * 0.02, y + s * 0.16), (x - d * s * 0.12, y + s * 0.24)], s * 0.05),
                 ell(x - d * s * 0.16, y + s * 0.34, s * 0.08, s * 0.10))


def _ibex(x, base, s, d=1, run=True):
    """Painted wild goat: body, legs, tail and the great curved horns."""
    f = lambda u: x + d * u * s
    m = union(ell(f(0.0), base - s * 0.55, s * 0.36, s * 0.14), line([(f(0.30), base - s * 0.60), (f(0.46), base - s * 0.80)], s * 0.10),
              ell(f(0.52), base - s * 0.82, s * 0.10, s * 0.06),
              curve([(f(0.42), base - s * 0.86), (f(0.30), base - s * 1.16), (f(0.08), base - s * 1.20)], s * 0.05))
    if run:
        m = union(m, lines([((f(0.24), base - s * 0.50), (f(0.50), base - s * 0.30)), ((f(0.18), base - s * 0.48), (f(0.30), base - s * 0.08)),
                            ((f(-0.24), base - s * 0.50), (f(-0.50), base - s * 0.30)), ((f(-0.20), base - s * 0.48), (f(-0.34), base - s * 0.06))], s * 0.06))
    else:
        m = union(m, lines([((f(u), base - s * 0.5), (f(u), base)) for u in (0.24, 0.16, -0.2, -0.28)], s * 0.06))
    return m


def _archer(x, base, s, d=1):
    """Painted archer drawing a bow."""
    m = union(ell(x, base - s * 0.92, s * 0.07, s * 0.08), line([(x, base - s * 0.84), (x - d * s * 0.04, base - s * 0.45)], s * 0.08),
              lines([((x - d * s * 0.04, base - s * 0.45), (x + d * s * 0.20, base)), ((x - d * s * 0.04, base - s * 0.45), (x - d * s * 0.26, base - s * 0.02))], s * 0.05),
              line([(x, base - s * 0.75), (x + d * s * 0.32, base - s * 0.74)], s * 0.045),
              line([(x, base - s * 0.75), (x - d * s * 0.10, base - s * 0.70)], s * 0.045),
              arc(x + d * s * 0.28, base - s * 0.74, s * 0.10, s * 0.30, 270 if d > 0 else 90, 450 if d > 0 else 270, s * 0.03),
              line([(x - d * s * 0.10, base - s * 0.74), (x + d * s * 0.50, base - s * 0.75)], s * 0.02))
    return m


@reg(splash=True)
def hz_cuevas_de_la_arana():
    cv = Canvas(88112)
    if SPL:
        return _cuevas_splash(cv)
    cv.fill(vgrad('#f2e6c8', '#d6c098', 0.0, 1.0))
    n = noise(cv.rng, 5, 4)
    cv.img = np.clip(cv.img * (0.86 + 0.24 * n[..., None]), 0, 1)
    cv.mul(lines([[(0.0, 0.62), (0.30, 0.66), (0.44, 0.64)], [(0.62, 0.90), (0.80, 0.84), (1.0, 0.88)], [(0.86, 0.50), (0.96, 0.58)]], 0.006), 0.3)
    hole = blob([(0.60, 0.22), (0.74, 0.17), (0.86, 0.25), (0.82, 0.36), (0.68, 0.39), (0.58, 0.31)], n=6)
    shp(cv, hole, '#2a1a12', bv=0.025, depth=-1.0, gl=0.0, sh=0, ol=0.5)
    ochre = '#a8341a'
    ropes = lines([[(0.40, 0.04), (0.42, 0.40), (0.41, 0.96)], [(0.47, 0.04), (0.485, 0.40), (0.50, 0.96)]], 0.017)
    paint_m = union(ropes, _ochre_figure(0.505, 0.42, 0.36, d=1))
    pn = noise(cv.rng, 30, 2)
    cv.over(ochre, paint_m * (0.72 + 0.28 * pn))
    es = []
    for k in range(16):
        a = 2 * math.pi * k / 16.0 + cv.rng.random() * 0.3
        r = 0.12 + 0.06 * cv.rng.random()
        es.append((0.72 + r * math.cos(a) * 1.1, 0.28 + r * math.sin(a) * 0.9, 0.011, 0.008))
    bm = ells(es)
    cv.over(ochre, bm * 0.9)
    cv.over(ochre, lines([[(e[0] - 0.012, e[1] - 0.012), (e[0], e[1])] for e in es[::2]], 0.006) * 0.6)
    return fin(cv, 'gold', 'gold')


def _cuevas_splash(cv):
    sky2(cv, '#4a8ad6', '#d2e6f2', horizon=0.55, clouds=0.25)
    K.hills(cv, 0.36, '#9aa070', amp=0.05)
    for i in range(14):
        x = XMIN + 0.02 + 0.03 * i
        K.tree(cv, x, 0.42 + 0.06 * cv.rng.random(), 0.06 + 0.03 * cv.rng.random(), 'round', '#3e6a34', '#4a3a2a')
    K.hills(cv, 0.56, '#8a8a58', amp=0.04)
    sm = ribbon(cr([(XMIN, 0.66), (-0.12, 0.64), (0.0, 0.68)], 6, closed=False), 0.02, 0.03)
    cv.over('#7ab8d8', sm)
    wallm = poly([(0.04, -0.05), (XMAX + 0.1, -0.05), (XMAX + 0.1, 0.80), (0.10, 0.80), (0.03, 0.52), (-0.02, 0.22)], soft=2.0)
    cv.over(vgrad('#efe2c4', '#d4bc90', 0.0, 0.8), wallm)
    n = noise(cv.rng, 5, 4)
    cv.img = np.clip(cv.img * (1 - wallm[..., None] * (0.14 - 0.28 * n[..., None])), 0, 1)
    over_ = poly([(-0.02, -0.05), (XMAX + 0.1, -0.05), (XMAX + 0.1, 0.10), (0.80, 0.14), (0.40, 0.12), (0.10, 0.16), (-0.02, 0.24)], soft=3.0)
    cv.over(vgrad('#8a7a64', '#b4a284', 0.0, 0.18), over_)
    cv.mul(blur(shift(over_, 0.0, 0.03), 0.02) * (1 - over_) * wallm, 0.3)
    cv.mul(lines([[(0.2, 0.55), (0.5, 0.60), (0.7, 0.57)], [(0.9, 0.30), (1.1, 0.36)], [(0.55, 0.20), (0.62, 0.32)]], 0.004), 0.25)
    ochre = '#a8341a'
    hole = blob([(0.42, 0.20), (0.50, 0.18), (0.55, 0.24), (0.52, 0.30), (0.44, 0.30)], n=5)
    cv.over('#3a2a1e', hole * 0.85)
    pm = union(lines([[(0.33, 0.14), (0.34, 0.30), (0.335, 0.52)], [(0.37, 0.14), (0.38, 0.30), (0.385, 0.52)]], 0.006),
               _ochre_figure(0.38, 0.26, 0.15, d=1),
               _archer(0.70, 0.46, 0.13, 1), _archer(0.78, 0.47, 0.12, 1), _archer(0.64, 0.42, 0.10, 1),
               _ibex(0.92, 0.44, 0.10, 1), _ibex(1.04, 0.40, 0.09, 1), _ibex(1.10, 0.47, 0.08, 1, run=False))
    es = [(0.49 + 0.07 * math.cos(a) + 0.01 * math.sin(3 * a), 0.25 + 0.06 * math.sin(a), 0.004, 0.003) for a in np.linspace(0, 6.0, 18)]
    pm = union(pm, ells(es))
    pn = noise(cv.rng, 40, 2)
    cv.over(ochre, pm * (0.66 + 0.3 * pn))
    floor = band(0.74, 1.02)
    K.land(cv, '#b88a58', 0.74)
    for _ in range(int(14 * (XMAX - XMIN))):
        x, y = randx(cv.rng), 0.78 + 0.2 * cv.rng.random()
        r = 0.008 + 0.016 * cv.rng.random()
        shp(cv, ell(x, y, r * 1.4, r), '#a89474', bv=r * 0.5, gl=0.2, sh=0.3, ol=0.3)
    for (x, s) in ((-0.20, 0.10), (-0.12, 0.13), (1.18, 0.12)):
        K.tree(cv, x, 0.80, s, 'round', '#4a6a34', '#4a3a2a')
    hides = ('#8a6040', '#a07850', '#6e4e34', '#94704a')
    figs = [(0.14, 0.33, 1, (0.30, 0.55)), (0.25, 0.36, 1, None), (0.40, 0.31, -1, None), (0.53, 0.34, -1, (0.44, 0.56))]
    for i, (x, s, d, hp) in enumerate(figs):
        o = P(cv, x, 0.97, s, d, hides[i], 'tan' if i % 2 else 'brown', hat='curls' if i % 2 else 'long', hand=hp, legc='#6a4a30', robe=0.32,
              hairc='#2a1a10')
        if i == 0:
            hx, hy = o['hand']
            shp(cv, line([(hx - 0.02, hy + 0.05), (hx + 0.01, hy - 0.04)], 0.012), '#6a4a2a', bv=0.004, sh=0.2)
            K.flame(cv, hx + 0.012, hy - 0.035, 0.07)
            K.puff(cv, hx + 0.03, hy - 0.10, 0.04, n=6, col='#bcb6ac', drift=(0.02, -0.04), a=0.6)
        if i == 2:
            bx, by = o['hand2']
            shp(cv, blob([(bx - 0.03, by), (bx + 0.03, by), (bx + 0.04, by + 0.07), (bx - 0.035, by + 0.075)], n=4), '#7a4e2a', bv=0.01, gl=0.3, sh=0.3)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_ox_wagon_yard():
    cv = Canvas(88113)
    sky2(cv, '#7ab0dc', '#f2e2b8', horizon=0.60, clouds=0.25)
    K.land(cv, '#c89a58', 0.60, haze_col='#f2e2b8', haze=0.3)
    fence = union(rects([(x - 0.008, 0.47, x + 0.008, 0.63) for x in np.arange(-0.2, 1.25, 0.09)]), rects([(XMIN, 0.51, XMAX, 0.525), (XMIN, 0.57, XMAX, 0.585)]))
    shp(cv, fence, '#8a6a44', bv=0.003, sh=0.25, ol=0.45)
    ox_side(cv, 0.71, 0.835, 0.24, d=1, col='#8a5a34', dk=0.35, sh=0.2)
    shp(cv, line([(0.38, 0.69), (0.80, 0.615)], 0.022), '#7a5230', bv=0.006, sh=0.3)
    shp(cv, rect(0.08, 0.50, 0.42, 0.69), '#9a6a3a', bv=0.012, gl=0.25, sh=0.4)
    cv.mul(lines([[(0.08, y), (0.42, y)] for y in (0.565, 0.63)], 0.005), 0.4)
    shp(cv, blob([(0.07, 0.52), (0.14, 0.40), (0.26, 0.36), (0.38, 0.40), (0.44, 0.52)], n=6), '#e8c860', bv=0.03, gl=0.3, sh=0.3)
    cv.mul(lines([[(0.10 + 0.04 * k, 0.50), (0.13 + 0.04 * k, 0.42)] for k in range(8)], 0.004) * rect(0.07, 0.36, 0.44, 0.52), 0.25)
    wm = ell(0.25, 0.755, 0.125, 0.125)
    shp(cv, wm, '#8a5a2e', bv=0.03, gl=0.3, sh=0.5, ol=0.65)
    cv.mul(lines([[(0.17, 0.66), (0.17, 0.85)], [(0.33, 0.66), (0.33, 0.85)]], 0.006) * wm, 0.45)
    cv.mul(ring(0.25, 0.755, 0.112, 0.112, 0.012), 0.35)
    shp(cv, ell(0.25, 0.755, 0.03, 0.03), '#4a3018', bv=0.01, gl=0.4, sh=0.2)
    ox_side(cv, 0.645, 0.885, 0.27, d=1, col='#a06a3a')
    yk = union(rr(0.775, 0.592, 0.06, 0.04, 0, 0.01), arc(0.775, 0.66, 0.035, 0.06, 0, 180, 0.012))
    shp(cv, yk, '#6a4422', bv=0.008, gl=0.3, sh=0.3)
    return fin(cv, 'bronze')


@reg()
def hz_shepherds_fold():
    cv = Canvas(88114)
    sky2(cv, '#6aa0d8', '#dcecf4', horizon=0.40, clouds=0.3)
    K.hills(cv, 0.30, '#8ab070', amp=0.04)
    K.hills(cv, 0.42, '#6a9a4a', amp=0.03)
    grass(cv, -0.05, 1.05, 0.46, 0.98, 50, 0.03, '#4a7a34')
    cx, cy, rx, ry, h = 0.48, 0.70, 0.38, 0.17, 0.10
    body = union(ell(cx, cy, rx, ry), rect(cx - rx, cy - h, cx + rx, cy), ell(cx, cy - h, rx, ry))
    stone = '#a8a49a'
    shp(cv, body, stone, bv=0.02, gl=0.15, sh=0.45, ol=0.6)
    inner = ell(cx, cy - h, rx - 0.045, ry - 0.032)
    floor = inner * shift(inner, 0, h * 0.8)
    cv.over('#6f9a4c', inner)
    cv.over('#7a766c', sub(inner, shift(inner, 0, h * 0.8)))
    cv.mul(sub(inner, shift(inner, 0, h * 0.8)) * vmask(cy - h - ry, cy - h), 0.3)
    for (x, b, s, d) in ((0.36, 0.665, 0.10, 1), (0.53, 0.645, 0.095, -1), (0.62, 0.70, 0.10, -1), (0.44, 0.715, 0.10, 1)):
        sheep_side(cv, x, b, s, d, sh=0.25, graze=(x > 0.5))
    front = union(sub(ell(cx, cy - h, rx, ry), inner) * band(cy - h, 2), rect(cx - rx, cy - h, cx + rx, cy) * sub(Z() + 1, ell(cx, cy - h, rx, ry) * band(-1, cy - h)),
                  ell(cx, cy, rx, ry) * band(cy, 2))
    front = front * sub(Z() + 1, inner)
    shp(cv, front, stone, bv=0.012, gl=0.15, sh=0.0, ol=0.5)
    segs = []
    for k in range(4):
        y = cy - h + 0.022 + k * 0.024
        segs.append([(cx + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in range(0, 181, 10)])
    jt = []
    for k in range(70):
        a = math.radians(5 + 170 * cv.rng.random())
        y = cy - h + 0.01 + 0.10 * cv.rng.random()
        x0, y0 = cx + rx * math.cos(a), y + ry * math.sin(a)
        jt.append([(x0, y0), (x0, y0 + 0.02)])
    cv.mul(union(lines(segs, 0.005), lines(jt, 0.004)) * front, 0.4)
    texture(cv, body, 0.2, 40, 0.5)
    shp(cv, union(line([(0.80, 0.90), (0.87, 0.42)], 0.016), arc(0.90, 0.43, 0.035, 0.04, 180, 360, 0.016)), '#7a5430', bv=0.005, gl=0.3, sh=0.4, ol=0.55)
    return fin(cv, 'bronze')


@reg()
def hz_royal_hunting_park():
    cv = Canvas(88115)
    sky2(cv, '#4a86c8', '#cfe4f0', horizon=0.40, clouds=0.25)
    K.land(cv, '#5f9a3e', 0.40)
    wallr = rect(XMIN, 0.28, XMAX, 0.44)
    shp(cv, union(wallr, rects([(x, 0.24, x + 0.045, 0.29) for x in np.arange(XMIN, XMAX, 0.09)])), '#b4583c', bv=0.008, gl=0.2, sh=0.3)
    bricks(cv, wallr, XMIN, XMAX, 0.28, 0.44, 0.06, 0.03, '#6a2a1a', 0.35)
    for (x, b, s) in ((0.10, 0.62, 0.30), (0.90, 0.58, 0.28), (0.60, 0.50, 0.20)):
        K.tree(cv, x, b, s, 'round', '#2f6a2c', '#5a3a22')
    grass(cv, -0.05, 1.05, 0.50, 0.98, 40, 0.03, '#3f7a2c')
    deer(cv, 0.80, 0.80, 0.15, d=1, run=True, col='#a86a3a')
    hd = horse(cv, 0.35, 0.92, 0.27, d=1, col='#f0eadc', mane='#c8b8a0', pose='gallop', tail='stream', hoofc='#5a4a3a', sh=0.35)
    sx, sy = hd['back'][0] + 0.03, hd['back'][1] - 0.005
    cape = poly([(sx - 0.01, sy - 0.15), (sx - 0.16, sy - 0.10), (sx - 0.20, sy - 0.02), (sx - 0.02, sy - 0.04)])
    shp(cv, cape, '#d8a830', bv=0.01, gl=0.3, sh=0.3)
    shp(cv, tube([(sx, sy - 0.01), (sx + 0.05, sy + 0.07), (sx + 0.035, sy + 0.14)], 0.045, 0.035), '#2a3a6a', bv=0.01, gl=0.2, sh=0.25)
    tor = blob([(sx - 0.045, sy), (sx + 0.045, sy), (sx + 0.05, sy - 0.12), (sx - 0.035, sy - 0.135)], n=4)
    shp(cv, tor, '#c0302a', bv=0.015, gl=0.3, sh=0.3)
    hx, hy = sx + 0.01, sy - 0.175
    shp(cv, ell(hx, hy, 0.034, 0.036), SKIN['light'], bv=0.012, gl=0.25, sh=0.15)
    shp(cv, poly([(hx - 0.036, hy - 0.02), (hx - 0.04, hy - 0.07), (hx - 0.018, hy - 0.045), (hx, hy - 0.08), (hx + 0.018, hy - 0.045),
                  (hx + 0.04, hy - 0.07), (hx + 0.036, hy - 0.02)]), '#f2c440', bv=0.008, gl=0.8, sh=0.15, ol=0.55)
    shp(cv, line([(sx - 0.07, sy - 0.05), (sx + 0.34, sy - 0.27)], 0.014), '#7a5a3a', bv=0.004, sh=0.25)
    shp(cv, poly([(sx + 0.33, sy - 0.29), (sx + 0.39, sy - 0.31), (sx + 0.35, sy - 0.255)]), '#d8dde4', bv=0.004, gl=0.7, sh=0.2)
    shp(cv, tube([(sx + 0.03, sy - 0.11), (sx + 0.09, sy - 0.17), (sx + 0.13, sy - 0.135)], 0.034, 0.03), '#c0302a', bv=0.01, sh=0.2)
    shp(cv, ell(sx + 0.135, sy - 0.135, 0.016, 0.016), SKIN['light'], bv=0.006, sh=0)
    return fin(cv, 'bronze')


def white_tower(cv, x0, x1, top, base, col='#d8d2c2', turret_cap=None):
    """The keep of the Tower of London: a pale square keep, four corner turrets, battlements."""
    shp(cv, rect(x0, top, x1, base), col, bv=0.015, gl=0.2, sh=0.4, ol=0.6)
    w = x1 - x0
    cv.mul(rect(x0 + w * 0.62, top, x1, base), 0.15)
    for (a, b) in ((x0 - w * 0.03, x0 + w * 0.13), (x1 - w * 0.13, x1 + w * 0.03), (x0 + w * 0.44, x0 + w * 0.56)):
        th = top - w * (0.14 if b < x1 - w * 0.2 or a > x1 - w * 0.2 else 0.0)
        shp(cv, rect(a, th, b, base), lighten(col, 0.05), bv=0.01, gl=0.2, sh=0.25, ol=0.55)
        shp(cv, rects([(a + (b - a) * k / 3.0 + (b - a) * 0.05, th - w * 0.04, a + (b - a) * (k + 0.55) / 3.0, th + 0.004) for k in range(3)]),
            lighten(col, 0.05), bv=0.004, sh=0.1, ol=0.5)
    shp(cv, rects([(x0 + w * (0.15 + 0.07 * k), top - w * 0.035, x0 + w * (0.19 + 0.07 * k), top + 0.004) for k in range(10) if not 4 <= k <= 5]),
        col, bv=0.004, sh=0.1, ol=0.5)
    wins = []
    for r in range(3):
        for k in range(4):
            x = x0 + w * (0.24 + 0.17 * k)
            y = top + (base - top) * (0.18 + 0.26 * r)
            wins.append((x - w * 0.018, y, x + w * 0.018, y + (base - top) * 0.11))
    det(cv, rects(wins), '#2a2a30', ol=0.3)


@reg(splash=True)
def hz_tower_menagerie():
    cv = Canvas(88116)
    if SPL:
        return _tower_splash(cv)
    sky2(cv, '#5a8ac0', '#d8e4ec', horizon=0.62, clouds=0.35)
    shp(cv, rect(0.46, 0.60, 0.98, 0.72), '#b0aa9a', bv=0.01, sh=0.3)
    white_tower(cv, 0.53, 0.86, 0.26, 0.70)
    shp(cv, line([(0.695, 0.06), (0.695, 0.20)], 0.012), '#3a3a3a', bv=0.003, sh=0.2)
    shp(cv, poly([(0.70, 0.065), (0.88, 0.085), (0.86, 0.12), (0.88, 0.155), (0.70, 0.15)]), '#c0282a', bv=0.01, gl=0.3, sh=0.3)
    shp(cv, star(0.77, 0.11, 0.025, 5, 0.45), '#f2c440', bv=0.004, gl=0.6, sh=0, ol=0.4)
    water = band(0.68, 1.01)
    cv.over(vgrad('#7a9ab0', '#2a4a68', 0.68, 1.0), water)
    wave_lines(cv, XMIN, XMAX, 0.70, 0.98, 26, '#d8e8f2', mw(0.006, 0.003), 0.4)
    chain = [(0.44 + (0.585 - 0.44) * t, 0.655 + (0.695 - 0.655) * t + 0.03 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)]
    polar_bear(cv, 0.29, 0.88, 0.23, d=1)
    cv.over(vgrad('#6a8aa4', '#2a4a68', 0.80, 1.0), band(0.83, 1.01) * 0.78)
    cv.add('#e8f2f8', union(arc(0.36, 0.835, 0.07, 0.014, 0, 180, 0.006), arc(0.20, 0.835, 0.06, 0.012, 0, 180, 0.006)) * 0.6)
    cm = union(*[ring(x, y, 0.012, 0.009, 0.006) for (x, y) in chain])
    shp(cv, cm, '#4a4a50', bv=0.003, gl=0.6, sh=0.25, ol=0.5)
    shp(cv, ring(0.59, 0.695, 0.016, 0.016, 0.007), '#4a4a50', bv=0.003, gl=0.6, sh=0.2)
    return fin(cv, 'gold', 'gold')


def _tower_splash(cv):
    sky2(cv, '#6a8eb4', '#dfe6ea', horizon=0.62, clouds=0.45)
    K.hills(cv, 0.50, '#8a9a8a', amp=0.02)
    for k in range(9):
        x = 0.0 + k * 0.14
        shp(cv, union(rect(x - 0.025, 0.36, x + 0.025, 0.64), rects([(x - 0.03, 0.335, x - 0.012, 0.365), (x - 0.006, 0.335, x + 0.008, 0.365), (x + 0.014, 0.335, x + 0.03, 0.365)])) if k % 3 == 0 else Z(),
            '#c8c0ae', bv=0.008, sh=0.3)
    white_tower(cv, 0.56, 0.96, 0.12, 0.52)
    shp(cv, line([(0.76, -0.02), (0.76, 0.06)], 0.006), '#3a3a3a', bv=0.002, sh=0.1)
    shp(cv, poly([(0.763, -0.015), (0.86, 0.0), (0.85, 0.02), (0.86, 0.04), (0.763, 0.035)]), '#c0282a', bv=0.006, gl=0.3, sh=0.2)
    cw = rect(XMIN, 0.44, XMAX, 0.66)
    shp(cv, union(cw, rects([(x, 0.415, x + 0.03, 0.445) for x in np.arange(XMIN, XMAX, 0.055)])), '#c8c0ae', bv=0.01, gl=0.15, sh=0.4)
    texture(cv, cw, 0.15, 25, 0.45)
    for x in (-0.12, 0.08, 1.12):
        shp(cv, union(rect(x - 0.06, 0.36, x + 0.06, 0.66), rects([(x - 0.065 + 0.03 * k, 0.33, x - 0.045 + 0.03 * k, 0.37) for k in range(5)])), '#d0c8b6', bv=0.02, gl=0.2, sh=0.4)
        cv.mul(rect(x + 0.02, 0.36, x + 0.06, 0.66), 0.15)
        det(cv, rect(x - 0.006, 0.44, x + 0.006, 0.50), '#2a2a30')
    gx = 0.36
    gate = union(rect(gx - 0.075, 0.50, gx + 0.075, 0.66), ell(gx, 0.50, 0.075, 0.06))
    cv.over('#2a2420', gate)
    cv.over('#4a3a2a', rect(gx - 0.075, 0.62, gx + 0.075, 0.66) * gate)
    lion_sit(cv, gx + 0.02, 0.655, 0.12, d=-1, sh=0.2)
    cv.mul(gate * vmask(0.45, 0.66) * 0, 0)
    shp(cv, rects([(x - 0.004, 0.45, x + 0.004, 0.66) for x in np.arange(gx - 0.065, gx + 0.07, 0.026)]) * gate, '#2a2a2e', bv=0.002, gl=0.5, sh=0.2, ol=0.4)
    shp(cv, ring(gx, 0.50, 0.08, 0.065, 0.012) * band(-1, 0.50), '#b8b0a0', bv=0.004, sh=0.1)
    shore = band(0.66, 0.84)
    cv.over(vgrad('#8a7a62', '#6a5a46', 0.66, 0.84), shore)
    texture(cv, shore, 0.2, 30, 0.45)
    cv.over(vgrad('#8aa0b0', '#3a5a72', 0.80, 1.0), band(0.81, 1.01))
    wave_lines(cv, XMIN, XMAX, 0.83, 0.99, 50, '#e0eaf0', 0.003, 0.4)
    cv.over('#8aa0b0', ell(0.66, 0.80, 0.16, 0.025, soft=3) * 0.8)
    o = P(cv, 0.22, 0.75, 0.24, 1, '#6a5a3a', 'light', hat='hood', hatc='#5a4a30', hand=(0.27, 0.66), legc='#4a3a2a')
    bx, by = o['hand2']
    shp(cv, blob([(bx - 0.035, by - 0.01), (bx + 0.035, by - 0.01), (bx + 0.03, by + 0.05), (bx - 0.03, by + 0.05)], n=4), '#a8844a', bv=0.01, gl=0.3, sh=0.3)
    shp(cv, ells([(bx - 0.012, by - 0.012, 0.016, 0.01), (bx + 0.012, by - 0.014, 0.014, 0.01)]), '#b03a3a', bv=0.004, gl=0.4, sh=0)
    chain = [(0.60 + (0.80 - 0.60) * t, 0.74 + (0.64 - 0.74) * t + 0.04 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)]
    shp(cv, union(*[ring(x, y, 0.007, 0.005, 0.0035) for (x, y) in chain]), '#3a3a40', bv=0.002, gl=0.6, sh=0.25, ol=0.5)
    shp(cv, rect(0.795, 0.60, 0.81, 0.67), '#5a4a3a', bv=0.003, sh=0.3)
    polar_bear(cv, 0.52, 0.84, 0.18, d=1, fish=True)
    cv.over('#8aa0b0', band(0.80, 0.86) * hmask(0.30, 0.36) * hmask(0.80, 0.70) * 0.0)
    cv.add('#e8f2f8', union(arc(0.58, 0.835, 0.08, 0.012, 0, 180, 0.003), arc(0.42, 0.84, 0.07, 0.01, 0, 180, 0.003)) * 0.6)
    hoods = ('#6a4a3a', '#4a5a6a', '#7a6a4a', '#5a3a3a', '#3a4a3a', '#8a6a4a')
    for i, x in enumerate(np.linspace(XMIN + 0.04, 0.10, 7)):
        P(cv, x, 0.76 + 0.02 * (i % 2), 0.22 + 0.02 * (i % 3), 1, hoods[i % 6], ('light', 'pale', 'olive')[i % 3], hat='hood', hatc=darken(hoods[i % 6], 0.2),
          legc='#3a3028', robe=0.05 if i % 2 else None, hand=(x + 0.06, 0.62) if i == 3 else None)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_zoological_station():
    cv = Canvas(88117)
    sky2(cv, '#4a90d0', '#d6ecf6', horizon=0.52, clouds=0.25)
    K.sea(cv, '#2f7ab0', 0.46, waves=0.4)
    K.land(cv, '#e2c88a', 0.58, haze_col=None)
    shp(cv, rect(0.12, 0.22, 0.88, 0.62), '#f4f2ea', bv=0.012, gl=0.2, sh=0.4)
    shp(cv, poly([(0.08, 0.235), (0.20, 0.14), (0.80, 0.14), (0.92, 0.235)]), '#c87a5a', bv=0.012, gl=0.2, sh=0.3)
    wins = Z()
    for x in np.arange(0.20, 0.82, 0.12):
        wins = union(wins, rect(x - 0.032, 0.32, x + 0.032, 0.54), ell(x, 0.32, 0.032, 0.03))
    det(cv, wins, '#3a6a8a', gl=0.6, ol=0.5)
    cv.add('#ffffff', wins * vmask(0.36, 0.28) * 0.3)
    shp(cv, rect(0.18, 0.58, 0.82, 0.93), '#3a4048', bv=0.012, gl=0.5, sh=0.5)
    tank = rect(0.21, 0.605, 0.79, 0.905)
    cv.over(vgrad('#8ad0e8', '#1e6a9a', 0.60, 0.90), tank)
    cv.over('#e6d4a0', rect(0.21, 0.86, 0.79, 0.905))
    bell = ell(0.39, 0.70, 0.085, 0.065) * band(-1, 0.705)
    tents = lines([[(0.33 + 0.03 * k, 0.70), (0.335 + 0.03 * k + 0.012 * math.sin(k), 0.76), (0.33 + 0.03 * k, 0.83)] for k in range(5)], 0.008)
    cv.over('#f8d8e8', tents * 0.7)
    cv.glow(bell, '#ffd0e8', 0.02, 0.5)
    shp(cv, bell, '#f4c4dc', bv=0.03, gl=0.6, sh=0, ol=0.4, ow=0.005)
    cv.add('#ffffff', ell(0.37, 0.67, 0.035, 0.018) * 0.6)
    shp(cv, star(0.64, 0.845, 0.085, 5, 0.42), '#f0782a', bv=0.02, gl=0.4, sh=0.3, ol=0.5)
    cv.add('#ffffff', poly([(0.22, 0.61), (0.30, 0.61), (0.24, 0.90), (0.21, 0.90)]) * 0.18)
    return fin(cv, 'bronze')


@reg(splash=True)
def hz_capstone_beast():
    cv = Canvas(88118)
    if SPL:
        return _zsl_splash(cv)
    K.interior(cv, '#16301f', '#3a6a48')
    shp(cv, shield_mask(0.5, 0.20, 0.70, 0.74), agrad('#fbe08a', '#b07a1c', 55), bv=0.03, gl=0.6, sh=0.6, ol=0.7, grad=0)
    inner = shield_mask(0.5, 0.235, 0.62, 0.665)
    shp(cv, inner, rgrad(0.5, 0.45, 0.45, '#3f7a4a', '#16301f'), bv=0.015, depth=-0.8, gl=0.2, sh=0, ol=0.5, grad=0)
    X.book(cv, 0.5, 0.735, 0.30, cover='#a01e24', pages='#f6eed6')
    lion_sit(cv, 0.30, 0.62, 0.30, d=1, col='#f2c44a', mane='#b07a1c', sh=0.3)
    giraffe_full(cv, 0.66, 0.62, 0.34, d=-1, col='#f2c44a', patch='#a8741c')
    crown(cv, 0.5, 0.17, 0.20)
    return fin(cv, 'silver', 'silver')


def _zsl_splash(cv):
    sky2(cv, '#5a94d4', '#e2eef4', horizon=0.46, clouds=0.35)
    K.land(cv, '#78a854', 0.46)
    for (x, s) in ((-0.20, 0.20), (-0.05, 0.24), (0.14, 0.18), (0.62, 0.20), (0.98, 0.22), (1.18, 0.20)):
        K.tree(cv, x, 0.48, s, 'round', '#4f8a3c', '#5a4030')
    hx = 0.40
    shp(cv, rect(hx - 0.14, 0.30, hx + 0.14, 0.47), '#f2e8d0', bv=0.008, gl=0.2, sh=0.3)
    shp(cv, poly([(hx - 0.16, 0.305), (hx, 0.23), (hx + 0.16, 0.305)]), '#a8b0b8', bv=0.01, sh=0.2)
    det(cv, rects([(hx - 0.10 + 0.05 * k, 0.35, hx - 0.08 + 0.05 * k, 0.42) for k in range(5) if k != 2]), '#4a5a6a', ol=0.3)
    det(cv, union(rect(hx - 0.022, 0.37, hx + 0.022, 0.47), ell(hx, 0.37, 0.022, 0.02)), '#5a4030', ol=0.3)
    shp(cv, rect(hx - 0.02, 0.17, hx + 0.02, 0.25), '#f2e8d0', bv=0.006, sh=0.2)
    shp(cv, poly([(hx - 0.03, 0.175), (hx, 0.13), (hx + 0.03, 0.175)]), '#a8b0b8', bv=0.006, sh=0.1)
    pm = ribbon(cr([(XMIN, 0.70), (0.2, 0.62), (0.6, 0.60), (0.9, 0.64), (XMAX, 0.58)], 8, closed=False), 0.05, 0.05, soft=2)
    cv.over('#e2d4b0', pm * 0.9)
    cv.over('#e2d4b0', ribbon(cr([(0.55, 0.61), (0.62, 0.52), (0.58, 0.47)], 6, closed=False), 0.04, 0.015, soft=2) * 0.9)
    fx0 = XMIN + 0.02
    shp(cv, union(rects([(x - 0.004, 0.50, x + 0.004, 0.60) for x in np.arange(fx0, 0.10, 0.04)]), rects([(fx0, 0.52, 0.10, 0.528), (fx0, 0.56, 0.10, 0.568)])),
        '#8a6a44', bv=0.002, sh=0.2, ol=0.4)
    small_quad(cv, -0.16, 0.57, 0.07, 1, '#e8dcc4', 'llama')
    small_quad(cv, -0.03, 0.585, 0.065, -1, '#8a6a4a', 'llama')
    bx, by = 1.02, 0.64
    shp(cv, ell(bx, by, 0.17, 0.06), '#b8b0a0', bv=0.012, gl=0.2, sh=0.4)
    cv.over('#6a6458', ell(bx, by + 0.005, 0.15, 0.048))
    cv.mul(ell(bx, by + 0.005, 0.15, 0.048) * vmask(by + 0.05, by - 0.04), 0.4)
    shp(cv, rect(bx - 0.006, 0.36, bx + 0.006, by + 0.02), '#7a5a3a', bv=0.003, sh=0.3)
    for y in (0.40, 0.46, 0.52):
        shp(cv, rect(bx - 0.03, y, bx + 0.03, y + 0.008), '#7a5a3a', bv=0.002, sh=0.2)
    bear = union(ell(bx + 0.012, 0.47, 0.026, 0.045), ell(bx + 0.016, 0.42, 0.018, 0.018), lines([((bx + 0.02, 0.45), (bx - 0.004, 0.43)), ((bx + 0.02, 0.50), (bx - 0.004, 0.52))], 0.012))
    shp(cv, bear, '#5a3a24', bv=0.008, gl=0.2, sh=0.3, ol=0.5)
    shp(cv, union(rects([(bx - 0.17 + 0.034 * k, by - 0.06, bx - 0.166 + 0.034 * k, by - 0.01) for k in range(11)]), rect(bx - 0.17, by - 0.065, bx + 0.17, by - 0.058)),
        '#3a3a3a', bv=0.002, sh=0.1, ol=0.3)
    gents = [(0.06, '#2a2a3a', 'tall', '#1a1a20', None), (0.66, '#3a2a2a', 'tall', '#1a1a20', None), (0.76, '#d8a8b8', 'coif', '#f2e8d8', 0.0),
             (0.84, '#2a3a2a', 'tall', '#1a1a20', None), (0.22, '#a8c0d8', 'coif', '#f4ecd8', 0.0), (1.20, '#e6d8b0', 'coif', '#f4ecd8', 0.0)]
    for (x, c, hat, hc, rb) in gents:
        P(cv, x, 0.66, 0.20, 1 if x < 0.5 else -1, c, 'pale', hat=hat, hatc=hc, robe=rb, legc='#2a2a30')
    tx0, tx1, ty = 0.08, 0.56, 0.80
    P(cv, 0.16, 1.04, 0.44, 1, '#2a3048', 'pale', hat='curls', hairc='#6a4a2a', hand=(0.28, 0.78), hand2=(0.24, 0.80), collar='#f4f2ea')
    shp(cv, rect(tx0, ty, tx1, ty + 0.03), '#7a4e2a', bv=0.008, gl=0.3, sh=0.4)
    shp(cv, rect(tx0 + 0.02, ty + 0.03, tx1 - 0.02, 1.02), '#5a3a20', bv=0.008, gl=0.2, sh=0.3)
    shp(cv, poly([(0.22, ty - 0.004), (0.34, ty - 0.012), (0.36, ty + 0.012), (0.24, ty + 0.02)]), '#f4eedc', bv=0.004, sh=0.2)
    cv.mul(lines([[(0.25, ty + 0.0), (0.33, ty - 0.006)], [(0.255, ty + 0.008), (0.30, ty + 0.004)]], 0.002), 0.4)
    shp(cv, rect(0.47, 0.60, 0.478, ty), '#6a4a2a', bv=0.002, sh=0.2)
    shp(cv, rect(0.43, 0.595, 0.53, 0.605), '#6a4a2a', bv=0.002, sh=0.2)
    parrot(cv, 0.48, 0.535, 0.075, d=-1)
    return fin(cv, 'silver', 'silver')


@reg(splash=True)
def hz_tiergarten_schoenbrunn():
    cv = Canvas(88119)
    if SPL:
        return _schoenbrunn_splash(cv)
    sky2(cv, '#6a9ad0', '#e2ecf2', horizon=0.26, clouds=0.2)
    K.land(cv, '#6a9a4a', 0.24)
    for x in np.arange(-0.02, 1.04, 0.07):
        K.tree(cv, x, 0.31, 0.09, 'round', '#3e6a34', '#4a3a2a')
    menagerie_fan(cv, 0.5, 0.64, 0.47, 0.27, n=13, a0=0.1)
    pavilion8(cv, 0.5, 0.67, 0.24)
    return fin(cv, 'gold', 'gold')


def _schoenbrunn_splash(cv):
    sky2(cv, '#6a9ad0', '#eef2f2', horizon=0.20, clouds=0.25)
    K.land(cv, '#7aa452', 0.18)
    py0, py1 = 0.10, 0.20
    shp(cv, rect(-0.05, py0, 1.05, py1), '#f2c454', bv=0.006, gl=0.2, sh=0.25)
    shp(cv, rect(0.40, py0 - 0.03, 0.60, py1), '#f4ca5c', bv=0.006, gl=0.2, sh=0.25)
    shp(cv, rect(-0.06, py0 - 0.012, 1.06, py0 + 0.004), '#c87a5a', bv=0.003, sh=0.1)
    det(cv, rects([(x, py0 + 0.025, x + 0.008, py0 + 0.07) for x in np.arange(-0.03, 1.04, 0.022)]), '#e8e4d8', ol=0.2)
    par = rect(0.05, 0.20, 0.95, 0.28)
    cv.over('#5f9a3e', par)
    cv.over('#e2d6b0', union(rect(0.48, 0.20, 0.52, 0.28), rect(0.05, 0.235, 0.95, 0.245)) * par)
    for x in np.arange(-0.24, 1.26, 0.05):
        if abs(x - 0.5) > 0.47:
            K.tree(cv, x, 0.30, 0.08, 'round', '#3e6a34', '#4a3a2a')
    disc = menagerie_fan(cv, 0.5, 0.70, 0.86, 0.40, n=13, a0=0.12, wh=0.025)
    elephant(cv, 0.13, 0.86, 0.10, d=1)
    for (x, b) in ((0.28, 0.48), (0.33, 0.50)):
        deer(cv, x, b, 0.045, d=1, antlers=(x < 0.3), col='#a86a3a')
    for (x, b) in ((0.74, 0.47), (0.79, 0.48), (0.84, 0.50)):
        ostrich(cv, x, b, 0.07, d=-1)
    for (x, b, c) in ((0.95, 0.84, '#f2a0a8'), (0.99, 0.86, '#f6b0b4'), (1.03, 0.83, '#f2a0a8')):
        shp(cv, union(ell(x, b - 0.05, 0.02, 0.014), line([(x + 0.012, b - 0.055), (x + 0.02, b - 0.09)], 0.006), line([(x, b - 0.04), (x, b)], 0.004)), c, bv=0.004, sh=0.2, ol=0.4)
    small_quad(cv, -0.08, 0.66, 0.06, 1, '#c8a878', 'deer')
    pavilion8(cv, 0.5, 0.74, 0.28)
    cols = ('#e8a8c0', '#a8c8e8', '#f2e6b0', '#c8b0e0', '#b8e0c8')
    for i, x in enumerate((0.30, 0.36, 0.64, 0.70, 0.40, 0.60)):
        P(cv, x, 0.93 + 0.015 * (i % 2), 0.17, 1 if x < 0.5 else -1, cols[i % 5], 'pale', hat='wig', robe=0.0 if i % 2 == 0 else None, legc='#f2f0ea')
    return fin(cv, 'gold', 'gold')


@reg()
def hz_ethology_field_station():
    cv = Canvas(88120)
    sky2(cv, '#5a9ad8', '#e2f0f8', horizon=0.48, clouds=0.3)
    K.sea(cv, '#3a8ab8', 0.46, waves=0.4)
    dune = blob([(-0.1, 0.70), (0.20, 0.56), (0.50, 0.50), (0.80, 0.56), (1.1, 0.66), (1.1, 1.1), (-0.1, 1.1)], n=8)
    shp(cv, dune, vgrad('#f2e2b4', '#c8a870', 0.5, 1.0), bv=0.02, gl=0.1, sh=0.2, ol=0.3, grad=0)
    grass(cv, 0.0, 1.0, 0.56, 0.80, 50, 0.07, '#7a8a40', lean=0.5)
    hide = poly([(0.40, 0.58), (0.42, 0.36), (0.76, 0.33), (0.80, 0.56), (0.62, 0.62)])
    shp(cv, hide, '#6a7a44', bv=0.02, gl=0.2, sh=0.4)
    shp(cv, poly([(0.38, 0.37), (0.60, 0.26), (0.80, 0.33), (0.42, 0.40)]), '#5a6a3a', bv=0.012, gl=0.2, sh=0.3)
    det(cv, poly([(0.47, 0.44), (0.72, 0.42), (0.73, 0.47), (0.48, 0.49)]), '#1e2418', ol=0.4)
    cv.mul(lines([[(0.50, 0.50), (0.51, 0.59)], [(0.62, 0.50), (0.63, 0.60)]], 0.005) * hide, 0.4)
    for dx in (-0.036, 0.036):
        shp(cv, rrect(0.27 + dx - 0.032, 0.76, 0.27 + dx + 0.032, 0.90, 0.012), '#2a2c30', bv=0.012, gl=0.5, sh=0.4)
        shp(cv, ell(0.27 + dx, 0.76, 0.032, 0.012), '#5a7aa8', bv=0.006, gl=0.8, sh=0, ol=0.5)
    shp(cv, rect(0.26, 0.80, 0.28, 0.85), '#4a4c50', bv=0.004, sh=0)
    nb = poly([(0.52, 0.80), (0.82, 0.78), (0.86, 0.92), (0.54, 0.94)])
    shp(cv, nb, '#f4f0e2', bv=0.008, gl=0.2, sh=0.4)
    det(cv, line([(0.69, 0.79), (0.70, 0.93)], 0.006), '#8a8478')
    writing(cv, 0.56, 0.82, 0.66, 0.90, 4, '#4a5a7a', 0.004, 0.6)
    gull(cv, 0.24, 0.18, 0.18)
    gull(cv, 0.46, 0.10, 0.12, up=0.02)
    gull(cv, 0.80, 0.16, 0.15, up=-0.01)
    return fin(cv, 'steel')


@reg(splash=True)
def hz_gombe_stream_research_centre():
    cv = Canvas(88121)
    if SPL:
        return _gombe_splash(cv)
    cv.fill(vgrad('#2f5a2a', '#1a3418', 0.0, 0.85))
    n = noise(cv.rng, 6, 4)
    cv.over('#4f8a3a', np.clip((n - 0.5) * 3, 0, 1) * 0.7)
    n2 = noise(cv.rng, 12, 3)
    cv.over('#7ab04a', np.clip((n2 - 0.6) * 3, 0, 1) * 0.5)
    K.rays(cv, 0.2, -0.1, '#fff2c0', 8, 0.18, 1.2)
    K.land(cv, '#8a4a2a', 0.84, haze_col=None)
    mound = blob([(0.60, 0.94), (0.64, 0.62), (0.69, 0.32), (0.735, 0.15), (0.79, 0.22), (0.83, 0.50), (0.90, 0.80), (0.94, 0.94)], n=6)
    shp(cv, mound, '#b4562c', bv=0.04, gl=0.2, sh=0.5, ol=0.6)
    texture(cv, mound, 0.25, 22, 0.45)
    cv.mul(lines([[(0.70, 0.40), (0.72, 0.60), (0.70, 0.80)], [(0.80, 0.42), (0.82, 0.66)]], 0.008) * mound, 0.3)
    det(cv, ells([(0.72, 0.58, 0.016, 0.012), (0.78, 0.40, 0.012, 0.01)]), '#3a1a0e', ol=0.3)
    chimp(cv, 0.36, 0.90, 0.46, d=1, stem=(0.72, 0.58))
    return fin(cv, 'gold', 'gold')


def _gombe_splash(cv):
    sky2(cv, '#8ab8e0', '#f2eedc', horizon=0.42, clouds=0.25)
    K.hills(cv, 0.26, '#7a9a8a', amp=0.03)
    lake = band(0.28, 0.44)
    cv.over(vgrad('#6ab0d8', '#2a74b0', 0.28, 0.44), lake)
    wave_lines(cv, XMIN, XMAX, 0.30, 0.43, 40, '#e8f4fa', 0.0025, 0.4)
    K.hills(cv, 0.42, '#3f7a34', amp=0.05)
    for _ in range(int(10 * (XMAX - XMIN))):
        broad_tree(cv, randx(cv.rng), 0.50 + 0.06 * cv.rng.random(), 0.16 + 0.08 * cv.rng.random(), leaf='#3a7230', trunk='#4a3828', sh=0.2)
    K.land(cv, '#7a4a2a', 0.70, haze_col=None)
    for (x, s) in ((-0.18, 0.80), (1.15, 0.85), (0.32, 0.72)):
        shp(cv, poly([(x - 0.03, 0.80), (x - 0.02, 0.0), (x + 0.02, 0.0), (x + 0.03, 0.80)]), '#4a3a2a', bv=0.01, gl=0.15, sh=0.4)
    canopy = union(ell(-0.20, -0.02, 0.36, 0.16), ell(1.20, 0.0, 0.34, 0.15), ell(0.34, -0.06, 0.30, 0.10))
    shp(cv, canopy, '#2f6028', bv=0.04, gl=0.1, sh=0.4)
    texture(cv, canopy, 0.3, 20, 0.45)
    K.rays(cv, 0.6, -0.15, '#fff6d0', 10, 0.16, 1.4)
    mound = blob([(0.62, 0.92), (0.66, 0.66), (0.71, 0.44), (0.75, 0.30), (0.80, 0.36), (0.84, 0.60), (0.90, 0.92)], n=6)
    shp(cv, mound, '#b4562c', bv=0.03, gl=0.2, sh=0.5, ol=0.6)
    texture(cv, mound, 0.25, 30, 0.45)
    det(cv, ells([(0.70, 0.64, 0.01, 0.008), (0.79, 0.50, 0.008, 0.007)]), '#3a1a0e', ol=0.3)
    chimp(cv, 0.47, 0.92, 0.30, d=1, stem=(0.70, 0.64))
    chimp(cv, 0.98, 0.90, 0.24, d=-1, stem=None)
    shp(cv, union(ell(0.93, 0.80, 0.03, 0.035), ell(0.915, 0.765, 0.022, 0.022)), '#2a1f18', bv=0.01, gl=0.2, sh=0.2)
    shp(cv, ell(0.905, 0.77, 0.012, 0.014), '#c8a080', bv=0.004, sh=0)
    o = P(cv, 0.06, 1.06, 0.42, 1, '#b8a878', 'pale', hat='pony', hairc='#c8a060', hand=(0.17, 0.80), hand2=(0.14, 0.82), legc='#8a7a54')
    shp(cv, poly([(0.13, 0.78), (0.20, 0.775), (0.205, 0.83), (0.135, 0.835)]), '#f2ecd8', bv=0.004, gl=0.2, sh=0.3)
    for k in range(9):
        x = XMIN + 0.04 + 0.08 * k
        fern = Z()
        for j in range(5):
            a = math.radians(-160 + 35 * j)
            fern = union(fern, tube([(x, 1.02), (x + 0.07 * math.cos(a) * 0.6, 0.98 - 0.04), (x + 0.1 * math.cos(a), 1.0 + 0.1 * math.sin(a))], 0.022, 0.006))
        shp(cv, fern, '#3f8a34', bv=0.006, gl=0.2, sh=0.2, ol=0.4)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_reintroduction_centre():
    cv = Canvas(88122)
    sky2(cv, '#6a9ad0', '#e6eef2', horizon=0.50, clouds=0.3)
    K.mountains(cv, 0.52, '#7a8aa0', n=4, height=0.22, snow=True)
    K.land(cv, '#7aa050', 0.52)
    grass(cv, -0.05, 1.05, 0.56, 0.80, 60, 0.05, '#5a8a38')
    wood = '#8a6440'
    shp(cv, rects([(0.04, 0.40, 0.07, 0.82), (0.30, 0.40, 0.33, 0.82)]), wood, bv=0.008, gl=0.2, sh=0.4)
    shp(cv, rects([(0.04, 0.42, 0.33, 0.45), (0.04, 0.60, 0.07, 0.63)]), wood, bv=0.006, sh=0.3)
    gate = poly([(0.33, 0.47), (0.50, 0.53), (0.50, 0.86), (0.33, 0.80)])
    slats = union(lines([[(0.34, 0.50 + 0.1 * k), (0.49, 0.555 + 0.1 * k)] for k in range(3)], 0.022),
                  lines([[(0.345, 0.48), (0.345, 0.80)], [(0.49, 0.53), (0.49, 0.86)], [(0.35, 0.50), (0.48, 0.84)]], 0.018))
    shp(cv, slats * gate, '#a07a4c', bv=0.006, gl=0.25, sh=0.4)
    wolf_side(cv, 0.665, 0.86, 0.24, d=1, step=True)
    grass(cv, 0.40, 1.0, 0.82, 0.95, 50, 0.06, '#4a7a2c')
    return fin(cv, 'steel')


@reg()
def hz_faunal_translocation_station():
    cv = Canvas(88123)
    K.surface(cv, 'mars', horizon=0.66)
    cx, base, rx, ry = 0.5, 0.86, 0.45, 0.66
    dm = ell(cx, base, rx, ry) * band(-1, base)
    cv.over('#2a3a48', dm * 0.55)
    shp(cv, rect(0.08, 0.80, 0.92, 0.87), '#8a9098', bv=0.008, sh=0.2)
    pens = [(0.12, 0.37), (0.385, 0.615), (0.63, 0.88)]
    for (a, b) in pens:
        shp(cv, rect(a, 0.56, b, 0.81), '#c8e0ea', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
        cv.over('#e8f4f8', rect(a + 0.01, 0.57, b - 0.01, 0.80) * 0.35)
        cv.over('#8a6a48', rect(a + 0.01, 0.76, b - 0.01, 0.80))
    deer(cv, 0.245, 0.785, 0.10, d=1, antlers=False, col='#b07a48')
    shp(cv, rect(0.43, 0.64, 0.57, 0.775), '#f2ece0', bv=0.008, gl=0.3, sh=0.3)
    cv.mul(lines([[(0.43, 0.685), (0.57, 0.685)], [(0.43, 0.73), (0.57, 0.73)]], 0.005), 0.4)
    shp(cv, rect(0.42, 0.625, 0.58, 0.645), '#d8ccb8', bv=0.004, sh=0.2)
    for (x, y) in ((0.47, 0.60), (0.55, 0.59)):
        bee(cv, x, y, 0.035, 0, d=1)
    shp(cv, rect(0.66, 0.70, 0.85, 0.775), '#5a3a22', bv=0.008, gl=0.2, sh=0.3)
    worms = lines([[(0.68 + 0.05 * k, 0.725 + 0.01 * (k % 2)), (0.70 + 0.05 * k, 0.715), (0.72 + 0.05 * k, 0.735)] for k in range(3)], 0.012)
    shp(cv, worms, '#e89a9a', bv=0.004, gl=0.4, sh=0.1, ol=0.4)
    cv.add('#ffffff', dm * vmask(0.86, 0.20) * 0.10)
    gm = Z()
    for k in (0.36, 0.72):
        gm = union(gm, arc(cx, base, rx * k, ry, 180, 360, mw(0.006, 0.003)))
    gm = union(gm, arc(cx, base, rx, ry * 0.55, 180, 360, mw(0.006, 0.003)))
    cv.add('#ffffff', gm * dm * 0.3)
    cv.add('#ffffff', ell(cx - rx * 0.45, base - ry * 0.62, rx * 0.22, ry * 0.12, soft=4.0) * dm * 0.4)
    edge_m = sub(ell(cx, base, rx + 0.01, ry + 0.01), ell(cx, base, rx - 0.005, ry - 0.005)) * band(-1, base)
    shp(cv, edge_m, '#d8e8f0', bv=0.004, gl=0.6, sh=0.2, ol=0.45)
    shp(cv, rect(0.02, 0.86, 0.98, 0.90), '#9aa4b0', bv=0.01, gl=0.3, sh=0.3)
    return fin(cv, 'copper')


@reg()
def hz_martian_grazing_range():
    cv = Canvas(88124)
    K.surface(cv, 'mars', horizon=0.44)
    rimm = K.hills(cv, 0.38, '#a8482a', amp=0.05, seed_scale=2)
    cv.add('#ffc8a0', edge(rimm, 0.006) * 0.4)
    K.hills(cv, 0.50, '#8a5a3a', amp=0.03)
    slope = blob([(-0.2, 0.62), (0.3, 0.55), (0.7, 0.56), (1.2, 0.64), (1.2, 1.2), (-0.2, 1.2)], n=6)
    shp(cv, slope, vgrad('#8ac060', '#4a8030', 0.55, 1.0), bv=0.02, gl=0.1, sh=0.3, ol=0.3, grad=0)
    grass(cv, -0.05, 1.05, 0.60, 0.98, 60, 0.035, '#3a6a24')
    small_quad(cv, 0.48, 0.70, 0.10, 1, '#b08858', 'horse', head_down=True)
    small_quad(cv, 0.84, 0.69, 0.09, -1, '#7a5a3a', 'horse', head_down=True)
    muskox(cv, 0.24, 0.82, 0.17, d=1, graze=True)
    muskox(cv, 0.66, 0.88, 0.19, d=-1, graze=True)
    return fin(cv, 'copper')


# ==================================================================================== CG  the Grove
def tholos(cv, cx, base, w, col='#f4f0e6', domec='#dcd6c8', n=6):
    """Small round classical temple: steps, a ring of columns, entablature and a shallow dome; w = width."""
    shp(cv, rect(cx - w * 0.62, base - w * 0.07, cx + w * 0.62, base), darken(col, 0.12), bv=w * 0.03, gl=0.2, sh=0.4)
    shp(cv, rect(cx - w * 0.56, base - w * 0.13, cx + w * 0.56, base - w * 0.065), darken(col, 0.05), bv=w * 0.03, gl=0.2, sh=0.25)
    top = base - w * 0.13 - w * 0.62
    shp(cv, rect(cx - w * 0.40, top, cx + w * 0.40, base - w * 0.13), darken(col, 0.45), bv=w * 0.02, gl=0.1, sh=0.1)
    K.columns(cv, cx - w * 0.52, cx + w * 0.52, top, base - w * 0.13, n=n, col=col, w=w * 0.09)
    shp(cv, rect(cx - w * 0.56, top - w * 0.09, cx + w * 0.56, top + 0.004), lighten(col, 0.05), bv=w * 0.03, gl=0.25, sh=0.3)
    K.dome(cv, cx, top - w * 0.085, w * 0.50, w * 0.34, domec, finial=None, gloss=0.35)


def laurel_branch(cv, cx, cy, r, a0, a1, n=9, col='#5a9a3a', ry=None):
    """Leaves along an arc (angles in degrees clockwise from +x), pairs of leaves pointing along the arc."""
    ry = ry or r
    m = arc(cx, cy, r, ry, a0, a1, mw(0.012, 0.006))
    for k in range(n):
        t = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        x, y = cx + r * math.cos(t), cy + ry * math.sin(t)
        tang = math.degrees(math.atan2(ry * math.cos(t), -r * math.sin(t))) * (1 if a1 > a0 else -1)
        for sgn in (-1, 1):
            ox, oy = x + sgn * 0.022 * math.cos(t), y + sgn * 0.022 * math.sin(t)
            m = union(m, rot(ell(ox, oy, 0.034, 0.014), -(tang + sgn * 25), ox, oy))
    shp(cv, m, col, bv=0.006, gl=0.4, sh=0.35, ol=0.55)
    return m


def flower_bank(cv, x0, x1, y0, y1, cols, rng, n=60, r=(0.008, 0.016), leaf='#3f7a34'):
    cv.over(leaf, rect(x0, y0, x1, y1) * 0.9)
    es = {}
    for _ in range(n):
        c = cols[int(rng.integers(0, len(cols)))]
        rr_ = r[0] + (r[1] - r[0]) * rng.random()
        es.setdefault(c, []).append((x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), rr_, rr_ * 0.9))
    for c, lst in es.items():
        shp(cv, ells(lst), c, bv=0.004, gl=0.4, sh=0.2, ol=0.35, ow=0.004)


@reg()
def hz_tech_paradise_gardens():
    cv = Canvas(88201)
    parch(cv, '#c8a060', '#fff4d0', 0.3)
    shp(cv, rrect(0.10, 0.10, 0.90, 0.90, 0.02), '#e8cc94', bv=0.03, gl=0.3, sh=0.6, ol=0.7)
    shp(cv, rect(0.15, 0.15, 0.85, 0.85), '#dcc490', bv=0.01, depth=-0.8, gl=0.1, sh=0, ol=0.5)
    quads = [(0.18, 0.18, 0.455, 0.455), (0.545, 0.18, 0.82, 0.455), (0.18, 0.545, 0.455, 0.82), (0.545, 0.545, 0.82, 0.82)]
    trees = []
    for (a, b, c, d) in quads:
        shp(cv, rect(a, b, c, d), '#4f9a3a', bv=0.02, gl=0.15, sh=0.3)
        for (u, v) in ((0.3, 0.3), (0.7, 0.3), (0.3, 0.7), (0.7, 0.7)):
            trees.append((a + (c - a) * u, b + (d - b) * v, 0.04, 0.04))
    shp(cv, ells(trees), '#2a6a2a', bv=0.02, gl=0.3, sh=0.5)
    ch = union(rect(0.478, 0.15, 0.522, 0.85), rect(0.15, 0.478, 0.85, 0.522))
    shp(cv, ch, '#3ab4bc', bv=0.008, depth=-1.0, gl=0.6, sh=0, ol=0.5)
    shp(cv, regpoly(0.5, 0.5, 0.08, 8, math.pi / 8), '#f4ead0', bv=0.012, gl=0.3, sh=0.4)
    shp(cv, regpoly(0.5, 0.5, 0.058, 8, math.pi / 8), '#4ac4cc', bv=0.008, depth=-1.0, gl=0.7, sh=0)
    cv.add('#ffffff', ell(0.5, 0.5, 0.018) * 0.9)
    cv.add('#ffffff', union(*[ell(0.5 + 0.035 * math.cos(a), 0.5 + 0.035 * math.sin(a), 0.006) for a in np.linspace(0, 6.28, 9)[:-1]]) * 0.7)
    return fin(cv, 'azure')


@reg()
def hz_tech_glasshouses():
    cv = Canvas(88202)
    parch(cv, '#3e6e60', '#e0fff0', 0.3)
    shp(cv, rect(0.07, 0.76, 0.93, 0.88), '#b0563c', bv=0.012, gl=0.2, sh=0.5)
    bricks(cv, rect(0.07, 0.76, 0.93, 0.88), 0.07, 0.93, 0.76, 0.88, 0.06, 0.03, '#5a2418', 0.35)
    house = union(rect(0.10, 0.50, 0.90, 0.765), ell(0.5, 0.505, 0.40, 0.27) * band(-1, 0.51))
    cv.over(vgrad('#2a5a48', '#1a3a30', 0.24, 0.76), house)
    shp(cv, line([(0.64, 0.765), (0.62, 0.50)], 0.04), '#8a6a44', bv=0.01, sh=0.2)
    fan = Z()
    for a in range(-175, 15, 15):
        r = math.radians(a)
        fan = union(fan, tube([(0.62, 0.50), (0.62 + 0.16 * math.cos(r), 0.48 + 0.12 * math.sin(r)), (0.62 + 0.30 * math.cos(r), 0.50 + 0.24 * math.sin(r))], 0.05, 0.014))
    shp(cv, fan * house, '#58b84a', bv=0.008, gl=0.45, sh=0.3, ol=0.5)
    fern = Z()
    for a in range(-160, -10, 25):
        r = math.radians(a)
        fern = union(fern, tube([(0.26, 0.765), (0.26 + 0.07 * math.cos(r), 0.70 + 0.06 * math.sin(r)), (0.26 + 0.12 * math.cos(r), 0.72 + 0.10 * math.sin(r))], 0.03, 0.01))
    shp(cv, fern * house, '#6ac050', bv=0.006, gl=0.4, sh=0.2, ol=0.45)
    cv.over('#d2f0f6', house * 0.40)
    for (x0, x1) in ((0.16, 0.24), (0.34, 0.38)):
        cv.add('#ffffff', poly([(x0, 0.76), (x0 + 0.10, 0.26), (x1 + 0.10, 0.26), (x1, 0.76)], soft=2) * house * 0.25)
    xs = np.linspace(0.10, 0.90, 9)
    ribs = union(rects([(x - 0.006, 0.20, x + 0.006, 0.765) for x in xs]), rect(0.10, 0.495, 0.90, 0.512), rect(0.10, 0.62, 0.90, 0.632))
    ribs = union(ribs * house, edge(house, 0.012))
    shp(cv, ribs, '#f6f6f2', bv=0.004, gl=0.5, sh=0.25, ol=0.5)
    shp(cv, union(rect(0.488, 0.19, 0.512, 0.24), ell(0.5, 0.18, 0.02, 0.02)), '#f6f6f2', bv=0.006, gl=0.6, sh=0.2)
    return fin(cv, 'azure')


@reg()
def hz_tech_landscape_gardens():
    cv = Canvas(88203)
    parch(cv, '#6a8a6a', '#f6fff0', 0.25)
    cv.over('#c8e0ea', vmask(0.62, 0.1) * 0.5)
    hill = blob([(-0.1, 0.72), (0.20, 0.58), (0.50, 0.50), (0.78, 0.52), (1.1, 0.64), (1.1, 1.1), (-0.1, 1.1)], n=8)
    shp(cv, hill, vgrad('#7ab450', '#3f7a2c', 0.5, 0.9), bv=0.02, gl=0.1, sh=0.3, ol=0.4, grad=0)
    lake = ribbon(cr([(-0.08, 0.90), (0.30, 0.80), (0.62, 0.86), (1.08, 0.76)], 8, closed=False), 0.10, 0.16, soft=1.0)
    cv.over(vgrad('#cbe6f2', '#3a86c0', 0.74, 0.95), lake)
    wave_lines(cv, 0.0, 1.0, 0.78, 0.92, 14, '#ffffff', 0.006, 0.4)
    clump = ells([(0.20, 0.50, 0.12, 0.10), (0.30, 0.46, 0.10, 0.12), (0.12, 0.56, 0.09, 0.07), (0.34, 0.56, 0.09, 0.07)])
    shp(cv, clump, '#25432c', bv=0.04, gl=0.12, sh=0.4, ol=0.55)
    texture(cv, clump, 0.25, 26, 0.5)
    tholos(cv, 0.62, 0.55, 0.30)
    cv.over('#f4f0e6', ell(0.62, 0.84, 0.10, 0.02, soft=3) * lake * 0.35)
    return fin(cv, 'azure')


@reg()
def hz_tech_silviculture():
    cv = Canvas(88204)
    parch(cv, '#4a6a3a', '#e8f8d0', 0.3)
    shp(cv, ell(0.52, 0.86, 0.44, 0.07), '#6a5034', bv=0.02, gl=0.1, sh=0.3, ol=0.4)
    cv.over('#5a8a3a', ell(0.52, 0.85, 0.42, 0.055) * noise(cv.rng, 30, 2) * 0.8)
    body = union(rect(0.16, 0.56, 0.60, 0.84), ell(0.38, 0.84, 0.22, 0.05), poly([(0.12, 0.86), (0.18, 0.70), (0.18, 0.86)]), poly([(0.64, 0.86), (0.58, 0.70), (0.58, 0.86)]))
    shp(cv, body, '#6a4628', bv=0.03, gl=0.2, sh=0.5, ol=0.65)
    cv.mul(lines([[(x, 0.60), (x + 0.005, 0.84)] for x in np.arange(0.19, 0.60, 0.035)], 0.007) * body, 0.4)
    topm = ell(0.38, 0.56, 0.22, 0.08)
    shp(cv, topm, '#e6c48a', bv=0.012, gl=0.3, sh=0, ol=0.6)
    rings = union(*[ring(0.38, 0.56, 0.22 * k, 0.08 * k, 0.006) for k in (0.25, 0.45, 0.65, 0.84)])
    cv.mul(rings * topm, 0.35)
    shp(cv, line([(0.22, 0.555), (0.50, 0.50)], 0.028), '#9a6a3c', bv=0.008, gl=0.4, sh=0.4)
    hm = rr(0.53, 0.495, 0.055, 0.12, -78, 0.01)
    shp(cv, hm, '#a8b0bc', bv=0.012, gl=0.7, sh=0.4, ol=0.6)
    shp(cv, rr(0.585, 0.485, 0.022, 0.06, -78, 0.004), '#7a828c', bv=0.006, gl=0.5, sh=0.1)
    spruce(cv, 0.78, 0.87, 0.44, 0.24, '#3f8a3a', tiers=4, sh=0.35)
    return fin(cv, 'azure')


@reg()
def hz_tech_public_parks():
    cv = Canvas(88205)
    field(cv, '#a4cce8', '#e8f0d8', '#ffffff', 0.25)
    K.land(cv, '#78a850', 0.60, haze_col='#dcecd0', haze=0.3)
    pm = ribbon(cr([(0.02, 1.02), (0.30, 0.82), (0.60, 0.70), (1.05, 0.64)], 8, closed=False), 0.18, 0.05, soft=1.0)
    cv.over('#e2d4ae', pm)
    texture(cv, pm, 0.15, 60, 0.45)
    broad_tree(cv, 0.40, 0.66, 0.62, leaf='#3f8a34', k=1.18)
    lp = union(rect(0.807, 0.28, 0.833, 0.84), poly([(0.795, 0.84), (0.845, 0.84), (0.835, 0.80), (0.805, 0.80)]))
    shp(cv, lp, '#1e1e22', bv=0.006, gl=0.5, sh=0.4)
    shp(cv, poly([(0.79, 0.22), (0.85, 0.22), (0.84, 0.28), (0.80, 0.28)]), '#2a2a2e', bv=0.006, gl=0.5, sh=0.3)
    cv.glow(ell(0.82, 0.25, 0.03), '#ffe8a0', 0.03, 0.5)
    shp(cv, rect(0.80, 0.225, 0.84, 0.275), '#ffe8a0', bv=0.004, gl=0.6, sh=0)
    shp(cv, poly([(0.78, 0.225), (0.82, 0.19), (0.86, 0.225)]), '#2a2a2e', bv=0.006, gl=0.5, sh=0.2)
    iron = '#1e1e22'
    shp(cv, rects([(0.27, 0.62, 0.30, 0.88), (0.70, 0.62, 0.73, 0.88)]), iron, bv=0.005, gl=0.5, sh=0.45)
    slat = '#3f8a4a'
    shp(cv, rects([(0.25, 0.62, 0.75, 0.655), (0.25, 0.67, 0.75, 0.705)]), slat, bv=0.008, gl=0.4, sh=0.35)
    shp(cv, poly([(0.23, 0.745), (0.77, 0.745), (0.79, 0.79), (0.21, 0.79)]), slat, bv=0.008, gl=0.4, sh=0.4)
    cv.mul(lines([[(0.22, 0.767), (0.78, 0.767)]], 0.004), 0.4)
    shp(cv, union(arc(0.26, 0.74, 0.04, 0.05, 180, 300, 0.014), arc(0.74, 0.74, 0.04, 0.05, 240, 360, 0.014)), iron, bv=0.004, gl=0.5, sh=0.3)
    return fin(cv, 'azure')


@reg()
def hz_tech_gene_banks():
    cv = Canvas(88206)
    K.interior(cv, '#10263c', '#3a6a8e')
    top = poly([(0.12, 0.62), (0.88, 0.62), (0.80, 0.54), (0.20, 0.54)])
    shp(cv, rect(0.12, 0.62, 0.88, 0.86), agrad('#c8d4e0', '#5a6a7c', 30), bv=0.015, gl=0.5, sh=0.6, ol=0.65, grad=0)
    shp(cv, top, '#dce6ee', bv=0.01, gl=0.4, sh=0, ol=0.55)
    det(cv, ells([(0.30, 0.58, 0.05, 0.02), (0.70, 0.58, 0.05, 0.02)]), '#1a2a3a', ol=0.4)
    for x in (0.30, 0.70):
        tb = rrect(x - 0.045, 0.40, x + 0.045, 0.59, 0.04)
        shp(cv, tb, '#cfe2ee', bv=0.012, gl=0.5, sh=0.3, ol=0.55)
        cv.over('#b8864a', tb * band(0.47, 0.6) * 0.85)
        shp(cv, rect(x - 0.05, 0.37, x + 0.05, 0.41), '#e8eef4', bv=0.006, gl=0.5, sh=0.2)
    tube_m = rrect(0.405, 0.15, 0.595, 0.62, 0.095)
    shp(cv, tube_m, '#d8eaf4', bv=0.02, gl=0.6, sh=0.5, ol=0.7)
    seeds = []
    for _ in range(int(mw(60, 160))):
        x, y = 0.41 + 0.18 * cv.rng.random(), 0.25 + 0.37 * cv.rng.random()
        seeds.append((x, y, 0.017, 0.011))
    sm = ells(seeds) * ndi.minimum_filter(tube_m, size=5)
    shp(cv, sm, '#b07a3a', bv=0.006, gl=0.4, sh=0.1, ol=0.45, ow=0.004)
    cv.add('#ffffff', rect(0.425, 0.18, 0.445, 0.58, soft=2) * 0.45)
    shp(cv, rect(0.39, 0.10, 0.61, 0.17), '#e8f0f6', bv=0.01, gl=0.6, sh=0.3)
    shp(cv, rect(0.39, 0.16, 0.61, 0.18), '#3a7ab8', bv=0.004, gl=0.5, sh=0.1)
    fr = noise(cv.rng, 40, 2)
    cv.over('#ffffff', union(rect(0.12, 0.62, 0.88, 0.68), top) * np.clip((fr - 0.45) * 3, 0, 1) * 0.7)
    for x0 in (0.18, 0.46, 0.80):
        pts = [(x0 + 0.03 * math.sin(t * 7), 0.54 - t * 0.40) for t in np.linspace(0, 1, 16)]
        cv.over('#e8f4fc', blur(ribbon(pts, 0.03, 0.08, 2.0), 0.012) * 0.45)
    glint(cv, 0.47, 0.20, 0.04, '#ffffff', 0.8)
    return fin(cv, 'azure')


@reg()
def hz_tech_ecopoiesis():
    cv = Canvas(88207)
    K.surface(cv, 'mars', horizon=0.56)
    cx, base, rx, ry = 0.5, 0.86, 0.40, 0.46
    dm = ell(cx, base, rx, ry) * band(-1, base)
    cv.mul(blur(shift(dm, 0.03, 0.02), 0.02), 0.35)
    moss = union(ell(0.50, 0.82, 0.26, 0.06), ell(0.40, 0.79, 0.09, 0.05), ell(0.58, 0.78, 0.11, 0.06), ell(0.48, 0.76, 0.07, 0.04))
    shp(cv, moss, '#5aa040', bv=0.02, gl=0.2, sh=0.3, ol=0.5)
    texture(cv, moss, 0.3, 40, 0.45)
    cv.add('#c8f0a0', moss * np.clip((noise(cv.rng, 50, 2) - 0.6) * 4, 0, 1) * 0.6)
    cv.over('#cfe6f0', dm * 0.18)
    cv.add('#ffffff', ell(cx - rx * 0.42, base - ry * 0.62, rx * 0.20, ry * 0.12, soft=3.0) * dm * 0.6)
    cv.add('#ffffff', arc(cx, base, rx * 0.86, ry * 0.86, 200, 250, 0.012) * 0.4)
    edge_glow(cv, dm, '#e8f6ff', 0.012, 0.7)
    shp(cv, rect(cx - rx - 0.02, base - 0.012, cx + rx + 0.02, base + 0.03), '#9aa4b0', bv=0.012, gl=0.5, sh=0.4)
    return fin(cv, 'azure')


@reg()
def hz_chahar_bagh():
    cv = Canvas(88211)
    sky2(cv, '#5a96d0', '#f2e6c8', horizon=0.30, clouds=0.2)
    shp(cv, rect(XMIN, 0.22, XMAX, 0.36), '#e2c48a', bv=0.008, gl=0.2, sh=0.3)
    shp(cv, rect(XMIN, 0.21, XMAX, 0.235), '#f0d8a4', bv=0.004, sh=0.15)
    cypress(cv, 0.28, 0.37, 0.32, 0.085)
    cypress(cv, 0.72, 0.37, 0.32, 0.085)

    def Pm(u, v):
        y = 0.36 + 0.64 * v
        half = 0.42 + 0.40 * v
        return (0.5 + (u - 0.5) * 2 * half, y)
    q = lambda u0, u1, v0, v1: poly([Pm(u0, v0), Pm(u1, v0), Pm(u1, v1), Pm(u0, v1)])
    cv.over('#dcc492', q(0.0, 1.0, 0.0, 1.0))
    for (u0, u1, v0, v1) in ((0.05, 0.44, 0.06, 0.40), (0.56, 0.95, 0.06, 0.40), (0.05, 0.44, 0.60, 1.05), (0.56, 0.95, 0.60, 1.05)):
        bm = q(u0, u1, v0, v1)
        shp(cv, bm, '#4f9a3a', bv=0.012, gl=0.15, sh=0.25)
        fl = []
        for _ in range(14):
            x, y = Pm(u0 + (u1 - u0) * cv.rng.random(), v0 + (v1 - v0) * cv.rng.random())
            fl.append((x, y, 0.012, 0.009))
        cv.over('#f2c8d8', ells(fl) * bm * 0.9)
    shp(cv, union(q(0.475, 0.525, 0.0, 1.05), q(0.0, 1.0, 0.475, 0.525)), '#3ab4bc', bv=0.006, depth=-1.0, gl=0.6, sh=0, ol=0.45)
    pool = q(0.38, 0.62, 0.40, 0.60)
    shp(cv, pool, '#f2e6c8', bv=0.01, gl=0.3, sh=0.3)
    shp(cv, q(0.40, 0.60, 0.42, 0.58), '#3ac0c8', bv=0.008, depth=-1.0, gl=0.7, sh=0)
    cv.add('#ffffff', ell(0.5, 0.676, 0.05, 0.012) * 0.5)
    return fin(cv, 'bronze')


def persian_pavilion(cv, cx, base, w, h, ncol=6, roof='#d8c8a8'):
    """Columned pavilion of pale stone with black stone column bases (Pasargadae)."""
    shp(cv, rect(cx - w * 0.55, base - h * 0.06, cx + w * 0.55, base), '#c8b894', bv=w * 0.02, gl=0.2, sh=0.4)
    cv.over('#2a2420', rect(cx - w * 0.48, base - h * 0.92, cx + w * 0.48, base - h * 0.06))
    xs = np.linspace(cx - w * 0.44, cx + w * 0.44, ncol)
    cw = w * 0.035
    shp(cv, rects([(x - cw, base - h * 0.86, x + cw, base - h * 0.14) for x in xs]), '#f2ecdc', bv=cw * 0.8, gl=0.3, sh=0.3)
    shp(cv, rects([(x - cw * 1.9, base - h * 0.17, x + cw * 1.9, base - h * 0.06) for x in xs]), '#1e1a18', bv=cw * 0.6, gl=0.5, sh=0.2)
    shp(cv, rects([(x - cw * 1.6, base - h * 0.90, x + cw * 1.6, base - h * 0.84) for x in xs]), '#e6dcc4', bv=cw * 0.5, gl=0.3, sh=0.1)
    shp(cv, rect(cx - w * 0.52, base - h, cx + w * 0.52, base - h * 0.88), roof, bv=w * 0.02, gl=0.25, sh=0.3)
    shp(cv, rect(cx - w * 0.54, base - h * 1.06, cx + w * 0.54, base - h * 0.98), darken(roof, 0.15), bv=w * 0.015, sh=0.2)


@reg(splash=True)
def hz_gardens_of_pasargadae():
    cv = Canvas(88212)
    if SPL:
        return _pasargadae_splash(cv)
    sky2(cv, '#4a5aa0', '#f8c888', horizon=0.48, clouds=0.15)
    cv.add('#ffd890', rmask(0.78, 0.44, 0.5) ** 2 * 0.5)
    K.hills(cv, 0.42, '#c8a070', amp=0.03)
    K.land(cv, '#6a9a48', 0.48, haze_col='#f2d0a0', haze=0.35)
    persian_pavilion(cv, 0.5, 0.50, 0.42, 0.20)
    for i in range(5):
        t = i / 4.0
        for sg in (-1, 1):
            cypress(cv, 0.5 + sg * (0.13 + 0.30 * t), 0.50 + 0.44 * t, 0.10 + 0.32 * t, 0.035 + 0.075 * t, '#1e3a24', sh=0.3)
    ch_out = poly([(0.485, 0.50), (0.515, 0.50), (0.60, 1.02), (0.40, 1.02)])
    shp(cv, ch_out, '#d8c8a4', bv=0.008, gl=0.2, sh=0.2)
    water = poly([(0.492, 0.50), (0.508, 0.50), (0.565, 1.02), (0.435, 1.02)])
    cv.over(vgrad('#f6d098', '#4a6ab0', 0.5, 1.0), water)
    for (v, s) in ((0.64, 0.035), (0.80, 0.05)):
        hw = 0.015 + 0.08 * (v - 0.5) / 0.5
        bm = rect(0.5 - hw - s, v - s * 0.5, 0.5 + hw + s, v + s * 0.5)
        shp(cv, bm, '#d8c8a4', bv=0.006, sh=0.2)
        cv.over(vgrad('#f6d098', '#4a6ab0', v - s, v + s), rect(0.5 - hw - s * 0.7, v - s * 0.32, 0.5 + hw + s * 0.7, v + s * 0.32))
    cv.add('#fff0c0', water * vmask(1.0, 0.5) * 0.25)
    return fin(cv, 'gold', 'gold')


def pomegranate(cv, x, base, s):
    shp(cv, rect(x - s * 0.04, base - s * 0.45, x + s * 0.04, base), '#5a4030', bv=s * 0.02, sh=0.2)
    cm = ells([(x, base - s * 0.62, s * 0.30, s * 0.24), (x - s * 0.18, base - s * 0.52, s * 0.18, s * 0.14), (x + s * 0.18, base - s * 0.52, s * 0.18, s * 0.14)])
    shp(cv, cm, '#3e7a34', bv=s * 0.08, gl=0.2, sh=0.25, ol=0.5)
    fr = [(x + (cv.rng.random() - 0.5) * s * 0.5, base - s * (0.45 + 0.3 * cv.rng.random()), s * 0.045, s * 0.045) for _ in range(5)]
    shp(cv, ells(fr) * cm, '#d8302a', bv=s * 0.02, gl=0.5, sh=0, ol=0.4, ow=0.004)


def _pasargadae_splash(cv):
    sky2(cv, '#3a4a8a', '#f6c080', horizon=0.42, clouds=0.2)
    cv.add('#ffd890', rmask(1.05, 0.38, 0.5) ** 2 * 0.6)
    K.hills(cv, 0.30, '#c89a68', amp=0.05)
    K.hills(cv, 0.38, '#b88a58', amp=0.03)
    K.land(cv, '#6a9a48', 0.44, haze_col='#f2d0a0', haze=0.3)
    shp(cv, rect(XMIN, 0.40, XMAX, 0.45), '#c8946a', bv=0.006, gl=0.15, sh=0.3)
    bricks(cv, rect(XMIN, 0.40, XMAX, 0.45), XMIN, XMAX, 0.40, 0.45, 0.03, 0.0125, '#7a4a2a', 0.3)
    persian_pavilion(cv, 0.5, 0.48, 0.36, 0.17)
    hc = poly([(XMIN, 0.645), (XMAX, 0.645), (XMAX, 0.675), (XMIN, 0.675)])
    shp(cv, hc, '#d8c8a4', bv=0.004, sh=0.15)
    cv.over(vgrad('#f6d098', '#5a7ab8', 0.645, 0.675), rect(XMIN, 0.652, XMAX, 0.668))
    for i in range(6):
        t = i / 5.0
        for sg in (-1, 1):
            x = 0.5 + sg * (0.10 + 0.40 * t)
            b = 0.48 + 0.42 * t
            if i % 2:
                pomegranate(cv, x + sg * 0.06, b - 0.01, 0.08 + 0.12 * t)
            cypress(cv, x, b, 0.10 + 0.28 * t, 0.03 + 0.07 * t, '#1e3a24', sh=0.3)
        for sg in (-1, 1):
            xo = 0.5 + sg * (0.75 + 0.1 * t)
            cypress(cv, xo, 0.47 + 0.08 * t, 0.08 + 0.05 * t, 0.03 + 0.01 * t, '#24442a', sh=0.2)
    shp(cv, poly([(0.488, 0.48), (0.512, 0.48), (0.585, 1.02), (0.415, 1.02)]), '#d8c8a4', bv=0.006, gl=0.2, sh=0.2)
    cv.over(vgrad('#f6d098', '#4a6ab0', 0.48, 1.0), poly([(0.494, 0.48), (0.506, 0.48), (0.555, 1.02), (0.445, 1.02)]))
    for v in (0.58, 0.74, 0.92):
        hw = 0.012 + 0.07 * (v - 0.48) / 0.52
        s = 0.02 + 0.04 * (v - 0.48) / 0.52
        shp(cv, rect(0.5 - hw - s, v - s * 0.5, 0.5 + hw + s, v + s * 0.5), '#d8c8a4', bv=0.004, sh=0.2)
        cv.over(vgrad('#f6d098', '#4a6ab0', v - s, v + s), rect(0.5 - hw - s * 0.7, v - s * 0.3, 0.5 + hw + s * 0.7, v + s * 0.3))
    robes = [('#7a1e2a', '#e8d0a0'), ('#2a3a7a', '#f2e6c8'), ('#5a2a6a', '#e8c070'), ('#a8642a', '#f2e6c8'), ('#2a5a4a', '#e8d0a0')]
    for i, (x, b, s, d) in enumerate(((0.24, 0.76, 0.24, 1), (0.30, 0.75, 0.22, 1), (0.72, 0.80, 0.26, -1), (0.80, 0.78, 0.24, -1), (1.02, 0.70, 0.20, -1))):
        c, hc_ = robes[i]
        P(cv, x, b, s, d, c, 'olive', hat='tall' if i % 2 == 0 else 'cloth', hatc=hc_, robe=0.0, robec=darken(c, 0.15), sash='#e8c060')
    return fin(cv, 'gold', 'gold')


@reg()
def hz_orangery():
    cv = Canvas(88213)
    sky2(cv, '#5a94d0', '#e6eef2', horizon=0.62, clouds=0.25)
    K.land(cv, '#d8ccb4', 0.66, haze_col=None)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.74, 0.84)] + [[(x, 0.66), (x * 1.3 - 0.15, 1.0)] for x in np.arange(0.0, 1.1, 0.14)], 0.004), 0.3)
    shp(cv, rect(0.06, 0.30, 0.94, 0.665), '#efe4c8', bv=0.012, gl=0.2, sh=0.4)
    shp(cv, rect(0.04, 0.27, 0.96, 0.31), '#f6eedc', bv=0.008, gl=0.3, sh=0.3)
    shp(cv, rects([(x - 0.012, 0.225, x + 0.012, 0.27) for x in np.arange(0.07, 0.95, 0.055)]) , '#f2e8d2', bv=0.004, sh=0.2)
    shp(cv, rect(0.04, 0.215, 0.96, 0.232), '#f6eedc', bv=0.004, sh=0.2)
    wm = Z()
    for x in (0.15, 0.30, 0.50, 0.70, 0.85):
        wm = union(wm, rect(x - 0.048, 0.39, x + 0.048, 0.64), ell(x, 0.39, 0.048, 0.048))
    det(cv, wm, vgrad('#4a7a8a', '#1e3a48', 0.34, 0.64), gl=0.5, ol=0.5)
    gb = Z()
    for x in (0.15, 0.30, 0.50, 0.70, 0.85):
        gb = union(gb, rect(x - 0.003, 0.35, x + 0.003, 0.64), rect(x - 0.048, 0.47, x + 0.048, 0.476), rect(x - 0.048, 0.555, x + 0.048, 0.561))
    cv.over('#f4f0e6', gb * wm * 0.9)
    cv.add('#ffffff', wm * vmask(0.45, 0.34) * 0.25)
    for x in (0.22, 0.50, 0.78):
        shp(cv, rect(x - 0.008, 0.70, x + 0.008, 0.84), '#6a4a2a', bv=0.003, sh=0.2)
        cm = ell(x, 0.66, 0.10, 0.09)
        shp(cv, cm, '#3f8a34', bv=0.03, gl=0.2, sh=0.35)
        fr = [(x + 0.08 * math.cos(a) * cv.rng.random(), 0.66 + 0.07 * math.sin(a) * cv.rng.random(), 0.014, 0.014) for a in np.linspace(0, 6.28, 9)]
        shp(cv, ells(fr) * cm, '#f28a1c', bv=0.006, gl=0.6, sh=0.15, ol=0.45, ow=0.004)
        shp(cv, rect(x - 0.065, 0.80, x + 0.065, 0.93), '#f6f4ee', bv=0.01, gl=0.3, sh=0.45)
        shp(cv, rects([(x - 0.072, 0.79, x - 0.055, 0.94), (x + 0.055, 0.79, x + 0.072, 0.94)]), '#e6e2d8', bv=0.004, gl=0.3, sh=0.2)
        shp(cv, ells([(x - 0.064, 0.785, 0.012, 0.01), (x + 0.064, 0.785, 0.012, 0.01)]), '#e6e2d8', bv=0.004, gl=0.5, sh=0.1)
    return fin(cv, 'bronze')


@reg()
def hz_scholars_garden():
    cv = Canvas(88214)
    sky2(cv, '#8ab4d4', '#eef2ee', horizon=0.55, clouds=0.25)
    for (x, s) in ((0.30, 0.30), (0.75, 0.28), (0.52, 0.22)):
        K.tree(cv, x, 0.56, s, 'round', '#5a9a5a', '#4a3a2a')
    shp(cv, rects([(0.58, 0.44, 0.595, 0.58), (0.72, 0.44, 0.735, 0.58)]), '#a8302a', bv=0.004, sh=0.2)
    shp(cv, poly([(0.52, 0.44), (0.56, 0.40), (0.61, 0.37), (0.71, 0.37), (0.76, 0.40), (0.80, 0.44), (0.76, 0.43), (0.56, 0.43)]), '#3a3a40', bv=0.008, gl=0.3, sh=0.3)
    shp(cv, rect(0.57, 0.575, 0.75, 0.59), '#d8d0c0', bv=0.003, sh=0.2)
    K.land(cv, '#6a9a5a', 0.58, haze_col=None)
    pond = ell(0.52, 0.80, 0.40, 0.16)
    cv.over(vgrad('#9ad0c8', '#2a6a68', 0.66, 0.96), pond)
    wave_lines(cv, 0.2, 0.85, 0.70, 0.92, 10, '#ffffff', 0.005, 0.4)
    shp(cv, ells([(0.62, 0.84, 0.035, 0.012), (0.66, 0.79, 0.028, 0.01)]), '#5aa04a', bv=0.004, sh=0.1)
    rock = blob([(0.30, 0.86), (0.28, 0.76), (0.33, 0.68), (0.27, 0.60), (0.22, 0.48), (0.25, 0.38), (0.31, 0.32), (0.39, 0.28), (0.47, 0.31), (0.46, 0.39),
                 (0.40, 0.45), (0.44, 0.55), (0.48, 0.64), (0.43, 0.74), (0.45, 0.86)], n=5)
    shp(cv, rock, '#a2a4a8', bv=0.03, gl=0.35, sh=0.45, ol=0.6)
    holes = union(rot(ell(0.30, 0.50, 0.014, 0.045), -30, 0.30, 0.50), ell(0.435, 0.335, 0.012, 0.01))
    shp(cv, holes * rock, '#3a3a40', bv=0.008, depth=-1.0, gl=0.1, sh=0, ol=0.4)
    cv.mul(lines([[(0.34, 0.36), (0.36, 0.50), (0.35, 0.62)], [(0.40, 0.58), (0.41, 0.70), (0.39, 0.84)], [(0.31, 0.66), (0.32, 0.80)]], 0.007) * rock, 0.3)
    cv.add('#ffffff', blob([(0.26, 0.40), (0.31, 0.34), (0.33, 0.42), (0.28, 0.48)], n=4) * rock * 0.25)
    texture(cv, rock, 0.12, 12, 0.5)
    gate = ell(0.5, 0.56, 0.32, 0.32)
    wallm = sub(Z() + 1, gate)
    cv.over(vgrad('#f6f4ee', '#d8d4c8', 0.0, 1.0), wallm)
    texture(cv, wallm, 0.1, 10, 0.45)
    cv.mul(blur(shift(gate, 0.01, 0.015), 0.012) * gate, 0.0)
    shp(cv, ring(0.5, 0.56, 0.325, 0.325, 0.035), '#b8b4aa', bv=0.012, gl=0.3, sh=0.35, ol=0.55)
    shp(cv, rect(XMIN, 0.05, XMAX, 0.12), '#4a4a52', bv=0.01, gl=0.4, sh=0.4)
    cv.mul(lines([[(x, 0.05), (x, 0.12)] for x in np.arange(0.0, 1.0, 0.03)], 0.004), 0.4)
    return fin(cv, 'bronze')


def palladian_bridge(cv, x0, x1, deck, base, col='#eee8da', roof='#7a828c', ncol=12):
    """The Palladian bridge at Stowe in side view: arched piers below, an Ionic colonnade and a long roof above."""
    K.bridge(cv, x0, x1, deck=deck, base=base, n=3, col=col, thick=0.03)
    L = x1 - x0
    h = (base - deck) * 1.4
    shp(cv, rect(x0 + L * 0.02, deck - 0.02, x1 - L * 0.02, deck), lighten(col, 0.05), bv=0.004, sh=0.2)
    cv.over('#3a4048', rect(x0 + L * 0.12, deck - h, x1 - L * 0.12, deck - 0.02) * 0.6)
    K.columns(cv, x0 + L * 0.12, x1 - L * 0.12, deck - h, deck - 0.02, n=ncol, col=col, w=L * 0.018)
    for (a, b) in ((x0 + L * 0.01, x0 + L * 0.14), (x1 - L * 0.14, x1 - L * 0.01)):
        shp(cv, rect(a, deck - h - 0.01, b, deck), col, bv=0.008, gl=0.2, sh=0.3)
        det(cv, union(rect((a + b) / 2 - L * 0.03, deck - h * 0.55, (a + b) / 2 + L * 0.03, deck), ell((a + b) / 2, deck - h * 0.55, L * 0.03, L * 0.03)), '#3a4048', ol=0.3)
    shp(cv, rect(x0, deck - h - 0.025, x1, deck - h), lighten(col, 0.05), bv=0.006, gl=0.2, sh=0.3)
    shp(cv, poly([(x0 + L * 0.02, deck - h - 0.024), (x0 + L * 0.10, deck - h - 0.075), (x1 - L * 0.10, deck - h - 0.075), (x1 - L * 0.02, deck - h - 0.024)]),
        roof, bv=0.01, gl=0.3, sh=0.3)


@reg(splash=True)
def hz_stowe_gardens():
    cv = Canvas(88215)
    if SPL:
        return _stowe_splash(cv)
    sky2(cv, '#5a94d0', '#e8eef0', horizon=0.50, clouds=0.3)
    K.hills(cv, 0.36, '#6a9a4a', amp=0.04)
    K.temple(cv, cx=0.66, base=0.44, w=0.22, h=0.17, n=4)
    broad_tree(cv, 0.14, 0.52, 0.30, leaf='#3a7030', sh=0.25)
    broad_tree(cv, 0.92, 0.48, 0.28, leaf='#2f6428', sh=0.25)
    broad_tree(cv, 0.40, 0.44, 0.18, leaf='#4a8038', sh=0.2)
    lake = band(0.58, 1.01)
    cv.over(vgrad('#9ac4e0', '#2f6a98', 0.58, 1.0), lake)
    cv.over('#e8e4d8', rects([(x, 0.70, x + 0.035, 0.84) for x in (0.27, 0.48, 0.69)]) * 0.18)
    wave_lines(cv, XMIN, XMAX, 0.74, 0.98, 18, '#ffffff', 0.005, 0.35)
    palladian_bridge(cv, 0.04, 0.96, 0.585, 0.72)
    cv.over('#2f6a98', band(0.72, 0.745) * 0.5)
    return fin(cv, 'gold', 'gold')


def _stowe_splash(cv):
    sky2(cv, '#5a94d0', '#eef2ee', horizon=0.46, clouds=0.35)
    K.hills(cv, 0.34, '#7aa654', amp=0.05)
    tholos(cv, 0.06, 0.40, 0.11)
    K.hills(cv, 0.44, '#6a9a48', amp=0.03)
    for (x, b, s, c) in ((-0.20, 0.46, 0.26, '#3a7030'), (0.20, 0.44, 0.20, '#2f6428'), (0.68, 0.42, 0.24, '#3a7030'), (0.80, 0.44, 0.18, '#4a8038'),
                         (1.22, 0.46, 0.24, '#2f6428'), (-0.04, 0.48, 0.16, '#4a8038')):
        broad_tree(cv, x, b, s, leaf=c, sh=0.2)
    wx0, wx1 = 0.82, 1.22
    tw = poly([(wx0, 0.47), (wx1, 0.45), (wx1 + 0.02, 0.555), (wx0 - 0.01, 0.565)])
    shp(cv, tw, '#ece4d0', bv=0.006, gl=0.2, sh=0.3)
    shp(cv, poly([(0.99, 0.47), (1.02, 0.40), (1.05, 0.46)]), '#ece4d0', bv=0.006, gl=0.2, sh=0.3)
    nm = Z()
    bm = []
    for k in range(9):
        x = wx0 + 0.02 + (wx1 - wx0 - 0.04) * k / 8.0
        if abs(x - 1.02) < 0.02:
            continue
        nm = union(nm, rect(x - 0.012, 0.50, x + 0.012, 0.545), ell(x, 0.50, 0.012, 0.012))
        bm.append((x, 0.51, 0.007, 0.009))
    cv.over('#5a5448', nm * 0.85)
    shp(cv, ells(bm), '#f4f0e6', bv=0.003, gl=0.4, sh=0.1, ol=0.4)
    lake = poly(cr([(XMIN - 0.1, 0.60), (0.10, 0.56), (0.50, 0.57), (0.90, 0.565), (XMAX + 0.1, 0.58), (XMAX + 0.1, 0.74), (0.80, 0.72), (0.40, 0.75),
                    (XMIN - 0.1, 0.72)], 6), soft=1.5)
    cv.over(vgrad('#a8cce4', '#3a74a0', 0.56, 0.75), lake)
    wave_lines(cv, XMIN, XMAX, 0.60, 0.73, 30, '#ffffff', 0.003, 0.35)
    palladian_bridge(cv, 0.18, 0.66, 0.565, 0.66, ncol=10)
    K.land(cv, '#7aae54', 0.74, haze_col=None)
    grass(cv, XMIN, XMAX, 0.76, 1.0, 120, 0.025, '#5a8a3a')
    P(cv, -0.10, 0.98, 0.34, 1, '#7a2a3a', 'pale', hat='tricorn', hatc='#1e1a1a', hand=(-0.02, 0.76), collar='#f4f2ea', legc='#e8e2d4')
    P(cv, 0.0, 0.99, 0.32, -1, '#a8c0d8', 'pale', hat='bun', hatc='#6a4a2a', robe=0.0, robec='#d8b8c8', wide=1.5)
    o = P(cv, 0.12, 0.97, 0.33, -1, '#2a4a3a', 'pale', hat='tricorn', hatc='#1e1a1a', hand=(0.06, 0.78), legc='#e8e2d4')
    hx, hy = o['hand']
    shp(cv, rect(hx - 0.02, hy - 0.03, hx + 0.02, hy + 0.0), '#8a2a2a', bv=0.004, gl=0.3, sh=0.2)
    for (x, d) in ((1.00, -1), (1.14, -1)):
        o = P(cv, x, 0.95, 0.30, d, '#e8e0cc', 'tan', hat='cap', hatc='#6a5a3a', hand=(x - 0.08, 0.90), hand2=(x - 0.03, 0.80), legc='#5a4a3a')
        shp(cv, line([(x - 0.03, 0.78), (x - 0.10, 0.93)], 0.008), '#8a6a44', bv=0.002, sh=0.2)
        shp(cv, curve([(x - 0.10, 0.93), (x - 0.16, 0.92), (x - 0.22, 0.89)], 0.008), '#c8ccd2', bv=0.002, gl=0.6, sh=0.2)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_foresters_lodge():
    cv = Canvas(88216)
    sky2(cv, '#6a9ad0', '#e2ecf0', horizon=0.55, clouds=0.25)
    for i, x in enumerate(np.arange(-0.10, 1.12, 0.075)):
        spruce(cv, x, 0.66 + 0.02 * (i % 2), 0.36 + 0.14 * ((i * 7) % 3) / 2.0, 0.14, '#1e3a2a', sh=0.15, ol=0.4)
    K.land(cv, '#6a8a44', 0.66, haze_col=None)
    shp(cv, rect(0.22, 0.48, 0.70, 0.82), '#f2ece0', bv=0.01, gl=0.2, sh=0.45)
    beams = union(rects([(0.22, 0.48, 0.24, 0.82), (0.68, 0.48, 0.70, 0.82), (0.22, 0.64, 0.70, 0.66), (0.22, 0.80, 0.70, 0.82),
                         (0.34, 0.48, 0.355, 0.82), (0.56, 0.48, 0.575, 0.82)]),
                  lines([[(0.24, 0.66), (0.34, 0.80)], [(0.575, 0.66), (0.68, 0.80)], [(0.24, 0.50), (0.34, 0.64)], [(0.575, 0.64), (0.68, 0.50)]], 0.014))
    shp(cv, beams * rect(0.22, 0.48, 0.70, 0.82), '#4a2e1a', bv=0.003, gl=0.2, sh=0.1, ol=0.4)
    shp(cv, poly([(0.16, 0.49), (0.46, 0.22), (0.76, 0.49)]), '#8a4028', bv=0.02, gl=0.25, sh=0.35)
    cv.mul(lines([[(0.18 + 0.03 * k, 0.48), (0.46, 0.23)] for k in range(0)] + [[(0.20, y), (0.72, y)] for y in (0.40, 0.44)], 0.004) * poly([(0.16, 0.49), (0.46, 0.22), (0.76, 0.49)]), 0.3)
    det(cv, union(rect(0.405, 0.67, 0.515, 0.82), ell(0.46, 0.67, 0.055, 0.03)), '#5a3a22', ol=0.45)
    det(cv, rects([(0.26, 0.69, 0.32, 0.76), (0.60, 0.69, 0.66, 0.76)]), '#3a4a5a', gl=0.4, ol=0.4)
    ant = Z()
    for sg in (-1, 1):
        ant = union(ant, curve([(0.46, 0.60), (0.46 + sg * 0.06, 0.585), (0.46 + sg * 0.10, 0.53), (0.46 + sg * 0.09, 0.47)], 0.014),
                    line([(0.46 + sg * 0.075, 0.57), (0.46 + sg * 0.11, 0.56)], 0.011), line([(0.46 + sg * 0.095, 0.52), (0.46 + sg * 0.13, 0.50)], 0.011))
    shp(cv, ant, '#efe4c8', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    shp(cv, ell(0.46, 0.605, 0.025, 0.02), '#6a4a2a', bv=0.006, sh=0.2)
    logs = [(0.78 + 0.05 * k + 0.025 * r, 0.80 - 0.045 * r, 0.026, 0.024) for r in range(3) for k in range(3 - r)]
    shp(cv, ells(logs), '#c8a070', bv=0.008, gl=0.3, sh=0.35, ol=0.6)
    cv.mul(union(*[ring(x, y, 0.014, 0.012, 0.003) for (x, y, a, b) in logs]), 0.3)
    return fin(cv, 'bronze')


def academy(cv, x0, x1, top, base, wall='#ece8de', roof='#5a6470', rows=3, cols=7):
    """Plain stately building with a hipped roof and rows of windows."""
    w = x1 - x0
    shp(cv, rect(x0, top, x1, base), wall, bv=0.01, gl=0.2, sh=0.4)
    shp(cv, poly([(x0 - w * 0.03, top + 0.004), (x0 + w * 0.10, top - (base - top) * 0.42), (x1 - w * 0.10, top - (base - top) * 0.42), (x1 + w * 0.03, top + 0.004)]),
        roof, bv=0.012, gl=0.25, sh=0.3)
    ws = []
    for r in range(rows):
        for c in range(cols):
            x = x0 + w * (0.08 + 0.84 * (c + 0.5) / cols)
            y = top + (base - top) * (0.12 + 0.28 * r)
            ws.append((x - w * 0.025, y, x + w * 0.025, y + (base - top) * 0.16))
    det(cv, rects(ws), '#3a4a5a', gl=0.4, ol=0.35)
    det(cv, rect((x0 + x1) / 2 - w * 0.04, base - (base - top) * 0.26, (x0 + x1) / 2 + w * 0.04, base), '#5a4a3a', ol=0.35)


@reg(splash=True)
def hz_tharandt_forest_academy():
    cv = Canvas(88217)
    if SPL:
        return _tharandt_splash(cv)
    sky2(cv, '#6a9ad0', '#e6eef0', horizon=0.42, clouds=0.25)
    for (x, h) in ((0.10, 0.62), (0.90, 0.66), (0.20, 0.50), (0.80, 0.52)):
        spruce(cv, x, 0.48, h, h * 0.36, '#1e3a2a', sh=0.2)
    academy(cv, 0.28, 0.72, 0.24, 0.46, rows=2, cols=5)
    K.land(cv, '#6a8a44', 0.46, haze_col=None)
    shp(cv, union(rect(0.20, 0.66, 0.80, 0.92), ell(0.5, 0.92, 0.30, 0.04)), '#6a4628', bv=0.03, gl=0.2, sh=0.5)
    cv.mul(lines([[(x, 0.68), (x + 0.004, 0.94)] for x in np.arange(0.23, 0.80, 0.04)], 0.007) * rect(0.20, 0.66, 0.80, 0.95), 0.4)
    shp(cv, ell(0.5, 0.66, 0.30, 0.07), '#dcbc84', bv=0.01, gl=0.3, sh=0, ol=0.55)
    X.book(cv, 0.5, 0.60, 0.56, cover='#3a5a2a', pages='#f6eed6')
    L = 0.5 - 0.56 * 0.24
    tm = union(poly([(L, 0.50), (L - 0.07, 0.66), (L + 0.07, 0.66)]), poly([(L, 0.47), (L - 0.05, 0.58), (L + 0.05, 0.58)]), rect(L - 0.006, 0.66, L + 0.006, 0.70))
    cv.over('#2a4a2a', sub(tm, ndi.minimum_filter(tm, size=5)) * 0.9)
    cv.over('#2a4a2a', line([(L, 0.47), (L, 0.70)], 0.004) * 0.7)
    writing(cv, 0.53, 0.52, 0.74, 0.70, 6, '#4a4a3a', 0.004, 0.55)
    return fin(cv, 'silver', 'silver')


def _tharandt_splash(cv):
    sky2(cv, '#8ab8e0', '#f2f0e4', horizon=0.40, clouds=0.25)
    for (pts, col) in (([(XMIN - 0.1, -0.05), (0.10, 0.10), (0.30, 0.38), (0.42, 0.56), (XMIN - 0.1, 0.60)], '#2f5a34'),
                       ([(XMAX + 0.1, -0.05), (0.92, 0.06), (0.70, 0.36), (0.58, 0.52), (XMAX + 0.1, 0.60)], '#2a5230')):
        q = 3 if pts[0][0] < 0.5 else 4
        if q == 3:                                                          # the far end of the valley
            hl = poly(KS.crest([(0.05, 0.50), (0.24, 0.44), (0.40, 0.385), (0.52, 0.405), (0.66, 0.37), (0.84, 0.43), (0.95, 0.60)], 2, rough=0.08) + [(0.05, 0.60)], soft=1.0)
            KS.woods(cv, hl, '#6f9488', 0.0125, 2, grow=1.5, y0=0.4)
            KS.rock_face(cv, hl, 2, a=0.45)
            cv.over('#dbe7ea', hl * 0.42)
            cv.over(vgrad('#b6cc8c', '#8cb65c', 0.50, 0.64), band(0.500, 0.66))
        sl = poly(KS.crest(pts, q, rough=0.11, b=3), soft=1.2)
        noise(cv.rng, 18, 3)
        KS.woods(cv, sl, lighten(col, 0.06), 0.0245, q, grow=1.0, y0=0.3, other='#628a3c', share=0.32)
        KS.rock_face(cv, sl, q, a=0.60, ribs=0.8)
    for _ in range(int(16 * (XMAX - XMIN))):
        x = randx(cv.rng)
        y = 0.12 + 0.42 * cv.rng.random()
        if (x < 0.30 and y > 0.10 + (x - XMIN) * 0.7) or (x > 0.70 and y > 0.06 + (XMAX - x) * 0.8):
            cv.rng.random()
    rg = np.random.default_rng(88218)                                       # tall spruces along the foot of the slopes
    for x in list(np.arange(XMIN + 0.01, 0.345, 0.047)) + list(np.arange(0.985, XMAX, 0.047)):
        h = 0.125 + 0.055 * rg.random() - 0.05 * max(0.0, x if x < 0.5 else 0.0)
        spruce(cv, x + 0.012 * rg.random(), 0.588 + 0.006 * rg.random(), h, 0.40 * h, ('#24543a', '#2e6240', '#1f4a36')[int(rg.integers(3))], tiers=5, sh=0.2, ol=0.35)
    for (x, c) in ((0.12, '#b8483a'), (0.20, '#a84434'), (0.28, '#c0503a')):
        gable_house(cv, x - 0.035, x + 0.035, 0.56, 0.035, 0.03, wall='#f2ece0', roof=c, wins=0, door=False)
    academy(cv, 0.50, 0.94, 0.32, 0.52, rows=3, cols=8)
    rv = ribbon(cr([(XMIN, 0.60), (0.20, 0.58), (0.50, 0.60), (0.80, 0.57), (XMAX, 0.59)], 8, closed=False), 0.02, 0.03)
    cv.over('#7ab8d8', rv)
    K.land(cv, '#7aa850', 0.62, haze_col=None)
    for k in range(10):
        x = XMIN + 0.08 + k * 0.16
        b = 0.70 + 0.01 * (k % 2)
        K.tree(cv, x, b, 0.07 if k % 2 else 0.06, 'pine' if k % 3 == 0 else 'round', '#3f7a34', '#5a4030')
        shp(cv, line([(x + 0.03, b), (x + 0.03, b - 0.04)], 0.004), '#6a4a2a', bv=0.001, sh=0.1)
        shp(cv, rect(x + 0.018, b - 0.055, x + 0.042, b - 0.038), '#f6f2e6', bv=0.002, sh=0.15, ol=0.35)
    coats = ('#2a3a5a', '#4a3a2a', '#2a4a3a', '#5a2a2a', '#3a3a4a')
    P(cv, 0.50, 0.97, 0.36, -1, '#1e1e24', 'pale', hat='tall', hatc='#1a1a1e', hand=(0.40, 0.74), hairc='#d8d4cc', collar='#f2f0ea', legc='#2a2a30')
    figs = ((0.22, 1), (0.32, 1), (0.66, -1), (0.76, -1), (0.86, -1))
    for i, (x, d) in enumerate(figs):
        o = P(cv, x, 0.98 + 0.01 * (i % 2), 0.33, d, coats[i], ('light', 'pale')[i % 2], hat=('curls', 'tall', 'curls', 'tall', 'curls')[i], hatc='#1e1e24',
              hairc=('#6a4a2a', '#2a1a10', '#a87a4a')[i % 3], hand=(x + d * 0.06, 0.78), collar='#f2f0ea', legc='#d8d0bc' if i % 2 else '#3a3a40')
        hx, hy = o['hand']
        shp(cv, rect(hx - 0.015, hy - 0.02, hx + 0.015, hy + 0.012), '#f4f0e2', bv=0.003, sh=0.2)
    shp(cv, line([(0.69, 0.80), (0.83, 0.79)], 0.005), '#e8c040', bv=0.001, sh=0.15, ol=0.35)
    return fin(cv, 'silver', 'silver')


@reg()
def hz_allotment_gardens():
    cv = Canvas(88218)
    sky2(cv, '#6a9ad0', '#e6eef2', horizon=0.40, clouds=0.3)
    for x in np.arange(-0.05, 1.08, 0.08):
        K.tree(cv, x, 0.42, 0.10, 'round', '#4a7a3a', '#4a3a2a')
    K.land(cv, '#7a5a3a', 0.40, haze_col=None)
    for (y0, y1, c) in ((0.44, 0.47, '#8ab050'), (0.55, 0.585, '#8ab050'), (0.69, 0.73, '#8ab050')):
        cv.over(c, band(y0, y1))
    rows = [(0.50, 0.03, 0.020), (0.63, 0.045, 0.028), (0.80, 0.065, 0.04)]
    for (y, dx, r) in rows:
        cs = [(x, y, r, r * 0.8) for x in np.arange(0.06, 0.62, dx)]
        cm = ells(cs)
        shp(cv, cm, '#5a9a6a', bv=r * 0.5, gl=0.3, sh=0.35, ol=0.5)
        cv.add('#d8f0d8', ells([(x - r * 0.2, y - r * 0.3, r * 0.4, r * 0.2) for (x, y, a, b) in cs]) * 0.35)
    shp(cv, rect(0.74, 0.28, 0.96, 0.50), '#8a6a44', bv=0.008, gl=0.2, sh=0.35)
    cv.mul(lines([[(x, 0.30), (x, 0.50)] for x in np.arange(0.76, 0.96, 0.03)], 0.004) * rect(0.74, 0.28, 0.96, 0.50), 0.35)
    shp(cv, poly([(0.72, 0.29), (0.98, 0.25), (0.98, 0.28), (0.72, 0.32)]), '#3a3a40', bv=0.006, sh=0.3)
    det(cv, rect(0.80, 0.36, 0.86, 0.50), '#5a4028', ol=0.4)
    sticks = lines([[(x, 0.84), (0.72, 0.36)] for x in (0.62, 0.68, 0.76, 0.82)], 0.012)
    shp(cv, sticks, '#a8845a', bv=0.003, gl=0.2, sh=0.35, ol=0.5)
    lv = [(0.72 + (x - 0.72) * t + 0.01 * math.sin(t * 9 + x * 20), 0.36 + 0.48 * t, 0.018, 0.013) for x in (0.62, 0.68, 0.76, 0.82) for t in np.linspace(0.1, 0.95, 7)]
    shp(cv, ells(lv), '#4fa040', bv=0.006, gl=0.3, sh=0.25, ol=0.45)
    shp(cv, ells([(e[0], e[1] + 0.012, 0.007, 0.012) for e in lv[::4]]), '#e84a3a', bv=0.003, gl=0.5, sh=0.1, ol=0.35)
    can = union(rrect(0.10, 0.80, 0.30, 0.94, 0.02), poly([(0.29, 0.86), (0.42, 0.76), (0.43, 0.78), (0.30, 0.90)]))
    shp(cv, can, '#a8b2bc', bv=0.015, gl=0.6, sh=0.5)
    shp(cv, arc(0.20, 0.80, 0.07, 0.06, 180, 360, 0.016), '#8a949e', bv=0.005, gl=0.5, sh=0.3)
    shp(cv, rr(0.435, 0.765, 0.03, 0.04, -40, 0.01), '#8a949e', bv=0.006, gl=0.5, sh=0.2)
    return fin(cv, 'steel')


@reg()
def hz_parks_department():
    cv = Canvas(88219)
    sky2(cv, '#a8c8e0', '#eef0ec', horizon=0.50, clouds=0.2)
    shp(cv, rect(XMIN, 0.20, XMAX, 0.62), '#c8a088', bv=0.0, gl=0.1, sh=0, ol=0)
    det(cv, rects([(x, y, x + 0.06, y + 0.09) for x in np.arange(0.02, 1.0, 0.16) for y in (0.26, 0.42)]), '#4a5a6a', gl=0.3, ol=0.3)
    K.land(cv, '#a8a49c', 0.62, haze_col=None)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.72, 0.86)] + [[(x, 0.62), (x - 0.1, 1.0)] for x in np.arange(0.0, 1.2, 0.18)], 0.005), 0.25)
    shp(cv, rect(0.48, 0.24, 0.52, 0.84), '#6a4a30', bv=0.008, gl=0.2, sh=0.35)
    cm = ells([(0.50, 0.20, 0.16, 0.12), (0.38, 0.26, 0.10, 0.08), (0.62, 0.26, 0.10, 0.08)])
    shp(cv, cm, '#4f9a3a', bv=0.04, gl=0.2, sh=0.35)
    texture(cv, cm, 0.2, 30, 0.5)
    gx, gw = 0.5, 0.11
    bars = rects([(gx + gw * k - 0.006, 0.52, gx + gw * k + 0.006, 0.86) for k in (-1, -0.5, 0, 0.5, 1)])
    hoops = union(ring(gx, 0.52, gw, 0.03, 0.012), ring(gx, 0.70, gw, 0.03, 0.01), ring(gx, 0.86, gw, 0.03, 0.012))
    shp(cv, union(bars, hoops, rects([(gx + gw * k - 0.006, 0.47, gx + gw * k + 0.006, 0.52) for k in (-1, 1)])), '#1e1e22', bv=0.004, gl=0.6, sh=0.4, ol=0.55)
    shp(cv, ells([(gx - gw, 0.465, 0.014, 0.014), (gx + gw, 0.465, 0.014, 0.014)]), '#2a2a2e', bv=0.005, gl=0.7, sh=0.2)
    capm = union(ell(0.34, 0.46, 0.10, 0.06) * band(-1, 0.47), rect(0.24, 0.45, 0.44, 0.49))
    shp(cv, capm, '#2f6a3a', bv=0.02, gl=0.35, sh=0.45, ol=0.6)
    shp(cv, rot(ell(0.27, 0.49, 0.07, 0.02), 10, 0.27, 0.49), '#1a2a1e', bv=0.008, gl=0.5, sh=0.25)
    shp(cv, rect(0.24, 0.455, 0.44, 0.475), '#1e3a24', bv=0.004, sh=0)
    shp(cv, star(0.34, 0.425, 0.022, 6, 0.55), '#e8c050', bv=0.006, gl=0.8, sh=0.1, ol=0.45)
    px, py = 0.56, 0.72
    for (ang, hc) in ((38, '#2f7a3a'), (-38, '#2f7a3a')):
        r = math.radians(ang)
        tip = (px + 0.16 * math.sin(r), py - 0.16 * math.cos(r))
        hnd = (px - 0.20 * math.sin(r), py + 0.20 * math.cos(r))
        blade = poly([(px - 0.012 * math.cos(r), py - 0.012 * math.sin(r)), tip, (px + 0.02 * math.cos(r), py + 0.02 * math.sin(r))])
        shp(cv, blade, '#c8d0d8', bv=0.006, gl=0.8, sh=0.4, ol=0.6)
        shp(cv, tube([(px, py), hnd], 0.034, 0.04), hc, bv=0.012, gl=0.5, sh=0.4, ol=0.6)
    shp(cv, ell(px, py, 0.022, 0.022), '#d8a840', bv=0.008, gl=0.8, sh=0.2)
    return fin(cv, 'steel')


def stone_arch_bridge(cv, x0, x1, deck, base, cx, rx, col='#a8a092', water='#3a6a90'):
    body = sub(rect(x0, deck, x1, base), ell(cx, base + 0.02, rx, (base - deck) * 0.78))
    shp(cv, body, col, bv=0.012, gl=0.15, sh=0.45)
    texture(cv, body, 0.22, 26, 0.45)
    vs = []
    for k in range(13):
        a = math.radians(180 + 180 * k / 12.0)
        r0, r1 = rx, rx + 0.035
        ry0 = (base - deck) * 0.78
        vs.append([(cx + r0 * math.cos(a), base + 0.02 + ry0 * math.sin(a)), (cx + r1 * math.cos(a), base + 0.02 + (ry0 + 0.035) * math.sin(a))])
    cv.mul(lines(vs, 0.004) * body, 0.4)
    shp(cv, rect(x0, deck - 0.03, x1, deck + 0.005), lighten(col, 0.12), bv=0.008, gl=0.2, sh=0.3)


@reg(splash=True)
def hz_central_park():
    cv = Canvas(88220)
    if SPL:
        return _central_park_splash(cv)
    sky2(cv, '#5a96d8', '#e2eef6', horizon=0.45, clouds=0.3)
    xs = [(0.32, 0.40, 0.20), (0.40, 0.47, 0.30), (0.48, 0.54, 0.24), (0.56, 0.63, 0.34), (0.66, 0.72, 0.22), (0.75, 0.82, 0.28), (0.85, 0.92, 0.18),
          (0.02, 0.09, 0.06), (0.12, 0.19, 0.08), (0.22, 0.30, 0.10)]
    for (a, b, h) in xs:
        shp(cv, rect(a, 0.44 - h, b, 0.44), '#9aa8b8', bv=0.006, gl=0.3, sh=0.2, ol=0.4)
        cv.over('#d8e2ec', rects([(a + 0.012, y, b - 0.012, y + 0.008) for y in np.arange(0.44 - h + 0.02, 0.43, 0.025)]) * 0.5)
    for x in np.arange(-0.04, 1.08, 0.07):
        K.tree(cv, x, 0.53, 0.13 + 0.03 * math.sin(x * 17), 'round', '#3f7a34', '#4a3a2a')
    K.land(cv, '#78b04e', 0.52, haze_col=None)
    pm = ribbon(cr([(0.92, 0.70), (0.66, 0.60), (0.40, 0.58), (0.10, 0.55)], 8, closed=False), 0.06, 0.02, soft=1.0)
    cv.over('#e6dab8', pm)
    cv.over(vgrad('#7ab0d0', '#2a5a80', 0.74, 1.0), band(0.74, 1.01))
    stone_arch_bridge(cv, XMIN, XMAX, 0.70, 0.90, 0.5, 0.25)
    cv.over('#2a5a80', band(0.90, 1.01) * 0.6)
    return fin(cv, 'gold', 'gold')


def angel_fountain(cv, cx, base, s):
    """A two-tier fountain basin crowned by a winged statue (Bethesda Fountain style); s = total height."""
    shp(cv, ell(cx, base - s * 0.08, s * 0.80, s * 0.12), '#c8c0b0', bv=s * 0.04, gl=0.2, sh=0.4)
    cv.over(vgrad('#8ac0d8', '#3a7aa0', base - s * 0.16, base), ell(cx, base - s * 0.10, s * 0.72, s * 0.08))
    shp(cv, rect(cx - s * 0.08, base - s * 0.55, cx + s * 0.08, base - s * 0.10), '#b8b0a0', bv=s * 0.03, gl=0.2, sh=0.3)
    shp(cv, ell(cx, base - s * 0.50, s * 0.30, s * 0.06), '#c8c0b0', bv=s * 0.03, gl=0.2, sh=0.3)
    for sg in (-1, 1):
        cv.over('#e8f4fa', tube([(cx + sg * s * 0.26, base - s * 0.50), (cx + sg * s * 0.40, base - s * 0.40), (cx + sg * s * 0.46, base - s * 0.14)], s * 0.03, s * 0.05) * 0.6)
    fm = X.figure(cx, base - s * 0.52, s * 0.42, arm='out')
    wings = union(poly([(cx - s * 0.03, base - s * 0.82), (cx - s * 0.20, base - s * 0.98), (cx - s * 0.14, base - s * 0.74)]),
                  poly([(cx + s * 0.03, base - s * 0.82), (cx + s * 0.18, base - s * 1.00), (cx + s * 0.12, base - s * 0.74)]))
    shp(cv, union(fm, wings), '#5a7a6a', bv=s * 0.03, gl=0.4, sh=0.3, ol=0.5)


def _central_park_splash(cv):
    sky2(cv, '#5a96d8', '#eef2f2', horizon=0.40, clouds=0.35)
    for (a, w, h) in ((0.70, 0.04, 0.10), (0.78, 0.03, 0.07), (0.30, 0.03, 0.06), (1.10, 0.04, 0.08), (-0.12, 0.03, 0.06)):
        shp(cv, rect(a, 0.30 - h, a + w, 0.31), '#b8c2cc', bv=0.003, gl=0.2, sh=0.1, ol=0.25)
    shp(cv, poly([(0.71, 0.20), (0.73, 0.16), (0.75, 0.20)]), '#b8c2cc', bv=0.003, sh=0.1, ol=0.25)
    K.hills(cv, 0.32, '#5a8a4a', amp=0.03)
    for _ in range(int(12 * (XMAX - XMIN))):
        broad_tree(cv, randx(cv.rng), 0.40 + 0.08 * cv.rng.random(), 0.12 + 0.06 * cv.rng.random(), leaf='#3a7230', trunk='#4a3828', sh=0.15, tex=False)
    lake = poly(cr([(XMIN - 0.1, 0.50), (0.2, 0.47), (0.6, 0.49), (1.0, 0.46), (XMAX + 0.1, 0.48), (XMAX + 0.1, 0.66), (0.5, 0.67), (XMIN - 0.1, 0.66)], 6), soft=1.5)
    cv.over(vgrad('#9ac8e4', '#3a74a0', 0.46, 0.66), lake)
    wave_lines(cv, XMIN, XMAX, 0.50, 0.65, 40, '#ffffff', 0.003, 0.4)
    for (x, y, c) in ((0.10, 0.56, '#a8443a'), (0.30, 0.60, '#2a5a8a'), (0.82, 0.55, '#c8a050'), (1.05, 0.59, '#a8443a')):
        shp(cv, poly([(x - 0.05, y), (x + 0.05, y), (x + 0.035, y + 0.018), (x - 0.035, y + 0.018)]), c, bv=0.004, gl=0.3, sh=0.25)
        tiny(cv, x, y + 0.004, 0.05, '#f2ecdc', SKIN['light'], d=1, arm=(70, 40), hat='bowler', hatc='#2a2a2a')
        shp(cv, line([(x - 0.07, y + 0.03), (x + 0.07, y - 0.01)], 0.003), '#8a6a44', bv=0.001, sh=0)
    tr = band(0.68, 1.02)
    cv.over(vgrad('#e2d6bc', '#c8b898', 0.68, 1.0), tr)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.78, 0.90)] + [[(x, 0.68), (x + (x - 0.5) * 0.3, 1.02)] for x in np.arange(XMIN, XMAX, 0.12)], 0.003), 0.2)
    bal = union(rect(XMIN, 0.655, XMAX, 0.672), rect(XMIN, 0.705, XMAX, 0.72), rects([(x - 0.006, 0.665, x + 0.006, 0.71) for x in np.arange(XMIN, XMAX, 0.03)]))
    shp(cv, bal, '#d8ccb0', bv=0.004, gl=0.2, sh=0.3)
    angel_fountain(cv, 0.5, 0.92, 0.36)
    cols = ('#2a2a3a', '#7a2a3a', '#2a4a6a', '#5a3a6a', '#e8d8b8', '#3a5a3a', '#8a6a4a', '#c8a8b8')
    people = ((-0.18, 0.88, 1), (-0.10, 0.95, 1), (0.02, 0.90, 1), (0.12, 0.97, 1), (0.22, 0.86, 1), (0.30, 0.93, 1), (0.72, 0.94, -1), (0.80, 0.87, -1),
              (0.90, 0.95, -1), (1.00, 0.89, -1), (1.10, 0.96, -1), (1.18, 0.88, -1))
    for i, (x, b, d) in enumerate(people):
        lady = i % 3 == 1
        o = P(cv, x, b, 0.24 + 0.04 * (b - 0.86) / 0.11, d, cols[i % 8], ('pale', 'light', 'olive')[i % 3], hat='bun' if lady else ('bowler' if i % 2 else 'tall'),
              hatc='#4a3020' if lady else '#1e1e22', robe=0.0 if lady else None, legc='#2a2a30', wide=1.4 if lady else 1.0,
              hand=(x + d * 0.05, b - 0.30) if lady else None)
        if lady:
            hx, hy = o['hand']
            shp(cv, ell(hx, hy - 0.03, 0.05, 0.025) * band(-1, hy - 0.03), ('#f2e6f0', '#e8f0f8', '#f8f0d8')[i % 3], bv=0.008, gl=0.3, sh=0.2)
            shp(cv, line([(hx, hy - 0.06), (hx, hy + 0.01)], 0.003), '#4a3a2a', bv=0.001, sh=0)
    small_quad(cv, 1.14, 0.47, 0.05, -1, '#5a3a24', 'horse')
    shp(cv, rect(1.03, 0.425, 1.10, 0.455), '#2a2a30', bv=0.004, sh=0.2)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_capstone_grove():
    cv = Canvas(88221)
    if SPL:
        return _rhs_splash(cv)
    K.interior(cv, '#3a1418', '#7a3038')
    laurel_branch(cv, 0.5, 0.56, 0.36, 100, 230, n=8, col='#5aa040', ry=0.34)
    laurel_branch(cv, 0.5, 0.56, 0.36, 80, -50, n=8, col='#5aa040', ry=0.34)
    shp(cv, shield_mask(0.5, 0.26, 0.50, 0.60), agrad('#fbe08a', '#b07a1c', 55), bv=0.025, gl=0.6, sh=0.6, ol=0.7, grad=0)
    inner = shield_mask(0.5, 0.29, 0.44, 0.535)
    shp(cv, inner, rgrad(0.5, 0.48, 0.4, '#3f8a4a', '#16401f'), bv=0.012, depth=-0.8, gl=0.2, sh=0, ol=0.5, grad=0)
    st = tube([(0.5, 0.78), (0.49, 0.62), (0.5, 0.46)], 0.022, 0.016)
    lvs = union(rot(ell(0.44, 0.66, 0.06, 0.022), 30, 0.44, 0.66), rot(ell(0.56, 0.60, 0.06, 0.022), -30, 0.56, 0.60),
                rot(ell(0.44, 0.55, 0.05, 0.02), 35, 0.44, 0.55), rot(ell(0.565, 0.71, 0.05, 0.02), -25, 0.565, 0.71))
    shp(cv, union(st, lvs), '#f2c440', bv=0.008, gl=0.6, sh=0.35, ol=0.55)
    pet = Z()
    for k in range(6):
        a = math.radians(-90 + 60 * k)
        pet = union(pet, rot(ell(0.5 + 0.045 * math.cos(a), 0.42 + 0.045 * math.sin(a), 0.05, 0.022), -math.degrees(a), 0.5 + 0.045 * math.cos(a), 0.42 + 0.045 * math.sin(a)))
    shp(cv, pet, '#f8d860', bv=0.01, gl=0.7, sh=0.4, ol=0.6)
    shp(cv, ell(0.5, 0.42, 0.022, 0.022), '#c0302a', bv=0.008, gl=0.6, sh=0.1)
    crown(cv, 0.5, 0.215, 0.20)
    return fin(cv, 'silver', 'silver')


def _rhs_splash(cv):
    cv.fill(vgrad('#f4f0e6', '#d8d2c4', 0.0, 0.5))
    vx, vy = 0.5, 0.46
    seams = []
    for x in np.arange(XMIN - 0.4, XMAX + 0.4, 0.12):
        seams.append([(x, -0.02), (vx + (x - vx) * 0.18, vy - 0.12)])
    cv.mul(lines(seams, 0.004) * band(-0.1, vy - 0.11), 0.12)
    for k in range(5):
        y = -0.02 + 0.09 * k
        cv.add('#ffffff', arc(vx, y, 0.9 - 0.12 * k, 0.05, 0, 180, 0.01) * 0.25)
    opening = rect(0.40, 0.30, 0.60, 0.52)
    cv.over(vgrad('#8ac0e8', '#d8ecf4', 0.30, 0.42), opening)
    cv.over('#6aa04a', rect(0.40, 0.42, 0.60, 0.52))
    for x in (0.43, 0.50, 0.57):
        shp(cv, ells([(x, 0.40, 0.035, 0.04)]), '#3f7a34', bv=0.01, gl=0.15, sh=0.2)
    shp(cv, union(rect(0.39, 0.29, 0.41, 0.52), rect(0.59, 0.29, 0.61, 0.52)), '#f2eee4', bv=0.004, sh=0.25)
    shp(cv, poly([(0.40, 0.30), (0.46, 0.30), (0.41, 0.46)]), '#ece6d8', bv=0.006, sh=0.3)
    shp(cv, poly([(0.60, 0.30), (0.54, 0.30), (0.59, 0.46)]), '#ece6d8', bv=0.006, sh=0.3)
    floor = poly([(XMIN, 1.02), (XMAX, 1.02), (0.62, 0.52), (0.38, 0.52)])
    cv.over(vgrad('#8aa860', '#5a7a3a', 0.52, 1.0), floor)
    cv.over('#c8b894', poly([(0.20, 1.02), (0.80, 1.02), (0.53, 0.52), (0.47, 0.52)]) * 0.9)
    cols = ('#c86ac0', '#f2f0f6', '#e83a5a', '#f6d040', '#f08ab0', '#a050c0', '#ffffff')
    for sg in (-1, 1):
        for t in range(4):
            y0 = 0.50 + t * 0.11
            xa = 0.5 + sg * (0.13 + t * 0.20)
            xb = 0.5 + sg * (0.20 + t * 0.34 + 0.30)
            bank = poly([(xa, y0), (xb, y0 - 0.04), (xb, y0 + 0.10), (xa, y0 + 0.07)])
            shp(cv, bank, '#2f6a2a', bv=0.01, gl=0.1, sh=0.3)
            es = {}
            for _ in range(int(40 + 25 * t)):
                u, v = cv.rng.random(), cv.rng.random()
                x = xa + (xb - xa) * u
                y = y0 - 0.04 * u + (0.07 + 0.03 * u) * v * 0.8
                c = cols[int(cv.rng.integers(0, len(cols)))]
                r = 0.006 + 0.008 * t / 3.0 + 0.004 * cv.rng.random()
                es.setdefault(c, []).append((x, y, r, r * 0.85))
            for c, lst in es.items():
                shp(cv, ells(lst) * bank, c, bv=0.003, gl=0.4, sh=0.15, ol=0.3, ow=0.003)
    figs = ((0.34, 0.96, 0.36, 1, '#1e1e24', 'tall', None), (0.44, 0.92, 0.32, 1, '#2a2a30', 'tall', None), (0.62, 0.95, 0.34, -1, '#d8b0c8', 'broadhat', 0.0),
            (0.72, 0.99, 0.36, -1, '#a8c0d8', 'broadhat', 0.0), (0.18, 1.0, 0.38, 1, '#5a6a3a', 'cap', None))
    for i, (x, b, s, d, c, hat, rb) in enumerate(figs):
        o = P(cv, x, b, s, d, c, 'pale', hat=('bun' if hat == 'broadhat' else hat), hatc='#1e1e24' if hat != 'cap' else '#4a4a3a', robe=rb, legc='#2a2a30',
              wide=1.4 if rb is not None else 1.0, hand=(x + d * 0.07, b - s * 0.55) if i < 2 else None, collar='#f2f0ea' if i < 2 else None)
        hx, hy, hr = o['head']
        if hat == 'broadhat':
            shp(cv, union(ell(hx, hy - hr * 0.8, hr * 2.4, hr * 0.45), ell(hx, hy - hr * 1.2, hr * 1.0, hr * 0.6)), ('#f2e6c8', '#e8d0e0')[i % 2], bv=hr * 0.3, gl=0.3, sh=0.2)
            shp(cv, ells([(hx + hr * 0.6, hy - hr * 1.2, hr * 0.35, hr * 0.3)]), '#e83a5a', bv=hr * 0.1, sh=0)
        if i < 2:
            px, py = o['hand']
            shp(cv, rect(px - 0.015, py - 0.02, px + 0.015, py + 0.015), '#f4f0e2', bv=0.003, sh=0.2)
    shp(cv, rect(0.04, 0.80, 0.14, 0.84), '#7a4e2a', bv=0.004, sh=0.3)
    shp(cv, ell(0.09, 0.76, 0.06, 0.05), '#a050c0', bv=0.015, gl=0.3, sh=0.2)
    cv.over('#f2f0f6', ells([(0.07 + 0.03 * k, 0.75 + 0.01 * (k % 2), 0.012, 0.01) for k in range(3)]) * 0.9)
    return fin(cv, 'silver', 'silver')


@reg()
def hz_field_genebank():
    cv = Canvas(88222)
    sky2(cv, '#6a9ad0', '#e6eef0', horizon=0.38, clouds=0.25)
    for x in np.arange(-0.05, 1.08, 0.06):
        K.tree(cv, x, 0.40, 0.08, 'round', '#4a7a3a', '#4a3a2a')
    K.land(cv, '#8a6a44', 0.38, haze_col=None)
    vx, vy = 0.5, 0.33
    for k in range(-3, 4):
        xb = 0.5 + k * 0.32
        ridge = poly([(vx + k * 0.012, 0.40), (vx + k * 0.016, 0.40), (xb + 0.08, 1.02), (xb - 0.08, 1.02)])
        cv.over('#9a7a50', ridge)
        pl = []
        for t in np.linspace(0.08, 1.0, 9):
            x = vx + (xb - vx) * t
            y = 0.40 + 0.62 * t
            r = 0.012 + 0.05 * t
            pl += [(x - r * 0.4, y - r * 0.5, r * 0.55, r * 0.4), (x + r * 0.4, y - r * 0.55, r * 0.55, r * 0.4), (x, y - r * 0.9, r * 0.5, r * 0.4)]
        shp(cv, ells(pl), '#4f9a3a', bv=0.006, gl=0.25, sh=0.3, ol=0.45)
        sx, sy = vx + (xb - vx) * 0.30, 0.40 + 0.62 * 0.30
        if -2 <= k <= 2:
            shp(cv, union(line([(sx + 0.04, sy + 0.02), (sx + 0.04, sy - 0.05)], 0.008), rect(sx + 0.02, sy - 0.075, sx + 0.06, sy - 0.045)), '#f6f4ee', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
    board = rr(0.20, 0.82, 0.26, 0.30, 12, 0.015)
    shp(cv, board, '#9a6a3a', bv=0.012, gl=0.3, sh=0.55)
    paper = rr(0.205, 0.83, 0.22, 0.25, 12, 0.004)
    shp(cv, paper, '#f6f4ee', bv=0.006, gl=0.2, sh=0.1)
    cv.mul(rot(lines([[(0.12, y), (0.28, y)] for y in np.arange(0.76, 0.93, 0.03)], 0.004), 12, 0.205, 0.83) * paper, 0.35)
    shp(cv, rr(0.215, 0.69, 0.08, 0.035, 12, 0.008), '#b8c0c8', bv=0.006, gl=0.7, sh=0.3)
    return fin(cv, 'steel')


def grain_jar(cv, x, base, w, h, grain='#e0b050'):
    jm = rrect(x - w / 2, base - h, x + w / 2, base, w * 0.15)
    shp(cv, jm, '#d8e8ee', bv=w * 0.12, gl=0.6, sh=0.4, ol=0.55)
    fill = rrect(x - w / 2 + 0.006, base - h * 0.72, x + w / 2 - 0.006, base - 0.006, w * 0.12)
    cv.over(grain, fill * 0.9)
    cv.mul(fill * np.clip((noise(cv.rng, 120, 1) - 0.5) * 3, 0, 1), 0.25)
    cv.add('#ffffff', rect(x - w * 0.35, base - h * 0.9, x - w * 0.22, base - h * 0.12, soft=1.5) * 0.4)
    shp(cv, rect(x - w * 0.42, base - h - w * 0.12, x + w * 0.42, base - h + w * 0.04), '#b89a5a', bv=w * 0.06, gl=0.5, sh=0.2)


def spectacles(cv, x, y, s, col='#2a2420'):
    m = union(ring(x - s * 0.5, y, s * 0.36, s * 0.32, s * 0.08), ring(x + s * 0.5, y, s * 0.36, s * 0.32, s * 0.08),
              arc(x, y - s * 0.02, s * 0.15, s * 0.12, 200, 340, s * 0.07), line([(x - s * 0.86, y - s * 0.05), (x - s * 1.3, y - s * 0.20)], s * 0.06),
              line([(x + s * 0.86, y - s * 0.05), (x + s * 1.3, y - s * 0.20)], s * 0.06))
    cv.add('#ffffff', union(ell(x - s * 0.5, y, s * 0.3, s * 0.26), ell(x + s * 0.5, y, s * 0.3, s * 0.26)) * 0.18)
    shp(cv, m, col, bv=s * 0.04, gl=0.7, sh=0.4, ol=0.5)


@reg(splash=True)
def hz_vavilov_institute():
    cv = Canvas(88223)
    if SPL:
        return _vavilov_splash(cv)
    cv.fill(vgrad('#4a3424', '#2a1c12', 0.0, 0.6))
    for y in (0.16, 0.36):
        shp(cv, rect(XMIN, y, XMAX, y + 0.02), '#6a4a30', bv=0.004, sh=0.3)
        tins = rects([(x, y - 0.10, x + 0.045, y) for x in np.arange(0.02, 1.0, 0.065)])
        cv.over('#8a7a5a', tins * 0.5)
    top = poly([(0.0, 0.58), (1.0, 0.58), (1.06, 0.98), (-0.06, 0.98)])
    shp(cv, top, vgrad('#b07a44', '#7a4a24', 0.58, 1.0), bv=0.012, gl=0.35, sh=0.5, grad=0)
    cv.mul(lines([[(x, 0.58), (x * 1.12 - 0.06, 0.98)] for x in np.arange(0.1, 1.0, 0.2)], 0.004) * top, 0.2)
    for (x, g) in ((0.16, '#e2b850'), (0.36, '#8a5a2a'), (0.62, '#c89a4a'), (0.84, '#b0402a')):
        grain_jar(cv, x, 0.66, 0.13, 0.22, g)
    pk = []
    for r, y in enumerate((0.72, 0.80, 0.89)):
        for k in range(6 + r):
            x = 0.06 + (0.88 / (6 + r)) * (k + 0.5) - 0.02 * r
            pk.append((x, y, r))
    for (x, y, r) in pk:
        w, h = 0.06 + 0.01 * r, 0.05 + 0.008 * r
        m = rr(x, y, w, h, (cv.rng.random() - 0.5) * 16, 0.004)
        shp(cv, m, ('#f4ecd6', '#efe2c0', '#f8f2e4')[int(cv.rng.integers(0, 3))], bv=0.005, gl=0.2, sh=0.35, ol=0.45)
        cv.mul(rr(x, y - h * 0.32, w * 0.9, h * 0.1, 0, 0.0) * m, 0.2)
    spectacles(cv, 0.52, 0.82, 0.10)
    return fin(cv, 'gold', 'gold')


def _vavilov_splash(cv):
    vx, vy = 0.5, 0.40
    cv.fill(vgrad('#e8e2d4', '#cfc6b2', 0.0, 1.0))
    ceil = poly([(XMIN - 0.1, -0.02), (XMAX + 0.1, -0.02), (vx + 0.32, vy - 0.24), (vx - 0.32, vy - 0.24)])
    cv.over('#f2eee4', ceil)
    def wallp(t, h, side):
        x0, x1 = (XMIN - 0.1, vx - 0.32) if side < 0 else (XMAX + 0.1, vx + 0.32)
        yt = -0.02 + ((vy - 0.24) + 0.02) * t
        yb = 1.02 + ((vy + 0.22) - 1.02) * t
        return (x0 + (x1 - x0) * t, yt + (yb - yt) * h)
    lw = poly([wallp(0, 0, -1), wallp(1, 0, -1), wallp(1, 1, -1), wallp(0, 1, -1)])
    cv.over('#5a3e26', lw)
    tins = {'#b8bcc0': [], '#c89a5a': [], '#8a6a4a': [], '#d8ccb0': []}
    labels, boards = [], []
    keys = list(tins)
    for k in range(9):
        h0 = 0.04 + 0.095 * k
        h1 = h0 + 0.075
        boards.append([wallp(0, h1 + 0.006, -1), wallp(1, h1 + 0.006, -1)])
        for j in range(18):
            t0 = 0.02 + j * 0.054
            t1 = t0 + 0.042
            tins[keys[(j * 3 + k) % 4]].append([wallp(t0, h0, -1), wallp(t1, h0, -1), wallp(t1, h1, -1), wallp(t0, h1, -1)])
            labels.append([wallp(t0 + 0.006, h0 + 0.025, -1), wallp(t1 - 0.006, h0 + 0.025, -1), wallp(t1 - 0.006, h0 + 0.05, -1), wallp(t0 + 0.006, h0 + 0.05, -1)])
    for c, ps in tins.items():
        shp(cv, polys(ps), c, bv=0.004, gl=0.5, sh=0.15, ol=0.35, ow=0.004)
    cv.over('#f6f2e6', polys(labels) * 0.9)
    cv.over('#3a2414', lines(boards, 0.008) * lw)
    rw = poly([wallp(0, 0, 1), wallp(1, 0, 1), wallp(1, 1, 1), wallp(0, 1, 1)])
    cv.over('#e2dac8', rw)
    for wi, (t0, t1) in enumerate(((0.23, 0.43), (0.52, 0.66), (0.74, 0.84))):
        wn = poly([wallp(t0, 0.10, 1), wallp(t1, 0.10, 1), wallp(t1, 0.62, 1), wallp(t0, 0.62, 1)])
        cv.over(vgrad('#c8dcec', '#eef2f2', 0.0, 0.6), wn)
        if wi == 0:
            (xa, ya), (xb, yb) = wallp(t0, 0.62, 1), wallp(t1, 0.62, 1)
            dx, base_ = (xa + xb) / 2, min(ya, yb) - 0.02
            dw = abs(xb - xa) * 0.28
            cv.over('#c8c0b0', rect(min(xa, xb), base_ - 0.03, max(xa, xb), base_ + 0.06) * wn)
            shp(cv, rect(dx - dw, base_ - 0.12, dx + dw, base_) * wn, '#d8c8a0', bv=0.004, sh=0.2)
            shp(cv, rects([(dx - dw + k * dw * 0.4, base_ - 0.11, dx - dw + k * dw * 0.4 + dw * 0.12, base_) for k in range(6)]) * wn, '#efe6d0', bv=0.003, sh=0.1)
            shp(cv, ell(dx, base_ - 0.12, dw * 0.95, dw * 1.1) * band(-1, base_ - 0.12) * wn, '#f2c440', bv=0.02, gl=0.8, sh=0.2)
            shp(cv, rect(dx - 0.006, base_ - 0.12 - dw * 1.1 - 0.05, dx + 0.006, base_ - 0.12 - dw * 1.1 + 0.005) * wn, '#f2c440', bv=0.003, gl=0.8, sh=0)
        fr = sub(poly([wallp(t0 - 0.01, 0.09, 1), wallp(t1 + 0.01, 0.09, 1), wallp(t1 + 0.01, 0.63, 1), wallp(t0 - 0.01, 0.63, 1)]), wn)
        mul_ = union(fr, line([wallp((t0 + t1) / 2, 0.10, 1), wallp((t0 + t1) / 2, 0.62, 1)], 0.008), line([wallp(t0, 0.36, 1), wallp(t1, 0.36, 1)], 0.008))
        shp(cv, mul_, '#f4f0e6', bv=0.004, gl=0.3, sh=0.3)
    bw = rect(vx - 0.32, vy - 0.24, vx + 0.32, vy + 0.22)
    cv.over('#d8cfba', bw)
    mp = rect(vx - 0.22, vy - 0.18, vx + 0.22, vy + 0.06)
    shp(cv, mp, '#e8ecd8', bv=0.004, gl=0.1, sh=0.3)
    land = blob([(vx - 0.18, vy - 0.12), (vx - 0.08, vy - 0.15), (vx - 0.10, vy - 0.04), (vx - 0.16, vy + 0.02)], n=5)
    land = union(land, blob([(vx - 0.02, vy - 0.15), (vx + 0.18, vy - 0.14), (vx + 0.16, vy - 0.04), (vx + 0.06, vy - 0.02), (vx - 0.02, vy - 0.06)], n=5),
                 blob([(vx - 0.03, vy - 0.04), (vx + 0.03, vy - 0.05), (vx + 0.02, vy + 0.04), (vx - 0.02, vy + 0.03)], n=4))
    cv.over('#c8b888', land * mp)
    cv.over('#c0302a', lines([[(vx + 0.02, vy - 0.10), (vx + 0.10, vy - 0.08), (vx + 0.14, vy - 0.11)], [(vx - 0.01, vy - 0.08), (vx - 0.12, vy - 0.06), (vx - 0.14, vy - 0.10)],
                              [(vx + 0.02, vy - 0.10), (vx + 0.01, vy + 0.0)]], 0.004) * mp * 0.9)
    cv.over('#c0302a', ells([(vx + 0.14, vy - 0.11, 0.006, 0.006), (vx - 0.14, vy - 0.10, 0.006, 0.006), (vx + 0.01, vy, 0.006, 0.006)]))
    fl = poly([(XMIN - 0.1, 1.02), (XMAX + 0.1, 1.02), (vx + 0.32, vy + 0.22), (vx - 0.32, vy + 0.22)])
    cv.over(vgrad('#9a7a5a', '#5a4030', vy + 0.2, 1.0), fl)
    tab = poly([(vx - 0.06, vy + 0.26), (vx + 0.06, vy + 0.26), (vx + 0.30, 0.86), (vx - 0.30, 0.86)])
    shp(cv, tab, vgrad('#a87a4a', '#7a4e2a', vy + 0.26, 0.86), bv=0.008, gl=0.3, sh=0.5, grad=0)
    shp(cv, poly([(vx - 0.30, 0.86), (vx + 0.30, 0.86), (vx + 0.30, 0.90), (vx - 0.30, 0.90)]), '#5a3a20', bv=0.004, sh=0.2)
    sh_ = []
    for k in range(9):
        t = (k + 0.5) / 9.0
        y = vy + 0.27 + (0.85 - vy - 0.27) * t
        hw = 0.06 + 0.24 * t
        for sg in (-1, 1):
            x = vx + sg * hw * (0.35 + 0.3 * cv.rng.random())
            sh_.append([(x - 0.012 * t, y + 0.006), (x + 0.016 * t, y - 0.012 * t)])
    shp(cv, lines(sh_, 0.006), '#e8c050', bv=0.002, gl=0.4, sh=0.2, ol=0.35)
    for (x, b, s, d) in ((0.12, 0.94, 0.40, 1), (0.30, 0.80, 0.30, 1), (0.70, 0.80, 0.30, -1), (0.88, 0.94, 0.40, -1), (0.42, 0.66, 0.20, 1)):
        o = P(cv, x, b, s, d, '#f4f4f0', ('light', 'pale')[int(x * 10) % 2], hat=('hair', 'curls', 'bun', 'hair', 'curls')[int(x * 10) % 5], hatc='#4a3020',
              hairc=('#4a3020', '#8a6a4a', '#2a1a10')[int(x * 10) % 3], hand=(x + d * s * 0.3, b - s * 0.48), legc='#3a3a40')
        hx, hy = o['hand']
        shp(cv, line([(hx - 0.01, hy + 0.01), (hx + 0.01 * d, hy - 0.04)], 0.008), '#e8c050', bv=0.002, sh=0.2)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_ecopoiesis_test_beds():
    cv = Canvas(88224)
    K.surface(cv, 'mars', horizon=0.48)
    for (x, y, s) in ((0.16, 0.56, 0.035), (0.82, 0.54, 0.03), (0.92, 0.62, 0.04), (0.28, 0.52, 0.025)):
        shp(cv, rect(x - s * 0.5, y - s, x + s * 0.5, y), '#a8b0b8', bv=s * 0.2, gl=0.5, sh=0.4)
        cv.over('#6ab04a', ell(x, y - s, s * 0.45, s * 0.15))
    for _ in range(14):
        x, y = cv.rng.random(), 0.62 + 0.34 * cv.rng.random()
        r = 0.01 + 0.02 * cv.rng.random()
        shp(cv, ell(x, y, r * 1.4, r), '#8a3e22', bv=r * 0.5, gl=0.2, sh=0.4, ol=0.4)
    cv.mul(ell(0.5, 0.82, 0.22, 0.05, soft=3), 0.4)
    body = rect(0.40, 0.44, 0.60, 0.84)
    shp(cv, body, hgrad('#e4eaf0', '#626c78', 0.40, 0.60), bv=0.03, gl=0.6, sh=0.55, ol=0.65, grad=0)
    cv.mul(lines([[(0.40, y), (0.60, y + 0.03)] for y in np.arange(0.64, 0.86, 0.03)], 0.008) * body, 0.45)
    soil = blob([(0.22, 0.84), (0.36, 0.76), (0.50, 0.79), (0.64, 0.76), (0.78, 0.84), (0.62, 0.90), (0.38, 0.90)], n=5)
    shp(cv, soil, '#b04e2a', bv=0.02, gl=0.1, sh=0.2, ol=0.4)
    texture(cv, soil, 0.25, 40, 0.45)
    shp(cv, rect(0.37, 0.42, 0.63, 0.47), '#9aa4ae', bv=0.008, gl=0.7, sh=0.35)
    dm = ell(0.5, 0.425, 0.13, 0.17) * band(-1, 0.43)
    cv.over('#203028', dm * 0.55)
    film = ell(0.5, 0.40, 0.11, 0.04)
    shp(cv, film, '#4fb040', bv=0.01, gl=0.3, sh=0, ol=0.3)
    cv.add('#c8f8a0', film * np.clip((noise(cv.rng, 60, 2) - 0.55) * 4, 0, 1) * 0.7)
    cv.add('#e8f6ff', dm * 0.18)
    cv.add('#ffffff', ell(0.45, 0.32, 0.03, 0.05, soft=2) * dm * 0.7)
    edge_glow(cv, dm, '#e8f6ff', 0.01, 0.8)
    shp(cv, line([(0.60, 0.46), (0.68, 0.22)], 0.01), '#9aa4b0', bv=0.003, sh=0.25)
    shp(cv, ell(0.68, 0.21, 0.018, 0.018), '#ff6a4a', bv=0.006, gl=0.8, sh=0.1)
    return fin(cv, 'copper')


@reg()
def hz_pioneer_strain_library():
    cv = Canvas(88225)
    K.interior(cv, '#0e2236', '#2e6080')
    shp(cv, sub(rect(0.06, 0.06, 0.94, 0.94), rect(0.12, 0.12, 0.88, 0.88)), '#9aa8b4', bv=0.02, gl=0.5, sh=0.5)
    cv.add('#cfe8ff', vmask(0.5, 0.12) * rect(0.12, 0.12, 0.88, 0.88) * 0.15)
    cols = ['#5ab84a', '#f08a2a', '#9a9a9a', '#5ab84a', '#e86a2a', '#7a8a8a']
    for (y, off) in ((0.46, 0), (0.82, 3)):
        for k in range(6):
            x = 0.20 + k * 0.12
            tb = rrect(x - 0.035, y - 0.30, x + 0.035, y - 0.02, 0.035)
            shp(cv, tb, '#d8eaf4', bv=0.01, gl=0.6, sh=0.4, ol=0.6)
            gm = poly([(x - 0.032, y - 0.04 - 0.10), (x + 0.032, y - 0.04 - 0.16), (x + 0.032, y - 0.03), (x - 0.032, y - 0.03)]) * tb
            cv.over(cols[(k + off) % 6], gm * 0.95)
            cv.add('#ffffff', gm * np.clip((noise(cv.rng, 80, 1) - 0.6) * 4, 0, 1) * 0.4)
            shp(cv, rect(x - 0.04, y - 0.33, x + 0.04, y - 0.27), ('#3a7ad8', '#f2f2f2', '#d83a3a')[(k + off) % 3], bv=0.008, gl=0.6, sh=0.2)
            cv.add('#ffffff', rect(x - 0.022, y - 0.26, x - 0.012, y - 0.06, soft=1.2) * 0.45)
        shp(cv, rect(0.12, y - 0.02, 0.88, y + 0.025), '#b8c4d0', bv=0.008, gl=0.6, sh=0.45)
        shp(cv, rect(0.12, y - 0.16, 0.88, y - 0.145), '#b8c4d0', bv=0.004, gl=0.6, sh=0.2)
    fr = np.clip((noise(cv.rng, 30, 3) - 0.48) * 3, 0, 1)
    edgef = np.clip(1 - rect(0.20, 0.20, 0.80, 0.80, soft=40), 0, 1)
    cv.over('#f4faff', fr * edgef * 0.55)
    for _ in range(14):
        glint(cv, 0.12 + 0.76 * cv.rng.random(), 0.12 + 0.76 * cv.rng.random(), 0.02, '#ffffff', 0.5)
    return fin(cv, 'steel')


# ==================================================================================== CC  the Cloud
def rose_halves(cx, cy, r, n=12, inner=0.30, ky=1.0, short=0.66):
    """A compass rose of n points (long and short alternating), split into lit and shaded halves."""
    lit, dark = [], []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        L = r if i % 2 == 0 else r * short
        tip = (cx + L * math.cos(a), cy + L * math.sin(a) * ky)
        s0 = (cx + r * inner * math.cos(a - math.pi / n), cy + r * inner * math.sin(a - math.pi / n) * ky)
        s1 = (cx + r * inner * math.cos(a + math.pi / n), cy + r * inner * math.sin(a + math.pi / n) * ky)
        lit.append([tip, s0, (cx, cy)])
        dark.append([tip, s1, (cx, cy)])
    return polys(lit), polys(dark)


def rain_gauge(cv, cx, top, bot, w, col='#3a3c42', band_c='#5a5c62'):
    """Cylindrical iron rain gauge: body, bands and the open top."""
    body = union(rect(cx - w / 2, top, cx + w / 2, bot), ell(cx, bot, w / 2, w * 0.14))
    shp(cv, body, hgrad(lighten(col, 0.35), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.55, sh=0.5, ol=0.65, grad=0)
    for y in (top + (bot - top) * 0.3, top + (bot - top) * 0.7):
        cv.over(band_c, band(y - 0.006, y + 0.006) * body * 0.8)
    shp(cv, ring(cx, top, w / 2, w * 0.14, mw(0.014, 0.006)), lighten(col, 0.3), bv=0.004, gl=0.6, sh=0.1, ol=0.5)
    cv.over('#141418', ell(cx, top, w / 2 - 0.006, w * 0.14 - 0.004))
    cv.add('#8ab8e0', ell(cx, top + w * 0.03, w * 0.3, w * 0.06) * 0.35)


def weather_balloon(cv, x, y, r, box_y, col='#f6f4f0', box='#f2f2ee', boxc='#ff8a2a', arcs=True, d=1):
    neck = poly([(x - r * 0.18, y + r * 0.92), (x + r * 0.18, y + r * 0.92), (x + r * 0.06, y + r * 1.22), (x - r * 0.06, y + r * 1.22)])
    shp(cv, union(ell(x, y, r, r * 1.04), neck), col, bv=r * 0.4, gl=0.6, sh=0.35, ol=0.55)
    cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.4, r * 0.25, r * 0.18, soft=3) * 0.6)
    shp(cv, line([(x, y + r * 1.22), (x, box_y)], mw(0.008, 0.003)), '#5a5a5a', bv=0.002, sh=0.15, ol=0.3)
    bw = max(r * 0.32, 0.03)
    shp(cv, rect(x - bw / 2, box_y, x + bw / 2, box_y + bw * 1.1), box, bv=bw * 0.15, gl=0.4, sh=0.35, ol=0.6)
    cv.over(boxc, rect(x - bw / 2, box_y + bw * 0.35, x + bw / 2, box_y + bw * 0.6))
    if arcs:
        radio_arcs(cv, x + d * bw * 0.6, box_y + bw * 0.55, bw * 0.7, bw * 0.7, -40 if d > 0 else 140, 40 if d > 0 else 220, n=3, col='#ff9a3a')


def molecule3(cv, x, y, r, ang, c0, c1, bent=True):
    """A centre sphere and two smaller spheres joined to it (bent or straight)."""
    spread = 58 if bent else 90
    bonds = Z()
    pts = []
    for sg in (-1, 1):
        a = math.radians(ang + 90 + sg * spread)
        px, py = x + r * 1.55 * math.cos(a), y + r * 1.55 * math.sin(a)
        pts.append((px, py))
        bonds = union(bonds, line([(x, y), (px, py)], r * 0.35))
    shp(cv, bonds, '#e8eef4', bv=r * 0.1, gl=0.5, sh=0.3, ol=0.45)
    for (px, py) in pts:
        shp(cv, ell(px, py, r * 0.72), c1, bv=r * 0.35, gl=0.7, sh=0.35, ol=0.55)
    shp(cv, ell(x, y, r), c0, bv=r * 0.45, gl=0.7, sh=0.4, ol=0.55)


def sphere(cv, cx, cy, r, colfield, light=(-0.6, -0.55, 0.6), amb=0.12):
    disc = ell(cx, cy, r, soft=1.2)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lx, ly, lz = light
    n_ = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((dx * lx + dy * ly + dz * lz) / n_, 0, 1)
    shade = amb + (1 - amb) * lam
    cv.over(np.clip(colfield * shade[..., None], 0, 1), disc)
    return disc, lam


def front_line(cv, pts, kind, col, w, size):
    """A weather-map front along pts: 'cold' = line with triangles, 'warm' = line with half discs (on the left side)."""
    P_ = cr(pts, 8, closed=False)
    m = line(P_, w)
    L = [0.0]
    for i in range(1, len(P_)):
        L.append(L[-1] + math.hypot(P_[i][0] - P_[i - 1][0], P_[i][1] - P_[i - 1][1]))
    marks = []
    s = size * 1.2
    while s < L[-1] - size:
        j = max(1, min(len(P_) - 1, next(k for k in range(len(L)) if L[k] >= s)))
        (x0, y0), (x1, y1) = P_[j - 1], P_[j]
        ln = math.hypot(x1 - x0, y1 - y0) or 1e-6
        tx, ty = (x1 - x0) / ln, (y1 - y0) / ln
        nx, ny = ty, -tx
        if kind == 'cold':
            marks.append(poly([(x0 - tx * size * 0.8, y0 - ty * size * 0.8), (x0 + tx * size * 0.8, y0 + ty * size * 0.8), (x0 + nx * size * 1.3, y0 + ny * size * 1.3)]))
        else:
            marks.append(ell(x0, y0, size * 0.85) * np.clip(((XN - x0) * nx + (YN - y0) * ny) * 400, 0, 1))
        s += size * 3.0
    m = union(m, *marks)
    shp(cv, m, col, bv=0.004, gl=0.4, sh=0.25, ol=0.5, ow=0.005)
    return m


@reg()
def hz_tech_wind_rose():
    cv = Canvas(88301)
    parch(cv, '#3e6ea8', '#e0f0ff', 0.3)
    disc = ell(0.5, 0.52, 0.42)
    shp(cv, disc, '#e6d2a8', bv=0.04, gl=0.3, sh=0.6, ol=0.7)
    texture(cv, disc, 0.18, 22, 0.45)
    shp(cv, ring(0.5, 0.52, 0.37, 0.37, 0.014), '#c8b088', bv=0.006, depth=-1.0, gl=0.2, sh=0, ol=0.3)
    lit, dark = rose_halves(0.5, 0.52, 0.35)
    shp(cv, lit, '#f6ecd2', bv=0.008, depth=-0.6, gl=0.3, sh=0, ol=0.5)
    shp(cv, dark, '#a8875a', bv=0.008, depth=-0.6, gl=0.2, sh=0, ol=0.5)
    shp(cv, ell(0.5, 0.52, 0.045), '#c8843a', bv=0.02, gl=0.8, sh=0.3, ol=0.55)
    shp(cv, poly([(0.5, 0.08), (0.445, 0.19), (0.5, 0.165), (0.555, 0.19)]), '#d8903a', bv=0.01, gl=0.8, sh=0.45, ol=0.6)
    return fin(cv, 'azure')


@reg()
def hz_tech_rain_gauges():
    cv = Canvas(88302)
    parch(cv, '#4a5a6c', '#d8e8f8', 0.3)
    ped = union(rect(0.28, 0.62, 0.72, 0.92), poly([(0.26, 0.62), (0.32, 0.56), (0.68, 0.56), (0.74, 0.62)]))
    shp(cv, ped, '#a8a8aa', bv=0.02, gl=0.25, sh=0.6, ol=0.65)
    texture(cv, ped, 0.2, 24, 0.45)
    shp(cv, rect(0.34, 0.68, 0.66, 0.86), '#9a9a9c', bv=0.008, depth=-0.8, gl=0.1, sh=0, ol=0.35)
    rain_gauge(cv, 0.5, 0.28, 0.58, 0.26)
    for (x, y, s) in ((0.44, 0.10, 0.07), (0.57, 0.16, 0.06), (0.50, 0.04 + 0.12, 0.0)):
        if s:
            shp(cv, X.drop(x, y, s), '#4a9ae0', bv=s * 0.25, gl=0.8, sh=0.25, ol=0.5)
    cv.add('#cfe8ff', union(arc(0.5, 0.29, 0.06, 0.016, 180, 360, 0.006), ell(0.47, 0.25, 0.008, 0.012), ell(0.53, 0.245, 0.007, 0.011)) * 0.8)
    return fin(cv, 'azure')


@reg()
def hz_tech_climatology():
    cv = Canvas(88303)
    parch(cv, '#2a4a7a', '#c8e0ff', 0.3)
    shp(cv, union(rect(0.47, 0.80, 0.53, 0.88), ell(0.5, 0.90, 0.17, 0.04)), '#c89a40', bv=0.012, gl=0.6, sh=0.5)
    K.planet(cv, 0.5, 0.46, 0.33, 'earth')
    disc = ell(0.5, 0.46, 0.33)
    for (dy, c) in ((-0.17, '#5aa8ff'), (-0.04, '#f0c040'), (0.10, '#ff4a2a')):
        pts = [(0.5 + 0.34 * t, 0.46 + dy + 0.025 * math.sin(t * 9 + dy * 20)) for t in np.linspace(-1, 1, 30)]
        lm = line(pts, 0.022) * disc
        cv.glow(lm, c, 0.01, 0.5)
        shp(cv, lm, c, bv=0.005, gl=0.5, sh=0.2, ol=0.45)
    for (cx_, cy_, a0, a1) in ((0.40, 0.66, 300, 210), (0.62, 0.62, 330, 240)):
        am = arc(cx_, cy_, 0.10, 0.05, a1, a0, 0.016)
        ex, ey = cx_ + 0.10 * math.cos(math.radians(a1)), cy_ + 0.05 * math.sin(math.radians(a1))
        head = poly([(ex - 0.03, ey - 0.02), (ex - 0.005, ey + 0.035), (ex + 0.025, ey - 0.005)])
        shp(cv, union(am, head), '#ffffff', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    shp(cv, arc(0.5, 0.46, 0.38, 0.38, 100, 260, 0.022), '#d8a848', bv=0.008, gl=0.7, sh=0.35, ol=0.55)
    return fin(cv, 'azure')


@reg()
def hz_tech_upper_air_soundings():
    cv = Canvas(88304)
    field(cv, '#04103a', '#3a6ab8')
    K.stars(cv, 25, region=lambda x, y: y < 0.3)
    K.limb(cv, 'earth', y=0.84, r=1.3)
    cv.add('#8ac8ff', np.clip(1 - np.abs(YN - 0.84) / 0.05, 0, 1) * 0.35)
    weather_balloon(cv, 0.44, 0.30, 0.19, 0.66)
    return fin(cv, 'azure')


@reg()
def hz_tech_atmospheric_chemistry():
    cv = Canvas(88305)
    K.interior(cv, '#1c2838', '#5a7a9a')
    fl = union(ell(0.5, 0.68, 0.23, 0.22), rect(0.455, 0.30, 0.545, 0.52))
    shp(cv, fl, '#d8eaf4', bv=0.03, gl=0.7, sh=0.55, ol=0.7)
    sp = [(0.5 + 0.13 * t * math.cos(t * 10), 0.70 + 0.10 * t * math.sin(t * 10)) for t in np.linspace(0.05, 1.0, 40)]
    wisp = ribbon(sp, 0.01, 0.05, soft=2.0) * ndi.minimum_filter(fl, size=7)
    cv.over('#6a6e78', blur(wisp, 0.006) * 0.85)
    cv.add('#ffffff', ell(0.42, 0.62, 0.04, 0.07, soft=2) * 0.5)
    shp(cv, rect(0.44, 0.24, 0.56, 0.31), '#c8d4dc', bv=0.01, gl=0.6, sh=0.3)
    shp(cv, rect(0.56, 0.255, 0.66, 0.29), '#3a6ab8', bv=0.008, gl=0.6, sh=0.3)
    shp(cv, rect(0.48, 0.17, 0.52, 0.25), '#c8d4dc', bv=0.006, gl=0.6, sh=0.2)
    molecule3(cv, 0.22, 0.24, 0.05, 10, '#3a7ae8', '#7ab0ff', bent=True)
    molecule3(cv, 0.78, 0.18, 0.045, -20, '#5a5e68', '#f2f4f8', bent=False)
    molecule3(cv, 0.80, 0.44, 0.04, 30, '#3a7ae8', '#f2f4f8', bent=True)
    return fin(cv, 'azure')


@reg()
def hz_tech_solar_geoengineering():
    cv = Canvas(88306)
    K.space(cv, '#060a1e', nstars=60)
    K.planet(cv, 0.58, 0.62, 0.36, 'earth')
    region = np.clip(1.0 - ((XN - 0.40) * 0.8 + (YN - 0.44) * 0.8 + 0.25) * 3.0, 0, 1)
    cv.over('#f6faff', ell(0.58, 0.62, 0.36) * region * 0.5)
    shell = sub(ell(0.58, 0.62, 0.405, 0.405), ell(0.58, 0.62, 0.375, 0.375)) * region
    cv.glow(shell, '#ffffff', 0.012, 0.5)
    cv.over('#ffffff', blur(shell, 0.004) * 0.85)
    for k in range(3):
        o = -0.10 + 0.10 * k
        a = (0.06 + o * 0.7, 0.08 - o * 0.7)
        hit = (0.31 + o * 0.62, 0.36 - o * 0.70)
        back = (hit[0] - 0.16, hit[1] + 0.02 - 0.06 * k)
        rm = union(line([a, hit], 0.016), line([hit, back], 0.016))
        cv.glow(rm, '#ffd060', 0.012, 0.6)
        shp(cv, rm, '#ffd860', bv=0.004, gl=0.6, sh=0.1, ol=0.3)
        dx_, dy_ = back[0] - hit[0], back[1] - hit[1]
        ln = math.hypot(dx_, dy_)
        ux, uy = dx_ / ln, dy_ / ln
        shp(cv, poly([(back[0] + ux * 0.03, back[1] + uy * 0.03), (back[0] - uy * 0.025, back[1] + ux * 0.025), (back[0] + uy * 0.025, back[1] - ux * 0.025)]), '#ffd860', bv=0.004, gl=0.6, sh=0.1, ol=0.3)
    return fin(cv, 'azure')


@reg()
def hz_tech_planetary_climate_engineering():
    cv = Canvas(88307)
    K.space(cv, '#080a1a', nstars=70)
    cx, cy, r = 0.5, 0.5, 0.37
    col = full3('#c8643a')
    n = noise(cv.rng, 7, 4)
    col = col * (0.85 + 0.3 * n[..., None])
    t = np.clip((YN - (cy - 0.04)) / 0.14 + (n - 0.5) * 1.6, 0, 1)
    col = col * (1 - t[..., None]) + C('#5a9a42') * (0.75 + 0.5 * n[..., None]) * t[..., None]
    sea = np.clip((noise(cv.rng, 4, 3) - 0.5) * 6, 0, 1) * np.clip((YN - cy - 0.06) / 0.10, 0, 1)
    col = col * (1 - sea[..., None]) + C('#2a6ab8') * sea[..., None]
    cap = np.clip((cy - r * 0.80 - YN) / 0.03 + (n - 0.5), 0, 1)
    col = col * (1 - cap[..., None]) + C('#f4f0ea') * cap[..., None]
    disc, lam = sphere(cv, cx, cy, r, col)
    cv.add('#ffffff', disc * np.clip((noise(cv.rng, 12, 2) - 0.62) * 4, 0, 1) * np.clip((YN - cy) / 0.2, 0, 1) * 0.5)
    cv.glow(ring(cx, cy, r + 0.006, r + 0.006, 0.01), '#9ad0ff', 0.02, 0.8)
    cv.add('#cfe8ff', ring(cx, cy, r + 0.004, r + 0.004, 0.008) * 0.8)
    return fin(cv, 'azure')


@reg()
def hz_square_of_the_winds():
    cv = Canvas(88311)
    cv.fill(vgrad('#d8ccb0', '#ece4d0', 0.0, 1.0))
    texture(cv, Z() + 1, 0.12, 20, 0.45)
    vx, vy = 0.5, -0.9
    segs = [[(vx + (x - vx) * 0.0, vy), (x, 1.05)] for x in np.arange(-0.6, 1.7, 0.09)]
    segs = [[(vx + (x - vx) * ((0.16 - vy) / (1.05 - vy)), 0.16), (x, 1.05)] for x in np.arange(-0.8, 1.9, 0.09)]
    y, dy = 0.17, 0.035
    while y < 1.05:
        segs.append([(XMIN, y), (XMAX, y)])
        y += dy
        dy *= 1.12
    cv.mul(lines(segs, 0.004), 0.22)
    for k, x in enumerate(np.arange(-0.04, 1.06, 0.14)):
        c = ('#e8c890', '#f2e6d0', '#d8a878', '#ece0c4')[k % 4]
        shp(cv, rect(x, 0.02, x + 0.13, 0.17), c, bv=0.006, gl=0.15, sh=0.3)
        det(cv, rects([(x + 0.02, 0.06, x + 0.05, 0.10), (x + 0.08, 0.06, x + 0.11, 0.10)]), '#4a4a50', ol=0.3)
        shp(cv, rect(x - 0.005, -0.02, x + 0.135, 0.03), '#b0583c', bv=0.004, sh=0.2)
    for x in (0.10, 0.90):
        K.tree(cv, x, 0.36, 0.20, 'round', '#4a8a3a', '#5a4030')
    cx, cy, R = 0.5, 0.62, 0.40
    ky = 0.62
    shp(cv, ell(cx, cy, R + 0.03, (R + 0.03) * ky), '#a8946c', bv=0.01, depth=-0.8, gl=0.1, sh=0, ol=0.4)
    shp(cv, ell(cx, cy, R, R * ky), '#e8dcc0', bv=0.006, gl=0.1, sh=0, ol=0.3)
    lit, dark = rose_halves(cx, cy, R * 0.96, ky=ky)
    shp(cv, lit, '#f4ead4', bv=0.006, depth=-0.6, gl=0.2, sh=0, ol=0.45)
    shp(cv, dark, '#8a7450', bv=0.006, depth=-0.6, gl=0.2, sh=0, ol=0.45)
    shp(cv, ell(cx, cy, 0.04, 0.04 * ky), '#c88a3a', bv=0.012, gl=0.8, sh=0.2)
    shp(cv, poly([(cx, cy - R * ky - 0.035), (cx - 0.03, cy - R * ky + 0.02), (cx + 0.03, cy - R * ky + 0.02)]), '#d8903a', bv=0.006, gl=0.8, sh=0.3)
    tiny(cv, 0.84, 0.94, 0.16, '#6a3a2a', SKIN['olive'], d=-1, robe=True)
    return fin(cv, 'bronze')


@reg()
def hz_rain_gauge_station():
    cv = Canvas(88312)
    sky2(cv, '#5a6470', '#a8b0b8', horizon=0.30, clouds=0.4)
    wl = rect(XMIN, 0.16, XMAX, 0.56)
    shp(cv, wl, '#9a948a', bv=0.006, gl=0.1, sh=0.2)
    texture(cv, wl, 0.2, 22, 0.45)
    ar = Z()
    for x in np.arange(-0.04, 1.08, 0.16):
        ar = union(ar, rect(x - 0.05, 0.32, x + 0.05, 0.56), ell(x, 0.32, 0.05, 0.05))
    det(cv, ar, '#2e2c2a', ol=0.4)
    shp(cv, rect(XMIN, 0.12, XMAX, 0.17), '#6a645a', bv=0.006, sh=0.3)
    K.land(cv, '#7a7a76', 0.56, haze_col=None)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.62, 0.70, 0.80, 0.93)] + [[(x, 0.56), (0.5 + (x - 0.5) * 2.2, 1.02)] for x in np.arange(-0.1, 1.15, 0.1)], 0.004), 0.3)
    for (x, y, rx) in ((0.18, 0.86, 0.12), (0.80, 0.78, 0.10), (0.62, 0.92, 0.08)):
        cv.over('#a8b8c8', ell(x, y, rx, rx * 0.25) * 0.7)
        cv.add('#ffffff', ring(x + 0.02, y, rx * 0.4, rx * 0.12, 0.004) * 0.6)
    ped = rect(0.39, 0.62, 0.61, 0.88)
    shp(cv, ped, '#b8b4aa', bv=0.012, gl=0.2, sh=0.5)
    shp(cv, rect(0.37, 0.60, 0.63, 0.64), '#c8c4ba', bv=0.008, gl=0.3, sh=0.3)
    rain_gauge(cv, 0.5, 0.38, 0.60, 0.15)
    rain(cv, 160, XMIN, XMAX, -0.05, 1.0, L=0.07, ang=10, col='#e6eef6', a=0.45)
    return fin(cv, 'bronze')


def hanok_roof(cv, x0, x1, eave_y, ridge_y, col='#5a6a64', lift=0.07, thick=0.04):
    """Curved Korean tiled roof with upturned eaves."""
    w = x1 - x0
    pts = [(x0 - w * 0.02, eave_y - lift), (x0 + w * 0.10, eave_y - lift * 0.15), (x0 + w * 0.5, eave_y), (x1 - w * 0.10, eave_y - lift * 0.15),
           (x1 + w * 0.02, eave_y - lift), (x1 - w * 0.12, ridge_y + (eave_y - ridge_y) * 0.25), (x1 - w * 0.22, ridge_y), (x0 + w * 0.22, ridge_y),
           (x0 + w * 0.12, ridge_y + (eave_y - ridge_y) * 0.25)]
    m = poly(cr(pts, 6), soft=0.8)
    shp(cv, m, col, bv=0.012, gl=0.35, sh=0.45, ol=0.6)
    cv.mul(lines([[(x0 + w * k / 30.0, ridge_y + 0.01), (x0 + w * k / 30.0 + (k / 30.0 - 0.5) * w * 0.06, eave_y)] for k in range(1, 30)], mw(0.004, 0.002)) * m, 0.3)
    shp(cv, rect(x0 + w * 0.20, ridge_y - 0.02, x1 - w * 0.20, ridge_y + 0.012), darken(col, 0.25), bv=0.006, gl=0.3, sh=0.2)
    cv.add('#ffffff', m * vmask(ridge_y + 0.04, ridge_y) * 0.12)
    return m


def gauge_stand(cv, cx, top, bot, w, col='#b4b0a4'):
    shp(cv, rect(cx - w / 2, top, cx + w / 2, bot), col, bv=0.012, gl=0.2, sh=0.5)
    texture(cv, rect(cx - w / 2, top, cx + w / 2, bot), 0.15, 30, 0.45)
    shp(cv, rect(cx - w * 0.56, top - 0.02, cx + w * 0.56, top + 0.01), lighten(col, 0.08), bv=0.008, gl=0.3, sh=0.3)
    det(cv, rect(cx - w * 0.36, top + (bot - top) * 0.2, cx + w * 0.36, bot - (bot - top) * 0.2), darken(col, 0.12), bv=0.004, depth=-0.8, ol=0.35)
    cv.mul(union(arc(cx, top + (bot - top) * 0.5, w * 0.2, (bot - top) * 0.18, 0, 360, 0.004), line([(cx - w * 0.3, top + (bot - top) * 0.5), (cx + w * 0.3, top + (bot - top) * 0.5)], 0.003)), 0.35)


@reg(splash=True)
def hz_joseon_rain_gauge_network():
    cv = Canvas(88313)
    if SPL:
        return _joseon_splash(cv)
    sky2(cv, '#8aa4b0', '#dce4e0', horizon=0.40, clouds=0.3)
    K.hills(cv, 0.22, '#7a9a80', amp=0.05)
    cv.over('#e6ece8', vmask(0.36, 0.20) * band(0.18, 0.40) * 0.4)
    shp(cv, rect(XMIN, 0.30, XMAX, 0.54), '#f2ece0', bv=0.004, sh=0.2)
    cv.mul(lines([[(x, 0.32), (x, 0.52)] for x in np.arange(-0.2, 1.2, 0.04)] + [[(XMIN, y), (XMAX, y)] for y in np.arange(0.33, 0.52, 0.04)], 0.004) * rect(XMIN, 0.30, XMAX, 0.54), 0.3)
    shp(cv, rects([(x - 0.025, 0.28, x + 0.025, 0.56) for x in (0.06, 0.30, 0.70, 0.94)]), '#b0302a', bv=0.008, gl=0.3, sh=0.4)
    cv.over('#3a8a6a', rect(XMIN, 0.27, XMAX, 0.30))
    cv.over('#d84a3a', rect(XMIN, 0.285, XMAX, 0.292))
    hanok_roof(cv, -0.08, 1.08, 0.30, 0.10, col='#5a6a64', lift=0.07)
    shp(cv, rect(XMIN, 0.54, XMAX, 0.60), '#c8c0b0', bv=0.006, gl=0.2, sh=0.3)
    K.land(cv, '#b8b0a0', 0.60, haze_col=None)
    gauge_stand(cv, 0.5, 0.64, 0.90, 0.28)
    rain_gauge(cv, 0.5, 0.38, 0.64, 0.14, col='#2e3034')
    rain(cv, 70, XMIN, XMAX, 0.0, 1.0, L=0.06, ang=8, col='#eef4f8', a=0.35)
    return fin(cv, 'gold', 'gold')


def _joseon_splash(cv):
    sky2(cv, '#8aa0a8', '#dce4e0', horizon=0.40, clouds=0.4)
    K.hills(cv, 0.18, '#7a9a80', amp=0.05)
    K.hills(cv, 0.24, '#6a8a70', amp=0.04)
    cv.over('#e8eeea', band(0.10, 0.36) * 0.45)
    shp(cv, rect(XMIN, 0.30, XMAX, 0.56), '#f2ece0', bv=0.004, sh=0.2)
    cv.mul(lines([[(x, 0.33), (x, 0.54)] for x in np.arange(-0.3, 1.3, 0.03)] + [[(XMIN, y), (XMAX, y)] for y in np.arange(0.34, 0.54, 0.03)], 0.002) * rect(XMIN, 0.30, XMAX, 0.56), 0.3)
    xs = np.arange(-0.18, 1.25, 0.20)
    shp(cv, rects([(x - 0.018, 0.27, x + 0.018, 0.58) for x in xs]), '#b0302a', bv=0.006, gl=0.3, sh=0.4)
    cv.over('#3a8a6a', rect(XMIN, 0.26, XMAX, 0.29))
    cv.over('#d84a3a', rect(XMIN, 0.274, XMAX, 0.280))
    hanok_roof(cv, XMIN - 0.05, XMAX + 0.05, 0.28, 0.06, col='#5a6a64', lift=0.06)
    shp(cv, rect(XMIN, 0.56, XMAX, 0.62), '#c8c0b0', bv=0.004, gl=0.2, sh=0.3)
    K.land(cv, '#a8a294', 0.62, haze_col=None)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.68, 0.76, 0.86)] + [[(x, 0.62), (0.5 + (x - 0.5) * 1.8, 1.02)] for x in np.arange(-0.4, 1.5, 0.1)], 0.002), 0.25)
    for (x, y, rx) in ((0.10, 0.86, 0.12), (0.82, 0.80, 0.10), (1.10, 0.92, 0.10)):
        cv.over('#b8c4cc', ell(x, y, rx, rx * 0.22) * 0.6)
    shp(cv, rect(0.96, 0.50, 1.16, 0.53), '#5a3a22', bv=0.004, sh=0.3)
    shp(cv, rects([(0.97, 0.53, 0.98, 0.58), (1.14, 0.53, 1.15, 0.58)]), '#5a3a22', bv=0.002, sh=0.2)
    o = P(cv, 1.08, 0.66, 0.26, -1, '#f2f0ea', 'light', hat='broad', hatc='#141416', robe=0.0, hand=(1.02, 0.50), hand2=(1.05, 0.52))
    shp(cv, poly([(0.99, 0.495), (1.05, 0.49), (1.06, 0.505), (1.00, 0.512)]), '#f4ecd0', bv=0.002, sh=0.2)
    gauge_stand(cv, 0.5, 0.66, 0.90, 0.20)
    rain_gauge(cv, 0.5, 0.46, 0.66, 0.10, col='#2e3034')
    o = P(cv, 0.36, 0.94, 0.42, 1, '#f4f2ec', 'light', hat='broad', hatc='#141416', robe=0.0, robec='#e8e6de', hand=(0.48, 0.44), hand2=(0.44, 0.52), sash='#2a2a2a')
    shp(cv, line([(0.49, 0.38), (0.505, 0.60)], 0.008), '#c8a060', bv=0.002, gl=0.3, sh=0.2)
    cv.mul(lines([[(0.492 + 0.0007 * k * 2, 0.40 + 0.02 * k), (0.502 + 0.0007 * k * 2, 0.40 + 0.02 * k)] for k in range(10)], 0.002), 0.5)
    rain(cv, 260, XMIN, XMAX, -0.05, 1.0, L=0.06, ang=8, col='#eef4f8', a=0.35)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_climatological_station():
    cv = Canvas(88314)
    sky2(cv, '#6aa0d8', '#e2eef4', horizon=0.64, clouds=0.3)
    K.land(cv, '#6aa04a', 0.66, haze_col='#dcecd8', haze=0.3)
    grass(cv, -0.05, 1.05, 0.70, 0.98, 50, 0.03, '#4a8034')
    shp(cv, rects([(0.33, 0.56, 0.355, 0.90), (0.645, 0.56, 0.67, 0.90), (0.38, 0.56, 0.40, 0.86), (0.60, 0.56, 0.62, 0.86)]), '#f2f0ea', bv=0.005, gl=0.3, sh=0.4)
    box = rect(0.30, 0.30, 0.70, 0.58)
    shp(cv, box, '#f6f4ee', bv=0.012, gl=0.3, sh=0.5)
    cv.mul(lines([[(0.32, y), (0.68, y + 0.012)] for y in np.arange(0.33, 0.57, 0.022)], 0.006) * rect(0.32, 0.31, 0.68, 0.57), 0.3)
    det(cv, rect(0.495, 0.31, 0.505, 0.57), '#c8c4bc')
    shp(cv, rect(0.27, 0.255, 0.73, 0.305), '#f6f4ee', bv=0.008, gl=0.3, sh=0.3)
    shp(cv, rect(0.29, 0.225, 0.71, 0.26), '#ece8e0', bv=0.006, gl=0.3, sh=0.2)
    rain_gauge(cv, 0.84, 0.74, 0.88, 0.08, col='#7a828a')
    shp(cv, rect(0.135, 0.30, 0.155, 0.90), '#5a5a60', bv=0.004, sh=0.3)
    shp(cv, rects([(0.10, 0.395, 0.19, 0.405), (0.14, 0.36, 0.15, 0.44)]), '#5a5a60', bv=0.002, sh=0.2)
    vane = union(line([(0.06, 0.28), (0.24, 0.28)], 0.012), poly([(0.24, 0.28), (0.20, 0.255), (0.20, 0.305)]), poly([(0.06, 0.28), (0.03, 0.25), (0.08, 0.28), (0.03, 0.31)]))
    shp(cv, vane, '#3a3a40', bv=0.004, gl=0.5, sh=0.35)
    shp(cv, ell(0.145, 0.28, 0.014, 0.014), '#c8a040', bv=0.004, gl=0.8, sh=0.1)
    return fin(cv, 'bronze')


def electoral_hat(cv, cx, cy, w):
    """The electoral hat: crimson cap, ermine brim, gold arches and orb."""
    shp(cv, ell(cx, cy - w * 0.25, w * 0.40, w * 0.34) * band(-1, cy - w * 0.02), '#b0202a', bv=w * 0.1, gl=0.3, sh=0.3)
    shp(cv, union(arc(cx, cy - w * 0.05, w * 0.36, w * 0.50, 190, 350, w * 0.07), rect(cx - w * 0.03, cy - w * 0.55, cx + w * 0.03, cy - w * 0.1)), '#f2c440', bv=w * 0.03, gl=0.8, sh=0.2)
    br = rrect(cx - w * 0.52, cy - w * 0.08, cx + w * 0.52, cy + w * 0.14, w * 0.08)
    shp(cv, br, '#f6f2ea', bv=w * 0.06, gl=0.3, sh=0.35, ol=0.6)
    cv.over('#1a1a1a', ells([(cx - w * 0.4 + w * 0.16 * k, cy + w * 0.03 + (0.03 * w if k % 2 else 0), w * 0.025, w * 0.035) for k in range(6)]) * br)
    shp(cv, ell(cx, cy - w * 0.62, w * 0.08, w * 0.08), '#f2c440', bv=w * 0.03, gl=0.8, sh=0.2)
    shp(cv, rects([(cx - w * 0.012, cy - w * 0.80, cx + w * 0.012, cy - w * 0.68), (cx - w * 0.05, cy - w * 0.76, cx + w * 0.05, cy - w * 0.73)]), '#f2c440', bv=w * 0.01, gl=0.8, sh=0.1)


def barometer(cv, x, top, bot, w=0.035, merc=0.45, scale_side=1, brass='#d8a844'):
    plate = rect(x + scale_side * w * 0.6, top + 0.02, x + scale_side * w * 2.2, top + (bot - top) * 0.45) if scale_side > 0 else \
        rect(x - w * 2.2, top + 0.02, x - w * 0.6, top + (bot - top) * 0.45)
    shp(cv, plate, brass, bv=0.006, gl=0.7, sh=0.35, ol=0.55)
    x0p, x1p = (x + w * 0.6, x + w * 2.2) if scale_side > 0 else (x - w * 2.2, x - w * 0.6)
    ticks = [[(x0p + 0.004, y), (x0p + (x1p - x0p) * (0.6 if k % 4 else 0.9), y)] for k, y in enumerate(np.linspace(top + 0.04, top + (bot - top) * 0.42, 13))]
    cv.mul(lines(ticks, 0.0035), 0.6)
    tb = rrect(x - w / 2, top, x + w / 2, bot, w * 0.5)
    shp(cv, tb, '#e6f0f6', bv=w * 0.25, gl=0.7, sh=0.35, ol=0.6)
    cv.over('#9aa2ac', rect(x - w * 0.22, top + (bot - top) * merc, x + w * 0.22, bot - w * 0.5) * tb)
    shp(cv, ell(x, bot, w * 1.3, w * 1.1), brass, bv=w * 0.4, gl=0.7, sh=0.4, ol=0.6)


@reg(splash=True)
def hz_societas_meteorologica_palatina():
    cv = Canvas(88315)
    if SPL:
        return _societas_splash(cv)
    cv.fill(vgrad('#a8bcd8', '#5a7aa0', 0.0, 1.0))
    texture(cv, Z() + 1, 0.1, 10, 0.45)
    board = union(rrect(0.27, 0.24, 0.73, 0.94, 0.03), ell(0.5, 0.26, 0.23, 0.07))
    shp(cv, board, vgrad('#8a5a32', '#5a3418', 0.2, 0.94), bv=0.025, gl=0.4, sh=0.6, ol=0.7, grad=0)
    shp(cv, sub(rrect(0.30, 0.30, 0.70, 0.91, 0.02), rrect(0.32, 0.32, 0.68, 0.89, 0.015)), '#a87444', bv=0.006, gl=0.4, sh=0, ol=0.4)
    cv.mul(union(*[ring(0.5 + sg * 0.15, 0.27, 0.03, 0.022, 0.008) for sg in (-1, 1)]), 0.4)
    barometer(cv, 0.41, 0.34, 0.84, w=0.036, merc=0.40, scale_side=1)
    barometer(cv, 0.63, 0.38, 0.80, w=0.026, merc=0.52, scale_side=-1)
    cv.over('#d83a2a', rect(0.625, 0.38 + 0.42 * 0.52, 0.635, 0.79))
    electoral_hat(cv, 0.5, 0.20, 0.22)
    return fin(cv, 'gold', 'gold')


def _societas_splash(cv):
    cv.fill(vgrad('#c8d4dc', '#a8b8c4', 0.0, 0.7))
    panels = rects([(x, 0.16, x + 0.16, 0.30) for x in np.arange(0.24, 1.25, 0.20)] + [(x, 0.40, x + 0.16, 0.60) for x in np.arange(0.24, 1.25, 0.20)])
    cv.mul(sub(panels, ndi.minimum_filter(panels, size=5)), 0.25)
    cv.add('#ffffff', rect(XMIN, 0.0, XMAX, 0.04) * 0.3)
    wn = rect(-0.20, 0.06, 0.14, 0.82)
    cv.over(vgrad('#9aa4ae', '#c8ccd0', 0.06, 0.4), wn)
    shp(cv, rect(-0.22, 0.30, 0.16, 0.62), '#f2d478', bv=0.004, gl=0.1, sh=0, ol=0.3)
    cv.over('#6a7480', rect(-0.22, 0.26, 0.16, 0.31))
    det(cv, rects([(x, 0.36, x + 0.03, 0.44) for x in np.arange(-0.19, 0.14, 0.06)] + [(x, 0.50, x + 0.03, 0.58) for x in np.arange(-0.19, 0.14, 0.06)]), '#7a8a9a', ol=0.2)
    cv.over('#b8b0a0', rect(-0.22, 0.62, 0.16, 0.82))
    frame = sub(rect(-0.22, 0.04, 0.16, 0.84), rect(-0.20, 0.06, 0.14, 0.82))
    shp(cv, union(frame, rect(-0.04, 0.06, -0.025, 0.82), rect(-0.20, 0.42, 0.14, 0.435)), '#f2eee6', bv=0.006, gl=0.3, sh=0.4)
    mp = rect(0.40, 0.10, 0.98, 0.50)
    shp(cv, mp, '#efe4c4', bv=0.008, gl=0.1, sh=0.45)
    sea = mp * (1 - 0)
    cv.over('#c8d8d8', rect(0.42, 0.12, 0.96, 0.48) * 0.6)
    eu = union(blob([(0.56, 0.22), (0.70, 0.18), (0.88, 0.16), (0.95, 0.24), (0.94, 0.46), (0.74, 0.47), (0.66, 0.40), (0.60, 0.44), (0.52, 0.36)], n=6),
               blob([(0.42, 0.13), (0.50, 0.12), (0.51, 0.20), (0.44, 0.22)], n=4), blob([(0.54, 0.28), (0.57, 0.25), (0.58, 0.33), (0.55, 0.34)], n=4))
    cv.over('#d8c494', eu * mp)
    cv.mul(sub(eu, ndi.minimum_filter(eu, size=5)) * mp, 0.4)
    pins = [(0.46, 0.17), (0.555, 0.30), (0.62, 0.30), (0.66, 0.27), (0.70, 0.34), (0.74, 0.30), (0.78, 0.24), (0.84, 0.22), (0.90, 0.28), (0.93, 0.36), (0.68, 0.42), (0.80, 0.40)]
    shp(cv, ells([(x, y, 0.008, 0.008) for (x, y) in pins]), '#c0202a', bv=0.003, gl=0.7, sh=0.3, ol=0.4)
    shp(cv, sub(rect(0.395, 0.095, 0.985, 0.505), rect(0.40, 0.10, 0.98, 0.50)), '#8a6a3a', bv=0.003, sh=0.2)
    fl = band(0.80, 1.02)
    cv.over(vgrad('#8a5a32', '#5a3418', 0.80, 1.0), fl)
    cv.mul(lines([[(x, 0.80), (x + (x - 0.5) * 0.4, 1.02)] for x in np.arange(XMIN, XMAX, 0.07)], 0.003) * fl, 0.3)
    o = P(cv, 0.52, 0.86, 0.40, -1, '#3a5a8a', 'pale', hat='wig', hand=(0.44, 0.62), hand2=(0.58, 0.64), collar='#f4f2ea', legc='#e8e2d4')
    shp(cv, rect(0.10, 0.66, 0.90, 0.70), '#8a5a30', bv=0.006, gl=0.4, sh=0.5)
    shp(cv, rects([(0.13, 0.70, 0.16, 0.95), (0.84, 0.70, 0.87, 0.95)]), '#6a4422', bv=0.004, sh=0.3)
    sheets = []
    for k in range(9):
        x = 0.14 + 0.08 * k + 0.02 * cv.rng.random()
        y = 0.645 + 0.012 * cv.rng.random()
        sheets.append(rr(x, y, 0.07, 0.03, (cv.rng.random() - 0.5) * 20, 0.002))
    for sm in sheets:
        shp(cv, sm, '#f6f2e6', bv=0.002, gl=0.2, sh=0.2, ol=0.35)
        cv.mul(sm * (np.sin(XN * 300) > 0.6), 0.15)
    shp(cv, rr(0.43, 0.60, 0.07, 0.05, 15, 0.002), '#f8f4e8', bv=0.002, sh=0.2, ol=0.4)
    for (x, y) in ((1.00, 0.84), (1.16, 0.86)):
        cr_ = rect(x - 0.07, y - 0.10, x + 0.07, y + 0.08)
        shp(cv, cr_, '#a8783e', bv=0.006, gl=0.2, sh=0.45)
        cv.mul(lines([[(x - 0.07, y - 0.04), (x + 0.07, y - 0.04)], [(x - 0.07, y + 0.02), (x + 0.07, y + 0.02)]], 0.003) * cr_, 0.35)
        tubes = rects([(x - 0.05 + 0.03 * k, y - 0.24 + 0.02 * (k % 2), x - 0.04 + 0.03 * k, y - 0.08) for k in range(4)])
        shp(cv, tubes, '#e6eef2', bv=0.003, gl=0.6, sh=0.25, ol=0.45)
        shp(cv, ells([(x - 0.045 + 0.03 * k, y - 0.08, 0.009, 0.008) for k in range(4)]), '#d8a844', bv=0.003, gl=0.7, sh=0.1)
        straw = lines([[(x - 0.07 + 0.012 * k, y - 0.10), (x - 0.06 + 0.012 * k + 0.01 * math.sin(k), y - 0.13)] for k in range(12)], 0.003)
        cv.over('#e8c860', straw * 0.9)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_smog_control_board():
    cv = Canvas(88316)
    cv.fill(vgrad('#3a7ad0', '#9ac0e8', 0.0, 0.32))
    K.skyline(cv, base=0.72, x0=0.06, x1=0.94, n=8, hmin=0.16, hmax=0.38, col='#7a6e64')
    cv.over('#b08a5a', vmask(0.30, 0.44) * band(0.28, 0.80) * 0.8)
    cv.over('#8a6a44', vmask(0.50, 0.75) * band(0.40, 0.80) * 0.4)
    cv.over('#4a4038', band(0.72, 1.02))
    cx, cy, r = 0.5, 0.74, 0.23
    shp(cv, ell(cx, cy, r + 0.03), agrad('#e6ecf2', '#6a7480', 55), bv=0.03, gl=0.7, sh=0.6, ol=0.7, grad=0)
    shp(cv, ell(cx, cy, r), '#f6f4ee', bv=0.012, depth=-0.6, gl=0.2, sh=0, ol=0.4)
    for (a0, a1, c) in ((185, 240, '#3ab84a'), (245, 295, '#f0c030'), (300, 355, '#e03a2a')):
        shp(cv, arc(cx, cy, r * 0.78, r * 0.78, a0, a1, 0.05), c, bv=0.008, gl=0.4, sh=0, ol=0.4)
    ticks = [[(cx + r * 0.58 * math.cos(math.radians(a)), cy + r * 0.58 * math.sin(math.radians(a))), (cx + r * 0.66 * math.cos(math.radians(a)), cy + r * 0.66 * math.sin(math.radians(a)))] for a in range(190, 360, 17)]
    cv.mul(lines(ticks, 0.006), 0.6)
    a = math.radians(212)
    shp(cv, poly([(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)), (cx - 0.018 * math.sin(a), cy + 0.018 * math.cos(a)),
                  (cx + 0.018 * math.sin(a), cy - 0.018 * math.cos(a))]), '#1e1e22', bv=0.004, gl=0.5, sh=0.35, ol=0.5)
    shp(cv, ell(cx, cy, 0.03), '#3a3a40', bv=0.012, gl=0.8, sh=0.2)
    return fin(cv, 'steel')


@reg(splash=True)
def hz_mauna_loa_observatory():
    cv = Canvas(88317)
    if SPL:
        return _mauna_splash(cv)
    sky2(cv, '#1e4a9a', '#c8dcf0', horizon=0.62, clouds=0.15)
    pts = [(0.12 + 0.78 * t, 0.52 - 0.36 * t ** 1.4 + 0.022 * math.sin(t * 2 * math.pi * 6)) for t in np.linspace(0, 1, 80)]
    cm = line(pts, 0.016)
    cv.glow(cm, '#ff6a5a', 0.012, 0.5)
    shp(cv, cm, '#e83a2a', bv=0.004, gl=0.4, sh=0.2, ol=0.4)
    cv.over('#f4f2ee', band(0.60, 0.70) * 0.8 * np.clip((noise(cv.rng, 8, 3) - 0.3) * 2, 0, 1))
    lava = poly([(XMIN, 0.74), (0.3, 0.70), (0.7, 0.66), (XMAX, 0.62), (XMAX, 1.1), (XMIN, 1.1)], soft=1.0)
    cv.over(vgrad('#2a2628', '#121012', 0.62, 1.0), lava)
    cv.add('#6a6468', lava * np.clip((noise(cv.rng, 40, 2) - 0.6) * 3, 0, 1) * 0.5)
    K.mast(cv, 0.74, 0.70, 0.46, col='#ece8e4', beacon='#ff4a3a')
    shp(cv, rect(0.24, 0.62, 0.62, 0.72), '#f4f2ee', bv=0.01, gl=0.3, sh=0.45)
    shp(cv, rect(0.16, 0.66, 0.30, 0.74), '#eceae4', bv=0.008, gl=0.3, sh=0.4)
    det(cv, rects([(0.30 + 0.07 * k, 0.65, 0.34 + 0.07 * k, 0.68) for k in range(4)]), '#3a4a5a', gl=0.4, ol=0.3)
    shp(cv, rect(0.40, 0.58, 0.44, 0.62), '#d8d4ce', bv=0.004, sh=0.2)
    return fin(cv, 'gold', 'gold')


def _mauna_splash(cv):
    cv.fill(vgrad('#1a2a5a', '#f2b8a0', 0.0, 0.58))
    cv.add('#ffd0a0', rmask(0.9, 0.56, 0.6) ** 2 * 0.5)
    pts = [(XMIN + (XMAX - XMIN) * t, 0.44 - 0.30 * t ** 1.3 + 0.012 * math.sin(t * 2 * math.pi * 14)) for t in np.linspace(0, 1, 200)]
    cm = line(pts, 0.006)
    cv.glow(cm, '#ff6a5a', 0.008, 0.35)
    cv.over('#e84a3a', cm * 0.7)
    dome = blob([(0.30, 0.62), (0.55, 0.36), (0.85, 0.28), (1.15, 0.32), (1.40, 0.50), (1.40, 0.70), (0.30, 0.70)], n=8)
    shp(cv, dome, vgrad('#7a5a5a', '#3a2c2e', 0.28, 0.66), bv=0.03, gl=0.1, sh=0.2, ol=0.3, grad=0)
    cv.add('#ffb090', dome * vmask(0.5, 0.3) * hmask(0.5, 1.2) * 0.25)
    for i in range(5):
        y = 0.56 + i * 0.03
        prof = y + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * 0.05
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 3.0)
        cv.over(mix('#fbe2d8', '#d8c0c8', i / 5.0), m * 0.9)
    lava = poly([(XMIN, 0.72), (0.2, 0.66), (0.6, 0.64), (XMAX, 0.66), (XMAX, 1.1), (XMIN, 1.1)], soft=1.0)
    cv.over(vgrad('#2a2628', '#0e0c0e', 0.64, 1.0), lava)
    cv.add('#8a7a7c', lava * np.clip((noise(cv.rng, 50, 2) - 0.62) * 3, 0, 1) * 0.5)
    cv.add('#ffb898', lava * vmask(0.72, 0.64) * 0.15)
    K.mast(cv, 0.78, 0.68, 0.50, col='#f2eeea', beacon='#ff4a3a')
    for (a, b, t) in ((0.30, 0.62, 0.58), (0.18, 0.32, 0.61), (0.64, 0.74, 0.60)):
        shp(cv, rect(a, t, b, 0.68), '#f6f2ee', bv=0.006, gl=0.3, sh=0.4)
        det(cv, rects([(x, t + 0.02, x + 0.02, t + 0.04) for x in np.arange(a + 0.02, b - 0.03, 0.05)]), '#3a4a5a', gl=0.4, ol=0.3)
    o = P(cv, 0.40, 0.95, 0.34, 1, '#5a5a4a', 'light', hat='curls', hairc='#3a2a1a', hand=(0.48, 0.76), hand2=(0.33, 0.78), legc='#3a3a3a', collar='#e8e6e0')
    for (hx, hy) in (o['hand'], o['hand2']):
        fm = union(ell(hx, hy + 0.035, 0.03, 0.03), rect(hx - 0.007, hy - 0.005, hx + 0.007, hy + 0.01))
        shp(cv, fm, '#d8ecf4', bv=0.01, gl=0.8, sh=0.3, ol=0.5)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_radiosonde_station():
    cv = Canvas(88318)
    sky2(cv, '#5a9ad8', '#e2eef4', horizon=0.72, clouds=0.3)
    K.land(cv, '#8aa060', 0.72, haze_col='#e2eef4', haze=0.3)
    shp(cv, rect(0.06, 0.52, 0.46, 0.80), '#bcb8b0', bv=0.012, gl=0.2, sh=0.45)
    shp(cv, rect(0.04, 0.49, 0.48, 0.53), '#a8a49c', bv=0.008, gl=0.2, sh=0.3)
    texture(cv, rect(0.06, 0.52, 0.46, 0.80), 0.15, 30, 0.45)
    det(cv, rect(0.24, 0.60, 0.40, 0.80), '#2a2c30', ol=0.4)
    det(cv, rect(0.10, 0.58, 0.18, 0.66), '#3a4a5a', gl=0.4, ol=0.35)
    shp(cv, poly([(0.40, 0.60), (0.46, 0.58), (0.46, 0.80), (0.40, 0.80)]), '#9a968e', bv=0.004, sh=0.2)
    weather_balloon(cv, 0.66, 0.25, 0.15, 0.58)
    return fin(cv, 'steel')


@reg()
def hz_weather_forecast_office():
    cv = Canvas(88319)
    cv.fill(vgrad('#1a202a', '#0c1016', 0.0, 1.0))
    shp(cv, rect(0.06, 0.08, 0.94, 0.70), '#2a2e36', bv=0.012, gl=0.4, sh=0.5)
    scr = rect(0.09, 0.11, 0.91, 0.67)
    cv.over(vgrad('#1e4a8a', '#12305e', 0.1, 0.7), scr)
    land = union(blob([(0.09, 0.30), (0.26, 0.22), (0.34, 0.34), (0.28, 0.52), (0.09, 0.58)], n=5), blob([(0.70, 0.11), (0.91, 0.11), (0.91, 0.44), (0.80, 0.40), (0.72, 0.26)], n=5))
    cv.over('#3a7a5a', land * scr * 0.7)
    iso = Z()
    for k, rr_ in enumerate((0.05, 0.10, 0.15, 0.20, 0.25)):
        pts = [(0.56 + rr_ * 1.25 * math.cos(a) * (1 + 0.08 * math.sin(3 * a + k)), 0.38 + rr_ * math.sin(a) * (1 + 0.08 * math.cos(2 * a + k))) for a in np.linspace(0, 2 * math.pi, 40)]
        iso = union(iso, line(pts, 0.006))
    cv.over('#f2f6fa', iso * scr * 0.85)
    sp = Z()
    for sg in (-1, 1):
        sp = union(sp, arc(0.56 + sg * 0.02, 0.38, 0.05, 0.05, 180 if sg > 0 else 0, 270 if sg > 0 else 90, 0.014))
    shp(cv, union(sp, ell(0.56, 0.38, 0.024)), '#ff3a2a', bv=0.006, gl=0.5, sh=0.2, ol=0.45)
    cv.add('#ffffff', scr * vmask(0.3, 0.1) * 0.06)
    shp(cv, tube([(1.02, 1.04), (0.86, 0.80), (0.74, 0.62)], 0.16, 0.10), '#2a3a5a', bv=0.03, gl=0.3, sh=0.5)
    shp(cv, rect(0.70, 0.56, 0.78, 0.64) * 0 + rr(0.72, 0.585, 0.07, 0.05, -35, 0.012), '#f2f2ee', bv=0.01, gl=0.3, sh=0.2)
    hand = union(ell(0.68, 0.54, 0.055, 0.045), tube([(0.66, 0.52), (0.62, 0.47), (0.60, 0.43)], 0.032, 0.026))
    shp(cv, hand, SKIN['light'], bv=0.015, gl=0.3, sh=0.4, ol=0.6)
    cv.mul(lines([[(0.66, 0.56), (0.70, 0.555)], [(0.665, 0.575), (0.705, 0.565)]], 0.005), 0.35)
    shp(cv, tube([(0.71, 0.52), (0.735, 0.49), (0.74, 0.515)], 0.028, 0.024), SKIN['light'], bv=0.01, gl=0.3, sh=0.2, ol=0.55)
    return fin(cv, 'steel')


@reg(splash=True)
def hz_capstone_cloud():
    cv = Canvas(88320)
    if SPL:
        return _bergen_splash(cv)
    K.interior(cv, '#142034', '#3a5a80')
    shp(cv, shield_mask(0.5, 0.15, 0.68, 0.78), agrad('#ffffff', '#7c8794', 55), bv=0.03, gl=0.7, sh=0.6, ol=0.7, grad=0)
    inner = shield_mask(0.5, 0.185, 0.61, 0.71)
    cv.over(vgrad('#f4f8fc', '#c8dcf0', 0.18, 0.60), inner)
    seam = np.clip((YN - 0.62) * 200, 0, 1) * inner
    cv.over(vgrad('#2a5aa0', '#0e2a5a', 0.62, 0.9), seam)
    wv = Z()
    for row, y in enumerate((0.67, 0.74, 0.81)):
        for x in np.arange(0.18 + 0.04 * (row % 2), 0.84, 0.08):
            wv = union(wv, arc(x, y, 0.035, 0.022, 200, 340, 0.01))
    cv.over('#f2f8ff', wv * inner * 0.9)
    shp(cv, sub(inner, ndi.minimum_filter(inner, size=5)) * 0 + Z(), '#000000')
    front_line(cv, [(0.48, 0.40), (0.40, 0.50), (0.32, 0.58)], 'cold', '#2a5ad8', 0.016, 0.03)
    front_line(cv, [(0.48, 0.40), (0.60, 0.42), (0.74, 0.46)], 'warm', '#d83028', 0.016, 0.03)
    shp(cv, ell(0.48, 0.40, 0.025), '#3a3a50', bv=0.008, gl=0.5, sh=0.2)
    return fin(cv, 'silver', 'silver')


def _bergen_splash(cv):
    cv.fill(vgrad('#efe6d2', '#d8cab0', 0.0, 0.7))
    wins = [(-0.22, 0.12), (0.30, 0.64), (0.86, 1.20)]
    for (a, b) in wins:
        wm = rect(a, 0.06, b, 0.58)
        cv.over(vgrad('#8a9aa8', '#c8d0d6', 0.06, 0.3), wm)
        mt = blob([(a - 0.05, 0.36), (a + (b - a) * 0.3, 0.16), (a + (b - a) * 0.6, 0.24), (b + 0.05, 0.14), (b + 0.05, 0.42), (a - 0.05, 0.42)], n=6)
        cv.over('#5a7262', mt * wm)
        cv.over('#d8dee2', band(0.10, 0.20) * wm * np.clip((noise(cv.rng, 6, 3) - 0.35) * 2, 0, 1) * 0.8)
        cv.over('#5a7a8a', rect(a, 0.44, b, 0.58) * wm)
        for k, x in enumerate(np.arange(a + 0.01, b - 0.02, 0.045)):
            c = ('#b8402a', '#e8c050', '#f2ece0', '#c8602a', '#8a3a2a')[k % 5]
            hm = union(rect(x, 0.36, x + 0.04, 0.45), poly([(x - 0.002, 0.362), (x + 0.02, 0.32), (x + 0.042, 0.362)]))
            cv.over(c, hm * wm)
            cv.mul(sub(hm, ndi.minimum_filter(hm, size=3)) * wm, 0.5)
        for x in np.arange(a + 0.04, b - 0.04, 0.12):
            bt = poly([(x - 0.03, 0.50), (x + 0.03, 0.50), (x + 0.02, 0.515), (x - 0.02, 0.515)])
            cv.over('#2a2a2a', union(bt, rect(x - 0.002, 0.44, x + 0.002, 0.50)) * wm)
        rain(cv, 30, a, b, 0.06, 0.58, L=0.03, ang=6, col='#ffffff', a=0.3)
        shp(cv, union(sub(rect(a - 0.02, 0.04, b + 0.02, 0.60), wm), rect((a + b) / 2 - 0.006, 0.06, (a + b) / 2 + 0.006, 0.58), rect(a, 0.30, b, 0.31)), '#f6f2ea', bv=0.006, gl=0.3, sh=0.3)
    fl = band(0.84, 1.02)
    cv.over('#7a5432', fl)
    tab = poly([(-0.10, 0.68), (1.10, 0.68), (1.18, 0.88), (-0.18, 0.88)])
    figs = ((0.08, 0.86, 1, '#6a6a6a', '#d8a868'), (0.24, 0.84, 1, '#5a4a3a', '#4a3020'), (0.62, 0.84, -1, '#4a5a6a', '#8a6a4a'), (0.40, 0.83, 1, '#7a6a52', '#2a1a10'))
    for (x, b, d, waist, hair) in figs:
        P(cv, x, b, 0.42, d, '#f4f2ec', 'pale', hat='curls', hairc=hair, sash=None, hand=(x + d * 0.10, 0.70), hand2=(x + d * 0.04, 0.70), legc='#3a3a40',
          collar=None, sleeve='#f4f2ec')
        cv.over(waist, rect(x - 0.05, b - 0.42 * 0.70, x + 0.05, b - 0.42 * 0.44) * 0.0)
    o = P(cv, 0.86, 0.86, 0.46, -1, '#2a2a30', 'pale', hat='curls', hairc='#e8e4dc', hand=(0.66, 0.66), collar='#f4f2ea', legc='#2a2a30')
    hx, hy, hr = o['head']
    shp(cv, ell(hx - 0.004, hy + hr * 0.75, hr * 0.75, hr * 0.8) * band(hy + hr * 0.2, 2), '#e8e4dc', bv=hr * 0.3, gl=0.2, sh=0.1, ol=0.4)
    shp(cv, tab, '#9a6a3a', bv=0.01, gl=0.3, sh=0.5)
    mp = poly([(0.0, 0.69), (1.0, 0.69), (1.06, 0.85), (-0.06, 0.85)])
    shp(cv, mp, '#f6f2e6', bv=0.004, gl=0.2, sh=0.2)
    coast = lines([[(0.00, 0.72), (0.10, 0.76), (0.08, 0.83)], [(0.84, 0.70), (0.92, 0.75), (1.02, 0.73), (1.04, 0.82)]], 0.004)
    cv.over('#8a8a7a', coast * mp)
    iso = Z()
    for rr_ in (0.05, 0.10, 0.16):
        iso = union(iso, ring(0.50, 0.77, rr_ * 2.2, rr_ * 0.45, 0.002))
    cv.over('#7a7a8a', iso * mp * 0.7)
    front_line(cv, [(0.50, 0.76), (0.40, 0.80), (0.30, 0.84)], 'cold', '#2a5ad8', 0.006, 0.012)
    front_line(cv, [(0.50, 0.76), (0.64, 0.77), (0.80, 0.80)], 'warm', '#d83028', 0.006, 0.012)
    return fin(cv, 'silver', 'silver')


def spray_plume(cv, x0, y0, x1, y1, w0, w1, a=0.7, wob=0.02):
    pts = [(x0 + (x1 - x0) * t + wob * math.sin(t * 7), y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 20)]
    m = blur(ribbon(pts, w0, w1, soft=2.0), 0.006)
    cv.over('#f6fafc', m * a)
    return m


def big_cloud(cv, x, y, w, h, col='#ffffff', glow=0.5, shade='#c8d4e0'):
    es = []
    for k in range(9):
        t = k / 8.0
        es.append((x - w / 2 + w * t, y + (cv.rng.random() - 0.5) * h * 0.2, w * 0.13 + w * 0.06 * cv.rng.random(), h * (0.40 + 0.25 * math.sin(t * math.pi))))
    m = blur(ells(es), 0.006)
    cv.glow(m, col, 0.04, glow)
    cv.over(col, m)
    cv.over(shade, m * vmask(y, y + h * 0.5) * 0.5)
    return m


@reg()
def hz_cloud_brightening_station():
    cv = Canvas(88321)
    sky2(cv, '#5aaac8', '#e6f6f6', horizon=0.62, clouds=0.15)
    K.sea(cv, '#1aa0a8', 0.62, waves=0.5)
    shp(cv, rect(XMIN, 0.70, 0.94, 0.75), '#8a8a90', bv=0.008, gl=0.3, sh=0.4)
    shp(cv, rects([(x - 0.008, 0.75, x + 0.008, 0.92) for x in np.arange(0.02, 0.94, 0.12)]), '#5a5a62', bv=0.003, sh=0.3)
    for k, x in enumerate(np.arange(0.16, 0.90, 0.15)):
        shp(cv, rect(x - 0.008, 0.58, x + 0.008, 0.70), '#c8ccd2', bv=0.003, gl=0.5, sh=0.3)
        shp(cv, ell(x, 0.575, 0.018, 0.012), '#3a3e46', bv=0.004, gl=0.6, sh=0.1)
        spray_plume(cv, x, 0.57, x + 0.04, 0.24, 0.01, 0.07, a=0.75)
    big_cloud(cv, 0.5, 0.20, 1.10, 0.20)
    cv.add('#ffffff', band(0.10, 0.30) * 0.15)
    return fin(cv, 'steel')


def rotor_ship(cv, cx, base, L, d=-1, hull='#f2f4f6', trim='#3a4a5a', plume=True, top=None, a=1.0):
    """Unmanned cloud-brightening ship with three tall Flettner rotors; bow toward d; base = waterline."""
    f = lambda u: cx + d * u * L
    hm = poly([(f(0.52), base - L * 0.08), (f(0.30), base - L * 0.10), (f(-0.46), base - L * 0.10), (f(-0.50), base - L * 0.02), (f(-0.44), base),
               (f(0.36), base), (f(0.50), base - L * 0.04)])
    shp(cv, hm, hull, bv=L * 0.02, gl=0.5, sh=0.4 * a, ol=0.55)
    cv.over(trim, rect(min(f(-0.46), f(0.46)), base - L * 0.025, max(f(-0.46), f(0.46)), base) * hm)
    shp(cv, rect(min(f(-0.40), f(-0.28)), base - L * 0.16, max(f(-0.40), f(-0.28)), base - L * 0.095), '#dfe4ea', bv=L * 0.01, gl=0.4, sh=0.2)
    for u in (0.28, 0.02, -0.22):
        x = f(u)
        rh = L * 0.62
        shp(cv, rect(x - L * 0.035, base - L * 0.09 - rh, x + L * 0.035, base - L * 0.09), hgrad('#ffffff', '#a8b0bc', x - L * 0.035, x + L * 0.035),
            bv=L * 0.012, gl=0.6, sh=0.3 * a, ol=0.5, grad=0)
        shp(cv, ell(x, base - L * 0.09 - rh, L * 0.06, L * 0.018), '#e8ecf0', bv=L * 0.008, gl=0.5, sh=0.1, ol=0.45)
    if plume:
        sx = f(-0.48)
        y1 = top if top is not None else base - L * 1.4
        spray_plume(cv, sx, base - L * 0.08, sx - d * L * 0.25, y1, L * 0.02, L * 0.20, a=0.8, wob=L * 0.04)
    cv.add('#ffffff', ell(f(0.0), base + L * 0.005, L * 0.55, L * 0.012) * 0.6)


@reg(splash=True)
def hz_cloud_brightening_fleet():
    cv = Canvas(88322)
    if SPL:
        return _fleet_splash(cv)
    sky2(cv, '#2a7ad0', '#e8f4fa', horizon=0.64, clouds=0.1)
    big_cloud(cv, 0.86, 0.16, 0.60, 0.18)
    K.sea(cv, '#1e5a9a', 0.64, waves=0.5)
    rotor_ship(cv, 0.48, 0.74, 0.70, d=-1, top=0.18)
    cv.add('#ffffff', ells([(0.16, 0.73, 0.06, 0.012), (0.82, 0.745, 0.08, 0.012)]) * 0.5)
    return fin(cv, 'gold', 'gold')


def _fleet_splash(cv):
    sky2(cv, '#1e6ac8', '#eef6fa', horizon=0.52, clouds=0.1)
    cv.add('#fff4d0', rmask(0.2, 0.0, 0.6) ** 2 * 0.5)
    for (x, w, h) in ((-0.10, 0.50, 0.14), (0.40, 0.70, 0.16), (1.00, 0.60, 0.14)):
        big_cloud(cv, x, 0.20, w, h, col='#ffffff', glow=0.5)
    cv.over('#d8e4ee', band(0.30, 0.40) * 0.3)
    K.sea(cv, '#1a5aa0', 0.52, waves=0.6)
    shp(cv, rect(1.00, 0.49, XMAX, 0.53), '#8a96a0', bv=0.003, sh=0.2)
    shp(cv, union(rect(1.12, 0.38, 1.13, 0.50), ell(1.125, 0.38, 0.012, 0.008)), '#c8ccd2', bv=0.002, sh=0.1)
    for x in (1.04, 1.07, 1.18):
        shp(cv, union(rect(x, 0.43, x + 0.004, 0.50), rect(x - 0.02, 0.43, x + 0.02, 0.436)), '#d8a040', bv=0.001, sh=0.1)
    ships = [(0.10, 0.84, 0.70), (0.52, 0.66, 0.36), (0.80, 0.585, 0.20), (0.98, 0.555, 0.12), (1.10, 0.537, 0.07), (1.18, 0.528, 0.045)]
    for (x, b, L) in ships[::-1]:
        rotor_ship(cv, x, b, L, d=-1, top=0.22, a=min(1.0, L * 3))
    for _ in range(int(40 * (XMAX - XMIN))):
        x, y = randx(cv.rng), 0.86 + 0.14 * cv.rng.random()
        cv.add('#ffffff', ell(x, y, 0.02 + 0.03 * cv.rng.random(), 0.006, soft=2) * 0.6)
    for _ in range(30):
        x, y = -0.25 + 0.6 * cv.rng.random(), 0.80 + 0.12 * cv.rng.random()
        cv.add('#ffffff', ell(x, y, 0.004, 0.004) * 0.8)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_aerogel_warming_canopy():
    cv = Canvas(88323)
    K.surface(cv, 'mars', horizon=0.36)
    for pts in ([(XMIN, 0.24), (0.06, 0.28), (0.26, 0.44), (0.20, 0.80), (0.06, 1.02), (XMIN, 1.02)],
                [(XMAX, 0.22), (0.94, 0.26), (0.76, 0.42), (0.82, 0.78), (0.96, 1.02), (XMAX, 1.02)]):
        wm = poly(pts, soft=1.0)
        shp(cv, wm, vgrad('#b4583a', '#6a2e1c', 0.2, 1.0), bv=0.03, gl=0.15, sh=0.4, ol=0.5, grad=0)
        texture(cv, wm, 0.25, 18, 0.45)
    flo = poly([(0.26, 0.44), (0.76, 0.42), (0.82, 0.78), (0.94, 1.02), (0.06, 1.02), (0.20, 0.80)], soft=1.0)
    cv.over('#8a5a3a', flo)
    for k in range(9):
        t = k / 8.0
        y = 0.46 + 0.52 * t ** 1.2
        cv.over('#5aa040', band(y, y + 0.012 + 0.03 * t) * flo)
    pool = ell(0.56, 0.70, 0.13, 0.05)
    cv.over(vgrad('#8ad0f0', '#2a7ac0', 0.65, 0.75), pool * flo)
    can = poly([(0.24, 0.42), (0.78, 0.40), (0.86, 0.80), (0.98, 1.04), (0.02, 1.04), (0.17, 0.80)], soft=1.0)
    cv.over('#eef6fa', can * 0.42)
    grid = lines([[(0.25 + 0.53 * t, 0.41), (0.0 + 1.0 * t, 1.04)] for t in np.linspace(0, 1, 9)] + [[(0.20 - 0.06 * t, 0.42 + 0.6 * t ** 1.3), (0.80 + 0.12 * t, 0.42 + 0.6 * t ** 1.3)] for t in np.linspace(0, 1, 7)], mw(0.006, 0.003))
    cv.add('#ffffff', grid * can * 0.35)
    cv.add('#ffffff', can * hmask(0.7, 0.2) * vmask(0.9, 0.4) * 0.15)
    for (x, y, r) in ((0.10, 0.92, 0.05), (0.88, 0.94, 0.06), (0.30, 0.42, 0.03)):
        shp(cv, ell(x, y, r * 1.3, r), '#9a4a2a', bv=r * 0.4, gl=0.2, sh=0.4, ol=0.5)
    return fin(cv, 'copper')


@reg()
def hz_nanorod_warming_plant():
    cv = Canvas(88324)
    cv.fill(vgrad('#9a6a7a', '#f2c4b0', 0.0, 0.66))
    K.hills(cv, 0.58, '#a85a44', amp=0.03)
    K.land(cv, '#b0502a', 0.68, haze_col='#f2c4b0', haze=0.3)
    pts = [(0.73 + 0.40 * t + 0.03 * math.sin(t * 6), 0.20 - 0.18 * t) for t in np.linspace(0, 1, 20)]
    pm = blur(ribbon(pts, 0.04, 0.26, soft=2.0), 0.01)
    cv.over('#4a3a44', pm * 0.6)
    sp = []
    for _ in range(int(mw(40, 120))):
        t = cv.rng.random()
        x, y = pts[int(t * 19)]
        sp.append((x + (cv.rng.random() - 0.5) * 0.15 * t, y + (cv.rng.random() - 0.5) * 0.12 * t, 0.004, 0.004))
    cv.add('#ffe8f0', ells(sp) * pm * 0.9)
    shp(cv, poly([(0.69, 0.80), (0.705, 0.20), (0.755, 0.20), (0.77, 0.80)]), hgrad('#d8dce2', '#6a7078', 0.69, 0.77), bv=0.01, gl=0.5, sh=0.5, grad=0)
    for y in (0.24, 0.30):
        cv.over('#d83a2a', rect(0.70, y, 0.76, y + 0.025) * 0.9)
    for (x0, x1, t) in ((0.10, 0.42, 0.56), (0.40, 0.66, 0.62), (0.76, 0.92, 0.66)):
        shp(cv, rect(x0, t, x1, 0.82), '#9aa2ac', bv=0.012, gl=0.3, sh=0.45)
        det(cv, rects([(x, t + 0.04, x + 0.03, t + 0.07) for x in np.arange(x0 + 0.03, x1 - 0.04, 0.07)]), '#ffd890', gl=0.6, ol=0.3)
    for x in (0.18, 0.30):
        shp(cv, union(rect(x - 0.05, 0.46, x + 0.05, 0.58), ell(x, 0.46, 0.05, 0.02)), hgrad('#e0e4ea', '#7a828c', x - 0.05, x + 0.05), bv=0.015, gl=0.6, sh=0.4, grad=0)
    shp(cv, line([(0.42, 0.60), (0.70, 0.60)], 0.014), '#8a929c', bv=0.004, gl=0.5, sh=0.3)
    return fin(cv, 'copper')


@reg()
def hz_planetary_climate_office():
    cv = Canvas(88325)
    K.surface(cv, 'mars', horizon=0.66)
    cv.mul(vmask(0.66, 0.0), 0.55)
    K.stars(cv, 20, region=lambda x, y: y < 0.3)
    cx, base, rx, ry = 0.5, 0.84, 0.42, 0.56
    dm = ell(cx, base, rx, ry) * band(-1, base)
    cv.over('#1a2230', dm * 0.85)
    gx, gy, gr = 0.5, 0.56, 0.18
    cv.glow(ell(gx, gy, gr), '#ffa040', 0.06, 0.8)
    col = full3('#d8643a')
    n = noise(cv.rng, 8, 3)
    col = col * (0.8 + 0.4 * n[..., None])
    disc, lam = sphere(cv, gx, gy, gr, col, amb=0.35)
    wl = Z()
    for k, dy in enumerate((-0.09, -0.03, 0.03, 0.09)):
        pts = [(gx + gr * t, gy + dy + 0.02 * math.sin(t * 5 + k)) for t in np.linspace(-1, 1, 24)]
        wl = union(wl, line(pts, 0.008))
    cv.add('#fff2d8', wl * disc * 0.7)
    shp(cv, ring(gx, gy, gr + 0.02, (gr + 0.02) * 0.3, 0.008), '#ffc060', bv=0.002, gl=0.6, sh=0, ol=0.2)
    for x in (0.22, 0.36, 0.64, 0.78):
        shp(cv, poly([(x - 0.06, 0.84), (x - 0.05, 0.76), (x + 0.05, 0.76), (x + 0.06, 0.84)]) * dm, '#2a3442', bv=0.006, gl=0.3, sh=0.2)
        cv.add('#ffb040', rect(x - 0.035, 0.775, x + 0.035, 0.79) * 0.8)
    gm = Z()
    for k in (0.36, 0.72):
        gm = union(gm, arc(cx, base, rx * k, ry, 180, 360, mw(0.006, 0.003)))
    gm = union(gm, arc(cx, base, rx, ry * 0.5, 180, 360, mw(0.006, 0.003)))
    cv.add('#cfe8ff', gm * dm * 0.35)
    cv.add('#ffffff', ell(cx - rx * 0.45, base - ry * 0.62, rx * 0.2, ry * 0.12, soft=4.0) * dm * 0.35)
    edge_glow(cv, dm, '#bfe0ff', 0.012, 0.6)
    shp(cv, rect(0.04, 0.83, 0.96, 0.89), '#8a929c', bv=0.012, gl=0.4, sh=0.4)
    det(cv, rects([(x, 0.845, x + 0.04, 0.865) for x in np.arange(0.08, 0.92, 0.10)]), '#ffc060', gl=0.6)
    return fin(cv, 'copper')


# ==================================================================================== CO  the Home
@reg()
def hz_tech_window_glass():
    cv = Canvas(88401)
    parch(cv, '#4a2e1c', '#ffd890', 0.2, cx=0.45, cy=0.35)
    beam = poly([(0.24, 0.24), (0.68, 0.14), (0.98, 0.98), (0.36, 1.04)])
    cv.add('#ffe6a0', blur(beam, 0.03) * 0.30)
    flo = poly([(0.46, 0.74), (0.86, 0.70), (0.96, 0.92), (0.52, 0.96)])
    cv.add('#fff0b8', blur(flo, 0.01) * 0.55)
    cv.mul(union(line([(0.66, 0.72), (0.74, 0.94)], 0.02), line([(0.49, 0.85), (0.91, 0.81)], 0.02)) * flo, 0.35)
    shp(cv, rect(0.20, 0.10, 0.72, 0.62), '#3a2212', bv=0.025, gl=0.35, sh=0.6, ol=0.7)
    for (a, b, c, d) in ((0.24, 0.14, 0.45, 0.35), (0.47, 0.14, 0.68, 0.35), (0.24, 0.37, 0.45, 0.58), (0.47, 0.37, 0.68, 0.58)):
        pm = rect(a, b, c, d)
        shp(cv, pm, '#b8dca4', bv=0.01, gl=0.6, sh=0, ol=0.5)
        cv.over('#e8f8d0', pm * np.clip((noise(cv.rng, 12, 2) - 0.4) * 2, 0, 1) * 0.6)
        cv.add('#ffffff', ell(a + (c - a) * 0.3, b + (d - b) * 0.3, 0.035, 0.02, soft=3) * pm * 0.6)
        bub = [(a + (c - a) * cv.rng.random(), b + (d - b) * cv.rng.random(), 0.006, 0.006) for _ in range(4)]
        cv.add('#ffffff', ells(bub) * 0.5)
    shp(cv, rect(0.17, 0.60, 0.75, 0.65), '#4a2c18', bv=0.01, gl=0.3, sh=0.45)
    return fin(cv, 'azure')


@reg()
def hz_tech_water_closets():
    cv = Canvas(88402)
    parch(cv, '#1a2c5c', '#a8c8ff', 0.3)
    cv.over('#2a3a6a', band(0.90, 1.1) * 0.6)
    shp(cv, rects([(0.60, 0.22, 0.62, 0.26), (0.82, 0.22, 0.84, 0.26)]), '#c89a40', bv=0.004, gl=0.7, sh=0.3)
    shp(cv, rrect(0.56, 0.10, 0.88, 0.23, 0.015), '#f4f4f0', bv=0.02, gl=0.5, sh=0.55, ol=0.65)
    cv.over('#2a4ab0', rect(0.58, 0.155, 0.86, 0.17) * 0.8)
    shp(cv, line([(0.86, 0.17), (0.92, 0.20)], 0.012), '#d8a848', bv=0.004, gl=0.8, sh=0.3)
    ch = [(0.92, 0.20 + 0.025 * k) for k in range(12)]
    shp(cv, union(*[ring(x, y, 0.006, 0.01, 0.004) for (x, y) in ch]), '#d8a848', bv=0.002, gl=0.8, sh=0.2, ol=0.4)
    shp(cv, rrect(0.90, 0.50, 0.94, 0.58, 0.015), '#f4f4f0', bv=0.008, gl=0.6, sh=0.3)
    shp(cv, tube([(0.62, 0.23), (0.62, 0.50), (0.56, 0.58)], 0.03, 0.03), '#d8a848', bv=0.01, gl=0.8, sh=0.4)
    pan = poly(cr([(0.20, 0.585), (0.62, 0.585), (0.60, 0.66), (0.52, 0.72), (0.50, 0.86), (0.56, 0.92), (0.26, 0.92), (0.32, 0.86), (0.30, 0.72),
                   (0.22, 0.66)], 6))
    shp(cv, pan, '#f8f8f4', bv=0.04, gl=0.7, sh=0.55, ol=0.7)
    cv.over('#2a4ab0', union(arc(0.41, 0.585, 0.19, 0.035, 20, 160, 0.008), ells([(0.36 + 0.05 * k, 0.69 + 0.012 * (k % 2), 0.014, 0.012) for k in range(4)])) *
            ndi.minimum_filter(pan, size=7) * 0.8)
    shp(cv, rect(0.18, 0.56, 0.64, 0.60), '#7a3a1c', bv=0.008, gl=0.5, sh=0.3)
    return fin(cv, 'azure')


@reg()
def hz_tech_suburbia():
    cv = Canvas(88403)
    field(cv, '#86bce8', '#eef4f0', '#ffffff', 0.25)
    K.land(cv, '#7ab84e', 0.54, haze_col='#e8f0e0', haze=0.3)
    st = ribbon(cr([(-0.06, 0.66), (0.30, 0.58), (0.70, 0.60), (1.06, 0.54)], 8, closed=False), 0.06, 0.05, soft=1.0)
    cv.over('#8a8c90', st)
    cv.add('#ffffff', edge(st, 0.004) * 0.4)
    for (x, s) in ((0.08, 0.06), (0.92, 0.06)):
        gable_house(cv, x - s, x + s, 0.56, s * 0.8, s * 0.6, wall='#f2ece2', roof='#7a8a9a', wins=0, door=False)
    gable_house(cv, 0.24, 0.76, 0.76, 0.28, 0.20, wall='#f8f6f0', roof='#c83a2a', chim=0.66, win='#5a8ab8')
    pk = []
    for x in np.arange(0.06, 0.95, 0.055):
        if abs(x - 0.50) < 0.05:
            continue
        pk.append([(x - 0.014, 0.92), (x - 0.014, 0.81), (x, 0.79), (x + 0.014, 0.81), (x + 0.014, 0.92)])
    fence = union(polys(pk), rects([(0.04, 0.83, 0.45, 0.845), (0.55, 0.83, 0.96, 0.845), (0.04, 0.88, 0.45, 0.895), (0.55, 0.88, 0.96, 0.895)]))
    shp(cv, fence, '#ffffff', bv=0.004, gl=0.4, sh=0.4, ol=0.55)
    return fin(cv, 'azure')


def washer(cv, cx, cy, w, h, door='swirl', body='#f6f6f2', ring_c='#c8d0d8'):
    """Front-loading washing machine; (cx, cy) = centre of the door."""
    x0, x1 = cx - w / 2, cx + w / 2
    top, bot = cy - h * 0.58, cy + h * 0.42
    shp(cv, rrect(x0, top, x1, bot, w * 0.06), body, bv=w * 0.06, gl=0.5, sh=0.55, ol=0.65)
    shp(cv, rect(x0 + w * 0.04, top + h * 0.03, x1 - w * 0.04, top + h * 0.16), '#dfe2e6', bv=w * 0.02, gl=0.3, sh=0, ol=0.4)
    shp(cv, ell(x1 - w * 0.2, top + h * 0.095, w * 0.06, w * 0.06), '#9aa2ac', bv=w * 0.02, gl=0.7, sh=0.2, ol=0.5)
    det(cv, rect(x0 + w * 0.1, top + h * 0.07, x0 + w * 0.42, top + h * 0.12), '#5a6470', ol=0.3)
    r = w * 0.36
    shp(cv, ell(cx, cy, r * 1.18), hgrad('#f2f6fa', '#7a848e', cx - r, cx + r), bv=r * 0.2, gl=0.8, sh=0.35, ol=0.6, grad=0)
    gm = ell(cx, cy, r)
    if door == 'swirl':
        cv.over(rgrad(cx, cy, r, '#bfe8ff', '#1e6ad0'), gm)
        sp = [(cx + r * 0.85 * t * math.cos(t * 9), cy + r * 0.85 * t * math.sin(t * 9)) for t in np.linspace(0.1, 1.0, 40)]
        cv.add('#ffffff', ribbon(sp, 0.004, mw(0.03, 0.015), soft=1.5) * gm * 0.6)
        bub = [(cx + r * 0.7 * math.cos(a) * cv.rng.random(), cy + r * 0.7 * math.sin(a) * cv.rng.random(), r * (0.06 + 0.08 * cv.rng.random()), 0) for a in np.linspace(0, 6.2, 10)]
        cv.add('#ffffff', union(*[ring(x, y, rr_, rr_, mw(0.006, 0.003)) for (x, y, rr_, _) in bub]) * gm * 0.8)
    elif door == 'laundry':
        cv.over('#3a5a7a', gm)
        for (a, c) in ((0.3, '#e83a2a'), (1.6, '#f6c830'), (2.9, '#2a7ae8'), (4.2, '#3ab84a'), (5.4, '#f2f2f2')):
            px, py = cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)
            shp(cv, rot(ell(px, py, r * 0.42, r * 0.22), math.degrees(a) + 60, px, py) * gm, c, bv=r * 0.08, gl=0.3, sh=0.25, ol=0.4)
    else:
        cv.over(rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.5, '#a8b8c8', '#3a4a5a'), gm)
        cv.over('#6a9ac8', gm * band(cy + r * 0.3, 2) * 0.7)
    cv.add('#ffffff', ell(cx - r * 0.35, cy - r * 0.4, r * 0.3, r * 0.15, soft=2) * gm * 0.6)


@reg()
def hz_tech_home_appliances():
    cv = Canvas(88404)
    K.interior(cv, '#1e3a5a', '#4a7aaa')
    washer(cv, 0.5, 0.58, 0.62, 0.78, door='swirl')
    return fin(cv, 'azure')


@reg()
def hz_tech_air_conditioning():
    cv = Canvas(88405)
    cv.fill('#a8563c')
    texture(cv, Z() + 1, 0.2, 18, 0.4)
    bricks(cv, Z() + 1, XMIN, XMAX, 0.0, 1.0, 0.12, 0.05, '#5a2418', 0.5, w=0.005)
    det(cv, rect(0.18, 0.12, 0.82, 0.64), '#20242a', ol=0.5)
    cv.over(vgrad('#8ab8d8', '#3a6a8a', 0.12, 0.26), rect(0.20, 0.14, 0.80, 0.26))
    unit = rect(0.20, 0.27, 0.80, 0.62)
    shp(cv, unit, '#efe8d4', bv=0.015, gl=0.4, sh=0.5, ol=0.6)
    shp(cv, rect(0.24, 0.31, 0.38, 0.58), '#ddd6c2', bv=0.006, depth=-0.6, gl=0.2, sh=0, ol=0.35)
    shp(cv, ells([(0.31, 0.38, 0.025, 0.025), (0.31, 0.46, 0.025, 0.025)]), '#8a929c', bv=0.008, gl=0.7, sh=0.2)
    gr = rect(0.42, 0.31, 0.76, 0.58)
    shp(cv, gr, '#9aa4ae', bv=0.006, gl=0.4, sh=0, ol=0.45)
    cv.mul(lines([[(0.42, y), (0.76, y)] for y in np.arange(0.33, 0.58, 0.025)], 0.008) * gr, 0.45)
    shp(cv, rect(0.14, 0.62, 0.86, 0.67), '#c8c0b0', bv=0.008, gl=0.3, sh=0.45)
    for k in range(3):
        x0 = 0.48 + 0.11 * k
        pts = [(x0, 0.60), (x0 + 0.02, 0.70), (x0 + 0.08, 0.76), (x0 + 0.12, 0.72), (x0 + 0.09, 0.67), (x0 + 0.05, 0.72), (x0 + 0.08, 0.84), (x0 + 0.16, 0.92)]
        cm = tube(pts, 0.026, 0.012)
        cv.glow(cm, '#9ae4ff', 0.015, 0.6)
        shp(cv, cm, '#bff0ff', bv=0.006, gl=0.7, sh=0.2, ol=0.45)
    return fin(cv, 'azure')


@reg()
def hz_tech_home_automation():
    cv = Canvas(88406)
    field(cv, '#081634', '#1e3a6a', '#3a6ab8', 0.25)
    K.stars(cv, 15, region=lambda x, y: y < 0.3)
    hs = line([(0.18, 0.88), (0.18, 0.46), (0.50, 0.17), (0.82, 0.46), (0.82, 0.88), (0.18, 0.88)], 0.024)
    hs = union(hs, line([(0.68, 0.33), (0.68, 0.20), (0.74, 0.20), (0.74, 0.38)], 0.02))
    cv.glow(hs, '#8ac8ff', 0.02, 0.6)
    shp(cv, hs, '#e8f4ff', bv=0.004, gl=0.5, sh=0, ol=0.2)
    cx, cy = 0.50, 0.52
    cv.glow(ell(cx, cy, 0.12), '#ffb040', 0.05, 0.8)
    shp(cv, ell(cx, cy, 0.12), '#2a2a34', bv=0.02, gl=0.6, sh=0.4, ol=0.6)
    shp(cv, arc(cx, cy, 0.09, 0.09, 150, 390, 0.018), '#ffb040', bv=0.004, gl=0.6, sh=0, ol=0.3)
    shp(cv, ell(cx + 0.09 * math.cos(math.radians(330)), cy + 0.09 * math.sin(math.radians(330)), 0.02), '#fff0c0', bv=0.006, gl=0.8, sh=0)
    cv.add('#ffd890', ell(cx, cy, 0.035) * 0.7)
    lx, ly = 0.31, 0.74
    cv.glow(ell(lx, ly - 0.03, 0.06), '#ffd060', 0.04, 0.6)
    shp(cv, poly([(lx - 0.06, ly - 0.01), (lx + 0.06, ly - 0.01), (lx + 0.035, ly - 0.08), (lx - 0.035, ly - 0.08)]), '#ffd060', bv=0.008, gl=0.6, sh=0.2)
    shp(cv, union(rect(lx - 0.006, ly - 0.01, lx + 0.006, ly + 0.10), rect(lx - 0.04, ly + 0.09, lx + 0.04, ly + 0.11)), '#c8d4e0', bv=0.004, gl=0.5, sh=0.2)
    wx, wy = 0.69, 0.75
    shp(cv, union(sub(rect(wx - 0.07, wy - 0.07, wx + 0.07, wy + 0.07), rect(wx - 0.055, wy - 0.055, wx + 0.055, wy + 0.055)), rect(wx - 0.006, wy - 0.07, wx + 0.006, wy + 0.07),
                  rect(wx - 0.07, wy - 0.006, wx + 0.07, wy + 0.006)), '#e8f4ff', bv=0.004, gl=0.5, sh=0.2)
    cv.over('#4a7ac8', rect(wx - 0.055, wy - 0.055, wx + 0.055, wy + 0.055) * 0.5)
    for (a0, a1) in ((112, 152), (18, 58)):
        for k in range(3):
            r = 0.15 + 0.035 * k
            am = arc(cx, cy, r, r, a0, a1, 0.009)
            cv.glow(am, '#ffd890', 0.008, 0.5)
            cv.add('#fff0c0', am * 0.9)
    return fin(cv, 'azure')


@reg()
def hz_tech_grown_architecture():
    cv = Canvas(88407)
    field(cv, '#eef2e0', '#c8d8a8', '#ffffff', 0.3)
    shp(cv, ell(0.5, 0.90, 0.42, 0.07), '#7a5a3a', bv=0.02, gl=0.1, sh=0.3)
    cv.over('#5a9a3a', ell(0.5, 0.885, 0.40, 0.05) * 0.6)
    det(cv, union(rect(0.43, 0.64, 0.57, 0.88), ell(0.5, 0.64, 0.07, 0.06)), '#2a1a10', ol=0.5)
    strands = []
    for k in range(7):
        x = 0.24 + 0.52 * k / 6.0
        ph = k * 1.3
        pts = [(x + 0.03 * math.sin(ph + t * 7), 0.88 - 0.42 * t) for t in np.linspace(0, 1, 12)]
        if abs(x - 0.5) < 0.08:
            pts = [(p[0] + (0.10 if x >= 0.5 else -0.10) * max(0, 1 - abs(p[1] - 0.74) / 0.16), p[1]) for p in pts]
        strands.append(pts)
    for sg in (-1, 1):
        for k in range(4):
            y0 = 0.46 + 0.02 * k
            pts = [(0.5 + sg * (0.30 - 0.30 * t) + 0.02 * math.sin(t * 8 + k), y0 - (0.24 - 0.02 * k) * t) for t in np.linspace(0, 1, 12)]
            strands.append(pts)
    for i, pts in enumerate(strands):
        rm = tube(pts, 0.032 - 0.004 * (i % 3), 0.018)
        shp(cv, rm, ('#7a5232', '#8a6040', '#6a4628')[i % 3], bv=0.01, gl=0.35, sh=0.3, ol=0.55)
    for k in range(3):
        y = 0.52 + 0.12 * k
        hp = [(0.20 + 0.60 * t, y + 0.02 * math.sin(t * 9 + k)) for t in np.linspace(0, 1, 16)]
        rm = tube(hp, 0.018, 0.018) * sub(Z() + 1, union(rect(0.43, 0.64, 0.57, 0.88), ell(0.5, 0.64, 0.07, 0.06)))
        shp(cv, rm, '#9a7048', bv=0.006, gl=0.35, sh=0.2, ol=0.5)
    lv = Z()
    for (x, y, a) in ((0.50, 0.17, 90), (0.40, 0.24, 140), (0.60, 0.24, 40), (0.30, 0.32, 160), (0.70, 0.32, 20), (0.22, 0.42, 170), (0.78, 0.42, 10)):
        lv = union(lv, X.leaf(x, y, 0.10, a - 90))
    shp(cv, lv, '#5ab040', bv=0.012, gl=0.4, sh=0.3, ol=0.55)
    return fin(cv, 'azure')


@reg()
def hz_glaziers_shop():
    cv = Canvas(88411)
    cv.fill(vgrad('#6a4a30', '#3a2818', 0.0, 1.0))
    texture(cv, Z() + 1, 0.15, 10, 0.45)
    for (x, c) in ((0.10, '#a8d0b8'), (0.16, '#c8e0d0'), (0.84, '#b8d8c8')):
        shp(cv, rect(x - 0.03, 0.10, x + 0.03, 0.62), c, bv=0.006, gl=0.6, sh=0.3, ol=0.45)
    shp(cv, rect(0.04, 0.70, 0.96, 0.76), '#9a6a3a', bv=0.01, gl=0.35, sh=0.5)
    shp(cv, rects([(0.08, 0.76, 0.13, 0.96), (0.87, 0.76, 0.92, 0.96)]), '#7a4e28', bv=0.006, sh=0.4)
    pm = rr(0.42, 0.42, 0.50, 0.62, 6, 0.0)
    shp(cv, pm, '#5a5e64', bv=0.012, gl=0.4, sh=0.6, ol=0.7)
    inner = rr(0.42, 0.42, 0.46, 0.58, 6, 0.0)
    cv.over('#bfe0c4', inner)
    cv.over('#e8f6e0', inner * np.clip((noise(cv.rng, 14, 2) - 0.45) * 2.5, 0, 1) * 0.6)
    segs = []
    for k in range(-8, 9):
        o = k * 0.07
        segs.append([(0.42 + o - 0.5, 0.42 - 0.5), (0.42 + o + 0.5, 0.42 + 0.5)])
        segs.append([(0.42 + o + 0.5, 0.42 - 0.5), (0.42 + o - 0.5, 0.42 + 0.5)])
    lm = rot(lines(segs, 0.012), 6, 0.42, 0.42) * inner
    shp(cv, lm, '#6a6e74', bv=0.003, gl=0.5, sh=0.15, ol=0.4)
    cv.add('#ffffff', rr(0.34, 0.30, 0.06, 0.40, 6 + 25, 0.0) * inner * 0.18)
    cv.add('#ffffff', inner * vmask(0.72, 0.12) * 0.12)
    cx_, cy_ = 0.80, 0.665
    shp(cv, ring(cx_, cy_, 0.07, 0.035, 0.026), '#8a9098', bv=0.008, gl=0.5, sh=0.45, ol=0.6)
    shp(cv, ring(cx_, cy_, 0.035, 0.017, 0.016), '#7a8088', bv=0.005, gl=0.5, sh=0.2, ol=0.5)
    shp(cv, rr(0.66, 0.69, 0.16, 0.025, -12, 0.01), '#c89a5a', bv=0.008, gl=0.5, sh=0.45)
    shp(cv, ell(0.735, 0.675, 0.014, 0.014), '#b8c0c8', bv=0.004, gl=0.8, sh=0.2)
    return fin(cv, 'bronze')


@reg()
def hz_valve_closets():
    cv = Canvas(88412)
    cv.fill(vgrad('#c8d4c4', '#9aaa98', 0.0, 0.7))
    pn = rects([(0.08, 0.08, 0.46, 0.38), (0.54, 0.08, 0.92, 0.38)])
    cv.mul(sub(pn, ndi.minimum_filter(pn, size=7)), 0.3)
    cv.add('#ffffff', sub(shift(pn, -0.006, -0.006), pn) * 0.3)
    fl = band(0.80, 1.02)
    cv.over(vgrad('#8a6a48', '#5a4028', 0.8, 1.0), fl)
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.86, 0.93)], 0.004) * fl, 0.35)
    shp(cv, rect(0.18, 0.50, 0.82, 0.86), '#7a2c1a', bv=0.015, gl=0.45, sh=0.55, ol=0.65)
    shp(cv, rect(0.24, 0.56, 0.76, 0.82), '#6a2414', bv=0.008, depth=-0.8, gl=0.3, sh=0, ol=0.4)
    top = poly([(0.16, 0.50), (0.84, 0.50), (0.78, 0.40), (0.22, 0.40)])
    shp(cv, top, '#8a3420', bv=0.01, gl=0.5, sh=0.3, ol=0.6)
    shp(cv, poly([(0.26, 0.40), (0.66, 0.40), (0.62, 0.12), (0.30, 0.12)]), '#8a3420', bv=0.012, gl=0.45, sh=0.4, ol=0.6)
    bowl = ell(0.44, 0.455, 0.14, 0.035)
    shp(cv, bowl, '#f6f6f2', bv=0.008, depth=-0.8, gl=0.6, sh=0, ol=0.6)
    cv.over('#c8d8e8', ell(0.44, 0.46, 0.08, 0.018) * 0.7)
    shp(cv, rect(0.66, 0.43, 0.78, 0.46), '#c89a40', bv=0.006, gl=0.8, sh=0.3)
    shp(cv, tube([(0.72, 0.445), (0.73, 0.38), (0.76, 0.34)], 0.03, 0.026), '#e0b450', bv=0.01, gl=0.8, sh=0.35, ol=0.55)
    shp(cv, tube([(0.18, 0.74), (0.10, 0.76), (0.08, 0.84), (0.10, 0.95)], 0.05, 0.05), '#8a8e94', bv=0.015, gl=0.4, sh=0.45, ol=0.6)
    shp(cv, ell(0.10, 0.80, 0.035, 0.012), '#7a7e84', bv=0.004, gl=0.4, sh=0.1)
    return fin(cv, 'bronze')


@reg()
def hz_public_wash_house():
    cv = Canvas(88413)
    vx, vy = 0.40, 0.40
    cv.fill(vgrad('#a85a3c', '#7a3a24', 0.0, 1.0))
    bricks(cv, Z() + 1, XMIN, XMAX, 0.0, 1.0, 0.06, 0.03, '#4a1a10', 0.35, w=0.003)
    ceil = poly([(XMIN, -0.02), (XMAX, -0.02), (vx + 0.16, vy - 0.12), (vx - 0.16, vy - 0.12)])
    cv.over('#5a4a42', ceil)
    for k in range(5):
        t = k / 4.0
        y = -0.02 + (vy - 0.12 + 0.02) * t
        cv.add('#e8f0f4', poly([(vx - 0.5 * (1 - t) - 0.16 * t + 0.1, y), (vx + 0.5 * (1 - t) + 0.16 * t - 0.1, y), (vx + 0.4 * (1 - t) + 0.12 * t, y + 0.03), (vx - 0.4 * (1 - t) - 0.12 * t, y + 0.03)]) * 0.5)
    cv.over('#7a3a24', rect(vx - 0.16, vy - 0.12, vx + 0.16, vy + 0.16))
    fl = poly([(XMIN, 1.02), (XMAX, 1.02), (vx + 0.16, vy + 0.16), (vx - 0.16, vy + 0.16)])
    cv.over(vgrad('#8a8a84', '#5a5a56', vy, 1.0), fl)
    for k in range(5):
        t = (4 - k) / 4.0
        s = 0.07 + 0.20 * t
        x = vx - 0.05 - 0.21 * t
        b = vy + 0.20 + 0.56 * t
        tb = union(rect(x - s * 0.5, b - s * 0.55, x + s * 0.5, b), ell(x, b, s * 0.5, s * 0.12))
        shp(cv, tb, '#9a6a3a', bv=s * 0.08, gl=0.3, sh=0.4)
        cv.mul(union(band(b - s * 0.45, b - s * 0.40), band(b - s * 0.15, b - s * 0.10)) * tb, 0.4)
        cv.over('#6ab0d0', ell(x, b - s * 0.55, s * 0.46, s * 0.1))
        K.puff(cv, x, b - s * 0.75, s * 0.3, n=5, col='#f4f6f8', drift=(0.01, -s * 0.4), a=0.5)
    x, s = 0.76, 0.62
    h1, h2 = (0.55, 0.66), (0.63, 0.55)
    o = P(cv, x, 0.98, s, -1, '#3e4e5a', 'light', hat='cloth', hatc='#7a3a4a', robe=0.0, robec='#2e3440', hand=h1, hand2=h2, sleeve='#e8e2d8')
    sy = 0.98 - 0.755 * s
    shawl = poly([(x - 0.085, sy - 0.005), (x + 0.085, sy - 0.005), (x + 0.07, sy + 0.08), (x, sy + 0.16), (x - 0.07, sy + 0.08)])
    shp(cv, shawl, '#8a3a4a', bv=0.012, gl=0.25, sh=0.3, ol=0.55)
    cv.mul(lines([[(x - 0.08 + 0.03 * k, sy), (x - 0.02 + 0.03 * k, sy + 0.14)] for k in range(6)] + [[(x - 0.08, sy + 0.03 + 0.03 * k), (x + 0.08, sy + 0.03 + 0.03 * k)] for k in range(4)],
                 0.005) * shawl, 0.3)
    sheet = union(tube([h2, (0.60, 0.60), h1], 0.05, 0.05), tube([h1, (0.53, 0.76), (0.535, 0.88)], 0.05, 0.075))
    shp(cv, sheet, '#f6f6f2', bv=0.015, gl=0.4, sh=0.4, ol=0.55)
    cv.mul(lines([[(0.60 + 0.012 * k, 0.535 + 0.03 * k), (0.645 - 0.012 * k + 0.0, 0.57 + 0.03 * k)] for k in range(4)] +
                 [[(0.505, 0.68 + 0.035 * k), (0.56, 0.70 + 0.035 * k)] for k in range(6)], 0.006) * sheet, 0.4)
    shp(cv, ells([(h1[0], h1[1], 0.022, 0.02), (h2[0], h2[1], 0.022, 0.02)]), SKIN['light'], bv=0.006, gl=0.3, sh=0.2, ol=0.55)
    shp(cv, union(*[X.drop(0.52 + 0.025 * k, 0.92 + 0.02 * (k % 2), 0.03) for k in range(3)]), '#7ac0e8', bv=0.006, gl=0.7, sh=0.1, ol=0.4)
    return fin(cv, 'bronze')


def mill(cv, x0, x1, top, base, col='#d8b070', roof='#5a6068', rows=4):
    w = x1 - x0
    shp(cv, rect(x0, top, x1, base), col, bv=0.008, gl=0.2, sh=0.4)
    texture(cv, rect(x0, top, x1, base), 0.12, 30, 0.45)
    shp(cv, poly([(x0 - 0.005, top + 0.004), (x0 + 0.01, top - (base - top) * 0.10), (x1 - 0.01, top - (base - top) * 0.10), (x1 + 0.005, top + 0.004)]), roof,
        bv=0.006, gl=0.3, sh=0.25)
    ws = []
    nw = max(6, int(w / 0.03))
    for r in range(rows):
        for k in range(nw):
            x = x0 + w * (k + 0.5) / nw
            y = top + (base - top) * (0.10 + 0.86 * r / rows)
            ws.append((x - w * 0.25 / nw, y, x + w * 0.25 / nw, y + (base - top) * 0.6 / rows))
    det(cv, rects(ws), '#3a3a40', gl=0.3, ol=0.25)
    for (a, b) in ((x0 + w * 0.40, x0 + w * 0.47),):
        shp(cv, rect(a, top - (base - top) * 0.35, b, base), lighten(col, 0.06), bv=0.006, gl=0.2, sh=0.3)
        shp(cv, poly([(a - 0.004, top - (base - top) * 0.35), ((a + b) / 2, top - (base - top) * 0.55), (b + 0.004, top - (base - top) * 0.35)]), roof, bv=0.004, sh=0.2)


def campanile(cv, cx, top, base, w, col='#dcb878'):
    """The mill's Italianate chimney: a tall square shaft with a cornice and an arcaded top."""
    shp(cv, poly([(cx - w * 0.55, base), (cx - w * 0.45, top + w * 1.2), (cx + w * 0.45, top + w * 1.2), (cx + w * 0.55, base)]), col, bv=w * 0.2, gl=0.25, sh=0.45)
    cv.mul(poly([(cx + w * 0.1, base), (cx + w * 0.1, top + w * 1.2), (cx + w * 0.45, top + w * 1.2), (cx + w * 0.55, base)]), 0.12)
    shp(cv, rect(cx - w * 0.62, top + w * 1.05, cx + w * 0.62, top + w * 1.25), lighten(col, 0.06), bv=w * 0.06, gl=0.3, sh=0.3)
    shp(cv, rect(cx - w * 0.52, top + w * 0.2, cx + w * 0.52, top + w * 1.05), col, bv=w * 0.12, gl=0.25, sh=0.2)
    det(cv, union(rect(cx - w * 0.3, top + w * 0.45, cx - w * 0.06, top + w * 0.95), rect(cx + w * 0.06, top + w * 0.45, cx + w * 0.3, top + w * 0.95),
                  ell(cx - w * 0.18, top + w * 0.45, w * 0.12, w * 0.1), ell(cx + w * 0.18, top + w * 0.45, w * 0.12, w * 0.1)), '#3a3028', ol=0.3)
    shp(cv, rect(cx - w * 0.66, top, cx + w * 0.66, top + w * 0.22), lighten(col, 0.08), bv=w * 0.06, gl=0.3, sh=0.3)


def terrace_row(cv, x0, x1, base, h, col='#d8b47a', roof='#4a5058', n=6, door='#3a4a3a'):
    w = x1 - x0
    shp(cv, rect(x0, base - h, x1, base), col, bv=0.006, gl=0.2, sh=0.4)
    shp(cv, poly([(x0 - 0.005, base - h + 0.003), (x0 + 0.01, base - h - h * 0.40), (x1 - 0.01, base - h - h * 0.40), (x1 + 0.005, base - h + 0.003)]), roof, bv=0.006, gl=0.3, sh=0.25)
    ch, ds, ws = [], [], []
    for k in range(n):
        a = x0 + w * k / n
        b = a + w / n
        ch.append((b - w / n * 0.2, base - h - h * 0.62, b - w / n * 0.05, base - h - h * 0.3))
        ds.append((a + w / n * 0.15, base - h * 0.55, a + w / n * 0.35, base))
        ws.append((a + w / n * 0.5, base - h * 0.6, a + w / n * 0.8, base - h * 0.25))
        ws.append((a + w / n * 0.2, base - h * 0.92, a + w / n * 0.45, base - h * 0.68))
        ws.append((a + w / n * 0.55, base - h * 0.92, a + w / n * 0.8, base - h * 0.68))
    shp(cv, rects(ch), darken(col, 0.1), bv=0.004, sh=0.2)
    det(cv, rects(ds), door, ol=0.3)
    det(cv, rects(ws), '#3a4652', gl=0.3, ol=0.3)


@reg(splash=True)
def hz_saltaire():
    cv = Canvas(88414)
    if SPL:
        return _saltaire_splash(cv)
    sky2(cv, '#5a94d0', '#e8eef0', horizon=0.56, clouds=0.3)
    K.hills(cv, 0.40, '#7aa058', amp=0.03)
    mill(cv, 0.08, 0.76, 0.34, 0.58, rows=4)
    campanile(cv, 0.84, 0.10, 0.60, 0.075)
    cv.over(vgrad('#6aa0a0', '#3a6a6a', 0.58, 0.66), band(0.58, 0.66))
    wave_lines(cv, XMIN, XMAX, 0.59, 0.65, 10, '#ffffff', 0.005, 0.35)
    K.land(cv, '#6a9a4a', 0.66, haze_col=None)
    terrace_row(cv, 0.06, 0.94, 0.90, 0.15, n=6)
    return fin(cv, 'gold', 'gold')


def _saltaire_splash(cv):
    sky2(cv, '#5a94d0', '#eef2ee', horizon=0.40, clouds=0.35)
    K.hills(cv, 0.22, '#7aa058', amp=0.04)
    cv.over(vgrad('#7ab0b0', '#4a7a7a', 0.26, 0.30), band(0.262, 0.295))
    K.land(cv, '#6a9a4a', 0.295, haze_col=None)
    mill(cv, -0.12, 0.92, 0.22, 0.44, rows=5)
    campanile(cv, 1.02, 0.02, 0.46, 0.07)
    cv.over(vgrad('#6aa0a8', '#3a6a72', 0.46, 0.52), band(0.465, 0.515))
    shp(cv, rect(XMIN, 0.455, XMAX, 0.468), '#a89a7a', bv=0.003, sh=0.2)
    shp(cv, poly([(0.06, 0.505), (0.40, 0.505), (0.38, 0.52), (0.08, 0.52)]), '#4a3a2a', bv=0.004, gl=0.3, sh=0.3)
    shp(cv, rect(0.12, 0.49, 0.30, 0.505), '#8a6a44', bv=0.003, sh=0.2)
    small_quad(cv, 0.52, 0.462, 0.04, -1, '#6a4a2a', 'horse')
    shp(cv, line([(0.40, 0.505), (0.49, 0.445)], 0.002), '#2a2a2a', bv=0.0, sh=0, ol=0)
    br = sub(rect(0.62, 0.44, 0.76, 0.53), ell(0.69, 0.53, 0.04, 0.05))
    shp(cv, br, '#c8a868', bv=0.006, gl=0.2, sh=0.3)
    for k, x in enumerate((0.645, 0.665, 0.69, 0.72)):
        o = tiny(cv, x, 0.445, 0.07, ('#5a4a6a', '#3a4a5a', '#6a3a3a', '#4a5a4a')[k], SKIN['pale'], d=1, robe=True, hat='hair', hatc='#4a3020')
        cv.over('#f6f4ee', rect(x - 0.008, 0.415, x + 0.008, 0.44) * 0.95)
    K.land(cv, '#78a854', 0.53, haze_col=None)
    for side in (-1, 1):
        for k in range(5):
            t = k / 4.0
            b = 0.60 + 0.38 * t
            h = 0.05 + 0.16 * t
            if side < 0:
                x0, x1 = -0.25 + 0.05 * (1 - t), 0.30 - 0.20 * t - 0.02
            else:
                x0, x1 = 0.46 + 0.08 * t, 0.66 + 0.22 * t
            terrace_row(cv, x0, x1, b, h, n=3 + k // 2)
    hall = rect(0.96, 0.52, 1.24, 0.74)
    shp(cv, hall, '#dcb878', bv=0.008, gl=0.2, sh=0.4)
    shp(cv, poly([(0.94, 0.525), (1.10, 0.44), (1.26, 0.525)]), '#5a6068', bv=0.006, sh=0.3)
    det(cv, rects([(x, 0.58, x + 0.03, 0.66) for x in np.arange(0.99, 1.22, 0.06)]), '#3a4652', gl=0.3, ol=0.3)
    det(cv, union(rect(1.08, 0.64, 1.12, 0.74), ell(1.10, 0.64, 0.02, 0.02)), '#4a3a2a', ol=0.3)
    for (x, c) in ((0.98, '#c84a3a'), (1.04, '#3a6ab0'), (1.16, '#e8c040'), (1.22, '#5a8a3a')):
        tiny(cv, x, 0.80, 0.08, c, SKIN['light'], d=1 if x < 1.1 else -1, arm=120, arm2=40)
    shp(cv, ell(1.10, 0.79, 0.012, 0.012), '#f2f2ee', bv=0.004, gl=0.4, sh=0.2)
    shp(cv, rects([(0.84, 0.60, 0.845, 0.72), (0.94, 0.60, 0.945, 0.72)]), '#6a5a4a', bv=0.001, sh=0.1)
    shp(cv, curve([(0.84, 0.61), (0.89, 0.625), (0.94, 0.61)], 0.002), '#4a4a4a', bv=0, sh=0)
    for (x, c) in ((0.855, '#f6f4ee'), (0.875, '#e8eef6'), (0.90, '#f6f4ee'), (0.92, '#f2e6e6')):
        shp(cv, rect(x - 0.008, 0.618, x + 0.008, 0.65), c, bv=0.002, gl=0.2, sh=0.2, ol=0.35)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_launderette():
    cv = Canvas(88415)
    cv.fill('#bfe6e0')
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in np.arange(0.0, 0.5, 0.06)] + [[(x, 0.0), (x, 0.5)] for x in np.arange(-0.2, 1.3, 0.06)], 0.004) * band(-0.1, 0.5), 0.15)
    cv.over('#f2f2ee', band(0.5, 0.86))
    cv.over('#9aa2aa', band(0.86, 1.1))
    cv.mul(lines([[(x, 0.86), (x + (x - 0.5) * 0.4, 1.02)] for x in np.arange(-0.2, 1.3, 0.1)], 0.004) * band(0.86, 1.1), 0.25)
    for (x, dr) in ((0.20, 'plain'), (0.50, 'laundry'), (0.80, 'plain')):
        washer(cv, x, 0.58, 0.28, 0.50, door=dr)
    shp(cv, rect(0.04, 0.84, 0.96, 0.87), '#7a828a', bv=0.004, sh=0.2)
    return fin(cv, 'steel')


def frankfurt_room(cv, vx, vy, win=True, bins=True, detail=1.0):
    """The narrow fitted kitchen in one-point perspective from the doorway."""
    W_ = poly
    cv.fill(vgrad('#f2f2ee', '#d8dcd8', 0.0, 1.0))
    back = rect(vx - 0.12, vy - 0.20, vx + 0.12, vy + 0.10)
    cv.over('#e8ecea', back)
    if win:
        wm = rect(vx - 0.09, vy - 0.17, vx + 0.09, vy + 0.0)
        cv.over(vgrad('#9ac8ec', '#e8f2f6', vy - 0.17, vy), wm)
        cv.over('#f6f6f2', union(rect(vx - 0.08, vy - 0.06, vx - 0.02, vy), rect(vx + 0.01, vy - 0.08, vx + 0.08, vy)) * wm)
        cv.over('#6aa04a', rect(vx - 0.09, vy - 0.02, vx + 0.09, vy) * wm)
        shp(cv, union(sub(rect(vx - 0.095, vy - 0.175, vx + 0.095, vy + 0.005), wm), rect(vx - 0.004, vy - 0.17, vx + 0.004, vy)), '#f6f6f2', bv=0.004, gl=0.3, sh=0.2)
    lw = W_([(XMIN - 0.2, -0.3), (vx - 0.12, vy - 0.20), (vx - 0.12, vy + 0.10), (XMIN - 0.2, 1.3)])
    rw = W_([(XMAX + 0.2, -0.3), (vx + 0.12, vy - 0.20), (vx + 0.12, vy + 0.10), (XMAX + 0.2, 1.3)])
    fl = W_([(XMIN - 0.2, 1.3), (vx - 0.12, vy + 0.10), (vx + 0.12, vy + 0.10), (XMAX + 0.2, 1.3)])
    cv.over('#e6e8e4', lw)
    cv.over('#e0e2de', rw)
    cv.over(vgrad('#6a6a6e', '#3a3a3e', vy, 1.0), fl)

    def L(t, y):
        """point on the left wall plane at depth t (0 near .. 1 far) and height factor y (-1 ceiling .. 1 floor)"""
        x = (XMIN - 0.2) + (vx - 0.12 - (XMIN - 0.2)) * t
        yy = vy + (y * 0.15 if y > 0 else y * 0.20) + ((1.3 - vy - 0.10) if y > 0 else (vy - 0.20 + 0.3)) * (1 - t) * (abs(y) if y > 0 else abs(y)) * (1 if y > 0 else -1) * 0 + 0
        return x
    bg = '#3e8a86'
    for (y0, y1) in ((0.08, 0.30), (0.62, 0.98)):
        for k in range(4):
            t0, t1 = 0.12 + 0.20 * k, 0.12 + 0.20 * k + 0.18
            def pL(t, yy):
                x = (XMIN - 0.2) + (vx - 0.12 - (XMIN - 0.2)) * t
                ytop = -0.3 + (vy - 0.20 + 0.3) * t
                ybot = 1.3 + (vy + 0.10 - 1.3) * t
                return (x, ytop + (ybot - ytop) * yy)
            m = W_([pL(t0, y0), pL(t1, y0), pL(t1, y1), pL(t0, y1)])
            shp(cv, m, bg, bv=0.006, gl=0.35, sh=0.2, ol=0.45)
            hx, hy = pL((t0 + t1) / 2 + 0.06, (y0 + y1) / 2)
            det(cv, ell(hx, hy, 0.008, 0.012), '#d8dce0', gl=0.6)

    def pR(t, yy):
        x = (XMAX + 0.2) + (vx + 0.12 - (XMAX + 0.2)) * t
        ytop = -0.3 + (vy - 0.20 + 0.3) * t
        ybot = 1.3 + (vy + 0.10 - 1.3) * t
        return (x, ytop + (ybot - ytop) * yy)
    shp(cv, W_([pR(0.10, 0.06), pR(0.95, 0.06), pR(0.95, 0.30), pR(0.10, 0.30)]), bg, bv=0.006, gl=0.35, sh=0.2, ol=0.45)
    shp(cv, W_([pR(0.10, 0.55), pR(0.98, 0.55), pR(0.98, 0.585), pR(0.10, 0.585)]), '#d8d4c8', bv=0.004, gl=0.3, sh=0.3)
    if bins:
        nb = 7
        for k in range(nb):
            t0 = 0.14 + 0.11 * k
            t1 = t0 + 0.085
            m = W_([pR(t0, 0.60), pR(t1, 0.60), pR(t1, 0.70), pR(t0, 0.70)])
            shp(cv, m, '#c8ccd2', bv=0.004, gl=0.6, sh=0.2, ol=0.45)
            hx, hy = pR((t0 + t1) / 2, 0.665)
            det(cv, ell(hx, hy, 0.012 * (1.2 - t0), 0.006 * (1.2 - t0)), '#5a6068', gl=0.5)
            lx, ly = pR((t0 + t1) / 2, 0.625)
            det(cv, rect(lx - 0.012 * (1.2 - t0), ly - 0.006 * (1.2 - t0), lx + 0.012 * (1.2 - t0), ly + 0.006 * (1.2 - t0)), '#f6f4ec')
    shp(cv, W_([pR(0.10, 0.72), pR(0.98, 0.72), pR(0.98, 0.98), pR(0.10, 0.98)]), bg, bv=0.006, gl=0.35, sh=0.2, ol=0.45)


@reg(splash=True)
def hz_frankfurt_kitchen():
    cv = Canvas(88416)
    if SPL:
        return _frankfurt_splash(cv)
    frankfurt_room(cv, 0.52, 0.44)
    return fin(cv, 'gold', 'gold')


def _frankfurt_splash(cv):
    cv.fill(vgrad('#f2f0ea', '#dcdcd6', 0.0, 1.0))
    lr = rect(XMIN, 0.06, 0.16, 0.92)
    cv.over(vgrad('#f2e2c0', '#d8c098', 0.06, 0.92), lr)
    shp(cv, rect(-0.20, 0.60, 0.10, 0.64), '#8a5a32', bv=0.006, gl=0.3, sh=0.4)
    shp(cv, rects([(-0.18, 0.64, -0.165, 0.84), (0.08, 0.64, 0.095, 0.84)]), '#6a4422', bv=0.003, sh=0.3)
    shp(cv, rect(-0.12, 0.56, -0.02, 0.60), '#f6f4ee', bv=0.004, sh=0.3)
    o = P(cv, 0.04, 0.80, 0.30, -1, '#c84a3a', 'light', hat='hair', hairc='#c8984a', robe=0.15, hand=(-0.02, 0.58))
    shp(cv, rect(0.07, 0.62, 0.13, 0.86), '#8a5a32', bv=0.004, sh=0.3)
    det(cv, rect(-0.21, 0.12, -0.05, 0.36), '#5a7a9a', ol=0.3)
    shp(cv, rect(0.15, 0.04, 0.29, 0.94), '#3e8a86', bv=0.008, gl=0.3, sh=0.5)
    cv.mul(rects([(0.17, 0.08, 0.27, 0.48), (0.17, 0.52, 0.27, 0.90)]) * 1.0, 0.15)
    shp(cv, rect(0.25, 0.46, 0.27, 0.56), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2)
    fl = band(0.90, 1.02)
    cv.over('#4a4a4e', fl)
    shp(cv, rect(0.30, 0.06, 0.82, 0.30), '#3e8a86', bv=0.008, gl=0.35, sh=0.3)
    cv.mul(lines([[(x, 0.06), (x, 0.30)] for x in np.arange(0.43, 0.82, 0.13)], 0.004), 0.4)
    shp(cv, rect(0.30, 0.55, 1.25, 0.585), '#d8d4c8', bv=0.004, gl=0.3, sh=0.4)
    for k, x in enumerate(np.arange(0.31, 0.62, 0.045)):
        shp(cv, rect(x, 0.60, x + 0.04, 0.70), '#c8ccd2', bv=0.004, gl=0.6, sh=0.2, ol=0.45)
        det(cv, rect(x + 0.008, 0.61, x + 0.032, 0.625), '#f6f4ec', ol=0.3)
        det(cv, ell(x + 0.02, 0.67, 0.008, 0.004), '#5a6068', gl=0.5)
    shp(cv, rect(0.30, 0.72, 0.62, 0.92), '#3e8a86', bv=0.008, gl=0.35, sh=0.3)
    shp(cv, rect(0.64, 0.52, 0.84, 0.92), '#2a2a2e', bv=0.008, gl=0.4, sh=0.4)
    shp(cv, rect(0.64, 0.52, 0.84, 0.56), '#e8e8e4', bv=0.004, gl=0.5, sh=0.2)
    for x in (0.69, 0.79):
        shp(cv, ell(x, 0.515, 0.03, 0.008), '#3a3a40', bv=0.003, gl=0.5, sh=0.1)
    det(cv, rect(0.67, 0.62, 0.81, 0.82), '#3a3a40', ol=0.4)
    shp(cv, ell(0.74, 0.50, 0.04, 0.018) * band(-1, 0.505), '#c8ccd2', bv=0.006, gl=0.7, sh=0.2)
    wm = rect(0.88, 0.10, 1.22, 0.52)
    cv.over(vgrad('#7ab4e8', '#e2eef6', 0.10, 0.40), wm)
    for (a, b, t) in ((0.90, 1.00, 0.30), (1.02, 1.14, 0.26), (1.15, 1.22, 0.32)):
        cv.over('#f6f6f2', rect(a, t, b, 0.44) * wm)
        cv.over('#3a4a5a', rect(a + 0.01, t + 0.04, b - 0.01, t + 0.06) * wm)
    cv.over('#6aa04a', rect(0.88, 0.44, 1.22, 0.52) * wm)
    for x in (0.93, 1.08, 1.19):
        cv.over('#4a8a3a', ell(x, 0.44, 0.03, 0.03) * wm)
    shp(cv, union(sub(rect(0.865, 0.085, 1.235, 0.535), wm), rect(1.045, 0.10, 1.055, 0.52), rect(0.88, 0.30, 1.22, 0.31)), '#f6f6f2', bv=0.005, gl=0.3, sh=0.3)
    shp(cv, rect(0.86, 0.72, 1.25, 0.92), '#3e8a86', bv=0.008, gl=0.35, sh=0.3)
    o = P(cv, 1.04, 0.95, 0.48, 1, '#5a7aa8', 'light', hat='bun', hatc='#6a4a2a', robe=0.12, robec='#f2f0ea', hand=(1.12, 0.56), hand2=(1.10, 0.57))
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_capstone_home():
    cv = Canvas(88417)
    if SPL:
        return _weissenhof_splash(cv)
    cv.fill(vgrad('#f4f2ec', '#dcd8ce', 0.0, 1.0))
    texture(cv, Z() + 1, 0.06, 10, 0.45)
    shp(cv, rect(0.15, 0.15, 0.85, 0.85), '#141414', bv=0.012, gl=0.3, sh=0.6, ol=0.6)
    hs = line([(0.27, 0.75), (0.27, 0.45), (0.50, 0.26), (0.73, 0.45), (0.73, 0.75), (0.27, 0.75)], 0.035)
    shp(cv, hs, '#f6f4ee', bv=0.006, gl=0.3, sh=0, ol=0.2)
    pot = poly([(0.43, 0.71), (0.57, 0.71), (0.555, 0.52), (0.445, 0.52)])
    lid = union(ell(0.50, 0.52, 0.06, 0.02), ell(0.50, 0.49, 0.018, 0.016))
    spout = poly([(0.44, 0.62), (0.38, 0.54), (0.36, 0.545), (0.43, 0.67)])
    handle = arc(0.575, 0.615, 0.045, 0.06, 270, 450, 0.016)
    shp(cv, union(pot, lid, spout, handle), '#d82a1e', bv=0.012, gl=0.5, sh=0.3, ol=0.5)
    return fin(cv, 'silver', 'silver')


def white_cube(cv, x0, x1, top, base, ribbon_rows=1, terrace=False, pilotis=False, side=0.03):
    w = x1 - x0
    body_b = base - (0.05 if pilotis else 0.0)
    shp(cv, rect(x0, top, x1, body_b), '#f6f6f2', bv=0.006, gl=0.2, sh=0.45)
    shp(cv, poly([(x1, top), (x1 + side, top - side * 0.5), (x1 + side, body_b - side * 0.5), (x1, body_b)]), '#d8dce0', bv=0.004, sh=0.1)
    for r in range(ribbon_rows):
        y = top + (body_b - top) * (0.22 + 0.42 * r)
        det(cv, rect(x0 + w * 0.08, y, x1 - w * 0.08, y + (body_b - top) * 0.16), '#3a4a5a', gl=0.4, ol=0.3)
    if terrace:
        shp(cv, union(rect(x0, top - 0.012, x0 + w * 0.6, top - 0.008), rects([(x, top - 0.03, x + 0.003, top) for x in np.arange(x0, x0 + w * 0.6, 0.02)])), '#2a2a2e', bv=0.001, sh=0.1)
    if pilotis:
        shp(cv, rects([(x0 + w * k, body_b, x0 + w * k + 0.008, base) for k in (0.1, 0.5, 0.9)]), '#e8e8e4', bv=0.002, sh=0.3)


def tube_chair(cv, x, base, s, seat='#1e1e22', chrome='#d0d6dc'):
    """Cantilever chair of bent steel tube, side view, facing right; s = height."""
    fr = union(line([(x - s * 0.05, base), (x + s * 0.40, base), (x + s * 0.40, base - s * 0.02)], s * 0.035),
               curve([(x + s * 0.40, base - s * 0.01), (x + s * 0.44, base - s * 0.25), (x + s * 0.40, base - s * 0.48)], s * 0.035),
               line([(x + s * 0.40, base - s * 0.48), (x, base - s * 0.48), (x - s * 0.02, base - s * 1.0)], s * 0.035))
    shp(cv, fr, chrome, bv=s * 0.01, gl=0.9, sh=0.35, ol=0.5)
    shp(cv, union(rect(x - s * 0.01, base - s * 0.52, x + s * 0.38, base - s * 0.46), rect(x - s * 0.04, base - s * 0.95, x + s * 0.02, base - s * 0.62)), seat, bv=s * 0.01, gl=0.4, sh=0.2)


def _weissenhof_splash(cv):
    sky2(cv, '#3a84d8', '#e2eef6', horizon=0.40, clouds=0.25)
    hill = poly([(XMIN, 0.70), (0.30, 0.56), (0.80, 0.40), (XMAX, 0.30), (XMAX, 1.1), (XMIN, 1.1)], soft=1.0)
    cv.over(vgrad('#8ac060', '#4a8a3a', 0.3, 1.0), hill)
    for (x0, x1, t, b, rr_, ter, pil) in ((0.86, 1.08, 0.20, 0.38, 2, True, False), (1.10, 1.24, 0.22, 0.34, 1, False, True), (0.52, 0.72, 0.26, 0.46, 2, True, False),
                                          (0.22, 0.40, 0.36, 0.56, 1, False, False), (-0.10, 0.14, 0.44, 0.64, 2, True, True), (0.74, 0.86, 0.34, 0.44, 1, False, False)):
        white_cube(cv, x0, x1, t, b, rr_, ter, pil)
    shp(cv, curve([(0.72, 0.30), (0.79, 0.33), (0.86, 0.30)], 0.003), '#4a4a4a', bv=0, sh=0)
    shp(cv, poly([(0.745, 0.31), (0.835, 0.31), (0.83, 0.38), (0.75, 0.38)]), '#d8281e', bv=0.004, gl=0.3, sh=0.3)
    pm = ribbon(cr([(0.10, 0.98), (0.40, 0.72), (0.60, 0.58), (0.90, 0.46), (1.20, 0.40)], 8, closed=False), 0.10, 0.03, soft=1.0)
    cv.over('#e8dcc0', pm)
    vis = ((0.42, 0.72, 0.16, '#e8e0cc', 'bowler', '#8a7a5a', None), (0.48, 0.66, 0.14, '#c8a8b8', 'bowler', '#5a3a5a', 0.15),
           (0.64, 0.57, 0.12, '#f2eee4', 'bowler', '#3a3a3a', None), (0.70, 0.555, 0.11, '#a8c0d8', 'bowler', '#2a3a5a', 0.15), (0.92, 0.47, 0.09, '#e8e0cc', 'bowler', '#5a4a3a', None))
    for (x, b, s, c, h, hc, rb) in vis:
        P(cv, x, b, s, 1, c, 'pale', hat=h, hatc=hc, robe=rb, legc='#d8d2c4' if rb is None else '#e8c8b8')
    shp(cv, rect(0.0, 0.80, 0.58, 0.84), '#f2f0ea', bv=0.006, gl=0.3, sh=0.5)
    shp(cv, rects([(0.02, 0.84, 0.035, 0.98), (0.545, 0.84, 0.56, 0.98)]), '#2a2a2e', bv=0.002, sh=0.3)
    for x in (0.08, 0.40):
        shp(cv, union(rect(x - 0.004, 0.66, x + 0.004, 0.80), rect(x - 0.03, 0.79, x + 0.03, 0.80)), '#d0d6dc', bv=0.002, gl=0.8, sh=0.3)
        cv.glow(ell(x, 0.64, 0.04), '#fff6d8', 0.02, 0.4)
        shp(cv, ell(x, 0.64, 0.038), '#f8f6ee', bv=0.012, gl=0.6, sh=0.3)
    shp(cv, union(poly([(0.20, 0.80), (0.28, 0.80), (0.27, 0.72), (0.21, 0.72)]), ell(0.24, 0.72, 0.03, 0.01), poly([(0.20, 0.76), (0.165, 0.73), (0.172, 0.725), (0.205, 0.745)])),
        '#e8e8e4', bv=0.006, gl=0.8, sh=0.3)
    for k in range(3):
        shp(cv, ell(0.32 + 0.04 * k, 0.795 - 0.006 * k, 0.03, 0.008), '#f6f6f2', bv=0.003, gl=0.5, sh=0.3)
    tube_chair(cv, 0.66, 0.98, 0.26)
    tube_chair(cv, 0.86, 0.96, 0.24, seat='#c82a1e')
    return fin(cv, 'silver', 'silver')


@reg()
def hz_cooling_centre():
    cv = Canvas(88418)
    cv.fill(vgrad('#c8301e', '#f2a040', 0.0, 1.0))
    cv.add('#fff0a0', rmask(0.16, 0.16, 0.55) ** 1.5 * 0.9)
    shp(cv, ell(0.16, 0.16, 0.09), '#fff4c0', bv=0.02, gl=0.4, sh=0, ol=0.2)
    K.rays(cv, 0.16, 0.16, '#ffe080', 14, 0.3, 0.8)
    shp(cv, rect(0.48, 0.10, 0.96, 0.92), '#c8d0d8', bv=0.012, gl=0.2, sh=0.5)
    door = rect(0.58, 0.42, 0.88, 0.92)
    cv.over(rgrad(0.73, 0.60, 0.3, '#d8f4ff', '#3a8ac8'), door)
    cv.add('#ffffff', door * vmask(0.92, 0.42) * 0.2)
    shp(cv, sub(rect(0.56, 0.40, 0.90, 0.92), door), '#8a96a2', bv=0.006, gl=0.4, sh=0.2)
    shp(cv, ell(0.73, 0.25, 0.10), '#2a7ad8', bv=0.025, gl=0.6, sh=0.45, ol=0.6)
    sf = Z()
    for k in range(3):
        a = math.radians(90 + 60 * k)
        sf = union(sf, line([(0.73 - 0.07 * math.cos(a), 0.25 - 0.07 * math.sin(a)), (0.73 + 0.07 * math.cos(a), 0.25 + 0.07 * math.sin(a))], 0.012))
        for sg in (-1, 1):
            ex, ey = 0.73 + sg * 0.045 * math.cos(a), 0.25 + sg * 0.045 * math.sin(a)
            for dd in (-1, 1):
                b = a + dd * math.radians(45)
                sf = union(sf, line([(ex, ey), (ex + sg * 0.022 * math.cos(b), ey + sg * 0.022 * math.sin(b))], 0.008))
    shp(cv, sf, '#ffffff', bv=0.003, gl=0.5, sh=0.1, ol=0.3)
    cv.over('#e8f8ff', door * hmask(0.58, 0.48) * 0.0)
    o = P(cv, 0.42, 0.93, 0.54, 1, '#6a5a48', 'light', hat='bowler', hatc='#3a3028', hairc='#e8e4dc', hand=(0.53, 0.70), legc='#4a4038', stride=0.04)
    hx, hy = o['hand']
    shp(cv, union(line([(hx, hy), (hx + 0.03, 0.93)], 0.014), arc(hx - 0.012, hy, 0.018, 0.018, 180, 360, 0.012)), '#5a3a1e', bv=0.004, gl=0.4, sh=0.3)
    cv.add('#ffe0a0', rect(0.0, 0.0, 0.48, 1.0) * np.clip((np.sin(YN * 60 + XN * 8) > 0.92), 0, 1) * 0.10)
    return fin(cv, 'steel')


@reg()
def hz_zoning_board():
    cv = Canvas(88419)
    cv.fill(vgrad('#5a3a24', '#2a1a10', 0.0, 1.0))
    q = ((0.06, 0.22), (0.90, 0.14), (0.96, 0.92), (0.10, 0.96))

    def Q(u, v):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = q
        tx, ty = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        bx, by = x3 + (x2 - x3) * u, y3 + (y2 - y3) * u
        return (tx + (bx - tx) * v, ty + (by - ty) * v)
    mp = poly([Q(0, 0), Q(1, 0), Q(1, 1), Q(0, 1)])
    shp(cv, mp, '#f2ecdc', bv=0.006, gl=0.1, sh=0.6, ol=0.6)
    zones = [((0.03, 0.03, 0.46, 0.46), '#f2cc40'), ((0.52, 0.03, 0.97, 0.30), '#f2cc40'), ((0.03, 0.52, 0.30, 0.97), '#f2cc40'), ((0.36, 0.52, 0.62, 0.97), '#c8443a'),
             ((0.52, 0.36, 0.97, 0.46), '#c8443a'), ((0.68, 0.52, 0.97, 0.97), '#8a9098'), ((0.36, 0.03, 0.46, 0.20), '#6ab04a')]
    for (u0, v0, u1, v1), c in zones:
        zm = poly([Q(u0, v0), Q(u1, v0), Q(u1, v1), Q(u0, v1)])
        cv.over(c, zm * 0.9)
        cv.mul(sub(zm, ndi.minimum_filter(zm, size=3)), 0.3)
    st = lines([[Q(0.49, 0), Q(0.49, 1)], [Q(0, 0.49), Q(1, 0.49)], [Q(0.33, 0.5), Q(0.33, 1)], [Q(0.65, 0.5), Q(0.65, 1)], [Q(0.5, 0.33), Q(1, 0.33)]], 0.012)
    cv.over('#fbf8f0', st * mp)
    cv.over('#c8302a', ring(0.30, 0.70, 0.07, 0.05, 0.012) * 0.8)
    cv.mul(ell(0.70, 0.40, 0.14, 0.05, soft=4), 0.5)
    shp(cv, rect(0.58, 0.32, 0.82, 0.40), '#3a2a20', bv=0.01, gl=0.3, sh=0.4)
    shp(cv, rect(0.56, 0.38, 0.84, 0.42), '#c8302a', bv=0.006, gl=0.3, sh=0.2)
    shp(cv, rect(0.66, 0.18, 0.74, 0.32), '#a87a4a', bv=0.012, gl=0.5, sh=0.3)
    shp(cv, ell(0.70, 0.14, 0.07, 0.06), '#b8884e', bv=0.025, gl=0.6, sh=0.35)
    return fin(cv, 'steel')


@reg()
def hz_adventure_playground():
    cv = Canvas(88420)
    sky2(cv, '#5a9ad8', '#e2eef4', horizon=0.70, clouds=0.3)
    K.land(cv, '#6aa04a', 0.72, haze_col=None)
    grass(cv, -0.05, 1.05, 0.74, 0.98, 40, 0.03, '#4a8034')
    shp(cv, rects([(0.18, 0.40, 0.21, 0.92), (0.78, 0.38, 0.81, 0.92), (0.44, 0.44, 0.47, 0.92)]), '#7a5a3a', bv=0.006, gl=0.2, sh=0.4)
    shp(cv, poly([(0.14, 0.58), (0.86, 0.55), (0.86, 0.60), (0.14, 0.63)]), '#8a6a44', bv=0.008, gl=0.2, sh=0.45)
    walls = [((0.14, 0.32, 0.30, 0.58), '#3a6a9a', 3), ((0.30, 0.36, 0.46, 0.58), '#9a6a40', -2), ((0.46, 0.30, 0.62, 0.57), '#4a8a4a', 4), ((0.62, 0.34, 0.86, 0.56), '#a8783e', -3)]
    for (x0, y0, x1, y1), c, ang in walls:
        m = rr((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, ang, 0.004)
        shp(cv, m, c, bv=0.008, gl=0.25, sh=0.4)
        cv.mul(lines([[(x, y0), (x, y1)] for x in np.arange(x0 + 0.03, x1, 0.035)], 0.004) * m, 0.3)
    det(cv, rr(0.38, 0.47, 0.06, 0.12, -2, 0.004), '#3a2a1a', ol=0.4)
    shp(cv, ell(0.25, 0.46, 0.008, 0.008), '#f2c040', bv=0.003, gl=0.8, sh=0.1)
    shp(cv, poly([(0.10, 0.34), (0.56, 0.24), (0.66, 0.30), (0.18, 0.40)]), '#6a6e74', bv=0.008, gl=0.4, sh=0.4)
    shp(cv, line([(0.70, 0.36), (0.70, 0.10)], 0.014), '#6a4a2a', bv=0.004, sh=0.3)
    shp(cv, poly([(0.71, 0.10), (0.88, 0.13), (0.86, 0.16), (0.88, 0.19), (0.71, 0.19)]), '#e0281e', bv=0.008, gl=0.3, sh=0.3)
    rl = lines([[(0.53, 0.58), (0.55, 0.90)], [(0.62, 0.58), (0.64, 0.90)]], 0.01)
    rg = lines([[(0.53 + 0.02 * (y - 0.58) / 0.32, y), (0.62 + 0.02 * (y - 0.58) / 0.32, y)] for y in np.arange(0.63, 0.90, 0.055)], 0.012)
    shp(cv, union(rl, rg), '#d8b880', bv=0.003, gl=0.3, sh=0.4, ol=0.55)
    return fin(cv, 'steel')


def cape_cod(cv, x, base, s, wall='#f6f4ee', roof='#7a828c', tree=True):
    """Small identical Levittown house, front view; s = width."""
    gable_house(cv, x - s * 0.5, x + s * 0.5, base, s * 0.42, s * 0.40, wall=wall, roof=roof, chim=x + s * 0.28, win='#4a6a8a')
    if tree:
        tx = x + s * 0.62
        shp(cv, line([(tx, base + s * 0.08), (tx, base - s * 0.35)], max(0.003, s * 0.03)), '#5a4030', bv=0.001, sh=0.2, ol=0.4)
        shp(cv, ell(tx, base - s * 0.40, s * 0.10, s * 0.12), '#5aa040', bv=s * 0.03, gl=0.2, sh=0.2, ol=0.45)


@reg(splash=True)
def hz_levittown():
    cv = Canvas(88421)
    if SPL:
        return _levittown_splash(cv)
    sky2(cv, '#5a9ad8', '#e8f0f4', horizon=0.40, clouds=0.25)
    K.land(cv, '#7ab84e', 0.40, haze_col='#e8f0f4', haze=0.3)
    st = ribbon(cr([(0.95, 0.42), (0.70, 0.48), (0.40, 0.58), (0.20, 0.74), (0.10, 1.04)], 8, closed=False), 0.03, 0.22, soft=1.0)
    cv.over('#9a9ca0', st)
    cv.add('#ffffff', edge(st, 0.005) * 0.4)
    far = [(0.90, 0.39, 0.07), (0.80, 0.405, 0.08), (0.68, 0.425, 0.09), (0.55, 0.45, 0.10)]
    for (x, b, s) in far:
        cape_cod(cv, x, b, s, tree=False)
    near = [(0.86, 0.52, 0.13), (0.68, 0.62, 0.17), (0.50, 0.78, 0.24)]
    for (x, b, s) in near:
        cape_cod(cv, x, b, s)
    return fin(cv, 'gold', 'gold')


def truck40(cv, x, base, s, d=1, col='#3a6a3a', load=True):
    f = lambda u: x + d * u * s
    shp(cv, union(rect(min(f(-0.50), f(0.10)), base - s * 0.30, max(f(-0.50), f(0.10)), base - s * 0.20)), '#4a4a4e', bv=s * 0.02, sh=0.3)
    if load:
        shp(cv, rects([(min(f(-0.48), f(0.08)), base - s * (0.32 + 0.05 * k), max(f(-0.48), f(0.08)), base - s * (0.28 + 0.05 * k)) for k in range(4)]), '#e8c878', bv=s * 0.01, gl=0.3, sh=0.25, ol=0.45)
    cab = poly([(f(0.10), base - s * 0.20), (f(0.10), base - s * 0.55), (f(0.32), base - s * 0.55), (f(0.40), base - s * 0.36), (f(0.50), base - s * 0.34), (f(0.52), base - s * 0.18)])
    shp(cv, cab, col, bv=s * 0.04, gl=0.5, sh=0.4)
    det(cv, poly([(f(0.14), base - s * 0.50), (f(0.30), base - s * 0.50), (f(0.36), base - s * 0.38), (f(0.14), base - s * 0.38)]), '#9ac0d8', gl=0.6, ol=0.3)
    shp(cv, ells([(f(-0.32), base - s * 0.1, s * 0.11, s * 0.11), (f(0.34), base - s * 0.1, s * 0.11, s * 0.11)]), '#1e1e22', bv=s * 0.03, gl=0.4, sh=0.3)


def car40(cv, x, base, s, d=1, col='#a8302a'):
    f = lambda u: x + d * u * s
    body = blob([(f(-0.50), base - s * 0.10), (f(-0.46), base - s * 0.26), (f(-0.20), base - s * 0.30), (f(-0.10), base - s * 0.46), (f(0.20), base - s * 0.46),
                 (f(0.30), base - s * 0.30), (f(0.50), base - s * 0.26), (f(0.52), base - s * 0.10)], n=5)
    shp(cv, body, col, bv=s * 0.08, gl=0.7, sh=0.4, ol=0.5)
    det(cv, blob([(f(-0.06), base - s * 0.42), (f(0.18), base - s * 0.42), (f(0.26), base - s * 0.30), (f(-0.14), base - s * 0.30)], n=4), '#9ac0d8', gl=0.6, ol=0.3)
    shp(cv, ells([(f(-0.30), base - s * 0.08, s * 0.10, s * 0.10), (f(0.32), base - s * 0.08, s * 0.10, s * 0.10)]), '#1e1e22', bv=s * 0.03, gl=0.4, sh=0.2)


def _levittown_splash(cv):
    sky2(cv, '#4a92e0', '#eef4f6', horizon=0.34, clouds=0.3)
    K.land(cv, '#7ab84e', 0.34, haze_col='#eef4f6', haze=0.3)
    for (pts, w0, w1) in (([(XMAX, 0.36), (0.80, 0.40), (0.40, 0.48), (0.10, 0.62), (XMIN, 0.78)], 0.02, 0.10), ([(0.0, 0.35), (0.30, 0.38), (0.70, 0.44), (1.10, 0.56), (XMAX + 0.1, 0.62)], 0.015, 0.06)):
        cv.over('#a0a2a6', ribbon(cr(pts, 8, closed=False), w0, w1, soft=1.0))
    rows = [[(1.20 - 0.12 * k, 0.345 + 0.004 * k, 0.05 + 0.004 * k) for k in range(8)], [(0.06 + 0.14 * k, 0.37 + 0.012 * k, 0.06 + 0.006 * k) for k in range(8)]]
    for row in rows:
        for (x, b, s) in row:
            cape_cod(cv, x, b, s, tree=True)
    for (x, b, s) in ((-0.06, 0.50, 0.12), (0.12, 0.47, 0.11), (0.62, 0.53, 0.13), (0.82, 0.58, 0.15), (1.02, 0.64, 0.17)):
        cape_cod(cv, x, b, s)
    for (x, b, c) in ((0.40, 0.58, '#2a5a9a'), (0.56, 0.60, '#a8302a'), (0.70, 0.64, '#2a6a4a')):
        car40(cv, x, b, 0.12, d=-1, col=c)
    slab = poly([(-0.24, 0.78), (0.18, 0.76), (0.26, 0.92), (-0.20, 0.95)])
    shp(cv, slab, '#c8c6c0', bv=0.006, gl=0.2, sh=0.35)
    shp(cv, rects([(-0.18, 0.74 - 0.02 * k, 0.06, 0.76 - 0.02 * k) for k in range(3)]), '#e8c878', bv=0.003, gl=0.3, sh=0.3, ol=0.45)
    truck40(cv, -0.08, 0.98, 0.36, d=1)
    for (x, d) in ((0.12, -1), (0.20, 1)):
        o = P(cv, x, 0.92, 0.22, d, '#5a6a8a', 'light', hat='cap', hatc='#4a4a4a', hand=(x + d * 0.06, 0.74), hand2=(x + d * 0.02, 0.75), legc='#3a4a6a')
    shp(cv, line([(0.04, 0.73), (0.30, 0.75)], 0.012), '#e8c878', bv=0.003, gl=0.3, sh=0.3)
    P(cv, 0.90, 0.95, 0.32, -1, '#3a4a6a', 'light', hat='curls', hairc='#5a3a1a', legc='#4a4a50')
    P(cv, 0.98, 0.95, 0.30, -1, '#d8a0b0', 'light', hat='bun', hatc='#8a5a2a', robe=0.12, hand=(0.88 + 0.0, 0.80))
    pram = union(ell(0.83, 0.82, 0.05, 0.035) * band(0.80, 2), rect(0.78, 0.80, 0.88, 0.84))
    shp(cv, pram, '#2a3a5a', bv=0.008, gl=0.5, sh=0.3)
    shp(cv, ells([(0.80, 0.88, 0.016, 0.016), (0.86, 0.88, 0.016, 0.016)]), '#1e1e22', bv=0.004, sh=0.2)
    shp(cv, line([(0.88, 0.81), (0.90, 0.78)], 0.006), '#c8ccd2', bv=0.002, sh=0.2)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_telecare_centre():
    cv = Canvas(88422)
    field(cv, '#cfeee8', '#7ac4bc', '#ffffff', 0.3)
    strap = sub(ell(0.36, 0.68, 0.24, 0.17), ell(0.36, 0.69, 0.18, 0.11))
    shp(cv, strap, '#f2f4f2', bv=0.03, gl=0.5, sh=0.5, ol=0.6)
    cv.mul(strap * band(0.69, 1) * 0.0, 0)
    face = rrect(0.24, 0.50, 0.48, 0.70, 0.05)
    shp(cv, face, '#e6eaea', bv=0.03, gl=0.5, sh=0.5, ol=0.65)
    cv.glow(ell(0.36, 0.60, 0.07), '#ff3a2a', 0.04, 0.9)
    shp(cv, ell(0.36, 0.60, 0.065), '#e8281e', bv=0.025, gl=0.8, sh=0.2, ol=0.55)
    cv.add('#ffffff', ell(0.34, 0.575, 0.025, 0.015) * 0.6)
    for k in range(3):
        r = 0.12 + 0.06 * k
        am = arc(0.42, 0.54, r, r, 290, 340, mw(0.016, 0.007))
        cv.glow(am, '#ff6a5a', 0.01, 0.5)
        shp(cv, am, '#ff5a4a', bv=0.003, gl=0.5, sh=0.1, ol=0.35)
    hb = arc(0.74, 0.32, 0.13, 0.14, 180, 360, 0.03)
    shp(cv, hb, '#2a8a84', bv=0.008, gl=0.6, sh=0.4, ol=0.6)
    for sg in (-1, 1):
        shp(cv, ell(0.74 + sg * 0.13, 0.36, 0.045, 0.06), '#f2f4f2', bv=0.015, gl=0.5, sh=0.35, ol=0.6)
    shp(cv, curve([(0.61, 0.40), (0.62, 0.48), (0.70, 0.50)], 0.014), '#2a8a84', bv=0.004, gl=0.6, sh=0.3)
    shp(cv, ell(0.71, 0.50, 0.02, 0.016), '#1e1e22', bv=0.006, gl=0.6, sh=0.1)
    return fin(cv, 'steel')


@reg()
def hz_mycelium_habitat():
    cv = Canvas(88423)
    K.surface(cv, 'mars', horizon=0.58)
    cx, base, rx, ry = 0.5, 0.80, 0.38, 0.42
    cap = union(ell(cx, base, rx, ry) * band(-1, base), ell(cx, base - 0.005, rx + 0.025, 0.035))
    shp(cv, cap, rgrad(0.40, 0.48, 0.55, '#fbf6ec', '#c8bca8'), bv=0.05, gl=0.3, sh=0.5, ol=0.6, grad=0)
    segs = []
    for _ in range(int(mw(90, 260))):
        a = math.radians(180 + 180 * cv.rng.random())
        r0 = cv.rng.random() * 0.9
        x0, y0 = cx + rx * r0 * math.cos(a), base + ry * r0 * math.sin(a)
        segs.append([(x0, y0), (x0 + 0.03 * math.cos(a + 1.2), y0 + 0.03 * math.sin(a + 1.2)), (x0 + 0.05 * math.cos(a + 0.6), y0 + 0.05 * math.sin(a + 0.6))])
    fib = lines(segs, mw(0.004, 0.002)) * cap
    cv.over('#ffffff', fib * 0.55)
    cv.mul(shift(fib, 0.002, 0.003) * cap, 0.12)
    cv.glow(ell(cx, 0.70, 0.07), '#ffb040', 0.05, 0.9)
    shp(cv, ell(cx, 0.70, 0.075, 0.075), '#ffd070', bv=0.02, gl=0.6, sh=0.2, ol=0.6)
    shp(cv, ring(cx, 0.70, 0.075, 0.075, 0.014), '#a89a84', bv=0.005, gl=0.3, sh=0.1, ol=0.4)
    mound = blob([(-0.1, 0.92), (0.10, 0.76), (0.30, 0.72), (0.40, 0.78), (0.60, 0.79), (0.72, 0.72), (0.92, 0.76), (1.1, 0.92), (1.1, 1.1), (-0.1, 1.1)], n=6)
    shp(cv, mound, vgrad('#c06a3a', '#7a3a1e', 0.72, 1.0), bv=0.03, gl=0.15, sh=0.45, ol=0.5, grad=0)
    texture(cv, mound, 0.25, 30, 0.45)
    return fin(cv, 'copper')


@reg()
def hz_mycelium_joinery():
    cv = Canvas(88424)
    cv.fill(vgrad('#c8d2dc', '#9aa6b2', 0.0, 1.0))
    texture(cv, Z() + 1, 0.08, 8, 0.45)
    shp(cv, ell(0.5, 0.5, 0.42), '#e8ecf0', bv=0.04, gl=0.5, sh=0.6, ol=0.65)
    wm = ell(0.5, 0.5, 0.35)
    cv.over(vgrad('#020614', '#0a1838', 0.15, 0.85), wm)
    K.stars(cv, 60, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.33 ** 2)
    cv.add('#3a5aa0', ell(0.72, 0.30, 0.2, 0.1, soft=8) * wm * 0.3)
    cv.add('#ffffff', ring(0.5, 0.5, 0.35, 0.35, 0.01) * 0.3)
    ch = union(blob([(0.36, 0.30), (0.46, 0.26), (0.50, 0.34), (0.48, 0.54), (0.40, 0.56), (0.34, 0.44)], n=6),
               blob([(0.36, 0.52), (0.62, 0.50), (0.68, 0.56), (0.66, 0.62), (0.40, 0.64), (0.34, 0.58)], n=6),
               tube([(0.40, 0.62), (0.38, 0.72), (0.34, 0.78)], 0.05, 0.035), tube([(0.62, 0.60), (0.66, 0.70), (0.70, 0.76)], 0.05, 0.035))
    ch = rot(ch, -12, 0.5, 0.5)
    shp(cv, ch, rgrad(0.44, 0.44, 0.35, '#fbf4e2', '#c8b898'), bv=0.035, gl=0.4, sh=0.55, ol=0.6, grad=0)
    segs = [[(0.30 + 0.4 * cv.rng.random(), 0.25 + 0.55 * cv.rng.random())] for _ in range(int(mw(60, 160)))]
    segs = [[p[0], (p[0][0] + 0.03 * (cv.rng.random() - 0.5), p[0][1] + 0.03 * (cv.rng.random() - 0.5))] for p in segs]
    cv.over('#ffffff', lines(segs, mw(0.004, 0.002)) * ch * 0.6)
    return fin(cv, 'steel')


def root_bridge(cv, x0, x1, y, sag_, n=4, w=0.02, rail=0.10, col='#6a4a2e', moss='#5a9a3a', posts=7):
    """A bridge of living roots: braided strands along a sagging deck, a handrail of roots above, vertical ties."""
    deck = []
    for k in range(n):
        ph = k * 1.6
        pts = [(x0 + (x1 - x0) * t, y + sag_ * (1 - (2 * t - 1) ** 2) + w * 0.6 * math.sin(t * 14 + ph)) for t in np.linspace(0, 1, 40)]
        deck.append(pts)
    rail_pts = [(x0 + (x1 - x0) * t, y - rail + sag_ * 0.8 * (1 - (2 * t - 1) ** 2) + w * 0.3 * math.sin(t * 9)) for t in np.linspace(0, 1, 30)]
    ties = []
    for k in range(1, posts):
        t = k / float(posts)
        xx = x0 + (x1 - x0) * t
        ties.append([(xx, y + sag_ * (1 - (2 * t - 1) ** 2)), (xx + w * 0.5, y - rail * 0.5 + sag_ * 0.9 * (1 - (2 * t - 1) ** 2)), (xx, y - rail + sag_ * 0.8 * (1 - (2 * t - 1) ** 2))])
    shp(cv, union(tube(rail_pts, w * 0.9, w * 0.9), *[tube(tp, w * 0.6, w * 0.5) for tp in ties]), darken(col, 0.1), bv=w * 0.3, gl=0.3, sh=0.35, ol=0.55)
    for i, pts in enumerate(deck):
        shp(cv, tube(pts, w * (1.2 - 0.15 * i), w * (1.0 - 0.1 * i)), (col, '#7a5a3a', '#5a3e26', '#86603e')[i % 4], bv=w * 0.35, gl=0.35, sh=0.4, ol=0.55)
    dm = union(*[line(p, w) for p in deck])
    cv.over(moss, dm * np.clip((noise(cv.rng, 30, 2) - 0.55) * 4, 0, 1) * 0.8)
    return dm


@reg(splash=True)
def hz_living_root_bridges():
    cv = Canvas(88425)
    if SPL:
        return _root_bridge_splash(cv)
    cv.fill(vgrad('#2a4a2a', '#132a16', 0.0, 1.0))
    n = noise(cv.rng, 7, 4)
    cv.over('#4a7a3a', np.clip((n - 0.5) * 3, 0, 1) * 0.6)
    cv.add('#e8f4e8', vmask(0.6, 0.2) * 0.12)
    for side in (-1, 1):
        bank = blob([(0.5 + side * 0.66, 0.40), (0.5 + side * 0.30, 0.50), (0.5 + side * 0.24, 0.66), (0.5 + side * 0.30, 0.86), (0.5 + side * 0.66, 1.1)], n=6)
        shp(cv, bank, '#4a5a3a', bv=0.04, gl=0.15, sh=0.45, ol=0.55)
        cv.over('#5a9a3a', bank * np.clip((noise(cv.rng, 18, 3) - 0.45) * 3, 0, 1) * 0.8)
    wat = blob([(0.36, 0.70), (0.64, 0.70), (0.72, 1.1), (0.28, 1.1)], n=4)
    cv.over(vgrad('#7ad0d8', '#2a8a98', 0.70, 1.0), wat)
    fl = [[(0.36 + 0.28 * u + 0.03 * math.sin(k + u * 6), 0.72 + 0.30 * t) for t in np.linspace(0, 1, 6)] for k, u in enumerate(np.linspace(0.08, 0.92, 9))]
    fl = [[(p[0] + (p[1] - 0.72) * (u - 0.5) * 0.3, p[1]) for p in seg] for seg, u in zip(fl, np.linspace(0.08, 0.92, 9))]
    cv.add('#ffffff', lines(fl, 0.010) * wat * 0.55)
    for (x, y, r) in ((0.42, 0.88, 0.05), (0.60, 0.94, 0.06)):
        shp(cv, ell(x, y, r * 1.4, r), '#7a8a84', bv=r * 0.4, gl=0.4, sh=0.3, ol=0.5)
        cv.add('#ffffff', ring(x, y - r * 0.6, r * 1.6, r * 0.5, 0.01) * band(-1, y - r * 0.4) * 0.8)
    root_bridge(cv, 0.10, 0.90, 0.48, 0.12, n=4, w=0.05, rail=0.15, posts=6)
    for side in (-1, 1):
        for k in range(3):
            x = 0.5 + side * (0.36 + 0.03 * k)
            fern = Z()
            for j in range(5):
                a = math.radians(-160 + 35 * j)
                fern = union(fern, tube([(x, 0.58 + 0.05 * k), (x + 0.05 * math.cos(a), 0.56 + 0.05 * k + 0.05 * math.sin(a)), (x + 0.08 * math.cos(a), 0.58 + 0.05 * k + 0.08 * math.sin(a))], 0.02, 0.006))
            shp(cv, fern, '#5aa040', bv=0.006, gl=0.2, sh=0.2, ol=0.4)
    return fin(cv, 'gold', 'gold')


def _root_bridge_splash(cv):
    cv.fill(vgrad('#dfe8de', '#8aa88a', 0.0, 0.75))
    for (y, c, a) in ((0.14, '#6a8a6a', 0.6), (0.24, '#557a55', 0.8), (0.36, '#3e623e', 1.0)):
        K.hills(cv, y, c, amp=0.10, seed_scale=4)
        cv.over('#eef4ee', band(y - 0.08, y + 0.05) * 0.35 * a)
    for _ in range(int(10 * (XMAX - XMIN))):
        x = randx(cv.rng)
        y = 0.30 + 0.20 * cv.rng.random()
        broad_tree(cv, x, y, 0.07 + 0.06 * cv.rng.random(), leaf='#3a663a', trunk='#3a2a1e', sh=0.1, tex=False)
    cv.over('#f2f6f2', band(0.30, 0.58) * 0.45)
    for side in (-1, 1):
        pts = [(0.5 + side * 1.05, -0.05), (0.5 + side * 0.66, -0.02), (0.5 + side * 0.52, 0.26), (0.5 + side * 0.58, 0.58), (0.5 + side * 0.50, 0.84),
               (0.5 + side * 1.05, 1.05)]
        sl = poly(cr(pts, 6), soft=1.5)
        cv.over('#1e3c24', sl)
        n = noise(cv.rng, 14, 3)
        cv.over('#3e6a34', sl * np.clip((n - 0.5) * 3, 0, 1) * 0.8)
        cv.over('#5a9a44', sl * np.clip((n - 0.68) * 4, 0, 1) * 0.7)
    st = band(0.80, 1.02)
    cv.over(vgrad('#5ac8c0', '#2a8a90', 0.8, 1.0), st)
    wave_lines(cv, XMIN, XMAX, 0.82, 0.99, 50, '#ffffff', 0.003, 0.5)
    for (x, y, r) in ((-0.10, 0.86, 0.07), (0.10, 0.90, 0.05), (0.62, 0.88, 0.08), (0.92, 0.84, 0.06), (1.12, 0.92, 0.07), (0.36, 0.95, 0.04)):
        shp(cv, ell(x, y, r * 1.5, r), '#8a948e', bv=r * 0.5, gl=0.4, sh=0.35, ol=0.5)
    for side in (-1, 1):
        x = 0.5 + side * 0.66
        tr = blob([(x - 0.13, 1.05), (x - 0.07, 0.42), (x - 0.10, -0.05), (x + 0.10, -0.05), (x + 0.07, 0.42), (x + 0.13, 1.05)], n=5)
        shp(cv, tr, '#5a4a36', bv=0.04, gl=0.2, sh=0.5, ol=0.6)
        cv.mul(lines([[(x - 0.08 + 0.03 * k, 1.0), (x - 0.05 + 0.025 * k + 0.02 * math.sin(k), 0.0)] for k in range(6)], 0.008) * tr, 0.35)
        cv.over('#5a9a3a', tr * np.clip((noise(cv.rng, 20, 3) - 0.5) * 3, 0, 1) * 0.6)
        for (y0, y1) in ((0.22, 0.31), (0.50, 0.63), (0.70, 0.66)):
            shp(cv, tube([(x, y0), (x - side * 0.10, (y0 + y1) / 2 + 0.02), (x - side * 0.20, y1)], 0.035, 0.02), '#6a4e34', bv=0.01, gl=0.3, sh=0.3, ol=0.5)
    root_bridge(cv, 0.5 - 0.60, 0.5 + 0.60, 0.63, 0.10, n=5, w=0.032, rail=0.11, posts=8)
    root_bridge(cv, 0.5 - 0.60, 0.5 + 0.60, 0.31, 0.08, n=4, w=0.028, rail=0.10, posts=8)
    for x in (-0.02, 1.02):
        shp(cv, tube([(x, 0.37), (x + 0.01, 0.50), (x - 0.005, 0.64)], 0.016, 0.012), '#5a3e26', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    t = (0.56 - (0.5 - 0.60)) / 1.20
    deck_y = 0.31 + 0.08 * (1 - (2 * t - 1) ** 2)
    o = P(cv, 0.56, deck_y + 0.005, 0.22, 1, '#a8302a', 'tan', hat='cloth', hatc='#e8d8a8', robe=0.0, robec='#2a4a6a', hand=(0.53, deck_y - 0.15))
    hx, hy, hr = o['head']
    bk = poly([(hx - 0.07, hy + 0.02), (hx - 0.02, hy + 0.02), (hx - 0.035, hy + 0.15), (hx - 0.05, hy + 0.15)])
    bk = union(poly([(hx - 0.085, hy - 0.01), (hx - 0.015, hy - 0.01), (hx - 0.04, hy + 0.16), (hx - 0.06, hy + 0.16)]))
    shp(cv, bk, '#b8884a', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    cv.mul(lines([[(hx - 0.08 + 0.01 * k, hy + 0.01 * k), (hx - 0.02 - 0.003 * k, hy + 0.01 * k)] for k in range(0, 14, 3)], 0.003) * bk, 0.35)
    for (x, c) in ((0.22, '#e8c040'), (0.34, '#3a6ab0')):
        tiny(cv, x, 0.93, 0.12, c, SKIN['tan'], d=1 if x < 0.3 else -1, arm=110, arm2=60)
    cv.over('#5ac8c0', band(0.905, 1.02) * hmask(0.10, 0.12) * 0.0)
    cv.add('#ffffff', band(0.10, 0.30) * 0.10)
    return fin(cv, 'gold', 'gold')


# ==== END OF PART 2 ====


# ============================================================== rendering
def _sheets(keys, outdir, mode, prefix='r8_threads_c'):
    """Contact sheets: icons 15 per sheet (192 px preview + true 64 px and 48 px), splashes 9 per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    tag = os.environ.get('SHEET_TAG', '')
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
            p = os.path.join(outdir, '%s_splash%s_%d.png' % (prefix, tag, si // per + 1))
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
        p = os.path.join(outdir, '%s_icon%s_%d.png' % (prefix, tag, si // per + 1))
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
    errs = run('icons_r8_threads_c', 'r8_threads_c_raw', keys=keys, procs=2)
    ok = [k for k in keys if k not in dict(errs)]
    for p in _sheets(ok, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), MODE):
        print(p)
    print('RENDER_DONE')
