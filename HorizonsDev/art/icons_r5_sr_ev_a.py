"""Horizons round 5 "Epics" - event pictures (256 px, `event` mode) for batch SR, world races 1-7:
the voyage round Libya, the city of a million, the voyage to Thule, across the open ocean, the Longitude Prize,
around the world against the clock and the race to the South Pole.  Each race has a start picture (preparation,
departure) and a `_done` picture (the moment of arrival: huge setting, tiny people).

Each race has its own light and palette: gold dawn / tropical noon (Libya), warm afternoon / golden haze (the city),
silver-blue / midnight sun (Thule), indigo starlight / tropical azure (open ocean), lamplight / white noon
(longitude), crisp morning / gaslight (around the world), pale blue-white / dazzling white and gold (the Pole).

Render:   PAINT_MODE=event python build_art.py render <ids>
Preview:  PAINT_MODE=event python icons_r5_sr_ev_a.py <ids>    (one process -> out/sr_a_prev_<id>.png)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import (rects, lines, ells, polys, hmask, vmask, rmask, thin, rim, bez, ribbon, sag, sparkles,
                         fig, head, person, sitter)

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


SKINS = ('#e8b890', '#c88a60', '#a06a44', '#d8a07a', '#7a4a30', '#f0c8a0')


# ============================================================== general helpers
def stops(st):
    """Multi-stop vertical gradient: [(y, colour), ...] -> H x W x 3 array."""
    ys = [a for a, _ in st]
    cs = [C(c) for _, c in st]
    out = np.broadcast_to(cs[0], (H, W, 3)).copy()
    for i in range(len(st) - 1):
        y0, y1 = ys[i], ys[i + 1]
        t = np.clip((YN - y0) / max(1e-6, y1 - y0), 0, 1)[..., None]
        seg = cs[i] * (1 - t) + cs[i + 1] * t
        out = np.where((YN >= y0)[..., None], seg, out)
    return out


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def P(cx, base, s, d):
    """Local ship / object coordinates -> picture: u along (toward d), v down, both in units of s."""
    return lambda pts: [(cx + d * u * s, base + v * s) for (u, v) in pts]


def sline(pts, w, n=6, soft=0.6):
    """Smooth round-capped stroke through the points (Catmull-Rom)."""
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def cr(pts, n=6, closed=False):
    Pp = list(pts)
    if len(Pp) < 3:
        return Pp
    Pp = ([Pp[-1]] + Pp + [Pp[0], Pp[1]]) if closed else ([Pp[0]] + Pp + [Pp[-1]])
    out = []
    for i in range(1, len(Pp) - 2):
        p0, p1, p2, p3 = Pp[i - 1], Pp[i], Pp[i + 1], Pp[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(Pp[-2])
    return out


def spoly(pts, n=6, soft=0.6):
    return poly(cr(pts, n, True), soft)


def sun(cv, x, y, r, core='#fffdf0', halo='#ffd88a', glow=0.85, spread=5.0):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(halo, np.clip(1 - d / (r * spread * 2.4), 0, 1) ** 2.2 * glow * 0.8)
    cv.add(halo, np.clip(1 - d / (r * spread), 0, 1) ** 1.6 * glow)
    cv.over(core, ell(x, y, r, soft=1.6))


def glitter(cv, x, y0, y1, w0, w1, col, rng, n=160, a=0.9, h0=0.0012, h1=0.004, spread=1.0):
    """Sun glitter on water: short horizontal dashes in a column widening from y0 (horizon) to y1."""
    es = []
    for _ in range(n):
        t = rng.random() ** 1.35
        y = y0 + (y1 - y0) * t
        w = w0 + (w1 - w0) * t
        xx = x + (rng.standard_normal() * 0.42 * spread) * w
        ln = (0.006 + 0.03 * t) * (0.5 + rng.random())
        es.append((xx, y, ln, h0 + (h1 - h0) * t))
    m = ells(es, soft=0.8)
    cv.glow(m, col, 0.006, 0.5 * a)
    cv.add(col, m * a)


def ripples(cv, y0, rng, col='#ffffff', a=0.25, n=260, dark=0.0, y1=1.0, x0=None, x1=None):
    """Perspective ripple dashes on water below horizon y0 (bigger toward the viewer)."""
    x0 = XMIN if x0 is None else x0
    x1 = XMAX if x1 is None else x1
    es, ds = [], []
    for i in range(n):
        t = rng.random() ** 1.5
        y = y0 + (y1 - y0) * t
        w = 0.008 + 0.05 * t
        h = 0.0012 + 0.0035 * t
        x = x0 + (x1 - x0) * rng.random()
        (ds if (dark and i % 2) else es).append((x, y, w, h))
    if es:
        cv.add(col, ells(es, soft=0.8) * a)
    if ds:
        cv.mul(ells(ds, soft=0.8), dark)


def swell_field(y0, k=0.9, slant=0.25, rng=None, warp=0.0):
    """Perspective swell phase for y > y0: returns (phase, depth weight)."""
    dy = np.maximum(YN - y0, 0.004)
    z = 1.0 / dy
    ph = z * k + (XN - 0.5) * slant * z * 0.08
    if rng is not None and warp:
        ph = ph + noise(rng, 6, 2) * warp
    return ph, np.clip((YN - y0) / 0.4, 0, 1)


def mist(cv, y, h, col, a, rng, x0=None, x1=None, scale=7):
    """Soft horizontal fog bank centred on y."""
    x0 = XMIN if x0 is None else x0
    x1 = XMAX if x1 is None else x1
    n = noise(rng, scale, 3)
    m = np.clip(1 - np.abs(YN - y) / h, 0, 1) ** 1.5 * np.clip((n - 0.25) * 1.8, 0, 1)
    m = m * smooth(x0 - 0.1, x0 + 0.05, XN) * (1 - smooth(x1 - 0.05, x1 + 0.1, XN))
    cv.over(col, m * a)


def pennant(cv, px, py, h, col, d=1, w=None, wave=0.012, pole='#5a4630', pw=0.005, sh=0.15):
    """Plain pennant (long triangle) on a pole standing at (px, py)."""
    w = w or h * 0.5
    top = py - h
    cv.shape(line([(px, py), (px, top)], pw), pole, bevel=0.002, shadow=sh, outline=0.4, ow=0.004)
    pts = [(px, top + 0.003), (px + d * w * 0.5, top + h * 0.06 - wave), (px + d * w, top + h * 0.12),
           (px + d * w * 0.5, top + h * 0.2 + wave * 0.5), (px, top + h * 0.26)]
    m = spoly(pts, 4)
    cv.shape(m, col, bevel=0.006, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    return m


def birds(cv, pts, s, col='#1a1a20', a=1.0, w=0.004):
    """Little 'm' gull shapes at the given points."""
    segs = []
    for (x, y) in pts:
        segs.append([(x - s, y - s * 0.2), (x - s * 0.5, y - s * 0.5), (x, y)])
        segs.append([(x, y), (x + s * 0.5, y - s * 0.5), (x + s, y - s * 0.2)])
    m = Z()
    for sg in segs:
        m = union(m, line(sg, w))
    cv.over(col, m * a)


def jar(cx, base, h, w):
    """Amphora mask."""
    return union(ell(cx, base - h * 0.5, w * 0.5, h * 0.34),
                 poly([(cx - w * 0.36, base - h * 0.32), (cx + w * 0.36, base - h * 0.32), (cx, base)]),
                 rect(cx - w * 0.13, base - h * 0.95, cx + w * 0.13, base - h * 0.75),
                 arc(cx - w * 0.2, base - h * 0.8, w * 0.12, h * 0.1, 90, 270, w * 0.07),
                 arc(cx + w * 0.2, base - h * 0.8, w * 0.12, h * 0.1, -90, 90, w * 0.07))


def dog(cx, base, s, d=1, sit=False, head_up=0.0):
    """Sled dog mask (s = body length)."""
    f = lambda u: cx + d * u * s
    if sit:
        return union(ell(f(0.0), base - s * 0.32, s * 0.24, s * 0.3), ell(f(0.14), base - s * 0.66, s * 0.15, s * 0.13),
                     poly([(f(0.24), base - s * 0.7), (f(0.42), base - s * 0.62), (f(0.24), base - s * 0.56)]),
                     poly([(f(0.08), base - s * 0.74), (f(0.12), base - s * 0.92), (f(0.18), base - s * 0.76)]),
                     line([(f(0.14), base - s * 0.3), (f(0.18), base)], s * 0.09),
                     line([(f(-0.2), base - s * 0.12), (f(-0.38), base - s * 0.3), (f(-0.3), base - s * 0.45)], s * 0.09))
    hy = base - s * (0.62 + head_up)
    return union(ell(f(0.0), base - s * 0.46, s * 0.4, s * 0.17),
                 ell(f(0.4), hy, s * 0.14, s * 0.12),
                 poly([(f(0.48), hy - s * 0.05), (f(0.66), hy + s * 0.03), (f(0.48), hy + s * 0.08)]),
                 poly([(f(0.33), hy - s * 0.06), (f(0.38), hy - s * 0.26), (f(0.45), hy - s * 0.08)]),
                 line([(f(0.3), base - s * 0.5), (f(0.38), hy)], s * 0.16),
                 line([(f(-0.36), base - s * 0.55), (f(-0.5), base - s * 0.78), (f(-0.36), base - s * 0.86)], s * 0.08),
                 lines([((f(o), base - s * 0.42), (f(o + 0.02), base)) for o in (-0.28, -0.18, 0.2, 0.3)], s * 0.08))


def sledge(cv, x, base, s, d=1, load='#6a5a48', wood='#b08850', loaded=True, dark=0.0):
    """Wooden dog sledge in profile (s = length)."""
    f = lambda u: x + d * u * s
    run = sline([(f(-0.5), base), (f(0.3), base), (f(0.48), base - s * 0.04), (f(0.55), base - s * 0.12)], s * 0.025)
    stan = lines([((f(o), base), (f(o), base - s * 0.1)) for o in (-0.4, -0.15, 0.1, 0.3)], s * 0.025)
    rail = line([(f(-0.48), base - s * 0.1), (f(0.36), base - s * 0.1)], s * 0.03)
    hb = line([(f(-0.5), base - s * 0.1), (f(-0.56), base - s * 0.3)], s * 0.025)
    m = union(run, stan, rail, hb)
    cv.shape(m, darken(wood, dark), bevel=0.003, gloss=0.3, shadow=0.2, outline=0.45, ow=0.004)
    if loaded:
        lm = union(rrect(min(f(-0.42), f(0.3)), base - s * 0.25, max(f(-0.42), f(0.3)), base - s * 0.1, s * 0.05),
                   ell(f(-0.1), base - s * 0.25, s * 0.18, s * 0.06))
        cv.shape(lm, darken(load, dark), bevel=s * 0.05, gloss=0.15, shadow=0.15, outline=0.45, ow=0.004)
        cv.mul(lines([((f(o), base - s * 0.28), (f(o + 0.02), base - s * 0.1)) for o in (-0.3, -0.05, 0.2)], 0.003) * lm, 0.4)
    return m


def godrays(cv, cx, cy, col, n=14, strength=0.15, length=0.8, mask=None, width=0.3, seed=0):
    """Soft god-rays radiating from (cx, cy), optionally confined to a mask."""
    ang = np.arctan2(YN - cy, XN - cx)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    rr = np.random.default_rng(seed)
    ph = rr.random() * 6.28
    m = np.clip((np.cos(ang * n + ph) + np.cos(ang * n * 0.37 + 1.3) * 0.6 - (1 - width) * 1.2), 0, 1)
    m = ndi.gaussian_filter(m, 3.0) * np.clip(1 - d / length, 0, 1) ** 1.2
    if mask is not None:
        m = m * mask
    cv.add(col, m * strength)


def ridge(rng, y, amp, x0=None, x1=None, scale=4, taper=0.1, soft=1.0, oct=3, base=None):
    """Mask of a hill / mountain ridge whose crest rises up to amp above y between x0 and x1."""
    x0 = XMIN - 0.1 if x0 is None else x0
    x1 = XMAX + 0.1 if x1 is None else x1
    n = noise(rng, scale, oct)[int(H * 0.5), :]
    n = np.clip((n - 0.25) / 0.5, 0, 1)
    xs = XN[0, :]
    env = smooth(x0, x0 + taper, xs) * (1 - smooth(x1 - taper, x1, xs))
    top = y - amp * env * n
    m = (YN >= top[None, :]).astype(np.float32)
    if base is not None:
        m = m * (YN <= base)
    return ndi.gaussian_filter(m, soft) * (env[None, :] > 0.001)


# ============================================================== ships
def _stripes(cv, m, x0, x1, n, c1, c2):
    """Vertical stripes in picture x across mask m."""
    k = np.floor((XN - x0) / max(1e-4, (x1 - x0) / n)).astype(np.int32)
    cv.over(c2, m * (k % 2 == 1) * 0.92)


def phoenician(cv, cx, base, s, d=1, hull='#6a4628', wale='#b8482a', sail=('#c23a28', '#f0e2c0'), oars=10,
               patched=False, cargo=0, lit=None, haze=0.0, haze_col='#ffffff', sail_set=True, oar_ang=0.0, sh=0.3, water=None):
    """Phoenician merchant galley in profile, bow toward d: curled stern, horse-head stem, striped square sail,
    a bank of oars.  Returns dict(hull, sail, all, deck=(u -> picture point on deck))."""
    T = P(cx, base, s, d)
    keel = cr([(0.44, 0.0), (0.3, 0.055), (0.0, 0.07), (-0.3, 0.055), (-0.43, 0.0)], 5)
    sheer = cr([(-0.47, -0.135), (-0.3, -0.095), (0.0, -0.085), (0.3, -0.095), (0.47, -0.13)], 5)
    hm = poly(T(keel + [(-0.47, -0.08)] + sheer + [(0.5, -0.1)]))
    stern = sline(T([(-0.45, -0.11), (-0.52, -0.2), (-0.53, -0.3), (-0.48, -0.37), (-0.42, -0.36), (-0.41, -0.31)]), s * 0.028)
    stem = sline(T([(0.46, -0.08), (0.5, -0.16), (0.51, -0.22)]), s * 0.026)
    hd = union(poly(T([(0.49, -0.21), (0.53, -0.27), (0.58, -0.26), (0.61, -0.22), (0.58, -0.205), (0.54, -0.22), (0.52, -0.2)])),
               poly(T([(0.525, -0.255), (0.53, -0.3), (0.55, -0.262)])))
    allm = []
    # rigging behind the sail
    rig = lines([T([(0.03, -0.66), (0.5, -0.2)]), T([(0.03, -0.66), (-0.5, -0.3)])], max(0.002, s * 0.005))
    thin(cv, rig, darken(hull, 0.4), sh=0.0, ol=0.25, ow=0.003)
    # mast, yard, sail
    sm = Z()
    if sail_set:
        top = cr([(-0.3, -0.6), (0.0, -0.605), (0.32, -0.6)], 4)
        bot = cr([(0.33, -0.27), (0.1, -0.22), (-0.12, -0.225), (-0.31, -0.27)], 5)
        sm = poly(T(top + bot))
    cv.shape(line(T([(0.02, -0.07), (0.02, -0.67)]), max(0.004, s * 0.016)), darken(hull, 0.1), bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    if sail_set:
        cv.shape(sm, sail[1], bevel=s * 0.05, depth=1.1, gloss=0.12, shadow=sh * 0.6, outline=0.45, ow=0.005)
        xs = [T([(u, 0)])[0][0] for u in (-0.31, 0.33)]
        _stripes(cv, sm, min(xs), max(xs), 9, sail[1], sail[0])
        if patched:
            pr = []
            for (u, v, a, b) in ((-0.2, -0.5, 0.07, 0.06), (0.15, -0.36, 0.08, 0.05), (0.05, -0.52, 0.05, 0.06), (-0.12, -0.32, 0.06, 0.04)):
                q = T([(u, v), (u + a, v + b)])
                pr.append((min(q[0][0], q[1][0]), q[0][1], max(q[0][0], q[1][0]), q[1][1]))
            pm = rects(pr) * sm
            cv.over('#c8a878', pm * 0.85)
            cv.mul(np.clip(pm - ndi.grey_erosion(pm, size=(5, 5)), 0, 1), 0.5)
        # belly shading: darker toward the trailing edge and the foot
        cv.mul(sm * hmask(T([(0.3, 0)])[0][0], T([(-0.3, 0)])[0][0]) * 0.28, 1.0)
        cv.mul(sm * vmask(base - s * 0.45, base - s * 0.22) * 0.2, 1.0)
        brail = lines([T([(u, -0.6), (u, -0.24)]) for u in (-0.2, -0.07, 0.07, 0.2)], max(0.0015, s * 0.004))
        cv.mul(brail * sm, 0.3)
    else:
        fm = line(T([(-0.28, -0.585), (0.3, -0.585)]), s * 0.05)
        cv.shape(fm, sail[1], bevel=s * 0.02, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
        sm = fm
    cv.shape(line(T([(-0.31, -0.6), (0.34, -0.6)]), max(0.003, s * 0.014)), darken(hull, 0.15), bevel=0.002, gloss=0.3, shadow=0.1, outline=0.4, ow=0.003)
    # cargo jars on deck
    if cargo:
        for i in range(cargo):
            u = -0.32 + 0.64 * (i + 0.5) / cargo
            (jx, jy), = T([(u, -0.085)])
            cv.shape(jar(jx, jy, s * 0.09, s * 0.05), '#c87a48', bevel=s * 0.012, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    # steering oar
    so = union(line(T([(-0.36, -0.14), (-0.5, 0.08)]), max(0.003, s * 0.014)), ell(*T([(-0.49, 0.06)])[0], s * 0.02, s * 0.05))
    cv.shape(so, darken(hull, 0.05), bevel=0.003, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
    # hull
    hull_all = union(hm, stern, stem, hd)
    cv.shape(hull_all, vgrad(lighten(hull, 0.1), darken(hull, 0.3), base - s * 0.2, base + s * 0.06), bevel=s * 0.03, gloss=0.25, shadow=sh, outline=0.5, ow=0.005)
    wm = ribbon(T(cr([(-0.46, -0.085), (-0.3, -0.06), (0.0, -0.05), (0.3, -0.06), (0.47, -0.085)], 4)), s * 0.022, s * 0.022) * hm
    cv.over(wale, wm * 0.9)
    cv.over(lighten(hull, 0.3), ribbon(T(cr([(-0.46, -0.125), (-0.3, -0.092), (0.0, -0.082), (0.3, -0.092), (0.47, -0.122)], 4)), s * 0.01, s * 0.01) * 0.8)
    # oars
    if oars:
        ol_ = []
        for i in range(oars):
            u = -0.28 + 0.56 * i / max(1, oars - 1)
            ol_.append(T([(u, -0.045), (u - 0.07 + oar_ang, 0.09)]))
        om = lines(ol_, max(0.002, s * 0.008))
        thin(cv, om, '#d8b888', sh=0.1, ol=0.4, ow=0.003)
        allm.append(om)
    allm += [hull_all, sm]
    out = dict(hull=hull_all, sail=sm, all=union(*allm), T=T)
    if water is not None:
        cv.over(water, out['all'] * smooth(base - s * 0.006, base + s * 0.035, YN) * 0.93)
        cv.over('#ffffff', blur(out['hull'] * np.clip(1 - np.abs(YN - base) / (s * 0.012), 0, 1), 0.003) * 0.45)
    if lit is not None:
        rim(cv, out['all'], lit[0], lit[1], lit[2], lit[3], 0.006)
    if haze:
        cv.over(haze_col, out['all'] * haze)
    return out


def greek_ship(cv, cx, base, s, d=1, hull='#2a2420', wale='#a84a2c', sail='#ece2c8', swan='#efe8da', furled=False,
               lit=None, haze=0.0, haze_col='#ffffff', sh=0.3, eye=True, sailshade=0.3, water=None):
    """Greek round merchant ship (holkas) in profile, bow toward d: black hull, swan-neck stern, one square sail with
    a grid of brails.  Returns dict(hull, sail, all, T)."""
    T = P(cx, base, s, d)
    keel = cr([(0.45, 0.0), (0.3, 0.08), (0.0, 0.1), (-0.3, 0.08), (-0.44, 0.0)], 5)
    sheer = cr([(-0.47, -0.15), (-0.25, -0.12), (0.1, -0.115), (0.35, -0.13), (0.47, -0.165)], 5)
    hm = poly(T(keel + [(-0.47, -0.09)] + sheer + [(0.48, -0.08)]))
    neck = sline(T([(-0.45, -0.12), (-0.53, -0.22), (-0.55, -0.33), (-0.5, -0.41), (-0.43, -0.42), (-0.39, -0.38)]), s * 0.03)
    beak = poly(T([(-0.41, -0.4), (-0.35, -0.37), (-0.39, -0.355)]))
    rig = lines([T([(0.05, -0.7), (0.47, -0.165)]), T([(0.05, -0.7), (-0.44, -0.16)])], max(0.002, s * 0.005))
    thin(cv, rig, '#3a2e26', sh=0.0, ol=0.25, ow=0.003)
    cv.shape(line(T([(0.05, -0.1), (0.05, -0.71)]), max(0.004, s * 0.017)), '#6a4a30', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    if furled:
        sm = line(T([(-0.25, -0.61), (0.33, -0.61)]), s * 0.05)
        cv.shape(sm, sail, bevel=s * 0.02, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
    else:
        top = cr([(-0.27, -0.63), (0.05, -0.637), (0.34, -0.63)], 4)
        bot = cr([(0.35, -0.29), (0.15, -0.245), (-0.08, -0.25), (-0.28, -0.29)], 5)
        sm = poly(T(top + bot))
        cv.shape(sm, sail, bevel=s * 0.05, depth=1.1, gloss=0.12, shadow=sh * 0.6, outline=0.45, ow=0.005)
        x_l, x_r = T([(-0.28, 0)])[0][0], T([(0.35, 0)])[0][0]
        cv.mul(sm * hmask(x_r, x_l) * sailshade, 1.0)
        grid = lines([T([(u, -0.63), (u, -0.26)]) for u in (-0.17, -0.06, 0.05, 0.16, 0.27)] +
                     [T([(-0.28, v), (0.35, v)]) for v in (-0.53, -0.44, -0.35)], max(0.0015, s * 0.004))
        cv.mul(grid * sm, 0.28)
    cv.shape(line(T([(-0.28, -0.633), (0.36, -0.633)]), max(0.003, s * 0.014)), '#5a3e28', bevel=0.002, gloss=0.3, shadow=0.1, outline=0.4, ow=0.003)
    so = union(line(T([(-0.37, -0.15), (-0.465, 0.03)]), max(0.003, s * 0.014)), ell(*T([(-0.46, 0.02)])[0], s * 0.018, s * 0.035))
    cv.shape(so, '#5a3e28', bevel=0.003, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
    cv.shape(hm, vgrad(lighten(hull, 0.12), darken(hull, 0.3), base - s * 0.2, base + s * 0.08), bevel=s * 0.035, gloss=0.3, shadow=sh, outline=0.5, ow=0.005)
    cv.shape(union(neck, beak), swan, bevel=s * 0.012, gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)
    cv.over(wale, ribbon(T(cr([(-0.46, -0.11), (-0.25, -0.085), (0.1, -0.08), (0.35, -0.095), (0.47, -0.125)], 4)), s * 0.024, s * 0.024) * hm * 0.9)
    if eye:
        (ex, ey), = T([(0.4, -0.06)])
        cv.over('#f2ece0', ell(ex, ey, s * 0.022, s * 0.014))
        cv.over('#141010', ell(ex + d * s * 0.004, ey, s * 0.009))
    allm = union(hm, neck, sm, so)
    out = dict(hull=hm, sail=sm, all=allm, T=T)
    if water is not None:
        cv.over(water, allm * smooth(base - s * 0.006, base + s * 0.035, YN) * 0.93)
        cv.over('#ffffff', blur(hm * np.clip(1 - np.abs(YN - base) / (s * 0.012), 0, 1), 0.003) * 0.45)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.006)
    if haze:
        cv.over(haze_col, allm * haze)
    return out


def crab_claw(T, um, lean=0.0, h=0.62, w=0.16):
    """Crab-claw sail mask (spars meet low at um, curve up and apart, concave head)."""
    fwd = cr([(um, -0.1), (um + w * 0.6 + lean, -h * 0.55), (um + w + lean, -h)], 6)
    aft = cr([(um - w * 0.8 + lean, -h * 0.92), (um - w * 0.45 + lean, -h * 0.5), (um, -0.1)], 6)
    head = cr([(um + w + lean, -h), (um + w * 0.15 + lean, -h * 0.8), (um - w * 0.8 + lean, -h * 0.92)], 6)
    return poly(T(fwd + head[1:-1] + aft)), sline(T([(um, -0.1), (um + w * 0.6 + lean, -h * 0.55), (um + w * 1.05 + lean, -h * 1.02)]), 0.006), \
        sline(T([(um - w * 0.84 + lean, -h * 0.95), (um - w * 0.45 + lean, -h * 0.5), (um, -0.1)]), 0.006)


def canoe(cv, cx, base, s, d=1, hull='#141826', far='#222a40', sailc='#3a3c4c', spar='#1a1410', rimc='#8ab0ff', rima=0.5):
    """Double-hulled voyaging canoe in profile at night: two hulls (the far one a little higher), deck, thatched
    shelter, two crab-claw sails.  Returns dict(T, deck_v)."""
    T = P(cx, base, s, d)
    hullpts = cr([(-0.52, -0.2), (-0.47, -0.07), (-0.3, 0.02), (0.3, 0.02), (0.48, -0.05), (0.54, -0.16)], 6) + \
        cr([(0.54, -0.16), (0.44, -0.075), (0.2, -0.06), (-0.2, -0.06), (-0.45, -0.09), (-0.52, -0.2)], 6)
    farm = shift(poly(T(hullpts)), d * s * 0.035, -s * 0.03)
    cv.shape(farm, far, bevel=s * 0.02, gloss=0.1, shadow=0.0, outline=0.5, ow=0.004)
    # sails
    sails = []
    for (um, lean, h, w) in ((0.2, 0.03, 0.66, 0.17), (-0.16, 0.0, 0.58, 0.15)):
        sm, sp1, sp2 = crab_claw(T, um, lean, h, w)
        cv.shape(sm, sailc, bevel=s * 0.03, gloss=0.08, shadow=0.0, outline=0.45, ow=0.004)
        cv.mul(sm * lines([T([(um, -0.1), (um + w * (k / 3.0 - 0.4) * 2 + lean, -h * 0.9)]) for k in range(4)], 0.003), 0.35)
        cv.shape(union(sp1, sp2), spar, bevel=0.002, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
        sails.append(sm)
    # deck and shelter
    dm = rect(*[c for c in (min(T([(-0.36, -0.09)])[0][0], T([(0.38, -0.09)])[0][0]),)], base - s * 0.095,
              max(T([(-0.36, -0.09)])[0][0], T([(0.38, -0.09)])[0][0]), base - s * 0.06)
    cv.shape(dm, '#1c1a20', bevel=0.003, gloss=0.1, shadow=0.0, outline=0.45, ow=0.004)
    sh_m = poly(T([(-0.08, -0.09), (0.02, -0.25), (0.13, -0.09)]))
    cv.shape(sh_m, '#2c2620', bevel=s * 0.02, gloss=0.1, shadow=0.0, outline=0.45, ow=0.004)
    cv.mul(sh_m * lines([T([(-0.06 + 0.03 * k, -0.09), (0.02, -0.25)]) for k in range(7)], 0.003), 0.4)
    # near hull + steering paddle
    hm = poly(T(hullpts))
    cv.shape(hm, hull, bevel=s * 0.025, gloss=0.15, shadow=0.0, outline=0.5, ow=0.004)
    pad = union(line(T([(-0.4, -0.2), (-0.56, 0.06)]), 0.007), ell(*T([(-0.55, 0.05)])[0], s * 0.015, s * 0.04))
    cv.shape(pad, '#1c1610', bevel=0.002, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
    allm = union(hm, farm, dm, sh_m, *sails)
    if rimc:
        rim(cv, allm, rimc, 0.3, -1.0, rima, 0.005)
    return dict(T=T, all=allm, hull=hm)


# ==== SCENES
# -------------------------------------------------------------- 1. the voyage round Libya
@reg
def hz_sr_round_libya():
    """Dawn on the Red Sea: three striped-sail ships push off south toward the rising sun; on the quay an official
    in white linen watches beside a small obelisk while sailors carry the last jars aboard."""
    cv = Canvas(5501)
    rng = cv.rng
    hy = 0.52
    sx, sy = 0.575, 0.505
    cv.fill(stops([(0.0, '#283070'), (0.16, '#4e4a8c'), (0.31, '#a8668a'), (0.43, '#ee9266'), (hy, '#ffd488')]))
    n = noise(rng, 5, 3)
    cl = np.clip((n - 0.5) * 3.0, 0, 1) * smooth(0.04, 0.16, YN) * (1 - smooth(0.33, 0.45, YN))
    cv.over(stops([(0.0, '#5a4c8c'), (0.25, '#d8807e'), (0.42, '#ffb878')]), cl * 0.6)
    cv.add('#ffd090', cl * rmask(sx, sy, 0.55) * 0.55)
    godrays(cv, sx, sy, '#ffe2a8', n=11, strength=0.16, length=0.75, mask=band(-1, hy), seed=3)
    sun(cv, sx, sy, 0.043, core='#fffaea', halo='#ffbe6a', glow=0.95, spread=5.5)
    # far shore: hazy desert mountains across the water
    rm = ridge(rng, hy + 0.005, 0.085, XMIN - 0.1, 0.43, scale=5, base=hy + 0.01)
    cv.over(vgrad('#a87896', '#d89a8a', hy - 0.09, hy), rm)
    rm2 = ridge(rng, hy + 0.004, 0.03, 0.78, XMAX + 0.1, scale=7, base=hy + 0.01)
    cv.over('#d0968c', rm2 * 0.9)
    # turquoise sea, gold path
    cv.over(stops([(hy, '#a8e0c8'), (0.6, '#3ab4b4'), (0.78, '#168896'), (1.0, '#0b5868')]), band(hy, 1.1, 0.8))
    cv.add('#ffc070', np.clip(1 - np.abs(XN - sx) / (0.05 + (YN - hy) * 0.55), 0, 1) ** 1.5 * band(hy, 1.1) * 0.55)
    ripples(cv, hy, rng, '#e8fff4', a=0.2, n=260, dark=0.12)
    glitter(cv, sx, hy + 0.004, 1.0, 0.025, 0.32, '#fff2c8', rng, n=240, a=0.95)
    lit = ('#ffcf80', 0.7, -0.6, 0.75)
    # the far ships, already under way
    s3 = phoenician(cv, 0.865, 0.548, 0.11, 1, sail=('#b84a3a', '#f0dcc0'), oars=0, lit=lit, haze=0.35, haze_col='#f0b890', sh=0.0, water='#8ad4c4')
    s2 = phoenician(cv, 0.74, 0.628, 0.21, 1, sail=('#2a6a8a', '#f0e0c0'), oars=8, lit=lit, haze=0.18, haze_col='#f0b890', sh=0.0, water='#2eaab0')
    for s_ in (s2, s3):
        cv.add('#ff9a50', s_['sail'] * 0.18)
    cv.over('#ffe8b0', ells([(0.74, 0.632, 0.13, 0.004), (0.865, 0.55, 0.07, 0.003)]) * 0.35)
    # the quay
    qm = rect(XMIN - 0.1, 0.752, 0.31, 1.1)
    cv.shape(qm, vgrad('#d8b48a', '#7a5a44', 0.75, 1.0), bevel=0.012, gloss=0.15, shadow=0.0, outline=0.5)
    cv.over('#f2d0a0', rect(XMIN - 0.1, 0.752, 0.31, 0.79) * 0.7)
    blk = lines([((XMIN - 0.1, y), (0.31, y)) for y in (0.79, 0.85, 0.92, 0.99)] +
                [((x + (0.04 if k % 2 else 0), y0), (x + (0.04 if k % 2 else 0), y0 + 0.06)) for k, y0 in enumerate((0.79, 0.85, 0.92))
                 for x in np.arange(-0.2, 0.31, 0.09)], 0.003)
    cv.mul(blk * qm, 0.35)
    cv.add('#ffc080', qm * hmask(0.0, 0.31) * 0.15)
    cv.mul(rect(0.29, 0.79, 0.31, 1.1), 0.4)
    # the near ship at the quay, oars out
    s1 = phoenician(cv, 0.505, 0.865, 0.42, 1, sail=('#c23a28', '#f2e4c4'), oars=12, cargo=5, lit=lit, sh=0.25, oar_ang=0.03, water='#137c8c')
    cv.add('#ff9a50', s1['sail'] * 0.14)
    cv.over('#fff0c0', ells([(0.5, 0.875, 0.24, 0.006)]) * 0.3)
    # gangplank
    pk = poly([(0.285, 0.752), (0.3, 0.745), (0.395, 0.818), (0.38, 0.826)])
    cv.shape(pk, '#b08a5a', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.45, ow=0.004)
    # obelisk catching the first light
    K.obelisk(cv, 0.105, 0.76, 0.36, w=0.058, col='#c89a80', cap='#f8d880')
    cv.add('#ffc890', poly([(0.105, 0.4), (0.134, 0.76), (0.12, 0.76), (0.102, 0.45)]) * 0.35)
    # jars waiting on the quay
    for (x, b, h) in ((0.205, 0.765, 0.06), (0.235, 0.77, 0.065), (0.22, 0.755, 0.05)):
        cv.shape(jar(x, b, h, h * 0.55), '#c8784a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.45, ow=0.004)
    # the official in white linen with his papyrus roll
    hand, m, hh = person(cv, 0.175, 0.775, 0.17, '#f6f2e6', skin='#9a6444', d=1, arm=(70, 105), arm2=8, robe=0.02,
                         hat='hair', hatc='#141012', sh=0.3)
    rim(cv, m, '#ffd090', 0.8, -0.5, 0.7, 0.006)
    pr = rot(rrect(hand[0] - 0.009, hand[1] - 0.04, hand[0] + 0.009, hand[1] + 0.012, 0.006), -25, hand[0], hand[1])
    cv.shape(pr, '#f0e2b0', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    # sailors carrying the last jars aboard
    for (x, b, s, c, st) in ((0.285, 0.762, 0.15, '#c86a3a', 0.12), (0.4, 0.83, 0.13, '#8a5a8a', 0.1)):
        jx, jb = x - s * 0.1, b - s * 0.74
        jm = rot(jar(jx, jb, s * 0.4, s * 0.22), 28, jx, jb)
        cv.shape(jm, '#c8784a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.45, ow=0.004)
        hand, m, (hx, hy_, hr) = person(cv, x, b, s, '#b08060', skin='#8a5a3a', d=1, arm=(165, 200), arm2=(40, 60), stride=st,
                                        robe=0.42, robec=c, hat='cloth', hatc='#e8dcc0', sh=0.25)
        rim(cv, union(m, jm), '#ffd090', 0.8, -0.5, 0.6, 0.005)
    # a crew on deck at the oars
    for x in (0.47, 0.56, 0.64):
        hand, m, _ = person(cv, x, 0.828, 0.085, '#7a4a30', skin='#8a5a3a', d=1, arm=(100, 60), arm2=(90, 50), lean=0.4, hat='hair', hatc='#1a1010', sh=0.1)
        rim(cv, m, '#ffd090', 0.8, -0.5, 0.5, 0.004)
    birds(cv, [(0.67, 0.3), (0.72, 0.27), (0.4, 0.36)], 0.014, '#3a2a40', 0.8, 0.004)
    return fin(cv)


def baobab(cv, x, base, s, col='#8a7462', leaf='#4a7a36', haze=0.0, hc='#ffffff'):
    """Baobab: fat bottle trunk, stubby root-like branches, small flat leaf clusters."""
    trunk = spoly([(x - s * 0.17, base), (x - s * 0.15, base - s * 0.3), (x - s * 0.1, base - s * 0.6), (x + s * 0.1, base - s * 0.6),
                   (x + s * 0.15, base - s * 0.3), (x + s * 0.17, base)], 4)
    br = union(sline([(x - s * 0.06, base - s * 0.56), (x - s * 0.2, base - s * 0.72), (x - s * 0.34, base - s * 0.78)], s * 0.05),
               sline([(x, base - s * 0.58), (x - s * 0.02, base - s * 0.8), (x + s * 0.04, base - s * 0.9)], s * 0.05),
               sline([(x + s * 0.06, base - s * 0.56), (x + s * 0.2, base - s * 0.7), (x + s * 0.34, base - s * 0.76)], s * 0.05),
               sline([(x - s * 0.15, base - s * 0.68), (x - s * 0.18, base - s * 0.86)], s * 0.035),
               sline([(x + s * 0.16, base - s * 0.67), (x + s * 0.2, base - s * 0.84)], s * 0.035))
    crowns = ells([(x - s * 0.33, base - s * 0.81, s * 0.12, s * 0.05), (x + s * 0.04, base - s * 0.93, s * 0.15, s * 0.055),
                   (x + s * 0.34, base - s * 0.79, s * 0.13, s * 0.05), (x - s * 0.18, base - s * 0.89, s * 0.08, s * 0.04),
                   (x + s * 0.2, base - s * 0.87, s * 0.08, s * 0.04)])
    tm = union(trunk, br)
    cv.shape(tm, col, bevel=s * 0.06, gloss=0.2, shadow=0.15, outline=0.4, ow=0.004)
    cv.shape(crowns, leaf, bevel=s * 0.03, gloss=0.15, shadow=0.1, outline=0.4, ow=0.004)
    allm = union(tm, crowns)
    if haze:
        cv.over(hc, allm * haze)
    return allm


@reg
def hz_sr_round_libya_done():
    """Noon far down the African coast: the weathered ship runs west past baobabs; the sun stands high in the NORTH -
    on the sailors' right hand - and their short shadows fall south, toward us."""
    cv = Canvas(5502)
    rng = cv.rng
    hy = 0.515
    sx, sy = 0.71, 0.15
    cv.fill(stops([(0.0, '#123c98'), (0.22, '#2468c0'), (0.42, '#6aaedc'), (hy, '#cdeaf0')]))
    godrays(cv, sx, sy, '#fffbe0', n=9, strength=0.2, length=0.6, mask=band(-1, hy), seed=5, width=0.35)
    sun(cv, sx, sy, 0.05, core='#ffffff', halo='#fff6c8', glow=1.0, spread=6.0)
    # towering noon clouds over the coast
    for (x, y, s) in ((0.12, 0.43, 0.09), (0.3, 0.44, 0.07), (0.92, 0.42, 0.1), (1.12, 0.43, 0.08), (-0.12, 0.42, 0.08)):
        cm = ells([(x, y, s * 1.3, s * 0.45), (x - s * 0.5, y - s * 0.25, s * 0.55, s * 0.5), (x + s * 0.3, y - s * 0.45, s * 0.6, s * 0.6),
                   (x + s * 0.9, y - s * 0.1, s * 0.5, s * 0.4)], soft=2.0)
        cv.shape(cm, vgrad('#ffffff', '#b8cce0', y - s, y + s * 0.4), bevel=s * 0.4, gloss=0.1, shadow=0.0, outline=0.0)
    # the green coast with baobabs
    lm = ridge(rng, hy, 0.022, scale=9, base=hy + 0.01, taper=0.001)
    cv.over(vgrad('#5a9a48', '#3a6a34', hy - 0.025, hy), lm)
    cv.over('#f0e0b0', band(hy - 0.004, hy + 0.003) * 0.9)
    for (x, s) in ((0.04, 0.1), (0.17, 0.13), (0.33, 0.09), (0.5, 0.12), (0.62, 0.08), (0.86, 0.14), (1.0, 0.1), (1.18, 0.12), (-0.16, 0.12)):
        baobab(cv, x, hy - 0.004, s, haze=0.28, hc='#c8e0e8')
    for x in np.arange(-0.24, 1.3, 0.05):
        cv.shape(ell(x + rng.random() * 0.03, hy - 0.006, 0.02 + 0.015 * rng.random(), 0.01), '#4a8a3a', bevel=0.006, gloss=0.1, shadow=0.0, outline=0.3, ow=0.003)
    # deep blue sea
    cv.over(stops([(hy, '#3a96cc'), (0.66, '#1a62b0'), (1.0, '#0a2a68')]), band(hy + 0.003, 1.1, 0.8))
    ripples(cv, hy + 0.003, rng, '#ffffff', a=0.3, n=300, dark=0.15)
    glitter(cv, sx, hy + 0.01, 0.62, 0.03, 0.1, '#ffffff', rng, n=60, a=0.6)
    # the ship's shadow on the water falls toward us (south)
    cv.mul(blur(poly([(0.2, 0.8), (0.78, 0.8), (0.74, 0.9), (0.16, 0.9)]), 0.02), 0.35)
    # the weathered ship, westbound (to the left)
    S = 0.62
    T = P(0.47, 0.8, S, -1)
    sh_ = phoenician(cv, 0.47, 0.8, S, -1, hull='#7a6048', wale='#8a6a4a', sail=('#a85a40', '#e6d6b4'), oars=0, patched=True,
                     lit=('#fffae0', 0.4, -1.0, 0.6), sh=0.2, water='#1c5eaa')
    cv.add('#fff0c0', sh_['sail'] * 0.12)
    # bow wave and wake
    fo = union(ell(0.165, 0.81, 0.045, 0.014), ell(0.21, 0.818, 0.05, 0.01), ell(0.86, 0.812, 0.08, 0.006))
    cv.over('#ffffff', blur(fo, 0.004) * 0.85)
    cv.over('#ffffff', blur(ell(0.5, 0.826, 0.3, 0.006), 0.004) * 0.35)
    # deck: the far gunwale and planking, lit by the high sun
    dk = poly(T(cr([(-0.44, -0.13), (-0.3, -0.093), (0.0, -0.083), (0.3, -0.093), (0.45, -0.125)], 4) +
                cr([(0.42, -0.15), (0.3, -0.122), (0.0, -0.112), (-0.3, -0.122), (-0.42, -0.155)], 4)))
    cv.shape(dk, '#c8a878', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.45, ow=0.004)
    yd = 0.8 - 0.098 * S
    # crew: one points at the sun, the others stare; the helmsman studies his own shadow
    crew = ((0.255, 0.145, '#c86a3a', 138, 12, 1, -0.15), (0.355, 0.13, '#3a6a8a', (112, 232), 15, 1, -0.1),
            (0.5, 0.14, '#d8c8a0', 162, 158, 1, -0.05))
    for (x, s, c, a1, a2, d, ln) in crew:
        cv.mul(blur(ell(x - 0.012, yd + 0.012, s * 0.16, s * 0.05), 0.004), 0.55)
        hand, m, _ = person(cv, x, yd, s, '#a87050', skin='#8a5a3a', d=d, arm=a1, arm2=a2, lean=ln, robe=0.42, robec=c,
                            hat='hair', hatc='#1a1210', sh=0.0)
        rim(cv, m, '#fffae0', 0.4, -1.0, 0.7, 0.005)
    # the helmsman at the steering oar, head bowed over the shadow at his feet
    hx = 0.72
    cv.mul(blur(poly([(hx - 0.03, yd + 0.002), (hx + 0.01, yd + 0.002), (hx - 0.005, yd + 0.04), (hx - 0.05, yd + 0.04)]), 0.003), 0.6)
    hand, m, _ = person(cv, hx, yd, 0.15, '#a87050', skin='#8a5a3a', d=-1, arm=(60, 20), arm2=(70, 30), lean=0.9, robe=0.42,
                        robec='#5a7a4a', hat='hair', hatc='#1a1210', sh=0.0)
    rim(cv, m, '#fffae0', 0.4, -1.0, 0.7, 0.005)
    birds(cv, [(0.2, 0.25), (0.26, 0.21), (0.85, 0.33)], 0.016, '#f4f4f0', 0.9, 0.005)
    return fin(cv)


# -------------------------------------------------------------- 2. the city of a million
def quad_map(bl, br, fr, fl):
    """(u, v) in 0..1 on a quadrilateral (back-left, back-right, front-right, front-left) -> picture point."""
    def f(u, v):
        tx, ty = bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u
        bx, by = fl[0] + (fr[0] - fl[0]) * u, fl[1] + (fr[1] - fl[1]) * u
        return (tx + (bx - tx) * v, ty + (by - ty) * v)
    return f


def aqueduct(cv, p0, p1, h0, h1, n, col, haze=0.0, hc='#ffffff', tiers=1, lit_side=-1):
    """Arcade of n arches from p0 (base point, pier height h0) to p1 (height h1), perspective by linear shrink."""
    body, holes = [], []
    for i in range(n):
        t0, t1 = i / float(n), (i + 1) / float(n)
        xa, ya = p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0
        xb, yb = p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1
        ha, hb = h0 + (h1 - h0) * t0, h0 + (h1 - h0) * t1
        body.append([(xa, ya), (xb, yb), (xb, yb - hb), (xa, ya - ha)])
        span = xb - xa
        pw = span * 0.24
        hh = (ha + hb) / 2
        for k in range(tiers):
            y_bot = (ya + yb) / 2 - hh * (k / float(tiers))
            top = y_bot - hh / tiers * 0.78
            r = (span - pw) / 2
            cxm = (xa + xb) / 2
            holes.append((cxm, y_bot, top, r))
    bm = polys(body)
    hm = Z()
    for (cxm, yb_, top, r) in holes:
        hm = union(hm, rect(cxm - abs(r), top + abs(r), cxm + abs(r), yb_ + 0.01), ell(cxm, top + abs(r), abs(r), abs(r) * 1.0))
    m = sub(bm, hm)
    cv.shape(m, col, bevel=0.004, gloss=0.15, shadow=0.0, outline=0.4, ow=0.004)
    if haze:
        cv.over(hc, m * haze)
    return m


def roofs(cv, rng, y0, y1, x0, x1, s0, s1, wall='#efe0c4', roof='#c8583a', haze=0.0, hc='#ffffff', lightx=-1, density=1.0):
    """Rows of little houses with tiled roofs between y0 (far, size s0) and y1 (near, size s1), drawn back to front in
    a few union passes.  Light from the side lightx."""
    rows = max(2, int((y1 - y0) / max(0.012, s0 * 0.55)))
    for r_ in range(rows):
        t = r_ / float(max(1, rows - 1))
        y = y0 + (y1 - y0) * t
        s = s0 + (s1 - s0) * t
        walls, sides, rfs, rshade, wins = [], [], [], [], []
        x = x0 - rng.random() * s
        while x < x1:
            w = s * (0.8 + 0.7 * rng.random())
            h = s * (0.45 + 0.5 * rng.random())
            if rng.random() < density:
                b = y + (rng.random() - 0.5) * s * 0.3
                walls.append([(x, b), (x + w, b), (x + w, b - h), (x, b - h)])
                sd = w * 0.28
                sides.append([(x + w, b), (x + w + sd, b - sd * 0.5), (x + w + sd, b - h - sd * 0.5), (x + w, b - h)])
                rh = s * 0.32
                rfs.append([(x - s * 0.04, b - h), (x + w + s * 0.04, b - h), (x + w + sd, b - h - sd * 0.5 - rh * 0.4), (x + w * 0.5 + sd * 0.5, b - h - rh), (x + sd * 0.2, b - h - rh * 0.6)])
                rshade.append([(x + w * 0.5 + sd * 0.5, b - h - rh), (x + w + sd, b - h - sd * 0.5 - rh * 0.4), (x + w + s * 0.04, b - h)])
                if s > 0.02 and rng.random() < 0.8:
                    wx = x + w * (0.2 + 0.4 * rng.random())
                    wins.append((wx, b - h * 0.62, wx + s * 0.1, b - h * 0.4))
            x += w * (0.9 + 0.3 * rng.random())
        wm, sm, rm, rsm = polys(walls), polys(sides), polys(rfs), polys(rshade)
        cv.over(wall, wm)
        cv.over(darken(wall, 0.32), sm)
        cv.over(roof, rm)
        cv.over(darken(roof, 0.3), rsm * rm)
        if wins:
            cv.over(darken(wall, 0.6), rects(wins) * wm * 0.8)
        allm = union(wm, sm, rm)
        cv.over('#2a1810', np.clip(allm - ndi.grey_erosion(allm, size=(3, 3)), 0, 1) * 0.35)
        if haze:
            cv.over(hc, allm * haze * (1 - t * 0.7))


@reg
def hz_sr_city_of_a_million():
    """A hall of columns in the afternoon: architects lean over a great painted city plan; between the columns the
    red roofs of the town spread toward the hills, where a new aqueduct strides across the plain."""
    cv = Canvas(5503)
    rng = cv.rng
    # ---- the view between the columns (own canvas)
    vw = Canvas(55031)
    vw.fill(stops([(0.0, '#7aaad4'), (0.22, '#c8d4c8'), (0.38, '#f4d8a0'), (0.6, '#f0c890')]))
    n = noise(vw.rng, 4, 3)
    vw.over('#fff4dc', np.clip((n - 0.55) * 2.5, 0, 1) * (1 - smooth(0.2, 0.32, YN)) * 0.6)
    vw.over('#b8a890', ridge(vw.rng, 0.4, 0.09, scale=3) * 0.85)
    vw.over('#9a9a78', ridge(vw.rng, 0.42, 0.05, scale=5) * 0.9)
    vw.over(vgrad('#c0b07a', '#a89a68', 0.4, 0.6), band(0.415, 1.1))
    aqueduct(vw, (-0.15, 0.47), (1.15, 0.42), 0.15, 0.06, 15, '#e8c890', haze=0.15, hc='#f4d8a0')
    roofs(vw, vw.rng, 0.46, 0.62, XMIN - 0.05, XMAX + 0.05, 0.022, 0.05, haze=0.35, hc='#f4dcb0')
    cv.img = vw.img.copy()
    # ---- floor
    fl = band(0.585, 1.1)
    cv.over(vgrad('#c8a678', '#7a5a3c', 0.585, 1.0), fl)
    vp = (0.5, 0.25)
    cv.mul(lines([((vp[0] + (x - vp[0]) * 0.31, 0.585), (x, 1.1)) for x in np.arange(-0.9, 1.9, 0.16)] +
                 [((XMIN, y), (XMAX, y)) for y in (0.61, 0.645, 0.7, 0.78, 0.9)], 0.003) * fl, 0.25)
    # ---- back colonnade with balustrade: columns backlit, warm sun from the back-left lays light on the floor
    xs = (0.035, 0.27, 0.5, 0.73, 0.965)
    for i in range(len(xs) - 1):
        a, b = xs[i] + 0.045, xs[i + 1] - 0.045
        pm = poly([(a, 0.585), (b, 0.585), (b + 0.2, 0.75), (a + 0.12, 0.75)], soft=4.0)
        cv.add('#ffcf80', pm * 0.35)
        cv.add('#ffe6b0', blur(poly([(a, 0.05), (b, 0.05), (b + 0.2, 0.75), (a + 0.12, 0.75)]), 0.02) * 0.2)
    cv.shape(rect(XMIN - 0.1, 0.545, XMAX + 0.1, 0.59), '#b89a72', bevel=0.006, gloss=0.2, shadow=0.0, outline=0.45)
    cv.shape(rects([(x - 0.006, 0.553, x + 0.006, 0.585) for x in np.arange(-0.24, 1.26, 0.03)]), '#a88a62', bevel=0.003, shadow=0.0, outline=0.35)
    cv.shape(rect(XMIN - 0.1, 0.537, XMAX + 0.1, 0.553), '#c8aa80', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.45)
    for x in xs:
        cm = union(rect(x - 0.036, 0.075, x + 0.036, 0.6), rect(x - 0.05, 0.06, x + 0.05, 0.09), rect(x - 0.048, 0.585, x + 0.048, 0.615))
        cv.shape(cm, hgrad('#e8c898', '#6a4c34', x - 0.04, x + 0.03), bevel=0.02, depth=1.3, gloss=0.2, shadow=0.0, outline=0.5)
        cv.mul(lines([((x + k * 0.012, 0.09), (x + k * 0.012, 0.585)) for k in (-2, -1, 0, 1, 2)], 0.0025) * cm, 0.25)
        cv.mul(blur(poly([(x - 0.03, 0.6), (x + 0.03, 0.6), (x + 0.26, 0.76), (x + 0.17, 0.76)]), 0.01), 0.3)
    cv.shape(rect(XMIN - 0.1, -0.1, XMAX + 0.1, 0.065), vgrad('#5a4230', '#8a6a4a', -0.1, 0.065), bevel=0.012, gloss=0.2, shadow=0.4, outline=0.5)
    cv.over('#c8a070', rect(XMIN - 0.1, 0.05, XMAX + 0.1, 0.06) * 0.7)
    # ---- the great table and the painted plan
    tbl = poly([(0.15, 0.665), (0.85, 0.665), (0.98, 0.9), (0.02, 0.9)])
    cv.shape(tbl, vgrad('#8a5a34', '#6a4024', 0.665, 0.9), bevel=0.01, gloss=0.25, shadow=0.45, outline=0.5)
    cv.shape(rect(0.02, 0.9, 0.98, 0.95), '#4a2c18', bevel=0.008, gloss=0.2, shadow=0.0, outline=0.5)
    q = quad_map((0.205, 0.68), (0.795, 0.68), (0.9, 0.885), (0.1, 0.885))
    pm = poly([q(0, 0), q(1, 0), q(1, 1), q(0, 1)])
    cv.shape(pm, vgrad('#f4e6c0', '#dcc89a', 0.68, 0.885), bevel=0.006, gloss=0.15, shadow=0.3, outline=0.4)
    cv.add('#ffd890', pm * hmask(0.9, 0.1) * 0.12)
    blocks = []
    for i in range(7):
        for j in range(6):
            u0, v0 = 0.1 + i * 0.115, 0.12 + j * 0.13
            if 0.38 < u0 < 0.62 and 0.34 < v0 < 0.56:
                continue
            if rng.random() < 0.85:
                blocks.append([q(u0, v0), q(u0 + 0.09, v0), q(u0 + 0.09, v0 + 0.1), q(u0, v0 + 0.1)])
    cv.over('#d08a5a', polys(blocks) * 0.75)
    cv.over('#7ab060', ells([(*q(0.2, 0.3), 0.04, 0.012), (*q(0.82, 0.25), 0.035, 0.01)]) * 0.9)
    fm = poly([q(0.4, 0.37), q(0.6, 0.37), q(0.6, 0.55), q(0.4, 0.55)])
    cv.over('#fbf6e8', fm)
    cv.over('#b84a30', poly([q(0.46, 0.38), q(0.54, 0.38), q(0.54, 0.43), q(0.46, 0.43)]))
    am = ell(*q(0.76, 0.72), 0.05, 0.016)
    cv.over('#c89048', am)
    cv.over('#e8d0a0', ell(*q(0.76, 0.72), 0.03, 0.009))
    cv.over('#3a7ac0', line([q(u, 0.6 + 0.25 * u + 0.05 * math.sin(u * 7)) for u in np.linspace(0, 1, 14)], 0.007))
    cv.over('#3a8ad0', line([q(1.0, 0.06), q(0.62, 0.38)], 0.005))
    cv.over('#8a3020', lines([[q(1.0 - 0.38 * t, 0.06 + 0.32 * t), q(1.0 - 0.38 * t + 0.01, 0.06 + 0.32 * t - 0.012)] for t in np.linspace(0.05, 0.95, 9)], 0.003))
    cv.over('#6a2a1a', line([q(0.05, 0.08), q(0.95, 0.08), q(0.95, 0.94), q(0.05, 0.94), q(0.05, 0.08)], 0.004) * 0.8)
    cv.mul(lines([[q(0.1 + i * 0.115 - 0.012, 0.06), q(0.1 + i * 0.115 - 0.012, 0.95)] for i in range(8)] +
                 [[q(0.06, 0.12 + j * 0.13 - 0.015), q(0.94, 0.12 + j * 0.13 - 0.015)] for j in range(7)], 0.0025) * pm, 0.35)
    # weights on the corners, dividers and a rule on the plan
    for (u, v) in ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)):
        x, y = q(u, v)
        cv.shape(ell(x, y - 0.006, 0.022, 0.014), '#8a8a90', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.45, ow=0.004)
    d0 = q(0.3, 0.62)
    cv.shape(lines([(d0, (d0[0] + 0.05, d0[1] - 0.06)), ((d0[0] + 0.08, d0[1] + 0.005), (d0[0] + 0.05, d0[1] - 0.06))], 0.005), '#c89a40', bevel=0.002, gloss=0.6, shadow=0.3, outline=0.4, ow=0.003)
    cv.shape(rot(rect(0.62, 0.84, 0.82, 0.852), -8, 0.72, 0.846), '#e0c890', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.45, ow=0.003)
    # ---- the architects
    lit = ('#ffd890', -0.9, -0.5, 0.7)
    hand, m, hh = person(cv, 0.5, 0.735, 0.3, '#3a7a8a', skin='#c88a60', d=-1, arm=(100, 140), arm2=(60, 95), lean=0.35,
                         robe=0.22, hat='hair', hatc='#e8e4dc', sh=0.0)
    rim(cv, m, lit[0], lit[1], lit[2], 0.8, 0.007)
    cv.shape(line([hand, (hand[0] - 0.09, hand[1] + 0.14)], 0.006), '#5a3a20', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
    hand, m, hh = person(cv, 0.14, 0.985, 0.36, '#f0ead8', skin='#d8a07a', d=1, arm=(80, 55), arm2=(60, 40), lean=0.6,
                         robe=0.25, hat='hair', hatc='#2a1a10', sh=0.3)
    rim(cv, m, lit[0], lit[1], lit[2], 0.8, 0.007)
    hand, m, hh = person(cv, 0.86, 0.985, 0.36, '#c8783a', skin='#a06a44', d=-1, arm=(150, 160), arm2=(60, 100), lean=0.15,
                         robe=0.25, hat='hair', hatc='#1a1008', sh=0.3)
    rim(cv, m, lit[0], lit[1], lit[2], 0.6, 0.007)
    cv.add('#ffe0a0', blur(band(-1, 0.6), 0.05) * 0.05)
    return fin(cv)


def tiny_crowd(cv, pts, cols, rng, skin=SKINS, lit=None, arms=0.3):
    """Many tiny people (x, base, size) drawn in a few passes: body blobs by colour, heads, a few raised arms."""
    groups, heads, armsl = {}, {}, []
    for i, (x, b, s) in enumerate(pts):
        c = cols[int(rng.integers(0, len(cols)))]
        groups.setdefault(c, []).append((x, b - s * 0.38, s * 0.16, s * 0.36))
        heads.setdefault(skin[int(rng.integers(0, len(skin)))], []).append((x, b - s * 0.86, s * 0.11, s * 0.11))
        if rng.random() < arms:
            sg = 1 if rng.random() < 0.5 else -1
            armsl.append(((x + sg * s * 0.1, b - s * 0.66), (x + sg * s * 0.22, b - s * 1.05)))
    for c, es in groups.items():
        m = ells(es, soft=0.7)
        cv.shape(m, c, bevel=0.003, gloss=0.2, shadow=0.15, outline=0.45, ow=0.003)
    if armsl:
        am = Z()
        for (p, q_) in armsl:
            am = union(am, line([p, q_], max(0.003, abs(q_[1] - p[1]) * 0.22)))
        cv.shape(am, '#c8906a', bevel=0.002, shadow=0.0, outline=0.4, ow=0.003)
    for sk, es in heads.items():
        cv.shape(ells(es, soft=0.7), sk, bevel=0.003, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
    if lit is not None:
        allm = union(*[ells(es, soft=0.7) for es in groups.values()])
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.004)


def smoke_wisps(cv, rng, n, x0, x1, y0, y1, col='#f2e2c0', a=0.35, h=0.12):
    m = Z()
    for _ in range(n):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        hh = h * (0.6 + 0.8 * rng.random())
        ph = rng.random() * 6
        pts = [(x + 0.012 * math.sin(ph + t * 5) * t + 0.03 * t * t, y - hh * t) for t in np.linspace(0, 1, 10)]
        m = union(m, line(pts, 0.006 + 0.004 * rng.random()))
    m = blur(m, 0.004)
    cv.over(col, m * a)


@reg
def hz_sr_city_of_a_million_done():
    """A vast ancient metropolis at its height in golden late-afternoon haze: hills crowded with roofs, an
    amphitheatre, a great temple, aqueducts from the far mountains, and a forum packed with people around a gilded
    bronze column that gleams in the sun."""
    cv = Canvas(5504)
    rng = cv.rng
    cv.fill(stops([(0.0, '#c88a58'), (0.12, '#e8b878'), (0.26, '#f8dca4'), (0.34, '#f2d098')]))
    sun(cv, 0.06, 0.1, 0.04, core='#fff6dc', halo='#ffd080', glow=0.8, spread=6.0)
    godrays(cv, 0.06, 0.1, '#ffe8b8', n=10, strength=0.12, length=1.1, seed=11)
    # far mountains and the plain
    cv.over('#b89a9a', ridge(rng, 0.29, 0.08, scale=3, soft=1.5) * 0.85)
    cv.over('#a8968a', ridge(rng, 0.305, 0.045, scale=6, soft=1.2) * 0.9)
    cv.over(vgrad('#c8b07c', '#b8a070', 0.3, 0.42), band(0.3, 1.1, 1.2))
    aqueduct(cv, (-0.25, 0.335), (0.42, 0.43), 0.02, 0.075, 18, '#f6e2b8', haze=0.12, hc='#f4dcae')
    aqueduct(cv, (1.25, 0.325), (0.74, 0.4), 0.016, 0.05, 12, '#f6e2b8', haze=0.15, hc='#f4dcae')
    # the far city, climbing two hills
    hl = union(ell(0.02, 0.47, 0.26, 0.08), ell(0.84, 0.46, 0.22, 0.09))
    cv.over('#b89a6a', hl * band(-1, 0.5) * 0.9)
    roofs(cv, rng, 0.385, 0.47, XMIN - 0.05, XMAX + 0.05, 0.012, 0.022, haze=0.5, hc='#f4dcae', density=0.9)
    # great temple on the right hill
    K.temple(cv, 0.8, 0.43, 0.2, 0.15, n=6, col='#f4ecdc', tym='#d8c8a8')
    cv.shape(poly([(0.69, 0.33), (0.91, 0.33), (0.885, 0.31), (0.715, 0.31)]), '#c8583a', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.4)
    cv.over('#f4dcae', rect(0.68, 0.27, 0.93, 0.44) * 0.18)
    roofs(cv, rng, 0.48, 0.585, XMIN - 0.05, XMAX + 0.05, 0.022, 0.032, haze=0.32, hc='#f4dcae', density=0.95)
    # amphitheatre on the left: oval of arcades round a sandy arena
    acx, acy, arx, ary = 0.22, 0.525, 0.17, 0.06
    body = union(ell(acx, acy, arx, ary), rect(acx - arx, acy, acx + arx, acy + 0.055), ell(acx, acy + 0.055, arx, ary * 0.8))
    cv.shape(body, hgrad('#fbe8c4', '#b8956a', acx - arx, acx + arx), bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    arcade = Z()
    for (yy, hh) in ((acy + 0.012, 0.018), (acy + 0.045, 0.02)):
        for k in range(17):
            t = (k + 0.5) / 17.0
            x = acx - arx * math.cos(math.pi * t)
            w = 0.0065 * math.sin(math.pi * t) + 0.0015
            y = yy + ary * 0.8 * math.sin(math.pi * t) - 0.006
            arcade = union(arcade, rect(x - w, y - hh * 0.4, x + w, y + hh * 0.5), ell(x, y - hh * 0.4, w, w))
    cv.over('#5a3a24', arcade * body * 0.8)
    cv.over('#8a6a48', ell(acx, acy - 0.002, arx * 0.82, ary * 0.74))
    cv.over('#a88a62', ell(acx, acy, arx * 0.66, ary * 0.56))
    cv.over('#ecd49c', ell(acx, acy + 0.002, arx * 0.4, ary * 0.32))
    cv.mul(ell(acx + 0.03, acy - 0.01, arx * 0.75, ary * 0.6) * ell(acx, acy - 0.002, arx * 0.82, ary * 0.74), 0.25)
    # middle city in front of it
    roofs(cv, rng, 0.6, 0.65, XMIN - 0.05, XMAX + 0.05, 0.032, 0.04, haze=0.2, hc='#f4dcae', density=0.95)
    smoke_wisps(cv, rng, 30, -0.1, 1.1, 0.4, 0.64, '#fbeed4', 0.5, 0.15)
    # the forum: paving in perspective, flanked by colonnades, a temple at the far end
    fq = quad_map((0.33, 0.645), (0.67, 0.645), (1.18, 1.05), (-0.18, 1.05))
    fm = poly([fq(0, 0), fq(1, 0), fq(1, 1), fq(0, 1)])
    cv.shape(fm, vgrad('#ead6ae', '#c8ac80', 0.645, 1.0), bevel=0.0, gloss=0.0, shadow=0.3, outline=0.4)
    cv.mul(lines([[fq(u, 0), fq(u, 1)] for u in np.linspace(0.1, 0.9, 9)] + [[fq(0, v), fq(1, v)] for v in (0.08, 0.18, 0.32, 0.52, 0.8)], 0.0025) * fm, 0.2)
    K.temple(cv, 0.5, 0.655, 0.2, 0.15, n=6, col='#f6eedc', tym='#e0c890')
    cv.add('#ffd890', rect(0.38, 0.5, 0.5, 0.66) * 0.12)
    for side in (0, 1):
        cols_ = []
        for k in range(10):
            v = (k / 9.0) ** 1.6 * 0.86
            x, y = fq(side * 1.0, v)
            h = 0.05 + v * 0.16
            w = 0.004 + v * 0.008
            x = x + (0.012 if side == 0 else -0.012) * (1 + v * 2)
            cols_.append((x - w, y - h, x + w, y))
        cv.shape(rects(cols_), '#f2e6cc', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.45, ow=0.004)
        cv.shape(poly([(c[0] - 0.01, c[1] - 0.012 - 0.03 * (k / 9.0)) for k, c in enumerate(cols_)] +
                      [(c[2] + 0.01, c[1] + 0.003) for c in reversed(cols_)]), '#c8583a' if side else '#b8503a', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.45)
        if side == 1:
            cv.mul(rects(cols_), 0.3)
    # the crowd that fills the forum
    pts = []
    for _ in range(230):
        u, v = 0.08 + 0.84 * rng.random(), rng.random() ** 0.8
        x, y = fq(u, 0.03 + v * 0.97)
        if abs(x - 0.6) < 0.05 and y > 0.8:
            continue
        pts.append((x, y, 0.016 + v * 0.07))
    pts.sort(key=lambda p: p[1])
    pc = ['#c84a3a', '#f0e8d8', '#3a6aa8', '#d8a040', '#7a4a8a', '#4a8a5a', '#e8c8a0', '#a83a5a']
    k = len(pts) // 3
    for part in (pts[:k], pts[k:2 * k], pts[2 * k:]):
        tiny_crowd(cv, part, pc, rng, lit=('#ffe0a0', -1.0, -0.6, 0.5), arms=0.25)
    # the gilded column, blazing in the low sun
    gx, gb, gt = 0.6, 0.93, 0.47
    cv.mul(blur(poly([(gx + 0.02, gb), (gx + 0.035, gb), (gx + 0.3, gb + 0.05), (gx + 0.25, gb + 0.06)]), 0.006), 0.35)
    cv.shape(rect(gx - 0.035, gb - 0.06, gx + 0.035, gb), '#f2ead8', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    colm = union(rect(gx - 0.013, gt + 0.03, gx + 0.013, gb - 0.06), rect(gx - 0.02, gt + 0.02, gx + 0.02, gt + 0.04))
    cv.glow(colm, '#ffd060', 0.03, 0.8)
    cv.shape(colm, hgrad('#fff4b0', '#a8701c', gx - 0.012, gx + 0.014), bevel=0.01, gloss=0.8, shadow=0.0, outline=0.5)
    st = union(ell(gx, gt - 0.008, 0.008), poly([(gx - 0.011, gt + 0.02), (gx - 0.008, gt), (gx + 0.008, gt), (gx + 0.012, gt + 0.02)]),
               line([(gx + 0.006, gt + 0.004), (gx + 0.02, gt - 0.03)], 0.006))
    cv.shape(st, '#ffd860', bevel=0.004, gloss=0.8, shadow=0.0, outline=0.5, ow=0.004)
    cv.glow(st, '#ffe080', 0.03, 0.6)
    sparkles(cv, 8, gx - 0.015, gt - 0.03, gx + 0.01, gb - 0.08, '#ffffff', 0.002, 0.006, a=1.0, glow=0.8)
    # gold haze of a thousand hearths, thicker with distance
    cv.over('#f6d8a0', (1 - smooth(0.3, 0.75, YN)) * 0.16)
    cv.add('#ffc870', hmask(0.6, -0.2) * 0.1)
    return fin(cv)


# -------------------------------------------------------------- 3. the voyage to Thule
def floes(cv, rng, y0, y1, x0, x1, n, s0, s1, top='#eef4fa', side='#7a9ab8', rimc='#ffd890', rima=0.6, bands=4, flat=0.32,
          skip=None, shade=None):
    """Irregular ice plates in perspective (small and far at y0, big and near at y1), back to front."""
    items = []
    for _ in range(n):
        t = rng.random() ** 0.85
        y = y0 + (y1 - y0) * t
        s = s0 + (s1 - s0) * t
        x = x0 + (x1 - x0) * rng.random()
        if skip is not None and skip(x, y):
            continue
        k = int(rng.integers(6, 10))
        pts = []
        for j in range(k):
            a = 2 * math.pi * j / k + rng.random() * 0.4
            r = s * (0.6 + 0.6 * rng.random())
            pts.append((x + r * math.cos(a), y + r * math.sin(a) * flat))
        items.append((y, s, pts))
    items.sort(key=lambda it: it[0])
    per = max(1, len(items) // bands + 1)
    for b in range(0, len(items), per):
        grp = items[b:b + per]
        tops = [it[2] for it in grp]
        sides = [[(px, py + it[1] * 0.07) for (px, py) in it[2]] for it in grp]
        sm, tm = polys(sides, 0.8), polys(tops, 0.8)
        cv.over(side, sm)
        cv.over('#1a2430', np.clip(sm - ndi.grey_erosion(sm, size=(3, 3)), 0, 1) * 0.3)
        cv.over(top if shade is None else shade, tm)
        if shade is None:
            cv.mul(tm * vmask(y0 - 0.1, y1 + 0.1) * 0.12, 1.0)
        if rimc:
            rim(cv, tm, rimc, 0.4, -1.0, rima, 0.005)
    return items


@reg
def hz_sr_thule():
    """A Greek merchant ship runs north along a rocky green coast under a pale silver sky; a local fisherman in a skin
    boat alongside points the way north, while the scholar at the bow holds his tablet and measuring rod."""
    cv = Canvas(5505)
    rng = cv.rng
    hy = 0.555
    cv.fill(stops([(0.0, '#7c8ea4'), (0.2, '#a8b6c6'), (0.42, '#d0d8de'), (hy, '#e6eaea')]))
    # layered silver stratus and a veiled sun in the north
    for (y, h, a, c) in ((0.12, 0.05, 0.45, '#eef2f4'), (0.22, 0.04, 0.35, '#8c9cb0'), (0.33, 0.035, 0.4, '#f2f4f2'), (0.42, 0.03, 0.3, '#9eacba')):
        mist(cv, y, h, c, a, rng, scale=4)
    cv.add('#fff8e8', rmask(0.8, 0.3, 0.45) ** 2 * 0.55)
    cv.over('#fffcf2', ell(0.8, 0.3, 0.035, soft=6.0) * 0.8)
    cv.add('#fff4dc', np.clip(1 - np.abs(YN - hy) / 0.05, 0, 1) * hmask(0.4, 1.0) * 0.35)
    # the far coast running north, then the near headland with its green top and sea stacks
    far = ridge(rng, hy + 0.003, 0.05, 0.4, 0.86, scale=6, taper=0.12, base=hy + 0.01)
    cv.over('#a4b2b0', far * 0.9)
    cv.over('#c8d2d0', far * 0.35)
    # green slopes falling to a sheer rock face at the sea
    land = poly([(XMIN - 0.1, 0.3), (0.0, 0.285), (0.1, 0.3), (0.2, 0.33), (0.28, 0.37), (0.33, 0.4), (0.33, 0.57), (XMIN - 0.1, 0.57)], soft=1.0)
    cv.shape(land, vgrad('#7ea866', '#4e7a44', 0.28, 0.5), bevel=0.015, gloss=0.12, shadow=0.0, outline=0.45)
    cv.mul(land * np.clip((noise(rng, 12, 3) - 0.45) * 2.0, 0, 1), 0.25)
    face = poly([(0.12, 0.575), (0.14, 0.47), (0.2, 0.42), (0.27, 0.395), (0.33, 0.4), (0.36, 0.43), (0.385, 0.5), (0.395, 0.575)], soft=1.0)
    cv.shape(face, hgrad('#a8a296', '#6e6a64', 0.15, 0.4), bevel=0.012, gloss=0.1, shadow=0.0, outline=0.5)
    cv.mul(lines([((x, 0.4), (x - 0.01 + 0.02 * ((int(x * 100) % 3) - 1), 0.575)) for x in np.arange(0.15, 0.4, 0.022)], 0.003) * face, 0.35)
    cv.mul(lines([((0.1, y), (0.4, y + 0.02)) for y in (0.45, 0.49, 0.53)], 0.0025) * face, 0.25)
    cv.shape(sub(face, shift(face, 0.0, 0.012)) * band(-1, 0.47), '#7ea866', bevel=0.003, gloss=0.1, shadow=0.0, outline=0.0)
    for (x, w, h) in ((0.43, 0.02, 0.075), (0.465, 0.012, 0.045)):
        sm_ = poly([(x - w, hy + 0.008), (x - w * 0.7, hy - h), (x + w * 0.5, hy - h * 1.05), (x + w, hy + 0.008)])
        cv.shape(sm_, hgrad('#a8a296', '#6e6a64', x - w, x + w), bevel=0.006, gloss=0.1, shadow=0.0, outline=0.5)
        cv.shape(sm_ * band(-1, hy - h * 0.82), '#7ea866', bevel=0.003, shadow=0.0, outline=0.0)
    cv.over('#c8d2d6', union(land, face) * 0.22)
    mist(cv, 0.53, 0.05, '#eef2f2', 0.6, rng, XMIN, 0.52, scale=5)
    mist(cv, 0.36, 0.04, '#e8ecee', 0.35, rng, XMIN, 0.35, scale=5)
    # grey northern sea
    cv.over(stops([(hy, '#a8b6bc'), (0.72, '#647c8a'), (1.0, '#2e4250')]), band(hy + 0.004, 1.1, 0.8))
    ripples(cv, hy + 0.004, rng, '#f0f6f8', a=0.25, n=300, dark=0.15)
    cv.over('#ffffff', blur(union(ell(0.2, 0.575, 0.25, 0.008), ell(0.47, hy + 0.012, 0.04, 0.005)), 0.004) * 0.7)
    cv.add('#fff8e8', np.clip(1 - np.abs(XN - 0.8) / (0.05 + (YN - hy) * 0.6), 0, 1) * band(hy, 1.1) * 0.18)
    # the Greek ship, northbound past the cliffs
    S = 0.37
    shx, shb = 0.36, 0.665
    sh_ = greek_ship(cv, shx, shb, S, 1, lit=('#ffffff', 0.6, -0.8, 0.4), sh=0.15, water='#6c8490')
    cv.over('#ffffff', blur(union(ell(shx + 0.18, shb + 0.006, 0.03, 0.008), ell(shx, shb + 0.01, 0.18, 0.005)), 0.004) * 0.7)
    yd = shb - 0.128 * S
    # crew amidships, the scholar at the bow with tablet and rod
    for (x, c) in ((shx - 0.08, '#7a5a4a'), (shx - 0.02, '#5a6a7a')):
        hand, m, _ = person(cv, x, yd + 0.004, 0.08, c, skin='#c88a60', d=1, arm=(60, 30), arm2=10, robe=0.4, robec=darken(c, 0.1),
                            hat='hair', hatc='#2a1a10', sh=0.0)
    hand, m, hh = person(cv, shx + 0.135, yd - 0.003, 0.115, '#b08a5a', skin='#d8a07a', d=1, arm=(80, 100), arm2=(70, 120), robe=0.05,
                         robec='#8a6a44', hat='hair', hatc='#e0dcd4', sh=0.0)
    rim(cv, m, '#ffffff', 0.6, -0.8, 0.5, 0.005)
    tb = rot(rrect(hand[0] - 0.004, hand[1] - 0.022, hand[0] + 0.019, hand[1] + 0.004, 0.003), 10, hand[0], hand[1])
    cv.shape(tb, '#8a5a30', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.003)
    cv.over('#2a1c10', rot(rect(hand[0] + 0.001, hand[1] - 0.019, hand[0] + 0.016, hand[1] - 0.0), 10, hand[0], hand[1]) * 0.7)
    cv.shape(line([(hand[0] - 0.026, hand[1] - 0.01), (hand[0] - 0.008, hand[1] - 0.05)], 0.005), '#c8a060', bevel=0.002, gloss=0.4, shadow=0.1, outline=0.4, ow=0.003)
    # the skin boat close by in the foreground, its fisherman pointing the way north
    bx, bb, bl = 0.68, 0.875, 0.22
    cv.shape(line([(bx - 0.17, bb - 0.09), (bx - 0.26, bb + 0.04)], 0.009), '#5a4028', bevel=0.002, gloss=0.2, shadow=0.15, outline=0.4, ow=0.003)
    hand, m, hh = sitter(cv, bx - 0.06, bb - 0.014, 0.24, '#6a5a44', skin='#b07a54', d=1, arm='knee', hat='hood', hatc='#8a7458', sh=0.25)
    sx_, sy_ = bx - 0.045, bb - 0.17
    pa = line([(sx_, sy_), (sx_ + 0.07, sy_ - 0.05), (sx_ + 0.14, sy_ - 0.11)], 0.016)
    cv.shape(pa, '#6a5a44', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
    cv.shape(ell(sx_ + 0.145, sy_ - 0.115, 0.012), '#b07a54', bevel=0.004, shadow=0.0, outline=0.45, ow=0.003)
    rim(cv, union(m, pa), '#ffffff', 0.6, -0.8, 0.45, 0.005)
    bm = poly([(bx - bl, bb - 0.06), (bx - bl * 0.7, bb - 0.016), (bx + bl * 0.6, bb - 0.016), (bx + bl, bb - 0.066), (bx + bl * 0.72, bb + 0.018), (bx - bl * 0.72, bb + 0.018)])
    cv.shape(bm, vgrad('#d4ac7c', '#7a5a38', bb - 0.06, bb + 0.018), bevel=0.012, gloss=0.25, shadow=0.3, outline=0.5)
    cv.mul(lines([((bx + o, bb - 0.045), (bx + o * 1.02, bb + 0.016)) for o in np.arange(-bl * 0.75, bl * 0.8, 0.03)], 0.003) * bm, 0.35)
    cv.over('#5a7280', bm * smooth(bb + 0.004, bb + 0.018, YN) * 0.9)
    cv.over('#ffffff', blur(ell(bx, bb + 0.006, bl, 0.007), 0.003) * 0.6)
    birds(cv, [(0.62, 0.22), (0.68, 0.19), (0.88, 0.4), (0.3, 0.12)], 0.016, '#f8f8f6', 0.9, 0.005)
    birds(cv, [(0.66, 0.24)], 0.012, '#3a4450', 0.6, 0.004)
    return fin(cv)


@reg
def hz_sr_thule_done():
    """Midnight in high summer at the edge of the frozen sea: the sun touches the horizon and lights a small Greek ship
    riding among slush ice and drifting fog; the cloaked crew stare ahead."""
    cv = Canvas(5506)
    rng = cv.rng
    hy = 0.5
    sx, sy = 0.66, 0.497
    cv.fill(stops([(0.0, '#2c4a7a'), (0.18, '#5a78a4'), (0.32, '#a8a0bc'), (0.42, '#e8a090'), (hy, '#f4a868')]))
    cv.add('#ff9a50', np.clip(1 - np.abs(YN - hy) / 0.1, 0, 1) ** 2 * 0.45)
    sun(cv, sx, sy, 0.036, core='#ffe8a0', halo='#ffa850', glow=0.85, spread=6.0)
    cv.over('#ffd060', ell(sx, sy, 0.036, soft=1.2))
    cv.over('#fff4c8', ell(sx - 0.004, sy - 0.006, 0.024, soft=3.0) * 0.9)
    cv.add('#ffd890', np.clip(1 - np.abs(YN - sy) / 0.012, 0, 1) * np.clip(1 - np.abs(XN - sx) / 0.6, 0, 1) * 0.6)
    # sea, mostly slush and plates of ice, with a gold path to the sun
    cv.over(stops([(hy, '#a8a8b8'), (0.62, '#5a6a88'), (1.0, '#24304a')]), band(hy + 0.002, 1.1, 0.8))
    cv.add('#ffb860', np.clip(1 - np.abs(XN - sx) / (0.04 + (YN - hy) * 0.5), 0, 1) ** 1.4 * band(hy, 1.1) * 0.6)
    glitter(cv, sx, hy + 0.004, 0.95, 0.02, 0.25, '#fff0c0', rng, n=160, a=0.8)
    slush = np.clip((noise(rng, 22, 3) - 0.48) * 4, 0, 1) * band(hy, 1.1) * smooth(hy, hy + 0.1, YN)
    cv.over('#b8c4d8', slush * 0.5)
    floes(cv, rng, hy + 0.01, 0.62, XMIN, XMAX, 80, 0.006, 0.03, top='#dfe6f2', side='#6a7a9a', rimc='#ffd080', rima=0.5, bands=3, flat=0.3)
    mist(cv, 0.5, 0.045, '#ffe4c8', 0.75, rng, scale=6)
    # the small Greek ship, backlit, sail slack
    S = 0.34
    sh_ = greek_ship(cv, 0.4, 0.665, S, 1, hull='#241e1c', sail='#d8c8b0', swan='#e8dcc8', lit=('#ffd070', 0.9, -0.5, 0.9), sh=0.0, sailshade=0.45)
    cv.mul(sh_['all'], 0.62)
    cv.add('#ff9a40', sh_['sail'] * 0.4)
    cv.over('#5a6484', sh_['all'] * smooth(0.665 - 0.004, 0.665 + 0.006, YN))
    rim(cv, sh_['all'], '#ffd070', 0.9, -0.4, 0.9, 0.006)
    rim(cv, sh_['all'], '#ffd070', 0.9, -0.4, 0.9, 0.005)
    yd = 0.665 - 0.128 * S
    for (x, s) in ((0.31, 0.062), (0.36, 0.066), (0.45, 0.064), (0.5, 0.07), (0.53, 0.06)):
        hand, m, _ = person(cv, x, yd + 0.003, s, '#4a4048', skin='#a87a5a', d=1, arm=(40, 20), arm2=10, robe=0.05, hat='hood', hatc='#5a4e54', sh=0.0)
        rim(cv, m, '#ffd070', 0.9, -0.4, 0.8, 0.004)
    floes(cv, rng, 0.664, 0.69, 0.2, 0.62, 26, 0.012, 0.022, top='#d8e0ee', side='#5a6a8c', rimc='#ffd080', rima=0.6, bands=2, flat=0.3)
    mist(cv, 0.655, 0.025, '#f8e0d0', 0.55, rng, 0.05, 0.8, scale=8)
    mist(cv, 0.6, 0.05, '#f6dcd0', 0.55, rng, scale=5)
    # nearer plates of ice catching the low sun
    floes(cv, rng, 0.68, 1.02, XMIN, XMAX, 55, 0.03, 0.11, top='#eef2fa', side='#5a6c90', rimc='#ffcc70', rima=0.75, bands=5, flat=0.28,
          skip=lambda x, y: (0.2 < x < 0.6 and y < 0.71))
    mist(cv, 0.8, 0.06, '#f2d8d0', 0.35, rng, scale=4)
    cv.add('#ffb070', hmask(0.0, 0.7) * band(hy, 1.1) * 0.08)
    return fin(cv, vig=0.35)


# -------------------------------------------------------------- 4. across the open ocean
def star_dots(cv, pts, col='#ffffff', glow=0.6, gs=0.012):
    """Bright named-size stars: (x, y, r) with a soft glow and a faint cross sparkle."""
    m = ells([(x, y, r, r) for (x, y, r) in pts], soft=1.0)
    cv.glow(m, col, gs, glow)
    sp = lines([((x - r * 4, y), (x + r * 4, y)) for (x, y, r) in pts] + [((x, y - r * 4), (x, y + r * 4)) for (x, y, r) in pts], 0.002)
    cv.add(col, blur(sp, 0.002) * 0.5)
    cv.add(col, m)


@reg
def hz_sr_open_ocean():
    """Night on the open Pacific: at the stern of a double-hulled voyaging canoe the navigator watches a line of stars
    rising low over the horizon and feels the long swell; the crew rest under the deck shelter."""
    cv = Canvas(5507)
    rng = cv.rng
    hy = 0.585
    cv.fill(stops([(0.0, '#04051a'), (0.22, '#0a1036'), (0.45, '#16205a'), (hy, '#2a3672')]))
    # the Milky Way, a dusty river of light across the sky
    a = math.radians(24)
    dd = (YN - 0.05) * math.cos(a) - (XN + 0.1) * math.sin(a)
    mw = np.exp(-(dd / 0.11) ** 2) * (0.45 + 0.8 * noise(rng, 7, 4)) * band(-1, hy)
    cv.add('#aab4f0', np.clip(mw, 0, 1) * 0.42)
    cv.add('#f0e0d0', np.clip(mw - 0.55, 0, 1) * 0.5)
    cv.mul(np.exp(-((dd + 0.012) / 0.022) ** 2) * np.clip((noise(rng, 14, 3) - 0.35) * 2, 0, 1) * band(-1, hy), 0.45)
    K.stars(cv, 150, region=lambda x, y: y < hy - 0.01)
    es = [(randx(rng), rng.random() * (hy - 0.02), 0.0012 + 0.0015 * rng.random() ** 3) for _ in range(500)]
    es = [(x, y, r, r) for (x, y, r) in es if not (0.0 < x < 0.75 and 0.3 < y < 0.75 and rng.random() < 0.0)]
    cv.add('#e8ecff', ells(es, soft=0.8) * 0.7)
    # faint airglow where the stars rise, and the line of rising stars
    cv.add('#3a5aa0', rmask(0.84, hy, 0.4) ** 2 * band(-1, hy) * 0.45)
    rising = [(0.765, 0.56, 0.006), (0.79, 0.528, 0.0075), (0.812, 0.497, 0.0055), (0.836, 0.466, 0.008), (0.858, 0.436, 0.006),
              (0.882, 0.405, 0.007), (0.9, 0.375, 0.005)]
    cv.add('#5a78d0', blur(line([(p[0], p[1]) for p in rising], 0.03), 0.02) * 0.35)
    star_dots(cv, rising, '#f8f4ff', glow=1.0, gs=0.018)
    # long dark swell with starlight on the crests
    cv.over(stops([(hy, '#1c2658'), (0.7, '#0c1236'), (1.0, '#03040e')]), band(hy, 1.1, 0.8))
    ph, wgt = swell_field(hy, k=0.55, slant=0.3, rng=rng, warp=1.2)
    crest = np.clip(np.sin(ph * 2 * math.pi) * 1.4 - 0.5, 0, 1) * band(hy, 1.1)
    cv.add('#6a7ac8', crest * (0.12 + 0.2 * (1 - wgt)))
    cv.mul(np.clip(-np.sin(ph * 2 * math.pi + 1.0) - 0.3, 0, 1) * band(hy, 1.1) * wgt, 0.35)
    for (x, y, r) in rising:
        cv.add('#c8ccff', np.clip(1 - np.abs(XN - x) / 0.004, 0, 1) * smooth(hy, hy + 0.01, YN) * (1 - smooth(hy, 0.75, YN)) * r * 70 * crest)
    ripples(cv, hy, rng, '#8a9ae0', a=0.12, n=200)
    # the canoe, and the sea glow in its wake
    S = 0.62
    cx, base = 0.43, 0.75
    wake = np.clip(1 - np.abs(YN - (base + 0.005 + (0.2 - XN) * 0.05)) / (0.01 + np.clip(0.2 - XN, 0, 1) * 0.06), 0, 1) * (XN < 0.2)
    cv.add('#3ae0c8', blur(wake, 0.01) * 0.25)
    gl = [(0.16 - 0.4 * rng.random() ** 1.5, base + (rng.random() - 0.4) * 0.07, 0.002 + 0.003 * rng.random()) for _ in range(70)]
    gl += [(cx + (rng.random() - 0.5) * 0.6, base + 0.005 + rng.random() * 0.012, 0.0015 + 0.002 * rng.random()) for _ in range(40)]
    gm = ells([(x, y, r, r * 0.7) for (x, y, r) in gl], soft=0.8)
    cv.glow(gm, '#40f0d0', 0.008, 0.6)
    cv.add('#b0fff0', gm * 0.8)
    cn = canoe(cv, cx, base, S, 1, rimc='#9ab8ff', rima=0.6)
    T = cn['T']
    # crew asleep under the shelter (dark shapes in its mouth)
    cv.over('#0a0a12', poly(T([(-0.05, -0.09), (0.02, -0.2), (0.1, -0.09)])) * 0.6)
    for (u, v) in ((-0.01, -0.105), (0.05, -0.1)):
        cv.shape(ell(*T([(u, v)])[0], 0.014, 0.008), '#2a2430', bevel=0.003, shadow=0.0, outline=0.4, ow=0.003)
    cv.add('#40f0d0', blur(cn['hull'] * np.clip(1 - np.abs(YN - base - 0.01) / 0.008, 0, 1), 0.004) * 0.35)
    # the navigator at the stern, hand held out against the rising stars
    nx, nb = T([(-0.39, -0.095)])[0]
    hand, m, hh = person(cv, nx, nb, 0.2, '#141824', skin='#2a2228', d=1, arm=(100, 96), arm2=(15, 10), robe=0.42, robec='#1c2030',
                         hat='hair', hatc='#0a0a10', sh=0.0)
    rim(cv, m, '#a8c0ff', 0.6, -0.8, 0.8, 0.005)
    cv.over('#ffffff', blur(ell(*hand, 0.006), 0.002) * 0.15)
    return fin(cv, vig=0.4)


def full_rigger(cv, cx, base, s, d=1, hull='#26262e', stripe='#e8dcbc', sail='#fbfaf2', sail_sh='#aab8cc', water=None,
                lit=None, haze=0.0, hc='#ffffff'):
    """Three-masted ship under full sail in profile, bow toward d (s = hull length)."""
    T = P(cx, base, s, d)
    masts = ((0.25, 0.86), (0.03, 0.95), (-0.21, 0.74))
    rig = []
    for (um, h) in masts:
        rig += [T([(um, -h), (0.62, -0.17)]), T([(um, -h), (-0.47, -0.14)])]
    thin(cv, lines(rig, max(0.0015, s * 0.004)), '#3a3a44', sh=0.0, ol=0.2, ow=0.002)
    # jibs
    jm = Z()
    for (v, end) in ((-0.62, 0.7), (-0.52, 0.62), (-0.42, 0.55)):
        jm = union(jm, poly(T([(0.25, v), (end, -0.17 + (end - 0.55) * 0.1), (0.3, -0.17)])))
    cv.shape(jm, hgrad(sail, sail_sh, T([(0.25, 0)])[0][0], T([(0.7, 0)])[0][0]), bevel=s * 0.02, gloss=0.1, shadow=0.1, outline=0.4, ow=0.003)
    sails = Z()
    for (um, h) in masts:
        cv.shape(line(T([(um, -0.1), (um, -h - 0.02)]), max(0.003, s * 0.012)), '#6a5038', bevel=0.002, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
        tiers = ((0.2, 0.36, 0.2, 0.17), (0.38, 0.56, 0.16, 0.14), (0.58, 0.72, 0.125, 0.11), (0.74, 0.84, 0.09, 0.08))
        for (vb, vt, wb, wt) in tiers:
            vb_, vt_ = vb * h / 0.95, vt * h / 0.95
            if vt_ > h:
                continue
            m = poly(T(cr([(um - wt, -vt_), (um + wt, -vt_)], 2) + [(um + wb, -vb_), (um, -vb_ + 0.025), (um - wb, -vb_)]))
            xs = [T([(um - wb, 0)])[0][0], T([(um + wb, 0)])[0][0]]
            cv.shape(m, hgrad(sail, sail_sh, min(xs), max(xs)), bevel=s * 0.035, depth=1.2, gloss=0.15, shadow=0.12, outline=0.4, ow=0.003)
            cv.shape(line(T([(um - wt - 0.01, -vt_), (um + wt + 0.01, -vt_)]), max(0.002, s * 0.008)), '#5a4630', bevel=0.001, shadow=0.0, outline=0.3, ow=0.002)
            sails = union(sails, m)
    # spanker
    sp = poly(T([(-0.22, -0.2), (-0.22, -0.52), (-0.42, -0.42), (-0.44, -0.2)]))
    cv.shape(sp, hgrad(sail, sail_sh, *sorted([T([(-0.44, 0)])[0][0], T([(-0.22, 0)])[0][0]])), bevel=s * 0.03, gloss=0.1, shadow=0.1, outline=0.4, ow=0.003)
    hm = poly(T(cr([(-0.47, -0.15), (-0.45, -0.05), (-0.3, 0.035), (0.25, 0.035), (0.44, -0.02), (0.53, -0.14)], 5) +
                cr([(0.53, -0.14), (0.3, -0.105), (0.0, -0.1), (-0.3, -0.11), (-0.47, -0.15)], 5)))
    cv.shape(hm, vgrad(lighten(hull, 0.15), darken(hull, 0.3), base - s * 0.15, base + s * 0.04), bevel=s * 0.03, gloss=0.3, shadow=0.0, outline=0.5, ow=0.004)
    cv.over(stripe, ribbon(T(cr([(-0.46, -0.1), (-0.3, -0.072), (0.0, -0.065), (0.3, -0.072), (0.5, -0.1)], 4)), s * 0.022, s * 0.022) * hm * 0.9)
    cv.shape(line(T([(0.5, -0.13), (0.72, -0.19)]), max(0.003, s * 0.012)), '#5a4630', bevel=0.002, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
    allm = union(hm, sails, jm, sp)
    if water is not None:
        cv.over(water, allm * smooth(base - s * 0.005, base + s * 0.03, YN) * 0.93)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.005)
    if haze:
        cv.over(hc, allm * haze)
    return dict(T=T, all=allm, hull=hm, sails=sails)


def frigatebird(cx, cy, s, flap=0.0, tilt=0.0):
    """Frigate bird silhouette mask: long crooked wings, forked tail (s = half wingspan)."""
    pts = lambda L: [rp_((cx + u * s, cy + v * s), (cx, cy), tilt) for (u, v) in L]
    wl = sline(pts([(0.0, 0.0), (-0.42, -0.2 - flap), (-1.0, 0.1 - flap * 0.5)]), s * 0.11)
    wr = sline(pts([(0.0, 0.0), (0.42, -0.2 - flap), (1.0, 0.1 - flap * 0.5)]), s * 0.11)
    bd = ell(cx, cy + s * 0.04, s * 0.1, s * 0.13)
    tl = union(line(pts([(0.0, 0.1), (-0.12, 0.5)]), s * 0.04), line(pts([(0.0, 0.1), (0.12, 0.5)]), s * 0.04))
    hd_ = line(pts([(0.0, -0.05), (0.03, -0.2)]), s * 0.07)
    return union(wl, wr, bd, tl, hd_)


def rp_(p, c, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)


def flying_fish(cv, x, y, s, ang=-12.0, d=1, lit='#ffffff'):
    """Flying fish gliding: blue-backed silver body with an eye, broad ribbed pectoral fins spread like a dragonfly's
    wings just behind the head, deeply forked tail with the longer lower lobe (s = body length)."""
    R = lambda L: [rp_((x + d * u * s, y + v * s), (x, y), ang * d) for (u, v) in L]
    root = (0.22, -0.02)
    fan_up = [root, (0.05, -0.36), (-0.12, -0.52), (-0.32, -0.5), (-0.4, -0.36), (-0.2, -0.12), (0.12, 0.0)]
    fan_lo = [(0.18, 0.03), (-0.02, 0.24), (-0.2, 0.3), (-0.28, 0.2), (-0.08, 0.04)]
    for fp, al in ((fan_lo, 0.45), (fan_up, 0.6)):
        fm = poly(cr(R(fp), 4, True))
        cv.over('#b8d4f0', fm * al)
        rays = lines([R([root, p]) for p in fp[1:-1]], 0.0022)
        cv.over('#4a6a98', rays * fm * 0.6)
        cv.over('#f0f8ff', np.clip(fm - ndi.grey_erosion(fm, size=(3, 3)), 0, 1) * 0.8)
    body = poly(cr(R([(0.5, 0.0), (0.38, -0.075), (0.0, -0.085), (-0.38, -0.035), (-0.38, 0.035), (0.0, 0.08), (0.38, 0.07)]), 4, True))
    tail = poly(R([(-0.34, 0.0), (-0.6, -0.16), (-0.5, -0.01), (-0.72, 0.22), (-0.44, 0.04)]))
    m = union(body, tail)
    cv.shape(m, vgrad('#1e4a8c', '#eef4fa', y - s * 0.07, y + s * 0.06), bevel=s * 0.05, gloss=0.6, shadow=0.0, outline=0.55, ow=0.003)
    (ex, ey), = R([(0.38, -0.012)])
    cv.over('#ffffff', ell(ex, ey, s * 0.03))
    cv.over('#101418', ell(ex + d * s * 0.006, ey, s * 0.017))
    rim(cv, m, lit, -0.3, -1.0, 0.6, 0.004)
    return m


@reg
def hz_sr_open_ocean_done():
    """Far out on the open tropical ocean: a small three-master under full sail, flying fish leaping from the bow wave,
    frigate birds circling, and a tall white cloud on the horizon that marks an island still out of sight."""
    cv = Canvas(5508)
    rng = cv.rng
    hy = 0.6
    cv.fill(stops([(0.0, '#145cc4'), (0.25, '#2f7ed8'), (0.48, '#7ec0ee'), (hy, '#d4eef6')]))
    # trade-wind clouds low along the horizon
    for (x, y, s) in ((0.08, 0.585, 0.035), (0.22, 0.59, 0.025), (0.42, 0.588, 0.03), (-0.15, 0.587, 0.03), (1.15, 0.588, 0.03)):
        cm = ells([(x, y, s * 1.6, s * 0.4), (x - s * 0.5, y - s * 0.3, s * 0.6, s * 0.5), (x + s * 0.4, y - s * 0.5, s * 0.7, s * 0.7)], soft=1.5)
        cv.shape(cm, vgrad('#ffffff', '#c0d4e8', y - s, y + s * 0.3), bevel=s * 0.5, gloss=0.1, shadow=0.0, outline=0.0)
    # the tall island cloud, its base tinted green by a hidden lagoon
    cxx = 0.77
    blobs = [(cxx, 0.56, 0.17, 0.05), (cxx - 0.08, 0.5, 0.1, 0.08), (cxx + 0.07, 0.49, 0.11, 0.08), (cxx - 0.02, 0.42, 0.12, 0.09),
             (cxx + 0.05, 0.34, 0.1, 0.08), (cxx - 0.04, 0.29, 0.09, 0.07), (cxx + 0.02, 0.22, 0.08, 0.07), (cxx - 0.06, 0.37, 0.07, 0.06),
             (cxx + 0.11, 0.42, 0.06, 0.06)]
    cm = ells([(x, y, rx, ry) for (x, y, rx, ry) in blobs], soft=3.0)
    t = np.clip(((XN - cxx + 0.14) * 0.55 + (YN - 0.16) * 0.8) / 0.5, 0, 1)[..., None]
    cv.over(C('#ffffff') * (1 - t) + C('#aebfd6') * t, cm)
    for (x, y, rx, ry) in blobs:
        cv.add('#ffffff', blur(ell(x - rx * 0.28, y - ry * 0.32, rx * 0.55, ry * 0.5), 0.012) * cm * 0.45)
        cv.mul(blur(ell(x + rx * 0.35, y + ry * 0.45, rx * 0.6, ry * 0.35), 0.014) * cm, 0.1)
    cv.over('#9fd8c4', cm * smooth(0.5, 0.585, YN) * 0.6)
    cv.over('#7a90b0', np.clip(cm - ndi.grey_erosion(cm, size=(5, 5)), 0, 1) * 0.25)
    # deep blue sea, swell and whitecaps
    cv.over(stops([(hy, '#3a96d8'), (0.72, '#1a66bc'), (1.0, '#0a3c8c')]), band(hy, 1.1, 0.8))
    ph, wgt = swell_field(hy, k=0.7, slant=0.4, rng=rng, warp=0.8)
    cv.add('#8acaf8', np.clip(np.sin(ph * 2 * math.pi) - 0.4, 0, 1) * band(hy, 1.1) * 0.25)
    cv.mul(np.clip(-np.sin(ph * 2 * math.pi + 0.8) - 0.2, 0, 1) * band(hy, 1.1) * wgt, 0.2)
    caps = [(randx(rng), hy + (1.0 - hy) * rng.random() ** 1.6) for _ in range(60)]
    cv.add('#ffffff', ells([(x, y, 0.005 + (y - hy) * 0.06, 0.001 + (y - hy) * 0.005) for (x, y) in caps], soft=1.0) * 0.6)
    ripples(cv, hy, rng, '#e8f8ff', a=0.2, n=220)
    # the ship, bound for the cloud
    S = 0.44
    fx, fb = 0.36, 0.745
    sh_ = full_rigger(cv, fx, fb, S, 1, water='#1e6cbc', lit=('#ffffff', -0.6, -0.8, 0.5))
    bw = union(ell(fx + 0.24, fb + 0.002, 0.05, 0.012), ell(fx + 0.27, fb - 0.006, 0.02, 0.012), ell(fx + 0.05, fb + 0.006, 0.22, 0.006),
               ell(fx - 0.3, fb + 0.004, 0.12, 0.005))
    cv.over('#ffffff', blur(bw, 0.004) * 0.9)
    # flying fish from the bow wave, and one close by
    for (x, y, s, a) in ((0.66, 0.705, 0.035, -14), (0.71, 0.725, 0.03, -6), (0.6, 0.74, 0.028, -18)):
        flying_fish(cv, x, y, s, a, 1)
        cv.over('#ffffff', blur(ells([(x - s * (0.8 + 0.4 * k), y + s * (0.4 + 0.3 * k), s * 0.06, s * 0.06) for k in range(3)]), 0.002) * 0.8)
    flying_fish(cv, 0.77, 0.85, 0.12, -8, 1)
    cv.over('#ffffff', blur(ells([(0.77 - 0.12 * (0.8 + 0.3 * k), 0.85 + 0.12 * (0.2 + 0.2 * k), 0.004, 0.005) for k in range(4)]), 0.002) * 0.8)
    cv.over('#ffffff', blur(ring(0.6, 0.94, 0.05, 0.01, 0.004), 0.003) * 0.6)
    # frigate birds circling over the ship
    for (x, y, s, fl, t) in ((0.33, 0.2, 0.045, 0.1, 8), (0.47, 0.15, 0.035, -0.05, -12), (0.25, 0.3, 0.03, 0.15, 20), (0.56, 0.26, 0.028, 0.0, -5)):
        bm = frigatebird(x, y, s, fl, t)
        cv.shape(bm, '#16161c', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.3, ow=0.003)
        cv.over('#c83a3a', ell(x + 0.002, y + s * 0.12, s * 0.07, s * 0.06) * 0.8)
    cv.add('#fffbe8', rmask(0.0, 0.0, 0.8) ** 2 * 0.2)
    return fin(cv)


# -------------------------------------------------------------- 5. the Longitude Prize
BRASS = '#d8a640'


def sea_clock(cv, cx, base, s, lamp=(0.2, 0.6)):
    """A large brass sea clock in the manner of the first marine timekeepers: an open frame of plates and pillars full
    of wheels, two great bar balances with brass balls crossing over the top, joined by curved links.  No dial marks."""
    w, h = s * 0.5, s * 0.52
    x0, x1, y0, y1 = cx - w, cx + w, base - h, base
    # back plate, wheels, front pillars
    cv.shape(rrect(x0, y0, x1, y1, s * 0.03), vgrad('#5a4020', '#2a1c10', y0, y1), bevel=0.01, gloss=0.2, shadow=0.45, outline=0.5)
    gears = [(cx - w * 0.45, base - h * 0.62, s * 0.16, 14), (cx + w * 0.1, base - h * 0.42, s * 0.2, 18), (cx + w * 0.55, base - h * 0.7, s * 0.13, 12),
             (cx - w * 0.1, base - h * 0.8, s * 0.1, 10), (cx + w * 0.6, base - h * 0.25, s * 0.1, 10), (cx - w * 0.55, base - h * 0.22, s * 0.11, 11)]
    for (gx, gy, r, n) in gears:
        gm = K.gear(gx, gy, r, n, 0.28)
        cv.shape(gm, rgrad(gx - r * 0.3, gy - r * 0.3, r * 1.4, '#ffe8a0', '#a8741c'), bevel=r * 0.18, gloss=0.6, shadow=0.3, outline=0.5, ow=0.004)
        cv.mul(ring(gx, gy, r * 0.55, r * 0.55, r * 0.06) * gm, 0.3)
        cv.shape(ell(gx, gy, r * 0.12), '#f0d080', bevel=0.004, gloss=0.8, shadow=0.0, outline=0.45, ow=0.003)
    # a plain dial-less disc of silvered brass at the front
    cv.shape(ell(cx - w * 0.1, base - h * 0.5, s * 0.1), '#e8e4d8', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.5)
    cv.shape(line([(cx - w * 0.1, base - h * 0.5), (cx - w * 0.1 + s * 0.06, base - h * 0.5 - s * 0.04)], 0.005), '#2a3a6a', bevel=0.0, shadow=0.0, outline=0.0)
    for px in (x0 + s * 0.04, x1 - s * 0.04):
        cv.shape(rect(px - s * 0.022, y0 - s * 0.04, px + s * 0.022, y1), hgrad('#ffe8a8', '#8a5a18', px - s * 0.02, px + s * 0.02), bevel=s * 0.015, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(rect(x0 - s * 0.03, y0 - s * 0.06, x1 + s * 0.03, y0 - s * 0.03), hgrad('#ffe0a0', '#a8741c', x0, x1), bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(rect(x0 - s * 0.04, y1 - s * 0.03, x1 + s * 0.04, y1 + s * 0.01), '#8a5a28', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    # the two crossed bar balances with their balls, and the curved links between them
    ty = y0 - s * 0.2
    bars = [((cx - w * 1.05, ty - s * 0.09), (cx + w * 1.05, ty + s * 0.09)), ((cx - w * 1.05, ty + s * 0.09), (cx + w * 1.05, ty - s * 0.09))]
    cv.shape(line([(cx, y0 - s * 0.05), (cx, ty)], s * 0.025), BRASS, bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    links = union(arc(cx, ty - s * 0.02, w * 0.6, s * 0.12, 200, 340, 0.004), arc(cx, ty + s * 0.02, w * 0.6, s * 0.12, 20, 160, 0.004))
    cv.shape(links, '#c8c8c0', bevel=0.002, gloss=0.6, shadow=0.15, outline=0.4, ow=0.003)
    for (p, q_) in bars:
        cv.shape(line([p, q_], s * 0.03), hgrad('#ffe8a8', '#a8741c', p[0], q_[0]), bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
        for (bx, by) in (p, q_):
            cv.shape(ell(bx, by, s * 0.065), rgrad(bx - s * 0.03, by - s * 0.03, s * 0.1, '#fff4c0', '#9a6414'), bevel=s * 0.05, gloss=0.9, shadow=0.35, outline=0.5)
    cv.shape(ell(cx, ty, s * 0.03), '#f0d080', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)
    allm = union(rrect(x0, y0 - s * 0.06, x1, y1, s * 0.03), *[line([p, q_], s * 0.03) for (p, q_) in bars],
                 *[ell(bx, by, s * 0.065) for (p, q_) in bars for (bx, by) in (p, q_)])
    # lamplight glints
    cv.add('#ffc860', allm * rmask(lamp[0], lamp[1], 0.6) * 0.25)
    return allm


@reg
def hz_sr_longitude():
    """A lamp-lit clockmaker's workshop of the 1730s: the maker in his leather apron bends over a great brass sea
    clock with crossed bar balances; through the window tall ships ride at anchor in a grey harbour."""
    cv = Canvas(5509)
    rng = cv.rng
    cv.fill(vgrad('#2a1c14', '#3e2a1c', 0.0, 0.7))
    cv.img = np.clip(cv.img * (0.85 + 0.3 * noise(rng, 7, 3)[..., None]), 0, 1)
    cv.mul(lines([((x, -0.1), (x, 0.7)) for x in np.arange(-0.2, 1.3, 0.11)], 0.004), 0.3)
    # the window on the grey harbour
    wx0, wy0, wx1, wy1 = 0.06, 0.08, 0.44, 0.5
    vw = Canvas(55091)
    vw.fill(stops([(0.0, '#7e8a96'), (0.3, '#a8b2ba'), (0.36, '#b8c0c4')]))
    vw.over('#c8ced2', np.clip((noise(vw.rng, 5, 3) - 0.5) * 2, 0, 1) * band(-1, 0.33) * 0.6)
    vw.over('#6e7a80', ridge(vw.rng, 0.36, 0.03, scale=6) * 0.9)
    vw.over(vgrad('#8a989e', '#56646c', 0.355, 0.52), band(0.355, 1.1))
    ripples(vw, 0.355, vw.rng, '#c8d0d4', a=0.2, n=120, y1=0.52)
    for (x, b, s, m3) in ((0.2, 0.43, 0.2, 3), (0.34, 0.4, 0.13, 3), (0.1, 0.395, 0.1, 2)):
        rig = []
        mx = [x - s * 0.25, x + s * 0.02, x + s * 0.27][:m3]
        for k, m_ in enumerate(mx):
            hh_ = s * (0.95 if k == 1 else 0.8)
            rig.append(((m_, b - s * 0.1), (m_, b - hh_)))
            for f in (0.45, 0.65, 0.82):
                rig.append(((m_ - s * 0.1 * (1.1 - f), b - hh_ * f), (m_ + s * 0.1 * (1.1 - f), b - hh_ * f)))
            rig.append(((m_, b - hh_), (x - s * 0.5, b - s * 0.12)))
            rig.append(((m_, b - hh_), (x + s * 0.55, b - s * 0.14)))
        vw.over('#2a2e34', lines(rig, 0.003) * 0.85)
        vw.shape(poly([(x - s * 0.5, b - s * 0.14), (x + s * 0.52, b - s * 0.16), (x + s * 0.4, b), (x - s * 0.42, b)]), '#2a2a30', bevel=0.004, shadow=0.0, outline=0.4)
    win = rect(wx0, wy0, wx1, wy1)
    cv.img = cv.img * (1 - win[..., None]) + vw.img * win[..., None]
    cv.add('#d8e4ec', win * 0.06)
    bars_ = lines([((x, wy0), (x, wy1)) for x in np.linspace(wx0, wx1, 4)[1:-1]] + [((wx0, y), (wx1, y)) for y in np.linspace(wy0, wy1, 4)[1:-1]], 0.008)
    cv.shape(bars_ * win, '#3a2818', bevel=0.003, gloss=0.2, shadow=0.0, outline=0.4)
    cv.shape(sub(rect(wx0 - 0.025, wy0 - 0.025, wx1 + 0.025, wy1 + 0.035), win), '#5a3e28', bevel=0.012, gloss=0.25, shadow=0.4, outline=0.5)
    cv.add('#a8c0d8', blur(poly([(wx0, wy0), (wx1, wy0), (wx1 + 0.3, 0.72), (wx0 + 0.12, 0.72)]), 0.03) * 0.08)
    # shelf with tools and spare parts on the right wall
    cv.shape(rect(0.56, 0.2, 1.3, 0.225), '#5a3e28', bevel=0.006, gloss=0.25, shadow=0.45, outline=0.5)
    for (x, h, c) in ((0.6, 0.06, '#8a6a4a'), (0.66, 0.045, '#6a5a48'), (0.75, 0.07, '#7a5030'), (0.84, 0.05, '#4a5a6a'), (0.92, 0.065, '#8a6a4a')):
        cv.shape(rrect(x - 0.025, 0.2 - h, x + 0.025, 0.2, 0.006), c, bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    for (x, r) in ((0.7, 0.025), (0.8, 0.02)):
        cv.shape(K.gear(x, 0.17, r, 10, 0.3), '#b8862c', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
    # bench
    cv.shape(poly([(XMIN - 0.1, 0.66), (XMAX + 0.1, 0.66), (XMAX + 0.1, 0.74), (XMIN - 0.1, 0.74)]), vgrad('#7a5232', '#5a3a22', 0.66, 0.74), bevel=0.006, gloss=0.3, shadow=0.5, outline=0.5)
    cv.shape(rect(XMIN - 0.1, 0.74, XMAX + 0.1, 1.1), vgrad('#4a2e1a', '#2a1a0e', 0.74, 1.0), bevel=0.01, gloss=0.2, shadow=0.0, outline=0.5)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.69, 0.715)], 0.0025), 0.3)
    # the lamp
    lx, ly = 0.2, 0.585
    cv.add('#ff9a3a', rmask(lx, ly, 0.75) ** 1.6 * 0.55)
    cv.shape(union(ell(lx, 0.655, 0.045, 0.012), rect(lx - 0.012, 0.62, lx + 0.012, 0.655), ell(lx, 0.618, 0.035, 0.018)), BRASS, bevel=0.008, gloss=0.7, shadow=0.4, outline=0.5)
    cv.shape(rect(lx - 0.022, 0.53, lx + 0.022, 0.61), '#f8e8c0', bevel=0.012, gloss=0.4, shadow=0.0, outline=0.45)
    cv.glow(ell(lx, 0.575, 0.03), '#ffb040', 0.06, 1.0)
    K.flame(cv, lx, 0.598, 0.045, glow=False)
    # the sea clock
    clk = sea_clock(cv, 0.52, 0.665, 0.42, lamp=(lx, ly))
    # tools on the bench
    cv.shape(rot(rrect(0.27, 0.69, 0.37, 0.7, 0.003), 8, 0.32, 0.695), '#9aa0a8', bevel=0.003, gloss=0.6, shadow=0.35, outline=0.45, ow=0.003)
    cv.shape(rot(rrect(0.33, 0.705, 0.37, 0.716, 0.004), 8, 0.35, 0.71), '#6a4a2a', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.45, ow=0.003)
    cv.shape(K.gear(0.7, 0.705, 0.022, 9, 0.3) * 1.0, '#c8922c', bevel=0.005, gloss=0.6, shadow=0.35, outline=0.45, ow=0.003)
    cv.shape(lines([((0.08, 0.715), (0.14, 0.698)), ((0.08, 0.715), (0.142, 0.706))], 0.004), '#b0b4b8', bevel=0.002, gloss=0.6, shadow=0.3, outline=0.4, ow=0.003)
    # the clockmaker, bent over his work
    # (seen from the side, in front of the bench: dark waistcoat, white sleeves, a long leather apron)
    px, pb, ps, ln = 0.85, 1.0, 0.56, 0.5
    hand, m, hh = person(cv, px, pb, ps, '#3a4a3a', skin='#d8a07a', d=-1, arm=(70, 125), arm2=(40, 80), lean=ln, robe=None,
                         hat='hair', hatc='#5a4a3c', sh=0.4)
    ox = -ln * ps * 0.12
    tt, tb_ = pb - ps * 0.76, pb - ps * 0.42
    ap = poly([(px + ox - ps * 0.13, tt + ps * 0.05), (px + ox - ps * 0.02, tt + ps * 0.03), (px - ps * 0.02, tb_), (px + ps * 0.04, 1.12), (px - ps * 0.2, 1.12),
               (px - ps * 0.14, tb_)])
    cv.shape(ap, vgrad('#9a6034', '#6a3c1c', tt, 1.1), bevel=0.012, gloss=0.3, shadow=0.0, outline=0.5)
    cv.shape(line([(px + ox - ps * 0.1, tt + ps * 0.05), (px + ox + ps * 0.02, tt - ps * 0.04)], 0.006), '#5a3418', bevel=0.002, shadow=0.0, outline=0.4)
    # white shirt sleeves over the arms
    sh0 = (px + ox - ps * 0.125 * 0.78, pb - ps * 0.72)
    el = (sh0[0] - math.sin(math.radians(70)) * ps * 0.19, sh0[1] + math.cos(math.radians(70)) * ps * 0.19)
    cv.shape(line([sh0, el, ((el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2)], ps * 0.075), '#f2ece0', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.5)
    cv.shape(ell(hand[0], hand[1], ps * 0.04), '#d8a07a', bevel=0.006, gloss=0.3, shadow=0.0, outline=0.5)
    cv.shape(line([hand, (hand[0] - 0.035, hand[1] + 0.03)], 0.006), '#c0c4c8', bevel=0.002, gloss=0.7, shadow=0.2, outline=0.45, ow=0.003)
    rim(cv, union(m, ap), '#ffb860', -1.0, -0.2, 0.6, 0.007)
    rim(cv, m, '#b8d0e8', -0.6, -0.8, 0.25, 0.005)
    cv.add('#ff9a3a', rmask(lx, ly, 0.9) * 0.08)
    return fin(cv, vig=0.4)


def tricorn_officer(cv, x, base, s, coat='#1c2a5a', facing='#f2efe6', d=1, arm=0, arm2=0, lean=0.0, skin='#e0b090', hat='#1a1a20', stride=0.0):
    """Eighteenth-century sea officer: dark coat with pale facings, pale breeches, tricorn hat."""
    hand, m, hh = person(cv, x, base, s, coat, skin=skin, d=d, arm=arm, arm2=arm2, lean=lean, robe=0.36, robec=coat, hat='tricorn',
                         hatc=hat, sh=0.3, stride=stride)
    tx = x + d * lean * s * 0.12
    cv.shape(poly([(tx - s * 0.035, base - s * 0.76), (tx + s * 0.035, base - s * 0.76), (tx + s * 0.03, base - s * 0.45), (tx - s * 0.03, base - s * 0.45)]),
             facing, bevel=0.004, gloss=0.2, shadow=0.0, outline=0.35, ow=0.003)
    cv.shape(rects([(x - s * 0.1, base - s * 0.36, x - s * 0.02, base - s * 0.2), (x + s * 0.02, base - s * 0.36, x + s * 0.1, base - s * 0.2)]),
             '#efe8d8', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.35, ow=0.003)
    return hand, m, hh


@reg
def hz_sr_longitude_done():
    """Noon on the quarterdeck of a sailing warship in the tropics: the navigator raises his sextant to the sun, an
    officer holds open the padded box with the great silver watch, and a green island rises on the horizon exactly where
    the watch said it would."""
    cv = Canvas(5510)
    rng = cv.rng
    hy = 0.5
    sx, sy = 0.36, 0.12
    cv.fill(stops([(0.0, '#2a72cc'), (0.3, '#4a92dc'), (hy, '#bfe2f4')]))
    sun(cv, sx, sy, 0.045, core='#ffffff', halo='#fff2c0', glow=1.0, spread=7.0)
    godrays(cv, sx, sy, '#ffffff', n=12, strength=0.18, length=0.55, mask=band(-1, hy), seed=7)
    cv.add('#ffffff', blur(lines([((sx - 0.14, sy), (sx + 0.14, sy)), ((sx, sy - 0.12), (sx, sy + 0.14)),
                                  ((sx - 0.07, sy - 0.07), (sx + 0.07, sy + 0.07)), ((sx - 0.07, sy + 0.07), (sx + 0.07, sy - 0.07))], 0.004), 0.003) * 0.6)
    # the island where the watch said it would be
    il = poly([(0.6, hy + 0.004), (0.66, hy - 0.03), (0.71, hy - 0.06), (0.75, hy - 0.075), (0.79, hy - 0.05), (0.84, hy - 0.035), (0.9, hy - 0.01), (0.94, hy + 0.004)], soft=1.0)
    cv.shape(il, vgrad('#6a9a68', '#4a7a50', hy - 0.075, hy), bevel=0.008, gloss=0.1, shadow=0.0, outline=0.35)
    cv.over('#b8d8e8', il * 0.35)
    cv.add('#ffffff', il * hmask(0.85, 0.6) * 0.15)
    cv.over('#ffffff', ell(0.77, hy - 0.002, 0.15, 0.004) * 0.7)
    cv.over(stops([(hy, '#2a86cc'), (0.6, '#1c62b0')]), band(hy, 1.1, 0.8))
    ripples(cv, hy, rng, '#ffffff', a=0.3, n=160, y1=0.62)
    # the great sail and its rigging overhead
    sm = poly([(0.42, -0.1), (XMAX + 0.1, -0.1), (XMAX + 0.1, 0.22), (0.95, 0.27), (0.75, 0.3), (0.55, 0.27)])
    cv.shape(sm, hgrad('#ffffff', '#c8d2dc', 0.42, 1.0), bevel=0.05, depth=1.2, gloss=0.15, shadow=0.4, outline=0.45)
    cv.mul(lines([((x, -0.1), (x + 0.04, 0.29)) for x in (0.58, 0.72, 0.86)], 0.003) * sm, 0.2)
    shrouds = lines([((x0, 0.58), (0.1 + k * 0.025, -0.1)) for k, x0 in enumerate((-0.1, -0.05, 0.0, 0.05))], 0.006)
    rat = lines([((-0.1 + 0.2 * t, 0.58 - 0.68 * t), (0.05 + 0.125 * t, 0.58 - 0.68 * t)) for t in np.arange(0.06, 1.0, 0.07)], 0.003)
    cv.shape(union(shrouds, rat), '#3a3028', bevel=0.002, gloss=0.2, shadow=0.25, outline=0.3, ow=0.003)
    # rail and deck
    cv.shape(rect(XMIN - 0.1, 0.56, XMAX + 0.1, 0.64), vgrad('#8a5a34', '#5a3a20', 0.56, 0.64), bevel=0.008, gloss=0.2, shadow=0.4, outline=0.5)
    cv.shape(rect(XMIN - 0.1, 0.545, XMAX + 0.1, 0.565), '#c8a070', bevel=0.005, gloss=0.4, shadow=0.3, outline=0.5)
    dk = band(0.64, 1.1)
    cv.over(vgrad('#e8d0a4', '#c8a878', 0.64, 1.0), dk)
    vx = 0.45
    cv.mul(lines([((vx + (x - vx) * 0.32, 0.64), (x, 1.1)) for x in np.arange(-1.0, 2.0, 0.1)], 0.003) * dk, 0.35)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.7, 0.8, 0.95)], 0.002) * dk, 0.15)
    # the people: navigator with sextant, officer with the watch box, an officer pointing at the island
    for (x, w) in ((0.2, 0.09), (0.58, 0.1), (0.8, 0.09)):
        cv.mul(blur(ell(x + 0.03, 0.965, w, 0.022), 0.008), 0.45)
    # the navigator, sextant raised toward the sun
    hand, m, hh = tricorn_officer(cv, 0.2, 0.955, 0.46, coat='#5a4632', facing='#c8b8a0', d=1, arm=(150, 165), arm2=(140, 175), skin='#d8a07a',
                                  hat='#2a2420', stride=0.12)
    (hx, hy_, hr) = hh
    ax, ay = hx + 0.035, hy_ - 0.03
    a0 = -35.0
    pts_ = lambda L: [rp_((ax + u, ay + v), (ax, ay), a0) for (u, v) in L]
    frame = union(line(pts_([(0.0, 0.0), (-0.045, 0.1)]), 0.007), line(pts_([(0.0, 0.0), (0.045, 0.1)]), 0.007),
                  arc(*pts_([(0.0, 0.0)])[0], 0.11, 0.11, 60 + a0, 120 + a0, 0.012), line(pts_([(0.0, 0.0), (0.012, 0.11)]), 0.006))
    cv.shape(frame, BRASS, bevel=0.004, gloss=0.8, shadow=0.3, outline=0.5, ow=0.004)
    scope = line(pts_([(-0.025, 0.03), (0.035, 0.03)]), 0.014)
    cv.shape(scope, '#6a5030', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5, ow=0.004)
    cv.add('#ffffff', blur(ell(ax, ay, 0.01), 0.004) * 0.9)
    # the officer holding open the padded box with the silver watch
    hand, m2, hh2 = tricorn_officer(cv, 0.58, 0.97, 0.48, d=-1, arm=(25, 70), arm2=(30, 75), lean=0.1, skin='#e0b090')
    bx, by = hand[0] + 0.005, hand[1] - 0.01
    cv.shape(rect(bx - 0.065, by - 0.012, bx + 0.035, by + 0.03), '#4a2a18', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.5)
    cv.shape(rect(bx - 0.058, by - 0.008, bx + 0.028, by + 0.024), '#9a1c28', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.3)
    cv.shape(poly([(bx - 0.065, by - 0.012), (bx + 0.035, by - 0.012), (bx + 0.045, by - 0.08), (bx - 0.055, by - 0.08)]), '#5a3420', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(poly([(bx - 0.058, by - 0.016), (bx + 0.028, by - 0.016), (bx + 0.036, by - 0.074), (bx - 0.05, by - 0.074)]), '#a82432', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.3)
    wcx, wcy = bx - 0.015, by + 0.008
    cv.glow(ell(wcx, wcy, 0.03), '#ffffff', 0.02, 0.5)
    cv.shape(ell(wcx, wcy, 0.026), rgrad(wcx - 0.01, wcy - 0.01, 0.04, '#ffffff', '#9aa4b0'), bevel=0.01, gloss=0.9, shadow=0.3, outline=0.5)
    cv.shape(ell(wcx, wcy, 0.019), '#fbf8f0', bevel=0.006, gloss=0.4, shadow=0.0, outline=0.35)
    cv.over('#1a2a6a', lines([((wcx, wcy), (wcx + 0.01, wcy - 0.009)), ((wcx, wcy), (wcx - 0.004, wcy - 0.014))], 0.003))
    cv.shape(ell(wcx, wcy - 0.03, 0.006), '#c8ccd4', bevel=0.003, gloss=0.8, shadow=0.0, outline=0.4, ow=0.003)
    sparkles(cv, 4, wcx - 0.025, wcy - 0.025, wcx + 0.02, wcy + 0.01, '#ffffff', 0.003, 0.006, a=1.0, glow=0.8)
    hand, m3, hh3 = tricorn_officer(cv, 0.8, 0.965, 0.45, coat='#1c2a5a', d=-1, arm=(60, 95), arm2=(10, 0), lean=0.45, skin='#c88a60')
    for mm in (m, m2, m3):
        rim(cv, mm, '#ffffff', -0.7, -0.8, 0.45, 0.006)
    return fin(cv)


# -------------------------------------------------------------- 6. around the world against the clock
def held_hat(cv, x, y, s, kind='bowler', col='#1a1a1e'):
    """A hat held up or flying (s = hat width)."""
    if kind == 'top':
        m = union(rect(x - s * 0.32, y - s * 0.75, x + s * 0.32, y), ell(x, y, s * 0.55, s * 0.12))
    else:
        m = union(ell(x, y - s * 0.12, s * 0.34, s * 0.34) * band(-1, y), ell(x, y, s * 0.55, s * 0.12))
    cv.shape(m, col, bevel=s * 0.12, gloss=0.4, shadow=0.15, outline=0.45, ow=0.003)
    return m


def reporter(cv, x, base, s, d=1, coat='#26222a', stride=0.0, arm=(10, 0), arm2=(20, 10), bag='back', lean=0.0, lit=None):
    """The young woman reporter: long plain dark coat to the ankles, small travelling cap, one small leather bag.
    bag = 'back' (carried in the back hand), 'front' (held up in the front hand) or None.  Returns (front hand, mask)."""
    hand, m, hh = person(cv, x, base, s, coat, skin='#f0c8a8', d=d, arm=arm, arm2=arm2, stride=stride, lean=lean, robe=0.035,
                         robec=coat, hat='bun', hatc='#4a2a1a', sh=0.3)
    hx, hy_, hr = hh
    cap = union(ell(hx - d * hr * 0.1, hy_ - hr * 0.62, hr * 1.0, hr * 0.5) * band(-1, hy_ - hr * 0.35), ell(hx + d * hr * 0.6, hy_ - hr * 0.42, hr * 0.55, hr * 0.16))
    cv.shape(cap, '#6a5a4a', bevel=hr * 0.25, gloss=0.25, shadow=0.0, outline=0.45, ow=0.003)
    cv.mul(lines([((hx - hr, hy_ - hr * 0.62 + k * hr * 0.2), (hx + hr, hy_ - hr * 0.62 + k * hr * 0.2)) for k in (-1, 0, 1)], 0.002) * cap, 0.3)
    bm = Z()
    if bag:
        if bag == 'back':
            bx, by = x - d * s * 0.16, base - s * 0.38
        else:
            bx, by = hand
            by = by + s * 0.06
        bm = union(rrect(bx - s * 0.075, by - s * 0.02, bx + s * 0.075, by + s * 0.085, s * 0.02), arc(bx, by - s * 0.02, s * 0.035, s * 0.035, 180, 360, s * 0.012))
        cv.shape(bm, '#8a5028', bevel=s * 0.02, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
        cv.shape(ells([(bx - s * 0.04, by - s * 0.005, s * 0.012, s * 0.01), (bx + s * 0.04, by - s * 0.005, s * 0.012, s * 0.01)]), '#e8c050', bevel=0.002, gloss=0.8, shadow=0.0, outline=0.3, ow=0.002)
    allm = union(m, cap, bm)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.005)
    return hand, allm


@reg
def hz_sr_around_the_world():
    """A crisp November morning in 1889 on a steamship pier: the young reporter in her long dark coat and travelling cap,
    one small bag in hand, walks briskly up the gangway of a great black two-funnelled liner while the crowd waves hats."""
    cv = Canvas(5511)
    rng = cv.rng
    hy = 0.62
    cv.fill(stops([(0.0, '#5a80b0'), (0.25, '#98b4d0'), (0.48, '#e2d8c8'), (hy, '#f2dcb8')]))
    sun(cv, 0.1, 0.42, 0.035, core='#fff4dc', halo='#ffd8a0', glow=0.9, spread=5.0)
    # the far shore: warehouses and masts in the morning haze, then the harbour water
    sk = rects([(x, hy - h, x + w, hy + 0.005) for (x, w, h) in ((-0.2, 0.09, 0.05), (-0.1, 0.06, 0.035), (-0.03, 0.08, 0.06), (0.06, 0.05, 0.04),
                                                               (0.12, 0.09, 0.055), (0.22, 0.06, 0.035))])
    cv.over('#b8aaa0', sk * 0.9)
    cv.over('#a09490', lines([((x, hy - 0.06), (x, hy - 0.16 - 0.04 * (k % 2))) for k, x in enumerate((0.02, 0.05, 0.16, 0.2, 0.27))], 0.003) * 0.9)
    cv.over(stops([(hy, '#a8b4bc'), (0.8, '#5a6c78')]), band(hy, 1.1))
    ripples(cv, hy, rng, '#fff0d8', a=0.3, n=120, x1=0.4)
    cv.add('#ffd8a0', np.clip(1 - np.abs(XN - 0.1) / (0.03 + (YN - hy) * 0.5), 0, 1) * band(hy, 0.85) * 0.4)
    # smoke from the funnels, drifting right in the cold air
    for (fx, k) in ((0.58, 0), (0.8, 1)):
        sm = Z()
        for i in range(9):
            t = i / 8.0
            sm = union(sm, ell(fx + 0.035 + t * 0.4, 0.125 - t * 0.04 + 0.012 * math.sin(i * 1.7 + k), 0.03 + t * 0.05, 0.024 + t * 0.035, soft=4.0))
        cv.over('#6a6a72', sm * 0.85)
        cv.add('#ffe0b8', sm * vmask(0.16, 0.06) * 0.35)
    # the liner: masts, funnels, deckhouses, black hull with rows of ports
    rig = lines([((0.4, 0.0), (0.33, 0.36)), ((0.4, 0.0), (0.5, 0.33)), ((0.97, 0.0), (0.9, 0.33)), ((0.97, 0.0), (1.1, 0.33)), ((0.4, 0.04), (0.97, 0.04))], 0.003)
    cv.over('#2a2a30', rig * 0.8)
    cv.shape(union(rect(0.394, -0.1, 0.406, 0.34), rect(0.964, -0.1, 0.976, 0.33)), '#7a5a3a', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.4)
    for fx in (0.58, 0.8):
        f = poly([(fx - 0.05, 0.31), (fx + 0.05, 0.31), (fx + 0.066, 0.135), (fx - 0.034, 0.135)])
        cv.shape(f, hgrad('#f0c880', '#a87a3a', fx - 0.04, fx + 0.06), bevel=0.02, gloss=0.3, shadow=0.35, outline=0.5)
        cv.over('#141416', f * band(-1, 0.175))
        cv.over('#141416', f * band(0.27, 0.285))
    dh = rect(0.42, 0.29, XMAX + 0.1, 0.345)
    cv.shape(dh, vgrad('#f4f0e8', '#c8c0b4', 0.29, 0.345), bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over('#3a3a44', rects([(x, 0.304, x + 0.022, 0.326) for x in np.arange(0.45, 1.3, 0.045)]) * 0.85)
    hull = poly([(0.33, 0.34), (XMAX + 0.1, 0.34), (XMAX + 0.1, 0.86), (0.37, 0.86), (0.345, 0.6)], soft=1.0)
    cv.shape(hull, vgrad('#2c2c34', '#0e0e12', 0.34, 0.86), bevel=0.018, gloss=0.4, shadow=0.4, outline=0.55)
    cv.over('#e8d8a0', rect(0.335, 0.352, XMAX + 0.1, 0.358) * hull * 0.8)
    ports = ells([(x, y, 0.0075, 0.0075) for y in (0.42, 0.5) for x in np.arange(0.4 + (0.02 if y > 0.45 else 0), 1.28, 0.038)])
    cv.shape(ports * hull, '#c8b890', bevel=0.003, gloss=0.6, shadow=0.0, outline=0.5, ow=0.003)
    cv.add('#ffe0b0', hull * hmask(0.6, 0.33) * vmask(0.86, 0.34) * 0.12)
    # door in the hull with warm light, and the long gangway up to it
    dx0, dy0 = 0.535, 0.535
    door = rect(dx0, dy0 - 0.075, dx0 + 0.05, dy0 + 0.005)
    cv.shape(door, '#ffcf80', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.5)
    cv.glow(door, '#ffb860', 0.03, 0.5)
    g0, g1 = (0.09, 0.86), (0.545, 0.54)
    gw = poly([(g0[0], g0[1]), (g1[0], g1[1]), (g1[0], g1[1] + 0.018), (g0[0], g0[1] + 0.022)])
    cv.shape(gw, '#8a6a48', bevel=0.004, gloss=0.3, shadow=0.45, outline=0.5)
    gy = lambda x: g0[1] + (g1[1] - g0[1]) * (x - g0[0]) / (g1[0] - g0[0])
    rail = union(line([(g0[0], g0[1] - 0.06), (g1[0], g1[1] - 0.06)], 0.005),
                 lines([((x, gy(x)), (x, gy(x) - 0.06)) for x in np.arange(g0[0] + 0.02, g1[0], 0.05)], 0.004))
    # the reporter, walking briskly up
    rx = 0.42
    hand, mm = reporter(cv, rx, gy(rx) + 0.002, 0.15, d=1, stride=0.16, arm=(30, 10), arm2=(25, 20), bag='back', lean=0.15,
                        lit=('#ffe0b0', -1.0, -0.4, 0.7))
    cv.shape(rail, '#5a4028', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.45, ow=0.003)
    # the pier
    cv.shape(rect(XMIN - 0.1, 0.86, XMAX + 0.1, 1.1), vgrad('#b89a78', '#6a5038', 0.86, 1.0), bevel=0.006, gloss=0.2, shadow=0.0, outline=0.5)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.89, 0.93, 0.98)], 0.003), 0.3)
    cv.shape(union(rect(0.66, 0.82, 0.71, 0.88), ell(0.685, 0.82, 0.03, 0.012)), '#3a3a40', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.5)
    cv.shape(rrect(0.78, 0.8, 0.9, 0.88, 0.006), '#9a7048', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.5)
    cv.mul(lines([((0.78, 0.84), (0.9, 0.84)), ((0.84, 0.8), (0.84, 0.88))], 0.003), 0.35)
    # the crowd waving hats
    lit = ('#ffe0b8', -1.0, -0.4, 0.55)
    crowd_ = ((0.04, 1.0, 0.26, '#2a2a34', 'bowler', 165), (0.14, 1.04, 0.3, '#3a3028', 'top', 150), (0.27, 1.02, 0.27, '#22263a', 'bowler', 170),
              (0.61, 1.03, 0.25, '#3a2a2a', 'bowler', 155), (0.74, 1.06, 0.3, '#2a2e2a', 'top', 172), (0.9, 1.03, 0.27, '#30283a', 'bowler', 160))
    for (x, b, s, c, hk, a) in crowd_:
        hand, m, hh = person(cv, x, b, s, c, skin='#e8b890', d=1 if x < 0.5 else -1, arm=a, arm2=15, robe=0.3, hat='hair', hatc='#3a2a1a', sh=0.35)
        held_hat(cv, hand[0], hand[1] - s * 0.04, s * 0.2, hk, '#16161a')
        rim(cv, m, lit[0], lit[1], lit[2], lit[3], 0.006)
    for (x, b, s) in ((0.46, 0.96, 0.17), (0.53, 0.97, 0.16), (0.35, 0.95, 0.16)):
        hand, m, hh = person(cv, x, b, s, '#2a2a30', skin='#e8b890', d=1, arm=170, arm2=10, robe=0.3, hat='bowler', hatc='#141418', sh=0.3)
        rim(cv, m, lit[0], lit[1], lit[2], lit[3], 0.005)
    birds(cv, [(0.24, 0.2), (0.3, 0.16), (0.18, 0.26)], 0.018, '#f4f4f0', 0.95, 0.005)
    return fin(cv)


@reg
def hz_sr_around_the_world_done():
    """Night in a great train shed packed with cheering crowds under gaslight: the special train steams in and the
    reporter waves her famous little bag from the carriage step, hats fly and a brass band plays."""
    cv = Canvas(5512)
    rng = cv.rng
    vx, vy, f = 0.5, 0.5, 0.6
    eX, eY = 0.25, 0.55
    pr = lambda X, Y, z: (vx + (X - eX) * f / z, vy - (Y - eY) * f / z)
    cv.fill(stops([(0.0, '#0c0a10'), (0.4, '#1a1418'), (0.6, '#24180e'), (1.0, '#1a1008')]))
    # far opening on the night sky
    op = ell(*pr(0.0, 0.6, 9.0), 1.2 * f / 9.0, 1.2 * f / 9.0) * band(-1, pr(0, 0.6, 9.0)[1])
    op = union(op, rect(pr(-1.2, 0, 9.0)[0], pr(0, 0.6, 9.0)[1], pr(1.2, 0, 9.0)[0], pr(0, 0, 9.0)[1]))
    cv.over(vgrad('#1a2a58', '#2a3a6a', 0.38, 0.52), op)
    K.stars(cv, 20, region=lambda x, y: 0.38 < y < 0.48 and 0.38 < x < 0.62)
    # billowing steam from the engine far ahead, lit gold from below (behind the iron ribs)
    st = Z()
    for (x, y, r) in ((0.42, 0.44, 0.05), (0.36, 0.38, 0.08), (0.45, 0.32, 0.09), (0.3, 0.26, 0.12), (0.5, 0.22, 0.11), (0.38, 0.14, 0.14),
                      (0.6, 0.13, 0.12), (0.2, 0.12, 0.12), (0.66, 0.24, 0.08), (0.12, 0.26, 0.09)):
        st = union(st, ell(x, y, r, r * 0.8, soft=6.0))
    cv.over(vgrad('#8a7a6c', '#f0d4a8', 0.0, 0.48), st * 0.9)
    cv.add('#ffc070', st * vmask(0.0, 0.48) * 0.5)
    # glass roof between the ribs: dark panes catching the gaslight
    roof = Z()
    zs = [0.85, 1.1, 1.45, 1.9, 2.5, 3.3, 4.4, 6.0, 8.0]
    for z in zs:
        c = pr(0.0, 0.6, z)
        roof = union(roof, arc(c[0], c[1], 1.2 * f / z, 1.2 * f / z, 180, 360, max(0.004, 0.03 / z)))
    pane = Z()
    for th in np.linspace(195, 345, 9):
        p_near = pr(1.2 * math.cos(math.radians(th)), 0.6 - 1.2 * math.sin(math.radians(th)), 0.85)
        p_far = pr(1.2 * math.cos(math.radians(th)), 0.6 - 1.2 * math.sin(math.radians(th)), 9.0)
        pane = union(pane, line([p_near, p_far], 0.003))
    cv.add('#5a4020', blur(band(-1, 0.5), 0.05) * 0.25)
    cv.over('#2a2018', pane * 0.85)
    cv.shape(roof, '#1e1812', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.6)
    rim(cv, roof, '#ffb860', 0.0, 1.0, 0.8, 0.006)
    # the platform floor
    pf = poly([pr(-0.1, 0.15, 0.3), pr(-0.1, 0.15, 9.0), pr(1.2, 0.15, 9.0), pr(1.2, 0.15, 0.3)])
    cv.shape(pf, vgrad('#4a3424', '#7a5a3a', 0.5, 1.0), bevel=0.0, shadow=0.0, outline=0.4)
    # the train: carriages receding along the left, lit windows, the reporter's door
    def side(z0, z1, Y0, Y1, X=-0.15):
        a, b = pr(X, Y1, z0), pr(X, Y1, z1)
        c_, d_ = pr(X, Y0, z1), pr(X, Y0, z0)
        return poly([a, b, c_, d_])
    car = side(0.42, 9.0, 0.12, 0.62)
    cv.shape(car, hgrad('#4a1c1a', '#2a100e', 0.0, 0.45), bevel=0.004, gloss=0.3, shadow=0.0, outline=0.5)
    rf = poly([pr(-0.15, 0.62, 0.42), pr(-0.15, 0.62, 9.0), pr(-0.4, 0.7, 9.0), pr(-0.4, 0.7, 0.42)])
    cv.shape(rf, '#1a1412', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.5)
    wins, gaps = [], []
    z = 0.95
    while z < 8.5:
        for k in range(3):
            za, zb = z + k * 0.24, z + k * 0.24 + 0.15
            wins.append([pr(-0.15, 0.55, za), pr(-0.15, 0.55, zb), pr(-0.15, 0.4, zb), pr(-0.15, 0.4, za)])
        gaps.append((z + 0.78, z + 0.82))
        z += 0.9
    wm = polys(wins)
    cv.over('#ffc870', wm * 0.95)
    cv.glow(wm, '#ffa040', 0.015, 0.4)
    cv.mul(polys([[pr(-0.15, 0.62, a), pr(-0.15, 0.62, b), pr(-0.15, 0.12, b), pr(-0.15, 0.12, a)] for (a, b) in gaps]), 0.6)
    # the open door near us, and the reporter on the step waving her bag
    dz0, dz1 = 0.6, 0.7
    door = poly([pr(-0.15, 0.58, dz0), pr(-0.15, 0.58, dz1), pr(-0.15, 0.14, dz1), pr(-0.15, 0.14, dz0)])
    cv.over('#ffbe68', door)
    cv.glow(door, '#ffa040', 0.03, 0.5)
    sx0, sb = pr(-0.1, 0.12, 0.65)
    cv.add('#ffb050', rmask(sx0 + 0.02, sb - 0.2, 0.3) ** 1.5 * 0.45)
    rail_ = line([pr(-0.13, 0.55, dz1 + 0.01), pr(-0.13, 0.2, dz1 + 0.01)], 0.006)
    cv.shape(rail_, '#d8b060', bevel=0.002, gloss=0.8, shadow=0.0, outline=0.4)
    cv.shape(poly([pr(-0.15, 0.12, dz0 - 0.02), pr(-0.15, 0.12, dz1 + 0.02), pr(-0.02, 0.12, dz1 + 0.02), pr(-0.02, 0.12, dz0 - 0.02)]), '#3a3a40', bevel=0.003, gloss=0.4, shadow=0.0, outline=0.5)
    hand, rm = reporter(cv, sx0 - 0.035, sb, 0.4 * f / 0.65, d=1, arm=(150, 172), arm2=(80, 40), bag='front', lean=0.2, lit=('#ffd090', -0.8, -0.4, 0.9))
    rim(cv, rm, '#ffe0a0', 0.7, -0.5, 0.5, 0.005)
    # gas lamps along the platform
    for z in (0.95, 1.5, 2.4, 3.8, 6.0):
        b_ = pr(0.15, 0.15, z)
        t_ = pr(0.15, 0.62, z)
        w_ = 0.012 / z
        cv.shape(rect(b_[0] - w_, t_[1], b_[0] + w_, b_[1]), '#1a1814', bevel=0.002, gloss=0.4, shadow=0.0, outline=0.4)
        lm = ell(t_[0], t_[1] - 0.02 / z, 0.03 / z, 0.04 / z)
        cv.add('#ff9a40', rmask(t_[0], t_[1], 0.5 / z) ** 2 * 0.55)
        cv.glow(lm, '#ffc060', 0.03 / z + 0.01, 1.0)
        cv.over('#fff0c0', lm)
    for z in (1.3, 2.1, 3.4):
        c0, c = pr(0.0, 1.8, z), pr(0.0, 1.4, z)
        cv.over('#2a2018', line([c0, c], 0.003))
        lm = ell(c[0], c[1] + 0.012 / z, 0.025 / z)
        cv.glow(lm, '#ffc060', 0.04 / z, 0.9)
        cv.over('#fff0c0', lm)
    # the cheering crowd on the platform
    pc = ['#3a3440', '#4a3a30', '#2e3448', '#40382e', '#4a3040', '#2e3a30']
    mids = []
    for _ in range(30):
        X, z = 0.05 + 1.1 * rng.random(), 1.2 + 1.6 * rng.random()
        x, b = pr(X, 0.15, z)
        mids.append((x, b, 0.42 * f / z))
    mids.sort(key=lambda p: p[1])
    tiny_crowd(cv, mids, pc, rng, skin=SKINS, lit=('#ffc070', 0.3, -0.8, 0.7), arms=0.6)
    # the brass band in front of them
    for (X, z, c, inst) in ((0.42, 1.3, '#7a1c1c', 'drum'), (0.66, 1.15, '#7a1c1c', 'tuba'), (0.9, 1.2, '#7a1c1c', 'horn')):
        x, b = pr(X, 0.15, z)
        s = 0.42 * f / z
        hand, m, hh = person(cv, x, b, s, c, skin='#e0b090', d=-1, arm=(70, 100), arm2=(60, 90), robe=0.3, hat='cap', hatc='#2a1010', sh=0.2)
        rim(cv, m, '#ffc070', 0.5, -0.5, 0.6, 0.004)
        if inst == 'tuba':
            tm = union(ring(x - s * 0.02, b - s * 0.75, s * 0.13, s * 0.13, s * 0.06), ell(x - s * 0.02, b - s * 0.75, s * 0.1))
            cv.shape(tm, BRASS, bevel=s * 0.03, gloss=0.9, shadow=0.0, outline=0.5)
        elif inst == 'horn':
            cv.shape(union(line([(x - s * 0.1, b - s * 0.82), (x - s * 0.35, b - s * 0.8)], s * 0.03), ell(x - s * 0.37, b - s * 0.8, s * 0.04, s * 0.06)), BRASS, bevel=0.003, gloss=0.9, shadow=0.0, outline=0.5)
        else:
            cv.shape(ell(x - s * 0.12, b - s * 0.5, s * 0.14, s * 0.12), '#e8e0d0', bevel=s * 0.04, gloss=0.4, shadow=0.0, outline=0.5)
    # the front row: heads, shoulders and raised hats against the lit platform
    for k, x in enumerate(np.linspace(0.34, 0.98, 7)):
        x = x + (rng.random() - 0.5) * 0.04
        s = 0.42 + 0.06 * rng.random()
        c = darken(pc[k % len(pc)], 0.35)
        hand, m, hh = person(cv, x, 1.16 + 0.05 * rng.random(), s, c, skin=darken(SKINS[int(rng.integers(0, 6))], 0.45), d=-1 if k % 2 else 1,
                             arm=150 + 25 * rng.random(), arm2=10, robe=0.3, hat='hair', hatc='#0e0a08', sh=0.3)
        held_hat(cv, hand[0], hand[1] - s * 0.03, s * 0.2, 'bowler' if k % 3 else 'top', '#0e0e10')
        rim(cv, m, '#ffc070', 0.2, -1.0, 0.85, 0.007)
    for _ in range(9):
        x, y = 0.3 + 0.6 * rng.random(), 0.16 + 0.22 * rng.random()
        held_hat(cv, x, y, 0.03 + 0.02 * rng.random(), 'bowler' if rng.random() < 0.6 else 'top', '#141416')
    cv.add('#ff9a40', band(0.5, 1.1) * 0.06)
    return fin(cv, vig=0.4)


# -------------------------------------------------------------- 7. the race to the South Pole
FUR = ('#8a6a4a', '#6a5440', '#a08060', '#5a4a3a', '#7a6248')


def polar_ship(cv, cx, base, s, d=1, hull='#1c1c22', mast='#c8b090', lit=None, haze=0.0, hc='#ffffff'):
    """Stout three-masted polar schooner, sails furled (s = hull length)."""
    T = P(cx, base, s, d)
    ms = ((0.27, 0.74), (0.02, 0.82), (-0.24, 0.66))
    rig = []
    for (um, h) in ms:
        rig += [T([(um, -h), (0.62, -0.16)]), T([(um, -h), (-0.48, -0.13)]), T([(um, -h), (um - 0.08, -0.1)]), T([(um, -h), (um + 0.08, -0.1)])]
    thin(cv, lines(rig, max(0.0015, s * 0.004)), '#3a3a44', sh=0.0, ol=0.2, ow=0.002)
    spars = []
    for (um, h) in ms:
        spars.append(T([(um, -0.1), (um, -h)]))
    for f_ in (0.45, 0.62, 0.78):
        spars.append(T([(0.27 - 0.13 * (1.1 - f_), -0.74 * f_), (0.27 + 0.13 * (1.1 - f_), -0.74 * f_)]))
    for (um, h) in ms[1:]:
        spars.append(T([(um, -h * 0.55), (um - 0.2, -h * 0.42)]))
        spars.append(T([(um, -0.18), (um - 0.22, -0.17)]))
    cv.shape(lines(spars, max(0.003, s * 0.011)), mast, bevel=0.002, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
    furl = lines([T([(0.27 - 0.13 * (1.1 - f_), -0.74 * f_ + 0.01), (0.27 + 0.13 * (1.1 - f_), -0.74 * f_ + 0.01)]) for f_ in (0.45, 0.62, 0.78)] +
                 [T([(um, -0.19), (um - 0.21, -0.18)]) for (um, h) in ms[1:]], max(0.004, s * 0.018))
    cv.shape(furl, '#e8e0cc', bevel=0.002, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
    cv.shape(line(T([(0.48, -0.12), (0.66, -0.17)]), max(0.003, s * 0.012)), mast, bevel=0.002, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
    hm = poly(T(cr([(-0.47, -0.13), (-0.45, -0.04), (-0.3, 0.035), (0.3, 0.035), (0.46, -0.03), (0.5, -0.14)], 5) +
                cr([(0.5, -0.14), (0.3, -0.105), (0.0, -0.1), (-0.3, -0.105), (-0.47, -0.13)], 5)))
    cv.shape(hm, vgrad(lighten(hull, 0.12), darken(hull, 0.2), base - s * 0.14, base + s * 0.04), bevel=s * 0.03, gloss=0.35, shadow=0.0, outline=0.5, ow=0.004)
    cv.over('#d8d0c0', ribbon(T(cr([(-0.46, -0.115), (-0.3, -0.093), (0.0, -0.088), (0.3, -0.093), (0.49, -0.125)], 4)), s * 0.012, s * 0.012) * 0.85)
    allm = union(hm, lines(spars, max(0.003, s * 0.011)))
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.004)
    if haze:
        cv.over(hc, allm * haze)
    return dict(T=T, all=allm, hull=hm)


def skier(cv, x, base, s, col, d=1, arm=0, arm2=0, skis='upright', lit=None, lean=0.0, stride=0.0):
    """Polar traveller in a fur anorak with the hood up, with long skis (upright beside him, on his feet, or None)."""
    if skis == 'upright':
        sx_ = x - d * s * 0.22
        cv.shape(union(line([(sx_, base), (sx_ + d * 0.004, base - s * 1.25)], s * 0.035), line([(sx_ + d * s * 0.05, base), (sx_ + d * s * 0.055, base - s * 1.22)], s * 0.035),
                       ell(sx_ + d * s * 0.025, base - s * 1.25, s * 0.05, s * 0.03)), '#b08850', bevel=0.002, gloss=0.4, shadow=0.15, outline=0.45, ow=0.003)
    hand, m, hh = person(cv, x, base, s, col, skin='#c89070', d=d, arm=arm, arm2=arm2, robe=0.32, robec=darken(col, 0.08), hat='hood',
                         hatc=lighten(col, 0.15), sh=0.25, lean=lean, stride=stride)
    if skis == 'feet':
        cv.shape(line([(x - s * 0.55, base + 0.002), (x + s * 0.55, base + 0.002), (x + s * 0.62, base - s * 0.05)], s * 0.03), '#b08850', bevel=0.002, gloss=0.4, shadow=0.1, outline=0.45, ow=0.003)
    if lit is not None:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3], 0.005)
    return hand, m


@reg
def hz_sr_south_pole():
    """An expedition camp at the edge of the great ice shelf under a pale sky: dogs being harnessed to wooden sledges,
    men in fur anoraks waxing their long skis beside the hut, and the three-masted ship moored against the ice behind."""
    cv = Canvas(5513)
    rng = cv.rng
    cv.fill(stops([(0.0, '#8eaaca'), (0.25, '#bccfe0'), (0.42, '#e6eef4')]))
    n = noise(rng, 3, 3)
    cir = np.clip((np.sin((XN * 3.0 + YN * 9.0 + n * 3.0) * 4.0) - 0.6) * 2.0, 0, 1) * (1 - smooth(0.2, 0.38, YN))
    cv.over('#f6f8fa', blur(cir, 0.01) * 0.45)
    cv.add('#fff8e8', rmask(0.86, 0.12, 0.5) ** 2 * 0.4)
    # the far barrier: a long flat white ice cliff
    hy = 0.42
    cv.over(vgrad('#f8fafc', '#e2ecf4', hy - 0.03, hy), band(hy - 0.03, hy + 0.001))
    face = poly([(XMIN - 0.1, hy), (0.3, hy), (0.42, hy + 0.004), (0.7, hy + 0.002), (XMAX + 0.1, hy), (XMAX + 0.1, hy + 0.075), (XMIN - 0.1, hy + 0.075)])
    cv.shape(face, vgrad('#b4cce4', '#5a80b0', hy, hy + 0.075), bevel=0.006, gloss=0.2, shadow=0.0, outline=0.45)
    cv.mul(lines([((x, hy + 0.004), (x + 0.006 * math.sin(x * 40), hy + 0.075)) for x in np.arange(-0.25, 1.25, 0.022)], 0.003) * face, 0.2)
    cv.add('#ffffff', lines([((x, hy + 0.004), (x + 0.004, hy + 0.06)) for x in np.arange(-0.24, 1.25, 0.05)], 0.004) * face * 0.25)
    # the bay of dark water with drifting ice, and the ship moored at the ice edge
    wy0, wy1 = hy + 0.075, 0.57
    cv.over(vgrad('#3a5068', '#2a3a50', wy0, wy1), band(wy0, wy1 + 0.01))
    ripples(cv, wy0, rng, '#c8d8e8', a=0.2, n=80, y1=wy1)
    floes(cv, rng, wy0 + 0.005, wy1 - 0.01, XMIN, XMAX, 26, 0.006, 0.014, top='#eef4fa', side='#7a98b8', rimc=None, bands=2, flat=0.3)
    polar_ship(cv, 0.72, 0.56, 0.3, -1, lit=('#ffffff', 0.6, -0.8, 0.4))
    # the near ice: edge of the shelf, then the snowfield of the camp
    edge = band(wy1, 1.1)
    cv.over(vgrad('#f2f6fa', '#c4d4e6', wy1, 1.0), edge)
    cv.over('#8aa6c8', band(wy1, wy1 + 0.012) * 0.8)
    sas = lines([((x, y), (x + 0.08 + 0.05 * rng.random(), y + 0.006)) for (x, y) in zip(rng.random(70) * 1.5 - 0.25, wy1 + 0.04 + rng.random(70) * 0.42)], 0.003)
    cv.over('#a8bed8', blur(sas, 0.002) * 0.5)
    # the hut, half drifted in
    hx, hb = 0.2, 0.67
    cv.shape(rect(hx - 0.13, hb - 0.09, hx + 0.13, hb), '#6a4a30', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.5)
    cv.mul(lines([((hx - 0.13, y), (hx + 0.13, y)) for y in np.arange(hb - 0.08, hb, 0.016)], 0.002) * rect(hx - 0.13, hb - 0.09, hx + 0.13, hb), 0.35)
    cv.shape(rect(hx - 0.03, hb - 0.065, hx + 0.02, hb - 0.03), '#ffe0a0', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.5)
    rf = poly([(hx - 0.16, hb - 0.085), (hx, hb - 0.16), (hx + 0.16, hb - 0.085)])
    cv.shape(rf, '#4a3424', bevel=0.008, gloss=0.25, shadow=0.0, outline=0.5)
    cv.shape(poly([(hx - 0.155, hb - 0.088), (hx, hb - 0.157), (hx + 0.155, hb - 0.088), (hx + 0.1, hb - 0.1), (hx - 0.1, hb - 0.098)]), '#f6f8fc', bevel=0.006, gloss=0.3, shadow=0.0, outline=0.4)
    cv.shape(rect(hx + 0.07, hb - 0.2, hx + 0.085, hb - 0.12), '#2a2a2e', bevel=0.002, gloss=0.3, shadow=0.0, outline=0.4)
    K.puff(cv, hx + 0.09, hb - 0.24, 0.035, n=5, col='#e8eef4', drift=(0.03, -0.03), a=0.7)
    cv.shape(ells([(hx - 0.1, hb + 0.002, 0.08, 0.025), (hx + 0.12, hb + 0.004, 0.06, 0.02)]), '#f0f4fa', bevel=0.012, gloss=0.3, shadow=0.15, outline=0.35)
    pennant(cv, hx + 0.15, hb - 0.08, 0.13, '#2a5aa8', d=1, w=0.06)
    # dog teams being harnessed
    lit = ('#ffffff', 0.6, -0.8, 0.45)
    for (sx, sb, ss, nd, dirn) in ((0.5, 0.77, 0.22, 5, 1), (0.69, 0.69, 0.15, 4, 1)):
        sledge(cv, sx, sb, ss, d=dirn, load='#7a6a58')
        for k in range(nd):
            dx_ = sx + dirn * (ss * 0.65 + ss * 0.34 * (k // 2) + 0.01)
            dy_ = sb - 0.012 + (0.016 if k % 2 else -0.004) * (ss / 0.17)
            dm = dog(dx_, dy_, ss * 0.32, d=dirn, sit=(k == nd - 1), head_up=0.05 * (k % 2))
            col = ['#3a3430', '#d8d0c4', '#6a5a4a', '#8a8078', '#2a2624'][k % 5]
            cv.shape(dm, col, bevel=0.004, gloss=0.25, shadow=0.2, outline=0.5, ow=0.003)
        cv.over('#3a2a1c', lines([((sx + dirn * ss * 0.5, sb - 0.012), (sx + dirn * (ss * 0.65 + ss * 0.34 * (nd // 2) + 0.03), sb - 0.006))], 0.002) * 0.8)
    hand, m = skier(cv, 0.68, 0.775, 0.16, FUR[1], d=-1, arm=(60, 30), arm2=(40, 20), skis=None, lean=0.6, lit=lit)
    # foreground: one man holding his long skis upright, another waxing a ski laid across two crates
    hand, m = skier(cv, 0.14, 0.94, 0.28, FUR[0], d=1, arm=(20, 10), arm2=(10, 0), skis='upright', lit=lit)
    for (x0, x1) in ((0.3, 0.37), (0.58, 0.65)):
        cv.shape(rect(x0, 0.865, x1, 0.92), '#8a6a44', bevel=0.006, gloss=0.25, shadow=0.35, outline=0.5)
        cv.mul(lines([((x0, 0.89), (x1, 0.89))], 0.002), 0.4)
    ski = sline([(0.27, 0.868), (0.5, 0.86), (0.68, 0.852), (0.71, 0.836)], 0.012)
    cv.shape(ski, '#c89a60', bevel=0.003, gloss=0.6, shadow=0.35, outline=0.5)
    hand, m = skier(cv, 0.5, 0.96, 0.27, FUR[2], d=-1, arm=(75, 60), arm2=(60, 40), skis=None, lean=0.8, lit=lit)
    cv.shape(rrect(hand[0] - 0.018, hand[1] - 0.014, hand[0] + 0.012, hand[1] + 0.002, 0.004), '#5a3a1c', bevel=0.003, gloss=0.4, shadow=0.15, outline=0.45, ow=0.003)
    cv.over('#ffffff', band(-1, 1.1) * 0.03)
    return fin(cv)


@reg
def hz_sr_south_pole_done():
    """A tiny canvas tent with a plain pennant stands alone on the endless white plateau under a low sun ringed by a
    halo; five fur-clad figures with skis and dog sledges stand beside it, their long blue shadows across the snow."""
    cv = Canvas(5514)
    rng = cv.rng
    hy = 0.6
    sx, sy = 0.2, 0.535
    cv.fill(stops([(0.0, '#14347a'), (0.22, '#2c58a0'), (0.42, '#7aa0cc'), (0.52, '#bccce0'), (hy, '#f0d2a0')]))
    cv.add('#ffd8a0', rmask(sx, sy, 0.6) ** 2.2 * 0.4)
    # the ice halo, sun dogs and sun pillar
    R_ = 0.19
    cv.add('#fff4e0', blur(ring(sx, sy, R_, R_, 0.012), 0.006) * band(-1, hy) * 0.6)
    cv.add('#ff9a70', blur(ring(sx, sy, R_ - 0.009, R_ - 0.009, 0.007), 0.004) * band(-1, hy) * 0.3)
    for dx_ in (-R_, R_):
        dg = ell(sx + dx_, sy, 0.014, 0.026, soft=4.0)
        cv.add('#fff6e0', dg * 1.0)
        cv.add('#ff9a70', shift(dg, -0.01 * np.sign(dx_), 0.0) * 0.5)
    cv.add('#fff4dc', np.clip(1 - np.abs(XN - sx) / 0.012, 0, 1) * np.clip(1 - np.abs(YN - sy) / 0.2, 0, 1) * 0.45)
    cv.add('#fff4dc', np.clip(1 - np.abs(YN - sy) / 0.004, 0, 1) * np.clip(1 - np.abs(XN - sx) / 0.6, 0, 1) * 0.25)
    sun(cv, sx, sy, 0.03, core='#fffcf0', halo='#ffd898', glow=0.8, spread=4.0)
    cv.over('#fffef8', ell(sx, sy, 0.024, soft=1.0))
    # the endless plateau
    cv.over(stops([(hy, '#f8eedc'), (0.7, '#eef0f4'), (1.0, '#b8cce4')]), band(hy, 1.1, 0.8))
    cv.add('#ffe0b0', np.clip(1 - np.abs(YN - hy) / 0.04, 0, 1) * hmask(0.9, 0.0) * band(hy, 1.1) * 0.5)
    sas = []
    for _ in range(120):
        y = hy + 0.01 + (1.0 - hy) * rng.random() ** 1.4
        t = (y - hy) / (1.0 - hy)
        x = XMIN + (XMAX - XMIN) * rng.random()
        L = 0.02 + 0.12 * t
        sas.append(((x, y), (x + L, y + 0.004 * t)))
    sm = lines(sas, 0.0025)
    cv.over('#9ab4d8', blur(sm, 0.0015) * 0.5)
    cv.add('#ffffff', shift(blur(sm, 0.0015), 0.0, -0.003) * 0.5)
    sparkles(cv, 50, XMIN, hy + 0.02, XMAX, 1.0, '#ffffff', 0.0015, 0.004, a=0.9, glow=0.3)
    # long blue shadows, cast away from the low sun toward us and the right
    def shadow(x, b, h, w):
        ang = math.atan2(b - sy, x - sx)
        L = h * 3.2
        ex, ey = x + math.cos(ang) * L, b + math.sin(ang) * L * 1.0 + 0.02
        px_, py_ = -math.sin(ang) * w, math.cos(ang) * w * 0.3
        return poly([(x - w * 0.5, b), (x + w * 0.5, b), (ex + px_ * 0.4, ey + py_ * 0.4), (ex - px_ * 0.4, ey - py_ * 0.4)])
    tx, tb = 0.6, 0.705
    figs = ((0.68, 0.71, 0.085, FUR[0], 'upright', 1, 10, 0), (0.725, 0.715, 0.09, FUR[1], 'upright', 1, 0, 0), (0.77, 0.708, 0.084, FUR[2], None, -1, 20, 0),
            (0.81, 0.716, 0.088, FUR[3], 'upright', -1, 0, 10), (0.855, 0.712, 0.086, FUR[4], None, -1, 150, 0))
    shm = union(shadow(tx, tb, 0.13, 0.08), *[shadow(x, b, s, s * 0.35) for (x, b, s, *_r) in figs],
                shadow(0.45, 0.715, 0.03, 0.12), shadow(0.33, 0.72, 0.025, 0.1))
    cv.over('#7a9ccc', blur(shm, 0.003) * band(hy, 1.1) * 0.55)
    # the sledges and resting dogs
    for (x, b, s) in ((0.45, 0.715, 0.13), (0.33, 0.72, 0.11)):
        sledge(cv, x, b, s, d=-1, load='#6a5a48')
        for k in range(3):
            dm = dog(x - s * 0.75 - k * s * 0.32, b - 0.002 + 0.006 * (k % 2), s * 0.28, d=-1, sit=(k == 1))
            cv.shape(dm, ['#3a3430', '#d8d0c4', '#6a5a4a'][k], bevel=0.003, gloss=0.25, shadow=0.0, outline=0.5, ow=0.003)
            rim(cv, dm, '#ffe0a8', -1.0, -0.3, 0.6, 0.004)
    # the tent with its plain pennant
    tm = poly([(tx - 0.065, tb), (tx - 0.004, tb - 0.13), (tx + 0.004, tb - 0.13), (tx + 0.065, tb)])
    cv.shape(tm, hgrad('#f0e2c0', '#a8987a', tx - 0.06, tx + 0.06), bevel=0.012, gloss=0.25, shadow=0.0, outline=0.5)
    cv.over('#5a4a38', poly([(tx - 0.015, tb), (tx, tb - 0.05), (tx + 0.015, tb)]) * 0.85)
    cv.mul(lines([((tx, tb - 0.13), (tx + o, tb)) for o in (-0.035, 0.035)], 0.002) * tm, 0.25)
    pennant(cv, tx, tb - 0.125, 0.09, '#b83228', d=1, w=0.06, wave=0.006)
    cv.shape(ell(tx, tb - 0.215, 0.004), '#c8b090', bevel=0.002, shadow=0.0, outline=0.4, ow=0.002)
    rim(cv, tm, '#ffe8b8', -1.0, -0.3, 0.6, 0.005)
    # the five, beside it
    for (x, b, s, c, sk, d, a1, a2) in figs:
        skier(cv, x, b, s, c, d=d, arm=a1, arm2=a2, skis=sk, lit=('#ffe0a8', -1.0, -0.3, 0.7))
    cv.add('#fff0d0', rmask(sx, sy, 1.0) * 0.06)
    return fin(cv)


# ==== END SCENES


if __name__ == '__main__':
    # one-process preview: PAINT_MODE=event python icons_r5_sr_ev_a.py <ids>  -> out/sr_a_prev_<id>.png
    import time
    ids = sys.argv[1:] or sorted(ICONS)
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), exist_ok=True)
    for k in ids:
        t0 = time.time()
        im = ICONS[k]().render().convert('RGB')
        im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'sr_a_prev_%s.png' % k))
        print('%s %.1f s' % (k, time.time() - t0))
