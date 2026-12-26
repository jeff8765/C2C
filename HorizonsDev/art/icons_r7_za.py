"""Horizons round 7 "Tapestry" - story-event pictures (256 px, `event` mode) for batch ZA.

Twenty-one true stories of how things were made and known: the dog with the purple mouth, Thales and the olive
presses, Floki's ravens, the Athenian water clock, the leaf-pattern nose, the castaway pilot of the Red Sea, the
Florentine ban on Arabic numerals, the London coffeehouse proclamation, Briggs meeting Napier, the shrunken map of
France, Galileo's swinging lamp, Cape Bojador, the burned Jacquard loom, the day of two noons, Bathybius, Semmelweis,
the nylon riots, the secret public-key cipher, the laboratory burger, the cubic millimetre of brain and pulsar
navigation.

People are drawn with `body()` / `hd()` from icons_r4_qa (jointed figure + cartoon head) through `person()` here,
which adds collars (ruff, bands, stock, tie), hats (top hat, bowler, helmet ...) and periwigs.

Render:   PAINT_MODE=event python icons_r7_za.py [ids]   -> out/event/<id>.png, sheets out/r7_za_event_<n>.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sag, sparkles, jar, ribbon
from icons_r4_qa import (rp, arcpts, ellp, cr, spoly, sline, partial, shp, motion, drop_m, steam, body, hd, glasses,
                         arm_draw, dog_sit, sitting, edge_m, _frame, INK, EYEW, MOUTH, TONGUE)

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


SK = dict(pale='#efc8a8', fair='#e4ac86', olive='#cc8e62', tan='#b4774a', brown='#94603a', dark='#70452a')


# ============================================================== small helpers
def at(m, x, y):
    """Mask value at a picture point."""
    r = int(np.clip(round(y * (U - 1)), 0, H - 1))
    c = int(np.clip(round(_P.X0 + x * (U - 1)), 0, W - 1))
    return float(m[r, c])


def tint(cv, m, col, k=1.0, gain=2.0):
    """Recolour under mask m keeping the shading (luminance x colour)."""
    lum = cv.img.mean(-1, keepdims=True)
    t = np.clip(lum * C(col) * gain, 0, 1)
    a = np.clip(m, 0, 1)[..., None] * k
    cv.img = cv.img * (1 - a) + t * a


def ysag(x, x0, y0, x1, y1, s):
    t = (x - x0) / float(x1 - x0)
    return y0 + (y1 - y0) * t + s * (1 - (2 * t - 1) ** 2)


def hand(cv, x, y, r, skin, ang=0.0, k=0.8):
    m = ellp(x, y, r, r * k, ang)
    cv.shape(m, skin, bevel=r * 0.5, gloss=0.25, shadow=0.15, outline=0.5, ow=0.005)
    return m


def scribble(cv, x0, y0, x1, y1, rows, col='#2a2018', w=0.003, a=0.8, rng=None, jag=0.0):
    """Rows of word-like dashes that suggest writing (no letters)."""
    rng = rng or np.random.default_rng(5)
    segs = []
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + 0.5) / rows
        x = x0
        while x < x1:
            L = (0.15 + 0.5 * rng.random()) * (x1 - x0) * 0.35
            xe = min(x + L, x1)
            if jag:
                pts = [(x + (xe - x) * t, y + jag * math.sin(t * 17 + i * 3.1)) for t in np.linspace(0, 1, 6)]
                segs += [(pts[k], pts[k + 1]) for k in range(5)]
            else:
                segs.append(((x, y), (xe, y)))
            x = xe + (x1 - x0) * 0.05
    cv.over(col, lines(segs, w) * a)


def shoulders(neck, hip, s, d, sw=0.27, spread=0.3):
    """(back, front) shoulder points exactly as body() places them."""
    nx, ny, ux, uy = _frame(neck, hip)
    a = (neck[0] + ux * s * 0.04, neck[1] + uy * s * 0.04)
    k = sw * s * spread * d
    return (a[0] + nx * k, a[1] + ny * k), (a[0] - nx * k, a[1] - ny * k)


def Lp(x, base, s, d, pts):
    return [(x + d * u * s, base + v * s) for (u, v) in pts]


LEGS = {'stand': ([(-0.03, -0.18), (-0.045, 0.0)], [(0.03, -0.18), (0.05, 0.0)]),
        'walk': ([(-0.07, -0.19), (-0.13, 0.0)], [(0.08, -0.19), (0.12, 0.0)]),
        'wide': ([(-0.07, -0.18), (-0.11, 0.0)], [(0.07, -0.18), (0.11, 0.0)])}
ARMS = {'down': ([(-0.1, -0.5), (-0.1, -0.37)], [(0.1, -0.5), (0.11, -0.37)]),
        'hips': ([(-0.17, -0.52), (-0.08, -0.42)], [(0.17, -0.52), (0.08, -0.42)])}
ROBES = {'long': [(-0.12, -0.42), (0.12, -0.42), (0.17, 0.0), (-0.16, 0.0)],
         'tunic': [(-0.12, -0.42), (0.12, -0.42), (0.15, -0.19), (-0.14, -0.19)],
         'coat': [(-0.12, -0.42), (0.12, -0.42), (0.15, -0.14), (-0.15, -0.16)],
         'skirt': [(-0.12, -0.42), (0.12, -0.42), (0.16, -0.08), (-0.15, -0.08)]}


def collar(cv, neck, s, d, kind, col='#f4f2ec', tie='#8a2a2a'):
    x, y = neck
    if kind == 'ruff':
        cy = y + s * 0.015
        es = [(x + s * 0.1 * math.cos(t), cy + s * 0.042 * math.sin(t), s * 0.034, s * 0.028) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        m = union(ells(es), ell(x, cy, s * 0.1, s * 0.042))
        cv.shape(m, col, bevel=s * 0.016, gloss=0.3, shadow=0.3, outline=0.55, ow=0.004)
        pl = lines([((x, cy), (x + s * 0.14 * math.cos(t), cy + s * 0.06 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)], 0.0025)
        cv.mul(m * pl, 0.22)
    elif kind == 'bands':
        o = d * s * 0.02
        m = poly([(x + o - s * 0.055, y + s * 0.005), (x + o + s * 0.055, y + s * 0.005), (x + o + s * 0.065, y + s * 0.085), (x + o - s * 0.065, y + s * 0.085)])
        cv.shape(m, col, bevel=s * 0.01, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
        cv.mul(m * line([(x + o, y + s * 0.01), (x + o, y + s * 0.085)], 0.003), 0.4)
    elif kind == 'jabot':
        o = d * s * 0.03
        m = union(ell(x + o, y + s * 0.01, s * 0.05, s * 0.02),
                  spoly([(x + o - s * 0.03, y + s * 0.01), (x + o + s * 0.03, y + s * 0.01), (x + o + s * 0.045, y + s * 0.1), (x + o, y + s * 0.13), (x + o - s * 0.045, y + s * 0.1)], 4))
        cv.shape(m, col, bevel=s * 0.012, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
        cv.mul(m * lines([((x + o - s * 0.04, y + s * k), (x + o + s * 0.04, y + s * k)) for k in (0.05, 0.08, 0.11)], 0.0025), 0.3)
    elif kind == 'stock':
        o = d * s * 0.025
        m = ell(x + o, y + s * 0.005, s * 0.075, s * 0.03)
        cv.shape(m, col, bevel=s * 0.01, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
        bow = union(ellp(x + o - s * 0.022, y + s * 0.03, s * 0.022, s * 0.014, -15), ellp(x + o + s * 0.022, y + s * 0.03, s * 0.022, s * 0.014, 15))
        cv.shape(bow, tie, bevel=s * 0.006, gloss=0.4, shadow=0.15, outline=0.5, ow=0.004)
    elif kind == 'tie':
        o = d * s * 0.02
        v = poly([(x + o - s * 0.06, y - s * 0.005), (x + o + s * 0.06, y - s * 0.005), (x + o, y + s * 0.09)])
        cv.shape(v, col, bevel=s * 0.008, gloss=0.2, shadow=0.1, outline=0.45, ow=0.004)
        t = poly([(x + o - s * 0.02, y + s * 0.01), (x + o + s * 0.02, y + s * 0.01), (x + o + s * 0.04, y + s * 0.2), (x + o, y + s * 0.235), (x + o - s * 0.04, y + s * 0.2)])
        cv.shape(t, tie, bevel=s * 0.01, gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)


def cap(cv, hx, hy, hr, kind, col, d=1, tilt=0.0, trim=None):
    """Hats drawn over a head made by hd() with the same centre / radius / facing."""
    sg = 1 if d >= 0 else -1

    def T(u, v):
        return rp((hx + u * sg * hr, hy + v * hr), (hx, hy), tilt)

    def P(pts):
        return [T(u, v) for (u, v) in pts]

    def O(u, v, ru, rv, a=0.0):
        x, y = T(u, v)
        return ellp(x, y, ru * hr, rv * hr, a * sg + tilt)

    sv = dict(bevel=hr * 0.25, gloss=0.35, shadow=0.15, outline=0.55, ow=0.005)
    cut = lambda v: band(-1, hy + v * hr)
    if kind == 'top':
        cv.shape(O(0.06, -0.6, 1.25, 0.2), col, **sv)
        crown = union(poly(P([(-0.72, -0.62), (0.76, -0.62), (0.8, -2.05), (-0.66, -2.05)])), O(0.07, -2.05, 0.73, 0.16))
        cv.shape(crown, col, **sv)
        cv.over(trim or lighten(col, 0.15), crown * band(T(0, -0.95)[1], T(0, -0.72)[1]) * 0.8)
        cv.add('#ffffff', crown * hmask(T(-0.5, 0)[0], T(-0.2, 0)[0]) * (1 - hmask(T(-0.2, 0)[0], T(0.1, 0)[0])) * 0.12)
    elif kind == 'bowler':
        cv.shape(poly(cr(P(arcpts(0, -0.58, 0.88, 0.95, 180, 360, 14)), 4)) , col, **sv)
        cv.shape(O(0.1, -0.58, 1.2, 0.2), col, **sv)
        cv.over(trim or darken(col, 0.3), poly(P([(-0.86, -0.78), (0.88, -0.78), (0.88, -0.62), (-0.86, -0.62)])) * 0.8)
    elif kind == 'tricorn':
        m = poly(cr(P([(-1.45, -0.5), (-1.05, -1.25), (-0.35, -1.0), (0.05, -1.4), (0.4, -1.0), (1.1, -1.25), (1.45, -0.5), (0.0, -0.38)]), 3, True))
        cv.shape(m, col, **sv)
        cv.over(trim or '#d8b048', edge_m(m, 5) * 0.9)
    elif kind == 'broad':
        cv.shape(O(0.05, -0.62, 1.6, 0.28, -4), col, **sv)
        crown = poly(cr(P([(-0.66, -0.66), (0.72, -0.66), (0.62, -1.5), (-0.56, -1.5)]), 3, True))
        cv.shape(crown, col, **sv)
        cv.over(trim or '#c8a040', crown * band(T(0, -0.86)[1], T(0, -0.68)[1]) * 0.9)
    elif kind == 'helmet':
        dome = O(-0.05, -0.15, 1.15, 1.15) * cut(0.5)
        if d:
            dome = union(dome, poly(P([(-1.1, 0.0), (-0.6, 0.0), (-0.55, 0.85), (-1.15, 0.7)])), poly(P([(0.2, 0.2), (0.75, 0.25), (0.6, 0.95), (0.25, 0.8)])))
            dome = sub(dome, O(0.72, 0.15, 0.5, 0.42))
        cv.shape(dome, col, **sv)
        cv.add('#fff4c8', dome * O(-0.35, -0.6, 0.45, 0.3) * 0.35)
        crest_pts = P(arcpts(-0.05, -0.15, 1.05, 1.3, 205 if d else 180, 335 if d else 360, 12))
        cv.shape(line(P([(-0.05, -1.15), (-0.05, -1.4)]), hr * 0.18), darken(col, 0.2), bevel=hr * 0.05, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
        cm = sline(crest_pts, hr * 0.42)
        cv.shape(cm, trim or '#b82a20', bevel=hr * 0.12, gloss=0.25, shadow=0.15, outline=0.5, ow=0.004)
        cv.mul(cm * np.clip(np.sin((XN * 90 + YN * 40) * 2 * math.pi) * 0.5 + 0.3, 0, 1), 0.25)
    elif kind == 'conical':
        m = union(poly(cr(P([(-1.0, -0.3), (1.0, -0.3), (0.55, -1.2), (0.0, -1.5), (-0.55, -1.2)]), 4, True)), O(0, -0.32, 1.02, 0.14))
        cv.shape(m, col, **sv)
        cv.over(darken(col, 0.3), line(P([(0.0, -1.45), (0.0, -0.35)]), hr * 0.12) * m * 0.6)
        if d:
            cv.shape(line(P([(0.78, -0.35), (0.86, 0.25)]), hr * 0.16), col, bevel=hr * 0.05, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    elif kind == 'tilt':
        m = union(O(0.2, -0.88, 0.95, 0.24, -14), O(0.05, -1.08, 0.55, 0.28, -14))
        cv.shape(m, col, **sv)
        cv.shape(O(0.05, -1.0, 0.56, 0.08, -14), trim or darken(col, 0.35), bevel=hr * 0.04, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
        if trim:
            cv.shape(sline(P([(-0.4, -1.1), (-0.9, -1.55), (-1.25, -1.6)]), hr * 0.12), trim, bevel=hr * 0.04, gloss=0.3, shadow=0.1, outline=0.4, ow=0.004)
    elif kind == 'bonnet':
        m = union(O(-0.15, -0.35, 1.2, 1.0) * cut(0.25), O(0.55, -0.5, 0.5, 0.75) * cut(0.3))
        cv.shape(sub(m, O(0.55, 0.05, 0.62, 0.62)) if d else m * cut(-0.55), col, **sv)
        cv.shape(sline(P([(-0.4, 0.3), (0.0, 0.95), (0.35, 1.1)]), hr * 0.14), trim or darken(col, 0.3), bevel=hr * 0.04, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    elif kind == 'police':
        crown = poly(P([(-0.85, -0.55), (0.9, -0.55), (1.05, -1.25), (-0.9, -1.25)]))
        cv.shape(union(crown, O(0.05, -1.25, 0.98, 0.2)), col, **sv)
        cv.over(trim or '#1a1a1a', crown * band(T(0, -0.78)[1], T(0, -0.58)[1]) * 0.9)
        cv.shape(O(0.75 if d else 0.0, -0.55, 0.55 if d else 0.8, 0.13, 12), '#141418', bevel=hr * 0.08, gloss=0.6, shadow=0, outline=0.5, ow=0.004)
        cv.shape(O(0.15 if d else 0.0, -0.95, 0.14, 0.14), '#d8b048', bevel=hr * 0.05, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    elif kind == 'flatcap':
        cv.shape(union(O(0.1, -0.72, 1.12, 0.45, -5) * cut(-0.5), O(0.85 if d else 0.0, -0.58, 0.5, 0.14, 10)), col, **sv)
    elif kind == 'chaperon':
        cv.shape(sline(P([(-0.7, -0.6), (-1.3, 0.3), (-1.2, 1.4)]), hr * 0.45), darken(col, 0.1), **sv)
        m = O(0.0, -0.78, 1.18, 0.52)
        cv.shape(m, col, **sv)
        cv.mul(m * lines([(T(u, -1.2), T(u + 0.15, -0.35)) for u in (-0.6, -0.2, 0.2, 0.6)], 0.003), 0.3)
    elif kind == 'skull':
        cv.shape(O(-0.08, -0.55, 0.92, 0.5) * cut(-0.42), col, **sv)
    elif kind == 'beret':
        cv.shape(O(0.12, -0.82, 1.08, 0.38, -8), col, **sv)
    elif kind == 'mob':
        m = O(0.0, -0.45, 1.18, 0.85) * cut(-0.15)
        es = [T(1.12 * math.cos(math.radians(a)), -0.35 + 0.85 * math.sin(math.radians(a))) for a in np.arange(185, 360, 22)]
        m = union(m, ells([(x, y, hr * 0.2, hr * 0.2) for (x, y) in es]))
        cv.shape(m, col, **sv)
    elif kind == 'wrap':
        m = O(-0.05, -0.62, 1.12, 0.62) * cut(-0.2)
        cv.shape(m, col, **sv)
        cv.mul(m * lines([(T(-1.0, -0.4 - 0.12 * k), T(1.0, -0.7 - 0.12 * k)) for k in range(4)], 0.003), 0.25)


def periwig(cv, hx, hy, hr, col, d=1, part='back', length=2.2):
    """A 17th-century full-bottomed wig: part='back' before the head, 'front' after it."""
    sg = 1 if d >= 0 else -1
    T = lambda u, v: (hx + u * sg * hr, hy + v * hr)
    es = []
    if part == 'back':
        for a_ in np.linspace(150, 390, 12):
            r_ = math.radians(a_)
            x, y = T(1.08 * math.cos(r_) - (0.12 if d else 0.0), 1.02 * math.sin(r_) - 0.05)
            es.append((x, y, 0.44 * hr, 0.42 * hr))
        cols = (-0.85, -1.2, -0.5) if d else (-1.05, 1.05, -0.75, 0.75)
        for k, u in enumerate(cols):
            for v in np.arange(0.15 + 0.15 * (k % 2), length - 0.1 * k, 0.36):
                x, y = T(u + 0.08 * math.sin(v * 5 + k), v)
                es.append((x, y, 0.42 * hr, 0.38 * hr))
    else:
        for a_ in (np.linspace(198, 318, 6) if d else np.linspace(195, 345, 7)):
            r_ = math.radians(a_)
            x, y = T(0.98 * math.cos(r_) - (0.1 if d else 0.0), 0.98 * math.sin(r_))
            es.append((x, y, 0.36 * hr, 0.32 * hr))
        if not d:
            for u in (-1.0, 1.0):
                for v in np.arange(0.35, length, 0.36):
                    x, y = T(u * (1.0 + 0.06 * math.sin(v * 6)), v)
                    es.append((x, y, 0.36 * hr, 0.33 * hr))
    m = ells(es)
    cv.shape(m, col, bevel=hr * 0.25, gloss=0.3, shadow=0.2 if part == 'back' else 0.05, outline=0.5, ow=0.004)
    rings = Z()
    for (x, y, rx, ry) in es:
        rings = union(rings, ring(x + rx * 0.1, y + ry * 0.15, rx * 0.55, ry * 0.5, hr * 0.12))
    cv.mul(m * rings, 0.28)
    return m


def person(cv, x, base, s, d=1, cloth='#8a6a4a', skin=None, arms='down', legs='stand', robe=None, robec=None, legc=None,
           shoe='#2a1e16', sleeve=0.65, lean=0.0, face=None, coll=None, collc='#f4f2ec', tiec='#8a2a2a', hat=None, hatc='#2a2a2e',
           hat_trim=None, wig=None, sw=0.27, hw=0.22, aw=0.075, lw=0.09, sh=0.3, hr=None, neck=None, hip=None, lit=None,
           **hk):
    """Standing (or posed) person: local joint coords in units of s, origin at the feet, u forward (mirrored by d)."""
    skin = skin or SK['fair']
    nk = neck or (x + d * lean * s, base - 0.68 * s)
    hp = hip or (x, base - 0.36 * s)
    hr = hr or s * 0.095
    ux, uy = nk[0] - hp[0], nk[1] - hp[1]
    Ln = math.hypot(ux, uy) or 1.0
    hc = (nk[0] + ux / Ln * 0.12 * s + d * 0.01 * s, nk[1] + uy / Ln * 0.12 * s)
    fold = arms == 'fold'
    if fold:
        A = ([(-0.13, -0.5), (-0.11, -0.47)], [(0.13, -0.5), (0.12, -0.47)])
    elif isinstance(arms, str):
        A = ARMS[arms]
    else:
        A = arms or (None, None)
    A = tuple(Lp(x, base, s, d, a) if a else None for a in A)
    lg = LEGS[legs] if isinstance(legs, str) else (legs or (None, None))
    lg = tuple(Lp(x, base, s, d, a) if a else None for a in lg)
    rb = ROBES[robe] if isinstance(robe, str) else robe
    rb = Lp(x, base, s, d, rb) if rb else None
    fd = d if face is None else face
    if wig:
        periwig(cv, hc[0], hc[1], hr, wig, fd, 'back')
    b = body(cv, nk, hp, s, d, arms=A, legs=lg, cloth=cloth, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve, robe=rb,
             robec=robec, head=hc, sh=sh, sw=sw, hw=hw, aw=aw, lw=lw)
    if fold:
        AW = aw * s
        for (p0, p1, k) in (((-0.13, -0.5), (0.1, -0.455), 0), ((0.14, -0.49), (-0.1, -0.505), 1)):
            m = sline(Lp(x, base, s, d, [p0, p1]), AW * 1.25)
            cv.shape(m, darken(cloth, 0.1 * (1 - k)), bevel=s * 0.03, gloss=0.2, shadow=0.2, outline=0.5, ow=0.006)
            q = Lp(x, base, s, d, [p1])[0]
            if k == 1:
                hand(cv, q[0], q[1], AW * 0.55, skin)
        b['mask'] = union(b['mask'], *[sline(Lp(x, base, s, d, [p0, p1]), AW * 1.25) for (p0, p1) in (((-0.13, -0.5), (0.1, -0.455)), ((0.14, -0.49), (-0.1, -0.505)))])
    if coll:
        collar(cv, nk, s, d, coll, collc, tiec)
    hm = hd(cv, hc[0], hc[1], hr, skin, d=fd, **hk)
    if wig:
        periwig(cv, hc[0], hc[1], hr, wig, fd, 'front')
    if hat:
        cap(cv, hc[0], hc[1], hr, hat, hatc, fd, hk.get('tilt', 0.0), hat_trim)
    if lit is not None:
        rim(cv, union(b['mask'], hm), lit[0], lit[1], lit[2], lit[3], 0.006)
    b['head'] = hc
    b['hr'] = hr
    b['hm'] = hm
    return b


def murex(cv, x, y, s, ang=0.0, col='#ecd6aa', bandc='#9a6434', mouth='#e89aa8'):
    """Spiny murex shell (spire one way, long siphonal canal the other)."""
    T = lambda u, v: rp((x + u * s, y + v * s), (x, y), ang)
    P = lambda pts: [T(u, v) for (u, v) in pts]
    bm = spoly(P([(-0.55, 0.0), (-0.3, -0.32), (0.15, -0.36), (0.45, -0.18), (0.55, 0.0), (0.4, 0.22), (-0.1, 0.3), (-0.45, 0.18)]), 5)
    spire = poly(P([(-0.45, -0.2), (-1.0, -0.02), (-0.45, 0.16)]))
    canal = line(P([(0.45, 0.02), (1.15, 0.1)]), s * 0.1)
    sp = [(-0.25, -0.26, -0.62), (0.05, -0.32, -0.74), (0.33, -0.22, -0.6), (-0.2, 0.22, 0.52), (0.12, 0.26, 0.6), (0.4, 0.15, 0.46),
          (-0.62, -0.1, -0.3), (0.7, 0.04, 0.32)]
    spikes = polys([P([(u - 0.07, vb), (u + 0.03, vt), (u + 0.07, vb)]) for (u, vb, vt) in sp])
    m = union(bm, spire, canal, spikes)
    cv.shape(m, col, bevel=s * 0.12, gloss=0.35, shadow=0.3, outline=0.55, ow=0.004)
    a = math.radians(ang)
    uu = ((XN - x) * math.cos(a) + (YN - y) * math.sin(a)) / s
    cv.over(bandc, m * np.clip(np.sin(uu * 16) * 2 - 0.6, 0, 1) * 0.45)
    mm = ellp(*T(0.05, 0.08), s * 0.26, s * 0.11, ang)
    cv.shape(mm * bm, mouth, bevel=s * 0.05, depth=-1, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    return m


def basket(cv, cx, top, w, h, col='#b47a3a', fill=None, fillc='#2a1e2a', seed=0, fill_r=0.012):
    """Wicker basket; fill='olives' heaps dark berries above the rim."""
    rng = np.random.default_rng(seed)
    m = union(poly([(cx - w / 2, top), (cx + w / 2, top), (cx + w * 0.4, top + h), (cx - w * 0.4, top + h)]), ell(cx, top + h, w * 0.4, h * 0.12))
    cv.shape(m, col, bevel=0.012, gloss=0.25, shadow=0.35)
    weave = (np.sin((XN - cx) * 2 * math.pi / 0.022) * np.sin((YN - top) * 2 * math.pi / 0.018) > 0).astype(np.float32)
    cv.mul(m * blur(weave, 0.0012), 0.2)
    if fill:
        es = []
        for i in range(int(w / fill_r * 2.2)):
            t = rng.random()
            px = cx - w * 0.46 + w * 0.92 * t
            hump = h * 0.32 * (1 - (2 * t - 1) ** 2)
            py = top - rng.random() * hump
            es.append((px, py, fill_r, fill_r * 0.85))
        fm = ells(es)
        cv.shape(fm, fillc, bevel=fill_r * 0.6, gloss=0.6, shadow=0.15, outline=0.5, ow=0.003)
        cv.add('#ffffff', ells([(px - fill_r * 0.35, py - fill_r * 0.35, fill_r * 0.25, fill_r * 0.2) for (px, py, _, _) in es], 1.0) * fm * 0.55)
    cv.shape(ring(cx, top, w / 2, h * 0.12, 0.014) * band(top - 0.002, 2), darken(col, 0.15), bevel=0.006, gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)
    return m


def coins(cv, pts, r=0.018, col='#e8b83a'):
    """Gold coins: pts = list of (x, y, n_stacked)."""
    for (x, y, n) in pts:
        for k in range(n):
            yy = y - k * r * 0.32
            m = union(ell(x, yy, r, r * 0.38), rect(x - r, yy, x + r, yy + r * 0.2))
            cv.shape(m, col, bevel=r * 0.3, gloss=0.6, shadow=0.25 if k == 0 else 0.05, outline=0.5, ow=0.003)
        cv.over(darken(col, 0.3), ring(x, y - (n - 1) * r * 0.32, r * 0.7, r * 0.26, 0.002) * 0.6)


def flamelet(cv, x, y, s, glow=0.7):
    """Small candle / lamp flame with its tip at (x, y - s)."""
    cv.glow(ell(x, y - s * 0.4, s * 0.8), '#ffb048', s * 1.5, glow)
    m = poly(cr([(x - s * 0.28, y), (x - s * 0.22, y - s * 0.5), (x, y - s * 1.05), (x + s * 0.22, y - s * 0.5), (x + s * 0.28, y)], 4, True), 0.8)
    cv.shape(m, '#ffb030', bevel=s * 0.15, gloss=0.4, shadow=0, outline=0.15)
    cv.flat(ell(x, y - s * 0.28, s * 0.12, s * 0.22), '#fffbe0', 0.9)


def candle(cv, x, base, h=0.08, w=0.016, holder='#c89a3a', wax='#f2ead6', glow=0.8):
    cv.shape(union(ell(x, base, w * 2.2, w * 0.6), rect(x - w * 0.5, base - w * 1.6, x + w * 0.5, base), ell(x, base - w * 1.6, w * 1.2, w * 0.4)), holder, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rect(x - w * 0.5, base - h, x + w * 0.5, base - w * 1.6), wax, bevel=0.004, gloss=0.3, shadow=0.1, outline=0.45, ow=0.004)
    flamelet(cv, x, base - h, w * 1.6, glow)


# ============================================================== 1. MUREX PURPLE
@reg
def hz_za_murex_purple():
    cv = Canvas(7101)
    cv.fill(vgrad('#5c9cd2', '#dcebf0', 0.0, 0.37))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.56) * 2.5, 0, 1) * 0.5 * np.clip(1.1 - YN / 0.37, 0, 1))
    hl = spoly([(XMIN - 0.2, 0.39), (-0.12, 0.29), (0.06, 0.26), (0.2, 0.3), (0.32, 0.39)], 6)
    cv.shape(hl, '#c8a274', bevel=0.02, gloss=0.1, shadow=0, outline=0.2)
    cv.over('#d8e6ee', hl * 0.4)
    cv.over(vgrad('#2a6a9c', '#4096be', 0.36, 0.6), band(0.36, 0.7))
    cv.add('#ffffff', band(0.36, 0.7) * np.clip((noise(cv.rng, 28, 2) - 0.6) * 4, 0, 1) * 0.35)
    shore = [(XMIN - 0.1, 0.53), (0.08, 0.5), (0.3, 0.535), (0.52, 0.5), (0.78, 0.525), (XMAX + 0.1, 0.5)]
    cv.add('#ffffff', blur(line([(x, y - 0.008) for (x, y) in shore], 0.014), 0.004) * 0.85)
    gnd = poly(shore + [(XMAX + 0.1, 1.2), (XMIN - 0.1, 1.2)])
    cv.shape(gnd, vgrad('#ebcb94', '#b48852', 0.5, 1.0), bevel=0.015, gloss=0.1, shadow=0.15, outline=0.3)
    cv.img = np.clip(cv.img * (1 + (noise(cv.rng, 22, 2) - 0.5)[..., None] * 0.22 * gnd[..., None]), 0, 1)
    for (x, y, rx, ry, c) in ((0.0, 0.53, 0.08, 0.05, '#b88e5e'), (0.1, 0.548, 0.05, 0.03, '#c89a68')):
        cv.shape(spoly([(x - rx, y + ry * 0.5), (x - rx * 0.6, y - ry), (x + rx * 0.4, y - ry * 1.1), (x + rx, y + ry * 0.4), (x, y + ry)], 4), c,
                 bevel=0.02, gloss=0.15, shadow=0.3)
    # drying line with the purple cloths
    X0_, X1_, YL = 0.53, 0.97, 0.14
    for px in (X0_, X1_):
        cv.shape(rect(px - 0.009, YL - 0.025, px + 0.009, 0.56), '#7a5634', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5, ow=0.005)
    cv.over('#3a2a1a', line(sag(X0_, YL, X1_, YL, 0.03), 0.004))
    for (a, b, col, ln, ph) in ((0.553, 0.665, '#5a1660', 0.27, 0.0), (0.683, 0.795, '#8a3292', 0.24, 1.3), (0.813, 0.935, '#48104e', 0.29, 2.1)):
        ya, yb = ysag(a, X0_, YL, X1_, YL, 0.03), ysag(b, X0_, YL, X1_, YL, 0.03)
        hem = [(b + 0.006, yb + ln), ((a + b) / 2 + 0.02, (ya + yb) / 2 + ln + 0.012 * math.sin(ph)), (a - 0.004, ya + ln - 0.008)]
        cm = poly([(a, ya), ((a + b) / 2, (ya + yb) / 2 + 0.006), (b, yb)] + hem)
        folds = 0.5 + 0.5 * np.sin((XN - a) * 2 * math.pi / 0.036 + ph)
        cv.shape(cm, col, bevel=0.012, gloss=0.2, shadow=0.3, outline=0.5, ow=0.005)
        cv.mul(cm * folds, 0.28)
        cv.add('#f0a0f8', cm * (1 - folds) * 0.1)
        cv.shape(rects([(a + 0.008, ya - 0.012, a + 0.016, ya + 0.012), (b - 0.016, yb - 0.012, b - 0.008, yb + 0.012)]), '#c8a070', bevel=0.002, shadow=0, outline=0.5, ow=0.003)
        dr = ells([((a + b) / 2 + o, (ya + yb) / 2 + ln + 0.03 + 0.02 * k, 0.004, 0.006) for k, o in enumerate((-0.02, 0.025))])
        cv.over(col, dr * 0.9)

    # stone dye vats
    def vat(cx, top, bot, rx, ry):
        bm = union(rect(cx - rx, top, cx + rx, bot), ell(cx, bot, rx, ry))
        cv.shape(bm, hgrad('#f0dcb4', '#a88458', cx - rx, cx + rx), bevel=0.012, gloss=0.15, shadow=0.35)
        cv.mul(bm * lines([((cx - rx, y), (cx + rx, y)) for y in np.arange(top + 0.04, bot, 0.04)], 0.003), 0.25)
        cv.shape(ell(cx, top, rx, ry), '#f2e4c6', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
        cv.shape(ell(cx, top + 0.003, rx * 0.84, ry * 0.68), rgrad(cx - rx * 0.3, top - ry * 0.3, rx, '#b444b8', '#3c0a40'), bevel=0.004, gloss=0.7,
                 shadow=0, outline=0.4, ow=0.004)
        dm = union(*[line([(cx + o * rx, top + ry * 0.7), (cx + o * rx, top + ry + L)], 0.009) for (o, L) in ((-0.6, 0.06), (0.1, 0.1), (0.55, 0.04))])
        tint(cv, dm * bm, '#8a2a90', 0.8)
    vat(0.44, 0.49, 0.6, 0.085, 0.025)
    vat(0.19, 0.54, 0.7, 0.12, 0.034)
    # heap of broken shells
    heap = spoly([(0.02, 0.96), (0.05, 0.85), (0.15, 0.78), (0.27, 0.8), (0.35, 0.88), (0.37, 0.97)], 5)
    cv.shape(heap, '#cdbb9c', bevel=0.03, gloss=0.1, shadow=0.3)
    groups = [[], [], []]
    for i in range(110):
        x, y = 0.03 + cv.rng.random() * 0.34, 0.79 + cv.rng.random() * 0.17
        if at(heap, x, y) < 0.6:
            continue
        r = 0.008 + 0.012 * cv.rng.random()
        a0 = cv.rng.random() * 6.28
        groups[i % 3].append([(x + r * math.cos(a0 + k * 2.1 + cv.rng.random() * 0.7), y + r * 0.7 * math.sin(a0 + k * 2.1 + cv.rng.random() * 0.7)) for k in range(3)])
    for c, ps in zip(('#f2e6cc', '#b89870', '#9a5a8e'), groups):
        if ps:
            cv.shape(polys(ps), c, bevel=0.003, gloss=0.4, shadow=0.15, outline=0.45, ow=0.003)
    murex(cv, 0.2, 0.8, 0.045, -30)
    murex(cv, 0.3, 0.84, 0.04, 200, col='#e2c89a', mouth='#b45aa8')
    # basket of murex shells
    basket(cv, 0.5, 0.8, 0.22, 0.15, '#b47a3a')
    for (x, y, s, a) in ((0.43, 0.79, 0.04, -20), (0.5, 0.775, 0.045, 15), (0.575, 0.79, 0.04, 160), (0.465, 0.8, 0.036, 120), (0.54, 0.805, 0.038, -150)):
        murex(cv, x, y, s, a)
    cv.shape(ring(0.5, 0.8, 0.11, 0.018, 0.014) * band(0.8, 2), '#9a6430', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)
    # purple paw prints
    pp = Z()
    for (x, y) in ((0.62, 0.9), (0.6, 0.94), (0.66, 0.955)):
        pp = union(pp, ell(x, y, 0.011, 0.007), *[ell(x + dx, y - 0.012, 0.004, 0.0035) for dx in (-0.009, 0.0, 0.009)])
    cv.over('#7a2a82', pp * 0.75)
    # the dog with the purple mouth
    s = 0.5
    cx, base = 0.78, 0.95
    dm = dog_sit(cv, cx, base, s, d=-1, col='#8a5a34', patch='#e4cca2', expr='hope')
    f = lambda u: cx - u * s
    y_ = lambda v: base + v * s
    mz = ellp(f(0.29), y_(-0.735), s * 0.11, s * 0.075, 25) * dm
    tint(cv, mz, '#a030b0', 0.85, 2.3)
    tint(cv, ellp(f(0.12), y_(-0.01), s * 0.1, s * 0.03) * dm, '#a030b0', 0.8, 2.3)
    drip = union(drop_m(f(0.3), y_(-0.62), 0.006, -90), drop_m(f(0.24), y_(-0.6), 0.005, -90))
    cv.shape(drip, '#8a1e98', bevel=0.003, gloss=0.7, shadow=0, outline=0.4, ow=0.003)
    sparkles(cv, 5, f(0.4), y_(-0.82), f(0.15), y_(-0.66), '#ffd0ff', 0.003, 0.006, a=0.9, glow=0.5)
    return fin(cv)


# ============================================================== 2. THALES AND THE PRESSES
def olive_tree(cv, cx, cy, w, h, rng):
    es = []
    for _ in range(26):
        es.append((cx + (rng.random() - 0.5) * w, cy + (rng.random() - 0.5) * h, w * (0.1 + 0.08 * rng.random()), h * (0.12 + 0.08 * rng.random())))
    m = ells(es)
    cv.shape(m, '#7f9a80', bevel=0.02, gloss=0.15, shadow=0.25, outline=0.4)
    lv = Z()
    for _ in range(140):
        x, y = cx + (rng.random() - 0.5) * w * 1.05, cy + (rng.random() - 0.5) * h * 1.05
        lv = union(lv, ellp(x, y, 0.012, 0.004, rng.random() * 180))
    cv.over('#c8d6bc', lv * m * 0.75)
    cv.over('#4e6a52', shift(lv, 0.004, 0.006) * m * 0.4)
    return m


@reg
def hz_za_thales_presses():
    cv = Canvas(7102)
    cv.fill(vgrad('#86bce6', '#eef2ea', 0.0, 0.32))
    olive_tree(cv, 0.24, 0.17, 0.42, 0.24, cv.rng)
    olive_tree(cv, 0.82, 0.14, 0.42, 0.22, cv.rng)
    # white stone wall and courtyard
    cv.shape(band(0.27, 0.64), vgrad('#f2ede0', '#d8d0bc', 0.27, 0.64), bevel=0.006, gloss=0.1, shadow=0.3, outline=0.4)
    jl = [((XMIN, y), (XMAX, y)) for y in (0.36, 0.45, 0.54)] + [((x + 0.06 * (k % 2), y0), (x + 0.06 * (k % 2), y0 + 0.09)) for k, y0 in enumerate((0.27, 0.36, 0.45, 0.54)) for x in np.arange(XMIN, XMAX, 0.12)]
    cv.mul(lines(jl, 0.003) * band(0.27, 0.64), 0.15)
    cv.shape(band(0.255, 0.285), '#e4dccb', bevel=0.005, gloss=0.2, shadow=0.25, outline=0.45)
    cv.over(vgrad('#ddd0b4', '#bca884', 0.64, 1.0), band(0.64, 1.2))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.7, 0.78, 0.88)] + [((x, 0.64), (x + (x - 0.5) * 0.4, 1.0)) for x in np.arange(-0.1, 1.1, 0.14)], 0.003) * band(0.64, 1.2), 0.12)
    # beam press: stone pillar, beam, weight
    pil = rect(0.05, 0.2, 0.17, 0.76)
    cv.shape(pil, hgrad('#fbf8f0', '#c8c0ae', 0.05, 0.17), bevel=0.01, gloss=0.2, shadow=0.4)
    cv.shape(rect(0.04, 0.18, 0.18, 0.215), '#ece6d6', bevel=0.004, gloss=0.2, shadow=0.2)
    cv.shape(rect(0.085, 0.39, 0.135, 0.48), '#4a4036', bevel=0.004, depth=-1, gloss=0.1, shadow=0, outline=0.4)
    beam = line([(0.1, 0.43), (0.93, 0.5)], 0.048, round_caps=False)
    cv.shape(beam, vgrad('#9a6c40', '#5a3a20', 0.4, 0.53), bevel=0.012, gloss=0.25, shadow=0.4)
    cv.mul(beam * lines([((0.1, 0.43 + k * 0.012), (0.93, 0.5 + k * 0.012)) for k in (-1, 0, 1)], 0.002), 0.25)
    cv.shape(line([(0.89, 0.5), (0.89, 0.6)], 0.006), '#8a7050', bevel=0.002, shadow=0.2, outline=0.4, ow=0.004)
    cv.shape(spoly([(0.83, 0.6), (0.95, 0.595), (0.97, 0.69), (0.82, 0.7)], 4), '#b0a898', bevel=0.02, gloss=0.2, shadow=0.35)
    # press bed, basket stack, oil
    cv.shape(union(ell(0.6, 0.66, 0.14, 0.04), rect(0.46, 0.66, 0.74, 0.7), ell(0.6, 0.7, 0.14, 0.04)), '#e8e2d4', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.shape(ring(0.6, 0.66, 0.12, 0.032, 0.01), '#c8a030', bevel=0.003, depth=-1, gloss=0.6, shadow=0, outline=0.3)
    for k in range(4):
        yb = 0.65 - k * 0.035
        mk = union(ell(0.6, yb, 0.09, 0.022), rect(0.51, yb - 0.022, 0.69, yb), ell(0.6, yb - 0.022, 0.09, 0.022))
        cv.shape(mk, '#a88050', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
        cv.mul(mk * lines([((0.51, yb - 0.011 + o), (0.69, yb - 0.011 + o)) for o in (-0.006, 0.006)], 0.002), 0.3)
    cv.shape(rect(0.5, 0.5, 0.7, 0.515), '#6a4a2a', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    oil = union(*[line([(x, 0.52 + o), (x + 0.002, 0.64)], 0.006) for (x, o) in ((0.53, 0.04), (0.6, 0.0), (0.67, 0.03))])
    cv.shape(oil, '#e8b428', bevel=0.003, gloss=0.8, shadow=0, outline=0.3, ow=0.003)
    jx, jb, jh, jw = 0.6, 0.97, 0.18, 0.14
    stream = line([(0.6, 0.715), (0.601, 0.795)], 0.009)
    cv.shape(rect(0.585, 0.695, 0.615, 0.72), '#e0d8c8', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    jm = jar(jx, jb, jh, jw)
    cv.shape(jm, hgrad('#d8784a', '#8a3e1e', jx - jw / 2, jx + jw / 2), bevel=0.02, gloss=0.35, shadow=0.35)
    cv.over('#2a1810', jm * band(jb - jh * 0.62, jb - jh * 0.58) * 0.6)
    cv.shape(stream, '#f0c030', bevel=0.004, gloss=0.9, shadow=0, outline=0.35, ow=0.003)
    cv.glow(stream, '#ffd860', 0.01, 0.6)
    cv.shape(ell(jx, jb - jh + 0.004, jw * 0.18, 0.008), '#d8a020', bevel=0.003, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
    # Thales sitting on the beam with his wax tablet
    sk = SK['olive']
    tb = body(cv, (0.355, 0.285), (0.36, 0.425), 0.46, 1, arms=([(0.32, 0.36), (0.405, 0.405)], [(0.4, 0.355), (0.45, 0.385)]),
              legs=([(0.43, 0.455), (0.425, 0.585)], [(0.44, 0.45), (0.45, 0.59)]), cloth='#d6ccb2', skin=sk, shoe='#7a5432',
              robe=[(0.31, 0.38), (0.41, 0.37), (0.47, 0.44), (0.46, 0.5), (0.33, 0.47)], head=(0.358, 0.23), sleeve=0.7)
    cv.over('#bfb296', tb['mask'] * lines([((0.31, 0.3), (0.44, 0.47)), ((0.33, 0.31), (0.46, 0.43))], 0.004) * 0.6)
    hd(cv, 0.36, 0.228, 0.046, sk, d=1, expr='calm', hair='bald', hairc='#b0aaa0', beard='full', beardc='#c4beb2', look=(0.6, 0.8))
    tab = rot(rect(0.385, 0.385, 0.48, 0.43), 10, 0.43, 0.41)
    cv.shape(tab, '#8a6038', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    wx = rot(rect(0.393, 0.392, 0.472, 0.423), 10, 0.43, 0.41)
    cv.shape(wx, '#3e2c22', bevel=0.003, depth=-1, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cv.over('#c8b08a', rot(lines([((0.4, y), (0.46 - 0.01 * k, y)) for k, y in enumerate((0.4, 0.408, 0.416))], 0.002), 10, 0.43, 0.41) * 0.8)
    hand(cv, 0.45, 0.39, 0.012, sk)
    cv.shape(line([(0.452, 0.385), (0.47, 0.355)], 0.004), '#d8c8a0', bevel=0.001, shadow=0.1, outline=0.4, ow=0.003)
    # the arguing farmers
    person(cv, 0.15, 0.99, 0.52, d=1, cloth='#9a5a3a', skin=SK['tan'], arms=([(-0.13, -0.5), (-0.08, -0.38)], [(0.17, -0.74), (0.3, -0.84)]),
           legs='walk', robe='tunic', legc=SK['tan'], shoe='#6a4426', expr='shout', hair='tousled', hairc='#2a1a10', beard='short',
           beardc='#2a1a10', blush=0.3)
    basket(cv, 0.3, 0.9, 0.13, 0.08, '#a87038', fill='olives', fillc='#2c2030', seed=3, fill_r=0.011)
    wb = person(cv, 0.86, 1.0, 0.54, d=-1, cloth='#4a6a9a', skin=SK['olive'], arms=([(0.06, -0.5), (0.2, -0.47)], [(0.12, -0.52), (0.24, -0.5)]),
                legs='stand', robe='long', expr='annoyed', hair='bun', hairc='#2a1810', blush=0.35)
    basket(cv, 0.72, 0.72, 0.14, 0.085, '#b07a40', fill='olives', fillc='#2a1e2c', seed=5, fill_r=0.011)
    for (x, y) in ((0.785, 0.735), (0.725, 0.74)):
        hand(cv, x, y, 0.013, SK['olive'])
    motion(cv, [[(0.66, 0.47), (0.63, 0.44)], [(0.665, 0.5), (0.625, 0.5)], [(0.06, 0.48), (0.04, 0.44)]], '#5a4a3a', 0.004, 0.7)
    return fin(cv)


# ============================================================== 3. THREE RAVENS
def raven(cv, x, y, s, d=1, col='#15151b', ang=0.0):
    f = lambda pts: [rp((x + d * u * s, y + v * s), (x, y), ang * d) for (u, v) in pts]
    wing = [(0.15, -0.05), (0.05, -0.35), (-0.1, -0.62), (-0.2, -0.8), (-0.26, -0.7), (-0.31, -0.76), (-0.35, -0.65), (-0.4, -0.68),
            (-0.42, -0.57), (-0.47, -0.58), (-0.42, -0.42), (-0.28, -0.12), (-0.1, 0.02)]
    far = [(u * 0.8 + 0.12, v * 0.85 - 0.02) for (u, v) in wing]
    cv.shape(poly(f(far)), lighten(col, 0.05), bevel=s * 0.05, gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)
    bm = union(poly(cr(f([(-0.3, 0.0), (0.0, -0.12), (0.3, -0.1), (0.42, -0.02), (0.3, 0.1), (0.0, 0.12)]), 4, True)),
               ell(*f([(0.36, -0.08)])[0], s * 0.11),
               poly(f([(-0.25, -0.03), (-0.62, -0.12), (-0.66, 0.02), (-0.62, 0.14), (-0.25, 0.08)])))
    cv.shape(bm, col, bevel=s * 0.06, gloss=0.4, shadow=0.2, outline=0.5, ow=0.005)
    cv.shape(poly(f([(0.42, -0.13), (0.66, -0.05), (0.42, -0.02)])), '#2a2a30', bevel=s * 0.02, gloss=0.5, shadow=0, outline=0.5, ow=0.004)
    wm = poly(f(wing))
    cv.shape(wm, col, bevel=s * 0.06, gloss=0.35, shadow=0.15, outline=0.5, ow=0.005)
    cv.mul(wm * lines([(f([(-0.1 - 0.06 * k, -0.1)])[0], f([(-0.2 - 0.05 * k, -0.68 + 0.04 * k)])[0]) for k in range(4)], 0.003), 0.3)
    cv.add('#7a88b8', union(bm, wm) * 0.08)
    ex, ey = f([(0.4, -0.11)])[0]
    cv.over('#e8e0c8', ell(ex, ey, s * 0.025))
    return union(bm, wm)


@reg
def hz_za_three_ravens():
    cv = Canvas(7103)
    HZ_ = 0.45
    cv.fill(vgrad('#48546a', '#ecd29a', 0.0, HZ_))
    cv.add('#ffe2a0', rmask(0.84, HZ_, 0.55) ** 2 * 0.7)
    n = noise(cv.rng, 3, 3)
    cl = np.clip((n - 0.5) * 3, 0, 1) * band(0.05, 0.36) * np.clip(np.sin(YN * 40) * 0.5 + 0.6, 0, 1)
    cv.over('#5a6274', cl * 0.35 * vmask(0.4, 0.05))
    cv.add('#ffe0a8', cl * 0.12)
    # faint snowy mountains far ahead
    pts = [(0.6, HZ_)]
    for i, x in enumerate(np.arange(0.62, XMAX + 0.1, 0.03)):
        pts.append((x, HZ_ - (0.018 + 0.042 * abs(math.sin(i * 1.7 + 0.4))) * np.clip((x - 0.6) * 8, 0, 1)))
    pts += [(XMAX + 0.1, HZ_ + 0.005), (0.6, HZ_ + 0.005)]
    mm = poly(pts)
    cv.over('#7e8aa2', mm * 0.75)
    cv.over('#fbf6ea', mm * np.clip((HZ_ - 0.012 - YN) / 0.01, 0, 1) * 0.8)
    cv.over('#ecd29a', mm * 0.15)
    # slate sea
    cv.over(vgrad('#7a8494', '#2e3846', HZ_, 1.0), band(HZ_, 1.2))
    cv.add('#ffe0a0', band(HZ_, 0.8) * rmask(0.84, HZ_ + 0.01, 0.3) * np.clip((noise(cv.rng, 40, 2) - 0.45) * 3, 0, 1) * 0.5)
    wv = []
    for _ in range(60):
        x, y = cv.rng.random() * 1.1 - 0.05, 0.47 + cv.rng.random() ** 1.3 * 0.53
        L = 0.02 + 0.05 * (y - 0.5)
        wv.append(((x, y), (x + L, y - 0.004)))
    cv.over('#c8d0d8', lines(wv, 0.003) * 0.5)
    cv.mul(shift(lines(wv, 0.004), 0.0, 0.006), 0.25)
    # the man at the prow, releasing the raven
    lit = ('#ffe4a8', 1.0, -0.4, 0.55)
    person(cv, 0.745, 0.73, 0.38, d=1, cloth='#5a6a4e', skin=SK['fair'], arms=([(0.02, -0.82), (0.12, -0.98)], [(0.14, -0.78), (0.26, -0.92)]),
           legs='stand', robe='tunic', legc='#4a3a2a', expr='hope', hair='long', hairc='#c89a58', beard='full', beardc='#c89a58',
           look=(1, -1), tilt=-12, lit=lit)
    cv.shape(sline([(0.72, 0.5), (0.68, 0.58), (0.66, 0.68)], 0.03), '#8a3426', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    # longship
    gun = [(0.88, 0.555), (0.8, 0.645), (0.6, 0.69), (0.3, 0.69), (0.14, 0.645), (0.06, 0.555)]
    keel = [(0.06, 0.56), (0.11, 0.67), (0.22, 0.75), (0.5, 0.78), (0.74, 0.75), (0.83, 0.67), (0.88, 0.56)]
    hull = poly(cr(gun, 4) + cr(keel, 4))
    mast = rect(0.415, 0.08, 0.432, 0.7)
    cv.shape(mast, '#6a4a2a', bevel=0.004, gloss=0.25, shadow=0.3, outline=0.5, ow=0.005)
    rig = lines([((0.42, 0.08), (0.86, 0.5)), ((0.42, 0.08), (0.08, 0.52)), ((0.2, 0.11), (0.14, 0.62)), ((0.65, 0.11), (0.74, 0.62))], 0.003)
    cv.over('#3a2a1a', rig * 0.8)
    sail = poly(cr([(0.19, 0.11), (0.43, 0.095), (0.66, 0.11), (0.68, 0.32), (0.645, 0.5), (0.43, 0.53), (0.2, 0.5), (0.18, 0.3)], 4, True))
    stripes = (np.sin((XN - 0.19) * 2 * math.pi / 0.094) > 0).astype(np.float32)
    cv.shape(sail, '#e2d2b0', bevel=0.04, depth=1.2, gloss=0.15, shadow=0.35, outline=0.5)
    cv.over('#a8342a', sail * blur(stripes, 0.0015) * 0.85)
    cv.mul(sail * hmask(0.3, 0.68), 0.2)
    cv.add('#ffe8b8', sail * (1 - hmask(0.18, 0.4)) * 0.15)
    cv.shape(line([(0.17, 0.105), (0.69, 0.105)], 0.012), '#5a3e22', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(hull, vgrad('#7a5432', '#3a2614', 0.56, 0.78), bevel=0.012, gloss=0.3, shadow=0.3)
    strakes = Z()
    for o in (0.022, 0.044, 0.066):
        strakes = union(strakes, line([(x, y + o * (1 - abs(x - 0.47) * 0.9)) for (x, y) in cr(gun, 4)], 0.003))
    cv.mul(hull * strakes, 0.35)
    for (end, d_) in (((0.88, 0.56), 1), ((0.06, 0.56), -1)):
        ex, ey = end
        curl = sline([(ex, ey + 0.01), (ex + d_ * 0.02, ey - 0.06), (ex + d_ * 0.005, ey - 0.12), (ex - d_ * 0.025, ey - 0.12), (ex - d_ * 0.02, ey - 0.09)], 0.02)
        cv.shape(curl, '#6a4628', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.5, ow=0.004)
    shc = ('#d8a830', '#a8302a', '#2a2a2a', '#e8dcc0')
    for i, x in enumerate(np.arange(0.17, 0.72, 0.062)):
        y = 0.69 - 0.045 * max(0, abs(x - 0.45) - 0.12) / 0.3 - 0.012
        sm = ell(x, y, 0.028)
        cv.shape(sm, shc[i % 4], bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55, ow=0.004)
        cv.shape(ell(x, y, 0.008), '#b8b0a0', bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    cv.add('#ffffff', blur(line(sag(0.04, 0.775, 0.92, 0.775, 0.012), 0.012), 0.004) * 0.6)
    cv.over(vgrad('#4a5462', '#2a3240', 0.77, 1.0), band(0.79, 1.2) * 0.55)
    # the raven flying ahead
    raven(cv, 0.79, 0.24, 0.16, d=1, ang=-8)
    motion(cv, [[(0.64, 0.25), (0.69, 0.245)], [(0.645, 0.29), (0.69, 0.285)]], '#fff0d0', 0.004, 0.7)
    return fin(cv)


# ============================================================== 4. STOP THE WATER
def meander(x0, x1, y, h):
    segs = []
    step = h * 1.6
    x = x0
    while x < x1:
        segs += [((x, y + h), (x, y)), ((x, y), (x + step * 0.75, y)), ((x + step * 0.75, y), (x + step * 0.75, y + h * 0.65)),
                 ((x + step * 0.75, y + h * 0.65), (x + step * 0.35, y + h * 0.65)), ((x, y + h), (x + step, y + h))]
        x += step
    return segs


def painted_jar(cv, m, cx, top, bot, w):
    h = bot - top
    cv.shape(m, hgrad('#d8642e', '#8a3010', cx - w, cx + w), bevel=0.02, gloss=0.35, shadow=0.35)
    cv.over('#1a120e', m * union(band(top, top + h * 0.3), band(top + h * 0.7, bot + 0.01)) * 0.92)
    cv.over('#d8642e', m * band(top + h * 0.12, top + h * 0.17) * 0.9)
    pal = lines([((cx + o, top + h * 0.38), (cx + o + w * 0.12, top + h * 0.62)) for o in np.arange(-w, w, w * 0.32)], 0.007)
    cv.over('#1a120e', m * pal * 0.9)
    cv.add('#ffffff', m * ellp(cx - w * 0.45, top + h * 0.45, w * 0.18, h * 0.2, 20) * 0.25)


@reg
def hz_za_stop_the_water():
    cv = Canvas(7104)
    cv.fill(vgrad('#f2ede2', '#d6ccb8', 0.0, 0.7))
    cv.shape(band(0.0, 0.07), '#c0663a', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.4)
    cv.over('#1e1410', lines(meander(XMIN, XMAX, 0.017, 0.035), 0.006) * 0.85)
    for x in (0.07, 0.97):
        cv.shape(rect(x - 0.045, 0.07, x + 0.045, 0.8), hgrad('#fffbf2', '#c4bba8', x - 0.045, x + 0.045), bevel=0.02, gloss=0.25, shadow=0.35)
        cv.mul(rects([(x - 0.03 + k * 0.02, 0.09, x - 0.025 + k * 0.02, 0.8) for k in range(4)]), 0.07)
    # juror benches and jurors (rows from the back)
    rows = ((0.4, 0.034, 0.16), (0.51, 0.038, 0.2), (0.62, 0.042, 0.24))
    clr = ['#7a5a9a', '#c0a070', '#5a7a5a', '#a84a3a', '#d8d0c0', '#4a6a8a', '#8a6a4a', '#b87a5a']
    exprs = ['calm', 'puzzled', 'sleep', 'annoyed', 'awe', 'calm', 'puzzled', 'serene']
    k = 0
    for (ys, hr, s) in rows:
        cv.shape(rect(0.46, ys - 0.004, XMAX + 0.1, ys + 0.1), vgrad('#e8e0ce', '#c4b8a0', ys, ys + 0.1), bevel=0.006, gloss=0.15, shadow=0.35, outline=0.45)
        for x in np.arange(0.5 + (0.03 if hr > 0.035 else 0.0), 1.0, 0.105):
            sk = [SK['olive'], SK['tan'], SK['fair'], SK['brown']][k % 4]
            body(cv, (x, ys - 0.36 * s), (x, ys - 0.005), s, -1, arms=(None, None), legs=(None, None), cloth=clr[k % len(clr)], skin=sk,
                 head=(x - 0.003, ys - 0.36 * s - 0.05 * s / 0.2 * 0.7))
            hd(cv, x - 0.004, ys - 0.36 * s - 0.035 * s / 0.16, hr, sk, d=-1, expr=exprs[k % len(exprs)], hair=['short', 'bald', 'tousled', 'short'][k % 4],
               hairc=['#2a1a10', '#8a8478', '#3a2414', '#5a5048'][k % 4], beard=[None, 'full', 'short', 'full'][k % 4], beardc=['#3a2a1a', '#b0aaa0'][k % 2])
            k += 1
    # floor
    cv.over(vgrad('#cfc2a8', '#a89878', 0.8, 1.0), band(0.8, 1.2))
    cv.mul(lines([((XMIN, 0.86), (XMAX, 0.86)), ((XMIN, 0.94), (XMAX, 0.94))], 0.003), 0.15)
    # the official standing behind the water clock, finger ready over the spout, watching the speaker
    ob = person(cv, 0.2, 0.96, 0.78, d=1, cloth='#8a6a4a', skin=SK['olive'], arms=([(-0.08, -0.5), (-0.06, -0.37)], [(0.2, -0.66), (0.3, -0.58)]),
                legs='stand', robe='long', robec='#a88a5a', expr='puzzled', hair='short', hairc='#3a2a1a', beard='short', beardc='#3a2a1a', look=(1, 0))
    # the water clock: upper jar on a stand, spout, lower jar on the floor
    cv.shape(union(rect(0.235, 0.6, 0.375, 0.92), rect(0.22, 0.585, 0.39, 0.615), rect(0.22, 0.9, 0.39, 0.93)), hgrad('#fbf6ea', '#bcb29c', 0.22, 0.39),
             bevel=0.01, gloss=0.2, shadow=0.4)
    uj = union(ell(0.305, 0.5, 0.1, 0.085), rect(0.26, 0.38, 0.35, 0.43), rrect(0.245, 0.37, 0.365, 0.39, 0.006), rect(0.275, 0.565, 0.335, 0.588))
    painted_jar(cv, uj, 0.305, 0.37, 0.588, 0.1)
    spout = line([(0.395, 0.548), (0.445, 0.556)], 0.013)
    cv.shape(spout, '#d0a040', bevel=0.004, gloss=0.8, shadow=0.25, outline=0.55, ow=0.004)
    wtr = line(bez((0.448, 0.558), (0.468, 0.575), (0.475, 0.8)), 0.009)
    cv.shape(wtr, '#a8dcff', bevel=0.003, gloss=0.9, shadow=0, outline=0.35, ow=0.003)
    cv.add('#ffffff', line(bez((0.446, 0.558), (0.465, 0.575), (0.472, 0.8)), 0.0025) * 0.8)
    lj = jar(0.48, 0.96, 0.16, 0.14)
    painted_jar(cv, lj, 0.48, 0.8, 0.96, 0.07)
    cv.shape(ell(0.48, 0.802, 0.024, 0.007), '#5aa8e0', bevel=0.002, gloss=0.9, shadow=0, outline=0.4, ow=0.003)
    sparkles(cv, 4, 0.46, 0.78, 0.5, 0.8, '#ffffff', 0.002, 0.004, a=1.0, glow=0.4)
    hand(cv, 0.432, 0.51, 0.017, SK['olive'])
    cv.shape(line([(0.438, 0.522), (0.442, 0.538)], 0.007), SK['olive'], bevel=0.002, gloss=0.2, shadow=0.1, outline=0.5, ow=0.003)
    # the speaker in his himation
    sp = person(cv, 0.7, 1.02, 0.66, d=1, cloth='#f2eee2', skin=SK['tan'], arms=([(-0.1, -0.5), (-0.06, -0.38)], [(0.16, -0.74), (0.3, -0.84)]),
                legs='stand', robe='long', expr='shout', hair='short', hairc='#2a1a10', beard='full', beardc='#2a1a10', look=(1, -0.4))
    drape = poly([(0.64, 0.6), (0.71, 0.58), (0.76, 0.78), (0.8, 1.02), (0.66, 1.02)])
    cv.shape(drape * sp['mask'], '#e6e0d0', bevel=0.01, gloss=0.2, shadow=0.1, outline=0.4, ow=0.004)
    cv.over('#3a5a9a', sp['mask'] * line([(0.665, 0.6), (0.79, 1.0)], 0.01) * 0.85)
    cv.mul(sp['mask'] * lines([((0.68, 0.62), (0.7, 0.98)), ((0.72, 0.66), (0.75, 0.98))], 0.003), 0.15)
    return fin(cv)


# ============================================================== 5. A NEW NOSE
def pipal_leaf(cv, x, y, s, ang=0.0, col='#3a9a3a'):
    T = lambda u, v: rp((x + u * s, y + v * s), (x, y), ang)
    pts = [T(u, v) for (u, v) in [(0.0, 0.62), (-0.5, 0.45), (-0.62, 0.0), (-0.45, -0.4), (-0.15, -0.72), (0.0, -1.25), (0.15, -0.72), (0.45, -0.4), (0.62, 0.0), (0.5, 0.45)]]
    m = poly(cr(pts, 5, True))
    cv.shape(m, col, bevel=s * 0.15, gloss=0.4, shadow=0.3, outline=0.55, ow=0.004)
    vein = [(T(0, 0.6), T(0, -1.1))] + [(T(0, v), T(sg * 0.5, v - 0.25)) for v in (0.3, -0.05, -0.4) for sg in (-1, 1)]
    cv.over(lighten(col, 0.45), lines(vein, 0.003) * m * 0.8)
    cv.shape(line([T(0, 0.6), T(0.05, 0.95)], 0.006), darken(col, 0.2), bevel=0.002, shadow=0.1, outline=0.4, ow=0.003)
    return m


@reg
def hz_za_new_nose():
    cv = Canvas(7105)
    cv.fill(vgrad('#e4ac58', '#b07636', 0.0, 0.82))
    cv.img = np.clip(cv.img * (0.92 + 0.14 * noise(cv.rng, 14, 3)[..., None]), 0, 1)
    # window with a palm frond and a slanting light beam
    win = union(rect(0.1, 0.18, 0.3, 0.42), ell(0.2, 0.18, 0.1, 0.08))
    cv.shape(win, vgrad('#9cd0f0', '#e8f2e8', 0.1, 0.42), bevel=0.012, depth=-1, gloss=0.1, shadow=0, outline=0.5)
    cv.over('#a8b878', win * band(0.37, 0.43))
    cv.over('#5a8a40', win * union(ell(0.16, 0.33, 0.035, 0.03), ell(0.19, 0.31, 0.03, 0.03), rect(0.172, 0.33, 0.18, 0.38)) * 0.9)
    cv.shape(ring(0.2, 0.18, 0.1, 0.08, 0.012) * band(0, 0.18), '#c88a48', bevel=0.004, gloss=0.2, shadow=0.2)
    cv.add('#fff0c0', poly([(0.1, 0.42), (0.3, 0.42), (0.75, 0.88), (0.42, 0.9)]) * 0.18)
    # floor mat
    cv.over(vgrad('#c89a58', '#a87a40', 0.82, 1.0), band(0.82, 1.2))
    cv.mul(band(0.82, 1.2) * (np.sin(XN * 2 * math.pi / 0.03) > 0.6), 0.1)
    cv.over('#8a3a2a', band(0.83, 0.845) * 0.5)
    # oil lamp
    lamp = spoly([(0.07, 0.885), (0.1, 0.91), (0.16, 0.91), (0.19, 0.88), (0.17, 0.875), (0.12, 0.885)], 4)
    cv.shape(lamp, '#a85a30', bevel=0.008, gloss=0.3, shadow=0.35)
    flamelet(cv, 0.175, 0.877, 0.032, 0.9)
    # patient sitting cross-legged
    sk = SK['tan']
    sitting(cv, 0.27, 0.86, 0.62, 1, cloth=sk, skin=sk, arms='knees', legc='#f2efe6', shoe=None,
            robe=[(0.21, 0.74), (0.33, 0.73), (0.44, 0.8), (0.49, 0.86), (0.2, 0.87)], expr='hope', hair='topknot', hairc='#1e1610',
            beard='short', beardc='#2a1e14', look=(1, -0.2))
    # surgeon kneeling, holding up the leaf pattern
    ss = SK['brown']
    sb = body(cv, (0.655, 0.45), (0.675, 0.69), 0.64, -1, arms=([(0.64, 0.58), (0.57, 0.62)], [(0.57, 0.5), (0.5, 0.505)]),
              legs=([(0.57, 0.83), (0.74, 0.87)], [(0.56, 0.84), (0.72, 0.88)]), cloth='#f4f1e8', skin=ss, sleeve=0.0,
              robe=[(0.6, 0.62), (0.75, 0.62), (0.78, 0.87), (0.52, 0.875)], robec='#f4f1e8', head=(0.645, 0.37))
    cv.over('#e2dccc', sb['mask'] * line([(0.62, 0.45), (0.71, 0.66)], 0.03) * 0.8)
    cv.over('#c8a040', sb['mask'] * line([(0.6, 0.87), (0.78, 0.865)], 0.006) * 0.8)
    hd(cv, 0.645, 0.37, 0.06, ss, d=-1, expr='calm', hair='topknot', hairc='#dcd8d0', beard='long', beardc='#ece8e0', look=(1, 0.2))
    pipal_leaf(cv, 0.42, 0.47, 0.07, -70, '#3c9c3a')
    hand(cv, 0.5, 0.505, 0.017, ss)
    # bronze instruments laid out on a cloth
    cloth = poly([(0.33, 0.9), (0.6, 0.895), (0.63, 0.965), (0.3, 0.97)])
    cv.shape(cloth, '#f6f2e8', bevel=0.006, gloss=0.2, shadow=0.3)
    cv.over('#c84a2a', cloth * band(0.955, 0.962) * 0.7)
    tools = Z()
    for k, x in enumerate(np.arange(0.37, 0.6, 0.04)):
        tools = union(tools, line([(x, 0.91), (x + 0.012, 0.955)], 0.006))
        tools = union(tools, ellp(x + (0.0 if k % 2 else 0.013), 0.91 if k % 2 else 0.955, 0.007, 0.012, -15))
    cv.shape(tools, '#cc9440', bevel=0.003, gloss=0.8, shadow=0.25, outline=0.5, ow=0.003)
    cv.add('#ffd890', rmask(0.17, 0.84, 0.4) ** 2 * 0.3)
    return fin(cv)


# ============================================================== 6. THE CASTAWAY PILOT
@reg
def hz_za_castaway_pilot():
    cv = Canvas(7106)
    cv.fill(vgrad('#2a86d8', '#c8e4f2', 0.0, 0.42))
    K.hills(cv, 0.42, '#d0a688', 0.025, seed_scale=4, soft=1.5)
    cv.over('#c8e4f2', band(0.36, 0.43) * 0.35)
    cv.over(vgrad('#167aaa', '#3ccac4', 0.42, 0.6), band(0.42, 0.62))
    cv.add('#ffffff', band(0.42, 0.62) * np.clip((noise(cv.rng, 30, 2) - 0.6) * 4, 0, 1) * 0.45)
    shore = [(XMIN - 0.1, 0.6), (0.2, 0.615), (0.5, 0.6), (0.8, 0.62), (XMAX + 0.1, 0.605)]
    sand = poly(shore + [(XMAX + 0.1, 1.2), (XMIN - 0.1, 1.2)])
    cv.over(vgrad('#c8a868', '#ecd08c', 0.6, 0.7), sand)
    cv.over(vgrad('#ecd08c', '#d2a65e', 0.68, 1.0), sand * vmask(0.64, 0.7))
    cv.add('#ffffff', blur(line([(x, y + 0.002) for (x, y) in shore], 0.014), 0.004) * 0.9)
    cv.img = np.clip(cv.img * (1 + (noise(cv.rng, 30, 2) - 0.5)[..., None] * 0.15 * sand[..., None]), 0, 1)
    # stranded stitched-plank ship
    xs = np.linspace(-0.16, 0.4, 28)
    gun = [(x, 0.6 - 0.11 * float(np.clip((x - 0.24) / 0.16, 0, 1)) ** 2 - 0.03 * float(np.clip((-0.04 - x) / 0.12, 0, 1))) for x in xs]
    kee = [(x, 0.72 - 0.15 * float(np.clip((x - 0.2) / 0.2, 0, 1)) ** 1.6 - 0.04 * float(np.clip((-0.04 - x) / 0.12, 0, 1))) for x in xs]
    inn = [(x, y + 0.03 * (1 - float(np.clip((x - 0.3) / 0.1, 0, 1)))) for (x, y) in gun]
    mastm = line([(0.1, 0.62), (0.15, 0.4), (0.165, 0.37), (0.15, 0.36)], 0.014)
    cv.shape(mastm, '#7a5434', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    rag = poly(cr([(0.15, 0.38), (0.2, 0.41), (0.215, 0.47), (0.25, 0.53), (0.21, 0.52), (0.19, 0.57), (0.16, 0.5), (0.135, 0.44)], 3, True))
    cv.shape(rag, '#e2d4b4', bevel=0.01, gloss=0.15, shadow=0.25, outline=0.5, ow=0.004)
    cv.mul(rag * lines([((0.16, 0.42), (0.18, 0.54)), ((0.18, 0.41), (0.21, 0.5))], 0.003), 0.25)
    hull = poly(gun + kee[::-1])
    cv.shape(hull, vgrad('#b08050', '#6a4628', 0.5, 0.72), bevel=0.014, gloss=0.25, shadow=0.4)
    inside = poly(gun + inn[::-1])
    cv.shape(inside, '#4a3018', bevel=0.004, depth=-1, gloss=0.1, shadow=0, outline=0.45)
    cv.mul(inside * lines([((x, 0.45), (x + 0.01, 0.7)) for x in np.arange(-0.12, 0.34, 0.05)], 0.006), 0.4)
    seams, stitches = Z(), []
    for f_ in (0.3, 0.55, 0.8):
        pts = [(x, yi + (yk - yi) * f_) for ((x, yi), (_, yk)) in zip(inn, kee)]
        seams = union(seams, line(pts, 0.004))
        for (x, y) in pts[1:-1:2]:
            stitches.append(((x - 0.004, y - 0.008), (x + 0.004, y + 0.008)))
    cv.mul(hull * seams, 0.45)
    cv.over('#f0e2b8', lines(stitches, 0.004) * hull * 0.95)
    cv.shape(line([gun[-1], (0.415, 0.47), (0.43, 0.44)], 0.012), '#8a6038', bevel=0.004, gloss=0.25, shadow=0.25, outline=0.5, ow=0.004)
    cv.add('#ffffff', blur(line([(x, y + 0.006) for (x, y) in kee[:22]], 0.01), 0.004) * 0.35)
    fp = ells([(0.38 + 0.04 * k, 0.78 + 0.03 * k + (0.012 if k % 2 else 0), 0.014, 0.006) for k in range(5)])
    cv.mul(fp, 0.2)
    lit = ('#fff8e0', -0.7, -0.7, 0.4)
    # back soldier with shield
    cv.shape(ell(0.39, 0.63, 0.085), rgrad(0.37, 0.6, 0.1, '#e8c070', '#9a6a28'), bevel=0.015, gloss=0.6, shadow=0.3)
    cv.shape(ring(0.39, 0.63, 0.07, 0.07, 0.008), '#7a4a1a', bevel=0.003, gloss=0.4, shadow=0, outline=0.3)
    person(cv, 0.45, 0.96, 0.62, d=1, cloth='#ece2c6', skin=SK['olive'], arms=([(-0.1, -0.5), (-0.08, -0.38)], [(0.14, -0.52), (0.2, -0.44)]),
           legs='walk', robe='tunic', robec='#b8402c', legc=SK['olive'], shoe='#7a4a26', expr='strain', hair=None, hat='helmet', hatc='#c8963a', lit=lit)
    # front soldier with spear
    cv.shape(line([(0.875, 0.97), (0.9, 0.3)], 0.009), '#7a5434', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(poly([(0.894, 0.31), (0.905, 0.25), (0.912, 0.31)]), '#d8c8a0', bevel=0.003, gloss=0.7, shadow=0.1, outline=0.5, ow=0.003)
    person(cv, 0.75, 0.98, 0.64, d=1, cloth='#ece2c6', skin=SK['olive'], arms=([(-0.12, -0.5), (-0.19, -0.44)], [(0.12, -0.52), (0.19, -0.44)]),
           legs='walk', robe='tunic', robec='#b8402c', legc=SK['olive'], shoe='#7a4a26', expr='calm', hair=None, hat='helmet', hatc='#c8963a', lit=lit,
           look=(-0.6, 0))
    # the exhausted Indian sailor between them
    ss = SK['brown']
    sb = body(cv, (0.6, 0.535), (0.605, 0.75), 0.56, 1, arms=([(0.52, 0.545), (0.47, 0.585)], [(0.69, 0.54), (0.76, 0.585)]),
              legs=([(0.575, 0.86), (0.53, 0.955)], [(0.625, 0.87), (0.6, 0.975)]), cloth=ss, skin=ss, sleeve=0.0, sw=0.22, hw=0.18, aw=0.06, lw=0.075,
              robe=[(0.55, 0.7), (0.66, 0.7), (0.685, 0.86), (0.535, 0.865)], robec='#f6f4ee', head=(0.62, 0.48), shoe=None)
    cv.mul(sb['mask'] * lines([((0.585, 0.58), (0.62, 0.575)), ((0.583, 0.6), (0.622, 0.596)), ((0.585, 0.62), (0.62, 0.617))], 0.003), 0.25)
    hd(cv, 0.625, 0.482, 0.05, ss, d=1, expr='dazed', hair='long', hairc='#1a1410', beard='short', beardc='#1a1410', tilt=24)
    rim(cv, sb['mask'], '#fff8e0', -0.7, -0.7, 0.4, 0.006)
    return fin(cv)


# ============================================================== 7. NUMBERS TOO EASY TO FORGE
@reg
def hz_za_numerals_banned():
    cv = Canvas(7107)
    cv.fill(vgrad('#d4b88e', '#a48660', 0.0, 0.7))
    cv.img = np.clip(cv.img * (0.93 + 0.12 * noise(cv.rng, 10, 3)[..., None]), 0, 1)
    cv.shape(band(0.0, 0.05), '#5a3a22', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.4)
    # arched window with a red-roofed tower outside
    win = union(rect(0.08, 0.2, 0.28, 0.46), ell(0.18, 0.2, 0.1, 0.1))
    cv.shape(win, vgrad('#7ab4e4', '#d8ecf4', 0.1, 0.46), bevel=0.012, depth=-1, gloss=0.1, shadow=0, outline=0.5)
    cv.over('#b87a50', win * union(rect(0.12, 0.2, 0.16, 0.46), rect(0.08, 0.38, 0.28, 0.46)) * 0.9)
    cv.over('#a03a22', win * poly([(0.115, 0.2), (0.14, 0.15), (0.165, 0.2)]))
    cv.shape(ring(0.18, 0.2, 0.1, 0.1, 0.016) * band(0, 0.2), '#e8dcc0', bevel=0.005, gloss=0.2, shadow=0.2)
    cv.shape(union(rect(0.07, 0.2, 0.09, 0.47), rect(0.27, 0.2, 0.29, 0.47), rect(0.06, 0.455, 0.3, 0.475)), '#e8dcc0', bevel=0.005, gloss=0.2, shadow=0.25)
    # the guild notice nailed to the wall
    nt = poly([(0.66, 0.13), (0.86, 0.12), (0.87, 0.37), (0.67, 0.38)])
    cv.shape(nt, vgrad('#f2e6c4', '#dcc89a', 0.12, 0.38), bevel=0.008, gloss=0.15, shadow=0.4, outline=0.5)
    cv.over('#1e1410', rect(0.69, 0.15, 0.84, 0.175) * 0.75)
    scribble(cv, 0.69, 0.19, 0.84, 0.32, 6, '#2a2018', 0.0035, 0.75, cv.rng)
    cv.shape(ell(0.765, 0.345, 0.018), '#b0201e', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(poly([(0.758, 0.355), (0.75, 0.39), (0.765, 0.375), (0.78, 0.39), (0.772, 0.355)]), '#b0201e', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.4, ow=0.003)
    for (x, y) in ((0.672, 0.14), (0.855, 0.13), (0.86, 0.36), (0.68, 0.37)):
        cv.shape(ell(x, y, 0.006), '#4a4a4a', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    # the young clerk (right) and the money changer (centre)
    cs = SK['fair']
    person(cv, 0.86, 0.98, 0.62, d=-1, cloth='#3a5a8a', skin=cs, arms=([(0.02, -0.5), (0.1, -0.52)], [(0.1, -0.5), (0.13, -0.6)]), legs=None,
           expr='surprise', hair='short', hairc='#6a4020', look=(1, 0.8))
    ms = SK['olive']
    neck, hip = (0.4, 0.4), (0.42, 0.665)
    body(cv, neck, hip, 0.62, 1, arms=(None, None), legs=(None, None), cloth='#7a2228', skin=ms, head=(0.41, 0.33))
    cv.shape(ell(0.4, 0.41, 0.07, 0.022), '#6a4a30', bevel=0.008, gloss=0.2, shadow=0.15, outline=0.5, ow=0.004)
    hd(cv, 0.412, 0.33, 0.058, ms, d=1, expr='strain', hair='short', hairc='#8a8278', look=(0.6, 1), blush=0.4)
    cap(cv, 0.412, 0.33, 0.058, 'chaperon', '#a82a24', 1)
    # table with green cloth
    top = poly([(0.0, 0.64), (1.0, 0.64), (1.06, 0.82), (-0.06, 0.82)])
    cv.shape(top, vgrad('#24684a', '#174a34', 0.64, 0.82), bevel=0.01, gloss=0.15, shadow=0.4, outline=0.5)
    cv.shape(band(0.81, 1.2), vgrad('#1a5238', '#0e2c1e', 0.81, 1.0), bevel=0.01, gloss=0.15, shadow=0.3, outline=0.5)
    cv.mul(band(0.82, 1.2) * np.clip(np.sin(XN * 2 * math.pi / 0.11) * 0.5 + 0.4, 0, 1), 0.3)
    cv.over('#c8a040', band(0.81, 0.82) * 0.8)
    # the heavy ledger
    cv.shape(poly([(0.31, 0.7), (0.73, 0.69), (0.76, 0.84), (0.29, 0.855)]), '#5a2e1a', bevel=0.008, gloss=0.25, shadow=0.45)
    lpg = poly([(0.34, 0.68), (0.525, 0.665), (0.525, 0.8), (0.32, 0.82)])
    rpg = poly([(0.525, 0.665), (0.71, 0.675), (0.73, 0.815), (0.525, 0.8)])
    for m in (lpg, rpg):
        cv.shape(m, vgrad('#f6ecd0', '#dccaa0', 0.66, 0.82), bevel=0.012, gloss=0.2, shadow=0.15, outline=0.5)
    cv.mul(union(lpg, rpg) * (1 - np.clip(np.abs(XN - 0.525) / 0.03, 0, 1)), 0.25)
    col_ = []
    for k in range(7):
        y = 0.69 + k * 0.016
        for x0 in (0.355, 0.44):
            col_.append(((x0 + 0.01 * (k % 3 == 0), y), (x0 + 0.05, y)))
    cv.over('#3a2a1a', lines(col_, 0.0035) * lpg * 0.85)
    rc = [((0.62 - 0.006 * (k % 2), 0.69 + k * 0.016), (0.68, 0.69 + k * 0.016)) for k in range(7)]
    cv.over('#3a2a1a', lines(rc, 0.0035) * rpg * 0.85)
    cv.over('#3a2a1a', lines([((0.55, 0.69 + k * 0.016), (0.6, 0.69 + k * 0.016)) for k in range(7)], 0.0035) * rpg * 0.85)
    strike = union(line([(0.605, 0.685), (0.695, 0.79)], 0.008), line([(0.695, 0.685), (0.61, 0.795)], 0.008),
                   line([(0.6, 0.72), (0.7, 0.705), (0.61, 0.745), (0.7, 0.735), (0.61, 0.77)], 0.005))
    cv.over('#141010', strike * rpg * 0.95)
    cv.over('#141010', ell(0.66, 0.8, 0.012, 0.006) * 0.8)
    # coins and a money scale
    coins(cv, [(0.8, 0.76, 5), (0.86, 0.79, 3), (0.76, 0.8, 1), (0.9, 0.73, 4), (0.22, 0.79, 2), (0.15, 0.76, 1)], 0.022)
    # the money changer's arms over the ledger, quill striking out the column
    sb_, sf_ = shoulders(neck, hip, 0.62, 1)
    arm_draw(cv, [sb_, (0.31, 0.57), (0.37, 0.72)], 0.62, ms, '#7a2228', sleeve=0.7)
    arm_draw(cv, [sf_, (0.54, 0.56), (0.655, 0.7)], 0.62, ms, '#7a2228', sleeve=0.7)
    quill = poly(cr([(0.655, 0.725), (0.66, 0.6), (0.69, 0.5), (0.7, 0.52), (0.675, 0.62), (0.662, 0.725)], 4, True))
    cv.shape(quill, '#f2eee6', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.mul(quill * line([(0.66, 0.72), (0.695, 0.51)], 0.002), 0.4)
    hand(cv, 0.655, 0.7, 0.02, ms)
    motion(cv, [[(0.72, 0.7), (0.75, 0.68)], [(0.72, 0.74), (0.755, 0.735)]], '#ffffff', 0.004, 0.8)
    return fin(cv)


# ============================================================== 8. THE COFFEEHOUSE PROCLAMATION
def coffee_pot(cv, x, base, h, col='#b8823e'):
    w = h * 0.45
    handle = line(arcpts(x - w * 0.4, base - h * 0.48, w * 0.32, h * 0.26, 95, 265, 10), w * 0.12)
    spout = line([(x + w * 0.4, base - h * 0.18), (x + w * 0.78, base - h * 0.55), (x + w * 0.98, base - h * 0.64)], w * 0.13)
    bm = poly([(x - w * 0.5, base), (x + w * 0.5, base), (x + w * 0.3, base - h * 0.8), (x - w * 0.3, base - h * 0.8)])
    lid = union(poly([(x - w * 0.34, base - h * 0.79), (x + w * 0.34, base - h * 0.79), (x, base - h * 0.98)]), ell(x, base - h, w * 0.08))
    for m in (handle, spout, bm, lid):
        cv.shape(m, hgrad(lighten(col, 0.25), darken(col, 0.35), x - w * 0.5, x + w * 0.5), bevel=w * 0.15, gloss=0.6, shadow=0.25, outline=0.5, ow=0.004)
    cv.over(darken(col, 0.4), bm * union(band(base - h * 0.12, base - h * 0.09), band(base - h * 0.62, base - h * 0.59)) * 0.7)
    return bm


@reg
def hz_za_coffeehouse_ban():
    cv = Canvas(7108)
    cv.fill(vgrad('#4e3220', '#22140a', 0.0, 1.0))
    pl = [((x, 0.08), (x, 0.66)) for x in np.arange(XMIN, XMAX, 0.16)] + [((XMIN, 0.37), (XMAX, 0.37)), ((XMIN, 0.08), (XMAX, 0.08))]
    cv.mul(lines(pl, 0.005), 0.45)
    cv.add('#c08a58', shift(lines(pl, 0.003), 0.005, 0.005) * 0.12)
    cv.shape(band(0.0, 0.06), '#24160c', bevel=0.008, gloss=0.2, shadow=0.5, outline=0.5)
    cv.shape(rect(0.55, 0.255, XMAX + 0.1, 0.275), '#5a3a22', bevel=0.004, gloss=0.2, shadow=0.4, outline=0.5)
    for x in np.arange(0.6, 1.0, 0.055):
        bw = union(ell(x, 0.24, 0.02, 0.008), poly([(x - 0.02, 0.24), (x + 0.02, 0.24), (x + 0.012, 0.256), (x - 0.012, 0.256)]))
        cv.shape(bw, '#efe8da', bevel=0.004, gloss=0.5, shadow=0.25, outline=0.5, ow=0.003)
        cv.over('#3a5a9a', bw * band(0.245, 0.249) * 0.8)
    # open door onto the street
    door = rect(0.04, 0.15, 0.27, 0.87)
    cv.over(vgrad('#cdd6da', '#a2acb0', 0.15, 0.87), door)
    cv.over('#a8988a', door * poly([(0.04, 0.32), (0.155, 0.22), (0.27, 0.32), (0.27, 0.72), (0.04, 0.72)]))
    cv.over('#5a5048', door * rects([(0.08, 0.38, 0.12, 0.46), (0.18, 0.38, 0.22, 0.46), (0.08, 0.53, 0.12, 0.61), (0.18, 0.53, 0.22, 0.61)]) * 0.8)
    cv.over('#8a847a', door * band(0.72, 0.9))
    cv.shape(sub(rect(0.02, 0.12, 0.29, 0.9), door), '#3a2414', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.5)
    # the town crier reading the proclamation
    cb = person(cv, 0.155, 0.9, 0.62, d=1, cloth='#a82a26', skin=SK['fair'], arms=([(0.02, -0.56), (0.14, -0.62)], [(0.16, -0.54), (0.27, -0.61)]),
                legs='stand', robe='coat', legc='#3a3a40', shoe='#1e1a16', coll='bands', expr='shout', hair='long', hairc='#6a4a2a',
                hat='broad', hatc='#2a2420', look=(0.6, 0.6))
    sh_ = poly([(0.238, 0.37), (0.345, 0.365), (0.348, 0.555), (0.24, 0.56)])
    cv.shape(sh_, '#f6f2e4', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.5)
    cv.shape(ell(0.293, 0.4, 0.016), '#2a2420', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    cv.over('#2a2420', rect(0.255, 0.425, 0.33, 0.437) * 0.85)
    scribble(cv, 0.255, 0.45, 0.335, 0.545, 6, '#3a3028', 0.003, 0.75, cv.rng)
    for (x, y) in ((0.243, 0.52), (0.342, 0.53)):
        hand(cv, x, y, 0.017, SK['fair'])
    # three bewigged customers behind the long table
    s = 0.56
    A = person(cv, 0.5, 0.44 + 0.68 * s, s, d=-1, cloth='#3a4a6a', skin=SK['pale'], arms=([(0.1, -0.5), (0.22, -0.58)], [(0.12, -0.48), (0.26, -0.55)]),
               legs=None, coll='bands', wig='#6a4426', expr='laugh', hair=None, blush=0.4)
    ns = rot(rect(0.33, 0.42, 0.43, 0.55), -8, 0.38, 0.48)
    cv.shape(ns, '#efe8d6', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.5)
    scribble(cv, 0.345, 0.44, 0.415, 0.53, 5, '#4a4038', 0.003, 0.6, cv.rng)
    hand(cv, 0.375, 0.5, 0.016, SK['pale'])
    hand(cv, 0.355, 0.515, 0.016, SK['pale'])
    B = person(cv, 0.68, 0.41 + 0.68 * s, s, d=-1, cloth='#6a2a2a', skin=SK['fair'], arms=([(-0.06, -0.5), (0.05, -0.38)], [(0.16, -0.78), (0.14, -0.98)]),
               legs=None, coll='bands', wig='#241a14', expr='shout', hair=None, blush=0.5)
    motion(cv, [[(0.57, 0.2), (0.56, 0.17)], [(0.61, 0.19), (0.615, 0.16)]], '#f0d8b0', 0.004, 0.7)
    Cc = person(cv, 0.87, 0.42 + 0.68 * s, s, d=-1, cloth='#4a5a3a', skin=SK['fair'], arms='down', legs=None, coll='bands', wig='#dcd4c4',
                expr='grin', hair=None)
    hx, hy = Cc['head']
    pipe = line([(hx - 0.045, hy + 0.03), (0.76, 0.6)], 0.006)
    cv.shape(pipe, '#f2eee6', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(ell(0.758, 0.598, 0.01, 0.012), '#f2eee6', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.5, ow=0.003)
    steam(cv, 0.758, 0.585, 0.2, n=2, w=0.01, a=0.35, spread=0.02, col='#d8d0c8')
    # the long table
    top = poly([(0.37, 0.64), (XMAX + 0.1, 0.62), (XMAX + 0.1, 0.71), (0.35, 0.74)])
    cv.shape(top, vgrad('#7a5232', '#5a3a20', 0.62, 0.74), bevel=0.01, gloss=0.25, shadow=0.45)
    cv.shape(poly([(0.35, 0.74), (XMAX + 0.1, 0.71), (XMAX + 0.1, 0.8), (0.35, 0.82)]), '#3a2414', bevel=0.008, gloss=0.2, shadow=0.2)
    for x in (0.4, 0.95):
        cv.shape(rect(x - 0.015, 0.8, x + 0.015, 1.02), '#3a2414', bevel=0.005, gloss=0.2, shadow=0.3)
    for (x, y) in ((0.47, 0.67), (0.64, 0.665), (0.9, 0.655)):
        cv.shape(union(ell(x, y, 0.022, 0.008), poly([(x - 0.022, y), (x + 0.022, y), (x + 0.014, y + 0.02), (x - 0.014, y + 0.02)])), '#efe8da',
                 bevel=0.004, gloss=0.5, shadow=0.3, outline=0.5, ow=0.003)
        cv.over('#2a160c', ell(x, y, 0.017, 0.005) * 0.9)
    cv.shape(line([(0.7, 0.69), (0.82, 0.67)], 0.005), '#f2eee6', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    candle(cv, 0.565, 0.67, 0.09, 0.014)
    candle(cv, 0.79, 0.66, 0.08, 0.013)
    cv.add('#ffb860', union(rmask(0.565, 0.55, 0.35), rmask(0.79, 0.55, 0.3)) ** 2 * 0.35)
    # the serving boy with the tall coffee pot
    sb = person(cv, 0.37, 0.99, 0.44, d=1, face=-1, cloth='#6a5a3a', skin=SK['fair'], arms=([(0.04, -0.52), (0.14, -0.56)], [(0.14, -0.5), (0.2, -0.6)]),
                legs='stand', robe='coat', robec='#ece6d6', legc='#4a4038', shoe='#1e1a16', expr='surprise', hair='short', hairc='#8a5a2a', look=(1, 0))
    coffee_pot(cv, 0.47, 0.765, 0.17)
    hand(cv, 0.458, 0.725, 0.013, SK['fair'])
    steam(cv, 0.5, 0.6, 0.08, n=2, w=0.008, a=0.4, spread=0.015, col='#e8e0d8')
    return fin(cv)


# ============================================================== 9. BRIGGS MEETS NAPIER
def hourglass(cv, x, base, h, col='#7a5432'):
    w = h * 0.5
    glass = union(poly(cr([(x - w * 0.42, base - h * 0.1), (x + w * 0.42, base - h * 0.1), (x + w * 0.06, base - h * 0.5), (x + w * 0.42, base - h * 0.9),
                           (x - w * 0.42, base - h * 0.9), (x - w * 0.06, base - h * 0.5)], 3, True)))
    cv.shape(glass, '#c8d8e0', bevel=w * 0.15, gloss=0.6, shadow=0.15, outline=0.45, ow=0.003)
    sand = union(poly([(x - w * 0.36, base - h * 0.11), (x + w * 0.36, base - h * 0.11), (x, base - h * 0.32)]) * 0 + poly([(x - w * 0.38, base - h * 0.11), (x + w * 0.38, base - h * 0.11), (x + w * 0.2, base - h * 0.25), (x - w * 0.2, base - h * 0.25)]),
                 poly([(x - w * 0.3, base - h * 0.8), (x + w * 0.3, base - h * 0.8), (x, base - h * 0.55)]))
    cv.shape(sand * glass, '#e0b058', bevel=0.002, gloss=0.3, shadow=0, outline=0.2, ow=0.002)
    cv.over('#e0b058', line([(x, base - h * 0.55), (x, base - h * 0.25)], 0.002))
    for y in (base - h * 0.06, base - h * 0.94):
        cv.shape(rect(x - w * 0.55, y - h * 0.05, x + w * 0.55, y + h * 0.05), col, bevel=0.003, gloss=0.3, shadow=0.25, outline=0.5, ow=0.003)
    cv.shape(lines([((x - w * 0.48, base - h * 0.06), (x - w * 0.48, base - h * 0.94)), ((x + w * 0.48, base - h * 0.06), (x + w * 0.48, base - h * 0.94))], 0.006), col,
             bevel=0.002, gloss=0.3, shadow=0.1, outline=0.5, ow=0.003)


@reg
def hz_za_briggs_napier():
    cv = Canvas(7109)
    cv.fill(vgrad('#64646a', '#3a3a40', 0.0, 0.85))
    rows = np.arange(0.0, 0.86, 0.075)
    bl = [((XMIN, y), (XMAX, y)) for y in rows]
    for i, y in enumerate(rows[:-1]):
        bl += [((x + 0.07 * (i % 2), y), (x + 0.07 * (i % 2), y + 0.075)) for x in np.arange(XMIN, XMAX, 0.14)]
    cv.mul(lines(bl, 0.004), 0.35)
    cv.add('#9a9aa0', shift(lines(bl, 0.002), 0.004, 0.004) * 0.15)
    cv.img = np.clip(cv.img * (0.92 + 0.14 * noise(cv.rng, 16, 3)[..., None]), 0, 1)
    # deep narrow window
    emb = union(rect(0.4, 0.14, 0.6, 0.48), ell(0.5, 0.14, 0.1, 0.08))
    cv.shape(emb, '#2e2e34', bevel=0.02, depth=-1, gloss=0.1, shadow=0, outline=0.5)
    gl = union(rect(0.44, 0.17, 0.56, 0.45), ell(0.5, 0.17, 0.06, 0.05))
    cv.over(vgrad('#8a9ab4', '#4a5468', 0.12, 0.45), gl)
    lat = lines([((0.44 + k * 0.03, 0.12), (0.56 + k * 0.03 - 0.12, 0.45 + 0.0)) for k in range(-4, 9)] + [((0.56 - k * 0.03, 0.12), (0.44 - k * 0.03 + 0.12, 0.45)) for k in range(-4, 9)], 0.003)
    cv.over('#2a2a30', lat * gl * 0.8)
    cv.over(vgrad('#4e4c4a', '#2e2c2a', 0.85, 1.0), band(0.85, 1.2))
    # the table between them: red cloth, small book of tables, candle, hourglass
    cv.shape(union(ell(0.5, 0.7, 0.14, 0.03), poly([(0.36, 0.7), (0.64, 0.7), (0.67, 0.92), (0.33, 0.92)])), vgrad('#8a2a2a', '#4a1414', 0.68, 0.92),
             bevel=0.015, gloss=0.2, shadow=0.4)
    cv.mul(poly([(0.36, 0.71), (0.64, 0.71), (0.67, 0.92), (0.33, 0.92)]) * np.clip(np.sin(XN * 2 * math.pi / 0.06) * 0.6, 0, 1), 0.25)
    lp = poly([(0.43, 0.68), (0.5, 0.672), (0.5, 0.7), (0.425, 0.705)])
    rp_ = poly([(0.5, 0.672), (0.575, 0.68), (0.58, 0.705), (0.5, 0.7)])
    cv.shape(poly([(0.42, 0.685), (0.585, 0.685), (0.59, 0.712), (0.415, 0.712)]), '#2a1a12', bevel=0.003, gloss=0.3, shadow=0.35, outline=0.5, ow=0.003)
    for m in (lp, rp_):
        cv.shape(m, '#f4ecd6', bevel=0.004, gloss=0.2, shadow=0.1, outline=0.5, ow=0.003)
    cv.over('#3a3028', lines([((x0, 0.68 + k * 0.0055), (x0 + 0.03, 0.68 + k * 0.0055)) for k in range(4) for x0 in (0.437, 0.47, 0.508, 0.54)], 0.0022) * union(lp, rp_) * 0.7)
    hourglass(cv, 0.4, 0.705, 0.07)
    candle(cv, 0.6, 0.705, 0.1, 0.014)
    cv.add('#ffc070', rmask(0.6, 0.55, 0.55) ** 2 * 0.45)
    # Napier (left) and Briggs (right) in silent amazement
    lit = ('#ffcf88', 1.0, -0.2, 0.5)
    person(cv, 0.24, 1.03, 0.8, d=1, cloth='#1e1e24', skin=SK['pale'], arms=([(-0.08, -0.5), (0.04, -0.45)], [(0.18, -0.52), (0.24, -0.62)]),
           legs='stand', robe='coat', legc='#1e1e24', shoe='#141010', coll='ruff', expr='awe', hair='short', hairc='#4a3020', beard='long',
           beardc='#5a4030', hat='skull', hatc='#141418', look=(1, 0), lit=lit)
    lit2 = ('#ffcf88', -1.0, -0.2, 0.5)
    cloak_b = Lp(0.76, 1.03, 0.78, -1, [(-0.1, -0.68), (0.04, -0.69), (0.08, -0.5), (0.0, -0.1), (-0.12, -0.04), (-0.24, -0.08), (-0.2, -0.42)])
    cv.shape(poly(cr(cloak_b, 4, True)), '#4e3e2c', bevel=0.02, gloss=0.15, shadow=0.35, outline=0.5)
    bb = person(cv, 0.76, 1.03, 0.78, d=-1, cloth='#1e1e24', skin=SK['fair'], arms=([(-0.06, -0.5), (0.04, -0.47)], [(0.12, -0.52), (0.07, -0.58)]),
                legs='stand', robe='coat', legc='#1e1e24', shoe='#141010', coll='ruff', expr='stare', hair='short', hairc='#8a8070',
                beard='short', beardc='#9a9080', look=(1, 0), lit=lit2)
    drape = poly(cr(Lp(0.76, 1.03, 0.78, -1, [(-0.12, -0.66), (0.0, -0.69), (-0.03, -0.42), (-0.08, -0.12), (-0.2, -0.1), (-0.17, -0.45)]), 4, True))
    cv.shape(drape, '#5a4834', bevel=0.02, gloss=0.2, shadow=0.25, outline=0.5)
    cv.mul(drape * lines([(p, (p[0] + 0.02, p[1] + 0.3)) for p in Lp(0.76, 1.03, 0.78, -1, [(-0.06, -0.62), (-0.12, -0.6)])], 0.004), 0.3)
    rim(cv, drape, '#ffcf88', -1.0, -0.2, 0.4, 0.006)
    return fin(cv)


# ============================================================== 10. THE KINGDOM THAT SHRANK
FRANCE = [(0.55, 0.0), (0.5, 0.03), (0.45, 0.1), (0.37, 0.16), (0.3, 0.15), (0.27, 0.11), (0.25, 0.13), (0.26, 0.22), (0.24, 0.24), (0.18, 0.22),
          (0.1, 0.24), (0.03, 0.27), (0.06, 0.31), (0.12, 0.34), (0.19, 0.37), (0.22, 0.41), (0.24, 0.47), (0.27, 0.51), (0.26, 0.58), (0.28, 0.66),
          (0.29, 0.76), (0.27, 0.84), (0.33, 0.86), (0.41, 0.9), (0.5, 0.92), (0.57, 0.93), (0.58, 0.88), (0.62, 0.82), (0.68, 0.83), (0.73, 0.85),
          (0.78, 0.86), (0.84, 0.82), (0.89, 0.78), (0.86, 0.7), (0.87, 0.62), (0.83, 0.55), (0.84, 0.5), (0.87, 0.42), (0.89, 0.3), (0.9, 0.22),
          (0.82, 0.17), (0.75, 0.14), (0.68, 0.09), (0.6, 0.04)]


def france_new():
    out = []
    for i, (u, v) in enumerate(FRANCE):
        if 1 <= i <= 31:
            du = 0.12 * float(np.clip((0.5 - u) / 0.45, 0, 1))
            dv = -0.05 * float(np.clip((v - 0.78) / 0.1, 0, 1)) * (1 if u > 0.55 else 0.4)
            out.append((u + du, v + dv))
        else:
            out.append((u, v))
    return out


def mp(u, v):
    sc = 0.52 * (0.86 + 0.26 * v)
    return (0.5 + (u - 0.52) * sc, 0.6 + v * 0.37)


@reg
def hz_za_shrunken_kingdom():
    cv = Canvas(7110)
    cv.fill(vgrad('#2a4696', '#14224e', 0.0, 0.6))
    cv.mul(band(-1, 0.6) * np.clip(np.sin(XN * 2 * math.pi / 0.09) * 0.5 + 0.2, 0, 1), 0.35)
    dots = ells([(x + 0.045 * (j % 2), 0.12 + j * 0.08, 0.006, 0.006) for j in range(6) for x in np.arange(XMIN, XMAX, 0.09)])
    cv.over('#d8b048', dots * 0.45)
    fr = union(band(0.0, 0.05), ells([(x, 0.05, 0.022, 0.018) for x in np.arange(XMIN, XMAX, 0.044)]))
    cv.shape(fr, '#d8a838', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.5)
    # the king (left), arms folded, and the two astronomers
    kb = person(cv, 0.19, 0.35 + 0.68 * 0.62, 0.62, d=1, cloth='#2c3c9c', skin=SK['pale'], arms='fold', legs=None, coll='jabot', wig='#4a2c18',
                expr='annoyed', hair=None, look=(1, 0.5), blush=0.35)
    cv.over('#e8c048', kb['mask'] * union(line([(0.205, 0.38), (0.21, 0.56)], 0.006), ells([(0.215, 0.5 + k * 0.03, 0.005, 0.005) for k in range(3)])) * 0.9)
    cv.over('#e8c048', kb['mask'] * line([(0.13, 0.4), (0.26, 0.55)], 0.012) * 0.7)
    s1 = 0.56
    n1, h1 = (0.43, 0.39), (0.43, 0.39 + 0.32 * s1)
    body(cv, n1, h1, s1, -1, arms=(None, None), legs=(None, None), cloth='#26242c', skin=SK['fair'], head=(0.425, 0.33))
    collar(cv, n1, s1, -1, 'bands')
    hd(cv, 0.424, 0.336, 0.053, SK['fair'], d=-1, expr='calm', hair='long', hairc='#5a4636', look=(0.2, 1))
    s2 = 0.58
    b2 = person(cv, 0.83, 0.34 + 0.68 * s2, s2, d=-1, cloth='#5a4030', skin=SK['fair'], arms=([(0.06, -0.5), (0.24, -0.63)], [(0.14, -0.6), (0.26, -0.78)]),
                legs=None, coll='bands', expr='hope', hair='long', hairc='#8a8076', look=(1, 0))
    # the brass quadrant
    qx, qy, qr = 0.74, 0.27, 0.13
    qm = pie(qx, qy, qr, 90, 180)
    cv.shape(sub(qm, pie(qx, qy, qr * 0.72, 90, 180)), '#d8a838', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.55, ow=0.004)
    cv.shape(union(line([(qx, qy), (qx, qy + qr)], 0.008), line([(qx, qy), (qx - qr, qy)], 0.008), line([(qx, qy), (qx - qr * 0.72, qy + qr * 0.72)], 0.006)),
             '#c89428', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    tk = lines([((qx + qr * 0.8 * math.cos(math.radians(a)), qy + qr * 0.8 * math.sin(math.radians(a))),
                 (qx + qr * 0.95 * math.cos(math.radians(a)), qy + qr * 0.95 * math.sin(math.radians(a)))) for a in np.arange(92, 180, 6)], 0.002)
    cv.over('#5a3a10', tk * 0.85)
    cv.shape(line([(qx, qy - 0.005), (qx - qr * 1.05, qy - 0.005)], 0.01), '#b88a30', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    cv.over('#2a2a2a', line([(qx, qy), (qx - 0.035, qy + 0.11)], 0.002))
    cv.shape(ell(qx - 0.036, qy + 0.115, 0.007), '#4a4a4a', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.5, ow=0.003)
    hand(cv, 0.69, 0.37, 0.016, SK['fair'])
    hand(cv, 0.68, 0.28, 0.016, SK['fair'])
    # table and the map
    cv.shape(band(0.52, 1.2), vgrad('#5a3820', '#2a180c', 0.52, 1.0), bevel=0.01, gloss=0.2, shadow=0.5, outline=0.5)
    mapm = poly([(0.06, 0.565), (0.94, 0.56), (1.03, 1.03), (-0.03, 1.03)])
    cv.shape(mapm, rgrad(0.5, 0.75, 0.6, '#f2e2b4', '#c8aa70'), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.5)
    cv.img = np.clip(cv.img * (1 + (noise(cv.rng, 18, 3) - 0.5)[..., None] * 0.15 * mapm[..., None]), 0, 1)
    rh = lines([((0.16, 0.66), (0.16 + 0.6 * math.cos(a), 0.66 + 0.6 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.0018)
    cv.over('#8a6a3a', rh * mapm * 0.35)
    old = [mp(u, v) for (u, v) in FRANCE]
    new = [mp(u, v) for (u, v) in france_new()]
    om, nm = poly(old), poly(new)
    cv.over('#e0c890', om * 0.35)
    lost = np.clip(om - nm, 0, 1)
    cv.over('#a0402a', lost * (np.sin((XN + YN) * 2 * math.pi / 0.014) > 0.1) * 0.6)
    cv.over('#8a5a30', line(old + [old[0]], 0.008) * 0.9)
    cv.over('#d8c48a', nm * 0.3)
    cv.over('#141010', line(new + [new[0]], 0.009) * 0.95)
    mk = Z()
    for (u, v) in ((0.82, 0.66), (0.8, 0.73), (0.85, 0.58), (0.38, 0.86), (0.46, 0.88), (0.54, 0.885)):
        x, y = mp(u, v)
        mk = union(mk, line([(x - 0.012, y + 0.008), (x, y - 0.008), (x + 0.012, y + 0.008)], 0.003))
    cv.over('#5a3a20', mk * 0.85)
    px, py = mp(0.48, 0.24)
    cv.shape(ell(px, py, 0.009), '#a8201c', bevel=0.003, gloss=0.5, shadow=0.15, outline=0.5, ow=0.003)
    cv.shape(star(0.16, 0.66, 0.045, 8, 0.32), '#d8a838', bevel=0.005, gloss=0.5, shadow=0.25, outline=0.5, ow=0.003)
    cv.shape(star(0.16, 0.66, 0.025, 4, 0.35, rot=0.0), '#2a2a3a', bevel=0.003, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
    # the astronomer's arm and dividers on the Breton coast
    sb_, sf_ = shoulders(n1, h1, s1, -1)
    arm_draw(cv, [sf_, (0.35, 0.52), (0.305, 0.61)], s1, SK['fair'], '#26242c', sleeve=0.7)
    ox_, oy_ = mp(*FRANCE[11])
    nx_, ny_ = mp(*france_new()[11])
    dv = union(line([(0.298, 0.615), (ox_, oy_)], 0.006), line([(0.298, 0.615), (nx_, ny_)], 0.006))
    cv.shape(dv, '#d8a838', bevel=0.002, gloss=0.7, shadow=0.3, outline=0.55, ow=0.003)
    cv.shape(ell(0.298, 0.612, 0.008), '#b88a28', bevel=0.003, gloss=0.6, shadow=0.1, outline=0.5, ow=0.003)
    hand(cv, 0.302, 0.608, 0.016, SK['fair'])
    return fin(cv)


# ============================================================== 11. THE LAMP IN THE CATHEDRAL
@reg
def hz_za_cathedral_lamp():
    cv = Canvas(7111)
    cv.fill(vgrad('#2a2420', '#120e0c'))
    stp = blur((np.sin(YN * 2 * math.pi / 0.05) > 0).astype(np.float32), 0.001)
    wall = band(0.1, 0.64)
    cv.over('#d2cab8', wall * stp * 0.85)
    cv.over('#20262a', wall * (1 - stp) * 0.9)
    cv.over('#6a4a18', band(0.0, 0.1))
    gt = np.clip((noise(cv.rng, 120, 1) - 0.55) * 5, 0, 1) * band(0.0, 0.1)
    cv.add('#ffd870', gt * 0.7)
    cv.shape(band(0.095, 0.115), '#d8d0c0', bevel=0.004, gloss=0.2, shadow=0.4, outline=0.4)
    arches = [0.2, 0.5, 0.8] + ([-0.1, 1.1] if WIDE else [])
    cols = [0.05, 0.35, 0.65, 0.95] + ([-0.25, 1.25] if WIDE else [])
    op = union(*[union(ell(cx, 0.45, 0.118, 0.118), rect(cx - 0.118, 0.45, cx + 0.118, 0.86)) for cx in arches])
    cv.over(vgrad('#1c1614', '#0a0807', 0.32, 0.86), op)
    for cx in arches:
        wm = union(rect(cx - 0.03, 0.5, cx + 0.03, 0.62), ell(cx, 0.5, 0.03, 0.03))
        cv.add('#4a5a7a', wm * 0.35)
        ang = np.arctan2(YN - 0.45, XN - cx)
        seg = (np.floor(ang / (math.pi / 11)) % 2).astype(np.float32)
        rg = np.clip(ell(cx, 0.45, 0.155, 0.155) - ell(cx, 0.45, 0.118, 0.118), 0, 1) * band(-1, 0.452)
        cv.shape(rg, '#2a2c2c', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.45)
        cv.over('#e2dccc', rg * blur(seg, 0.001) * 0.92)
    cv.over(vgrad('#3a3430', '#1a1614', 0.86, 1.0), band(0.86, 1.2))
    chk = ((np.floor(XN / 0.08 + YN * 3) + np.floor(YN / 0.04)) % 2).astype(np.float32)
    cv.over('#5a544c', band(0.86, 1.2) * chk * 0.3)
    for x in cols:
        cv.shape(rect(x - 0.024, 0.45, x + 0.024, 0.87), hgrad('#8a847c', '#4a4640', x - 0.024, x + 0.024), bevel=0.01, gloss=0.3, shadow=0.4)
        cv.shape(rect(x - 0.04, 0.42, x + 0.04, 0.455), '#d8d0c0', bevel=0.005, gloss=0.2, shadow=0.3)
        cv.shape(rect(x - 0.036, 0.86, x + 0.036, 0.885), '#c8c0b0', bevel=0.004, gloss=0.2, shadow=0.3)
    cv.img *= 0.62
    # swing: ghost on the far side, dashed arc, chain and lamp
    px_, py_, L = 0.5, -0.06, 0.55
    th = 15.0
    lx, ly = px_ + L * math.sin(math.radians(th)), py_ + L * math.cos(math.radians(th))
    cv.add('#ffb050', rmask(lx, ly + 0.06, 0.75) ** 2 * 0.75)
    ap = arcpts(px_, py_, L + 0.07, L + 0.07, 90 - 22, 90 + 22, 24)
    cv.add('#ffd890', lines([(ap[i], ap[i + 1]) for i in range(0, 24, 2)], 0.003) * 0.4)

    def lamp(cx, cy, a, alpha=1.0, k=1.4):
        R_ = lambda m: rot(m, a, cx, cy)
        rings = union(ell(cx, cy + 0.045 * k, 0.065 * k, 0.014 * k), ring(cx, cy + 0.045 * k, 0.065 * k, 0.014 * k, 0.006))
        bowl = union(pie(cx, cy + 0.045 * k, 0.065 * k, 0, 180) * band(cy + 0.045 * k, 2), drop_m(cx, cy + 0.115 * k, 0.012 * k, 90))
        ch = lines([((cx, cy), (cx + o * k, cy + 0.045 * k)) for o in (-0.055, 0.0, 0.055)], 0.003)
        if alpha < 1:
            cv.add('#ffcf80', R_(union(rings, bowl, ch)) * alpha)
            return
        cv.over('#3a2a14', R_(ch) * 0.9)
        cv.shape(R_(bowl), rgrad(cx - 0.03 * k, cy + 0.06 * k, 0.09 * k, '#f0c870', '#6a4418'), bevel=0.014, gloss=0.6, shadow=0.3, outline=0.55, ow=0.004)
        cv.over('#4a2e10', R_(band(cy + 0.075 * k, cy + 0.082 * k) * bowl) * 0.7)
        cv.shape(R_(rings), '#d8a64e', bevel=0.005, gloss=0.6, shadow=0.1, outline=0.5, ow=0.004)
        for o in (-0.045, -0.015, 0.015, 0.045):
            fx, fy = rp((cx + o * k, cy + 0.04 * k), (cx, cy), -a)
            flamelet(cv, fx, fy, 0.02, 0.6)

    gx, gy = px_ - L * math.sin(math.radians(th)), py_ + L * math.cos(math.radians(th))
    lamp(gx, gy, -th, 0.12)
    links = []
    for t in np.linspace(0.12, 1.0, 26):
        x, y = px_ + (lx - px_) * t, py_ + (ly - py_) * t
        links.append((x, y))
    cm = union(*[ellp(x, y, 0.006, 0.0105, -th + (90 if i % 2 else 0)) for i, (x, y) in enumerate(links)])
    cv.shape(cm, '#8a6a3a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5, ow=0.003)
    lamp(lx, ly, th)
    motion(cv, [arcpts(px_, py_, L + 0.1, L + 0.1, 90 - 30, 90 - 22, 6), arcpts(px_, py_, L + 0.035, L + 0.035, 90 - 31, 90 - 24, 6)], '#ffe0a0', 0.004, 0.7)
    # the young man counting his pulse
    lit = ('#ffc070', 1.0, -0.5, 0.65)
    sk = SK['fair']
    gb = person(cv, 0.23, 1.05, 0.74, d=1, cloth='#24202c', skin=sk, arms=([(0.0, -0.5), (0.14, -0.53)], [(0.18, -0.48), (0.12, -0.555)]),
                legs=None, robe='long', robec='#1c1a24', coll='bands', expr='wonder', hair='short', hairc='#6a3a1a', look=(0.8, -1), tilt=-12, lit=lit,
                sleeve=0.85)
    wx, wy = 0.23 + 0.14 * 0.74, 1.05 - 0.53 * 0.74
    fm = union(line([(wx + 0.035, wy - 0.012), (wx + 0.0, wy - 0.006)], 0.008), line([(wx + 0.035, wy - 0.0), (wx + 0.003, wy + 0.004)], 0.008))
    cv.shape(fm, sk, bevel=0.003, gloss=0.3, shadow=0.15, outline=0.55, ow=0.003)
    rim(cv, fm, '#ffc070', 1.0, -0.5, 0.5, 0.004)
    return fin(cv, vig=0.45)


# ============================================================== 12. CAPE BOJADOR
def rose_sprig(cv, x0, y0, x1, y1):
    st = line(bez((x0, y0), ((x0 + x1) / 2 + 0.02, (y0 + y1) / 2), (x1, y1)), 0.005)
    cv.shape(st, '#4a7a2a', bevel=0.002, gloss=0.3, shadow=0.15, outline=0.5, ow=0.003)
    lv = union(*[ellp(x0 + (x1 - x0) * t + o, y0 + (y1 - y0) * t, 0.012, 0.006, a) for (t, o, a) in ((0.35, 0.012, -30), (0.55, -0.012, 30), (0.75, 0.01, -40))])
    cv.shape(lv, '#4e9a34', bevel=0.003, gloss=0.4, shadow=0.15, outline=0.5, ow=0.003)
    for (t, o, r) in ((1.0, 0.0, 0.017), (0.82, 0.024, 0.014), (0.86, -0.022, 0.014), (0.66, 0.02, 0.012), (0.7, -0.02, 0.012)):
        fx, fy = x0 + (x1 - x0) * t + o, y0 + (y1 - y0) * t
        pet = union(*[ell(fx + r * 0.55 * math.cos(a), fy + r * 0.55 * math.sin(a), r * 0.5) for a in np.linspace(0, 2 * math.pi, 5, endpoint=False) + 0.3])
        cv.shape(pet, '#ff78a8', bevel=r * 0.3, gloss=0.4, shadow=0.15, outline=0.5, ow=0.003)
        cv.shape(ell(fx, fy, r * 0.28), '#ffd840', bevel=0.002, gloss=0.5, shadow=0, outline=0.4, ow=0.002)


@reg
def hz_za_cape_bojador():
    """Gil Eanes' barca (one mast, one square sail, low open hull) rounding the low sandy cape near the coast,
    surf and reddish shoals in the foreground, the captain holding up the sprig of roses."""
    cv = Canvas(7112)
    cv.fill(vgrad('#3a7ac8', '#d6e6f0', 0.0, 0.43))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.56) * 2.6, 0, 1) * 0.5 * band(-1, 0.36))
    # Atlantic, lighter turquoise in the shallows toward the cape
    cv.over(vgrad('#2a6aa8', '#164a7c', 0.42, 1.0), band(0.42, 1.2))
    cv.over('#4aa8b8', band(0.42, 1.2) * np.clip((XN - 0.35) / 0.5, 0, 1) * vmask(0.42, 0.62) * (1 - vmask(0.62, 0.75)) * 0.45)
    # the low yellow desert cape, its point reaching out to the left
    cape = poly(cr([(0.42, 0.5), (0.47, 0.455), (0.56, 0.425), (0.7, 0.4), (0.85, 0.39), (XMAX + 0.1, 0.38), (XMAX + 0.1, 0.54),
                    (0.8, 0.535), (0.6, 0.53), (0.48, 0.52)], 4, True))
    cv.shape(cape, vgrad('#f0c46a', '#b88038', 0.38, 0.54), bevel=0.012, gloss=0.15, shadow=0.2, outline=0.4)
    cv.over('#a06a30', cape * band(0.47, 0.56) * 0.55)
    dunes = Z()
    for (x, y) in ((0.62, 0.43), (0.76, 0.41), (0.9, 0.4)):
        dunes = union(dunes, arc(x, y + 0.02, 0.06, 0.02, 200, 340, 0.006))
    cv.over('#c8904a', dunes * cape * 0.7)
    # surf breaking along the cape and over the reef off its point
    sf = Z()
    for (x0, x1, y, w_) in ((0.4, XMAX, 0.535, 0.016), (0.3, 0.52, 0.53, 0.012), (0.22, 0.46, 0.56, 0.009), (0.5, 0.9, 0.575, 0.009)):
        sf = union(sf, line([(x, y + 0.005 * math.sin(x * 55)) for x in np.linspace(x0, x1, 16)], w_))
    cv.add('#ffffff', blur(sf, 0.003) * 0.95)
    for x in (0.36, 0.42, 0.47, 0.55, 0.64):
        K.puff(cv, x, 0.53, 0.035, 3, '#ffffff', (0.0, -0.012), 0.7)
    wv = []
    for _ in range(60):
        x, y = cv.rng.random() * 1.1 - 0.05, 0.58 + cv.rng.random() ** 1.2 * 0.42
        L_ = 0.02 + 0.06 * (y - 0.5)
        wv.append(((x, y), (x + L_ * 0.5, y - 0.006), (x + L_, y)))
    cv.over('#7ab0e0', lines([(w_[0], w_[1]) for w_ in wv] + [(w_[1], w_[2]) for w_ in wv], 0.003) * 0.45)
    # reddish shoals in the foreground, awash
    sh = Z()
    for (x, y, rx, ry) in ((0.12, 0.93, 0.16, 0.05), (0.45, 0.97, 0.13, 0.04), (0.8, 0.9, 0.15, 0.045), (0.66, 0.66, 0.1, 0.02), (0.9, 0.63, 0.09, 0.018)):
        pts = [(x + rx * math.cos(t) * (0.8 + 0.3 * cv.rng.random()), y + ry * math.sin(t) * (0.8 + 0.3 * cv.rng.random())) for t in np.linspace(0, 2 * math.pi, 11, endpoint=False)]
        sh = union(sh, poly(cr(pts, 3, True)))
    cv.over('#5ab8c0', blur(sh, 0.012) * 0.5)
    cv.shape(sh, vgrad('#c87454', '#8a3e26', 0.6, 1.0), bevel=0.012, gloss=0.35, shadow=0.15, outline=0.35)
    cv.mul(sh * np.clip((noise(cv.rng, 40, 2) - 0.45) * 3, 0, 1), 0.3)
    cv.add('#ffffff', blur(edge_m(sh, 9), 0.002) * 0.8)
    # the barca: low open hull, one mast, one broad square sail, a few men
    wl = 0.75
    hull = poly(cr([(0.11, wl - 0.07), (0.2, wl - 0.045), (0.4, wl - 0.045), (0.53, wl - 0.075), (0.5, wl - 0.02), (0.44, wl + 0.015),
                    (0.2, wl + 0.015), (0.13, wl - 0.02)], 4, True))
    cv.shape(rect(0.318, 0.17, 0.334, wl - 0.04), '#6a4428', bevel=0.004, gloss=0.25, shadow=0.3, outline=0.5, ow=0.004)
    cv.over('#3a2a1a', lines([((0.326, 0.17), (0.12, wl - 0.07)), ((0.326, 0.17), (0.52, wl - 0.075)), ((0.16, 0.6), (0.17, wl - 0.05)),
                              ((0.49, 0.6), (0.47, wl - 0.05))], 0.0025) * 0.8)
    sail = poly(cr([(0.16, 0.225), (0.326, 0.215), (0.49, 0.225), (0.505, 0.4), (0.49, 0.6), (0.326, 0.625), (0.16, 0.6), (0.145, 0.4)], 3, True))
    cv.shape(sail, '#f0e6cc', bevel=0.05, depth=1.2, gloss=0.15, shadow=0.35, outline=0.5)
    cv.mul(sail * hmask(0.2, 0.5), 0.22)
    cv.mul(sail * lines([((x, 0.23), (x + 0.004, 0.61)) for x in (0.21, 0.27, 0.38, 0.44)], 0.003), 0.12)
    cv.shape(line([(0.14, 0.215), (0.51, 0.215)], 0.012), '#6a4428', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(ell(0.326, 0.17, 0.012, 0.008), '#5a3a22', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=0.003)
    # two sailors amidships and forward, the captain at the stern with the roses
    for (x, cl, hc) in ((0.2, '#8a5a3a', '#2a1a10'), (0.27, '#4a5a6a', '#5a3a1a')):
        person(cv, x, wl + 0.02, 0.2, d=-1, cloth=cl, skin=SK['tan'], arms=([(-0.1, -0.5), (-0.05, -0.4)], [(0.16, -0.62), (0.22, -0.72)]),
               legs='stand', robe='tunic', expr='awe', hair='short', hairc=hc, look=(1, -0.3))
    lit = ('#fff6dc', -0.6, -0.8, 0.45)
    s_ = 0.27
    cx_, base_ = 0.46, wl + 0.01
    person(cv, cx_, base_, s_, d=-1, cloth='#2a3a6a', skin=SK['fair'], arms=([(-0.12, -0.5), (-0.1, -0.38)], [(0.06, -0.82), (0.08, -1.0)]),
           legs='stand', robe='coat', expr='delight', hair='short', hairc='#3a2414', beard='short', beardc='#3a2414', hat='beret',
           hatc='#a8281e', look=(-0.5, -1), tilt=8, lit=lit)
    hx_, hy_ = cx_ - 0.08 * s_, base_ - 1.0 * s_
    cv.shape(hull, vgrad('#9a6a3a', '#3e2414', wl - 0.08, wl + 0.02), bevel=0.01, gloss=0.3, shadow=0.3)
    cv.mul(hull * lines([((0.12, wl - 0.03 + k * 0.016), (0.52, wl - 0.035 + k * 0.016)) for k in range(3)], 0.003), 0.3)
    cv.shape(sline([(0.12, wl - 0.07), (0.32, wl - 0.048), (0.53, wl - 0.075)], 0.008), '#7a4e2c', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.5, ow=0.003)
    rose_sprig(cv, hx_, hy_, hx_ + 0.03, hy_ - 0.08)
    hand(cv, hx_, hy_, 0.012, SK['fair'])
    cv.add('#ffffff', blur(union(line([(0.1, wl + 0.01), (0.3, wl + 0.025), (0.5, wl + 0.01)], 0.01), line([(0.07, wl - 0.02), (0.11, wl - 0.06)], 0.008)), 0.004) * 0.8)
    return fin(cv)


# ============================================================== 13. THE LOOM THEY BURNED
@reg
def hz_za_burned_loom():
    cv = Canvas(7113)
    cv.fill(vgrad('#1c1828', '#4a2e30', 0.0, 0.6))
    # tall silk-weavers' houses with big windows
    for (x0, x1, top, col, win_w) in ((0.3, 0.72, 0.1, '#5e5650', 0.07), (XMIN - 0.1, 0.32, 0.03, '#7a6e62', 0.08), (0.7, XMAX + 0.1, 0.0, '#74685c', 0.08)):
        fm = rect(x0, top, x1, 0.82)
        cv.shape(fm, col, bevel=0.01, gloss=0.1, shadow=0.4, outline=0.5)
        wins = []
        for y in np.arange(top + 0.04, 0.7, 0.15):
            for x in np.arange(x0 + 0.03, x1 - win_w, win_w * 1.8):
                wins.append((x, y, x + win_w, y + 0.11))
        wm = rects(wins) * fm
        cv.over('#24202a', wm)
        cv.over('#ffc860', wm * np.clip((noise(cv.rng, 9, 1) - 0.62) * 8, 0, 1) * 0.8)
        cv.mul(wm * lines([((x0, y + 0.055), (x1, y + 0.055)) for y in np.arange(top + 0.04, 0.7, 0.15)] + [((x + win_w / 2, top), (x + win_w / 2, 0.82)) for x in np.arange(x0 + 0.03, x1 - win_w, win_w * 1.8)], 0.003), 0.6)
    cv.add('#ff8a30', vmask(0.25, 0.85) ** 2 * rmask(0.5, 0.85, 0.9) * 0.55)
    cv.over(vgrad('#3a2c24', '#1e1610', 0.8, 1.0), band(0.8, 1.2))
    cob = ells([(x + 0.02 * (j % 2), 0.82 + j * 0.03, 0.016, 0.009) for j in range(7) for x in np.arange(XMIN, XMAX, 0.04)])
    cv.over('#6a4a34', cob * band(0.8, 1.2) * 0.6)
    cv.add('#ff9040', band(0.8, 1.2) * rmask(0.5, 0.9, 0.5) * 0.5)
    # bonfire logs
    logs = union(line([(0.3, 0.93), (0.66, 0.84)], 0.03), line([(0.34, 0.84), (0.7, 0.93)], 0.03), line([(0.4, 0.95), (0.62, 0.95)], 0.028))
    cv.shape(logs, '#3a2416', bevel=0.008, gloss=0.2, shadow=0.4)
    K.flame(cv, 0.5, 0.92, 0.3)
    # the Jacquard loom, broken and tilted
    def R_(m):
        return rot(m, -9, 0.5, 0.88)
    wood = '#7a5232'
    posts = union(rect(0.34, 0.3, 0.37, 0.88), poly([(0.63, 0.88), (0.66, 0.88), (0.66, 0.52), (0.645, 0.48), (0.635, 0.55), (0.63, 0.5)]))
    cv.shape(R_(posts), wood, bevel=0.006, gloss=0.25, shadow=0.4, outline=0.55)
    warp = Z()
    cols_ = ['#e8303a', '#f0c030', '#38a8e8', '#e85ab0', '#58c050']
    for i, x in enumerate(np.linspace(0.39, 0.61, 15)):
        m = R_(line([(x, 0.33), (x + 0.004 * (i % 3), 0.62)], 0.0035))
        cv.over(cols_[i % 5], m * 0.9)
        cv.glow(m, cols_[i % 5], 0.004, 0.3)
    beams = union(rect(0.33, 0.29, 0.67, 0.33), rect(0.33, 0.61, 0.67, 0.645), rect(0.36, 0.7, 0.64, 0.725))
    cv.shape(R_(beams), wood, bevel=0.006, gloss=0.25, shadow=0.35, outline=0.55)
    head = union(rect(0.39, 0.15, 0.59, 0.29), rect(0.37, 0.14, 0.61, 0.165))
    cv.shape(R_(head), '#8a5e38', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.55)
    cv.mul(R_(lines([((0.41 + 0.02 * k, 0.17), (0.41 + 0.02 * k, 0.28)) for k in range(9)], 0.003)), 0.3)
    cyl = rect(0.59, 0.17, 0.64, 0.23)
    cv.shape(R_(cyl), '#5a3c22', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.55)
    # the chain of punched cards
    path = cr([(0.62, 0.2), (0.7, 0.24), (0.75, 0.36), (0.74, 0.5), (0.7, 0.6), (0.66, 0.66)], 6)
    path = [rp(p, (0.5, 0.88), 9) for p in path]
    chain = ribbon(path, 0.07, 0.07)
    cv.shape(chain, '#ece0c2', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.55)
    sep, holes = [], []
    acc = 0.0
    for i in range(len(path) - 1):
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        L_ = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L_, (x1 - x0) / L_
        t = 0.0
        while t < L_:
            if acc >= 0.016:
                acc = 0.0
                px, py = x0 + (x1 - x0) * t / L_, y0 + (y1 - y0) * t / L_
                sep.append(((px - nx * 0.035, py - ny * 0.035), (px + nx * 0.035, py + ny * 0.035)))
                for k in (-0.024, -0.012, 0.004, 0.02):
                    if (int(px * 997 + k * 311) % 3) != 0:
                        holes.append((px + nx * k + (x1 - x0) / L_ * 0.008, py + ny * k + (y1 - y0) / L_ * 0.008, 0.0035, 0.0035))
            step = 0.002
            t += step
            acc += step
    cv.mul(chain * lines(sep, 0.0022), 0.45)
    cv.over('#2a1a10', ells(holes) * chain * 0.85)
    cv.mul(chain * vmask(0.5, 0.7) * np.clip((noise(cv.rng, 30, 2) - 0.3) * 2, 0, 1), 0.8)
    # flames in front, sparks and smoke
    for (x, b_, s_) in ((0.38, 0.9, 0.22), (0.62, 0.89, 0.25), (0.5, 0.94, 0.36), (0.66, 0.66, 0.12), (0.36, 0.72, 0.1)):
        K.flame(cv, x, b_, s_)
    sparkles(cv, 40, 0.25, 0.1, 0.8, 0.6, '#ffc060', 0.002, 0.006, a=0.9, glow=0.6)
    cv.over('#1a1418', np.clip((noise(cv.rng, 5, 3) - 0.45) * 2, 0, 1) * band(-1, 0.25) * 0.6)
    # angry weavers in aprons, lit by the fire
    w1 = person(cv, 0.15, 1.0, 0.6, d=1, cloth='#4a3e36', skin=SK['fair'], arms=([(-0.1, -0.5), (-0.06, -0.38)], [(0.14, -0.78), (0.12, -0.98)]),
                legs='walk', robe='skirt', robec='#b8aa90', legc='#2e2a2a', shoe='#1a1410', expr='shout', hair='short', hairc='#3a2414', hat='flatcap',
                hatc='#3a3430', lit=('#ffa040', 1.0, 0.0, 0.7))
    cv.mul(w1['mask'] * rmask(0.0, 0.7, 0.4), 0.35)
    w2 = person(cv, 0.86, 1.0, 0.6, d=-1, cloth='#3a3a46', skin=SK['fair'], arms=([(-0.08, -0.5), (0.0, -0.4)], [(0.12, -0.74), (0.2, -0.86)]),
                legs='wide', robe='skirt', robec='#a89a80', legc='#2a2a30', shoe='#1a1410', expr='annoyed', hair='tousled', hairc='#5a3a1a', beard='short',
                beardc='#5a3a1a', lit=('#ffa040', -1.0, 0.0, 0.7))
    cv.shape(line([(0.72, 0.4), (0.76, 0.6)], 0.012), '#5a3a22', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    hand(cv, 0.742, 0.49, 0.016, SK['fair'])
    cv.mul(w2['mask'] * rmask(1.0, 0.7, 0.4), 0.35)
    return fin(cv, vig=0.4)


# ============================================================== 14. THE DAY OF TWO NOONS
def clock_face(cv, x, y, r, hands=((0.0, 0.55, 0.09), (-6.0, 0.85, 0.06)), face='#f6f2e4', rimc='#1e1e22'):
    cv.shape(ell(x, y, r * 1.14), rimc, bevel=r * 0.15, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(ell(x, y, r), face, bevel=r * 0.1, depth=-0.5, gloss=0.2, shadow=0, outline=0.4)
    tk = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        r0 = 0.74 if k % 3 == 0 else 0.82
        tk.append(((x + r * r0 * math.cos(a), y + r * r0 * math.sin(a)), (x + r * 0.93 * math.cos(a), y + r * 0.93 * math.sin(a))))
    cv.over('#1a1a1a', lines(tk, r * 0.07))
    for (deg, L_, w_) in hands:
        a = math.radians(deg - 90)
        cv.shape(line([(x, y), (x + r * L_ * math.cos(a), y + r * L_ * math.sin(a))], r * w_), '#16161a', bevel=0.002, gloss=0.3, shadow=0.15, outline=0.3, ow=0.003)
    cv.shape(ell(x, y, r * 0.07), '#c8a040', bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.003)


def pocket_watch(cv, x, y, r, ang=0.0):
    cv.shape(union(ell(x, y, r), ring(*rp((x, y - r * 1.25), (x, y), ang), r * 0.22, r * 0.22, r * 0.12)), '#e0b040', bevel=r * 0.25, gloss=0.8,
             shadow=0.3, outline=0.55, ow=0.003)
    cv.shape(ell(x, y, r * 0.78), '#fbf8ee', bevel=r * 0.1, depth=-0.6, gloss=0.2, shadow=0, outline=0.4, ow=0.002)
    cv.over('#1a1a1a', union(line([(x, y), (x, y - r * 0.55)], r * 0.12), line([(x, y), (x - r * 0.12, y - r * 0.4)], r * 0.16)))
    cv.add('#ffffff', ellp(x - r * 0.35, y - r * 0.35, r * 0.2, r * 0.1, -40) * 0.7)


@reg
def hz_za_two_noons():
    cv = Canvas(7114)
    cv.fill(vgrad('#78aedc', '#dceaf2', 0.0, 0.55))
    # brick station with the big clock in its gable
    bld = union(rect(XMIN - 0.1, 0.25, 0.62, 0.7), rect(0.28, 0.07, 0.48, 0.26))
    cv.shape(poly([(0.26, 0.075), (0.38, -0.01), (0.5, 0.075)]), '#3a3a44', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(bld, vgrad('#b4563a', '#8a3c26', 0.07, 0.7), bevel=0.01, gloss=0.1, shadow=0.4, outline=0.5)
    br = [((XMIN, y), (0.62, y)) for y in np.arange(0.08, 0.7, 0.018)]
    cv.mul(bld * lines(br, 0.002), 0.25)
    cv.shape(union(rect(0.27, 0.065, 0.49, 0.08), rect(XMIN - 0.1, 0.245, 0.63, 0.26)), '#e8dcc4', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    for x in (-0.08, 0.08, 0.5):
        wm = union(rect(x - 0.045, 0.34, x + 0.045, 0.48), ell(x, 0.34, 0.045, 0.035))
        cv.shape(wm, vgrad('#3a4a5a', '#1e2630', 0.3, 0.48), bevel=0.006, depth=-1, gloss=0.2, shadow=0, outline=0.5)
        cv.shape(ring(x, 0.34, 0.045, 0.035, 0.01) * band(0, 0.34), '#e8dcc4', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.4)
    cv.shape(union(rect(XMIN - 0.1, 0.5, 0.66, 0.53), poly([(XMIN - 0.1, 0.53), (0.66, 0.53), (0.66, 0.555), (XMIN - 0.1, 0.555)])), '#5a3a24', bevel=0.004, gloss=0.25, shadow=0.45, outline=0.5)
    cv.over(vgrad('#8a8278', '#5a5450', 0.66, 1.0), band(0.66, 1.2))
    cv.over('#3a3630', band(0.7, 0.715))
    # the steam locomotive waiting at the platform
    lx = 0.6
    cv.shape(rect(lx + 0.33, 0.27, lx + 0.5, 0.62), '#9a3424', bevel=0.008, gloss=0.25, shadow=0.35)
    cv.shape(rect(lx + 0.31, 0.25, lx + 0.52, 0.28), '#2a2a2e', bevel=0.004, gloss=0.3, shadow=0.2)
    cv.shape(rect(lx + 0.36, 0.31, lx + 0.44, 0.4), '#f0e0a0', bevel=0.004, depth=-1, gloss=0.3, shadow=0, outline=0.5)
    boiler = union(rect(lx + 0.07, 0.43, lx + 0.34, 0.585), ell(lx + 0.07, 0.507, 0.025, 0.078))
    cv.shape(boiler, vgrad('#3a3e46', '#141418', 0.43, 0.59), bevel=0.02, gloss=0.5, shadow=0.35)
    cv.over('#d8a840', boiler * union(*[rect(x, 0.43, x + 0.008, 0.59) for x in (lx + 0.14, lx + 0.22, lx + 0.3)]) * 0.9)
    stack = union(poly([(lx + 0.09, 0.43), (lx + 0.13, 0.43), (lx + 0.155, 0.3), (lx + 0.065, 0.3)]), ell(lx + 0.11, 0.3, 0.05, 0.022))
    cv.shape(stack, '#1e1e24', bevel=0.008, gloss=0.4, shadow=0.3)
    cv.shape(union(ell(lx + 0.24, 0.43, 0.025, 0.035), rect(lx + 0.215, 0.43, lx + 0.265, 0.44)), '#d8a840', bevel=0.006, gloss=0.7, shadow=0.2)
    cv.shape(rect(lx + 0.03, 0.42, lx + 0.07, 0.47), '#d8a840', bevel=0.004, gloss=0.6, shadow=0.25)
    cv.add('#fff4c0', ell(lx + 0.03, 0.445, 0.012) * 0.9)
    cv.shape(poly([(lx + 0.06, 0.6), (lx - 0.01, 0.69), (lx + 0.09, 0.69), (lx + 0.09, 0.6)]), '#9a3424', bevel=0.004, gloss=0.3, shadow=0.3)
    cv.mul(poly([(lx + 0.06, 0.6), (lx - 0.01, 0.69), (lx + 0.09, 0.69), (lx + 0.09, 0.6)]) * lines([((lx + 0.06 - k * 0.012, 0.6), (lx + 0.04 - k * 0.012, 0.69)) for k in range(5)], 0.003), 0.4)
    cv.shape(rect(lx + 0.05, 0.585, lx + 0.5, 0.605), '#2a2a2e', bevel=0.004, gloss=0.3, shadow=0.3)
    for (x, r_) in ((lx + 0.12, 0.035), (lx + 0.2, 0.035), (lx + 0.3, 0.06), (lx + 0.44, 0.06)):
        wm = ell(x, 0.7 - r_, r_)
        cv.shape(wm, '#b8302a', bevel=0.006, gloss=0.4, shadow=0.35)
        cv.over('#3a1a14', lines([((x, 0.7 - r_), (x + r_ * math.cos(a), 0.7 - r_ + r_ * math.sin(a))) for a in np.linspace(0, math.pi, 4, endpoint=False)] +
                                 [((x, 0.7 - r_), (x - r_ * math.cos(a), 0.7 - r_ - r_ * math.sin(a))) for a in np.linspace(0, math.pi, 4, endpoint=False)], 0.003) * wm * 0.8)
        cv.over('#1a1a1a', ring(x, 0.7 - r_, r_ * 0.95, r_ * 0.95, 0.006) * 0.8)
    cv.shape(line([(lx + 0.3, 0.64), (lx + 0.44, 0.64)], 0.01), '#c8c8c8', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    for (x, y, s_) in ((lx + 0.12, 0.24, 0.07), (lx + 0.2, 0.18, 0.09), (lx + 0.3, 0.12, 0.1)):
        K.puff(cv, x, y, s_, 4, '#eeeae4', (0.03, -0.02), 0.8)
    # the big clock
    clock_face(cv, 0.38, 0.165, 0.068, hands=((0.0, 0.55, 0.11), (-8.0, 0.86, 0.07)))
    # telegraph pole and wires
    cv.shape(rect(0.565, 0.06, 0.585, 0.72), '#5a4030', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.5)
    cv.shape(rect(0.52, 0.11, 0.63, 0.125), '#5a4030', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    for x in (0.53, 0.555, 0.595, 0.62):
        cv.shape(ell(x, 0.105, 0.006, 0.009), '#58a878', bevel=0.003, gloss=0.6, shadow=0.1, outline=0.4, ow=0.003)
    wl = []
    for (x0, y0, x1, y1, sg_) in ((0.53, 0.1, 0.485, 0.29, 0.01), (0.555, 0.1, 0.485, 0.31, 0.012), (0.595, 0.1, XMAX + 0.05, 0.09, 0.03), (0.62, 0.1, XMAX + 0.05, 0.11, 0.03)):
        pts = sag(x0, y0, x1, y1, sg_)
        wl += list(zip(pts, pts[1:]))
    cv.over('#1e1e22', lines(wl, 0.0025) * 0.85)
    # ladder and the jeweller moving the hands back
    rails = lines([((0.22, 0.95), (0.287, 0.22)), ((0.265, 0.95), (0.332, 0.22))], 0.008)
    rungs = lines([((0.22 + 0.067 * t, 0.95 - 0.73 * t), (0.265 + 0.067 * t, 0.95 - 0.73 * t)) for t in np.linspace(0.04, 0.98, 12)], 0.006)
    cv.shape(union(rails, rungs), '#8a6a42', bevel=0.003, gloss=0.25, shadow=0.35, outline=0.5, ow=0.004)
    person(cv, 0.3, 0.52, 0.4, d=1, cloth='#2e2a2a', skin=SK['fair'], arms=([(-0.02, -0.58), (-0.04, -0.48)], [(0.12, -0.84), (0.19, -0.975)]),
           legs=([(-0.04, -0.14), (-0.05, 0.0)], [(0.06, -0.2), (0.04, -0.1)]), robe=None, legc='#4a4440', shoe='#1a1410', coll='stock',
           expr='strain', hair='short', hairc='#4a3020', beard='short', beardc='#4a3020', hat='bowler', hatc='#5a4a3a', look=(1, -1), tilt=-8,
           neck=(0.3, 0.31), hip=(0.29, 0.44))
    # the crowd with pocket watches
    crowd = ((0.1, 0.5, 1, '#3a3a44', 'bowler', '#1e1e22', 'puzzled'),
             (0.4, 0.48, -1, '#6a3a4a', 'bonnet', '#4a2a3a', 'surprise'),
             (0.62, 0.52, 1, '#4a4a3a', 'top', '#1e1e22', 'annoyed'),
             (0.89, 0.48, -1, '#5a4a3a', 'flatcap', '#4a4036', 'puzzled'))
    for i, (x, s_, d_, cl, ht, hc_, ex) in enumerate(crowd):
        wx, wy = x + d_ * 0.2 * s_, 0.82 - 0.12 * s_ - 0.03
        hair = 'bun' if ht == 'bonnet' else 'short'
        person(cv, x, 0.82 + 0.68 * s_, s_, d=d_, cloth=cl, skin=[SK['fair'], SK['pale'], SK['olive'], SK['fair']][i],
               arms=([(-0.08, -0.52), (-0.06, -0.4)], [(0.16, -0.62), (0.2, -0.8)]), legs=None, coll='stock' if ht != 'bonnet' else None,
               expr=ex, hair=hair, hairc=['#3a2414', '#6a4020', '#2a1a10', '#8a6a3a'][i], beard='full' if i == 2 else None, beardc='#5a4a3a',
               hat=ht, hatc=hc_, look=(0.5, -1) if i % 2 == 0 else (1, 0.3))
        pocket_watch(cv, wx, wy, 0.028)
        cv.glow(ell(wx - 0.01, wy - 0.01, 0.008), '#fff2c0', 0.012, 0.6)
    return fin(cv)


# ============================================================== 15. BATHYBIUS
def bottle(cv, x, base, h, w, mud=0.5, glass='#cfe0dc'):
    m = union(rrect(x - w / 2, base - h * 0.8, x + w / 2, base, w * 0.2), rect(x - w * 0.2, base - h, x + w * 0.2, base - h * 0.75))
    cv.shape(m, glass, bevel=w * 0.2, gloss=0.6, shadow=0.3, outline=0.5, ow=0.004)
    cv.over('#7a766c', m * band(base - h * 0.8 * mud, base) * 0.85)
    cv.shape(rect(x - w * 0.22, base - h - 0.012, x + w * 0.22, base - h + 0.004), '#b8875a', bevel=0.002, gloss=0.3, shadow=0, outline=0.45, ow=0.003)
    cv.add('#ffffff', rect(x - w * 0.36, base - h * 0.72, x - w * 0.22, base - h * 0.12) * 0.35)


@reg
def hz_za_bathybius():
    cv = Canvas(7115)
    cv.fill(vgrad('#66321e', '#2c140a', 0.0, 0.85))
    pl = [((x, 0.07), (x, 0.8)) for x in np.arange(XMIN, XMAX, 0.13)] + [((XMIN, 0.62), (XMAX, 0.62))]
    cv.mul(lines(pl, 0.005), 0.45)
    cv.add('#c07848', shift(lines(pl, 0.0025), 0.005, 0.0) * 0.15)
    cv.shape(band(0.0, 0.065), '#3a1a0c', bevel=0.008, gloss=0.2, shadow=0.5, outline=0.5)
    cv.shape(band(0.065, 0.075), '#c89a48', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.4)
    # porthole on the open ocean
    px, py, pr = 0.79, 0.3, 0.1
    pm = ell(px, py, pr)
    cv.over(vgrad('#8cc0e6', '#e2eef4', py - pr, py), pm)
    sea = np.clip(((YN - py - 0.012) - (XN - px) * 0.14) / 0.003, 0, 1)
    cv.over(vgrad('#2a6a9a', '#0e3050', py, py + pr), pm * sea)
    cv.add('#ffffff', pm * sea * np.clip((noise(cv.rng, 40, 2) - 0.62) * 4, 0, 1) * 0.4)
    cv.add('#ffffff', ellp(px - 0.04, py - 0.05, 0.035, 0.012, -40, soft=1.5) * 0.5)
    cv.shape(ring(px, py, pr + 0.016, pr + 0.016, 0.03), '#d8a848', bevel=0.012, gloss=0.7, shadow=0.45, outline=0.55)
    cv.shape(ells([(px + (pr + 0.016) * math.cos(a), py + (pr + 0.016) * math.sin(a), 0.006, 0.006) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]),
             '#8a6a2a', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.4, ow=0.003)
    # shelves with bottles of grey deep-sea mud
    for ys in (0.3, 0.5):
        for k, x in enumerate(np.arange(0.095, 0.34, 0.058)):
            bottle(cv, x, ys, 0.075 + 0.02 * ((k + int(ys * 10)) % 3), 0.042, mud=0.4 + 0.2 * (k % 2))
        cv.shape(rect(0.05, ys, 0.37, ys + 0.02), '#7a3a20', bevel=0.005, gloss=0.25, shadow=0.45, outline=0.5)
        cv.shape(rect(0.05, ys - 0.035, 0.37, ys - 0.03), '#d8a848', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.4, ow=0.003)
    # gimballed oil lamp
    cv.shape(line([(0.56, 0.07), (0.56, 0.12)], 0.008), '#c89a48', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(ring(0.56, 0.155, 0.035, 0.012, 0.007), '#d8a848', bevel=0.003, gloss=0.7, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(union(ell(0.56, 0.19, 0.022, 0.016), rect(0.548, 0.12, 0.572, 0.18)), '#f2eee0', bevel=0.005, gloss=0.7, shadow=0.2, outline=0.45, ow=0.003)
    flamelet(cv, 0.56, 0.17, 0.022, 0.9)
    cv.add('#ffcf80', rmask(0.58, 0.32, 0.6) ** 2 * 0.4)
    # the chemist holding up the jar of jelly
    sk = SK['fair']
    neck, hip = (0.4, 0.52), (0.41, 0.88)
    cb = body(cv, neck, hip, 0.82, 1, arms=([(0.43, 0.7), (0.605, 0.515)], [(0.54, 0.6), (0.565, 0.435)]), legs=(None, None), cloth='#2a2a36',
              skin=sk, head=(0.415, 0.43), sleeve=0.8)
    collar(cv, neck, 0.82, 1, 'stock', '#f4f2ec', '#1e1e1e')
    hd(cv, 0.418, 0.43, 0.075, sk, d=1, expr='wonder', hair='bald', hairc='#6a4a2a', beard='full', beardc='#6a4a2a', look=(1, -0.7))
    rim(cv, cb['mask'], '#ffcf80', 1.0, -0.6, 0.45, 0.006)
    jm = union(rrect(0.56, 0.31, 0.665, 0.51, 0.012), rect(0.57, 0.295, 0.655, 0.315))
    cv.shape(jm, '#c8dcd8', bevel=0.01, gloss=0.7, shadow=0.35, outline=0.5)
    cv.over('#e4ece6', jm * band(0.34, 0.51) * 0.35)
    jel = blur(union(ell(0.612, 0.455, 0.04, 0.042), ell(0.6, 0.41, 0.026, 0.03), ell(0.625, 0.39, 0.02, 0.022)), 0.006) * jm
    cv.over('#fbf8ee', np.clip(jel * 1.6, 0, 1) * 0.92)
    cv.glow(jel, '#fff6d8', 0.03, 0.6)
    cv.add('#ffffff', rect(0.567, 0.33, 0.578, 0.49) * 0.4)
    cv.shape(rect(0.565, 0.285, 0.66, 0.3), '#b8875a', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.5, ow=0.003)
    hand(cv, 0.565, 0.435, 0.02, sk)
    hand(cv, 0.605, 0.515, 0.02, sk)
    # table with a brass microscope, a mud dish and a notebook
    cv.shape(band(0.8, 1.2), vgrad('#7a3a1e', '#3a1a0c', 0.8, 1.0), bevel=0.01, gloss=0.3, shadow=0.5, outline=0.5)
    cv.shape(rect(0.78, 0.785, 0.9, 0.81), '#2a2a2a', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.5, ow=0.004)
    cv.shape(sline([(0.86, 0.79), (0.88, 0.7), (0.86, 0.64)], 0.016), '#c8963a', bevel=0.004, gloss=0.7, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rect(0.8, 0.72, 0.88, 0.735), '#2a2a2a', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    tube = rot(rect(0.815, 0.57, 0.845, 0.71), -20, 0.83, 0.64)
    cv.shape(tube, '#d8a848', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(ell(0.83, 0.765, 0.018, 0.008), '#e8f0f4', bevel=0.003, gloss=0.8, shadow=0.1, outline=0.5, ow=0.003)
    dish = ell(0.2, 0.86, 0.09, 0.03)
    cv.shape(dish, '#e6e0d4', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.5)
    cv.over('#6e6a62', ell(0.2, 0.858, 0.07, 0.02) * 0.95)
    nb = poly([(0.42, 0.85), (0.58, 0.84), (0.6, 0.92), (0.41, 0.935)])
    cv.shape(nb, '#efe6cc', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.5)
    scribble(cv, 0.43, 0.86, 0.58, 0.92, 4, '#4a3a2a', 0.003, 0.6, cv.rng)
    return fin(cv)


# ============================================================== 16. WASH YOUR HANDS
def iron_bed(cv, x0, x1, top, k, skin, capc='#f6f4ee', expr='sleep'):
    post = rects([(x0, top - 0.13 * k, x0 + 0.014 * k, top + 0.13 * k), (x1 - 0.014 * k, top - 0.06 * k, x1, top + 0.13 * k)])
    rails = union(lines([((x0, top - 0.11 * k), (x0 + 0.05 * k, top - 0.11 * k)), ((x1, top - 0.05 * k), (x1 - 0.04 * k, top - 0.05 * k))], 0.008 * k),
                  lines([((x0 + 0.013 * k * j, top - 0.11 * k), (x0 + 0.013 * k * j, top)) for j in range(1, 4)], 0.005 * k))
    cv.shape(union(post, rails), '#1e1e22', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.4, ow=0.004)
    cv.shape(rect(x0 + 0.01 * k, top, x1 - 0.01 * k, top + 0.05 * k), '#f2f0ea', bevel=0.008 * k, gloss=0.2, shadow=0.3, outline=0.45)
    cv.shape(ell(x0 + 0.06 * k, top - 0.008 * k, 0.05 * k, 0.022 * k), '#fbfaf6', bevel=0.01 * k, gloss=0.3, shadow=0.2, outline=0.45)
    hd(cv, x0 + 0.07 * k, top - 0.035 * k, 0.032 * k, skin, d=1, expr=expr, hair=None, tilt=-70)
    cap(cv, x0 + 0.07 * k, top - 0.035 * k, 0.032 * k, 'mob', capc, 1, -70)
    bl = spoly([(x0 + 0.1 * k, top - 0.02 * k), (x0 + 0.17 * k, top - 0.04 * k), (x1 - 0.06 * k, top - 0.025 * k), (x1 - 0.01 * k, top - 0.01 * k),
                (x1 - 0.01 * k, top + 0.055 * k), (x0 + 0.1 * k, top + 0.055 * k)], 4)
    cv.shape(bl, '#dcdad0', bevel=0.012 * k, gloss=0.2, shadow=0.25, outline=0.45)
    cv.mul(bl * lines([((x0 + 0.14 * k, top - 0.03 * k), (x0 + 0.16 * k, top + 0.05 * k)), ((x1 - 0.1 * k, top - 0.03 * k), (x1 - 0.08 * k, top + 0.05 * k))], 0.003), 0.15)


@reg
def hz_za_wash_hands():
    cv = Canvas(7116)
    cv.fill(vgrad('#c6dab8', '#9cb8a0', 0.0, 0.6))
    cv.shape(band(0.5, 0.62), '#86a08a', bevel=0.004, gloss=0.15, shadow=0.3, outline=0.4)
    for x in (0.12, 0.62):
        wm = union(rect(x - 0.07, 0.1, x + 0.07, 0.44), ell(x, 0.1, 0.07, 0.05))
        cv.shape(wm, vgrad('#f4f8f0', '#c8dce4', 0.05, 0.44), bevel=0.01, depth=-1, gloss=0.2, shadow=0, outline=0.5)
        cv.over('#7a8a7a', wm * lines([((x, 0.04), (x, 0.44)), ((x - 0.07, 0.27), (x + 0.07, 0.27))], 0.006) * 0.8)
    cv.add('#fffbe8', poly([(0.05, 0.44), (0.19, 0.44), (0.5, 0.9), (0.24, 0.92)]) * 0.12)
    cv.over(vgrad('#b0946a', '#8a7050', 0.62, 1.0), band(0.62, 1.2))
    cv.mul(band(0.62, 1.2) * lines([((XMIN, y), (XMAX, y)) for y in (0.68, 0.76, 0.86, 0.98)], 0.003), 0.2)
    # rows of iron beds with mothers
    iron_bed(cv, 0.2, 0.34, 0.44, 0.55, SK['pale'])
    iron_bed(cv, 0.11, 0.3, 0.48, 0.72, SK['fair'], expr='hope')
    iron_bed(cv, 0.0, 0.26, 0.54, 0.95, SK['pale'])
    # the basin on its stand (back half)
    bx, by = 0.44, 0.72
    cv.shape(lines([((bx - 0.1, by + 0.03), (bx - 0.12, 0.99)), ((bx + 0.1, by + 0.03), (bx + 0.12, 0.99)), ((bx, by + 0.06), (bx, 0.97))], 0.012),
             '#5a4030', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
    cv.shape(rect(bx - 0.11, 0.9, bx + 0.11, 0.91), '#5a4030', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5)
    bowl = union(ell(bx, by, 0.15, 0.045), ell(bx, by + 0.02, 0.13, 0.07) * band(by, 2))
    cv.shape(bowl, '#f8f8f4', bevel=0.02, gloss=0.6, shadow=0.4, outline=0.5)
    cv.shape(ell(bx, by, 0.13, 0.035), '#cfe8e0', bevel=0.01, depth=-1, gloss=0.4, shadow=0, outline=0.4)
    cv.glow(ell(bx, by, 0.14, 0.05), '#ffffff', 0.05, 0.6)
    # the young doctor scrubbing
    sk = SK['fair']
    db = person(cv, 0.43, 1.12, 0.8, d=1, cloth='#24242c', skin=sk, arms=([(-0.1, -0.53), (0.0, -0.5)], [(0.17, -0.53), (0.09, -0.5)]),
                legs=None, robe=None, lean=0.03, coll='stock', collc='#f4f2ec', tiec='#141414', expr='strain', hair='short', hairc='#3a2414',
                beard='short', beardc='#3a2414', look=(0.3, 1), tilt=10, sleeve=0.85)
    # water and froth over the hands, front lip of the basin
    cv.over('#cfe8e0', ell(bx, by + 0.004, 0.125, 0.03) * band(by - 0.002, 2) * 0.55)
    fr = ells([(bx + (cv.rng.random() - 0.5) * 0.18, by + (cv.rng.random() - 0.5) * 0.03, 0.006 + 0.008 * cv.rng.random(), 0.005 + 0.006 * cv.rng.random()) for _ in range(26)])
    cv.shape(fr, '#ffffff', bevel=0.003, gloss=0.6, shadow=0, outline=0.25, ow=0.002)
    lip = np.clip(ell(bx, by, 0.15, 0.045) - ell(bx, by - 0.006, 0.135, 0.037), 0, 1) * band(by, 2)
    cv.shape(lip, '#ffffff', bevel=0.004, gloss=0.7, shadow=0.1, outline=0.45, ow=0.004)
    dm = Z()
    for (x, y, a) in ((0.31, 0.66, -150), (0.29, 0.7, 180), (0.57, 0.66, -30), (0.6, 0.7, 0), (0.36, 0.63, -120), (0.53, 0.63, -60)):
        dm = union(dm, drop_m(x, y, 0.007, a + 180))
    cv.shape(dm, '#d8f2ff', bevel=0.003, gloss=0.8, shadow=0.1, outline=0.35, ow=0.003)
    # the older doctors in top hats, arms folded
    for (x, s_, cl, br, sk2, ex) in ((0.88, 0.7, '#2a2a30', 'short', SK['pale'], 'annoyed'), (0.71, 0.76, '#3a3a40', 'full', SK['fair'], 'annoyed')):
        person(cv, x, 1.04, s_, d=-1, cloth=cl, skin=sk2, arms='fold', legs='stand', robe='coat', legc='#2a2a2e', shoe='#141010', coll='stock',
               tiec='#141414', expr=ex, hair='bald', hairc='#c8c4bc', beard=br, beardc='#d0ccc4', hat='top', hatc='#18181c', look=(1, 0.5))
    return fin(cv)


# ============================================================== 17. THE STOCKING QUEUE
def stocking_leg(cv, x, top, h, col='#cc9474'):
    P = lambda pts: [(x + u * h, top + v * h) for (u, v) in pts]
    out = P([(-0.1, 0.0), (0.1, 0.0), (0.11, 0.12), (0.08, 0.3), (0.115, 0.45), (0.07, 0.68), (0.05, 0.82), (0.1, 0.88), (0.24, 0.93), (0.25, 0.98),
             (0.02, 0.985), (-0.06, 0.96), (-0.055, 0.84), (-0.06, 0.68), (-0.1, 0.48), (-0.07, 0.3), (-0.11, 0.12)])
    m = poly(cr(out, 4, True))
    cv.shape(m, hgrad(lighten(col, 0.2), darken(col, 0.2), x - 0.1 * h, x + 0.12 * h), bevel=h * 0.06, gloss=0.6, shadow=0.35, outline=0.5)
    cv.over(darken(col, 0.3), m * band(top, top + 0.05 * h) * 0.8)
    cv.over(darken(col, 0.35), m * union(ell(x - 0.02 * h, top + 0.95 * h, 0.07 * h, 0.05 * h), ell(x + 0.22 * h, top + 0.955 * h, 0.05 * h, 0.035 * h)) * 0.6)
    cv.over('#5a3020', line(P([(-0.095, 0.05), (-0.07, 0.3), (-0.095, 0.48), (-0.055, 0.68), (-0.05, 0.84)]), 0.003) * 0.8)
    cv.add('#ffffff', m * line(P([(0.06, 0.08), (0.04, 0.3), (0.07, 0.45), (0.035, 0.68)]), 0.012 * h / 0.3) * 0.35)
    return m


@reg
def hz_za_nylon_queue():
    cv = Canvas(7117)
    cv.fill(vgrad('#a8b0b4', '#cfd2cc', 0.0, 0.3))
    # buildings: far left facade and the shop building
    lf = rect(XMIN - 0.1, 0.0, 0.46, 0.8)
    cv.shape(lf, vgrad('#8a6e5e', '#6a5244', 0.0, 0.8), bevel=0.008, gloss=0.1, shadow=0.3, outline=0.5)
    cv.mul(lf * lines([((XMIN, y), (0.46, y)) for y in np.arange(0.02, 0.8, 0.02)], 0.002), 0.2)
    for y in (0.08, 0.3):
        for x in np.arange(-0.2, 0.42, 0.13):
            cv.shape(rect(x, y, x + 0.07, y + 0.14), vgrad('#5a6470', '#3a4048', y, y + 0.14), bevel=0.004, depth=-1, gloss=0.3, shadow=0, outline=0.5)
            cv.shape(rect(x - 0.008, y + 0.14, x + 0.078, y + 0.152), '#c8bca8', bevel=0.002, gloss=0.2, shadow=0.3, outline=0.4)
    sf = rect(0.44, 0.0, XMAX + 0.1, 0.84)
    cv.shape(sf, vgrad('#7a786c', '#5a5850', 0.0, 0.84), bevel=0.008, gloss=0.1, shadow=0.4, outline=0.5)
    for x in np.arange(0.5, XMAX, 0.15):
        cv.shape(rect(x, 0.06, x + 0.08, 0.2), vgrad('#5a6470', '#3a4048', 0.06, 0.2), bevel=0.004, depth=-1, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(rect(0.45, 0.27, XMAX + 0.1, 0.34), '#2a4a3a', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over('#c8a850', rect(0.45, 0.33, XMAX + 0.1, 0.338) * 0.7)
    # the lit display window with the single stocking
    win = rect(0.59, 0.37, 0.92, 0.77)
    cv.shape(sub(rect(0.575, 0.355, 0.935, 0.785), win), '#1e2a24', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over(rgrad(0.75, 0.55, 0.3, '#fff0cc', '#c8a070'), win)
    cv.over('#a88058', win * band(0.72, 0.77) * 0.8)
    cv.shape(union(ell(0.755, 0.735, 0.05, 0.012), rect(0.75, 0.705, 0.76, 0.735)), '#5a4a3a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5, ow=0.003)
    leg = stocking_leg(cv, 0.73, 0.39, 0.32)
    cv.glow(leg, '#fff4d8', 0.03, 0.45)
    for (x, y) in ((0.63, 0.68), (0.86, 0.66)):
        cv.shape(rect(x - 0.035, y, x + 0.035, y + 0.05), '#e8d8c0', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.003)
        cv.over('#b04a5a', rect(x - 0.035, y + 0.018, x + 0.035, y + 0.028) * 0.8)
    cv.add('#ffffff', poly([(0.6, 0.38), (0.64, 0.38), (0.6, 0.5)]) * 0.25)
    # hanging sign: a single stocking
    cv.shape(line([(0.62, 0.14), (0.86, 0.14)], 0.008), '#1e1e1e', bevel=0.002, gloss=0.4, shadow=0.3, outline=0.4, ow=0.003)
    cv.over('#1e1e1e', lines([((0.68, 0.14), (0.68, 0.16)), ((0.8, 0.14), (0.8, 0.16))], 0.003))
    sg = rrect(0.65, 0.16, 0.83, 0.25, 0.01)
    cv.shape(sg, '#efe6d0', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    sl = [(-0.1, 0.0), (0.1, 0.0), (0.11, 0.12), (0.08, 0.3), (0.115, 0.45), (0.07, 0.68), (0.05, 0.82), (0.1, 0.88), (0.24, 0.93), (0.25, 0.98),
          (0.02, 0.985), (-0.06, 0.96), (-0.055, 0.84), (-0.06, 0.68), (-0.1, 0.48), (-0.07, 0.3), (-0.11, 0.12)]
    cv.over('#7a2a3a', poly(cr([(0.725 + u * 0.075, 0.168 + v * 0.075) for (u, v) in sl], 4, True)))
    # door and the policeman
    cv.shape(rect(0.47, 0.37, 0.565, 0.82), vgrad('#2a3430', '#1a201e', 0.37, 0.82), bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over('#5a6a64', rect(0.485, 0.39, 0.55, 0.6) * 0.6)
    cv.shape(ell(0.555, 0.6, 0.007), '#d8b048', bevel=0.002, gloss=0.7, shadow=0.1, outline=0.4, ow=0.003)
    cv.over(vgrad('#a4a098', '#7a7870', 0.82, 1.0), band(0.82, 1.2))
    cv.over('#5a5852', band(0.82, 0.83))
    cv.mul(band(0.82, 1.2) * lines([((x, 0.82), (x - 0.04, 1.0)) for x in np.arange(XMIN, XMAX, 0.16)], 0.003), 0.2)
    person(cv, 0.52, 0.9, 0.5, d=-1, cloth='#1e2a44', skin=SK['fair'], arms=([(-0.06, -0.5), (-0.02, -0.38)], [(0.18, -0.68), (0.24, -0.78)]),
           legs='stand', robe='coat', legc='#1e2a44', shoe='#141414', expr='annoyed', hair='short', hairc='#3a2a1a', hat='police', hatc='#1e2a44',
           look=(1, 0))
    # the queue stretching away round the block
    qc = [('#5a6a5a', '#3a2a2a', SK['pale']), ('#8a6a4a', '#4a5a7a', SK['fair']), ('#4a4a5a', '#8a3a3a', SK['olive']), ('#6a4a5a', '#3a4a3a', SK['fair'])]
    for i, (x, s_, b_) in enumerate(((0.04, 0.22, 0.78), (0.1, 0.25, 0.79), (0.16, 0.28, 0.8), (0.42, 0.3, 0.83))):
        c1, c2, sk = qc[i % 4]
        person(cv, x, b_, s_, d=1, cloth=c1, skin=sk, arms='down', legs='stand', robe='skirt', legc=sk, shoe='#2a2018', expr='calm',
               hair='bun', hairc='#3a2414', hat='tilt', hatc=c2, sh=0.2)
    # the scuffle in the line, a hat flying
    A = person(cv, 0.22, 0.98, 0.56, d=1, cloth='#7a3a3a', skin=SK['fair'], arms=([(-0.12, -0.5), (-0.06, -0.4)], [(0.14, -0.75), (0.19, -0.92)]),
               legs='wide', robe='skirt', legc=SK['fair'], shoe='#2a1a14', expr='strain', hair='bun', hairc='#5a3018', hat='tilt', hatc='#3a5a3a',
               hat_trim='#c8a040', blush=0.4)
    B = person(cv, 0.37, 0.99, 0.56, d=-1, cloth='#a8865a', skin=SK['pale'], arms=([(-0.12, -0.72), (-0.03, -0.85)], [(0.1, -0.55), (0.14, -0.66)]),
               legs='wide', robe='skirt', legc=SK['pale'], shoe='#2a1a14', expr='shout', hair='bun', hairc='#2a1a10', blush=0.5)
    hm = union(ellp(0.335, 0.455, 0.042, 0.013, -28), ellp(0.33, 0.44, 0.024, 0.017, -28))
    cv.shape(hm, '#2a3450', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(sline([(0.34, 0.44), (0.36, 0.41), (0.39, 0.4)], 0.008), '#c84a4a', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.5, ow=0.003)
    hand(cv, 0.326, 0.465, 0.016, SK['fair'])
    motion(cv, [[(0.28, 0.4), (0.3, 0.38)], [(0.36, 0.38), (0.38, 0.36)], [(0.27, 0.6), (0.25, 0.58)], [(0.43, 0.55), (0.46, 0.53)]], '#ffffff', 0.004, 0.8)
    return fin(cv)


# ============================================================== 18. THE SECRET THAT COULD NOT BE TOLD
def key_m(x, y, s, ang=0.0):
    T = lambda u, v: rp((x + u * s, y + v * s), (x, y), ang)
    bow = ring(x, y, 0.36 * s, 0.36 * s, 0.17 * s)
    shaft = line([T(0.33, 0.0), T(1.6, 0.0)], 0.12 * s)
    bits = poly([T(1.22, 0.0), T(1.6, 0.0), T(1.6, 0.34), T(1.5, 0.34), T(1.5, 0.2), T(1.4, 0.2), T(1.4, 0.3), T(1.3, 0.3), T(1.3, 0.0)])
    return union(bow, shaft, bits)


@reg
def hz_za_secret_keys():
    cv = Canvas(7118)
    cv.fill(vgrad('#7e8e7c', '#5a6a5a', 0.0, 0.75))
    # the blackboard of modular arithmetic
    cv.shape(rect(0.07, 0.06, 0.93, 0.5), '#8a6a44', bevel=0.008, gloss=0.25, shadow=0.45, outline=0.5)
    bd = rect(0.09, 0.08, 0.91, 0.48)
    cv.over('#26342e', bd)
    cv.add('#c8d0c8', bd * np.clip((noise(cv.rng, 6, 3) - 0.45) * 0.6, 0, 1) * 0.25)
    chalk = Z()
    cx_, cy_, r_ = 0.25, 0.27, 0.12
    chalk = union(chalk, ring(cx_, cy_, r_, r_, 0.004))
    pts = [(cx_ + r_ * math.cos(2 * math.pi * k / 12 - math.pi / 2), cy_ + r_ * math.sin(2 * math.pi * k / 12 - math.pi / 2)) for k in range(12)]
    chalk = union(chalk, ells([(x, y, 0.008, 0.008) for (x, y) in pts]))
    for (a, b) in ((0, 5), (5, 10), (10, 3), (3, 8)):
        p0, p1 = pts[a], pts[b]
        mx, my = (p0[0] + p1[0]) / 2 * 0.8 + cx_ * 0.2, (p0[1] + p1[1]) / 2 * 0.8 + cy_ * 0.2
        cc = bez(p0, (mx, my), p1, 14)
        chalk = union(chalk, line(cc, 0.0035))
        ex, ey = cc[-1]
        dx, dy = ex - cc[-3][0], ey - cc[-3][1]
        L_ = math.hypot(dx, dy) or 1.0
        dx, dy = dx / L_, dy / L_
        chalk = union(chalk, line([(ex - dx * 0.02 - dy * 0.012, ey - dy * 0.02 + dx * 0.012), (ex, ey), (ex - dx * 0.02 + dy * 0.012, ey - dy * 0.02 - dx * 0.012)], 0.0035))
    rows = []
    for i, y in enumerate((0.14, 0.21, 0.28, 0.35)):
        x = 0.44
        for j in range(4 + i % 2):
            L_ = 0.04 + 0.05 * ((i * 7 + j * 3) % 5) / 5.0
            rows.append([(x + L_ * t, y + 0.007 * math.sin(t * 19 + i + j)) for t in np.linspace(0, 1, 9)])
            if j % 2 == 0:
                rows.append([(x + L_ + 0.004, y - 0.022), (x + L_ + 0.012, y - 0.03), (x + L_ + 0.02, y - 0.022)])
            x += L_ + 0.03
            if x > 0.86:
                break
    for r in rows:
        chalk = union(chalk, line(r, 0.0035))
    chalk = union(chalk, ring(0.6, 0.28, 0.16, 0.03, 0.003), line([(0.44, 0.43), (0.62, 0.43)], 0.004))
    chalk = union(chalk, ring(0.74, 0.42, 0.012, 0.012, 0.003), line([(0.752, 0.42), (0.8, 0.42)], 0.003),
                  line([(0.79, 0.42), (0.79, 0.43)], 0.003), line([(0.78, 0.42), (0.78, 0.428)], 0.003))
    cv.over('#eef0e8', chalk * bd * np.clip(0.55 + noise(cv.rng, 120, 1) * 0.6, 0, 1))
    cv.shape(rect(0.07, 0.48, 0.93, 0.505), '#7a5a3a', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.5)
    cv.shape(rect(0.2, 0.47, 0.24, 0.482), '#f2f2ea', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
    # the mathematician
    sk = SK['fair']
    neck, hip = (0.5, 0.52), (0.5, 0.84)
    body(cv, neck, hip, 0.74, 1, arms=(None, None), legs=(None, None), cloth='#7a5a3a', skin=sk, head=(0.5, 0.43), sw=0.3)
    collar(cv, neck, 0.74, 0, 'tie', '#dce6ee', '#c8702a')
    cv.mul(poly([(0.45, 0.53), (0.5, 0.65), (0.47, 0.66)]), 0.25)
    cv.mul(poly([(0.55, 0.53), (0.5, 0.65), (0.53, 0.66)]), 0.25)
    hd(cv, 0.5, 0.43, 0.07, sk, d=0, expr='calm', hair='short', hairc='#3a2a1a', look=(0.7, 0.4))
    glasses(cv, 0.5, 0.43, 0.07, 0, kind='horn')
    cv.over('#3a2a1a', union(rect(0.427, 0.42, 0.437, 0.47), rect(0.563, 0.42, 0.573, 0.47)) * 0.8)
    # desk
    cv.shape(band(0.73, 1.2), vgrad('#9a7a50', '#6a4e30', 0.73, 1.0), bevel=0.008, gloss=0.25, shadow=0.5, outline=0.5)
    cv.mul(band(0.73, 1.2) * np.clip(np.sin((YN * 40 + noise(cv.rng, 8, 2) * 3) * 2 * math.pi) * 0.5, 0, 1), 0.12)
    # folder with the red stamp
    fd = rot(rect(0.09, 0.78, 0.37, 0.96), 5, 0.23, 0.87)
    cv.shape(rot(rect(0.11, 0.765, 0.19, 0.79), 5, 0.23, 0.87), '#d0b47a', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5, ow=0.003)
    cv.shape(fd, '#dcc08a', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.5)
    stp = rot(sub(rect(0.15, 0.82, 0.32, 0.88), rect(0.158, 0.828, 0.312, 0.872)), -10, 0.235, 0.85)
    bars = rot(union(rect(0.168, 0.836, 0.3, 0.846), rect(0.168, 0.854, 0.3, 0.864)), -10, 0.235, 0.85)
    cv.over('#c41e1e', union(stp, bars) * np.clip(0.6 + noise(cv.rng, 80, 1) * 0.5, 0, 1))
    # papers, mug, pencil
    for (x0, y0, a) in ((0.7, 0.77, -8), (0.73, 0.8, 6)):
        pm = rot(rect(x0, y0, x0 + 0.17, y0 + 0.13), a, x0 + 0.08, y0 + 0.06)
        cv.shape(pm, '#f6f4ec', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
        cv.over('#4a4a5a', pm * rot(lines([((x0 + 0.015, y0 + 0.025 + k * 0.02), (x0 + 0.15 - 0.03 * (k % 2), y0 + 0.025 + k * 0.02)) for k in range(5)], 0.0025), a, x0 + 0.08, y0 + 0.06) * 0.5)
    mug = union(rect(0.84, 0.69, 0.91, 0.78), ell(0.875, 0.78, 0.035, 0.01))
    cv.shape(ring(0.915, 0.735, 0.018, 0.022, 0.008), '#e07a2a', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(mug, '#e07a2a', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.5)
    cv.shape(ell(0.875, 0.69, 0.035, 0.01), '#3a2010', bevel=0.003, depth=-1, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    cv.shape(line([(0.4, 0.95), (0.5, 0.97)], 0.008), '#e8c030', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5, ow=0.003)
    # the padlock and its brass key, open to all
    cv.shape(sub(ell(0.52, 0.83, 0.045, 0.06), ell(0.52, 0.83, 0.03, 0.045)) * band(-1, 0.84), '#c8ccd4', bevel=0.006, gloss=0.8, shadow=0.35, outline=0.55)
    lk = rrect(0.455, 0.83, 0.585, 0.96, 0.02)
    cv.shape(lk, hgrad('#f0c858', '#a87818', 0.455, 0.585), bevel=0.015, gloss=0.7, shadow=0.45, outline=0.55)
    cv.over('#1e1408', union(ell(0.52, 0.875, 0.012), poly([(0.512, 0.878), (0.528, 0.878), (0.524, 0.91), (0.516, 0.91)])))
    km = key_m(0.64, 0.9, 0.045, -12)
    cv.shape(km, '#e0b040', bevel=0.005, gloss=0.8, shadow=0.4, outline=0.55, ow=0.004)
    # his arms: one resting on the folder, one fist hiding the other key
    sb_, sf_ = shoulders(neck, hip, 0.74, 1, sw=0.3)
    arm_draw(cv, [sb_, (0.36, 0.7), (0.33, 0.8)], 0.74, sk, '#7a5a3a', sleeve=0.82)
    km2 = key_m(0.685, 0.6, 0.03, -80)
    cv.shape(km2 * band(-1, 0.625), '#d8dce4', bevel=0.003, gloss=0.9, shadow=0.2, outline=0.55, ow=0.003)
    arm_draw(cv, [sf_, (0.67, 0.76), (0.68, 0.65)], 0.74, sk, '#7a5a3a', sleeve=0.86)
    fist = union(ellp(0.682, 0.645, 0.03, 0.026, -10), ellp(0.66, 0.65, 0.012, 0.022, 0))
    cv.shape(fist, sk, bevel=0.012, gloss=0.25, shadow=0.25, outline=0.55, ow=0.004)
    cv.mul(fist * lines([((0.67, 0.632 + k * 0.012), (0.705, 0.632 + k * 0.012)) for k in range(3)], 0.0025), 0.3)
    sparkles(cv, 2, 0.685, 0.6, 0.69, 0.605, '#ffffff', 0.004, 0.006, a=1.0, glow=0.7)
    return fin(cv)


# ============================================================== 19. A BURGER FROM A DISH
def tv_camera(cv, x, y, s, d=1):
    f = lambda u: x + d * u * s
    col = '#2a2c34'
    ped = union(rect(x - 0.02 * s, y + 0.06 * s, x + 0.02 * s, y + 0.5 * s), poly([(f(-0.18), y + 0.58 * s), (f(0.18), y + 0.58 * s), (f(0.04), y + 0.48 * s), (f(-0.04), y + 0.48 * s)]))
    cv.shape(ped, '#3a3c44', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    bx = rrect(min(f(-0.16), f(0.1)), y - 0.07 * s, max(f(-0.16), f(0.1)), y + 0.07 * s, 0.01)
    cv.shape(bx, col, bevel=0.008, gloss=0.4, shadow=0.35, outline=0.5)
    lens = rect(min(f(0.1), f(0.24)), y - 0.045 * s, max(f(0.1), f(0.24)), y + 0.045 * s)
    cv.shape(lens, '#1a1a20', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    cv.shape(ell(f(0.245), y, 0.012 * s / 0.3, 0.05 * s), '#3a5a8a', bevel=0.003, gloss=0.8, shadow=0, outline=0.5, ow=0.003)
    cv.shape(rrect(min(f(-0.12), f(0.02)), y - 0.13 * s, max(f(-0.12), f(0.02)), y - 0.07 * s, 0.006), '#34363e', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(line([(f(-0.16), y + 0.02 * s), (f(-0.32), y + 0.12 * s)], 0.012 * s / 0.3), '#4a4c54', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    cv.glow(ell(f(0.08), y - 0.1 * s, 0.006), '#ff3030', 0.015, 0.9)
    cv.add('#ff4040', ell(f(0.08), y - 0.1 * s, 0.005) * 0.9)
    return union(ped, bx, lens)


@reg
def hz_za_lab_burger():
    cv = Canvas(7119)
    cv.fill(vgrad('#14161e', '#2a2c38', 0.0, 0.65))
    # lighting truss with spotlights and their cones
    cv.shape(band(0.08, 0.1), '#3a3c44', bevel=0.004, gloss=0.4, shadow=0.4, outline=0.5)
    for x in (0.22, 0.5, 0.78):
        cone = poly([(x - 0.03, 0.16), (x + 0.03, 0.16), (x + 0.2, 0.75), (x - 0.2, 0.75)])
        cv.add('#fff4e0', blur(cone, 0.03) * vmask(0.9, 0.1) * 0.12)
        cv.shape(union(rect(x - 0.035, 0.1, x + 0.035, 0.16), ell(x, 0.16, 0.035, 0.012)), '#24262c', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5)
        cv.add('#fffbe8', ell(x, 0.162, 0.028, 0.009) * 0.95)
        cv.glow(ell(x, 0.162, 0.03, 0.01), '#fff4d8', 0.03, 0.7)
    # TV cameras in the dark
    for (x, d_) in ((0.1, 1), (0.9, -1)):
        m = tv_camera(cv, x, 0.36, 0.38, d_)
        rim(cv, m, '#9ab8e8', -d_ * 1.0, -0.5, 0.35, 0.006)
    # back wall of the kitchen set: white tiles
    cv.over(vgrad('#e8ecee', '#c8ced2', 0.42, 0.64), rect(0.18, 0.42, 0.82, 0.64))
    cv.mul(rect(0.18, 0.42, 0.82, 0.64) * lines([((0.18, y), (0.82, y)) for y in np.arange(0.44, 0.64, 0.035)] + [((x, 0.42), (x, 0.64)) for x in np.arange(0.2, 0.82, 0.05)], 0.002), 0.15)
    # the two tasters with forks
    sa = SK['fair']
    ab = body(cv, (0.27, 0.43), (0.27, 0.69), 0.56, 1, arms=([(0.22, 0.56), (0.25, 0.64)], [(0.36, 0.55), (0.37, 0.45)]), legs=(None, None),
              cloth='#2a7a8a', skin=sa, head=(0.275, 0.36), sleeve=0.75)
    hd(cv, 0.278, 0.36, 0.055, sa, d=1, expr='hope', hair='long', hairc='#6a3a1a', look=(1, 0.3))
    cv.shape(union(line([(0.37, 0.45), (0.373, 0.36)], 0.006), *[line([(0.367 + 0.004 * k, 0.36), (0.367 + 0.004 * k, 0.335)], 0.0025) for k in range(3)]),
             '#d8dce4', bevel=0.002, gloss=0.8, shadow=0.2, outline=0.5, ow=0.003)
    hand(cv, 0.37, 0.45, 0.017, sa)
    sb_ = SK['olive']
    bb = body(cv, (0.74, 0.42), (0.74, 0.68), 0.58, -1, arms=([(0.79, 0.56), (0.76, 0.64)], [(0.65, 0.55), (0.635, 0.44)]), legs=(None, None),
              cloth='#2a3450', skin=sb_, head=(0.735, 0.35), sleeve=0.75)
    collar(cv, (0.74, 0.42), 0.58, -1, 'tie', '#eef0f2', '#2a3450')
    hd(cv, 0.733, 0.35, 0.057, sb_, d=-1, expr='puzzled', hair='short', hairc='#9a948a', look=(0.6, 0.2), blush=0.2)
    glasses(cv, 0.733, 0.35, 0.057, -1)
    cv.shape(union(line([(0.635, 0.44), (0.632, 0.35)], 0.006), *[line([(0.628 + 0.004 * k, 0.35), (0.628 + 0.004 * k, 0.325)], 0.0025) for k in range(3)]),
             '#d8dce4', bevel=0.002, gloss=0.8, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(ellp(0.632, 0.318, 0.012, 0.009), '#7a4424', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.5, ow=0.003)
    hand(cv, 0.635, 0.44, 0.017, sb_)
    # counter: white top, brushed steel front
    top = poly([(0.0, 0.63), (1.0, 0.63), (1.06, 0.75), (-0.06, 0.75)])
    cv.shape(top, vgrad('#f4f6f8', '#d8dce0', 0.63, 0.75), bevel=0.006, gloss=0.4, shadow=0.45, outline=0.5)
    cv.shape(band(0.75, 1.2), vgrad('#c0c8d0', '#7a828c', 0.75, 1.0), bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5)
    cv.img = np.clip(cv.img + np.sin(YN * 900 + noise(cv.rng, 30, 1) * 8)[..., None] * 0.02 * band(0.75, 1.2)[..., None], 0, 1)
    # the frying pan and the burger
    cv.shape(ell(0.4, 0.72, 0.15, 0.035), '#141416', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(line([(0.26, 0.725), (0.08, 0.79)], 0.022), '#1e1e22', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.55)
    pan = ell(0.4, 0.705, 0.165, 0.058)
    cv.shape(pan, '#3a3a40', bevel=0.012, gloss=0.6, shadow=0.4, outline=0.55)
    cv.shape(ell(0.4, 0.705, 0.145, 0.047), '#26262a', bevel=0.008, depth=-1, gloss=0.3, shadow=0, outline=0.4)
    cv.add('#ffcf80', ell(0.4, 0.705, 0.13, 0.04) * np.clip((noise(cv.rng, 50, 1) - 0.55) * 4, 0, 1) * 0.35)
    pt = union(ell(0.4, 0.695, 0.08, 0.03), rect(0.32, 0.68, 0.48, 0.695), ell(0.4, 0.68, 0.08, 0.03))
    cv.shape(pt, '#7a4422', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.55)
    crust = ell(0.4, 0.68, 0.075, 0.026)
    cv.over('#5a2e16', crust * np.clip((noise(cv.rng, 70, 2) - 0.45) * 3, 0, 1) * 0.8)
    cv.add('#ffcf90', crust * np.clip((noise(cv.rng, 90, 1) - 0.6) * 4, 0, 1) * 0.4)
    cv.glow(pt, '#ffa850', 0.04, 0.45)
    steam(cv, 0.4, 0.66, 0.2, n=3, w=0.012, a=0.5, spread=0.035, col='#ffffff')
    sparkles(cv, 12, 0.27, 0.62, 0.53, 0.7, '#fff2c8', 0.002, 0.005, a=1.0, glow=0.6)
    # the petri dish of grown muscle
    cv.shape(ell(0.76, 0.71, 0.1, 0.034), '#e8f0f4', bevel=0.004, gloss=0.8, shadow=0.35, outline=0.5)
    cv.over('#f0c8cc', ell(0.76, 0.708, 0.088, 0.027) * 0.6)
    st = Z()
    for k in range(7):
        y0 = 0.692 + k * 0.006
        st = union(st, line([(0.69 + 0.02 * t * 7, y0 + 0.004 * math.sin(t * 9 + k)) for t in np.linspace(0, 1, 10)], 0.0035))
    st = st * ell(0.76, 0.708, 0.085, 0.026)
    cv.shape(st, '#ec7088', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.002)
    cv.add('#ffffff', ring(0.76, 0.71, 0.097, 0.031, 0.003) * band(0.67, 0.71) * 0.6)
    return fin(cv)


# ============================================================== 20. HALF A GRAIN OF RICE
NEON = ['#ff3a8a', '#3affd0', '#ffd23a', '#5a8aff', '#ff7a2a', '#c05aff', '#4aff5a', '#ff4aff', '#3ad0ff', '#ffa0a0', '#a0ff3a', '#ff5050']


@reg
def hz_za_cubic_millimetre():
    cv = Canvas(7120)
    cv.fill(rgrad(0.5, 0.42, 0.8, '#0c1022', '#020308'))
    grid = lines([((x, 0.0), (x, 1.0)) for x in np.arange(XMIN, XMAX, 0.05)] + [((XMIN, y), (XMAX, y)) for y in np.arange(0.0, 1.0, 0.05)], 0.0015)
    cv.add('#3050c0', grid * 0.05)
    # wireframe of the tiny cube
    fx0, fy0, fx1, fy1, ox, oy = 0.26, 0.26, 0.66, 0.66, 0.1, -0.09
    fr = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
    bk = [(x + ox, y + oy) for (x, y) in fr]
    edges = [(fr[i], fr[(i + 1) % 4]) for i in range(4)] + [(bk[i], bk[(i + 1) % 4]) for i in range(4)] + [(fr[i], bk[i]) for i in range(4)]
    cv.add('#60c8ff', lines(edges, 0.0025) * 0.35)
    rng = cv.rng
    for i in range(20):
        col = NEON[i % len(NEON)]
        sx = fx0 + 0.03 + rng.random() * (fx1 - fx0 + ox - 0.06)
        sy = fy0 + oy + 0.03 + rng.random() * (fy1 - fy0 - oy - 0.06)
        segs = []

        def grow(x, y, a, L, depth):
            n = 4
            for _ in range(n):
                a += rng.normal(0, 0.35)
                nx_, ny_ = x + L / n * math.cos(a), y + L / n * math.sin(a)
                segs.append(((x, y), (nx_, ny_)))
                x, y = nx_, ny_
            if depth > 0:
                for sgn in (-1, 1):
                    if rng.random() < 0.85:
                        grow(x, y, a + sgn * (0.4 + 0.4 * rng.random()), L * 0.7, depth - 1)

        for k in range(4 + int(rng.integers(0, 3))):
            grow(sx, sy, rng.random() * 2 * math.pi, 0.05 + 0.03 * rng.random(), 2)
        ax, ay, aa = sx, sy, rng.random() * 2 * math.pi
        for _ in range(30):
            aa += rng.normal(0, 0.18)
            nx_, ny_ = ax + 0.012 * math.cos(aa), ay + 0.012 * math.sin(aa)
            segs.append(((ax, ay), (nx_, ny_)))
            ax, ay = nx_, ny_
        far = (i % 3 == 0)
        m = lines(segs, 0.0035 if far else 0.0045)
        k_ = 0.45 if far else 1.0
        cv.glow(m, col, 0.006, 0.7 * k_)
        cv.add(col, m * 0.9 * k_)
        so = ell(sx, sy, 0.012 if not far else 0.009)
        cv.glow(so, col, 0.012, 0.9 * k_)
        cv.add(lighten(col, 0.5), so * k_)
    # the gloved hand holding the resin block
    bx, by, bs = 0.61, 0.8, 0.05
    cv.glow(ell(bx, by, bs * 1.2), '#ffe08a', 0.04, 0.5)
    tp = poly([(bx - bs, by - bs * 0.4), (bx, by - bs * 0.78), (bx + bs, by - bs * 0.4), (bx, by - bs * 0.02)])
    lf = poly([(bx - bs, by - bs * 0.4), (bx, by - bs * 0.02), (bx, by + bs * 0.78), (bx - bs, by + bs * 0.38)])
    rt = poly([(bx, by - bs * 0.02), (bx + bs, by - bs * 0.4), (bx + bs, by + bs * 0.38), (bx, by + bs * 0.78)])
    for (m, c) in ((lf, '#e0b858'), (rt, '#b88a34'), (tp, '#f6e09a')):
        cv.shape(m, c, bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#4a2a1a', blur(ell(bx - 0.006, by + 0.004, 0.009, 0.007), 0.002) * 0.85)
    cv.add('#fff6d0', line([(bx - bs + 0.004, by - bs * 0.38), (bx, by - bs * 0.75)], 0.003) * 0.8)
    gl = '#4a7ad8'
    palm = spoly([(1.02, 0.82), (0.88, 0.79), (0.77, 0.84), (0.72, 0.95), (0.74, 1.05), (1.05, 1.05)], 4)
    cv.shape(palm, gl, bevel=0.03, gloss=0.5, shadow=0.4, outline=0.55)
    for (y, x) in ((0.86, 0.9), (0.9, 0.88)):
        cv.shape(sline([(x + 0.06, y - 0.02), (x - 0.02, y), (x - 0.03, y + 0.04)], 0.036), darken(gl, 0.1), bevel=0.012, gloss=0.5, shadow=0.25, outline=0.55)
    thumb = sline([(0.79, 0.97), (0.7, 0.9), (0.632, 0.855)], 0.042)
    cv.shape(thumb, gl, bevel=0.015, gloss=0.55, shadow=0.35, outline=0.55)
    index = sline([(0.85, 0.82), (0.74, 0.77), (0.64, 0.755)], 0.038)
    cv.shape(index, lighten(gl, 0.05), bevel=0.015, gloss=0.55, shadow=0.35, outline=0.55)
    rim(cv, union(palm, thumb, index), '#ff60c0', -0.8, -0.6, 0.45, 0.006)
    rim(cv, union(thumb, index), '#60e0ff', 0.2, -1.0, 0.35, 0.005)
    return fin(cv, vig=0.35)


# ============================================================== 21. LIGHTHOUSES AMONG THE STARS
@reg
def hz_za_pulsar_fix():
    cv = Canvas(7121)
    K.space(cv, '#04060e', nstars=120)
    K.planet(cv, 0.22, 0.3, 0.05, 'saturn')
    cv.mul(ell(0.22, 0.3, 0.14), 0.25)
    pulsars = [(0.14, 0.8, '#40e0ff'), (0.85, 0.17, '#ff60d0'), (0.86, 0.83, '#70ff70'), (0.52, 0.12, '#ffc040')]
    cx, cy, L, r = 0.52, 0.56, 0.42, 0.048
    ang = 24.0
    ax, ay = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    nx, ny = -math.sin(math.radians(ang)), -math.cos(math.radians(ang))
    tcx, tcy = cx + ax * 0.08 + nx * (r + 0.02), cy + ay * 0.08 + ny * (r + 0.02)
    apx, apy = tcx + ax * 0.1, tcy + ay * 0.1
    for (px, py, col) in pulsars:
        lm = line([(apx, apy), (px, py)], 0.003)
        cv.glow(lm, col, 0.004, 0.4)
        cv.add(col, lm * 0.6)
        cv.glow(ell(px, py, 0.008), '#dceaff', 0.04, 1.0)
        cv.add('#ffffff', ell(px, py, 0.006))
        sp = union(line([(px - 0.06, py), (px + 0.06, py)], 0.003), line([(px, py - 0.06), (px, py + 0.06)], 0.003))
        cv.add('#cfe4ff', blur(sp, 0.002) * rmask(px, py, 0.06) * 1.2)
        for (rr, a_) in ((0.025, 0.35), (0.045, 0.18)):
            cv.add('#b8d8ff', ring(px, py, rr, rr, 0.0025) * a_)
    # the cylindrical cargo ship with its X-ray telescope
    R_ = lambda m: rot(m, ang, cx, cy)
    eng = R_(poly([(cx - L / 2, cy - r * 0.6), (cx - L / 2 - 0.05, cy - r * 0.9), (cx - L / 2 - 0.05, cy + r * 0.9), (cx - L / 2, cy + r * 0.6)]))
    cv.shape(eng, '#5a5a62', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    ex, ey = cx - ax * (L / 2 + 0.055), cy - ay * (L / 2 + 0.055)
    cv.glow(ell(ex, ey, 0.02), '#9fd8ff', 0.025, 0.6)
    fins = R_(union(rect(cx - 0.12, cy + r, cx - 0.02, cy + r + 0.06), rect(cx - 0.12, cy - r - 0.0, cx - 0.02, cy - r + 0.0)))
    cv.shape(fins, '#7a3a2a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    cv.mul(fins * R_(lines([((cx - 0.12 + 0.02 * k, cy + r), (cx - 0.12 + 0.02 * k, cy + r + 0.06)) for k in range(1, 5)], 0.002)), 0.4)
    hull = R_(rrect(cx - L / 2, cy - r, cx + L / 2, cy + r, r * 0.6))
    cv.shape(hull, agrad('#f2eee6', '#4e4a46', 66 + 90), bevel=0.03, gloss=0.5, shadow=0.4, outline=0.6)
    cv.mul(hull * R_(lines([((x, cy - r), (x, cy + r)) for x in np.arange(cx - L / 2 + 0.06, cx + L / 2, 0.07)], 0.003)), 0.35)
    cv.over('#c8a040', hull * R_(rect(cx + L / 2 - 0.05, cy - r, cx + L / 2 - 0.04, cy + r)) * 0.8)
    tb = rot(rrect(tcx - 0.1, tcy - 0.017, tcx + 0.1, tcy + 0.017, 0.008), ang, tcx, tcy)
    cv.shape(rot(rect(tcx - 0.04, tcy, tcx - 0.03, tcy + 0.04), ang, tcx, tcy), '#6a6a72', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(tb, agrad('#e8e8f0', '#5a5a66', 66 + 90), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    cv.shape(ellp(apx, apy, 0.008, 0.018, -ang), '#d8a838', bevel=0.004, gloss=0.7, shadow=0, outline=0.5, ow=0.003)
    cv.over('#141418', ellp(apx, apy, 0.004, 0.011, -ang) * 0.9)
    for t in (-0.15, -0.05, 0.05, 0.15):
        lx_, ly_ = cx + ax * t - nx * r * 0.7, cy + ay * t - ny * r * 0.7
        cv.glow(ell(lx_, ly_, 0.006), '#ffb040', 0.015, 0.9)
        cv.add('#ffe0a0', ell(lx_, ly_, 0.004))
    fx_, fy_ = cx + ax * (L / 2 - 0.02), cy + ay * (L / 2 - 0.02)
    cv.glow(ell(fx_, fy_, 0.006), '#ffb040', 0.02, 0.9)
    return fin(cv)


# ============================================================== render + contact sheets
def _sheets(prefix='r7_za', per=8):
    from PIL import Image, ImageDraw
    import paint
    here = os.path.dirname(os.path.abspath(__file__))
    od = os.path.join(here, 'out', 'event')
    ids = [k for k in ICONS if os.path.exists(os.path.join(od, k + '.png'))]
    outs = []
    for si in range(0, len(ids), per):
        chunk = ids[si:si + per]
        sh = Image.new('RGB', (4 * 264 + 8, 2 * 280 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            im = Image.open(os.path.join(od, k + '.png')).convert('RGB')
            x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
            sh.paste(im, (x, y))
            d.text((x, y + 260), k[:40], fill=(220, 220, 220))
        p = os.path.join(here, 'out', '%s_event_%d.png' % (prefix, si // per + 1))
        sh.save(p)
        outs.append(p)
    for p in outs:
        print(p)


if __name__ == '__main__':
    from sheet import run
    import paint
    run('icons_r7_za', 'r7_za_all', procs=int(os.environ.get('ZA_PROCS', '3')))
    if paint.MODE == 'event':
        _sheets()
    print('ZA_RENDER_DONE')
