"""Horizons round 5 "Epics", batch SR: the 14 World Race TROPHIES (64 px icons only).

Each trophy exists once in the whole world and goes to the civilization that won the race. They read as one set:
the same golden trophy treatment - a warm radiant glory behind the object, gold glints on it, a warm key light from
the top-left - with a different object, palette and setting each. Finish: fin(cv, 'gold') - gold frame, no badge
(the star badge belongs to wonders and to the saga crowns).

Render:  PAINT_MODE=icon python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X

ICONS = {}


# ============================================================== batched mask helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(min(x0, x1)), min(y0, y1) * U, _P._px(max(x0, x1)), max(y0, y1) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6, caps=True):
    """Many polylines of one width in one mask (round caps and joints)."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    r = w * U / 2.0
    for seg in ls:
        P = _P._p(list(seg))
        d.line(P, fill=255, width=ww, joint='curve')
        if caps:
            for (x, y) in (P[0], P[-1]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def polys(ps, soft=0.6):
    im, d = _P._new()
    for pts in ps:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def vmask(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


def hmask(x0, x1):
    return np.clip((XN - x0) / (x1 - x0), 0, 1)


def dist(cx, cy):
    return np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)


def bez(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def bez3(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def tf(pts, cx, cy, s, ang=0.0, sx=1.0):
    """Scale (s, x mirrored by sx), rotate (deg, CCW on screen) and move a list of unit points."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for (x, y) in pts:
        x, y = x * s * sx, y * s
        out.append((cx + x * ca + y * sa, cy - x * sa + y * ca))
    return out


def rim(cv, m, col, lx, ly, a=0.6, w=0.006):
    """Light the edge of mask m that faces direction (lx, ly)."""
    cv.add(col, np.clip(sub(m, shift(m, -lx * w, -ly * w)), 0, 1) * a)


def textured(cv, col, scale=8, amt=0.25, octaves=3):
    n = noise(cv.rng, scale, octaves)
    return np.clip(full3(col) * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def cyl(x0, x1, light, dark, lit=-0.55, amb=0.12, spec='#ffffff', ks=0.45, sp=24):
    """Colour field of a vertical cylinder spanning x0..x1, lit from the side given by `lit` (radians, <0 = left)."""
    t = np.clip((XN - x0) / max(1e-6, x1 - x0), 0, 1) * 2 - 1
    th = np.arcsin(np.clip(t, -0.999, 0.999))
    i = np.clip(np.cos(th - lit), 0, 1)
    col = C(dark) + (C(light) - C(dark)) * (amb + (1 - amb) * i)[..., None]
    s = np.clip(np.cos(th - lit * 0.5), 0, 1) ** sp * ks
    return np.clip(col + C(spec) * s[..., None], 0, 1)


def flipm(m, yaxis):
    """Mirror a mask vertically about the normalised height yaxis (for reflections)."""
    ra = yaxis * (U - 1)
    rows = np.arange(H)
    src = np.round(2 * ra - rows).astype(int)
    ok = (src >= 0) & (src < H)
    out = np.zeros_like(m)
    out[ok] = m[src[ok]]
    return out


def persp(q, u, v, k):
    """Point (u, v) of a trapezoid q = [back-left, back-right, front-right, front-left] (back edge narrower) in true
    perspective; k = front width / back width."""
    (blx, bly), (brx, bry), (frx, fry), (flx, fly) = q
    z = k + (1 - k) * v
    t = (1.0 / z - 1.0 / k) / (1 - 1.0 / k) if k != 1 else v
    tx, ty = blx + (brx - blx) * u, bly + (bry - bly) * u
    bx, by = flx + (frx - flx) * u, fly + (fry - fly) * u
    return (tx + (bx - tx) * t, ty + (by - ty) * t)


# ============================================================== the trophy treatment
GOLD_HI = '#fff3c4'
GOLD_MID = '#e9b84a'
GOLD_LO = '#7c4c12'


def glory(cv, cx, cy, r=0.6, col='#ffd77a', n=16, rays=0.3, halo=0.55, power=1.6, rot0=0.0):
    """The radiant golden glory behind every trophy: a warm halo plus soft rays."""
    d = dist(cx, cy)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** power * halo)
    if rays:
        ang = np.arctan2(YN - cy, XN - cx) + rot0
        rm = np.clip(np.cos(ang * n) * 1.7 - 0.45, 0, 1).astype(np.float32)
        rm = ndi.gaussian_filter(rm, 0.9 * U / 384.0)
        fade = np.clip(1 - d / (r * 1.3), 0, 1) ** 1.1 * np.clip(d / (r * 0.12), 0, 1)
        cv.add(lighten(col, 0.35), rm * fade * rays)


def sparkle(cv, x, y, s, col='#fff8dc', a=1.0):
    """Four-point gold glint."""
    m = union(poly([(x - s, y), (x, y - s * 0.14), (x + s, y), (x, y + s * 0.14)], soft=1.0),
              poly([(x, y - s), (x + s * 0.14, y), (x, y + s), (x - s * 0.14, y)], soft=1.0))
    cv.glow(ell(x, y, s * 0.3), col, s * 0.5, 0.8 * a)
    cv.add(col, m * a)


def warm_key(cv, a=0.12, col='#ffcf80'):
    """Warm top-left key light over the whole scene."""
    cv.add(col, np.clip(1.15 - (XN * 0.6 + YN * 0.9), 0, 1) * a)


def gold_fill(cx, cy, r):
    return rgrad(cx, cy, r, GOLD_HI, GOLD_LO, 1.1)


def wedge(cx, cy, a_deg, r0, r1, w0, w1):
    """Tapered ray polygon pointing at angle a_deg (clockwise from +x) from radius r0 to r1."""
    a = math.radians(a_deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    return [(cx + ux * r0 + nx * w0, cy + uy * r0 + ny * w0), (cx + ux * r1 + nx * w1, cy + uy * r1 + ny * w1),
            (cx + ux * r1 - nx * w1, cy + uy * r1 - ny * w1), (cx + ux * r0 - nx * w0, cy + uy * r0 - ny * w0)]


# ============================================================== 1. Stele of the Southern Sun
def ship_mask(cx, wl, s, sail=True):
    """Ancient sailing ship (side view, bow to the right): hull, mast, yard and, optionally, a square sail."""
    hull = poly([(cx - s * 0.54, wl - s * 0.34), (cx - s * 0.46, wl - s * 0.20), (cx - s * 0.36, wl - s * 0.12),
                 (cx + s * 0.34, wl - s * 0.12), (cx + s * 0.46, wl - s * 0.20), (cx + s * 0.52, wl - s * 0.32),
                 (cx + s * 0.57, wl - s * 0.30), (cx + s * 0.42, wl + s * 0.05), (cx - s * 0.38, wl + s * 0.05)])
    m = union(hull, rect(cx - s * 0.022, wl - s * 0.92, cx + s * 0.022, wl - s * 0.10),
              rect(cx - s * 0.30, wl - s * 0.88, cx + s * 0.30, wl - s * 0.83))
    if sail:
        m = union(m, poly([(cx - s * 0.28, wl - s * 0.85), (cx + s * 0.28, wl - s * 0.85), (cx + s * 0.25, wl - s * 0.46),
                           (cx, wl - s * 0.40), (cx - s * 0.25, wl - s * 0.46)]))
    return m


def relief_ship_mask(cx, wl, s):
    """Carved ship for the stele: deep crescent hull with high curled posts, mast, yard, billowing sail, oars."""
    hull = poly([(cx - s * 0.55, wl - s * 0.40), (cx - s * 0.47, wl - s * 0.36), (cx - s * 0.40, wl - s * 0.17),
                 (cx - s * 0.30, wl - s * 0.11), (cx + s * 0.30, wl - s * 0.11), (cx + s * 0.40, wl - s * 0.17),
                 (cx + s * 0.49, wl - s * 0.38), (cx + s * 0.57, wl - s * 0.42), (cx + s * 0.55, wl - s * 0.30),
                 (cx + s * 0.44, wl - s * 0.02), (cx + s * 0.30, wl + s * 0.08), (cx - s * 0.30, wl + s * 0.08),
                 (cx - s * 0.44, wl - s * 0.02), (cx - s * 0.54, wl - s * 0.28)])
    m = union(hull, rect(cx - s * 0.026, wl - s * 0.95, cx + s * 0.026, wl - s * 0.10),
              rect(cx - s * 0.35, wl - s * 0.93, cx + s * 0.35, wl - s * 0.87),
              poly([(cx - s * 0.32, wl - s * 0.88), (cx + s * 0.32, wl - s * 0.88), (cx + s * 0.30, wl - s * 0.50),
                    (cx + s * 0.15, wl - s * 0.45), (cx, wl - s * 0.44), (cx - s * 0.15, wl - s * 0.45), (cx - s * 0.30, wl - s * 0.50)]),
              lines([[(cx + k * s * 0.12, wl + s * 0.04), (cx + k * s * 0.12 - s * 0.07, wl + s * 0.20)] for k in (-2, -1, 0, 1, 2)],
                    s * 0.035))
    return m


def galley(cv, cx, wl, s, hull='#6a4228', sail='#efe4c8'):
    """A moored ship with its sail furled on the yard."""
    cv.mul(ell(cx, wl + s * 0.06, s * 0.5, s * 0.04, soft=3.0), 0.3)
    cv.shape(ship_mask(cx, wl, s, sail=False), hull, bevel=0.008, gloss=0.15, shadow=0.1, outline=0.45, ow=0.006)
    cv.shape(rrect(cx - s * 0.29, wl - s * 0.87, cx + s * 0.29, wl - s * 0.77, s * 0.04), sail, bevel=0.008, gloss=0.2,
             shadow=0.1, outline=0.4, ow=0.005)
    cv.over(lighten(hull, 0.35), rect(cx - s * 0.36, wl - s * 0.125, cx + s * 0.34, wl - s * 0.10) * 0.7)


def quay(cv, top, col='#d6bb8c'):
    """Stone quay paving from y = top to the bottom, coursing that widens towards the viewer."""
    m = band(top, 1.02)
    cv.over(textured(cv, col, 10, 0.24), m)
    cv.mul(m * vmask(top, 1.0), 0.3)
    ys = [top + 0.02, top + 0.055, top + 0.10, top + 0.16, top + 0.24]
    js = []
    for i, y in enumerate(ys):
        js.append(((XMIN - 0.1, y), (XMAX + 0.1, y)))
        if i + 1 < len(ys):
            step = 0.07 + 0.05 * i
            x = XMIN - 0.1 + (step / 2 if i % 2 else 0.0)
            while x < XMAX + 0.1:
                js.append(((x, y), (x, ys[i + 1])))
                x += step
    cv.mul(lines(js, 0.004, caps=False) * m, 0.3)
    cv.shape(band(top - 0.014, top + 0.02), lighten(col, 0.1), bevel=0.008, gloss=0.2, shadow=0.35, outline=0.4)


def hz_stele_of_the_southern_sun():
    cv = Canvas(5101)
    hz = 0.58
    cv.fill(vgrad('#3a7cc6', '#d9e8ee', 0.0, hz))
    glory(cv, 0.5, 0.31, r=0.62, col='#ffe08a', n=14, rays=0.32, halo=0.6)
    coast = poly([(XMIN - 0.1, hz + 0.004), (XMIN - 0.1, hz - 0.026), (0.05, hz - 0.034), (0.16, hz - 0.022),
                  (0.25, hz - 0.008), (0.30, hz + 0.004)], soft=1.2)
    cv.over('#93a9b8', coast * 0.9)
    K.sea(cv, '#2a70b4', horizon=hz, waves=0.45)
    galley(cv, 0.815, hz + 0.09, 0.24)
    quay(cv, 0.80)
    # the stele on its step
    sand = '#d9a95e'
    cv.shape(rect(0.29, 0.815, 0.71, 0.885), textured(cv, darken(sand, 0.14), 10, 0.2), bevel=0.014, gloss=0.12,
             shadow=0.45, sh_off=(0.02, 0.012))
    st = union(rect(0.34, 0.27, 0.66, 0.83), ell(0.5, 0.27, 0.16, 0.12) * band(-1, 0.275))
    cv.shape(st, textured(cv, sand, 11, 0.22), bevel=0.03, depth=1.2, gloss=0.15, shadow=0.45, sh_off=(0.024, 0.012),
             sh_blur=0.025)
    rim(cv, st, '#fff1c8', -1, -0.4, a=0.5, w=0.008)
    # carving: a gilded sun disc with long rays ...
    scx, scy, sr = 0.5, 0.315, 0.062
    rays = polys([wedge(scx, scy, i * 22.5 + 11.25, sr * 1.22, sr * (2.1 if i % 2 else 1.65), 0.010, 0.003) for i in range(16)])
    cv.shape(rays, '#e8b440', bevel=0.005, gloss=0.6, shadow=0.25, outline=0.35, ow=0.005, sh_off=(0.004, 0.006),
             sh_blur=0.006)
    disc = ell(scx, scy, sr)
    cv.glow(disc, '#ffd25a', 0.03, 0.6)
    cv.shape(disc, gold_fill(scx - 0.02, scy - 0.025, 0.11), bevel=0.022, depth=1.3, gloss=0.8, shadow=0.3, outline=0.4,
             sh_off=(0.005, 0.008), sh_blur=0.008)
    # ... and below it a ship under sail, in deep sunk relief, on two carved waves
    shp = relief_ship_mask(0.5, 0.70, 0.24)
    cv.shape(shp, darken(sand, 0.55), bevel=0.006, depth=-1.2, gloss=0.0, shadow=0, outline=0.4, ow=0.005, grad=0)
    rim(cv, shp, '#fff0c8', 0.7, 0.7, a=0.45, w=0.006)
    wv = lines([[(0.385 + 0.025 * i, 0.765 + (0.008 if i % 2 else 0.0)) for i in range(10)],
                [(0.3975 + 0.025 * i, 0.792 + (0.008 if i % 2 else 0.0)) for i in range(9)]], 0.006)
    cv.shape(wv * st, darken(sand, 0.4), bevel=0.003, depth=-1, gloss=0, shadow=0, outline=0.25, ow=0.004, grad=0)
    # a garland of flowers at the foot
    gp = bez((0.29, 0.905), (0.5, 0.955), (0.71, 0.905), 16)
    cv.shape(lines([gp], 0.026), '#3f7f3a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.4, ow=0.005)
    cols = ['#e8442c', '#f6c43a', '#f6f0e6', '#e86a9a']
    cv.shape(ells([(x, y - 0.004, 0.017, 0.017) for (x, y) in gp[::2]]), '#f6f0e6', bevel=0.008, gloss=0.4, shadow=0.15,
             outline=0.35, ow=0.004)
    for i, (x, y) in enumerate(gp[::2]):
        cv.over(cols[i % 4], ell(x, y - 0.004, 0.014) * 0.9)
    sparkle(cv, scx - 0.024, scy - 0.028, 0.05)
    warm_key(cv, 0.1)
    return fin(cv, 'gold')


# ============================================================== 2. The Golden Milestone
def hz_golden_milestone():
    cv = Canvas(5102)
    vy = 0.56
    cv.fill(vgrad('#2a6abf', '#c6dff0', 0.0, vy + 0.02))
    glory(cv, 0.5, 0.20, r=0.62, col='#fff0b0', n=16, rays=0.28, halo=0.5)
    floor = band(vy, 1.02)
    cv.over(textured(cv, '#e6dabf', 12, 0.16), floor)
    cv.mul(floor * vmask(vy, 1.0), 0.18)
    cv.over('#f4ead2', floor * np.clip(1 - (YN - vy) / 0.08, 0, 1) * 0.6)
    # colonnades on both sides, converging on the far end of the forum
    near, far = 0.9, 6.0
    for sd in (-1, 1):
        wall = poly([(0.5 + sd * 0.62 / near, vy - 0.42 / near), (0.5 + sd * 0.62 / far, vy - 0.42 / far),
                     (0.5 + sd * 0.62 / far, vy + 0.40 / far), (0.5 + sd * 0.62 / near, vy + 0.40 / near)])
        cv.over(vgrad('#9c8a6e', '#c8b696', vy - 0.4, vy + 0.4), wall)
        cm = rects([(0.5 + sd * 0.47 / z - 0.026 / z, vy - 0.40 / z, 0.5 + sd * 0.47 / z + 0.026 / z, vy + 0.40 / z)
                    for z in (1.0, 1.32, 1.75, 2.3, 3.0, 4.0, 5.3)])
        cv.shape(cm, '#f2ece0', bevel=0.012, depth=1.3, gloss=0.25, shadow=0.3, outline=0.4, ow=0.006)
        ent = poly([(0.5 + sd * 0.50 / near, vy - 0.48 / near), (0.5 + sd * 0.50 / far, vy - 0.48 / far),
                    (0.5 + sd * 0.50 / far, vy - 0.395 / far), (0.5 + sd * 0.50 / near, vy - 0.395 / near)])
        cv.shape(ent, '#ece4d2', bevel=0.008, gloss=0.2, shadow=0.25, outline=0.45, ow=0.006)
        roof = poly([(0.5 + sd * 0.53 / near, vy - 0.53 / near), (0.5 + sd * 0.53 / far, vy - 0.53 / far),
                     (0.5 + sd * 0.53 / far, vy - 0.48 / far), (0.5 + sd * 0.53 / near, vy - 0.48 / near)])
        cv.shape(roof, '#b8673e', bevel=0.006, gloss=0.15, shadow=0.15, outline=0.45, ow=0.006)
    # paved roads leaving the milestone in every direction
    bx, by = 0.5, 0.815
    rm, km = Z(), []
    for (ex, ey), w0, w1 in (((0.5, 1.08), 0.05, 0.17), ((-0.06, 1.07), 0.04, 0.15), ((1.06, 1.07), 0.04, 0.15),
                             ((XMIN - 0.05, 0.86), 0.022, 0.05), ((XMAX + 0.05, 0.86), 0.022, 0.05)):
        dx, dy = ex - bx, ey - by
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        pts = [(bx + nx * w0, by + ny * w0), (ex + nx * w1, ey + ny * w1), (ex - nx * w1, ey - ny * w1), (bx - nx * w0, by - ny * w0)]
        rm = union(rm, poly(pts))
        km += [[pts[0], pts[1]], [pts[3], pts[2]]]
    cv.over(textured(cv, '#6c6e78', 18, 0.32), rm)
    cv.over('#f2ead6', lines(km, 0.012, caps=False) * 0.85)
    # white marble pedestal
    cv.shape(rect(0.365, 0.79, 0.635, 0.835), '#e2ddd2', bevel=0.01, gloss=0.2, shadow=0.45, sh_off=(0.022, 0.01))
    cv.shape(rect(0.39, 0.712, 0.61, 0.80), cyl(0.39, 0.61, '#ffffff', '#9a968e', lit=-0.7, ks=0.2), bevel=0.012,
             gloss=0.25, shadow=0.3)
    cv.shape(rect(0.375, 0.70, 0.625, 0.722), '#faf8f2', bevel=0.008, gloss=0.3, shadow=0.25)
    # the gilded bronze column
    shaft = poly([(0.449, 0.705), (0.457, 0.215), (0.543, 0.215), (0.551, 0.705)])
    gcol = cyl(0.449, 0.551, '#ffd45e', '#5a3006', lit=-0.6, amb=0.2, spec='#fff6d0', ks=0.55)
    cv.glow(shaft, '#ffc840', 0.035, 0.5)
    cv.shape(shaft, gcol, bevel=0.014, depth=0.8, gloss=0.4, shadow=0.35, sh_off=(0.022, 0.01), grad=0.1)
    cv.mul(lines([[(0.5 + k * 0.02, 0.23), (0.5 + k * 0.022, 0.69)] for k in (-1, 0, 1)], 0.004, caps=False) * shaft, 0.2)
    wcol = cyl(0.428, 0.572, '#ffe08a', '#603408', lit=-0.6, amb=0.2, ks=0.55)
    cv.shape(rrect(0.438, 0.684, 0.562, 0.712, 0.01), wcol, bevel=0.008, gloss=0.6, shadow=0.2)
    cv.shape(poly([(0.443, 0.19), (0.557, 0.19), (0.543, 0.218), (0.457, 0.218)]), wcol, bevel=0.008, gloss=0.6, shadow=0.15)
    cv.shape(rect(0.428, 0.17, 0.572, 0.192), wcol, bevel=0.007, gloss=0.6, shadow=0.15)
    cv.shape(ell(0.5, 0.136, 0.036), gold_fill(0.487, 0.123, 0.055), bevel=0.02, gloss=0.8, shadow=0.2)
    sparkle(cv, 0.488, 0.124, 0.05)
    sparkle(cv, 0.482, 0.42, 0.04, a=0.8)
    warm_key(cv, 0.1)
    return fin(cv, 'gold')


# ============================================================== 3. Gnomon of Massalia
def hz_gnomon_of_massalia():
    cv = Canvas(5103)
    hz = 0.50
    cv.fill(vgrad('#3c74ba', '#f6cf92', 0.0, hz))
    sx, sy = 0.17, 0.44
    glory(cv, sx, sy, r=0.78, col='#ffcc66', n=12, rays=0.34, halo=0.7)
    head = poly([(0.66, hz + 0.004), (0.74, hz - 0.03), (0.84, hz - 0.045), (XMAX + 0.1, hz - 0.05),
                 (XMAX + 0.1, hz + 0.004)], soft=1.2)
    cv.over('#8a8fa0', head * 0.9)
    cv.over('#f4ecdc', rects([(0.78 + 0.03 * i, hz - 0.045 + 0.004 * (i % 2), 0.795 + 0.03 * i, hz - 0.03) for i in range(4)]) * 0.8)
    cv.glow(ell(sx, sy, 0.05), '#fff2c0', 0.04, 0.9)
    cv.over('#fffaf0', ell(sx, sy, 0.042, soft=1.5))
    K.sea(cv, '#2c72b0', horizon=hz, waves=0.35)
    stp = (np.sin((YN - hz) * 260 + noise(cv.rng, 30, 2) * 6) > 0.55).astype(np.float32)
    stp = ndi.gaussian_filter(stp, (0.6 * U / 384.0, 3.0 * U / 384.0))
    path = np.exp(-((XN - sx) / (0.03 + (YN - hz) * 0.5)) ** 2) * band(hz + 0.004, 0.62)
    cv.add('#fff0c0', stp * path * 0.95)
    cv.shape(poly([(0.335, 0.535), (0.345, 0.50), (0.36, 0.535)]), '#f6efe0', bevel=0.003, shadow=0, outline=0.35, ow=0.004)
    cv.shape(rect(0.325, 0.535, 0.37, 0.542), '#4a3020', bevel=0, shadow=0, outline=0.3, ow=0.004)
    # the terrace: parapet and paving
    cv.over(textured(cv, '#a4865e', 12, 0.2), band(0.60, 1.02))
    cv.mul(band(0.60, 1.02) * vmask(0.60, 1.0), 0.35)
    cv.shape(band(0.585, 0.645), textured(cv, '#cdb38a', 10, 0.2), bevel=0.01, gloss=0.1, shadow=0.3, outline=0.4)
    cv.shape(band(0.573, 0.592), '#e6d2aa', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.4)
    # the dial: a round stone slab cut with straight lines
    dcx, dcy, drx, dry = 0.52, 0.785, 0.37, 0.105
    side = union(rect(dcx - drx, dcy, dcx + drx, dcy + 0.05), ell(dcx, dcy + 0.05, drx, dry)) * band(dcy, 2)
    cv.shape(side, textured(cv, '#b8996c', 14, 0.2), bevel=0.01, gloss=0.1, shadow=0.45, sh_off=(0.02, 0.015))
    top = ell(dcx, dcy, drx, dry)
    cv.shape(top, textured(cv, '#f2e4c4', 12, 0.18), bevel=0.012, depth=0.6, gloss=0.15, shadow=0, outline=0.55, grad=0.1)
    hl = []
    for a in range(-80, 81, 16):
        r = math.radians(a)
        hl.append([(dcx + math.cos(r) * drx * 0.12, dcy + math.sin(r) * dry * 0.12),
                   (dcx + math.cos(r) * drx * 0.86, dcy + math.sin(r) * dry * 0.86)])
    lm = union(lines(hl, 0.0045, caps=False), ring(dcx, dcy, drx * 0.9, dry * 0.9, 0.005))
    cv.mul(lm * top, 0.4)
    cv.add('#fff4dc', shift(lm, 0.0, 0.003) * (1 - lm) * top * 0.25)
    cv.add('#ffcf80', top * hmask(0.9, 0.2) * 0.12)
    # the long clean shadow of the rod
    ex, ey = 0.86, 0.835
    shm = union(poly([(dcx, dcy - 0.024), (ex, ey - 0.013), (ex, ey + 0.013), (dcx, dcy + 0.024)], soft=1.0),
                ell(ex + 0.016, ey, 0.036, 0.016, soft=1.0))
    cv.mul(blur(shm, 0.002), 0.75)
    # the bronze rod with its ball finial
    cv.shape(ell(dcx, dcy, 0.05, 0.018), '#8a5a2a', bevel=0.008, gloss=0.4, shadow=0.3)
    rod = poly([(0.49, dcy + 0.004), (0.497, 0.225), (0.543, 0.225), (0.55, dcy + 0.004)])
    cv.shape(rod, cyl(0.49, 0.55, '#e8a060', '#2e1606', lit=-1.0, amb=0.15, spec='#ffe0b0', ks=0.45), bevel=0.012,
             depth=0.8, gloss=0.35, shadow=0.0, outline=0.6, grad=0.08)
    rim(cv, rod, '#ffd890', -1, 0, a=0.6, w=0.006)
    cv.shape(ell(0.52, 0.20, 0.036), rgrad(0.503, 0.183, 0.06, '#ffd8a0', '#5a2e0c', 1.1), bevel=0.02, gloss=0.8, shadow=0,
             outline=0.6)
    sparkle(cv, 0.506, 0.186, 0.05)
    warm_key(cv, 0.12)
    return fin(cv, 'gold')


# ============================================================== 4. The Great Voyaging Canoe
def hull_mask(x0, x1, top, bot, rise, soft=0.8):
    """Slender canoe hull, side view, with upturned end posts."""
    pts = []
    n = 30
    for i in range(n + 1):
        t = i / float(n)
        pts.append((x0 + (x1 - x0) * t, top - rise * abs(2 * t - 1) ** 5))
    for i in range(n, -1, -1):
        t = i / float(n)
        e = abs(2 * t - 1)
        pts.append((x0 + (x1 - x0) * (0.03 + 0.94 * t), bot - (bot - top) * 0.75 * e ** 3))
    return poly(pts, soft)


def crab_sail(tip, h1, h2, belly, bow=0.045):
    """Crab-claw sail: foot at `tip`, horns h1 and h2, both spars bowed outwards by `bow`, concave top edge pulled down
    towards `belly`. Returns (sail mask, left spar points, right spar points)."""
    def ctrl(a, b, sgn):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        return (mx + sgn * dy / L * bow, my - sgn * dx / L * bow)
    left = bez(tip, ctrl(tip, h1, 1), h1, 16)
    right = bez(h2, ctrl(h2, tip, 1), tip, 16)
    return poly(left + bez(h1, belly, h2, 20) + right), left, right


def hz_great_voyaging_canoe():
    cv = Canvas(5104)
    hz = 0.62
    cv.fill(vgrad('#2876ca', '#d6edf6', 0.0, hz))
    glory(cv, 0.5, 0.33, r=0.66, col='#fff0b8', n=14, rays=0.3, halo=0.5)
    # the low island, framed between the two sails
    isl = ell(0.51, hz + 0.004, 0.10, 0.032) * band(-1, hz + 0.004)
    cv.shape(isl, '#4f8f52', bevel=0.012, gloss=0.1, shadow=0, outline=0.3)
    K.tree(cv, 0.49, hz - 0.02, 0.085, kind='palm', leaf='#2f6f3a', trunk='#7a5a3a')
    K.sea(cv, '#1a84cc', horizon=hz, waves=0.55)
    cv.mul(ell(0.47, 0.79, 0.44, 0.024, soft=4.0), 0.35)
    # the far hull (seen a little from above, so both hulls show), crossbeams and deck
    cv.shape(hull_mask(0.14, 0.90, 0.640, 0.684, 0.065), '#5a3420', bevel=0.01, gloss=0.2, shadow=0.1, outline=0.5)
    cv.shape(poly([(0.20, 0.705), (0.78, 0.705), (0.82, 0.652), (0.24, 0.652)]), '#9a6a40', bevel=0.006, gloss=0.2, shadow=0.15,
             outline=0.45)
    cv.mul(lines([[(0.22 + 0.58 * i / 9.0, 0.703), (0.26 + 0.58 * i / 9.0, 0.654)] for i in range(1, 9)], 0.003, caps=False), 0.3)
    cv.shape(lines([[(x, 0.712), (x + 0.045, 0.645)] for x in (0.20, 0.50, 0.78)], 0.012, caps=False), '#5a3420', bevel=0.004,
             gloss=0.3, shadow=0.15, outline=0.45, ow=0.005)
    # two crab-claw sails of woven pandanus
    for (tip, h1, h2, bel) in (((0.37, 0.68), (0.13, 0.17), (0.50, 0.12), (0.31, 0.36)),
                               ((0.66, 0.68), (0.55, 0.21), (0.87, 0.16), (0.70, 0.39))):
        sm, lsp, rsp = crab_sail(tip, h1, h2, bel)
        cv.shape(sm, hgrad('#f0c47c', '#a8783c', h1[0], h2[0]), bevel=0.016, depth=0.8, gloss=0.15, shadow=0.3, outline=0.5)
        top = bez(h1, bel, h2, 6)
        cv.mul(lines([[tip, p] for p in top[1:-1]], 0.004, caps=False) * sm, 0.22)
        cv.add('#fff4d0', sm * np.clip(1 - dist(0.5, 0.3) / 0.45, 0, 1) * 0.18)
        cv.shape(lines([lsp, rsp], 0.014), '#4a2c18', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.45, ow=0.005)
    # the near hull, painted dark below, lashed rail on top
    nh = hull_mask(0.06, 0.84, 0.70, 0.775, 0.075)
    cv.shape(nh, hgrad('#a0663a', '#6a3c20', 0.06, 0.84), bevel=0.014, gloss=0.3, shadow=0.25, outline=0.55)
    cv.over('#2a1810', nh * vmask(0.738, 0.748) * 0.65)
    cv.over('#e8c890', lines([[(0.12 + 0.68 * i / 20.0, 0.705) for i in range(21)]], 0.006, caps=False) * 0.6)
    cv.over('#ffffff', ell(0.84, 0.776, 0.07, 0.013, soft=3.0) * 0.7)
    cv.over('#ffffff', ell(0.66, 0.782, 0.13, 0.007, soft=3.0) * 0.4)
    sparkle(cv, 0.80, 0.85, 0.045, a=0.9)
    warm_key(cv, 0.08)
    return fin(cv, 'gold')


# ============================================================== 5. Harrison's Sea Watch
def sextant(cv, ax, ay, r, a0=72, a1=125, col='#d8a844'):
    """Brass sextant lying flat: a frame with its apex at (ax, ay) and the graduated arc of radius r below."""
    pt = lambda a, k: (ax + r * k * math.cos(math.radians(a)), ay + r * k * math.sin(math.radians(a)))
    fm = union(lines([[(ax, ay), pt(a0, 1.0)], [(ax, ay), pt(a1, 1.0)], [pt(a0, 0.55), pt(a1, 0.55)]], 0.015),
               arc(ax, ay, r, r, a0 - 2, a1 + 2, 0.034))
    cv.shape(fm, col, bevel=0.008, gloss=0.6, shadow=0.45, outline=0.5, ow=0.006, sh_off=(0.012, 0.018))
    cv.over('#eef0f2', arc(ax, ay, r * 0.985, r * 0.985, a0 + 1, a1 - 1, 0.011) * 0.85)
    am = (a0 + a1) / 2.0
    dx, dy = math.cos(math.radians(am)), math.sin(math.radians(am))
    cv.shape(lines([[(ax - 0.04 + dx * r * 0.18, ay + dy * r * 0.18), (ax - 0.04 + dx * r * 0.62, ay + dy * r * 0.62)]], 0.026),
             cyl(ax - 0.06, ax - 0.01, '#fff0b8', '#6a4210', lit=-0.6), bevel=0.008, gloss=0.6, shadow=0.35, outline=0.5)
    cv.shape(lines([[(ax, ay), pt(am + 9, 1.05)]], 0.014), lighten(col, 0.12), bevel=0.006, gloss=0.7, shadow=0.3, outline=0.5,
             ow=0.005)
    cv.shape(rect(ax - 0.02, ay - 0.032, ax + 0.02, ay + 0.004), '#a8d0e6', bevel=0.006, gloss=0.8, shadow=0.25, outline=0.5)


def hz_harrisons_sea_watch():
    cv = Canvas(5105)
    K.interior(cv, '#1c120c', '#5a3a24', cx=0.42, cy=0.55)
    glory(cv, 0.42, 0.60, r=0.62, col='#ffcf80', n=16, rays=0.16, halo=0.5)
    wood = '#5e2812'
    # the lid standing open behind, lined with red satin
    cv.shape(rrect(0.10, 0.08, 0.70, 0.40, 0.03), textured(cv, wood, 9, 0.25), bevel=0.02, gloss=0.35, shadow=0.4)
    lin = rrect(0.14, 0.115, 0.66, 0.385, 0.02)
    cv.shape(lin, vgrad('#b8283a', '#6a0c18', 0.115, 0.385), bevel=0.02, depth=-0.8, gloss=0.3, shadow=0, outline=0.4)
    cv.add('#ffd0d8', lin * np.clip(1 - dist(0.26, 0.17) / 0.3, 0, 1) * 0.25)
    # the tray with its velvet well
    cv.shape(rrect(0.08, 0.38, 0.72, 0.90, 0.03), textured(cv, wood, 9, 0.25), bevel=0.02, gloss=0.35, shadow=0.45,
             sh_off=(0.02, 0.025))
    well = rrect(0.13, 0.43, 0.67, 0.85, 0.025)
    cv.shape(well, textured(cv, '#7a0e1c', 20, 0.3), bevel=0.025, depth=-1.2, gloss=0.05, shadow=0, outline=0.5)
    cv.shape(rects([(0.20, 0.365, 0.27, 0.395), (0.53, 0.365, 0.60, 0.395)]), '#d8a840', bevel=0.006, gloss=0.6, shadow=0.2,
             outline=0.45)
    cv.shape(ells([(0.105, 0.405, 0.018, 0.018), (0.695, 0.405, 0.018, 0.018), (0.105, 0.875, 0.018, 0.018),
                   (0.695, 0.875, 0.018, 0.018)]), '#d8a840', bevel=0.008, gloss=0.6, shadow=0.15, outline=0.45)
    # the sextant beside the box
    sextant(cv, 0.80, 0.48, 0.27)
    # the watch: silver case, bow and pendant, white enamel face
    wx, wy, wr = 0.40, 0.645, 0.18
    cv.shape(ring(wx, wy - wr - 0.042, 0.032, 0.026, 0.013), '#dfe4ea', bevel=0.006, gloss=0.7, shadow=0.35, outline=0.5)
    cv.shape(rrect(wx - 0.017, wy - wr - 0.03, wx + 0.017, wy - wr + 0.01, 0.006), '#cfd5dc', bevel=0.006, gloss=0.7,
             shadow=0.3, outline=0.5)
    cv.shape(ell(wx, wy, wr), rgrad(wx - 0.07, wy - 0.08, 0.32, '#ffffff', '#6a727c', 1.0), bevel=0.035, depth=1.5, gloss=0.75,
             shadow=0.5, sh_off=(0.018, 0.024), sh_blur=0.02)
    cv.shape(ring(wx, wy, wr * 0.86, wr * 0.86, 0.008), '#9aa2ac', bevel=0.003, gloss=0.4, shadow=0, outline=0.3, ow=0.004)
    cv.shape(ell(wx, wy, wr * 0.82), rgrad(wx - 0.04, wy - 0.05, 0.22, '#ffffff', '#e0d9c8', 1.0), bevel=0.012, depth=-0.6,
             gloss=0.25, shadow=0, outline=0.4)
    tk = []
    for i in range(12):
        a = math.radians(i * 30)
        r0 = wr * (0.60 if i % 3 == 0 else 0.67)
        tk.append([(wx + math.sin(a) * r0, wy - math.cos(a) * r0), (wx + math.sin(a) * wr * 0.75, wy - math.cos(a) * wr * 0.75)])
    cv.over('#2a2a30', lines(tk, 0.007, caps=False) * 0.9)
    cv.over('#2a2a30', ring(wx, wy, wr * 0.77, wr * 0.77, 0.004) * 0.6)
    hm = Z()
    for (th, L, w, sp) in ((305, wr * 0.48, 0.014, 0.024), (60, wr * 0.68, 0.010, 0.016)):
        a = math.radians(th)
        ux, uy = math.sin(a), -math.cos(a)
        hm = union(hm, lines([[(wx - ux * L * 0.18, wy - uy * L * 0.18), (wx + ux * L, wy + uy * L)]], w),
                   ell(wx + ux * L * 0.62, wy + uy * L * 0.62, sp))
    cv.shape(hm, '#1e3c96', bevel=0.005, gloss=0.7, shadow=0.35, outline=0.5, ow=0.004, sh_off=(0.006, 0.008), sh_blur=0.006)
    cv.shape(ell(wx, wy, 0.016), '#1e3c96', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)
    sparkle(cv, wx - 0.10, wy - 0.115, 0.055)
    sparkle(cv, 0.86, 0.75, 0.04, a=0.8)
    warm_key(cv, 0.1)
    return fin(cv, 'gold')


# ============================================================== 6. Nellie Bly's Gripsack
def hz_nellie_blys_gripsack():
    cv = Canvas(5106)
    cv.fill(rgrad(0.5, 0.38, 0.85, '#fbf1d8', '#b48a58', 1.0))
    glory(cv, 0.5, 0.42, r=0.62, col='#ffe6a0', n=16, rays=0.22, halo=0.4)
    # a folded world map lying flat
    q = [(0.08, 0.56), (0.92, 0.56), (1.06, 0.97), (-0.06, 0.97)]
    P = lambda u, v: persp(q, u, v, 1.3)
    paper = poly(q)
    cv.shape(paper, '#efe2c2', bevel=0.006, gloss=0.1, shadow=0.35, outline=0.4)
    seam = poly([P(0.04, 0.06), P(0.96, 0.06), P(0.96, 0.94), P(0.04, 0.94)])
    cv.over('#a9c9d6', seam * 0.9)
    conts = [[(0.08, 0.18), (0.30, 0.12), (0.33, 0.25), (0.26, 0.38), (0.20, 0.45), (0.14, 0.33)],
             [(0.26, 0.50), (0.34, 0.52), (0.33, 0.70), (0.28, 0.84), (0.25, 0.62)],
             [(0.46, 0.18), (0.56, 0.16), (0.58, 0.38), (0.62, 0.55), (0.54, 0.74), (0.50, 0.56), (0.45, 0.42), (0.47, 0.32)],
             [(0.56, 0.14), (0.88, 0.14), (0.93, 0.28), (0.80, 0.40), (0.70, 0.46), (0.62, 0.36)],
             [(0.80, 0.62), (0.91, 0.62), (0.91, 0.74), (0.82, 0.74)]]
    cv.over('#cdb882', polys([[P(u, v) for (u, v) in c] for c in conts]) * seam * 0.95)
    gl = [[P(u, 0.06), P(u, 0.94)] for u in (0.25, 0.75)] + [[P(0.04, v), P(0.96, v)] for v in (0.3, 0.7)]
    cv.mul(lines(gl, 0.003, caps=False) * seam, 0.15)
    route = [(0.02, 0.33), (0.25, 0.30), (0.47, 0.27), (0.57, 0.45), (0.70, 0.43), (0.86, 0.30), (0.98, 0.31)]
    dashes, on, carry = [], True, []
    for (u0, v0), (u1, v1) in zip(route[:-1], route[1:]):
        n = max(2, int(math.hypot(u1 - u0, v1 - v0) / 0.022))
        for i in range(n):
            a, b = P(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n), P(u0 + (u1 - u0) * (i + 1) / n, v0 + (v1 - v0) * (i + 1) / n)
            if on:
                dashes.append([a, b])
            on = not on
    cv.over('#c0282a', lines(dashes, 0.007, caps=False) * 0.9)
    cv.mul(polys([[P(0.5, 0), P(1, 0), P(1, 0.5), P(0.5, 0.5)], [P(0, 0.5), P(0.5, 0.5), P(0.5, 1), P(0, 1)]]) * paper, 0.10)
    cv.add('#ffffff', lines([[P(0.5, 0), P(0.5, 1)], [P(0, 0.5), P(1, 0.5)]], 0.004, caps=False) * paper * 0.35)
    # the steamship ticket (no writing: a border, a perforated stub, a red stamp)
    tq = lambda m: rot(m, -14, 0.77, 0.845)
    tk = tq(rrect(0.64, 0.80, 0.90, 0.89, 0.008))
    cv.shape(tk, '#e9b8a8', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.45)
    cv.over('#a8584a', tq(sub(rect(0.65, 0.81, 0.89, 0.88), rect(0.656, 0.816, 0.884, 0.874))) * 0.7)
    cv.mul(tq(ells([(0.70, 0.815 + 0.012 * i, 0.003, 0.003) for i in range(6)])), 0.6)
    cv.over('#b02a2a', tq(ring(0.82, 0.845, 0.024, 0.024, 0.006)) * 0.75)
    # the bag
    cv.mul(blur(ell(0.53, 0.80, 0.31, 0.05), 0.02), 0.45)
    cv.shape(poly([(0.74, 0.795), (0.805, 0.75), (0.765, 0.445), (0.70, 0.46)]), '#4a2814', bevel=0.012, gloss=0.15,
             shadow=0.2, outline=0.5)
    body = poly([(0.23, 0.80), (0.205, 0.74), (0.27, 0.455), (0.73, 0.455), (0.795, 0.74), (0.77, 0.80)], soft=1.2)
    leather = textured(cv, '#7a4524', 9, 0.25)
    worn = np.clip((noise(cv.rng, 6, 3) - 0.55) * 4, 0, 1)[..., None]
    leather = leather * (1 - worn * 0.4) + C('#b47c48') * worn * 0.4
    cv.shape(body, leather, bevel=0.045, depth=1.4, gloss=0.35, shadow=0.3, outline=0.55)
    sp = [(0.24, 0.775), (0.225, 0.74), (0.285, 0.48), (0.715, 0.48), (0.775, 0.74), (0.76, 0.775)]
    sd = []
    for (x0, y0), (x1, y1) in zip(sp[:-1], sp[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.014))
        sd += [[(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n), (x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (i + 0.5) / n)]
               for i in range(n)]
    cv.over('#e8c890', lines(sd, 0.004, caps=False) * body * 0.7)
    hp = bez((0.39, 0.44), (0.50, 0.20), (0.61, 0.44), 16)
    cv.shape(lines([hp], 0.034), '#5a2e16', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.55)
    cv.shape(union(ring(0.39, 0.432, 0.02, 0.02, 0.009), ring(0.61, 0.432, 0.02, 0.02, 0.009)), '#e0b048', bevel=0.004,
             gloss=0.7, shadow=0.2, outline=0.45, ow=0.004)
    cv.shape(rrect(0.25, 0.425, 0.75, 0.47, 0.02), cyl(0.25, 0.75, '#fff0b0', '#7a5010', lit=-0.5, ks=0.4), bevel=0.012,
             gloss=0.7, shadow=0.3, outline=0.5)
    cv.shape(rrect(0.462, 0.455, 0.538, 0.53, 0.012), '#e6b84c', bevel=0.008, gloss=0.7, shadow=0.3, outline=0.5)
    cv.over('#2a1a10', ell(0.5, 0.49, 0.008, 0.013))
    sparkle(cv, 0.33, 0.44, 0.045)
    sparkle(cv, 0.485, 0.47, 0.03, a=0.8)
    warm_key(cv, 0.08)
    return fin(cv, 'gold')


# ============================================================== 7. Polheim
def hz_polheim():
    cv = Canvas(5107)
    hz = 0.66
    cv.fill(vgrad('#0d1f5e', '#4c78c2', 0.0, hz))
    cv.over('#f8cc8e', np.clip(1 - (hz - YN) / 0.16, 0, 1) ** 2 * band(-1, hz) * 0.85)
    sx, sy = 0.21, hz - 0.035
    glory(cv, sx, sy, r=0.8, col='#ffd27a', n=14, rays=0.36, halo=0.65)
    cv.glow(ell(sx, sy, 0.04), '#fff0c0', 0.05, 0.9)
    cv.over('#fffaf0', ell(sx, sy, 0.03, soft=1.5))
    snow = band(hz, 1.02)
    cv.over(vgrad('#f4f7fb', '#a9bfe0', hz, 1.0), snow)
    cv.add('#ffd8a0', snow * np.clip(1 - dist(sx, hz) / 0.5, 0, 1) * 0.35)
    rip = (np.sin(YN * 140 + noise(cv.rng, 6, 2) * 9) > 0.7).astype(np.float32)
    rip = ndi.gaussian_filter(rip, (0.7 * U / 384.0, 4.0 * U / 384.0))
    cv.mul(rip * snow * vmask(hz, 1.0), 0.12)
    # the long blue shadow of the tent, away from the low sun
    cv.over('#7088c0', poly([(0.44, 0.805), (0.72, 0.80), (1.05, 0.86), (1.05, 0.93), (0.60, 0.85)], soft=2.0) * 0.55)
    gm = lines([[(0.40, 0.58), (0.20, 0.845)], [(0.62, 0.58), (0.83, 0.845)]], 0.006)
    cv.shape(gm, '#4a3a2a', bevel=0, shadow=0, outline=0.2, ow=0.004)
    cv.shape(rects([(0.19, 0.835, 0.21, 0.855), (0.82, 0.835, 0.84, 0.855)]), '#3a2a1c', bevel=0.003, shadow=0.1, outline=0.3)
    # the conical tent
    tm = union(poly([(0.30, 0.80), (0.51, 0.30), (0.72, 0.80)]), ell(0.51, 0.80, 0.21, 0.022))
    cv.shape(tm, cyl(0.30, 0.72, '#ecc994', '#4e3a28', lit=-0.9, amb=0.12, spec='#fff0d0', ks=0.25), bevel=0.02, depth=0.8,
             gloss=0.15, shadow=0.3, outline=0.55, grad=0.06)
    cv.mul(lines([[(0.51, 0.31), (x, 0.80)] for x in (0.38, 0.445, 0.575, 0.64)], 0.004, caps=False) * tm, 0.16)
    door = poly([(0.475, 0.80), (0.525, 0.585), (0.575, 0.80)])
    cv.shape(door, '#2a1e16', bevel=0.004, gloss=0, shadow=0, outline=0.3, ow=0.004)
    cv.over('#d8b888', lines([[(0.525, 0.585), (0.478, 0.80)]], 0.005) * 0.7)
    rim(cv, tm, '#ffe0a0', -1, 0, a=0.7, w=0.007)
    cv.shape(ell(0.51, 0.81, 0.235, 0.022), '#f4f8fc', bevel=0.01, gloss=0.2, shadow=0.15, outline=0.3)
    # pole and plain pennant
    cv.shape(lines([[(0.51, 0.31), (0.51, 0.10)]], 0.014), '#5a4430', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    pen = poly(bez((0.515, 0.105), (0.62, 0.092), (0.735, 0.14), 12) + bez((0.735, 0.15), (0.62, 0.17), (0.515, 0.188), 12))
    cv.shape(pen, '#c8282c', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    cv.add('#ff9a7a', pen * np.clip(1 - dist(0.56, 0.11) / 0.12, 0, 1) * 0.3)
    cv.shape(ell(0.51, 0.098, 0.012), gold_fill(0.505, 0.093, 0.02), bevel=0.006, gloss=0.8, shadow=0.15, outline=0.4)
    sparkle(cv, 0.505, 0.093, 0.04)
    warm_key(cv, 0.08)
    return fin(cv, 'gold')


# ============================================================== 8. The Orteig Prize
def monoplane(cv, cx, cy, s, ang, col='#d8dee6'):
    """Small high-wing monoplane seen from below; in local units the nose points to -x; rotated by ang (CCW)."""
    fus = [(-0.50, 0.0), (-0.46, -0.07), (-0.2, -0.085), (0.30, -0.035), (0.50, -0.02), (0.50, 0.02), (0.30, 0.035),
           (-0.2, 0.085), (-0.46, 0.07)]
    wing = [(-0.27, -0.66), (-0.24, -0.72), (-0.10, -0.72), (-0.07, -0.66), (-0.07, 0.66), (-0.10, 0.72), (-0.24, 0.72),
            (-0.27, 0.66)]
    tail = [(0.33, -0.22), (0.45, -0.20), (0.47, 0.0), (0.45, 0.20), (0.33, 0.22)]
    m = polys([tf(fus, cx, cy, s, ang), tf(wing, cx, cy, s, ang), tf(tail, cx, cy, s, ang)])
    cv.shape(m, col, bevel=0.008, gloss=0.6, shadow=0.25, outline=0.5, ow=0.006)
    pr = poly(tf([(-0.53, -0.16), (-0.51, -0.16), (-0.51, 0.16), (-0.53, 0.16)], cx, cy, s, ang), soft=1.5)
    cv.over('#c8ccd4', pr * 0.55)
    return m


def hz_orteig_prize():
    cv = Canvas(5108)
    cv.fill(vgrad('#131c46', '#e8a462', 0.0, 1.0))
    K.stars(cv, 30, region=lambda x, y: y < 0.3)
    glory(cv, 0.47, 0.56, r=0.75, col='#ffd890', n=18, rays=0.3, halo=0.55)
    monoplane(cv, 0.80, 0.19, 0.19, -160)
    sparkle(cv, 0.84, 0.16, 0.035, a=0.8)
    # the gilt frame and the certificate
    cv.shape(rect(0.22, 0.24, 0.76, 0.88), agrad('#fbe08a', '#8a5a14', 55), bevel=0.02, depth=1.3, gloss=0.6, shadow=0.5,
             sh_off=(0.02, 0.025), sh_blur=0.02, grad=0)
    pap = rect(0.26, 0.28, 0.72, 0.84)
    cv.shape(pap, rgrad(0.42, 0.40, 0.6, '#fbf4e2', '#e2d2ac', 1.0), bevel=0.01, depth=-0.8, gloss=0.05, shadow=0, outline=0.5)
    cv.over('#b08a3a', sub(rect(0.285, 0.305, 0.695, 0.815), rect(0.292, 0.312, 0.688, 0.808)) * 0.8)
    wg = Z()
    for sd in (-1, 1):
        wg = union(wg, poly([(0.49 + sd * 0.012, 0.372), (0.49 + sd * 0.075, 0.345), (0.49 + sd * 0.09, 0.352),
                             (0.49 + sd * 0.07, 0.37), (0.49 + sd * 0.05, 0.384), (0.49 + sd * 0.012, 0.388)]))
    cv.shape(union(wg, ell(0.49, 0.38, 0.016)), '#b8862e', bevel=0.004, gloss=0.5, shadow=0.15, outline=0.35, ow=0.004)
    cv.over('#8a7a68', rects([(0.33, 0.45, 0.65, 0.458), (0.31, 0.49, 0.67, 0.497), (0.33, 0.53, 0.63, 0.537),
                              (0.31, 0.57, 0.50, 0.577)]) * 0.45)
    # the gold seal with red ribbons
    rib = polys([[(0.585, 0.73), (0.615, 0.73), (0.585, 0.875), (0.567, 0.855), (0.548, 0.872)],
                 [(0.595, 0.73), (0.625, 0.73), (0.672, 0.86), (0.652, 0.852), (0.64, 0.876)]])
    cv.shape(rib, '#b8202a', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.5)
    seal = star(0.60, 0.70, 0.088, n=24, inner=0.88)
    cv.glow(seal, '#ffd060', 0.03, 0.5)
    cv.shape(seal, gold_fill(0.58, 0.68, 0.12), bevel=0.016, gloss=0.8, shadow=0.4, outline=0.45)
    cv.shape(ell(0.60, 0.70, 0.058), gold_fill(0.59, 0.69, 0.09), bevel=0.012, depth=-0.8, gloss=0.5, shadow=0, outline=0.35)
    cv.shape(star(0.60, 0.70, 0.034, n=5, inner=0.45), '#f6d36a', bevel=0.006, gloss=0.7, shadow=0.15, outline=0.35, ow=0.004)
    sparkle(cv, 0.575, 0.665, 0.05)
    # leather flying goggles hanging over the top-left corner
    strap = lines([[(0.188, 0.375), (0.205, 0.30), (0.226, 0.246), (0.30, 0.232)],
                   [(0.335, 0.47), (0.35, 0.36), (0.37, 0.27), (0.39, 0.236)]], 0.03)
    cv.shape(strap, '#6a3e22', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.55)
    a = math.radians(35)
    lc = [(0.258 - 0.047 * math.cos(a), 0.43 - 0.047 * math.sin(a)), (0.258 + 0.047 * math.cos(a), 0.43 + 0.047 * math.sin(a))]
    mask_m = union(ells([(x, y, 0.064, 0.058) for (x, y) in lc]), lines([lc], 0.05))
    cv.shape(mask_m, '#4a2a18', bevel=0.02, depth=1.3, gloss=0.3, shadow=0.45, outline=0.6, sh_off=(0.015, 0.02))
    for (x, y) in lc:
        cv.shape(ring(x, y, 0.043, 0.039, 0.012), '#d0a050', bevel=0.005, gloss=0.7, shadow=0, outline=0.4, ow=0.004)
        cv.shape(ell(x, y, 0.037, 0.033), rgrad(x - 0.012, y - 0.014, 0.06, '#7fb0c0', '#1a2e3a', 1.0), bevel=0.012,
                 gloss=0.9, shadow=0, outline=0.4)
        cv.add('#ffffff', arc(x, y, 0.024, 0.021, 200, 260, 0.007) * 0.8)
    warm_key(cv, 0.08)
    return fin(cv, 'gold')


# ============================================================== 9. Ninety Degrees North
def compass_rose(cv, cx, cy, r):
    """Brass disc set on edge, with an eight-point compass rose on a dark steel field (no letters)."""
    cv.glow(ell(cx, cy, r), '#ffd070', 0.045, 0.6)
    cv.shape(ell(cx, cy, r), agrad('#fbe39a', '#7a4c12', 50), bevel=0.022, depth=1.4, gloss=0.7, shadow=0.45, outline=0.55, grad=0)
    cv.shape(ell(cx, cy, r * 0.84), rgrad(cx - 0.03, cy - 0.04, r * 1.3, '#3e4e62', '#141c26', 1.0), bevel=0.012, depth=-1.0,
             gloss=0.2, shadow=0, outline=0.5)
    tk = []
    for i in range(16):
        a = math.radians(i * 22.5)
        tk.append([(cx + math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74), (cx + math.cos(a) * r * 0.81, cy + math.sin(a) * r * 0.81)])
    cv.over('#e8c878', lines(tk, 0.005, caps=False) * 0.8)

    def halves(a_deg, R, w):
        a = math.radians(a_deg)
        tip = (cx + R * math.cos(a), cy + R * math.sin(a))
        s1 = (cx + w * math.cos(a - math.pi / 2), cy + w * math.sin(a - math.pi / 2))
        s2 = (cx + w * math.cos(a + math.pi / 2), cy + w * math.sin(a + math.pi / 2))
        return [(cx, cy), s1, tip], [(cx, cy), tip, s2]
    for (a0, R, w, col, dk) in ((45, r * 0.56, r * 0.13, '#eef0f2', '#8a929c'), (-90, r * 0.80, r * 0.17, '#ffe7a0', '#9a6a24')):
        lite, dark = [], []
        for k in range(4):
            h1, h2 = halves(a0 + 90 * k, R, w)
            lite.append(h1)
            dark.append(h2)
        cv.shape(polys(lite + dark), col, bevel=0.005, gloss=0.6, shadow=0.3, outline=0.5, ow=0.004, sh_off=(0.006, 0.008),
                 sh_blur=0.008)
        cv.over(dk, polys(dark) * 0.85)
    cv.shape(ell(cx, cy, r * 0.075), '#f6d27a', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)


def hz_ninety_degrees_north():
    cv = Canvas(5109)
    hz = 0.62
    cv.fill(vgrad('#7d94c2', '#f2d8dc', 0.0, hz))
    glory(cv, 0.5, 0.35, r=0.64, col='#ffd98a', n=16, rays=0.3, halo=0.55)
    cv.over(vgrad('#eef4fa', '#a6badb', hz, 1.0), band(hz, 1.02))
    ridge = polys([[(x0, hz + 0.004), (x0 + 0.03, hz - 0.022), (x0 + 0.05, hz - 0.01), (x0 + 0.08, hz - 0.026), (x0 + 0.12, hz + 0.004)]
                   for x0 in (0.40, 0.66, 0.80)])
    cv.shape(ridge, '#e6eef8', bevel=0.006, gloss=0.2, shadow=0.1, outline=0.3)
    cr = lines([[(XMIN, 0.75), (0.2, 0.73), (0.34, 0.77), (0.42, 0.75)], [(0.62, 0.70), (0.78, 0.73), (XMAX, 0.71)],
                [(0.66, 0.90), (0.84, 0.86), (XMAX, 0.88)]], 0.004, caps=False)
    cv.over('#7f9cc4', cr * 0.6)
    # the submarine's sail broken up through the ice, behind on the left
    cv.shape(ell(0.21, 0.672, 0.20, 0.03), '#22344c', bevel=0.006, depth=-1, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(ell(0.21, 0.676, 0.19, 0.03) * band(-1, 0.676), cyl(0.02, 0.40, '#3a4250', '#05070a', lit=-0.8, amb=0.1, ks=0.25),
             bevel=0.012, depth=1.2, gloss=0.2, shadow=0.2, outline=0.6)
    sail = poly([(0.12, 0.672), (0.125, 0.455), (0.14, 0.415), (0.17, 0.395), (0.27, 0.395), (0.285, 0.41), (0.30, 0.672)], soft=1.0)
    cv.shape(sail, cyl(0.12, 0.30, '#46505e', '#05070a', lit=-0.9, amb=0.1, ks=0.25), bevel=0.014, depth=1.2, gloss=0.2,
             shadow=0.35, outline=0.65)
    rim(cv, sail, '#f0dce8', -1, -0.3, a=0.45, w=0.006)
    cv.shape(rects([(0.18, 0.33, 0.19, 0.40), (0.225, 0.345, 0.235, 0.40)]), '#0c0e12', bevel=0.003, shadow=0.2, outline=0.45)
    cv.shape(poly([(0.05, 0.476), (0.125, 0.466), (0.295, 0.466), (0.36, 0.476), (0.295, 0.488), (0.125, 0.488)]), '#10141a',
             bevel=0.006, gloss=0.25, shadow=0.3, outline=0.65)
    cv.over('#f4f8fc', poly([(0.06, 0.475), (0.125, 0.467), (0.295, 0.467), (0.35, 0.475)], soft=1.0) * 0.55)
    cv.over('#f4f8fc', ells([(0.19, 0.397, 0.03, 0.006), (0.25, 0.398, 0.02, 0.005), (0.10, 0.648, 0.03, 0.008),
                             (0.33, 0.652, 0.025, 0.007)], soft=1.0) * 0.9)
    slabs = polys([[(0.035, 0.685), (0.10, 0.655), (0.145, 0.68), (0.08, 0.705)], [(0.28, 0.66), (0.35, 0.64), (0.375, 0.668), (0.30, 0.69)],
                   [(0.15, 0.692), (0.24, 0.68), (0.265, 0.70), (0.17, 0.715)]])
    cv.shape(slabs, vgrad('#ffffff', '#b8cce6', 0.64, 0.72), bevel=0.01, gloss=0.4, shadow=0.3, outline=0.45)
    # the stone marker with its brass compass rose
    cv.mul(blur(ell(0.55, 0.905, 0.12, 0.022), 0.01), 0.4)
    pil = poly([(0.425, 0.90), (0.435, 0.575), (0.565, 0.575), (0.575, 0.90)])
    gcol = cyl(0.425, 0.575, '#d0d2d8', '#3a3c42', lit=-0.7, amb=0.2, ks=0.15) * (0.85 + 0.3 * noise(cv.rng, 14, 3))[..., None]
    cv.shape(pil, np.clip(gcol, 0, 1), bevel=0.02, gloss=0.15, shadow=0.35, outline=0.55)
    cv.shape(rect(0.41, 0.548, 0.59, 0.58), cyl(0.41, 0.59, '#e6e8ec', '#55575e', lit=-0.7, amb=0.2, ks=0.2), bevel=0.01,
             gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(rect(0.484, 0.50, 0.516, 0.55), cyl(0.484, 0.516, '#fff0b0', '#6a4210', lit=-0.6), bevel=0.006, gloss=0.6,
             shadow=0.2, outline=0.5)
    cv.shape(ell(0.5, 0.902, 0.115, 0.022), '#f4f8fc', bevel=0.01, gloss=0.2, shadow=0.1, outline=0.3)
    compass_rose(cv, 0.5, 0.35, 0.165)
    sparkle(cv, 0.405, 0.255, 0.05)
    warm_key(cv, 0.08)
    return fin(cv, 'gold')


# ============================================================== 10. The Summit Ice Axe
def hz_summit_ice_axe():
    cv = Canvas(5110)
    cv.fill(vgrad('#0a1650', '#3d6ed2', 0.0, 0.80))
    sx, sy = 0.22, 0.19
    glory(cv, sx, sy, r=0.8, col='#fff0c0', n=14, rays=0.32, halo=0.55)
    cv.glow(ell(sx, sy, 0.04), '#ffffff', 0.05, 0.9)
    cv.over('#ffffff', ell(sx, sy, 0.03, soft=1.5))
    # far peaks standing out of a sea of clouds
    for (x, y, h) in ((0.10, 0.80, 0.08), (0.86, 0.79, 0.07), (0.70, 0.82, 0.04)):
        cv.shape(poly([(x - h * 0.9, y + 0.02), (x, y - h), (x + h * 0.9, y + 0.02)]), '#3a5a9a', bevel=0.008, gloss=0.1,
                 shadow=0, outline=0.35)
        cv.over('#f2f6fc', poly([(x - h * 0.3, y - h * 0.62), (x, y - h), (x + h * 0.3, y - h * 0.62)]) * 0.9)
    cl = ells([(XMIN + (XMAX - XMIN) * i / 13.0, 0.835 + 0.012 * math.sin(i * 1.7), 0.08, 0.03) for i in range(14)], soft=2.0)
    cv.over(vgrad('#ffffff', '#c6d4ee', 0.80, 0.95), union(cl, band(0.845, 1.02)))
    # the summit ridge
    ridge = poly([(XMIN - 0.1, 1.02), (XMIN - 0.1, 0.97), (0.20, 0.87), (0.36, 0.81), (0.47, 0.765), (0.56, 0.785),
                  (0.74, 0.86), (XMAX + 0.1, 0.95), (XMAX + 0.1, 1.02)], soft=1.0)
    cv.shape(ridge, vgrad('#ffffff', '#c8d8f0', 0.76, 1.0), bevel=0.02, gloss=0.3, shadow=0.2, outline=0.4)
    cv.over('#9fb4dc', poly([(0.47, 0.765), (0.56, 0.785), (0.74, 0.86), (XMAX + 0.1, 0.95), (XMAX + 0.1, 1.02), (0.52, 1.02)],
                            soft=2.0) * ridge * 0.55)
    # the ice axe planted in the snow
    sh = poly([(0.449, 0.80), (0.445, 0.26), (0.475, 0.26), (0.471, 0.80)])
    cv.shape(sh, cyl(0.445, 0.475, '#f0c48a', '#6a3c18', lit=-0.7, ks=0.25), bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
    cv.mul(lines([[(0.452, 0.30), (0.455, 0.78)], [(0.462, 0.28), (0.464, 0.76)]], 0.003, caps=False) * sh, 0.2)
    cv.shape(ell(0.46, 0.80, 0.03, 0.01), '#e8f0fa', bevel=0.006, gloss=0.2, shadow=0, outline=0.3)
    head = union(poly([(0.432, 0.215), (0.488, 0.215), (0.49, 0.27), (0.43, 0.27)]),
                 poly([(0.486, 0.222), (0.60, 0.243), (0.668, 0.292), (0.60, 0.264), (0.486, 0.252)]),
                 poly([(0.434, 0.224), (0.34, 0.211), (0.322, 0.204), (0.318, 0.258), (0.34, 0.252), (0.434, 0.25)]))
    cv.shape(head, agrad('#f6f9fc', '#58626e', 60), bevel=0.01, gloss=0.8, shadow=0.4, outline=0.6, grad=0)
    # four plain pennants streaming in the wind
    for i, c in enumerate(('#c8283a', '#f0b42a', '#f4f2ea', '#2f9a4a')):
        y0, L, hx = 0.30 + i * 0.09, 0.31 - 0.012 * i, 0.474
        tp = bez3((hx, y0), (hx + L * 0.35, y0 - 0.02), (hx + L * 0.65, y0 + 0.025), (hx + L, y0 + 0.03), 16)
        bt = bez3((hx + L, y0 + 0.042), (hx + L * 0.65, y0 + 0.046), (hx + L * 0.35, y0 + 0.072), (hx, y0 + 0.068), 16)
        pm = poly(tp + bt)
        cv.shape(pm, c, bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5, ow=0.005)
        cv.mul(pm * (0.5 + 0.5 * np.sin((XN - hx) * 38 + i)), 0.16)
        cv.shape(ell(hx - 0.002, y0 + 0.034, 0.012, 0.014), darken(c, 0.25), bevel=0.004, gloss=0.3, shadow=0, outline=0.45)
    sparkle(cv, 0.47, 0.222, 0.05)
    sparkle(cv, 0.58, 0.245, 0.03, a=0.7)
    warm_key(cv, 0.06)
    return fin(cv, 'gold')


# ============================================================== 11. The Champion's Chessboard
def piece_mask(kind, x, base, h, ang=0.0):
    """Chess piece silhouette standing on (x, base), height h; ang rotates it CCW about the base centre."""
    P = lambda pts: tf(pts, x, base, h, ang)
    parts = [P([(-0.36, 0.0), (-0.34, -0.10), (0.34, -0.10), (0.36, 0.0)])]
    es = []
    if kind == 'pawn':
        parts += [P([(-0.24, -0.10), (-0.10, -0.52), (0.10, -0.52), (0.24, -0.10)]),
                  P([(-0.18, -0.50), (0.18, -0.50), (0.15, -0.57), (-0.15, -0.57)])]
        es = [(0.0, -0.70, 0.17, 0.17)]
    elif kind == 'rook':
        parts += [P([(-0.24, -0.10), (-0.20, -0.74), (0.20, -0.74), (0.24, -0.10)]),
                  P([(-0.28, -0.72), (0.28, -0.72), (0.28, -0.96), (0.15, -0.96), (0.15, -0.86), (0.05, -0.86), (0.05, -0.96),
                     (-0.05, -0.96), (-0.05, -0.86), (-0.15, -0.86), (-0.15, -0.96), (-0.28, -0.96)])]
    elif kind == 'king':
        parts += [P([(-0.26, -0.10), (-0.12, -0.78), (0.12, -0.78), (0.26, -0.10)]),
                  P([(-0.21, -0.76), (0.21, -0.76), (0.17, -0.84), (-0.17, -0.84)]),
                  P([(-0.17, -0.84), (0.17, -0.84), (0.21, -1.0), (-0.21, -1.0)]),
                  P([(-0.045, -1.0), (0.045, -1.0), (0.045, -1.08), (0.12, -1.08), (0.12, -1.16), (0.045, -1.16), (0.045, -1.26),
                     (-0.045, -1.26), (-0.045, -1.16), (-0.12, -1.16), (-0.12, -1.08), (-0.045, -1.08)])]
    elif kind == 'queen':
        parts += [P([(-0.26, -0.10), (-0.12, -0.76), (0.12, -0.76), (0.26, -0.10)]),
                  P([(-0.20, -0.74), (0.20, -0.74), (0.25, -0.97), (0.12, -0.88), (0.0, -0.99), (-0.12, -0.88), (-0.25, -0.97)])]
        es = [(0.0, -1.03, 0.07, 0.07)]
    elif kind == 'bishop':
        parts += [P([(-0.24, -0.10), (-0.10, -0.62), (0.10, -0.62), (0.24, -0.10)])]
        es = [(0.0, -0.78, 0.15, 0.2), (0.0, -1.0, 0.06, 0.06)]
    m = polys(parts)
    if es:
        cs = [(tf([(ex, ey)], x, base, h, ang)[0], rx * h, ry * h) for (ex, ey, rx, ry) in es]
        m = union(m, ells([(c[0], c[1], rx, ry) for (c, rx, ry) in cs]))
    return m


def hz_champions_chessboard():
    cv = Canvas(5111)
    cv.fill(rgrad(0.5, 0.36, 0.85, '#6a3626', '#120806', 1.0))
    cv.add('#ffd9a0', blur(poly([(0.40, -0.02), (0.60, -0.02), (0.86, 0.80), (0.14, 0.80)]), 0.04) * 0.14)
    glory(cv, 0.5, 0.50, r=0.62, col='#ffd890', n=18, rays=0.18, halo=0.42)
    # the display base: dark wood, gold trim, a plain plaque
    cv.shape(rect(0.10, 0.72, 0.90, 0.85), vgrad('#4a2414', '#200e08', 0.72, 0.85), bevel=0.012, gloss=0.3, shadow=0.5,
             sh_off=(0.015, 0.025))
    cv.shape(poly([(0.20, 0.44), (0.80, 0.44), (0.90, 0.72), (0.10, 0.72)]), '#3a1c10', bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(lines([[(0.10, 0.722), (0.90, 0.722)], [(0.10, 0.848), (0.90, 0.848)]], 0.012, caps=False), '#e0b048', bevel=0.004,
             gloss=0.7, shadow=0.1, outline=0.4)
    cv.shape(rrect(0.44, 0.762, 0.56, 0.808, 0.006), gold_fill(0.47, 0.77, 0.1), bevel=0.006, gloss=0.7, shadow=0.2, outline=0.5)
    cv.add('#ffffff', lines([[(0.20, 0.44), (0.20, 0.14)], [(0.80, 0.44), (0.80, 0.14)]], 0.005, caps=False) * 0.22)
    # the board, in perspective
    bq = [(0.25, 0.47), (0.75, 0.47), (0.845, 0.695), (0.155, 0.695)]
    kk = (0.845 - 0.155) / (0.75 - 0.25)
    cv.shape(poly([(0.235, 0.46), (0.765, 0.46), (0.87, 0.708), (0.13, 0.708)]), '#7a4424', bevel=0.008, gloss=0.3, shadow=0.3,
             outline=0.5)
    cv.over('#ead4a8', poly(bq))
    dk = polys([[persp(bq, i / 8.0, j / 8.0, kk), persp(bq, (i + 1) / 8.0, j / 8.0, kk), persp(bq, (i + 1) / 8.0, (j + 1) / 8.0, kk),
                 persp(bq, i / 8.0, (j + 1) / 8.0, kk)] for i in range(8) for j in range(8) if (i + j) % 2])
    cv.over('#5a2e16', dk * 0.95)
    cv.add('#ffe8c0', poly(bq) * np.clip(1 - dist(0.45, 0.52) / 0.35, 0, 1) * 0.2)
    # the pieces of the final position, back to front
    for kind, i, j, side in (('king', 6, 0, 'b'), ('rook', 1, 0, 'b'), ('queen', 4, 1, 'b'), ('pawn', 2, 1, 'b'), ('pawn', 5, 2, 'b'),
                             ('bishop', 3, 3, 'w'), ('pawn', 1, 4, 'w'), ('rook', 6, 5, 'w'), ('pawn', 7, 6, 'w')):
        x, y = persp(bq, (i + 0.5) / 8.0, (j + 0.62) / 8.0, kk)
        h = 0.07 + 0.045 * j / 7.0
        m = piece_mask(kind, x, y, h)
        if side == 'b':
            cv.shape(m, '#2e221c', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.5, ow=0.005, sh_off=(0.008, 0.006), sh_blur=0.008)
        else:
            cv.shape(m, '#f2e6cc', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55, ow=0.005, sh_off=(0.008, 0.006), sh_blur=0.008)
    # the white king, toppled
    km = piece_mask('king', 0.40, 0.628, 0.20, -80)
    cv.add('#ffe0a0', blur(km, 0.03) * 0.55)
    cv.shape(km, rgrad(0.46, 0.60, 0.25, '#fffaf0', '#c8b48c', 1.0), bevel=0.016, gloss=0.55, shadow=0.55, outline=0.75,
             sh_off=(0.01, 0.016), sh_blur=0.012, ow=0.014)
    # the glass case
    cv.add('#cfe8ff', poly([(0.20, 0.14), (0.80, 0.14), (0.90, 0.36), (0.10, 0.36)]) * 0.07)
    cv.add('#ffffff', poly([(0.12, 0.40), (0.22, 0.38), (0.15, 0.70), (0.115, 0.70)], soft=2.0) * 0.12)
    cv.add('#ffffff', poly([(0.72, 0.38), (0.77, 0.38), (0.69, 0.70), (0.655, 0.70)], soft=2.0) * 0.07)
    edges = lines([[(0.10, 0.72), (0.10, 0.36)], [(0.90, 0.72), (0.90, 0.36)], [(0.10, 0.36), (0.90, 0.36)], [(0.10, 0.36), (0.20, 0.14)],
                   [(0.90, 0.36), (0.80, 0.14)], [(0.20, 0.14), (0.80, 0.14)]], 0.007, caps=False)
    cv.add('#ffffff', edges * 0.5)
    sparkle(cv, 0.10, 0.36, 0.045)
    sparkle(cv, 0.47, 0.785, 0.035, a=0.8)
    warm_key(cv, 0.06)
    return fin(cv, 'gold')


# ============================================================== 12. Asteroid Sample Vault
def brushed(cv, sy=12.0, sx=0.6):
    """Zero-mean streak texture (brushed metal); sy, sx = blur in pixels along y and x at icon resolution."""
    r = cv.rng.random((H, W)).astype(np.float32)
    r = ndi.gaussian_filter(r, (sy * U / 384.0, sx * U / 384.0))
    return (r - r.mean()) / (r.std() + 1e-6)


def hz_asteroid_sample_vault():
    cv = Canvas(5112)
    ey = 0.5
    sec = np.sqrt(1 + ((XN - 0.5) / 0.30) ** 2)
    ytop, ybot = ey - 0.30 * sec, ey + 0.22 * sec
    # curved brushed-metal walls of a round vault, brightest straight ahead
    lum = np.clip(1 - np.abs(XN - 0.5) / 0.55, 0, 1)
    col = C('#20262e') + (C('#76828f') - C('#20262e')) * lum[..., None]
    cv.fill(np.clip(col * (1 + 0.07 * brushed(cv)[..., None]), 0, 1))
    for hgt in (-0.15, -0.02, 0.11):
        yr = ey + hgt * sec
        m = np.clip(1 - np.abs(YN - yr) / 0.006, 0, 1)
        cv.mul(m, 0.4)
        cv.add('#e6eef6', np.clip(1 - np.abs(YN - yr - 0.009) / 0.004, 0, 1) * 0.18)
    inwall = ((YN > ytop) & (YN < ybot)).astype(np.float32)
    for phi in (-60, -45, -30, -15, 15, 30, 45, 60):
        x = 0.5 + 0.30 * math.tan(math.radians(phi))
        cv.mul(np.clip(1 - np.abs(XN - x) / 0.004, 0, 1) * inwall, 0.45)
        cv.add('#dfe8f2', np.clip(1 - np.abs(XN - x - 0.007) / 0.003, 0, 1) * inwall * 0.2)
    cv.over(vgrad('#0a0d12', '#232a32', 0.0, 0.22), ndi.gaussian_filter((YN < ytop).astype(np.float32), 0.8))
    cv.over(vgrad('#2a3038', '#0c0e12', 0.70, 1.0), ndi.gaussian_filter((YN > ybot).astype(np.float32), 0.8))
    for phi in (-40, -20, 0, 20, 40):
        t = math.tan(math.radians(phi))
        x, y = 0.5 + 0.30 * t, ey - 0.30 * math.sqrt(1 + t * t) + 0.016
        cv.glow(ell(x, y, 0.01), '#cfe8ff', 0.02, 0.7)
        cv.add('#ffffff', ell(x, y, 0.007))
    # a warm spotlight on the case
    cv.add('#ffcf80', blur(poly([(0.46, 0.20), (0.54, 0.20), (0.73, 0.66), (0.27, 0.66)]), 0.03) * vmask(0.15, 0.6) * 0.3)
    glory(cv, 0.5, 0.44, r=0.52, col='#ffc870', n=16, rays=0.2, halo=0.55)
    cv.add('#ffc070', ell(0.5, 0.80, 0.30, 0.07, soft=6.0) * 0.18)
    # the pedestal
    cv.mul(blur(ell(0.53, 0.915, 0.17, 0.03), 0.01), 0.5)
    ped = union(rect(0.385, 0.63, 0.615, 0.90), ell(0.5, 0.90, 0.115, 0.022))
    cv.shape(ped, cyl(0.385, 0.615, '#8a929c', '#14181e', lit=-0.5, amb=0.18, ks=0.3), bevel=0.01, gloss=0.3, shadow=0.0,
             outline=0.6, grad=0.15)
    cv.add('#ffcf80', ped * vmask(0.70, 0.635) * 0.35)
    band_m = rect(0.385, 0.664, 0.615, 0.676) * ped
    cv.glow(band_m, '#ffb050', 0.02, 0.6)
    cv.over('#ffd08a', band_m * 0.9)
    cv.shape(ell(0.5, 0.63, 0.115, 0.024), '#c8d0d8', bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    # the glass bell jar and the glittering grey fragment inside
    jar = union(rect(0.36, 0.28, 0.64, 0.62), ell(0.5, 0.28, 0.14, 0.07) * band(-1, 0.285))
    jin = union(rect(0.368, 0.285, 0.632, 0.62), ell(0.5, 0.28, 0.132, 0.062) * band(-1, 0.285))
    cv.add('#ffd898', jar * np.clip(1 - dist(0.5, 0.45) / 0.22, 0, 1) * 0.5)
    cv.shape(lines([[(0.5, 0.60), (0.5, 0.52)]], 0.008), '#9aa2ac', bevel=0.003, gloss=0.5, shadow=0, outline=0.4)
    cv.shape(ell(0.5, 0.605, 0.04, 0.01), '#8a929c', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    pts = []
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        rr = 0.092 * (0.78 + 0.32 * cv.rng.random())
        pts.append((0.5 + math.cos(a) * rr * 1.1, 0.445 + math.sin(a) * rr * 0.85))
    rock = poly(pts)
    cv.shape(rock, rgrad(0.47, 0.41, 0.14, '#706c70', '#18161a', 1.0), bevel=0.022, depth=1.4, gloss=0.4, shadow=0.3, outline=0.65)
    fac = lines([[pts[1], (0.505, 0.45), pts[5]], [(0.505, 0.45), pts[7]]], 0.004, caps=False)
    cv.mul(fac * rock, 0.3)
    cv.add('#ffe6b0', rock * np.clip(1 - dist(0.46, 0.40) / 0.07, 0, 1) * 0.25)
    es = []
    for _ in range(26):
        a, rr = cv.rng.random() * 6.283, cv.rng.random() ** 0.6 * 0.075
        es.append((0.5 + math.cos(a) * rr, 0.445 + math.sin(a) * rr * 0.8, 0.004, 0.004))
    gm = ells(es, soft=1.0) * rock
    cv.glow(gm, '#fff2c8', 0.008, 0.9)
    cv.add('#ffffff', gm)
    sparkle(cv, 0.465, 0.405, 0.045)
    sparkle(cv, 0.54, 0.47, 0.03, a=0.8)
    cv.add('#cfe6ff', jar * 0.06)
    cv.add('#ffffff', sub(jar, jin) * 0.45)
    cv.add('#ffffff', rect(0.392, 0.30, 0.404, 0.58, soft=1.5) * 0.28)
    cv.add('#ffffff', rect(0.612, 0.32, 0.618, 0.58, soft=1.5) * 0.18)
    cv.add('#ffffff', arc(0.5, 0.285, 0.115, 0.05, 200, 255, 0.01) * 0.5)
    cv.shape(union(rect(0.355, 0.605, 0.645, 0.635), ell(0.5, 0.635, 0.145, 0.016)), cyl(0.355, 0.645, '#a8b0ba', '#20262e', lit=-0.5),
             bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    sparkle(cv, 0.395, 0.31, 0.04, a=0.8)
    warm_key(cv, 0.05)
    return fin(cv, 'gold')


# ============================================================== 13. Pennant of the Methane Seas
def hz_pennant_of_the_methane_seas():
    cv = Canvas(5113)
    hz, wl = 0.52, 0.62
    top, bot = '#3a1f08', '#ea9a32'
    cv.fill(vgrad(top, bot, 0.0, hz))
    hs = brushed(cv, 2.0, 40.0)
    cv.add('#ffc070', np.clip(hs * 0.5, 0, 1) * band(-1, hz) * 0.12)
    sx, sy = 0.70, 0.30
    glory(cv, sx, sy, r=0.6, col='#ffc060', n=12, rays=0.2, halo=0.6)
    cv.over('#fff0c8', ell(sx, sy, 0.035, soft=3.0) * 0.8)
    shore = poly([(XMIN - 0.1, hz + 0.004), (XMIN - 0.1, hz - 0.03), (0.08, hz - 0.024), (0.18, hz - 0.012), (0.26, hz - 0.016),
                  (0.34, hz + 0.004)], soft=1.5)
    cv.over('#4a2a10', shore * 0.9)
    # the mirror-smooth sea: the sky reflected, darkened
    sea = band(hz, 1.02)
    cv.over(np.clip(vgrad(bot, top, hz, 2 * hz) * 0.42, 0, 1), sea)
    cv.over('#24140a', flipm(shore, hz) * sea * 0.6)
    cv.add('#ffd080', np.exp(-((XN - sx) / 0.03) ** 2) * np.exp(-((YN - (2 * hz - sy)) / 0.06) ** 2) * sea * 0.45)
    # the floating capsule, its slim mast and the long two-coloured pennant
    mast = lines([[(0.38, wl - 0.01), (0.38, 0.215)]], 0.016)
    tp = bez3((0.386, 0.215), (0.55, 0.19), (0.70, 0.30), (0.90, 0.29), 24)
    bt = bez3((0.90, 0.30), (0.70, 0.32), (0.55, 0.32), (0.386, 0.355), 24)
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(tp, bt[::-1])]
    upper, lower = poly(tp + mid[::-1]), poly(mid + bt)
    cap = ell(0.38, wl, 0.065, 0.034) * band(-1, wl + 0.002)
    cv.over('#140e0a', flipm(mast, wl) * 0.7)
    cv.over(darken('#ff8a22', 0.55), flipm(upper, wl) * 0.6)
    cv.over(darken('#1c3c9c', 0.35), flipm(lower, wl) * 0.7)
    cv.over('#2a2420', flipm(cap, wl) * 0.75)
    cv.add('#ffc080', ring(0.38, wl + 0.004, 0.10, 0.012, 0.004) * 0.25)
    cv.shape(cap, cyl(0.315, 0.445, '#e0d8d0', '#3a302a', lit=-0.5), bevel=0.012, gloss=0.5, shadow=0, outline=0.5)
    cv.glow(ell(0.355, wl - 0.016, 0.008), '#ffcf80', 0.015, 0.8)
    cv.shape(mast, '#3a3a40', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.5)
    cv.shape(upper, '#ff8a22', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(lower, '#1c3c9c', bevel=0.01, gloss=0.3, shadow=0, outline=0.55)
    cv.mul(union(upper, lower) * (0.5 + 0.5 * np.sin((XN - 0.386) * 28)), 0.18)
    cv.add('#fff0d0', upper * np.clip(1 - dist(0.6, 0.23) / 0.2, 0, 1) * 0.2)
    cv.shape(ell(0.38, 0.205, 0.013), gold_fill(0.375, 0.2, 0.02), bevel=0.006, gloss=0.8, shadow=0.15, outline=0.45)
    sparkle(cv, 0.375, 0.2, 0.045)
    warm_key(cv, 0.06)
    return fin(cv, 'gold')


# ============================================================== 14. The Golden Record
def hz_golden_record():
    cv = Canvas(5114)
    K.space(cv, '#0a0d1e', nstars=90)
    dcx, dcy, dr = 0.645, 0.50, 0.225
    glory(cv, dcx, dcy, r=0.66, col='#ffc860', n=18, rays=0.34, halo=0.6)
    # the gold disc (turned a little, like its cover): grooves, centre label, engraved line diagrams
    disc = ell(dcx, dcy, dr * 0.93, dr)
    cv.glow(disc, '#ffcf60', 0.05, 0.6)
    cv.shape(disc, rgrad(dcx - 0.08, dcy - 0.09, 0.42, '#fff4c8', '#7a4810', 1.0), bevel=0.02, depth=1.2, gloss=0.7, shadow=0.4,
             outline=0.55, grad=0)
    gr = Z()
    for i in range(10):
        rr = 0.092 + i * 0.012
        gr = union(gr, ring(dcx, dcy, rr * 0.93, rr, 0.003))
    cv.mul(gr * disc, 0.14)
    cv.add('#fff6d8', ring(dcx, dcy, 0.14, 0.15, 0.03, soft=3.0) * 0.08)
    cv.shape(ell(dcx, dcy, 0.07, 0.075), rgrad(dcx - 0.03, dcy - 0.03, 0.12, '#fbe7a0', '#a87424', 1.0), bevel=0.008, depth=-0.6,
             gloss=0.4, shadow=0, outline=0.4)
    cv.over('#0a0806', ell(dcx, dcy, 0.01))
    px, py = dcx + 0.10, dcy - 0.08
    burst = lines([[(px, py), (px + L * math.cos(math.radians(a)), py + L * math.sin(math.radians(a)))]
                   for (a, L) in ((0, 0.07), (25, 0.05), (55, 0.06), (100, 0.045), (140, 0.065), (190, 0.04), (230, 0.055),
                                  (270, 0.05), (310, 0.06), (340, 0.045))], 0.004, caps=False)
    hy = union(ring(dcx + 0.075, dcy + 0.11, 0.018, 0.018, 0.004), ring(dcx + 0.13, dcy + 0.11, 0.018, 0.018, 0.004),
               lines([[(dcx + 0.093, dcy + 0.11), (dcx + 0.112, dcy + 0.11)]], 0.004, caps=False))
    eng = union(burst, hy) * disc
    cv.mul(eng, 0.45)
    cv.add('#fff4c0', shift(eng, 0.0, 0.003) * (1 - eng) * 0.3)
    # the brushed aluminium cover it is sliding out of
    ang = 5
    tq = lambda pts: rot(poly(pts), ang, 0.36, 0.50)
    slv = tq([(0.15, 0.31), (0.565, 0.25), (0.565, 0.75), (0.15, 0.69)])
    al = np.clip(agrad('#a2aab4', '#2e343c', 40) * (1 + 0.06 * brushed(cv, 0.6, 14.0)[..., None]), 0, 1)
    cv.shape(slv, al, bevel=0.012, gloss=0.3, shadow=0.5, outline=0.65, sh_off=(0.022, 0.02), sh_blur=0.02, grad=0)
    cv.mul(sub(tq([(0.172, 0.326), (0.545, 0.272), (0.545, 0.728), (0.172, 0.674)]),
               tq([(0.18, 0.334), (0.537, 0.28), (0.537, 0.72), (0.18, 0.666)])), 0.25)
    cv.add('#ffffff', rot(lines([[(0.175, 0.322), (0.40, 0.29)]], 0.012), ang, 0.36, 0.50) * 0.22)
    rim(cv, slv, '#f4f6f8', -0.6, -0.8, a=0.5, w=0.007)
    sparkle(cv, 0.72, 0.31, 0.05)
    sparkle(cv, 0.82, 0.39, 0.035, a=0.8)
    warm_key(cv, 0.05)
    return fin(cv, 'gold')


ICONS = {
    'hz_stele_of_the_southern_sun': hz_stele_of_the_southern_sun,
    'hz_golden_milestone': hz_golden_milestone,
    'hz_gnomon_of_massalia': hz_gnomon_of_massalia,
    'hz_great_voyaging_canoe': hz_great_voyaging_canoe,
    'hz_harrisons_sea_watch': hz_harrisons_sea_watch,
    'hz_nellie_blys_gripsack': hz_nellie_blys_gripsack,
    'hz_polheim': hz_polheim,
    'hz_orteig_prize': hz_orteig_prize,
    'hz_ninety_degrees_north': hz_ninety_degrees_north,
    'hz_summit_ice_axe': hz_summit_ice_axe,
    'hz_champions_chessboard': hz_champions_chessboard,
    'hz_asteroid_sample_vault': hz_asteroid_sample_vault,
    'hz_pennant_of_the_methane_seas': hz_pennant_of_the_methane_seas,
    'hz_golden_record': hz_golden_record,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r5_sr_ic', 'r5_sr_ic', procs=6)
